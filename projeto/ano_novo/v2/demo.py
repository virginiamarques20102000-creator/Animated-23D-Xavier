"""demo.py — a Virada, versão demoníaca: crânio de osso queimado, a lua cravada na testa, almas presas no corpo"""
from elenco import *
from elenco import _r,_t
import elenco
_LO=elenco.lua_olho
def alma(c,x,y,g,e,t,f,mc,ab=1.):
    """rosto de alma empurrando a pele por dentro: só buracos e a boca gritando"""
    q=.5+.5*math.sin(t*2.1+f);c.save();c.translate(x+5*math.sin(t*3+f),y-10*q);c.rotate(g+6*math.sin(t*1.3+f));c.scale(e,e*(1+.08*q))
    forma(c,cur([(0,-104),(62,-84),(80,-10),(62,70),(34,126+22*q),(0,140+24*q),(-34,126+22*q),(-62,70),(-80,-10),(-62,-84)]),mc('#7a6a62'),[(cur([(20,-110),(100,-80),(100,120),(10,170+20*q),(44,60),(36,-30)]),mc('#2a1a20'))],1,4,0)
    for s in(-1,1): forma(c,cur([(s*12,-26),(s*34,-44),(s*56,-22),(s*46,10),(s*26,14)]),mc('#080307'),(),None,1,0)
    forma(c,cur([(0,34-6*q),(26,48),(28,86+26*q),(0,112+28*q),(-28,86+26*q),(-26,48)]),mc('#080307'),(),None,1,0);traco(c,[(-58,24),(-40,60),(-44,96)],mc('#2a1a20'),6);c.restore()
def chifre(c,s,t,mc):
    """chifre comprido, torcido, com anéis e ponta em brasa"""
    K=cat([(s*210,-250),(s*470,-420),(s*640,-760),(s*560,-1130),(s*330,-1360)],15);W=[118,108,88,60,8]
    forma(c,pol(tubo(K,W)),mc('#2a2024'),[(pol(tubo(K+[26,18],[w*.52 for w in W])),mc('#0c070c'))],1,8,4)
    for i in range(3,len(K)-4,3):
        d=K[i+1]-K[i-1];n=np.array([-d[1],d[0]])/max(1,np.linalg.norm(d));w=np.interp(i/len(K),[0,.25,.5,.75,1],W);p,q=K[i]-n*w*.52,K[i]+n*w*.52;m=(p+q)/2+d/np.linalg.norm(d)*w*.20;traco(c,[tuple(p),tuple(m),tuple(q)],mc('#5a4a48'),9)
    P2=cat([(s*300,-120),(s*470,-90),(s*600,-190),(s*640,-330)],9);forma(c,pol(tubo(P2,[70,60,40,6])),mc('#2a2024'),[(pol(tubo(P2+[12,14],[36,30,18,3])),mc('#0c070c'))],1,6,4)
def engren(c,x,y,R,n,g,mc):
    """engrenagem enferrujada cravada na carne"""
    c.save();c.translate(x,y);c.rotate(g);P=[]
    for i in range(n):
        for d,k in((-.30,.84),(-.20,1.),(.20,1.),(.30,.84)): a=(i+d)*6.283/n;P.append((math.cos(a)*R*k,math.sin(a)*R*k))
    p=pol(P);p.addPath(oval(0,0,R*.34,R*.34));p.setFillType(skia.PathFillType.kEvenOdd);forma(c,p,mc('#7a4c22'),(),1,7,3);[traco(c,[(math.cos(a)*R*.40,math.sin(a)*R*.40),(math.cos(a)*R*.72,math.sin(a)*R*.72)],mc('#2c170c'),R*.10) for a in np.arange(0,6.2,6.283/5)];c.drawPath(oval(0,0,R*.62,R*.62),skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=R*.03,Color=C(mc('#b8803c')) if not M.aux else 0));c.restore()
