"""filme2.py PASTA k n [cenas] | PASTA q s1 s2... — "O rei acordou" (parte 2), 24 qps, 1080x1920"""
import sys,os,time;B_='/tmp/claude-0/s/651813703852/scratchpad';sys.path[:0]=[B_+'/p2',B_+'/k3'];av=sys.argv;sys.argv=av[:1]
from luz import *
import filme3 as K3
from filme3 import Cam,atua,mundo,dur
from motor import *
from filme import tela,luzes,vela,zoomb,lamina
from functools import lru_cache
import desenho as DS,luz as LZ_
from filme import vira,cabeca,respira_
FIM=58.0;N=int(FIM*FPS);PX=os.getpid()
CENAS=[('acorda',0,1.55),('quarto',1.55,4.1),('vila',4.1,5.95),('gente_',5.95,7.9),('lua',7.9,11.0),('salao',11.0,14.4),('entende',14.4,17.3),('rua',17.3,20.5),('moca1',20.5,23.7),('pergunta',23.7,25.75),('maos',25.75,28.8),('corre1',28.8,32.0),('corre2',32.0,35.05),('cai',35.05,38.35),('segura',38.35,41.3),('duvida',41.3,47.1),('fala_',47.1,51.8),('olhos',51.8,54.55),('some_',54.55,55.6)]
GIRO=dict(vila=1.57,lua=1.57,salao=0,rua=0,corre1=0,corre2=0,cai=1.57,duvida=0)
FRIO=(255,205,160);QUENTE=(120,185,255);BR=np.array([90,170,255],np.float32)
@lru_cache(None)
def arte2(n):
    for q in (f'x_{n}_1',f'{n}_1'):
        p=f'{B_}/p2/a/{q}.png'
        if os.path.exists(p): a=cv2.imread(p);return cv2.resize(a,(1536,2688),interpolation=cv2.INTER_CUBIC).astype(np.float32) if a.shape[1]!=1536 else a.astype(np.float32)
    return arte2('quarto')
@lru_cache(None)
def noite(n,k=.80):
    a=arte2(n);l=a.mean(2,keepdims=True);return np.clip(a*np.array([.98,.80,.74],np.float32)*k-6*(1-l/255),0,255)
@lru_cache(None)
def vz(k=.45):
    """o que sobrou do mundo: névoa, brasas e pedaços da paisagem"""
    return desfaz(np.clip(arte2('vazio')*np.array([.72,.52,.40],np.float32),0,255),k,21,vazio=(58,38,22),fogo=.8)
@lru_cache(None)
def ruido(sem,blk=0):
    """mapa 0..1 que diz quando cada pedaço vira cinza"""
    G=np.random.RandomState(sem);n=sum(cv2.resize(G.rand(int(h*1.75),h).astype(np.float32),(1536,2688),interpolation=cv2.INTER_CUBIC)*w for h,w in((4,.9),(11,.55),(34,.30),(120,.20),(420,.10)));r=np.argsort(np.argsort(n[::4,::4].ravel())).reshape(672,384).astype(np.float32)/(672*384);return cv2.resize(r,(1536,2688),interpolation=cv2.INTER_CUBIC)
def desfaz(i,k,sem=1,vies=None,vazio=(44,30,20),fogo=1.):
    """a imagem se desfaz: borda em brasa, resto vira vazio frio"""
    if k<=0: return i
    m=ruido(sem);m=m if vies is None else np.clip(m*.45+vies*.55,0,1);d=m-k*1.08+.02;a=np.clip(d/.010,0,1)[...,None];g=np.exp(-np.clip(d,0,1)/.022)*(d>-.004);g=(g+.35*np.exp(-np.abs(d)/.05))[...,None]*fogo*min(1,k*8);esc=np.clip(d/.10,.25,1)[...,None]
    return i*esc*a+(np.array(vazio,np.float32)+i*.05)*(1-a)+g*np.array([40,120,255],np.float32)*1.15
_B=np.random.RandomState(11).rand(420,7).astype(np.float32)
def brasas(o,t,k=1.,n=200,v=.16,dx=.05,cor=(70,150,255),tam=1.,cinza=.5):
    """cinzas e brasas no vento, com rastro e três profundidades"""
    m=np.zeros((H,W),np.uint8);c=np.zeros((H,W),np.uint8);f=np.zeros((H//4,W//4),np.uint8)
    for x0,y0,z,a,b,p,q in _B[:n]:
        e=.35+z*z*1.5;x=((x0+dx*t*e*2.2+.02*math.sin(t*1.7*e+a*6))%1.2-.1)*W;y=((y0-v*t*e+.012*math.sin(t*2.3+b*6))%1.15-.07)*H;vx,vy=dx*e*2.2*W/24*.9+math.cos(t*1.7*e+a*6)*1.2,-v*e*H/24*.9;l=(.55+.45*math.sin(t*7*(.5+b)+p*6));r=max(1,int(e*2.1*tam))
        if z>.93: cv2.circle(f,(int(x/4),int(y/4)),int(4+7*q),int(150*l),-1,cv2.LINE_AA)
        elif q<cinza: cv2.ellipse(c,(int(x),int(y)),(int(r*2.0+1),max(1,int(r*(.4+abs(math.sin(t*3+p*6)))))),p*360+t*120*(a-.5),0,360,int(150+90*b),-1,cv2.LINE_AA)
        else: cv2.line(m,(int(x-vx*.6),int(y-vy*.6)),(int(x+vx*.6),int(y+vy*.6)),int(255*l),r,cv2.LINE_AA)
    m=m.astype(np.float32)/255;g=cv2.resize(cv2.GaussianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),3.2),(W,H))*2.2;c=(cv2.GaussianBlur(c,(0,0),.7).astype(np.float32)/255*.75*min(1,k))[...,None];o=o*(1-c)+np.array([92,84,82],np.float32)*c
    F_=cv2.resize(cv2.GaussianBlur(f,(0,0),2.2),(W,H)).astype(np.float32)/255;return o+((m*1.1+g)*k)[...,None]*np.array(cor,np.float32)*1.25+(F_*k*.30)[...,None]*np.array(cor,np.float32)
def halo(o,x,y,r,k,cor=(90,170,255)): d=((GX-x)**2+(GY-y)**2)/(r*r);return o+((np.exp(-d*6)*.9+.35/(1+d*9))*k)[...,None]*np.array(cor,np.float32)
def fumo(o,t,cor=(120,92,66),k=.5,y0=.45,y1=1.05,v=30): return nevoa(o,t,cor,k,y0,y1,v)
# --- elenco
_E={}
def heroi(n):
    if n not in _E: _E[n]=dict(rei=lambda:Heroi('rei','rei',cab='long01',extra=('Full_beard','Moustache'),tomcab=(.9,.88,.85,.06,4.5),etnia='asian',idade='old',magro=.6,tom=(.95,.98,1.)),moca=lambda:Heroi('moca','moca',cab='long01',tomcab=(.2,.18,.2,.4,.16),genero='female',etnia='asian',idade='young',magro=.5,tom=(1,.96,.94)),sam=lambda:Heroi('sam','sam',cab='ponytail01',tomcab=(.2,.18,.2,.4,.2),etnia='asian',idade='young',magro=.5,tom=(.95,.88,.82)))[n]()
    if not hasattr(_E[n],'fora'): _E[n].sem_cabeca()
    return _E[n]
