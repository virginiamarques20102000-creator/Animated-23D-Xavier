"""som.py — trilha e efeitos de "O rei que não pode acordar" (tudo por código, mais a narração)"""
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=62.4;N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR
VOZ=[("n0_0",.30),("n1_0",7.35),("n2_1",12.2),("n3_1",18.6),("n4_1",24.6),("n5_0",36.7),("n6_1",44.4),("n8_1",53.5),("n9_1",57.9)];REI=("r0",48.5)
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
for n,a in VOZ: poe(V,le(f'ia/rei/v/{n}.mp3'),a,.80,0,.05)
r=le(f'ia/rei/v/{REI[0]}.mp3');poe(V,r,REI[1],.80,0,.42);k=np.interp(np.arange(0,len(r)-1,.94),np.arange(len(r)),r);poe(V,k,REI[1]+.03,.20,.4,.5);poe(V,f(k,[1500,6000]),REI[1]+.07,.16,-.5,.7)
fala=np.zeros(N)
for n,a in VOZ+[REI]: x=le(f'ia/rei/v/{n}.mp3');i=int(a*SR);fala[i:i+len(x)]=1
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
# --- música (escala hirajoshi em ré)
no=lambda m:440*2**((m-69)/12);H=[50,52,53,57,58,62,64,65,69,70,74]
def mel(b,L,g):
    for x,k,p in L: poe(M,koto(no(H[k])),b+x,g,p*.5,.45)
mel(0,[(.05,5,0),(.6,8,-1),(1.15,7,1),(1.9,4,-1),(2.6,5,1),(3.3,3,0),(4.6,6,-1),(5.6,4,1)],.17);mel(7.1,[(0,0,0),(.7,4,1),(1.5,3,-1),(2.3,5,1)],.16);mel(12,[(.1,5,0),(1.3,7,1),(2.5,6,-1),(3.7,4,1),(4.9,3,-1)],.13)
for a,d,m in((0,7.4,38),(0,7.4,45),(6.8,5.6,34),(6.8,5.6,46),(12,6.6,38),(12,6.6,53),(18.2,6.6,33),(18.2,6.6,45),(24.2,4.0,38),(44.2,4.6,38),(44.2,4.6,50),(48.2,5.2,34),(48.2,5.2,46),(53.0,5.4,37),(53,5.4,49),(53,5.4,56)): poe(M,f(corda(no(m),d),1500,'lowpass'),a,.085,.3*(-1)**m,.3)
poe(M,flauta(no(74),2.4),9.9,.07,.2,.8);poe(M,flauta(no(69),2.0),15.8,.06,-.2,.8);poe(M,flauta(no(70),3.0),44.6,.05,.2,.9);poe(M,flauta(no(77),3.2),55.0,.055,-.2,.9)
for a,g in((0,.42),(3.95,.34),(12.0,.22),(18.3,.36),(21.95,.40),(22.6,.22),(22.9,.22),(23.2,.28),(23.5,.32),(23.75,.36),(24.0,.40),(24.25,.46),(26.2,.40)): poe(M,taiko(),a,g,0,.22)
# --- ambiente
vento=nz(f(ru(D),[220,1000]))*(.6+.4*np.sin(t*.7))+.35*nz(f(ru(D),[1200,3500]))*(.5+.5*np.sin(t*.5+1))**2;M+=(vento*env((0,.05),(7,.05),(7.6,.13),(11.6,.15),(12.2,.05),(28,.03),(36.4,.02),(44,.045),(56,.06),(58,.02),(62.4,.02)))[:,None]*[1,.85]
ch=nz(f(ru(D),[900,9000]))*.7+.3*nz(f(ru(D),[250,900]));ch*=1+.0*t;gE=env((0,0),(12,.0),(12.4,.035),(17.9,.045),(18.4,.155),(21.9,.155),(22.1,.12),(26.0,.10),(28.2,.045),(36,.035),(40.6,.03),(40.8,.0),(43.0,.0),(44.4,.03),(56.5,.03),(58.0,.0));M+=(ch*gE)[:,None]*[.9,1]
for a in np.sort(G.uniform(12.3,58,150)): 
    g=np.interp(a,t[::4800],gE[::4800]);poe(M,np.sin(2*np.pi*G.uniform(900,2300)*q_(.05))*np.exp(-q_(.05)*90),a,g*.5,G.uniform(-.8,.8),.3)
