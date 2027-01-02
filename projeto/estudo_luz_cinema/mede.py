"""mede.py <video> <saida.npz> — métricas de gráfico quadro a quadro (luz, cor, contraste, névoa, foco, movimento)"""
import cv2,sys,numpy as np
cv2.setNumThreads(2);c=cv2.VideoCapture(sys.argv[1]);fps=c.get(5);pas=max(1,round(fps/30));R=[];ant=None;i=0
yy,xx=np.mgrid[0:640,0:360];rr=np.hypot((xx-180)/180,(yy-320)/320);cen=rr<.45;can=rr>1.12
while True:
    ok,f=c.read()
    if not ok: break
    i+=1
    if (i-1)%pas: continue
    m=cv2.resize(f,(360,640),interpolation=cv2.INTER_AREA);x=m[...,::-1].astype(np.float32)/255;Y=x@np.float32([.2126,.7152,.0722]);p=np.percentile(Y,[1,5,25,50,75,95,99])
    L=cv2.cvtColor(x,cv2.COLOR_RGB2LAB);a,b=L[...,1],L[...,2];C=np.hypot(a,b);so=Y<=p[2];al=Y>=p[4];h=cv2.cvtColor(x,cv2.COLOR_RGB2HSV)
    g=Y;lap=cv2.Laplacian(g,cv2.CV_32F);bl=np.abs(lap).reshape(16,40,9,40).mean((1,3))   # nitidez em 144 blocos
    loc=np.sqrt(np.maximum(0,cv2.blur(g*g,(31,31))-cv2.blur(g,(31,31))**2)).mean()
    q=cv2.resize(cv2.cvtColor(m,cv2.COLOR_BGR2GRAY),(180,320),interpolation=cv2.INTER_AREA);mv=ex=0
    if ant is not None:
        F=cv2.calcOpticalFlowFarneback(ant,q,None,.5,3,21,2,5,1.1,0);n=np.hypot(F[...,0],F[...,1])*6;mv=np.median(n);X_,Y_=np.meshgrid(np.arange(180)-90,np.arange(320)-160);ex=((F[...,0]*X_+F[...,1]*Y_)/(np.hypot(X_,Y_)+20)).mean()*6
    ant=q
    R.append([*p,Y.mean(),h[...,1].mean(),C.mean(),a[so].mean(),b[so].mean(),a[al].mean(),b[al].mean(),(Y<.02).mean(),(Y>.97).mean(),np.percentile(bl,95),np.median(bl),loc,mv,ex,Y[can].mean()/max(.01,Y[cen].mean()),Y[:213].mean(),Y[213:426].mean(),Y[426:].mean()])
np.savez(sys.argv[2],R=np.array(R,np.float32),fps=fps/pas);print(len(R),fps)
