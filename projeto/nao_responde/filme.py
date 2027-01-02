"""filme.py — "Não Responde", 2D sombrio, 60 fps, 1440x2560. ini passo de ate | v nome t…"""
import sys;sys.path.insert(0,'@RAIZ@/k29')
from base import *
from base import _r,_t,_P
from casa import *
import inferno
import corpo
import elenco,json,os,time
FPS=60;VEL=1.07;W_=json.load(open(B+'k29/w.json'));
SEQ=[('n0_1',.25),('k0_1',.35),('n1_0',.35),('j0_1',.25),('n2_1',.45),('n3_1',1.15),('n4_1',.45),('n5_1',.45),('n6_1',.45),('k1_1',.55),('s0_0',.35),('n7_1',.40),('n8_0',.45),('n9_1',.60),('k2_1',.45),('na_0',.40),('b0_2',.35)]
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
def vig(q,t,T,x,z,k=10,clip=None,maos=None,mov=.55,y=-1500,resp=0,tipo=(0,0),obj=None,gira=0.,pernas=None,medo=0.,vel=1.,zm=None,abre=(1,1),cot=(.55,.9,-.1),**A):
    """o vigia com corpo de captura real; clip=(arquivo, quadro inicial); maos = alvos relativos aos olhos"""
    arq,a0=clip or (('40_10',2420) if k==9 else ('79_73',150) if medo>.55 else ('40_10',300));n=min(300,len(np.load(B+f'cmu/{arq}.npz')['P'])-a0-2);at=corpo.Ator(q,arq,a0,n,x,z,k=k).pose(t*vel+.02);at.fixa(x,y,z-70,mov).treme(T,medo*.7);at.cg=1.;at.gc=gira
    for i,s in enumerate((-1,1)):
        if maos and maos[i] is not None: mx,my,_g=maos[i];at.alcanca(s,(at.P[corpo.HD][0]+mx+12*noi(T*1.3,i+80),y+my+14*noi(T*1.6,i+90),z-(zm[i] if zm else 170)),1.,cot);at.abre[i]=abre[i]
        if obj and i: at.obj[1]=obj;at.abre[1]=0
    at.achata(.35);cb=lambda c:elenco.cabecaG(c,T,k,medo=medo,**A)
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
inferno.tema(2)
FALA_=FALA_FIM;BOTE=FALA_FIM+2.55;FIM=BOTE+1.15
CAIO,LUC,JORGE,BISA,MAE=13,14,17,16,11
def D(q,T,x,y,z,e=1.,**k): q.bb(x,y,z,e,inferno.demo,t=T,pe=-y/e,**k)
def maoC(q,T,u=1.,x=250,y=-1330,z=1500,s=1,e=1.,g=180):
    q.bb(x,y-60*u+190*(1-u),z,e,lambda c:(inferno.bracoD(c,(s*430,120),(s*300,-330),(s*6,-90),1.25,None,None,T),inferno.garraD(c,0,0,g+4*math.sin(T*2),1.0,T,inferno.CD,inferno.CDS,s,.25)))
def anda(q,T,t,arq,a,n,x,z,k,vel=1.,costas=False,ls=None,gira=0.,vai=True,**A):
    """alguém andando ou de pé, no piso, com sombra e reflexo; devolve função que desenha"""
    at=corpo.Ator(q,arq,a,min(n,len(np.load(B+f'cmu/{arq}.npz')['P'])-a-2),x,z,k=k,vira=costas,gira=gira).pose(t*vel+.03)
    if not vai: m=at.P[corpo.HP];at.P=at.P-[m[0]-x,0,m[2]-z]
    ls=ls or LP(z);h=dict(ab=pis(t,.9),refl=RV(0,0,1),yaw=.08*noi(t*1.2,k),medo=0.);h.update(A)
    return at,lambda:at.cena((lambda c:corpo.nuca(c,T,k)) if costas else (lambda c:elenco.cabecaG(c,T,k,**h)),ls,**(dict(costas=True) if costas else {}))
def nacama(q,t,T,k=CAIO,cor='#3a6ab0',y=-1500,quarto_=None,clip=('40_10',300),z=2050,x=0,depois=None,**A):
    """sentado na cama, coberta no colo"""
    quarto_ and quarto_(q);q.bb(0,0,z+420,1.,lambda c:forma(c,cur([(-760,-1180),(0,-1300),(760,-1180),(780,0),(-780,0)]),'#6a3e2c',[(cur([(200,-1340),(860,-1220),(860,20),(420,20)]),'#341a22')],1,6,0))
    q.bb(-10,-860,z+330,1.,lambda c:forma(c,cur([(-400,-170),(0,-210),(400,-170),(420,130),(0,180),(-420,130)]),'#e4e6f2',[(cur([(100,-220),(470,-200),(470,200),(130,190)]),'#8088b4')],1,5,0))
    vig(q,t,T,x,z,k=k,clip=clip,y=y,**(dict(maos=((-250,600,0),(250,610,0)),zm=(110,110),gira=2*noi(t,3))|A))();depois and depois(q)
    S_=mistura(cor,'#0a0820',.58);q.bb(0,0,z-120,1.,lambda c:(forma(c,cur([(-740,-760),(-400,-900),(-120,-960),(160,-940),(430,-890),(740,-760),(780,0),(-760,0)]),cor,[(cur([(60,-990),(840,-860),(840,20),(240,20),(160,-330)]),S_)],1,6,0),[traco(c,p,S_,9) for p in([(-380,-820),(-280,-500),(-330,-160)],[(-60,-900),(20,-420),(-60,-180)],[(300,-840),(260,-460),(360,-180)])]))
Ql=lambda t,d,T,a,b,z=2050,**k:livreK(t,d,a,b,T,foco=z-a[2],**k)
FACE=lambda z=2050,g=.8,x=-420:[((x,-1750,z-800),'#a8c0ff',g,2000)]
# ---- gancho
def a1(t,d,T):   # voando pelo corredor até os olhos acenderem
    u=sm(0,d,t)**1.3;f=sm(.55,.95,t);z=-700+3000*u;q=livreK(t,d,(60*math.sin(t*2),-1500,z,0,0,-7+9*u,820),(60*math.sin(t*2),-1500,z,0,0,-7+9*u,820),T,foco=max(900,4600-z),trem=.18);q.lz((0,-1700,3900),'#ff7a30',1.*f,2400)
    return q,lambda q:(corredor(q,T,lamp=.55*(math.sin(T*47)>.1)*(1-f)),D(q,T,0,-2000,4600,1.,sil=.55*(1-f),fogo=f,boca=.08+.25*sm(1.1,d,t),maos=None)),dict(cromo=.25)
