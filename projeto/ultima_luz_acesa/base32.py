"""base32.py — quadro: motor da água + personagens desenhados compostos com luz, profundidade e água + acabamento de cinema"""
import sys,os,json,re,time;_B='/tmp/claude-0/s/651813703852/scratchpad/nv/';sys.path[:0]=[_B+'k32',_B+'k29',_B+'d8'];os.environ.setdefault('NT','1')
from base import *
import cv2,skia,numpy as np,math,random
cv2.setNumThreads(1)
from lugar32 import *
import atores as AT,c4 as C4
from motor import M,Cam3,noi
FPS=60;K='k32/';RWD,RHT=810,1440;W,H=1080,1920
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1.,max(0.,(x-a)/(b-a))))
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
nor3=lambda v:tuple(np.array(v,float)/np.linalg.norm(v))
CX=dict(nada=(2150,1250,900,620),costas=(1150,1950,560,1000),busto=(1100,1300,550,330),molhado=(800,1900,400,1840),avo=(1100,1780,640,1690),vizinho=(800,1200,400,380),sentado=(800,1180,400,1110),morta=(1700,1500,850,600),bracomorto=(900,520,130,250),manometro=(1300,1200,650,320))
class S_:
    """uma tomada: câmera, luzes, água, cartas"""
    def __init__(s,cm,set_='rua',lua=.42,agua=True,**k):
        s.cm=cm;s.set=set_;s.l=[((-.35,.85,.25),(.55*lua,1.45*lua,1.75*lua),.03,1)] if lua else [];s.d=[];s.cards=[];s.dof=0.;s.foco=None;s.ex=1.;s.p={};s.glow=[];s.fill=(.02,.035,.045);s.cone=((0,0,1),24.,8.);s.som=None
        s.ag=dict(agua=1,ab=(.125,.062,.048),ne=(.0022,.017,.027),fog=.055,vol=.16,amb=(.004,.011,.016),kau=1.,topo=16.) if agua else dict(agua=0,amb=(.02,.018,.016),fog=.004,vol=1.);s.ag.update(k)
    def lampjan(s,f=1.): s.l.append(((-3.75,1.65,34.),(6*f,3.4*f,1.25*f),.3,0));[s.glow.append(((-4.5,1.6,z),(1.,.60,.22),.9,.55*f)) for z in(32.05,34.1,36.15)];return s
    def ator(s,fn,o,t,esc=1.,rol=0.,lan=None,flip=False,so=False,fill=None,bol=0.,yaw=None,**kw): s.cards.append(dict(fn=fn,o=np.array(o,float),t=t,esc=esc,rol=rol,lan=lan,flip=flip,so=so,fill=fill,bol=bol,yaw=yaw,kw=kw));return s
def P3(t,d,a,b,e=1.1,trem=0.,mao=1.):
    u=max(0.,min(1.,t/d))**e;p=[x+(y-x)*u for x,y in zip(a,b)];n=lambda q,s:noi(t*q,s);p[0]+=9*mao*n(.8,1)+40*trem*n(15,9);p[1]+=9*mao*n(.9,4)+40*trem*n(17,12);p[3]+=.7*mao*n(.7,2)+1.6*trem*n(14,15);p[4]+=.6*mao*n(.8,3)+1.6*trem*n(16,18);p[5]+=1.0*mao*n(.6,6)+2*trem*n(13,21);return Cam3(*p)
