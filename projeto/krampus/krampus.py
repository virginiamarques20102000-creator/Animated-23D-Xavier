"""krampus.py — personagens do vídeo de Natal: Krampus (máscara de madeira, pelo, chifres) e Valdir (falso Papai Noel)"""
import sys;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/d8']
from palco import *
PELO,PEL_1,PEL_2,PEL_3='#2b2438','#1a1526','#0e0b17','#4a4163'
MAD,MA1,MA2,MA3='#b9a58c','#85705f','#4e3d3d','#dccbb0'
def tufos(P,am,n,t=0.,s=0,vento=0.):
    """contorno de pelo: pontas ao longo de uma curva fechada"""
    m=skia.PathMeasure(cur(P),False);L0=m.getLength();r=random.Random(s);Q=[]
    for i in range(2*n):
        q=m.getPosTan(L0*i/(2*n));x,y,dx,dy=q[0].x(),q[0].y(),q[1].x(),q[1].y();a=am*r.uniform(.6,1.25) if i%2 else 0;Q.append((x+dy*a+vento*12*(i%2)+3*math.sin(t*2+i)*(i%2),y-dx*a+a*.55))
    return Q
def chifre(c,s,yaw,quebra=False):
    P=[(s*70,-165),(s*150,-262),(s*262,-330),(s*372,-300),(s*408,-190),(s*350,-112),(s*276,-136)];m=skia.PathMeasure(cur(P,False),False);L0=m.getLength()*(.56 if quebra else 1);n=22;Q=[(lambda r:(r[0].x()+yaw*14,r[0].y()))(m.getPosTan(L0*i/n)) for i in range(n+1)];w=[92,84,70,52,30,6] if not quebra else [92,86,78,70];k=np.array(Q)
    forma(c,pol(tubo(Q,w)),'#6d5a58',[(pol(tubo(k+[14,20],[v*.62 for v in w])),'#3d2f3a'),(pol(tubo(k+[-12,-22],[v*.20 for v in w])),'#a48d80')],'#0e0a14',6,3)
    W_=np.interp(np.arange(n+1)/n,np.linspace(0,1,len(w)),w)
    for i in range(2,n-1,2): d=k[i+1]-k[i-1];d=d/np.linalg.norm(d);q=np.array([-d[1],d[0]])*W_[i]*.47;traco(c,[k[i]-q,k[i]+d*7,k[i]+q],'#2a1f2c',7)
    if quebra: d=k[-1]-k[-3];d=d/np.linalg.norm(d);q=np.array([-d[1],d[0]])*35;forma(c,pol([k[-1]-q,k[-1]-q*.5+d*26,k[-1]-q*.1+d*4,k[-1]+q*.4+d*22,k[-1]+q]),'#cbb7a0',(),'#0e0a14',5,2)
