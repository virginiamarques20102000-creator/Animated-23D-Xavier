"""som.py — Não Responde: trilha, banheiro com eco, efeitos e vozes"""
import numpy as np,subprocess,sys,json,os
os.environ['S2']='.5'
sys.path.insert(0,'@RAIZ@/k29');import filme as Fm
from filme import VOZ,w as pw,K_,BOTE,FIM,CENAS
from math import sin as math_sin
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
B='@RAIZ@/k29/';S='@RAIZ@/k25/sfx/';SR=48000;D=round(Fm.FIM+.12,2);N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR

import corpo;PASSOS=[x for x in corpo.pisadas('08_04',20,220) if x<3.2];print(PASSOS);MAPA=[0];C_={f.__name__:a for a,f in CENAS};vz=lambda k:VOZ[K_[k]]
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
fala=np.zeros(N)
for n,a in VOZ.items():
    w=n[0];p=B+f'v/{n}.mp3'
    if w=='n': x=f(le(p,1,'atempo=1.07'),70,'highpass');x=x+.35*f(x,[70,190])+.20*f(x,[2500,6500]);al,rv=.175,.05
    elif w=='j': x=f(le(p),80,'highpass');x=x+.25*f(x,[2500,7500]);al,rv=.17,.22
    elif w=='b': x=f(le(p),110,'highpass');x=x+.25*f(x,[2500,7500]);al,rv=.16,.34
    elif w=='m': x=f(le(p),100,'highpass');x=x+.25*f(x,[2500,7500]);al,rv=.165,.10
    elif w=='s':
        x=f(le(p,1,'rubberband=pitch=1.09:formant=preserved'),95,'highpass');q=np.arange(len(x))/SR;u=q/q[-1];L=np.sin(2*np.pi*6.6*q+1.1*np.sin(q*2.3))+.4*np.sin(2*np.pi*9.7*q);m=.5+.7*u
        x=np.interp(np.arange(len(x))+SR*.00070*L*m,np.arange(len(x)),x)*(1-.28*(.5+.5*L/1.4)*m);ev=np.sqrt(np.convolve(x**2,np.ones(900)/900,'same'));x=x+.42*f(x,[2600,8500])+.34*f(G.normal(0,1,len(x)),[1800,7500])*ev;al,rv=(.125,.13) if n[:2]=='s0' else ((.235,.17) if n[:2]=='s1' else (.185,.20))
        if n[:2]=='s0': poe(V,f(x,[400,5000])*.15*al/rms(x),a+.09,1.,.7,.5);poe(V,f(x,[400,5000])*.15*al/rms(x),a+.13,1.,-.7,.5)
    elif w=='k':   # o demônio copia a voz da mãe: começa quase igual e vai apodrecendo
        x=f(le(p,1,'rubberband=pitch=.90'),80,'highpass');o=f(le(p,1,'rubberband=pitch=.46'),2200,'lowpass');z=f(le(p,1,'rubberband=pitch=.62'),3500,'lowpass');k=min(len(x),len(o),len(z));q=np.arange(k)/SR;u=np.clip(q/q[-1]*1.5-.1,0,1)*dict(k0=.35,k1=.55,k2=1.)[n[:2]];x=1.25*x[:k]/rms(x)*(1-.28*u)+(.14+.90*u)*o[:k]/rms(o)*(1+.35*np.sin(2*np.pi*31*q))+.55*u*np.tanh(z[:k]/rms(z)*1.6);x=x+.4*f(x,[1800,7000]);x*=.1;al,rv=(.20,.42) if n[:2]=='k0' else (.265,.18)
        for j,(pt,pn) in enumerate(((1.06,-.8),(.80,.8),(.55,-.5))): y=le(p,1,f'rubberband=pitch={pt}');poe(V,f(y,[200,5000])*.045/rms(y),a+.06+.05*j,1.,pn,.45)
    if n[:2] in('n9','na'): al=.19
    x=x*al/rms(x);x=np.tanh(x*1.25)/1.25;poe(V,x,a,1.,0,rv);i=int(a*SR);fala[i:i+len(x)]=1
