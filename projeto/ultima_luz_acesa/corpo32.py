"""corpo32.py — corpo desenhado sem peças retas: cada membro é uma forma contínua (músculo, junta, dobra), com contorno, sombra de desenho e luz de borda"""
import sys;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/nv/k29','/tmp/claude-0/s/651813703852/scratchpad/nv/d8']
import numpy as np,numba as nb,math,skia,cv2
from scipy.interpolate import PchipInterpolator,CubicSpline
hx=lambda s:np.array([int(s[i:i+2],16)/255 for i in(1,3,5)],float) if isinstance(s,str) else np.array(s,float)
def curva(P,R,n=None,vivo=.55):
    """cadeia suave por pontos: (x,y) e raio, com a dobra arredondada"""
    P=np.array(P,float);R=np.array(R,float)
    if len(P)==1: P=np.vstack([P,P+[.01,0]]);R=np.repeat(R,2)
    d=np.r_[0,np.cumsum(np.maximum(1e-3,np.linalg.norm(np.diff(P,axis=0),axis=1)))];n=n or int(max(6,min(42,d[-1]/9)));u=np.linspace(0,d[-1],n)
    X=np.stack([PchipInterpolator(d,P[:,i])(u) for i in(0,1)],1) if len(P)>2 else np.stack([np.interp(u,d,P[:,i]) for i in(0,1)],1)
    r=PchipInterpolator(np.linspace(0,d[-1],len(R)),R)(u) if len(R)!=len(P) else (PchipInterpolator(d,R)(u) if len(R)>1 else np.repeat(R,n))
    return np.concatenate([X,r[:,None]],1)
