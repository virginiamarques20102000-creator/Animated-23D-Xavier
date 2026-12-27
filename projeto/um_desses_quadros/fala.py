import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4'
L=dict(
n0="[voz grave, falando perto, baixo, tenso, contando um segredo] Um desses quadros não é um quadro, e eu passei três noites dormindo do lado dele sem perceber. Vê se você descobre qual é, antes do final.",
n1="[voz grave, contando uma lembrança, calmo, um pouco triste] Essa casa era da minha avó. Quando ela morreu, eu vim separar as coisas dela. E como a luz já estava cortada, eu andava pela casa com uma vela.",
n2="[voz grave, baixo, o medo começando a crescer] Na primeira noite, eu ouvi alguém respirando no corredor, e achei que era o vento na janela quebrada. Na segunda, eu acordei com a vela apagada, e tinha marca de dedo na parede, bem do lado de uma moldura.",
n3="[voz grave, tenso, contando devagar] Aí eu liguei pra minha mãe, e perguntei quem eram as pessoas dos retratos. Ela foi falando um por um: meu avô, minha tia Célia, meus dois primos, e o padrinho dela. Cinco pessoas.",
n4="[voz grave, muito tenso, baixo] Eu voltei no corredor... e contei de novo.",
s0="[sussurrando, apavorado, voz tremendo, quase sem ar] Tem... seis.",
n5="[voz muito grave, gelado, devagar, quase sussurrando] Quando eu cheguei perto do último, vi que ele não tinha vidro. E atrás da moldura... também não tinha parede.")
P='/tmp/claude-0/s/651813703852/scratchpad/nv/k30/'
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
