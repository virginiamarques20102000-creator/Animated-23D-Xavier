"""filme.py — "Tem alguma coisa comendo as estrelas": tudo pelos olhos do Caio, no espaço. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/tmp/claude-0/s/651813703852/scratchpad/nv/';sys.path[:0]=[_B+'k31',_B+'k29'];os.environ['S2']='1'
from base import *
from base import _r,_t,_P
import elenco,subprocess
from lugares import *
import gente31 as gente
import c3 as C3
FPS=60;VEL=1.06;K='k31/';CAIO=13;PAI=18;MAE=4;RWD,RHT=810,1440
W_=json.load(open(B+K+'w.json'))
SEQ=[('n0_1',.30),('n1_0',.12),('n2_0',1.25),('n3_1',.25),('n4_2',.20),('p0_1',.40),('n5_0',.45),('n6_0',.30),('n7_0',.35),('s0_1',.55)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VEL if n[0]=='n' else 1.;x0_=max(0,W_[n][0][1]-.10);x1_=W_[n][-1][2]+.12;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n[:2]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
X0=round(fv('n1')+.04,3);PISCA=round(v0('s0')+.42,3);SUS=round(fv('s0')+1.05,3);FIM=SUS+1.25+2.45
# ---------------- texturas do céu
def _nuv():
    p=B+'k31/terra/nuv.png'
    if not os.path.exists(p): a=cv2.imread(B+'k31/terra/clouds.png',-1)[...,3].astype(np.float32);cv2.imwrite(p,np.repeat(np.clip(a*1.25,0,255).astype(np.uint8)[...,None],3,2))
_nuv();TER=tuple(C3.tex(f'k31/terra/{n}',4096) for n in('earth-blue-marble.jpg','earth-night.jpg','nuv.png'));VIA=C3.tex('k31/terra/night-sky.png',4096)
def terra(c,r,yaw=0,pit=0,rol=0,apaga=None,cidade=1.,ar=1.): a=apaga or (0,0,-9,.1);return pla(1,c,r,yaw,pit,rol,(ar,1,1),(*a,cidade,1.),TER)
def buraco(d,r,forca=1.,borda=.72,s=0.,cor=(0,0,0)): return pla(4,(d[0]*3000,d[1]*3000,d[2]*3000),r,k=(forca,borda,s),cor=cor)
# ---------------- quadro
class S_:
    def __init__(s,T,cm,set_='vazio',sol=(-.5,.6,-.5),f=4.2): s.T=T;s.cm=cm;s.set=set_;s.sol=sol;s.l=[(sol,(f,f*.93,f*.82),.02,1)] if f else [];s.d=[];s.pl=[];s.am=(.020,.026,.045);s.ex=.95;s.dof=0.;s.foco=None;s.via=1.;s.est=1.;s.vr=base_(70,-28,40);s.si=1.;s.disco=1.;s.fog=0.;s.raio=1.;s.seco=0.;s.cap=1.;s.p={};s.cards=[]
    def azul(s,f=.55,d=(0,-1,.2)): s.l.append((d,(.30*f,.55*f,1.05*f),.35,1));return s
def P3(t,d,a,b,e=1.1,trem=0.,mao=1.):
    u=(t/d)**e;p=[x+(y-x)*u for x,y in zip(a,b)];n=lambda q,s:noi(t*q,s);p[0]+=9*mao*n(.8,1)+40*trem*n(15,9);p[1]+=9*mao*n(.9,4)+40*trem*n(17,12);p[3]+=.7*mao*n(.7,2)+1.6*trem*n(14,15);p[4]+=.6*mao*n(.8,3)+1.6*trem*n(16,18);p[5]+=1.0*mao*n(.6,6)+2*trem*n(13,21);return Cam3(*p)
_ry,_rx=np.mgrid[0:H,0:W].astype(np.float32);_gy,_gx=np.mgrid[0:H:60,0:W:60].astype(np.float32)
GR=[np.random.default_rng(i).normal(0,1,(H,W,1)).astype(np.float32) for i in range(4)]
_vg3=(1-.42*np.clip(((_rx/W-.5)/.74)**2+((_ry/H-.48)/.80)**2-.20,0,1))[...,None].astype(np.float32)
# capacete visto de dentro
def _cap():
    w,h=W//2,H//2;y,x=np.mgrid[-60:h+60,-60:w+60].astype(np.float32);q=(np.abs((x-w/2)/(w*.60))**2.9+np.abs((y-h*.478)/(h*.565))**2.9)**(1/2.9);a=np.clip((q-.965)/.035,0,1);b=np.clip((q-.965)/.16,0,1);bor=.075+.10*np.exp(-((b-.10)/.07)**2)+.05*np.exp(-((b-.45)/.12)**2);an=np.arctan2(y-h*.478,x-w/2);li=np.exp(-((q-.975)/.008)**2);re=np.exp(-((q-.86)/.035)**2)*np.clip(np.sin(an*1.+2.2),0,1)**3+.6*np.exp(-((q-.70)/.012)**2)*np.clip(np.cos(an+2.3),0,1)**14;return a,bor,li,re.astype(np.float32),an
_CA=_cap()
def capacete(O,s,t,k):
    """aro escuro, brilho do vidro e bafo embaixo"""
    T=s.T;dx=60+5*noi(T*.8,71)+s.p.get('cx',0);dy=60+6*noi(T*.7,72);M_=np.float32([[1,0,-dx],[0,1,-dy]]);w,h=W//2,H//2;g=lambda i:cv2.warpAffine(_CA[i].astype(np.float32),M_,(w,h),flags=cv2.INTER_LINEAR)
    a,bo,li,re_,an=[g(i) for i in range(5)];v=s.cm.R@np.array([s.sol[0],-s.sol[1],s.sol[2]]);la=math.atan2(-v[1],-v[0]);f=s.si*max(.15,.5+.5*math.hypot(v[0],v[1]));lu=.25+.75*np.clip(np.cos(an-la),0,1)**2;tm=O.reshape(-1,3)[::997].mean(0)*.5+np.float32([.02,.017,.014]);bo=(bo*lu*f)[...,None]*np.float32([.85,.92,1.])+(bo*.8)[...,None]*tm;li=(li*lu*f*.55)[...,None]*np.float32([.8,.93,1.]);r=(re_*.030*f)[...,None]*np.float32([1.25,1.,.7])
    if s.p.get('verm'): bo=bo+(g(1)*np.clip(np.sin(an)*1.3,0,1)*s.p['verm'])[...,None]*np.float32([.05,.12,.95])
    x=np.maximum(0,math.sin(T*2.1+.6))**1.5*s.p.get('bafo',1.);yy=_ry[::2,::2]/H;xx=_rx[::2,::2]/W;b=(np.exp(-(((xx-.5)/.30)**2+((yy-.93)/.085)**2))*.026*x)[...,None]*(np.float32([1.,.95,.9])*(.25+f));Z_=cv2.resize(np.dstack([bo+li,a]),(W,H));O=O+cv2.resize(r+b,(W,H));al=Z_[...,3:]*s.cap;return O*(1-al)+Z_[...,:3]*al
# ---------------- gente desenhada, deitada na grama ou de pé na porta
def carta(fn,w=1300,h=2080,ox=650,oy=480):
    """desenha em (0,0)=olhos; devolve cor linear, alfa, relevo"""
    f=skia.Surface(w,h);c=f.getCanvas();c.clear(0);c.translate(ox,oy);M.aux=False;M.emi=[];fn(c);a=f.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)/255;al=a[...,3];rg=a[...,:3]/np.maximum(al,1e-3)[...,None];D_=cv2.distanceTransform((al>.5).astype(np.uint8),cv2.DIST_L2,3);r=70.;hh=np.sqrt(np.clip(1-(1-np.minimum(D_/r,1))**2,0,1))*r;hh=cv2.GaussianBlur(hh,(0,0),9);nx=-cv2.Sobel(hh,5,1,0)/8;ny=-cv2.Sobel(hh,5,0,1)/8;n=1/np.sqrt(nx*nx+ny*ny+1);return rg**2.2,al,(nx*n,ny*n,n)
def poe_carta(O,Z,s,c):
    """c=(fn,origem dos olhos,(eixo x),(eixo y p/ baixo),luzes[(dir no papel xyz,cor)],escala,sombra)"""
    fn,o,ex,ey,lz,e,so=c[:7];X,al,(nx,ny,nz)=carta(fn);w,h=X.shape[1],X.shape[0];o,ex,ey=[np.array(q,float) for q in(o,ex,ey)];sh=np.zeros_like(X)
    for dr,cor in lz: dr=np.array(dr,float);dr/=np.linalg.norm(dr);sh+=(np.maximum(0,nx*dr[0]+ny*dr[1]+nz*dr[2])**1.1)[...,None]*np.float32(cor[::-1])
    X=X*sh;p=lambda u,v:s.cm.p(tuple((lambda q:(q[0]*1000,-q[1]*1000,q[2]*1000))(o+ex*(u-650)*e/1000+ey*(v-480)*e/1000)));Q4=[(0,0),(w,0),(w,h),(0,h)];P4=[p(*q) for q in Q4]
    if min(q[2] for q in P4)<80: return O
    H_=cv2.getPerspectiveTransform(np.float32(Q4),np.float32([q[:2] for q in P4]));H2=cv2.getPerspectiveTransform(np.float32(Q4),np.float32(Q4));wa=lambda q,i=cv2.INTER_AREA:cv2.warpPerspective(q,H_,(W,H),flags=cv2.INTER_LINEAR)
    m=cv2.warpPerspective(cv2.GaussianBlur(np.dstack([X*al[...,None],al]),(0,0),max(.01,.35*w/max(60,abs(P4[1][0]-P4[0][0])))),H_,(W,H),flags=cv2.INTER_LINEAR);al2=m[...,3]
    iz=cv2.warpPerspective(np.float32([[1/P4[0][2],1/P4[1][2]],[1/P4[3][2],1/P4[2][2]]]),cv2.getPerspectiveTransform(np.float32([(0,0),(1,0),(1,1),(0,1)]),np.float32([q[:2] for q in P4])),(W,H),flags=cv2.INTER_LINEAR);zc=1/np.maximum(iz,1e-7)
    fr=np.clip((Z-(zc-c[7] if len(c)>7 else zc-45))/12+.5,0,1);fr=cv2.GaussianBlur(fr,(0,0),.7);k=al2*fr
    if so: b=cv2.GaussianBlur(cv2.resize(al2,(W//4,H//4)),(0,0),10);b=np.roll(b,(5,4),(0,1));O=O*(1-.72*so*cv2.resize(b,(W,H)))[...,None]
    return O*(1-k[...,None])+m[...,:3]*fr[...,None]
_ant={}
def quadro(T,k=0,zera=False,w=RWD,h=RHT):
    i=cena(T);a,fn=CENAS[i];b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;t=T-a;M.T=T;s=fn(t,b-a,T);C3.usa(s.set)
    O,Z=C3.quadro(s.cm,T,s.l,s.d,s.am,s.fog,s.raio,1.,w,h,k,zera or t<1/FPS-1e-6,s.sol,s.si,s.disco,s.pl,s.via*.9,s.est,s.vr,s.seco,VIA);return acaba(O,Z,s,t,b-a,T,k)
def acaba(O,Z,s,t,d,T,k):
    O=np.maximum(cv2.resize(O,(W,H),interpolation=cv2.INTER_CUBIC),0);Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST);O+=.45*(O-cv2.GaussianBlur(O,(0,0),1.));O=np.maximum(O,0)
    for c in s.cards: O=poe_carta(O,Z,s,c)
    if s.dof>0:
        f0=s.foco or float(np.median(Z[800:1120,430:650]));co=np.clip(np.abs(1/np.maximum(Z,100)-1/f0)*f0*s.dof*.40-.13,0,1);co=cv2.GaussianBlur(cv2.resize(co,(270,480),interpolation=cv2.INTER_AREA),(0,0),2.2)
        if co.max()>.05: p=cv2.resize(np.minimum(O,6),(W//2,H//2),interpolation=cv2.INTER_AREA);p=cv2.blur(cv2.blur(p,(9,9)),(7,7));co=cv2.resize(co,(W,H))[...,None];O=O*(1-co)+cv2.resize(p,(W,H))*co
    cm=s.cm;q=_ant.get('c')
    if q is not None and _ant['T']<T<_ant['T']+.03 and t>1/FPS*.5:
        z0=float(np.median(Z[::40,::40]));Pw=np.stack([(_gx-540)*z0/cm.f,(_gy-960)*z0/cm.f,np.full_like(_gx,z0)],-1)@cm.R+cm.o;v=(Pw-q.o)@q.R.T;dx=(540+q.f*v[...,0]/v[...,2]-_gx)*.45;dy=(960+q.f*v[...,1]/v[...,2]-_gy)*.45;mv=float(np.hypot(dx,dy).max())
        if mv>1.6:
            dx,dy=[cv2.resize(e.astype(np.float32),(W,H)) for e in(dx,dy)];R=O.copy();n=min(8,3+int(mv/6))
            for j in range(1,n): u=j/(n-1);R+=cv2.remap(O,_rx+dx*u,_ry+dy*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            O=R/n
    _ant.update(c=cm,T=T)
    if 'rosto' in s.p: O=s.p['rosto'](O)
    l=np.minimum(cv2.resize(O,(W//4,H//4),interpolation=cv2.INTER_AREA),14);b=np.maximum(l-.60,0);g=.14*cv2.GaussianBlur(b,(0,0),3)+.11*cv2.GaussianBlur(b,(0,0),12)+.09*cv2.GaussianBlur(b,(0,0),40)+.07*cv2.blur(cv2.blur(b,(171,1)),(101,3))*np.float32([1.35,.95,.7]);O=O+cv2.resize(g,(W,H))
    # reflexos de lente quando o sol aparece
    if s.si>.1 and s.disco>.1 and s.p.get('flare',1):
        so=np.array(s.sol,float)/np.linalg.norm(s.sol)*1e6;v=cm.R@np.array([so[0],-so[1],so[2]])
        if v[2]>0:
            sx,sy=540+cm.f*v[0]/v[2],960+cm.f*v[1]/v[2]
            if -300<sx<W+300 and -400<sy<H+400:
                vis=1. if not(0<=sx<W and 0<=sy<H) else float(np.clip(O[int(sy),int(sx)].max()/8,0,1));vis*=s.si*s.disco
                if vis>.03:
                    F=np.zeros((H//4,W//4,3),np.float32);yq,xq=_ry[::4,::4],_rx[::4,::4]
                    for u,r,c_,f in((.35,60,(.9,.5,.2),.06),(.62,28,(.3,.8,.6),.12),(1.25,120,(.7,.45,.25),.05),(1.55,46,(.25,.5,1.),.10),(1.9,190,(.9,.45,.3),.04)): X,Y=sx+(540-sx)*u,sy+(960-sy)*u;q_=np.hypot(xq-X,yq-Y);F+=(np.clip((r-q_)/8,0,1)*(.35+.65*np.clip(q_/r,0,1)**3))[...,None]*np.float32(c_)*f
                    F+=(np.exp(-np.abs(yq-sy)/9)*np.exp(-np.abs(xq-sx)/420)*.55)[...,None]*np.float32([1.,.62,.32]);an=np.arctan2(yq-sy,xq-sx);q_=np.hypot(xq-sx,yq-sy);F+=(np.abs(np.cos(an*3+.3))**60*np.exp(-q_/230)*.9)[...,None]*np.float32([.7,.9,1.]);O=O+cv2.resize(F,(W,H))*vis
    if s.cap>0: O=capacete(O,s,t,k)
    x=O*s.ex*s.p.get('luz',1.);x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=np.power(np.clip(x,0,1),1/2.2)
    z=cv2.blur(cv2.blur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(17,17)),(17,17));x=x+.16*(x-cv2.resize(z,(W,H)));m=x.mean(2,keepdims=True);x=m+(x-m)*1.20;x=x*_vg3;x=x*.985+np.float32([.012,.010,.013])
    cr=s.p.get('cromo',0.)
    if cr>.02: n=int(20*cr)+1;x=np.dstack([np.roll(x[...,0],-n,1),x[...,1],np.roll(x[...,2],n,1)])
    fo=s.p.get('foto',0.)   # lembrança: mais quente, borda clara
    if fo: m=x.mean(2,keepdims=True);x=x*(1-.16*fo)+fo*(.16*m*np.float32([.62,.95,1.22])+np.float32([.006,.012,.022]))
    x=x+GR[k%4]*.010;fl=s.p.get('flash',0.);fa=max(0.,s.p.get('fade',0.));x=(x*(1-fl)+fl)*(1-fa)
    pi_=s.p.get('pisca')
    if pi_ is not None and pi_<1: ab=pi_**1.3;meia=(.0+1.35*ab)*np.maximum(0,1-((_rx/W-.5)*2/(1.05+.9*ab))**2);x=x*np.clip((meia-np.abs((_ry/H-.5)*2))/(.05+.12*ab)+.5*ab,0,1)[...,None]
    return np.clip(x*255,0,255).astype(np.uint8)
def cena(T): return max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6)
cena0=lambda T:CENAS[cena(T)][0]
# ---------------- planos: espaço
CORDA=mat('cabo','ph/tx/leather_white_d.jpg','ph/tx/leather_white_n.jpg',c=(1.15,1.1,1.),ru=.8,nf=.8)
def cabo(P,T,r=.016,n=90,f=1.):
    q=suave(P,n);k=np.linspace(0,1,n);w=np.sin(k*math.pi);q[:,0]+=w*.05*f*np.sin(k*9-T*.9);q[:,1]+=w*.05*f*np.sin(k*7-T*.7+1);return [tubo3(q,r*(1+.10*np.sin(k*n*2.2)),CORDA,10,8,2)]
def flutua(T,s=0): return np.array([.010*noi(T*.8,s+1),.012*noi(T*.7,s+2),.008*noi(T*.6,s+3)])
def a1(t,d,T):   # estrelas sumindo; a Terra embaixo; as luvas soltas
    u=t/d;s=S_(T,P3(t,d,(0,0,0,6,-8,-7,900),(0,0,350,-3,-1,4,980)),sol=(-.86,.36,.22),f=5.).azul(.8);s.pl=[buraco(nor3((-.05+.34*u,.36,1)),.17+.20*u,1.,.80,1.),pla(2,(260,430,2400),62,20,10,12),terra((-150,-1500,1500),1300,-55,-32,14)];s.vr=base_(64,-18,58)
    f=flutua(T);o=np.array([0,0,.35*u]);s.d+=braco(o+f+(-.17,-.21,.52),(.22,.62,.75),(-.35,.85,-.5),o+(-.30,-.62,.05),1,.05+.05*math.sin(T*1.3),1.,.15)+braco(o+flutua(T,9)+(.19,-.27,.50),(-.30,.50,.8),(.35,.85,-.45),o+(.32,-.64,.05),-1,.12+.06*math.sin(T*1.1),.9,.25);return s
nor3=lambda v:tuple(np.array(v,float)/np.linalg.norm(v))
def a1b(t,d,T):  # Marte, e a coisa passa por cima
    u=sm(.0,.85,t/d);s=S_(T,P3(t,d,(0,0,0,-6,-2,5,2300),(0,0,0,-7,-3,-3,3300),trem=.10),sol=(-.8,.35,-.35),f=5.);c=nor3((.125,.045,1));s.pl=[buraco(nor3((c[0]-.30+.32*u,c[1]+.14-.14*u,1)),.12+.04*u,1.,.78,3.),pla(2,(c[0]*2400,c[1]*2400,2400),135,20+t*3,14,22,cor=(1.5,1.35,1.2))];s.via=4.2;s.est=2.2;s.ex=1.15;s.vr=base_(20,-10,80);s.p=dict(flare=0);return s
def a2(t,d,T):   # olhando para baixo: as botas, o cabo e a Terra inteira
    u=t/d;s=S_(T,P3(t,d,(0,60,-60,9,60,-12,700),(60,20,60,-12,68,10,780)),sol=(-.75,.55,-.25),f=3.4).azul(.9);s.pl=[terra((250,-2700,900),1500,95+u*4,28,-20)];s.via=.6
    for q in(-1,1):
        f=flutua(T,20+q)*2;h_=np.array([q*.15,-.36,-.42]);j=np.array([q*.19+.04*math.sin(T*.8+q),-.66,.20+.05*math.sin(T*.7+q*2)])+f;p=np.array([q*.17,-1.02,.70+.06*math.sin(T*.6+q)])+f;k=np.linspace(0,1,120);s.d.append(tubo3(suave([h_,j,p],120),.082-.010*k+.0022*np.sin(k*150)+.0025*np.sin(k*47),TEC,30,7,3));Q_=suave([h_,j,p],50);s.d.append(tubo3(Q_[28:32],.0785,AMA,30));sd=np.array(nor3(p-j));dr=np.array(nor3((q*.16,.81,.58)));QB=suave([p-sd*.02,p+sd*.05,p+sd*.12+dr*.01,p+sd*.135+dr*.10,p+sd*.13+dr*.20,p+sd*.125+dr*.27],26);rB=np.interp(np.linspace(0,1,26),[0,.25,.45,.65,.85,.95,1],[.088,.092,.100,.092,.080,.055,.004]);s.d+=[tubo3([p-sd*.045,p-sd*.04,p-sd*.01,p-sd*.005],[.080,.094,.094,.080],ANEL,28),tubo3(QB,rB,LUV,26,5,3),tubo3(suave([p+sd*.20+dr*.0,p+sd*.205+dr*.10,p+sd*.195+dr*.26],16),np.linspace(.075,.055,16),BOR,18)]
    s.d+=cabo([(.42,-.05,-.10),(.34,-.75,.45),(.10,-1.35,.95),(-.55,-2.1,1.5),(-.25,-3.4,2.4),(.9,-4.6,3.4),(1.6,-6.5,5.0)],T,.0095,190,1.5);return s
def casco(t,d,T,a,b,**k): s=S_(T,P3(t,d,a,b,**k),'nave',(-.62,.62,-.35),2.7);s.pl=[terra((300,-1450,1900),1250,-30,20,18)];return s.azul(.55)
CHV=[(v,m) for v,m in obj('ratchet_wrench',(0,0,0),so=True)]
def a3(t,d,T):   # o conserto: luvas, chave, fios
    u=t/d;s=casco(t,d,T,(60,-2860,-560,3,40,6,960),(-20,-2790,-430,-3,42,-4,1100));g=26*math.sin(T*4.2);f=flutua(T,5);p=np.array([.17,2.40,-.17])+f;
    s.d+=braco(p,(-.62,-.42,.62),(-.2,.86,.3),(.52,2.36,-.72),-1,(.55,.72,.78,.80),.1,.9);s.d+=braco(np.array([-.24,2.37,-.10])+flutua(T,8),(.60,-.45,.55),(.2,.85,.3),(-.55,2.34,-.72),1,.30,.6,.5)
    for v,m in CHV: s.d.append((roda(roda(v,0,1.5,(0,.0,0),pit=90),g,1.,p+np.array([-.115,-.055,.09])),m))
    r=random.Random(int(T*30))   # faíscas do fio solto
    if math.sin(T*9)+math.sin(T*5.3)>.75:
        o=np.array([-.02,2.255,.06]);s.l.append((o+(0,.08,0),(.5,.75,1.3),.01,0))
        for _ in range(12): d_=np.array([r.gauss(0,1),abs(r.gauss(0,1)),r.gauss(0,1)]);d_/=np.linalg.norm(d_);l=r.uniform(.03,.20);s.d.append((tubo3([o+d_*l*.6,o+d_*l],.0011,LAM,4)[0],LAM))
    s.foco=850;s.dof=.5;return s
def x0(t,d,T):   # o sol é coberto de repente
    u=sm(.10,.34,t);e=u;s=S_(T,P3(t,d,(0,-2900,-1500,8,-14,-6,820),(60,-2950,-1420,2,-17,5,900),trem=.30*u),'nave',nor3((-.02,.40,1.)),5.2*(1-.97*e));s.disco=1.;s.l.append(((0,1,-.2),(.10,.14,.26),.4,1));s.si=1.;q=nor3((.55-.55*u,.40+.25*(1-u),1));s.pl=[buraco(q,.62,1.,.93,5.,(.9,.32,.08) if u>.6 else (0,0,0)),terra((300,-1450,1900),1250,-30,20,18,ar=1-.6*u)];s.via=1.
    s.d+=braco(np.array([-.16,2.80,-1.05])+flutua(T),(.18,.75,.55),(-.4,.6,-.7),(-.34,2.36,-1.55),1,.12,.9,.2);s.ex=.9+.5*u;s.p=dict(luz=1-.25*u);return s
# ---------------- o quintal
LAR=(1.,.56,.22)
def noite(t,d,T,a,b,casa=1.,lua=1.,**k):
    s=S_(T,P3(t,d,a,b,**k),'quintal',nor3((-.45,.75,-.42)),0);s.l=[(s.sol,(.42*lua,.60*lua,1.05*lua),.05,1),((.9,2.15,6.0),tuple(5.2*casa*q for q in LAR),.10,0),((.15,1.6,4.55),tuple(1.5*casa*q for q in LAR),.35,0)];s.am=(.016,.025,.048);s.cap=0;s.si=1.;s.disco=0.;s.seco=1.;s.via=1.9;s.est=1.25;s.vr=base_(35,-55,30);s.fog=.0025;s.ex=1.35;s.d+=varal(T);s.p=dict(foto=.55);s.raio=0.;return s
def _dorme(k,e,T,ab,ox,oy,boca,sorri,maos,cab=1.,**q):
    def f(c):
        elenco.pessoa(c,T,k,0.,0.,boca,ab,ox,oy,.24,0,sorri,pernas=-1,maos=maos,refl=[('#bcd4ff',.8,-8,-9,3,3),('#ffd9a0',.5,9,6,2,3)],treme=0)
    return f
LD=[((-.35,-.25,.9),(.36,.42,.56)),((.35,-1.,.35),(.85,.50,.22))]
def _men(T,ab,ox,oy): return lambda c:gente.menino(c,T,ab,ox,oy,.27,[(-150,560,30),(120,600,-30)],refl=[('#bcd4ff',.8,-8,-9,3,3),('#ffd9a0',.5,9,6,2,3)])
def deitados(s,T,pai=True,ap=0.,boca=0.,ol=(0,-.2),so=.27):
    b=.95*(1-max(0,1-abs(((T+.8)%2.9)-.1)/.09));b2=.95*(1-max(0,1-abs(((T)%3.4)-.2)/.09));q=lambda a:((math.cos(a),0,math.sin(a)),(math.sin(a),0,-math.cos(a)));s.cards.append((_men(T+3,b2,*ol),(.30,.13,.16),*q(.10),LD,.62,1.))
    if pai: s.cards.append((_dorme(PAI,1,T,b,*ol,boca,so,[(-60,560,40),(330-20*ap,-10-190*ap,8+8*math.sin(T*2))]),(-.34,.15,.36),*q(-.07),LD,1.02,1.))
def b1(t,d,T):   # de cima: pai e filho deitados na grama
    u=t/d;s=noite(t,d,T,(-60,-1050,220,10,88,-12,800),(0,-1900,-60,-6,86,7,860),e=.8);deitados(s,T,ap=sm(.35,.7,u));s.p.update(pisca=sm(0,.20,t));return s
def b2(t,d,T):   # olhos dele: o braço do pai apontando as estrelas
    u=t/d;s=noite(t,d,T,(330,-330,-700,16,-46,-6,720),(300,-370,-600,4,-40,5,800));w=.05*math.sin(T*2.2);p=np.array([.10+w,.86,-.12]);h_=(eixo(luva_((0.,.95,.98,.98),.1,.95),p,(.30+w,.86,-.38),(-.5,-.10,-.85),1.12,1),PELP);s.d+=[h_,tubo3(suave([p-(.0,.03,.0),(-.02+w*.5,.70,-.20),(-.14,.50,-.32)],16),np.linspace(.034,.050,16),PELP,18),tubo3(suave([(-.05+w*.4,.655,-.225),(-.14,.50,-.32),(-.42,.10,-.50)],24),.068+.004*np.sin(np.arange(24)*1.1),CAMP,22,6,2)]
    s.via=2.3;s.est=1.5;s.fog=0.;return s
PELP=mat('pelepai',c=(.52,.27,.17),ru=.6,re=.3,tipo=4);CAMP=mat('camisapai',None,'ph/tx/denim_fabric_03_n.jpg',c=(.70,.08,.06),ru=.95,nf=.5)
def _mae(c): elenco.pessoa(c,M.T,MAE,.0,0,.3,.9,0,0,0,0,.4,pernas=-1,maos=[(-300,520,-40),(330+26*math.sin(M.T*6),40,16*math.sin(M.T*6))],treme=0)
def _paisil(c): elenco.pessoa(c,M.T,PAI,0,0,0,.9,0,0,0,0,0,pernas=-1,maos=[(-330,900,180),(330,900,180)],treme=0)
def porta(s,fn,cor=.10,e=.98,x=.06,rim=1.): s.cards.append((fn,(x,1.52*e,4.93),(1,0,0),(0,-1,0),[((0,0,1),(cor*.6,cor*.7,cor)),((.9,-.4,.10),(1.6*rim,.80*rim,.28*rim)),((-.9,-.3,.1),(1.1*rim,.55*rim,.2*rim))],e,0.,250))
def b3(t,d,T):   # a mãe chama da porta
    s=noite(t,d,T,(-500,-620,700,-7,-2,5,1080),(-300,-900,1750,-4,-2,-3,1200));porta(s,_mae,.55);s.dof=.3;s.foco=3400;return s
def b4(t,d,T):   # o rosto do pai, bem perto
    u=t/d;bo=.55*abs(math.sin(T*9.1))*abs(math.sin(T*3.7+.4))*(1-sm(.86,.97,u));s=noite(t,d,T,(-250,-900,250,6,86,-9,900),(-150,-790,300,-7,86,8,980));deitados(s,T,boca=bo,ol=(.30+.15*math.sin(T*.9),-.10),so=.20);s.p.update(pisca=1-sm(.90,1.,u) if d-t<.2 else 1.);return s
def c1(t,d,T):   # o planeta dos anéis e a mão que fecha em volta
    u=t/d;g=sm(.18,.86,u);tr=max(0,g-.72)*1.2;s=S_(T,P3(t,d,(0,0,0,3,-1,6,820),(0,-300,1500,-2,0,-5,900),trem=.25*tr),sol=nor3((-.75,.45,-.55)),f=5.);s.l+=[(nor3((.6,-.1,.5)),(1.6,.50,.14),.2,1),(nor3((-.3,-.6,-.7)),(.25,.32,.5),.3,1)];c=np.array([4.,8.,155.]);s.pl=[pla(3,c,27*(1-.03*g),T*4,24,-22,k=(sm(.55,1.,u)*1.5,.0+.55*sm(.6,1.,u))),buraco(nor3((.30,-.62,1)),.62,1.,.86,8.)]
    k_=1.05-.0*g;p=c+np.array([50-16*g,-92+20*g,4.]);s.d+=mao_dem(T,p,nor3((-.36+.05*g,.92,-.06)),nor3((.45,.10,1.)),400,1,.05+.36*g,1.0-.4*g,.10+.8*g);s.raio=.8+.6*g;s.via=1.1;s.ex=1.05;return s
RAD=[(v,m) for v,m in obj('vintage_radio_transceiver',(0,0,0),so=True)]
def c2(t,d,T):   # o rádio no pulso liga sozinho
    on=sm(.42,.46,t/d)*(1 if math.sin(T*47)+math.sin(T*31)>-.9 or t/d>.75 else .15);s=casco(t,d,T,(0,-2960,-900,4,26,-5,1050),(20,-2930,-820,-2,30,4,1300),trem=.06*on);p=np.array([.06,2.70,-.36])+flutua(T,4);s.d+=braco(p,(.90,.10,.35),(.0,.90,-.42),(-.34,2.52,-.72),1,.35+.08*on,.3,.6,(0,-.02,0));c=np.array([-.045,2.755,-.435])+flutua(T,4)
    M4=lambda v,e=1.:roda(v,14,e,c,pit=-38);cx=lambda a,b,m:s.d.append((M4(caixa(a,b,m,so=True)),m));cx((-.085,-.03,-.055),(.085,.020,.055),PL2);cx((-.075,.020,-.045),(.075,.026,.045),ESC);cx((-.066,.026,-.012),(.02,.0275,.036),AMB if on>.5 else VSC)
    for i in range(6): cx((-.066+i*.015,.026,-.038),(-.058+i*.015,.030,-.020),ANEL)
    if on>.5:
        for i in range(7): h_=.004+.030*abs(math.sin(T*(11+i*2.3)+i)*math.sin(T*(7+i)));cx((-.062+i*.0115,.0272,-.008),(-.054+i*.0115,.0282,-.008+h_),BRT2)
    s.d.append((M4(roda(ESF,0,.0095,(.050,.028,.022))),LVM if on>.5 else VSC));s.d.append((M4(roda(lat([(0,.014),(.016,.013),(.017,.0)],18),0,1.,(.050,.026,-.018))),ANEL));s.l.append((c+np.array([.02,.10,-.07]),(.16*on,.05*on,.012*on),.02,0));s.foco=560;s.dof=.6;s.p=dict(verm=.5*on);return s
AMB=mat('telaamb',c=(1.,.45,.10),em=.9,tipo=2);BRT2=mat('barra',c=(1.,.85,.5),em=3.2,tipo=2)
def visor(T,boca=0.,medo=.6,forca=.5,ox=0.,oy=0.,cor=(.45,.62,1.),vm=.6,e=1.5,ab=.95):
    """o rosto do Caio refletido por dentro do vidro"""
    def f(O):
        g=skia.Surface(W//2,H//2);c=g.getCanvas();c.clear(0);c.scale(.5,.5);c.translate(540+8*noi(T*.8,3),940+9*noi(T*.7,5));c.scale(-e,e);M.aux=False;M.emi=[];elenco.cabecaG(c,T,CAIO,.05*noi(T,4),0,boca,ab,ox,oy,medo,suor=1.);a=g.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)/255;y=np.linspace(0,1,H//2)[:,None];x=np.linspace(-1,1,W//2)[None];X=a[...,:3]**2.2;X=X+.016;l=np.float32(cor[::-1])*(1.15*np.clip(.85-.9*y+.35*x,0,1))[...,None]+np.float32([.10,.28,1.15])*(vm*np.clip(y*1.7-.72,0,1))[...,None]*2.;X=cv2.GaussianBlur(X*l,(0,0),.8);al=cv2.GaussianBlur(a[...,3],(0,0),14)[...,None];X=X+.22*np.roll(X,(3,5),(0,1));X=cv2.resize(X,(W,H));al=cv2.resize(al,(W,H))[...,None];return O*(1-.72*forca*al)+X*forca*2.1
    return f
def c3(t,d,T):   # a voz do pai; o rosto dele no vidro
    u=t/d;s=S_(T,P3(t,d,(0,0,0,30,4,-4,900),(0,0,300,20,0,4,1040)),sol=nor3((-.9,.35,.12)),f=4.);s.pl=[terra((-1500,-900,2300),1050,-120,20,20)];s.via=1.;lv=.4+.6*abs(math.sin(T*11)*math.sin(T*6.3));s.p=dict(verm=.9*lv,rosto=visor(T,0,.45+.3*u,.62,-.2+.5*u,.1,vm=.8*lv+.3),bafo=1.6);return s
def b5(t,d,T):   # num relance: ele na porta
    s=noite(t,d,T,(300,-900,-600,-2,0,4,1250),(260,-1000,900,-2,0,-3,1500),casa=1.25,lua=.35,trem=.05);porta(s,_paisil,.010,1.10,rim=.06);s.am=(.012,.016,.03);s.dof=.0;s.p.update(foto=.4);return s
def d1(t,d,T):   # o quintal vazio; a luz da cozinha apaga
    u=t/d;c=1. if u<.52 else (.25 if u<.58 else .8 if u<.63 else .0);s=noite(t,d,T,(-900,-760,-1500,-12,3,4,900),(-500,-900,-900,-9,2,-4,980),casa=c,lua=.55+.1*(c<.1),trem=.04);s.am=(.016,.022,.044);MA[LAM].em=7*c;MA[LUZ].em=2.6*c;C3.pronto();s.p.update(foto=.5*c,pisca=sm(0,.14,t));s.via=2.2;return s
def d2(t,d,T):   # as cidades apagam numa onda
    u=t/d;s=S_(T,P3(t,d,(0,0,0,0,14,-8,820),(0,0,200,0,9,8,900),trem=.05),sol=nor3((-.75,.25,1.05)),f=1.5);s.pl=[terra((150,-820,2050),1280,YB,PB,RB,(.29,.52,sm(.14,1.02,u)**1.4*.80,.05),9.)];s.l.append(((0,-1,.6),(.55,.30,.10),.3,1));s.si=.9;s.via=.9;s.ex=1.35;s.p=dict(flare=.5);return s
YB,PB,RB=[float(x) for x in os.environ.get('YPR','262,-24,0').split(',')]
def d3(t,d,T):   # puxa o cabo; a ponta vem solta
    u=t/d;s=S_(T,P3(t,d,(0,-60,0,4,6,6,820),(0,-40,60,-5,2,-7,900),trem=.10),'longe',nor3((-.7,.55,-.4)),2.9).azul(.5);s.cm.o=np.array(s.cm.o,float);D_=np.zeros(3);s.cm.o+=np.array([D_[0],-D_[1],D_[2]])*1000;s.pl=[terra((900,-1500,2200),1250,60,25,30,cidade=0.)];pu=sm(.05,.35,u)*.10*math.sin(T*8)*(1-u)
    f=lambda a:D_+np.array(a,float);x=sm(.30,.95,u);A_=f((-.07,-.10+pu*.4,.50))+flutua(T);C_=f((.13,-.17-pu*.4,.44))+flutua(T,4);s.d+=braco(A_,(.62,.42,.55),(-.45,.80,-.35),f((-.34,-.60,.05)),1,.74,.05,.85)+braco(C_,(-.66,.36,.52),(.45,.80,-.35),f((.36,-.62,.05)),-1,.74,.05,.85)
    a=A_+(.075,.045,.055);c=C_+(-.085,.03,.05);e=a+np.array([.07,.17+.02*math.sin(T*2),.22]);fim=a+np.array([-.20+.04*math.sin(T*1.7)-.03*x,.27+.03*math.sin(T*2.3)+.02*x,.95-.50*x]);s.d+=cabo([f((.12,-.62,.15)),f((.24,-.42,.42)),c,(a+c)/2+(0,.012,0),a,e,(e+fim)/2+(.03+.04*math.sin(T*2),.09,0),fim],T,.0125,130,.5)
    for i in range(9): w=np.array([math.cos(i*.7),math.sin(i*.7),0]);s.d.append(tubo3(suave([fim-(0,0,.01),fim+w*.020+(-.01,.02,-.02),fim+w*(.045+.012*math.sin(T*4+i))+(-.03,.05,-.03)],8),np.linspace(.0036,.0014,8),(CORDA,ANEL)[i%2],5))
    s.foco=700;s.dof=.35;return s
PO=(0,34.,1000.)
def olhos(s,T,lig=1.,abre=.62,dz=0.,boca=0.,corpo=0.,esc=62.,rol=0.,olho=(0,-.2),yaw=0.,pit=0.):
    MA[OLHO].em=6*lig;C3.pronto();s.d+=demonio(T,(PO[0],PO[1]-20,PO[2]-dz),esc,yaw,pit,rol,boca,abre,olho,brilho=lig,frag=boca>.3);s.raio=corpo;return s
def e1(t,d,T):   # breu; duas luzes acendem lá no fundo
    u=t/d;g=[sm(.50,.53,u),sm(.60,.63,u)];s=S_(T,P3(t,d,(0,-10000,0,2,-1,5,900),(0,-10000,60000,-1,0,-3,960)),sol=(-.4,.3,.9),f=0);s.si=0.;s.am=(0,0,0);s.pl=[buraco(nor3((0,.10,1)),.22+.50*sm(0,1,u),1.,.80,2.)];s.via=1.9;s.est=1.6;s.ex=1.25;s.l=[(nor3((-.6,-.7,-.2)),(.35,.62,1.15),.2,1)]
    for q,x in zip(g,(-1,1)):
        if q>0: fl=q*(1+1.6*pul(t,d*(.50 if x<0 else .60),7));s.d.append((roda(ESF,0,(8.4,5.5,3),(x*16.5,24,900)),ESTR));MA[ESTR].em=5*fl;C3.pronto()
    f=flutua(T);s.d+=braco(np.array([-.20,9.78,.52+60*u**1.1])+f,(.25,.55,.75),(-.35,.85,-.5),np.array([-.34,9.38,.05+60*u**1.1]),1,.2,.7,.3);return s
ESTR=mat('estrdupla',c=(1.,.70,.32),em=5.,tipo=2)
def _esc(t,d,T,z0,z1,f0,f1,trem=0.,ro=3): s=S_(T,P3(t,d,(0,-24000,z0*1000,0,0,ro,f0),(0,-24000,z1*1000,0,0,-ro,f1),trem=trem),sol=(-.4,.3,.9),f=0);s.si=0.;s.am=(.0,.0,.0);s.via=1.5;s.est=1.4;s.pl=[buraco(nor3((0,.02,1)),.86,1.,.80,2.)];s.ex=1.2;return s
def e2(t,d,T):   # chegando perto das duas "estrelas"
    s=_esc(t,d,T,260,600,980,1150);olhos(s,T,1.,.66,corpo=0.);return s
def e3(t,d,T):   # elas piscaram
    q=t-(PISCA-cena0(T));p=1-(sm(0,.09,q)-sm(.17,.30,q));p=min(p,1-(sm(.46,.53,q)-sm(.60,.72,q)));s=_esc(t,d,T,640,740,1150,1250,.04);olhos(s,T,1.,max(0.,.66*p),corpo=0.);return s
def f4(t,d,T):   # silêncio: o contorno aparece
    u=t/d;s=_esc(t,d,T,745,770,1150,1100,.03,1);g=sm(.25,.95,u);olhos(s,T,1.,.66+.2*g,corpo=.30*g,rol=9*g,olho=(0,-.3));s.l=[(nor3((-.8,.5,.35)),(.55*g,.62*g,1.0*g),.1,1)];return s
def s1(t,d,T):   # o susto
    u=min(1,t/.16);v=sm(.62,1.12,t);z=170-92*u-60*v;s=_esc(t,d,T,700,700,820,860,.9*(1-.4*v),7);j=min(1,t*7)*(.80+.20*math.sin(t*41)*.4)+.25*v;MA[OLHO].em=6;C3.pronto();e=62.
    s.d+=demonio(T,(1.5*math.sin(t*47),24-6+9*u+20*v,700+z+e*.4),e,5*math.sin(t*33),-6+8*u,8*math.sin(t*27),j,.95,(0,-.2));s.raio=1.25
    for q in(-1,1): s.d+=mao_dem(T,(q*(86-12*u-8*v),24+4*u+8*v,700+160-62*u),nor3((-q*.42,.60,-.68)),nor3((q*.55,.45,.70)),300,q,.10+.55*sm(.1,1.,t)+.1*math.sin(t*22),1.,.4)
    s.l=[(nor3((-.55,.45,-.75)),(1.9,2.0,2.3),.05,1),((0,24-52,700+z-34),(2600,620,120),3.,0),(nor3((.8,-.1,.3)),(2.6,.55,.12),.05,1)];s.am=(.03,.025,.03);s.pl=[];s.ex=.95
    f=np.array([0,24.,700.]);b=min(1,t*9);s.d+=braco(f+(-.17-.05*b,-.10+.06*b,.46),(.12,.88,.35),(-.1,.35,-.9),f+(-.36,-.62,.05),1,.05,1.,.1)+braco(f+(.19+.05*b,-.14+.06*b,.44),(-.12,.88,.35),(.1,.35,-.9),f+(.38,-.62,.05),-1,.05,1.,.1);s.p=dict(cromo=.7*(1-.5*v),flash=.75*pul(t,0,16),fade=sm(d-.12,d-.01,t));return s
def z1(t,d,T):   # o quintal de novo: uma estrela some
    u=t/d;s=noite(t,d,T,(0,-1500,-200,4,88,5,800),(0,-1320,-60,-2,88,-3,800));deitados(s,T,ap=0.,ol=(.1,-.35+.1*u));s.p.update(pisca=sm(0,.24,t));return s
def z2(t,d,T):
    u=t/d;s=noite(t,d,T,(330,-330,-700,6,-42,4,800),(320,-350,-650,3,-46,-3,1000));s.fog=0.;s.via=2.4;s.est=1.6;c=nor3((-.05,.93,1.));s.pl=[buraco(c,.05+.55*sm(.35,1.,u),sm(.25,.45,u),.75,6.)];s.p.update(fade=sm(.90,1.,u)*.7);return s
CENAS=[(0,a1),(ww('n0','e'),a1b),(v0('n1',-.08),a2),(ww('n1','esse'),a3),(X0,x0),(v0('n2',-.18),b1),(ww('n2','e'),b2),(ww('n2','até'),b3),(ww('n2','ele'),b4),(v0('n3',-.10),c1),(v0('n4',-.14),c2),(v0('p0',-.12),c3),(ww('p0','vem',-.05),b5),(ww('p0','já',-.10),c3),(v0('n5',-.14),d1),(v0('n6',-.14),d2),(ww('n6','puxei'),d3),(v0('n7',-.18),e1),(ww('n7','eu'),e2),(v0('s0',-.22),e3),(fv('s0')+.03,f4),(SUS,s1),(SUS+1.25,z1),(SUS+1.25+1.15,z2)]
C3.pronto()
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='t': print({n:round(v,2) for n,v in VOZ.items()});print([(round(a,2),f.__name__) for a,f in CENAS],'fim',round(FIM,2))
    elif sys.argv[1]=='c':
        r=[]
        for x in sys.argv[3:]:
            i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);u=float(x.split(':')[1]) if ':' in x else .55;b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;T0=CENAS[i][0]+(b-CENAS[i][0])*u;n=6
            try:
                for j in range(n): I=quadro(T0+(j-n+1)/600.,j,zera=j==0)
                r.append(cv2.resize(I,(360,640),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((640,360,3),np.uint8))
        cv2.imwrite(B+K+f'{sys.argv[2]}.jpg',np.hstack(r))
    else:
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
