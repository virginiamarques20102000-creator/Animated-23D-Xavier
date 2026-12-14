#!/bin/bash
# mix + captions, then the colour grade (same look as milhao60) -> out/final_hd.mp4
set -e
cd "$(dirname "$0")/../.."
python3 tools/finish.py vidro --music videos/vidro/trilha.wav --music-speed 1.0 --music-db -9
GRADE="eq=saturation=1.3:contrast=1.12:gamma=0.97,vibrance=intensity=0.22,colorbalance=rm=-0.04:rh=-0.05:bh=0.04,curves=all='0/0 0.22/0.16 0.75/0.8 1/1',unsharp=5:5:0.55"
ffmpeg -v error -y -i videos/vidro/out/final.mp4 -vf "fps=30,$GRADE" -c:v libx264 -crf 18 -preset medium \
  -pix_fmt yuv420p -c:a copy -movflags +faststart videos/vidro/out/final_hd.mp4
echo done
