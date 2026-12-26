"""predio.py — o prédio: guarita, parede de monitores, elevador espelhado, corredor, garagem, escada, fachada na chuva"""
from casa import *
from carro import ret,chuvaF,carroL,carroF,carroT,chuvisco
from base import _r,_t
from homem import homem
import carro
from elenco import _P
ACO,ACO2='#76839a','#4c566c'
FEED={}
def feed(n,T,v=8.):
    """quadro da câmera n (loop pré-pintado, 8 por segundo)"""
    if n not in FEED:
        p=B+f'k29/feed/{n}.npy';a=np.load(p) if os.path.exists(p) else np.full((2,300,400,3),40,np.uint8);FEED[n]=[skia.Image.fromarray(np.dstack([x,np.full(x.shape[:2],255,np.uint8)]).copy(order='C'),skia.kBGRA_8888_ColorType) for x in a]
    k=FEED[n];i=int(T*v)%(2*len(k)-2 or 1);return k[i if i<len(k) else 2*len(k)-2-i]
def chiado(c,T,w,h,a=1.):
    r=random.Random(int(T*24));[c.drawPath(ret(-w+r.random()*2*w,y,-w+r.random()*2*w,y+5),_t(('#e8f0ff','#6a7a90','#20283a')[r.randrange(3)],a=a*.7)) for y in range(int(-h),int(h),9) for _ in range(2)]
def tela(c,T,cena=None,w=300,h=225,forte=1.,moldura='#1b1e28',falha=0.,dentro=None,luz='#7ac8ff'):
    """monitor: cena = nome da câmera, None = apagado, 'x' = chiado"""
    rr=lambda a,b,c_,d,r_:(lambda p:(p.addRoundRect(skia.Rect.MakeLTRB(a,b,c_,d),r_,r_),p)[1])(skia.Path());forma(c,rr(-w-42,-h-36,w+42,h+54,34),moldura,[(cur([(w*.4,-h-60),(w+70,-h-60),(w+70,h+80),(w*.6,h+80)]),'#0a0b12')],1,8,0);P=rr(-w-4,-h-4,w+4,h+4,30);forma(c,P,'#080b14',(),1,5,0)
    def g(c):
        c.save();c.clipPath(P,skia.ClipOp.kIntersect,True)
        if cena=='x': c.drawPath(P,_t('#38465c'));chiado(c,T,w,h)
        elif cena:
            dx=falha*40*math.sin(T*70);c.drawImageRect(feed(cena,T),skia.Rect.MakeLTRB(-w-10+dx,-h-10,w+10+dx,h+10),skia.SamplingOptions(skia.FilterMode.kLinear),skia.Paint(AntiAlias=True,Color=skia.Color4f(1,1,1,forte)));falha>.02 and chiado(c,T,w,h,falha)
            y=-h+((T*.31)%1)*2*h;c.drawPath(ret(-w,y,w,y+46),_t('#ffffff',a=.07))
            for y in range(-h,h,7): c.drawPath(ret(-w-9,y,w+9,y+2.2),skia.Paint(AntiAlias=True,Color=C('#02040a',.34)))
        if dentro: dentro(c)
        c.drawPath(pol([(-w*.92,-h*.9),(-w*.35,-h*.9),(-w*.75,h*.5),(-w*.95,h*.5)]),_t('#cfe4ff',a=.07));c.restore()
        if cena: _r(c,0,0,w*1.7,luz,.12*forte)
    emite(c,g,(-w*1.7,-w*1.7,w*1.7,w*1.7));emite(c,lambda c:c.drawPath(oval(w-6,h+32,6,6),_t('#ff3a30' if not cena else '#5aff8a')),(w-20,h+18,w+10,h+44))
def caneca(c,T): forma(c,cur([(48,-86),(104,-92),(108,-24),(50,-20),(50,-38),(86,-44),(84,-74),(50,-70)]),'#c8443c',(),1,5,0);forma(c,cur([(-60,-120),(60,-120),(54,0),(-54,0)]),'#d8503f',[(cur([(14,-130),(80,-130),(80,10),(20,10)]),'#6e1c2c')],1,6,0);forma(c,oval(0,-120,60,14),'#2a1410',(),1,4,0);emite(c,lambda c:[c.drawPath(pol(tubo(cat([(x,-130),(x+16*math.sin(T*1.6+x),-210),(x-20*math.sin(T*1.2+x),-300),(x+26*math.sin(T+x),-390)],13),[5,14,20,8])),_t('#cfe0ff',a=.10)) for x in(-16,14)],(-90,-420,90,-110))
def cadeiraP(c,cor='#5a2430'):
    S=mistura(cor,'#07050f',.6);forma(c,cur([(-330,-1720),(-200,-1800),(0,-1820),(200,-1800),(330,-1720),(370,-1200),(340,-560),(-340,-560),(-370,-1200)]),cor,[(cur([(90,-1840),(460,-1800),(460,-520),(180,-520),(230,-1200)]),S)],1,8,0)
    if not M.aux: [traco(c,[(x,-1770),(x*1.1,-1200),(x,-620)],S,10) for x in(-190,190)];[c.drawPath(oval(x,y,12,12),tin(S)) for y in(-1500,-1100) for x in(-60,60)]
