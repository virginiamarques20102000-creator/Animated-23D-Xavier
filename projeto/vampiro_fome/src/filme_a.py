"""filme.py — "Fui jantar na casa dela e quase não saí": o vampiro, a caçadora e o amanhecer. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/caminho/do/projeto/nv/';sys.path[:0]=[_B+'k60',_B+'k29',_B+'k32'];os.environ['S2']='1'
import random
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
import gente3d as G3
from lugar60 import *
import cine as CI
FPS=60;VELS=dict(x=1.,n=1.,v=1.,h=1.,c=1.,r=1.,b=1.);K='k60/';CAIO=13;RWD=int(os.environ.get('RW','1080'));RHT=RWD*16//9
W_=json.load(open(B+K+'w.json'));0
SEQ=[('v01',.30),('r01',.14),('v02',.12),('v03',1.35),('v04',.55),('r02',.28),('v05',.45),('v06',.50),('r03',.25),('v07',.35),('r04',.25),('c01',2.1),('r05',.10),('v08',.35),('r06',.28),('v09',.75),('r07',.28),('v10',.8),('r08',.15),('v11',.30),('r09',.20),('v12',.30),('b01',2.3),('v13',.35),('r10',.10),('v14',.95),('r11',.10),('v15',.30),('r12',.20),('v16',.10),('v17',.15),('r13',.25),('v18',.45),('v19',4.55),('r14',.75),('v20',.40)]
SEQ=[(n+'_f',g) for n,g in SEQ]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
FIM=round(fv('v20')+.55,3)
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
    def g3(s,quem,o,T,rumo=0.,longe_=.45,ch=None,**kw):
        cam=np.array(s.cm.o)*[.001,-.001,.001];D,pt=G3.ator(quem,o,T,rumo,cam=cam,**kw);s.pt[ch or quem[0]]=pt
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
CORTES=[]
def corte0(T): return max([c for c in CORTES if c<=T+1e-4]+[CENAS[cena(T)][0]])
def quadro(T,k=0,zera=False,w=RWD,h=RHT):
    gc.collect()
    i=cena(T);a,fn=CENAS[i];b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;t=T-a;M.T=T;s=fn(t,b-a,T);s.cm_t0=a;prepara(s) if s.gente else None;C3.usa(s.set)
    C3.env(s.p['env'](T) if 'env' in s.p else None)
    O,Z=C3.quadro(s.cm,T,s.l,s.d,s.am,s.fog,s.raio,1.,w,h,k,zera or T-corte0(T)<1/FPS-1e-4,s.sol,s.si,s.disco,s.pl,s.via*.9,s.est,s.vr,s.seco,VIA);O=np.nan_to_num(O,nan=0.,posinf=16.,neginf=0.);return acaba(O,Z,s,t,b-a,T,k)
def poe_ceu(O,s,T):
    if COB.max()<.01: return O
    cm=s.cm;R,_=CI.eixos(cm);X=(_rx[::4,::4]-540)/cm.f;Y=-(_ry[::4,::4]-960)/cm.f;d=np.stack([R[0,k]*X+R[1,k]*Y+R[2,k] for k in range(3)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);return O+cv2.resize(s.p['ceuf'](d,T).astype(np.float32),(W,H))*COB
def acaba(O,Z,s,t,d,T,k):
    global COB
    if O.shape[1]!=W: O=np.maximum(cv2.resize(O,(W,H),interpolation=cv2.INTER_AREA if O.shape[1]>W else cv2.INTER_CUBIC),0);Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST).copy();COB=cv2.resize(C3.COB,(W,H),interpolation=cv2.INTER_AREA)[...,None]
    else: COB=C3.COB[...,None]
    L_=O/(1+O);L_=L_+.16*(L_-cv2.GaussianBlur(L_,(0,0),.9));L_=np.clip(L_,0,.985);O=L_/(1-L_)
    O=poe_ceu(O,s,T)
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
    if q is not None and _ant['T']<T<_ant['T']+.03 and T-corte0(T)>1/FPS*.5:
        z0=float(np.median(np.minimum(Z[::40,::40],3e4)));Pw=np.stack([(_gx-540)*z0/cm.f,(_gy-960)*z0/cm.f,np.full_like(_gx,z0)],-1)@cm.R+cm.o;v=(Pw-q.o)@q.R.T;v2=np.maximum(v[...,2],200);dx=np.clip((540+q.f*v[...,0]/v2-_gx)*.36,-110,110);dy=np.clip((960+q.f*v[...,1]/v2-_gy)*.36,-110,110);mv=float(np.hypot(dx,dy).max())
        if mv>1.6:
            dx,dy=[cv2.resize(e.astype(np.float32),(W,H)) for e in(dx,dy)];R=O.copy();n=min(21,3+int(mv/5))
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
