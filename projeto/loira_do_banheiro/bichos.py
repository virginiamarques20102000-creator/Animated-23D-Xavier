"""bichos.py — a Loira (professora) e a coisa da última porta"""
from elenco import *
import elenco
from elenco import _r,_t,_P
def _pt(c,P,cor,e): traco(c,P,cor,e)
def loira(c,t,yaw=0.,pit=0.,boca=0.,ab=.8,ox=0.,oy=0.,costas=0,maos=None,gira=0.,hum=0.,medo=.6,choro=0.,anda=None,tipo='aberta',sil=0.,vento=0.):
    """(0,0)=olhos; pés em y=1500; hum 0 = morta, 1 = gente"""
    mx=lambda a,b:mistura(mistura(a,b,hum),'#05040c',sil);A=mx('#8ea39c','#d09a78');S=mx('#3d5464','#8f5240');E=mx('#121a26','#4a262a');Z=mx('#e6fff0','#ffe2c4');CB=mx('#cc9450','#dcae54');CS=mx('#6a4024','#96642a');CE=mx('#2e1d12','#5a3818');CZ=mx('#ffdca0','#fff0b8');VS=mx('#a9b4ac','#cfc8ba');VV=mx('#475c70','#8c7f88');VE=mx('#263448','#6a5a70')
    jw=boca*62;w=lambda a,s=0.:(9+22*vento)*math.sin(t*1.9+a+s)+5*math.sin(t*3.7+a*2);tr=medo*2.4;c.save();c.translate(tr*math.sin(t*41),tr*math.sin(t*35));br=9*math.sin(t*3.1);bq=2.*noi(t*.8,5);c.translate(0,1500);c.rotate(bq+(2.5*math.sin(6.283*anda) if anda is not None else 0));c.translate(0,-1500)
    for s in(-1,1):
        f=6.283*(anda or 0)+(0 if s>0 else math.pi);up=max(0,math.sin(f)) if anda is not None else 0;Y=1450-120*up;membro(c,[(s*62,1100),(s*66,1280),(s*64,Y)],[96,80,58],A,S);forma(c,cur([(s*64-34,Y-20),(s*64+34,Y-20),(s*64+46,Y+34),(s*64+30,Y+54),(s*64-30,Y+54),(s*64-46,Y+34)]),A,[(cur([(s*64+4,Y-20),(s*64+60,Y-20),(s*64+60,Y+60),(s*64+10,Y+60)]),S)],1,3,0)
    def massa(front):
        P=[(0,-262),(120,-232),(206,-120),(226,40),(246+w(1),300),(262+w(2),560),(236+w(3),760)];I=[(200,900),(150,770),(112,960),(60,800),(14,980),(-40,810),(-92,950),(-140,780),(-200,900)];L_=[(-236+w(4),760),(-262+w(5),560),(-246+w(6),300),(-226,40),(-206,-120),(-120,-232)]
        forma(c,cur(P+[(x+w(i*.7,1),y+w(i)) for i,(x,y) in enumerate(I)]+L_),CB if front else CS,[(cur([(70,-260),(300,-200),(340,900),(120,1000),(150,400),(120,0)]),CS if front else CE)],1,5,0)
        for i in range(13): x=-200+i*33;traco(c,[(x*.55,-215+abs(x)*.35),(x*1.0+14*math.sin(i*2.1),20),(x*1.12+w(i*.5)-16*math.sin(i*1.7),260),(x*1.10+w(i*.5)+18*math.sin(i*2.9),520),(x*1.0+w(i*.5,1),800+34*(i%3))],(CS,CE,CZ)[i%3] if front else CE,(7,6,8)[i%3])
    if not costas: massa(0)
    h=[(330,1330),(262,1290),(226,1372),(160,1300),(108,1380),(40,1310),(-30,1376),(-98,1304),(-160,1370),(-226,1296),(-330,1340)];h=[(x+w(i*.6)*1.3,y+w(i)*.4) for i,(x,y) in enumerate(h)]
    forma(c,cur([(-76,196),(-168,232-br),(-206,350),(-160,600),(-176,790)]+h[::-1]+[(176,790),(160,600),(206,350),(168,232-br),(76,196)]),VS,[(cur([(50,190),(300,220),(420,1400),(120,1420),(150,900),(96,560)]),VV),(cur([(-400,1180),(-200,1120),(0,1190),(200,1110),(420,1180),(420,1440),(-420,1440)]),mistura(VV,'#4a4630',.35)),(cur([(150,260),(300,260),(420,1400),(260,1400),(210,900)]),VE)],1,5,0)
    for x in(-120,-50,30,96): traco(c,[(x*.9,640),(x*1.25,900),(x*1.7+w(x*.01),1240)],VV,9)
    forma(c,cur([(-166,596),(0,622),(166,596),(170,648),(0,676),(-170,648)]),VV,(),1,3,0)
    def bracos():
        if not maos: return
        for i,s in enumerate((-1,1)):
            if maos[i] is None: continue
            mx_,my_,g=maos[i];O=np.array([s*172.,330.]);Mn=np.array([mx_+6*noi(t*2,i),my_+7*noi(t*2.3,i+4)]);d=Mn-O;L=max(1,np.linalg.norm(d));n=np.array([-d[1],d[0]])/L;hh=math.sqrt(max(0,max(250,L*.53)**2-L*L/4));J=max([O+d/2+n*hh*z for z in(1,-1)],key=lambda p:p[1]+.6*s*p[0]);a=Mn-J;a=a/np.linalg.norm(a)
            corpo_=__import__('corpo');dm=a*.45+np.array([math.sin(math.radians(g or 0)),-math.cos(math.radians(g or 0))])*.55;corpo_.mao(c,Mn,dm/np.linalg.norm(dm),.92,A,S,s,0.,1.)
            k_,p_=corpo_.tubos([J-a*24,(J+Mn)/2,Mn+a*6],[36,34,23]);forma(c,p_,A,[(pol(tubo(k_+np.array([13,4]),[20]*len(k_))),S)],1,4,2);k_,p_=corpo_.tubos([O,(O+J)/2,J,J+a*52],[50,46,44,58]);forma(c,corpo_.une(p_,oval(O[0],O[1]+4,42,40)),VS,[(pol(tubo(k_+np.array([24,6]),[34]*len(k_))),VV)],1,4,3);traco(c,[J-n*30,J+n*4,J+n*24-a*12],VV,6)
    if costas:
        bracos();c.save();c.translate(0,210);c.rotate(gira);c.translate(0,-210);massa(1);c.restore();c.restore();return
    forma(c,cur([(-48,120),(48,120),(58,220),(70,250),(0,312),(-70,250),(-58,220)]),A,[(cur([(-60,150),(80,120),(90,320),(14,320),(-40,200)]),S)],1,3,0);[traco(c,[(s*16,300),(s*80,262),(s*140,258)],S,7) for s in(-1,1)]
    c.save();c.translate(0,210);c.rotate(gira+2.2*noi(t*1.1,3));c.translate(0,-210);h=lambda P,d=30:vira(P,yaw,pit,d)
    forma(c,cur(h(lados([(0,-206),(88,-188),(136,-112),(138,-10),(120-10*(1-hum),86),(84,168+jw*.6),(38,218+jw),(0,230+jw)]),14)),A,[(cur(h([(34,-220),(180,-190),(190,200),(50,260+jw),(92,120),(74,-20)],20)),S),(cur(h([(112,-160),(190,-140),(190,180),(92,230+jw),(128,40)],14)),E)],1,5,0)
    g_=1-hum
    for s in(-1,1):
        x,y=h([(s*60,-6)],44)[0]
        if g_>.05 and not M.aux: c.drawPath(cur([(x-62,y-6),(x-30,y-46),(x+20,y-50),(x+60,y-10),(x+50,y+44),(x+6,y+72),(x-42,y+48)]),_t(E,a=.95*g_));c.drawPath(cur([(x-46,y),(x-10,y-34),(x+42,y-8),(x+20,y+44),(x-30,y+34)]),_t('#05060c',a=.92*g_))
        olhoV(c,x,y,40,28,max(.03,ab),ox,oy,mx('#c8ecf4','#4a8a5a'),A,mistura(S,E,.6*g_),1+.35*medo,0.)
        if ab>.2 and g_>.3: emite(c,lambda c,x=x,y=y:(_r(c,x+ox*16,y+oy*9,84,'#8ae6ff',.30*g_),c.drawPath(oval(x+ox*16,y+oy*9,6,7),_t('#ffffff',a=g_))),(x-150,y-150,x+150,y+150))
        traco(c,h([(s*28,-64-22*medo),(s*62,-72-6*medo),(s*106,-52+12*medo)],50),CS,10);[traco(c,[(x+s*(18+i*11),y-26*ab-2),(x+s*(26+i*14),y-42*ab-4)],'#0c060c',5) for i in range(3)]
        if choro>0:
            for j in(0,.5):
                u=(t*.55+j+(s>0)*.27)%1;X,Y=h([(s*(66+10*u),30+150*u)],36)[0];traco(c,[(X-s*4,y+30),(X,Y)],mx('#101420','#e8f4ff'),6*choro);emite(c,lambda c,X=X,Y=Y:(_r(c,X,Y,26,'#cfeaff',.5*choro),c.drawPath(oval(X,Y,6,9),_t('#ffffff',a=.9*choro))),(X-26,Y-26,X+26,Y+26))
    if g_>.4:
        for q_ in([(-96,-150),(-70,-110),(-88,-70)],[(100,60),(74,96),(88,140),(66,170)],[(-104,70),(-78,104),(-84,136)],[(30,-170),(20,-130),(38,-104)]): traco(c,h(q_,40),E,5)
    traco(c,h([(-10,-4),(-17,34),(-34,66),(-30,86)],62),mistura(S,'#180a14',.5),6);traco(c,h([(34,62),(30,86),(0,96),(-26,88)],62),mistura(S,'#180a14',.6),6);forma(c,cur(h([(6,-24),(44,20),(44,90),(6,98),(16,50)],60)),S,(),None,1,0)
    for s in(-1,1):
        X,Y=h([(s*17,84)],62)[0];c.drawPath(oval(X,Y,10,8),tin('#120810'))
        if g_>.15: forma(c,cur([(X-14*g_,Y-8),(X,Y-15*g_),(X+15*g_,Y-6),(X+17*g_,Y+16*g_),(X+4,Y+30*g_),(X-13*g_,Y+20*g_)]),'#f4f0e4',[(cur([(X+2,Y-10),(X+20,Y-8),(X+20,Y+32),(X+4,Y+32)]),'#a8a8ac')],1,3,0)
    by=140;g=jw*.95;wd=44+8*boca;u=9*medo;forma(c,cur(h([(-wd-8,by+u),(-wd*.4,by-13),(0,by-7),(wd*.4,by-13),(wd+8,by+u),(wd*.6,by+g+15),(0,by+g+20),(-wd*.6,by+g+15)],50)),mx('#4a3a50','#c05a5a'),(),1,3,0);inn=cur(h([(-wd,by+u),(-wd*.4,by-2),(wd*.4,by-2),(wd,by+u),(wd*.55,by+g+4),(-wd*.55,by+g+4)],50));forma(c,inn,'#0c0208',(),None,1,0)
    if g>5: c.save();c.clipPath(inn,skia.ClipOp.kIntersect,True);[forma(c,cur(h([(x-7,by-12),(x+7,by-12),(x+6,by+12),(x-6,by+12)],50)),mx('#c8c4a8','#f4eee0'),(),1,2,0) for x in range(-42,43,14)];c.restore()
    c.restore();c.save();c.translate(0,210);c.rotate(gira*.8);c.translate(yaw*18,-210)   # cortina de cabelo molhado
    for s in(-1,1):
        forma(c,cur([(s*4+yaw*20,-206),(s*66+yaw*14,-176),(s*122,-70),(s*(134-10*g_),90),(s*150+w(s),330),(s*128+w(s,1),640),(s*176+w(s,1.4),700),(s*214+w(s,2),620),(s*236+w(s,1),300),(s*222,0),(s*192,-160),(s*96,-256),(s*4,-270)]),CB,[(cur([(s*150,-240),(s*250,-200),(s*280,700),(s*176,720),(s*200,300),(s*180,-40)]),CS)],1,5,0)
        for i,(x,cc) in enumerate(((150,CZ),(170,CS),(196,CZ),(212,CE))): traco(c,[(s*(20+i*18),-236+i*8),(s*x,-60),(s*(x+10)+w(i),260),(s*(x-4)+w(i,1),600)],cc,(9,6,6,6)[i])
    if g_>.3: k=w(3);traco(c,[(16,-236),(-24,-120),(-8,20),(-46+k,170),(-20+k,330)],CB,13);traco(c,[(30,-230),(70,-90),(44,60),(70+k,230)],CS,8);traco(c,[(12,-236),(-28,-120),(-12,20),(-50+k,170)],CZ,4)
    c.restore();bracos();c.restore()
