import sys;_P='/caminho/do/projeto/nv/';sys.path.insert(0,_P)
from concurrent.futures import ThreadPoolExecutor as T
A='c7d997eba056434d8ba3dd1b8dec560e';H='4d72497e3ceb4c75a7c5563900975afd';D='d0a1020822f64d07905bd4f4cb37fba9'
L=dict(
n1="[voz baixa, conversando com um amigo, lembrando] Minha mãe me fez prometer uma coisa só: nunca deixar ninguém ver a cor do meu sangue. [pausa curta] É... eu não aguentei nem um dia.",
h1="[sussurrando, ameaçador, lento, sorrindo] Finalmente... encontramos você.",
n2="[voz baixa, ainda sem acreditar] Naquela noite, eu descobri que a minha mãe era uma vampira.",
n3="[conversando, tenso] E ela me levou pra um lugar... de onde ninguém sai sem permissão.",
n4="[voz baixa, surpreso, emocionado] Era o meu pai. [pausa curta] E atrás, estava escrito...",
p1="[voz grave, distante, sombria, lenta] Meu filho... [pausa] Não confie na sua mãe. [pausa curta] Ela não salvou você.",
n5="[voz baixa, tenso, quase sussurrando] O que ele me contou depois... tá no episódio completo.")
P=_P+'k37/'
from tts import tts
J_=[(t,dict(n=A,h=H,p=D)[n[0]],P+f'v/{n}_{k}.mp3') for n,t in L.items() for k in range(3)]
with T(6) as x: list(x.map(lambda a:tts(*a),J_))
import subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel(_P+'wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=2);W={}
for _,_,p in J_:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    w=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words];k=p.split('/')[-1][:-4];W[k]=w;e=np.abs(x);on=np.nonzero(np.convolve(e,np.ones(400)/400,'same')>.012)[0];W[k+'_lim']=[round(float(on[0]/16000),3),round(float(on[-1]/16000),3)] if len(on) else [0,len(x)/16000];print(k,W[k+'_lim'],round(float(np.sqrt((x**2).mean())),3),' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w.json','w'))
