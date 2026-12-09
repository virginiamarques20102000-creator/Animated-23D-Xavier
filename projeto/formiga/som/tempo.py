# Gera cena/tempo.json: falas (com envelope da boca a 30 q/s) e eventos. O som e a imagem leem o mesmo arquivo.
import json,numpy as np,soundfile as sf
falas=json.load(open("som/falas.json"))
for i,f in enumerate(falas):
    a,sr=sf.read(f"som/falas/{i:02d}.wav"); n=sr//30
    env=[float(np.sqrt((a[k:k+n]**2).mean())) for k in range(0,len(a)-n,n)]
    m=max(env); f["boca"]=[round(min(1,e/m*1.3),2) for e in env]
EV={"dur":60.0,
 "gota":0.42, "rola":[3.4,5.6], "chefe_entra":[6.0,7.8], "corre_tunel":[15.2,17.3], "sai":17.45,
 "anda1":[17.6,21.0], "bate":21.02, "anda2":[24.2,27.0], "biscoito":27.0, "puxa":[34.0,36.6], "escorrega":36.0,
 "sombra":37.0, "foge":[39.9,41.4], "pisao":41.5, "gota_refri":42.35, "onda":45.4, "pula_folha":46.0, "surfa":[46.0,50.4],
 "chega":50.4, "festa":55.4, "desmaia":58.05, "preto":59.55}
json.dump({"falas":falas,**EV},open("cena/tempo.json","w"),ensure_ascii=False)
print("ok")
