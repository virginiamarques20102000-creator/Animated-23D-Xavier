"""som.py — trilha de suspense (Kevin MacLeod, CC BY) + efeitos gravados (CC0) + vozes"""
import numpy as np,subprocess,sys
from math import sin as math_sin
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
B='/tmp/claude-0/s/651813703852/scratchpad/k28/';S='/tmp/claude-0/s/651813703852/scratchpad/k25/sfx/';SR=48000;D=99.6;N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR
VOZ=dict(n0_0=.4,n1_1=8.3,c0_1=15.7,n3_1=21.5,s0_2=25.2,n4_0=32.7,n5_1=35.2,n6_1=42.6,k0_3=48.6,n7_1=52.4,s1_0=59.6,g0_1=65.2,n9_1=72.1,s3_2=76.5,n10_1=81.5,k1_2=86.1,n11_0=88.9,s2_0=93.7)

import json
A_=[(0,'a1'),(1.7,'a2'),(3.35,'a3'),(4.7,'a4'),(7.5,'b1'),(9.6,'b2'),(11.45,'b3'),(12.85,'b4'),(15.2,'c1'),(16.65,'c2'),(17.7,'c3'),(18.7,'c4'),(19.45,'d1'),(21.2,'d2'),(23.3,'d3'),(24.8,'e1'),(26.95,'e2'),(28.0,'e3'),(29.6,'e4'),(32.45,'f1'),(34.7,'f2'),(35.9,'f3'),(38.0,'g1'),(40.4,'g2'),(42.2,'g3'),(44.7,'k1'),(48.2,'h1'),(49.9,'h2'),(51.2,'h3'),(52.4,'h4'),(54.3,'i1'),(56.1,'i2'),(57.7,'i3'),(59.2,'i4'),(60.55,'j1'),(62.0,'j2'),(63.2,'j3'),(64.7,'j4'),(65.55,'j5'),(68.1,'l1'),(69.7,'l2'),(71.9,'l3'),(74.5,'m1'),(76.7,'m2'),(78.8,'o1'),(81.6,'o2'),(82.75,'o3'),(84.5,'p1'),(85.95,'p2'),(86.85,'fimP')]
B_=[(0,'a1'),(1.5,'a2'),(2.8,'a3'),(3.95,'x1'),(4.55,'a5'),(5.95,'a4'),(8.1,'q1'),(9.9,'b3'),(11.2,'b4'),(12.4,'q2'),(14.35,'b2'),(15.6,'c1'),(17.1,'c2'),(18.2,'c3'),(19.1,'c4'),(19.85,'d1'),(21.5,'d2'),(23.6,'d3'),(25.05,'e1'),(27.35,'e2'),(28.95,'e3'),(31.35,'x2'),(32.5,'e4'),(34.95,'f1'),(37.45,'f2'),(38.95,'f3'),(41.9,'g1'),(44.0,'g2'),(45.35,'k2'),(46.6,'g3'),(48.3,'k1'),(51.75,'x3'),(53.25,'q3'),(55.3,'h1'),(56.45,'h2'),(57.5,'h3'),(58.0,'h4'),(59.5,'i1'),(60.6,'i2'),(62.1,'i3'),(63.45,'i4'),(64.9,'j1'),(66.2,'j2'),(67.5,'j3'),(68.95,'j4'),(69.75,'j5'),(71.9,'l1'),(73.4,'l2'),(76.25,'l3'),(78.5,'l4'),(81.2,'m1'),(83.4,'m2'),(86.0,'k3'),(88.65,'b5'),(90.45,'q4'),(91.95,'q5'),(93.6,'o2'),(95.25,'o3'),(96.8,'p1'),(98.05,'p2'),(99.0,'fimP')]

W0={}
for i in range(4): W0.update(json.load(open(B.replace('k28','k27')+f'w{i}.json')))
W1=json.load(open(B+'w.json'));V0=dict(n0_0=.5,n5_0=32.5,n6_0=39.4,n9_1=68.5,n10_0=74.7)
AN=dict(a4=(V0['n0_0']+W0['n0_0'][14][1],VOZ['n0_0']+W1['n0_0'][17][1]),f1=(V0['n5_0']+W0['n5_0'][3][1],VOZ['n5_1']+W1['n5_1'][3][1]),f3=(V0['n5_0']+W0['n5_0'][12][1],VOZ['n5_1']+W1['n5_1'][12][1]),l1=(V0['n9_1']+W0['n9_1'][2][1],VOZ['n9_1']+W1['n9_1'][2][1]),m2=(V0['n10_0']+W0['n10_0'][9][1],VOZ['n10_1']+W1['n10_1'][7][1]),p1=(84.5+.75,96.8+.55))
NB={n:(a,(B_[i+1][0] if i+1<len(B_) else 99.6)-a) for i,(a,n) in enumerate(B_)};MAPA=[0]
def tm(a):
    n0=[x for x in A_ if x[0]<=max(a,0)+1e-6][-1];n=n0[1];n={'b1':'q1'}.get(n,n)
    if a<0: return a
    if n not in NB: return None
    if n in AN and a>=AN[n][0]-.35: return a-AN[n][0]+AN[n][1]
    return NB[n][0]+min(a-n0[0],NB[n][1])
