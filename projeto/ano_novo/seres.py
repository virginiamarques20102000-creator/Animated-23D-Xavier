"""seres.py — Krampus e Valdir, com volume, pelo e carne"""
from motor import *
import motor
from motor import _pc
S_=lambda s:(s,)
def lados(P): return P+[(-x,y) for x,y in P[::-1]]
def vira(P,yaw,pit,d): return [(x*(1-.16*abs(yaw))+yaw*d,y+pit*d*.75) for x,y in P]
def membro(c,P,w,cor,som,tx='pano',ta=.5,n=13):
    k=cat(P,n);forma(c,pol(tubo(k,w)),cor,[(pol(tubo(k+[w[0]*.22,w[0]*.10],[i*.55 for i in w])),som)],1,3,8,tx,.30,ta);return k
def garra(c,x,y,g,e=1.,abre=1.,t=0.,cor='#4b4148',som='#1d161e',fecha_=0.,esp=1):
    """mão comprida de cinco dedos com três juntas"""
    c.save();c.translate(x,y);c.rotate(g);c.scale(e*esp,e);R=random.Random(2)
    for i,(X,a,l) in enumerate(((-36,-34,.86),(-13,-11,1.08),(12,9,1.12),(36,30,.92),(-46,-78,.70))):
        a=a*abre+7*math.sin(t*4.3+i*1.7);P=[(X,-30 if i<4 else 14)];b=0
        for j,q in enumerate((74,62,50)): b+=(1 if a<0 else -1)*(6+9*j)*(.5+fecha_*3)+(4*math.sin(t*6+i+j));r=math.radians(a+b-90);P.append((P[-1][0]+math.cos(r)*q*l,P[-1][1]+math.sin(r)*q*l))
        k=cat(P,13);forma(c,pol(tubo(k,[27,22,25,17,20,12])),cor,[(pol(tubo(k+[6,3],[13,11,12,8])),som)],1,3,5,'osso',.34,.6);u=k[-1]-k[-3];u=u/np.linalg.norm(u);n=np.array([-u[1],u[0]]);z=k[-1]-u*8;forma(c,pol([z-n*9,z+n*9,z+u*34+n*5+[4*np.sign(-a),0],z+u*72+[14*np.sign(-a),6]]),'#1a1216',[(pol([z-n*7,z-n*2,z+u*50]),'#8a7a70')],1,2,3)
    forma(c,cur([(-50,44),(-58,-6),(-46,-44),(0,-54),(46,-42),(52,0),(40,46),(0,56)]),cor,[(cur([(10,-50),(60,-40),(60,50),(14,60),(26,0)]),som)],1,3,0,'osso',.3,.6);[traco(c,[(X*.6,30),(X,-34)],som,7) for X in(-30,-10,12,32)];c.restore()
