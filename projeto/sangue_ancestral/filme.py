"""filme.py — "Tem alguma coisa comendo as estrelas": tudo pelos olhos do Caio, no espaço. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/caminho/do/projeto/nv/';sys.path[:0]=[_B+'k37',_B+'k29',_B+'k32'];os.environ['S2']='1'
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
from lugar36 import *
FPS=60;VELS=dict(n=1.0,h=1.0,p=1.0);K='k37/';CAIO=13;RWD,RHT=810,1440
W_=json.load(open(B+K+'w.json'));0
SEQ=[('n1_0',.25),('h1_0',3.6),('n2_1',2.3),('n3_1',1.3),('n4_1',2.7),('p1_1',5.2),('n5_0',1.5)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
SUS=round(fv('h1')+1.15,3);FIM=fv('n5')+.75;EXP=round(ww('n1','eu')+.05,3)
# ---------------- texturas do céu
def _nuv():
    p=B+'k31/terra/nuv.png'
    if not os.path.exists(p): a=cv2.imread(B+'k31/terra/clouds.png',-1)[...,3].astype(np.float32);cv2.imwrite(p,np.repeat(np.clip(a*1.25,0,255).astype(np.uint8)[...,None],3,2))
_nuv();LUA=tuple(C3.tex(p,2048) for p in('ph/tx/moon_01_d.jpg','k37/t/preto.png','k37/t/preto.png'));TER=tuple(C3.tex(f'k31/terra/{n}',4096) for n in('earth-blue-marble.jpg','earth-night.jpg','nuv.png'));VIA=C3.tex('k31/terra/night-sky.png',4096)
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
    i=cena(T);a,fn=CENAS[i];b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;t=T-a;M.T=T;s=fn(t,b-a,T);_S[0]=s;prepara(s) if s.gente else None;C3.usa(s.set)
    O,Z=C3.quadro(s.cm,T,s.l,s.d,s.am,s.fog,s.raio,1.,w,h,k,zera or t<1/FPS-1e-6,s.sol,s.si,s.disco,s.pl,s.via*.9,s.est,s.vr,s.seco,VIA);return acaba(O,Z,s,t,b-a,T,k)
def acaba(O,Z,s,t,d,T,k):
    O=np.maximum(cv2.resize(O,(W,H),interpolation=cv2.INTER_CUBIC),0);Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST);O+=.45*(O-cv2.GaussianBlur(O,(0,0),1.));O=np.maximum(O,0)
    for c in sorted(s.gente,key=lambda c:-c['z']): O=compoe(O,Z.copy() if Z.base is not None else Z,s,c,T)
    if 'antes' in s.p: O=s.p['antes'](O,Z,T,t)
    if s.dof>0:
        f0=s.foco or float(np.median(Z[800:1120,430:650]));co=np.clip(np.abs(1/np.maximum(Z,100)-1/f0)*f0*s.dof*.40-.13,0,1);co=cv2.GaussianBlur(cv2.resize(co,(270,480),interpolation=cv2.INTER_AREA),(0,0),2.2)
        if co.max()>.05: p=cv2.resize(np.minimum(O,6),(W//2,H//2),interpolation=cv2.INTER_AREA);p=cv2.blur(cv2.blur(p,(9,9)),(7,7));co=cv2.resize(co,(W,H))[...,None];O=O*(1-co)+cv2.resize(p,(W,H))*co
    cm=s.cm;q=_ant.get('c')
    if q is not None and _ant['T']<T<_ant['T']+1.6/FPS and t>1/FPS*.5:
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

def p_(s,T,fn,o,fil='#8fb8ff',**k): s.ator(fn,o,T,fil=fil,**k);return s
def cen(t,d,T,c,set_,l,am,fill,ex=1.2,fog=.005,pl=(),via=0.,est=0.,trem=0.,c2=None):
    s=S_(T,P3(t,d,c,c2 or c,trem=trem),set_,(0,1,0),0);s.si=0;s.disco=0;s.seco=1.;s.via=via;s.est=est;s.am=am;s.l=l[:4];s.fill=fill;s.ex=ex;s.fog=fog;s.pl=list(pl);return s
# ---------------- 1. a taça
def sala_(t,d,T,c,br=0.,l=1.,**k):
    """salão; br = clarão branco vindo da taça"""
    MA[LAV_].em=9.;MA[VIB].em=.75*l+1.8*br;MA[VIR].em=.6*l+1.5*br;s=cen(t,d,T,c,'salao',[((0,4.3,3.2),(5.2*l,2.9*l,1.25*l),.35,0),((0,1.5,TZ),(5.5*br+.10,6.2*br+.13,7.5*br+.22),.06,0),(nor3((.15,.55,1.)),(.35,.60,1.35),.05,1),((1.2,2.2,-1.2),(1.5*l,1.0*l,.75*l),.25,0)],(.016,.018,.034),(.10,.09,.13),1.2,.010,**k);C3.pronto();return s
GT1=1.55   # a gota cai
def raios(p,f,T):
    """feixes de luz saindo de um ponto do mundo"""
    def g(O,Z,T_,t):
        x,y,z=_S[0].cm.p((p[0]*1000,-p[1]*1000,p[2]*1000));w,h=W//4,H//4
        if z<50 or f<=0: return O
        X=_rx[::4,::4]-x;Y=_ry[::4,::4]-y;a=np.arctan2(Y,X);R=np.hypot(X,Y);k=.5+.5*np.sin(a*7+T*1.1)*np.sin(a*12-T*1.7+1);k=k**2.2+.6*np.maximum(0,np.sin(a*5-T*.8))**9;e=1000/z*300;G=np.exp(-R/(e*2.6))*k*.55+np.exp(-(R/(e*.55))**2)*1.1+.20*np.exp(-R/(e*3.5));return O+cv2.resize((G*f).astype(np.float32),(W,H))[...,None]*np.float32([1.25,1.05,.95])
    return g
_S=[None]
_pt=None
def a1(t,d,T):   # a gota branca cai na taça
    u=t/d;q=sm(GT1,GT1+.5,T);c=mira((-150+260*u,-1720+130*u,1600-700+90*u,0,0,-8+13*u,1000+260*u),(0,1.38,TZ),(0,1.24,TZ),sm(.3,.7,u));s=sala_(t,d,T,c,.03+.24*q,trem=.05+.5*pul(T,GT1,6));s.l[3]=((-1.1,2.1,.4),(.75,.55,.50),.2,0);s.l[1]=((0,1.30,TZ),(.02+.16*q,.02+.18*q,.03+.22*q),.06,0);s.d+=correntes(-1,T)
    y0=1.62;h=T-.75;y=y0 if h<0 else y0-1.15*h*h*.42;yl=1.135;q>.01 and s.d.append((roda(lat([(0,0),(.004,.012+.068*q),(.004,0)],20),0,1.,(0,yl+.035+.07*q+.004*math.sin(T*22)*q,TZ)),SGB))
    global _pt
    m=np.array([.045,1.70,TZ+.02])+np.array([math.sin(T*29),math.cos(T*23),0])*.0012;ma=lambda m:braco_a(m,(-.62,-.70,.05),(-.5,.45,-.74),(.62,1.52,TZ-.62),1,(.02,.55,.75,.85),.15,.55,(.04,.05,0),1.)
    if _pt is None: V=np.concatenate([v.reshape(-1,v.shape[-1])[:,:3] for v,_ in ma(np.array([.045,1.70,TZ+.02]))]);V=V[np.linalg.norm(V-[.045,1.70,TZ+.02],axis=1)<.30];_pt=V[V[:,1].argmin()]
    s.d+=ma(m+np.array([0,1.63,TZ])-_pt)
    if T<GT1+.02: f=max(.35,min(1,T/.5));s.d.append((roda(ESF,0,(.0095*f,.0125*f+(.012*max(0,h)),.0095*f),(0,y,TZ)),SGB))
    if T>GT1:
        for i in range(12): a=i*.5236;k=T-GT1;s.d.append((roda(ESF[::2],0,.0048,(.16*k*math.cos(a)*1.3,1.14+1.15*k*(1+.2*(i%3))-3.4*k*k,TZ+.16*k*math.sin(a)*1.3)),SGB)) if k<.55 else 0
    s.dof=.35;s.foco=900;s.p=dict(antes=raios((0,1.23,TZ),.45*float(q),T));return s
def a2(t,d,T):   # o rosto dele iluminado de branco
    u=t/d;b=.35+.9*sm(.2,1,u)+.12*math.sin(T*31)*u;c=mira((-360+120*u,-1500,-60+130*u,0,0,-6+10*u,1450+300*u),(.05,1.50,2.55));s=sala_(t,d,T,c,.62*b,trem=.08+.35*u);s.d+=correntes(-1,T)
    p_(s,T,'adrian',(.05,1.60,2.55),medo=.35+.6*u,oy=.7-.5*sm(.4,.6,u),ab=1.,gira=-3+5*u,me=(-230,560),md=(110,470),mE='aberta',mD='aberta',fil='#dff0ff',treme=.4*u);s.dof=.15;s.foco=2400;s.d.append((roda(lat([(0,0),(.05,.10),(.06,0)],20),0,1.,(0,1.21,TZ)),SGB));s.p=dict(antes=raios((0,1.24,TZ),.30+.55*u,T));return s
def a3(t,d,T):   # as correntes arrebentam, o salão recua
    k=T-EXP;b=.9 if k<0 else .50+3.0*pul(T,EXP,2.6)+.25*math.sin(T*24);q=sm(0,.35,k);c=mira((-60+90*t/d,-1900-500*q,350-1250*q-250*t/d,0,0,5-8*t/d,1080-60*q),(0,1.35,3.),(0,1.62,3.6),q);s=sala_(t,d,T,c,b,1.-.35*q,trem=.15+1.7*pul(T,EXP,2.4));s.d+=correntes(k,T);s.d.append((roda(ESF,0,.05+.10*pul(T,EXP,4)+.012*math.sin(T*30),(0,1.24,TZ)),SGB))
    if k>0:   # coluna de luz e fagulhas
        r=np.random.default_rng(2).random((46,4));s.d+=[(roda(ESF[::2],0,.018*(1-min(1,k/2.6))+.004,(math.cos(x*6.28)*(.4+2.8*y)*(1-math.exp(-k*1.6)),1.2+(3.*z-.4)*(1-math.exp(-k*2))-.35*k*k,TZ+math.sin(x*6.28)*(.4+2.4*y)*(1-math.exp(-k*1.6)))),SGB) for x,y,z,w in r]
    p_(s,T,'adrian',(-.75-.25*q,1.60,2.6+.2*q),medo=1.,gira=-8*q,me=(-250,300),md=(130,330),mE='aberta',mD='aberta',fil='#e8f4ff',ab=1.1,treme=.6);p_(s,T,'diretor',(.95+.2*q,1.76,3.6),susto=float(q),boca=.3*q,me=(-240,480-60*q),fil='#dff0ff')
    for i,(x,z) in enumerate(((-2.2,5.2),(2.45,5.4),(-1.35,6.6),(.25,7.0),(1.5,6.8))): p_(s,T,'aluno',(x*(1+.12*q),1.60+.02*(i%2),z+.7*q),i=i,susto=float(q),fil='#cfe4ff')
    s.p=dict(antes=raios((0,1.26,TZ),(.7 if k<0 else .38+1.6*pul(T,EXP,2.4)),T),flash=.85*pul(T,EXP,7) if k>0 else 0,cromo=.6*pul(T,EXP,5) if k>0 else 0);return s
# ---------------- 2. o homem na janela
def qua_(t,d,T,c,l=1.,lu=1.,**k):
    MA[ABA].em=2.6*l+.01;MA[JAP].ru=.3;dv=nor3((-.30,.42,1.));s=cen(t,d,T,c,'qadr',[((1.45,1.12,2.45),(2.3*l+.001,1.25*l,.50*l),.12,0),(dv,(.75*lu,1.15*lu,2.3*lu),.02,1),((-.5,2.0,-.6),(.55*l+.05*lu,.42*l+.08*lu,.40*l+.16*lu),.25,0)],(.008+.010*l,.011+.008*l,.022),(.03+.05*l,.04+.035*l,.08),1.25,.005,[lua((-.16,.36,1.),.12)],.7,.8,**k);s.si=1.15;s.sol=nor3((.3,.3,-1.));C3.pronto();return s
def b1(t,d,T):   # Adrian no quarto; atrás, dois olhos se acendem
    u=t/d;q=sm(.40,.62,u);c=mira((180-260*u,-1570,-1000+260*u,0,0,4-7*u,1330+210*u),(.02,1.53,1.6));s=qua_(t,d,T,c,.9,trem=.04+.1*q);p_(s,T,'adrian',(-.38,1.58,1.15),ox=-.5+.9*sm(.62,.74,u),oy=.45-.4*sm(.62,.74,u),gira=4-5*u,medo=.7*sm(.68,.8,u),yaw=.10*sm(.66,.78,u),fil='#ffc080');p_(s,T,'homem',(.40,1.86,3.95),ab=.25+.8*float(q),brilho=.2+.9*float(q),sorri=.2,esc=.98,fil='#8fb4ff');s.dof=.12;s.foco=2100;return s
def b2(t,d,T):   # finalmente encontramos você
    u=t/d;c=mira((-110+120*u,-1540,1050+330*u,0,0,-5+7*u,1500+420*u),(.33,1.72,3.7));s=qua_(t,d,T,c,.55,1.3,trem=.06);p_(s,T,'homem',(.38,1.86,3.72),boca=fal(T,'h1'),sorri=.55,ab=.85,gira=-6+5*u,ox=-.1,me=(-250,330),md=(255,520),brilho=1.,fil='#9cc0ff');s.dof=.14;s.foco=2500;return s
def b3(t,d,T):   # a luz falha; quando volta, ele está dentro
    k=T-SUS;ap=k<0;pis=(math.sin(t*61)>-.1 and t<.45);l=(.9 if pis else 0.) if ap else 1.;c=mira((60*math.sin(t*3),-1600,-900+(0 if ap else 420*sm(0,.16,k)),0,0,-4+(9*math.sin(k*31)*pul(T,SUS,5) if not ap else 0),1040),(.0,1.62,1.5));s=qua_(t,d,T,c,l,1. if pis else .45,trem=.1 if ap else 1.3*pul(T,SUS,3))
    if ap: p_(s,T,'adrian',(-.30,1.58,1.15),medo=.9,ox=.5*math.sin(t*9),me=(-190,520),md=(180,500),mE='aberta',mD='aberta',ab=1.1,treme=.3)
    else: p_(s,T,'adrian',(-.50-.08*sm(0,.2,k),1.57,1.05),medo=1.,ox=.9,yaw=.2,gira=-9,ab=1.2,me=(-230,300),md=(150,300),mE='aberta',mD='aberta',treme=1.);p_(s,T,'homem',(.22-.10*sm(0,.25,k),1.82-.08*sm(0,.25,k),1.02-.55*sm(0,.22,k)),boca=1.*sm(0,.1,k),sorri=.9,ab=1.05,brilho=1.3,me=(-330,220),md=(330,190),gira=5+4*math.sin(k*23)*pul(T,SUS,3),ox=-.4,fil='#ff6a50')
    s.p=dict(luz=1. if (pis or not ap) else (.30 if t>.62 else .12),flash=.35*pul(T,SUS,14) if not ap else 0,cromo=.8*pul(T,SUS,4) if not ap else 0);return s
def b4(t,d,T):   # a mãe mostra as presas
    G=ww('n2','era');q=sm(G-.25,G+.25,T);u=t/d;c=mira((260-160*u,-1500,-700+330*u,0,0,6-10*u,1230+480*q),(.02,1.45,1.3));s=qua_(t,d,T,c,.75-.3*float(q),1.1,trem=.05+.25*pul(T,G,3)*(T>G));p_(s,T,'mae',(.02,1.56,1.25),olho=float(q),boca=.25*float(q),ox=.35*(1-q),oy=.35*(1-q),gira=9-13*u,yaw=.12*(1-q),ab=.55+.45*float(q),me=(-240,620-330*q),md=(235,650-330*q),mE='garra' if q>.5 else 'solta',mD='garra' if q>.5 else 'solta',fil='#ffcf60');s.l.append(((-.1,1.35,.55),(.40*float(q),.28*float(q),.08*float(q)),.1,0));s.p=dict(flash=.18*pul(T,G,8) if T>G else 0);s.dof=.12;s.foco=2000;return s
# ---------------- 3. a cidade e a Academia
def vale_(t,d,T,c,**k):
    dv=nor3((.10,.24,1.));s=cen(t,d,T,c,'vale',[(nor3((-.55,.65,-.55)),(.20,.28,.56),.03,1),(nor3((.35,.30,.9)),(.85,1.05,1.9),.05,1)],(.007,.010,.024),(.1,.12,.2),1.35,.0009,[lua(dv,.20)],.55,.7,**k);s.sol=nor3((-.6,.3,-1.));s.si=1.15;MA[JAV].em=3.4;C3.pronto();return s
def b_(T,n,o,esp,v,s0=1):
    r=np.random.default_rng(s0).random((n,6));R=[]
    for q in r: k=T*v*(.8+.5*q[3]);R+=morcego((o[0]+(q[0]-.5)*esp[0]+4*math.sin(k*.2+q[4]*6),o[1]+(q[1]-.5)*esp[1]+2*math.sin(k*.35+q[5]*6),o[2]+(q[2]-.5)*esp[2]+k),(q[4]-.5)*50+15*math.sin(T+q[0]*9),T*(9+4*q[5])+q[0]*6,.8+.7*q[3])
    return R
def c1(t,d,T):   # voo rasante sobre o rio até o castelo
    u=sm(-.15,1.1,t/d);x=lambda z:-9*math.sin(z*.022);z=6+105*u;c=mira((x(z)*1000,-(7+13*u)*1000,z*1000,0,0,9*math.cos(z*.045)*(1-u*.4),900+180*u),(x(z+45)*.6,9+20*u,z+60),(0,62,CZ),sm(.15,.75,t/d));s=vale_(t,d,T,c);s.d+=b_(T,16,(x(z),18+20*u,z+62),(50,22,60),7);return s
def c2(t,d,T):   # o castelo de perto, a criatura passa na frente
    u=t/d;c=mira(((-26+30*u)*1000,-(52+10*u)*1000,(CZ-104+14*u)*1000,0,0,-7+9*u,1000+120*u),(0,70+8*u,CZ));s=vale_(t,d,T,c,trem=.05);C=np.array([-26+30*u,52+10*u,CZ-104+14*u]);k=sm(-.05,.95,u);r=np.random.default_rng(3).random((9,5))
    for q in r: D=48+14*q[0];a=(q[1]-.5)*26+10*(u-.5)*(1+q[2]);s.d+=morcego(C+np.array([.10*D+a,.24*D+(q[3]-.5)*15+1.2*math.sin(T*2+q[4]*6),D]),18+30*(q[2]-.5),T*(10+5*q[4])+q[1]*6,1.0+.5*q[4],24)
    s.d+=morcego(C+np.array([2.2-10+20*k,5.3-1.2*k+.7*math.sin(k*5),22]),28,T*12,1.15,30);return s
# ---------------- 4. o retrato
def esc__(t,d,T,c,l=1.,**k): MA[CHB].em=8.;MA[LAV_].em=8.;s=cen(t,d,T,c,'escr',[((-1.25,1.30,.05),(.75*l,1.35*l,3.1*l),.10,0),((1.8,1.75,2.3),(.65*l,1.2*l,2.9*l),.10,0),((.4,2.7,-.9),(1.7*l,1.1*l,.62*l),.25,0)],(.014,.017,.030),(.07,.075,.12),1.25,.006,**k);C3.pronto();return s
FL=ww('n4','atrás')-.10
def d1(t,d,T):   # Adrian com o retrato na mão
    u=t/d;c=mira((-300+230*u,-1500,-900+230*u,0,0,-5+8*u,1420+260*u),(.06,1.38,1.2));s=esc__(t,d,T,c,trem=.04);p_(s,T,'diretor',(.62,1.64,1.95),oy=.2,ox=-.5,boca=0,fil='#7fb4ff');p_(s,T,'adrian',(-.02,1.58,1.15),oy=.9-.5*sm(.6,.8,u),ox=.1,medo=.25+.6*sm(.35,.6,u),ab=.95,gira=-4+3*u,me=(-105,560),md=(105,560),fil='#8cc4ff');s.d+=foto((-.02,1.10+.008*math.sin(T*2),.98),6*math.sin(T*1.1),-24,2*math.sin(T*1.7),1.);s.dof=.10;s.foco=2000;return s
def d2(t,d,T):   # o rosto do pai; vira o verso
    u=t/d;q=sm(FL,FL+.42,T);w=sm(FL+.3,d+T-t,T);c=mira((-40+60*u,-1400,-560+70*w,0,0,4-7*u,1330+230*u),(0,1.36,.1));s=esc__(t,d,T,c,.9,trem=.07);s.l[2]=((-.25,1.75,-.75),(1.05,.72,.42),.15,0);p=(0,1.36+.004*math.sin(T*2),.10);s.d+=foto(p,180*q+4*math.sin(T*1.3),3,2*math.sin(T*1.7),1.45);o=.150*abs(math.cos(math.pi*q))+.006
    s.d+=braco_a((o+.022,1.175,.075),(-.40,.86,.12),(.62,.18,-.75),(.62,.62,-.40),1,(.35,.42,.48,.55),.10,.25,(.05,-.04,0),1.12);s.dof=.10;s.foco=680;return s
# ---------------- 5. o sino e a voz
SIN=[fv('n4')+1.55+.75*i for i in range(3)]
def e1(t,d,T):   # o sino toca sozinho
    u=t/d;a=30*math.sin((T-SIN[0])*math.pi/.75)*min(1,.35+t*.9);c=mira((-900+500*u,-1350-250*u,-3300+350*u,0,0,-8+11*u,1180+160*u),(0,2.75,1.1));s=cen(t,d,T,c,'campan',[((-1.6,.9,-1.7),(1.6,.85,.32),.2,0),(nor3((.25,.40,1.)),(1.0,1.4,2.6),.03,1),((1.8,3.,-1.8),(.35,.55,1.2),.2,0)],(.016,.022,.045),(.08,.09,.15),1.3,.004,[lua((.10,.30,1.),.17)],.8,1.,trem=.06+.7*sum(pul(T,x,7) for x in SIN if T>x));s.d+=sino_(a)+b_(T,9,(0,4,16),(22,8,8),3,5);return s
VP=v0('p1');APG=[VP-1.15+.16*i for i in range(6)]
def corr_(t,d,T,c,ac=None,lu=1.,**k):
    """ac(z) = quanto cada par de velas está aceso"""
    ac=ac or (lambda z:0.);tot=[(z,ac(z)) for z in sorted({z for z,_ in VELC})];s=cen(t,d,T,c,'corrg',[],(.008,.010,.020),(.05,.055,.10),1.45,.010,**k);viva=[(z,a) for z,a in tot if a>.03][:2]
    s.l=[((0,1.95,z),(.62*a,.36*a,.16*a),.3,0) for z,a in viva]+[((0,2.6,10.6),(.8*lu,1.5*lu,3.6*lu),.25,0),((.5,1.9,-2.2),(.16*lu,.24*lu,.50*lu),.2,0)];MA[LAV_].em=9.;C3.pronto()
    for z,sd in VELC: s.d+=chama(z,sd,dict(tot)[z],T)
    s.d+=portaz(0);return s
def e2(t,d,T):   # as velas se apagam uma a uma atrás dele
    u=t/d;ac=lambda z:1-sm(APG[5-VI[z]],APG[5-VI[z]]+.12,T);c=mira((120-200*u,-1520,-2500+260*u,0,0,-3+6*u,950+170*u),(0,1.55,1.5));s=corr_(t,d,T,c,ac,.35+.65*sm(APG[2],APG[5],T),trem=.05+.15*u);p_(s,T,'adrian',(-.28,1.58,-.35),medo=.5+.5*u,ox=.8*math.sin(t*2.2),gira=-4+5*u,me=(-190,560),md=(170,540),mE='aberta',mD='aberta',ab=1.05,fil='#9ac0ff')
    if T>APG[3]: a=sm(APG[3],APG[5]+.3,T);p_(s,T,'pai',(.30,1.88,7.4-.9*float(a)),ab=.4+.6*float(a),brilho=.3+.8*float(a),fil='#a8d0ff')
    s.dof=.08;s.foco=2300;return s
VI={z:i for i,z in enumerate(sorted({z for z,_ in VELC}))}
G2=ww('p1','não')
def e3(t,d,T):   # o pai mais perto a cada palavra
    u=t/d;c=mira((-170+150*u,-1500,1300+700*u,0,0,5-8*u,930+230*u),(.08,1.62,5.));s=corr_(t,d,T,c,None,1.2,trem=.07+.12*u);s.l[1:1]=[((-.6,2.1,3.1),(.35,.55,1.15),.2,0)];p_(s,T,'pai',(.08,1.80,5.1-1.1*u),boca=fal(T,'p1'),ab=.85,gira=-5+4*u+2*math.sin(T*1.3),sorri=0,ox=0,me=(-260,700-260*sm(.3,.8,u)),md=(260,760),mE='garra',brilho=1.1,fil='#a8d0ff');s.dof=.08;s.foco=3000;return s
G3=ww('p1','ela')
def e4(t,d,T):   # Adrian ouve
    u=t/d;c=mira((160-120*u,-1530,-1900+200*u,0,0,-5+8*u,1350+280*u),(-.04,1.56,.0));s=corr_(t,d,T,c,None,1.,trem=.06+.1*u);s.l[1:1]=[((.8,1.9,-1.4),(.55,.80,1.5),.15,0)];p_(s,T,'adrian',(-.05,1.58,.0),medo=.9,ab=1.1,ox=.15,gira=3-6*u,me=(-190,620),md=(120,360),mD='aberta',treme=.35,fil='#a8d0ff');p_(s,T,'pai',(.42,1.86,3.2-.9*u),ab=.7,boca=fal(T,'p1'),brilho=1.1,fil='#a8d0ff');s.dof=.16;s.foco=1900;return s
def e5(t,d,T):   # a porta do fundo se abre; dois olhos
    u=t/d;q=sm(.02,.50,u);o=sm(.50,.60,u);c=mira((-120+120*u,-1480,(6.6+3.3*sm(0,1,u))*1000,0,0,-5+6*u,900+150*u),(0,1.55,13.));s=corr_(t,d,T,c,None,1.,trem=.06+.5*pul(t,0,4)+.25*float(o));s.l=[((0,2.9,9.8),(.55,.95,2.2),.25,0),((-1.,1.5,8.2),(.35,.50,1.0),.2,0),((0,1.75,13.0),(1.5*float(o),.07*float(o),.05*float(o)),.1,0)];s.d=[x for x in s.d][:-4]+portaz(-58*float(q));bl=1. if (t%2.3)>.12 else .1
    if o>.02:
        for x in(-.115,.115): s.d.append((roda(ESF,0,(.075,.055*float(o)*bl,.02),(x,1.74+.01*math.sin(T*2),13.35-.35*u),rol=18*(1 if x>0 else -1)),OLV))
    s.p=dict(fade=1. if T>FIM-.42 else 0.);return s
CENAS=[(0,a1),(ww('n1','nunca',-.10),a2),(EXP-.55,a3),(fv('n1')+1.15,b1),(v0('h1',-.25),b2),(fv('h1')+.12,b3),(v0('n2',-.45),b4),(v0('n3',-.55),c1),(ww('n3','onde')+.10,c2),(v0('n4',-1.35),d1),(ww('n4','pai',-.12),d2),(SIN[0]-.35,e1),(VP-1.55,e2),(VP-.10,e3),(G3-.10,e4),(fv('p1')+.10,e5)]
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
