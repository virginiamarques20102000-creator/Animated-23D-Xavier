"""som.py — POV: primeira noite como vampiro: trilha, banheiro com eco, efeitos e vozes"""
import numpy as np,subprocess,sys,json,os
os.environ['S2']='.5'
ARG=sys.argv[:];sys.argv=['x'];sys.path[:0]=['/caminho/do/projeto/k35','/caminho/do/projeto/k29'];import filme as Fm;sys.argv=ARG
from filme import VOZ,K_,FIM,CENAS,ww,SUS,FALA,v0,fv,BAT,fal
from math import sin as math_sin
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
B='/caminho/do/projeto/k35/';S='/caminho/do/projeto/k25/sfx/';SR=48000;D=round(Fm.FIM+.12,2);N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR

SUS1=SUS;END=SUS-.12;MAPA=[0];C_={f.__name__:a for a,f in CENAS[::-1]};vz=lambda k:VOZ[K_[k]]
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
    if w=='n': x=f(le(p,1,'atempo=1.08'),70,'highpass');x=x+.42*f(x,[70,190])+.20*f(x,[2500,6500]);al,rv=.175,.05
    elif w=='v':
        x=f(le(p,1,'atempo=1.04'),75,'highpass');x=x+.30*f(x,[70,190])+.25*f(x,[2500,7500]);al,rv=.175,.12
        if n[:2] in('v1','v6','v3','v5'): al,rv=.20,.16
        if n[:2]=='v4': x=f(x,2600,'lowpass')+.25*f(le(p,1,'atempo=1.04'),[2600,7000]);al,rv=.19,.02
    elif w=='z':
        x=f(le(p,1,'atempo=1.04'),110,'highpass');x=x+.25*f(x,[2500,7500]);al,rv=.175,.30
        if n[:2]=='z4': al,rv=.17,.40
    elif w=='d':
        x=f(le(p,1,'atempo=1.06'),65,'highpass');x=x+.45*f(x,[65,200])+.28*f(x,[2500,7000]);al,rv=.18,.30
        if n[:2]=='d3': o=f(le(p,1,'atempo=1.06,rubberband=pitch=.55'),1700,'lowpass');k=min(len(x),len(o));x=x[:k]/rms(x)+.38*o[:k]/rms(o);x*=.1;al,rv=.20,.22
        if n[:2]=='d7': al,rv=.185,.12
    x=x*al/rms(x);x=np.tanh(x*1.25)/1.25;poe(V,x,a,1.,0,rv);i=int(a*SR);fala[i:i+len(x)]=1
k=int(.2*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
# ---- música
def mus(p,ss,a,b,g,fi=1.2,fo=1.2,lp=None):
    x=le(S+f'mk_{p}.mp3',2,None,ss,b-a);r=np.sqrt((x**2).mean())+1e-6;x=x*(.10/r);x=np.tanh(x*1.2)/1.2;x=f(x,lp,'lowpass') if lp else x;n=len(x);e=np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n/SR-np.arange(n)/SR)/fo);i=int(a*SR);n=min(n,N-i);M[i:i+n]+=(x*e[:,None]*g)[:n]
