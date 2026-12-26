"""filme.py — "A Foto de Aniversário", 2D sombrio, 60 fps, 1440x2560. ini passo de ate | v nome t…"""
import sys;sys.path.insert(0,'@RAIZ@/k29')
from base import *
from base import _r,_t,_P
from festa import *
import festa
import corpo
import elenco,json,os,time
FPS=60;VEL=1.07;W_=json.load(open(B+'k29/w.json'));
SEQ=[('n0_1',.30),('n1_0',.45),('m0_2',.20),('n2_0',.55),('n3_1',.45),('s0_0',.35),('n4_1',.35),('n5_1',.40),('k0_2',3.3),('s1_1',.45),('n6_1',1.35),('n7_0',.75),('n8_1',1.25)]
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
# tempos-chave
SOPRO=VOZ['k0_2']-2.0;FLASH=VOZ['n6_1']-.35;FALA2=FALA_FIM;BOTE=FALA_FIM+.55;FIM=BOTE+1.15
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

AMB,VERM,LUA='#ffb860','#ff3a34','#7aa8ff'
LP=lambda z:[((0,-2300,z-900),.6)]
IMG={}
def img(n):
    if n not in IMG: IMG[n]=skia.Image.open(B+f't/foto_{n}.png') if os.path.exists(B+f't/foto_{n}.png') else None
    return IMG[n]
def RV(vela=1.,dem=0.,lamp=0.,foto=0.):
    """o que se vê refletido no olho"""
    r=[]
    if vela>.03: r.append(('#ffc860',.7*vela,1,9,2.4,5.5))
    if lamp: r.append(('#fff0c8',.6*lamp,-8,-9,3.6,2.2))
    if foto: r.append(('#dfe8ff',.9*foto,3,8,8,6))
    if dem: r+=[('#ff7a20',.95*dem,-7,-4,2.6,6),('#ff7a20',.95*dem,3,-4,2.6,6)]
    return r
def papel(c,n,w=330,h=440,verso=0.,T=0.):
    """foto revelada: borda branca gasta; verso = letra corrida da mãe"""
    forma(c,pol([(-w,-h),(w,-h+6),(w-4,h),(-w+6,h-4)]),'#d8cdb6',[(pol([(w*.55,-h-10),(w+20,-h-10),(w+20,h+20),(w*.3,h+20)]),'#c0ac98')],1,6,4)
    if M.aux: return
    if verso:
        r=random.Random(4)
        for j in range(8):
            x=-w+60;y=-h+110+j*92;P=[]
            while x<w-70-(160 if j==7 else 0): P.append((x,y+r.uniform(-20,16)));x+=r.uniform(9,17)
            traco(c,P,'#2a3a78',6)
        c.drawPath(oval(120,240,70,44),tin('#d8c8b0',a=.7));return
    I=img(n)
    if I: c.drawImageRect(I,skia.Rect.MakeLTRB(-w+30,-h+30,w-30,h-90),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))
    c.drawPath(pol([(-w+60,-h+30),(-w+210,-h+30),(w-160,h-90),(w-330,h-90)]),tin('#ffffff',a=.07+.04*math.sin(T*2)))
def dedao(c,s=1,k=10,T=0.):
    """mão segurando a beira da foto: polegar na frente, manga"""
    pl=EST[k][0];A,S,E,Z=_P[pl];ro=EST[k][3];RS=mistura(ro,'#1a1440',.55);c.save();c.scale(s,1);c.rotate(3*noi(T*1.4,s*3))
    P,U,d,n,w,p,som=corpo.anat(((420,620),(250,330),(150,150)),corpo.BRACO,(2.5,2.3,2.2),1);forma(c,p,ro,[(som,RS)],1,6,0);[traco(c,[P[-3]+n[-3]*w[-3]*z,P[-1]+n[-1]*w[-1]*z],RS,9) for z in(-.6,-.2,.2,.6)]
    F=corpo.dedo_([(150,60),(96,-10),(40,-66),(-26,-92)],[92,80,72,50]);forma(c,corpo.une(cur([(78,140),(212,170),(248,80),(224,-40),(170,-96),(100,-70),(70,20)]),*F),A,[(cur([(150,190),(270,190),(290,-60),(200,-110),(206,40)]),S)],1,6,0);forma(c,cur([(-44,-112),(4,-104),(6,-78),(-30,-70),(-52,-88)]),mistura(A,'#ffe8e0',.45),(),1,3,0)
    traco(c,[(70,-26),(92,4),(84,34)],S,8);c.restore()
def maquina(c,T=0.,disp=0.):
    """câmera fotográfica antiga da mãe"""
    forma(c,pol([(-150,-96),(150,-96),(150,96),(-150,96)]),'#2c2c38',[(pol([(50,-100),(160,-100),(160,100),(80,100)]),'#12121a')],1,5,22);forma(c,pol([(-150,-50),(150,-50),(150,-24),(-150,-24)]),'#c8a050',(),1,2,0);forma(c,oval(0,20,74,74),'#4a4a5a',[(oval(20,34,60,60),'#1c1c26')],1,5,0);forma(c,oval(0,20,48,48),'#101828',(),1,4,0);forma(c,pol([(60,-150),(140,-150),(140,-96),(60,-96)]),'#e8ecf0',(),1,4,6);forma(c,oval(-100,-104,24,16),'#c83a3a',(),1,3,0)
    A,S,E,Z=_P[EST[11][0]]
    for s in(() if SEMD else (-1,1)):
        for i in range(4): forma(c,corpo.une(*corpo.dedo_([(s*188,-44+i*40),(s*160,-54+i*40),(s*(118-6*(i%2)),-48+i*40)],[42,40,32])),A,[(pol([(s*200,-34+i*40),(s*110,-36+i*40),(s*110,-10+i*40),(s*200,-10+i*40)]),S)],1,4,0)
    emite(c,lambda c:(c.drawPath(oval(-16,4,16,12),_t('#c8e0ff',a=.85)),_r(c,100,-122,60+900*disp,'#f0f6ff',.25+.75*disp)),(-820,-1000,1020,800))