def krampus(c,t,yaw=0.,pit=0.,boca=0.,ab=.8,ox=0.,oy=0.,gira=0.,resp=0.,vento=0.,lingua=1.,raiva=.5):
    h=Cab(yaw,pit);K='#07050d';b=resp*9;grupo(c)
    # cesto nas costas, com brinquedos
    forma(c,pol([(-330,60-b),(330,60-b),(380,1100),(-380,1100)]),'#6a4a30',[(pol([(60,40),(400,40),(400,1100),(130,1100)]),'#432c22')],K,6,10)
    for j in range(7): traco(c,[(-322-5*j,120+j*130),(0,150+j*130),(322+5*j,120+j*130)],'#2c1b18',11)
    # corpo peludo
    forma(c,pol(tufos([(-120,190),(-300,232-b),(-440,360-b),(-505,640),(-520,1140),(520,1140),(505,640),(440,360-b),(300,232-b),(120,190)],46,34,t,3,vento)),PELO,[(cur([(60,150),(620,200),(640,1200),(150,1200),(230,700),(110,420)]),PEL_1),(cur([(360,260),(640,260),(640,1200),(430,1200),(440,620)]),PEL_2)],K,6,3)
    r=random.Random(7)
    for i in range(46): x=r.uniform(-430,430);y=r.uniform(330,1060);l=r.uniform(34,72);traco(c,[(x,y),(x+8+vento*8,y+l*.5),(x+3*x/430+vento*14,y+l)],PEL_3 if x<60 and i%3 else PEL_2,8)
    # tiras de couro, corrente e guizos
    for s in(-1,1): forma(c,pol([(s*250,236-b),(s*310,250-b),(s*70,1120),(s*0,1120)]),'#7d2430',[(pol([(s*285,236),(s*330,250),(s*90,1120),(s*44,1120)]),'#4a1424')],K,5,4)
    pm=skia.PathMeasure(cur([(-330,330),(-190,520),(0,585),(190,520),(330,330)],False),False);n=20
    for i in range(n):
        q=pm.getPosTan(pm.getLength()*(i+.5)/n);c.save();c.translate(q[0].x(),q[0].y()+5*math.sin(t*2.4+i*.5));c.rotate(math.degrees(math.atan2(q[1].y(),q[1].x())));c.drawPath(oval(0,0,23,10 if i%2 else 16),tin('#1c1a28',15));c.drawPath(oval(0,0,23,10 if i%2 else 16),tin('#8d93ad',7));c.restore()
    for x,y in((-186,560),(-66,626),(66,626),(186,560)): c.save();c.translate(x,y-12);c.rotate(12*math.sin(t*3.1+x));forma(c,cur([(0,0),(42,34),(38,80),(0,96),(-38,80),(-42,34)]),'#d99b2e',[(cur([(10,-6),(60,30),(50,110),(4,110),(20,50)]),'#8a5a1e')],K,5,0);c.drawPath(pol([(-26,68),(26,68)],False),tin('#2a160c',8));c.drawPath(oval(0,68,9,9),tin('#2a160c'));c.drawPath(oval(-15,30,7,11),tin('#fff0b0'));c.restore()
    # cabeça
    c.save();c.translate(0,230);c.rotate(gira);c.translate(0,-230);jw=boca*46
    forma(c,pol(h(tufos([(-150,-190),(0,-232),(150,-190),(226,-60),(236,110),(176,270),(0,330),(-176,270),(-236,110),(-226,-60)],50,24,t,9,vento),6)),PELO,[(cur([(60,-280),(320,-240),(320,400),(60,400),(170,100)]),PEL_1)],K,6,3)
    for s in(-1,1): x=s*196-yaw*22;c.save();c.translate(x,-40-pit*14);c.rotate(s*(16+5*math.sin(t*2.3+s)));forma(c,cur([(0,-34),(s*90,-58),(s*160,-20),(s*86,34),(0,30)]),PELO,[(cur([(s*18,-14),(s*84,-32),(s*130,-14),(s*80,14),(s*18,14)]),'#7d3b48')],K,5,0);c.restore()
    chifre(c,-1,yaw);chifre(c,1,yaw,True)
    # queixo de madeira que abre, língua
    forma(c,pol(h([(-112,120+jw*.5),(112,120+jw*.5),(96,226+jw),(44,292+jw),(-44,292+jw),(-96,226+jw)],30)),MA1,[(pol(h([(10,100),(140,100),(140,330+jw),(20,330+jw),(56,220)],30)),MA2)],K,6,8)
    forma(c,pol(h([(-104,96),(104,96),(96,176+jw),(0,206+jw),(-96,176+jw)],40)),'#2a0815',(),K,5,8)
    if lingua>0:
        q=lingua;w=16*math.sin(t*2.7);P=h([(0,150+jw*.6),(8,210+jw),(18+w*.4,290+jw+40*q),(6+w,360+jw+90*q),(-30+w*1.5,410+jw+120*q)],50);forma(c,pol(tubo([(lambda r_:(r_[0].x(),r_[0].y()))(skia.PathMeasure(cur(P,False),False).getPosTan(skia.PathMeasure(cur(P,False),False).getLength()*i/14)) for i in range(15)],[74,78,66,44,6])),'#d8283f',[(pol(tubo(np.array(P)+[20,8],[40,40,30,16,2])),'#8f1230')],K,5,6);traco(c,[(x-3,y) for x,y in P[:4]],'#7a0f28',7)
    for i in range(-3,4): x=i*27;l=40 if abs(i) in(1,3) else 24;c.drawPath(pol(h([(x-12,186+jw+(3-abs(i))*5),(x+12,186+jw+(3-abs(i))*5),(x+2,186+jw-l+(3-abs(i))*5)],44)),tin('#e6d8b8',canto=2)) if abs(i)>1 else None
    # máscara de madeira entalhada
    M_=h([(-96,-196),(0,-214),(96,-196),(152,-110),(160,-10),(134,76),(116,130),(62,116),(0,128),(-62,116),(-116,130),(-134,76),(-160,-10),(-152,-110)],16)
    forma(c,pol(M_),MAD,[(pol(h([(30,-230),(220,-230),(220,200),(20,200),(66,90),(36,10),(80,-80)],26)),MA1),(pol(h([(122,-230),(230,-230),(230,200),(84,200),(120,100),(104,0),(136,-90)],22)),MA2),(pol(h([(-170,-90),(-134,-130),(-112,-20),(-104,90),(-140,110),(-170,10)],18)),MA3)],K,7,10)
    for i,(P,e) in enumerate((([(-60,-196),(-46,-150),(-64,-112)],6),([(24,-206),(14,-164),(30,-120)],6),([(-122,30),(-112,70),(-118,110)],6),([(100,44),(108,80),(98,118)],6),([(-20,-200),(-26,-172),(-14,-140)],5))): traco(c,h(P,24),MA2,e)
    traco(c,h([(88,-196),(70,-140),(98,-96),(82,-52)],24),'#1c1018',10,True);traco(c,h([(70,-140),(48,-122)],24),'#1c1018',7,True)      # rachadura
    for s in(-1,1): forma(c,pol(h([(s*52,30),(s*132,2),(s*140,44),(s*104,92),(s*58,82)],40)),MAD,[(pol(h([(s*52,64),(s*150,40),(s*150,110),(s*50,110)],40)),MA1)],MA2,5,14)
    for s in(-1,1):
        forma(c,pol(h([(s*20,-44),(s*50,-84-10*raiva),(s*122,-92),(s*140,-40),(s*104,2),(s*46,0)],38)),'#120a16',canto=12);X,Y=h([(s*78,-42)],42)[0];a=ab
        if a>.05:
            c.save();c.translate(X,Y);c.rotate(s*-10);c.scale(1,max(.08,a));c.drawPath(oval(0,0,34,28),tin('#8fe8ff'));c.drawPath(oval(ox*9,oy*6,24,24),tin('#e6fbff'));c.drawPath(pol([(ox*12-20,oy*6-9),(ox*12+20,oy*6-9),(ox*12+20,oy*6+9),(ox*12-20,oy*6+9)]),tin('#07121c',canto=5));c.restore();rad(c,X,Y,120,'#3fc8ff',.50*a)
        y=-96-raiva*8;forma(c,pol(h([(s*10,y+66),(s*28,y+22),(s*78,y-10),(s*158,y-34),(s*168,y-4),(s*110,y+22),(s*48,y+44),(s*22,y+76)],56)),MAD,[(pol(h([(s*8,y+76),(s*60,y+20),(s*180,y-8),(s*180,y+90)],56)),MA1)],K,5,8)
    forma(c,pol(h([(-18,-52),(18,-52),(34,20),(62,62),(40,92),(0,104),(-40,92),(-62,62),(-34,20)],78)),MAD,[(pol(h([(6,-60),(90,-60),(90,120),(4,120),(22,40)],78)),MA1),(pol(h([(-14,-48),(-4,-48),(-8,40),(-28,54)],78)),MA3)],K,5,8)
    for s in(-1,1): c.drawPath(cur(h([(s*14,78),(s*38,66),(s*40,84),(s*20,92)],76)),tin('#120a16'))
    for i in range(-4,5): x=i*24;l=(60 if abs(i)==3 else 26);c.drawPath(pol(h([(x-12,112),(x+12,112),(x+s*2,112+l)],52)),tin('#efe2c4',canto=2));c.drawPath(pol(h([(x-12,112),(x+12,112),(x+s*2,112+l)],52)),tin(K,3,canto=2))
    forma(c,pol(h([(-116,132),(-62,116),(0,128),(62,116),(116,132),(120,104),(62,88),(0,102),(-62,88),(-120,104)],54)),'#9a2030',[(pol(h([(10,80),(130,80),(130,140),(20,140)],54)),'#5e1022')],K,4,8)
    c.restore();fecha(c)
