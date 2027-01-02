"""canto.py — falas cantadas: nota fixa por sílaba (PSOLA próprio), sílabas no tempo da batida e coral de 4 vozes no tom da música
   python3 canto.py  -> v/<fala>_c.wav (48 kHz, já no tempo final da fala)"""
import sys;sys.path.insert(0,'/caminho/do/projeto/nv')
from cv import *
from scipy.io import wavfile
B='/caminho/do/projeto/nv/k46/';BPM=122.7;U=60/BPM/4;PI='rubberband=pitch=.90'
N_=dict(A2=110.,C3=130.81,D3=146.83,E3=164.81,G3=196.,A3=220.,C4=261.63,D4=293.66,E4=329.63)
# fala: tomada, filtro, faixa de f0, [(ini ms, fim ms, nota, duração em semicolcheias, nota final)], (fala original, filtro, até onde fica falada), início do canto na fala (s)
CANTO=dict(
 v2=('v2_0','anull',(60,250),[(60,270,'C3',1.5),(270,430,'D3',1),(430,730,'E3',2),(730,1090,'G3',4.5),(1090,1420,'E3',2)],None,0.),
 f1=('f1_1',PI,(60,240),[(90,330,'A2',2),(330,700,'C3',2),(700,985,'D3',2),(985,1500,'E3',6),(1500,1800,'C3',1.6)],('f1_0','atempo=1.05,rubberband=pitch=.88',1.63),1.70),
 f3=('f3_0',PI,(60,240),[(40,200,'A2',1),(200,470,'C3',3),(470,1140,'E3',6,'D3'),(1140,1270,'A2',1.6)],('f3_1','atempo=1.05,rubberband=pitch=.88',.99),1.08),
 m1=('m1_1','anull',(80,220),[(985,1180,'C3',2),(1180,1640,'G3',6,'E3'),(1640,1900,'D3',2)],('m1_1','atempo=1.0',.78),.74),
 s1=('s1_2','anull',(100,300),[(60,215,'A3',2),(215,460,'C4',2),(460,590,'C4',1),(590,770,'D4',2),(770,1130,'E4',2),(1130,1400,'D4',1),(1690,1860,'C4',1.4),(1860,2460,'D4',5,'E4'),(2460,2720,'A3',1.8)],('s1_1','atempo=1.05',1.12),1.38))
