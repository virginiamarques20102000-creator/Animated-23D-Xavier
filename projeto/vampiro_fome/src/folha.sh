cd /caminho/do/projeto/nv; rm -f k60/x/fo*.png; for j in 0 1 2 3; do OMP_NUM_THREADS=1 NT=1 timeout 118 v/bin/python k60/folha.py $j $1 $2 $3 2>&1 | tail -4 & done; wait
v/bin/python -c "
import cv2,numpy as np,glob
f=[cv2.imread(x) for x in sorted(glob.glob('k60/x/fo*.png'))];n=11
while len(f)%n: f.append(np.zeros_like(f[0]))
cv2.imwrite('k60/q.jpg',np.vstack([np.hstack(f[i:i+n]) for i in range(0,len(f),n)]))"