k=int(.2*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
# ---- música
def mus(p,ss,a,b,g,fi=1.2,fo=1.2,lp=None):
    x=le(S+f'mk_{p}.mp3',2,None,ss,b-a);r=np.sqrt((x**2).mean())+1e-6;x=x*(.10/r);x=np.tanh(x*1.2)/1.2;x=f(x,lp,'lowpass') if lp else x;n=len(x);e=np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n/SR-np.arange(n)/SR)/fo);i=int(a*SR);n=min(n,N-i);M[i:i+n]+=(x*e[:,None]*g)[:n]
C=C_
mus('UnseenHorrors',60,.0,C['b3']+.4,.62,.12,1.);mus('EchoesofTime',30,C['b3']-.2,C['b4']+.4,.45,.5,.5);mus('LongNoteTwo',60,C['b4']-.2,C['c1']+.1,.60,.6,.4)
mus('TheDread',30,C['c1'],C['d1']+.5,.50,1.,1.);mus('TheHouseofLeaves',40,C['d1']-.4,C['e1']+.5,.78,.8,1.);mus('DarkestChild',50,C['e1']-.2,C['f1']+.3,.66,.8,.8);mus('NightmareMachine',28,C['f1']-.1,C['f7'],.80,.15,.5)
mus('LongNoteTwo',150,C['f7']-.4,C['g3']+.5,.62,.6,1.);mus('Ossuary6Air',100,C['g3']-.3,C['h1']+.3,.60,1.,.6);mus('EchoesofTime',60,C['h1']-.1,C['i1']+.2,.62,.4,.8);mus('GhostProcessional',30,C['i1'],C['j1']+.4,.62,1.,.5);mus('NightmareMachine',60,C['j1']-.2,C['j4']+.1,.92,.2,.25);mus('UnseenHorrors',110,C['j4'],BOTE-.40,.58,.8,.05)
def drone(a,b,fq,g):
    q=q_(b-a);x=sum(np.sin(2*np.pi*fq*r*q+3*np.sin(q*.31*r))/r for r in(1,1.498,2.01,2.99));poe(M,x*np.minimum(1,q/2)*np.minimum(1,(b-a-q)/1.),a,g,0,.2)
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
def amb(a,b,c1,c2,g,vel=.4,fi=.5,fo=.5,prof=.4):
    """vento, mar e ar: dois canais independentes que respiram"""
    q=q_(b-a);e=np.minimum(1,q/fi)*np.minimum(1,(b-a-q)/fo)
    for p in(-.8,.8): z=f(G.normal(0,1,len(q)),[c1,c2]);poe(E,z/z.std()*.55*e*(1-prof+prof*np.sin(q*vel*2+p*3)*np.sin(q*vel*.7+p)),a,g,p,.05)
def zumbe(a,b,g,p=0): q=q_(b-a);poe(E,(np.sin(2*np.pi*120*q)+.5*np.sin(2*np.pi*240*q)+.25*np.sin(2*np.pi*600*q))*(.7+.3*np.sign(np.sin(q*23)+np.sin(q*7.7)+1.1))*np.minimum(1,q/.2)*np.minimum(1,(b-a-q)/.2),a,g,p,.1)
def papel(a,g=.07,p=0):   # folha de foto: roçar curto com estalinhos
    q=q_(.42);r=f(G.normal(0,1,len(q)),[1400,8500])*np.interp(q,[0,.05,.16,.24,.42],[0,1,.25,.7,0]);n=G.normal(0,1,len(q))*(G.random(len(q))<.006)*5;poe(E,r*.5+f(np.convolve(n,np.exp(-np.arange(120)/18),'same'),[1800,9000])*np.interp(q,[0,.1,.42],[1,.7,0]),a,g,p,.1)
