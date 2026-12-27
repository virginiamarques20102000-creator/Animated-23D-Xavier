"""atores.py — os personagens em movimento: corpo novo redesenhado a cada pose (1000 unidades = 1 m)"""
from gente32 import *
from gente32 import _B,_r,_t
from motor import noi
S,C=math.sin,math.cos;rot=lambda a:np.array([C(math.radians(a)),S(math.radians(a))])
CELIA=len(E_);E_.append((4,'#5a5450',2,'#6a4a5a',0,.95));MOCO=len(E_);E_.append((4,'#2c2626',3,'#3a4a5a',0,.98));MENINA=len(E_);E_.append((4,'#3a2a22',4,'#6a5a3a',0,.86));TIO=len(E_);E_.append((4,'#6a6462',5,'#5a5a3a',3,1.))
pisca=lambda T,s=0.:.03 if ((T+s)%3.1)<.11 else 1.
def masc(c):
    P=cur([(0,-176),(96,-160),(148,-84),(150,20),(126,128),(70,214),(0,236),(-70,214),(-126,128),(-150,20),(-148,-84),(-96,-160)]);c.drawPath(P,tin('#9fe0ff',a=.10));c.save();c.clipPath(P,skia.ClipOp.kIntersect,True);[c.drawPath(pol(q),tin('#ffffff',a=a_,blur=3)) for q,a_ in(([(-150,20),(-60,-180),(-16,-180),(-122,90)],.22),([(-108,120),(0,-180),(14,-180),(-96,150)],.16),([(150,-60),(126,120),(110,120),(134,-80)],.26))];c.restore()
    c.drawPath(P,tin('#0a0610',34));c.drawPath(P,tin('#1f2836',24));P.offset(-3,-4);c.drawPath(P,tin('#7fa0b8',4,a=.8));forma(c,cur([(-46,196),(46,196),(56,250),(0,280),(-56,250)]),'#2a3340',[(cur([(6,190),(80,190),(80,290),(6,290)]),'#0c1018')],1,4,0);[c.drawPath(oval(x,238,7,7),tin(AM)) for x in(-22,0,22)]
def nad(T,t,d1,d2,g=1.):
    """nadadeira que dobra na água: d1 direção do pé, d2 da ponta"""
    t=np.array(t,float);d1,d2=un(d1),un(d2);n1,n2=pr(d1),pr(d2);m=t+d1*120;f=m+un(d1+d2)*70;p=f+d2*90
    T.peca([curva([t+d1*20+n1*z*20,m+n1*z*44,f+n2*z*60,p+n2*z*78],[26,24,20,13]) for z in(-1,-.33,.33,1)],AM,'#8a5208',k=34,brilho=.45,linha=6);[T.risco([t+d1*80+n1*z*28,f+n2*z*46,p-d2*8+n2*z*68],'#6a3c06',9) for z in(-1,0,1)];T.peca([curva([t-d1*10,t+d1*50],[43,40])],'#1c222c','#07090e',k=6,brilho=.4)
LANT=np.array([-480.,300.])
def nada(T,t,v=1.,medo=.35,ox=-.45,oy=.1,yaw=-.22,gira=0.,boca=0.,ab=None,acesa=True,mira=0.):
    """nadando para a esquerda; pernada alternada, corpo ondulando, lanterna na frente"""
    w=2*math.pi*t/1.25*v;y=9*S(w*2+.4)
    def pn(f,q,l1,l2,b):
        th=b+13*S(w+f);sh=th-5+17*S(w+f-1.05);d=sh+4+26*S(w+f-1.9);q=np.array(q,float);j=q+rot(th)*l1;tt=j+rot(sh)*l2;return q,j,tt,rot(sh+.5*(d-sh)),rot(d+14*S(w+f-2.4))
    q,j,tt,e1,e2=pn(math.pi,(330,22+y*.5),322,270,2);nad(T,tt,e1,e2);T.peca(perna(q,j,tt,.94,1.,1,.7),mistura(NE,NS,.35),NS,k=26,brilho=.25)
    T.peca([curva([(-60,-175),(250,-100)],[62,62])],'#c9d2da','#4a5666',k=4,linha=6,brilho=.7);T.peca([curva([(-128,-190),(-96,-182)],[24,30])],'#4a525e','#14181e',k=4,linha=5,brilho=.6)
    # braço de trás rema
    r=S(w*.5);c=np.array((-70,-20))+rot(56+26*r)*235;m=c+rot(12+38*S(w*.5-.7))*215;mao(T,m,un(m-c),1.05,PC,PS,1,'aberta');T.peca(braco((-70,-20),c,m,.96,1.,1),mistura(NE,NS,.35),NS,k=20,brilho=.25)
    q,j,tt,e1,e2=pn(0,(330,64+y*.5),332,276,10)
    CO=[curva([(-110,-30),(20,-30+y*.5),(180,y),(330,40+y*.5)],[106,118,96,92],34),curva([(-80,20),(40,26),(160,34+y)],[92,98,80])];T.peca(CO+perna(q,j,tt,1.,1.,-1,-.7),NE,NS,k=30,brilho=.42,pad=faixa([(-120,40),(60,60),(200,66+y),q+[14,34],j+[0,30],tt+[0,6]],14,AM))
    [T.risco(P,'#0c1420',7) for P in([(150,-60+y),(168,-10+y),(156,40+y)],[(196,-50+y),(210,y),(198,48+y)],[(290,-20+y),(312,30+y),(300,80+y)])];T.peca([curva([(60,-140),(74,-20),(60,110)],[17,17,16],26)],'#1a1f2a','#07090e',k=3,linha=5,recorte=(CO,30))
    n=pr(un(tt-j));[T.risco([j+z*un(tt-j)-n*50,j+z*un(tt-j)+[0,4],j+z*un(tt-j)+n*50],'#0c1420',7) for z in(-20,14)];nad(T,tt,e1,e2)
    T.peca([curva([(-150,-60),(-232,-104)],[60,56])],NE,NS,k=8,brilho=.4)
    cabeca(T,-330,-150+4*S(w-.6),.80,CAIO,gira=-24.+gira+2*S(w-.8),ab=pisca(t) if ab is None else ab,yaw=yaw,ox=ox,oy=oy,medo=medo,boca=boca,frente=masc);T.peca([curva([(-250,20),(-190,70),(-130,30),(-110,-60),(-116,-160)],[13]*5,40)],'#20262f','#07090e',k=2,linha=5,brilho=.5)
    # braço da frente: antebraço para baixo, lanterna apontando adiante
    z=mira+5*S(w*.5+1);c=np.array((-140.,10))+rot(150+z*.4)*215;m=c+rot(96+z)*190;d=un(m-c);e=un((-1,.02+z*.012));e=un(e-d*(e@d)*.6);T.peca(braco((-140,10),c,m-d*6,1.,1.,1),NE,NS,k=20,funde=(CO,30,(-120,-10),74,150),brilho=.42,pad=faixa([(-140,44),c+[0,34],m+[6,-10]],13,AM));[T.risco([c+np.array(a),c+np.array(b),c+np.array(f)],'#0c1420',6.5) for a,b,f in(((14,-46),(24,-10),(38,26)),((-14,-46),(-20,-6),(-10,38)))]
    punho(T,m,d,e,1.08,PC,PS,lambda o:lanterna(T,o,e,1.05,acesa));T.lan=(m+d*42+e*135,e)
