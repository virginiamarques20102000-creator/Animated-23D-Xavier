import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv')
from concurrent.futures import ThreadPoolExecutor as T
C='bb27d655555e49ff92fec40f478066d4';Z='74f28613269e48d19d001f0c39e901dc';S='8543f13c6de54078996714f7df48ed5d'
L=dict(
v1="[abafado, sufocado, fazendo força, assustado] Tá muito apertado aqui dentro!",
z1="[mulher madura, calma, seca, sem paciência] Empurra com força, que sai.",
z2="[mulher madura, seca, debochada] Primeira vez?",
v2="[assustado, sem graça] Dá pra ver?",
z3="[seca, debochada] Tá tremendo todo.",
n1="[voz próxima, conversando, cansado, irônico] Eu morri faz três dias... e já arrumei uma chefe.",
z4="[ensinando, séria, firme] Regra número um: não morde... Chupa.",
v3="[preocupado, baixo] E se eu engasgar?",
z5="[seca, calma] Respira pelo nariz.",
v4="[eufórico, gritando, rindo] Tá subindo! Tá subindo!",
z6="[gritando de longe, debochada] Agora segura, que homem novo desce rápido!",
v5="[gritando de pavor, caindo] Aaaaaaah!",
z7="[sussurrando, séria] Sem ela deixar... você não entra.",
v6="[tímido, educado, nervoso] Moça... posso botar só a cabeça?",
s1="[idosa, doce, animada] Pode vir inteiro, meu filho! Faz tempo que não vem ninguém.",
n2="[sussurrando, voz próxima, nervoso] Eu abro a boca... fecho o olho... e vou.",
s2="[idosa, tranquila, curiosa] Já botou?",
v7="[abafado, sem graça] Já.",
s3="[idosa, decepcionada, seca] Nem senti.",
s4="[idosa, baixa, sombria, ameaçadora] Agora... é a minha vez.",
v8="[apavorado, voz tremendo] Isso tudo?!",
s5="[idosa, doce, sinistra, calma] Relaxa... Dói só na entrada.",
v9="[abafado, cansado, desanimado] Tá muito apertado aqui dentro.",
z8="[irritada, indignada] De novo?!")
P='/tmp/claude-0/s/651813703852/scratchpad/nv/k34/'
from tts import tts
J_=[(t,dict(v=C,n=C,z=Z,s=S)[n[0]],P+f'v/{n}_{k}.mp3') for n,t in L.items() for k in range(3)]
with T(6) as x: list(x.map(lambda a:tts(*a),J_))
import subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=3);W={}
for _,_,p in J_:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    w=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words];k=p.split('/')[-1][:-4];W[k]=w;e=np.abs(x);on=np.nonzero(np.convolve(e,np.ones(400)/400,'same')>.012)[0];W[k+'_lim']=[round(on[0]/16000,3),round(on[-1]/16000,3)] if len(on) else [0,len(x)/16000];print(k,W[k+'_lim'],round(float(np.sqrt((x**2).mean())),3),' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w.json','w'))