def maquina0(c,T=0.):
    global SEMD;SEMD=True;maquina(c,T);SEMD=False
SEMD=False
def celular(c,T,pisca=1.,tela=None,conta=0.):
    forma(c,pol([(-150,-300),(150,-300),(150,300),(-150,300)]),'#1a1c26',[(pol([(90,-310),(160,-310),(160,310),(110,310)]),'#0a0b12')],1,6,34)
    if tela:
        if not M.aux and img(tela): c.drawImageRect(img(tela),skia.Rect.MakeLTRB(-130,-262,130,262),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))
        emite(c,lambda c:_r(c,0,0,420,'#a8c8ff',.22),(-430,-430,430,430))
    else:
        for i,(x,y) in enumerate(((-88,-236),(-88,-160),(-26,-198))): forma(c,oval(x,y,30,30),'#0a1020',(),1,4,0);emite(c,lambda c,x=x,y=y:c.drawPath(oval(x-9,y-9,7,6),_t('#a8d0ff',a=.8)),(x-30,y-30,x+30,y+30))
        l=1. if math.sin(conta*math.pi*2*1.6)>0 else .06
        emite(c,lambda c:(_r(c,52,-214,330,'#ff3a34',.55*l*pisca),c.drawPath(oval(52,-214,17,17),_t('#ffe0d0',a=max(.25,l*pisca)))),(-300,-560,400,130))
def SQ(T,a,**k): return a|k
def K(t,d,T,a,b,z=1350,x=0,k=10,y=-1330,luz=0.,vela=1.,sopro=-1.,festa=False,atras=None,extra=None,trem=0.,lzs=(),dem=0.,mesa=True,cad=True,dof=1.,teto=.62,clip=None,mov=.55,zt=820,n=1,fx='#ffd8a0',rosto=.55,cen=None,quem=True,vai=.45,**o):
    """personagem atrás da mesa do bolo; atras(q) = o que está às costas dele"""
    cm=cam(t,a,b,d,trem=trem,vai=vai);cm.foco=z-cm.o[2];cm.dof=dof;q=Q(cm);q.teto=teto;A=dict(k=k,medo=.3,resp=math.sin(t*4.),yaw=.10*noi(t*1.2,2),pit=.05*noi(t*1.1,5),gira=2.2*noi(t*.9,4),ab=pis(t,.7,.9,2.6),ox=.3*sac(t,7),oy=.12*sac(t,9),refl=RV(vela,dem,luz),maos=((-270,600,0),(270,600,0)),zm=(90,90));A.update(o)
    at=vig(q,t,T,x,z,clip=clip or ('18_08',596),mov=mov,**(A|dict(y=y))) if quem else (lambda:None)
    if vela>.03: f=.92+.08*math.sin(T*13)+.05*math.sin(T*31);q.lz((x-260,-1080,z-560),AMB,1.35*vela*f,1500)
    if rosto: q.lz((x-520,-1800,z-700),'#ffd8b8' if luz>.3 else '#8ab0ff',rosto*1.5,1900)
    if dem: q.lz((x+420,-1750,z-380),'#ff7a30',1.5*dem*(.9+.1*math.sin(T*17)),1500);M.fil='#ff8a40'
    for l in lzs: q.lz(*l)
    def meio(q): atras and atras(q);cad and q.bb(x,0,z+160,1.,cadeira,ex=1.42);at()
    def m(q): (cen or (lambda q:cozinha(q,T,luz,mesa=mesa,vela=vela,sopro=sopro,festa=festa,antes=meio,zm=zt,n=n)))(q);cen and meio(q);extra and extra(q)
    po(q,T,40,fx,.26);return q,m,{}
def livreK(t,d,a,b,T,foco=1400,trem=0.,dof=1.,teto=.62,lzs=(),vai=.45,fx='#a8c8ff'):
    cm=cam(t,a,b,d,trem=trem,vai=vai);cm.foco=foco;cm.dof=dof;q=Q(cm);q.teto=teto;[q.lz(*l) for l in lzs];po(q,T,40,fx,.24);return q
