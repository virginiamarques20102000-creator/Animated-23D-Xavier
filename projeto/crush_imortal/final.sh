#!/bin/bash
# final.sh : junta pedaços + som, duas passadas
cd "$(dirname "$0")"; set -e
for i in 0 1 2 3; do echo "file 'p$i.mp4'"; done > f/l.txt; ffmpeg -v error -y -f concat -i f/l.txt -c copy f/mudo.mp4
C="-c:v libx264 -preset fast -b:v 11000k -maxrate 26000k -bufsize 26M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -passlogfile f/pass"
ffmpeg -v error -y -i f/mudo.mp4 $C -pass 1 -an -f null -
ffmpeg -v error -y -i f/mudo.mp4 -i som.wav $C -pass 2 -c:a aac -b:a 192k -movflags +faststart -shortest $1
