"""recorte.py — separa o desenho do fundo: enche o fundo a partir das bordas até o contorno preto"""
import cv2,numpy as np
def recorta(im,sementes,tol=16,ap=(),mantem=()):
    h,w=im.shape[:2];s=cv2.bilateralFilter(im,7,18,5);m=np.zeros((h+2,w+2),np.uint8)
    for x,y in sementes: cv2.floodFill(s.copy(),m,(int(x),int(y)),0,(tol,)*3,(tol,)*3,4|(255<<8)|cv2.FLOODFILL_MASK_ONLY|cv2.FLOODFILL_FIXED_RANGE)
    f=(m[1:-1,1:-1]>0).astype(np.uint8)
    for p in ap: cv2.fillPoly(f,[np.array(p,np.int32)],1)
    a=1-f;a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(a);k=1+np.argmax(st[1:,4]);a=(l==k).astype(np.uint8);inv=1-a;n,l,st,_=cv2.connectedComponentsWithStats(inv)
    for i in range(1,n):
        if st[i,4]<60: a[l==i]=1
    return cv2.GaussianBlur(cv2.erode(a,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),.8)