@nb.njit(fastmath=True,cache=True)
def _campo(X0,Y0,h,w,e,C,I,k,S,N):
    m=len(I)-1
    for j in range(h):
        y=(Y0+j)*e
        for i in range(w):
            x=(X0+i)*e;s=1e9;nx=0.;ny=0.
            for q in range(m):
                b=1e9;bx=0.;by=0.
                for a in range(I[q],I[q+1]-1):
                    ax=C[a,0];ay=C[a,1];ux=C[a+1,0]-ax;uy=C[a+1,1]-ay;l=ux*ux+uy*uy+1e-9;t=((x-ax)*ux+(y-ay)*uy)/l;t=min(1.,max(0.,t));r=C[a,2]+(C[a+1,2]-C[a,2])*t;dx=x-ax-ux*t;dy=y-ay-uy*t;d=math.sqrt(dx*dx+dy*dy)-r
                    if d<b: b=d;bx=dx/r;by=dy/r
                g=.5+.5*(s-b)/k;g=min(1.,max(0.,g));nx=nx*(1-g)+bx*g;ny=ny*(1-g)+by*g;s=(s*(1-g)+b*g)-k*g*(1-g) if s<1e8 else b
                if s==b and g>=1.: nx=bx;ny=by
            S[j,i]=s;N[j,i,0]=nx;N[j,i,1]=ny
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
class Tela:
    """folha transparente; e = unidades do boneco por pixel; origem em (ox,oy)"""
    def __init__(s,w,h,e=1.,ox=0.,oy=0.,luz=(-.50,-.62,.60),fil='#8fc4ff',filv=(.86,-.30),fila=.75): s.C=np.zeros((h,w,4),np.float32);s.e=e;s.ox,s.oy=ox,oy;s.w,s.h=w,h;L=np.array(luz);s.L=L/np.linalg.norm(L);s.fil=hx(fil);s.filv=filv;s.fila=fila
    def campo(s,cad,k,folga=16):
        cad=[c if isinstance(c,np.ndarray) else curva(*c) for c in cad];A=np.concatenate(cad);I=np.r_[0,np.cumsum([len(c) for c in cad])];A=A+np.array([s.ox*s.e,s.oy*s.e,0]);r=A[:,2]+folga
        x0,x1=int(max(0,(A[:,0]-r).min()/s.e)),int(min(s.w,(A[:,0]+r).max()/s.e+2));y0,y1=int(max(0,(A[:,1]-r).min()/s.e)),int(min(s.h,(A[:,1]+r).max()/s.e+2))
        if x1<=x0 or y1<=y0: return None
        S=np.zeros((y1-y0,x1-x0));N=np.zeros(S.shape+(2,));_campo(x0,y0,y1-y0,x1-x0,s.e,A,I,float(k),S,N);return x0,y0,S,N
    def poe(s,x0,y0,rgb,a):
        h,w=a.shape;D=s.C[y0:y0+h,x0:x0+w];a=a[...,None].astype(np.float32);D[...,:3]=D[...,:3]*(1-a)+rgb*a;D[...,3:]=D[...,3:]*(1-a)+a
    def peca(s,cad,A,S=None,k=14.,linha=5.5,brilho=.0,pad=None,recorte=None,macio=.13,E=None,vol=1.,tinta='#0a0610',funde=None):
        r=s.campo(cad,k)
        if r is None: return None
        x0,y0,D,N=r;N=cv2.GaussianBlur(N,(0,0),max(.6,min(7.,5.5/s.e)),borderType=cv2.BORDER_REPLICATE);A=hx(A);S=hx(S) if S is not None else A*np.array([.50,.42,.56]);E=hx(E) if E is not None else S*np.array([.55,.5,.66]);aa=s.e*.75;m2=np.clip((N**2).sum(-1),0,.985);z=np.sqrt(1-m2)
        l=(N[...,0]*s.L[0]+N[...,1]*s.L[1])*vol+z*s.L[2];b=np.broadcast_to(A,D.shape+(3,)).copy();sb=np.broadcast_to(S,D.shape+(3,)).copy();eb=np.broadcast_to(E,D.shape+(3,)).copy()
        if pad is not None:
            Y,X=np.mgrid[y0:y0+D.shape[0],x0:x0+D.shape[1]].astype(float)*s.e;q=pad(X-s.ox*s.e,Y-s.oy*s.e,N)   # (cor, máscara)
            for cor,ms in q: ms=ms[...,None];cor=hx(cor);b=b*(1-ms)+cor*ms;sb=sb*(1-ms)+cor*np.array([.46,.38,.54])*ms;eb=eb*(1-ms)+cor*np.array([.24,.18,.34])*ms
        c=eb+(sb-eb)*ss(-.42,-.42+macio*2.4,l)[...,None];c=c+(b-c)*ss(.20-macio,.20+macio,l)[...,None];c=c*(1+.10*ss(.55,.98,l)[...,None])+.05*ss(.62,.98,l)[...,None]
        if brilho: c=c+brilho*(ss(.90,.985,(N[...,0]*-.42+N[...,1]*-.56+z*.71))[...,None])*np.array([.86,.95,1.])
        f=ss(.60,.86,N[...,0]*s.filv[0]+N[...,1]*s.filv[1])*ss(-linha-2.6,-linha-5.5,D)*s.fila;c=c*(1-f[...,None]*.8)+s.fil*(f*.8)[...,None]
        a=np.clip(.5-(D-linha*.5)/(2*aa),0,1);t=np.clip(.5+(D+linha*.5)/(2*aa),0,1)[...,None] if linha else 0.;c=c*(1-t)+hx(tinta)*t
        if not linha: a=np.clip(.5-D/(2*aa),0,1)
        if recorte is not None: q=s.campo(recorte[0],recorte[1]);R=np.full((s.h,s.w),50.);R[q[1]:q[1]+q[2].shape[0],q[0]:q[0]+q[2].shape[1]]=q[2];a=a*np.clip(.5-(R[y0:y0+a.shape[0],x0:x0+a.shape[1]]+1)/(2*aa),0,1)
        if funde is not None:   # nasce de dentro de outra forma: ali o contorno some
            q=s.campo(funde[0],funde[1]);R=np.full((s.h,s.w),50.);R[q[1]:q[1]+q[2].shape[0],q[0]:q[0]+q[2].shape[1]]=q[2];Y,X=np.mgrid[y0:y0+a.shape[0],x0:x0+a.shape[1]]*s.e;d=np.hypot(X-s.ox*s.e-funde[2][0],Y-s.oy*s.e-funde[2][1]);a=a*(1-(1-ss(funde[3],funde[4],d))*ss(3.,-5.,R[y0:y0+a.shape[0],x0:x0+a.shape[1]]))
        s.poe(x0,y0,np.clip(c,0,1).astype(np.float32),a);return r
    def risco(s,P,cor,e=5.,a=1.):
        """linha de desenho com pontas finas"""
        P=np.array(P,float);r=s.campo([curva(P,[e*.12,e*.5,e*.42,e*.10],n=16)],2.,4)
        if r: s.poe(r[0],r[1],hx(cor).astype(np.float32),np.clip(.5-r[2]/(1.5*s.e),0,1)*a)
    def chapa(s,P,cor,a=1.,borra=0.,linha=0.):
        """forma livre fechada (curva), cor lisa"""
        import tinta;sf=skia.Surface(s.w,s.h);c=sf.getCanvas();c.clear(0);c.scale(1/s.e,1/s.e);c.translate(s.ox*s.e,s.oy*s.e);p=tinta.cur([tuple(map(float,q)) for q in P]) if not isinstance(P,skia.Path) else P;c.drawPath(p,tinta.tin(cor,blur=borra))
        if linha: c.drawPath(p,tinta.tin('#0a0610',linha))
        s.junta(sf,a)
    def junta(s,sf,a=1.):
        q=sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kUnpremul_AlphaType) if hasattr(skia,'kUnpremul_AlphaType') else sf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType);s.poe(0,0,q[...,:3].astype(np.float32)/255,q[...,3].astype(np.float32)/255*a)
    def pinta(s,fn,a=1.):
        sf=skia.Surface(s.w,s.h);c=sf.getCanvas();c.clear(0);c.scale(1/s.e,1/s.e);c.translate(s.ox*s.e,s.oy*s.e);fn(c);s.junta(sf,a)
