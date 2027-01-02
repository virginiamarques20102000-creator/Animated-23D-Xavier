"""exu.py PASTA k n [cenas] | PASTA q s1 s2... — "O Exu veio cobrar", 24 qps, 1080x1920"""
import sys,os,time;B_='/tmp/claude-0/s/651813703852/scratchpad';av=sys.argv;sys.argv=av[:1];sys.path[:0]=[B_+'/p3',B_+'/p2',B_+'/k3']
from bon import *
import bon as BN
from motor import *
from filme import tela,luzes,vela,zoomb
import subprocess
from functools import lru_cache
np.seterr(over='ignore');FIM=63.0;N=int(FIM*FPS)
VOZ=dict(nar0_1=.5,nar1_0=6.0,nar2_0=12.7,exa0_1=16.0,nar3_1=19.4,exa1_0=22.2,nar4_0=26.0,nar5_0=31.2,nar6_1=38.9,exa2_1=43.3,nar9_1=48.6,nar8_0=54.1,mul_1=56.6)
CENAS=[('fechadura',0,2.25),('berco',2.25,5.7),('topo',5.7,7.5),('chega',7.5,9.9),('velas',9.9,12.4),('brasa',12.4,15.6),('pergunta',15.6,18.9),('responde',18.9,21.7),('maos',21.7,25.5),('casa',25.5,27.95),('carro',27.95,28.7),('dinheiro',28.7,29.5),('tudo',29.5,31.0),('acha',31.0,33.3),('foto',33.3,38.6),('luz_cai',38.6,41.6),('espelho',41.6,44.9),('atras',44.9,48.2),('implora',48.2,53.5),('cumpriu',53.5,55.6),('jantar',55.6,59.45),('janela',59.45,62.2)]
FRIO=(255,205,160);OURO=(130,190,255);VERM=(40,50,255)
AR=B_+'/p3/a/'
@lru_cache(None)
def art(n,w=1536):
    for q in(f'x_{n}',n):
        p=AR+q+'.png'
        if os.path.exists(p): a=cv2.imread(p);h=round(a.shape[0]*w/a.shape[1]);return (cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC) if a.shape[1]!=w else a).astype(np.float32)
    print('FALTA',n);return np.full((2688,1536,3),60,np.float32)