def costas(T,t,acesa=True):
    """de costas, flutuando para o fundo da cena; origem no quadril"""
    w=2*math.pi*t/1.3
    for s in(-1,1):
        f=w+(s>0)*math.pi;q=(s*70,10);j=(s*(96+10*S(f)),300+34*S(f));tt=(s*(92+16*S(f-1)),540+60*S(f-.9));d=un((s*.12,1.));k=.62+.38*S(f-1.6)
        T.peca([curva([(tt[0]+z*20,tt[1]+10),(tt[0]+z*40+s*8,tt[1]+90*k+30),(tt[0]+z*62+s*20,tt[1]+230*k+40)],[25,23,13]) for z in(-1,-.33,.33,1)],AM,'#8a5208',k=30,brilho=.45,linha=6);T.peca(perna(q,j,tt,.98,1.,-s,s*.5),mistura(NE,NS,.12*(s+1)),NS,k=24,brilho=.3,pad=faixa([(q[0]+s*78,10),(j[0]+s*46,j[1]),(tt[0]+s*24,tt[1])],13,AM))
    OE,OD=(-172,-505),(172,-505)
    r=S(w*.5);c=np.array(OE)+rot(118+16*r)*240;m=c+rot(80+26*S(w*.5-.7))*215;mao(T,m,un(m-c),1.05,PC,PS,-1,'aberta');T.peca(braco(OE,c,m,1.,1.,1),NE,NS,k=20,brilho=.4,pad=faixa([(OE[0]-36,-505),c-[34,0],m-[24,0]],13,AM))
    c=np.array(OD)+rot(48+5*r)*235;m=c+rot(-52+6*S(w*.5))*205;d=un(m-c);e=un((.5,-1));T.peca([curva([m-e*50,m+e*70],[17,20])],'#3a4048','#12141a',k=3,linha=5,brilho=.5);T.peca([curva([m+e*66,m+e*104],[24,30])],AM,'#8a5208',k=3,linha=5,brilho=.5);mao(T,m,d,1.05,PC,PS,-1,'solta');T.peca(braco(OD,c,m,1.,1.,-1),NE,NS,k=20,brilho=.4,pad=faixa([(OD[0]+30,-505),c+[34,0],m+[20,0]],13,AM));T.lan=(m+e*110,e)
    tronco_n(T,(OE,OD),((-74,0),(74,0)),NE,NS,brilho=.35,pad=soma(faixa([(-175,-460),(-150,-260),(-128,-110),(-150,0)],15,AM),faixa([(175,-460),(150,-260),(128,-110),(150,0)],15,AM)))
    T.peca([curva([(0,-660),(0,-560)],[56,64])],NE,NS,k=8);[T.risco(P,'#0c1420',7) for P in([(-120,-90),(-60,-74),(-10,-86)],[(120,-90),(60,-74),(10,-86)],[(-140,-420),(-104,-390),(-90,-350)],[(140,-420),(104,-390),(90,-350)])]
    T.peca([curva([(0,-500),(0,-70)],[92,92])],'#c9d2da','#4a5666',k=4,linha=6.5,brilho=.8);T.peca([curva([(0,-150),(0,-140)],[96,96])],'#1a1f2a','#07090e',k=3,linha=5,recorte=([curva([(-100,-150),(100,-150)],[22,22])],3));T.peca([curva([(-86,-400),(0,-394),(86,-400)],[20,20,20])],'#1a1f2a','#07090e',k=3,linha=5);T.peca([curva([(-86,-180),(0,-174),(86,-180)],[20,20,20])],'#1a1f2a','#07090e',k=3,linha=5);T.peca([curva([(0,-610),(0,-588)],[30,40])],'#4a525e','#14181e',k=4,linha=5,brilho=.6);T.peca([curva([(20,-600),(110,-640),(150,-740),(110,-800)],[13]*4,40)],'#20262f','#07090e',k=2,linha=5,brilho=.5)
    nuca(T,0,-800,.86,'#17100f','cachos',t,2.5*S(w*.5));T.peca([curva([(-128,-800),(0,-786),(128,-800)],[15,15,15],30)],'#1f2836','#0a0d14',k=2,linha=5,brilho=.4)
