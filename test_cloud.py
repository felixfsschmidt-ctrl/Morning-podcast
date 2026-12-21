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

    @patch('cloud.find', return_value='file')
    @patch('cloud.request')
    def test_existing_audio(self, request, find):
        from cloud import ready
        for data in (b'', b'not mp3'):
            request.return_value = Mock(content=data)
            self.assertFalse(ready({}, 'dst', 'day.mp3'))
        with patch('cloud.MP3') as mp3:
            mp3.return_value.info = Mock(length=360, sample_rate=44100)
            request.return_value = Mock(content=bytes(360 * 16000))
            self.assertTrue(ready({}, 'dst', 'day.mp3'))
            request.return_value = Mock(content=bytes(1000))
            self.assertFalse(ready({}, 'dst', 'day.mp3'))
        request.side_effect = RuntimeError('Drive unavailable')
        with self.assertRaises(RuntimeError):
            ready({}, 'dst', 'day.mp3')

    @patch.dict('os.environ', {'RECOVERY_ONLY': 'true'})
    @patch('cloud.datetime')
    @patch('cloud.request')
    def test_recovery_date(self, request, dt):
        from cloud import run
        day = dt.now.return_value.date.return_value.isoformat
        day.return_value = '2027-12-22'
        run()
        request.assert_not_called()
        day.return_value = '2026-12-22'
        with patch.dict('os.environ', dict.fromkeys(
                ['CLIENT_ID', 'CLIENT_SECRET', 'REFRESH_TOKEN'], 'demo')):
            request.side_effect = RuntimeError('token request')
            with self.assertRaisesRegex(RuntimeError, 'token request'):
                run()
