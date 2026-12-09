# Gera cena/tempo.json: falas (com envelope da boca a 30 q/s), passos e eventos. O som e a imagem leem o mesmo arquivo.
import json,numpy as np,soundfile as sf
falas=json.load(open("som/falas.json"))
for i,f in enumerate(falas):
    a,sr=sf.read(f"som/falas/{i:02d}.wav"); n=sr//30
    env=[float(np.sqrt((a[k:k+n]**2).mean())) for k in range(0,len(a)-n,n)]
    m=max(env); f["boca"]=[round(min(1,e/m*1.3),2) for e in env]
CORRIDAS=[[34.25,36.15,3.3]]
passos=[]
for a,b,c in CORRIDAS:
    t=a+0.1
    while t<b: passos.append(round(t,3)); t+=1/c
EV={"dur":60.0,
 "chicotes":[4.45,8.65,11.65,15.05,18.9,33.85,36.15,42.0,53.2,55.35],
 "caneca":5.25,"caneca_quebra":5.62,"varal":11.6,"vaca":[15.0,18.8],"telefone":19.35,"lixeira":23.7,
 "porta_banheiro":36.75,"senta":36.95,"teto":41.6,"neide_voa":[46.0,50.6],"calma":53.0,
 "vaca_cai":55.4,"vaca_bate":56.0,"muu":56.35,"preto":59.6}
json.dump({"falas":falas,"corridas":CORRIDAS,"passos":passos,**EV},open("cena/tempo.json","w"),ensure_ascii=False)
print(len(passos),"passos")
