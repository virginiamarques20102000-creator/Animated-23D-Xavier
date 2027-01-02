import numpy as np,cv2
r=np.random.default_rng(4);n=1024
def nz(g): a=r.normal(0,1,(g,g)).astype(np.float32);a=np.pad(a,((2,2),(2,2)),'wrap');b=cv2.resize(a,None,fx=n/g,fy=n/g,interpolation=cv2.INTER_CUBIC);k=int(2*n/g);return b[k:k+n,k:k+n]
# carvão vivo: células com rachadura clara
P=r.random((170,2))*n;P=np.concatenate([P+np.array([a,b])*n for a in(-1,0,1) for b in(-1,0,1)]);P=P[((P>-120)&(P<n+120)).all(1)];yy,xx=np.mgrid[0:n,0:n].astype(np.float32);xx=xx+nz(40)*9;yy=yy+nz(40)*9;d1=np.full((n,n),1e9,np.float32);d2=d1.copy()
for x,y in P: d=np.hypot(xx-x,yy-y);d2=np.minimum(d2,np.maximum(d1,d));d1=np.minimum(d1,d)
f=np.clip((d2-d1)/22,0,1);q=np.clip(.45+.28*nz(7)+.12*nz(50),0,1);h=np.clip((1-f)*1.1+q*.75-.10*f,0,1.4)
C=np.stack([.05*h**4,.06*h+.50*h**2.4,.18+.95*h],-1);C*=np.clip(.35+h,0,1.3)[...,None];cv2.imwrite('k110/t/brasa.jpg',np.clip(C*200,0,255).astype(np.uint8),[1,94])
# borda queimada do papel: preto -> marrom -> transparente em cinza
v=np.linspace(0,1,n)[:,None]+.10*nz(14)+.05*nz(60);a=np.clip(v,0,1)[...,None];K=np.array([10,12,16.]);M=np.array([24,48,92.]);cv2.imwrite('k110/t/queim.jpg',np.clip(K*(1-a)+M*a+nz(90)[...,None]*3,0,255).astype(np.uint8))
