"""gente.py — personagens do dark cartoon (busto): Exu e Tião. Tudo é forma vetorial comandada por números: yaw, pit, boca, pisca, olhar…"""
from tinta import *
class Cab:
    """cabeça com volume de mentira: cada traço anda conforme a profundidade"""
    def __init__(s,yaw,pit): s.y=yaw;s.p=pit
    def __call__(s,P,d=40): return [(x*(1-.10*abs(s.y))+s.y*d,y+s.p*d*.7) for x,y in P]
def olho(c,h,x,y,a,b,ab,ox,oy,iris,branco,pele,som,fenda=False,brilha=True,d=52,tilt=0.,r=.62):
    X,Y=h([(x,y)],d)[0];c.save();c.translate(X,Y);c.rotate(tilt);q=oval(0,0,a,b);forma(c,q,branco,canto=0);c.save();c.clipPath(q,skia.ClipOp.kIntersect,True);px,py=ox*a*.38,oy*b*.35
    c.drawPath(oval(px,py,b*r,b*r),tin(iris));c.drawPath(oval(px,py,b*r*.72,b*r*.72),tin(mistura(iris,'#fff6b0',.45)));c.drawPath(oval(px,py,b*r*(.20 if fenda else .34),b*r*(.58 if fenda else .34)),tin('#120a10'));c.drawPath(oval(px-b*.2,py-b*.24,b*.12,b*.12),tin('#ffffff'))
    f=1-ab;c.drawPath(pol([(-a*1.3,-b*1.4),(a*1.3,-b*1.4),(a*1.3,-b+2*b*f*.80-b*.10),(0,-b+2*b*f*.98),(-a*1.3,-b+2*b*f*.80-b*.10)]),tin(pele));c.drawPath(pol([(-a*1.3,b*1.4),(a*1.3,b*1.4),(a*1.3,b-2*b*f*.16),(0,b-2*b*f*.06),(-a*1.3,b-2*b*f*.16)]),tin(som));c.restore();c.drawPath(q,tin('#0e0a14',5))
    if f>.03: yy=-b+2*b*f*.98;traco(c,[(-a*1.08,yy*.80-b*.1),(0,yy),(a*1.08,yy*.80-b*.1)],'#0e0a14',8)
    if brilha and ab>.15: rad(c,px,py,b*3.2,iris,.30*ab)
    c.restore()
def dedo(c,P,w,cor,som,unha=None):
    k=np.array(P,float);Q=[];m=skia.PathMeasure(cur(P,False),False);L=m.getLength();Q=[(lambda r:(r[0].x(),r[0].y()))(m.getPosTan(L*i/8)) for i in range(9)];p=pol(tubo(Q,[w,w*1.02,w*.9,w*.62]));q=skia.Path();c.drawPath(p,tin(cor,canto=w*.4));c.drawPath(p,tin(som,4,canto=w*.4))
    if unha: x,y=Q[-1];u=np.array(Q[-1])-np.array(Q[-3]);u/=np.linalg.norm(u);c.save();c.translate(x-u[0]*9,y-u[1]*9);c.rotate(math.degrees(math.atan2(u[1],u[0])));c.drawPath(oval(0,0,10,w*.24),tin(unha));c.restore()
def fumaca(c,x,y,t,cor='#c9d6ff',a=.62,alt=520,semente=0):
    """fio de fumaça que sobe, enrola e se desfaz"""
    for j in range(3):
        P=[];n=16
        for i in range(n+1): u=i/n;P.append((x+(16+90*u)*u*noi(t*1.1-u*3.2+j*1.9,semente+j*3)+j*7-7+60*u*u,y-alt*u*(1-.12*j)))
        q=pol(tubo(P,[5,10,26+8*j,60,90]));p=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([(x,y),(x,y-alt)],[C(cor,a),C(cor,a*.55),C(cor,0)],[0,.45,1]));p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,7));c.drawPath(q,p)
