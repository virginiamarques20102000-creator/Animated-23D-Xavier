#!/bin/bash
# monta o estúdio numa pasta nova: bash montar.sh /pasta/do/estudio
set -e
D=$(realpath -m "$1"); K=$(cd "$(dirname "$0")" && pwd)
[ -z "$1" ] && { echo "uso: montar.sh <pasta>"; exit 1; }
[ -e "$D/k29" ] && { echo "já existe $D/k29; escolha outra pasta"; exit 1; }
mkdir -p "$D"; cp -r "$K"/{k29,d8,cmu,k25,tts.py} "$D"/; mkdir -p "$D"/{entrega,k29/f}
grep -rl '@RAIZ@' "$D"/k29 "$D"/d8 "$D"/tts.py | xargs sed -i "s#@RAIZ@#$D#g"
cd "$D"; python3 -m venv v; v/bin/pip -q install skia-python opencv-python-headless numpy scipy numba faster-whisper requests
command -v ffmpeg >/dev/null || echo "FALTA ffmpeg (apt-get install -y ffmpeg)"
b=https://incompetech.com/music/royalty-free/mp3-royaltyfree
for m in "Echoes of Time" "Anxiety" "Ghost Processional" "Nightmare Machine" "Unseen Horrors" "Long Note Two" "Darkest Child" "The Dread" "Ossuary 6 - Air" "The House of Leaves"; do
  curl -sfL -m 90 -o "k25/sfx/mk_$(echo "$m" | tr -d ' -').mp3" "$b/${m// /%20}.mp3" || echo "não baixou: $m" & done; wait
echo "pronto: $D"
