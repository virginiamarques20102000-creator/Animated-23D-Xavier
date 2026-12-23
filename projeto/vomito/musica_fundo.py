"""Trilha de fundo original (por codigo): groove comico e praieiro, 92 bpm, do maior. Mistura no audio pronto."""
import numpy as np, wave, json, re
SR=44100
def le(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768; c=w.getnchannels(); assert w.getframerate()==SR
    return a.reshape(-1,c)
base=le("audio.wav"); N=len(base); B=60/92; rng=np.random.default_rng(4)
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
AC=[(36,(60,64,67)),(33,(60,64,69)),(41,(60,65,69)),(43,(59,62,67))]
MEL=[[(0,76,.75),(1,79,.75),(2,76,.4),(2.5,74,.4),(3,72,.9)],[(0,72,.4),(.5,74,.4),(1,76,.9),(2.5,69,.4),(3,72,.9)],[(0,77,.75),(1,81,.75),(2,77,.4),(2.5,76,.4),(3,74,.9)],[(0,74,.4),(.5,76,.4),(1,74,.9),(2.5,71,.4),(3,67,.9)]]
for c in range(int(N/SR/(4*B))+1):
    t0=c*4*B; b,ac=AC[c%4]
    for q,n,d in((0,b,.8),(1.5,b+7,.4),(2,b+12,.6),(3,b+7,.5),(3.5,b+4 if c%4!=1 else b+3,.4)): poe(baixo(n,d*B),t0+q*B,.34)
    for q in range(4):
        for n in ac: poe(marimba(n),t0+(q+.5)*B,.13)
        poe(bumbo() if q%2==0 else palma(),t0+q*B,.55 if q%2==0 else .28)
        for h in(0,.5): poe(ru(.05,75),t0+(q+h)*B,.05 if h==0 else .09)
    if (c//4)%2==0 or c>=12:
        for q,n,d in MEL[c%4]: poe(assobio(n,d*B),t0+q*B,.12)
    else:
        for q,n,d in MEL[c%4]: poe(marimba(n+0,.6),t0+q*B,.24)
m=m[:N]; m/=np.sqrt((m**2).mean())
s=open("cena/dados.js").read(); T=json.loads(re.search(r"export const T\s*=\s*(\{.*?\});?\n",s,re.S).group(1))
T={k:v for k,v in T.items() if isinstance(v,list)}
R=lambda x:np.sqrt((x**2).mean())
db=lambda x:20*np.log10(x)
mono=base.mean(1); falas=[mono[int(a*SR):int(b*SR)] for a,b,*_ in T.values()]
voz=np.median([R(x) for x in falas]); g=np.full(N,voz*10**(-7/20))
for k,(a,b,*_) in T.items():
    x=mono[int(a*SR):int(b*SR)]; alvo=R(x)*10**((-15 if k[0]=="s" else -12.5)/20)
    i,j=max(0,int((a-.08)*SR)),min(N,int((b+.12)*SR)); g[i:j]=np.minimum(g[i:j],alvo)
K=int(.12*SR); g=np.convolve(np.pad(g,K,mode="edge"),np.ones(K)/K,"same")[K:-K]
fim=np.minimum(1,(N-np.arange(N))/SR/.25); mus=m*g*fim
out=base+mus[:,None]; out/=max(1,np.abs(out).max()/.98)
w=wave.open("audio_musica.wav","w"); w.setnchannels(base.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
dif=[db(R(x)/R(mus[int(a*SR):int(b*SR)])) for x,(a,b,*_) in zip(falas,T.values())]
print("falas",len(T),"voz acima da musica dB: min %.1f mediana %.1f max %.1f"%(min(dif),np.median(dif),max(dif)))