PELE,PEL1,PEL2,PEL3='#6b4038','#4b2a30','#2f1a27','#94604a'
def exu(c,t,yaw=0.,pit=0.,boca=0.,ab=.72,ox=0.,oy=0.,braco=0.,gira=0.,sobr=0.,resp=0.,vento=0.,cigarro=1.,sorri=0.):
    """busto: (0,0) = meio do rosto. braco 0 (baixo) a 1 (mão erguida)"""
    h=Cab(yaw,pit);R='#b3202c';R1='#7d1326';R2='#4e0c22';K='#191326';K1='#0f0b1a';K2='#2b2340';b=resp*7
    grupo(c)
    # gola alta por trás da cabeça
    gv=vento*14
    for s in(-1,1):
        P=[(s*60,320),(s*128,250),(s*190,130-b),(s*262+gv,-6-b),(s*330+gv*1.5,-84-b),(s*338+gv,40-b),(s*372,190-b),(s*420,330-b),(s*300,450)];forma(c,cur(P),R1,[(cur([(s*60,320),(s*170,200),(s*318+gv,-60),(s*262,130),(s*270,300),(s*250,450)]),R2)],K1,5)
        for z in(.3,.6): traco(c,[(s*(120+120*z),330),(s*(180+90*z),190),(s*(250+50*z)+gv,50)],R2,6)
    # corpo: capa preta, colete vermelho, camisa
    forma(c,pol([(-190,250-b),(190,250-b),(250,420),(270,1100),(-270,1100),(-250,420)]),'#c9cfe6',[(pol([(20,250),(260,250),(280,1100),(90,1100)]),'#98a2c8')],K1)
    for i in range(4): traco(c,[(-70,330+i*52),(-10,352+i*52),(60,330+i*52)],'#7e88b3',6)
    for s in(-1,1): forma(c,pol([(s*70,300),(s*150,270),(s*260,420),(s*280,1100),(s*-9*(s>0),1100),(s*-9*(s>0),560)]),R,[(pol([(s*150,270),(s*290,420),(s*290,1100),(s*(95 if s<0 else 60),1100),(s*150,600)]),R1),(pol([(s*215,380),(s*300,420),(s*300,1100),(s*190,1100)]),R2)],K1)
    for i in range(4): c.drawPath(oval(0,690+i*92,15,15),tin('#5c3a12'));c.drawPath(oval(-2,687+i*92,12,12),tin('#e0a838'));c.drawPath(oval(-5,683+i*92,4,4),tin('#fff0b0'))
    for s in(-1,1):
        P=[(s*140,262-b),(s*270,262-b),(s*420,330-b),(s*520,520),(s*590+gv,820),(s*640+gv*2,1120),(s*235,1120),(s*205,700),(s*200,480)];forma(c,pol(P),K,[(pol([(s*140,262),(s*245,330),(s*300,560),(s*300,1120),(s*200,1120),(s*190,480)]),K2),(pol([(s*430,330),(s*640,520),(s*700,1120),(s*520,1120),(s*470,640)]),K1)],'#07050d',5)
        for z in(.25,.55,.8): traco(c,[(s*(255+170*z),420+40*z),(s*(290+190*z),700),(s*(300+240*z)+gv,1090)],K1 if z>.4 else '#3b3157',9)
    # corrente com chave
    m=[(-150,300),(-120,470),(-50,560),(0,590),(50,560),(120,470),(150,300)];pm=skia.PathMeasure(cur(m,False),False);L=pm.getLength();n=17
    for i in range(n): r=pm.getPosTan(L*(i+.5)/n);c.save();c.translate(r[0].x(),r[0].y()+4*math.sin(t*2+i*.4));c.rotate(math.degrees(math.atan2(r[1].y(),r[1].x())));c.drawPath(oval(0,0,20,9 if i%2 else 13),tin('#6a4310',13));c.drawPath(oval(0,0,20,9 if i%2 else 13),tin('#d99b2e',7));c.restore()
    c.save();c.translate(0,600);c.rotate(7*math.sin(t*1.8));[(c.drawPath(q,tin('#5f3b0e',21)),c.drawPath(q,tin('#e6ac3b',11))) for q in(oval(0,24,25,25),pol([(0,50),(0,140),(30,140)],False),pol([(0,112),(24,112)],False))];c.restore()
    # laço
    forma(c,pol([(-14,268),(-96,236),(-88,330),(-12,300)]),R,[(pol([(-14,300),(-90,280),(-90,340)]),R1)],K1);forma(c,pol([(14,268),(96,236),(88,330),(12,300)]),R,[(pol([(14,290),(96,250),(90,340)]),R1)],K1);forma(c,pol([(-20,262),(20,262),(18,310),(-18,310)]),R1,(),K1)
    # pescoço
    forma(c,pol([(-78,120),(78,120),(84,262),(0,300),(-84,262)]),PEL1,[(pol([(-80,120),(80,120),(60,205),(-40,215)]),PEL2)],K1)
    # ---- cabeça
    c.save();c.translate(0,230);c.rotate(gira);c.translate(0,-230)
    jw=boca*26
    for s in(-1,1):    # orelhas
        x=s*150-yaw*26;c.save();c.translate(x,-10-pit*16);c.scale(1-.5*max(0,yaw*s),1);forma(c,pol([(0,-48),(s*38,-70),(s*52,-30),(s*36,30),(s*10,56),(0,40)]),PELE,[(pol([(s*8,-30),(s*34,-46),(s*36,-14),(s*18,24)]),PEL2)],K1);c.drawPath(oval(s*22,76+3*math.sin(t*2.4),17,20),tin('#6a4310',11));c.drawPath(oval(s*22,76+3*math.sin(t*2.4),17,20),tin('#e6ac3b',6));c.restore()
    F_=h([(-140,-170),(140,-170),(158,-50),(146,50),(112,130+jw*.5),(66,205+jw),(0,222+jw),(-66,205+jw),(-112,130+jw*.5),(-146,50),(-158,-50)],10)
    forma(c,pol(F_),PELE,[(pol(h([(30,-180),(200,-180),(200,260),(20,260),(62,120),(50,20),(84,-60)],26)),PEL1),(pol(h([(118,-180),(220,-180),(220,260),(70,260),(112,110),(100,20),(130,-60)],20)),PEL2),(pol(h([(-150,-60),(-128,-70),(-100,40),(-60,150),(-80,170),(-150,60)],16)),PEL3),(pol(h([(-150,-175),(150,-175),(150,-118),(40,-104),(-60,-108),(-150,-122)],22)),PEL2)],K1,5)
    for s in(-1,1): forma(c,pol(h([(s*138,18),(s*96,46),(s*78,96),(s*92,150),(s*118,110)],34)),PEL2,canto=6)      # rosto encovado
    for i in range(3): traco(c,h([(-78+i*8,-112+i*17),(-20,-120+i*17),(30,-110+i*17),(84-i*8,-116+i*17)],40),PEL2,5)
    # olhos
    for s in(-1,1):
        forma(c,pol(h([(s*18,-52),(s*52,-82),(s*112,-74),(s*128,-34),(s*104,6),(s*52,10),(s*20,-14)],44)),'#1c1020',canto=14)
        olho(c,h,s*68,-34,38,27,ab,ox,oy,'#ff7a12','#ffd978',PEL1,PEL2,tilt=s*7,d=50,r=.66)
        traco(c,h([(s*34,14),(s*70,26),(s*108,8)],48),PEL2,6);traco(c,h([(s*44,30),(s*74,38),(s*100,26)],48),PEL2,4)
        y=-78-sobr*20;forma(c,pol(h([(s*8,y+34-sobr*16),(s*30,y+4),(s*72,y-24),(s*120,y-20),(s*150,y-38),(s*140,y-4),(s*152,y+8),(s*120,y+12),(s*70,y+14),(s*34,y+34)],58)),'#dfe5f5',[(pol(h([(s*8,y+40),(s*70,y+4),(s*150,y+4),(s*150,y+30)],58)),'#97a3cb')],'#23203a',4,5)
    # nariz
    forma(c,pol(h([(-14,-46),(16,-46),(26,20),(52,58),(40,84),(16,78),(0,90),(-18,78),(-42,84),(-50,56),(-24,20)],72)),PELE,[(pol(h([(6,-50),(40,-50),(80,100),(6,100),(22,56)],72)),PEL1),(pol(h([(-14,-40),(-4,-40),(-6,40),(-22,52)],72)),PEL3)],PEL2,5)
    for s in(-1,1): c.drawPath(oval(*h([(s*24,76)],70)[0],11,6),tin('#160c16'))
    # barba: tufos pontudos
    def barba(k,y0,amp,cor,som,dd,var):
        P=[(-164,-20)] if k==0 else [(-128,70),(-90,118)];n=13;B=[]
        for i in range(n+1):
            u=i/n;an=math.pi*(1-u);x=math.cos(an)*(170-22*k);y=y0+math.sin(an)*(amp)+jw*(.6+.5*math.sin(an));o=1 if i%2 else 0;lar=vento*18*math.sin(an)+4*math.sin(t*2.2+i);B.append((x*(1.08 if o else .90)+lar,y+(46 if o else 0)*(.6+.6*math.sin(an))))
        Q=P[::1]+B+[(-x,y) for x,y in P[::-1]];Q+=[(140,26),(116,84),(74,104),(44,112+jw*.2),(0,104),(-44,112+jw*.2),(-74,104),(-116,84),(-140,26)] if k==0 else [(60,150+jw),(0,160+jw),(-60,150+jw)];return Q
    bq=h(barba(0,96,176,'','',30,0),34);forma(c,pol(bq),'#d5dcf0',[(pol(h([(24,60),(220,40),(220,420),(40,420),(70,250)],34)),'#a3aed4'),(pol(h([(112,40),(240,40),(240,420),(96,420),(130,240)],34)),'#6f7bab')],'#23203a',5,5)
    for i in range(-4,5): x=i*30;traco(c,h([(x*.9,190+jw),(x*1.02+vento*6,250+jw-abs(i)*7),(x*1.1+vento*12,304+jw-abs(i)*17)],36),'#8792bd',6)
    # boca
    by=128;A=8+boca*44;w=52-boca*10+sorri*10;forma(c,pol(h([(-w-8,by-4-sorri*12),(-w*.4,by-10),(0,by-6),(w*.4,by-10),(w+8,by-4-sorri*12),(w*.72,by+A*.75),(0,by+A),(-w*.72,by+A*.75)],58)),'#2a0a18',[(pol(h([(-40,by+A*.62),(0,by+A*.45),(40,by+A*.62),(30,by+80),(-30,by+80)],58)),'#a32a3a')] if boca>.25 else (),'#120812',5,6)
    if boca>.10 or sorri>.2:
        for i in range(-2,3): x=i*18;c.drawPath(pol(h([(x-8.5,by-9),(x+8.5,by-9),(x+7,by+3+min(12,A*.26)),(x-7,by+3+min(12,A*.26))],58)),tin('#f0b93c' if i==1 else '#efe9d6',canto=3))
    mq=[(0,88),(34,80),(84,104),(128,96),(168,122+6*math.sin(t*2)),(120,140),(70,134),(30,120),(0,112),(-30,120),(-70,134),(-120,140),(-168,122+6*math.sin(t*2+1)),(-128,96),(-84,104),(-34,80)];forma(c,pol(h([(x,y-sorri*6*abs(x)/90) for x,y in mq],62)),'#eef2fc',[(pol(h([(4,70),(200,70),(200,160),(10,160),(60,118)],62)),'#b3bde0'),(pol(h([(-180,126),(0,104),(180,126),(180,170),(-180,170)],62)),'#96a1cc')],'#23203a',5,6)
    for s in(-1,1):
        for z in(0,1): traco(c,h([(s*(20+z*14),96+z*6),(s*(64+z*12),112+z*5),(s*(112+z*6),112+z*8)],64),'#8f9ac6',4)
    # cartola
    gx=yaw*22;hy=-150+pit*12;forma(c,pol([(-128+gx,hy+6),(-142+gx*1.3,hy-190),(-158+gx*1.6,hy-330),(-60+gx*1.6,hy-352),(40+gx*1.6,hy-338),(150+gx*1.6,hy-346),(136+gx*1.3,hy-190),(128+gx,hy+6)]),'#221b33',[(pol([(30+gx,hy+10),(170+gx,hy+10),(200+gx,hy-380),(50+gx,hy-380)]),'#171126'),(pol([(96+gx,hy+10),(170+gx,hy+10),(200+gx,hy-380),(112+gx,hy-380)]),'#0d0917'),(pol([(-120+gx,hy),(-98+gx,hy),(-118+gx*1.5,hy-340),(-146+gx*1.5,hy-340)]),'#4a4170')],K1,5)
    forma(c,pol([(-131+gx,hy-10),(131+gx,hy-10),(137+gx*1.1,hy-84),(-138+gx*1.1,hy-84)]),R,[(pol([(36+gx,hy),(150+gx,hy),(150+gx,hy-90),(50+gx,hy-90)]),R1),(pol([(98+gx,hy),(150+gx,hy),(150+gx,hy-90),(106+gx,hy-90)]),R2)],K1,5,4)
    pv=vento*10+5*math.sin(t*1.9)      # pena de galo
    for i,(k,co) in enumerate(((1.,'#1f6b63'),(.82,'#c03a2a'),(.62,'#e0a838'))): forma(c,cur([(100+gx,hy-40),(150+gx+i*4,hy-140*k),(205+gx+pv-i*16,hy-250*k),(232+gx+pv*1.7-i*20,hy-262*k),(200+gx+pv-i*12,hy-150*k),(130+gx,hy-34)]),co,(),K1,4,0)
    c.drawPath(oval(104+gx,hy-46,17,17),tin('#5f3b0e'));c.drawPath(oval(102+gx,hy-48,13,13),tin('#e6ac3b'))
    forma(c,cur([(-246+gx*.6,hy-34),(-150+gx,hy+8),(0+gx,hy+22),(150+gx,hy+8),(246+gx*.6,hy-34),(214+gx*.6,hy+26),(110+gx,hy+54),(0+gx,hy+62),(-110+gx,hy+54),(-214+gx*.6,hy+26)]),'#2a2240',[(cur([(-250+gx,hy+14),(-100+gx,hy+44),(100+gx,hy+44),(250+gx,hy+10),(200,hy+90),(-200,hy+90)]),'#120d1f')],K1,5,0)
    c.restore()
    # braço com a mão erguida e o charuto
    if braco>0:
        k=braco;ex,ey=-505+50*k,800-60*k;mx,my=-430+120*k+10*math.sin(t*1.7),980-560*k+8*math.sin(t*2.3);P=[(-430,470-b),(-520,640),(ex,ey)];forma(c,pol(tubo([(-420,420-b),(-500,600),(ex-6,ey+20)],[190,176,150])),K,[(pol(tubo([(-470,430),(-560,620),(ex-60,ey+40)],[90,80,70])),K1)],'#07050d',5,14)
        q=np.array([mx,my])-[ex,ey];q=q/np.linalg.norm(q);n=np.array([-q[1],q[0]]);p0=np.array([ex,ey]);p1=np.array([mx,my])-q*56;forma(c,pol(tubo([p0-q*30,p0+(p1-p0)*.5,p1],[150,132,140])),K,[(pol(tubo([p0-q*30+n*50,p0+(p1-p0)*.5+n*46,p1+n*50],[60,56,60])),K1),(pol(tubo([p0-n*52,p1-n*56],[22,20])),K2)],'#07050d',5,14)
        forma(c,pol([p1+n*66-q*6,p1-n*66-q*6,p1-n*60+q*24,p1+n*60+q*24]),R,[(pol([p1+n*70-q*10,p1+n*6-q*10,p1+n*10+q*30,p1+n*70+q*30]),R1)],'#07050d',4,4)
        c.save();c.translate(mx,my);c.rotate(math.degrees(math.atan2(q[0],-q[1])));dd=lambda P,w=34:dedo(c,P,w,PELE,PEL2,'#a98a78')
        g=4*math.sin(t*3)
        dd([(30,-52),(56,-92),(54,-128),(34,-140)]);dd([(12,-60),(34,-110),(28,-156),(6,-168)])
        if cigarro: c.save();c.translate(-6,-150);c.rotate(-72);forma(c,pol([(-18,-14),(96,-12),(96,12),(-18,14)]),'#6b3b22',[(pol([(-20,2),(100,2),(100,20),(-20,20)]),'#442018')],K1,4,3);c.drawPath(pol([(30,-14),(46,-14),(46,14),(30,14)]),tin('#e0a838'));forma(c,pol([(96,-12),(112,-9),(116,0),(112,9),(96,12)]),'#ff7a2a',canto=3);rad(c,108,0,62,'#ff6a1a',.65+.2*math.sin(t*6));c.restore()
        dd([(-10,-62),(-14,-118),(-22+g*.4,-172),(-16+g,-206)]);dd([(-32,-56),(-52,-110),(-60+g*.6,-160),(-54+g,-194)],36)
        forma(c,pol([(-50,30),(44,30),(56,-20),(46,-66),(4,-76),(-40,-68),(-58,-24)]),PELE,[(pol([(6,40),(70,40),(70,-80),(24,-80),(30,-20)]),PEL1)],PEL2,5,12);dd([(-46,-6),(-84,-34),(-72,-80),(-44,-100)],38);traco(c,[(-22,-50),(-14,-24),(-20,6)],PEL2,5);traco(c,[(8,-54),(12,-30),(8,0)],PEL2,5)
        c.restore();c.restore();an=math.atan2(q[0],-q[1]);v=np.array([-6+108*math.cos(math.radians(-72)),-150+108*math.sin(math.radians(-72))]);fx=mx+v[0]*math.cos(an)-v[1]*math.sin(an);fy=my+v[0]*math.sin(an)+v[1]*math.cos(an);cigarro and fumaca(c,fx,fy,t)
    else: c.restore()
