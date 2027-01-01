"""prep.py — corta as tomadas contínuas em falas, na velocidade natural; só encurta silêncio comprido"""
import sys,json,subprocess;sys.path.insert(0,'.')
import numpy as np
from scipy.io import wavfile
from cv import le,SR
B='k90/';W={}
for j in(0,1): W.update(json.load(open(B+f'x/w{j}.json')))
for h in(0,1): W.update({k:[list(z) for z in v] for k,v in json.load(open(B+f'x/ini{h}.json')).items()})
W['ib_0_lim']=[.0,11.47]
T=dict(n01=('ib_0',0,6),n02=('ib_0',6,18),n03=("ib_0",18,22),n04=('ib_0',22,99))
O={}
for n,(tk,i,j) in T.items():
    w=W[tk];L=W[tk+'_lim'];x=le(B+f'v/{tk}.mp3','anull');j=min(j,len(w));e=np.sqrt(np.convolve(x**2,np.ones(5760)/5760,'same'))[::96]
    def vale(k):
        if k<=0: return max(0,L[0]-.03)
        if k>=len(w): return L[1]+.10
        a,b=max(w[k-1][1]+.12,w[k-1][2]-.12),w[k][1]+.10;r=np.arange(int(a*500),min(len(e),int(b*500)));return r[np.argmin(e[r])]/500
    a,b=vale(i),vale(j);y=x[int(a*SR):int(b*SR)].copy();q=np.nonzero(np.convolve(abs(y),np.ones(480)/480,'same')>.010*abs(x).max()/.6)[0];c0=max(0,q[0]/SR-.09);c1=min(len(y)/SR,q[-1]/SR+.07);y=y[int(c0*SR):int(c1*SR)];f=int(.012*SR);y[:f]*=np.linspace(0,1,f);f=int(.05*SR);y[-f:]*=np.linspace(1,0,f)
    # silêncio > .34 s vira .28 s (emenda macia)
    m=np.convolve(abs(y),np.ones(960)/960,'same')<.012*abs(x).max()/.6;cut=[];k=0
    while k<len(m):
        if m[k]:
            z=k
            while z<len(m) and m[z]: z+=1
            if z-k>.34*SR and k>0 and z<len(m): cut.append((k+int(.14*SR),z-int(.14*SR)))
            k=z
        else: k+=1
    mp=lambda t:t-sum(min(max(t*SR-p,0),r-p) for p,r in cut)/SR
    for p,r in cut[::-1]: h=480;u=np.linspace(0,1,h);y=np.concatenate([y[:p-h],y[p-h:p]*(1-u)+y[r-h:r]*u,y[r:]])
    wavfile.write(B+f'x/{n}.wav',SR,(y/abs(x).max()*.89*32000).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',B+f'x/{n}.wav','-b:a','192k',B+f'v/{n}_f.mp3'],check=True);D=len(y)/SR
    O[n+'_f']=[[z[0],max(0.,mp(z[1]-a-c0)),min(D,mp(z[2]-a-c0))] for z in w[i:j]];O[n+'_f_lim']=[.02,D-.03];print(n,round(D,2),' '.join(z[0]+f':{p:.2f}' for z,(_,p,_2) in zip(w[i:j],O[n+'_f'])))
V_=json.load(open(B+'x/w_v1.json'));V_.update(O);json.dump(V_,open(B+'w.json','w'))
