"""elenco.py — gente de branco, o vendedor e a Virada (demônio do ano novo)"""
from seres import *
from seres import _r,_t
from motor import noi
_P=(('#c08660','#7a4636','#40202a','#dca47c'),('#6e4430','#40241f','#22121a','#8c5a40'),('#e0ae8a','#9a6450','#54303a','#f2cba8'),('#94603f','#573227','#2c1720','#b47a54'),('#9aa79c','#4f6066','#26323c','#c2cfc0'))
# pele, cabelo, estilo, roupa, bigode, largura
EST=[(0,'#1c1418',0,'#cfcbd0',1,.94),(1,'#120d12',3,'#d2d2da',0,1.),(2,'#5a2e1c',2,'#d8d2d0',0,.92),(3,'#17100f',1,'#c8ccd8',2,1.04),(1,'#0e0a10',2,'#d6d0cc',0,.93),(2,'#8a8688',1,'#cacad2',1,1.),(0,'#2a1812',3,'#d6d4d2',0,.96),(3,'#120c0e',4,'#ced0d8',0,.95),(3,'#241c20',1,'#3b62a8',0,1.03),(4,'#b9b4b4',1,'#4a5a78',2,.95),(0,'#2a1a18',5,'#b8392f',3,.98),(0,'#8f8a92',4,'#7a5a98',0,.93),(0,'#2a1a18',5,'#2f8a72',0,.96),(3,'#1a1014',6,'#e0982c',0,.95),(3,'#1a1014',7,'#2f9a94',0,.91),(3,'#2c1a1c',2,'#b04a72',0,.93),(3,'#4a4044',1,'#a88a5e',2,.96),(3,'#140c10',7,'#c85a34',0,.93),(0,'#1c1614',1,'#d8382e',2,1.03),(1,'#120d12',7,'#3aa0c8',0,.95),(3,'#7c7880',1,'#3a68a0',1,1.03)]
def cabecaG(c,t,k,yaw=0.,pit=0.,boca=0.,ab=.9,ox=0.,oy=0.,medo=0.,grito=0.,sorri=0.,suor=0.,emi=0.,refl=None,luaolho=0.):
    pl,cb,est,ro,big,lg=EST[k];A,S,E,Z=_P[pl];mul=est in(2,4);h=lambda P,d=30:[(x*lg,y) for x,y in vira(P,yaw,pit,d)];jw=boca*28+grito*86;K1='#150a10';CS=mistura(cb,'#000000',.55);CZ=mistura(cb,'#9aa4d0',.28);v=11*math.sin(t*2.3)+4*math.sin(t*5.1)
    if est==2: forma(c,cur([(0,-262),(150,-214),(206,-60),(214+v,120),(236+v*2,330),(150+v,372),(0,300),(-150+v,372),(-236+v*2,330),(-214+v,120),(-206,-60),(-150,-214)]),CS,(),1,4,0)
    if est==3:
        o=skia.OpBuilder();[o.add(oval(yaw*8+math.cos(a)*(150+8*math.sin(i*5)),-96+math.sin(a)*(140+8*math.cos(i*7)),72,70),skia.PathOp.kUnion_PathOp) for i,a in enumerate(np.linspace(0,6.283,15)[:-1])];o.add(oval(0,-90,160,150),skia.PathOp.kUnion_PathOp);forma(c,o.resolve(),cb,[(oval(110,-20,200,220),CS)],1,4,0)
    if est==4: forma(c,oval(-yaw*10,-268+v*.3,76,66),cb,[(oval(40,-240,70,70),CS)],1,4,0)
    for s in(-1,1): c.save();c.translate((s*150-yaw*20)*lg,8-pit*10);c.scale(max(.25,1-.6*max(0,yaw*s)),1);forma(c,cur([(-s*8,-44),(s*24,-54),(s*42,-20),(s*30,24),(s*8,46),(-s*8,36)]),A,[(cur([(s*8,-30),(s*28,-28),(s*24,10),(s*8,24)]),S)],1,3,0);mul and forma(c,oval(s*14,58,11,14),'#e8b84a',(),1,2,0);c.restore()
    ck=8 if mul else 0
    forma(c,cur(h(lados([(0,-214),(88,-196),(144,-120),(154,-20),(146-ck,74),(112-ck*2,156+jw*.55),(60-ck,216+jw),(0,238+jw)]),14)),A,[(cur(h([(40,-220),(190,-190),(200,200),(60,260+jw),(108,120),(86,-20)],20)),S),(cur(h([(120,-160),(200,-140),(200,180),(100,230+jw),(140,40)],14)),E)],1,4,0)
    if not mul:
        for i in range(2+(medo>.3)): traco(c,h([(-74,-118+i*24-medo*10),(-20,-130+i*24-medo*13),(28,-128+i*24-medo*13),(76,-116+i*24-medo*10)],38),mistura(S,A,.25),6)
    for s in(-1,1): macio(c,cur(h([(s*52,34),(s*104,24),(s*130,62),(s*100,112+jw*.3),(s*62,94)],36)),mistura(A,Z,.55),.6);traco(c,h([(s*42,74),(s*70,112+jw*.2),(s*74,160+jw*.6)],48),S,7 if mul else 9)
    e=1+.38*medo+.3*grito;ir=('#5a3418','#4a6a5a','#3a6a8a','#6a4a22')[k%4] if k!=13 else '#2f9a55'
    for s in(-1,1):
        x,y=h([(s*66,-16)],44)[0];olhoV(c,x,y,(38 if mul else 35)*(1-.25*max(0,yaw*s)),24,max(.03,ab),ox,oy,mistura(ir,'#ffd890',luaolho),A,mistura(S,A,.45),e,emi)
        if refl and ab>.3:
            def rf(c,x=x,y=y):
                c.save();c.clipPath(oval(x+ox*15,y+oy*9,19*e**.4,20*e**.4),skia.ClipOp.kIntersect,True)
                for co,a,dx,dy,w,h_ in refl: X=x+ox*9+dx;Y=y+oy*5+dy;_r(c,X,Y,30,co,.55*a);c.drawPath(pol([(X-w,Y-h_),(X+w,Y-h_*.8),(X+w,Y+h_),(X-w,Y+h_*.8)]),_t(mistura(co,'#ffffff',.55),a=a))
                c.restore()
            emite(c,rf,(x-90,y-90,x+90,y+90))
        if luaolho>.05: emite(c,lambda c,x=x,y=y:(_r(c,x+ox*15,y+oy*8,60,'#ffe0a0',.7*luaolho),c.drawPath(oval(x+ox*15,y+oy*8,13,13),_t('#fff2cc',a=luaolho)),c.drawPath(oval(x+ox*15,y+oy*8,2.5,12),_t('#05030a',a=luaolho))))
        yy=-68-22*medo-12*grito-8*sorri;q=h([(s*24,yy+16-28*medo),(s*62,yy-8),(s*114,yy+10+10*medo)],50);forma(c,pol(tubo(cat(q,9),[12,16,5] if mul else [22,30,9])),mistura(cb,'#000000',.2),(),None,1,4)
        if mul: traco(c,[(x-s*30,y-14*ab),(x+s*30,y-20*ab),(x+s*50,y-26*ab)],'#0c060c',7)
    if big: r=random.Random(5);[c.drawPath(oval(*h([(r.uniform(-104,104),r.uniform(140,212)+jw*.8)],24)[0],1.4,1.9),tin(CS,a=.55)) for _ in range(170)]
    by=138;g=boca*34+grito*112;w=(48-boca*8+sorri*24-grito*2)*(.86 if mul else 1);u=8*medo-20*sorri+6*grito;L_='#b03a48' if mul else mistura(A,'#7a2c30',.45);forma(c,cur(h([(-w-10,by+u),(-w*.5,by-15),(0,by-9),(w*.5,by-15),(w+10,by+u),(w*.72,by+g+16),(0,by+g+22),(-w*.72,by+g+16)],50)),L_,(),1,2,0);g=g+(12*sorri if boca<.4 else 0);inn=cur(h([(-w,by+u),(-w*.5,by-4),(w*.5,by-4),(w,by+u),(w*.68,by+g+3),(0,by+g+7),(-w*.68,by+g+3)],50));forma(c,inn,'#16040a',[(cur(h([(-w*.5,by+g*.55+4),(0,by+g*.42+4),(w*.5,by+g*.55+4),(w*.4,by+g+20),(-w*.4,by+g+20)],50)),'#8a2834')],None,1,0)
    if g>5 or medo>.5 or sorri>.3:
        c.save();c.clipPath(inn,skia.ClipOp.kIntersect,True);[forma(c,cur(h([(x-8,by-14+u*.4),(x+8,by-14+u*.4),(x+7,by+7+min(9,g*.2)),(x-7,by+7+min(9,g*.2))],50)),'#f0e6d0',(),1,2,0) for x in range(-64,65,16)];c.restore()
    n=.74 if mul else 1.;forma(c,cur(h([(x*n,2+(y-2)*(.92 if mul else 1)) for x,y in((0,2),(13,8),(24,36),(46,62),(40,88),(16,90),(0,98),(-16,90),(-40,88),(-46,62),(-24,36),(-13,8))],66)),mistura(A,'#a4544a',.16),[(cur(h([(6,-30),(60,-20),(60,100),(4,104),(20,50)],66)),S)],None,1,0);[c.drawPath(oval(*h([(s*20*n,84)],62)[0],9*n,6),tin(K1)) for s in(-1,1)];traco(c,h([(-13*n,-6),(-22*n,34),(-45*n,64),(-40*n,90),(-25*n,92)],66),K1,6);traco(c,h([(45*n,62),(41*n,88),(23*n,92),(0,100),(-21*n,93)],66),K1,6)
    if big in(1,2): b=big>1;m=[(0,100),(34,104),(70,122+u*.6),(92,150+u-26*sorri),(84,166+u-20*sorri),(50,136+u*.5),(0,126)];forma(c,cur(h(m+[(-x,y) for x,y in m[-2:0:-1]],58)),cb,[(cur(h([(10,130),(90,150),(80,180),(10,150)],58)),CS)],1,3,0);b and forma(c,cur(h([(-34,176+jw+g*.3),(34,176+jw+g*.3),(46+34*(k==9),240+jw+60*(k==9)),(0,292+jw+120*(k==9)+0.),(-46-34*(k==9),240+jw+60*(k==9))],40)),cb,(),1,3,0)
    if k==9 and not M.aux: [traco(c,h([(x*.7,205+jw+g*.3),(x,300+jw),(x*.55+v*.3,370+jw)],40),('#6e6a70','#e6e2e0')[i%2],7) for i,x in enumerate((-52,-28,-6,18,42))]
    if est==0:   # penteado para trás, com fios brancos nas têmporas
        forma(c,cur([(-158*lg+yaw*12,-30),(-170*lg+yaw*10,-130),(-120,-236+v*.4),(-20,-276+v*.5),(96,-256+v*.4),(166*lg+yaw*10,-150),(160*lg+yaw*12,-30),(136*lg+yaw*18,-84),(104*lg+yaw*24,-160),(20+yaw*26,-172),(-60+yaw*26,-150),(-126*lg+yaw*18,-96)]),cb,[(cur([(40,-290),(190,-260),(190,-20),(130,-40),(110,-180)]),CS)],1,4,0);[traco(c,[(-100+i*52,-128-26*math.sin(i*.8+.6)),(-92+i*50,-196),(-50+i*40,-246)],CZ,6) for i in range(4)];[traco(c,[(s*(150*lg)+yaw*12,-46-j*16),(s*(158*lg)+yaw*11,-92-j*16)],'#a8a4b0',5) for s in(-1,1) for j in range(3)]
        medo>.4 and [traco(c,[(x,-150),(x+10+v,-104),(x+26+v*1.5,-84)],cb,8) for x in(-40,-14)]
    if est==6:   # cachos volumosos
        r=random.Random(9);T_=[(-160*lg+yaw*12,-20),(-196+yaw*10,-90),(-190+yaw*9,-170),(-150+yaw*8,-236),(-92+yaw*8,-276),(-20+yaw*8,-300),(56+yaw*8,-292),(124+yaw*8,-256),(176+yaw*9,-192),(194+yaw*10,-104),(160*lg+yaw*12,-20),(140*lg+yaw*18,-84),(108+yaw*22,-134),(62+yaw*25,-120),(18+yaw*26,-148),(-30+yaw*26,-122),(-78+yaw*25,-146),(-118*lg+yaw*20,-104),(-140*lg+yaw*18,-76)]
        forma(c,cur(T_),cb,[(cur([(40,-320),(230,-280),(230,-10),(140,-40),(130,-130),(70,-150)]),CS)],1,4,0)
        if not M.aux:
            for i in range(26): a=r.uniform(-165,165);y=-262+abs(a)**1.6*.045+r.uniform(0,96);e=r.uniform(17,26);p=[(a+yaw*14+e*math.cos(j*.95+i)*(1-j*.10),y+v*.25+e*.8*math.sin(j*.95+i)*(1-j*.10)) for j in range(6)];traco(c,p,CZ if i%3 else CS,5)
    if est==7:   # curto, topete para cima
        T_=[(-154*lg+yaw*12,-10),(-160*lg+yaw*10,-120),(-128+yaw*8,-206),(-70+yaw*8,-240+v*.3),(-10+yaw*8,-276+v*.5),(30+yaw*8,-250+v*.4),(86+yaw*8,-270+v*.5),(118+yaw*8,-216),(158*lg+yaw*10,-124),(154*lg+yaw*12,-10),(138*lg+yaw*18,-96),(104+yaw*22,-150),(40+yaw*26,-166),(-30+yaw*26,-160),(-98*lg+yaw*20,-146),(-136*lg+yaw*18,-92)]
        forma(c,cur(T_),cb,[(cur([(40,-300),(200,-270),(200,-10),(140,-30),(124,-140),(60,-166)]),CS)],1,4,0);[traco(c,[(x+yaw*20,-164),(x*1.05+yaw*12,-208),(x*1.1+8+yaw*8,-246+abs(x)*.2+v*.4)],CZ,6) for x in(-70,-34,4,44,80)]
    if est==5:   # cabelo ondulado, mechas para o lado
        T_=[(-156*lg+yaw*12,-22),(-176*lg+yaw*10,-110),(-150+yaw*8,-206),(-96+yaw*8,-262+v*.3),(-14+yaw*8,-292+v*.4),(74+yaw*8,-280+v*.4),(142+yaw*8,-226+v*.3),(178*lg+yaw*10,-120),(158*lg+yaw*12,-22),(138*lg+yaw*18,-92),(112+yaw*22,-128),(66+yaw*26,-150),(30+yaw*26,-122),(-16+yaw*26,-158),(-62+yaw*26,-118),(-108*lg+yaw*20,-124),(-138*lg+yaw*18,-84)]
        forma(c,cur(T_),cb,[(cur([(40,-310),(210,-280),(200,-10),(140,-40),(120,-140),(60,-150)]),CS)],1,4,0);[traco(c,[(x+yaw*20,-140-abs(x)*.05),(x*1.1-18+yaw*14,-200),(x*.9+20+yaw*10,-256+abs(x)*.25+v*.4)],CZ,7) for x in(-104,-58,-8,44,92)]
        if big==3:   # barba curta e cheia
            jb=jw;forma(c,cur(h([(-140,30),(-146,90),(-112,166+jb*.55),(-60,226+jb),(0,248+jb),(60,226+jb),(112,166+jb*.55),(146,90),(140,30),(122,96),(86,122),(60,176+jb*.75),(0,192+jb*.9),(-60,176+jb*.75),(-86,122),(-122,96)],16)),cb,[(cur(h([(30,190),(160,40),(170,200),(40,270+jb)],16)),CS)],1,3,0);q_=u-14*sorri;forma(c,cur(h([(0,104),(32,104),(66,124+q_*.5),(80,150+q_),(50,134+q_*.5),(0,124),(-50,134+q_*.5),(-80,150+q_),(-66,124+q_*.5),(-32,104)],58)),cb,(),1,2,0)
    if est in(1,4): forma(c,cur([(-154*lg+yaw*12,-40),(-164*lg+yaw*10,-130),(-110,-218),(0,-240),(110,-218),(164*lg+yaw*10,-130),(154*lg+yaw*12,-40),(132*lg+yaw*18,-110),(70+yaw*24,-152),(0+yaw*26,-140),(-70+yaw*24,-152),(-132*lg+yaw*18,-110)]),cb,[(cur([(50,-250),(190,-230),(190,-20),(120,-90)]),CS)],1,4,0)
    if est==2: forma(c,cur([(-20+yaw*24,-196),(-70+yaw*24,-150),(-126+yaw*20,-60),(-150+yaw*14,60),(-196+v,190),(-206+v,20),(-184,-130),(-110,-232),(0,-262),(110,-232),(184,-130),(206+v,20),(196+v,190),(150+yaw*14,60),(128+yaw*20,-60),(80+yaw*24,-150)]),cb,[(cur([(60,-270),(230,-200),(230,220),(160,200),(150,-60)]),CS)],1,4,0);[traco(c,[(s*150+yaw*10,-130),(s*176,0),(s*180+v,120)],CZ,6) for s in(-1,1)]
    if est==3: forma(c,cur([(-150*lg+yaw*14,-60),(-120+yaw*18,-150),(-50+yaw*22,-176),(20+yaw*24,-164),(80+yaw*22,-178),(130+yaw*18,-146),(150*lg+yaw*14,-60),(170,-170),(60,-260),(-60,-260),(-170,-170)]),cb,(),None,1,0)
    if suor>0 and not M.aux:
        for x,y,f in((-112,-100,0),(98,-90,.4),(-130,30,.7),(118,46,.2)): uu=(t*.42+f)%1;X,Y=h([(x,y+130*uu*uu)],36)[0];traco(c,[(X,Y-34*uu),(X,Y)],mistura(Z,'#ffffff',.3),4);emite(c,lambda c,X=X,Y=Y,uu=uu:(c.drawPath(cur([(X,Y-13),(X+7,Y+3),(X,Y+10),(X-7,Y+3)]),_t('#dfeaf5',a=.7*(1-uu))),c.drawPath(oval(X-2,Y,2,2.6),_t('#ffffff',a=.9*(1-uu)))),(X-8,Y-14,X+8,Y+12))
