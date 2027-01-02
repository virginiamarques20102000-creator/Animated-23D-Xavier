import json,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor as TP
import os;PF=os.environ.get('PF','l_')
Q=json.load(open(PF+'tempo.json'))
def um(h):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f"v/{h['arq']}.mp3",'-af',f"atempo={h['tp']}"+(','+h['af'] if h['af'] else ''),'-f','f32le','-ac','1','-ar','24000','-'],capture_output=True).stdout,np.float32);k=400;n=len(x)//k;R=[]
    for i in range(n):
        s=x[max(0,i*k-200):i*k+k+200];r=float(np.sqrt((s**2).mean()));F=np.abs(np.fft.rfft(s*np.hanning(len(s)),1024));f=np.arange(len(F))*24000/1024;m=(f>250)&(f<4000);R.append([r,float((F[m]*f[m]).sum()/(F[m].sum()+1e-9))])
    R=np.array(R);a=R[:,0]/np.percentile(R[:,0],95);a=np.clip((a-.10)/.9,0,1.05)**.75;a=np.convolve(a,[.25,.5,.25],'same');l=np.convolve(np.clip((R[:,1]-1150)/650,-1,1),np.ones(5)/5,'same');return h['i'],[[round(float(p),2),round(float(q),2)] for p,q in zip(a,l)]
with TP(4) as t: json.dump(dict(t.map(um,Q['F'])),open(PF+'env.json','w'))