def nuca(T,x,y,g,cor,tipo,t,gira=0.,pele=('#94603f','#573227')):
    """cabeça vista de trás"""
    def f(c):
        c.save();c.translate(x,y);c.rotate(gira);c.scale(g,g);A,S_=pele;r=random.Random(7);CS=mistura(cor,'#000000',.5);CZ=mistura(cor,'#a8b8d8',.35)
        for s in(-1,1): forma(c,cur([(s*140,-40),(s*172,-54),(s*188,-20),(s*176,24),(s*150,44)]),A,[(cur([(s*150,-20),(s*170,-20),(s*160,20)]),S_)],1,3,0)
        forma(c,cur([(0,-214),(92,-194),(150,-116),(156,-10),(140,90),(100,170),(0,196),(-100,170),(-140,90),(-156,-10),(-150,-116),(-92,-194)]),A,[(cur([(50,-230),(200,-200),(200,240),(40,240),(100,60)]),S_)],1,4,0)
        if tipo=='cachos':
            P=[(math.cos(a)*(178+13*math.sin(a*9)+5*math.sin(t*2+a*3)),-60+math.sin(a)*(186+13*math.cos(a*8))) for a in np.linspace(0,6.283,34)[:-1]];forma(c,cur(P),cor,[(cur([(40,-280),(230,-240),(220,160),(60,160),(120,-60)]),CS)],1,4,0)
            for i in range(46): a=r.uniform(0,6.28);l=r.uniform(.1,.92);X,Y=math.cos(a)*150*l,-60+math.sin(a)*160*l;e=r.uniform(15,25);traco(c,[(X+e*math.cos(j*.95+i)*(1-j*.1),Y+e*.8*math.sin(j*.95+i)*(1-j*.1)) for j in range(6)],CZ if i%3 else CS,5)
        elif tipo=='careca':
            forma(c,cur([(-156,-30),(-160,40),(-130,130),(-60,166),(0,150),(60,166),(130,130),(160,40),(156,-30),(120,30),(60,64),(0,70),(-60,64),(-120,30)]),cor,[(cur([(40,0),(200,-40),(200,190),(40,190)]),CS)],1,4,0);[traco(c,[(z*22,80),(z*24,110),(z*21,146)],CZ,5) for z in range(-5,6)]
        elif tipo=='coque':
            forma(c,cur([(0,-232),(104,-210),(164,-120),(166,0),(130,110),(60,166),(0,176),(-60,166),(-130,110),(-166,0),(-164,-120),(-104,-210)]),cor,[(cur([(40,-240),(220,-200),(220,190),(50,190),(110,0)]),CS)],1,4,0);[traco(c,[(z*36,-200+abs(z)*14),(z*26,-110),(z*8,-40)],CZ,5) for z in range(-4,5)];forma(c,oval(0,-20,78,70),cor,[(oval(40,14,70,70),CS)],1,4,0);[traco(c,[(-50+i*8,-40+i*18),(0,-62+i*20),(50-i*6,-34+i*18)],CZ,5) for i in range(4)]
        else:
            v=[14*math.sin(t*1.7+i) for i in range(6)];forma(c,cur([(0,-236),(110,-212),(176,-110),(186,40),(196+v[0],200),(150+v[1],330),(70+v[2],372),(0,360),(-70+v[3],372),(-150+v[4],330),(-196+v[5],200),(-186,40),(-176,-110),(-110,-212)]),cor,[(cur([(50,-240),(240,-200),(260,400),(60,400),(120,60)]),CS)],1,4,0);[traco(c,[(z*20,-210+abs(z)*10),(z*32,40),(z*34+v[(z+5)%6],320-abs(z)*10)],CZ,6) for z in range(-5,6)]
        c.restore()
    T.pinta(f)
def busto(T,t,medo=.6,ox=0.,oy=0.,yaw=0.,boca=0.,ab=None,gira=0.,treme=0.):
    """Caio de frente, peito para cima; origem nos olhos"""
    x=treme*5*S(t*61);y=treme*4*S(t*53)+6*S(t*1.7);OE,OD=(-176+x*.4,330+y*.4),(176+x*.4,330+y*.4)
    T.peca([curva([(-96,320),(-96,640)],[66,66])],'#c9d2da','#4a5666',k=4,linha=6,brilho=.5);T.peca([curva([(96,320),(96,640)],[66,66])],'#c9d2da','#4a5666',k=4,linha=6,brilho=.5)
    r=S(t*1.6)
    for s,o in((-1,OE),(1,OD)): c=np.array(o)+rot(90-s*(26+6*r))*240;m=c+rot(90-s*(12-14*r))*210;T.peca(braco(o,c,m,1.,1.,-s),NE,NS,k=20,brilho=.42,pad=faixa([(o[0]+s*34,330),c+[s*34,0],m+[s*22,0]],13,AM));mao(T,m,un(m-c),1.1,PC,PS,s,'aberta')
    _,CT=tronco_n(T,(OE,OD),((-74,860),(74,860)),NE,NS,brilho=.42,pad=soma(faixa([(-175,390),(-150,580),(-128,740)],15,AM),faixa([(175,390),(150,580),(128,740)],15,AM)))
    T.risco([(0,300),(3,500),(0,760)],'#0a101a',6)
    for s in(-1,1): T.peca([curva([(s*118,300),(s*108,460),(s*92,640),(s*104,780)],[17,17,16,15],30)],'#1a1f2a','#07090e',k=3,linha=5,recorte=(CT,30))
    T.peca([curva([(x*.5,170+y),(0,240),(0,290)],[53,58,66])],NE,NS,k=10,brilho=.4);T.risco([(-58,276),(0,300),(58,276)],AM,7);T.peca([curva([(30+x,232+y),(110,330),(190,300),(190,180),(150,60)],[14]*5,44)],'#20262f','#07090e',k=2,linha=5,brilho=.5)
    cabeca(T,x,y,.86,CAIO,gira=gira+treme*1.2*S(t*47),ab=pisca(t) if ab is None else ab,yaw=yaw,ox=ox,oy=oy,medo=medo,boca=boca,frente=masc)
