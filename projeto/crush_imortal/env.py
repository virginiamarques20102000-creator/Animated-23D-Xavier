import json,subprocess,numpy as np
S=json.load(open('seq.json'));O={}
for k,_,tp,af in S:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'v/{k}.mp3','-af',f'atempo={tp}'+(','+af if af else ''),'-f','f32le','-ac','1','-ar','24000','-'],capture_output=True).stdout,np.float32);h=400;n=len(x)//h;R=[]
    for i in range(n):
        s=x[max(0,i*h-200):i*h+h+200];r=float(np.sqrt((s**2).mean()));F=np.abs(np.fft.rfft(s*np.hanning(len(s)),1024));f=np.arange(len(F))*24000/1024;m=(f>250)&(f<4000);c=float((F[m]*f[m]).sum()/(F[m].sum()+1e-9));R.append([r,c])
    R=np.array(R);a=R[:,0]/np.percentile(R[:,0],95);a=np.clip((a-.10)/.9,0,1.05)**.75;k3=np.array([.25,.5,.25]);a=np.convolve(a,k3,'same');l=np.clip((R[:,1]-1150)/650,-1,1);l=np.convolve(l,np.ones(5)/5,'same');O[k]=[[round(float(p),2),round(float(q),2)] for p,q in zip(a,l)];O[k+'_d']=len(x)/24000
json.dump(O,open('env.json','w'))