_ry,_rx=np.mgrid[0:H,0:W].astype(np.float32);_gy,_gx=np.mgrid[0:H:60,0:W:60].astype(np.float32)
GR=[np.random.default_rng(i).normal(0,1,(H,W,1)).astype(np.float32) for i in range(4)]
_vg3=(1-.42*np.clip(((_rx/W-.5)/.74)**2+((_ry/H-.48)/.80)**2-.20,0,1))[...,None].astype(np.float32)
mm=lambda p:(p[0]*1000,-p[1]*1000,p[2]*1000)
_cc={}
def desenha(c,ppu):
    """desenha a pose (30 poses por segundo) na nitidez que a tela pede"""
    t=round(c['t']*30)/30;w,h,ox,oy=CX[c['fn']];e=float(np.clip(1/max(ppu,1e-3),1.25,6.));e=round(math.log(e)*12)/12;e=math.exp(e)*.96;k=(c['fn'],t,round(e,3),str(c['kw']))
    if k not in _cc:
        if len(_cc)>8: _cc.clear()
        T=AT.Tela(int(w/e),int(h/e),e,ox/e,oy/e,fil=c.get('fil','#7fd0ff'));M.T=t;getattr(AT,c['fn'])(T,t,**c['kw']);A=T.C[...,3];rg=T.C[...,:3]/np.maximum(A,1e-3)[...,None];q=4;a4=cv2.resize(A,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA);D_=cv2.distanceTransform((a4>.5).astype(np.uint8),cv2.DIST_L2,3)*q*e;r=75.;hh=np.sqrt(np.clip(1-(1-np.minimum(D_/r,1))**2,0,1))*r;hh=cv2.GaussianBlur(hh,(0,0),max(.6,9/(q*e)));nx=-cv2.Sobel(hh,5,1,0)/8/(q*e);ny=-cv2.Sobel(hh,5,0,1)/8/(q*e);n=1/np.sqrt(nx*nx+ny*ny+1);N=cv2.resize(np.dstack([nx*n,ny*n,n]),(A.shape[1],A.shape[0]));_cc[k]=(rg[...,::-1].astype(np.float32)**2.2,A,N,e,getattr(T,'lan',None))
    return _cc[k]
def base(s,c):
    R=s.cm.R;ex=np.array([R[0,0],-R[0,1],R[0,2]]);fw=np.array([R[2,0],-R[2,1],R[2,2]])
    if c['yaw'] is not None: a=math.radians(c['yaw']);ex=np.array([math.cos(a),0,math.sin(a)])
    else: ex=np.array([ex[0],0,ex[2]])
    ex/=np.linalg.norm(ex);ey=np.array([0,-1.,0])
    if c['yaw'] is None and abs(fw[1])>.6: ey=-np.array([R[1,0],-R[1,1],R[1,2]])*-1.;ey=np.array([R[1,0],-R[1,1],R[1,2]])
    if c['flip']: ex=-ex
    a=math.radians(c['rol']);return ex*math.cos(a)-ey*-math.sin(a),ey*math.cos(a)-ex*math.sin(a)
def prepara(s):
    for c in s.cards:
        z=max(.25,s.cm.p(mm(c['o']))[2]/1000);c['z']=z;ppu=s.cm.f*c['esc']/(z*1000);c['im']=desenha(c,ppu);c['ex'],c['ey']=base(s,c)
        if c['lan']:
            (p,e),L=c['im'][4],c['lan'];q=c['o']+(c['ex']*p[0]+c['ey']*p[1])*c['esc']/1000;R=s.cm.R;fw=np.array([R[2,0],-R[2,1],R[2,2]]);d=c['ex']*e[0]+c['ey']*e[1]+fw*L.get('z',.3)+np.array([0,L.get('y',0.),0]);d/=np.linalg.norm(d);f=L.get('f',24.);s.l.insert(1 if s.l and s.l[0][3]==1 else 0,(q+d*.07,(f,f*.93,f*.78),.02,2));s.cone=(d,L.get('a',24.),L.get('b',8.))
    s.l=s.l[:4]
_ka=None
def causti(X,Y,T):
    global _ka
    if _ka is None:
        r=np.random.default_rng(3);n=256;g=np.zeros((n,n),np.float32)
        P=r.random((60,2))*n;y,x=np.mgrid[0:n,0:n];D=np.full((n,n,2),1e9)
        for q in P: dx=np.abs(x-q[0]);dy=np.abs(y-q[1]);d=np.hypot(np.minimum(dx,n-dx),np.minimum(dy,n-dy));D=np.sort(np.dstack([D,d]),2)[...,:2]
        _ka=np.exp(-((D[...,1]-D[...,0])/3.2)).astype(np.float32)
    f=lambda a,b,k:cv2.remap(_ka,((X*k+a)%255).astype(np.float32),((Y*k+b)%255).astype(np.float32),cv2.INTER_LINEAR)
    return .45+2.6*np.minimum(f(T*19,T*8,.16),f(-T*14+80,T*11+30,.19))
