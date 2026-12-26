"""filme.py — "O Passageiro", 2D sombrio, 60 fps, 1440x2560. ini passo de ate | v nome t…"""
import sys;sys.path.insert(0,'@RAIZ@/k29')
from base import *
from base import _r,_t,_P
from casa import *
from carro import *
from velha import *
import inferno
import corpo
import elenco,json,os,time
FPS=60;VEL=1.12;W_=json.load(open(B+'k29/w.json'));
SEQ=[('n0_1',.30),('n1_1',.40),('n2_1',.40),('f0_0',.45),('n3_1',.85),('s0_1',.45),('n4_1',9.0),('n5_0',.45)]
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
FALA_=FALA_FIM;PER=LAMP;CAIO,FREN,LAVA=13,18,19
T0=round(VOZ['s0_1']+DUR['s0_1']+.10,3);T2=T0+PER*2;T3=T2+PER*3;T4=T3+PER;T5=T4+PER;SUS1=round(T5+1.75,3);PR1=SUS1+.95
CLI=FALA_FIM+4.05;SUS2=round(CLI+.85,3);FIM=SUS2+1.35
APITO=[(0.,None),(None,None)]
def apita(T):
    """luz do cinto: 1/0 no compasso do apito"""
    v=w('n0',18)<0
    if T<w('n0',17)-.05 or w('n3',4)-.05<T<w('n3',18)+.15: return 1. if (T%.5)<.27 else .06
    return 0.
def anda(q,T,t,arq,a,n,x,z,k,vel=1.,costas=False,ls=None,gira=0.,vai=True,**A):
    at=corpo.Ator(q,arq,a,min(n,len(np.load(B+f'cmu/{arq}.npz')['P'])-a-2),x,z,k=k,vira=costas,gira=gira).pose(t*vel+.03)
    if not vai: m=at.P[corpo.HP];at.P=at.P-[m[0]-x,0,m[2]-z]
    ls=ls or LP(z);h=dict(ab=pis(t,.9),refl=RV(0,0,1),yaw=.08*noi(t*1.2,k),medo=0.);h.update(A)
    return at,lambda:at.cena((lambda c:corpo.nuca(c,T,k)) if costas else (lambda c:elenco.cabecaG(c,T,k,**h)),ls,**(dict(costas=True) if costas else {}))
def dirige(q,t,T,**A):
    g=vig(q,t,T,520,1500,k=CAIO,**(dict(ach=1.,cot=(.9,.7,-.1),maos=((-262,560,0),(262,560,0)),zm=(300,300),abre=(0,0),clip=('40_10',300),mov=.6,refl=RV(0,0,1))|A));return g
def voa(t,d,a,b,e=1.15): u=(t/d)**e;return tuple(x+(y-x)*u for x,y in zip(a,b))
def L3(t,d,T,a,b,foco,**k): P_=voa(t,d,a,b);return livreK(t,d,P_,P_,T,foco=foco,vai=0.,**k)
AZ=lambda g=1.,x=-60:[((x,-1850,450),'#a8c0ff',g,1900)]
def poste(q,T,g=1.):   # luz de poste varrendo o interior
    u=(T/.9)%1;q.lz((1500-2600*u,-2000,700+900*u),'#ffb060',1.5*g*math.sin(math.pi*u)**2,2400)
def raio(T,a): return max(0,1-abs(T-a)/.05)+.8*max(0,1-abs(T-a-.16)/.09)
# ---- gancho: o apito
def a1(t,d,T):
    q=L3(t,d,T,(-300,-1180,480,0,-2,-8,1500),(-240,-1560,-160,0,-1,4,860),1150,trem=.08,lzs=[((-300,-1700,300),'#a8c0ff',.8,1800)]);return q,lambda q:(rodovia(q,T),painel(q,T,g=4*noi(T*2,3),cinto=apita(T),esp=bancoE(T,.35,0))),dict(cromo=.1)
def a2(t,d,T):
    q=L3(t,d,T,(330,-1560,-50,3,1,-6,900),(470,-1540,420,1,0,4,1250),1080,trem=.08,lzs=AZ(1.,150)+[((520,-1150,900),'#ff2a18',1.1*apita(T),1100)]);poste(q,T,.8);g=dirige(q,t,T,ab=1.,medo=.35+.3*sm(.3,.8,t),oy=-.55*sm(.35,.42,t),ox=-.35*sm(.35,.42,t),suor=.4);return q,lambda q:cabine(q,T,g),{}
def a3(t,d,T):   # entre os bancos: o assento vazio vai afundando
    q=L3(t,d,T,(-30,-1700,150,0,6,-7,900),(0,-1500,1500,0,15,4,980),1700,trem=.06,lzs=[((0,-1950,1900),'#a8c0ff',1.15,2200),((-300,-1500,1500),'#ff2a18',.8*apita(T),1900)]);poste(q,T,.8);return q,lambda q:cabine(q,T,None,afunda=sm(.5,d*.85,t),volante_=False,base=1.4),{}