@lru_cache(None)
def solto(n,tol=26,w=1536):
    """desenho recortado do fundo liso"""
    a=art(n,w);u=cv2.medianBlur(a.astype(np.uint8),5);h,W_=u.shape[:2];ff=np.zeros((h+2,W_+2),np.uint8);bg=u[12,12].astype(int)
    P=[(x,y) for x in range(8,W_,W_//12) for y in range(8,h,h//14)]
    for x,y in P:
        if ff[y+1,x+1]==0 and np.abs(u[y,x].astype(int)-bg).max()<14: cv2.floodFill(u.copy(),ff,(x,y),0,(tol,)*3,(tol,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(2<<8))
    k=(ff[1:-1,1:-1]!=2).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_OPEN,np.ones((5,5)));m,l,s,_=cv2.connectedComponentsWithStats(k);k=np.isin(l,[i for i in range(1,m) if s[i,4]>.03*s[1:,4].max()]).astype(np.uint8);k=cv2.erode(k,np.ones((5,5)));return a,cv2.GaussianBlur(k.astype(np.float32),(0,0),1.3)
_v={}
def boca(n,T):
    if n not in _v:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{B_}/p3/v/{n}.mp3','-f','f32le','-ac','1','-ar','24000','-'],capture_output=True).stdout,np.float32);e=np.array([np.sqrt((x[max(0,i*1000-600):i*1000+1000]**2).mean()) for i in range(len(x)//1000)]);e/=np.percentile(e,93);_v[n]=np.convolve(np.clip(e,0,1),[.25,.5,.25],'same')
    v=_v[n];i=(T-VOZ[n])*24;return float(np.interp(i,np.arange(len(v)),v)) if 0<=i<len(v) else 0.
def halo(o,x,y,r,k,cor=(90,170,255)): d=((GX-x)**2+(GY-y)**2)/(r*r);return o+((np.exp(-d*6)*.9+.35/(1+d*9))*k)[...,None]*np.array(cor,np.float32)
def calor(o,fx,fy,r,k,cor=(.0,.38,.80)): d=(np.exp(-((GX-fx)**2+(GY-fy)**2)/r**2)*k)[...,None];return o*(1+d*np.array(cor,np.float32))+d*np.array(cor[::1],np.float32)*55
def pisca_ok(t,*q): return 1-max([bump(x,.06,t) for x in q]+[0])
def fecho(o,i,a,x,y,e,rot,cx,cy,luzc,rim,lado=1,foco=0.,som=.40,xs=0):
    """plano fechado: sombra dura de um lado, contorno aceso do outro"""
    h,w=i.shape[:2];yy,xx=grade((h,w));so=1/(1+np.exp(((xx-cx*w-xs)*lado+(yy-cy*h)*.20+60*np.sin(yy/170.)+70)/10));br=np.clip((i.min(2)-172)/50,0,1)[...,None];i=i*(1-.20*br)*np.array(luzc,np.float32)*(1-som*so)[...,None];return coloca(o,i,a,x,y,e,rot,cx,cy,foco=foco,borda=(tuple(255*v for v in rim),.85,(lado*-22,-6)))
_B=np.random.RandomState(11).rand(420,7).astype(np.float32)
def brasas(o,t,k=1.,n=160,v=.13,dx=.04,cor=(70,150,255)):
    m=np.zeros((H,W),np.uint8);f=np.zeros((H//4,W//4),np.uint8)
    for x0,y0,z,a,b,p,q in _B[:n]:
        e=.35+z*z*1.5;x=((x0+dx*t*e*2.2+.02*math.sin(t*1.7*e+a*6))%1.2-.1)*W;y=((y0-v*t*e+.012*math.sin(t*2.3+b*6))%1.15-.07)*H;vx,vy=dx*e*2.2*W/24*.9+math.cos(t*1.7*e+a*6)*1.2,-v*e*H/24*.9;l=.55+.45*math.sin(t*7*(.5+b)+p*6);r=max(1,int(e*2.1))
        if z>.93: cv2.circle(f,(int(x/4),int(y/4)),int(4+7*q),int(150*l),-1,cv2.LINE_AA)
        else: cv2.line(m,(int(x-vx*.6),int(y-vy*.6)),(int(x+vx*.6),int(y+vy*.6)),int(255*l),r,cv2.LINE_AA)
    m=m.astype(np.float32)/255;g=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3.2),(W,H))*2.2;F=cv2.resize(cv2.GaussianBlur(f,(0,0),2.2),(W,H)).astype(np.float32)/255;return o+((m*1.1+g+F*.30)*k)[...,None]*np.array(cor,np.float32)
HL=[1.]   # força do clarão das velas
def fumaca(o,t,x,y,k=.6,cor=(190,180,190),dx=.10,al=1.,n=64,r0=1.):
    """fumaça do charuto: sobe, enrola e abre"""
    m=np.zeros((H//4,W//4),np.float32)
    for j in range(n):
        u=((t*.22+j/n)%1);s=j*2.4;X=(x+W*(dx*u*al+.055*u**.7*math.sin(t*.9+u*7+s*.15)+.02*math.sin(s)*u))/4;Y=(y-H*.55*al*u**.9)/4;r=r0*(3+34*u);a=math.sin(math.pi*min(1,u*1.02))**.8*(1-u)*.26*(.6+.4*math.sin(s*3)**2);b=np.zeros_like(m);x0,x1,y0,y1=int(X-3*r),int(X+3*r)+1,int(Y-3*r),int(Y+3*r)+1;x0,y0=max(0,x0),max(0,y0);x1,y1=min(W//4,x1),min(H//4,y1)
        if x1<=x0 or y1<=y0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1];d=np.hypot(xx-X,(yy-Y)*(.45+.75*u))/r;q=min(1,max(0,(u-.35)*2.5));m[y0:y1,x0:x1]+=(np.exp(-(d/.62)**2)*(1-q)+np.exp(-((d-.55)/.42)**2)*q)*a
    m=cv2.resize(m,(W,H),interpolation=cv2.INTER_CUBIC)*(.45+1.1*rol(t*60));m=(np.clip(m*k,0,.92))[...,None];return o*(1-m)+np.array(cor,np.float32)*m
import motor as _MT;BN_N=_MT._N;BP=np.vstack([BN_N[1],BN_N[1][::-1]])
def rol(v): v=int(v)%(2*H);return np.roll(BP,-v,0)[:H]
def charuto(o,x,y,e,ang,br,t):
    """charuto na boca: cilindro a nanquim com ponta em brasa"""
    c,s=math.cos(ang),math.sin(ang);L,g=150*e,17*e;u=np.clip(o,0,255).astype(np.uint8).copy();q=lambda a,b:(int((x+a*c-b*s)*16),int((y+a*s+b*c)*16));P=lambda a0,a1,g0,g1:np.array([q(a0,-g0),q(a1,-g1),q(a1,g1),q(a0,g0)],np.int32)
    cv2.fillPoly(u,[P(-4*e,L,g*.8+5*e,g+5*e)],(14,12,20),cv2.LINE_AA,4);cv2.fillPoly(u,[P(0,L-24*e,g*.8,g)],(38,62,104),cv2.LINE_AA,4);cv2.fillPoly(u,[P(34*e,56*e,g*.9,g*.92)],(40,150,220),cv2.LINE_AA,4);cv2.fillPoly(u,[P(L-24*e,L-3*e,g,g*.9)],tuple(int(v) for v in(50+60*br,70+140*br,170+85*br)),cv2.LINE_AA,4);cv2.fillPoly(u,[P(0,L-24*e,g*.8,-g*.2)],(28,46,80),cv2.LINE_AA,4)
    X,Y=x+(L-10*e)*c,y+(L-10*e)*s;return halo(u.astype(np.float32),X,Y,150*e*(1+.5*br),(.30+.75*br)*vela(t,.10),(30,95,255)),X,Y
def velinha(o,x,y,h,cor,t,s=0,ap=1.,foco=0.):
    """vela desenhada: corpo com cera escorrida, pavio e chama viva; ap = acesa"""
    w=h*.24;x0,x1=int(max(0,x-w*3)),int(min(W,x+w*3));y0,y1=int(max(0,y-h*2.1)),int(min(H,y+h*.25))
    if x1-x0<4 or y1-y0<4: return o
    o=np.clip(o,0,255);o0=o.copy();u=o.astype(np.uint8).copy();q=lambda X,Y:(int(X*16),int(Y*16));T_=y-h;R=[(x-w/2,y),(x-w/2,T_+h*.03)]+[(x-w/2+w*k/8,T_+h*.03*math.sin(k*1.9+s)) for k in range(9)]+[(x+w/2,y)];lw=max(2,int(h*.022))
    cv2.fillPoly(u,[np.array([q(*p) for p in R],np.int32)],cor,cv2.LINE_AA,4);esc=tuple(int(v*.5) for v in cor);cv2.fillPoly(u,[np.array([q(*p) for p in((x-w/2,y),(x-w/2,T_),(x-w*.18,T_),(x-w*.12,y))],np.int32)],esc,cv2.LINE_AA,4)
    for k,(dx,l) in enumerate(((-.38,.34),(.05,.20),(.36,.46))): cv2.line(u,q(x+dx*w,T_+3),q(x+dx*w,T_+h*l),tuple(min(255,int(v*1.35+18)) for v in cor),max(3,int(w*.17)),cv2.LINE_AA,4)
    cv2.polylines(u,[np.array([q(*p) for p in R],np.int32)],True,(20,15,20),lw,cv2.LINE_AA,4);cv2.line(u,q(x,T_),q(x+w*.05,T_-h*.10),(20,15,20),lw+1,cv2.LINE_AA,4);o=u.astype(np.float32)
    if ap>.03:
        b=(math.sin(t*8.3+s)*.5+math.sin(t*13.1+s*2)*.3+math.sin(t*3.7+s)*.5)*w*.16;hf=h*.42*ap*(1+.10*math.sin(t*11+s*3))
        for sc,co in((1.,(30,110,255)),(.72,(70,190,255)),(.42,(190,245,255))):
            P=[]
            for a in np.linspace(0,2*np.pi,28): r=(1-math.cos(a))/2;P.append(q(x+w*.05+math.sin(a)*w*.27*sc*math.sin(math.pi*min(1,r*.95+.05))**.6*(1-r*.35)+b*r**1.5,T_-h*.06-hf*sc*r))
            m=np.zeros((H,W),np.uint8) if 0 else None;cv2.fillPoly(u,[np.array(P,np.int32)],co,cv2.LINE_AA,4)
        o=u.astype(np.float32)
    elif foco<=1: o=fumaca(o,t+s,x,T_-h*.1,.55,al=.45,n=12,r0=.35)
    if foco>1: d=int(foco*3);Y0,Y1,X0,X1=max(0,y0-d),min(H,y1+d),max(0,x0-d),min(W,x1+d);o=o0.copy() if 0 else o;D_=(o-o0)[Y0:Y1,X0:X1];o=o0;o[Y0:Y1,X0:X1]+=borra(D_,foco)
    if ap>.03: o=halo(o,x,T_-h*.2,h*1.5,.42*HL[0]*ap*vela(t,.12,s),(40,120,255))
    return o
def noite_(o,k=1.): return luzes(o,(1.05,.72,.62),(.92,.66,.60),.9)*k
def escuro_(o,k): return o*(1-k)+np.array([20,12,12],np.float32)*k
# ---------------------------------------------------------------- cenas
def mobile(o,t,x,y,e,foco=0.,k=.55):
    """móbile do berço girando sozinho"""
    u=np.zeros((H,W,3),np.uint8);m=np.zeros((H,W),np.uint8);q=lambda p:(int(p[0]*16),int(p[1]*16));th=t*.95;IT=[]
    for j in range(5): a=th+j*2*math.pi/5;IT.append((math.cos(a),math.sin(a),j))
    def risco(p0,p1,l): cv2.line(u,q(p0),q(p1),(26,22,30),l,cv2.LINE_AA,4);cv2.line(m,q(p0),q(p1),255,l,cv2.LINE_AA,4)
    risco((x,y-900*e),(x,y),max(2,int(6*e)))
    for c,s,j in sorted(IT,key=lambda v:v[1]):
        X,Y=x+c*230*e,y+s*46*e;f=1+.22*s;L=(150+36*(j%3))*e;sw=math.sin(t*1.7+j)*9*e;risco((x,y-26*e),(X,Y),max(3,int(9*e)));risco((X,Y),(X+sw,Y+L),max(2,int(4*e)));r=46*e*f;X+=sw;Y+=L+r;g=math.cos(th*1.4+j*1.3);cor=((96,170,214),(180,150,120),(120,110,200))[j%3];P=[]
        if j%2==0: P=[(X+math.sin(a_)*r*(1 if i%2==0 else .45)*(abs(g)*.75+.25),Y-math.cos(a_)*r*(1 if i%2==0 else .45)) for i,a_ in enumerate(np.linspace(0,2*math.pi,10,endpoint=False))]
        else: P=[(X+(math.sin(a_)*r)*(abs(g)*.75+.25),Y-math.cos(a_)*r) for a_ in np.linspace(.35,2.8,16)]+[(X+(math.sin(a_)*r*.62-.0*r)*(abs(g)*.75+.25)-0,Y-math.cos(a_)*r*.80) for a_ in np.linspace(2.75,.4,16)]
        P=np.array([q(p) for p in P],np.int32);cv2.fillPoly(u,[P],tuple(int(v*(.55+.45*(s>-.2))) for v in cor),cv2.LINE_AA,4);cv2.fillPoly(m,[P],255,cv2.LINE_AA,4);cv2.polylines(u,[P],True,(24,18,26),max(3,int(7*e)),cv2.LINE_AA,4);cv2.polylines(m,[P],True,255,max(3,int(7*e)),cv2.LINE_AA,4)
    a=(m.astype(np.float32)/255);p=u.astype(np.float32)*np.array([1.05,.86,.80],np.float32)*k*1.5*a[...,None]
    if foco: p,a=borra(p,foco),borra(a,foco)
    return o*(1-a[...,None])+p
def quarto_(d,**k): return avanca(art('quarto_1'),d,vp=(.49,.55),fundo=(.21,.24,.36),**k)
def fechadura(t,T,D):
    e=S(0,D,t);h=tremor(t,4);o=quarto_(.03+.30*e,zoom=1.0,desl=(h[0]+40*(1-e),h[1]));o=mobile(o,T,W*.50,H*.40,.55*(1+.5*e),0);o=raios(o,t,FRIO,.35,(.6,-.1),1.9);s=205+48*t+2300*S(.95,D+.05,t)**2.2;cx,cy=W/2+h[0]*2+30*(1-e),H*.36+h[1]*2
    d=np.minimum(np.hypot(GX-cx,GY-cy)-s,np.maximum(np.abs(GX-cx)-(s*.42+np.clip(GY-cy,0,None)*.20),np.maximum(cy-GY,GY-cy-s*3.0)));a=1/(1+np.exp(np.clip(d/2.5,-30,30)))[...,None]
    ma=np.sin(GX/9+3*np.sin(GY/160.+GX/230.))*.5+np.sin(GX/31+2*np.sin(GY/310.))*.5;p=(np.array([20,24,36],np.float32)*(.75+.22*ma[...,None]))*(1-.55*(np.abs((GX+90)%360-180)>176)[...,None]);p=p+(np.exp(-np.clip(d,0,None)/60)*.9)[...,None]*np.array([70,52,40],np.float32);p=np.where((np.abs(d)<9)[...,None],p*.25,p);an=np.exp(-((d-34)/16)**2)[...,None]*(1-S(1.0,1.8,t));p=p*(1-an*.8)+np.array([60,96,126],np.float32)*an*.8*(.7+.3*((GX-cx-(GY-cy))<0))[...,None]
    return poeira(o*a+p*(1-a),t,(200,190,170),.35)
def berco(t,T,D):
    e=S(-.3,D+.3,t);o=tela(art('quarto_1'),.47+.03*e,.60+.035*e,1.0+.30*e,-.04+.07*e);l=1-.55*(bump(1.55,.05,t)+bump(1.75,.04,t)+S(2.0,2.05,t)*(1-S(2.18,2.22,t)));o=o*l;so=mobile(np.full((H,W,3),255,np.float32),T,W*.5,H*.34,1.55,14)[...,:1]/255.;o=o*(1-.30*(1-so));o=mobile(o,T,W*(.56-.12*e),H*(.20+.03*e),1.20+.12*e,2.2*(1-S(.5,1.4,t)),.62*l);o=raios(o,t,FRIO,.42,(.55,-.1),1.75);return poeira(o,t,(230,215,190),.6)
def topo(t,T,D):
    """grua: desce da lua até o cruzamento"""
    e=S(-.15,D*.92,t);o=tela(art('topo_1'),.5-.012*e,.37+.33*e,.80+.30*e**1.5,-.05+.10*e);o=o*(1+.10*(vela(T,.6)-1));o=nevoa(o,t,(70,62,80),.16,-.4,.6,60);return brasas(o,T,.5,90)
def cruz_(d,foco=0.,zoom=1.05,desl=(0,0),rot=0.): return avanca(art('cruz_2'),d,vp=(.5,.52),fundo=(.16,.20,.05),foco=foco,zoom=zoom,desl=desl,rot=rot)
VEL=[(.10,1.02,430,(40,34,176),0),(.90,1.04,470,(34,30,38),1.7),(.27,.955,250,(34,30,38),2.6),(.74,.95,235,(40,34,176),3.9),(.42,.90,130,(40,34,176),5.1),(.60,.895,120,(34,30,38),.8),(.51,.885,95,(40,34,176),2.2)]
VE2=[(.06,1.04,640,(40,34,176),0),(.95,1.05,700,(34,30,38),1.7),(.24,1.03,430,(34,30,38),2.6),(.78,1.03,470,(40,34,176),3.9),(.40,1.02,300,(40,34,176),5.1),(.63,1.02,280,(34,30,38),.8),(.515,1.02,215,(40,34,176),2.2)]
def velas_(o,t,dx=0.,e=1.,ap=None,foco=0.,q=range(6,-1,-1),dy=0.,V=None):
    for j in q:
        x,y,h,c,s=(V or VEL)[j];p=(h/470)**.7;o=velinha(o,W*(.5+(x-.5)*(1+(e-1)*p))+dx*p,H*(y+dy*p),h*(1+(e-1)*p),c,t,s,1. if ap is None else ap[j],foco*p)
    return o
def chega(t,T,D):
    """o homem chega andando na encruzilhada"""
    e=S(-.2,D+.2,t);h=tremor(t,5);o=cruz_(.10+.25*e,2.5,1.1,(70-120*e+h[0],h[1]));p=t*7.2;y=abs(math.sin(p))*15;i,a=homem(t,.75*pisca_ok(t,.9),.5*math.sin(t*2.1),.1,0,.5,yaw=.45*math.sin(t*1.9),ang=.022*math.sin(p),vida=1.);o=fecho(o,i,a,W*(.53+.012*math.sin(p))+h[0],H*(.52-.05*e)-y,.76+.16*e,.014*math.sin(p),.52,.37,(.80,.66,.66),(.30,.45,1.),1);o=calor(o,W*.5,H*1.02,950,.75*vela(T,.10));o=velas_(o,T,-60+130*e,1.12,None,7,(1,0));o=nevoa(o,t,(104,76,56),.55,.5,1.05,50);return brasas(o,T,.6,110)
@lru_cache(None)
def corpo_():
    i,a=solto('exu_corpo',18);a=a.copy();y=int(a.shape[0]*.925);a[y:]*=(cv2.GaussianBlur(cv2.morphologyEx((i[y:].max(2)<92).astype(np.uint8),cv2.MORPH_OPEN,np.ones((15,15))).astype(np.float32),(0,0),2)>.35);return i,a
def velas(t,T,D):
    e=S(-.2,D+.2,t);u=S(.5,D+.1,t);o=tela(art('cruz_2'),.5+.02*math.sin(t),.80-.42*u,1.42-.42*u,.05-.05*e)
    ze=1.42-.42*u;rt=.05-.05*e;dx,dy=(.515-.5-.02*math.sin(t))*1536*ze,(.665-(.80-.42*u))*2688*ze;fx,fy=W/2+dx*math.cos(rt)-dy*math.sin(rt),H/2+dx*math.sin(rt)+dy*math.cos(rt);im,a=corpo_();v_=S(.7,1.3,t);o=coloca(o,np.zeros_like(im)+np.array([20,13,15],np.float32),a,fx,fy,.115*ze,rt,.53,.965,foco=1.2,borda=((70,90,255),1.2,(0,5)),al=v_);o=halo(o,fx+12*ze,fy-300*.835*ze*.97,34*ze,1.1*v_*(.7+.3*math.sin(T*3)),(40,110,255))
    k=max(0,1-u*1.5)
    if k>0:
        for x,s,cor in((.32,1.,0),(.66,2.,0),(.50,3.,0)): o=halo(o,W*(.5+(x-.5)*1.3),H*.42+u*H*.6,260,.20*k*vela(T,.14,s),(30,90,255))
    o=velinha(o,W*(.04-.10*e),H*(1.02+.5*u),760,(34,30,38),T,1.7,1.,7);o=velinha(o,W*(.93+.12*e),H*(1.06+.5*u),900,(40,34,176),T,.4,1.,9);o=nevoa(o,t,(110,80,58),.45,.45,1.05,40);return brasas(o,T,.7,140)
CX=(797/1536,575/2688)
def exu_(o,t,T,x,y,e,rot,luz,br=1.,lado=1,foco=0.,rim=(.25,.28,1.),**k):
    i,a=exu(t,br,**k);o=fecho(o,i,a,x,y,e,rot,*CX,(luz,luz*.96,luz),rim,lado,foco,.45,30)
    c,s=math.cos(rot)*e,math.sin(rot)*e;yw=k.get('yaw',0)*24
    for X,Y in OLE: X=X-797+yw;Y=Y-575;o=halo(o,x+X*c-Y*s,y+X*s+Y*c,150*e,.42*br*vela(T,.08),(24,60,255))
    return o
def boca_exu(x,y,e,rot,yaw=0.):
    X,Y=62+yaw*24,190;return x+(X*math.cos(rot)-Y*math.sin(rot))*e,y+(X*math.sin(rot)+Y*math.cos(rot))*e
def brasa(t,T,D):
    """só a brasa no escuro; ele puxa o charuto e a luz mostra quem é"""
    p=S(1.25,1.75,t)*(1-.62*S(2.0,2.7,t))+.42*S(2.5,3.1,t);e=S(-.2,D+.2,t);x,y,z=W*.50,H*(.50-.02*e),1.02+.26*e;o=escuro_(cruz_(.2,9,1.2),.80-.28*p);f=1-S(.45,1.0,t);l=.05+.80*p;o=exu_(o,t,T,x,y,z,.02-.03*e,l,S(1.35,1.8,t),1,4*f,(.18+.3*p,.22+.3*p,.55+.45*p),pit=.35*(1-S(1.2,1.9,t)));bx,by=boca_exu(x,y,z,0);br=.35+.65*p;o=calor(o,bx+130*z,by+60*z,420*z,.42*p,(.05,.25,.85));o,X,Y=charuto(o,bx,by,z*.95,.42,br*(.6+.4*S(0,.3,t)),T);o=fumaca(o,T,X,Y,.35+.9*S(1.9,2.6,t),(150,140,160),.05)
    if f>0: o=velinha(o,W*.20,H*(.99+.10*(1-f)),560,(40,34,176),T,1.,1.,2+14*(1-f))
    return brasas(o,T,.45,80)
def pergunta(t,T,D):
    e=S(-.2,D+.2,t);v=boca('exa0_1',T);h=tremor(t,3);x,y,z=W*(.48+.03*e)+h[0],H*(.36+.03*e)+h[1],1.10+.34*S(0,D,t);r=-.05+.06*e;o=cruz_(.35+.2*e,5,1.25,(60-100*e,160),r*.6);o=exu_(o,t,T,x,y,z,r,.96,.75+.25*v,1,0,fala=v,yaw=.35-.45*S(.6,1.6,t),pit=-.25+.35*S(1.9,2.4,t),riso=.7*S(2.75,3.1,t),pisca=bump(2.7,.06,t));o=calor(o,W*.5,H*1.05,1100,.55*vela(T,.10));o=velas_(o,T,30-60*e,1.25,None,9,(1,0),.07);o=fumaca(o,T,W*.86,H*.96,.7,(150,130,150),-.08);return brasas(o,T,.8,150)
def responde(t,T,D):
    e=S(-.2,D+.2,t);v=boca('nar3_1',T);k=S(.1,.45,t);h=tremor(t,4+3*k);o=cruz_(.45+.08*e,7,1.3,(-70+60*e,60));i,a=homem(t,pisca_ok(t,.30,2.35)*(.75+.25*k),.12*math.sin(t*3),-.35,v,.8,yaw=-.28+.18*e,pit=-.30-.08*k,ang=-.02+.03*e);o=fecho(o,i,a,W*(.51-.02*e)+h[0],H*.47+h[1],.86+.20*e,.03-.04*e,.52,.37,(.98,.90,.94),(.30,.34,1.),-1);o=calor(o,W*.5,H*1.05,900,.6*vela(T,.12));o=fumaca(o,T,W*.02,H*.9,.6,(140,125,150),.16);return brasas(o,T,.6,120)
@lru_cache(None)
def maos_():
    i,a=solto('maos',26,1400);u=cv2.bilateralFilter(i.astype(np.uint8),9,40,9).astype(np.float32);sk=(u[...,2]-u[...,0]>38)&(u.max(2)>95);m=(sk&(u[...,2]<LIM[0])).astype(np.uint8);m=cv2.morphologyEx(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9))),cv2.MORPH_CLOSE,np.ones((9,9)));k_,l_,s_,c_=cv2.connectedComponentsWithStats(m);m=np.isin(l_,[q for q in range(1,k_) if s_[q,4]>300 and not(c_[q][0]>880 and c_[q][1]<700 and s_[q,4]<20000)]).astype(np.uint8);m=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None];return i*(1-m)+i*np.array([.52,.52,.60],np.float32)*m,a