def a2(t,d,T):   # gente jovem andando na cidade
    q=livreK(t,d,(-420,-1250,-420,-5,-5,-6,800),(260,-1400,-60,3,-2,4,900),T,foco=2100,vai=.7,lzs=[((-300,-2100,900),'#ffc0e0',1.05,2700)])
    A=[anda(q,T,t,'08_04',30,200,x,z,k,sorri=s) for x,z,k,s in((620,4300,12,.2),(-520,3900,LUC,.5),(420,3300,15,.5),(-60,2900,CAIO,.4))]
    return q,lambda q:rua(q,T,0.,antes=lambda q:[f() for _,f in A]),{}
def a3(t,d,T):   # olhos abrem de uma vez
    v=sm(.28,.36,t);q=Ql(t,d,T,(-80,-1500,1080,-2,0,10,1500),(0,-1510,1330,0,0,-3,1750),lzs=FACE(g=1.1),trem=.1);return q,lambda q:nacama(q,t,T,quarto_=lambda q:quarto(q,T),ab=1.*v,ox=.6*v*sac(t,4,.4),medo=.8*v,refl=RV(0,0,1),suor=.6),{}
def a4(t,d,T):   # senta na cama; quarto inteiro
    s=1-sm(.0,.5,t);q=Ql(t,d,T,(800,-2300,-100,18,9,9,950),(250,-1700,700,6,3,-3,1100),lzs=FACE(g=.6));return q,lambda q:nacama(q,t,T,y=-1500+520*s,quarto_=lambda q:quarto(q,T,porta=.8),yaw=.25,ox=.7,medo=.5,refl=RV(0,0,1),clip=('40_10',2860),mov=.8),{}
def a5(t,d,T):   # a casa vista de fora
    u=t/d;q=livreK(t,d,(1200-1500*u,-900-700*u,-700+2600*u,8-10*u,-4,6-8*u,900),(1200-1500*u,-900-700*u,-700+2600*u,8-10*u,-4,6-8*u,900),T,foco=5200,vai=0.);return q,lambda q:fachada(q,T,sm(.5,1.1,t)),{}
def a6(t,d,T):
    q=livreK(t,d,(-160,-1850,700,-4,1,9,1150),(20,-1980,1150,0,0,-4,1300),T,foco=1100,trem=.12,lzs=[((-500,-2300,1400),'#ff9050',.6,2100)]);return q,lambda q:cozD(q,T,0.,pia=False,antes=lambda q:D(q,T,0,-1950,2300,1.,boca=.06+.5*sm(.35,d,t),gira=7*math.sin(t*2.2),maos=[(-430,430,-12,1.),(430,430,12,1.)])),dict(cromo=.4)
# ---- a primeira noite
def voa(t,d,a,b,e=1.2):
    """câmera que nunca para: mesma cena, percurso inteiro no tempo todo"""
    u=(t/d)**e;return tuple(x+(y-x)*u for x,y in zip(a,b))
def folhas(q,T,cor=('#c8863a','#8a4a2c','#e0b050'),n=26,v=900):
    def f(c):
        r=random.Random(9)
        for i in range(n): k=r.uniform(.6,1.5);x=(r.random()*1500+T*v*k)%1500-200;y=r.uniform(100,1850)+60*math.sin(T*3*k+i);a=T*5*k+i;w=16*k;c.save();c.translate(x,y);c.rotate(math.degrees(a));c.scale(1,.35+.65*abs(math.sin(a*1.3)));c.drawPath(cur([(-w,0),(0,-w*.5),(w,0),(0,w*.5)]),tin(cor[i%3],a=.9));c.restore()
    q.fx.append(f)
def b1(t,d,T):   # corredor: a voz vem da cozinha; alguém cruza lá no fundo
    P_=voa(t,d,(-330,-900,-600,-5,-6,-14,780),(120,-1650,3000,1,0,7,960));q=livreK(t,d,P_,P_,T,foco=max(1200,5600-P_[2]),vai=0.,trem=.12);x=-280+560*(t/d);at,f=anda(q,T,t,'08_04',20,220,x,6300+900*(t/d),MAE,costas=True,vai=False,gira=32)
    return q,lambda q:(corredor(q,T,ff=1.15+.2*math.sin(T*9),abre=(35*sm(1.,2.4,t),0,0),luzes=('#ffa860',None,None)),f()),{}
def b2(t,d,T): q=Ql(t,d,T,(-300,-1450,700,-8,0,-6,1050),(-40,-1500,1050,-1,0,4,1150),lzs=FACE(g=1.));return q,lambda q:nacama(q,t,T,quarto_=lambda q:quarto(q,T,porta=.6),yaw=.15,ox=.1,oy=0,medo=.35,refl=RV(0,0,1)),{}
def b3(t,d,T):   # os dois na frente de casa, de dia
    q=livreK(t,d,voa(t,d,(1500,-600,900,33,-8,9,800),(-260,-1600,500,-4,-1,-5,1000)),voa(t,d,(1500,-600,900,33,-8,9,800),(-260,-1600,500,-4,-1,-5,1000)),T,vai=0.,foco=2300,lzs=[((-600,-2300,300),'#fff0d0',.7,4600)]);A=[anda(q,T,t,'08_04',30+j,200,x,z,k,sorri=.6,yaw=y,ls=[((-1200,-7000,z-2500),.5)]) for j,x,z,k,y in((0,-400,4500,MAE,.2),(14,360,4250,CAIO,-.2))]
    folhas(q,T,('#7ac05a','#4a9a4a','#e0d060'),18,700);return q,lambda q:fachada(q,T,0.,1.,antes=lambda q:[f() for _,f in A]),dict(sat=1.2)
def b4(t,d,T):   # a cozinha acesa em azul no fim, alguém de costas na pia
    u=sm(0,d,t);q=livreK(t,d,(100,-1700,1200+2600*u,0,1,8-10*u,900),(100,-1700,1200+2600*u,0,1,8-10*u,900),T,foco=3600,vai=0.,trem=.08);return q,lambda q:(corredor(q,T,ff=1.2),anda(q,T,t,'40_10',2420,280,0,6700,MAE,costas=True,vai=False)[1]()),{}
