import numpy as np,subprocess
from scipy.signal import butter,sosfilt
R=48000;B='/tmp/claude-0/s/651813703852/scratchpad/';D=14.15;N=int(D*R);o=np.zeros((N,2));g=np.random.default_rng(2);T=np.arange(N)/R
le=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ac','1','-ar',str(R),'-'],capture_output=True).stdout,np.float32).astype(float)
f=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
def poe(x,t,k,pan=0.): i=int(t*R);x=x[:max(0,N-i)];o[i:i+len(x),0]+=x*k*(1-max(0,pan));o[i:i+len(x),1]+=x*k*(1+min(0,pan))
v=f(g.normal(size=N),180,900);v/=v.std();poe(v*(.55+.45*np.sin(T*.9)*np.sin(T*.37+1)),0,.022)      # vento
dr=sum(np.sin(2*np.pi*h*T+3*np.sin(T*.5+h))*a for h,a in((55,.5),(82.4,.25),(110,.2),(130.8,.16),(164.8,.09)));poe(dr*np.clip(T/1.2,0,1)*(.8+.2*np.sin(T*.8)),0,.085)
q=np.arange(int(.05*R))/R;gr=np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.05)**2     # grilos
for k in range(28):
    for j in range(3): poe(gr,.3+k*.49+j*.06,.012,.6 if k%2 else -.6)
def tam(t,k,h=78): q=np.arange(int(.55*R))/R;poe(np.sin(2*np.pi*(h*q+9*(1-np.exp(-q*30))/30*6))*np.exp(-q*8)+.25*f(g.normal(size=len(q)),300,1500)*np.exp(-q*40),t,k)
for k in range(int((D-2.7)/1.12)):      # atabaque
    b=2.75+k*1.12;tam(b,.24);tam(b+.42,.12,104);tam(b+.70,.15,92)
def passo(t,k): q=np.arange(int(.2*R))/R;poe(f(g.normal(size=len(q)),150,2200)*np.exp(-q*34)*2.2+.6*np.sin(2*np.pi*70*q)*np.exp(-q*28),t,k,.35*(5.9-t)/3.2)
for k in range(8):
    t=2.7+(k*.5+.04-.1)*1.12
    if 2.7<=t<5.85: passo(t,.10+.035*k)
for i in range(4): q=np.arange(int(.5*R))/R;poe(f(g.normal(size=len(q)),300,2400)*np.sin(np.pi*np.minimum(1,q/.5))**2*np.exp(-q*5),2.7+.25*i,.35,(-.6,-.3,.4,.6)[i])
for n,t,k in(('h0_0',.55,.80),('e1_0',6.15,.85)): x=le(B+f'p6/v/{n}.mp3');poe(x/np.abs(x).max(),t,k)
q=np.arange(int(1.1*R))/R;poe(f(g.normal(size=len(q)),40,140)*np.exp(-q*3)*1.6+np.sin(2*np.pi*46*q)*np.exp(-q*3.2),12.95,.45)
o*=np.clip((D-T)/.35,0,1)[:,None];o=np.tanh(o*1.1);assert np.isfinite(o).all();open(B+'d8/som.f32','wb').write(o.astype(np.float32).tobytes())
