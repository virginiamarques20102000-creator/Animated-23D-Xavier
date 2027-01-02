"""motor.py — 2.5D com luz adiada: cada quadro é pintado duas vezes (cor e profundidade); luz, sombra, neblina e foco saem da profundidade"""
import sys;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/k29','/tmp/claude-0/s/651813703852/scratchpad/d8']
import skia,math,random,numpy as np,cv2,numba as nb
import tinta,gente,fundo,palco
from tinta import W,H,C,mistura,pol,cur,oval,tubo,sm,noi
from palco import capsula
_mi=mistura
def mistura(a,b,k): return _mi(a,b,min(1.,max(0.,k)))
for _m in(tinta,gente,fundo,palco): _m.mistura=mistura
cv2.setNumThreads(1);import os;S2=float(os.environ.get('S2','1.3333334'));WW,HH=int(round(W*S2)),int(round(H*S2));B='/tmp/claude-0/s/651813703852/scratchpad/';F0=1150.;ZM=9000.;KP=skia.BlendMode.kPlus
class M: fil='#7a9aff';T=0.;sol=None;corte=None;lado=1;golpe=0.;aux=False;z=1000.;lift=0.;esc=1.;emi=[]
_tin=tinta.tin
def tin(cor=None,esp=0,canto=0,blur=0,a=1.,mode=None,ponta=True): return _tin(cor,esp,canto,blur,0. if M.aux else a,mode,ponta)
def _az(z,gx=.5,gy=.5): return skia.Color4f(min(1,max(0,z/ZM)),gx,gy,1)
TEX={}
def tex(nome):
    if nome not in TEX: im=cv2.imread(B+f'k29/t/{nome}.png',-1);TEX[nome]=skia.Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGBA if im.shape[2]==3 else cv2.COLOR_BGRA2RGBA).copy(),skia.kRGBA_8888_ColorType)
    return TEX[nome]
SAM=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
TINTA='#0a0610'
def forma(c,p,cor,som=(),borda=None,esp=4,canto=9,tx=None,dom=.24,ta=.55,plano=False):
    """2D: cor chapada, sombra recortada, filete de luz e contorno preto grosso"""
    if canto:
        q=skia.Path();_tin(canto=canto).getFillPath(p,q);p=q if not q.isEmpty() else p
    if M.aux:
        M.lift+=.4;a=skia.Paint(AntiAlias=True);a.setColor4f(_az(M.z-M.lift*M.esc));c.drawPath(p,a)
        if borda: a.setStyle(skia.Paint.kStroke_Style);a.setStrokeWidth(max(5.,esp*1.9));c.drawPath(p,a)
        return
    b=p.getBounds();m=min(b.width(),b.height())
    if borda: c.drawPath(p,_tin(TINTA,max(5.,esp*1.9)))
    px=m*F0*M.esc/max(60.,M.z);fi=borda and m>46 and px>15
    c.drawPath(p,_tin(cor))
    if not som and not fi: return
    c.save();c.clipPath(p,skia.ClipOp.kIntersect,True)
    for k in som: c.drawPath(k[0],_tin(k[1],canto=k[2] if len(k)>2 else 12,a=.92*(k[3] if len(k)>3 else 1.)))
    if fi:
        d=min(13.,m*.055);q=skia.Path(p);q.offset(d,d*.8);c.clipPath(q,skia.ClipOp.kDifference,True);c.drawPaint(_tin(mistura(cor,'#ffe9d0',.38),a=.85))
        if m>84 and px>26: c.restore();c.save();c.clipPath(p,skia.ClipOp.kIntersect,True);q.offset(-2.1*d,-d*1.1);c.clipPath(q,skia.ClipOp.kDifference,True);c.drawPaint(_tin(mistura(cor,M.fil,.78),a=.92))
    c.restore()
def macio(c,p,cor,a=.8,bl=.16,vol=.5):
    if not M.aux: c.drawPath(p,_tin(cor,a=a*.62))
def traco(c,P,cor,e=6,reta=False):
    if not M.aux and sum(abs(P[i][0]-P[i-1][0])+abs(P[i][1]-P[i-1][1]) for i in range(1,len(P)))>1.: _traco(c,P,cor,e,reta)
_traco=tinta.traco
def _nd(c,*a,**k): c.save()
def rad(c,x,y,r,cor,a=1.,mode=KP,ex=1.):
    if not M.aux: _rad(c,x,y,r,cor,a,mode,ex)
