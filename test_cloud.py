import unittest
from datetime import datetime, timezone
from unittest.mock import patch, Mock

from brief import parse, select, FEEDS
from cloud import save


class CloudTests(unittest.TestCase):
    def test_feed_filter(self):
        item = """<item><title>KI und Mobilität</title>
        <link>https://the-decoder.de/news</link>
        <description>Das ist eine längere Meldung über die neuesten Entwicklungen im Bereich Software.</description>
        <pubDate>Tue, 15 Dec 2026 12:00:00 +0000</pubDate></item>"""
        now = datetime(2026, 12, 16, tzinfo=timezone.utc)
        data = '<rss>' + item + item.replace('15 Dec', '01 Dec') + item.replace(
            'the-decoder.de', 'example.com') + '</rss>'
        self.assertEqual(len(list(parse('The Decoder', data, now))), 1)

    def test_topics(self):
        items = [dict(title=name, key=name.lower(), source=source,
                      date=datetime.now(timezone.utc), url=name)
                 for source, name in zip(FEEDS, ['KI Agenten', 'OpenAI Test', 'BMW',
                                                'Batterie', 'Elektroauto', 'BMW Ladefehler My BMW'])]
        stories, issue = select(items + items)
        self.assertEqual(len(set(x['url'] for x in stories)), 5)
        self.assertEqual(issue['title'], 'BMW Ladefehler My BMW')
        with self.assertRaises(ValueError):
            select(items[:3])

    @patch('cloud.find', return_value='id')
    @patch('cloud.request')
    def test_verify(self, request, find):
        request.return_value = Mock(content=b'first')
        self.assertEqual(save({}, 'folder', 'file', 'text/plain', b'first'), b'first')
        with self.assertRaises(ValueError):
            save({}, 'folder', 'file', 'text/plain', b'second')
