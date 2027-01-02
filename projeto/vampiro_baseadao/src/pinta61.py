"""texturas novas: prédios, calçadão, areia, papel do baseado, pele e roupa dos vizinhos, pena do pombo"""
import numpy as np,cv2
B='k61/t/';r=np.random.default_rng(5);S=1024
def nz(n,s,o=1.8):
    g=np.random.default_rng(s);k=np.hypot(np.fft.fftfreq(n)[:,None],np.fft.fftfreq(n)[None])*n;F=np.fft.fft2(g.normal(0,1,(n,n)))/np.maximum(k,2.)**o;F[0,0]=0;a=np.fft.ifft2(F).real;a=np.argsort(np.argsort(a.ravel())).reshape(n,n)/(n*n-1.);return a.astype(np.float32)
def nor(h,f):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*f;dy=(np.roll(h,-1,0)-np.roll(h,1,0))*f;n=1/np.sqrt(dx*dx+dy*dy+1);return np.dstack([n*127.5+127.5,dy*n*127.5+127.5,-dx*n*127.5+127.5]).clip(0,255).astype(np.uint8)
N1,N2=nz(S,1),nz(S,2,1.1)
# prédios: 6 janelas x 8 andares por ladrilho
for k,(par,viga,jan,var) in enumerate((((196,214,226),(170,186,198),(96,70,48),1),((150,176,214),(210,222,230),(86,62,44),0),((214,208,196),(120,130,140),(120,86,52),2),((168,196,186),(222,226,226),(90,66,50),1))):
    a=np.zeros((S,S,3),np.float32)+par;ru=np.full((S,S),200,np.float32);h=np.ones((S,S),np.float32)*.6;cx,cy=S//6,S//8
    for j in range(8):
        for i in range(6):
            x,y=i*cx,j*cy;v=r.random();c=np.float32(jan)*(.55+.9*v)
            x0,x1,y0,y1=(x+26,x+cx-26,y+30,y+cy-26) if var!=2 else (x+6,x+cx-6,y+22,y+cy-34)
            gr=np.linspace(1.35,.7,y1-y0)[:,None,None];a[y0:y1,x0:x1]=c*gr;ru[y0:y1,x0:x1]=24;h[y0:y1,x0:x1]=.2
            m=(x0+x1)//2;a[y0:y1,m-3:m+3]=viga;ru[y0:y1,m-3:m+3]=140
            if r.random()<.35: q=int((y1-y0)*r.uniform(.25,.8));a[y0:y0+q,x0:m-3]=np.float32((205,214,222))*r.uniform(.7,1.);ru[y0:y0+q,x0:m-3]=200
            if var==1 or(var==0 and i%2): a[y1:y1+16,x+12:x+cx-12]=np.float32(viga)*1.02;h[y1:y1+16,x+12:x+cx-12]=1.;a[y1+16:y1+22,x+12:x+cx-12]*=.55
            if r.random()<.22: xx=x0+r.integers(0,40);a[y1+2:y1+20,xx:xx+34]=(228,228,224);a[y1+8:y1+18,xx+4:xx+30]=(150,150,150)
        a[j*cy:j*cy+7]=np.float32(viga)*.9;h[j*cy:j*cy+7]=.9
    a*=(.82+.30*N1)[...,None];su=np.repeat(nz(S,40+k)[:1],S,0)*np.linspace(.0,1,S)[:,None];a*=(1-.16*su)[...,None]
    cv2.imwrite(B+f'pre{k}.jpg',np.clip(a,0,255).astype(np.uint8),[1,94]);cv2.imwrite(B+f'pre{k}_n.jpg',nor(cv2.GaussianBlur(h,(0,0),1.2),2.2),[1,94]);cv2.imwrite(B+f'pre{k}_r.png',np.dstack([np.zeros((S,S)),ru,np.full((S,S),255.)]).astype(np.uint8))