DENTE=random.Random(8);DC=[(DENTE.uniform(.55,1.25),DENTE.uniform(-5,5)) for _ in range(40)]
def cabecaK(c,t,yaw=0.,pit=0.,boca=0.,olho=1.,lingua=.5,ox=0.,cheira=0.,baba=1.,cabelo=True,emi=True):
    """caveira de bode com pele esticada; boca rasgada até a orelha"""
    h=lambda P,d=30:vira(P,yaw,pit,d);A,S,E='#8f8578','#4a3c40','#171016';jw=boca*250
    # chifres
    for s in(-1,1):
        P=[(s*72,-196),(s*160,-300),(s*300,-352),(s*430,-440),(s*476,-600),(s*(404 if s<0 else 440),-744),(s*(300 if s<0 else 400),-800)];k=cat(h(P,10),40);k=k if s<0 else k[:31];w=np.interp(np.linspace(0,1,len(k)),[0,.2,.6,1],[104,92,60,9 if s<0 else 40]);forma(c,pol(tubo(k,w)),'#5b4a42',[(pol(tubo(k+[16,20],w*.5)),'#1d1418')],1,4,4,'osso',.32,.8)
        for i in range(2,len(k)-1,2): d=k[i]-k[i-1];d=d/np.linalg.norm(d);n=np.array([-d[1],d[0]])*w[i]*.5;forma(c,cur([k[i]-n,k[i]+d*11,k[i]+n,k[i]+n*.9-d*9,k[i]-d*1,k[i]-n*.9-d*9]),'#665349',(),None,1,0,'osso',.5,.8)
        P=[(s*118,-130),(s*200,-150),(s*252,-70),(s*226,20),(s*176,34)];k=cat(h(P,6),14);forma(c,pol(tubo(k,[52,42,26,6])),'#4c3c38',(),1,3,4,'osso',.32,.8)
        c.save();c.translate(*h([(s*132,-40)],0)[0]);c.rotate(s*(24+9*math.sin(t*3+s)+14*(noi(t*5,s)>.7)));forma(c,cur([(0,-34),(s*80,-44),(s*168,16),(s*120,20),(s*136,44),(s*70,34),(0,30)]),'#584a4c',[(cur([(s*20,-14),(s*90,-18),(s*128,14),(s*60,20)]),'#2a1418')],1,3,0,'pele',.3);c.restore()
    if cabelo:
        R,D=franja('ckb',cur([(-150,60),(-160,-120),(-90,-230),(0,-262),(90,-230),(160,-120),(150,60)],False),520,250,90,16,10,1);pelos(c,R+[yaw*8,0],D,'#0b080d',4.2,t,.06,.25);pelos(c,R[::3]+[4+yaw*8,0],D[::3]*.9,'#4a4552',2.2,t,.08,.3,.8,2)
    # boca aberta por trás, mandíbula
    forma(c,cur(h([(-128,88),(-70,120),(0,130),(70,120),(128,88),(124,150+jw*.6),(74,236+jw),(0,262+jw),(-74,236+jw),(-124,150+jw*.6)],24)),'#1a0408',[(cur(h([(-60,170+jw*.3),(60,170+jw*.3),(50,250+jw),(-50,250+jw)],20)),'#5a0a12')],None,1,0,None,.30)
    if lingua>0:
        q=lingua;w=math.sin(t*3.1);k=cat(h([(0,190+jw*.75),(6,236+jw),(20+14*w,300+jw+60*q),(-10+44*w,372+jw+150*q),(16+80*w*q,440+jw+250*q)],34),24);forma(c,pol(tubo(k,[62,70,60,44,26,5])),'#7c1a28',[(pol(tubo(k+[10,0],[30,34,30,20,8,2])),'#360810')],1,3,5,'pele',.34,.8);traco(c,[(x-2,y) for x,y in k[::4]],'#300610',6)
    for i in range(-6,7):
        a,dx=DC[i+20];x=i*15.5;y=236+jw-abs(i)**1.7*3.4-(abs(i)>4)*jw*.10;l=(34+26*(i%2))*a*(1+.5*boca);forma(c,pol(h([(x-8,y+6),(x+8,y+6),(x+dx,y-l)],32)),'#b8a67c',[(pol(h([(x+1,y+8),(x+10,y+8),(x+dx,y-l)],32)),'#5a4326')],1,2,2,None,.4)
    forma(c,cur(h([(-134,96),(-122,150+jw*.6),(-84,228+jw),(-46,262+jw),(0,272+jw),(46,262+jw),(84,228+jw),(122,150+jw*.6),(134,96),(146,150+jw*.5),(112,262+jw),(56,330+jw),(0,350+jw),(-56,330+jw),(-112,262+jw),(-146,150+jw*.5)],26)),A,[(cur(h([(20,250+jw),(160,120+jw*.5),(150,260+jw),(40,360+jw)],26)),S)],1,4,0,'pele',.32,.9)
    R,D=franja('ckq',cur([(-104,262),(0,344),(104,262)],False),170,150,90,18,8,4);pelos(c,np.array(h([tuple(r) for r in R],26))+[0,jw],D,'#141016',3.6,t,.05);pelos(c,np.array(h([tuple(r) for r in R[::3]],26))+[0,jw],D[::3],'#6a6470',2,t,.08,.3,.8)
    # crânio
    cr=lados([(0,-252),(74,-232),(128,-160),(146,-60),(138,10),(150,52),(136,92),(92,112),(58,128),(0,134)]);forma(c,cur(h(cr,24)),A,[(cur(h([(20,-260),(180,-230),(190,120),(40,150),(90,40),(60,-100)],24)),S),(cur(h([(100,-200),(190,-160),(190,100),(110,120),(128,0)],24)),E)],1,4,0,'pele',.26,.95)
    for P,w in(([(-60,-214),(-40,-150),(-66,-96)],7),([(30,-222),(16,-160),(44,-104)],8),([(80,-196),(62,-140),(92,-110)],6),([(-96,-160),(-110,-120)],6),([(-18,-240),(-8,-190),(-22,-140)],5),([(100,20),(92,60),(110,86)],6),([(-108,24),(-98,60),(-116,84)],6)): traco(c,h(P,28),'#2a1a20',w)
    for s in(-1,1):
        forma(c,cur(h([(s*40,20),(s*96,2),(s*142,26),(s*128,64),(s*78,70)],42)),'#9b9082',[(cur(h([(s*60,40),(s*140,40),(s*110,76),(s*60,76)],42)),S)],None,1,0,'pele',.42,.8)
        forma(c,cur(h([(s*16,-52),(s*52,-92),(s*106,-84),(s*124,-34),(s*96,10),(s*44,8)],38)),'#2a1216',(),None,1,0,'pele',.5);forma(c,cur(h([(s*26,-46),(s*56,-76),(s*100,-68),(s*112,-32),(s*90,-2),(s*48,-4)],36)),'#050304',(),None,1,0,None,.5)
        X,Y=h([(s*(70),-36)],44)[0];forma(c,oval(X,Y,24,22),'#5a5448',(),None,1,0,None,.5)
        if olho>0 and emi:
            def br(c,X=X,Y=Y): rx=X+ox*7;_r(c,rx,Y,104,'#ff5a1a',.50*olho);_r(c,rx,Y,34,'#ffb04a',.9*olho);c.drawPath(oval(rx,Y,6.5,8.5),_t('#fff4d0',a=min(1,olho)));c.drawPath(pol([(rx-70*olho,Y),(rx,Y-2),(rx+70*olho,Y),(rx,Y+2)]),_t('#ffb060',a=.6*olho,mode=KP,blur=1.5))
            emite(c,br,(px-130,py-130,px+130,py+130) if emi>0 else (px-R,py-R,px+R,py+R))
        forma(c,cur(h([(s*8,-62),(s*40,-104),(s*112,-112),(s*146,-70),(s*112,-80),(s*50,-68),(s*16,-34)],50)),'#a0958a',[(cur(h([(s*20,-60),(s*120,-84),(s*140,-60),(s*30,-30)],50)),S)],None,1,0,'pele',.42,.8)
    for s in(-1,1): forma(c,cur(h([(s*5,34),(s*20,52-6*cheira),(s*(30+6*cheira),92),(s*14,104),(s*4,80)],54)),'#080305',(),None,1,0,None,.4)
    traco(c,h([(0,-60),(4,-10),(0,34)],56),'#c0b4a4',9)
    # gengiva e dentes de cima
    forma(c,cur(h([(-138,84),(-78,112),(0,126),(78,112),(138,84),(120,118),(60,140),(0,150),(-60,140),(-120,118)],40)),'#6a1a22',(),None,1,0,'pele',.4,.9)
    for i in range(-8,9):
        a,dx=DC[i+10];x=i*15;y=140-abs(i)**1.6*1.55;l=(40+44*(i%2==0))*a*(1+.35*boca)*(1.35 if abs(i) in(3,4) else 1);forma(c,pol(h([(x-8.5,y-8),(x+8.5,y-8),(x+dx,y+l)],42)),'#c4b48c',[(pol(h([(x+1,y-8),(x+11,y-8),(x+dx,y+l)],42)),'#5e482a')],1,2,2,None,.4)
    if baba>0 and not M.aux:
        for i,(x,l) in enumerate(((-62,1.),(-30,.7),(34,.9),(66,.6))): u=(t*.5+i*.27)%1;y=176-abs(x)*.25;yb=y+(70+jw*.6)*l*(.5+.5*u);X=h([(x,0)],42)[0][0];c.drawPath(cur([(X,y),(X+3*math.sin(t*3+i),(y+yb)/2),(X,yb)],False),tin('#d8e4ea',2.6,a=.6));c.drawPath(oval(X,yb,4,7),tin('#eef6fa',a=.75))
    if cabelo: R,D=franja('ckf',cur([(-96,-226),(-30,-256),(40,-254),(100,-222)],False),70,300,92,13,6,7);pelos(c,R+[yaw*20,0],D,'#0d0a10',3.4,t,.05,.2,.92,5)
