"""casa.py — os lugares da história: quartos, corredor, cozinha, fazenda, estrada, rua molhada, quintal"""
from base import *
from base import _r,_t,_P
from seres import lados,membro
import corpo,elenco,festa,inferno
from festa import janela,arvoreQ,geladeira
AMB,LUA,VERM='#ffb860','#7aa8ff','#ff3a34'
def quadro_(c,w,h,mold,fn=None,fundo='#7ab0b8'):
    """retrato na parede"""
    forma(c,pol([(-w,-h),(w,-h),(w,h),(-w,h)]),mold,[(pol([(w*.5,-h-9),(w+9,-h-9),(w+9,h+9),(w*.7,h+9)]),mistura(mold,'#0a0614',.6))],1,5,5);i=26;forma(c,pol([(-w+i,-h+i),(w-i,-h+i),(w-i,h-i),(-w+i,h-i)]),fundo,(),1,3,2)
    if fn and not M.aux: c.save();c.clipRect(skia.Rect.MakeLTRB(-w+i,-h+i,w-i,h-i));fn(c);c.restore()
def rosto(k,e=.42,y=20,x=0,**kw): return lambda c:(c.save(),c.translate(x,y),c.scale(e,e),forma(c,cur([(-80,180),(-300,300),(-340,700),(340,700),(300,300),(80,180)]),EST[k][3],(),1,4,0),elenco.cabecaG(c,1.,k,ab=.9,**kw),c.restore())
def caixaS(q,x0,x1,z0,z1,alt,piso,cor,cor2,teto_,rod=None,fundo=True,tp=.9):
    """sala: piso, duas paredes, teto e fundo"""
    n=z1-z0;w=x1-x0;q.plano(piso,(x0,0,z0),(1,0,0),(0,0,1),w,n,tp)
    for x,c_ in((x0,cor),(x1,cor2)): q.plano(None,(x,-alt,z0),(0,0,1),(0,1,0),n,alt,1,c_);rod and q.plano(None,(x*.998,-260,z0),(0,0,1),(0,1,0),n,260,1,rod);rod and q.plano(None,(x*.997,-280,z0),(0,0,1),(0,1,0),n,26,1,mistura(rod,'#ffffff',.25))
    q.plano(None,(x0,-alt,z0),(1,0,0),(0,0,1),w,n,1,teto_)
    if fundo: q.plano(None,(x0,-alt,z1),(1,0,0),(0,1,0),w,alt,1,cor);rod and q.plano(None,(x0,-260,z1-3),(1,0,0),(0,1,0),w,260,1,rod)
def cama(q,T,x=0,z=1900,cor='#3a6ab0',quem=None,larg=1.,cab='#6a3e2c',alto=0.,**kw):
    """cama vista dos pés: cabeceira, travesseiro, quem dorme, coberta"""
    q.bb(x,0,z+420,1.,lambda c:forma(c,cur([(-760*larg,-1130),(0,-1260),(760*larg,-1130),(780*larg,0),(-780*larg,0)]),cab,[(cur([(200,-1290),(860,-1180),(860,20),(420,20)]),mistura(cab,'#0c0616',.55))],1,6,0))
    q.bb(x-10,-800,z+330,1.,lambda c:forma(c,cur([(-380,-150),(0,-196),(380,-150),(410,130),(0,180),(-410,130)]),'#e4e6f2',[(cur([(100,-210),(470,-190),(470,200),(130,190)]),'#8088b4')],1,5,0))
    if quem is not None: r=math.sin(T*1.5);q.bb(x,-850-4*r,z+250,.94,lambda c:(c.rotate(kw.pop('rot',7)),elenco.cabecaG(c,T,quem,**({'ab':.0,'yaw':.12}|kw))))
    r=math.sin(T*1.5);S_=mistura(cor,'#0a0820',.58);Z_=mistura(cor,'#ffffff',.22)
    def cob(c):
        forma(c,cur([(-640*larg,-470),(-420,-640-10*r),(-250,-790-16*r),(0,-830-20*r),(250,-790-16*r),(420,-640-10*r),(640*larg,-470),(700*larg,0),(-700*larg,0)]),cor,[(cur([(60,-860),(760*larg,-700),(760*larg,20),(240,20),(150,-400)]),S_)],1,6,0)
        if not M.aux: [traco(c,p,S_ if i%2 else Z_,9) for i,p in enumerate(([(-420,-560),(-300,-380),(-360,-150)],[(-180,-700),(-120,-460),(-200,-200)],[(120,-720),(200,-480),(130,-240)],[(330,-620),(420,-400),(380,-160)],[(-40,-560),(20,-340),(-30,-90)]))]
        forma(c,cur([(-300,-770-16*r),(0,-826-20*r),(300,-770-16*r),(330,-690-14*r),(0,-740-18*r),(-330,-690-14*r)]),'#eceefa',[(cur([(80,-850),(380,-800),(380,-660),(120,-720)]),'#9aa0c8')],1,5,0)
    if quem is not None: q.bb(x,0,z,1.,cob)
    else: q.bb(x,0,z,1.,lambda c:(forma(c,cur([(-700*larg,-560),(-200,-600),(260,-590),(700*larg,-540),(720*larg,0),(-720*larg,0)]),cor,[(cur([(60,-620),(760*larg,-600),(760*larg,20),(200,20)]),S_)],1,6,0),[traco(c,[(-460+i*230,-540),(-400+i*220,-330),(-450+i*230,-110)],S_,10) for i in range(5)]))