def f(x,c,tp='bandpass',o=2): return sosfilt(butter(o,c,tp,fs=SR,output='sos'),x,axis=0)
def le(p,ch=1,af=None,ss=0,d=None):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error']+(['-ss',str(ss)] if ss else [])+(['-t',str(d)] if d else [])+['-i',p]+(['-af',af] if af else [])+['-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float)
    return x.reshape(-1,2) if ch==2 else x
def corta(x):
    """tira o silêncio do começo e normaliza"""
    m=abs(x).max()+1e-9;i=np.argmax(abs(x)>.03*m);return x[max(0,i-200):]/m
_c={}
def s(p,v=1.,d=None):
    """efeito: v<1 deixa mais grave e lento"""
    k=(p,v,d)
    if k not in _c:
        x=corta(le(S+p));x=x if v==1 else np.interp(np.arange(0,len(x)-1,v),np.arange(len(x)),x)
        if d: x=x[:int(d*SR)].copy();n=min(len(x),int(.12*SR));x[-n:]*=np.linspace(1,0,n)
        _c[k]=x
    return _c[k]
M,E,V,R=[np.zeros((N,2)) for _ in range(4)];q_=lambda d:np.arange(int(d*SR))/SR
def poe(X,x,a,g=1.,pan=0.,rev=0.):
    if MAPA[0]:
        a=tm(a)
        if a is None: return
    i=int(a*SR)
    if i<0: x=x[-i:];i=0
    n=min(len(x),N-i)
    if n<=0:return
    k=(pan+1)*np.pi/4;y=np.stack([x[:n]*np.cos(k),x[:n]*np.sin(k)],1)*1.41*g;X[i:i+n]+=y
    if rev: R[i:i+n]+=y*rev
def rms(x): e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'));return np.sqrt((x[e>.06*e.max()]**2).mean())
# ---- vozes
fala=np.zeros(N);TK=json.loads(sys.argv[sys.argv.index('-k')+1]) if '-k' in sys.argv else {'k0_3':'k0_9'}
for n,a in VOZ.items():
    w=n[0];x=le(B+f'v/{TK.get(n,n)}.mp3',1,'rubberband=pitch=0.72:tempo='+('.84' if n=='k0_3' else '1') if w=='k' else None);x=f(x,70,'highpass')
    if w=='n': x=x+.35*f(x,[70,190])+.18*f(x,[2500,6500]);al,rv=.175,.05
    if w in 'sg' and n[:2]!='s2':
        x=le(B+f'v/{n}.mp3',1,'rubberband=pitch=1.09:formant=preserved');x=f(x,95,'highpass');q=np.arange(len(x))/SR;u=q/q[-1];L=np.sin(2*np.pi*6.6*q+1.1*np.sin(q*2.3))+.4*np.sin(2*np.pi*9.7*q);m=.5+.7*u
        x=np.interp(np.arange(len(x))+SR*.00075*L*m,np.arange(len(x)),x)*(1-.30*(.5+.5*L/1.4)*m)   # tremor que cresce
        ev=np.sqrt(np.convolve(x**2,np.ones(900)/900,'same'));ar=f(G.normal(0,1,len(x)),[1800,7500])*ev;x=x+.42*f(x,[2600,8500])+.40*ar;al,rv=.112,.10   # ar de sussurro
        poe(V,f(x,[400,5000])*.16*al/rms(x),a+.09,1.,.7,.5);poe(V,f(x,[400,5000])*.16*al/rms(x),a+.13,1.,-.7,.5)   # eco dentro da cabeça
    if n[:2]=='s2':   # ele, já com a voz do demônio por baixo
        x=x+.35*f(x,[70,190]);o=le(B+f'v/{n}.mp3',1,'rubberband=pitch=0.6');o=np.tanh(f(o,1400,'lowpass')/abs(o).max()*3);n_=min(len(o),len(x));x=x*.09/rms(x);x[:n_]+=(o[:n_]*.045/rms(o))*np.linspace(.3,1.3,n_);al,rv=.15,.16
    if n=='n11_0': al=.215
    if w=='k':   # demônio: grave e dobrado, mas com as consoantes limpas por cima
        o=le(B+f'v/{TK.get(n,n)}.mp3',1,'rubberband=pitch=0.84:tempo='+('.84' if n=='k0_3' else '1'));m_=min(len(o),len(x));q=np.arange(m_)/SR;x=x[:m_];o=o[:m_];x=np.tanh((x*(1+.18*np.sin(2*np.pi*31*q))+.5*f(x,[60,220]))/abs(x).max()*2.);o=o/abs(o).max();ev=np.sqrt(np.convolve(o**2,np.ones(4800)/4800,'same'));gn=(np.maximum(ev,.04)/ev.max())**-.5;o=o*gn;x=x*gn;x=x/rms(x)+.95*o/rms(o)+.9*f(o,[1500,7000])/rms(o);x*=.1;al,rv=.24,.16
    if w=='g': al,rv=.185,.18
    if w=='c':
        al,rv=.15,.35
        for j,(nm,v) in enumerate((('c1_1',1.),('c1_0',.94),('c0_0',1.06),('c1_1',1.09),('c0_0',.9))): y=le(B+f'v/{nm}.mp3');y=np.interp(np.linspace(0,len(y)-1,len(x)),np.arange(len(y)),y);poe(V,f(y,[200,5000])*.055/rms(y),a+.03*j,1.,(-1)**j*.7,.5)
    x=x*al/rms(x);x=np.tanh(x*1.25)/1.25;poe(V,x,a,1.,0,rv);i=int(a*SR);fala[i:i+len(x)]=1
    if w=='k': o=le(B+f'v/{n}.mp3',1,'rubberband=pitch=0.5');poe(V,f(np.tanh(o/abs(o).max()*3),500,'lowpass')*.07,a+.02,1.,0,.2)
