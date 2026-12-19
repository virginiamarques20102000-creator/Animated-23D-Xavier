# Batida no estilo da referência (108 BPM, Ré menor, 808 com deslize, palmas sincopadas, nota aguda sustentada com tremolo)
import numpy as np, json, subprocess, wave
SR=44100; BPM=108; BEAT=60/BPM; BAR=4*BEAT; ST=BEAT/4
L={k:(q,t) for k,q,t in json.load(open("letra.json"))}
# ordem das falas; "|" = começa no próximo compasso
SEQ=["a0","|","h1","h2","h3","h4","h5","h6","|","v1","v2","v3","v4","v5","v5b","v6","v7","v8","v9","|","h1","h2","h3","h4","h5","h6","|",
     "w1","w2","w3","a0","w5","w6","w7","w8","w9","|","QUEBRA","|","f1","f2","f3","f4","|","f5"]

rng=np.random.default_rng(3)
def ler(p,filt=None):
    a=["ffmpeg","-v","error","-i",p]+(["-af",filt] if filt else [])+["-f","f32le","-ac","1","-ar",str(SR),"-"]
    return np.frombuffer(subprocess.run(a,capture_output=True).stdout,np.float32).copy()
TRIM="silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse"
def put(buf,x,t,g=1.0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    j=min(len(buf),i+len(x)); 
    if i<len(buf): buf[i:j]+=g*x[:j-i]
hz=lambda m:440*2**((m-69)/12)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def k808(f0,dur,glide=None):
    n=int(dur*SR); t=np.arange(n)/SR; f=f0*np.ones(n)+ (f0*2.5)*np.exp(-t*40)
    if glide: f=f+ (glide-f0)*np.clip((t-dur*0.55)/(dur*0.35),0,1)
    ph=2*np.pi*np.cumsum(f)/SR; x=np.tanh(2.0*np.sin(ph))*np.exp(-t*1.2)*np.minimum(t/0.003,1)
    x*=np.clip((dur-t)/0.02,0,1); return x*0.55
def clap():
    n=int(.25*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n); nz=np.diff(np.concatenate([[0],nz]))
    e=sum(np.exp(-np.maximum(t-d,0)*60)*(t>=d) for d in [0,0.011,0.022])*0.5+np.exp(-t*14)*(t>0.022)
    return nz*e*0.22
def snare_g():
    n=int(.12*SR); t=np.arange(n)/SR; return (rng.standard_normal(n)*0.4+np.sin(2*np.pi*200*t))*np.exp(-t*35)*0.12
def hat(o=False):
    n=int((.18 if o else .045)*SR); t=np.arange(n)/SR; nz=np.diff(np.concatenate([[0],rng.standard_normal(n)]))
    return nz*np.exp(-t*(14 if o else 90))*0.13
def sino(f,dur):  # marimba/sininho de brinquedo
    n=int(dur*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*4*f*t)*np.exp(-t*12))*np.exp(-t*5)*np.minimum(t/0.002,1)*0.16
def tom_agudo(f,dur):  # nota aguda sustentada com tremolo (como na referência)
    n=int(dur*SR); t=np.arange(n)/SR; x=np.sin(2*np.pi*f*t+0.3*np.sin(2*np.pi*5*t))
    x+=0.25*np.sin(2*np.pi*2*f*t); trem=0.6+0.4*np.sin(2*np.pi*(BPM/60*2)*t)
    return x*trem*np.minimum(t/0.08,1)*np.clip((dur-t)/0.1,0,1)*0.035
def pad(ms,dur):
    n=int(dur*SR); t=np.arange(n)/SR; x=sum(np.sign(np.sin(2*np.pi*hz(m)*t*(1+d)))*0.2+np.sin(2*np.pi*hz(m)*t) for m in ms for d in (0,0.004))
    lp=np.zeros(n); a=0
    k=np.exp(-2*np.pi*900/SR); 
    y=np.empty(n); acc=0.0
    for i in range(0,n): acc=acc*k+x[i]*(1-k); y[i]=acc
    return y*np.minimum(t/0.3,1)*np.clip((dur-t)/0.3,0,1)*0.03
def ler_voz(k):
    x=ler(f"voz/{k}.mp3",TRIM); return x
dur_v={}; place=[]; tcur=1.5*BEAT; marcas={}
for k in SEQ:
    if k=="|": tcur=np.ceil((tcur+0.05)/BAR)*BAR; continue
    if k=="QUEBRA": marcas["quebra"]=tcur/BAR; tcur+=BAR; continue
    q=L[k][0]; f=1.06 if q=="K" and k not in("a0","f4") else 1.0
    x=ler(f"voz/{k}.mp3",TRIM+(f",atempo={f}" if f!=1 else ""))
    t0=tcur; place.append((k,t0,x)); marcas.setdefault(k,t0)
    tcur=t0+len(x)/SR+0.04; tcur=np.ceil(tcur/(BEAT/2))*(BEAT/2)
