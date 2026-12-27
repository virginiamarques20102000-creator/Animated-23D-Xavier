import sys;sys.path.insert(0,'/caminho/do/projeto')
from concurrent.futures import ThreadPoolExecutor as T
C='bb27d655555e49ff92fec40f478066d4';Z='74f28613269e48d19d001f0c39e901dc';D='3ff33ef27093402a961bdbb739026ef7'
L=dict(
d1="[calmo, educado, sinistro] Segura ele... que agora vai entrar tudo.",
v1="[apavorado, gritando] Você falou que era só a pontinha!",
z1="[mulher madura, seca, debochada] Todo mundo fala isso.",
n1="[voz próxima, conversando, cansado, irônico] Eu quebrei o dente numa velhinha.",
n2="[voz próxima, tenso, preocupado] Vampiro sem dente não come... e o sol nasce em cinco minutos.",
d2="[educado, calmo] Então tem que ser rapidinho.",
z2="[mulher madura, seca, debochada] Com ele, sempre é.",
v2="[confiante, orgulhoso] Eu quero a maior.",
z3="[seca, sem paciência] Pega a média. A grande você não sabe usar.",
n3="[sussurrando, voz próxima, com medo] Cada dente ali era de alguém... e a última etiqueta tem a data de hoje.",
v3="[indignado, assustado, gritando] Você me vendeu?!",
z4="[seca, calma, debochada] Claro que não. Aluguei por hora.",
d3="[sussurrando, sombrio, lento, ameaçador] Relaxa... Na primeira vez, todo mundo grita.",
v4="[ofegante, baixo, com medo] Acabou?",
d4="[calmo, simpático, sinistro] Faltou o de trás.",
v5="[apavorado, gritando] O de trás não!")
P='/caminho/do/projeto/k35/'
from tts import tts
J_=[(t,dict(v=C,n=C,z=Z,d=D)[n[0]],P+f'v/{n}_{k}.mp3') for n,t in L.items() for k in range(3)]
with T(6) as x: list(x.map(lambda a:tts(*a),J_))
import subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=3);W={}
for _,_,p in J_:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    w=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words];k=p.split('/')[-1][:-4];W[k]=w;e=np.abs(x);on=np.nonzero(np.convolve(e,np.ones(400)/400,'same')>.012)[0];W[k+'_lim']=[round(on[0]/16000,3),round(on[-1]/16000,3)] if len(on) else [0,len(x)/16000];print(k,W[k+'_lim'],round(float(np.sqrt((x**2).mean())),3),' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w.json','w'))