CA_,CSo,CEs,CZa='#97808a','#4d3450','#1d0f26','#e8c8c4'
def bocaG(c,t,J,larg,fund=1.,olhos=0.,k=9,s0=0):
    """arcada enorme de dentes de gente, gengiva e, lá dentro, dois olhos"""
    f=lambda u:46*(1-u*u)*1.6;P=[(-larg,-70),(-larg*.6,10),(0,36),(larg*.6,10),(larg,-70)];Q_=[(larg*.94,-40+J*.35),(larg*.62,60+J*.86),(0,96+J),(-larg*.62,60+J*.86),(-larg*.94,-40+J*.35)];bp=cur(P+Q_);forma(c,bp,'#5a1026',[(cur([(-larg*.8,-20+J*.2),(0,60+J*.12),(larg*.8,-20+J*.2),(larg*.6,40+J*.7),(0,70+J*.86),(-larg*.6,40+J*.7)]),'#0a0208')],1,8,0)
    c.save();c.clipPath(bp,skia.ClipOp.kIntersect,True)
    if olhos>.02:
        emite(c,lambda c:(c.save(),c.clipPath(bp,skia.ClipOp.kIntersect,True),_r(c,0,60+J*.5,larg*.9,'#ff2a3a',.30*olhos*fund),c.restore()),(-larg,-80,larg,120+J))
        for s in(-1,1): olhoV(c,s*larg*.24,46+J*.46,larg*.15,larg*.11,olhos,.6*math.sin(t*2.6),.2*math.sin(t*3.3),'#5a3418','#1a0810','#1a0810',1.2)
    for lado in(0,1):
        for i in range(k):
            u=(i-(k-1)/2)/((k-1)/2);x=u*larg*.90;wd=larg/k*.94*(1.1-.32*abs(u))
            if lado==0: y=30-92*u*u;l=(84-26*abs(u)+10*math.sin(i*2.3))*(1+J*.0006);Pq=[(x-wd,y-30),(x+wd,y-30),(x+wd*.9,y+l*.8),(x+wd*.5,y+l),(x-wd*.5,y+l),(x-wd*.9,y+l*.8)]
            else: y=92+J-(120+J*.62)*u*u;l=(70-22*abs(u)+9*math.cos(i*1.9));Pq=[(x-wd,y+34),(x+wd,y+34),(x+wd*.9,y-l*.8),(x+wd*.5,y-l),(x-wd*.5,y-l),(x-wd*.9,y-l*.8)]
            forma(c,cur(Pq),('#e2d2a4','#d2bc88','#ecdfba')[i%3],[(pol([(x+wd*.2,y-140),(x+wd*1.2,y-140),(x+wd*1.2,y+140),(x+wd*.2,y+140)]),'#8a6a4a')],1,4,0);forma(c,oval(x,y-22 if lado==0 else y+26,wd*1.1,24),'#9a2c46',(),None,1,0)
    for i in range(5):
        x=(-.7+i*.35)*larg;y0=40-60*(x/larg)**2;y1=y0+J*(.5+.4*math.sin(i*2.+t*.7))+30;traco(c,[(x,y0+40),(x+6*math.sin(t*2+i),(y0+y1)/2+30),(x+3,y1+30)],'#c8b8a8',6)
    c.restore()