NBEAT=int(np.ceil(tcur/BEAT))+4; N=int(NBEAT*BEAT*SR)
QB=int(round(marcas["quebra"])); FIM=int(np.floor([t for k,t,x in place if k=="f4"][-1]/BAR))+1
print("compassos",NBEAT//4,"quebra",QB,"fim",FIM)
drums=np.zeros(N); bass=np.zeros(N); mel=np.zeros(N); fx=np.zeros(N)
prog=[(38,[50,53,57]),(34,[46,50,53]),(41,[45,48,53]),(36,[43,48,52])]  # Dm Bb F C
padc={}
melodia=[74,72,69,72, 74,77,76,72]  # gancho de sininho
for b in range(NBEAT//4):
    t0=b*BAR; raiz,acorde=prog[b%4]
    intro=b<1; quebra=(b==QB); final=b>=FIM
    if b not in padc: padc[b]=pad(acorde,BAR)
    put(mel,padc[b],t0,0.8 if not final else 0.5)
    if b<FIM: put(mel,tom_agudo(hz(69),BAR),t0)
    # sininhos: na introdução, nas pausas e por baixo dos refrões
    if intro or quebra or b>=FIM:
        for i,m in enumerate(melodia): put(mel,sino(hz(m+ (0 if b%2==0 else -2*(i==5))),0.6),t0+i*BEAT/2,0.9)
    if intro or final: continue
    if quebra:  # quebra: só 808 longo e palmas a cada tempo
        put(bass,k808(hz(raiz),BAR*0.9,glide=hz(raiz-5)),t0)
        for s in range(4): put(drums,clap(),t0+s*BEAT,0.7)
        continue
    pat=[0,6,8,10] if b%2==0 else [0,3,8,11,14]
    for i,s in enumerate(pat):
        dur=((pat[i+1] if i+1<len(pat) else 16)-s)*ST
        gl=hz(raiz+12) if (s==14) else None
        put(bass,k808(hz(raiz),dur*0.98,glide=gl),t0+s*ST)
    for s in (4,12): put(drums,clap(),t0+s*ST)
    for s in (3,9,15) if b%2 else (7,9): put(drums,snare_g(),t0+s*ST)
    for s in range(0,16,2): put(drums,hat(s==14 and b%4==3),t0+s*ST,1.0 if s%4==0 else 0.7)
    if b%4==3:
        for s in (13,14,15): put(drums,hat(),t0+s*ST+ST/2,0.6)
# efeitos
def whoosh(d=0.35):
    n=int(d*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n); y=np.empty(n); acc=0
    for i in range(n):
        c=0.02+0.5*(t[i]/d); acc=acc+(nz[i]-acc)*c; y[i]=acc
    return y*np.sin(np.pi*t/d)**2*0.12
def boing(f0=180,d=0.5):
    n=int(d*SR); t=np.arange(n)/SR; f=f0*(1+0.6*np.sin(2*np.pi*14*t)*np.exp(-t*5)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4)*0.25
def pop():
    n=int(.12*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(900-6000*t)/SR)*np.exp(-t*30)*0.4
def splash():
    n=int(1.0*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n); return np.convolve(nz,np.ones(30)/30,'same')*np.exp(-t*4)*0.5
vozes=np.zeros(N); cortes=[]; legendas=[]
for k,t0,x in place:
    q,txt=L[k]; g=1.0 if q=="K" else 0.9
    put(vozes,x,t0-0.02,g); legendas.append({"id":k,"q":q,"t0":round(t0,3),"t1":round(t0+len(x)/SR,3),"txt":txt.split("] ",1)[-1]})
    put(fx,whoosh(),t0-0.22,0.8)
mt={k:t for k,t,x in place}
for t,sf in [(mt["v8"]+1.6,boing(160,0.7)),(mt["v9"]+0.3,boing(220,0.6)),(QB*BAR,splash()),(QB*BAR+BEAT*2,splash()),(mt["f4"]+0.35,pop()),(mt["f4"]+0.5,splash())]: put(fx,sf,t)
vozes=np.tanh(vozes*1.4)/1.2
eco=np.zeros_like(vozes); dl=int(BEAT*0.75*SR); eco[dl:]=vozes[:-dl]*0.10
# abaixa a batida sob a voz (sidechain simples)
ev=np.sqrt(np.convolve(vozes**2,np.ones(2048)/2048,'same')); duck=1-0.35*np.clip(ev*6,0,1)
mix=(drums*1.0+bass*1.0+mel*1.0)*duck+fx+vozes+eco
mix=mix/np.max(np.abs(mix))*0.95
def salvar(p,x):
    w=wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
salvar("mix.wav",mix)
fps=30; hop=SR//fps; nf=int(N/SR*fps)
def envq(v): r=np.array([np.sqrt(np.mean(v[i*hop:(i+1)*hop]**2)) for i in range(nf)]); return [round(float(min(1,a/r.max()*1.8)),3) for a in r]
vk=np.zeros(N); vm=np.zeros(N)
for l in legendas:
    i,j=int(l["t0"]*SR),int(l["t1"]*SR); (vk if l["q"]=="K" else vm)[i:j]=vozes[i:j]
json.dump({"quebra":QB,"fim":FIM,"bar":BAR,"dur":N/SR,"bpm":BPM,"beat":BEAT,"legendas":legendas,"bocaK":envq(vk),"bocaM":envq(vm)},open("cena/dados.json","w"),ensure_ascii=False)
open("cena/dados.js","w").write("window.DADOS="+open("cena/dados.json").read()+";")
print("dur",N/SR)
