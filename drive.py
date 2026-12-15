import os
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

from podcast import render

API = 'https://www.googleapis.com/drive/v3/files'
UPLOAD = 'https://www.googleapis.com/upload/drive/v3/files'


def request(method, url, **kwargs):
    response = requests.request(method, url, timeout=90, **kwargs)
    if not response.ok:
        raise RuntimeError(f'Google HTTP {response.status_code}')
    return response


def find(headers, folder, name):
    if not re.fullmatch(r'[\w-]+', folder):
        raise ValueError('Ordner-ID prüfen')
    params = {'q': f"'{folder}' in parents and name = '{name}' and trashed = false",
              'fields': 'nextPageToken,files(id)'}
    result = request('GET', API, headers=headers, params=params).json()
    files = result['files']
    if result.get('nextPageToken') or len(files) > 1:
        raise ValueError('Dateiname nicht eindeutig')
    return files[0]['id'] if files else None


def run():
    token = request('POST', 'https://oauth2.googleapis.com/token', data={
        'client_id': os.environ['CLIENT_ID'], 'client_secret': os.environ['CLIENT_SECRET'],
        'refresh_token': os.environ['REFRESH_TOKEN'], 'grant_type': 'refresh_token'
    }).json()['access_token']
    headers = {'Authorization': 'Bearer ' + token}
    day = datetime.now(ZoneInfo('Europe/Berlin')).date().isoformat()
    source = find(headers, os.environ['INPUT_FOLDER'], day + '.txt')
    if not source:
        raise ValueError('Tagesskript fehlt')
    script = request('GET', API + '/' + source, headers=headers,
                     params={'alt': 'media'}).content.decode('utf-8-sig')
    folder = os.environ['OUTPUT_FOLDER']
    name = day + '.mp3'
    existing = find(headers, folder, name)
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / name
        render(script, target)
        if existing:
            url = UPLOAD + '/' + existing + '?uploadType=media'
        else:
            url = request('POST', UPLOAD, headers=headers, params={'uploadType': 'resumable'},
                          json={'name': name, 'parents': [folder], 'mimeType': 'audio/mpeg'}
                          ).headers['Location']
        request('PATCH' if existing else 'PUT', url, data=target.read_bytes(),
                headers={**headers, 'Content-Type': 'audio/mpeg'})
    print('Upload abgeschlossen')


if __name__ == '__main__':
    try:
        run()
    except (RuntimeError, ValueError, KeyError) as error:
        if type(error) in (RuntimeError, ValueError, KeyError):
            sys.exit(str(error))
        sys.exit('Datenformat prüfen')
    except Exception as error:
        sys.exit(type(error).__name__)
