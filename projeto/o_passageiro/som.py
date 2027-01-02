"""som.py — O Passageiro: trilha, banheiro com eco, efeitos e vozes"""
import numpy as np,subprocess,sys,json,os
os.environ['S2']='.5'
sys.path.insert(0,'@RAIZ@/k29');import filme as Fm
from filme import VOZ,w as pw,K_,FIM,CENAS,ww,T0,PER,T5,SUS1,PR1,CLI,SUS2,FALA_FIM,FECHA,_ix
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
    if w=='n': x=f(le(p,1,'atempo=1.12'),70,'highpass');x=x+.35*f(x,[70,190])+.20*f(x,[2500,6500]);al,rv=.175,.05
    elif w=='f': x=f(le(p),130,'highpass');x=x+.7*f(x,[1800,7000]);al,rv=.25,.03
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
    
    x=x*al/rms(x);x=np.tanh(x*1.25)/1.25;poe(V,x,a,1.,0,rv);i=int(a*SR);fala[i:i+len(x)]=1
k=int(.2*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
# ---- música
def mus(p,ss,a,b,g,fi=1.2,fo=1.2,lp=None):
    x=le(S+f'mk_{p}.mp3',2,None,ss,b-a);r=np.sqrt((x**2).mean())+1e-6;x=x*(.10/r);x=np.tanh(x*1.2)/1.2;x=f(x,lp,'lowpass') if lp else x;n=len(x);e=np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n/SR-np.arange(n)/SR)/fo);i=int(a*SR);n=min(n,N-i);M[i:i+n]+=(x*e[:,None]*g)[:n]
C=C_
mus('UnseenHorrors',60,0.,C['b1']+.3,.50,.1,.8);mus('LongNoteTwo',60,C['b1']-.2,C['b4']+.6,.42,.8,.8);mus('TheDread',30,C['b4'],C['c1']+.3,.50,.8,.6)
mus('EchoesofTime',30,C['c1']-.2,C['c3']+.2,.40,.6,.5);mus('TheHouseofLeaves',40,C['c3']-.2,C['d1']+.3,.34,.4,.8);mus('DarkestChild',50,C['d1']-.2,C['d5']+.2,.62,.4,.5);mus('LongNoteTwo',150,C['d5'],T0+PER*2,.55,.4,.8)
mus('NightmareMachine',28,T0+PER*2-.1,T5+.25,.70,.3,.25)
mus('GhostProcessional',30,C['g1']+.3,C['g3']+.2,.42,1.2,.8);mus('TheDread',90,C['g3']-.2,C['h1']+.3,.52,.8,.6);mus('EchoesofTime',60,C['h1']-.1,C['h2']+.4,.40,.4,.7);mus('Ossuary6Air',100,C['h2'],FALA_FIM+1.2,.50,1.,.5)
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
[zum(a,.06,.3,.4*(-1)**i) for i,(a,fn) in enumerate(CENAS) if 0<i<len(CENAS)-1 and fn.__name__ not in('t1','t2','t3','t4','t5','t6','preto1','h4','h5','h6','h7','h8','preto')]
def chuva(a,b,g=.06): amb(a,b,900,7500,g,.2,.08,.10,.15);amb(a,b,200,700,g*.5,.3,.08,.10,.2)
def vento(a,b,g=.05): amb(a,b,180,900,g,.6,.2,.25,.6)
def motorC(a,b,g=.10,r=1.,fi=.15,fo=.15):
    """motor do carro por dentro: ronco grave, com pneu na pista molhada"""
    q=q_(b-a);e=np.minimum(1,q/fi)*np.minimum(1,(b-a-q)/fo);h=2*np.pi*np.cumsum(43*r*(1+.03*np.sin(q*.9)))/SR;x=np.sin(h)+.6*np.sin(2*h+.4)+.35*np.sin(3*h)+.2*np.sin(5*h);poe(E,(x*.4+f(G.normal(0,1,len(q)),[60,480])*.9)*e,a,g,0,.03)
def apito(a,g=.10):
    """aviso de cinto: dois tons curtos"""
    q=q_(.24);poe(E,(np.sin(2*np.pi*1180*q)+.35*np.sin(2*np.pi*2360*q)+.2*np.sin(2*np.pi*3540*q))*np.minimum(1,q/.006)*np.minimum(1,(.24-q)/.03),a,g,.1,.10)
def fecha_(a,g=.8,rev=.35):
    """o clique do cinto: língua de metal raspando, trava"""
    q=q_(.12);poe(E,f(G.normal(0,1,len(q)),[2200,9000])*np.sin(np.pi*q/.12)**2*.35,a-.11,g*.35,.1,rev);poe(E,s(A1+'switch_01.ogg',.8),a,g*.8,.1,rev);poe(E,s(A1+'key_open_01.ogg',1.3,.25),a+.005,g*.45,.1,rev);poe(E,s(MW+'wood_hit_05.ogg',1.7,.2),a+.01,g*.4,.1,rev)
