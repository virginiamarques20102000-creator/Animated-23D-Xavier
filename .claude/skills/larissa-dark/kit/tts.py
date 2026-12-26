import json,urllib.request,urllib.parse,concurrent.futures as c,os
F=["[voz baixa, sério, contando uma lembrança dolorosa] Minha irmã olhou pro céu por dois segundos. Foi o suficiente.",
"[calmo, contando uma lembrança] Era uma terça-feira. Tinha acabado de chover, e a gente voltava pra casa a pé.",
"[estranhando, voz baixa] Aí a luz mudou. As poças ficaram cor-de-rosa.",
"[tenso, devagar] A rua inteira foi parando. Um por um, todo mundo levantou a cabeça.",
"[com medo, voz baixa] Eu estava olhando pra poça. E, pelo reflexo... eu vi o que tinha lá em cima.",
"[angustiado] Eu gritei pra ela não olhar. [pausa] Ela olhou.",
"[sussurrando, tenso] Um... dois. Ela baixou a cabeça, e sorriu pra mim. Mas aquele sorriso... não era dela.",
"[voz baixa, triste] Aí os pés dela saíram do chão.",
"[cansado, firme] Faz quarenta e um dias. Regra um: não olhe para o céu.",
"[voz baixa, com medo] Porque todo dia, às seis e doze, ela me chama lá de cima.",
"[sussurrando, apavorado] E hoje... ela chamou mais perto."]
N='4d72497e3ceb4c75a7c5563900975afd'
def tts(t,v,p):
    if os.path.exists(p): return
    for k in range(4):
        try:
            r=urllib.request.Request('https://api.fish.audio/v1/tts',json.dumps(dict(text=t,reference_id=v,format='mp3',temperature=.72,normalize=True)).encode(),{'Authorization':'Bearer x','Content-Type':'application/json','model':'s2.1-pro-free'}); open(p,'wb').write(urllib.request.urlopen(r,timeout=80).read()); return
        except Exception as e: er=e
    print(p,er)
if __name__=='__main__':
    r=urllib.request.Request('https://api.fish.audio/model?'+urllib.parse.urlencode(dict(title='sussurro feminina',language='pt',page_size=8,sort_by='score')),headers={'Authorization':'Bearer x'}); d=json.load(urllib.request.urlopen(r,timeout=30))
    r2=urllib.request.Request('https://api.fish.audio/model?'+urllib.parse.urlencode(dict(title='feminina',language='pt',page_size=8,sort_by='task_count')),headers={'Authorization':'Bearer x'}); d2=json.load(urllib.request.urlopen(r2,timeout=30))
    for x in d['items']+d2['items']: print(x['_id'],x['title'],x.get('tags'),x.get('task_count'))
    with c.ThreadPoolExecutor(4) as e: list(e.map(lambda a:tts(F[a[0]],N,f'voz4/n{a[0]}_{a[1]}.mp3'),[(i,k) for i in range(11) for k in (0,1)]))
