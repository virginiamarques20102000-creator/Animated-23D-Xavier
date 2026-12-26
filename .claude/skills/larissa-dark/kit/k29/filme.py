"""filme.py — "Câmera 4", 2D sombrio, 60 fps, 1440x2560. ini passo de ate | v nome t…"""
import sys;sys.path.insert(0,'@RAIZ@/k29')
from base import *
from base import _r,_t,_P
from casa import *
from carro import *
from homem import homem
from predio import *
import inferno
import corpo
import elenco,json,os,time
FPS=60;VEL=1.12;W_=json.load(open(B+'k29/w.json'));
SEQ=[('n0_2',.12),('n1_2',.30),('s0_1',.22),('n2_1',.28),('n3_0',3.55)]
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
CAIO,SIND=13,20
def vh(q,x,z,y=0.,e=1.,**k): q.bb(x,y-1740*e,z,e,homem,t=M.T,**k)
# ---- câmeras de segurança: a mesma cena enche a tela e passa nos monitores
def c_elev(q,T,quem=1):
    elev(q,T,dentro=(lambda q:vh(q,-380,1330,costas=True,gira=2*math.sin(T*.7))) if quem==1 else (lambda q:vh(q,-330,1130,gira=9,yaw=.3)) if quem==2 else None)
def c_gar(q,T,quem=1): garagem(q,T,(1,.4+.6*(math.sin(T*31)>-.2),1),(lambda q:vh(q,150,3500)) if quem else None)
def c_esc(q,T,quem=1): escada(q,T,1.,(lambda q:vh(q,80,3900,-7*175,gira=-7)) if quem else None)
def c_cor(q,T,quem=1): corredorP(q,T,(1,1,.3+.7*(math.sin(T*27)>0),1,1,1),(lambda q:vh(q,40,2600)) if quem else None)
def c_guar(q,T,quem=1,u=0.):
    """a guarita vista de trás do Caio: a gravação que o síndico mostra"""
    monitores(q,T,('elevV','garV','escV','corV'),1.,z=1900);q.bb(-330,-1400,1150,1.,sentadoC,T=T)
    if quem: q.bb(360,-1850+20*math.sin(T*.8),820,1.,homem,t=T,costas=True,cabF=u>.5,cx=-120,gira=-17 if u<=.5 else 12,sorri=1.,pernas=False,maos=[(-250,560,24,1.),None])
CAMS=dict(elev1=(lambda q,T:c_elev(q,T,1),(620,-2330,60,24,27,-4,640),2000),elev2=(lambda q,T:c_elev(q,T,2),(620,-2330,60,24,27,-4,640),2000),elevV=(lambda q,T:c_elev(q,T,0),(620,-2330,60,24,27,-4,640),2000),
 gar1=(lambda q,T:c_gar(q,T,1),(-900,-2300,-300,-13,9,3,700),3500),garV=(lambda q,T:c_gar(q,T,0),(-900,-2300,-300,-13,9,3,700),3500),esc1=(lambda q,T:c_esc(q,T,1),(300,-1400,-200,3,-11,-3,700),3500),escV=(lambda q,T:c_esc(q,T,0),(300,-1400,-200,3,-11,-3,700),3500),
 cor1=(lambda q,T:c_cor(q,T,1),(500,-2300,-300,8,12,-3,700),3000),corV=(lambda q,T:c_cor(q,T,0),(500,-2300,-300,8,12,-3,700),3000))
def L3(t,d,T,a,b,foco,**k): P_=voa(t,d,a,b);return livreK(t,d,P_,P_,T,foco=foco,vai=0.,**k)
def cctv(t,d,T,n,zoom=1.06,falha=0.,**p):
    fn,P,fo=CAMS[n];P=list(P);P[6]*=1.12*(1+(zoom-1)*t/d);P[3]+=1.6*math.sin(T*.6);q=livreK(t,d,P,P,T,foco=fo,vai=0.);return q,lambda q:fn(q,T),dict(cctv=1.,falha=falha)|p
BLU=lambda g=1.:[((-300,-1650,250),'#a0c8ff',.70*g,1700)]
def TL(T,a=1.,cor='#8ad0ff',dem=0.):
    """monitores refletidos no olho"""
    f=.8+.2*math.sin(T*23);return [(cor,.42*a*f,-7,-9,3.4,2.6),(cor,.34*a*f,1,-9,3.2,2.6),(cor,.30*a*f,-7,-2,3.4,2.6)]