ROM=[[(0,0,0,1)],[(-.3,0,-.3,1),(.3,0,.3,1)],[(-.5,0,-.5,1),(0,0,0,1),(.5,0,.5,1)],[(-.7,0,-.7,1),(-.2,0,.2,1),(.6,0,.2,1)],[(-.5,0,0,1),(.5,0,0,1)],[(-.6,0,-.2,1),(.2,0,-.2,1),(.7,0,.7,1)],[(-.8,0,-.4,1),(0,0,-.4,1),(.4,0,.4,1),(.8,0,.8,1)],[(-1.,0,-.6,1),(-.2,0,-.6,1),(.2,0,.2,1),(.6,0,.6,1),(1.,0,1.,1)],[(-.8,0,-.8,1),(-.3,0,.6,1),(.6,0,-.3,1)],[(-.5,0,.5,1),(.5,0,-.5,1)],[(-.8,0,.2,1),(.2,0,-.8,1),(.7,0,.7,1)],[(-1.,0,0.,1),(0.,0,-1.,1),(.4,0,.4,1),(.8,0,.8,1)]]
def halo(c,t,k,mc,J=0.):
    """mostrador de relógio em brasa atrás da cabeça, girando para trás; os ponteiros são lâminas"""
    if k<=0: return
    sil=skia.Path()
    for P in ([(0,-430),(160,-400),(320,-310),(380,-130),(356,60),(404,190),(390,440),(340,470),(310,640+J*.55),(250,890+J),(130,1024+J),(0,1064+J)],): sil.addPath(pol(lados(P)))
    b=skia.OpBuilder();b.add(sil,skia.PathOp.kUnion_PathOp)
    for s in(-1,1): b.add(pol(tubo(cat([(s*210,-250),(s*470,-420),(s*640,-760),(s*560,-1130),(s*330,-1360)],15),[122,112,92,64,10])),skia.PathOp.kUnion_PathOp)
    sil=b.resolve() or sil;c.save()
    def f(c):
        c.clipPath(sil,skia.ClipOp.kDifference,True);c.translate(0,-160)
        _r(c,0,0,1500,'#ff2010',.34*k);c.save();c.rotate(-math.floor(t*2)*6-6*min(1,(t*2%1)*7));R=1060;st=lambda w,co,a=1.:_t(co,w,a=a*k)
        for r,w,co in((R*1.17,16,'#ff3a18'),(R*1.13,5,'#ffa050'),(R*.80,8,'#ff3a18')): [c.drawArc(skia.Rect.MakeLTRB(-r,-r,r,r),a0,71+9*math.sin(a0),False,st(w,co)) for a0 in(4,94,184,274)]
        p=skia.Path()
        for i in range(60): a=i*math.pi/30;q=1.02 if i%5 else .985;p.moveTo(math.cos(a)*R*q,math.sin(a)*R*q);p.lineTo(math.cos(a)*R*1.09,math.sin(a)*R*1.09)
        c.drawPath(p,st(9,'#ff7a30'));p=skia.Path()
        for i in range(12):
            a=(i+1)*math.pi/6;ca,sa=math.cos(a),math.sin(a);h=lambda x,y:(sa*(R*.955-y*150)+ca*x*62,-ca*(R*.955-y*150)+sa*x*62)
            for x0,y0,x1,y1 in ROM[i]: p.moveTo(*h(x0,y0));p.lineTo(*h(x1,y1))
        c.drawPath(p,st(26,mistura('#ff4a18','#ffc060',.5+.4*math.sin(t*6))));c.restore()
        for a,l,w in((-t*50,1010,52),(t*7+140,760,70)): c.save();c.rotate(a);c.drawPath(ponteiro((0,120),(0,-l),w),_t('#ff8a30',a=.9*k));c.restore()
    emite(c,f,(-1500,-1500,1500,1500));c.restore()