def pessoa(c,t,k=0,yaw=0.,pit=0.,boca=0.,ab=.9,ox=0.,oy=0.,medo=0.,grito=0.,sorri=0.,gira=0.,resp=0.,maos=None,tipo=('aberta','aberta'),pernas=None,suor=0.,emi=0.,refl=None,obj=None,luaolho=0.,treme=1.):
    """(0,0) = olhos; sola em y=1500; pernas=-1 parado, >=0 fase do passo"""
    pl,cb,est,ro,big,lg=EST[k];A,S,E,Z=_P[pl];mul=est in(2,4);b=13*resp;RS=mistura(ro,'#4a5490',.62);RE=mistura(ro,'#242a5a',.8);tr=medo*2.2*treme;c.save();c.translate(tr*math.sin(t*43),tr*.7*math.sin(t*37));c.translate(0,1500);
    an=pernas is not None and pernas>0;fp=6.283*(pernas if an else 0);Bq=lambda t:2.6*noi(t*.75,k*7+3)+1.1*noi(t*1.9,k*5+1);bq=Bq(t)+(3.2*math.sin(fp) if an else 0);ve=(abs(math.cos(fp)) if an else .5+.5*noi(t*1.1,k+20));c.translate(26*noi(t*.6,k*3+9)+(22*math.sin(fp) if an else 0),0);c.rotate(bq);c.scale(1+.016*(1-ve),1-.022*(1-ve));c.translate(0,-1500);CA=ro if mul or k%3 else '#cfc4b0'
    if pernas is not None:
        for s in(-1,1):
            f=2*math.pi*pernas+(0 if s>0 else math.pi);up=max(0,math.sin(f)) if pernas>=0 else 0;Y=1440-250*up;kx=s*(84+26*up);membro(c,[(s*78,860),(kx,1140-130*up),(s*80,Y)],[180,136,104],CA,mistura(CA,'#3a4078',.62),'pano',.9);forma(c,cur([(s*80-46,Y-26),(s*80+46,Y-26),(s*80+58,Y+36),(s*80+52+s*10,Y+66),(s*80-52+s*10,Y+66),(s*80-58,Y+36)]),A if mul else '#3a2620',(),1,3,0)
    L_=250 if mul else 282;C_=190 if mul else 236
    if mul: P=[(-70,196),(-150,232-b),(-L_+14,300-b),(-246,440),(-206,640),(-250,800),(-330,1080),(0,1130),(330,1080),(250,800),(206,640),(246,440),(L_-14,300-b),(150,232-b),(70,196)]
    else: P=[(-80,190),(-180,240-b),(-L_,312-b),(-292,480),(-262,700),(-262,930),(0,964),(262,930),(262,700),(292,480),(L_,312-b),(180,240-b),(80,190)]
    forma(c,cur(P),ro,[(cur([(60,190),(400,250),(400,1150),(120,1150),(170,640)]),RS),(cur([(L_-40,300),(400,300),(400,1150),(290,1150),(230,700)]),RE)],1,4,0);[traco(c,Q_,RS,10) for Q_ in([(-L_+70,430),(-150,540),(-170,660)],[(-190,760),(-120,820),(-90,900)],[(-L_+40,560),(-200,640),(-190,720)])]
    if not mul: traco(c,[(6,350),(10,600),(0,950)],RS,7);[forma(c,oval(-12,y,9,9),RE,(),None,1,0) for y in(470,610,750,880)]
    forma(c,cur([(-66,110),(66,110),(80,230),(46,300),(0,356 if not mul else 300),(-46,300),(-80,230)]),A,[(cur([(-80,150),(90,120),(100,360),(20,360),(-50,216)]),S)],1,3,0)
    if not mul: [forma(c,cur([(s*66,206),(s*116,232),(s*96,330),(s*30,372),(s*34,300)]),ro,[(cur([(s*60,260),(s*110,300),(s*30,390)]),RS)],1,3,0) for s in(-1,1)]
    if k==0: g=cat([(-70,226),(-34,300),(0,322),(34,300),(70,226)],15);forma(c,pol(tubo(g,[9,11,9])),'#e8b030',(),1,3,3);emite(c,lambda c:_r(c,0,322,46,'#ffe090',.5+.3*math.sin(t*3)),(-46,276,46,368))
    if k in(8,9):
        for s in(-1,1): forma(c,pol([(s*150-62,430),(s*150+62,430),(s*150+62,560),(s*150-62,560)]),mistura(ro,'#0a1030',.16),[(pol([(s*150-62,430),(s*150+62,430),(s*150+62,462),(s*150-62,462)]),mistura(ro,'#0a1030',.42))],1,3,6)
        forma(c,pol([(112,452),(192,452),(192,512),(112,512)]),'#e6e2d2',[(pol([(112,452),(192,452),(192,470),(112,470)]),'#b02a2a')],1,2,3);forma(c,pol([(-285,890),(285,890),(285,948),(-285,948)]),'#2a1a18',(),1,3,3);forma(c,pol([(-44,884),(44,884),(44,954),(-44,954)]),'#d0a040',(),1,3,4);w=10*math.sin(t*3.1);[traco(c,[(-190,940),(-196+i*9+w,1000),(-206+i*16+w*1.6,1046+i%2*14)],('#d8b860','#a8b0c0')[i%2],9) for i in range(4)]
    c.save();c.translate(0,210);c.rotate(gira-.75*bq-2.4*(Bq(t)-Bq(t-.16)));c.translate(6*noi(t*1.3,k+40),-210+7*noi(t*1.7,k+50));cabecaG(c,t,k,yaw+.10*noi(t*1.1,k+60),pit+.06*noi(t*.9,k+70),boca,ab,ox,oy,medo,grito,sorri,suor,emi,refl,luaolho);c.restore()
    if maos:
        for i,s in enumerate((-1,1)):
            if maos[i] is None: continue
            mx,my,g=maos[i];mx+=15*noi(t*1.5,k*2+i+80);my+=17*noi(t*1.8,k*2+i+90);g=g+5*noi(t*2.,i+k+99) if g is not None else g;O=np.array([s*(L_-34.),376.-b]);Mn=np.array([mx,my],float);d=Mn-O;L=max(1,np.linalg.norm(d));n=np.array([-d[1],d[0]])/L;hh=math.sqrt(max(0,max(262,L*.53)**2-L*L/4));J=max([O+d/2+n*hh*z for z in(1,-1)],key=lambda p:p[1]+.55*s*p[0]);a=Mn-J;a=a/np.linalg.norm(a);co,cs=(A,S) if mul else (ro,RS)
            corpo_=__import__('corpo');gg=math.radians(g or 0);dm=a*.45+np.array([math.sin(gg),-math.cos(gg)])*.55;corpo_.mao(c,Mn,dm/np.linalg.norm(dm),1.,A,S,s,0.,1.);k_,p_=corpo_.tubos([J-a*30,(J+Mn)/2,Mn+a*6],[46,43,30]);forma(c,p_,A,[(pol(tubo(k_+np.array([16,5]),[26]*len(k_))),S)],1,4,2);k_,p_=corpo_.tubos([O,(O+J)/2,J,J+a*44],[66,60,56,58]);forma(c,corpo_.une(p_,oval(O[0],O[1]+4,54,50)),ro,[(pol(tubo(k_+np.array([30,6]),[42]*len(k_))),RS)],1,4,3)
    c.restore()