def compoe(O,Z,s,c,T):
    """ilumina a carta com as mesmas luzes da cena, põe a água entre ela e a câmera e encaixa pela profundidade"""
    X,al,N,e,_=c['im'];w,h=X.shape[1],X.shape[0];_,_,ox,oy=CX[c['fn']];o,ex,ey=c['o'],c['ex'],c['ey'];es=c['esc']/1000;cen=o+np.array([0,.0,0]);ez=np.cross(ex,ey);cp=np.array([s.cm.o[0]/1000,-s.cm.o[1]/1000,s.cm.o[2]/1000]);v=cp-cen;ez=ez if ez@v>0 else -ez;ag=s.ag['agua']>.5;ab=np.array(s.ag.get('ab',(0,0,0)));fi=np.array(c['fill'] if c['fill'] is not None else s.fill,float);sh=np.zeros(X.shape,np.float32)+np.float32((fi+np.array(s.ag['amb'])*1.5)[::-1])
    for i,(p,k,r,dr) in enumerate(s.l):
        k=np.array(k,float)
        if dr==1: L=np.array(p,float)/np.linalg.norm(p);k=k*.62
        else:
            q=np.array(p,float)-(cen+ez*.12);D=np.linalg.norm(q);L=q/D;k=k/(D*D+.12);k=k*np.exp(-ab*D*.55) if ag else k
            if dr==2:
                if c['lan']: k=k*0
                else: a=-(L@np.array(s.cone[0]));k=k*sm(math.cos(math.radians(s.cone[1]+6)),math.cos(math.radians(s.cone[2])),a)*1.0
        if k.max()<.002: continue
        l=np.array([L@ex,L@ey,L@ez]);d=np.clip((N[...,0]*l[0]+N[...,1]*l[1]+N[...,2]*l[2]+.30)/1.30,0,1)**1.25
        if dr==1 and ag and s.ag.get('kau',0)>0: yy,xx=np.mgrid[0:h,0:w].astype(np.float32);d=d*causti(xx*e*c['esc'],yy*e*c['esc'],T)
        sh+=d[...,None]*np.float32(np.minimum(k,2.6)[::-1])
    if c['lan']:   # clarão da própria lanterna
        lp=c['im'][4][0];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);dd=np.hypot(xx*e-ox-lp[0],yy*e-oy-lp[1]);nx=(lp[0]-(xx*e-ox))/np.maximum(dd,1);ny=(lp[1]-(yy*e-oy))/np.maximum(dd,1);sh+=(np.clip(N[...,0]*nx+N[...,1]*ny+.45,0,1)*np.exp(-dd/260)*1.15)[...,None]*np.float32([.72,.92,1.])+(np.exp(-(dd/46)**2)*3.)[...,None]
    lum=X.max(2,keepdims=True);X=X*sh+X*np.clip(lum-.80,0,1)*.6
    p=lambda u,v_:s.cm.p(mm(o+ex*(u*e-ox)*es+ey*(v_*e-oy)*es));Q4=[(0,0),(w,0),(w,h),(0,h)];P4=[p(*q) for q in Q4]
    if min(q[2] for q in P4)<80: return O
    H_=cv2.getPerspectiveTransform(np.float32(Q4),np.float32([q[:2] for q in P4]));x0=int(max(0,min(q[0] for q in P4)-3));x1=int(min(W,max(q[0] for q in P4)+4));y0=int(max(0,min(q[1] for q in P4)-3));y1=int(min(H,max(q[1] for q in P4)+4))
    if x1-x0<2 or y1-y0<2: return O
    A_=np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]])@H_;m=np.dstack([X*al[...,None],al]).astype(np.float32);k=abs(P4[1][0]-P4[0][0])/w+1e-3
    if k<.75: m=cv2.GaussianBlur(m,(0,0),.38/k)
    m=cv2.warpPerspective(m,A_,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);zc=c['z']*1000
    if abs(P4[1][2]-P4[0][2])>60: iz=cv2.warpPerspective(np.float32([[1/P4[0][2],1/P4[1][2]],[1/P4[3][2],1/P4[2][2]]]),np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]])@cv2.getPerspectiveTransform(np.float32([(0,0),(1,0),(1,1),(0,1)]),np.float32([q[:2] for q in P4])),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);zc=1/np.maximum(iz,1e-7)
    fr=np.clip((Z[y0:y1,x0:x1]-(zc-40))/14+.5,0,1).astype(np.float32);fr=cv2.GaussianBlur(fr,(0,0),.7)[...,None];a=m[...,3:]*fr;C_=m[...,:3]*fr
    if ag:
        t=c['z'];E=np.exp(-ab*t)[::-1];ne=np.array(s.ag['ne'])[::-1];pit=float(-s.cm.R[2,1]);C_=C_*np.float32(E)+a*np.float32(ne*(1-E)*(.22+.95*sm(-.55,.95,pit)))
    B=O[y0:y1,x0:x1]
    if c['so']: b=cv2.resize(a[...,0] if a.ndim==3 else a,(max(2,(x1-x0)//4),max(2,(y1-y0)//4)),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),7);B=B*(1-.35*cv2.resize(b,(x1-x0,y1-y0)))[...,None]
    O[y0:y1,x0:x1]=B*(1-a)+C_;Z[y0:y1,x0:x1]=np.where(a[...,0]>.5,zc,Z[y0:y1,x0:x1]);return O
def silhueta(s):
    """sombra da carta no cenário: máscara em meia tela na profundidade dela"""
    for c in s.cards:
        if not c['so']: continue
        X,al,N,e,_=c['im'];h,w=al.shape;_,_,ox,oy=CX[c['fn']];p=lambda u,v:s.cm.p(mm(c['o']+(c['ex']*(u*e-ox)+c['ey']*(v*e-oy))*c['esc']/1000));P4=[p(*q) for q in((0,0),(w,0),(w,h),(0,h))]
        if min(q[2] for q in P4)<80: continue
        H_=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),np.float32([(q[0]/2,q[1]/2) for q in P4]));a=cv2.warpPerspective(np.dstack([X[...,0]**.45*255,X[...,1]**.45*255,X[...,2]**.45*255,al*255]).clip(0,255).astype(np.uint8),H_,(540,960));return np.ascontiguousarray(a),c['z']
    return None
_pr=np.random.default_rng(11).random((1500,4)).astype(np.float32)
def neve(O,Z,s,T):
    """partículas e bolhas em 3D"""
    cm=s.cm;o=np.array([cm.o[0]/1000,-cm.o[1]/1000,cm.o[2]/1000]);L=np.array([9.,7.,9.]);P=_pr[:,:3]*L+np.stack([.10*np.sin(T*.5+_pr[:,3]*30),-.05*T+.06*np.sin(T*.4+_pr[:,3]*50),.10*np.cos(T*.45+_pr[:,3]*20)],1);P=(P-o+L/2)%L-L/2+o;q=(P-o)*[1,-1,1];v=q@cm.R.T;z=v[:,2];ok=z>.18;v=v[ok];z=z[ok];P=P[ok];r3=_pr[ok,3];x=540+cm.f*v[:,0]/z;y=960+cm.f*v[:,1]/z;ok=(x>2)&(y>2)&(x<W-2)&(y<H-2);x,y,z,P,r3=x[ok],y[ok],z[ok],P[ok],r3[ok];ok=Z[y.astype(int),x.astype(int)]>z*1000;x,y,z,P,r3=x[ok],y[ok],z[ok],P[ok],r3[ok]
    br=np.full(len(x),.020);
    for p,k,_,dr in s.l:
        if dr==1: continue
        d=P-np.array(p);D=np.linalg.norm(d,axis=1);a=1.
        if dr==2: ca=(d@np.array(s.cone[0]))/D;a=np.clip((ca-math.cos(math.radians(s.cone[1])))/(math.cos(math.radians(s.cone[2]))-math.cos(math.radians(s.cone[1]))),0,1)
        br=br+a*k[1]/(D*D+.6)*.030
    A=np.zeros((H,W),np.uint8);e=np.exp(-.06*z);r=(.0011+.0022*r3**3)*cm.f/z;fo=(s.foco or 3000)/1000;rb=np.minimum(9,np.abs(1/z-1/fo)*2.2);rt=r+rb;I=np.clip(br*e*(r/(rt))**1.1*3.0,0,.9)*255
    for i in np.nonzero(I>2)[0]: cv2.circle(A,(int(x[i]*16),int(y[i]*16)),int(max(.8,rt[i])*16),int(I[i]),-1,cv2.LINE_AA,4)
    B=np.zeros((H,W),np.uint8)
    for c in s.cards:
        if not c['bol']: continue
        src=c['o'];r_=random.Random(3)
        for b in range(4):
            t0=(math.floor((c['t']+c['bol'])/1.9)-b)*1.9-c['bol'];
            for i in range(12):
                u=c['t']-t0-i*.05;a1,a2,a3=r_.random(),r_.random(),r_.random()
                if u<=0 or u>5: continue
                g=src+np.array([.10*(a1-.5)+.05*math.sin(u*5+i)+.10*u*(a2-.5)-.02,.10+.42*u+.10*u*u,.10*(a3-.5)-.10]);X,Y,Zc=cm.p(mm(g))
                if Zc<200 or not(0<X<W and 0<Y<H) or Z[int(Y),int(X)]<Zc: continue
                R=(.006+.020*a2*a2)*(1+.12*u)*cm.f/Zc*1000;I_=int(200*math.exp(-.06*Zc/1000)*min(1,u*6));ax=(int(R*16*(1+.12*math.sin(u*9+i))),int(R*16*(1-.12*math.sin(u*9+i))));cv2.ellipse(B,(int(X*16),int(Y*16)),ax,0,0,360,I_//3,max(1,int(R*.16)),cv2.LINE_AA,4);cv2.ellipse(B,(int(X*16),int(Y*16)),(int(ax[0]*.72),int(ax[1]*.72)),0,195,275,I_,max(1,int(R*.2)),cv2.LINE_AA,4);cv2.circle(B,(int((X+R*.35)*16),int((Y+R*.4)*16)),int(max(1.,R*.13)*16),I_//2,-1,cv2.LINE_AA,4)
    if A.any(): O+=(cv2.GaussianBlur(A,(0,0),.8).astype(np.float32)/255)[...,None]*np.float32([.85,.95,.88])
    if B.any(): O+=(B.astype(np.float32)/255)[...,None]*np.float32([.75,.72,.5])*.8
    return O
_ant={}
def acaba(O,Z,s,t,d,T,k):
    O=np.maximum(cv2.resize(O,(W,H),interpolation=cv2.INTER_CUBIC),0);Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST).copy();O+=.45*(O-cv2.GaussianBlur(O,(0,0),1.));O=np.maximum(O,0)
    for p,co,r,f in s.glow:
        X,Y,Zc=s.cm.p(mm(p))
        if Zc<300 or not(-200<X<W+200 and -200<Y<H+200): continue
        xi,yi=int(np.clip(X,0,W-1)),int(np.clip(Y,0,H-1));vis=float((Z[max(0,yi-6):yi+7,max(0,xi-6):xi+7]>Zc-900).mean());f=f*vis*math.exp(-.028*Zc/1000)
        if f<.004: continue
        R=max(12.,r*s.cm.f/Zc*1000);q=np.hypot(_rx[::4,::4]-X,_ry[::4,::4]-Y);O+=cv2.resize((np.exp(-(q/R)**2*2)+.35*np.exp(-q/(R*2.2)))[...,None]*np.float32(co[::-1])*f,(W,H))
    for c in sorted(s.cards,key=lambda c:-c['z']): O=compoe(O,Z,s,c,T)
    if s.dof>0:
        f0=s.foco or 3000.;co=np.clip(np.abs(1/np.maximum(Z,100)-1/f0)*f0*s.dof*.40-.13,0,1);co=cv2.GaussianBlur(cv2.resize(co,(270,480),interpolation=cv2.INTER_AREA),(0,0),2.2)
        if co.max()>.05: p=cv2.resize(np.minimum(O,6),(W//2,H//2),interpolation=cv2.INTER_AREA);p=cv2.blur(cv2.blur(p,(9,9)),(7,7));co=cv2.resize(co,(W,H))[...,None];O=O*(1-co)+cv2.resize(p,(W,H))*co
    if s.ag['agua']==1: O=neve(O,Z,s,T)
    if 'antes' in s.p: O=s.p['antes'](O,T,t)
    cm=s.cm;q=_ant.get('c')
    if q is not None and _ant['T']<T<_ant['T']+.03 and t>1/FPS*.5:
        z0=float(np.median(np.minimum(Z[::40,::40],15000)));Pw=np.stack([(_gx-540)*z0/cm.f,(_gy-960)*z0/cm.f,np.full_like(_gx,z0)],-1)@cm.R+cm.o;v=(Pw-q.o)@q.R.T;dx=(540+q.f*v[...,0]/v[...,2]-_gx)*.45;dy=(960+q.f*v[...,1]/v[...,2]-_gy)*.45;mv=float(np.hypot(dx,dy).max())
        if mv>1.6 and not s.p.get('semrastro'):
            dx,dy=[cv2.resize(e.astype(np.float32),(W,H)) for e in(dx,dy)];R=O.copy();n=min(8,3+int(mv/6))
            for j in range(1,n): u=j/(n-1);R+=cv2.remap(O,_rx+dx*u,_ry+dy*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            O=R/n
    _ant.update(c=cm,T=T)
    if s.ag['agua']==1:   # a água entorta de leve a imagem
        a=1.6;O=cv2.remap(O,_rx+a*np.sin(_ry*.011+T*1.7)+.6*a*np.sin(_ry*.027-T*2.3),_ry+a*np.sin(_rx*.010+T*1.3),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    l=np.minimum(cv2.resize(O,(W//4,H//4),interpolation=cv2.INTER_AREA),14);b=np.maximum(l-.60,0);g=.14*cv2.GaussianBlur(b,(0,0),3)+.11*cv2.GaussianBlur(b,(0,0),12)+.09*cv2.GaussianBlur(b,(0,0),40)+.05*cv2.blur(cv2.blur(b,(171,1)),(101,3))*np.float32([1.35,.95,.7]);O=O+cv2.resize(g,(W,H))
    x=O*s.ex*s.p.get('luz',1.);x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=np.power(np.clip(x,0,1),1/2.2)
    z=cv2.blur(cv2.blur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(17,17)),(17,17));x=x+.18*(x-cv2.resize(z,(W,H)));m=x.mean(2,keepdims=True);x=m+(x-m)*1.22;x=x*_vg3;x=x*.985+np.float32([.012,.010,.010])
    cr=s.p.get('cromo',0.)
    if cr>.02: n=int(20*cr)+1;x=np.dstack([np.roll(x[...,0],-n,1),x[...,1],np.roll(x[...,2],n,1)])
    fo=s.p.get('foto',0.)
    if fo: m=x.mean(2,keepdims=True);x=x*(1-.16*fo)+fo*(.16*m*np.float32([.62,.95,1.22])+np.float32([.006,.012,.022]))
    x=x+GR[k%4]*.010;fl=s.p.get('flash',0.);fa=max(0.,s.p.get('fade',0.));x=(x*(1-fl)+fl)*(1-fa);return np.clip(x*255,0,255).astype(np.uint8)
def monta(s,t,d,T,k=0,zera=False,w=RWD,h=RHT):
    prepara(s);C4.usa(s.set);a=dict(s.ag);O,Z=C4.quadro(s.cm,T,s.l,s.d,w=w,h=h,k=k,zera=zera,cone=s.cone,card=silhueta(s),sol=(0,1,0),si=0.,disco=0.,est=s.p.get('est',0.),via=0.,seco=1.,onda=s.p.get('onda',(0,0,1e9)),**a);return acaba(O,Z,s,t,d,T,k)
