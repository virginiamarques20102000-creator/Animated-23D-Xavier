#!/bin/bash
# ver.sh cena:.5 ... : 4 processos, folha em k29/z.jpg (9 por linha)
cd "$(dirname "$0")/.."; export S2=${S2:-.5} OPENBLAS_NUM_THREADS=1; rm -f k29/zz*.jpg; A=("$@"); n=${#A[@]}; p=$(( (n+3)/4 )); for k in 0 1 2 3; do B_=("${A[@]:$((k*p)):$p}"); [ ${#B_[@]} -gt 0 ] && v/bin/python k29/filme.py c zz$k "${B_[@]}" & done; wait
v/bin/python - <<'P'
import cv2,numpy as np,glob
I=np.hstack([cv2.imread(f) for f in sorted(glob.glob('k29/zz*.jpg'))]);n=I.shape[1]//360;c=9 if n>10 else n;I=np.hstack([I,np.zeros((640,(-n%c)*360,3),np.uint8)]);cv2.imwrite('k29/z.jpg',np.vstack([I[:,i*360*c:(i+1)*360*c] for i in range(I.shape[1]//(360*c))]))
P