def _t(*a,**k): return motor._tin(*a,**k)
def _r(*a,**k): motor._rad(*a,**k)
def krampus(c,t,yaw=0.,pit=0.,boca=0.,olho=1.,lingua=.5,ox=0.,gira=0.,resp=0.,maos=None,cheira=0.,emi=True,capuz=False):
    """busto com costelas, juba e braços compridos; (0,0)=olhos"""
    b=10*resp;PE,PS='#1d161b','#080508'
    forma(c,cur([(-90,190),(-250,250-b),(-420,330-b),(-440,560),(-300,900),(-260,1300),(260,1300),(300,900),(440,560),(420,330-b),(250,250-b),(90,190)]),PE,[(cur([(60,200),(460,260),(460,1300),(120,1300),(200,700)]),PS)],1,4,0,'pelo',.2,.8)
    for i in range(6):
        for s in(-1,1): y=430+i*74;w=250-i*16;forma(c,pol(tubo(cat([(s*16,y-12-b*.5),(s*w*.55,y-26-b),(s*w,y+30-b)],9),[24,30,16])),'#5a4a4c',(),None,1,4,'osso',.42,.8)
    forma(c,cur([(-26,380),(26,380),(18,860),(0,900),(-18,860)]),'#4a3c40',(),None,1,0,'osso',.4,.8)
    for s in(-1,1): forma(c,pol(tubo(cat([(s*50,150),(s*76,280),(s*30,400)],9),[46,36,24])),'#5c4e4c',(),None,1,4,'pele',.4,.8)
    if maos:
        for s,(mx,my,g,ab,e) in zip((-1,1),maos): 
            if mx is None: continue
            O=np.array([s*370.,370.-b]);Mn=np.array([mx,my],float);d=Mn-O;L=np.linalg.norm(d);n=np.array([-d[1],d[0]])/max(1,L);hh=math.sqrt(max(0,max(390,L*.53)**2-L*L/4));J=max([O+d/2+n*hh*z for z in(1,-1)],key=lambda p:p[1]+s*p[0]);membro(c,[O,(O+J)/2+[s*14,0],J],[150,104,74],'#30262c',PS,'pelo',.8);k=membro(c,[J,(J+Mn)/2+[s*8,10],Mn],[80,70,46],'#463a40',PS,'osso',.7);R,D=franja(f'br{s}',cur([(0,0),(1,0)],False),130,60,100,40,0,9+s);q=np.random.default_rng(5).random(130)[:,None];pelos(c,O+(J-O)*q+R*8,D,'#100c12',3.4,t);pelos(c,J+(Mn-J)*q[:70]*.6+R[:70]*6,D[:70]*.8,'#17121a',3,t);garra(c,*Mn,g,e,ab,t,esp=-s)
    R,D=franja('kj1',cur([(-430,420),(-380,310),(-230,230),(0,300),(230,230),(380,310),(430,420)],False),900,190,90,30,26,2);pelos(c,R-[0,b],D,'#0d0a0f',5,t,.05);pelos(c,R[::2]-[0,b],D[::2]*.9,'#3d3440',2.8,t,.08,.35,.9);pelos(c,R[::5]-[0,b],D[::5]*.8,'#8a8090',1.8,t,.1,.35,.7)
    r=np.random.default_rng(3);R=np.stack([r.uniform(-400,400,900),r.uniform(420,1250,900)],1);R=R[abs(R[:,0])>90+abs(R[:,1]-600)*.10];R=R[abs(R[:,0])<np.interp(R[:,1],[420,560,900,1250],[410,420,300,250])];D=np.stack([R[:,0]*.10+r.normal(0,16,len(R)),r.uniform(50,120,len(R))],1);pelos(c,R,D,'#0b080c',4.6,t,.05);pelos(c,R[::3],D[::3],'#4c404c',2.2,t,.08,.3,.8)
    pm=cat([(-330,350-b),(-180,520),(0,580),(180,520),(330,350-b)],24)
    for i,(x,y) in enumerate(pm[:-1]): u=pm[i+1]-pm[i];c.save();c.translate(x,y+3*math.sin(t*3+i));c.rotate(math.degrees(math.atan2(u[1],u[0])));p=skia.Path();_t('#000000',9).getFillPath(oval(0,0,20,10 if i%2 else 15),p);forma(c,p,'#6a5a50',(),1,2,0,'osso',.5);c.restore()
    for x,y in((-120,556),(0,590),(120,556)): c.save();c.translate(x,y);c.rotate(16*math.sin(t*4+x));forma(c,cur([(0,0),(34,30),(32,68),(0,80),(-32,68),(-34,30)]),'#8a6428',[(cur([(4,0),(50,30),(40,90),(4,86)]),'#2e1c0c')],1,3,0,'osso',.36,.9);c.drawPath(oval(0,58,7,7),tin('#0a0604'));c.restore()
    c.save();c.translate(0,170);c.rotate(gira);c.translate(0,-170);cabecaK(c,t,yaw,pit,boca,olho,lingua,ox,cheira,emi=emi);c.restore()
