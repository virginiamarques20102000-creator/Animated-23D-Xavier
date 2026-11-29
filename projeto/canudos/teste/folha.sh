#!/bin/bash
# uso: teste/folha.sh nome t1,t2,...  (12 fotos max) -> teste/nome.jpg
cd "$(dirname "$0")/.."; rm -rf teste/$1; TMPDIR=/tmp/rt node ../../templates/palito/ferramentas/render_playwright.mjs cena teste/$1 --fotos $2 >/dev/null 2>&1
L=$(ls teste/$1/foto_*.png | sort -t_ -k2 -n); n=$(echo $L | wc -w); f=""; for i in $(seq 0 $((n-1))); do f="$f[$i]scale=360:640[s$i];"; done
row1=""; row2=""; for i in $(seq 0 $((n-1))); do if [ $i -lt 6 ]; then row1="$row1[s$i]"; else row2="$row2[s$i]"; fi; done
n1=$(( n<6 ? n : 6 )); n2=$((n-6))
if [ $n2 -gt 0 ]; then while [ $n2 -lt 6 ]; do f="$f color=black:s=360x640:d=1[z$n2];"; row2="$row2[z$n2]"; n2=$((n2+1)); done; f="$f${row1}hstack=6[a];${row2}hstack=6[b];[a][b]vstack"; else f="$f${row1}hstack=$n1"; fi
ffmpeg -v error -y $(for x in $L; do echo -i $x; done) -filter_complex "$f" -frames:v 1 teste/$1.jpg