_rad=tinta.rad
def dedo(c,P,w,cor,som,unha=None):
    k=cat(P,9);forma(c,pol(tubo(k,[w,w*1.04,w*.92,w*.60])),cor,[(pol(tubo(k+[w*.44,w*.16],[w*.42]*3)),som)],1,3,w*.4,'pele',.34,.4)
    if unha: x,y=k[-1];u=k[-1]-k[-3];u/=np.linalg.norm(u);c.save();c.translate(x-u[0]*8,y-u[1]*8);c.rotate(math.degrees(math.atan2(u[1],u[0])));c.drawPath(oval(0,0,10,w*.24),tin(unha));c.restore()
def cat(Q,n=9):
    m=skia.PathMeasure(cur([tuple(map(float,q)) for q in Q],False),False);l=m.getLength();R=[m.getPosTan(l*i/(n-1))[0] for i in range(n)];return np.array([(r.x(),r.y()) for r in R])
for m in(gente,palco): m.grupo=_nd;m.fecha=lambda c:c.restore()
for m in(tinta,gente,fundo,palco):
    for n,f in dict(tin=tin,forma=forma,traco=traco,rad=rad,dedo=dedo).items(): hasattr(m,n) and setattr(m,n,f)
nada=lambda *a,**k:None
def emite(c,fn,cx=None):
    """guarda um brilho para depois da luz, na posição em que o canvas está agora"""
    if not M.aux: M.emi.append((c.getTotalMatrix(),fn,min(8700.,M.z-M.lift*M.esc),cx))
def pelos(c,R,D,cor,w=3.,t=0.,vento=0.,curva=.35,a=1.,s=0):
    """tufos pontudos desenhados, cor chapada"""
    if M.aux or len(R)==0: return
    R=R[::4];D=D[::4]*1.12;n=len(R);f=np.sin(t*2.1+R[:,0]*.021+R[:,1]*.013+s);N=np.stack([-D[:,1],D[:,0]],1);L=np.linalg.norm(D,axis=1)[:,None]+1e-6;l=np.minimum(w*3.1,L*.36);k=(f*.10+vento+curva*.3)[:,None];u=N/L*l;m=R+D*.5+N*k*.6;e=R+D+N*k;p=skia.Path()
    for (x,y),(g,h),(i,j),(q,r) in zip(R.tolist(),u.tolist(),m.tolist(),e.tolist()): p.moveTo(x-g,y-h);p.quadTo(i-g*.6,j-h*.6,q,r);p.quadTo(i+g*.6,j+h*.6,x+g,y+h);p.close()
    c.drawPath(p,_tin(cor,a=min(1.,a*1.1)))
_pc={}
def franja(ch,p,n,l,ang=90.,var=35.,dentro=0.,s=0):
    """raízes ao longo de um caminho (com cache por chave)"""
    if ch in _pc: return _pc[ch]
    r=np.random.default_rng(s);m=skia.PathMeasure(p,False);L=m.getLength();R=np.zeros((n,2));D=np.zeros((n,2))
    for i in range(n): q=m.getPosTan(L*r.random())[0];R[i]=q.x()+r.normal(0,1+dentro),q.y()+r.normal(0,1+dentro);g=math.radians(ang+r.normal(0,var));D[i]=np.array([math.cos(g),math.sin(g)])*l*r.uniform(.5,1.2)
    _pc[ch]=(R,D);return _pc[ch]
# ---------------- câmera 3D
class Cam3:
    def __init__(s,x,y,z,yaw=0.,pit=0.,rol=0.,f=F0,foco=None,dof=1.):
        a,b=math.radians(-yaw),math.radians(-pit);ca,sa,cb,sb=math.cos(a),math.sin(a),math.cos(b),math.sin(b);s.o=np.array([x,y,z],float);s.R=np.array([[ca,0,-sa],[sa*sb,cb,ca*sb],[sa*cb,-sb,ca*cb]]);g=math.radians(rol);s.R=np.array([[math.cos(g),-math.sin(g),0],[math.sin(g),math.cos(g),0],[0,0,1]])@s.R;s.f=f;s.foco=foco;s.dof=dof;s.rol=rol
    def v(s,P): return s.R@(np.array(P,float)-s.o)
    def p(s,P): X,Y,Z=s.v(P);Z=max(Z,20.);return 540+s.f*X/Z,960+s.f*Y/Z,Z
