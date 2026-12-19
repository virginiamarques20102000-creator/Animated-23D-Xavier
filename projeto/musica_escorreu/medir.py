import numpy as np, subprocess, sys, json
SR=44100
def ler(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32)
def pitch(x):
    N=2048; r=[]
    for i in range(0,len(x)-N,441):
        f=x[i:i+N]
        if np.sqrt(np.mean(f**2))<0.02: continue
        ac=np.correlate(f,f,'full')[N-1:]; lo,hi=int(SR/900),int(SR/70); k=lo+np.argmax(ac[lo:hi])
        if ac[k]>0.6*ac[0]: r.append(SR/k)
    return np.array(r)
for p in sys.argv[1:]:
    x=ler(p); pp=pitch(x); semis=12*np.log2(pp/np.median(pp))
    print(p, "dur %.2f"%(len(x)/SR), "mediana %.0f Hz"%np.median(pp), "faixa(10-90) %.0f-%.0f"%(np.percentile(pp,10),np.percentile(pp,90)), "desvio semitons %.1f"%semis.std(), "voz %.0f%%"%(100*len(pp)*441/len(x)))
