# folha.sh saida t1..t20: 4 processos, folha de 10 colunas
cd /tmp/claude-0/s/651813703852/scratchpad; o=$1; shift; i=0; p=""; A=("$@"); n=$(( (${#A[@]}+3)/4 ))
for k in 0 1 2 3; do v/bin/python d8/filme.py v z$k ${A[@]:$((k*n)):$n} & done; wait
v/bin/python -c "
import cv2,numpy as np;a=[cv2.imread(f'p6/z{k}.jpg') for k in range(4)];w=max(x.shape[1] for x in a);a=[np.pad(x,((0,0),(0,w-x.shape[1]),(0,0))) for x in a];cv2.imwrite('p6/$o.jpg',np.vstack([np.hstack(a[:2]),np.hstack(a[2:])]))"