MAO=dict(maos=((-260,430,0),(270,435,0)),zm=(360,360),abre=(0,0),ach=1.,cot=(.9,.7,-.1))
def ele(q,t,T,x=0,z=1650,**A): return vig(q,t,T,x,z,k=CAIO,**(dict(clip=('40_10',300),mov=.6,refl=TL(T))|MAO|A))
def ch(q,x=0,z=1950): q.bb(x,-60,z,1.,cadeiraP)
# ---- gancho
def a1(t,d,T): return cctv(t,d,T,'elev1',1.30,falha=max(pul(t,0.,6),.9*pul(t,.95,9)))
def a2(t,d,T):   # sai da tela: ele vigia quatro monitores
    q=L3(t,d,T,(330,-1600,820,0,0,-3,1150),(120,-1640,-260,0,1,3,900),1700,trem=.05,lzs=[((900,-2300,700),'#ffc880',.5,2600)]);return q,lambda q:(monitores(q,T,('garV','escV','corV','elev1'),falha=(0,0,0,.5*pul((T*1.1)%1.6,.1,9))),q.bb(-120,-1330,800,1.,sentadoC,T=T)),{}
def a3(t,d,T):   # o rosto na luz dos monitores
    q=L3(t,d,T,(-380,-1640,-50,-7,1,5,950),(-60,-1580,560,0,0,-3,1350),1500,trem=.05,lzs=BLU());g=ele(q,t,T,ab=.9*pis(t,.7),medo=.35,ox=.25+.12*sac(t,3,.6),oy=.1);return q,lambda q:guarita(q,T,g,atras=ch,lamp=.55),{}
def lanterna(q,at,T,alvo):
    o=at.P[corpo.RH];X,Y,Z=q.cam.p(o);A,B_,C_=q.cam.p(alvo);q.lz((alvo[0]*.8,alvo[1]-200,alvo[2]-500),'#fff0c0',1.1,1500)
    M.z=Z+500;M.lift=0.;M.aux or emite(q.c,lambda c:(c.drawPath(pol([(X-10,Y),(X+10,Y),(A+150,B_+60),(A-150,B_-60)]),skia.Paint(AntiAlias=True,BlendMode=KP,Shader=skia.GradientShader.MakeLinear([(X,Y),(A,B_)],[C('#ffe8b0',.42),C('#ffe8b0',.03)]))),_r(c,X,Y,60,'#fff0c0',.7)),(0,0,1080,1920))
def a4(t,d,T):   # vai até lá com a lanterna
    pz=500+1150*(t+.2);q=L3(t,d,T,(620,-900,-650,14,-7,-7,780),(-300,-1500,200,-4,-1,3,900),2300,lzs=[((-500,-2300,900),'#d8f4ff',.45,2400)]);at,f=anda(q,T,t,'08_04',30,210,60,pz,CAIO,costas=True,ls=[((0,-2700,1700),.6)])
    al=(640*math.sin(T*3.1+1.2),-1000+200*math.sin(T*2.3),pz+2300);return q,lambda q:(lanterna(q,at,T,al),corredorP(q,T,(1,1,.3+.7*(math.sin(T*33)>-.3),1,1,.5),lambda q:f())),{}
def a5(t,d,T):   # a porta abre: só o reflexo dele
    a=sm(.10,.62,t);q=L3(t,d,T,(260,-1500,-250,4,0,5,820),(0,-1530,1150,0,0,-3,980),3900,trem=.06);b=1. if (T*7)%3>.35 else .35
    def rf(q): q.bb(-120,-1500,6250,1.,lambda c:elenco.pessoa(c,T,CAIO,ab=1.,medo=.5,ox=.1,refl=[('#e8f8ff',.6,-5,-7,4,3)]))
    return q,lambda q:hall(q,T,a,reflexo_=rf,le=b),{}
# ---- a portaria
def b1(t,d,T):
    q=L3(t,d,T,(1500,-3600,-900,13,4,8,760),(-500,-1700,600,0,-3,-3,900),4700,trem=.05,lzs=[((-1500,-2600,2600),'#a8c8ff',.7,3800)]);return q,lambda q:fachadaP(q,T),{}