def cam(t,a,b,d,vai=.45,vel=3.5,mao=1.,trem=0.,**k):
    """a,b=(x,y,z,yaw,pit,rol,f): arranca, freia e segue; câmera na mão"""
    e=vai*(1-math.exp(-vel*t))+(1-vai)*t/max(d,.01);a=list(a)+[0,0,0,F0][len(a)-3:];b=list(b)+[0,0,0,F0][len(b)-3:];v=[u+(w-u)*e for u,w in zip(a,b)];n=lambda s,q:noi(t*q,s)
    v[0]+=9*mao*n(1,1.4)+42*trem*n(9,17);v[1]+=9*mao*n(4,1.2)+42*trem*n(12,19);v[3]+=.45*mao*n(2,1.1)+1.6*trem*n(15,16);v[4]+=.40*mao*n(3,1.3)+1.6*trem*n(18,18);v[5]+=.5*mao*n(6,.8)+2.2*trem*n(21,14);
    if M.corte:
        i,o=M.corte;g=lambda u:math.exp(-u*9.5)*math.cos(u*15);en=g(t);sa=max(0,(t-(d-.13))/.13)**2.2;mv=dict(esq=(-30,0,0,1),dir=(30,0,0,1),cima=(0,-24,0,1),baixo=(0,20,0,1),zoom=(0,0,0,.52),abre=(0,0,0,1.55),gira=(0,0,-34,.80),seco=(0,0,0,1.10));a,b=mv[i],mv[o]
        v[3]+=a[0]*en-b[0]*.8*sa;v[4]+=a[1]*en-b[1]*.8*sa;v[5]+=a[2]*en-b[2]*.7*sa;v[6]*=(1+(a[3]-1)*en)*(1+(1/b[3]-1)*.6*sa)
        s=M.lado;w=t/max(d,.01);ar=95*s*(w-.5);v[0]+=ar;v[3]-=math.degrees(math.atan2(ar,1500));v[5]+=s*3.2*(w-.35);v[6]*=1+.085*w+M.golpe;v[4]+=1.2*noi(t*2.2,31);v[3]+=1.*noi(t*1.9,33)
    return Cam3(*v,**k)
LARG=dict(pessoa=560,costas=460,poste=640)
class Q:
    """quadro em construção"""
    def __init__(s,cm): s.cam=cm;s.luz=[];s.fx=[];s.amb=(.09,.11,.19);s.neb=('#060a18',7800.);s.rim=(.16,.24,.42);s.expo=1.25;s.c=None;s.tela=[];s.ceu=0.;s.molha=.0;s.teto=0.
    def plano(s,tx,O,U,V,w,h,esc=1.,cor=None,a=1.):
        """retângulo no espaço: canto O, eixos unitários U,V, tamanho w×h; textura repetida"""
        c=s.c;cm=s.cam;o=cm.v(O);u=cm.R@np.array(U,float);v=cm.R@np.array(V,float);f=cm.f;P=[(0,0),(w,0),(w,h),(0,h)];zf=lambda p:o[2]+u[2]*p[0]+v[2]*p[1];R_=[]
        for i in range(4):
            A,B_=P[i],P[(i+1)%4];za,zb=zf(A),zf(B_)
            if za>70: R_.append(A)
            if (za>70)!=(zb>70): t=(70-za)/(zb-za);R_.append((A[0]+(B_[0]-A[0])*t,A[1]+(B_[1]-A[1])*t))
        if len(R_)<3: return
        r=pol(R_);q=[[f*k[0]+540*k[2],f*k[1]+960*k[2],k[2]] for k in(u,v,o)];mt=skia.Matrix.MakeAll(q[0][0],q[1][0],q[2][0],q[0][1],q[1][1],q[2][1],q[0][2],q[1][2],q[2][2]);r.transform(mt);c.save()
        if M.aux:
            n=np.cross(u,v);n=n/np.linalg.norm(n);n=-n if n@(o+u*w/2+v*h/2)>0 else n;g=np.array([u[2],v[2]]);l=np.linalg.norm(g);gx,gy=.5+.5*n[0],.5+.5*n[1]
            if l<.02: p=skia.Paint();p.setColor4f(_az(o[2]+u[2]*w/2+v[2]*h/2,gx,gy))
            else:
                g=g/l;z=[o[2]+u[2]*x+v[2]*y for x,y in((0,0),(w,0),(0,h),(w,h))];z0,z1=max(0,min(z)),min(ZM,max(z));k=lambda zz:tuple(float(i) for i in g*(zz-o[2])/l);cr=lambda zz:skia.Color(int(255*min(1,max(0,zz/ZM))),int(255*gx+.5),int(255*gy+.5));p=skia.Paint(Shader=skia.GradientShader.MakeLinear([k(z0),k(z1)],[cr(z0),cr(z1)],localMatrix=mt))
            c.drawPath(r,p)
        else:
            if tx: im=tex(tx);p=skia.Paint(Shader=im.makeShader(skia.TileMode.kRepeat,skia.TileMode.kRepeat,SAM,skia.Matrix.Concat(mt,skia.Matrix.Scale(esc,esc))));c.drawPath(r,p)
            if cor: c.drawPath(r,_tin(cor,a=a))
        c.restore()
    def bb(s,x,y,z,e,fn,/,rot=0.,ex=1.,**k):
        """figura de pé no espaço, virada para a câmera"""
        X,Y,Z=s.cam.p((x,y,z))
        if s.cam.v((x,y,z))[2]<45: return
        g=s.cam.f/Z*e;c=s.c
        lw=LARG.get(fn.__name__) or (k['w']/2+90 if 'w' in k else 0)
        if lw and (X+lw*g<-20 or X-lw*g>W+20 or Y-360*g>H and fn.__name__!='predio'): return
        M.z=Z;M.lift=0.;M.esc=e;c.save();c.translate(X,Y);c.rotate(s.cam.rol+rot);c.scale(g*ex,g);fn(c,**k);c.restore()
    def lz(s,P,cor,i,R,sombra=False,alvo=None,cone=0.):
        v=s.cam.v(P);k=[int(cor[j:j+2],16)/255 for j in(1,3,5)];d=np.zeros(3)
        if alvo is not None: d=s.cam.v(alvo)-v;d=d/np.linalg.norm(d)
        s.luz.append([*v,k[0]*i,k[1]*i,k[2]*i,R,float(sombra),*d,cone])
