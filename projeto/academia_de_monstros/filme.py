"""filme.py — "Tem alguma coisa comendo as estrelas": tudo pelos olhos do Caio, no espaço. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/caminho/do/projeto/nv/';sys.path[:0]=[_B+'k46',_B+'k29',_B+'k32'];os.environ['S2']='1'
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
from lugar46 import *
FPS=60;VELS=dict(v=1.05,z=1.05,f=1.05,m=1.0,s=1.05);K='k46/';CAIO=13;RWD,RHT=810,1440
W_=json.load(open(B+K+'w.json'));0
SEQ=[('v1_2',.92),('z1_1',.30),('v2_0',.28),('z2_0',.22),('f1_0',1.30),('v3_2',.62),('f2_1',.62),('f3_1',.55),('v4_2',.42),('f4_1',.14),('v5_0',1.25),('f5_1',.22),('m1_1',.72),('v6_0',.25),('s1_1',.75),('v7_2',.42),('s2_1',.30),('v8_1',.24),('s3_1',.42),('v9_1',1.15)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
SUS=round(fv('s3')+.30,3);FIM=round(fv('v9')+1.02,3)
# ---------------- texturas do céu
def _nuv():
    p=B+'k31/terra/nuv.png'
    if not os.path.exists(p): a=cv2.imread(B+'k31/terra/clouds.png',-1)[...,3].astype(np.float32);cv2.imwrite(p,np.repeat(np.clip(a*1.25,0,255).astype(np.uint8)[...,None],3,2))
_nuv();LUA=tuple(C3.tex(p,2048) for p in('ph/tx/moon_01_d.jpg','k46/t/preto.png','k46/t/preto.png'));VIA=C3.tex('k31/terra/night-sky.png',2048)
def buraco(d,r,forca=1.,borda=.72,s=0.,cor=(0,0,0)): return pla(4,(d[0]*3000,d[1]*3000,d[2]*3000),r,k=(forca,borda,s),cor=cor)
# ---------------- quadro
class S_:
    def __init__(s,T,cm,set_='vazio',sol=(-.5,.6,-.5),f=4.2): s.T=T;s.cm=cm;s.set=set_;s.sol=sol;s.l=[(sol,(f,f*.93,f*.82),.02,1)] if f else [];s.d=[];s.pl=[];s.am=(.020,.026,.045);s.ex=.95;s.dof=0.;s.foco=None;s.via=1.;s.est=1.;s.vr=base_(70,-28,40);s.si=1.;s.disco=1.;s.fog=0.;s.raio=1.;s.seco=0.;s.cap=0.;s.p={};s.cards=[];s.gente=[];s.ag=dict(agua=0,amb=(0,0,0));s.fill=(.10,.12,.17);s.cone=((0,0,1),20.,8.)
    def ator(s,fn,o,t,esc=1.,rol=0.,flip=False,so=False,fill=None,yaw=None,fil='#7fd0ff',**kw): s.gente.append(dict(fn=fn,o=np.array(o,float),t=t,esc=esc,rol=rol,lan=None,flip=flip,so=so,fill=fill,bol=0,yaw=yaw,fil=fil,kw=kw));return s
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
    i=cena(T);a,fn=CENAS[i];b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;t=T-a;M.T=T;SOBE[0]=dict(A=170,BB=150,CC=110,MM=60,NN=150,ZZ=130).get(fn.__name__,0);s=fn(t,b-a,T);s.cm_t0=a;prepara(s) if s.gente else None;C3.usa(s.set)
    O,Z=C3.quadro(s.cm,T,s.l,s.d,s.am,s.fog,s.raio,1.,w,h,k,zera or t<1/FPS-1e-6,s.sol,s.si,s.disco,s.pl,s.via*.9,s.est,s.vr,s.seco,VIA);O=np.nan_to_num(O,nan=0.,posinf=16.,neginf=0.);return acaba(O,Z,s,t,b-a,T,k)
def acaba(O,Z,s,t,d,T,k):
    O=np.maximum(cv2.resize(O,(W,H),interpolation=cv2.INTER_CUBIC),0);Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST);O+=.45*(O-cv2.GaussianBlur(O,(0,0),1.));O=np.maximum(O,0)
    for c in sorted(s.gente,key=lambda c:-c['z']): O=compoe(O,Z.copy() if Z.base is not None else Z,s,c,T)
    if 'antes' in s.p: O=s.p['antes'](O,Z,T,t)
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
    z=cv2.blur(cv2.blur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(17,17)),(17,17));x=x+.16*(x-cv2.resize(z,(W,H)));m=x.mean(2,keepdims=True);x=m+(x-m)*1.26;x=x*_vg3;x=np.clip(x,0,1);x=x*(1-.42)+.42*x*x*(3-2*x)-.012;x=np.maximum(x,0);x=x*.985+np.float32([.012,.010,.013])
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
nor3=lambda v:tuple(np.array(v,float)/np.linalg.norm(v))
# ---------------- boca acompanhando a voz de verdade
def _env():
    p=B+K+'env.json'
    if os.path.exists(p): return json.load(open(p))
    E={}
    for n in VOZ:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',B+K+f'v/{n}.mp3','-f','f32le','-ac','1','-ar','6000','-'],capture_output=True).stdout,np.float32);e=np.sqrt(np.convolve(x**2,np.ones(240)/240,'same'))[::100];E[n]=[round(float(min(1,q/(np.percentile(e,95)+1e-6))),3) for q in e]
    json.dump(E,open(p,'w'));return E
ENV=_env()
def bo(k,T,g=.85): n=K_[k];i=(T-VOZ[n])*VELS[n[0]]*60;e=ENV[n];return 0. if i<0 or i>len(e)-2 else g*float(np.interp(i,range(len(e)),e))**.8
def fal(T,*ks,g=.85): return max(bo(k,T,g) for k in ks)
def mira(c,al,al2=None,u=0.):
    """aponta a câmera para um ponto do mundo (metros)"""
    al=np.array(al,float)
    if al2 is not None: al=al+(np.array(al2,float)-al)*u
    v=np.array([al[0]*1000-c[0],-al[1]*1000-c[1],al[2]*1000-c[2]]);return (*c[:3],-math.degrees(math.atan2(v[0],v[2])),math.degrees(math.atan2(v[1],math.hypot(v[0],v[2]))),*c[5:])
def P3m(t,d,a,b,al=None,al2=None,**k): return P3(t,d,a,b,**k)

def lua(d,r=.10,br=1.,ha=.12):
    """lua cheia enorme na direção d"""
    q=nor3(d);D=3000.;return pla(1,tuple(np.array(q)*D),r*D,-20,12,10,(ha,br,br),(0,0,-9,.1,0.,0.),LUA)
def noite(t,d,T,a,b,set_='cemit',dl=(.10,.42,1.),f=1.,rl=.13,**k):
    s=S_(T,P3(t,d,a,b,**k),set_,nor3((-dl[0]-.55,-dl[1]+.35,-dl[2])),0);s.si=1.15;s.disco=0.;s.seco=1.;s.via=1.;s.est=.8;s.vr=base_(35,-55,30);s.am=tuple(np.array((.016,.024,.048))*f);s.l=[(nor3(dl),(.95*f,1.25*f,1.9*f),.03,1),(nor3((-dl[0]-.6,.5,-.7)),(.30*f,.42*f,.75*f),.3,1)];s.pl=[lua(dl,rl)];s.fog=.0045;s.via=.6;s.est=.45;s.ex=1.15;s.fill=(.16,.19,.28);return s
def pisca_(t,a): return min(1.,1-sm(a-.09,a,t)+sm(a+.02,a+.13,t))
def boca_(ab,quebr=False,saiu=0.):
    """o que se vê da própria boca: lábio de cima, as presas e os dentes de baixo"""
    def f(O,Z,T,t):
        g=skia.Surface(W//2,H//2);c=g.getCanvas();c.clear(0);c.scale(.5,.5);y=-330+430*ab+6*math.sin(T*9);yb=2230-430*ab
        P=skia.Path();P.moveTo(-50,-50);P.lineTo(1130,-50);P.lineTo(1130,y-40);P.cubicTo(800,y+110,640,y+70,540,y+52);P.cubicTo(440,y+70,280,y+110,-50,y-40);P.close();Q=skia.Path();Q.moveTo(-50,1990);Q.lineTo(1130,1990);Q.lineTo(1130,yb+90);Q.cubicTo(760,yb-30,320,yb-30,-50,yb+90);Q.close()
        for i in range(-5,6):
            x=540+i*92;h=(300 if abs(i)==2 else 96-abs(i)*5);w=(46 if abs(i)==2 else 43)
            if quebr and i==2: h=70
            q=skia.Path();q.moveTo(x-w,y-10);q.lineTo(x+w,y-10);q.cubicTo(x+w*.9,y+h*.55,x+w*(.35 if abs(i)==2 else .8),y+h*.9,x+(0 if abs(i)==2 else w*.5),y+h);q.cubicTo(x-w*(.2 if abs(i)==2 else .8),y+h*.95,x-w*.8,y+h*.5,x-w,y-10);q.close();c.drawPath(q,tin('#e9e4d6'));c.save();c.clipPath(q,skia.ClipOp.kIntersect,True);c.drawPath(pol([(x+w*.1,y-20),(x+w*1.2,y-20),(x+w*1.2,y+h),(x+w*.2,y+h)]),tin('#8f8ba8',a=.7,blur=8));c.restore();c.drawPath(q,tin('#0a0610',11))
            z=skia.Path();z.addRoundRect(skia.Rect.MakeXYWH(x-40,yb-24,80,170),26,26);c.drawPath(z,tin('#cfcabc'));c.drawPath(z,tin('#0a0610',10))
        for p_ in(P,Q): c.drawPath(p_,tin('#6e2434'));c.drawPath(p_,tin('#0a0610',14))
        traco(c,[(-20,y-62),(300,y+44),(540,y+18),(780,y+44),(1100,y-62)],'#b8566a',16)
        a=g.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)/255;a=cv2.GaussianBlur(a,(0,0),2.2);a=cv2.resize(a,(W,H));al=a[...,3:];return O*(1-al)+a[...,:3]**2.2*al*np.float32([.55,.50,.50])
    return f
def maos(s,T,o,yaw=0.,e=((-.17,-.22,.46),(.18,-.25,.44)),fe=.18,ab=.9,pol=.2,di=((.22,.62,.75),(-.30,.55,.8)),up=((-.35,.85,-.5),(.35,.85,-.45)),trem=0.):
    """as duas mãos pálidas; o = olhos (m), yaw da câmera em graus"""
    c_,s_=math.cos(math.radians(-yaw)),math.sin(math.radians(-yaw));R=np.array([[c_,0,s_],[0,1,0],[-s_,0,c_]]);o=np.array(o,float)
    for i,q in enumerate((-1,1)):
        f=flutua(T,i*9)*.6+trem*np.array([math.sin(T*43+i),math.cos(T*37+i),0])*.004;g=lambda v:o+R@(np.array(v,float));s.d+=bracov(g(np.array(e[i])+f),R@np.array(di[i],float),R@np.array(up[i],float),g((q*.34,-.62,.04)),1 if q<0 else -1,fe if np.ndim(fe)==0 or len(np.shape(fe))==1 and len(fe)==4 else fe[i],ab,pol)# ================= CÂMERA CONTÍNUA
from cartas import base as _base
golpe=lambda u:1-(1-min(1,max(0,u))**1.35)**3.2
SOBE=[0.]
def cam(T,K,trem=0.,mao=1.):
    """K=[(tempo,(posição m),(alvo m),giro,foco,'g' golpe | 'l' deslize)]"""
    j=max([i for i,k in enumerate(K) if k[0]<=T] or [0]);k=K[j]
    if j+1<len(K): n=K[j+1];u=min(1,max(0,(T-k[0])/(n[0]-k[0])));e=golpe(u) if n[5]=='g' else u;q=[np.array(a,float)+(np.array(b,float)-np.array(a,float))*e for a,b in zip(k[1:5],n[1:5])]
    else: q=[np.array(a,float) for a in k[1:5]]
    p,al,ro,f=q;al=al-np.array([0,SOBE[0]*np.linalg.norm(al-p)/float(f),0]);c=mira((p[0]*1000,-p[1]*1000,p[2]*1000,0,0,float(ro),float(f)),al);return P3(T%977,1e9,c,c,mao=mao,trem=trem)
class Tm(S_):
    pass
def ac(T,K,set_='acad',zf=1.24,l=1.,key=(0,3.0,3.2),kc=(4.6,3.9,3.1),trem=0.,verm=0.,mao=1.):
    K=[(k[0],k[1],k[2],k[3],k[4]*zf,k[5]) for k in K];s=S_(T,cam(T,K,trem,mao),set_,(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=0.;s.est=0.;v=verm;s.am=(.008+.008*v,.006-.002*v,.014-.006*v);kc=np.array(kc)*l*(1-.55*v)+np.array([1.9,.22,.12])*v
    s.l=[(key,tuple(kc),.16,0),((-3.3,1.9,4.2),(4.2*(1-.5*v)+3*v,.9*(1-v)+.2*v,6.6*(1-v)+.3*v),.25,0),((3.3,1.9,5.0),(.8*(1-v)+3.5*v,5.6*(1-v)+.3*v,2.4*(1-v)+.2*v),.25,0),((0,2.7,11.3),(5.5,.9,2.2),.4,0)];s.fill=(.115+.05*v,.10-.03*v,.145-.05*v);s.ex=1.02;s.fog=.0022;return s
def rel(s,o,p):
    """ponto do mundo -> coordenada do desenho (mil por metro)"""
    ex,ey=_base(s,dict(yaw=None,flip=False,rol=0));d=(np.array(p,float)-np.array(o,float))*1000;return float(d@ex),float(d@ey)
def mundo(s,o,q,esc=1.):
    ex,ey=_base(s,dict(yaw=None,flip=False,rol=0));return np.array(o,float)+(ex*q[0]+ey*q[1])*esc/1000
def povo(s,T,fora=()):
    for n,fn,o,k,e in((0,'lobo',(-2.65,1.93,7.25),{},1.12),(1,'esqueleto',(2.35,1.62,7.75),{},1.),(2,'fantasma',(-.75,1.75,9.2),{},1.05),(3,'zumbi',(.75,1.62,10.6),{},1.),(4,'lobo',(-1.55,1.88,8.0),dict(vel=7.4),1.08),(5,'esqueleto',(-2.5,1.62,10.8),dict(ciclo=2.2),1.),(6,'mumia',(1.55,1.62,9.0),dict(me=(-260,300),md=(260,300)),1.)):
        if n in fora: continue
        s.ator(fn,o,T+n*.77,e,fil=('#c07aff','#6affa8')[o[0]>0],**k)
VO=(0.,1.38,3.12);ZO=(.98,1.74,3.62)
# ---- olho do vampiro: a câmera entra e sai pela pupila
def olho_(q,ab=1.):
    """q 0 = olho inteiro na tela; 1 = já atravessou a pupila"""
    def f(O):
        g=skia.Surface(W//2,H//2);c=g.getCanvas();c.clear(0);c.scale(.5,.5);z=math.exp(q*3.0);c.translate(540,960);c.scale(z,z);A,S=AT_ZA,AT_ZS
        R=skia.Rect.MakeLTRB(-1300,-1500,1300,1500);c.drawRect(R,tin(A));_r(c,-300,-500,900,'#f2f4ff',.75);_r(c,560,520,900,'#5a5a86',.85);_r(c,0,-250,640,'#8a6a9a',.35)
        for i,(y0,e) in enumerate(((-420,22),(-486,12))): traco(c,[(-560,y0+150),(-260,y0-10+i*8),(60,y0-40+i*6),(420,y0+30),(600,y0+190)],S,e)
        for i in range(4): traco(c,[(-470+i*60,330+i*34),(-150+i*30,440+i*36),(240,410+i*38),(470,290+i*44)],S,13-i*2)
        k=max(.02,ab);P=cur([(-520,60),(-330,-170*k),(-20,-285*k+10),(300,-200*k+6),(530,20),(330,190*k+10),(0,265*k),(-310,215*k)]);c.save();c.clipPath(P,skia.ClipOp.kIntersect,True);c.drawRect(R,tin('#f3e6e6'));_r(c,-430,120,260,'#c86a78',.8);_r(c,430,120,260,'#c86a78',.8)
        for i in range(9): a=(i-4)*.17;sx=-1 if i%2 else 1;traco(c,[(sx*500,a*300),(sx*400,a*260+20),(sx*300,a*180-10)],'#c8404e',7)
        c.drawPath(oval(0,0,262,262),tin('#1a0208'));c.drawPath(oval(0,0,246,246),tin('#c0121e'));_r(c,0,60,250,'#ff7a3a',.95);r=random.Random(4)
        for i in range(110): a=i*6.283/110;l0=r.uniform(70,120);l1=r.uniform(190,240);c.drawPath(pol([(math.cos(a-.012)*l0,math.sin(a-.012)*l0),(math.cos(a)*l1,math.sin(a)*l1),(math.cos(a+.012)*l0,math.sin(a+.012)*l0)]),tin(('#ffb05a','#5a0410','#ff5a30')[i%3],a=.75))
        c.drawPath(oval(0,0,248,248),tin('#1a0208',16));w=74+18*math.sin(q*3);pu=cur([(0,-214),(w*.8,-90),(w,0),(w*.8,90),(0,214),(-w*.8,90),(-w,0),(-w*.8,-90)]);c.drawPath(pu,tin('#1a0208',26));p=skia.Paint(AntiAlias=True);p.setBlendMode(skia.BlendMode.kClear);c.drawPath(pu,p)
        c.drawPath(pol([(-150,-150),(-66,-172),(-58,-84),(-140,-70)]),_t('#ffffff',a=.92));c.drawPath(oval(110,110,26,20),_t('#ffffff',a=.6));c.drawPath(cur([(-560,-330),(560,-330),(560,-40),(300,-150*k),(-20,-235*k),(-330,-120*k),(-560,60)]),_t('#2a1236',a=.5,blur=26));c.restore();c.drawPath(P,tin('#0a0610',30))
        for i in range(9): u=i/8;x=-440+u*900;y=-(math.sin(math.pi*(u*.9+.06)))*285*k+18;traco(c,[(x,y),(x+(u-.5)*70,y-60*(.4+.6*k)),(x+(u-.5)*190,y-118*(.3+.7*k))],'#0a0610',24)
        a=g.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)/255;a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC);a=np.clip(a,0,1);al=a[...,3:];rg=np.where(al>1e-3,a[...,:3]/np.maximum(al,1e-3),0);return O*(1-al)+np.clip(rg,0,1)**2.2*al*np.float32([.50,.54,.66])
    return f
AT_ZA,AT_ZS='#d3d6e2','#7c80a0'
def tiras_(u):
    """faixas da múmia varrendo a lente; u 0..1, cobre tudo em .5"""
    def f(O):
        if u<=0 or u>=1: return O
        g=skia.Surface(W//2,H//2);c=g.getCanvas();c.clear(0);c.scale(.5,.5);x=-1500+3000*u
        for i in range(-1,13): y=i*170+40*math.sin(i*2.1+u*5);dx=70*math.sin(i*1.7);P=cur([(x-1000+dx,y-20),(x-300+dx,y+30*math.sin(i+u*8)),(x+300+dx,y-26),(x+1000+dx,y+16),(x+1030+dx,y+190),(x+300+dx,y+196),(x-300+dx,y+214),(x-1040+dx,y+186)]);c.drawPath(P,tin(('#e6dcc0','#d2c6a4','#efe6cc')[i%3]));c.drawPath(P,tin('#3a3020',9));[traco(c,[(x-900,y+50+j*46),(x,y+62+j*46),(x+900,y+44+j*46)],'#a2957a',5) for j in range(3)]
        a=g.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)/255;a=cv2.resize(a,(W,H));v=int(150*math.sin(math.pi*u))|1;a=cv2.blur(a,(v,1));al=a[...,3:];return O*(1-al)+(a[...,:3]/np.maximum(al,1e-3))**2.2*al*.62
    return f
_NZ=np.random.default_rng(9).random((30,17)).astype(np.float32);_FP=np.random.default_rng(7).random((46,6))
def poeira(s,T,p,T0,f=1.,cor=(.20,.17,.21),dur=1.3,r0=1.):
    def g(O,Z,T_,t):
        if T<T0 or T>T0+dur: return O
        v=(T-T0)/dur;Lm=np.zeros((H//4,W//4),np.float32)
        for a in _FP:
            an=a[0]*6.283;R=(.15+1.0*a[1])*(1-(1-v)**3)*r0;q=np.array(p)+np.array([math.cos(an)*R,.05+(.08+.55*a[2])*v**.7*r0,math.sin(an)*R*.8]);x,y,w=s.cm.p((q[0]*1000,-q[1]*1000,q[2]*1000))[:3]
            if w<150: continue
            r=min(260,max(2.,s.cm.f*(.05+.22*v)*r0/(w/1000)/4));X,Y=x/4,y/4;x0,x1,y0,y1=int(max(0,X-2.4*r)),int(min(W//4,X+2.4*r+1)),int(max(0,Y-2.4*r)),int(min(H//4,Y+2.4*r+1))
            if x1<=x0 or y1<=y0: continue
            yy,xx=np.mgrid[y0:y1,x0:x1];Lm[y0:y1,x0:x1]+=np.exp(-((xx-X)**2+(yy-Y)**2)/(r*r)*1.6)*.30*min(1,v*5)*(1-v)**1.2
        nz=cv2.resize(cv2.GaussianBlur(_NZ,(0,0),1.2),(W//4,H//4),interpolation=cv2.INTER_CUBIC);A=(1-np.exp(-Lm*f*(.5+1.1*nz)))*.9;A=cv2.resize(A,(W,H))[...,None];return O*(1-A)+A*np.float32(cor)
    return g
def noitec(T,K,trem=0.):
    s=S_(T,cam(T,K,trem),'cemit',nor3((-.75,-.15,-1)),0);s.si=1.15;s.disco=0.;s.seco=1.;s.vr=base_(35,-55,30);s.am=(.007,.011,.024);s.l=[(nor3((.45,.62,-.75)),(.55,.78,1.35),.03,1),((-1.3,1.5,1.9),(2.6,1.15,.40),.15,0),(nor3((-.3,.35,1.)),(.55,.70,1.3),.05,1),((0,.9,2.2),(.55,.20,.22),.2,0)];s.pl=[lua((.16,.36,1.),.17)];s.fog=.0024;s.via=.35;s.est=.45;s.ex=1.0;s.fill=(.15,.17,.25);s.d+=caixao3((0,.13,2.6));s.d+=[(roda(v,18,1.,(-.95,.02,3.0),pit=-68,rol=0),m) for v,m in _tampa+[(_tc,CET)]] if 0 else []
    for i,(x,z,a) in enumerate(((-.62,1.75,20),(-.80,2.15,70),(.70,1.65,-30),(.60,1.35,110),(-.52,1.30,150))): s.d+=garrafa((x,.07,z),a)
    return s
SAN=mat('sangueg',c=(.35,.005,.015),ru=.08,re=1.)
def garrafa(p,a):
    v=roda(roda(lat([(-.11,0),(-.11,.045),(.02,.045),(.06,.018),(.12,.016),(.125,.0)],16),0,1.,(0,0,0),pit=88),a,1.,p);w=roda(roda(lat([(.10,.0),(.10,.021),(.135,.021),(.136,0)],10),0,1.,(0,0,0),pit=88),a,1.,p);return [(v,SAN),(w,DOU)]
def entalado(s,T,forca=0.,**k):
    f=forca*math.sin(T*23);w=math.sin(T*9)*forca;s.ator('vampiro',(VO[0]+.012*f,VO[1]+.03*max(0,math.sin(T*7.5))*forca,VO[2]),T,1.12,bar=1.,traje=1,pernas=False,punhos=False,fil='#9ac4ff',**{**dict(me=(-330-20*w,560),md=(330+20*w,560),mE='aberta',mD='aberta'),**k})
# ---- 1. cemitério
def A(t,d,T):
    a1,a2,a3,a4,a5=v0('v1'),v0('z1'),v0('v2'),v0('z2'),fv('z2')
    K=[(0,(0,2.3,-.7),(0,1.25,3.1),-10,820,'l'),(.95,(.12,1.62,1.86),(.0,1.22,3.12),5,900,'g'),(a2-.20,(-.10,1.50,2.02),(.0,1.24,3.12),-5,960,'l'),(a2+.22,(.42,1.52,2.10),ZO_(0,-.08),4,960,'g'),(a3-.18,(.52,1.56,2.28),ZO_(0,-.05),1,1000,'l'),(a3+.18,(-.28,1.50,2.08),(.02,1.28,3.12),-7,1000,'g'),(a4-.16,(-.20,1.48,2.20),(.02,1.28,3.12),-4,1040,'l'),(a4+.20,(.62,1.22,2.55),ZO_(0,-.02),6,1000,'g'),(a5+.02,(.66,1.24,2.66),ZO_(0,0),3,1080,'l'),(d,(.95,1.18,3.36),(.98,1.10,3.62),0,1000,'g')]
    e=(a1-.1<T<fv('v1')+.25);s=noitec(T,K,trem=.10*e+.05);entalado(s,T,1.*e,boca=fal(T,'v1','v2'),medo=.75*(T<a2),grito=.5*(fal(T,'v1')>.12),ox=(.75 if T>a2-.2 else 0)*(T<a3+.6),oy=-.2*(T>a3) ,sorri=.5*(T>a3+.1),rubor=float(T>a3-.2),ab=1. if T<a2 else .7,me=(-400-30*math.sin(T*17),230-190*math.sin(T*15)) if e or T<a1 else (-330,480) if T<a3-.2 else (-120,540+8*math.sin(T*5)),md=(400+30*math.sin(T*16),230+190*math.sin(T*15)) if e or T<a1 else (330,480) if T<a3-.2 else (120,540-8*math.sin(T*5)),gira=5*math.sin(T*12)*e-5*(T>a3))
    s.ator('zuleica',ZO,T,boca=fal(T,'z1','z2'),ox=-.55 if T<a4 else -.3,oy=.35 if T<a4 else .1,ab=.5,gira=-4+3*math.sin(T*1.7),yaw=-.10,me=(-150,690) if T<a4 else (-330,430+20*math.sin(T*6)),mE='solta' if T<a4 else 'aponta',sorri=.35*(a2+1.2<T<a4),fil='#9ac4ff')
    s.foco=1300+0*T;s.dof=.12;s.p=dict(fade=.98*sm(d-.10,d,T))
    if T<.62: s.p['rosto']=olho_(golpe(T/.60)*1. if T<.60 else 1,min(1,.35+T/.10));s.dof=0
    return s
ZO_=lambda x,y:(ZO[0]+x,ZO[1]+y,ZO[2])
# ---- 2. a academia
VG=(-.46,1.66,4.0);FG=(.70,1.97,4.35)
def BB(t,d,T):
    b1,b2=v0('f1'),v0('v3');T0=T-t;fm=T0+d;re_=b1+1.25
    K=[(T0,(-.2,3.35,-4.3),(.1,2.3,6),18,700,'l'),(b1-.10,(.18,1.42,1.35),(.10,1.42,4.2),-3,800,'g'),(re_-.12,(.05,1.36,1.62),(.12,1.46,4.2),2,840,'l'),(re_+.24,(.30,1.52,2.62),(FG[0]-.02,FG[1]-.10,FG[2]),6,960,'g'),(b2-.62,(.42,1.60,2.80),(FG[0]-.02,FG[1]-.07,FG[2]),2,1000,'l'),(b2-.14,(-.40,1.30,2.34),(-.44,1.50,4.0),-6,820,'g'),(fm-.17,(-.42,1.34,2.42),(-.44,1.52,4.0),-2,860,'l'),(fm,(-.42,1.36,2.50),(-.44,1.50,4.0),4,860,'g')]
    s=ac(T,K,key=(-.1,3.1,2.9),trem=.05+.25*pul(T,b2-.2,6));povo(s,T)
    q=sm(b2-.75,b2-.18,T);z=sm(fm-.17,fm,T);p=np.array([.62,1.05,4.05])*(1-q)+np.array([-.40,1.13,3.40])*q+np.array([-.02,.21,-.66])*z**1.5;s.d+=haltere(p,(1,.05*math.sin(T*3)-.10*(1-q),.12),.72+.10*q,NRS) if T>b2-.95 else []
    s.ator('fran',FG,T,boca=fal(T,'f1'),ox=-.45,oy=.35,sorri=.5,ab=.72,gira=-5+4*math.sin(T*1.8),me=(-250,980) if q<.02 else rel(s,FG,p+(.10,.06,.05)),md=(330,880),mE='solta',fil='#6affa8')
    s.ator('vampiro',VG,T,boca=fal(T,'v3'),grito=.25*(T>b2-.2),medo=.35+.65*(T>b2-.5),ox=.5 if T<b2-.55 else 0,oy=-.35 if T<b2-.55 else .45,ab=1.0+.1*(T>b2-.5),gira=4*math.sin(T*2),me=(-190,700) if T<b2-.5 else (-190,430),md=(190,700) if T<b2-.5 else (190,430),mE='solta' if T<b2-.5 else 'aberta',mD='solta' if T<b2-.5 else 'aberta',treme=.6*(T>b2-.2),fil='#c07aff')
    if t<1.4: s.d+=saco((-.16+.0*t,4.05,-3.55),1.05,.20,-1.15*math.sin(min(1.57,t*2.9))+.15);s.d+=saco((.95,3.6,-.4),1.1,.2,.18*math.sin(T*3))
    s.dof=.14;s.foco=2300;s.p=dict(fade=.97*(1-sm(0,.10,t)));return s
def PO(t,d,T):   # nos olhos dele: o haltere vem na cara
    T0=T-t;fm=T0+d;y=fm-.34;q=sm(0,.26,t);c=sm(y,y+.20,T);k=T-y
    K=[(T0,(0,1.60,2.55),(0,1.55,4.2),5,760,'l'),(T0+.35,(0,1.60,2.50),(.05,1.62,4.2),-3,800,'g'),(y,(0,1.62,2.54),(.05,1.60,4.2),2,860,'l'),(fm,(0,1.30,2.62),(.02,.62,3.5),-6,760,'g')]
    s=ac(T,K,key=(0,3.1,2.4),trem=.12+1.0*pul(T,y+.24,5));povo(s,T,(2,3));p=np.array([0,1.53,2.86])*(1-q)+np.array([.0,1.24+.012*math.sin(T*19),3.12])*q+np.array([0,-1.02,.18])*c**1.6;s.d+=haltere(p,(1,.03*math.sin(T*4),.04),.66,NRS)
    s.ator('fran',(.08,1.97,4.25),T,boca=fal(T,'f2'),oy=.25,sorri=.6,ab=.8,gira=4*math.sin(T*2.2),me=(-400,430+30*math.sin(T*7)),md=(400,430-30*math.sin(T*7)),mE='aberta',mD='aberta',fil='#6affa8')
    for i in(-1,1):
        u=np.array([i*.115,p[1]-.02,p[2]-.055]) if t>.18 else np.array([i*.25,1.15,2.95]);s.d+=bracon(u,(-i*.15,.10,.95),(0,1,-.12),(i*.32,1.10-.6*c,2.45),1 if i<0 else -1,.78,.1,.7,(i*.06,-.08,0))
    if T>y+.1: s.p=dict(antes=poeira(s,T,(0,.03,3.25),y+.22,.9))
    return s
def CC(t,d,T):   # agora desce, até o fundo
    a,b,c=v0('f3'),v0('v4'),v0('f4');T0=T-t;fm=T0+d;x2=ww('f3','até') if any(lp(q[0])=='até' for q in W_[K_['f3']]) else a+.9;ag=.28*sm(a+.1,x2-.1,T)+.62*sm(x2,x2+.75,T)-.16*sm(c+.75,fm-.45,T);cai=fm-.42
    V=(-.30,1.66-.61*ag,3.9);F=(.78,1.97-.70*(.35+.45*sm(x2,x2+.6,T)),4.35)
    K=[(T0,(.35,.55,1.7),(.05,1.45,4.),8,760,'l'),(x2-.05,(.10,.80,1.85),(.10,1.30,4.),2,800,'l'),(x2+.60,(-.10,.62,2.05),(.08,.98,4.),-5,860,'g'),(b-.10,(-.15,.70,2.15),(.0,1.0,4.),-2,880,'l'),(b+.22,(-.30,1.00,2.75),(-.30,1.06,3.9),7,960,'g'),(c-.10,(-.28,1.02,2.85),(-.30,1.06,3.9),3,1000,'l'),(c+.22,(.52,1.20,3.05),(.76,1.36,4.35),-6,900,'g'),(c+.95,(.50,1.22,3.12),(.76,1.38,4.35),-2,930,'l'),(cai,(-.12,.72,2.2),(-.18,1.05,3.9),3,860,'g'),(fm,(-.12,.60,2.10),(-.2,.75,3.9),-3,860,'l')]
    s=ac(T,K,key=(-.1,3.1,2.7),trem=.05+.22*(b<T<c)+1.2*pul(T,cai+.20,5));povo(s,T);k=max(0,T-cai);p=mundo(s,V,(0,505))+np.array([0,0,-.10]);tr=(b-.3<T)*(T<cai);p=p+np.array([.006*math.sin(T*57),.008*math.sin(T*49),0])*tr
    if k>0: h=max(.175,p[1]-9*k*k);z=max(0,k-.20);p=np.array([p[0]+.02*z,h,p[2]-6.5*z*z-2.2*z]);
    s.d+=haltere(p,(1,.05*math.sin(T*9)*tr,0),.74,NRS)
    s.ator('vampiro',V,T,boca=fal(T,'v4')*.6,grito=.75*(fal(T,'v4')>.12)+.15*(T>b-.4),medo=.6,ab=1.05 if T<b-.2 or T>c else .55,oy=.25,ag=ag,suor=1.2,treme=(.35+.6*(b-.2<T<cai)),me=(-125,470) if k<=0 else (-300,430),md=(125,470) if k<=0 else (300,430),punhos=k<=0,mE='aberta',mD='aberta',gira=3*math.sin(T*6)+(-10*min(1,k*5)),fil='#c07aff')
    s.ator('fran',F,T,boca=fal(T,'f3','f4'),grito=.45*(fal(T,'f4')>.15),sorri=.45,ox=-.5,oy=.15,ab=.95,ag=.35+.45*sm(x2,x2+.6,T),gira=-6+6*math.sin(T*5),me=(-330,820) if T<c-.1 else (-440,250+40*math.sin(T*15)),md=(330,760) if T<c-.1 else (440,200-40*math.sin(T*15)),mE='aponta' if T<c-.1 else 'aberta',mD='aponta' if T<c-.1 else 'aberta',fil='#6affa8');s.dof=.10;s.foco=2000
    if k>0: s.p=dict(antes=poeira(s,T,(p[0],.03,p[2]),cai+.17,1.1))
    return s
# ---- 3. o espelho
def MM(t,d,T):
    a,b=v0('v5'),v0('f5');T0=T-t;fm=T0+d;Vp=(-.32,1.66,3.75);up=sm(T0+.35,a+.1,T)
    K=[(T0,(-.75,1.05,1.9),(-.1,1.3,5),-8,780,'l'),(T0+.50,(.62,1.66,1.95),(.05,1.42,5.),4,800,'g'),(a+.10,(.50,1.62,2.15),(.05,1.42,5.),1,840,'l'),(b-.16,(.34,1.54,2.85),(-.10,1.38,5.8),-3,900,'l'),(b+.20,(.55,1.66,4.05),(.72,1.86,6.6),5,860,'g'),(fm,(.58,1.68,4.45),(.70,1.86,6.6),1,900,'l')]
    s=ac(T,K,'espelho',key=(.1,3.1,4.2),trem=.04);w=math.sin(T*5.2)*(a+.45<T<b+.2);hm=(330+22*w,330+330*(1-up)-30*w);p=mundo(s,Vp,hm)+np.array([.02,-.02,-.06]);s.ator('vampiro_costas',Vp,T,me=(-330-22*w,330+330*(1-up)+40*w) if T>a+.35 else (-200,690),md=hm,gira=5*math.sin(T*3.1),fil='#ff8ac0');s.d+=haltere(p,(.25,.12*w,1),.40,NVE)
    r=p.copy();r=np.array([p[0]-.10,p[1]+.02,5.75]);s.d+=haltere(r,(.55,.12*w,-1),.52,NVE)
    s.ator('fran',(.80,1.97,6.75),T,boca=fal(T,'f5'),sorri=.8,ox=-.35,oy=.2,ab=.8,gira=5*math.sin(T*3),me=(-470,330+22*math.sin(T*8)) ,md=(330,800),mE='aponta',fil='#ff8ac0')
    for n,fn,o,k in((1,'fantasma',(-1.05,1.75,9.0),{}),(2,'lobo',(-1.9,1.9,8.4),{}),(3,'esqueleto',(1.75,1.62,9.4),{})): s.ator(fn,o,T+n,1.,fil='#ff8ac0',**k)
    # brilho do vidro
    def vid(O,Z,T_,t_):
        A_=np.clip((Z-(ZE*1000-s.cm.o[2]))/120,0,1)
        g=.5+.5*np.sin((_rx*.9+_ry*.55-T*90)/250.);b_=np.clip((g-.90)/.1,0,1)*.045+.012;q=cv2.GaussianBlur(A_*b_,(0,0),2)[...,None];return O+q*np.float32([1.2,1.,.9])
    s.dof=.08;s.foco=2600;tu=(T-(fm-.24))/.48;s.p=dict(antes=vid)
    if tu>0: s.p['rosto']=tiras_(tu)
    return s
# ---- 4. a múmia
VN=(-.52,1.50,3.95);MN=(.52,1.60,3.85)
def NN(t,d,T):
    a,b=v0('m1'),v0('v6');T0=T-t;fm=T0+d;l=ww('v6','limpa')
    K=[(T0,(.9,1.5,2.0),(.45,1.5,3.9),-6,820,'l'),(a+.05,(.28,1.44,2.35),(.46,1.60,3.85),4,900,'g'),(b-.14,(.20,1.46,2.48),(.46,1.60,3.85),1,960,'l'),(b+.22,(-.20,1.40,2.62),(-.50,1.40,3.95),-6,960,'g'),(l+.02,(-.22,1.40,2.70),(-.48,1.40,3.95),-3,1000,'l'),(l+.42,(.05,1.52,1.95),(.05,1.22,3.9),2,840,'g'),(fm-.24,(.05,1.52,2.05),(.05,1.25,3.9),0,860,'l'),(fm,(.0,1.9,2.6),(.0,3.25,5.6),0,860,'g')]
    s=ac(T,K,key=(0,3.1,2.7));povo(s,T,(6,));s.d+=banco(.05,3.95)
    s.ator('vampiro',VN,T,boca=fal(T,'v6'),ox=.75 if T<l else .7,oy=.15,ab=.62,suor=1.3,ag=.20,gira=-7+3*math.sin(T*2.4),me=(-150,760),md=(150,760),medo=.15,fil='#c07aff');li=sm(l-.05,l+.35,T)
    s.ator('mumia',MN,T,boca=fal(T,'m1'),ox=-.7,oy=.1,sorri=.4,gira=-9+4*math.sin(T*2),me=(-250,470) if li<.02 else (-300-120*math.sin(T*15)*li,800),md=(210,740),mE='aberta',fil='#6affa8',rol=-4)
    if T>l: s.p=dict(antes=poeira(s,T,(.15,.55,3.5),l+.12,.35,(.20,.24,.28),1.2,.55))
    u=(T0+.24-T)/.48
    if t<.24: s.p['rosto']=tiras_(.5+t/.48)
    s.dof=.14;s.foco=2300;s.p['flash']=.9*sm(fm-.13,fm,T)**2;return s
# ---- 5. o supino
SG=(.0,1.60,4.32)
def est_(T): return sm(v0('v7')-.45,v0('v7')-.05,T)
def bracon(*a,**k): return [(v,{MAN:PALI,PUN:CET}.get(m,m)) for v,m in bracov(*a,**k)]
def GG(t,d,T,k='s1'):
    T0=T-t;fm=T0+d;ul=k=='s3';f0=(0,.80,3.55)
    if k=='s1': m=v0('s1')+1.55;K=[(T0,f0,(0,3.0,4.3),8,700,'l'),(T0+.42,f0,(.0,1.52,4.32),-3,760,'g'),(m,(0,.81,3.56),(.0,1.52,4.32),2,820,'l'),(fm,(0,.82,3.60),(.02,1.50,4.32),-2,900,'l')]
    elif k=='s2': K=[(T0,(.0,.80,3.55),(.02,1.02,3.86),6,900,'l'),(T0+.42,(.0,.80,3.55),(.02,1.50,4.3),-4,860,'g'),(fm,(.0,.82,3.62),(.01,1.55,4.3),2,960,'l')]
    else: K=[(T0,(.0,.80,3.55),(.0,1.50,4.3),-4,840,'l'),(SUS,(.0,.82,3.64),(.0,1.56,4.3),4,1020,'l'),(fm,(.0,.82,3.66),(.0,1.50,4.25),8,1000,'l')]
    pi_=1. if k=='s1' else (.75 if k=='s2' else (.35+.65*(math.sin(T*41)*math.sin(T*17)>-.2)));st=max(0,T-SUS);v=0. if k=='s1' else .55 if k=='s2' else 1.
    s=ac(T,K,key=(.15,2.75,3.5) if k!='s3' else (-.55,1.5,3.75),l=pi_*(1 if k!='s3' else .55),verm=v,trem=.05+.10*(v>0)+1.*(st>0));p=np.array([-.05,.925,3.86]);dp=np.array([-.93,-.20,-.28])
    if k=='s1':   # de longe parece uma barra comum
        q=sm(fm-.40,fm,T);d1=nor3(np.array([-1,.02,-.05])*(1-q)+dp*q);tip=np.array([-.50,1.17,4.10])*(1-q)+p*q
    else: w=.015*math.sin(T*2.4);d1=nor3(dp);tip=p+np.array([w,.06*(k=='s2')*math.sin(T*1.8)+(.10*sm(v0('s3')-.1,SUS,T) if ul else 0),0]);e=min(1,st/.13)**1.5;tip=tip+(np.array([-.01,.83,3.68])-tip)*e;d1=nor3(dp*(1-e)+np.array([-.20,-.62,-.55])*e)
    s.d+=estaca3(tip,d1,1.);h=lambda z:tip-np.array(d1)*z;o=SG if not ul else (SG[0],SG[1]-.30*min(1,st/.13),SG[2]-.15*min(1,st/.13))
    a_,b_=(rel(s,o,h(.34)),rel(s,o,h(1.05)));me,md=(a_,b_) if a_[0]<b_[0] else (b_,a_)
    s.ator('sonia',o,T,boca=fal(T,k),mau=0. if k=='s1' else (.55 if k=='s2' else 1.),sorri=.65 if k!='s3' else .8*(T>fv('s3')-.1),ox=0,oy=.35,ab=.9 if k=='s1' else .62,gira=5*math.sin(T*1.8),me=me,md=md,fil='#ff9a6a' if k=='s1' else '#ff5a4a',grito=.6*(st>0))
    for i in(-1,1): s.d+=bracon(np.array([i*.17,.93+.03*math.sin(T*2+i),3.93])+np.array([math.sin(T*47+i),math.cos(T*41+i),0])*.004*(k!='s1'),(i*.05,.75,.55),(0,-.5,.85),(i*.30,.62,3.72),1 if i>0 else -1,.18,.9,.2,(i*.05,-.05,.06))
    s.p=dict(flash=.9*(1-sm(0,.12,t))**2*(k=='s1')+.08*pul(st,.0,20)*(st>0),fade=sm(fm-.09,fm-.01,T) if ul else 0.,cromo=.8*(st>0));return s
def FF(t,d,T,k='v7'):   # ele deitado, visto de cima
    T0=T-t;fm=T0+d;e=k=='v8';c=(.02,.56,3.62)
    K=[(T0,(.10,1.95,3.30),(.0,.60,3.52),10,860,'l'),(T0+.35,(.04,1.62,3.34),(.0,.60,3.50),-5,880,'g'),(fm,(.0,1.52,3.38),(.0,.60,3.52),3,920,'l')] if not e else [(T0,(-.04,1.52,3.40),(.0,.60,3.54),-6,940,'l'),(fm,(.0,1.34,3.44),(.0,.60,3.56),4,980,'l')]
    s=ac(T,K,key=(.2,1.9,3.2),kc=(3.2,2.4,2.0),verm=.45,trem=.06);s.d+=banco(0,3.1)+haltere((-.62,.12,3.30),(.5,0,1),.5,NRO)+haltere((.62,.12,3.78),(-.4,0,1),.5,NVE)+haltere((-.50,.10,4.25),(1,0,.3),.42,NRS);w=.05*math.sin(T*2.2);s.d+=estaca3((.10+w*.4,.92+.02*math.sin(T*3),3.22),(-.32,-.94,.12),.85)
    s.ator('vampiro',c,T,.92,boca=fal(T,k),pernas=False,ox=.25*math.sin(T*3) if not e else .1,oy=.45 if not e else -.2,medo=.8 if not e else .25,sorri=.0 if not e else .8,ab=1.1 if not e else 1.,gira=5*math.sin(T*2.),suor=1.,me=(-260,330),md=(260,330),mE='aberta',mD='aberta',treme=.4*(not e),fil='#ff6a5a');s.dof=0;return s
G1=lambda t,d,T:GG(t,d,T,'s1')
G2=lambda t,d,T:GG(t,d,T,'s2')
G3=lambda t,d,T:GG(t,d,T,'s3')
F1=lambda t,d,T:FF(t,d,T,'v7')
F2=lambda t,d,T:FF(t,d,T,'v8')
def ZZ(t,d,T):   # de volta ao caixão; a câmera sai pela pupila
    a,b=v0('v9'),fv('v9');T0=T-t;fm=T0+d
    K=[(T0,(.0,1.42,2.30),(.0,1.30,3.12),8,900,'l'),(T0+.75,(.10,1.52,1.72),(.0,1.16,3.12),-3,860,'g'),(b+.12,(-.05,1.46,1.88),(.0,1.18,3.12),2,900,'l'),(fm,(0,2.0,.2),(0,1.25,3.1),-6,820,'g')]
    s=noitec(T,K,trem=.05);s.ator('vampiro',VO,T,1.12,bar=1.,traje=1,pernas=False,boca=fal(T,'v9'),ab=(1.1 if t<.7 else .5),medo=.7*(t<.7),grito=.35*(.12<t<.6),oy=-.1 if t<.7 else .3,gira=-7*(t>.7)+3*math.sin(T*2),me=(-330,300) if t<.75 else (-300,600),md=(330,300) if t<.75 else (300,600),mE='aberta',mD='aberta',fil='#9ac4ff',ox=0);s.ator('zuleica',ZO,T,ox=-.6,oy=.35,ab=.42,gira=-7+2*math.sin(T*2),yaw=-.1,fil='#9ac4ff')
    q=1-golpe((T-(b+.14))/.52);s.p=dict(pisca=min(1,t/.16))
    if T>b+.14: s.p['rosto']=olho_(q,min(1.,1-.98*sm(fm-.20,fm-.05,T)))
    return s
CENAS=[(0,A),(fv('z2')+.26,BB),(fv('v3')+.24,PO),(fv('f2')+.42,CC),(fv('f4')+.72,MM),(fv('f5')+.30,NN),(fv('v6')+.36,G1),(fv('s1')+.22,F1),(fv('v7')+.10,G2),(fv('s2')+.08,F2),(fv('v8')+.10,G3),(SUS+.20,ZZ)]
for f_,n_ in((G1,'G1'),(G2,'G2'),(G3,'G3'),(F1,'F1'),(F2,'F2')): f_.__name__=n_
CENAS=[(round(math.ceil(a*FPS-1e-6)/FPS,5),f_) for a,f_ in CENAS]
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
                    cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,91]);os.rename(o[:-4]+'.tmp.jpg',o);ult=i
                except Exception: print(i,traceback.format_exc()[-400:],flush=True)
