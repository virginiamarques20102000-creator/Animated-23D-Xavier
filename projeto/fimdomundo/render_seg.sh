#!/bin/bash
# Render retomável em blocos: cada bloco é um arquivo; blocos prontos são pulados.
# uso: render_seg.sh <worker> <nworkers>   (blocos de 240 quadros a 120 q/s)
cd "$(dirname "$0")"; W=$1; NW=$2; FPS=120
BLOCOS=$(python3 -c "
b=[]
for a in range(0,4960,240): b.append((a,min(a+240,4960)))
b.append((7000,7240)); b.append((7240,7440))
print(' '.join(f'{x}-{y}' for x,y in b))")
k=0
for bl in $BLOCOS; do
  if [ $((k % NW)) -eq $W ]; then
    a=${bl%-*}; b=${bl#*-}; f=out/seg/s_$(printf %05d $a).mp4
    n=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $f 2>/dev/null)
    if [ "$n" != "$((b-a))" ]; then
      node render.mjs cena $f --fps $FPS --de $(python3 -c "print($a/$FPS)") --ate $(python3 -c "print($b/$FPS)") --crf 16 > out/seg/log_$a.txt 2>&1
    fi
  fi
  k=$((k+1))
done
echo feito > out/seg/w$W.txt
