"""som.py — CRUSH IMORTAL: música cômica contínua, efeitos de desenho, risadas da turma e vozes"""
import numpy as np,subprocess,sys,json
from math import sin as math_sin
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
B='/caminho/do/projeto/nv/k41/';S='/caminho/do/projeto/nv/k25/sfx/';SR=48000
Q=json.load(open(B+'tempo.json'));C=Q['C'];FIM=Q['FIM'];D=round(FIM+.1,2);N=int(SR*D);G=np.random.default_rng(3);MAPA=[0]
# ferramentas de som já prontas (poe, s, baque, zum, passo, pano, papel, ding, sino, cristal…)
src=open(B+'../k37/som.py').read();i=src.index('def f(x,c,tp');j=src.index('# ---- vozes');k=src.index('def drone(');l=src.index('[zum(a,.06');SUS1=0
exec(src[i:j]);exec('\n'.join(x for x in src[k:l].split('\n') if not x.startswith('END=')))
m=src.index('def cristal(');exec(src[m:src.index(chr(10),m)])
q=None
fala=np.zeros(N)
for n,a,tp,af in Q['V']:
    x=f(le(B+f'v/{n}.mp3',1,f'atempo={tp}'+(','+af if af else '')),75,'highpass');x=x+.22*f(x,[90,220])+.25*f(x,[2500,7000]);x=x*.18/rms(x);x=np.tanh(x*1.3)/1.3;rv=.10 if n[0] in'pd' else .04
    if n=='s1_1': rv=.30
    poe(V,x,a,1.,{'m':.18,'d':.12}.get(n[0],0),rv);i=int(a*SR);e=np.convolve(abs(x)>.02,np.ones(4800)/4800,'same')>.05;fala[i:i+len(x)]=np.maximum(fala[i:i+len(x)],e[:len(fala[i:i+len(x)])])
k=int(.14*SR);fala=np.convolve(fala,np.ones(k)/k,'same')
def mus(p,ss,a,b,g,fi=.05,fo=.25):
    x=le(B+f'mus/{p}.mp3',2,None,ss,b-a);x=x*(.10/(np.sqrt((x**2).mean())+1e-6));x=np.tanh(x*1.2)/1.2;n=len(x);e=np.minimum(1,np.arange(n)/SR/fi)*np.minimum(1,(n/SR-np.arange(n)/SR)/fo);i=int(a*SR);n=min(n,N-i);M[i:i+n]+=(x*e[:,None]*g)[:n]
