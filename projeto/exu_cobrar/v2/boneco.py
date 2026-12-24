"""boneco.py — anima o PRÓPRIO DESENHO da cabeça aos pés: cada membro é uma malha que dobra nas juntas seguindo movimento capturado (mov.npz)"""
import numpy as np,cv2,math
from numba import njit
B5='/tmp/claude-0/s/651813703852/scratchpad/p5/'
MV=np.load(B5+'mov.npz');OS={n:i for i,n in enumerate(MV['ossos'])};CL={k:MV[k] for k in MV.files if k!='ossos'}
ss=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def pose(seq):
    """seq: [(clipe, segundos, peso)...] -> juntas 3D (osso, começo/fim, xyz)"""
    s=0;w_=0
    for c,t,w in seq:
        A=CL[c];n=len(A)-1;x=t*24;x=x%n if c.endswith('Loop') else min(max(x,0),n-.001);i=int(x);f=x-i;s=s+w*(A[i]*(1-f)+A[min(i+1,n)]*f);w_+=w
    return (s/w_).reshape(-1,2,3).copy()
@njit(cache=True)
def _ras(P,Q,T,W,H,mx,my,z):
    for k in range(T.shape[0]):
        a,b,c=T[k];x0,y0=P[a];x1,y1=P[b];x2,y2=P[c];d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d)<1e-6: continue
        i0=max(0,int(math.floor(min(x0,x1,x2))));i1=min(W-1,int(math.ceil(max(x0,x1,x2))));j0=max(0,int(math.floor(min(y0,y1,y2))));j1=min(H-1,int(math.ceil(max(y0,y1,y2))))
        for j in range(j0,j1+1):
            for i in range(i0,i1+1):
                u=((i-x0)*(y2-y0)-(x2-x0)*(j-y0))/d;v=((x1-x0)*(j-y0)-(i-x0)*(y1-y0))/d
                if u>=-1e-3 and v>=-1e-3 and u+v<=1.001: mx[j,i]=Q[a,0]+u*(Q[b,0]-Q[a,0])+v*(Q[c,0]-Q[a,0]);my[j,i]=Q[a,1]+u*(Q[b,1]-Q[a,1])+v*(Q[c,1]-Q[a,1])
def ras(P,Q,T,W,H):
    mx=np.full((H,W),-9.,np.float32);my=mx.copy();_ras(P.astype(np.float64),Q.astype(np.float64),T,W,H,mx,my,0);return mx,my
