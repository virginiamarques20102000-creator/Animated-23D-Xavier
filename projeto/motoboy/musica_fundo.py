"""Trilha de fundo original (por codigo): groove comico e praieiro, 92 bpm, do maior. Mistura no audio pronto."""
import numpy as np, wave, json, re
SR=44100
def le(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768; c=w.getnchannels(); assert w.getframerate()==SR
    return a.reshape(-1,c)
base=le("audio.wav"); N=len(base); B=60/130; rng=np.random.default_rng(4)
m=np.zeros(N+SR*3)
def poe(x,t,g):
    i=int(t*SR)
    if i<N: m[i:i+len(x)]+=x[:len(m)-i]*g
f=lambda n:440*2**((n-69)/12)
def tt(d): return np.arange(int(d*SR))/SR
def marimba(n,d=.45): t=tt(d); return (np.sin(2*np.pi*f(n)*t)+.35*np.sin(2*np.pi*3.93*f(n)*t)*np.exp(-t*30))*np.exp(-t*8)*np.minimum(1,t*600)
def baixo(n,d): t=tt(d); return np.tanh(1.8*(np.sin(2*np.pi*f(n)*t)+.4*np.sin(4*np.pi*f(n)*t)+.2*np.sin(6*np.pi*f(n)*t)))*np.exp(-t*3.2)*np.minimum(1,t*300)*np.minimum(1,(d-t)*80)
def assobio(n,d): t=tt(d); v=1+.006*np.sin(2*np.pi*5.5*t)*np.minimum(1,t*4); return np.sin(2*np.pi*f(n)*np.cumsum(v)/SR)*np.minimum(1,t*25)*np.minimum(1,(d-t)*18)
def bumbo(): t=tt(.22); return np.sin(2*np.pi*(55*t+9*(1-np.exp(-t*28))))*np.exp(-t*14)
def ru(d,k): t=tt(d); x=rng.standard_normal(len(t)); return np.diff(x,prepend=0)*np.exp(-t*k)
def palma(): return ru(.14,34)*.6+np.sin(2*np.pi*210*tt(.14))*np.exp(-tt(.14)*30)*.4
AC=[(33,(57,60,64)),(29,(57,60,65)),(36,(55,60,64)),(31,(55,59,62))]
RIFF=[(0,69),(.5,69),(1.5,72),(2,69),(3,67),(4,65),(4.5,65),(5.5,69),(6,65),(8,67),(8.5,67),(9.5,72),(10,76),(11,72),(12,74),(13,71),(14,67),(15,67)]
def flauta(n,d): t=tt(d); return (np.sin(2*np.pi*f(n)*t+.25*np.sin(2*np.pi*6*t))+.25*np.sin(4*np.pi*f(n)*t)+.04*rng.standard_normal(len(t)))*np.minimum(1,t*70)*np.minimum(1,(d-t)*30)
def tambor(n): t=tt(.16); return np.sin(2*np.pi*(f(n)*t+3*(1-np.exp(-t*40))))*np.exp(-t*20)
for c in range(int(N/SR/(4*B))+1):
    t0=c*4*B; b,ac=AC[c%4]; q=B/4
    for k in(0,8,10): poe(bumbo(),t0+k*q,.62); poe(baixo(b+12,.3),t0+k*q,.30)
    for k in(3,6,12): poe(palma(),t0+k*q,.42)
    for k,n in((2,52),(5,55),(7,52),(11,57),(13,55),(14,52)): poe(tambor(n),t0+k*q,.26)
    for k in range(0,16,2): poe(ru(.04,85),t0+k*q,.07)
    if c%8>=4:
        for k in(2,6,10,14):
            for n in ac: poe(marimba(n+12,.3),t0+k*q,.09)
    if c%2==0:
        for k,n in RIFF: poe(marimba(n,.4),t0+k*B/2,.2); poe(flauta(n+12,.3*B),t0+k*B/2,.05)
m=m[:N]; m/=np.sqrt((m**2).mean())
s=open("cena/dados.js").read(); T=json.loads(re.search(r"export const T\s*=\s*(\{.*?\});?\n",s,re.S).group(1))
T={k:v for k,v in T.items() if isinstance(v,list) and k!="cortes"}   # fala conversada: música atrás, sem disputar
R=lambda x:np.sqrt((x**2).mean())
db=lambda x:20*np.log10(x)
mono=base.mean(1); falas=[mono[int(a*SR):int(b*SR)] for a,b,*_ in T.values()]
voz=np.median([R(x) for x in falas]); g=np.full(N,voz*10**(-9/20))
for k,(a,b,*_) in T.items():
    x=mono[int(a*SR):int(b*SR)]; alvo=R(x)*10**((-9 if k[0]=="s" else -12.5)/20)
    i,j=max(0,int((a-.08)*SR)),min(N,int((b+.12)*SR)); g[i:j]=np.minimum(g[i:j],alvo)
K=int(.12*SR); g=np.convolve(np.pad(g,K,mode="edge"),np.ones(K)/K,"same")[K:-K]
fim=np.minimum(1,(N-np.arange(N))/SR/.25); Tc=json.loads(re.search(r'export const T\s*=\s*(\{.*?\});?\n',s,re.S).group(1)); x_=np.arange(N)/SR; mus=m*g*fim*np.where((x_>Tc['para']+.1)&(x_<Tc['p3'][0]),0.02,1)
out=base+mus[:,None]; out/=max(1,np.abs(out).max()/.98)
w=wave.open("audio_musica.wav","w"); w.setnchannels(base.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
dif=[db(R(x)/R(mus[int(a*SR):int(b*SR)])) for x,(a,b,*_) in zip(falas,T.values())]
print("falas",len(T),"voz acima da musica dB: min %.1f mediana %.1f max %.1f"%(min(dif),np.median(dif),max(dif)))