def marcas(x,f):
    """um pulso por período, no pico"""
    from scipy.signal import butter,sosfiltfilt
    y=sosfiltfilt(butter(2,700,'lowpass',fs=SR,output='sos'),x);y=y if abs(y.max())>abs(y.min()) else -y;M=[];i=0;n=len(f)
    while i<n:
        if f[i]<=0: i+=1;continue
        j=i
        while j<n and f[j]>0: j+=1
        T=SR/f[i];a=i*HP;p=a+int(np.argmax(y[a:a+int(T)+1]));
        while p<min(j*HP,len(x)-1):
            M.append(p);T=SR/f[min(j-1,p//HP)];c=int(p+T*.8);d=int(p+T*1.2)+1
            if d>=len(x): break
            p=c+int(np.argmax(y[c:d]))
        i=j
    return np.array(M)
def canta(x,f,mk,S,semi=0,det=1.,vib=1.):
    """S = sílabas; devolve o canto: tempo novo por sílaba e altura nova"""
    D=[s[3]*U for s in S];n=int((sum(D)+.05)*SR);y=np.zeros(n);t0=0.;lf=None;pos=0.
    TER={'A':3,'C':4,'D':3,'E':3,'G':4}
    seg=[]
    for s,d in zip(S,D):
        a,b=s[0]/1000,s[1]/1000;fr=np.arange(int(a*200),min(len(f),int(b*200)));v=fr[f[fr]>0];on=(v[0]/200-a) if len(v) else .0;fi=(v[-1]+1)/200 if len(v) else b;k0=min(on,.085);k1=min(b-fi,.05) if len(v) else 0
        seg.append((t0,t0+d,a+on-k0,a+on,max(fi,a+on+.02),fi+k1,k0,k1));t0+=d
    q=0
    while pos<n/SR-.03:
        while q<len(S)-1 and pos>=seg[q][1]: q+=1
        A,Z,i0,i1,i2,i3,k0,k1=seg[q];r=pos-A
        if r<k0: ti=i0+r
        elif pos>Z-k1: ti=min(i3,i2+pos-(Z-k1))
        else: ti=i1+(i2-i1)*(r-k0)/max(1e-3,Z-k1-A-k0)*.98
        g=min(len(f)-1,int(ti*200));no=N_[S[q][2]];nm=S[q][2]
        if len(S[q])>4 and pos>Z-.28: no=N_[S[q][4]];nm=S[q][4]
        l=np.log2(no)+(TER[nm[0]] if semi=='t' else semi)/12+np.log2(det);long=D[q]>.45
        if long: l+=vib*.010*np.sin(2*np.pi*5.6*r)*min(1,max(0,(r-.22)/.25))
        lf=l if lf is None else lf+(l-lf)*.42
        if f[g]>0 or (k0<=r and pos<Z-k1):
            m=mk[np.argmin(abs(mk-ti*SR))];T0=SR/f[min(len(f)-1,m//HP)] if f[min(len(f)-1,m//HP)]>0 else SR/np.median(f[f>0]);T=SR/2**lf;w=int(min(T0,T*1.15))
            gr=x[max(0,m-w):m+w];w0=min(m,w);gr=gr*np.hanning(2*w)[w-w0:w-w0+len(gr)];p=int(pos*SR)-w0;h=np.sqrt(T/T0)
            u=max(0,-p);e=min(len(gr),n-p);y[p+u:p+e]+=gr[u:e]*h;pos+=T/SR
        else:
            w=360;m=int(ti*SR)+int(np.random.default_rng(int(pos*1e4)).integers(-60,60));gr=x[max(0,m-w):m+w]
            if len(gr)==2*w: p=int(pos*SR);a_=max(0,p-w);gr=(gr*np.hanning(2*w))[a_-(p-w):];e=min(len(gr),n-a_);y[a_:a_+e]+=gr[:e]
            pos+=w/SR
    return y
if __name__=='__main__':
    for n,(tk,af,(lo,hi),S,orig,ini) in CANTO.items():
        x=le(B+f'c/{tk}.mp3',af);x/=abs(x).max();f=tom(x,lo,hi);mk=marcas(x,f);y=canta(x,f,mk,S)
        for semi,det,at,g in(('t',1.004,.012,.42),(7,.996,.020,.38),(-12,1.,.0,.14 if n=='s1' else .28)): z=canta(x,f,mk,S,semi,det,.6);k=int(at*SR);y[k:]+=z[:len(z)-k]*g
        # volume firme na vogal longa
        e=np.sqrt(np.convolve(y**2,np.ones(2400)/2400,'same'))+1e-4;y=y*np.clip(np.median(e[e>.2*e.max()])/e,.6,1.8)**.7;y/=np.sqrt((y[abs(y)>.05*abs(y).max()]**2).mean())
        k=int(.03*SR);y[-k:]*=np.linspace(1,0,k)
        if orig:
            o=le(B+f'v/{orig[0]}.mp3',orig[1])[:int(orig[2]*SR)];o/=np.sqrt((o[abs(o)>.05*abs(o).max()]**2).mean());o[-k:]*=np.linspace(1,0,k);i=int(ini*SR);r=np.zeros(max(len(o),i+len(y)));r[:len(o)]+=o;r[i:i+len(y)]+=y;y=r
        y=y/abs(y).max()*.9;wavfile.write(B+f'v/{n}_c.wav',SR,(y*32000).astype(np.int16));print(n,round(len(y)/SR,2),'canto',round(sum(s[3] for s in S)*U,2))