# ---------- a Virada
def ponteiro(p0,p1,w):
    """ponteiro de relógio: haste, bojo e ponta"""
    p0,p1=np.array(p0,float),np.array(p1,float);d=p1-p0;n=np.array([-d[1],d[0]])/max(1,np.linalg.norm(d));f=lambda u,k:p0+d*u+n*w*k
    return pol([f(0,.34),f(.45,.26),f(.62,1.),f(.74,.34),f(1,0),f(.74,-.34),f(.62,-1.),f(.45,-.26),f(0,-.34)])
_rp=random.Random(21);PAG=[(_rp.uniform(-1,1),_rp.uniform(0,1),_rp.uniform(-28,28),_rp.uniform(.7,1.3),_rp.uniform(0,6)) for _ in range(64)]
def pagina(c,x,y,g,e,t,f,cor='#8a7a62'):
    c.save();c.translate(x,y);c.rotate(g+7*math.sin(t*2.6+f));c.scale(e,e);forma(c,pol([(-70,-10),(74,0),(78,120),(40,142),(26,116),(-8,156),(-34,128),(-66,140)]),cor,[(pol([(-80,84),(-30,70),(20,92),(90,60),(90,170),(-80,170)]),'#1c1016')],1,3,3)
    if not M.aux: [c.drawRect(skia.Rect.MakeXYWH(-54+i*27,18+j*22,17,13),tin('#4a3a38',a=.75)) for i in range(4) for j in range(3)]
    c.restore()