def grilo(a,b,g=.02):
    q=q_(b-a);poe(E,np.sin(2*np.pi*4300*q)*(np.sin(2*np.pi*28*q)>0)*(np.sin(2*np.pi*1.3*q)>.2)*np.minimum(1,q/.3)*np.minimum(1,(b-a-q)/.3),a,g,.6,.3)
RUI='100-cc0-sfx/'
def bate(a,g=.8,v=.62):
    """pancada de punho em porta de ferro"""
    poe(E,s(A1+'slam_05.ogg',v),a,g*.75,0,.55);poe(E,s(MW+'wood_hit_03.ogg',v*.8),a,g*.6,.1,.5);poe(E,s(A1+'metal_05.ogg',v*.7,.7),a+.01,g*.30,-.2,.6);baque(a,g*.6,46)
def gota(a,p=0,g=.05): q=q_(.22);poe(E,np.sin(2*np.pi*(1050*q+1200*q**2))*np.exp(-q*28),a,g,p,.95)
def piscaL(a,g=.10): q=q_(.12);poe(E,f(G.normal(0,1,len(q))*(G.random(len(q))<.12)*3,[1800,9000])*np.exp(-q*16),a,g,.1,.5);poe(E,s(A1+'switch_01.ogg',1.2),a,g*.7,0,.5)
def cano(a,g=.12,v=.5,p=0): poe(E,s(A1+'metal_08.ogg',v),a,g,p,.8)
def agua(a,b,g): q=q_(b-a);z=f(G.normal(0,1,len(q)),[300,2600])*(.7+.3*np.sin(q*13)*np.sin(q*5.1));poe(E,z*np.minimum(1,q/.08)*np.minimum(1,(b-a-q)/.4)*1.6,a,g,0,.35)
def fogo(a,b,g=.1,p=0):
    """fogo: ronco baixo e estalos"""
    q=q_(b-a);e=np.minimum(1,q/.3)*np.minimum(1,(b-a-q)/.25);z=f(G.normal(0,1,len(q)),[60,420]);poe(E,z/z.std()*.3*e*(.7+.3*np.sin(q*9)*np.sin(q*3.3)),a,g,p,.1);n=G.normal(0,1,len(q))*(G.random(len(q))<.0005)*9;poe(E,f(np.convolve(n,np.exp(-np.arange(400)/60),'same'),[900,8000])*e,a,g*.8,-p,.15)
def flash(a,g=.4):
    q=q_(1.6);poe(E,f(G.normal(0,1,len(q)),[1500,9000])*np.exp(-q*24),a,g*.8,0,.2);poe(E,s(A1+'switch_01.ogg',.8),a-.02,g,0,.15);poe(E,np.sin(2*np.pi*np.cumsum(2200+5200*(1-np.exp(-q*1.5)))/SR)*np.exp(-q*1.3)*np.minimum(1,q/.1)*.10,a+.12,g*.5,.2,.2)