LIM=[212]
def maos(t,T,D):
    """o aperto de mão fecha o pacto e as velas morrem uma a uma"""
    u=t-.55;b=math.exp(-max(0,u)*2.2)*math.sin(max(0,u)*15)*26;ent=S(0,.5,t);im,a=maos_();e=.98+.16*S(.5,D,t)+.05*bump(.6,.10,t);o=cruz_(.5,10,1.35);ap=[1-S(1.55+.24*j,1.62+.24*j,t) for j in(6,0,4,3,5,2,1)];luz=.42+.58*np.mean(ap);o=o*luz
    o=coloca(o,im,a,W*.5,H*.43+b,e*.86,.02*math.sin(t*2)+b*.0006,.5,.5,luz=((.95*luz,.86*luz,.92*luz),1.,1.04),borda=((60,120,255),.8,(0,14)))
    o=calor(o,W*.5,H*.95,800,.38*luz*vela(T,.12));HL[0]=.36;o=velas_(o,T,0,1.05,ap,0,V=VE2);HL[0]=1.;ex=1-S(2.72,3.0,t);o=o*(.05+.95*ex) if t>2.72 else o
    if u>0: o=halo(o,W*.5,H*.47,300,.55*math.exp(-u*3),(40,70,255))
    o=nevoa(o,t,(80,60,60),.4,.5,1.05,50)
    if t>2.6:   # no escuro ficam só os olhos dele
        k=S(3.0,3.22,t)*(1-S(3.66,3.78,t))
        for X in(W*.5-118,W*.5+118): o=halo(o,X,H*.40,210,.80*k,(24,60,255));o=halo(o,X,H*.40,46,1.6*k,(70,140,255))
    return brasas(o,T,.6*(.3+.7*ex),120)