k=int(.2*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
# ---- música
def mus(p,ss,a,b,g,fi=1.2,fo=1.2,lp=None):
    x=le(S+f'mk_{p}.mp3',2,None,ss,b-a);r=np.sqrt((x**2).mean())+1e-6;x=x*(.10/r);x=np.tanh(x*1.2)/1.2;x=f(x,lp,'lowpass') if lp else x;n=len(x);e=np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n/SR-np.arange(n)/SR)/fo);i=int(a*SR);n=min(n,N-i);M[i:i+n]+=(x*e[:,None]*g)[:n]
mus('UnseenHorrors',14,0,8.1,.70,.4,.15);mus('DarkestChild',2,8.1,20.0,.60,.6,.15);mus('GatheringDarkness',30,23.6,41.9,.72,2.,.2);mus('Ossuary6Air',100,25,41.8,.45,2.,.1)
mus('NightmareMachine',28,41.95,53.2,.95,.05,.4);mus('DayofChaos',148,53.2,59.6,1.0,.3,.5);mus('UnseenHorrors',60,59.2,64.85,.85,.8,.08);mus('NightmareMachine',60,64.92,71.8,1.05,.03,.8);mus('GatheringDarkness',30,80.6,98.0,.80,1.2,.15);mus('Ossuary6Air',130,86,98.0,.5,1.,.1)
def drone(a,b,fq,g):
    q=q_(b-a);x=sum(np.sin(2*np.pi*fq*r*q+3*np.sin(q*.31*r))/r for r in(1,1.498,2.01,2.99));poe(M,x*np.minimum(1,q/2)*np.minimum(1,(b-a-q)/1.),a,g,0,.2)
drone(5.5,8.3,41,.05);drone(21.5,41.9,38,.05);drone(59.4,65,36.7,.05);drone(81,98,41,.055)
def sobe(a,b,g,f0=300,f1=2600):
    """cordas subindo até o susto"""
    d=b-a;q=q_(d);u=q/d;x=sum(np.sin(2*np.pi*np.cumsum((f0*(f1/f0)**(u**1.6))*(1+.013*j)*(1+.012*np.sin(q*(23+j*3))))/SR) for j in range(-3,4))/5;w=f(G.normal(0,1,len(q)),[800,6000]);poe(M,(x*.6+w*.25)*u**2.6,a,g,0,.35)
