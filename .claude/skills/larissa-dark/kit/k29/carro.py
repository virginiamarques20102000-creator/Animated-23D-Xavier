"""carro.py — o carro por dentro e por fora, beco, posto, rodovia, túnel, lava-rápido"""
from casa import *
from base import _r,_t
from velha import velha,maoV,bracoV,VA,VS
COR='#d5dae4';ESC='#1a1c28'
def ret(x0,y0,x1,y1): return pol([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
def passa(T,v=1.,per=.55):
    """luz de poste/lâmpada passando: 0..1"""
    u=(T*v/per)%1;return math.exp(-((u-.35)/.17)**2)
# ---------- por dentro, olhando para trás (câmera no para-brisa)
def banco(c,cor='#34384a',e=1.,cab=True):
    S=mistura(cor,'#05060e',.6)
    if cab: [forma(c,ret(x-12,-1560,x+12,-1380),'#8a8fa0',(),1,3,2) for x in(-70,70)];forma(c,cur([(-190,-1790),(0,-1830),(190,-1790),(210,-1660),(180,-1540),(0,-1520),(-180,-1540),(-210,-1660)]),cor,[(cur([(40,-1850),(260,-1820),(260,-1500),(80,-1500),(110,-1660)]),S)],1,6,0)
    forma(c,cur([(-300,-1330),(-180,-1420),(0,-1440),(180,-1420),(300,-1330),(380,-900),(400,-100),(-400,-100),(-380,-900)]),cor,[(cur([(60,-1460),(460,-1440),(460,-60),(170,-60),(210,-800)]),S)],1,7,0)
    if not M.aux: [traco(c,[(s*200,-1330),(s*240,-900),(s*250,-200)],S,9) for s in(-1,1)];[traco(c,[(-190,y),(0,y+16),(190,y)],S,7) for y in(-1100,-800,-500)]
def traseiro(c,afunda=0.,cor='#34384a'):
    S=mistura(cor,'#05060e',.6)
    for x in(-720,720): forma(c,cur([(x-170,-1500),(x,-1530),(x+170,-1500),(x+180,-1340),(x,-1310),(x-180,-1340)]),cor,[(cur([(x+30,-1540),(x+220,-1540),(x+220,-1300),(x+70,-1300)]),S)],1,6,0)
    forma(c,cur([(-1240,-1260),(-700,-1340),(0,-1320),(700,-1340),(1240,-1260),(1280,-700),(-1280,-700)]),cor,[(cur([(300,-1360),(1300,-1360),(1300,-680),(460,-680)]),S)],1,7,0)
    a=afunda*150;forma(c,cur([(-1280,-760),(-700,-800),(-330,-800+a*.3),(-150,-790+a),(150,-790+a),(330,-800+a*.3),(700,-800),(1280,-760),(1300,-300),(-1300,-300)]),mistura(cor,'#ffffff',.08),[(cur([(200,-820),(1320,-820),(1320,-280),(420,-280)]),S)],1,7,0)
    if not M.aux: [traco(c,[(x,-1320),(x*1.02,-1050),(x*1.02,-820)],S,9) for x in(-430,430)];afunda>.1 and [traco(c,[(s*330,-780),(s*220,-770+a*.7),(s*130,-770+a)],S,8*afunda) for s in(-1,1)]
def volante(c,g=0.):
    c.save();c.rotate(g);p=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style)
    for w,co in((92,TINTA_),(70,'#23262f'),(20,'#4a4f60')):
        if M.aux: p.setColor4f(skia.Color4f(min(1,M.z/9000.),.5,.5,1))
        else: p.setColor4f(C(co))
        p.setStrokeWidth(w);c.drawPath(oval(0,0,340,340),p)
    forma(c,cur([(-330,-40),(-120,-70),(120,-70),(330,-40),(330,40),(110,110),(70,330),(-70,330),(-110,110),(-330,40)]),'#23262f',[(cur([(30,-90),(360,-60),(360,60),(120,120),(80,350),(30,350)]),'#0c0d14')],1,6,0);forma(c,oval(0,20,76,66),'#3a3f50',(),1,4,0);c.restore()
TINTA_='#0a0610'
def volanteF(c,T,k=13):
    """volante visto do para-brisa, com os dedos do motorista por cima do aro"""
    g=6*math.sin(T*1.3)+4*noi(T*2,5);A,S,_,_=elenco._P[elenco.EST[k][0]];volante(c,g)
    for s in(-1,1):
        a=math.radians(g-90+s*56);u=np.array([math.cos(a),math.sin(a)]);F=[];o=u*340
        for j in range(4): b=a+(j-1.5)*.155;v=np.array([math.cos(b),math.sin(b)]);F+=corpo.dedo_([v*396,v*372+[0,-4],v*306],[52,54,42])
        forma(c,corpo.une(*F),A,[(pol([(o[0]+10,o[1]-90),(o[0]+110,o[1]-60),(o[0]+100,o[1]+110),(o[0]+20,o[1]+100)]),S)],1,5,0)
M.chz=1400.
def chuvaF(q,T,n=110,a=.30):
    """chuva com profundidade: some atrás do painel, do vidro e do carro"""
    if M.aux: return
    def f(c):
        r=random.Random(4)
        for _ in range(n): x=r.random()*1340-80;l=r.uniform(50,150);y=(r.random()*2200+T*3300*(1+.4*r.random()))%2200-160;c.drawPath(pol([(x,y),(x+3.4,y),(x-10,y+l),(x-13,y+l)]),_t('#c8dcff',a=a))
    M.z=M.chz;M.lift=0.;emite(q.c,f,(0,0,1080,1920))
def bracosF(c,k=13):
    """braços do motorista até o volante"""
    ro=elenco.EST[k][3];RS=mistura(ro,'#101a4a',.52)
    for s in(-1,1): P,U,d,n,w,p,som=corpo.anat(((s*150,-190),(s*318,70),(s*236,-16)),corpo.BRACO,(1.06,1.05,1.05),s);forma(c,p,ro,[(som,RS)],1,5,0);M.aux or [traco(c,[P[i]+n[i]*w[i]*z for z in(-.8,0,.8)],RS,6) for i in(-5,-8)]
def rua_fora(q,T,vel=5200.,cor='#ffb060',tun=False,escuro=1.):
    """o que se vê pelos vidros: postes ou lâmpadas do túnel fugindo para trás"""
    q.plano(None,(-9000,-6000,8600),(1,0,0),(0,1,0),18000,9000,1,'#2a1a1c' if tun else '#101a3c');q.plano(None,(-9000,-240,3300),(1,0,0),(0,0,1),18000,5400,1,'#17171f');[q.plano(None,(-60,-243,3300+((T*vel+i*1300)%5200)),(1,0,0),(0,0,1),120,520,1,'#c8c0a0') for i in range(4)] if vel else 0
    for i in range(6):
        z=1200+(T*vel+i*1250)%7500
        for s in(-1,1): q.bb(s*(2300 if tun else 2700),-3000 if tun else -2500,z,1.,lambda c:emite(c,lambda c:(_r(c,0,0,900,cor,.55*escuro),c.drawPath(oval(0,0,150,60),_t('#fff2d0',a=escuro))),(-900,-900,900,900)))
def cabine(q,T,frente=None,atras=None,vel=5200.,tun=False,lum=1.,afunda=0.,cor='#ffb060',base=1.,volante_=True,fora=None,passag=None,porta=0.):
    """interior visto do para-brisa. frente = quem dirige (x=520), atras = quem está no banco de trás, passag = banco do lado"""
    q.amb=(.065*base,.085*base,.15*base);q.neb=('#0a1026',15000.);q.molha=0.;M.fil='#ff9a60' if tun else '#8ab0ff';M.chz=3500.;(fora or (lambda q:rua_fora(q,T,vel,cor,tun,lum)))(q);M.chz=1400.
    K='#2c3040';q.plano(None,(-1290,-2120,200),(1,0,0),(0,0,1),2580,2950,1,'#4a4c5c')   # teto
    q.plano(None,(-1290,-2120,3140),(1,0,0),(0,1,0),2580,200,1,K);[q.plano(None,(x,-2120,3140),(1,0,0),(0,1,0),240,900,1,K) for x in(-1290,1050)];q.plano(None,(-1290,-1400,3140),(1,0,0),(0,1,0),2580,1300,1,K)
    for s in(-1,1):
        x=s*1290;q.plano(None,(x,-2120,200),(0,0,1),(0,1,0),2950,150,1,K);q.plano(None,(x,-1330,200),(0,0,1),(0,1,0),2950,1200,1,'#373b4e');[q.plano(None,(x*.999,-2000,z),(0,0,1),(0,1,0),w,700,1,K) for z,w in((1780,200),(2900,260))];q.plano(None,(x*.99,-1240,400),(0,0,1),(0,1,0),1150,120,1,'#1c1f2c');q.plano(None,(x*.99,-1240,2020),(0,0,1),(0,1,0),800,120,1,'#1c1f2c')
        q.bb(s*1200,-1860,2050,1.,lambda c:forma(c,pol(tubo(cat([(-60,-90),(-40,20),(40,20),(60,-90)],9),[26]*3)),'#5a5e70',(),1,3,0))
    q.bb(0,0,2760,1.,traseiro,afunda=afunda);atras and atras(q)
    q.bb(-560,0,1760,1.,banco);q.bb(560,0,1760,1.,banco);passag and passag(q);frente and frente()
    if volante_:
        q.bb(520,-890,1150,.80,volanteF,T=T)
        q.plano(None,(-1290,-860,250),(1,0,0),(0,0,1),2580,760,1,'#2a2e3e');[q.plano(None,(x,-864,820),(1,0,0),(0,0,1),420,90,1,'#0c0e16') for x in(-1000,-430,740)];q.plano(None,(-1290,-866,996),(1,0,0),(0,0,1),2580,14,1,'#6a7490')
    if not M.aux: q.fx.append(lambda c:chuvisco(c,T))
def chuvisco(c,T,n=26):
    """gotas escorrendo no vidro entre a câmera e a cena"""
    r=random.Random(7)
    for i in range(n): x,y0,v=r.uniform(0,1080),r.uniform(-300,1900),r.uniform(10,90);y=(y0+T*v*(1+.6*math.sin(T*.9+i)))%2200-140;e=r.uniform(4,11);c.drawPath(cur([(x,y-e*2.4),(x+e*.8,y),(x,y+e),(x-e*.8,y)]),_t('#cfe0ff',a=.20));c.drawPath(oval(x-e*.2,y,e*.24,e*.3),_t('#ffffff',a=.55))
LAMP=.62
def luzT(T,t0=0.,per=LAMP): return .05+.95*passa(T-t0,1.,per)
# ---------- olhando para a frente (visão de quem dirige)
def espelho(c,T,cena,l=1.):
    """retrovisor interno; cena(c) desenha o banco de trás em coordenadas do espelho (±430 x ±150)"""
    forma(c,ret(-22,-330,22,-150),'#14161e',(),1,4,3);P=cur([(-440,-120),(-300,-168),(300,-168),(440,-120),(452,60),(400,140),(0,166),(-400,140),(-452,60)]);forma(c,P,'#14161e',(),1,9,0);c.save();c.scale(.93,.86);c.clipPath(P,skia.ClipOp.kIntersect,True);cena(c);c.restore();traco(c,[(-392,-84),(-250,-126),(-90,-134)],'#8aa0c8',7)
def bancoE(T,l,quem=0,v=1.):
    """conteúdo do espelho: banco de trás; quem 0 vazio, 1 cabeça baixa, 2 debruçada olhando, 3 colada no encosto dele"""
    k=lambda co:mistura('#04050a',co,min(1.,.10+.9*l))
    def f(c):
        forma(c,ret(-470,-200,470,200),k('#2a2c3c'),(),None,1,0);forma(c,pol([(-330,-150),(330,-150),(380,20),(-380,20)]),k('#3a2418'),(),1,5,14)
        if not M.aux:
            for i in range(4): u=((T*v*1.3+i/4)%1);x=300*(1-u);[c.drawPath(oval(s*x*.9,-120+100*u,34*(1-u)+4,14*(1-u)+2),tin(k('#ffb860'))) for s in(-1,1)]
        for x in(-250,250): forma(c,cur([(x-74,-10),(x,-26),(x+74,-10),(x+78,50),(x-78,50)]),k('#3c4056'),(),1,4,0)
        forma(c,cur([(-440,50),(-200,26),(200,26),(440,50),(460,200),(-460,200)]),k('#3c4056'),[(cur([(120,20),(480,30),(480,220),(180,220)]),k('#181a28'))],1,5,0)
        if quem: c.save();x,y,e=((0,10,.30),(-40,-30,.46),(150,0,.78))[quem-1];c.translate(x,y);c.scale(e,e);velha(c,T,baixa=1. if quem==1 else 0.,cinto=quem==1,cobre=(0,.9,.25,.15)[quem],gira=(0,0,10,-12)[quem],sil=1-min(1.,.16+.86*l),olho=1.,yaw=.4 if quem==2 else 0.);c.restore()
        for s in(-1,): c.save();c.translate(s*400,0);forma(c,cur([(-130,-60),(0,-84),(130,-60),(150,60),(170,220),(-170,220),(-150,60)]),k('#20222e'),(),1,5,0);c.restore()
    return f
def painel(q,T,g=0.,cinto=0.,maos=True,esp=None,k=13,y=0.,l=.6):
    """painel, volante e mãos vistos do banco do motorista (x=-300)"""
    q.molha=0.
    EST_=EST[k];A,S,_,_=elenco._P[EST_[0]];ro=EST_[3];RS=mistura(ro,'#1a1440',.55)
    def pa(c):
        forma(c,cur([(-1500,-60),(-700,-150),(-260,-230),(0,-250),(260,-230),(640,-130),(1700,-60),(1700,1500),(-1500,1500)]),'#23262f',[(cur([(-1500,60),(-300,-60),(0,-90),(300,-60),(1700,60),(1700,1560),(-1500,1560)]),'#101219')],1,8,0)
        for x,r in((-130,96),(130,96)): forma(c,oval(x,-70,r,r),'#0a0b10',(),1,5,0);emite(c,lambda c,x=x,r=r:(_r(c,x,-70,220,'#4a9aff',.25),[c.drawPath(pol([(x+math.cos(a)*r*.72,-70+math.sin(a)*r*.72),(x+math.cos(a)*r*.88,-70+math.sin(a)*r*.88)],False),_t('#a0d8ff',5,a=.9)) for a in np.arange(2.4,7.1,.36)],(lambda a:c.drawPath(pol([(x,-70),(x+math.cos(a)*r*.66,-70+math.sin(a)*r*.66)],False),_t('#ff5a30',7)))(3.9+.8*(x>0)+.08*math.sin(T*3))),(x-220,-290,x+220,150))
        if cinto: emite(c,lambda c:(_r(c,0,-150,260,'#ff1a10',.7*cinto),icone(c,0,-146,.42,cinto)),(-260,-410,260,110))
        forma(c,ret(480,30,1000,330),'#0a0b10',(),1,5,14);emite(c,lambda c:(_r(c,740,180,420,'#3a7aff',.22),c.drawPath(ret(500,50,980,310),_t('#1a3a78',a=.8)),c.drawPath(cur([(560,290),(640,210),(760,230),(860,70)],False),_t('#60c8ff',14)),c.drawPath(oval(860,90,16,16),_t('#ffffff'))),(320,-240,1160,600))
    q.bb(-300,-1010+y,1150,1.,pa)
    def vo(c):
        volante(c,g)
        if maos:
            for s in(-1,1):
                a=math.radians(g-90+s*62);x,y_=math.cos(a)*340,math.sin(a)*340;P_,U,d,n,w,p,som=corpo.anat(((s*560,820),(s*470,300),(x+s*30,y_+70)),corpo.BRACO,(1.9,1.6,1.4),s);forma(c,p,ro,[(som,RS)],1,6,0);F=[]
                for j in range(4): b=a+(j-1.5)*.17;o=np.array([math.cos(b),math.sin(b)]);F+=corpo.dedo_([o*402,o*376+[0,-6],o*300],[54,56,44])
                forma(c,corpo.une(cur([(x+s*58,y_+86),(x+s*84,y_-20),(x+s*52,y_-74),(x+s*2,y_-60),(x-s*10,y_+30)]),*F),A,[(cur([(x+20,y_+100),(x+100,y_+90),(x+100,y_-90),(x+40,y_-60)]),S)],1,5,0)
    q.bb(-300,-760+y,860,.92,vo)
    if esp: q.bb(140,-1950,1000,1.,espelho,T=T,cena=esp)
    [q.plano(None,(x,-2700,700),(.0,0,1),(0,1,0),500,1900,1,'#1c1f2c') for x in(-1080,1500)];q.plano(None,(-1300,-2330,700),(1,0,0),(0,0,1),2900,600,1,'#2c3040')
def icone(c,x,y,e,a):
    """luz de cinto no painel (desenho, sem letra)"""
    c.save();c.translate(x,y);c.scale(e,e);k='#ff3a24';c.drawPath(oval(0,-104,44,44),_t(k,a=a));c.drawPath(cur([(-60,-40),(0,-56),(60,-40),(84,60),(70,130),(-70,130),(-84,60)]),_t(k,a=a));c.drawPath(pol([(-64,-34),(76,120)],False),_t('#200404',26));c.drawPath(pol([(-64,-34),(76,120)],False),_t('#ffd0c0',10,a=a));c.restore()
def tunel(q,T,vel=5600.,l=1.,boca=None,fim_=None):
    """túnel comprido: lâmpadas de sódio vindo na nossa direção, faixas na parede"""
    q.amb=(.028+.05*l,.020+.028*l,.030);q.neb=('#1a0a08',9500.);q.molha=.75;M.fil='#ffb060';L_=8400;W_=2500;Hh=4300
    q.plano(None,(-W_,0,-900),(1,0,0),(0,0,1),2*W_,L_+900,1,'#24222a');q.plano(None,(-W_,-Hh,-900),(1,0,0),(0,0,1),2*W_,L_+900,1,'#3a2a26')
    for s in(-1,1):
        q.plano(None,(s*W_,-Hh,-900),(0,0,1),(0,1,0),L_+900,Hh,1,'#7a5238');q.plano(None,(s*W_*.998,-1500,-900),(0,0,1),(0,1,0),L_+900,230,1,'#e0c090');q.plano(None,(s*W_*.99,-560,-900),(0,0,1),(0,1,0),L_+900,560,1,'#3a3234')
        for i in range(9): z=(i*1050-T*vel)%9450-1000;q.plano(None,(s*W_*.996,-Hh,z),(0,0,1),(0,1,0),150,Hh-560,1,'#4a2e24')
    for i in range(8): z=(i*1200-T*vel)%9600-1000;q.plano(None,(-70,-3,z),(1,0,0),(0,0,1),140,560,1,'#e8d8b0')
    q.plano(None,(-W_,-Hh,L_),(1,0,0),(0,1,0),2*W_,Hh,1,'#120806')
    for i in range(6):
        z=(i*vel*LAMP-T*vel)%(6*vel*LAMP)-600
        if z<L_ and z>100:
            for s in(-1,1): q.bb(s*1500,-Hh+90,z,1.,lambda c:emite(c,lambda c:(_r(c,0,0,1000,'#ff8a30',.5*l),c.drawPath(ret(-330,-40,330,40),_t('#ffe0a8',a=l))),(-1000,-1000,1000,1000)))
            q.lz((0,-Hh+500,z),'#ff9040',1.5*l,3600)
def rodovia(q,T,vel=5200.,antes=None):
    """estrada asfaltada de madrugada, chuva, mureta e mato"""
    q.amb=(.055,.075,.17);q.molha=1.;M.fil='#8ab0ff';q.neb=('#0c1434',12500.);ceuF(q,T,300,('#070a22','#0e1440','#182058','#283072'));q.bb(-2600,-6200,15000,1.,lambda c:emite(c,lambda c:(_r(c,0,0,3000,'#8ab0ff',.45),c.drawPath(oval(0,0,760,760),_t('#eef0e4'))),(-3000,-3000,3000,3000)))
    q.plano(None,(-30000,0,-900),(1,0,0),(0,0,1),60000,16500,1,'#16282c');q.plano(None,(-2600,-2,-900),(1,0,0),(0,0,1),5200,15000,1,'#20222e');[q.plano(None,(x,-4,-900),(1,0,0),(0,0,1),110,15000,1,'#c8c8c0') for x in(-2350,2240)]
    for i in range(9): z=(i*1500-T*vel)%13500-900;q.plano(None,(-60,-4,z),(1,0,0),(0,0,1),120,640,1,'#e0d8b0')
    for s in(-1,1):
        q.plano(None,(s*2750,-520,-900),(0,0,1),(0,1,0),15000,240,1,'#8a90a4')
        for i in range(12): z=(i*1100-T*vel)%13200-900;q.bb(s*2750,0,z,1.,lambda c:forma(c,ret(-40,-560,40,0),'#6a7088',(),1,4,2))
        for i in range(10): z=(i*1300+(s>0)*600-T*vel)%13000-900;q.bb(s*(3700+500*(i%2)),0,z,1.4,seca if i%3==0 else arvoreQ,**({} if i%3==0 else dict(t=T,s=i)))
    for i in range(4):
        z=(i*3300-T*vel)%13200-900;z>200 and q.bb(-2700,0,z,1.,poste_)
        if z>0: q.lz((-1700,-3000,z),'#ffb868',1.5,3800)
    vel and chuvaF(q,T)
    if antes: antes(q)
def poste_(c): forma(c,pol(tubo(cat([(0,0),(0,-3000),(200,-3280),(600,-3300)],13),[60,40,30])),'#2a2c3a',(),1,4,0);emite(c,lambda c:(_r(c,620,-3260,900,'#ffb050',.5),c.drawPath(oval(620,-3270,130,34),_t('#fff0d0'))),(-300,-4200,1540,-2350))
# ---------- o carro por fora
def _rod(c,x,y,r,a): forma(c,oval(x,y,r,r),'#12131a',(),1,6,0);forma(c,oval(x,y,r*.62,r*.62),'#8a90a0',[(oval(x+r*.2,y+r*.2,r*.6,r*.6),'#3a4054')],1,4,0);[traco(c,[(x,y),(x+math.cos(a+j*1.257)*r*.56,y+math.sin(a+j*1.257)*r*.56)],'#2a2e3c',12) for j in range(5)]
def carroT(c,T,quem=0,luz=1.,cor=COR,freio=0.,motorista=True):
    """de trás; (0,0) = chão"""
    S=mistura(cor,'#0a1030',.62);[forma(c,cur([(s*760-130,-330),(s*760+130,-330),(s*760+130,0),(s*760-130,0)]),'#101118',(),1,6,0) for s in(-1,1)]
    forma(c,cur([(-560,-1500),(-300,-1560),(300,-1560),(560,-1500),(740,-1000),(900,-880),(950,-600),(930,-230),(-930,-230),(-950,-600),(-900,-880),(-740,-1000)]),cor,[(cur([(260,-1580),(1000,-1500),(1000,-200),(420,-200),(520,-800)]),S)],1,9,0);V=pol([(-500,-1440),(500,-1440),(640,-990),(-640,-990)]);forma(c,V,'#0c1428',(),1,7,30)
    c.save();c.clipPath(V,skia.ClipOp.kIntersect,True);[forma(c,cur([(x-110,-1210),(x,-1240),(x+110,-1210),(x+120,-960),(x-120,-960)]),'#1e2436',(),1,5,0) for x in(-330,330)]
    if motorista: c.save();c.translate(-330,-1200);c.scale(.62,.62);corpo.nuca(c,T,13);c.restore()
    if quem: c.save();c.translate(20,-1175);c.scale(.60,.60);[forma(c,p,'#c8ccd4' if quem<2 else '#8a94a8',[(p2,'#4a5468')],1,7,0) for p,p2 in((cur([(0,-262),(110,-240),(180,-130),(200,60),(230,420),(-230,420),(-200,60),(-180,-130),(-110,-240)]),cur([(50,-270),(260,-200),(260,440),(90,440),(120,0)])),)];[traco(c,[(x*.3,-240),(x,-60),(x*1.1,360)],'#6a7488',8) for x in(-140,-80,-20,40,100,150)];c.restore()
    c.restore();traco(c,[(-420,-1400),(-500,-1130)],'#8aa4d8',10);[traco(c,[(-560+j*0,-1050-j*70),(560,-1050-j*70)],'#3a4258',3) for j in range(5)]
    forma(c,ret(-300,-640,300,-450),'#e4e4dc',(),1,5,8);forma(c,cur([(-930,-420),(930,-420),(940,-240),(-940,-240)]),mistura(cor,'#10142a',.45),(),1,6,0)
    for s in(-1,1): forma(c,cur([(s*600,-820),(s*890,-800),(s*910,-600),(s*620,-620)]),'#8a1420',(),1,6,0);emite(c,lambda c,s=s:(_r(c,s*750,-710,700+300*freio,'#ff1a18',(.42+.4*freio)*luz),c.drawPath(cur([(s*630,-790),(s*860,-775),(s*880,-625),(s*650,-645)]),_t('#ff6a50',a=.85*luz))),(s*750-1000,-1710,s*750+1000,290))
def carroF(c,T,luz=1.,cor=COR,bat=0.,quem=0):
    """de frente"""
    S=mistura(cor,'#0a1030',.62);[forma(c,ret(s*760-130,-330,s*760+130,0),'#101118',(),1,6,10) for s in(-1,1)]
    forma(c,cur([(-560,-1500),(-300,-1560),(300,-1560),(560,-1500),(740,-1000),(900,-860),(950,-560),(930,-200),(-930,-200),(-950,-560),(-900,-860),(-740,-1000)]),cor,[(cur([(260,-1580),(1000,-1500),(1000,-180),(420,-180),(520,-800)]),S)],1,9,0);V=pol([(-500,-1440),(500,-1440),(660,-980),(-660,-980)]);forma(c,V,'#0c1428',(),1,7,30)
    if quem==1: c.save();c.clipPath(V,skia.ClipOp.kIntersect,True);c.translate(320,-1170);c.scale(.62,.62);elenco.cabecaG(c,T,13,ab=.9);c.restore()
    traco(c,[(-420,-1400),(-520,-1100)],'#8aa4d8',10);traco(c,[(-640,-900),(0,-940),(640,-900)],S,10);forma(c,cur([(-420,-600),(420,-600),(380,-430),(-380,-430)]),'#1a1c28',(),1,6,0);[traco(c,[(-380,-560+j*44),(380,-560+j*44)],'#6a7084',6) for j in range(3)]
    if bat:
        forma(c,pol([(-200,-960),(-60,-1010),(40,-940),(180,-1000),(240,-820),(160,-560),(120,-300),(-60,-240),(-160,-420),(-100,-620),(-240,-780)]),mistura(cor,'#0a1030',.5),[(pol([(20,-960),(240,-1000),(240,-300),(40,-260),(60,-600)]),'#12162a')],1,8,6);[traco(c,p,'#c8d4f0',6) for p in([(-120,-1400),(-40,-1240),(60,-1200),(90,-1010)],[(-40,-1240),(-200,-1180),(-260,-1040)],[(60,-1200),(240,-1260)])]
    for s in(-1,1): forma(c,cur([(s*560,-820),(s*870,-790),(s*890,-600),(s*590,-600)]),'#c8d0dc',(),1,6,0);luz and emite(c,lambda c,s=s:(_r(c,s*720,-700,1300,'#dfe8ff',.55*luz),c.drawPath(oval(s*720,-700,110,80),_t('#ffffff',a=luz))),(s*720-1300,-2000,s*720+1300,600))
def carroL(c,T,porta=0.,cor=COR,roda=0.,quem=0,vidro='#16233e',espuma=0.,motorista=False,luz=1.):
    """de lado, frente para a direita; porta 0..1 = porta de trás aberta"""
    S=mistura(cor,'#0a1030',.60);forma(c,cur([(-2080,-420),(-2100,-820),(-1960,-980),(-1500,-1030),(-1060,-1470),(-560,-1560),(200,-1550),(640,-1440),(1080,-1020),(1760,-920),(2060,-760),(2100,-420),(2000,-260),(-1980,-260)]),cor,[(cur([(-2120,-560),(0,-620),(2140,-560),(2140,-220),(-2120,-220)]),S)],1,9,0)
    W1=pol([(-960,-1060),(-820,-1400),(-560,-1470),(-140,-1475),(-140,-1060)]);W2=pol([(-60,-1060),(-60,-1475),(200,-1465),(560,-1360),(860,-1060)])
    for W_ in(W1,W2): forma(c,W_,vidro,(),1,7,16)
    if quem: c.save();c.clipPath(W1,skia.ClipOp.kIntersect,True);c.translate(-400,-1230);c.scale(.62,.62);velha(c,T,baixa=1.,cobre=1.,sil=.25,gira=12);c.restore()
    if motorista: c.save();c.clipPath(W2,skia.ClipOp.kIntersect,True);c.translate(260,-1230);c.scale(.62,.62);elenco.cabecaG(c,T,13,ab=.9,yaw=.6);c.restore()
    [traco(c,p,'#6a8ac0',8) for p in([(-760,-1360),(-880,-1100)],[(20,-1420),(-10,-1120)],[(120,-1420),(80,-1120)])]
    traco(c,[(-100,-1500),(-100,-420),(-80,-300)],TINTA_,9);traco(c,[(900,-1050),(880,-600),(760,-300)],TINTA_,9);traco(c,[(-1060,-1050),(-960,-760),(-820,-560),(-760,-300)],TINTA_,9);[forma(c,ret(x,-900,x+150,-862),'#e8ecf4',(),1,4,12) for x in(-330,620)]
    if porta>.01:
        vao=pol([(-1030,-1080),(-840,-1440),(-560,-1510),(-110,-1510),(-110,-330),(-760,-330),(-840,-560),(-960,-780)]);forma(c,vao,'#06070e',(),1,8,10);w=1-.72*porta;a=-110-860*w;b=-110;y=60*porta   # a porta gira para fora: encurta e desce um pouco
        forma(c,pol([(b,-1510),(b,-330),(a+100*w,-330+y),(a,-780+y),(a,-1080+y),(a+190*w,-1450+y*.4)]),cor,[(pol([(b,-800),(b,-320),(a,-300+y),(a,-740+y)]),S)],1,9,10);forma(c,pol([(b-40*w,-1470),(b-40*w,-1060),(a+40*w,-1060+y),(a+200*w,-1410+y*.4)]),vidro,(),1,6,8)
    for x in(-1330,1330): _rod(c,x,-250,270,roda)
    forma(c,cur([(1880,-800),(2060,-740),(2070,-600),(1880,-620)]),'#e8ecf4',(),1,6,0);forma(c,cur([(-2080,-860),(-1920,-880),(-1920,-680),(-2090,-660)]),'#a01824',(),1,6,0)
    if luz: emite(c,lambda c:(_r(c,2040,-690,1200,'#dfe8ff',.45*luz),_r(c,-2060,-760,800,'#ff2018',.45*luz)),(-2900,-1960,3300,520))
    if espuma:
        r=random.Random(3)
        for i in range(70):
            x,y=r.uniform(-1900,1900),r.uniform(-1500,-350)
            if abs(x)>700 and y<-1000: continue
            e=r.uniform(40,120);y+=((T*70*r.random())%200);forma(c,oval(x,y,e,e*.7),'#f4f8ff',[(oval(x+e*.3,y+e*.3,e*.9,e*.6),'#b8cce4')],1 if e>90 else None,3,0)
# ---------- lugares
def beco(q,T,antes=None,l=1.):
    """rua sem saída: muros altos, lâmpada pendurada, lixo, portão no fundo"""
    q.amb=(.06,.085,.14);q.neb=('#0a1830',9500.);q.molha=1.05;M.fil='#7ad0e0';ceuF(q,T,300,('#060a20','#0c1638','#142250','#1c2c60'));q.plano(None,(-2600,0,-900),(1,0,0),(0,0,1),5200,7000,1,'#1e2430')
    for s in(-1,1):
        q.plano(None,(s*2600,-4600,-900),(0,0,1),(0,1,0),7000,4600,1,('#4a3a42','#3a4450')[s>0]);q.plano(None,(s*2590,-800,-900),(0,0,1),(0,1,0),7000,800,1,'#28303c')
        for i in range(14): q.plano(None,(s*2594,-4400+i*270,-900),(0,0,1),(0,1,0),7000,10,1,'#241c26')
        for z,y in((900,-3100),(2900,-3000),(4700,-3200)): q.plano(None,(s*2580,y,z),(0,0,1),(0,1,0),620,860,1,'#14161e');s<0 and z==2900 and (q.plano(None,(s*2576,y+50,z+50),(0,0,1),(0,1,0),520,760,1,'#e8a040'))
    q.plano(None,(-2600,-3800,6000),(1,0,0),(0,1,0),5200,3800,1,'#3c3440');[q.plano(None,(-2600,-3700+i*270,5990),(1,0,0),(0,1,0),5200,12,1,'#1e1822') for i in range(14)];q.bb(900,0,5960,1.,lambda c:(forma(c,ret(-620,-2300,620,0),'#2a4a52',[(ret(160,-2310,640,10),'#12242c')],1,8,4),[traco(c,[(x,-2280),(x,-10)],'#0e1a22',10) for x in range(-500,520,125)]))
    for x,z,co in((-2150,4600,'#2f5a4a'),(-1700,5000,'#4a4f5c'),(2150,3400,'#2f5a4a')): q.bb(x,0,z,1.,lambda c,co=co:(forma(c,pol([(-330,-820),(330,-820),(290,0),(-290,0)]),co,[(pol([(90,-830),(350,-830),(300,10),(120,10)]),mistura(co,'#04060c',.6))],1,7,8),forma(c,pol([(-370,-900),(370,-940),(370,-830),(-370,-800)]),mistura(co,'#ffffff',.1),(),1,6,8)))
    a=.14*math.sin(T*1.6);q.bb(-300,-4300,3600,1.,lambda c:(c.rotate(math.degrees(a)),traco(c,[(0,-300),(0,900)],'#0a0c14',9),forma(c,pol([(-150,1010),(-50,890),(50,890),(150,1010)]),'#4a5a5a',(),1,6,4),emite(c,lambda c:(_r(c,0,1040,1500,'#d8ffb0',.42*l),c.drawPath(oval(0,1030,64,48),_t('#f8ffe0',a=l))),(-1500,-460,1500,2540))));q.lz((-300-math.sin(a)*1000,-3200,3500),'#c8f0a0',2.2*l,4800,True);q.molha>0 and chuvaF(q,T,70,.22)
    if antes: antes(q)
def posto(q,T,antes=None):
    """posto de gasolina vazio, cobertura branca de luz fria"""
    q.amb=(.055,.085,.11);q.neb=('#0c1c30',14000.);q.molha=.9;M.fil='#a0f0ff';ceuF(q,T,300,('#060a20','#0c1638','#142250','#20306a'));q.plano(None,(-20000,0,-900),(1,0,0),(0,0,1),40000,13000,1,'#283442')
    q.plano(None,(-3600,-4300,300),(1,0,0),(0,0,1),7200,5400,1,'#4a6470');q.plano(None,(-3600,-4900,300),(1,0,0),(0,1,0),7200,600,1,'#1a8a6a');q.plano(None,(-3600,-4640,296),(1,0,0),(0,1,0),7200,110,1,'#f0d040')
    for x in(-2500,0,2500):
        for z in(1700,4300): q.bb(x,-4290,z,1.,lambda c:emite(c,lambda c:(_r(c,0,0,1100,'#c8fff4',.40),c.drawPath(ret(-420,-24,420,24),_t('#f4fffc'))),(-1100,-1100,1100,1100)))
    for x in(-2700,2700): q.plano(None,(x-130,-4300,4600),(1,0,0),(0,1,0),260,4300,1,'#e4ecec')
    def bomba(c): forma(c,pol([(-330,-1900),(330,-1900),(330,0),(-330,0)]),'#e4ecec',[(pol([(110,-1910),(340,-1910),(340,10),(150,10)]),'#5a7884')],1,8,16);forma(c,ret(-270,-1800,270,-1400),'#0e2a30',(),1,5,10);emite(c,lambda c:(_r(c,0,-1600,420,'#5affc8',.3),[c.drawPath(ret(-220+j*150,-1740,-110+j*150,-1470),_t('#8affe0',a=.55+.3*math.sin(T*3+j))) for j in range(3)]),(-430,-2030,430,-1170));forma(c,ret(-330,-1330,330,-1230),'#1a8a6a',(),1,5,2);[(forma(c,ret(s*170-50,-1180,s*170+50,-880),'#2a3038',(),1,5,10),traco(c,[(s*170,-900),(s*330,-500),(s*380,-760),(s*300,-1160)],'#14181e',26)) for s in(-1,1)]
    q.bb(-1500,0,3300,1.,bomba);q.bb(1900,0,4200,1.,bomba)
    def loja(c): forma(c,ret(-2600,-2600,2600,0),'#3a5a62',(),1,9,4);emite(c,lambda c:(_r(c,0,-1100,2300,'#ffe8a8',.28),[c.drawPath(ret(x,-2000,x+1050,-200),_t('#ffdc90',a=.8)) for x in(-2400,-1250,-100,1050)]),(-2900,-3400,2900,1200));[forma(c,ret(-2300+i*330,-1500+(i%3)*160,-2060+i*330,-220),('#7a4a3a','#4a6a4a','#6a5a7a')[i%3],(),1,5,4) for i in range(14)] if not M.aux else 0
    q.bb(900,0,9000,1.,loja);[q.lz((x,-3300,z),'#c8fff0',1.15,4600,x==0 and z==1700) for x,z in((0,1700),(-2300,2600),(2300,2600),(0,4600))]
    if antes: antes(q)
def lavajato(q,T,antes=None):
    """lava-rápido de dia: azulejo, sol, água no chão"""
    q.amb=(.24,.24,.24);q.neb=('#c8dce0',30000.);q.molha=1.;M.fil='#fff0c8';ceuF(q,T,300,('#3a9ae0','#62b4ea','#98d0ee','#f0e8c0'));q.plano(None,(-20000,0,-900),(1,0,0),(0,0,1),40000,13000,1,'#9aa8a4');q.plano(None,(-3600,-3400,5200),(1,0,0),(0,1,0),7200,3400,1,'#48b0b8');[q.plano(None,(-3600+i*300,-3400,5190),(1,0,0),(0,1,0),14,3400,1,'#2a7a88') for i in range(25)];[q.plano(None,(-3600,-3400+i*300,5190),(1,0,0),(0,1,0),7200,14,1,'#2a7a88') for i in range(12)]
    pass;[q.plano(None,(-3900+i*600,-3900,4990),(1,0,0),(0,1,0),300,420,1,('#e84a3a','#f4f0e4')[i%2]) for i in range(13)];[q.plano(None,(-3600+i*600,-3900,4990),(1,0,0),(0,1,0),300,420,1,('#f4f0e4','#e84a3a')[i%2]) for i in range(0)]
    for x in(-3300,3200): q.plano(None,(x,-3500,5000),(1,0,0),(0,1,0),260,3500,1,'#f0ece0')
    for x,co in((-2500,'#3a6ae0'),(-2100,'#e8b83a')): q.bb(x,0,4600,1.,lambda c,co=co:forma(c,pol([(-190,-460),(190,-460),(150,0),(-150,0)]),co,[(pol([(50,-470),(200,-470),(160,10),(70,10)]),mistura(co,'#0a1030',.55))],1,6,6))
    q.lz((-1700,-5200,-900),'#fff0d0',1.6,9000,True);q.lz((1800,-3000,1500),'#c8f0ff',.7,4500)
    if antes: antes(q)
def molhado(q,T):
    def f(c):
        r=random.Random(6)
        for i in range(70): u=(r.random()+T*r.uniform(1.,1.8))%1;x=1100-u*900+r.uniform(-60,60);y=600+520*u*u-260*u+r.uniform(-140,140);c.drawPath(oval(x,y,r.uniform(2,7),r.uniform(3,9)),_t('#ffffff',a=.7*(1-u)))
    q.fx.append(f)
def quartoN(q,T,abajur=0.,lua=1.):
    """quarto novo, de noite: parede verde, guarda-roupa, ventilador, janela com persiana"""
    q.amb=(.028+.05*abajur,.05+.035*abajur,.085);q.neb=('#06101c',9000.);q.molha=.2;M.fil='#7ac0e0' if abajur<.5 else '#ffd090';caixaS(q,-1900,1900,-900,2900,2900,'piso','#3f6a5e','#33584f','#182c34','#e0d8c4')
    def gr(c): forma(c,ret(-520,-2300,520,0),'#6a4632',[(ret(170,-2310,540,10),'#2e1c1c')],1,8,4);traco(c,[(0,-2280),(0,-20)],'#1c1014',10);[forma(c,oval(s*60,-1100,18,40),'#d8b060',(),1,4,0) for s in(-1,1)]
    q.bb(-1280,0,2700,1.,gr)
    def jn(c):
        forma(c,ret(-420,-500,420,500),'#e0d8c4',(),1,7,4);forma(c,ret(-370,-450,370,450),'#1c3c7a',(),1,5,2);emite(c,lambda c:_r(c,0,0,900,'#8ab4ff',.30*lua),(-900,-900,900,900));[forma(c,ret(-380,-440+i*90,380,-396+i*90),'#c8d0d8',[(ret(-380,-412+i*90,380,-390+i*90),'#5a6a88')],1,3,2) for i in range(10)]
    q.bb(1150,-1850,2880,1.,jn);q.lz((900,-2100,1900),'#8ab4ff',1.35*lua,3400,True)
    def ab(c): forma(c,pol(tubo([(0,20),(0,300)],[30,70])),'#8a9aa8',(),1,4,0);forma(c,pol([(-90,-150),(90,-150),(150,50),(-150,50)]),mistura('#4a4a50','#ffc870',abajur),[(pol([(50,-160),(170,-160),(170,60),(80,60)]),mistura('#22242c','#d88a40',abajur))],1,5,8);abajur>.02 and emite(c,lambda c:(_r(c,0,-20,620,'#ffb050',.5*abajur),c.drawPath(pol([(-84,-140),(84,-140),(142,42),(-142,42)]),_t('#ffdc90',a=.7*abajur))),(-620,-640,620,600))
    q.bb(1330,0,2450,1.,lambda c:forma(c,ret(-260,-820,260,0),'#6a4632',[(ret(80,-830,280,10),'#2e1c1c')],1,6,4));q.bb(1330,-1130,2440,1.,ab);abajur>.02 and q.lz((1150,-1250,2150),'#ffb868',2.*abajur,3800,True)
def camaC(q,T,k=13,dente=0.,z=1950,x=-360,acorda=0.,cor='#8a3a4a',**kw):
    """cama de casal vista dos pés; ele dorme à esquerda; dente = o colchão afundando do outro lado"""
    S_=mistura(cor,'#0a0820',.58);Z_=mistura(cor,'#ffffff',.2);r=math.sin(T*1.5)
    q.bb(0,0,z+430,1.,lambda c:forma(c,cur([(-1050,-1230),(0,-1370),(1050,-1230),(1070,0),(-1070,0)]),'#5a3a2c',[(cur([(280,-1400),(1160,-1270),(1160,20),(560,20)]),'#24141a')],1,7,0))
    for s,d in((-1,0),(1,dente)): q.bb(s*440,-820+70*d,z+330,1.,lambda c,d=d:forma(c,cur([(-390,-150),(0,-196+60*d),(390,-150),(420,130),(0,180),(-420,130)]),'#dfe6ee',[(cur([(100,-210),(480,-190),(480,200),(130,190)]),'#7c88b0')],1,5,0))
    q.bb(x-60,-850-4*r-60*acorda,z+250,.94,lambda c:(c.rotate(6-8*acorda),elenco.cabecaG(c,T,k,**kw)))
    D_=dente*150;P=[(-1000,-520),(-760,-650-8*r),(-520,-790-16*r),(-330,-830-18*r),(-140,-770-12*r),(80,-640+D_*.2),(260,-600+D_*.7),(440,-590+D_),(620,-600+D_*.7),(800,-600+D_*.15),(1000,-520)]
    def cob(c):
        forma(c,cur(P+[(1080,0),(-1080,0)]),cor,[(cur([(-250,-860),(-100,-600),(80,-300),(60,20),(-160,20),(-180,-400)]),S_),(cur([(640,-640+D_),(1100,-640),(1100,20),(740,20)]),S_)],1,7,0)
        if not M.aux:
            [traco(c,p,S_ if i%2 else Z_,9) for i,p in enumerate(([(-740,-560),(-640,-380),(-690,-150)],[(-480,-700),(-420,-460),(-500,-200)],[(-300,-720),(-220,-480),(-290,-240)],[(120,-520),(180,-330),(130,-120)]))]
            if dente>.03: [traco(c,[(440+math.cos(a)*(330+40*math.sin(a*3)),-430+D_*.6+math.sin(a)*150),(440+math.cos(a)*200,-430+D_*.8+math.sin(a)*90),(440+math.cos(a)*90,-420+D_+math.sin(a)*40)],S_,11*dente) for a in np.arange(.2,6.3,.7)];c.drawPath(oval(440,-440+D_*.9,230,70),_tin(S_,blur=30,a=.7*dente))
    q.bb(0,0,z,1.,cob)
from motor import _tin
if __name__=='__main__':
    from motor import revela,fim,Cam3
    from seres import *
    T=float(sys.argv[1]) if len(sys.argv)>1 else 1.3;M.T=T;I_=[]
    def tst(P,fn,foco=2000,lz=()):
        q=Q(Cam3(*P[:6],f=P[6],foco=foco));q.teto=.62;[q.lz(*l) for l in lz];I=revela(q,fn);I_.append(cv2.resize(fim(I,0,sat=1.3),(360,640),interpolation=cv2.INTER_AREA))
    F_=lambda q:(lambda:q.bb(520,-1500,1500,1.,lambda c:elenco.cabecaG(c,T,13,ab=1.,medo=.6)))
    L_=[((300,-1700,500),'#a8c0ff',.8,1700)]
    J=[lambda:tst((120,-1560,-150,-3,0,3,900),lambda q:cabine(q,T,F_(q)),1500,L_),lambda:tst((120,-1560,-150,-3,0,3,900),lambda q:cabine(q,T,F_(q),atras=lambda q:q.bb(0,-1560,2600,1.,velha,t=T,baixa=1.,cinto=True)),1500,L_),
      lambda:tst((-250,-1600,-250,0,-2,0,900),lambda q:(tunel(q,T),painel(q,T,cinto=1.,esp=bancoE(T,1.,2))),2500,[((-300,-1500,300),'#ff9a50',.6,1600)]),lambda:tst((140,-1930,250,0,0,-4,900),lambda q:(tunel(q,T),painel(q,T,esp=bancoE(T,1.,3))),1000,[((-300,-1700,300),'#ff9a50',.9,1600)]),
      lambda:tst((300,-1500,-300,3,0,-4,850),lambda q:rodovia(q,T,antes=lambda q:q.bb(300,0,3300,1.,carroT,T=T,quem=1)),3300),lambda:tst((300,-1300,-500,3,-2,4,800),lambda q:beco(q,T,antes=lambda q:q.bb(300,0,3600,1.,carroL,T=T,porta=.8)),3300),
      lambda:tst((0,-1500,-600,0,-4,-4,760),lambda q:posto(q,T,antes=lambda q:q.bb(400,0,2900,1.,carroL,T=T,quem=1)),3000),lambda:tst((0,-1500,-600,0,-2,4,760),lambda q:lavajato(q,T,antes=lambda q:q.bb(300,0,3300,1.,carroL,T=T,espuma=1,luz=0)),3000),
      lambda:tst((0,-2200,-200,0,9,3,900),lambda q:(quartoN(q,T,0.),camaC(q,T,dente=1.,ab=.05)),2100,[((-300,-2300,500),'#a8c8ff',.7,2600)]),lambda:tst((200,-1100,-900,0,-3,3,820),lambda q:rodovia(q,T,0.,antes=lambda q:q.bb(100,0,2900,1.,carroF,T=T,bat=1,luz=.7)),3000)]
    import traceback
    for i,j in enumerate(J):
        try: j()
        except Exception: print(i,traceback.format_exc()[-500:]);I_.append(np.zeros((640,360,3),np.uint8))
    cv2.imwrite(B+'k29/s1.jpg',np.vstack([np.hstack(I_[:5]),np.hstack(I_[5:])]))