# ---------- anatomia (raio ao longo do osso; o músculo é uma segunda cadeia deslocada para o lado)
un=lambda v:np.array(v,float)/(np.linalg.norm(v)+1e-6);pr=lambda v:np.array([-v[1],v[0]])
def braco(o,c,m,g=1.,fino=1.,lado=1):
    """ombro, cotovelo, pulso"""
    o,c,m=[np.array(p,float) for p in(o,c,m)];a,b=c-o,m-c;f=fino*g;na=pr(un(a))*lado;nb_=pr(un(b))*lado;j=c+(un(o-c)+un(m-c))*9*g
    return [curva([o,o+a*.30,o+a*.68,j,c+b*.30,c+b*.70,m],[60*f,57*f,48*f,42*f,45*f,34*f,27*f],40),curva([o+a*.24-na*9*f,o+a*.46-na*13*f,o+a*.70-na*7*f],[40*f,46*f,34*f]),curva([c+b*.06+nb_*7*f,c+b*.24+nb_*11*f,c+b*.52+nb_*4*f],[34*f,39*f,29*f])]
def perna(q,j,t,g=1.,fino=1.,lado=1,atras=0.):
    """quadril, joelho, tornozelo; atras = para onde vai a panturrilha na tela"""
    q,j,t=[np.array(p,float) for p in(q,j,t)];a,b=j-q,t-j;f=fino*g;n=pr(un(b));na=pr(un(a))*lado
    return [curva([q,q+a*.30,q+a*.72,j,j+b*.30,j+b*.72,t],[92*f,86*f,66*f,54*f,56*f,41*f,33*f],44),curva([q+a*.16+na*12*f,q+a*.42+na*13*f,q+a*.70+na*6*f],[74*f,72*f,56*f]),curva([j+b*.08+n*atras*10,j+b*.27+n*atras*17,j+b*.55+n*atras*8],[44*f,53*f,37*f]),curva([j-un(a)*4*g,j+un(b)*14*g],[50*f,47*f])]