RCH=[[(-250,-330),(-196,-262),(-222,-204),(-270,-150)],[(236,-340),(214,-280),(262,-214),(250,-160)],[(-60,-420),(-34,-350),(-70,-300)],[(-300,470),(-244,520),(-262,590),(-216,650)],[(296,440),(250,500),(270,560)],[(90,-430),(120,-370),(96,-318)]]
def virada(c,t,ab=1.,px=0.,py=0.,fen=.17,boca=.2,gira=0.,maos=None,iris=1.,brilho=1.,corpo=True,yaw=0.,brasa=1.,sil=0.,engole=None,fogo=None):
    """(0,0) = a lua cravada na testa (raio 200)."""
    fogo=(iris if fogo is None else fogo)*(1-.6*sil);r=math.sin(t*1.7);mc=lambda k:mistura(k,'#05030a',sil);J=boca*520;OS,OSS,OSE=mc('#7c6c5a'),mc('#3c2a2c'),mc('#180d14');CR,CRS=mc('#2c2024'),mc('#0f090e');NG=mc('#060206')
    fs=[.14*math.sin(t*3+i*1.3)+.86 for i in range(8)];c.save();c.save();c.translate(0,620);c.rotate(gira);c.translate(yaw*60,-620);halo(c,t,fogo*brilho,mc,J);c.restore()
    if corpo:
        for s in(-1,1): membro(c,[(s*200,1230),(s*620,1060+14*r),(s*930,1240),(s*1010,1660)],[190,230,190,150],CR,CRS);[forma(c,pol([(s*(380+i*190),1000+60*i*(i>1)+14*r),(s*(430+i*200),720+70*i+14*r),(s*(490+i*190),1010+70*i*(i>1)+14*r)]),mc('#54464a'),[(pol([(s*(430+i*200),720+70*i),(s*(500+i*190),1020+80*i),(s*(450+i*190),1020+80*i)]),CRS)],1,5,5) for i in range(3)]
        forma(c,cur([(-90,760),(-120,1060),(-420,1100+14*r),(-700,1190),(-560,1560),(-430,2060),(-300,2560),(-420,3600),(420,3600),(300,2560),(430,2060),(560,1560),(700,1190),(420,1100+14*r),(120,1060),(90,760)]),CR,[(cur([(60,760),(800,1060),(800,3600),(200,3600),(170,2160),(260,1560)]),CRS)],1,6,0)
        for s,g in((-1,1),(1,-1)): engren(c,s*640,1330,330,14,t*22*g,mc);engren(c,s*820,1640,210,10,-t*34*g,mc)
        # peito aberto: uma ampulheta de carne, a areia caindo sobre as almas de quem ele comeu
        pt=cur([(0,1170),(270,1190),(390,1330),(330,1560),(150,1740),(70,1830),(150,1920),(330,2100),(390,2330),(270,2470),(0,2490),(-270,2470),(-390,2330),(-330,2100),(-150,1920),(-70,1830),(-150,1740),(-330,1560),(-390,1330),(-270,1190)]);forma(c,pt,mc('#2a0408'),[(cur([(40,1170),(400,1200),(400,1700),(150,1800),(120,1830),(400,2000),(400,2490),(120,2480),(250,2250),(60,1830),(260,1450)]),mc('#0a0104'))],1,14,0)
        c.save();c.clipPath(pt,skia.ClipOp.kIntersect,True);u=(t*.045)%1
        forma(c,pol([(-420,1370+150*u),(-150,1440+170*u),(0,1520+190*u),(150,1440+170*u),(420,1370+150*u),(420,1900),(-420,1900)]),mc('#b87a30'),[(pol([(60,1400),(430,1380),(430,1900),(40,1900)]),mc('#5a3010'))],1,5,10)
        forma(c,cur([(-420,2500),(-330,2330-60*u),(-150,2230-90*u),(0,2130-100*u),(150,2230-90*u),(330,2330-60*u),(420,2500)]),mc('#b87a30'),[(cur([(30,2120),(330,2300),(430,2500),(90,2500)]),mc('#5a3010'))],1,5,0)
        for x,y,g,e,f in((-160,1330,-12,.95,0),(140,1310,10,.9,1.7),(-10,1420,3,1.0,3.1),(-170,2250,-8,1.0,4.4),(165,2240,12,.95,5.2),(0,2330,-4,1.05,2.4)): alma(c,x,y,g,e,t,f,mc)
        forma(c,pol([(-15,1740),(15,1740),(11,2200),(-11,2200)]),mc('#e8a848'),(),None,1,2);c.restore()
        if fogo>0: emite(c,lambda c:(c.save(),c.clipPath(pt,skia.ClipOp.kIntersect,True),_r(c,0,1830,560,'#ff5a14',.55*fogo*fs[0]),[c.drawPath(oval(10*math.sin(j*5+t*9),1740+460*((t*1.3+j*.077)%1)**1.4,5,8),_t('#ffd080',a=fogo)) for j in range(13)],c.restore(),c.drawPath(pt,_t('#ff7a30',7,a=.55*fogo))),(-560,1170,560,2500))
        for y,w in((1165,400),(2495,400)): forma(c,pol([(-w,y-46),(w,y-46),(w-30,y+40),(-w+30,y+40)]),mc('#8a5a24'),[(pol([(60,y-50),(w,y-50),(w,y+44),(90,y+44)]),mc('#3a200e'))],1,8,6)
        for s in(-1,1):
            for i in range(6): y=1290+i*205;forma(c,pol(tubo(cat([(s*610,y-60),(s*560,y+20),(s*430,y+60),(s*270,y+20)],11),[50,48,34,6])),OS,[(pol(tubo(cat([(s*600,y-34),(s*550,y+44),(s*430,y+78)],9),[22,22,12])),OSS)],1,6,0)
        for s in(-1,1):
            for x,y,g,e,f in((520,1790,14,.9,.8),): alma(c,s*x,y,s*g,e,t,f+s,lambda k:mc(mistura(k,'#2c2024',.45)))
    c.translate(0,620);c.rotate(gira);c.translate(yaw*60,-620);R0,D0=franja('vcb2',cur([(-330,320),(-370,-160),(-210,-380),(0,-430),(210,-380),(370,-160),(330,320)],False),260,820,90,18,16,3);pelos(c,R0,D0,mc('#08040a'),20,t,.05)
    for s in(-1,1): chifre(c,s,t,mc)
    # mandíbula, separada do crânio, com tendões esticados
    bp=pol([(-300,520),(300,520),(286,700+J*.5),(210,860+J),(0,930+J),(-210,860+J),(-286,700+J*.5)]);forma(c,bp,mc('#38040a'),[(pol([(-210,600),(210,600),(190,740+J*.6),(110,840+J),(-110,840+J),(-190,740+J*.6)]),mc('#070103'))],1,8,8)
    if brasa>0: emite(c,lambda c:(c.save(),c.clipPath(bp,skia.ClipOp.kIntersect,True),_r(c,0,820+J,460,'#ff2408',.85*brasa*(.35+boca)*fs[1]),c.restore()),(-460,400,460,1500))
    if boca>.35: k=min(1,(boca-.35)*3);[alma(c,x,y+J*.42,g,e*k,t*1.6,f,lambda k_:mc(mistura(k_,'#7a1408',.35))) for x,y,g,e,f in((-86,640,-9,.86,1.),(84,650,10,.80,4.))]
    if engole: engole(c,800+J*.35)
    if boca>.12:   # língua comprida e rachada
        L=cat([(0,860+J),(30*math.sin(t*2.3),800+J*.8),(60*math.sin(t*2.3+1),900+J*1.05),(110*math.sin(t*2.3+1.8),1080+J*1.2)],11);w=min(1,(boca-.12)*4);forma(c,pol(tubo(L,[92*w,96*w,70*w,8])),mc('#8a1420'),[(pol(tubo(L+[14,6],[40*w,44*w,28*w,3])),mc('#3a0610'))],1,5,3)
    M_=[(-330,470),(-300,640+J*.55),(-240,880+J),(-120,1010+J),(0,1050+J),(120,1010+J),(240,880+J),(300,640+J*.55),(330,470),(262,560),(236,680+J*.6),(176,820+J),(80,890+J),(0,905+J),(-80,890+J),(-176,820+J),(-236,680+J*.6),(-262,560)]
    for i in range(11): u=(i-5)/5.2;x=u*206;y=898+J-(130+J*.38)*abs(u)**2.2;l=(110+90*abs(math.cos(i*1.9+.4)))*(1-.3*abs(u))+J*.10;c.save();c.translate(x,y);c.rotate(u*16+3*math.sin(i*5));forma(c,pol([(-24,20),(-15,-l*.55),(3,-l),(16,-l*.5),(24,20)]),mc('#c8b48a'),[(pol([(2,20),(4,-l),(26,20)]),mc('#5e3a28')),(pol([(-26,24),(26,24),(24,-10),(-24,-6)]),mc('#4a1014'))],1,4,2);c.restore()
    forma(c,pol(M_),OS,[(pol([(20,1060+J),(330,900+J),(350,460),(262,560),(236,680+J*.6),(176,826+J),(80,900+J),(20,912+J)]),OSS)],1,8,12);[traco(c,[(x,940+J-.0016*x*x*(1+boca)),(x*1.02,1010+J-.002*x*x)],OSE,8) for x in(-120,-50,24,96)]
    # crânio
    K=[(0,-420),(150,-392),(300,-310),(366,-130),(344,60),(392,190),(376,330),(300,430),(286,560),(226,610),(150,560),(70,600),(0,574)]
    forma(c,pol(lados(K)),OS,[(pol([(90,-430),(470,-430),(470,640),(60,640),(150,520),(210,300),(230,-40)]),OSS),(pol([(300,-330),(480,-330),(480,640),(240,640),(300,440),(330,180)]),OSE)],1,9,18)
    forma(c,cur([(-390,140),(-300,250),(-250,420),(-296,600),(-380,440)]),mc('#5a0c14'),[(cur([(-390,240),(-320,330),(-300,520),(-380,440)]),mc('#22040a'))],1,5,0)   # carne exposta de um lado
    for i in range(4): traco(c,[(-376+i*24,250+i*50),(-318+i*14,330+i*56),(-302+i*8,420+i*50)],mc('#8a2a2a'),7)
    for i,p in enumerate(RCH): traco(c,p,NG,15);fogo>0 and emite(c,lambda c,p=p,i=i:c.drawPath(pol(p,False),_t(mistura('#ff2a0c','#ffa040',.4*fs[i]),7,a=.95*fogo*fs[i])),(-420,-460,420,700))
    # órbitas fundas com brasa lá dentro
    for s in(-1,1):
        o=cur([(s*66,306),(s*150,236),(s*262,250),(s*290,330),(s*226,420),(s*118,420)]);forma(c,o,NG,(),1,9,0);forma(c,pol([(s*40,262),(s*160,196),(s*330,190),(s*300,262),(s*170,250),(s*64,318)]),OS,[(pol([(s*50,290),(s*170,226),(s*320,236),(s*300,262),(s*170,250),(s*64,318)]),OSE)],1,6,6)
        if fogo>0: X=s*176+px*26;Y=336+py*16;emite(c,lambda c,X=X,Y=Y:(_r(c,X,Y,120,'#ff2408',.9*fogo*fs[3]),c.drawPath(oval(X,Y,15,19),_t('#ffb060',a=fogo)),c.drawPath(oval(X,Y,6,8),_t('#fff4d8',a=fogo))),(X-120,Y-120,X+120,Y+120))
        for j,(x,l) in enumerate(((s*150,230),(s*196,330),(s*236,190))): traco(c,[(x,404),(x+5*math.sin(t+j),404+l*.5),(x*1.03,404+l*(.8+.2*math.sin(t*.8+j)))],NG,17-j*3)
    for s in(-1,1): forma(c,pol([(s*7,400),(s*50,470),(s*44,528),(s*10,504)]),NG,(),None,1,5)
    # dentes de cima: presas tortas; dois ponteiros de relógio no lugar dos caninos
    for i in range(13):
        u=(i-6)/6.;x=u*262;y=560+20*math.sin(i*2.4)-50*u*u*abs(u);l=(105+95*abs(math.sin(i*2.3+.7)))*(1-.35*abs(u))+J*.13;c.save();c.translate(x,y);c.rotate(-u*13+3*math.sin(i*7))
        if i in(3,9): forma(c,ponteiro((0,-14),(0,l+110+J*.10),30),mc('#c08a3a'),[(pol([(4,-20),(60,-20),(60,l+160),(4,l+160)]),mc('#5a3414'))],1,5,2)
        else: forma(c,pol([(-25,-22),(25,-22),(17,l*.5),(4,l),(-14,l*.55)]),mc('#d4c296'),[(pol([(6,-22),(28,-22),(28,l),(3,l)]),mc('#6a4630')),(pol([(-28,-26),(28,-26),(26,8),(-26,4)]),mc('#54141a'))],1,4,2)
        c.restore()
    for s,x,l in((-1,-250,0),(1,246,1.),(-1,-214,2.),(1,206,3.)): traco(c,[(x,520),(x+s*8+6*math.sin(t*3+l),620+J*.28),(x*.93,760+J*.62)],mc('#6a1218'),15-3*l)   # tendões
    for i in range(6): x=-190+i*76;l=110+90*math.sin(t*.9+i*2);y=1010+J-.0022*x*x;traco(c,[(x,y),(x+5,y+l)],mc('#120206'),14);not M.aux and c.drawPath(oval(x+5,y+l,9,14),tin(mc('#5a0a10')))   # baba negra
    # a lua cravada na testa: carne rasgada em volta
    P=[(math.cos(a)*(262+26*math.sin(i*2.7)),math.sin(a)*(246+24*math.cos(i*3.3))) for i,a in enumerate(np.linspace(0,6.283,19)[:-1])];forma(c,pol(P),mc('#4a0a10'),[(pol([(x*.94+8,y*.94+8) for x,y in P]),mc('#120306'))],1,8,6);[traco(c,[(math.cos(a)*250,math.sin(a)*236),(math.cos(a+.06)*212,math.sin(a+.06)*204)],mc('#7a1a1e'),10) for a in np.arange(.1,6.2,.42)]
    lua_demo(c,t,ab,iris,px,py,fen,200,brilho);[forma(c,pol([(math.cos(a)*276,math.sin(a)*262),(math.cos(a+.10)*236,math.sin(a+.10)*226),(math.cos(a+.03)*150,math.sin(a+.03)*146),(math.cos(a-.07)*232,math.sin(a-.07)*224)]),OS,(),1,5,3) for a in(-2.5,-1.9,-1.2,-.6,.7,2.4)]
    c.restore();R1,D1=franja('vcb3',cur([(-320,-250),(-170,-400),(0,-430),(170,-400),(320,-250)],False),80,640,90,22,14,6);c.save();c.translate(0,620);c.rotate(gira);c.translate(yaw*60,-620);m=abs(R1[:,0])>190;pelos(c,R1[m],D1[m],mc('#08040a'),17,t,.05);c.restore()
    if maos:
        for (x,y,g,e,ob),s in zip(maos,(-1,1)): membro(c,[(s*900,1260),(s*(abs(x)+330),(y+1000)/2+300),(x,y+70*e)],[170,130,100*min(1.6,e)],CR,CRS);garra(c,x,y,g,e*2.2,ob,t,mc('#3a2a2e'),mc('#12090e'),.3,-s)