def molhado(T,t,k=0.,sorri=.2,ox=-.2):
    """Caio chegando em casa na chuva: camisa amarela, calça, tênis; sola em y=0. k=0..1 dá um passo para dentro"""
    B1,B2='#e2a520','#7a4a0c';J1,J2='#34435e','#141b2c';y=5*S(t*2.1);p=S(k*math.pi);OE,OD=(-160,-1310+y),(160,-1308+y);QE,QD=(-70,-800+y*.5),(70,-800+y*.5);PN=[]
    for s in(-1,1):
        l=70*p if s<0 else 0;tx=s*84+(s>0)*10;ty=-92-l;b=[curva([(tx,ty-20),(tx,ty+34)],[38,40]),curva([(tx-s*4,ty+46),(tx+s*22,ty+52),(tx+s*46,ty+60)],[40,38,30])];T.peca(b,'#d8d4cc','#6a6470',k=16);T.peca([curva([(tx-s*34,ty+83),(tx+s*62,ty+83)],[9,9])],'#f4f0ea','#8a8490',k=2,linha=4.5);PN+=perna((s*70,-790+y*.5),(s*88+s*18*(l>0)*p,-440-l*.9),(tx,ty),.98,.96,-s,-s*.5)
    BR=[]
    for s,o in((-1,OE),(1,OD)): r=S(t*1.9+s);c=np.array(o)+rot(90-s*(12+3*r))*238;m=c+rot(90-s*(-2+4*r))*215;BR.append((s,o,c));T.peca(braco(o,c,m,.96,.96,-s),PC,PS,k=18,brilho=.3);mao(T,m,un(m-c),1.08,PC,PS,-s,'solta')
    _,CT=tronco_n(T,(OE,OD),(QE,QD),J1,J2,k=26,mais=PN,brilho=.12);X=[curva([(s*x0,-1290+y),(s*x1,-1080+y),(s*x2,-820+y)],[r0,r1,r2]) for s in(-1,1) for x0,x1,x2,r0,r1,r2 in((96,84,78,70,80,78),(20,20,24,80,90,84))]+[curva([(OE[0]+8,OE[1]),(0,-1330+y),(OD[0]-8,OD[1])],[52,58,52])]
    T.peca(X,B1,B2,k=30,brilho=.35,macio=.16);[T.risco(P,B2,7) for P in([(-120,-1200),(-80,-1120),(-96,-980)],[(120,-1200),(76,-1110),(94,-960)],[(-60,-900),(0,-870),(66,-906)],[(-30,-1180),(-20,-1060),(-36,-940)])];T.risco([(2,-1330+y),(5,-1100+y),(3,-800+y)],B2,6);[T.peca([curva([(4,q+y)],[7])],'#f4e8c8','#8a7a50',k=1,linha=3) for q in(-1220,-1120,-1020,-920)]
    T.peca([curva([(0,-1470+y),(0,-1390+y),(0,-1340+y)],[52,54,60])],PC,PS,k=10);[T.peca([curva([(s*58,-1376+y),(s*52,-1340+y),(s*30,-1296+y)],[13,19,9])],B1,B2,k=8,linha=5) for s in(-1,1)]
    [T.peca([curva([(o[0]-s*6,o[1]+2),np.array(o)*.5+c*.5,c+[0,-24]],[62,58,53])],B1,B2,k=10,brilho=.35,funde=(X,30,(o[0]-s*44,o[1]+22),80,132)) for s,o,c in BR];[T.risco([c+[-44,-36],c+[0,-20],c+[44,-38]],B2,6) for s,o,c in BR]
    def gota(c):
        for i in range(12): u=(t*1.3+i*.37)%1;x=-150+i*27;c.drawPath(oval(x,-60+260*u*u,4,9),_t('#dff2ff',a=.8*(1-u)))
    cabeca(T,2,-1628+y,.86,CAIO,gira=-2+2*S(t*1.3),ab=pisca(t,.7),sorri=sorri,ox=ox,yaw=-.08,frente=gota)
