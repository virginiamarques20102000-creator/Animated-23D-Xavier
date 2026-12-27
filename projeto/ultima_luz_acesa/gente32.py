"""gente32.py — Caio mergulhador e a avó (viva e afogada), com o corpo novo"""
import sys,os;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/nv/k32']
from corpo32 import *
_B='/tmp/claude-0/s/651813703852/scratchpad/nv/'
import elenco,seres,random
from motor import M,cur,oval,tin,forma,traco,tubo,pol,cat,mistura
from base import _r,_t
E_=elenco.EST;CAIO=13;AVO=len(E_);E_.append((3,'#b9b4ba',4,'#6a4a7a',0,.97));AFOGA=len(E_);E_.append((4,'#8d9896',4,'#6a4a7a',0,.90))
def cabeca(T,x,y,g,k,gira=0.,frente=None,atras=None,**a):
    """cabeça do elenco colada no corpo novo, com o brilho dos olhos"""
    def f(c):
        c.save();c.translate(x,y);c.rotate(gira);c.scale(g,g);M.emi=[];M.aux=False;M.T=1.;atras and atras(c);elenco.cabecaG(c,1.,k,a.get('yaw',0.),a.get('pit',0.),a.get('boca',0.),a.get('ab',.95),a.get('ox',0.),a.get('oy',0.),a.get('medo',0.),a.get('grito',0.),a.get('sorri',0.));frente and frente(c)
        for mt,fn,*_ in M.emi: c.save();c.setMatrix(mt);fn(c);c.restore()
        M.emi=[];c.restore()
    T.pinta(f)
PC,PS='#94603f','#573227';NE,NS='#2b3f55','#121c2c';AM='#f2b01e'
def faixa(P,larg,cor):
    """faixa colorida pintada na roupa, seguindo a curva do corpo"""
    C=curva(P,[larg]*len(P),110)
    def f(X,Y,N): d=np.min([np.hypot(X-x,Y-y)-r for x,y,r in C],0);return [(cor,np.clip(.5-d/2.4,0,1))]
    return f
def soma(*f): return lambda X,Y,N:[q for z in f for q in z(X,Y,N)]
def lanterna(T,o,e,g=1.,acesa=True):
    e=un(e);n=pr(e);T.peca([curva([o-e*72*g,o+e*58*g],[17*g,17*g])],'#3a4048','#12141a',k=3,linha=5,brilho=.5);T.peca([curva([o+e*54*g,o+e*78*g,o+e*98*g],[19*g,28*g,30*g])],AM,'#8a5208',k=3,linha=5,brilho=.5);q=o+e*108*g
    T.peca([curva([q-n*22*g,q+n*22*g],[8*g,8*g])],'#fff6d8','#ffe08a',k=2,linha=4);acesa and T.pinta(lambda c:(_r(c,*map(float,q+e*30),190*g,'#ffe8b0',.75),_r(c,*map(float,q+e*6),70*g,'#ffffff',.9)))
def tronco_n(T,om,qd,cor,cs,k=30.,pad=None,brilho=.3,fem=False,g=1.,mais=()):
    """tronco a partir dos ombros (e,d) e quadris (e,d); mais = pernas que saem dele, tudo numa forma só"""
    a,b=[np.array(p,float) for p in om];c,d=[np.array(p,float) for p in qd];m=(a+b)/2;q=(c+d)/2;v=q-m;h=un(b-a);f=(.86 if fem else 1.)*g
    C=[curva([m+h*s*62*f+v*.10,m+h*s*68*f+v*.30,m+h*s*46*f+v*.66,q+h*s*50*f+v*.0,q+h*s*48*f+v*(.10 if not mais else .02)],np.array([74,88,80,84,78 if not mais else 82])*f,26) for s in(-1,1)]+[curva([a+h*8,m-v*.03,b-h*8],np.array([50,58,50])*f)]
    return T.peca(C+list(mais),cor,cs,k=k,pad=pad,brilho=brilho),C
