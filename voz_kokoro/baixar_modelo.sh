#!/bin/bash
# Baixa o modelo Kokoro (325 MB, Apache 2.0) e copia as vozes salvas no repositório para /tmp/kokoro.
set -e; D=/tmp/kokoro; mkdir -p $D; cd "$(dirname "$0")"
pip install -q kokoro-onnx soundfile faster-whisper
[ -f $D/model.onnx ] || curl -sSLf -o $D/model.onnx https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/onnx/model.onnx
cp *.bin $D/; rm -f $D/voices.npz; echo "pronto: python3 voz_kokoro/kokoro_voz.py roteiro.txt saida.wav bm_george 0.86"