def baque(a,g=1.,fq=44): q=q_(2.2);poe(E,np.sin(2*np.pi*(fq*q+22*(1-np.exp(-q*16))/16*3))*np.exp(-q*2.6)*.9,a,g,0,.15)
def zum(a,g=.2,d=.42,pan=0): q=np.linspace(0,1,int(d*SR));w=G.normal(0,1,len(q));poe(E,(f(w,[180,900])*(1-q)+f(w,[900,4200])*q)*np.sin(np.pi*q**1.5)**2*2.2,a-d*.6,g,pan,.1)
H1,H2='horror-hit-soundpack-1/bassy_9.mp3','horror-hit-soundpack-1/high_8.mp3';JS='jumpscare-sound/jumpscare.wav';RO='cc0-deep-monster-roar/monster_roar.wav';CR='80-cc0-creature-sfx/';A1='100-cc0-sfx/';MW='100-cc0-metal-and-wood-sfx/'
def sino(a,g=.5,rev=.6):
    q=q_(5.);x=sum(w*np.sin(2*np.pi*fq*q+i)*np.exp(-q*c) for i,(fq,w,c) in enumerate(((262,.8,.7),(524,1.,.9),(630,.7,1.2),(786,.5,1.5),(1052,.45,2.),(1411,.25,3.),(2130,.14,5.))));x*=1-np.exp(-q*900);poe(E,x/2.4+.2*f(G.normal(0,1,len(q)),[2000,7000])*np.exp(-q*70),a,g,0,rev);poe(E,x/2.4,a+1.5/2,g*.45,.1,rev)
def susto(a,g=1.,ro=1): sobe(a-1.2,a,.16*g);poe(E,s(JS),a-.02,.42*g,0,.2);poe(E,s(H1),a,.50*g,0,.2);baque(a,.55*g);ro and poe(E,s(RO,.85),a+.03,.42*g,0,.25)
def passo(a,g=.16,i=0,v=.9): poe(E,s(f'footsteps-0/0{i%6+1}-footstep.ogg',v),a,g,.2*(-1)**i,.12)
def cora(a,b,r0,r1,g=.35):
    x=a
    while x<b: u=(x-a)/(b-a);z=q_(.3);k=np.sin(2*np.pi*(50*z+2*(1-np.exp(-z*22))))*np.exp(-z*13);poe(E,k,x,g*(.6+.4*u));poe(E,k,x+.17,g*.6*(.6+.4*u));x+=60/(r0+(r1-r0)*u)
def ranger(a,g=.15,i=1,pan=0,v=.8): poe(E,s(MW+f'wood_squeak_0{(i-1)%2+1}.ogg',v),a,g,pan,.3)
WET=[(0,1.),(1.15,.9),(2.25,.8),(3.25,2.2),(5.9,2.1)]
def wet(a,g,i=0,v=.8,pan=0,d=None):
    ss,l=WET[i%5];x=corta(le(S+'8-wet-squish-slurp-impacts/im.mp3',1,None,ss,l));x=np.interp(np.arange(0,len(x)-1,v),np.arange(len(x)),x);n=int(.05*SR);x[-n:]*=np.linspace(1,0,n);poe(E,x[:int(d*SR)] if d else x,a,g,pan,.18)
def estouro(a,g=.4,pan=0,longe=.5):
    """fogo de artifício: assobio, estouro e chuvinha"""
    q=q_(.7);poe(E,np.sin(2*np.pi*np.cumsum(700+1500*(q/.7)**1.5)/SR)*np.sin(np.pi*q/.7)**2*.5,a-.7,g*.10,pan,.3);x=s(A1+'explosion.ogg',1.15-.3*longe,1.6);poe(E,f(x,2600-1400*longe,'lowpass')*1.3,a,g,pan,.45);q=q_(1.3);n=G.normal(0,1,len(q))*(G.random(len(q))<.004)*14;poe(E,f(np.convolve(n,np.exp(-np.arange(300)/50),'same'),[1500,9000])*np.exp(-q*1.8),a+.15,g*.16,-pan,.3)
def festa(a,b,g=.1):
    """povo comemorando ao longe"""
    d=b-a;q=q_(d);x=sum(f(G.normal(0,1,len(q)),[fr*.9,fr*1.15])*(.6+.4*np.sin(q*(2.1+i*.7)+i*2)) for i,fr in enumerate((330,520,760,1100,1650)));poe(E,x*np.minimum(1,q/.4)*np.minimum(1,(d-q)/.25),a,g,0,.3)
