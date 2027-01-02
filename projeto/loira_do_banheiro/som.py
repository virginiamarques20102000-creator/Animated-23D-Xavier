"""som.py — A Última Porta: trilha, banheiro com eco, efeitos e vozes"""
import numpy as np,subprocess,sys,json,os
os.environ['S2']='.5'
sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/k29');import filme as Fm
from filme import VOZ,w as pw,K_,BATE,BAT,BAT2,APAGA,VOLTA,MONSTRO,SOLTA,PULA,CENAS
from math import sin as math_sin
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
B='/tmp/claude-0/s/651813703852/scratchpad/k29/';S='/tmp/claude-0/s/651813703852/scratchpad/k25/sfx/';SR=48000;D=103.81;N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR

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
    elif n[:2]=='s4': x=f(le(p),80,'highpass');x=x+.25*f(x,[90,220])+.2*f(x,[2500,6500]);al,rv=.150,.34   # falando alto no banheiro vazio
    elif n[:2]=='s2': x=f(le(p,1,'atempo=.92'),70,'highpass');x=x+.4*f(x,[70,200])+.35*f(x,[2600,8000]);al,rv=.165,.07
    elif w=='s':
        x=f(le(p,1,'rubberband=pitch=1.09:formant=preserved'),95,'highpass');q=np.arange(len(x))/SR;u=q/q[-1];L=np.sin(2*np.pi*6.6*q+1.1*np.sin(q*2.3))+.4*np.sin(2*np.pi*9.7*q);m=.5+.7*u
        x=np.interp(np.arange(len(x))+SR*.00070*L*m,np.arange(len(x)),x)*(1-.28*(.5+.5*L/1.4)*m);ev=np.sqrt(np.convolve(x**2,np.ones(900)/900,'same'));x=x+.42*f(x,[2600,8500])+.34*f(G.normal(0,1,len(x)),[1800,7500])*ev;al,rv=(.125,.13) if n[:2]=='s0' else ((.235,.17) if n[:2]=='s1' else (.185,.20))
        if n[:2]=='s0': poe(V,f(x,[400,5000])*.15*al/rms(x),a+.09,1.,.7,.5);poe(V,f(x,[400,5000])*.15*al/rms(x),a+.13,1.,-.7,.5)
    elif w=='l':   # a professora: morta = fria e com eco; viva = perto e limpa
        x=f(le(p,1,'rubberband=pitch='+('.88' if n[:2]=='l0' else '.93')),110,'highpass');x=x+.3*f(x,[2500,8000]);al,rv=.185,.07
        if n[:2]=='l0': y=le(p,1,'rubberband=pitch=.62');y=f(y,2600,'lowpass');k=min(len(x),len(y));x=x/rms(x)*.1;x[:k]+=y[:k]/rms(y)*.042;poe(V,f(x,[500,6000])*.05/rms(x)*.6,a+.11,1.,.8,.6);poe(V,f(x,[500,6000])*.05/rms(x)*.6,a+.17,1.,-.8,.6);rv=.42
    elif w=='k':   # a coisa imita a voz DELE: a fala dele, mais grave, dobrada e com várias bocas atrasadas
        x=f(le(p,1,'rubberband=pitch=.80:tempo=.88'),65,'highpass');o=f(le(p,1,'rubberband=pitch=.60:tempo=.88'),1800,'lowpass');k=min(len(x),len(o));x=x[:k];q=np.arange(k)/SR;x=np.tanh(x/abs(x).max()*2.2);x=x/rms(x)+.75*o[:k]/rms(o)*(1+.25*np.sin(2*np.pi*29*q))+.6*f(x,[1800,7000])/rms(x);x*=.1;al,rv=.235,.20
        for j,(pt,pn) in enumerate(((1.12,-.8),(.95,.8),(1.3,-.4),(.72,.5))): y=le(p,1,f'rubberband=pitch={pt}:tempo=.88');poe(V,f(y,[250,5000])*.050/rms(y),a+.05+.045*j,1.,pn,.4)
    x=x*al/rms(x);x=np.tanh(x*1.25)/1.25;poe(V,x,a,1.,0,rv);i=int(a*SR);fala[i:i+len(x)]=1
