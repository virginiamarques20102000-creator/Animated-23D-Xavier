import numpy as np,subprocess,json,glob,sys
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=4);W={}
for p in sorted(glob.glob('k29/v/*.mp3')):
    n=p.split('/')[-1][:-4];x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    s=[w for g in m.transcribe(x,language='pt',beam_size=1,word_timestamps=True)[0] for w in g.words];W[n]=[(w.word.strip(),round(float(w.start),3),round(float(w.end),3)) for w in s];print(n,round(len(x)/16000,2),' '.join(w.word.strip() for w in s))
json.dump(W,open('k29/w.json','w'))
