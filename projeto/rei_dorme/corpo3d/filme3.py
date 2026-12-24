"""filme3.py PASTA k n cena...  |  PASTA q t1 t2 (segundos do filme): cenas de corpo inteiro com captura de movimento"""
import sys,os;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/k3','/tmp/claude-0/s/651813703852/scratchpad/ia']
os.chdir('/tmp/claude-0/s/651813703852/scratchpad/ia');import cv2;sys.argv,av=[sys.argv[0]],sys.argv
import filme as F
from filme import *
import tela3 as T3
from tela3 import Gente,Matrix,Vector,carrega_ual2,Rig,bpy
G_={}
def gente(n):
    if n not in G_: G_[n]=Gente(n,'samurai' if n=='sam' else 'ninja',etnia='asian',idade='young',magro=.55)
    return G_[n]
def dur(c): return Rig.clips[c][0]/24
def atua(g,t,seq,mist=.16):
    """seq: (início, clipe, ponto de partida s, velocidade[, repete])"""
    i=max([k for k,q in enumerate(seq) if q[0]<=t] or [0])
    def fase(q): u=(q[2]+(t-q[0])*q[3])/dur(q[1]);return u%1 if len(q)>4 and q[4] else min(max(u,0),.999)
    q=seq[i];w=S(0,mist,t-q[0]) if i else 1;m=[(q[1],fase(q),max(w,.001))]
    if w<1: p=seq[i-1];m.append((p[1],fase(p),1-w))
    g.r.pose(*m)
class Cam:
    """câmera nivelada: o chão fica preso ao horizonte do cenário"""
    def __init__(s,x,y,h,alvo,lente,hor,rol=0.,luz=(-.6,-.9,.9)):
        s.p=np.array([x,y,h],float);d=np.array([alvo[0]-x,alvo[1]-y]);d/=np.linalg.norm(d);s.f=np.array([d[0],d[1],0]);s.r=np.array([d[1],-d[0],0]);s.l=lente;s.hor=hor;s.luz=np.array(luz,float);T3.camera((x,y,h),(x+d[0],y+d[1],h),lente,rol,luz);T3.cam.data.shift_y=-(.5-hor)
        s.F=lente/36*H;s.rol=rol
    def proj(s,P):
        q=np.asarray(P,float)-s.p;z=np.maximum(q@s.f,.05);u=(q@s.r)/z*s.F;v=-q[...,2]/z*s.F+(s.hor-.5)*H;c,k=math.cos(s.rol),math.sin(s.rol);return np.stack([W/2+u*c-v*k*0+0*k,H/2+v],-1)
def sombra_chao(o,cam,gs,k=.5,bor=7,L=(.35,.55)):
    m=np.zeros((H,W),np.uint8)
    for g in gs:
        for p in g.pecas:
            n=len(p['V']);X=np.empty(n*3,np.float32);p['o'].data.vertices.foreach_get('co',X);X=X.reshape(-1,3);z=np.maximum(X[:,2:3],0);Q=np.c_[X[:,0:1]+z*L[0],X[:,1:2]+z*L[1],np.zeros((n,1))];q=np.round(cam.proj(Q)*16).astype(np.int32)
            if 'tri' not in p: p['tri']=[list(f.vertices) for f in p['o'].data.polygons]
            cv2.fillPoly(m,[q[f] for f in p['tri'][::1]],255,cv2.LINE_8,4) if False else [cv2.fillConvexPoly(m,q[f],255,cv2.LINE_8,4) for f in p['tri'][::2 if n>4000 else 1]]
    m=cv2.GaussianBlur(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))).astype(np.float32)/255,(0,0),bor)[...,None];return o*(1-m*k*np.array([.80,1.,1.05],np.float32))
def atores(o,cam,gs,k=1.4,luz=((1,.86,.80),(1.,.96,.98)),borda=((255,205,165),.95,(-9,4)),foco=0,silh=None,chao=.5,L=(.35,.55),clar=1.):
    if chao: o=sombra_chao(o,cam,gs,chao,L=L)
    im,a=T3.tinta(T3.camadas(f'/dev/shm/k3_{os.getpid()}.exr'),k);im=im[...,:3].astype(np.float32)*clar;im=luzes(im,*luz)
    if silh is not None: im=escuro(im,silh,.93)
    if borda:
        c,f,(dx,dy)=borda;b=cv2.GaussianBlur(np.roll(a,(dy,dx),(0,1)),(0,0),2.2);r=np.clip(a-b,0,1)[...,None]*f;im=im+r*np.array(c,np.float32)
    a=a[...,None]
    if foco: a_=borra(a[...,0],foco)[...,None];im=borra(im*a,foco)/np.maximum(a_,1e-3);a=a_
    return o*(1-a)+im*a
