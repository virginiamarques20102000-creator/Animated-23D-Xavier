"""prep.py — corta as tomadas contínuas em falas, na velocidade natural; só encurta silêncio comprido"""
import sys,json,subprocess;sys.path.insert(0,'.')
import numpy as np
from scipy.io import wavfile
from cv import le,SR
B='k90/';W={}
for j in(0,1): W.update(json.load(open(B+f'x/w{j}.json')))
T=dict(n01=('a_0',0,8),n02=('a_0',8,17),n03=('a_0',17,20),n04=('a_0',20,99),p01=('am1_2',0,99),v01=('va1_2',0,99),n05=('b_1',0,99),n06=('c_1',0,99),p02=('jb1_0',0,99),v02=('va2_1',0,99),p03=('sa1_1',0,99),v03=('va3_0',0,99),p04=('ju2_1',0,99),p05=('ma1_0',0,99),p06=('pl1_0',0,99),p07=('ju3_1',0,99),n07=('d_0',0,99),v05=('va4_0',0,99),p08=('te2_2',0,99),p09=('tf2_0',0,99),n08=('e_0',0,5),n09=('e_0',5,10),n10=('e_0',10,15),n11=('e_0',15,99),n12=('f_0',0,2),n13=('f_0',2,99),p10=('am2_2',0,99))
O={}
for n,(tk,i,j) in T.items():
    w=W[tk];L=W[tk+'_lim'];x=le(B+f'v/{tk}.mp3','anull');j=min(j,len(w));e=np.sqrt(np.convolve(x**2,np.ones(5760)/5760,'same'))[::96]
    def vale(k):
        if k<=0: return max(0,L[0]-.03)
        if k>=len(w): return L[1]+.10
        a,b=max(w[k-1][1]+.12,w[k-1][2]-.12),w[k][1]+.10;r=np.arange(int(a*500),min(len(e),int(b*500)));return r[np.argmin(e[r])]/500
    a,b=vale(i),vale(j);y=x[int(a*SR):int(b*SR)].copy();q=np.nonzero(np.convolve(abs(y),np.ones(480)/480,'same')>.010*abs(x).max()/.6)[0];c0=max(0,q[0]/SR-.03);c1=min(len(y)/SR,q[-1]/SR+.07);y=y[int(c0*SR):int(c1*SR)];f=int(.012*SR);y[:f]*=np.linspace(0,1,f);f=int(.05*SR);y[-f:]*=np.linspace(1,0,f)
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
for a,b in(('v04','s1_0'),('v06','s2_2')): ws,d=json.load(open(B+f'x/{b}.json'));subprocess.run(['ffmpeg','-v','error','-y','-i',B+f'x/{b}.wav','-b:a','192k',B+f'v/{a}_f.mp3'],check=True);O[a+'_f']=ws;O[a+'_f_lim']=[.03,d-.06]
json.dump(O,open(B+'w.json','w'));print(sum(v[1]-v[0] for k,v in O.items() if k.endswith('_lim')))