def lua_olho(c,t,ab=1.,iris=1.,px=0.,py=0.,fen=.3,R=200,brilho=1.,palp=True):
    """a lua que é um olho: ab = pálpebras, iris 0..1 = quanto da lua já virou olho"""
    forma(c,oval(0,0,R,R),'#1c1810',(),1,5,0)
    def f(c):
        _r(c,0,0,R*4.2,'#8a9aff' if iris<.5 else '#ffc060',.42*brilho*ab);c.save();o=oval(0,0,R,R);c.clipPath(o,skia.ClipOp.kIntersect,True);c.drawPath(o,_t(mistura('#f4f0dc','#ffe6a0',iris)));c.drawPath(oval(R*.34,R*.30,R*1.02,R*1.02),_t('#ffffff',a=0.));[c.drawPath(oval(x*R,y*R,r*R,r*R*.92),_t(mistura('#cfc8b4','#d8a860',iris),a=.8)) for x,y,r in((-.5,-.3,.20),(.42,-.52,.14),(-.2,.55,.17),(.58,.28,.21),(-.7,.3,.11),(.05,-.72,.09))]
        if iris>.02:
            X,Y=px*R*.34,py*R*.34;r=R*.62*iris;[c.drawPath(cur([(math.cos(a)*R,math.sin(a)*R),(math.cos(a+.1)*R*.86,math.sin(a+.1)*R*.86),(math.cos(a-.05)*R*.74,math.sin(a-.05)*R*.74)],False),_t('#c02018',R*.018,a=.8*iris)) for a in np.arange(0,6.28,.42)];c.drawPath(oval(X,Y,r,r),_t('#2a0c08'));c.drawPath(oval(X,Y,r*.94,r*.94),_t('#ff8a1c'));c.drawPath(oval(X,Y,r*.70,r*.70),_t('#ffb83c'))
            for i in range(12): a=i*math.pi/6;c.drawPath(pol([(X+math.cos(a)*r*.72,Y+math.sin(a)*r*.72),(X+math.cos(a)*r*.90,Y+math.sin(a)*r*.90)],False),_t('#2a0c08',r*(.07 if i%3==0 else .035)))
            c.drawPath(cur([(X,Y-r*.86),(X+r*fen,Y),(X,Y+r*.86),(X-r*fen,Y)]),_t('#050208'));c.drawPath(oval(X-r*.4,Y-r*.42,r*.13,r*.16),_t('#ffffff'))
        if ab<.99 and palp:
            for s in(-1,1): h=R*(1-ab)*1.02;c.drawPath(cur([(-R*1.1,s*R*1.3),(-R*1.1,s*(R-h)*.7),(0,s*(R-h)*1.),(R*1.1,s*(R-h)*.7),(R*1.1,s*R*1.3)]),_t('#1a1226'));c.drawPath(cur([(-R*1.05,s*(R-h)*.7),(0,s*(R-h)),(R*1.05,s*(R-h)*.7)],False),_t('#4a3a5e',R*.03))
        c.restore()
    if not M.aux and brilho>0: P=c.getTotalMatrix().mapXY(0,0);P2=c.getTotalMatrix().mapXY(R,0);M.sol=(P.x(),P.y(),(.55 if iris<.5 else 1.)*brilho*ab,math.hypot(P2.x()-P.x(),P2.y()-P.y()))
    emite(c,f,(-R*4.2,-R*4.2,R*4.2,R*4.2))