def rastro(o,cam,h,cor=(255,238,215),f=1.,larg=1.):
    """rastro da lâmina: últimos pontos (base, ponta) no mundo"""
    if len(h)<3: return o
    B=np.array([q[0] for q in h]);P=np.array([q[1] for q in h]);n=len(h);u=np.linspace(0,n-1,(n-1)*7+1)
    def cr(X):
        i=np.clip(u.astype(int),0,n-2);t=(u-i)[:,None];g=lambda k:X[np.clip(i+k,0,n-1)];return .5*((2*g(0))+(g(1)-g(-1))*t+(2*g(-1)-5*g(0)+4*g(1)-g(2))*t*t+(-g(-1)+3*g(0)-3*g(1)+g(2))*t**3)
    B,P=cr(B),cr(P);v=np.linalg.norm(np.diff(P,axis=0),axis=1)*24*7;b=cam.proj(P+(B-P)*.55*larg);p=cam.proj(P);m=np.zeros((H,W),np.float32)
    for i in range(len(u)-1):
        k=float(np.clip((v[i]-5)/9,0,1))*(i/(len(u)-1))**1.6
        if k>.01: cv2.fillConvexPoly(m,np.round(np.array([b[i],p[i],p[i+1],b[i+1]])*8).astype(np.int32),k,cv2.LINE_AA,3)
    # fio mais claro na ponta
    for i in range(len(u)-1):
        k=float(np.clip((v[i]-5)/9,0,1))*(i/(len(u)-1))
        if k>.02: cv2.line(m,tuple(int(x*8) for x in p[i]),tuple(int(x*8) for x in p[i+1]),min(1.6,k*1.8),5,cv2.LINE_AA,3)
    m=cv2.GaussianBlur(m,(0,0),1.6);return o+(m*.75*f+borra(m,16)*.55*f)[...,None]*np.array(cor,np.float32)
def mundo(x,y,az,z=0,inc=0): return Matrix.Translation((x,y,z))@Matrix.Rotation(az,4,'Z')@Matrix.Rotation(inc,4,'X')
def clarao(o,t,t0,k=.6): f=max(0,1-abs(t-t0)/.055)*k;return o*(1-f)+f*np.array([255,240,225],np.float32)
def folhas(o,t,n=26,sem=5,cor=(70,70,190)):
    """pétalas/folhas levadas pelo vento"""
    G=np.random.RandomState(sem);u=np.clip(o,0,255).astype(np.uint8).copy()
    for i in range(n): a,b,c,d=G.rand(4);x=((a*1.4+t*(.25+.35*c))%1.4-.2)*W;y=((b+t*(.05+.10*d)+.04*math.sin(t*3+i))%1.1)*H;r=5+10*d;cv2.ellipse(u,(int(x),int(y)),(int(r),max(1,int(r*.5*abs(math.sin(t*4+i))))),t*140*(c+.3)+i*40,0,360,cor,-1,cv2.LINE_AA)
    return u.astype(np.float32)
# --- cenas: estado(t) move os atores (roda em todos os quadros), pinta(t) desenha
class Cena:
    vento=(0,0,0);quem=('sam',)
    def __init__(s,D): s.D=D;s.g={n:gente(n) for n in s.quem};s.h={n:[] for n in s.quem};[g.reinicia() for g in s.g.values()]
    def passo(s,t,dt=1/24):
        for n,(m,seq) in s.poses(t).items(): g=s.g[n];atua(g,t,seq);s.ajusta(n,g,t);g.pousa(m,dt,s.vento);s.h[n]=(s.h[n]+[g.fio()])[-7:]
    def ajusta(s,n,g,t): pass
    def mostra(s):
        for n,g in G_.items(): g.mostra(n in s.quem)
