"""c3.py — espaço e quintal: geometria, materiais e chamada do motor em C++ (metros, y para cima, z para o fundo)"""
import ctypes as C,numpy as np,json,os,cv2,math
B='/caminho/do/projeto/nv/';L=C.CDLL(B+'k61/gente.so');ptr=lambda a:a.ctypes.data_as(C.c_void_p)
class Mat(C.Structure): _fields_=[('d',C.c_int),('n',C.c_int),('r',C.c_int),('tipo',C.c_int),('c',C.c_float*3),('ru',C.c_float),('me',C.c_float),('nf',C.c_float),('em',C.c_float),('re',C.c_float)]
class Luz(C.Structure): _fields_=[('p',C.c_float*3),('r',C.c_float),('c',C.c_float*3),('dir',C.c_int)]
class Pl(C.Structure): _fields_=[('c',C.c_float*3),('r',C.c_float),('ex',C.c_float*3),('ey',C.c_float*3),('ez',C.c_float*3),('cor',C.c_float*3),('k',C.c_float*6),('tp',C.c_int),('t0',C.c_int),('t1',C.c_int),('t2',C.c_int)]
class Par(C.Structure): _fields_=[('o',C.c_float*3),('R',C.c_float*9),('f',C.c_float),('cz',C.c_float),('T',C.c_float),('raio',C.c_float),('fog',C.c_float),('amb',C.c_float*3),('nl',C.c_int),('W',C.c_int),('H',C.c_int),('k',C.c_int),('zera',C.c_int),('l',Luz*8),('vol',C.c_float),('ch',C.c_float),('sol',C.c_float*3),('si',C.c_float),('np',C.c_int),('p',Pl*4),('tvia',C.c_int),('est',C.c_float),('via',C.c_float),('VR',C.c_float*9),('seco',C.c_float),('lim',C.c_float),('agua',C.c_float),('ab',C.c_float*3),('ne',C.c_float*3),('cd',C.c_float*3),('c0',C.c_float),('c1',C.c_float),('kau',C.c_float),('topo',C.c_float),('on',C.c_float*4),('aor',C.c_float),('lk',C.c_float*4)]
NT=int(os.environ.get('NT','1'));L.ini(NT)
NAO=set(json.load(open(B+'k61/naousa.json'))) if os.environ.get('GALHOS') else set();_t={};MA=[];IX={}
def tex(p,lim=2048):
    if p is None or p in NAO: return -1
    if p not in _t:
        a=cv2.imread(B+p,-1 if p.endswith('.a.png') else 1);assert a is not None,p
        if max(a.shape)>lim: a=cv2.resize(a,None,fx=lim/max(a.shape),fy=lim/max(a.shape),interpolation=cv2.INTER_AREA)
        h,w=a.shape[:2];a=a[:h//8*8,:w//8*8];a=(a[...,::-1] if a.shape[2]==3 else a[...,[2,1,0,3]]).copy();_t[p]=L.textura(ptr(a),a.shape[1],a.shape[0],a.shape[2])
    return _t[p]
def mat(nome,d=None,n=None,r=None,c=(1,1,1),ru=1.,me=0.,nf=1.,em=0.,re=0.,tipo=0):
    if nome not in IX: IX[nome]=len(MA);MA.append(Mat(tex(d),tex(n),tex(r,1024),tipo,(C.c_float*3)(*c),ru,me,nf,em,re))
    return IX[nome]
def ph(nome,tx,**k): return mat(nome,f'ph/tx/{tx}_d.jpg',f'ph/tx/{tx}_n.jpg',f'ph/tx/{tx}_r.jpg',**k)
EV,EM,GV,GM=[],[],[],[]
def poe(v,m,vidro=False): v=np.asarray(v,np.float32).reshape(-1,3,8);(GV if vidro else EV).append(v);(GM if vidro else EM).append(np.full(len(v),m,np.int32))
def quad(O,U,V_,m,uv=(0,0,1,1),n=None,vidro=False,so=False):
    O,U,V_=[np.array(x,float) for x in(O,U,V_)];n=np.cross(U,V_) if n is None else np.array(n,float);n=n/np.linalg.norm(n);u0,v0,u1,v1=uv;P=[O,O+U,O+U+V_,O+V_];T=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)];v=np.array([[*P[i],*n,*T[i]] for i in(0,1,2,0,2,3)],np.float32)
    if so: return v.reshape(-1,3,8)
    poe(v,m,vidro)
