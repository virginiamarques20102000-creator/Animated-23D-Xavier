"""som.py — A Foto de Aniversário: trilha, banheiro com eco, efeitos e vozes"""
import numpy as np,subprocess,sys,json,os
os.environ['S2']='.5'
sys.path.insert(0,'@RAIZ@/k29');import filme as Fm
from filme import VOZ,w as pw,K_,SOPRO,FLASH,BOTE,FIM,CENAS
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
    elif w=='m': x=f(le(p),100,'highpass');x=x+.25*f(x,[2500,7500]);al,rv=.165,.10
    elif w=='s':
        x=f(le(p,1,'rubberband=pitch=1.09:formant=preserved'),95,'highpass');q=np.arange(len(x))/SR;u=q/q[-1];L=np.sin(2*np.pi*6.6*q+1.1*np.sin(q*2.3))+.4*np.sin(2*np.pi*9.7*q);m=.5+.7*u
        x=np.interp(np.arange(len(x))+SR*.00070*L*m,np.arange(len(x)),x)*(1-.28*(.5+.5*L/1.4)*m);ev=np.sqrt(np.convolve(x**2,np.ones(900)/900,'same'));x=x+.42*f(x,[2600,8500])+.34*f(G.normal(0,1,len(x)),[1800,7500])*ev;al,rv=(.125,.13) if n[:2]=='s0' else ((.235,.17) if n[:2]=='s1' else (.185,.20))
        if n[:2]=='s0': poe(V,f(x,[400,5000])*.15*al/rms(x),a+.09,1.,.7,.5);poe(V,f(x,[400,5000])*.15*al/rms(x),a+.13,1.,-.7,.5)
    elif w=='k':   # o demônio copia a voz da mãe: começa quase igual e vai apodrecendo
        x=f(le(p,1,'rubberband=pitch=.90'),80,'highpass');o=f(le(p,1,'rubberband=pitch=.46'),2200,'lowpass');z=f(le(p,1,'rubberband=pitch=.62'),3500,'lowpass');k=min(len(x),len(o),len(z));q=np.arange(k)/SR;u=np.clip(q/q[-1]*1.5-.1,0,1);x=1.25*x[:k]/rms(x)*(1-.28*u)+(.30+.75*u)*o[:k]/rms(o)*(1+.35*np.sin(2*np.pi*31*q))+.55*u*np.tanh(z[:k]/rms(z)*1.6);x=x+.4*f(x,[1800,7000]);x*=.1;al,rv=.275,.16
        for j,(pt,pn) in enumerate(((1.06,-.8),(.80,.8),(.55,-.5))): y=le(p,1,f'rubberband=pitch={pt}');poe(V,f(y,[200,5000])*.045/rms(y),a+.06+.05*j,1.,pn,.45)
    if n[:2]=='n8': al=.215
    x=x*al/rms(x);x=np.tanh(x*1.25)/1.25;poe(V,x,a,1.,0,rv);i=int(a*SR);fala[i:i+len(x)]=1
k=int(.2*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
# ---- música
def mus(p,ss,a,b,g,fi=1.2,fo=1.2,lp=None):
    x=le(S+f'mk_{p}.mp3',2,None,ss,b-a);r=np.sqrt((x**2).mean())+1e-6;x=x*(.10/r);x=np.tanh(x*1.2)/1.2;x=f(x,lp,'lowpass') if lp else x;n=len(x);e=np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n/SR-np.arange(n)/SR)/fo);i=int(a*SR);n=min(n,N-i);M[i:i+n]+=(x*e[:,None]*g)[:n]
