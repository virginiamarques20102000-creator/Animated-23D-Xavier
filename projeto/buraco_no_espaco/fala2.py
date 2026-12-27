import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv')
from concurrent.futures import ThreadPoolExecutor as T
C='bb27d655555e49ff92fec40f478066d4';J='74f28613269e48d19d001f0c39e901dc';D='0b12d715e4c741399594fccb12d4bbe2'
L=dict(
n1="[voz próxima, conversando, cansado, irônico] Primeiro dia no emprego... e eu tô pendurado no espaço, segurando uma mangueira.",
n2="[voz próxima, baixo, desconfiado] Eu olho pra cima... e o céu tá apagando.",
n3="[sussurrando, voz próxima, com muito medo] Ele é maior que um planeta... e tá olhando pra mim.",
n4="[voz próxima, ofegante, desesperado] Eu não olho pra trás. Eu só vou!",
n5="[sussurrando, voz próxima, tremendo] Silêncio... Acho que ele foi embora.",
c03="[esforço físico, irritado, ofegante] Jurema, é muito maior do que eu esperava!")
P='/tmp/claude-0/s/651813703852/scratchpad/nv/k33/'
from tts import tts
J_=[(t,dict(c=C,n=C,j=J,d=D)[n[0]],P+f'v/{n}_{k+3}.mp3') for n,t in L.items() for k in range(3)]
with T(6) as x: list(x.map(lambda a:tts(*a),J_))
import subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=3);W={}
for _,_,p in J_:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    w=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words];k=p.split('/')[-1][:-4];W[k]=w;e=np.abs(x);on=np.nonzero(np.convolve(e,np.ones(400)/400,'same')>.012)[0];W[k+'_lim']=[round(on[0]/16000,3),round(on[-1]/16000,3)] if len(on) else [0,len(x)/16000];print(k,W[k+'_lim'],round(float(np.sqrt((x**2).mean())),3),' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w2.json','w'))
