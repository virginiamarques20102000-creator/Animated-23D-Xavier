"""motor.py — câmera e luz de cinema para desenhos: avanço real no cenário, camadas com profundidade, raios, névoa, chuva, borda de luz."""
import cv2,numpy as np,math
cv2.setNumThreads(1);W,H,FPS=1080,1920,24
GY,GX=np.mgrid[:H,:W].astype(np.float32)
def S(a,b,t): x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def bump(c,w,t): return math.exp(-((t-c)/w)**2)
def tremor(t,k=1,s=0): return k*np.array([math.sin(t*1.3+s)+.6*math.sin(t*2.9+2*s),math.sin(t*1.1+1.7+s)+.5*math.sin(t*3.3+s)])
def le(n): return cv2.imread(f'rei/{n}.png').astype(np.float32)
def lum(a): return a.mean(2,keepdims=True)
def tinge(a,cor,k=1.,sat=1.):
    """luz colorida (multiplica), mantendo o preto do traço"""
    l=lum(a);a=l+(a-l)*sat;return a*(1-k+k*np.array(cor,np.float32))
def avanca(img,d,vp=(.5,.5),fundo=(.14,.14,.2),rot=0.,desl=(0,0),foco=0.,zoom=1.):
    """dolly de verdade num corredor: vp = ponto de fuga; fundo = (meia largura, acima, abaixo) da parede do fundo. Paredes, teto e chão passam mais rápido que o fundo."""
    h,w=img.shape[:2];cx,cy=vp[0]*w,vp[1]*h;b=min(w/W,h/H)/zoom;c,s=math.cos(rot),math.sin(rot);x0=GX-W/2;y0=GY-H/2;X=(x0*c+y0*s)*b+w/2-cx-desl[0];Y=(-x0*s+y0*c)*b+h/2-cy-desl[1]
    r=np.maximum(np.abs(X)/(fundo[0]*w),np.maximum(-Y/(fundo[1]*h),Y/(fundo[2]*h)));z=1+d
    # inverso exato: na tela r'; na imagem r = r'/(1+d) no fundo e r'/(1+d*r'...) nas paredes
    g=np.where(r<=z,1/z,1/(1+d*r/z)*1.0);g=np.where(r<=z,g,1/(1+d*(r/z)));o=cv2.remap(img,(cx+X*g).astype(np.float32),(cy+Y*g).astype(np.float32),cv2.INTER_CUBIC if foco<.5 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return borra(o,foco)
def borra(a,f):
    if f<.6: return a
    if f<4: return cv2.GaussianBlur(a,(0,0),f)
    q=cv2.GaussianBlur(cv2.resize(a,(a.shape[1]//4,a.shape[0]//4),interpolation=cv2.INTER_AREA),(0,0),f/4);return cv2.resize(q,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR).reshape(a.shape)
class Boneco:
    """desenho recortado do fundo liso"""
    def __init__(s,n,tol=20,abre=5,come=5,sem=None,caixa=None,sementes=None,mais=()):
        a=le(n)
        if caixa: x0,y0,x1,y1=caixa;a=a[y0:y1,x0:x1]
        h,w=a.shape[:2];ff=np.zeros((h+2,w+2),np.uint8);u=a.astype(np.uint8).copy();u=cv2.medianBlur(u,5)
        for x,y in(sementes or [(6,6),(w-7,6),(6,h//3),(w-7,h//3)])+[p for p in mais if u[p[1],p[0]].mean()>95]: cv2.floodFill(u,ff,(int(x),int(y)),0,(tol,)*3,(tol,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(255<<8))
        m=(ff[1:-1,1:-1]==0).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((abre,abre),np.uint8));k,l,st,_=cv2.connectedComponentsWithStats(m)
        if k>1: m=np.isin(l,[i for i in range(1,k) if st[i,4]>.02*st[1:,4].max()]).astype(np.uint8)
        m=cv2.erode(m,np.ones((come,come),np.uint8));s.a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.);s.i=a;s.h,s.w=h,w
    def __iter__(s): return iter((s.i,s.a))
def coloca(o,i,a,x,y,e,rot=0.,cx=.5,cy=.5,foco=0.,luz=None,borda=None,ch=(1,1),al=1.):
    """cola a figura com o ponto (cx,cy) dela em (x,y) da tela, escala e; borda=(cor,força,lado) acende o contorno"""
    h,w=i.shape[:2];c,s=math.cos(rot)*e,math.sin(rot)*e;M=np.array([[c*ch[0],-s*ch[1],0],[s*ch[0],c*ch[1],0]],np.float32);M[:,2]=np.array([x,y])-M[:,:2]@np.array([cx*w,cy*h])
    p=cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_AREA if e<.7 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);m=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR)
    if luz is not None: p=tinge(p,*luz)
    if borda:
        cor,f,(lx,ly)=borda;q=cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(q,(0,0),4.5);T=np.float32([[1,0,-lx/4],[0,1,-ly/4]]);q=cv2.resize(cv2.warpAffine(q,T,(W//4,H//4),borderMode=cv2.BORDER_REPLICATE),(W,H));p=p+(np.clip(1.15-q*1.25,0,1)*f)[...,None]*np.array(cor,np.float32)*(.35+.65*np.clip(lum(p)/120,0,1))
    if foco>.6: m0=m;p=borra(p*m[...,None],foco);m=borra(m,foco);return o*(1-m[...,None]*al)+p*al
    m=(m*al)[...,None];return o*(1-m)+np.clip(p,0,262)*m
R=np.random.RandomState(7);_N=[cv2.resize(cv2.GaussianBlur(R.rand(60,40).astype(np.float32),(0,0),s),(W,H),interpolation=cv2.INTER_CUBIC) for s in(3.2,2.2)];_N=[(n-n.min())/(n.max()-n.min()) for n in _N]
def nevoa(o,t,cor,k,y0=.5,y1=1.,v=30):
    n=np.roll(_N[0],int(t*v),1)*.6+np.roll(_N[1],-int(t*v*1.7),1)*.4;g=np.clip((GY/H-y0)/(y1-y0),0,1);a=(n*g*k)[...,None];return o*(1-a)+np.array(cor,np.float32)*a
def raios(o,t,cor,k,org=(-.1,-.15),ang=.95,ab=.55,n=9,fim=1.5):
    """feixes de luz na diagonal, que respiram devagar"""
    X=GX/W-org[0];Y=(GY/H-org[1])*H/W;th=np.arctan2(Y,X)-ang;f=np.zeros((H,W),np.float32)
    for i in range(n): c=-ab+2*ab*(i+.5)/n+.03*math.sin(t*.35+i*1.9);w=.030+.028*((i*7)%5)/5;f+=np.exp(-((th-c)/w)**2)*(.55+.45*math.sin(t*.7+i*2.3))
    d=np.sqrt(X*X+Y*Y);f*=np.clip(1-d/(fim*H/W),0,1)*np.clip(d*3,0,1)*(.75+.5*_N[1]);f=(f*k*.8)[...,None];return o+(262-np.clip(o,0,255))*f*np.array(cor,np.float32)/255.
_P=[(R.rand(),R.rand(),R.uniform(2.5,9),R.uniform(-.02,.015),R.uniform(.006,.03),R.rand()*6) for _ in range(60)]
def poeira(o,t,cor,k=.5,n=40,vy=1.):
    for X0,Y0,q,vx,v,f in _P[:n]:
        x=((X0+vx*t+.012*math.sin(t+f))%1)*W;y=((Y0-v*t*vy)%1)*H;r=int(q*2.4);a,b=int(x)-r,int(y)-r
        if a<0 or b<0 or a+2*r>=W or b+2*r>=H: continue
        yy,xx=np.mgrid[:2*r,:2*r];o[b:b+2*r,a:a+2*r]+=(np.exp(-((xx-r-x%1)**2+(yy-r-y%1)**2)/(q*.6)**2)*k*(.65+.35*math.sin(t*2+f)))[...,None]*np.array(cor,np.float32)
    return o
_C=[(R.rand()*1.3-.1,R.rand(),R.uniform(1.6,2.6),R.uniform(.05,.13),R.uniform(.2,.6)) for _ in range(230)]
def chuva(o,t,k=.5,inc=.12,n=230):
    m=np.zeros((H,W),np.uint8)
    for x0,y0,v,c,b in _C[:n]: y=((y0+v*t)%1.3-.15);x=(x0-inc*(y+.0));cv2.line(m,(int(x*W),int(y*H)),(int((x-inc*c)*W),int((y+c)*H)),int(255*b),1 if b<.45 else 2,cv2.LINE_AA)
    return o+(cv2.GaussianBlur(m,(0,0),.8).astype(np.float32)*k)[...,None]*np.array([1.,.92,.82],np.float32)
def brilho(o,k=.35,lim=175):
    """a luz forte vaza em volta, como numa lente de cinema"""
    q=cv2.resize(np.clip(o,0,262),(W//4,H//4),interpolation=cv2.INTER_AREA);q=np.clip(q-lim,0,None)*(255/(262.-lim));q=cv2.GaussianBlur(q,(0,0),9)+.6*cv2.GaussianBlur(q,(0,0),28);return o+cv2.resize(q,(W,H))*k
_V=1-.30*np.clip(((GX-W/2)/(W*.74))**2+((GY-H/2)/(H*.74))**2,0,1.4)
def final(o,i,vin=1.,sat=1.):
    o=o*(1-(1-_V)*vin)[...,None];l=lum(o);o=l+(o-l)*sat;o=np.clip(o,0,None);o=np.where(o>225,225+37*(1-np.exp(-(o-225)/37)),o);return np.clip(o+np.random.RandomState(i).normal(0,1.,(H,W,1)),0,255).astype(np.uint8)
def chicote(o,v,ang=0.):
    """giro rápido de câmera: desloca e borra na direção do movimento (v em pixels por quadro)"""
    n=int(abs(v))
    if n<4: return o
    n=min(n,420)//4*2+1;K=np.zeros((n,n),np.float32);c=n//2;dx,dy=math.cos(ang)*c,math.sin(ang)*c;cv2.line(K,(int(c-dx),int(c-dy)),(int(c+dx),int(c+dy)),1);K/=K.sum();q=cv2.filter2D(cv2.resize(o,(W//2,H//2),interpolation=cv2.INTER_AREA),-1,K,borderType=cv2.BORDER_REFLECT);return cv2.resize(q,(W,H))
def palpebra(f,P,fr,cor,linha=5,dx=0,dy=0):
    """fecha (0 a 1) um olho dado pelo contorno P"""
    P=np.array(P);m=np.zeros(f.shape[:2],np.uint8);cv2.fillPoly(m,[P.astype(np.int32)],255);x0,y0=P.min(0)-12;x1,y1=P.max(0)+12;x0,y0,x1,y1=[int(v) for v in(x0,y0,x1,y1)];r=f[y0:y1,x0:x1].copy();ms=cv2.GaussianBlur(m,(0,0),1.3)[y0:y1,x0:x1,None]/255.;yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);cx,cy=P.mean(0)
    if abs(dx)+abs(dy)>.3: w=np.exp(-(((xx-cx)/((x1-x0)*.36))**4+((yy-cy)/((y1-y0)*.55))**4));w=w.astype(np.float32);q=cv2.remap(f,(xx-dx*w).astype(np.float32),(yy-dy*w).astype(np.float32),cv2.INTER_LINEAR);r=r*(1-ms)+q*ms
    if fr>.02:
        a,b=P[:,1].min(),P[:,1].max();c=a+(b-a)*min(fr,.86)+(b-a)*.12*(1-((xx-cx)/((x1-x0)/2))**2)*(.3+fr);t=np.clip(c-yy,0,1)[...,None]*ms;r=r*(1-t)+np.array(cor,np.float32)*t;l=np.clip(linha-abs(yy-c),0,1)[...,None]*ms;r=r*(1-l)+np.array([14,11,16],np.float32)*l
    f=f.copy();f[y0:y1,x0:x1]=r;return f
