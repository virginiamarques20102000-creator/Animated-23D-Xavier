import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
R=48000;n=int(5.4*R);t=np.arange(n)/R;G=np.random.RandomState(2);f=lambda x,a,b=None:sosfilt(butter(2,(a,b) if b else a,'band' if b else 'high',fs=R,output='sos'),x)
le=lambda p:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar',str(R),'-'],capture_output=True).stdout,np.float32)
v=le('f1.mp3');v=v/abs(v).max();V=np.zeros(n);i=int(.75*R);V[i:i+len(v)]=v[:n-i]
ir=G.randn(int(.9*R))*np.exp(-np.arange(int(.9*R))/R*7);ir=f(ir,300,4500);rv=fftconvolve(V,ir)[:n];rv/=abs(rv).max();V=V*.80+rv*.09
sw=lambda a,b:np.clip((t-a)/(b-a),0,1)
def canal(q):
    g=np.random.RandomState(q);w=f(g.randn(n),250,900)*(.6+.4*np.sin(t*1.3+q))+.5*f(g.randn(n),1200,3200)*(.5+.5*np.sin(t*.9+2*q))**2;w=w/abs(w).max()*.10
    m=sum(a*np.sin(2*np.pi*h*(1+.0012*(q-1))*t+q*k)*(.7+.3*np.sin(t*(.6+.2*k))) for k,(h,a) in enumerate(((110,.5),(164.8,.4),(220,.42),(261.6,.34),(329.6,.24),(440,.14))));m=m/abs(m).max()*.115*sw(0,1.2)
    # poeira/tecido e sombra que passa: sopro que cresce e some + batida grave
    s=f(g.randn(n),500,2600);e=np.exp(-((t-4.62)/.28)**2);s=s/abs(s).max()*.38*e;b=np.zeros(n);k=t>4.5;u=t[k]-4.5;b[k]=(np.sin(2*np.pi*(58*u+22*(1-np.exp(-u*9))))+.45*np.sin(2*np.pi*(180*u+20*(1-np.exp(-u*9)))))*np.exp(-u*4.2)*.42
    r=f(g.randn(n),1800,5200);r=r/abs(r).max()*.07*(np.exp(-((t-.95)/.10)**2)+np.exp(-((t-2.8)/.10)**2)+1.2*np.exp(-((t-4.75)/.14)**2))
    return w+m*(1-.7*sw(4.35,4.6))+s+b+r
o=np.stack([V+canal(1),V+canal(2)],1);o*=np.minimum(1,(5.4-t)/.25)[:,None];o=np.tanh(o*1.15);o=o/abs(o).max()*.9;wavfile.write('som.wav',R,(o*32767).astype(np.int16))