def b2(t,d,T):   # senta e olha
    s=sm(0,.55,t);q=L3(t,d,T,(650,-1900,-150,11,4,-6,820),(100,-1620,250,1,0,4,1000),1650,trem=.05,lzs=BLU(.9));g=ele(q,t,T,x=-260*(1-s),y=-1500-200*(1-s),ab=.9,ox=.1,oy=.15,medo=.1+.3*sm(.7,1.,t));return q,lambda q:guarita(q,T,g,atras=ch,lamp=.55),{}
def b3(t,d,T):   # mergulha no monitor
    q=L3(t,d,T,(-200,-1850,-100,-6,3,7,950),(370,-1560,640,0,0,-2,1250),1700,trem=.06);return q,lambda q:monitores(q,T,('garV','escV','corV','elev1'),falha=(0,0,0,.9*pul(t,d-.25,2)*(t>d-.25))),{}
def b4(t,d,T): return cctv(t,d,T,'elev2' if t>.16 else 'elev1',1.75,falha=max(1.*pul(t,.0,5),.6*pul(t,.75,8)))
def e1(t,d,T):   # sussurro, muito perto
    q=L3(t,d,T,(-70,-1545,650,-1,0,-6,1550),(0,-1540,840,0,0,3,1900),1250,trem=.18,lzs=[((-300,-1650,500),'#a8ccff',.85,1500),((420,-1250,700),'#ff7a50',.35,1200)]);g=ele(q,t,T,ab=1.,medo=1.,ox=.06*sac(t,6,.3),oy=.05,suor=1.,boca=BL(T,'s0')*1.1,refl=TL(T,1.2));return q,lambda q:guarita(q,T,g,atras=ch,mesa=False),{}
# ---- ele anda pelo prédio
def c0(t,d,T): return cctv(t,d,T,'elevV',1.15,falha=max(pul(t,0,5),1.*pul(t,d*.6,7)*(t>d*.6)))
def c1(t,d,T):   # garagem: some e aparece mais perto
    k=int(min(1.99,t/(d*.55)));b=1-.95*(abs(t-d*.55)<.10);q=L3(t,d,T,(1100,-700,-500,14,-8,8,800),(-500,-1350,100,-6,-2,-4,880),3300);return q,lambda q:garagem(q,T,(b,b*(.5+.5*(math.sin(T*31)>-.3)),b),lambda q:vh(q,250,(5600,3000)[k],gira=(0,8)[k])),dict(flash=.0)
def c2(t,d,T):
    q=L3(t,d,T,(-420,-700,-700,-7,-13,-9,780),(300,-1300,0,3,-13,4,900),3600);b=1. if (T*9)%4>.5 else .25;return q,lambda q:escada(q,T,b,lambda q:vh(q,60+40*math.sin(T*1.2),3900-300*(t/d),-(7-t/d)*175,gira=-14*math.sin(T*1.5),maos=[(-820+20,480,20,1.),None])),{}
def c3(t,d,T):   # as lâmpadas apagam uma a uma e ele chega com o escuro
    n=max(0,min(5,int(5*(t/d)**1.15+.2)));lz_=tuple(1. if i<5-n else 0. for i in range(6));zz=(6200,5000,3900,2800,1900,1500)[n];q=L3(t,d,T,(-420,-1750,-300,-6,2,6,800),(60,-1600,-150,0,0,-3,960),2500,trem=.10+.1*n,lzs=[((-500,-1900,500),'#6a94ff',.16*n,3000),((600,-900,900),'#ff4a30',.10*n,2200)]);return q,lambda q:corredorP(q,T,lz_,lambda q:vh(q,30*(-1)**n,zz,sil=.12,gira=6*(-1)**n)),{}
