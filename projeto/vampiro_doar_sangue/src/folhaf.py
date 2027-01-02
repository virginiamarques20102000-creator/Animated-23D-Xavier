import cv2,sys,os,numpy as np
a,b,p=map(int,sys.argv[1:4]);r=[]
for i in range(a,b,p):
    q=f'k100/f/{i:05d}.jpg'
    if os.path.exists(q): x=cv2.resize(cv2.imread(q,cv2.IMREAD_REDUCED_COLOR_2),(225,400),interpolation=3);cv2.putText(x,f'{i/60:.1f}',(4,20),0,.6,(0,255,255),2);r.append(x)
while len(r)%8: r.append(np.zeros((400,225,3),np.uint8))
cv2.imwrite('k100/h3.jpg',np.vstack([np.hstack(r[i:i+8]) for i in range(0,len(r),8)]))
