"""olhos.py — íris colorida e brilho nos olhos (igual aos do Rei e do samurai)"""
import cv2,numpy as np,os
A='/tmp/claude-0/s/651813703852/scratchpad/p6/a/'
def iris(n,olhos,c1,c2):
    o=A+'orig_'+n+'.png';f=A+'x_'+n+'.png'
    if not os.path.exists(o): cv2.imwrite(o,cv2.imread(f))
    im=cv2.imread(o);dk=(im.max(2)<75).astype(np.uint8)*255
    for x,y,R,p in olhos:
        L=im.copy();q=lambda X,Y,r,c:cv2.circle(L,(int(X*16),int(Y*16)),int(r*16),c,-1,cv2.LINE_AA,4)
        q(x,y,R,c1);q(x,y+R*.22,R*.70,c2)
        for k in range(18): a=k*.349;cv2.line(L,(int((x+math_c(a)*R*.55)*16),int((y+math_s(a)*R*.55)*16)),(int((x+math_c(a)*R*.95)*16),int((y+math_s(a)*R*.95)*16)),tuple(int(v*.6) for v in c1),2,cv2.LINE_AA,4)
        q(x,y,p,(14,10,14))
        m=np.zeros(dk.shape,np.uint8);cv2.circle(m,(int(x),int(y)),int(R)+1,255,-1,cv2.LINE_AA);m=np.minimum(m,cv2.dilate(dk,np.ones((13,13))));m=cv2.GaussianBlur(m,(0,0),.8)[...,None]/255.;im=(im*(1-m)+L*m).astype(np.uint8);cv2.circle(im,(int(x-R*.36),int(y-R*.36)),max(3,int(R*.24)),(255,253,250),-1,cv2.LINE_AA)
    cv2.imwrite(f,im)
from math import cos as math_c,sin as math_s
iris('medo_1',[(679,680,27,12),(973,680,27,12)],(46,86,140),(70,130,190))
iris('exu_1',[(668,1136,15,7),(988,1132,15,7)],(30,110,205),(60,170,250))
