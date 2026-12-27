import sys;sys.path.insert(0,'/caminho/do/projeto')
from concurrent.futures import ThreadPoolExecutor as T
C='bb27d655555e49ff92fec40f478066d4';Z='74f28613269e48d19d001f0c39e901dc';D='3ff33ef27093402a961bdbb739026ef7'
L=dict(
d5="[calmo, educado, simpático] Qual o tamanho do senhor?",
d6="[calmo, educado, sinistro] No começo incomoda... depois acostuma.",
n4="[sussurrando, voz próxima, com medo] Vampiro não aparece no espelho. A minha cadeira tá vazia... mas ele aparece.",
v6="[desesperado, gritando de dor] Ai! Meu pé! Tá queimando o meu pé!",
d7="[calmo, simpático, sinistro] Voltei... Faltou o de trás.")
P='/caminho/do/projeto/k35/'
from tts import tts
J_=[(t,dict(v=C,n=C,z=Z,d=D)[n[0]],P+f'v/{n}_{k}.mp3') for n,t in L.items() for k in range(3)]
with T(6) as x: list(x.map(lambda a:tts(*a),J_))
import subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=3);W=json.load(open(P+'w.json'))
for _,_,p in J_:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    w=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words];k=p.split('/')[-1][:-4];W[k]=w;e=np.abs(x);on=np.nonzero(np.convolve(e,np.ones(400)/400,'same')>.012)[0];W[k+'_lim']=[round(on[0]/16000,3),round(on[-1]/16000,3)] if len(on) else [0,len(x)/16000];print(k,W[k+'_lim'],round(float(np.sqrt((x**2).mean())),3),' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w.json','w'))
