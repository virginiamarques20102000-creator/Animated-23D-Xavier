"""inferno.py — demônio do inferno: chifres, couro queimado com brasa nas rachaduras, presas, garras e asas rasgadas"""
from base import *
from base import _r,_t,_P
from seres import lados
import corpo
CD,CDS,CDE,CDZ='#4c1216','#1c060d','#090207','#8a2c22'
OSSO,OSSOS='#8f785c','#35201f'
TIPO=1
def tema(n):
    """2 = carvão: couro cinza-preto, chifres retos e longos, segundo par de olhos na testa"""
    global TIPO,CD,CDS,CDE,CDZ
    TIPO=n
    if n==2: CD,CDS,CDE,CDZ='#3a2a2e','#160d13','#07040a','#7a4a40'
def brasa(c,P,w,t,s=0,f=1.):
    """rachadura com fogo por dentro"""
    k=cat(P,9);forma(c,pol(tubo(k,[w*.8,w*2.1,w*.5])),'#0c0206',(),None,1,0)
    if f>0: a=f*(.72+.28*math.sin(t*3.1+s*1.7));x=[p[0] for p in k];y=[p[1] for p in k];emite(c,lambda c:(c.drawPath(pol(tubo(k,[w*1.2,w*2.8,w])),_t('#ff3a10',a=.28*a)),c.drawPath(pol(tubo(k,[w*.4,w*1.15,w*.2])),_t('#ff6a1c',a=a)),c.drawPath(pol(tubo(k,[w*.1,w*.45,w*.05])),_t('#ffe08a',a=a))),(min(x)-30,min(y)-30,max(x)+30,max(y)+30))
def espinho(c,x,y,g,l,w,A,S):
    a=math.radians(g);u=np.array([math.cos(a),math.sin(a)]);n=np.array([-u[1],u[0]]);o=np.array([x,y],float);forma(c,pol([o-n*w,o+n*w,o+u*l*.6+n*w*.5+n*l*.06,o+u*l,o+u*l*.5-n*w*.35]),A,[(pol([o,o+n*w*1.4,o+u*l*.6+n*w*1.2,o+u*l]),S)],1,4,0)
def garraD(c,x,y,g,e,t,A,S,s=1,fecha=.35):
    """mão do demônio: dedos ossudos, nós saltados e unha de gancho"""
    c.save();c.translate(x,y);c.rotate(g);c.scale(e*s,e);U_=[]
    for i,(X,Y,a,l) in enumerate(((-52,20,-62,.72),(-36,-40,-24,.98),(-10,-54,-6,1.14),(18,-50,11,1.08),(42,-34,27,.90))):
        P=[(X*.55,Y*.3+14),(X,Y)];a0=a+5*math.sin(t*3.3+i*1.7);cv=(1 if i else -1)*(9+34*fecha)
        for j,q in enumerate((78,64,46)): r=math.radians(a0+cv*j-90);P.append((P[-1][0]+math.cos(r)*q*l,P[-1][1]+math.sin(r)*q*l))
        k=cat(P,17);F=[pol(tubo(k,[42,40,31,26,33,24,21,26,18])),oval(P[2][0],P[2][1],19,18),oval(P[3][0],P[3][1],15,14)];T_=corpo.une(*F);forma(c,T_,A,[(pol(tubo(k+[9,3],[20,18,14,16,12,10])),S)],1,4,0);[traco(c,[(P[j][0]-11,P[j][1]-5),(P[j][0]+1,P[j][1]-10),(P[j][0]+11,P[j][1]-4)],S,5) for j in(2,3)]
        u=k[-1]-k[-3];u=u/np.linalg.norm(u);n=np.array([-u[1],u[0]])*(1 if i else -1);z=k[-1]-u*12;h=.6+l*.5;forma(c,cur([z-n*13,z+u*40*h-n*12,z+u*88*h+n*10,z+u*118*h+n*42,z+u*70*h+n*24,z+u*26*h+n*15,z+n*13]),'#130a0e',[(pol([z-n*13,z-n*5,z+u*60*h+n*2,z+u*84*h+n*10,z+u*44*h-n*10]),'#7a6a5c')],1,3,0)
    forma(c,cur([(-34,66),(-54,30),(-52,-14),(-34,-46),(0,-58),(34,-46),(54,-12),(48,34),(34,70),(0,78)]),A,[(cur([(12,-56),(70,-40),(70,60),(16,84),(26,10)]),S)],1,4,0);[traco(c,[(X*.4,50),(X*.8,6),(X,-34)],S,8) for X in(-30,-9,14,34)];brasa(c,[(-22,40),(-6,14),(-14,-16)],4,t,1);c.restore()
