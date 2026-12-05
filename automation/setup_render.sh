#!/usr/bin/env bash
set -euo pipefail

python -m pip install -r automation/requirements-render.txt
mkdir -p "$KOKORO_DIR"

model_release=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
voice_release=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1
if [[ ! -s "$KOKORO_DIR/kokoro.onnx" ]]; then
  curl -fLsS --retry 3 "$model_release/kokoro-v1.0.onnx" -o "$KOKORO_DIR/kokoro.onnx.tmp"
  mv "$KOKORO_DIR/kokoro.onnx.tmp" "$KOKORO_DIR/kokoro.onnx"
fi
if [[ ! -s "$KOKORO_DIR/voices.bin" ]]; then
  curl -fLsS --retry 3 "$voice_release/voices-v1.0.bin" -o "$KOKORO_DIR/voices.bin.tmp"
  mv "$KOKORO_DIR/voices.bin.tmp" "$KOKORO_DIR/voices.bin"
fi
test -s /usr/share/fonts/truetype/noto/NotoColorEmoji.ttf
fc-match 'Inter Black'
