"""filme.py — "Fui jantar na casa dela e quase não saí": o vampiro, a caçadora e o amanhecer. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/caminho/do/projeto/nv/';sys.path[:0]=[_B+'k49',_B+'k29',_B+'k32'];os.environ['S2']='1'
import random
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
import gente3d as G3
from lugar49 import *
import cine as CI
FPS=60;VELS=dict(n=1.,v=1.,h=1.,c=1.);K='k49/';CAIO=13;RWD=int(os.environ.get('RW','1080'));RHT=RWD*16//9
W_=json.load(open(B+K+'w.json'));0
SEQ=[('n1_0',.70),('n2_2',.35),('n3_0',1.40),('n4_0',.45),('v1_0',.50),('h1_0',.45),('n5_0',1.15),('h2_0',.45),('n6_1',.50),('c1_9',.35),('h3_1',.35),('n7_0',4.45),('v2_2',.55),('h4_0',.45),('h5_1',1.55),('v3_0',.35),('h6_1',.50),('h7_0',5.95),('n8_1',.45),('c2_9',1.55)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
FIM=round(fv('c2')+.62,3)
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
    if s.set!='corredor': O=ceu_sol(O,Z,s.cm,T,s.p['ceu'],s.p.get('noite',0.))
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
# ================= A QUEDA (começo e fim)
Tf=fv('n1')+.10;TR=v0('n3')-.95;TP=v0('n3')-.24
def tq(T):   # tempo do mundo: corre, congela, volta
    if T<Tf: return T
    if T<TR: return Tf+.10*(1-math.exp(-(T-Tf)*4))/4
    return max(0,(Tf)*(1-((T-TR)/(TP-TR))**1.4))
def pq(u): return np.array([.25*math.sin(u*.9),YJ+2.3*u-2.75*u*u,.25-4.6*(1-math.exp(-1.6*u))])
def sq(T,cm,trem=0.):
    s=S_(T,cm,'queda',SOLQ,0);s.si=0.;s.disco=0.;s.seco=1.;s.via=0.;s.est=0.;s.p['ceu']=SOLQ;s.am=(.060,.072,.125);s.l=[(tuple(SOLQ),(3.9,1.95,.80),.012,1),((.5,.55,-.7),(.20,.26,.42),.5,1),((0,62.7,1.2),(3.0,1.7,.7),.3,0),((0,.8,-8.6),(.10,.55,.66),1.0,0)];s.fill=(.40,.34,.42);s.ex=.98;s.fog=.0020;s.p['noite']=.12;s.vol=[];s.p['semchao']=1;return s
def caindo(s,T,o,u,rol=0.,arf=0.,yawt=0.,rumo=0.,**kw):
    k=dict(modo='cai',grito=.75,medo=.9,ab=1.15,me=(-430+50*math.sin(u*11),40+90*math.sin(u*13),120+160*math.sin(u*9)),md=(440+40*math.sin(u*12+1),70+90*math.sin(u*14+2),120+160*math.sin(u*10+2)),mE='aberta',mD='aberta');k.update(kw);s.g3('vampiro',o,u+.2,rumo,.35,rol=rol,arf=arf,yawt=yawt,**k)
def camr(T,K,pos,trem=0.,tm=None): return cam(T,[(k[0],np.array(k[1],float)+pos,np.array(k[2],float)+pos,*k[3:]) for k in K],trem)
def QU(t,d,T):
    u=tq(T);P=pq(u);cong=T>=Tf;a=v0('n1');cai=ww('n1','caindo');fo=ww('n1','pegando')
    K=[(0,(.9,-.5,-6.2),(0,-.2,0),-14,820,'l'),(.42,(.35,-.7,-4.6),(0,-.2,0),6,900,'l'),(.95,(-1.5,-2.9,-1.2),(0,-.35,0),-16,760,'g'),(cai-.22,(-1.1,-2.7,-1.9),(0,-.35,0),-9,800,'l'),(cai+.18,(.8,3.3,-1.5),(0,-.5,0),14,760,'g'),(fo-.35,(.2,3.0,-1.9),(0,-.5,0),-6,820,'l'),(fo+.05,(-.45,.15,-1.75),(0,-.12,0),12,900,'g'),(Tf,(.1,-.1,-1.95),(0,-.14,0),4,960,'l'),(Tf+.55,(2.7,-.9,-1.7),(0,-.45,0),-12,820,'g'),(Tf+1.35,(2.2,1.3,1.9),(0,-.40,0),-6,840,'l'),(TR,(1.4,1.7,2.5),(0,-.40,0),4,880,'l'),(TP+.02,(.0,.2,-5.2),(0,-.2,0),40,560,'g')]
    s=sq(T,camr(T,K,P,.10*(not cong)+.5*pul(T,0,6)));s.d+=cacos(u*.85,(0,YJ-.1,0),vel=6.5) if u<2.6 else [];s.d+=agua_(T,99.)
    fr_=sm(fo-.3,fo+.1,T);caindo(s,T,P,u,rol=(24*math.sin(u*2.1+.4))*(1-.5*fr_),arf=(-38+30*math.sin(u*2.4))*(1-.55*fr_),yawt=(60*math.sin(u*1.5))*(1-.8*fr_),grito=.85 if u<1.2 else .55,olha=cpos(s) if T>fo-.2 else None)
    def an(O,Z,T_,t_):
        for c in range(3): O=lampejo(O,s.cm,s.pt['v']['peito']+np.array([0,-.2,.3]),.010*(1+.3*math.sin(u*31+c)),(.15,.5,1.1),.22)
        O=arde(O,Z,s,u,f=1.9,vel=(0,1.5+1.2*min(1,u),.25),n=150,cab=False,r=.12);O=fumaca(O,s.cm,Z,u*1.3,P+np.array([0,.55,.15]),24,2.6,.17,(.06,.055,.06),.8,(0,.6,.2))
        for i in range(3): O=CI.faiscas(s.cm,Z,u,.02+i*.9,pq(.02+i*.9),(0,.9,-.5),80,5.,.9,CI.LJ,O,i)
        return O
    s.p['antes']=an;s.p["flash"]=.35*(1-sm(0,.13,T))**2 if T<.2 else .9*sm(TP-.12,TP+.02,T)**2;s.p['cromo']=.6*pul(T,0,5)+(1.2*sm(TR,TR+.2,T))
    if cong and T<TR: g=.75*sm(Tf,Tf+.12,T);s.p['rosto']=lambda O:O*(1-g*.35)+g*.35*O.mean(2,keepdims=True)*np.float32([1.25,1.02,.88])
    return s
# ================= A PORTA
VP=np.array((-.05,1.72,-.98));HP=np.array((.10,1.64,.95))
def cor_(T,K,trem=0.,porta_a=0.,ver=None):
    s=S_(T,cam(T,K,trem),'corredor',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=0.;s.est=0.;l=porta_a
    s.am=(.040,.030,.038);fl=1+.05*math.sin(T*17)*math.sin(T*7.3)+.03*math.sin(T*31);s.l=[((0,2.36,-3.5),(3.0,1.9,1.05),.16,0),((0,2.42,1.4),(4.4,2.8,1.5),.20,0),((-.98,1.98,-.16),(.62*fl,.36*fl,.16*fl),.07,0),((.98,1.98,-.16),(.62*fl,.36*fl,.16*fl),.07,0),((.75,1.7,-1.75),(.75,.85,1.30),.35,0),((0,2.40,3.2),(3.4,2.1,1.1),.20,0),((-1.1,1.95,-4.0),(1.1*fl,.62*fl,.28*fl),.08,0),((-.75,2.1,1.0),(.9*l,.62*l,.42*l),.3,0)];s.fill=(.13,.105,.15);s.ex=1.02;s.fog=.0006
    s.vol=[((0,2.7,-3.2),(0,-1,0),(1.3,.85,.5),40),((0,2.7,-5.9),(0,-1,0),(1.2,.8,.45),40),((0,1.6,2.2),(0,-.15,-1),(2.4*l,1.6*l,.9*l),26)];s.p['neb']=.024;s.p['esp']=.9;s.d+=porta(porta_a)+chamas_(T,'corredor');return s
def PO(t,d,T):   # três noites sem comer -> a porta abre -> só entra convidado -> "posso entrar?"
    T0=T-t;fm=T0+d;a=v0('n3');co=ww('n3','comer');el=ww('n3','aí');b=v0('n4');v1=v0('v1');h=v0('h1');cv=ww('n4','vampiro');ne=ww('h1','ninguém');dv=ww('h1','devagar');ab_=1.*sm(el+.75,el+1.45,T)
    hand=np.array((.20,1.42,-.06));en=fv('h1')+.05
    K=[(T0,(.18,1.50,-.42),(.06,1.52,-.98),10,820,'l'),(a+.05,(.10,1.50,-.14),(-.02,1.62,-.98),-4,820,'g'),(co-.12,(.05,1.52,-.20),(-.03,1.62,-.98),0,880,'l'),(co+.18,(-.28,.95,-.10),(-.04,1.02,-.98),-9,800,'g'),(el-.06,(-.24,.98,-.14),(-.04,1.04,-.98),-5,840,'l'),(el+.38,(1.16,1.50,-1.05),(-.02,1.56,-.62),7,640,'g'),(b-.10,(1.12,1.56,-.98),(.02,1.58,-.56),2,690,'l'),(b+.28,(.12,1.50,-.55),(.10,1.46,.95),-6,760,'g'),(cv-.10,(.02,1.52,-.42),(.10,1.48,.95),-1,800,'l'),(cv+.26,(-.42,1.44,.86),(.02,1.50,-.7),9,640,'g'),(cv+1.2,(-.28,1.48,.74),(.02,1.54,-.7),3,680,'l'),(cv+1.5,(.30,1.62,.44),(.0,1.64,-.7),-8,760,'g'),(v1-.05,(.20,1.62,.36),(.0,1.66,-.7),-3,820,'l'),(v1+.16,(.02,1.66,.26),(.0,1.66,-.7),4,880,'g'),(h-.10,(.0,1.66,.22),(.0,1.67,-.7),1,920,'l'),(h+.24,(-.18,1.55,-.18),(.10,1.54,.95),-7,840,'g'),(dv+.05,(-.06,1.57,-.05),(.10,1.56,.95),-1,920,'l'),(dv+.40,(.42,1.40,.02),(.10,1.55,.95),9,820,'g'),(ne-.16,(.34,1.46,.10),(.10,1.56,.95),4,900,'l'),(ne+.16,(.10,1.62,.24),(-.02,1.64,-.7),-6,860,'g'),(en,(.06,1.62,.34),(-.02,1.64,-.7),0,900,'l'),(fm,(.45,1.40,1.55),(-.02,1.5,-.3),10,700,'g')]
    s=cor_(T,K,.02,ab_);nap=T>cv-.4 and T<en;o=anda(T,[(cv-.5,VP),(cv+.1,(-.02,1.72,-.62)),(en,(-.02,1.72,-.62)),(fm,(-.05,1.72,.35))]);wk=T>en
    emp=nap and T<v1-.15;px=.5+.5*math.sin((T-cv)*7.5);wall=np.array((-.24,1.44,-.07))
    kw=dict(oD='flor',md=(175,560,330))
    if co-.1<T<el+.3: kw.update(me=(-70,470,190),md=mx((175,560,330),(300,800,200),sm(co-.1,co+.15,T)*(1-sm(el-.05,el+.3,T))))   # mão na barriga vazia
    if emp: k=sm(cv+.05,cv+.4,T);g=loc(o,180,wall);kw.update(me=tuple(mx((-250,700,120),(g[0],g[1],g[2]-60+26*px),k)),mE='aberta')
    if v1-.15<=T<h+.2: kw.update(md=(130,330,360))
    ol=(cpos(s) if T<el or cv-.1<T<v1-.2 else HP) if T<en else HP
    s.g3('vampiro',o,T,180,.30,modo='anda' if wk or cv-.5<T<cv+.1 else 'pe',fase=(T-en)*7.5,capa=1,vento=.05+.16*wk,olha=ol,boca=fal(T,'v1',g=1.),sorri=(.75 if (T>v1-.2 or el<T<b) else .15),ab=(.62 if a<T<co+.8 else 1.),medo=.55*emp+.45*(co<T<co+1.),sobe=.6*(T>v1-.1)+.8*(dv<T<ne+.5),incl=(9+5*px)*emp+4*(v1<T<h),lat=4*math.sin(T*1.7),cab=(0,0,7*(T>v1-.1)),**kw)
    if ab_>.02: s.g3('cacadora',HP,T+.4,0,.35,boca=fal(T,'h1',g=1.1),sorri=.65,ab=.78,olha=o if T<h-.1 or T>ne else mx(o,cpos(s),.45),cab=(0,0,-6+4*math.sin(T*1.8)),lat=-3,me=(-215,760,70),md=(230,330+16*math.sin(T*2.3),260) if T<h else (240,270+22*math.sin(T*3),280),mD='solta',sobe=.35)
    s.dof=.10
    def an(O,Z,T_,t_):
        if emp: O=grava(O,s.cm,T,cv+.25,(-.24,1.44,-.05),1.)
        if en<T<en+.5: O=grava(O,s.cm,T*2.4,en*2.4-1,(0,1.4,-.05),1.2*(1-(T-en)/.5));O=CI.faiscas(s.cm,Z,T,en,(0,1.4,-.02),(0,.3,.5),90,2.6,.6,np.float32([[1.2,1.2,3.],[.4,.3,2.6],[.1,.05,1.5],[.05,.02,.4]]),O,4,1.4)
        return O
    s.p['antes']=an;s.p['flash']=max(1.*(1-sm(0,.18,t))**2,.0);s.p['cromo']=.8*pul(T,T0,5);return s
# ================= O JANTAR
SV=np.array((-.42,1.27,4.50));HV_=np.array((.42,1.25,4.50));ZF_=1.30
def sal(T,K,trem=0.,luz=1.,sol=0.,ab=0.,mao_=1.):
    """sol 0..1 = quanto do amanhecer entrou; ab = quanto a cortina abriu"""
    K=[(k[0],k[1],k[2],k[3],k[4]*ZF_,k[5]) for k in K];s=S_(T,cam(T,K,trem,mao_),'sala',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=0.;s.est=0.;l=luz*(1-.55*sol);fl=1+.05*math.sin(T*17)*math.sin(T*7.3)+.03*math.sin(T*31)
    fg=1+.16*math.sin(T*9.1)*math.sin(T*5.3)+.09*math.sin(T*23+1)+.05*math.sin(T*41);nt=min(1.,ab*1.2)*(1-sol)
    s.am=(.030*l+.045*sol,.022*l+.034*sol,.030*l+.030*sol);s.l=[((0,2.62,3.6),(2.1*l*fl,1.40*l*fl,.78*l*fl),.34,0),((-.98,1.38,3.62),(.50*l*fl,.30*l*fl,.13*l*fl),.07,0),((2.70,.44,ZL),(2.3*l*fg,1.10*l*fg,.38*l*fg),.16,0),((-1.98,2.18,6.98),(.80*l*fl,.46*l*fl,.18*l*fl),.08,0),((1.98,2.18,6.98),(.80*l*fl,.46*l*fl,.18*l*fl),.08,0),((-1.2,2.05,1.5),(1.45*l,1.12*l,1.02*l),.40,0)]
    s.l.append((tuple(SOLS),(6.5*sol,4.0*sol,1.95*sol),.015,1) if sol>.01 else ((1.5,2.2,2.0),(.80*l,.72*l,.95*l),.4,0))
    if nt>.02: s.l.append((nor3((-.35,.42,.9)),(.55*nt,.95*nt,1.9*nt),.03,1))
    else: s.l.append(((-2.95,1.95,5.62),(.55*l*fl,.32*l*fl,.13*l*fl),.08,0))
    s.fill=(.135*l+.40*sol,.10*l+.27*sol,.125*l+.20*sol);s.ex=1.0;s.fog=.0006;s.p['ceu']=SOLS;s.p['noite']=1.-sol;s.p['neb']=.020+.004*sol;s.p['esp']=.9;s.luz_=l
    s.vol=[((0,2.5,3.7),None,(1.3*l,.8*l,.42*l),0),((-.98,1.35,3.62),None,(.6*l,.34*l,.13*l),0),((2.7,.6,ZL),None,(1.0*l*fg,.42*l*fg,.10*l*fg),0)]+([((x,3.6,8.6),(-SOLS[0]*.4,-.38,-1),(1.7*sol,1.05*sol,.5*sol),17) for x in(-.7,.7)] if sol>.01 else [((0,3.7,8.4),(.22,-.42,-1),(.35*nt,.62*nt,1.25*nt),20)] if nt>.02 else [])
    for g in(-1,1): s.d.append((cortinao(g,g*1.62,g*(-.05+1.15*ab),T,s=g*2.),CORT))
    s.d+=chamas_(T,'sala')+[(np.concatenate(TACAS),C3.CRS)]
    return s
_pt=np.random.default_rng(2).random((90,4))
def ar(s,T,extra=None,sol=0.):
    """poeira dourada no ar e o resto do efeito da cena"""
    def an(O,Z,T_,t_):
        P=(_pt[:,:3]*[6,3.,6]+np.array([.05*T,.03*T,0])+.08*np.sin(T*.7+_pt[:,3:4]*20))%[6,3.,6]+[-3,.2,1.2];S=CI.bolas(s.cm,Z,P,.0018+.0022*_pt[:,3],np.tile(np.float32([.45,.85,1.35]),(90,1)),(.10+.34*np.sin(T*1.3+_pt[:,3]*40)**2)*(s.luz_+3*sol),None);O=O+cv2.resize(S,(W,H));x_,y_,z_=pj1(s.cm,(2.95,.4,ZL));O=O+cv2.resize(CI.fogo(s.cm,Z,T,[(3.0,.22,ZL+q) for q in(-.26,-.12,0,.12,.26)],(-.02,.25,0),46,.50,.075,CI.LJ,.75*min(1.2,s.luz_),chao=False),(W,H)) if z_>.6 and -700<x_<1780 else O;return extra(O,Z) if extra else O
    s.p['antes']=an
def casal(s,T,kv=None,kh=None,pv=SV,ph_=HV_,dv=0.,rv=12.,rh=-12.):
    if kh is not None: s.g3('cacadora',ph_,T+.6,rh,.42,**dict(dict(modo='senta',sorri=.45,ab=.80,olha=mx(pv,cpos(s),.25),me=(-150,500,330),md=(170,495,330),mE='mesa',mD='mesa'),**kh))
    if kv is not None: s.g3('vampiro',pv,T+dv,rv,.42,**dict(dict(modo='senta',sorri=.45,olha=mx(ph_,cpos(s),.25),me=(-175,505,340),md=(150,505,340),mE='mesa',mD='mesa'),**kv))
def ME(t,d,T):   # sorriso, vinho, pescoço -> pão de alho -> "tô queimando por dentro"
    T0=T-t;fm=T0+d;a=v0('n5');so=ww('n5','surriso');vi=ww('n5','vinho');pe=ww('n5','pescoço');h=v0('h2');es=ww('h2','essa');n=v0('n6');en=ww('n6','engoli');c=v0('c1');qe=c;dn=ww('c1','dentro');h3=v0('h3')
    K=[(T0,(.0,3.05,.2),(0,1.0,4.2),16,560,'l'),(a+.10,(.55,1.72,2.05),(0,1.05,4.3),-7,700,'g'),(so-.26,(.30,1.60,2.30),(0,1.08,4.35),-2,740,'l'),(so+.06,(-.34,1.28,3.72),(-.42,1.20,4.5),6,860,'g'),(vi-.20,(-.38,1.26,3.80),(-.42,1.20,4.5),1,920,'l'),(vi+.10,(-.10,1.20,3.35),(.0,1.16,4.4),-8,800,'g'),(pe-.18,(.02,1.20,3.40),(.0,1.16,4.4),-2,860,'l'),(pe+.12,(-.02,1.24,3.62),(.42,1.08,4.5),9,900,'g'),(h-.22,(.06,1.22,3.70),(.42,1.10,4.5),3,980,'l'),(h+.12,(.20,1.30,3.05),(.02,1.18,4.4),-5,820,'g'),(es-.10,(.10,1.28,3.18),(.0,1.17,4.4),0,860,'l'),(es+.25,(-.20,1.36,3.72),(.42,1.19,4.5),7,880,'g'),(n-.20,(-.10,1.32,3.70),(.42,1.19,4.5),2,960,'l'),(n+.12,(.26,1.32,3.70),(-.42,1.19,4.5),-6,880,'g'),(en-.12,(.18,1.30,3.72),(-.42,1.20,4.5),0,980,'l'),(en+.18,(-.10,1.40,3.10),(-.20,1.14,4.4),8,800,'g'),(c-.18,(-.18,1.36,3.18),(-.26,1.16,4.4),3,840,'l'),(c+.08,(-.62,1.22,3.55),(-.42,1.20,4.5),-12,720,'g'),(dn-.10,(-.52,1.22,3.62),(-.42,1.22,4.5),-5,780,'l'),(dn+.18,(.55,1.62,2.55),(-.10,1.22,4.4),10,700,'g'),(h3-.12,(.42,1.55,2.70),(-.05,1.20,4.4),4,740,'l'),(h3+.16,(-.14,1.28,3.62),(.42,1.18,4.5),-6,900,'g'),(fm,(-.02,1.26,3.68),(.42,1.19,4.5),0,1000,'l')]
    s=sal(T,K,.02+.35*pul(T,c,3),ab=.86);br=.25<(T-vi+.35)<1.1;tq_=sm(vi-.35,vi+.02,T)*(1-sm(vi+.65,vi+.95,T));pao=sm(h-.25,h+.2,T)*(1-sm(n-.12,n+.10,T));cg=sm(n+.2,en+.4,T);can=T>c-.05 and T<fv('c1')+.1;bk=max(0,math.sin(T*11))
    cv_=cpos(s);kv=dict(boca=max(fal(T,'c1',g=1.15),.30*bk*(n<T<en),.75*pao*(T>h+.25)),sorri=(1. if so-.2<T<so+.6 else .55) if T<h else .85*(en<T<c-.1),medo=.8*cg*(1-(en+.1<T<c-.1)*.7),treme=.35*cg*(T<h3),ab=1.12 if cg>.4 else 1.,grito=.30*can,cab=(0,-20*can,5*math.sin(T*2)),olha=cv_ if can or so-.3<T<so+.7 or en<T<c else None or HV_)
    kh=dict(boca=max(fal(T,'h2','h3',g=1.1),0),sorri=.75 if T>h-.2 else .5,oD='taca',md=(225,400+10*math.sin(T*2),270),ab=.76,cab=(0,0,-6),olha=mx(SV,cv_,.35))
    if tq_>0: g=(-150-130*tq_,480-170*tq_,340);kv.update(oD='taca',md=(150+130*tq_,480-170*tq_,340));kh.update(oD=None,oE='taca',me=g,md=(170,495,330))
    if pao>0: q=np.array(SV)+(.075,-.085,-.22);g=loc(HV_,-12,q);kh.update(oD=None,oE='pao',me=tuple(mx((-170,470,330),(g[0]+60,g[1]+40,g[2]),pao)),md=(170,495,330),incl=6*pao,lat=-10*pao,tor=-10*pao,mD='mesa')
    if can: kv.update(me=(-270,170+25*bk,260),md=(270,170-25*bk,260),mE='aberta',mD='aberta',incl=-6)
    elif n<T<c: kv.update(md=(75,300,150))
    casal(s,T,kv,kh);s.dof=.11;b=np.array(SV)
    def ex(O,Z):
        if so<T<so+.5: O=lampejo(O,s.cm,s.pt['v']['boca']+np.array([.012,.004,-.02]),math.sin(math.pi*(T-so)/.5)*.7,(1.7,1.6,1.5),.010)
        if vi<T<vi+.35: O=lampejo(O,s.cm,(0,.97+.18,4.42),(1-(T-vi)/.35)*.9,(1.0,1.5,2.),.02)
        if T>en: O=fumaca(O,s.cm,Z,T,[s.pt['v']['orE'],s.pt['v']['orD']],22,.55,.035,(.50,.55,.50),1.1*sm(en,c,T)*(1-sm(h3,fm,T)*.5),dur=.9)
        if can: S=CI.fogo(s.cm,None,T,[s.pt['v']['boca']+np.array([0,0,-.05])],(0,.35,-.35),60,.35,.05,CI.LJ,.55*max(.12,fal(T,'c1')),chao=False);O=O+cv2.resize(S,(W,H));O=lampejo(O,s.cm,s.pt['v']['boca'],.07*fal(T,'c1'),(.2,.6,1.3),.12);O=CI.faiscas(s.cm,Z,T,c+.02,s.pt['v']['boca'],(0,.5,-.8),90,2.4,.8,CI.LJ,O,6);O=CI.faiscas(s.cm,Z,T,dn+.05,s.pt['v']['boca'],(0,.6,-.8),110,2.8,.9,CI.LJ,O,7)
        return O
    ar(s,T,ex);s.p['flash']=.9*(1-sm(0,.14,t))**2;s.p['cromo']=.5*pul(T,c,4);return s
def PR(t,d,T):   # a prata queima a mão; o espelho não mostra ele
    T0=T-t;fm=T0+d;q=T0+.62;e=T0+1.95;f=T0+3.05
    K=[(T0,(-.05,1.02,3.25),(-.22,.95,4.35),-9,800,'l'),(q,(-.16,1.02,3.42),(-.24,.98,4.4),-3,880,'l'),(q+.22,(-.50,1.26,3.62),(-.40,1.18,4.5),9,820,'g'),(e-.12,(-.42,1.25,3.74),(-.41,1.19,4.5),2,900,'l'),(e+.30,(-1.0,1.52,2.70),(-6.7,1.17,4.45),-5,1750,'g'),(f-.05,(-1.15,1.50,2.80),(-6.7,1.19,4.45),2,2100,'l'),(f+.24,(.26,1.27,3.66),(.42,1.19,4.5),7,860,'g'),(fm,(.34,1.26,3.80),(.42,1.20,4.5),0,960,'l')]
    s=sal(T,K,.02+.5*pul(T,q,5),ab=.86);qm=sm(q-.05,q+.05,T);sg=T<q+.75
    kv=dict(oD='garfo',md=(150+20*math.sin(T*3),470-130*sm(T0,q,T),340) if T<q else (185+10*math.sin(T*61),310,330)) if sg else dict(md=(70,560,240),me=(-70,560,240),mE='solta',mD='solta')
    kv.update(sorri=.95 if not sg else .2,medo=.95*qm*(1 if sg else .45),treme=.8*qm*sg,grito=.6*pul(T,q,2.2)*qm,olha=s_md if (s_md:=np.array(SV)+(.16,-.33,-.34)) is not None and sg else (np.array((XE,1.55,3.7)) if T<f else HV_),ab=1.15,tor=-14*(not sg and T<f));casal(s,T,kv,dict(sorri=.25+.4*(T>f+.4),ab=(.85 if T<f else .85-.22*sm(f+.1,f+.5,T)),oD='taca',md=(225,400,270),mau=.7*sm(f+.2,f+.6,T),olha=np.array((XE,1.55,3.7)) if e-.3<T<f else SV,cab=(0,0,-5)))
    s.dof=.10
    def ex(O,Z):
        if T>q-.05: p=s.pt['v']['oL'] if sg else s.pt['v']['mL'];O=fumaca(O,s.cm,Z,T,p,26,.55,.045,(.34,.34,.37),1.3*qm,dur=.9)
        if sg and T>q: O=lampejo(O,s.cm,s.pt['v']['oL'],.32*(.7+.3*math.sin(T*50)),(.15,.45,1.5),.045);O=CI.faiscas(s.cm,Z,T,q,s.pt['v']['oL'],(0,.7,-.4),70,1.9,.6,CI.LJ,O,3)
        return O
    ar(s,T,ex);s.p['cromo']=.7*pul(T,q,6);return s
VN=np.array((-.34,1.72,5.75));HN=np.array((.34,1.64,5.75))
def NO(t,d,T):   # a noite voou; "fecha os olhos" / "você primeiro"
    T0=T-t;fm=T0+d;a=v0('n7');er=ww('n7','era');v=v0('v2');h=v0('h4');fo=ww('h4','fecha');fe=fv('h4')+.02;ra=T<er-.2;TT=T0+(T-T0)*3.2 if ra else T
    w=lambda r,y,g:(r*math.sin(math.radians(g)),y,3.75-r*math.cos(math.radians(g)));m=(.0,1.12,4.3)
    K=[(T0,w(2.2,2.3,48),m,12,640,'l'),(a+.42,w(2.0,1.9,8),m,2,680,'l'),(a+.95,w(1.75,1.55,-32),m,-8,720,'l'),(er-.10,w(1.6,1.45,-46),m,-10,760,'l'),(er+.24,(.42,1.60,4.42),(-.02,1.50,5.75),8,640,'g'),(v-.16,(.16,1.62,4.66),(-.03,1.54,5.75),2,680,'l'),(v+.12,(-.10,1.66,4.72),(-.33,1.65,5.75),-7,860,'g'),(h-.10,(-.16,1.66,4.80),(-.33,1.66,5.75),-1,940,'l'),(h+.18,(.08,1.58,4.70),(.33,1.55,5.75),7,860,'g'),(fo-.08,(.14,1.58,4.80),(.33,1.56,5.75),1,940,'l'),(fo+.24,(.30,1.72,4.55),(-.04,1.60,5.75),-8,860,'g'),(fe,(.0,1.68,4.78),(-.28,1.66,5.75),0,900,'l'),(fm,(-.2,1.68,4.90),(-.33,1.67,5.75),4,960,'l')]
    s=sal(T,K,.02,luz=1.2 if not ra else 1.+.22*math.sin(T*26),ab=.86 if ra else 0.);p2=.5+.5*math.sin(TT*3.1)
    if ra: casal(s,TT,dict(boca=.5*p2,oD='taca',md=(215,330+80*p2,330),sorri=.7),dict(boca=.5*(1-p2),oD='taca',md=(225,400-80*p2,330),sorri=.85))
    else:
        c1=sm(fe-.35,fe-.05,T);cv_=cpos(s)
        s.g3('vampiro',VN,T,38,.30,boca=fal(T,'v2',g=1.),sorri=.65*(1-c1),ab=(.86 if T<fe-.35 else .86*(1-c1)+.02),olha=mx(HN,cv_,.3),cab=(0,0,6+5*c1),incl=7,me=(-235,760,70),md=(290,300,330),mD='solta',sobe=.5*(h<T))
        s.g3('cacadora',HN,T+.5,-38,.30,boca=fal(T,'h4',g=1.1),sorri=.7,ab=.76,olha=mx(VN,cv_,.3),cab=(0,0,-6),me=(-190,120,400) if h<T else (-215,640,140),mE='aponta' if h<T else 'solta',md=(215,745,70),sobe=.4)
    s.dof=.12;ar(s,T);s.p['rosto']=lambda O:palpebra(O,sm(fe,fm-.04,T),T);s.p['cromo']=.45*ra;return s
# ================= O SOL
HS_=np.array((1.62,1.64,6.35));TC=fv('h6')+.08;TJ=TC+2.12
def SO(t,d,T):   # "Alho. Prata. Espelho." -> "O sol." -> fogo -> janela
    T0=T-t;fm=T0+d;a=v0('h5');pr=ww('h5','prata');es=ww('h5','espelho');sf=ww('h5','só');cz=ww('h5','certeza');v=v0('v3');h=v0('h6');so=sm(TC+.05,TC+.55,T);ab=golpe((T-TC)/.55) if T>TC else 0.;bn=TC+.42
    o=anda(T,[(T0,(-.34,1.72,5.3)),(sf+.12,(-.34,1.72,5.3)),(sf+.14,(-.34,1.72,5.78)),(TC,(-.34,1.72,5.78)),(TC+.5,(-.30,1.72,5.0)),(TC+1.10,(-.55,1.72,3.0+1.0)),(TC+1.55,(.0,1.72,4.9))])
    if T>TC+1.55: u=(T-TC-1.55)/(TJ-TC-1.55);o=mx((0,1.72,4.9),(0,1.95,7.15),min(1,u)**1.3)+np.array([0,.35*math.sin(math.pi*min(1,u)*.8),0])
    K=[(T0,(.75,1.60,4.55),(1.55,1.50,6.35),-5,700,'l'),(a+.10,(.95,1.60,4.75),(1.58,1.52,6.35),0,760,'l'),(a+.26,(-.02,1.22,3.25),(.02,.80,3.80),14,820,'g'),(pr-.10,(.02,1.18,3.30),(.02,.80,3.80),8,880,'l'),(pr+.14,(-.42,1.06,3.38),(-.44,.78,3.82),-12,900,'g'),(es-.10,(-.40,1.04,3.42),(-.44,.78,3.82),-6,960,'l'),(es+.20,(-.9,1.60,3.0),(-3.2,1.66,4.2),9,700,'g'),(sf-.08,(-1.1,1.60,3.1),(-3.2,1.66,4.2),4,740,'l'),(sf+.26,(.85,1.52,4.95),(1.60,1.54,6.35),-7,820,'g'),(cz-.02,(1.02,1.56,5.10),(1.60,1.56,6.35),0,920,'l'),(cz+.36,(.42,1.62,4.62),(-.34,1.56,5.78),8,860,'g'),(h-.10,(.26,1.66,4.74),(-.34,1.60,5.78),2,940,'l'),(h+.16,(1.10,1.60,5.20),(1.62,1.58,6.35),-6,900,'g'),(TC-.02,(1.14,1.60,5.24),(1.62,1.58,6.35),-2,960,'l'),(TC+.40,(.65,1.25,1.95),(.1,1.60,6.6),7,620,'g'),(bn+.55,(.35,1.35,2.10),(-.2,1.55,5.5),-5,640,'l'),(TC+1.42,(-.30,1.50,2.45),(-.2,1.55,5.0),6,680,'g'),(TC+1.60,(.3,1.40,2.6),(0,1.55,5.5),-3,640,'l'),(TJ,(.05,1.55,4.6),(0,1.85,7.2),4,640,'g')]
    s=sal(T,K,.02+.35*so+.6*pul(T,TC+.1,3),luz=1.4,sol=so,ab=ab);bq=T>bn;ru=T>TC+.55
    jp=T>TC+1.55;cv_=cpos(s);rv=mx([62],[180],sm(TC+.25,TC+.7,T))[0] if T<TC+1.12 else 180-0*T;tag=np.array((.98+.16*ab,1.42,6.70))
    kv=dict(boca=fal(T,'v3',g=1.),medo=.95*(T>pr),ab=1.15,sorri=0,treme=.25*(T>cz)+.6*bq,olha=(HS_ if T<TC+.2 else None) if T<cz or T>cz+.3 else mx(HS_,cv_,.4),me=(-235,760,70),md=(235,760,70))
    if T>TC: kv.update(grito=.95*sm(TC+.1,TC+.4,T),me=(-330+60*math.sin(T*23),130+70*math.sin(T*19),220+120*math.sin(T*17)),md=(330+60*math.sin(T*21),120+70*math.sin(T*24),220+120*math.sin(T*18)),mE='aberta',mD='aberta')
    if ru: kv.update(modo='corre',fase=T*14,tor=16*math.sin(T*6))
    rr=0.
    if ru and T<TC+1.12: rv=0.   # corre em círculo pela sala e volta para a janela
    if jp: kv.update(modo='cai',arf=38*min(1,u))
    if not(a+.2<T<sf+.05): g=loc(HS_,-42,tag);s.g3('cacadora',HS_,T+.5,-42,.35,boca=fal(T,'h5','h6',g=1.1),sorri=.55 if T<h-.3 else .95,ab=.78-.1*sm(sf,cz,T),mau=.8*sm(sf,cz,T),olha=mx(o,cv_,.35),cab=(0,0,-6),me=g,mE='segura',md=(215,745,70),sobe=.2)
    if T>cz-.15 or T<a+.1 or es+.1<T<sf+.1: s.g3('vampiro',o,T,rv,.5,**kv)
    if a<T<sf+.3: s.d+=[(G3.afim(v,np.stack([v3_(1,0,.12),v3_(-.12,.05,1),v3_(0,-1,.05)],1),np.array((-.43,.792,3.80))),m) for v,m in G3.garfo_()]
    s.dof=.09*(1-so);s.p['noite']=.38*(1-so)
    if bq: s.l[1]=((o[0]+.5,2.2,o[2]-.9),(.75,.34,.10),.25,0)
    def ex(O,Z):
        if bq and 'v' in s.pt: O=arde(O,Z,s,T,f=1.25*sm(bn,bn+.4,T),vel=(0,1.1,-.9*(T>TC+1.55)),n=120);O=fumaca(O,s.cm,Z,T,o+np.array([0,.25,0]),24,1.4,.13,(.10,.075,.06),.9*sm(bn,bn+.4,T),dur=1.2);O=CI.faiscas(s.cm,Z,T,bn,o,(0,.6,-.5),90,3.2,.9,CI.LJ,O,2)
        if a+.3<T<pr: O=lampejo(O,s.cm,(.255,.80,3.72),.35*math.sin(math.pi*(T-a-.3)/(pr-a-.3)),(1.,1.4,1.7),.02)
        if pr+.1<T<es: O=lampejo(O,s.cm,(-.42+.22+.0,.78,3.85),.5*math.sin(math.pi*(T-pr-.1)/(es-pr-.1)),(2.,1.7,1.5),.012)
        return O
    ar(s,T,ex,so);s.p['rosto']=lambda O:palpebra(O,1-sm(.05,.42,t),T);s.p['flash']=max(.45*pul(T,TC+.30,5)*(T>TC+.30),1.*sm(TJ-.09,TJ,T)**2);s.p['cromo']=.6*pul(T,TC+.25,4)*(T>TC+.25);return s
TS=TJ+1.62;PC=np.array((0.,.62,-7.2))
def pc2(u):   # segunda queda: janela -> piscina
    k=min(1,u/(TS-TJ));return np.array([0,YJ+(PC[1]-YJ)*k**1.9+3*k*(1-k),.2+(PC[2]-.2)*(1-(1-k)**1.5)])
def Q2(t,d,T):   # a mesma queda, agora até a água
    u=T-TJ;P=pc2(u);T0=TJ
    if T<TJ+.78: s=sq(T,camr(T,[(TJ,(.9,-.5,-6.2),(0,-.2,0),-14,820,'l'),(TJ+.40,(.5,-.9,-4.6),(0,-.2,0),4,860,'l'),(TJ+.78,(-1.2,2.7,-2.2),(0,-.5,0),16,760,'g')],P,.4*pul(T,TJ,4)+.08));s.d+=cacos(u*.85,(0,YJ-.1,0),vel=6.5)
    else: s=sq(T,cam(T,[(TJ+.78,(2.6,.55,-14.2),(0,24,-4.),10,560,'l'),(TS-.05,(2.0,.50,-13.4),(0,3.,-7.),-4,620,'l'),(TS+.18,(1.7,.70,-12.6),(0,1.0,-7.2),-6,700,'g'),(TS+.9,(1.4,1.5,-12.1),(0,.3,-7.2),2,760,'l')],.05+1.3*pul(T,TS,4)*(T>TS)))
    if T>TJ+.5: s.d+=agua_(T,TS)
    ca=T<TS+.02
    s.d+=coroa_(T-TS)
    if ca: caindo(s,T,P,u,rol=(24*math.sin(u*2.1+.4) if T<TJ+.78 else 20*math.sin(u*5)),arf=-38+30*math.sin(u*2.4) if T<TJ+.78 else -20+260*(u-.78),yawt=60*math.sin(u*1.5),grito=.95)
    def an(O,Z,T_,t_):
        if ca: O=arde(O,Z,s,u,f=1.9,vel=(0,2.,.25),n=150,cab=False,r=.12);O=fumaca(O,s.cm,Z,T,P+np.array([0,.55,.15]),26,3.2,.20,(.06,.055,.06),.9,(0,1.,.2));O=CI.faiscas(s.cm,Z,u,.02,pq(.02),(0,.9,-.5),80,5.,.9,CI.LJ,O,1)
        if T>TS:
            for i in range(5): O=CI.faiscas(s.cm,None,T,TS+i*.045,(0,.1,PC[2]),(0,1.25-.12*i,0),230,6.6-i*.8,1.5,BR*.34,O,10+i,.55+.2*i)
            O=fumaca(O,s.cm,Z,T-TS+.3,[(x,.15,PC[2]+z) for x in(-.5,0,.5) for z in(-.3,.3)],46,2.4,.34,(.95,.80,.74),1.6*(1-sm(TS+.5,TS+1.,T)),dur=1.)
        return O
    s.p['antes']=an;s.p['flash']=max(1.*(1-sm(0,.13,t))**2,.45*pul(T,TS,12)*(T>TS));s.p['cromo']=.6*pul(T,TJ,5)+.6*pul(T,TS,5)*(T>TS);return s
def PI(t,d,T):   # tostado na piscina; o telefone toca
    T0=T-t;fm=T0+d;h=v0('h7');ve=ww('h7','vem');n=v0('n8');eu=ww('n8','eu');rg=h-1.15;b=.03*math.sin(T*2.1);o=np.array((0,.66+b,PC[2]))
    K=[(T0,(-1.5,1.35,-11.4),(0,.55,-7.2),8,700,'l'),(rg-.10,(-.9,1.10,-10.2),(0,.58,-7.2),2,760,'l'),(rg+.24,(.35,.78,-8.75),(.05,.58,-7.2),-7,800,'g'),(h-.10,(.24,.80,-8.62),(.05,.58,-7.2),-1,860,'l'),(h+.20,(.55,.72,-8.35),(.16,.50,-7.2),9,900,'g'),(ve-.12,(.46,.74,-8.30),(.14,.54,-7.2),3,960,'l'),(ve+.22,(-1.0,.60,-10.4),(0,9.,-2.),-10,560,'g'),(n-.10,(-.8,.60,-10.2),(0,10.,-2.),-5,580,'l'),(n+.18,(-.18,.78,-8.35),(0,.64,-7.2),6,860,'g'),(eu-.10,(-.12,.78,-8.28),(0,.65,-7.2),1,920,'l'),(eu+.20,(.42,.95,-8.60),(0,.60,-7.2),-9,800,'g'),(fm,(.16,.80,-8.30),(0,.66,-7.2),0,900,'l')]
    s=sq(T,cam(T,K,.02));s.l.append(((.9,1.9,-9.4),(3.0,2.2,1.6),.2,0));s.l.append(((-3.6,2.6,-9.6),(13.,6.6,2.6),.3,0));s.d+=agua_(T,TS);tel=sm(rg-.2,rg+.15,T);so_=T>eu-.1
    cv_=cpos(s);tp=(150+20*tel,430-190*tel,300+40*tel);s.g3('vampiro',o,T,0,.32,modo='boia',queim=1,oD='fone' if tel>.05 else None,md=tp,me=(-260,430,260),olha=(np.array(o)+(.2,-.25,-.4) if rg<T<n else cv_ if so_ or T<rg else cv_),ab=(.75 if T<rg else 1.05) if not so_ else .85,medo=.5*(T<n),sorri=(.1 if not so_ else .95),sobe=.7*so_,cab=(0,0,4*math.sin(T*1.9)+(8 if so_ else 0)),lat=5*math.sin(T*1.3));s.dof=.09
    def an(O,Z,T_,t_):
        O=fumaca(O,s.cm,Z,T,[s.pt['v']['topo']+np.array([x,.02,0]) for x in(-.05,0,.05)],30,1.1,.075,(.30,.26,.28),1.,dur=1.5);O=fumaca(O,s.cm,Z,T+5,[(x,.12,PC[2]+.1) for x in(-.5,.5)],20,.7,.12,(.85,.70,.66),.7*(1-sm(h,n,T)),dur=1.6)
        if tel>.5 and T<n: O=lampejo(O,s.cm,s.pt['v']['oL'],.022,(1.6,1.2,.5),.10)
        return O
    s.p['antes']=an;return s
def FI(t,d,T):   # tostado, flor na mão, cantando na porta dela
    T0=T-t;fm=T0+d;c=v0('c2');en=ww('c2','entrar');o=np.array((-.02,1.72,-.85))
    K=[(T0,(.42,.22,-.02),(0,.35,-.85),-10,640,'l'),(T0+.34,(.36,.30,-.04),(0,.5,-.85),-7,660,'l'),(c-.42,(-.10,1.50,.18),(-.02,1.52,-.85),6,760,'g'),(c-.06,(-.06,1.55,.16),(-.02,1.58,-.85),2,800,'l'),(c+.20,(.16,1.62,.06),(-.02,1.66,-.85),-6,820,'g'),(en-.05,(.12,1.63,.08),(-.02,1.66,-.85),-2,860,'l'),(en+.26,(-.30,1.52,.42),(-.02,1.58,-.85),9,960,'g'),(fm-.20,(-.20,1.56,.34),(-.02,1.62,-.85),3,1060,'l'),(fm,(0,1.66,-.05),(0,1.68,-.85),-6,1100,'g')]
    s=cor_(T,K,.02,1.);s.g3('vampiro',o,T,180,.32,queim=1,oD='flor',md=(185,590-50*sm(c-.4,c,T),330),me=(-235,760,70),boca=fal(T,'c2',g=1.15),sorri=.95,sobe=.8,ab=1.,olha=cpos(s),cab=(0,-6,9*math.sin((T-c)*2.6)),incl=4);s.dof=.10
    s.p['antes']=lambda O,Z,T_,t_:fumaca(O,s.cm,Z,T,[s.pt['v']['topo']+np.array([x,.02,0]) for x in(-.05,0,.05)]+[s.pt['v']['omE']],34,.75,.06,(.32,.29,.30),1.1,dur=1.4);s.p['flash']=max(.7*(1-sm(0,.12,t))**2,1.*sm(fm-.20,fm,T)**2);return s
CENAS=[(0,QU),(TP+.02,PO),(fv('h1')+.62,ME),(fv('h3')+.40,PR),(v0('n7')-.22,NO),(fv('h4')+.58,SO),(TJ,Q2),(TS+.85,PI),(fv('n8')+.30,FI)]
CENAS=[(round(math.ceil(a*FPS-1e-6)/FPS,5),f_) for a,f_ in CENAS]
G3.espelha(XE,*YE,*ZE);C3.pronto()
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='t': print({n:round(v,2) for n,v in VOZ.items()});print([(round(a,2),f.__name__) for a,f in CENAS],'fim',round(FIM,2))
    elif sys.argv[1]=='c':
        r=[]
        for x in sys.argv[3:]:
            i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);u=float(x.split(':')[1]) if ':' in x else .55;b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;T0=CENAS[i][0]+(b-CENAS[i][0])*u;n=int(os.environ.get('SUB','6'))
            try:
                for j in range(n): I=quadro(T0+(j-n+1)/600.,j,zera=j==0)
                _q=int(os.environ.get('CEL','360'));r.append(cv2.resize(I,(_q,_q*16//9),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((640,360,3),np.uint8))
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
