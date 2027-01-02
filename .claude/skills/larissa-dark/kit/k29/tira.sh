# tira.sh saida q1 q2 … : quadros prontos lado a lado
o=$1; shift; v/bin/python -c "
import cv2,numpy as np,sys
F=[cv2.resize(cv2.imread(f'k29/f/{int(i):05d}.jpg'),(360,640),interpolation=cv2.INTER_AREA) for i in sys.argv[1:]];n=8;F+= [F[0]*0]*(-len(F)%n);cv2.imwrite('k29/$o.jpg',np.vstack([np.hstack(F[i:i+n]) for i in range(0,len(F),n)]))" "$@"