def caio_pe(T,mascara=False):
    """em pé, lanterna na mão, roupa de mergulho; sola em y=0"""
    OE,OD=(-168,-1322),(168,-1318);QE,QD=(-74,-800),(74,-800);pad_p=lambda s:faixa([(s*150,-800),(s*158,-640),(s*132,-440),(s*146,-280),(s*116,-90)],15,AM)
    T.peca([curva([(-92,-1290),(-92,-930)],[66,66])],'#c9d2da','#4a5666',k=4,linha=6,brilho=.5);T.peca([curva([(92,-1290),(92,-930)],[66,66])],'#c9d2da','#4a5666',k=4,linha=6,brilho=.5)
    T.peca([curva([(0,-1470),(0,-1390),(0,-1340)],[53,55,62])],PC,PS,k=10);PN=[]
    for s in(-1,1):   # pernas e botas
        t=(s*92+(s>0)*22,-92);b=[curva([(t[0],-150),(t[0],-60)],[41,45]),curva([(t[0]-s*4,-46),(t[0]+s*24,-40),(t[0]+s*52,-32)],[43,41,32])];T.peca(b,'#1c222c','#07090e',k=16,brilho=.35);T.peca([curva([(t[0]-s*38,-9),(t[0]+s*70,-9)],[10,10])],'#f2b01e','#8a5208',k=2,linha=5)
        PN+=perna((s*74,-790),(s*92+(s>0)*12,-440),t,lado=-s,atras=-s*.55)
    _,CT=tronco_n(T,(OE,OD),(QE,QD),NE,NS,pad=soma(faixa([(-175,-1260),(-150,-1080),(-128,-930),(-150,-800)],15,AM),faixa([(175,-1260),(150,-1080),(128,-930),(150,-800)],15,AM),pad_p(-1),pad_p(1)),brilho=.42,mais=PN,k=26)
    for s in(-1,1):
        x=s*92+(s>0)*22
        [T.risco(P,'#0c1420',7) for P in([(x-46,-452),(x-10,-438),(x+30,-448)],[(x-34,-408),(x,-398),(x+26,-408)],[(x-30,-130),(x,-122),(x+32,-132)])]
    [T.risco(P,'#0c1420',7) for P in([(-130,-742),(-70,-716),(-16,-738)],[(130,-742),(70,-716),(16,-738)],[(0,-730),(3,-690)])]
    T.risco([(0,-1360),(3,-1150),(0,-900)],'#0a101a',6);[T.risco(P,'#0c1420',7) for P in([(-110,-1000),(-60,-985),(-20,-1000)],[(116,-960),(66,-942),(26,-955)],[(-92,-1150),(-50,-1128),(-14,-1138)],[(92,-1150),(50,-1128),(14,-1138)])]
    for s in(-1,1): T.peca([curva([(s*118,-1352),(s*108,-1200),(s*92,-1020),(s*104,-880)],[17,17,16,15],30)],'#1a1f2a','#07090e',k=3,linha=5,recorte=(CT,30));T.peca([curva([(s*100,-1108),(s*98,-1090)],[21,21])],'#d5dbe0','#5a6470',k=2,linha=4.5,brilho=.6)
    T.peca([curva([(-150,-846),(0,-826),(150,-846)],[21,22,21],30)],'#1a1f2a','#07090e',k=3,linha=5,recorte=(CT,30));T.peca([curva([(-14,-828),(14,-828)],[24,24])],'#d5dbe0','#5a6470',k=2,linha=5,brilho=.7)
    # pescoço e gola
    T.peca([curva([(-50,-1386),(0,-1368),(50,-1386)],[27,31,27],20)],NE,NS,k=4,brilho=.4);T.risco([(-58,-1372),(0,-1350),(58,-1372)],AM,7)
    # braço solto (direita da tela)
    c,m=(232,-1078),(246,-846);mao(T,m,(-.02,1),1.12,PC,PS,1,'solta');B=braco(OD,c,m,1.,1.,-1);T.peca(B,NE,NS,k=20,funde=(CT,30,(OD[0]-30,OD[1]+18),78,118),brilho=.42,pad=faixa([(OD[0]+36,-1330),(c[0]+22,-1080),(m[0]+18,-850)],13,AM));[T.risco(P,'#0c1420',6.5) for P in([(200,-1094),(228,-1080),(262,-1090)],[(206,-1052),(232,-1044),(258,-1052)],[(222,-872),(246,-864),(270,-872)],[(142,-1226),(166,-1204),(196,-1210)])]
    # braço que segura a lanterna
    c,m=(-262,-1092),(-300,-1300);m=np.array(m,float);d=un((-.18,-1.));e=un((-1.,-.16));B=braco(OE,c,m-d*6,1.,1.,1);T.peca(B,NE,NS,k=20,funde=(CT,30,(OE[0]+30,OE[1]+18),78,118),brilho=.42,pad=faixa([(OE[0]-30,-1330),(c[0]-28,-1080),(m[0]-22,-1300)],13,AM));[T.risco(P,'#0c1420',6.5) for P in([(-226,-1128),(-240,-1110),(-226,-1088)],[(-206,-1112),(-216,-1090),(-204,-1072)],[(-326,-1276),(-300,-1268),(-274,-1280)],[(-196,-1236),(-170,-1214),(-140,-1222)])]
    punho(T,m,d,e,1.12,PC,PS,lambda o:lanterna(T,o,e,1.05))
    cabeca(T,4,-1628,.86,CAIO,gira=2.,ab=.92,sorri=.05,ox=-.3,yaw=-.10,medo=.12)