class Lanterna:
    def __init__(s):
        s.o=[];pr=metal('lferro','#1a1210');m=bpy.data.materials.new('papel');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(.9,.5,.2,1);p.inputs['Emission Color'].default_value=(1.,.50,.16,1);p.inputs['Emission Strength'].default_value=1.15
        def faz(n,V,F,m_): me=bpy.data.meshes.new(n);me.from_pydata(V.tolist(),[],F);o=bpy.data.objects.new(n,me);C.collection.objects.link(o);me.materials.append(m_);liso(o);o.visible_shadow=False;s.o.append(o)
        th=np.linspace(0,2*np.pi,28,endpoint=False);A=[np.stack([np.sin(th)*r,np.cos(th)*r,np.full(28,z)],1) for z,r in[(-.33+.20*q,(.045+.032*math.sin(math.pi*q)**.7)*(1-.05*((i%2)))) for i,q in enumerate(np.linspace(0,1,17))]];V,F=tubo(A,(1,1));faz('papel',V,F,m)
        for z in(-.335,-.125): V,F=tubo([np.stack([np.sin(th)*.050,np.cos(th)*.050,np.full(28,z+h)],1) for h in(-.008,.010)],(1,1));faz(f'aro{z}',V,F,pr)
        V,F=tubo([np.stack([np.sin(th)*.0025,np.cos(th)*.0025,np.full(28,h)],1) for h in(-.12,.01)],(1,1));faz('fio',V,F,pr)
    def poe(s,p,t):
        M=Matrix.Translation(p)@Matrix.Rotation(.10*math.sin(t*3.1),4,'X')@Matrix.Rotation(.12*math.sin(t*2.6+1),4,'Y');s.c=np.array(M@Vector((0,0,-.23)))
        for o in s.o: o.matrix_world=M
    def mostra(s,v): [setattr(o,'hide_render',not v) for o in s.o]
LT=[None]
def pes(c,y,p=(0,0,0)):
    """desce ou sobe o quadro até o ponto do chão p cair na altura y da tela"""
    d=y-c.proj(p)[1]/H;T3.cam.data.shift_y+=d;c.hor+=d;return c
class Cena:
    quem=();vento=(1,0,0);lant=False;costas=False;mangas={};tomc=(.90,.86,.88);lado=1;inv=()
    def est(s,n,t): return (0.,0.,0.,0.) if n=='moca' else (1.,0.,0.,.6)
    def __init__(s,D,ini): s.D=D;s.ini=ini;s.g={n:heroi(n) for n in s.quem};[g.reinicia() for g in s.g.values()];[g.arregaca(l,s.mangas.get(n+l,1.)) for n,g in s.g.items() for l in 'LR']
    def poses(s,t): return {}
    def rosto(s,t): return {}
    def ajusta(s,n,g,t): pass
    def junta(s,t): pass
    def passo(s,t,dt=1/24):
        R=s.rosto(t)
        for g in s.g.values(): g.des=0.
        for n,(m,seq) in s.poses(t).items(): g=s.g[n];[setattr(b_,'matrix_basis',Matrix.Identity(4)) for b_ in g.r.o.pose.bones];atua(g,t,seq,.25);s.ajusta(n,g,t);g.cara(**R.get(n,{}));g.pousa(m,dt,s.vento)
        s.junta(t)
    def mostra(s):
        for n,g in _E.items():
            g.mostra(n in s.quem)
            if n in s.quem and not s.costas: [setattr(p['o'],'hide_render',True) for p in g.fora]
        LT[0].mostra(s.lant)
