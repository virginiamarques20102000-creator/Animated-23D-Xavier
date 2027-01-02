"""prep.py — vozes finais: ele (chapado), o reflexo (mais agudo e seco), o bicho (grosso) e a frase afinada estilo trap"""
import sys,json,subprocess,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,'.')
import numpy as np,parselmouth as pm
from parselmouth.praat import call
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d as ga
from cv import le,SR
B='k60/';W=json.load(open(B+'w.json'))
T=dict(v01=(0,1.04),r01=(2,1.),v02=(0,1.),v03=(1,1.08),v04=(1,1.08),r02=(2,1.),v05=(2,.95),v06=(1,1.),r03=(2,1.),v07=(0,1.05),r04=(2,1.03),r05=(0,1.),v08=(0,1.02),r06=(1,1.),v09=(0,1.05),r07=(0,1.),v10=(1,1.),r08=(0,1.12),v11=(1,1.05),r09=(0,1.),v12=(0,1.),b01=(2,1.),v13=(1,1.05),r10=(1,1.),v14=(2,1.),r11=(1,1.),v15=(1,1.),r12=(1,1.),v16=(0,1.04),v17=(0,1.),r13=(0,1.),v18=(2,1.),v19=(1,1.),r14=(1,1.03),v20=(0,1.))
def grava(n,x,k):
    x=x/abs(x).max()*.89;wavfile.write(B+f'x/{n}.wav',SR,(x*32000).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',B+f'x/{n}.wav','-b:a','192k',B+f'v/{n}_f.mp3'],check=True)
for n,(t,v) in T.items():
    c=n[0];p=1.075 if c=='r' else .66 if c=='b' else 1.;a=[f'asetrate={int(44100*p)}','aresample=48000'] if p!=1 else [];a=['aresample=44100']+a+([f'atempo={v}'] if v!=1 else []);x=le(B+f'v/{n}_{t}.mp3',','.join(a));k=1/(p*v)
    if c=='b': y=le(B+f'v/{n}_{(t+2)%3}.mp3',f'aresample=44100,asetrate={int(44100*.52)},aresample=48000,atempo=1.25');m=min(len(x),len(y));x=np.tanh((x+.0)*2.6);x[:m]+=.35*np.tanh(y[:m]*2)
    grava(n,x,k);q=f'{n}_{t}';W[n+'_f']=[[w,a_*k,b*k] for w,a_,b in W[q]];W[n+'_f_lim']=[z*k for z in W[q+'_lim']]
# ---- "que brisa é essa": afinado rápido, no ritmo da fala, com a voz inteira preservada
x=le(B+'c/t00.mp3','anull');s=pm.Sound(x,SR);P=s.to_pitch(.005,65,300);f=P.selected_array['frequency'];t=P.xs();v=f>0;print('voz',round(t[v][0],2),round(t[v][-1],2),np.round(f[v][::8]))
vv=t[v];L0,L1=.03,float(vv[-1])+.03;w=[['Que',0,.18],['brisa',.18,.64],['é',.64,.80],['essa',.80,L1]];print(L1)
A2,C3,D3,E3,G3=110.,130.81,146.83,164.81,196.
bri=w[1][1];ee=w[2][1];es=w[3][1] if len(w)>3 else ee+.1;fim=L1
xs=[0,L0,bri,bri+(ee-bri)*.5,ee,es,es+(fim-es)*.45,fim,len(x)/SR];d=[.02,.22,.42,.32,.24,.34,.66,.05];xd=np.r_[0,np.cumsum(d)];no=[(0,A2),(xd[1],C3),(xd[2],E3),(xd[2]+.28,D3),(xd[3],D3),(xd[4],C3),(xd[5],E3),(xd[6],E3),(xd[6]+.30,D3)]
def nota(q,k=1.):
    g=np.arange(0,xd[-1]+.1,.005);n=np.zeros(len(g))
    for a,h in no: n[g>=a-.01]=np.log2(h)
    n=ga(n,4)+ .22/12*np.sin(2*np.pi*5.4*g)*np.clip((g-xd[6]-.32)/.2,0,1);return 2**np.interp(q,g,n)*k
def canta(k=1.,form=1.):
    z=s if form==1 else call(s,'Change gender',65,300,form,0,1.,1.);m=call(z,'To Manipulation',.005,65,300);D=call('Create DurationTier','d',0,len(x)/SR)
    for a,b,p,q in zip(xs,xs[1:],xd,xd[1:]): r=(q-p)/max(1e-3,b-a);call(D,'Add point',a+.001,r);call(D,'Add point',b-.001,r)
    pt=call('Create PitchTier','p',0,len(x)/SR);[call(pt,'Add point',float(a),float(nota(np.interp(a,xs,xd),k))) for a in np.arange(0,len(x)/SR,.005)];call([m,D],'Replace duration tier');call([m,pt],'Replace pitch tier');return call(m,'Get resynthesis (overlap-add)').values[0]
le0=canta();n=len(le0)+int(1.0*SR);y=np.zeros(n);y[:len(le0)]=le0
for k,g,a,fo in((1.004,.35,.012,1.),(.996,.35,.019,1.),(2.,.16,.008,1.)): z=canta(k,fo);i=int(a*SR);y[i:i+len(z)]+=g*z[:n-i]
ini=int((xd[6]-.02)*SR);eco=y[ini:len(le0)].copy()
for j,g in((1,.34),(2,.17)):
    i=ini+int(j*.36*SR);m=min(len(eco),n-i);y[i:i+m]+=g*eco[:m]
grava('c01',np.tanh(1.2*y/abs(y).max()),1);W['c01_f']=[['Que',xd[1],xd[2]],['brisa',xd[2],xd[4]],['é',xd[4],xd[5]],['essa',xd[5],xd[7]]];W['c01_f_lim']=[float(xd[1]),float(xd[7])]
q=pm.Sound(le0,SR).to_pitch(.02,65,400);print([(round(a,2),round(h),round(float(nota(a)))) for a,h in zip(q.xs(),q.selected_array['frequency']) if h>0][::4]);json.dump(W,open(B+'w.json','w'))
