import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=10.;n=int(SR*D);K='../ld/w/k25/sfx/';rg=np.random.default_rng(3)
def le(f,ss=0,d=None): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
O=np.zeros((n,2))
def poe(x,t,g=1,pan=0):
    i=int(t*SR);x=x[:n-i];O[i:i+len(x),0]+=x*g*(1-max(0,pan));O[i:i+len(x),1]+=x*g*(1+min(0,pan))
def nm(x): return x/np.abs(x).max()
v=nm(le('voz/B0.mp3'));v=sosfilt(butter(2,75,'high',fs=SR,output='sos'),v)
ir=rg.normal(0,1,int(.7*SR))*np.exp(-np.arange(int(.7*SR))/SR*8);ir=bp(ir,250,4500);ir/=np.sqrt((ir**2).sum())
poe(v,2.3,.8);w=fftconvolve(v,ir);poe(w,2.32,.07,-.3);poe(np.roll(w,300),2.32,.07,.3)
T=np.arange(n)/SR
m=nm(le(K+'mk_LongNoteTwo.mp3',30,D+.1))[:n];e=np.interp(T,[0,1.5,2.3,6,6.3,8.3,8.5,9.7,9.72,10],[0,.32,.2,.24,.36,.36,.4,.42,0,0]);O+=(m*e)[:,None]
for p,a in((55,.10),(82.5,.06),(110.4,.035)): O+=(np.sin(2*np.pi*p*T)*a*np.interp(T,[4.8,6.4,8.4,9.7,9.72],[0,.8,1,1.3,0])*(1+.2*np.sin(T*5)))[:,None]
def papel(d,s):
    r=np.random.default_rng(s);x=bp(r.normal(0,1,int(d*SR)),1800,9000);g=np.interp(np.arange(len(x)),np.linspace(0,len(x),int(d*40)),r.random(int(d*40))**4);return nm(x*g*np.sin(np.linspace(0,np.pi,len(x))))
poe(papel(.8,1),.1,.16);poe(papel(.4,2),1.5,.08);poe(papel(.5,3),4.6,.12)
for i in range(10):   # relogio
    x=bp(rg.normal(0,1,1400),1800+500*(i%2),4200)*np.exp(-np.arange(1400)/160);poe(nm(x),i+.45,.055,.4)
def bum(d=1.6,f=48): t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*(f*t+9*(1-np.exp(-t*14))/1.4))*np.exp(-t*3.2)
poe(bum(),4.98,.35);poe(bum(1.2,55),6.22,.3);poe(bum(1.4,42),8.72,.75);poe(nm(le(K+'horror-hit-soundpack-1/bassy_9.mp3'))[:int(1.3*SR)],8.72,.3)
O[int(9.74*SR):]*=np.linspace(1,0,n-int(9.74*SR))[:,None]**2
O=np.tanh(O*1.1);O/=np.abs(O).max()/.95
import wave
with wave.open('som.wav','wb') as f: f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes((O*32767).astype('<i2').tobytes())