def sombra(o,cam,gs,k=.6,L=(.3,.5),bor=9):
    m=np.zeros((H//4,W//4),np.uint8)
    for g in gs:
        for p in g.pecas:
            n=len(p['V']);X=np.empty(n*3,np.float32);p['o'].data.vertices.foreach_get('co',X);X=X.reshape(-1,3);z=np.maximum(X[:,2],0);q=cam.proj(np.c_[X[:,0]+z*L[0],X[:,1]+z*L[1],np.zeros(n)])/4;q=q[(q[:,0]>1)&(q[:,1]>1)&(q[:,0]<W//4-1)&(q[:,1]<H//4-1)].astype(int);m[q[:,1],q[:,0]]=255
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)));m=cv2.resize(cv2.GaussianBlur(m,(0,0),bor/4),(W,H)).astype(np.float32)/255;return o*(1-m[...,None]*k)
def cola_cabecas(cn,t,im,a):
    """põe a cabeça desenhada em cima do pescoço: posição, tamanho, giro e inclinação vêm do osso"""
    if cn.costas or not cn.quem: return im,a
    M=np.array(T3.cam.matrix_world);Mi=np.linalg.inv(M);f=T3.cam.data.lens/36*H;sy=T3.cam.data.shift_y;sx=T3.cam.data.shift_x;L=[]
    def pj(p): q=Mi[:3,:3]@p+Mi[:3,3];z=-q[2];return np.array([W/2+q[0]/z*f-sx*H,H/2-(q[1]/z*f-sy*H)]),z
    for n in cn.quem:
        g=cn.g[n];ds=getattr(g,'des',0.);e=g.ponto('head',g.olho)+ds;up=g.ponto('head',g.olho+np.array([0,0,.12]))+ds;fw=g.ponto('head',g.olho+np.array([0,-1.,0]))+ds-e;(p,z),(u,_)=pj(e),pj(up);L.append((z,n,p,u-p,float(fw@M[:3,0]),float(fw@M[:3,1])))
    Z=LZ_.ZM[0]
    for z,n,p,u,yw,pt in sorted(L,key=lambda x:-x[0]):
        i,al=DS.cabeca_solta(n,tuple(round(float(v),1) for v in cn.est(n,t)));fl=-1 if n in cn.inv else 1;yw=yw*fl-DS.BASE[n];ox,oy=np.array(DS.OLHO[n])/2.;i,al=vira(i,al,float(np.clip(yw*1.5,-1.1,1.1)),float(np.clip(-pt*1.2,-.9,.9)),c=(ox,oy+40),r=(170,330),nariz=(ox+(8 if n=='rei' else 20),oy+100),k=30);e=f/z/(DS.PM[n]/2);an=math.atan2(u[0],-u[1]);c_,s_=math.cos(an)*e,math.sin(an)*e;A=np.array([[c_*fl,-s_,0],[s_*fl,c_,0]],np.float32);A[:,2]=p-A[:,:2]@np.array([ox,oy])
        S_=cn.tomc;yy,xx=np.mgrid[:i.shape[0],:i.shape[1]].astype(np.float32);so=1/(1+np.exp(((xx-ox)*cn.lado*fl+22*np.sin(yy/70.)+20)/7));i=i*(np.array(S_,np.float32)*(1-.30*so[...,None]));fg=cv2.INTER_AREA if e<.6 else cv2.INTER_LINEAR;q=cv2.warpAffine(i*al[...,None],A,(W,H),flags=fg);m=cv2.warpAffine(al,A,(W,H),flags=fg);fr=cv2.GaussianBlur((Z<z-.20).astype(np.float32),(0,0),1.);m=m*(1-fr);q=q*(1-fr[...,None]);a2=m+a*(1-m);im=(q+im*(a*(1-m))[...,None])/np.maximum(a2,1e-3)[...,None];a=a2
    return im.astype(np.float32),a
CN=[None,0.]
def atores(o,k=1.,linha=.5,foco=0,mult=(1,1,1),fog=0.,corf=(110,84,60),comido=None,al=1.):
    t9=time.time();im,a=quadro3(f'/dev/shm/f2_{PX}.exr',1.,1.15*k);im,a=cola_cabecas(CN[0],CN[1],im,a);print('r',round(time.time()-t9,2),end=' ');im=im*np.array(mult,np.float32)
    if fog: im=im*(1-fog)+np.array(corf,np.float32)*fog
    if comido is not None:   # personagem virando brasa
        kk,sem=comido;d=ruido(sem)[:H*1,:W][:H,:W]*.65+.35*(GY/H)-kk*1.1+.03;im=im+(np.exp(-np.clip(d,0,1)/.02)*(d>0))[...,None]*np.array([50,140,255],np.float32)*1.5;a=a*np.clip(d/.01,0,1)
    a=(a*al)[...,None]
    if foco: p=borra(im*a,foco);a=borra(a[...,0],foco)[...,None];return o*(1-a)+p
    return o*(1-a)+im*a
def LUA(k=1.,d=(-.7,-.45,.75)): return (d,(.62,.78,1.),1.5*k)
def CHEIA(k=1.): return ((.2,-1,.25),(.46,.50,.64),1.3*k)
def CONTRA(k=1.,d=(.7,.9,.55),c=(.65,.82,1.)): return (d,c,3.4*k)
def FOGO(p,k=1.,t=0): return (tuple(p),(1.,.56,.24),8.5*k*vela(t,.10))
def quarto2(k,d,foco=0,des=(0,0),z=1.05,rot=0.): return avanca(desfaz(arte2('quarto'),k,3),d,vp=(.5,.55),fundo=(.27,.26,.18),foco=foco,desl=des,zoom=z,rot=rot)
class acorda(Cena):
    quem=('rei',);vento=(.5,0,0)
    def poses(s,t): return dict(rei=(mundo(0,0,.12),[(-1,'Idle_Loop',.3,1.,1)]))
    def rosto(s,t): f=1-S(.42,.60,t);return dict(rei=dict(pisca=max(f,bump(.86,.05,t)),espanto=.9*S(.5,.95,t)))
    def ajusta(s,n,g,t): g.r.gira('DEF-head',(1,0,0),.30-.34*S(.40,.75,t));g.r.gira('DEF-head',(0,0,1),.25*S(1.0,1.4,t))
    def pinta(s,t,T):
        e=S(-.3,s.D+.3,t);c=Cam(.10-.12*e,-1.05+.22*e,1.64,(0,-.1),58,.44,.05-.05*e);o=quarto2(.05+.25*e,.3+.2*e,9,z=1.2);luz(LUA(1.2),CONTRA(1.),CHEIA(1.),FOGO((.55,-.7,1.35),.5*S(.3,1.2,t),T));o=atores(o,1.2,.4);return brasas(o,T,.8*S(.5,1.2,t),120)
class quarto(Cena):
    quem=('rei',);vento=(4,1,1)
    def poses(s,t): return dict(rei=(mundo(0,0,math.pi-.5+.5*S(.3,1.6,t)),[(-1,'Idle_Loop',.6,1.,1)]))
    def ajusta(s,n,g,t): g.r.gira('DEF-head',(0,0,1),-.7+1.4*S(.3,1.8,t));[g.r.gira(f'DEF-upper_arm.{l}',(0,1,0),k*S(.2,1.,t)) for l,k in(('L',-.35),('R',.35))]
    def pinta(s,t,T):
        e=S(-.2,s.D+.2,t);c=pes(Cam(-.7+1.1*e,-3.6-.7*e,1.15,(0,0),40,.52),.86);o=quarto2(.25+.60*(t/s.D)**1.1,.35-.25*e,1.2,(40-80*e,0),1.1);luz(LUA(1.),CONTRA(1.5,(.3,1,.4),(1.,.62,.32)),CHEIA(.9),FOGO((1.2,1.2,1.2),1.6,T));o=sombra(o,c,s.g.values(),.55,(.1,-.7));o=atores(o);o=raios(o,t,FRIO,.4,(-.1,-.1),1.0);return brasas(fumo(o,t,k=.35),T,1.1,300,.22)
class vila(Cena):
    def pinta(s,t,T):
        e=t/s.D;i=desfaz(arte2('vila'),.03+.62*e**1.2,5,vies=np.clip(1.15-np.mgrid[:2688,:1536][0]/2688.,0,1).astype(np.float32));o=tela(i,.42+.14*e,.60-.10*e,1.02*(.78+.16*e),.05-.07*e);o=fumo(o,t,(130,96,70),.45,.2,1.);o=raios(o,t,FRIO,.3,(.5,-.2),1.45);return brasas(o,T,1.2,380,.20,.08)
class gente_(Cena):
    """as pessoas somem: silhuetas na rua virando cinza"""
    quem=('sam',)
    def poses(s,t): return dict(sam=(mundo(0,0,.5),[(-1,'Idle_Loop',.1,1.,1)]))
    def pinta(s,t,T):
        e=t/s.D;o=avanca(desfaz(arte2('rua')*1.15+14,.04+.16*e,7),.10+.35*e,vp=(.62,.56),fundo=(.07,.15,.05),foco=1.5,zoom=1.08);c=Cam(.0,-3.6,1.0,(0,0),40,.5);luz(LUA(.4),CONTRA(1.3),CHEIA(.5));im,a=quadro3(f'/dev/shm/f2_{PX}.exr',1.,1.2);im,a=cola_cabecas(s,t,im,a);im=im*.62+np.array([40,26,18],np.float32)*.4
        for j,(x,y,k,fl,at) in enumerate(((.50,.60,.44,1,.10),(.88,.62,.50,-1,.35),(.70,.655,.62,-1,.62))):
            k*=1+.10*e;M=np.float32([[k*fl,0,W*x-W/2*k*fl],[0,k,H*y-H*.55*k]]);p=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_AREA);m=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_AREA);d=np.roll(ruido(9),j*310,1)[200:200+H,:W]*.6+.4*(GY/H-y+.3)/.6-np.clip((e-at)/.42,0,1)*1.3+.02;p=p+(np.exp(-np.clip(d,0,1)/.03)*(d>0)*np.clip((e-at)*9,0,1))[...,None]*np.array([50,140,255],np.float32)*1.6;m=(m*np.clip(d/.012,0,1))[...,None];o=o*(1-m)+p*m
        o=fumo(o,t,(120,90,66),.55,.35,1.);return brasas(o,T,1.2,400,.24,.07)
class lua(Cena):
    def pinta(s,t,T):
        e=S(-.2,s.D,t);h=tremor(t,1)+(np.random.RandomState(int(t*24)).rand(2)-.5)*26*max(0,1-abs(t-.42)/.22)+(np.random.RandomState(int(t*24)+5).rand(2)-.5)*20*max(0,1-abs(t-1.5)/.2);k=max(0,(t-.4))/2.1;o=tela(desfaz(arte2('lua'),min(.93,.02+.75*k**1.3),8,vazio=(26,17,12)),.5+h[0]/1500,.5-.04*e+h[1]/2600,(.74+.13*e),.03*e);o=raios(o,t,(255,230,200),.45*(1-min(1,k)),(.5,.2),1.57,1.4);ap=1-.72*S(1.7,2.7,t);o=o*ap+np.array([16,10,6],np.float32)*(1-ap);o=o+90*max(0,1-abs(t-.42)/.08);return brasas(o,T,.9,260,-.10,.03)
class salao(Cena):
    quem=('rei',);vento=(1,0,0)
    def est(s,n,t): return (.8,.8*math.sin(t*1.3),0.,.3)
    def poses(s,t): return dict(rei=(mundo(.10,1.4-1.0*t*.62,.12),[(-1,'Walk_Loop',.1,.82,1)]))
    def rosto(s,t): return dict(rei=dict(espanto=.35))
    def ajusta(s,n,g,t): g.r.gira('DEF-head',(0,0,1),.5*math.sin(t*1.3))
    def pinta(s,t,T):
        e=S(-.2,s.D+.2,t);c=pes(Cam(-.75+.55*e,-4.4-.35*e,.55,(.05,0),40,.60),.85,(.1,1.4-.62*t,0));o=avanca(arte2('salao'),.35-.28*e,vp=(.49,.70),fundo=(.16,.30,.08),desl=(-30+60*e,-20),zoom=1.06,foco=.9);luz(LUA(1.7,(-.9,-.2,.7)),CONTRA(1.2),CHEIA(.7));o=sombra(o,c,s.g.values(),.6,(.9,.25));o=atores(o);o=raios(o,t,FRIO,.65,(-.15,-.1),.95);x,y=W*(.30-.05*e),H*(.905+.02*e);o=lamina(o,x,y,-.10,620,True,.034,.5,2.2,.7);return poeira(fumo(o,t,(110,80,60),.35,.6,1.05),t,(255,225,200),.8)
