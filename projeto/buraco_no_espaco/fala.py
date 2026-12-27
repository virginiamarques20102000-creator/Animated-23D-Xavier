import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv')
from concurrent.futures import ThreadPoolExecutor as T
C='bb27d655555e49ff92fec40f478066d4';J='74f28613269e48d19d001f0c39e901dc';D='0b12d715e4c741399594fccb12d4bbe2'
L=dict(
c01="[tenso, ofegante, falando no rádio] Central, tem um buraco enorme na minha frente!",
j01="[mulher madura, calma, entediada, seca] Tá abrindo?",
c02="[assustado, ofegante] Tá! Cada vez mais!",
j02="[calma, seca, como quem dá um conselho óbvio] Então não enfia nada aí dentro.",
c03="[esforço físico, irritado, ofegante] Eu só vim trocar essa mangueira! É muito maior do que eu esperava!",
j03="[calma, paciente, ensinando] Pega com as duas mãos... e encaixa devagar.",
c04="[fazendo força, gritando] Não entra!",
j04="[seca, sem paciência] Cospe.",
c05="[indignado, gritando] Eu tô de capacete, Jurema!",
c06="[aliviado, comemorando, ofegante] Entrou!",
j05="[calma, decepcionada, seca] Já? Aqui eu nem senti.",
c07="[baixo, com medo, devagar] Central... tem uma coisa chupando as estrelas.",
j06="[curiosa, seca] Todas?",
c08="[com medo, impressionado] Uma atrás da outra. Nem para pra respirar.",
j07="[admirada, calma, devagar] Isso é talento.",
d01="[voz de demônio, muito grave, lento, ameaçador] Caio... eu vou te comer.",
c09="[desesperado, gritando] Central, ele falou que vai me comer!",
j08="[interessada, calma] E ele é bonito?",
c10="[desesperado, gritando] Ele tem oito chifres!",
j09="[seca, com desprezo] Meu ex tinha mais.",
c11="[gritando, fugindo, ofegante] Abre que eu vou entrar com tudo!",
j10="[alarmada pela primeira vez] Por trás não, que é apertado!",
c12="[gritando, decidido] Agora vai por trás mesmo!",
c13="[sem ar, exausto, aliviado] Pronto... Tô todo dentro.",
d02="[sussurrando, muito grave, demônio, divertido] Cabe mais um?",
c14="[baixo, apavorado, voz tremendo] Central... agora eu tô dentro do buraco.")
P='/tmp/claude-0/s/651813703852/scratchpad/nv/k33/'
from tts import tts
J_=[(t,dict(c=C,j=J,d=D)[n[0]],P+f'v/{n}_{k}.mp3') for n,t in L.items() for k in range(3)]
with T(6) as x: list(x.map(lambda a:tts(*a),J_))
import subprocess,numpy as np,json
from faster_whisper import WhisperModel
m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=3);W={}
for _,_,p in J_:
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
    w=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words];k=p.split('/')[-1][:-4];W[k]=w;e=np.abs(x);on=np.nonzero(np.convolve(e,np.ones(400)/400,'same')>.012)[0];W[k+'_lim']=[round(on[0]/16000,3),round(on[-1]/16000,3)] if len(on) else [0,len(x)/16000];print(k,W[k+'_lim'],round(float(np.sqrt((x**2).mean())),3),' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w.json','w'))