def notas(o,t,n=26,k=1.):
    """dinheiro caindo"""
    G=np.random.RandomState(5);u=np.clip(o,0,255).astype(np.uint8).copy()
    for j in range(n):
        x0,y0,v,s,z,w=G.rand(6);z=.5+z*1.3;y=((y0+t*(.35+.35*v)*z)%1.3-.15)*H;x=(x0+.05*math.sin(t*3+s*9))*W;a=s*6+t*(1.5+w*2);f=math.cos(t*(4+w*3)+s*9);L,g=120*z,52*z*max(.12,abs(f));c,q=math.cos(a),math.sin(a);P=np.array([[(x+(X*c-Y*q))*16,(y+(X*q+Y*c))*16] for X,Y in((-L/2,-g/2),(L/2,-g/2),(L/2,g/2),(-L/2,g/2))],np.int32);cv2.fillPoly(u,[P],(104,168,132) if f>0 else (84,140,112),cv2.LINE_AA,4);cv2.polylines(u,[P],True,(22,26,20),max(2,int(4*z)),cv2.LINE_AA,4);cv2.ellipse(u,(int(x*16),int(y*16)),(int(g*.30*16),int(g*.34*16)),math.degrees(a),0,360,(60,104,80),max(2,int(3*z)),cv2.LINE_AA,4)
    return u.astype(np.float32)