class entende(Cena):
    quem=('rei',);vento=(.5,0,0)
    def poses(s,t): return dict(rei=(mundo(0,0,.55-.25*S(.2,2.4,t)),[(-1,'Idle_Loop',.1,1.,1)]))
    def rosto(s,t): return dict(rei=dict(espanto=.15+.75*S(1.2,1.9,t),pisca=max(bump(.7,.07,t),bump(1.1,.05,t))))
    def ajusta(s,n,g,t): g.r.gira('DEF-head',(1,0,0),.34-.38*S(.8,1.7,t))
    def pinta(s,t,T):
        e=S(-.2,s.D+.2,t);c=Cam(-.30+.35*e,-1.55+.40*e,1.55,(0,0),56,.45,.02);o=avanca(arte2('salao'),.5+.1*e,vp=(.49,.70),fundo=(.16,.30,.08),desl=(80-120*e,0),zoom=1.25,foco=8);luz(LUA(1.7),CONTRA(1.3),CHEIA(.75));o=atores(o,1.15,.45);o=raios(o,t,FRIO,.45,(-.15,-.1),.95);return poeira(o,t,(255,225,200),.7)
class Moca(Cena):
    quem=('moca',);lant=True
    def braco(s,g,l='L',k=.55): g.r.gira('DEF-upper_arm.'+l,(1,0,0),-k);g.r.gira('DEF-forearm.'+l,(1,0,0),-k*1.2)
    def ajusta(s,n,g,t):
        if n=='moca': s.braco(g)
    def junta(s,t): h=s.g['moca'];s.lp=h.ponto('f_middle.01.L',h.P['DEF-f_middle.01.L'][1]);LT[0].poe(s.lp,s.ini+t)
    def luzl(s,o,c,k=1.,r=420): x,y=c.proj(LT[0].c);return halo(o,x,y,r,k*vela(s.T,.05))
    def rosto(s,t): return dict(moca=dict(pisca=1.))
class rua(Moca):
    vento=(5,1,0)
    def poses(s,t): return dict(moca=(mundo(0,0,.10),[(-1,'Idle_Loop',.2,.8,1)]))
    def pinta(s,t,T):
        s.T=T;e=S(-.1,s.D+.4,t);c=pes(Cam(-.55*(1-e)-.55,-9.5+4.2*e,.95,(-.62+.22*e,0),52,.555),.74+.09*e);o=avanca(desfaz(arte2('rua'),.10+.10*e,7),.05+.55*e,vp=(.62,.56),fundo=(.07,.15,.05),desl=(40-40*e,0),zoom=1.04);luz(LUA(.8),CONTRA(1.5),CHEIA(.8),FOGO(LT[0].c+np.array([0,-.12,0]),1.1,T));o=fumo(o,t,(140,104,76),.50,.30,1.05);o=sombra(o,c,s.g.values(),.5,(-.35,-.5));o=atores(o,.8,.35,fog=.16*(1-e));o=s.luzl(o,c,.95,200+90*e);o=raios(o,t,FRIO,.4,(.7,-.15),1.9);return brasas(fumo(o,t,(140,104,76),.35,.6,1.05,50),T,.8,260,.10,.06)
class moca1(Moca):
    vento=(3,1,0)
    def poses(s,t): return dict(moca=(mundo(0,0,.35-.25*S(0,3,t)),[(-1,'Idle_Loop',.7,.8,1)]))
    def pinta(s,t,T):
        s.T=T;e=S(-.2,s.D+.2,t);c=Cam(.75-1.0*e,-2.3+.55*e,1.42,(.02,0),52,.42);o=avanca(desfaz(arte2('rua'),.22+.08*e,7),.55+.12*e,vp=(.62,.56),fundo=(.07,.15,.05),desl=(90-150*e,0),zoom=1.2,foco=6);luz(LUA(.9),CONTRA(1.6),CHEIA(.75),FOGO(LT[0].c+np.array([-.05,-.28,.18]),.75,T));o=atores(o,1.1,.4);o=s.luzl(o,c,.75,520);return brasas(o,T,.8,200,.09,.06)
class pergunta(Cena):
    quem=('rei',);vento=(3,0,0)
    def poses(s,t): return dict(rei=(mundo(0,0,-.30),[(-1,'Idle_Loop',.4,1.,1)]))
    def rosto(s,t): return dict(rei=dict(fala=.80*boca('ter4_0',t-.2),espanto=.45,pisca=bump(1.75,.05,t)))
    def ajusta(s,n,g,t): g.r.gira('DEF-head',(1,0,0),-.03+.05*boca('ter4_0',t-.2))
    def pinta(s,t,T):
        e=S(-.2,s.D+.2,t);c=Cam(-.20+.12*e,-1.28+.2*e,1.62,(-.02,0),58,.45);o=avanca(desfaz(arte2('rua'),.28,7),.6+.05*e,vp=(.62,.56),fundo=(.07,.15,.05),desl=(-120+40*e,0),zoom=1.3,foco=9);luz(LUA(1.,(.7,-.4,.8)),CONTRA(1.5,(-.8,.8,.5)),CHEIA(.7),FOGO((-.55,-.75,1.15),1.0,T));o=atores(o,1.15,.45);return brasas(o,T,.8,150,.09,.05)
def aperta(g,h,l1,l2):
    """desloca h para a mão dele encontrar a de g"""
    a=g.ponto('hand.'+l1,g.P['DEF-hand.'+l1][1]);b=h.ponto('hand.'+l2,h.P['DEF-hand.'+l2][1]);return a-b
class maos(Moca):
    mangas={'reiL':.70,'mocaR':.75}
    def est(s,n,t): return (0.,0.,0.,0.) if n=='moca' else (1.-bump(1.9,.07,t),-.8+.3*S(1.,1.6,t),0.,.5)
    quem=('rei','moca');vento=(3,0,0)
    def poses(s,t):
        k=S(.35,1.25,t);return dict(rei=(mundo(.50-.12*k,0,-1.05),[(-1,'Idle_Loop',.2,1.,1)]),moca=(mundo(-.50+.12*k,0,1.05),[(-1,'Idle_Loop',.6,.8,1)]))
    def rosto(s,t): return {}
    def ajusta(s,n,g,t):
        k=S(.25,1.2,t);q=S(.95,1.7,t)
        if n=='moca': s.braco(g,'L',.28);k>.02 and (mira(g,'R',(.12*k-.25*(1-k),-1.*k,-.42-.9*(1-k))),palma(g,'R',(0,0,1),k),fecha(g,'R',.10+.45*S(1.6,2.,t)))
        else: q>.02 and (mira(g,'L',(-.12*q+.25*(1-q),-1.*q,-.42-.9*(1-q))),palma(g,'L',(0,0,-1),q),fecha(g,'L',.10+.55*S(1.6,2.,t)));g.r.gira('DEF-head',(1,0,0),.25*S(.5,1.2,t)-.15*S(1.7,2.4,t))
    def junta(s,t):
        Moca.junta(s,t);a,b=s.g['moca'],s.g['rei'];q=S(.95,1.7,t)
        if q>0:
            d=(aperta(a,b,'R','L')+np.array([0,0,.035])).astype(np.float32)*q;b.des=d
            for p in b.pecas: n=len(p['V']);X=np.empty(n*3,np.float32);p['o'].data.vertices.foreach_get('co',X);p['o'].data.vertices.foreach_set('co',(X.reshape(-1,3)+d).astype(np.float32).ravel());p['o'].data.update()
    def pinta(s,t,T):
        s.T=T;e=S(-.2,s.D+.2,t);q=S(.95,1.7,t);a=s.g['moca'];h=a.ponto('hand.R',a.P['DEF-hand.R'][1]);hx,hz=.02+(h[0]-.02)*q*.6,1.0+(h[2]-1.0)*q*.8;w=S(.75,2.3,t);c=Cam((hx-.10+.2*e)*w-.2*(1-w),-3.0+1.35*w,1.36*(1-w)+(hz+.05)*w,(hx*w,0),48,.42+.05*w,.05-.07*e);o=avanca(desfaz(arte2('rua'),.30+.1*e,7),.5+.1*e,vp=(.62,.56),fundo=(.07,.15,.05),desl=(40-60*e,60),zoom=1.35,foco=7);luz(LUA(.9),CONTRA(1.7,(.1,1,.6)),CHEIA(.8),FOGO(LT[0].c+np.array([.05,-.25,.15]),.45,T));o=atores(o,1.2,.45);o=s.luzl(o,c,.40,420);return brasas(fumo(o,t,k=.3),T,.9,240,.10,.05)
