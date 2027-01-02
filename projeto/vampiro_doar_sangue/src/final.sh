#!/bin/bash
# final.sh <segundos> <nome.mp4> : confere, junta com o som e mede (alvo < 100 MB)
cd "$(dirname "$0")/.."; set -e; O=entrega/$2
# duas passadas: tamanho previsível (~88 MB em 100 s) e folga para os trechos agitados (susto) não quadricularem
C="-c:v libx264 -preset fast -b:v ${3:-6800k} -maxrate 26000k -bufsize 26M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -passlogfile k100/pass"
ffmpeg -v error -y -framerate 60 -i k100/f/%05d.jpg -t $1 $C -pass 1 -an -f null -
ffmpeg -v error -y -framerate 60 -i k100/f/%05d.jpg -i k100/som.wav -t $1 $C -pass 2 -af aresample=192000,alimiter=limit=.75:level=false:attack=3:release=50,aresample=48000 -c:a aac -aac_coder fast -b:a 256k -movflags +faststart $O
ls -la $O; ffprobe -v error -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames,duration -of csv=p=0 $O; ffmpeg -hide_banner -i $O -af volumedetect -f null - 2>&1 | grep -iE "error|corrupt|mean_vol|max_vol"
