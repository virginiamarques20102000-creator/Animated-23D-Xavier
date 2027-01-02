"""filme.py — "Tem alguma coisa comendo as estrelas": tudo pelos olhos do Caio, no espaço. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/caminho/do/projeto/';sys.path[:0]=[_B+'k35',_B+'k29',_B+'k32'];os.environ['S2']='1'
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
from lugar35 import *
FPS=60;VELS=dict(v=1.04,n=1.08,z=1.04,d=1.06);K='k35/';CAIO=13;RWD,RHT=810,1440
W_=json.load(open(B+K+'w.json'));0
SEQ=[('d1_1',.50),('v1_0',.12),('z1_2',.15),('n1_1',.50),('n2_0',.30),('d2_0',.35),('z2_2',.12),('d5_0',1.70),('v2_0',.12),('z3_1',.15),('d6_1',.25),('n3_1',.45),('v6_1',.95),('v3_1',.95),('z4_1',.20),('n4_1',2.35),('d3_2',.90),('v4_1',2.75),('d7_1',1.85),('v5_1',.10)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
SUS=round(fv('d3')+.32,3);FIM=fv('v5')+.10
# ---------------- texturas do céu
def _nuv():
    p=B+'k31/terra/nuv.png'
    if not os.path.exists(p): a=cv2.imread(B+'k31/terra/clouds.png',-1)[...,3].astype(np.float32);cv2.imwrite(p,np.repeat(np.clip(a*1.25,0,255).astype(np.uint8)[...,None],3,2))
_nuv();LUA=tuple(C3.tex(p,2048) for p in('ph/tx/moon_01_d.jpg','k35/t/preto.png','k35/t/preto.png'));TER=tuple(C3.tex(f'k31/terra/{n}',4096) for n in('earth-blue-marble.jpg','earth-night.jpg','nuv.png'));VIA=C3.tex('k31/terra/night-sky.png',4096)
def terra(c,r,yaw=0,pit=0,rol=0,apaga=None,cidade=1.,ar=1.): a=apaga or (0,0,-9,.1);return pla(1,c,r,yaw,pit,rol,(ar,1,1),(*a,cidade,1.),TER)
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
    i=cena(T);a,fn=CENAS[i];b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;t=T-a;M.T=T;s=fn(t,b-a,T);prepara(s) if s.gente else None;C3.usa(s.set)
    O,Z=C3.quadro(s.cm,T,s.l,s.d,s.am,s.fog,s.raio,1.,w,h,k,zera or t<1/FPS-1e-6,s.sol,s.si,s.disco,s.pl,s.via*.9,s.est,s.vr,s.seco,VIA);return acaba(O,Z,s,t,b-a,T,k)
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
        f=flutua(T,i*9)*.6+trem*np.array([math.sin(T*43+i),math.cos(T*37+i),0])*.004;g=lambda v:o+R@(np.array(v,float));s.d+=bracov(g(np.array(e[i])+f),R@np.array(di[i],float),R@np.array(up[i],float),g((q*.34,-.62,.04)),1 if q<0 else -1,fe if np.ndim(fe)==0 or len(np.shape(fe))==1 and len(fe)==4 else fe[i],ab,pol)
# ---------------- 1. caixão
OC=(0,-1.00,-.62)
def caixao(t,d,T,a,b,**k):
    s=S_(T,P3(t,d,a,b,**k),'cemit',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=.8;s.est=.8;s.am=(.012,.012,.020);s.l=[((.10,-.98,-.42),(.055,.07,.14),.05,0)];s.ex=1.25;return s
def fresta(s,k,T): s.l+=[((.9,.6,.2),(5.*k,6.5*k,9.5*k),.05,0)]
def a1(t,d,T):   # as mãos empurram a tampa
    q=max(0,math.sin(T*7.5))**2*(.35+.65*sm(.3,.9,t/d));f=sm(d-.16,d,t);s=caixao(t,d,T,(0,1000,-640,0,-79,-7,760),(0,985,-610,0,-72,7,800),trem=.18*q);y=-.625+.055*q+.25*f;fresta(s,.9*q+2*f,T);s.d+=tampa((0,y,0),rol=3.*q+7*f)
    for i in(-1,1): w=.006*math.sin(T*41+i)*q;p=np.array([i*(.120+w),y-.105,-.43+.025*i+w]);s.d+=bracov(p,(i*.10,.22+.10*q,-.95),(i*.10,-.97,-.20),(i*.27,-1.16,-.20),1 if i>0 else -1,(.03,.02,.03,.05),.95,.05,(i*.05,-.05,.06))
    s.p=dict(pisca=.42+.58*sm(.0,.28,t),fade=0);return s
def a2(t,d,T):   # a tampa voa: lua, árvores e a Zuleica olhando de cima
    u=sm(0,.35,t);s=noite(t,d,T,(0,1000,-640,0,-72,8,760),(0,820,-560,0,-50,-4,1120),dl=(-.20,1.05,1.),rl=.17,e=.8,trem=.35*pul(t,0,4));s.fog=.006;s.l.append(((.1,-.9,-.3),(.12,.15,.26),.05,0));k=t/1.0
    if k<1.2: s.d+=tampa((.15+2.6*k,-.4+4.4*k-1.5*k*k,.2+.8*k),yaw=-60*k,rol=-190*k,pit=40*k)
    z=1.55;s.ator('zuleica',(.02,1.86-.10*sm(.2,1.,t),z-.18*sm(.2,1.,t)),T,1.25,rol=-3+2*math.sin(T),boca=fal(T,'z2','z3'),ox=0,oy=.65,gira=4*math.sin(T*1.2),ab=.8,sorri=.35*(T>v0('z3')),me=(-260,560),md=(230,640),fil='#9ac4ff');s.p=dict(flash=.55*pul(t,0,5));tr=1.*(T>fv('z2')-.1)
    for i in(-1,1): s.d+=bracov(np.array([i*.17,-.80+.05*math.sin(T+i),-.24])+tr*np.array([math.sin(T*47+i),math.cos(T*41+i),0])*.005,(i*.05,.75,.55),(0,-.5,.85),(i*.28,-1.12,-.40),1 if i>0 else -1,.22,.9,.2,(i*.05,-.05,.06))
    return s
# ---------------- 2. cemitério
def b1(t,d,T):   # levanta da cova, olha as próprias mãos e o cemitério
    u=t/d;q=sm(0,.35,u);k=sm(.30,.52,u)-sm(.74,.92,u);y=-900-820*q;s=noite(t,d,T,(0,0,0,0,0,0,800),(0,0,0,0,0,0,860),dl=(.20,.30,1.),rl=.18);c=(60*math.sin(u*5),y+20*math.sin(T*5)*(1-q),-560+260*q,-10*math.sin(u*4.5),-26*(1-q)+34*k-6*(1-k)*q,5*math.sin(u*6),800+60*u);s.cm=P3(t,d,c,c,mao=1.2);s.fog=.006
    if k>.02: o=np.array([c[0],-c[1],c[2]])/1000;r_=T*1.2;s.d+=[];w=.5+.5*math.sin(T*2.6);maos(s,T,o+(0,-.50*(1-k),0),c[3],((-.12,-.24,.40),(.13,-.25,.40)),fe=.02+.20*w,ab=.8,pol=.3,di=((.06,.95,.12),(-.06,.95,.12)),up=((0,.15,-.98),(0,.15,-.98)))
    return s
def b2(t,d,T,k='z4'):   # regra número um
    u=t/d;ch=T>v0(k)+1.75 and k=='z4';s=noite(t,d,T,(340,-1560,620,-0,0,-3,1200),(-60,-1640,930,0,0,2,1330) if not ch else (-60,-1640,930,0,0,2,1330),dl=(.30,.34,1.),rl=.16);c=mira((320-330*u,-1560-60*u,560+(520 if k=='z4' else 660)*u,0,0,-4+6*u,1200+130*u),(.0,1.62,2.45));s.cm=P3(t,d,c,c);s.dof=.35;s.foco=1500;q=sm(.0,.22,T-(v0('z4')+.2)) if k=='z4' else 0
    s.ator('zuleica',(0,1.72,2.45),T,boca=fal(T,'z4','z5'),ox=-.05,oy=0.,yaw=.03*math.sin(T*2),gira=(-5 if k=='z4' else 6)+3*math.sin(T*1.7),ab=.78 if k=='z4' else .5,me=(-250+20*math.sin(T*6)*q,250-20*q) if k=='z4' else (-150,690),mE='aponta' if k=='z4' else 'solta',sorri=.2,fil='#9ac4ff');return s
def b3(t,d,T):   # e se eu engasgar? as mãos vão ao pescoço
    u=t/d;c=(-40,-1640,1100,14-10*u,26-12*u,-5,820);s=noite(t,d,T,c,c,dl=(.30,.34,1.),rl=.16);w=sm(.0,.6,u);maos(s,T,(-.04,1.64,1.10),c[3],((-.15+.05*w,-.22+.02*w,.36-.06*w),(.15-.05*w,-.23+.02*w,.36-.06*w)),fe=.45,ab=.6,pol=.6,di=((.75,.45,-.05),(-.75,.45,-.05)),up=((-.3,.4,.9),(.3,.4,.9)),trem=1.);s.ator('zuleica',(.12,1.72,2.6),T,ox=0,oy=.1,ab=.45,gira=-4,fil='#9ac4ff');s.dof=.3;s.foco=1500;return s
def b4(t,d,T): return b2(t,d,T,'z5')
# ---------------- 3. voo
# ---------------- 4. varanda e quarto
def qua(t,d,T,a,b,l=1.,fora=0.,**k):
    s=S_(T,P3(t,d,a,b,**k),'quarto',(0,1,0),0);s.si=2.6;s.disco=0.;s.seco=1.;s.via=1.;s.est=.8;s.am=(.020+.010*l,.018+.007*l,.024);s.l=[((1.75,1.12,4.9),(3.6*l,2.1*l,.95*l),.07,0),((0,2.55,2.2),(2.5*l,1.45*l,.62*l),.25,0),(nor3((-.35,.75,-.8)),(.40,.58,1.05),.04,1)];s.fill=(.10+.07*l,.09+.05*l,.12);s.ex=1.25;s.fog=.004;MA[BRI].em=6*l+.05;MA[ABA].em=1.5*l+.02;MA[BRI3].em=4*l+.05;C3.pronto()
    for x0,x1,ph_ in((-1.35,-.55,0),(.55,1.35,2)): s.d.append(cortina(x0,x1,.03,2.5,.16,T,-.34,REN,ph_))
    s.pl=[lua((-.55,.55,-1.),.13)]
    return s

def velha(s,T,fn='sonia_costas',o=(.10,1.30,4.35),**k): s.ator(fn,o,T,fil=k.pop('fil','#ffb060'),**k);return s
# ================= CONSULTÓRIO
E0=(0.,-1400.,-60.);JC=np.array([-2.6,2.0,3.35])
def solk(T):
    """para onde o raio de sol cai: do meio da sala até a bota"""
    u=sm(v0('n2'),v0('v6')+.1,T)**.8;return np.array([.9,0.,3.7])*(1-u)+np.array([-.12,.80,1.27])*u
def den(t,d,T,a,b,l=1.,sol=1.,porta=1.,**k):
    s=S_(T,P3(t,d,a,b,**k),'dent',(0,1,0),0);dv=nor3(JC-solk(T));s.sol=dv;s.si=.5*sol;s.disco=.0;s.seco=1.;s.via=.3;s.est=.2;s.am=(.014+.004*l,.020+.006*l,.030+.005*l);am=1.-.52*sm(v0('v2'),v0('n3'),T)
    s.l=[(dv,(11*am*sol,5.4*am*sol,1.7*am*sol),.012,1),((.28,2.02,.98),(1.2*l,1.28*l,1.18*l),.10,0),((1.45,1.55,4.0),(1.5*porta+.5,.66*porta+.2,.20*porta+.06),.12,0),((-.7,1.9,-.7),(.30,.62,.66),.2,0)];s.fill=(.035+.03*l,.05+.035*l,.07+.03*l);s.ex=1.10;s.fog=.0045;MA[LAC].em=2.0*l+.02;MA[LARD].em=.36*porta+.01;C3.pronto();s.d+=pernas(T);return s
OSO=(.02,1.70,1.18)
def osv(s,T,o=OSO,**k): s.ator('osvaldo',o,T,fil=k.pop('fil','#9affea'),**k);return s
def zul(s,T,o,fn='zuleica',**k): s.ator(fn,o,T,fil=k.pop('fil','#ffb060'),**k);return s
def a1(t,d,T):   # preso, a broca descendo
    u=t/d;Q=.12+.88*(.55*sm(0,.30,u)+.45*sm(.42,.92,u));q=sm(0,.95,u);c=mira((20*math.sin(t*7),-1400+12*math.sin(t*9),-60,0,0,-7+10*u,860+130*u),(.03,1.52-.07*u,1.1));s=den(t,d,T,c,c,1.,trem=.10+.12*u);osv(s,T,(-.03,1.64-.04*q,.98-.13*q),boca=fal(T,'d1'),gira=-5+4*math.sin(T*1.6),me=(-205,560),md=(345,-150+110*Q),mD='garra',oy=.25+.2*Q,ox=.2,olho=.25+.3*abs(math.sin(T*2)));s.d+=presos(T,.5+.8*u)
    g=np.array([.30,1.80,.78])*(1-Q)+np.array([.012,1.372,.175])*Q+np.array([.005*math.sin(T*19),.004*math.sin(T*23),0]);s.d+=broca(g,(-.34,-.50,-.80),T,1.,1.45+.35*Q);s.dof=.10;s.foco=900;s.p=dict(pisca=.80+.20*sm(0,.12,t));return s
def a2(t,d,T):   # só a pontinha!
    u=t/d;c=mira((26*math.sin(t*21),-1400,-75-30*u,0,0,9*math.sin(t*15),850),(.05*math.sin(t*23),1.46,1.1));s=den(t,d,T,c,c,1.,trem=.55);osv(s,T,(-.04,1.60,.88),gira=4,oy=.3,me=(-205,560),md=(345,-40),mD='garra',olho=.5);s.d+=presos(T,2.4,fe=(.85,.85));s.d+=broca((.015+.006*math.sin(T*31),1.36,.20-.045*u),(-.34,-.50,-.80),T,1.,1.8);s.p=dict(cromo=.22);return s
def a3(t,d,T):   # Zuleica ao lado
    u=t/d;c=mira((0,-1400,-60,0,0,8-4*u,820+60*u),(.72,1.52,.95));s=den(t,d,T,c,c,1.);zul(s,T,(.78,1.60,1.02),boca=fal(T,'z1'),ox=-.55,oy=.15,yaw=-.12,ab=.55,gira=-5+3*math.sin(T*2),me=(-330,430),mE='garra',fil='#9affea');s.d+=presos(T,.6);return s
def m1(t,d,T):   # lembrança: o dente quebrado
    u=t/d;q=sm(.45,.70,u);c=(80,-1470,3300,-1,38-32*q,-5+6*q,980+320*q);s=qua(t,d,T,c,c,.8,trem=.2*pul(t,0,5)+.2*pul(u,.5,8));velha(s,T,ferro=sm(.35,.55,u));s.foco=560+700*q;s.dof=.35;o=np.array([.08,1.47,3.30]);p=o+np.array([-.10,-.30-.30*q,.34]);s.d+=bracov(p,(.55,.20,.80),(.10,-.95,.28),o+(-.40,-.66,.0),-1,(.22,.24,.24,.28),.6,.1);b=p+np.array([.040,.085,.085]);s.d.append((roda(tubo3(suave([(0,0,0),(.004,.016,.0),(.0,.034,.004)],10),np.linspace(.0095,.0004,10),OSS,10)[0],T*5,1.7,b,rol=70),OSS));s.l.append((o+(-.05,.05,.1),(.14,.14,.16),.05,0));s.p=dict(foto=.8,flash=.5*pul(t,0,9));return s
def b2(t,d,T):   # a cadeira desce com tranco; o porão inteiro
    u=t/d;q=1-math.exp(-t*7)*math.cos(t*19);c=mira((0,-1620+220*q,-60,0,0,5*math.exp(-t*4)*math.sin(t*20)-3,660+60*u),(.0,1.30+.10*u,3.));s=den(t,d,T,c,c,.9,trem=.8*pul(t,.10,6));osv(s,T,(-.85+.10*u,1.72,2.35),yaw=.0,ox=.5,oy=.1,gira=5,me=(-130,640),md=(80,600),mD='garra');zul(s,T,(.95,1.60,2.25),ox=-.4,ab=.5,gira=-3);s.d+=presos(T,.9);return s
def b3(t,d,T):   # a janela e o raio de sol andando no chão
    u=t/d;g=solk(T);c=mira((60*u,-1430,-60,0,0,-9+12*u,900+140*u),(-2.45,2.02,3.3),(g[0]-.3,.25,g[2]),sm(.22,.85,u));s=den(t,d,T,c,c,.55,sol=1.25,trem=.12);s.fog=.011;s.d+=presos(T,.8);return s
def b4(t,d,T):   # rapidinho
    u=t/d;c=mira((-30,-1400,-60,0,0,6-9*u,900+150*u),(.02,1.60,1.05));s=den(t,d,T,c,c,1.);osv(s,T,(-.02,1.62,.98-.14*u),boca=fal(T,'d2'),gira=8*math.sin(T*2.2),ab=.9,oy=.1,me=(-210,620),md=(250,250),mD='garra',olho=.35);s.d+=broca((.36,1.90+.01*math.sin(T*20),.98),(.10,1.,-.10),T,.35,.72);s.d+=presos(T,.5);return s
def b5(t,d,T,k='z2'):   # Zuleica sem paciência
    u=t/d;f=k=='z3';c=mira((0,-1400,-60,0,0,(-6 if f else 6)+(8 if f else -6)*u,1150+(190 if f else 230)*u),(.62 if not f else -.55,1.50,1.35));s=den(t,d,T,c,c,.9);zul(s,T,(.66 if not f else -.60,1.58,1.45),boca=fal(T,k),ox=.45*(-1 if not f else 1),oy=.1+.25*f*(T<v0('z3')+1.),ab=.42 if not f else .62,gira=(6 if f else -6)+4*math.sin(T*1.6),me=(-230,300) if f and T>v0('z3')+1. else (-150,690),mE='aponta' if f and T>v0('z3')+1. else 'solta',sorri=.3*(u>.7),fil='#9affea');s.dof=.3;s.foco=1500;return s
def gx(t): return 2.0*(1-min(1,1-math.exp(-t*4.2)))+.05*math.exp(-t*4)*math.sin(t*20)
def c1(t,d,T):   # a gaveta entra deslizando
    u=t/d;q=sm(.0,.30,u);c=mira((60*math.sin(u*4),-1480-60*q,-80,0,0,8-12*u,740+110*u),(.35,1.4,1.2),(.02+.12*u,1.08,.86),q);s=den(t,d,T,c,c,1.15,trem=.3*pul(t,.55,7));s.d+=gaveta(gx(t),1.13,.86,T);osv(s,T,(-.05,1.78,1.72),boca=fal(T,'d5'),oy=.55,gira=-4+3*math.sin(T*2),me=(-300,520),md=(320,520),mE='aberta',mD='aberta',olho=.2);s.d+=presos(T,.2,True);return s
def c2(t,d,T):   # eu quero a maior
    u=t/d;q=sm(0,.45,u);c=mira((60+60*q,-1500,-60+90*q,0,0,-5+8*u,900+160*q),(.05+.27*q,1.12,.84));s=den(t,d,T,c,c,1.15);s.d+=gaveta(0,1.13,.86,T);p=np.array([.30-.02*q,1.30-.03*q,.32+.20*q]);s.d+=bracov(p,(.10,-.42,1.),(0,.9,.4),(.42,.95,-.25),-1,(.02,.80,.88,.92),.3,.7,(.05,.02,0));osv(s,T,(-.05,1.78,1.72),oy=.5,me=(-300,520),md=(320,520),mE='aberta',mD='aberta');s.dof=.12;s.foco=950;return s
def c3(t,d,T): return b5(t,d,T,'z3')
def c4(t,d,T):   # no começo incomoda
    u=t/d;c=mira((-20,-1400,-60,0,0,-7+12*u,900+220*u),(.06,1.56,.95));s=den(t,d,T,c,c,.85,trem=.06);osv(s,T,(-.06,1.66,1.10-.20*u),boca=fal(T,'d6'),gira=-6+10*u,ab=1.,oy=.05,me=(-210,640),md=(215,330),mD='garra',olho=.3+.7*sm(.5,.8,u));s.d+=presa_mao((.20,1.36+.02*math.sin(T*3),.80-.18*u),180+18*math.sin(T*1.5),-46,14*math.sin(T*1.2),.36);s.d+=presos(T,.7,True);return s
def c5(t,d,T):   # as etiquetas; a última é de hoje
    U=ww('n3','última');k=T>=U-.12;t2=T-(U-.12);d2=d-(U-.12-(T-t))
    if not k:
        u=t/max(.1,U-.12-(T-t));c=mira((-240+420*u,-1400,360,0,0,-9+16*u,900),(-.40+.70*u,1.10,.72));s=den(t,d,T,c,c,1.05);s.d+=gaveta(0,1.13,.86,T,True);s.dof=.4;s.foco=480;return s
    u=t2/d2;q=sm(0,.75,u);c=mira((-10,-1400,-60,0,0,8-10*u,820+1000*q),(.04,1.375,.40),(-.008,1.305,.40),q);s=den(t,d,T,c,c,1.05,trem=.10);tr=np.array([math.sin(T*41),math.cos(T*37),0])*.0016*(1+u);p=np.array([.085,1.345,.44])+tr;s.d+=presa_mao((.085,1.335,.47)+tr,160,-84,8,.20);s.d+=bracov((.195,1.235,.41)+tr,(-.42,.62,.60),(.55,.45,-.70),(.44,.93,-.20),-1,(.62,.60,.62,.7),.2,.85,(.05,-.02,0));w=7*math.sin(T*2.6)*(1-.7*q);e=np.array([-.020,1.300,.370])+tr;s.d+=etiqueta(e,w*2,0,w,1.25);s.d.append(tubo3([p+(.05,.02,.0),(p+e)/2+(.0,.02,0),e+(.02,.028,.0)],.0013,CER,6));s.l[1]=((.02,1.62,.05),(.36,.33,.26),.06,0);s.dof=.22;s.foco=430;return s
_fr=np.random.default_rng(7);_FP=_fr.random((46,6))
def fumaca(T,p,f=1.,T0=0.):
    def g(O,Z,T_,t):
        L=np.zeros((H//4,W//4),np.float32)
        for a in _FP:
            v=((T-T0)*(.55+.5*a[0])+a[1]);n=int(v);z=v-n
            if n<1 and T-T0<a[1]: continue
            q=np.array(p)+np.array([(a[2]-.5)*.22+.05*math.sin(T*3+a[3]*9)*z,.05+z*(.42+.35*a[4]),(a[5]-.5)*.12]);x,y,w=g.cm.p((q[0]*1000,-q[1]*1000,q[2]*1000))[:3]
            if w<80: continue
            r=max(2.,g.cm.f*(.018+.085*z)/(w/1000)/4);X,Y=x/4,y/4;x0,x1,y0,y1=int(max(0,X-2.4*r)),int(min(W//4,X+2.4*r+1)),int(max(0,Y-2.4*r)),int(min(H//4,Y+2.4*r+1))
            if x1<=x0 or y1<=y0: continue
            yy,xx=np.mgrid[y0:y1,x0:x1];L[y0:y1,x0:x1]+=np.exp(-((xx-X)**2+(yy-Y)**2)/(r*r)*1.6)*.30*math.sin(math.pi*min(1,z*1.05))**.8
        nz=cv2.resize(cv2.GaussianBlur(_NZ,(0,0),1.2),(W//4,H//4),interpolation=cv2.INTER_CUBIC);nz=np.roll(nz,(-int(T*120)%(H//4)),0);A=(1-np.exp(-L*f*(.45+1.1*nz)))*.86;A=cv2.resize(A,(W,H))[...,None];return O*(1-A)+A*np.float32([.30,.40,.52])*1.05
    return g
_NZ=np.random.default_rng(9).random((30,17)).astype(np.float32)
def brasa(T,q):
    R=[]
    for i,a in enumerate(_FP[:16]): R.append((roda(ESF[::2],0,.0035+.005*a[0]*(.6+.4*math.sin(T*17+i)),(-.12+(a[1]-.5)*.10,.84+.06*a[2],1.27+(a[3]-.5)*.18)),LAV_)) if a[5]<q else 0
    return R
def d1(t,d,T):   # o sol chega no pé
    u=t/d;V=v0('v6');c=mira((-20+30*math.sin(t*13)*(T>V),-1430,60,0,0,-6+10*u,900+520*sm(0,.4,u)),(-.08,.90,1.25));s=den(t,d,T,c,c,.7,sol=1.35,trem=.10+.75*(T>V)*(1-.5*u));s.d+=pernas(T,3.) if 0 else [];s.fog=.010;q=sm(0,.7,u);s.d+=brasa(T,q);s.l[2]=((-.12,1.0,1.2),(.9*q,.34*q,.06*q),.03,0);g=fumaca(T,(-.12,.84,1.27),.5+1.1*q,T-t);g.cm=s.cm;s.p=dict(antes=g);s.d+=presos(T,1.6*(T>V),True) if u<.0 else [];return s
def d2(t,d,T):   # Zuleica na porta contando dinheiro
    u=t/d;q=sm(.0,.35,u);c=mira((0,-1400,-60,0,0,9-9*q,760+720*q),(-.05,.9,1.3),(1.12,1.36,3.9),q);s=den(t,d,T,c,c,.7,trem=.35*(1-.6*u));zul(s,T,(1.18,1.56,3.85),'zuleica_grana',ox=-.05,oy=.6-.6*sm(.6,.8,u),ab=.6,gira=3*math.sin(T*3));s.d+=presos(T,1.8,True);g=fumaca(T,(-.12,.84,1.27),.5,T-9);g.cm=s.cm;s.p=dict(antes=g);return s
def d3(t,d,T):
    u=t/d;c=mira((30,-1400,-60,0,0,-5+8*u,2250+520*u),(1.16,1.40,3.85));s=den(t,d,T,c,c,.7);zul(s,T,(1.18,1.56,3.85),'zuleica_grana',boca=fal(T,'z4'),ox=-.05+.4*sm(.80,.95,u),oy=.0,ab=.5,sorri=.45*(u>.45),gira=4*math.sin(T*2.4));s.dof=.2;s.foco=3900;return s
def d4(t,d,T):   # a porta bate; a luz cai
    P_=.42;k=T-(T-t+P_);f=max(0,1-sm(P_-.12,P_,t));l=.8 if t<P_ else (.12+.5*(math.sin(t*47)*math.sin(t*19)>.25)*(t<1.05));c=mira((0,-1400,-60,0,0,4*math.sin(t*3),1100+120*t),(1.25,1.15,4.6));s=den(t,d,T,c,c,l,sol=.8,porta=f,trem=.9*pul(t,P_,6));s.d+=presos(T,1.6,True)
    if t<P_: zul(s,T,(1.30,1.56,4.75),'zuleica_grana',ox=.4,ab=.5)
    return s
def e1(t,d,T):   # o espelhinho gira
    u=t/d;V=ww('n4','mas');q=sm(V-.25,V+.22,T);c=mira((20*math.sin(t*1.1),-1400,-60-20*q,0,0,-4+6*u,860+170*u),(.02,1.42,.62));s=den(t,d,T,c,c,.20,sol=.45,porta=0,trem=.05+.5*pul(T,V+.05,5));e=sm(0,.55,t);osv(s,T,(-.16,1.70,1.75),oy=.2,olho=.55+.45*q,ab=1.,gira=6,me=(-230,790),md=(150,560));s.ator('espelho',(.02+.7*(1-e),1.43+.008*math.sin(T*2.),.66-.10*q),T,.40,gira=float(q),cheio=float(sm(V+.2,V+1.3,T)),rol=8*math.sin(T*1.1)-4,fil='#9affea');s.l[3]=((.0,1.55,.0),(.26,.30,.32),.08,0);s.p=dict(cromo=.5*pul(T,V+.05,4));s.dof=.15;s.foco=620;return s
def e2(t,d,T):   # relaxa...
    u=t/d;G=ww('d3','grita');q=sm(G-.55,G+.25,T);c=mira((10,-1400,-60,0,0,-3+5*u,960+260*u),(.0,1.60,1.0));s=den(t,d,T,c,c,.16,sol=.30,porta=0,trem=.05+.10*u);osv(s,T,(.0,1.66,1.30-.36*u),boca=fal(T,'d3')*(1-q),masc=1-q,abre=.10*q,olho=1.,ab=1.05,gira=-7+9*u,me=(-205,640),md=(330-60*u,250),mD='garra',fil='#ffd070');s.l[3]=((.10,1.05,.40),(.62,.55,.36),.05,0);s.d+=presos(T,1.2,True);return s
def s1(t,d,T):
    u=min(1,t/.20);c=(0,-1400+20*u,-60-70*u,0,-6-4*u,11*math.sin(t*31)*(1-.4*u),860);s=den(t,d,T,c,c,.3,sol=.3,porta=0,trem=1.2);osv(s,T,(.01,1.70+.13*u+.03*math.sin(t*37),.86-.40*u-.16*sm(.25,d,t)),masc=0.,abre=.35+.65*u,olho=1.,ab=1.1,treme=1.5,me=(-440,140),md=(440,120),mE='garra',mD='garra',gira=9*math.sin(t*24),fil='#ff6a3a');s.l=[((.05,1.15,.05),(.75,.52,.36),.05,0),((-.8,2.1,.3),(.9,1.5,1.5),.1,0),((.9,1.3,.4),(1.5,.45,.2),.1,0)];s.p=dict(cromo=.9*(1-.4*u),flash=.6*pul(t,0,15),fade=sm(d-.12,d-.01,t));return s
def f1(t,d,T):   # de volta ao caixão: três batidas
    b=sum(pul(T-x,0,16) for x in BAT if T>x);s=caixao(t,d,T,(0,1000,-620,0,-74,6,780),(0,990,-640,0,-78,-4,760),trem=.6*b+.05);y=-.625+.014*b;fresta(s,.12+.6*b,T);s.d+=tampa((0,y,0),rol=.5+1.4*b)
    for i in(-1,1): p=np.array([i*.12,y-.135-.012*math.sin(T*2),-.43+.025*i]);s.d+=bracov(p,(i*.10,.18,-.95),(i*.10,-.97,-.20),(i*.27,-1.16,-.20),1 if i>0 else -1,.16+.1*b,.75,.1,(i*.05,-.05,.06))
    s.p=dict(pisca=sm(.55,1.2,t),fade=1-sm(.35,.6,t));return s
def f2(t,d,T,k='d7'):   # é ele, com a broca
    u=t/d;q=sm(0,.5,t);s=noite(t,d,T,(0,1000,-640,0,-68,8,860),mira((0,860,-580,0,0,-3,1560),(.05,1.22,.98)),dl=(-.20,1.05,1.),rl=.17,e=.6,trem=.2*pul(t,0,5));s.fog=.006;s.l.append(((.1,-.85,-.3),(.14,.16,.24),.05,0))
    if t<.9: s.d+=tampa((.10+1.3*sm(0,.9,t),-.62+.30*q,0),rol=-30*q,yaw=-8*q)
    ligou=T>fv('d7')-.55;s.ator('osvaldo',(.03,1.42-.22*u,1.08-.14*u),T,1.12,rol=-3+2*math.sin(T),boca=fal(T,'d7'),oy=.6,olho=.6+.4*u,ab=1.,gira=5*math.sin(T*1.6),me=(-210,640),md=(260,330),mD='garra',fil='#9ac4ff');s.d+=broca((.30,1.48-.22*u,.86-.14*u),(.05,.85,-.5),T,1. if ligou else .0,1.05)
    for i in(-1,1): s.d+=bracov(np.array([i*.17,-.80+.04*math.sin(T*3+i),-.24])+np.array([math.sin(T*47+i),math.cos(T*41+i),0])*.004,(i*.05,.75,.55),(0,-.5,.85),(i*.28,-1.12,-.40),1 if i>0 else -1,.12,.95,.1,(i*.05,-.05,.06))
    return s
def f3(t,d,T):   # o de trás não!
    u=t/d;q=u**1.5;c=mira((30*math.sin(t*20),880,-590,0,0,7*math.sin(t*14),1180),(.03,.98-.58*q,.90-.30*q));s=noite(t,d,T,c,c,dl=(-.20,1.05,1.),rl=.17,trem=.7);s.fog=.006;s.l.append(((.1,-.85,-.3),(.13,.15,.19),.05,0));s.ator('osvaldo',(.03,1.08-.55*q,.90-.27*q),T,1.12,oy=.5,olho=1.,ab=1.1,gira=8*math.sin(T*3),me=(-430,330),md=(340,430),mE='garra',mD='garra',fil='#9ac4ff');g=np.array([.02+.01*math.sin(T*27),.12-.70*q,.18-.52*q]);s.d+=broca(g,(-.52,-.58,-.62),T,1.,1.5)
    for i in(-1,1): s.d+=bracov(np.array([i*.16,-.62+.03*math.sin(T*9+i),-.30])+np.array([math.sin(T*47+i),math.cos(T*41+i),0])*.008,(i*.04,.62,.62),(0,-.6,.75),(i*.28,-1.10,-.45),1 if i>0 else -1,.02,1.,.0,(i*.05,-.05,.06))
    s.p=dict(cromo=.25+.4*u);return s
BAT=[v0('d7')-1.62+.24*i for i in range(3)]
CENAS=[(0,a1),(v0('v1',-.10),a2),(v0('z1',-.14),a3),(v0('n1',-.32),m1),(v0('n2',-.22),b2),(ww('n2','sol')-.40,b3),(v0('d2',-.25),b4),(v0('z2',-.10),b5),(fv('z2')+.12,c1),(v0('v2',-.12),c2),(v0('z3',-.14),c3),(v0('d6',-.18),c4),(v0('n3',-.28),c5),(v0('v6',-.72),d1),(v0('v3',-.62),d2),(v0('z4',-.14),d3),(fv('z4')+.12,d4),(v0('n4',-.95),e1),(v0('d3',-.70),e2),(SUS,s1),(SUS+.95,f1),(v0('d7',-.80),f2),(v0('v5',-.08),f3)]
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
