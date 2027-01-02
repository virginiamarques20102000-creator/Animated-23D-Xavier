"""prep.py — corta as tomadas contínuas em falas, sem mexer no tom (voz natural)"""
import sys,json,subprocess,shutil;sys.path.insert(0,'.')
import numpy as np
from scipy.io import wavfile
from cv import le,SR
B='k80/';W={}
for j in(0,1): W.update(json.load(open(f'k80/x/w{j}.json')))
VN=1.12
# fala: tomada, da palavra i até j
T=dict(n01=('a_1',0,13),n02=('a_1',13,27),n03=('a_1',27,99),n04=('b_1',0,7),n05=('b_1',7,99),n06=('c_1',0,5),n07=('c_1',5,11),n08=('c_1',11,99),n09=('d_0',0,11),n10=('d_0',11,99),n11=('e_1',0,6),n12=('e_1',6,99),n13=('f_1',0,8),n14=('f_1',8,13),n15=('f_1',13,16),n16=('f_1',16,21),n17=('f_1',21,99),n18=('h_1',0,9),n19=('h_1',9,15),n20=('h_1',15,99),v01=('t1_2',0,9),v05=('t3_1',0,9),p01=('p1_1',0,9),p02=('q1_1',0,9),p03=('r1_1',0,9))
O={}
for n,(tk,i,j) in T.items():
    w=W[tk];L=W[tk+'_lim'];x=le(f'k80/v/{tk}.mp3','anull');j=min(j,len(w));e=np.sqrt(np.convolve(x**2,np.ones(5760)/5760,'same'))[::96]
    def vale(k):   # ponto mais quieto entre duas palavras
        if k<=0: return max(0,L[0]-.03)
        if k>=len(w): return L[1]+.10
        a,b=max(w[k-1][1]+.12,w[k-1][2]-.12),w[k][1]+.10;r=np.arange(int(a*500),min(len(e),int(b*500)));return r[np.argmin(e[r])]/500
    a,b=vale(i),vale(j);y=x[int(a*SR):int(b*SR)].copy();q=np.nonzero(np.convolve(abs(y),np.ones(480)/480,'same')>.010*abs(x).max()/.6)[0];c0=max(0,q[0]/SR-.03);c1=min(len(y)/SR,q[-1]/SR+.07);y=y[int(c0*SR):int(c1*SR)];f=int(.012*SR);y[:f]*=np.linspace(0,1,f);f=int(.05*SR);y[-f:]*=np.linspace(1,0,f)
    v=VN if n[0]=='n' else 1.;wavfile.write(B+f'x/{n}.wav',SR,(y/abs(x).max()*.89*32000).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',B+f'x/{n}.wav','-af',f'atempo={v}','-b:a','192k',B+f'v/{n}_f.mp3'],check=True);D=len(y)/SR/v
    O[n+'_f']=[[z[0],max(0.,(z[1]-a-c0)/v),min(D,(z[2]-a-c0)/v)] for z in w[i:j]];O[n+'_f_lim']=[.02,D-.03];print(n,round(D,2),' '.join(z[0]+f':{p:.2f}' for z,(_,p,_2) in zip(w[i:j],O[n+'_f'])))
C=json.load(open(B+'x/canto.json'))
for a,b in(('v02','s1'),('v03','s2'),('v04','s3')): shutil.copy(B+f'v/{b}_f.mp3',B+f'v/{a}_f.mp3');O[a+'_f']=C[b+'_f'];O[a+'_f_lim']=C[b+'_f_lim']
json.dump(O,open(B+'w.json','w'))
print(sum(v[1]-v[0] for k,v in O.items() if k.endswith('_lim')))
