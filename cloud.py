import os
import sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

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


def run():
    token = request('POST', 'https://oauth2.googleapis.com/token', data={
        'client_id': os.environ['CLIENT_ID'], 'client_secret': os.environ['CLIENT_SECRET'],
        'refresh_token': os.environ['REFRESH_TOKEN'], 'grant_type': 'refresh_token'
    }).json()['access_token']
    headers = {'Authorization': 'Bearer ' + token}
    day = datetime.now(ZoneInfo('Europe/Berlin')).date().isoformat()
    name = ('Cloud-Test-' if os.getenv('GITHUB_EVENT_NAME') == 'workflow_dispatch' else '') + day
    src, dst = os.environ['INPUT_FOLDER'], os.environ['OUTPUT_FOLDER']
    if find(headers, dst, name + '.mp3') and os.getenv('GITHUB_EVENT_NAME') == 'schedule':
        print('Folge vorhanden')
        return
    if '--check' in sys.argv:
        with open(os.environ['GITHUB_OUTPUT'], 'a') as output:
            print('needed=true', file=output)
        return
    script = save(headers, src, name + '.txt', 'text/plain', Path('work/script.txt').read_bytes())
    save(headers, src, name + '-Quellen.txt', 'text/plain', Path('work/sources.txt').read_bytes())
    print('Skript und Quellen verifiziert')
    path = Path('work/output.mp3')
    render(script.decode('utf8'), path)
    save(headers, dst, name + '.mp3', 'audio/mpeg', path.read_bytes())
    print('MP3 aus Drive bytegenau verifiziert')


if __name__ == '__main__':
    run()