def lampada(a,g=.12):
    """lâmpada do túnel passando"""
    q=q_(.5);w_=np.sin(np.pi*q/.5)**3;poe(E,f(G.normal(0,1,len(q)),[250,1600])*w_,a-.25,g,-.2,.3);poe(E,np.sin(2*np.pi*70*q)*w_*.6,a-.25,g,0,.1)
def resp(a,d,g,v=1.): poe(E,s('horror-breathing/horrorbreathing.wav',v,d),a,g,0,.05)
def porta_(a,g=.9): poe(E,s(A1+'slam_05.ogg',.9),a,g,0,.30);poe(E,s(MW+'wood_hit_03.ogg',.6),a,g*.6,.1,.3);poe(E,s(A1+'metal_05.ogg',.9,.4),a+.01,g*.2,-.2,.3);baque(a,g*.7,52)
GR='horror-scream1/scream_horror1.mp3'
def bote(a,g=1.):
    """susto: silêncio antes, tudo de uma vez depois"""
    poe(E,s(JS,1.,1.4),a-.01,.75*g,0,.1);poe(E,s(H1),a,.70*g,0,.15);poe(E,s(H2),a,.45*g,0,.15);poe(E,s(GR,1.12,1.15),a+.02,.62*g,-.25,.15);poe(E,s(GR,.78,1.15),a+.03,.55*g,.25,.15);baque(a,1.*g,38);q=q_(1.);poe(E,f(G.normal(0,1,len(q)),[300,8000])*np.exp(-q*5),a,.30*g)
