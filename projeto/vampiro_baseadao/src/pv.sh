# pv.sh SUB CEL "cena:x cena:x" ...  — um processo por grupo; monta k61/q.jpg
cd /caminho/do/projeto/nv; S=$1; C=$2; shift 2; i=0; rm -f k61/z?.jpg
for g in "$@"; do i=$((i+1)); (CEL=$C SUB=$S OMP_NUM_THREADS=1 timeout 118 v/bin/python k61/filme.py c z$i $g 2>&1 | tail -4 | cut -c1-600)& done; wait
v/bin/python -c "
import cv2,numpy as np,glob
a=[cv2.imread(f) for f in sorted(glob.glob('k61/z?.jpg'))];n=len(a)
if n==4 and len({x.shape for x in a})==1: a=[np.vstack([np.hstack(a[:2]),np.hstack(a[2:])])]
cv2.imwrite('k61/q.jpg',np.hstack(a))"
