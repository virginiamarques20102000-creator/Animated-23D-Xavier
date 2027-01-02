"""molda.py — formas orgânicas: soma suave de cápsulas e elipsoides -> malha (demônio, mãos, luvas)"""
from c4 import *
import numba as nb,pickle
from skimage.measure import marching_cubes
@nb.njit(fastmath=True,cache=True)
def _campo(P,S,o,h,nx,ny,nz,k,ks):
    F=np.empty((nx,ny,nz),np.float32)
    for i in range(nx):
        x=o[0]+i*h
        for j in range(ny):
            y=o[1]+j*h
            for l in range(nz):
                z=o[2]+l*h;d=1e3
                for q in range(P.shape[0]):
                    p=P[q]
                    if p[8]<.5:
                        ax,ay,az=x-p[0],y-p[1],z-p[2];bx,by,bz=p[3]-p[0],p[4]-p[1],p[5]-p[2];t=(ax*bx+ay*by+az*bz)/(bx*bx+by*by+bz*bz+1e-12);t=0. if t<0 else 1. if t>1 else t;ax-=bx*t;ay-=by*t;az-=bz*t;e=math.sqrt(ax*ax+ay*ay+az*az)-(p[6]+(p[7]-p[6])*t)
                    else:
                        ax,ay,az=(x-p[0])/p[3],(y-p[1])/p[4],(z-p[2])/p[5];m=math.sqrt(ax*ax+ay*ay+az*az);g=math.sqrt((ax/p[3])**2+(ay/p[4])**2+(az/p[5])**2)+1e-9;e=m*(m-1)/g if m>1e-4 else -min(p[3],p[4],p[5])
                    kk=k if (p[8]<.1 or p[8]>.5) else .0016;u=.5+.5*(d-e)/kk;u=0. if u<0 else 1. if u>1 else u;d=d*(1-u)+e*u-kk*u*(1-u)
                for q in range(S.shape[0]):
                    p=S[q];ax,ay,az=(x-p[0])/p[3],(y-p[1])/p[4],(z-p[2])/p[5];m=math.sqrt(ax*ax+ay*ay+az*az);g=math.sqrt((ax/p[3])**2+(ay/p[4])**2+(az/p[5])**2)+1e-9;e=-(m*(m-1)/g if m>1e-4 else -min(p[3],p[4],p[5]));u=.5-.5*(d-e)/ks;u=0. if u<0 else 1. if u>1 else u;d=d*(1-u)+e*u+ks*u*(1-u)
                F[i,j,l]=d
    return F
cap=lambda a,b,ra,rb=None:[*a,*b,ra,ra if rb is None else rb,0.]
eli=lambda c,r:[*c,*r,0.,0.,1.]
from scipy.ndimage import map_coordinates,gaussian_filter,zoom
def ruido(sh,cel,s=0):
    r=np.random.default_rng(s);n=[max(4,int(x/cel)+3) for x in sh];a=r.random(n).astype(np.float32);z=zoom(a,[x/(y-2) for x,y in zip(sh,n)],order=1);return z[:sh[0],:sh[1],:sh[2]]
def molda(P,S=(),res=110,k=.05,ks=.03,uv=1.,rug=0.,marg=.06,sem=0):
    P=np.array(P,np.float64);S=np.array(S,np.float64).reshape(-1,9);R=np.where(P[:,8:]>.5,P[:,3:6],0);cp=P[:,8]<.5;A=np.concatenate([P[cp,:3]-P[cp,6:7],P[cp,3:6]-P[cp,7:8],(P[:,:3]-R)[~cp]]).min(0)-marg;B_=np.concatenate([P[cp,:3]+P[cp,6:7],P[cp,3:6]+P[cp,7:8],(P[:,:3]+R)[~cp]]).max(0)+marg
    h=(B_-A).max()/res;n=np.ceil((B_-A)/h).astype(int)+1;F=_campo(P,S,A,h,*n,k,ks)
    if rug:
        a=ruido(F.shape,res/7,sem);b=ruido(F.shape,res/18,sem+1);c=ruido(F.shape,res/44,sem+2);F=F+rug*(1.1*np.abs(a-.5)*2+.8*np.abs(b-.5)*2+.35*c-.9).astype(np.float32)
    v,f,_,_=marching_cubes(F,0.,allow_degenerate=False);g=np.stack([map_coordinates(q,v.T,order=1) for q in np.gradient(F)],-1);g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9;v=v*h+A
    T=v[f];N=g[f];fn=np.abs(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]));ax=fn.argmax(1);U=np.empty(T.shape[:2]+(2,));
    for i,(p,q) in enumerate(((2,1),(0,2),(0,1))): m=ax==i;U[m]=np.stack([T[m][...,p],-T[m][...,q]],-1)*uv+i*.37
    return np.concatenate([T,N,U],-1).astype(np.float32)