@nb.njit(fastmath=True,cache=True)
def ilumina(D,G,Bz,bx,by,ao,LZ,f,amb,rim,out,sp):
    h,w=D.shape
    for y in range(1,h-1):
        for x in range(1,w-1):
            z=D[y,x];X=(x*2.-540)*z/f;Y=(y*2.-960)*z/f;gx=G[y,x]*2-1;gy=Bz[y,x]*2-1
            if gx*gx+gy*gy>.0009: nx,ny=gx,gy;nz=-math.sqrt(max(0.,1-nx*nx-ny*ny));fig=0.
            elif True: nx=0.;ny=0.;nz=-1.;fig=0.
            else:
                k=f/(4*z);nx=(D[y,x+1]-D[y,x-1])*k;ny=(D[y+1,x]-D[y-1,x])*k;q=nx*nx+ny*ny;fig=1.
                if q>60: nx=0.;ny=0.
                elif q>6.: q=math.sqrt(6./q);nx*=q;ny*=q
                nz=-1.
            nx+=bx[y,x];ny+=by[y,x];q=1/math.sqrt(nx*nx+ny*ny+nz*nz);nx*=q;ny*=q;nz*=q;vl=1/math.sqrt(X*X+Y*Y+z*z);vx=-X*vl;vy=-Y*vl;vz=-z*vl;A=ao[y,x];r=amb[0]*A;g=amb[1]*A;b=amb[2]*A;sr=0.;sg=0.;sb=0.;fr=1-max(0.,nx*vx+ny*vy+nz*vz);fr=fr*fr*fr*fig*(.55-.45*ny);r+=rim[0]*fr;g+=rim[1]*fr;b+=rim[2]*fr
            for i in range(LZ.shape[0]):
                lx=LZ[i,0]-X;ly=LZ[i,1]-Y;lz=LZ[i,2]-z;d=math.sqrt(lx*lx+ly*ly+lz*lz)+1e-3
                if d>LZ[i,6]: continue
                lx/=d;ly/=d;lz/=d;a=1-(d/LZ[i,6])**2;a=a*a/(.25+2.2*(d/LZ[i,6])**1.5)
                if LZ[i,11]>0:
                    cs=-(lx*LZ[i,8]+ly*LZ[i,9]+lz*LZ[i,10]);e=(cs-LZ[i,11])/(1-LZ[i,11])
                    if e<=0: continue
                    a*=min(1.,e*2.2)*(.75+.5*e)
                nl=nx*lx+ny*ly+nz*lz;df=max(0.,(nl+.18)/1.18)
                if df<=0: continue
                if LZ[i,7]>0:
                    j=((x*7+y*13)%9)/9.;oc=0.
                    for s in range(1,15):
                        u=(s+j)/15.;u=u*u*.96;px=X+lx*d*u;py=Y+ly*d*u;pz=z+lz*d*u
                        if pz<30: break
                        ix=int((px*f/pz+540)*.5);iy=int((py*f/pz+960)*.5)
                        if ix<0 or iy<0 or ix>=w or iy>=h: break
                        e=pz-D[iy,ix]
                        if e>28 and e<520: oc=1.;break
                    a*=1-.86*oc
                r+=LZ[i,3]*a*df;g+=LZ[i,4]*a*df;b+=LZ[i,5]*a*df;hx=lx+vx;hy=ly+vy;hz=lz+vz;q=1/math.sqrt(hx*hx+hy*hy+hz*hz);k=max(0.,(nx*hx+ny*hy+nz*hz)*q);k=k**22*a*(.10+.42*fig);sr+=LZ[i,3]*k;sg+=LZ[i,4]*k;sb+=LZ[i,5]*k
            out[y,x,0]=b;out[y,x,1]=g;out[y,x,2]=r;sp[y,x,0]=sb;sp[y,x,1]=sg;sp[y,x,2]=sr
