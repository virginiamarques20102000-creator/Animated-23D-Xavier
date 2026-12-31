"""som.py — jantar do vampiro: jazz de encontro, queda, fogo, prata e sol"""
import numpy as np,subprocess,sys,json,os
os.environ['S2']='.5'
ARG=sys.argv[:];sys.argv=['x'];sys.path[:0]=['/caminho/do/projeto/nv/k80','/caminho/do/projeto/nv/k29'];sys.path[:0]=['/caminho/do/projeto/nv/k80'];import filme as Fm;sys.argv=ARG
from filme import VOZ,K_,FIM,CENAS,ww,v0,fv,fal
from math import sin as math_sin
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
B='/caminho/do/projeto/nv/k80/';S='/caminho/do/projeto/nv/k25/sfx/';SR=48000;D=round(Fm.FIM+.12,2);N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR

SUS1=FIM;MAPA=[0];C_={f.__name__:a for a,f in CENAS[::-1]};vz=lambda k:VOZ[K_[k]]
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
fala=np.zeros(N);VEL_=Fm.VELS
for n,a in VOZ.items():
    w=n[0];p=B+(f'v/{n}.mp3' if n[:3]!='n20' else 'x/alt_h_1.wav');x=f(le(p,1,f'atempo={VEL_[w]}'),90,'highpass');x=x+.24*f(x,[2500,7500]);al,rv=(.225,.03) if n[:3] in('v02','v03','v04') else dict(p=(.205,.07),x=(.195,.05),n=(.200,.035),v=(.200,.10),h=(.180,.13),c=(.205,.26),r=(.190,.12),b=(.235,.30))[w]
    if n[:3] in('r01','r02','r03','r04','r14'): z=f(x,[350,6500]);m=int(.011*SR);x[m:]+=.32*z[:-m];m=int(.023*SR);x[m:]+=.22*z[:-m];rv=.24
    if n[:3] in('p03','n20'): x=x+.35*f(x,[1800,6500]);al*=1.18
    if w=='b': q=np.arange(len(x))/SR;x=x+.45*f(x,170,'lowpass')*2+.25*x*np.sin(2*np.pi*31*q)
    x=x*al/rms(x);x=np.tanh(x*1.25)/1.25;poe(V,x,a,1.,0,rv);i=int(a*SR);fala[i:i+len(x)]=1
k=int(.2*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
# ---- música
def mus(p,ss,a,b,g,fi=1.2,fo=1.2,lp=None):
    x=le(S+f'mk_{p}.mp3',2,None,ss,b-a);r=np.sqrt((x**2).mean())+1e-6;x=x*(.10/r);x=np.tanh(x*1.2)/1.2;x=f(x,lp,'lowpass') if lp else x;n=len(x);e=np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n/SR-np.arange(n)/SR)/fo);i=int(a*SR);n=min(n,N-i);M[i:i+n]+=(x*e[:,None]*g)[:n]
C=C_

# ---- trilha: cemitério (gravada) -> batida de academia sombria (feita por código) -> suspense (gravada) -> cemitério
BPM=122.7;SX=60/BPM/4
def batida(a,b,g=.30):
    n=int((b-a)/SX);k0=q_(.28);kick=np.sin(2*np.pi*(48*k0+95*(1-np.exp(-k0*32))/32))*np.exp(-k0*11);hh=f(G.normal(0,1,int(.05*SR)),7000,'highpass')*np.exp(-q_(.05)*80);cl=f(G.normal(0,1,int(.16*SR)),[900,5200])*np.exp(-q_(.16)*24);BX=[45,45,45,48,43,43,41,40]
    for i in range(n):
        x=a+i*SX;u=min(1,i/16)*min(1,(n-i)/8);bar=i//16
        if i%4==0: poe(M,kick,x,g*.95*u)
        if i%4==2: poe(M,hh,x,g*.16*u,.3)
        if i%8==4: poe(M,cl,x,g*.30*u,-.1,.25)
        if i%4: q=q_(SX*.95);fq=440*2**((BX[bar%8]-12-69)/12)*(2 if i%8==7 else 1);z=sum(np.sin(2*np.pi*fq*h*q)/h for h in range(1,9))*np.exp(-q*9)*np.minimum(1,q/.004);poe(M,z,x,g*.42*u,0,.03)
        if bar%2 and i%16 in(0,3,6,10,13): q=q_(.35);nt=(69,72,76,74,67)[(0,3,6,10,13).index(i%16)];fq=440*2**((nt-69)/12);poe(M,(np.sin(2*np.pi*fq*q)+.3*np.sin(4*np.pi*fq*q))*np.exp(-q*9),x,g*.12*u,.35,.5)
        if i%64==0: q=q_(min(64*SX,b-x));z=sum(np.sin(2*np.pi*440*2**((m-69)/12)*(1+dd)*q) for m in(57,60,64) for dd in(-.003,.003))/6;poe(M,z*np.minimum(1,q/.8)*np.minimum(1,(len(q)/SR-q)/.5),x,g*.22,0,.3)
def drone(a,b,fq,g):
    q=q_(b-a);x=sum(np.sin(2*np.pi*fq*r*q+3*np.sin(q*.31*r))/r for r in(1,1.498,2.01,2.99));poe(M,x*np.minimum(1,q/2)*np.minimum(1,(b-a-q)/1.),a,g,0,.2)
def sobe(a,b,g,f0=300,f1=2600):
    """cordas subindo até o susto"""
    d=b-a;q=q_(d);u=q/d;x=sum(np.sin(2*np.pi*np.cumsum((f0*(f1/f0)**(u**1.6))*(1+.013*j)*(1+.012*np.sin(q*(23+j*3))))/SR) for j in range(-3,4))/5;w=f(G.normal(0,1,len(q)),[800,6000]);poe(M,(x*.6+w*.25)*u**2.6,a,g,0,.35)