def b5(t,d,T): q=Ql(t,d,T,(200,-1500,950,5,0,8,1150),(0,-1500,1200,0,0,-3,1250),lzs=FACE(g=1.));return q,lambda q:nacama(q,t,T,quarto_=lambda q:quarto(q,T,porta=1.),yaw=.22,ox=.5,clip=('40_10',700),boca=BL(T,'j0')*1.3,ab=.55,medo=0.,sorri=.1,refl=RV(0,0,1)),{}
def b6(t,d,T):   # anda pelo corredor, a porta da mãe está aberta
    q=livreK(t,d,(-300,-1300,-500,-5,-3,-6,900),(180,-1450,250,3,-1,4,1000),T,foco=2600,vai=.6,lzs=[((200,-2200,900),'#a8c0ff',.95,2600)]);at,f=anda(q,T,t,'08_04',20,220,60,3700,CAIO,ab=.6*pis(t,.6),yaw=.1);return q,lambda q:(corredor(q,T,abre=(75,0,0),luzes=('#ffa860',None,None)),f()),{}
def b7(t,d,T):   # ela dormindo
    q=livreK(t,d,(-700,-1900,-300,-12,8,-7,950),(60,-1650,850,1,8,3,1100),T,foco=2100,vai=.7,lzs=[((-300,-1900,900),'#ffc090',.8,2500)]);return q,lambda q:(quarto(q,T,pal=1),cama(q,T,cor='#a85a6a',quem=MAE)),{}
def b8(t,d,T):   # então quem está na cozinha?
    v=sm(.10,.3,t);q,=[livreK(t,d,(60,-1520,900,0,0,-9,1300),(0,-1530,1250,0,0,4,1500),T,foco=900,trem=.25,lzs=[((-420,-1900,1000),'#a8c0ff',1.,2000),((420,-1500,1500),'#ff7a30',.9*v,1500)])];g=vig(q,t,T,0,2050,k=CAIO,y=-1540,clip=('79_73',150),medo=1.*v,ab=1.,ox=.75*v,oy=0.,suor=.8*v,refl=RV(0,.9*v,1))
    return q,lambda q:(corredor(q,T,ff=1.3),D(q,T,330,-2000,5400,1.,sil=.3,fogo=v,asas=False,maos=None),g()),dict(cromo=.3)
# ---- de manhã
def xic(c): forma(c,pol([(-60,-70),(60,-70),(48,60),(-48,60)]),'#e8e0d0',[(pol([(16,-80),(70,-80),(70,70),(26,70)]),'#a89a98')],1,5,10);[traco(c,[(x,-90),(x+14*math.sin(M.T*2+x),-140),(x-10,-200)],'#ffffff',5) for x in(-20,18)] if not M.aux else 0
def c1(t,d,T):
    q=livreK(t,d,voa(t,d,(-800,-1200,-250,-23,-5,-9,850),(330,-1560,330,9,0,5,1100)),voa(t,d,(-800,-1200,-250,-23,-5,-9,850),(330,-1560,330,9,0,5,1100)),T,vai=0.,foco=1300,lzs=[((-500,-2000,700),'#fff0d0',.75,2200)]);g=vig(q,t,T,60,1500,k=CAIO,y=-1540,clip=('18_08',596),sorri=.95,boca=.2+.35*abs(math.sin(t*9)),ab=.6,gira=5*math.sin(t*5),medo=0.,refl=RV(0,0,1),maos=(None,(210,420,0)),zm=(200,260),abre=(1,0));A=anda(q,T,t,'40_10',2420,280,-560,2350,MAE,vai=False,yaw=.3,sorri=.1)
    return q,lambda q:cozD(q,T,antes=lambda q:(A[1](),g(),q.bb(280,-1140,1230,1.,xic)),pia=False),dict(sat=1.2)
def mpia(q,t,T,x=0,z=1650,**A): return vig(q,t,T,x,z,k=MAE,y=-1560,clip=('18_08',596),refl=RV(0,0,1),**A)
def prato(c): forma(c,oval(0,0,150,150),'#eef0f4',[(cur([(20,-160),(170,-160),(170,160),(60,160),(90,0)]),'#98a8bc')],1,6,0);c.drawPath(oval(0,0,96,96),tin('#d8e0ea')) if not M.aux else 0
def c2(t,d,T):   # o prato escapa da mão
    v=max(0,t-.28);y=min(700,2600*v*v);q=livreK(t,d,(260,-1500,-250,6,0,6,950),(20,-1420,60,0,0,-3,1050),T,foco=1500,lzs=[((-500,-2000,700),'#fff0d0',.7,2200)]);g=mpia(q,t,T,medo=.8*sm(.1,.3,t),ab=1.,oy=.3-.3*sm(.1,.3,t),ox=.1,boca=.12,maos=((-170,470-60*sm(.28,.5,t),0),(170,470-60*sm(.28,.5,t),0)),zm=(220,220))
    return q,lambda q:cozD(q,T,antes=lambda q:(g(),y<650 and q.bb(0,-1080+y,1380,1.,prato,rot=60*v))),dict(sat=1.2)
def c3(t,d,T):   # quebra na pia
    q=livreK(t,d,(-260,-1900,250,-9,42,-9,1000),(40,-1750,480,0,44,4,1100),T,foco=1000,trem=.5*pul(t,.06,6),lzs=[((-300,-2000,500),'#fff0d0',.8,2200)]);u=min(1,max(0,t-.05)*5)
    def cac(c):
        r=random.Random(5)
        for i in range(9):
            a=i*.7+r.random()*.4;p=u*(90+190*r.random())+30;x,y=math.cos(a)*p,math.sin(a)*p*.7-120*math.sin(min(1,t*2.6)*math.pi)*r.random();b=a+u*r.uniform(-2,2);forma(c,pol([(x+math.cos(b+j)*r.uniform(50,100),y+math.sin(b+j)*r.uniform(40,80)) for j in(0,1.7,3.6)]),'#eef0f4',(),1,5,0)
    return q,lambda q:(cozD(q,T,pia=False),pia_(q,T,760),q.bb(0,-930,1030,1.,cac)),dict(sat=1.2)
def c4(t,d,T):
    q=livreK(t,d,(-100,-1540,420,-2,0,-8,1250),(0,-1560,780,0,0,3,1700),T,foco=1100,lzs=[((-500,-2000,700),'#fff0d0',.7,2200)]);g=mpia(q,t,T,medo=.95,ab=1.,ox=.15*sac(t,3),oy=0.,suor=.6,boca=BL(T,'n3')*.8,maos=None);return q,lambda q:cozD(q,T,antes=lambda q:g()),dict(sat=1.15)