def poster(c,i,T):
    co=('#d84a3a','#3a8ac8','#e0b040')[i%3];forma(c,pol([(-190,-270),(190,-262),(186,270),(-188,264)]),co,[(pol([(90,-280),(210,-280),(210,280),(130,280)]),mistura(co,'#0a0616',.55))],1,4,3)
    if M.aux: return
    if i%3==0: c.drawPath(cur([(-90,-140),(90,-150),(110,40),(0,120),(-110,40)]),tin('#1a0c14'));[c.drawPath(oval(s*42,-30,26,34),tin('#f0e0c0')) for s in(-1,1)];c.drawPath(pol([(-60,150),(60,150),(60,170),(-60,170)]),tin('#f0e0c0'))
    elif i%3==1: c.drawPath(oval(0,-40,110,110),tin('#f0ead8'));c.drawPath(oval(0,-40,36,36),tin('#12224a'));[c.drawPath(pol([(-130+j*70,120),(-90+j*70,120),(-90+j*70,210-j*12),(-130+j*70,210-j*12)]),tin('#12224a')) for j in range(4)]
    else: c.drawPath(pol([(-120,160),(0,-190),(120,160)]),tin('#3a1a3a'));c.drawPath(oval(0,-20,40,24),tin('#f4e8c8'))
def quarto(q,T,luz=.0,pal=0,porta=0.,led=0.,z1=2700):
    """quarto; pal 0=Caio (azul), 1=mãe (rosa, abajur), 2=Lucas (roxo com fita de LED); porta = luz do corredor"""
    A=(('#2c4c86','#24406e','#1a2850','#e8e0d0'),('#8a4a5e','#743c52','#3a2234','#d8b0a0'),('#4a3478','#3c2a66','#221a40','#2a2048'))[pal];q.amb=((.04,.055,.13),(.08,.05,.09),(.07,.04,.13))[pal];q.neb=('#080a1c',9000.);q.molha=.22;M.fil=('#8ab0ff','#ffc090','#ff7ae0')[pal]
    caixaS(q,-1700,1700,-900,z1,2900,'piso',A[0],A[1],A[2],A[3]);jx=(-980,900,-1000)[pal];z1>2000 and q.bb(jx,-1850,z1-14,1.,janela,t=T)
    if pal==0: [q.bb(x,-1800+y,z1-12,1.,poster,i=i,T=T) for i,(x,y) in enumerate(((160,-120),(640,60),(1100,-70)))];q.plano(None,(1690,-1500,900),(0,0,1),(0,1,0),1100,60,1,'#a06a40');[q.plano(None,(1684,-1500-h,960+i*110),(0,0,1),(0,1,0),90,h,1,co) for i,(h,co) in enumerate(((380,'#c8443c'),(330,'#3a8a9a'),(400,'#d8a040'),(300,'#6a9a50'),(360,'#8a4a88'),(340,'#c86a3a')))]
    if pal==1:
        q.bb(-60,-1950,z1-12,1.,lambda c:quadro_(c,230,290,'#b88a4a',lambda c:(rosto(13,.30,60,-80,sorri=.4)(c),rosto(14,.28,80,90,sorri=.4)(c)),'#d8c8a0'));q.bb(-820,-1900,z1-12,1.,lambda c:(forma(c,pol([(-34,-200),(34,-200),(34,200),(-34,200)]),'#5a3422',(),1,4,3),forma(c,pol([(-120,-100),(120,-100),(120,-40),(-120,-40)]),'#5a3422',(),1,4,3)))
        def ab(c):
            forma(c,pol(tubo([(0,20),(0,300)],[26,60])),'#c8a050',(),1,4,0);forma(c,pol([(-90,-150),(90,-150),(150,50),(-150,50)]),'#ffa850',[(pol([(50,-160),(170,-160),(170,60),(80,60)]),'#c86a30')],1,5,8);emite(c,lambda c:(_r(c,0,-20,560,'#ffb050',.5),c.drawPath(pol([(-84,-140),(84,-140),(142,42),(-142,42)]),_t('#ffdc90',a=.7))),(-580,-600,580,560))
        q.bb(1120,-900,2300,1.,ab);q.lz((1080,-1050,2050),'#ffb050',1.7,2900,True)
    if pal==2:
        cs=('#ff2ad0','#2ad8ff');q.bb(0,-2760,z1-20,1.,lambda c:emite(c,lambda c:[(_r(c,x,0,520,cs[i%2],.34*led),c.drawPath(pol([(x-300,-12),(x+300,-12),(x+300,12),(x-300,12)]),_t(mistura(cs[i%2],'#ffffff',.5),a=.95*led))) for i,x in enumerate(range(-1500,1501,600))],(-2000,-560,2000,560)));q.lz((-900,-2500,2000),cs[0],1.7*led,3200,True);q.lz((900,-2500,2000),cs[1],1.5*led,3200);[q.bb(x,-1800,z1-12,1.,poster,i=i+1,T=T) for i,x in enumerate((300,820))]
        def pc(c): forma(c,pol([(-330,-560),(330,-560),(330,-150),(-330,-150)]),'#14141e',(),1,5,10);emite(c,lambda c:(_r(c,0,-350,520,'#4a8aff',.35*led),c.drawPath(pol([(-300,-530),(300,-530),(300,-180),(-300,-180)]),_t('#3a7aff',a=.8*led)),[c.drawPath(pol([(-260,-480+j*50),(-260+90+60*(j%3),-480+j*50),(-260+90+60*(j%3),-466+j*50),(-260,-466+j*50)]),_t('#d0f0ff',a=.8*led)) for j in range(6)]),(-560,-900,560,180));forma(c,pol([(-480,-150),(480,-150),(480,-100),(-480,-100)]),'#7a4a34',(),1,4,2);[forma(c,pol([(s*440-24,-100),(s*440+24,-100),(s*440+24,740),(s*440-24,740)]),'#4a2a22',(),1,4,2) for s in(-1,1)]
        q.bb(1130,-740,2500,1.,pc)
    q.lz((jx,-2050,z1-500),LUA,1.25,3000,pal==0)
    if porta>0: q.lz((1500,-1300,-500),'#ffd8a0',1.5*porta,3000,True)
    if luz>0: q.lz((0,-2600,900),'#ffd8a0',1.3*luz,4000)
