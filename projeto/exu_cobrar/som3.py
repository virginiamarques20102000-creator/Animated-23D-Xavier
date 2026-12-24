"""som3.py — trilha e efeitos de "O Exu veio cobrar" (tudo por código, mais as vozes)"""
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.io import wavfile
GF=1.;SR=48000;D=63.0;N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR
VOZ=[("nar0_1",.5),("nar1_0",6.0),("nar2_0",12.7),("nar3_1",19.4),("nar4_0",26.0),("nar5_0",31.2),("nar6_1",38.9),("nar9_1",48.6),("nar8_0",54.1)];EX=[("exa0_1",16.0),("exa1_0",22.2),("exa2_1",43.3)];MU=[("mul_1",56.6)]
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
for L,af,g_,rv in((VOZ,None,1.,.05),(EX,'rubberband=pitch=0.90',1.06,.20),(MU,None,.92,.08)):
    for n,a in L:
        x=vz(f'p3/v/{n}.mp3',af)
        if L is EX: x=x+.30*f(np.r_[np.zeros(0),x],[60,170])*1.6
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
# 1. o quarto
grave(0,5.9,(33,40),.11);canta(.25,.13);poe(E,madeira(),.1,.10,-.3,.5);poe(E,madeira(),.9,.07,.3,.5)
for a in(3.80,4.0,4.25): poe(E,f(ru(.10),[1500,7000])*np.exp(-q_(.10)*50),a,.07,.2,.3)
# 2. a encruzilhada: atabaque de longe chegando perto
BAT=[(0,1,82),(.75,.55,124),(1.,.7,124),(1.5,.9,82),(2.,.5,124),(2.5,.75,124),(3.,.85,98),(3.5,.45,150)]
def toque(a,b,bt,g0,g1,rev=.3,cheio=0):
    n=0
    while a+n*4*bt<b:
        for x,v,fq in BAT+([(k*.5+.25,.30,150) for k in range(8)] if cheio else []):
            u=a+n*4*bt+x*bt
            if u<b: k=(u-a)/(b-a);poe(M,ataba(fq*G.uniform(.985,1.015),.7,.25*(fq>140)),u+G.uniform(-.006,.006),(g0+(g1-g0)*k)*v,(-.35 if fq<110 else .3),rev)
        n+=1
poe(E,sopro(.7),5.35,.34,0,.3);poe(M,taiko(44,3.)+.6*taiko(80,3.),5.7,.62,0,.5);grave(5.7,7.0,(33,45,48),.12,700);toque(6.2,12.3,.42,.12,.36,.55);poe(M,coro(no(57),4.,.10),6.6,1,-.2,.8);poe(M,coro(no(60),3.,.10),9.6,1,.2,.8)
# 3. a brasa: quase silêncio
poe(E,sopro(.5),12.2,.25);poe(M,corda(no(28),4.,1.),12.4,.13,0,.3);poe(E,coracao(),13.0,.30);poe(E,coracao(),14.0,.38);poe(E,sopro(1.0,(900,5200),.8),13.55,.12,.2,.2)
poe(M,taiko(42,3.),14.15,.55,0,.6);poe(M,coro(no(45),2.8,.14),14.1,1,0,.7)
# 4. a proposta
grave(15.3,6.6,(33,39,45),.10,600);toque(15.6,21.6,.46,.13,.27,.4);poe(M,corda(no(69),5.,3.),16.8,.018,.4,.8)
poe(M,taiko(48,3.)+.8*taiko(84,3.),22.2,.75,0,.5);poe(E,f(ru(.14),[200,2400])*np.exp(-q_(.14)*30),22.2,.40,0,.1);acorde(22.2,3.2,(33,40,45,48),.11,1500,.05)
for j in range(7): poe(E,sopro(.22,(700,5000),.2),21.7+1.52+.24*j,.17,(-1)**j*.5,.3);poe(M,ataba(82,.6),21.7+1.55+.24*j,.24,0,.3)
poe(M,taiko(38,1.2),24.72,.60,0,.6);poe(M,coro(no(46),.8,.13),24.7,1,0,.7)
# 5. o dinheiro: pulso rápido e brilhante que para de repente
for k in range(int(5.05/.18)):
    a=25.55+k*.18;m_=(57,64,69,72,76,72,69,64)[k%8]+(3 if k>=14 else 0);poe(M,koto(no(m_),1.2),a,.17,(-1)**k*.45,.35)
    if k%4==0: poe(M,taiko(60,.7),a,.40,0,.15)
    if k%2: poe(M,f(ru(.05),[5000,12000])*np.exp(-q_(.05)*70),a,.05,.3)
