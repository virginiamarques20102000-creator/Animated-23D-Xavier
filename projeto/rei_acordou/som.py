"""som.py — trilha e efeitos de "O rei que não pode acordar" (tudo por código, mais a narração)"""
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
PASSOS_L=[11.7,12.7,13.7,14.7];PASSOS_C=[28.85+.333*k for k in range(18)];SR=48000;D=58.0;N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR
VOZ=[("ter0_0",.45),("ter1_0",4.5),("ter2_0",11.4),("ter3_0",17.7),("ter5_0",26.0),("ter6_0",29.2),("ter7_1",35.2),("ter8_0",41.6),("ter9_0",52.3)];REI=("ter4_0",23.9);MO=("tri_0",48.0)
def f(x,c,tp='bandpass',o=2): return sosfilt(butter(o,c,tp,fs=SR,output='sos'),x)
def le(p): x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float);return x/abs(x).max()
M=np.zeros((N,2));E=np.zeros((N,2));V=np.zeros((N,2));RV=np.zeros((N,2));q_=lambda d:np.arange(int(d*SR))/SR;ru=lambda d:G.normal(0,1,int(d*SR))
def poe(B,x,em,g=1.,pan=0.,rev=0.):
    i=int(em*SR);n=min(len(x),N-i)
    if n<=0:return
    a=(pan+1)*np.pi/4;y=np.stack([x[:n]*np.cos(a),x[:n]*np.sin(a)],1)*1.41*g;B[i:i+n]+=y
    if rev: RV[i:i+n]+=y*rev