def tique(a,g=.2,v=1.): q=q_(.09);poe(E,(np.sin(2*np.pi*2300*v*q)+.6*np.sin(2*np.pi*3700*v*q))*np.exp(-q*70)+.5*f(G.normal(0,1,len(q)),[1800,7000])*np.exp(-q*120),a,g,0,.35)
def chia(a,b,g=.14,pan=0): q=q_(b-a);poe(E,f(G.normal(0,1,len(q))*(.6+.8*(G.random(len(q))<.02)),[2500,11000])*np.minimum(1,q/.1)*np.minimum(1,(b-a-q)/.12),a,g,pan,.1)
def _2(fn):
    def g(a,b,*k,**m):
        if not MAPA[0]: return fn(a,b,*k,**m)
        A=tm(a);Z=tm(b-.02)
        if A is None or Z is None or Z-A<.35: return
        MAPA[0]=0;fn(A,Z,*k,**m);MAPA[0]=1
    return g
def _1(fn):
    def g(a,*k,**m):
        if not MAPA[0]: return fn(a,*k,**m)
        A=tm(a)
        if A is None: return
        MAPA[0]=0;fn(A,*k,**m);MAPA[0]=1
    return g
festa,chia,cora,sobe=map(_2,(festa,chia,cora,sobe));susto,sino,estouro,zum,baque=map(_1,(susto,sino,estouro,zum,baque));MAPA[0]=1
FX=[(i*.36+.17*math_sin(i*4.1)-.6,i) for i in range(60)]
# fogos do gancho
festa(0,7.4,.05);[estouro(a,.30+.10*(i%3==0),((i*337)%100/50-1)*.7,.3+.5*(i%2)) for a,i in FX if 0<=a<5.6];susto(6.36,.55,0);poe(E,s(CR+'howl.ogg',.55),6.4,.22,0,.6)
# a barraca
festa(7.5,11.4,.022);zum(7.5,.2);poe(E,s(A1+'paper_02.ogg'),8.3,.12,.3,.1);[poe(E,s(A1+f'paper_0{1+i%4}.ogg',1.1),9.7+i*.32,.13,.3,.1) for i in range(5)];zum(9.6,.12);poe(E,s(A1+'wooden_02.ogg'),11.5,.20,-.2,.2);zum(11.45,.16);chia(11.8,12.8,.07);zum(12.85,.12);chia(12.95,15.1,.17);baque(12.9,.35)
# contagem
festa(15.2,19.4,.06);[tique(15.3+i*.8,.30) for i in range(5)];[baque(15.3+i*.8,.28+.05*i,52) for i in range(5)];chia(17.5,19.5,.12);zum(15.2,.22);sobe(16.8,19.45,.09);festa(19.4,21.0,.085)
for i in range(6): q=q_(1.1);poe(E,(f(G.normal(0,1,len(q)),[500,5000])*1.4+.35*np.sin(2*np.pi*np.cumsum(600+1300*q)/SR))*np.exp(-q*1.6)*np.minimum(1,q*30),19.57+i*.07,.13,.8*np.sin(i*2.2),.3)
[poe(E,f(s(A1+'plop_01.ogg',.8),1500,'lowpass'),20.45+i*.08,.22,.6*np.sin(i*3),.5) for i in range(7)];chia(20.7,23.2,.05)
# silêncio e relógio travado
baque(23.3,.4,36);[tique(a,.26,.8) for a in(24.95,25.6,26.2)];[tique(26.95+i*.31,.24,.8+.2*(i%2)) for i in range(4)];cora(24.8,32.3,66,104,.34);poe(E,s('horror-breathing/horrorbreathing.wav',1.,3.6),28.2,.10,0,.1);[passo(29.75+i*.333,.15,i) for i in range(8)];zum(29.6,.12)
# o céu pisca
ranger(33.6,.20,1,0,.42);wet(33.72,.24,0,.55);baque(33.75,.55,34);cora(34.6,37.8,84,130,.36);sobe(35.2,36.98,.15);susto(37.0,.85,0);wet(37.45,.22,1,.6)
# ele se levanta
poe(E,s(A1+'explosion.ogg',.55),38.05,.42,0,.5);[poe(E,s(A1+f'slam_0{1+i%7}.ogg',.55),38.2+i*.23,.20,.6*(-1)**i,.4) for i in range(8)];poe(E,s(RO,.62),39.0,.50,0,.5);baque(38.1,.7,34);zum(40.4,.25);[tique(40.6+i*.13,.16) for i in range(6)];poe(E,s(A1+'metal_05.ogg',.6),41.5,.42,0,.4);poe(E,s(A1+'glass_03.ogg',.7),41.52,.28,0,.4);poe(E,s(CR+'eat_02.ogg',.5),41.7,.24,0,.3);baque(41.5,.6);poe(E,s('16-monster-growls/monster.12.ogg',.55),42.6,.24,0,.4);cora(42.3,44.7,110,150,.34)
[tique(44.8+i*.25,.10,.7) for i in range(13)];poe(E,s('horror-breathing/horrorbreathing.wav',.5,3.),44.7,.16,0,.4)
# corrida
[passo(48.2+i*.172,.30,i,1.1) for i in range(24)];[poe(E,s(A1+'switch_01.ogg',.7),48.35+i*.26,.26,.6*(-1)**i,.5) for i in range(6)];[baque(48.3+i*.5,.42,38) for i in range(12)];poe(E,s(RO,.75),48.4,.34,0,.4);zum(48.2,.28);zum(49.9,.28);poe(E,s(A1+'explosion.ogg',.7),50.5,.60,-.2,.4);poe(E,s(MW+'wood_breaking_01.ogg',.6),50.55,.30,0,.3);baque(50.5,.8,40);zum(51.2,.25);poe(E,s('breathing-tired/breathing_tired.wav',1.1,3.),51.0,.12,0,.05);poe(E,s(A1+'door_open.ogg'),52.78,.36,0,.3);poe(E,s(A1+'slam_03.ogg',.8),53.5,.70,0,.4);baque(53.5,.5)
# o galpão
cora(54.2,60.4,140,120,.32);[poe(E,s(A1+f'wooden_0{1+i%3}.ogg',1.1),54.4+i*.17,.13,.3*(-1)**i,.2) for i in range(4)];poe(E,s('horror-breathing/horrorbreathing.wav',1.1,3.),54.6,.10,0,.05)
for a in(56.55,57.25,58.0,58.65): poe(E,f(G.normal(0,1,int(.3*SR)),[1800,8000])*np.exp(-np.arange(int(.3*SR))/SR*9)*2,a,.15,.1,.15)
baque(58.9,.35,36);baque(59.7,.45,34);ranger(59.9,.18,2,.4,.5);M[int(tm(60.2)*SR):int(tm(60.55)*SR)]*=.1;susto(60.57,1.2);poe(E,s(MW+'wood_breaking_01.ogg',.75),60.57,.55,0,.35);poe(E,s(A1+'slam_05.ogg',.6),60.6,.5,0,.4);[poe(E,s(MW+f'wood_hit_0{1+i%5}.ogg',.7),60.9+i*.15,.18,.7*(-1)**i,.3) for i in range(7)];poe(E,s('horror-scream1/scream_horror1.mp3',1.,1.2),62.0,.09,0,.4);poe(E,s(RO,.8),62.1,.30,0,.3)
poe(E,f(G.normal(0,1,int(.5*SR)),[1500,8000])*np.exp(-np.arange(int(.5*SR))/SR*6)*2,63.36,.24,0,.15);chia(63.8,64.8,.22);sobe(63.4,65.6,.12);q=q_(1.);poe(E,f(G.normal(0,1,len(q)),[400,5000])*1.6*np.minimum(1,q*30)*np.exp(-q),64.8,.34,0,.3)
poe(E,s(A1+'explosion.ogg',.8),65.67,.95,0,.5);baque(65.67,1.,40);[estouro(65.67+a,.45,p,.1) for a,p in((.28,-.5),(.42,.5),(.7,0))];poe(E,s(RO,1.1),65.85,.50,0,.6);poe(E,s(CR+'roar_02.ogg',.6),66.5,.32,0,.6)
# meia-noite
M[int(tm(68.0)*SR):int(tm(69.0)*SR)]*=.3;[tique(68.15+i*.22,.24,.9) for i in range(4)];tique(69.08,.45);sino(69.1,.42,.9);festa(69.6,74.4,.045);[estouro(a+60,.20,((i*337)%100/50-1)*.7,.3+.5*(i%2)) for a,i in FX if 9.6<=a<14.2];[passo(72.+i*.4,.10,i) for i in range(5)]
baque(74.5,.7,36);poe(E,s(A1+'slam_01.ogg',.5),74.5,.35,0,.7);cora(75.0,85.0,58,72,.34);wet(77.62,.20,0,.55);poe(E,s('16-monster-growls/monster.12.ogg',.5),77.7,.30,0,.6);baque(77.68,.6,34)
[tique(78.9+i*.5,.12,.8) for i in range(12)];chia(81.6,82.05,.14);poe(E,s(A1+'plop_01.ogg',.7),82.05,.20,0,.3);wet(85.2,.20,0,.55);M[int(tm(85.3)*SR):int(tm(85.93)*SR)]*=.08;susto(85.97,1.25)
# ---- ambientes (estéreo, sempre em movimento)
def amb(a,b,c1,c2,g,vel=.4,fi=.5,fo=.5,prof=.4):
    """vento, mar e ar: dois canais independentes que respiram"""
    q=q_(b-a);e=np.minimum(1,q/fi)*np.minimum(1,(b-a-q)/fo)
    for p in(-.8,.8): z=f(G.normal(0,1,len(q)),[c1,c2]);poe(E,z/z.std()*.55*e*(1-prof+prof*np.sin(q*vel*2+p*3)*np.sin(q*vel*.7+p)),a,g,p,.05)
