"""filme.py — "Tem alguém neste quarto", 2D sombrio, 60 fps, 1440x2560. ini passo de ate | v nome t…"""
import sys;sys.path.insert(0,'@RAIZ@/k29')
from base import *
from base import _r,_t,_P
from casa import *
from carro import *
from homem import homem
from qdela import *
import brilho
import inferno
import corpo
import elenco,json,os,time
FPS=60;VEL=1.12;W_=json.load(open(B+'k29/w.json'));
SEQ=[('n0_1',.12),('n1_0',.28),('n2_2',1.02),('n3_0',.30),('n4_0',.45)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VEL if n[0]=='n' else 1.;_a+=g;VOZ[n]=round(_a,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=float(__import__('subprocess').run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',B+f'k29/v/{n}.mp3'],capture_output=True,text=True).stdout)/v if not os.path.exists(B+'k29/dur.json') else json.load(open(B+'k29/dur.json'))[n];_a+=DUR[n]
FALA_FIM=_a;json.dump(DUR,open(B+f'k29/dur{os.getpid()}.json','w'));os.replace(B+f'k29/dur{os.getpid()}.json',B+'k29/dur.json')
palco.PV.clear();palco.PV.update({k:W_[k] for k in VOZ});palco.VOZ.clear();palco.VOZ.update(VOZ)
K_={n[:2]:n for n in VOZ}
def w(n,i): return VOZ[K_[n]]+W_[K_[n]][i][1]
def BL(T,*q): return sum(palco.boca(K_[n],T) for n in q)
pul=lambda t,a,v=5.: 0. if t<a else math.exp(-(t-a)*v)
pis=lambda t,*q:.92*(1-max([max(0,1-abs(t-x)/.075) for x in q]+[0]))
def sac(t,s,e=.55):
    """olhar que salta de um ponto a outro, como olho de verdade"""
    u=t/e+s*.37;n=math.floor(u);v=lambda k:random.Random(k*7919+s*13).uniform(-1,1);return v(n-1)+(v(n)-v(n-1))*sm(0,.09,u-n)
def mola(t,a=0.,f=9.,k=7.):
    return 0. if t<a else 1-math.exp(-(t-a)*k)*math.cos((t-a)*f)
def vig(q,t,T,x,z,k=10,clip=None,maos=None,mov=.55,y=-1500,resp=0,tipo=(0,0),obj=None,gira=0.,pernas=None,medo=0.,vel=1.,zm=None,abre=(1,1),cot=(.55,.9,-.1),ach=.35,**A):
    """o vigia com corpo de captura real; clip=(arquivo, quadro inicial); maos = alvos relativos aos olhos"""
    arq,a0=clip or (('40_10',2420) if k==9 else ('79_73',150) if medo>.55 else ('40_10',300));n=min(300,len(np.load(B+f'cmu/{arq}.npz')['P'])-a0-2);at=corpo.Ator(q,arq,a0,n,x,z,k=k).pose(t*vel+.02);at.fixa(x,y,z-70,mov).treme(T,medo*.7);at.cg=1.;at.gc=gira
    for i,s in enumerate((-1,1)):
        if maos and maos[i] is not None: mx,my,_g=maos[i];at.alcanca(s,(at.P[corpo.HD][0]+mx+12*noi(T*1.3,i+80),y+my+14*noi(T*1.6,i+90),z-(zm[i] if zm else 170)),1.,cot);at.abre[i]=abre[i]
        if obj and i: at.obj[1]=obj;at.abre[1]=0
    at.achata(ach);cb=lambda c:elenco.cabecaG(c,T,k,medo=medo,**A)
    return lambda:at.desenha(cb)
def cst(q,t,T,x,z,clip,k=10,alvos=None,vel=1.,vaivem=0.,gira=0.,medo=0.,Ls=None,abre=1,obj=None,y0=0.,andar=False,cot=(.9,.6,-.2)):
    """o vigia de costas, em pé no piso; alvos = pontos do mundo onde as mãos encostam"""
    arq,a0,n=clip;at=corpo.Ator(q,arq,a0,n,x,z,gira=gira,k=k,vira=True).pose(t*vel,vaivem)
    if not andar: m=at.C[:,corpo.HP]@at.R.T;at.P=at.P-[m[:,0].mean(),0,m[:,2].mean()]
    at.treme(T,medo)
    for i,s in enumerate((-1,1)):
        if alvos and alvos[i] is not None: at.alcanca(s,(alvos[i][0],max(alvos[i][1],at.P[corpo.HD][1]+alvos[i][1]+1500),alvos[i][2]),1.,cot);at.abre[i]=abre
    if obj: at.obj[1]=obj;at.abre[1]=0
    return at,lambda:at.cena(lambda c:corpo.nuca(c,T,k),Ls or LP(z),costas=True)

LP=lambda z:[((0,-2300,z-900),.6)]
def RV(vela=1.,dem=0.,lamp=0.,foto=0.):
    """o que se vê refletido no olho"""
    r=[]
    if vela>.03: r.append(('#ffc860',.7*vela,1,9,2.4,5.5))
    if lamp: r.append(('#fff0c8',.6*lamp,-8,-9,3.6,2.2))
    if foto: r.append(('#dfe8ff',.9*foto,3,8,8,6))
    if dem: r+=[('#ff7a20',.95*dem,-7,-4,2.6,6),('#ff7a20',.95*dem,3,-4,2.6,6)]
    return r
def dedao(c,s=1,k=10,T=0.):
    """mão segurando a beira da foto: polegar na frente, manga"""
    pl=EST[k][0];A,S,E,Z=_P[pl];ro=EST[k][3];RS=mistura(ro,'#1a1440',.55);c.save();c.scale(s,1);c.rotate(3*noi(T*1.4,s*3))
    P,U,d,n,w,p,som=corpo.anat(((420,620),(250,330),(150,150)),corpo.BRACO,(2.5,2.3,2.2),1);forma(c,p,ro,[(som,RS)],1,6,0);[traco(c,[P[-3]+n[-3]*w[-3]*z,P[-1]+n[-1]*w[-1]*z],RS,9) for z in(-.6,-.2,.2,.6)]
    F=corpo.dedo_([(150,60),(96,-10),(40,-66),(-26,-92)],[92,80,72,50]);forma(c,corpo.une(cur([(78,140),(212,170),(248,80),(224,-40),(170,-96),(100,-70),(70,20)]),*F),A,[(cur([(150,190),(270,190),(290,-60),(200,-110),(206,40)]),S)],1,6,0);forma(c,cur([(-44,-112),(4,-104),(6,-78),(-30,-70),(-52,-88)]),mistura(A,'#ffe8e0',.45),(),1,3,0)
    traco(c,[(70,-26),(92,4),(84,34)],S,8);c.restore()
def livreK(t,d,a,b,T,foco=1400,trem=0.,dof=1.,teto=.62,lzs=(),vai=.45,fx='#a8c8ff'):
    cm=cam(t,a,b,d,trem=trem,vai=vai);cm.foco=foco;cm.dof=dof;q=Q(cm);q.teto=teto;[q.lz(*l) for l in lzs];po(q,T,40,fx,.24);return q
def anda(q,T,t,arq,a,n,x,z,k,vel=1.,costas=False,ls=None,gira=0.,vai=True,**A):
    at=corpo.Ator(q,arq,a,min(n,len(np.load(B+f'cmu/{arq}.npz')['P'])-a-2),x,z,k=k,vira=costas,gira=gira).pose(t*vel+.03)
    if not vai: m=at.P[corpo.HP];at.P=at.P-[m[0]-x,0,m[2]-z]
    ls=ls or LP(z);h=dict(ab=pis(t,.9),refl=RV(0,0,1),yaw=.08*noi(t*1.2,k),medo=0.);h.update(A)
    return at,lambda:at.cena((lambda c:corpo.nuca(c,T,k)) if costas else (lambda c:elenco.cabecaG(c,T,k,**h)),ls,**(dict(costas=True) if costas else {}))
def voa(t,d,a,b,e=1.15): u=(t/d)**e;return tuple(x+(y-x)*u for x,y in zip(a,b))
def L3(t,d,T,a,b,foco,**k): P_=voa(t,d,a,b);return livreK(t,d,P_,P_,T,foco=foco,vai=0.,**k)
CAIO=13

LQ=[((0,-2300,-500),'#8aa8ff',.38,3600)]
RQ=lambda T,a=1.:[('#a8d0ff',.30*a,-7,-9,6,6),('#ff9a60',.40*a,9,3,3,4)]
MAO=dict(maos=((-250,470,0),(260,470,0)),zm=(300,300),abre=(0,0),ach=1.,cot=(.9,.7,-.1))
def dorme(q,T,ab=0.,**k): r=math.sin(T*1.5);return lambda:q.bb(-20,-905-5*r,2230,.86,lambda c:(c.rotate(7+1.5*r),elenco.cabecaG(c,T,CAIO,**(dict(ab=ab,boca=.10+.06*r)|k))))
def senta(q,t,T,x=20,z=2080,y=-1330,**A): return vig(q,t,T,x,z,k=CAIO,y=y,**(dict(clip=('40_10',300),mov=.6,refl=RQ(T))|MAO|A))
def largo(t,d,T,a,b,trem=.05,**k): return L3(t,d,T,a,b,k.pop('foco',2300),trem=trem,lzs=LQ,dof=.8,**k)
# ---- "Tem alguém escondido neste quarto"
A0=(120,-1640,-1000,2,1,0,860)
def a1(t,d,T):
    q=largo(t,d,T,A0,(90,-1600,-740,1,1,-1.5,880));return q,lambda q:(quartoC(q,T,dorme(q,T)),cort(q,T,L=2760.)),dict(vol=1.15)
def a2(t,d,T):   # ele dorme
    q=L3(t,d,T,(330,-1290,1180,9,8,5,900),(130,-1180,1430,4,7,-3,1000),1000,trem=.04,lzs=[((-300,-1500,1300),'#9ac0ff',.55,1700)]);return q,lambda q:quartoC(q,T,dorme(q,T)),dict(vol=.9)
def a3(t,d,T):   # passeio pelo quarto: quem assiste procura
    q=largo(t,d,T,(-420,-1500,-250,-24,2,4,820),(160,-1560,-180,14,1,-4,860));return q,lambda q:(quartoC(q,T,dorme(q,T)),cort(q,T,L=2760.)),dict(vol=1.1)
def a4(t,d,T):   # devagar, de novo aberto; a "cortina" balança sozinha
    q=largo(t,d,T,(260,-1240,-520,7,-4,-5,840),(-60,-1420,-560,-1,-2,3,860));return q,lambda q:(quartoC(q,T,dorme(q,T)),cort(q,T,L=2760.)),dict(vol=1.15)
# ---- embaixo da cama
def b1(t,d,T):   # mergulha até o chão
    u=sm(0,.75,t/d);a=(60,-1300,-150,0,8,0,900);b=(60,-250,-120,0,1,4,980);P_=tuple(x+(y-x)*u for x,y in zip(a,b));q=livreK(t,d,P_,P_,T,foco=1500,vai=0.,lzs=LQ,trem=.05);return q,lambda q:quartoC(q,T,dorme(q,T)),{}
def b2(t,d,T):   # nada; só o escuro
    q=L3(t,d,T,(-330,-205,120,-10,-1,5,820),(260,-190,330,9,-1,-5,900),1500,trem=.06,lzs=[((60,-300,200),'#a8c0ff',.55,1900)]);return q,lambda q:debaixo(q,T),dict(vol=0.,sup=0.)
def b3(t,d,T):   # os olhos do gato e o pulo
    ab=sm(.0,.05,t-.10);u=max(0,t-.38);z=2300-1760*(1-math.exp(-u*7.5));y=-170-60*math.sin(min(1,u*2.2)*math.pi/2);q=livreK(t,d,(20,-195,240,0,-1,-3,900),(20,-215,200,0,-1,3,900),T,foco=1700 if u<=0 else 700,trem=.05+.6*(u>0)*math.exp(-u*3),lzs=[((40,-120,100),'#a8c0ff',.5+.2*(u>0),1900)]);return q,lambda q:debaixo(q,T,lambda:q.bb(30+20*math.sin(T*30)*(u>0),y,z,.95,gato,T=T,boca=min(1,u*9),olho=ab),frente=z<830),dict(vol=0.,sup=0.,flash=.35*pul(t,.38,14)*(t>.38),cromo=.25*(u>0))
# ---- atrás da porta
def c1(t,d,T):   # a porta fecha sozinha e mostra o que tem atrás: só o roupão
    an=2.75-2.25*sm(.08,.62,t/d);q=L3(t,d,T,(-700,-1500,900,18,0,-5,860),(-1050,-1520,1080,20,0,3,900),1700,trem=.05,lzs=[((-1500,-2100,1500),'#a8c8ff',.95,2300)]);return q,lambda q:quartoC(q,T,dorme(q,T),porta=an),dict(vol=.6)
# ---- o guarda-roupa
def c2(t,d,T):   # aberto do nada: a porta termina de abrir
    q=L3(t,d,T,(200,-1500,200,-13,1,5,850),(640,-1480,820,-17,1,-3,930),2000,trem=.05,lzs=[((900,-1900,1300),'#a8c0ff',.8,2400)]);return q,lambda q:quartoC(q,T,dorme(q,T),gav=.25+.75*sm(0,.8,t/d)),dict(vol=.8)
def c3(t,d,T):   # compara: aberto, com a cortina na beirada
    q=largo(t,d,T,(90,-1600,-740,1,1,-1.5,880),(120,-1640,-420,-3,1,2,900));return q,lambda q:(quartoC(q,T,dorme(q,T),gav=1.),cort(q,T,L=2760.)),dict(vol=1.15,flash=.16*pul(t,.02,10))
def c4(t,d,T):   # entra no escuro dele: cabides
    q=L3(t,d,T,(1150,-1600,1300,-7,0,-6,900),(1330,-1520,1760,-3,1,4,960),1100,trem=.08,lzs=[((1200,-1900,1500),'#a8c0ff',.95,1700)]);return q,lambda q:quartoC(q,T,None,gav=1.),dict(vol=.5)
# ---- o Caio acorda
def d1(t,d,T):   # abre os olhos de uma vez
    ab=0. if t<.22 else 1.;m=min(1,max(0,t-.22)*9);q=L3(t,d,T,(60,-1130,1560,2,6,7,1150),(10,-1090,1690,0,6,3,1250),640,trem=.05+.3*(t>.22)*math.exp(-(t-.22)*5),lzs=[((-200,-1400,1500),'#a8c8ff',.75,1500)]);return q,lambda q:quartoC(q,T,dorme(q,T,ab=ab,medo=.75*m,refl=RQ(T),suor=m),gav=1.),dict(vol=.7)
def d2(t,d,T):   # senta e encara a câmera
    u=sm(0,.5,t);q=L3(t,d,T,(200,-1500,350,3,1,-4,880),(60,-1430,860,1,1,2,980),1500,trem=.05,lzs=[((-300,-1800,1000),'#a8c8ff',.75,2100)]);g=senta(q,t,T,y=-1000-330*u,ab=pis(t,.9),medo=.6,suor=1.,yaw=.03*noi(T,3),pit=.02);return q,lambda q:quartoC(q,T,g,gav=1.,ac=u),dict(vol=.9)
def d3(t,d,T):   # corte nos olhos: eles sobem e vão para o lado
    v=sm(.30,.42,t);q=L3(t,d,T,(20,-1370,1390,0,0,3,1500),(20,-1375,1470,0,0,-3,1650),640,trem=.05,lzs=[((-250,-1700,1500),'#b0ccff',.85,1500)]);g=senta(q,t,T,ab=1.,medo=.75+.2*v,suor=1.,ox=-.85*v,oy=-.75*v,yaw=-.10*v);return q,lambda q:quartoC(q,T,g,gav=1.,ac=1.,l=.8),dict(vol=.15,halo=.5,sup=.4)
def d4(t,d,T):   # dentro do olho: o reflexo
    v=sm(.0,.10,t);k=1-math.exp(-t*2.2);q=livreK(t,d,(0,0,0,0,0,-4,1100),(0,0,0,0,0,4,1100),T,foco=1000,dof=0.,trem=.03);q.amb=(1.,1.,1.);q.expo=.82
    def f(q): q.bb(0+60*k,40+20*k,1000-330*k,1.,olhao,T=T,ab=1.+.05*math.sin(T*9),ox=-.12*v,oy=-.12*v,pup=1.15-.45*sm(.1,.5,t),med=1.)
    return q,f,dict(vol=0.,sup=0.)
# ---- a cortina
def e1(t,d,T):   # a câmera vira para o lado, sem pressa
    u=sm(.05,.75,t/d);q=livreK(t,d,(90+90*u,-1560,-900,-2+34*u,1,-3*u,860),(90+90*u,-1560,-900,-2+34*u,1,-3*u,860),T,foco=1250,vai=0.,trem=.05,lzs=LQ+[((300,-1500,-500),'#a8b8ff',.9,2000),((-1300,-1900,700),'#ff8ab0',.5,2200)]);return q,lambda q:(quartoC(q,T,None,gav=1.,ac=1.),cort(q,T,L=2760.)),dict(vol=1.1)
def e2(t,d,T):   # sobe pelo cabelo até o teto
    u=sm(.0,.80,t/d);x0,z0=60,-760;q=livreK(t,d,(x0,-560-1250*u,z0,33,5-13*u,3-6*u,980),(x0,-560-1250*u,z0+90,33,5-13*u,3-6*u,1040),T,foco=1080,vai=0.,trem=.07,lzs=[((200,-1300,-500),'#a8b8ff',1.,1900),((-1200,-2300,500),'#ff7aa0',.55,2000)]);return q,lambda q:(quartoC(q,T,None,gav=1.,ac=1.,acesa=.5),dela(q,T,y=-1980,sil=.62-.62*sm(.45,.95,t/d),olho=sm(.62,.80,t/d),ab=.05 if t<d*.62 else 1.,L=1830,ox=.2,oy=-.2)),dict(vol=.8)
def e3(t,d,T):   # perto: a cabeça de ponta-cabeça olha para quem assiste; silêncio
    u=sm(.25,.95,t/d);q=L3(t,d,T,(-120,-2030,-620,32,0,2,1200),(-150,-2030,-560,32,0,-2,1330),700,trem=.03,lzs=[((100,-1700,-500),'#c0ccff',1.05,1500),((-1100,-2300,400),'#ff6a90',.6,1700)]);return q,lambda q:(quartoC(q,T,None,gav=1.,acesa=.15,lav=.2,l=.7),dela(q,T,y=-1980,olho=1.,L=1500,gira=0+16*u+2*noi(T*3,5)*u,ox=.15,oy=-.1)),dict(vol=.4)
def s1(t,d,T):   # o susto: ela desvira a cabeça no ar e vem
    f=pul(t,.035,9);u=1-math.exp(-t*15);b=int(T*30)%4>0;rg=180*(1-min(1,t/.13));q=livreK(t,d,(0,-1600,0,0,0,9,950),(0,-1590,60,0,0,-8,1120),T,foco=560,trem=1.1,vai=.8,lzs=[((-500,-2100,-80),'#dfe8ff',.72*(.45+.55*b),2100),((560,-1100,60),'#ff4a40',.55,1500)])
    def m(q): quartoC(q,T,None,gav=1.,l=.5,acesa=.0,lav=0.);q.bb(16*math.sin(t*55),-1660+30*u,1250-610*u,1.,ela,rot=rg+7*math.sin(t*36),t=T,boca=.25+.75*u,olho=1.,L=900,cai=1. if t>.09 else 0.,treme=1.6,oy=.1,braco=((( -330,760),(-560,420),(-400,40)),((330,760),(560,440),(420,60))))
    return q,m,dict(cromo=.4,flash=.8*f,fade=sm(.90,1.0,t),vol=0.,sup=0.,halo=1.2)
def f1(t,d,T):   # volta ao primeiro quadro: agora sem a "cortina"
    q=largo(t,d,T,(120,-1640,-1010,2,1,0,860),A0);return q,lambda q:quartoC(q,T,None,gav=1.),dict(vol=1.15,fade=.9*pul(t,0,9))
def preto(t,d,T): pass
def preto1(t,d,T): pass
import re
_ix=lambda n,p,k=0:[i for i,x in enumerate(W_[K_[n]]) if re.sub(r'[^\wà-ú]','',x[0].lower())==p][k]
ww=lambda n,p,x=-.05,k=0:w(n,_ix(n,p,k))+x
v0=lambda n,x=0.:VOZ[K_[n]]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
GT=fv('n1')-.05                   # corta para os olhos do gato
SUS1=round(FALA_FIM+.62,3);FIM=SUS1+1.02+1.05;AB=ww('n4','esse',-.12)
CENAS=[(0,a1),(ww('n0','o',-.08),a2),(ww('n0','e',-.10),a3),(ww('n0','fim',-.45),a4),(v0('n1',-.16),b1),(v0('n1',.75),b2),(GT,b3),(v0('n2',-.10),c1),(ww('n2','só'),c2),(ww('n2','quando',-.10),c3),(ww('n2','vídeo',-.12),c4),(v0('n3',-.10),d1),(ww('n3','está',-.12),d2),(ww('n3','mas',-.08),d3),(ww('n3','que',-.10),d4),(v0('n4',-.30),e1),(AB,e2),(FALA_FIM-.02,e3),(SUS1,s1),(SUS1+1.02,f1)]
ENT={}
for _i,(_,_f) in enumerate(CENAS[1:]): ENT[_f.__name__]=('zoom','dir','abre','baixo','gira','esq','zoom','cima','dir')[_i%9]
for _k in 'b2 b3 c3 d1 d3 d4 e1 e2 e3 s1 f1'.split(): ENT[_k]='seco'
GOLPE=[(w(n,_ix(n,p)),f) for n,p,f in(('n0','alguém',.09),('n0','escondido',.07),('n0','caio',.07),('n0','achar',.10),('n1','cama',.08),('n1','ninguém',.06),('n2','porta',.08),('n2','fechado',.10),('n3','acordou',.08),('n3','cá',.08),('n3','você',.10),('n4','cortina',.07))]+[(GT+.38,.12)]
def cena(T): return max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6)

def quadro(T,k=0):
    M.T=T;M.sol=None;M.fil='#ffc890';i=cena(T);a,fn=CENAS[i];d=(CENAS[i+1][0] if i+1<len(CENAS) else FIM)-a;t=T-a
    en=ENT.get(fn.__name__,'seco');sa=ENT.get(CENAS[i+1][1].__name__,'seco') if i+1<len(CENAS) else 'seco';M.corte=(en if i else 'seco',sa);M.lado=1 if i%2 else -1;M.golpe=sum(f*min(1,(T-g)/.05)*math.exp(-(T-g)*4.2) for g,f in GOLPE if T>g)
    if fn in(preto,preto1): return np.zeros((HH,WW,3),np.uint8)
    ant=None
    if t>1/FPS:
        try: M.T=T-1/FPS;ant=fn(t-1/FPS,d,T-1/FPS)[0].cam
        finally: M.T=T
    q,m,p=fn(t,d,T);I=revela(q,m,k);vo,su,ha=p.pop('vol',0.),p.pop('sup',None),p.pop('halo',1.);su=.85 if su is None else su;I=brilho.aplica(I,M.D,q.cam,ant,vo*2.3,su,ha*.72,T);v=lambda e:'zoom' if e in('zoom','abre','gira') else e in('cima','baixo')
    c0=max(0,1-t/.13)**1.5*(.45 if en!='seco' else 0)*(i>0);c1=max(0,1-(d-t)/.10)**1.6*(.40 if sa!='seco' else 0)
    if max(c0,c1)>p.get('chic',0): p['chic']=max(c0,c1);p['vert']=v(en if c0>=c1 else sa)
    p.setdefault('sat',1.34);p.setdefault('bloom',.8);cc=p.pop('cctv',0.);fa=p.pop('falha',0.);I=fim(I,k,**p);return filtro(I,k or int(T*60),cc,min(1.,fa)) if cc else I
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='t': print({n:round(v,2) for n,v in VOZ.items()});print([(round(a,2),f.__name__) for a,f in CENAS],round(FIM,2),'curtas',[(f.__name__,round(b[0]-a,2)) for (a,f),b in zip(CENAS,CENAS[1:]) if b[0]-a<.6])
    elif sys.argv[1] in 'vc':
        r=[]
        for x in sys.argv[3:]:
            if sys.argv[1]=='c': i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);u=float(x.split(':')[1]) if ':' in x else .55;x=CENAS[i][0]+((CENAS+[(FIM,0)])[i+1][0]-CENAS[i][0])*u
            try: r.append(cv2.resize(quadro(float(x)),(360,640),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((640,360,3),np.uint8))
        cv2.imwrite(B+f'k29/{sys.argv[2]}.jpg',np.hstack(r))
    else:
        for i in range(int(sys.argv[1]),int(sys.argv[4]),int(sys.argv[2])):
            o=B+f'k29/{os.environ.get("SAI","f")}/{i:05d}.jpg'
            if i<int(sys.argv[3]) or os.path.exists(o): continue
            try: cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,93]);os.rename(o[:-4]+'.tmp.jpg',o)
            except Exception: print(i,traceback.format_exc()[-300:],flush=True)