CORR=5600
def portaC(q,s,z,ang=0.,cor='#8a4a34',luz=None,T=0.,F=1.):
    """porta na lateral do corredor (s=-1 esquerda, 1 direita), abrindo para dentro do quarto"""
    x=s*640;q.plano(None,(x*.996,-2330,z-70),(0,0,1),(0,1,0),940,2330,1,'#4a2a28');q.plano(None,(x*.993,-2250,z),(0,0,1),(0,1,0),800,2250,1,'#04030a' if not luz else mistura(luz,'#000000',.25))
    if luz: q.lz((x*.55,-1200,z+400),luz,1.6*F,1700,True)
    a=math.radians(ang);U=(s*math.sin(a),0,math.cos(a)) ;O=(x*.990,-2250,z)
    if ang<70: q.plano(None,O,U,(0,1,0),800,2250,1,cor);[q.plano(None,(O[0]-s*3+U[0]*110,y,O[2]+U[2]*110),U,(0,1,0),580,h,1,mistura(cor,'#1a0a14',.35)) for y,h in((-2100,820),(-1130,960))];q.plano(None,(O[0]-s*5+U[0]*690,-1180,O[2]+U[2]*690),U,(0,1,0),50,90,1,'#e0b050')
def corredor(q,T,fim='#3a6aff',ff=1.,abre=(0,0,0),luzes=(None,None,None),lamp=0.,fogo=0.,velas=False):
    """corredor comprido da casa: retratos, passadeira, portas; no fundo, a cozinha"""
    q.amb=(.055,.07,.16);q.neb=('#070a1e',11000.);q.molha=.35;M.fil='#9ab0ff';Z0,Z1=-900,CORR
    caixaS(q,-640,640,Z0,Z1,2850,'piso','#3c6472','#34586a','#1e2c40','#7a4632',False);q.plano(None,(-300,-2,Z0),(1,0,0),(0,0,1),600,Z1-Z0,1,'#8a2a34');[q.plano(None,(x,-4,Z0),(1,0,0),(0,0,1),26,Z1-Z0,1,'#d8a040') for x in(-280,254)]
    for i in range(9): z=Z0+i*720;[q.plano(None,(x,-5,z),(1,0,0),(0,0,1),w,60,1,'#c85a3c',.8) for x,w in((-200,400),)]
    # vão no fundo
    for x,w in((-640,190),(450,190)): q.plano(None,(x,-2850,Z1),(1,0,0),(0,1,0),w,2850,1,'#3c6472')
    q.plano(None,(-450,-2850,Z1),(1,0,0),(0,1,0),900,480,1,'#3c6472');q.plano(None,(-500,-2420,Z1-6),(1,0,0),(0,1,0),1000,60,1,'#4a2a28');[q.plano(None,(x,-2400,Z1-6),(1,0,0),(0,1,0),56,2400,1,'#4a2a28') for x in(-500,444)]
    q.plano(None,(-1600,-2850,Z1+2300),(1,0,0),(0,1,0),3200,2850,1,mistura(fim,'#04060f',.45));q.plano('piso',(-1200,0,Z1),(1,0,0),(0,0,1),2400,2300,.9);q.bb(120,-1800,Z1+2280,1.1,janela,t=T);q.lz((0,-1900,Z1+1200),fim,2.1*ff,3600,True);q.lz((0,-1700,Z1-900),fim,1.5*ff,3400);q.lz((0,-2200,900),'#5a80ff',.75*ff,3000)
    for (s,z),a,l in zip(((-1,1500),(1,2700),(-1,3900)),abre,luzes): portaC(q,s,z,a,luz=l,T=T)
    r=[('#b88a4a',16,.2),('#5a3a2a',15,.3),('#a07038',17,.2),('#6a4a34',13,.3),('#b88a4a',14,.4)]
    for i,(s,z) in enumerate(((1,500),(1,1500),(-1,3000),(1,4100),(-1,600))):
        q.plano(None,(s*634,-1980,z),(0,0,1),(0,1,0),460,600,1,r[i][0]);q.plano(None,(s*630,-1935,z+45),(0,0,1),(0,1,0),370,510,1,'#c8b890');q.plano(None,(s*628,-1700,z+130),(0,0,1),(0,1,0),200,275,1,EST[r[i][1]][3]);q.plano(None,(s*626,-1860,z+160),(0,0,1),(0,1,0),140,190,1,_P[3][0]);q.plano(None,(s*624,-1885,z+150),(0,0,1),(0,1,0),160,70,1,'#1a1014')
        if fogo>0: q.bb(s*560,-1750,z+230,1.,fogoP,t=T+i,f=fogo);q.lz((s*430,-1700,z+100),'#ff6a20',1.5*fogo*(.85+.15*math.sin(T*13+i)),1500)
    for z in(700,3300): q.bb(0,-2560,z,.72,festa.lustre,l=lamp,T=T);lamp>.03 and q.lz((0,-2300,z),'#ffd090',1.35*lamp,2900,z==700)
def fogoP(c,t,f=1.,e=1.,cor=('#ff3a10','#ff8a20','#ffe090')):
    """labareda desenhada"""
    def g(c):
        _r(c,0,-120*e,420*e*f,cor[0],.45*f)
        for j,(w,h,co) in enumerate(((120,430,cor[0]),(84,310,cor[1]),(46,190,cor[2]))):
            P=[(-w*e,20)];
            for i in range(5): x=-w+2*w*(i+.5)/5;hh=h*(.55+.45*math.sin(t*(7+i)+i*2.1+j))*(1-abs(x)/w*.45)*f;P+=[(x*e+9*math.sin(t*9+i),-hh*e),((x+w/5)*e,-hh*.42*e)]
            c.drawPath(cur(P+[(w*e,20)]),_t(co,a=.75))
    emite(c,g,(-430*e,-580*e,430*e,320*e))
