"""filme.py — "Um desses quadros não é um quadro": casa em raio traçado + Caio desenhado dentro da luz. 1080x1920, 60 fps"""
import sys,os,json,re,time;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/nv/k30','/tmp/claude-0/s/651813703852/scratchpad/nv/k29'];os.environ['S2']='1'
from base import *
from base import _r,_t,_P
import corpo,elenco,subprocess
from ela import *
import cena3d as C3
FPS=60;VEL=1.10;K='k30/';CAIO=13;RWD,RHT=810,1440
W_=json.load(open(B+K+'w.json'))
SEQ=[('n0_0',.35),('n1_0',1.35),('n2_0',.32),('n3_1',.36),('n4_2',.36),('s0_0',.55),('n5_0',.62)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VEL if n[0]=='n' else 1.;_a+=g;VOZ[n]=round(_a,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',B+K+f'v/{n}.mp3'],capture_output=True,text=True).stdout)/v;_a+=DUR[n]
FALA=_a;palco.PV.clear();palco.PV.update({k:W_[k] for k in VOZ});palco.VOZ.clear();palco.VOZ.update(VOZ);K_={n[:2]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
BL=lambda T,*q:sum(palco.boca(K_[n],T) for n in q)
SUS0=round(fv('n0')+.02,3);SUS1=round(FALA+.95,3);FIM=SUS1+1.10+1.75
RAIOS=[(.55,.8),(SUS0,1.7),(ww('n1','morreu'),.7),(ww('n2','vento'),1.),(ww('n4','voltei'),.8),(SUS1+1.25,.5)]
def raio(T):
    s=0
    for a,f in RAIOS:
        u=T-a
        if 0<=u<1.1: s+=f*(math.exp(-u*16)+.75*(u>.13)*math.exp(-(u-.13)*7)+.35*(u>.36)*math.exp(-(u-.36)*6))
    return s
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
pis=lambda t,*q:.95*(1-max([max(0,1-abs(t-x)/.075) for x in q]+[0]))
# ---------------- luzes
LCOR=(-.18,.42,.89);LSAL=(-.80,.55,-.12);LQUA=(-.25,.42,.87)
def lua(d,T,f=1.): r=raio(T);return (d,tuple(f*x+r*y for x,y in zip((1.5,2.1,3.2),(16,19,26))),.03,1)
QV=(1.05,.50,.17)
def fogo(f,T,i=1.,s=0.): b=i*(.90+.07*math.sin(T*13+s)*math.sin(T*7.3)+.05*math.sin(T*23+s));return (tuple(f),tuple(x*b for x in QV),.012,0)
class S_:
    """um quadro em montagem"""
    def __init__(s,T,cm,d,lu=1.): s.T=T;s.cm=cm;s.l=[lua(d,T,lu)];s.d=[];s.quem=None;s.cz=1e6;s.lz=[];s.am=(.011,.015,.026);s.fog=.010;s.vol=1.;s.dof=.8;s.foco=None;s.ex=1.75;s.p={}
    def vela(s,p,i=1.,acesa=1.,k=0.,cera=.13,inc=0.,esc=1.):
        m,f=vela(p,s.T,acesa,esc,k,cera,inc);s.d+=m
        if acesa>.02: s.l.append(fogo(f,s.T,i*acesa,k))
        return f
    def cort(s,quarto=False):
        x0,x1=(JQ[0],JQ[1]) if quarto else (-.5,.5);v=.10 if quarto else .30
        s.d+=[cortina(x0-.25,x0+.12,.30,2.62,CL-.05,s.T,v),cortina(x1-.12,x1+.25,.30,2.62,CL-.05,s.T,v*1.2,s=2)];return s
    def seis(s,k,**e):
        """ela dentro da moldura; k = como está nesta aparição"""
        E=[dict(yaw=-90,rol=0,boca=0),dict(yaw=-97,rol=3,boca=0),dict(yaw=-84,rol=-5,boca=0,sorri=.4),dict(yaw=-90,rol=9,boca=0,sorri=.8),dict(yaw=-90,rol=-12,boca=.10,sorri=1.)][k];r=.006*math.sin(s.T*1.4);D=(.17,.17,.17,.17,.20)[k];E=E|e;D=E.pop('fundo',D);s.d+=ela(s.T,(-CW-D,F6[1]+.085+r,F6[0]+E.pop('dz',0.)),**(dict(esc=1.52)|E));return s
    def caio(s,fn,z): s.quem=fn;s.cz=z;return s
def gira3(o,a,b): pass
def P3(t,d,a,b,e=1.15,trem=.05,mao=1.,T=0.): u=(t/d)**e;p=[x+(y-x)*u for x,y in zip(a,b)];n=lambda q,s:noi(t*q,s);p[0]+=10*mao*n(1.,1)+40*trem*n(15,9);p[1]+=9*mao*n(1.4,4)+40*trem*n(17,12);p[3]+=.35*mao*n(1.1,2)+1.5*trem*n(14,15);p[4]+=.3*mao*n(1.3,3)+1.5*trem*n(16,18);p[5]+=.35*mao*n(.8,6)+2*trem*n(13,21);return Cam3(*p)
hx=lambda x:'#%02x%02x%02x'%tuple(int(255*min(1,max(0,v))) for v in x)
def luzes2d(q,s,at):
    """as mesmas luzes da casa, no desenho do Caio"""
    q.amb=(.17,.17,.21);q.neb=('#0a1226',40000.);q.expo=1.5;q.rim=(.30,.42,.70);q.teto=.64;q.cam.dof=0
    for p,c,r,d in s.l:
        m=max(c);
        if d: q.lz((at[0]+p[0]*1600,at[1]-p[1]*1600,at[2]+p[2]*1600),hx([x/m for x in c]),min(2.,.32*m/3.2+.10),3600)
        else: q.lz((p[0]*1000,-p[1]*1000,p[2]*1000),'#ffcf9a',1.05*m/1.05,2500)
    for l in s.lz: q.lz(*l)
_ry,_rx=np.mgrid[0:H,0:W].astype(np.float32)
def _tec():
    r=np.random.default_rng(2);t=.5+.25*np.sin(_rx*1.9)+.25*np.sin(_ry*1.9+np.sin(_rx*.95)*1.2);n=sum(a*cv2.resize(r.random((H//z+2,W//z+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC) for z,a in((3,.25),(9,.3),(40,.45)));return (.76+.14*t+.32*n).astype(np.float32)
TEC=_tec()
def desenha2d(s,k):
    """Caio: cor já iluminada + silhueta"""
    M.T=s.T;M.sol=None;M.corte=None;M.fil='#ffc890';q=Q(s.cm);fn,at=s.quem(q);luzes2d(q,s,at);I=revela(q,lambda q:fn(),k);f=skia.Surface(W,H);q.c=f.getCanvas();q.c.clear(0);M.aux=False;M.emi=[];fn();a=f.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,3].astype(np.float32)/255
    m=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);X0,Y0,_=s.cm.p(at);TX_=np.roll(TEC,(int(Y0)%H,int(X0)%W),(0,1))
    # volume: a silhueta "infla" e recebe a luz da vela e da lua pelo lado certo
    al=(m>.5).astype(np.uint8);D_=cv2.distanceTransform(cv2.copyMakeBorder(al,0,0,1,1,cv2.BORDER_REPLICATE),cv2.DIST_L2,3)[:,1:-1];rg=max(8.,30.*s.cm.f/1000*2200/max(600,s.cz)/2);hh=np.sqrt(np.clip(1-(1-np.minimum(D_/rg,1))**2,0,1))*rg;hh=cv2.GaussianBlur(hh.astype(np.float32),(0,0),rg*.16+1);nx=-cv2.Sobel(hh,5,1,0)/8*1.15;ny=-cv2.Sobel(hh,5,0,1)/8*1.15;nn=1/np.sqrt(nx*nx+ny*ny+1);sh=np.zeros((H//4,W//4,3),np.float32);yq,xq=np.mgrid[0:H//4,0:W//4].astype(np.float32)
    for p,c,r,d in s.l:
        mm_=max(c)
        if d: v=s.cm.R@np.array([p[0],-p[1],p[2]]);v=v/np.linalg.norm(v);k=np.maximum(0,(nx*v[0]+ny*v[1]-v[2])*nn);sh+=k[...,None]*np.array([1.,.80,.62],np.float32)*min(1.8,.32*mm_/3.2)
        else:
            v=s.cm.v((p[0]*1000,-p[1]*1000,p[2]*1000));vx=v[0]-(xq*4-540)*s.cz/s.cm.f;vy=v[1]-(yq*4-960)*s.cz/s.cm.f;vz=min(v[2]-s.cz,-160.) if v[2]<s.cz+250 else v[2]-s.cz;q_=np.sqrt(vx*vx+vy*vy+vz*vz);k=np.maximum(0,(nx*vx+ny*vy-vz)*nn/q_);sh+=(k*np.minimum(1.5,mm_*.62/(.12+(q_/1000)**1.5)))[...,None]*np.array([.62,.84,1.05],np.float32)
    for l in s.lz: v=s.cm.v(l[0])-s.cm.v(at);v=v/np.linalg.norm(v);sh+=(np.maximum(0,(nx*v[0]+ny*v[1]-v[2])*nn)*l[2]*.7)[...,None]*np.array([1.05,.85,.68],np.float32)
    sh=.30+.85*sh;sh=sh/(1+.30*np.maximum(sh-.9,0));sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),1.5),(W,H))
    x=(I.astype(np.float32)/255)*TX_[...,None];x=np.clip(x,0,.97)**2.2;x=x*.60/(1.05-x*.66)*sh;return x,a
def quadro(T,k=0,zera=False,w=RWD,h=RHT):
    i=cena(T);a,fn=CENAS[i];b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;t=T-a;s=fn(t,b-a,T);X=A=ca=None
    if s.quem: X,A=desenha2d(s,k);ca=cv2.resize(np.dstack([np.clip((X/1.2)**(1/2.2)*255,0,255),A*255]).astype(np.uint8),(540,960),interpolation=cv2.INTER_AREA);ca=np.ascontiguousarray(ca)
    O,Z=C3.quadro(s.cm,T,s.l,s.d,s.am,s.fog,raio(T)*.35,s.vol,w,h,k,zera or t<1/FPS-1e-6,ca,s.cz)
    return acaba3(O,Z,X,A,s,t,b-a,T,k)
_vg3=(1-.55*np.clip(((_rx/W-.5)/.74)**2+((_ry/H-.48)/.80)**2-.16,0,1))[...,None].astype(np.float32);GR=[np.random.default_rng(i).normal(0,1,(H,W,1)).astype(np.float32) for i in range(4)]
_ant={}
def acaba3(O,Z,X,A,s,t,d,T,k):
    """lente e filme: foco, borrão de câmera, halo, cor de cinema, grão"""
    O=np.maximum(cv2.resize(O,(W,H),interpolation=cv2.INTER_CUBIC),0);Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST);O+=.55*(O-cv2.GaussianBlur(O,(0,0),1.));O=np.maximum(O,0)
    if s.dof>0:
        f0=s.foco or (s.cz if s.quem else float(np.median(Z[800:1120,430:650])));co=np.clip(np.abs(1/np.maximum(Z,100)-1/f0)*f0*s.dof*.40-.13,0,1);co=cv2.GaussianBlur(cv2.resize(co,(270,480),interpolation=cv2.INTER_AREA),(0,0),2.2)
        if co.max()>.05: p=cv2.resize(np.minimum(O,6),(W//2,H//2),interpolation=cv2.INTER_AREA);p=cv2.blur(cv2.blur(p,(9,9)),(7,7));co=cv2.resize(co,(W,H))[...,None];O=O*(1-co)+cv2.resize(p,(W,H))*co
    if X is not None:   # Caio dentro da cena: quem está na frente dele o cobre
        z=cv2.GaussianBlur((Z>s.cz-60).astype(np.float32),(0,0),.8);al=(cv2.GaussianBlur(A,(0,0),.6)*z)[...,None];lv=cv2.GaussianBlur(cv2.resize(O,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),14);lv=cv2.resize(lv,(W,H));bd=np.clip((1-cv2.GaussianBlur(A,(0,0),8))*2.1,0,1)[...,None];X=X*(1+.0*bd)+lv*bd*.22;O=O*(1-al)+X*al
    # borrão de movimento da câmera
    cm=s.cm;q=_ant.get('c')
    if q is not None and _ant['T']<T<_ant['T']+.03 and t>1/FPS*.5:
        z0=float(np.median(Z[::40,::40]));Pw=np.stack([(_gx-540)*z0/cm.f,(_gy-960)*z0/cm.f,np.full_like(_gx,z0)],-1)@cm.R+cm.o;v=(Pw-q.o)@q.R.T;dx=(540+q.f*v[...,0]/v[...,2]-_gx)*.32;dy=(960+q.f*v[...,1]/v[...,2]-_gy)*.32;mv=float(np.hypot(dx,dy).max())
        if mv>1.6:
            dx,dy=[cv2.resize(e.astype(np.float32),(W,H)) for e in(dx,dy)];R=O.copy();n=min(8,3+int(mv/6))
            for j in range(1,n): u=j/(n-1);R+=cv2.remap(O,_rx+dx*u,_ry+dy*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            O=R/n
    _ant.update(c=cm,T=T);l=np.minimum(cv2.resize(O,(W//4,H//4),interpolation=cv2.INTER_AREA),14);b=np.maximum(l-.55,0);g=.16*cv2.GaussianBlur(b,(0,0),3)+.12*cv2.GaussianBlur(b,(0,0),12)+.10*cv2.GaussianBlur(b,(0,0),40)+.05*cv2.blur(cv2.blur(b,(151,1)),(91,3))*np.array([1.25,.9,.75],np.float32);O=O+cv2.resize(g,(W,H))
    if 'fumo' in s.p:
        f=s.p['fumo'];g=np.zeros((H//2,W//2),np.float32)
        for q_ in range(3):
            P_=[]
            for j in range(46): y=j*.0085;a_=y*3.2;P_.append(cm.p(((f[0]+a_*.05*math.sin(y*22-T*2.6+q_*1.1)+a_*.02*math.sin(y*51-T*4+q_))*1000,-(f[1]+y)*1000,f[2]*1000))[:2])
            for j in range(45): cv2.line(g,tuple(int(v/2*8) for v in P_[j]),tuple(int(v/2*8) for v in P_[j+1]),float((1-j/45)**1.3*(.55-.12*q_)*min(1,j/3+.2)),2+j//9,cv2.LINE_AA,3)
        g=cv2.GaussianBlur(g,(0,0),2.2)+.6*cv2.GaussianBlur(g,(0,0),7);O=O+cv2.resize(g,(W,H))[...,None]*np.array([.34,.27,.20],np.float32)
    x=O*s.ex*s.p.get('luz',1.);x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=np.power(np.clip(x,0,1),1/2.2)
    z=cv2.blur(cv2.blur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(17,17)),(17,17));x=x+.20*(x-cv2.resize(z,(W,H)));m=x.mean(2,keepdims=True);sb=np.clip(1-m*2.4,0,1);x=m+(x-m)*1.17+sb*np.array([.016,.004,-.004],np.float32);x=x*_vg3
    cr=s.p.get('cromo',0.)
    if cr>.02: n=int(20*cr)+1;x=np.dstack([np.roll(x[...,0],-n,1),x[...,1],np.roll(x[...,2],n,1)])
    x=x+GR[k%4]*.012;fl=s.p.get('flash',0.);fa=max(0.,s.p.get('fade',0.));x=(x*(1-fl)+fl)*(1-fa);return np.clip(x*255,0,255).astype(np.uint8)
_gy,_gx=np.mgrid[0:H:60,0:W:60].astype(np.float32)
# ---------------- Caio
def REFL(i=1.): return [('#ffc060',.55*i,8,-7,2.4,4.5),('#a8d0ff',.35,-8,-8,4,4)]
def perto(s,x,z,y=-1545,mao=None,clip=('79_73',150),mov=.45,vela_=None,**A):
    """Caio parado, meio corpo; vela_=ponto do mundo (mm) da mão com vela"""
    T=s.T;h=dict(ab=.92,refl=REFL());h.update(A);md=h.get('medo',0.)
    def f(q):
        n=min(400,len(np.load(B+f'cmu/{clip[0]}.npz')['P'])-clip[1]-2);at=corpo.Ator(q,clip[0],clip[1],n,x,z,k=CAIO).pose((T*.9)%(n/60-.1) if False else min(T-cena0(T),n/60-.05));at.fixa(x,y+5*math.sin(T*1.7),z-60,mov).treme(T,md*.6)
        for i,p in enumerate(mao or ()):
            if p is not None: at.alcanca((-1,1)[i],p,1.,(.9,.9,-.1));at.abre[i]=0
        at.achata(.6);return (lambda:at.desenha(lambda c:elenco.cabecaG(c,T,CAIO,**h))),(x,y,z)
    s.caio(f,z-s.cm.o[2] if abs(s.cm.R[2,2])>.7 else float(s.cm.v((x,y,z))[2]));return s
def anda2(s,x,z,arq='08_04',a=30,n=200,costas=False,vel=.9,mao=None,ve=None,**A):
    """andar de captura real; devolve a posição da mão com a vela"""
    T=s.T;t=T-cena0(T);h=dict(ab=.92,refl=REFL());h.update(A);q0=Q(s.cm);n=min(n,len(np.load(B+f'cmu/{arq}.npz')['P'])-a-2);at=corpo.Ator(q0,arq,a,n,x,z,k=CAIO,vira=costas).pose(t*vel+.03);sg_=1 if costas else 1
    hd=at.P[corpo.HD];m=(hd[0]+260,-1130+10*math.sin(t*8),hd[2]+(300 if costas else -300));at.alcanca(1,m,1.,(.9,.9,-.1));at.abre[1]=0;pm=at.P[corpo.RH if not costas else corpo.RH].copy();mh=[at.P[j] for j in(corpo.LH,corpo.RH)];pm=min(mh,key=lambda p:np.linalg.norm(p-np.array(m)))
    def f(q): at.q=q;return (lambda:at.desenha((lambda c:corpo.nuca(c,T,CAIO)) if costas else (lambda c:elenco.cabecaG(c,T,CAIO,**h)),costas)),tuple(hd)
    s.caio(f,float(s.cm.v(at.P[corpo.HP])[2]));return pm,hd
mm=lambda p:(p[0]/1000,-p[1]/1000,p[2]/1000)
def cena(T): return max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6)
cena0=lambda T:CENAS[cena(T)][0]
# ---------------- planos
VC=(.62,.93,3.62);VF=(.62,1.0,7.95)
def corredor(t,d,T,a,b,sx=0,v1=1.,v2=1.,lu=1.,**k):
    s=S_(T,P3(t,d,a,b,**k),LCOR,lu).cort()
    if v1: s.vela(VC,v1)
    if v2: s.vela(VF,v2*.8,k=2.)
    return s.seis(sx) if sx is not None else s
CA=(170,-1500,250,3,1,-2,900)
def a1(t,d,T): s=corredor(t,d,T,CA,(120,-1560,1750,5,1,1,930));s.foco=2600;s.dof=.6;return s
def a2(t,d,T):   # desliza rente aos retratos, até o sexto
    s=corredor(t,d,T,(330,-1600,1500,47,0,3,820),(180,-1620,6250,52,0,-2,860),0,v2=.9,e=1.25);s.vela((-.05,1.02,3.6+3.0*(t/d)),.0,0.);s.foco=1500;return s
def a3(t,d,T):   # da cama dele, pela porta aberta, dá para ver o quadro
    s=S_(T,P3(t,d,(3050,-1150,4900,55,0,4,900),(2500,-1300,5150,56.5,0,-1,1050)),LCOR).cort().seis(0,yaw=-68);s.vela((-.30,.90,6.80),.9);s.l.append(fogo((-.45,1.78,7.25),T,.16));s.vela((1.62,.02,5.05),.75,k=3.);s.foco=3600;s.ex=2.15;return s
def a4(t,d,T):   # do fundo do corredor, olhando de volta: todos os retratos
    s=corredor(t,d,T,(260,-1780,8650,166,4,-4,800),(330,-1560,8250,158,1,2,870),None);s.seis(1,yaw=-140);s.l.append(fogo((-.50,1.80,7.62),T,.20));s.foco=2600;s.vol=.45;s.ex=1.95;return s
def x0(t,d,T):   # o raio: tem alguém em pé no fundo
    s=S_(T,P3(t,d,(60,-1500,2300,0,0,5,1000),(20,-1500,3100,0,0,-4,1150),trem=.7),LCOR).cort();s.d+=ela(T,(.02,1.72,5.15),0,.10,rol=-14,esc=1.45);s.l.append(((.55,2.05,4.25),tuple(q*(.05+.55*min(1.6,raio(T))) for q in(.75,.90,1.25)),.05,0));s.am=(.004,.006,.012);s.fog=.008;s.p=dict(cromo=.5*pul(t,0,4),flash=.25*pul(t,0,16),fade=sm(d-.16,d,t));s.foco=3600;s.vol=.35;return s
def sala(t,d,T,a,b,lu=1.,**k): s=S_(T,P3(t,d,a,b,**k),LSAL,lu);return s
def cadeira(s,T,f=1.): an=7*f*math.sin(T*2.1);s.d+=[(roda(v,-18,1.,(-.55,.0,-2.35),pit=an),m) for v,m in CADEIRA];return s
def b1(t,d,T):   # a sala, com ele no meio
    s=sala(t,d,T,(-900,-2350,-5900,-12,11,-7,800),(-350,-1600,-4950,-7,2,1,860),1.2);cadeira(s,T,.4);h=(440,-1150,-2900);s.vela(mm((h[0],h[1]+10,h[2]-40)),1.15);perto(s,180,-2600,-1560,mao=(None,h),yaw=.25*sm(.3,1.4,t)-.1,pit=.02,ox=.3,ab=pis(t,.9));s.dof=.5;return s
def b2(t,d,T):   # a cadeira dela balança sozinha
    s=sala(t,d,T,(-1500,-620,-4300,-24,-3,4,850),(-1250,-820,-3750,-22,-1,-2,900),1.5);cadeira(s,T,1.);s.vela((.5,.02,-1.9),.8);s.foco=1700;return s
def b3(t,d,T):   # separando as coisas
    s=sala(t,d,T,(350,-1500,-3500,-20,0,-3,1000),(650,-1480,-3250,-14,1,2,1100),1.);h=(790,-1130,-2340);s.vela(mm((h[0],h[1]+10,h[2]-40)),1.1);perto(s,1050,-2050,-1540,mao=(h,(1240,-960,-2300)),yaw=.18,pit=.28,oy=.5,ab=.72*pis(t,.5)/.95+.1,medo=.05);return s
def b4(t,d,T):   # o lustre apagado
    s=sala(t,d,T,(420,-900,-3500,2,-34,-9,850),(180,-1000,-3250,8,-30,6,950),.8);s.vela((.55-.35*t/d,.66,-2.95),1.6);s.foco=1500;return s
def b5(t,d,T):   # anda com a vela
    zz=6300;s=corredor(t,d,T,(200,-1350,1900,2,0,3,900),(-60,-1500,2350,-1,0,-2,980),0,v1=.0,v2=.5,lu=.9);p,h=anda2(s,40,zz,yaw=.10*math.sin(t*1.7),ox=.4*math.sin(t*1.9),medo=.12);s.vela(mm((p[0],p[1]-10,p[2]-45)),1.25,esc=1.45);s.foco=s.cz;return s
def c1(t,d,T):   # noite, só a lua; a câmera rente ao chão
    s=S_(T,P3(t,d,(-250,-260,1700,0,-7,-6,860),(80,-420,3700,0,-7,2,940)),LCOR,1.7).cort().seis(1);s.fog=.016;s.vol=1.3;s.foco=4000;s.am=(.026,.038,.066);s.ex=2.3;return s
def c2(t,d,T):   # respiração: rente à parede, o sexto quadro
    s=S_(T,P3(t,d,(-330,-1560,5900,34,0,3,1000),(-330,-1600,6480,47,0,-2,1200)),LCOR,1.7).cort().seis(1,yaw=-112);s.vela((.30,.75,7.0),.75);s.foco=1000;s.fog=.010;s.am=(.024,.035,.060);s.ex=2.4;return s
def c3(t,d,T):   # vento na janela quebrada
    s=S_(T,P3(t,d,(-260,-1450,7050,-6,-5,5,900),(120,-1650,7500,3,-4,-3,980)),LCOR,1.3).cort();s.foco=1500;s.fog=.006;s.ex=1.9;s.am=(.020,.030,.052);return s
CAMA=(3480,-1290,7650)
def cobertor():
    """cobertor por cima das pernas dele, com pregas"""
    m=C3.ph('cobertor','quatrefoil_jacquard_fabric',c=(.95,.30,.28),ru=1.)
    X,Z=np.meshgrid(np.linspace(2.72,4.24,90),np.linspace(6.90,7.64,60));top=BEDY
    c=np.exp(-((X-3.48)/.36)**4)*(.19*np.clip((Z-6.85)/.62,0,1)**.7);w=.011*np.sin(X*13+3*np.sin(Z*7))*np.sin(Z*11+X*4)+.004*np.sin(X*31+Z*19)
    Y=top+.035+c+w;P=np.stack([X,Y,Z],-1);gx=np.gradient(P,axis=1);gz=np.gradient(P,axis=0);N=np.cross(gz,gx);N/=np.linalg.norm(N,axis=-1,keepdims=True)
    V=np.concatenate([P,N,np.stack([X*1.6,Z*1.6],-1)],-1);a,b,c_,d=V[:-1,:-1],V[:-1,1:],V[1:,1:],V[1:,:-1];return np.stack([a,b,c_,a,c_,d],2).reshape(-1,3,8).astype(np.float32),m
_v=np.concatenate([x.reshape(-1,8) for x in C3.EV])[:,:3];_q=(abs(_v[:,0]-3.45)<.5)&(abs(_v[:,2]-7.6)<.5)&(_v[:,1]<1.);BEDY=float(_v[_q][:,1].max());COB=cobertor()
def c4(t,d,T):   # acorda no quarto
    s=S_(T,P3(t,d,(2900,-1560,5750,-15,-1,-4,1000),(3230,-1500,6480,-9,-1,2,1300)),LQUA,1.8).cort(True);u=sm(.0,.4,t);perto(s,CAMA[0],CAMA[2],CAMA[1]+60+260*(1-u),clip=('40_10',300),mov=.5,mao=((3230,-700,7450),(3750,-710,7440)),ab=pis(t,.9),medo=.55,suor=.7,yaw=-.30*sm(.6,1.1,t),ox=-.6*sm(.5,.7,t),refl=[('#a8d0ff',.6,-8,-8,5,5)]);s.d.append(COB);s.vela((2.36,.63,8.45),0,0.);s.fog=.010;s.am=(.030,.044,.074);s.ex=2.3;s.lz=[((2500,-1900,6300),'#b4ccff',1.6,3400)];return s
def c5(t,d,T):   # a vela apagada, ainda soltando fumaça
    s=S_(T,P3(t,d,(2050,-1080,7750,-22,6,4,1300),(2120,-1040,7850,-20,5,-2,1500)),LQUA,2.0).cort(True);f=s.vela((2.36,.63,8.45),0,0.);s.foco=float(s.cm.v((2360,-900,8450))[2]);s.p['fumo']=f;s.fog=.006;s.am=(.024,.036,.062);s.ex=2.1;return s
def c6(t,d,T):   # as marcas de dedo na parede
    s=S_(T,P3(t,d,(-120,-1650,6350,62,-2,5,1000),(-330,-1760,6620,74,-1,-3,1200)),LCOR,1.2).cort().seis(1);s.d.append(MARCA);s.vela((-.52+.06*math.sin(t),1.16,6.45+.12*t/d),.8,cera=.30);s.foco=650;s.dof=.6;return s
def d1(t,d,T):   # a ligação
    s=sala(t,d,T,(-700,-1500,-4100,-15,0,3,1050),(-420,-1540,-3700,-10,0,-2,1200),1.2);cadeira(s,T,.3);s.vela((.95,.86,-1.72),.9);h=(170,-1390,-2830);tela=caixa((-.036,-.075,-.004),(.036,.075,.004),0,so=True);v=roda(tela,-20,1.,mm((h[0]+4,h[1]-85,h[2]+14)),rol=-8);s.d.append((v,PRE));perto(s,60,-2550,-1555,mao=((-120,-1000,-2700),(h[0]+20,h[1],h[2])),yaw=-.12,ox=-.25+.3*math.sin(t*1.3),ab=pis(t,1.1),boca=.45*abs(math.sin(t*9))*(math.sin(t*2.3)>-.2),medo=.25);s.lz=[((210,-1500,-2850),'#b8d4ff',.8,900),((-500,-1700,-3700),'#ffd0a0',.75,2400)];return s
def d2(t,d,T): s=corredor(t,d,T,(420,-1560,7000,64,1,-3,800),(400,-1640,1900,60,0,3,840),2,v1=1.);s.vela((.30,.9,6.6-4.6*t/d),0,0.);s.foco=1500;return s
def rosto(n,lado=1):
    def f(t,d,T):
        z,y,w,h=QU[n];e=max(d,.4);s=S_(T,P3(t,e,(-330+60*lado,-1000*y,1000*z-170*lado,90-9*lado,0,4*lado,1000),(-470,-1000*y-15,1000*z-40*lado,90-2*lado,0,-2*lado,1080),trem=.03),LCOR,.8);s.vela((-.40,y-.66,z+.52*lado-.22*lado*t/e),.95);s.dof=.4;s.foco=520;s.ex=1.55;return s
    f.__name__='r_'+n;return f
def d8(t,d,T):   # cinco pessoas: ele levanta os olhos
    v=sm(.25,.4,t);s=sala(t,d,T,(-60,-1555,-3380,0,0,-3,1500),(-20,-1560,-3260,0,0,2,1650),1.2);s.vela((.55,.95,-2.9),.75);perto(s,0,-2550,-1555,mov=.3,ab=pis(t,.15),oy=.35*(1-v),ox=.75*v,yaw=.12*v,medo=.35+.3*v,suor=.6);return s
def e1(t,d,T):   # volta ao corredor
    s=corredor(t,d,T,(-330,-1750,-900,-7,3,4,850),(-120,-1620,400,-3,1,-2,900),3,v1=0,v2=0,lu=1.3);p,h=anda2(s,-60,1200,costas=True,vel=.95);s.vela(mm((p[0],p[1]-10,p[2]+30)),1.35,esc=1.45);s.dof=.6;return s
def e2(t,d,T):   # conta: a câmera corre pelos retratos, parando em cada um
    u=t/d*5.999;i=int(u);f=u-i;zs=[1.55,2.72,3.85,4.92,6.05,7.35];g=sm(.0,.45,f);z=(zs[max(0,i-1)]*(1-g)+zs[i]*g) if i else zs[0];s=S_(T,P3(t,d,(230,-1620,1000*z,90,0,2,860),(230,-1620,1000*z,90,0,-2,900),trem=.05),LCOR,1.).cort().seis(3);s.vela((-.18,1.0,z+.25),1.05);s.foco=1150;s.dof=.4;return s
def e3(t,d,T):   # os olhos
    s=S_(T,P3(t,d,(20,-1548,5050,0,0,-3,1900),(10,-1552,5110,0,0,3,2150),trem=.04),LCOR,1.);s.vela((.22,1.22,5.35),.75);perto(s,0,5750,-1550,mov=.25,ab=1.,ox=-.75*sm(.15,.25,t),medo=.95,suor=1.,yaw=-.06,boca=BL(T,'s0')*.35);s.cz=float(s.cz);return s
def f1(t,d,T):   # chega perto do último
    s=S_(T,P3(t,d,(500,-1540,6250,52,0,3,900),(80,-1600,7080,76,0,-2,1000)),LCOR,1.1).cort().seis(3);s.d.append(MARCA);u=t/d;s.vela((.05-.38*u,.78+.05*u,6.75+.22*u),1.05,cera=.28);s.foco=1000;s.dof=.6;return s
def f2(t,d,T):   # sem vidro: a chama passa a borda e entra
    u=sm(0,.9,t/d);s=S_(T,P3(t,d,(-420,-1640,6800,44,1,-4,1000),(-470,-1640,6860,46,1,2,1100)),LCOR,1.1).cort().seis(4,fundo=.24);s.vela((-.62-.24*u,1.07,7.17),.16+.10*u,esc=.9,cera=.33);s.foco=650;s.dof=.5;return s
def f3(t,d,T):   # não tem parede: ela não está mais lá
    u=(t/d);s=S_(T,P3(t,d,(-150,-1600,7350,90,0,3,900),(-560,-1610,7350,90,0,-1,980),e=1.3),LCOR,1.);s.vela((-.52-.55*u,.90,7.20),.85*(1-sm(.80,.86,u)),1-sm(.80,.86,u),cera=.33);s.foco=700;s.dof=.3;s.fog=.003;return s
def f4(t,d,T):   # silêncio no escuro
    s=S_(T,P3(t,d,(-540,-1610,7350,90,0,-1,980),(-600,-1610,7350,90,0,1,1040),trem=.02),LCOR,1.);o=sm(.35,.5,t/d);s.am=(.006,.008,.015);s.dof=.3;s.foco=700
    if o>0: s.d+=ela(T,(-CW-.52+.10*o,1.63,7.35),-90,0,rol=16);s.l.append(((-1.55,1.9,7.15),(.13*o,.155*o,.23*o),.05,0))
    s.ex=2.;return s
def s1(t,d,T):   # o susto
    u=1-math.exp(-t*11);b=int(T*30)%4>0;x=-CW-.80+u*1.36+.10*min(1,t/1.1);tr=.012*math.sin(t*61);s=S_(T,P3(t,d,(170,-1620,7350,90,0,8,900),(120,-1630,7350,90,0,-9,980),trem=.9),LCOR,1.);g=min(1,t*7);y=1.62+tr
    hz=lambda q:(x+.02 if t>.2 else -CW+.05,1.40,7.35+q*(.30-.02*g));mo=[mao3((x-.06+.30*g,1.36,7.35+q*.27),(.55,.75,-q*.25),(-.5,.3,0),1.1,q,1.45,T,gar=.25+.5*(math.sin(t*23+q)*.5+.5)) for q in(-1,1)]
    bz=[[tubo3(suave([(x-.35,1.15,7.35+q*.20),(x-.12,1.16,7.35+q*.34),(x-.07+.30*g,1.34,7.35+q*.27)],8),[.045,.042,.040,.034,.030,.028,.026,.024],MAO_,9)] for q in(-1,1)]
    s.d+=ela(T,(x,y,7.35+tr),-90+6*math.sin(t*37),.25+.75*min(1,t*8),rol=9*math.sin(t*29),mov=1.,pit=-4,maos=mo+bz,esc=1.42);s.l+=[((.42,1.95,7.05),tuple(q*(.35+.65*b) for q in(.95,.98,1.10)),.05,0),((.35,.95,7.75),(.55,.10,.05),.05,0)];s.dof=0.;s.am=(.012,.012,.018);s.p=dict(cromo=.6,flash=.7*pul(t,0,14),fade=sm(d-.10,d,t));s.ex=1.9;return s
def z1(t,d,T):   # o mesmo começo: agora a moldura está vazia
    s=corredor(t,d,T,(175,-1500,235,3,1,-2,900),CA,None);s.foco=2600;s.dof=.6;s.p=dict(fade=1-sm(0,.35,t));return s
CENAS=[(0,a1),(ww('n0','e'),a2),(ww('n0','dormindo'),a3),(ww('n0','vê'),a4),(SUS0,x0),(v0('n1',-.30),b1),(ww('n1','quando'),b2),(ww('n1','vim'),b3),(ww('n1','luz'),b4),(ww('n1','eu',k=1),b5),(v0('n2',-.12),c1),(ww('n2','alguém'),c2),(ww('n2','vento',-.22),c3),(ww('n2','na',k=1),c4),(ww('n2','vela'),c5),(ww('n2','marca',-.22),c6),(v0('n3',-.14),d1),(ww('n3','perguntei'),d2),(ww('n3','meu'),rosto('avo')),(ww('n3','minha',k=1),rosto('celia',-1)),(ww('n3','meus'),rosto('primo1')),(ww('n3','primos',.12),rosto('primo2',-1)),(ww('n3','padrinho',-.18),rosto('padrinho')),(ww('n3','cinco',-.10),d8),(v0('n4',-.16),e1),(ww('n4','contei',-.12),e2),(v0('s0',-.30),e3),(v0('n5',-.34),f1),(ww('n5','vi'),f2),(ww('n5','atrás',-.16),f3),(FALA+.05,f4),(SUS1,s1),(SUS1+1.10,z1)]
C3.pronto()
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='t': print({n:round(v,2) for n,v in VOZ.items()});print([(round(a,2),f.__name__) for a,f in CENAS],'fim',round(FIM,2))
    elif sys.argv[1]=='c':
        r=[]
        for x in sys.argv[3:]:
            i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);u=float(x.split(':')[1]) if ':' in x else .55;b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;T0=CENAS[i][0]+(b-CENAS[i][0])*u;n=8
            try:
                for j in range(n): I=quadro(T0+(j-n+1)/600.,j,zera=j==0) if j==n-1 or True else 0
                r.append(cv2.resize(I,(360,640),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((640,360,3),np.uint8))
        cv2.imwrite(B+K+f'{sys.argv[2]}.jpg',np.hstack(r))
    else:   # fila: cada processo pega um pedaço contínuo por vez
        N=int(FIM*FPS);PD_=[]
        for j,(a,_) in enumerate(CENAS):
            i0=math.ceil(a*FPS-1e-6);i1=min(N,math.ceil((CENAS[j+1][0] if j+1<len(CENAS) else FIM)*FPS-1e-6));n=max(1,round((i1-i0)/75));PD_+=[(i0+(i1-i0)*q//n,i0+(i1-i0)*(q+1)//n) for q in range(n)]
        for a,b in PD_:
            fs=[i for i in range(a,b) if not os.path.exists(B+K+f'f/{i:05d}.jpg')]
            if not fs: continue
            try: os.close(os.open(B+K+f'f/{a:05d}.trava',os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            ult=-9
            for i in fs:
                o=B+K+f'f/{i:05d}.jpg'
                try:
                    if ult!=i-1:
                        for j in range(5,0,-1):
                            if i>=j and (i-j)/FPS>=cena0(i/FPS)-1e-6: quadro((i-j)/FPS,i-j,zera=j==5)
                    cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,94]);os.rename(o[:-4]+'.tmp.jpg',o);ult=i
                except Exception: print(i,traceback.format_exc()[-400:],flush=True)