def a4(t,d,T):   # de fora: um relâmpago mostra que ele não está sozinho
    r=raio(T,w('n0',22)+.10);q=L3(t,d,T,(-900,-700,-300,-12,-6,-7,820),(420,-1500,1100,4,-1,4,980),2700,trem=.12,lzs=[((0,-1900,1700),'#a8c0ff',1.5+2.2*r,3400)]);return q,lambda q:rodovia(q,T,antes=lambda q:q.bb(330,0,3600,1.,carroT,T=T,quem=1 if r>.02 else 0)),dict(flash=.35*r)
# ---- meia hora antes
def b1(t,d,T):
    z=6200-2900*sm(0,d,t)**.8;q=L3(t,d,T,(-1300,-2900,-500,-16,13,8,800),(200,-900,-100,1,-3,-4,820),3300,lzs=[((-500,-2000,1500),'#a8d0ff',1.2,3600)]);return q,lambda q:beco(q,T,antes=lambda q:q.bb(150,0,z,1.,carroF,T=T,quem=1)),{}
def fb(q,T): beco(q,T);q.molha=0.
def b2(t,d,T):   # esperando
    q=L3(t,d,T,(700,-1580,-100,8,0,6,900),(430,-1540,300,1,0,-4,1080),1200,lzs=AZ(1.,200)+[((1500,-1900,900),'#c8f0a0',.9,2200)]);g=dirige(q,t,T,ab=.7*pis(t,.8),yaw=.35*math.sin(t*1.8),ox=.6*sac(t,3,.6),sorri=.1);return q,lambda q:cabine(q,T,g,vel=0.,fora=lambda q:fb(q,T)),{}
def b3(t,d,T):   # a porta abre e bate sozinha
    a=VOZ['n1_1']+W_['n1_1'][PORTA][1];bt=w('n1',BATE);p=sm(a-.1,a+.55,T)*(1-sm(bt-.04,bt+.05,T));k=math.exp(-max(0,T-bt)*7)*(T>=bt);q=L3(t,d,T,(700,-1300,-500,8,-1,6,780),(-250,-1350,650,-3,-1,-3,980),3200,trem=.08+1.2*k,lzs=[((-900,-2200,1500),'#c8f0c0',1.7,3900)]);return q,lambda q:beco(q,T,antes=lambda q:q.bb(330,12*k*math.sin(t*60),3400,1.,carroL,T=T,porta=p,motorista=True,rot=1.2*k*math.sin(t*40))),{}
def tras(q,t,T,g):
    """visto do banco de trás, para a frente"""
    q.amb=(.05,.07,.12);q.neb=('#0a1026',15000.);M.fil='#8ab0ff';M.chz=2800.;beco(q,T);M.chz=1400.;q.molha=0.;K='#2c3040';q.plano(None,(-1290,-2120,0),(1,0,0),(0,0,1),2580,2600,1,'#4a4c5c');[q.plano(None,(s*1290,-2120,0),(0,0,1),(0,1,0),2600,170,1,K) for s in(-1,1)];[q.plano(None,(s*1290,-1330,0),(0,0,1),(0,1,0),2600,1300,1,'#373b4e') for s in(-1,1)];q.plano(None,(-1290,-1250,2500),(1,0,0),(0,1,0),2580,1250,1,'#1c1f2c');[q.plano(None,(x,-2120,2500),(1,0,0),(0,1,0),150,900,1,K) for x in(-1290,1140)];q.bb(60,-1950,2350,.8,espelho,T=T,cena=bancoE(T,.4,0));g()
    q.bb(0,0,1340,1.,lambda c:forma(c,cur([(-300,-930),(0,-990),(300,-930),(320,0),(-320,0)]),'#23262f',[(cur([(60,-1000),(340,-960),(340,20),(140,20)]),'#0c0d14')],1,6,0));q.bb(-560,0,1300,1.,banco);q.bb(560,0,1300,1.,banco)
    def fios(c): [c.drawPath(pol(tubo(cat([(x,-60),(x+18*math.sin(T*1.1+i),l*.5),(x+34*math.sin(T*1.1+i+.6),l)],11),[30,26,18,3])),_t('#0a0e18',a=.93)) for i,(x,l) in enumerate(((20,1500),(70,900),(120,1300),(170,620),(960,700),(1010,1350),(1060,1000)))]
    q.fx.append(lambda c:[c.drawPath(pol(tubo(cat([(x,-60),(x+18*math.sin(T*1.1+i),l*.5),(x+34*math.sin(T*1.1+i+.6),l)],11),[34,30,20,3])),skia.Paint(AntiAlias=True,Color=C(co,.92),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,7))) for i,(x,l) in enumerate(((14,1500),(72,900),(118,1300),(1000,1350),(1058,1000))) for co in('#39424f',)])
