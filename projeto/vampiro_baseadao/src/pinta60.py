"""texturas novas: crosta de coxinha, boca do bicho, casca de pastel, pedra com musgo"""
import numpy as np,cv2
from scipy.spatial import cKDTree
r=np.random.default_rng(5);N=2048
def nz(k): a=r.random((k,k)).astype(np.float32);a=np.pad(a,((0,1),(0,1)),'wrap');return cv2.resize(a,(N,N),interpolation=cv2.INTER_CUBIC)
def cel(n,e=1.):
    P=r.random((n,2))*N;Q=np.concatenate([P+[a*N,b*N] for a in(-1,0,1) for b in(-1,0,1)]);y,x=np.mgrid[0:N:2,0:N:2];d,i=cKDTree(Q).query(np.stack([x.ravel(),y.ravel()],1),k=1,workers=4);R=(N/np.sqrt(n))*.62*(.55+.6*r.random(n))[i%n];h=np.sqrt(np.clip(1-(d/R)**2,0,1))*(.6+.4*r.random(n))[i%n];return cv2.resize(h.reshape(N//2,N//2).astype(np.float32),(N,N))
def normal(h,f): gx=(np.roll(h,-1,1)-np.roll(h,1,1))*f;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*f;n=np.dstack([np.ones_like(h),-gy*-1,-gx]);n/=np.linalg.norm(n,axis=2,keepdims=True);return ((n*.5+.5)*255).astype(np.uint8)
g=.45*nz(5)+.3*nz(13)+.25*nz(40);c1=cel(2600);c2=cel(11000);h=np.maximum(c1,c2*.55)*.8+.2*nz(300)
t=np.clip(.55*h+.6*(g-.5)+.22,0,1)[...,None];A=np.float32([10,42,112]);M=np.float32([28,112,206]);C=np.float32([96,186,244]);k=np.where(t<.5,A+(M-A)*t*2,M+(C-M)*(t*2-1));q=np.clip((nz(9)-.62)/.12,0,1)[...,None]*.5;k=k*(1-q)+k*q*np.float32([.35,.45,.6]);cv2.imwrite('k61/t/crosta.jpg',np.clip(k,0,255).astype(np.uint8),[1,93]);cv2.imwrite('k61/t/crosta_n.png',normal(cv2.GaussianBlur(h,(0,0),1.3),9.));cv2.imwrite('k61/t/crosta_h.png',(cv2.resize(cv2.GaussianBlur(h,(0,0),3),(512,512),interpolation=cv2.INTER_AREA)*255).astype(np.uint8))
ru=np.clip(.62-.35*g+.25*(1-h),0,1);cv2.imwrite('k61/t/crosta_r.png',np.dstack([ru*0,ru,h*.5+.5])*255)
# boca: carne vermelha molhada com veios
v=np.abs(nz(14)-.5)+.5*np.abs(nz(33)-.5);v=1-np.clip(v*4,0,1);b=np.float32([22,14,96])*(.6+.6*g[...,None])+v[...,None]*np.float32([40,40,95]);cv2.imwrite('k61/t/boca.jpg',np.clip(b,0,255).astype(np.uint8));cv2.imwrite('k61/t/boca_n.png',normal(cv2.GaussianBlur(v+.5*nz(60),(0,0),3),14.))
# pedra com musgo: mistura das fotos
a=cv2.resize(cv2.imread('ph/tx/mossy_rock_d.jpg'),(N,N)).astype(np.float32);l=cv2.resize(cv2.imread('ph/tx/leafy_grass_d.jpg'),(N,N)).astype(np.float32);m=cv2.GaussianBlur(np.clip((nz(7)*.6+nz(21)*.4-.44)/.12,0,1),(0,0),2)[...,None];cv2.imwrite('k61/t/chaom.jpg',(a*(1-m)+l*m*np.float32([.9,1.05,.85])).clip(0,255).astype(np.uint8),[1,92]);a=cv2.resize(cv2.imread('ph/tx/mossy_rock_n.jpg'),(N,N)).astype(np.float32);l=cv2.resize(cv2.imread('ph/tx/leafy_grass_n.jpg'),(N,N)).astype(np.float32);cv2.imwrite('k61/t/chaom_n.jpg',(a*(1-m)+l*m).astype(np.uint8),[1,95])
print('ok')
