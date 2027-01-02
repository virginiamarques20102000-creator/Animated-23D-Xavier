"""som.py — trilha e efeitos de "O saco do Krampus" (tudo por código, mais as vozes)"""
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.io import wavfile
GF=1.;SR=48000;D=84.;N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR
VOZ=[(n,n[0].upper(),a) for n,a in dict(v0_0=.9,v1_0=7.1,v2_1=12.9,v3_0=16.2,v4_0=22.0,v5_0=28.7,v6_1=32.2,v7_0=36.5,v8_0=43.5,k0_0=47.3,v9_0=50.0,k1_0=51.8,v10_0=53.9,v11_1=58.3,k2_0=61.6,v12_1=66.4,v13_0=72.9,v14_0=75.4,v15_0=79.4).items()]
def f(x,c,tp='bandpass',o=2): return sosfilt(butter(o,c,tp,fs=SR,output='sos'),x)
def le(p,af=None): x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p]+(['-af',af] if af else [])+['-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float);return x/abs(x).max()
def vz(p,af=None):
    x=le(p,af);e=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same'));x=x*(.16/np.sqrt((x[e>.05*e.max()]**2).mean()));return np.tanh(x*1.15)/1.15
M=np.zeros((N,2));E=np.zeros((N,2));V=np.zeros((N,2));RV=np.zeros((N,2));q_=lambda d:np.arange(int(d*SR))/SR;ru=lambda d:G.normal(0,1,int(d*SR))
def poe(B,x,em,g=1.,pan=0.,rev=0.):
    i=int(em*SR);n=min(len(x),N-i)
    if n<=0:return
    a=(pan+1)*np.pi/4;y=np.stack([x[:n]*np.cos(a),x[:n]*np.sin(a)],1)*1.41*g;B[i:i+n]+=y
    if rev: RV[i:i+n]+=y*rev
env=lambda *p:np.interp(t,[a for a,_ in p],[b for _,b in p]);nz=lambda x:x/(abs(x).max()+1e-9)

fala=np.zeros(N);S_=[]
TIPO=dict(N=(None,1.,.05),K=('rubberband=pitch=0.84',1.12,.26),V=(None,1.,.07),H=(None,1.,.20),R=(None,1.,.14),C=(None,.95,.10))
for n,w,a in VOZ:
    af,g_,rv=TIPO[w];x=vz(f'k9/v/{n}.mp3',af)
    if w=='K': x=x+.30*f(x,[60,170])*1.6
    poe(V,x,a,g_,0,rv);i=int(a*SR);fala[i:i+len(x)]=1;S_.append((n,a,len(x)))
k=int(.18*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
# --- instrumentos
def koto(fq,d=2.8,b=.5):
    n=int(d*SR);p=int(SR/fq);y=np.zeros(n);y[:p]=G.uniform(-1,1,p);y[:p]=np.convolve(y[:p],np.ones(5)/5,'same')
    from scipy.signal import lfilter
    a=np.zeros(p+2);a[0]=1;a[p]=-.4985;a[p+1]=-.4985;y=lfilter([1],a,y);return nz(y)*np.exp(-q_(d)*.8)
def taiko(fq=62,d=1.1): q=q_(d);return np.sin(2*np.pi*(fq*q+30*(1-np.exp(-q*22))/22))*np.exp(-q*4.2)+.35*np.sin(2*np.pi*fq*2.3*q)*np.exp(-q*9)+.30*f(ru(d),[250,1800])*np.exp(-q*38)
def flauta(fq,d,g=.5):
    q=q_(d);vi=1+.006*np.sin(2*np.pi*5*q)*np.minimum(1,q/.9);e=np.minimum(1,q/.35)*np.minimum(1,(d-q)/.6);ph=2*np.pi*fq*np.cumsum(vi*(1-.03*np.exp(-q*7)))/SR;return e*(np.sin(ph)+.28*np.sin(2*ph)+.10*np.sin(3*ph)+.22*nz(f(ru(d),[fq*1.5,fq*4])))*g
def corda(fq,d,at=1.2): q=q_(d);x=sum(np.sin(2*np.pi*fq*h*(1+.002*(k-2))*q+k*1.7+h)/h**1.1 for k in range(5) for h in(1,2,3,4,5));return nz(x)*np.minimum(1,q/at)*np.minimum(1,(d-q)/1.2)
def coracao(): q=q_(.5);a=np.sin(2*np.pi*(52*q+2.2*(1-np.exp(-q*20))))*np.exp(-q*12)+.55*np.sin(2*np.pi*(118*q+3*(1-np.exp(-q*24))))*np.exp(-q*17)+.75*f(ru(.5),[300,900])*np.exp(-q*34)+.10*np.sin(2*np.pi*210*q)*np.exp(-q*20);y=np.zeros(int(.75*SR));y[:len(a)]+=a;i=int(.23*SR);y[i:i+len(a)]+=a[:len(y)-i]*.7;return y
def sopro(d,c=(500,3500),p=.6): q=np.linspace(0,1,int(d*SR));return nz(f(ru(d),list(c)))*np.where(q<p,(q/p)**2.4,((1-q)/(1-p))**1.6)
def metal(fq=2100,d=2.4,at=.004): q=q_(d);return sum(a*np.sin(2*np.pi*fq*r_*q+r_)*np.exp(-q*c) for r_,a,c in((1,.6,1.6),(1.503,.5,2.1),(2.31,.35,3),(3.17,.25,4.2),(.51,.3,1.2)))*np.minimum(1,q/at)
def madeira(): d=G.uniform(.25,.6);q=q_(d);w=np.cumsum(G.uniform(60,190)*(1+.5*np.sin(q*9)))/SR;return nz(f(np.sign(np.sin(2*np.pi*w))*(.5+.5*G.uniform(0,1,len(q))),[380,2600]))*np.sin(np.pi*q/d)
def respira(d=2.6,ronca=1.): q=q_(d);i=nz(f(ru(d),[350,1700]));e=np.sin(np.pi*np.clip(q/(d*.42),0,1))**2*.7+np.sin(np.pi*np.clip((q-d*.48)/(d*.5),0,1))**2;rr=1-ronca*.55*(np.sin(2*np.pi*24*q)>0)*(q<d*.45);return i*e*rr

no=lambda m:440*2**((m-69)/12);H=[50,52,53,57,58,62,64,65,69,70,74]
def mel(b,L,g):
    for x,k,p in L: poe(M,koto(no(H[k])),b+x,g,p*.5,.45)
def acorde(a,d,ms,g=.085,lp=1700,at=1.):
    for i,m in enumerate(ms): poe(M,f(corda(no(m),d,at),lp,'lowpass'),a,g,.4*(-1)**i,.35)
def coro(fq,d,g):
    q=q_(d);x=np.zeros(len(q))
    for dt in(-.006,-.002,.003,.007):
        ph=2*np.pi*fq*(1+dt)*q+.35*np.sin(2*np.pi*(4.7+dt*90)*q)
        for h_ in range(1,16): fr=fq*h_;x+=np.sin(ph*h_+h_*dt*300)/h_*(np.exp(-((fr-650)/160)**2)+.7*np.exp(-((fr-1080)/200)**2)+.12*np.exp(-((fr-2700)/420)**2)+.06)
    return nz(x)*np.minimum(1,q/.7)*np.minimum(1,(d-q)/.9)*g

def ataba(fq=95,d=.8,sl=.0): q=q_(d);return (np.sin(2*np.pi*(fq*q+14*(1-np.exp(-q*40))/40*8))*np.exp(-q*7)+.4*np.sin(2*np.pi*fq*1.59*q)*np.exp(-q*12)+(.25+sl)*f(ru(d),[500,3200])*np.exp(-q*60))
def caixinha(m_,d=2.2): q=q_(d);fq=no(m_)*(1+.0012*np.sin(q*5));return (np.sin(2*np.pi*fq*q)+.45*np.sin(2*np.pi*fq*3.01*q)*np.exp(-q*5)+.2*np.sin(2*np.pi*fq*5.4*q)*np.exp(-q*12))*np.exp(-q*2.1)*np.minimum(1,q/.002)
def canta(b,g,v=1.,tom=0,n=99):   # cantiga original da caixinha de música
    for x,m_ in [(0,76),(.5,79),(1,81),(1.5,79),(2.25,76),(3,74),(3.5,76),(4,72),(5,76),(5.5,79),(6,83),(6.5,81),(7.25,79),(8,76)][:n]: poe(M,caixinha(m_+tom),b+x*.52/v,g,.25*np.sin(x*2),.7)
def grave(a,d,ms,g,lp=420): acorde(a,d,ms,g,lp,1.2)
def toque(a,b,bt,g0,g1,rev=.3,cheio=0):
    n=0
    while a+n*4*bt<b:
        for x,v,fq in BAT+([(k*.5+.25,.30,150) for k in range(8)] if cheio else []):
            u=a+n*4*bt+x*bt
            if u<b: k=(u-a)/(b-a);poe(M,ataba(fq*G.uniform(.985,1.015),.7,.25*(fq>140)),u+G.uniform(-.006,.006),(g0+(g1-g0)*k)*v,(-.35 if fq<110 else .3),rev)
        n+=1
BAT=[(0,1,82),(.75,.55,124),(1.,.7,124),(1.5,.9,82),(2.,.5,124),(2.5,.75,124),(3.,.85,98),(3.5,.45,150)]
def batida(a,g,p=0,c=(90,1500)): q=q_(.45);poe(E,nz(f(ru(.45),list(c)))*np.exp(-q*26)*.8+1.0*np.sin(2*np.pi*(96*q+5*(1-np.exp(-q*30))))*np.exp(-q*15),a,g,p,.55)
def passo(a,g,p,c=(120,1400)): q=q_(.16);poe(E,nz(f(ru(.16),list(c)))*np.exp(-q*36)+.7*np.sin(2*np.pi*82*q)*np.exp(-q*28),a,g,p,.35)
def impacto(a,g=.7,fq=42): poe(M,taiko(fq,3.)+.7*taiko(fq*1.8,3.),a,g,0,.6)
def susto(a,g=.13): poe(M,sum(corda(no(m_),1.6,.01) for m_ in(57,58,63,64))*np.exp(-q_(1.6)*2.2),a,g,0,.6)
def ri(d=1.4): q=np.linspace(0,1,int(d*SR));return nz(f(ru(d),[400,6000])*q**2.5+.5*np.sin(2*np.pi*np.cumsum(120+900*q**2)/SR)*q**3)
def trovao(a,g=.5,p=0): q=q_(3.);poe(E,nz(f(ru(3.),[35,300]))*np.minimum(1,q/.03)*np.exp(-q*1.3)*(1+.5*np.sin(q*11))+.35*nz(f(ru(3.),[400,3500]))*np.exp(-q*9),a,g,p,.3)
def gole(a): q=q_(.16);poe(E,np.sin(2*np.pi*(230*q+900*q*q))*np.sin(np.pi*q/.16)*.8+.2*nz(f(ru(.16),[200,900]))*np.exp(-q*20),a,.10,.1,.1)
def vidro(a,g=.10): [poe(E,metal(G.uniform(2400,5200),.6),a+G.uniform(0,.06),g*.5,G.uniform(-.4,.4),.25) for _ in range(3)]

def badalo(a,g=.30,fq=262,d=5.):
    q=q_(d);x=sum(k*np.sin(2*np.pi*fq*r*(1+.0008*np.sin(q*5))*q+r)*np.exp(-q*c) for r,k,c in((.5,.55,.55),(1,.8,.8),(1.19,.55,1.1),(1.5,.35,1.4),(2.,.55,1.7),(2.52,.28,2.4),(3.01,.22,3.1),(4.17,.16,4.4),(5.43,.10,6)));poe(E,nz(x)*np.minimum(1,q/.002)+.25*nz(f(ru(d),[1500,6000]))*np.exp(-q*70),a,g,0,.55)
def estala(a,g=.16,p=0): q=q_(.5);poe(E,nz(f(ru(.5),[1800,9000]))*np.exp(-q*30)+.5*nz(f(ru(.5),[90,400]))*np.exp(-q*24),a,g,p,.3);[poe(E,metal(G.uniform(3000,6500),.35),a+.02+G.uniform(0,.12),g*.22,G.uniform(-.5,.5),.3) for _ in range(4)]
def guizo(a,g=.05,n=5,p=0): [poe(E,metal(G.uniform(3400,4800),.30)+.4*metal(6100,.30),a+i*.085+G.uniform(0,.02),g*G.uniform(.6,1),p+G.uniform(-.2,.2),.35) for i in range(n)]
def vira(a,g=.10,d=.42): poe(E,sopro(d,(400,4200),.45),a-d*.45,g,0,.12)
def gelinho(a,d=.5,g=.07,p=0): [poe(E,nz(f(ru(.05),[2600,9500]))*np.exp(-q_(.05)*70),a+G.uniform(0,d),g*G.uniform(.4,1),p+G.uniform(-.3,.3),.25) for _ in range(int(26*d))]
def casco(a,g=.30,p=0): q=q_(.3);poe(E,np.sin(2*np.pi*(120*q+5*(1-np.exp(-q*40))))*np.exp(-q*20)+.6*nz(f(ru(.3),[500,2600]))*np.exp(-q*60),a,g,p,.4)
def brilhinho(a,g=.05,b=88): [poe(E,caixinha(b+m,1.2),a+i*.055,g,.2*(-1)**i,.5) for i,m in enumerate((0,4,7,12))]
# badaladas e lâmpadas
for i,a in enumerate((.15,3.25,6.75,36.1,43.0,83.0)): badalo(a,(.34,.22,.24,.24,.27,.36)[i]);impacto(a,.28);i<5 and estala(a+.02,.13)
# ambiente: vento frio na casa, praça viva, manhã
ven=nz(f(G.normal(0,1,N),[180,900]))*(1+.6*np.sin(2*np.pi*.13*t)+.3*np.sin(2*np.pi*.31*t+1));poe(E,ven,0,1.,0,0) if False else None
ve=ven*env((0,.10),(15.9,.10),(16.1,.012),(31.6,.012),(33.,.10),(35.5,.20),(36,.09),(44,.06),(46,.24),(54,.15),(65.4,.18),(65.9,.02),(72,.02),(75,.14),(84,.18));E[:,0]+=ve;E[:,1]+=np.roll(ve,900)
pov=nz(f(G.normal(0,1,N),[300,1500]))*(1+.4*np.sin(2*np.pi*2.3*t)*np.sin(2*np.pi*.7*t))*env((0,0),(16,0),(16.2,.05),(24,.05),(25.5,.02),(28.6,.0),(84,0));E+=pov[:,None]
# música
grave(0,8.2,(38,45),.10);grave(7.8,8.3,(38,44,50),.11);acorde(12.8,3.3,(57,62,65),.05,1500)
canta(1.4,.035,.8,-12,9);canta(8.2,.03,.7,-12,9)
for a in(9.3,10.6,11.9,13.2,14.3,15.2): poe(M,coracao(),a,.16,0,.1)
# praça: melodia de sinos original, com ritmo leve
for b in range(12):
    a=16.1+b*1.02
    if a<28.4:
        r_=(48,53,55,48)[b%4];poe(M,koto(no(r_),1.4),a,.10,0,.2);poe(M,koto(no(r_+12),1.),a+.51,.05,.2,.2)
        for j,m_ in enumerate(((76,79,84),(77,81,84),(79,83,86),(76,79,84))[b%4]): poe(M,caixinha(m_,1.3),a+j*.255+(.255 if b%2 else 0),.042,.3*(-1)**j,.4)
        guizo(a,.012,1);guizo(a+.51,.009,1)
for a in(16.05,20.05,21.95,24.3,25.65,27.3,28.65,30.1): vira(a,.07)
for a in(20.17,21.05): q=q_(.35);poe(E,nz(f(ru(.35),[1500,9000]))*np.exp(-q*22),a,.13,.3,.2);poe(E,np.sin(2*np.pi*(1800*q+2600*q*q))*np.exp(-q*8),a,.02,.3,.1)
for i in range(7): passo(21.95+.05+i*.30+.55,.13,(-1)**i*.3,(200,1500))
brilhinho(26.0);brilhinho(28.8,.03,84);brilhinho(30.6,.05,86);poe(E,sopro(.5,(80,700),.8),29.4,.10);batida(29.75,.32)
# neve e vulto
canta(32.4,.05,.65,-12,7);grave(31.6,4.5,(41,47,53),.12);poe(M,ri(1.6),34.3,.14,0,.4);susto(34.75,.13);guizo(35.0,.05,8,.3)
# dentro de casa
grave(36,8.4,(36,42,48),.14);
for i in range(5): casco(37.65+i*.36,.20+.045*i,(-1)**i*.3);gelinho(37.65+i*.36,.3,.05,(-1)**i*.3)
gelinho(41.1,.9,.08);poe(M,ri(.9),40.2,.09,0,.3)
for a in np.arange(41.,43.,.52): poe(M,coracao(),a,.24,0,.1)
for a in np.arange(44.0,46.,.42): poe(M,coracao(),a,.22,0,.1)
poe(E,respira(2.2,1.),43.9,.10,-.3,.5)
# aparição
poe(M,ri(1.0),44.2,.13,0,.4);poe(E,sopro(1.2,(120,1800),.25),45.2,.26,.2,.4);gelinho(45.2,1.2,.08);poe(M,ri(.7),45.4,.14,0,.4);impacto(46.05,.85,38);susto(46.05,.14);trovao(46.05,.34);guizo(46.2,.07,9);[casco(a,.40) for a in(46.85,47.2)]
M_=lambda a,d,g:[poe(M,coro(no(m_),d,g),a,1.,0,.5) for m_ in(38,45,50)]
M_(46.1,8.,.030);grave(46.,20.,(33,40,45),.13)
poe(M,sopro(.4,(300,3000),.8),48.75,.08);susto(49.02,.07)
toque(53.7,61.3,.40,.09,.17);M_(53.7,8.,.034);acorde(53.7,4.,(57,60,64),.06,1900);acorde(57.6,3.9,(58,62,65),.07,2100)
for a in(53.95,54.6,55.0,56.3,56.9): poe(E,madeira(),a,.05,G.uniform(-.3,.3),.1)
gelinho(55.05,1.1,.09);poe(E,sopro(1.1,(200,2600),.75),55.05,.13,0,.3);susto(57.7,.09);brilhinho(57.75,.03,81)
impacto(61.45,.55);guizo(61.6,.05,7);guizo(63.4,.04,6);poe(M,ri(1.7),63.7,.20,0,.4);poe(E,sopro(.5,(150,2000),.7),65.0,.20,0,.2);batida(65.45,.55)
# manhã
for i,(x,m_) in enumerate(((0,72),(.6,76),(1.2,79),(1.8,84),(2.7,83),(3.3,79),(3.9,76),(4.5,81),(5.1,79),(5.9,72))): poe(M,caixinha(m_),65.95+x,.07,.2*(-1)**i,.6)
acorde(65.8,6.9,(48,55,60,64),.075,2000,1.2);[poe(E,np.sin(2*np.pi*(2600+500*np.sin(q_(.14)*90))*q_(.14))*np.sin(np.pi*q_(.14)/.14),a,.012,.5,.5) for a in(66.6,66.85,68.9,69.15,69.4,71.3)]
brilhinho(70.65,.06,84);vira(70.6,.05)
# pegadas e fim
grave(72.7,11.3,(36,43,48,51),.14);poe(M,ri(1.),74.0,.10,0,.3);susto(75.12,.08);impacto(75.12,.45);M_(75.1,7.8,.026);guizo(75.3,.04,6)
badalo(76.5,.07);canta(77.4,.035,.7,-12,9);vira(79.25,.06)
for a in(79.6,80.6,81.6): badalo(a,.05,392,2.)
poe(M,sopro(.4,(300,3000),.8),81.65,.09);poe(M,ri(1.),82.0,.12,0,.3)
for a in(3.12,4.9,7.75,37.5,49.95,51.65,53.75,58.3): vira(a,.05)
# mistura: reverberação, música abaixa sob a voz
irn=int(2.2*SR);ir=np.stack([G.normal(0,1,irn),G.normal(0,1,irn)],1)*np.exp(-np.arange(irn)/SR*3.1)[:,None];ir=np.stack([f(ir[:,i],[180,5200]) for i in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));W=np.stack([fftconvolve(RV[:,i],ir[:,i])[:N] for i in(0,1)],1)*.55
duc=(1-.50*fala)[:,None];X=V*1.15+M*1.05*duc+E*.95*(1-.34*fala)[:,None]+W*(1-.35*fala)[:,None];X*=env((0,1),(83.6,1),(84,0))[:,None]
db=lambda z:round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1);m=fala>.5;print('voz',db(V[m]*1.15),'fundo na voz',db((M*1.05*duc+E*.95*(1-.34*fala)[:,None]+W*(1-.35*fala)[:,None])[m]),'pico',abs(X).max())
X=np.tanh(X*1.25/max(1,abs(X).max()*.62));wavfile.write('k9/som.wav',SR,(X/abs(X).max()*.89*32767).astype(np.int16))