def c5(t,d,T):   # o riso morre; a sombra passa na janela
    u=sm(.05,.7,t);q=livreK(t,d,(200,-1530,450,4,0,7,1200),(0,-1540,700,0,0,-3,1400),T,foco=850,lzs=[((-500,-2000,700),'#fff0d0',.7-.35*u,2200)]);g=vig(q,t,T,130,1500,k=CAIO,y=-1560,clip=('40_10',300),sorri=.8*(1-u),medo=.7*u,ab=.7+.3*u,ox=-.1,refl=RV(0,.8*u,1))
    return q,lambda q:cozD(q,T,antes=lambda q:(D(q,T,-430,-2050,2850,.9,sil=.85,fogo=u,asas=False,maos=None),g()),pia=False),dict(sat=1.2-.3*u,cromo=.25*u)
# ---- o pacto
SOL_=[((-900,-2100,900),'#ffb060',1.0,3000)]
def d1(t,d,T):
    q=livreK(t,d,voa(t,d,(-1700,-450,300,-27,-9,-8,800),(900,-1500,300,14,-2,5,960)),voa(t,d,(-1700,-450,300,-27,-9,-8,800),(900,-1500,300,14,-2,5,960)),T,vai=0.,foco=2700,lzs=SOL_+[((-500,-2200,2100),'#ffc080',.95,2600)],fx='#ffb060');at,f=anda(q,T,t,'08_04',20,230,-100,4300,BISA,ls=[((-900,-5200,7000),.5)],ab=.7,medo=.2,yaw=.15);folhas(q,T,v=1300);return q,lambda q:fazenda(q,T,antes=lambda q:f()),{}
def d2(t,d,T):   # terra seca escorrendo da mão
    q=livreK(t,d,(-150,-1100,100,-4,6,8,1100),(60,-1300,420,0,2,-3,1150),T,foco=1100,lzs=SOL_,fx='#ffb060');g=vig(q,t,T,0,1500,k=BISA,y=-1560,clip=('40_10',2420),ab=.6,oy=.6,pit=.25,medo=.45,suor=.5,refl=[('#ff9a40',.9,3,8,8,4)],maos=(None,(60,470,0)),zm=(200,300),abre=(1,1))
    def terra(c): r=random.Random(3);[(lambda y,x:c.drawPath(oval(x,y,r.uniform(5,14),r.uniform(5,12)),tin('#7a4a2c')))(((r.random()+t*1.6)%1)**1.6*1000,r.uniform(-60,60)) for _ in range(60)]
    return q,lambda q:(fazenda(q,T),g(),q.bb(70,-1080,1190,1.,terra)),{}
def d3(t,d,T):   # noite: ele sai do chão na frente do velho
    u=sm(0,d*.8,t);q=livreK(t,d,(-500,-800,-400,-6,-10,-8,850),(300,-1000,250,3,-12,5,900),T,foco=2600,trem=.35,lzs=[((200,-900,1500),'#ff6a20',1.6*u,3200)],fx='#ff9050');at,f=anda(q,T,t,'40_10',300,280,-420,1700,BISA,costas=True,vai=False)
    return q,lambda q:(fazenda(q,T,1.,antes=lambda q:([q.bb(x,0,z,1.,fogoP,t=T+x,f=u) for x,z in((-900,3300),(800,3400),(1500,3000))],D(q,T,350,-2350+1700*(1-u),3000,1.25,fogo=u,boca=.1+.2*u,gira=5*math.sin(t*2),maos=[(-560,250,-20,1.1),(560,250,20,1.1)]),f())),),dict(cromo=.2)
def d4(t,d,T): q=livreK(t,d,(140,-2100,600,2,0,9,1050),(0,-2230,1050,0,0,-5,1250),T,foco=1700,trem=.15,lzs=[((-500,-2500,1500),'#ff8a40',.7,2300)],fx='#ff9050');return q,lambda q:fazenda(q,T,1.,antes=lambda q:D(q,T,0,-2200,2600,1.1,boca=.1+.4*abs(math.sin(t*4)),gira=6*math.sin(t*2.5),maos=[(-430,430,-12,1.),(430,430,12,1.)])),dict(cromo=.35)
def d5(t,d,T):   # retratos pegando fogo, um por geração
    u=t/d;q=livreK(t,d,(200-430*u,-1650,-300+3000*u,-24+44*sm(.3,.8,u),0,8-14*u,850),(200-430*u,-1650,-300+3000*u,-24+44*sm(.3,.8,u),0,8-14*u,850),T,foco=1500,vai=0.,trem=.1);return q,lambda q:corredor(q,T,lamp=.25,fogo=sm(.0,.5,t)),dict(cromo=.15)
def d6(t,d,T):   # o irmão dorme, a sombra passa na parede
    q=livreK(t,d,(700,-2100,-300,13,7,8,900),(-100,-1750,600,-2,4,-4,950),T,foco=2100,vai=.7,lzs=[((-300,-1900,900),'#ff9ae0',.8,2400)]);return q,lambda q:(quarto(q,T,pal=2,led=1.),D(q,T,900-1500*t/d,-2000,2560,.95,sil=.92,fogo=.35,maos=None),cama(q,T,cor='#3a5a6a',quem=LUC)),{}
# ---- tio Jorge
def e1(t,d,T):
    q=livreK(t,d,(-500,-2300,-500,-6,9,-6,850),(200,-1700,300,2,3,4,950),T,foco=2600,vai=.7);at,f=anda(q,T,t,'08_04',20,220,40,1500,JORGE,costas=True);return q,lambda q:estrada(q,T,antes=lambda q:f()),{}
def e2(t,d,T):   # ele para e responde
    v=sm(.5,.8,t);q=livreK(t,d,(-260,-1500,350,-6,0,-7,1100),(0,-1530,700,0,0,4,1300),T,foco=1000,lzs=[((-450,-1950,700),'#a8c0ff',1.1,2100),((500,-1500,1000),'#ff7a30',1.1*v,1700)]);g=vig(q,t,T,-60,1600,k=JORGE,y=-1550,clip=('79_73',150),ab=.8+.2*v,medo=.8*v,ox=.75*v,boca=.35*pul(t,.15,5),suor=.5*v,refl=RV(0,.9*v,1))
    return q,lambda q:estrada(q,T,antes=lambda q:(D(q,T,520,-2050,3000,1.05,sil=.5*(1-v),fogo=v,boca=.1+.3*v,maos=None),g())),dict(cromo=.2*v)