def caio_nada(T):
    """nadando de lado para a esquerda, máscara de rosto inteiro, nadadeiras"""
    OE,OD=(-150,-20),(-70,-70);Q1,Q2=(330,60),(330,20)
    def nad(t,d,g):
        t=np.array(t,float);d=un(d);n=pr(d);T.peca([curva([t+d*20+n*z*20,t+d*130+n*z*46,t+d*270+n*z*78],[26,24,13]) for z in(-1,-.33,.33,1)],AM,'#8a5208',k=34,brilho=.45,linha=6);[T.risco([t+d*90+n*z*28,t+d*170+n*z*48,t+d*262+n*z*70],'#6a3c06',9) for z in(-1,0,1)];T.peca([curva([t-d*10,t+d*50],[43,40])],'#1c222c','#07090e',k=6,brilho=.4)
    nad((950,-96),(1,-.30),1.);T.peca(perna((330,26),(660,-10),(940,-94),.94,1.,1,.7),mistura(NE,NS,.35),NS,k=26,brilho=.25)
    T.peca([curva([(-60,-175),(250,-100)],[62,62])],'#c9d2da','#4a5666',k=4,linha=6,brilho=.7);T.peca([curva([(-128,-190),(-96,-182)],[24,30])],'#4a525e','#14181e',k=4,linha=5,brilho=.6)
    c,m=(80,170),(290,210);mao(T,m,(1,.12),1.05,PC,PS,1,'aberta');T.peca(braco((-70,-20),c,m,.96,1.,1),mistura(NE,NS,.35),NS,k=20,brilho=.25)
    C=[curva([(-110,-30),(20,-30),(180,0),(330,40)],[106,118,96,92],34),curva([(-80,20),(40,26),(160,34)],[92,98,80])];T.peca(C+perna((330,64),(650,170),(925,186),1.,1.,-1,-.7),NE,NS,k=30,brilho=.42,pad=faixa([(-120,40),(60,60),(200,66),(345,96),(650,196),(925,190)],14,AM))
    [T.risco(P,'#0c1420',7) for P in([(150,-60),(168,-10),(156,40)],[(196,-50),(210,0),(198,48)],[(290,-20),(312,30),(300,80)])];T.peca([curva([(60,-140),(74,-20),(60,110)],[17,17,16],26)],'#1a1f2a','#07090e',k=3,linha=5,recorte=(C,30))
    nad((940,190),(1,.20),1.);[T.risco(P,'#0c1420',7) for P in([(640,112),(652,160),(636,214)],[(604,110),(612,150),(600,196)],[(880,150),(890,184),(880,222)])]
    T.peca([curva([(-150,-60),(-232,-104)],[60,56])],NE,NS,k=8,brilho=.4)
    # mangueira e cabeça com máscara
    def masc(c):
        P=cur([(0,-176),(96,-160),(148,-84),(150,20),(126,128),(70,214),(0,236),(-70,214),(-126,128),(-150,20),(-148,-84),(-96,-160)]);c.drawPath(P,tin('#9fe0ff',a=.13));c.save();c.clipPath(P,skia.ClipOp.kIntersect,True);[c.drawPath(pol(q),tin('#ffffff',a=a_,blur=3)) for q,a_ in(([(-150,20),(-60,-180),(-16,-180),(-122,90)],.26),([(-108,120),(0,-180),(14,-180),(-96,150)],.20),([(150,-60),(126,120),(110,120),(134,-80)],.30))];c.restore()
        c.drawPath(P,tin('#0a0610',34));c.drawPath(P,tin('#1f2836',24));P.offset(-3,-4);c.drawPath(P,tin('#7fa0b8',4,a=.8));forma(c,cur([(-46,196),(46,196),(56,250),(0,280),(-56,250)]),'#2a3340',[(cur([(6,190),(80,190),(80,290),(6,290)]),'#0c1018')],1,4,0);[c.drawPath(oval(x,238,7,7),tin(AM)) for x in(-22,0,22)]
    cabeca(T,-330,-150,.80,CAIO,gira=-24.,ab=1.,yaw=-.22,ox=-.45,oy=.1,medo=.45,frente=masc);T.peca([curva([(-250,20),(-190,70),(-130,30),(-110,-60),(-116,-160)],[13]*5,40)],'#20262f','#07090e',k=2,linha=5,brilho=.5)
    # braço da frente com lanterna
    c,m=np.array((-300,170.)),np.array((-510,130.));d=un(m-c);e=un((-1,.10));T.peca(braco((-140,10),c,m-d*6,1.,1.,1),NE,NS,k=20,funde=(C,30,(-120,-10),74,150),brilho=.42,pad=faixa([(-140,44),(-296,204),(-505,160)],13,AM));[T.risco(P,'#0c1420',6.5) for P in([(-290,120),(-276,150),(-262,196)],[(-318,124),(-322,160),(-310,204)],[(-484,104),(-478,134),(-482,164)])]
    punho(T,m,d,un((-.35,-1)),1.08,PC,PS,lambda o:lanterna(T,o,un((-1,.05)),1.05,True) if 0 else lanterna(T,o,un((-.35,-1)),1.05,True))
