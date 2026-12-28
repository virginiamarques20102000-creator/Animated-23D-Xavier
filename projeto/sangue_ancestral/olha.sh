#!/bin/bash
# folha rápida dos quadros prontos entre $1 e $2, a cada $3
cd "$(dirname "$0")/.."; v/bin/python - $1 $2 $3 <<'P'
import cv2,sys,os,numpy as np
a,b,c=map(int,sys.argv[1:]);F=[]
for i in range(a,b,c):
    p=f'k37/f/{i:05d}.jpg'
    if os.path.exists(p): m=cv2.resize(cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_2),(360,640),interpolation=cv2.INTER_AREA);cv2.putText(m,str(i),(8,24),0,.7,(255,255,255),2);F.append(m)
F=F[:12]
while len(F)%6: F.append(np.zeros((640,360,3),np.uint8))
cv2.imwrite('k37/y.jpg',np.vstack([np.hstack(F[r:r+6]) for r in range(0,len(F),6)]))
P