C=C_
# trilha contínua
mus('NightmareMachine',28,0.,C['m1']+.3,.50,.03,.5);mus('GhostProcessional',12,C['m1']-.1,C['c1']+.5,.46,.3,.8);mus('DarkestChild',20,C['c1']-.3,C['c5']+.5,.50,.5,.7);mus('EchoesofTime',30,C['c5']-.4,C['d1']+.3,.46,.6,.4);mus('NightmareMachine',44,C['d1']-.1,C['d4']+.42,.54,.2,.12);mus('TheHouseofLeaves',40,C['e1']-.2,END,.50,.8,.1);mus('GhostProcessional',30,C['f1']+.5,C['f2']+.4,.36,.8,.5);mus('NightmareMachine',28,C['f2']+.1,FIM,.50,.8,.02)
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
[zum(a,.07,.30,.4*(-1)**i) for i,(a,fn) in enumerate(CENAS) if i and fn.__name__ in('b2','b5','c3','c4','d2','e2')]
# amarrado: broca girando, correia puxada, coração
baque(0.,.9,40);poe(E,s(A1+'metal_05.ogg',.7),0.,.26,0,.4);motor_(.05,C['a2'],.075,240,520);motor_(C['a2'],C['a3']+.05,.125,520,760);[ranger(.5+k*.7,.10,k,.3*(-1)**k,.6) for k in range(5)];cora(.1,C['a3'],96,138,.34);[ranger(C['a2']+.1+k*.28,.15,k,.4*(-1)**k,.9) for k in range(6)];resp(C['a2']+.1,1.6,.08,1.1);motor_(C['a3'],C['a3']+.7,.04,500,150)
# lembrança e porão
flash(C['m1'],.10);x=C['m1']+(C['b2']-C['m1'])*.52;poe(E,s(MW+'wood_hit_05.ogg',2.2,.12),x,.4,0,.1);poe(E,s(A1+'metal_05.ogg',1.2,.5),x+.01,.26,0,.4)
x=C['b2']+.10;poe(E,s(A1+'slam_05.ogg',.7),x,.45,0,.3);baque(x,.8,42);ranger(x+.15,.20,1,0,.5);[ranger(C['b2']+.9+k*.5,.08,k,.3,.8) for k in range(2)]
[gota(C['b2']+.5+k*1.63,.6*(-1)**k,.045) for k in range(26) if C['b2']+.5+k*1.63<END-.6];amb(C['b2'],C['d4'],60,300,.035,.3);sino(C['b3']+.05,.12,.8);sobe(C['b3']+.3,C['b4'],.07,300,1400);x=C['b3']
while x<C['d1']: tique(x,.022,.6+.08*(int(x)%2));x+=1.
motor_(v0('d2')-.2,v0('d2')+.12,.05,300,420);motor_(fv('d2')-.02,fv('d2')+.22,.07,300,640)
# gaveta das presas
x=C['c1'];poe(E,s(MW+'wood_squeak_01.ogg',.55),x,.30,.5,.3);amb(x,x+.75,120,900,.13,5.,.04,.2);poe(E,s(MW+'wood_hit_03.ogg',.6),x+.80,.50,0,.3);baque(x+.80,.5,50);[tique(x+.86+k*.07,.05/(1+.3*k),1.5+.1*k) for k in range(8)];ding(x+1.0,.08)
x=C['c2'];pano(x+.05,.5,.12,.3);[tique(x+.62+k*.05,.06,1.3) for k in range(3)];zum(C['c3']+.05,.06,.3,-.3);motor_(fv('d6')-.45,C['c5']+.05,.045,220,480)
x=C['c5'];pano(x,.5,.08,-.2);y=ww('n3','última');cora(y-.2,C['d1'],84,126,.40);papel(y,.08);y=ww('n3','hoje');baque(y,.75,34);sino(y,.20,.8);sobe(y+.2,C['d1'],.11,250,1700)
# o sol e a traição
x=C['d1'];frita(x+.05,C['d4'],.13);baque(x,.6,38);cora(x,C['d4'],112,144,.30);[ranger(v0('v6')+k*.31,.16,k,.4*(-1)**k,.9) for k in range(10)];fogo(x+.3,C['d2'],.05)
[papel(C['d2']+.1+k*.156,.10,.35) for k in range(int((fv('z4')-C['d2'])/.156))];x=C['d4']+.42;porta_(x,1.05);poe(E,s(A1+'metal_05.ogg',1.1,.5),x+.34,.36,.2,.4);tique(x+.36,.2,.7);piscaL(x+.05,.12);piscaL(x+.3,.10);[passo(x+.55+k*.4,.05/(1+.4*k),k,.6) for k in range(3)]
# o espelho
x=C['e1'];cora(x,C['e2'],66,84,.40);tique(x+.25,.10,1.6);bafo(x+.3,1.6,.05,.2,.5);y=ww('n4','mas');poe(E,s(A1+'metal_08.ogg',1.1,.6),y-.22,.12,0,.6);baque(y+.05,.85,32);poe(E,s(H1,.7),y+.05,.30,0,.4);wet(y+.3,.09,1,.7)
x=C['e2'];piscaL(x,.08);cora(x,END,92,160,.42);bafo(x+.2,1.6,.08,0,.4);y=ww('d3','grita')-.5;pano(y,.5,.20,0);wet(y+.25,.14,1,.6);[tique(y+.4+k*.05,.05,1.1+.1*(k%3)) for k in range(9)];sobe(y,END,.13,180,1300)
bote(SUS1,1.35);poe(E,s(MW+'wood_hit_03.ogg',.6),SUS1+.30,.6,0,.2)
# caixão: três batidas, tampa, ele
x=C['f1'];pano(x+.35,.4,.14,0);resp(x+.4,v0('v4')-x-.45,.15,1.15);cora(x+.4,C['f2'],128,96,.26)
for k,b in enumerate(BAT): poe(E,s(MW+'wood_hit_03.ogg',.5+.02*k),b,.75,0,.3);poe(E,s(MW+'wood_hit_05.ogg',.7),b,.30,0,.2);baque(b,.8,46)
x=C['f2'];ranger(x-.02,.22,1,.1,.55);ranger(x+.3,.16,2,.2,.6);baque(x+.75,.35,40);vento(x+.1,FIM,.06);grilo(x+.2,C['f3'],.018);motor_(fv('d7')-.55,C['f3']+.05,.085,240,520);motor_(C['f3'],FIM,.14,520,900);sobe(C['f3'],FIM,.14,300,2000);cora(x+.8,FIM,120,165,.34)
k=int(.2*SR)
# ---- mistura
ir=G.normal(0,1,(int(2.4*SR),2))*np.exp(-q_(2.4)*2.6)[:,None];ir=f(f(ir,5200,'lowpass'),160,'highpass');ir/=np.sqrt((ir**2).sum(0));RV=np.stack([fftconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
du=(1-.64*fala)[:,None];de=(1-.46*fala)[:,None];sb=np.zeros(N);sw=(1-.34*sb)[:,None]
X=M*1.05*du*sw+E*.95*de*sw+V*1.35+RV*.42*de;X=f(X,28,'highpass')
if '-v' in sys.argv: [print(n,round(20*np.log10(np.sqrt((V[int(a*SR):int((a+2)*SR)]**2).mean())/np.sqrt(((X-V*1.35)[int(a*SR):int((a+2)*SR)]**2).mean())/1*1.35),1)) for n,a in VOZ.items()]
e=np.sqrt(np.convolve((X**2).mean(1),np.ones(4800)/4800,'same'));X*=np.minimum(1,(.26/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;gn=np.ones(N)*.80;[gn.__setitem__(slice(int(z*SR),int((z+1.05)*SR)),1.12) for z in(SUS1,)];[gn.__setitem__(slice(int((z-.25)*SR),int((z-.015)*SR)),.05) for z in(SUS1,)];kk=np.ones(240)/240;X=np.clip(X*np.convolve(gn,kk,'same')[:,None],-.97,.97);c_=int((FIM-.10)*SR);X[c_:]*=np.linspace(1,0,N-c_)[:,None]**2
wavfile.write(B+'som.wav',SR,(np.clip(X,-1,1)*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