CV,CVS,CVE,CVZ='#33283f','#191022','#0a0612','#5c4e74'
def virada(c,t,ab=1.,px=0.,py=0.,fen=.17,boca=.2,gira=0.,maos=None,iris=1.,brilho=1.,corpo=True,yaw=0.,brasa=1.,sil=0.,engole=None):
    """(0,0) = centro do olho (raio 200)."""
    r=math.sin(t*1.7);mc=lambda k:mistura(k,'#05030a',sil);A,S,E,Z=[mc(k) for k in(CV,CVS,CVE,CVZ)];J=boca*470;co=mc('#d0b476');c.save();OS=mc('#6e6280')
    if corpo:
        for s in(-1,1): membro(c,[(s*200,1130),(s*620,980+14*r),(s*930,1180),(s*1010,1600)],[190,230,190,150],A,S)
        forma(c,cur([(-90,700),(-120,1000),(-420,1040+14*r),(-700,1130),(-560,1500),(-430,2000),(-300,2500),(-420,3600),(420,3600),(300,2500),(430,2000),(560,1500),(700,1130),(420,1040+14*r),(120,1000),(90,700)]),A,[(cur([(60,700),(800,1000),(800,3600),(200,3600),(170,2100),(260,1500)]),S)],1,6,0)
        for s in(-1,1):
            for i in range(6): y=1290+i*185;w=1-i*.10;forma(c,pol(tubo(cat([(s*46,y),(s*300*w,y-70),(s*480*w,y+60),(s*430*w,y+150)],11),[34,40,30,8])),OS,[(pol(tubo(cat([(s*46,y+22),(s*300*w,y-46),(s*480*w,y+84)],9),[16,18,10])),S)],1,4,0)
        forma(c,pol(tubo(cat([(0,960),(0,2400)],9),[70,54])),OS,(),1,4,4);[traco(c,[(-30,1080+i*120),(30,1080+i*120)],E,14) for i in range(11)]
        for x,y,g,e,f in sorted(PAG,key=lambda p:p[1]):
            if y<.30 or abs(x)>.62: pagina(c,x*(690-420*y),1010+y*1500,g,e*1.25,t,f,mc(('#5e5248','#463a40','#75654e')[int(f)%3]))
    c.translate(0,620);c.rotate(gira);c.translate(yaw*60,-620);R0,D0=franja('vcb0',cur([(-330,120),(-350,-160),(-190,-360),(0,-390),(190,-360),(350,-160),(330,120)],False),260,640,90,16,16,3);pelos(c,R0,D0,mc('#0a0710'),19,t,.04)
    for a,b,w,g in(((-200,-250),(-640,-800),92,-3),((200,-250),(480,-1300),78,2)): c.save();c.rotate(g*r);p=ponteiro(a,b,w);forma(c,p,co,[(pol([(a[0]+30,a[1]),(b[0]+24,b[1]),(b[0]+200,b[1]),(a[0]+230,a[1])]),mc('#5a3c20'))],1,7,3);[traco(c,[(a[0]+(b[0]-a[0])*u-24,a[1]+(b[1]-a[1])*u),(a[0]+(b[0]-a[0])*u+26,a[1]+(b[1]-a[1])*u+16)],E,9) for u in(.1,.2,.3,.42)];c.restore()
    # crânio: testa larga, face funda, queixo comprido
    K=[(0,-400),(130,-372),(290,-300),(352,-120),(338,60),(372,210),(330,330),(262,430+J*.35),(222,640+J*.8),(120,900+J),(0,970+J)]
    forma(c,pol(lados(K)),A,[(pol([(70,-420),(460,-420),(460,980+J),(40,990+J),(150,760+J),(200,420)]),S),(pol([(240,-330),(460,-330),(460,900+J),(170,900+J),(280,420),(290,150)]),E)],1,8,26)
    for s in(-1,1):
        forma(c,pol([(s*300,170),(s*352,250),(s*250,420),(s*216,330)]),E,(),None,1,14);forma(c,pol([(s*346,120),(s*400,196),(s*300,262),(s*214,300),(s*270,220)]),Z,[(pol([(s*400,190),(s*300,270),(s*200,320),(s*300,232)]),S)],1,5,8)
        for i in range(3): traco(c,[(s*(70+i*70),-330+i*20),(s*(90+i*66),-290+i*22),(s*(66+i*76),-262+i*26)],E,12)
    for i,(x,l) in enumerate(((-150,330),(-84,470),(40,300),(128,420),(176,260))): traco(c,[(x,180),(x*1.06+6*math.sin(t+i),180+l*.5),(x*1.0,180+l*(.8+.2*math.sin(t*.7+i)))],mc('#08040c'),20-i*2)
    forma(c,pol(lados([(0,-262),(150,-246),(262,-120),(258,60),(190,196),(60,250),(0,238)])),mc('#07040c'),(),1,6,30);lua_olho(c,t,ab,iris,px,py,fen,200,brilho)
    forma(c,pol([(-330,-150),(-230,-262),(-60,-196),(0,-150),(60,-196),(230,-262),(330,-150),(210,-196),(80,-140),(0,-84),(-80,-140),(-210,-196)]),A,[(pol([(-330,-140),(-210,-190),(-80,-134),(0,-78),(80,-134),(210,-190),(330,-140),(200,-212),(70,-164),(0,-110),(-70,-164),(-200,-212)]),Z)],1,6,5)
    for s in(-1,1): forma(c,pol([(s*8,286),(s*40,330),(s*30,372),(s*6,350)]),mc('#050208'),(),None,1,6)
    # boca rasgada até as orelhas, dentes de ponteiro
    bp=pol(lados([(0,430),(130,410),(230,360),(330,250),(300,420+J*.3),(228,620+J*.75),(120,790+J),(0,830+J)]));forma(c,bp,mc('#4a0c18'),[(pol(lados([(0,520),(150,480),(190,560+J*.5),(100,740+J),(0,770+J)])),mc('#080104'))],1,8,10)
    if brasa>0: emite(c,lambda c:(c.save(),c.clipPath(bp,skia.ClipOp.kIntersect,True),_r(c,0,790+J,380,'#ff4a12',.8*brasa*(.3+boca)*(.85+.15*math.sin(t*13))),c.restore()))
    if engole: engole(c,640+J*.4)
    for i in range(15): u=(i-7)/7.;x=u*292;y=404-120*u*u*abs(u);l=(130+80*abs(math.sin(i*2.1+.5)))*(1-.45*abs(u))+J*.16;tq=(math.floor(t*4+i*.7)%3-1)*2.5;c.save();c.translate(x,y);c.rotate(tq-u*12);forma(c,ponteiro((0,-14),(0,l),17+4*(i%2)),co,[(pol([(3,-20),(40,-20),(40,l),(3,l)]),mc('#7a5c34'))],1,4,2);c.restore()
    for i in range(12): u=(i-5.5)/5.6;x=u*(226+J*.04);y=822+J-(200+J*.45)*u*u;l=(120+70*abs(math.cos(i*1.7)))*(1-.4*abs(u))+J*.13;tq=(math.floor(t*4+i*.9)%3-1)*2.5;c.save();c.translate(x,y);c.rotate(tq+u*14);forma(c,ponteiro((0,14),(0,-l),17),mistura(co,mc('#6a4a24'),.35),(),1,4,2);c.restore()
    for i in range(5): x=-170+i*82;l=90+70*math.sin(t*.9+i*2);y=812+J-.004*x*x;traco(c,[(x,y),(x+5,y+l)],mc('#0a040c'),13)
    c.restore();R1,D1=franja('vcb1',cur([(-300,-250),(-150,-370),(0,-400),(150,-370),(300,-250)],False),70,520,90,22,14,6);c.save();c.translate(0,620);c.rotate(gira);c.translate(yaw*60,-620);m=abs(R1[:,0])>120;pelos(c,R1[m],D1[m]*[1.,1.],mc('#0a0710'),15,t,.05);c.restore()
    if maos:
        for (x,y,g,e,ob),s in zip(maos,(-1,1)): membro(c,[(s*900,1200),(s*(abs(x)+330),(y+1000)/2+260),(x,y+70*e)],[170,130,100*min(1.6,e)],A,S);garra(c,x,y,g,e*2.2,ob,t,mc('#43345a'),mc('#1c1228'),.3,-s)
