import sys,re,json,subprocess,numpy as np,difflib,unicodedata;R='/caminho/do/projeto/';sys.path.insert(0,R)
from concurrent.futures import ThreadPoolExecutor as T
from tts import tts
VO=dict(c='4b02d057165c4798b0ceba194b765e90',m='e37d8a5b14e44e0bb2bd183ab8a4275a',d='95cb1b526bca44299362f7a719cb0b65',p='4e7d412bf86f46c396f8f47099d2d438',s='5b5a485751824c1993e210602cee16cb',v='92d456600b9e4a78be1f74e81f7069bb',r='aa19d88572da4014b5b2884ae7075113',v2='16142de7240d4db4a83d74391b758534');VO['n']=VO['c'];VO.update(l='358721795d8648ab873fde562105529d',e='148da69cf74b4530b1c41d5c1e87c688',k='74f28613269e48d19d001f0c39e901dc',a=VO['v2'])
L=[]
if sys.argv[1]=='curto':
  L=[('k1','n',"[animado, rindo de si mesmo, rápido] Primeiro dia na escola de vampiros! O meu plano era não dar de cara com ninguém. Dei de cara com o portão."),
  ('k2','c',"[encantado, apaixonado, suspirando] Aí ela apareceu: Scarlet! O meu coração, que nem bate mais... bateu."),
  ('k3','c',"[apaixonado, animado] Ela é o meu tipo: sangue Á, positivo!"),
  ('k4','p',"[brava, gritando] Caio! O que mais mata um vampiro?"),
  ('k5','s',"[divertida, doce, rindo] Relaxa. Eu não mordo."),
  ('k6','c',"[encantado, voz baixa] A gente encostou a mão. Duas mãos geladas. E não me pergunta como... esquentou."),
  ('k7','d',"[debochado, provocando, risada curta] Perdeu, sangue fraco! Ela não anda com sanguessuga de biblioteca."),
  ('k8','m',"[zoando, rindo] Esquece, cara! Com ela, o teu é Ó, negativo!"),
  ('k9','c',"[irônico, falando rápido] Mosca, eu tô morto! Mais frio que isso, só no freezer.")];NT=4
elif sys.argv[1]=='extra':
  NT=2;L=[(q[5],q[0],q[1]) for q in (l.rstrip('\n').split('|') for l in open('roteiro2.txt')) if len(q)>5 and q[0][:1]!='#']
else:
  i=0;NT=2
  for l in open('roteiro.txt'):
    l=l.rstrip('\n')
    if l and l[0] not in '#@': q=l.split('|');L.append((f'L{i:03d}',q[0],q[1]));i+=1
import os;P0=int(sys.argv[2]) if len(sys.argv)>3 else 0
J=[(t,VO[w],f'v/{n}_{k}.mp3') for n,w,t in L for k in range(NT)]
import time
if P0==0:
  with T(8) as x: list(x.map(lambda a:tts(*a),J))
else:
  while any(not os.path.exists(j[2]) for j in J): time.sleep(1)
print('vozes ok',flush=True)
from faster_whisper import WhisperModel
import threading
P=[int(sys.argv[2]),int(sys.argv[3])] if len(sys.argv)>3 else [0,1]
m=WhisperModel(R+'wh/faster-whisper-small',device='cpu',compute_type='int8',cpu_threads=2);W={};nz=lambda s:re.sub('[^a-z ]','',''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')).split()
out=f'w_{sys.argv[1]}{P[0]}.json'
for n,w,t in L[P[0]::P[1]]:
  C=[]
  for k in range(NT):
    p=f'v/{n}_{k}.mp3'
    try: x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True,check=True).stdout,np.float32)
    except Exception as e: print('falhou',p);continue
    ws=[[z.word.strip(),round(float(z.start),3),round(float(z.end),3)] for s in m.transcribe(x,language='pt',beam_size=2,word_timestamps=True,initial_prompt='Caio, Scarlet, Mosca, Luna, Dante, Aurora, vampiro.')[0] for z in s.words]
    on=np.nonzero(np.convolve(np.abs(x),np.ones(400)/400,'same')>.012)[0];lim=[round(float(on[0]/16000),3),round(float(on[-1]/16000),3)] if len(on) else [0,.1]
    q=nz(re.sub(r'\[.*?\]','',t));sim=difflib.SequenceMatcher(None,q,nz(' '.join(z[0] for z in ws))).ratio();f0=[]
    for i in range(0,len(x)-1024,512):
      s=x[i:i+1024];s=s-s.mean()
      if np.sqrt((s**2).mean())<.03: continue
      c=np.fft.irfft(abs(np.fft.rfft(s,2048))**2)[:200];j=40+c[40:200].argmax()
      if c[j]>.42*c[0]: f0.append(16000/j)
    v=float(np.std(12*np.log2(np.array(f0)/np.median(f0)))) if f0 else 0;d=lim[1]-lim[0]
    C.append((sim*3+min(v,5)*.12-d/max(1,len(q))*.7,n+f'_{k}',ws,lim,sim,v,d))
  C.sort(key=lambda a:-a[0]);b=C[0];W[n]=dict(arq=b[1],w=b[2],lim=b[3],q=w)
  for c in (C if NT>2 else C[:1]): print(c[1],w,'%.2f var %.1f d %.1f'%c[4:],' '.join(z[0] for z in c[2]),flush=True)
  json.dump(W,open(out,'w'),ensure_ascii=False)
print('fim')
