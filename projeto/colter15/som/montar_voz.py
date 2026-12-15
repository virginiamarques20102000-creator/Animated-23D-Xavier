# Junta as falas na linha do tempo e gera as legendas (grupos curtos de palavras).
import json, subprocess, numpy as np, wave
OFF=[0.15,4.35,5.73,7.35,9.42,11.9,13.6]; DUR=15.2; SR=44100
CH=[['Em\u00a01808,','o caçador John Colter','foi capturado.'],['Tiraram a roupa dele…'],['e mandaram ele correr.'],['Descalço,','pelos espinhos,'],['com centenas de guerreiros','atrás dele.'],['À noite,','ele se escondeu…'],['debaixo do rio.']]
pal=json.load(open("palavras.json"))
buf=np.zeros(int(DUR*SR),np.float32)
leg=[]
for i,o in enumerate(OFF):
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"c{i}.wav","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32)
    # o silêncio inicial cortado: alinhar palavras pelo início da 1ª palavra
    s=int(o*SR); buf[s:s+len(a)]+=a[:len(buf)-s]
    w=pal[i]; base=w[0][0]
    k=0
    for txt in CH[i]:
        n=len(txt.split(' ')); g=w[k:k+n]; k+=n
        leg.append([round(g[0][0]-base+o,2),round(g[-1][1]-base+o,2),txt])
    assert k==len(w),(i,k,len(w),[x[2] for x in w])
# legenda fica até a próxima entrar (no máx +0.6 s)
for j in range(len(leg)):
    nxt=leg[j+1][0] if j+1<len(leg) else DUR
    leg[j][1]=round(min(nxt, leg[j][1]+0.6),2)
open("../cena/js/legendas.js","w").write("export default "+json.dumps(leg,ensure_ascii=False)+";\n")
w=wave.open("voz.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(buf,-1,1)*32767).astype(np.int16).tobytes()); w.close()
for l in leg: print(l)