def cozD(q,T,dia=1.,antes=None,pia=True,festa_=False):
    """cozinha antiga: azulejo amarelo, janelão; dia=1 sol da manhã, 0 madrugada"""
    q.neb=('#c89858' if dia>.5 else '#070a1c',30000. if dia>.5 else 8800.);q.amb=(.17,.145,.135) if dia>.5 else (.035,.05,.12);q.molha=.30;M.fil='#fff0c8' if dia>.5 else '#8ab0ff'
    caixaS(q,-1700,1700,-900,3000,2900,'piso','#d8a24a','#c88e44','#c8b89a' if dia>.5 else '#3a4258','#3a8a7a');q.plano(None,(-1700,-1500,2994),(1,0,0),(0,1,0),3400,1240,1,'#e8dcc0');[q.plano(None,(-1700+i*170,-1500,2992),(1,0,0),(0,1,0),8,1240,1,'#b8a484') for i in range(21)];[q.plano(None,(-1700,-1500+i*170,2992),(1,0,0),(0,1,0),3400,8,1,'#b8a484') for i in range(8)]
    ceu='#ffe0a0' if dia>.5 else '#16306e'
    def jan(c):
        forma(c,pol([(-660,-430),(660,-430),(660,430),(-660,430)]),'#f0e8d8',(),1,6,4);forma(c,pol([(-600,-370),(600,-370),(600,370),(-600,370)]),ceu,(),1,4,2)
        if not M.aux: c.save();c.clipRect(skia.Rect.MakeLTRB(-600,-370,600,370));[c.drawPath(oval(x,y,r,r*.55),tin(co)) for x,y,r,co in((-380,370,340,'#6a9a4a' if dia>.5 else '#0c1c48'),(120,400,420,'#5a8a44' if dia>.5 else '#0e2050'),(520,360,300,'#7aa850' if dia>.5 else '#0c1c48'))];c.restore()
        if dia>.5: emite(c,lambda c:(_r(c,220,-170,620,'#ffd890',.30),c.drawPath(oval(220,-170,90,90),_t('#fffbe8'))),(-900,-1000,1200,900))
        else: emite(c,lambda c:(_r(c,200,-150,460,'#8ab4ff',.5),c.drawPath(oval(200,-150,80,80),_t('#f4f4e0'))),(-300,-640,680,320))
        [forma(c,pol(p),'#f0e8d8',(),1,4,2) for p in([(-16,-370),(16,-370),(16,370),(-16,370)],[(-600,-16),(600,-16),(600,16),(-600,16)])];v=14*math.sin(T*1.2)
        for s in(-1,1): forma(c,cur([(s*760,-500),(s*330,-500),(s*430+v,-180),(s*560+v,100),(s*520+v,470),(s*770+v,480)]),'#4a9a8a',[(cur([(s*560,-500),(s*790,-500),(s*790+v,490),(s*660+v,470)]),'#1f4a56')],1,5,0)
    q.bb(-300,-1890,2985,1.,jan);q.bb(1180,-2,2750,1.,geladeira)
    if dia>.5: q.lz((-60,-2100,1500),'#ffe0a0',.72,4600,True);q.lz((800,-2300,-300),'#ffd0a0',.42,3600)
    else: q.lz((-200,-2100,2200),LUA,1.7,3300,True);q.lz((900,-2000,200),LUA,.55,2800)
    if antes: antes(q)
    if pia: pia_(q,T)
def pia_(q,T,z=760,agua=True):
    """bancada com pia na frente de quem lava a louça"""
    q.plano(None,(-1500,-900,z),(1,0,0),(0,0,1),3000,520,1,'#cfd4d8');q.plano(None,(-1500,-900,z-3),(1,0,0),(0,1,0),3000,70,1,'#9aa2ac');q.plano(None,(-1500,-830,z-3),(1,0,0),(0,1,0),3000,830,1,'#b05a34');[q.plano(None,(-1440+i*500,-780,z-6),(1,0,0),(0,1,0),440,740,1,'#c86e40') for i in range(6)];q.plano(None,(-330,-902,z+110),(1,0,0),(0,0,1),660,320,1,'#6a7480')
    def t_(c): forma(c,pol(tubo(cat([(0,0),(0,-210),(70,-250),(120,-190)],11),[30,26,24])),'#c0c8d0',[(pol(tubo(cat([(8,0),(8,-206),(74,-240),(126,-190)],11),[12,10,9])),'#6a7480')],1,4,4);agua and emite(c,lambda c:c.drawPath(pol([(110+3*math.sin(T*30),-186),(130+3*math.sin(T*33),-186),(134,10),(106,10)]),_t('#c0e8ff',a=.55)),(90,-200,150,20))
    q.bb(-60,-905,z+440,1.,t_)
    def pr(c): [forma(c,oval(i*26,-120-i*4,40,118),('#e8ecf0','#d0e0e8','#f0e8d8')[i%3],[(oval(i*26+14,-112-i*4,28,100),'#8a98a8')],1,4,0) for i in range(5)]
    q.bb(620,-905,z+300,1.,pr)
def ceuF(q,T,y0,cores,sol=None,lua=False,z=16000):
    """céu em faixas chapadas"""
    n=len(cores)
    for i,co in enumerate(cores): al=0 if i else 160000;q.plano(None,(-110000,y0-(n-i)*1500-al,z+i*-40),(1,0,0),(0,1,0),220000,1500*(n-i)+500+al,1,co)
    if sol: x,y,r,co=sol;q.bb(x,y,z-600,1.,lambda c:emite(c,lambda c:(_r(c,0,0,r*3.2,co,.6),c.drawPath(oval(0,0,r,r),_t(mistura(co,'#ffffff',.6)))),(-r*3.3,-r*3.3,r*3.3,r*3.3)))
