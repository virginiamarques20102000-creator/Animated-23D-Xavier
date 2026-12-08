# Vozes Kokoro (pt-br) sem mudar o tom: cada fala gerada separada, com corte de silêncio e EQ leve.
import os,sys,json,subprocess,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
D="/tmp/kokoro"; vp=D+"/voices.npz"
if not os.path.exists(vp):
    np.savez(vp,**{f[:-4]:np.fromfile(os.path.join(D,f),dtype=np.float32).reshape(-1,1,256) for f in os.listdir(D) if f.endswith(".bin")})
k=Kokoro(D+"/model.onnx",vp); V=k.voices
CAST={ # voz (nome ou mistura), velocidade
 "RAFA":("pm_alex",0.96), "LIA":("pf_dora",0.94), "DUARTE":("pm_santa",0.92),
 "RADIO":(0.55*V["pm_santa"]+0.45*V["pm_alex"],0.95)}
falas=json.load(open(sys.argv[1])); os.makedirs("som/falas",exist_ok=True)
for i,f in enumerate(falas):
    v,sp=CAST[f["quem"]]
    a,sr=k.create(f["texto"],voice=v,speed=sp,lang="pt-br")
    a=np.asarray(a,dtype=np.float32); thr=0.01; idx=np.where(np.abs(a)>thr)[0]
    a=a[max(0,idx[0]-240):idx[-1]+2400]
    raw=f"som/falas/{i:02d}_raw.wav"; sf.write(raw,a,sr)
    af="highpass=f=80,equalizer=f=3500:t=q:w=1:g=2,afade=t=out:st=%.2f:d=0.08"%(len(a)/sr-0.08)
    if f["quem"]=="RADIO": af="highpass=f=300,lowpass=f=3400,equalizer=f=1500:t=q:w=1:g=4,"+af
    subprocess.run(["ffmpeg","-v","error","-y","-i",raw,"-af",af,"-ar","48000",f"som/falas/{i:02d}.wav"])
    f["dur"]=round(len(a)/sr,2)
    print("%5.1f +%.2f %-6s %s"%(f["ini"],f["dur"],f["quem"],f["texto"]))
json.dump(falas,open("som/falas.json","w"),ensure_ascii=False,indent=1)
