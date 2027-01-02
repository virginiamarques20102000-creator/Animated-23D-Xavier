import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4';A='8543f13c6de54078996714f7df48ed5d'
L=dict(
n0="[voz grave, baixo, tenso, falando perto do microfone] Tem uma luz acesa lá embaixo. [pausa curta] Essa cidade tá debaixo d'água faz vinte anos.",
n1="[voz grave, sério, lembrando com dor] Eu nasci aqui. Quando fecharam a represa, todo mundo foi embora. Minha avó... falou que não ia.",
n2="[voz grave, carinhoso, com saudade, quase sorrindo] Ela tinha uma mania. Não apagava a luz da cozinha enquanto faltasse alguém pra chegar. Podia ser três da manhã.",
v0="[avó idosa, muito carinhosa, aliviada, sorrindo] Entra, meu filho. Só faltava você.",
n3="[voz grave, gelado, devagar, assustado] Seu Antônio tava na janela. A dona Célia também. [pausa] Eu fui no enterro dos dois.",
n4="[voz grave, baixo, com medo, devagar] A mesa tava posta. Só tinha uma cadeira vazia.",
s0="[sussurrando, apavorado, voz tremendo, quase chorando] Vó?... Vó?",
v1="[avó idosa, sussurrando, doce, bem devagar, calma demais] Agora... chegou todo mundo.")
P='/tmp/claude-0/s/651813703852/scratchpad/nv/k32/'
from tts import tts
J=[(t,A if n[0]=='v' else N,P+f'v/{n}_{k}.mp3') for n,t in L.items() for k in range(3)]
with T(6) as x: list(x.map(lambda a:tts(*a),J))
import subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=2);W={}
for _,_,p in J:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    w=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words];k=p.split('/')[-1][:-4];W[k]=w;print(k,round(len(x)/16000,1),w[0][1:] if w else 0,w[-1][2] if w else 0,' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w.json','w'))
