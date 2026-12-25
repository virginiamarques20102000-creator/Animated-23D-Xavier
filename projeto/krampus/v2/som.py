"""som.py — trilha de suspense (Kevin MacLeod, CC BY) + efeitos gravados (CC0) + vozes"""
import numpy as np,subprocess,sys
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
B='/tmp/claude-0/s/651813703852/scratchpad/k25/';S=B+'sfx/';SR=48000;D=98.;N=int(SR*D);G=np.random.default_rng(3);t=np.arange(N)/SR
VOZ=dict(n0_1=.8,n1_0=8.7,n2_0=11.3,n3_0=20.3,s0_0=25.0,n4_0=27.8,n5_1=33.5,s1_0=40.2,n6_0=44.0,n7_1=48.2,n8_1=51.5,s2_0=60.6,n9_4=66.3,k0_0=70.4,g0_0=76.0,n10_0=79.7,n11_0=86.4,n12_1=91.0,s3_1=93.6)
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
    w=n[0];x=le(B+f'v/{n}.mp3',1,'rubberband=pitch=0.76' if w=='k' else None);x=f(x,70,'highpass')
    if w=='n': x=x+.35*f(x,[70,190])+.18*f(x,[2500,6500]);al,rv=.175,.05
    if w=='s':   # sussurro para si mesmo: baixo, perto, tremendo
        q=np.arange(len(x))/SR;L=np.sin(2*np.pi*6.3*q+.8*np.sin(q*2.1))+.35*np.sin(2*np.pi*9.1*q);x=np.interp(np.arange(len(x))+SR*.00085*L,np.arange(len(x)),x)*(1-.30*(.5+.5*L/1.35));x=f(x,110,'highpass')+.45*f(x,[2800,8500]);al,rv=.092,.07
    if w=='k': g=f(np.interp(np.arange(0,len(x))*.5,np.arange(len(x)),x)*0+x,[60,220]);q=np.arange(len(x))/SR;x=x*(1+.35*np.sin(2*np.pi*31*q))+.8*g;x=np.tanh(x/abs(x).max()*3.2);al,rv=.20,.28
    if w=='g': al,rv=.17,.26
    if n=='n8_1': al=.27
    if n=='n9_4': al=.20
    x=x*al/rms(x);x=np.tanh(x*1.25)/1.25;poe(V,x,a,1.,0,rv);i=int(a*SR);fala[i:i+len(x)]=1
    if w=='k': o=le(B+f'v/{n}.mp3',1,'rubberband=pitch=0.5');poe(V,f(np.tanh(o/abs(o).max()*3),900,'lowpass')*.10,a+.02,1.,0,.3)
k=int(.2*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
# ---- música
def mus(p,ss,a,b,g,fi=1.2,fo=1.2,lp=None):
    x=le(S+f'mk_{p}.mp3',2,None,ss,b-a);r=np.sqrt((x**2).mean())+1e-6;x=x*(.10/r);x=np.tanh(x*1.2)/1.2;x=f(x,lp,'lowpass') if lp else x;n=len(x);e=np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n/SR-np.arange(n)/SR)/fo);i=int(a*SR);n=min(n,N-i);M[i:i+n]+=(x*e[:,None]*g)[:n]
mus('UnseenHorrors',14,0,8.1,.85,.4,.10);mus('DarkestChild',2,8.3,20.4,.60,.8,1.2);mus('GatheringDarkness',30,20.0,40.4,.80,1.5,1.5);mus('Ossuary6Air',100,27.6,48.6,.60,2.,.12)
mus('NightmareMachine',28,51.3,59.2,1.15,.05,1.0);mus('UnseenHorrors',60,58.6,75.4,.95,1.5,.5);mus('DayofChaos',148,75.0,78.7,1.05,.05,.15);mus('GrimIdol',8,80.2,97.0,.80,1.5,.3)
def drone(a,b,fq,g):
    q=q_(b-a);x=sum(np.sin(2*np.pi*fq*r*q+3*np.sin(q*.31*r))/r for r in(1,1.498,2.01,2.99));poe(M,x*np.minimum(1,q/2)*np.minimum(1,(b-a-q)/1.),a,g,0,.2)