def D(q,T,x,y,z,e=1.,**k): q.bb(x,y,z,e,velao,t=T,pe=-y/e,**k)
def quarto(q,T,l=1.,abajur=True):
    q.amb=(.05,.05,.12);q.neb=('#070a1c',9000.);q.molha=.2;M.fil='#ffc080'
    q.plano('piso',(-2000,0,-800),(1,0,0),(0,0,1),4000,3600,.9);q.plano(None,(-2000,-3000,2800),(1,0,0),(0,1,0),4000,3000,1,'#5a4a86');[q.plano(None,(-2000+i*400,-3000,2796),(1,0,0),(0,1,0),180,3000,1,'#6a5698',.7) for i in range(10)]
    for s in(-1,1): q.plano(None,(s*2000,-3000,-800),(0,0,1),(0,1,0),3600,3000,1,'#4a3c74')
    q.plano(None,(-2000,-3000,-800),(1,0,0),(0,0,1),4000,3600,1,'#2c2848');q.bb(780,-1900,2780,1.,janela,t=T)
    q.bb(-650,-1960,2780,1.,lambda c:(forma(c,pol([(-260,-200),(260,-200),(260,200),(-260,200)]),'#b07a3a',[(pol([(170,-210),(270,-210),(270,210),(190,210)]),'#4a2a1c')],1,5,4),forma(c,pol([(-220,-160),(220,-160),(220,160),(-220,160)]),'#7ab0b8',(),1,3,2),c.save(),c.translate(-60,20),c.scale(.42,.42),M.aux or elenco.cabecaG(c,1.,11,ab=.9,sorri=.5),c.restore()))
    # cabeceira e cama
    q.bb(0,-600,2100,1.,lambda c:forma(c,cur([(-900,-560),(0,-700),(900,-560),(940,600),(-940,600)]),'#7a4430',[(cur([(200,-740),(1000,-600),(1000,620),(400,620)]),'#341a22')],1,6,0))
    q.bb(-440,-1010,2000,1.,lambda c:forma(c,cur([(-330,-130),(0,-170),(330,-130),(350,120),(0,160),(-350,120)]),'#dfe4f4',[(cur([(80,-190),(400,-160),(400,180),(100,180)]),'#7a86b8')],1,5,0))
    if abajur:
        def ab(c):
            forma(c,pol(tubo([(0,20),(0,230),(0,420)],[26,22,60])),'#c8a050',[(pol([(4,10),(40,10),(40,430),(8,430)]),'#5a3a20')],1,4,0);forma(c,pol([(-90,-150),(90,-150),(160,60),(-160,60)]),'#ffb050',[(pol([(50,-160),(180,-160),(180,70),(80,70)]),'#c86a30')],1,5,8);emite(c,lambda c:(_r(c,0,-20,620,'#ffb050',.55*l),c.drawPath(pol([(-84,-140),(84,-140),(150,52),(-150,52)]),_t('#ffdc90',a=.75*l))),(-640,-660,640,620))
        q.bb(980,-1400,1700,1.,ab);q.lz((900,-1450,1450),'#ffb050',1.7*l,3000,True)
    q.lz((780,-2100,2500),LUA,1.,2600)
def quintal(q,T):
    """churrasco nos fundos, noite, varal de luzes"""
    q.amb=(.05,.07,.15);q.neb=('#0a1430',12000.);q.molha=.1;M.fil='#ffd890';q.plano(None,(-6000,-6000,8300),(1,0,0),(0,1,0),12000,6100,1,'#16265e');q.plano(None,(-5000,0,-900),(1,0,0),(0,0,1),10000,9200,1,'#2c5a3c')
    r=random.Random(8);[q.bb(r.uniform(-2600,2600),0,r.uniform(400,6000),1.,lambda c:[traco(c,[(x,0),(x*1.4,-60-abs(x))],'#4a8a4a',8) for x in(-30,-10,14,34)]) for _ in range(40)]
    [q.plano(None,(-3300+i*230,-1500,6300),(1,0,0),(0,1,0),200,1500,1,('#6a4a3c','#5e4038')[i%2]) for i in range(29)];[q.bb(x,0,z,1.3,arvoreQ,t=T,s=x) for x,z in((-2100,6000),(2300,5800),(-900,7400),(1100,7600))]
    def var(c):
        for i in range(13): u=i/12;x=-2400+4800*u;y=260*4*u*(1-u)+8*math.sin(T*1.3+i);i<12 and traco(c,[(x,y),(x+200,y+(260*4*(u+.04)*(1-u-.04)-260*4*u*(1-u))),(x+400,260*4*(u+1/12)*(1-u-1/12))],'#141018',6);forma(c,oval(x,y+44,24,34),'#ffd070',(),1,3,0);emite(c,lambda c,x=x,y=y:(_r(c,x,y+44,210,'#ffb040',.5),c.drawPath(oval(x,y+44,17,26),_t('#fff0c0'))),(x-210,y-170,x+210,y+260))
    q.bb(0,-2750,3000,1.,var);[q.lz((x,-2300,y),'#ffc060',1.5,3400) for x,y in((-900,700),(900,900),(200,3300))];q.lz((-500,-2600,5000),LUA,1.4,4200)
# ================= CENAS
FR=lambda T:dict(cor=(1.06,.98,.84),sat=1.12)      # dentro da foto: tom de papel antigo
def a1(t,d,T):   # gancho: ele, a vela, e dois fogos acendem no escuro atrás
    u=sm(.75,1.5,t);return K(t,d,T,(60,-1420,-260,0,0,-6,1150),(-10,-1500,330,0,-1,4,1250),luz=0.,vela=1.,clip=('40_10',300),medo=.25,ox=.0,oy=.05,ab=pis(t,.55),sorri=.15,rosto=.35,atras=lambda q:D(q,T,560,-1950,2650,1.,fogo=u,sil=.55-.25*u,boca=.06,maos=None,asas=False),dem=.0)
def segF(t,d,T,n,a,b,z=1330,verso=0.,rot=0.,cen=None,tr=.1,flip=None):
    """a foto na mão dele"""
    q=livreK(t,d,a,b,T,foco=z,trem=tr,lzs=[((-700,-2100,z-900),'#ffd0a0',.62,2600),((700,-1300,z-700),LUA,.35,2000)]);k=1. if flip is None else math.cos(math.pi*flip)
    def m(q):
        (cen or (lambda q:quarto(q,T)))(q);r=rot+2*noi(T*1.1,3);q.bb(0,-1500,z,1.,lambda c:papel(c,n,330,440,verso or (flip is not None and flip>.5),T),rot=r,ex=max(.03,abs(k)))
        q.bb(-330,-1230,z-14,.62,dedao,s=-1,T=T);q.bb(330,-1230,z-14,.62,dedao,s=1,T=T+2)
    return q,m,{}