acorde(25.5,2.5,(45,52,57,60),.08,2600,.1);acorde(28.0,2.7,(48,55,60,64),.09,2600,.1)
for k in range(5): poe(E,metal(3200,.12),25.6+.25*k,.05,.3)
for a in(27.95,28.7,29.5): poe(E,sopro(.4),a-.22,.34,0,.2)
poe(E,f(ru(1.0),[60,240])*np.sin(np.pi*np.linspace(0,1,SR))*.9,27.85,.30);[poe(E,metal(G.uniform(2600,4600),.5),28.7+G.uniform(0,.8),.035,G.uniform(-.7,.7),.3) for _ in range(12)]
poe(E,f(corda(no(33),.5,.01),900,'lowpass')*np.exp(-q_(.5)*8),30.62,.30,0,.6)
# 6. a foto
grave(31.0,7.7,(29,41,48),.095);canta(31.6,.095,.70,-2);poe(M,corda(no(77),4.,2.5),34.4,.016,-.3,.9)
poe(E,sopro(1.3,(500,4200),.35),36.85,.22,0,.3)
for x in 36.9+1.7*G.beta(1.3,1.5,60): q=q_(.05);poe(E,f(ru(.05),[1800,8000])*np.exp(-q*G.uniform(60,160)),x,.085*G.uniform(.4,1),G.uniform(-.6,.6),.2)
# 7. as luzes caem; o espelho; o susto
grave(38.6,3.2,(27,33),.12,300)
for j,a in enumerate((39.15,39.65,40.15,40.65)): poe(E,ataba(60,.9,.6)+.7*f(ru(.9),[150,900])*np.exp(-q_(.9)*20),a,.42+.06*j,0,.7);poe(E,f(ru(.25),[3000,9000])*np.exp(-q_(.25)*22),a+.02,.05,0,.4)
poe(M,coro(no(45),1.4,.15),40.85,1,0,.8)
for a in(41.7,42.3): poe(E,coracao(),a,.45)
poe(E,sopro(.4),42.35,.26,-.4);poe(E,sopro(.4),42.95,.30,.4)
poe(M,taiko(40,3.5)+.9*taiko(76,3.5),43.15,.82,0,.7);poe(M,sum(corda(no(m_),1.6,.01) for m_ in(57,58,63,64))*np.exp(-q_(1.6)*2.2),43.15,.13,0,.6)
grave(43.6,5.2,(33,39),.10,500);toque(44.9,48.3,.44,.12,.24,.4)
# 8. ele implora: o toque cresce até cortar seco
grave(48.2,5.3,(33,45,51),.12,900);toque(48.2,53.45,.36,.26,.52,.25,1);poe(M,coro(no(57),2.8,.13),48.3,1,-.2,.6);poe(M,coro(no(63),2.8,.15),50.8,1,.2,.6);acorde(50.9,2.6,(45,51,57,63),.10,2400,1.4)
# 9. ele cumpriu
poe(E,sopro(.9,(900,5200),.8),53.5,.15,.2,.2);poe(M,corda(no(28),2.2,.2),53.5,.12,0,.3);poe(M,taiko(42,3.)+.6*taiko(76,3.),55.15,.72,0,.8)
# 10. a casa, a chuva; a mesma cantiga do quarto volta e fica pela metade
acorde(55.9,6.4,(45,52,57,60),.055,1100,1.6);canta(58.5,.085,.80,0,9);poe(M,taiko(38,1.6),62.25,.45,0,.9)
for a in(56.0,58.9): poe(E,metal(2900,.5),a,.018,.5,.4)
# ambiente
vento=nz(f(ru(D),[180,900]))*(.6+.4*np.sin(t*.7))+.3*nz(f(ru(D),[1200,3600]))*(.5+.5*np.sin(t*.5+1))**2;M+=(vento*env((0,.05),(5.5,.05),(5.8,.15),(12.3,.13),(12.6,.05),(15.6,.08),(24.8,.10),(25.5,0),(31,.03),(38.6,.05),(41.6,.03),(48,.06),(53.5,.05),(55.4,.02),(55.7,0),(63,0)))[:,None]*[1,.85]
ch=nz(f(ru(D),[700,7000]))*.6+nz(f(ru(D),[250,900]))*.4;M+=np.stack([ch,np.roll(ch,997)],1)*env((0,0),(55.5,0),(55.9,.085),(59.3,.085),(59.6,.15),(62.1,.14),(62.25,0),(63,0))[:,None]
def passo_(a,g,p,c=(120,1400)): q=q_(.14);poe(E,nz(f(ru(.14),list(c)))*np.exp(-q*38)+.5*np.sin(2*np.pi*85*q)*np.exp(-q*30),a,g,p,.3)