def sala3(t,d,foco=0,des=(0,0),z=1.05,rot=0.): return luzes(avanca(arte('quarto'),d,vp=(.40,.52),fundo=(.21,.24,.14),foco=foco,desl=des,zoom=z,rot=rot),(1.12,.86,.76),(.82,.86,1.0),.2)
class porta(Cena):
    """samurai de guarda, de costas para a câmera; respira e vira o rosto"""
    vento=(3.5,1,0)
    def poses(s,t): return dict(sam=(mundo(0,0,math.pi-.35+.0*t),[(-1,'Idle_Loop',.3,1.,1)]))
    def ajusta(s,n,g,t): v=S(.8,1.5,t);g.r.gira('DEF-head',(0,0,1),.15+.85*v);g.r.gira('DEF-spine.003',(0,0,1),.18*v);[g.r.gira(f'DEF-upper_arm.{l}',(0,1,0),k) for l,k in(('L',-.10),('R',.10))]
    def pinta(s,t,D,T):
        e=S(-.25,D+.2,t);c=Cam(-.55+.75*e,-5.6+1.5*e,1.05,(0,0),44,.55);o=avanca(arte('shoji'),.02+.24*e,vp=(.51,.45),fundo=(.27,.34,.23),desl=(50-90*e,40),zoom=1.10,rot=.02*(1-e),foco=2.0);o=luzes(o,(1.0,.92,.88),(.86,.84,.92),1.57,.8,.6)*vela(T,.05);o=atores(o,c,[s.g['sam']],1.5,luz=((.80,.72,.80),(.92,.78,.74)),borda=((90,190,255),1.5,(8,7)),L=(.2,-.9),chao=.6);o=raios(o,t,OURO,.55,(.5,-.2),1.57,.6);return poeira(nevoa(o,t,(70,60,110),.5,.6,1.05),t,(120,200,255),.8)
class telhado(Cena):
    quem=('n1','n2','n3');vento=(9,2,0);X=dict(n1=(-1.05,.0,.35,1.85),n2=(1.0,.35,-.45,2.30),n3=(.02,-.55,.0,2.75))
    def poses(s,t):
        r={}
        for n,(x,y,az,t0) in s.X.items(): u=t-t0;z=0 if u>=0 else min(7,(-u)*9.5+ -u*-u*0);r[n]=(mundo(x,y,az,z),[(-1,'NinjaJump_Idle_Loop',.4+x,1.,1),(t0-.05,'NinjaJump_Land',.10,1.15),(t0+.85,'Sword_Idle',.1,1.,1)])
        return r
    def passo(s,t,dt=1/24):
        if t<1.2:
            for h in s.h: s.h[h]=[]
            return
        Cena.passo(s,t,dt)
    def ajusta(s,n,g,t): g.r.gira('DEF-spine.001',(1,0,0),.28*S(s.X[n][3]+.7,s.X[n][3]+1.,t))
    def pinta(s,t,D,T):
        e=S(-.2,1.7,t);h=tremor(t,4);o=tela(arte('telhado'),.47+.05*S(0,D,t)+h[0]/1600,.24+.24*e+h[1]/2600,1.16-.17*S(1.0,D,t),-.02);o=nevoa(o,t,(150,104,78),.6,.35,.9,70);o=raios(o,t,AZ,.38,(.25,-.1),1.45);o=chuva(o,t,.42,n=110);yb=H*(1.35-.52*S(.7,1.7,t));c=Cam(.5-.5*S(1.6,D,t),-6.2+1.0*S(1.8,D,t),.55,(.0,0),46,.5);y0=c.proj([0,0,0])[1];T3.cam.data.shift_y+=(yb+16-y0)/H;c.hor+=(yb+16-y0)/H
        if t>1.2: o=atores(o,c,s.g.values(),1.2,silh=(.30,.24,.22),borda=((255,206,165),1.2,(6,7)),chao=0)
        o,fy=telha(o,yb,-.0)
        for x,_,_,t0 in s.X.values():
            u=t-t0;px=c.proj([x,0,0])[0]
            if 0<u<.5:
                for j in range(16): an=math.pi*(1+j/15);r_=u*560*(.5+.5*((j*5)%7)/7);cv2.circle(o,(int(px+math.cos(an)*r_),int(yb+math.sin(an)*r_*.6+u*u*700)),max(1,int(5*(1-u*2))),(235,215,190),-1,cv2.LINE_AA)
        o=chuva(o,t,.85);o=raio_(o,19.05,T);return raio_(o,20.95,T,.45)
