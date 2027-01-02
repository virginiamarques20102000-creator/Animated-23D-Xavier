"""cena3d.py — a casa da avó: geometria, materiais e chamada do motor em C++ (metros, y para cima, z para o fundo)"""
import ctypes as C,numpy as np,json,os,cv2,math
B='/tmp/claude-0/s/651813703852/scratchpad/nv/';L=C.CDLL(B+'k30/casa3d.so');ptr=lambda a:a.ctypes.data_as(C.c_void_p)
class Mat(C.Structure): _fields_=[('d',C.c_int),('n',C.c_int),('r',C.c_int),('tipo',C.c_int),('c',C.c_float*3),('ru',C.c_float),('me',C.c_float),('nf',C.c_float),('em',C.c_float),('re',C.c_float)]
class Luz(C.Structure): _fields_=[('p',C.c_float*3),('r',C.c_float),('c',C.c_float*3),('dir',C.c_int)]
class Par(C.Structure): _fields_=[('o',C.c_float*3),('R',C.c_float*9),('f',C.c_float),('cz',C.c_float),('T',C.c_float),('raio',C.c_float),('fog',C.c_float),('amb',C.c_float*3),('nl',C.c_int),('W',C.c_int),('H',C.c_int),('k',C.c_int),('zera',C.c_int),('l',Luz*4),('vol',C.c_float),('ch',C.c_float)]
NT=int(os.environ.get('NT','1'));L.ini(NT)
_t={};MA=[];IX={}
def tex(p,lim=2048):
    if p is None: return -1
    if p not in _t:
        a=cv2.imread(B+p);assert a is not None,p
        if max(a.shape)>lim: a=cv2.resize(a,None,fx=lim/max(a.shape),fy=lim/max(a.shape),interpolation=cv2.INTER_AREA)
        h,w=a.shape[:2];a=a[:h//8*8,:w//8*8,::-1].copy();_t[p]=L.textura(ptr(a),a.shape[1],a.shape[0],3)
    return _t[p]
def mat(nome,d=None,n=None,r=None,c=(1,1,1),ru=1.,me=0.,nf=1.,em=0.,re=0.,tipo=0):
    if nome not in IX: IX[nome]=len(MA);MA.append(Mat(tex(d),tex(n),tex(r),tipo,(C.c_float*3)(*c),ru,me,nf,em,re))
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
    n,_,d,nn,r,me=x;return mat('g_'+n,d,nn,r,**(dict(me=me if r and 'arm' in r else 0.,re=.8)|k))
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
VID=mat('vidro',c=(1,1,1),ru=.05,re=1.,tipo=1);JAN=mat('janela',ru=1.,re=.9,tipo=1)
PIS=ph('piso','old_wooden_floor_02',c=(.95,.80,.72),ru=.72,re=1.,nf=1.2);MAD=ph('mad','dark_wood',c=(.62,.46,.40),ru=.72,re=.8,nf=.9);PAR=mat('papel','k30/t/papel_d.png','k30/t/papel_n.png','k30/t/papel_r.png',c=(1.25,1.25,1.25),re=.5);REB=ph('reb','damaged_plaster',c=(.60,.56,.50));TIJ=ph('tij','damaged_plaster',c=(.12,.11,.11));TAP=mat('tap','k30/t/tapete_d.png','k30/t/tapete_n.png',c=(1.15,1.,1.),ru=.95,nf=.9);VEL=ph('vel','velour_velvet',c=(.30,.13,.16),ru=1.,tipo=3);PAN=ph('pan','quatrefoil_jacquard_fabric',c=(.0,.0,.0),tipo=3);LEN=mat('len',None,'ph/tx/quatrefoil_jacquard_fabric_n.jpg',c=(.52,.50,.46),ru=.95,tipo=3);CER=mat('cera',c=(.80,.70,.50),ru=.35,re=.5,tipo=4);BRA=mat('brasa',c=(1.,.55,.18),em=16.,tipo=2);PAV=mat('pavio',c=(.02,.02,.02));PET=mat('petala',c=(.42,.40,.38),ru=.95)
PD=3.05
def parede(O,U,H0,m,furos=(),esc=1.6,n=None):
    """parede vertical de O na direção U com furos (u0,y0,u1,y1); lambri de madeira embaixo já vem separado"""
    O,U=np.array(O,float),np.array(U,float);W=np.linalg.norm(U);e=U/W;us=sorted({0,W,*[f[0] for f in furos],*[f[2] for f in furos]});ys=sorted({0,H0,*[f[1] for f in furos],*[f[3] for f in furos]})
    for a,b in zip(us,us[1:]):
        for c,d in zip(ys,ys[1:]):
            if any(f[0]<=a and b<=f[2] and f[1]<=c and d<=f[3] for f in furos): continue
            quad(O+e*a+[0,c,0],e*(b-a),(0,d-c,0),m,(a/esc,-c/esc,b/esc,-d/esc),n)
def lambri(O,U,n,furos=(),h=.92):
    """lambri com almofadas em relevo, rodapé e friso"""
    O,U,n=[np.array(x,float) for x in(O,U,n)];W=np.linalg.norm(U);e=U/W;S_=[(0,W)]
    for f in furos: S_=[q for a,b in S_ for q in((a,min(b,f[0])),(max(a,f[1]),b)) if q[1]-q[0]>.02]
    def bl(a,b,y0,y1,p,p0=0.):
        x=O+e*a+n*p0+[0,y0,0];y=O+e*b+n*p+[0,y1,0];caixa(np.minimum(x,y),np.maximum(x,y),MAD,.8)
    for a,b in S_:
        bl(a,b,0,h,.012);bl(a,b,0,.15,.040);bl(a,b,.15,.175,.030);bl(a,b,h-.075,h-.02,.030);bl(a,b,h-.02,h+.02,.058);k=max(1,round((b-a)/.62));w=(b-a)/k
        for i in range(k+1): x=min(max(a+i*w,a+.04),b-.04);bl(x-.04,x+.04,.175,h-.075,.026)
        for i in range(k): x=a+i*w;bl(x+.085,x+w-.085,.24,h-.14,.024);bl(x+.115,x+w-.115,.27,h-.17,.034)
def sanca(O,U,n):
    O,U,n=[np.array(x,float) for x in(O,U,n)];
    for y0,y1,p in((PD-.05,PD,.13),(PD-.09,PD-.05,.09),(PD-.14,PD-.09,.05),(PD-.42,PD-.39,.025)): x=O+[0,y0,0];y=O+U+n*p+[0,y1,0];caixa(np.minimum(x,y),np.maximum(x,y),MAD,.8)
def janela(x0,x1,y0,y1,z,quebra=False,nx=2,ny=3):
    """janela na parede z: batente, travessas, vidros com chuva"""
    for a,b in(((x0-.09,y0-.09,z-.05),(x0,y1+.09,z+.16)),((x1,y0-.09,z-.05),(x1+.09,y1+.09,z+.16)),((x0-.09,y1,z-.05),(x1+.09,y1+.10,z+.16)),((x0-.13,y0-.09,z-.12),(x1+.13,y0,z+.16))): caixa(a,b,MAD,.8)
    w,h=(x1-x0)/nx,(y1-y0)/ny
    for i in range(1,nx): caixa((x0+i*w-.018,y0,z+.05),(x0+i*w+.018,y1,z+.09),MAD,.8)
    for i in range(1,ny): caixa((x0,y0+i*h-.018,z+.05),(x1,y0+i*h+.018,z+.09),MAD,.8)
    r=np.random.default_rng(4)
    for i in range(nx):
        for j in range(ny):
            a,b=x0+i*w,y0+j*h;uv=lambda x,y:(x-x0,y-y0)
            if quebra and (i,j)==(1,1):   # vidro quebrado: só os cacos presos na moldura
                P=[];n=18
                for k in range(n): t=k/n*4;s=int(t);q=t-s;P.append([(a+q*w,b),(a+w,b+q*h),(a+w-q*w,b+h),(a,b+h-q*h)][s])
                cx,cy=a+w*.52,b+h*.5
                for k in range(n):
                    p,q=np.array(P[k]),np.array(P[(k+1)%n]);m_=(p+q)/2;f=r.uniform(.12,.62);t=m_+(np.array([cx,cy])-m_)*f;poe(np.array([[*c_,z+.07,0,0,-1,*uv(*c_)] for c_ in(p,q,t)]),JAN,True)
            else: quad((a,b,z+.07),(w,0,0),(0,h,0),JAN,(*uv(a,b),*uv(a+w,b+h)),(0,0,-1),True)
# ================= corredor x -.95..95, z 0..9
CW=.95;CL=9.;F6=(7.35,1.60);QU={}
quad((-CW,0,0),(0,0,CL),(2*CW,0,0),PIS,(0,0,CL/1.7,2*CW/1.7),(0,1,0));quad((-CW,PD,0),(2*CW,0,0),(0,0,CL),REB,(0,0,1,4.5),(0,-1,0));quad((-.45,.012,.7),(.9,0,0),(0,0,7.6),TAP,(0,0,1,4.2),(0,1,0));caixa((-.45,.0,.7),(.45,.0118,8.3),TAP)
# abertura da moldura 6 na parede da esquerda
A6=(.56,.70);f6=(F6[0]-A6[0]/2,F6[1]-A6[1]/2,F6[0]+A6[0]/2,F6[1]+A6[1]/2)
parede((-CW,0,0),(0,0,CL),PD,PAR,[f6],n=(1,0,0));lambri((-CW,0,0),(0,0,CL),(1,0,0));sanca((-CW,0,0),(0,0,CL),(1,0,0))
PQ=(5.55,6.45)   # porta do quarto na parede da direita
parede((CW,0,0),(0,0,CL),PD,PAR,[(PQ[0],0,PQ[1],2.12)],n=(-1,0,0));lambri((CW,0,0),(0,0,CL),(-1,0,0),[(PQ[0]-.1,PQ[1]+.1)]);sanca((CW,0,0),(0,0,CL),(-1,0,0))
for a,b in(((PQ[0]-.1,0),(PQ[0],2.22)),((PQ[1],0),(PQ[1]+.1,2.22)),((PQ[0]-.1,2.12),(PQ[1]+.1,2.24))): caixa((CW-.05,a[1],a[0]),(CW+.2,b[1],b[0]),MAD,.8)
parede((-CW,0,CL),(2*CW,0,0),PD,PAR,[(.45,.98,1.45,2.55)],n=(0,0,-1));lambri((-CW,0,CL),(2*CW,0,0),(0,0,-1));sanca((-CW,0,CL),(2*CW,0,0),(0,0,-1));janela(-.5,.5,.98,2.55,CL,True)
ESC=ph('esc','damaged_plaster',c=(.022,.020,.022))
# vão escuro atrás do quadro 6
x0=-CW-3.6
for O,U,V_,n in(((x0,.2,6.6),(0,0,1.5),(0,2.6,0),(1,0,0)),((x0,.2,6.6),(3.6,0,0),(0,2.6,0),(0,0,1)),((x0,.2,8.1),(3.6,0,0),(0,2.6,0),(0,0,-1)),((x0,.2,6.6),(3.6,0,0),(0,0,1.5),(0,1,0)),((x0,2.8,6.6),(3.6,0,0),(0,0,1.5),(0,-1,0))): quad(O,U,V_,ESC,(0,0,1,1.6),n)
t=.10;[caixa(a,b,TIJ,1.5) for a,b in(((-CW-t,f6[1]-.05,f6[0]-.05),(-CW-.002,f6[1],f6[2]+.05)),((-CW-t,f6[3],f6[0]-.05),(-CW-.002,f6[3]+.05,f6[2]+.05)),((-CW-t,f6[1],f6[0]-.05),(-CW-.002,f6[3],f6[0])),((-CW-t,f6[1],f6[2]),(-CW-.002,f6[3],f6[2]+.05)))]
def moldura(nome,z,y,W,H_,foto=None,vidro=True,rol=0.,re=1.):
    """pendura a moldura na parede da esquerda; W,H_ = tamanho da abertura"""
    G_=gltf(nome);cv=[x for x in G_ if 'canvas' in x[0] or 'artwork' in x[0]][0][1];a,b=cv[...,:3].reshape(-1,3).min(0),cv[...,:3].reshape(-1,3).max(0);w,h=b[0]-a[0],b[1]-a[1];ce=(a+b)/2;rr=90 if (w>h)!=(W>H_) else 0
    if rr: ex=(H_/w,W/h,1.4)
    else: ex=(W/w,H_/h,1.4)
    for x in G_:
        if any(k in x[0] for k in('canvas','artwork','glass')): continue
        v=np.array(x[1]);v[...,:3]-=[ce[0],ce[1],0]
        if foto is None:   # tira a tábua de trás: o vão fica aberto
            t=v[...,:2];gx,gy=np.meshgrid(np.linspace(-.46,.46,9)*w,np.linspace(-.46,.46,9)*h);Pq=np.stack([gx.ravel(),gy.ravel()],-1);cz=lambda a,b,c:(b[...,0]-a[...,0])*(c[...,1]-a[...,1])-(b[...,1]-a[...,1])*(c[...,0]-a[...,0]);k0,k1,k2=[cz(t[:,i][:,None],t[:,(i+1)%3][:,None],Pq[None]) for i in range(3)];de=(((k0>0)&(k1>0)&(k2>0))|((k0<0)&(k1<0)&(k2<0))).any(1)|(np.abs(t.mean(1))<np.array([w,h])*.46).all(1);v=v[~de]
        v=roda(v,0,ex)
        if rr: v=roda(v,rol=90)
        v=roda(v,rol=rol)*np.array([1,1,.55]+[1]*(v.shape[-1]-3));poe(roda(v,-90,1.,(-CW+.004,y,z)),mg(nome,x,re=re))
    if foto:
        c,s=math.cos(math.radians(rol)),math.sin(math.radians(rol));e=lambda u,q:np.array([-CW+.022,y+u*s+q*c,z+(u*c-q*s)]);w,h=W/2*1.03,H_/2*1.03;O=e(-w,h);U=e(w,h)-O;V_=e(-w,-h)-O;quad(O,U,V_,mat('f_'+foto,f'k30/t/{foto}_d.png',f'k30/t/{foto}_n.png',c=(1.25,1.2,1.15),ru=.5,re=.35),n=(1,0,0))
        if vidro: O=O+[.016,0,0];quad(O,U,V_,VID,n=(1,0,0),vidro=True)
    QU[foto or 'seis']=(z,y,W,H_)
moldura('fancy_picture_frame_02',1.55,1.66,.44,.58,'avo');moldura('hanging_picture_frame_01',2.72,1.60,.40,.54,'celia');moldura('fancy_picture_frame_01',3.85,1.68,.38,.50,'primo1',rol=1.5);moldura('hanging_picture_frame_03',4.92,1.58,.36,.48,'primo2');moldura('fancy_picture_frame_02',6.05,1.64,.42,.55,'padrinho',rol=-1.);moldura('fancy_picture_frame_02',F6[0],F6[1],A6[0]+.02,A6[1]+.02,None)
obj('ClassicConsole_01',(CW-.24,0,3.3),90,(.8,.9,.8));obj('antique_ceramic_vase_01',(CW-.26,.855,2.95),0,.8);obj('GothicCommode_01',(CW-.27,.12,7.7),90,(.72,.82,.8))
# ================= sala x -2.8..2.8, z -6.2..0
SX,SZ=2.8,6.2
quad((-SX,0,-SZ),(0,0,SZ),(2*SX,0,0),PIS,(0,0,SZ/1.7,2*SX/1.7),(0,1,0));quad((-SX,PD,-SZ),(2*SX,0,0),(0,0,SZ),REB,(0,0,2.4,2.6),(0,-1,0))
parede((-SX,0,0),(2*SX,0,0),PD,PAR,[(SX-.75,0,SX+.75,2.45)],n=(0,0,-1));lambri((-SX,0,0),(2*SX,0,0),(0,0,-1),[(SX-.87,SX+.87)]);sanca((-SX,0,0),(2*SX,0,0),(0,0,-1))
for a,b in(((-.87,0,-.06),(-.75,2.57,.12)),((.75,0,-.06),(.87,2.57,.12)),((-.87,2.45,-.06),(.87,2.60,.12)),((-.95,0,.0),(-.75,2.45,.1)),((.75,0,.0),(.95,2.45,.1))): caixa(a,b,MAD,.8)
JS=(-3.4,-2.2)
parede((-SX,0,-SZ),(0,0,SZ),PD,PAR,[(SZ+JS[0],.9,SZ+JS[1],2.5)],n=(1,0,0));lambri((-SX,0,-SZ),(0,0,SZ),(1,0,0),[(SZ+JS[0]-.0,SZ+JS[1]+.0)]);parede((SX,0,-SZ),(0,0,SZ),PD,PAR,n=(-1,0,0));lambri((SX,0,-SZ),(0,0,SZ),(-1,0,0));parede((-SX,0,-SZ),(2*SX,0,0),PD,PAR,n=(0,0,1));lambri((-SX,0,-SZ),(2*SX,0,0),(0,0,1))
[sanca(*q) for q in(((-SX,0,-SZ),(0,0,SZ),(1,0,0)),((SX,0,-SZ),(0,0,SZ),(-1,0,0)),((-SX,0,-SZ),(2*SX,0,0),(0,0,1)))]
caixa((-SX-.02,0,JS[0]),(-SX+.012,.9,JS[1]),MAD,.8)
for a,b in(((.8,JS[0]-.08),(2.6,JS[0])),((.8,JS[1]),(2.6,JS[1]+.08)),((.8,JS[0]-.1),(.9,JS[1]+.1)),((2.5,JS[0]-.08),(2.6,JS[1]+.08)),((.9,(JS[0]+JS[1])/2-.02),(2.5,(JS[0]+JS[1])/2+.02)),((1.68,JS[0]),(1.72,JS[1]))): caixa((-SX-.12,a[0],a[1]),(-SX+.05,b[0],b[1]),MAD,.8)
quad((-SX-.05,.9,JS[0]),(0,0,JS[1]-JS[0]),(0,1.6,0),JAN,(0,0,1.2,1.6),(1,0,0),True)
obj('vintage_grandfather_clock_01',(1.55,.12,-.24),0,1.);obj('Sofa_01',(-1.75,0,-.62),0,1.15);CADEIRA=obj('Rockingchair_01',(0,0,0),0,1.12,so=True);obj('ornate_mirror_01',(-1.75,1.85,-.03),0,1.35);obj('Chandelier_02',(0.3,1.75,-2.4),20,1.35);[obj('cardboard_box_01',p,y,e) for p,y,e in(((1.45,.23,-1.35),12,1.25),((1.55,.63,-1.4),-20,1.05),((2.1,.23,-1.0),75,1.2),((-.98,.23,-1.9),-15,1.25))];obj('vintage_suitcase',(-.95,.70,-1.88),30,1.1,pit=90);quad((-1.6,.010,-4.4),(3.2,0,0),(0,0,2.6),TAP,(0,0,2,1.),(0,1,0))
# ================= quarto x 1.15..4.6, z 4.4..9
Q0,Q1,Z0=CW+.2,4.6,4.4
quad((Q0,0,Z0),(0,0,CL-Z0),(Q1-Q0,0,0),PIS,(0,0,(CL-Z0)/1.7,(Q1-Q0)/1.7),(0,1,0));quad((Q0,PD,Z0),(Q1-Q0,0,0),(0,0,CL-Z0),REB,(0,0,1.5,2),(0,-1,0))
JQ=(1.62,2.50);parede((Q0,0,CL),(Q1-Q0,0,0),PD,PAR,[(JQ[0]-Q0,.95,JQ[1]-Q0,2.5)],n=(0,0,-1));lambri((Q0,0,CL),(Q1-Q0,0,0),(0,0,-1));sanca((Q0,0,CL),(Q1-Q0,0,0),(0,0,-1));janela(JQ[0],JQ[1],.95,2.5,CL)
parede((Q1,0,Z0),(0,0,CL-Z0),PD,PAR,n=(-1,0,0));lambri((Q1,0,Z0),(0,0,CL-Z0),(-1,0,0));sanca((Q1,0,Z0),(0,0,CL-Z0),(-1,0,0));parede((Q0,0,Z0),(Q1-Q0,0,0),PD,PAR,n=(0,0,1));parede((Q0,0,Z0),(0,0,CL-Z0),PD,PAR,[(PQ[0]-Z0,0,PQ[1]-Z0,2.12)],n=(1,0,0));lambri((Q0,0,Z0),(0,0,CL-Z0),(1,0,0),[(PQ[0]-Z0-.05,PQ[1]-Z0+.05)])
obj('GothicBed_01',(3.45,0,7.85),0,1.12);obj('ClassicNightstand_01',(2.42,0,8.62),0,.9);obj('mantel_clock_01',(2.52,.68,8.66),-8,1.);quad((1.75,.010,5.2),(1.7,0,0),(0,0,2.6),TAP,(0,0,1,1.5),(0,1,0))
def _marca():
    if os.path.exists(B+'k30/t/marca.png'): return quad((-CW+.0025,1.98,6.55),(0,0,.40),(0,-.40,0),0,(0,0,1,1),(1,0,0),so=True),mat('marca','k30/t/marca.png',c=(1.25,1.25,1.25),ru=.5,re=.5)
    al=np.load(B+'k30/t/mao.npy');I=cv2.imread(B+'k30/t/papel_d.png').astype(np.float32);S=I.shape[0];z0,y1,L_=6.55,1.98,.40;n=int(L_/1.6*S);xi=int((z0/1.6)%1*S);yi=int((-y1/1.6)%1*S);ix=np.arange(n);q=I[np.ix_((yi+ix)%S,(xi+ix)%S)];q=cv2.resize(q,(512,512),interpolation=cv2.INTER_CUBIC);m=np.zeros((512,512),np.float32)
    for cx,cy,an,e,f in((150,170,-14,.50,1.),(330,300,18,.52,.9)): M_=cv2.getRotationMatrix2D((256,256),-an,e);M_[:,2]+=[cx-256,cy-256];m=np.maximum(m,f*cv2.warpAffine(al,M_,(512,512)))
    for k in range(1,60): pass
    m=np.maximum(m,.55*cv2.blur(np.roll(m,60,0),(1,121)));q=q*(1-.94*np.clip(m*1.25,0,1))[...,None]+np.array([3,4,10],np.float32)*m[...,None];cv2.imwrite(B+'k30/t/marca.png',np.clip(q,0,255).astype(np.uint8))
    return quad((-CW+.0025,y1,z0),(0,0,L_),(0,-L_,0),0,(0,0,1,1),(1,0,0),so=True),mat('marca','k30/t/marca.png',c=(1.25,1.25,1.25),ru=.5,re=.5)
MARCA=_marca()
caixa((.93,-.05,5.45),(1.17,.012,6.55),MAD,.8);caixa((.955,2.12,5.45),(1.145,2.30,6.55),MAD,.8);caixa((.955,0,5.40),(1.145,2.2,5.548),MAD,.8);caixa((.955,0,6.452),(1.145,2.2,6.6),MAD,.8)
# telhado e fechamento: sem fresta de luz entre os cômodos
quad((-2.8,PD+.06,-6.2),(7.4,0,0),(0,0,15.2),TIJ,(0,0,4,8),(0,-1,0));quad((.94,0,9.02),(.24,0,0),(0,PD+.06,0),TIJ,(0,0,.2,1),(0,0,-1));quad((.94,0,4.38),(3.7,0,0),(0,PD+.06,0),TIJ,(0,0,2,1),(0,0,-1));quad((-2.8,0,.13),(1.84,0,0),(0,PD+.06,0),TIJ,(0,0,1,1),(0,0,-1));quad((.96,0,.13),(1.84,0,0),(0,PD+.06,0),TIJ,(0,0,1,1),(0,0,-1))
# ---------------- vela (dinâmica)
CAST=[(v,m) for v,m in obj('wooden_candlestick',(0,0,0),so=True)]
def lat(P,n=14):
    """superfície de revolução: P=(y,r)"""
    a=np.linspace(0,2*np.pi,n+1);R=[]
    for (y0,r0),(y1,r1) in zip(P,P[1:]):
        for i in range(n):
            q=[(r0*math.cos(a[i]),y0,r0*math.sin(a[i])),(r0*math.cos(a[i+1]),y0,r0*math.sin(a[i+1])),(r1*math.cos(a[i+1]),y1,r1*math.sin(a[i+1])),(r1*math.cos(a[i]),y1,r1*math.sin(a[i]))];ny=(r0-r1)/(abs(y1-y0)+1e-5);nn=[np.array([math.cos(a[k]),ny,math.sin(a[k])])/math.hypot(1,ny) for k in(i,i+1,i+1,i)]
            R+=[[*q[k],*nn[k],0,0] for k in(0,1,2,0,2,3)]
    return np.array(R,np.float32).reshape(-1,3,8)
def vela(p,T,acesa=1.,esc=1.,s=0.,cera=.13,inc=0.):
    """castiçal com vela; devolve malha e ponto da chama"""
    x,y,z=p;R=[(roda(v,0,esc,p,rol=inc),m) for v,m in CAST];h=.20*esc;R.append((roda(lat([(0,.0135),(cera*.75,.0128),(cera*.93,.0132),(cera,.0110),(cera-.004,.0)]),0,esc,(x,y+h,z)),CER))
    for k,(a,l) in enumerate(((.6,.05),(2.4,.075),(4.4,.035))): R.append((roda(lat([(0,.0012),(-l*.5,.0026),(-l*.93,.0036),(-l,.0)],7),0,esc,(x+.0125*esc*math.cos(a),y+h+(cera-.004)*esc,z+.0125*esc*math.sin(a))),CER))
    R.append((roda(lat([(0,.0013),(.013,.0010)],6),0,esc,(x,y+h+cera*esc-.004,z)),PAV));f=np.array([x,y+h+(cera+.030)*esc,z])
    if acesa>.02:
        w=lambda a,b:math.sin(T*a+s)*math.sin(T*b+1.3*s);l=.052*esc*(1+.16*w(9,5.3))*acesa**.5;v=lat([(0,.0010),(l*.12,.0062),(l*.30,.0078),(l*.55,.0055),(l*.8,.0022),(l,.0)],12);k=v[...,1]/l;v[...,0]+=(.004*w(5,3.1)+.0015*w(17,11))*k*k*3;v[...,2]+=.003*w(4.1,6.3)*k*k*3;R.append((roda(v,0,1.,(x,y+h+cera*esc+.004,z)),BRA));f=np.array([x+.003*w(5,3.1),y+h+cera*esc+.004+l*.45,z])
    return R,f
_cx,_cy=np.meshgrid(np.linspace(0,1,15),np.linspace(0,1,24))
def cortina(x0,x1,y0,y1,z,T,vento=.2,m=None,s=0.,abre=0.):
    """tecido pregueado que o vento empurra para dentro"""
    X=x0+(x1-x0)*_cx;k=(1-_cy);w=vento*k**1.4*(.6+.5*np.sin(T*1.9+s+_cx*2.1+_cy*2)+.25*np.sin(T*3.7+_cx*5));Z=z-.03-.035*np.sin(_cx*24+s+.4*np.sin(T+_cy*3))*(.5+.5*k)-w;X=X+abre*k*(.05*np.sin(T*1.3+_cy*4)+.03);Y=y0+(y1-y0)*_cy+.25*w;P=np.stack([X,Y,Z],-1);du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);n=np.cross(du,dv);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;G=np.concatenate([P,-n,np.stack([_cx*(x1-x0)*3,-_cy*(y1-y0)*3],-1)],-1);a,b,c,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];return np.stack([np.stack([a,b,c],2),np.stack([a,c,d],2)],2).reshape(-1,3,8).astype(np.float32),m if m is not None else VEL