VP,V1,V2,V3='#c98f6c','#99624f','#5f3840','#e6b48e'
def valdir(c,t,yaw=0.,pit=0.,boca=0.,ab=.8,ox=0.,oy=0.,medo=0.,gira=0.,resp=0.,sorri=0.,barba=0.):
    """falso Papai Noel; barba: 0 puxada no queixo, 1 no lugar"""
    h=Cab(yaw,pit);K='#120a14';b=resp*10;R,R1,R2='#c42a30','#861528','#4f0c20';B,B1='#e9edf8','#a5afd2';tr=medo*2.4;c.save();c.translate(tr*math.sin(t*41),tr*.6*math.sin(t*37+1));grupo(c)
    forma(c,pol([(-140,200),(-290,262-b),(-400,360-b),(-470,580),(-500,1120),(500,1120),(470,580),(400,360-b),(290,262-b),(140,200)]),R,[(pol([(60,190),(540,190),(540,1120),(170,1120),(210,600),(120,360)]),R1),(pol([(320,250),(540,250),(540,1120),(390,1120),(390,560)]),R2)],K,6)
    forma(c,pol(tufos([(-52,250),(52,250),(58,700),(60,1120),(-60,1120),(-58,700)],12,22,0,4)),B,[(pol([(8,240),(90,240),(90,1130),(14,1130)]),B1)],K,5,8);forma(c,pol(tufos([(-210,216),(0,262),(210,216),(236,292),(0,372),(-236,292)],16,20,0,5)),B,[(pol([(20,200),(260,200),(260,400),(60,400)]),B1)],K,5,10)
    forma(c,pol([(-520,810),(520,810),(530,920),(-530,920)]),'#221a28',[(pol([(60,800),(540,800),(540,930),(80,930)]),'#120d1a')],K,5,4);c.drawPath(pol([(-88,792),(88,792),(88,938),(-88,938)]),tin('#6a4310',30,canto=10));c.drawPath(pol([(-88,792),(88,792),(88,938),(-88,938)]),tin('#e6ac3b',17,canto=10))
    c.save();c.translate(0,240);c.rotate(gira);c.translate(0,-240);jw=boca*28
    for s in(-1,1): x=s*172-yaw*28;c.save();c.translate(x,6-pit*14);c.scale(1-.5*max(0,yaw*s),1);forma(c,cur([(0,-40),(s*36,-50),(s*48,-8),(s*28,38),(0,42)]),VP,[(cur([(s*8,-20),(s*28,-28),(s*32,4),(s*12,22)]),V2)],K,5,0);c.restore()
    forma(c,pol(h([(-146,-150),(0,-180),(146,-150),(178,-40),(188,70),(140,190+jw),(60,232+jw),(-60,232+jw),(-140,190+jw),(-188,70),(-178,-40)],8)),VP,[(pol(h([(46,-200),(220,-200),(220,260),(50,260),(110,110),(78,10),(110,-80)],22)),V1),(pol(h([(144,-200),(240,-200),(240,260),(130,260),(164,60)],16)),V2),(pol(h([(-190,-30),(-158,-80),(-138,20),(-120,100),(-190,80)],14)),V3)],K,6,18)
    r=random.Random(2);[c.drawPath(oval(*h([(r.uniform(-120,120),r.uniform(140,215)+jw*.7)],30)[0],2.6,2.6),tin(V2)) for _ in range(44)]
    for s in(-1,1):
        forma(c,cur(h([(s*18,-36),(s*62,-72),(s*120,-56),(s*132,-10),(s*98,34),(s*44,28)],42)),V2,canto=0);e=1+.18*medo;olho(c,h,s*72,-18,41*e,35*e,ab,ox,oy,'#4a6a4a','#f3f0e2',VP,V1,brilha=False,tilt=s*-5,d=52,r=.60-.18*medo)
        traco(c,h([(s*34,36),(s*78,52),(s*120,28)],46),V2,8);traco(c,h([(s*48,56),(s*80,66),(s*108,50)],46),V2,5);y=-80-24*medo;forma(c,pol(h([(s*20,y+14-30*medo),(s*66,y-14),(s*130,y-6),(s*148,y+16),(s*110,y+12),(s*62,y+12),(s*26,y+34-30*medo)],56)),'#3a2a30',canto=6)
    by=142;A=12+boca*56;w=58-boca*6+sorri*16;u=7*medo-20*sorri;forma(c,pol(h([(-w,by+u*(1.4 if sorri else 1)),(-w*.5,by-11),(w*.5,by-11),(w,by+u),(w*.75,by+A*.8),(0,by+A+sorri*6),(-w*.75,by+A*.8)],54)),'#2a0a18',[(pol(h([(-44,by+A*.6),(0,by+A*.42),(44,by+A*.6),(40,by+100),(-40,by+100)],54)),'#a63b48')],K,6,10)
    if boca>.12 or medo>.4 or sorri>.2: [c.drawPath(pol(h([(x*20-9.5,by-10),(x*20+9.5,by-10),(x*20+8,by+4+min(11,A*.22)),(x*20-8,by+4+min(11,A*.22))],54)),tin('#b9b2a0' if x==2 else '#ece2c8',canto=3)) for x in range(-2,3)]
    traco(c,h([(-58,112),(-24,100),(0,108)],60),'#3a2a30',11);traco(c,h([(58,112),(24,100),(0,108)],60),'#3a2a30',11)
    # barba postiça com elástico
    q=barba;y0=205-110*q;[traco(c,h([(s*176,-10),(s*160,90),(s*118,y0+20)],30),'#f4f4ff',5) for s in(-1,1)];forma(c,pol(h(tufos([(-128,y0),(-60,y0+34),(0,y0+22),(60,y0+34),(128,y0),(140,y0+90),(88,y0+190),(0,y0+236),(-88,y0+190),(-140,y0+90)],22,20,t,8),36)),B,[(cur(h([(30,y0-20),(190,y0-20),(190,y0+280),(40,y0+280),(80,y0+140)],36)),B1)],'#23203a',5,10);[traco(c,h([(x,y0+70),(x*1.1+6,y0+120),(x*.9,y0+178-abs(x)*.3)],38),B1,8) for x in(-90,-45,0,45,90)]
    forma(c,cur(h([(-20,-24),(22,-24),(42,30),(74,64),(56,102),(0,112),(-56,102),(-72,64),(-40,30)],76)),'#c4604e',[(pol(h([(14,-40),(100,-40),(100,130),(10,130),(34,60)],76)),'#8a3440'),(cur(h([(-42,54),(-20,42),(-14,62),(-36,74)],76)),'#f0a08c')],V2,6,0);[c.drawPath(oval(*h([(s*30,94)],72)[0],13,7),tin('#2a0f1a')) for s in(-1,1)]
    if medo>.2:
        for x,y,fs in((-122,-110,0),(110,-80,.45),(-150,20,.7),(138,40,.25)): uu=(t*.6+fs)%1;X,Y=h([(x,y+110*uu*uu)],40)[0];a=min(1,uu*6)*(1-uu)**.4;c.drawPath(cur([(X,Y-18),(X+9,Y+4),(X,Y+13),(X-9,Y+4)]),tin('#cfeaff',a=a))
    # gorro
    g=yaw*18;w_=8*math.sin(t*1.8);forma(c,cur([(-166+g,-128),(-150+g,-240),(-60+g,-340),(60+g,-372),(190+g+w_,-330),(270+g+w_*2,-210),(262+g+w_*3,-110),(226+g+w_*3,-116),(206+g+w_*2,-190),(166+g,-220),(168+g,-128)]),R,[(cur([(50+g,-400),(320+g,-360),(320+g,-60),(150+g,-100),(150+g,-220),(90+g,-250)]),R1)],K,6,0);c.drawPath(oval(246+g+w_*3,-86,50,50),tin(K));forma(c,pol(tufos([(246+g+w_*3+38*math.cos(a),-86+38*math.sin(a)) for a in np.linspace(0,6.28,9)[:-1]],10,14,0,1)),B,[(oval(268+g+w_*3,-70,40,44),B1)],'#23203a',4,6)
    forma(c,pol(tufos([(-196+g,-112),(-100+g,-138),(0+g,-146),(100+g,-138),(196+g,-112),(200+g,-176),(100+g,-204),(0+g,-212),(-100+g,-204),(-200+g,-176)][::-1],14,24,0,6)),B,[(pol([(40+g,-240),(230+g,-240),(230+g,-90),(70+g,-90)]),B1)],'#23203a',5,8)
    c.restore();fecha(c);c.restore()
