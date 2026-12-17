import unittest
from unittest.mock import patch, Mock

from cloud import save, split_document, wait_for_script


class CloudTests(unittest.TestCase):
    def setUp(self):
        self.data = ('2026-12-15\nA: Hallo\nB: Guten Morgen\n---QUELLEN---\n' +
                     '\n'.join(f'https://example.org/{i}' for i in range(5))).encode()

    def test_only_dialog_is_spoken(self):
        script, refs = split_document(self.data, '2026-12-15')
        self.assertEqual(script, b'A: Hallo\nB: Guten Morgen')
        self.assertEqual(len(refs.splitlines()), 5)

    @patch('cloud.time.sleep')
    @patch('cloud.request')
    def test_retry(self, request, sleep):
        request.side_effect = [Mock(content=b'old'), Mock(content=self.data)]
        self.assertEqual(wait_for_script({}, 'doc', '2026-12-15', 2),
                         split_document(self.data, '2026-12-15'))
        sleep.assert_called_once_with(60)
        request.side_effect = [Mock(content=b'old')] * 2
        with self.assertRaises(ValueError):
            wait_for_script({}, 'doc', '2026-12-15', 2)

    def test_archive(self):
        combined = self.data + b'\n---ENDE---\n\n' + self.data.replace(b'Hallo', b'Alt')
        self.assertEqual(split_document(combined, '2026-12-15'),
                         split_document(self.data, '2026-12-15'))

    def test_stale_or_incomplete(self):
        with self.assertRaises(ValueError):
            split_document(self.data, '2026-12-16')
        with self.assertRaises(ValueError):
            split_document(self.data.split(b'---')[0], '2026-12-15')

    @patch('cloud.find', return_value='id')
    @patch('cloud.request')
    def test_verify(self, request, find):
        request.return_value = Mock(content=b'first')
        self.assertEqual(save({}, 'folder', 'file', 'text/plain', b'first'), b'first')
        with self.assertRaises(ValueError):
            save({}, 'folder', 'file', 'text/plain', b'second')
