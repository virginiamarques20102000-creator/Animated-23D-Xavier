# Trilha e efeitos feitos por código + mixagem com a narração (música contínua por baixo, como na referência).
import numpy as np, wave, subprocess
SR=44100; DUR=15.2; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(7)
def env(a,b,fa=0.3,fb=0.3):
    e=np.clip((t-a)/fa,0,1)*np.clip((b-t)/fb,0,1); return e
def lp(x,k):  # passa-baixa simples
    y=np.zeros_like(x); a=k
    for i in range(1,len(x)): y[i]=y[i-1]+a*(x[i]-y[i-1])
    return y
def lpf(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/fc)**4); return np.fft.irfft(X,len(x))
def hpf(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(fc/np.maximum(f,1))**4); return np.fft.irfft(X,len(x))
mus=np.zeros(N)
# pad grave em Ré menor, cordas suaves (soma de dentes de serra filtrada)
def saw(f): return 2*((t*f)%1)-1
acordes=[(0,4.35,[73.4,110,146.8,174.6]),(4.35,7.35,[69.3,103.8,138.6,164.8]),(7.35,11.9,[73.4,110,146.8,220]),(11.9,15.2,[65.4,98,130.8,155.6])]
for a,b,fs in acordes:
    x=sum(saw(f*(1+0.002*k))+saw(f*(1-0.002*k)) for k,f in enumerate(fs))
    mus+=lpf(x,900)*env(a-0.15,b+0.25,0.4,0.4)*0.05
# pulsação de tambor grave na fuga (7.35-11.9)
def tom(t0,f0=70,dec=0.25,amp=0.5):
    s=int(t0*SR); L=int(0.6*SR); tt=np.arange(L)/SR
    y=np.sin(2*np.pi*f0*tt*(1+0.6*np.exp(-tt*25)))*np.exp(-tt/dec)*amp
    e=min(N,s+L); mus[s:e]+=y[:e-s]
for k in np.arange(7.35,11.9,0.294): tom(k,62,0.18,0.42)
for k in np.arange(7.35+0.147,11.9,0.588): tom(k,95,0.1,0.2)
# batida de tensão no plano 1 e 2 (coração lento)
for k in np.arange(0.6,7.2,0.85): tom(k,52,0.2,0.32); tom(k+0.22,48,0.18,0.22)
# impacto no susto + chicote
tom(6.67,40,0.9,0.9)
fx=np.zeros(N)
def ruido(a,b,fc,amp,shape=None):
    s,e=int(a*SR),int(b*SR); n=rng.standard_normal(e-s); n=lpf(np.pad(n,(0,0)),fc)
    tt=np.linspace(0,1,e-s); w=np.sin(np.pi*tt)**2 if shape is None else shape(tt)
    fx[s:e]+=n*w*amp
ruido(7.12,7.6,3000,0.5)               # chicote de câmera
ruido(0,7.3,400,0.05,lambda u:np.ones_like(u))   # vento leve no campo
# passos nos espinhos (3,4 por segundo) com estalos de galho
for k in np.arange(7.5,11.9,0.294):
    s=int(k*SR); L=int(0.09*SR); n=rng.standard_normal(L)*np.exp(-np.arange(L)/(SR*0.02))
    fx[s:s+L]+=lpf(np.pad(n,(0,0)),1800)*0.6
    if rng.random()<0.5:
        L2=int(0.03*SR); s2=s+int(0.03*SR); fx[s2:s2+L2]+=hpf(rng.standard_normal(L2),2500)*0.25*np.exp(-np.arange(L2)/(SR*0.006))
# respiração ofegante
for k in np.arange(9.5,11.85,0.59):
    s=int(k*SR); L=int(0.25*SR); n=rng.standard_normal(L); w=np.sin(np.linspace(0,np.pi,L))**2
    fx[s:s+L]+=hpf(lpf(n,2500),500)*w*0.12
# rio à noite: água correndo + grilos
s=int(11.9*SR); n=rng.standard_normal(N-s); agua=lpf(n,700)*(0.6+0.4*np.sin(t[s:]*1.3))
fx[s:]+=agua*0.12*np.clip((t[s:]-11.9)/0.3,0,1)
for k in np.arange(12.1,15.1,0.9):
    for j in range(3):
        a=int((k+j*0.07)*SR); L=int(0.04*SR); fx[a:a+L]+=np.sin(2*np.pi*4300*np.arange(L)/SR)*np.hanning(L)*0.03
# corte seco na entrada da noite (um "boom" grave longo)
tom(11.9,45,1.2,0.6)
mus*= 0.9
# voz
voz=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","voz.wav","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).astype(float)
voz=np.pad(voz,(0,max(0,N-len(voz))))[:N]
# abaixa a música quando a voz fala (ducking suave)
ve=np.convolve(np.abs(voz),np.ones(2205)/2205,"same"); duck=1-0.45*np.clip(ve/0.05,0,1)
duck=np.convolve(duck,np.ones(4410)/4410,"same")
mix=voz*1.0+mus*duck*0.9+fx*duck*0.8
mix/=np.max(np.abs(mix))*1.12
w=wave.open("mix.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