def casa(t,T,D):
    e=S(0,D,t);k=S(1.25,1.5,t)
    if t<1.28:   # relógio de ouro
        im=art('relogio',2048);z=1.62+.34*S(0,1.3,t);o=tela(im,.425,.325,z,-.05+.08*e);o=luzes(o,(.70,.86,1.05),(.42,.50,.72),.6);g=np.exp(-(((GX+GY*.35)-(t/.9-.25)*W*1.7)/90)**2)[...,None];o=o+g*95*np.clip(lum(o)/150,0,1);return poeira(o,t,OURO,.7)
    q=t-1.28;o=avanca(art('mansao_1'),.10+.75*q**1.1,vp=(.5,.55),fundo=(.22,.25,.12),rot=-.05+.07*q,zoom=1.05);return poeira(raios(o,t,OURO,.4,(.5,-.2),1.57),t,OURO,.8)
def carro(t,T,D): e=t/D;o=tela(art('carro_1'),.50+.05*e,.485,.90+.14*e,.04-.06*e);o=halo(o,W*.5,H*.55,700,.10,OURO);return poeira(o,t,OURO,.7)
def dinheiro(t,T,D):
    e=t/D;o=avanca(art('mansao_1'),.9,vp=(.5,.55),fundo=(.22,.25,.12),foco=8,desl=(100-260*e,0));o=notas(o,t+5,22);i,a=homem(t,1.,.3,-.4,.55+.2*math.sin(t*9),.2,yaw=-.6+1.2*e,pit=-.5,ang=-.05+.08*e);o=fecho(o,i,a,W*.5,H*.50,.72+.05*e,.05-.10*e,.52,.37,(.86,.98,1.06),(.45,.75,1.),1);return notas(calor(o,W*.5,H*.2,900,.35),t+2,16)
def tudo(t,T,D):
    """tem tudo, e está sozinho: a câmera gira e se afasta"""
    e=S(0,D,t);o=avanca(art('mansao_1'),.85-.75*e,vp=(.5,.55),fundo=(.22,.25,.12),rot=.10-.16*e,zoom=1.05);o=luzes(o,(1,1,1),(.8,.7,.66),1.57)*(1-.35*e);i,a=homem(t,.45,0,.5,0,.2,yaw=.1,pit=.35);o=fecho(o,i,a,W*.5,H*(.50+.06*e),.92-.12*e,-.02+.04*e,.52,.37,(.80,.86,.96),(.45,.75,1.),1);return poeira(o,t,OURO,.7*(1-e))
def acha(t,T,D):
    e=S(-.2,D+.2,t);h=tremor(t,3);o=avanca(art('corredor_1'),.3+.1*e,vp=(.5,.55),fundo=(.12,.18,.10),foco=9,zoom=1.2,desl=(50-90*e,0))*.62;i,a=homem(t,(.45+.55*S(1.2,1.5,t))*pisca_ok(t,.55,1.15),-.1,.75-.2*S(1.2,1.5,t),0,.3+.7*S(1.2,1.6,t),yaw=.25-.3*e,pit=.55-.15*S(1.2,1.6,t),ang=.03);o=fecho(o,i,a,W*(.50+.01*e)+h[0],H*.46+h[1],.86+.32*e,-.03+.04*e,.52,.37,(.74,.70,.76),(.35,.62,1.),1);o=calor(o,W*.45,H*1.0,820,.95*vela(T,.10));return poeira(o,t,OURO,.7)
FT=dict(m=(.0,.0),f=(.0,.0))   # rostos da foto: preenchido abaixo
@lru_cache(None)
def retrato():
    """os três juntos: ele, a mulher e a menina"""
    f=art('familia',900);yy,xx=grade((900,900));o=np.array([150,160,168],np.float32)*(1.08-.35*np.hypot(xx-450,yy-380)[...,None]/640)
    def poe(o,i,a,x,y,e,cx,cy): M=np.float32([[e,0,x-cx*e],[0,e,y-cy*e]]);p=cv2.warpAffine(i.astype(np.float32),M,(900,900),flags=cv2.INTER_AREA);m=cv2.warpAffine(a,M,(900,900),flags=cv2.INTER_AREA)[...,None];return o*(1-m)+p*m
    o=poe(o,*homem(.4,.75,0,0,.25,0,yaw=.5,ang=.05,vida=0),300,350,.31,800,1000);o=poe(o,*mulher(.4,1,-.2,0,.0,yaw=-.4,ang=-.06),610,420,.30,800,1000)
    P=np.array([(.30,.44),(.40,.44),(.48,.50),(.505,.60),(.47,.68),(.42,.72),(.44,.76),(.45,.87),(.42,1),(.25,1),(.20,.93),(.205,.84),(.27,.80),(.28,.73),(.22,.68),(.20,.60),(.22,.50)])*900;m=np.zeros((900,900),np.uint8);cv2.fillPoly(m,[P.astype(np.int32)],255,cv2.LINE_AA);m=m*(np.abs(f-f[8,8]).max(2)>26);m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7))).astype(np.float32)/255,(0,0),1.);return poe(o,f,m,450,700,.86,320,600)
@lru_cache(None)
def papel():
    """a foto velha com moldura branca, riscada e manchada"""
    a=retrato()[60:840,60:840].copy();h,w=a.shape[:2];l=lum(a);a=l*.55+a*.45;a=a*np.array([.72,.90,1.04],np.float32);yy,xx=grade((h,w));G=np.random.RandomState(4);n=cv2.resize(G.rand(20,20).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);a=a*(.84+.22*n[...,None])
    for _ in range(26): x,y,q,r=G.rand(4);cv2.line(a,(int(x*w),int(y*h)),(int((x+(q-.5)*.25)*w),int((y+(r-.5)*.25)*h)),(200,214,226),1,cv2.LINE_AA)
    p=np.ones((h+190,w+90,3),np.float32)*np.array([176,204,222],np.float32);p=p*(.90+.12*cv2.resize(G.rand(30,26).astype(np.float32),(w+90,h+190),interpolation=cv2.INTER_CUBIC)[...,None]);p[45:45+h,45:45+w]=a;cv2.rectangle(p,(45,45),(45+w,45+h),(40,46,60),4);cv2.rectangle(p,(0,0),(w+89,h+189),(24,22,30),7);return p
def queima(p,k,cs,t):
    """buraco de fogo abrindo em cima dos rostos"""
    h,w=p.shape[:2];yy,xx=grade((h,w));n=cv2.resize(np.random.RandomState(8).rand(26,24).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);n2=cv2.resize(np.random.RandomState(9).rand(90,84).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);p=p.copy()
    for (cx,cy,r),kk in zip(cs,k):
        if kk<=0: continue
        d=np.hypot(xx-cx*w,(yy-cy*h)*.86)/w+(n-.5)*.075+(n2-.5)*.03-r*kk;a=1/(1+np.exp(np.clip(d/.004,-30,30)))[...,None];ch=np.exp(-np.clip(d,0,None)/.035)[...,None];p=p*(1-.80*ch);p=p*(1-a)+np.array([14,12,16],np.float32)*a;g=np.exp(-(np.abs(d)/.008)**1.4)[...,None]*(.75+.35*math.sin(t*9)+.4*n2[...,None]);p=p+g*np.array([40,130,255],np.float32)*1.25+np.exp(-np.abs(d)/.05)[...,None]*np.array([6,34,90],np.float32)
    return p