def fazenda(q,T,noite=0.,antes=None):
    """terra rachada, sol morrendo, árvores secas e a casinha"""
    q.molha=.05;q.amb=(.17,.09,.09) if noite<.5 else (.05,.05,.12);M.fil='#ff9a50' if noite<.5 else '#8ab0ff'
    C_=('#7a1c34','#a82c34','#d84a30','#f07a30','#ffb048') if noite<.5 else ('#0a0c26','#101640','#1a2258','#2a2a62','#4a2e5a');q.neb=(C_[3],26000.);ceuF(q,T,300,C_,(-1500,-3000,1500,'#ff8a30') if noite<.5 else (2500,-6500,900,'#8ab0ff'))
    co='#8a4a2c' if noite<.5 else '#2e2a44';q.plano(None,(-30000,0,-900),(1,0,0),(0,0,1),60000,16500,1,co);r=random.Random(3)
    for i in range(46):   # rachaduras no chão
        x,z=r.uniform(-3600,3600),r.uniform(-300,8000);a=r.uniform(0,3.1);l=r.uniform(200,620);u=(math.cos(a),0,math.sin(a));q.plano(None,(x,-2,z),u,(-u[2],0,u[0]),l,r.uniform(12,30),1,mistura(co,'#0a0410',.7))
    for x,z,e in((-2300,3600,1.),(2500,5200,1.2),(-4200,7500,1.4),(4300,8800,1.5)): q.bb(x,0,z,e,seca)
    for i in range(16): q.bb(-6200+i*780,0,9800,1.,lambda c:(forma(c,pol([(-24,-640),(24,-640),(28,0),(-28,0)]),'#3a1c1c',(),1,4,3),traco(c,[(0,-540),(390,-520),(780,-540)],'#1a0c12',10),traco(c,[(0,-320),(390,-300),(780,-320)],'#1a0c12',10)))
    def casinha(c):
        forma(c,pol([(-700,-900),(700,-900),(700,0),(-700,0)]),'#b87a50',[(pol([(300,-900),(720,-900),(720,10),(380,10)]),'#5a2c30')],1,8,0);forma(c,pol([(-860,-880),(-560,-1400),(560,-1400),(860,-880)]),'#7a2c28',[(pol([(200,-1420),(900,-1420),(900,-860),(420,-860)]),'#3a1020')],1,8,0);forma(c,pol([(-150,-620),(130,-620),(130,0),(-150,0)]),'#1a0a12',(),1,6,0);emite(c,lambda c:[(_r(c,x,-500,300,'#ffb040',.5),c.drawPath(pol([(x-90,-600),(x+90,-600),(x+90,-420),(x-90,-420)]),_t('#ffc060'))) for x in(-430,420)],(-800,-860,800,-150))
    q.bb(3000,0,7600,1.,casinha)
    if noite<.5: q.lz((-1200,-1700,7500),'#ff8a30',2.6,12000,False);q.lz((-1400,-2200,-500),'#ffa050',1.0,4600,True)
    else: q.lz((900,-3200,-300),LUA,1.3,6200,True)
    if antes: antes(q)
def seca(c):
    K='#2a1218';[forma(c,pol(tubo(cat(p,9),w)),K,(),1,4,0) for p,w in(([(0,0),(20,-500),(-30,-1000),(40,-1500)],[150,100,70,20]),([(0,-700),(-300,-1050),(-420,-1500)],[70,46,12]),([(10,-850),(330,-1150),(620,-1240)],[64,40,10]),([(-200,-930),(-520,-1000),(-700,-1200)],[40,26,8]),([(20,-1200),(240,-1500),(260,-1780)],[44,28,8]))]
def estrada(q,T,antes=None,brasas=0.):
    """estrada de terra de noite, mato alto dos lados"""
    q.molha=.12;q.amb=(.04,.05,.13);M.fil='#8ab0ff';q.neb=('#0c1236',11000.);ceuF(q,T,300,('#070a22','#0e1440','#182058','#2c2c6a'));q.bb(1500,-5200,15000,1.,lambda c:emite(c,lambda c:(_r(c,0,0,3600,'#8ab0ff',.5),c.drawPath(oval(0,0,1000,1000),_t('#f0f2e4')),[c.drawPath(oval(a,b,r,r),_t('#c0c8d0')) for a,b,r in((-300,-300,200),(350,150,250),(-150,420,150))]),(-3700,-3700,3700,3700)))
    q.plano(None,(-30000,0,-900),(1,0,0),(0,0,1),60000,16500,1,'#1c3038');q.plano(None,(-620,-2,-900),(1,0,0),(0,0,1),1240,15000,1,'#6a4a3c');[q.plano(None,(x,-3,-900),(1,0,0),(0,0,1),130,15000,1,'#4a3230') for x in(-420,290)]
    r=random.Random(6)
    for i in range(60):
        z=9500-i*165;s=1 if i%2 else -1;q.bb(s*r.uniform(720,1500),0,z,1.,mato,t=T,s=i)
    [q.bb(x,0,z,1.1,seca) for x,z in((-1900,5200),(2100,3300),(-2300,1800))]
    if brasas>0:
        for i in range(12): z=1500+i*420;x=(-90 if i%2 else 90);q.bb(x,-6,z,1.,lambda c,i=i:(forma(c,pol([(-60,-10),(-6,-22),(-6,14),(-46,16)]),'#0c0408',(),None,1,0),forma(c,pol([(60,-10),(6,-22),(6,14),(46,16)]),'#0c0408',(),None,1,0),emite(c,lambda c:(_r(c,0,0,170,'#ff4a10',.55*brasas),c.drawPath(pol([(-50,-6),(-10,-14),(-10,8),(-40,10)]),_t('#ff8a30',a=brasas)),c.drawPath(pol([(50,-6),(10,-14),(10,8),(40,10)]),_t('#ff8a30',a=brasas))),(-180,-180,180,180))))
    q.lz((900,-3400,1200),LUA,1.7,6500,True);q.lz((-900,-2600,4500),LUA,1.1,5200)
    if antes: antes(q)