def rojao(c,t,pavio=1.,aceso=False,cor='#c8202c',s=0):
    """rojão de pé; (0,0) = base do tubo, vareta para baixo, pavio à direita"""
    forma(c,pol([(-9,-20),(9,-20),(9,420),(-9,420)]),'#b08a58',(),1,3,2);forma(c,pol([(-62,-300),(62,-300),(62,0),(-62,0)]),cor,[(pol([(22,-310),(70,-310),(70,10),(22,10)]),mistura(cor,'#140618',.6))],1,4,4);[forma(c,pol([(-62,y),(62,y-34),(62,y-4),(-62,y+30)]),'#f0c040',(),None,1,0) for y in(-220,-130,-40)];forma(c,pol([(-86,-296),(0,-450),(86,-296)]),'#2a50a8',[(pol([(10,-460),(100,-290),(24,-290)]),'#101c4a')],1,4,6)
    if pavio>0: k=cat([(0,-4),(40,60),(100,50),(100+80*pavio,96)],15);traco(c,[tuple(p) for p in k],'#d8c8a0',11);aceso and faisca(c,*k[-1],t,1.,s)
def faisca(c,x,y,t,e=1.,s=0):
    def f(c):
        r=random.Random(int(t*60)+s*999);_r(c,x,y,230*e,'#ff8a2a',.8);_r(c,x,y,70*e,'#fff0c0',.9)
        for i in range(16): a=r.uniform(0,6.28);l=r.uniform(20,110)*e;c.drawPath(pol([(x+math.cos(a)*8,y+math.sin(a)*8),(x+math.cos(a)*l,y+math.sin(a)*l)],False),_t(r.choice(('#fff4d0','#ffd060','#ff9030')),r.uniform(1.5,4)*e))
    emite(c,f,(x-230*e,y-230*e,x+230*e,y+230*e))