def flor(X,Y,N):
    q=[]
    for cor,ox,oy,r in(('#f2d9a0',0,0,7.),('#e87a8a',0,0,16.),('#8fc08a',29,31,9.)):
        u=(X+ox+18*np.sin(Y*.013))%74-37;v=(Y+oy+37*np.floor((X+ox)/74))%66-33;a=np.arctan2(v,u);d=np.hypot(u,v)-r*(1+(.28*np.cos(5*a) if r>10 else 0));q.append((cor,np.clip(.5-d/2.4,0,1)*.85))
    return [q[1],q[2],q[0]]
def rugas(k):
    def f(c):
        cor=mistura(elenco._P[elenco.EST[k][0]][1],'#1a0c10',.12)
        for s in(-1,1):
            [traco(c,[(s*x0,y0),(s*x1,y1),(s*x2,y2)],cor,e) for x0,y0,x1,y1,x2,y2,e in((34,20,66,34,100,18,6),(44,32,70,46,96,34,4.5),(112,-20,130,-30,142,-46,4.5),(112,-8,132,-8,146,-14,4.5),(110,4,128,14,140,20,4),(52,92,80,128,72,176,7),(92,120,104,152,92,186,5),(30,186,38,200,34,216,4))]
        [traco(c,[(-82,y),(-26,y-9),(28,y-7),(84,y)],cor,5) for y in(-126,-104,-84)];[traco(c,[(x,118),(x*.9,126)],cor,3) for x in(-20,-8,8,20)]
    return f
