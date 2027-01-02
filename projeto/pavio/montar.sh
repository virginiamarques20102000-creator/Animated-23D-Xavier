#!/bin/bash
# uso: montar.sh PASTA_QUADROS som.wav saida.mp4 — brilho da chama, cor da referência (preto azulado levantado), grão, 1080x1920
set -e
ffmpeg -v error -y -framerate 24 -i "$1/%05d.png" -i "$2" -filter_complex "
[0:v]format=gbrp,scale=1080:1920:flags=lanczos,unsharp=5:5:0.55,split[a][b];
[b]format=gbrp,curves=all='0/0 0.62/0 0.85/0.6 1/1',scale=270:480,gblur=sigma=14,scale=1080:1920,format=gbrp[g2];[a]format=gbrp[a2];
[a2][g2]blend=all_mode=screen:all_opacity=0.55,format=gbrp,
curves=r='0/0.066 0.08/0.155 0.30/0.41 1/1':g='0/0.063 0.08/0.150 0.30/0.395 1/0.99':b='0/0.090 0.08/0.192 0.30/0.42 1/0.97',
vignette=PI/8,noise=alls=5:allf=t,fade=t=out:st=48.6:d=0.55,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx264 -preset ${PRE:-slow} -crf 17 -c:a aac -b:a 224k -movflags +faststart -shortest "$3"