k=int(.2*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
# ---- música
def mus(p,ss,a,b,g,fi=1.2,fo=1.2,lp=None):
    x=le(S+f'mk_{p}.mp3',2,None,ss,b-a);r=np.sqrt((x**2).mean())+1e-6;x=x*(.10/r);x=np.tanh(x*1.2)/1.2;x=f(x,lp,'lowpass') if lp else x;n=len(x);e=np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n/SR-np.arange(n)/SR)/fo);i=int(a*SR);n=min(n,N-i);M[i:i+n]+=(x*e[:,None]*g)[:n]
mus('Anxiety',20,.0,vz('s4')+.2,.62,.3,.9);mus('TheHouseofLeaves',40,VOLTA,C_['f2']+1.,.72,.8,1.5);mus('Ossuary6Air',100,VOLTA+1,C_['f3'],.42,2.,1.)
mus('NightmareMachine',28,MONSTRO,vz('k0')-.1,.75,.4,.5);mus('NightmareMachine',60,C_['g3']-.05,BATE+.05,1.05,.04,.12);mus('EchoesofTime',30,BATE+1.2,vz('s3')+1.2,.66,1.8,1.5);mus('GhostProcessional',30,C_['k2'],SOLTA+.2,.70,1.5,1.2)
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
def papel(a,g=.07,p=0): poe(E,s(A1+f'paper_0{1+int(a*7)%4}.ogg',.8+.3*((a*3.7)%1)),a,g,p,.2)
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
# banheiro: ar, zumbido da lâmpada, gotas e canos
for a,b in((1.5,APAGA),(VOLTA,C_['i3']),(C_['i4'],C_['m2']),(C_['n1'],PULA)): zumbe(a,b,.011,.3);amb(a,b,70,260,.030,.4)
amb(0,1.6,60,240,.05);amb(APAGA,VOLTA,50,170,.06,.5,.05,.1);g=np.random.default_rng(12);x=1.9
while x<PULA-.2:
    if not(C_['i3']<x<C_['i4'] or C_['m2']<x<C_['n1'] or C_['g3']<x<BATE): gota(x,g.uniform(-.8,.8),g.uniform(.03,.06))
    x+=g.uniform(.7,1.5)
[cano(a,.07,v,p) for a,v,p in((5.3,.5,-.6),(14.2,.42,.6),(35.2,.45,-.5),(45.6,.4,.7),(83.2,.5,-.6),(91.1,.42,.6))]
for a,d in Fm.QUEDA: piscaL(a);piscaL(a+d,.06)
[zum(a,.075,.3,.4*(-1)**i) for i,(a,fn) in enumerate(CENAS) if 0<i<len(CENAS)-1]
# gancho
[bate(b,.85+.12*i,.66-.04*i) for i,b in enumerate(BAT)];chia(.1,1.4,.035);baque(1.55,.4,40);poe(E,s('horror-breathing/horrorbreathing.wav',1.1,2.),1.55,.09,0,.1);cora(1.7,6.8,88,112,.30);[ranger(C_['a3']+.25+i*.7,.12,i+1,.2,.5) for i in range(2)];[passo(C_['a4']+x,.17,i) for i,x in enumerate(corpo.pisadas('08_04',20,200,.86)) if x<2.];[passo(C_['e1']+x,.10,i) for i,x in enumerate(corpo.pisadas('17_03',520,199)) if x<2.4];sobe(4.6,C_['a5'],.09);baque(C_['a5'],.55,36);poe(E,s(H2,.8),C_['a5'],.10,0,.5)
# dois meses
t0=C_['b2'];poe(E,s(A1+'toilet_01.ogg',.9),t0+.05,.34,0,.4);poe(E,s(A1+'switch_02.ogg',.7),t0+.02,.25,0,.4);agua(t0+.1,C_['b3']+.3,.05);amb(C_['b3'],C_['b4'],300,900,.03,2.);poe(E,s('ghost-breath/'+os.listdir(S+'ghost-breath')[0],.8,1.4),C_['b3']+.3,.12,.5,.7);wet(C_['b4']+.1,.17,0,.6);wet(C_['b4']+.75,.14,1,.6);cano(C_['b4'],.14,.4)
[passo(C_['c1']+x,.24,i) for i,x in enumerate(PASSOS)];baque(C_['c2'],.3,40)
# provocação, apagão
M[int((vz('s4')+3.4)*SR):int(APAGA*SR)]*=.35;sobe(vz('s4')+2.6,APAGA,.09);poe(E,s('horror-breathing/horrorbreathing.wav',.6,1.6),pw('s4',4)+.2,.12,.6,.7);q=q_(.9);poe(E,s(A1+'glass_02.ogg',.9),APAGA,.30,0,.6);poe(E,f(G.normal(0,1,len(q)),[2000,11000])*np.exp(-q*7),APAGA,.22,0,.4);baque(APAGA,.8,34);cora(APAGA+.2,C_['e1'],62,100,.36);piscaL(VOLTA-.25);piscaL(VOLTA,.16);baque(VOLTA,.65,33);poe(E,s(H1,.8),VOLTA,.24,0,.5)
for i in range(16):   # ela segura, a porta geme
    a=C_['d2']+.2+i*(2*np.pi/9)
    if a<C_['e2']-.2 and not C_['d4']<a<C_['e1']: poe(E,s(MW+'wood_hit_01.ogg',.5),a,.16,.1,.5);ranger(a+.05,.07,i,.1,.45)