def rot(a): c,s=np.cos(a),np.sin(a);return np.array([[c,-s],[s,c]])
def ang(v): return math.atan2(v[1],v[0])
def dif(a,b): return (a-b+math.pi)%(2*math.pi)-math.pi
class Parte:
    def __init__(s,im,al,passo=14):
        y,x=np.nonzero(al>.02);x0,x1,y0,y1=max(0,x.min()-6),min(al.shape[1],x.max()+7),max(0,y.min()-6),min(al.shape[0],y.max()+7);s.o=np.array([x0,y0],float);a_=al[y0:y1,x0:x1].astype(np.float32)[...,None];s.im=np.concatenate([im[y0:y1,x0:x1].astype(np.float32)*a_,a_*255],2);h,w=y1-y0,x1-x0
        gx=np.linspace(0,w-1,max(2,w//passo+1));gy=np.linspace(0,h-1,max(2,h//passo+1));X,Y=np.meshgrid(gx,gy);s.Q=np.stack([X.ravel(),Y.ravel()],1);s.V=s.Q+s.o;nx,ny=len(gx),len(gy);di=cv2.dilate((al[y0:y1,x0:x1]>.02).astype(np.uint8),np.ones((3,3)));T=[]
        for j in range(ny-1):
            for i in range(nx-1):
                if di[int(gy[j]):int(gy[j+1])+2,int(gx[i]):int(gx[i+1])+2].any(): a=j*nx+i;T+=[(a,a+1,a+nx),(a+1,a+nx+1,a+nx)]
        s.T=np.array(T,np.int64)
    def pinta(s,P,W,H):
        mx,my=ras(P,s.Q,s.T,W,H);return cv2.remap(s.im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
def membro(V,J,D,larg):
    """V vértices, J juntas de repouso [a,b,c,(d)], D juntas destino: dobra sem amassar, girando em volta de cada junta"""
    n=len(J)-1;u=[(J[i+1]-J[i])/np.linalg.norm(J[i+1]-J[i]) for i in range(n)];th=[];M=[]
    for i in range(n):
        d=D[i+1]-D[i];k=np.linalg.norm(d)/np.linalg.norm(J[i+1]-J[i]);a=dif(ang(d),ang(u[i]));th.append(a if not i else th[-1]+dif(a,th[-1]));M.append(np.eye(2)+(k-1)*np.outer(u[i],u[i]))
    o=np.zeros_like(V);W_=np.zeros(len(V));esc=[0]
    # quem manda: distância com sinal ao plano bissetor de cada junta
    B=[]
    for i in range(1,n): b=u[i-1]+u[i];b/=np.linalg.norm(b)+1e-9;B.append(ss(-larg[i-1],larg[i-1],(V-J[i])@b))
    w=[]
    for i in range(n):
        q=np.ones(len(V))
        if i>0: q=q*B[i-1]
        if i<n-1: q=q*(1-B[i])
        w.append(q)
    w=np.array(w);w/=w.sum(0)+1e-9;t=(w*np.array(th)[:,None]).sum(0);S=np.einsum('iv,ijk->vjk',w,np.array(M));piv=np.argmax(w,0);out=np.zeros_like(V);c,s_=np.cos(t),np.sin(t);acc=np.zeros(len(V))
    for i in range(n):          # média das posições vistas por cada osso, já com o giro misturado
        for k in(i,i+1):
            if k in(0,n) and n>1: continue
            r=np.einsum('vjk,vk->vj',S,V-J[k]);x=np.stack([c*r[:,0]-s_*r[:,1],s_*r[:,0]+c*r[:,1]],1)+D[k];q=w[i]/(1+(np.linalg.norm(V-J[k],axis=1)/larg[min(k,n)-1])**2);out+=x*q[:,None];acc+=q
        if n==1: r=(V-J[0])@M[0].T;return np.stack([c*r[:,0]-s_*r[:,1],s_*r[:,0]+c*r[:,1]],1)+D[0]
    # pontas longe das juntas do meio: seguem o osso puro
    out/=acc[:,None]+1e-9;return out
def mls(V,p,q,a=1.1):
    """deformação suave rígida guiada por pontos (tronco)"""
    w=1/(((V[:,None]-p[None])**2).sum(2)+60.)**a;w/=w.sum(1,keepdims=True);ps=w@p;qs=w@q;ph=p[None]-ps[:,None];qh=q[None]-qs[:,None];A=(w*(ph[...,0]*qh[...,0]+ph[...,1]*qh[...,1])).sum(1);B=(w*(ph[...,0]*qh[...,1]-ph[...,1]*qh[...,0])).sum(1);n=np.hypot(A,B)+1e-9;c,s=A/n,B/n;mu=np.clip(n/((w*(ph**2).sum(2)).sum(1)+1e-9),.75,1.25);d=V-ps;return np.stack([(c*d[:,0]-s*d[:,1])*mu,(s*d[:,0]+c*d[:,1])*mu],1)+qs
LADO=dict(L=1,R=-1)
class Boneco:
    """J: juntas em px do desenho (L = lado direito da imagem); cortes: polígonos de cada membro"""
    def __init__(s,im,al,J,P,abre=0.,barriga=None,fonte={},larg=None):
        s.J={k:np.array(v,float) for k,v in J.items()};s.abre=abre;s.bar=barriga;s.al=al;s.im=im;s.p={};h,w=al.shape;tot=np.zeros((h,w),np.float32);lg=np.linalg.norm(s.J['neck']-s.J['hips']);s.lg=lg;s.larg=larg or .11*lg;s.y=0.;s.vy=0.;s.tp=0.;s.sw=0.;s.vs=0.;s.vent=0.;s.objs={};s.pe=0;s.reini=True;s.rosto=None;s.lx=0.;s.vx=0.
        def m(pol,f=2.):
            q=np.zeros((h,w),np.uint8);[cv2.fillPoly(q,[np.array(p_,np.int32)],255) for p_ in (pol if np.ndim(pol[0][0]) else [pol])];return cv2.GaussianBlur(q,(0,0),f).astype(np.float32)/255
        for n,pol in P.items(): i_,a_=fonte.get(n,(im,al));s.p[n]=Parte(i_,a_*m(pol))
        s.fixa()
    def anda(s,seq,yaw=0.,dt=1/24,cab=0.,mexe=None,inc=0.):
        """calcula as juntas 2D da pose; yaw gira o movimento em volta do eixo vertical"""
        A=pose(seq)
        if mexe: mexe(A)
        c,q=math.cos(yaw),math.sin(yaw);R=np.array([[c,-q,0],[q,c,0],[0,0,1]]);A=A@R.T;g=lambda b,k=0:A[OS[b],k];pr=lambda v:np.array([v[0],-v[2]])
        J=s.J;D={};d3=lambda a,b:pr(b-a)/np.linalg.norm(b-a);esc=(s.chao-J['hips'][1])/.92;alt=g('hips')[2];ref=CL['Idle_Loop'][0].reshape(-1,2,3)[OS['hips'],0,2]
        s.k3=esc;D['hips']=J['hips']+np.array([g('hips')[0]*esc,-(alt-ref)*esc])
        def dirz(a,b,vr,f=1.):   # vetor de repouso girado como na captura
            v=pr(b-a);return rot(dif(ang(v),-math.pi/2)*f)@vr*np.clip(np.linalg.norm(v)/np.linalg.norm(b-a),.45,1)
        D['meio']=D['hips']+dirz(g('hips'),g('spine.002'),J['meio']-J['hips']);D['neck']=D['meio']+dirz(g('spine.002'),g('neck'),J['neck']-J['meio']);D['head']=D['neck']+dirz(g('neck'),g('head'),J['head']-J['neck'],.8)
        s.ca=dif(ang(pr(g('head',1)-g('head'))),-math.pi/2)*.8+cab
        ry=lambda a,b:(lambda v:(math.atan2(v[1],abs(v[0])+1e-6)*(1 if v[0]>0 else -1),np.clip(np.linalg.norm(v[:1])/np.linalg.norm(b-a),.35,1)))(pr(b-a))
        for nome,ref_,(a,b) in(('ombro','neck',(g('upper_arm.R'),g('upper_arm.L'))),('coxa','hips',(g('thigh.R'),g('thigh.L')))):
            an,k=ry(a,b)
            for l in 'LR': v=J[f'{nome}.{l}']-J[ref_];D[f'{nome}.{l}']=D[ref_]+rot(an*.9)@(v*np.array([.55+.45*k,1]))
        for l in 'LR':
            e=LADO[l]
            for a_,b_,bo,ab in((f'ombro.{l}',f'cotovelo.{l}',f'upper_arm.{l}',1.),(f'cotovelo.{l}',f'pulso.{l}',f'forearm.{l}',.5),(f'pulso.{l}',f'mao.{l}',f'hand.{l}',.4),(f'coxa.{l}',f'joelho.{l}',f'thigh.{l}',0),(f'joelho.{l}',f'pe.{l}',f'shin.{l}',0)):
                v=d3(g(bo),g(bo,1));k=np.clip(np.linalg.norm(v),.30 if 'pe' not in b_ and 'joe' not in b_ else .42,1);v=v/(np.linalg.norm(v)+1e-9)
                if 'pe' in b_ or 'joe' in b_: v=np.array([v[0]*.8,max(v[1],.55)]);v/=np.linalg.norm(v)
                if ab: v=rot(-e*s.abre*ab*max(0,v[1]))@v
                D[b_]=D[a_]+v*k*np.linalg.norm(J[b_]-J[a_])
            f=d3(g(f'foot.{l}'),g(f'toe.{l}',1));v0=J[f'ponta.{l}']-J[f'pe.{l}'];D[f'ponta.{l}']=D[f'pe.{l}']+rot(np.clip(dif(ang(pr(g(f'shin.{l}',1)-g(f'shin.{l}'))),math.pi/2)*.55,-.9,.9))@v0*np.array([1,np.clip(.55+abs(f[1])*.8,.7,1.35)])
        s.D=D;s.prof={**{f'braco.{l}':(g(f'hand.{l}')[1]*.6+g(f'forearm.{l}')[1]*.4)-g('spine.003')[1] for l in 'LR'},**{f'perna.{l}':g(f'shin.{l}')[1] for l in 'LR'}}
        # chão: o pé mais baixo encosta em y=0
        y=D['hips'][1];s.vy+=((y-s.y)*420-s.vy*13)*dt if s.y else 0;s.y=s.y+s.vy*dt if s.y else y;x=D['neck'][0];s.vx+=((x-s.lx)*160-s.vx*9)*dt if s.lx else 0;s.lx=s.lx+s.vx*dt if s.lx else x;s.tp+=dt;q_=max(D['ponta.L'][1],D['ponta.R'][1])+s.chao-max(J['ponta.L'][1],J['ponta.R'][1]);s.pe=q_ if not s.pe or s.reini else s.pe+(q_-s.pe)*.65;s.reini=False;al_=np.clip((s.lx-x)*3.,-60,60);s.vs+=((al_-s.sw)*60-s.vs*7)*dt;s.sw+=s.vs*dt;return D
    def desenha(s,W,H,x,y,e,giro=0.,solo=None):
        """x,y do chão entre os pés, e = escala -> imagem BGR + alfa"""
        J,D=s.J,s.D;pc=np.array([J['hips'][0],s.pe]);F=lambda P:(P-pc)@rot(giro).T*e+np.array([x,y]);o=np.zeros((H,W,4),np.float32);bal=np.clip(s.y-D['hips'][1],-60,60);bx=np.clip(s.lx-D['neck'][0],-60,60)
        K=[n for n in('hips','meio','neck','ombro.L','ombro.R','coxa.L','coxa.R')];pt=np.array([J[k] for k in K]);qt=np.array([D[k] for k in K]);T=lambda V:mls(V,pt,qt)
        def poe(im):
            o[:]=o*(1-im[...,3:]/255)+im
        ordem=sorted([n for n in s.p if n[:5] in('braco','perna')],key=lambda n:-s.prof[n]);tr=[n for n in ordem if n.startswith('braco') and s.prof[n]>s.atras];pe_=[n for n in ordem if n.startswith('perna')];fr=[n for n in ordem if n.startswith('braco') and n not in tr]
        s.F=F;s.Tc=lambda V:F((np.asarray(V,float)-J['head'])@rot(s.ca).T+D['head'])
        for n in (['forro'] if 'forro' in s.p else [])+tr+pe_+(['abas'] if 'abas' in s.p else [])+['tronco','cabeca']+fr:
            p=s.p[n];l=n[-1]
            if n=='tronco':
                V=T(p.V)
                if s.bar is not None: c,rx,ry=s.bar;g=np.exp(-(((p.V-np.array(c))/np.array([rx,ry]))**2).sum(1))[:,None];V=V+g*np.array([[bx*.9,bal*1.1]])
            elif n in('forro','abas'):
                V=T(p.V);h=np.clip((p.V[:,1]-s.pano)/400,0,1);g=h**1.5;tt=s.tp;lado=(p.V[:,0]-J['hips'][0])/170;pj=(D['joelho.R'][0]-J['joelho.R'][0])*np.clip(-lado,0,1)+(D['joelho.L'][0]-J['joelho.L'][0])*np.clip(lado,0,1);V=V+np.stack([g*(s.sw+s.vent*(28+16*np.sin(tt*5-h*4+lado*2))+7*np.sin(tt*3.1+lado*2.5-h*3)+pj*.55),-g*abs(s.sw)*.12+h*4*np.sin(tt*4+lado*4)],1)
            elif n=='cabeca': V=(p.V-J['head'])@rot(s.ca).T+D['head']
            elif n.startswith('braco'): V=membro(p.V,[J[f'{q}.{l}'] for q in('ombro','cotovelo','pulso','mao')],[D[f'{q}.{l}'] for q in('ombro','cotovelo','pulso','mao')],[s.larg,s.larg*.6,s.larg*.6])
            else: V=membro(p.V,[J[f'{q}.{l}'] for q in('coxa','joelho','pe','ponta')],[D[f'{q}.{l}'] for q in('coxa','joelho','pe','ponta')],[s.larg*1.3,s.larg*.6,s.larg*.6])
            if n in s.objs:
                ob,an=s.objs[n];h=D['mao.'+l]-D['pulso.'+l];g_=an;m_=(D['mao.'+l]*.62+D['pulso.'+l]*.38);ps=F(np.stack([m_,m_+np.array([math.cos(g_),math.sin(g_)]),m_+np.array([-math.sin(g_),math.cos(g_)])]));ax,ay=ob['c'];u_,v_=ps[1]-ps[0],ps[2]-ps[0];M=np.float32([[u_[0],v_[0],ps[0][0]-u_[0]*ax-v_[0]*ay],[u_[1],v_[1],ps[0][1]-u_[1]*ax-v_[1]*ay]]);poe(cv2.warpAffine(ob['im'],M,(W,H)))
            if n=='cabeca' and s.rosto is not None: g0=p.im;p.im=s.rosto(g0.copy(),p.o);poe(p.pinta(F(V),W,H));p.im=g0
            else: poe(p.pinta(F(V),W,H))
        a=o[...,3]/255;return o[...,:3]/np.maximum(a,1e-3)[...,None],a
    atras=.22;chao=0
    def fixa(s): s.chao=max(s.J['ponta.L'][1],s.J['ponta.R'][1])
def _ik(o,a,b,t,lado):
    d=t-o;L=min(np.linalg.norm(d),(a+b)*.985);L=max(L,abs(a-b)*1.05+1);u=d/(np.linalg.norm(d)+1e-9);c=np.clip((a*a+L*L-b*b)/(2*a*L),-1,1);k=o+a*rot(lado*math.acos(c))@u;return k,o+u*L
def leva(s,l,alvo,k,dob=None,mao=None):
    """leva a mão l até o ponto alvo (coordenada do desenho) com peso k; mao = ângulo da mão"""
    if k<=0: return
    J,D=s.J,s.D;a=np.linalg.norm(J['cotovelo.'+l]-J['ombro.'+l]);b=np.linalg.norm(J['pulso.'+l]-J['cotovelo.'+l]);h=np.linalg.norm(J['mao.'+l]-J['pulso.'+l]);o=D['ombro.'+l];p=D['pulso.'+l]*(1-k)+np.array(alvo,float)*k
    e0,_=_ik(o,a,b,p,-LADO[l] if dob is None else dob);e=D['cotovelo.'+l]*(1-k)+e0*k;e=o+(e-o)/np.linalg.norm(e-o)*min(a,np.linalg.norm(e-o)*1.0+a*k*.0+1e-6) if k<.999 else e0;m=D['mao.'+l]-D['pulso.'+l];D['cotovelo.'+l]=e;D['pulso.'+l]=p if np.linalg.norm(p-e)<b*1.02 else e+(p-e)/np.linalg.norm(p-e)*b
    if mao is not None: f=np.array([math.cos(mao),math.sin(mao)])*h;m=m*(1-k)+f*k
    D['mao.'+l]=D['pulso.'+l]+m
Boneco.leva=leva