def lua_demo(c,t,ab=1.,iris=1.,px=0.,py=0.,fen=.3,R=200,brilho=1.,palp=True):
    """a lua que vira olho: esclera de sangue, íris em brasa, pupila fina"""
    if iris<.03: return _LO(c,t,ab,iris,px,py,fen,R,brilho,palp)
    forma(c,oval(0,0,R,R),'#1c0608',(),1,5,0)
    def f(c):
        c.save();o=oval(0,0,R,R);_r(c,0,0,R*3.6,mistura('#8a9aff','#ff3410',iris),.27*brilho*ab);c.clipPath(o,skia.ClipOp.kIntersect,True);c.drawPath(o,_t(mistura('#f4f0dc','#c89070',iris)));_r(c,0,0,R*.2,'#000000',0.)
        c.drawPath(o,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((0,0),R,[C('#7a0c08',0.),C('#7a0c08',.35*iris),C('#3a0204',.95*iris)],[.45,.72,1.])))
        X,Y=px*R*.30,py*R*.30;r=R*.60*iris
        for i,a in enumerate(np.arange(0,6.28,.29)): j=.10*math.sin(i*4.1);c.drawPath(cur([(math.cos(a)*R,math.sin(a)*R),(math.cos(a+j)*R*.84,math.sin(a+j)*R*.84),(math.cos(a-j)*R*.70,math.sin(a-j)*R*.70),(math.cos(a+j*2)*R*.60,math.sin(a+j*2)*R*.60)],False),_t('#8a0a0a',R*(.026 if i%3 else .045),a=.9*iris))
        c.drawPath(oval(X,Y,r*1.06,r*1.06),_t('#140204'));c.drawPath(oval(X,Y,r*.95,r*.95),skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((X,Y),max(1,r*.95),[C('#ffe070'),C('#ff8a1c'),C('#e02808'),C('#5a0604')],[.12,.40,.74,1.])))
        for i in range(36): a=i*math.pi/18+.02*math.sin(t*5+i);l=.52+.24*abs(math.sin(i*2.7));c.drawPath(pol([(X+math.cos(a)*r*.93,Y+math.sin(a)*r*.93),(X+math.cos(a)*r*l,Y+math.sin(a)*r*l)],False),_t('#3a0404' if i%3 else '#1a0202',r*(.030 if i%3 else .05)))
        c.drawPath(cur([(X,Y-r*.98),(X+r*fen*.9,Y),(X,Y+r*.98),(X-r*fen*.9,Y)]),_t('#030103'));c.drawPath(oval(X-r*.42,Y-r*.44,r*.12,r*.15),_t('#fff4e0'));c.drawPath(oval(X+r*.40,Y+r*.42,r*.06,r*.07),_t('#ffc090',a=.8))
        if ab<.99 and palp:
            for s in(-1,1): h=R*(1-ab)*1.02;c.drawPath(cur([(-R*1.1,s*R*1.3),(-R*1.1,s*(R-h)*.7),(0,s*(R-h)*1.),(R*1.1,s*(R-h)*.7),(R*1.1,s*R*1.3)]),_t('#2a0a0e'));c.drawPath(cur([(-R*1.05,s*(R-h)*.7),(0,s*(R-h)),(R*1.05,s*(R-h)*.7)],False),_t('#7a1a1e',R*.03))
        c.restore()
    if not M.aux and brilho>0: P=c.getTotalMatrix().mapXY(0,0);P2=c.getTotalMatrix().mapXY(R,0);M.sol=(P.x(),P.y(),(.55 if iris<.5 else 1.)*brilho*ab,math.hypot(P2.x()-P.x(),P2.y()-P.y()))
    emite(c,f,(-R*3.6,-R*3.6,R*3.6,R*3.6))
