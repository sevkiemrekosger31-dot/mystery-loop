#!/usr/bin/env bash
set -euo pipefail
sudo apt-get update -qq
sudo apt-get install -y -qq ffmpeg fonts-dejavu-core librsvg2-2 g++
python -m pip install -q 'Pillow>=10' 'numpy>=1.26' 'scipy>=1.11' requests 'websockets>=15,<17' 'kokoro-onnx==0.5.0' soundfile
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1
curl -fsSL --retry 3 "$base/kokoro-v1.0.onnx" -o model.onnx
curl -fsSL --retry 3 "$base/voices-v1.0.bin" -o voices.bin
node --version
python -c 'from kokoro_onnx import Kokoro; import loop_film, cinema.pipeline'