env=lambda *p:np.interp(t,[a for a,_ in p],[b for _,b in p]);nz=lambda x:x/(abs(x).max()+1e-9)
# --- voz: some de cada uma o silêncio inicial não é mexido (os cortes da imagem usam estes tempos)
for n,a in VOZ: poe(V,le(f'p2/v/{n}.mp3'),a,1.22 if n[3]=="6" else 1.0 if n[3]=="9" else .88,0,.05)
poe(V,le(f'p2/v/{REI[0]}.mp3'),REI[1],.85,0,.12);r=le(f'p2/v/{MO[0]}.mp3');poe(V,r,MO[1],.78,0,.30);k=np.interp(np.arange(0,len(r)-1,1.06),np.arange(len(r)),r);poe(V,f(k,[1200,7000]),MO[1]+.05,.10,-.5,.7)
fala=np.zeros(N)
for n,a in VOZ+[REI,MO]: x=le(f'p2/v/{n}.mp3');i=int(a*SR);fala[i:i+len(x)]=1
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
# abertura: impacto, cordas sombrias, coro
poe(M,taiko(48,3.)+.7*taiko(84,3.),.0,.62,0,.5);acorde(0,4.6,(38,45,50,53),.10,at=.3);poe(M,coro(no(62),4.4,.10),0,1,0,.5);mel(.3,[(0,8,0),(.8,7,1),(1.6,5,-1),(2.6,4,1)],.15)
acorde(4.1,4.0,(34,46,53,58),.10);acorde(7.9,3.4,(33,45,52,57),.11);poe(M,coro(no(65),3.6,.10),4.4,1,-.2,.6);poe(M,coro(no(64),3.2,.12),7.9,1,.2,.6);mel(4.3,[(0,5,0),(.9,8,1),(1.8,7,-1),(2.8,4,1),(3.8,5,-1),(4.8,3,1)],.15)
for a,g_ in((4.1,.46),(6.1,.30),(8.1,.52),(10.9,.45)): poe(M,taiko(),a,g_,0,.3)
acorde(11.0,6.6,(38,50,57),.075);poe(M,flauta(no(74),2.2),12.0,.07,.2,.8);poe(M,flauta(no(70),2.6),14.6,.07,-.2,.8);mel(11.2,[(0,5,0),(1.4,4,1),(2.8,3,-1),(4.2,5,1)],.13)
acorde(17.3,6.4,(34,46,53),.075);acorde(17.3,6.4,(65,),.03);mel(17.5,[(.2,9,1),(1.2,8,-1),(2.4,7,1),(3.6,5,-1),(4.8,4,1)],.12)
acorde(23.6,5.3,(33,45,52),.075);poe(M,coro(no(69),3.4,.05),25.4,1,0,.8);mel(25.7,[(0,5,0),(.6,7,1),(1.2,8,-1),(1.9,10,1)],.14)
# perseguição 28.8 -> 41.2: 150 bpm, taikos, ostinato grave, cordas subindo
bt=.4;n0=28.8
for k in range(int((37.0-n0)/bt)):
    a=n0+k*bt;c4=k%4;poe(M,taiko(58 if c4==0 else 70),a,(.62,.26,.44,.30)[c4],(-.3,.3,0,.4)[c4],.18)
    if k%2: poe(M,taiko(115,.35),a+bt/2,.20,.5,.12)
    for s_ in(0,1): r_=((38,38,41,38),(34,34,38,34),(36,36,39,36),(33,33,37,33))[(k//4)%4][(k*2+s_)%4]+(12 if s_ else 0);q=q_(.24);w=f(np.sign(np.sin(2*np.pi*no(r_)*q)),[60,1500])*np.exp(-q*9);poe(M,nz(w),a+s_*bt/2,.20,(-1)**s_*.35,.10)
for a,ms in((28.8,(50,57,62)),(30.4,(46,53,58)),(32.0,(48,55,60)),(33.6,(45,52,61)),(35.2,(46,53,62)),(36.0,(48,57,64))): acorde(a,1.75 if a<35 else 1.6,ms,.085,2600,.12)
for a,m_ in((28.8,62),(30.4,65),(32.0,67),(33.6,69),(35.2,70)): poe(M,coro(no(m_),1.8,.10),a,1,0,.5)
poe(M,flauta(no(81),1.4),36.0,.06,.2,.7)
# queda: a música some; a mão do samurai traz tudo de volta
poe(M,taiko(46,3.)+.8*taiko(80,3.),38.35,.80,0,.5);acorde(38.3,3.6,(38,45,53,62),.12,2600,.05);poe(M,coro(no(69),3.4,.14),38.35,1,0,.6);mel(38.5,[(0,10,0),(.5,8,1),(1.0,9,-1),(1.7,7,1)],.17)
acorde(41.3,6.4,(37,49),.085,900);poe(M,corda(no(80),5.2,3.),42.0,.022,.4,.8);acorde(47.0,4.6,(37,),.06,700)

# --- ambiente e efeitos
vento=nz(f(ru(D),[220,1100]))*(.6+.4*np.sin(t*.7))+.35*nz(f(ru(D),[1200,3800]))*(.5+.5*np.sin(t*.5+1))**2;M+=(vento*env((0,.06),(4,.07),(4.4,.13),(10.8,.14),(11.2,.05),(17.2,.05),(17.6,.10),(28.6,.09),(29,.15),(35.2,.17),(36.4,.24),(38.2,.26),(38.4,.10),(41.2,.08),(47.1,.03),(55.4,.02),(55.6,0),(58,0)))[:,None]*[1,.85]
def cinza(a,d,g):   # estalos e brasas do mundo se desfazendo
    poe(E,nz(f(ru(d),[300,2600]))*np.sin(np.pi*np.linspace(0,1,int(d*SR)))**1.3,a,g,0,.3)
    for x in a+d*G.beta(1.6,1.6,int(38*d)): q=q_(.05);poe(E,f(ru(.05),[1800,8000])*np.exp(-q*G.uniform(60,160)),x,g*.35*G.uniform(.4,1),G.uniform(-.9,.9),.25)
for a,d,g_ in((1.2,3.0,.24),(4.5,3.8,.26),(8.6,2.4,.20),(17.4,5.,.06),(28.8,6.4,.17),(47.5,3.5,.04),(54.1,1.6,.26)): cinza(a,d,g_)
def pedra(a,g=.5,p=0): q=q_(1.8);poe(E,nz(f(ru(1.8),[40,700]))*np.exp(-q*3.2)+.5*nz(f(ru(1.8),[600,3500]))*np.exp(-q*8),a,g,p,.25)
pedra(8.3,.60);pedra(9.4,.45,.3);[pedra(a,g_,p) for a,g_,p in((29.4,.26,-.5),(30.8,.30,.5),(32.2,.28,-.3),(33.5,.30,.4),(35.15,.62,0),(35.8,.40,.4))]
for a in(4.0,7.75,10.85,17.15,28.6,31.85,34.9): poe(E,sopro(.6),a,.28,G.uniform(-.4,.4),.2)
def passo_(a,g,p,c=(120,1400)): q=q_(.14);poe(E,nz(f(ru(.14),list(c)))*np.exp(-q*38)+.5*np.sin(2*np.pi*85*q)*np.exp(-q*30),a,g,p,.3)
for a in PASSOS_L: passo_(a,.13,.1)
for a in PASSOS_C: passo_(a,.20,-.15);passo_(a+.17,.14,.2)
for a in(17.9,20.0,22.4): poe(E,madeira(),a,.05,.4,.5)
poe(E,respira(1.4,0),1.0,.16,0,.2);poe(E,coracao(),24.9,.4);poe(E,coracao(),25.7,.4)
for a in(41.7,42.8,43.9,45.0,46.0,47.0): poe(E,coracao(),a,.55)
poe(E,sopro(2.0,(300,2600),.9),36.35,.34,0,.3);poe(E,f(ru(.12),[200,2600])*np.exp(-q_(.12)*40),38.35,.55,0,.1);poe(E,metal(1500,1.6),38.4,.05,.2,.7)
b=taiko(44,3.0)+.8*taiko(80,3.0);poe(E,b,53.95,.72,0,.6);poe(E,corda(no(38),2.0,.02)+.7*corda(no(39),2.0,.02),53.95,.17,0,.5);poe(E,metal(980,2.2,.3),54.0,.07,0,.9);poe(E,taiko(50,2.2),55.6,.75,0,.8);poe(E,respira(1.4,0),56.0,.10,0,.6)
# --- mistura
corte=env((0,1),(36.9,1),(37.3,.12),(38.25,.12),(38.33,1),(41.2,1),(46.9,.9),(47.6,.45),(50.9,.45),(51.6,0),(53.9,0),(53.95,1),(55.55,.6),(55.6,0),(58,0));M*=corte[:,None]
ir=np.stack([ru(2.0)*np.exp(-q_(2.0)*3.1) for _ in(0,1)],1);ir=np.stack([f(ir[:,k],[220,5200]) for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));sec=env((0,1),(58,1))
R=np.stack([fftconvolve(RV[:,k],ir[:,k])[:N] for k in(0,1)],1)*.55*sec[:,None]
co=env((0,0),(29.0,0),(29.2,1),(34.9,1),(35.1,0),(58,0));fu=(1-(.60+.17*co)*fala)[:,None];mix=V+(M*1.0*fu+E*(1-(.45+.25*co)*fala)[:,None]+R*(1-.25*fala)[:,None]);mix*=np.minimum(1,(D-t)/.5)[:,None]
mix=np.stack([f(mix[:,k],32,'highpass') for k in(0,1)],1);mix=np.tanh(mix*1.12);mix=mix/abs(mix).max()*.93;wavfile.write('p2/som.wav',SR,(mix*32767).astype(np.int16))
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1)
for n,a,b_ in(("quarto",0,4),("vila",4.5,11),("salao",11.2,17),("rua",17.5,23),("mao",24,28),("corrida",29,35),("ponte",35,41),("vazio",41.5,47),("moca",47.8,51.5),("olhos",52,55.5)):
    s=slice(int(a*SR),int(b_*SR));ag=[f(z_[s].mean(1),400,'highpass') for z_ in(V,(M*fu+E+R))];print(n,'voz',db(V[s]),'resto',db((M*fu+E+R)[s]),'| no celular: voz',db(ag[0]),'resto',db(ag[1]))

# SOFALA: relação voz/resto só enquanto alguém fala
_r=(M*fu+E*(1-(.45+.25*co)*fala)[:,None]+R*(1-.25*fala)[:,None])
for n,a in VOZ+[REI,MO]:
    x=np.abs(V[int(a*SR):int((a+7)*SR)]).mean(1);k=np.convolve(x,np.ones(2400)/2400,'same')>.012;s_=slice(int(a*SR),int(a*SR)+len(k));print('fala',n,'voz',db(V[s_][k]),'resto',db(_r[s_][k]))