# gancho: o apito vem antes de tudo
motorC(0.,C['b1'],.13);chuva(0.,C['b1'],.045);[apito(k*.5,.13) for k in range(int(pw('n0',17)*2)+1) if k*.5<pw('n0',17)-.1]
baque(.0,.5,40);baque(C['a2'],.35,44);[ranger(C['a3']+.9,.12,1,0,.6),baque(C['a3']+1.0,.35,36)]
z=ww('n0','eu',0)+.0;zr=pw('n0',22)+.10;poe(E,s(A1+'explosion.ogg',.55,2.4),zr,.55,0,.5);baque(zr,.8,34);poe(E,s(H1,.75),zr+.02,.30,0,.4)
# o beco
chuva(C['b1'],C['b2'],.06);chuva(C['b2'],C['b3'],.022);chuva(C['b3'],C['b4'],.055);chuva(C['b4'],C['c1'],.020);motorC(C['b1'],C['b2'],.12,.9);motorC(C['b2'],C['c1'],.045,.62);zumbe(C['b1'],C['b4'],.010,.3)
pt=pw('n1',_ix('n1','porta')+3);bt=pw('n1',_ix('n1','bateu'));poe(E,s(A1+'key_open_01.ogg',.9),pt-.12,.22,-.3,.3);ranger(pt,.24,2,-.3,.55);porta_(bt,1.)
baque(C['b5'],.45,34);[gota(C['b5']+x,.2,.05) for x in(.15,.62,1.0)];poe(E,s('ghost-breath/ghostbreath.flac',.6,1.6),C['b5']+.1,.10,.4,.5)
# o posto
zumbe(C['c1'],C['c4'],.012,-.3);amb(C['c1'],C['d1'],120,900,.03,.4);motorC(C['c1'],C['c2'],.07,.7,.05,.9);[passo(C['c1']+x,.05,i) for i,x in enumerate((.4,1.,1.6))]
baque(C['c3'],.55,33);poe(E,s(H1,.7),C['c3'],.18,0,.5);gota(C['c3']+.4,.2,.05)
for i,x in enumerate((0.,.13)): poe(E,s(MW+'wood_hit_02.ogg',1.35),C['c4']+x,.55-.12*i,-.2,.15);poe(E,s(A1+'glass_02.ogg',.8,.15),C['c4']+x,.12,-.2,.1)
cora(C['c5']-.3,C['d1'],88,96,.40)
# estrada
motorC(C['d1'],C['t1'],.16,1.25,.05);chuva(C['d1'],C['t1'],.045);k=np.ceil((pw('n3',4)-.05)*2)/2
while k<pw('n3',18)-.02: apito(k,.12);k+=.5
cora(C['d3'],T0,96,128,.32);cl=pw('n3',FECHA)+.12;ranger(cl-.8,.08,1,.2,1.3);fecha_(cl,1.05);baque(cl+.02,.6,36);resp(C['e1'],2.2,.05,1.2)
# túnel: sem música por cima, só o que ele ouve
q=q_(SUS1-.42-T0);amb(T0,SUS1-.42,70,420,.075,.3,.3,.06,.2);motorC(T0,SUS1-.42,.085,1.05,.2,.06)
[lampada(T0+PER*(k+.35),.13) for k in range(int((T5-T0)/PER)+2) if T0+PER*(k+.35)<SUS1-.5]
baque(T0+PER*2.2,.55,33);baque(T0+PER*3.2,.75,31);poe(E,s('ghost-breath/ghostbreath.flac',.5,1.4),T0+PER*3.1,.13,.3,.5);baque(T0+PER*4.2,1.,28);poe(E,s(H1,.6),T0+PER*4.2,.22,.2,.4);cora(T0+PER*2,T5+.5,132,150,.34);resp(T5+.35,.95,.13,.9)
bote(SUS1,1.15)
# batida no escuro
t0=PR1-.02;poe(E,s(A1+'slam_05.ogg',.55),t0,1.,0,.4);poe(E,s(A1+'metal_05.ogg',.5),t0+.03,.6,-.3,.4);poe(E,s(A1+'glass_02.ogg',.9),t0+.05,.5,.3,.4);baque(t0,1.,36);[tique(t0+.5+k*.28,.03,.6) for k in range(3)];q=q_(1.5);poe(E,np.sin(2*np.pi*3900*q)*np.exp(-q*1.6),t0+.05,.022,0,.1)
chuva(C['g1']-.5,C['g2'],.055);[tique(np.ceil(C['g1']/.7)*.7+k*.35,.07,.45) for k in range(7)];[passo(C['g1']+x,.17,i,.8) for i,x in enumerate(corpo.pisadas('08_04',30,210)) if x<C['g2']-C['g1']]
# lava-rápido
agua(C['g2'],C['g3'],.075);agua(C['g3'],C['h1'],.018);amb(C['g2'],C['h1'],1500,6000,.010,.6);q=q_(1.5);poe(E,f(G.normal(0,1,len(q))*(G.random(len(q))<.03)*4,[1500,7000])*np.sin(np.pi*q/1.5),C['g3']+.5,.05,.2,.1);baque(C['g3']+.9,.5,34);baque(C['g4'],.6,32)
motorC(C['h1'],C['h2'],.10,1.1,.1,.7);amb(C['h1'],C['h2'],1500,6500,.012,.6)
# a cama
amb(C['h2'],CLI-.25,60,260,.026,.4);grilo(C['h2'],C['h3'],.012);[tique(C['h2']+k*1.,.04,.7) for k in range(9) if C['h2']+k<CLI-.4]
af=pw('n5',_ix('n5','afundou'));ranger(af-.05,.30,1,.35,.42);ranger(af+.75,.26,2,.35,.36);ranger(FALA_FIM+.25,.16,1,.35,.32);cora(C['h4']+.2,C['h5'],96,118,.42)
poe(E,s(A1+'switch_01.ogg',1.1),C['h5']+.12,.42,.4,.1);resp(C['h6']+.05,.9,.12,.85);poe(E,s(A1+'switch_01.ogg',.95),C['h7']-.10,.42,.4,.1)
fecha_(CLI,1.25,.5)
bote(SUS2,1.35)
k=int(.2*SR)
# ---- mistura
ir=G.normal(0,1,(int(2.4*SR),2))*np.exp(-q_(2.4)*2.6)[:,None];ir=f(f(ir,5200,'lowpass'),160,'highpass');ir/=np.sqrt((ir**2).sum(0));RV=np.stack([fftconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
du=(1-.50*fala)[:,None];de=(1-.30*fala)[:,None];sb=np.zeros(N);[sb.__setitem__(slice(int((vz(k_)-.1)*SR),int((vz(k_)+Fm.DUR[K_[k_]]+.1)*SR)),1) for k_ in('s0',)];sb=np.convolve(sb,np.ones(k)/k,'same');sw=(1-.34*sb)[:,None]
X=M*1.05*du*sw+E*.95*de*sw+V*1.35+RV*.42*de;X=f(X,28,'highpass')
if '-v' in sys.argv: [print(n,round(20*np.log10(np.sqrt((V[int(a*SR):int((a+2)*SR)]**2).mean())/np.sqrt(((X-V*1.35)[int(a*SR):int((a+2)*SR)]**2).mean())/1*1.35),1)) for n,a in VOZ.items()]
e=np.sqrt(np.convolve((X**2).mean(1),np.ones(4800)/4800,'same'));X*=np.minimum(1,(.26/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;gn=np.ones(N)*.80;[gn.__setitem__(slice(int(z*SR),int((z+1.05)*SR)),1.12) for z in(SUS1,SUS2)];[gn.__setitem__(slice(int((z-.36)*SR),int((z-.015)*SR)),.05) for z in(SUS1,SUS2)];kk=np.ones(240)/240;X=np.clip(X*np.convolve(gn,kk,'same')[:,None],-.97,.97);c_=int((FIM-.25)*SR);X[c_:]*=np.linspace(1,0,N-c_)[:,None]**2
wavfile.write(B+'som.wav',SR,(np.clip(X,-1,1)*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
