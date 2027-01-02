"""canto_n.py — canto coral NATURAL: a voz de verdade é afinada por sobreposição de ciclos (Praat), com deslize entre notas,
vibrato humano e um coro de vozes levemente diferentes por trás. Mantém começo e duração do canto_v.py."""
import sys,json,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,'/caminho/do/projeto/nv')
import numpy as np,pyworld as pw,subprocess,parselmouth as pm
from parselmouth.praat import call
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import gaussian_filter1d as ga
from cv import le,SR
B='/caminho/do/projeto/nv/k52/';LENTO=1.12
C2,G2,A2,C3,D3,E3,F3,G3,A3,B3,C4,D4,E4=65.41,98.,110.,130.81,146.83,164.81,174.61,196.,220.,246.94,261.63,293.66,329.63
ESC=[C3,D3,E3,F3,G3,A3,B3,C4,D4,E4,E4*1.0595,392.,440.]
F=dict(c1=('c1_0',[2,1,3,1],[C3,E3,G3,E3,G3,A3,(G3,1.05,E3)]),c2=('c2_2',[1,2,1,2],[C3,E3,G3,E3,(A3,.95,G3),E3]),c3=('c3_2',[3,1,3],[E3,G3,E3,C3,E3,(A3,.95,G3),E3]),c4=('c4_0',[2,2,1,2,1,1],[C3,E3,G3,E3,C3,E3,G3,G3,(A3,1.0,B3)]))
W=json.load(open(B+'w.json'));rg=np.random.default_rng(3)
def passo(nt,k): return ESC[int(np.argmin([abs(np.log(nt/e)) for e in ESC]))+k]   # terça/quinta dentro do tom
def canta(x,xs,xd,fo,seed=0,form=1.):
    """x voz original; xs tempos de origem -> xd tempos de destino; fo(t) = nota em Hz no tempo de destino"""
    s=pm.Sound(x.astype(np.float64),SR)
    if form!=1.: s=call(s,'Change gender',65,420,form,0,1.,1.)
    m=call(s,'To Manipulation',.005,65,420);d=call('Create DurationTier','d',0,len(x)/SR);e=.0006
    for a,b,p,q in zip(xs,xs[1:],xd,xd[1:]): r=(q-p)/max(1e-4,b-a);call(d,'Add point',a+e,r);call(d,'Add point',b-e,r)
    p_=call('Create PitchTier','p',0,len(x)/SR)
    for t in np.arange(0,len(x)/SR,.005): call(p_,'Add point',float(t),float(fo(np.interp(t,xs,xd))))
    call([m,d],'Replace duration tier');call([m,p_],'Replace pitch tier');return call(m,'Get resynthesis (overlap-add)').values[0]
