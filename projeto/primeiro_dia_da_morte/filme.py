"""filme.py — "Tem alguma coisa comendo as estrelas": tudo pelos olhos do Caio, no espaço. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/caminho/do/projeto/nv/';sys.path[:0]=[_B+'k47',_B+'k29',_B+'k32'];os.environ['S2']='1'
import random
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
from lugar47 import *
import cine as CI
FPS=60;VELS=dict(m=1.,d=1.);K='k47/';CAIO=13;RWD,RHT=810,1440
W_=json.load(open(B+K+'w.json'));0
SEQ=[('m1_9',4.75),('d1_0',.60),('m2_9',1.05),('d2_2',.30),('d3_1',1.45),('m3_9',.30),('d4_2',.30),('m4_9',1.05),('d5_2',.25),('m5_9',.30),('d6_1',1.15),('d7_1',1.05),('d8_0',.30)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
FIM=round(fv('d8')+1.55,3)
# ---------------- texturas do céu
def _nuv():
    p=B+'k31/terra/nuv.png'
    if not os.path.exists(p): a=cv2.imread(B+'k31/terra/clouds.png',-1)[...,3].astype(np.float32);cv2.imwrite(p,np.repeat(np.clip(a*1.25,0,255).astype(np.uint8)[...,None],3,2))
_nuv();LUA=tuple(C3.tex(p,2048) for p in('ph/tx/moon_01_d.jpg','k46/t/preto.png','k46/t/preto.png'));VIA=C3.tex('k31/terra/night-sky.png',2048)
def buraco(d,r,forca=1.,borda=.72,s=0.,cor=(0,0,0)): return pla(4,(d[0]*3000,d[1]*3000,d[2]*3000),r,k=(forca,borda,s),cor=cor)
# ---------------- quadro
class S_:
    def __init__(s,T,cm,set_='vazio',sol=(-.5,.6,-.5),f=4.2): s.T=T;s.cm=cm;s.set=set_;s.sol=sol;s.l=[(sol,(f,f*.93,f*.82),.02,1)] if f else [];s.d=[];s.pl=[];s.am=(.020,.026,.045);s.ex=.95;s.dof=0.;s.foco=None;s.via=1.;s.est=1.;s.vr=base_(70,-28,40);s.si=1.;s.disco=1.;s.fog=0.;s.raio=1.;s.seco=0.;s.cap=0.;s.p={};s.cards=[];s.vol=[];s.gente=[];s.ag=dict(agua=0,amb=(0,0,0));s.fill=(.10,.12,.17);s.cone=((0,0,1),20.,8.)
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
import gc
def quadro(T,k=0,zera=False,w=RWD,h=RHT):
    gc.collect()
    i=cena(T);a,fn=CENAS[i];b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;t=T-a;M.T=T;s=fn(t,b-a,T);s.cm_t0=a;prepara(s) if s.gente else None;C3.usa(s.set)
    O,Z=C3.quadro(s.cm,T,s.l,s.d,s.am,s.fog,s.raio,1.,w,h,k,zera or t<1/FPS-1e-6,s.sol,s.si,s.disco,s.pl,s.via*.9,s.est,s.vr,s.seco,VIA);O=np.nan_to_num(O,nan=0.,posinf=16.,neginf=0.);return acaba(O,Z,s,t,b-a,T,k)
def acaba(O,Z,s,t,d,T,k):
    O=np.maximum(cv2.resize(O,(W,H),interpolation=cv2.INTER_CUBIC),0);Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST).copy();O+=.40*(O-cv2.GaussianBlur(O,(0,0),1.));O=np.maximum(O,0)
    if s.set=='cidade': O=CI.ceu(O,Z,s.cm,T,s.p.get('clar',0.))
    if s.gente:   # sombra de contato e reflexo planar no chão
        m,F=CI.piso(s.cm,Z)
        if m.sum()>400:
            som=np.zeros((H//2,W//2),np.float32)
            for c in s.gente:
                if c.get('voa'): continue
                a=np.linspace(0,6.28,20);r=.36*c['esc'];X,Y,z_=CI.pj(s.cm,np.stack([c['o'][0]+r*1.2*np.cos(a),np.zeros(20),c['o'][2]+r*np.sin(a)],1))
                if z_.min()>.3 and np.abs(X).max()<4000 and np.abs(Y).max()<6000: cv2.fillPoly(som,[np.int32(np.stack([X/2,Y/2],1))],1.)
            som=cv2.GaussianBlur(som,(0,0),14);O*=(1-.62*cv2.resize(som*m,(W,H)))[...,None];R=np.zeros((H,W,4),np.float32)
            for c in sorted(s.gente,key=lambda c:-c['z']): R=compoe(R,Z,s,c,T,True)
            R=cv2.resize(R,(W//2,H//2),interpolation=cv2.INTER_AREA)
            if R[...,3].max()>.02: g=s.p.get('esp',1.);R=CI.ondula(R,T,1. if s.set=='cidade' else .22);q=np.clip(F*g*(1.25 if s.set=='cidade' else 1.)*m,0,1);q=cv2.GaussianBlur(q,(0,0),1.)[...,None];q=cv2.resize(np.dstack([R[...,:3]*q,R[...,3:]*q]),(W,H));O=O*(1-.80*q[...,3:])+q[...,:3]
    for c in sorted(s.gente,key=lambda c:-c['z']): O=compoe(O,Z.copy() if Z.base is not None else Z,s,c,T)
    if s.vol: O=CI.volume(O,Z,s.cm,s.vol,T,s.p.get('neb',.05),k)
    if 'antes' in s.p: O=s.p['antes'](O,Z,T,t)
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
# ================= CIDADE
VJ=(4.02,9.53,14.30)   # a viúva na sacada
SEG=[(.30,(-14,70,60),(1.5,24,52)),(2.42,(9,60,75),(-2,14,60))]   # raios
def clar(T,*ts):
    v=0.
    for a in ts:
        u=T-a
        if 0<=u<.45: v=max(v,1. if u<.05 else .2 if u<.09 else .9 if u<.14 else (1-(u-.14)/.31)**2*.6)
    return v
TB=3.55;VM_=11.
def zb(T): u=min(1,max(0,(T-TB)/.95));return 13.55+VM_*max(0,TB-T)+VM_*.95/2*(1-u)**2
def cid(T,cm,ts=(),foco_z=13.,viuva_=False):
    s=S_(T,cm,'cidade',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=0.;s.est=0.;v=clar(T,*ts);s.p['clar']=v;alt_=sm(8,40,-cm.o[1]/1000);s.am=(.012+.030*alt_+.30*v,.013+.026*alt_+.34*v,.026+.060*alt_+.46*v);z=foco_z
    s.l=[((-2.6,3.4,z-2.2),(9.,1.7,5.4),.35,0),((3.1,3.2,z+.4),(1.0,5.6,8.6),.35,0),((2.3,5.0,z-3.4),(7.,5.2,3.4),.12,0),((0,.6,z+.3),(.6,2.6,7.),.15,0)];s.fill=(.11+.5*v,.12+.55*v,.19+.7*v);s.ex=1.12;s.fog=.0011
    R,o=CI.eixos(cm);L=[]
    for q in np.arange(-26,150,13.):
        for g in(-1,1): d=q-o[2]; L.append((abs(d-6),((g*2.6,5.3,q),(0,-1,0),(2.6,1.9,1.15),32)))
    s.vol=[l for _,l in sorted(L,key=lambda q:q[0])[:7]];s.p['neb']=.030;return s
def orbita(q,t,fl=1.):
    """a câmera atravessa a órbita da caveira; q 0 = olho enche a tela, 1 = dentro da brasa"""
    def f(O):
        g=skia.Surface(W//2,H//2);c=g.getCanvas();c.clear(0);c.scale(.5,.5);z=math.exp(q*2.1);c.translate(540,960);c.scale(z,z);c.drawRect(skia.Rect.MakeLTRB(-1500,-1700,1500,1700),tin('#d8d2cc'));_r(c,-420,-620,800,'#ffffff',.9);_r(c,620,560,900,'#6a62a0',.9);_r(c,-500,700,700,'#e04a90',.35);r=random.Random(3)
        for i in range(16): x,y=r.uniform(-620,620),r.uniform(-1000,1000);traco(c,[(x,y),(x+r.uniform(-60,60),y+r.uniform(30,110)),(x+r.uniform(-90,90),y+r.uniform(110,220))],'#8c86ae',r.uniform(4,10))
        P=cur([(-430,20),(-350,-330),(-40,-480),(300,-380),(440,-20),(330,350),(0,460),(-330,360)]);c.drawPath(P,tin('#7a7298',70,blur=14));c.drawPath(P,tin('#0a0610',34));c.save();c.clipPath(P,skia.ClipOp.kIntersect,True);c.drawRect(skia.Rect.MakeLTRB(-700,-700,700,700),tin('#070212'));AT47.fogo_olho(c,0,40,40+190*fl,t,fl);AT47.fogo_olho(c,0,60,20+120*fl,t*1.3+2,fl);c.restore();c.drawPath(cur([(-300,-330),(-60,-440),(-40,-400),(-270,-290)]),_t('#ffffff',a=.8))
        a=g.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)/255;a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1);m=np.clip((a[...,0]-a[...,2]*1.05)*3,0,1);m=cv2.resize(cv2.dilate(cv2.resize(m,(270,480),interpolation=cv2.INTER_AREA),np.ones((29,29),np.uint8)),(W,H));y,x=np.mgrid[0:H//4,0:W//4].astype(np.float32);n1=cv2.remap(CI.NZ,(x*.9+20*t)%256,(y*.42+300*t)%256,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);n2=cv2.remap(CI.NZ,(x*2.3+77-30*t)%256,(y*1.0+520*t)%256,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);n1=cv2.GaussianBlur(n1,(0,0),2);b=cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),9);b=cv2.remap(b,x+(n1-.5)*70,y+(n2-.5)*60,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*(.30+1.5*n1*n2+.55*n2**2)[...,None];b=cv2.resize(b,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1);m=cv2.GaussianBlur(m,(0,0),20)[...,None];a=a*(1-m)+b*m;az=np.clip(a[...,:1]-a[...,2:3]*1.3-.12,0,1);return a[...,:3]**2.2*.62*(1+az*5)
    return f
import atores47 as AT47
def motoqueiro(s,T,z,x=0.,yaw=0.,lean=0.,k=1.,olha=(0,0),**kw):
    """moto, piloto, fogo nas rodas"""
    gi=-(z/.44)*57.3;p=np.array([x,0,z]);s.d+=moto(p,yaw,lean,0,gi);a=math.radians(yaw);w=lambda q:p+np.array([q[0]*math.cos(a)+q[2]*math.sin(a),q[1],-q[0]*math.sin(a)+q[2]*math.cos(a)]);o=w((math.sin(math.radians(-lean))*1.6,1.72,.24));g=[rel(s,o,w((q*.55,1.12,-.30))) for q in(-1,1)];g=sorted(g)
    kw.setdefault('mE','cabo');kw.setdefault('mD','cabo');kw.setdefault('cabo',(1.,.12));kw.setdefault('me',g[0]);kw.setdefault('md',g[1]);s.ator('morte',o,T,1.,moto=1.,vento=k,ox=olha[0],oy=olha[1],rol=-lean*.7,fil='#7ad0ff',**kw);s.gente[-1]['voa']=True;b=[w((0,.12+.0*i,.80)) for i in range(1)]+[w((0,.62,1.05)),w((0,.10,-.86)),w((0,.60,-.80))];v=(w((0,0,1))-p)*(1.9*k)+np.array([0,.0,0]);return b,v,w,o
def IN(t,d,T):
    z=zb(T);a,b,c=2.10,2.40,2.52;E=np.array([-.075,1.72,z+.20])
    if T<b:
        u=min(1,T/a);q=u**1.55;p=np.array([-1.0+1.0*q,64*(1-q)+1.86*q,26+(z-1.95-26)*sm(.0,1,u)]);al=mx(mx((3,34,64),(0,0,44),sm(0,.42,u)),E,sm(.40,.93,u));ro=34*(1-sm(0,.85,u))+6*math.sin(u*5);f=640+260*sm(.6,1,u)
        if T>a: e=((T-a)/(b-a))**1.8;p=mx((0,1.78,z-1.95),E+np.array([0,0,-.42]),e);al=E;f=900
        s=cid(T,camp(T,p,al,ro,f,.05+.10*u),(SEG[0][0],),max(z,14))
        B=motoqueiro(s,T,z,k=1.,olha=(0,-.1),raiva=.7,fogo=.15+.0*T,boca=0.);dr=1-sm(a-.02,a+.05,T)
        def an(O,Z,T_,t_):
            O=CI.relampago(O,s.cm,Z,T,*SEG[0],3);vz=(np.array([0,-1.55*62/a*max(.02,u)**.55,0]) if T<a else np.array([0,0,5.]));O=CI.chuva(O,Z,s.cm,T,vista=vz*.82,f=1.1,chao=u>.55)
            if u>.45: O=O+cv2.resize(CI.fogo(s.cm,Z,T,B[0],B[1],44),(W,H))
            return CI.gota(O,540+60*math.sin(T*3.1)*(1-u),900+80*math.sin(T*2.2+1),(118+46*math.sin(T*2.+.5))*(1-.55*sm(a-.35,a,T)),T,dr*sm(0,.06,T+.06))
        s.p['antes']=an
        if T>b-.16: s.p['rosto']=orbita(((T-(b-.16))/.16)**1.3*.9,T,.25+.75*sm(b-.16,b-.02,T))
        s.p['flash']=.0;return s
    u=(T-b);K=[(0,(0,1.78,-1.15),(0,1.74,.3),0,820,'l'),(.62,(-1.15,.42,-2.35),(0,1.12,.1),-13,700,'g'),(TB-b,(-.2,.62,-3.1),(0,1.10,.1),6,740,'l'),(9,(1.1,.8,-3.3),(0,1.2,.1),4,760,'l')];j=max(i for i,q in enumerate(K) if q[0]<=u);A_,B_=K[j],K[j+1];e=(u-A_[0])/(B_[0]-A_[0]);e=golpe(e) if B_[5]=='g' else e;q=[mx(i,j_,e) for i,j_ in zip(A_[1:5],B_[1:5])];Zp=np.array([0,0,z])
    s=cid(T,camp(T,q[0]+Zp,q[1]+Zp,float(q[2]),float(q[3]),.16),(SEG[1][0]+.0,),z);B=motoqueiro(s,T,z,lean=5*math.sin(T*3.),k=1.,raiva=.8,sorri=.5,boca=.35+.3*math.sin(T*14)*(u<.9),fogo=1.);s.vol.append(((B[2]((0,1.02,-.80))),(0,-.12,-1),(5.,4.4,3.4),15));s.p['rosto']=(lambda O:O+O.max(2,keepdims=True)*np.float32([1.2,.5,.1])*1.4*(1-u/.17)+np.float32([1.9,1.1,.5])*(1-u/.17)**2) if u<.17 else (lambda O:O);s.dof=.10
    s.p['antes']=lambda O,Z,T_,t_:CI.chuva(O+cv2.resize(CI.fogo(s.cm,Z,T,B[0],B[1],64,.8),(W,H)),Z,s.cm,T,vista=(0,0,-VM_*.8));return s
def CH(t,d,T):   # freada e "cheguei"
    z=zb(T);a=v0('m1');e=ww('m1','aqui');T0=T-t;fm=T0+d;fr=1-min(1,(T-TB)/.95);yw=-46*sm(TB-.05,TB+.75,T);yw=max(-46,yw)
    K=[(T0,(1.45,.30,11.3),(.1,1.0,17.),11,860,'l'),(a-.18,(-1.5,.55,10.7),(.15,1.25,13.7),-7,800,'g'),(a+.70,(-1.1,.80,11.1),(.15,1.42,13.7),-3,900,'l'),(e-.05,(-.55,1.25,11.75),(.25,1.62,13.8),3,960,'g'),(e+.45,(-.62,1.15,11.8),(.25,1.66,13.8),6,1010,'l'),(e+.75,(1.15,.62,11.55),(.22,1.55,13.8),-10,900,'g'),(fm-.16,(.75,.80,11.75),(.26,1.60,13.8),-5,980,'l'),(fm,(-.42,1.35,11.7),(1.6,5.0,14.),9,900,'g')]
    K=[(k[0],k[1],k[2],k[3],k[4]*1.22,k[5]) for k in K];s=cid(T,cam(T,K,trem=.05+.5*fr*(t<1.)),(a+.75,),13.6);ol=T>a+.55
    B=motoqueiro(s,T,z,yaw=yw,lean=-13*math.sin(math.pi*sm(TB,TB+.95,T)),k=max(.12,fr),olha=((.65 if ol else 0),(-.85 if ol else .1)),boca=fal(T,'m1',g=1.),raiva=.6*(T<a-.1),sorri=.4,gira=(7 if ol else 0)+4*math.sin(T*4)*(T>a),**(dict(md=(330+24*math.sin(T*13),120)) if T>a-.05 else {}),**(dict(mD='aberta') if T>a-.05 else {}))
    s.vol+=[((4.5,9.5,14.3),(-1,-.55,-.2),(3.,1.7,.8),24)];s.dof=.10;ro=B[2]((0,.03,.8))
    def an(O,Z,T_,t_):
        O=O+cv2.resize(CI.fogo(s.cm,Z,T,B[0],B[1],56,.72,f=.9),(W,H))
        for i in range(7): O=CI.faiscas(s.cm,Z,T,TB+.06+i*.10,(.1,.05,13.55+VM_*.95/2*(1-min(1,(.06+i*.10)/.95))**2+.8),(.4*(-1)**i,.45,-.9),60,5.,.5,O=O,s=i)
        return CI.chuva(O,Z,s.cm,T)
    s.p['antes']=an;s.p['cromo']=.5*pul(T,TB+.9,6)*(T<a);return s
def JA(t,d,T):   # sobe a fachada até a sacada
    a=v0('d1');T0=T-t;fm=T0+d;V=np.array(VJ)
    K=[(T0,(-.42,1.35,11.7),(1.6,5.0,14.),9,900,'l'),(T0+.62,(1.15,8.75,12.35),V-(0,.30,0),-7,820,'g'),(a+.95,(1.75,9.35,12.95),V-(0,.16,0),3,940,'l'),(a+1.25,(2.62,9.72,12.85),V-(0,.10,0),-9,900,'g'),(fm-.20,(2.80,9.52,13.30),V-(0,.06,0),4,980,'l'),(fm,(3.2,9.5,13.6),V+(1.2,-.2,.1),0,900,'g')]
    K=[(k[0],k[1],k[2],k[3],k[4]*(1.22+.55*(i>0)),k[5]) for i,k in enumerate(K)];s=cid(T,cam(T,K,trem=.03),(T0+.18,),14.);s.l=[((4.6,10.2,14.3),(3.4,1.8,.7),.2,0),((1.8,10.6,12.4),(3.4,.8,2.8),.3,0),((1.2,8.6,15.9),(.4,2.6,5.2),.3,0),((2.6,9.6,12.4),(1.7,1.25,1.1),.2,0)]
    s.ator('viuva',V,T,boca=fal(T,'d1',g=1.),sorri=.45,ox=-.35,oy=.55,ab=.62,gira=-5+4*math.sin(T*1.6),yaw=-.10,me=(-205,760),md=(290,400+14*math.sin(T*2)),mD='solta',taca=1,fil='#ffb070');s.gente[-1]['voa']=True;s.vol+=[((4.8,10.3,14.3),(-1,-.25,-.35),(3.6,2.0,.9),36)];s.dof=.12;s.p['antes']=lambda O,Z,T_,t_:CI.chuva(O,Z,s.cm,T,chao=False,f=1.05);s.p['flash']=.9*sm(fm-.13,fm,T)**2;return s
# ================= SALÃO
ZF_=1.42
def sal(T,K,trem=0.,luz=1.,ts=(),verm=0.):
    K=[(k[0],k[1],np.array(k[2],float)-np.array([0,.09,0]),k[3],k[4]*ZF_,k[5]) for k in K];s=S_(T,cam(T,K,trem),'salao',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=0.;s.est=0.;v=clar(T,*ts);w=verm;fl=.88+.12*math.sin(T*17)*math.sin(T*7.3)+.06*math.sin(T*31);l=luz
    s.am=(.006+.012*l+.05*v,.006+.008*l+.06*v,.013+.010*l+.10*v);s.l=[((.0,2.95,3.3),(7.6*l,5.0*l*(1-.6*w),2.9*l*(1-.6*w)),.28,0),((-2.35,.62,4.1),(7.2*fl*(.35+.65*l),2.6*fl*(.35+.65*l),.55*fl),.20,0),((.1,2.4,6.65),(1.3+14*v,3.0+16*v,7.4+22*v),.30,0),((1.7,2.2,1.2),((2.0+3*w)*l+.2,(1.1-.6*w)*l+.25,(2.5-1.5*w)*l+.7),.35,0)]
    s.fill=(.10*l+.012+.35*v,.075*l+.014+.38*v,.11*l+.03+.5*v);s.ex=.95;s.fog=.0006;s.raio=.03;s.vol=[((0,4.6,10.2),(0,-.42,-1),(.55+7*v,.95+8*v,2.1+11*v),17),((0,3.5,4.),None,(2.2*l,1.35*l,.7*l),0),((-2.6,.55,4.1),None,(1.8*fl,.65*fl,.12),0),((0,4.3,4.0),(.0,-1,-.05),(1.5*l,.95*l,.55*l),38)];s.p['neb']=.022;s.p['esp']=.95;s.luz_=l;return s
_pt=np.random.default_rng(2).random((150,4))
def ar(s,T,f=1.,extra=None):
    """fogo da lareira, chamas das velas e poeira dourada"""
    def an(O,Z,T_,t_):
        R,o=CI.eixos(s.cm);S=CI.fogo(s.cm,Z,T,[(-2.74,.18,3.9),(-2.74,.18,4.1),(-2.74,.18,4.3)],(0,0,0),34,.62,.085,CI.LJ,.62*(.5+.5*s.luz_),chao=False);S=CI.fogo(s.cm,Z,T+3,[(-2.35,.0,4.1)],(0,0,0),1,.1,.05,CI.LJ,0.,S,False);P=(_pt[:,:3]*[6,3.4,6]+np.array([.05*T,.03*T,0])+.08*np.sin(T*.7+_pt[:,3:4]*20))%[6,3.4,6]+[-3,.1,.9];S=CI.bolas(s.cm,Z,P,.004+.006*_pt[:,3],np.tile(np.float32([.45,.85,1.35]),(150,1)),(.25+.55*np.sin(T*1.3+_pt[:,3]*40)**2)*f*s.luz_,S);O=O+cv2.resize(S,(W,H));return extra(O,Z) if extra else O
    s.p['antes']=an
D0=(-.52,1.72,4.30);W0=(.72,1.66,4.10)
def empunha(s,o,p,di,k=(.0,.62)):
    """mãos do ator em dois pontos do cabo; devolve me, md e a direção do cabo na tela"""
    a,b=[rel(s,o,np.array(p)+np.array(di)/np.linalg.norm(di)*q) for q in k];e=np.array(b)-np.array(a);q=sorted([a,b]);return dict(me=q[0],md=q[1],mE='cabo',mD='cabo',cabo=tuple(e/np.linalg.norm(e)))
def EN(t,d,T):   # "é a minha primeira vez" / os sete retratos
    a,b=v0('m2'),v0('d2');T0=T-t;fm=T0+d;se=ww('d2','7')
    K=[(T0,(1.7,2.95,-.6),(-.3,1.3,5.),14,640,'l'),(a-.12,(-.05,1.42,2.35),(D0[0]+.02,1.50,4.3),-4,860,'g'),(a+.95,(-.22,1.48,2.60),(D0[0]+.02,1.54,4.3),3,960,'l'),(a+1.25,(-1.30,1.18,3.00),(D0[0]+.0,1.62,4.3),10,860,'g'),(b-.16,(-1.0,1.42,3.15),(D0[0]+.0,1.66,4.3),3,960,'l'),(b+.20,(-.10,1.56,2.30),(W0[0]+.05,1.48,4.1),6,940,'g'),(se-.28,(.02,1.58,2.45),(W0[0]+.05,1.50,4.1),2,1000,'l'),(se+.10,(1.35,2.05,.55),(3.,2.25,1.9),-6,820,'g'),(fm-.02,(1.05,2.05,3.0),(3.,2.2,4.55),3,820,'l'),(fm,(1.05,2.05,3.02),(3.,2.2,4.6),3,820,'l')]
    s=sal(T,K,.03,ts=(T0+.30,));w=math.sin(T*8)
    s.ator('morte',D0,T,boca=fal(T,'m2',g=1.),medo=.45,triste=.8,ox=.55 if T>a+.3 else 0,oy=.35,gira=-7+4*math.sin(T*2.2),me=(-62+14*w,600),md=(62+14*w,590),mE='solta',mD='solta',treme=.10,fil='#7ab8ff',gotas=1.)
    s.ator('viuva',W0,T+.7,boca=fal(T,'d2',g=1.),sorri=.65,ox=-.55 if T<b-.1 else -.1,oy=.15,ab=.58,yaw=-.10,gira=4*math.sin(T*1.7),me=(-190,760),md=(290,395+12*math.sin(T*2.3)),taca=1,fil='#ffb070');s.dof=.13;ar(s,T);s.p['flash']=.9*(1-sm(0,.14,t))**2;return s
def FO(t,d,T):   # ela puxa a foice; "é grande assim?"; "não sei usar"
    a,b=v0('d3'),v0('m3');T0=T-t;fm=T0+d;gr=ww('d3','grande');o=np.array((-.56,1.72,4.45));q=golpe((T-T0-.16)/.62);ba=.0
    if T>b-.1: ba=(9+13*math.sin((T-b)*4.6))*min(1,(T-b+.1)*2.)
    an=math.radians(ba);di=np.array([.16+math.sin(an),1.*math.cos(an),-.10]);la=np.array([-math.cos(an),.16+math.sin(an)*.9,-.22]);p=np.array([-.27+.10*math.sin(an),1.08-.75*(1-q),4.24])
    tp=ponta(p,di,la,.95);md_=ponta(p,di,la,.35)
    K=[(T0,(-.9,.35,2.6),(-.4,1.6,4.3),-14,680,'l'),(T0+.62,(-1.75,2.35,2.55),(-.75,2.25,4.05),-9,760,'g'),(a-.16,(.30,2.45,2.60),(-.35,2.30,4.05),5,800,'l'),(a+.18,(.05,1.62,2.05),(W0[0]+.02,1.55,4.1),-5,900,'g'),(gr-.12,(.22,1.60,2.35),(W0[0]+.02,1.60,4.1),1,1000,'l'),(gr+.16,(1.05,1.36,2.75),(W0[0]+.02,1.63,4.1),9,980,'g'),(b-.14,(.80,1.58,2.95),(W0[0]+.0,1.64,4.1),2,1080,'l'),(b+.20,(-.10,1.30,2.0),(-.48,1.66,4.4),8,760,'g'),(fm-.02,(-.22,1.38,2.25),(-.46,1.62,4.4),-4,820,'l'),(fm,(-.2,1.38,2.3),(-.46,1.62,4.4),-4,820,'l')]
    s=sal(T,K,.04+.5*pul(T,T0+.62,6),ts=(T0+.58,));s.d+=foice(p,di,la,.35+.65*q);h=empunha(s,o,p,di)
    s.ator('morte',o,T,boca=fal(T,'m3',g=1.),medo=.85*(T>b-.2),raiva=.5*(T<a),sorri=.5*(T<a),triste=.3*(T>b),ox=(.5*math.sin(T*4.6) if T>b-.1 else -.2),oy=-.5 if T<a or T>b else .1,gira=(-ba*.4 if T>b-.1 else 3*math.sin(T*2)),treme=.25*(T>b-.1),fil='#7ab8ff',**h)
    s.ator('viuva',W0,T+.7,boca=fal(T,'d3',g=.9),ox=-.5,oy=-.75 if T>a-.1 else -.3,ab=1.0 if T>a-.2 else .8,medo=.6*(T>a-.1)*(T<b),sorri=.5*(T>gr+.3),yaw=-.12,gira=-6,me=(-60,410) if T>a-.1 and T<b else (-190,760),mE='aberta' if T>a-.1 and T<b else 'solta',md=(285,440),taca=1,fil='#ffb070');s.dof=.10
    L_=ponta(p,di,la,min(1,max(0,(T-T0-.5)/.75)),.35+.65*q)
    def ex(O,Z):
        O=CI.faiscas(s.cm,Z,T,T0+.50,md_,(0,.5,-.4),90,3.2,.8,CI.AZ,O,3)
        if T0+.5<T<T0+1.35: u=(T-T0-.5)/.85;O=O+cv2.resize(CI.bolas(s.cm,None,[L_,L_],[.16,.03],np.float32([[2.,1.3,.8],[5,5,5]]),np.array([1.2,2.6])*math.sin(math.pi*u)),(W,H))
        return O
    ar(s,T,1.,ex);return s
PG=np.array((-1.06,.95,6.40));DG=nor3((-.10,.92,.10));LG=nor3((-.86,.05,.50))
def GO(t,d,T):   # "segura firme e vai com força" -> a foice crava na parede -> "agora não sai"
    a,b=v0('d4'),v0('m4');fo=ww('d4','força');T0=T-t;fm=T0+d;ip=b-.42;u0=ip-.46;e=min(1,max(0,(T-u0)/.46));g=e**2.4;o0,o1=np.array((-.56,1.72,4.45)),np.array((-.80,1.72,6.05));pr_=sm(fv('d4')-.35,u0,T);o=mx(o0,o1,sm(u0-.1,ip,T));px=(T>b-.1)*(max(0,math.sin((T-b)*9.))**2);v=.05*px
    p0,d0,l0=np.array((-.27,1.08,4.24)),np.array((.16,1.,-.10)),np.array((-1,.16,-.22));p1,d1,l1=np.array((-.36,1.12,4.30)),np.array((.85,.75,-.25)),np.array((-.35,.85,-.55));p=mx(mx(p0,p1,pr_),PG+np.array([.03,.0,-.05])*v*10,g);di=mx(mx(d0,d1,pr_),DG,g);la=mx(mx(l0,l1,pr_),LG,g)
    im=ponta(PG,DG,LG,.80);WG=np.array((.42,1.66,4.62)) if T<ip+.1 else np.array((.62,1.66,5.55))
    K=[(T0,(-.2,1.38,2.3),(-.42,1.60,4.4),-4,820,'l'),(a+.10,(.62,1.60,2.75),(-.02,1.58,4.5),5,900,'g'),(a+.95,(.48,1.58,2.95),(.0,1.60,4.5),1,960,'l'),(a+1.25,(-.10,1.50,2.90),(.40,1.62,4.62),8,1060,'g'),(u0-.30,(.10,1.60,3.05),(.40,1.63,4.62),0,1120,'l'),(u0+.02,(.75,1.15,2.5),(-.1,1.65,4.7),-9,760,'g'),(ip+.02,(-.55,1.75,3.75),im+(.25,-.25,0),10,740,'g'),(b-.10,(-.75,1.80,3.95),im+(.25,-.35,0),4,800,'l'),(b+.26,(-1.05,1.45,3.45),(-1.15,1.86,6.1),-7,820,'g'),(b+1.25,(-1.22,1.45,3.70),(-1.17,1.84,6.1),2,880,'l'),(b+1.55,(-.15,1.62,4.15),(-.86,1.70,6.05),-9,860,'g'),(fm-.02,(-.35,1.55,4.35),(-.86,1.72,6.05),4,930,'l'),(fm,(-.35,1.55,4.36),(-.86,1.72,6.05),4,930,'l')]
    s=sal(T,K,.03+1.5*pul(T,ip,5)+.16*(T>b),ts=(ip,));s.d+=foice(p,di,la,1.);h=empunha(s,o,p,di,(.0,.55))
    s.ator('morte',o,T,boca=max(fal(T,'m4',g=1.),.8*(u0<T<ip+.2)),medo=.9*(T>ip),raiva=.9*(u0-.3<T<ip),triste=.3*(T<u0-.3),ox=-.5 if T>ip else .5*(T<u0),oy=-.4*(T>ip),gira=(-12-9*px if T>b-.1 else -5),treme=.35*(T>b-.1),incl=30*px,fil='#7ab8ff',**h)
    s.ator('viuva',WG,T+.7,boca=fal(T,'d4',g=1.),ox=-.55,oy=.0,ab=.60,sorri=.6,mau=.0,yaw=-.14,gira=-7+3*math.sin(T*2),me=(-215,470) if T<u0 else (-190,760),mE='solta',md=(285,420),taca=1,fil='#ffb070');s.dof=.09
    def ex(O,Z):
        O=CI.faiscas(s.cm,Z,T,ip,im+(0,0,-.05),(.1,.35,-.9),170,5.,.95,CI.LJ,O,5,1.2);O=poeira(s,T,im+(0,-.1,-.15),ip,.8,(.10,.10,.13),1.3,.8)(O,Z,T,t)
        for i in range(3): O=CI.faiscas(s.cm,Z,T,b+.30+i*.7,im+(0,0,-.05),(.1,.1,-.7),36,2.4,.6,CI.LJ,O,9+i)
        return O
    ar(s,T,1.,ex);s.p['cromo']=.9*pul(T,ip,6);s.p['flash']=.55*pul(T,ip,18);return s
def PU(t,d,T):   # "puxa devagar" / "tá saindo" / a luz apaga
    a,b=v0('d5'),v0('m5');T0=T-t;fm=T0+d;so=fv('m5')-.02;x=.38*sm(b,so,T)*(.55+.45*math.sin((T-b)*6.4)**2);k=max(0,T-so);p=PG+np.array(LG)*-x+np.array([.15,.35,-1.6])*min(1,k/.3);di=np.array(DG)+np.array([.9,.1,-.7])*min(1,k/.3);la=np.array(LG)+np.array([.2,1.4,-1.2])*min(1,k/.3);o=np.array((-.80,1.72,6.05))+np.array([.3,0,-.75])*x+np.array([.5,-.15,-1.])*min(1,k/.3);WG=np.array((.62,1.66,5.35));px=math.sin((T-b)*12.8)*(T>b);im=ponta(PG,DG,LG,.80)
    K=[(T0,(-.35,1.55,4.35),(-.86,1.72,6.05),4,930,'l'),(a+.04,(.10,1.54,3.35),(WG[0]+.03,1.54,5.35),-5,940,'g'),(b-.14,(.18,1.56,3.5),(WG[0]+.03,1.56,5.35),0,1000,'l'),(b+.20,(-1.15,1.25,3.40),(-1.10,1.86,6.0),9,800,'g'),(b+1.05,(-1.30,1.32,3.62),(-1.12,1.86,6.0),2,850,'l'),(b+1.35,(-.20,1.70,4.05),(-.84,1.72,6.05),-10,860,'g'),(so-.35,(-.42,1.52,4.30),(-.84,1.76,6.05),5,960,'l'),(so,(-.50,1.5,3.2),(-.60,1.70,5.0),-4,760,'g'),(fm,(-.3,1.55,2.4),(-.20,1.75,4.4),6,740,'l')]
    of=T>so+.24;l=1. if not of else 0.;s=sal(T,K,.04+.22*(T>b)+1.2*(k>0),luz=l*(1 if T<so+.10 else (.3+.7*(math.sin(T*90)>0))),ts=());s.d+=foice(p,di,la,1.);h=empunha(s,o,p,di,(.0,.55))
    s.ator('morte',o,T,boca=max(fal(T,'m5',g=1.),1.*(k>0)),medo=.9 if T<b else .5+.5*(k>0),raiva=.3*(T>b)*(k<=0),ox=-.4,oy=-.4,gira=-10+8*px,treme=.4*(T>b),incl=26*px,fil='#7ab8ff',**h)
    s.ator('viuva',WG,T+.7,boca=fal(T,'d5',g=1.),ox=-.6,oy=.05,ab=.46,sorri=.4,yaw=-.12,gira=5*math.sin(T*1.6),me=(-190,760),md=(150,330) if T<a-.05 else (285,410),taca=1,fil='#ffb070');s.dof=.09
    def ex(O,Z):
        for i in range(5): O=CI.faiscas(s.cm,Z,T,b+.15+i*.42,im+(0,0,-.05),(.1,.1,-.7),44,2.6,.6,CI.LJ,O,19+i)
        O=CI.faiscas(s.cm,Z,T,so+.02,im,(.2,.3,-1),150,5.5,.9,CI.LJ,O,33);return CI.faiscas(s.cm,Z,T,so+.16,(0,2.5,4.),(0,.1,-.3),160,4.,1.,CI.LJ,O,40,1.5)
    ar(s,T,1.,ex);s.p['flash']=.8*pul(T,so+.16,16);s.p['cromo']=.7*pul(T,so,5);return s
WE=np.array((.46,1.66,3.95));DE=np.array((-.62,1.72,4.45))
def ES(t,d,T):   # no escuro; a luz volta e a foice está com ela
    a,b,c=v0('d6'),v0('d7'),v0('d8');T0=T-t;fm=T0+d;lz=fv('d6')+.38;l=sm(lz,lz+.05,T)*(1. if T>lz+.24 else (math.sin(T*95)>-.2));q=golpe((T-c-.06)/.34)
    K=[(T0,(-.3,1.55,2.4),(-.35,1.70,4.4),6,800,'l'),(a+.62,(-.62,1.55,2.85),(-.50,1.70,4.4),-5,920,'l'),(a+.95,(-.95,1.45,3.30),(-.60,1.74,4.4),10,900,'g'),(lz-.05,(-.45,1.72,3.25),(-.58,1.72,4.4),-4,960,'l'),(lz+.40,(-.02,1.42,1.60),(-.08,1.48,4.2),-4,760,'g'),(b-.12,(-.06,1.50,2.00),(-.04,1.52,4.2),1,820,'l'),(b+.22,(-.10,1.40,2.15),WE-(.02,.02,0),-7,900,'g'),(c-.10,(-.02,1.46,2.50),WE-(.02,.0,0),-2,1040,'l'),(c+.14,(.18,1.52,2.95),WE+(0,.05,0),5,790,'g'),(fm,(.20,1.54,3.0),WE+(0,.05,0),8,800,'l')]
    s=sal(T,K,.03+.7*pul(T,lz,6)+.8*pul(T,c+.06,5),luz=l,ts=(a+1.02,lz),verm=.55*sm(b-.1,b+.3,T));pi_=.05 if (T%1.05)<.10 else 1.
    if T>lz-.3:
        w=.03*math.sin(T*2.);di=mx((.10+w,1.,-.05),(.10,.95,-.30),q);la=mx((-1.,.10,-.25),(-.95,-.05,-.40),q);p=WE+np.array([.20,-1.02,-.10])+np.array([-.02,.0,-.10])*q;s.d+=foice(p,di,la,1.);g=rel(s,WE,p+np.array(di)/np.linalg.norm(di)*.72);h=dict(md=g,mD='cabo',cabo=tuple(un47((np.array(rel(s,WE,p+np.array(di)))-np.array(rel(s,WE,p))))))
    else: h=dict(md=(285,410),taca=1)
    vz=T>lz+.45
    s.ator('morte',DE,T,ab=pi_ if T<lz else None,medo=.35 if T<lz else 1.,ox=(.7*math.sin(T*4.2) if T<lz else (0 if not vz else .85)),oy=(0 if T<lz else (.9 if not vz else -.15)),boca=.0 if T<lz+.4 else .55*(1-sm(b,b+.5,T))+.12,gira=3*math.sin(T*3)+(6 if vz else 0),me=(-150,470) if T>lz-.1 else (-250,790),md=(150,470) if T>lz-.1 else (250,790),mE='aberta',mD='aberta',treme=.5*(T>lz),fil='#7ab8ff' if T>lz else '#101830',fogo=1.)
    s.ator('viuva',WE if T>lz-.3 else (.72,1.66,4.1),T+.7,boca=fal(T,'d6','d7','d8',g=1.1),sorri=.9*(T>lz),mau=sm(b-.15,b+.35,T),ox=-.5 if T<b-.1 else 0,oy=.05,ab=.72 if T<b else .66,yaw=-.06,gira=-5+3*math.sin(T*1.9)-6*q,me=(-185,745),fil='#ffb070' if T>lz else '#101830',**h);s.dof=.09
    if T<lz: s.gente[0]['emi']=5.;s.gente[1]['brilho']=.4
    def ex(O,Z): return CI.faiscas(s.cm,Z,T,c+.12,np.array(s.cm.o)*[.001,-.001,.001]+[.0,.0,.9],(.8,.2,.1),110,3.,.6,CI.LJ,O,50)
    ar(s,T,1. ,ex);s.p['flash']=max(.5*pul(T,lz,14),1.*sm(fm-.10,fm,T)**2);s.p['cromo']=.6*pul(T,lz,6)+.6*pul(T,c+.1,5)*(T>c);return s
un47=lambda v:np.array(v)/(np.linalg.norm(v)+1e-6)
P_INI=(np.array([-1.0,64.,26.]),np.array([3.,34.,64.]),34.,640.)
def SA(t,d,T):   # a câmera sai pela janela e sobe de volta à tempestade
    T0=T-t;u=t/d;e=1-(1-u)**2.6;p=mx((2.2,10.2,11.5),P_INI[0],e)+np.array([-2.5*math.sin(math.pi*e),0,0]);al=mx((4.4,9.2,15.),P_INI[1],sm(.10,.92,u));ro=mx([-10.],[P_INI[2]],sm(0,1,u))[0];s=cid(T,camp(T,p,al,ro,760+(P_INI[3]-760)*sm(0,1,u),.04),(T0+.50,),14.);s.vol+=[((4.8,10.3,14.3),(-1,-.25,-.35),(3.6,2.0,.9),36)]
    s.ator('viuva',VJ,T,sorri=.8,ox=-.3,oy=.2,ab=.6,me=(-190,760),md=(230,360+20*math.sin(T*6)),mD='aberta',fil='#ffb070') if u<.5 else None
    for c in s.gente: c['voa']=True
    def an(O,Z,T_,t_): O=CI.relampago(O,s.cm,Z,T,T0+.50,(-14,70,60),(1.5,24,52),5);O=CI.chuva(O,Z,s.cm,T,vista=(0,60*(1-u)**1.6,0),chao=False,f=1.1);return CI.gota(O,540+60*math.sin(0)*1,900+80*math.sin(1),118+46*math.sin(.5),T,sm(.86,.97,u))
    s.p['antes']=an;s.p['flash']=1.*(1-sm(0,.16,t))**2;return s
CENAS=[(0,IN),(TB+.02,CH),(fv('m1')+.08,JA),(fv('d1')+.18,EN),(fv('d2')+.34,FO),(fv('m3')+.10,GO),(fv('m4')+.06,PU),(fv('m5')+.52,ES),(fv('d8')+.18,SA)]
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
            if os.environ.get('CJ') and (_.__name__ in('IN','CH','JA','SA'))!=(os.environ['CJ']=='cidade'): continue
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