def a2(t,d,T): return segF(t,d,T,'25',(120,-1540,-80,4,0,7,1150),(10,-1530,330,0,0,-3,1250))
def a3(t,d,T): q,m,p=K(t,d,T,(-90,-1420,250,-3,0,-5,1200),(0,-1420,480,0,0,3,1250),luz=1.,vela=1.,festa=True,k=12,sorri=.6,medo=0.,ab=.8,ox=0,oy=0,rosto=.7,atras=lambda q:D(q,T,700,-1880,3050,1.,sil=.3,boca=.05,asas=False,maos=None));p.update(FR(T));return q,m,p
def a4(t,d,T):   # passa por ele e vai até a porta
    u=sm(0,d*.72,t);q=livreK(t,d,(-330+470*u,-1500-260*u,120+1380*u,-6-10*u,0,0,1150),(-330+470*u,-1500-260*u,120+1420*u,-6-10*u,0,0,1150),T,foco=2100,lzs=[((400,-2100,2300),'#ff8a30',.9*u,1700)])
    A=dict(k=12,medo=0.,sorri=.6,ab=.8,refl=RV(1,0,1));at=vig(q,t,T,0,1350,clip=('40_10',300),y=-1330,**A)
    def ant(q): D(q,T,700,-1900,3050,1.,sil=.35,boca=.05+.1*u,maos=[(-330,320,-20,1),(330,260,20,1)]);q.cam.o[2]<1100 and (q.bb(0,0,1510,1.,cadeira,ex=1.42),at())
    def m(q): cozinha(q,T,.8-.55*u,festa=True,vela=1.,antes=ant,mesa=q.cam.o[2]<300)
    return q,m,FR(T)|dict(cromo=.25*u)
def b1(t,d,T): return K(t,d,T,(-260,-1650,-420,5,-3,-6,950),(60,-1480,60,-1,0,4,1050),luz=1.,festa=True,k=10,sorri=.35+.15*math.sin(t*2),medo=0.,clip=('18_08',596),rosto=.7,maos=None)
def maeC(t,d,T,a,b,disp=0.,maq=True,x=0,z=1100,**o):   # a mãe do outro lado da mesa, virada para nós
    cm=cam(t,a,b,d);cm.foco=z-cm.o[2];q=Q(cm);q.teto=.62;A=dict(k=11,medo=.1,yaw=.08*noi(t,2),ab=pis(t,.9),ox=0,oy=0,refl=RV(1.,o.pop('dem',0.),1.));A.update(o);q.lz((x-500,-1900,z-600),'#ffd8a8',1.0,1800)
    at=vig(q,t,T,x,z,clip=('18_08',596),y=-1480,maos=((-105,270,0),(105,270,0)) if maq else ((-200,640,0),(200,640,0)),zm=(270,270),cot=(1.,.9,-.1),abre=(0,0),**A)
    def m(q): cozinha(q,T,1.,festa=True,mesa=False);at();maq and q.bb(x+4+10*noi(T*1.3,3),-1335+8*noi(T*1.6,4),z-300,.62,maquina,T=T,disp=disp)
    po(q,T,40,'#ffd8a0',.26);return q,m,{}
def b2(t,d,T): return maeC(t,d,T,(260,-1420,-60,-9,0,8,1050),(40,-1440,220,-1,0,-3,1150),sorri=.45)
def b3(t,d,T): # flash
    v=.55;f=pul(t,v,7);q,m,p=maeC(t,d,T,(-160,-1400,250,6,0,-6,1250),(0,-1370,420,0,0,2,1350),disp=f,sorri=.3);return q,m,dict(flash=.7*f)
def b4(t,d,T): return maeC(t,d,T,(120,-1490,180,-4,0,6,1150),(-10,-1490,400,0,0,-3,1200),maq=False,boca=BL(T,'m0')*1.2,sorri=.35,ab=.8)
def b5(t,d,T): u=sm(.25,.5,t);return maeC(t,d,T,(60,-1490,330,0,0,-5,1500),(0,-1505,560,0,0,3,1900),maq=False,boca=BL(T,'m0'),sorri=0.,medo=.75*u,ab=.8+.2*u,ox=.75*u,oy=-.25*u,dem=u,suor=.6*u)
def c1(t,d,T):   # cadeira vazia
    q=livreK(t,d,(300,-1700,-300,-5,-3,6,950),(-40,-1350,250,1,1,-3,1050),T,foco=1400);q.lz((-500,-2100,900),LUA,2.0,2900)
    return q,lambda q:(cozinha(q,T,0.,mesa=False,antes=lambda q:q.bb(0,0,1450,1.,cadeira,ex=1.3)),mesaF(q,T,0.,-1.,760,0),q.bb(330,-850,1000,.75,maquina0,T=T)),{}
def Qt(t,d,T,a,b,**o):   # ele no quarto, abajur
    ex=o.pop('extra',None);z=1300
    return K(t,d,T,a,b,z=z,y=-1420,cen=lambda q:quarto(q,T),cad=False,luz=.0,vela=0.,refl=o.pop('refl',RV(0,0,1.,.8)),lzs=[((480,-1500,800),'#ffb050',1.35,1600)],rosto=.35,extra=ex,**o)
def album(q,T,abre=1.,n='18'):
    def f(c):
        forma(c,pol([(-600,-300),(600,-300),(640,300),(-640,300)]),'#7a2c3a',(),1,6,12);[forma(c,pol([(s*8,-280),(s*580,-270),(s*610,270),(s*8,284)]),'#e8dcc0',[(pol([(s*8,-280),(s*120,-280),(s*120,290),(s*8,284)]),'#a8927a')],1,4,0) for s in(-1,1)]
        for s,nn in((-1,'25'),(1,n)): c.save();c.translate(s*310,-10);c.rotate(s*4);c.scale(.54,.54);papel(c,nn,330,430,0.,T);c.restore()
    q.bb(0,-985,900,.56,f)
