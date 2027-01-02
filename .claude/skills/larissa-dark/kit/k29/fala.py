import sys;sys.path.insert(0,'@RAIZ@')
from concurrent.futures import ThreadPoolExecutor as T
N='bb27d655555e49ff92fec40f478066d4';K='44226052eddf41019439acfc24849931';F1='b435d95fd73a4e28b270083ecfe3b9f6';F2='c0b36b20117f4ae9ad4c8eef523fa3da'
L=dict(
n0=(N,"[voz grave, falando perto, baixo, tenso, quase um segredo] Tem alguém escondido neste quarto. O Caio ainda não sabe... e você tem até o fim do vídeo pra achar."),
n1=(N,"[voz grave, baixo, devagar, tenso] Embaixo da cama, não tem ninguém."),
n2=(N,"[voz grave, baixo, tenso, o medo crescendo] Atrás da porta também não. Só que o guarda-roupa estava fechado quando esse vídeo começou."),
n3=(N,"[voz grave, assustado, falando baixo] Agora o Caio acordou, e está olhando pra cá. Mas não é pra você que ele está olhando."),
n4=(N,"[voz muito grave, gelado, devagar, quase sussurrando] Sabe essa cortina aqui do lado? Esse quarto... não tem cortina."))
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