def zumbe(a,b,g,p=0): q=q_(b-a);poe(E,(np.sin(2*np.pi*120*q)+.5*np.sin(2*np.pi*240*q)+.25*np.sin(2*np.pi*600*q))*(.7+.3*np.sign(np.sin(q*23)+np.sin(q*7.7)+1.1))*np.minimum(1,q/.2)*np.minimum(1,(b-a-q)/.2),a,g,p,.1)
def papel(a,g=.07,p=0): poe(E,s(A1+f'paper_0{1+int(a*7)%4}.ogg',.8+.3*((a*3.7)%1)),a,g,p,.2)
def grilo(a,b,g=.02):
    q=q_(b-a);poe(E,np.sin(2*np.pi*4300*q)*(np.sin(2*np.pi*28*q)>0)*(np.sin(2*np.pi*1.3*q)>.2)*np.minimum(1,q/.3)*np.minimum(1,(b-a-q)/.3),a,g,.6,.3)
amb,zumbe,grilo=map(_2,(amb,zumbe,grilo))
amb(0,7.5,90,420,.045,1.1);amb(0,7.5,1500,5200,.010,2.);amb(7.5,11.4,120,500,.030);zumbe(7.5,11.4,.010,.5);amb(11.4,15.2,80,260,.030);zumbe(11.4,15.2,.012,-.5)
amb(15.2,21.0,120,600,.040,1.3);amb(21.0,33.6,140,480,.034,.25,1.5,.1,.6);amb(24.8,33.6,2600,3400,.0045,.2,2.)
amb(33.9,38,60,190,.050,.5);amb(38,48.2,90,520,.075,.9,.3,.3,.5);amb(48.2,53.4,240,1500,.055,2.6,.1,.1,.5)
amb(53.5,60.5,70,230,.045,.4);zumbe(53.6,60.4,.007,.6)
for i,a in enumerate((54.9,56.0,57.6,59.0,60.0)): q=q_(.22);poe(E,np.sin(2*np.pi*(1050*q+300*q**2*4))*np.exp(-q*28),a,.045,.6*(-1)**i,.9)
for a,p in((55.4,-.6),(57.45,.7),(59.4,-.2)): ranger(a,.07,1+int(a)%2,p,.55)
amb(60.55,65.6,120,900,.085,1.7,.05,.1,.5);amb(65.7,68.1,60,340,.09,.8,.05,1.2);amb(69.2,74.5,90,420,.040,1.1);amb(74.5,86,120,420,.040,.22,.4,.15,.7)
for i in range(16): papel(38.4+i*.62,.055,.8*np.sin(i*2.1))
for i in range(6): papel(48.6+i*.7,.05,.8*np.sin(i*1.7))
for i in range(5): papel(76.8+i*.45,.05,.8*np.sin(i*2.7))
q=q_(9.8);cr=G.normal(0,1,len(q))*(G.random(len(q))<.0007)*22;poe(E,f(np.convolve(cr,np.exp(-np.arange(160)/28),'same'),[900,7000]),38.3,.05,.3,.15);q=q_(2.3);cr=G.normal(0,1,len(q))*(G.random(len(q))<.002)*20;poe(E,f(np.convolve(cr,np.exp(-np.arange(160)/28),'same'),[900,9000])*np.exp(-q*.8),65.9,.10,-.3,.3)
[poe(E,s(A1+f'glass_0{1+i%5}.ogg',1.25),a,.06,p,.4) for i,(a,p) in enumerate(((2.1,.7),(4.0,-.7),(70.4,.6),(71.6,-.6)))]
[estouro(a,.07,p,1.) for a,p in((8.4,-.8),(10.1,.8))]
for i in range(4): poe(E,s(A1+'gong_01.ogg',.5),38.3+i*2.6,.07,.3*(-1)**i,.8)
MAPA[0]=0
# ---- cenas novas
zum(3.95,.2);[estouro(4.6+i*.37,.26,.7*(-1)**i,.4) for i in range(4)];festa(4.5,6.,.05);zum(5.95,.2)
baque(8.15,.6,38);poe(E,s(A1+'gong_01.ogg',.45),8.2,.13,0,.8);[passo(8.35+i*.42,.20,i,.6) for i in range(3)];amb(12.4,14.35,60,260,.06,1.);sobe(12.5,14.3,.11);baque(14.32,.6,34);poe(E,s('horror-breathing/horrorbreathing.wav',.5,2.),12.5,.14,0,.5)
def engr(a,b,g=.10,v=.6):
    """engrenagens do demônio do tempo"""
    x=a
    while x<b: tique(x,g,v);poe(E,s(A1+'metal_05.ogg',.5+.05*(int(x*9)%3),.25),x+.05,g*.55,.5*np.sin(x*9),.4);x+=.24
