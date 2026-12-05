import sys, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D="/tmp/kokoro"; vp=D+"/voices_pt.npz"
np.savez(vp, **{f[:-4]: np.fromfile(os.path.join(D,f),dtype=np.float32).reshape(-1,1,256) for f in os.listdir(D) if f.endswith(".bin")})
k=Kokoro(D+"/model.onnx", vp)
pars=[p.strip() for p in open(sys.argv[1]) if p.strip()]
for voz,vel in [("pm_alex",0.9),("pm_santa",0.9),("pf_dora",0.9),("pm_alex",1.0)]:
    out=[np.zeros(7000,np.float32)]
    for p in pars:
        a,sr=k.create(p,voice=voz,speed=vel,lang="pt-br"); out+= [a, np.zeros(int(sr*0.55),np.float32)]
    fn=f"kokoro_{voz}_{vel}.wav"; sf.write(fn,np.concatenate(out),sr); print(fn)
