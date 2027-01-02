import numpy as np,subprocess,sys
R=48000;B='/tmp/claude-0/s/651813703852/scratchpad/';le=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(R),'-'],capture_output=True).stdout,np.float32)
N=int(208/24*R);o=np.zeros(N);rg=np.random.default_rng(3)
def poe(x,t,g):
    i=int(t*R);x=x[:max(0,N-i)];o[i:i+len(x)]+=x*g
def passo(t,g):
    q=np.arange(int(.18*R))/R;n=np.convolve(rg.normal(size=len(q)),np.ones(22)/22,'same')*3;poe(n*np.exp(-q*45)+.9*np.sin(2*np.pi*(95-160*q)*q)*np.exp(-q*30),t,g)

f0=.1
for k in range(12):
    t=(k*.5+.04-f0)*1.12
    if 0<=t<3.35: passo(t,.30)
v=le(B+'p6/v/h1_0.mp3');poe(v/np.abs(v).max(),3.4+.35,.85)
for k in range(9):
    t=(k*.5+.02)*.70
    if t<1.6: passo(7.0+t,.42)
o=np.tanh(o*1.1)*.9;open(B+'p7/som.f32','wb').write(o.astype(np.float32).tobytes())
