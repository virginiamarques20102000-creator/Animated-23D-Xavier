"""camera.py saida.mp4 [a b] — câmera de cinema por cima dos quadros prontos: mão, aproximações, inclinação, tranco; junta com o som"""
import sys,os,math,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
B='/tmp/claude-0/s/651813703852/scratchpad/p2';W,H,F,FIM=1080,1920,24,58.0
C=[('acorda',0,1.55),('quarto',1.55,4.1),('vila',4.1,5.95),('gente_',5.95,7.9),('lua',7.9,11.0),('salao',11.0,14.4),('entende',14.4,17.3),('rua',17.3,20.5),('moca1',20.5,23.7),('pergunta',23.7,25.75),('maos',25.75,28.8),('corre1',28.8,32.0),('corre2',32.0,35.05),('cai',35.05,38.35),('segura',38.35,41.3),('duvida',41.3,47.1),('fala_',47.1,51.8),('olhos',51.8,54.55),('some_',54.55,55.6)]
S=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a))))
def seco(t,t0,d=.16):   # aproximação seca com um pequeno passar do ponto
    q=(t-t0)/d;return 0. if q<=0 else 1-math.exp(-3.2*q)*math.cos(2.4*q)
# (tempo na cena, zoom a mais, x, y do foco 0..1, aproximação seca?)
K=dict(acorda=[(.46,.09,.5,.42)],quarto=[(1.30,.07,.5,.42)],gente_=[(.70,.05,.6,.5),(1.25,.05,.7,.5)],lua=[(.42,.05,.5,.35),(1.5,.06,.5,.4)],entende=[(1.35,.10,.5,.42)],moca1=[(1.70,.08,.55,.36)],pergunta=[(.22,.07,.5,.48)],maos=[(1.55,.08,.52,.50)],corre1=[(1.35,.07,.66,.45)],corre2=[(1.5,.06,.5,.62)],cai=[(1.75,.06,.5,.42)],segura=[(.02,.07,.42,.50),(1.5,.06,.45,.62)],duvida=[(3.05,.09,.42,.42)],fala_=[(2.05,.07,.52,.42)],olhos=[(2.18,.10,.55,.47)])
# mão (tremor em px), inclinação lenta (graus), arrasto lento (px)
M=dict(vila=(4,1.6,18),gente_=(6,1.2,14),lua=(3,1.0,10),salao=(4,-1.6,16),rua=(5,1.4,18),corre1=(15,2.4,16),corre2=(15,-2.4,16),cai=(9,2.6,12),segura=(8,-1.8,12),duvida=(4,1.2,14),fala_=(3,-1.0,10),olhos=(3,1.2,6),some_=(6,1.5,6))
TR=[(.0,.0),(8.32,22),(9.40,20),(35.15,26),(35.8,18),(38.36,30),(53.97,16)]   # trancos no compasso dos impactos do som
def mao(t,s): return .55*math.sin(t*5.1+s)+.30*math.sin(t*9.7+s*2.1)+.15*math.sin(t*17.3+s*3.7)
def pose(T):
    j=next(k for k,(n,a,b) in enumerate(C) if T<b-1e-6);n,a,b=C[j];t=T-a;D=b-a;m,g,ar=M.get(n,(4,1.0 if j%2 else -1.0,12));e=S(-.15*D,D*1.15,t);z=1.035+m*.0014+abs(g)*.012;fx=fy=0;z0=z
    for t0,k,x,y in K.get(n,[]): v=seco(t,t0)*k;z+=v;fx+=(x-.5)*W*v;fy+=(y-.5)*H*v
    s=j*1.7;dx=m*mao(T,s)+ar*(2*e-1)*(1 if j%2 else -1)-fx;dy=m*1.1*mao(T,s+9)-fy;r=g*(e-.5)+.05*m*mao(T*.8,s+4)
    for t0,k in TR:
        q=T-t0
        if 0<=q<.55 and k: w=k*math.exp(-q*8);dx+=w*math.sin(q*61);dy+=w*math.cos(q*53);r+=w*.03*math.sin(q*47)
    c=abs(math.sin(math.radians(r)));z=max(z,1+2*max((abs(dx)+c*H/2)/W,(abs(dy)+c*W/2)/H)+.004);return z,dx,dy,r
def matriz(p): z,dx,dy,r=p;A=cv2.getRotationMatrix2D((W/2,H/2),r,z);A[:,2]+=(dx,dy);return A
def quadro(i):
    T=i/F
    if T>=C[-1][2]: return np.zeros((H,W,3),np.uint8)
    o=cv2.imread(f'{B}/f/{i:05d}.png');p=pose(T);k=next(k for k,(n,a,b) in enumerate(C) if T<b-1e-6);q=pose(T-1/F) if T-1/F>=C[k][1] else p;v=abs(p[0]-q[0])*H/2+abs(p[1]-q[1])+abs(p[2]-q[2])
    if v<11: return cv2.warpAffine(o,matriz(p),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
    n=5;s=np.zeros((H,W,3),np.float32)      # rastro de movimento nas aproximações rápidas
    for u in np.linspace(-.5,0,n): s+=cv2.warpAffine(o,matriz([x+(x-y)*u for x,y in zip(p,q)]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return np.clip(s/n+.5,0,255).astype(np.uint8)
if __name__=='__main__':
    cv2.setNumThreads(1);a,b=(int(float(x)*F) for x in(sys.argv[2:4] if len(sys.argv)>3 else (0,FIM)));vf='eq=gamma=1.20:contrast=1.10:saturation=1.06,unsharp=5:5:0.45:3:3:0'
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-ss',str(a/F),'-i',f'{B}/som.wav','-vf',vf,'-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(3) as ex:
        for k in range(a,b,24):
            for o in ex.map(quadro,range(k,min(b,k+24))): ff.stdin.write(o.tobytes())
    ff.stdin.close();sys.exit(ff.wait())
