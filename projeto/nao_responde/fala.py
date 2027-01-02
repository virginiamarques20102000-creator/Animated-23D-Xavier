import sys;sys.path.insert(0,'@RAIZ@')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4';K='44226052eddf41019439acfc24849931';F1='b435d95fd73a4e28b270083ecfe3b9f6';F2='c0b36b20117f4ae9ad4c8eef523fa3da'
L=dict(
n0=(N,"[voz grave, falando perto, sério, como quem avisa um amigo] Se você tem entre dezoito e vinte e cinco anos, e já acordou de madrugada ouvindo alguém te chamar... eu espero que você não tenha respondido."),
k0=(F2,"[mãe chamando de longe, voz arrastada, cantada, estranha] Caio... Caio, vem cá."),
n1=(N,"[voz grave, contando, natural] Eu respondi. Tinha vinte e um, morava com a minha mãe, e a voz era dela, vindo da cozinha."),
j0=(N,"[com sono, falando alto para outro cômodo] Já vou, mãe!"),
n2=(N,"[voz grave, desconfiado, devagar, o medo chegando] Quando passei pelo quarto... ela estava dormindo."),
n3=(N,"[voz grave, contando] De manhã eu contei isso rindo. [fica sério] Ela largou o prato na pia, e perguntou quantas vezes ele tinha chamado."),
n4=(N,"[voz grave, sombrio, contando um segredo de família] Foi aí que ela me contou do meu bisavô. Pra não perder a terra, ele prometeu a um demônio uma pessoa de cada geração da família. Sempre entre dezoito e vinte e cinco anos."),
n5=(N,"[voz grave, triste, com raiva contida] Meu tio Jorge respondeu com dezenove. Pra mim, sempre disseram que ele tinha ido morar em São Paulo."),
n6=(N,"[assustado, voz grave, cada vez mais tenso] Daquele dia em diante, ele me chamou toda noite. Primeiro da cozinha. Depois do corredor. Depois, encostado na porta do meu quarto, com a voz da minha mãe."),
k1=(F2,"[sussurrando, doce e fria, muito devagar] Abre pra mim... meu filho."),
s0=(N,"[sussurrando, tremendo de medo, quase chorando, ofegante] Não é ela... não é ela... não é ela..."),
n7=(N,"[voz grave, exausto] Eu dormia com o travesseiro no ouvido, contando quanto faltava pra passar da idade."),
n8=(N,"[aliviado, voz grave, sorrindo] Ontem eu fiz vinte e seis. Minha mãe me abraçou e chorou. A gente achou que tinha acabado."),
n9=(N,"[gelado, voz grave, muito devagar, quase sussurrando] De madrugada, ele chamou de novo. Do lado da minha cama. [pausa] Só que chamou o meu irmão... que fez dezoito em agosto."),
k2=(F2,"[mãe chamando de longe, voz arrastada, cantada, estranha] Lucas... Lucas, vem cá."),
na=(N,"[apavorado, voz grave, quase sem voz] E do outro quarto, eu escutei ele responder."),
b0=(K,"[jovem, com sono, falando alto para outro cômodo] Já vou, mãe!"))
P='@RAIZ@/k29/'
if __name__=='__main__':
    from tts import tts
    J=[(t,v,P+f'v/{n}_{k}.mp3') for n,(v,t) in L.items() for k in range(3 if n[0] in 'smkjb' else 2)]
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
