import sys;sys.path.insert(0,'@RAIZ@')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4';K='44226052eddf41019439acfc24849931';F1='b435d95fd73a4e28b270083ecfe3b9f6';F2='c0b36b20117f4ae9ad4c8eef523fa3da'
L=dict(
n0=(N,"[voz grave, sério, falando perto, como quem avisa] Você nasceu em dezembro? Então pega uma foto antiga do seu aniversário. [pausa curta] Não olha pra você. Olha pra quem está atrás."),
n1=(N,"[voz grave, lembrando, com saudade] Eu faço aniversário dia vinte e sete. Todo ano minha mãe tirava uma foto minha, na mesma mesa. E falava sempre a mesma coisa:"),
m0=(F2,"[carinhosa, voz de mãe, tentando esconder o medo] Apaga a vela, meu filho... e não olha pra trás."),
n2=(N,"[triste, voz grave, devagar] Ela morreu em março. Semana passada, eu abri o álbum."),
n3=(N,"[assustado, voz grave, devagar, cada vez mais tenso] Na foto dos meus dezoito anos, tem um homem no fundo do quintal. Na dos vinte e cinco, ele está na porta da cozinha. Na dos trinta e dois... ele está com a mão na minha cadeira."),
s0=(N,"[sussurrando, tremendo de medo, respiração ofegante] É algum tio... deve ser algum tio meu..."),
n4=(N,"[aterrorizado, voz baixa e grave, lendo devagar] Atrás da última foto, minha mãe escreveu: ele anda um pouco todo ano. Só para quando alguém está olhando. [pausa] Era por isso que ela tirava a foto."),
n5=(N,"[tenso, voz grave, contando] Este ano, não tinha ninguém pra olhar. Apoiei o celular na estante, liguei o temporizador, e sentei."),
k0=(F2,"[sussurrando, fria, muito devagar, sorrindo] Apaga a vela... meu filho."),
s1=(N,"[sussurrando, desesperado, tremendo, quase chorando] Não olha pra trás... não olha... não olha..."),
n6=(N,"[aliviado, ofegante, voz grave] O flash disparou. Eu olhei a foto, e não tinha ninguém atrás de mim. Eu até ri."),
n7=(N,"[a voz muda, gelado, devagar, voz grave] Só que a foto foi tirada de cima. Bem perto do meu rosto. [pausa] E eu tinha deixado o celular na estante."),
n8=(N,"[sério, voz grave, muito perto, quase sussurrando] Agora olha a sua foto de novo. Quem foi que tirou?"))
P='@RAIZ@/k29/'
if __name__=='__main__':
    from tts import tts
    J=[(t,v,P+f'v/{n}_{k}.mp3') for n,(v,t) in L.items() for k in range(3 if n[0] in 'smk' else 2)]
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