def c2(t,d,T): return Qt(t,d,T,(-320,-1850,-250,6,-7,-7,950),(40,-1400,180,0,0,4,1050),medo=.25,ox=0.,oy=.65,pit=.28,ab=.62,maos=((-330,350,0),(330,350,0)),zm=(330,330),extra=lambda q:album(q,T))
FD=dict(d1='18',d3='25',d5='32')
def d1(t,d,T): return segF(t,d,T,'18',(-160,-1540,40,-5,0,-8,1150),(30,-1660,480,1,0,3,1350))
def yard(t,d,T,a,b,foco=1300,vz=4800,sil=.45,u=1.,trem=0.):
    q=livreK(t,d,a,b,T,foco=foco,trem=trem,fx='#ffd890',vai=.35);at=corpo.Ator(q,'40_10',300,280,-150,1500,k=12).pose(t);m=at.P[corpo.HP];at.P=at.P-[m[0]+250,0,m[2]-1500];[at.alcanca(s,at.P[corpo.HD]+np.array([s*330.,60-40*s,-260]),1.) for s in(1,)];at.abre[1]=1
    def m(q): quintal(q,T);D(q,T,420,-1750,vz,1.,sil=sil,boca=.04,maos=None);at.cena(lambda c:elenco.cabecaG(c,T,12,sorri=.6,ab=.8,refl=RV(0,0,1)),LP(1500))
    return q,m,FR(T)
def d2(t,d,T): return yard(t,d,T,(-60,-1450,-500,2,0,-4,1000),(330,-1680,1500,0,0,3,1450),foco=1900)
def d3(t,d,T): return segF(t,d,T,'25',(170,-1540,60,5,0,8,1150),(60,-1650,500,0,0,-3,1350))
def d4(t,d,T):
    q=livreK(t,d,(-420,-1500,500,-4,0,-6,1050),(330,-1800,1500,-11,0,4,1200),T,foco=1700,vai=.7,trem=.06);q.lz((900,-2200,2500),'#ff8a30',.8,1500);return q,lambda q:cozinha(q,T,.35,festa=True,mesa=False,antes=lambda q:D(q,T,700,-1880,3050,1.,sil=.22,boca=.08,maos=[(-330,300,-20,1),(330,240,20,1)])),FR(T)|dict(cromo=.15)
def d5(t,d,T): return segF(t,d,T,'32',(-150,-1540,60,-5,0,-8,1150),(20,-1600,520,0,0,3,1350))
def maoC(q,T,u=1.,x=250,y=-1330,z=1500,s=1,e=1.):   # dedos compridos por cima do encosto
    q.bb(x,y-60*u+190*(1-u),z,e,lambda c:(bracoD(c,(s*430,120),(s*300,-330),(s*6,-90),1.25,CD,CDS,T),garraD(c,0,0,180+4*math.sin(T*2),1.0,T,CD,CDS,s,.25)))
def d6(t,d,T):   # mão na cadeira
    q,m,p=K(t,d,T,(-300,-1450,150,9,0,-7,1100),(130,-1390,520,2,0,4,1350),luz=.7,festa=True,k=10,sorri=.7,medo=0.,ab=.8,ox=0,oy=0,rosto=.4,atras=lambda q:(D(q,T,480,-2150,2050,1.,sil=.3,boca=.05,maos=None)),extra=lambda q:0,dem=.45);m0=m
    return q,lambda q:(m0(q),maoC(q,T,1.,300,-1270,1290)),FR(T)|dict(cromo=.2)
def e1(t,d,T): return Qt(t,d,T,(130,-1420,200,-5,0,7,1150),(-10,-1430,430,0,0,-4,1250),medo=.95,boca=BL(T,'s0')*1.3,ab=.95,ox=.4*sac(t,3,.4),oy=.3+.2*sac(t,6,.5),suor=.8,clip=('79_73',150),trem=.2,pit=.1)
def e2(t,d,T): return Qt(t,d,T,(-20,-1440,560,0,0,5,1700),(0,-1445,720,0,0,-3,2000),medo=1.,boca=BL(T,'s0')*1.3,ab=1.,ox=.6*sac(t,8,.32),oy=.1,suor=1.,clip=('79_73',200),trem=.25)
def f1(t,d,T): return segF(t,d,T,'32',(100,-1540,-20,3,0,-6,1150),(-10,-1520,400,0,0,3,1250),flip=sm(.30,.85,t))
def f2(t,d,T):   # a mãe escrevendo
    return K(t,d,T,(280,-1700,-100,-8,-4,8,1050),(20,-1400,250,0,0,-3,1150),k=11,z=1300,y=-1400,cen=lambda q:quarto(q,T),cad=False,vela=0.,lzs=[((480,-1500,800),'#ffb050',1.2,1600)],rosto=.35,medo=.7,ab=.6,oy=.7,ox=.1,pit=.30,suor=0.,refl=RV(0,0,1,.6),clip=('40_10',2420),maos=((-240,370,0),(130+14*math.sin(t*9),390,0)),zm=(330,330),extra=lambda q:q.bb(30,-985,900,.62,lambda c:(c.rotate(-5),papel(c,'32',330,300,1.,T))))
def f3(t,d,T):   # ele anda um pouco todo ano: três clarões, cada vez mais perto
    k=min(3,int(t/d*4));z=(6800,4700,3050,1750)[k];x=(1000,760,520,160)[k];u=(t/d*4)%1;l=math.exp(-u*3.4)
    q=livreK(t,d,(-60,-1500,-450,1,0,-3,1000),(40,-1560,-100,0,-1,3,1050),T,foco=z,trem=.25*k,lzs=[((-300,-2300,z-1100),'#cfe0ff',2.6*l,3200)]);return q,lambda q:cozinha(q,T,0.,mesa=False,antes=lambda q:D(q,T,x,-1950 if k<3 else -1720,z,1.,sil=.25*(1-l),boca=.05+.05*k,maos=[(-330,320,-20,1),(330,260,20,1)] if k%2 else [(-420,560,-8,1),(400,420,16,1)],gira=(-6,7,-9,4)[k])),dict(flash=.35*l if u<.3 else 0,cromo=.3)
