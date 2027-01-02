#!/bin/bash
# junta.sh prefixo saida fps maxrate [nome:quadroIni ...]  (trechos refeitos)
cd "$(dirname "$0")"; set -e; P=$1; O=$2; R=$3; M=$4; shift 4
for i in 0 1 2 3; do echo "file '${P}p$i.mp4'"; done > fl/${P}l.txt
IN="-f concat -i fl/${P}l.txt"; F="[0:v]null[v0];"; V=v0; n=1
for s in "$@"; do IFS=: read k a <<< "$s"; IN="$IN -i fl/${P}p$k.mp4"; F="$F[$n:v]setpts=PTS-STARTPTS+($a/$R)/TB[a$n];[$V][a$n]overlay=eof_action=pass[v$n];"; V="v$n"; n=$((n+1)); done
ffmpeg -v error -y $IN -i ${P}som.wav -filter_complex "${F%;}" -map "[$V]" -map $n:a -c:v libx264 -preset veryfast -crf 19 -maxrate $M -bufsize 28M -r $R -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest $O