ROSTOS=[(.665,.405,.125),(.50,.655,.095)]
def foto(t,T,D):
    """'eu... abraçado com uma mulher e uma menina. Sem rosto.'"""
    e=S(0,D,t);T_=T-VOZ['nar5_0'];q=S(5.65,6.7,T_);p=queima(papel(),[S(5.70,6.25,T_),S(5.95,6.6,T_)],ROSTOS,T);h=tremor(t,4+3*q);o=tela(art('mesa_1'),.5,.5,1.0+.25*e,.10-.08*e,2)*.60;a=np.ones(p.shape[:2],np.float32);z=.95+.62*S(.2,D,t)+.10*S(5.6,5.75,T_);fx=.48+.14*S(1.2,3.4,t);fy=.44+.06*S(1.8,3.6,t);X,Y=W*.5+h[0],H*.48+h[1];rt=-.10+.13*e
    s=np.zeros((H,W),np.float32);o=coloca(o,np.zeros_like(p)+8,a,X+26,Y+34,z,rt,fx,fy,foco=16,al=.7);o=coloca(o,p*np.array([.88,.94,1.0],np.float32),a,X,Y,z,rt,fx,fy);o=luzes(o,(.80,.95,1.12),(.46,.48,.62),.7,.62,.9)*vela(T,.07);o=calor(o,W*.10,H*.12,800,.35*vela(T,.1));g=np.exp(-(((GX-GY*.5)-(e*2.2-.9)*W)/110)**2)[...,None]*16;o=o+g
    if q>0: o=brasas(o,T,1.1*q,150,.22)
    return poeira(fumaca(o,T,W*.62,H*.42,.5*q,(110,110,125)) if q>.05 else o,t,OURO,.6)
