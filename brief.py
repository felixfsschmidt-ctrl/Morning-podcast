"""Public feeds and local inference. This step receives no Drive credentials."""
import concurrent.futures
import html
from angles import discussion
import re
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import requests
from defusedxml.ElementTree import fromstring

FEEDS = {
    'The Decoder': 'https://the-decoder.de/feed/',
    'Heise': 'https://www.heise.de/rss/heise-atom.xml',
    'T drei N': 'https://t3n.de/rss.xml',
    'Bimmer Today': 'https://www.bimmertoday.de/feed/',
    'electrive': 'https://www.electrive.net/feed/',
    'Elektroauto News': 'https://www.elektroauto-news.net/feed',
}
AI = r'\b(ki|ai|llm|gemini|openai|chatgpt|anthropic|claude|gpt|agenten|sprachmodell)\b'
CAR = r'elektro|lade|akku|batterie|auto|mobilität|fahrzeug|stromer|hybrid|pkw|volt|motor|tesla|byd|vw|bmw'
AGENT = r'agent|automatisier|computer use|eigenständig|assistent'
CHARGE = r'ladestatus|ladeplanung|ladeziel|zeitfensterladen|ladeproblem|ladefehler|my bmw'
ISSUE = r'fehler|störung|problem|defekt|ausfall|funktioniert nicht|verzöger'


def clean(raw):
    text = re.sub('<[^>]*>', ' ', html.unescape(raw or ''))
    text = re.split(r'Der Beitrag |weiterlesen auf |The post ', text)[0]
    return ' '.join(text.split())


def parse(source, data, now):
    root = fromstring(data)
    for e in root.findall('.//item') + root.findall('{*}entry'):
        try:
            raw = e.findtext('{*}pubDate')
            date = parsedate_to_datetime(raw) if raw else datetime.fromisoformat(
                e.findtext('{*}published') or e.findtext('{*}updated'))
            if not timedelta(0) <= now - date <= timedelta(days=7):
                continue
            link = e.find('{*}link')
            url = link.get('href') or link.text
            if urlparse(url).hostname != urlparse(FEEDS[source]).hostname:
                continue
            title = clean(e.findtext('{*}title'))
            summary = clean(e.findtext('{*}description') or e.findtext('{*}summary'))
            body = clean(e.findtext('{*}encoded') or e.findtext('{*}content'))
            content = max(summary, body, key=len)[:1800]
            if title and len(content) >= 70:
                yield dict(source=source, date=date, title=title[:200], url=url,
                           content=content, key=(title + ' ' + summary[:250]).lower())
        except (ValueError, TypeError, AttributeError):
            continue


def fetch(source):
    try:
        with requests.get(FEEDS[source], stream=True, timeout=(6, 12)) as r:
            r.raise_for_status()
            data = r.raw.read(4000000, decode_content=True)
        return list(parse(source, data, datetime.now(timezone.utc)))
    except Exception as exc:
        print(source, type(exc).__name__)
        return []


def select(items):
    items = sorted(items, key=lambda x: x['date'], reverse=True)
    chosen = []
    used = set()
    for pattern in [AGENT, AI, r'\bbmw\b', r'lade|batterie|akku', CAR]:
        candidates = []
        for x in items:
            key = x['key']
            tech = re.search(AI, key) or x['source'] == 'The Decoder'
            if not (tech or re.search(CAR, key)):
                continue
            if pattern == AGENT and not tech:
                continue
            tags = set(re.findall(r'\w{5,}', x['title'].lower())) - {'unter','jetzt','diese','werden','ersten'}
            if any(x['url'] == y['url'] or len(tags & y['tags']) >= 2 or
                   any(len(t) >= 9 for t in tags & y['tags']) for y in chosen):
                continue
            x['tags'] = tags
            match = bool(re.search(pattern, key)) or (pattern == AI and tech)
            score = x['date'].timestamp() / 3600 + 48 * match + 8 * (x['source'] not in used)
            candidates.append((score, x))
        if not candidates:
            raise ValueError('Zu wenige aktuelle Themen')
        winner = max(candidates, key=lambda p: p[0])[1]
        chosen.append(winner)
        used.add(winner['source'])
    issue = next((x for x in items if 'bmw' in x['key'] and re.search(CHARGE, x['key'])
                  and re.search(ISSUE, x['key'])), None)
    return chosen, issue


def main():
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        items = sum(pool.map(fetch, FEEDS), [])
    print('Beiträge:', len(items), flush=True)
    stories, issue = select(items)
    used = set()
    lines = []
    def say(text):
        lines.append(('A: ' if len(lines) % 2 == 0 else 'B: ') + text)

    today = datetime.now(ZoneInfo('Europe/Berlin')).date()
    say('Guten Morgen zum Daily Brief am ' + today.strftime('%d.%m.%Y') +
        '. Heute hören wir fünf Meldungen aus der Welt der künstlichen Intelligenz, '
        'der Autoindustrie und der Elektromobilität. Zum Schluss geht es kurz um das Laden bei BMW.')
    links = []
    for i, x in enumerate(stories):
        date = x['date'].astimezone(ZoneInfo('Europe/Berlin'))
        when = 'heute' if date.date() == today else 'am ' + date.strftime('%d.%m.')
        headline = x['title'].rstrip('.')
        say(f"{x['source']} meldet {when}: {headline}" + ('' if headline.endswith(('?', '!')) else '.'))
        lead = re.split(r'(?<=[.!?]) +(?=[A-ZÄÖÜ])', x['content'])[0]
        if (8 <= len(lead.split()) <= 28 and not re.search(r'https?:|…|\.\.\.', lead)
                and lead.endswith(('.', '!', '?')) and headline.lower() not in lead.lower()):
            say('Dazu aus dem Bericht: ' + lead)
        parts = discussion(x['key'], used, today)
        for part in parts:
            say(part)
        links.append(x)
        print('Thema', i+1, x['source'], len(' '.join(parts).split()), flush=True)
    note = 'Zu digitalen Ladeproblemen bei BMW gibt es in den ausgewerteten Meldungen heute keinen neuen belastbaren Hinweis.'
    if issue and re.search(CHARGE, issue['title'].lower()) and re.search(ISSUE, issue['title'].lower()):
        note = 'BMW Ladehinweis von ' + issue['source'] + '. ' + issue['title'].split(' – ')[0]
        if len(note.split()) > 30:
            note = 'Zu den digitalen Ladefunktionen von BMW gibt es eine Meldung. Details stehen in der Quellenliste.'
        links.append(issue)
    say(note)
    say('Das war dein Daily Brief. Die Quellen zu allen fünf Themen findest du zusammen mit dem Skript. Komm gut durch den Tag.')
    Path('work').mkdir(exist_ok=True)
    Path('work/script.txt').write_text('\n'.join(lines), encoding='utf8')
    Path('work/sources.txt').write_text('\n\n'.join(
        f"{x['date'].date()} | {x['source']} | {x['title']}\n{x['url']}" for x in links), encoding='utf8')


if __name__ == '__main__':
    main()