def chave_(c,T,g):
    A,S,_,_=elenco._P[3];ro=EST[13][3]
    forma(c,ret(-120,-300,120,330),'#c8a050',[(ret(30,-310,140,340),'#6a4a34')],1,8,20);forma(c,oval(0,-120,64,64),'#8a94a4',[(oval(20,-104,54,54),'#4a5266')],1,6,0);c.save();c.translate(0,-120);c.rotate(g);forma(c,ret(-12,-14,12,120),'#d8dce4',(),1,4,2);forma(c,oval(0,150,56,50),'#e0b850',[(oval(16,160,46,40),'#7a5430')],1,5,0)
    P,U,d_,n,w_,p,som=corpo.anat(((620,820),(330,560),(70,250)),corpo.BRACO,(2.3,2.1,1.8),1);forma(c,p,ro,[(som,mistura(ro,'#1a1440',.55))],1,6,0);forma(c,corpo.une(cur([(20,210),(130,190),(190,290),(150,390),(50,380),(-10,300)]),*corpo.dedo_([(120,220),(50,160),(-30,150)],[58,54,42])),A,[(cur([(90,180),(230,180),(230,420),(110,420)]),S)],1,6,0);[forma(c,corpo.une(*corpo.dedo_([(130,250+j*44),(40,236+j*44),(-24,250+j*40),(6,280+j*36)],[50,48,42,34])),A,[(pol([(-40,266+j*44),(140,270+j*44),(140,300+j*44),(-40,296+j*44)]),S)],1,4,0) for j in range(3)];c.restore()
def c4(t,d,T):   # tranca
    q=L3(t,d,T,(350,-1250,150,9,5,-9,950),(60,-1130,520,1,2,4,1300),1500,trem=.35,lzs=[((-500,-1700,600),'#7ac8ff',1.1,2000),((500,-900,700),'#ffb060',.5,1500)]);g=-95*sm(.18,.42,t)+4*noi(T*9,3);return q,lambda q:(setattr(q,'amb',(.08,.09,.14)),q.plano(None,(-2000,-3000,1560),(1,0,0),(0,1,0),4000,3000,1,'#6a4634'),[q.plano(None,(x,-3000,1552),(1,0,0),(0,1,0),18,3000,1,'#3c2420') for x in(-700,-280,420,900)],q.bb(0,-1100,1540,1.,chave_,T=T,g=g)),{}
def c5(t,d,T):   # some de todas; as telas morrem uma a uma
    q=L3(t,d,T,(-260,-1900,-300,-5,2,-6,850),(0,-1830,150,0,1,3,980),1700,trem=.08);O=(1.,1.25,1.5,d-.42);N=('garV','escV','corV','elevV');C_=tuple(None if t>o+.28 else 'x' if t>o else n for o,n in zip(O,N));return q,lambda q:(monitores(q,T,C_,falha=tuple(.8*max(0,1-abs(t-o+.1)/.12) for o in O)),q.bb(-120,-1330,800,1.,sentadoC,T=T,g=4*math.sin(t*5))),{}
def c6(t,d,T):   # tela preta: só o reflexo dele
    r=sm(.2,d,t);q=L3(t,d,T,(0,-1600,300,0,0,-2,950),(0,-1590,560,0,0,1,1050),1600,trem=.05,lzs=[((-600,-2300,500),'#8ab8ff',.8,2600)])
    def rf(c): c.save();c.translate(0,40);c.scale(.78+.12*r,.78+.12*r);c.drawPath(ret(-900,-900,900,900),_t('#0c1c30',a=.8));q_=M.aux;c.saveLayerAlpha(None,150);forma(c,cur([(-80,180),(-300,300),(-340,700),(340,700),(300,300),(80,180)]),'#a87420',(),1,5,0);elenco.cabecaG(c,T,CAIO,ab=1.*pis(t,.5),medo=.7,ox=.1*sac(t,3,.4),suor=.4);c.restore();c.restore()
    return q,lambda q:(monitores(q,T,(None,)*4,0.),q.bb(0,-1590,1500,1.45,tela,T=T,dentro=rf)),{}
def lunge(q,t,T,x,y0,z0,dz,e=1.,g=7.,**k):
    u=1-math.exp(-t*16);q.bb(x+16*math.sin(t*55),y0+60*u,z0-dz*u,e,homem,t=T,**(dict(boca=.35+.75*u,gira=g*math.sin(t*35),treme=1.7,maos=[(-400,250,-158,1.25),(400,220,158,1.25)])|k))