def luz_cai(t,T,D):
    """as luzes do corredor caem uma a uma, do fundo até a câmera"""
    e=S(-.2,D+.2,t);h=tremor(t,4);o=avanca(art('corredor_1'),.10+.45*e,vp=(.5,.55),fundo=(.12,.18,.10),desl=(h[0],h[1]),rot=-.02+.04*e,zoom=1.05);r=np.maximum(np.abs(GX-W/2)/W*2,np.abs(GY-H*.55)/H*2.2);lz=np.ones((H,W),np.float32)
    for j,t0 in enumerate((.55,1.05,1.55,2.05)):
        lim=(.22,.42,.72,9)[j];ant=(0,.22,.42,.72)[j];f=S(t0,t0+.05,t)*(1-.55*bump(t0+.11,.03,t));lz*=1-.93*f*((r>=ant)&(r<lim))
    lz=cv2.resize(cv2.GaussianBlur(cv2.resize(lz,(W//8,H//8)),(0,0),5),(W,H));o=o*lz[...,None]+np.array([16,9,10],np.float32)*(1-lz[...,None]);k=S(.95,1.2,t);x,y=W/2,H*.52;o,X,Y=(halo(o,x+18+16*e,y+14*e,34+22*e,.95*k*vela(T,.15),(30,95,255)),x,y);b=S(2.25,2.35,t)
    for d in(-1,1): o=halo(o,x+d*(36+22*e),y-70-34*e,52,.75*b,(24,60,255));o=halo(o,x+d*(36+22*e),y-70-34*e,15,2.3*b,(70,150,255))
    return poeira(o,t,(180,170,190),.4)
def espelho_(o,t,T,z,x,y,quem,foco=0.):
    """espelho antigo com o reflexo dentro"""
    e=art('espelho_1');return e
GL=[.244,.762,.210,.788]   # vidro do espelho (x0,x1,y0,y1 na imagem) — ajustado à arte
def reflexo(t,T,ex,hk,z,des,rot=0.):
    e=art('espelho_1');h,w=e.shape[:2];x0,x1,y0,y1=[v*q for v,q in zip(GL,(w,w,h,h))];r=np.full((H,W,3),0,np.float32)+np.array([30,20,22],np.float32);r=avanca(art('corredor_1'),.3,vp=(.5,.55),fundo=(.12,.18,.10),foco=6,zoom=1.0)*.34
    if ex>0: r=exu_(r,t,T,W*.655,H*.275,.92,0,.12+.70*ex,ex,-1,1.2,yaw=-.35,pit=.2)
    i,a=homem(t,**hk);r=fecho(r,i,a,W*(.40 if ex>0 else .47),H*(.80 if ex>0 else .52),.78,0,.52,.37,(.74,.62,.64),(.35,.40,.9),1);r=r*np.array([1.0,.92,.90],np.float32)
    M=np.float32([[ (x1-x0)/W*1.02,0,x0-8],[0,(x1-x0)/W*1.02,y0-(((x1-x0)/W*1.02*H)-(y1-y0))/2]]);R_=cv2.warpAffine(r,M,(w,h),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE);m=np.zeros((h,w),np.uint8);cv2.ellipse(m,(int((x0+x1)/2),int((y0+y1)/2)),(int((x1-x0)/2),int((y1-y0)/2)),0,0,360,255,-1,cv2.LINE_AA) if VID[0]=='o' else cv2.rectangle(m,(int(x0),int(y0)),(int(x1),int(y1)),255,-1);yy,xx=grade((h,w));m=(cv2.GaussianBlur(m,(0,0),2).astype(np.float32)/255)[...,None];br=np.exp(-(((xx-yy*.35)-w*.18)/60)**2)[...,None]*14+np.exp(-(((xx-yy*.35)-w*.27)/24)**2)[...,None]*9;q=e*.62*(1-m)+(R_+br)*m;return tela(q,.5+des[0],.47+des[1],z,rot)
VID=['r']
def espelho(t,T,D):
    """olha no espelho: ninguém. vira. ninguém. olha de novo: ele está atrás"""
    e=S(0,D,t);h=tremor(t,4)
    if t<.95: return poeira(reflexo(t,T,0,dict(ab=pisca_ok(t,.35),medo=.6,yaw=.2),1.02+.10*S(0,1,t),(h[0]/1500,h[1]/1500),.02),t,(200,190,200),.4)
    if t<1.55:   # vira para trás: quarto vazio
        u=t-.95;o=avanca(art('corredor_1'),.25+.1*u,vp=(.5,.55),fundo=(.12,.18,.10),desl=(-160+260*u,0),zoom=1.15)*np.array([.52,.40,.42],np.float32);v=420*(1-S(0,.16,u))+420*S(.46,.60,u);return poeira(chicote(o,v,0),t,(200,190,200),.4)
    u=t-1.55;o=reflexo(t,T,S(0,.02,u),dict(ab=1.,medo=1.,yaw=.0,pit=-.1),1.12+.30*S(0,1.75,u),(.0+.03*S(0,1.6,u)+h[0]/1500,-.03-.02*S(0,1.6,u)+h[1]/1500),-.02);k=max(0,1-u/.25);o=o+k*np.array([10,14,90],np.float32)
    return poeira(chicote(o,420*(1-S(0,.16,u)),0),t,(200,190,200),.4)
def atras(t,T,D):
    """homem na frente, ele atrás; o foco passa de um para o outro"""
    e=S(-.1,D+.2,t);v=boca('exa2_1',T);k=S(.05,.55,t);h=tremor(t,4);o=avanca(art('corredor_1'),.3+.1*e,vp=(.5,.55),fundo=(.12,.18,.10),foco=8,zoom=1.2)*.40;x,y,z=W*(.70-.03*e),H*(.275+.01*e),.98+.22*e;o=exu_(o,t,T,x,y,z,.03-.03*e,.80,1.,-1,3.2*(1-k),fala=v,yaw=-.5+.2*e,pit=.25,riso=.6*S(2.75,3.1,t));bx,by=boca_exu(x,y,z,.0);o=fumaca(o,T,W*1.0,H*.8,.5,(130,115,140),-.10);i,a=homem(t,pisca_ok(t,1.9)*1.,1.0*S(.5,.75,t),0,0,1.,yaw=.55*S(.5,1.3,t),pit=-.05,ang=.02);o=fecho(o,i,a,W*(.17-.04*e)+h[0],H*(.76+.03*e)+h[1],.92+.10*e,-.04,.52,.37,(.66,.56,.60),(.25,.28,1.),-1,4.2*k);return brasas(o,T,.5,90)
@lru_cache(None)
def ajoelha_():
    a=art('ajoelha');u=cv2.medianBlur(a.astype(np.uint8),5);h,w=u.shape[:2];ff=np.zeros((h+2,w+2),np.uint8)
    for x,y in [(60,60),(60,900),(1480,100),(1480,1500),(700,60),(1000,1500),(1480,1960),(1200,1990),(60,2080),(60,2650),(1480,2250),(1100,2300),(500,2600),(120,1980),(330,1980),(640,1960),(655,2100),(1300,1700),(640,2220),(1250,2200)]:
        if ff[y+1,x+1]==0 and u[y,x].min()>110: cv2.floodFill(u.copy(),ff,(x,y),0,(20,)*3,(20,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(2<<8))
    RF=[u[60,60].astype(int),u[2400,60].astype(int)]
    for x in range(20,w,28):
        for y in range(20,h,28):
            if ff[y+1,x+1]==0 and min(np.abs(u[y,x]-q).max() for q in RF)<9: cv2.floodFill(u.copy(),ff,(x,y),0,(14,)*3,(14,)*3,4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(2<<8))
    rp=cv2.dilate(((u.min(2)>150)&(np.ptp(u.astype(int),axis=2)<48)).astype(np.uint8),np.ones((5,5)));rp[:1900]=0;rp[2330:]=0
    k=((ff[1:-1,1:-1]!=2)&(rp==0)).astype(np.uint8);P=np.array([(.40,.0),(.85,.0),(.86,.13),(.72,.20),(.74,.40),(.94,.50),(.94,.56),(.78,.565),(.66,.52),(.72,.75),(.725,.86),(.70,.885),(.47,.885),(.43,.93),(.33,.93),(.17,.875),(.022,.868),(.022,.80),(.10,.71),(.20,.73),(.24,.55),(.09,.47),(.10,.38),(.20,.18),(.41,.14)])*[w,h];p=np.zeros((h,w),np.uint8);cv2.fillPoly(p,[P.astype(np.int32)],1);k=cv2.morphologyEx(k*p,cv2.MORPH_OPEN,np.ones((9,9)));n,l,s,_=cv2.connectedComponentsWithStats(k);k=cv2.erode((l==1+np.argmax(s[1:,4])).astype(np.uint8),np.ones((3,3)));return a,cv2.GaussianBlur(k.astype(np.float32),(0,0),1.2)
def implora(t,T,D):
    """de joelhos, visto por cima do ombro dele"""
    e=S(-.2,D+.2,t);h=tremor(t,4);im,a=ajoelha_();im=np.ascontiguousarray(im[:,::-1]);a=np.ascontiguousarray(a[:,::-1]);tr=2.4*math.sin(T*23)+1.6*math.sin(T*31);yy,xx=grade(im.shape[:2]);u=.030*math.sin(t*2.6);sx=(xx+(im.shape[0]*.9-yy)*u*.35).astype(np.float32);im=cv2.remap(im,sx,yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);a=cv2.remap(a,sx,yy,cv2.INTER_LINEAR)
    c2=t>2.75
    if not c2:
        o=avanca(art('corredor_1'),.25+.12*e,vp=(.5,.40),fundo=(.12,.12,.16),foco=1.5,desl=(0,-260),zoom=1.1)*.50;o=calor(o,W*.52,H*.62,700,.35,(.10,.18,.75));x,y=W*(.67-.03*e)+h[0]+tr*.5,H*(.90-.02*e)+h[1];g=np.exp(-(((GX-x)/330)**2+((GY-y+30)/60)**2))[...,None];o=o*(1-.65*g);o=coloca(o,im,a,x,y,.44+.05*e,0,.5,.93,luz=((.70,.64,.74),1.,1.),borda=((60,70,255),.9,(-16,-12)))
        i,b=exu(t,1.);sil=np.zeros_like(i,dtype=np.float32)+np.array([22,15,17],np.float32);o=coloca(o,sil+i*.10,b,W*(-.10-.02*e),H*(.36+.01*e),1.22,.05,.52,.21,foco=3.,borda=((40,50,230),1.1,(-26,-8)));o=fumaca(o,T,W*.62,H*.30,.55,(120,105,130),.06)
    else:
        q=t-2.75;v=boca('nar9_1',T);o=avanca(art('corredor_1'),.4,vp=(.5,.55),fundo=(.12,.18,.10),foco=9,zoom=1.2)*.36;i,b=homem(t,pisca_ok(t,3.4,4.6)*(.9),.1,-.6,v*.9,1.,yaw=.10*math.sin(t*2),pit=-.55-.1*v,ang=.04*math.sin(t*1.6));o=fecho(o,i,b,W*.5+h[0]+tr*.6,H*(.50-.02*q)+h[1],.86+.10*q,-.05+.02*q,.52,.37,(.72,.66,.76),(.28,.30,1.),1);k=S(.5,1.4,q);X=W*.5+ (470-300)*.86
        for sx_,(ex,ey) in zip((-1,1),((335,460),(520,466))):   # lágrimas
            f=((q*.55+(.4 if sx_>0 else 0))%1);yy0=ey*2+20+f*300;px=W*.5+(ex*2+(-60 if sx_<0 else 60)*f*.4-.52*1536)*(.86+.1*q);py=H*.5+(yy0-.37*2688)*(.86+.1*q);cv2.ellipse(o,(int(px),int(py)),(7,15),0,0,360,(255,236,214),-1,cv2.LINE_AA) if k>.2 and f<.95 else None
        o=calor(o,W*.5,-60,900,.55*vela(T,.1),(.08,.14,.85))
    return brasas(o,T,.6,110)
def cumpriu(t,T,D):
    e=S(-.1,D,t);p=S(.05,.5,t);x,y,z=W*.5,H*(.47),1.35+.45*S(0,D,t);o=avanca(art('corredor_1'),.3,vp=(.5,.55),fundo=(.12,.18,.10),foco=12,zoom=1.2)*.25;o=exu_(o,t,T,x,y,z,.02-.02*e,.42+.42*p,.7+.3*p+.6*S(1.1,1.4,t),1,0,riso=S(.35,.8,t),pit=.15,yaw=.15);bx,by=boca_exu(x,y,z,0,.15);o,X,Y=charuto(o,bx,by,z*.95,.42,.3+.7*p,T);k=S(.9,1.7,t);o=fumaca(o,T,X,Y,.9,(150,140,160),.04);o=fumaca(o,T,W*.5,H*1.05,.10+1.7*k,(110,100,115),.0,1.5,34,3.4) if k>.01 else o;o=brasas(o,T,.8,120);f=S(D-.42,D-.06,t);return o*(1-f)+np.array([6,4,5],np.float32)*f
def vulto(o,t,T,x,y,e,al,foco,molhado=1.):
    """o homem do lado de fora, na chuva"""
    if al<.01: return o
    i,a=homem(t,pisca_ok(t,1.1),0,.1,0,.9,yaw=.05,pit=.1,ang=.012*math.sin(t));i=i*(np.array([.78,.62,.52],np.float32))*.72;return coloca(o,i,a,x,y,e,0,.52,.37,foco=foco,borda=((90,150,220),.6,(0,16)),al=al)
JN=[.5,.43,.385,.27]   # janela da cozinha: centro x,y e meia largura/altura (na imagem)
@lru_cache(None)
def vidro_():
    c=art('casa_1');h,w=c.shape[:2];m=((c[...,0]-c[...,2]>-6)&(c.max(2)<150)).astype(np.uint8);m[:int(.165*h)]=0;m[int(.70*h):]=0;m[:,:int(.15*w)]=0;m[:,int(.88*w):]=0;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((11,11)));return cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None]
def fora_(t,al=.95):
    """ele atrás do vidro, na chuva, dentro da pintura da cozinha"""
    c=art('casa_1');h,w=c.shape[:2];i,a=homem(t,pisca_ok(t,1.1),.25,.1,0,.9,yaw=.25,pit=.1);e=.30;M=np.float32([[e,0,.265*w-800*e],[0,e,.43*h-1000*e]]);p=cv2.warpAffine(i,M,(w,h),flags=cv2.INTER_AREA).astype(np.float32);m=cv2.warpAffine(a,M,(w,h),flags=cv2.INTER_AREA)[...,None]*vidro_()*al;yy,xx=grade((h,w));p=p*np.array([.74,.58,.50],np.float32);m=m*np.clip((xx-.15*w)/60,0,1)[...,None]*np.clip((.42*w-xx)/90,0,1)[...,None];o=c*(1-m)+p*m
    l=np.zeros((h,w),np.uint8);G=np.random.RandomState(2)
    for x0,y0,v,s in G.rand(110,4): y=((y0+t*(1.4+v))%1.2-.1)*h;x=(x0-.06*(y/h))*w;cv2.line(l,(int(x),int(y)),(int(x-9),int(y+110+80*s)),int(90+100*s),2,cv2.LINE_AA)
    return o+(l.astype(np.float32)/255*.42)[...,None]*vidro_()*np.array([255,225,200],np.float32)
def jantar(t,T,D):
    """mãe e filha na mesa; ele do lado de fora"""
    e=S(-.2,D+.2,t);v=boca('mul_1',T);h=tremor(t,3);c=fora_(t);o=avanca(c,.10+.12*e,vp=(JN[0],JN[1]),fundo=(JN[2],JN[3],JN[3]),desl=(-40+90*e+h[0],h[1]+60),zoom=1.05,foco=2.0)
    i,a=mulher(t,pisca_ok(t,.5,2.2),-.55+1.0*S(.35,.55,t)-1.2*S(2.55,2.75,t),.25,v,yaw=-.35-.35*S(.3,1.,t)+.9*S(2.5,3.0,t),pit=.15,ang=-.02+.03*S(.4,1.4,t));o=fecho(o,i,a,W*(.71-.02*e)+h[0],H*(.47)+h[1],.72+.08*e,.02-.02*e,.52,.38,(.90,1.0,1.06),(.45,.78,1.),-1);m,b=solto('menina');w_=.014*math.sin(t*1.7);o=coloca(o,m,b,W*(.17+.02*e)+6*math.sin(t*1.7),H*(1.13),.50+.03*e,w_,.5,.80,foco=1.2,luz=((.78,.86,.98),1.,1.),borda=((110,190,255),.9,(-18,-10)));o=calor(o,W*.5,H*.08,950,.35*vela(T,.05));return poeira(o,t,OURO,.5)
@lru_cache(None)
def vidro2():
    c=art('janela_1');h,w=c.shape[:2];m=((c[...,0]-c[...,2]>14)&(c.max(2)>52)).astype(np.uint8);es=(c.max(2)<62).astype(np.uint8);es=cv2.morphologyEx(es,cv2.MORPH_CLOSE,np.ones((5,5)));gr=cv2.dilate(cv2.erode(es,np.ones((330,9))),np.ones((330,13)))|cv2.dilate(cv2.erode(es*(np.arange(h)<.6*h)[:,None].astype(np.uint8),np.ones((9,150))),np.ones((13,150)));me=np.zeros_like(m);me[:,int(.24*w):int(.74*w)]=1;m=np.where(me>0,1-np.clip(gr,0,1),m).astype(np.uint8);m[int(.855*h):]=0;m[:,:int(.13*w)]=0;m[:,int(.87*w):]=0;m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((17,17)));m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((25,25)));return cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6)[...,None]