def b4(t,d,T):   # ele se vira sorrindo; o sorriso morre
    v=sm(.0,.45,t);u=sm(d*.62,d*.85,t);q=L3(t,d,T,(150,-1550,-250,4,0,-6,950),(-60,-1530,150,0,0,4,1100),1500,lzs=[((100,-1950,500),'#c8f0c0',1.15,2100)]);g=vig(q,t,T,-150+120*v,1560,k=CAIO,y=-1480-40*v,clip=('40_10',700),mov=.7,yaw=-.7+.8*v,ox=.1+.5*u*sac(t,5,.3),sorri=.9*(1-u),boca=.35*pul(t,.35,3.5),medo=.5*u,ab=.75+.25*u,maos=None,refl=RV(0,0,1));return q,lambda q:tras(q,t,T,g),{}
def b5(t,d,T):   # ninguém; só água no banco
    def ag(q): q.bb(0,-770,2560,1.,lambda c:emite(c,lambda c:([c.drawPath(oval(x,y,r,r*.4),_t('#a8d8ff',a=.55)) for x,y,r in((0,0,190),(-150,30,70),(170,36,90),(60,60,60))],[c.drawPath(oval(-60+i*50,60+((T*1.1+i*.3)%1)**1.7*330,5,12),_t('#e0f4ff',a=.8)) for i in range(4)]),(-300,-120,300,460)))
    q=L3(t,d,T,(200,-1750,600,4,9,7,900),(0,-1500,1600,0,17,-4,1000),1500,lzs=[((0,-1950,1800),'#c8f0c0',1.3,2300)]);return q,lambda q:cabine(q,T,None,atras=ag,vel=0.,afunda=.75,volante_=False,fora=lambda q:fb(q,T),base=1.5),{}
# ---- posto
def c1(t,d,T):
    u=sm(0,d*.8,t);q=L3(t,d,T,(1300,-600,-700,17,-7,8,760),(-350,-1700,-100,-4,0,-3,820),3000,lzs=[((-300,-2200,700),'#d8fff4',1.1,3600)]);at,f=anda(q,T,t,'40_10',300,280,-1150,3000,FREN,vai=False,yaw=.4);return q,lambda q:posto(q,T,antes=lambda q:(f(),q.bb(1900-1400*u,0,2700,1.,carroL,T=T,motorista=True,roda=-6*u,ex=1.))),{}
def c2(t,d,T):   # ele olha fixo para o vidro
    q=L3(t,d,T,(-420,-1450,0,-9,0,-7,900),(60,-1540,620,1,0,4,1200),1300,lzs=[((-500,-2100,600),'#d8fff4',1.,2400)]);g=vig(q,t,T,0,1600,k=FREN,y=-1540,clip=('40_10',2420),mov=.6,ab=.95*pis(t,1.3),ox=.45,oy=.1,medo=.35*sm(.4,1.1,t),yaw=.12,refl=[('#c8d4e0',.8,2,4,7,10)],maos=None);return q,lambda q:(posto(q,T),g()),{}
def c3(t,d,T):   # o que ele vê: a testa encostada
    q=L3(t,d,T,(-500,-1500,500,-2,4,5,1100),(-330,-1380,1500,-1,2,-3,1500),2650,trem=.06,lzs=[((-500,-1900,1700),'#d8fff4',.8,2100)]);return q,lambda q:posto(q,T,antes=lambda q:q.bb(100,0,2700,1.,carroL,T=T,quem=1)),dict(cromo=.15)
def janela_(c):
    p=skia.Path();p.addRect(skia.Rect.MakeLTRB(-1700,-1700,1700,1900));h=cur([(-560,-560),(0,-600),(520,-560),(600,-200),(600,330),(0,350),(-600,330),(-600,-300)]);p=skia.Op(p,h,skia.PathOp.kDifference_PathOp);forma(c,p,'#2c3040',(),1,9,0);forma(c,ret(-1700,350,1700,480),'#1c1f2c',(),1,6,0)
def c4(t,d,T):   # bate no vidro, fala
    e=math.exp(-t*9);q=L3(t,d,T,(120,-1540,100,4,0,-6,950),(0,-1550,330,0,0,3,1050),1200,trem=.1+.6*e,lzs=[((-500,-2000,600),'#d8fff4',1.05,2200)]);g=vig(q,t,T,10,1500,k=FREN,y=-1500,clip=('40_10',2420),mov=.8,ab=1.,ox=.5*(math.sin(t*2.6)>0),oy=.1,medo=.45,boca=BL(T,'f0')*1.3,gira=6+3*noi(t*2,4),maos=((-330,130+20*e,0),None),zm=(330,170),abre=(1,1),refl=[('#d8fff4',.8,-6,-8,5,3)]);return q,lambda q:(posto(q,T),g(),q.bb(0,-1500,900,1.,janela_)),{}