class saca(Cena):
    """assume a guarda; a câmera dá a volta"""
    vento=(2,0,0)
    def poses(s,t): return dict(sam=(mundo(0,0,.25-.5*S(.3,1.1,t)),[(-1,'Idle_Loop',.2,1.,1),(.45,'Sword_Block',.0,.9),(1.10,'Sword_Idle',.1,1.,1)]))
    def ajusta(s,n,g,t): g.r.gira('DEF-head',(1,0,0),-.10)
    def pinta(s,t,D,T):
        e=S(-.2,D,t);c=Cam(-1.3+2.0*e,-3.7+.75*e,.95,(-.12,0),46,.50);o=sala3(t,.10+.42*e,3.,(90-170*e,0),1.12,.03-.05*e);o=atores(o,c,[s.g['sam']],1.7,borda=((255,205,170),1.1,(-8,4)));o=rastro(o,c,s.h['sam'],f=.7)
        if .9<t<1.6: u=(t-.9)/.6;b,p=s.h['sam'][-1];x,y=c.proj(b+(p-b)*u);o=o+((np.exp(-((GX-x)**2+(GY-y)**2)/(2*26**2))*1.3+np.exp(-np.abs(GY-y)/5-np.abs(GX-x)/120)+np.exp(-np.abs(GX-x)/5-np.abs(GY-y)/90)*.7)*math.sin(math.pi*u))[...,None]*np.array([255,240,225],np.float32)
        o=raios(o,t,AZ,.5,(-.1,-.1),1.02);return poeira(nevoa(o,t,(110,64,70),.45,.62,1.05),t,(170,200,255),.7)
class sombras(Cena):
    """1º ninja: ataca correndo, o samurai desvia e corta (T=28.9)"""
    quem=('sam','n1');vento=(2,0,0)
    def poses(s,t):
        v=S(1.45,1.8,t);sx=.95+.45*v-.50*S(2.5,2.8,t);nx=-3.6+2.75*S(.1,1.35,t)*1.0+.85*S(1.45,1.8,t)-.0*t;k=S(2.8,3.3,t);nx=nx-.55*k
        return dict(sam=(mundo(sx,.12*v,-math.pi/2),[(-1,'Sword_Idle',.1,1.,1),(1.35,'Sword_Block',.1,1.2),(2.15,'Sword_Regular_A',.0,.62 if t<2.72 else 1.0),(3.1,'Sword_Idle',.0,1.,1)]),
            n1=(mundo(nx,0,math.pi/2),[(-1,'Sprint_Loop',.0,1.05,1),(1.22,'Sword_Regular_B',.0,.95),(2.0,'Sword_Idle',.1,1.,1),(2.80,'Death01',.12,1.25)]))
    def ajusta(s,n,g,t):
        if n=='sam': g.r.gira('DEF-spine.001',(1,0,0),-.38*bump(1.72,.28,t))
    def pinta(s,t,D,T):
        e=S(-.2,D+.2,t);h=tremor(t,5);q=14*max(0,1-abs(t-2.85)/.16)*math.sin(t*90);o=avanca(arte('shoji'),.06+.22*e,vp=(.51,.45),fundo=(.27,.34,.23),desl=(h[0]+30-60*e+q,h[1]),zoom=1.06,rot=.015);o=np.clip(o,0,255)*vela(T,.05)*np.array([.92,.98,1.06],np.float32);c=Cam(.42+h[0]/400+q/300,-7.6+1.3*e,1.0,(.42-.12*e,0),50,.5);y0=c.proj([0,0,0])[1];d=(H*.80-y0)/H;T3.cam.data.shift_y+=d;c.hor+=d
        _,a=T3.tinta(T3.camadas(f'/dev/shm/k3_{os.getpid()}.exr'),1.);m=borra(a,2.2)[...,None];o=o*(1-m*.92*np.array([.90,.97,1.],np.float32));o=rastro(o,c,s.h['sam'],(205,235,255),1.1);o=rastro(o,c,s.h['n1'],(120,170,230),.35);o=clarao(o,t,2.80,.55);o=nevoa(o,t,(60,60,90),.5,.72,1.05);return poeira(luzes(o,(.80,.78,.80),(1.05,1.02,1.0),1.57,.25,.6),t,(140,205,255),.5)
