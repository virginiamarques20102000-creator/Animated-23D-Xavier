#!/bin/bash
# mix + captions, then the colour grade -> out/final_hd.mp4
set -e
cd "$(dirname "$0")/../.."
python3 tools/finish.py tres --music videos/tres/trilha.wav --music-speed 1.0 --music-db -10
GRADE="eq=saturation=1.25:contrast=1.08:gamma=0.98,vibrance=intensity=0.2,curves=all='0/0 0.22/0.18 0.75/0.8 1/1',unsharp=5:5:0.5"
ffmpeg -v error -y -i videos/tres/out/final.mp4 -vf "fps=30,$GRADE" -c:v libx264 -crf 18 -preset medium \
  -pix_fmt yuv420p -c:a copy -movflags +faststart videos/tres/out/final_hd.mp4
echo done
