"""camera.py saida.mp4 [a b] — câmera de cinema por cima dos quadros prontos: mão, aproximações, inclinação, tranco; junta com o som"""
import sys,os,math,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
B='/tmp/claude-0/s/651813703852/scratchpad/p6';sys.path.insert(0,B);from roteiro import CENAS as C,FIM;W,H,F=1080,1920,24
S=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a))))
def seco(t,t0,d=.16):   # aproximação seca com um pequeno passar do ponto
    q=(t-t0)/d;return 0. if q<=0 else 1-math.exp(-3.2*q)*math.cos(2.4*q)
# (tempo na cena, zoom a mais, x, y do foco 0..1, aproximação seca?)
K=dict(a_macaneta=[(.30,.04,.5,.5),(.70,.05,.5,.5),(1.10,.07,.5,.5)],a_medo=[(.02,.05,.5,.35)],a_exu=[(.02,.06,.5,.40)],a_rico=[(1.0,.06,.5,.3)],a_mao=[(.36,.08,.5,.5)],a_olho=[(.6,.08,.5,.5)],b_rosto=[(.9,.05,.5,.4)],b_olha=[(.12,.06,.5,.38)],c_filha=[(1.1,.05,.52,.3)],d_ajoelha=[(.5,.07,.5,.4)],d_velas=[(1.75,.06,.5,.6)],e_fala=[(.4,.05,.5,.38),(1.9,.05,.5,.35)],e_mao=[(.6,.05,.5,.5)],f_ri=[(1.35,.07,.5,.42)],f_aperto=[(.42,.08,.5,.5)],g_espelho=[(.8,.06,.5,.4)],h_carro=[(.3,.06,.45,.42)],h_festa=[(.9,.06,.5,.3),(1.8,.06,.5,.35)],h_dinheiro=[(.8,.06,.5,.35)],i_celular=[(1.6,.05,.5,.4)],j_para=[(1.35,.07,.5,.3)],j_exu=[(.02,.06,.5,.45)],k_corredor=[(.25,.03,.5,.5),(.95,.03,.5,.5),(1.65,.03,.5,.5),(2.35,.05,.5,.5)],k_cheiro=[(.9,.06,.5,.33)],k_encolhe=[(2.2,.04,.5,.4),(2.53,.04,.5,.4),(2.86,.06,.5,.4)],l_grito=[(.3,.06,.5,.35)],l_anda=[(.3,.06,.5,.4)],l_implora=[(.5,.06,.5,.35)],l_nome=[(.5,.07,.5,.4)],m_flash=[(1.4,.06,.5,.4),(2.9,.07,.5,.5)],m_olho=[(.35,.05,.5,.3)],n_filha=[(.6,.05,.5,.35),(2.2,.05,.5,.3)],n_rosto=[(.6,.05,.5,.35)])
# mão (tremor em px), inclinação lenta (graus), arrasto lento (px)
M=dict(a_macaneta=(5,.8,8),a_segura=(9,-2.2,14),a_medo=(6,1.8,10),a_exu=(5,-1.4,10),a_rico=(7,2.2,16),a_mao=(6,1.2,10),a_olho=(4,.8,6),b_cozinha=(4,-1.,14),b_rosto=(4,1.2,14),b_punho=(8,-1.6,10),b_olha=(7,1.6,10),c_esposa=(3,-1.,14),c_filha=(3,1.,12),d_bebe=(5,-1.8,14),d_cambaleia=(7,2.4,18),d_ajoelha=(8,-1.6,12),d_velas=(4,1.,10),e_vem=(4,-1.,8),e_fala=(4,1.4,16),e_dois=(5,-1.4,18),e_mao=(4,1.,10),f_ri=(6,-2.,14),f_aperto=(6,1.4,10),g_cama=(3,-1.,12),g_espelho=(4,1.2,10),h_carro=(6,-1.6,14),h_festa=(7,2.2,18),h_dinheiro=(6,-2.,14),i_celular=(3,1.2,12),j_para=(5,-1.6,14),j_exu=(4,1.2,8),k_corredor=(4,-1.2,10),k_cheiro=(6,1.4,14),k_encolhe=(5,-1.2,10),l_corre=(12,2.2,18),l_grito=(11,-2.4,14),l_anda=(4,1.2,8),l_implora=(9,-1.8,12),l_nome=(4,1.2,8),m_flash=(6,-1.6,12),m_olho=(4,.8,4),n_corre=(12,2.,18),n_filha=(3,-1.,12),n_rosto=(4,1.,10),o_fim=(2,.8,8))
TR=[(.30,14),(.70,16),(1.10,22),(4.2,22),(8.36,20),(17.46,10),(17.74,10),(18.02,12),(18.30,14),(18.72,12),(31.45,16),(35.75,16),(50.62,24),(74.02,24),(84.2,14),(84.53,16),(84.86,24),(85.2,18),(96.62,16),(99.52,20),(103.5,12)]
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
    cv2.setNumThreads(1);a,b=(int(float(x)*F) for x in(sys.argv[2:4] if len(sys.argv)>3 else (0,FIM)));vf='eq=gamma=1.28:contrast=1.05:saturation=1.0,unsharp=5:5:0.45:3:3:0'
    ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-ss',str(a/F),'-i',f'{B}/som.wav','-vf',vf,'-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-af','volume=2.0dB,alimiter=limit=0.82:level=0','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',sys.argv[1]],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(4) as ex:
        for k in range(a,b,24):
            for o in ex.map(quadro,range(k,min(b,k+24))): ff.stdin.write(o.tobytes())
    ff.stdin.close();sys.exit(ff.wait())