def mao(T,p,d,g,A,S,lado=1,pose='solta',aneis=False,velha=0.,ap=0.):
    """mão com palma, polegar e dedos de três juntas; d = direção do antebraço para os dedos; lado = lado do polegar"""
    p=np.array(p,float);d=un(d);n=pr(d)*lado;w=lambda x,y:p+n*x*g+d*y*g
    F={'solta':([(-24,58,-4,60,12),(-8,65,-1,70,14),(9,63,3,66,17),(24,55,8,52,20)],(24,34,20)),'aberta':([(-26,58,-20,64,4),(-9,66,-7,74,2),(9,65,6,70,-2),(25,56,20,54,-6)],(46,58,14)),'garra':([(-26,58,-30,112,30),(-9,66,-11,128,24),(9,65,9,122,-22),(25,56,30,98,-30)],(60,86,30)),'aponta':([(-25,58,-3,70,3),(-8,62,2,30,150),(9,60,4,28,150),(24,54,6,24,150)],(18,30,55))}[pose if pose in('solta','aberta','aponta','garra') else 'solta']
    dd=[]
    for i,(x,y,ang,l,dob) in enumerate(F[0]):
        if pose=='aponta' and i: q=[w(x,y-16),w(x-1,y+13),w(x-5,y+17),w(x-9,y-3)];r=[14.5,14,13,12]
        else:
            a=math.radians(ang);P=[w(x*.86,y-26),w(x,y)];e=(x,y)
            for k,(fr,s_) in enumerate(((.44,.35),(.32,1.),(.24,1.7))): b=a-math.radians(dob)*s_*(1 if pose!='solta' else .8);e=(e[0]+math.sin(b)*l*fr,e[1]+math.cos(b)*l*fr);P.append(w(*e))
            q=P;r=[15,14.2,12.9-velha*1.2,11.8,9.4] if pose!='garra' else [15,13.6,12.6,9.6,6.2]
        dd.append(curva(q,np.array(r)*g*(.92 if i==3 else 1.),18))
    a=math.radians(-F[1][0]-14);u=lambda z:np.array([math.sin(z),math.cos(z)]);b0=np.array([-18.,14.]);b1=b0+u(a-.15)*F[1][1]*.62;b2=b1+u(a*.75)*24;b3=b2+u(a*.45+math.radians(F[1][2])*.5)*21;pol_=curva([w(*b0),w(*b1),w(*b2),w(*b3)],np.array([21,16.5,14,10.6])*g,18)
    palma=[curva([w(0,-16),w(1,6),w(2,34),w(1,54)],np.array([25,28,31,27])*g),curva([w(-15,26),w(-17,50)],np.array([21,18])*g),curva([w(16,24),w(17,48)],np.array([20,17.5])*g)]
    T.peca(palma+dd+[pol_],A,S,k=7*g,linha=5.2*g**.5)
    # linhas entre os dedos, juntas e unhas, por cima da forma única
    ln=hx(S)*.55
    for q0,q1 in zip(dd,dd[1:]):
        if pose=='solta': m0=(q0[5:15,:2]+q1[5:15,:2])/2;T.risco([m0[0],m0[3],m0[6],m0[9]],'#1a0c10',5.0*g)
    for i,q in enumerate(dd):
        if pose=='aponta' and i: T.risco([q[4,:2]-n*10*g,q[6,:2],q[4,:2]+n*10*g],ln,3.4*g);continue
        for z in(9,13): t=un(q[z+1,:2]-q[z-1,:2]);m=pr(t);T.risco([q[z,:2]-m*7*g,q[z,:2]+t*1.6*g,q[z,:2]+m*7*g],ln,(2.8+1.2*velha)*g,.75)
        if pose=='garra':
            t=un(q[-1,:2]-q[-4,:2]);m=pr(t);c=q[-1,:2];T.peca([curva([c-t*9*g,c+t*8*g,c+t*30*g],[6.4*g,5.6*g,1.2*g])],'#4a4a3a','#14140f',k=2,linha=3.4*g,brilho=.4)
        else: t=un(q[-1,:2]-q[-3,:2]);m=pr(t);c=q[-1,:2]+t*1.*g;T.peca([curva([c-t*5*g,c+t*4*g],[6.1*g,5.6*g])],np.clip(hx(A)*1.15+.10,0,1),hx(A)*.9,k=2,linha=0)
    t=un(pol_[-1,:2]-pol_[-3,:2]);c=pol_[-1,:2];T.peca([curva([c-t*5*g,c+t*4*g],[6.9*g,6.*g])],np.clip(hx(A)*1.15+.10,0,1),hx(A)*.9,k=2,linha=0);z=11;m=pr(un(pol_[z+1,:2]-pol_[z-1,:2]));T.risco([pol_[z,:2]-m*8*g,pol_[z,:2],pol_[z,:2]+m*8*g],ln,3*g,.8)
    [T.risco([w(x*.75,28),w(x*.86,42),w(x*.95,55)],ln,(2.6+1.6*velha)*g,.55+.3*velha) for x in(-20,-4,11,24)]
    if velha: [T.risco(P,hx(A)*np.array([.62,.6,.86]),4.2*g,.65) for P in([w(-8,2),w(-3,18),w(-9,34)],[w(10,6),w(5,20),w(13,36)])]
    if aneis: q=dd[2];t=un(q[7,:2]-q[6,:2]);m=pr(t);T.peca([curva([q[6,:2]-m*13*g,q[6,:2]+t*2.5*g,q[6,:2]+m*13*g],[4.4*g]*3)],'#f2c14a','#9a5f18',k=2,linha=3.2*g,brilho=.7);T.peca([curva([q[6,:2]+t*1*g],[7.6*g])],'#d8203a','#6a0a1c',k=2,linha=3*g,brilho=.9)
