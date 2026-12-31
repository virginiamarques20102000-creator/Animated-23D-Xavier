"""canto70.py — autotune CLARO: a voz fica inteira (consoantes intactas, tempo da fala), só a nota é travada na escala.
Coro bem baixo e filtrado, sem eco. Prioridade: entender cada palavra."""
import sys,json,subprocess;sys.path.insert(0,'.')
import numpy as np,pyworld as pw
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt
from scipy.ndimage import gaussian_filter1d as ga
from cv import le,SR
B='k80/';C3,D3,E3,F3,G3,A3,B3,C4,D4=130.81,146.83,164.81,174.61,196.,220.,246.94,261.63,293.66
ESC=np.array([98.,110.,123.47,C3,D3,E3,F3,G3,A3,B3,C4,D4,329.6])
Y=json.load(open(B+'x/w0.json'));Y.update(json.load(open(B+'x/w1.json')))
# fala: tomada, sílabas por palavra, notas, lentidão
F=dict(s1=('s1c_1',[1,1,1,3],[C3,E3,D3,E3,G3,(E3,C3)],1.12,.9,.06),s2=('s2c_0',[1,3,1,2],[C3,E3,G3,E3,D3,E3,(G3,E3)],1.05),s3=('s3a_2',[1,1,2],[D3,G3,E3,(G3,A3)],1.12))
bp=lambda y,a,b:sosfiltfilt(butter(2,[a,b],'bandpass',fs=SR,output='sos'),y);hp=lambda y,a:sosfiltfilt(butter(2,a,'highpass',fs=SR,output='sos'),y)
def faz(n,tk,NS,mel,L,trava=.93,coro=.11):
    x=le(B+f'v/{tk}.mp3','anull');x=x/abs(x).max();P=5.;f0,t=pw.harvest(x,SR,frame_period=P,f0_floor=55,f0_ceil=420);f0=pw.stonemask(x,f0,t,SR);sp=pw.cheaptrick(x,f0,t,SR);ap=pw.d4c(x,f0,t,SR);N=len(f0)
    w=Y[tk];on,off=Y[tk+'_lim'];seg=[]
    for i,(q,k) in enumerate(zip(w,NS)):
        a=max(on,q[1]);b=(w[i+1][1] if i+1<len(w) else off)
        seg+=[(a+(b-a)*j/k,a+(b-a)*(j+1)/k) for j in range(k)]
    alvo=np.zeros(N)
    for (a,b),m in zip(seg,mel):
        i,j=int(a*200),min(N,int(b*200)+1);alvo[i:j]=np.log2(m if not isinstance(m,tuple) else m[0])
        if isinstance(m,tuple): c=int((a+(b-a)*.45)*200);alvo[c:j]=np.log2(m[1])
    alvo[:int(seg[0][0]*200)]=alvo[int(seg[0][0]*200)+1];alvo[int(seg[-1][1]*200):]=alvo[min(N-1,int(seg[-1][1]*200)-1)];alvo=ga(alvo,2.2);v=f0>0;lf=np.where(v,np.log2(np.maximum(f0,1)),0);med=np.interp(np.arange(N),np.where(v)[0],lf[v]);jeito=np.clip(med-ga(med,9),-.05,.05)
    def voz(d=0.,mult=None,form=1.):
        q=alvo if mult is None else np.log2(ESC[np.clip([int(np.argmin(abs(np.log2(ESC)-z)))+mult for z in alvo],0,len(ESC)-1)])
        q=ga(q,1.5) if mult is not None else q;f=np.where(v,2**(trava*q+(1-trava)*np.log2(np.maximum(f0,60))+jeito*.5+d/1200),0.);s=sp
        if form!=1.: k=np.arange(sp.shape[1]);s=np.stack([np.interp(k/form,k,r) for r in sp])
        return pw.synthesize(f,s.copy(order='C'),ap,SR,P*L)
    y=voz();y=y/abs(y).max();y=hp(y,115);y=y+.45*bp(y,2200,5200)   # presença: é onde moram as consoantes
    e=np.sqrt(np.convolve(y**2,np.ones(960)/960,'same'));y=y*np.minimum(2.2,(.22/np.maximum(e,.03)))**.45
    c=sum(g*bp(np.pad(voz(d,m,fm),(0,len(y)))[:len(y)],260,2600) for g,d,m,fm in((1.,6,2,1.03),(.6,-9,None,.97)))
    y=y/abs(y).max()+coro*c/abs(c).max();lim=[seg[0][0]*L,off*L];y=y[int(max(0,lim[0]-.05)*SR):int((lim[1]+.12)*SR)];o=max(0,lim[0]-.05);f=int(.06*SR);y[-f:]*=np.linspace(1,0,f);y=np.tanh(1.15*y/abs(y).max())/np.tanh(1.15)*.89
    ws=[];c_=0
    for q,k in zip(w,NS): ws.append([q[0],round(seg[c_][0]*L-o,3),round(seg[c_+k-1][1]*L-o,3)]);c_+=k
    return y,ws,np.median(f0[v])
if __name__=='__main__':
    R={}
    for n,a in F.items():
        y,ws,m=faz(n,*a);wavfile.write(B+f'x/{n}.wav',SR,(y*32000).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',B+f'x/{n}.wav','-b:a','192k',B+f'v/{n}_f.mp3'],check=True);R[n+'_f']=ws;R[n+'_f_lim']=[.03,round(len(y)/SR-.06,3)];print(n,round(len(y)/SR,2),'tom falado',round(m),ws)
    json.dump(R,open(B+'x/canto.json','w'))
