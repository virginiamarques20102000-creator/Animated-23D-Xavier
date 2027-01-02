"""cartas.py — personagens desenhados postos na cena com as luzes e a profundidade dela"""
import cv2,numpy as np,math,atores47 as AT
from atores47 import CX
from motor import M
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1.,max(0.,(x-a)/(b-a))))
mm=lambda p:(p[0]*1000,-p[1]*1000,p[2]*1000)
W,H=1080,1920
_cc={}
def desenha(c,ppu):
    """desenha a pose (30 poses por segundo) na nitidez que a tela pede"""
    t=math.floor(c['t']*30+1e-3)/30;w,h,ox,oy=CX[c['fn']];e=float(np.clip(1/max(ppu,1e-3),1.25,6.));e=round(math.log(e)*12)/12;e=math.exp(e)*.96;k=(c['fn'],c.get('ix'),t,round(e,3))
    if k not in _cc:
        
        if len(_cc)>3: [_cc.pop(q) for q in list(_cc)[:2]]
        T=AT.Tela(int(w/e),int(h/e),e,ox/e,oy/e,fil=c.get('fil','#7fd0ff'));M.T=t;getattr(AT,c['fn'])(T,t,**c['kw']);A=T.C[...,3];rg=T.C[...,:3]/np.maximum(A,1e-3)[...,None];q=4;a4=cv2.resize(A,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA);D_=cv2.distanceTransform((a4>.5).astype(np.uint8),cv2.DIST_L2,3)*q*e;r=75.;hh=np.sqrt(np.clip(1-(1-np.minimum(D_/r,1))**2,0,1))*r;hh=cv2.GaussianBlur(hh,(0,0),max(.6,9/(q*e)));nx=-cv2.Sobel(hh,5,1,0)/8/(q*e);ny=-cv2.Sobel(hh,5,0,1)/8/(q*e);n=1/np.sqrt(nx*nx+ny*ny+1);N=cv2.resize(np.dstack([nx*n,ny*n,n]),(A.shape[1],A.shape[0]));_cc[k]=(rg[...,::-1].astype(np.float32)**2.2,A.astype(np.float32),N.astype(np.float32),e,getattr(T,'lan',None))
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
    for ix,c in enumerate(s.gente):
        c['ix']=(ix,s.set,round(s.cm_t0,3));z=max(.25,s.cm.p(mm(c['o']))[2]/1000);c['z']=z;ppu=s.cm.f*c['esc']/(z*1000);c['im']=desenha(c,ppu);c['ex'],c['ey']=base(s,c)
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
def acende(s,c):
    """luz da carta, só onde há desenho; vale para o personagem e para o reflexo dele"""
    X,al,N,e,_=c['im'];o,ex,ey=c['o'],c['ex'],c['ey'];ez=np.cross(ex,ey);cp=np.array([s.cm.o[0]/1000,-s.cm.o[1]/1000,s.cm.o[2]/1000]);ez=ez if ez@(cp-o)>0 else -ez;F=np.float32;ix=np.flatnonzero(al.ravel()>.002);x=X.reshape(-1,3)[ix].astype(F);n=N.reshape(-1,3)[ix].astype(F);n0,n1,n2=n[:,0],n[:,1],n[:,2];fi=np.array(c['fill'] if c['fill'] is not None else s.fill,float);sh=np.zeros_like(x)+F((fi+np.array(s.ag['amb'])*1.5)[::-1]);ES=np.zeros_like(x);bv=np.clip(1-np.clip(n2,0,1),0,1)**F(1.7)
    for p,k,r,dr in s.l:
        k=np.array(k,float)
        if dr==1: L=np.array(p,float)/np.linalg.norm(p);k=k*.62
        else: q=np.array(p,float)-(o+ez*.12);D=np.linalg.norm(q);L=q/D;k=k/(D*D+.12)
        if k.max()<.002: continue
        l=np.array([L@ex,L@ey,L@ez]);a,b,g=[F(v) for v in l];nl=n0*a+n1*b;d=np.clip((nl+n2*g+F(.30))/F(1.30),0,1);d=d*np.sqrt(np.sqrt(d));sh+=d[:,None]*F(np.minimum(k,2.6)[::-1]);bo=bv*np.clip(nl+F(.12),0,1)*F(1.5*c.get('borda',1.))
        if l[2]>-.5: hv=l+np.array([0,0,1.]);hv/=np.linalg.norm(hv);nh=np.clip(n0*F(hv[0])+n1*F(hv[1])+n2*F(hv[2]),0,1);q2=nh*nh;q4=q2*q2;q8=q4*q4;q16=q8*q8;bo=bo+F(.55)*q16*q16*q16*q8*q2+F(.16)*q8*q4*q2
        ES+=bo[:,None]*F(np.minimum(k,3.4)[::-1])
    lum=x.max(1,keepdims=True);azul=np.clip(x[:,:1]-x[:,2:3]*F(1.25)-F(.10),0,1);x=x*sh+ES*(F(.10)+F(.55)*x)*F(c.get('brilho',1.))+x*azul*F(c.get('emi',3.2))+x*np.clip(lum-F(.80),0,1)*F(.35);a=al.ravel()[ix].astype(F)[:,None];m=np.zeros((al.size,4),F);m[ix]=np.concatenate([x*a,a],1);return m.reshape(*al.shape,4)
