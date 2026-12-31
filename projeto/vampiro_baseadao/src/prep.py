"""prep.py — vozes finais: narrador (grave, na segunda pessoa) e vampiro (mais agudo, chapado)"""
import sys,json,subprocess;sys.path.insert(0,'.')
import numpy as np
from scipy.io import wavfile
from cv import le,SR
B='k61/';W=json.load(open(B+'w.json'))
T=dict(n01=(0,1.10),n02=(0,1.06),n03=(0,1.08),n04=(0,1.05),n05=(0,1.06),n06=(0,1.08),v01=(2,1.),n07=(1,1.05),n08=(0,1.08),n09=(0,1.03),n10=(2,1.05),n11=(0,1.10),v02=(0,1.),n12=(0,1.05),v03=(0,1.),n13=(0,1.05),n14=(0,1.05))
for n,(t,v) in T.items():
    p=1.13 if n[0]=='v' else 1.02;a=['aresample=44100',f'asetrate={int(44100*p)}','aresample=48000',f'atempo={v/p*(1. if n[0]=="n" else .94)}'];x=le(B+f'v/{n}_{t}.mp3',','.join(a));k=1/(v*(1. if n[0]=='n' else .94));x=x/abs(x).max()*.89
    wavfile.write(B+f'x/{n}.wav',SR,(x*32000).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',B+f'x/{n}.wav','-b:a','192k',B+f'v/{n}_f.mp3'],check=True);q=f'{n}_{t}';W[n+'_f']=[[w,a_*k,b*k] for w,a_,b in W[q]];W[n+'_f_lim']=[z*k for z in W[q+'_lim']];print(n,np.round(W[n+'_f_lim'],2),' '.join(w for w,_,_ in W[q]))
json.dump(W,open(B+'w.json','w'))
