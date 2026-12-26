#!/bin/bash
# final.sh <segundos> <nome.mp4> : confere, junta com o som e mede (alvo < 100 MB)
cd "$(dirname "$0")/.."; set -e; v/bin/python k29/confere.py; O=entrega/$2
ffmpeg -v error -y -framerate 60 -i k29/f/%05d.jpg -i k29/som.wav -t $1 -c:v libx264 -preset fast -crf 18 -maxrate 7300k -bufsize 15M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart $O
ls -la $O; ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of csv=p=0 $O; ffmpeg -hide_banner -i $O -af volumedetect -f null - 2>&1 | grep -iE "error|corrupt|mean_vol|max_vol"