def bracoD(c,O,J_,Mn,e,A=None,S=None,t=0.):
    A,S=A or CD,S or CDS
    """braço seco, com músculo em corda e espinho no cotovelo"""
    O,J_,Mn=[np.array(p,float) for p in(O,J_,Mn)];g=min(1.6,e);u=(J_-O)/(np.linalg.norm(J_-O)+1e-6)-(Mn-J_)/(np.linalg.norm(Mn-J_)+1e-6);u=u/(np.linalg.norm(u)+1e-6);espinho(c,J_[0]+u[0]*10,J_[1]+u[1]*10,math.degrees(math.atan2(u[1],u[0])),130*g,26*g,OSSO,OSSOS)
    P,U,d,n,w,p,som=corpo.anat((O,J_,Mn),np.array([(0,74,66),(.22,70,58),(.55,46,44),(.85,38,36),(1.,50,42),(1.22,54,40),(1.6,32,28),(1.88,25,24),(2.,31,30)]),(1.,g**.5,g),1,r=.20);forma(c,p,A,[(som,S)],1,6,0)
    if not M.aux:
        for z in(-.45,.05): traco(c,[P[i]+n[i]*w[i]*z for i in range(4,13,2)],S,7);traco(c,[P[i]+n[i]*w[i]*z for i in range(20,32,2)],S,7)
    i=int(len(P)*.72);brasa(c,[P[i-4]+n[i-4]*w[i-4]*.3,P[i]-n[i]*w[i]*.2,P[i+4]+n[i+4]*w[i+4]*.25],5,t,3)
