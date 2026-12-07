import os,sys,json,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
D="/tmp/kokoro"; vp=D+"/voices.npz"
if not os.path.exists(vp):
    np.savez(vp,**{f[:-4]:np.fromfile(os.path.join(D,f),dtype=np.float32).reshape(-1,1,256) for f in os.listdir(D) if f.endswith(".bin")})
k=Kokoro(D+"/model.onnx",vp)
# personagem: voz, velocidade, semitons, filtro
CAST={"CAIO":("pm_alex",1.12,3,""),"DUDA":("pf_dora",1.08,1,""),
      "VALDIR":("pm_santa",0.92,-1,"highpass=f=350,lowpass=f=3200,acrusher=bits=10:mix=0.25")}
falas=[l.split("|") for l in open(sys.argv[1]).read().strip().splitlines()]
out=[];sr=24000;t=0.4;tl=[]
for i,(who,gap,txt) in enumerate(falas):
    v,sp,st,fx=CAST[who]
    a,sr=k.create(txt,voice=v,speed=sp,lang="pt-br")
    fn=f"voz/l{i:02d}.wav"; sf.write(fn+".raw.wav",a,sr)
    r=2**(st/12); af=f"asetrate={int(sr*r)},aresample={sr},atempo={1/r:.4f}"+(","+fx if fx else "")
    subprocess.run(["ffmpeg","-v","error","-y","-i",fn+".raw.wav","-af",af,fn]); b,_=sf.read(fn)
    t+=float(gap); tl.append({"quem":who,"ini":round(t,2),"fim":round(t+len(b)/sr,2),"texto":txt})
    out.append((t,b)); t+=len(b)/sr
mix=np.zeros(int((t+0.8)*sr))
for s,b in out: mix[int(s*sr):int(s*sr)+len(b)]+=b
mix=mix/np.abs(mix).max()*0.9
sf.write("voz/dialogo.wav",mix,sr); json.dump(tl,open("voz/tempos.json","w"),ensure_ascii=False,indent=1)
print("duração %.1fs"%t)