def krampus4(c,t,f,boca=.4,olho=1.,yaw=0.,gira=0.):
    """de quatro, vindo para a câmera; f = fase do galope; chão em y=700"""
    s0=math.sin(2*math.pi*f);PS='#0c080c'
    forma(c,cur([(-330,120),(-250,-210-30*s0),(0,-300-40*s0),(250,-210-30*s0),(330,120),(230,400),(-230,400)]),'#2a2026',[(cur([(40,-300),(340,-200),(340,400),(120,400)]),PS)],1,4,0,'pelo',.24,.8);R,D=franja('k4c',cur([(-320,100),(-240,-190),(0,-280),(240,-190),(320,100)],False),700,170,250,60,30,3);D2=D*np.sign(R[:,:1])*np.array([-1,1])*-1;pelos(c,R,np.stack([np.sign(R[:,0])*abs(D[:,0])-20,D[:,1]*.8],1),'#0e0a10',5,t,.1);pelos(c,R[::4],np.stack([np.sign(R[::4,0])*abs(D[::4,0]),D[::4,1]*.7],1),'#6e6472',2.2,t,.1)
    for s in(-1,1):
        k=math.sin(2*math.pi*f+(0 if s>0 else 2.4));fr=max(0,k);O=np.array([s*250.,-60.]);Mn=np.array([s*(330+70*fr),690-250*fr]);J=np.array([s*(500+30*fr),210-150*fr]);membro(c,[O,(O+J)/2+[s*10,-30],J],[170,130,86],'#30262c',PS,'pelo',.8);membro(c,[J,(J+Mn)/2+[s*20,0],Mn],[90,78,54],'#463a40',PS,'osso',.7);q=np.random.default_rng(5).random(150)[:,None];R,D=franja('k4b',cur([(0,0),(1,0)],False),150,80,100,40,0,9);pelos(c,O+(J-O)*q+R*9,D,'#100c12',3.6,t);garra(c,*Mn,(150+30*fr)*s,1.5+.6*fr,1.1,t,esp=-s)
    c.save();c.translate(0,60+34*s0);c.rotate(gira+7*math.sin(2*math.pi*f+1));c.scale(1.08,1.08);cabecaK(c,t,yaw,.1,boca,olho,.4);R,D=franja('k4j',cur([(-170,40),(-190,-120),(190,-120),(170,40)],False),10,10,90,10,0,4);c.restore()
