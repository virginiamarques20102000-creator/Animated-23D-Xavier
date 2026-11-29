#!/bin/bash
# uso: teste/render_blocos.sh worker nworkers ate   — renderiza blocos de 30 s (pula os que já existem)
cd "$(dirname "$0")/.."; w=$1; nw=$2; fim=$3
n=$(python3 -c "import math;print(math.ceil($fim/30))")
for ((i=w; i<n; i+=nw)); do
  f=out/blocos/b$(printf %03d $i).mp4; [ -s $f ] && ffprobe -v error $f >/dev/null 2>&1 && continue
  a=$((i*30)); b=$(python3 -c "print(min($fim,($i+1)*30))")
  mkdir -p /tmp/rt/w$w; TMPDIR=/tmp/rt/w$w node ../../templates/palito/ferramentas/render_playwright.mjs cena out/blocos/tmp$w.mp4 --de $a --ate $b > /tmp/rt/w$w.log 2>&1 && mv out/blocos/tmp$w.mp4 $f
done
echo FIM
