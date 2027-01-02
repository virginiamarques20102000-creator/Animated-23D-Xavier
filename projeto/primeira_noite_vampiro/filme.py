"""filme.py — "Tem alguma coisa comendo as estrelas": tudo pelos olhos do Caio, no espaço. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/tmp/claude-0/s/651813703852/scratchpad/nv/';sys.path[:0]=[_B+'k34',_B+'k29',_B+'k32'];os.environ['S2']='1'
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
from lugar34 import *
FPS=60;VELS=dict(v=1.04,n=1.08,z=1.04,s=1.04);K='k34/';CAIO=13;RWD,RHT=810,1440
W_=json.load(open(B+K+'w.json'));0
SEQ=[('v1_1',.35),('z1_1',.20),('z2_2',1.25),('v2_1',.12),('z3_1',.14),('n1_1',.45),('z4_1',.40),('v3_1',.16),('z5_0',.18),('v4_1',1.55),('z6_1',.16),('v5_1',.30),('z7_1',1.30),('v6_1',.35),('s1_1',.18),('n2_1',.35),('s2_1',.45),('v7_2',.30),('s3_2',.35),('s4_1',1.75),('v8_1',.45),('s5_1',.20),('v9_1',1.95),('z8_1',.22)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
SUS=round(fv('s5')+.28,3);FIM=fv('z8')+.40
# ---------------- texturas do céu
def _nuv():
    p=B+'k31/terra/nuv.png'
    if not os.path.exists(p): a=cv2.imread(B+'k31/terra/clouds.png',-1)[...,3].astype(np.float32);cv2.imwrite(p,np.repeat(np.clip(a*1.25,0,255).astype(np.uint8)[...,None],3,2))
_nuv();LUA=tuple(C3.tex(p,2048) for p in('ph/tx/moon_01_d.jpg','k34/t/preto.png','k34/t/preto.png'));TER=tuple(C3.tex(f'k31/terra/{n}',4096) for n in('earth-blue-marble.jpg','earth-night.jpg','nuv.png'));VIA=C3.tex('k31/terra/night-sky.png',4096)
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
def cid(t,d,T,c,**k):
    s=noite(t,d,T,c,c,'cidade',dl=k.pop('dl',(.06,.30,1.)),rl=k.pop('rl',.20),trem=k.pop('trem',.1));s.am=(.020,.026,.050);s.fog=.0016;s.via=.8;s.ex=1.3;s.l=s.l[:2];return s
def voo(s,T,c,vel=9.,ab=1.,am=.75):
    o=np.array([c[0],-c[1],c[2]])/1000;R=s.cm.R
    f=math.sin(T*vel)*am;L=[]
    for q in(-1,1): L+=asa(T,q,(0,0,0),f,ab)
    M_=np.array([[R[0,0],-R[0,1],R[0,2]],[-R[1,0],R[1,1],-R[1,2]],[R[2,0],-R[2,1],R[2,2]]]).T
    for v,m in L:
        w=v.copy();w[...,:3]=v[...,:3]@M_.T+o;w[...,3:6]=v[...,3:6]@M_.T;s.d.append((w.astype(np.float32),m))
def carros(s,T,z0):
    for i in range(16):
        q=1 if i%2 else -1;z=(i*23.+T*17*q)%330-10
        for dx in(-.6,.6): s.d.append((roda(ESF[::2],0,(.28,.18,.2),(-q*5.+dx,.7,z)),JAC[1] if q<0 else NEO[0]))
def c1(t,d,T):   # corre, salta do prédio; as mãos viram asas
    u=t/d;q=sm(.30,.62,u);x=t*1.;c=(300*math.sin(t*9)*(1-q),-(62000+500*abs(math.sin(t*10))*(1-q)-9000*sm(.45,1.,u)**2),1000*(-46+16*u+26*q*u),4*math.sin(t*6),6+34*q*(1-sm(.75,1.,u)),6*math.sin(t*9)*(1-q)+10*q,820+120*q);s=cid(t,d,T,c,trem=.25);carros(s,T,0);o=np.array([c[0],-c[1],c[2]])/1000
    if u<.45: maos(s,T,o+(0,.02*math.sin(t*20),0),c[3],((-.20,-.20+.07*math.sin(t*10),.42),(.20,-.20-.07*math.sin(t*10),.42)),fe=.25,ab=.9)
    else: voo(s,T,c,11.,sm(.42,.62,u))
    s.p=dict(flash=.4*pul(u,.45,18) if u>.45 else 0);return s
def c2(t,d,T):   # tá subindo!
    u=t/d;c=(-3000+9000*u*u,-(53000+30000*u**1.3),1000*(-4+44*u),10-26*u,-6-14*math.sin(u*3.1),-24+44*u,900+80*u);s=cid(t,d,T,c,trem=.12,dl=(.10,.36,1.),rl=.24);carros(s,T,0);voo(s,T,c,9.);return s
def c3(t,d,T):   # ela plana de costas, calma
    u=t/d;c=(5500-1500*u,-(83000+2500*math.sin(u*2)),1000*(42+34*u),-6+10*u,-4+3*math.sin(u*4),-10+16*u,1000+140*u);s=cid(t,d,T,c,trem=.08,dl=(.04,.20,1.),rl=.27);voo(s,T,c,8.,1.,.55);o=np.array([c[0],-c[1],c[2]])/1000;s.ator('zuleica',o+np.array([.18+.35*math.sin(T*1.3),.22+.10*math.sin(T*7),3.1-.5*u]),T,asa=1.,boca=fal(T,'z6'),rol=8*math.sin(T*1.3),ox=-.05,oy=.0,ab=.85,sorri=.3,me=(-430,600),md=(430,600),fil='#9ac4ff');return s
def c4(t,d,T):   # despenca girando entre os prédios
    u=t/d;q=u**1.7;c=(4000-4000*sm(0,.8,u),-(84000-72000*q),1000*(76+38*u),0,24+44*sm(0,.3,u)-46*sm(.55,1.,u),-20-400*sm(.05,.95,u),900-120*u);s=cid(t,d,T,c,trem=.5+.6*u);carros(s,T,0);voo(s,T,c,24.,1.,.5);s.p=dict(cromo=.5*u,flash=0,fade=sm(.965,1.,u));return s
# ---------------- 4. varanda e quarto
def qua(t,d,T,a,b,l=1.,fora=0.,**k):
    s=S_(T,P3(t,d,a,b,**k),'quarto',(0,1,0),0);s.si=2.6;s.disco=0.;s.seco=1.;s.via=1.;s.est=.8;s.am=(.020+.010*l,.018+.007*l,.024);s.l=[((1.75,1.12,4.9),(3.6*l,2.1*l,.95*l),.07,0),((0,2.55,2.2),(2.5*l,1.45*l,.62*l),.25,0),(nor3((-.35,.75,-.8)),(.40,.58,1.05),.04,1)];s.fill=(.10+.07*l,.09+.05*l,.12);s.ex=1.25;s.fog=.004;MA[BRI].em=6*l+.05;MA[ABA].em=1.5*l+.02;MA[BRI3].em=4*l+.05;C3.pronto()
    for x0,x1,ph_ in((-1.35,-.55,0),(.55,1.35,2)): s.d.append(cortina(x0,x1,.03,2.5,.16,T,-.34,REN,ph_))
    s.pl=[lua((-.55,.55,-1.),.13)]
    s.d+=pano_(T,T-CAI);return s
def d1(t,d,T):   # acorda caído na varanda; ela pendurada de cabeça para baixo
    u=t/d;c=mira((100,-420-300*sm(.15,.6,u),-1250,0,0,14-14*sm(0,.6,u),900),(.15,2.0-.35*u,-.62));s=qua(t,d,T,c,c,.55,trem=.3*pul(t,0,3));s.l=[(nor3((-.35,.55,-.8)),(1.0,1.35,2.0),.04,1),((.0,1.7,.9),(2.6,1.55,.7),.2,0)];s.ator('zuleica',(.16+.03*math.sin(T*1.4),1.50,-.62),T,rol=180+4*math.sin(T*1.4),boca=.7*fal(T,'z7'),ox=.0,oy=.15,ab=.85,me=(-150,690),md=(150,690),fil='#9ac4ff');s.p=dict(pisca=min(sm(0,.30,t),pisca_(t,.55)),bafo=0);return s
CAI=v0('s4')+.62
def pano_(T,q):
    if q>.9: return []
    k=max(0,q)**2*5.2;return [cortina(-3+i*.75,-2.24+i*.75,.12-k,2.95-k,5.72,T,.05+.5*max(0,q),VELU,i*2.1) for i in range(8)]
VELU=mat('veludo_',None,'ph/tx/velour_velvet_n.jpg',c=(.05,.13,.12),ru=.7,re=.35,nf=.5)
def velha(s,T,fn='sonia_costas',o=(.10,1.30,4.35),**k): s.ator(fn,o,T,fil=k.pop('fil','#ffb060'),**k);return s
def d2(t,d,T):   # a janela e as costas dela
    u=t/d;q=sm(.15,.95,u);c=(-120+100*u,-1530+30*math.sin(t*6)*q,-1250+850*q+1500*sm(.42,1.,u),-2-0*u,3,3*math.sin(u*4),880+80*u);s=qua(t,d,T,c,c);velha(s,T,gira=(7*sm(.0,.3,T-v0('s1')) if T>v0('s1') else 0)+2*math.sin(T*7)*bo('s1',T));o=np.array([c[0],-c[1],c[2]])/1000
    if u<.60: k=sm(.45,.60,u);s.d+=bracov(o+np.array([-.36-.1*k,-.05-.4*k,.60]),(.15,.75,.60),(-.5,.6,-.6),o+(-.40,-.62,.05),1,.35,.7,.3)
    maos_=0;return s
def d3(t,d,T):   # chega no pescoço
    u=t/d;q=u**1.15;c=mira((-60+110*q,-1560-120*math.sin(q*2.2),-250+3750*q,0,0,4*math.sin(u*7),960+240*q),(.10,1.28-.13*q,4.35));f=1-.75*max(0,math.sin(T*9)*math.sin(T*3.7))*sm(.2,.5,u);s=qua(t,d,T,c,c,f,trem=.05);velha(s,T,gira=-9*sm(.4,.9,u));s.dof=.30*q;s.foco=max(500,(4350-c[2]));fe=T-ww('n2','fecho');s.p=dict(antes=boca_(sm(.0,.35,T-ww('n2','abro'))*.8+.2*sm(.8,1,u)),pisca=1-.55*sm(.05,.35,fe));o=np.array([c[0],-c[1],c[2]])/1000
    if u<.8: maos(s,T,o+(0,-.12*sm(.5,.8,u),0),0,((-.21,-.17,.50),(.21,-.19,.48)),fe=(.30,.28,.30,.34),ab=.9,pol=.3)
    return s
def d4(t,d,T):   # já botou?
    m=sm(0,.10,t);c=mira((110+8*math.sin(T*9),-1130,3730+45*m,0,0,-6+3*math.sin(T*2),1250),(.10,1.06,4.35));s=qua(t,d,T,c,c,.75,trem=.06);velha(s,T,gira=-9+7*sm(0,.2,T-v0('s3')) );s.dof=.25;s.foco=480;s.p=dict(antes=boca_(1.-.12*m+.03*math.sin(T*8)));return s
def d5(t,d,T):   # o dente quebrado na mão; depois a gola de ferro
    u=t/d;q=sm(.52,.70,u);c=(80,-1470,3300,-1,40-34*q,-5+6*q,980+300*q);s=qua(t,d,T,c,c,.8,trem=.25*pul(t,0,5)+.2*pul(u,.6,8));velha(s,T,ferro=sm(.35,.6,u),gira=0);s.foco=560+700*q;s.dof=.35;o=np.array([.08,1.47,3.30]);p=o+np.array([-.10,-.30-.30*q,.34]);s.d+=bracov(p,(.55,.20,.80),(.10,-.95,.28),o+(-.40,-.66,.0),-1,(.22,.24,.24,.28),.6,.1);b=p+np.array([.040,.085,.085+0*q])
    s.d.append((roda(tubo3(suave([(0,0,0),(.004,.016,.0),(.0,.034,.004)],10),np.linspace(.0095,.0004,10),OSS,10)[0],T*5,1.7,b,rol=70),OSS));s.l.append((o+(-.05,.05,.1),(.14,.14,.16),.05,0));s.p=dict(antes=boca_(.34,True)) if t<.0 else {};return s
# ---------------- 5. a caçadora
def e1(t,d,T):   # vira; os troféus acendem
    u=t/d;v=sm(.10,.30,u);L=sm(0,.12,T-CAI)*(1 if math.sin(T*50)>-.3 or T>CAI+.3 else .2);c=mira((60,-1500,2950-500*sm(.35,.9,u),0,0,-4+7*u,1080-150*sm(.4,.9,u)),(.08,1.42+.12*u,4.4));s=qua(t,d,T,c,c,.25+.0*u,trem=.10);o=(.10,1.30+.22*v,4.40)
    if u<.20: velha(s,T,ferro=1.,gira=14*sm(0,.2,u),o=(.10,1.30+.22*v,4.35))
    else: velha(s,T,'sonia',o,mau=sm(.25,.5,u),boca=fal(T,'s4'),yaw=.30*(1-sm(.20,.34,u)),ox=-.0,oy=.05,sorri=.7*sm(.6,.8,u),est=0.,ab=.8)
    s.l=[s.l[0],((0,2.55,4.75),(4.6*L,2.7*L,1.2*L),.2,0),((0,1.0,5.0),(2.6*L,.9*L,.4*L),.2,0),s.l[2]];s.p=dict(flash=.2*pul(T,CAI,9) if T>CAI else 0);return s
def e2(t,d,T):   # isso tudo?! e relaxa
    u=t/d;k=sm(0,.25,t);c=mira((-40+80*u,-1480,2780+330*u,0,0,5-8*u,1080+160*u),(-.12,1.38,4.4));s=qua(t,d,T,c,c,.25,trem=.12);velha(s,T,'sonia',(.14,1.52,4.40-.35*u),mau=1.,boca=fal(T,'s5'),est=k,sorri=.75,ab=.75,gira=5*math.sin(T*1.5),oy=.05,fil='#ff9a4a');s.l=[s.l[0],((0,2.55,4.75),(4.6,2.7,1.2),.2,0),((-.6,.9,3.2),(1.6,.75,.4),.1,0),s.l[2]];o=np.array([c[0],-c[1],c[2]])/1000;maos(s,T,o,0,((-.17,-.20+.05*math.sin(T*3),.42),(.18,-.22,.42)),fe=.06,ab=1.,pol=.0,di=((.05,.95,.25),(-.05,.95,.25)),up=((0,.25,-.95),(0,.25,-.95)),trem=1.2);return s
def s1(t,d,T):   # pula em cima com a estaca
    u=min(1,t/.17);c=(0,-1480+60*u,2900-160*u,0,3-10*u,10*math.sin(t*30)*(1-.4*u),900);s=qua(t,d,T,c,c,.3,trem=1.1);o=np.array([.0,1.50+.02*math.sin(t*40),4.0-.62*u-.10*sm(.2,d,t)]);velha(s,T,'sonia',o,mau=1.,grito=.9,ab=1.05,treme=1.4,est=0.,me=(-430,60),md=(430,40),gira=8*math.sin(t*26),fil='#ff6a3a');s.l=[((.1,1.0,2.85),(.42,.18,.09),.05,0),((0,2.55,4.75),(3.8,2.1,.95),.2,0),((-.9,2.,2.8),(.7,.85,1.3),.1,0)];q=u*1.0+.6*sm(.25,d-.12,t);z0=np.array([.52,1.12,3.32]);z1=np.array([-.04,1.40,2.86]);p=z0+(z1-z0)*min(1.12,.35+.55*q);dv=(z1-z0)/np.linalg.norm(z1-z0);s.d.append(tubo3(suave([p-dv*.80,p-dv*.45,p-dv*.16,p],30),np.array([*np.linspace(.034,.031,18),*np.linspace(.030,.001,12)]),EST_,18,2.));s.d+=[tubo3([p-dv*.72,p-dv*.60],[.038,.038],LAT,18)]
    s.p=dict(cromo=.8*(1-.5*u),flash=.65*pul(t,0,15),fade=sm(d-.10,d-.01,t));return s
EST_=ph('estaca','worn_planks',c=(1.2,.85,.55),ru=.8,nf=1.2)
def f1(t,d,T):   # de novo no caixão
    b=sum(pul(T-x,0,16) for x in(VOZ[K_['z8']]-.22,VOZ[K_['z8']]-.05) if T>x);s=caixao(t,d,T,(0,1000,-620,0,-74,6,780),(0,990,-640,0,-78,-4,760),trem=.5*b);y=-.625+.012*b;fresta(s,.10+.5*b,T);s.d+=tampa((0,y,0),rol=.5+1.2*b)
    for i in(-1,1): p=np.array([i*.12,y-.115-.012*math.sin(T*2),-.43+.025*i]);s.d+=bracov(p,(i*.10,.18,-.95),(i*.10,-.97,-.20),(i*.27,-1.16,-.20),1 if i>0 else -1,.12,.75,.1,(i*.05,-.05,.06))
    s.p=dict(pisca=sm(.10,.55,t));return s
CENAS=[(0,a1),(v0('z2',-1.05),a2),(v0('n1',-.30),b1),(v0('z4',-.18),b2),(v0('v3',-.12),b3),(v0('z5',-.12),b4),(v0('v4',-1.35),c1),(v0('v4',-.05),c2),(v0('z6',-.10),c3),(v0('v5',-.25),c4),(v0('z7',-.80),d1),(v0('v6',-.30),d2),(v0('n2',-.25),d3),(v0('s2',-.30),d4),(fv('s3')+.10,d5),(v0('s4',-.45),e1),(v0('v8',-.35),e2),(SUS,s1),(SUS+.95,f1)]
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
