"""canto_v.py — TODAS as falas do vampiro cantadas com o efeito original do canal de ciência:
WORLD (harvest/cheaptrick/d4c), uma nota fixa por sílaba, última sílaba esticada e efeito "coral" (terça, quinta, oitava abaixo)"""
import sys,json,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,'/caminho/do/projeto/nv')
import numpy as np,pyworld as pw,subprocess
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from efeitos_canto import aplica_efeito
from cv import le,SR
B='/caminho/do/projeto/nv/k47/';FP=5.;LENTO=1.12
C3,D3,E3,F3,G3,A3,C4=130.81,146.83,164.81,174.61,196.,220.,261.63
# fala: tomada, [[palavra, nº de sílabas]...], notas; (nota, segundos, nota final) estica
F=dict(
 m1=('m1_2',[3,1,2,3],[C3,E3,(G3,.42,E3),C3,D3,E3,E3,(G3,.60,E3),C3]),
 m2=('m2_1',[1,1,2,3,1],[C3,C3,E3,D3,C3,E3,E3,(G3,.75,E3)]),
 m3=('m3_1',[1,2,1,1,2],[C3,D3,E3,(G3,.35,E3),E3,C3,(E3,.60,C3)]),
 m4=('m4_2',[2,1,2,1,1],[E3,(G3,.40,E3),C3,D3,E3,E3,(G3,.75,E3)]),
 m5=('m5_0',[1,3,1,3],[C3,E3,(G3,.36,E3),E3,C3,E3,(A3,.62,G3),E3]))
TK=sys.argv[1:]  # troca de tomada: v3=v3_2
for q in TK: a_,b_=q.split('=');F[a_]=(b_,)+F[a_][1:]
if TK: F={q.split('=')[0]:F[q.split('=')[0]] for q in TK}
W=json.load(open(B+'w.json'));S_=json.load(open(B+'w.json'))
TX=dict(m1='Cheguei! Tô aqui embaixo!',m2='É a minha primeira vez!',m3='Eu ainda não sei usar!',m4='Entrou! E agora não sai!',m5='Tá saindo! Tá saindo!')
for n,(tk,NS,mel) in F.items():
    x=le(B+f'c/{tk}.mp3','anull');x=x/abs(x).max();f0,t=pw.harvest(x,SR,frame_period=FP,f0_floor=60,f0_ceil=400);sp=pw.cheaptrick(x,f0,t,SR);ap=pw.d4c(x,f0,t,SR);N=len(f0);hop=int(SR*FP/1000)
    e=np.array([np.sqrt((x[i*hop:(i+1)*hop]**2).mean()) if i*hop<len(x) else 0 for i in range(N)]);es=np.convolve(e,np.ones(7)/7,'same');w=W[tk]
    if len(w)!=len(NS): w=[w[0][:1]+[w[0][1],w[0][1]+.14]]+[[ '',w[0][1]+.14,w[-3][2] if len(w)>3 else w[1][2]]]+w[-2:]
    seg=[];wt=[]
    for (q,a,b),k in zip(w,NS):
        a,b=int(a*200),min(N-1,int(b*200)+(6 if q is w[-1][0] else 0));c=[a]
        for j in range(1,k):   # divide a palavra nos vales de volume perto da divisão igual
            m=a+(b-a)*j/k;h=max(3,int((b-a)/k*.38));r=np.arange(int(m-h),int(m+h)+1);c.append(int(r[np.argmin(es[r]/es.max()+.004*abs(r-m))]))
        c.append(b);wt.append((len(seg),len(seg)+k));seg+=[[u,max(u+4,v)] for u,v in zip(c,c[1:])]
    assert len(seg)==len(mel),(n,len(seg),len(mel))
    idx=[];no=[];fo=[];ant=max(0,seg[0][0]-8);pos=[]
    for (a,b),nt in zip(seg,mel):
        if a>ant: g=np.arange(ant,a);g=g[:int(.30*200)] if len(g)>60 else g;idx+=list(g);no+=[0.]*len(g);fo+=[0]*len(g)
        pos.append(len(idx))
        if isinstance(nt,tuple):
            nota,d,nf=nt;vv=[i for i in range(a,b) if f0[i]>0]
            if len(vv)<12: vv=[a+i for i in range(b-a) if e[a+i]>.4*e[a:b].max()]
            ee=e[vv];ft=[i for i,z in zip(vv,ee) if z>.6*ee.max()];vv=ft if len(ft)>=6 else vv;m0=vv[len(vv)//5];m1=max(m0+3,vv[-1-len(vv)//5]);k=int(d*200)
            p=list(range(a,m0))+list(np.linspace(m0,m1,k).round().astype(int))+list(range(m1,b));kf=min(int(.25*200),len(p)//2);idx+=p;no+=[nota]*(len(p)-kf)+[nf]*kf;fo+=[0]*(m0-a)+[1]*k+[0]*(b-m1)
        else: r=np.linspace(a,b-1,max(30,int((b-a)*LENTO))).round().astype(int);idx+=list(r);no+=[nt]*len(r);fo+=[0]*len(r)
        ant=b
    fim=len(idx);z=list(range(ant,min(N,ant+24)));idx+=z;no+=[0.]*len(z);fo+=[0]*len(z);idx=np.array(idx);no=np.array(no);fo=np.array(fo)
    f=np.where(((f0[idx]>0)|(fo==1))&(no>0),no,0.);v=f>0;lf=np.log(np.where(v,f,1.));o=lf.copy()
    for i in np.where(v)[0]: a0,b0=max(0,i-7),min(len(f),i+8);m=v[a0:b0];o[i]=lf[a0:b0][m].mean()
    f=np.where(v,np.exp(o),0.);a2=ap[idx].copy();a2[fo==1]=np.minimum(a2[fo==1],np.median(ap[f0>0],axis=0)*.6);y=aplica_efeito('coral',f,np.ascontiguousarray(sp[idx]),np.ascontiguousarray(a2),fo,SR,FP)
    env=np.sqrt(uniform_filter1d(y**2,int(.05*SR))+1e-9);g=np.ones(len(y))
    for i in np.where(np.diff(np.r_[0,fo])==1)[0]:
        j=i+int(np.argmin(np.r_[fo[i:],0]));a0,b0=i*hop,min(len(y),j*hop);g[a0:b0]=np.clip(np.median(env[a0:b0])/env[a0:b0],.6,2.5)
    y=y*uniform_filter1d(g,int(.06*SR));y=y/abs(y).max()*.89;wavfile.write(B+f'v/{n}_9.wav',SR,(y*32000).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',B+f'v/{n}_9.wav','-b:a','192k',B+f'v/{n}_9.mp3'],check=True)
    P=pos+[fim];S_[f'{n}_9']=[[wd,P[i]/200,P[j]/200] for wd,(i,j) in zip(TX[n].split(),wt)];S_[f'{n}_9_lim']=[P[0]/200,P[-1]/200+.04];print(n,round(len(y)/SR,2),S_[f'{n}_9_lim'],[round((q-p)/200,2) for p,q in zip(P,P[1:])])
json.dump(S_,open(B+'w.json','w'))