def e3(t,d,T):   # a mentira: cidade grande, ônibus chegando
    u=t/d;q=livreK(t,d,(-900,-700,-600,-9,-8,-6,760),(200,-1300,100,2,-5,4,860),T,foco=2600,vai=.6,lzs=[((-700,-2100,2300),'#ffd0e8',1.3,2700),((-600,-1900,200),'#ffd0e8',1.1,2300)]);at,f=anda(q,T,t,'08_04',30,220,-420,3700,JORGE,sorri=.6,yaw=.1);return q,lambda q:rua(q,T,1.,onibus=7200-3300*u,antes=lambda q:f()),{}
def e4(t,d,T):   # a verdade: só ficaram as pegadas
    q=livreK(t,d,(200,-2200,-300,3,18,7,850),(-60,-1000,1600,0,2,-4,950),T,foco=1900,vai=.7,trem=.06,lzs=[((0,-600,2300),'#ff6a20',.8,2500)],fx='#ff9050')
    def tenis(c): forma(c,cur([(-130,0),(-140,-80),(-60,-150),(0,-90),(110,-60),(160,0)]),'#e8e4dc',[(cur([(20,-160),(170,-80),(170,10),(-20,10)]),'#8a7a98')],1,6,0);forma(c,pol([(-140,-14),(160,-14),(160,16),(-140,16)]),'#d84a3a',(),1,5,4)
    return q,lambda q:estrada(q,T,brasas=.7+.3*math.sin(T*9),antes=lambda q:q.bb(230,-10,2900,1.35,tenis,rot=-14)),{}
# ---- toda noite
def f1(t,d,T):   # corre na chuva olhando para trás
    u=t/d;q=livreK(t,d,(-500,-1000,900-1150*u,8,-5,-9,850),(-500+560*u,-1300,900-1150*u,8-10*u,-4,-9+14*u,880),T,foco=2300,vai=0.,trem=.6,lzs=[((-300,-2100,2500),'#ffc8e0',1.5,2900),((-400,-2000,1300),'#ffd8e8',1.7,3000)]);at,f=anda(q,T,t,'09_01',0,72,0,4600,CAIO,vel=.68,medo=.95,ab=1.,ox=.8*(math.sin(t*4)>0),boca=.3,suor=.8);return q,lambda q:rua(q,T,1.,antes=lambda q:(D(q,T,300,-2100,6600,1.2,sil=.4,maos=None),f())),dict(cromo=.2)
def f2(t,d,T): u=t/d;q=livreK(t,d,(-900+300*u,-1100,1500+1500*u,-1,-3,-5+6*u,900),(-900+300*u,-1100,1500+1500*u,-1,-3,-5+6*u,900),T,foco=4000,vai=0.);return q,lambda q:fachada(q,T,.6+.4*math.sin(T*7)),{}
def f3(t,d,T):   # na cozinha, por trás da pia
    q=livreK(t,d,(500,-1200,-400,9,-6,9,900),(-60,-1600,350,-1,-2,-4,1000),T,foco=2000,vai=.6,trem=.08,lzs=[((-400,-2200,1200),'#ff9050',.45,2200)]);return q,lambda q:cozD(q,T,0.,antes=lambda q:D(q,T,80,-1900+60*math.sin(t*3),2150,1.,boca=.12+.2*abs(math.sin(t*5)),gira=-16+18*sm(.2,.9,t),maos=[(-480,560,-10,1.05),(460,560,10,1.05)])),dict(cromo=.2)
def f4(t,d,T):   # no corredor, cada clarão mais perto
    k=min(2,int(t/d*3));z=(4700,3000,1700)[k];x=(-160,150,0)[k];u=(t/d*3)%1;l=math.exp(-u*3.)
    q=livreK(t,d,(-60,-1500,-450,-1,0,-4,900),(50,-1600,0,0,-1,4,950),T,foco=z,trem=.25+.2*k,lzs=[((-200,-2300,z-1100),'#dfe8ff',2.4*l,3000)]);return q,lambda q:(corredor(q,T,ff=.8),D(q,T,x,-2000,z,1.,sil=.2*(1-l),boca=.06+.15*k,gira=(-8,9,-5)[k],maos=[(-330,320,-20,1),(330,260,20,1)] if k%2 else [(-450,500,-8,1),(430,430,16,1)])),dict(flash=.35*l if u<.3 else 0,cromo=.3)
def f5(t,d,T):   # do lado de dentro: luz de brasa por baixo da porta
    q=livreK(t,d,(-420,-1900,-500,-8,-2,-6,900),(100,-900,700,2,-1,4,1000),T,foco=2300,vai=.7,trem=.05);v=.6+.4*math.sin(T*5)
    som=lambda c:[c.drawPath(cur([(x-70,-26),(x+70,-26),(x+190,150),(x-150,150)]),tin('#060208',a=.8)) for x in(-190+30*math.sin(t*2),180+30*math.sin(t*2))]
    return q,lambda q:(quartoP(q,T,0.,vao=v),q.bb(0,-6,2250,1.,som)),{}
def f6(t,d,T):   # do outro lado: a cara encostada na madeira
    q=livreK(t,d,(-300,-1800,500,-9,0,-10,1100),(-40,-1880,850,-2,0,5,1250),T,foco=1300,trem=.12,lzs=[((-500,-2200,1000),'#ff9050',.75,2100)])
    def m(q):
        corredor(q,T,ff=.8);D(q,T,-120,-1880,2150,1.,boca=.05+.1*abs(math.sin(t*3)),gira=20+3*math.sin(t*2),maos=[(-480,300,-10,1.),(330,120,14,1.05)]);q.plano(None,(330,-2600,1500),(.5,0,.866),(0,1,0),1200,2600,1,'#8a4a34');[q.plano(None,(330+x*.5,y,1497+x*.866),(.5,0,.866),(0,1,0),420,h,1,'#5a2c26') for x in(140,680) for y,h in((-2400,900),(-1300,1050))]
        q.bb(350,-1560,1480,.95,lambda c:inferno.garraD(c,0,0,-90+4*math.sin(T*3),1.,T,inferno.CD,inferno.CDS,1,.4))
    return q,m,dict(cromo=.25)
