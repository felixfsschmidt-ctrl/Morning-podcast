import os
import subprocess
import tempfile
import wave
from pathlib import Path

from mutagen.mp3 import MP3
from piper_tts import PiperVoice


def render(script, target):
    lines = [line.partition(':') for line in script.splitlines() if line.strip()]
    if ({key for key, _, _ in lines} != {'A', 'B'} or len(script) > 16000
            or any(not body.strip() for _, _, body in lines)):
        raise ValueError('Erwartet werden beide Rollen A und B mit Text.')
    voices = {key: PiperVoice.load(f'models/de_DE-{name}-low.onnx')
              for key, name in [('A', 'kerstin'), ('B', 'thorsten')]}
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / 'episode.wav'
        with wave.open(str(source), 'wb') as wav:
            wav.setparams((1, 2, 16000, 0, 'NONE', ''))
            for key, _, body in lines:
                for chunk in voices[key].synthesize(body.strip()):
                    wav.writeframes(chunk.audio_int16_bytes)
                    wav.writeframes(bytes(6400))
                wav.writeframes(bytes(9600))
            seconds = wav.getnframes() / 16000
        print(f'Rohdauer {seconds:.1f} s')
        speed = seconds / min(460, max(320, seconds))
        if not 0.8 <= speed <= 1.2:
            raise ValueError('Skriptlänge anpassen, Ziel etwa 800 Wörter.')
        subprocess.run([os.getenv('FFMPEG', 'ffmpeg'), '-v', 'error', '-y',
                        '-i', source, '-af', f'atempo={speed},loudnorm=I=-16:TP=-2',
                        '-ar', '32000', '-b:a', '96k', target], check=True)
        duration = MP3(target).info.length
        print(f'MP3 {duration:.1f} s')
        if not 300 <= duration <= 480:
            raise ValueError('Laufzeit außerhalb des Zielbereichs.')


if __name__ == '__main__':
    Path('outputs').mkdir(exist_ok=True)
    render(Path('demo.txt').read_text(encoding='utf8'), 'outputs/demo.mp3')
