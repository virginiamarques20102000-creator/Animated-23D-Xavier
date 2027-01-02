"""texturas em alta: tijolo baiano com foto por cima e relevo fundo, onda da água, cachoeira, casca de coco"""
import cv2,numpy as np,math
B='/caminho/do/projeto/nv/';O=B+'k52/t2/';F=np.float32;rg=np.random.default_rng(8)
def ru(n,e,s,ax=1.,ay=1.,k0=2.):
    """ruído que emenda, 0..1; ax/ay esticam"""
    r=np.random.default_rng(s);fx=np.fft.fftfreq(n)[None]*n*ax;fy=np.fft.fftfreq(n)[:,None]*n*ay;a=np.fft.ifft2(np.fft.fft2(r.normal(0,1,(n,n)))/np.maximum(np.hypot(fx,fy),k0)**e).real;q=np.sort(a[::8,::8].ravel());return np.interp(a,q,np.linspace(0,1,len(q))).astype(F)
def nm(h,f): gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);N=np.dstack([np.ones_like(h),gy*f,-gx*f]);N/=np.linalg.norm(N,axis=2,keepdims=True);return (N*.5+.5)*255
sv=lambda n,a:cv2.imwrite(O+n,np.clip(a,0,255).astype(np.uint8),[1,95])
n=2048;ft=cv2.resize(cv2.imread(B+'ph/tx/terracotta_floor_tiles_d.jpg'),(n,n)).astype(F);co=cv2.resize(cv2.imread(B+'ph/tx/concrete_wall_008_d.jpg'),(n,n)).astype(F);co=co/cv2.GaussianBlur(co,(0,0),60)
g=ft.mean(2);det=np.clip(g/cv2.GaussianBlur(g,(0,0),14),.6,1.4)
a=F([112,122,128])*co*(.72+.5*ru(n,1.2,1))[...,None];hh=.10+.16*ru(n,1.0,2);rr=np.full((n,n),.95,F);h=n//10;w=n//5
fi=ru(n,.7,3);me=ru(n,1.6,4)
for j in range(10):
    for i in range(-1,6):
        x0=i*w+(j%2)*w//2+int(rg.integers(-5,6))+13;y0=j*h+int(rg.integers(-4,5))+13;X0,X1,Y0,Y1=max(0,x0),min(n,x0+w-26),max(0,y0),min(n,y0+h-26)
        if X1<=X0+4: continue
        y,x=np.mgrid[Y0:Y1,X0:X1].astype(F);u=(x-x0)/(w-26);v=(y-y0)/(h-26);sl=(slice(Y0,Y1),slice(X0,X1))
        bd=np.minimum(np.minimum(u,1-u)*(w-26),np.minimum(v,1-v)*(h-26))-9*me[sl]*fi[sl];k=np.clip(bd/5,0,1)
        s=.5+.5*np.cos((v*7+.02*np.sin(x*.03))*6.283);s=np.clip(s*1.7-.55,0,1)          # friso do bloco
        t=F([66,102,176])*rg.uniform(.74,1.16)*F([rg.uniform(.80,1.2),rg.uniform(.94,1.06),1]);quei=np.clip(ru(n,1.8,20)[sl]*1.6-.9,0,1)*rg.uniform(0,.7)
        c=t*(1-.42*s)[...,None]*det[sl][...,None]*(.80+.42*fi[sl])[...,None]*(1-.55*quei)[...,None]
        a[sl]=a[sl]*(1-k[...,None])+c*k[...,None];hh[sl]=hh[sl]*(1-k)+(.92-.34*s+.10*fi[sl]+.08*det[sl])*k;rr[sl]=rr[sl]*(1-k)+(.66+.25*fi[sl])*k
sj=np.clip((ru(n,1.9,30)-.62)*4,0,1)*np.clip(fi*2.2-.7,0,1);a=a*(1-.55*sj[...,None])+F([150,162,170])*co*.55*sj[...,None];a*=(.74+.42*ru(n,2.0,31))[...,None]
sv('baiano.jpg',a);sv('baiano_n.png',nm(cv2.GaussianBlur(hh,(0,0),1.1),6.));sv('baiano_r.png',np.dstack([rr*0,rr*255,rr*0+255*np.clip(.45+.6*hh,0,1)]))
n=1024;h=.62*ru(n,3.,40,1.,1.6,6)+.30*ru(n,3.,41,1.4,1.,15)+.10*ru(n,3.,42,1,1,36);sv('agua_n.png',nm(cv2.GaussianBlur(h,(0,0),1.2),16.))
h=ru(n,1.35,50,.32,3.2,3);e=np.clip((h-.42)*2.6,0,1)**1.4;f=np.clip((ru(n,1.1,51,.5,2.4,4)-.62)*3.4,0,1);a=F([150,108,44])*(1-e[...,None])+F([255,236,214])*e[...,None];a=a*(1-f[...,None])+255*f[...,None];sv('cachoeira.jpg',a);sv('cachoeira_n.png',nm(h,7.))
y,x=np.mgrid[0:n,0:n].astype(F);v=ru(n,1.2,60,.25,2.2,4);m=ru(n,1.7,61);q=np.abs(np.sin(x/n*np.pi*6));a=F([40,150,92])*(.62+.62*v)[...,None]*(.80+.34*m)[...,None];a=a*(1-.30*(1-q)**3)[...,None];br=np.clip((m-.70)*4,0,1)*np.clip(v*2-.7,0,1);a=a*(1-.6*br[...,None])+F([58,96,128])*.6*br[...,None];cl=np.clip((ru(n,.6,62)-.955)*30,0,1);a=a*(1-.5*cl[...,None])+F([120,200,190])*.5*cl[...,None]
sv('coco.jpg',a);sv('coco_n.png',nm(.6*v+.25*q+.15*m,5.))
cv2.imwrite(B+'k52/q.jpg',np.hstack([cv2.resize(cv2.imread(O+p),(520,520),interpolation=cv2.INTER_AREA) for p in('baiano.jpg','baiano_n.png','cachoeira.jpg','coco.jpg','agua_n.png')]))
