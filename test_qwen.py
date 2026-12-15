import os
import unittest
from pathlib import Path
from unittest.mock import patch
from tempfile import TemporaryDirectory
import wave

from podcast import RATE, VOICES, chunks, spoken, synthesize


class QwenTest(unittest.TestCase):
    def test_sentences(self):
        text = 'Ein einfacher Satz. ' * 35
        self.assertEqual(' '.join(chunks(text.strip())), text.strip())
        self.assertEqual(spoken('Open AI'), 'OpenAI')
        self.assertNotEqual(VOICES['A'], VOICES['B'])

    @patch.dict(os.environ, {'REFRESH_TOKEN': 'test'})
    def test_audio_and_privacy(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'test.wav'
            def fake(args, **kwargs):
                self.assertNotIn('REFRESH_TOKEN', kwargs['env'])
                self.assertIn('German', args)
                with wave.open(str(path), 'wb') as out:
                    out.setparams((1, 2, RATE, 0, 'NONE', ''))
                    out.writeframes(bytes(RATE*2))
                return type('Result', (), {'returncode': 0})
            with patch('podcast.subprocess.run', side_effect=fake):
                self.assertEqual(len(synthesize('Guten Morgen', 'ryan', path, 42)), RATE*2)