def c5(t,d,T):   # os olhos dele vão até o espelho
    v=sm(.12,.2,t);q=L3(t,d,T,(480,-1520,200,1,0,8,1400),(520,-1510,560,0,0,-3,1700),940,lzs=AZ(1.,200)+[((1100,-1900,800),'#d8fff4',.9,1900)]);g=dirige(q,t,T,ab=1.,medo=.75*v,ox=-.55*v,oy=-.6*v,suor=.5);return q,lambda q:cabine(q,T,g,vel=0.,fora=lambda q:(posto(q,T),setattr(q,'molha',0.))),{}
# ---- na estrada
def d1(t,d,T):
    z=1900+2600*(t/d);q=L3(t,d,T,(700,-500,-500,9,-7,-8,820),(-200,-1300,200,-3,-2,5,900),2700,trem=.25,lzs=[((0,-1900,1400),'#a8c0ff',1.7,3600)]);return q,lambda q:rodovia(q,T,6500.,antes=lambda q:q.bb(280,0,z,1.,carroT,T=T,freio=.0)),{}
def d2(t,d,T):
    q=L3(t,d,T,(-240,-1500,-100,0,2,6,950),(-300,-1230,480,0,1,-4,1500),1150,trem=.12,lzs=[((-300,-1700,300),'#a8c0ff',.75,1800)]);return q,lambda q:(rodovia(q,T,6000.),painel(q,T,g=5*noi(T*2,3),cinto=apita(T),esp=bancoE(T,.10,0))),dict(cromo=.1)
def d3(t,d,T):   # atrás dele, uma forma no escuro
    q=L3(t,d,T,(150,-1580,-150,2,0,-6,900),(330,-1540,250,2,0,4,1080),1350,trem=.14,lzs=AZ(.95,200)+[((520,-1150,900),'#ff2a18',.9*apita(T),1100)]);poste(q,T,.45);g=dirige(q,t,T,ab=1.,medo=.9,ox=.12*sac(t,6,.35),oy=.05,suor=.9,clip=('79_73',150));return q,lambda q:cabine(q,T,g,atras=lambda q:q.bb(-20,-1560,2600,1.,velha,t=T,baixa=1.,sil=.80,cobre=1.)),{}
def d4(t,d,T):
    q=L3(t,d,T,(-420,-1600,-200,-3,0,-6,880),(-200,-1480,150,1,0,4,1000),1150,trem=.16,lzs=[((-300,-1700,300),'#a8c0ff',.75,1800)]);return q,lambda q:(rodovia(q,T,6000.),painel(q,T,g=7*noi(T*2.4,3),cinto=apita(T),esp=bancoE(T,.05,1))),{}
def d5(t,d,T):   # a mão cinza fecha o cinto
    cl=w('n3',FECHA)+.12;u=sm(cl-.75,cl,T);k=math.exp(-max(0,T-cl)*8)*(T>cl);q=L3(t,d,T,(260,-1450,1150,4,14,8,1050),(60,-1290,1450,0,14,-3,1250),1100,trem=.1+.5*k,lzs=[((-300,-1750,1700),'#a8c0ff',1.5,2000),((500,-1300,1900),'#ff2a18',.5,1500)])
    def fv(c): forma(c,cur([(-70,-120),(70,-120),(84,130),(-84,130)]),'#1c1f28',[(cur([(20,-130),(100,-130),(100,140),(40,140)]),'#08090e')],1,6,0);forma(c,ret(-44,-40,44,60),'#c8281e',(),1,5,10);k>.05 and emite(c,lambda c:_r(c,0,0,300,'#ff6a50',.6*k),(-300,-300,300,300))
    def ling(c):
        k_=cat([(-60,-90),(-420,-420),(-760,-900)],9);forma(c,pol(tubo(k_,[110]*3)),'#23262f',[(pol(tubo(k_+[20,20],[40]*3)),'#0c0d14')],1,6,0);forma(c,cur([(-90,-120),(60,-60),(84,70),(20,110),(-110,-30)]),'#8a90a0',(),1,5,0);forma(c,pol([(20,50),(76,30),(96,140),(48,150)]),'#d8dce8',(),1,4,3);bracoV(c,(-700,-330),(-520,130),(-190,20),1.35,T);maoV(c,-120,-10,72,.95,T,1,.75)
    return q,lambda q:cabine(q,T,None,atras=lambda q:(q.bb(-30-150*(1-u),-985-190*(1-u),2370,1.,ling),q.bb(60,-840,2360,1.,fv)),afunda=.9,volante_=False,base=1.2,vel=5600.),{}
def e1(t,d,T):   # sussurro, entrando no túnel
    k=sm(.4,1.,t);q=L3(t,d,T,(470,-1500,250,1,0,-7,1500),(520,-1510,520,0,0,3,1750),940,trem=.2,lzs=AZ(.8,200)+[((900,-1950,700),'#ff9040',1.4*k*(.3+.7*passa(T-T0)),2000)]);g=dirige(q,t,T,ab=.95,medo=1.,ox=.06*sac(t,6,.3),oy=.1,suor=1.,boca=BL(T,'s0')*1.1,clip=('79_73',150));return q,lambda q:cabine(q,T,g,tun=k>.5,cor='#ff9040'),{}