def f4(t,d,T): return Qt(t,d,T,(30,-1440,620,0,0,-6,2000),(-46,-1450,800,0,0,4,2600),medo=.8,ab=1.,ox=0.,oy=0.,suor=.7,refl=RV(0,1.,1,0),clip=('79_73',215))
def f5(t,d,T): f=pul(t,.95,7);q,m,p=maeC(t,d,T,(-200,-1420,60,7,0,-6,1100),(20,-1400,380,0,0,3,1250),disp=f,medo=.6,sorri=0.,dem=.8,suor=.4);return q,m,dict(flash=.7*f)
def g1(t,d,T):   # entra sozinho na cozinha escura
    q=livreK(t,d,(-350,-1900,-500,5,-5,-5,900),(120,-1500,-120,-1,0,4,1000),T,foco=1900);q.lz((-300,-2200,900),LUA,.9,3000);at=corpo.Ator(q,'08_04',20,200,250,2900,k=10).pose(t+.1);h=at.P[corpo.HD];at.alcanca(1,h+np.array([210,330,-300.]),1.);at.abre[1]=0;hh=at.P[corpo.RH];q.lz((h[0]+200,h[1]+200,h[2]-450),AMB,1.7,2100)
    at.obj[1]=lambda c:(forma(c,pol([(-16,-150),(16,-150),(18,20),(-18,20)]),'#e8dcc8',[(pol([(3,-160),(30,-160),(30,30),(4,30)]),'#a88a78')],1,3,4),chama(c,0,-156,T,.8))
    return q,lambda q:cozinha(q,T,0.,mesa=False,antes=lambda q:at.cena(lambda c:elenco.cabecaG(c,T,10,ab=.85*pis(t,.8),medo=.3,ox=.5*sac(t,4),refl=RV(1.)),LP(1900))),{}
def estante(q,T,z=700):
    q.plano(None,(-900,-1300,z-160),(1,0,0),(0,0,1),1800,420,1,'#9a5a34');q.plano(None,(-900,-1300,z-162),(1,0,0),(0,1,0),1800,70,1,'#5a2e22');cs=('#c8443c','#3a7a9a','#d8a040','#5a8a50','#7a4a88')
    for i in range(5): q.bb(-760+i*92,-1300,z+130,1.,lambda c,i=i:forma(c,pol([(-40,-380-20*(i%3)),(40,-380-20*(i%3)),(40,0),(-40,0)]),cs[i],[(pol([(10,-420),(50,-420),(50,10),(14,10)]),mistura(cs[i],'#10081a',.6))],1,4,4))
def g2(t,d,T):   # a mão encosta o celular na estante
    u=sm(0,.6,t);v=sm(.95,1.5,t);q=livreK(t,d,(-260,-1650,-120,9,-3,-7,1100),(60,-1500,180,-2,0,4,1200),T,foco=720,lzs=[((-500,-2000,100),AMB,1.4,2200),((500,-2000,900),LUA,.8,2200)])
    def m(q): cozinha(q,T,0.,mesa=False);estante(q,T);x=430*(1-u);q.bb(x,-1455-120*(1-u),690,.52,celular,T=T,conta=T,pisca=sm(1.2,1.4,t),rot=9*(1-u));v<1 and q.bb(x+92+520*v,-1400-120*(1-u)+60*v,676,.62,dedao,s=1,T=T)
    return q,m,{}
def g3(t,d,T): q=livreK(t,d,(140,-1590,250,-6,0,8,1300),(20,-1545,440,0,0,-3,1500),T,foco=690,lzs=[((-500,-2000,100),AMB,1.2,2200),((500,-2000,900),LUA,.8,2200)]);return q,lambda q:(cozinha(q,T,0.,mesa=False),estante(q,T),q.bb(0,-1455,690,.52,celular,T=T,conta=T,pisca=1.)),{}
def g4(t,d,T):   # senta e olha para a lente
    s=1-sm(.0,.55,t);return K(t,d,T,(-160,-1720,-600,2,-3,-4,900),(30,-1450,120,0,0,3,1050),y=-1330-260*s,medo=.4,ox=0.,oy=-.05,clip=('40_10',2860),mov=.8,rosto=.25)
def g5(t,d,T): return K(t,d,T,(40,-1390,380,0,0,5,1500),(0,-1390,620,0,0,-2,1700),medo=.6,ox=.0,oy=0.,ab=.95*pis(t,.5),suor=.5,clip=('79_73',150),rosto=.25,vela=1.-.35*(math.sin(T*27)>.4))
def h1(t,d,T):   # a vela apaga
    q=livreK(t,d,(-160,-1250,250,8,2,-8,1300),(30,-1230,380,0,0,4,1400),T,foco=450,lzs=[((-500,-1900,200),LUA,.8,2200)]);v=max(0,1-t/.22);return q,lambda q:cozinha(q,T,0.,vela=v,sopro=t,antes=lambda q:q.bb(0,0,1510,1.,cadeira,ex=1.42)),{}
def h2(t,d,T):   # dedos no encosto
    u=sm(.10,.75,t);v=sm(.5,1.1,t);q,m,p=K(t,d,T,(-160,-1460,260,5,0,-5,1150),(80,-1400,470,-1,0,4,1250),vela=0.,sopro=t+.9,medo=.95,ab=1.,ox=.65*v,oy=0.,suor=1.,yaw=.08*v,clip=('79_73',215),rosto=.55,dem=.35*u,trem=.1,atras=lambda q:D(q,T,420,-2350,2100,1.,sil=.75,fogo=.0,asas=False))
    return q,lambda q:(m(q),maoC(q,T,u,300,-1270,1290),maoC(q,T+1,v,-300,-1270,1290,-1)),{}
