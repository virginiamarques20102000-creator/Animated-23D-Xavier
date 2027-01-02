import json,sys,os,urllib.request,concurrent.futures as c
D='ph'
def get(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0: return os.path.getsize(p)
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for k in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'asset-fetch/1.0'}),timeout=60).read(); open(p,'wb').write(b); return len(b)
        except Exception as e: er=e
    print('falhou',u,er); return 0
def files(a): return json.loads(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/'+a,headers={'User-Agent':'asset-fetch/1.0'}),timeout=30).read())
def job(x):
    a,k,r=x; f=files(a); n=[]
    if k=='m':
        g=f['gltf'].get(r) or f['gltf']['1k']; g=g['gltf']; n.append((g['url'],f'{D}/{a}/{a}.gltf')); n+=[(v['url'],f'{D}/{a}/{q}') for q,v in g['include'].items()]
    elif k=='t':
        for m in ('Diffuse','nor_gl','Rough','Displacement'):
            if m in f: n.append((f[m][r]['jpg']['url'],f'{D}/tex/{a}_{m}.jpg'))
    elif k=='h': n.append((f['hdri'][r]['hdr']['url'],f'{D}/hdr/{a}.hdr'))
    return a,n
J=[tuple(s.split(':')) for s in sys.argv[1:]]
with c.ThreadPoolExecutor(12) as e:
    L=list(e.map(job,J)); s=list(e.map(lambda z:get(*z),[z for _,n in L for z in n]))
print(len(s),'arquivos',round(sum(s)/1e6),'MB')
