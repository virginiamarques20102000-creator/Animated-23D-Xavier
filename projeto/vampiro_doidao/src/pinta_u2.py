"""texturas em alta: tijolo baiano com foto por cima e relevo fundo, onda da água, cachoeira, casca de coco"""
import cv2,numpy as np,math
B='/caminho/do/projeto/nv/';O=B+'k52/t2/';F=np.float32;rg=np.random.default_rng(8)
def ru(n,e,s,ax=1.,ay=1.,k0=2.):
    """ruído que emenda, 0..1; ax/ay esticam"""
    r=np.random.default_rng(s);fx=np.fft.fftfreq(n)[None]*n*ax;fy=np.fft.fftfreq(n)[:,None]*n*ay;a=np.fft.ifft2(np.fft.fft2(r.normal(0,1,(n,n)))/np.maximum(np.hypot(fx,fy),k0)**e).real;q=np.sort(a[::8,::8].ravel());return np.interp(a,q,np.linspace(0,1,len(q))).astype(F)
def nm(h,f): gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);N=np.dstack([np.ones_like(h),gy*f,-gx*f]);N/=np.linalg.norm(N,axis=2,keepdims=True);return (N*.5+.5)*255
sv=lambda n,a:cv2.imwrite(O+n,np.clip(a,0,255).astype(np.uint8),[1,95])
n=1024;h=.62*ru(n,3.,40,1.,1.6,6)+.30*ru(n,3.,41,1.4,1.,15)+.10*ru(n,3.,42,1,1,36);sv('agua_n.png',nm(cv2.GaussianBlur(h,(0,0),1.2),16.))
h=ru(n,1.35,50,.32,3.2,3);e=np.clip((h-.42)*2.6,0,1)**1.4;f=np.clip((ru(n,1.1,51,.5,2.4,4)-.62)*3.4,0,1);a=F([150,108,44])*(1-e[...,None])+F([255,236,214])*e[...,None];a=a*(1-f[...,None])+255*f[...,None];sv('cachoeira.jpg',a);sv('cachoeira_n.png',nm(h,7.))
y,x=np.mgrid[0:n,0:n].astype(F);v=ru(n,1.2,60,.25,2.2,4);m=ru(n,1.7,61);q=np.abs(np.sin(x/n*np.pi*6));a=F([40,150,92])*(.62+.62*v)[...,None]*(.80+.34*m)[...,None];a=a*(1-.30*(1-q)**3)[...,None];br=np.clip((m-.70)*4,0,1)*np.clip(v*2-.7,0,1);a=a*(1-.6*br[...,None])+F([58,96,128])*.6*br[...,None];cl=np.clip((ru(n,.6,62)-.955)*30,0,1);a=a*(1-.5*cl[...,None])+F([120,200,190])*.5*cl[...,None]
sv('coco.jpg',a);sv('coco_n.png',nm(.6*v+.25*q+.15*m,5.))
cv2.imwrite(B+'k52/q.jpg',np.hstack([cv2.resize(cv2.imread(O+p),(520,520),interpolation=cv2.INTER_AREA) for p in('cachoeira.jpg','coco.jpg','agua_n.png')]))
