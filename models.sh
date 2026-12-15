#!/usr/bin/env bash
set -euo pipefail
engine=ef339be58a778b062e1c14382347964552eae007
model=85e237c12c027371202489a0ec509ded67b5e4b5
base=https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice/resolve/$model
mkdir -p work/qengine models/qwen/speech_tokenizer
curl -fsSL --retry 3 "https://codeload.github.com/gabriele-mastrapasqua/qwen3-tts/tar.gz/$engine" |
  tar xz --strip-components=1 -C work/qengine
make -C work/qengine blas >work/build.log
cd models/qwen
for file in config.json generation_config.json tokenizer_config.json preprocessor_config.json model.safetensors vocab.json merges.txt speech_tokenizer/{config.json,configuration.json,model.safetensors,preprocessor_config.json}; do
  if [[ ! -s "$file" ]]; then
    curl -fsSL --retry 3 "$base/$file" -o "$file.part"
    mv "$file.part" "$file"
  fi
done
shasum -a 256 -c ../../voices.sha256
