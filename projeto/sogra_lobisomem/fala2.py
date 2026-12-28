import sys;sys.path.insert(0,'/caminho/do/projeto')
from concurrent.futures import ThreadPoolExecutor as T
C='bb27d655555e49ff92fec40f478066d4';Z='74f28613269e48d19d001f0c39e901dc';D='2bf749e76d584f7ca9688117e7aff52d';F='7d10631996b34312823758ed8fc41681';G_='4d72497e3ceb4c75a7c5563900975afd'
L=dict(
v5="[nervoso, sem graça] Vai com jeito, que eu sou sensível!",
u4="[tranquila, debochada] No começo ele trava, mãe. Depois ele solta.",
u1="[tranquila, carinhosa] Relaxa, amor. Ela faz isso com todos.",
u2="[calma, fria, sinistra] Calma... Ela sempre deixa um pedaço pra mim.",
u3="[doce, debochada] Agora falta a minha avó. Ela não come faz tempo.")
P='/caminho/do/projeto/k36/'
from tts import tts
J_=[(t,dict(v=C,n=C,l=D,u=F,b=G_)[n[0]],P+f'v/{n}_{k}.mp3') for n,t in L.items() for k in range(3)]
with T(6) as x: list(x.map(lambda a:tts(*a),J_))
import subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=3);W=json.load(open(P+'w.json'))
for _,_,p in J_:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    w=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words];k=p.split('/')[-1][:-4];W[k]=w;e=np.abs(x);on=np.nonzero(np.convolve(e,np.ones(400)/400,'same')>.012)[0];W[k+'_lim']=[round(on[0]/16000,3),round(on[-1]/16000,3)] if len(on) else [0,len(x)/16000];print(k,W[k+'_lim'],round(float(np.sqrt((x**2).mean())),3),' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w.json','w'))
