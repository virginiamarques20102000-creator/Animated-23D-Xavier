import sys;sys.path.insert(0,'@RAIZ@')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4';K='44226052eddf41019439acfc24849931';F1='b435d95fd73a4e28b270083ecfe3b9f6';F2='c0b36b20117f4ae9ad4c8eef523fa3da'
L=dict(
n0=(N,"[voz grave, falando perto, baixo, tenso, contando algo que está acontecendo com ele agora] O homem da câmera quatro está de cara pra parede do elevador faz quarenta minutos. Eu já fui lá duas vezes... e o elevador está vazio."),
n1=(N,"[voz grave, contando, natural, incomodado] Eu sou porteiro da noite. Quando voltei pra portaria, ele continuava na tela... só que virado pra câmera."),
s0=(N,"[sussurrando, tremendo de medo, quase sem voz, ofegante] É defeito... só pode ser defeito."),
n2=(N,"[voz grave, assustado, o medo crescendo] Depois ele apareceu na garagem, na escada, e no corredor aqui do lado. Eu tranquei a porta... e ele sumiu de todas as telas."),
n3=(N,"[voz grave, abalado, devagar, gelado] De manhã, o síndico viu a gravação, e me perguntou quem era o homem que passou a noite atrás da minha cadeira."))
P='@RAIZ@/k29/'
if __name__=='__main__':
    from tts import tts
    J=[(t,v,P+f'v/{n}_{k}.mp3') for n,(v,t) in L.items() for k in range(3)]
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