class corre1(Moca):
    """correm para a câmera; atrás o corredor vira cinza"""
    quem=('rei','moca');vento=(0,9,1)
    tomc=(.80,.88,1.02)
    def est(s,n,t): return (0.,0.,0.,0.) if n=='moca' else (1.,.7*bump(1.6,.5,t),.5+.2*math.sin(t*9),1.)
    def poses(s,t): return dict(moca=(mundo(-.42,-.35+.12*math.sin(t*2),.05),[(-1,'Sprint_Loop',.0,1.,1)]),rei=(mundo(.42,.25+.10*math.sin(t*1.7+1),-.05),[(-1,'Sprint_Loop',.45,1.,1)]))
    def rosto(s,t): return dict(moca=dict(pisca=1.),rei=dict(espanto=.95))
    def ajusta(s,n,g,t):
        if n=='rei': g.r.gira('DEF-head',(0,0,1),.9*bump(1.6,.42,t))
        else: s.braco(g,'L',.35);g.r.gira('DEF-upper_arm.R',(1,0,0),.35);g.r.gira('DEF-forearm.R',(1,0,0),1.25)
    def pinta(s,t,T):
        s.T=T;e=t/s.D;h=tremor(t*5,9);c=pes(Cam(-.35+.6*e+h[0]/300,-3.7+.35*e,.62+h[1]/500,(0,0),34,.60,.03*math.sin(t*2.1)),.88+h[1]/900);V=np.exp(-(((np.mgrid[:2688,:1536][1]-768)/900.)**2+((np.mgrid[:2688,:1536][0]-1340)/1300.)**2)).astype(np.float32);o=avanca(desfaz(arte2('corredor'),.12+.62*e,12,vies=1-V),1.9*(1-e)**1.0+.15,vp=(.5,.63),fundo=(.17,.24,.10),desl=(h[0]*2,h[1]*2),zoom=1.12);o=zoomb(o,.10);luz(LUA(.7,(-.5,-.8,.6)),CONTRA(2.0,(.1,1,.5),(1.,.60,.30)),CHEIA(.85),FOGO(LT[0].c+np.array([0,-.2,.1]),1.0,T));o=sombra(o,c,s.g.values(),.55,(.0,-.8));o=atores(o,1.,.4);o=s.luzl(o,c,.42,300);o=halo(o,W*.5,H*.5,900,.35);return brasas(o,T*1.0,1.4,420,.35,.02)
class corre2(Moca):
    """por trás, rente ao chão: a rua cai aos pedaços"""
    quem=('rei','moca');vento=(0,-9,1);costas=True
    def poses(s,t): return dict(moca=(mundo(-.42,.2+.35*t,math.pi+.05),[(-1,'Sprint_Loop',.0,1.,1)]),rei=(mundo(.42,-.35+.42*t,math.pi-.05),[(-1,'Sprint_Loop',.45,1.,1)]))
    def rosto(s,t): return dict(moca=dict(pisca=1.),rei=dict(espanto=.95))
    def ajusta(s,n,g,t):
        if n=='moca': s.braco(g,'L',.35)
    def pinta(s,t,T):
        s.T=T;e=t/s.D;h=tremor(t*5,9);c=pes(Cam(.6-1.0*e+h[0]/300,-3.6,.45+h[1]/600,(0,0),34,.62,-.05+.08*e),.86+h[1]/900);o=avanca(desfaz(noite('ponte'),.06+.50*e**1.3,14),.05+.85*e,vp=(.55,.72),fundo=(.07,.60,.035),desl=(h[0]*2,h[1]*2),zoom=1.12);o=zoomb(o,.12);luz(LUA(1.),CONTRA(1.6,(.3,1,.5)),CHEIA(.9),FOGO(LT[0].c+np.array([0,-.15,.1]),1.3,T));o=sombra(o,c,s.g.values(),.5,(.1,-.6));o=atores(o,1.,.4);o=s.luzl(o,c,.5,320);return brasas(fumo(o,t,k=.4,y0=.6),T,1.4,420,-.35,.02)
class cai(Cena):
    """a ponte quebra; o rei despenca em câmera lenta com o braço para cima"""
    quem=('rei',);vento=(0,0,14)
    def est(s,n,t): return (1.,0.,.95*S(1.1,1.5,t),1.)
    def poses(s,t): u=max(0,t-1.15);return dict(rei=(Matrix.Translation((.05*math.sin(t),0,-.0-.50*u**1.4))@Matrix.Rotation(-.5*S(1.1,2.6,t),4,'X')@Matrix.Rotation(.25,4,'Z'),[(-1,'Sprint_Loop',.0,.9,1),(1.0,'Jump_Loop',.1,.5,1)]))
    def rosto(s,t): return dict(rei=dict(espanto=1.,fala=1.*S(1.1,1.5,t)))
    def ajusta(s,n,g,t):
        k=S(1.3,2.2,t);g.r.gira('DEF-upper_arm.R',(0,1,0),1.7*k);g.r.gira('DEF-upper_arm.L',(0,1,0),-.9*k)
    def pinta(s,t,T):
        q=1.12
        if t<q:   # ponte se partindo, plano aberto
            e=t/q;h=(np.random.RandomState(int(T*24)).rand(2)-.5)*36*max(0,1-t/.8);o=tela(desfaz(noite('ponte'),.04+.55*e**1.2,15),.5+h[0]/1500,.52+h[1]/2600+.05*e,.76+.12*e,.06*e);o=fumo(o,t,(130,98,70),.4,.4);return brasas(o,T,1.4,420,-.45,.03)
        e=S(q,s.D,t);c=Cam(.35-.4*e,-3.4-.5*e,1.05-.95*e,(0,0),38,.5,.10-.22*e);o=tela(vz(),.5+.03*math.sin(t),.30+.36*(t-q)/(s.D-q),.98,.05-.1*e);o=chicote(o,46,1.57);luz(LUA(1.4,(-.4,-.4,1.)),CONTRA(1.8),CHEIA(.9));o=atores(o,1.,.4);o=raios(o,t,FRIO,.55,(.4,-.2),1.5);return brasas(o,T,1.2,420,.75,.0)
class segura(Cena):
    """a mão do samurai agarra a do rei"""
    quem=('rei','sam');vento=(2,0,2);mangas={'reiR':.35,'samR':.55}
    def est(s,n,t): return (1.,0.,.3*(1-S(.4,1.,t)),1.) if n=='rei' else (1.,0.,0.,0.)
    def poses(s,t):
        u=.12*bump(.0,.16,t)+.02*math.sin(t*2.2);return dict(sam=(mundo(0,.05,-.40,1.62),[(-1,'Crouch_Idle_Loop',.2,.7,1)]),rei=(mundo(0,0,.35+.12*math.sin(t*1.9)),[(-1,'Jump_Loop',.1,.3,1)]))
    def rosto(s,t): return dict(rei=dict(espanto=.95-.4*S(1.2,2.,t)),sam=dict(espanto=.1))
    def ajusta(s,n,g,t):
        if n=='sam': g.r.gira('DEF-spine.001',(1,0,0),.30);g.r.gira('DEF-head',(1,0,0),-.22);mira(g,'R',(.12,-.45,-1.));palma(g,'R',(1,0,0));fecha(g,'R',.85)
        else: mira(g,'R',(.10,.05,1.));palma(g,'R',(-1,0,0));fecha(g,'R',.85);g.r.gira('DEF-head',(1,0,0),-.08)
    def passo(s,t,dt=1/24):
        Cena.passo(s,t,dt);a,b=s.g['sam'],s.g['rei'];d=aperta(a,b,'R','R')+np.array([.045,-.01,-.02]);b.des=d
        for p in b.pecas: n=len(p['V']);X=np.empty(n*3,np.float32);p['o'].data.vertices.foreach_get('co',X);X=(X.reshape(-1,3)+d.astype(np.float32));p['o'].data.vertices.foreach_set('co',X.ravel());p['o'].data.update()
        s.m=a.ponto('hand.R',a.P['DEF-hand.R'][1])
    def pinta(s,t,T):
        e=S(0,s.D+.2,t);h=(np.random.RandomState(int(T*24)).rand(2)-.5)*max(0,1-t/.35)*.10;m=s.m;c=Cam(m[0]+.55-.5*e+h[0],m[1]-2.35-.75*e,m[2]+.02+h[1],(m[0]+.08,m[1]),40,.5,-.08+.08*e);o=tela(vz(),.5+.03*e,.42-.06*e,.90-.06*e,.03,3);luz(LUA(1.5,(-.6,-.5,.8)),CONTRA(2.0,(.4,1,.6),(1.,.75,.5)),CHEIA(.85));[setattr(p['o'],'hide_render',True) for p in s.g['sam'].pecas if p['o'].name in('samlam','samcabo','samguarda')];tab=TAB();tab.hide_render=False;tab.location=(0,.05,1.60);o=atores(o,1.1,.45);tab.hide_render=True;o=raios(o,t,(150,205,255),.6,(.8,-.15),2.0);o=o+200*max(0,1-t/.09);return brasas(o,T,1.1,300,.25-.1*e,.03)
