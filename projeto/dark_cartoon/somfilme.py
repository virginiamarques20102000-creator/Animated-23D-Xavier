"""som3.py — trilha e efeitos de "O Exu veio cobrar" (tudo por código, mais as vozes)"""
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve,lfilter
from scipy.io import wavfile
GF=1.;SR=48000;D=118.2;N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR
import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/p6');from roteiro import VOZ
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
TIPO=dict(N=(None,1.,.05),E=('rubberband=pitch=0.90',1.08,.22),H=(None,1.,.20),R=(None,1.,.14),C=(None,.95,.10))
for n,w,a in VOZ:
    af,g_,rv=TIPO[w];x=vz(f'p6/v/{n}.mp3',af)
    if w=='E': x=x+.30*f(x,[60,170])*1.6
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
# ---- 1 abertura: três batidas na porta
for a,g in((.28,.60),(.68,.66),(1.08,.80)): batida(a,g)
poe(E,madeira(),1.38,.11,.2,.5);poe(E,metal(900,.5,.02),1.45,.05,.2,.5)
grave(1.15,5.0,(27,33),.13,300);poe(M,coro(no(45),3.6,.10),1.9,1,0,.8)
for a in(2.2,2.9,3.6): poe(E,coracao(),a,.42)
trovao(4.18,.55);trovao(5.08,.35);impacto(4.2,.55);poe(E,ri(1.),4.7,.10)
# ele ficou rico: samba-funk de luxo em 2 s
def baile(a,b,g=1.,tom=0):
    bt=.436/2*2;n=0
    while a+n*bt/2<b:
        u=a+n*bt/2;k=n%8
        if k in(0,3,4): poe(M,taiko(56,.5),u,.42*g,0,.05)
        if k%2==1 or k==6: poe(M,f(ru(.06),[5000,12000])*np.exp(-q_(.06)*60),u,.06*g,.3)
        if k in(2,6): poe(M,nz(f(ru(.18),[900,6000]))*np.exp(-q_(.18)*24),u,.12*g,-.1,.2)
        poe(M,koto(no((45,45,57,45,48,48,60,50)[k]+tom),.5),u,.20*g,-.2,.1)
        if k in(1,4,7): 
            for m_ in((57,60,64) if (n//8)%2==0 else (55,59,62)): poe(M,corda(no(m_+tom),.20,.01)*np.exp(-q_(.20)*9),u,.055*g,.35,.2)
        if k in(0,3,6) : poe(M,caixinha((76,79,81,83,81,79,76,74)[(n//2)%8]+tom,.8),u,.05*g,-.4,.4)
        n+=1
baile(5.75,7.95,.85);poe(E,sopro(.5),5.5,.30,0,.3)
impacto(8.02,.5);poe(E,sopro(.5),7.75,.35);impacto(8.35,.7,38);trovao(8.36,.35);grave(8.0,3.7,(33,39,45),.12,600);poe(M,coro(no(51),3.,.10),8.3,1,.2,.7)
for a in(9.9,10.5,11.05): poe(E,coracao(),a,.5)
poe(E,sopro(.9),11.0,.28,0,.4)
# ---- 2 a vida antes: caixinha triste
grave(11.7,8.3,(45,52,57),.055,900);canta(12.0,.075,.62,-2,9);
z_=np.sin(2*np.pi*60*q_(8.2))+.4*np.sin(2*np.pi*120*q_(8.2));poe(E,z_*np.minimum(1,q_(8.2)/.5)*np.minimum(1,(8.2-q_(8.2))/.5),11.7,.012)
for a,g in((17.46,.45),(17.74,.48),(18.02,.52),(18.30,.58),(18.72,.42),(19.02,.46)): batida(a,g,.2)
poe(E,coracao(),19.4,.4)
grave(20.1,5.2,(41,48,53,57),.055,1000);canta(20.4,.085,.66,-4,8);poe(M,flauta(no(69),2.2,.05),22.6,1,.3,.8)
for a in(20.6,21.5): q=q_(.35);poe(E,nz(f(ru(.35),[500,2400]))*np.sin(np.pi*q/.35)**2,a,.035,-.1,.3)
# ---- 3 bêbado na encruzilhada
grave(25.2,9.0,(33,40,45),.09,600);toque(25.4,31.0,.52,.08,.20,.6)
for a in(25.9,26.35,26.8,27.2): gole(a)
gole(29.55);gole(29.85)
for k in range(7): passo(27.85+.41*k,.24,(-1)**k*.25,(180,2600))
q=q_(.3);batida(31.45,.42,0,(60,700));poe(E,f(ru(.3),[200,2200])*np.exp(-q*14),31.45,.2)
trovao(33.3,.45,.3)
for a in(34.35,34.75,35.05,35.25,35.45,35.6,35.7): poe(E,sopro(.25,(700,5000),.2),a-.03,.18,G.uniform(-.6,.6),.3);poe(M,ataba(82,.6),a,.24,0,.3)
trovao(35.72,.5);impacto(35.75,.6);poe(M,coro(no(45),4.,.13),35.8,1,-.1,.8);poe(M,coro(no(52),3.4,.09),37.,1,.2,.8)
# ---- 4 ele chega e propõe
toque(36.2,47.4,.46,.16,.30,.4);grave(36.2,11.4,(33,39,45),.10,600)
impacto(36.3,.75,36);trovao(36.32,.45);poe(E,sopro(1.3,(200,3000),.5),36.25,.42,0,.4);poe(E,ri(1.1),37.35,.12,0,.3)
for k in range(2): passo(38.56+.56*k,.24+.04*k,(-1)**k*.12,(120,1600));poe(E,batidinha:=f(ru(.05),[900,4000])*np.exp(-q_(.05)*90),38.8+.56*k,.10,-.2,.3)
poe(M,corda(no(69),5.,3.),41.,.018,.4,.8);poe(E,sopro(1.,(300,2600),.8),45.4,.16,0,.3)
# o som some enquanto ele fala: só um apito e o coração
poe(E,np.sin(2*np.pi*5200*q_(2.2))*np.minimum(1,q_(2.2)/.2)*np.minimum(1,(2.2-q_(2.2))/.3),48.7,.010)
for a in(48.9,49.5): poe(E,coracao(),a,.5)
impacto(50.6,.8,38);trovao(50.62,.5);poe(M,coro(no(46),2.2,.14),50.6,1,0,.7);poe(E,ri(1.6),51.3,.22,0,.3)
# ---- 5 vida nova
acorde(52.9,3.4,(57,64,69,73),.075,2600,.15);acorde(55.6,3.0,(55,62,67,71),.075,2600,.15);poe(M,metal(1600,3.),52.95,.07,0,.6)
for k,m_ in enumerate((69,73,76,81,76,73,76,81,83,81,79,76)): poe(M,koto(no(m_),1.8),53.2+.42*k,.15,(-1)**k*.4,.4)
for a in(53.4,54.3,55.1): poe(E,np.sin(2*np.pi*np.cumsum(2900+700*np.sin(np.arange(int(.22*SR))/SR*90))/SR)*np.sin(np.pi*np.linspace(0,1,int(.22*SR))),a,.018,.5,.4)
poe(E,sopro(.5),58.15,.34);q=q_(1.6);poe(E,nz(np.sign(np.sin(2*np.pi*np.cumsum(38+34*np.sin(np.pi*q/1.6))/SR))+.5*f(ru(1.6),[60,300]))*np.sin(np.pi*q/1.6)**.7*.6,58.5,.17,0,.1);poe(E,metal(660,.25)+metal(830,.25),58.85,.05,.2,.3)
baile(58.5,71.85,.85)
for a in(60.1,62.95): poe(E,sopro(.4),a-.25,.28,0,.2)
vidro(60.9);vidro(62.);q=q_(.3);poe(E,f(ru(.3),[300,5000])*np.exp(-q*22)+np.sin(2*np.pi*(420*q-500*q*q))*np.exp(-q*25),60.35,.20,.3,.3)
for _ in range(16): q=q_(.05);poe(E,f(ru(.05),[1800,8000])*np.exp(-q*90),63+G.uniform(0,2.6),.05,G.uniform(-.7,.7),.2)
# telefone vibrando
for k in range(3):
    q=q_(.72);poe(E,nz(np.sign(np.sin(2*np.pi*155*q))*.5+np.sin(2*np.pi*310*q))*np.minimum(1,q/.02)*np.minimum(1,(.72-q)/.03),65.85+1.6*k,.055,.1,.1)
q=q_(.12);poe(E,f(ru(.12),[500,4000])*np.exp(-q*45)+np.sin(2*np.pi*170*q)*np.exp(-q*30),69.85,.30,0,.15);poe(M,flauta(no(69),2.,.05),68.,1,.3,.8)
# ---- 6 a música para (desacelera como um disco)
grave(72.6,4.0,(27,33),.14,300);poe(M,corda(no(81),3.4,1.),72.7,.014,.2,.9);poe(E,coracao(),73.1,.5);poe(E,coracao(),73.6,.5)
impacto(74.02,.8,38);susto(74.02,.13);poe(E,sopro(.4),75.2,.28,.4,.5);poe(M,coro(no(45),1.8,.12),74.1,1,0,.8)
# ---- 7 passos, charuto, batidas
grave(76.4,8.8,(27,33,39),.10,320)
for a in(76.65,77.35,78.05,78.75): poe(E,ataba(60,.9,.6)+.7*f(ru(.9),[150,900])*np.exp(-q_(.9)*20),a,.40,0,.7);poe(E,f(ru(.25),[3000,9000])*np.exp(-q_(.25)*22),a+.02,.05,0,.4)
for k in range(5): passo(77.0+.70*k,.18+.03*k,.5-.1*k,(100,1200))
poe(E,sopro(1.5,(900,5200),.7),79.7,.13,-.4,.3);poe(E,respira(1.6,.2),80.6,.07,0,.2)
for k in range(5): poe(E,coracao(),79.6+.62*k,.32+.05*k)
for a,g in((84.20,.75),(84.53,.80),(84.86,.95)): batida(a,g,0)
# ---- 8 a cobrança: atabaque cheio
impacto(85.2,.75);toque(85.2,91.4,.38,.30,.42,.3,1);grave(85.2,9.,(33,39,45),.10,500);poe(M,coro(no(57),3.,.12),85.3,1,-.2,.6);poe(M,coro(no(63),2.6,.12),88.2,1,.2,.6)
for k in range(9): passo(85.35+.235*k,.24,(-1)**k*.2,(180,2400))
for _ in range(14): q=q_(.05);poe(E,f(ru(.05),[1800,8000])*np.exp(-q*90),87.4+G.uniform(0,1.8),.05,G.uniform(-.7,.7),.2)
for k in range(4): passo(89.3+.62*k,.28,(-1)**k*.1,(90,1100))
toque(91.6,94.0,.36,.34,.48,.3,1);poe(M,coro(no(64),2.4,.13),91.6,1,0,.6);poe(E,respira(1.,.1),91.65,.08)
poe(M,corda(no(28),3.,.6),94.1,.14,0,.3);poe(E,coracao(),94.35,.5)
impacto(96.62,.75,38);poe(E,ri(.5),96.1,.12);grave(96.7,3.5,(33,40),.08,500);impacto(99.5,.7,38);trovao(99.52,.4)
poe(M,sum(corda(no(m_),2.0,.6) for m_ in(57,58,63,69)),100.2,.10,0,.6);poe(E,coracao(),100.4,.55);poe(E,coracao(),101.0,.6)
# ---- 9 a única casa: chuva e a caixinha volta
grave(102.0,4.2,(41,48,53,57),.085,1200);toque(102.0,105.6,.36,.20,.30,.3);poe(M,flauta(no(72),1.8,.06),102.4,1,-.2,.7);poe(M,flauta(no(69),1.8,.06),104.1,1,-.2,.7)
for k in range(14): passo(102.1+.265*k,.26,(-1)**k*.2,(300,4200))
trovao(103.5,.45,-.3);poe(E,madeira(),105.95,.13,.2,.4)
canta(106.2,.085,.62,-2,8);grave(105.9,5.8,(45,52,57,60),.05,1000)
poe(M,sum(corda(no(m_),3.,1.) for m_ in(45,52,57,60)),109.2,.07,0,.6)
# ---- 10 fim
grave(111.6,5.6,(33,40,45,48),.09,700);toque(111.8,116.6,.52,.16,.05,.6);poe(M,coro(no(57),4.4,.10),111.8,1,0,.8);canta(114.6,.06,.62,-2,5)
for k in range(5): passo(112.0+.72*k,.16-.025*k,(-1)**k*.1,(120,1500))
poe(E,sopro(.5,(900,6000),.2),116.98,.26,-.4,.4);impacto(117.05,.45,36)
for a in(3.15,5.05,9.8,33.45,44.05,73.05,84.32,90.35,95.2,115.2): poe(E,sopro(.28,(700,6000),.15),a-.12,.22,0,.2);poe(M,taiko(44,1.2),a,.30,0,.3)
for a in(13.8,22.4,42.7,46.0,54.3,67.7,69.2,93.0,98.2,104.0): poe(E,sopro(.3,(500,5000),.2),a-.15,.15,0,.2)
# ---- ambiente
vento=nz(f(ru(D),[180,900]))*(.6+.4*np.sin(t*.7))+.3*nz(f(ru(D),[1200,3600]))*(.5+.5*np.sin(t*.5+1))**2
M+=(vento*env((0,.05),(5.6,.05),(5.8,0),(8,.08),(11.5,.06),(11.8,.02),(25,.02),(25.4,.13),(47.4,.12),(48.6,.0),(50.4,.0),(50.7,.12),(52.8,.0),(72.4,0),(74,.05),(85,.06),(94,.04),(96.6,.10),(101.9,.05),(111.4,.03),(111.8,.14),(117.4,.10),(118.2,0)))[:,None]*[1,.85]
ch=nz(f(ru(D),[700,7000]))*.6+nz(f(ru(D),[250,900]))*.4;M+=np.stack([ch,np.roll(ch,997)],1)*env((0,0),(11.6,0),(12,.035),(25,.035),(25.3,0),(101.9,0),(102.05,.14),(105.8,.14),(106.1,.075),(109.2,.075),(109.4,.14),(111.4,.13),(111.8,0),(118.2,0))[:,None]
gr=nz(f(np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*17*t)>.2)*(np.sin(2*np.pi*1.1*t)>-.2),[3500,5200]));M+=(gr*env((0,0),(25.2,0),(26,.010),(33,.010),(34,.0),(118.2,0)))[:,None]*[.4,1]
def cre(a,b,n):
    for x in G.uniform(a,b,int((b-a)*n)): q=q_(.03);poe(E,f(ru(.03),[2500,9000])*np.exp(-q*150),x,.045,G.uniform(-.8,.8),.2)
cre(34.3,47.5,4);cre(111.6,117,3)
# disco parando: a música do baile desacelera de 71.6 a 72.55
i0,i1=int(71.75*SR),int(72.6*SR);n=i1-i0;p=np.linspace(0,1,n);pos=i0+np.cumsum((1-p)**1.2)
for k in(0,1): M[i0:i1,k]=np.interp(pos,np.arange(N),M[:,k])*(1-p**3)
# --- mistura
corte=env((0,1),(48.5,1),(48.75,.05),(50.35,.05),(50.45,1),(52.75,1),(52.88,1),(65.7,1),(66.0,.38),(71.0,.38),(71.2,.9),(72.55,1),(84.05,1),(84.18,.25),(85.1,.25),(85.19,1),(94.05,1),(94.12,1),(118.2,1));M*=corte[:,None]
ir=np.stack([ru(2.2)*np.exp(-q_(2.2)*2.8) for _ in(0,1)],1);ir=np.stack([f(ir[:,k],[220,5200]) for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));R=np.stack([fftconvolve(RV[:,k],ir[:,k])[:N] for k in(0,1)],1)*.55
B_=(M*.92*(1-.66*fala)[:,None]+E*(1-.50*fala)[:,None]+R*(1-.40*fala)[:,None])*1.6;V*=1.05;mix=.78*(V+B_)*np.minimum(1,(D-t)/.5)[:,None];mix=np.stack([f(mix[:,k],32,'highpass') for k in(0,1)],1);mix=.96*np.tanh(mix*1.12);wavfile.write('d8/som.wav',SR,(mix*32767).astype(np.int16))
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1)
for n,a,l in S_:
    s=slice(int(a*SR),int(a*SR)+l);x=np.abs(V[s]).mean(1);k=np.convolve(x,np.ones(2400)/2400,'same')>.03;print(n,'voz',db(V[s][k]),'dif',round(db(V[s][k])-db(B_[s][k]),1),end=' | ')
print();print([db(mix[a*SR:(a+3)*SR]) for a in range(0,117,3)])
