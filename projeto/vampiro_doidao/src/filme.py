"""filme.py — "Fui jantar na casa dela e quase não saí": o vampiro, a caçadora e o amanhecer. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/caminho/do/projeto/nv/';sys.path[:0]=[_B+'k51',_B+'k29',_B+'k32'];os.environ['S2']='1'
import random
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
import gente3d as G3
from lugar51 import *
import cine as CI
FPS=60;VELS=dict(n=1.,v=1.,h=1.,c=1.);K='k51/';CAIO=13;RWD=int(os.environ.get('RW','1080'));RHT=RWD*16//9
W_=json.load(open(B+K+'w.json'));0
SEQ=[('n1_1',.40),('c1_9',1.75),('h1_1',.55),('v1_1',.40),('v2_1',.85),('c2_9',2.45),('h2_2',.45),('v3_1',.30),('v4_1',2.55),('h3_0',.45),('v5_2',.20),('v6_0',3.55),('c3_9',1.30)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
FIM=round(fv('c3')+.35,3)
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
def ceu_brisa(sol=0.,forca=1.):
    """céu da viagem: faixas de cor que derretem e giram, estrelas e a claridade do sol chegando"""
    def f(O,Z,cm,T):
        m=(Z>9e5).astype(np.float32)
        if m.max()<1: return O
        R,_=CI.eixos(cm);X=(_rx[::4,::4]-540)/cm.f;Y=-(_ry[::4,::4]-960)/cm.f;d=np.stack([R[0,k]*X+R[1,k]*Y+R[2,k] for k in range(3)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);y=d[...,1];a=np.arctan2(d[...,0],d[...,2])
        w=y*3.2+.55*np.sin(a*2.+T*.35)+.35*np.sin(a*5.-T*.5+y*4)+.22*np.sin(y*9+T*.7+np.sin(a*3)*2);c=np.stack([.5+.5*np.cos(6.283*(w*.42+q)) for q in(.02,.42,.20)],-1);C_=SB([.46,.13,.36])*c+SB([.13,.025,.085]);b=.5+.5*np.cos(6.283*w*1.7);C_*=(.62+.38*b**2)[...,None];C_*=(1-.55*np.clip(y*1.3-.1,0,1))[...,None]
        k=np.exp(-((y+.02)/.16)**2);C_+=k[...,None]*SB([.42,.20,.52])*.45
        if sol>0: C_+=sol*(np.exp(-np.maximum(y+.1,0)*4.5)[...,None]*SB([.10,.42,1.25])+np.exp(-((a-.5)/.35)**2-((y-.02)/.16)**2)[...,None]*SB([.22,.75,1.6]))
        C_=cv2.resize((C_*forca).astype(np.float32),(W,H));return O*m[...,None]*.9+O*(1-m[...,None])+C_*m[...,None]
    return f
NUVQ=lambda O,Z,cm,T:ceu_sol(O,Z,cm,T,SOLS,1.)
def br_(T,K,trem=0.,sol=0.,q=.0,luzp=None,fala=0.,ch=None,tr=True):
    """o mundo da brisa. q = quanto do beck gigante já queimou"""
    s=S_(T,cam(T,K,trem),'mundo',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=.5;s.est=.5;s.p['ceuf']=ceu_brisa(sol);fl=1+.10*math.sin(T*9)*math.sin(T*5.3)
    D,pb=beck_(q);s.d+=D+telas5(T)+lua5(T,(-2.4,16.8,15.),3.5,fala)+boiando(T);s.pb=pb
    s.am=(.085,.055,.115);s.l=[(nor3((-.45,.75,-.62)),(1.75,1.35,1.62),.06,1),(nor3((.85,.30,.35)),(.35,1.05,1.55),.2,1),(nor3((-.8,.25,.5)),(1.25,.30,.95),.2,1),(tuple(pb+VI(0,-.1,-.5)),(3.4*fl,1.4*fl,.40*fl),.2,0),((-2.2,2.2,-.6),(1.5,1.0,.45),.13,0),((3.3,2.2,-1.1),(1.5,1.0,.45),.13,0)]
    if luzp: s.l+=luzp
    s.fill=(.30+.25*sol,.20+.14*sol,.34);s.ex=1.0;s.fog=.0010;s.p['neb']=.014;s.p['esp']=.7;s.vol=[(tuple(pb),None,(1.6*fl,.6*fl,.15*fl),0)]
    ch=ch or (0.,0.,0.)
    for i in range(3): s.d+=[] if ch[i] is None else folha(i,ch[i])
    if tr and (ch[2] or 0)<=0: s.d+=cadeado(0.)
    s.d+=cascas();return s
def ef(s,T,extra=None,pistas=True):
    """fumaça do beck gigante, vaga-lumes e as pistas nos pés das portas"""
    def an(O,Z,T_,t_):
        O=fumaca(O,s.cm,Z,T,s.pb+VI(0,.1,0),20,2.6,.30,(.34,.27,.36),.85,(-.6,0,-.2),2.4)
        P=(_pt[:,:3]*[11,4.5,9]+np.array([.12*T,.10*T,0])+.2*np.sin(T*.7+_pt[:,3:4]*20))%[11,4.5,9]+[-5.5,.1,-5.5];c=np.float32([[1.3,.9,.3],[.4,1.2,.8],[1.1,.4,1.3]])[(np.arange(90)%3)];O=O+cv2.resize(CI.bolas(s.cm,Z,P,.006+.010*_pt[:,3],c,(.10+.5*np.sin(T*1.7+_pt[:,3]*40)**2),None),(W,H))
        if pistas:
            ve=lambda p:(lambda x,y,z:z>.3 and 0<=x<W and 0<=y<H and Z[int(y),int(x)]>z*1000-260)(*pj1(s.cm,p))
            for k in range(3): O=O if not ve((PX[0]-.3+.3*k,.10,ZP-.12)) else CI.faiscas(s.cm,Z,T%1.2,.1+k*.36,(PX[0]-.3+.3*k,.05,ZP-.12),(0,.6,-.5),26,1.5,.45,CI.LJ,O,k+int(T/1.2)*3)
            u=(T*1.6)%1.;P=np.array([(PX[1]-.3+.2*k,max(.02,.14-.0*k)*1.,ZP-.14) for k in range(4)]);O=O+cv2.resize(CI.bolas(s.cm,Z,P-[0,.12,0],np.full(4,.03+.03*u),np.tile(np.float32([1.6,1.2,.5]),(4,1)),np.full(4,.5*(1-u)),None),(W,H))
        return extra(O,Z) if extra else O
    s.p['antes']=an
SOF=VI(0,0,.85);SEN=VI(0,1.21,.62)   # sofá e olhos dele sentado
def arde(O,Z,s,T,q='v',f=1.,vel=(0,.5,0),n=70,cab=False,r=.105):
    p=s.pt[q];z=np.array(s.cm.o)*[.001,-.001,.001]-p['peito'];z/=np.linalg.norm(z);S1=CI.fogo(s.cm,None,T,[p[k]+z*.05+VI(0,.04,0) for k in('omE','omD','omE','omD','coE','coD','topo')],vel,n//4,.60,r,CI.LJ,f*.62,chao=False);S1=cv2.resize(S1,(W,H));return O*(1-.38*np.clip(S1.max(2,keepdims=True),0,1))+S1*np.float32([.8,1.1,1.5])
def vamp(s,T,o,rumo=0.,**kw):
    k=dict(ab=.56,sorri=.35,capa=1);k.update(kw);k['ab']=k['ab']+.12 if k['ab']<.6 else k['ab'];k['bk']=k.get('bk',0 if k.get('queim') else 1);return s.g3('vampiro',o,T,rumo,.28,**k)
def ruiva(s,T,o,rumo=0.,**kw):
    k=dict(ab=1.,sorri=.5,me=(-235,760,70),md=(235,760,70));k.update(kw);return s.g3('cacadora',o,T+.4,rumo,.30,**k)
def quin(T,K,trem=0.,T0=None):
    voa=T0 is not None and T>T0-.5;s=S_(T,cam(T,K,trem),'vazio' if voa else 'quintal',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=.8;s.est=.6;u=sm(T0+.1,T0+1.2,T) if voa else 0.
    def ceu(O,Z,cm,T_):
        a=NUVQ(O,Z,cm,T_);return a if u<=0 else a*(1-u)+ceu_brisa()(O,Z,cm,T_)*u
    s.p['ceuf']=ceu
    if voa: s.d+=quintal_(T0,T,cpos(s))
    s.am=(.040,.050,.080);s.l=[(nor3((-.5,.8,-.55)),(.62,.80,1.25),.04,1),((2.7,3.2,1.6),(4.6,3.1,1.5),.15,0),((-1.6,2.3,.9),(2.2,1.45,.62),.35,0),((1.2,2.35,-.4),(1.9,1.2,.55),.35,0),(nor3((.7,.3,.6)),(.40,.55,.95),.2,1)]
    s.fill=(.17,.17,.25);s.ex=1.05;s.fog=.0012;s.pl=[lua((.20,.46,.86),.085)];s.p['neb']=.02;s.vol=[((2.7,3.3,2.2),(0,-1,0),(1.8,1.2,.55),48)];return s
FT=lambda s,q='D':s.pt['v']['o'+q]
def trago(s,T,O,Z,f=1.,q='B'):
    """ponta acesa e fio de fumaça"""
    if 'o'+q in s.pt['v']: p=s.pt['v']['o'+q];O=lampejo(O,s.cm,p,.10*f*(1+.4*math.sin(T*13)),(.2,.7,1.8),.008);O=fumaca(O,s.cm,Z,T,p,18,.50,.016,(.50,.48,.52),1.0,dur=1.5)
    return O
T_V=ww('n1','foi')-.12          # o quintal começa a ir embora
T_P=v0('c1')-.50                # o sofá pousa
def QU(t,d,T):   # quintal de noite; ele traga; o quintal vai embora
    a=v0('n1');q1=ww('n1','quintal');e=ww('n1','e');fm=d;q2=ww('n1','quintal',k=1);pux=1-sm(.30,.62,T);sop=sm(.45,.75,T)*(1-sm(a+1.0,a+1.5,T));so=max(0,T-T_V-.95)
    so_y=3.4*so*so;S=SOF+VI(0,so_y,0);O_=SEN+VI(0,so_y,0)
    K=[(0,(.10,1.13,-.02),(.03,1.15,.6),-8,1000,'l'),(.42,(.05,1.14,-.22),(0,1.15,.6),-3,930,'l'),(q1-.22,(-.10,1.18,-.40),(0,1.14,.6),2,900,'l'),(q1+.14,(-1.5,1.35,-3.1),(.15,.95,.9),7,900,'g'),(e+.05,(-1.0,1.25,-3.0),(.15,1.0,.9),3,940,'l'),(e+.36,(.22,1.18,-.42),(.0,1.16,.6),-6,900,'g'),(T_V-.05,(.16,1.18,-.50),(.0,1.15,.6),-2,920,'l'),(T_V+.32,(1.7,2.1,-3.5),(0,1.2,.9),-10,800,'g'),(T_V+.95,(1.3,1.6,-3.9),(0,1.7,.9),-4,780,'l'),(fm+.2,(.9,.6,-3.6),(0,3.6,.9),8,780,'l')]
    s=quin(T,K,.03+.22*sm(T_V-.3,T_V+.2,T),T_V);s.d+=sofa_(S,0,5*math.sin(T*7)*min(1,so*2));s.d+=patinho((-1.05,0,-.35),30,.55) if T<T_V+.2 else patinho((-1.05,2.5*(T-T_V-.2)**2,-.35),30+200*(T-T_V-.2),.55)
    bd=(62,118,150);mo=mx((235,600,250),(75,225,175),1-sm(.28,.70,T));olh=cpos(s) if T<T_V-.4 else mx(cpos(s),VI(1.5,3.,2.),sm(T_V-.35,T_V+.1,T)*(1-sm(T_V+.6,T_V+.9,T)))
    vamp(s,T+.5,O_,0,modo='senta',oD='isqa' if T<.26 else 'isq' if T<.8 else None,md=tuple(mo),me=(-230,612,235),mE='mesa',mD='solta' if T>.6 else 'mesa',boca=max(fal(T,'n1',g=1.05),.28*sop*(T<a)),sorri=.55 if T>q1 else .2,ab=.46+.16*sm(T_V-.1,T_V+.2,T),sobe=.7*(q1<T<e)+.8*sm(T_V,T_V+.3,T),olha=olh,cab=(0,-7*sop*(T<a+.4),6*math.sin(T*1.3)),lat=5*math.sin(T*1.1),incl=-4);s.dof=.10
    def ex(O,Z,T_,t_):
        O=trago(s,T,O,Z,1.+2.6*pux)
        if T<.26: O=lampejo(O,s.cm,s.pt['v']['oL'],.13*(1+.2*math.sin(T*40)),(.3,.9,2.),.02)
        if T<a+1.7: O=fumaca(O,s.cm,Z,T,s.pt['v']['boca']+VI(0,0,-.04),26,.34,.050,(.42,.40,.46),1.25*sm(.42,.75,T)*(1-sm(a+.9,a+1.7,T)),(-.10,.02,-.55),1.1)
        if T>T_V: O=poeira(s,T,(0,0,.6),T_V,1.1,(.20,.16,.24),1.5,2.2)(O,Z,T,t)
        return O
    s.p['antes']=ex;s.p['flash']=.25*(1-sm(0,.10,T))+.9*sm(fm-.16,fm,T)**2;s.p['cromo']=.9*pul(T,T_V,2.5);return s
def CH(t,d,T):   # o sofá cai do céu e pousa; ele canta; a câmera mostra o mundo
    T0=T-t;c=v0('c1');bz=ww('c1','brisa');es=ww('c1','essa?'.strip('?'));u=max(0,T_P-T);y=6.2*u**1.35*(1 if u>0 else 0);P=VI(0,0,-.2);imp=max(0,T-T_P);am=.16*math.exp(-imp*7)*math.sin(imp*26)*(imp>0);S=P+VI(0,y+max(0,am)*.5,0);O_=SEN-SOF+P+VI(0,y+am*.35,0)
    K=[(T0,(1.7,6.5,-5.6),(0,5.6,0),14,640,'l'),(T_P-.12,(1.5,1.7,-4.6),(0,1.5,0),5,700,'l'),(T_P+.25,(.9,.55,-3.5),(0,1.1,0),-6,800,'g'),(c-.05,(.8,.60,-3.3),(0,1.15,0),-3,820,'l'),(bz+.10,(.05,1.20,-1.75),(0,1.12,-.4),4,900,'g'),(es-.05,(-.05,1.22,-1.85),(0,1.12,-.4),-3,860,'l'),(es+.45,(-.9,1.5,-7.6),(0,3.0,1.5),-5,820,'g'),(T0+d,(-.4,1.7,-8.2),(0,3.3,1.5),2,820,'l')]
    s=br_(T,K,.02+.55*pul(T,T_P,6),q=.02,fala=fal(T,'c1'));s.d+=sofa_(S,0,9*math.sin(T*5)*min(1,u*2));ca=T>c-.12;ba=math.sin(T*4.4)
    vamp(s,T,O_,0,modo='senta',me=(-430,60+40*ba,170) if ca else (-420,330+80*math.sin(T*13),180),md=(430,60-40*ba,170) if ca else (420,330-80*math.sin(T*12),180),mE='aberta',mD='aberta',boca=max(fal(T,'c1',g=1.15),.5*(u>0)),sorri=.95 if ca else .1,medo=.7*(u>0),ab=.52 if ca else 1.05,sobe=.8,olha=cpos(s) if ca else None,cab=(0,-5*ca,9*ba*ca),lat=6*ba*ca)
    ef(s,T,lambda O,Z:poeira(s,T,(0,0,-.2),T_P,1.2,(.30,.22,.34),1.2,1.5)(O,Z,T,t));s.p['flash']=.9*(1-sm(0,.14,t))**2;s.p['cromo']=1.*pul(T,T_P,5);return s
RP=VI(.62,1.64,-.45);VQ=VI(-.45,1.72,-.35)
def DE(t,d,T):   # a ruiva: três portas, o beck, o sol
    T0=T-t;h=v0('h1');po=ww('h1','portas');ca=ww('h1','casa');qd=ww('h1','quando');ap=ww('h1','apagar');na=ww('h1','nasce');fm=T0+d;so=sm(na-.1,na+.35,T)*(1-.75*sm(fm-.3,fm,T))
    K=[(T0,(.45,1.55,-2.7),(.60,1.35,-.45),9,820,'l'),(po-.05,(.52,1.58,-2.2),(.60,1.45,-.45),3,860,'l'),(po+.32,(0,1.5,-1.9),(0,1.65,3.),-6,760,'g'),(ca-.45,(.0,1.55,-1.5),(0,1.65,3.),0,780,'l'),(ca-.05,(.95,1.62,-1.45),(.60,1.56,-.45),-6,900,'g'),(qd-.05,(.90,1.63,-1.52),(.60,1.56,-.45),-2,920,'l'),(qd+.40,(-1.9,3.4,.6),(-1.6,3.9,3.),9,820,'g'),(ap+.22,(-2.1,3.6,1.1),(-2.0,3.95,3.),4,900,'l'),(na+.12,(.10,1.45,-2.35),(.55,2.3,1.),-9,700,'g'),(fm,(.05,1.5,-2.5),(.45,2.0,1.),-3,720,'l')]
    a1=sm(po-.1,po+.2,T)*(1-sm(ca-.5,ca-.2,T));gi=1-sm(T0,T0+.42,T);k=sm(qd-.1,qd+.15,T)*(1-sm(na-.1,na+.1,T));z=sm(na,na+.25,T)
    s=br_(T,K,.02+.2*pul(T,na+.1,5),sol=.9*so,q=.05);s.d+=sofa_((-2.5,0,.2),24)
    ruiva(s,T,RP+VI(0,.55*math.sin(math.pi*min(1,t/.42))*(t<.42),0),0 if gi<=0 else 540*gi,boca=fal(T,'h1',g=1.1),ab=1.05,sorri=.7,sobe=.5+.4*z,olha=cpos(s) if not(po<T<ca-.4) else VI(-.4,1.6,3),md=tuple(mx(mx((230,480+40*math.sin(T*7),270),(420,150,-160),a1),(330,-120,140),max(k,z))),mD='aponta' if max(a1,k)>.3 else 'aberta',me=tuple(mx((-230,560-50*math.sin(T*7),260),(-330,-120,140),z)),mE='aberta',lat=4*math.sin(T*3),cab=(0,0,6*math.sin(T*3.3)),incl=3)
    vamp(s,T,VQ+VI(-.25,0,.05),14,olha=VI(0,1.5,3) if a1>.3 else RP if T<na else VI(1.,1.4,-5),ab=.44+.4*z,sorri=.4*(1-z),medo=.5*z,cab=(0,0,7*math.sin(T*1.2)),lat=4*math.sin(T*1.1))
    def ex(O,Z):
        for i in range(3):
            g=po+.10+i*.17
            if g<T<g+.45: O=lampejo(O,s.cm,(PX[i],1.4,ZP-.3),.55*(1-(T-g)/.45),[(.4,.5,2.),(1.8,1.,.4),(.4,1.3,2.)][i],.22)
        O=lampejo(O,s.cm,s.pb,.22*(1+.3*math.sin(T*11)),(.2,.7,1.9),.09);return trago(s,T,O,Z,.6) if T<po else O
    ef(s,T,ex);s.dof=.06;s.p['cromo']=.6*pul(t,0,5);s.p['quente']=.6*so;return s
def ES(t,d,T):   # "um, dois ou três?" para quem assiste; a câmera passa pelas pistas
    T0=T-t;a=v0('v1');fa=ww('v1','fala');ra=ww('v1','rápido');pe=ww('v1','que');o=VI(-.05,1.72,-.6);fm=T0+d;n=sum(T>ww('v1',w)-.02 for w in('um','dois','três'))
    K=[(T0,(.25,1.60,-1.75),(-.05,1.66,-.6),-7,860,'g'),(a+.1,(.14,1.66,-1.55),(-.05,1.68,-.6),-4,880,'g'),(fa-.10,(-.05,1.66,-1.42),(-.05,1.68,-.6),2,940,'l'),(fa+.20,(PX[0]-.1,.42,1.75),(PX[0],.22,3.),-12,820,'g'),(pe-.12,(PX[2]+.05,.42,1.75),(PX[2],.22,3.),10,820,'l'),(pe+.22,(-.32,1.60,-1.48),(-.05,1.67,-.6),6,960,'g'),(fm,(-.20,1.64,-1.36),(-.05,1.68,-.6),1,1040,'l')]
    s=br_(T,K,.02,q=.10+.05*t/d);cu=['solta','aponta','aberta','aberta'][min(3,n)];y=[330,150,130,110][min(3,n)]
    vamp(s,T,o,0,boca=fal(T,'v1',g=1.05),sorri=.7,ab=.46-.18*sm(pe+.2,fm-.1,T),sobe=.55,olha=cpos(s) if not(fa+.1<T<pe) else None,me=(-270,y+8*math.sin(T*5),250),mE=cu,cab=(0,0,9*math.sin(T*1.5)),lat=5*math.sin(T*1.2),incl=3);s.dof=.09;ef(s,T,lambda O,Z:trago(s,T,O,Z,.7));s.p['cromo']=.5*pul(t,0,5);return s
T_B=fv('v2')+.42                 # explosão
def P1(t,d,T):   # porta 1: escuro, isqueiro, fogos
    T0=T-t;a=v0('v2');de=ww('v2','deixa');ac=ww('v2','acender')+.12;fm=T0+d;ab=sm(T0+.05,T0+.50,T);lz=sm(ac,ac+.10,T);o=anda(T,[(T0,(PX[0]+.15,1.72,1.9)),(a+.5,(PX[0],1.72,3.25))]);fl=1+.12*math.sin(T*23)*math.sin(T*9);t3=T_B-T
    K=[(T0,(-.7,1.6,.1),(PX[0],1.3,3.),8,760,'l'),(a-.10,(-1.0,1.6,.6),(PX[0],1.4,3.2),3,780,'g'),(a+.22,(PX[0]+.28,1.50,4.42),(PX[0],1.62,3.25),-6,820,'g'),(ac-.08,(PX[0]+.20,1.54,4.30),(PX[0],1.64,3.25),-2,880,'l'),(ac+.45,(PX[0]+.42,1.78,2.55),(PX[0]-.05,.85,4.8),7,600,'g'),(fv('v2')+.02,(PX[0]+.34,1.80,2.65),(PX[0]-.05,.80,4.8),4,620,'l'),(fv('v2')+.16,(PX[0]+.06,1.62,3.98),(PX[0],1.66,3.25),-3,980,'g'),(fm,(PX[0]+.02,1.64,3.90),(PX[0],1.67,3.25),0,1120,'l')]
    s=br_(T,K,.02+.10*sm(ac+.6,fm,T),q=.16,ch=(ab,0.,0.),luzp=[((PX[0]+.22,1.52,3.72),(2.6*lz*fl,1.35*lz*fl,.40*lz*fl),.05,0)])
    pav=T>fv('v2')-.1
    vamp(s,T,o,180,modo='anda' if T<a+.35 else 'pe',fase=(T-T0)*7,boca=fal(T,'v2',g=1.),olha=VI(PX[0],1.0,4.9) if not pav else cpos(s),ab=.5+.62*sm(fv('v2')+.10,fv('v2')+.22,T),sorri=.3*(not pav),medo=.6*pav*sm(fv('v2')+.1,fv('v2')+.25,T),sobe=.6*(T>ac)+.3,oD='isqa' if lz>.3 else 'isq',md=(170,215,470),cab=(0,0,5*math.sin(T*2)),capa=1)
    def ex(O,Z):
        if lz>.1: p=s.pt['v']['oL'];O=lampejo(O,s.cm,p,.16*lz*fl,(.35,.9,1.9),.022)
        for k in range(6):
            g=ac+.55+k*.12
            O=CI.faiscas(s.cm,Z,T,g,(PX[0]-.3+.13*k,.72+.1*(k%3),4.72),(0,.8,-.4),40,1.6,.5,CI.LJ,O,k)
        return O
    ef(s,T,ex,False);s.dof=.07;s.p['flash']=1.*sm(fm-.05,fm,T);return s
CORF=np.float32([[[1.6,.5,.3],[1.,.25,.15]],[[.3,.6,2.2],[.1,.25,1.4]],[[.4,1.6,2.2],[.1,.8,1.5]],[[.6,2.,.5],[.15,1.1,.2]],[[2.,.5,1.8],[1.,.15,1.]]])
def fogos(O,s,Z,T,T0,p,k,vel=6.,n=130,dur=1.5):
    c=CORF[k%5];return CI.faiscas(s.cm,Z,T,T0,p,(0,.22,-.05),n,vel,dur,np.float32([c[0]*.9,c[0]*.65,c[0]*.42,c[1]*.3]),O,k,1.8)
def tl(T):   # câmera lenta no meio da explosão
    u=T-T_B;return min(u,.16)+.22*max(0,min(u,1.05)-.16)+max(0,u-1.05)*1.1
def EX(t,d,T):   # EXPLOSÃO
    T0=T-t;fm=T0+d;u=tl(T);o=VI(PX[0]+.35+2.6*u,1.65+1.9*u-1.5*u*u,2.0-7.2*u);o[1]=max(o[1],1.0)
    K=[(T0,(.1,1.35,-3.4),(PX[0]+.5,1.5,2.6),-9,760,'l'),(T0+.18,(.2,1.05,-4.4),(-.8,1.9,2.),6,700,'g'),(T0+.95,(-.35,1.35,-4.0),(-.8,2.0,0.),12,800,'l'),(fm,(.3,1.3,-4.4),(-.2,2.0,0.),-4,760,'g')]
    s=br_(T,K,.25+1.1*pul(t,0,3.2),q=.24,ch=(None,0.,0.),luzp=[((PX[0],1.4,2.4),tuple(np.array((14.,7.,2.6))*math.exp(-t*4.5)),.5,0),((PX[0]+.6,3.2,1.),tuple(np.array((6.,3.,9.))*(.5+.5*math.sin(T*19))*math.exp(-t*.8)),.5,0)]);k=u
    s.d+=folha_solta(0,VI(PX[0]+.9*k*2,1.2+3.6*k-3.2*k*k,2.7-7.0*k),190*k,120*k,300*k)
    s.g3('vampiro',o,u*2.+.3,0,.35,modo='cai',queim=1,capa=1,rol=-35*u,arf=-22-40*u,grito=.7,medo=.9,ab=1.15,me=(-430,60+90*math.sin(u*13),150),md=(440,40+90*math.sin(u*14),140),mE='aberta',mD='aberta',vento=.3)
    def ex(O,Z):
        c=VI(PX[0],1.4,2.5);O=lampejo(O,s.cm,c,1.7*math.exp(-t*8),(.6,1.4,2.4),.30)
        for j in range(3): O=O+cv2.resize(CI.fogo(s.cm,Z,u*1.6+j,[c+VI(.35*(j-1),-.6+.4*j,-.3)],(0,1.0,-.9),70,1.0,.34,CI.LJ,1.7*math.exp(-u*4.),chao=False),(W,H))
        O=fumaca(O,s.cm,Z,u*1.4,c+VI(0,.2,-.4),30,2.4,.42,(.11,.09,.12),1.0*sm(.05,.3,u),(.2,.2,-1.),1.7);O=CI.faiscas(s.cm,Z,u,0.,c,(0,.5,-1.),110,7.,1.0,CI.LJ*.5,O,1,1.4)
        for k_ in range(9): O=fogos(O,s,Z,u,.03+k_*.055,c+VI(-1.3+.8*(k_%5),1.9+.8*(k_%4),-.4+.5*(k_%3)),k_,4.3+.5*(k_%3),80,1.1)
        O=arde(O,Z,s,T,f=.40,vel=(0,.6,.5),n=80,r=.055);return O
    ef(s,T,ex,False);s.p['flash']=1.*math.exp(-t*14.);s.p['cromo']=1.6*math.exp(-t*2.4);return s
def BR(t,d,T):   # a brisa da brisa: ele boia num mar de cor sentindo cheiro de pão de alho
    T0=T-t;fm=T0+d;c=v0('c2');al=ww('c2','alho');b=math.sin(T*2.2);o=VI(.15*math.sin(T*.9),2.5+.22*b,-.6)
    K=[(T0,(.1,2.3,-4.4),(0,2.4,-.6),-16,700,'l'),(c+.1,(-.6,2.45,-2.3),(0,2.45,-.6),6,840,'g'),(al-.05,(.25,2.55,-1.85),(0,2.5,-.6),-8,900,'l'),(al+.35,(.05,2.52,-1.50),(0,2.52,-.6),5,940,'g'),(fm,(-.1,2.55,-1.9),(0,2.5,-.6),16,820,'l')]
    s=br_(T,K,.01,q=.30,ch=(None,0.,0.),fala=fal(T,'c2'),luzp=[(tuple(o+VI(0,-.4,-1.6)),(1.1+.5*b,.7,1.3-.5*b),.5,0)]);G=[]
    for k in range(26):
        a=k*2.4+T*(.5+.25*(k%3));r=1.0+.9*((k*7)%11)/11;p=o+VI(r*math.cos(a),-.5+1.9*(((k*5)%13)/13-.4)+.15*math.sin(T*2+k),r*math.sin(a)*.8+.2);G.append(roda(CAB*np.float32([2.4,2.4,2.4,1,1,1,1,1]) if k%3==0 else DEN*np.float32([.16,.16,.16,1,1,1,1,1]),T*90+k*40,1.,p,T*60+k*20,k*30))
    s.d.append((np.concatenate(G),ALHO5))
    s.g3('vampiro',o,T,0,.3,modo='boia',queim=1,capa=1,rol=12*b,arf=-16+6*math.sin(T*1.4),boca=fal(T,'c2',g=1.15),sorri=.95,ab=.40,sobe=.9,me=(-420,130+60*b,180),md=(420,130-60*b,180),mE='aberta',mD='aberta',vento=.12,cab=(0,-10,9*b),olha=cpos(s))
    ef(s,T,lambda O,Z:fumaca(O,s.cm,Z,T,[s.pt['v']['topo']],16,.6,.05,(.45,.35,.50),.9,dur=1.4),False);fo_=sm(T0,T0+.25,T)
    def der(O):   # derrete e gira a cor
        yy=_ry/H;w=11*fo_;O=cv2.remap(O,_rx+w*np.sin(yy*15+T*3.2)+.6*w*np.sin(yy*31-T*4),_ry+w*np.sin(_rx/W*11+T*2.6),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);r=np.hypot((_rx-540)/540,(_ry-900)/960);l=O.mean(2,keepdims=True);h=6.283*(r*.55-T*.55);tn=np.stack([1+.55*np.cos(h+k*2.094) for k in range(3)],-1).astype(np.float32);m=np.clip(r*1.25-.42,0,1)[...,None]*.85*fo_;return O*(1-m)+(O*.45+l*.75)*tn*m
    s.p['rosto']=der;s.p['cromo']=.5+.4*b*b;s.p['flash']=.6*(1-sm(0,.2,t))**2;return s
VC=VI(-.1,1.22,-.7)
def AC(t,d,T):   # corta a brisa: capa pegando fogo
    T0=T-t;fm=T0+d;h=v0('h2');su=ww('h2','sua');v=v0('v3');en=ww('v3','então');r_=VI(.62,1.52,-.35)
    K=[(T0,(.70,1.55,-2.2),(.18,1.30,-.55),-8,800,'l'),(su-.10,(.60,1.52,-2.05),(.18,1.32,-.55),-3,840,'l'),(su+.24,(-.95,1.35,-1.9),(.0,1.22,-.5),8,820,'g'),(v-.15,(-.85,1.33,-1.85),(.0,1.24,-.5),4,840,'l'),(v+.14,(-.12,1.26,-1.55),(-.1,1.20,-.7),-4,900,'g'),(fm,(-.10,1.25,-1.42),(-.1,1.20,-.7),1,980,'l')]
    s=br_(T,K,.03+.25*pul(t,0,6),q=.55,ch=(None,0.,0.),sol=.25,luzp=[((-.1,1.3,.1),(3.4*(1+.2*math.sin(T*17)),1.6,.45),.3,0)]);pis=.09
    ab=.46;w1=max(0,1-abs(T-(en-.32))/.10);olh=r_+VI(0,0,0) if T<su+.4 else VI(.35,1.0,.2) if T<en-.15 and T>v-.4 else cpos(s)
    vamp(s,T,VC,0,modo='senta',queim=1,ab=ab*(1-.9*w1),boca=fal(T,'v3',g=.9),sorri=.0 if T<en else .3,olha=olh,sobe=.5*(T>en),me=(-220,640,230),md=(220,640,230),mE='mesa',mD='mesa',cab=(0,0,6*math.sin(T*1.1)));ag=math.sin(T*22)
    if T<v+.05: ruiva(s,T,r_,18,boca=fal(T,'h2',g=1.2),grito=.35,medo=.35,ab=1.15,sorri=0.,olha=VC,me=(-250-40*ag,260+80*ag,330),md=(270+40*ag,240-80*ag,330),mE='aberta',mD='aberta',incl=16,lat=-4)
    s.d+=[(caixa((-.45,0,-1.0+.35),(.25,.44,-.35),TERR,1.,so=True),PLAT)] if 0 else [(roda(ESF,0,(.40,.24,.34),(-.1,.22,-.50)),COG[2])]
    ef(s,T,lambda O,Z:arde(O,Z,s,T,f=1.15,vel=(0,.7,.2),n=95,r=.075),False);s.p['flash']=.8*(1-sm(0,.10,t))**2;s.p['cromo']=.9*pul(t,0,5);return s
T_A=fv('v3')+.95                 # porta 2 abre: onda
def P2(t,d,T):   # corre pegando fogo, abre a porta 2, leva a onda; todo molhado
    T0=T-t;fm=T0+d;u=T-T_A;a=v0('v4');ap=u>.10;o=anda(T,[(T0,(-.6,1.72,-2.4)),(T_A-.05,(PX[1]+.12,1.72,2.25))]);mol=T>a-.35;of=VI(-.05,1.22,-1.3)
    K=[(T0,(.9,1.0,-3.6),(-.3,1.3,-1.),-12,720,'l'),(T_A-.10,(.8,1.2,-1.2),(0,1.4,3.),-5,740,'l'),(T_A+.25,(1.1,1.5,-4.4),(0,1.1,1.),8,680,'g'),(a-.50,(.6,1.0,-5.0),(0,.9,-.6),-6,720,'l'),(a-.10,(.18,1.05,-2.75),(-.05,1.12,-1.3),4,860,'g'),(ww('v4','e')-.05,(.10,1.12,-2.55),(-.05,1.15,-1.3),0,920,'l'),(ww('v4','todo'),(-.20,1.16,-2.20),(-.05,1.17,-1.3),-6,900,'g'),(fm,(-.14,1.17,-2.05),(-.05,1.18,-1.3),-1,980,'l')]
    s=br_(T,K,.04+.5*pul(T,T_A,3.),q=.66,ch=(None,sm(T_A-.12,T_A+.10,T),0.),sol=.35);s.d+=onda_(u) if u<2.7 else []
    if not mol:
        if u<.12: vamp(s,T,o,180,modo='corre',fase=(T-T0)*13,queim=1,medo=.6,ab=1.1,grito=.5,me=(-330,150+80*math.sin(T*21),240),md=(330,150-80*math.sin(T*21),240),mE='aberta',mD='aberta')
        else: v=u-.12;s.g3('vampiro',VI(.12+.2*v,1.5+.9*v-.75*v*v,2.1-2.9*v),v*2+.2,0,.35,modo='cai',queim=1,capa=1,rol=140*v,arf=-60*v,grito=.6,medo=.7,ab=1.15,me=(-420,90+80*math.sin(v*15),150),md=(420,90-80*math.sin(v*14),150),mE='aberta',mD='aberta')
    else: vamp(s,T,of,6,modo='senta',ab=.42,boca=fal(T,'v4',g=1.),sorri=.1 if T<ww('v4','todo') else .4,sobe=.35,olha=cpos(s),me=(-230,612,235),md=(230,612,235),mE='mesa',mD='mesa',cab=(0,4,7*math.sin(T*1.2)));px=-1.9+2.1*(T-a+.1);s.d+=patinho((px,.02+.03*math.sin(T*9),-.62),-90,.95,6*math.sin(T*7))
    if mol: s.d.append((roda(ESF,0,(.44,.24,.36),(-.05,.22,-1.10)),COG[1]))
    def ex(O,Z):
        if not mol: O=arde(O,Z,s,T,f=.9*(1-sm(.12,.30,u)),vel=(0,.6,-.9),n=90,r=.075) if u<.30 else O
        if .1<u<1.2: O=fumaca(O,s.cm,Z,T,s.pt['v']['peito'],22,1.3,.14,(.60,.58,.60),1.3*(1-sm(.6,1.2,u)),dur=1.)
        if mol: 
            k=(T*2.2)%1;P=np.stack([s.pt['v'][q]+VI(0,-.05-.7*((k+i*.27)%1)**1.6,-.05) for i,q in enumerate(('orE','orD','omE','omD','mL','mR'))]);O=O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(6,.010),np.tile(np.float32([2.0,1.5,.9]),(6,1)),np.full(6,.8),None,est=None),(W,H));O=fumaca(O,s.cm,Z,T,[s.pt['v']['topo']],12,.5,.05,(.55,.52,.56),.6,dur=1.5)
        return O
    ef(s,T,ex,False);s.dof=.06*(T>a-.4);s.p['cromo']=.8*pul(T,T_A,4);return s
T_K=fv('v5')+.22                 # a chave entra
T_G=T_K+.62                      # estoura o alho
def P3_(t,d,T):   # cadeado, pressa, clique, luz dourada, avalanche
    T0=T-t;fm=T0+d;h=v0('h3');en=ww('h3','enfia');a=v0('v5');bu=ww('v5','não');g=T-T_G;o=VI(CADC[0]-.26,1.72,CADC[2]-.62);so=.45+.55*sm(T_K,T_G,T);tr=math.sin(T*31);c0=CADC+VI(0,-.045,-.15);err=0. if T>T_K-.08 else .055*math.sin(T*9.5)+.02*math.sin(T*23);avan=.5+.5*math.sin(T*9.5*2)
    K=[(T0,(.35,1.75,.3),(1.55,1.45,2.4),-8,760,'l'),(en-.05,(.55,1.70,.55),(1.6,1.40,2.5),-3,800,'l'),(en+.28,(2.75,1.45,1.55),(1.75,1.25,2.6),9,860,'g'),(a-.10,(2.72,1.42,1.62),(1.75,1.25,2.6),4,900,'l'),(a+.20,(2.42,1.62,1.62),(1.62,1.62,2.3),-6,900,'g'),(bu-.12,(2.40,1.62,1.64),(1.62,1.62,2.3),-3,940,'l'),(bu+.18,(2.30,1.18,2.32),tuple(CADC+VI(0,-.03,0)),6,900,'g'),(T_K+.10,(2.28,1.17,2.36),tuple(CADC+VI(0,-.03,0)),2,980,'l'),(T_G-.05,(.75,1.45,-.7),(1.5,1.35,3.),-8,760,'g'),(T_G+.30,(.4,1.75,-3.6),(1.1,1.2,1.4),6,700,'g'),(fm,(.75,1.35,-2.5),(1.05,.95,.8),-4,760,'l')]
    ab=sm(T_G-.03,T_G+.09,T);s=br_(T,K,.05+.25*(T<T_G)*sm(T_K-.4,T_G,T)+.9*pul(T,T_G,3.),q=min(1.,.72+.27*sm(T0,T_G,T)),ch=(None,1.,ab if ab>0 else 0.),sol=so,tr=False,luzp=[((PX[2],1.3,ZP-.35),tuple(np.array((7.,4.8,1.6))*sm(T_K+.05,T_G,T)*(1-sm(.1,.8,g))),.3,0)])
    if g<=0: s.d+=cadeado(sm(T_K+.05,T_K+.12,T))
    s.d+=avalanche(g+.02) if g>-.02 else []
    kp=c0+VI(err,.35*err*math.sin(T*13),-.045*(1-avan) if T<T_K-.08 else .055*sm(T_K-.05,T_K+.04,T))
    if g<.12:
        l=loc(o,180-14,kp+VI(.055,-.10,-.03));vamp(s,T,o,180-14,boca=fal(T,'v5',g=1.1),medo=.5,ab=.62 if T<T_K else 1.,sorri=0.,oD='chave',md=tuple(l),vento=.16,olha=CADC if not(a<T<bu) else CADC+VI(.35,.15,-.3),treme=.5,incl=7,cab=(0,0,4*tr))
    else: w=g-.12;s.g3('vampiro',VI(o[0]-.55*w,max(1.05,1.62+.6*w-1.3*w*w),o[2]-1.6*w),w*2,0,.35,modo='cai',capa=1,rol=-30*w,arf=-40*w,grito=.75,medo=.9,ab=1.15,me=(-420,60+80*math.sin(w*15),150),md=(420,60-80*math.sin(w*14),150),mE='aberta',mD='aberta')
    if T<T_G+.25: rx_=VI(.55,1.64,1.75);ruiva(s,T,rx_,140,boca=fal(T,'h3',g=1.2),grito=.25,medo=.3,sorri=.1,ab=1.1,olha=CADC if T<a+.1 or T>bu else o,md=(280,330+60*tr,300),me=(-260,340-60*tr,300),mD='aponta',mE='aberta',incl=10)
    def ex(O,Z):
        if T_K-.02<T<T_K+.3: O=lampejo(O,s.cm,CADC+VI(0,-.02,-.06),.5*(1-(T-T_K)/.3),(.5,1.3,2.),.03)
        for k in range(3):
            q=T_K-1.0+k*.34
            if T<T_K: O=CI.faiscas(s.cm,Z,T,q,CADC+VI(0,-.04,-.05),(0,.5,-.7),22,1.2,.30,CI.LJ,O,k)
        O=lampejo(O,s.cm,(PX[2],1.3,ZP-.2),.9*sm(T_K+.1,T_G,T)*(1-sm(.0,.5,g)),(.5,1.3,2.),.30);O=lampejo(O,s.cm,s.pb,.2,(.2,.7,1.9),.1);return O
    ef(s,T,ex,False);s.p['quente']=.5*so
    def lente(O):   # um dente de alho bate na lente; depois tudo fica branco de alho
        if g<.42: return O
        b=sm(.95,1.35,g);r=np.hypot((_rx-540)/620,(_ry-1010)/1080);m=np.clip((b*1.9-r)*3,0,1)[...,None]*0+np.clip((r-(1.55-1.75*b))*3.,0,1)[...,None]*(b>0);return O*(1-m)+m*np.float32([.62,.80,.88])
    s.p['rosto']=lente;s.p['flash']=.75*pul(T,T_G,9)+.9*sm(fm-.10,fm,T)**2;s.p['cromo']=.9*pul(T,T_G,4);return s
def VO(t,d,T):   # acorda no quintal... ou não
    T0=T-t;fm=T0+d;a=v0('v6');br=ww('v6','era');c=v0('c3');ou=ww('c3','ou');fi=ww('c3','fico');pt=fv('v6')+.05;px=-6.2+4.2*(T-pt)
    K=[(T0,(.10,1.16,-.32),(0,1.15,.6),10,900,'l'),(a+.05,(.06,1.18,-.55),(0,1.15,.6),4,880,'g'),(br-.05,(.0,1.18,-.62),(0,1.14,.6),0,900,'l'),(br+.35,(-.75,1.35,-2.7),(0,1.25,.9),-5,860,'g'),(pt+.15,(-.70,1.4,-2.8),(0,1.4,1.2),-3,860,'l'),(c-.30,(-.35,1.25,-3.2),(0,2.2,2.6),3,800,'g'),(c+.05,(.0,1.20,-3.0),(0,1.9,2.),-2,820,'l'),(ou-.12,(.10,1.22,-1.15),(0,1.16,.6),5,900,'g'),(fi+.05,(.04,1.20,-.95),(0,1.15,.6),-3,940,'l'),(fm,(.0,1.14,-.22),(.02,1.15,.6),4,1000,'l')]
    s=quin(T,K,.02+.10*pul((T-pt)%.42,0,9)*(pt<T<c+1.2));s.d+=sofa_(SOF);ca=T>c-.1;ba=math.sin(T*4.2);olh=cpos(s) if T<pt+.2 or T>c+.15 else VI(px,3.2,4.6)
    if T>pt-.3 and px<7: s.d+=patinho((px,.2+.22*abs(math.sin(T*7.4)),4.35),-90 if T<c else -90+75*sm(c,c+.4,T),4.6,5*math.sin(T*7.4))
    al=T<br+.6;p=(230,600,245)
    vamp(s,T,SEN,0,modo='senta',ab=(1.1 if T<T0+.30 else .46)+.5*(pt+.25<T<c-.1),boca=max(fal(T,'v6',g=.95),fal(T,'c3',g=1.15)),sorri=.95 if ca else .5*(T>br),medo=.35*(pt+.25<T<c-.1),sobe=.8*(T>pt),olha=olh,md=tuple(mx(p,(340,240+50*ba,250),sm(c-.1,c+.2,T))),me=tuple(mx((-230,612,235),(-380,200-50*ba,230),sm(c-.1,c+.2,T))),mE='aberta' if ca else 'mesa',cab=(0,0,8*ba*ca+4*math.sin(T*1.2)),lat=6*ba*ca)
    top=s.pt['v']['topo'];s.d.append((np.concatenate([roda(CAB*np.float32([.95,.95,.95,1,1,1,1,1]),20,1.,top+VI(.02,.018,.0),0,14),roda(DEN*np.float32([.05,.05,.05,1,1,1,1,1]),0,1.,top+VI(-.06,-.005,-.02),30,80)]),ALHO5));L_=sm(pt+.3,c,T)
    if L_>0: s.pl=[lua((.20,.46,.86),.085*(1-L_))];s.d+=lua5(T,(3.0,6.95,13.),.9+1.1*L_,fal(T,'c3'))
    s.p['antes']=lambda O,Z,T_,t_:trago(s,T,O,Z,.8);s.dof=.08*(T<br or T>ou);s.p['flash']=.9*(1-sm(0,.22,t))**2;s.p['cromo']=.5*pul(T,pt,4);return s
CENAS=[(0,QU),(T_V+1.62,CH),(v0('h1')-.38,DE),(fv('h1')+.18,ES),(fv('v1')+.20,P1),(T_B,EX),(v0('c2')-.42,BR),(v0('h2')-.12,AC),(fv('v3')+.12,P2),(fv('v4')+.16,P3_),(T_G+1.45,VO)]
CENAS=[(round(math.ceil(a*FPS-1e-6)/FPS,5),f_) for a,f_ in CENAS]
sofa_((0,0,0));C3.pronto()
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