def avo_pe(T):
    """viva, na cozinha: vestido florido, avental, xale; uma mão chama, a outra segura o pano"""
    VC,VS='#7a4a86','#36204a';OE,OD=(-146,-1190),(146,-1190);AC,AS='#f3ead8','#a08f9a'
    for s in(-1,1):
        x=s*62;T.peca([curva([(x-s*4,-46),(x+s*16,-38),(x+s*40,-30)],[37,37,29])],'#b8434f','#5a1626',k=12);T.peca([curva([(x-s*30,-9),(x+s*56,-9)],[9,9])],'#e8d8c0','#8a7a70',k=2,linha=4.5);T.peca(perna((x,-560),(x,-330),(x,-74),.86,.98,-s,-s*.5),PC,PS,k=18);T.peca([curva([(x,-150),(x,-82)],[34,33])],'#f0ece2','#a0a0b4',k=6);[T.risco([(x-22,y),(x,y+5),(x+22,y)],'#8a8a9c',4) for y in(-138,-126)]
    SA=[curva([(i*46,-800),(i*62,-600),(i*78,-400),(i*84,-250+8*(i%2))],[52,58,58,46],30) for i in(-2.4,-1.45,-.5,.5,1.45,2.4)];T.peca(SA,VC,VS,k=22,pad=flor,macio=.2);[T.risco([(i*50,-760),(i*66,-540),(i*80,-290)],VS,8,.8) for i in(-1.95,1.95)]
    _,CT=tronco_n(T,(OE,OD),((-78,-800),(78,-800)),VC,VS,pad=flor,brilho=0,g=1.,k=34);
    T.peca([curva([(-60,-1060),(-52,-900),(-54,-800)],[44,46,50]),curva([(60,-1060),(52,-900),(54,-800)],[44,46,50]),curva([(0,-1060),(0,-800)],[50,60])]+[curva([(i*38,-800),(i*50,-600),(i*60,-404)],[48,52,44],22) for i in(-1.6,-.55,.55,1.6)],AC,AS,k=26,macio=.2);T.peca([curva([(-128,-838),(0,-820),(128,-838)],[15,16,15],26)],'#e6d8bc',AS,k=3,linha=5)
    T.risco([(-70,-640),(0,-630),(70,-640)],AS,7);T.risco([(-70,-640),(-66,-560),(0,-534),(66,-560),(70,-640)],AS,6);[T.risco(P,AS,7) for P in([(-84,-700),(-100,-560),(-104,-430)],[(84,-700),(100,-560),(104,-430)],[(-30,-1010),(-34,-940),(-28,-880)],[(34,-990),(28,-930),(34,-870)])]
    T.peca([curva([(0,-1330),(0,-1262),(0,-1210)],[47,48,62])],PC,PS,k=10);[T.risco([(s*16,-1316),(s*20,-1270),(s*8,-1220)],PS,6) for s in(-1,1)]
    # braço direito da tela: segura o pano de prato
    c,m=(214,-972),(92,-880);T.peca(braco(OD,c,m,.96,.94,-1),PC,PS,k=18);T.peca([curva([(OD[0]-6,-1192),(178,-1110),(196,-1050)],[70,66,58])],VC,VS,k=10,pad=flor,funde=(CT,34,(110,-1170),70,120));T.risco([(152,-1030),(196,-1010),(240,-1040)],VS,6)
    d=un((92-214,-880+972));punho(T,m,d,un((-.3,1)),1.02,PC,PS,lambda o:T.peca([curva([o+np.array([z*.6,-34]),o+np.array([z,60]),o+np.array([z*1.5,190])],[17,22,20]) for z in(-26,0,26)],'#e9eef2','#8a98b0',k=12,macio=.2,pad=lambda X,Y,N:[('#d8485a',np.clip(.5-(np.abs((Y-o[1]-130)%46-23)-5)/2.4,0,1)*(Y>o[1]+60))]),1,1.)
    # braço que chama
    c,m=(-262,-1010),(-372,-1150);T.peca(braco((-160,-1160),c,m,.96,.94,1),PC,PS,k=18);T.peca([curva([(-146,-1172),(-196,-1100),(-226,-1060)],[68,64,58])],VC,VS,k=10,pad=flor,funde=(CT,34,(-110,-1170),70,120));T.risco([(-254,-1100),(-232,-1062),(-190,-1024)],VS,6);mao(T,m,(-.50,-1),1.02,PC,PS,1,'aberta',True,1.)
    XC,XS='#c8553d','#5e1c26';tr=lambda X,Y,N:[('#ea9560',np.clip(.5-(np.abs((X*.7+v*Y)%46-23)-2.6)/2.4,0,1)*.55) for v in(1,-1)]
    for s in(-1,1):
        for i in range(8): u=i/8;p=np.array([s*(214*(1-u)**.8+4*u),-1096+128*u-34*math.sin(math.pi*u)]);T.peca([curva([p-[0,12],p+[s*3,12],p+[-s*2,36]],[8,7,4])],XC,XS,k=2,linha=3.5)
    XL=[curva([(s*40,-1262),(s*x1,y1),(s*x2,y2)],[30,r1,r2],24) for s in(-1,1) for x1,y1,r1,x2,y2,r2 in((120,-1234,44,196,-1146,38),(100,-1190,44,158,-1090,34),(70,-1160,40,100,-1048,32),(44,-1130,34,40,-1000,26))]
    T.peca(XL,XC,XS,k=30,macio=.22,pad=tr);[T.risco(P,XS,7) for P in([(-70,-1250),(-124,-1190),(-172,-1110)],[(70,-1250),(124,-1190),(172,-1110)],[(-50,-1220),(-70,-1130),(-80,-1050)],[(50,-1220),(70,-1130),(80,-1050)],[(-30,-1240),(-8,-1160),(0,-1010)],[(34,-1240),(14,-1170),(2,-1090)])];T.peca([curva([(0,-1118)],[15])],'#f2c14a','#8a5a18',k=2,linha=4,brilho=.7)
    cabeca(T,0,-1478,.84,AVO,gira=-3.,ab=.8,sorri=.55,ox=-.4,yaw=-.12,frente=rugas(AVO))
