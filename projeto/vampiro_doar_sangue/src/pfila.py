"""pele e roupa próprias de cada pessoa da fila"""
import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
G='k61/g3/';H='k61/t/';O='k100/t/'
SO=cv2.imread(G+'solto_d.png').astype(np.float32);PV=cv2.imread(G+'pele_vd.png').astype(np.float32);PM=cv2.imread(G+'pele_md.png').astype(np.float32);N=2048
yy,xx=np.mgrid[0:N,0:N].astype(np.float32);R0=cv2.imread(H+'roupa_h0.png').astype(np.float32)
bz=np.median(R0[300:400,800:1000].reshape(-1,3),0);lum=(R0[:820]/np.maximum(bz,1)).min(2);deb=(R0[:820,:,2]<190)   # relevo e debrum da regata
B=lambda c:np.float32(c)[::-1]*255
def pad(t,a,b,c,e=90):
    a,b,c=map(B,(a,b,c));u,v=xx%e/e,yy%e/e
    if t=='liso': return np.broadcast_to(a,(N,N,3)).copy()
    if t=='hor': m=(v<.5)
    elif t=='ver': m=(u<.5)
    elif t=='bola': m=np.hypot(((xx+(yy//e%2)*e/2)%e)/e-.5,v-.5)<.24
    elif t=='xad': k=(u<.45).astype(np.float32)*.5+(v<.45)*.5;return a+(b-a)*k[...,None]
    elif t=='flor':
        o=np.broadcast_to(a,(N,N,3)).copy();r=np.random.default_rng(int(e));
        for _ in range(int(2.6e6/e/e)):
            x,y=r.integers(0,N,2);w=r.uniform(0,6);k=b if r.random()<.6 else c
            for q in range(5): cv2.ellipse(o,(int(x+e*.28*np.cos(w+q*1.257)),int(y+e*.28*np.sin(w+q*1.257))),(int(e*.24),int(e*.15)),np.degrees(w+q*1.257),0,360,[float(z) for z in k],-1,cv2.LINE_AA)
            cv2.circle(o,(int(x),int(y)),int(e*.11),[255.]*3,-1,cv2.LINE_AA)
        return o
    elif t=='faixa': m=(v<.16)
    m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None];return a*(1-m)+b*m
def red(f,o,n): o=np.clip(o,0,255);cv2.imwrite(O+f+'.png',(o if n<2 else cv2.resize(o,(1024,1024),interpolation=cv2.INTER_AREA)).astype(np.uint8))
def roupa(n,cam,sh,de):
    o=np.full((N,N,3),235,np.float32);o[:820]=pad(*cam)[:820]*np.clip(lum,.72,1)[...,None];o[:820][deb]=B(de);o[820:]=pad(*sh)[820:];red(f'rf{n}',o,n)
def pele(n,c,cab=None,mu=False):
    S=PM if mu else PV;b=np.median(S[::8,::8].reshape(-1,3),0);o=S*(B(c)/b)
    reg=(xx>.63*N)&(xx<(.84 if mu else .79)*N)&(yy>.18*N)&(yy<.85*N) if mu else (xx>.68*N)&(xx<.786*N)&(yy>.43*N)&(yy<.60*N);m=reg&(S.max(2)<90) if mu or cab else reg&(np.abs(S-b).max(2)>9);m=cv2.GaussianBlur(cv2.dilate(m.astype(np.uint8),np.ones((7,7) if cab else (25,25))).astype(np.float32),(0,0),1 if cab else 6)[...,None]
    o=o*(1-m)+m*(B(cab) if cab else B(c))
    if mu: g=cv2.dilate(((S[...,1]>S[...,2]+30)).astype(np.uint8),np.ones((7,7)))>0;o[g]=B(c)
    red(f'pf{n}',o,n)
def vest(n,p): cv2.imwrite(O+f'rf{n}.png',cv2.resize(pad(*p)[:1536,:1536],(1024,1024),interpolation=cv2.INTER_AREA).astype(np.uint8))
p=(0,0,0);w=(.96,.94,.90)
HM={0:((.50,.31,.20),(.06,.04,.03),('flor',(.05,.50,.62),(.98,.80,.25),(.98,.45,.35),150),('liso',w,p,p),w),
1:((.36,.21,.14),(.04,.03,.03),('hor',(.45,.16,.55),(.95,.72,.20),p,150),('liso',(.16,.16,.20),p,p),(.95,.72,.2)),
3:((.88,.66,.54),(.85,.85,.85),('xad',(.86,.86,.80),(.25,.42,.62),p,110),('liso',(.42,.33,.22),p,p),(.25,.42,.62)),
4:((.78,.55,.42),None,('ver',(.80,.10,.12),w,p,150),('liso',(.08,.10,.16),p,p),(.08,.08,.10)),
6:((.42,.26,.17),(.05,.03,.02),('faixa',(.10,.42,.20),(.98,.78,.10),p,260),('hor',(.75,.12,.10),(.98,.78,.10),p,130),(.75,.1,.1)),
7:((.68,.46,.32),None,('flor',(.88,.20,.18),w,(.98,.80,.25),190),('liso',(.80,.70,.50),p,p),w),
9:((.90,.74,.66),None,('faixa',(.07,.07,.09),(.95,.15,.5),p,420),('xad',(.10,.10,.12),(.70,.10,.14),p,100),(.95,.15,.5)),
10:((.56,.37,.25),None,('faixa',(.98,.42,.05),(.90,.95,.90),p,300),('liso',(.16,.25,.42),p,p),(.9,.95,.9)),
12:((.74,.52,.38),(.12,.08,.05),('liso',(.52,.55,.60),p,p),('liso',(.20,.34,.24),p,p),(.3,.32,.36)),
13:((.95,.76,.68),None,('hor',w,(.10,.22,.50),p,90),('liso',(.92,.40,.28),p,p),(.1,.22,.5))}
MU={2:((.38,.23,.16),(.04,.03,.03),('flor',(.95,.48,.08),(.99,.85,.35),(.75,.12,.10),170)),5:((.93,.72,.60),(.86,.64,.28),('xad',(.20,.45,.78),(.75,.88,.96),p,120)),8:((.82,.62,.50),(.75,.75,.78),('bola',(.55,.42,.70),w,p,100)),11:((.58,.38,.27),(.07,.05,.04),('bola',(.78,.08,.14),w,p,150)),14:((.94,.77,.64),(.03,.03,.04),('hor',(.98,.80,.20),(.20,.55,.45),p,180))}
if __name__=='__main__':
    i=cv2.imread(G+'cab_md.a.png',-1).astype(np.float32);l=i[...,2:3]/i[...,2].max();i[...,:3]=np.clip(B((.98,.74,.34))*(.35+.75*l),0,255);cv2.imwrite(O+'cf5.a.png',i.astype(np.uint8))
    with TP(4) as x:
        for n,(c,k,a,b,d) in HM.items(): x.submit(roupa,n,a,b,d);x.submit(pele,n,c,k)
        for n,(c,k,v) in MU.items(): x.submit(vest,n,v);x.submit(pele,n,c,k,True)