# ---- o túnel (sem narração)
Lz=lambda l:[((-300,-1750,250),'#ff9a50',.95*l,1900)]
def t1(t,d,T): l=luzT(T,T0);q=L3(t,d,T,(-330,-1560,-250,-1,-1,-4,860),(-120,-1680,120,1,-1,3,1000),1150,trem=.12,lzs=Lz(l));return q,lambda q:(tunel(q,T-T0,l=l),painel(q,T,g=3*noi(T*2,3),esp=bancoE(T,l,0))),{}
def esp_(t,d,T,quem,a=950,b=1250): l=luzT(T,T0);q=L3(t,d,T,(120,-1930,150,0,0,-5,a),(140,-1940,330,0,0,2,b),1000,trem=.10,lzs=Lz(1.2*l));return q,lambda q:(tunel(q,T-T0,l=l),painel(q,T,maos=False,esp=bancoE(T,l,quem))),{}
def t2(t,d,T): return esp_(t,d,T,(1,2,3)[min(2,int(t/PER))])
def t3(t,d,T): l=luzT(T,T0);q=L3(t,d,T,(500,-1510,450,0,0,5,1900),(520,-1510,560,0,0,-2,2200),940,trem=.3,lzs=[((300,-1800,500),'#ff9a50',1.5*l+.45,1500)]);g=dirige(q,t,T,ab=1.,medo=1.,ox=-.6,oy=-.6,suor=1.,clip=('79_73',150),refl=[('#ffb060',.9*l,-7,-9,6,2.4)]);return q,lambda q:cabine(q,T,g,tun=True,cor='#ff9040',lum=l),{}
def t4(t,d,T): return esp_(t,d,T,0,1100,1200)
def t5(t,d,T):   # não tem ninguém; ele solta o ar
    l=luzT(T,T0)*(1-sm(d-.36,d-.30,t));r=sm(.35,.9,t);q=L3(t,d,T,(80,-1560,-250,1,0,-3,930),(40,-1550,-100,0,0,2,960),1700,trem=.03,lzs=[((100,-1850,350),'#ff9a50',1.8*l+.30,2600)]);g=dirige(q,t,T,ab=1.-.75*sm(.5,.8,t)*(1-sm(1.05,1.15,t)),medo=.8*(1-r),boca=.25*r*(1-sm(.95,1.2,t)),ox=.0-.9*sm(1.3,1.36,t),oy=-.6*(1-sm(.2,.3,t)),suor=.9,y=-1500+26*r);return q,lambda q:cabine(q,T,g,tun=True,cor='#ff9040',lum=l,base=1.5),{}
def t6(t,d,T):   # SUSTO
    u=1-math.exp(-t*16);f=pul(t,.05,9);b=(int(T*30)%3>0);q=livreK(t,d,(-330,-1470,-60,0,0,-10,950),(-330,-1440,60,0,0,8,1050),T,foco=700,trem=1.,vai=.8,lzs=[((-700,-1900,100),'#e8f0ff',1.15*(.45+.55*b),1900),((150,-1100,300),'#ff7a30',.7,1500)]);g=dirige(q,t,T,ab=1.,medo=1.,boca=.9,yaw=-.5,clip=('79_73',150),maos=None)
    return q,lambda q:cabine(q,T,g,tun=True,cor='#ff9040',lum=.6,volante_=False,passag=lambda q:None),None if False else (dict(cromo=.32,flash=.75*f),)
def _t6(t,d,T):
    q,m,(p,)=t6_(t,d,T);u=1-math.exp(-t*16)
    def m2(q): m(q);q.bb(-330+16*math.sin(t*55),-1560+60*u,1350-640*u,1.,velha,t=T,boca=.35+.75*u,gira=7*math.sin(t*37),treme=1.6,cobre=.12,maos=[(-330+30*math.sin(t*40),330,-22,1.35),(350,300,22,1.35)])
    return q,m2,p
t6_=t6
def t6(t,d,T): return _t6(t,d,T)
# ---- depois
def fumaca(q,T,x=0,y=900):
    def f(c):
        r=random.Random(4)
        for i in range(14): u=(T*.35+i/14)%1;c.drawPath(oval(540+x+r.uniform(-60,60)+260*u*math.sin(i+T*.6),y-820*u,60+230*u,50+190*u),_t('#8a94ac',blur=22,a=.20*(1-u)*min(1,u*5)))
    q.fx.append(f)