drone(0,8,41,.05);drone(20,48.6,38,.055);drone(58.8,75.4,36.7,.05);drone(80,96.4,41,.05)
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
# gancho
for a in(.25,): sino(a,.55)
cora(1.4,6.8,70,130,.34);poe(E,s('horror-breathing/horrorbreathing.wav',1.,3.),1.6,.10,0,.1);ranger(4.5,.16,2,.3);baque(4.55,.4);poe(E,s(H2,.8),5.95,.16,0,.3);poe(E,s(CR+'monster_03.ogg',.7),6.2,.25,0,.3);susto(7.0,.9);zum(6.95,.25)
# flashback
q=q_(12);v_=f(G.normal(0,1,len(q)),[200,700])*(.6+.4*np.sin(q*.9))*np.minimum(1,q/.5)*np.minimum(1,(12-q)/1.);poe(E,v_,8.05,.10,0,.1);[poe(E,np.sin(2*np.pi*fr*q_(.5))*np.exp(-q_(.5)*9),11.25+i*.21,.045,.5*np.sin(i*2),.4) for i,fr in enumerate([2093,2637,2093,3136,2637,2093,1760,2093]*2)];zum(9.75,.12);zum(11.2,.16);zum(13.1,.12)
poe(E,s(A1+'paper_02.ogg'),13.3,.16,.3,.1);poe(E,s(A1+'paper_03.ogg'),14.0,.14,-.3,.1);baque(14.85,.38);poe(E,s(A1+'wooden_02.ogg'),15.6,.22,.2,.2);poe(E,s(MW+'wood_misc_05.ogg'),15.95,.18,.1,.2);zum(16.5,.2);[passo(16.6+i*.294,.15,i) for i in range(6)];poe(E,s(CR+'troll_01.ogg',.95,1.2),18.6,.07,0,.15)
# meia-noite
for i in range(5): poe(E,f(G.normal(0,1,1400),[1800,5000])*np.exp(-np.arange(1400)/180)*3,20.1+i*.42,.09,.1*(-1)**i,.3)
baque(20.72,.45);sino(22.15,.62,.9);zum(22.2,.12);cora(22.6,30.4,62,96,.30);sino(24.55,.42,.9);ranger(26.7,.24,1,.2,.62);ranger(27.2,.14,3,.3,.7);poe(E,s('ghost-breath/'+GB,.8) if (GB:=next((p.name for p in __import__('pathlib').Path(S+'ghost-breath').iterdir()),None)) else q_(.1)*0,27.3,.12,0,.5)
poe(E,s(A1+'glass_03.ogg'),28.15,.34,-.2,.3);poe(E,s(H1,.9),28.17,.26,0,.3);poe(E,s('horror-breathing/horrorbreathing.wav',1.,3.6),29.1,.13,0,.1);sobe(29.0,29.95,.10);poe(E,s(H2),29.92,.26,0,.3);zum(30.75,.12)
poe(E,s(CR+'nose.ogg',.7),31.0,.10,0,.2);[passo(33.35+i*.07,.10,i,1.25) for i in range(9)];poe(E,s(CR+'burble_01.ogg',.6),32.6,.12,.4,.3)
[wet(33.4+i*.26,.10,i%3,.9,.2*(-1)**i,.4) for i in range(7)];cora(33.4,38.6,80,150,.34);[poe(E,s(MW+'wood_misc_05.ogg',1.3),35.6+i*.24,.07,.3*(-1)**i,.4) for i in range(7)];ranger(37.3,.16,2,0,.6)
susto(38.78,1.05);sino(40.0,.16,.9)
# parado
cora(39.8,49.2,72,150,.36);poe(E,s('horror-breathing/horrorbreathing.wav',1.08,4.),40.0,.09,0,.05);poe(E,s('16-monster-growls/monster.12.ogg',.7),41.2,.16,.3,.35);poe(E,s('horror-breathing/horrorbreathing.wav',.62,4.),42.6,.17,.4,.25)
for i in range(4): poe(E,s(CR+'nose.ogg',.75),44.2+i*.42,.12,.4,.1)
wet(46.05,.30,3,.7,.2);poe(E,s(CR+'eat_02.ogg',.6),46.7,.14,.3,.2)
M[int(48.5*SR):int(49.68*SR)]*=.12
q=q_(.9);tel=(np.sin(2*np.pi*1318*q)*(np.floor(q*8)%2)+np.sin(2*np.pi*1047*q)*(1-np.floor(q*8)%2))*(q<.8)
for a in(49.7,50.75): poe(E,np.tanh(tel*2)*.5,a,.26,.1,.35);poe(E,f(np.sign(np.sin(2*np.pi*75*q)),[60,900])*(q<.55),a,.12,.1,.1)
sobe(49.9,50.85,.16);susto(50.86,1.15)
# corrida
[passo(51.5+i*.185,.30,i,1.1) for i in range(28)];[baque(52.8+i*.345,.20,60) for i in range(11)];[poe(E,s(MW+f'wood_hit_0{i%5+1}.ogg',.8),52.8+i*.172,.10,.4*(-1)**i,.25) for i in range(22)];poe(E,s('breathing-tired/breathing_tired.wav',1.1,4.),51.8,.13,0,.05);zum(51.5,.28);zum(52.8,.28);zum(53.8,.28);zum(54.8,.3);zum(55.75,.28)
poe(E,s(RO,.95),52.9,.34,0,.35);poe(E,s(CR+'roar_02.ogg',.7),54.0,.30,-.2,.35);sobe(55.0,56.5,.14);poe(E,s(RO,.8),55.8,.46,0,.2)
poe(E,s(A1+'slam_03.ogg',.8),56.55,.75,0,.4);baque(56.55,.6)
for a in(57.0,57.55,58.1): poe(E,s(MW+'wood_slam_02.ogg',.75),a,.62,0,.35);baque(a,.5,52)
poe(E,s(MW+'wood_breaking_01.ogg',.9),58.12,.32,0,.3);poe(E,s(CR+'monster_05.ogg',.6),58.4,.2,0,.4)
# banheiro
q=q_(17);poe(E,(np.sin(2*np.pi*120*q)+.4*np.sin(2*np.pi*240*q)+.2*np.sin(2*np.pi*3600*q)*.3)*(.6+.4*(np.sin(q*31)+np.sin(q*7.3)>-1.25))*np.minimum(1,(17-q)),58.7,.018,0,.1)
for a in(59.4,61.9,64.4,69.0): qq=q_(.25);poe(E,np.sin(2*np.pi*(900*qq+260*qq**2*4))*np.exp(-qq*26),a,.11,.4,.8)
cora(59.0,72.3,86,140,.30);poe(E,s('horror-breathing/horrorbreathing.wav',1.1,3.),58.9,.10,0,.05)
for a,g in((62.8,.20),(63.4,.24),(63.95,.20),(66.25,.26),(66.85,.15),(68.95,.20)): wet(a,g,int(a*7),.75,.2*np.sin(a*9));poe(E,f(G.normal(0,1,9000),[700,3500])*np.sin(np.linspace(0,np.pi,9000))*2.,a+.05,.05,0,.1)
sobe(68.6,69.62,.13);poe(E,s(H2),69.62,.36,0,.3);poe(E,s(H1),69.64,.42,0,.3);baque(69.63,.5);poe(E,s('horror-breathing/horrorbreathing.wav',.6,4.),70.0,.14,0,.2);poe(E,s(CR+'monster_01.ogg',.6),73.4,.10,0,.3)
susto(75.15,1.1);poe(E,s('horror-scream1/scream_horror1.mp3',1.,2.2),76.1,.12,0,.45);zum(75.95,.3);[poe(E,s(MW+f'wood_hit_0{i%5+1}.ogg',.7),76.0+i*.21,.14,.3*(-1)**i,.25) for i in range(7)]
poe(E,f(G.normal(0,1,int(1.4*SR)),[150,1600])*np.linspace(0,1,int(1.4*SR))**2*2.6,77.2,.22,0,.1);poe(E,s(A1+'slam_05.ogg',.6),78.62,.6,0,.5);baque(78.62,.7,38)
# dentro do saco
cora(79.3,82.3,58,58,.32);poe(E,s('horror-breathing/horrorbreathing.wav',.8,4.),79.0,.12,0,.4)
for i in range(18): poe(E,s(CR+'breath.ogg',.6+.03*i),80.5+i*.10,.035,np.sin(i*2.4)*.8,.5)
poe(E,s(A1+'switch_01.ogg'),82.4,.24,0,.4);poe(E,s(H1,.8),82.42,.34,0,.4);baque(82.42,.4)
q=q_(4.);poe(E,sum(np.sin(2*np.pi*fr*q+np.sin(q*4.5+i))*np.exp(-((i-2)/3)**2) for i,fr in enumerate((110,131,147,175,196)))*np.sin(np.pi*q/4),82.4,.05,0,.7);sobe(84.6,85.25,.08);poe(E,s(H2,.9),85.25,.18,0,.4)
q=q_(5.5);poe(E,f(G.normal(0,1,len(q)),[250,900])*(.6+.4*np.sin(q*1.3))*np.minimum(1,q/.6)*np.minimum(1,(5.5-q)/1.),85.9,.14,0,.1);[poe(E,s(A1+f'bell_0{i%3+1}.ogg',.7),86.3+i*.55,.10,.3*(-1)**i,.4) for i in range(4)];poe(E,s(CR+'howl.ogg',.7),86.7,.10,.3,.7);baque(88.5,.35);wet(88.6,.22,4,.65);poe(E,s(H1,.9),89.65,.24,0,.3)
ranger(90.8,.26,1,.2,.6);[passo(91.6+i*.42,.17,i,.65) for i in range(4)];cora(92.6,96.3,56,50,.32);poe(E,s('horror-breathing/horrorbreathing.wav',.7,3.4),93.2,.10,0,.1)
M[int(95.9*SR):int(96.42*SR)]*=.1;susto(96.47,1.2)
# ---- mistura
ir=G.normal(0,1,(int(2.4*SR),2))*np.exp(-q_(2.4)*2.6)[:,None];ir=f(f(ir,5200,'lowpass'),160,'highpass');ir/=np.sqrt((ir**2).sum(0));RV=np.stack([fftconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
du=(1-.50*fala)[:,None];de=(1-.30*fala)[:,None];sw=(1-.28*np.interp(t,[0,24.8,24.9,27.4,27.6,40.0,40.1,43.6,43.8,60.4,60.6,66,66.2,93.4,93.6,95.8,96.3],[0,0,1,1,0,0,1,1,0,0,1,1,0,0,1,1,0]))[:,None]
X=M*1.05*du*sw+E*.95*de*sw+V*1.35+RV*.42*de;X=f(X,28,'highpass')
if '-v' in sys.argv: [print(n,round(20*np.log10(np.sqrt((V[int(a*SR):int((a+2)*SR)]**2).mean())/np.sqrt(((X-V*1.35)[int(a*SR):int((a+2)*SR)]**2).mean())/1*1.35),1)) for n,a in VOZ.items()]
e=np.sqrt(np.convolve((X**2).mean(1),np.ones(4800)/4800,'same'));X*=np.minimum(1,(.26/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;c_=int((D-97.35-.05)*SR);X[int(97.45*SR):]*=np.linspace(1,0,N-int(97.45*SR))[:,None]**2
wavfile.write(B+'som.wav',SR,(np.clip(X,-1,1)*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