class salto(Cena):
    """2º ninja salta de cima; corte em T=30.5 (t=.9)"""
    quem=('sam','n2');vento=(1,0,0)
    def lento(s,t): return t if t<.62 else .62+(t-.62)*.38 if t<1.05 else .7834+(t-1.05)*1.05   # golpe em lento=.727
    def passo(s,t,dt=1/24): a=getattr(s,'u',s.lento(t)-dt);u=s.lento(t);s.u=u;Cena.passo(s,u,max(u-a,.004))
    def poses(s,u):
        k=min(1,max(0,(u+.15)/.90));x=1.9-1.55*k;y=-.75*k+.55*k*k;z=2.1*math.sin(math.pi*(.42+.58*k))**1.1*(1 if u<.75 else 1);c=S(.74,1.15,u);z=max(0,z)*(1-0*c)
        return dict(sam=(mundo(-.45+.18*S(.45,.75,u),.15,.95-.25*S(.3,.7,u)),[(-1,'Sword_Idle',.3,1.,1),(.28,'Sword_Regular_C',.35,1.15),(1.75,'Sword_Idle',.0,1.,1)]),
            n2=(mundo(x-.55*c,y-.25*c,-1.05-1.6*c,z),[(-1,'NinjaJump_Start',.55,1.),(.05,'Sword_Attack',.25,.9),(.735,'Death01',.25,1.5)]))
    def pinta(s,t,D,T):
        e=S(0,D,t);h=tremor(t,6);c=Cam(-.9+1.5*e+h[0]/300,-3.9+.35*e,.72,(-.02,0),40,.55,.0);o=sala3(t,.45-.22*e,5,(-90+190*e,30),1.18,-.05+.09*e);o=atores(o,c,s.g.values(),1.7,borda=((255,205,170),1.05,(-8,5)));o=rastro(o,c,s.h['sam'],f=1.0,larg=1.);o=rastro(o,c,s.h['n2'],(200,190,255),.5);o=clarao(o,t,.92,.62);o=raios(o,t,AZ,.42,(-.1,-.1),1.02);return poeira(o,t,(170,205,255),.9)
class lua(Cena):
    """3º: os dois correm e se cruzam contra a lua (T=32.5), segundo golpe em 33.1"""
    quem=('sam','n3');vento=(10,2,0)
    def poses(s,t):
        a=min(t,.9);x=-2.35+a*2.55;v=max(0,t-.9);x+=.75*(1-math.exp(-v*3.2));n=2.35-a*2.55-.75*(1-math.exp(-v*3.2));g=S(1.12,1.42,t)
        return dict(sam=(mundo(x,-.12,math.pi/2+math.pi*g*0+0),[(-1,'Sprint_Loop',.1,1.,1),(.52,'Sword_Regular_A',.02,.95),(1.02,'Sword_Regular_B',.0,.85),(1.75,'Sword_Idle',0,1.,1)]),
            n3=(mundo(n,.30,-math.pi/2),[(-1,'Sprint_Loop',.35,1.,1),(.55,'Sword_Regular_B',.02,.9),(1.25,'Hit_Knockback',.0,1.),(1.75,'Sword_Idle',.0,1.,1)]))
    def pinta(s,t,D,T):
        e=S(0,D,t);h=tremor(t,3);o=tela(arte('telhado'),.27+.05*e,.20,1.75+.12*e,.0);o=nevoa(o,t,(150,104,78),.45,.4,1.,60);o=chuva(o,T*.35+3,.35,n=100);yb=H*.70;c=Cam(-.25+.5*e,-7.4+.9*e,.6,(0,0),50,.5);d=(yb+14-c.proj([0,0,0])[1])/H;T3.cam.data.shift_y+=d;c.hor+=d
        o=atores(o,c,s.g.values(),1.3,silh=(.26,.20,.18),borda=((255,214,176),1.15,(5,6)),chao=0);o=rastro(o,c,s.h['sam'],(255,245,232),1.3,1.3);o=rastro(o,c,s.h['n3'],(255,225,200),.6);o=telha(o,yb,.0)[0];o=clarao(o,t,.93,.45);return chuva(o,T*.35,.85)