def g1(t,d,T):
    p=1. if (T%.7)<.36 else .08;q=L3(t,d,T,(-1000,-800,-500,-13,-4,-8,800),(260,-1450,-50,2,0,4,900),2100,lzs=[((-300,-2000,700),'#a8c0ff',1.2,3300),((-900,-800,3000),'#ff9020',1.1*p,2200),((900,-800,3000),'#ff9020',1.1*p,2200)]);at,f=anda(q,T,t,'08_04',30,210,-420,3100,CAIO,medo=.6,suor=.6,ab=.8,yaw=.15)
    def cr(q): q.bb(880,0,3950,1.,poste_,rot=7);q.bb(420,0,3700,1.,carroF,T=T,bat=1.,luz=.55*(math.sin(T*23)>-.6),rot=-3);[q.bb(420+s*830,-700,3650,1.,lambda c:emite(c,lambda c:(_r(c,0,0,620,'#ff9020',.7*p),c.drawPath(oval(0,0,54,40),_t('#ffd890',a=p))),(-620,-620,620,620))) for s in(-1,1)];f()
    fumaca(q,T,60,900);return q,lambda q:(rodovia(q,T,0.,antes=cr),chuvaF(q,T)),{}
def g2(t,d,T):
    q=L3(t,d,T,(1200,-2300,-600,14,7,7,800),(-250,-1400,100,-3,-1,-4,930),2600,lzs=[((-700,-2400,400),'#fff0d0',.75,3600)]);at,f=anda(q,T,t,'40_10',2420,280,-820,2500,LAVA,vai=False,yaw=.5,sorri=.2);molhado(q,T);return q,lambda q:lavajato(q,T,antes=lambda q:(q.bb(420,0,3300,1.,carroL,T=T,espuma=1,luz=0),f())),dict(sat=1.2)
def g3(t,d,T):   # tirando o cabelo do encosto
    u=sm(.2,d,t);q=L3(t,d,T,(-230,-1900,350,-6,4,8,1050),(130,-1720,750,0,2,-3,1150),900,lzs=[((-500,-2100,900),'#fff0d0',.9,2300)])
    X,Y=190+190*u,-1560-150*u
    def tufo(c):
        r=random.Random(8);[forma(c,pol(tubo(cat([(-150+r.uniform(-60,60),-20+r.uniform(-50,60)),(X*.35+r.uniform(-40,40),(Y+1650)*.4+170*(1-u*.5)+r.uniform(-30,50)),(X-10,Y+1650+r.uniform(-24,24)),(X+40+r.uniform(-30,40),Y+1650+200+r.uniform(-30,190))],15),[4,16,17,11,2])),('#e4e8ec','#c4ccd6','#f4f6f6')[i%3],(),1,2.2,0) for i in range(11)]
    A,S,_,_=elenco._P[1]
    def mo(c):
        P_,U,dd,n,ww,p,som=corpo.anat(((760,560),(520,330),(60,40)),corpo.BRACO,(2.2,2.,1.7),1);forma(c,p,'#3aa0c8',[(som,'#1c4a6a')],1,6,0);F=[]
        forma(c,cur([(30,-70),(130,-60),(150,40),(120,110),(40,100),(4,20)]),A,[(cur([(80,-90),(180,-80),(170,130),(90,130)]),S)],1,5,0)
        for j in range(4): forma(c,corpo.une(*corpo.dedo_([(96-j*4,-46+j*38),(20,-58+j*38),(-34,-40+j*34),(-22,-8+j*30)],[50,48,42,34])),A,[(pol([(-60,-30+j*38),(100,-26+j*38),(100,0+j*38),(-60,0+j*38)]),S)],1,4,0)
        forma(c,corpo.une(*corpo.dedo_([(110,-60),(40,-96),(-30,-84)],[54,50,36])),A,(),1,4,0)
    return q,lambda q:(lavajato(q,T),setattr(q,'molha',0.),q.bb(0,40,1750,1.,lambda c:banco(c,'#4a5068')),q.bb(0,-1650,1690,1.,tufo),q.bb(X,Y,1640,1.,mo)),dict(sat=1.2)
def g4(t,d,T):
    q=L3(t,d,T,(200,-1500,250,4,0,-6,1050),(0,-1530,620,0,0,4,1400),1000,lzs=[((-500,-2000,600),'#fff0d0',.72,2200)]);v=sm(.1,.35,t);g=vig(q,t,T,0,1500,k=CAIO,y=-1540,clip=('40_10',300),ab=.8+.2*v,medo=.8*v,oy=.35-.3*v,suor=.3,refl=[('#ffffff',.8,-6,-8,5,3)],maos=None);return q,lambda q:(lavajato(q,T),g()),dict(sat=1.2)
def h1(t,d,T):   # vendido; mas olha a janela da casa
    u=t/d;q=L3(t,d,T,(-900,-1100,-500,-8,-2,-5,800),(150,-1750,300,2,-1,4,960),3000,lzs=[((-600,-2300,200),'#fff0d0',.6,4200)]);at,f=anda(q,T,t,'40_10',300,280,-560,2300,CAIO,costas=True,vai=False);return q,lambda q:fachada(q,T,0.,1.,antes=lambda q:(q.bb(1235,-1240,6150,1.45,velha,t=T,sil=.62,corpo_=False,cobre=.5) if False else q.bb(1080,-1290,6150,1.2,vulto,T=T),q.bb(500+3600*u*u,0,4300,1.,carroL,T=T,luz=0,roda=9*u*u),f())),dict(sat=1.2)