def coisa(c,t,boca=.2,gira=0.,yaw=0.,olhos=1.,maos=None,corpo=True,abre=1.):
    """(0,0) = centro da cara sem olhos"""
    J=boca*430;A,S,E,Z=CA_,CSo,CEs,CZa;r=math.sin(t*1.6)
    if corpo:
        for s in(-1,1): membro(c,[(s*120,1000),(s*420,900+16*r),(s*620,1300),(s*540,2100)],[200,170,130,100],A,S)
        forma(c,cur([(-120,240),(-150,560),(-190,800),(-480,900+14*r),(-420,1300),(-300,1900),(-360,2900),(360,2900),(300,1900),(420,1300),(480,900+14*r),(190,800),(150,560),(120,240)]),A,[(cur([(30,240),(500,800),(500,2900),(60,2900),(150,1700),(40,900)]),S),(cur([(110,240),(520,860),(520,2900),(230,2900),(280,1500),(130,900)]),E)],1,7,0)
        for i in range(7):
            y=1010+i*130;[forma(c,pol(tubo(cat([(s*20,y),(s*170,y-46),(s*(330-i*16),y+60)],9),[12,22,8])),mistura(A,Z,.2),[(pol(tubo(cat([(s*20,y+12),(s*170,y-34),(s*(330-i*16),y+70)],9),[6,12,5])),S)],1,4,0) for s in(-1,1)]
        for i,(x,y,e,g) in enumerate(((-40,560,.24,-14),(56,720,.20,16),(-60,870,.26,8),(210,1010,.24,-22),(-240,1060,.28,18),(30,1130,.34,-4))):   # bocas menores repetem a fala
            c.save();c.translate(x,y);c.rotate(g);c.scale(e,e);bocaG(c,t,40+300*boca*(.5+.5*math.sin(t*17+i*1.7)),270,0.,0.,7);c.restore()
    c.save();c.translate(0,300);c.rotate(gira+2*noi(t*1.2,6));c.translate(yaw*46,-300);q=J
    forma(c,cur(lados([(0,-560),(150,-540),(276,-430),(326,-250),(318,-60),(334,60),(312,180+q*.35),(236,330+q*.86),(110,410+q),(0,424+q)])),A,[(cur([(60,-580),(420,-560),(420,460+q),(30,470+q),(210,260+q*.6),(230,-60),(150,-360)]),S),(cur([(250,-520),(420,-500),(420,470+q),(150,470+q),(290,200),(300,-140)]),E)],1,8,0)
    for s in(-1,1):   # olhos costurados
        forma(c,cur([(s*60,-190),(s*140,-236),(s*236,-196),(s*216,-110),(s*140,-84),(s*76,-120)]),S,[(cur([(s*80,-170),(s*150,-206),(s*220,-180),(s*140,-150)]),E)],None,1,0);traco(c,[(s*62,-150),(s*140,-140),(s*234,-160)],'#1a0a14',11);[traco(c,[(s*(84+i*32),-176+6*(i%2)),(s*(80+i*34),-114)],'#0e060c',8) for i in range(5)]
        [traco(c,[(s*(40+i*26),-300-i*18),(s*(120+i*30),-330-i*20),(s*(210+i*16),-290-i*14)],S,8) for i in range(4)]
        traco(c,[(s*290,-60),(s*250,30),(s*300,110+q*.2)],E,12);[traco(c,[(s*(300-i*20),40+i*60+q*.3),(s*(250-i*30),70+i*76+q*.5)],S,9) for i in range(3)]
    forma(c,cur([(-26,-20),(0,-50),(26,-20),(34,24),(0,6),(-34,24)]),E,(),1,4,0)
    c.save();c.translate(0,120);bocaG(c,t,J,290,1.,olhos*min(1,boca*2.2),9);c.restore()
    for i in range(15): x=-230+i*33;l=260+190*abs(math.sin(i*2.7));v=16*math.sin(t*1.7+i);y=-500+x*x*.0052;traco(c,[(x*.8,y-20),(x*1.24,y+l*.4),(x*1.32+v,y+l)],'#0c070e',10-(i%3)*2)
    emite(c,lambda c:[c.drawPath(cur([(x,y),(x+w_,y-10),(x+w_*1.4,y+30),(x+w_*.8,y+14)]),_t('#ffffff',a=.55)) for x,y,w_ in((-190,-440,60),(-270,-250,30),(-60,-500,50))],(-300,-560,120,-180))
    c.restore()
    if maos:
        for (x,y,g,e),s in zip(maos,(-1,1)): membro(c,[(s*430,960),(s*(abs(x)+240),(y+900)/2+160),(x,y+60*e)],[130,96,76*min(1.5,e)],A,S);garra(c,x,y,g,e*1.9,abre,t,A,S,.25,-s)