def guardado(nome,f):
    p=B+f'k36/t/{nome}.npy'
    if not os.path.exists(p): np.save(p,f())
    return np.load(p)
# ---------------- mão genérica: punho na origem, dedos em +z, dorso em +y, polegar em -x
def dedos(fecha,abre=.3,pol=.4,L_=1.,jf=(1.,1.,1.)):
    """devolve por dedo a lista de juntas"""
    R=[]
    for i,(x0,l,z0) in enumerate(((-.033,.95,.095),(-.011,1.06,.100),(.011,1.,.097),(.032,.80,.088))):
        g=fecha[i] if np.ndim(fecha) else fecha;sp=math.radians((x0/.033)*14*abre);a=.06+1.25*g;p=np.array([x0,0.,z0]);J=[p]
        for s,b in zip((.048,.032,.026),(1.45,1.0,0.)): s=s*l*L_;p=p+s*np.array([math.sin(sp)*math.cos(a),-math.sin(a),math.cos(sp)*math.cos(a)]);J.append(p);a+=.08+b*g*jf[0]
        R.append(np.array(J))
    d=np.array([-.75+.45*pol,-.25-.55*pol,.62]);d/=np.linalg.norm(d);p=np.array([-.026,-.008,.026]);J=[p]
    for s,t in((.040,0),(.034,.35),(.026,.35)): e=d+t*pol*np.array([.9,-.35,.1])+np.array([0,0,.25*t]);d=e/np.linalg.norm(e);p=p+d*s*L_;J.append(p)
    R.append(np.array(J));return R
def luva(fecha=.3,abre=.3,pol=.4,res=96):
    P=[cap((0,0,-.03),(0,.002,.02),.036,.037),cap((-.020,.002,.03),(-.026,.004,.092),.024,.0215),cap((.0,.003,.03),(.0,.006,.098),.026,.022),cap((.020,.002,.03),(.026,.002,.088),.024,.0205)]
    for i,J in enumerate(dedos(fecha,abre,pol)):
        r=((.0168,.0152,.0138,.0108) if i<4 else (.022,.0185,.0160,.0122))
        J=np.array(J);J=J[0]+(J-J[0])*(1.10 if i<4 else 1.04);Q=suave(J,10);w=np.interp(np.linspace(0,1,10),np.linspace(0,1,4),r)
        for n_,(a,b,p,q) in enumerate(zip(Q,Q[1:],w,w[1:])): c_=cap(a,b,p,q);c_[8]=.3 if n_>1 else 0.;P.append(c_)
        if i<4: c_=cap(J[1]+[0,.001,0],J[1]+[0,.0020,.0005],r[1]*1.02);c_[8]=.3;P.append(c_)
    return molda(P,(),res,.0075,uv=5.5,marg=.012)
_lv={}
def luva_(f,ab=.3,pol=.4,res=96):
    k=(tuple(np.round(np.broadcast_to(f,4),2)),round(ab,2),round(pol,2),res)
    if k not in _lv:
        if len(_lv)>30: _lv.clear()
        _lv[k]=luva(k[0],ab,pol,res)
    return _lv[k]
_pt={}
def luva2(f,ab,pol):
    v=luva_(f,ab,pol);k=(tuple(np.round(np.broadcast_to(f,4),2)),round(ab,2),round(pol,2))
    if k not in _pt:
        if len(_pt)>60: _pt.clear()
        c=v[...,:3].mean(1);_pt[k]=np.min([np.linalg.norm(c-J[-1],axis=1) for J in dedos(*k)],0)<.024
    return v,_pt[k]
def eixo(v,p,di,cima,esc=1.,lado=1):
    """põe a mão no mundo: di = para onde vão os dedos, cima = dorso"""
    di=np.array(di,float);di/=np.linalg.norm(di);la=np.cross(cima,di);la/=np.linalg.norm(la);up=np.cross(di,la);R=np.stack([la*lado,up,di],1);w=v.copy();w[...,:3]=(v[...,:3]*esc)@R.T+np.array(p);w[...,3:6]=v[...,3:6]@R.T
    if lado<0: w=w[:,::-1]
    return w.astype(np.float32)