# calçadão de ondas
y,x=np.mgrid[0:S,0:S]/S;o=(y*4+.42*np.sin(x*2*np.pi*2))%1.;m=np.clip((np.abs(o-.5)-.25)*60+.5,0,1)[...,None];p=np.clip(np.abs(np.sin(x*np.pi*64)),0,.3)/.3*np.clip(np.abs(np.sin(y*np.pi*64)),0,.3)/.3
a=(m*np.float32((222,228,232))+(1-m)*np.float32((44,42,44)))*(.72+.28*p)[...,None]*(.85+.3*N2)[...,None];cv2.imwrite(B+'calc.jpg',np.clip(a,0,255).astype(np.uint8),[1,94]);cv2.imwrite(B+'calc_n.jpg',nor(p.astype(np.float32),2.),[1,94])
# areia
h=.6*nz(S,7,1.4)+.4*N2;a=np.float32((150,196,226))*(.78+.36*h)[...,None];pe=np.zeros((S,S),np.float32)
for _ in range(150): cv2.ellipse(pe,tuple(int(v) for v in r.integers(0,S,2)),(int(r.integers(10,18)),int(r.integers(18,30))),float(r.uniform(0,180)),0,360,float(r.uniform(.4,1)),-1)
h2=h*.5-.5*cv2.GaussianBlur(pe,(0,0),4);cv2.imwrite(B+'areia.jpg',np.clip(a*(1-.10*cv2.GaussianBlur(pe,(0,0),5))[...,None],0,255).astype(np.uint8),[1,94]);cv2.imwrite(B+'areia_n.jpg',nor(cv2.GaussianBlur(h2,(0,0),1.),9.),[1,94])
# papel de seda: rugas ao comprido, emenda em espiral, fumo aparecendo por baixo
u=(x+y*1.)%1.;ru_=nz(S,11,1.5);rg=np.abs(np.sin((x*9+ru_*2.2)*np.pi*2))**6;e=np.exp(-((u-.5)/.010)**2);tb=np.clip((nz(S,12,1.0)-.62)*3,0,1)
a=np.float32((206,226,236))*(1-.16*tb-.10*rg-.26*e)[...,None]*(.92+.12*ru_)[...,None]+tb[...,None]*np.float32((-14,4,-14))
for q in(.12,.30,.48,.66,.84): a[int(q*S):int(q*S)+3]*=.93
cv2.imwrite(B+'seda.jpg',np.clip(a,0,255).astype(np.uint8),[1,95]);cv2.imwrite(B+'seda_n.jpg',nor((.6*ru_+.35*rg+.5*np.clip((u-.5)*30,0,1)*(u>.5)*(u<.56)).astype(np.float32),7.),[1,95])
# cinza
a=np.float32((150,152,156))*(.35+.95*nz(S,14,1.1))[...,None];cv2.imwrite(B+'cinza.jpg',np.clip(a,0,255).astype(np.uint8),[1,94]);cv2.imwrite(B+'cinza_n.jpg',nor(nz(S,14,1.1),16.),[1,94])
# pena
a=np.float32((168,150,142))*(.86+.24*nz(512,15,1.2))[...,None];yy,xx=np.mgrid[0:512,0:512]/512;es=np.abs(((xx*16+.5*(np.floor(yy*16)%2))%1)-.5)*2;b=(yy*16)%1;c=np.clip((b-(1-es**2)*.8)*8,0,1);a*=(.80+.20*c)[...,None];cv2.imwrite(B+'pena.jpg',np.clip(a,0,255).astype(np.uint8),[1,94])
# pele e roupa dos vizinhos (mesmo desenho do corpo)
G='k60/g3/';p=cv2.imread(G+'pele_vd.png')[...,:3].astype(np.float32);b=np.median(p.reshape(-1,3),0)
for k,c in enumerate(((78,120,176),(48,78,122),(122,166,218))): cv2.imwrite(B+f'pele_h{k}.png',np.clip(p/b*np.float32(c),0,255).astype(np.uint8))
d=cv2.imread(G+'solto_d.png')[...,:3].astype(np.float32);H_,W_=d.shape[:2];yy,xx=np.mgrid[0:H_,0:W_];br=(d.min(2)>150);ver=(d[...,2]>120)&(d[...,1]<90)&(d[...,0]<90);am=(d[...,2]>200)&(d[...,1]>120)&(d[...,0]<110);baixo=yy>H_*.41
for k,(cam,gola,sho,est) in enumerate((((30,140,250),(30,30,150),(110,60,30),(110,60,30)),((70,170,60),(40,220,250),(200,190,60),(240,240,240)),((210,120,40),(240,240,240),(60,200,240),(40,120,40)))):
    q=d.copy();q[br&~baixo]=d[br&~baixo]/245*np.float32(cam);q[ver&~baixo]=gola;q[ver&baixo]=sho;q[am]=est;pt=(yy>H_*.20)&(yy<H_*.28)&(xx>W_*.5)&(xx<W_*.62);q[pt]=np.where(ver[pt][:,None],np.float32(cam),q[pt]);cv2.imwrite(B+f'roupa_h{k}.png',np.clip(cv2.medianBlur(q.clip(0,255).astype(np.uint8),3),0,255))
print('ok')