def s1(t,d,T):   # SUSTO 1: o rosto dele em todas as telas
    f=pul(t,.04,9);b=int(T*30)%3>0;q=livreK(t,d,(0,-1600,300,0,0,-9,900),(0,-1600,420,0,0,8,1050),T,foco=800,trem=1.,vai=.8,lzs=[((-500,-2100,200),'#dff0ff',1.25*(.45+.55*b),2000),((500,-1000,300),'#4a90ff',.8,1600)]);return q,lambda q:(monitores(q,T,('x',)*4),lunge(q,t,T,0,-1840,1450,470)),dict(cromo=.34,flash=.8*f,cctv=.16,falha=.3)
# ---- de manhã
def d1(t,d,T):
    q=L3(t,d,T,(-900,-2100,-200,-15,6,8,780),(150,-1600,200,2,0,-3,950),1700,lzs=[((-500,-2100,300),'#fff0d8',.22,2400)]);g=ele(q,t,T,x=430,z=1900,maos=None,ab=.75*pis(t,.8),medo=.35,ox=-.5,y=-1540,yaw=-.4);h=vig(q,t,T,-330,1650,k=SIND,y=-1500,clip=('40_10',2420),mov=.6,ab=.8,oy=.35,ox=.15,yaw=.12,maos=None);return q,lambda q:(guarita(q,T,lambda:(g(),h()),dia=1.,azul=.35),feixe(q,760,1100,-100,500,1700,'#ffe8b0',.16)),{}
def d2(t,d,T):   # o síndico empalidece
    q=L3(t,d,T,(-620,-1600,250,-9,1,-6,1050),(-360,-1530,600,-1,0,3,1350),1250,trem=.05,lzs=[((-600,-1900,500),'#fff0d8',.22,1900),((-300,-1400,500),'#6ac0ff',.25,1400)]);v=sm(.35,.7,t);h=vig(q,t,T,-330,1650,k=SIND,y=-1500,clip=('40_10',2420),mov=.6,ab=.7+.3*v,oy=.3-.3*v,ox=.1+.75*sm(d*.7,d*.7+.08,t),medo=.8*v,suor=.3*v,boca=.18*v,refl=TL(T,.8),maos=None);return q,lambda q:guarita(q,T,h,dia=1.,azul=.4),{}
def d3(t,d,T):   # a gravação: ele estava atrás da cadeira
    v=1. if t>TV-CENA_D3 else 0.;P=voa(t,d,(700,-2500,-900,13,14,-4,760),(420,-2150,-420,8,9,-2,1000));q=livreK(t,d,P,P,T,foco=1000,vai=0.,lzs=[((900,-2500,-100),'#a8c8ff',1.25,3600),((-900,-2300,200),'#8ab8ff',.9,2600)]);return q,lambda q:c_guar(q,T,1,v),dict(cctv=1.,falha=max(pul(t,0,6),.7*pul(t,1.2,8)*(t>1.2),1.*pul(t,TV-CENA_D3-.04,8)*(t>TV-CENA_D3-.04)))
def d4(t,d,T):   # Caio entende; a luz cai
    l=1. if t<AP-CENA_D4 else 0.;b=(l if t<AP-CENA_D4-.35 else l*(int(T*22)%2));q=L3(t,d,T,(60,-1560,350,1,0,3,1050),(0,-1545,560,0,0,-1,1150),1650,trem=.06,lzs=[((-400,-1900,600),'#fff0d8',.55*b,2000),((-300,-1650,350),'#6ac0ff',.55*(1-b)+.15,1700)]);u=t-(AP-CENA_D4);g=ele(q,t,T,ab=1.,medo=.6+.4*sm(.1,.4,t),oy=.0,ox=.9*sm(u-.0,u+.0,0) if False else (.85 if u>.42 else 0.),suor=1.,maos=None,refl=TL(T,.9));return q,lambda q:guarita(q,T,g,atras=lambda q:(ch(q),u>.18 and vh(q,-330,2250,sil=.62,gira=10,olho=.9)),dia=b,azul=.35+.3*(1-b)),{}