for n,(tk,NS,mel) in F.items():
    if len(sys.argv)>1 and sys.argv[1]!=n: continue
    LENTO=1.42 if n=='c4' else 1.12
    x=le(B+f'c/{tk}.mp3','anull');x=x/abs(x).max();f0,t=pw.harvest(x,SR,frame_period=5.,f0_floor=60,f0_ceil=400);N=len(f0);hop=int(SR*.005);e=np.array([np.sqrt((x[i*hop:(i+1)*hop]**2).mean()) if i*hop<len(x) else 0 for i in range(N)]);es=np.convolve(e,np.ones(7)/7,'same');w=W[tk]
    if len(w)!=len(NS): w=[w[0][:1]+[w[0][1],w[0][1]+.14]]+[['',w[0][1]+.14,w[-3][2] if len(w)>3 else w[1][2]]]+w[-2:]
    seg=[]
    for (q,a,b),k in zip(w,NS):
        a,b=int(a*200),min(N-1,int(b*200)+(6 if q is w[-1][0] else 0));c=[a]
        for j in range(1,k): m=a+(b-a)*j/k;h=max(3,int((b-a)/k*.38));r=np.arange(int(m-h),int(m+h)+1);c.append(int(r[np.argmin(es[r]/es.max()+.004*abs(r-m))]))
        c.append(b);seg+=[[u,max(u+4,v)] for u,v in zip(c,c[1:])]
    # mapa de tempo igual ao da versão anterior
    xs=[0.];xd=[0.];o=0.;ant=max(0,seg[0][0]-8);xs[0]=ant/200;ini=[];pos=[]
    def anda(b,d):
        global o
        o+=d;xs.append(b/200);xd.append(o)
    for (a,b),nt in zip(seg,mel):
        if a>ant: g=a-ant;anda(a,min(g,60 if g>60 else g)/200)
        pos.append(o)
        if isinstance(nt,tuple):
            vv=[i for i in range(a,b) if f0[i]>0]
            if len(vv)<12: vv=[a+i for i in range(b-a) if e[a+i]>.4*e[a:b].max()]
            ee=e[vv];ft=[i for i,z in zip(vv,ee) if z>.6*ee.max()];vv=ft if len(ft)>=6 else vv;m0=vv[len(vv)//5];m1=max(m0+3,vv[-1-len(vv)//5]);anda(m0,(m0-a)/200) if m0>a else None;L0=o;anda(m1,nt[1]);L1=o;anda(b,(b-m1)/200)
        else: anda(b,max(30,int((b-a)*LENTO))/200)
        ant=b
    fim=o;zz=min(N,ant+24);anda(zz-1,(zz-1-ant)/200);xs=np.array(xs);xd=np.array(xd)
    k=np.concatenate([[True],np.diff(xs)>1e-4]);xs,xd=xs[k],xd[k]
    # melodia: escorrega de uma nota para a outra, com sobra da entonação falada
    T=np.arange(0,xd[-1]+.05,.005);nota=np.zeros(len(T));P=pos+[fim+1.]
    for i,nt in enumerate(mel):
        q=(T>=P[i]-.02)&(T<P[i+1]-.02);nota[q]=np.log2(nt[0] if isinstance(nt,tuple) else nt)
        if isinstance(nt,tuple): u=np.clip((T-(P[i+1] if i+1<len(mel) else fim)+.30)/.16,0,1);nota[q]=(np.log2(nt[0])+(np.log2(nt[2])-np.log2(nt[0]))*(u*u*(3-2*u)))[q]
    nota[nota==0]=nota[nota>0][0];src=np.interp(T,xd,xs);v=f0>0;lf=np.interp(np.arange(N),np.where(v)[0],np.log2(f0[v]));fala=np.interp(src*200,np.arange(N),lf);jeito=fala-ga(fala,14);jeito=np.clip(jeito,-.09,.09)+.10*np.clip(ga(fala,14)-np.median(fala),-.35,.35)
    vib=np.clip((T-L0-.22)/.35,0,1)*np.clip((L1+.12-T)/.15,0,1)
    def melodia(d=0.,sd=0,lig=7.,pv=.32,fv=5.2,grau=0,oit=0.):
        g=np.random.default_rng(sd+11);nn=nota.copy()
        if grau: nn=np.array([np.log2(passo(2**q,grau)) for q in nota])
        r=ga(nn+oit,lig);der=ga(g.normal(0,1,len(T)),24);der=der/der.std()*.010
        return 2**(r+jeito*(.75 if sd==0 else .45)+der+d/1200+vib*pv/12*np.sin(2*np.pi*(fv+.25*np.sin(T*1.7+sd))*T+sd))
    def voz(**k):
        fm=k.pop('form',1.);at=k.pop('at',0.);m=melodia(**k);y=canta(x,xs,xd,lambda q:np.interp(q,T,m),form=fm);return np.r_[np.zeros(int(at*SR)),y]
    Ls=int((xd[-1]+.02)*SR);aj=lambda y:np.pad(y[int((xs[0])*SR):] if 0 else y,(0,max(0,Ls-len(y))))[:Ls]
    # o Praat mantém o trecho antes de xs[0] com duração 1: corta
    cort=lambda y,at=0.:aj(np.r_[y[:0],y[int(xs[0]*SR):]])
    lead=cort(voz(sd=0));fil=lambda y,a,b:sosfilt(butter(2,[a,b],'bandpass',fs=SR,output='sos'),y)
    coro=np.zeros(Ls)
    for g,f_,d,a_,fm,sd in((dict(grau=2),.30,6,.017,1.05,1),(dict(grau=2),.20,-9,.031,.96,2),(dict(grau=4),.24,-5,.024,1.08,3),(dict(grau=4),.15,9,.038,.99,4),(dict(oit=-1.),.26,0,.010,.94,5),(dict(),.24,-11,.028,1.03,6),(dict(),.20,12,.036,.97,7)): coro+=f_*fil(cort(voz(d=d,sd=sd,at=a_,form=fm,pv=.25,fv=4.9+.12*sd,**g)),140,5200)
    y=lead+.85*coro/ max(1e-6,1);y=y/abs(y).max()
    # espaço curto de sala, macio
    q=np.random.default_rng(1).normal(0,1,int(.55*SR))*np.exp(-np.arange(int(.55*SR))/SR/.13);q=fil(q,250,4200);q/=np.sqrt((q**2).sum());y=y+.11*np.r_[np.zeros(int(.018*SR)),fftconvolve(y,q)][:Ls]
    y=np.tanh(1.25*y/abs(y).max())/np.tanh(1.25);f=int(.05*SR);y[-f:]*=np.linspace(1,0,f);y*=.89/abs(y).max()
    wavfile.write(B+f'v/{n}_9.wav',SR,(y*32000).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',B+f'v/{n}_9.wav','-b:a','192k',B+f'v/{n}_9.mp3'],check=True);wavfile.write(B+f'v/{n}_lead.wav',SR,(lead/abs(lead).max()*28000).astype(np.int16));print(n,'dura',round(Ls/SR,2),'fim',round(fim,3),[round(p,2) for p in pos])
    P2=pos+[fim];c_=0;ws=[]
    for q_,k_ in zip(w,NS): ws.append([q_[0],round(P2[c_],3),round(P2[c_+k_],3)]);c_+=k_
    W[n+'_9']=ws;W[n+'_9_lim']=[.03,round(fim,3)];json.dump(W,open(B+'w.json','w'))
    if len(sys.argv)>2:
        m=melodia(sd=0);p=pm.Sound(lead,SR).to_pitch(.02,65,420);print([(round(a,2),round(b),round(float(np.interp(a+xs[0],T,m)))) for a,b in zip(p.xs(),p.selected_array['frequency'])][::3]);print('jeito',jeito.min(),jeito.max())
