import json,subprocess,concurrent.futures as c
V='df1fa6d2ae194b3ebcbae60df48fde35'
L=['[voz baixa, nostálgico] Eu lembro... de quando essa casa era cheia de luz.',
'[voz baixa, com saudade] Toda noite, a gente se acendia junto.',
'[sombrio, voz baixa] Até ela chegar.',
'[triste, voz baixa] Ela apagou... todo mundo.',
'[sussurrando] Só sobrou eu.']
def f(i):
  p=f'voz2/{i:02d}.mp3'
  r=subprocess.run(['curl','-s','-m','90','-o',p,'-w','%{http_code}','https://api.fish.audio/v1/tts','-H','Authorization: Bearer x','-H','model: s2.1-pro-free','-H','Content-Type: application/json','-d',json.dumps(dict(text=L[i],reference_id=V,format='mp3',temperature=.75,normalize=True))],capture_output=True,text=True)
  d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip()
  return i,r.stdout,d,L[i]
with c.ThreadPoolExecutor(4) as e:
  for x in e.map(f,range(len(L))):print(*x)