class queda(Cena):
    """o último cai devagar; a espada escapa em T~38"""
    quem=('sam','n3');vento=(1.5,0,0)
    def poses(s,t):
        q=S(.0,.5,t);return dict(sam=(mundo(-.62,.85,.55),[(-1,'Sword_Idle',.4,.6,1),(1.35,'Idle_Loop',.2,.8,1)]),n3=(mundo(-.02-.10*S(0,1.5,t),-.30,-2.0),[(-1,'Hit_Chest',.1,.2),(.05,'Death01',.15,.78)]))
    def passo(s,t,dt=1/24): s.t=t;Cena.passo(s,t*1.0,dt)
    def ajusta(s,n,g,t):
        if n=='sam': r=math.sin(t*3.2)*.03;g.r.gira('DEF-spine.003',(1,0,0),r+.10*S(1.2,1.9,t));g.r.gira('DEF-head',(1,0,0),.22*S(1.3,2.0,t))
    def pinta(s,t,D,T):
        e=S(-.2,D,t);h=tremor(t,3);c=Cam(.75-1.0*e,-4.7+.35*e,.85,(.10-.36*e,0),40,.535);o=sala3(t,.12+.25*e,3.,(-50+110*e,-10),1.1,.03-.05*e);g=s.g['sam'];cai=t>2.45
        for p in g.esp: p['o'].hide_render=cai
        if cai:
            if not hasattr(s,'sol'): s.sol=s.h['sam'][-1];
        o=atores(o,c,s.g.values(),1.6,borda=((255,205,170),1.05,(-8,5)))
        for p in g.esp: p['o'].hide_render=False
        if cai:
            q=t-2.45;b,p=s.sol;d=(p-b)/np.linalg.norm(p-b);an=1.1*q*2;d=np.array([d[0]*math.cos(an)+.0,d[1],d[2]*math.cos(an)-abs(math.sin(an))]);d/=np.linalg.norm(d);b=b+np.array([.10*q,-.35*q,-.9*q*q+.12*q]);A_=c.proj(b);Z=c.proj(b+d*.80);L=np.hypot(*(Z-A_));o=lamina(o,A_[0],A_[1],math.atan2(Z[1]-A_[1],Z[0]-A_[0]),max(60,L),True,.034,.5,0,.8)
        u=t-1.15
        if 0<u<.6: x,y=c.proj([.2,-.35,0]);o=o+(np.exp(-(((GX-x)/(200+700*u))**2+((GY-y)/(34+130*u))**2))*.40*(1-u/.6))[...,None]*np.array([150,170,205],np.float32)
        o=raios(o,t,AZ,.6,(-.12,-.1),1.0);return poeira(nevoa(o,t,(110,64,70),.45,.64,1.05),t,(170,205,255),.8)
NOVAS=dict(porta=porta,telhado=telhado,saca=saca,sombras=sombras,salto=salto,lua=lua,queda=queda);E3={}
def liga():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def fazer(cs,quer):
    liga();[gente(q) for n in cs for q in NOVAS[n].quem];carrega_ual2();T3.prepara(1080,1920,6);T3.S.render.threads_mode='FIXED';T3.S.render.threads=int(os.environ.get('NT','1'))
    for n in cs:
        a,b=next((a,b) for k,a,b in CENAS if k==n);cn=NOVAS[n](b-a);cn.mostra()
        for t in (-.4,-.3,-.2,-.1): cn.passo(t,.1)
        ult=max([i for i in quer if a<=i/FPS<b] or [-1])
        for i in range(math.ceil(a*FPS-1e-6),math.ceil(b*FPS-1e-6)):
            if i>ult: break
            t=i/FPS-a;cn.passo(t)
            if i in quer and not os.path.exists(f'{P_}/{i:05d}.png'): globals()['F'].__dict__['c_'+n]=lambda t,D,T,cn=cn:cn.pinta(t,D,T);cv2.imwrite(f'{P_}/{i:05d}.png',quadro(i),[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    P_=av[1];os.makedirs(P_,exist_ok=True)
    if av[2]=='q': qs={int(round(float(x)*FPS)) for x in av[3:]};cs=[n for n in NOVAS if any(a<=i/FPS<b for i in qs for k,a,b in CENAS if k==n)]
    else: k,n=int(av[2]),int(av[3]);cs=av[4:] or list(NOVAS);qs={i for i in range(N) if i%n==k}
    fazer(cs,qs)