def vila(t):
    """cidadezinha com neve e luzes de Natal"""
    def fn(c):
        ceu(c,t,(0,0),(690,430,270));nuvens(c,t,(0,0));r=random.Random(21);morros(c,(0,0))
        for i in range(7):
            x=-160+i*205;hh=r.uniform(260,430);Y=1480;c.drawRect(skia.Rect.MakeXYWH(x,Y-hh,186,hh+60),tin(('#22305f','#2a2c5c','#1d3560')[i%3]));c.drawPath(pol([(x-22,Y-hh),(x+93,Y-hh-120),(x+208,Y-hh)]),tin('#dfe9ff'));c.drawPath(pol([(x-22,Y-hh),(x+93,Y-hh-92),(x+208,Y-hh),(x+208,Y-hh+16),(x-22,Y-hh+16)]),tin('#a9bee6'))
            for u in(0,1): c.drawRect(skia.Rect.MakeXYWH(x+28+u*76,Y-hh+70,48,70),tin('#ffc46a'));rad(c,x+52+u*76,Y-hh+105,130,'#ffb04a',.5)
            for j in range(8): X=x-14+j*30;Yy=Y-hh+24+14*math.sin(math.pi*(j%4)/3);co=('#ff4a4a','#5ae07a','#ffd35a','#5ab0ff')[(i+j)%4];p=.5+.5*math.sin(t*4+i*2+j);c.drawPath(oval(X,Yy,7,9),tin(co));rad(c,X,Yy,46,co,.3+.5*p)
        c.drawPath(cur([(-300,1500),(200,1450),(600,1490),(1000,1440),(1500,1500),(1500,2300),(-300,2300)]),tin('#c3d4f2'));c.drawPath(cur([(-300,1640),(300,1580),(800,1650),(1500,1590),(1500,2300),(-300,2300)]),tin('#e8effc'))
    return fn