# ---------------- Valdir
PV_=('#a07058','#5a3430','#2a161a','#c0937a')
def mix4(P,Q_,k): return [mistura(a,b,k) for a,b in zip(P,Q_)]
def olhoV(c,x,y,a,b,ab,ox,oy,iris,pele,som,e=1.,emi=0.):
    c.save();c.translate(x,y);b=b*e;macio(c,oval(0,4,a*1.34,b*1.62),som,.85,.17,0);lid=cur([(-a,3),(-a*.55,-b*ab),(a*.1,-b*1.08*ab),(a*.7,-b*.66*ab),(a,2),(a*.5,b*.62*ab),(-a*.4,b*.66*ab)]);forma(c,lid,'#d9cfc4',(),None,1,0,None,.36)
    if not M.aux:
        c.save();c.clipPath(lid,skia.ClipOp.kIntersect,True);R=b*.74/max(.8,e**.5);px,py=ox*a*.45,oy*b*.4
        for s in(-1,1): [c.drawPath(cur([(s*a,k*b),(s*a*.7,k*b*.7+2),(s*a*.5,k*b*.4)],False),_t('#a02a30',1.5,a=.6)) for k in(-.4,-.1,.25,.5)]
        c.drawPath(oval(px,py,R*1.05,R*1.05),_t('#0a0608'));p=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((px,py+R*.3),R*1.1,[C(mistura(iris,'#ffe9b0',.55)),C(iris),C(mistura(iris,'#040208',.8))],[0,.5,1]));c.drawPath(oval(px,py,R*.94,R*.94),p)
        for i in range(22): w=6.283*i/22;c.drawPath(pol([(px+math.cos(w)*R*.36,py+math.sin(w)*R*.36),(px+math.cos(w)*R*.88,py+math.sin(w)*R*.88)],False),_t(mistura(iris,('#fff0c0','#080408')[i%2],.6),1.4,a=.55))
        c.drawPath(oval(px,py,R*.38,R*.38),_t('#030203'));c.drawPath(cur([(-a,-2),(-a*.5,-b*.86*ab),(a*.2,-b*.96*ab),(a,-2),(a,-b*2),(-a,-b*2)]),_t('#1a0a10',a=.55,blur=5));c.drawPath(cur([(-a*.9,b*.5*ab),(0,b*.62*ab),(a*.8,b*.36*ab)],False),_t('#ffffff',2,a=.7));c.restore()
        c.drawPath(cur([(-a*1.04,4),(-a*.55,-b*ab),(a*.1,-b*1.1*ab),(a*.7,-b*.68*ab),(a*1.05,3)],False),_t('#120a0e',5));c.drawPath(cur([(-a*.95,6),(-a*.4,b*.68*ab),(a*.5,b*.64*ab),(a,4)],False),_t('#6a2a2a',2.6,a=.8))
        if ab>.3:
            def br(c): c.drawPath(oval(px-R*.32,py-R*.36,R*.17,R*.21),_t('#ffffff'));c.drawPath(oval(px+R*.34,py+R*.34,R*.08,R*.08),_t('#ffffff',a=.7));emi>0 and(_r(c,px,py,120,'#ff5a1a',.5*emi),_r(c,px,py,36,'#ffb04a',.8*emi),c.drawPath(oval(px,py,6,8),_t('#fff0c8',a=emi)))
            emite(c,br,(px-130,py-130,px+130,py+130) if emi>0 else (px-R,py-R,px+R,py+R))
    c.restore()
_ff={}
def fofo(c,ch,P,n,l,t,a='#d8d6da',s=0,esc=1.,ang=90,var=70):
    """pelúcia em gomos com contorno; barba em mechas pontudas quando o fio é longo"""
    if ch not in _ff:
        m=skia.PathMeasure(cur(P,False),False);L=m.getLength();r=random.Random(s+3);pt=lambda d:(lambda q:(q.x(),q.y()))(m.getPosTan(max(0,min(L,d)))[0]);u=skia.Path()
        if l>100:
            u=cur([(-132,226),(-60,276),(0,284),(60,276),(132,226),(150,300),(128,372),(112,346),(92,414),(66,372),(38,452),(4,392),(-30,456),(-62,376),(-92,418),(-112,348),(-130,374),(-150,300)]);w=70
        else:
            w=l*(.52 if esc<1.4 else .74)*max(.8,esc);k=max(3,int(L/(w*.92)));b=skia.PathBuilder() if False else None;ops=skia.OpBuilder()
            for i in range(k+1):
                x,y=pt(L*i/k);z=w*r.uniform(.68,.92);ops.add(oval(x+r.uniform(-3,3),y+r.uniform(-4,4),z,z*.94),skia.PathOp.kUnion_PathOp)
            if 'pom' in ch: ops.add(oval(0,0,30,30),skia.PathOp.kUnion_PathOp)
            u=ops.resolve()
        _ff[ch]=(u,w,[(pt(L*(i+.5)/7),r.uniform(-1,1)) for i in range(7)])
    u,w,T=_ff[ch];c.save();c.translate(1.5*math.sin(t*2+s),0);q=skia.Path(u);q.offset(w*.16,w*.52);e=skia.Path(u);so=skia.Op(e,q,skia.PathOp.kIntersect_PathOp);forma(c,u,mistura(a,'#ffffff',.12),[(so,mistura(a,'#4a4668',.42),0)],1,3.4,0)
    if l>100: [traco(c,P_,mistura(a,'#4a4668',.55),6) for P_ in([(-90,300),(-84,350),(-70,384)],[(-34,310),(-30,370),(-24,420)],[(26,310),(34,370),(36,416)],[(86,300),(88,344),(84,380)])]
    else: [traco(c,[(x-w*.3,y+g*w*.2),(x-w*.05,y+w*.22+g*w*.2),(x+w*.28,y+w*.05+g*w*.2)],mistura(a,'#4a4668',.5),max(3,w*.10)) for (x,y),g in T]
    c.restore()