def avo(T,t,boca=0.,sorri=.5,ab=None,yaw=-.12,ox=-.4,oy=0.,gira=0.,alvo=None,pose='aberta',pano=True):
    """viva: respira, balança, estende o braço (alvo=pulso) enquanto fala; sola em y=0"""
    y=6*S(t*1.8);x=7*S(t*.9);VC,VS='#7a4a86','#36204a';OE,OD=(-146+x,-1190+y),(146+x,-1190+y);AC,AS='#f3ead8','#a08f9a';lv=8*S(t*1.1)
    for s in(-1,1):
        X=s*62;T.peca([curva([(X-s*4,-46),(X+s*16,-38),(X+s*40,-30)],[37,37,29])],'#b8434f','#5a1626',k=12);T.peca([curva([(X-s*30,-9),(X+s*56,-9)],[9,9])],'#e8d8c0','#8a7a70',k=2,linha=4.5);T.peca(perna((X,-560),(X,-330),(X,-74),.86,.98,-s,-s*.5),PC,PS,k=18);T.peca([curva([(X,-150),(X,-82)],[34,33])],'#f0ece2','#a0a0b4',k=6)
    SA=[curva([(i*46+x*.6,-800+y*.4),(i*62+lv*.4,-600),(i*78+lv,-400),(i*84+lv*1.6,-250+8*(i%2))],[52,58,58,46],30) for i in(-2.4,-1.45,-.5,.5,1.45,2.4)];T.peca(SA,VC,VS,k=22,pad=flor,macio=.2);[T.risco([(i*50,-760),(i*66+lv*.4,-540),(i*80+lv,-290)],VS,8,.8) for i in(-1.95,1.95)]
    _,CT=tronco_n(T,(OE,OD),((-78+x*.6,-800),(78+x*.6,-800)),VC,VS,pad=flor,brilho=0,g=1.,k=34)
    T.peca([curva([(-60+x,-1060),(-52+x,-900),(-54,-800)],[44,46,50]),curva([(60+x,-1060),(52+x,-900),(54,-800)],[44,46,50]),curva([(x,-1060),(0,-800)],[50,60])]+[curva([(i*38,-800),(i*50+lv*.4,-600),(i*60+lv,-404)],[48,52,44],22) for i in(-1.6,-.55,.55,1.6)],AC,AS,k=26,macio=.2);T.peca([curva([(-128+x*.6,-838),(x*.6,-820),(128+x*.6,-838)],[15,16,15],26)],'#e6d8bc',AS,k=3,linha=5);T.risco([(-70,-640),(0,-630),(70,-640)],AS,7);T.risco([(-70,-640),(-66,-560),(0,-534),(66,-560),(70,-640)],AS,6);[T.risco(P,AS,7) for P in([(-84,-700),(-100,-560),(-104,-430)],[(84,-700),(100,-560),(104,-430)],[(-30,-1010),(-34,-940),(-28,-880)])]
    T.peca([curva([(x*1.2,-1330+y),(x,-1262+y),(x,-1210+y)],[47,48,62])],PC,PS,k=10);[T.risco([(s*16+x,-1316+y),(s*20+x,-1270+y),(s*8+x,-1220+y)],PS,6) for s in(-1,1)]
    c,m=(214+x*.5,-972+y),(92+x*.6,-880+y*.5+4*S(t*2.3));T.peca(braco(OD,c,m,.96,.94,-1),PC,PS,k=18);T.peca([curva([(OD[0]-6,-1192+y),(178+x,-1110+y),(196+x*.6,-1050+y)],[70,66,58])],VC,VS,k=10,pad=flor,funde=(CT,34,(110+x,-1170+y),70,120))
    d=un((m[0]-c[0],m[1]-c[1]));pn=(lambda o:T.peca([curva([o+np.array([z*.6,-34]),o+np.array([z+lv*.3,60]),o+np.array([z*1.5+lv,190])],[17,22,20]) for z in(-26,0,26)],'#e9eef2','#8a98b0',k=12,macio=.2,pad=lambda X,Y,N:[('#d8485a',np.clip(.5-(np.abs((Y-o[1]-130)%46-23)-5)/2.4,0,1)*(Y>o[1]+60))]));punho(T,m,d,un((-.3,1)),1.02,PC,PS,pn,1,1.)
    # braço que se estende: cotovelo por cinemática inversa
    A=np.array(alvo if alvo is not None else (-372+16*S(t*3.1),-1150+10*S(t*2.7)),float);o=np.array((-160+x,-1160+y));v=A-o;L=min(np.linalg.norm(v),386.);u=un(v);A=o+u*L;h=math.sqrt(max(0,200**2-(L/2)**2));c=o+u*L/2+np.array([-u[1],u[0]])*h*(1 if (pr(u)[1]>0) else -1)
    T.peca(braco(o,c,A,.96,.94,1),PC,PS,k=18);T.peca([curva([(-146+x,-1172+y),o*.55+c*.45,o*.18+c*.82],[68,64,58])],VC,VS,k=10,pad=flor,funde=(CT,34,(-110+x,-1170+y),70,120));mao(T,A,un(A-c)+np.array([.12*S(t*3.4),-.10]),1.02,PC,PS,1,pose,True,1.)
    XC,XS='#c8553d','#5e1c26';tr=lambda X,Y,N:[('#ea9560',np.clip(.5-(np.abs((X*.7+v_*Y)%46-23)-2.6)/2.4,0,1)*.55) for v_ in(1,-1)]
    for s in(-1,1):
        for i in range(8): q=i/8;p=np.array([x+s*(214*(1-q)**.8+4*q),y-1096+128*q-34*math.sin(math.pi*q)]);T.peca([curva([p-[0,12],p+[s*3+lv*.3,12],p+[-s*2+lv*.6,36]],[8,7,4])],XC,XS,k=2,linha=3.5)
    of=np.array([x,y]);g=lambda P:[tuple(np.array(p)+of) for p in P];XL=[curva(g([(s*40,-1262),(s*x1,y1),(s*x2,y2)]),[30,r1,r2],24) for s in(-1,1) for x1,y1,r1,x2,y2,r2 in((120,-1234,44,196,-1146,38),(100,-1190,44,158,-1090,34),(70,-1160,40,100,-1048,32),(44,-1130,34,40,-1000,26))]
    T.peca(XL,XC,XS,k=30,macio=.22,pad=tr);[T.risco(g(P),XS,7) for P in([(-70,-1250),(-124,-1190),(-172,-1110)],[(70,-1250),(124,-1190),(172,-1110)],[(-50,-1220),(-70,-1130),(-80,-1050)],[(50,-1220),(70,-1130),(80,-1050)],[(-30,-1240),(-8,-1160),(0,-1010)],[(34,-1240),(14,-1170),(2,-1090)])];T.peca([curva(g([(0,-1118)]),[15])],'#f2c14a','#8a5a18',k=2,linha=4,brilho=.7)
    cabeca(T,x*1.3,-1478+y,.84,AVO,gira=-3.+gira+2*S(t*1.2),ab=(.8 if pisca(t,1.3)>.5 else .03) if ab is None else ab,sorri=sorri,boca=boca,ox=ox,oy=oy,yaw=yaw,frente=rugas(AVO))