def compoe2(O,Z,s,c,T,espelho=False):
    X,al,N,e,_=c['im'];w,h=X.shape[1],X.shape[0];_,_,ox,oy=CX[c['fn']];o,ex,ey=c['o'],c['ex'],c['ey'];es=c['esc']/1000
    vi=np.array([1,-1,1]) if espelho else np.ones(3);p=lambda u,v_:s.cm.p(mm((o+ex*(u*e-ox)*es+ey*(v_*e-oy)*es)*vi));Q4=[(0,0),(w,0),(w,h),(0,h)];P4=[p(*q) for q in Q4]
    if min(q[2] for q in P4)<80: return O
    H_=cv2.getPerspectiveTransform(np.float32(Q4),np.float32([q[:2] for q in P4]));x0=int(max(0,min(q[0] for q in P4)-3));x1=int(min(W,max(q[0] for q in P4)+4));y0=int(max(0,min(q[1] for q in P4)-3));y1=int(min(H,max(q[1] for q in P4)+4))
    if x1-x0<2 or y1-y0<2: return O
    A_=np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]])@H_;k=abs(P4[1][0]-P4[0][0])/w+1e-3
    if 'lit' not in c:
        c['lit']=acende(s,c)
        if k<.75: c['lit']=cv2.GaussianBlur(c['lit'],(0,0),.38/k)
    m=cv2.warpPerspective(c['lit'],A_,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);zc=c['z']*1000
    if espelho: O[y0:y1,x0:x1]=m+O[y0:y1,x0:x1]*(1-m[...,3:]);return O
    if abs(P4[1][2]-P4[0][2])>60: iz=cv2.warpPerspective(np.float32([[1/P4[0][2],1/P4[1][2]],[1/P4[3][2],1/P4[2][2]]]),np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]])@cv2.getPerspectiveTransform(np.float32([(0,0),(1,0),(1,1),(0,1)]),np.float32([q[:2] for q in P4])),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);zc=1/np.maximum(iz,1e-7)
    fr=np.clip((Z[y0:y1,x0:x1]-(zc-40))/14+.5,0,1).astype(np.float32);fr=cv2.GaussianBlur(fr,(0,0),.7)[...,None];a=m[...,3:]*fr;C_=m[...,:3]*fr;B=O[y0:y1,x0:x1]
    if c['so']: b=cv2.resize(a[...,0],(max(2,(x1-x0)//4),max(2,(y1-y0)//4)),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),7);B=B*(1-.35*cv2.resize(b,(x1-x0,y1-y0)))[...,None]
    O[y0:y1,x0:x1]=B*(1-a)+C_;Z[y0:y1,x0:x1]=np.where(a[...,0]>.5,zc,Z[y0:y1,x0:x1]);return O
def compoe(O,Z,s,c,T,espelho=False):
    """ilumina a carta com as mesmas luzes da cena, põe a água entre ela e a câmera e encaixa pela profundidade"""
    if not c['lan'] and s.ag['agua']<=.5: return compoe2(O,Z,s,c,T,espelho)
    X,al,N,e,_=c['im'];w,h=X.shape[1],X.shape[0];_,_,ox,oy=CX[c['fn']];o,ex,ey=c['o'],c['ex'],c['ey'];es=c['esc']/1000;cen=o+np.array([0,.0,0]);ez=np.cross(ex,ey);cp=np.array([s.cm.o[0]/1000,-s.cm.o[1]/1000,s.cm.o[2]/1000]);v=cp-cen;ez=ez if ez@v>0 else -ez;ag=s.ag['agua']>.5;ab=np.array(s.ag.get('ab',(0,0,0)));fi=np.array(c['fill'] if c['fill'] is not None else s.fill,float);sh=np.zeros(X.shape,np.float32)+np.float32((fi+np.array(s.ag['amb'])*1.5)[::-1])
    ES=np.zeros(X.shape,np.float32)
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
        sh+=d[...,None]*np.float32(np.minimum(k,2.6)[::-1]);hv=l+np.array([0,0,1.]);hv/=np.linalg.norm(hv);nh=np.clip(N[...,0]*hv[0]+N[...,1]*hv[1]+N[...,2]*hv[2],0,1);nv=np.clip(N[...,2],0,1);sp=(.55*nh**58+.16*nh**14)*(l[2]>-.5);bo=np.clip(1-nv,0,1)**1.7*np.clip(N[...,0]*l[0]+N[...,1]*l[1]+.12,0,1)*1.5;ES+=(sp+bo*c.get('borda',1.))[...,None]*np.float32(np.minimum(k,3.4)[::-1])
    if c['lan']:   # clarão da própria lanterna
        lp=c['im'][4][0];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);dd=np.hypot(xx*e-ox-lp[0],yy*e-oy-lp[1]);nx=(lp[0]-(xx*e-ox))/np.maximum(dd,1);ny=(lp[1]-(yy*e-oy))/np.maximum(dd,1);sh+=(np.clip(N[...,0]*nx+N[...,1]*ny+.45,0,1)*np.exp(-dd/260)*1.15)[...,None]*np.float32([.72,.92,1.])+(np.exp(-(dd/46)**2)*3.)[...,None]
    lum=X.max(2,keepdims=True);azul=np.clip(X[...,0:1]-X[...,2:3]*1.25-.10,0,1);X=X*sh+ES*(.10+.55*X)*c.get('brilho',1.)+X*azul*c.get('emi',3.2)+X*np.clip(lum-.80,0,1)*.35
    vi=np.array([1,-1,1]) if espelho else np.ones(3);p=lambda u,v_:s.cm.p(mm((o+ex*(u*e-ox)*es+ey*(v_*e-oy)*es)*vi));Q4=[(0,0),(w,0),(w,h),(0,h)];P4=[p(*q) for q in Q4]
    if min(q[2] for q in P4)<80: return O
    H_=cv2.getPerspectiveTransform(np.float32(Q4),np.float32([q[:2] for q in P4]));x0=int(max(0,min(q[0] for q in P4)-3));x1=int(min(W,max(q[0] for q in P4)+4));y0=int(max(0,min(q[1] for q in P4)-3));y1=int(min(H,max(q[1] for q in P4)+4))
    if x1-x0<2 or y1-y0<2: return O
    A_=np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]])@H_;m=np.dstack([X*al[...,None],al]).astype(np.float32);k=abs(P4[1][0]-P4[0][0])/w+1e-3
    if k<.75: m=cv2.GaussianBlur(m,(0,0),.38/k)
    m=cv2.warpPerspective(m,A_,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);zc=c['z']*1000
    if abs(P4[1][2]-P4[0][2])>60: iz=cv2.warpPerspective(np.float32([[1/P4[0][2],1/P4[1][2]],[1/P4[3][2],1/P4[2][2]]]),np.float32([[1,0,-x0],[0,1,-y0],[0,0,1]])@cv2.getPerspectiveTransform(np.float32([(0,0),(1,0),(1,1),(0,1)]),np.float32([q[:2] for q in P4])),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);zc=1/np.maximum(iz,1e-7)
    if espelho: O=O.copy();O[y0:y1,x0:x1]=m+O[y0:y1,x0:x1]*(1-m[...,3:]);return O
    fr=np.clip((Z[y0:y1,x0:x1]-(zc-40))/14+.5,0,1).astype(np.float32);fr=cv2.GaussianBlur(fr,(0,0),.7)[...,None];a=m[...,3:]*fr;C_=m[...,:3]*fr
    if ag:
        t=c['z'];E=np.exp(-ab*t)[::-1];ne=np.array(s.ag['ne'])[::-1];pit=float(-s.cm.R[2,1]);C_=C_*np.float32(E)+a*np.float32(ne*(1-E)*(.22+.95*sm(-.55,.95,pit)))
    B=O[y0:y1,x0:x1]
    if c['so']: b=cv2.resize(a[...,0] if a.ndim==3 else a,(max(2,(x1-x0)//4),max(2,(y1-y0)//4)),interpolation=cv2.INTER_AREA);b=cv2.GaussianBlur(b,(0,0),7);B=B*(1-.35*cv2.resize(b,(x1-x0,y1-y0)))[...,None]
    O[y0:y1,x0:x1]=B*(1-a)+C_;Z[y0:y1,x0:x1]=np.where(a[...,0]>.5,zc,Z[y0:y1,x0:x1]);return O
