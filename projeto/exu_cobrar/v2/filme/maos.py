import cv2,numpy as np
A='/tmp/claude-0/s/651813703852/scratchpad/p6/a/';im=cv2.imread(A+'maos_1.png').astype(np.float32);hs=cv2.cvtColor(im.astype(np.uint8),cv2.COLOR_BGR2HSV);h,w=im.shape[:2];X=np.mgrid[:h,:w][1];Y=np.mgrid[:h,:w][0]
sk=((hs[...,1]>42)&(hs[...,2]>90)&(hs[...,0]<25)).astype(np.float32);sk=cv2.GaussianBlur(sk,(0,0),1)[...,None];im=im*(1-sk)+im*np.array([.52,.58,.72])*sk
m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.array([(0,0),(110,110),(240,200),(250,262),(212,262),(120,420),(70,560),(140,600),(90,720),(0,680)],np.int32)],255);m=(cv2.GaussianBlur(m,(0,0),2)/255.*np.clip((im.mean(2)-60)/60,0,1))[...,None];im=im*(1-m)+im*np.array([.74,.66,.62])*m
cv2.imwrite(A+'maos_2.png',np.clip(im,0,255).astype(np.uint8))