def relogio(c,hora,minu,seg,treme=0.,R=300,aro='#8a6a30'):
    forma(c,oval(0,0,R*1.16,R*1.16),aro,[(oval(R*.3,R*.3,R*1.1,R*1.1),mistura(aro,'#140810',.6))],1,6,0);forma(c,oval(0,0,R,R),'#f0e8d0',[(cur([(R*.3,-R),(R*1.1,-R),(R*1.1,R*1.1),(-R*.4,R*1.1),(R*.5,R*.4)]),'#b0a890')],1,5,0)
    for i in range(60): a=i*math.pi/30;k=.80 if i%5==0 else .90;traco(c,[(math.sin(a)*R*k,-math.cos(a)*R*k),(math.sin(a)*R*.95,-math.cos(a)*R*.95)],'#1a1018',R*(.05 if i%5==0 else .014))
    for a,l,w,co in((hora,.52,.10,'#1a1018'),(minu,.78,.075,'#1a1018'),(seg+treme,.86,.035,'#d01c24')): a=math.radians(a);forma(c,ponteiro((-math.sin(a)*R*.14,math.cos(a)*R*.14),(math.sin(a)*R*l,-math.cos(a)*R*l),R*w),co,(),None,1,2)
    forma(c,oval(0,0,R*.06,R*.06),'#d8a030',(),1,3,0)
