import json,sys,os,subprocess,numpy as np;os.chdir('/tmp/claude-0/s/651813703852/scratchpad/ia')
from faster_whisper import WhisperModel
m=WhisperModel('/tmp/claude-0/s/651813703852/scratchpad/wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=3);R={}
for n in sys.argv[1:]:
    s,_=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'../p6/v/{n}.mp3','-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32),language='pt',word_timestamps=True);R[n]=[(w.word.strip(),round(w.start,2),round(w.end,2)) for x in s for w in x.words];print(n,R[n])
json.dump({k:[(a,float(b),float(c)) for a,b,c in v] for k,v in R.items()},open('../p7/palavras.json','w'),ensure_ascii=False)