def f7(t,d,T):   # a porta abre uma fresta
    a=52*sm(.3,1.9,t);q=livreK(t,d,(900,-1450,-200,17,0,7,950),(980,-1650,600,20,0,-4,1050),T,foco=1600,vai=.8,trem=.12,lzs=[((300,-1900,2050),'#ff9050',1.5*sm(.5,1.4,t),1900),((900,-1900,900),'#8ab0ff',.7,2600)]);return q,lambda q:(quartoP(q,T,a,vao=.5,atras=lambda q:D(q,T,110,-1760,2800,.95,boca=.06+.6*BL(T,'k1'),gira=-10,maos=None)),q.bb(520,-1420+300*(1-sm(.9,1.3,t)),2235,.8,lambda c:sm(.9,1.3,t)>.02 and inferno.garraD(c,0,0,-90+5*math.sin(T*3),1.,T,inferno.CD,inferno.CDS,1,.45))),dict(cromo=.3)
# ---- com medo
MED=dict(clip=('79_73',150),medo=1.,suor=.9,refl=RV(0,.7,1))
def g1(t,d,T): q=Ql(t,d,T,(240,-1650,750,6,-2,8,1050),(0,-1530,1000,0,0,-4,1150),trem=.25,lzs=FACE(g=.9)+[((500,-1500,1500),'#ff7a30',.6,1500)]);return q,lambda q:nacama(q,t,T,quarto_=lambda q:quarto(q,T,porta=.5),boca=BL(T,'s0')*1.3,ab=.95,ox=.5*sac(t,3,.4),oy=.1,**MED),{}
def g2(t,d,T): q=Ql(t,d,T,(-40,-1540,1330,0,0,7,1750),(0,-1545,1480,0,0,-3,2100),trem=.3,lzs=FACE(g=1.)+[((500,-1500,1500),'#ff7a30',.6,1500)]);return q,lambda q:nacama(q,t,T,quarto_=lambda q:quarto(q,T,porta=.5),boca=BL(T,'s0')*1.3,ab=.25+.75*(math.sin(t*5)>-.3),ox=.6*sac(t,8,.32),oy=0.,**MED),{}
def g3(t,d,T):   # travesseiro apertado nos ouvidos
    def tv(c): forma(c,cur([(-330,-40),(-300,-250),(-120,-330),(120,-330),(300,-250),(330,-40),(290,170),(200,190),(190,-20),(120,-190),(-120,-190),(-190,-20),(-200,190),(-290,170)]),'#e4e6f2',[(cur([(60,-350),(360,-280),(360,200),(190,200),(220,-40),(130,-210)]),'#8088b4')],1,6,0)
    q=Ql(t,d,T,(-500,-2200,400,-12,11,-10,1000),(80,-1600,850,1,1,5,1100),trem=.15,lzs=FACE(g=.95),vai=.7);return q,lambda q:nacama(q,t,T,quarto_=lambda q:quarto(q,T,porta=.4),ab=.08+.7*(math.sin(t*2.4)>.6),maos=((-270,60,0),(270,60,0)),zm=(230,230),cot=(1.,.5,-.1),abre=(0,0),gira=6*math.sin(t*2.2),depois=lambda q:q.bb(0,-1500,1880,1.,tv,rot=6*math.sin(t*2.2)),**{**MED,'refl':RV(0,0,1)}),{}
