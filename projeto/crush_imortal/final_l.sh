#!/bin/bash
# junta pedaços, sobrepõe trechos refeitos (nome:quadro inicial:quadro final) e põe o som
cd "$(dirname "$0")"; set -e
for i in 0 1 2 3; do echo "file 'p$i.mp4'"; done > fl/l.txt
IN="-f concat -i fl/l.txt"; F=""; P="0:v"; n=1
for s in x:7352:7414 a:360:405 b:12283:12332 c:12374:12520 d:12520:12667; do IFS=: read k a b <<< "$s"
IN="$IN -itsoffset $(node -p "($a/30).toFixed(6)") -i fl/p$k.mp4"; F="$F[$P][$n:v]overlay=eof_action=pass:enable='between(n,$a,$((b-1)))'[v$n];"; P="v$n"; n=$((n+1)); done
ffmpeg -v error -stats -y $IN -i som_l.wav -filter_complex "${F%;}" -map "[$P]" -map $n:a -c:v libx264 -preset veryfast -crf 19 -maxrate 14000k -bufsize 28M -r 30 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest $1