def avo_fundo(T):
    """afogada: cabelo solto na água, olho branco, boca que abre demais; da cintura para cima"""
    A,S='#7d9189','#1f3036';VC,VS='#3c3450','#100e1e';r=random.Random(3)
    T.peca([curva([(-60,-150),(0,-210),(60,-150)],[90,96,90]),curva([(-110,-60),(-104,60)],[52,30]),curva([(110,-60),(104,60)],[52,30])],'#3c474e','#161e24',k=30)
    for i in range(190):
        a=math.radians(-206+232*((i*71)%190)/189);l=r.uniform(210,430);p=np.array([math.cos(a),math.sin(a)]);n=pr(p);w=r.uniform(16,40)*r.choice((-1,1));fa=r.uniform(0,6);Q=[p*(60+(l-60)*u)+n*w*(math.sin(fa+u*5.6)-math.sin(fa))*u**.7+np.array([0,-60-50*u]) for u in np.linspace(0,1,10)];g=r.uniform(.45,.85);T.peca([curva(Q,np.array([12,12,11,10,9,8,6,4.5,3,1.4])*g,36)],('#8d9899','#6b777b','#a9b3b1','#535f65')[i%4],'#2b363c',k=2,linha=2.4)
    T.peca([curva([(0,150),(0,300),(0,360)],[42,40,64])],A,S,k=10);[T.risco([(s*14,220),(s*20,290),(s*8,350)],S,8) for s in(-1,1)]
    _,C=tronco_n(T,((-150,420),(150,420)),((-78,820),(78,820)),VC,VS,pad=lambda X,Y,N:[(c,m*.35) for c,m in flor(X,Y,N)],brilho=0,k=34);[T.risco(P,VS,9) for P in([(-90,470),(-60,600),(-90,760)],[(80,480),(50,620),(84,770)],[(-20,460),(-8,560),(-24,700)])]
    for s,o,c,m,d,ps in((1,(150,430),(286,590),(292,390),(-.30,-1),'garra'),(-1,(-150,430),(-296,570),(-286,350),(.34,-1),'garra')):
        T.peca(braco(o,c,m,1.,.80,-s)[0:1]+braco(o,c,m,1.,.80,-s)[2:],A,S,k=16,funde=(C,34,(o[0]-s*20,450),105,150));T.peca([curva([(o[0]-s*8,o[1]-2),(o[0]+s*44,500),(o[0]+s*72,556)],[66,60,50])],VC,VS,k=10,pad=lambda X,Y,N:[(c,m*.35) for c,m in flor(X,Y,N)],funde=(C,34,(o[0]-s*40,450),86,136));T.risco([(o[0]+s*34,590),(o[0]+s*70,572),(o[0]+s*112,540)],VS,6);mao(T,m,d,1.30,A,S,s,ps,s<0,1.);[T.risco([(c[0]*(1-u)+m[0]*u-12,c[1]*(1-u)+m[1]*u),(c[0]*(1-u-.2)+m[0]*(u+.2)+5,c[1]*(1-u-.2)+m[1]*(u+.2)),(c[0]*(1-u-.36)+m[0]*(u+.36)-6,c[1]*(1-u-.36)+m[1]*(u+.36))],'#3f6670',6,.8) for u in(.25,.5)]
    def rosto(c):
        # rosto cavado e mandíbula caída, desenhados de uma vez
        P=cur([(0,-206),(92,-190),(146,-116),(152,-14),(128,70),(122,190),(96,330),(44,404),(0,414),(-44,404),(-96,330),(-122,190),(-128,70),(-152,-14),(-146,-116),(-92,-190)]);forma(c,P,A,[(cur([(50,-230),(200,-200),(200,450),(50,450),(104,250),(104,80),(92,-30)]),S)],1,5,0)
        [forma(c,cur([(s*24,-52),(s*66,-82),(s*118,-58),(s*124,-4),(s*92,36),(s*46,28)]),'#16222a',(),None,1,0) for s in(-1,1)];[c.drawPath(cur([(s*110,60),(s*122,140),(s*104,230),(s*88,130)]),tin('#2a3c44',a=.8,blur=8)) for s in(-1,1)]
        [traco(c,p,'#2a3a42',7) for p in([(-78,-122),(-10,-134),(74,-120)],[(-70,-98),(-20,-108),(30,-106),(70,-96)],[(-30,-62),(-14,-34),(-20,0)],[(30,-62),(14,-34),(20,0)],[(-50,60),(-86,110),(-92,190)],[(50,60),(86,110),(92,190)],[(-20,40),(0,52),(20,40)])]
        [c.drawPath(oval(s*11,46,6,8),tin('#0a0e12')) for s in(-1,1)]
        B=cur([(0,92),(46,100),(74,150),(76,250),(52,340),(0,368),(-52,340),(-76,250),(-74,150),(-46,100)]);forma(c,B,'#07070b',[(cur([(-60,300),(0,262),(60,300),(50,380),(-50,380)]),'#3a1a26')],1,5,0);c.save();c.clipPath(B,skia.ClipOp.kIntersect,True);R=random.Random(8)
        for i in range(-3,4): x=i*19+R.uniform(-3,3);l=R.uniform(28,46);forma(c,cur([(x-9,86+abs(i)*7),(x+9,86+abs(i)*7),(x+6,104+l+abs(i)*7),(x-3,108+l+abs(i)*7)]),'#cfc6a0',[(pol([(x+2,80),(x+14,80),(x+14,190),(x+2,190)]),'#7a7450')],1,2.4,0)
        for i in range(-2,3): x=i*20+R.uniform(-3,3);l=R.uniform(22,36);forma(c,cur([(x-8,372-abs(i)*10),(x+8,372-abs(i)*10),(x+3,344-l-abs(i)*10),(x-4,344-l-abs(i)*10)]),'#b8b088',(),1,2.4,0)
        c.restore();[traco(c,[(s*70,110),(s*84,200),(s*74,290)],'#5a2630',6) for s in(-1,1)]
        for s in(-1,1): c.drawPath(oval(s*72,-20,30,20),_t('#0a0f14'));c.drawPath(oval(s*72,-20,26,17),_t('#e8efe6'));_r(c,s*72,-20,60,'#d8fff0',.55);c.drawPath(oval(s*72+2,-19,12,12),_t('#a9bdb8',a=.75,blur=2));c.drawPath(oval(s*72+2,-19,4.5,4.5),_t('#5a7278',a=.8,blur=1));c.drawPath(cur([(s*72-34,-44),(s*72+34,-44),(s*72+30,-26+(4 if s<0 else -2)),(s*72,-31),(s*72-30,-26+(-2 if s<0 else 4))]),_t('#4a5e64'));[c.drawPath(cur([(s*72+q*26,-20+z),(s*72+q*15,-20+z*.6),(s*72+q*9,-20)],False),_t('#8a3a40',2)) for q in(-1,1) for z in(-6,5)]
    T.pinta(lambda c:(c.save(),c.scale(.92,.92),c.rotate(5),rosto(c),c.restore()))
    for i in range(46):
        x=-150+300*((i*17)%46)/45;q=1 if x>0 else -1;x=x if abs(x)>112 or i%11==0 else q*r.uniform(112,165);l=r.uniform(150,470);w=r.uniform(8,22);fa=r.uniform(0,6);T.peca([curva([(x*.45,-226),(x*.86,-178),(x*1.02,-90)]+[(x*(1.02+.22*u)+w*math.sin(fa+u*6),-90+l*u) for u in(.2,.4,.6,.8,1.)],np.array([7,8,8,7,6,5,3.4,1.3])*r.uniform(.6,1.05),34)],('#8d9899','#6b777b','#a9b3b1')[i%3],'#2b363c',k=2,linha=2.4)