def mato(c,t,s=0):
    r=random.Random(s);[forma(c,cur([(x-26,0),(x+v*.5,-h*.55),(x+v+18*math.sin(t*1.7+s+x*.01),-h),(x+20+v*.5,-h*.5),(x+26,0)]),('#1e4a44','#16383c','#285a4a')[i%3],(),1,4,0) for i,(x,h,v) in enumerate([(r.uniform(-240,240),r.uniform(380,860),r.uniform(-150,150)) for _ in range(9)])]
def predio(c,w,h,co,s,T):
    forma(c,pol([(-w,-h),(w,-h),(w,0),(-w,0)]),co,[(pol([(w*.35,-h-10),(w+10,-h-10),(w+10,10),(w*.35,10)]),mistura(co,'#04040e',.55))],1,8,0);r=random.Random(s)
    J=[(x,y) for y in range(-h+150,-420,230) for x in range(-w+110,w-60,190) if r.random()<.5];a=[r.random() for _ in J]
    emite(c,lambda c:[c.drawPath(pol([(x-46,y-60),(x+46,y-60),(x+46,y+60),(x-46,y+60)]),_t(('#ffd080','#ffb050','#a0d8ff')[int(k*3)],a=.45+.5*k)) for (x,y),k in zip(J,a)],(-w,-h,w,0))
NEON=('#ff2a7a','#2ad8ff','#ffd02a','#7aff5a','#b05aff')
def rua(q,T,chuva=1.,antes=None,onibus=None,z1=9000):
    """rua de cidade à noite, asfalto molhado, letreiros de luz sem palavras"""
    q.molha=1.05;q.amb=(.06,.055,.13);q.neb=('#1a1440',10500.);M.fil='#ff9ad8';ceuF(q,T,300,('#0a0824','#151038','#2a1a54','#4a2660'));q.plano(None,(-9000,0,-900),(1,0,0),(0,0,1),18000,12000,1,'#1c1c2e');[q.plano(None,(-60,-2,-400+i*900),(1,0,0),(0,0,1),120,460,1,'#d8d0b0') for i in range(11)]
    for s in(-1,1): q.plano(None,(s*1500 if s>0 else -3600,-30,-900),(1,0,0),(0,0,1),2100,12000,1,'#4a4660');q.plano(None,(s*1500,-30,-900),(0,0,1),(0,1,0),12000,30,1,'#8a86a0')
    q.bb(0,0,10800,1.,predio,w=1700,h=5200,co='#2c2452',s=40,T=T)
    for i in range(6):
        z=9200-i*1500
        for s in(-1,1): co=('#3a2c5e','#4a2c50','#2c3a64','#3a3050')[(i*2+s)%4];q.bb(s*(3300+140*(i%2)),0,z,1.,predio,w=1300,h=4200+700*((i*3+s)%4),co=co,s=i*7+s,T=T)
        for s in(-1,1):
            n=NEON[(i*2+(s>0))%5];l=1. if math.sin(T*(5+i)+i)>-.9 else .3
            def let(c,n=n,i=i,l=l): forma(c,pol([(-170,-420),(170,-420),(170,420),(-170,420)]),'#14101e',(),1,7,14);emite(c,lambda c:(_r(c,0,0,900,n,.42*l),[c.drawPath(oval(0,-260+k*170,(84,60,96,50)[(k+i)%4],52),skia.Paint(AntiAlias=True,Color=C(mistura(n,'#ffffff',.45),l),Style=skia.Paint.kStroke_Style,StrokeWidth=20)) for k in range(4)]),(-900,-900,900,900))
            q.bb(s*1850,-2300,z-700,1.,let);i%2==0 and q.lz((s*1500,-2100,z-900),n,1.35*l,3300)
    for z in(1400,4300,7200): q.bb(-1650,0,z,1.,lambda c:(forma(c,pol(tubo(cat([(0,0),(0,-2500),(180,-2760),(420,-2780)],13),[50,34,26])),'#1a1826',(),1,4,0),emite(c,lambda c:(_r(c,430,-2740,520,'#ffd8a0',.6),c.drawPath(oval(430,-2750,90,26),_t('#fff4d8'))),(-120,-3300,980,-2200))));q.lz((-1150,-2650,z),'#ffcf90',1.2,2900,z==1400)
    if onibus is not None: q.bb(700,0,onibus,1.,onib,T=T);q.lz((700,-700,onibus-900),'#fff0c8',1.6,3400)
    if antes: antes(q)
    if chuva: q.fx.append(lambda c:(lambda r:[c.drawPath(pol([(x,y),(x+3,y),(x-10,y+l),(x-13,y+l)]),_t('#c8d8ff',a=.34)) for x,y,l in [((r.random()*1300-80),((r.random()*2100+T*3100*(1+.4*r.random()))%2100)-120,r.uniform(50,130)) for _ in range(90)]])(random.Random(4)))
