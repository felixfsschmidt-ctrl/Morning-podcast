set -eu
mkdir -p models
for voice in kerstin thorsten; do
  for ext in onnx onnx.json; do
    file="de_DE-$voice-low.$ext"
    curl -fsSL --retry 3 "https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/$voice/low/$file" -o "models/$file"
  done
done
shasum -a 256 -c voices.sha256