def cliente(c,t,olho=0.,mao=True,gira=0.,sorri=0.):
    """o homem sem rosto: chapéu, sobretudo e um buraco escuro. (0,0) = onde ficaria o rosto"""
    PR,PS,PZ='#1c1822','#08060c','#4a4460';r=math.sin(t*1.3)
    forma(c,cur([(-90,170),(-250,250+5*r),(-350,350+6*r),(-390,800),(-460,1500),(460,1500),(390,800),(350,350+6*r),(250,250+5*r),(90,170)]),PR,[(cur([(60,170),(480,250),(560,1500),(160,1500),(200,700)]),PS)],1,6,0);forma(c,pol([(-60,220),(60,220),(26,620),(-26,620)]),'#3a1018',(),1,4,4)
    for s in(-1,1): forma(c,pol([(s*50,120),(s*210,210),(s*250,420),(s*60,700),(s*90,380)]),'#2a2432',[(pol([(s*90,380),(s*250,420),(s*60,700)]),PS)],1,5,5);
    [forma(c,oval(0,760+i*170,13,13),'#a8803a',(),1,2,0) for i in range(3)]
    c.save();c.rotate(gira);V=cur([(0,-190),(120,-160),(156,-30),(136,100),(70,200),(0,226),(-70,200),(-136,100),(-156,-30),(-120,-160)]);forma(c,V,'#030104',[],1,5,0)
    if not M.aux: [c.drawPath(oval(0,20,120-i*26,170-i*34),tin('#1a0a1c',9,a=.55-.08*i)) for i in range(4)]
    if olho>.02: c.save();c.clipPath(V,skia.ClipOp.kIntersect,True);c.translate(0,10);lua_demo(c,t,min(1.,olho),1.,.3*math.sin(t*5),0,.17,112,.8);c.restore()
    if sorri>0:
        for i in range(9): u=(i-4)/4.;l=36*sorri*(1-.4*abs(u));forma(c,pol([(u*84-9,150-34*u*u),(u*84+9,150-34*u*u),(u*84,150-34*u*u+l)]),'#d4c296',(),1,2,1)
    forma(c,cur([(-300,-120),(-150,-168),(0,-180),(150,-168),(300,-120),(160,-92),(0,-84),(-160,-92)]),PR,[(cur([(0,-120),(300,-120),(160,-92),(0,-84)]),PS)],1,5,0);forma(c,pol([(-150,-150),(-128,-420),(-60,-452),(70,-446),(134,-416),(150,-150),(0,-132)]),PR,[(pol([(40,-460),(180,-440),(180,-130),(60,-130)]),PS)],1,6,14);forma(c,pol([(-152,-160),(152,-160),(148,-214),(-148,-214)]),'#5a1420',(),1,3,3);c.restore()
    if mao:
        X,Y=-300+8*r,560;membro(c,[(-330,420),(-420,660),(X-30,Y+80)],[120,110,80],PR,PS)
        for i in range(5): c.save();c.translate(X,Y);c.rotate(-34+i*13+3*math.sin(t*5+i));forma(c,pol([(-58,-270),(58,-270),(58,-20),(-58,-20)]),('#5a9a62','#7aae5a','#4a8a7a')[i%3],[(pol([(14,-280),(70,-280),(70,0),(24,0)]),'#1c3a34')],1,3,3);c.restore()
        garra(c,X,Y+30,6,1.0,.55,t,'#6a5a5a','#22161c',.75,1)
elenco.virada=virada

lua_olho=lua_demo