def neve(c,t,n=110,s=5): poeira(c,t*1.6,n=n,s=s,cor='#f4f8ff',tam=1.5)
def capa(c,t):
    k=Cam(c,t,3,(540,960,1.),(540,960,1.),mao=0);k.f(vila(t),1,3);lumi(c,'#8e96cc',[(690,430,800,'#ffffff',.8),(540,1500,900,'#ffd0a0',.6)]);raios(c,690,430,1500,'#8fb4ff',.12,t,11);luzp('#9fe4ff',(-3,-4),[(-430,-250,900,'#4ab8ff',.34),(420,900,900,'#080a20',.6)]);c.save();c.translate(650,800);c.scale(1.08,1.08);krampus(c,t,yaw=-.35,pit=.16,boca=.55,ox=-.6,oy=.5,gira=4,resp=.3);c.restore();fumo(c,t,560,1120,360,300,'#cfeaff',.22,10,3,120)
    luzp('#ffd9a0',(-3,-3),[(-430,100,900,'#ffb04a',.34),(430,-200,900,'#4ab8ff',.40)]);c.save();c.translate(300,1290);c.scale(.86,.86);valdir(c,t,yaw=-.25,pit=-.03,boca=.35,ab=1.,ox=.8,oy=-.4,medo=.9,gira=-4);c.restore();neve(c,t)