def trovao(d=3.2): q=q_(d);return nz(f(ru(d),[45,900]))*np.exp(-q*1.2)*(1+.7*np.sin(q*17))*np.minimum(1,q/.02)+.5*nz(f(ru(d),[900,4500]))*np.exp(-q*6)
poe(E,trovao(),19.05,.50,-.2,.2);poe(E,trovao(),21.98,.62,.2,.2);poe(E,trovao(2.4),24.45,.35,0,.3);poe(E,f(trovao(2.6),700,'lowpass'),33.95,.18,0,.4)
# --- cena a cena
poe(E,sopro(1.1),0,.20,-.4,.2);poe(E,sopro(.75),3.45,.30,.3,.2);poe(E,respira(2.9),4.0,.26,0,.2)
poe(E,sopro(.8),6.6,.32,-.3,.2)
for a in 9.75+1.55*np.sort(G.beta(1.6,1.2,46)): q=q_(.09);poe(E,np.sin(2*np.pi*G.uniform(260,620)*q)*np.exp(-q*55)+.4*f(ru(.09),[1500,5000])*np.exp(-q*70),a,.10,G.uniform(-.9,.9),.5)
poe(E,sopro(1.7,(200,1600),.85),9.7,.26,0,.3);poe(E,sopro(.7),11.55,.30,.4,.2)
for a in(12.5,13.55,14.6,16.3,17.4): poe(E,madeira(),a,.13,G.uniform(-.6,.6),.35)
poe(E,sopro(.55),14.1,.20,-.3);poe(E,sopro(.55),15.65,.20,.3);poe(E,sopro(.8),17.95,.32,0,.2)
for a,p in((20.05,-.5),(20.5,.4),(20.95,0)): poe(E,sopro(.45,(600,4200),.8),a-.36,.24,p);poe(E,taiko(95,.4),a,.30,p,.2);poe(E,f(ru(.12),[1200,6000])*np.exp(-q_(.12)*40),a,.05,p,.2)
poe(E,nz(metal(1750,1.5,.05))*np.linspace(.3,1,int(1.5*SR)),23.5,.10,.3,.5);poe(E,sopro(.6),24.0,.30,-.3);poe(E,nz(f(ru(.55),[2500,9000]))*np.linspace(0,1,int(.55*SR))**2,25.3,.16,0,.3);poe(E,metal(2300,1.8),25.85,.10,0,.6)
# luta: quase silêncio — coração, pano, respiração presa
x=27.6;p=.98
while x<36.3: poe(E,coracao(),x,.62,0,.05);x+=p;p=max(.60,p*.94)
for a,g in((28.9,.10),(29.75,.10),(30.5,.10),(31.5,.12),(32.5,.12),(33.1,.10),(34.2,.12)): poe(E,sopro(.34,(900,5200),.55),a-.18,g,G.uniform(-.7,.7),.2)
poe(E,sopro(1.3,(300,2200),.8),35.2,.12,0,.4);poe(E,taiko(70,.5),36.45,.10,0,.5)
# espada caindo em câmera lenta: zumbido que desce; mão segura: tudo corta
q=q_(2.35);z=np.cumsum(1500*2**(-q*.42))/SR;zu=(np.sin(2*np.pi*z)+.5*np.sin(2*np.pi*z*1.5)+.3*np.sin(2*np.pi*z*2.31))*(.55+.45*np.sin(2*np.pi*2.6*q))*np.minimum(1,q/.25)*(.35+.65*q/2.35);poe(E,zu,38.38,.10,0,.35);poe(E,f(corda(no(26),2.35,2.0),[60,900]),38.38,.28)
for a in(38.6,39.55,40.3): poe(E,f(coracao(),[40,1200]),a,.5)
poe(E,f(ru(.09),[250,2600])*np.exp(-q_(.09)*45),40.73,.42,0,.02);poe(E,metal(2650,.35)*np.exp(-q_(.35)*14),40.73,.10)
poe(E,coracao(),42.0,.42);poe(E,nz(np.sin(2*np.pi*(1300*q_(.12)+500*q_(.12)**2*6)))*np.exp(-q_(.12)*38),43.15,.20,.2,.9)
poe(E,sopro(1.5,(400,2600),.25),44.45,.20,0,.2);poe(E,sopro(.6),45.7,.20,.3);poe(E,respira(2.4),46.7,.24,0,.25);poe(E,respira(2.6),52.0,.16,.3,.4)
poe(E,sopro(.6),50.75,.24,-.3);poe(E,coracao(),51.2,.5);poe(E,coracao(),52.1,.55);poe(E,sopro(.6),52.75,.26,.2)
for a in 55.2+2.4*G.beta(1.8,1.1,80): poe(E,np.sin(2*np.pi*G.choice([1865,2093,2349,2794,3136,3520,4186])*q_(.7))*np.exp(-q_(.7)*8),a,.014,G.uniform(-1,1),.9)
poe(E,sopro(2.3,(700,6500),.8),55.4,.20,0,.4);poe(E,sopro(1.5,(150,1500),.95),57.15,.22,0,.3)
b=taiko(46,3.2)+.8*taiko(82,3.2);poe(E,b,58.55,.62,0,.6);poe(E,corda(no(38),2.4,.02)+.7*corda(no(39),2.4,.02),58.55,.17,0,.5);poe(E,metal(980,2.6,.3),58.6,.07,0,.9)
poe(E,taiko(50,2.4),60.45,.70,0,.7);poe(E,respira(1.6,0),60.75,.10,0,.6)
# --- mistura
corte=env((0,1),(28.0,1),(28.7,.35),(36.3,.35),(36.6,.8),(40.72,.8),(40.74,0),(43.0,0),(44.3,1),(58.3,1),(58.5,.6),(60.4,.4),(60.5,.0),(62.4,0));M*=corte[:,None]
ir=np.stack([ru(2.0)*np.exp(-q_(2.0)*3.1) for _ in(0,1)],1);ir=np.stack([f(ir[:,k],[220,5200]) for k in(0,1)],1);ir/=np.sqrt((ir**2).sum(0));sec=env((0,1),(40.72,1),(40.75,.12),(42.9,.12),(43.1,1),(62.4,1))
R=np.stack([fftconvolve(RV[:,k],ir[:,k])[:N] for k in(0,1)],1)*.55*sec[:,None]
fu=(1-.45*fala)[:,None];mix=V+(M*1.0*fu+E*(1-.22*fala)[:,None]+R*(1-.25*fala)[:,None]);mix*=np.minimum(1,(D-t)/.5)[:,None]
mix=np.stack([f(mix[:,k],32,'highpass') for k in(0,1)],1);mix=np.tanh(mix*1.12);mix=mix/abs(mix).max()*.93;wavfile.write('ia/rei/som.wav',SR,(mix*32767).astype(np.int16))
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1)
for n,a,b_ in(("corredor",0,7),("vila",7,12),("porta",12,18),("telhado",18,24),("luta",28.5,36),("espada",38.4,40.7),("silencio",40.9,42),("rei",48.5,52.8),("mao",53,57),("olho",58.5,60.4)):
    s=slice(int(a*SR),int(b_*SR));ag=[f(z_[s].mean(1),400,'highpass') for z_ in(V,(M*fu+E+R))];print(n,'voz',db(V[s]),'resto',db((M*fu+E+R)[s]),'| no celular: voz',db(ag[0]),'resto',db(ag[1]))
