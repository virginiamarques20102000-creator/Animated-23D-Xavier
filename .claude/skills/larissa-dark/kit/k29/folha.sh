cd @RAIZ@; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 S2=.6666667; o=$1; shift; n=$#; q=$(( (n+3)/4 )); a=("$@")
for i in 0 1 2 3; do v/bin/python k29/filme.py c z$i "${a[@]:$((i*q)):$q}" & done; wait
v/bin/python -c "
import cv2,numpy as np,sys
X=[cv2.imread(f'k29/z{i}.jpg') for i in range(4)];w=max(x.shape[1] for x in X);cv2.imwrite('k29/$o.jpg',np.vstack([np.hstack([x,np.zeros((640,w-x.shape[1],3),np.uint8)]) for x in X]))"