BAT,AP,AX,OI,DA,SC,OL,ESQ,VA,MA,QD=[Q[z] for z in('BAT','AP','AX','OI','DA','SC','OL','ESQ','VA','MAOO','QD')]
mus('RunAmok',0,0,BAT,.85,.01,.02);mus('SneakySnitch',0,C['a4'],C['c1']+.05,.75,.05,.05)
mus('FluffingaDuck',0,C['d1']-.05,AX+.75,.70,.05,.02);mus('SchemingWeaselfaster',0,C['d5'],C['e4']+.1,.72,.03,.05);mus('HiddenAgenda',8,C['e4'],C['f1']+.2,.80,.1,.3);mus('SneakySnitch',30,OL-.2,ESQ+.05,.70,.2,.04)
# ---- efeitos cômicos
def pop(a,g=.3,f0=420,f1=1250): q=q_(.11);poe(E,np.sin(2*np.pi*np.cumsum(np.interp(q,[0,.05,.11],[f0,f1,f1*.8]))/SR)*np.exp(-q*24),a,g,0,.1)
def mola(a,g=.25,f0=190,d=.75): q=q_(d);poe(E,np.sin(2*np.pi*np.cumsum(f0*(1+.55*np.sin(2*np.pi*15*q)*np.exp(-q*3)))/SR)*np.exp(-q*4.5)+.3*np.sin(4*np.pi*f0*q)*np.exp(-q*8),a,g,0,.12)
def desce(a,d,g=.12,f0=1300,f1=260): q=q_(d);poe(E,np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**(q/d)*(1+.02*np.sin(2*np.pi*7*q)))/SR)*np.sin(np.pi*np.minimum(1,q/d))**.5,a,g,0,.12)
def harpa(a,g=.10,n=14,up=1,d=.055):
    e=[0,2,4,7,9]
    for i in range(n):
        j=i if up else n-1-i;fq=392*2**((12*(j//5)+e[j%5])/12);q=q_(1.3);poe(E,(np.sin(2*np.pi*fq*q)+.4*np.sin(4*np.pi*fq*q)*np.exp(-q*4))*np.exp(-q*3.4)*np.minimum(1,q/.003),a+i*d,g,-.5+i/n,.5)
def almofada(a,b,g=.10,ac=(261.6,329.6,392,493.9,587.3)):
    d=b-a;q=q_(d)
    for p in(-.7,.7):
        x=sum(np.sin(2*np.pi*fq*q*(1+p*.0018)+.5*np.sin(q*4.6+fq))+.35*np.sin(4*np.pi*fq*q) for fq in ac)/5;poe(M,x*np.minimum(1,q/.35)*np.minimum(1,(d-q)/.12),a,g,p,.4)
def bonk(a,g=1.): poe(E,s(MW+'wood_hit_03.ogg',1.1),a,.55*g,0,.15);poe(E,s(A1+'slam_05.ogg',1.15),a,.35*g,0,.15);baque(a,.75*g,58);q=q_(1.3);poe(E,sum(w*np.sin(2*np.pi*fq*q)*np.exp(-q*c) for fq,w,c in((415,1,5),(1090,.6,7),(1720,.35,9))),a,.22*g,0,.35)
def grilos(a,b,g=.06):
    for x in np.arange(a,b,.36):
        for z in range(3): q=q_(.035);poe(E,np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.035),x+z*.05,g,.3,.25)
_v={}
def voz(n,v=1.):
    if (n,v) not in _v: x=corta(le(B+f'v/{n}.mp3'));x=f(x/rms(x)*.12,130,'highpass');_v[n,v]=np.interp(np.arange(0,len(x)-1,v),np.arange(len(x)),x)
    return _v[n,v]
def risada(a,d,g=.6,nn=13,fo=.45):
    for i in range(nn):
        x=voz(f'riso{i%7}',(.94,1.04,1.12,1.)[i//7*2%4+i%2]);o=int((.15+.21*(i%5))*SR);x=x[o:o+int(d*SR)].copy();q=len(x);x*=np.minimum(1,np.arange(q)/SR/.08)*np.minimum(1,(q-np.arange(q))/SR/fo);poe(E,x,a+i%6*.05,g*.42,-.85+1.7*((i*5)%nn)/nn,.14)
def povo(a,b,g=.03):
    d=b-a;q=q_(d)
    for p in(-.8,.8): x=sum(f(G.normal(0,1,len(q)),[fr*.88,fr*1.14])*(.35+.65*np.clip(np.sin(q*(5.1+i*1.3)+i*2+p)*np.sin(q*(1.7+i*.4)+p),0,1)) for i,fr in enumerate((240,420,640,980,1500,2200)));poe(E,x/x.std()*.3*np.minimum(1,q/.1)*np.minimum(1,(d-q)/.1),a,g,p,.2)
def coro(n,a,g,nn=7,dv=0,d=None,st=.035):
    for i in range(nn): x=voz(f'{n}{i}');x=x[:int(d*SR)].copy() if d else x.copy();q=len(x);x*=np.minimum(1,(q-np.arange(q))/SR/.12);poe(E,x,a+i%4*st,g,-.8+1.6*((i*3)%nn)/nn,.2)
for n in('a2','b2','c4','d1','d3','e2','e4','f2','h1','h2','f3'): zum(C[n],.10,.30,.3)
# 1 pátio
povo(0,C['a2'],.07);povo(C['a4'],C['b1'],.05);vento(.0,BAT,.10);[asab(.15+k*.33,.20,.4*(-1)**k) for k in range(8)];desce(BAT-.62,.58,.10,1700,420);bonk(BAT);mola(BAT+.10,.20);[pop(BAT+.45+i*.12,.10,900+i*160,1700+i*200) for i in range(4)];ranger(BAT+.55,.16,1,0,1.6)
risada(C['a4']-.05,2.0,.62,14,.9)
# 2 corredor
povo(C['b1'],C['b3'],.045);[passo(C['b1']+.12+k*.435,.13,k,1.05) for k in range(6)];poe(E,s(MW+'wood_hit_05.ogg',1.2),C['b1']+.55,.12,-.6,.4);pop(Q['morto']-.03,.10,300,700)
x=C['b3'];cristal(x,.14,1.5);vento(x,C['c1'],.12);[tique(x+.15+k*.075,.05,.8+.1*(k%3)) for k in range(20)]
# 3 Scarlet
x=C['c1'];portaE(x+.1,.5,.10);almofada(x+.05,Q['neg']-.05,.30);harpa(x+.35,.11,16);[passo(x+.55+k*.476,.10,k,1.25) for k in range(3)];cristal(C['h2']+.45,.08,1.5);zum(C['c2']+.25,.20,.6);cristal(C['c2']+.5,.10,1.2);[cora(Q['CB']+z,Q['CB']+z+.1,96,96,.8) for z in np.arange(0,C['c3']-Q['CB'],.62)];cora(C['c3'],Q['neg'],98,120,.28);zum(C['c5'],.10,.3);harpa(Q['CB'],.07,7,1,.05);harpa(C['c3']+.1,.06,10,1,.07);pop(Q['presa'],.34,300,1100);poe(E,s(A1+'metal_08.ogg',2.1,.3),Q['presa'],.16,0,.3);cristal(Q['presa']+.05,.10,1.7)
x=Q['neg'];desce(x,.55,.13,900,210);poe(E,s(A1+'metal_05.ogg',1.9,.25),x+.02,.10,-.2,.2);mus('SneakySnitch',14,x+.1,C['d1']+.1,.62,.2,.1)
# 4 sala
sino(C['d1']-.02,.10,.4) if 0 else ding(C['d1'],.10);poe(E,s(MW+'wood_hit_03.ogg',1.35),Q['p1']-.05,.26,0,.25);harpa(C['d2'],.06,9,1,.08);cora(C['d2'],AX+.8,104,120,.26)
x=C['d3'];coro('ah',x+.02,.10,5,0,.5);pop(x+.12,.16,500,1300);grilos(AX+1.35,C['d4']+.15,.07);poe(E,s(MW+'wood_hit_05.ogg',1.1),C['d4'],.10,0,.3)
pop(Q['ale']-.08,.18,350,800);x=Q['fp2'];q=q_(.09);[poe(E,(f(G.normal(0,1,len(q)),[900,6000])*.6+np.sin(2*np.pi*190*q))*np.exp(-q*40),x+z,.20,0,.1) for z in(.02,.12)];poe(E,f(G.normal(0,1,SR//2),[4000,12000])*np.exp(-q_(.5)*9),x+.22,.10,0,.2);risada(x+.06,2.6,.85,14,1.0);desce(C['d5']+.35,.7,.08,800,260)
# mãos se encostando
x=C['z0'];M[int(x*SR):int((C['e4']-.05)*SR)]*=.12;almofada(x,C['e4']-.02,.30,(220,277.2,329.6,415.3,493.9));harpa(x+.1,.05,8,1,.08);harpa(C['z1']+.36,.12,16,1,.05);cristal(C['z1']+.40,.16,1.4);cora(C['z1']+.4,C['z3'],80,104,.34);brilho_=0;harpa(C['z2'],.05,9,1,.09);pop(C['z3']+.15,.10,300,700);chia(C['z3']+.15,C['z3']+.80,.07)
# 5 cantina
povo(C['e1'],C['e3'],.055);[passo(C['e1']+.1+k*.385,.12,k,1.) for k in range(4)];[tique(C['e1']+k*.17,.03,1.3) for k in range(8)];pop(QD+.30,.12,280,650)
x=C['e3'];mola(x,.10,240,.5);[pop(x+.15+k*.26,.07,700+90*(k%3),1500) for k in range(8)];cora(x,C['z0']-.1,140,160,.22)
x=C['e4'];zum(x+.12,.32,.4,.6);baque(x+.18,.6,52);poe(E,s(MW+'wood_squeak_01.ogg',1.9,.25),x+.14,.10,.5,.2);x=C['e5'];coro('oh',x+.03,.24);coro('oh',x+.10,.16,5);[passo(x+.2+k*.40,.12,k,1.15) for k in range(5)];harpa(x+1.0,.08,9);cristal(x+1.1,.07,1.5)
# 6 armário
x=C['f1'];ranger(x+.08,.22,2,.3,1.1);poe(E,s(A1+'metal_08.ogg',1.2,.4),x+.08,.12,.3,.4);papel(x+.42,.20);papel(x+.75,.16);pop(x+1.03,.10,500,900);almofada(C['f2']-.2,OL-.1,.28);cristal(C['f2']+.05,.08,1.3);papel(C['f2']+.05,.16);poe(E,f(corta(le(S+'../../k25/sfx/'+A1+'switch_01.ogg')),2000,'highpass'),SC+3.0,.0)
harpa(C['g1'],.06,8,1,.07);drone(ESQ,MA-.1,55,.24);[passo(ESQ+.30+k*.42,.34,k,.6) for k in range(3)];cora(ESQ+.2,MA-.08,95,175,.46);sobe(VA+.1,MA-.12,.20,300,2300)
bote(MA,.92);coro('ah',MA+.06,.13,2,0,.7);baque(MA+.55,.9,40);lobo(MA+.55,FIM-MA-.62,.10,0,58);cristal(MA+.85,.14,.75)
# ---- mistura
ir=G.normal(0,1,(int(1.5*SR),2))*np.exp(-q_(1.5)*4.2)[:,None];ir=f(f(ir,6500,'lowpass'),180,'highpass');ir/=np.sqrt((ir**2).sum(0));RV=np.stack([fftconvolve(R[:,c],ir[:,c])[:N] for c in(0,1)],1)
du=(1-.66*fala)[:,None];de=(1-.45*fala)[:,None];X=M*1.15*du+E*.95*de+V*1.35+RV*.40*de;X=f(X,30,'highpass')
if '-v' in sys.argv: [print(n,round(20*np.log10(np.sqrt((V[int(a*SR):int((a+1.5)*SR)]**2).mean())/np.sqrt(((X-V*1.35)[int(a*SR):int((a+1.5)*SR)]**2).mean())*1.35),1)) for n,a,_,_ in Q['V']]
e=np.sqrt(np.convolve((X**2).mean(1),np.ones(4800)/4800,'same'));X*=np.minimum(1,(.25/np.maximum(e,1e-6))**.55)[:,None];X=np.tanh(X*1.5)*.84;gn=np.ones(N)*.84;gn[int(MA*SR):int((MA+1.)*SR)]=1.1;gn[int((MA-.20)*SR):int((MA-.015)*SR)]=.06;kk=np.ones(240)/240;X=np.clip(X*np.convolve(gn,kk,'same')[:,None],-.97,.97);c_=int((FIM-.06)*SR);X[c_:]*=np.linspace(1,0,N-c_)[:,None]**2
wavfile.write(B+'som.wav',SR,(X*32000).astype(np.int16))
L=[20*np.log10(np.sqrt((X[i*SR:(i+1)*SR]**2).mean())+1e-6) for i in range(int(D))];print(' '.join(f'{x:.0f}' for x in L))