def punho(T,p,d,eixo,g,A,S,meio,lado=1,velha=0.):
    """mão fechada segurando um cabo: palma atrás, objeto (meio) e dedos por cima"""
    p=np.array(p,float);d=un(d);e=un(eixo);e=e if e@pr(d)*lado<0 else e;o=p+d*40*g;tr=d;T.peca([curva([p-d*12*g,p+d*14*g,o],np.array([26,30,33])*g),curva([o-e*20*g,o+e*20*g],[31*g,29*g])],A,S,k=10*g,linha=5.2*g**.5)
    meio(o);D=[]
    for i,z in enumerate((31,11,-9,-28)): l=(1.,1.06,1.,.88)[i];q=[o+e*z*g-tr*27*g,o+e*(z+1)*g-tr*6*g,o+e*(z+1)*g+tr*17*g*l,o+e*(z-2)*g+tr*29*g*l];D.append(curva(q,np.array([14.6,14.4,13.2,11.2])*g,16))
    T.peca([curva([p-d*8*g,p+d*13*g],[25*g,29*g]),curva([o+e*24*g-tr*30*g,o-e*22*g-tr*30*g],[20*g,18*g])]+D,A,S,k=6*g,linha=5.2*g**.5);ln=hx(S)*.55
    for a,b in zip(D,D[1:]): m=(a[3:,:2]+b[3:,:2])/2;T.risco([m[0],m[4],m[8],m[-1]],'#1a0c10',5*g)
    for q in D: T.risco([q[8,:2]-e*8*g,q[8,:2]+tr*2*g,q[8,:2]+e*8*g],ln,3*g,.8)
    q=curva([p+d*6*g+e*17*g,o-tr*14*g+e*44*g,o+tr*6*g+e*50*g,o+tr*20*g+e*44*g],np.array([19,15.5,13.4,10.4])*g,16);T.peca([q],A,S,k=4,linha=5*g**.5);t=un(q[-1,:2]-q[-3,:2]);c=q[-1,:2];T.peca([curva([c-t*5*g,c+t*3*g],[6.4*g,5.6*g])],np.clip(hx(A)*1.15+.10,0,1),hx(A)*.9,k=2,linha=0)