def onib(c,T):
    forma(c,cur([(-560,-1300),(0,-1360),(560,-1300),(600,-700),(590,-90),(-590,-90),(-600,-700)]),'#d84a3a',[(cur([(260,-1380),(640,-1340),(640,-60),(330,-60)]),'#6a1a30')],1,8,0);forma(c,pol([(-500,-1180),(500,-1180),(520,-620),(-520,-620)]),'#1a2a4a',(),1,6,20);[forma(c,oval(s*420,-20,110,90),'#0c0a12',(),1,5,0) for s in(-1,1)]
    emite(c,lambda c:([(_r(c,s*430,-330,900,'#fff0c0',.6),c.drawPath(oval(s*430,-330,80,64),_t('#ffffff'))) for s in(-1,1)],c.drawPath(pol([(-380,-1290),(380,-1290),(380,-1210),(-380,-1210)]),_t('#ffb030',a=.9)),c.drawPath(pol([(-480,-1160),(480,-1160),(500,-640),(-500,-640)]),_t('#6a90d0',a=.18))),(-1400,-1500,1400,700))
def fachada(q,T,acesa=0.,dia=0.,antes=None):
    """a casa vista da rua, de madrugada"""
    q.molha=.5;q.amb=(.035,.05,.13);q.neb=('#0a1030',14000.);M.fil='#8ab0ff';ceuF(q,T,300,('#3a8ad0','#5aa6de','#86c2e4','#f4d8a0') if dia else ('#060820','#0c1240','#16205c','#28307a'));dia or q.bb(-2300,-6000,15000,1.,lambda c:emite(c,lambda c:(_r(c,0,0,3800,'#8ab0ff',.5),c.drawPath(oval(0,0,1100,1100),_t('#f0f2e4')),[c.drawPath(oval(a,b,r,r),_t('#c0c8d0')) for a,b,r in((-300,-300,200),(350,150,250),(-150,420,150))]),(-3900,-3900,3900,3900)))
    q.plano(None,(-26000,0,-900),(1,0,0),(0,0,1),52000,16500,1,'#4a8a4a' if dia else '#24423e');q.plano(None,(-420,-3,-900),(1,0,0),(0,0,1),840,6400,1,'#7a7486');[q.bb(x,0,z,1.5,arvoreQ,t=T,s=x) for x,z in((-3600,7600),(3700,7900),(-2500,9200),(2400,9600))]
    def cs(c):
        forma(c,pol([(-1900,-2300),(1900,-2300),(1900,0),(-1900,0)]),'#4a6a8a',[(pol([(900,-2310),(1920,-2310),(1920,10),(1100,10)]),'#1c2c50')],1,9,0);forma(c,pol([(-2250,-2250),(-1300,-3500),(1300,-3500),(2250,-2250)]),'#8a3a3c',[(pol([(300,-3520),(2300,-3520),(2300,-2230),(900,-2230)]),'#3c142c')],1,9,0);[traco(c,[(-2100+j*110,-2480-j*250),(2100-j*110,-2480-j*250)],'#4a1a2c',12) for j in range(4)]
        forma(c,pol([(-260,-1500),(260,-1500),(260,0),(-260,0)]),'#6a3426',[(pol([(80,-1510),(280,-1510),(280,10),(130,10)]),'#2c1220')],1,7,0);[(forma(c,pol([(x-330,-1650),(x+330,-1650),(x+330,-850),(x-330,-850)]),'#e8e0d0',(),1,7,4),forma(c,pol([(x-280,-1600),(x+280,-1600),(x+280,-900),(x-280,-900)]),'#101c40',(),1,5,2),forma(c,pol([(x-14,-1600),(x+14,-1600),(x+14,-900),(x-14,-900)]),'#e8e0d0',(),1,4,0)) for x in(-1080,1080)]
        emite(c,lambda c:(_r(c,-1080,-1250,900,'#ff5a20',.5*acesa),c.drawPath(pol([(-1350,-1590),(-1100,-1590),(-1100,-910),(-1350,-910)]),_t('#ff8a40',a=.7*acesa)),c.drawPath(pol([(-1060,-1590),(-810,-1590),(-810,-910),(-1060,-910)]),_t('#ff8a40',a=.7*acesa)),[c.drawPath(oval(-1080+s*44,-1300,20,14),_t('#fff0a0',a=acesa)) for s in(-1,1)]),(-2000,-2200,-180,-300))
    q.bb(0,0,6200,1.,cs);[q.bb(s*(700+i*420),0,4700,1.,lambda c:forma(c,pol([(-70,-620),(0,-720),(70,-620),(70,0),(-70,0)]),'#d8d4e0',[(pol([(16,-700),(80,-620),(80,10),(24,10)]),'#5a5a86')],1,6,0)) for s in(-1,1) for i in range(5)]
    q.lz((-1600,-3600,2400),'#ffe0b0' if dia else LUA,1.75 if dia else 1.9,11000,True)
    if dia: q.lz((0,-5200,12500),'#ffffff',5.,34000);q.amb=(.30,.29,.28);q.neb=('#a8c8d8',40000.);M.fil='#ffe8c0'
    if antes: antes(q)
def quintal(q,T):
    """churrasco nos fundos, noite, varal de luzes"""
    q.amb=(.05,.07,.15);q.neb=('#0a1430',12000.);q.molha=.1;M.fil='#ffd890';q.plano(None,(-6000,-6000,8300),(1,0,0),(0,1,0),12000,6100,1,'#16265e');q.plano(None,(-5000,0,-900),(1,0,0),(0,0,1),10000,9200,1,'#2c5a3c')
    r=random.Random(8);[q.bb(r.uniform(-2600,2600),0,r.uniform(400,6000),1.,lambda c:[traco(c,[(x,0),(x*1.4,-60-abs(x))],'#4a8a4a',8) for x in(-30,-10,14,34)]) for _ in range(40)]
    [q.plano(None,(-3300+i*230,-1500,6300),(1,0,0),(0,1,0),200,1500,1,('#6a4a3c','#5e4038')[i%2]) for i in range(29)];[q.bb(x,0,z,1.3,arvoreQ,t=T,s=x) for x,z in((-2100,6000),(2300,5800),(-900,7400),(1100,7600))]
    def var(c):
        for i in range(13): u=i/12;x=-2400+4800*u;y=260*4*u*(1-u)+8*math.sin(T*1.3+i);i<12 and traco(c,[(x,y),(x+200,y+(260*4*(u+.04)*(1-u-.04)-260*4*u*(1-u))),(x+400,260*4*(u+1/12)*(1-u-1/12))],'#141018',6);forma(c,oval(x,y+44,24,34),'#ffd070',(),1,3,0);emite(c,lambda c,x=x,y=y:(_r(c,x,y+44,210,'#ffb040',.5),c.drawPath(oval(x,y+44,17,26),_t('#fff0c0'))),(x-210,y-170,x+210,y+260))
    q.bb(0,-2750,3000,1.,var);[q.lz((x,-2300,y),'#ffc060',1.5,3400) for x,y in((-900,700),(900,900),(200,3300))];q.lz((-500,-2600,5000),LUA,1.4,4200)
