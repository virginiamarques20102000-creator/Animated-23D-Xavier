import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4'
L=dict(
n0="[voz grave, baixo, tenso, falando perto do microfone, respiração curta] Já sumiram onze estrelas desde que eu saí da nave... e agora sumiu Marte.",
n1="[voz grave, tenso, tentando manter a calma] Eu tô sozinho aqui fora, preso por um cabo, e esse conserto era pra levar dez minutos.",
n2="[voz grave, contando uma lembrança boa, carinhoso, com saudade] Quando eu era pequeno, meu pai deitava comigo no quintal, e a gente ficava contando estrela, até minha mãe chamar pra jantar. Ele falava que estrela não some assim, de uma hora pra outra.",
n3="[voz grave, gelado, devagar, entendendo agora] E não some mesmo. Tem alguma coisa... passando na frente delas.",
n4="[voz grave, baixo, estranhando] Aí o rádio ligou sozinho.",
p0="[voz de pai, carinhoso, calmo, chamando o filho pequeno de longe] Caio, vem pra dentro, filho. Já tá tarde.",
n5="[voz muito grave, seco, gelado, quase sem ar] Meu pai morreu faz seis anos.",
n6="[voz grave, desespero crescendo, mais rápido] Eu olhei pra Terra, e as luzes das cidades estavam apagando. Puxei o cabo pra voltar pra nave, e ele veio solto na minha mão.",
n7="[voz grave, baixo, devagar, com um fio de esperança] Foi aí que acenderam duas luzes lá no fundo, uma do lado da outra. Eu achei que eram as estrelas voltando.",
s0="[sussurrando, apavorado, voz tremendo, quase sem ar] Elas... piscaram.")
P='/tmp/claude-0/s/651813703852/scratchpad/nv/k31/'
from tts import tts
J=[(t,N,P+f'v/{n}_{k}.mp3') for n,t in L.items() for k in range(3)]
with T(6) as x: list(x.map(lambda a:tts(*a),J))
import subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=2);W={}
for _,_,p in J:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    w=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words];f=[]
    for i in range(0,len(x)-1024,800):
        y=x[i:i+1024]
        if (y**2).mean()<2e-4: continue
        r=np.correlate(y,y,'full')[1023:];a=r[40:260];j=a.argmax()+40
        if r[j]>.45*r[0]: f.append(16000/j)
    k=p.split('/')[-1][:-4];W[k]=w;print(k,round(len(x)/16000,1),'tom',round(np.median(f)) if f else 0,'var',round(float(np.std(f))) if f else 0,' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w.json','w'))