def caixa(a,b,m,esc=1.,eixo=None,so=False):
    """bloco; textura em metros, veio ao longo do lado maior"""
    a,b=np.array(a,float),np.array(b,float);R=[]
    for ax in range(3):
        i,j=[k for k in range(3) if k!=ax];s=b-a
        if s[i]<s[j]: i,j=j,i
        for lado in(0,1):
            O=a.copy();O[ax]=(a,b)[lado][ax];U=np.zeros(3);V_=np.zeros(3);U[i]=s[i];V_[j]=s[j];n=np.zeros(3);n[ax]=1 if lado else -1;h=(a[0]*3.7+a[1]*7.1+a[2]*1.3+ax)%1;R.append(quad(O,U,V_,m,(h,h*3,h+s[i]/esc,h*3+s[j]/esc),n,so=True))
    R=np.concatenate(R)
    if so: return R
    poe(R,m)
_g={}
def gltf(nome):
    if nome in _g: return _g[nome]
    D=f'ph/{nome}/';j=json.load(open(B+D+'m.gltf'));bf=[np.fromfile(B+D+b['uri'],np.uint8) for b in j['buffers']];R=[]
    def ac(i): a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];t={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);assert v.get('byteStride',0) in(0,n*np.dtype(t).itemsize);return np.frombuffer(bf[v['buffer']].tobytes(),t,a['count']*n,o).reshape(-1,n)
    im=lambda k:D+j['images'][j['textures'][k['index']]['source']]['uri'] if k else None
    def rec(i,M):
        x=j['nodes'][i];T=np.eye(4);
        if 'matrix' in x: T=np.array(x['matrix']).reshape(4,4).T
        else:
            a,b,c,d=x.get('rotation',(0,0,0,1));R_=np.array([[1-2*(b*b+c*c),2*(a*b-c*d),2*(a*c+b*d)],[2*(a*b+c*d),1-2*(a*a+c*c),2*(b*c-a*d)],[2*(a*c-b*d),2*(b*c+a*d),1-2*(a*a+b*b)]]);T[:3,:3]=R_*np.array(x.get('scale',(1,1,1)));T[:3,3]=x.get('translation',(0,0,0))
        T=M@T
        if 'mesh' in x:
            for p in j['meshes'][x['mesh']]['primitives']:
                A=p['attributes'];v=ac(A['POSITION'])@T[:3,:3].T+T[:3,3];n=ac(A['NORMAL'])@np.linalg.inv(T[:3,:3]);n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9);t=ac(A['TEXCOORD_0']);ix=ac(p['indices']).ravel().astype(int);V=np.concatenate([v,n,t],1)[ix].reshape(-1,3,8).astype(np.float32);V[...,2]*=-1;V[...,5]*=-1;m=j['materials'][p['material']];q=m.get('pbrMetallicRoughness',{});R.append((m['name'],V,im(q.get('baseColorTexture')),im(m.get('normalTexture')),im(q.get('metallicRoughnessTexture')),q.get('metallicFactor',1.)))
        for k in x.get('children',()): rec(k,T)
    for i in j['scenes'][0]['nodes']: rec(i,np.eye(4))
    _g[nome]=R;return R
def roda(v,yaw=0.,esc=1.,pos=(0,0,0),pit=0.,rol=0.):
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw));R=np.array([[c,0,s],[0,1,0],[-s,0,c]]);a,b=math.cos(math.radians(pit)),math.sin(math.radians(pit));R=R@np.array([[1,0,0],[0,a,-b],[0,b,a]]);a,b=math.cos(math.radians(rol)),math.sin(math.radians(rol));R=R@np.array([[a,-b,0],[b,a,0],[0,0,1]]);e=np.broadcast_to(np.array(esc,float),3);w=np.array(v,np.float32);w[...,:3]=(v[...,:3]*e)@R.T+np.array(pos);n=(v[...,3:6]/e)@R.T;w[...,3:6]=n/(np.linalg.norm(n,axis=-1,keepdims=True)+1e-9);return w
def mg(nome,x,**k):
    """material de um pedaço de modelo"""
    n,_,d,nn,r,me=x;return mat('g_'+n+str(k.get('c','')),d,nn,r,**(dict(me=me if r and 'arm' in r else 0.,re=.8)|k))