def quintalF(q,T):
    """a festa: varais de luz, mesa, bandeirinhas"""
    quintal(q,T);q.amb=(.10,.08,.13);[q.lz((x,-2100,z),'#ffc060',1.5,2900) for x,z in((-1300,1500),(1300,1700))]
    def band(c):
        for i in range(18): u=(i+.5)/18;x=-2400+4800*u;y=300*4*u*(1-u)+9*math.sin(T*1.6+i);forma(c,pol([(x-80,y),(x+80,y),(x+6*math.sin(T*2+i),y+170)]),('#e84a4a','#f0c040','#3aa0d8','#58b868')[i%4],(),1,4,3)
    q.bb(0,-2350,2500,1.,band)
    for i,(x,co) in enumerate(((-1250,'#e84a4a'),(-980,'#f0c040'),(1150,'#3aa0d8'),(1420,'#c85ad8'))): q.bb(x+22*math.sin(T+i),-1750+18*math.sin(T*1.3+i),2400+i*60,1.,lambda c,co=co:(traco(c,[(0,150),(14,500),(-6,1000)],'#e8e0e0',4),forma(c,cur([(0,-170),(110,-120),(136,0),(80,120),(0,160),(-80,120),(-136,0),(-110,-120)]),co,[(cur([(40,-180),(190,-160),(190,170),(20,170),(80,20)]),mistura(co,'#180618',.6))],1,5,0)))
def confete(q,T,t0,n=70):
    def f(c):
        r=random.Random(2)
        for i in range(n):
            u=T-t0-r.random()*.3;x=540+r.uniform(-620,620);y=-200+u*r.uniform(380,760)+r.uniform(-900,500)
            if u>0: a=u*r.uniform(2,6)+i;w=13*abs(math.cos(a))+2;c.drawPath(pol([(x-w,y-7),(x+w,y-9),(x+w,y+7),(x-w,y+9)]),tin(NEON[i%5]))
    q.fx.append(f)

def quartoP(q,T,abre=0.,atras=None,vao=0.,cor='#8a4a34'):
    """quarto do Caio olhando para a porta fechada; vao = luz por baixo; abre = graus"""
    Z=2300;q.amb=(.045,.06,.14);q.neb=('#080a1c',9000.);q.molha=.4;M.fil='#8ab0ff';q.plano(None,(-900,-2700,Z+900),(1,0,0),(0,1,0),1900,2700,1,'#140a16');atras and atras(q)
    A='#2c4c86';[q.plano(None,(x,-2900,Z),(1,0,0),(0,1,0),w,2900,1,A) for x,w in((-1700,1200),(500,1200))];q.plano(None,(-500,-2900,Z),(1,0,0),(0,1,0),1000,560,1,A);[q.plano(None,(x,-2380,Z-6),(1,0,0),(0,1,0),70,2380,1,'#e0d4c4') for x in(-570,500)];q.plano(None,(-570,-2420,Z-6),(1,0,0),(0,1,0),1140,80,1,'#e0d4c4')
    a=math.radians(abre);U=(math.cos(a),0,-math.sin(a));O=(-500,-2340,Z-8);q.plano(None,O,U,(0,1,0),1000,2325,1,cor);[q.plano(None,(O[0]+U[0]*x,y,O[2]+U[2]*x-3),U,(0,1,0),330,h,1,mistura(cor,'#1a0a14',.4)) for x in(120,550) for y,h in((-2180,820),(-1180,980))];q.bb(O[0]+U[0]*915,-1230,O[2]+U[2]*915-8,1.,lambda c:forma(c,oval(0,0,46,46),'#e0b050',[(oval(14,14,40,40),'#7a4a20')],1,5,0))
    q.plano('piso',(-1700,0,-900),(1,0,0),(0,0,1),3400,Z+900,.9);[q.plano(None,(x,-2900,-900),(0,0,1),(0,1,0),Z+900,2900,1,c_) for x,c_ in((-1700,'#24406e'),(1700,'#24406e'))];q.plano(None,(-1700,-2900,-900),(1,0,0),(0,0,1),3400,Z+900,1,'#1a2850')
    [q.bb(x,-1700+y,Z-12,1.,poster,i=i,T=T) for i,(x,y) in enumerate(((-1130,0),(1080,40)))];q.lz((-1200,-2300,200),LUA,1.25,3600,True)
    if vao: q.bb(0,-8,Z-40,1.,lambda c:emite(c,lambda c:(_r(c,0,0,900,'#ff5a18',.5*vao),c.drawPath(pol([(-480,-12),(480,-12),(480,6),(-480,6)]),_t('#ffb060',a=vao)),c.drawPath(pol([(-470,6),(470,6),(900,150),(-900,150)]),_t('#ff6a20',a=.28*vao))),(-920,-920,920,920)));q.lz((0,-120,Z-300),'#ff6a20',1.5*vao,1900)
