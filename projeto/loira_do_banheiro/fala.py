import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4';K='44226052eddf41019439acfc24849931';F1='b435d95fd73a4e28b270083ecfe3b9f6';F2='c0b36b20117f4ae9ad4c8eef523fa3da'
L=dict(
n0=(N,"[assustado, voz grave, contando o que viveu] Bateram três vezes na porta do banheiro, do lado de dentro, e eu tinha acabado de trancar a escola vazia."),
n1=(N,"[voz grave, confessando] Eu era o vigia. Fazia dois meses que eu escutava descarga de madrugada, e dizia pra mim mesmo que era cano velho."),
n2=(N,"[voz grave, arrependido] Naquela noite eu quis mostrar que não tinha medo. Entrei, olhei no espelho e falei:"),
s4=(N,"[debochado, rindo baixo, provocando] Ô Loira... aparece, que eu quero te ver."),
n3=(N,"[tenso, devagar] A luz caiu. Quando voltou, tinha uma mulher de costas lá no fundo, empurrando a última porta com as duas mãos."),
s0=(N,"[sussurrando, tremendo de medo, respiração ofegante] É cansaço... eu não dormi direito... é só cansaço."),
n4=(N,"[assustado, voz baixa e grave] Perguntei se ela precisava de ajuda. Ela virou o rosto, e eu vi o algodão no nariz."),
l0=(F2,"[sussurrando, desesperada, com raiva e medo] Por que você me chamou? Eu não posso sair daqui!"),
n5=(N,"[aterrorizado, devagar] Aí eu olhei pra porta. Ela estava abrindo, e ninguém estava segurando."),
k0=(N,"[debochado, rindo baixo, provocando] Aparece... que eu quero te ver."),
s1=(N,"[sussurrando, desesperado, tremendo, chorando] Fecha... fecha, pelo amor de Deus... [gritando] fecha essa porta!"),
n6=(N,"[ofegante, voz grave, aliviado] Nós dois empurramos até a tranca bater. Ela contou que era professora, e que segurava aquela porta desde noventa e quatro."),
n7=(N,"[triste, voz grave, devagar] Depois ela olhou pras próprias mãos, olhou pra mim, e começou a chorar."),
l1=(F2,"[chorando baixinho, aliviada, com culpa] Me desculpa... eu preciso ir pra casa."),
s3=(N,"[desesperado, tremendo, quase chorando] Moça, espera... Moça! Eu também tenho família, moça! Volta!"),
n8=(N,"[cansado, triste, voz grave, devagar] Eu não sei quanto tempo faz. Minha barba cresceu, e eu continuo com as duas mãos nessa porta."),
n9=(N,"[sério, cansado, voz grave, pedindo] Por isso eu te peço uma coisa. Quando alguém chamar a Loira do Banheiro no espelho, quem vai escutar sou eu."),
s2=(N,"[sussurrando, exausto, bem devagar] E eu estou muito cansado."))
P='/tmp/claude-0/s/651813703852/scratchpad/k29/'
if __name__=='__main__':
    from fala4 import tts
    J=[(t,v,P+f'v/{n}_{k}.mp3') for n,(v,t) in L.items() for k in range(3 if n[0] in 'sl' else 2)]
    with T(6) as x: list(x.map(lambda a:tts(*a),J))
    import subprocess,numpy as np,json,glob
    from faster_whisper import WhisperModel
    m=WhisperModel('wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=4);W={}
    for _,_,p in J:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32)
        w=[[z.word.strip(),round(float(z.start),2),round(float(z.end),2)] for s in m.transcribe(x,language='pt',beam_size=3,word_timestamps=True)[0] for z in s.words]
        # variação de tom (autocorrelação)
        f=[]
        for i in range(0,len(x)-1024,800):
            y=x[i:i+1024]
            if (y**2).mean()<2e-4: continue
            r=np.correlate(y,y,'full')[1023:];a=r[40:260];j=a.argmax()+40
            if r[j]>.45*r[0]: f.append(16000/j)
        k=p.split('/')[-1][:-4];W[k]=w;print(k,round(len(x)/16000,1),'tom',round(np.median(f)) if f else 0,'var',round(float(np.std(f))) if f else 0,' '.join(q[0] for q in w),flush=True);json.dump(W,open(P+'w.json','w'))