def sentadoC(c,T,k=13,g=0.):
    """alguém sentado, de costas: cadeira, ombros, nuca"""
    ro=EST[k][3];S=mistura(ro,'#101a4a',.6);b=5*math.sin(T*1.6);forma(c,cur([(-90,170),(-220,220-b),(-330,320-b),(-380,640),(-360,900),(360,900),(380,640),(330,320-b),(220,220-b),(90,170)]),ro,[(cur([(60,160),(460,240),(460,960),(120,960),(190,560)]),S)],1,7,0);c.save();c.rotate(g+1.5*math.sin(T*.9));forma(c,pol([(-66,120),(66,120),(76,250),(-76,250)]),_P[EST[k][0]][1],(),1,3,8);corpo.nuca(c,T,k);c.restore();c.save();c.translate(0,2060);cadeiraP(c);c.restore()
LAY=[(-370,-2160),(370,-2160),(-370,-1560),(370,-1560)]
def monitores(q,T,cenas,forte=1.,falha=(0,0,0,0),dia=0.,z=1700,luz='#6ab8ff'):
    """parede com 4 monitores e a mesa; cenas = nome de cada câmera"""
    q.amb=(.07+.12*dia,.085+.10*dia,.14+.05*dia);q.neb=('#0a1024',12000.);q.molha=0.;M.fil='#8ad0ff';q.plano(None,(-2600,-3600,z+260),(1,0,0),(0,1,0),5200,3600,1,'#4c7484');q.plano(None,(-2600,-1000,z+256),(1,0,0),(0,1,0),5200,40,1,'#c8a050');q.plano(None,(-2600,-3400,-400),(1,0,0),(0,0,1),5200,2400,1,'#28323e')
    for x in(-2300,2300): q.plano(None,(x,-3600,-400),(0,0,1),(0,1,0),2100,3600,1,'#34505e')
    q.bb(0,-1860,z+150,1.,lambda c:(forma(c,ret(-860,-660,860,660),'#262a38',[(ret(300,-680,900,680),'#11131d')],1,9,16),[traco(c,cat([(x,640),(x+40*math.sin(T*.8+x),760),(x*.6,900)],7),'#0b0c14',16) for x in(-500,-160,240,560)]))
    for i,(x,y) in enumerate(LAY):
        q.bb(x,y,z,1.,tela,T=T+i*.7,cena=cenas[i],forte=forte,falha=falha[i],luz=luz)
        if cenas[i]: q.lz((x*.9,y+60,z-420),luz,.50*forte*(1+.10*math.sin(T*23+i)),2100)
    q.plano(None,(-1500,-960,z-760),(1,0,0),(0,0,1),3000,1000,1,'#7a4a34');q.plano(None,(-1500,-960,z-762),(1,0,0),(0,1,0),3000,90,1,'#4a2a24')
    q.bb(-760,-960,z-420,1.,caneca,T=T);q.bb(330,-960,z-500,1.,lambda c:(forma(c,cur([(-330,-40),(330,-40),(370,10),(-370,10)]),'#2a2e3c',(),1,6,4),M.aux or [c.drawPath(ret(-300+j*58,-32+i*13,-256+j*58,-23+i*13),tin('#59627a')) for j in range(11) for i in range(3)]))
    def fone(c): forma(c,cur([(-130,-60),(130,-60),(160,0),(-160,0)]),'#b8b0a0',[(cur([(40,-70),(180,-70),(180,10),(60,10)]),'#5a5560')],1,6,0);forma(c,cur([(-170,-120),(-90,-128),(-70,-92),(70,-92),(90,-128),(170,-120),(160,-66),(-160,-66)]),'#d0c8b8',(),1,6,0)
    q.bb(860,-960,z-300,1.,fone)