# ---------------- materiais
LUV=ph('luva','leather_white',c=(.62,.66,.74),ru=.95,re=.4,nf=.9);TEC=ph('traje','denim_fabric_03',c=(1.,1.,1.),ru=.95,nf=.8)
MA[TEC].d=-1;MA[TEC].c[:]=(.50,.515,.54);AMA=mat('faixa',None,'ph/tx/denim_fabric_03_n.jpg',c=(.95,.52,.02),ru=.8,nf=.6);ACO=ph('aco','metal_plate',c=(1.,1.,1.),ru=.55,me=0.,re=1.);MA[ACO].me=0.
MA[LUV].d=-1;MA[LUV].c[:]=(.47,.49,.53);MA[LUV].nf=1.6;PON=mat('ponta',None,'ph/tx/leather_white_n.jpg',c=(.09,.13,.20),ru=.55,re=.6,nf=1.4)
ANEL=mat('anel',c=(.62,.64,.68),ru=.22,me=.9,re=1.);BOR=mat('borracha',c=(.10,.10,.11),ru=.6,re=.4);PELE_=ph('pedra','rock_boulder_cracked',c=(.17,.105,.10),ru=.62,re=.5,nf=1.6);MA[PELE_].tipo=6;MA[PELE_].em=1.
CHI=ph('chifre','dark_rock',c=(.40,.32,.30),ru=.55,re=.8,nf=1.2);DEN=mat('dente','ph/tx/rock_face_03_d.jpg','ph/tx/rock_face_03_n.jpg',c=(1.7,1.45,1.05),ru=.38,re=.6,nf=.5);GAR=mat('garra',c=(.045,.035,.035),ru=.22,re=1.);LAV=mat('lava','ph/tx/rock_boulder_cracked_d.jpg',None,None,c=(.30,.10,.05),ru=.5,em=1.,tipo=6)
OLHO=mat('olho_',c=(1.,.62,.20),em=6.,tipo=2);PUPI=mat('pup_',c=(.01,.004,.002),ru=.1,re=1.);NUC=mat('nucleo',c=(1.,.22,.03),em=.8,tipo=2)
def esfera(n=14,m=20):
    a=lat([(-math.cos(math.pi*i/n),max(1e-4,math.sin(math.pi*i/n))) for i in range(n+1)],m);a[...,3:6]=a[...,:3]/np.linalg.norm(a[...,:3],axis=-1,keepdims=True);t=np.arctan2(a[...,2],a[...,0]);a[...,6]=t/3;a[...,7]=a[...,1];return a
ESF=esfera()
def tubo3(P,r,m,n=9,uvk=1.,uva=1.):
    P=np.array(P,float);r=np.array(np.broadcast_to(r,len(P)),float);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
    u=np.cross(d[0],[.3,.2,.93]);u/=np.linalg.norm(u);US=[u]
    for i in range(1,len(P)): u=US[-1]-d[i]*np.dot(US[-1],d[i]);u/=np.linalg.norm(u)+1e-9;US.append(u)
    u=np.array(US);w=np.cross(d,u);a=np.linspace(0,2*np.pi,n+1);N=u[:,None]*np.cos(a)[None,:,None]+w[:,None]*np.sin(a)[None,:,None];Q=P[:,None]+N*r[:,None,None];s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);dr=np.gradient(r)/(np.gradient(s)+1e-9);N=N-d[:,None]*dr[:,None,None];N/=np.linalg.norm(N,axis=-1,keepdims=True)
    t=np.concatenate([Q,N,np.stack([np.broadcast_to(a/6.283*uva,Q.shape[:2]),np.broadcast_to(s[:,None]*uvk,Q.shape[:2])],-1)],-1);a,b,c,e=t[:-1,:-1],t[:-1,1:],t[1:,1:],t[1:,:-1];return np.stack([np.stack([a,b,c],2),np.stack([a,c,e],2)],2).reshape(-1,3,8).astype(np.float32),m
def suave(P,n):
    P=np.array(P,float);k=np.linspace(0,len(P)-1,n);i=np.minimum(k.astype(int),len(P)-2);f=(k-i)[:,None];g=lambda j:P[np.clip(j,0,len(P)-1)];a,b,c,d=g(i-1),g(i),g(i+1),g(i+2);return .5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
# ---------------- braço do traje (primeira pessoa)
def braco(p,di,cima,ombro,lado=1,fecha=.3,abre=.3,pol=.4,cot=(0,-.10,0),T=0.):
    """p=punho; ombro=onde a manga some; devolve luva + anel + manga com dobras e faixa amarela"""
    p,di,om=np.array(p,float),np.array(di,float),np.array(ombro,float);di=di/np.linalg.norm(di);v_,q_=luva2(fecha,abre,pol);v_=eixo(v_,p+di*.035,di,cima,1.06,lado);R=[(v_[~q_],LUV),(v_[q_],PON)]
    a=p-di*.002;R+=[tubo3([a-di*.030,a-di*.028,a-di*.012,a-di*.010],[.046,.0535,.0535,.046],ANEL,28),tubo3([a-di*.012,a+di*.012,a+di*.022],[.044,.045,.036],LUV,24,6,2),tubo3([a-di*.040,a-di*.031],[.049,.051],BOR,24)]
    b=a-di*.036;m=(b+om)/2+np.array(cot);Q=suave([b,b*.55+m*.45-di*.02,m,om],110);s=np.linspace(0,1,110);r=.050+.020*np.minimum(1,s*2.2)+.0019*np.sin(s*130+.9*np.sin(s*19))+.0022*np.sin(s*41);R.append(tubo3(Q,r,TEC,30,7,3));k=slice(22,31);R.append(tubo3(Q[k],r[k].max()+.0022,AMA,30,7,3));return R
