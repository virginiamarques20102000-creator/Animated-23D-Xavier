# Gera cena/tempo.json: falas (com envelope da boca a 30 q/s), passos da corrida e eventos. O som e a imagem leem o mesmo arquivo.
import json,numpy as np,soundfile as sf
falas=json.load(open("som/falas.json"))
for i,f in enumerate(falas):
    a,sr=sf.read(f"som/falas/{i:02d}.wav"); n=sr//30
    env=[float(np.sqrt((a[k:k+n]**2).mean())) for k in range(0,len(a)-n,n)]
    m=max(env); f["boca"]=[round(min(1,e/m*1.3),2) for e in env]
# corrida: [ini, fim, passos por segundo]
CORRIDAS=[[11.7,30.0,3.0],[38.0,41.0,3.1],[42.85,43.6,3.0],[55.5,57.8,3.3]]
passos=[]
for a,b,c in CORRIDAS:
    t=a+0.12
    while t<b: passos.append(round(t,3)); t+=1/c
EV={"dur":59.0,
 "chicotes":[8.75,12.9,17.5,36.0,43.65,55.35],
 "golpe":31.08,"cai_zumbi":31.55,"vitoria":33.6,
 "porta_abre":42.45,"porta_bate":44.15,"senta":45.3,"baguete_cai":48.9,
 "rosnado":[49.6,54.6],"pulo":54.7,"porta_sai":56.2,"preto":57.9,
 "bote":7.05}
json.dump({"falas":falas,"corridas":CORRIDAS,"passos":passos,**EV},open("cena/tempo.json","w"),ensure_ascii=False)
print(len(passos),"passos")
