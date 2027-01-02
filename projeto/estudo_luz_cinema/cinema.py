"""cinema.py — acabamento de imagem calibrado pelas medidas do vídeo de referência (1.845 quadros).
Entrada: O = imagem linear HDR (H,W,3) RGB, Z = profundidade em mm. Saída: RGB 0..1.
Ordem: nevoa -> raios -> foco -> borrao -> halo -> tom -> piscada"""
import cv2,numpy as np
f32=np.float32
ALVO=dict(p5=.12,p50=.46,p95=.78,p99=.85,sat=.55,mov_px=12.9,faixa=.58)   # medianas da referência (luz 0..1)
SOL=f32([1.,.88,.62]);AR=f32([.50,.62,.68]);PRETO=f32([.030,.014,.008])   # luz quente, ar frio, preto marrom
def _g(x,s): return cv2.GaussianBlur(x,(0,0),s)
def nevoa(O,Z,forca=.8,meia=9000.,sol=None,luz=.5,topo=.0):
    """o longe perde contraste e vira azul-cinza; perto do sol vira creme. meia = mm em que metade já é névoa"""
    H,W=Z.shape;d=np.minimum(Z,60000)/meia;k=(1-np.exp(-.69*d**1.25))*forca;c=np.broadcast_to(AR*luz,O.shape)
    if sol is not None:
        y,x=np.mgrid[0:H,0:W].astype(f32);q=np.exp(-np.hypot(x-sol[0],y-sol[1])/(W*.42))[...,None];c=c*(1-q)+SOL*luz*2.0*q
    k=_g(k.astype(f32),1.2)[...,None];return O*(1-k)+c.astype(f32)*k
def raios(O,sol,forca=.5,n=24,corte=.9):
    """feixes: borra o que é muito claro na direção oposta ao sol"""
    H,W=O.shape[:2];w,h=W//4,H//4;l=cv2.resize(np.minimum(O,6),(w,h),interpolation=cv2.INTER_AREA);y,x=np.mgrid[0:h,0:w].astype(f32);sx,sy=f32(sol[0]/4),f32(sol[1]/4);l=np.maximum(l-corte,0).astype(f32)*np.exp(-((x-sx)**2+(y-sy)**2)/(w*.13)**2)[...,None];r=np.zeros_like(l)
    for i in range(n): e=f32(1-.75*i/n);r+=cv2.remap(l,sx+(x-sx)*e,sy+(y-sy)*e,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*(1-i/n)
    return O+cv2.resize(_g(r/n*2,2.),(W,H))*SOL*forca
def foco(O,Z,f0,abre=1.,perto=1.6):
    """foco raso: nítido só no assunto; o que está colado na lente borra mais (mãos, folhas)"""
    H,W=Z.shape;c=(1/np.maximum(Z,60)-1/f0)*f0;c=np.where(c>0,c*perto,-c)*abre;c=np.clip(c-.10,0,1).astype(f32);c=_g(cv2.resize(c,(W//4,H//4),interpolation=cv2.INTER_AREA),2.5);c=cv2.resize(c,(W,H));R=O.copy();m=np.minimum(O,8).astype(f32)
    for a,b,e,r in((0,.33,2,5),(.33,.66,3,5),(.66,1.,4,5)):   # três tamanhos de disco (desfoque redondo, não gaussiano)
        p=cv2.resize(m,(W//e,H//e),interpolation=cv2.INTER_AREA);k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2).astype(f32);p=cv2.resize(cv2.filter2D(p,-1,k/k.sum()),(W,H));t=np.clip((c-a)/(b-a),0,1)[...,None];R=R*(1-t)+p*t
    return R
def borrao(O,dx,dy,obt=.5,n=11):
    """borrão de movimento por pixel. dx,dy = quanto cada ponto andou até o quadro seguinte (px); obt .5 = obturador de 180 graus, como câmera de cinema"""
    if np.hypot(dx,dy).max()*obt<1: return O
    H,W=O.shape[:2];y,x=np.mgrid[0:H,0:W].astype(f32);R=np.zeros_like(O)
    for j in range(n): u=f32((j/(n-1)-.5)*obt);R+=cv2.remap(O.astype(f32),x+dx.astype(f32)*u,y+dy.astype(f32)*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return R/n
def halo(O,forca=1.):
    H,W=O.shape[:2];l=np.maximum(np.minimum(cv2.resize(O,(W//4,H//4),interpolation=cv2.INTER_AREA),12)-.8,0).astype(f32);return O+cv2.resize(.10*_g(l,3)+.10*_g(l,14)+.08*_g(l,45),(W,H))*forca
def tom(O,expo=None,sat=1.04,alvo=None,forca=.7):
    """curva de filme: ombro longo (claro não estoura), preto levantado e marrom, sombra e luz quentes. expo automático leva o meio-tom ao alvo"""
    Y=O@f32([.2126,.7152,.0722])
    if expo is None:
        a=alvo or ALVO['p50'];m=np.percentile(Y[::8,::8],50)+1e-4;expo=((a**2.2)/(m*(1-a**2.2)))**forca
    x=O*expo;h=lambda q:q*(2.51*q+.03)/(q*(2.43*q+.59)+.14);L=(x@f32([.2126,.7152,.0722]))[...,None];x=.45*x*h(L*.62)/(L+1e-6)+.55*h(x*.62)   # metade pela luz, metade por canal: a cor forte não vira neon
    x=np.power(np.clip(x,0,1),1/2.2);m=(x@f32([.30,.59,.11]))[...,None];x=m+(x-m)*sat
    x=PRETO+x*(f32([.945,.925,.89])-PRETO);return np.clip(x,0,1),expo
def piscada(x,u):
    """corte em forma de pálpebra. u 0..1 (fecha até .5, abre depois); na referência dura 5 a 6 quadros a 30 fps"""
    H,W=x.shape[:2];ab=abs(1-2*u);yy,xx=np.mgrid[0:H,0:W].astype(f32);X=(xx/W-.5)*2;meia=(.02+1.15*ab**1.3)*np.maximum(0,1-(X/(1.05+.9*ab))**2);d=(meia-np.abs((yy/H-.53)*2))/(.05+.10*ab);m=np.clip(d+.5,0,1)[...,None];return x*m+f32([.045,.012,.006])*(1-m)
