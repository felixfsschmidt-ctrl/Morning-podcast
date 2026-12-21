from io import BytesIO
import os
import sys
import time
import re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

from mutagen import MutagenError
from mutagen.mp3 import MP3

from drive import API, UPLOAD, find, request, render


def save(headers, folder, name, mime, data):
    existing = find(headers, folder, name)
    if existing:
        url = UPLOAD + '/' + existing + '?uploadType=media'
    else:
        url = request('POST', UPLOAD, headers=headers, params={'uploadType': 'resumable'},
                      json={'name': name, 'parents': [folder], 'mimeType': mime}).headers['Location']
    request('PATCH' if existing else 'PUT', url, data=data,
            headers={**headers, 'Content-Type': mime})
    file_id = find(headers, folder, name)
    check = request('GET', API + '/' + file_id, headers=headers, params={'alt': 'media'})
    if check.content != data:
        raise ValueError('Drive verification failed')
    return check.content


def split_document(data, day):
    text = data.decode('utf-8-sig').strip().replace('\r', '')
    text = text.partition('---ENDE---')[0].strip()
    stamp, _, body = text.partition('\n')
    if stamp.strip() != day:
        raise ValueError('Kein aktuelles Daily Brief im Eingang')
    script, _, refs = body.partition('---QUELLEN---')
    urls = [x.strip() for x in refs.splitlines() if x.strip()]
    if len(set(urls)) != 5 or len(urls) != 5 or not all(
            re.fullmatch(r'https?://\S+', x) for x in urls):
        raise ValueError('Erwarte fünf Quellen')
    lines = [x.strip() for x in script.splitlines() if x.strip()]
    if not lines or any(not re.match(r'^[AB]:\s*\S', x) for x in lines):
        raise ValueError('Dialogformat prüfen')
    return '\n'.join(lines).encode(), '\n'.join(urls).encode()


def wait_for_script(headers, doc, day, attempts):
    for attempt in range(attempts):
        data = request('GET', API + '/' + doc + '/export', headers=headers,
                       params={'mimeType': 'text/plain'}).content
        try:
            return split_document(data, day)
        except ValueError:
            if attempt + 1 == attempts:
                raise
            print('Warte auf vollständige Tagesausgabe')
            time.sleep(60)


def ready(headers, folder, name):
    file_id = find(headers, folder, name)
    if not file_id:
        return False
    data = request('GET', API + '/' + file_id, headers=headers,
                   params={'alt': 'media'}).content
    try:
        info = MP3(BytesIO(data)).info
    except MutagenError:
        return False
    return (300 <= info.length <= 600 and info.sample_rate == 44100
            and len(data) >= info.length * 128000 / 8 * 0.99)


def run():
    day = datetime.now(ZoneInfo('Europe/Berlin')).date().isoformat()
    if os.getenv('RECOVERY_ONLY') == 'true' and day != '2026-12-22':
        return
    token = request('POST', 'https://oauth2.googleapis.com/token', data={
        'client_id': os.environ['CLIENT_ID'], 'client_secret': os.environ['CLIENT_SECRET'],
        'refresh_token': os.environ['REFRESH_TOKEN'], 'grant_type': 'refresh_token'
    }).json()['access_token']
    headers = {'Authorization': 'Bearer ' + token}
    manual = os.getenv('GITHUB_EVENT_NAME') == 'workflow_dispatch'
    name = f"Brief-Test-{os.getenv('GITHUB_RUN_ID', 'local')}-{day}" if manual else day
    src, dst = os.environ['INPUT_FOLDER'], os.environ['OUTPUT_FOLDER']
    if os.getenv('GITHUB_EVENT_NAME') == 'schedule' and ready(headers, dst, name + '.mp3'):
        print('Folge vorhanden')
        return
    if '--check' in sys.argv:
        with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
            print('needed=true', file=output)
        return
    doc = find(headers, src, 'Daily Brief – Podcast')
    if not doc:
        raise ValueError('Übergabedokument fehlt')
    # A full test must use a document edited after the requested cutoff.
    cutoff = os.getenv('BRIEF_AFTER', '').strip() if manual else ''
    if cutoff:
        stamp = datetime.fromisoformat(cutoff)
        if stamp.tzinfo is None:
            raise ValueError('Zeitzone fehlt')
        for _ in range(30):
            info = request('GET', API + '/' + doc, headers=headers,
                           params={'fields': 'modifiedTime'}).json()
            if datetime.fromisoformat(info['modifiedTime']) > stamp:
                print('Neues Briefing erkannt')
                break
            time.sleep(20)
        else:
            raise ValueError('Keine neue Dokumentversion innerhalb von zehn Minuten')
    script, refs = wait_for_script(headers, doc, day, 1 if manual else 16)
    script = save(headers, src, name + '.txt', 'text/plain', script)
    save(headers, src, name + '-Quellen.txt', 'text/plain', refs)
    print('Skript und Quellen verifiziert')
    Path('work').mkdir(exist_ok=True)
    path = Path('work/output.mp3')
    render(script.decode('utf8'), path)
    save(headers, dst, name + '.mp3', 'audio/mpeg', path.read_bytes())
    print('MP3 aus Drive bytegenau verifiziert')


if __name__ == '__main__':
    run()
