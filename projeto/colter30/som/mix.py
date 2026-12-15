# Trilha e efeitos feitos por código + mixagem com a narração (30,5 s)
import numpy as np, wave, subprocess
SR=44100; DUR=30.5; N=int(SR*DUR); t=np.arange(N)/SR
rng=np.random.default_rng(7)
def env(a,b,fa=0.3,fb=0.3): return np.clip((t-a)/fa,0,1)*np.clip((b-t)/fb,0,1)
def lpf(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(f/fc)**4); return np.fft.irfft(X,len(x))
def hpf(x,fc):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(fc/np.maximum(f,1))**4); return np.fft.irfft(X,len(x))
def saw(f): return 2*((t*f)%1)-1
mus=np.zeros(N); fx=np.zeros(N)
acordes=[(0,4.25,[73.4,110,146.8,174.6]),(4.25,7.2,[69.3,103.8,138.6,164.8]),(7.2,16.9,[73.4,110,146.8,220]),(16.9,19.6,[82.4,123.5,164.8,196]),
         (19.6,24.0,[65.4,98,130.8,155.6]),(24.0,27.6,[73.4,110,146.8,185]),(27.6,30.5,[73.4,110,146.8,185,220])]
for a,b,fs in acordes:
    x=sum(saw(f*(1+0.002*k))+saw(f*(1-0.002*k)) for k,f in enumerate(fs))
    mus+=lpf(x,900 if a<24 else 1500)*env(a-0.15,b+0.25,0.4,0.4)*0.05
def tom(t0,f0=70,dec=0.25,amp=0.5,dest=None):
    d=mus if dest is None else dest
    s=int(t0*SR); L=int(0.8*SR); tt=np.arange(L)/SR
    y=np.sin(2*np.pi*f0*tt*(1+0.6*np.exp(-tt*25)))*np.exp(-tt/dec)*amp
    e=min(N,s+L); d[s:e]+=y[:e-s]
for k in np.arange(7.2,16.9,0.294): tom(k,62,0.18,0.42)
for k in np.arange(7.2+0.147,16.9,0.588): tom(k,95,0.1,0.2)
for k in np.arange(0.6,7.1,0.85): tom(k,52,0.2,0.32); tom(k+0.22,48,0.18,0.22)
for k in np.arange(16.9,19.5,0.2): tom(k,70,0.12,0.3)
tom(6.67,40,0.9,0.9); tom(16.9,38,0.9,0.9); tom(17.85,42,1.0,1.0); tom(19.6,45,1.2,0.6)
def ruido(a,b,fc,amp,shape=None):
    s,e=int(a*SR),int(b*SR); n=lpf(rng.standard_normal(e-s),fc)
    u=np.linspace(0,1,e-s); w=np.sin(np.pi*u)**2 if shape is None else shape(u)
    fx[s:e]+=n*w*amp
ruido(7.0,7.45,3000,0.5); ruido(11.8,12.25,3000,0.45); ruido(16.85,17.2,2500,0.6)
ruido(0,7.1,400,0.05,lambda u:np.ones_like(u)); ruido(24,30.5,500,0.05,lambda u:np.ones_like(u))
for k in np.arange(7.35,16.9,0.294):
    s=int(k*SR); L=int(0.09*SR); n=rng.standard_normal(L)*np.exp(-np.arange(L)/(SR*0.02))
    fx[s:s+L]+=lpf(n,1800)*0.6
    if rng.random()<0.5:
        L2=int(0.03*SR); s2=s+int(0.03*SR); fx[s2:s2+L2]+=hpf(rng.standard_normal(L2),2500)*0.25*np.exp(-np.arange(L2)/(SR*0.006))
for k in np.arange(12.0,16.8,0.31):
    s=int(k*SR); L=int(0.22*SR); w=np.sin(np.linspace(0,np.pi,L))**2
    fx[s:s+L]+=hpf(lpf(rng.standard_normal(L),2500),500)*w*0.14
s=int(19.6*SR); e=int(24.0*SR); fx[s:e]+=lpf(rng.standard_normal(e-s),700)*0.12*(0.6+0.4*np.sin(t[s:e]*1.3))
for k in np.arange(19.8,23.9,0.9):
    for j in range(3):
        a=int((k+j*0.07)*SR); L=int(0.04*SR); fx[a:a+L]+=np.sin(2*np.pi*4300*np.arange(L)/SR)*np.hanning(L)*0.03
for k in np.arange(24.1,27.6,0.55):
    s=int(k*SR); L=int(0.07*SR); fx[s:s+L]+=lpf(rng.standard_normal(L)*np.exp(-np.arange(L)/(SR*0.02)),1200)*0.25
# acorde final que abre (esperança)
for f in [146.8,220,293.7,370]: mus+=np.sin(2*np.pi*f*t)*env(27.6,30.5,1.0,0.6)*0.035
voz=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","voz.wav","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32).astype(float)
voz=np.pad(voz,(0,max(0,N-len(voz))))[:N]
ve=np.convolve(np.abs(voz),np.ones(2205)/2205,"same"); duck=1-0.45*np.clip(ve/0.05,0,1); duck=np.convolve(duck,np.ones(4410)/4410,"same")
mix=voz+mus*duck*0.9+fx*duck*0.8
mix*=np.clip((DUR-t)/0.5,0,1)
mix/=np.max(np.abs(mix))*1.12
w=wave.open("mix.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
