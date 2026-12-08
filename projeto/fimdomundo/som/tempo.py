# Gera cena/tempo.json: falas (com envelope da boca a 30 q/s), passos da corrida e eventos. O som e a imagem leem o mesmo arquivo.
import json,numpy as np,soundfile as sf
falas=json.load(open("som/falas.json"))
for i,f in enumerate(falas):
    a,sr=sf.read(f"som/falas/{i:02d}.wav"); n=sr//30
    env=[float(np.sqrt((a[k:k+n]**2).mean())) for k in range(0,len(a)-n,n)]
    m=max(env); f["boca"]=[round(min(1,e/m*1.3),2) for e in env]
# corrida: [ini, fim, passos por segundo]
CORRIDAS=[[14.4,27.0,2.9],[28.6,33.3,2.4],[34.0,35.6,2.8],[40.6,45.0,2.9]]
passos=[]
for a,b,c in CORRIDAS:
    t=a+0.15
    while t<b: passos.append(round(t,3)); t+=1/c
EV={"dur":62.0,
 "cartoes":[[0.9,3.3,"ALERTA NACIONAL",""],[13.0,14.4,"NINGUÉM","ESTAVA PRONTO"],[27.0,28.6,"O ÚLTIMO","MINUTO"],[55.0,62.0,"O FIM DO MUNDO","PARTE 1"]],
 "chicotes":[9.0,33.4,40.8],
 "explosoes":[{"t":10.5,"tipo":"longe","dist":1300},{"t":20.3,"tipo":"perto","dist":18},{"t":53.0,"tipo":"final","dist":0}],
 "agarra":39.4,"portao":[42.0,52.0],"branco":52.4,"preto":54.5}
json.dump({"falas":falas,"corridas":CORRIDAS,"passos":passos,**EV},open("cena/tempo.json","w"),ensure_ascii=False)
print(len(passos),"passos")