def dem_desce(q,T,u,boca=.1,x=430,z=1460): D(q,T,x,-2500+900*u,z,.86,boca=boca,gira=22*u,sil=.35*(1-u),maos=None,corpo_=True)
def h3(t,d,T):   # a cara desce ao lado do ouvido
    u=sm(0,.9,t);q,m,p=K(t,d,T,(-240,-1560,60,5,-1,6,1050),(150,-1500,330,0,0,-5,1100),vela=0.,medo=1.,ab=1.,ox=.8*u,oy=-.1,suor=1.,gira=-7*u,clip=('79_73',215),rosto=.85,dem=1.*u,trem=.16,atras=lambda q:dem_desce(q,T,u,.05+.35*BL(T,'k0')))
    return q,lambda q:(m(q),maoC(q,T+1,1.,-300,-1270,1290,-1)),dict(cromo=.2)
def h4(t,d,T):   # só a boca e os olhos dela
    q=livreK(t,d,(200,-1720,250,-3,0,10,1150),(420,-1610,560,0,0,-6,1300),T,foco=1000,trem=.12,lzs=[((100,-2100,700),'#ff8a40',.7,1900)]);return q,lambda q:cozinha(q,T,0.,mesa=False,antes=lambda q:D(q,T,430,-1700,1460,1.,boca=.10+.65*BL(T,'k0')+.12*sm(d*.6,d,t),gira=10+5*math.sin(t*2.4),maos=None)),dict(cromo=.35)
def h5(t,d,T): return K(t,d,T,(110,-1360,300,-4,0,8,1250),(-10,-1360,560,0,0,-4,1450),vela=0.,medo=1.,ab=.95,ox=.15*sac(t,3,.3)+.1,oy=-.1,boca=BL(T,'s1')*1.4,suor=1.,clip=('79_73',235),trem=.45,rosto=.85,dem=1.,atras=lambda q:dem_desce(q,T,1.,.10,470,1500))
def h6(t,d,T): return K(t,d,T,(-10,-1380,640,0,0,-7,2200),(0,-1390,800,0,0,4,2700),vela=0.,medo=1.,ab=.30+.7*(math.sin(t*5.5)>-.2),ox=.7*sac(t,5,.3),oy=0.,boca=BL(T,'s1')*1.4,suor=1.,clip=('79_73',235),trem=.4,rosto=.85,dem=1.)
def h7(t,d,T):   # tudo no quadro: a cara dela abre a boca sobre a cabeça dele
    u=sm(0,d,t);q,m,p=K(t,d,T,(0,-1500,-250,0,0,5,950),(0,-1560,150,0,0,-6,1000),vela=0.,medo=1.,ab=.12,boca=.3,grito=.15,suor=1.,clip=('79_73',300),trem=.5,rosto=.85,dem=1.,atras=lambda q:D(q,T,40,-2080+120*u,1750,1.15,boca=.15+.85*u,gira=5*math.sin(t*9),maos=[(-560,560,20,1.2),(560,520,-20,1.2)]));return q,m,dict(cromo=.5*u)
def i1(t,d,T): f=pul(t,0.,3.2);return *K(t,d,T,(40,-1500,-100,0,0,-3,1000),(-20,-1440,200,0,0,3,1050),luz=.0,vela=0.,sopro=t+4,medo=.8,ab=.05+.95*sm(.9,1.2,t),suor=1.,clip=('79_73',150),rosto=.9)[:2],dict(flash=1.*f)
def i2(t,d,T): return K(t,d,T,(-230,-1500,-50,6,0,-6,1050),(30,-1400,250,0,0,3,1100),luz=1.,vela=0.,medo=.35,ab=.75,ox=.05,oy=.55,pit=.2,suor=.6,refl=RV(0,0,1,1),rosto=.6,maos=(None,(140,330,0)),zm=(200,300),extra=lambda q:q.bb(150+10*noi(T,3),-1110,1000,.5,celular,T=T,pisca=0.,tela=None))
def i3(t,d,T):
    q=livreK(t,d,(120,-1500,150,-4,0,7,1200),(0,-1500,420,0,0,-3,1300),T,foco=900,lzs=[((-500,-2000,300),'#ffd8a0',1.3,2600)]);return q,lambda q:(cozinha(q,T,1.,mesa=False),q.bb(0,-1500,900,.95,celular,T=T,tela='33'),q.bb(190,-1290,886,.62,dedao,s=1,T=T)),{}
def i4(t,d,T): return K(t,d,T,(120,-1400,200,-5,0,7,1150),(0,-1400,420,0,0,-3,1200),luz=1.,vela=0.,medo=.0,sorri=.95,boca=.28+.22*abs(math.sin(t*11)),ab=.6,oy=.2,gira=5*math.sin(t*5.5),rosto=1.1,suor=.4)
def j1(t,d,T):   # câmera sobe até o teto
    u=t/d;u=u*u*(3-2*u);q,m,p=K(t,d,T,(0,-1500-1000*u,420-120*u,0,4+38*u,-4+10*u,1050),(0,-1500-1000*u,420-120*u,0,4+38*u,-4+10*u,1050),luz=1.-.35*u,vela=0.,medo=.2+.3*u,sorri=.5*(1-u),ab=.85,ox=0.,oy=.45,pit=.1,rosto=.6,vai=0.);return q,m,{}
def j2(t,d,T): u=sm(.1,1.1,t);return K(t,d,T,(-90,-1380,420,3,0,-6,1500),(0,-1385,660,0,0,3,1800),luz=.75,vela=0.,sorri=.6*(1-u),medo=.7*u,ab=.75+.25*u,ox=0.,oy=.3-.3*u,rosto=1.1,suor=.5*u,refl=RV(0,0,1,1))
def j3(t,d,T):   # a estante, longe: ele em primeiro plano, de costas para nós
    q=livreK(t,d,(-420,-1650,300,10,-2,-6,1100),(60,-1520,430,0,0,3,1350),T,foco=700,lzs=[((-500,-2000,300),'#ffd8a0',.8,2200)]);return q,lambda q:(cozinha(q,T,.55,mesa=False),estante(q,T,900),q.bb(0,-1455,890,.52,celular,T=T,conta=T,pisca=1.)),{}
