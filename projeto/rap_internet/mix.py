# Batida boom bap feita por código + vozes encaixadas compasso a compasso. Gera mix.wav, voz_final.wav e cena/dados.js
import numpy as np, json, subprocess, wave
SR=44100; BPM=92; BEAT=60/BPM; BAR=4*BEAT
letra=json.load(open("letra.json")); txt=dict(letra)
ordem=[None,None]+[f"v1_{i}" for i in range(1,9)]+[f"h_{i}" for i in range(1,5)]+[f"v2_{i}" for i in range(1,9)]+[f"h_{i}" for i in range(1,5)]+[None,None]
NB=len(ordem); N=int((NB*BAR+0.5)*SR)
rng=np.random.default_rng(7)
def ler(p):
    raw=subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def put(buf,x,t,g=1.0):
    i=int(t*SR); j=min(len(buf),i+len(x));
    if i<len(buf): buf[i:j]+=g*x[:j-i]
# ---- bateria
def kick():
    n=int(.5*SR); t=np.arange(n)/SR; f=48+90*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.tanh(2.2*np.sin(ph)*np.exp(-t*6))*0.9
def snare():
    n=int(.35*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n)
    nz=np.convolve(nz,[1,-0.6],'same'); body=np.sin(2*np.pi*190*t)*np.exp(-t*25)
    return (0.55*nz*np.exp(-t*14)+0.5*body)*0.7
def hat(o=False):
    n=int((.25 if o else .06)*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n); nz=np.diff(np.concatenate([[0],nz]))
    return nz*np.exp(-t*(12 if o else 70))*0.18
def nota(f,dur,kind="bass"):
    n=int(dur*SR); t=np.arange(n)/SR
    if kind=="bass":
        x=np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t); return np.tanh(1.5*x)*env(n,.005,dur*0.7)*0.5
    # piano elétrico (rhodes-ish)
    x=np.sin(2*np.pi*f*t+1.2*np.sin(2*np.pi*f*t)*np.exp(-t*3))*np.exp(-t*1.6)
    x+=0.15*np.sin(2*np.pi*2*f*t)*np.exp(-t*4); trem=1+0.15*np.sin(2*np.pi*4.5*t)
    return x*trem*np.minimum(t/.004,1)*0.12
hz=lambda m:440*2**((m-69)/12)
beat=np.zeros(N); keys=np.zeros(N); bass=np.zeros(N); fx=np.zeros(N)
K,S=kick(),snare()
acordes=[[53,56,60,63],[49,53,56,60],[51,55,58,62],[48,52,55,58]]  # Fm7 Dbmaj7 Eb Cm/C7 
baixo=[29,25,27,24]
for b in range(NB):
    t0=b*BAR; intro=b<2; fim=b>=NB-2
    a=acordes[b%4]
    for m in a: put(keys,nota(hz(m+12),BAR*0.95,"keys"),t0)
    put(keys,nota(hz(a[-1]+24),BEAT*1.5,"keys"),t0+BEAT*2.5,0.6)
    if fim and b==NB-1: continue
    if intro: 
        put(beat,hat(True),t0+BEAT*3,0.6); continue
    for s in range(8):   # colcheias com swing
        t=t0+s*BEAT/2+(0.06*BEAT if s%2 else 0); put(beat,hat(s==7 and b%2),t,1.0 if s%2==0 else 0.6)
    for k in [0,1.75,2.5] if b%2 else [0,2.5,3.25]: put(beat,K,t0+k*BEAT)
    for s in [1,3]: put(beat,S,t0+s*BEAT)
    put(bass,nota(hz(baixo[b%4]+12),BEAT*1.6),t0); put(bass,nota(hz(baixo[b%4]+12),BEAT*0.9),t0+BEAT*2.5)
    if b%4==3: put(bass,nota(hz(baixo[b%4]+19),BEAT*0.5),t0+BEAT*3.5)
# ---- efeitos: modem caindo no início (bipes de conexão e queda)
t=np.arange(int(1.6*SR))/SR
modem=np.sin(2*np.pi*(1200+600*np.sign(np.sin(2*np.pi*9*t)))*t)*0.08*np.exp(-t*0.8)
put(fx,modem,0.25); put(fx,np.sin(2*np.pi*np.cumsum(900*np.exp(-np.arange(int(.6*SR))/SR*5))/SR)*0.15,1.9)
# arranhado de disco (scratch) antes de cada refrão
def scratch():
    n=int(.35*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n); pos=np.abs(np.sin(2*np.pi*6*t))
    return nz*pos*np.exp(-t*3)*0.12
# fungadas (puxando a meleca) nos mesmos tempos da cena
def fungada():
    n=int(.38*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n)
    # ruído filtrado com subida rápida e corte seco
    y=np.zeros(n); a=0.0
    for i in range(n): a=a*0.82+nz[i]*0.18; y[i]=a
    hp=np.diff(np.concatenate([[0],y]))*3+y*0.4
    e=np.minimum(t/0.22,1)**1.5*(t<0.3)+(t>=0.3)*np.exp(-(t-0.3)*60)
    return hp*e*0.9
for sb in [9.86,21.86,26.3]: put(fx,fungada(),sb*BAR-0.05)
# ---- vozes
voz=np.zeros(N); legendas=[]
for b,k in enumerate(ordem):
    if k is None: continue
    x=ler(f"voz/{k}.wav"); d=len(x)/SR; alvo=BAR*0.93; f=float(np.clip(d/alvo,0.85,1.5))
    if abs(f-1)>0.02:
        raw=subprocess.run(["ffmpeg","-v","error","-i",f"voz/{k}.wav","-af",f"atempo={f:.4f}","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout
        x=np.frombuffer(raw,np.float32).copy()
    t0=b*BAR-0.03; put(voz,x,t0)
    legendas.append({"t0":round(t0,3),"t1":round(t0+len(x)/SR,3),"txt":txt[k],"id":k})
    if k=="h_1": put(fx,scratch(),b*BAR-0.4)
# voz: leve compressão e eco curto
voz=np.tanh(voz*1.6)/1.3
eco=np.zeros_like(voz); dl=int(BEAT/2*SR); eco[dl:]=voz[:-dl]*0.12
mix=beat*0.9+keys+bass*0.9+fx+voz*1.0+eco
# duck da batida sob a voz
mix=mix/np.max(np.abs(mix))*0.92
def salvar(p,x):
    w=wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
salvar("mix.wav",mix); salvar("voz_final.wav",voz)
# envelope da voz a 30 fps para a boca, batidas para o balanço
fps=30; nf=int(N/SR*fps); hop=SR//fps
rms=[float(np.sqrt(np.mean(voz[i*hop:(i+1)*hop]**2))) for i in range(nf)]
mx=max(rms); rms=[round(min(1,r/mx*1.6),3) for r in rms]
dados={"dur":round(N/SR,3),"bpm":BPM,"bar":BAR,"boca":rms,"legendas":legendas,"ordem":ordem}
open("cena/dados.js","w").write("window.DADOS="+json.dumps(dados,ensure_ascii=False)+";")
print("dur",N/SR,"bars",NB)
