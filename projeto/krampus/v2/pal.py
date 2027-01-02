import json,sys,os,subprocess,numpy as np
B='/tmp/claude-0/s/651813703852/scratchpad/'
from faster_whisper import WhisperModel
m=WhisperModel(B+'wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=1);R={}
for n in sys.argv[2:]:
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',B+f'k25/v/{n}.mp3','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32);s,_=m.transcribe(a,language='pt',word_timestamps=True);R[n]=[(w.word.strip(),round(float(w.start),2),round(float(w.end),2)) for x in s for w in x.words];print(n,round(len(a)/16000,2),' '.join(f'{w}@{a}' for w,a,b in R[n]))
json.dump(R,open(B+f'k25/w{sys.argv[1]}.json','w'),ensure_ascii=False)
