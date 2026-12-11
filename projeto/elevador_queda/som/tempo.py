# Gera cena/tempo.json: falas (com envelope da boca a 30 q/s). O som e a imagem leem o mesmo arquivo.
import json,numpy as np,soundfile as sf
falas=json.load(open("som/falas.json"))
for i,f in enumerate(falas):
    a,sr=sf.read(f"som/falas/{i:02d}.wav"); n=sr//30
    env=[float(np.sqrt((a[k:k+n]**2).mean())) for k in range(0,len(a)-n,n)]
    m=max(env); f["boca"]=[round(min(1,e/m*1.3),2) for e in env]
json.dump({"falas":falas,"dur":65.5},open("cena/tempo.json","w"),ensure_ascii=False)
print("ok")
