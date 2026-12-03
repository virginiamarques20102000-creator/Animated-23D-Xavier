#!/bin/bash
# renderiza o vídeo em pedaços de 60 s (resiste a reinícios: pedaços prontos são pulados). uso: ./render_pedacos.sh <worker> <nworkers>
cd "$(dirname "$0")"; W=$1; N=$2; DUR=1026; PED=60
for ((i=W; i*PED<DUR; i+=N)); do o=$(printf "out/c_%02d.mp4" $i); de=$((i*PED)); ate=$(( (i+1)*PED < DUR ? (i+1)*PED : DUR ))
  if [ -f "$o" ] && ffprobe -v error -show_entries format=duration -of csv=p=0 "$o" >/dev/null 2>&1; then continue; fi
  node render.mjs "$o.tmp.mp4" --fps 120 --de $de --ate $ate > /tmp/claude-0/ped_$i.log 2>&1 && mv "$o.tmp.mp4" "$o"; done