poe(E,s('breathing-tired/breathing_tired.wav',1.1,3.6),C_['d4']+.3,.08,0,.05)
# ela vira
v=pw('n4',7);sobe(v-1.4,v,.12);susto(v,.62,0);poe(E,s(MW+'wood_squeak_01.ogg',.35,.8),v-.1,.20,0,.4);cora(v+.3,C_['f2'],96,118,.34);poe(E,s('horror-breathing/horrorbreathing.wav',1.4,3.),C_['e4']+.2,.06,.3,.5)
# a porta abre, a coisa sai
M[int(C_['f2']*SR):int(MONSTRO*SR)]*=.55;ranger(C_['f2']+.1,.30,1,0,.32);ranger(C_['f2']+1.0,.26,2,0,.28);baque(C_['f2'],.4,32);wet(C_['f3']+.12,.26,0,.55,.4);wet(C_['f3']+.5,.24,1,.5,.4);baque(C_['f3']+.05,.5,36);[poe(E,s(MW+f'wood_hit_0{1+i%5}.ogg',1.5),C_['f3']+.15+i*.09,.07,.4,.4) for i in range(8)]
drone(C_['f2'],vz('k0')+2.5,36.7,.06);sobe(MONSTRO,MONSTRO+1.7,.11);poe(E,s('16-monster-growls/monster.12.ogg',.5),MONSTRO+.2,.30,0,.6);poe(E,s(RO,.55),MONSTRO+.5,.26,0,.6);[wet(MONSTRO+.3+i*.42,.15,i,.5,.3*(-1)**i) for i in range(4)];baque(MONSTRO+1.7,.6,34);cora(MONSTRO,vz('k0'),112,130,.32);wet(C_['g2']+.05,.25,0,.5);poe(E,s('evil-creature/'+sorted(os.listdir(S+'evil-creature'))[0],.8,1.6),C_['g2']+.8,.16,0,.5)
g3=C_['g3'];susto(g3,1.0);poe(E,s('horror-scream1/scream_horror1.mp3',.95,.8),g3+.05,.05,0,.4);cora(g3,BATE,150,168,.32)
for i in range(9):
    a=g3+.9+i*(4*np.pi/11)*.5
    if a<BATE-.5: bate(a,.30+.05*(i%2),.7);ranger(a+.1,.10,i,.2,.55)