def chifre(c,s,t,m_):
    """chifre de carneiro velho, torcido para cima e para a frente"""
    P=cat([(s*96,-250),(s*170,-370),(s*196,-520),(s*262,-660),(s*250,-820),(s*330,-960)],25) if TIPO==2 else cat([(s*120,-236),(s*236,-318),(s*352,-430),(s*388,-590),(s*318,-728),(s*214,-770)],25);W_=[120,108,92,70,42,6];forma(c,pol(tubo(P,W_)),m_('#33262a'),[(pol(tubo(P+[s*14+16,16],[56,50,42,32,18,3])),m_('#0f080d'))],1,8,0);d=np.gradient(P,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n=np.stack([-d[:,1],d[:,0]],1);w=np.interp(np.linspace(0,1,25),np.linspace(0,1,6),W_)/2
    if not M.aux: [traco(c,[P[i]-n[i]*w[i]*.92,P[i]+d[i]*13,P[i]+n[i]*w[i]*.92],m_('#0a0509') if i%2 else m_('#6a5450'),8 if i%2 else 5) for i in range(2,23)]
def asa(c,s,t,m_):
    """asa de couro rasgada, atrás do corpo"""
    v=26*math.sin(t*1.3);R=[(s*130,900),(s*420,360+v),(s*760,-140+v),(s*690,120+v)];T_=[(s*1080,420+v*1.6),(s*980,860+v),(s*760,1180),(s*470,1360)]
    forma(c,pol([(s*110,820),(s*420,350+v),(s*760,-150+v),(s*930,120+v),(s*1080,420+v*1.6),(s*960,500),(s*1000,640),(s*930,690),(s*980,860+v),(s*860,860),(s*850,1000),(s*760,1180),(s*660,1010),(s*600,1190),(s*470,1360),(s*380,1180),(s*200,1300)]),m_('#3a0c18'),[(pol([(s*110,900),(s*420,560),(s*800,260),(s*1080,440),(s*960,900),(s*470,1400),(s*200,1340)]),m_('#16040c'))],1,6,0)
    for p in T_: k=cat([(s*430,360+v),((s*430+p[0])/2+s*60,(360+p[1])/2-60),p],9);forma(c,pol(tubo(k,[40,24,8])),m_('#5a161c'),[(pol(tubo(k+[5,9],[18,10,3])),m_('#1c0610'))],1,4,0)
    k=cat([(s*120,860),(s*420,360+v),(s*760,-150+v)],11);forma(c,pol(tubo(k,[92,66,30])),m_('#5a161c'),[(pol(tubo(k+[8,14],[40,30,12])),m_('#1c0610'))],1,6,0);espinho(c,s*750,-130+v,-90+s*26,150,18,m_(OSSO),m_(OSSOS))
def demo(c,t,boca=.2,gira=0.,yaw=0.,fogo=1.,maos=None,corpo_=True,sil=0.,sorri=1.,asas=True,pe=1900.):
    """(0,0) = entre os olhos"""
    J=boca*330;m_=lambda k:mistura(k,'#050209',min(.93,sil));A,S,E,Z,O_,OS_=map(m_,(CD,CDS,CDE,CDZ,OSSO,OSSOS));r=math.sin(t*1.5);NG='#060105';F_=fogo*(1-.45*sil);c.save()
    if corpo_:
        if asas: [asa(c,s,t+s*.3,m_) for s in(-1,1)]
        for s in(-1,1):   # pernas de bode, joelho para fora, casco fendido
            h=max(pe,1750.);P=[(s*110,1440),(s*250,1440+(h-1440)*.38),(s*150,1440+(h-1440)*.70),(s*205,h-60)];k=cat(P,17);forma(c,pol(tubo(k,[190,176,130,84,72,80])),A,[(pol(tubo(k+[24,8],[90,80,60,38,34,40])),S)],1,7,0);[traco(c,[(k[j][0]-s*50,k[j][1]-20),(k[j][0]-s*20,k[j][1]+40),(k[j][0]-s*36,k[j][1]+90)],S,9) for j in(3,5,8)]
            forma(c,pol([(s*150,h-96),(s*254,h-96),(s*290,h),(s*212,h),(s*204,h-44),(s*196,h),(s*120,h)]),m_('#1a1014'),(),1,6,0)
        for s in(-1,1):   # espinhos dos ombros
            for i in range(4): espinho(c,s*(170+i*62),742-(i%2)*8+i*16+12*r,-90+s*(6+i*14),190-i*22,28,O_,OS_)
        forma(c,cur([(-84,300),(-104,520),(-150,690),(-300,730+12*r),(-404,820),(-398,960),(-318,1120),(-226,1400),(-190,1500),(-150,1570),(0,1600),(150,1570),(190,1500),(226,1400),(318,1120),(398,960),(404,820),(300,730+12*r),(150,690),(104,520),(84,300)]),A,[(cur([(10,300),(480,640),(500,1700),(20,1700),(70,1500),(6,800)]),S),(cur([(76,330),(520,700),(520,1700),(150,1700),(180,1500),(270,1100),(110,850)]),E)],1,8,0)
        [traco(c,[(s*x0,400),(s*x1,560),(s*x2,730)],S,13) for s in(-1,1) for x0,x1,x2 in((14,10,20),(52,60,110))]
        # peito aberto: costelas e fornalha por dentro
        pb=cur([(0,800),(110,850),(176,1000),(150,1200),(66,1380),(0,1430),(-66,1380),(-150,1200),(-176,1000),(-110,850)]);forma(c,pb,NG,(),1,7,0)
        F_>0 and emite(c,lambda c:(c.save(),c.clipPath(pb,skia.ClipOp.kIntersect,True),_r(c,0,1100,360,'#ff3a10',.85*F_*(.8+.2*math.sin(t*5))),[c.drawPath(cur([(x-34,1420),(x-30,1200+20*math.sin(t*6+i)),(x+10*math.sin(t*7+i),960-60*math.sin(t*5+i*2)),(x+28,1190),(x+34,1420)]),_t('#ffa030',a=.5*F_)) for i,x in enumerate((-90,-30,34,92))],c.restore()),(-190,780,190,1450))
        for i in range(5): y=880+i*104;[forma(c,pol(tubo(cat([(s*4,y+36),(s*96,y-22),(s*(206-i*16),y+34)],9),[26,34,16])),O_,[(pol(tubo(cat([(s*4,y+46),(s*96,y-10),(s*(206-i*16),y+46)],9),[12,16,8])),OS_)],1,5,0) for s in(-1,1)]
        forma(c,pol(tubo(cat([(0,820),(-4,1100),(3,1400)],9),[34,26,20])),O_,[(pol(tubo(cat([(8,820),(6,1100),(10,1400)],9),[14,12,9])),OS_)],1,5,0)
        for i,P in enumerate(([(-330,850),(-280,930),(-300,1010)],[(300,840),(250,900),(280,1000)],[(-110,1520),(-60,1600),(-90,1720)],[(100,1500),(130,1610),(90,1700)])): brasa(c,P,8,t,i,F_)
    c.translate(0,330);c.rotate(gira+2.4*noi(t*1.2,6));c.translate(yaw*50,-330)
    [chifre(c,s,t,m_) for s in(-1,1)]
    for s in(-1,1):   # orelhas pontudas, rasgadas
        forma(c,pol([(s*190,-60),(s*300,-150),(s*420,-250),(s*372,-120),(s*404,-96),(s*330,-20),(s*336,24),(s*204,70)]),A,[(pol([(s*204,-20),(s*380,-210),(s*330,-60),(s*220,40)]),E)],1,6,0)
    H_=[(0,-300),(90,-318),(176,-276),(226,-176),(236,-70),(262,20),(220,90),(204,190+J*.35),(168,320+J*.8),(96,432+J),(40,470+J),(0,452+J)]
    forma(c,cur(lados(H_)),A,[(cur([(30,-340),(340,-320),(340,500+J),(6,500+J),(110,300+J*.7),(90,110),(160,0),(80,-180)]),S),(cur([(180,-300),(340,-300),(340,500+J),(80,490+J),(170,270+J*.6),(150,110),(216,-20)]),E),(cur([(-262,30),(-150,96),(-110,150),(-130,270+J*.6),(-190,320+J*.6)]),S)],1,9,0)
    for x,y,l in((-60,-300,96),(0,-312,130),(60,-300,96)): espinho(c,x,y,-90+x*.22,l,24,O_,OS_)   # espinhos da testa
    for s in(-1,1): [espinho(c,s*(150-i*46),(350+J*.85)+i*44,90-s*(26-i*8),84+i*14,17,O_,OS_) for i in range(3)]   # queixo
    for i,P in enumerate(([(-40,-280),(-64,-210),(-36,-150),(-52,-96)],[(110,-264),(84,-206),(116,-160)],[(-206,60),(-160,130),(-178,210+J*.4)],[(200,70),(164,140),(186,220+J*.4)],[(-86,420+J),(-30,396+J),(20,430+J)])): brasa(c,P,8,t,i+5,F_)
    # olhos: fenda funda sob a testa pesada, íris de brasa e pupila de bode
    for s in(-1,1):
        X=s*104;ol=cur([(s*30,34),(s*44,-14),(s*106,-58),(s*184,-96),(s*196,-42),(s*160,22),(s*96,54)]);forma(c,ol,NG,(),1,8,0)
        if F_>0:
            q=.88+.12*math.sin(t*11+s);emite(c,lambda c,X=X,ol=ol,s=s:(_r(c,X,-14,210,'#ff2a08',.42*F_),c.save(),c.clipPath(ol,skia.ClipOp.kIntersect,True),c.clipPath(pol([(X-1,-60),(X+9,-14),(X-1,34),(X-11,-14)]),skia.ClipOp.kDifference,True),c.drawPath(oval(X+s*4,-14,46,40),_t('#ff2c08',a=F_*q)),c.drawPath(oval(X+s*2,-12,27,24),_t('#ff8c18',a=F_*q)),c.restore()),(X-215,-225,X+215,200))
            forma(c,cur([(X-5,-50),(X+7,-14),(X-3,28),(X-13,-12)]),'#0a0104',(),None,1,0)
            for j in range(3):   # fogo saindo do canto do olho
                a=cat([(s*(150+j*14),-52),(s*(204+j*16),-120-j*8),(s*(196+j*26)+10*math.sin(t*9+j),-200-j*20+14*math.sin(t*7+j*2))],7);emite(c,lambda c,a=a,j=j:c.drawPath(pol(tubo(a,[20-j*4,13,2])),_t(('#ff5a14','#ffa030','#ff3a10')[j],a=.6*F_*q)),(min(p[0] for p in a)-20,-270,max(p[0] for p in a)+20,-20))
        forma(c,cur([(s*4,26),(s*34,-36),(s*110,-92),(s*214,-142),(s*232,-86),(s*150,-60),(s*70,-12),(s*30,40)]),A if s<0 else S,[(cur([(s*20,30),(s*70,-20),(s*232,-90),(s*150,-56)]),E)],1,7,0);[traco(c,[(s*(30+i*36),-70-i*26),(s*(96+i*36),-118-i*22),(s*(160+i*20),-150-i*20)],E,9-i) for i in range(3)]
        traco(c,[(s*200,40),(s*150,64),(s*110,52)],E,9);traco(c,[(s*222,70),(s*160,110),(s*120,104)],E,8)
    if TIPO==2:   # segundo par de olhos, menor
        for s in(-1,1):
            ol=cur([(s*52,-176),(s*96,-214),(s*150,-222),(s*132,-184),(s*92,-160)]);forma(c,ol,NG,(),1,6,0)
            if F_>0: emite(c,lambda c,ol=ol,s=s:(_r(c,s*100,-190,110,'#ff2a08',.4*F_),c.save(),c.clipPath(ol,skia.ClipOp.kIntersect,True),c.drawPath(oval(s*102,-190,24,20),_t('#ff3a08',a=F_)),c.drawPath(oval(s*102,-190,11,12),_t('#ffa030',a=F_)),c.restore()),(s*100-120,-310,s*100+120,-70))
    forma(c,pol([(-46,112),(-34,66),(-12,42),(0,60),(12,42),(34,66),(46,112),(22,104),(0,86),(-22,104)]),NG,(),1,5,0);[traco(c,[(s*(20+i*12),30-i*16),(s*(44+i*16),14-i*14)],E,8) for s in(-1,1) for i in range(2)]
    # boca rasgada até a orelha
    k=sorri;bp=cur([(-226,52-26*k),(-172,128),(-90,146),(0,136),(90,146),(172,128),(226,52-26*k),(190,190+J*.45),(118,300+J*.95),(0,330+J),(-118,300+J*.95),(-190,190+J*.45)]);forma(c,bp,'#3a0410',[(cur([(-150,170+J*.2),(0,190+J*.1),(150,170+J*.2),(110,280+J*.8),(0,304+J*.9),(-110,280+J*.8)]),NG)],1,9,0);c.save();c.clipPath(bp,skia.ClipOp.kIntersect,True)
    F_>0 and emite(c,lambda c:(c.save(),c.clipPath(bp,skia.ClipOp.kIntersect,True),_r(c,0,300+J*.7,230,'#ff3208',.75*F_*(.35+boca)*(.85+.15*math.sin(t*13))),c.restore()),(-235,20,235,340+J))
    if boca>.22: q=min(1,(boca-.22)*3);L_=cat([(0,300+J*.75),(20*math.sin(t*3),270+J*.8),(46*math.sin(t*3.4),330+J+40*q),(70*math.sin(t*3.8),380+J+120*q)],13);
    for lado in(1,0):
        n=11
        for i in range(n):
            u=(i-(n-1)/2)/((n-1)/2);x=u*(196 if lado==0 else 164);G_=abs(i-5) in(2,4) if lado==0 else abs(i-5)==3;l=(118 if G_ else 62+22*math.sin(i*2.7+lado))*(1-.34*abs(u))+J*(.16 if G_ else .05);w=(21 if G_ else 15)*(1.1-.3*abs(u));y=(142-104*u*u*(.55+.45*k)) if lado==0 else 318+J-(150+J*.55)*u*u;g=1 if lado==0 else -1;tq=(9*math.sin(i*3.3+lado)-u*14)
            forma(c,cur([(x-w,y-30*g),(x+w,y-30*g),(x+w*.72+tq*.4,y+l*.5*g),(x+tq,y+l*g),(x+tq-3,y+l*g),(x-w*.72+tq*.4,y+l*.5*g)]),m_(('#cbb58a','#a48a5e','#bfa678')[i%3]),[(pol([(x+w*.1,y-120),(x+w*1.5,y-120),(x+w*1.5,y+190),(x+w*.1,y+190),(x+tq,y+l*g)]),m_('#54302a')),(pol([(x-w*1.5,y-34*g),(x+w*1.5,y-34*g),(x+w*1.5,y+2*g),(x-w*1.5,y+2*g)]),m_('#6a141c'))],1,4,0)
    for i in range(6): x=-140+i*56;traco(c,[(x,130),(x+9*math.sin(t*2+i),200+J*.5),(x+5,310+J)],m_('#a8606a'),5)
    c.restore()
    if boca>.22: forma(c,pol(tubo(L_,[70,64,44,10])),m_('#8a1a2c'),[(pol(tubo(L_+[12,4],[26,26,18,4])),m_('#3a0814'))],1,6,0)
    for s in(-1,1): [traco(c,[(s*(210-i*8),46+i*28),(s*(236-i*8),18+i*36)],E,9) for i in range(4)]
    for i in range(4): x=-90+i*58;l=60+60*((t*.7+i*.3)%1);traco(c,[(x,300+J),(x+2,330+J+l)],m_('#c87a6a'),4)   # baba
    c.restore()
    if maos:
        for (x,y,g,e),s in zip(maos,(-1,1)): bracoD(c,(s*340,850),(s*(abs(x)*.75+270),(y+900)/2+330),(x,y+70*e),e,A,S,t);garraD(c,x,y,g,e*1.25,t,A,S,s)
    if corpo_ and F_>.2: emite(c,lambda c:[(lambda u,x:_r(c,x+50*math.sin(t*2+i),700-1500*u,14*(1-u)+4,'#ff7a28',.9*(1-u)*F_))((t*.23+i*.137)%1,-420+((i*197)%840)) for i in range(16)],(-520,-900,520,720))