def baque(a,g=1.,fq=44): q=q_(2.2);poe(E,np.sin(2*np.pi*(fq*q+22*(1-np.exp(-q*16))/16*3))*np.exp(-q*2.6)*.9,a,g,0,.15)
def zum(a,g=.2,d=.42,pan=0): q=np.linspace(0,1,int(d*SR));w=G.normal(0,1,len(q));poe(E,(f(w,[180,900])*(1-q)+f(w,[900,4200])*q)*np.sin(np.pi*q**1.5)**2*2.2,a-d*.6,g,pan,.1)
H1,H2='horror-hit-soundpack-1/bassy_9.mp3','horror-hit-soundpack-1/high_8.mp3';JS='jumpscare-sound/jumpscare.wav';RO='cc0-deep-monster-roar/monster_roar.wav';GRO=sorted(z for z in os.listdir(S+'16-monster-growls') if z[-3:] in('wav','ogg','mp3'));A1='100-cc0-sfx/';MW='100-cc0-metal-and-wood-sfx/'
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
def falha_(a,d=.28,g=.16,p=0):
    """sinal da câmera quebrando: chiado picado e zumbido"""
    q=q_(d);k=(np.sin(2*np.pi*37*q)+np.sin(2*np.pi*23*q+1)>.1);poe(E,(f(G.normal(0,1,len(q)),[900,9000])*.8+.35*np.sign(np.sin(2*np.pi*110*q)))*k*np.exp(-q*4/d*.6),a,g,p,.08)
def tv(a,b,g=.012,p=0): q=q_(b-a);poe(E,(np.sin(2*np.pi*100*q)+.5*np.sin(2*np.pi*200*q)+.10*np.sin(2*np.pi*7800*q)+.8*f(G.normal(0,1,len(q)),[300,3000]))*np.minimum(1,q/.1)*np.minimum(1,(b-a-q)/.1),a,g,p,.05)
def desliga(a,g=.3,p=0): q=q_(.5);poe(E,np.sin(2*np.pi*np.cumsum(2400*np.exp(-q*14)+60)/SR)*np.exp(-q*9),a,g,p,.2);poe(E,s(A1+'switch_02.ogg',.8),a,g*.9,p,.2)
def ding(a,g=.22): q=q_(1.6);poe(E,sum(w_*np.sin(2*np.pi*fq*q)*np.exp(-q*c) for fq,w_,c in((1046,1.,3.),(2093,.35,5.),(3140,.15,8.)))*np.minimum(1,q/.003),a,g,.1,.7)
def portaE(a,d,g=.12): amb(a,a+d,90,900,g,3.,.06,.10,.2);poe(E,s(A1+'metal_08.ogg',.7,.6),a+d-.04,g*1.3,0,.4)
def bafo(a,d,g,p=0,v=.6): poe(E,s('ghost-breath/ghostbreath.flac',v,d),a,g,p,.4)
def pano(a,d,g,p=-.7):
    """o cabelo roçando: pano pesado que balança"""
    q=q_(d);z=f(G.normal(0,1,len(q)),[500,3800]);poe(E,z/z.std()*.4*np.sin(np.pi*q/d)**2*(.6+.4*np.sin(q*7)),a,g,p,.15)
def ventilador(a,b,g=.03):
    q=q_(b-a);z=f(G.normal(0,1,len(q)),[120,900]);poe(E,z/z.std()*.5*(.5+.5*np.sin(2*np.pi*2.4*q)**2)*np.minimum(1,q/.2)*np.minimum(1,(b-a-q)/.1),a,g,.2,.1)
def miado(a,g=.6):
    """gato bufando: sopro áspero e grito curto"""
    q=q_(.75);z=f(G.normal(0,1,len(q)),[1800,9500]);poe(E,z/z.std()*.32*np.minimum(1,q/.015)*np.exp(-q*3.6)*(.7+.3*np.sin(2*np.pi*46*q)),a,g,0,.15)
    fq=np.interp(q,[0,.10,.30,.75],[620,1080,900,480])*(1+.02*np.sin(2*np.pi*31*q));h=2*np.pi*np.cumsum(fq)/SR;x=np.tanh((np.sin(h)+.6*np.sin(2*h)+.45*np.sin(3*h)+.25*np.sin(5*h))*1.6)*np.minimum(1,q/.03)*np.exp(-q*4.2);poe(E,f(x,[500,6500]),a+.02,g*.40,.1,.25)
def rasga(a,d,g):
    """ossos do pescoço girando"""
    for i in range(int(d*26)): poe(E,s(MW+'wood_squeak_01.ogg',2.2+.2*(i%4),.05),a+i/26+G.uniform(0,.015),g*(.5+.5*i/(d*26)),.3*(-1)**i,.25)
END=SUS1-.12
def trovao(a,g=1.,perto=1.):
    q=q_(3.2);z=f(G.normal(0,1,len(q)),[30,200+300*perto]);e=np.exp(-q*1.1)*(1+.8*np.sin(q*7.3)*np.sin(q*3.1))*(1-np.exp(-q*40));poe(E,z/z.std()*.36*e,a,g,.1,.35);baque(a+.03,.6*g,32)
def estatica(a,b,g=.05): q=q_(b-a);z=f(G.normal(0,1,len(q)),[700,5200]);z=z/z.std()*(.35+.65*(np.interp(q,np.arange(0,b-a+.2,.06),G.random(len(np.arange(0,b-a+.2,.06))))>.35))*.4+.10*np.sin(2*np.pi*(1200+500*np.sin(q*5))*q)*(np.sin(q*9)>.6);poe(E,z*np.minimum(1,q/.03)*np.minimum(1,(b-a-q)/.05),a,g,.1,.10)
def capac(a,b,g=.05):   # respirar dentro do capacete: ar que entra e sai, abafado
    x=a;i=0
    while x<b-.3:
        d=(1.05,1.30)[i%2]*G.uniform(.92,1.08);d=min(d,b-x);q=q_(d);u=q/d;z=f(G.normal(0,1,len(q)),([420,1700],[260,1050])[i%2]);poe(E,z/z.std()*.35*np.sin(np.pi*u**(.7,.55)[i%2])**1.4,x,g*(1.,1.25)[i%2],0,.06);x+=d+(.10,.42)[i%2];i+=1
END=SUS1-.12
def asab(a,g=.2,p=0):
    """uma batida de asa: ar empurrado e couro"""
    q=q_(.34);u=q/.34;z=f(G.normal(0,1,len(q)),[70,620]);poe(E,z/z.std()*.45*np.sin(np.pi*u**.6)**2,a,g,p,.12);z=f(G.normal(0,1,len(q)),[900,4200]);poe(E,z/z.std()*.18*np.sin(np.pi*u**.5)**4,a+.03,g,p,.1)
