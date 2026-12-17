import os
import re
import subprocess
import tempfile
import wave
from pathlib import Path

from mutagen.mp3 import MP3

RATE = 24000
VOICES = {'A': 'serena', 'B': 'ryan'}


def spoken(text):
    text = re.sub(r'\bOpen AI\b', 'OpenAI', text)
    text = re.sub(r'\b(?:B M W|BMW)\b', 'Be Em We', text)
    return text.replace('%', ' Prozent').replace(' – ', ', ').strip()


def chunks(text):
    group = ''
    for phrase in re.split(r'(?<=[.!?])\s+(?=[A-ZÄÖÜ])', text):
        if group and len(group) + len(phrase) > 320:
            yield group
            group = ''
        group = (group + ' ' + phrase).strip()
    if group:
        yield group


def synthesize(text, speaker, path, seed):
    # Keep spoken content, native logs and process arguments out of public CI errors.
    env = {k: os.environ[k] for k in ('PATH', 'HOME', 'TMPDIR') if k in os.environ}
    env.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1')
    limit = min(90, max(9, int(len(text.split()) * 0.85 + 5)))
    for attempt in range(2):
        path.unlink(missing_ok=True)
        args = ['work/qengine/qwen_tts', '-d', 'models/qwen', '--int8', '-j', '4',
                '-l', 'German', '-s', speaker, '--temperature', '0.5',
                '--seed', str(seed + attempt), '--max-duration', str(limit),
                '-o', str(path), '--text', text]
        try:
            result = subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    timeout=360, env=env)
        except subprocess.TimeoutExpired:
            continue
        if result.returncode or not path.exists():
            continue
        with wave.open(str(path), 'rb') as segment:
            if segment.getparams()[:3] != (1, 2, RATE):
                raise ValueError('Unerwartetes Audioformat')
            seconds = segment.getnframes() / RATE
            if len(text.split()) * 0.18 < seconds < limit - 0.1:
                return segment.readframes(segment.getnframes())
    raise RuntimeError('Qwen3-TTS konnte einen Abschnitt nicht vollständig erzeugen')


def render(script, target):
    lines = [line.partition(':') for line in script.splitlines() if line.strip()]
    if ({key for key, _, _ in lines} != {'A', 'B'} or len(script) > 16000
            or any(not body.strip() for _, _, body in lines)):
        raise ValueError('Erwartet werden beide Rollen A und B mit Text.')
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / 'episode.wav'
        with wave.open(str(source), 'wb') as wav:
            wav.setparams((1, 2, RATE, 0, 'NONE', ''))
            for i, (key, _, body) in enumerate(lines, 1):
                for part in chunks(spoken(body)):
                    data = synthesize(part, VOICES[key], Path(tmp) / 'part.wav', 42 + i)
                    wav.writeframes(data)
                    wav.writeframes(bytes(2 * int(RATE * 0.09)))
                pause = 0.10 if body.endswith('?') else 0.18
                wav.writeframes(bytes(2 * int(RATE * pause)))
                print(f'Qwen3-TTS {i}/{len(lines)}', flush=True)
            seconds = wav.getnframes() / RATE
        print(f'Rohdauer {seconds:.1f} s')
        speed = seconds / min(595, max(315, seconds))
        if not 0.8 <= speed <= 1.32:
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
        if not 300 <= duration <= 600:
            raise ValueError('Laufzeit außerhalb des Zielbereichs.')


if __name__ == '__main__':
    Path('outputs').mkdir(exist_ok=True)
    render(Path('demo.txt').read_text(encoding='utf8'), 'outputs/demo.mp3')