def guarita(q,T,frente=None,atras=None,dia=0.,luz=1.,chuva=1.,azul=1.,lamp=.0,mesa=True):
    """a guarita vista dos monitores, olhando para quem está sentado"""
    q.amb=(.075+.13*dia,.09+.10*dia,.15+.03*dia);q.neb=('#0a1024',14000.);q.molha=.25;M.fil='#ffd8a0' if dia else '#8ac8ff';W1='#3f6472';Z=3300
    q.plano(None,(-1700,0,-200),(1,0,0),(0,0,1),3400,3600,1,'#4a4656');[q.plano(None,(-1700,-2,200+i*620),(1,0,0),(0,0,1),3400,14,1,'#2c2a3a') for i in range(6)]
    for x,s in((-1700,1),(1700,-1)): q.plano(None,(x,-2900,-200),(0,0,1),(0,1,0),3600,2900,1,W1);q.plano(None,(x*.998,-1000,-200),(0,0,1),(0,1,0),3600,34,1,'#c8a050');q.plano(None,(x*.998,-960,-200),(0,0,1),(0,1,0),3600,960,1,'#27424e')
    q.plano(None,(-1700,-2900,-200),(1,0,0),(0,0,1),3400,3600,1,'#2a3442');q.plano(None,(-1700,-2900,Z),(1,0,0),(0,1,0),3400,2900,1,W1);q.plano(None,(-1700,-960,Z-3),(1,0,0),(0,1,0),3400,960,1,'#27424e');q.plano(None,(-1700,-1000,Z-4),(1,0,0),(0,1,0),3400,40,1,'#c8a050')
    def jan(c):
        forma(c,ret(-640,-560,640,560),'#20303a',(),1,8,6);forma(c,ret(-590,-510,590,510),'#0e2248' if not dia else '#8ec8e8',(),1,5,2)
        def g(c):
            c.save();c.clipRect(skia.Rect.MakeLTRB(-590,-510,590,510))
            if dia: _r(c,-200,-200,900,'#fff0c0',.75)
            else:
                for i,(x,y,r_,co) in enumerate(((-380,-200,150,'#ffb050'),(-90,60,110,'#ff5a4a'),(230,-90,170,'#ffb050'),(430,180,120,'#5ac8ff'),(60,-330,90,'#9ad0ff'))): _r(c,x,y,r_*2.1,co,.45);c.drawPath(oval(x,y,r_*.5,r_*.5),_t(co,a=.35))
                r=random.Random(8)   # água escorrendo no vidro
                for i in range(46):
                    x=r.uniform(-580,580);v=r.uniform(.12,.5);u=(T*v+r.random())%1;y=-520+u*1060;l=r.uniform(40,170);k=[(x+7*math.sin((y-l*j/4)*.03+i),y-l*j/4) for j in range(5)];c.drawPath(pol(tubo(cat(k,9),[7,5,2])),_t('#cfe4ff',a=.42*chuva));c.drawPath(oval(k[0][0],k[0][1],6,8),_t('#ffffff',a=.6*chuva))
            c.restore()
        emite(c,g,(-640,-560,640,560));[forma(c,ret(*p),'#2c4450',(),1,5,2) for p in((-14,-510,14,510),(-590,-16,590,16))]
    q.bb(780,-1800,Z-12,1.,jan)
    # porta com vidro fosco
    q.plano(None,(-1460,-2360,Z-10),(1,0,0),(0,1,0),960,2360,1,'#1c2c36');q.plano(None,(-1410,-2310,Z-14),(1,0,0),(0,1,0),860,2310,1,'#6a4634');q.plano(None,(-1290,-2160,Z-18),(1,0,0),(0,1,0),620,900,1,'#29506a' if not dia else '#b8e0f0');q.bb(-640,-1080,Z-30,1.,lambda c:forma(c,oval(0,0,34,34),'#e0b050',(),1,5,0))
    if not dia: q.lz((-980,-1700,Z-300),'#5aa0ff',.55*luz,1500)
    def chaves(c):
        forma(c,ret(-210,-270,210,270),'#8a5a38',[(ret(90,-280,230,280),'#4a2a24')],1,7,8)
        if not M.aux:
            for i in range(12): x,y=-140+(i%4)*92,-200+(i//4)*165;g=5*math.sin(T*1.4+i);c.save();c.translate(x,y);c.rotate(g);traco(c,[(0,0),(0,34)],'#d8d8e0',6);c.drawPath(oval(0,52,20,20),tin(('#e0b050','#c8ccd8')[i%2]));c.drawPath(oval(0,52,9,9),tin('#4a2a24'));c.drawPath(ret(-6,68,6,118),tin(('#e0b050','#c8ccd8')[i%2]));c.restore()
    q.bb(-190,-1800,Z-14,1.,chaves);q.plano(None,(-1690,-2100,1500),(0,0,1),(0,1,0),700,900,1,'#d8d0b8')
    def lus(c):
        g=9*math.sin(T*1.25);c.save();c.rotate(g);traco(c,[(0,-700),(0,0)],'#0c0a12',10);forma(c,cur([(-60,-20),(60,-20),(190,110),(-190,110)]),'#2f6a5a',[(cur([(20,-30),(210,-30),(210,130),(70,130)]),'#123028')],1,7,0);lamp>.03 and emite(c,lambda c:(_r(c,0,120,560,'#ffd890',.45*lamp),c.drawPath(oval(0,112,150,18),_t('#fff4d8',a=lamp)),c.drawPath(pol([(-180,116),(180,116),(900,2300),(-900,2300)]),skia.Paint(AntiAlias=True,BlendMode=KP,Shader=skia.GradientShader.MakeLinear([(0,116),(0,2300)],[C('#ffe0a0',.16*lamp),C('#ffe0a0',0.)])))),(-900,-500,900,2300));c.restore()
    q.bb(-60,-2560,2100,1.,lus)
    if lamp>.03: q.lz((-60+300*math.sin(math.radians(9*math.sin(T*1.25))),-2350,1950),'#ffd890',1.25*lamp,3200)
    if dia: q.lz((900,-2100,Z-600),'#ffe8b8',1.5*dia,4200);q.lz((-300,-2400,600),'#fff0d0',.9*dia,3600)
    if azul: q.lz((-250,-1700,420),'#8ab8ff',.95*azul*(1+.08*math.sin(T*21)+.06*math.sin(T*9)),2500);q.lz((500,-1350,600),'#ff9a70',.45*azul,1900)
    if atras: atras(q)
    if frente: frente()
    if mesa: q.plano(None,(-1700,-1060,900),(1,0,0),(0,0,1),3400,470,1,'#7a4a34');q.plano(None,(-1700,-1060,898),(1,0,0),(0,1,0),3400,1060,1,'#4a2a24');q.bb(-470,-1060,1080,.8,caneca,T=T)
def ladr(q,x0,x1,z0,z1,a,b,l=520):
    q.plano(None,(x0,0,z0),(1,0,0),(0,0,1),x1-x0,z1-z0,1,a);n=int((x1-x0)/l)+1;[q.plano(None,(x0+i*l,-1,z0+j*l),(1,0,0),(0,0,1),min(l,x1-x0-i*l),min(l,z1-z0-j*l),1,b) for i in range(n) for j in range(int((z1-z0)/l)+1) if (i+j)%2 and x1-x0-i*l>1 and z1-z0-j*l>1]
def tubo_(q,x,y,z,l,T,cor='#d8f4ff',e=1.):
    """lâmpada comprida de teto"""
    q.bb(x,y,z,e,lambda c:(forma(c,ret(-330,-34,330,10),'#c8ccd4',(),1,5,3),l>.03 and emite(c,lambda c:(_r(c,0,10,700,cor,.40*l),c.drawPath(ret(-300,6,300,26),_t(mistura(cor,'#ffffff',.6),a=l))),(-700,-700,700,700))))
def elev(q,T,z0=0.,l=1.,reflexo_=None,dentro=None,frente_=False):
    """cabine do elevador, aço escovado e espelho no fundo (o espelho é a sala repetida)"""
    X,H,D_=820,2560,1560;z1=z0+D_;q.amb=(.085,.10,.13);q.neb=('#0a1220',14000.);q.molha=.75;M.fil='#d8f0ff'
    def sala(a,b,k):
        m=lambda co:mistura(co,'#0c2030',k);q.plano(None,(-X,0,a),(1,0,0),(0,0,1),2*X,b-a,1,m('#3c3a4a'));[q.plano(None,(-X+i*410,-1,a),(1,0,0),(0,0,1),14,b-a,1,m('#20202c')) for i in range(1,4)];q.plano(None,(-X,-H,a),(1,0,0),(0,0,1),2*X,b-a,1,m('#5c6878'))
        for s in(-1,1):
            q.plano(None,(s*X,-H,a),(0,0,1),(0,1,0),b-a,H,1,m(ACO));[q.plano(None,(s*X*.998,-H,a+i*390),(0,0,1),(0,1,0),16,H,1,m('#4a5468')) for i in range(1,4)];[q.plano(None,(s*X*.997,-H+260,a+60+i*390),(0,0,1),(0,1,0),70,1500,1,m('#b4c0d0')) for i in range(4)];q.plano(None,(s*(X-60),-1010,a),(0,0,1),(0,1,0),b-a,60,1,m('#e0c070'));q.plano(None,(s*X*.996,-240,a),(0,0,1),(0,1,0),b-a,240,1,m('#3a4254'))
    # do outro lado do espelho
    sala(z1,z1+D_,.45);q.plano(None,(-X,-H,z1+D_),(1,0,0),(0,1,0),2*X,H,1,'#2c3a4c')
    if reflexo_: reflexo_(q)
    sala(z0,z1,0.);m=80;[q.plano(None,(x,y,z1-2),(1,0,0),(0,1,0),w,h,1,co) for x,y,w,h,co in((-X,-H,2*X,300,ACO),(-X,-1080,2*X,1080,ACO2),(-X,-H,m,H,ACO),(X-m,-H,m,H,ACO))];q.plano(None,(-X,-1010,z1-8),(1,0,0),(0,1,0),2*X,60,1,'#e0c070');q.plano(None,(-X+m,-H+300,z1-1),(1,0,0),(0,1,0),2*X-2*m,H-1380,1,'#9ad0ff',.06)
    for x in(-380,380): q.bb(x,-H+8,z0+800,1.,lambda c:emite(c,lambda c:(_r(c,0,0,300,'#e8f8ff',.20*l),c.drawPath(oval(0,0,140,26),_t('#eef8ff',a=.8*l))),(-560,-560,560,560)))
    q.lz((-300,-1950,z0+700),'#dff4ff',.62*l,2500);q.lz((350,-1800,z0+1000),'#c8e8ff',.45*l,2400);q.lz((0,-1500,z1+700),'#a8d0f0',.8*l,2400)
    if dentro: dentro(q)
def hall(q,T,abre=0.,l=1.,seta=1.,dentro=None,reflexo_=None,le=1.,antes=None):
    """hall do andar: porta do elevador se abrindo no fundo"""
    Z=2700;elev(q,T,Z+60,le,reflexo_,dentro);q.amb=(.075,.095,.13);W_='#4a7a72';A2='#d8caa0'
    ladr(q,-1500,1500,-500,Z,'#b8b098','#3a4a52');q.plano(None,(-1500,-2900,-500),(1,0,0),(0,0,1),3000,Z+500,1,'#36464e')
    for s in(-1,1): q.plano(None,(s*1500,-2900,-500),(0,0,1),(0,1,0),Z+500,2900,1,A2);q.plano(None,(s*1497,-1250,-500),(0,0,1),(0,1,0),Z+500,1250,1,W_)
    for x,w in((-1500,900),(600,900)): q.plano(None,(x,-2900,Z),(1,0,0),(0,1,0),w,2900,1,A2);q.plano(None,(x,-1250,Z-2),(1,0,0),(0,1,0),w,1250,1,W_);q.plano(None,(x,-1290,Z-3),(1,0,0),(0,1,0),w,40,1,'#2a3a3a')
    q.plano(None,(-600,-2900,Z),(1,0,0),(0,1,0),1200,560,1,A2);o=590*abre
    for s in(-1,1): x=(-600-o if s<0 else o);x0=max(x,-600) if s<0 else x;w=(600-o);w>2 and q.plano(None,(x0,-2340,Z+30),(1,0,0),(0,1,0),w,2340,1,'#97a3b6' if s<0 else '#7e8a9e');w>120 and q.plano(None,((x0+w-40) if s<0 else x0+12,-2340,Z+28),(1,0,0),(0,1,0),26,2340,1,'#3a4458')
    for x in(-680,600): q.plano(None,(x,-2420,Z-6),(1,0,0),(0,1,0),80,2420,1,'#c8a050')
    q.plano(None,(-680,-2420,Z-6),(1,0,0),(0,1,0),1360,80,1,'#c8a050');q.bb(0,-2620,Z-12,1.,lambda c:(forma(c,ret(-190,-90,190,90),'#15171f',(),1,6,14),emite(c,lambda c:(_r(c,0,0,300,'#ff4a2a',.4*seta),[c.drawPath(pol([(x-46,30),(x,-46),(x+46,30)]),_t('#ff6a3a',a=seta*(.35+.65*(int(T*3+i)%3==0)))) for i,x in enumerate((-110,0,110))]),(-300,-300,300,300))))
    q.bb(980,-1350,Z-10,1.,lambda c:(forma(c,ret(-70,-120,70,120),'#aab4c4',(),1,5,10),emite(c,lambda c:[(_r(c,0,y,90,'#ffb040',.5),c.drawPath(oval(0,y,24,24),_t('#ffe0a0'))) for y in(-50,50)],(-120,-160,120,160))))
    def vaso(c): [forma(c,cur([(0,-330),(x*.5+6*math.sin(T+i),-560-y),(x+10*math.sin(T*1.2+i),-700-y*1.2),(x*.8,-480-y*.6),(18,-320)]),('#2f8a5a','#3aa06a')[i%2],[(cur([(x*.4,-900),(x+90,-900),(x+90,-300),(x*.5+20,-300)]),'#123c34')],1,5,0) for i,(x,y) in enumerate(((-260,20),(-150,160),(-30,240),(120,170),(250,30)))];forma(c,cur([(-140,-340),(140,-340),(104,0),(-104,0)]),'#b85a3a',[(cur([(30,-350),(170,-350),(170,10),(40,10)]),'#5a2228')],1,7,0)
    q.bb(-1130,0,Z-260,1.,vaso);tubo_(q,0,-2880,1200,l,T);tubo_(q,0,-2880,300,l,T);q.lz((0,-2550,1300),'#d8f4ff',1.05*l,3300);abre>.1 and q.lz((0,-1500,Z-500),'#e0f4ff',.9*abre*le,2400);antes and antes(q)
LZC=(500,1700,2900,4100,5300,6500)
def corredorP(q,T,luzes=(1,)*6,antes=None,porta_=0.,cor='#d8f4ff'):
    """corredor do térreo: portas dos dois lados, piso encerado, lâmpadas em fila"""
    q.amb=(.05,.065,.10);q.neb=('#060a16',9500.);q.molha=1.;M.fil='#bfe8ff';Z0,Z1=-500,7600;ladr(q,-900,900,Z0,Z1,'#a8a28e','#44525a',450);q.plano(None,(-900,-2760,Z0),(1,0,0),(0,0,1),1800,Z1-Z0,1,'#46565e')
    for s in(-1,1):
        q.plano(None,(s*900,-2760,Z0),(0,0,1),(0,1,0),Z1-Z0,2760,1,'#cfc39c');q.plano(None,(s*898,-1200,Z0),(0,0,1),(0,1,0),Z1-Z0,1200,1,'#3f7a74');q.plano(None,(s*897,-1240,Z0),(0,0,1),(0,1,0),Z1-Z0,40,1,'#22383a')
        for i in range(5): z=700+i*1450+(500 if s>0 else 0);q.plano(None,(s*895,-2260,z-60),(0,0,1),(0,1,0),880,2260,1,'#3a2420');q.plano(None,(s*893,-2200,z),(0,0,1),(0,1,0),760,2200,1,'#8a5038');q.plano(None,(s*891,-2050,z+110),(0,0,1),(0,1,0),540,760,1,'#6a3a2c');q.plano(None,(s*891,-1120,z+110),(0,0,1),(0,1,0),540,900,1,'#6a3a2c');q.plano(None,(s*889,-1180,z+40),(0,0,1),(0,1,0),50,110,1,'#e8c060')
    q.plano(None,(-900,-2760,Z1),(1,0,0),(0,1,0),1800,2760,1,'#1c2a34');q.plano(None,(-360,-2200,Z1-5),(1,0,0),(0,1,0),720,2200,1,'#0c1420');q.plano(None,(-300,-2700,-500),(1,0,0),(0,0,1),50,8100,1,'#c85a3a');q.bb(0,-2420,Z1-20,1.,lambda c:emite(c,lambda c:(_r(c,0,0,420,'#30ff8a',.4),c.drawPath(ret(-190,-60,190,60),_t('#38e080',a=.8))),(-420,-420,420,420)))
    for z,l in zip(LZC,luzes): tubo_(q,0,-2740,z,l,T,cor);l>.03 and q.lz((0,-2350,z),cor,1.05*l,2100)
    if antes: antes(q)
def garagem(q,T,l=(1,1,1),antes=None):
    """subsolo: pilares listrados, canos no teto, poça e carros cobertos"""
    q.amb=(.055,.07,.10);q.neb=('#0a1420',10500.);q.molha=1.05;M.fil='#c8ffe0';q.plano(None,(-6000,0,-900),(1,0,0),(0,0,1),12000,11000,1,'#454c56');[q.plano(None,(x,-2,-900+j*2300),(1,0,0),(0,0,1),50,1500,1,'#e0c050') for x in(-2100,2050) for j in range(5)]
    q.plano(None,(-6000,-3000,-900),(1,0,0),(0,0,1),12000,11000,1,'#38444c');[q.plano(None,(-6000,-3000,900+i*2100),(1,0,0),(0,1,0),12000,240,1,'#4e5c64') for i in range(4)];[q.plano(None,(x,-2780,-900),(1,0,0),(0,0,1),w,11000,1,co) for x,w,co in((-950,110,'#c85a3a'),(-760,70,'#8a94a0'),(1250,90,'#3a8a9a'))];q.plano(None,(-6000,-3000,9800),(1,0,0),(0,1,0),12000,3000,1,'#4a6a6e');q.plano(None,(-6000,-1100,9795),(1,0,0),(0,1,0),12000,240,1,'#e0c050')
    def pil(c): forma(c,ret(-210,-3000,210,0),'#a8b0a8',[(ret(50,-3010,240,10),'#4a5458')],1,9,0);[forma(c,pol([(-210,-1000+i*250),(210,-1125+i*250),(210,-1000+i*250),(-210,-875+i*250)]),('#e8b830','#1a1a22')[i%2],(),None,1,0) for i in range(4)] if not M.aux else 0;forma(c,ret(-210,-1180,210,-1130),'#2a3034',(),1,5,0)
    for i,z in enumerate((7600,5200,2900)): [q.bb(x,0,z,1.,pil) for x in(-1500,1500)]
    q.bb(-3000,0,6300,1.,carroF,T=T,luz=0.,cor='#a83a3a');q.bb(3000,0,6700,1.,carroF,T=T,luz=0.,cor='#3a6aa8');q.bb(-2900,0,3900,1.,carroF,T=T,luz=0.,cor='#c8a040')
    for i,(z,k) in enumerate(zip((1700,4100,6500),l)): tubo_(q,0,-2960,z,k,T,'#d0ffe8',1.3);k>.03 and q.lz((0,-2500,z),'#c8ffe4',1.25*k,3500)
    q.lz((2600,-900,8600),'#ff5a30',.8,2600);q.bb(2500,-2300,9700,1.,lambda c:emite(c,lambda c:(_r(c,0,0,800,'#ff4a2a',.5*(.5+.5*math.sin(T*5))),c.drawPath(oval(0,0,90,90),_t('#ff8a5a'))),(-800,-800,800,800)))
    if antes: antes(q)
def escada(q,T,l=1.,antes=None):
    """escada de serviço, janela com lua no patamar"""
    q.amb=(.055,.065,.12);q.neb=('#080a1c',11000.);q.molha=0.;M.fil='#a8c0ff';X=900;Z=1500;n=9;h,p=175,300;zt=Z+n*p;yt=-n*h
    q.plano(None,(-X,0,-500),(1,0,0),(0,0,1),2*X,Z+500,1,'#6a6472')
    for i in range(n): q.plano(None,(-X,-(i+1)*h,Z+i*p),(1,0,0),(0,1,0),2*X,h,1,'#4a4658');q.plano(None,(-X,-(i+1)*h,Z+i*p),(1,0,0),(0,0,1),2*X,p,1,'#8a8494');q.plano(None,(-X,-(i+1)*h-1,Z+i*p),(1,0,0),(0,0,1),2*X,36,1,'#e0b848')
    q.plano(None,(-X,yt,zt),(1,0,0),(0,0,1),2*X,1500,1,'#8a8494');q.plano(None,(-X,yt-3000,zt+1500),(1,0,0),(0,1,0),2*X,3000,1,'#8a6a5a')
    for s in(-1,1): q.plano(None,(s*X,yt-3200,-500),(0,0,1),(0,1,0),zt+2000,3200-yt,1,'#a07a62' if s<0 else '#8a6656')
    q.bb(330,yt-1950,zt+1480,1.1,janela,t=T)
    for i in range(n+3):   # corrimão
        z=Z-200+i*p;y=-max(0,min(n,i-.6))*h;q.bb(-X+110,y,z,1.,lambda c:forma(c,ret(-14,-900,14,0),'#22303a',(),1,5,3))
    a=(-X+110,-900,Z-300);b=(-X+110,yt-900,zt+200);L_=math.dist(a,b);U=tuple((v-u)/L_ for u,v in zip(a,b));q.plano(None,a,U,(0,1,0),L_,80,1,'#c85040')
    q.lz((0,yt-1900,zt+900),'#8ab4ff',1.7,3800);tubo_(q,400,yt-2500,Z+900,l,T,'#ffe0a8');q.lz((100,yt-1100,Z+1500),'#ffdca0',1.15*l,3300);q.lz((0,-1500,900),'#ffdca0',.6*l,2600);q.lz((-200,-1900,300),'#6a90ff',.55,2400)
    if antes: antes(q)
def fachadaP(q,T,antes=None,dia=0.):
    """prédio por fora na chuva, guarita acesa na frente"""
    q.amb=(.10,.115,.21);q.neb=('#16224a',20000.);q.molha=1.1;M.fil='#ffc080';M.chz=1300.;ceuF(q,T,200,('#070a20','#0e1636','#1a2450','#3a3064'));q.plano(None,(-12000,0,-900),(1,0,0),(0,0,1),24000,14000,1,'#252a38')
    q.bb(-5200,0,11500,1.,predio,w=1500,h=6200,co='#1e2444',s=3,T=T);q.bb(5000,0,11000,1.,predio,w=1700,h=5400,co='#241f40',s=8,T=T)
    def pr(c):
        co='#8a5a4e';forma(c,ret(-2100,-8600,2100,0),co,[(ret(900,-8620,2130,20),'#33203a')],1,10,0);r=random.Random(12)
        for j in range(9):
            for x in(-1500,-500,500,1500): y=-8100+j*850;a=r.random()<.32;forma(c,ret(x-330,y-250,x+330,y+250),'#ffcf80' if a else '#1c2a4a',[(ret(x+90,y-260,x+340,y+260),'#c8803a' if a else '#0e1630')],1,6,4);forma(c,ret(x-400,y+260,x+400,y+330),'#c8a890',(),1,5,0);a and emite(c,lambda c,x=x,y=y:_r(c,x,y,560,'#ffc060',.34),(x-560,y-560,x+560,y+560))
        j_=int(T*2)%2;emite(c,lambda c:(_r(c,1500,-3000,500,'#7ad0ff',.25)),(900,-3600,2100,-2400))
    q.bb(300,0,8200,1.,pr)
    for x in range(-5,6): q.bb(x*620,0,5600,1.,lambda c:(forma(c,ret(-30,-1700,30,0),'#1a2030',(),1,6,2),forma(c,pol([(-36,-1700),(0,-1820),(36,-1700)]),'#c8a050',(),1,5,0)))
    q.plano(None,(-3700,-1560,5605),(1,0,0),(0,1,0),7400,50,1,'#1a2030');q.plano(None,(-3700,-420,5605),(1,0,0),(0,1,0),7400,50,1,'#1a2030')
    def gu(c):
        forma(c,ret(-900,-2300,900,0),'#d8caa0',[(ret(400,-2310,930,10),'#5a4a50')],1,9,0);forma(c,ret(-1040,-2460,1040,-2280),'#3f7a74',(),1,8,6);forma(c,ret(-760,-1980,520,-960),'#0e2a40',(),1,8,4)
        def g(c): _r(c,-120,-1450,1500,'#5ac0ff',.45);c.save();c.clipRect(skia.Rect.MakeLTRB(-740,-1960,500,-980));c.drawPath(ret(-760,-1980,520,-960),_t('#2a78b0',a=.85));c.drawPath(cur([(-330,-960),(-300,-1230),(-190,-1330),(-200,-1480),(-120,-1590),(-30,-1480),(-40,-1330),(70,-1230),(110,-960)]),skia.Paint(AntiAlias=True,Color=C('#081626')));[c.drawPath(ret(x,-1900,x+250,-1720),_t('#c8f0ff',a=.55+.25*math.sin(T*9+x))) for x in(-700,-410,180)];c.restore()
        emite(c,g,(-1700,-3000,1500,100));forma(c,ret(590,-1950,840,0),'#6a4634',(),1,7,4)
    q.bb(-1500,0,4700,1.,gu);q.lz((-1650,-1500,3900),'#5ac0ff',1.5,3000);q.bb(1900,0,4300,1.,carro.poste_);q.lz((2300,-3000,4000),'#ffb860',1.5,4200);q.lz((0,-2800,1600),'#8aa8ff',.6,3600);chuvaF(q,T,130,.30)
    if antes: antes(q)