def vulto(c,T): c.save();c.clipPath(ret(-225,-250,225,322),skia.ClipOp.kIntersect,True);c.translate(100,0);velha(c,T,sil=.45,cobre=.4,yaw=-.3);c.restore()
# ---- a cama
def h2(t,d,T):
    q=L3(t,d,T,(1100,-2500,-500,17,12,8,850),(-150,-1900,500,-3,6,-4,1000),2000,lzs=[((-300,-2300,500),'#a8c8ff',.95,2900)]);return q,lambda q:(quartoN(q,T),camaC(q,T,ab=.55*(1-sm(.3,d*.8,t)))),{}
def dn(T): return sm(w('n5',AFUN)-.05,FALA_FIM+.35,T)
def h3(t,d,T): q=L3(t,d,T,(-250,-1500,250,-10,12,-8,1000),(330,-1250,800,3,17,4,1200),1200,lzs=[((500,-2100,900),'#a8c8ff',1.15,2500)]);return q,lambda q:(quartoN(q,T),camaC(q,T,ab=.04,dente=dn(T))),{}
def travess(q,t,T,luz=0.,**A):
    quartoN(q,T,luz);camaC(q,T,**A)
def h4(t,d,T): v=sm(.22,.28,t);q=L3(t,d,T,(-380,-1290,550,0,12,-8,1300),(-400,-1270,900,0,16,3,1500),1200,lzs=[((-800,-1500,1000),'#a8c8ff',1.15,1900)]);return q,lambda q:travess(q,t,T,dente=1.,ab=.04+.96*v,medo=.9*v,ox=.75*sm(.45,.5,t),oy=0.,suor=.4,refl=RV(0,0,1)),{}
def h5(t,d,T):   # acende: ninguém
    l=1. if t>.12 else 0.;q=L3(t,d,T,(-500,-1800,100,-5,6,6,930),(80,-1700,350,2,5,-3,1000),1800,lzs=[((900,-1700,900),'#ffc070',.9*l,3000)]);return q,lambda q:travess(q,t,T,l,dente=1-sm(.1,.13,t),acorda=1.,ab=1.,medo=.7*(1-sm(.7,1.2,t)),ox=.8-.8*sm(.8,.9,t),suor=.4,refl=RV(.8*l,0,1)),{}
def h6(t,d,T):   # respira e apaga
    l=1-sm(d-.12,d-.08,t);q=L3(t,d,T,(-420,-1290,450,0,11,4,1250),(-410,-1280,650,0,13,-2,1350),1350,lzs=[((300,-1500,900),'#ffc070',.95*l,2300),((-800,-1500,900),'#a8c8ff',.35,1900)]);return q,lambda q:travess(q,t,T,l,ab=1-.8*sm(.2,.6,t),medo=0.,boca=.2*sm(.15,.4,t)*(1-sm(.6,.9,t)),ox=0.),{}
def h7(t,d,T):   # escuro; o cinto fecha
    c_=CLI-SUS2+d;v=sm(c_+.10,c_+.16,t);q=L3(t,d,T,(-410,-1280,650,0,13,-2,1350),(-410,-1275,880,0,16,-2,1400),1150,lzs=[((-800,-1500,1000),'#a8c8ff',.62,1900)]);return q,lambda q:travess(q,t,T,0.,dente=1.,ab=.04+.96*v,medo=1.*v,ox=.85*sm(c_+.35,c_+.4,t),refl=RV(0,0,1)),{}
def h8(t,d,T):   # SUSTO
    u=1-math.exp(-t*15);f=pul(t,.04,9);b=(int(T*30)%4>0);q=livreK(t,d,(0,-1700,350,0,0,8,950),(0,-1660,420,0,0,-8,1150),T,foco=500,trem=1.1,vai=.8,lzs=[((-500,-2300,300),'#dfeaff',1.3*(.4+.6*b),2100),((500,-1100,500),'#7ab0ff',.8,1500)])
    return q,lambda q:(quartoN(q,T),q.bb(18*math.sin(t*57),-1840+70*u,1500-700*u,1.,velha,t=T,boca=.45+.75*u,gira=-6+9*math.sin(t*33),treme=1.8,cobre=.10,maos=[(-400,210,-24,1.6),(410,180,24,1.6)])),dict(cromo=.36,flash=.8*f,fade=sm(.86,.98,t))