def j4(t,d,T): u=sm(.25,1.1,t);return K(t,d,T,(0,-1500,150,0,-2,0,1100),(0,-1700,420,0,8,-7,1200),luz=.30*(math.sin(T*50)>-.4),vela=0.,medo=.9,ab=1.,ox=.1,oy=.3-1.25*u,pit=-.28*u,suor=1.,rosto=.9,dem=1.*u,clip=('79_73',150),trem=.2)
def teto_(q,T): cozinha(q,T,0.,mesa=False)
def k1(t,d,T):   # ela, pendurada do teto, olhando para a lente
    u=sm(0,d,t);q=livreK(t,d,(-260,-1950,150,6,2,-12,1000),(40,-1850,480,0,0,5,1080),T,foco=1150,trem=.08,lzs=[((-400,-2100,500),'#ff9a50',.62,2200),((500,-1400,700),LUA,1.1,2000)]);return q,lambda q:cozinha(q,T,0.,mesa=False,antes=lambda q:D(q,T,0,-1900,1650,1.,boca=.04+.06*abs(math.sin(t*3)),gira=-14+22*u,maos=[(-520,420,-14,1.1),(500,520,16,1.1)])),dict(cromo=.2)
def k2(t,d,T): q=livreK(t,d,(30,-1900,620,0,0,8,1200),(0,-1840,860,0,0,-4,1350),T,foco=800,trem=.15,lzs=[((-300,-2100,900),'#ff9a50',.55,1800),((500,-1400,900),LUA,1.,1800)]);return q,lambda q:cozinha(q,T,0.,mesa=False,antes=lambda q:D(q,T,0,-1900,1650,1.,boca=.05+.10*sm(.5,d,t),gira=5*math.sin(t*2.1),maos=None)),dict(cromo=.35)
def k3(t,d,T):   # bote
    u=sm(0,.35,t);f=pul(t,.02,9);q=livreK(t,d,(0,-1850,500+500*u,0,0,-8,1050),(0,-1750,560+560*u,0,0,10,1100),T,foco=700,trem=.9,lzs=[((0,-2100,900),'#ff7a30',.9,2200)]);return q,lambda q:cozinha(q,T,0.,mesa=False,antes=lambda q:D(q,T,0,-1850,1650,1.,boca=.3+1.*u,gira=6*math.sin(t*31),maos=[(-600,120,-16,1.7),(600,90,16,1.7)])),dict(cromo=1.,flash=.9*f,fade=sm(.85,1.05,t))
def preto(t,d,T): pass
v0=lambda n,x=0.:VOZ[K_[n]]+x
CENAS=[(0,a1),(w('n0',4)-.05,a2),(w('n0',12)-.05,a3),(w('n0',16)-.05,a4),(v0('n1',-.2),b1),(w('n1',6)-.05,b2),(w('n1',10)+.1,b3),(w('n1',17)-.05,b4),(w('m0',5)-.1,b5),(v0('n2',-.2),c1),(w('n2',4)-.05,c2),(v0('n3',-.2),d1),(w('n3',6)-.05,d2),(w('n3',13)-.05,d3),(w('n3',16)-.1,d4),(w('n3',22)-.05,d5),(w('n3',25)-.1,d6),(v0('s0',-.15),e1),(w('s0',3)+.25,e2),(v0('n4',-.1),f1),(w('n4',4)-.05,f2),(w('n4',7)-.05,f3),(w('n4',13)-.05,f4),(w('n4',19)-.1,f5),(v0('n5',-.15),g1),(w('n5',7)-.1,g2),(w('n5',12)-.05,g3),(w('n5',15)-.05,g4),(SOPRO-1.05,g5),(SOPRO,h1),(SOPRO+.95,h2),(v0('k0',-.15),h3),(w('k0',2)-.1,h4),(v0('s1',-.1),h5),(w('s1',4)-.1,h6),(FLASH-1.0,h7),(FLASH,i1),(w('n6',3)-.1,i2),(w('n6',8)-.05,i3),(w('n6',14)-.1,i4),(v0('n7',-.25),j1),(w('n7',8)-.05,j2),(w('n7',13)-.05,j3),(v0('n8',-1.25),j4),(v0('n8',-.1),k1),(w('n8',7)-.1,k2),(BOTE,k3),(FIM-.15,preto)]
ENT=dict(zip([f.__name__ for _,f in CENAS[1:]],'zoom zoom zoom abre dir seco esq zoom abre baixo esq zoom dir zoom esq zoom dir zoom gira esq seco zoom dir abre dir zoom cima zoom seco zoom baixo zoom esq zoom abre seco dir esq zoom baixo zoom dir seco seco zoom zoom seco'.split()))
GOLPE=[(w(n,i),f) for n,i,f in(('n0',3,.08),('n0',10,.07),('n0',13,.07),('n0',18,.10),('n1',4,.06),('n1',10,.07),('m0',7,.08),('n2',1,.06),('n2',8,.07),('n3',8,.10),('n3',18,.10),('n3',29,.12),('s0',2,.08),('n4',8,.08),('n4',11,.10),('n4',18,.10),('n4',24,.08),('n5',4,.06),('n5',16,.08),('k0',0,.10),('k0',3,.08),('s1',0,.09),('n6',10,.08),('n7',7,.07),('n7',12,.09),('n7',20,.08),('n8',4,.08),('n8',10,.12))]+[(SOPRO,.10),(FLASH,.12)]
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