def s2(t,d,T):   # SUSTO 2
    f=pul(t,.04,9);b=int(T*30)%4>0;q=livreK(t,d,(0,-1650,200,0,0,9,950),(0,-1610,290,0,0,-8,1150),T,foco=520,trem=1.1,vai=.8,lzs=[((-500,-2200,150),'#e8f0ff',1.35*(.4+.6*b),2100),((500,-1100,250),'#ff5a30',.8,1500)]);return q,lambda q:(guarita(q,T,None,dia=0.,azul=.3,mesa=False),lunge(q,t,T,0,-1985,1300,600,g=9.,boca=.45+.75*(1-math.exp(-t*15)),maos=[(-430,200,-160,1.5),(430,180,160,1.5)])),dict(cromo=.4,flash=.8*f,fade=sm(.86,.98,t))
def preto(t,d,T): pass
def preto1(t,d,T): pass
import re
_ix=lambda n,p,k=0:[i for i,x in enumerate(W_[K_[n]]) if re.sub(r'[^\wà-ú]','',x[0].lower())==p][k]
ww=lambda n,p,x=-.05,k=0:w(n,_ix(n,p,k))+x
v0=lambda n,x=0.:VOZ[K_[n]]+x
ntel=ww('n2','telas',.0);S0=VOZ['n2_1']+DUR['n2_1'];SUS1=round(S0+1.75,3);PR1=SUS1+.95
CENA_D3=ww('n3','que',-.08);TV=FALA_FIM+.02;CENA_D4=FALA_FIM+.75;AP=CENA_D4+1.05;SUS2=round(AP+.98,3);FIM=SUS2+1.30
CENAS=[(0,a1),(ww('n0','de',-.10),a2),(ww('n0','faz',-.08),a3),(ww('n0','eu',-.15),a4),(ww('n0','e',-.10),a5),
 (v0('n1',-.15),b1),(ww('n1','quando',-.10),b2),(ww('n1','ele',-.10),b3),(ww('n1','só',-.05),b4),(v0('s0',-.12),e1),
 (v0('n2',-.15),c0),(ww('n2','garagem',-.18),c1),(ww('n2','escada',-.14),c2),(ww('n2','corredor',-.20),c3),(ww('n2','eu',-.10),c4),(ww('n2','e',-.06,1),c5),(S0+.05,c6),(SUS1,s1),(PR1,preto1),
 (v0('n3',-.30),d1),(ww('n3','e',-.10),d2),(CENA_D3,d3),(CENA_D4,d4),(SUS2,s2),(SUS2+1.0,preto)]