def cabecaV(c,t,yaw=0.,pit=0.,boca=0.,ab=.9,ox=0.,oy=0.,medo=0.,grito=0.,neg=0.,gorro=True,emi=0.,suor=1.,sorri=0.,morto=0.):
    h=lambda P,d=30:vira(P,yaw,pit,d);A,S,E,Z=mix4(PV_,('#6e6c72','#34303a','#141018','#94929a'),max(neg*.75,morto));jw=boca*30+grito*86;K1='#150a10'
    for s in(-1,1): X=s*150-yaw*20;c.save();c.translate(X,8-pit*10);c.scale(max(.25,1-.6*max(0,yaw*s)),1);forma(c,cur([(-s*8,-44),(s*24,-54),(s*42,-20),(s*30,24),(s*8,46),(-s*8,36)]),A,[(cur([(s*8,-30),(s*28,-28),(s*24,10),(s*8,24)]),S)],1,3,0,'pele',.36,.8);c.restore()
    forma(c,cur(h(lados([(0,-214),(88,-196),(144,-120),(156,-20),(150,70),(122,150+jw*.55),(74,214+jw),(0,238+jw)]),14)),A,[(cur(h([(40,-220),(190,-190),(200,200),(60,260+jw),(110,120),(90,-20)],20)),S),(cur(h([(120,-160),(200,-140),(200,180),(100,230+jw),(140,40)],14)),E)],1,4,0,'pele',.30,.9)
    for i in range(3): traco(c,h([(-84,-128+i*22-medo*8),(-30,-140+i*22-medo*12),(28,-138+i*22-medo*12),(86,-126+i*22-medo*8)],38),mistura(S,E,.3),6)
    for s in(-1,1): macio(c,cur(h([(s*52,30),(s*106,22),(s*134,62),(s*104,116+jw*.3),(s*62,96)],36)),mistura(A,Z,.5),.5,.24,.22);traco(c,h([(s*40,72),(s*70,112+jw*.2),(s*76,166+jw*.6)],48),S,9);traco(c,h([(s*62,60),(s*86,69),(s*110,58)],44),mistura(S,A,.5),4)
    e=1+.38*medo+.3*grito
    for s in(-1,1):
        x,y=h([(s*66,-16)],44)[0];olhoV(c,x,y,35*(1-.25*max(0,yaw*s)),23,max(.03,ab)*(1 if morto<.5 else .6),ox,oy,mistura('#5d6b45','#ff7a2a',neg),A,mistura(S,A,.38),e,emi)
        yy=-66-20*medo-12*grito+10*sorri;P=h([(s*22,yy+16-26*medo+12*sorri),(s*62,yy-8),(s*116,yy+10+8*medo)],50);forma(c,pol(tubo(cat(P,9),[18,26,10])),mistura(A,S,.4),(),None,1,4,'pele',.45);R,D=franja(f'sb{s}',cur([(s*20,0),(s*66,-6),(s*116,8)],False),70,24,-90+s*50,18,4,s+3);q=np.interp(abs(R[:,0]),[20,66,116],[P[0][1],P[1][1],P[2][1]]);pelos(c,np.stack([R[:,0]*(1-.16*abs(yaw))+yaw*50,q+R[:,1]*.4],1),D,'#1d1616',3.4,t)
    r=random.Random(5);[c.drawPath(oval(*h([(r.uniform(-112,112),r.uniform(128,214)+jw*.8)],24)[0],1.2,1.8),tin('#2a1a1c',a=.55)) for _ in range(420)];macio(c,cur(h([(-120,120+jw*.4),(-84,196+jw),(0,226+jw),(84,196+jw),(120,120+jw*.4),(60,176+jw*.8),(0,186+jw),(-60,176+jw*.8)],24)),'#2c2024',.32,.2,0)
    # boca
    by=136;g=boca*34+grito*112;w=(50-boca*8+sorri*20-grito*2);u=7*medo-18*sorri+6*grito;L_=mistura(A,'#7a2c30',.45);fo=cur(h([(-w-10,by+u),(-w*.5,by-15),(0,by-10),(w*.5,by-15),(w+10,by+u),(w*.72,by+g+16),(0,by+g+22),(-w*.72,by+g+16)],50));forma(c,fo,L_,(),None,1,0,'pele',.3,.8);inn=cur(h([(-w,by+u),(-w*.5,by-4),(w*.5,by-4),(w,by+u),(w*.68,by+g+3),(0,by+g+7),(-w*.68,by+g+3)],50));forma(c,inn,'#16040a',[(cur(h([(-w*.5,by+g*.55+4),(0,by+g*.42+4),(w*.5,by+g*.55+4),(w*.4,by+g+20),(-w*.4,by+g+20)],50)),'#7a2430')],None,1,0,None,.3)
    if g>5 or medo>.5 or sorri>.3:
        c.save();c.clipPath(inn,skia.ClipOp.kIntersect,True);[forma(c,cur(h([(x-8,by-10+u*.1),(x+8,by-10+u*.1),(x+7,by+9+min(9,g*.2)),(x-7,by+9+min(9,g*.2))],50)),'#c9bb98',(),1,2,0,None,.3) for x in range(-48,49,16)];c.restore()
    forma(c,cur(h([(0,2),(13,8),(24,36),(46,62),(40,88),(16,90),(0,98),(-16,90),(-40,88),(-46,62),(-24,36),(-13,8)],66)),mistura(A,'#a4544a',.22*(1-neg)),[(cur(h([(6,-30),(60,-20),(60,100),(4,104),(20,50)],66)),S)],None,1,0,'pele',.36,.8);[c.drawPath(oval(*h([(s*22,84)],62)[0],10,6),tin(K1)) for s in(-1,1)];traco(c,h([(s_*20,-20) if False else (-15,-6),(-24,34),(-47,64),(-41,90),(-26,92)],66),K1,7);traco(c,h([(47,62),(42,88),(24,92),(0,100),(-22,93)],66),K1,6)
    if suor>0 and medo>.3 and not M.aux:
        for x,y,f in((-112,-110,0),(98,-96,.4),(-134,30,.7),(120,46,.2),(30,-150,.55)):
            uu=(t*.42+f)%1;X,Y=h([(x,y+130*uu*uu)],36)[0];traco(c,[(X,Y-34*uu),(X,Y)],mistura(Z,'#ffffff',.3),4);emite(c,lambda c,X=X,Y=Y,uu=uu:(c.drawPath(cur([(X,Y-11),(X+6,Y+3),(X,Y+9),(X-6,Y+3)]),_t('#dfeaf5',a=.55*(1-uu))),c.drawPath(oval(X-2,Y,1.8,2.4),_t('#ffffff',a=.9*(1-uu)))))
    if neg>.05:
        for i in range(9): a=i*.7+.3;P=[(math.cos(a)*158,-20+math.sin(a)*200)];[P.append((P[-1][0]*.86+9*math.sin(i*3+j*2),P[-1][1]*.88+9*math.cos(i*2+j*3))) for j in range(int(1+5*neg))];traco(c,h(P,24),'#1a0a18',9*neg)
    if gorro:
        VM,VS=mistura('#7e1a20','#26161e',neg),mistura('#2c0810','#0a060a',neg);v=9*math.sin(t*1.7);forma(c,cur([(-156+yaw*14,-120),(-148,-214),(-70,-312),(50,-346),(176+v,-300),(238+v*2,-190),(236+v*3,-70),(206+v*3,-64),(186+v*2,-150),(150,-196),(156+yaw*14,-120)]),VM,[(cur([(40,-350),(280,-330),(280,-40),(170,-120),(120,-220)]),VS)],1,4,0,'pano',.24,1.);traco(c,[(-90,-270),(-30,-230),(-60,-180)],VS,10);traco(c,[(60,-330),(110,-260),(90,-200)],VS,12)
        fofo(c,'vg',[(-160,-112),(-80,-128),(0,-132),(80,-128),(160,-112)],760,66,t,mistura('#d8d2d0','#4a4450',neg),1,1.1);R=[(222+v*3+24*math.cos(a),-46+24*math.sin(a)) for a in np.linspace(0,6.2,8)];_pc.pop('vpom',None) if False else None;c.save();c.translate(222+v*3,-46);fofo(c,'vpom',[(26*math.cos(a),26*math.sin(a)) for a in np.linspace(0,6.2,8)],300,34,t,mistura('#d8d2d0','#4a4450',neg),2,.6,90,180);c.restore()
    else: R,D=franja('vcab',cur([(-150,-60),(-140,-160),(0,-216),(140,-160),(150,-60)],False),420,60,-80,50,12,4);pelos(c,R+[yaw*8,0],D,'#2c2626',3.6,t);pelos(c,R[::3]+[yaw*8,0],D[::3],'#8a8486',2,t)
    if neg>.45:
        for s in(-1,1): q=min(1,(neg-.45)*2);k=cat([(s*96,-190),(s*(96+50*q),-190-80*q),(s*(96+150*q),-190-110*q),(s*(96+170*q),-190-210*q)],14);forma(c,pol(tubo(k,[46,38,26,5])),'#5b4a42',[(pol(tubo(k+[8,8],[20,18,10,2])),'#1d1418')],1,3,4,'osso',.34,.8)
