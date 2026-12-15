import os
import unittest
from unittest.mock import Mock, patch

import drive


class DriveTest(unittest.TestCase):
    @patch.dict(os.environ, dict.fromkeys(
        'CLIENT_ID CLIENT_SECRET REFRESH_TOKEN INPUT_FOLDER OUTPUT_FOLDER'.split(), 'demo'))
    @patch('drive.render', side_effect=lambda text, path: path.write_bytes(b'audio'))
    @patch('drive.request')
    def test_upload(self, request, render):
        for existing in (False, True):
            replies = [Mock(), Mock(), Mock(content=b'A: Hallo\nB: Morgen'), Mock()]
            replies[0].json.return_value = {'access_token': 'demo'}
            replies[1].json.return_value = {'files': [{'id': 'script'}]}
            replies[3].json.return_value = {'files': [{'id': 'old'}] if existing else []}
            if not existing:
                replies.append(Mock(headers={'Location': 'upload'}))
            request.side_effect = replies + [Mock()]
            drive.run()
            self.assertEqual(request.call_args.args[0], 'PATCH' if existing else 'PUT')
            self.assertEqual(request.call_args.kwargs['data'], b'audio')