poe(E,s(RO,.8),C_['h1']+.1,.34,.2,.4);poe(E,s('16-monster-growls/monster.12.ogg',.7),C_['h3'],.30,.4,.4);wet(C_['h3']+.1,.2,0,.6);sobe(BATE-1.6,BATE,.16);poe(E,s(RO,.95),C_['h5'],.28,0,.5)
bate(BATE,1.25,.5);poe(E,s(A1+'explosion.ogg',.7),BATE,.40,0,.5);poe(E,s(A1+'key_open_01.ogg',.6),BATE+.35,.40,.2,.5);poe(E,s(A1+'metal_03.ogg',.6),BATE+.55,.26,.2,.6);poe(E,s('breathing-tired/breathing_tired.wav',1.,4.),BATE+.7,.10,0,.08);cora(BATE+.6,C_['i3'],120,82,.28)
# professora, os anos
q=q_(3.);poe(M,sum(np.sin(2*np.pi*fq*q)*np.exp(-q*1.3)/(i+1) for i,fq in enumerate((523,784,1046,1318))),C_['i3'],.05,0,.8);festa(C_['i3'],C_['i4'],.035);poe(E,s(A1+'bell_01.ogg',.9),C_['i3']+.05,.10,.3,.5);[tique(C_['i4']+i*.21,.13,.9) for i in range(15)];chia(C_['i4'],C_['j1'],.02)
q=q_(2.6);poe(M,sum(np.sin(2*np.pi*fq*q+i)*np.sin(np.pi*q/2.6)**2 for i,fq in enumerate((392,494,587,784))),C_['j1']+.3,.022,0,.9);poe(E,s('ghost-breath/'+os.listdir(S+'ghost-breath')[0],1.2,1.8),C_['j3'],.05,0,.5)
# ela vai embora
q=q_(3.2);poe(M,sum(np.sin(2*np.pi*fq*q+i)*np.sin(np.pi*q/3.2)**1.5 for i,fq in enumerate((262,392,523,659,1046))),C_['k1']-.3,.032,0,.9);[passo(C_['k1']+.2+i*.45,.05,i,1.4) for i in range(4)];cora(C_['k2'],C_['l1'],110,140,.32);k3=C_['k3']
[bate(k3+.157+i*.314*2,.42,.62) for i in range(3)];poe(E,s(RO,.7),k3+.1,.22,0,.5);baque(k3,.5,38)
# preso
[tique(C_['l1']+i*.21,.12,.8) for i in range(9)];cora(C_['l2'],SOLTA,60,46,.30);[ranger(a,.09,i,.2,.45) for i,a in enumerate((C_['l3']+.3,C_['l3']+1.1))];poe(E,s(MW+'wood_hit_01.ogg',.5),C_['l3']+.6,.16,.1,.5)
amb(C_['m2'],C_['n1'],200,700,.012,1.);poe(E,s('horror-breathing/horrorbreathing.wav',.55,2.),C_['m3']+.05,.15,.5,.6);baque(C_['m3']+.1,.55,34);sobe(C_['m3']-.9,C_['m3']+.12,.07)
# fim: silêncio, três batidas, ela
M[int((SOLTA+.05)*SR):int(PULA*SR)]*=.0;[bate(b,.95+.1*i,.62-.04*i) for i,b in enumerate(BAT2)];ranger(BAT2[2]+.2,.34,1,0,.32);susto(PULA+.04,1.3);poe(E,s('horror-scream1/scream_horror1.mp3',.6,1.),PULA+.05,.10,0,.4)
# ---- mistura
ir=G.normal(0,1,(int(2.4*SR),2))*np.exp(-q_(2.4)*2.6)[:,None];ir=f(f(ir,5200,'lowpass'),160,'highpass');ir/=np.sqrt((ir**2).sum(0));RV=np.stack([fftconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
fk=np.zeros(N);fk[int((vz('k0')-.1)*SR):int((vz('k0')+2.8)*SR)]=1;fk=np.convolve(fk,np.ones(k)/k,'same');M*=(1-.45*fk)[:,None];E*=(1-.45*fk)[:,None];du=(1-.50*fala)[:,None];de=(1-.30*fala)[:,None];sb=np.zeros(N);[sb.__setitem__(slice(int((vz(k_)-.1)*SR),int((vz(k_)+Fm.DUR[K_[k_]]+.1)*SR)),1) for k_ in('s0','l0','l1','s2')];sb=np.convolve(sb,np.ones(k)/k,'same');sw=(1-.34*sb)[:,None]
X=M*1.05*du*sw+E*.95*de*sw+V*1.35+RV*.42*de;X=f(X,28,'highpass')
if '-v' in sys.argv: [print(n,round(20*np.log10(np.sqrt((V[int(a*SR):int((a+2)*SR)]**2).mean())/np.sqrt(((X-V*1.35)[int(a*SR):int((a+2)*SR)]**2).mean())/1*1.35),1)) for n,a in VOZ.items()]
e=np.sqrt(np.convolve((X**2).mean(1),np.ones(4800)/4800,'same'));X*=np.minimum(1,(.26/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;c_=int((.1)*SR);X[int(103.55*SR):]*=np.linspace(1,0,N-int(103.55*SR))[:,None]**2
wavfile.write(B+'som.wav',SR,(np.clip(X,-1,1)*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