def folha_p(c,t,q):
    k=Cam(c,t,3,(540,960,1.),(540,960,1.),mao=0);k.f(vila(t),1,8);lumi(c,'#7880b8',[(540,900,900,'#dfe9ff',.7)])
    if q=='k': luzp('#9fe4ff',(3,-4),[(430,-250,900,'#4ab8ff',.30)]);c.save();c.translate(540,840);c.scale(1.12,1.12);krampus(c,t,ox=0,boca=.12,lingua=.7,ab=.85);c.restore()
    else: luzp('#ffd9a0',(3,-3),[(430,-250,900,'#ffb04a',.26)]);c.save();c.translate(540,900);c.scale(1.12,1.12);valdir(c,t,yaw=.2,sorri=1.,boca=.2,ab=.62,ox=.7);c.restore()
    neve(c,t,60)
def sai(fn,nome):
    G.update(flash=0.,cromo=0.,frio=0.,fade=0.);s=skia.Surface(W,H);c=s.getCanvas();n=c.getSaveCount();luzp0();fn(c);c.restoreToCount(n);v=skia.Paint(Shader=skia.GradientShader.MakeRadial((W/2,H*.47),1250,[C('#060a20',0),C('#060a20',.10),C('#04060f',.74)],[0,.55,1]));c.drawRect(skia.Rect.MakeWH(W,H),v);grao(c,3,.32);cv2.imwrite(nome,pos(s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].copy(),0,0,0))
def luzp(luar='#a9c4ff',lado=(3,-3),luz=(),esc=0.,e=3.2): L.update(luar=luar,lado=lado,luz=list(luz),esc=esc,e=e)
luzp0=luzp
if __name__=='__main__':
    sai(lambda c:capa(c,2.2),B+'k9/capa.png');sai(lambda c:folha_p(c,1.3,'k'),B+'k9/k.png');sai(lambda c:folha_p(c,1.3,'v'),B+'k9/v.png')
    cv2.imwrite(B+'k9/m.jpg',np.hstack([cv2.resize(cv2.imread(B+f'k9/{n}.png'),(675,1200),interpolation=3) for n in('capa','k','v')]))
