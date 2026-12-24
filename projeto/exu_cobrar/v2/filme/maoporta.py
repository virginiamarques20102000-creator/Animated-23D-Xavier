import cv2,numpy as np,os
A='p6/a/';o=A+'orig_mao_porta.png'
if not os.path.exists(o): cv2.imwrite(o,cv2.imread(A+'mao_porta.png'))
im=cv2.imread(o);h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int);print(im[600,300],h[600,300],im[300,200],h[300,200],im[300,700],h[300,700])
m=np.zeros((1024,1024),np.uint8);cv2.fillPoly(m,[np.array([(296,470),(330,455),(470,452),(540,500),(562,570),(556,630),(545,690),(470,724),(400,724),(345,680),(258,636)])],255);f=((m>0)&(h[...,1]>85)&(h[...,0]<13)).astype(np.uint8)*255;f=cv2.dilate(f,np.ones((3,3),np.uint8));f=cv2.GaussianBlur(f,(0,0),1.2).astype(np.float32)[...,None]/255
o2=im*(1-f)+im*np.array([.42,.50,.66])*f;cv2.imwrite(A+'mao_porta.png',np.clip(o2,0,255).astype(np.uint8));cv2.imwrite('p6/m.jpg',np.hstack([im,o2.astype(np.uint8)])[::2,::2])