def valdir(c,t,yaw=0.,pit=0.,boca=0.,ab=.9,ox=0.,oy=0.,medo=0.,grito=0.,neg=0.,gira=0.,resp=0.,maos=None,gorro=True,emi=0.,sorri=0.,barba=True,garras=False,pernas=None,morto=0.,tipo=('aberta','aberta'),suor=1.,obj=None):
    """busto (ou corpo todo com pernas=fase). (0,0)=olhos; sola em y=1500"""
    b=9*resp;VM,VS,VE=mistura('#8a1c22','#26161e',neg),mistura('#350a12','#0c070c',neg),'#12050a';FL=mistura('#d8d2d0','#4a4450',neg);tr=medo*2.2*(1-grito*.5);c.save();c.translate(tr*math.sin(t*43),tr*.7*math.sin(t*37))
    if pernas is not None:
        for s in(-1,1):
            up=max(0,math.sin(2*math.pi*pernas+(0 if s>0 else math.pi))) if pernas>=0 else 0;Y=1440-230*up;kx=s*(118+30*up);membro(c,[(s*110,900),(kx,1150-120*up),(s*104,Y)],[210,172,130],VM,VS,'pano',.9);forma(c,cur([(s*104-66,Y-60),(s*104+66,Y-60),(s*104+74,Y+20),(s*104+84+s*8,Y+66),(s*104-84+s*8,Y+66),(s*104-74,Y+20)]),'#1c1618',(),1,3,0,'pele',.3);c.save();c.translate(s*104,Y-64);fofo(c,'vpe',[(-66,0),(0,10),(66,0)],260,36,t,FL,5,.6);c.restore()
    forma(c,cur([(-90,190),(-196,246-b),(-296,330-b),(-336,470),(-372,660),(-398,840),(-376,980),(-250,1062),(0,1090),(250,1062),(376,980),(398,840),(372,660),(336,470),(296,330-b),(196,246-b),(90,190)]),VM,[(cur([(60,200),(420,260),(430,1080),(140,1080),(210,640)]),VS),(cur([(290,300),(430,300),(430,1080),(330,1080),(330,700)]),VE)],1,4,0,'pano',.2,1.1)
    for s in(-1,1): [traco(c,P,VS,w) for P,w in(([(s*300,420),(s*220,520),(s*250,660)],14),([(s*340,600),(s*270,720),(s*300,830)],12),([(s*160,330),(s*130,460),(s*170,560)],10))]
    fofo(c,'vf',[(0,300),(0,600),(0,1060)],620,46,t,FL,6,1.7,90,80);membro(c,[(-392,820),(-200,884),(0,900),(200,884),(392,820)],[66,76,80,76,66],'#1a1416','#050305','pele',.7);forma(c,pol([(-64,848),(64,848),(64,948),(-64,948)]),'#a8782c',(),1,3,12,'osso',.2);forma(c,pol([(-40,870),(40,870),(40,926),(-40,926)]),'#1a1416',(),1,2,8,None,.2)
    forma(c,cur([(-74,110),(74,110),(88,250),(0,300),(-88,250)]),mistura(PV_[0],'#6e6c72',max(neg*.75,morto)),[(cur([(-80,150),(90,120),(100,230),(-60,216)]),mistura(PV_[1],'#201c24',neg))],1,3,0,'pele',.24)
    fofo(c,'vgola',[(-236,262),(-120,300),(0,320),(120,300),(236,262)],900,60,t,FL,7,1.6)
    c.save();c.translate(0,210);c.rotate(gira);c.translate(0,-210);cabecaV(c,t,yaw,pit,boca,ab,ox,oy,medo,grito,neg,gorro,emi,suor,sorri,morto);c.restore()
    if barba: R=[(-120,250),(-50,300),(50,300),(120,250)];fofo(c,'vb',R,560,130,t,mistura('#cfc9c4','#4a4450',neg),8,1.1,90,16)
    if maos:
        for i,s in enumerate((-1,1)):
            if maos[i] is None: continue
            mx,my,g=maos[i];O=np.array([s*280.,392.-b]);Mn=np.array([mx,my],float);d=Mn-O;L=max(1,np.linalg.norm(d));n=np.array([-d[1],d[0]])/L;hh=math.sqrt(max(0,max(270,L*.53)**2-L*L/4));J=max([O+d/2+n*hh*z for z in(1,-1)],key=lambda p:p[1]+.55*s*p[0]);a=Mn-J;a=a/np.linalg.norm(a);forma(c,capsula(O,J,86,70),VM,[(capsula(O+[26,22],J+[26,22],60,46),VS)],1,4,0,'pano',.3,1.);forma(c,capsula(J,Mn-a*30,70,52),VM,[(capsula(J+[22,18],Mn-a*30+[18,14],46,32),VS)],1,4,0,'pano',.3,1.);[traco(c,[J+u*40+np.array([-u[1],u[0]])*46,J+u*52,J+u*40-np.array([-u[1],u[0]])*46],VS,10) for u in((O-J)/max(1,np.linalg.norm(O-J)),a)];p=Mn-a*36;q=np.array([-a[1],a[0]])*52;c.save();c.translate(*p);c.rotate(math.degrees(math.atan2(a[1],a[0]))-90);fofo(c,'vpu',[(-50,0),(0,8),(50,0)],240,34,t,FL,9,.8,90,70);c.restore();sk=mix4(PV_,('#6e6c72','#34303a','#141018','#94929a'),neg*.75);garras and garra(c,Mn[0],Mn[1],g if g is not None else math.degrees(math.atan2(a[0],-a[1])),.95,.8,t,'#3a3036','#141016',esp=-s);garras or palco._mao0(c,Mn[0],Mn[1],g if g is not None else math.degrees(math.atan2(a[0],-a[1])),tipo[i],(sk[0],sk[1],'#1d0e14'),.95,t,obj if i else None,s,mistura('#d8a894','#3a2a30',neg))
    c.restore()
palco._mao0=palco.mao