def leite(yaw=0.,ox=0.,brilho=.5):
    """olhos leitosos por cima do rosto"""
    def f(c):
        for s in(-1,1): x=s*66+yaw*44;c.drawPath(oval(x,-16,31,20),_t('#0a0f14'));c.drawPath(oval(x,-16,27,17),_t('#e4ece6'));_r(c,x,-16,52,'#d8fff0',brilho);c.drawPath(oval(x+ox*12,-15,11,11),_t('#a9bdb8',a=.8,blur=2));c.drawPath(oval(x+ox*12,-15,4,4),_t('#4a6268',a=.85,blur=1));c.drawPath(cur([(x-34,-42),(x+34,-42),(x+30,-26),(x,-31),(x-30,-26)]),_t('#54686a'))
    return f
def chapeu(c):
    forma(c,cur([(-250,-128),(-150,-176),(0,-190),(150,-176),(250,-128),(150,-112),(0,-120),(-150,-112)]),'#8a7c58',[(cur([(20,-200),(260,-190),(260,-90),(20,-90)]),'#4a4230')],1,5,0);forma(c,cur([(-134,-160),(-122,-270),(-60,-306),(0,-288),(60,-306),(122,-270),(134,-160),(0,-176)]),'#9a8a62',[(cur([(20,-320),(160,-300),(160,-140),(30,-140)]),'#524832')],1,5,0);forma(c,cur([(-134,-160),(-130,-196),(0,-210),(130,-196),(134,-160),(0,-176)]),'#3a2a2a',(),1,3,0)
def oculos(c):
    for s in(-1,1): c.drawPath(oval(s*66,-14,46,40),tin('#14100e',8));c.drawPath(oval(s*66,-14,46,40),tin('#c8b060',3));c.drawPath(oval(s*66,-14,42,36),tin('#cfe8e0',a=.10))
    traco(c,[(-22,-18),(0,-26),(22,-18)],'#c8b060',6)
VIZ=dict(antonio=(9,('#5a6a72','#1e2830'),chapeu),celia=(CELIA,('#6a5a6e','#241e2c'),oculos),moco=(MOCO,('#4a5a5e','#182226'),None),menina=(MENINA,('#6a6a50','#242818'),None),tio=(TIO,('#5a5648','#201e18'),None))
def vizinho(T,t,quem='antonio',yaw=0.,ox=0.,para=0.,mao_=True):
    """na janela: afogado, parado, só a cabeça acompanha; origem nos olhos"""
    k,(RC,RS),ac=VIZ[quem];f=1-para;y=5*f*S(t*.9+k);A,S_='#8fa099','#3c5056';OE,OD=(-158,300+y),(158,300+y)
    if quem in('celia',): pass
    BR=[]
    for s,o in((-1,OE),(1,OD)):
        c=np.array(o)+rot(90-s*14)*220;BR.append((s,o,c));up=mao_ and s>0;m=c+rot(-76 if up else 96)*200;T.peca(braco(o,c,m,.96,.9,-s),A,S_,k=18);up and mao(T,m,un((.1,-1)),1.1,A,S_,-1,'aberta',False,1.)
    _,CT=tronco_n(T,(OE,OD),((-74,820),(74,820)),RC,RS,brilho=0,k=34)
    for s,o,c in BR: T.peca([curva([(o[0]-s*8,o[1]+2),np.array(o)*.4+c*.6,c+[0,-20]],[62,57,51])],RC,RS,k=10,funde=(CT,34,(o[0]-s*40,o[1]+20),84,132));T.risco([c+[-44,-34],c+[0,-18],c+[44,-36]],RS,6)
    [T.risco(P,RS,8) for P in([(-90,380),(-60,520),(-80,700)],[(90,380),(60,520),(84,690)],[(0,330),(4,520),(0,740)])]
    T.peca([curva([(0,160),(0,230),(0,290)],[46,46,58])],A,S_,k=10);L=leite(yaw,ox);cabeca(T,yaw*14,y,.84,k,gira=2.5*f*S(t*.7+k)+yaw*5,ab=.9,yaw=yaw,frente=(lambda c:(L(c),ac and (c.save(),c.translate(yaw*30,0),ac(c),c.restore()))))
FAM=[('careca','#8f9a98',('#4e5a66','#1a2028')),('coque','#9aa4a2',('#6a4a5a','#241624')),('longo','#2c2a2c',('#7a6a42','#2c2414')),('cachos','#2a2422',('#3e5a52','#14221e'))]
def sentado(T,t,i=0,para=0.,vira=0.):
    """de costas na cadeira, cabelo solto na água; origem no quadril; vira=1 mostra o rosto"""
    tp,cc,(RC,RS)=FAM[i];f=1-para;y=6*f*S(t*.8+i*2);x=10*f*S(t*.6+i);A,S_='#8fa099','#3c5056';OE,OD=(-156+x,-500+y),(156+x,-500+y)
    Q=[(s,o,np.array(o)+rot(90-s*16)*225) for s,o in((-1,OE),(1,OD))];[T.peca(braco(o,c,c+rot(90+s*50)*120,.96,.92,-s),A,S_,k=18) for s,o,c in Q]
    _,CT=tronco_n(T,(OE,OD),((-84,0),(84,0)),RC,RS,brilho=0,k=34);[T.peca([curva([(o[0]-s*8,o[1]+2),np.array(o)*.5+c*.5,c],[62,58,54])],RC,RS,k=10,funde=(CT,34,(o[0]-s*40,o[1]+20),84,132)) for s,o,c in Q];T.risco([(x,-470+y),(x*.5,-240),(0,-20)],RS,8);[T.risco(P,RS,8) for P in([(-120,-420),(-80,-300),(-100,-160)],[(120,-420),(80,-300),(100,-160)])];T.peca([curva([(x,-640+y),(x,-540+y)],[46,58])],A,S_,k=10)
    if vira<.5: nuca(T,x*1.2+vira*30,-770+y,.84*1.,cc,tp,t*f+i,3*f*S(t*.7+i),(A,S_))
    else: q=(1-vira)*1.7;k=(9,AFOGA,CELIA,MOCO)[i];L=leite(q);cabeca(T,x*1.2,-770+y,.84,k,ab=.9,yaw=q,frente=L,sorri=.9*vira)
