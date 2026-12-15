set -eu
mkdir -p work
python -m pip install defusedxml==0.7.1
curl -fsSL --retry 3 https://github.com/ggml-org/llama.cpp/releases/download/b13340/llama-b13340-bin-ubuntu-x64.tar.gz -o work/llama.tgz
echo 'd273c08b556f231d68ff9f7b971b0f69cfd359fd9ee841dd823ed82958615a81  work/llama.tgz' | sha256sum -c -
tar -xzf work/llama.tgz -C work
if [ ! -f work/brief.gguf ]; then
  curl -fsSL --retry 3 --max-time 300 https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/7dabda4d13d513e3e842b20f0d435c732f172cbe/qwen2.5-3b-instruct-q4_k_m.gguf -o work/brief.gguf
fi
echo '626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d  work/brief.gguf' | sha256sum -c -
bin="$PWD/work/llama-b13340"
LD_LIBRARY_PATH="$bin" "$bin/llama-server" -m work/brief.gguf -c 4096 -t 4 -np 1 --host 127.0.0.1 --port 8183 >work/server.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for i in {1..60}; do
  if curl -fs http://127.0.0.1:8183/health; then break; fi
  kill -0 "$pid" || { tail work/server.log; exit 1; }
  sleep 1
done
python -u brief.py
