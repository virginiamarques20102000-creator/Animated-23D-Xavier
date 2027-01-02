"""prep.py — corta as tomadas contínuas em falas, sem mexer no tom (voz natural)"""
import sys,json,subprocess,shutil;sys.path.insert(0,'.')
import numpy as np
from scipy.io import wavfile
from cv import le,SR
B='k61/';W={}
for j in(0,1,2): W.update(json.load(open(f'k62/x/w{j}.json')))
VN=1.10
# fala: tomada, da palavra i até j
T=dict(n01=('a_0',0,16),n02=('a_0',16,25),n03=('a_0',25,33),n04=('a_0',33,39),n05=('a_0',39,48),n06=('b_1',0,7),n07=('b_2',6,14),n08=('c_1',0,8),n09=('c_1',8,17),n10=('c_1',17,26),n11=('c_1',26,32),n12=('c_1',32,42),n13=('d_0',0,7),n14=('d_0',7,10),n15=('e_1',0,6),n16=('e_1',6,10),n17=('e_1',10,20),n18=('f_0',0,5),n19=('f_0',5,10),v03=('v3_0',0,9),v04=('v6_2',0,9))
O={}
for n,(tk,i,j) in T.items():
    w=W[tk];L=W[tk+'_lim'];x=le(f'k62/v/{tk}.mp3','anull');j=min(j,len(w));e=np.sqrt(np.convolve(x**2,np.ones(5760)/5760,'same'))[::96]
    def vale(k):   # ponto mais quieto entre duas palavras
        if k<=0: return max(0,L[0]-.03)
        if k>=len(w): return L[1]+.10
        a,b=max(w[k-1][1]+.12,w[k-1][2]-.12),w[k][1]+.10;r=np.arange(int(a*500),min(len(e),int(b*500)));return r[np.argmin(e[r])]/500
    a,b=vale(i),vale(j);y=x[int(a*SR):int(b*SR)].copy();q=np.nonzero(np.convolve(abs(y),np.ones(480)/480,'same')>.010*abs(x).max()/.6)[0];c0=max(0,q[0]/SR-.03);c1=min(len(y)/SR,q[-1]/SR+.07);y=y[int(c0*SR):int(c1*SR)];f=int(.012*SR);y[:f]*=np.linspace(0,1,f);f=int(.05*SR);y[-f:]*=np.linspace(1,0,f)
    v=VN if n[0]=='n' else 1.;wavfile.write(B+f'x/{n}.wav',SR,(y/abs(x).max()*.89*32000).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',B+f'x/{n}.wav','-af',f'atempo={v}','-b:a','192k',B+f'v/{n}_f.mp3'],check=True);D=len(y)/SR/v
    O[n+'_f']=[[z[0],max(0.,(z[1]-a-c0)/v),min(D,(z[2]-a-c0)/v)] for z in w[i:j]];O[n+'_f_lim']=[.02,D-.03];print(n,round(D,2),' '.join(z[0]+f':{p:.2f}' for z,(_,p,_2) in zip(w[i:j],O[n+'_f'])))
for q in('v1_0','v2_1','v5_1','v1_2','v2_0','v5_2','v7_1','v7_2'): shutil.copy(f'k62/v/{q}.mp3',B+f'c/{q}.mp3');O[q]=W[q];O[q+'_lim']=W[q+'_lim']
_V=json.load(open(B+'w.json'));O.update({k:v for k,v in _V.items() if k[:5] in('v01_f','v02_f','v05_f')});json.dump(O,open(B+'w.json','w'))