TP,T1,T2,T3='#7d4a38','#58303a','#371e2e','#a56a4c'
def tiao(c,t,yaw=0.,pit=0.,boca=0.,ab=1.,ox=0.,oy=0.,medo=0.,gira=0.,resp=0.,sono=0.,garr=0.):
    """busto do Tião de antes do pacto: gordo, barbudo, camisa suja, olho arregalado"""
    h=Cab(yaw,pit);K='#120d1c';b=resp*10;S,S1,S2='#c3c8d6','#8f98b8','#5e6791';tr=medo*2.4;c.save();c.translate(tr*math.sin(t*41),tr*.6*math.sin(t*37+1));grupo(c)
    forma(c,pol([(-150,190),(-300,250-b),(-420,350-b),(-500,560),(-530,1100),(530,1100),(500,560),(420,350-b),(300,250-b),(150,190)]),S,[(pol([(60,190),(560,190),(560,1100),(170,1100),(210,600),(120,360)]),S1),(pol([(330,250),(560,250),(560,1100),(400,1100),(400,560)]),S2),(cur([(-230,560),(-150,520),(-120,600),(-170,680),(-250,650)]),'#a59c8c'),(cur([(60,760),(150,740),(170,830),(80,860)]),'#837a78')],K,5)
    for s in(-1,1): forma(c,pol([(s*210,262-b),(s*256,250-b),(s*236,600),(s*262,1100),(s*206,1100),(s*186,600)]),'#5a3426',[(pol([(s*236,250),(s*270,250),(s*270,1100),(s*236,1100)]),'#38202a')],K,4);traco(c,[(s*400,420),(s*380,560),(s*410,720)],S2,8);traco(c,[(s*330,350),(s*310,430),(s*330,500)],S2,6)
    c.drawPath(pol([(-330,770),(-240,760),(-236,850),(-322,858)]),tin('#5e6791',canto=5));[traco(c,[(-344+i*28,752),(-338+i*28,776)],K,5) for i in range(5)]
    forma(c,pol([(-96,250),(96,250),(20,430),(0,470),(-20,430)]),T1,[(pol([(-100,250),(100,250),(60,340),(-60,330)]),T2)],K)
    for s in(-1,1): forma(c,pol([(s*70,190),(s*160,176),(s*210,290),(s*96,384),(s*8,452)]),'#dfe3ee',[(pol([(s*120,170),(s*230,280),(s*90,400),(s*8,460),(s*90,320)]),S1)],K,5)
    c.save();c.translate(0,240);c.rotate(gira);c.translate(0,-240);jw=boca*30
    # cabelo atrás
    cab=[]
    for i in range(23): a=math.pi*(1.10-1.20*i/22);r=1.07 if i%2 else .95;cab.append((math.cos(a)*192*r,-60-math.sin(a)*190*r))
    forma(c,pol(h(cab+[(180,60),(-180,60)],4)),'#1b1424',[(pol(h([(40,-280),(260,-280),(260,80),(110,80),(130,-120)],4)),'#0e0a14')],K,4,6)
    for s in(-1,1): x=s*178-yaw*28;c.save();c.translate(x,0-pit*14);c.scale(1-.5*max(0,yaw*s),1);forma(c,cur([(0,-40),(s*34,-50),(s*46,-10),(s*28,36),(0,40)]),TP,[(cur([(s*8,-20),(s*28,-28),(s*30,4),(s*12,22)]),T2)],K,4,0);c.restore()
    forma(c,pol(h([(-150,-170),(-60,-196),(60,-196),(150,-170),(184,-60),(186,60),(140,180+jw),(0,226+jw),(-140,180+jw),(-186,60),(-184,-60)],8)),TP,[(pol(h([(50,-200),(220,-200),(220,240),(60,240),(110,100),(80,0),(112,-80)],22)),T1),(pol(h([(146,-200),(240,-200),(240,240),(130,240),(164,60)],16)),T2),(pol(h([(-190,-50),(-160,-90),(-140,20),(-120,90),(-190,70)],14)),T3)],K,5,16)
    for i in range(3): traco(c,h([(-70,-128+i*19-medo*8),(-24,-138+i*19-medo*10),(26,-136+i*19-medo*10),(72,-126+i*19-medo*8)],40),T2,5)
    for s in(-1,1):
        forma(c,cur(h([(s*16,-40),(s*60,-84),(s*122,-66),(s*136,-20),(s*100,28),(s*44,26)],42)),T2,canto=0);e=1+.16*medo;olho(c,h,s*74,-26,45*e,38*e,ab*(1-.45*sono),ox,oy,'#5a3a22','#f1eee0',TP,T1,brilha=False,tilt=s*-3,d=52,r=.62-.17*medo)
        traco(c,h([(s*34,28),(s*78,44),(s*122,20)],46),T2,7);traco(c,h([(s*46,46),(s*80,58),(s*110,42)],46),T2,5)
        y=-92-22*medo;forma(c,pol(h([(s*18,y+10-30*medo),(s*60,y-18-10*medo),(s*112,y-8),(s*152,y+22+10*medo),(s*146,y+34+10*medo),(s*108,y+16),(s*60,y+10),(s*24,y+30-30*medo)],56)),'#1b1424',canto=6)
    # barba
    B=[]
    for i in range(25): a=math.pi*(1.02-1.04*i/24);r=1.09 if i%2 else .97;B.append((math.cos(a)*188*r,64+math.sin(a)*(214+jw)*r+3*math.sin(t*2.1+i)))
    forma(c,pol(h([(-184,30)]+B+[(184,30),(150,84),(96,96),(40,86),(0,94),(-40,86),(-96,96),(-150,84)],30)),'#1f1728',[(pol(h([(30,60),(260,20),(260,400),(60,400),(110,220)],30)),'#120d1a'),(pol(h([(-190,40),(-150,90),(-140,190),(-70,280),(-110,290),(-210,150)],30)),'#372b45')],K,4,6)
    for i in range(-3,4): x=i*42;traco(c,h([(x,170+jw),(x*1.1,210+jw),(x*1.05,246+jw-abs(i)*10)],34),'#3a2e49',6)
    by=134;A=12+boca*56;w=62-boca*8;forma(c,pol(h([(-w,by+6*medo),(-w*.5,by-12),(w*.5,by-12),(w,by+6*medo),(w*.75,by+A*.8),(0,by+A),(-w*.75,by+A*.8)],54)),'#2a0a18',[(pol(h([(-44,by+A*.6),(0,by+A*.42),(44,by+A*.6),(40,by+100),(-40,by+100)],54)),'#a63b48')],'#0d0812',6,10)
    if boca>.12 or medo>.4:
        for i in range(-2,3):
            if i==-1: continue
            x=i*20;c.drawPath(pol(h([(x-9.5,by-11),(x+9.5,by-11),(x+8,by+4+min(10,A*.2)),(x-8,by+4+min(10,A*.2))],54)),tin('#e8dfc6',canto=3))
    forma(c,pol(h([(0,86),(50,80),(104,104),(140,132),(90,130),(40,122),(0,116),(-40,122),(-90,130),(-140,132),(-104,104),(-50,80)],58)),'#1f1728',[(pol(h([(0,70),(160,70),(160,150),(10,150)],58)),'#120d1a')],K,4,6)
    forma(c,cur(h([(-16,-30),(18,-30),(34,24),(66,56),(50,88),(0,96),(-50,88),(-64,56),(-32,24)],74)),'#96483c',[(pol(h([(12,-40),(90,-40),(90,110),(10,110),(30,50)],74)),'#6a2d37'),(cur(h([(-36,48),(-18,38),(-14,56),(-32,64)],74)),'#d08066')],T2,5,0)
    for s in(-1,1): c.drawPath(oval(*h([(s*28,82)],72)[0],13,7),tin('#1a0d16'))
    for i,(x,y0,fs) in enumerate(((-118,-120,0),(104,-90,.45),(-150,10,.7),(134,30,.25))):    # suor
        if medo>.2: u=(t*.55+fs)%1;X,Y=h([(x,y0+110*u*u)],40)[0];a=min(1,u*6)*(1-u)**.4;c.drawPath(cur([(X,Y-18),(X+9,Y+4),(X,Y+13),(X-9,Y+4)]),tin('#bfe0ff',a=a));c.drawPath(oval(X-3,Y+4,2.6,4),tin('#ffffff',a=a))
    c.restore();c.restore();c.restore()

