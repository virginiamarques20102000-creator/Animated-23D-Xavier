"""voz: afinação e sílabas (sem dependência externa)"""
import numpy as np,subprocess
SR=48000;HP=240   # 5 ms
def le(p,af):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.float32).astype(float)
def tom(x,lo,hi):
    """f0 por autocorrelação normalizada + caminho suave; 0 = sem voz"""
    from scipy.signal import butter,sosfiltfilt
    y=sosfiltfilt(butter(4,900,'lowpass',fs=SR,output='sos'),x)[::6];sr=SR//6;h=HP//6;w=int(.045*sr);n=len(x)//HP;L0,L1=int(sr/hi),int(sr/lo);C=np.zeros((n,L1-L0+1));y=np.r_[np.zeros(w),y,np.zeros(w+L1+2)]
    for i in range(n):
        c=i*h+w-w//2;a=y[c:c+w];E=np.dot(a,a)
        if E<1e-5*w*.02: continue
        for k,L in enumerate(range(L0,L1+1)): b=y[c+L:c+L+w];C[i,k]=np.dot(a,b)/np.sqrt(E*np.dot(b,b)+1e-12)
    lg=np.log2(np.arange(L0,L1+1));S=C-.015*(lg-lg[0]);D=np.zeros_like(S);P=np.zeros(S.shape,int);D[0]=S[0];pen=6.*np.abs(lg[:,None]-lg[None])
    for i in range(1,n): q=D[i-1][None]-pen;P[i]=q.argmax(1);D[i]=S[i]+q.max(1)
    k=int(D[-1].argmax());f=np.zeros(n)
    for i in range(n-1,-1,-1): f[i]=sr/(L0+k) if C[i,k]>.62 else 0;k=P[i,k]
    return f
