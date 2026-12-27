import sys;sys.path.insert(0,'../ld/w')
from tts import tts
import concurrent.futures as c
T='[lendo uma carta, voz baixa, trêmula, emocionada] Se essa carta for verdade... [pausa] o meu filho não morreu. [pausa] [firme, desconfiada, voz baixa] E alguém nesta família sempre soube.'
V={'A':'74f28613269e48d19d001f0c39e901dc','B':'8543f13c6de54078996714f7df48ed5d'}
with c.ThreadPoolExecutor(4) as e: list(e.map(lambda a:tts(T,V[a[0]],f'voz/{a[0]}{a[1]}.mp3'),[(v,k) for v in V for k in(0,1)]))
from faster_whisper import WhisperModel
import subprocess,numpy as np
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
for v in V:
  for k in(0,1):
    f=f'voz/{v}{k}.mp3';s,_=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32),language='pt',word_timestamps=True);w=[(x.word,round(x.start,2),round(x.end,2)) for g in s for x in g.words]
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32);P=[]
    for i in range(0,len(a)-1024,800):
        x=a[i:i+1024];x=x-x.mean()
        if x.std()<.02: continue
        r=np.correlate(x,x,'full')[1023:];j=40+np.argmax(r[40:230]);r[j]>.5*r[0] and P.append(16000/j)
    print(f,round(len(a)/16000,2),'Hz',round(np.median(P)),w)