INFO=skia.ImageInfo.Make(W//2,H//2,skia.kRGBA_F32_ColorType,skia.kPremul_AlphaType);_vg=np.fromfunction(lambda y,x:1-.62*np.clip((((x-540)/760)**2+((y-930)/1180)**2)-.18,0,1),(H,W)).astype(np.float32);_vg=cv2.resize(_vg,(WW,HH))[...,None]
RUI=[np.random.default_rng(i).normal(0,1,(H//2,W//2)).astype(np.float32) for i in range(5)]
LUTA=((np.arange(256)/255.)**1.25*1.12).astype(np.float32)
@nb.njit(fastmath=True,cache=True)
def compoe(A,o,fz,ms,b,nc,hz,lut,nu,hn,out):
    for y in range(A.shape[0]):
        for x in range(A.shape[1]):
            f=fz[y,x];s=ms[y,x]
            for k in range(3): v=lut[A[y,x,k]]*o[y,x,k]*(1-f)+nc[k]*1.2*f;out[y,x,k]=v*(1-s)+(nc[k]*.62*(1-b[y])+hz[k]*b[y]+hn[k]*nu[y,x]*(.35+.65*b[y]))*s
_e=1-np.exp(-np.arange(4096)/512.);LUTE=((_e+.30*(_e*_e*(3-2*_e)-_e)).astype(np.float32))*255
@nb.njit(fastmath=True,cache=True)
def tonal(I,vg,e,lut,out):
    for y in range(I.shape[0]):
        for x in range(I.shape[1]):
            v=vg[y,x,0]
            for k in range(3): i=min(4094.,max(0.,I[y,x,k]*e*512.));j=int(i);out[y,x,k]=np.uint8((lut[j]+(lut[j+1]-lut[j])*(i-j))*v)
@nb.njit(fastmath=True,cache=True)
def acaba(I,g,r,sat,flash,fade,out):
    fl=(235.,240.,255.)
    for y in range(I.shape[0]):
        for x in range(I.shape[1]):
            n=r[y,x]*.45;a=I[y,x,0]+g[y,x,0]+n;b=I[y,x,1]+g[y,x,1]+n;c=I[y,x,2]+g[y,x,2]+n;m=(a+b+c)/3
            for k,v in ((0,a),(1,b),(2,c)): w=((m+(v-m)*sat)*(1-flash)+fl[k]*flash)*(1-fade);out[y,x,k]=np.uint8(min(255.,max(0.,w)))
def _nv():
    r=np.random.default_rng(5);x=np.zeros((768,2048),np.float32)
    for k,a in((6,1.),(12,.5),(24,.28),(48,.15)): n=r.random((k,k*2)).astype(np.float32);n=np.concatenate([n,n[:,:1]],1);x+=a*cv2.resize(n,(2048,768),interpolation=cv2.INTER_CUBIC)
    x=(x-x.min())/(x.max()-x.min());v=np.clip((x-.46)*2.6,0,1)*4;f=np.floor(v);x=(f+np.clip((v-f-.5)*7+.5,0,1))/4;return np.concatenate([x,x],1)
NUV=_nv()
def nuvem(q,t):
    """nuvens recortadas que andam com o vento e com a câmera"""
    X,Y,_=q.cam.p((q.cam.o[0]+q.cam.R[2,0]*8000,0,q.cam.o[2]+q.cam.R[2,2]*8000));yaw=math.degrees(math.atan2(q.cam.R[2,0],q.cam.R[2,2]));e=2.3;x0=(900+t*7+yaw*9)%2048;return cv2.warpAffine(NUV,np.array([[1/e,0,x0],[0,.62*1/e*1.6,700-Y*.62/e*1.6]],np.float32),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
def raios(I):
    """raios de luz que saem do olho, da lua ou da explosão"""
    if M.sol is None: return
    x,y,k,r0=M.sol;w,h=W//6,H//6
    if not(-300<x<W+300 and -300<y<H+300): return
    s=cv2.resize(I,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32);b=s*np.clip((s.max(2,keepdims=True)-170)/85,0,1);x/=6;y/=6;m=np.hypot(np.arange(w)[None]-x,np.arange(h)[:,None]-y)[...,None];b*=np.clip(1.2-m/70,0,1)
    a=np.arctan2(np.arange(h)[:,None]-y,np.arange(w)[None]-x);b=b*(.35+.65*(np.sin(a*11+M.T*.5)*np.sin(a*7-M.T*.35)>0)[...,None]).astype(np.float32)
    for e in(1.12,1.25,1.55): b=.5*b+.62*cv2.warpAffine(b,np.array([[1/e,0,x-x/e],[0,1/e,y-y/e]],np.float32),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    b*=np.clip((m-r0/6*.95)/(r0/6*.5+2),0,1);cv2.add(I,cv2.resize(np.clip(b*.60*k,0,105),(WW,HH)).astype(np.uint8),I)
RW,RH=720,1280;_ry=np.arange(RH,dtype=np.float32)[:,None];_rx=np.arange(RW,dtype=np.float32)[None]
def tapa_(s):
    """tira o ator do espelho de tela (ele tem reflexo próprio) e completa com o fundo em volta"""
    a=getattr(M,'tapa',None)
    if a is None: return s
    a=np.maximum.reduce([x[0] for x in a]);m=cv2.dilate((a>20).astype(np.float32),np.ones((9,9)));k=cv2.resize(s,(270,480),interpolation=cv2.INTER_AREA).astype(np.float32);v=1-m;f=k*v[...,None];n=0*k;w=0*m
    for g in(4,12,36): b=cv2.GaussianBlur(f,(0,0),g);c=cv2.GaussianBlur(v,(0,0),g);e=np.clip(c*6,0,1)*(1-w);n+=b/(c[...,None]+1e-3)*e[...,None];w+=e
    n/=w[...,None]+1e-3;M_=cv2.resize(cv2.GaussianBlur(m,(0,0),1.5),(RW,RH))[...,None];return (s*(1-M_)+cv2.resize(n,(RW,RH))*M_).astype(np.uint8)
def reflexo(I,q,D,G,Bz):
    """chão molhado: espelho do que está acima, ondulado, mais forte em ângulo raso, com anéis de gota"""
    if q.molha<=0: return
    ms=((Bz<.16)&(np.abs(G-.5)<.16)&(D<8800)).astype(np.float32)
    if ms.max()<=0: return
    e=RW/W;yh=q.cam.p((q.cam.o[0]+q.cam.R[2,0]*8000,0,q.cam.o[2]+q.cam.R[2,2]*8000))[1]*e;s0=cv2.resize(I,(RW,RH),interpolation=cv2.INTER_AREA);s=tapa_(s0);p=np.maximum(0,_ry-yh);T=M.T
    dx=(2.2+p*.016)*np.sin(p*.42*60/(60+p)+T*2.2)+1.6*np.sin(p*.17-T*1.6)+.8*np.sin(_rx*.05+T*1.3);dy=np.zeros((RH,RW),np.float32)
    for j in range(4):   # anéis das gotas
        u=(T*.62+j*.27)%1;n=int(T*.62+j*.27);X=RW*((n*.381+j*.293)%1);Y=yh+70+(RH-yh)*(((n*.617+j*.41)%1)*.75);ex=1.+1.6*max(0,(Y-yh))/400
        if Y<RH+60: h=np.hypot((_rx-X)/ex,(_ry-Y)*3.2/ex);w=np.exp(-((h-u*85)/9)**2)*(1-u);dx=dx+w*np.sin((h-u*85)*.45)*11;dy=dy+w*7*np.sin((h-u*85)*.45)
    mx=np.broadcast_to(_rx+dx,(RH,RW)).astype(np.float32);my=np.broadcast_to(yh-p*1.05,(RH,RW)).astype(np.float32)+dy.astype(np.float32);r=cv2.remap(s,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    r=(.62*r.astype(np.float32)+.55*cv2.blur(r,(5,41)).astype(np.float32))
    for a,Yp,g,fo in M.tapa or []:   # ator: espelha a partir do pé que pisa, já com a luz dele
        y0=Yp*e+3;mm=cv2.resize(a,(RW,RH)).astype(np.float32)/255;d=np.maximum(0,_ry-y0);mx=np.broadcast_to(_rx+(1.2+np.minimum(d*.02,7))*np.sin(d*.20+T*2.4)+(dx-(2.2+p*.016)*np.sin(p*.42*60/(60+p)+T*2.2)),(RH,RW)).astype(np.float32);my=(y0-d*1.02+dy).astype(np.float32);my=np.broadcast_to(my,(RH,RW)).copy();al=cv2.remap(mm,mx,my,cv2.INTER_LINEAR)*(_ry>=y0)*fo*np.clip(1-d/(1500*g*e),.0,1);al=cv2.blur(al,(3,7))[...,None];z=cv2.remap(s0*mm[...,None],mx,my,cv2.INTER_LINEAR);z=cv2.blur(z,(3,9))*1.25;r=r*(1-al)+z*al
    poc=cv2.warpAffine(NUV,np.array([[1.65,0,300-q.cam.o[0]*.2],[0,1.65,0]],np.float32),(RW,RH),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT);ms=cv2.blur(cv2.resize(ms,(RW,RH)),(3,3))*q.molha*(.42+.58*poc)*np.clip(1.2-p/760,.34,1)
    k=ms[...,None];big=lambda x:cv2.resize(x,(WW,HH),interpolation=cv2.INTER_LINEAR);k2=big(ms)[...,None];np.copyto(I,np.clip(I*(1-.35*k2)+big(r*k),0,255).astype(np.uint8))
def revela(q,mundo,k=0,dbg=False):
    """pinta cor e profundidade, ilumina, põe neblina, foco e os brilhos"""
    M.aux=False;M.tapa=None;M.emi=[];s=skia.Surface(WW,HH);q.c=s.getCanvas();q.c.clear(C(q.neb[0]));q.c.scale(S2,S2);n=q.c.getSaveCount();mundo(q);q.c.restoreToCount(n);A=s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].copy()
    emi=M.emi;M.aux=True;M.emi=[];lz=q.luz;q.luz=[];fx=q.fx;q.fx=[];a=skia.Surface.MakeRaster(INFO);q.c=a.getCanvas();p=skia.Paint();p.setColor4f(_az(ZM*.98));q.c.drawPaint(p);q.c.scale(.5,.5);n=q.c.getSaveCount();mundo(q);q.c.restoreToCount(n);X=a.makeImageSnapshot().toarray(colorType=skia.kRGBA_F32_ColorType);M.aux=False;q.luz=lz;q.fx=fx
    D=X[...,0].copy()*ZM;G=X[...,1].copy();Bz=X[...,2].copy();D=cv2.GaussianBlur(D,(3,3),0);D=np.maximum(D,30);m=cv2.resize(A,(W//2,H//2),interpolation=cv2.INTER_AREA);l=m.astype(np.float32).mean(2)/255;l=l-cv2.GaussianBlur(l,(0,0),3);bx=by=np.zeros_like(l)
    d4=cv2.resize(D,(W//8,H//8),interpolation=cv2.INTER_AREA);ao=np.ones_like(D);o=np.zeros((H//2,W//2,3),np.float32);sp=np.zeros_like(o);LZ=np.array(q.luz,np.float64).reshape(-1,12);ilumina(D,G,Bz,bx,by,ao,LZ,q.cam.f,np.array(q.amb),np.array(q.rim),o,sp);o[0]=o[1];o[-1]=o[-2];o[:,0]=o[:,1];o[:,-1]=o[:,-2]
    if q.teto:  # joelho suave: segura a luz só onde ela lavaria a pele
        mx=o.max(2)+1e-6;w=.35*q.teto;o=o*np.where(mx>q.teto,(q.teto+w*(1-np.exp(-(mx-q.teto)/w)))/mx,1.)[...,None].astype(np.float32)
    o=cv2.GaussianBlur(o,(0,0),2.2);lm=o.max(2,keepdims=True)+1e-5;v=np.log2(lm+.02)*1.25;v0=np.floor(v);v=v0+np.clip((v-v0-.5)*9+.5,0,1);o=o*((2**(v/1.25)-.02).clip(.004)/lm).astype(np.float32);up=lambda x:cv2.resize(x,(WW,HH),interpolation=cv2.INTER_LINEAR);nc=np.array([int(q.neb[0][i:i+2],16)/255 for i in(5,3,1)],np.float32);fz=up(1-np.exp(-(D/q.neb[1])**1.6));b=np.zeros(HH,np.float32);hz=np.array([.36,.13,.24],np.float32)*np.float32(q.ceu);ms=np.zeros((HH,WW),np.float32)
    if q.ceu: yh=q.cam.p((q.cam.o[0]+q.cam.R[2,0]*8000,0,q.cam.o[2]+q.cam.R[2,2]*8000))[1];g=np.clip((np.arange(HH,dtype=np.float32)/S2-yh)/2600+1,0,1)**2.2;b=np.floor(g*9)/9;b=(b+np.clip(((g*9)%1-.82)/.18,0,1)/9).astype(np.float32);ms=up(np.clip(2-np.abs(D-8820)/20,0,1))
    I=np.empty((HH,WW,3),np.float32);nu=np.zeros((HH,WW),np.float32)
    if q.ceu: nu=up(nuvem(q,M.T))
    compoe(A,up(o),fz,ms,b,nc,hz,LUTA,nu,np.array([.34,.20,.26],np.float32)*np.float32(q.ceu),I)
    if q.cam.dof>0:
        f0=q.cam.foco or float(np.median(D[380:560,200:340]));co=np.clip(np.abs(1/D-1/f0)*f0*1.15*q.cam.dof*.55-.16,0,1);co=cv2.GaussianBlur(co,(0,0),4);p=cv2.resize(I,(W//4,H//4),interpolation=cv2.INTER_AREA);p=cv2.GaussianBlur(p,(0,0),3.4);co=up(co)[...,None];I=I*(1-co)+up(p)*co
    O=np.empty((HH,WW,3),np.uint8);tonal(I,_vg,q.expo*1.55,LUTE,O);I=O
    im=skia.Image.fromarray(np.dstack([I,np.full((HH,WW),255,np.uint8)]).copy(order='C'),skia.kBGRA_8888_ColorType);s=skia.Surface(WW,HH);c=s.getCanvas();c.drawImage(im,0,0)
    g={};ni=0
    for mt,fn,z,cx in emi:
        r=None
        if cx:
            r=mt.mapRect(skia.Rect.MakeLTRB(*cx))
            if not r.intersect(skia.Rect.MakeWH(WW,HH)): continue
        ni+=1;ch=(int(z/60),ni) if r is not None and z<8000 else (int(z/60) if z<3000 else 100+int(z/700),0);ch=(z,ni) if ch[1] else (z if False else ch[0]*60. if z<3000 else (ch[0]-100)*700.,0);g.setdefault(ch,[]).append((mt,fn,z,r))
    d2=cv2.resize(D,(WW//4,HH//4),interpolation=cv2.INTER_AREA)
    for ch in sorted(g,reverse=True):
        zz=min(e[2] for e in g[ch]);R=skia.Rect.MakeWH(WW,HH)
        if all(e[3] for e in g[ch]):
            R=skia.Rect.MakeEmpty();R.join(g[ch][0][3])
            for e in g[ch][1:]: R.join(e[3])
        x0,y0,x1,y1=int(R.left()/4),int(R.top()/4),min(WW//4,int(R.right()/4)+2),min(HH//4,int(R.bottom()/4)+2);R=skia.Rect.MakeLTRB(x0*4,y0*4,x1*4,y1*4);m=np.clip((d2[y0:y1,x0:x1]-(zz-190))/60,0,1);oc=m.min()<.5;c.save();c.clipRect(R);p=skia.Paint();p.setBlendMode(KP) if oc else None
        if oc: c.saveLayer(R,p)
        for mt,fn,_,_ in g[ch]: c.save();c.setMatrix(mt);fn(c);c.restore()
        if oc: v=np.zeros((y1-y0,x1-x0,4),np.uint8);v[...,3]=(cv2.GaussianBlur(m,(3,3),0)*255).astype(np.uint8);p=skia.Paint();p.setBlendMode(skia.BlendMode.kDstIn);c.drawImageRect(skia.Image.fromarray(v.copy(),skia.kRGBA_8888_ColorType),R,skia.SamplingOptions(skia.FilterMode.kLinear),p);c.restore()
        c.restore()
    q.c=c;c.save();c.scale(S2,S2);[fn(c) for fn in q.fx];c.restore();I=s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].copy();raios(I);reflexo(I,q,D,G,Bz);return I
def fim(I,k,cromo=0.,chic=0.,flash=0.,fade=0.,sat=1.36,bloom=1.,vert=False,cor=(1.,1.,1.)):
    if chic>.01:
        if vert=='zoom':
            J=I.astype(np.float32)
            for e in(1.05,1.10,1.16,1.22): e=1+(e-1)*chic*1.3;J+=cv2.warpAffine(I,np.array([[e,0,WW/2*(1-e)],[0,e,HH/2*(1-e)]],np.float32),(WW,HH),borderMode=cv2.BORDER_REPLICATE)
            I=(J/5).astype(np.uint8)
        else: n=int(190*S2*chic)|1;I=cv2.blur(I,(1,n) if vert else (n,1))
    s=cv2.resize(I,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32);h=s*np.clip((s.max(2,keepdims=True)-140)/100,0,1);g=cv2.GaussianBlur(h,(0,0),5)*.34+cv2.GaussianBlur(h,(0,0),22)*.38+cv2.blur(cv2.blur(h,(101,1)),(61,3))*np.array([.22,.15,.10],np.float32);x=np.empty((HH,WW,3),np.uint8);acaba(I,cv2.resize((g*bloom).astype(np.float32),(WW,HH)),cv2.resize(RUI[k%5],(WW,HH),interpolation=cv2.INTER_LINEAR),sat,flash if flash>.01 else 0.,float(max(0,fade)),x)
    x=cv2.addWeighted(x,1.55,cv2.GaussianBlur(x,(0,0),1.3),-.55,0);z=cv2.blur(cv2.blur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(17,17)),(17,17));x=cv2.addWeighted(x,1.20,cv2.resize(z,(WW,HH)),-.17,3)   # nitidez + contraste local
    if cromo>.02: q=int(18*S2*cromo)+1;x=np.dstack([np.roll(x[...,0],-q,1),x[...,1],np.roll(x[...,2],q,1)])
    return x