C=C_
mus('Anxiety',20,.0,C['b1']+.3,.66,.15,.8);mus('EchoesofTime',30,C['b1']-.3,C['d1']+.2,.62,1.,1.2);mus('TheHouseofLeaves',40,C['d1']-.6,C['g1']+.6,.78,1.2,1.4);mus('Ossuary6Air',100,C['f1'],SOPRO,.42,2.,.15)
mus('GhostProcessional',30,C['g1'],SOPRO,.55,1.2,.08);mus('NightmareMachine',28,C['h2'],C['h5'],.74,.6,.4);mus('NightmareMachine',60,C['h5']-.1,FLASH,1.0,.1,.04);mus('EchoesofTime',60,C['i2'],C['j1']+.6,.40,1.2,1.2);mus('Anxiety',60,C['j1'],BOTE-.45,.60,1.5,.12)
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
# ar da casa, noite lá fora
for a,b in((0,C['a2']),(C['b1'],C['b5']),(C['c1'],C['c2']),(C['g1'],FLASH),(C['i1'],BOTE)): amb(a,b,70,260,.028,.4)
for a,b in((C['c1'],C['d1']),(C['e1'],C['f2']),(C['g1'],SOPRO)): grilo(a,b,.008)
# gancho
baque(.0,.7,38);poe(E,s(H1,.8),.0,.26,0,.4);fogo(.0,C['a2'],.05);sobe(.1,.95,.10);baque(.95,.55,34);ronco(.9,.5,.24,.4);cora(.2,C['b1'],84,112,.30)
papel(C['a2']+.05,.16);papel(C['a2']+1.2,.09,.3);poe(E,s('ghost-breath/'+os.listdir(S+'ghost-breath')[0],.7,1.4),C['a3']+.1,.12,-.4,.6);sobe(C['a4']-.7,C['a4']+1.1,.13);fogo(C['a4']+.3,C['b1'],.14,.3);ronco(C['a4']+.75,.55,.30,.3);baque(C['a4']+1.1,.7,33)
# festa com a mãe
festa(C['b1'],C['b4'],.022);flash(C['b3']+.55,.34);baque(C['b5']+.28,.5,34);sobe(C['b5']-.7,C['b5']+.3,.09);poe(E,s('horror-breathing/horrorbreathing.wav',.6,1.8),C['b5']+.3,.13,.5,.6)
# luto, álbum
q=q_(3.2);poe(M,sum(np.sin(2*np.pi*fq*q+i)*np.sin(np.pi*q/3.2)**1.5 for i,fq in enumerate((220,262,330,440))),C['c1']-.2,.035,0,.9);papel(C['c2']+.1,.17);papel(C['c2']+1.3,.12,-.3);ranger(C['c2']+.5,.06,1,-.4,.5)
# três fotos, cada uma mais perto
for i,(p1,p2) in enumerate((('d1','d2'),('d3','d4'),('d5','d6'))): papel(C[p1]+.05,.17,.3*(-1)**i);flash(C[p2],.20+.05*i);baque(C[p2]+.02,.45+.16*i,40-3*i);fogo(C[p2]+.1,(C['d3'],C['d5'],C['e1'])[i],.05+.05*i,.3);ronco(C[p2]+.35,.62-.06*i,.12+.08*i,.4);sobe(C[p2]-.8,C[p2],.05+.03*i)
grilo(C['d2'],C['d3'],.02);cora(C['d1'],C['f1'],72,112,.30);wet(C['d6']+.45,.16,0,.6,.4);ranger(C['d6']+.5,.16,1,.4,.45)
poe(E,s('breathing-tired/breathing_tired.wav',1.1,3.),C['e1']+.2,.07,0,.05)
# o bilhete
papel(C['f1']+.3,.18);papel(C['f1']+.75,.12);chia(C['f2']+.1,C['f2']+1.2,.02,.3)
for i in range(4): a=C['f3']+i*(C['f4']-C['f3'])/4;flash(a,.16+.05*i);baque(a,.5+.12*i,44-4*i);poe(E,s(MW+f'wood_hit_0{1+i}.ogg',.45),a+.03,.20+.06*i,.3*(-1)**i,.4)
ronco(C['f4']-.5,.5,.26);cora(C['f4'],C['g1'],98,84,.34);flash(C['f5']+.95,.34)
# sozinho
[passo(C['g1']+x,.24,i) for i,x in enumerate(PASSOS) if .1<x<2.8];fogo(C['g1'],C['g2'],.02);poe(E,s(MW+'wood_hit_01.ogg',1.1),C['g2']+.55,.20,.2,.25);bip(C['g2']+1.25,.08)
x=C['g3']+.1
while x<SOPRO-.1: bip(x,.055);x+=.625 if x<C['g5'] else .31
ranger(C['g4']+.35,.20,1,0,.6);poe(E,s(MW+'wood_squeak_01.ogg',.7,.6),C['g4']+.5,.10,-.2,.3);cora(C['g4'],SOPRO,74,104,.32)
# a vela apaga: silêncio
q=q_(.8);poe(E,f(G.normal(0,1,len(q)),[300,3200])*np.sin(np.pi*np.clip(q/.5,0,1))**2,SOPRO-.12,.30,0,.4);baque(SOPRO,.75,30);amb(SOPRO,C['h3'],45,160,.07,.5,.05,.2)
wet(C['h2']+.15,.12,0,.5,.3);[poe(E,s(MW+f'wood_hit_0{1+i%5}.ogg',1.7),C['h2']+.15+i*.085,.09,.5-.1*i,.4) for i in range(5)];ranger(C['h2']+.2,.18,1,.4,.4);ranger(C['h2']+.62,.16,2,-.4,.38);sobe(C['h2'],C['h3']+.1,.12);drone(C['h2'],FLASH,34,.06)
baque(C['h3']+.05,.8,31);fogo(C['h3'],FLASH,.07,.3);ronco(C['h3']-.7,.42,.18,.3);wet(C['h4']+.05,.20,0,.5);ronco(vz('s1')-.75,.6,.20,.2);poe(E,s('16-monster-growls/monster.12.ogg',.55),C['h5']-.35,.24,.3,.5)
cora(C['h3'],FLASH,120,172,.36);poe(E,s('horror-breathing/horrorbreathing.wav',1.4,3.),C['h5'],.07,0,.1)
sobe(FLASH-1.7,FLASH,.20);poe(E,s(JS),C['h7'],.34,0,.2);poe(E,s(H1),C['h7'],.42,0,.2);baque(C['h7'],.6);ronco(C['h7']+.05,.8,.46)
# flash e silêncio
flash(FLASH,.75);baque(FLASH,.5,36);q=q_(2.2);poe(E,np.sin(2*np.pi*3900*q)*np.exp(-q*1.9)*.05,FLASH+.05,.6,0,.2);M[int((FLASH+.02)*SR):int(C['i2']*SR)]*=.12
zumbe(C['i2'],C['j4'],.008,.3);poe(E,s('breathing-tired/breathing_tired.wav',1.,3.2),FLASH+.9,.10,0,.08);cora(C['i1']+.5,C['j1'],112,70,.24);bip(C['i3']+.02,.05)
# a virada
sobe(C['j1'],C['j2']+.1,.10,180,1500);ranger(C['j1']+.9,.12,1,0,.35);baque(C['j2'],.6,32);cora(C['j2'],BOTE-.4,58,96,.36);[bip(C['j3']+.2+i*.625,.05) for i in range(3)];sobe(C['j4']-.3,C['k1'],.13);[piscaL(C['j4']+x,.13) for x in(.1,.35,.7,1.)];ranger(C['j4']+.35,.22,2,.2,.3);poe(E,s('ghost-breath/'+os.listdir(S+'ghost-breath')[0],.6,1.6),C['j4']+.2,.16,0,.6)
baque(C['k1']+.02,.9,30);poe(E,s(H1,.75),C['k1']-.25,.20,0,.4);fogo(C['k1'],BOTE,.05);ronco(C['k1']-.5,.40,.20);ronco(C['k2']+1.0,.45,.10,-.3);wet(C['k2']+.1,.14,0,.5)
M[int((BOTE-.42)*SR):int(BOTE*SR)]*=.0;susto(BOTE,1.3);ronco(BOTE+.04,.7,.40);fogo(BOTE,FIM,.3)
# ---- mistura
ir=G.normal(0,1,(int(2.4*SR),2))*np.exp(-q_(2.4)*2.6)[:,None];ir=f(f(ir,5200,'lowpass'),160,'highpass');ir/=np.sqrt((ir**2).sum(0));RV=np.stack([fftconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
fk=np.zeros(N);fk[int((vz('k0')-.1)*SR):int((vz('k0')+3.6)*SR)]=1;fk=np.convolve(fk,np.ones(k)/k,'same');M*=(1-.45*fk)[:,None];E*=(1-.45*fk)[:,None];du=(1-.50*fala)[:,None];de=(1-.30*fala)[:,None];sb=np.zeros(N);[sb.__setitem__(slice(int((vz(k_)-.1)*SR),int((vz(k_)+Fm.DUR[K_[k_]]+.1)*SR)),1) for k_ in('s0','s1','m0')];sb=np.convolve(sb,np.ones(k)/k,'same');sw=(1-.34*sb)[:,None]
X=M*1.05*du*sw+E*.95*de*sw+V*1.35+RV*.42*de;X=f(X,28,'highpass')
if '-v' in sys.argv: [print(n,round(20*np.log10(np.sqrt((V[int(a*SR):int((a+2)*SR)]**2).mean())/np.sqrt(((X-V*1.35)[int(a*SR):int((a+2)*SR)]**2).mean())/1*1.35),1)) for n,a in VOZ.items()]
e=np.sqrt(np.convolve((X**2).mean(1),np.ones(4800)/4800,'same'));X*=np.minimum(1,(.26/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;c_=int((FIM-.25)*SR);X[c_:]*=np.linspace(1,0,N-c_)[:,None]**2
wavfile.write(B+'som.wav',SR,(np.clip(X,-1,1)*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
