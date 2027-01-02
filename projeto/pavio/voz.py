import json,subprocess,concurrent.futures as c
V='df1fa6d2ae194b3ebcbae60df48fde35'
L=["[sussurrando, com medo] Eu tenho quarenta segundos de vida.",
"[voz baixa, cansado] É o que sobrou de cera.",
"[voz baixa, com medo] Se a chama apaga... eu apago junto.",
"[sussurrando] A porta fica do outro lado.",
"[sussurrando, triste] Esses aqui... também tentaram.",
"[sussurrando, assustado] Ela é cega. Mas sente o calor.",
"[sussurrando muito baixo] Não respira... não respira...",
"[apavorado, ofegante] Ela me achou!",
"[ofegante, desesperado] Não vai dar tempo... só tem um jeito.",
"[sussurrando, surpreso] Eu... ainda tô aqui.",
"[voz baixa, sério] A chama nunca foi a minha vida.",
"[voz baixa, sombrio] Era assim que ela achava a gente."]
def f(i):
  p=f'voz/{i:02d}.mp3'
  r=subprocess.run(['curl','-s','-m','90','-o',p,'-w','%{http_code}','https://api.fish.audio/v1/tts','-H','Authorization: Bearer x','-H','model: s2.1-pro-free','-H','Content-Type: application/json','-d',json.dumps(dict(text=L[i],reference_id=V,format='mp3',temperature=.75,normalize=True))],capture_output=True,text=True)
  d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip()
  return i,r.stdout,d,L[i]
with c.ThreadPoolExecutor(4) as e:
  for x in e.map(f,range(len(L))):print(*x)