ENT={}
for _i,(_,_f) in enumerate(CENAS[1:]): ENT[_f.__name__]=('zoom','dir','abre','esq','baixo','gira','zoom','cima','dir')[_i%9]
for _k in 'b4 e1 c0 c5 c6 s1 preto1 d1 d3 d4 s2 preto'.split(): ENT[_k]='seco'
GOLPE=[(w(n,_ix(n,p)),f) for n,p,f in(('n0','homem',.08),('n0','parede',.08),('n0','minutos',.06),('n0','duas',.06),('n0','vazio',.10),('n1','noite',.06),('n1','virado',.12),('s0','ser',.08),('n2','garagem',.10),('n2','escada',.10),('n2','lado',.10),('n2','tranquei',.08),('n2','sumiu',.08),('n3','gravação',.07),('n3','quem',.06),('n3','noite',.10),('n3','cadeira',.10))]+[(TV,.16),(AP,.08)]
_bar={}
def filtro(I,k,f,falha):
    """câmera de segurança: lente curva, cor lavada em azul-verde, linhas, faixa e falha de sinal"""
    h_,w_=I.shape[:2]
    if (h_,w_) not in _bar: y,x=np.mgrid[0:h_,0:w_].astype(np.float32);u=x/w_*2-1;v=y/h_*2-1;r=u*u+v*v*.8;e=.90+.075*r;_bar[(h_,w_)]=((u*e+1)*w_/2,(v*e+1)*h_/2,np.clip(1.12-.30*r,.2,1.)[...,None])
    mx,my,vg=_bar[(h_,w_)];r=np.random.default_rng(k*7+1);e=h_/2560
    if falha>.02:   # linhas que escapam
        dx=np.zeros(h_,np.float32)
        for _ in range(int(3+9*falha)): a=int(r.integers(0,h_));dx[a:a+int(r.integers(20,190)*e)]=r.uniform(-1,1)*260*e*falha
        mx=mx+dx[:,None]
    J=cv2.remap(I,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(np.float32);g=J.mean(2,keepdims=True);J=(J*.46+g*.54*np.array([1.16,1.06,.80],np.float32));l=(np.arange(h_)/(3.2*e*2))%2<1;J*=np.where(l,1.05,.83).astype(np.float32)[:,None,None];y0=int((k*.0045%1.2-.1)*h_);J[max(0,y0):max(0,y0+int(150*e))]*=1.16
    n=cv2.resize(r.normal(0,1,(h_//5,w_//5)).astype(np.float32),(w_,h_),interpolation=cv2.INTER_NEAREST)[...,None];J=J*vg+n*(5+34*falha)
    if falha>.25: a=int(r.integers(0,h_));b=int(260*e*falha);J[a:a+b]=J[a:a+b]*.5+r.normal(0,1,(J[a:a+b].shape[0],1,1)).astype(np.float32)*50+90
    J=np.clip(J*1.10,0,255);J=J if f>=1 else J*f+I*(1-f);J=J.astype(np.uint8)
    if f>=1 and (k//30)%2==0: cv2.circle(J,(int(w_*.12),int(h_*.085)),int(15*e*1.4),(48,48,255),-1,cv2.LINE_AA)
    return J
def cena(T): return max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6)
def quadro(T,k=0):
    M.T=T;M.sol=None;M.fil='#ffc890';i=cena(T);a,fn=CENAS[i];d=(CENAS[i+1][0] if i+1<len(CENAS) else FIM)-a;t=T-a
    en=ENT.get(fn.__name__,'seco');sa=ENT.get(CENAS[i+1][1].__name__,'seco') if i+1<len(CENAS) else 'seco';M.corte=(en if i else 'abre',sa);M.lado=1 if i%2 else -1;M.golpe=sum(f*min(1,(T-g)/.05)*math.exp(-(T-g)*4.2) for g,f in GOLPE if T>g)
    if fn in(preto,preto1): return np.zeros((HH,WW,3),np.uint8)
    q,m,p=fn(t,d,T);I=revela(q,m,k);v=lambda e:'zoom' if e in('zoom','abre','gira') else e in('cima','baixo')
    c0=max(0,1-t/.13)**1.5*(.8 if en!='seco' else 0)*(i>0);c1=max(0,1-(d-t)/.10)**1.6*(.7 if sa!='seco' else 0)
    if max(c0,c1)>p.get('chic',0): p['chic']=max(c0,c1);p['vert']=v(en if c0>=c1 else sa)
    p.setdefault('sat',1.30);cc=p.pop('cctv',0.);fa=p.pop('falha',0.);I=fim(I,k,**p);return filtro(I,k or int(T*60),cc,min(1.,fa)) if cc else I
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
    elif sys.argv[1]=='feed':
        for n in sys.argv[2:]:
            fn,P,fo=CAMS[n];R_=[]
            for j in range(10):
                T_=2.+j/8;M.T=T_;M.sol=None;M.fil='#ffc890';M.corte=None;M.golpe=0.;P2=(*P[:6],P[6]*.98);q=livreK(.1,1.,P2,P2,T_,foco=fo,vai=0.);I=fim(revela(q,lambda q:fn(q,T_)),0,sat=1.25);h_,w_=I.shape[:2];y0=int(h_*(.30 if n[:3]=='cor' else .24 if n[:3]=='esc' else .28));I=I[y0:y0+int(w_*.75)];I=cv2.resize(I,(480,360),interpolation=cv2.INTER_AREA).astype(np.float32);g=I.mean(2,keepdims=True);R_.append(np.clip((I*.5+g*.5*np.array([1.2,1.08,.8]))*.92+4,0,255).astype(np.uint8))
            np.save(B+f'k29/feed/{n}.npy',np.array(R_))
    else:
        for i in range(int(sys.argv[1]),int(sys.argv[4]),int(sys.argv[2])):
            o=B+f'k29/{os.environ.get("SAI","f")}/{i:05d}.jpg'
            if i<int(sys.argv[3]) or os.path.exists(o): continue
            try: cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,93]);os.rename(o[:-4]+'.tmp.jpg',o)
            except Exception: print(i,traceback.format_exc()[-300:],flush=True)