def obj(nome,pos,yaw=0.,esc=1.,pula=(),pit=0.,rol=0.,so=False,**k):
    S_=[]
    for x in gltf(nome):
        if any(p in x[0] for p in pula): continue
        v=roda(x[1],yaw,esc,pos,pit,rol)
        if 'glass' in x[0]:
            if not so: poe(v,VID,True)
            continue
        m=mg(nome,x,**k)
        if so: S_.append((v,m))
        else: poe(v,m)
    return S_
def lat(P,n=14):
    """superfície de revolução: P=(y,r)"""
    a=np.linspace(0,2*np.pi,n+1);R=[]
    for (y0,r0),(y1,r1) in zip(P,P[1:]):
        for i in range(n):
            q=[(r0*math.cos(a[i]),y0,r0*math.sin(a[i])),(r0*math.cos(a[i+1]),y0,r0*math.sin(a[i+1])),(r1*math.cos(a[i+1]),y1,r1*math.sin(a[i+1])),(r1*math.cos(a[i]),y1,r1*math.sin(a[i]))];ny=(r0-r1)/(abs(y1-y0)+1e-5);nn=[np.array([math.cos(a[k]),ny,math.sin(a[k])])/math.hypot(1,ny) for k in(i,i+1,i+1,i)]
            R+=[[*q[k],*nn[k],0,0] for k in(0,1,2,0,2,3)]
    return np.array(R,np.float32).reshape(-1,3,8)
_cx,_cy=np.meshgrid(np.linspace(0,1,15),np.linspace(0,1,24))
def cortina(x0,x1,y0,y1,z,T,vento=.2,m=None,s=0.,abre=0.):
    """tecido pregueado que o vento empurra para dentro"""
    X=x0+(x1-x0)*_cx;k=(1-_cy);w=vento*k**1.4*(.6+.5*np.sin(T*1.9+s+_cx*2.1+_cy*2)+.25*np.sin(T*3.7+_cx*5));Z=z-.03-.035*np.sin(_cx*24+s+.4*np.sin(T+_cy*3))*(.5+.5*k)-w;X=X+abre*k*(.05*np.sin(T*1.3+_cy*4)+.03);Y=y0+(y1-y0)*_cy+.25*w;P=np.stack([X,Y,Z],-1);du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);n=np.cross(du,dv);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;G=np.concatenate([P,-n,np.stack([_cx*(x1-x0)*3,-_cy*(y1-y0)*3],-1)],-1);a,b,c,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];return np.stack([np.stack([a,b,c],2),np.stack([a,c,d],2)],2).reshape(-1,3,8).astype(np.float32),m

SETS={};_at=[None];_vd=[0]
def guarda(nome):
    """fecha um cenário fixo com tudo que foi posto até aqui"""
    SETS[nome]=[(np.concatenate(V).astype(np.float32) if V else np.zeros((0,3,8),np.float32),np.concatenate(M_).astype(np.int32) if M_ else np.zeros(0,np.int32)) for V,M_ in((EV,EM),(GV,GM))]
    for l in(EV,EM,GV,GM): l.clear()
def pronto(): _g.clear();a=(Mat*len(MA))(*MA);L.materiais(a,len(MA))
def usa(nome):
    if _at[0]==nome: return
    for q,(v,m) in enumerate(SETS[nome]): L.malha(q,ptr(v),ptr(m),len(m))
    _at[0]=nome
def base_(yaw,pit,rol=0):
    cy,sy,cp,sp=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)),math.cos(math.radians(pit)),math.sin(math.radians(pit));cr,sr=math.cos(math.radians(rol)),math.sin(math.radians(rol));return np.array([[cr,sr,0],[-sr,cr,0],[0,0,1]])@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])@np.array([[cy,0,-sy],[0,1,0],[sy,0,cy]])
def pla(tp,c,r,yaw=0,pit=0,rol=0,cor=(1,1,1),k=(0,)*6,t=(-1,-1,-1)):
    B_=base_(yaw,pit,rol);p=Pl();p.c[:]=c;p.r=r;p.ex[:]=B_[0];p.ey[:]=B_[1];p.ez[:]=B_[2];p.cor[:]=cor;p.k[:]=list(k)+[0]*(6-len(k));p.tp,(p.t0,p.t1,p.t2)=tp,t;return p