if __name__=='__main__':
    from motor import *
    cm=Cam3(0,-900,-900);q=Q(cm);R=[]
    def cena(fn,cy,cz,**k):
        q=Q(Cam3(0,cy,cz));q.amb=(.12,.16,.2);q.neb=('#0b1a24',9000.);q.lz((-700,-2200,200),'#c8ffe8',1.6,3200);q.lz((700,-1000,300),'#ff4a50',1.1,2400);q.teto=.8;M.fil='#7affd8'
        def m(q): q.plano('lparede',(-2500,-3500,2200),(1,0,0),(0,1,0),5000,5000);q.bb(0,-1500,1000,1,fn,t=1.3,**k)
        return cv2.resize(fim(revela(q,m),0),(420,747),interpolation=cv2.INTER_AREA)
    v=[cena(loira,-820,-250,maos=[(-190,760,170),(190,760,-170)]),cena(loira,-1490,520,boca=.4,yaw=.2),cena(loira,-820,-250,costas=1,maos=[(-240,-60,0),(240,-60,0)]),cena(loira,-1490,520,hum=1.,boca=.2,choro=1.,ab=.7),cena(coisa,-1250,-450,boca=.25,maos=[(-520,300,-20,1.),(520,200,20,1.)]),cena(coisa,-1360,250,boca=.75)]
    cv2.imwrite('/tmp/claude-0/s/651813703852/scratchpad/k29/x.jpg',np.hstack(v))