for k in range(6): passo_(7.55+.436*k,.24,(-1)**k*.15,(180,2600))
for a,b in((9.9,12.4),(12.4,18.9),(18.9,24.6)):    # velas estalando
    for x in G.uniform(a,b,int((b-a)*3)): q=q_(.03);poe(E,f(ru(.03),[2500,9000])*np.exp(-q*150),x,.05,G.uniform(-.8,.8),.2)
# --- mistura
corte=env((0,1),(5.55,1),(5.62,.15),(5.69,1),(24.85,1),(25.3,.25),(25.5,1),(30.60,1),(30.66,.06),(30.98,.06),(31.05,1),(43.05,1),(43.10,.0),(43.14,1),(53.42,1),(53.46,.12),(53.6,1),(63,1));M*=corte[:,None]
ir=np.stack([ru(2.2)*np.exp(-q_(2.2)*2.8) for _ in(0,1)],1);ir=np.stack([f(ir[:,k],[220,5200]) for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));R=np.stack([fftconvolve(RV[:,k],ir[:,k])[:N] for k in(0,1)],1)*.55
B_=(M*.92*(1-(.62+.20*env((0,0),(38.5,0),(38.8,1),(42,1),(43,0),(48.3,0),(48.5,1),(53.3,1),(53.5,0),(63,0)))*fala)[:,None]+E*(1-.50*fala)[:,None]+R*(1-.35*fala)[:,None]);V*=1.05;B_*=1.75;mix=.78*(V+B_)*np.minimum(1,(D-t)/.4)[:,None];mix=np.stack([f(mix[:,k],32,'highpass') for k in(0,1)],1);mix=.96*np.tanh(mix*1.12);mix=mix*GF;wavfile.write('p3/som.wav',SR,(mix*32767).astype(np.int16))
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1)
for n,a,l in S_:
    s=slice(int(a*SR),int(a*SR)+l);x=np.abs(V[s]).mean(1);k=np.convolve(x,np.ones(2400)/2400,'same')>.03;print(n,'voz',db(V[s][k]),'resto',db(B_[s][k]),'dif',round(db(V[s][k])-db(B_[s][k]),1))
for a in range(0,63,3): print(a,db(mix[a*SR:(a+3)*SR]),end=' | ')
