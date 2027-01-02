"""canto.py — autotune natural: a voz cantada original, com a nota presa à escala por PSOLA (nada é resintetizado)."""
import sys,subprocess;sys.path.insert(0,'.')
import numpy as np,parselmouth as pm
from parselmouth.praat import call
from scipy.io import wavfile
from scipy.signal import butter,sosfiltfilt,fftconvolve
from scipy.ndimage import gaussian_filter1d as ga,median_filter
SR=48000;B='k100/'
le=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(float)
ESC=[9,11,0,2,4,5,7]   # lá menor / dó maior
def notas(m,esc=ESC): c=[12*o+k for o in range(2,7) for k in esc];return min(c,key=lambda q:abs(q-m))
bp=lambda y,a,b:sosfiltfilt(butter(2,[a,b],'bandpass',fs=SR,output='sos'),y);hp=lambda y,a:sosfiltfilt(butter(2,a,'highpass',fs=SR,output='sos'),y)
def psola(x,f0,dt,alvo,L=1.):
    """troca só a altura (Hz por quadro); L alonga o tempo"""
    s=pm.Sound(x,SR);m=call(s,'To Manipulation',dt,60,500);t=call('Create PitchTier','p',0,len(x)/SR)
    for i,(a,b) in enumerate(zip(f0,alvo)):
        if a>0: call(t,'Add point',(i+.5)*dt,float(b))
    call([t,m],'Replace pitch tier')
    if L!=1.: d=call('Create DurationTier','d',0,len(x)/SR);call(d,'Add point',0.01,L);call([d,m],'Replace duration tier')
    return call(m,'Get resynthesis (overlap-add)').values[0]
def segue(f0,tom=0,dt=.005,prende=.92,mel=None,lim=None):
    """nota estável por trecho: segura a atual até a voz sair de verdade dela"""
    v=f0>0;i=np.arange(len(f0));m=np.where(v,69+12*np.log2(np.maximum(f0,1)/440),0);m=np.interp(i,i[v],m[v]);m=median_filter(m,9)+tom;s=ga(m,8);q=np.zeros_like(m);n=notas(s[v][4])
    if mel is None:
        ult=0
        for k in i:
            c=notas(s[k])
            if c!=n and abs(s[k]-n)>1.15 and k-ult>16: n=c;ult=k
            q[k]=n
    else:
        for a,b,z in mel: q[int(a/dt):int(b/dt)]=z
        q[:int(mel[0][0]/dt)]=mel[0][2];q[int(mel[-1][1]/dt):]=mel[-1][2]
    alvo=ga(q,2.6)
    # vibrato leve só onde a nota dura
    mud=np.r_[0,np.nonzero(np.diff(q))[0]+1,len(q)];vib=np.zeros_like(q)
    for a,b in zip(mud,mud[1:]):
        if (b-a)*dt>.42: k=np.arange(b-a)*dt;vib[a:b]=.26*np.clip((k-.22)/.2,0,1)*np.sin(2*np.pi*5.4*k)
    r=alvo*prende+(1-prende)*m+vib;return 440*2**((r-69)/12),q
def harm(q,g):
    """a voz de cima, dentro da escala"""
    c=sorted(12*o+k for o in range(2,7) for k in ESC);return np.array([c[min(len(c)-1,c.index(int(z))+g)] for z in q])
_r=np.random.default_rng(4);_k=np.arange(int(1.3*SR))/SR;SALA=np.stack([bp(_r.normal(0,1,len(_k)),350,6500)*np.exp(-_k*4.6)*np.minimum(1,_k/.012) for _ in range(2)],1);SALA/=np.sqrt((SALA**2).sum(0))
def faz(tk,sai,tom=0,L=1.,mel=None,co=.20,a=0,b=99,fim=.10):
    x=le(B+f'v/{tk}.mp3');x=x[int(a*SR):int(b*SR)];x=x/abs(x).max();dt=.005;p=pm.Sound(x,SR).to_pitch_ac(dt,65,octave_cost=.02,octave_jump_cost=.8,voicing_threshold=.35,pitch_ceiling=420);o=p.xs()[0];f=p.selected_array['frequency'];f=np.concatenate([np.zeros(int(round((o-dt/2)/dt))),f])
    al,q=segue(f,tom,mel=mel);y=psola(x,f,dt,al,L);h=harm(q,2);z=psola(x,f,dt,440*2**((ga(h.astype(float),3)+.06-69)/12),L);w=psola(x,f,dt,al*2**(9/1200),L)
    y=hp(y,95);y=y+.38*bp(y,2300,6500);e=np.sqrt(np.convolve(y**2,np.ones(1440)/1440,'same'));y=y*np.minimum(2.4,(.20/np.maximum(e,.03)))**.42;y/=abs(y).max()
    e=np.nonzero(np.convolve(abs(y),np.ones(960)/960,'same')>.02)[0];i,j=max(0,e[0]-int(.03*SR)),min(len(y),e[-1]+int(fim*SR));y,z,w=[k[i:j] if len(k)>=j else np.pad(k,(0,j-len(k)))[i:j] for k in(y,z,w)]
    c=int(.05*SR);y[-c:]*=np.linspace(1,0,c);N=len(y)+int(1.1*SR);o=np.zeros((N,2));o[:len(y)]+=y[:,None]
    z=bp(z,220,5200);z/=abs(z).max();w=bp(w,250,6000);w/=abs(w).max()
    for k,g,d,pn in((z,co,.016,.35),(z,co*.8,.027,-.5),(w,co*.9,.021,-.35),(w,co*.9,.012,.5)): d=int(d*SR);n=len(k);o[d:d+n,0]+=k*g*(1-pn)*.7;o[d:d+n,1]+=k*g*(1+pn)*.7
    m=bp(o.mean(1),300,7000);o+=.15*np.stack([fftconvolve(m,SALA[:,c_])[:N] for c_ in(0,1)],1);o/=abs(o).max()/.9
    wavfile.write(sai,SR,(o*32000).astype(np.int16));return round(len(y)/SR,2),sorted(set(q[f>0]))
if __name__=='__main__':
    T=dict(a1=('sB_0',0),a2=('sB_0',4),a3=('sB_7',0),a4=('sC_0',3),a5=('sD_1',0),a6=('sA_2',5),a7=('sA_1',4),a8=('s1d_1',0),a9=('sB_5',0),b1=('sG_4',0),b2=('sG_1',0),b3=('s2a_3',0),b4=('sG_5',-4))
    for n,(t,d) in T.items(): print(n,t,*faz(t,f'k100/x/c_{n}.wav',d))