def motor_(a,b,g=.10,f0=300,f1=620,p=0):
    """broca de dentista: motor agudo com vibração"""
    q=q_(b-a);u=q/(b-a);fq=(f0+(f1-f0)*u**.6)*(1+.012*np.sin(2*np.pi*31*q))*(1-np.exp(-q*9)*.5);h=2*np.pi*np.cumsum(fq)/SR;x=np.tanh((np.sin(h)+.5*np.sin(2.01*h)+.4*np.sin(4.03*h)+.22*np.sin(7.1*h))*.9)+.35*f(G.normal(0,1,len(q)),[2200,7500]);poe(E,x*np.minimum(1,q/.05)*np.minimum(1,(b-a-q)/.04)*(.85+.15*np.sin(2*np.pi*17*q)),a,g,p,.12)
def frita(a,b,g=.10):
    q=q_(b-a);z=f(G.normal(0,1,len(q)),[2600,9500]);e=.35+.9*(np.interp(q,np.arange(0,b-a+.1,.02),G.random(len(np.arange(0,b-a+.1,.02))))**3);poe(E,z/z.std()*.36*e*np.minimum(1,q/.25)*np.minimum(1,(b-a-q)/.2),a,g,-.1,.1)
# ---- efeitos
def queda(a,b,g):   # vento da queda, cada vez mais forte
    q=q_(b-a);u=q/(b-a);w=G.normal(0,1,len(q));poe(E,(f(w,[120,700])*(1-u)+f(w,[500,3600])*u)*(.25+u**1.8)*1.6,a,g,0,.1)
def lamina(a,g=.25,v=1.,p=0):   # brilho de lâmina
    q=q_(1.5);x=sum(w*np.sin(2*np.pi*fq*v*q*(1+.01*q)+i)*np.exp(-q*c) for i,(fq,w,c) in enumerate(((2210,1.,3.),(3370,.7,3.6),(4890,.5,4.5),(6730,.3,6.))));poe(E,x*np.minimum(1,q/.05)*.5+.35*f(G.normal(0,1,len(q)),[3500,11000])*np.exp(-q*9),a,g,p,.5)

hz=lambda m:440*2**((m-69)/12)
def cacos_(a,g=.6):
    """vidro estourando: pancada, estilhaço agudo e chuva de caquinhos"""
    poe(E,s(A1+'slam_05.ogg',1.3),a,g*.6,0,.25);q=q_(1.5);n=G.normal(0,1,len(q))*(G.random(len(q))<.012*np.exp(-q*2.2))*8;poe(E,f(np.convolve(n,np.exp(-np.arange(500)/90)*np.sin(np.arange(500)*.62),'same'),[2500,13000]),a,g*.55,.2,.3);poe(E,f(G.normal(0,1,len(q)),[2500,12000])*np.exp(-q*13),a,g*.8,-.1,.25)
    for k in range(14): u=G.uniform(.03,1.1);z=q_(.25);poe(E,np.sin(2*np.pi*G.uniform(2800,7600)*z)*np.exp(-z*24),a+u,g*.10*(1.2-u),G.uniform(-.8,.8),.4)
def respinga(a,g=.8):
    """corpo caindo na água: tapa, coluna e chuvinha"""
    q=q_(2.4);z=G.normal(0,1,len(q));poe(E,f(z,[90,1400])*np.exp(-q*3.4)*np.minimum(1,q/.008)*1.6,a,g,0,.25);poe(E,f(z,[900,7000])*np.exp(-q*2.1)*np.minimum(1,q/.05),a+.02,g*.55,.1,.3);baque(a,g*.8,46)
    for k in range(16): gota(a+.5+G.uniform(0,1.8),G.uniform(-.7,.7),.035)
def bolha(a,b,g=.05):
    x=a
    while x<b: gota(x,G.uniform(-.5,.5),g*G.uniform(.4,1));x+=G.uniform(.09,.35)
# ---- jazz malandro: contrabaixo, estalo de dedo, vassourinha, vibrafone e piano abafado
JB=112.;BT=60/JB;AC=[(45,(60,64,67,71)),(45,(60,64,67,69)),(50,(60,65,69,72)),(52,(59,62,68,71))]
def baixo(a,m,d,g): q=q_(d);h=2*np.pi*hz(m)*q;poe(M,(np.sin(h)+.45*np.sin(2*h)*np.exp(-q*7)+.2*np.sin(3*h)*np.exp(-q*12))*np.exp(-q*3.2)*np.minimum(1,q/.006),a,g,0,.05)
def estala(a,g): q=q_(.10);poe(M,f(G.normal(0,1,len(q)),[1500,4800])*np.exp(-q*75)*1.4,a,g,.25,.45)
def vibra(a,m,g,p=0.): q=q_(1.5);h=2*np.pi*hz(m)*q;poe(M,(np.sin(h)+.22*np.sin(4*h)*np.exp(-q*8))*np.exp(-q*2.7)*(1+.18*np.sin(q*34))*np.minimum(1,q/.004),a,g,p,.5)
def tecla(a,ns,g,d=.35):
    q=q_(d+.4)
    for i,m in enumerate(ns): h=2*np.pi*hz(m)*q;poe(M,(np.sin(h)+.5*np.sin(2*h)*np.exp(-q*5)+.2*np.sin(3*h)*np.exp(-q*9))*np.exp(-q*5)*np.minimum(1,q/.005),a+i*.006,g,-.3+.12*i,.22)
