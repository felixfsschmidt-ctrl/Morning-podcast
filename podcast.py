import os
import re
import subprocess
import tempfile
import wave
from pathlib import Path

from mutagen.mp3 import MP3
from piper_tts import PiperVoice, SynthesisConfig

RATE = 22050
MODELS = {'A': 'kerstin-medium', 'B': 'thorsten-high'}
SPOKEN = {'ChatGPT': 'Tschät Dschi Pi Ti', 'OpenAI': 'Open Äi Ai', 'BMW': 'B M W',
          'KI': 'K I', 'AI': 'Äi Ai', 'SUV': 'Ess Uh Fau', 'kWh': 'Kilowattstunden',
          'kW': 'Kilowatt', 'iX3': 'i X drei', 'iX1': 'i X eins', 'CO₂': 'C O zwei',
          'Google': 'Gugel', 'Apple': 'Äppel', 'Microsoft': 'Maikrosoft'}


def spoken(text):
    text = re.sub(r'(?<!\w)(' + '|'.join(map(re.escape, SPOKEN)) + r')(?!\w)',
                  lambda m: SPOKEN[m[0]], text)
    return text.replace('%', ' Prozent').replace(' – ', ', ').strip()


def render(script, target):
    lines = [line.partition(':') for line in script.splitlines() if line.strip()]
    if ({key for key, _, _ in lines} != {'A', 'B'} or len(script) > 16000
            or any(not body.strip() for _, _, body in lines)):
        raise ValueError('Erwartet werden beide Rollen A und B mit Text.')
    voices = {key: PiperVoice.load(f'models/de_DE-{name}.onnx')
              for key, name in MODELS.items()}
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / 'episode.wav'
        with wave.open(str(source), 'wb') as wav:
            wav.setparams((1, 2, RATE, 0, 'NONE', ''))
            for key, _, body in lines:
                text = spoken(body)
                settings = SynthesisConfig(length_scale=1.04 if key == 'A' else 1.02,
                                           noise_scale=0.58, noise_w_scale=0.68)
                for chunk in voices[key].synthesize(text, syn_config=settings):
                    wav.writeframes(chunk.audio_int16_bytes)
                    wav.writeframes(bytes(2 * int(RATE * 0.19)))
                pause = 0.10 if text.endswith('?') else 0.22
                wav.writeframes(bytes(2 * int(RATE * pause)))
            seconds = wav.getnframes() / RATE
        print(f'Rohdauer {seconds:.1f} s')
        speed = seconds / min(464, max(315, seconds))
        if not 0.8 <= speed <= 1.2:
            raise ValueError('Skriptlänge anpassen, Ziel etwa 950 Wörter.')
        filters = ['highpass=f=65', 'acompressor=threshold=0.15:ratio=2:attack=15:release=180']
        if speed != 1:
            filters.append(f'atempo={speed}')
        filters.append('loudnorm=I=-16:TP=-2:LRA=9')
        subprocess.run([os.getenv('FFMPEG', 'ffmpeg'), '-v', 'error', '-y',
                        '-i', source, '-af', ','.join(filters),
                        '-ar', '44100', '-b:a', '128k', target], check=True)
        duration = MP3(target).info.length
        print(f'MP3 {duration:.1f} s')
        if not 300 <= duration <= 480:
            raise ValueError('Laufzeit außerhalb des Zielbereichs.')


if __name__ == '__main__':
    Path('outputs').mkdir(exist_ok=True)
    render(Path('demo.txt').read_text(encoding='utf8'), 'outputs/demo.mp3')