def palma_(g,l): pb=g.r.o.pose.bones['DEF-hand.'+l];return (np.array(pb.matrix)@g.R0['DEF-hand.'+l])[:3,:3]@np.array([0,0,-1.])
def gira_osso(g,b,eixo,ang): q=g.r.o.pose.bones[b];M=q.matrix.copy();h=q.head.copy();q.matrix=Matrix.Translation(h)@Matrix.Rotation(ang,4,Vector(eixo))@Matrix.Translation(-h)@M;bpy.context.view_layer.update()
def palma(g,l,alvo,k=1.):
    """torce antebraço e mão até a palma olhar para o alvo"""
    bpy.context.view_layer.update();b=g.r.o.pose.bones['DEF-hand.'+l];e=np.array((b.tail-b.head).normalized());f=lambda v:(lambda w:w/max(np.linalg.norm(w),1e-6))(v-e*(v@e));p,a=f(palma_(g,l)),f(np.array(alvo,float));an=math.atan2(np.cross(p,a)@e,p@a)*k;gira_osso(g,'DEF-forearm.'+l,e,an*.5);gira_osso(g,'DEF-hand.'+l,e,an*.5)
def fecha(g,l,k=1.):
    """dobra os dedos para a palma, junta por junta"""
    bpy.context.view_layer.update();p=palma_(g,l)
    for d in('index','middle','ring','pinky'):
        for j,a in((1,.55),(2,.85),(3,.6)):
            b=f'DEF-f_{d}.0{j}.{l}';q=g.r.o.pose.bones[b];e=np.array((q.tail-q.head).normalized());gira_osso(g,b,np.cross(e,p),a*k)
            if j==1: ax=np.cross(e,p)
    for j in(2,3): gira_osso(g,f'DEF-thumb.0{j}.{l}',ax,.45*k)
def mira(g,l,d):
    """aponta o braço (ombro->mão) na direção d do boneco"""
    pb=g.r.o.pose.bones;bpy.context.view_layer.update();d=Vector(d).normalized()
    for b in('DEF-upper_arm.'+l,'DEF-forearm.'+l,'DEF-hand.'+l): q=pb[b];M=q.matrix.copy();v=(q.tail-q.head).normalized();R=v.rotation_difference(d).to_matrix().to_4x4();q.matrix=Matrix.Translation(q.head)@R@Matrix.Translation(-q.head)@M;bpy.context.view_layer.update()