import atexit
def pronto():
    a=(Mat*len(MA))(*MA);L.materiais(a,len(MA))
    for q,(V,M_) in enumerate(((EV,EM),(GV,GM))): v=np.concatenate(V).astype(np.float32);m=np.concatenate(M_).astype(np.int32);L.malha(q,ptr(v),ptr(m),len(m))
_ult={'k':-9}
def quadro(cm,T,luzes,din=(),amb=(.010,.014,.024),fog=.05,raio=0.,vol=1.,w=1080,h=1920,k=0,zera=False,carta=None,cz=1e6):
    """cm=Cam3 (mm, y para baixo); luzes=[(p,cor,raio,dir)]"""
    O=np.empty((h,w,3),np.float32);Z=np.empty((h,w),np.float32);p=Par();p.o[:]=[cm.o[0]/1000,-cm.o[1]/1000,cm.o[2]/1000]
    R=np.array(cm.R,float);p.R[:]=[R[0,0],-R[0,1],R[0,2],-R[1,0],R[1,1],-R[1,2],R[2,0],-R[2,1],R[2,2]]
    p.f=cm.f;p.cz=cz/1000;p.T=T;p.raio=raio;p.fog=fog;p.amb[:]=amb;p.nl=min(4,len(luzes));p.W=w;p.H=h;p.k=k;p.zera=int(zera);p.vol=vol
    for i,(a,c,r,d) in enumerate(luzes[:4]): a=np.array(a,float);a=a/np.linalg.norm(a) if d else a;p.l[i]=Luz((C.c_float*3)(*a),r,(C.c_float*3)(*c),int(d))
    if din: v=np.concatenate([x[0] for x in din]).astype(np.float32);m=np.concatenate([np.full(len(x[0]),x[1],np.int32) for x in din])
    else: v=np.zeros((0,3,8),np.float32);m=np.zeros(0,np.int32)
    L.malha(2,ptr(v),ptr(m),len(m));L.quadro(ptr(O),ptr(Z),C.byref(p),None if carta is None else ptr(carta));return O,Z
