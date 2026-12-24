"""filme.py k n | q t1 t2 ... | c cena... — O Exu veio cobrar (v2)"""
import sys;_a=sys.argv;sys.argv=_a[:1];sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/p6')
from corpo import *
from boneco import mls
from roteiro import *
import subprocess;sys.argv=_a
cv2.setNumThreads(1)
# ---------------------------------------------------------------- boca segue o volume da voz
def _env():
    p=B_+'/p6/fala.npz'
    if os.path.exists(p): return dict(np.load(p))
    d={}
    for n,_,_ in VOZ:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{B_}/p6/v/{n}.mp3','-f','f32le','-ac','1','-ar','24000','-'],capture_output=True).stdout,np.float32);k=len(x)//1000;e=np.sqrt((x[:k*1000].reshape(-1,1000)**2).mean(1));e=np.convolve(e,[.25,.5,.25],'same');d[n]=np.clip(e/np.percentile(e,92),0,1.1)
    np.savez(p,**d);return d
ENV=_env()
def boca(q,T):
    for n,w,a in VOZ:
        if w in q:
            i=(T-a)*24
            if 0<=i<len(ENV[n])-1: j=int(i);return float(ENV[n][j]*(1-i+j)+ENV[n][j+1]*(i-j))
    return 0.
def pis(t,*q): return max([bump(x,.07,t) for x in q]+[0])
# ---------------------------------------------------------------- luz de cinema sobre o desenho em movimento
def luz(p,m,quente=(W*.1,H*1.05,1300,(70,150,255),.75),frio=(.62,.50,.50),rim=((70,90,255),.95,(-26,-14)),som=.55):
    sz=(W//4,H//4);P=cv2.resize(m,sz,interpolation=cv2.INTER_AREA);t=p.mean(2,keepdims=True)/255;g=np.array(frio,np.float32)*p;qx,qy,qr,qc,qk=quente;d=np.exp(-(((GX-qx)**2+(GY-qy)**2)/qr**2))[...,None]*qk;qc=np.array(qc,np.float32);g=g+p*d*qc/190+d*qc*.16*np.clip(t*2,0,1)
    fo=np.clip((cv2.resize(cv2.GaussianBlur(P,(0,0),11),(W,H))-.5)*2,0,1)[...,None];g=g*(som+(1-som)*fo);rc,rk,(rx,ry)=rim;r=np.clip(m-cv2.warpAffine(m,np.float32([[1,0,rx],[0,1,ry]]),(W,H),borderMode=cv2.BORDER_REPLICATE),0,1);r2=cv2.resize(cv2.GaussianBlur(cv2.resize(r,sz,interpolation=cv2.INTER_AREA),(0,0),8),(W,H))*m;r1=cv2.GaussianBlur(r,(0,0),3)*m
    return g+((r1*.9+r2)*rk)[...,None]*np.array(rc,np.float32)*(.30+t)
def junta(o,p,m,foco=0.,k=1.,**l):
    g=luz(p,m,**l)
    if foco: g=borra(g*m[...,None],foco);a=borra(m,foco)[...,None]*k;return o*(1-a)+g*k
    a=m[...,None]*k;return o*(1-a)+g*a
# presets
NOITE=dict(quente=(W*.1,H*1.05,1200,(70,150,255),.52),frio=(.62,.50,.50),rim=((70,90,255),.95,(-20,-12)),som=.55)
VERM=dict(quente=(W*.5,H*1.1,1100,(60,110,255),.55),frio=(.55,.42,.44),rim=((60,70,255),1.1,(-22,-10)),som=.45)
FRIA=dict(quente=(W*.15,H*.35,900,(255,220,170),.45),frio=(.66,.52,.46),rim=((255,215,160),.8,(-20,-8)),som=.5)
LAMP=dict(quente=(W*.5,H*.05,1100,(110,185,255),.42),frio=(.60,.58,.62),rim=((120,190,255),.6,(-14,-14)),som=.55)
OURO=dict(quente=(0,H*.25,1000,(110,185,255),.34),frio=(.74,.70,.74),rim=((130,210,255),.8,(-20,-12)),som=.6)
ESC=dict(quente=(W*.95,H*.6,800,(70,120,255),.35),frio=(.60,.42,.36),rim=((255,170,110),.8,(20,-10)),som=.38)
CHUVA=dict(quente=(W*.5,H*.35,900,(100,170,255),.40),frio=(.70,.52,.44),rim=((255,190,140),.8,(-18,-14)),som=.45)
def fecho(o,n,x,y,e,rot=0,cy=.42,foco=0.,l=NOITE,k=1.,**q):
    """rosto animado, plano fechado"""
    i,a=rosto(n,**q);h,w=a.shape;c,s=math.cos(rot)*e,math.sin(rot)*e;cx=F[n].get('cx',.5);M=np.float32([[c,-s,x-c*cx*w+s*cy*h],[s,c,y-s*cx*w-c*cy*h]]);f=cv2.INTER_AREA if e<.6 else cv2.INTER_LINEAR
    if e<.6: i=cv2.GaussianBlur(i,(0,0),.42/e);
    return junta(o,cv2.warpAffine(i,M,(W,H),flags=f,borderMode=cv2.BORDER_REPLICATE),np.clip(cv2.warpAffine(a,M,(W,H),flags=f,borderMode=cv2.BORDER_CONSTANT),0,1),foco,k,**l)
_B={}
def bon(n):
    if n not in _B: _B[n]=dict(homem=homem,rico=rico,exu=exu)[n]()
    return _B[n]
def corpo(o,b,x,y,e,giro=0,l=NOITE,foco=0.,k=1.,sombra=.6):
    p,m=b.desenha(W,H,x,y,e,giro)
    if sombra: s=np.zeros((H//4,W//4),np.uint8);cv2.ellipse(s,(int(x/4),int((y-6*e)/4)),(int(230*e/4),max(2,int(36*e/4))),0,0,360,255,-1);s=cv2.resize(cv2.GaussianBlur(s,(0,0),3.5*e+.5),(W,H)).astype(np.float32)/255*sombra*k;o=o*(1-s[...,None])
    return junta(o,p,m,foco,k,**l)
@lru_cache(None)
def fig(n,sem=((10,10),(750,10)),tol=12,fundo=False):
    if fundo: im=cv2.imread(A6+n+'.png');x=A6+'x_'+n+'.png';h=cv2.imread(x) if os.path.exists(x) else cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);i,a=h.astype(np.float32),np.ones(h.shape[:2],np.float32)
    else: i,a=carrega(n,list(sem),tol)
    return Parte(i,a,passo=48),i.shape
def boneca(o,n,x,y,e,pq,rot=0,c=(.5,.5),l=LAMP,foco=0.,k=1.,**q):
    """desenho inteiro com pontos que se mexem: pq=[(px,py,dx,dy)] em pixels do desenho 768"""
    p,sh=fig(n,**q);A=np.array(pq,float)*2;V=mls(p.V,A[:,:2],A[:,:2]+A[:,2:]);R=np.array([[math.cos(rot),-math.sin(rot)],[math.sin(rot),math.cos(rot)]])*e;P=(V-np.array([c[0]*sh[1],c[1]*sh[0]]))@R.T+np.array([x,y]);im0=p.im
    if e<.55: p.im=cv2.GaussianBlur(im0,(0,0),.42/e)
    r=p.pinta(P,W,H);p.im=im0;m=r[...,3]/255;return junta(o,r[...,:3]/np.maximum(m,1e-3)[...,None],m,foco,k,**l) if l else o*(1-m[...,None]*k)+r[...,:3]*k
def ar(n,w=1536): return _ar(n,w) if os.path.exists(A6+n+'.png') or os.path.exists(B_+'/p3/a/x_'+n+'.png') else _ar('corredor_1',w)
@lru_cache(None)
def _ar(n,w):
    p=A6+'x_'+n+'.png' if os.path.exists(A6+'x_'+n+'.png') else A6+n+'.png'
    if not os.path.exists(p): p=B_+'/p3/a/x_'+n+'.png'
    return arte(p,w)
CRUZ=dict(vp=(.5,.52),fundo=(.16,.20,.05))
def cruz(d,t,foco=0.,zoom=1.10,desl=(0,0),rot=0.,k=.5): b=avanca(ar('cruz_2'),d,foco=foco,zoom=zoom,desl=desl,rot=rot,**CRUZ);b=raio(b,t,(110,120,255),k);return nevoa(b,t,(100,75,90),.5,.42,1.02)
def tom(o,c,k=1.): return o*(1-k)+o*np.array(c,np.float32)*k
def esc(o,k): return o*(1-k)+np.array([16,9,9],np.float32)*k
def flash(o,k,c=(255,250,245)): return o+(np.array(c,np.float32)-o)*np.clip(k,0,1)
def _fbm():
    R=np.random.RandomState(12);a=np.zeros((512,512),np.float32)
    for k,s_ in((1.,34),(.6,16),(.35,7),(.2,3)): n=cv2.GaussianBlur(np.tile(R.rand(512,512).astype(np.float32),(3,3)),(0,0),s_)[512:1024,512:1024];a+=k*(n-n.mean())/n.std()
    a=(a-a.min())/(a.max()-a.min());return np.tile(a,(2,1))
_FB=_fbm()
def plano(n,x,y,e,rot=0,foco=0.):
    i=ar(n);h,w=i.shape[:2];c,s=math.cos(rot)*e,math.sin(rot)*e;return borra(cv2.warpAffine(i,np.float32([[c,-s,W/2-c*x*w+s*y*h],[s,c,H/2-s*x*w-c*y*h]]),(W,H),flags=cv2.INTER_AREA if e<.8 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT),foco)
def relamp(T,t0): q=T-t0;return 0 if q<0 else (math.exp(-q*14)+.8*math.exp(-abs(q-.17)*22))
def fuma(o,t,x,y,k=.8,r=1.,cor=(170,160,175),n=34):
    """fumaça grossa que rola e abre (camadas suaves)"""
    m=np.zeros((H//8,W//8),np.float32)
    for j in range(n):
        u=(t*.16+j/n)%1;s=j*2.399;X=(x+W*(.30*u*math.sin(s)+.05*math.sin(t*.8+s)))/8;Y=(y-H*.42*u+W*.10*math.cos(s))/8;R_=(26+70*u)*r/2.4;a=math.sin(math.pi*u)**.8*.30;x0,x1,y0,y1=max(0,int(X-2*R_)),min(W//8,int(X+2*R_)+1),max(0,int(Y-2*R_)),min(H//8,int(Y+2*R_)+1)
        if x1>x0 and y1>y0: yy,xx=np.mgrid[y0:y1,x0:x1];m[y0:y1,x0:x1]+=np.exp(-((xx-X)**2+(yy-Y)**2)/(R_*.8)**2)*a*(.7+.3*math.sin(s*3+t))
    h8,w8=m.shape;q=np.roll(_FB,-int(t*26),0)[:h8*2,:w8*2]*.55+np.roll(np.roll(_FB[::-1],int(t*17),0),int(t*6),1)[:h8*2,:w8*2]*.45;q=np.clip((q-.36)*3.4,0,1);m=np.clip(cv2.resize(m,(w8*2,h8*2),interpolation=cv2.INTER_CUBIC),0,1.3);m=np.clip(cv2.resize(m*(.12+.88*q),(W,H),interpolation=cv2.INTER_CUBIC),0,.92)*k;return o*(1-m[...,None])+np.array(cor,np.float32)*.82*m[...,None]
from motor import _N
import importlib.util as _iu
def _pega(nomes):     # reaproveita vela, dinheiro e brasa do filme anterior
    src=open(B_+'/p3/exu.py').read();g=dict(globals());g['vela']=vela
    import re
    for n in nomes:
        i=src.index('\ndef '+n+'(')+1;j=re.search(r'\n(?=[^\s#])',src[i:]);exec(src[i:i+j.start()],g)
    return [g[n] for n in nomes],g
def vela(T,k=.05,s=0): return 1+k*(math.sin(T*11+s)*.5+math.sin(T*17.3+s*2)*.3+math.sin(T*5.1+s)*.5)
HL=[1.];_B2=np.random.RandomState(4).rand(260,7)
(velinha,notas,brasas),_g=_pega(['velinha','notas','brasas']);_g['HL']=HL;_g['_B']=_B2;_g['halo']=halo
CV=[(38,34,186),(30,28,34),(210,222,232)]
def confete(o,t,k=1.,n=90):
    u=np.clip(o,0,255).astype(np.uint8).copy();G=np.random.RandomState(8).rand(n,6)
    for a,b,v,z,s,c in G: z=.5+z;y=((b+t*(.10+.12*v)*z)%1.1-.05)*H;x=(a+.02*math.sin(t*2+s*9))*W;g=t*(3+4*s)+s*9;L=11*z;w=max(.15,abs(math.cos(g*1.7)))*8*z;d=np.array([math.cos(g*.6),math.sin(g*.6)]);e=np.array([-d[1],d[0]]);p=np.array([x,y]);cv2.fillPoly(u,[np.round(np.array([p+d*L+e*w,p+d*L-e*w,p-d*L-e*w,p-d*L+e*w])*16).astype(np.int32)],[(70,190,240),(200,90,190),(235,235,240),(80,80,230)][int(c*4)],cv2.LINE_AA,4)
    return u.astype(np.float32)*k+o*(1-k)
def trovao_(T,*q): return max([relamp(T,a) for a in q]+[0])
# ================================================================ 1. abertura
def a_macaneta(t,D,T):
    k=max(bump(.30,.05,t),bump(.70,.05,t),bump(1.10,.06,t));e=S(0,D,t);g=S(1.35,1.6,t)*.55*math.sin((t-1.35)*13)*(1-.3*t)
    b=avanca(ar('c_macaneta'),.05+.35*e,vp=(.5,.5),fundo=(.3,.3,.3),zoom=1.12+.02*k,desl=(14*k,10*k));y=_giro(b,g);b=tom(y,(.95,.78,.72));b=halo(b,W*.5,H*1.0,700,.22*vela(T,.2),(60,110,255));b=poeira(b,t*(1+2*k),(120,170,230),.6+.8*k,40);return b*(1-.35*k)
MAC=[W*.5,H*.5,200]
def _giro(b,g):
    if abs(g)<.004: return b
    x,y,r=MAC;d=np.hypot(GX-x,GY-y);q=np.clip((r*1.25-d)/(r*.35),0,1)*g;c,s=np.cos(q),np.sin(q);return cv2.remap(b,(x+(GX-x)*c+(GY-y)*s).astype(np.float32),(y-(GX-x)*s+(GY-y)*c).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def a_segura(t,D,T):
    b=bon('rico');k=bump(.35,.06,t)+bump(.85,.07,t);tr=math.sin(t*47)*2.2+math.sin(t*61)*1.6;b.cara(n='medo_1',medo=.4+.3*k,yaw=.7*math.sin(t*3),pisca=pis(t,.62));b.anda([('Idle_Shield_Loop',t*1.3,.35),('Idle_Loop',t*1.6,.65)],0,cab=.05*math.sin(t*5)+.05*k)
    n=b.D['neck'];b.leva('R',(n[0]-255,n[1]+215),1,dob=-1,mao=2.2);b.leva('L',(n[0]+255,n[1]+200),1,dob=1,mao=.9);o=avanca(ar('corredor_1'),.75+.12*t,vp=(.5,.56),fundo=(.17,.14,.18),desl=(10*k,8*k),zoom=1.25,rot=.03);o=tom(o,(.62,.36,.30));o=corpo(o,b,W*.5+tr+16*k,H*1.10,1.18+.05*t,l=ESC);return nevoa(o,t,(70,40,40),.4,.6,1.05)
def a_medo(t,D,T):
    o=esc(avanca(ar('corredor_1'),.2,vp=(.5,.56),foco=5.,zoom=1.3),.72);tr=2.6*math.sin(t*52);return fecho(o,'medo_1',W*.5+tr,H*.50,1.18+.16*t,.02,.30,l=ESC,t=T,medo=.35+.25*S(0,.5,t),yaw=1.*math.sin(t*5-.6),pisca=pis(t,.58))
def a_exu(t,D,T):
    f=trovao_(t,.0,.9);o=esc(cruz(.3,T,3.,1.5),.55-.4*f);l=dict(VERM);l['frio']=tuple(v*(1+1.1*f) for v in(.50,.36,.36));o=fecho(o,'exu_1' if 0 else 'exu',W*.5,H*.50,1.12+.20*S(0,D,t),-.02,.44,l=l,t=T,fala=.75*boca('E',T),yaw=.25,pit=.15);o=fuma(o,T,W*.2,H*1.02,.55);return brasas(o,T,.55,90)
# ================================================================ "ele ficou rico numa noite só"
def _festa(o,t,T,k=1.):
    a=T*1.7;c=[(255,120,190),(90,190,255),(200,90,255)];
    for j in range(3): o=raios(o,T*2+j*2,c[j],.40*k,(.2+.3*j+.1*math.sin(a+j),-.12),1.57+.35*math.sin(a*.9+j*2),.12,2)
    return o
def a_rico(t,D,T):
    b=bon('rico');b.cara(n='rico',fala=.35+.25*math.sin(t*6),pisca=pis(t,1.1),yaw=.6*math.sin(t*4));b.anda([('Dance_Loop',t*1.15,1)],.25*math.sin(t*2),cab=.10*math.sin(t*7.2));n=b.D['neck'];u=math.sin(t*7.2);b.leva('R',(n[0]-235-20*u,n[1]-190-50*u),1,dob=-1,mao=-1.9+.3*u);b.leva('L',(n[0]+235-20*u,n[1]-190+50*u),1,dob=1,mao=-1.2+.3*u)
    o=avanca(ar('c_boate'),.10+.10*t,vp=(.5,.55),fundo=(.2,.2,.2),foco=2.,zoom=1.12,rot=.05-.05*t);o=_festa(o,t,T);o=corpo(o,b,W*.5,H*1.02,1.0+.10*t,.03*u,l=OURO);return notas(o,t*.9,34)
def a_mao(t,D,T,ver=1.):
    k=S(.0,.32,t);h=bump(.75,.10,t)-bump(.95,.10,t)+.7*bump(1.15,.1,t);o=esc(cruz(.4,T,6.,1.5),.35);f=trovao_(t,.36);o=boneca(o,'maos_1',W*.5,H*.50+26*h,(1.02+.10*S(0,D,t)),[(512,512,0,0),(80,512,-60*(1-k),0),(940,512,60*(1-k),0),(512,200,0,0),(512,850,0,0)],rot=.10-.05*t,c=(.5,.5),l=VERM,sem=((10,10),(1010,10),(10,1010),(1010,1010)),tol=12);o=halo(o,W*.5,H*.5,500,.35*f+.12,(60,90,255));o=fuma(o,T,W*.5,H*.95,.55);return flash(brasas(o,T,.8,130),.55*f,(120,130,255))
def a_olho(t,D,T):
    k=S(.55,.85,t);e=1.25+.22*S(0,D,t);o=fig('olho_1',fundo=True)[0].im[...,:3];h,w=o.shape[:2];tr=2*math.sin(t*50);M=np.float32([[e*1.0,0,W/2+tr-e*w/2],[0,e*1.0,H/2-e*h/2]]);o=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);o=tom(o,(.72,.55,.50));return halo(o,W*.9,H*.1,900,.25,(60,80,255))
# ================================================================ 2. a vida antes
def _homem(t,**k): b=bon('homem');b.cara(**k);return b
def b_cozinha(t,D,T):
    b=_homem(t,pisca=max(.25,pis(t,.9,2.4)),yaw=-.5+.4*math.sin(t*1.2),pit=.4);p=1-S(1.7,2.2,t);b.anda([('Walk_Loop',t*.72,p+.001),('Idle_Loop',t,1-p)],-.35,cab=.10+.05*math.sin(t*4));n=b.D['neck'];b.leva('R',(n[0]-190,n[1]+230),.75*S(1.9,2.5,t),mao=2.6)
    o=avanca(ar('c_cozinha'),.04+.12*t,vp=(.5,.5),fundo=(.2,.2,.2),zoom=1.08);o=halo(o,W*.18,H*.45,620,.20*vela(T,.10),(255,215,160));o=corpo(o,b,W*(.70-.10*S(0,2.2,t)),H*(.93+.03*S(0,2.2,t)),.80+.06*t,.015*math.sin(t*4.5),l=FRIA);return poeira(o,t,(200,200,190),.4,26)
def b_rosto(t,D,T):
    o=avanca(ar('c_cozinha'),.35,vp=(.5,.5),foco=6.,zoom=1.35);o=tom(o,(.7,.62,.6));return poeira(fecho(o,'homem',W*.5-20*t,H*.50,.80+.04*t,.02+.02*math.sin(t),.40,l=FRIA,t=T,yaw=-.7+.6*S(.6,1.6,t),pit=.5-.3*S(.6,1.4,t),pisca=max(pis(t,.5,1.9),.12)),t,(200,200,190),.5,26)
def b_punho(t,D,T):
    q=[.16,.44,.72,1.0];k=max([bump(a,.05,t) for a in q]);r=max([S(a-.16,a-.06,t)*(1-S(a-.05,a,t)) for a in q]);o=fig('punho_1',fundo=True)[0].im[...,:3];h,w=o.shape[:2];e=1.02+.06*t-.05*r+.015*k;M=np.float32([[e,0,W/2-e*w*.5+18*r-7*k],[0,e,H/2-e*h*.5-16*r+6*k]]);o=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);o=tom(o,(.72,.62,.62));return poeira(halo(o,0,0,1100,.22,(120,170,255)),t*3,(160,190,220),.4+k,40)
def b_olha(t,D,T):
    k=max(bump(.12,.07,t),bump(.42,.07,t));o=avanca(ar('c_cozinha'),.35,vp=(.5,.5),foco=6.,zoom=1.35,desl=(12*k,0));o=tom(o,(.6,.5,.48));return fecho(o,'homem',W*.5+3*math.sin(t*40),H*.51+10*k,.82+.08*t,-.03,.40,l=FRIA,t=T,medo=.75*S(0,.15,t),yaw=1.1*S(.15,.45,t),pisca=pis(t,1.05))
def c_esposa(t,D,T):
    s=max(0,math.sin(t*5.2))**2;o=avanca(ar('casa_1'),.25+.05*t,vp=(.55,.45),fundo=(.25,.2,.2),foco=5.,zoom=1.3);o=tom(o,(.72,.55,.5));o=boneca(o,'esposa_1',W*.5,H*.56,.88+.04*t,[(384,300,4*math.sin(t*1.5),8+6*s),(384,120,7*math.sin(t*1.5),12+8*s),(150,800,0,-9*s),(620,800,0,-9*s),(384,1250,0,0)],rot=.02,l=LAMP);return poeira(chuva_v(o,t),t,(150,190,230),.4,24)
def chuva_v(o,t): return o
def c_filha(t,D,T):
    o=avanca(ar('quarto_1'),.2+.06*t,vp=(.5,.55),fundo=(.21,.24,.3),foco=4.,zoom=1.25);o=tom(o,(.8,.62,.58));w=S(.8,1.5,t);o=boneca(o,'filha_1',W*.52,H*.56,.86+.045*t,[(400,250,8*math.sin(t*1.1)-6*w,6*w),(400,90,12*math.sin(t*1.1)-10*w,10*w),(130,560,0,-4*math.sin(t*2)),(560,560,0,-4*math.sin(t*2)),(400,1300,0,0),(400,520,0,-3*math.sin(t*2))],l=LAMP);return poeira(o,t,(150,190,230),.5,30)
# ================================================================ 3. bêbado na encruzilhada
def d_bebe(t,D,T):
    g=math.sin(t*9)*.5+.5;o=cruz(.25+.05*t,T,4.,1.35);o=boneca(o,'bebe_2',W*.5,H*.54,.92+.05*t,[(384,330,5*math.sin(t*2),-10*S(.2,.8,t)),(384,120,10*math.sin(t*2)-10*S(.2,.8,t),-6),(384,640,0,5*g),(200,1000,0,0),(560,1000,0,0),(384,1300,0,0)],rot=.02*math.sin(t*2.2),l=NOITE);return poeira(brasas(o,T,.35,60),t,(120,170,255),.5,40)
def d_cambaleia(t,D,T):
    b=_homem(t,pisca=max(.45,pis(t,.8,2.2)),fala=.25*max(0,math.sin(t*5)),yaw=.8*math.sin(t*2.4),pit=.3);s=math.sin(t*2.6);p=S(1.3,1.7,t)*(1-S(2.5,2.9,t));b.objs={'braco.L':(GF,-1.45+.2*s-1.9*p)};b.anda([('Walk_Loop',t*.80,1-.6*p),('Zombie_Walk_Fwd_Loop',t*.8,.35),('Idle_Loop',t,.6*p)],.35*math.sin(t*1.4),cab=.20*math.sin(t*2.6-.8)-.14*p);n=b.D['head'];b.leva('L',(n[0]+128,n[1]+4),p,mao=-2.5)
    e=t/D;o=cruz(.02+.22*e,T,0,1.06,(-50+90*e,0),.05-.10*e);o=corpo(o,b,W*.5+110*math.sin(t*1.5+.4),H*(.80+.14*e),.62+.30*e,.09*math.sin(t*2.6+.5),l=NOITE);b.objs={};return poeira(nevoa(o,T,(80,65,85),.32,.72,1.05),t,(120,170,255),.5,40)
from elenco import garrafa
GF=garrafa()
def d_ajoelha(t,D,T):
    f=boca('H',T);r=S(.35,.8,t);tr=4*math.sin(t*38)*f;o=cruz(.10+.05*t,T,1.2,1.15,(0,30));o=boneca(o,'ajoelha_1',W*.5+tr,H*.60,.76+.05*t+.02*f,[(384,900,0,0),(200,1250,0,0),(600,1250,0,0),(400,420,8*r,-14*r-6*f),(400,250,14*r,-20*r-12*f),(330,560,-6*f,-8*r),(150,150,-12*r-6*math.sin(t*12)*r,-26*r-14*f),(620,150,12*r+6*math.sin(t*12)*r,-26*r-14*f)],l=NOITE);return poeira(brasas(o,T,.35,70),t,(120,170,255),.5,40)
VP=[(.18,.90,150,0,.35),(.82,.92,160,1,.75),(.33,.80,92,2,1.05),(.70,.79,88,0,1.25),(.42,.735,54,1,1.45),(.60,.73,50,2,1.6),(.51,.70,34,0,1.7)]
def velas(o,T,t=99.,fim=None,k=1.):
    for x,y,h,c,a in VP[::-1]:
        if t>a-.02 or k: ap=S(a,a+.18,t)*(1. if fim is None else 1-S(fim+a*.22,fim+a*.22+.15,t));o=velinha(o,W*x,H*y,h*1.25,CV[c],T,c+h,ap)
    return o
def d_velas(t,D,T):
    o=cruz(.02+.16*S(0,D,t),T,0,1.06,k=.15+.4*S(1.5,2.2,t));o=o*(.50+.5*S(.3,1.9,t));o=velas(o,T,t);f=trovao_(t,1.75);o=fuma(o,T,W*.51,H*.66,.9*S(1.5,2.1,t),.8,(150,120,150));return flash(o,.35*f,(200,170,255))
def _exu(t,T,seq,gira=0,cab=0.,v=.8,**k): b=bon('exu');b.vent=v;b.cara(**{**dict(fala=.7*boca('E',T)),**k});b.anda(seq,gira,cab=cab);return b
def e_vem(t,D,T):
    e=t/D;b=_exu(t,T,[('Walk_Formal_Loop',t*.80,1)],0,-.03+.03*math.sin(t*2),pit=.3,pisca=pis(t,2.2));n=b.D['mao.R'];b.objs={'braco.R':(BG,1.5+.10*math.sin(t*4.4))};o=cruz(.16+.18*e,T,0,1.08,(0,10));o=velas(o,T);k=S(.1,1.2,t);l=dict(VERM);o=corpo(o,b,W*.51,H*(.735+.30*e**1.5),.30+.82*e**1.6,l=l,k=k);b.objs={};o=fuma(o,T,W*.5,H*.80,1.*(1-.75*S(.3,2.4,t)),1.1,(150,120,150));return brasas(o,T,.6,100)
BG=bengala()
def e_fala(t,D,T): o=cruz(.35,T,3.5,1.45,(-60,100));o=fecho(o,'exu',W*.52,H*.49,.94+.10*S(0,D,t),.015*math.sin(t*1.4),.44,l=NOITE,t=T,fala=.8*boca('E',T),yaw=-.5+.8*S(.5,2.2,t),pit=.2*math.sin(t*2),pisca=pis(t,1.35));o=halo(o,0,H,620,.4*vela(T,.15));return brasas(nevoa(o,T,(70,60,130),.32,.74,1.1),T,.5,90)
def e_dois(t,D,T):
    b=_homem(t,pisca=max(.2,pis(t,.6)),medo=.35,yaw=1.2*math.sin(t*1.5+.5),pit=.1);b.anda([('Idle_Loop',t,.7),('Zombie_Idle_Loop',t,.3)],.15*math.sin(t*2),cab=.10*math.sin(t*2.2));a=-1.1+2.2*S(0,D,t);x=math.sin(a);c=_exu(t,T,[('Walk_Formal_Loop',t*.85,1)],.6*math.cos(a),0,1.,yaw=-1.2*x,pit=.2)
    o=cruz(.22+.05*t,T,.8,1.16,(60-50*t,0),.03);o=velas(o,T);o=corpo(o,c,W*(.5+.37*x),H*.83,.80,l=VERM);o=corpo(o,b,W*.5+30*math.sin(t*1.9),H*1.06,1.0+.03*t,.04*math.sin(t*2.2),l=NOITE);return brasas(nevoa(o,T,(70,60,130),.35,.7,1.05),T,.5,90)
def e_mao(t,D,T):
    k=S(.1,.9,t);o=cruz(.4,T,6.,1.4);o=fecho(o,'exu',W*.5,H*.26,.56+.03*t,0,.34,foco=3.,l=VERM,t=T,fala=.8*boca('E',T),pit=.4);o=boneca(o,'mao_exu',W*.5,H*(1.02-.34*k),.50+.42*k,[(512,512,0,0),(512,980,0,0),(330,150,-14*math.sin(t*2.2),10*math.sin(t*2.2)),(512,110,0,12*math.sin(t*2.2+.5)),(700,170,12*math.sin(t*2.2),10*math.sin(t*2.2+1))],l=NOITE,sem=((10,10),(1010,10)),tol=12);return brasas(fuma(o,T,W*.5,H*1.05,.5),T,.6,100)
# ================================================================ 4. o trato
def f_ri(t,D,T,mudo=1.):
    r=max(0,math.sin(t*11))*S(.1,.4,t)*(1-S(1.2,1.4,t));fa=(.45+.45*math.sin(t*13)*math.sin(t*7.1))*S(1.35,1.6,t)*(1-S(2.2,2.5,t));o=cruz(.30,T,4.,1.4,(50*t,60));o=fecho(o,'homem',W*.5+8*math.sin(t*3),H*.51-14*r,.80+.04*t,-.05+.04*math.sin(t*3),.40,l=NOITE,t=T,fala=max(.55*r+.25*S(.1,.3,t)*(1-S(1.2,1.4,t)),max(0,fa)),pisca=max(.75*S(.1,.4,t)*(1-S(1.2,1.4,t)),.35,pis(t,2.)),yaw=.5*math.sin(t*2),pit=-.3);return brasas(nevoa(o,T,(70,60,130),.32,.74,1.1),T,.4,80)
def f_aperto(t,D,T): o=a_mao(t*.85,D,T);return flash(o,S(D-.45,D-.02,t),(235,250,255))
def g_cama(t,D,T):
    o=fig('cama_1',fundo=True);e=.74+.05*S(0,D,t);w=S(.6,1.1,t);o=boneca(np.zeros((H,W,3),np.float32),'cama_1',W*.5,H*.5,e,[(384,300,5*math.sin(t*1.6)+10*w,-8*w),(384,560,0,-5*math.sin(t*2)),(30,30,0,0),(738,30,0,0),(30,1310,0,0),(738,1310,0,0),(384,1310,0,0),(150,850,0,-3*math.sin(t*1.7)),(620,850,0,-3*math.sin(t*1.7+1))],l=None,fundo=True);o=tom(o,(.90,.94,1.0));o=raios(o,T,(150,215,255),.5,(.05,-.1),1.0);return flash(poeira(o,t,(170,215,255),.9,60),1-S(0,.5,t),(235,250,255))
def g_espelho(t,D,T):
    k=S(.7,1.5,t);e=.80+.06*S(0,D,t);o=plano('espelho_1',.5,.47,e);h,w=ar('espelho_1').shape[:2];X=lambda x:int((W/2+(x-.5)*w*e)/2);Y=lambda y:int((H/2+(y-.47)*h*e)/2);r=plano('mansao_1',.5,.45,.95,0,3.);r=fecho(r,'rico',W*.5,H*.47,.66+.03*t,.03*math.sin(t*1.5),.36,l=OURO,t=T,yaw=1.*math.sin(t*2.2-.4),pit=-.2*k,pisca=pis(t,.45,2.3),medo=.35*(1-k));m=np.zeros((H//2,W//2),np.uint8);cv2.rectangle(m,(X(ESP[0]),Y(ESP[2])),(X(ESP[1]),Y(ESP[3])),255,-1);m=cv2.resize(cv2.GaussianBlur(m,(0,0),2),(W,H)).astype(np.float32)[...,None]/255;return poeira(raios(o*(1-m)+(r*.96+6)*m,T,(150,215,255),.25,(.05,-.1),1.),t,(170,215,255),.8,50)
ESP=(.24,.76,.215,.775)
def h_carro(t,D,T): e=t/D;o=avanca(ar('carro_1'),.04+.22*e,vp=(.5,.45),fundo=(.3,.25,.25),zoom=1.12,rot=.05-.08*e);k=S(.25,.4,t);o=halo(o,W*.27,H*.43,300,.55*k,(170,225,255));o=halo(o,W*.70,H*.43,300,.55*k,(170,225,255));return notas(poeira(o,t,(110,190,255),.7),t,10)
def dama(o,n,x,y,e,t,f=0.,foco=0.,l=OURO,cg=1.):
    s=math.sin(t*7.2+f)*cg;u=math.sin(t*7.2+f+1.2)*cg;return boneca(o,n,x,y,e,[(384,640,26*s,8*abs(s)),(384,330,-16*s,6*abs(u)),(384,140,-8*s+8*u,8*abs(u)),(170,560,-20*u,-34*u-10),(600,560,20*u,34*u-10),(290,1290,0,0),(470,1290,0,0),(384,950,34*u,0)],rot=.03*s,c=(.5,.95),l=l,foco=foco)
def _baile(t,T,gelo=0.,cz=0.):
    o=avanca(ar('c_boate'),.06+cz,vp=(.5,.55),fundo=(.2,.2,.2),foco=1.6,zoom=1.10,rot=.03*math.sin(T*.9));return _festa(o,t,T,1-gelo)
def h_festa(t,D,T,tb=None,gelo=0.,rs=None,cz=0.):
    tb=t if tb is None else tb;o=_baile(tb,T if not gelo else T,gelo*.8,cz+.04*t);o=dama(o,'dama_1',W*.20,H*.93,.52,tb,0.);o=dama(o,'dama_2',W*.82,H*.94,.53,tb,2.);b=bon('rico');u=math.sin(tb*7.2);b.cara(**(rs or dict(n='rico',fala=.3+.3*math.sin(tb*6),yaw=.8*math.sin(tb*3),pisca=pis(t,1.2))));b.anda([('Dance_Loop',tb*1.15,1)],.3*math.sin(tb*2),cab=.12*u);n=b.D['neck'];b.objs={'braco.L':(GC,-1.35+.15*u)};b.leva('L',(n[0]+225,n[1]-170+36*u),1,dob=1,mao=-1.3);b.leva('R',(n[0]-250,n[1]-90-70*u),1,dob=-1,mao=-2.0+.3*u);o=corpo(o,b,W*.51,H*1.0,.92+.02*t,.03*u,l=OURO);b.objs={};return confete(o,tb)
def champanhe():
    g=garrafa();im=g['im'].copy();a=im[...,3:]/255;im[...,:3]=np.clip(im[...,:3]*np.array([.8,.75,1.5])+a*np.array([0,8,10]),0,255);x=np.zeros_like(im);x[:,205:290]=1;im[...,:3]=np.where((x[...,:3]>0)&(im[...,:3].max(2,keepdims=True)>50),np.array([60,180,235])*a,im[...,:3]);return dict(im=im.astype(np.float32),c=g['c'])
GC=champanhe()
def h_dinheiro(t,D,T):
    r=max(0,math.sin(t*10));o=_baile(t,T,0,.25);o=borra(o,5.);o=notas(o,t*.8,16);o=fecho(o,'rico',W*.5,H*.52-10*r,.92+.05*t,.05*math.sin(t*2.4),.36,l=OURO,t=T,fala=.35+.4*r,pisca=max(.6*S(.5,.8,t)*(1-S(1.8,2.,t)),pis(t,.3)),yaw=.7*math.sin(t*2),pit=-.35);return confete(notas(o,t,20),t,.9,50)
# ================================================================ 5. o telefone
@lru_cache(None)
def tela_cel():
    im=cv2.resize(cv2.imread(A6+'filha_1.png'),(384,672))[20:600];im=np.clip(im*np.array([1.05,.98,1.0]),0,255).astype(np.uint8);h=im.shape[0];cv2.circle(im,(110,h-60),34,(60,60,215),-1,cv2.LINE_AA);cv2.circle(im,(274,h-60),34,(90,190,80),-1,cv2.LINE_AA)
    for x,a in((110,2.4),(274,-.7)): p=np.array([[-15,6],[-15,-3],[-8,-9],[8,-9],[15,-3],[15,6],[8,6],[7,-1],[-7,-1],[-8,6]])@np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]);cv2.fillPoly(im,[np.round((p+[x,h-60])*16).astype(np.int32)],(250,250,250),cv2.LINE_AA,4)
    return im
CEL=np.float32([[330,200],[690,200],[690,820],[330,820]])
def i_celular(t,D,T):
    i=fig('celular_1',fundo=True)[0].im[...,:3];h,w=i.shape[:2];vb=(math.sin(t*160)*5 if (t%1.6)<.75 and t<3.4 else 0);g=S(3.55,4.1,t);e=.95+.03*t;c=i.copy();s=tela_cel();A=cv2.getPerspectiveTransform(np.float32([[0,0],[s.shape[1],0],[s.shape[1],s.shape[0]],[0,s.shape[0]]]),CEL);p=cv2.warpPerspective(s,A,(w,h),flags=cv2.INTER_LINEAR);m=cv2.warpPerspective(np.full(s.shape[:2],255,np.uint8),A,(w,h)).astype(np.float32)[...,None]/255;on=1-S(3.4,3.55,t);c=c*(1-m)+(p*on+14*(1-on))*m
    fx=max(.03,1-g);M=np.float32([[e,0,W*.5+vb-e*w*.5],[0,e,H*.52+90*g-e*h*.5]]);o=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);o=tom(o,(.66-.2*g,.56-.2*g,.56-.2*g));o=halo(o,W*.5,H*.45,560,.30*on,(230,210,190));o=_festa(o,t,T,.35);o=esc(o,.85*g);return confete(o,t,.6,30)
# ================================================================ 6. a festa para
def j_para(t,D,T):
    k=S(.75,1.35,t);tb=min(t,.75)+(1.35-.75)*.45*S(.75,1.35,t);cor=S(1.0,1.8,t);o=h_festa(t*.6,D,T,tb+20,gelo=k,rs=dict(n='rico' if t<1.5 else 'medo_1',fala=.3*(1-k),yaw=(0 if t<1.5 else 1.1*math.sin(t*3)),medo=.4*k,pisca=pis(t,1.5)));l=o.mean(2,keepdims=True);o=o*(1-.75*cor)+(l*np.array([1.05,.72,.62]))*.75*cor;return o*(1-.35*cor)
def j_exu(t,D,T):
    v=t<1.35;o=_baile(25,T,1.,.22);l=dict(ESC);o=dama(o,'dama_1',W*.13,H*.98,.60,25.,0.,2.,ESC,.3);o=dama(o,'dama_2',W*.90,H*.99,.60,25.,2.,2.,ESC,.3);g=o.mean(2,keepdims=True);o=(o*.3+g*np.array([1.05,.72,.62])*.7)*.55
    if v: b=_exu(t,T,[('Idle_Loop',t*.5,1)],0,0,.3,fala=0);o=corpo(o,b,W*.51,H*(.86),.74+.05*t,l=VERM);o=fuma(o,T,W*.5,H*.9,.5,1.);o=halo(o,W*.51,H*.35,500,.20,(60,70,255))
    else: o=fuma(o,T,W*.5,H*.84,.95*(1-S(1.35,2.4,t)),1.1)
    p=max(bump(1.30,.10,t),bump(.35,.08,t));y=H*.52*S(0,1,min(1,p*1.1));m=np.clip((np.abs(GY-H/2)-(H*.52-y))/50+.5,0,1)[...,None];return o*(1-m)+np.array([12,8,10])*m if p>.03 else o
# ================================================================ 7. ele chega
AP=[.25,.95,1.65,2.35]
def k_corredor(t,D,T):
    k=sum(S(a,a+.06,t) for a in AP)/4;b=bon('rico');b.cara(n='medo_1',medo=.35,yaw=1.2*math.sin(t*3.2),pisca=pis(t,.7,1.9));b.anda([('Walk_Loop',40-t*.5,.7),('Idle_Loop',t,.3)],0,cab=.04*math.sin(t*4));o=avanca(ar('corredor_1'),.05+.10*t,vp=(.5,.56),fundo=(.17,.14,.18),zoom=1.1);o=tom(o,(.80-.35*k,.55-.33*k,.55-.33*k));y=np.clip(1-np.abs(GY/H-.45)/(.6-.42*k),0,1)[...,None];o=o*(1-.55*k)+o*.55*k*y;l=dict(ESC);l['frio']=tuple(v*(1.25-.45*k) for v in(.66,.48,.44));o=corpo(o,b,W*.5,H*(.93+.03*t),.80+.05*t,l=l);f=max([bump(a,.05,t) for a in AP]);return nevoa(o*(1-.4*f),T,(66,40,38),.4,.55,1.05)
def k_cheiro(t,D,T):
    o=avanca(ar('c_quarto'),.10+.05*t,vp=(.5,.5),foco=3.5,zoom=1.2);o=tom(o,(.72,.5,.45));o=fuma(o,T,W*.15,H*.75,.8,1.);o=fecho(o,'medo_1',W*.53+2*math.sin(t*44),H*.51,1.0+.06*t,.02,.31,l=ESC,t=T,medo=.15+.35*S(.8,1.1,t),yaw=-1.2*S(.5,.9,t)+.3*math.sin(t*4),pit=-.5*S(.1,.5,t)+.4*S(.7,1.,t),pisca=pis(t,.4,1.8));q=fuma(o,T+3,W*.05,H*.80,.55,.9,(150,140,155));return q
def k_encolhe(t,D,T):
    k=max(bump(2.22,.05,t),bump(2.55,.05,t),bump(2.88,.06,t));tr=3*math.sin(t*46);o=avanca(ar('c_quarto'),.18+.06*t,vp=(.5,.55),foco=1.5,zoom=1.18,desl=(12*k,8*k));o=tom(o,(.66,.46,.42));o=boneca(o,'encolhe_1',W*.5+tr,H*.60,.72+.05*t,[(384,330,6*math.sin(t*3),-10*k),(384,160,9*math.sin(t*3),-14*k),(200,800,0,0),(560,800,0,0),(384,1200,0,0),(384,560,0,-4*math.sin(t*6))],l=ESC);y=S(.4,2.6,t);m=np.clip((GX/W-1.35+.75*y)*3,0,1)[...,None]*.75;o=o*(1-m);return nevoa(o,T,(60,38,36),.35,.7,1.05)*(1-.35*k)
def l_corre(t,D,T):
    r=bon('rico');r.cara(n='medo_1' if boca('R',T)<.05 else 'medo_1',medo=.6,fala=.9*boca('R',T),yaw=.9*math.sin(t*3.1));r.anda([('Sprint_Loop',t*.95,1)],0,cab=.10*math.sin(t*9));e=_exu(t,T,[('Walk_Formal_Loop',t*.8+.4,1)],0,0,1.2,fala=0);s=(10*math.sin(t*19),14*abs(math.sin(t*9.2)))
    o=avanca(ar('corredor_1'),.75-.55*t/D,vp=(.5,.56),fundo=(.17,.14,.18),zoom=1.14,desl=(s[0],s[1]),rot=.04*math.sin(t*2.2));o=tom(o,(.62,.36,.32));o=corpo(o,e,W*.70,H*.80,.46+.10*t,l=VERM,foco=1.2);o=halo(o,W*.70,H*.50,420,.16,(60,70,255));o=corpo(o,r,W*.40+34*math.sin(t*2.1),H*(1.02+.05*t),.98+.10*t,.03*math.sin(t*9.2),l=ESC);return nevoa(o,T*2,(66,40,38),.35,.6,1.05)
def l_grito(t,D,T):
    f=boca('R',T);s=(9*math.sin(t*23),9*math.sin(t*19+1));o=avanca(ar('corredor_1'),.5+.2*t,vp=(.5,.56),fundo=(.17,.14,.18),foco=4.,zoom=1.3,desl=s);o=tom(o,(.55,.34,.30));o=boneca(o,'grito_1',W*.5+s[0],H*.53+s[1],.80+.06*t+.03*f,[(384,280,10*math.sin(t*7),-8*f),(384,80,16*math.sin(t*7),-10*f),(384,620,8*math.sin(t*7),26*f-6),(60,1150,0,0),(700,1150,0,0),(384,1320,0,0)],rot=.03*math.sin(t*6),l=ESC);return notas(o,t*1.3+3,26)
def l_anda(t,D,T):
    b=_exu(t,T,[('Walk_Formal_Loop',t*.72,1)],0,.02*math.sin(t*2),1.2,pit=.2,pisca=pis(t,1.9));b.objs={'braco.R':(BG,1.5+.1*math.sin(t*4))};e=S(0,D,t);o=avanca(ar('corredor_1'),.30-.10*e,vp=(.5,.56),fundo=(.17,.14,.18),zoom=1.12,rot=-.05+.02*e);o=tom(o,(.55,.30,.28));o=halo(o,W*.5,H*.36,700,.25,(50,60,255));o=notas(o,t*.5+2,10);o=corpo(o,b,W*.51,H*(.98+.26*e),.86+.52*e,l=VERM);b.objs={};return brasas(fuma(o,T,W*.5,H*1.02,.6,1.2),T,.6,110)
def l_implora(t,D,T):
    f=boca('R',T);tr=3*math.sin(t*40);o=avanca(ar('mansao_1'),.12+.05*t,vp=(.5,.5),foco=2.,zoom=1.2,rot=-.04);o=tom(o,(.55,.36,.34));m=np.exp(-(((GX-W*.5)/300)**2+((GY-H*1.02)/500)**2))[...,None]*.6;o=boneca(o,'implora_1',W*.5+tr,H*.56,.74+.05*t,[(384,300,8*math.sin(t*5),-10*f),(384,120,12*math.sin(t*5),-14*f),(384,560,5*math.sin(t*9),-10*abs(math.sin(t*6))),(200,1200,0,0),(570,1200,0,0),(384,850,0,0)],l=ESC);o=o*(1-m*.8);return nevoa(o,T,(60,38,36),.35,.7,1.05)
def l_nome(t,D,T): o=esc(cruz(.4,T,4.,1.5),.5);o=fecho(o,'exu',W*.5,H*.50,1.16+.20*S(0,D,t),-.02,.44,l=VERM,t=T,fala=.8*boca('E',T),yaw=.1,pit=.25-.3*S(.2,.8,t),pisca=pis(t,.3));return brasas(fuma(o,T,W*.8,H*1.02,.6),T,.7,120)
def m_flash(t,D,T):
    f=boca('H',T);r=max(0,math.sin(t*11));
    if t<2.55: o=cruz(.30,T,4.,1.4,(30*t,60));o=fecho(o,'homem',W*.5+8*math.sin(t*3),H*.51-8*r*f,.80+.05*t,-.05+.05*math.sin(t*3),.40,l=NOITE,t=T,fala=.95*f,pisca=max(.35,pis(t,.6,1.7)),yaw=.6*math.sin(t*2),pit=-.3);o=brasas(o,T,.5,80)
    else: o=a_mao((t-2.55)*1.3+.1,1.6,T)
    l=o.mean(2,keepdims=True);o=o*.45+l*np.array([.62,.72,1.15])*.62;v=np.clip(1.25-np.hypot((GX-W/2)/(W*.62),(GY-H/2)/(H*.58)),0,1)[...,None];return flash(o*v,.8*(1-S(0,.22,t)),(200,215,255))
def m_olho(t,D,T):
    z=S(0,D,t);o=esc(cruz(.6-.3*z,T,4.,1.6),.55);return fecho(o,'medo_1',W*.5+2*math.sin(t*42),H*.50,1.0+.42*z,0,.29,l=ESC,t=T,medo=.15+.45*z,pisca=pis(t,.35),yaw=.15,pit=.3*z)
# ================================================================ 8. a única casa
def n_corre(t,D,T):
    r=bon('rico');r.cara(n='medo_1',medo=.35,yaw=.4*math.sin(t*3),fala=.12+.12*math.sin(t*9),pisca=pis(t,1.1,2.7));r.anda([('Sprint_Loop',t*.90,1)],0,cab=.07*math.sin(t*9));e=t/D;s=(8*math.sin(t*18),12*abs(math.sin(t*9)));f=trovao_(t,1.5);o=avanca(ar('c_barraco'),.55-.45*e,vp=(.5,.5),fundo=(.2,.2,.15),zoom=1.12,desl=s,rot=.03*math.sin(t*1.9));o=tom(o,(.80+.8*f,.62+.7*f,.55+.7*f));o=corpo(o,r,W*.5+40*math.sin(t*1.7),H*(.98+.08*e),.84+.18*e,.03*math.sin(t*9),l=CHUVA);return chuva(o,t,.6)
def n_filha(t,D,T):
    a=S(.05,.5,t);f=boca('C',T);k=S(2.2,2.8,t);o=avanca(ar('casa_1'),.18+.04*t,vp=(.55,.45),fundo=(.25,.2,.2),foco=3.5,zoom=1.25);o=tom(o,(.9,.85,.9));o=boneca(o,'filha_2',W*.50,H*.57,.84+.04*t,[(384,300,-6*k+4*math.sin(t*1.5),4*f),(384,110,-10*k+7*math.sin(t*1.5),2),(384,480,0,-3*math.sin(t*2)),(120,900,0,0),(650,900,0,0),(384,1300,0,0)],l=LAMP);o=esc(o,.9*(1-a));return chuva(o,t,.28,n=90)
def n_rosto(t,D,T):
    o=avanca(ar('c_barraco'),.1,vp=(.5,.5),foco=5.,zoom=1.3);o=tom(o,(.75,.58,.52));o=fecho(o,'medo_1',W*.5,H*.51+10*S(.6,1.8,t),.98+.05*t,.02,.31,l=CHUVA,t=T,medo=.1*(1-S(.5,1.2,t)),pisca=max(pis(t,.5),S(1.3,1.9,t)*.85),yaw=.2,pit=.2+.7*S(.8,1.9,t));return chuva(o,t,.6)
def o_fim(t,D,T):
    e=S(0,D,t);o=cruz(.30-.26*e,T,0,1.06,k=.4);o=velas(o,T,99);b=_exu(t,T,[('Walk_Formal_Loop',60-t*.62,1)],0,0,.8,fala=0,pit=.3);kx=1-S(3.0,4.6,t);u=t/D;o=corpo(o,b,W*(.62-.08*u),H*(.80-.075*u),.60-.32*u,l=VERM,k=kx) if kx>.01 else o;o=fuma(o,T,W*.55,H*.76,.9*S(2.2,3.6,t)*(1-S(4.8,6.2,t)),.8,(150,120,150));o=boneca(o,'implora_1',W*.40,H*.80,.30-.05*e,[(384,300,3*math.sin(t*2),0),(384,120,14,24+4*math.sin(t*2)),(384,600,0,0),(200,1200,0,0),(570,1200,0,0),(384,850,0,0)],l=NOITE,c=(.5,.95));o=nevoa(o,T,(80,65,95),.3,.6,1.05);k=S(5.35,5.5,t);x,y,h,c,_=VP[0]
    o=o*(1-S(5.4,5.75,t)*.75);return esc(o,S(5.7,6.3,t)*1.)
F['homem']['cx']=.565;F['exu']['cx']=.53;F['medo_1']=dict(F['rico'],arq='medo_1',olhos=[(337,346,40),(488,346,40)],boca=(411,524,62))
def cena(T): return next(((n,a,b) for n,a,b in CENAS if a<=T<b-1e-6),None)
def quadro(i):
    T=i/FPS;c=cena(T)
    if c is None: return np.zeros((H,W,3),np.uint8)
    n,a,b=c;o=globals()[n](T-a,b-a,T).astype(np.float32);return np.clip(final(brilho(o,.38,168),i,1.1,1.10),0,255).astype(np.uint8)
def zera():
    for b in _B.values(): b.y=0;b.lx=0;b.sw=0;b.vs=0;b.vx=0;b.vy=0;b.reini=True
if __name__=='__main__':
    import time;os.makedirs(B_+'/p6/f',exist_ok=True);m=sys.argv[1];g=lambda i:cv2.imwrite(f'{B_}/p6/f/{i:05d}.png',quadro(i),[cv2.IMWRITE_PNG_COMPRESSION,1])
    if m=='q':
        for v in sys.argv[2:]: zera();i=int(float(v)*24);u=time.time();[quadro(max(0,i+d)) for d in ()];g(i);print(v,cena(i/24)[0],round(time.time()-u,1),flush=True)
    else:          # cenas inteiras, em ordem, para o balanço do corpo continuar de um quadro ao outro
        for n in sys.argv[2:]:
            zera();a,b=next((a,b) for k,a,b in CENAS if k==n);u=time.time();q=range(math.ceil(a*24-1e-6),math.ceil(b*24-1e-6))
            for i in q: g(i)
            print(n,len(q),round(time.time()-u),flush=True)