engr(38.9,41.8,.07);engr(43.2,48.2,.12,.5);engr(48.4,51.7,.03,.5);engr(83.5,88.6,.09,.5)
chia(45.35,46.6,.16);poe(E,s('horror-scream1/scream_horror1.mp3',.6,1.4),45.4,.07,-.5,.9);poe(E,s('horror-scream1/scream_horror1.mp3',.75,1.2),45.6,.05,.6,.9);wet(45.5,.2,1,.5)
sobe(51.2,51.75,.14);baque(51.78,.6,40);zum(51.75,.3);cora(51.8,55.2,130,150,.32);e=VOZ['n7_1']+W1['n7_1'][5][1];sobe(e-1.,e,.16);baque(e,.8,36);poe(E,s(H1),e,.42,0,.3);wet(e+.05,.26,0,.55);poe(E,s('16-monster-growls/monster.12.ogg',.5),e+.2,.30,0,.6)
amb(78.5,81.2,90,420,.03,1.);festa(78.5,81.1,.03);cora(78.6,81.2,84,96,.26);sobe(80.3,81.2,.06)
baque(86.02,.8,34);poe(E,s(RO,.6),86.0,.30,0,.6);cora(86.2,88.6,60,66,.36)
festa(88.7,90.4,.022);zum(88.65,.2);baque(90.5,.35,36);poe(E,s('16-monster-growls/monster.12.ogg',.45),90.6,.14,.4,.6);zum(90.45,.2);zum(91.95,.26);amb(91.95,93.6,120,600,.03,.8);chia(92.0,93.6,.07);cora(88.8,98.,54,70,.30);poe(E,s(A1+'gong_01.ogg',.45),92.1,.12,0,.9)
[zum(a,.055,.3,.4*(-1)**i) for i,(a,n) in enumerate(B_) if 0<i<len(B_)-1]
# ---- mistura
ir=G.normal(0,1,(int(2.4*SR),2))*np.exp(-q_(2.4)*2.6)[:,None];ir=f(f(ir,5200,'lowpass'),160,'highpass');ir/=np.sqrt((ir**2).sum(0));RV=np.stack([fftconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
fk=np.zeros(N);[fk.__setitem__(slice(int((VOZ[n]-.1)*SR),int((VOZ[n]+3.2)*SR)),1) for n in('k0_3','k1_2')];fk=np.convolve(fk,np.ones(k)/k,'same');M*=(1-.45*fk)[:,None];E*=(1-.40*fk)[:,None];du=(1-.50*fala)[:,None];de=(1-.30*fala)[:,None];sw=(1-.28*np.interp(t,[0,25,25.2,32.4,32.6,59.5,59.6,64.7,64.9,78.4,78.6,81.1,81.3,93.6,93.8,97.6,97.8],[0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0]))[:,None]
X=M*1.05*du*sw+E*.95*de*sw+V*1.35+RV*.42*de;X=f(X,28,'highpass')
if '-v' in sys.argv: [print(n,round(20*np.log10(np.sqrt((V[int(a*SR):int((a+2)*SR)]**2).mean())/np.sqrt(((X-V*1.35)[int(a*SR):int((a+2)*SR)]**2).mean())/1*1.35),1)) for n,a in VOZ.items()]
e=np.sqrt(np.convolve((X**2).mean(1),np.ones(4800)/4800,'same'));X*=np.minimum(1,(.26/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;c_=int((D-99.05-.05)*SR);X[int(99.10*SR):]*=np.linspace(1,0,N-int(99.10*SR))[:,None]**2
wavfile.write(B+'som.wav',SR,(np.clip(X,-1,1)*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
