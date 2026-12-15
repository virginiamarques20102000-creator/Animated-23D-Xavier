import json, subprocess, numpy as np, wave
OFF=[0.15,4.35,5.75,7.35,9.45,12.2,14.6,17.3,19.9,24.3,28.3]; DUR=30.5; SR=44100
CH=[['Em 1808,','o caçador John Colter','foi capturado.'],['Tiraram a roupa dele…'],['e mandaram ele correr.'],['Descalço,','pelos espinhos,'],['com centenas de guerreiros','atrás dele.'],['O sangue','escorria do nariz.'],['Um guerreiro','chegou perto demais…'],['e Colter virou o jogo.'],['À noite,','se escondeu','debaixo dos troncos,','no rio gelado.'],['Por onze dias,','andou sozinho','até o forte.'],['E sobreviveu.']]
pal=json.load(open("palavras.json")); buf=np.zeros(int(DUR*SR),np.float32); leg=[]
for i,o in enumerate(OFF):
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"c{i}.wav","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32)
    s=int(o*SR); buf[s:s+len(a)]+=a[:len(buf)-s]
    w=pal[i]; base=w[0][0]; k=0
    for txt in CH[i]:
        n=len(txt.split(' ')); g=w[k:k+n]; k+=n
        leg.append([round(g[0][0]-base+o,2),round(g[-1][1]-base+o,2),txt])
    assert k==len(w),(i,[x[2] for x in w])
for j in range(len(leg)):
    nxt=leg[j+1][0] if j+1<len(leg) else DUR
    leg[j][1]=round(min(nxt,leg[j][1]+0.7),2)
open("legendas.json","w").write(json.dumps(leg,ensure_ascii=False))
w=wave.open("voz.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(buf,-1,1)*32767).astype(np.int16).tobytes()); w.close()
print(leg[-1], len(leg))