def bip(a,g=.06): q=q_(.09);poe(E,np.sin(2*np.pi*1850*q)*np.minimum(1,q/.004)*np.exp(-q*22),a,g,.15,.2)
def ronco(a,v=.6,g=.25,p=0): poe(E,s(RO,v),a,g,p,.35)
[zum(a,.07,.3,.4*(-1)**i) for i,(a,fn) in enumerate(CENAS) if 0<i<len(CENAS)-1]
# lugares: cada um com o seu som
def chuva(a,b,g=.06): amb(a,b,900,7500,g,.2,.12,.15,.15);amb(a,b,200,700,g*.5,.3,.12,.15,.2)
def vento(a,b,g=.05): amb(a,b,180,900,g,.6,.2,.25,.6)
for a,b in(('a1','a2'),('a3','b3'),('b4','c1'),('d5','e1'),('f3','h1'),('i2','j6')): amb(C[a],C[b],70,260,.026,.4)
for a,b in(('a5','a6'),('e1','e2'),('f2','f3'),('g3','g4'),('i1','i2')): grilo(C[a],C[b],.014)
# gancho
baque(.0,.75,38);poe(E,s(H1,.8),.0,.26,0,.4);zum(.35,.16,.9);sobe(.0,.75,.12);baque(.72,.65,33);ronco(.70,.5,.30);fogo(.7,C['a2'],.08)
amb(C['a2'],C['a3'],220,1600,.035,.5,.1,.1);[passo(C['a2']+x,.13,i) for i,x in enumerate((.12,.35,.62,.78,1.05,1.30,1.46,1.75))];chia(C['a2'],C['a3'],.012,.4)
baque(C['a3']+.30,.5,42);poe(E,s('horror-breathing/horrorbreathing.wav',1.2,1.2),C['a3']+.35,.07,0,.1);ranger(C['a4']+.1,.14,1,-.2,.5);vento(C['a5'],C['a6'],.05);sobe(C['a6']-.9,C['a6']+.05,.13);baque(C['a6'],.75,32);ronco(C['a6']+.15,.55,.36);fogo(C['a6'],C['b1'],.10);cora(C['a3'],C['b1'],84,118,.30)
# a voz, a resposta, o corredor
zum(C['b1']+1.2,.08,1.2);poe(E,s('ghost-breath/'+sorted(os.listdir(S+'ghost-breath'))[0],.6,1.6),C['b1']+.1,.10,-.5,.6);amb(C['b3'],C['b4'],1500,6000,.012,.6);[passo(C['b3']+x,.10,i) for i,x in enumerate((.67,1.32,1.97))]
[passo(C['b6']+x,.24,i) for i,x in enumerate(PASSOS) if x<C['b7']-C['b6']-.05];ranger(C['b6']+.8,.14,1,-.4,.45);agua(C['b4']+.1,C['b5'],.02);poe(E,s('breathing-tired/breathing_tired.wav',.8,1.2),C['b7']+.1,.05,0,.1)
sobe(C['b8']-.6,C['b8']+.12,.15);baque(C['b8']+.12,.9,31);poe(E,s(H1,.75),C['b8']+.10,.30,0,.4);ronco(C['b8']+.2,.5,.26);cora(C['b8'],C['c1'],120,140,.34)
# manhã: pia, prato
agua(C['c1'],C['c3'],.05);[bip(C['c1']+x,.012) for x in(.3,.42,.95,1.05)];t0=C['c3']+.03
poe(E,s(A1+'slam_05.ogg',1.7,.5),t0,.22,0,.25);[poe(E,np.sin(2*np.pi*fq*q_(.6))*np.exp(-q_(.6)*(16+j*3))*.5,t0+j*.028,.14,.5*(-1)**j,.35) for j,fq in enumerate((2630,3340,4120,2980,5010,3710,4480))];poe(E,f(G.normal(0,1,int(.5*SR)),[2500,11000])*np.exp(-q_(.5)*13),t0,.24,0,.25);baque(t0,.4,48)
agua(C['c3'],C['d1'],.025);sobe(C['c5']-.4,C['c5']+.5,.10);baque(C['c5']+.5,.65,33);ronco(C['c5']+.5,.5,.20,-.4)
# a fazenda e o pacto
vento(C['d1'],C['d5'],.07);[passo(C['d1']+x,.13,i,.7) for i,x in enumerate(PASSOS) if x<C['d2']-C['d1']];chia(C['d2']+.1,C['d3'],.035)
sobe(C['d3']-.8,C['d3']+.3,.13);baque(C['d3']+.05,1.,28);bate(C['d3']+.08,.35,.4);fogo(C['d3'],C['d5'],.22);ronco(C['d3']+.15,.45,.42);baque(C['d4'],.7,34);ronco(C['d4']+.1,.7,.34,.3)
fogo(C['d5'],C['d6'],.24);[poe(E,f(G.normal(0,1,int(.5*SR)),[200,2400])*np.exp(-q_(.5)*8),C['d5']+.2+i*.45,.16,.6*(-1)**i,.3) for i in range(4)];zumbe(C['d6'],C['e1'],.010,.3);ronco(C['d6']+.8,.42,.18,-.3)
# tio Jorge
vento(C['e1'],C['e3'],.05);[passo(C['e1']+x,.15,i,.75) for i,x in enumerate(PASSOS) if x<C['e2']-C['e1']];baque(C['e2']+.55,.85,31);fogo(C['e2']+.5,C['e3'],.12,.4);ronco(C['e2']+.65,.55,.30,.4)
chuva(C['e3'],C['e4'],.055);amb(C['e3'],C['e4'],60,300,.07,.9,.1,.1);[passo(C['e3']+x,.12,i) for i,x in enumerate(PASSOS) if x<C['e4']-C['e3']];poe(E,sum(np.sin(2*np.pi*x*q_(.35)) for x in(392,494))*np.minimum(1,q_(.35)/.03)*np.minimum(1,(.35-q_(.35))/.05),C['e3']+.7,.035,.4,.5)
vento(C['e4'],C['f1'],.07);fogo(C['e4'],C['f1'],.10);baque(C['e4'],.6,33)
# toda noite, cada vez mais perto
chuva(C['f1'],C['f2'],.08);[passo(C['f1']+x/.68,.26,i,1.05) for i,x in enumerate((.02,.35,.72,1.1)) if x/.68<C['f2']-C['f1']];poe(E,s('breathing-tired/breathing_tired.wav',1.4,1.6),C['f1'],.12,0,.05);ronco(C['f1']+.4,.6,.18,.5);cora(C['f1'],C['f7'],120,132,.30);vento(C['f2'],C['f3'],.05)
agua(C['f3'],C['f4'],.03);baque(C['f3'],.6,36);wet(C['f3']+.3,.14,0,.55);ronco(C['f3']+.9,.6,.16,-.4)
for i in range(3): a=C['f4']+i*(C['f5']-C['f4'])/3;baque(a,.6+.14*i,42-4*i);poe(E,s(MW+f'wood_hit_0{1+i}.ogg',.42),a+.02,.24+.08*i,.3*(-1)**i,.45);piscaL(a,.08)
fogo(C['f5'],C['f6'],.06);[ranger(C['f5']+x,.22,j,.1*j,.36) for j,x in((1,.3),(2,1.4))];[poe(E,s(MW+f'wood_hit_0{1+i%5}.ogg',1.6),C['f5']+.8+i*.11,.10,.2,.4) for i in range(5)];wet(C['f6']+.05,.16,0,.5);ronco(C['f6']+.2,.42,.20,.3);chia(C['f6']+.6,C['f6']+1.4,.02,.3)
ranger(C['f7']+.35,.34,2,-.2,.30);ranger(C['f7']+1.2,.26,1,-.2,.34);[poe(E,s(MW+f'wood_hit_0{1+i%5}.ogg',1.8),C['f7']+.95+i*.08,.12,.4,.4) for i in range(5)];sobe(C['f7']+1.4,C['g1'],.10);baque(C['g1'],.6,34)
cora(C['g1'],C['g3'],140,150,.30);poe(E,s('horror-breathing/horrorbreathing.wav',1.4,3.),C['g1'],.05,0,.1)
# travesseiro e riscos
poe(M,f(G.normal(0,1,int((C['g4']-C['g3'])*SR)),[40,160]),C['g3'],.10);cora(C['g3'],C['g4'],100,84,.42);x=C['g4']+.1
while x<C['h1']-.25: poe(E,f(G.normal(0,1,int(.16*SR)),[1800,7000])*np.sin(np.pi*q_(.16)/.16)**2,x,.075,.4,.15);x+=.31+.05*np.sin(x*7)
# festa
estouro(C['h1']+.25,.34,-.3,.4);festa(C['h1'],C['h3']+.9,.035);chia(C['h1']+.1,C['h1']+1.,.03,.3);baque(C['h3']+.95,.75,32);ronco(C['h3']+1.0,.5,.22,.5);fogo(C['h3']+.8,C['i1'],.07,.5)
# a última noite
vento(C['i1'],C['i2'],.05);poe(E,s('horror-breathing/horrorbreathing.wav',.6,1.6),C['i2']+.3,.16,.6,.4);sobe(C['i3']-.3,C['i3']+.5,.14);baque(C['i3']+.45,1.,29);poe(E,s(H1,.8),C['i3']+.42,.32,0,.3);fogo(C['i3']+.4,C['i5'],.10,.5);wet(C['i4']+.1,.09,0,.5,.3);ranger(C['i4']+.5,.09,1,.2,.32);zumbe(C['i5'],C['j1'],.014,.3);[piscaL(C['i5']+x,.10) for x in(.4,1.2,2.)]
cora(C['i2'],C['j1'],92,124,.34);fogo(C['j1'],C['j2'],.08);ronco(C['j1']-.5,.42,.22);zum(C['j2']+1.4,.18,1.8);sobe(C['j2']+.8,C['j3']+.05,.13)
baque(C['j3']+.05,.9,31);wet(C['j3']+.12,.26,0,.6);poe(E,s('breathing-tired/breathing_tired.wav',1.5,2.6),C['j3']+.4,.12,0,.05);ronco(C['j3']+.3,.5,.22,.5);cora(C['j3'],C['j4'],150,168,.40)
# ele responde
zumbe(C['j4'],C['j5'],.014,.3);ranger(C['j4']+.1,.12,1,0,.6);[passo(C['j5']+x,.26,i) for i,x in enumerate(PASSOS) if x<BOTE-C['j5']-.3];ranger(C['j5']+.4,.12,2,.2,.45);baque(C['j5']+1.05,.9,30);fogo(C['j5']+.8,BOTE,.10);ronco(C['j5']+1.1,.42,.26);cora(C['j5'],BOTE-.4,70,104,.36)
M[int((BOTE-.38)*SR):int(BOTE*SR)]*=.0;susto(BOTE,1.3);ronco(BOTE+.04,.7,.40);fogo(BOTE,FIM,.3)
# ---- mistura
ir=G.normal(0,1,(int(2.4*SR),2))*np.exp(-q_(2.4)*2.6)[:,None];ir=f(f(ir,5200,'lowpass'),160,'highpass');ir/=np.sqrt((ir**2).sum(0));RV=np.stack([fftconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
fk=np.zeros(N);[fk.__setitem__(slice(int((vz(k_)-.1)*SR),int((vz(k_)+Fm.DUR[K_[k_]])*SR)),1) for k_ in('k0','k1','k2')];fk=np.convolve(fk,np.ones(k)/k,'same');M*=(1-.45*fk)[:,None];E*=(1-.45*fk)[:,None];du=(1-.50*fala)[:,None];de=(1-.30*fala)[:,None];sb=np.zeros(N);[sb.__setitem__(slice(int((vz(k_)-.1)*SR),int((vz(k_)+Fm.DUR[K_[k_]]+.1)*SR)),1) for k_ in('s0','j0','b0','na')];sb=np.convolve(sb,np.ones(k)/k,'same');sw=(1-.34*sb)[:,None]
X=M*1.05*du*sw+E*.95*de*sw+V*1.35+RV*.42*de;X=f(X,28,'highpass')
if '-v' in sys.argv: [print(n,round(20*np.log10(np.sqrt((V[int(a*SR):int((a+2)*SR)]**2).mean())/np.sqrt(((X-V*1.35)[int(a*SR):int((a+2)*SR)]**2).mean())/1*1.35),1)) for n,a in VOZ.items()]
e=np.sqrt(np.convolve((X**2).mean(1),np.ones(4800)/4800,'same'));X*=np.minimum(1,(.26/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;c_=int((FIM-.25)*SR);X[c_:]*=np.linspace(1,0,N-c_)[:,None]**2
wavfile.write(B+'som.wav',SR,(np.clip(X,-1,1)*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
