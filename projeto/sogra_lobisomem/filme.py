"""filme.py — "Tem alguma coisa comendo as estrelas": tudo pelos olhos do Caio, no espaço. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/caminho/do/projeto/';sys.path[:0]=[_B+'k36',_B+'k29',_B+'k32'];os.environ['S2']='1'
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
from lugar36 import *
FPS=60;VELS=dict(v=1.04,n=1.08,l=1.10,u=1.05,b=1.0);K='k36/';CAIO=13;RWD,RHT=810,1440
W_=json.load(open(B+K+'w.json'));0
SEQ=[('l1_1',.55),('v1_2',.10),('u1_1',.15),('n1_1',.45),('l2_0',.30),('v5_1',.12),('u4_2',.15),('b1_1',.75),('v2_1',.45),('l3_2',.12),('n2_1',.70),('n3_1',.25),('l4_1',.40),('v3_2',.55),('u2_1',.15),('l5_1',3.6),('l6_1',2.5),('v4_0',.12),('u3_1',.12)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
SUS=round(fv('l5')+.34,3);FIM=fv('u3')+2.05
# ---------------- texturas do céu
def _nuv():
    p=B+'k31/terra/nuv.png'
    if not os.path.exists(p): a=cv2.imread(B+'k31/terra/clouds.png',-1)[...,3].astype(np.float32);cv2.imwrite(p,np.repeat(np.clip(a*1.25,0,255).astype(np.uint8)[...,None],3,2))
_nuv();LUA=tuple(C3.tex(p,2048) for p in('ph/tx/moon_01_d.jpg','k36/t/preto.png','k36/t/preto.png'));TER=tuple(C3.tex(f'k31/terra/{n}',4096) for n in('earth-blue-marble.jpg','earth-night.jpg','nuv.png'));VIA=C3.tex('k31/terra/night-sky.png',4096)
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
def b7(t,d,T):   # vai com jeito
    s=b3(t+1.,d+1.2,T);return s
def b8(t,d,T):   # depois ele solta
    u=t/d;c=mira((0,-1380,-330,0,0,6-8*u,1180+140*u),(-.80,1.38,1.1));s=sal(t,d,T,c,c);p_(s,T,'luna',(-.88,1.45,1.15),boca=fal(T,'u4'),ox=.75-.45*sm(.6,.75,u),yaw=.12,sorri=.5,gira=-4+6*u,ab=.72,me=(-170,560),md=(60,200) if u>.62 else (170,520),mD='aberta');s.dof=.2;s.foco=1400;return s
def b4(t,d,T): return b2(t,d,T,'z5')
# ---------------- 3. voo
# ---------------- 4. varanda e quarto
def qua(t,d,T,a,b,l=1.,fora=0.,**k):
    s=S_(T,P3(t,d,a,b,**k),'quarto',(0,1,0),0);s.si=2.6;s.disco=0.;s.seco=1.;s.via=1.;s.est=.8;s.am=(.020+.010*l,.018+.007*l,.024);s.l=[((1.75,1.12,4.9),(3.6*l,2.1*l,.95*l),.07,0),((0,2.55,2.2),(2.5*l,1.45*l,.62*l),.25,0),(nor3((-.35,.75,-.8)),(.40,.58,1.05),.04,1)];s.fill=(.10+.07*l,.09+.05*l,.12);s.ex=1.25;s.fog=.004;MA[BRI].em=6*l+.05;MA[ABA].em=1.5*l+.02;MA[BRI3].em=4*l+.05;C3.pronto()
    for x0,x1,ph_ in((-1.35,-.55,0),(.55,1.35,2)): s.d.append(cortina(x0,x1,.03,2.5,.16,T,-.34,REN,ph_))
    s.pl=[lua((-.55,.55,-1.),.13)]
    return s


# ================= A SOGRA LOBISOMEM
def p_(s,T,fn,o,fil='#8fb8ff',**k): s.ator(fn,o,T,fil=fil,**k);return s
OLH=mat('olhod',c=(1.,.72,.10),em=7.,tipo=2)
# --- varanda
def por(t,d,T,a,b,ab_=100,l=1.,**k):
    s=S_(T,P3(t,d,a,b,**k),'porta',(0,1,0),0);s.si=0;s.disco=0;s.seco=1.;s.via=1.;s.est=1.;s.am=(.022,.028,.050);s.l=[((0,2.35,1.1),(4.2*l,2.35*l,1.05*l),.15,0),((-.98,1.85,-.45),(1.5,.80,.34),.08,0),((.98,1.85,-.45),(1.5,.80,.34),.08,0),(nor3((.45,.75,-.8)),(.30,.44,.85),.03,1)];s.fill=(.09,.10,.15);s.ex=1.15;s.fog=.006;MA[HAL].em=2.6;C3.pronto();s.d+=folha(ab_);return s
def garra_(s,T,u,b=False,E=(0,1.60,-1.15),n=(0,0,1),x=0.):
    """mão peluda tapando a câmera (u=1) e saindo (u=0); n = de onde ela vem"""
    n=np.array(n,float);n/=np.linalg.norm(n);E=np.array(E);r=np.cross((0,1,0),n);k=1-u;p=E+n*(.150+.62*k)+np.array([0,-.10-.50*k**1.3,0])+r*(.02+.16*k+x);di=np.array([0,1.,0])*(1-.3*k)-n*(.26-.5*k)-r*.06;om=E+n*1.75+r*.45+np.array([0,-.42,0]);s.d+=bracop(p,tuple(di),tuple(n+np.array([0,.15,0])),tuple(om),-1,(.10,.12,.12,.16),.95,.9,(0,-.10,0),1.45,b)
def a1(t,d,T):   # a mão peluda solta o rosto; a sogra cheira
    u=t/d;q=1-sm(.12,.62,t);c=mira((16*math.sin(t*9),-1600,-1150,0,0,6*math.sin(t*7)*(1-u)+2,860+190*u),(0,1.47,.2));s=por(t,d,T,c,c,trem=.10+.6*q);z=.05-.50*sm(.25,.95,u);p_(s,T,'lupe',(.02+.05*math.sin(T*2.1),1.62-.02*u,z),boca=fal(T,'l1'),cheira=1.*(t<1.4 or u>.86),gira=-7+13*sm(.1,.8,u)+3*math.sin(T*3.),oy=-.1,ox=.1*math.sin(T*3),sorri=.35,ab=1.05,olho=.25,me=(-330,470),mE='garra',md=(9999,0),fil='#ffb060');garra_(s,T,q+.012*math.sin(T*2.6)*(1-q));s.dof=.12;s.foco=900;s.p=dict(luz=1.-.45*q);return s
def a2(t,d,T):   # aguento o quê?
    u=t/d;c=mira((30*math.sin(t*19),-1600,-1150-40*u,0,0,-9+4*math.sin(t*15),1250+260*u),(.0,1.60,.0));s=por(t,d,T,c,c,trem=.35);p_(s,T,'lupe',(.0,1.63,-.42),sorri=.9,boca=.25+.1*math.sin(T*9),gira=9+3*math.sin(T*5),ab=1.15,olho=.5,me=(-330,300),mE='garra',md=(330,330),mD='garra',fil='#ffb060')
    for i in(-1,1): s.d+=bracov((i*.17+.006*math.sin(T*31),1.33+.05*sm(0,.3,t),-.72),(i*.10,.80,.45),(0,.30,-.95),(i*.34,1.12,-1.28),1 if i>0 else -1,.12,.85,.2,(i*.05,-.06,0))
    return s
def a3(t,d,T):   # Luna na varanda
    u=t/d;c=mira((-90,-1600,-1200,0,0,6-9*u,1080+150*u),(.70,1.45,-.35));s=por(t,d,T,c,c);p_(s,T,'luna',(.62,1.53,-.42),boca=fal(T,'u1'),ox=-.35+.7*sm(.55,.75,u),oy=.0,sorri=.5,gira=-5+4*math.sin(T*2),yaw=-.10,me=(-240,470),mE='aberta');s.dof=.3;s.foco=1000;return s
# --- jantar
E1=(0.,-1330.,-330.)
def sal(t,d,T,a,b,l=1.,lu=1.,**k):
    dv=nor3((-1.,.35,.95));s=S_(T,P3(t,d,a,b,**k),'sala',(0,1,0),0);s.si=2.6;s.disco=0;s.seco=1.;s.via=1.;s.est=1.;s.am=(.012+.010*l,.014+.007*l,.026);s.l=[((0,2.20,1.75),(3.6*l+.001,2.05*l,.92*l),.18,0),((0,1.18,1.55),(1.10*l,.55*l,.18*l),.06,0),(dv,(.55*lu,.95*lu,2.1*lu),.02,1),((.9,1.9,-.9),(1.05*l+.02,.80*l+.05,.70*l+.10),.2,0)];s.fill=(.05+.07*l,.05+.06*l,.08+.04*l);s.pl=[lua(dv,.13)];s.ex=1.18;s.fog=.004;MA[BRI3].em=4*l+.02;MA[LAV_].em=9*l+.02;C3.pronto();s.d+=[(roda(v,0,1.,(0,0,0)),m) for v,m in PORTA_];return s
PORTA_=[(roda(v,90,1.,(2.33,0,.60)),m) for v,m in folha(0)]
def fam(s,T,ks='lbu',**k):
    if 'b' in ks: p_(s,T,'bruno',(0,1.72,3.62),**{**dict(faca=1.,ab=.75),**k.get('b',{})})
    if 'l' in ks: p_(s,T,'lupe',(.98,1.52,2.15),**{**dict(ox=-.4,yaw=-.10,sorri=.4),**k.get('l',{})})
    if 'u' in ks: p_(s,T,'luna',(-.95,1.46,2.05),**{**dict(ox=.4,yaw=.10,sorri=.3),**k.get('u',{})})
def b1(t,d,T):   # a mesa inteira
    u=t/d;q=sm(0,.5,u);c=mira((-40+80*u,-1650+320*q,-560+230*q,0,0,5-7*u,860+150*u),(0,1.10,2.3));s=sal(t,d,T,c,c);fam(s,T);return s
def b2(t,d,T):   # menos pra mim
    u=t/d;q=sm(.0,.45,u);c=mira((0,-1400,-300,0,0,-4+7*u,820+260*u),(.35,.85,1.4),(0,.77,.62),q);s=sal(t,d,T,c,c)
    for i in(-1,1): s.d+=bracov((i*(.25-.05*q),.835+.05*(1-q),.56),(i*-.12,-.05,1.),(0,1,.08),(i*.36,1.02,-.32),1 if i>0 else -1,.10+.35*sm(.6,.9,u),.5,.3,(i*.06,.02,0))
    fam(s,T,'lbu');return s
def b3(t,d,T):   # tá durinho
    u=t/d;ap=.5+.5*math.sin(T*8);c=mira((-60,-1380,-330,0,0,-7+9*u,820+120*u),(.55,1.28,.80));s=sal(t,d,T,c,c,trem=.06);p_(s,T,'lupe',(.86,1.54,1.05),boca=fal(T,'l2'),ox=-.35,oy=.45-.45*sm(.4,.6,u),yaw=-.1,sorri=.6,gira=-6+5*math.sin(T*2.6),ab=1.,olho=.25,me=(9999,0),md=(240,760),fil='#ffb060')
    j=np.array([-.02,1.10+.012*ap,.60]);s.d+=bracov(j,(-.62,.18,.72),(.1,.96,-.2),(.42,.96,-.30),1,.55,.3,.6,(.08,-.03,0));m=np.array([.20,1.115+.010*ap,.30]);s.d+=bracop(m+(.015,.05,.03),(-.75,-.42,-.45),(.12,.80,-.55),(.69,1.20,1.02),-1,(.55+.10*ap,)*4,.5,.6,(.05,.05,0),1.2);return s
def b4(t,d,T):   # põe na boca: o osso escorrega pela mesa
    u=t/d;V=v0('b1');q=sm(V+.62,V+1.1,T);c=mira((0,-1360,-330,0,0,4-6*u,840+170*u),(0,1.45,2.7),(0,.98,1.1),q);s=sal(t,d,T,c,c,trem=.1+.9*pul(T,V+1.1,6));fam(s,T,'lu');p_(s,T,'bruno',(0,1.62-.05*q,2.75),boca=fal(T,'b1'),ab=.8,oy=.1,gira=3*math.sin(T*2),md=(130,640+60*q),mD='garra');z=2.35-1.65*(1-(1-q)**2.2);s.d+=move(OSSO,(.02,.86,z),yaw=70*(1-q)+14+4*math.sin(T*2)*(1-q),e=1.2);return s
def b5(t,d,T):   # isso tudo não cabe
    u=t/d;c=mira((20*math.sin(t*13),-1380,-330,0,0,-6+8*u,900+120*u),(0,1.12,1.2));s=sal(t,d,T,c,c,trem=.25);fam(s,T,'bu');s.d+=move(OSSO,(.0,1.125+.012*math.sin(T*9),.42),yaw=6*math.sin(T*5),rol=5*math.sin(T*7),e=1.25)
    for i in(-1,1): s.d+=bracov((i*.275,1.085+.012*math.sin(T*9),.375),(i*-.35,.55,.75),(i*.75,.25,-.60),(i*.40,.92,-.34),1 if i>0 else -1,.62,.35,.75,(i*.08,-.05,0))
    return s
def b6(t,d,T):   # cabe
    u=t/d;G=ww('l3','luna');q=sm(G-.15,G+.2,T);c=mira((0,-1380,-330,0,0,7-9*u,1180+120*u),(.84,1.40,1.1),(-.80,1.36,1.1),q*(1-sm(G+1.1,G+1.5,T)));s=sal(t,d,T,c,c);p_(s,T,'lupe',(.92,1.52,1.15),boca=fal(T,'l3'),sorri=.8,ox=-.3,gira=-6+7*math.sin(T*3.2),ab=.85,md=(170,260),mD='aberta',fil='#ffb060');p_(s,T,'luna',(-.88,1.44,1.15),ox=.45-.9*sm(G+.5,G+.8,T),oy=.25,sorri=.5,gira=-8*q,ab=.7,me=(-60,190),mE='aberta');return s
# --- corredor
def cor_(t,d,T,a,b,l=1.,zl=2.,**k):
    s=S_(T,P3(t,d,a,b,**k),'corr',(0,1,0),0);s.si=0;s.disco=0;s.seco=1.;s.via=0;s.est=0;s.am=(.018,.014,.022);s.l=[((-.55,1.98,zl),(1.05*l,.58*l,.22*l),.05,0),((.55,1.98,zl+2.1),(1.05*l,.58*l,.22*l),.05,0),((0,1.9,-.75),(.35,.60,1.3),.2,0),((0,2.25,5.7),(.9*l,.50*l,.22*l),.08,0)];s.fill=(.055,.045,.065);s.ex=1.35;s.fog=.010;MA[LAV_].em=9.;C3.pronto();return s
def c1(t,d,T):   # os ex
    u=t/d;z=.0+3.5*u**.95;y=1.58+.028*abs(math.sin(t*5.4));c=mira((50*math.sin(t*5.4/2),-y*1000,z*1000,0,0,2.2*math.sin(t*2.7),820+60*u),(-.85+1.7*sm(.38,.62,u),1.56,z+.95+.25*math.sin(u*9)));s=cor_(t,d,T,c,c,zl=z+.7);return s
def c2(t,d,T):   # a última moldura
    u=t/d;q=sm(0,.9,u);z=3.6+1.75*q;c=mira((0,-1580+100*q,z*1000,0,0,5*math.sin(u*3),850+500*q),(0,1.58,6.4),(0,1.40,6.4),q);s=cor_(t,d,T,c,c,zl=4.,trem=.05+.1*u);s.l[3]=((.10,2.0,6.0),(.75,.45,.20),.06,0)
    if u>.35: k=sm(.35,.6,u);s.d+=bracov((.215,1.10-.12*(1-k),z+.60+.10*k),(-.35,.55,.75),(.3,.75,-.55),(.42,1.12,z-.15),-1,(.1,.65,.7,.75),.2,.6,(.06,-.05,0))
    return s
def c3(t,d,T):   # não demora
    u=t/d;q=sm(0,.20,u);a=math.radians(180*(1-q));c=mira((0,-1580,5200,0,0,10*(1-q)*math.sin(q*3),820+520*sm(.25,1,u)),(math.sin(a)*2.,1.5,5.2-math.cos(a)*4.));s=cor_(t,d,T,c,c,.8,zl=1.2,trem=.35*(1-q)+.05);s.l[2]=((0,2.1,-1.6),(1.9,1.1,.5),.2,0);p_(s,T,'lupe',(.0,1.52,-.35),boca=fal(T,'l4'),sorri=.6,olho=.8,ab=1.1,gira=8*math.sin(T*4),me=(-330,250+30*math.sin(T*8)),mE='aberta',fil='#ffb060');return s
# --- a traição
def d1(t,d,T):   # vai me comer
    u=t/d;c=mira((-250+30*math.sin(t*14),-1560,-150,0,0,5*math.sin(t*5),1130+150*u),(1.55,1.50,.62));s=sal(t,d,T,c,c,.55,trem=.35);p_(s,T,'luna',(1.42,1.50,.62),ox=-.2,sorri=.15,gira=-4,ab=.9)
    for i in(-1,1): s.d+=bracov(np.array([.42,1.30+.03*math.sin(T*11+i),.12])+np.array([-.30,0,.92])*i*-.15,(.62,.78,.22),(-.75,.45,-.25),(-.05,1.12,-.05-i*.28),-1 if i>0 else 1,.10,.9,.2,(0,-.07,0))
    return s
def d2(t,d,T):   # os olhos amarelos
    u=t/d;q=sm(.45,.72,u);c=mira((-250,-1540,-150,0,0,-5+9*u,1250+480*u),(1.55,1.47,.62));s=sal(t,d,T,c,c,.55*(1-.45*q),trem=.05);p_(s,T,'luna',(1.42-.06*u,1.50,.62),boca=fal(T,'u2'),ox=-.1,oy=.05,olho=float(q),sorri=.2+.7*q,gira=-7+8*u,ab=.85+.2*q,md=(230,560),mD='garra' if q>.5 else 'solta',fil='#ffd070');s.dof=.2;s.foco=1850;return s
def esc_(t,d,T,c,l=1.,**k): s=sal(t,d,T,c,c,0.,lu=1.5*l,**k);s.am=(.010,.013,.026);s.l[3]=((-.7,1.7,.3),(.16*l,.26*l,.50*l),.12,0);s.fill=(.020,.028,.055);s.ex=1.45;s.fog=.012;return s
GT=v0('l5')-1.75
def e1(t,d,T):   # escuro; a gota
    q=sm(GT+.35,d+T-t,T);k=t<.28;c=mira((0,-1520,-250,0,0,6*math.sin(t*1.3),900),(.02,1.05,.30),(0,2.7,.85),q);s=esc_(t,d,T,c,.75+.5*sm(.5,1.5,t),trem=.08+.3*pul(T,GT,6));m=np.array([.03,1.17,.16])+np.array([math.sin(T*33),math.cos(T*29),0])*.0022;s.d+=bracov(m,(-.10,.10,1.),(0,-1.,.12),(.36,1.06,-.42),-1,(.14,.10,.12,.18),.55,.3,(.05,-.05,0))
    y=1.17+.03;h=max(0.,GT-T);yy=y+4.9*h*h*1.2
    if T<GT: s.d.append((roda(ESF,0,(.011,.017+.02*min(1,h*3),.011),(.02,yy,.255)),PRC)) if yy<2.6 else 0
    else: f=min(1,(T-GT)*7);s.d.append((roda(ESF,0,(.012+.020*f,.006,.012+.022*f),(.02,y-.012,.255)),PRC));[s.d.append((roda(ESF[::2],0,.004,(.02+.11*math.cos(i*1.05)*(T-GT)*4,y+.9*(T-GT)-7*(T-GT)**2,.255+.11*math.sin(i*1.05)*(T-GT)*4)),PRC)) for i in range(6) if T-GT<.25]
    s.p=dict(flash=.0,luz=1.-.85*(k and math.sin(t*70)>0));return s
def teto(T,D,dy=0.,pit=62.,E=(0,1.52,-.25)):
    a=math.radians(pit);return np.array(E)+np.array([0,math.sin(a),math.cos(a)])*D+np.array([0,math.cos(a),-math.sin(a)])*dy
def e2(t,d,T):   # ela está no teto
    u=t/d;q=sm(.0,.75,u);o=teto(T,1.02-.16*u,-.12);c=mira((12*math.sin(t*2),-1520,-250,0,0,-5+9*u,740+190*u),tuple(teto(T,1.0,.02)));s=esc_(t,d,T,c,.35+.9*q,trem=.05+.12*u);p_(s,T,'loba',tuple(o),abre=.10+.30*fal(T,'l5'),gira=6*math.sin(T*1.4),rol=180+6*math.sin(T*.9),me=(-470,120),md=(470,120),baba=.6+.5*u);s.l.insert(0,((.25,1.75,.05),(.17*q+.03,.22*q+.035,.40*q+.05),.08,0));s.l=s.l[:4];return s
def s1(t,d,T):
    u=min(1,t/.22);o=teto(T,1.02-.42*u-.14*sm(.25,d,t),.16+.03*math.sin(t*37));c=mira((0,-1520,-250-40*u,0,0,12*math.sin(t*31)*(1-.4*u),880),tuple(teto(T,1.3,.02)));s=esc_(t,d,T,c,1.2,trem=1.2);p_(s,T,'loba',tuple(o),abre=.45+.55*u,treme=1.6,me=(-470,160),md=(470,150),gira=9*math.sin(t*24),fil='#ff6a3a');s.l=[((.05,1.50,-.20),(.80,.60,.45),.05,0),((-.8,2.0,.2),(.6,1.1,2.2),.1,0),((.9,1.8,.2),(1.5,.45,.2),.1,0)];s.p=dict(cromo=.9*(1-.4*u),flash=.6*pul(t,0,15),fade=sm(d-.12,d-.01,t));return s
# --- passou no teste
_cf=np.random.default_rng(4).random((60,6))
def confete(T,a):
    R={ROS:[],LAT:[],PRC:[],AZM:[]}
    for i,q in enumerate(_cf):
        h=T-a-q[0]*.5
        if h<0: continue
        y=1.0+3.2*h*(1-.5*q[1])-1.6*h*h;y=max(.80,min(2.8,y)) if h<1 else max(.80,2.3-.42*(h-1)*(1+q[2])-.3*q[1]);x=(q[3]-.5)*2.4+.08*math.sin(T*4+i);z=.55+1.7*q[4];R[(ROS,LAT,PRC,AZM)[i%4]].append(roda(quad((-.013,-.007,0),(.026,0,0),(0,.014,0),ROS,so=True),T*200+i*40,1.,(x,y,z),T*260+i*70))
    return [(np.concatenate([v,v[:,::-1]*np.float32([1,1,1,-1,-1,-1,1,1])]),m) for m,l in R.items() if l for v in(np.concatenate(l),)]
def palma(T,k=0.): a=.5+.5*math.sin(T*17+k);return dict(me=(-46-60*a,470),md=(46+60*a,470),mE='aberta',mD='aberta')
def f1(t,d,T):   # passou!
    u=t/d;c=mira((0,-1330+15*math.sin(t*3),-330,0,0,-5+8*u,760+150*u),(0,1.35,1.6));s=sal(t,d,T,c,c,1.1,trem=.1);p_(s,T,'bruno',(.05,1.78,2.9),sorri=.7,ab=.9,gira=4*math.sin(T*6),me=(-90-80*abs(math.sin(T*8)),560),md=(90+80*abs(math.sin(T*8)),560),mE='aberta',mD='aberta');p_(s,T,'luna',(-.90,1.50,1.60),sorri=.9,ox=.3,gira=6*math.sin(T*5),**palma(T,1.));p_(s,T,'lupe',(.92,1.56,1.50),boca=fal(T,'l6'),sorri=.9,ox=-.2,ab=1.05,gira=-4+6*math.sin(T*5.4),fil='#ffb060',**palma(T));s.d+=confete(T,T-t+.25);s.p=dict(pisca=sm(.05,.75,t),fade=1-sm(0,.25,t));return s
def f2(t,d,T):   # estou inteiro
    u=t/d;c=mira((0,-1330,-330,0,0,4-5*u,900+80*u),(0,1.02,.5),(0,1.22,1.6),sm(.45,.85,u));s=sal(t,d,T,c,c,1.1,trem=.12)
    for i in(-1,1): s.d+=bracov((i*.15,1.08+.03*math.sin(T*3+i),.22),(i*.06,.80,.55),(0,.45*math.cos(t*4),.85 if t<.7 else -.85),(i*.36,.98,-.36),(1 if i>0 else -1)*(1 if t>=.7 else -1),.10+.35*(.5+.5*math.sin(t*9)),.6,.3,(i*.05,-.05,0))
    fam(s,T,'lbu',b=dict(faca=0,sorri=.5),l=dict(sorri=.8),u=dict(sorri=.7));s.d+=confete(T,T-t-1.6);return s
def f3(t,d,T):   # falta a vovó
    u=t/d;c=mira((0,-1340,-330,0,0,-5+8*u,1100+260*u),(-.80,1.42,1.1));s=sal(t,d,T,c,c,1.);p_(s,T,'luna',(-.88,1.50,1.15),boca=fal(T,'u3'),ox=.3+.5*sm(.75,.9,u),sorri=.6,gira=5-9*u,ab=.9,olho=.8*sm(.55,.75,u),me=(-120,520),md=(200,330),mD='aberta',fil='#ffd070');s.dof=.2;s.foco=1350;return s
BAT=[fv('u3')+.22+.23*i for i in range(3)];ABR=fv('u3')+1.10
def f4(t,d,T):   # três pancadas e a vovó
    k=T-ABR;b=sum(pul(T,x,16) for x in BAT if T>x);q=sm(0,.24,t);c=mira((-330,-1420,60,0,0,6*math.sin(t*5),900+240*sm(.2,.9,t)),(-.4,1.4,1.),(2.3,1.40,.60),q);s=sal(t,d,T,c,c,1.-.75*sm(0,.1,k),trem=.5*b+1.2*pul(k,0,5));s.d=s.d[2:];g=sm(0,.10,k);s.d+=[(roda(v,90,1.,(2.33+.012*b*math.sin(T*90),0,.60)),m) for v,m in folha(105*g+2.*b)]
    if k>0:
        for z in(-.075,.075): s.d.append((roda(ESF,0,(.02,.030,.036),(2.95-.5*sm(0,.5,k),1.95,.60+z)),OLH))
        garra_(s,T,sm(.16,.62,k),True,(-.33,1.42,.06),(2.63,.12,.54))
    s.l[3]=((-.25,1.75,-.25),(.62,.56,.54),.1,0)
    s.p=dict(luz=1.-.6*sm(.45,.70,k),fade=sm(FIM-.10,FIM-.01,T));return s
CENAS=[(0,a1),(v0('v1',-.12),a2),(v0('u1',-.14),a3),(v0('n1',-.35),b1),(ww('n1','menos')-.12,b2),(v0('l2',-.35),b3),(v0('v5',-.10),b7),(v0('u4',-.12),b8),(v0('b1',-.50),b4),(v0('v2',-.15),b5),(v0('l3',-.12),b6),(v0('n2',-.45),c1),(v0('n3',-.18),c2),(v0('l4',-.42),c3),(v0('v3',-.35),d1),(v0('u2',-.12),d2),(fv('u2')+.35,e1),(v0('l5',-.55),e2),(SUS,s1),(SUS+.95,f1),(v0('v4',-.10),f2),(v0('u3',-.10),f3),(fv('u3')+.10,f4)]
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
