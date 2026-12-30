"""filme.py — "Fui jantar na casa dela e quase não saí": o vampiro, a caçadora e o amanhecer. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/caminho/do/projeto/nv/';sys.path[:0]=[_B+'k52',_B+'k29',_B+'k32'];os.environ['S2']='1'
import random
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
import gente3d as G3
from lugar52 import *
import cine as CI
FPS=60;VELS=dict(x=1.,n=1.,v=1.,h=1.,c=1.);K='k52/';CAIO=13;RWD=int(os.environ.get('RW','1080'));RHT=RWD*16//9
W_=json.load(open(B+K+'w.json'));0
SEQ=[('c1_9',.12),('x1_0',.25),('n1_0',.35),('x2_1',.38),('v1_0',.40),('c2_9',3.45),('v2_1',.80),('v3_0',.60),('v4_2',1.75),('c3_9',.60),('v5_1',.35),('v6_2',.80),('x3_2',.72),('x4_2',2.35),('c4_9',.40)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
FIM=round(fv('c4')+.45,3)
# ---------------- texturas do céu
def _nuv():
    p=B+'k31/terra/nuv.png'
    if not os.path.exists(p): a=cv2.imread(B+'k31/terra/clouds.png',-1)[...,3].astype(np.float32);cv2.imwrite(p,np.repeat(np.clip(a*1.25,0,255).astype(np.uint8)[...,None],3,2))
_nuv();LUA=tuple(C3.tex(p,2048) for p in('ph/tx/moon_01_d.jpg','k46/t/preto.png','k46/t/preto.png'));VIA=C3.tex('k31/terra/night-sky.png',2048)
def buraco(d,r,forca=1.,borda=.72,s=0.,cor=(0,0,0)): return pla(4,(d[0]*3000,d[1]*3000,d[2]*3000),r,k=(forca,borda,s),cor=cor)
# ---------------- quadro
class S_:
    def __init__(s,T,cm,set_='vazio',sol=(-.5,.6,-.5),f=4.2): s.T=T;s.cm=cm;s.set=set_;s.sol=sol;s.l=[(sol,(f,f*.93,f*.82),.02,1)] if f else [];s.d=[];s.pl=[];s.am=(.020,.026,.045);s.ex=.95;s.dof=0.;s.foco=None;s.via=1.;s.est=1.;s.vr=base_(70,-28,40);s.si=1.;s.disco=1.;s.fog=0.;s.raio=1.;s.seco=0.;s.cap=0.;s.p={};s.cards=[];s.vol=[];s.pt={};s.gente=[];s.ag=dict(agua=0,amb=(0,0,0));s.fill=(.10,.12,.17);s.cone=((0,0,1),20.,8.)
    def ator(s,fn,o,t,esc=1.,rol=0.,flip=False,so=False,fill=None,yaw=None,fil='#7fd0ff',**kw): s.gente.append(dict(fn=fn,o=np.array(o,float),t=t,esc=esc,rol=rol,lan=None,flip=flip,so=so,fill=fill,bol=0,yaw=yaw,fil=fil,kw=kw));return s
    def g3(s,quem,o,T,rumo=0.,longe_=.45,**kw):
        cam=np.array(s.cm.o)*[.001,-.001,.001];D,pt=G3.ator(quem,o,T,rumo,cam=cam,**kw);s.pt[quem[0]]=pt
        if np.linalg.norm(cam-pt['olhos'])>longe_: s.d+=D
        return pt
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
import gc
def quadro(T,k=0,zera=False,w=RWD,h=RHT):
    gc.collect()
    i=cena(T);a,fn=CENAS[i];b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;t=T-a;M.T=T;s=fn(t,b-a,T);s.cm_t0=a;prepara(s) if s.gente else None;C3.usa(s.set)
    C3.env(s.p['env'](T) if 'env' in s.p else None)
    O,Z=C3.quadro(s.cm,T,s.l,s.d,s.am,s.fog,s.raio,1.,w,h,k,zera or t<1/FPS-1e-6,s.sol,s.si,s.disco,s.pl,s.via*.9,s.est,s.vr,s.seco,VIA);O=np.nan_to_num(O,nan=0.,posinf=16.,neginf=0.);return acaba(O,Z,s,t,b-a,T,k)
def acaba(O,Z,s,t,d,T,k):
    O=np.maximum(cv2.resize(O,(W,H),interpolation=cv2.INTER_CUBIC),0);Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST).copy();O+=.40*(O-cv2.GaussianBlur(O,(0,0),1.));O=np.maximum(O,0)
    O=s.p['ceuf'](O,Z,s.cm,T) if 'ceuf' in s.p else ceu_sol(O,Z,s.cm,T,s.p['ceu'],s.p.get('noite',0.))
    if s.gente:   # sombra de contato e reflexo planar no chão
        m,F=CI.piso(s.cm,Z,s.p.get('y0',0.));m=m*(0 if s.p.get('semchao') else 1)
        if m.sum()>400:
            som=np.zeros((H//2,W//2),np.float32)
            for c in s.gente:
                if c.get('voa'): continue
                a=np.linspace(0,6.28,20);r=.36*c['esc'];X,Y,z_=CI.pj(s.cm,np.stack([c['o'][0]+r*1.2*np.cos(a),np.zeros(20),c['o'][2]+r*np.sin(a)],1))
                if z_.min()>.3 and np.abs(X).max()<4000 and np.abs(Y).max()<6000: cv2.fillPoly(som,[np.int32(np.stack([X/2,Y/2],1))],1.)
            som=cv2.GaussianBlur(som,(0,0),14);O*=(1-.62*cv2.resize(som*m,(W,H)))[...,None];R=np.zeros((H,W,4),np.float32)
            for c in sorted([c for c in s.gente if not c.get('voa')],key=lambda c:-c['z']): R=compoe(R,Z,s,c,T,True)
            R=cv2.resize(R,(W//2,H//2),interpolation=cv2.INTER_AREA)
            if R[...,3].max()>.02: g=s.p.get('esp',1.);R=CI.ondula(R,T,1. if s.set=='cidade' else .22);q=np.clip(F*g*1.*m,0,1);q=cv2.GaussianBlur(q,(0,0),1.)[...,None];q=cv2.resize(np.dstack([R[...,:3]*q,R[...,3:]*q]),(W,H));O=O*(1-.80*q[...,3:])+q[...,:3]
    for c in sorted(s.gente,key=lambda c:-c['z']): O=compoe(O,Z.copy() if Z.base is not None else Z,s,c,T)
    if s.vol: O=CI.volume(O,Z,s.cm,s.vol,T,s.p.get('neb',.05),k)
    if 'antes' in s.p: O=s.p['antes'](O,Z,T,t)
    if s.dof>0 and s.pt and s.foco is None:   # foco em quem está mais perto do meio do quadro
        q=[(abs(x-540)+.4*abs(y-900),z) for x,y,z in (pj1(s.cm,p['olhos']) for p in s.pt.values()) if z>.2 and -100<x<1180 and -100<y<2000]
        if q: s.foco=min(q)[1]*1000
    if s.dof>0:
        f0=s.foco or float(np.median(Z[800:1120,430:650]));co=np.clip(np.abs(1/np.maximum(Z,100)-1/f0)*f0*s.dof*.40-.10,0,1);co=cv2.GaussianBlur(cv2.resize(co,(270,480),interpolation=cv2.INTER_AREA),(0,0),2.2)
        if co.max()>.05: p=cv2.resize(np.minimum(O,9),(W//2,H//2),interpolation=cv2.INTER_AREA);p=cv2.filter2D(p,-1,_BK);co=cv2.resize(co,(W,H))[...,None];O=O*(1-co)+cv2.resize(p,(W,H))*co
    cm=s.cm;q=_ant.get('c')
    if q is not None and _ant['T']<T<_ant['T']+.03 and t>1/FPS*.5:
        z0=float(np.median(np.minimum(Z[::40,::40],3e4)));Pw=np.stack([(_gx-540)*z0/cm.f,(_gy-960)*z0/cm.f,np.full_like(_gx,z0)],-1)@cm.R+cm.o;v=(Pw-q.o)@q.R.T;v2=np.maximum(v[...,2],200);dx=np.clip((540+q.f*v[...,0]/v2-_gx)*.45,-160,160);dy=np.clip((960+q.f*v[...,1]/v2-_gy)*.45,-160,160);mv=float(np.hypot(dx,dy).max())
        if mv>1.6:
            dx,dy=[cv2.resize(e.astype(np.float32),(W,H)) for e in(dx,dy)];R=O.copy();n=min(9,3+int(mv/6))
            for j in range(1,n): u=j/(n-1);R+=cv2.remap(O,_rx+dx*u,_ry+dy*u,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            O=R/n
    _ant.update(c=cm,T=T)
    if 'rosto' in s.p: O=s.p['rosto'](O)
    O=CI.brilho(O);return CI.cor(O,s.ex*s.p.get('luz',1.),k,s.p.get('flash',0.),max(0.,s.p.get('fade',0.)),s.p.get('cromo',0.),s.p.get('quente',0.))
_BK=np.zeros((15,15),np.float32);cv2.circle(_BK,(7,7),7,1,-1);_BK/=_BK.sum()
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
class Tm(S_): pass
def rel(s,o,p):
    """ponto 3D visto pela câmera, trazido para o plano do cartão"""
    ex,ey=_base(s,dict(yaw=None,flip=False,rol=0));o=np.array(o,float);p=np.array(p,float);c=np.array(s.cm.o,float)*[.001,-.001,.001];n=np.cross(ex,ey);v=p-c;h=float(v@n);k=float((o-c)@n)/h if abs(h)>.05 else 1.;k=min(1.9,max(.5,k));d=(c+v*k-o)*1000;return float(d@ex),float(d@ey)
def mundo(s,o,q,esc=1.):
    ex,ey=_base(s,dict(yaw=None,flip=False,rol=0));return np.array(o,float)+(ex*q[0]+ey*q[1])*esc/1000
def camp(T,p,al,ro=0.,f=900,trem=0.,mao=1.): c=mira((p[0]*1000,-p[1]*1000,p[2]*1000,0,0,float(ro),float(f)),al);return P3(T%977,1e9,c,c,mao=mao,trem=trem)
mx=lambda a,b,u:np.array(a,float)*(1-u)+np.array(b,float)*u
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
# ================= LUZ E EFEITOS NOVOS
SOLQ=np.array((-.80,.20,-.56));SOLS=np.array((.10,.30,.95));SOLS=SOLS/np.linalg.norm(SOLS);SOLQ=SOLQ/np.linalg.norm(SOLQ)
_nub=CI._nz(1024,21,8)
def ceu_sol(O,Z,cm,T,sol,noite=0.):
    """amanhecer: laranja no horizonte, rosa, azul em cima, nuvem acesa por baixo e o disco do sol"""
    m=(Z>9e5).astype(np.float32)
    if m.max()<1: return O
    R,_=CI.eixos(cm);X=(_rx[::4,::4]-540)/cm.f;Y=-(_ry[::4,::4]-960)/cm.f;d=np.stack([R[0,k]*X+R[1,k]*Y+R[2,k] for k in range(3)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);y=d[...,1:2];mu=np.clip((d@np.float32(sol))[...,None],0,1);F=np.float32
    C_=F([.62,.30,.16])*np.clip(y*1.5+.25,0,1)+F([.42,.36,.86])*np.exp(-((y-.16)/.17)**2)*.75+F([.16,.52,1.25])*np.exp(-np.maximum(y,0)*7.5)*(.55+.65*mu**3)
    q=1/np.maximum(np.abs(y[...,0])+.10,.06);u,v=d[...,0]*q*150+T*5,d[...,2]*q*150;g=lambda a,b,s:cv2.remap(_nub,((a*s)%1023).astype(np.float32),((b*s)%1023).astype(np.float32),cv2.INTER_LINEAR);n=g(u,v,1.)*.65+g(u+300,v+90+T*4,2.6)*.35;n=np.clip((n-.50)/.32,0,1)[...,None]*np.clip(y*6,0,1);C_=C_*(1-.75*n)+n*(F([.30,.42,1.05])*(.55+.9*mu**4)+F([.30,.22,.26]))*.85
    C_=C_*(1-.94*noite)+noite*(F([.085,.036,.020])*np.clip(.9-y*1.2,.25,1)+F([.10,.085,.13])*np.exp(-np.maximum(y,0)*9)*.9);C_=C_+(F([.35,.80,1.5])*mu**60*1.3+F([2.2,4.2,6.])*np.clip((mu-.9992)*4000,0,1)+F([.08,.22,.5])*mu**8*.8)*(1-noite);C_=cv2.resize(C_.astype(np.float32),(W,H));return O*(1-m[...,None])+C_*m[...,None]
def fumaca(O,cm,Z,T,p,n=26,alt=1.3,r=.10,cor=(.05,.045,.05),f=1.,vel=(0,0,0),dur=1.6,s=0,luz=1.):
    """fumaça que sobe em rolos do ponto p (ou de vários)"""
    P0=np.atleast_2d(np.array(p,float));Lm=np.zeros((H//4,W//4),np.float32)
    for i in range(n):
        a=_FP[(i+s)%46];u=(T/dur+a[0]+i*.137)%1;q=P0[i%len(P0)]+np.array([(a[1]-.5)*.16+math.sin(T*2.2+a[2]*6+u*4)*.10*u,alt*u*(.6+.6*a[3]),(a[4]-.5)*.16])+np.array(vel,float)*u;x,y,w=cm.p((q[0]*1000,-q[1]*1000,q[2]*1000))[:3]
        if w<250: continue
        R=min(150,max(1.5,cm.f*r*(.45+1.7*u)/(w/1000)/4));X,Y=x/4,y/4;x0,x1,y0,y1=int(max(0,X-2.4*R)),int(min(W//4,X+2.4*R+1)),int(max(0,Y-2.4*R)),int(min(H//4,Y+2.4*R+1))
        if x1<=x0 or y1<=y0 or Z[int(min(H-1,max(0,y))),int(min(W-1,max(0,x)))]<w-250: continue
        yy,xx=np.mgrid[y0:y1,x0:x1];Lm[y0:y1,x0:x1]+=np.exp(-((xx-X)**2+(yy-Y)**2)/(R*R)*1.6)*.42*min(1,u*7)*(1-u)**1.3
    if Lm.max()<.01: return O
    yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32);nz=cv2.remap(CI.NZ,(xx*.9)%256,(yy*.8+T*70)%256,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);A=(1-np.exp(-Lm*f*(.25+1.9*nz**1.6)))*.88;A=cv2.resize(A,(W,H))[...,None];return O*(1-A)+A*np.float32(cor)*luz
BR=np.float32([[1.5,1.35,1.1],[1.2,1.05,.85],[.7,.6,.45],[.3,.25,.2]])
def anda(T,pts):
    """posição ao longo de pontos (tempo, (x,y,z)) com começo e fim macios"""
    if T<=pts[0][0]: return np.array(pts[0][1],float)
    for (a,p),(b,q) in zip(pts,pts[1:]):
        if T<=b: return mx(p,q,sm(a,b,T))
    return np.array(pts[-1][1],float)
def lampejo(O,cm,p,I,cor=(1.6,1.3,1.),r=.03):
    if I<=0: return O
    return O+cv2.resize(CI.bolas(cm,None,[p,p],[r,r*5],np.float32([np.float32(cor)*3,cor]),np.array([2.4,.7])*I),(W,H))
def longe(s,o,m=.75): return float(np.linalg.norm(np.array(s.cm.o)*[.001,-.001,.001]-np.array(o)))>m and pj1(s.cm,o)[2]>.5
pj1=lambda cm,p:[float(q[0]) for q in CI.pj(cm,np.array([p],float))]
LJV=CI.LJ
def arde(O,Z,s,T,q='v',f=1.,vel=(0,.5,0),n=70,cab=False,r=.105):
    """fogo colado no corpo: ombros, braços, tronco e pernas"""
    p=s.pt[q];K=['omE','omD','peito','quadril','joE','joD','coE','coD','peE','peD']+(['topo','topo'] if cab else []);z=np.array(s.cm.o)*[.001,-.001,.001]-p['peito'];z/=np.linalg.norm(z);S1=CI.fogo(s.cm,None,T,[p[k]+z*.06 for k in K],vel,n//5,.62,r,CI.LJ,f*.42,chao=False);S1=cv2.resize(S1,(W,H));return O*(1-.72*np.clip(S1.max(2,keepdims=True)*1.3,0,1))+S1*np.float32([.62,.88,1.12])
def loc(o,rumo,p,alt=1.72):
    """ponto do mundo em mm a partir dos olhos, no corpo do ator (x tela de frente, y para baixo, z frente)"""
    a=math.radians(rumo);v=np.array(p,float)-np.array(o,float);return ((v[0]*math.cos(a)+v[2]*math.sin(a))*1000,-v[1]*1000,(v[0]*math.sin(a)-v[2]*math.cos(a))*1000+20)
def cpos(s,k=1.,q=None):
    c=np.array(s.cm.o)*[.001,-.001,.001];return c if q is None else c*k+np.array(q,float)*(1-k)
def grava(O,cm,T,T0,c,f=1.):
    """parede invisível: anéis vermelhos no vão da porta, saindo da mão"""
    G=np.zeros((H//2,W//2,3),np.float32);a=np.linspace(0,6.283,60)
    for k in range(5):
        u=((T-T0)*1.05+k*.2)%1.
        if T-T0<u/1.05: continue
        r=.03+.62*u;P=np.stack([np.clip(c[0]+r*np.cos(a),-.5,.5),np.clip(c[1]+r*np.sin(a),.05,2.15),np.full(60,c[2])],1);x,y,z=CI.pj(cm,P)
        if z.min()<.12: continue
        cv2.polylines(G,[np.int32(np.stack([x/2,y/2],1)*8)],True,[.35*(1-u)*f,.30*(1-u)*f,3.2*(1-u)*f],max(1,int(3*(1-u)+1)),cv2.LINE_AA,3)
    return O+cv2.resize(G+cv2.GaussianBlur(G,(0,0),6)*1.6+cv2.GaussianBlur(G,(0,0),22)*1.6,(W,H))
def palpebra(O,q,T):
    """pálpebras fechando em volta da visão: q 0 aberto, 1 fechado"""
    if q<=0: return O
    y=(_ry-960)/960;x=(_rx-540)/540;b=(1-q)*1.25*(1-.25*x*x);m=np.clip((b-np.abs(y))/.10+.5,0,1)[...,None];return O*m
AN=lambda v:float(np.linalg.norm(v));v3_=lambda *a:np.array(a,float)/np.linalg.norm(a)
# ================= A BRISA
_pt=np.random.default_rng(2).random((90,4))
VI=lambda *a:np.array(a,float)
SB=np.float32
_v=(np.arange(64)+.5)/64*np.pi;_u=((np.arange(128)+.5)/128-.5)*2*np.pi;_ED=np.stack([np.sin(_v)[:,None]*np.sin(_u)[None],np.cos(_v)[:,None]*np.ones(128)[None],np.sin(_v)[:,None]*np.cos(_u)[None]],-1)
def cor_brisa(d,T,sol=0.,forca=1.):
    y=d[...,1];a=np.arctan2(d[...,0],d[...,2])
    w=y*3.2+.55*np.sin(a*2.+T*.35)+.35*np.sin(a*5.-T*.5+y*4)+.22*np.sin(y*9+T*.7+np.sin(a*3)*2);c=np.stack([.5+.5*np.cos(6.283*(w*.42+q)) for q in(.02,.42,.20)],-1);C_=SB([.46,.13,.36])*c+SB([.13,.025,.085]);b=.5+.5*np.cos(6.283*w*1.7);C_*=(.62+.38*b**2)[...,None];C_*=(1-.55*np.clip(y*1.3-.1,0,1))[...,None]
    k=np.exp(-((y+.02)/.16)**2);C_+=k[...,None]*SB([.42,.20,.52])*.45
    if sol>0: C_+=sol*(np.exp(-np.maximum(y+.1,0)*4.5)[...,None]*SB([.10,.42,1.25])+np.exp(-((a-.5)/.35)**2-((y-.02)/.16)**2)[...,None]*SB([.22,.75,1.6]))
    return C_*forca
def ceu_brisa(sol=0.,forca=1.):
    """céu da viagem: faixas de cor que derretem e giram, estrelas e a claridade do sol chegando"""
    def f(O,Z,cm,T):
        m=(Z>9e5).astype(np.float32)
        if m.max()<1: return O
        R,_=CI.eixos(cm);X=(_rx[::4,::4]-540)/cm.f;Y=-(_ry[::4,::4]-960)/cm.f;d=np.stack([R[0,k]*X+R[1,k]*Y+R[2,k] for k in range(3)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);
        C_=cor_brisa(d,T,sol,1.)
        C_=cv2.resize((C_*forca).astype(np.float32),(W,H));return O*m[...,None]*.9+O*(1-m[...,None])+C_*m[...,None]
    return f
NUVQ=lambda O,Z,cm,T:ceu_sol(O,Z,cm,T,SOLS,1.)
def arde(O,Z,s,T,q='v',f=1.,vel=(0,.5,0),n=70,cab=False,r=.105):
    p=s.pt[q];z=np.array(s.cm.o)*[.001,-.001,.001]-p['peito'];z/=np.linalg.norm(z);S1=CI.fogo(s.cm,None,T,[p[k]+z*.05+VI(0,.04,0) for k in('omE','omD','omE','omD','coE','coD','topo')],vel,n//4,.60,r,CI.LJ,f*.62,chao=False);S1=cv2.resize(S1,(W,H));return O*(1-.70*np.clip(S1.max(2,keepdims=True),0,1))+S1*np.float32([.5,.8,1.15])
CORF=np.float32([[[1.6,.5,.3],[1.,.25,.15]],[[.3,.6,2.2],[.1,.25,1.4]],[[.4,1.6,2.2],[.1,.8,1.5]],[[.6,2.,.5],[.15,1.1,.2]],[[2.,.5,1.8],[1.,.15,1.]]])
def fogos(O,s,Z,T,T0,p,k,vel=6.,n=130,dur=1.5):
    c=CORF[k%5];return CI.faiscas(s.cm,Z,T,T0,p,(0,.22,-.05),n,vel,dur,np.float32([c[0]*.9,c[0]*.65,c[0]*.42,c[1]*.3]),O,k,1.8)

_cam0=cam
def cam(T,K,trem=0.,mao=1.): return _cam0(T,[(*k[:4],k[4]*1.3,k[5]) for k in K],trem,mao)
SEN=VI(0,1.27,.62);BED=VI(0,0,.55)            # olhos dele sentado / beirada da cama
CORI=SB([.8,1.1,1.5])
def vamp(s,T,o,rumo=0.,**kw):
    k=dict(ab=.56,sorri=.35);k.update(kw);k['ab']=k['ab']+.12 if k['ab']<.6 else k['ab'];return s.g3('vampiro',o,T,rumo,.28,**k)
def cor_dia(d,T):
    y=np.clip(d[...,1:2]*1.7+.12,0,1);C_=SB([.30,.95,1.75])*(1-y)**1.6+SB([1.35,.80,.34])*y**.7
    a=np.arctan2(d[...,0],d[...,2]);r=np.hypot(a-.22,d[...,1]-.42);b=.5+.5*np.sin(np.arctan2(d[...,1]-.42,a-.22)*12+T*.5);C_=C_*(1+.16*(b>.5)[...,None]*np.clip(1.4-r,0,1)[...,None])
    return C_
def ceu_dia(q=1.):
    """céu branco de calor: amarelo no horizonte, azul lavado em cima"""
    def f(O,Z,cm,T):
        m=(Z>9e5).astype(np.float32)
        if m.max()<1: return O
        R,_=CI.eixos(cm);X=(_rx[::4,::4]-540)/cm.f;Y=-(_ry[::4,::4]-960)/cm.f;d=np.stack([R[0,k]*X+R[1,k]*Y+R[2,k] for k in range(3)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);C_=cor_dia(d,T);C_=cv2.resize(C_.astype(np.float32),(W,H));return O*(1-m[...,None])+C_*q*m[...,None]
    return f
def tremor(f,T,y0=.45):
    """ar quente que treme"""
    def g(O):
        k=np.clip((_ry/H-y0)*1.6+.35,.15,1)*f;return cv2.remap(O,_rx+k*.42*(4.5*np.sin(_ry*.035-T*9)+2.5*np.sin(_ry*.083-T*15+_rx*.01)),_ry+k*2.*np.sin(_ry*.05-T*11),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return g
def suor(s,T,O,Z,f=1.,cor=(2.0,1.6,1.1)):
    """gotas que brotam e escorrem"""
    p=s.pt['v'];z=cpos(s)-p['olhos'];z/=np.linalg.norm(z);P=[];I=[];c=p['olhos'];lx=p['lado']
    for i in range(16):
        u=(T*(.45+.25*((i*7)%5)/5)+i*.37)%1.;a=((i*37)%16)/16-.5
        q=c+lx*a*.13+VI(0,.075-.19*u**1.5,0)+z*(.062-.05*abs(a)) if i<9 else p['peito']+lx*a*.26+VI(0,.16-.30*u**1.4,0)+z*.12;P.append(q);I.append(f*.75*min(1,u*6)*min(1,(1-u)*5))
    P=np.array(P);return O+cv2.resize(CI.bolas(s.cm,None,P,np.full(16,.0026),np.tile(SB(cor),(16,1)),np.array(I),None,est=None),(W,H))
LJJ=SB([[.55,1.35,2.3],[.16,.85,2.4],[.06,.45,2.1],[.04,.12,1.0]])
def jato(s,O,Z,T,I,alvo=None,P=None,alc=1.):
    """língua de fogo que sai do ventilador"""
    if I<=.02: return O
    P=VEN if P is None else P;al=s.pt['v']['olhos'] if alvo is None else np.array(alvo,float);d=(al-P)*alc;S1=0
    for k in range(3): S1=S1+CI.fogo(s.cm,None,T*1.5+k*3.1,[P+d*.05+VI(0,.05*(k-1)-.03,0)],tuple(d*(1.30+.22*k)),60,.10,.075+.028*k,LJJ,(4.6-.6*k)*I,chao=False)
    S1=cv2.resize(S1,(W,H));O=lampejo(O,s.cm,P+d*.06,.16*I,(.15,.7,1.9),.06);return O*(1-.80*np.clip(S1.max(2,keepdims=True)*1.2,0,1))+S1*SB([.55,.85,1.15])
def quar(T,K,trem=0.,T0=None,fogo=0.,ri=0.,set_='quarto',merc=1.,ven=True,cama=True,fv_=1.,eng=0.):
    """o quarto. T0 = quando as paredes vão embora"""
    voa=T0 is not None and T>T0-.5;s=S_(T,cam(T,[(*k[:4],k[4]*(1.18 if not(T0 is not None and k[0]>T0+.2) else 1.),k[5]) for k in K],trem),'vazio' if voa else set_,(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=.0;s.est=.0;u=sm(T0+.1,T0+1.2,T) if voa else 0.;ru=set_=='ruina'
    def ceu(O,Z,cm,T_): a=ceu_dia()(O,Z,cm,T_);return a if u<=0 else a*(1-u)+ceu_brisa()(O,Z,cm,T_)*u
    s.p['ceuf']=ceu;s.p['env']=lambda T_:(lambda a:a if u<=0 else a*(1-u)+cor_brisa(_ED,T_)*u)(cor_dia(_ED,T_)*(.62 if ru else .9))
    if voa: s.d+=quintal_(T0,T,cpos(s));s.d+=[(v+SB([0,-9*u*u,14*u,0,0,0,0,0]),m) for v,m in FORA] if u<.98 else []
    if u<.6: s.d+=sol6((3.6,9.5,24.),2.7,ri>.25,T) if ru else sol6((2.9+u,3.65+5*u,12.2),1.35*(1-u*.6),ri>.25,T)
    fl=1+.16*math.sin(T*23)*math.sin(T*9)
    s.am=(.115+.07*u,.105+.055*u,.115+.10*u) if not ru else (.16,.16,.19);s.l=[(nor3((.10,.62,.66)),(11.*(1-u),7.9*(1-u),4.5*(1-u)),.012,1),(nor3((-.55,.65,-.60)),(1.25*u+.02,.92*u+.02,.72*u+.02),.45,1),((-1.35,1.95,-1.5),(2.7,2.15,1.65),.30,0),((1.9,1.5,1.0),(.45,.62,.95),.30,0),(nor3((.85,.25,-.2)),(.40*u,.30*u,1.05*u),.5,1)]
    if ru: s.l[1]=(nor3((-.55,.65,-.60)),(2.6,2.05,1.55),.12,1)
    if fogo>.02: s.l.append((tuple(VEN+VI(-.35,.12,-.05)),(8.6*fogo*fl,3.2*fogo*fl,.60*fogo*fl),.10,0))
    if ven: s.d+=venti_(VEN,T*1300*fv_,-63+0*T,-10+1.5*math.sin(T*31)*fogo,2*math.sin(T*27)*(.3+fogo)+8*math.sin(T*41)*eng,1+.05*eng*math.sin(T*55))
    if not voa and not ru: s.d+=coluna(merc)
    if cama: s.d+=cama_(BED,suja=ru)
    s.fill=(.20,.17,.16);s.ex=.98;s.fog=.0024*(1-u) if not ru else .0008;s.p['quente']=.10*(1-u)
    if not voa and not ru: s.vol=[((.75,2.15,2.45),(-.10,-.62,-.80),(2.6,1.9,1.1),34)];s.p['neb']=.026
    return s
FORA=fora_()
def lamb(s,T,sol=0.,fala=0.,luzp=None,c=(0,0,0),T0=None,ond=1.,nivel=.10):
    """a lagoa da brisa; c = onde a cama está"""
    s.si=0.;s.disco=0.;s.seco=1.;s.via=.5;s.est=.6;s.p['ceuf']=ceu_brisa(sol,1.05);s.p['env']=lambda T_:cor_brisa(_ED,T_,sol,1.5);s.d+=lua5(T,(1.0,23.5,46.),6.0,fala)+cacho_(T)+lagoa_(T,c,nivel,T0,ond);G=[]
    s.d+=termo_(VI(-1.95,-.22+.05*math.sin(T*1.9),2.9+c[2]),GR(T),-8+4*math.sin(T*.7),6*math.sin(T*1.6),1.75)
    for v,m in boiando(T): s.d.append((v+SB([0,2.5,14,0,0,0,0,0]),m))
    s.am=(.060,.050,.085);s.l=[(nor3((.12,.62,.70)),(2.6,2.2,2.7),.03,1),(nor3((-.55,.70,-.62)),(1.75,1.25,1.35),.25,1),(nor3((.9,.25,-.1)),(.25,.95,1.45),.3,1),(nor3((-.9,.15,.3)),(1.35,.35,1.05),.3,1)]
    if luzp: s.l+=luzp
    s.fill=(.17,.14,.22);s.ex=1.0;s.fog=.0010;s.p['neb']=.03;return s
def ef6(s,T,extra=None,c=(0,0,0)):
    def an(O,Z,T_,t_):
        O=fumaca(O,s.cm,Z,T,[VI(-1.2,.4,22.),VI(1.2,.4,22.),VI(0,.4,21.6)],20,3.,.9,(.62,.52,.66),.7,(0,0,-1.),1.8)
        P=(_pt[:,:3]*[13,5.5,15]+np.array([.14*T,.16*T,-c[2]*0])+.25*np.sin(T*.7+_pt[:,3:4]*20)-np.array([0,0,c[2]]))%[13,5.5,15]+[-6.5,.15,-7.+c[2]];cr=SB([[1.4,1.,.3],[.4,1.3,.9],[1.2,.4,1.4]])[np.arange(90)%3];O=O+cv2.resize(CI.bolas(s.cm,Z,P,.008+.013*_pt[:,3],cr,(.12+.6*np.sin(T*1.7+_pt[:,3]*40)**2),None),(W,H));return extra(O,Z) if extra else O
    s.p['antes']=an
def trago(s,T,O,Z,f=1.):
    if 'oB' in s.pt['v']: p=s.pt['v']['oB'];O=lampejo(O,s.cm,p,.10*f*(1+.4*math.sin(T*13)),(.2,.7,1.8),.008);O=fumaca(O,s.cm,Z,T,p,18,.50,.016,(.50,.48,.52),1.0,dur=1.5)
    return O
MESA=dict(me=(-230,640,235),md=(230,640,235),mE='mesa',mD='mesa')
def bafo(T,*ts): return max([sm(a,a+.10,T)*(1-sm(a+b-.25,a+b,T)) for a,b in ts]+[0.])
# ---------------- CENAS
GR=lambda T:np.interp(T,[0,ww('c1','graus')+.4,fv('x1'),v0('x2')-.2,v0('x2')+.4,T_V,v0('v2'),v0('v4'),v0('v5'),fv('v6'),v0('x3')],[44,50,51,52.5,55,55.5,56.5,57.5,58.6,59.,60.])   # a contagem do desafio
T_V=fv('v1')+1.02                 # as paredes vão embora
T_P=v0('c2')-.62                  # a cama cai na lagoa
def QT(t,d,T):   # dia normal: fogo na cara, canta o calor
    fm=d;c=v0('c1');x=v0('x1');xs=ww('x1','sol');xq=ww('x1','quarto');xg=ww('x1','graus');xe=ww('x1','eu',k=1);qt=ww('c1','50');gr=ww('c1','graus');a=v0('n1');ve=ww('n1','ventilador');fo=ww('n1','fogo');ca=ww('n1','cara');S=SEN;ba=math.sin(T*5.2)
    K=[(0,(.30,1.42,-.55),(.02,1.22,.60),9,760,'l'),(.34,(.10,1.28,-.62),(0,1.20,.60),-3,820,'g'),(qt-.05,(-.02,1.26,-.72),(0,1.18,.60),2,820,'l'),(gr+.12,(-.85,1.62,-2.75),(.10,1.12,.9),-6,800,'g'),(x-.08,(-.75,1.55,-2.55),(.10,1.12,.9),-3,830,'l'),(x+.10,(-.25,1.32,-.85),(.05,1.19,.6),4,860,'g'),(xs-.16,(.42,1.52,.35),(.81,1.70,2.4),5,1060,'g'),(xq-.14,(.50,1.54,.55),(.81,1.70,2.4),3,1100,'l'),(xq+.12,(-.95,1.70,.65),(-1.36,1.78,2.28),-6,850,'g'),(xe-.12,(-1.10,1.82,1.05),(-1.36,1.95,2.28),-3,880,'l'),(xe+.10,(.04,1.27,-.42),(0,1.19,.6),4,880,'g'),(fv('x1')+.10,(.02,1.27,-.52),(0,1.19,.6),2,880,'l'),(a-.02,(-.35,1.34,-.85),(.05,1.18,.6),3,840,'g'),(ve,(-.28,1.32,-.80),(.10,1.17,.55),1,860,'l'),(ve+.30,(-.55,1.12,-.70),tuple(VEN),-8,900,'g'),(fo-.12,(-.42,1.13,-.62),tuple(VEN+VI(-.05,0,0)),-5,940,'l'),(fo+.18,(.05,1.30,-1.25),(.25,1.18,.45),6,820,'g'),(ca+.30,(.12,1.28,-1.05),(.10,1.18,.5),2,880,'l'),(fm+.1,(.0,1.27,-.70),(0,1.19,.6),-2,880,'l')]
    I=max(1.*(1-sm(.28,.62,T)),bafo(T,(gr+.10,.9),(fo-.03,1.05)))
    s=quar(T,K,.02+.05*I,fogo=I,ri=fal(T,'c1')+bafo(T,(fo+.1,.8),(xs-.1,.9)),merc=TG(GR(T)),fv_=1.,eng=sm(ve+.35,fo-.05,T)*(T<fo+.1));vira=sm(fo-.06,fo+.06,T)*(1-sm(fo+.75,fo+1.0,T));canta=T<x-.1;xp=bafo(T,(xe-.05,.95))
    vamp(s,T+.3,S,0,modo='senta',boca=max(fal(T,'c1',g=1.2),fal(T,'x1',g=1.05),fal(T,'n1',g=1.)),sorri=.15 if canta else .0,medo=.45*canta+.8*vira+.75*(x-.1<T<a-.2),ab=(.50+.35*(x<T<a-.2) if not vira>.3 else .12) if not canta else .62,sobe=.8*canta,grito=.25*vira,olha=(cpos(s) if not ve+.1<T<fo else VEN) if T<gr or T>x-.3 else VI(-.5,2.1,-2.5),me=tuple(mx((-230,640,235),(-400,250+45*ba,220),sm(c+.2,c+.5,T)*(1-sm(x-.45,x-.1,T))+.9*xp)),md=tuple(mx(mx((230,640,235),(400,250-45*ba,220),sm(c+.2,c+.5,T)*(1-sm(x-.45,x-.1,T))+.9*xp),(150,40,240),max(vira,sm(ve,ve+.2,T)*(1-sm(fo-.2,fo,T))*0))),mE='aberta' if c<T<x-.3 or xp>.3 else 'mesa',mD='aberta' if vira>.3 or c<T<x-.3 or xp>.3 else 'mesa',cab=(-22*vira,-6*canta-10*vira,(9*ba if canta else 4*math.sin(T*1.7))),lat=6*ba*canta-7*vira,incl=2)
    def ex(O,Z,T_,t_):
        O=suor(s,T,O,Z,1.);O=jato(s,O,Z,T,I);O=CI.faiscas(s.cm,Z,T,fo-.02,tuple(VEN+VI(-.1,0,0)),(-1.,.25,.4),70,3.2,.8,CI.LJ,O,3)
        if ve+.45<T<fo+.3: O=fumaca(O,s.cm,Z,T,[VEN+VI(-.08,.05,0)],20,.5,.07,(.13,.11,.11),1.1*sm(ve+.45,fo-.1,T),(-.3,0,0),.7)
        if T>fo+.5: O=fumaca(O,s.cm,Z,T,[s.pt['v']['topo']],14,.45,.045,(.10,.09,.09),1.1*sm(fo+.5,fo+.9,T),dur=1.2)
        return O
    s.p['antes']=ex;s.p['rosto']=tremor(1.+1.2*I,T);s.p['flash']=.75*(1-sm(0,.16,T))**2;s.p['cromo']=.5*pul(T,fo,4)+.4*(1-sm(0,.3,T));s.dof=.05;return s
def QV(t,d,T):   # vampiro fugindo do sol; acende no fogo do ventilador; as paredes vão embora
    T0=T-t;fm=T0+d;a=v0('x2');so=ww('x2','duas');mo=ww('x2','ainda');asd=mo;v=v0('v1');fu=ww('v1','fumar');re=ww('v1','refresca');ac=re+.30;sub=max(0,T-T_V-.9);yy=2.6*sub*sub;B_=BED+VI(0,yy,0);S=SEN+VI(0,yy,0)
    K=[(T0,(-.92,1.66,.70),(-1.36,1.76,2.28),-6,860,'g'),(a+.80,(-1.08,1.80,1.05),(-1.36,1.90,2.28),-2,880,'l'),(a+1.0,(.45,1.35,-.62),(0,1.19,.6),-5,880,'g'),(so-.10,(.36,1.33,-.55),(0,1.20,.6),-3,900,'l'),(so+.12,(.42,1.52,.35),(.81,1.70,2.4),5,1060,'g'),(fv('x2')+.12,(.50,1.54,.60),(.81,1.70,2.4),2,1100,'l'),(v+.02,(-.30,1.28,-.85),(.05,1.18,.6),4,860,'g'),(re-.05,(-.22,1.27,-.80),(.08,1.18,.6),2,880,'l'),(ac-.02,(-.20,1.24,-.95),(.34,1.13,.40),-6,860,'g'),(ac+.30,(-.16,1.24,-.90),(.30,1.14,.40),-4,900,'l'),(T_V-.30,(.05,1.24,-.42),(0,1.19,.6),3,860,'g'),(T_V-.02,(.04,1.24,-.46),(0,1.19,.6),1,880,'l'),(T_V+.38,(1.3,1.9,-3.6),(0,1.3,.9),-8,780,'g'),(T_V+1.0,(1.0,1.5,-3.9),(0,1.8,.9),-3,760,'l'),(fm+.15,(.7,.7,-3.7),(0,4.,.9),7,760,'l')]
    I=bafo(T,(ac-.10,.55))*(T<T_V);s=quar(T,K,.02+.20*sm(T_V-.3,T_V+.2,T),T_V,fogo=I,merc=TG(GR(T)),ri=.6*(so-.1<T<so+1.4),ven=T<T_V+.55,cama=False);s.d+=cama_(B_,0,4*math.sin(T*6)*min(1,sub*2));pega=sm(ac-.32,ac-.02,T)*(1-sm(ac+.26,ac+.5,T));solta=sm(ac+.42,ac+.62,T)*(1-sm(T_V+.35,T_V+.8,T));bk=1 if T>v-.35 else 0
    if T>T_V+.1 and T<T_V+2.2 and T>=T_V+.55: u=T-T_V-.55;s.d+=venti_(VEN+VI(1.2*u,3.2*u*u+.5*u,.4*u),T*500,-63+200*u,120*u,90*u)
    al=cpos(s) if T>so-.3 or T>a+1. else VI(-1.36,1.9,2.2);al=VEN+VI(-.2,-.05,-.1) if pega>.2 else al;al=mx(cpos(s),VI(1.5,3.,2.),sm(T_V-.2,T_V+.15,T)) if T>T_V-.3 else al
    vamp(s,T+.5,S,0,modo='senta',bk=bk,boca=max(fal(T,'x2',g=1.),fal(T,'v1',g=1.),.30*solta),medo=.5*(T<v-.1),sorri=.1*(T>v)+.5*(v<T<ac-.3)+.35*(T>T_V),ab=.46+.45*sm(T_V-.05,T_V+.2,T)*(1-sm(T_V+.9,T_V+1.2,T)),sobe=.6*(T>v)+.4*sm(T_V,T_V+.2,T),olha=al,me=(-230,640,235),md=tuple(mx((230,640,235),(330,330+30*math.sin(T*8),250),bafo(T,(a+.3,1.2),(mo,.9),(fu,.8)))),mE='mesa',mD='aberta' if bafo(T,(a+.3,1.2),(mo,.9),(fu,.8))>.4 else 'mesa',lat=-13*pega+4*math.sin(T*1.1),incl=9*pega,cab=(0,-9*solta,6*math.sin(T*1.4)+8*pega))
    def ex(O,Z,T_,t_):
        O=suor(s,T,O,Z,1.*(T<T_V));O=jato(s,O,Z,T,I,s.pt['v'].get('oB') if T>v else None,alc=1. if T>v else .8)
        if T>ac: O=trago(s,T,O,Z,1.+2.*bafo(T,(ac,.5)))
        if solta>.02: O=fumaca(O,s.cm,Z,T,s.pt['v']['boca']+VI(0,0,-.04),28,.34,.055,(.52,.46,.56),1.4*solta,(-.06,.03,-.6),1.1)
        if T>T_V: O=poeira(s,T,(0,0,.6),T_V,1.1,(.20,.26,.42),1.5,2.4)(O,Z,T,t)
        return O
    s.p['antes']=ex;u_=sm(T_V,T_V+.5,T);s.p['rosto']=tremor(1.*(1-u_),T) if u_<1 else (lambda O:O);s.p['flash']=.9*sm(fm-.16,fm,T)**2;s.p['cromo']=.9*pul(T,T_V,2.5);s.dof=.05*(T<T_V);return s
def cz(T): return -.42*max(0,T-T_P-.2)          # a cama desce o rio
def barco(T,extra=0.):
    """posição da beirada da cama e dos olhos dele, balançando"""
    b=.022*math.sin(T*2.1)+.012*math.sin(T*3.3);c=VI(.10*math.sin(T*.5),-.20+b+extra,cz(T)+.55);return c,c+SEN-BED,2.2*math.sin(T*1.7),1.6*math.sin(T*2.1+1)
def LG(t,d,T):   # cai na lagoa; "que brisa é essa?"
    T0=T-t;fm=T0+d;c=v0('c2');es=ww('c2','essa');u=max(0,T_P-T);y=6.4*u**1.35;im=max(0,T-T_P);am=-.20*math.exp(-im*3.2)*math.sin(im*9)*(im>0);B_,O_,rl,pt_=barco(T,y+am);z0=cz(T)
    K=[(T0,(1.9,6.8,-5.4),(0,5.8,.4),12,620,'l'),(T_P-.10,(1.6,1.5,-4.4),(0,1.2,.5),5,700,'l'),(T_P+.28,(1.1,.75,-3.6),(0,1.0,.4),-5,780,'g'),(c-.06,(.95,.85,-3.3),(0,1.05,.4),-2,800,'l'),(ww('c2','brisa')+.10,(.05,1.18,-1.05),(0,1.10,.4),4,860,'g'),(es-.02,(-.05,1.2,-1.10),(0,1.10,.4),-3,840,'l'),(es+.50,(-1.0,1.9,-8.0),(0,3.6,4.),-5,760,'g'),(fm+.2,(-.5,2.2,-9.0),(0,4.0,4.),2,740,'l')]
    s=S_(T,cam(T,K,.02+.5*pul(T,T_P,6)),'mundo6',(0,1,0),0);lamb(s,T,.12,fal(T,'c2'),None,(0,0,z0),T_P);s.d+=cama_(B_,0,rl+9*math.sin(T*5)*min(1,u*2),pt_);ca=T>c-.12;ba=math.sin(T*4.4)
    vamp(s,T,O_,0,modo='senta',bk=1,me=(-430,60+40*ba,170) if ca else (-420,330+80*math.sin(T*13),180),md=(430,60-40*ba,170) if ca else (420,330-80*math.sin(T*12),180),mE='aberta',mD='aberta',boca=max(fal(T,'c2',g=1.15),.5*(u>0)),sorri=.95 if ca else .1,medo=.7*(u>0),ab=.52 if ca else 1.05,sobe=.8,olha=cpos(s) if ca else None,cab=(0,-5*ca,9*ba*ca),lat=6*ba*ca)
    def ex(O,Z):
        if 0<im<1.6: O=CI.faiscas(s.cm,Z,T,T_P,(0,.15,.6),(0,.95,0),150,5.2,1.5,SB([[1.6,1.35,1.1],[1.3,1.,.8],[.9,.65,.5],[.5,.35,.3]]),O,2,1.6);O=fumaca(O,s.cm,Z,T,[VI(-.9,.2,.3),VI(.9,.2,.3),VI(0,.2,-.2)],24,1.1,.20,(.85,.72,.80),1.5*(1-sm(.3,1.2,im)),dur=.8)
        return trago(s,T,O,Z,.6)
    ef6(s,T,ex,(0,0,z0));s.p['flash']=.9*(1-sm(0,.14,t))**2;s.p['cromo']=.9*pul(T,T_P,5);return s
T_F=fv('v3')+.55                 # o canudo acha o buraco
T_E=T_F+.42                      # o coco estoura
def CO(t,d,T):   # coco gigante gelado: pressa, buraco, estouro
    T0=T-t;fm=T0+d;a=v0('v2');ge=ww('v2','gelado');en=ww('v2','enfiar');v=v0('v3');pr=ww('v3','compreça');bu=ww('v3','buraco');B_,O_,rl,pt_=barco(T);z0=cz(T);D=VI(0,0,z0);ch=sm(T0-.2,a+.55,T);g=T-T_E;inch=sm(T_F,T_E,T)
    C0=mx((2.0,.26,-1.7),(.46,.26+.02*math.sin(T*2.6),.10),ch)+D;tre=.012*math.sin(T*60)*inch;e_=.62*(1+.22*inch);topo=C0+VI(tre,.415*e_*.94,-.0);
    K=[(T0,(1.1,1.0,-3.6),(.3,.85,-.4),8,780,'l'),(a+.05,(.9,1.15,-2.6),(.1,.95,.1),3,820,'g'),(ge-.05,(.75,1.35,-1.45),(.12,.80,.05),-4,820,'l'),(ge+.35,(.70,1.42,-1.25),(.10,.85,.1),-5,860,'g'),(en-.05,(.62,1.40,-1.20),(.08,.88,.12),-2,880,'l'),(en+.30,(-.55,1.20,-1.45),(.05,.98,.15),5,860,'g'),(v-.12,(-.48,1.20,-1.38),(.05,.99,.15),2,880,'l'),(v+.16,(.05,1.30,-1.25),(.02,1.05,.4),-3,880,'g'),(pr+.35,(.05,1.28,-1.15),(.02,1.04,.4),0,900,'l'),(bu-.25,(.80,1.30,-.62),(.40,.68,.12),7,820,'g'),(T_F+.05,(.76,1.24,-.56),(.42,.66,.12),4,860,'l'),(T_E-.10,(.10,1.05,-1.9),(.04,1.0,.2),-3,820,'g'),(T_E+.22,(.25,1.05,-3.6),(.0,1.35,.2),5,760,'g'),(fm+.1,(.10,1.10,-2.9),(0,1.25,.3),-2,780,'l')]
    K=[(k[0],tuple(np.array(k[1])+D),tuple(np.array(k[2])+D),*k[3:]) for k in K]
    s=S_(T,cam(T,K,.015+.10*inch+1.0*pul(T,T_E,3.)),'mundo6',(0,1,0),0);lamb(s,T,.15,0,[(tuple(topo+VI(0,.3,-.2)),(2.2*inch,3.*inch,2.6*inch),.2,0)] if inch>.05 and g<.4 else None,(0,0,z0),T_E if g>0 else None);s.d+=cama_(B_,0,rl,pt_)
    if g<.0: s.d+=coco_(C0+VI(tre,0,0),T*8,4*math.sin(T*1.9)-6,4*math.sin(T*2.3),e_)
    elif g<1.5: s.d+=[(roda(v_,g*500*(1 if k else -1),1.,C0+VI((-1.6 if k else 1.7)*g,(4.2+.8*k)*g-4.9*g*g,-(1.4+k)*g),g*300),m) for k in(0,1) for v_,m in(MEIO[k])]
    busca=sm(en-.1,en+.35,T);err=0. if T>T_F-.06 else 1.;jx=err*(.13*math.sin(T*8.7)+.05*math.sin(T*21)*(T>v));jz=err*.08*math.cos(T*6.9);bate=abs(math.sin(T*8.7))*err;pon=topo+VI(jx,.03+.09*(1-bate) if err else .02-.20*sm(T_F-.06,T_F+.10,T),jz)   # ponta do canudo
    tem=a+1.0<T and g<.05;mao_=pon+VI(.02,.30,.08);upO=(pon-mao_)/np.linalg.norm(pon-mao_) if tem else None;l=loc(O_,0,mao_-VI(0,0,0));mdr=mx((230,640,235),l,sm(a+.95,en+.2,T));gr=sm(T_E-.02,T_E+.05,T)
    if g<.10: vamp(s,T,O_,0,modo='senta',me=(-230,640,235) if T<ge or T>en else (-300,420+30*math.sin(T*9),280),mE='mesa' if T<ge or T>en else 'aberta',md=tuple(mdr),mD='solta',oD='canudo' if tem else None,upO=upO,boca=max(fal(T,'v2',g=1.),fal(T,'v3',g=1.1)),sorri=.75*(T<v)+.0,medo=.55*(T>v),ab=.60 if T<v else .85,sobe=.8,olha=topo if (T>a+.2 and not v-.05<T<bu-.3) else cpos(s),incl=9*busca,cab=(0,0,5*math.sin(T*3)),treme=.35*(T>v)*(g<0),lat=3*math.sin(T*2))
    else: w=g-.10;vamp(s,T,O_+VI(0,.0,.12*sm(0,.2,w)),0,modo='senta',me=(-420,120+60*math.sin(w*17),200),md=(420,120-60*math.sin(w*16),200),mE='aberta',mD='aberta',boca=.8,grito=.55,medo=.6,ab=.15,incl=-14,cab=(0,-14,6*math.sin(w*14)))
    def ex(O,Z):
        if T_F<T<T_E+.05: O=CI.faiscas(s.cm,Z,T,T_F,tuple(topo),(0,1.2,-.1),60,2.6,.7,AGC,O,4)
        if T<T_E: O=fumaca(O,s.cm,Z,T,[C0+VI(-.2,.3,0),C0+VI(.2,.3,0)],16,.25,.07,(.80,.72,.70),.55*ch,(0,-.35,0),1.6)
        if -.02<g<1.7:
            for k in range(4): O=CI.faiscas(s.cm,Z,T,T_E+.12*k,tuple(C0+VI(0,.25,.05)),(0,1.15,.15 if k%2 else -.5),130,6.2-.6*k,1.25,AGC,O,k,1.25)
            c_=sm(0,.06,g)*(1-sm(.45,1.05,g));P=np.stack([C0+VI((_pt[i,0]-.5)*(.35+1.6*g),.1+3.4*_pt[i,1]*min(1,g*4)-2.6*g*g*_pt[i,2],(_pt[i,3]-.5)*(.4+1.4*g)) for i in range(90)]);O=O+cv2.resize(CI.bolas(s.cm,Z,P,.05+.10*_pt[:,2],np.tile(SB([.95,.80,.66]),(90,1)),.32*c_*(.4+_pt[:,3]),None),(W,H));O=fumaca(O,s.cm,Z,T,[C0+VI(0,.5,0),C0+VI(-.4,.3,0),C0+VI(.4,.3,0)],26,1.6,.24,(.90,.82,.80),1.5*c_,(0,0,-.5),.7)
        return O
    ef6(s,T,ex,(0,0,z0));s.dof=.05*(g<0);s.p['cromo']=.9*pul(T,T_E,4);s.p['flash']=.55*pul(T,T_E,10)
    def lente(O):   # respingos na lente
        if g<.12 or g>2.2: return O
        r=_pt[:26];m=np.zeros((H//4,W//4),np.float32)
        for i,q in enumerate(r): cv2.circle(m,(int(q[0]*W/4),int((q[1]+.05*max(0,g-.3)*q[2]*3)*H/4)),int(3+15*q[3]**2),1.,-1)
        m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.6),(W,H))*sm(.12,.2,g)*(1-sm(1.2,2.2,g));gx=cv2.Sobel(m,5,1,0,ksize=5);gy=cv2.Sobel(m,5,0,1,ksize=5);O=cv2.remap(O,np.clip(_rx+gx*260,0,W-1),np.clip(_ry+gy*260,0,H-1),cv2.INTER_LINEAR);return O*(1+.10*m[...,None])+np.maximum(0,-gy-gx*.5)[...,None]*SB([.30,.28,.26])*1.2
    s.p['rosto']=lente;return s
AGC=SB([[1.7,1.45,1.2],[1.3,1.02,.80],[.85,.62,.48],[.45,.32,.26]])
def _metades():
    R=[[],[]]
    for v,m in coco_((0,0,0),e=.62):
        x=v[...,0].mean(1)
        for k in(0,1): q=(x<0) if k else (x>=0);R[k].append((v[q],m)) if q.any() else None
    return R
MEIO=_metades()
def pinga(s,T,O,Z):
    k=(T*2.2)%1;P=np.stack([s.pt['v'][q]+VI(0,-.05-.6*((k+i*.27)%1)**1.6,-.05) for i,q in enumerate(('orE','orD','omE','omD','mL','mR'))]);return suor(s,T*1.7,O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(6,.010),np.tile(SB([2.0,1.5,.9]),(6,1)),np.full(6,.8),None,est=None),(W,H)),Z,1.3)
def MO(t,d,T):   # encharcado; depois sente o cheiro e flutua cantando
    T0=T-t;fm=T0+d;a=v0('v4');di=ww('v4','direito');to=ww('v4','todo');c=v0('c3');ch=ww('c3','churrasco');v=v0('v5');cu=ww('v5','churrasco');B_,O0,rl,pt_=barco(T);z0=cz(T);D=VI(0,0,z0);so=sm(c-.35,c+.55,T);b=math.sin(T*2.4);O_=O0+VI(.10*math.sin(T*1.1)*so,(.78+.10*b)*so,-.25*so)
    K=[(T0,(.45,1.25,-1.25),(0,1.08,.4),6,840,'l'),(a+.05,(.20,1.22,-.95),(0,1.10,.4),3,860,'g'),(to-.12,(.08,1.20,-.85),(0,1.10,.4),0,880,'l'),(to+.18,(-.24,1.18,-.62),(0,1.10,.4),-5,900,'g'),(c-.42,(-.20,1.20,-.60),(0,1.12,.4),-2,920,'l'),(c+.12,(.9,1.5,-3.1),(0,1.75,.1),-9,760,'g'),(ch-.05,(-.9,1.75,-3.2),(0,1.8,.1),6,770,'l'),(ch+.40,(-.10,1.95,-1.55),(0,1.88,.1),-4,840,'g'),(v-.10,(.12,1.95,-1.45),(0,1.88,.1),3,860,'l'),(v+.16,(.02,1.92,-1.02),(0,1.86,.1),0,880,'g'),(fm,(.0,1.92,-.78),(0,1.87,.1),-1,960,'l')]
    K=[(k[0],tuple(np.array(k[1])+D),tuple(np.array(k[2])+D),*k[3:]) for k in K]
    s=S_(T,cam(T,K,.015),'mundo6',(0,1,0),0);can=sm(c-.1,c+.2,T)*(1-sm(v-.2,v,T));lamb(s,T,.15,fal(T,'c3'),None,(0,0,z0));s.d+=cama_(B_,0,rl,pt_);fr=sm(v+.05,v+.25,T);G=[]
    if so>.02:
        for k in range(12):
            an=k*6.283/12+T*(.8*(1-fr)+.02);r=1.05+.35*(k%3);p=O_+VI(r*math.cos(an),-.35+.55*(k%4)/2+.12*math.sin(T*2+k),r*math.sin(an)*.8+.15);e=min(1.,so*1.6);s.d+=espeto_(p,T*60+k*50,25*math.sin(T*2+k)+20,.80*e) if np.linalg.norm(p-cpos(s))>1.15 else []
        px=VI(.9,.12,.9+z0);s.d+=patinho((px[0]-1.9*(T-c)*.35,.10,px[2]-2.2),-70,.9,6*math.sin(T*7))
    vamp(s,T,O_,0,modo='senta' if so<.12 else 'boia',arf=-14*so*(1-fr) if so>=.12 else 0.,rol=9*b*so*(1-fr) if so>=.12 else 0.,me=tuple(mx((-230,640,235),(-420,130+60*b,180),so)),md=tuple(mx((230,640,235),(420,130-60*b,180),so)),mE='aberta' if so>.3 else 'mesa',mD='aberta' if so>.3 else 'mesa',boca=max(fal(T,'v4',g=1.),fal(T,'c3',g=1.15),fal(T,'v5',g=1.)),sorri=.95*can+.15*(T>to)*(T<c),ab=(.44 if T<c-.3 else .40)+.65*fr,sobe=.35+.5*so,medo=.55*fr,olha=cpos(s) if so<.05 or fr>.1 else cpos(s)+VI(0,.35,0),cab=(0,-8*can,8*b*can+5*math.sin(T*1.3)*(1-so)))
    def ex(O,Z):
        O=pinga(s,T,O,Z) if so<.4 else O
        if so>.05:   # fio de cheiro que entra no nariz
            u=np.linspace(0,1,70);nz_=s.pt['v']['boca']+VI(0,.035,-.03);P=np.stack([nz_[0]+(1-u)*(2.6+.0*u)*np.cos(u*2.2)+.16*np.sin(u*14-T*5)*(1-u),nz_[1]-(1-u)*.55+.20*np.sin(u*9-T*4)*(1-u),nz_[2]-.25*(1-u)+.8*(1-u)**2],1);O=O+cv2.resize(CI.bolas(s.cm,Z,P,.045*(1.15-u),np.tile(SB([.35,.85,1.45]),(70,1)),.30*so*(1-fr)*np.minimum(1,u*6)*(.55+.45*np.sin(u*30-T*12)),None),(W,H))
        if fr>.1: O=fumaca(O,s.cm,Z,T,[s.pt['v']['omE'],s.pt['v']['omD'],s.pt['v']['topo']],20,.6,.06,(.12,.10,.12),1.2*fr,dur=1.1)
        return O
    ef6(s,T,ex,(0,0,z0));s.dof=.05
    fo_=.75*so*(1-fr)
    def der(O):
        if fo_<.02: return O
        yy=_ry/H;w=9*fo_;O=cv2.remap(O,_rx+w*np.sin(yy*15+T*3.2)+.6*w*np.sin(yy*31-T*4),_ry+w*np.sin(_rx/W*11+T*2.6),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);r=np.hypot((_rx-540)/540,(_ry-900)/960);l=O.mean(2,keepdims=True);h=6.283*(r*.55-T*.55);tn=np.stack([1+.55*np.cos(h+k*2.094) for k in range(3)],-1).astype(np.float32);m=np.clip(r*1.25-.42,0,1)[...,None]*.75*fo_;return O*(1-m)+(O*.45+l*.75)*tn*m
    s.p['rosto']=der;s.p['cromo']=.4*so*(1-fr)+.8*pul(T,cu,3)*0;s.p['flash']=.8*sm(fm-.07,fm,T);return s
T_B=fv('x3')+.05                 # explosão
def AC(t,d,T):   # volta seco: o churrasco é ele
    T0=T-t;fm=T0+d;a=v0('v6');en=ww('v6','então');er=ww('v6','era');S=SEN;ab_=sm(fv('v6')+.02,fv('v6')+.15,T);inc=sm(fv('v6')+.1,T_B,T);x=v0('x3')
    K=[(T0,(.0,1.27,-.50),(0,1.19,.6),0,960,'l'),(T0+.18,(.85,1.55,-1.95),(.05,1.10,.6),-7,820,'g'),(a+.35,(.70,1.50,-1.75),(.05,1.12,.6),-3,840,'l'),(en-.12,(.62,1.48,-1.65),(.05,1.12,.6),-2,850,'l'),(en+.16,(.06,1.26,-.72),(0,1.17,.6),3,860,'g'),(fv('v6'),(.04,1.26,-.62),(0,1.18,.6),1,900,'l'),(fv('v6')+.18,(-.95,1.72,.65),(-1.36,1.86,2.28),-8,860,'g'),(x-.06,(-1.14,1.90,1.20),(-1.36,2.02,2.28),-3,900,'l'),(x+.12,(.05,1.27,-.58),(0,1.18,.6),5,880,'g'),(fm,(.02,1.25,-.20),(0,1.17,.6),-3,960,'l')]
    s=quar(T,K,.03+.25*pul(t,0,6)+.35*inc,fogo=.9,merc=TG(GR(T)),fv_=1+2.*inc);w1=max(0,1-abs(T-(en-.30))/.10);y=S
    s.l.append(((.0,1.5,.2),(3.0*(1+.2*math.sin(T*17)),1.4,.40),.3,0));olh=S+VI(.3,-.3,-.2) if a+.2<T<en-.15 else VI(-1.36,1.95,2.2) if fv('v6')-.02<T<x-.05 else cpos(s)
    vamp(s,T,S,0,modo='senta',bk=1,queim=1,ab=(.46+.6*ab_)*(1-.9*w1),boca=max(fal(T,'v6',g=.95),fal(T,'x3',g=1.3)),grito=.5*(T>x),sorri=.0 if T<en else .30*(1-ab_),medo=.8*ab_,olha=olh,sobe=.5*(T>en),cab=(0,0,6*math.sin(T*1.1)),**(MESA if T<x-.1 else dict(me=(-400,190+60*math.sin(T*23),210),md=(400,190-60*math.sin(T*22),210),mE='aberta',mD='aberta')))
    def ex(O,Z,T_,t_):
        O=arde(O,Z,s,T,f=4.2,vel=(0,.55,.1),n=120,r=.062);O=jato(s,O,Z,T,.55+.9*inc);O=fumaca(O,s.cm,Z,T,[s.pt['v']['topo'],s.pt['v']['omD']],20,.9,.07,(.07,.06,.06),1.,dur=1.2)
        if inc>.1:
            for k in range(5): O=CI.faiscas(s.cm,Z,T,fv('v6')+.02+.11*k,tuple(VEN),(-.3,.8,-.6),46,2.6,.5,CI.LJ,O,k)
            O=lampejo(O,s.cm,VEN,.9*inc**3,(.5,1.2,2.2),.12)
        return O
    s.p['antes']=ex;s.p['rosto']=tremor(1.6,T);s.p['flash']=.8*(1-sm(0,.10,t))**2+1.*sm(fm-.05,fm,T);s.p['cromo']=.9*pul(t,0,5)+.8*inc;return s
def tl(T): u=T-T_B;return min(u,.16)+.24*max(0,min(u,1.05)-.16)+max(0,u-1.05)*1.1
def EX(t,d,T):   # EXPLOSÃO vista de fora: as paredes abrem e ele voa sentado na cama
    T0=T-t;fm=T0+d;u=tl(T);B_=BED+VI(-.15*u,2.6*u-2.1*u*u,-1.9*u);S=B_+SEN-BED
    K=[(T0,(.3,1.4,-3.2),(.1,1.3,.5),-9,760,'l'),(T0+.16,(.7,.75,-6.2),(0,1.6,.4),6,720,'g'),(T0+1.0,(-.6,.95,-5.7),(0,1.75,.2),11,780,'l'),(fm,(-.2,1.2,-5.9),(0,1.9,0),-3,740,'g')]
    s=quar(T,K,.25+1.1*pul(t,0,3.2),fogo=0,set_='ruina',ven=False,cama=False,ri=1.);s.l+=[((.5,1.4,-.2),tuple(np.array((9.,4.4,1.5))*math.exp(-t*3.8)),.5,0)];s.d+=cama_(B_,20*u,14*u,-16*u)
    for k,(vs,p,d_) in enumerate(PEC):   # cada pedaço para fora
        if vs[0][1]==CIM or (vs[0][1]==BAI and p[1]<.3): continue
        q=p-VI(.4,1.0,.1);r=np.linalg.norm(q)+.3;w=q/r*(6.2/(.6+.45*r));h=((k*53)%17/17-.5);P=p+w*u*1.5+VI(h*1.2,1.6+1.2*((k*29)%13)/13,0)*u+VI(0,-3.6*u*u,0)
        if P[1]<-.5 or np.linalg.norm(P-cpos(s))<1.3: continue
        s.d+=[(roda(v,420*h*u,1.,P,520*h*u,380*((k*29)%13/13-.5)*u),m) for v,m in vs]
    s.d+=venti_(VEN+VI(1.0*u,3.6*u-2.4*u*u,-3.6*u),T*900,-63+500*u,320*u,200*u)
    s.g3('vampiro',S,T,0,.35,modo='senta',queim=1,rol=14*u,arf=-16*u,grito=.7,medo=.9,ab=1.15,me=(-430,60+90*math.sin(u*13),150),md=(440,40+90*math.sin(u*14),140),mE='aberta',mD='aberta')
    def ex(O,Z,T_,t_):
        c=VI(.6,1.1,-.1);O=lampejo(O,s.cm,c,1.0*math.exp(-t*8),(.3,1.1,2.4),.30)
        for j in range(3): O=O+cv2.resize(CI.fogo(s.cm,Z,u*1.6+j,[c+VI(.9*(j-1),-.6+.4*j,.3)],(0,1.4,-.4),70,1.3,.42,LJJ,2.0*math.exp(-u*3.4),chao=False),(W,H))
        O=fumaca(O,s.cm,Z,u*1.4,[c+VI(0,.4,.6),c+VI(-1.2,.2,.6)],34,3.2,.50,(.10,.09,.09),1.1*sm(.05,.3,u),(.2,.3,-.4),1.7);O=CI.faiscas(s.cm,Z,u,0.,c,(0,.6,-.6),130,8.,1.0,CI.LJ*.6,O,1,1.5)
        for k_ in range(5): O=fogos(O,s,Z,u,.05+k_*.07,c+VI(-1.6+.8*k_,2.2+.5*(k_%3),.4),k_,3.8,70,1.1)
        return O
    s.p['antes']=ex;s.p['flash']=1.*math.exp(-t*13.);s.p['cromo']=1.6*math.exp(-t*2.4);return s
def FI(t,d,T):   # sem parede, tostado: fumo outro ou compro um ar?
    T0=T-t;fm=T0+d;x=v0('x4');xs=ww('x4','sol');xm=ww('x4','morri');c=v0('c4');ou=ww('c4','ou');co=ww('c4','compro');ar=ww('c4','ar');S=SEN;ba=math.sin(T*4.2);qd=T0+.42;q=max(0,qd-T);B_=BED+VI(0,3.4*q**1.3,0);S=SEN+VI(0,3.4*q**1.3-.05*pul(T,qd,6)*math.sin((T-qd)*30)*(T>qd),0);fi=sm(fm-.34,fm-.04,T)
    K=[(T0,(-.5,1.3,-3.9),(0,1.25,.6),7,760,'l'),(qd+.05,(-.35,1.2,-3.1),(0,1.1,.6),-3,780,'l'),(x-.05,(-.32,1.22,-2.9),(0,1.1,.6),-2,790,'l'),(x+.14,(-.20,1.22,-.95),(.02,1.16,.6),-4,860,'g'),(xs-.12,(-.16,1.21,-.88),(.03,1.17,.6),-2,870,'l'),(xs+.12,(-.55,1.05,-1.7),(.5,1.75,2.4),6,780,'g'),(xm-.22,(-.45,1.06,-1.6),(.5,1.75,2.4),3,800,'l'),(xm-.02,(.02,1.27,-.80),(0,1.18,.6),2,880,'g'),(c-.06,(.0,1.27,-.86),(0,1.17,.6),0,880,'l'),(c+.20,(.10,1.26,-1.05),(0,1.14,.6),4,860,'g'),(ou-.08,(.02,1.27,-.95),(0,1.15,.6),-2,880,'l'),(ou+.25,(.9,2.0,-4.4),(.2,1.7,2.),-5,780,'g'),(co+.45,(.6,1.9,-4.2),(.2,1.7,2.),-2,790,'l'),(ar+.05,(-.06,1.26,-.95),(0,1.17,.6),3,880,'g'),(fm,(.22,1.36,-.62),(.02,1.21,.6),7,800,'l')]
    s=quar(T,K,.02+.3*pul(T,qd,6),fogo=.6*fi,set_='ruina',ri=fal(T,'c4')+.5*(T<c),ven=False,cama=False);s.d+=cama_(B_,suja=True);ca=T>c-.1;ve=min(1,max(0,(T-T0-.65)/.35));yv=3.2*(1-ve*ve)
    s.d+=venti_(VEN+VI(0,yv+.04*abs(math.sin(min(1,max(0,T-T0-1.0)*2.5)*3.14)),0),T*(300+900*fi),-63,-10,9*math.sin(T*11)*(T<c)+6);s.d.append((caixa((1.05,0,-.25),(1.47,.60,.15),CARV,.7,so=True),CARV))
    vamp(s,T,S,0,modo='senta',queim=1,bk=1,ab=.46 if T>qd+.4 else 1.1,boca=max(fal(T,'x4',g=1.),fal(T,'c4',g=1.2)),sorri=.9 if ca else .1,medo=.6*(T<qd+.3),sobe=.8*ca,olha=VI(1.6,3.2,-.4) if x+.1<T<xm-.05 else cpos(s),me=tuple(mx((-230,640,235),(-390,210-50*ba,230),sm(c-.1,c+.2,T))),md=tuple(mx((230,640,235),(390,210+50*ba,230),sm(c-.1,c+.2,T))),mE='aberta' if ca else 'mesa',mD='aberta' if ca else 'mesa',cab=(0,0,8*ba*ca),lat=6*ba*ca)
    def ex(O,Z,T_,t_):
        O=fumaca(O,s.cm,Z,T,[s.pt['v']['topo'],VI(-1.7,.4,1.8),VI(1.6,.3,2.1),VI(-.8,.3,2.3)],30,1.6,.12,(.12,.11,.11),1.,dur=1.8);O=poeira(s,T,(0,0,.6),qd,1.1,(.30,.30,.32),1.3,1.6)(O,Z,T,t);O=trago(s,T,O,Z,.8);O=suor(s,T,O,Z,.8);return jato(s,O,Z,T,1.3*fi,mx(s.pt['v']['olhos'],cpos(s),.55))
    s.p['antes']=ex;s.p['rosto']=tremor(1.2,T);s.p['flash']=.5*(1-sm(0,.2,t))**2+.70*sm(fm-.10,fm,T)**2;s.p['cromo']=.5*pul(T,qd,4);return s
CENAS=[(0,QT),(v0('x2')-.20,QV),(T_V+1.62,LG),(v0('v2')-.42,CO),(v0('v4')-.32,MO),(fv('v5')+.10,AC),(T_B,EX),(T_B+1.55,FI)]
CENAS=[(round(math.ceil(a*FPS-1e-6)/FPS,5),f_) for a,f_ in CENAS]
cama_((0,0,0));venti_((0,0,0),0);espeto_((0,0,0));C3.pronto()
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='t': print({n:round(v,2) for n,v in VOZ.items()});print([(round(a,2),f.__name__) for a,f in CENAS],'fim',round(FIM,2))
    elif sys.argv[1]=='c':
        r=[]
        for x in sys.argv[3:]:
            i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);u=float(x.split(':')[1]) if ':' in x else .55;b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;T0=CENAS[i][0]+(b-CENAS[i][0])*u;n=int(os.environ.get('SUB','6'));_q=int(os.environ.get('CEL','360'))
            try:
                for j in range(n): I=quadro(T0+(j-n+1)/600.,j,zera=j==0)
                _q=int(os.environ.get('CEL','360'));r.append(cv2.resize(I,(_q,_q*16//9),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((_q*16//9,_q,3),np.uint8))
        cv2.imwrite(B+K+f'{sys.argv[2]}.jpg',np.hstack(r))
    else:
        if os.environ.get('GALHOS'):   # carrega tudo uma vez e divide em processos que compartilham a memória
            cv2.setNumThreads(1);gc.freeze();n_=int(os.environ['GALHOS']);pids={}
            nasce=lambda: os.fork();vivos=n_;filho=False;quedas=0
            while vivos:
                if len(pids)<vivos:
                    q=nasce()
                    if q==0: filho=True;break
                    pids[q]=1;time.sleep(1.5);continue
                q,st=os.wait();pids.pop(q,None)
                if st==0: vivos-=1
                else: quedas+=1;print('queda',st,flush=True);vivos=vivos if quedas<8 else vivos-1
            if not filho: print('FIM',flush=True);os._exit(0)
        N=int(FIM*FPS);PD_=[]
        for j,(a,_) in enumerate(CENAS):
            if os.environ.get('CJ') and _.__name__ not in os.environ['CJ'].split(','): continue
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
                    cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,92]);os.rename(o[:-4]+'.tmp.jpg',o);ult=i
                except Exception: print(i,traceback.format_exc()[-400:],flush=True)