_en=[0]
def env(E):
    """céu que ilumina e aparece nos reflexos (lat-long, BGR); None desliga"""
    if E is None: L.envia(ptr(np.zeros(3,np.float32)),0,0) if _en[0] else None;_en[0]=0;return
    E=np.ascontiguousarray(E[...,::-1],np.float32);L.envia(ptr(E),E.shape[1],E.shape[0]);_en[0]=1
def quadro(cm,T,luzes,din=(),amb=(.01,.01,.01),fog=0.,raio=0.,vol=1.,w=1080,h=1920,k=0,zera=False,sol=(0,1,0),si=1.,disco=1.,pl=(),via=1.,est=1.,vr=np.eye(3),seco=0.,tvia=-1,lim=4000.,agua=0.,ab=(.15,.07,.06),ne=(.004,.03,.04),cone=((0,0,1),20.,9.),kau=1.,topo=16.,onda=(0,0,1e9),card=None):
    O=np.empty((h,w,3),np.float32);Z=np.empty((h,w),np.float32);p=Par();p.o[:]=[cm.o[0]/1000,-cm.o[1]/1000,cm.o[2]/1000]
    R=np.array(cm.R,float);p.R[:]=[R[0,0],-R[0,1],R[0,2],-R[1,0],R[1,1],-R[1,2],R[2,0],-R[2,1],R[2,2]]
    p.f=cm.f;p.cz=1e6;p.T=T;p.raio=raio;p.fog=fog;p.amb[:]=amb;p.nl=min(8,len(luzes));p.W=w;p.H=h;p.k=k;p.zera=int(zera);p.vol=vol;p.ch=disco;so=np.array(sol,float);so/=np.linalg.norm(so);p.sol[:]=so;p.si=si;p.tvia=tvia;p.est=est;p.via=via;p.VR[:]=np.array(vr,float).ravel();p.seco=seco;p.lim=lim;p.agua=agua;p.ab[:]=ab;p.ne[:]=ne;cd=np.array(cone[0],float);cd/=np.linalg.norm(cd);p.cd[:]=cd;p.c0=math.cos(math.radians(cone[1]));p.c1=math.cos(math.radians(cone[2]));p.kau=kau;p.topo=topo;p.on[:3]=onda[:3];p.aor=1.1;r_=np.array(p.R[:3]);u_=np.array(p.R[3:6]);f_=np.array(p.R[6:9]);lk=r_*.72*float(np.clip(r_[0]*2.5,-1,1))+u_*.52-f_*.46;p.lk[:3]=lk/np.linalg.norm(lk)
    p.np=len(pl)
    for i,q in enumerate(pl): p.p[i]=q
    for i,(a,c,r,d) in enumerate(luzes[:8]): a=np.array(a,float);a=a/np.linalg.norm(a) if d==1 else a;p.l[i]=Luz((C.c_float*3)(*a),r,(C.c_float*3)(*c),int(d))
    vd=[(x[0],x[1]) for x in din if np.isscalar(x[1]) and x[1] in(VID,CRS)];din=[x for x in din if not(np.isscalar(x[1]) and x[1] in(VID,CRS))]
    if vd or _vd[0]: g0,gm=SETS[_at[0]][1];gv=np.concatenate([g0,*[q[0] for q in vd]]).astype(np.float32);gm=np.concatenate([gm,*[np.full(len(q[0]),q[1],np.int32) for q in vd]]).astype(np.int32);L.malha(1,ptr(gv),ptr(gm),len(gm));_vd[0]=len(vd)
    if din: v=np.concatenate([x[0] for x in din]).astype(np.float32);m=np.concatenate([np.full(len(x[0]),x[1],np.int32) if np.isscalar(x[1]) else x[1] for x in din]).astype(np.int32)
    else: v=np.zeros((0,3,8),np.float32);m=np.zeros(0,np.int32)
    L.malha(2,ptr(v),ptr(m),len(m));p.cz=(card[1] if card else 1e6);L.quadro(ptr(O),ptr(Z),C.byref(p),ptr(card[0]) if card else None);global COB;COB=np.empty((h,w),np.float32);L.cobertura(ptr(COB));return O,Z
COB=None
VID=mat('vid',tipo=1,re=1.)
CRS=mat('cristal',tipo=1,re=1.25,me=1.)