def morta(T,t,b=1.,alc=0.,n=120,gira=5.):
    """a avó afogada; b = abertura da boca; alc = mãos vindo para a frente; origem entre os olhos"""
    A,S_='#7d9189','#1f3036';VC,VS='#3c3450','#100e1e';r=random.Random(3);Y=lambda y:y if y<70 else 70+(y-70)*(.36+.64*b)
    T.peca([curva([(-60,-150),(0,-210),(60,-150)],[90,96,90]),curva([(-110,-60),(-104,60)],[52,30]),curva([(110,-60),(104,60)],[52,30])],'#3c474e','#161e24',k=30)
    for i in range(n):
        a=math.radians(-206+232*((i*71)%n)/(n-1));l=r.uniform(210,430);p=np.array([math.cos(a),math.sin(a)]);q=pr(p);w=r.uniform(16,40)*r.choice((-1,1));fa=r.uniform(0,6)+t*r.uniform(1.2,2.2);Q=[p*(60+(l-60)*u)+q*w*(math.sin(fa+u*5.6)-math.sin(fa))*u**.7+np.array([0,-60-50*u]) for u in np.linspace(0,1,9)];g=r.uniform(.55,1.);T.peca([curva(Q,np.array([12,12,11,10,8,6,4.5,3,1.4])*g,26)],('#8d9899','#6b777b','#a9b3b1','#535f65')[i%4],'#2b363c',k=2,linha=2.4)
    T.peca([curva([(0,150),(0,300),(0,360)],[42,40,64])],A,S_,k=10);[T.risco([(s*14,220),(s*20,290),(s*8,350)],S_,8) for s in(-1,1)];pf=lambda X,Y_,N:[(c,m*.35) for c,m in flor(X,Y_,N)]
    _,CO=tronco_n(T,((-150,420),(150,420)),((-78,820),(78,820)),VC,VS,pad=pf,brilho=0,k=34);[T.risco(P,VS,9) for P in([(-90,470),(-60,600),(-90,760)],[(80,480),(50,620),(84,770)],[(-20,460),(-8,560),(-24,700)])]
    for s in(1,-1):
        o=(s*150,430);c=np.array((s*(290+40*alc),590-60*alc+8*S(t*2+s)));m=np.array((s*(290+70*alc),390-150*alc+10*S(t*2.6+s)));d=(-s*(.32-.1*alc),-1);bb=braco(o,c,m,1.,.80+.25*alc,-s);T.peca(bb[0:1]+bb[2:],A,S_,k=16,funde=(CO,34,(o[0]-s*20,450),105,150));T.peca([curva([(o[0]-s*8,o[1]-2),np.array(o)*.6+c*.4,np.array(o)*.35+c*.65],[66,60,50])],VC,VS,k=10,pad=pf,funde=(CO,34,(o[0]-s*40,450),86,136));mao(T,m,d,1.30+.9*alc,A,S_,s,'garra',s<0,1.)
    def rosto(c):
        yy=lambda P:[(x,Y(y)) for x,y in P];P=cur(yy([(0,-206),(92,-190),(146,-116),(152,-14),(128,70),(122,190),(96,330),(44,404),(0,414),(-44,404),(-96,330),(-122,190),(-128,70),(-152,-14),(-146,-116),(-92,-190)]));forma(c,P,A,[(cur([(50,-230),(200,-200),(200,450),(50,450),(104,250),(104,80),(92,-30)]),S_)],1,5,0)
        [forma(c,cur([(s*24,-52),(s*66,-82),(s*118,-58),(s*124,-4),(s*92,36),(s*46,28)]),'#16222a',(),None,1,0) for s in(-1,1)];[c.drawPath(cur(yy([(s*110,60),(s*122,140),(s*104,230),(s*88,130)])),tin('#2a3c44',a=.8,blur=8)) for s in(-1,1)]
        [traco(c,yy(p),'#2a3a42',7) for p in([(-78,-122),(-10,-134),(74,-120)],[(-70,-98),(-20,-108),(30,-106),(70,-96)],[(-30,-62),(-14,-34),(-20,0)],[(30,-62),(14,-34),(20,0)],[(-50,60),(-86,110),(-92,190)],[(50,60),(86,110),(92,190)],[(-20,40),(0,52),(20,40)])];[c.drawPath(oval(s*11,46,6,8),tin('#0a0e12')) for s in(-1,1)]
        k=max(.04,b);H=lambda P:[(x*(1.25-.25*b),92+(y-92)*k+(1-b)*40) for x,y in P];BO=cur(H([(0,92),(46,100),(74,150),(76,250),(52,340),(0,368),(-52,340),(-76,250),(-74,150),(-46,100)]));forma(c,BO,'#07070b',[(cur(H([(-60,300),(0,262),(60,300),(50,380),(-50,380)])),'#3a1a26')],1,5,0);c.save();c.clipPath(BO,skia.ClipOp.kIntersect,True);R=random.Random(8);y0=(1-b)*40
        for i in range(-3,4): x=i*19+R.uniform(-3,3);l=R.uniform(28,46);forma(c,cur([(x-9,y0+86+abs(i)*7*k),(x+9,y0+86+abs(i)*7*k),(x+6,y0+104+l+abs(i)*7*k),(x-3,y0+108+l+abs(i)*7*k)]),'#cfc6a0',(),1,2.4,0)
        for i in range(-2,3): x=i*20+R.uniform(-3,3);l=R.uniform(22,36);z=y0+92+(280*k)-abs(i)*10;forma(c,cur([(x-8,z),(x+8,z),(x+3,z-28-l),(x-4,z-28-l)]),'#b8b088',(),1,2.4,0)
        c.restore();[traco(c,yy([(s*70,110),(s*84,200),(s*74,290)]),'#5a2630',6) for s in(-1,1)]
        for s in(-1,1): z=1+.25*b;c.drawPath(oval(s*72,-20,30*z,20*z),_t('#0a0f14'));c.drawPath(oval(s*72,-20,26*z,17*z),_t('#e8efe6'));_r(c,s*72,-20,60,'#d8fff0',.55);c.drawPath(oval(s*72+2,-19,11,11),_t('#a9bdb8',a=.75,blur=2));c.drawPath(oval(s*72+2,-19,4.5,4.5),_t('#3a5258',a=.9,blur=1));[c.drawPath(cur([(s*72+q*26,-20+z_),(s*72+q*15,-20+z_*.6),(s*72+q*9,-20)],False),_t('#8a3a40',2)) for q in(-1,1) for z_ in(-6,5)]
    T.pinta(lambda c:(c.save(),c.scale(.92,.92),c.rotate(gira),rosto(c),c.restore()))
    for i in range(34):
        x=-150+300*((i*17)%34)/33;q=1 if x>0 else -1;x=x if abs(x)>96 or i%5==0 else q*r.uniform(96,160);l=r.uniform(150,470);w=r.uniform(8,22);fa=r.uniform(0,6)+t*1.6;T.peca([curva([(x*.62,-250),(x*.90,-190),(x*1.02,-90)]+[(x*(1.02+.22*u)+w*math.sin(fa+u*6)*u**.5,-90+l*u) for u in(.2,.4,.6,.8,1.)],np.array([7,8,8,7,6,5,3.4,1.3])*r.uniform(.6,1.05),30)],('#8d9899','#6b777b','#a9b3b1')[i%3],'#2b363c',k=2,linha=2.4)