def g4(t,d,T):   # riscos na parede, um por noite
    u=t/d;q=livreK(t,d,(-900+1250*u,-1500-300*u,-250+850*u,-14+17*u,0,-9+14*u,950),(-900+1250*u,-1500-300*u,-250+850*u,-14+17*u,0,-9+14*u,950),T,foco=1300,vai=0.,lzs=[((-300+500*u,-2500,-100),'#ffd090',.8,3600)]);n=int(118+22*u)
    def ris(c):
        for i in range(n): r=random.Random(i);b=i%5;gx=-1280+(i//5%7)*400;gy=-560+(i//35)*300;P=[(gx+b*52+r.uniform(-7,7),gy+r.uniform(-14,14)),(gx+b*52+r.uniform(-9,9),gy+190+r.uniform(-14,14))] if b<4 else [(gx-40,gy+160),(gx+220,gy+30)];traco(c,P,'#0c1430',22);traco(c,[(x-5,y) for x,y in P],'#c8d4f0',9)
    at=corpo.Ator(q,'40_10',300,280,700,1150,k=CAIO,vira=True).pose(t);m=at.P[corpo.HP];at.P=at.P-[m[0]-420,0,m[2]-1180];at.alcanca(1,(180+30*math.sin(t*14),-1700+80*math.sin(t*14),1640),1.);at.abre[1]=0
    return q,lambda q:(quarto(q,T,z1=1700),q.plano(None,(-1700,-2900,1680),(1,0,0),(0,1,0),3400,2900,1,'#3a5a94'),q.bb(0,-1650,1675,1.,ris),at.cena(lambda c:corpo.nuca(c,T,CAIO),LP(1150),costas=True)),{}
# ---- a festa
def h1(t,d,T):
    q=livreK(t,d,(-800,-2300,-600,-11,6,-8,830),(300,-1450,200,3,-1,4,950),T,foco=2100,vai=.65,lzs=[((-300,-2200,900),'#ffd8a0',.95,2800)],fx='#ffd890');A=[anda(q,T,t,'40_10',a,280,x,z,k,vai=False,sorri=.9,boca=.25*abs(math.sin(t*8+x)),yaw=y) for a,x,z,k,y in((2420,-760,2350,15,.2),(600,820,2300,LUC,-.2))]+[anda(q,T,t,'18_08',596,280,30,1900,CAIO,vai=False,sorri=.95,boca=.3)]
    return q,lambda q:(quintalF(q,T),[f() for _,f in A],confete(q,T,T-t+.1)),{}
def h2(t,d,T):   # o abraço
    u=sm(0,.5,t);q=livreK(t,d,(-420,-1560,300,-10,0,-7,1050),(150,-1540,560,3,0,4,1150),T,foco=1150,vai=.7,lzs=[((-450,-2000,500),'#ffd8a0',.75,2300)],fx='#ffd890');g=vig(q,t,T,130,1700,k=CAIO,y=-1650,clip=('40_10',300),sorri=.7,ab=.12,gira=-8*u,medo=0.,refl=RV(0,0,1),maos=(None,(60,600,0)),abre=(1,1));m_=vig(q,t,T,-190+60*u,1560,k=MAE,y=-1440,clip=('40_10',2420),sorri=.3,ab=.10,gira=10*u,yaw=.25,suor=.8,medo=0.,maos=(None,(330,300,0)),zm=(100,60),abre=(1,1))
    return q,lambda q:(quintalF(q,T),g(),m_()),{}
def h3(t,d,T):   # os três rindo; longe, no escuro, duas brasas
    v=sm(.5,1.1,t);q=livreK(t,d,(260,-1500,300,5,0,6,1000),(-250,-1560,500,-8,0,-4,1050),T,foco=1200+500*v,vai=.6,lzs=[((-300,-2000,700),'#ffd8a0',.95,2300)],fx='#ffd890');A=[vig(q,t,T,x,z,k=k,y=y,clip=c,sorri=.9-.0*v,ab=.75,boca=.2*abs(math.sin(t*7+x)),medo=0.,refl=RV(0,0,1),maos=None) for x,z,k,y,c in((-420,1900,LUC,-1600,('40_10',600)),(-60,1650,CAIO,-1570,('18_08',596)))]
    return q,lambda q:(quintalF(q,T),D(q,T,900,-2000,4700,1.15,sil=.25,fogo=v,maos=None),[f() for f in A]),dict(cromo=.2*v)
# ---- a última noite
def i1(t,d,T): u=t/d;q=livreK(t,d,(-2300+700*u,-5200+1500*u,-600,-1,-3+8*u,5-5*u,900),(-2300+700*u,-5200+1500*u,-600,-1,-3+8*u,5-5*u,900),T,foco=6000,vai=0.);return q,lambda q:fachada(q,T,0.),{}
def i2(t,d,T): v=sm(.25,.4,t);q=Ql(t,d,T,(120,-1520,900,3,0,-8,1150),(0,-1520,1280,0,0,4,1500),lzs=FACE(g=1.),trem=.1);return q,lambda q:nacama(q,t,T,quarto_=lambda q:quarto(q,T),y=-1500+240*(1-v),ab=v,ox=0.,oy=0.,medo=.8*v,suor=.4,refl=RV(0,0,1),clip=('79_73',150)),{}
def demL(q,T,t,x=620,z=1900,y=-1950,**k): D(q,T,x,y,z,1.,**k)
def i3(t,d,T):   # abre o quadro: está ajoelhado ao lado da cama
    u=sm(.1,.8,t);q=Ql(t,d,T,(0,-1530,1150,0,0,4,1350),(-150,-1950,-450,-1,-5,-5,880),lzs=FACE(g=.8)+[((500,-1700,1300),'#ff7a30',1.2*u,2300)],vai=.35,trem=.1);return q,lambda q:nacama(q,t,T,x=-430,quarto_=lambda q:quarto(q,T),ab=1.,ox=.9*u,oy=-.1,medo=1.,suor=.8,refl=RV(0,.9*u,1),clip=('79_73',200),depois=lambda q:demL(q,T,t,560,2000,-2050+40*math.sin(t*2),asas=False,boca=.1,fogo=max(.15,u),gira=-14,maos=[(-360,560,-16,1.),(430,600,10,1.)])),dict(cromo=.2)
def i4(t,d,T):   # mas ele olha para a porta, não para mim
    u=sm(.3,.9,t);q=livreK(t,d,(260,-1900,650,3,0,8,1050),(420,-1980,1000,1,0,-5,1200),T,foco=1000,trem=.12,lzs=[((100,-2300,1100),'#ff9050',.7,2100)]);return q,lambda q:(quarto(q,T,porta=.7),D(q,T,480,-1980,1980,1.,yaw=-.5+1.2*u,gira=-14+22*u,boca=.08+.1*u,maos=[(-430,430,-12,1.),(430,430,12,1.)])),dict(cromo=.25)
def i5(t,d,T):   # Lucas dormindo; a luz de LED falha
    q=livreK(t,d,(-800,-2200,-200,-14,10,-9,950),(-20,-1520,950,0,8,4,1200),T,foco=1800,vai=.7,lzs=[((-300,-1900,900),'#ff9ae0',.85,2400)]);l=1. if math.sin(T*31)+math.sin(T*13)>-.9 else .15;return q,lambda q:(quarto(q,T,pal=2,led=l),cama(q,T,cor='#3a5a6a',quem=LUC)),{}
def j1(t,d,T): q=livreK(t,d,(520,-1800,800,0,0,10,1100),(470,-1880,1150,0,0,-6,1300),T,foco=850,trem=.15,lzs=[((100,-2300,1100),'#ff9050',.7,2100)]);return q,lambda q:(quarto(q,T,porta=.6),D(q,T,480,-1950,1980,1.,yaw=.4,gira=9+4*math.sin(t*2.5),boca=.08+.7*BL(T,'k2'),maos=None)),dict(cromo=.35)
def j2(t,d,T):   # a voz atravessa o corredor até a porta do irmão
    u=sm(0,d,t);q=livreK(t,d,(-100,-1500,-600+2600*u,0,0,-8+16*u,820),(0,-1600,-600+2600*u,-14*u,0,-8+16*u,900),T,foco=2400,vai=.6,trem=.2);return q,lambda q:corredor(q,T,abre=(0,38*u,0),luzes=(None,'#c03ad0',None),lamp=.35*(math.sin(T*37)>.3)),dict(cromo=.4)
def j3(t,d,T):   # tenta gritar; a garra fecha a boca dele
    u=sm(.05,.35,t);q=Ql(t,d,T,(-120,-1520,950,-3,0,-9,1200),(0,-1500,1230,0,0,4,1450),trem=.5,lzs=FACE(g=.95)+[((420,-1600,1500),'#ff7a30',1.1,1700)]);
    def gar(q): D(q,T,430,-1950,2350,.95,sil=.2,boca=.15,gira=-12,maos=None,asas=False)
    return q,lambda q:(nacama(q,t,T,quarto_=lambda q:(quarto(q,T),gar(q)),ab=1.,ox=.5*sac(t,5,.3)+.3,oy=.1,medo=1.,suor=1.,boca=.6*(1-u),gira=5*math.sin(t*9),refl=RV(0,.9,1),clip=('79_73',235)),q.bb(330-250*u,-1440+20*u,1800,.80,lambda c:(inferno.bracoD(c,(760,430),(430,330),(40,30),1.2,None,None,T),inferno.garraD(c,0,0,-88,1.05,T,inferno.CD,inferno.CDS,1,.75)))),dict(cromo=.3)
def j4(t,d,T):   # Lucas senta e responde
    s=1-sm(0,.45,t);q=livreK(t,d,(-300,-1500,600,-8,0,-7,1050),(0,-1500,1000,0,0,4,1200),T,foco=1250,lzs=[((-420,-1850,1250),'#ffb0f0',1.05,2100),((500,-1500,1300),'#5ac8ff',.6,1900)]);return q,lambda q:nacama(q,t,T,k=LUC,cor='#3a5a6a',y=-1500+300*s,quarto_=lambda q:quarto(q,T,pal=2,led=1.),ab=.42*pis(t,.7),ox=.3,boca=BL(T,'b0')*1.3,medo=0.,refl=[('#ff6ae0',.8,-7,-8,4,2),('#6ad8ff',.8,5,-8,4,2)]),{}
def j5(t,d,T):   # ele vai andando pelo corredor
    e=sm(.75,1.1,t);q=livreK(t,d,(-260,-1900,-600,-3,3,-5,880),(120,-1650,250,1,1,4,960),T,foco=2300,vai=.5,trem=.08,lzs=[((-200,-2300,700),'#a8c0ff',.8,2600),((0,-1700,4500),'#ff7a30',1.2*e,2600)]);at,f=anda(q,T,t,'08_04',30,220,40,1250,LUC,costas=True);return q,lambda q:(corredor(q,T,ff=1.1,abre=(0,0,0)),D(q,T,0,-2050,5000,1.05,sil=.45*(1-e),fogo=e,boca=.08,maos=None),f()),dict(cromo=.2)
def j6(t,d,T): u=sm(0,.35,t);f=pul(t,.02,9);q=livreK(t,d,(0,-1950,650+500*u,0,0,-9,1050),(0,-1850,700+520*u,0,0,9,1100),T,foco=800,trem=.9,lzs=[((0,-2200,1100),'#ff7a30',.9,2300)]);return q,lambda q:(corredor(q,T,ff=1.),D(q,T,0,-1950,2000,1.,boca=.3+1.*u,gira=6*math.sin(t*31),maos=[(-600,120,-16,1.7),(600,90,16,1.7)])),dict(cromo=1.,flash=.9*f,fade=sm(.80,1.0,t))
def preto(t,d,T): pass
v0=lambda n,x=0.:VOZ[K_[n]]+x
C_L=[(0,a1),(w('n0',4)-.05,a2),(w('n0',8)-.05,a3),(w('n0',11)-.05,a4),(w('n0',14)-.05,a5),(w('n0',20)-.05,a6),
 (v0('k0',-.1),b1),(v0('n1',-.1),b2),(w('n1',2)-.05,b3),(w('n1',11)-.05,b4),(v0('j0',-.12),b5),(v0('n2',-.2),b6),(w('n2',4)-.05,b7),(v0('n2')+DUR[K_['n2']]+.05,b8),
 (v0('n3',-.12),c1),(w('n3',6)-.05,c2),(w('n3',9)+.05,c3),(w('n3',12)-.05,c4),(w('n3',16)-.05,c5),
 (v0('n4',-.15),d1),(w('n4',9)-.05,d2),(w('n4',14)-.05,d3),(w('n4',17)-.05,d4),(w('n4',20)-.05,d5),(w('n4',26)-.05,d6),
 (v0('n5',-.15),e1),(w('n5',3)-.05,e2),(w('n5',6)-.05,e3),(w('n5',12)-.05,e4),
 (v0('n6',-.15),f1),(w('n6',4)-.05,f2),(w('n6',9)-.05,f3),(w('n6',12)-.05,f4),(w('n6',15)-.05,f5),(w('n6',21)+.35,f6),(v0('k1',-.3),f7),
 (v0('s0',-.1),g1),(w('s0',3)-.05,g2),(v0('n7',-.15),g3),(w('n7',7)-.05,g4),(v0('n8',-.15),h1),(w('n8',4)-.05,h2),(w('n8',10)-.05,h3),
 (v0('n9',-.25),i1),(w('n9',2)-.05,i2),(w('n9',6)-.05,i3),(w('n9',11)-.05,i4),(w('n9',16)-.05,i5),(v0('k2',-.15),j1),(w('k2',1)+.75,j2),(v0('na',-.1),j3),(v0('b0',-.15),j4),(FALA_FIM+.10,j5),(BOTE,j6),(BOTE+1.0,preto)]
CENAS=C_L
ENT={}
for _i,(_,_f) in enumerate(CENAS[1:]): ENT[_f.__name__]=('zoom','dir','abre','esq','zoom','baixo','gira','esq','zoom','cima','dir','zoom')[_i%12]
ENT.update(a3='seco',a6='seco',b8='seco',c3='seco',d4='seco',e2='zoom',f4='seco',f7='seco',g2='seco',i4='seco',j3='seco',j6='seco',preto='seco')
GOLPE=[(w(n,i),f) for n,i,f in(('n0',4,.08),('n0',10,.09),('n0',16,.06),('n0',23,.12),('n1',1,.09),('n1',15,.07),('n2',6,.10),('n3',9,.08),('n3',18,.09),('n4',8,.06),('n4',13,.07),('n4',18,.12),('n4',23,.08),('n4',30,.08),('n5',3,.08),('n5',17,.07),('n6',11,.08),('n6',14,.08),('n6',18,.09),('n6',27,.08),('k1',0,.09),('s0',0,.07),('s0',6,.07),('n7',13,.07),('n8',7,.06),('n8',15,.07),('n9',5,.08),('n9',10,.12),('n9',16,.12),('k2',0,.10),('na',7,.08))]

def cena(T): return max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6)
def quadro(T,k=0):
    M.T=T;M.sol=None;M.fil='#ffc890';i=cena(T);a,fn=CENAS[i];d=(CENAS[i+1][0] if i+1<len(CENAS) else FIM)-a;t=T-a
    en=ENT.get(fn.__name__,'seco');sa=ENT.get(CENAS[i+1][1].__name__,'seco') if i+1<len(CENAS) else 'seco';M.corte=(en if i else 'abre',sa);M.lado=1 if i%2 else -1;M.golpe=sum(f*min(1,(T-g)/.05)*math.exp(-(T-g)*4.2) for g,f in GOLPE if T>g)
    if fn is preto: return np.zeros((HH,WW,3),np.uint8)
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