MEL=[(0,72),(1.67,71),(2,69),(3.67,67),(5,64),(6.67,67),(8,69),(9.67,72),(10,74),(11.67,72),(13,71),(14.67,68)]
def jazz(a,b,g=.2,mel=1.,bat=1.,tom=0,ab=0):
    n=int((b-a)/BT);an=AC
    for i in range(n+1):
        x=a+i*BT
        if x>b-.12: break
        ba=(i//4)%4;r,ac=an[ba];u=min(1,(i+1)/3);w_=(0,7,10,12)[i%4] if ba!=3 else (0,4,7,11)[i%4];baixo(x,r+w_-12+tom+(12 if r<43 else 0),BT*1.1,g*1.15*u)
        if i%4==3: baixo(x+BT*.67,r+tom-1,.25,g*.6*u)
        if bat>0:
            if i%2: estala(x,g*.55*bat)
            q=q_(.16);h=f(G.normal(0,1,len(q)),[3500,11000])*np.exp(-q*26);poe(M,h,x,g*.16*bat,-.3);i%2 and poe(M,h,x+BT*.67,g*.13*bat,-.3)
        if i%4==1: tecla(x+BT*.67,[m+tom for m in ac],g*.20*u)
        if i%8==6: tecla(x,[m+tom for m in ac],g*.16*u,.2)
    if mel>0:
        for bl in range(int(n/16)+1):
            for bt_,m in MEL:
                x=a+(bl*16+bt_)*BT
                if x<b-.5 and bl%2==0 or (x<b-.5 and bt_>7): vibra(x,m+tom,g*.42*mel,.35)
def coral(a,b,ns,g):
    """pano de vozes para o canto"""
    q=q_(b-a);x=sum(np.sin(2*np.pi*hz(m)*(1+dd)*q+3*np.sin(q*4.7+i)*.02)/(1+.25*i) for i,m in enumerate(ns) for dd in(-.004,0,.004))/len(ns);poe(M,x*np.minimum(1,q/.12)*np.minimum(1,(b-a-q)/.5),a,g,0,.5)
def tambor(a,g=.4,fq=62): q=q_(.7);poe(M,np.sin(2*np.pi*(fq*q+3.2*(1-np.exp(-q*22))))*np.exp(-q*6.5)+.25*f(G.normal(0,1,len(q)),[200,1800])*np.exp(-q*22),a,g,0,.3)
def perseg(a,b,g=.30):
    """perseguição: tambores em dobro, cordas picadas"""
    d=.176;n=int((b-a)/d)
    for i in range(n):
        x=a+i*d
        if i%4 in(0,3) or i%8==6: tambor(x,g*(1. if i%4==0 else .6),56+6*(i%3))
        q=q_(d*.9);m=(57,57,60,57,58,57,64,63)[i%8]+(0 if i//16%2==0 else -2);h=2*np.pi*hz(m)*q;poe(M,sum(np.sin(k*h)/k for k in range(1,8))*np.exp(-q*13)*np.minimum(1,q/.004),x,g*.30,.25*(-1)**i,.12)
def corta_(a):
    """disco parando"""
    q=q_(.55);u=q/.55;h=2*np.pi*np.cumsum(420*(1-u)**1.6+30)/SR;poe(E,np.tanh(2*np.sin(h)+np.sin(2.01*h))*(1-u)*.5+f(G.normal(0,1,len(q)),[600,5000])*(1-u)**2*.3,a,.22,0,.1)
def rebobina(a,b,g=.2): q=q_(b-a);u=q/(b-a);h=2*np.pi*np.cumsum(300+2600*u**2)/SR;poe(E,(np.sin(h)*.4+f(G.normal(0,1,len(q)),[900,7000])*.6)*(.55+.45*np.sin(2*np.pi*np.cumsum(9+22*u)/SR))*u**.7,a,g,0,.12)

# ---- a batida da brisa: contrabaixo redondo, guitarra no contratempo, chocalho e caixinha de música
BB=60/92.;ACD=[(36,(60,64,67)),(33,(60,64,69)),(41,(60,65,69)),(43,(59,62,67))]
MB=[(0,76),(1,79),(1.5,76),(2.5,74),(3,72),(5,76),(5.5,79),(6.5,81),(7.5,79),(8,77),(9,81),(9.5,77),(10.5,76),(11,72),(13,74),(13.5,76),(14.5,79),(15.5,74)]
def caixinha(a,m,g,p=0.): q=q_(1.3);h=2*np.pi*hz(m+12)*q;poe(M,(np.sin(h)*np.exp(-q*4.5)+.35*np.sin(2.76*h)*np.exp(-q*11)+.15*np.sin(5.4*h)*np.exp(-q*22))*np.minimum(1,q/.002),a,g,p,.45)
def brisa(a,b,g=.2,mel=1.,bat=1.,t0=None,lento=1.):
    bt=BB*lento;n=int((b-a)/bt)
    for i in range(n+1):
        x=a+i*bt
        if x>b-.10: break
        r,ac=ACD[(i//4)%4];u=min(1,(i+2)/3)
        for o_,m,d in(((0,0,.9),(.75,7,.3)),((.5,0,.4),),((0,0,.6),(.75,4,.3)),((.5,7,.45),))[i%4]:
            if x+o_*bt<b-.08: baixo(x+o_*bt,r+m,d*bt+.15,g*1.35*u)
        if x+.5*bt<b-.08:
            q=q_(.16)
            for k,m in enumerate(ac): h=2*np.pi*hz(m)*q;poe(M,sum(np.sin(j*h)/j for j in range(1,6))*np.exp(-q*24)*np.minimum(1,q/.003),x+.5*bt+k*.004,g*.26*u,.35,.18)
        if bat>0:
            if i%4==2: tambor(x,g*1.3*bat,58);estala(x,g*.8*bat)
            for k in(0,.5): q=q_(.06);poe(M,f(G.normal(0,1,len(q)),[4500,12000])*np.exp(-q*60),x+k*bt,g*(.20 if k else .11)*bat,-.35)
    if mel>0:
        for bl in range(int(n/16)+1):
            for o_,m in MB:
                x=a+(bl*16+o_)*bt
                if x<b-.25: caixinha(x,m,g*.30*mel,.3*(-1)**int(o_))
def viagem(a,b,g=.07):
    """tapete que gira: acordes largos com varredura e brilho"""
    q=q_(b-a)
    for p in(-.7,.7): z=sum(np.sin(2*np.pi*hz(m)*q*(1+.0025*p)+i)*(.6+.4*np.sin(q*(.9+i*.23)+p*2+i)) for i,m in enumerate((48,55,60,64,67,74)))/4;poe(M,z*np.minimum(1,q/.5)*np.minimum(1,(b-a-q)/.35),a,g,p,.45)
    x=a
    while x<b-.3: caixinha(x,int(G.choice([72,76,79,84,88])),g*.28,G.uniform(-.8,.8));x+=G.uniform(.18,.45)
def quac(a,g=.35,v=1.):
    for k in(0,.17): q=q_(.14);h=2*np.pi*np.cumsum(v*(520-900*q))/SR;poe(E,np.tanh(3*np.sin(h)*(1+.6*np.sin(2.02*h)))*np.sin(np.pi*q/.14)**.6*.5,a+k,g,.1,.2)
def boing(a,g=.25,v=1.): q=q_(.7);poe(E,np.sin(2*np.pi*np.cumsum(v*150*(1+.55*np.sin(2*np.pi*13*q)*np.exp(-q*4)))/SR)*np.exp(-q*5),a,g,0,.2)
def fanfa(a,g=.16,m=0):
    for k,(o_,ns) in enumerate(((0,(60,64,67)),(.12,(60,64,67)),(.24,(64,67,72)))):
        q=q_(.16 if k<2 else .42)
        for n_ in ns: h=2*np.pi*hz(n_+m)*q;poe(M,sum(np.sin(j*h)/j for j in range(1,8))*np.minimum(1,q/.012)*np.exp(-q*4),a+o_,g*.5,.1,.3)
def sopro(a,d,g=.12): q=q_(d);z=f(G.normal(0,1,len(q)),[500,3800]);poe(E,z/z.std()*.35*np.sin(np.pi*(q/d)**.6)**1.5,a,g,0,.12)
def zuns(g,*xs): [zum(x,g,.38,.25*(-1)**i) for i,x in enumerate(xs)]
# ---- ventilador: ronco das pás e a grade batendo
def pas(a,b,g=.05,sob=0.,p=.35):
    q=q_(b-a);u=q/(b-a);fr=np.cumsum(21*(1+sob*u*u))/SR;am_=.55+.45*np.sin(2*np.pi*fr);z=f(G.normal(0,1,len(q)),[110,1500]);z=z/z.std()*.35*am_+.30*np.sin(2*np.pi*fr*4)*am_;poe(E,z*np.minimum(1,q/.08)*np.minimum(1,(b-a-q)/.10),a,g,p,.1);k=a+.2
    while k<b-.1: tique(k,.022,1.7);k+=.62*(1-.6*sob*(k-a)/(b-a)/max(1,sob))
def labar(a,d,g=.4):
    """rajada de fogo"""
    q=q_(d);z=f(G.normal(0,1,len(q)),[70,1100])*(1+.5*np.sin(q*70+3*np.sin(q*19)));poe(E,z/z.std()*.4*np.minimum(1,q/.05)*np.exp(-q*2.2/d),a,g,.2,.25);fogo(a,a+d,.20,.2);zum(a,g*.5,.4)

def corre(a,b,g=.13):
    x=a;k=0
    while x<b: poe(E,s(MW+f'wood_hit_0{(k%3)+2}.ogg',.75+.1*(k%2)),x,g,.35*(-1)**k,.10);x+=np.pi/8.;k+=1
def suga(a,b,g=.10,sob=0.):
    """vento sendo engolido"""
    q=q_(b-a);u=q/(b-a)
    for p in(-.8,.8): z=f(G.normal(0,1,len(q)),[160,1300]);h=f(G.normal(0,1,len(q)),[1300,5200]);poe(E,(z/z.std()*.45+h/h.std()*.12)*(.65+.35*np.sin(q*3.1+p*2))*(1+sob*u)*np.minimum(1,q/.3)*np.minimum(1,(b-a-q)/.15),a,g,p,.06)
def urro(a,g=.6,d=2.6):
    """rugido da coxinha: garganta grave com crocância"""
    poe(E,s(RO,.62,d),a,g*.75,-.1,.3);poe(E,s(RO,.9,d*.7),a+.04,g*.4,.2,.25);q=q_(d);z=f(G.normal(0,1,len(q)),[45,240])*(1+.8*np.sin(2*np.pi*27*q));poe(E,z/z.std()*.35*np.minimum(1,q/.08)*np.exp(-q*1.1),a,g*.7,0,.1);baque(a,g*.6,36)
def crocante(a,g=.5,n=22,d=.55):
    """mordida em casquinha"""
    for k in range(n): u=G.random()**1.6*d;poe(E,s(MW+f'wood_hit_0{(k%5)+1}.ogg',1.6+1.4*G.random(),.09),a+u,g*.22*(1-u/d*.7),G.uniform(-.6,.6),.08)
    q=q_(d);z=f(G.normal(0,1,len(q))*(G.random(len(q))<.05)*4,[900,8000]);poe(E,z*np.exp(-q*6),a,g*.5,0,.08)
def barriga(a,g=.35):
    q=q_(1.25);fq=np.interp(q,[0,.25,.5,.8,1.25],[70,125,84,140,62]);h=2*np.pi*np.cumsum(fq)/SR;poe(E,np.tanh((np.sin(h)+.6*np.sin(2.1*h))*2)*(.55+.45*np.sin(2*np.pi*17*q))*np.sin(np.pi*q/1.25)**.7*.5,a,g,-.1,.06);[gota(a+.2+.21*k,-.1,.07) for k in range(4)]
def espelho(a,b,g=.05):
    q=q_(b-a)
    for p,m in((-.6,79),(.6,86)): poe(E,sum(np.sin(2*np.pi*hz(m+o)*q*(1+.002*p)+o)*(.5+.5*np.sin(q*(1.3+o*.1)+p*3)) for o in(0,5,12))/3*np.minimum(1,q/.5)*np.minimum(1,(b-a-q)/.4),a,g,p,.6)
def trag(a,g=.12): q=q_(.85);z=f(G.normal(0,1,len(q)),[900,5200]);poe(E,z/z.std()*.3*np.sin(np.pi*q/.85)**1.4,a,g,0,.05);frita(a,a+.8,g*.5)
def pedacos(a,g=.2,n=26,d=2.):
    for k in range(n): poe(E,s(MW+f'wood_hit_0{(k%5)+1}.ogg',.9+.5*G.random(),.2),a+.25+G.random()**.8*d,g*G.uniform(.3,1),G.uniform(-.9,.9),.3)
# ---- roda de samba feita por código: surdo, pandeiro, tamborim, cavaquinho e baixo
SB_=60/104.
def cavaco(a,ns,g,p=.3):
    q=q_(.24)
    for k,m in enumerate(ns): h=2*np.pi*hz(m)*q;poe(M,sum(np.sin(j*h+j)*np.exp(-q*(9+4*j))/j**.8 for j in range(1,9))*np.minimum(1,q/.0015),a+k*.007,g,p,.10)
def samba(a,b,g=.2,cav=1.,tam=1.,sur=1.,pan_=1.,bt=SB_,bai=1.):
    """dois por quatro, em semicolcheias"""
    d=bt/4;n=int((b-a)/d);TB=(1,0,1,0,1,1,0,1,0,1,0,1,1,0,1,0);CV=(1,0,0,1,0,0,1,0,1,0,0,1,0,1,0,0);AC2=((57,60,64,69),(57,62,65,69),(56,59,64,68),(57,60,64,72));RB=(45,38,40,45)
    for i in range(n+1):
        x=a+i*d+(.012 if i%2 else 0);u=min(1,(i+3)/6)
        if x>b-.07: break
        ba=(i//16)%4
        if sur and i%8==0: tambor(x,g*1.15*sur*u*(.6 if i%16==0 else 1.),(66 if i%16==0 else 52))
        if sur and i%16==14: tambor(x,g*.45*sur*u,66)
        if pan_: q=q_(.07);poe(M,f(G.normal(0,1,len(q)),[5200,12500])*np.exp(-q*(34 if i%4==2 else 62)),x,g*(.24,.10,.20,.15)[i%4]*pan_*u,-.45)
        if tam and TB[i%16]: q=q_(.09);poe(M,(np.sin(2*np.pi*760*q)*.6+np.sin(2*np.pi*1130*q)*.4+.5*f(G.normal(0,1,len(q)),[1500,6000]))*np.exp(-q*62),x,g*.36*tam*u,.5,.08)
        if cav and CV[i%16]: cavaco(x,AC2[ba],g*.17*cav*u)
        if bai and i%8 in(0,6): baixo(x,RB[ba]+(7 if i%16 in(6,8) else 0)-(12 if RB[ba]>43 else 0),bt*.8,g*1.2*bai*u)
def tss(a,g=.4,d=1.7): q=q_(d);z=f(G.normal(0,1,len(q)),[2600,12500]);poe(E,z/z.std()*.36*np.minimum(1,q/.006)*(np.exp(-q*5)+.30*np.exp(-q*1.8)),a,g,0,.22);z=f(G.normal(0,1,len(q)),[600,2400]);poe(E,z/z.std()*.2*np.exp(-q*8),a,g*.6,0,.2)
def mar_(a,b,g=.03): amb(a,b,250,2400,g,.35,.4,.4,.75)
def aves(a,b,g=.02):
    x=a+.3
    while x<b-.4:
        for k in range(int(G.integers(2,5))): q=q_(.09);fr=G.uniform(2700,3800);poe(E,np.sin(2*np.pi*np.cumsum(fr+900*np.sin(np.pi*q/.09))/SR)*np.sin(np.pi*q/.09),x+k*.13,g,G.uniform(-.8,.8),.4)
        x+=G.uniform(.9,1.9)
def arrulho(a,g=.12,v=1.):
    for k,(d,f0) in enumerate(((.16,330),(.42,300),(.20,350))): q=q_(d);h=2*np.pi*np.cumsum(v*(f0+45*np.sin(np.pi*q/d))*(1+.03*np.sin(2*np.pi*24*q)))/SR;poe(E,(np.sin(h)+.25*np.sin(2*h))*np.sin(np.pi*q/d)**.7*(.7+.3*np.sin(2*np.pi*24*q)),a+(0,.2,.66)[k],g,.1,.15)
def espirro(a,g=.4):
    q=q_(.38);z=f(G.normal(0,1,len(q)),[700,3500]);poe(E,z/z.std()*.25*(q/.38)**1.5*(1-(q/.38)**12),a-.42,g*.45,0,.08);q=q_(.42);z=f(G.normal(0,1,len(q)),[900,9000]);h=2*np.pi*np.cumsum(np.interp(q,[0,.08,.42],[620,430,240]))/SR;poe(E,z/z.std()*.40*np.exp(-q*9)+np.tanh(2*np.sin(h)+np.sin(2*h))*.35*np.exp(-q*10),a,g,0,.18);baque(a,g*.35,60)
def pio(a,g,f0,f1,d,p=0): q=q_(d);poe(E,np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*(q/d)**.8)/SR)*np.sin(np.pi*q/d)**.5,a,g,p,.2)
SG=lambda k:(v0(k),fv(k))
def desce(a,b,g=.2,f0=1900,f1=160): q=q_(b-a);u=q/(b-a);poe(E,np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**u)/SR)*np.minimum(1,q/.03)*np.minimum(1,(b-a-q)/.03),a,g,0,.25)
def jatoS(a,b,g=.3,sob=0.):
    """motor do foguete"""
    q=q_(b-a);u=q/(b-a);z=f(G.normal(0,1,len(q)),[45,420]);h=f(G.normal(0,1,len(q)),[700,5200]);poe(E,(z/z.std()*.5+h/h.std()*.17*(1+.5*np.sin(q*170)))*(1+sob*u)*np.minimum(1,q/.12)*np.minimum(1,(b-a-q)/.20),a,g,0,.14)
def asas(a,b,g=.12):
    x=a
    while x<b: pano(x,.09,g,.1);x+=.075
def aviaoS(a,b,g=.12):
    q=q_(b-a);u=q/(b-a);fr=230+120*np.sin(q*5.2)+60*np.sin(q*9);z=f(G.normal(0,1,len(q)),[200,1500]);poe(E,(np.tanh(2*np.sin(2*np.pi*np.cumsum(fr)/SR))*.25+z/z.std()*.28)*np.sin(np.pi*u)**.6,a,g,.3,.3)
def splash(a,g=.5): q=q_(1.0);z=f(G.normal(0,1,len(q)),[350,6500]);poe(E,z/z.std()*.4*np.minimum(1,q/.012)*np.exp(-q*4.6),a,g,0,.2);baque(a,g*.6,58);[gota(a+.12+.07*k,G.uniform(-.6,.6),.06) for k in range(9)]
def canta_(k,g=.23): a,b=SG(k);corta_(a-.12);samba(a-.02,b+.12,g,tam=1.1);ding(a,.05)
F_=Fm;vv=v0
def onibusS(a,b,g=.16,f0=52,f1=52,p0=0,p1=0,sobe_=0.):
    """motor a diesel: ronco com batida, mais ar"""
    q=q_(b-a);u=q/(b-a);fr=f0+(f1-f0)*u;ph=2*np.pi*np.cumsum(fr)/SR;x=np.tanh(1.6*(np.sin(ph)+.6*np.sin(2*ph+.4)+.35*np.sin(3*ph)+.22*np.sin(4.02*ph)))*.42;z=f(G.normal(0,1,len(q)),[120,1500]);x=(x+z/z.std()*.13*(1+.6*np.sin(ph)))*(1+sobe_*u)*np.minimum(1,q/.25)*np.minimum(1,(b-a-q)/.35);poe(E,x,a,g,(p0+p1)/2,.12)
def freioS(a,g=.10): q=q_(.55);u=q/.55;poe(E,(np.sin(2*np.pi*np.cumsum(2350-500*u)/SR)+.4*np.sin(2*np.pi*np.cumsum(3540-800*u)/SR))*np.sin(np.pi*u)**.7,a,g*.5,.1,.25);tss(a+.50,g*2.2,.7)
def buzina(a,d=.35,g=.10): q=q_(d);x=sum(np.sign(np.sin(2*np.pi*fq*q))*.3+.7*np.sin(2*np.pi*fq*q) for fq in(370,466));poe(E,f(x,3200,'lowpass')*np.minimum(1,q/.01)*np.minimum(1,(d-q)/.04)*.4,a,g,.2,.3)
def toque(a,g=.06):
    for k in range(6): q=q_(.09);poe(E,np.sin(2*np.pi*(1318,1568)[k%2]*q)*np.exp(-q*10),a+k*.085,g,.3,.3)
def parede(a,g=.3,v=1.):
    """a parede invisível: pancada seca em vidro grosso que fica zunindo"""
    baque(a,g*1.3,58*v);tambor(a,g*.9,70);q=q_(1.5);poe(E,sum(w*np.sin(2*np.pi*fq*v*q+3*np.sin(q*9))*np.exp(-q*c) for fq,w,c in((392,1.,3.),(587,.7,3.4),(932,.5,4.2),(1480,.3,6.)))*np.minimum(1,q/.004),a,g*.42,0,.5);poe(E,f(G.normal(0,1,len(q)),[1500,7000])*np.exp(-q*30),a,g*.7,0,.2)
def pop(a,g=.3,p=0): q=q_(.16);poe(E,f(G.normal(0,1,len(q)),[500,9000])*np.exp(-q*55)*1.5+np.sin(2*np.pi*(240-500*q)*q)*np.exp(-q*38),a,g,p,.35)
def lixoS(a,g=.4):
    baque(a,g,50)
    for k in range(5): pano(a+.02+k*.07,.20,g*.55*(1-k*.15),.3*(-1)**k)
    cano(a+.12,g*.30,.9,.3);pedacos(a+.1,g*.22,9,.8)
def portaoS(a,g=.4): cano(a,g*.7,.55);poe(E,s(A1+'metal_05.ogg',.7,.8),a,g*.6,.1,.4);poe(E,s(A1+'slam_05.ogg',1.1),a,g*.6,0,.3);baque(a,g*.5,54)
F=F_;grilo(0,FIM,.006);amb(0,FIM,120,700,.010,.3,.3,.3,.4)
# ---- A
samba(.02,F.TB-.02,.15,tam=1.);corre(.05,F.TB-.05,.16);corta_(F.TB-.02);parede(F.TB,.52);x=F.A2;zum(x,.24,.5);queda(x,F.TL,.13);desce(x+.1,F.TL,.05,1500,240);x=F.TL;lixoS(x,.52);arrulho(x+.75,.07);[ding(x+.45+k*.22,.028) for k in range(4)]
festa(F.A3,F.B0,.020);samba(F.A3+.1,F.S0-.02,.13,tam=.6,cav=.8);[parede(q,g) for q,g in((F.R1,.12),(F.R1+.55,.09),(F.R2,.12),(F.R2+.30,.10))]
x=F.S0;zum(x+.1,.18,.9);samba(x,F.S1+.02,.22);festa(x+.3,F.S1+.2,.05);x=F.S1;zum(x,.12,.3);frita(x-.05,F.B0+.05,.24);fogo(x-.05,F.B0,.14);ding(x+.12,.13);samba(x+.02,F.B0-.05,.14,tam=.3)
# ---- B
x=F.B0;corta_(x);zum(x,.12,.3);drone(x,F.B2,55,.022);cora(x+.3,F.B2-.1,85,110,.16);festa(x,F.C0,.016);[tique(x+.35+k*.42,.05,.7) for k in range(6)];parede(F.B1-.55,.10,1.5);parede(F.B1+.05,.12,1.5);x=F.B2;samba(x,F.B3-.03,.21,tam=1.1);parede(ww('v02','pontinha'),.09,1.2)
x=F.B3;zum(x+.2,.12,.4);[pano(x+.12+k*.12,.10,.06) for k in range(3)];tique(x+.60,.14,.5);poe(E,s(MW+'wood_hit_03.ogg',1.3),x+.60,.16,.1,.2);ding(ww('n05','entra',.05),.09);x=F.B4;corre(x,F.BN-.05,.15);sobe(x,F.BN,.05,240,1200);parede(F.BN,.50);boing(F.BN+.1,.10,.9);baque(F.BN+.55,.32,56);poe(E,s(MW+'wood_hit_03.ogg',.7),F.BN+.55,.20,0,.2)
# ---- C
x=F.C0;zum(x,.12,.4);samba(x+.05,F.C3_,.17,tam=.8,cav=1.1);[passo(x+.1+k*.36,.10,k) for k in range(4)];festa(x,F.C4,.016);[tique(x+.2+k*.36,.035,1.6) for k in range(4)];x=F.CP;pano(x,.22,.12);tique(x+.05,.09,.8);ding(x+.1,.07);samba(F.C3_,F.C4,.14,tam=.5);x=F.CF;corta_(F.C4+.05);ranger(x-.30,.13,1,.2,1.1);portaoS(x+.15,.62);drone(x+.25,F.D0,49,.02);barriga(F.C5+.55,.13)
# ---- D
x=F.D0;zum(x,.18,.6);viagem(x,F.D3,.055);samba(x+.15,F.DB-.05,.18,tam=.7,cav=1.1);vento(x,F.D6,.045);[pio(x+.1+k*.5,.018,700,1300,.18,.4*(-1)**k) for k in range(6)];zum(F.D1_,.16,.5);festa(F.D3,F.D6,.05);x=F.DB;corta_(x-.03);parede(x,.50,.85);drone(x+.3,F.D6,46,.026);cora(x+.4,F.D6,110,160,.2);[pop(e,.24,.4*(-1)**i) for i,e in enumerate(F.ESTO)]
x=F.D6;jatoS(x,F.E0-.08,.16,.3);desce(x+.05,F.E0-.05,.07,1500,300);perseg(x,F.E0-.05,.13);zum(F.E0-.35,.2,.4);x=F.E0;lixoS(x,.55);[ding(x+.35+k*.2,.025) for k in range(4)]
# ---- E
y=F.EG;ding(y,.20);tique(y,.12,.6);sobe(y-.5,y,.03,500,1800);brisa(y+.1,F.E4,.17,mel=.6);festa(F.E0,F.E4,.016);x=F.E2;zum(x,.10,.3);trag(F.E3,.17);x=F.E4;sopro(x-.18,1.5,.26);zum(x+.35,.20,1.1);tss(x,.14,1.2);viagem(x,F.F1,.075);brisa(x,F.F1-.02,.21)
# ---- F
festa(F.F0,F.H0,.045);zum(F.F0,.12,.4);x=F.F1;zum(x,.12,.35);brisa(x,F.F2,.20,lento=1.12);boing(ww('n14','abraça'),.10,.7);pano(ww('n14','abraça'),.3,.10);tique(x+.75,.08,.5);x=F.F2;corta_(x);sobe(x,x+.7,.06,260,1800);jatoS(x+.2,F.F3+.05,.17,.4);viagem(x,F.F4,.08);[ding(x+.4+k*.12,.04) for k in range(5)]
x=F.F3;zum(x,.12,.3);y=F.DE;q=q_(1.5);poe(M,np.tanh(1.5*sum(np.sin(2*np.pi*np.cumsum(hz(m)*(1-.72*np.minimum(1,(q/1.3))**1.3)*(1+.03*np.sin(q*14)))/SR) for m in(57,60,64,69)))*np.minimum(1,q/.05)*np.exp(-q*1.1),y-.05,.13,0,.25);wet(y+.35,.22,0,.6);bolha(y+.2,F.F4,.05);x=F.F4;zum(x,.14,.4);brisa(x,F.F5-.25,.20);festa(x,F.F5,.05);tambor(F.F5-.28,.3,60);tambor(F.F5-.14,.36,54)
x=F.F5;zum(x,.14,.3);espelho(x,F.H0,.04);samba(x+.05,F.H0,.25,tam=1.2,sur=1.15);x=F.FD;parede(x,.20,1.5);ding(x+.05,.18);tss(x,.18,1.4);festa(x,F.H0+.1,.09);[estouro(x+.35,.12,.4,.8)]
# ---- H
x=F.H0;zum(x,.10,.3);samba(x,F.H1-.03,.19,tam=.8,cav=1.1);fogo(x,F.X0,.08,.3);frita(x,F.H1,.07);festa(x,F.H1,.03);ding(F.HP+.05,.13);crocante(F.HM,.42);crocante(F.HM+.45,.16,12,.4);crocante(F.HM+.85,.13,12,.4)
x=F.H1;corta_(x+.02);drone(x,F.H2,49,.032);[tique(x+.15+k*.40,.08,.7) for k in range(5)];barriga(x+.6,.18);x=F.H2;tambor(x+.02,.22,50);cora(x,F.H3,130,170,.15);x=F.H3;frita(x,F.X0,.24);sobe(x-.1,F.X0,.13,260,2800)
# ---- X
x=F.X0;baque(x,1.0,38);poe(E,s(A1+'explosion.ogg',.85),x,.50,0,.35);labar(x,1.3,.36);sopro(x+.1,1.,.14);queda(x+.12,F.X2,.15);desce(x+.45,F.X2-.03,.08,1900,200);perseg(x+.25,F.X2-.05,.13);pedacos(x+.2,.10,16,1.6);x=F.X2;lixoS(x,.62);festa(x,F.X3,.05);festa(fv('p03'),FIM-.1,.05)
x=F.X3;zum(x,.12,.3);samba(fv('p03')-.05,FIM-.34,.22,tam=.8);x=F.X4;zum(x,.10,.3);poe(E,s(MW+'wood_hit_03.ogg',1.4),x+.52,.22,0,.2);boing(x+.54,.07,1.4);arrulho(x+.62,.07,1.1);tambor(FIM-.36,.42,55);ding(FIM-.34,.12)
# ---- mistura
ir=G.normal(0,1,(int(2.4*SR),2))*np.exp(-q_(2.4)*2.6)[:,None];ir=f(f(ir,5200,'lowpass'),160,'highpass');ir/=np.sqrt((ir**2).sum(0));RV=np.stack([fftconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
du=(1-.64*fala)[:,None];de=(1-.46*fala)[:,None];sb=np.zeros(N);sw=(1-.34*sb)[:,None]
X=M*1.05*du*sw+E*.95*de*sw+V*1.35+RV*.42*de;X=f(X,28,'highpass')
if '-v' in sys.argv: [print(n,round(20*np.log10(np.sqrt((V[int(a*SR):int((a+2)*SR)]**2).mean())/np.sqrt(((X-V*1.35)[int(a*SR):int((a+2)*SR)]**2).mean())/1*1.35),1)) for n,a in VOZ.items()]
e=np.sqrt(np.convolve((X**2).mean(1),np.ones(4800)/4800,'same'));X*=np.minimum(1,(.26/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;gn=np.ones(N)*.86;kk=np.ones(240)/240;X=np.clip(X*np.convolve(gn,kk,'same')[:,None],-.97,.97);c_=int((FIM-.10)*SR);X[c_:]*=np.linspace(1,0,N-c_)[:,None]**2
wavfile.write(B+'som.wav',SR,(np.clip(X,-1,1)*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