def bracomorto(T,t,viva=False,ap=0.):
    """só o braço da avó afogada chegando no interruptor; origem = ponta do dedo; vem da direita"""
    A,S_=(PC,PS) if viva else ('#7d9189','#1f3036');VC,VS=('#7a4a86','#36204a') if viva else ('#3c3450','#100e1e');p=np.array((96.,14+4*S(t*2.2)));c=p+np.array((235,70+8*S(t*1.7)));o=c+np.array((230,-10));T.peca(braco(o,c,p,1.,.84,-1),A,S_,k=16);T.peca([curva([o+[60,0],o,c*.6+o*.4],[78,70,54])],VC,VS,k=10,pad=lambda X,Y,N:[(q,m*(1. if viva else .4)) for q,m in flor(X,Y,N)]);[T.risco([c+(p-c)*u+[0,-12],c+(p-c)*(u+.16)+[0,4],c+(p-c)*(u+.32)+[0,-6]],S_ if viva else '#3f6670',6,.8) for u in(.2,.5)];mao(T,p,(-1,-.06),1.05,A,S_,-1,'aponta',True,1.)

def manometro(T,t,p=.2):
    """relógio do ar na mão do Caio; p = quanto resta (0..1)"""
    c=np.array((-230,420));m=np.array((-70,215));T.peca(braco((-420,700),c,m,1.3,1.2,1),NE,NS,k=20,brilho=.42,pad=faixa([(-470,690),c-[56,20],m-[34,10]],16,AM));T.peca([curva([(20,900),(60,420),(0,150)],[26,26,26],40)],'#20262f','#07090e',k=3,linha=6,brilho=.5)
    T.peca([curva([(0,0),(0,1)],[196,196])],'#20262f','#07090e',k=3,linha=8,brilho=.6)
    def f(k):
        k.drawCircle(0,0,170,_t('#e9eee6'))
        q=skia.Rect.MakeLTRB(-140,-140,140,140);pt=_t('#d8202a');pt.setStyle(skia.Paint.kStroke_Style);pt.setStrokeWidth(30);k.drawArc(q,140,52,False,pt)
        for i in range(21): a=math.radians(140+260*i/20);r=118 if i%5==0 else 138;traco(k,[(r*C(a),r*S(a)),(154*C(a),154*S(a))],'#1a1a1c',8 if i%5==0 else 4)
        _r(k,-70,-90,150,'#ffffff',.35);a=math.radians(140+260*p+1.2*S(t*31));traco(k,[(-34*C(a),-34*S(a)),(60*C(a),60*S(a)),(132*C(a),132*S(a))],'#d01420',13);k.drawCircle(0,0,20,_t('#1a1a1c'))
        k.drawPath(cur([(-150,-60),(-60,-150),(20,-160),(-60,-90),(-120,0)]),_t('#ffffff',a=.35,blur=5))
    T.pinta(f);mao(T,m,un((.45,-1)),1.5,PC,PS,1,'aberta')