def preto(t,d,T): pass
def preto1(t,d,T): pass
v0=lambda n,x=0.:VOZ[K_[n]]+x
_ix=lambda n,p:[re.sub(r'[^\wà-ú]','',x[0].lower()) for x in W_[K_[n]]].index(p)
import re
PORTA,BATE,FECHA,AFUN=_ix('n1','porta')+3,_ix('n1','bateu'),_ix('n3','fechar'),_ix('n5','afundou')
ww=lambda n,p,x=-.05:w(n,_ix(n,p))+x
CENAS=[(0,a1),(ww('n0','banco'),a2),(ww('n0','meu',-.12),a3),(ww('n0','eu'),a4),
 (v0('n1',-.15),b1),(ww('n1','numa'),b2),(ww('n1','a',-.12),b3),(ww('n1','só',-.10),b4),(ww('n1','não'),b5),
 (v0('n2',-.2),c1),(ww('n2','o',-.15),c2),(ww('n2','do'),c3),(v0('f0',-.30),c4),(v0('f0')+DUR['f0_0']+.02,c5),
 (v0('n3',-.12),d1),(ww('n3','o',-.10),d2),(ww('n3','eu',-.10),d3),(ww('n3','até'),d4),(ww('n3','escutei'),d5),(v0('s0',-.15),e1),
 (T0,t1),(T2,t2),(T3,t3),(T4,t4),(T5,t5),(SUS1,t6),(PR1,preto1),
 (v0('n4',-.30),g1),(ww('n4','no',-.12),g2),(ww('n4','tirou'),g3),(ww('n4','chumaço',.55),g4),
 (v0('n5',-.2),h1),(ww('n5','só',-.12),h2),(ww('n5','quando'),h3),(FALA_FIM+.40,h4),(FALA_FIM+1.35,h5),(FALA_FIM+2.75,h6),(FALA_FIM+3.75,h7),(SUS2,h8),(SUS2+1.0,preto)]
ENT={}
for _i,(_,_f) in enumerate(CENAS[1:]): ENT[_f.__name__]=('zoom','dir','abre','esq','zoom','baixo','gira','esq','zoom','cima','dir','zoom')[_i%12]
for _k in 'b4 b5 c4 c5 d5 t1 t2 t3 t4 t5 t6 preto1 g1 h4 h5 h6 h7 h8 preto'.split(): ENT[_k]='seco'
GOLPE=[(w(n,_ix(n,p)),f) for n,p,f in(('n0','apito',.06),('n0','trás',.08),('n0','sentado',.08),('n0','sozinho',.09),('n1','bateu',.14),('n1','ninguém',.09),('n2','olho',.08),('n2','trás',.10),('f0','senhora',.08),('n3','apitar',.08),('n3','olhar',.07),('n3','parou',.09),('n3','fechar',.12),('s0','caio',.08),('n4','bati',.08),('n4','cabelo',.10),('n5','ontem',.06),('n5','afundou',.10))]+[(CLI,.10)]
def cena(T): return max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6)
def quadro(T,k=0):
    M.T=T;M.sol=None;M.fil='#ffc890';i=cena(T);a,fn=CENAS[i];d=(CENAS[i+1][0] if i+1<len(CENAS) else FIM)-a;t=T-a
    en=ENT.get(fn.__name__,'seco');sa=ENT.get(CENAS[i+1][1].__name__,'seco') if i+1<len(CENAS) else 'seco';M.corte=(en if i else 'abre',sa);M.lado=1 if i%2 else -1;M.golpe=sum(f*min(1,(T-g)/.05)*math.exp(-(T-g)*4.2) for g,f in GOLPE if T>g)
    if fn in(preto,preto1): return np.zeros((HH,WW,3),np.uint8)
    q,m,p=fn(t,d,T);I=revela(q,m,k);v=lambda e:'zoom' if e in('zoom','abre','gira') else e in('cima','baixo')
    c0=max(0,1-t/.13)**1.5*(.8 if en!='seco' else 0)*(i>0);c1=max(0,1-(d-t)/.10)**1.6*(.7 if sa!='seco' else 0)
    if max(c0,c1)>p.get('chic',0): p['chic']=max(c0,c1);p['vert']=v(en if c0>=c1 else sa)
    p.setdefault('sat',1.30);return fim(I,k,**p)
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='t': print({n:round(v,2) for n,v in VOZ.items()});print([(round(a,2),f.__name__) for a,f in CENAS],round(FIM,2),'curtas',[(f.__name__,round(b[0]-a,2)) for (a,f),b in zip(CENAS,CENAS[1:]) if b[0]-a<.6])
    elif sys.argv[1] in 'vc':
        r=[]
        for x in sys.argv[3:]:
            if sys.argv[1]=='c': i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);u=float(x.split(':')[1]) if ':' in x else .55;x=CENAS[i][0]+(CENAS[i+1][0]-CENAS[i][0])*u
            try: r.append(cv2.resize(quadro(float(x)),(360,640),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((640,360,3),np.uint8))
        cv2.imwrite(B+f'k29/{sys.argv[2]}.jpg',np.hstack(r))
    else:
        for i in range(int(sys.argv[1]),int(sys.argv[4]),int(sys.argv[2])):
            o=B+f'k29/{os.environ.get("SAI","f")}/{i:05d}.jpg'
            if i<int(sys.argv[3]) or os.path.exists(o): continue
            try: cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,93]);os.rename(o[:-4]+'.tmp.jpg',o)
            except Exception: print(i,traceback.format_exc()[-300:],flush=True)
