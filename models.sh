set -eu
mkdir -p models
for spec in kerstin/medium thorsten/high; do
  for ext in onnx onnx.json; do
    file="de_DE-${spec%/*}-${spec#*/}.$ext"
    curl -fsSL --retry 3 "https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/$spec/$file" -o "models/$file"
  done
done
shasum -a 256 -c voices.sha256
