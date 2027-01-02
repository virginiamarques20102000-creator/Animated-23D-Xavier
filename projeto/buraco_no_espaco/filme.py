"""filme.py — "Tem alguma coisa comendo as estrelas": tudo pelos olhos do Caio, no espaço. 1080x1920, 60 fps"""
import sys,os,json,re,time;_B='/tmp/claude-0/s/651813703852/scratchpad/nv/';sys.path[:0]=[_B+'k33',_B+'k29',_B+'k32'];os.environ['S2']='1'
from base import *
from base import _r,_t,_P
import elenco,subprocess
import c4 as C3
from cartas import prepara,compoe
from lugar33 import *
FPS=60;VELS=dict(c=1.06,n=1.08,j=1.08,d=1.);K='k33/';CAIO=13;PAI=18;MAE=4;RWD,RHT=810,1440
W_=json.load(open(B+K+'w.json'));W_.update(json.load(open(B+K+'w2.json')))
SEQ=[('c01_1',.25),('j01_1',.10),('c02_2',.10),('j02_1',.14),('n1_3',.30),('c03_3',.18),('j03_2',.16),('c04_1',.14),('j04_0',.12),('c05_2',.12),('c06_1',.50),('j05_1',.32),('n2_4',.34),('c07_1',.24),('j06_1',.14),('c08_1',.16),('j07_1',.22),('n3_4',.45),('d01_1',.35),('c09_1',.22),('j08_1',.16),('c10_2',.12),('j09_1',.22),('c11_1',.22),('j10_1',.10),('c12_1',.08),('n4_4',.12),('c13_1',.50),('n5_3',.30),('d02_1',.60),('c14_1',2.35)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VELS[n[0]];x0_=max(0,W_[n+'_lim'][0]-.03);x1_=W_[n+'_lim'][1]+.03;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
FALA=_a;K_={n.split('_')[0]:n for n in VOZ}
lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
pul=lambda t,a,v=5.:0. if t<a else math.exp(-(t-a)*v)
SUS=round(fv('d02')+.38,3);FIM=fv('c14')+.42
# ---------------- texturas do céu
def _nuv():
    p=B+'k31/terra/nuv.png'
    if not os.path.exists(p): a=cv2.imread(B+'k31/terra/clouds.png',-1)[...,3].astype(np.float32);cv2.imwrite(p,np.repeat(np.clip(a*1.25,0,255).astype(np.uint8)[...,None],3,2))
_nuv();TER=tuple(C3.tex(f'k31/terra/{n}',4096) for n in('earth-blue-marble.jpg','earth-night.jpg','nuv.png'));VIA=C3.tex('k31/terra/night-sky.png',4096)
def terra(c,r,yaw=0,pit=0,rol=0,apaga=None,cidade=1.,ar=1.): a=apaga or (0,0,-9,.1);return pla(1,c,r,yaw,pit,rol,(ar,1,1),(*a,cidade,1.),TER)
def buraco(d,r,forca=1.,borda=.72,s=0.,cor=(0,0,0)): return pla(4,(d[0]*3000,d[1]*3000,d[2]*3000),r,k=(forca,borda,s),cor=cor)
# ---------------- quadro
class S_:
    def __init__(s,T,cm,set_='vazio',sol=(-.5,.6,-.5),f=4.2): s.T=T;s.cm=cm;s.set=set_;s.sol=sol;s.l=[(sol,(f,f*.93,f*.82),.02,1)] if f else [];s.d=[];s.pl=[];s.am=(.020,.026,.045);s.ex=.95;s.dof=0.;s.foco=None;s.via=1.;s.est=1.;s.vr=base_(70,-28,40);s.si=1.;s.disco=1.;s.fog=0.;s.raio=1.;s.seco=0.;s.cap=1.;s.p={};s.cards=[];s.gente=[];s.ag=dict(agua=0,amb=(0,0,0));s.fill=(.10,.12,.17);s.cone=((0,0,1),20.,8.)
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
def casco(t,d,T,a,b,**k): s=S_(T,P3(t,d,a,b,**k),'nave',(-.62,.62,-.35),2.7);s.pl=[terra((300,-1450,1900),1250,-30,20,18)];return s.azul(.55)
PO=(0,34.,1000.)
def olhos(s,T,lig=1.,abre=.62,dz=0.,boca=0.,corpo=0.,esc=62.,rol=0.,olho=(0,-.2),yaw=0.,pit=0.):
    MA[OLHO].em=6*lig;C3.pronto();s.d+=demonio(T,(PO[0],PO[1]-20,PO[2]-dz),esc,yaw,pit,rol,boca,abre,olho,brilho=lig,frag=boca>.3);s.raio=corpo;return s
def _esc(t,d,T,z0,z1,f0,f1,trem=0.,ro=3): s=S_(T,P3(t,d,(0,-24000,z0*1000,0,0,ro,f0),(0,-24000,z1*1000,0,0,-ro,f1),trem=trem),sol=(-.4,.3,.9),f=0);s.si=0.;s.am=(.0,.0,.0);s.via=1.5;s.est=1.4;s.pl=[buraco(nor3((0,.02,1)),.86,1.,.80,2.)];s.ex=1.2;return s
def visor(T,boca=0.,medo=.6,forca=.5,ox=0.,oy=0.,cor=(.45,.62,1.),vm=.6,e=1.5,ab=.95):
    """o rosto do Caio refletido por dentro do vidro"""
    def f(O):
        g=skia.Surface(W//2,H//2);c=g.getCanvas();c.clear(0);c.scale(.5,.5);c.translate(540+8*noi(T*.8,3),940+9*noi(T*.7,5));c.scale(-e,e);M.aux=False;M.emi=[];elenco.cabecaG(c,T,CAIO,.05*noi(T,4),0,boca,ab,ox,oy,medo,suor=1.);a=g.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32)/255;y=np.linspace(0,1,H//2)[:,None];x=np.linspace(-1,1,W//2)[None];X=a[...,:3]**2.2;X=X+.016;l=np.float32(cor[::-1])*(1.15*np.clip(.85-.9*y+.35*x,0,1))[...,None]+np.float32([.10,.28,1.15])*(vm*np.clip(y*1.7-.72,0,1))[...,None]*2.;X=cv2.GaussianBlur(X*l,(0,0),.8);al=cv2.GaussianBlur(a[...,3],(0,0),14)[...,None];X=X+.22*np.roll(X,(3,5),(0,1));X=cv2.resize(X,(W,H));al=cv2.resize(al,(W,H))[...,None];return O*(1-.72*forca*al)+X*forca*2.1
    return f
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
G0=nor3((.05,.10,1.));LJ=(1.,.48,.18)
def esp(t,d,T,a,b,set_='vazio',sol=(-.7,.45,-.55),f=3.6,**k): s=S_(T,P3m(t,d,a,b,**k),set_,nor3(sol),f).azul(.6);s.cap=0.;s.via=1.1;return s
def bur(q,r,b=.90): return buraco(q,r,1.,b,5.,(1.,.40,.10))
def quente(s,f=1.,d=(.1,.2,-1.)): s.l.append((nor3(d),tuple(q*f for q in LJ),.2,1));return s
def luvas(s,T,o=(0,0,0),ab=.12,e=(-.18,-.24,.50),dd=(.20,-.29,.48)):
    o=np.array(o,float);s.d+=braco(o+flutua(T)+np.array(e),(.22,.62,.75),(-.35,.85,-.5),o+(-.30,-.62,.05),1,ab+.05*math.sin(T*1.3),1.,.15)+braco(o+flutua(T,9)+np.array(dd),(-.30,.50,.8),(.35,.85,-.45),o+(.32,-.64,.05),-1,ab+.06*math.sin(T*1.1),.9,.25)
def poeira(s,T,q,r_,n=26,vel=1.,D=30.,m=None,o=None):
    """estrelas arrancadas, girando até a borda do buraco (direção q, raio r_ em rad)"""
    r=random.Random(3);q=np.array(nor3(q));e1=np.cross((0,1,0),q);e1/=np.linalg.norm(e1);e2=np.cross(q,e1);B0=math.tan(r_)*D;o=np.array([s.cm.o[0],-s.cm.o[1],s.cm.o[2]])/1000 if o is None else np.array(o,float)
    for i in range(n):
        a=r.uniform(0,6.283);f=.5+.8*r.random();u=(r.random()+T*.42*vel*r.uniform(.7,1.3))%1;R=lambda u:B0*(1.02+f*(1-u)**1.6);A=lambda u:a+1.5*u*u;g=lambda u:o+q*D+(e1*math.cos(A(u))+e2*math.sin(A(u)))*R(u);u0=max(0,u-.07-.06*u);w=.0016*D*(.45+u)*(.5+.9*r.random())*min(1,u*6);s.d.append(tubo3([g(u0),g((u+u0)/2),g(u)],[w*.1,w*.7,w],m or ESTB,5))
ESTB=mat('estrelab',c=(1.,.80,.50),em=9.,tipo=2);FAI=mat('faisca',c=(1.,.75,.35),em=14.,tipo=2);MAG=mat('mang',c=(.05,.24,.62),ru=.42,re=.6);MAN2=mat('mangd',c=(1.,.52,.04),ru=.5,re=.4)
def faiscas(s,T,o,n=16,R=.5,semente=24):
    r=random.Random(int(T*semente));o=np.array(o,float)
    for _ in range(n): d_=np.array([r.gauss(0,1),r.gauss(.4,1),r.gauss(0,1)]);d_/=np.linalg.norm(d_);l=r.uniform(.2,1.)*R;s.d.append((tubo3([o+d_*l*.55,o+d_*l],.0022,FAI,4)[0],FAI))
# ---------------- 1. o buraco
def a1(t,d,T):   # dentro do capacete: a Terra sai de quadro e o buraco enche a tela
    u=sm(.02,.55,t/d);s=S_(T,P3(t,d,(0,0,0,-16,16,-14,820),(0,0,500,0,-3,3,1000),e=.55,trem=.12),sol=(-.86,.36,.22),f=4.).azul(.8);r=.42+.20*t/d+.05*pul(t,.9,5);s.pl=[bur(nor3((.02,.12,1)),r),terra((-900,-1700,1700),1250,-55,-32,14)];s.vr=base_(64,-18,58);quente(s,1.2,(.05,.2,1));poeira(s,T,(.02,.12,1),r,40);luvas(s,T,(0,0,.5*(t/d)**.55));s.via=1.3;s.ex=1.05;s.p=dict(flash=.5*pul(t,0,9));return s
def a2(t,d,T):   # o rosto dele com o buraco no vidro
    s=esp(t,d,T,mira((-260,60,-1300,0,0,4,1500),(0,-.10,0)),mira((140,0,-1020,0,0,-4,1560),(0,-.10,0)));s.pl=[terra((700,-1100,2300),1000,-30,20,18)];quente(s,1.5);s.ator('busto',(0,0,0)+flutua(T)*2,T,boca=fal(T,'c02','c01'),medo=.75,ox=.05,oy=-.25,quente=1.,yaw=-.06,treme=.15,fil='#ff9a4a');return s
def a3(t,d,T):   # atrás dele, pequeno, diante do buraco
    u=t/d;s=esp(t,d,T,mira((900,500,-3300,0,0,6,1000),(.1,.5,0)),mira((-400,200,-4300,0,0,-4,1080),(.1,.5,0)),trem=.05);s.pl=[bur(nor3((.02,.14,1)),.40+.24*u),terra((-1500,-1500,1800),1100,-55,-32,14)];quente(s,1.6,(.05,.2,1));poeira(s,T,(.02,.14,1),.40+.24*u,46,1.2);s.ator('costas',(0,.1,0)+flutua(T)*4,T,rol=5*math.sin(T*.8),fil='#ff9a4a',treme=.1);s.d+=cabo([(0,-.1,.1),(.5,-.6,-.4),(1.1,-.8,-1.4),(1.,-1.6,-2.8),(2.4,-2.4,-4.)],T,.016,90,1.6);return s
# ---------------- 2. a mangueira
def b1(t,d,T):   # a nave inteira; ele lá em cima, pendurado
    u=t/d;s=esp(t,d,T,mira((-7200,-7000,-9500,0,0,-6,1000),(.3,3.3,.6)),mira((-1300,-4700,-4300,0,0,4,1150),(.05,3.75,0)),'nave',(-.62,.62,-.35),3.);s.pl=[terra((300,-1450,1900),1250,-30,20,18)];p=np.array([.1,4.1,0])+flutua(T)*5;s.ator('astro',p,T,rol=9*math.sin(T*.9),medo=.3,oy=.3);s.d+=cabo([p+(0,-.2,.1),p+(.6,-.7,.3),(1.2,3.0,.9),(.8,2.3,1.6)],T,.018,70,1.4);s.d+=[tubo3(suave([(.0,2.2,-.1),(-.35,2.9,-.5),(.3,3.4+.1*math.sin(T*3),-.7),(-.4,3.9+.1*math.sin(T*2.3),-.2)],60),.085+.008*np.abs(np.sin(np.arange(60)*1.1)),MAG,14,3)];return s
def b1b(t,d,T):   # olhando para as botas: a Terra lá embaixo
    u=t/d;s=S_(T,P3(t,d,(0,60,-60,9,60,-12,700),(60,20,60,-12,68,10,800)),sol=(-.75,.55,-.25),f=3.4).azul(.9);s.pl=[terra((250,-2700,900),1500,95+u*4,28,-20)];s.via=.6
    for q in(-1,1):
        f=flutua(T,20+q)*2;h_=np.array([q*.15,-.36,-.42]);j=np.array([q*.19+.04*math.sin(T*.8+q),-.66,.20+.05*math.sin(T*.7+q*2)])+f;p=np.array([q*.17,-1.02,.70+.06*math.sin(T*.6+q)])+f;k=np.linspace(0,1,120);s.d.append(tubo3(suave([h_,j,p],120),.082-.010*k+.0022*np.sin(k*150)+.0025*np.sin(k*47),TEC,30,7,3));Q_=suave([h_,j,p],50);s.d.append(tubo3(Q_[28:32],.0785,AMA,30));sd=np.array(nor3(p-j));dr=np.array(nor3((q*.16,.81,.58)));QB=suave([p-sd*.02,p+sd*.05,p+sd*.12+dr*.01,p+sd*.135+dr*.10,p+sd*.13+dr*.20,p+sd*.125+dr*.27],26);rB=np.interp(np.linspace(0,1,26),[0,.25,.45,.65,.85,.95,1],[.088,.092,.100,.092,.080,.055,.004]);s.d+=[tubo3([p-sd*.045,p-sd*.04,p-sd*.01,p-sd*.005],[.080,.094,.094,.080],ANEL,28),tubo3(QB,rB,LUV,26,5,3),tubo3(suave([p+sd*.20+dr*.0,p+sd*.205+dr*.10,p+sd*.195+dr*.26],16),np.linspace(.075,.055,16),BOR,18)]
    s.d+=cabo([(.42,-.05,-.10),(.34,-.75,.45),(.10,-1.35,.95),(-.55,-2.1,1.5),(-.25,-3.4,2.4),(.9,-4.6,3.4),(1.6,-6.5,5.0)],T,.0095,190,1.5);return s
def b2(t,d,T):   # agarrado na mangueira que sacode
    u=t/d;s=esp(t,d,T,mira((-900,-3700,-2600,0,0,-7,1250),(0,3.65,0)),mira((700,-3900,-1900,0,0,5,1330),(0,3.65,0)),'nave',(-.62,.62,-.45),3.,trem=.10);s.pl=[terra((-700,-1250,2100),1100,-30,20,18),bur(nor3((.45,.62,1)),.16)];w=math.sin(T*2.6);s.ator('abraca',(.05*w,3.55+.06*math.sin(T*3.1),0),T,rol=10*w,boca=fal(T,'c03','n1',g=.9) if T>v0('c03')-.1 else 0,medo=.75,ox=-.2,oy=.35,gira_=0) if 0 else s.ator('abraca',(.05*w,3.55+.06*math.sin(T*3.1),0),T,rol=10*w,boca=bo('c03',T,.9),medo=.75,ox=-.2,oy=.35);return s
def cen(t,d,T,a,b,**k):
    s=S_(T,P3m(t,d,a,b,**k),'sala',(0,1,0),0);s.si=0.;s.disco=0.;s.cap=0.;s.seco=1.;s.via=0.;s.est=0.;s.am=(.035,.045,.065);s.l=[((-.62,1.62,-.35),(1.5,1.1,.62),.08,0),((.9,1.9,-.5),(.55,.95,1.25),.25,0),((.0,2.3,1.9),(.35,.75,1.1),.3,0)];s.fill=(.17,.17,.20);s.dof=.35;s.foco=1700;s.ex=1.15;MA[LAM].em=2.5;C3.pronto();return s
def b3(t,d,T):   # a Jurema, na maior calma
    s=cen(t,d,T,mira((-520,-1420,-1000,0,0,-4,1250),(-.10,1.15,.92)),mira((-160,-1400,-560,0,0,2,1320),(0,1.22,.92)));s.ator('jurema',(0,1.36,.92),T,pose='cafe',k=0.,boca=fal(T,'j03'),ox=-.1,oy=.1,fil='#5fd0ff');return s
def encaixe(t,d,T,u,sol=False):
    """a mangueira e a boca do encaixe, vistas do capacete; u=0 fora .. 1 dentro"""
    s=casco(t,d,T,(60,-2920,-760,2,34,6,900),(-20,-2880,-640,-3,36,-4,1010),trem=.10);c=np.array([.02,2.30,-.02]);n=np.array(nor3((-.10,.34,-1.)));s.d+=[(eixo_t(lat([(0,.150),(.05,.165),(.10,.165),(.13,.140),(.13,.118),(.02,.112),(.0,.112)],36),c,n),PL2),(eixo_t(lat([(.105,.168),(.105,.178),(.125,.178),(.125,.168)],36),c,n),AMA),(eixo_t(lat([(.004,.112),(.005,.0)],30),c,n),ESC)]
    for i in range(6): a=i*math.pi/3;e1=np.cross(n,(0,1,0));e1/=np.linalg.norm(e1);e2=np.cross(e1,n);s.d.append((roda(ESF,0,.012,c+n*.115+(e1*math.cos(a)+e2*math.sin(a))*.150),LVD if u>.95 else LVM))
    tr=np.array([math.sin(T*31),math.cos(T*27),0])*.006*(u<.95);p=c+n*(.34-.26*u)+tr+np.array([.05*math.sin(T*7),.04*math.cos(T*6),0])*(1-u);L=suave([p,p+n*.22,p+n*.42+(0,-.03,0),p+n*.62+(.10,-.18,.02),p+n*.80+(.30,-.50,.05)],80);k=np.arange(80);s.d+=[tubo3(L,.080+.007*np.abs(np.sin(k*.75)),MAG,26,3),*[tubo3(L[z:z+3],.0905,MAN2,26) for z in range(14,78,9)],tubo3([p-n*.05,p-n*.045,p+n*.035,p+n*.04],[.09,.104,.104,.09],ANEL,30),tubo3([p+n*.045,p+n*.05,p+n*.065,p+n*.07],[.09,.115,.115,.09],AMA,30)]
    e1=np.cross(n,(0,1,0));e1/=np.linalg.norm(e1);q=p+n*.24;f=flutua(T,5)*.6
    s.d+=braco(q-e1*.135*1.+(0,.0,0)+f,tuple(e1*.55-n*.65+np.array([0,.45,0])),tuple(-e1*.6+np.array([0,.8,-.2])),(-.46 if e1[0]>0 else .46,2.42,-1.02),1 if e1[0]>0 else -1,.52,.10,.7)+braco(q+e1*.135+n*.05+f,tuple(-e1*.55-n*.65+np.array([0,.45,0])),tuple(e1*.6+np.array([0,.8,-.2])),(.46 if e1[0]>0 else -.46,2.40,-1.02),-1 if e1[0]>0 else 1,.52,.10,.7);s.foco=620;s.dof=.4;return s,c+n*.12
def eixo_t(v,p,n):
    """gira um sólido de torno (eixo y) para apontar em n"""
    n=np.array(n,float);a=np.cross(n,(1,0,0));a/=np.linalg.norm(a);b=np.cross(a,n);M_=np.stack([b,n,a],1);w=np.array(v,np.float32);w[...,:3]=v[...,:3]@M_.T+np.array(p);w[...,3:6]=v[...,3:6]@M_.T;return w
def b4(t,d,T):   # não entra
    q=abs(math.sin(t*9.5));s,_=encaixe(t,d,T,.55*q*q);s.p=dict(bafo=1.8);return s
def b4b(t,d,T):  # cospe
    s=cen(t,d,T,mira((0,-1430,-260,0,0,-3,1350),(0,1.24,.92)),mira((0,-1410,-160,0,0,-1,1400),(0,1.24,.92)));s.ator('jurema',(0,1.36,.92),T,pose='lixa',boca=fal(T,'j04'),ox=.1,oy=.55,fil='#5fd0ff');return s
def b5(t,d,T):   # eu tô de capacete
    s=esp(t,d,T,mira((260,-3560,-1150,0,0,6,1450),(0,3.50,0)),mira((-80,-3600,-900,0,0,-4,1560),(0,3.50,0)),'nave',(-.62,.62,-.45),3.4,trem=.18);s.pl=[terra((-700,-1250,2100),1100,-30,20,18)];b=bo('c05',T,1.);k=6*math.sin(T*15)*b;s.ator('busto',(0,3.6,0)+flutua(T),T,boca=b,grito=.25*b,medo=.25,ox=0,oy=.05,gira=k,yaw=.10*math.sin(T*12)*b,mao_={-1:(-330+40*math.sin(T*16),230),1:(330+40*math.sin(T*16+2),240)});return s
def b6(t,d,T):   # entrou: tranco, faísca, luzes
    u=sm(.0,.16,t);s,c=encaixe(t,d,T,.35+.65*u);h=pul(t,.15,5);s.p=dict(flash=.55*h,cromo=.8*h,verm=0)
    if t>.12: faiscas(s,T,c,int(26*pul(t,.12,2.2))+4,.55);s.l.append((c+(0,.12,-.1),(3.5*h+.6,2.3*h+.4,1.*h+.15),.05,0))
    j=26*h;s.cm=P3(t,d,(60+j*math.sin(t*60),-2920+j*math.cos(t*51),-760-40*h,2,34,6+3*h*math.sin(t*40),900),(-20,-2880,-640,-3,36,-4,1010));return s
def b7(t,d,T):   # já? aqui eu nem senti
    s=cen(t,d,T,mira((380,-1430,-420,0,0,4,1300),(0,1.24,.92)),mira((100,-1405,-180,0,0,-2,1400),(0,1.24,.92)));q=t-(ww('j05','aqui')-cena0(T));s.ator('jurema',(0,1.36,.92),T,pose='cafe',k=sm(.55,.95,t) *(1-sm(-.25,.0,q)) if q<.1 else 0.,boca=fal(T,'j05'),ox=0,oy=.1+.3*(q<0),ab=.55 if q>0 else None,fil='#5fd0ff');return s
# ---------------- 3. as estrelas
def c1(t,d,T):   # olhos dele: o céu apagando
    u=sm(.05,.95,t/d);s=S_(T,P3(t,d,(0,-2900,-1500,12,8,8,820),(0,-2900,-1300,-4,-26,-5,950),e=.8),'nave',nor3((-.6,.5,-.4)),2.6*(1-.75*u)).azul(.5);s.pl=[bur(nor3((-.10+.12*u,.52,1)),.12+.44*u,.86),terra((300,-1450,1900),1250,-30,20,18,ar=1-.7*u)];s.via=2.6;s.est=1.8;s.ex=1.05;luvas(s,T,(0,2.90,-1.45+.2*u),.2);poeira(s,T,(-.10+.12*u,.52,1),.12+.44*u,50,1.2);s.p=dict(flare=0);return s
def c2(t,d,T):   # sussurra no rádio
    u=t/d;s=esp(t,d,T,mira((-420,-3500,-1350,0,0,-5,1450),(0,3.52,0)),mira((60,-3560,-960,0,0,3,1600),(0,3.52,0)),'nave',(-.62,.62,-.45),1.6*(1-.5*u));s.pl=[terra((-700,-1250,2100),1100,-30,20,18,ar=1-.5*u)];quente(s,1.1+.7*u,(.2,.6,-1.));s.ator('busto',(0,3.6,0)+flutua(T),T,boca=bo('c07',T,.6),medo=.85,ox=.12*math.sin(T*3),oy=-.55,pit=.10,quente=.9,treme=.25,fil='#ff9a4a',fill=(.07,.09,.15));return s
def c3(t,d,T):   # uma atrás da outra
    u=t/d;s=esp(t,d,T,mira((1100,500,-3300,0,0,8,900),(0,1.1,0)),mira((-600,200,-4600,0,0,-5,980),(0,1.5,0)),f=1.6,trem=.10);s.pl=[bur(nor3((.02,.34,1)),.46+.10*u,.92)];quente(s,1.9,(.05,.4,1));poeira(s,T,(.02,.34,1),.46+.10*u,120,2.);s.via=1.5;s.est=1.3;s.ator('costas',(0,.0,0)+flutua(T)*4,T,rol=-8+6*math.sin(T*.8),fil='#ffa050',treme=.15);s.d+=cabo([(0,-.1,.1),(-.5,-.6,-.4),(-1.1,-.8,-1.4),(-1.,-1.6,-2.8),(-2.4,-2.4,-5.)],T,.016,90,1.6);return s
def c4(t,d,T):   # isso é talento
    s=cen(t,d,T,mira((-300,-1430,-360,0,0,-4,1320),(0,1.24,.92)),mira((-60,-1400,-130,0,0,3,1420),(0,1.24,.92)));s.ator('jurema',(0,1.36,.92),T,pose='lixa',boca=fal(T,'j07'),ox=.05,oy=.05-.3*sm(.2,.5,t),sorri=.35,gira=-4,fil='#5fd0ff');return s
# ---------------- 4. o demônio (a cena fica longe, em volta de z=700..1000)
def dem(t,d,T,a,b,f=(1.,1.,1.),**k):
    s=S_(T,P3m(t,d,a,b,**k),sol=(-.4,.3,.9),f=0);s.si=0.;s.cap=0.;s.am=(.004,.004,.008);s.via=1.3;s.est=1.2;s.ex=1.15;s.l=[(nor3((-.75,.50,-.30)),tuple(1.35*q for q in f),.08,1),(nor3((.85,-.15,.25)),(1.9,.45,.12),.10,1),(nor3((.2,-.9,-.35)),(.55,.16,.05),.3,1)];s.raio=1.;return s
def d1(t,d,T):   # ele pequeno; o rosto sai do escuro atrás do buraco
    u=t/d;g=sm(.10,.70,u);s=dem(t,d,T,mira((1700,-24200,693600,0,0,5,980),(.3,25.2,698)),mira((-1000,-24000,692400,0,0,-4,1080),(0,25.0,698)),trem=.06+.12*g);s.l=[(p,tuple(np.array(c)*(.04+.96*g)),r,k) for p,c,r,k in s.l];s.raio=g;MA[OLHO].em=6*sm(.05,.16,u);C3.pronto();s.d+=demonio(T,(0,34+2*g,858-46*g),66,-6+8*g,4,7-9*u,.10*g,.75*sm(.05,.2,u)+.15,(-.1,-.35),brilho=1.);s.pl=[buraco(nor3((0,.12,1)),.75,1.,.80,2.)]
    s.ator('costas',(0,24.2,698)+flutua(T)*4,T,treme=.5*g,rol=5*math.sin(T),fil='#ff9a4a',fill=(.10,.10,.14));return s
def d2(t,d,T):   # eu vou te comer
    u=t/d;b=bo('d01',T,1.);s=dem(t,d,T,mira((-11000,-20000,745000,0,0,-7,1000),(0,24,830)),mira((5000,-22000,757000,0,0,4,1080),(0,24,830)),trem=.16+.35*b);MA[OLHO].em=6.5;C3.pronto();s.d+=demonio(T,(0,28,858),62,-5+6*u,2-5*b,3*math.sin(T*2),.10+.50*b,.80,(.05,-.15),brilho=1.);s.l.append(((0,-4,812),(2600*b,620*b,120*b),3.,0));return s
def d3(t,d,T):   # grita com a Central
    b=bo('c09',T,1.);s=esp(t,d,T,mira((260,30,-1200,0,0,9,1420),(0,-.08,0)),mira((-60,20,-860,0,0,-6,1560),(0,-.08,0)),f=2.,trem=.45);quente(s,2.1,(.1,.1,-1));s.pl=[terra((900,-1300,2300),1000,-30,20,18,ar=.6)];s.ator('busto',(0,0,0)+flutua(T)*2,T,boca=.4*b,grito=.75*b,medo=1.,ox=.1*math.sin(T*7),oy=-.1,treme=1.,quente=1.,yaw=.10*math.sin(T*6),mao_={-1:(-360,120+30*math.sin(T*13)),1:(360,130+30*math.sin(T*12+1))},fil='#ff8a3a',fill=(.09,.09,.14));return s
def d4(t,d,T):   # e ele é bonito?
    s=cen(t,d,T,mira((80,-1400,-420,0,0,3,1300),(0,1.24,.92)),mira((0,-1385,-190,0,0,-2,1460),(0,1.24,.92)));u=sm(0,.35,t);s.ator('jurema',(0,1.36,.92-.18*u),T,pose='queixo',boca=fal(T,'j08'),sorri=.55*u,ox=0,oy=0,ab=.98,gira=7*u,yaw=.05,fil='#5fd0ff');return s
def d5(t,d,T):   # oito chifres
    u=t/d;s=dem(t,d,T,mira((-60000,-60000,752000,0,0,-10,900),(-20,90,858)),mira((44000,-120000,740000,0,0,10,1000),(10,100,858)),trem=.10);MA[OLHO].em=6;C3.pronto();s.d+=demonio(T,(0,28,858),62,6-10*u,-6,0,.18+.10*math.sin(T*6),.8,(0,-.5),brilho=1.);return s
def d6(t,d,T):   # meu ex tinha mais
    s=cen(t,d,T,mira((0,-1400,-210,0,0,0,1400),(0,1.27,.92)),mira((0,-1390,-20,0,0,0,1480),(0,1.27,.92)),mao=.4);q=t-(fv('j09')-cena0(T));s.ator('jurema',(0,1.36,.92),T,pose='cafe',k=sm(-.05,.22,q),boca=fal(T,'j09'),ox=0,oy=0,ab=.45,fil='#5fd0ff');return s
# ---------------- 5. a fuga
def maoz(s,T,p,di,cima,esc,lado,fe,ab=1.): s.d+=mao_dem(T,p,nor3(di),nor3(cima),esc,lado,fe,ab,.3);s.raio=1.
def e1(t,d,T):   # dispara para a nave com a mão atrás
    u=t/d;s=esp(t,d,T,mira((2400,-3300,-3900,0,0,8,1000),(1.4,3.6,0)),mira((500,-3800,-4700,0,0,-6,1060),(-.3,3.6,0)),'vazio',(-.5,.5,-.7),3.2,trem=.35);quente(s,1.8,(1,.1,.2));s.pl=[terra((-1200,-1300,2100),1100,-30,20,18),bur(nor3((.62,.30,1)),.42)];x=1.0-1.9*u;p=np.array([x,3.6+.06*math.sin(T*5),0]);s.ator('astro',p,T,rol=-62+5*math.sin(T*4),me=(-150,-720+20*math.sin(T*9)),md=(170,-700+20*math.sin(T*8)),boca=.5*bo('c11',T),grito=.6*bo('c11',T),medo=1.,ox=-.2,treme=.5,fil='#ff9a4a',pe=[(q,(q*84,240),(q*100+30*math.sin(T*8+q*1.6),560),(q*96+60*math.sin(T*8+q*1.6-.7),880)) for q in(-1,1)])
    maoz(s,T,(x+13.5-3.2*u,3.0,6.5-2.*u),(-1.,.06,-.28),(.1,.5,-1.),26,1,.18+.10*math.sin(T*4));r=random.Random(2)
    for i in range(24): y,z=r.uniform(.2,7),r.uniform(-1.5,5);xx=4.5-((r.random()+T*2.1)%1)*9;s.d.append((tubo3([(xx,y,z),(xx+.7,y+.02,z)],.0045,ESTB,4)[0],ESTB))
    return s
def e2(t,d,T):   # a traseira da nave: a escotilha apertada
    u=sm(0,1.,t/d);s=S_(T,P3(t,d,(1800,-900,16800,170,-2,12,820),(300,-200,10600,178,0,-6,960),trem=.40),'nave',nor3((.4,.5,.75)),3.2).azul(.6);s.pl=[terra((-900,-1500,-2100),1250,60,25,30)];s.p=dict(verm=.4,bafo=1.8);esc_(s,T,.55);p=np.array([.25,.2,12.])
    return s
def esc_(s,T,ab):
    """escotilha de trás: aro, luz de dentro e porta redonda abrindo"""
    c=np.array([0,0,7.66]);L=lambda v,m:s.d.append((v,m));L(roda(lat([(0,1.06),(.10,1.06),(.14,.98),(.14,.88),(.0,.86)],44),0,1.,c,pit=90),PL2);L(roda(lat([(.02,.86),(.021,.0)],40),0,1.,c,pit=90),BRA if ab>.05 else ESC);a=ab*2.0;h=c+np.array([1.0,0,.16]);v=roda(lat([(0,.90),(.10,.90),(.14,.78),(.16,.0)],40),0,1.,(-1.0,0,0),pit=90);L(roda(v,-math.degrees(a),1.,h),PLA);[L(roda(ESF,0,.05,c+(1.02*math.cos(q),1.02*math.sin(q),.16)),LVM if math.sin(T*9+q)>0 else ESC) for q in np.linspace(0,6.283,13)[:-1]];s.l.append((c+(0,0,1.4),(3.,3.3,3.6),.2,0))
def e3(t,d,T):   # ele vem para a câmera; a mão fecha atrás
    u=t/d;s=esp(t,d,T,mira((500,-300,-3000,0,0,8,1050),(0,.15,.5)),mira((-250,-150,-2500,0,0,-7,1000),(0,.15,.5)),f=2.8,trem=.5);s.sol=nor3((-.6,.5,-.6));quente(s,2.,(.2,.1,1));s.pl=[bur(nor3((.0,.16,1)),.52)];s.ator('astro',(0,-.15,.7-.8*u),T,rol=6*math.sin(T*3),me=(-370+20*math.sin(T*9),-560),md=(380+20*math.sin(T*8),-540),boca=.5*bo('c12',T),grito=.6*bo('c12',T),medo=.9,treme=.7,quente=0.,fil='#ff8a3a');maoz(s,T,(6.5-1.5*u,-6.5+1.*u,17.-7.5*u),(-.42,.62,-.62),(-.3,-.5,-.8),25,1,.08+.42*sm(.35,1,u));r=random.Random(6)
    for i in range(30): a=r.uniform(0,6.28);w=r.uniform(1.4,4.);z=16-((r.random()+T*1.7)%1)*18;s.d.append((tubo3([(w*math.cos(a),w*math.sin(a),z),(w*math.cos(a),w*math.sin(a),z+.9)],.0045,ESTB,4)[0],ESTB))
    return s
def e3b(t,d,T):   # olhos dele: a escotilha chega
    u=(t/d)**1.5;s=S_(T,P3(t,d,(700,-500,15500,176,0,14,860),(0,0,8300,180,0,-4,1000),e=1.7,trem=.55),'nave',nor3((.4,.5,.75)),3.2).azul(.6);s.pl=[terra((-900,-1500,-2100),1250,60,25,30)];s.p=dict(verm=.7,bafo=2.,fade=0,flash=.9*sm(d-.10,d,t));esc_(s,T,1.);z=15.5-7.2*(t/d)**1.7;o=np.array([0.,.2*(1-t/d),z]);w=.05*math.sin(T*13)
    for q in(-1,1): s.d+=braco(o+(q*(.17+w*q),-.12+w,-.55),(-q*.15,.35,-.9),(q*.3,.9,.25),o+(q*.36,-.60,-.02),1 if q>0 else -1,.10,1.,.15)
    return s
def den(t,d,T,a,b,l=1.,verm=0.,**k):
    s=S_(T,P3m(t,d,a,b,**k),'dentro',(0,1,0),0);s.si=0.;s.disco=0.;s.cap=0.;s.via=1.;s.est=1.;s.am=(.03*l+.006,.036*l+.006,.045*l+.010);s.l=[((0,2.0,-.6),(2.6*l,2.9*l,3.2*l),.12,0),((.3,1.95,1.7),(1.5*l+.05,1.7*l+.05,1.9*l+.08),.12,0)]
    if verm: s.l.append(((-.6,1.9,.6),(2.2*verm,.18*verm,.08*verm),.08,0))
    MA[BRA].em=4*l;C3.pronto();s.fill=(.10*l+.02,.11*l+.02,.13*l+.035);s.ex=1.1;return s
def e4(t,d,T):   # todo dentro
    h=pul(t,.04,5);s=den(t,d,T,mira((420,-1420,-1200,0,0,8,820),(0,1.15,.9)),mira((-260,-1300,-1700,0,0,-5,900),(0,1.15,.9)),1.,.0,trem=.5*h);s.pl=[terra((2500,-700,2500),900,0,0,0)];p=np.array([.02,1.02+.05*math.sin(T*1.7),.95-.25*sm(0,.5,t)]);s.ator('astro',p,T,esc=.92,rol=-10+12*sm(0,.8,t),boca=fal(T,'c13',g=.6),medo=.35,sorri=.3*sm(.6,1.1,t),oy=.05,me=(-400,-120+60*math.sin(T*3)),md=(400,40+50*math.sin(T*3)));s.p=dict(flash=.5*h,cromo=.5*h);return s
# ---------------- 6. na janela
def _fora(s,T,ab,brilho=1.,dx=0.,olho=(0,0),e=4.2): MA[OLHO].em=5*brilho*max(0,min(1,ab*3));C3.pronto();s.d+=demonio(T,(-.262*e+dx,1.27-.16*e,3.75+.50*e),e,0,0,0,0,ab,olho,brilho=1. if brilho>.4 else 0.);return s
def pisq(T): return 1. if math.sin(T*23)+math.sin(T*14.3)>-.7 else .25
def f1(t,d,T):   # silêncio; atrás dele o olho abre
    u=t/d;l=.42*pisq(T) if u<.7 else .16;s=den(t,d,T,mira((-330,-1500,250,0,0,-3,1150),(-.02,1.32,1.9)),mira((60,-1460,560,0,0,2,1250),(-.02,1.32,1.9)),l,.0);s.dof=.0;k=sm(.45,.62,u);_fora(s,T,.85*k,k,.0,(0,0));s.l.append(((0,1.25,2.7),(3.2*k,1.0*k,.18*k),.2,0));s.pl=[];s.ator('busto',(-.20,1.43,1.75)+flutua(T)*.5,T,esc=.72,boca=bo('n5',T,.25),medo=.7,ox=.45*math.sin(T*2.1),oy=0,yaw=.08*math.sin(T*2.1),treme=.3,fill=(.09,.11,.16),fil='#7fd0ff');s.p=dict(luz=1.);return s
def f2(t,d,T):   # o olho enche a janela
    u=t/d;s=den(t,d,T,(0,-1260,1300,3,0,7,900),(0,-1255,1880,0,0,-3,1000),.07,.25+.25*math.sin(T*6)**2,trem=.08);q=sm(.0,.3,u);_fora(s,T,.9,1.,0.,(.35*math.sin(T*3.1)*(1-q),-.1));s.l.append(((0,1.25,2.7),(3.6,1.1,.2),.2,0));return s
def s1(t,d,T):   # o susto: a boca engole a nave
    u=min(1,t/.16);v=sm(.55,d,t);z=170-92*u-74*v;s=_esc(t,d,T,700,700,820,900,.9*(1-.4*v),7);j=min(1,t*7)*(.80+.08*math.sin(t*41))+.25*v;MA[OLHO].em=6;C3.pronto();e=62.
    s.d+=demonio(T,(1.5*math.sin(t*47),24-6+9*u+24*v,700+z+e*.4),e,5*math.sin(t*33),-6+8*u,8*math.sin(t*27),j,.95,(0,-.2));s.raio=1.25
    for q in(-1,1): s.d+=mao_dem(T,(q*(86-12*u-8*v),24+4*u+8*v,700+160-62*u),nor3((-q*.42,.60,-.68)),nor3((q*.55,.45,.70)),300,q,.10+.55*sm(.1,1.,t)+.1*math.sin(t*22),1.,.4)
    s.l=[(nor3((-.55,.45,-.75)),(1.9,2.0,2.3),.05,1),((0,24-52,700+z-34),(2600,620,120),3.,0),(nor3((.8,-.1,.3)),(2.6,.55,.12),.05,1)];s.am=(.03,.025,.03);s.pl=[];s.ex=.95;s.cap=0.
    k=sm(.0,.5,t);s.p=dict(cromo=.7*(1-.5*v),flash=.75*pul(t,0,16),fade=sm(d-.16,d-.01,t));return s
def g1(t,d,T):   # de dentro da boca: os dentes fecham sobre o céu, só o rosto dele aceso
    u=t/d;s=S_(T,P3(t,d,(0,0,0,0,0,-5,800),(0,0,-120,0,-2,4,860),trem=.04),sol=(-.4,.3,.9),f=0);s.cap=1.;s.si=0.;s.am=(.004,.002,.002);s.via=1.2;s.est=1.2;q=sm(.0,.92,u);s.pl=[terra((500,-300,2400),900,-30,20,18,ar=.9)];r=6.*(1-.82*q)+.55;rr=random.Random(4)
    for i in range(26):
        a=i/26*6.283+.1;L_=2.6+1.4*rr.random();c,n=math.cos(a),math.sin(a);R0=r+L_*.9;w=.62+.25*rr.random();s.d.append(tubo3(suave([(R0*c*.62,R0*n,14.+.4*rr.random()),((r+L_*.45)*c*.62,(r+L_*.45)*n,13.4),(r*c*.62,r*n,13.9)],10),np.linspace(1,0.02,10)**.7*w,DEN,9,2.))
    for i in range(40): a=i/40*6.283;s.d.append((roda(ESF,0,(1.7,1.7,1.4),((r+3.9)*math.cos(a)*.62,(r+3.9)*math.sin(a),14.6)),PELE_))
    k=.55+.45*math.sin(T*2.4);s.raio=.6;s.l=[((0,-5,8),(60*k,14*k,3),1.5,0),((0,2,2.),(4.,5.,7.),.5,0)];s.p=dict(verm=.5*k,rosto=visor(T,bo('c14',T,.5),.95,.75,.12*math.sin(T*5),-.05,vm=.7),bafo=1.8,fade=max(1-sm(0,.35,t),sm(d-.10,d,t)));return s
CENAS=[(0,a1),(v0('j01',-.10),a2),(ww('c02','cada'),a3),(v0('n1',-.16),b1),(ww('n1','eu'),b1b),(ww('n1','segurando'),b2),(v0('j03',-.08),b3),(v0('c04',-.08),b4),(v0('j04',-.06),b4b),(v0('c05',-.06),b5),(v0('c06',-.34),b6),(v0('j05',-.20),b7),(v0('n2',-.22),c1),(v0('c07',-.14),c2),(v0('j06',-.08),c3),(v0('j07',-.10),c4),(v0('n3',-.42),d1),(v0('d01',-.20),d2),(v0('c09',-.10),d3),(v0('j08',-.08),d4),(v0('c10',-.08),d5),(v0('j09',-.12),d6),(v0('c11',-.18),e1),(v0('j10',-.06),e2),(v0('c12',-.05),e3),(v0('n4',-.06),e3b),(v0('c13',-.48),e4),(v0('n5',-.24),f1),(v0('d02',-.45),f2),(SUS,s1),(SUS+1.2,g1)]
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