import sys as _s;_s.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/p7']
def pernas(c,f,passo,cor,som,sap,hx=80,hy=900,chao=1330,w=(150,112,96),parado=False,pele=None):
    """duas pernas com pé preso no chão; x=0 é o quadril"""
    from rico import pe,ik,rot
    L=(chao-57-hy)*.53
    for s,df,k in((1,.5,1),(-1,0.,0)):
        p,g=((np.array([s*70.,-57.]),0.) if parado else pe(f+df,passo));q=np.array([s*hx*.55,hy]);p=np.array([p[0]+s*24,chao+p[1]+(0 if k else 22)]);j,_=ik(q,p,L,L,1);cc,ss=(som,mistura(som,'#0a0714',.4)) if k else (cor,som)
        T_=[p+rot(np.array(v,float),g) for v in((-46,-6),(28,-14),(70,14),(128,26),(140,57),(-48,57))];forma(c,pol(T_),mistura(sap,'#0a0714',.35) if k else sap,[(pol([p+rot(np.array(v,float),g) for v in((-60,34),(150,40),(150,70),(-60,70))]),'#0d0915')],'#07050d',5,14)
        a=p+rot(np.array([0,2.]),g*.5);P=np.vstack([q+(j-q)*u for u in(0,.3,.6,.88)]+[j+(a-j)*u for u in(.12,.4,.7,1)]);forma(c,pol(tubo(P,[w[0],w[1],w[2]])),cc,[(pol(tubo(P-[w[1]*.42,0],[w[0]*.5,w[1]*.5,w[2]*.5])),ss)],'#07050d',5,12);traco(c,[j+[-34,10],j+[0,2],j+[30,8]],ss,6)
