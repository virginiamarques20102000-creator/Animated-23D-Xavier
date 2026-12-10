import sys,glob,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
for f in sorted(glob.glob(sys.argv[1])):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
    fr=160; e=np.array([np.sqrt((a[i:i+fr]**2).mean()) for i in range(0,len(a)-fr,fr)]); on=e>e.max()*0.06
    idx=np.where(on)[0]; gaps=[]; 
    if len(idx): 
        run=0
        for v in on[idx[0]:idx[-1]]:
            if not v: run+=1
            else:
                if run*10>=200: gaps.append(run*10)
                run=0
    print(f.split('/')[-1],'%.2fs'%(len(a)/16000),'pausas>200ms:',gaps,'|',' '.join(s.text for s in m.transcribe(a,language='pt')[0]).strip())
