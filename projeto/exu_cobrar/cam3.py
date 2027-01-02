"""camera.py saida.mp4 [a b] — câmera de cinema por cima dos quadros prontos: mão, aproximações, inclinação, tranco; junta com o som"""
import sys,os,math,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
B='/tmp/claude-0/s/651813703852/scratchpad/p3';W,H,F,FIM=1080,1920,24,63.0
C=[('fechadura',0,2.25),('berco',2.25,5.7),('topo',5.7,7.5),('chega',7.5,9.9),('velas',9.9,12.4),('brasa',12.4,15.6),('pergunta',15.6,18.9),('responde',18.9,21.7),('maos',21.7,25.5),('casa',25.5,27.95),('carro',27.95,28.7),('dinheiro',28.7,29.5),('tudo',29.5,31.0),('acha',31.0,33.3),('foto',33.3,38.6),('luz_cai',38.6,41.6),('espelho',41.6,44.9),('atras',44.9,48.2),('implora',48.2,53.5),('cumpriu',53.5,55.6),('jantar',55.6,59.45),('janela',59.45,62.2)]
S=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a))))
def seco(t,t0,d=.16):   # aproximação seca com um pequeno passar do ponto
    q=(t-t0)/d;return 0. if q<=0 else 1-math.exp(-3.2*q)*math.cos(2.4*q)
# (tempo na cena, zoom a mais, x, y do foco 0..1, aproximação seca?)
K=dict(berco=[(1.32,.07,.48,.62)],chega=[(1.25,.06,.5,.42)],brasa=[(1.75,.07,.5,.42)],pergunta=[(.42,.05,.5,.36),(1.55,.07,.5,.34)],responde=[(.45,.09,.5,.46)],maos=[(.50,.08,.5,.44),(2.35,.05,.5,.44)],casa=[(.55,.06,.5,.5)],dinheiro=[(.25,.05,.5,.45)],acha=[(1.25,.10,.5,.36)],foto=[(2.30,.05,.40,.45),(4.05,.06,.52,.45)],luz_cai=[(2.25,.10,.5,.5)],espelho=[(1.58,.10,.60,.32)],atras=[(.35,.05,.6,.3),(2.0,.07,.62,.27)],implora=[(1.45,.06,.62,.45),(4.05,.07,.5,.45)],cumpriu=[(.55,.08,.5,.45)],jantar=[(2.55,.07,.45,.42)],janela=[(.40,.05,.5,.45)])
# mão (tremor em px), inclinação lenta (graus), arrasto lento (px)
M=dict(fechadura=(3,1.0,8),berco=(3,-1.0,12),topo=(3,0.,8),velas=(4,1.2,10),chega=(10,1.4,14),brasa=(3,1.0,10),pergunta=(4,-1.8,14),responde=(8,1.6,12),maos=(6,1.4,10),casa=(6,-1.4,14),carro=(7,1.6,16),dinheiro=(8,-2.0,16),tudo=(4,1.2,8),acha=(5,-1.2,12),foto=(3,1.0,10),luz_cai=(7,-1.6,12),espelho=(7,1.4,10),atras=(6,1.6,12),implora=(9,-2.0,12),cumpriu=(4,1.2,8),jantar=(3,1.0,10),janela=(2,0.8,6))
TR=[(5.72,10),(14.15,16),(22.22,24),(22.75,9),(30.62,14),(39.15,12),(39.65,14),(40.15,16),(40.65,20),(43.15,34),(53.45,14),(55.15,14)]   # trancos no compasso dos impactos do som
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
    with ThreadPoolExecutor(4) as ex:
        for k in range(a,b,24):
            for o in ex.map(quadro,range(k,min(b,k+24))): ff.stdin.write(o.tobytes())
    ff.stdin.close();sys.exit(ff.wait())