_T=[None]
def TAB():
    """resto da ponte: tábuas quebradas"""
    if _T[0] is None:
        V=[];F=[];G=np.random.RandomState(4)
        for i in range(9):
            y0=-.34+i*.20;x0,x1=-1.5+G.rand()*.35,1.5-G.rand()*.35;n=len(V);V+=[(x,y,z) for z in(-.07,0) for x,y in((x0,y0),(x1,y0),(x1,y0+.18),(x0,y0+.18))];F+=[tuple(n+k for k in f) for f in((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
        me=bpy.data.meshes.new('tab');me.from_pydata(V,[],F);o=bpy.data.objects.new('tab',me);C.collection.objects.link(o);me.materials.append(pano('tabua','#6d2218',brilho=.6,bump=.8));repouso(o);_T[0]=o
    return _T[0]
class duvida(Moca):
    """o rei se vira devagar; a moça está atrás, imóvel"""
    quem=('rei','moca');vento=(2,0,0)
    def poses(s,t): return dict(rei=(mundo(-.20,0,.10+.30*S(2.6,4.4,t)),[(-1,'Idle_Loop',.1,1.,1)]),moca=(mundo(.50,1.55,-.12),[(-1,'Idle_Loop',.6,.6,1)]))
    def rosto(s,t): return dict(moca=dict(pisca=1.),rei=dict(espanto=.15+.75*S(3.0,4.2,t),pisca=max(bump(.8,.07,t),bump(2.4,.06,t))))
    def ajusta(s,n,g,t):
        if n=='moca': s.braco(g)
        else: g.r.gira('DEF-head',(1,0,0),.22*(1-S(2.2,3.,t)));g.r.gira('DEF-head',(0,0,1),.42*S(2.7,4.0,t))
    def pinta(s,t,T):
        s.T=T;e=S(-.2,s.D+.2,t);c=Cam(-.45+.42*e,-2.35+.55*e,1.50,(.05,0),50,.43);o=tela(vz(),.45+.1*e,.45,.92+.06*e,0,5);luz(LUA(1.1),CONTRA(1.4),CHEIA(.75),FOGO(LT[0].c+np.array([-.1,-.35,.2]),1.5,T));o=atores(o,1.1,.45);o=s.luzl(o,c,.8,420);o=raios(o,t,FRIO,.35,(-.1,-.1),1.0);return brasas(o,T,.6,160,.05,.03)
class fala_(Moca):
    vento=(1.5,0,0)
    def poses(s,t): return dict(moca=(mundo(0,0,.10-.10*S(0,3,t)),[(-1,'Idle_Loop',.3,.6,1)]))
    def rosto(s,t): return dict(moca=dict(pisca=1.,fala=1.1*boca('tri_0',t-.9),sorriso=.0))
    def ajusta(s,n,g,t): s.braco(g,'L',.8);g.r.gira('DEF-head',(1,0,0),.16-.20*S(.3,1.3,t)+.03*boca('tri_0',t-.9));g.r.gira('DEF-head',(0,1,0),.07*math.sin(t*.9))
    def pinta(s,t,T):
        s.T=T;e=S(-.3,s.D+.3,t);c=Cam(.22-.24*e,-1.45+.48*e,1.57,(0,0),56,.44);o=tela(vz(),.55-.06*e,.40,1.0+.10*e,0,9);luz(LUA(1.),CONTRA(1.7),CHEIA(.65),FOGO((.30,-.75,1.22),.75,T));o=atores(o,1.15,.4);o=halo(o,W*.86,H*.98,560,.45*vela(T,.05));return brasas(o,T,.55,130,.05,.03)
class olhos(Moca):
    """plano fechado: ela abre os olhos, e eles acendem"""
    vento=(1,0,0)
    def poses(s,t): return dict(moca=(mundo(0,0,0),[(-1,'Idle_Loop',.9,.4,1)]))
    def rosto(s,t): a=S(2.12,2.30,t);return dict(moca=dict(pisca=1-a,espanto=.55*a))
    def ajusta(s,n,g,t): s.braco(g,'L',.8);g.r.gira('DEF-head',(1,0,0),.10-.12*S(1.8,2.3,t))
    def pinta(s,t,T):
        a=S(2.12,2.30,t);bpy.data.materials['olho_moca'].node_tree.nodes['acende'].outputs[0].default_value=float(1.6*a);bpy.data.materials['olho_moca'].node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(1,.62,.16,1);oy=s.g['moca'];e_=np.mean([oy.ponto('head',np.array(x)) for x in oy.z.olhos],0);e=S(-.2,s.D,t);c=Cam(e_[0]+.05-.05*e,e_[1]-.62+.20*e,e_[2]+.01,(e_[0],e_[1]),62,.47);o=tela(vz(),.5,.4,1.1,0,12);luz(LUA(1.*(1-.4*a)),CONTRA(1.5),CHEIA(.6),FOGO((.30,-.65,1.30),.55*(1-.5*a),T));o=atores(o,1.3,.3)
        if a>0:
            for x in oy.z.olhos: u,v=c.proj(oy.ponto('head',np.array(x)));o=halo(o,u,v,330,.65*a,(60,170,255))
            o=o+130*max(0,1-abs(t-2.2)/.08)
        return brasas(o,T,.5+.8*a,140+int(200*a),.06+.2*a,.03)
class some_(Cena):
    quem=('rei',);vento=(3,0,4)
    def poses(s,t): return dict(rei=(mundo(0,0,.1),[(-1,'Idle_Loop',.1,1.,1)]))
    def rosto(s,t): return dict(rei=dict(espanto=1.,fala=.5))
    def ajusta(s,n,g,t): g.r.gira('DEF-head',(1,0,0),-.08)
    def pinta(s,t,T):
        e=t/s.D;c=Cam(0,-1.75-.35*e,1.5,(0,0),50,.44);o=tela(vz(),.5,.42,1.,0,7);luz(LUA(1.),CONTRA(1.8,(.2,1,.4),(1.,.7,.35)),CHEIA(.7),FOGO((0,-1.,1.5),1.2,T));o=atores(o,1.1,.4,comido=(.06+1.0*e**.9,3));return brasas(o,T,1.6,420,.55,.05)
@lru_cache(None)
def _voz(n):
    import subprocess;x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{B_}/p2/v/{n}.mp3','-f','f32le','-ac','1','-ar','24000','-'],capture_output=True).stdout,np.float32);e=np.array([np.sqrt((x[max(0,i*1000-600):i*1000+1000]**2).mean()) for i in range(len(x)//1000)]);e/=np.percentile(e,93);return np.convolve(np.clip(e,0,1),[.25,.5,.25],'same')
def boca(n,t): v=_voz(n);i=t*24;return float(np.interp(i,np.arange(len(v)),v)) if 0<=i<len(v) else 0.
SOB={}
def _onda(t,s=0.): return .5*math.sin(t*1.13+s)+.3*math.sin(t*2.07+s*2.3)+.2*math.sin(t*3.3+s*1.7)
def ator_rei(t,ab=1.,gx=0.,gy=0.,fala=0.,medo=0.,yaw=0.,pit=0.,ang=0.,vida=1.):
    i,a=DS.rei(ab,gx,gy,fala,medo);i,a=vira(i,a,yaw+.16*vida*_onda(t),pit-.10*fala+.10*vida*_onda(t,2),c=(800,980),r=(420,780),nariz=(840,1200),k=66);i,a=cabeca(i,a,ang+.010*vida*_onda(t,4),0,0,1950,620);j=respira_(i,t,1500,.012,2.3);return j,respira_(a,t,1500,.012,2.3)
def ator_moca(t,ab=0.,fala=0.,brilha=0.,yaw=0.,pit=0.,ang=0.):
    i,a=DS.moca(ab,fala,brilha,t);i,a=vira(i,a,yaw+.12*_onda(t),pit-.12*fala+.08*_onda(t,2),c=(880,520),r=(330,560),nariz=(950,590),k=44);return cabeca(i,a,ang+.012*_onda(t,3),0,0,900,300)
def fecho(o,i,a,x,y,e,rot,cx,cy,luzc,rim,lado=1,fogo=None,t=0.,foco=0.,som=.34):
    """plano fechado desenhado: sombra dura de um lado, contorno aceso do outro, calor da lanterna"""
    h,w=i.shape[:2];yy,xx=np.mgrid[:h,:w].astype(np.float32);so=1/(1+np.exp(((xx-cx*w)*lado+(yy-cy*h)*.20+60*np.sin(yy/170.)+70)/10));br=np.clip((i.min(2)-120)/90,0,1)[...,None];i=i*(1-.24*br)*np.array(luzc,np.float32)*(1-som*so)[...,None];o=coloca(o,i,a,x,y,e,rot,cx,cy,foco=foco,borda=(tuple(255*v for v in rim),.85,(lado*-22,-6)))
    if fogo:
        fx,fy,fr,fk=fogo;d=np.exp(-((GX-fx)**2+(GY-fy)**2)/fr**2)*fk*vela(t,.10);o=o*(1+d[...,None]*np.array([.0,.38,.80],np.float32))+d[...,None]*np.array([10,40,78],np.float32)*.6
    return o
def rua_(k,d,foco=6,des=(0,0),zoom=1.2): return avanca(desfaz(arte2('rua'),k,7),d,vp=(.62,.56),fundo=(.07,.15,.05),desl=des,zoom=zoom,foco=foco)
class F_(Cena):
    quem=()
AZL=(1.02,.92,.90);AZR=(1.,.85,.45)
class acorda(F_):
    def pinta(s,t,T):
        e=S(-.3,s.D+.3,t);ab=S(.42,.58,t);ab*=1-bump(.86,.05,t);u=S(.42,.75,t);h=tremor(t,3);o=quarto2(.05+.25*e,.3+.2*e,9,z=1.2);i,a=ator_rei(t,ab*(1.),.5*S(1.0,1.15,t)-.0,0,0,S(.55,.9,t),yaw=.7*S(1.0,1.35,t),pit=.55*(1-u)-.2*u);o=fecho(o,i,a,W*.5+h[0],H*(.47-.02*e)-26*u+h[1],1.16-.16*e,.04-.05*e,.52,.375,AZL,AZR,1);o=raios(o,t,FRIO,.35,(-.1,-.1),1.);return brasas(o,T,.8*S(.5,1.2,t),120)
class quarto(F_):
    def pinta(s,t,T):
        e=S(-.2,s.D+.2,t);q=S(.3,.9,t);r_=S(1.35,1.85,t);yw=-1.0*q+2.0*r_;h=tremor(t,4);o=quarto2(.25+.60*(t/s.D)**1.1,.35-.25*e,2.,(60-120*e,0),1.1);i,a=ator_rei(t,1-bump(1.38,.07,t),.95*(-S(.15,.32,t)+2*S(1.2,1.36,t)),0,0,.6+.4*r_,yaw=yw,ang=.035*yw);o=fecho(o,i,a,W*(.5+.03*yw)+h[0],H*(.50+.03*e)+h[1],.80-.05*e,-.03+.05*e,.52,.40,AZL,(.45,.70,1.),-1);o=raios(o,t,FRIO,.4,(-.1,-.1),1.0);return brasas(fumo(o,t,k=.35),T,1.1,300,.22)
class entende(F_):
    def pinta(s,t,T):
        e=S(-.2,s.D+.2,t);k=S(1.2,1.8,t);h=tremor(t,3);o=avanca(arte2('salao'),.5+.1*e,vp=(.49,.70),fundo=(.16,.30,.08),desl=(80-120*e,0),zoom=1.25,foco=8);ab=(.42+.58*k)*(1-bump(.7,.07,t))*(1-bump(1.1,.06,t));i,a=ator_rei(t,ab,.35*math.sin(t*2)*(1-k),.5*(1-k),0,.2+.8*k,yaw=.35-.35*k,pit=.75*(1-S(.8,1.6,t))-.15*k,ang=.03*(1-k));o=fecho(o,i,a,W*(.47+.03*e)+h[0],H*.47+h[1],.84+.26*e,-.03+.05*e,.52,.375,(1.,.90,.92),(1.,.80,.60),1);o=raios(o,t,FRIO,.5,(-.15,-.1),.95);return poeira(o,t,(255,225,200),.7)
class moca1(F_):
    def pinta(s,t,T):
        e=S(-.2,s.D+.2,t);h=tremor(t,3);o=rua_(.20+.06*e,.30+.10*e,5,(90-150*e,0));i,a=ator_moca(t,yaw=.5-.7*e,pit=.15*math.sin(t*.8));o=fecho(o,i,a,W*(.56-.05*e)+h[0],H*(.36-.015*e)+h[1],.74+.20*e,.03-.05*e,.57,.24,(1.05,.95,.90),(1.,.8,.4),-1,(W*.74,H*.93,640,.9),T);return brasas(o,T,.8,200,.09,.06)
class pergunta(F_):
    def pinta(s,t,T):
        e=S(-.2,s.D+.2,t);v=boca('ter4_0',t-.2);h=tremor(t,3);o=rua_(.24,.32+.05*e,8,(-120+40*e,0),1.3);i,a=ator_rei(t,1-bump(1.75,.06,t),-.45,.15,.85*v,.55+.25*v,yaw=-.55+.25*e,pit=.12,ang=-.02+.02*math.sin(t*2.2));o=fecho(o,i,a,W*(.52-.03*e)+h[0],H*.46+h[1],1.00+.10*e,.03-.03*e,.52,.42,AZL,(1.,.8,.4),1,(W*.05,H*.9,700,.8),T);return brasas(o,T,.8,150,.09,.05)
class duvida(F_):
    def pinta(s,t,T):
        e=S(-.2,s.D+.2,t);k=S(2.9,3.9,t);o=tela(vz(),.45+.1*e,.45,.92+.06*e,0,5);j,b=ator_moca(t+3,yaw=-.3);o=fecho(o,j,b,W*(.86-.08*e),H*(.49-.01*e),.45+.05*e,0,.57,.24,(.90,.82,.80),(1.,.8,.4),-1,(W*.86,H*.80,360,.8*S(2.0,3.6,t)+.25),T,foco=3.5*(1-k)+.0)
        ab=(.55+.45*k)*(1-bump(.8,.08,t))*(1-bump(2.5,.08,t));i,a=ator_rei(t,ab,-.3*(1-S(2.6,2.85,t))+1.0*S(2.6,2.85,t),.4*(1-S(2.,2.8,t)),0,.15+.85*k,yaw=-.55+1.75*S(2.75,3.8,t),pit=.45*(1-S(2.2,3.,t)),ang=.03*S(2.75,3.8,t));o=fecho(o,i,a,W*(.36-.05*e),H*(.44+.02*e),.86-.05*e,-.02+.04*e,.52,.40,AZL,AZR,1);o=raios(o,t,FRIO,.35,(-.1,-.1),1.0);return brasas(o,T,.6,160,.05,.03)
class fala_(F_):
    def pinta(s,t,T):
        e=S(-.3,s.D+.3,t);v=boca('tri_0',t-.9);o=tela(vz(),.55-.06*e,.40,1.0+.10*e,0,8);i,a=ator_moca(t,0.,v,yaw=.35-.6*S(.3,1.6,t),pit=.45*(1-S(.3,1.3,t)),ang=.02-.03*S(1.6,3.2,t));o=fecho(o,i,a,W*(.53-.02*e),H*.43,.98+.32*e,.025-.04*e,.57,.215,(1.04,.95,.92),(1.,.8,.4),-1,(W*.86,H*.98,640,.8),T);return brasas(o,T,.55,130,.05,.03)
class olhos(F_):
    def pinta(s,t,T):
        a_=S(2.12,2.30,t);e=S(-.2,s.D,t);h=tremor(t,2);o=tela(vz(),.5,.4,1.1,0,12);z=1.75+.40*e;i,a=ator_moca(t*.6,a_,0,a_,yaw=-.15,pit=.25*(1-S(1.8,2.3,t)));X,Y=W*.5+h[0],H*.47+h[1];cx,cy=910/1536.,500/2688.;o=fecho(o,i,a,X,Y,z,.02-.03*e,cx,cy,(1.02*(1-.25*a_),.93*(1-.3*a_),.90*(1-.35*a_)),(1.,.8,.4),-1,(W*.8,H*1.0,700,.6*(1-.5*a_)),T)
        if a_>0:
            for x,y in DS.OLM: o=halo(o,X+(x-910)*z,Y+(y-506)*z,360,.62*a_,(60,170,255))
            o=o+34*max(0,1-abs(t-2.2)/.08)
        return brasas(o,T,.5+.8*a_,140+int(200*a_),.06+.2*a_,.03)
class some_(F_):
    def pinta(s,t,T):
        e=t/s.D;o=tela(vz(),.5,.42,1.,0,7);i,a=ator_rei(t,1.,0,-.2,.6,1.,pit=-.3);k=.04+.98*e**1.35;d=ruido(3)*.65+.35*(np.mgrid[:2688,:1536][0]/2688.)-k*1.1+.03;d=d.astype(np.float32);i=i+(np.exp(-np.clip(d,0,1)/.02)*(d>0))[...,None]*np.array([50,140,255],np.float32)*1.5;a=(a*np.clip(d/.01,0,1)).astype(np.float32);o=fecho(o,i,a,W*.5,H*.47,.95-.12*e,0,.52,.40,AZL,(.35,.7,1.),1);return brasas(o,T,1.6,420,.55,.05)
def acaba(o,n,t,D,i):
    o=brilho(o,.36,170);J=.16;a=GIRO.get(n);nx=[k for k,_,_ in CENAS];j=nx.index(n);p=GIRO.get(nx[j+1]) if j+1<len(nx) else None
    if a is not None and t<J: o=chicote(o,360*(1-t/J)**1.4,a)
    if p is not None and D-t<J: o=chicote(o,300*(1-(D-t)/J)**1.6,p)
    if n=='acorda': o=o*S(0,.12,t+.03)
    return final(o,i,1.05,1.06)
def fazer(cs,quer,P):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    falta=[n for n in cs if any(a<=i/FPS<b and not os.path.exists(f'{P}/{i:05d}.png') for i in quer for k,a,b in CENAS if k==n)];[heroi(q) for n in falta for q in globals()[n].quem];carrega_ual2() if any(globals()[n].quem for n in falta) else None;LT[0]=Lanterna();LT[0].poe((0,0,1),0);prepara(1080,1920,4);S_=T3.S;bpy.context.view_layer.update();S_.render.threads_mode='FIXED';S_.render.threads=int(os.environ.get('NT','1'))
    for n in falta:
        a,b=next((a,b) for k,a,b in CENAS if k==n);cn=globals()[n](b-a,a);cn.mostra();fi=[i for i in range(math.ceil(a*FPS-1e-6),math.ceil(b*FPS-1e-6))]
        if cn.quem:
            for t in(-.4,-.3,-.2,-.1): cn.passo(t,.1)
        ult=max([i for i in fi if i in quer] or [-1])
        for i in fi:
            if i>ult: break
            t=i/FPS-a
            t0_=time.time()
            CN[:]=[cn,t]
            if cn.quem: cn.passo(t)
            t1_=time.time()
            q=f'{P}/{i:05d}.png'
            if i in quer and not os.path.exists(q): cv2.imwrite(q,acaba(cn.pinta(t,i/FPS),n,t,b-a,i),[cv2.IMWRITE_PNG_COMPRESSION,1]);print('T',n,i,round(t1_-t0_,2),round(time.time()-t1_,2),flush=True)
if __name__=='__main__':
    P=av[1];os.makedirs(P,exist_ok=True)
    if av[2]=='q': qs={int(round(float(x)*FPS)) for x in av[3:]};cs=[k for k,a,b in CENAS if any(a<=i/FPS<b for i in qs)]
    else: k,n=int(av[2]),int(av[3]);cs=av[4:] or [c[0] for c in CENAS];qs={i for i in range(N) if i%n==k}
    fazer(cs,qs,P)
