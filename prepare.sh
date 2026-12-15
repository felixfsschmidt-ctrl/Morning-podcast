set -eu
mkdir -p work
python -m pip install defusedxml==0.7.1 'https://github.com/abetlen/llama-cpp-python/releases/download/v0.3.19/llama_cpp_python-0.3.19-cp311-cp311-linux_x86_64.whl#sha256=bf993a7c49fa2c71d851aadc6ad7d26149109dbb87f4466326d8fa60c49148c7'
if [ ! -f work/brief.gguf ]; then
  curl -fsSL --retry 3 --max-time 300 https://huggingface.co/Qwen/Qwen2.5-3B-Instruct-GGUF/resolve/7dabda4d13d513e3e842b20f0d435c732f172cbe/qwen2.5-3b-instruct-q4_k_m.gguf -o work/brief.gguf
fi
echo '626b4a6678b86442240e33df819e00132d3ba7dddfe1cdc4fbb18e0a9615c62d  work/brief.gguf' | sha256sum -c -
python -u brief.py
