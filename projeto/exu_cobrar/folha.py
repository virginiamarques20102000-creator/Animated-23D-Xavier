import cv2,numpy as np
A='p3/a/'
def masc(a,pts,tol):
    h,w=a.shape[:2];u=cv2.medianBlur(a,3);ff=np.zeros((h+2,w+2),np.uint8)
    for x,y in pts:
        if ff[y+1,x+1]==0 and np.abs(u[y,x].astype(int)-u[20,20]).max()<45: cv2.floodFill(u.copy(),ff,(x,y),0,(tol,)*3,(tol,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(2<<8))
    k=(ff[1:-1,1:-1]!=2).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(k);k=(l==1+np.argmax(s[1:,4])).astype(np.uint8);return cv2.erode(k,np.ones((3,3)))
P=dict(homem=('homem_72',[(20,20),(740,20),(40,700),(740,700),(740,400)],30),exu=('exu_82',[(20,20),(740,20),(20,600),(745,300)],38),mulher=('mulher_92',[(20,20),(740,20),(20,900),(745,900),(60,1250),(740,1250),(255,1260)],22))
def pega(n):
    f,p,t=P[n];a=cv2.imread(A+f+'.png');k=masc(a,p,t);o=a.astype(np.float32)
    if n=='exu':
        hs=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);H,W=k.shape;c=((hs[...,1]<45)&(hs[...,2]>70)&(hs[...,2]<190)&(k>0)).astype(np.uint8);c=cv2.morphologyEx(c,cv2.MORPH_OPEN,np.ones((3,3)));c=cv2.dilate(c,np.ones((3,3)));Y,X=np.mgrid[:H,:W]
        fita=c*((Y>168)&(Y<222)&(X>300)&(X<470));c=c*(Y>250)*(1-fita)+c*(Y<=250)*(1-fita)
        for m,cor in((c,(44,34,36)),(fita,(38,32,200))): m=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)[...,None];o=o*(1-m)+(a.max(2,keepdims=True)/150.)*np.array(cor,np.float32)*m
        # forro da capa, faixa inteira e olhos em brasa
        dif=(np.abs(a.astype(np.float32)-np.array([98,96,152],np.float32)).max(2)<34)&(k>0)&(Y>760)&((X<184)|(X>672))&~((X>78)&(X<200)&(Y>1000)&(Y<1135));dif=cv2.dilate(cv2.morphologyEx(dif.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9))),np.ones((5,5)));m=cv2.GaussianBlur(dif.astype(np.float32),(0,0),.8)[...,None];o=o*(1-m)+np.array([26,20,120])*m
        z=np.zeros((H,W),np.uint8);cv2.fillPoly(z,[np.array([(303,171),(350,178),(350,216),(303,211)],np.int32)],1);z=z*(a.max(2)<70);m=cv2.GaussianBlur(z.astype(np.float32),(0,0),.8)[...,None];o=o*(1-m)+np.array([24,18,120])*m
        pass
    return np.clip(o,0,255),k
if __name__=='__main__':
    R=[]
    for n,(c0,c1,luz) in dict(homem=((26,20,16),(70,110,150),(70,150,255)),exu=((14,10,18),(34,26,120),(50,60,255)),mulher=((30,26,30),(60,130,190),(120,190,255))).items():
        o,k=pega(n);H,W=k.shape;Y,X=np.mgrid[:H,:W].astype(np.float32);d=np.exp(-((X-W/2)**2+(Y-H*.38)**2)/(2*330**2))[...,None];b=np.array(c0)*(1-d)+np.array(c1)*d
        m=cv2.GaussianBlur(k.astype(np.float32),(0,0),1.)[...,None];g=np.clip(k-cv2.GaussianBlur(k.astype(np.float32),(0,0),9),0,1)*(k>0)
        o=o+g[...,None]*np.array(luz)*.9
        if n=='exu': b=b+0
        r=o*m+b*(1-m);R.append(np.clip(r,0,255).astype(np.uint8))
    cv2.imwrite('p3/folha.png',np.hstack(R));cv2.imwrite('p3/z.jpg',cv2.resize(np.hstack(R),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA));cv2.imwrite('p3/z2.jpg',cv2.resize(R[1][200:480,250:550],None,fx=3,fy=3))