def janela(t,T,D):
    """o foco vai para o vidro: ele some devagar e ninguém lembra"""
    e=S(-.1,D,t);h=tremor(t,2);c=art('janela_1');z=.80+.20*e;o=tela(c,.5+h[0]/1500,.5+h[1]/1500,z,0,0);al=1-S(.75,2.1,t);n=cv2.resize(BN_N[0],(W,H));o0=o;o=vulto(o.copy(),t,T,W*.5+h[0],H*.49+h[1],.60+.10*e,.94*al,2.5*(1-S(0,.35,t))+5*(1-al));vd=tela(np.repeat(vidro2(),3,2),.5+h[0]/1500,.5+h[1]/1500,z,0,0);o=chuva(o,t,.40,.05,200)
    vap=np.exp(-(((GX-W*.5)/210)**2+((GY-H*.60)/150)**2))*S(.1,.6,t)*(1-S(1.6,2.7,t));o=o+(vap*46)[...,None]*np.array([1.,.92,.86],np.float32)
    G=np.random.RandomState(3)
    for j in range(16): x0,y0,v,s,r=G.rand(5);y=((y0+t*(.05+.10*v)*(1+.6*math.sin(t*2+s*6)))%1)*H;x=(x0*.8+.1)*W+8*math.sin(y/60+s*9);cv2.line(o,(int(x),int(y-90-120*r)),(int(x),int(y)),(96,76,62),3,cv2.LINE_AA);cv2.ellipse(o,(int(x),int(y)),(7,11),0,0,360,(214,186,160),-1,cv2.LINE_AA)
    o=o0*(1-vd)+o*vd;o=calor(o,W*.5,H*1.1,800,.25);f=S(D-.40,D-.03,t);return o*(1-f)
GIRO=dict(topo=1.57,velas=0,casa=1.57,carro=0,dinheiro=0,tudo=1.57,luz_cai=0)
def acaba(o,n,t,D,i):
    o=brilho(o,.34,172);J=.15;a=GIRO.get(n);nx=[k for k,_,_ in CENAS];j=nx.index(n);p=GIRO.get(nx[j+1]) if j+1<len(nx) else None
    if a is not None and t<J: o=chicote(o,340*(1-t/J)**1.4,a)
    if p is not None and D-t<J: o=chicote(o,300*(1-(D-t)/J)**1.6,p)
    return final(o,i,1.05,1.06)
if __name__=='__main__':
    P=av[1];os.makedirs(P,exist_ok=True)
    if av[2]=='q': qs=[int(round(float(x)*FPS)) for x in av[3:]];cs=None
    else: k,n=int(av[2]),int(av[3]);cs=av[4:];qs=[i for i in range(N) if i%n==k]
    for i in qs:
        T=i/FPS;c=next(((n,a,b) for n,a,b in CENAS if a-1e-6<=T<b-1e-6),None);q=f'{P}/{i:05d}.png'
        if c is None or(cs and c[0] not in cs) or os.path.exists(q): continue
        u=time.time();n,a,b=c;cv2.imwrite(q,acaba(globals()[n](T-a,T,b-a),n,T-a,b-a,i),[cv2.IMWRITE_PNG_COMPRESSION,1]);print(n,i,round(time.time()-u,2),flush=True)
