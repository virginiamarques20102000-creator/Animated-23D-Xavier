"""qdela.py — o quarto do Caio e a "cortina" que é o cabelo dela"""
import sys;sys.path.insert(0,'@RAIZ@/k29')
from base import *
from base import _r,_t,_P
from casa import *
from motor import _tin
import elenco,corpo
AL=2900.;X0,X1,Z1=-2250.,2050.,2900.
def ret(x0,y0,x1,y1): return pol([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
HX,HZ=-560.,120.          # onde ela está pendurada
CB,CB2,CB3='#4e1a34','#240c1c','#94385e'
def cabelo(c,T,L=1750.,w=330.,v=1.,topo=0.,k0=0):
    """o cabelo dela pendurado do teto: de longe, uma cortina escura; origem no alto"""
    sw=lambda y,s=0:v*(26*math.sin(T*.9+y*.0016+s)+12*math.sin(T*1.7+y*.003+s*2))*(y/1750)**1.3
    n=9;P=[(-w*.55,topo)]+[(-w*(.62+.40*math.sin(y/L*1.7))+sw(y),y) for y in np.linspace(L*.2,L*.86,4)]
    pt=[];r=random.Random(4+k0)
    for i in range(n): x=-w+2*w*(i+.5)/n;y=L*(1+r.uniform(-.10,.07));pt+=[(x+sw(y,i*.2),y),(x+w/n+sw(L*.86),L*r.uniform(.80,.88))]
    R=[(w*(.62+.40*math.sin(y/L*1.7))+sw(y),y) for y in np.linspace(L*.86,L*.2,4)]+[(w*.55,topo)]
    pp=pol(P+pt[:-1]+R);M.aux or c.drawPath(pp,_tin(TINTA,13))
    forma(c,pp,CB,[(cur([(w*(-.75+j*.42),topo),(w*(-.62+j*.42),topo),(w*(-.60+j*.46)+sw(L*.5),L*.5),(w*(-.66+j*.44)+sw(L),L*1.05),(w*(-.86+j*.44)+sw(L),L*1.05),(w*(-.84+j*.46)+sw(L*.5),L*.5)]),CB2,0) for j in range(5)],None,6,26)
    if M.aux: return
    for i in range(30):
        x=w*(-.93+1.86*i/29);s=r.uniform(0,3);l=L*r.uniform(.72,.97);a=.55+.45*math.sin(i*2.1);traco(c,[(x*.62,topo+r.uniform(0,40)),(x*.95+sw(l*.4,s),l*.4),(x*1.0+sw(l*.75,s),l*.75),(x*.97+sw(l,s),l)],mistura(CB2,CB3,a*.75) if i%3 else mistura(CB3,'#8a6ab0',.35),5+3*(i%3==0))
PELE,PS,PE,PZ='#848a9c','#3c3b5a','#1a1730','#b8c0cc'
def bracoL(c,O,J,Mn,e=1.,s=1,t=0.,sil=0.):
    """braço comprido de aranha, dedo fino, unha preta"""
    m_=lambda k:mistura(k,'#07060e',min(.96,sil));K=cat([O,((O[0]+J[0])/2+s*10,(O[1]+J[1])/2),J,((J[0]+Mn[0])/2,(J[1]+Mn[1])/2),Mn],17);W=[62,56,50,46,44,42,42,46,52,48,42,38,36,34,32,32,34];p=pol(tubo(K,[w*e for w in W]));g=math.atan2(Mn[1]-J[1],Mn[0]-J[0])
    for i,(a,l) in enumerate(((-.62,230),(-.26,300),(.02,325),(.28,300),(.75,205))):
        a=g+a*(1+.10*math.sin(t*3+i));q=[(Mn[0],Mn[1]),(Mn[0]+math.cos(a)*l*.42*e,Mn[1]+math.sin(a)*l*.42*e),(Mn[0]+math.cos(a+.20*s)*l*.76*e,Mn[1]+math.sin(a+.20*s)*l*.76*e),(Mn[0]+math.cos(a+.34*s)*l*e,Mn[1]+math.sin(a+.34*s)*l*e)];k=cat(q,11);forma(c,pol(tubo(k,[z*e for z in(24,25,20,18,23,18,16,18,14,11,6)])),m_(PELE),[(pol(tubo(k+[7*e,5*e],[10*e]*11)),m_(PS))],1,4,0)
        u=k[-1]-k[-4];u=u/np.linalg.norm(u);n=np.array([-u[1],u[0]]);b=k[-2];forma(c,pol([tuple(b+n*11*e),tuple(b+u*62*e),tuple(b-n*11*e)]),m_('#17101c'),(),1,3,0)
    forma(c,p,m_(PELE),[(pol(tubo(K+[17*e,12*e],[w*.55*e for w in W])),m_(PS))],1,6,0)
    if not M.aux: [traco(c,[tuple(K[i]+[-8*e,0]),tuple(K[i+3]+[-4*e,2])],m_(PE),4*e) for i in(3,10)]
def fio(c,P,w,cor,cs=None):
    k=cat(P,11);M.aux or c.drawPath(pol(tubo(k,[max(6,z) for z in(w*.2+6,w+9,w+9,w+9,w+8,w+8,w*.9+7,w*.8+6,w*.6+5,w*.4+4,3)])),_tin(TINTA));forma(c,pol(tubo(k,[w*.2,w*.85,w,w,w,w*.95,w*.85,w*.7,w*.5,w*.3,1.5])),cor,(),None,1,0);cs and traco(c,[tuple(p) for p in k[1:9:2]],cs,max(3,w*.22))
def ela(c,t,boca=0.,olho=1.,ab=1.,yaw=0.,sil=0.,cab=1.,corpo_=True,L=1500.,treme=0.,braco=None,ox=0.,oy=0.,cai=0.):
    """desenhada de pé; no quarto entra girada 180 graus. cai=0: cabelo para cima (ela pendurada); cai=1: cabelo caído na cara"""
    m_=lambda k:mistura(k,'#07060e',min(.96,sil));A,S,E,Z=[m_(k) for k in(PELE,PS,PE,PZ)];J=boca*400;C1,C2,C3=[m_(k) for k in('#2c1120','#170a13','#6e2c4a')];r=random.Random(8)
    if not cai: c.save();c.scale(1,-1);c.translate(0,120);cabelo(c,t,L,300,1.,0.);c.restore()
    else: [fio(c,[(s*(60+i*15),-230+i*14),(s*(170+i*22)+14*math.sin(t*9+i),60),(s*(190+i*30)+30*math.sin(t*8+i),520),(s*(150+i*44)+44*math.sin(t*7+i),980+60*(i%3))],44-i*2,C2 if i%2 else C1,C3) for i in range(6) for s in(-1,1)]
    if cai: M.aux or c.drawPath(cur([(-150,330),(-212,120),(-206,-120),(-130,-282),(0,-326),(130,-282),(206,-120),(212,120),(150,330)]),_tin(TINTA,14));forma(c,cur([(-150,330),(-212,120),(-206,-120),(-130,-282),(0,-326),(130,-282),(206,-120),(212,120),(150,330)]),C1,[(cur([(40,-340),(230,-300),(230,80),(120,80),(130,-160)]),C2)],None,1,0)
    if corpo_:   # pescoço torcido, tendões, camisola rasgada
        nk=cat([(0,170+J*.35),(26*math.sin(t*2),400),(0,650)],11);forma(c,pol(tubo(nk,[66,58,52,50,48,48,50,56,64,78,96])),A,[(pol(tubo(nk+[26,0],[40]*11)),S)],1,6,0)
        if not M.aux: [traco(c,[(x,230),(x*.5+10,420),(x*1.5,640)],E,8) for x in(-34,-12,14,34)]
        forma(c,cur([(-90,610),(-300,690),(-390,840),(-330,1500),(330,1500),(390,840),(300,690),(90,610)]),m_('#8f8aa6'),[(cur([(40,600),(480,680),(480,1520),(60,1520),(150,900)]),m_('#3a3658'))],1,7,0);M.aux or [traco(c,[(x,740+abs(x)*.2),(x*1.1,1100),(x*.9,1480)],m_('#3a3658'),9) for x in(-250,-120,-20)]
    if braco: [bracoL(c,*b,1.15,s,t,sil) for s,b in zip((-1,1),braco) if b]
    c.save();c.translate(yaw*26+treme*7*math.sin(t*59),treme*6*math.sin(t*51))
    # caveira comprida, um lado mais baixo que o outro, bochecha funda
    F=[(0,-262),(84,-244),(140,-170),(148,-70),(116,10),(126,66),(96,150+J*.22),(78,236+J*.66),(44,296+J),(-4,306+J),(-50,290+J),(-82,226+J*.62),(-92,150+J*.22),(-134,70),(-120,6),(-150,-66),(-140,-172),(-84,-244)]
    forma(c,cur(F),A,[(cur([(36,-290),(260,-260),(260,330+J),(0,330+J),(60,200+J*.6),(50,90),(84,10),(48,-120)]),S),(cur([(120,-250),(260,-230),(260,320+J),(70,330+J),(104,140+J*.4),(102,20)]),E),(cur([(-160,40),(-104,60),(-74,150+J*.3),(-88,250+J*.6),(-170,260+J)]),S)],1,8,0)
    if not M.aux:
        for p in([(-150,-90),(-118,-76),(-126,-40)],[(-60,-240),(-74,-196),(-50,-160),(-62,-128)],[(-30,-230),(-24,-190),(-40,-150)],[(70,-236),(60,-190),(78,-150)],[(-20,240+J),(-34,200+J*.9),(-22,170+J*.9)]): traco(c,p,m_('#3a2f6a'),4)
        [traco(c,[(-100,-150+i*22),(-40,-134+i*24),(-8,-112+i*26)],S,6) for i in range(3)];[traco(c,[(100,-146+i*22),(44,-132+i*24),(12,-112+i*26)],E,6) for i in range(3)]
    # olhos leitosos, sem pupila, no fundo de buracos tortos
    for s in(-1,1):
        x,y=s*66,-26+(12 if s>0 else 0);q=1.14 if s>0 else .94
        forma(c,cur([(x-s*58,y+26),(x-s*44,y-22*q),(x+s*10,y-58*q),(x+s*66,y-44*q),(x+s*70,y+14),(x+s*40,y+64*q),(x-s*16,y+66*q)]),mistura(S,E,.8),(),None,1,0)
        forma(c,cur([(x-s*46,y+26),(x-s*26,y-10*q),(x+s*18,y-38*q),(x+s*56,y-30*q),(x+s*54,y+14),(x+s*22,y+42*q),(x-s*18,y+46*q)]),m_('#07040a'),(),1,3,0)
        a=max(.0,ab);X,Y=x+s*8,y+6
        if a>.08:
            p=cur([(X-s*36,Y+16),(X-s*8,Y-15*a),(X+s*22,Y-26*a),(X+s*40,Y-14*a),(X+s*24,Y+16*a),(X-s*8,Y+24*a)]);forma(c,p,m_('#d2d8c6'),[(cur([(X+4,Y-40),(X+60,Y-40),(X+60,Y+40),(X+8,Y+40)]),m_('#7d8478'))],1,3,0)
            if not M.aux: c.drawPath(oval(X+s*4+ox*8,Y+oy*5,4.6,5.4),tin('#060406'));[traco(c,[(X+s*36,Y-8+i*7),(X+s*20,Y-4+i*6)],m_('#8a2030'),2.6) for i in range(3)]
            if olho>.02: emite(c,lambda c,X=X,Y=Y,p=p:(_r(c,X,Y,84,'#dfffd0',.34*olho),sil>.3 and c.drawPath(p,_t('#e8ffd8',a=.85*olho))),(X-90,Y-90,X+90,Y+90))
        if not M.aux:   # lágrima preta: escorre para o chão, então sobe pela testa quando ela está virada
            for d,l,e in((-18,150,10),(12,200,13),(34,110,7)): g=1 if cai else -1;traco(c,[(x+s*d,y+(34 if cai else -20)),(x+s*(d+6)+3*math.sin(t+d),y+g*l*.5),(x+s*(d+2),y+g*l)],m_('#0c070e'),e)
            traco(c,[(x-s*50,y+4),(x-s*24,y-34*q),(x+s*24,y-62*q),(x+s*70,y-52*q)],E,12)
    if not M.aux: [c.drawPath(cur([(s*6,54),(s*20,84),(s*15,108),(s*5,96)]),tin(m_('#08050b'))) for s in(-1,1)];traco(c,[(-6,-6),(-14,40),(-18,64)],E,7)
    ym=164
    if boca<.06:   # fechada: um rasgo torto, com dente aparecendo
        bp=cur([(-104,ym-8),(-60,ym-14),(0,ym-4),(56,ym-12),(100,ym-30),(62,ym+14),(4,ym+22),(-58,ym+16)]);forma(c,bp,m_('#0a0508'),(),1,5,0)
        if not M.aux: [c.drawPath(pol([(x-4,ym-14),(x+4,ym-14),(x+r.uniform(-3,3),ym+r.uniform(6,20))]),tin(m_('#b8ad84'))) for x in range(-84,86,13)];[traco(c,[(s*100,ym-14),(s*122,ym-26+i*18),(s*136,ym-30+i*34)],E,5) for s in(-1,1) for i in range(3)]
    else:   # mandíbula solta
        w=88+10*boca;yb=ym+44+J*.98;top=[(-w,ym+8),(-w*.62,ym-26),(-4,ym-14),(w*.58,ym-30),(w,ym-4)];bot=[(w*.88,ym+J*.42),(w*.74,yb-50),(w*.32,yb),(-w*.30,yb+6),(-w*.76,yb-44),(-w*.86,ym+J*.45)];bp=cur(top+bot)
        M.aux or forma(c,cur([(x*1.13,y+(-14 if i<5 else 10)) for i,(x,y) in enumerate(top+bot)]),m_('#4a1a34'),(),None,1,0)
        forma(c,bp,m_('#3c0c20'),(),1,7,0);c.save();c.clipPath(bp,skia.ClipOp.kIntersect,True);forma(c,cur([(x*.84,(y-ym)*.90+ym+20) for x,y in top+bot]),m_('#050206'),(),None,1,0)
        u=min(1,max(0,(boca-.45)*2.2))   # dedos que sobem da garganta
        for i,(x,l,g) in enumerate(((-46,210,-10),(-16,262,-3),(16,250,5),(46,190,13))): y0=yb+60;l*=u;P=[(x*.7,y0),(x*.9,y0-l*.5),(x+g,y0-l*.80),(x+g*1.6,y0-l)];k=cat(P,9);forma(c,pol(tubo(k,[22,21,17,16,20,16,15,14,8])),m_('#5a6078'),[(pol(tubo(k+[7,0],[9]*9)),m_('#26243c'))],1,4,0);M.aux or c.drawPath(pol([(k[-1][0]-9,k[-1][1]+8),(k[-1][0]+9,k[-1][1]+8),(k[-1][0]+g*.3,k[-1][1]-30)]),tin(m_('#140c18')))
        for i in range(13):
            x=w*(-.90+1.80*i/12)+r.uniform(-4,4);l=r.uniform(34,96)*(.7+.55*boca);v=r.uniform(-8,8);co=m_(('#b8ab7c','#8f8460','#a69a70')[i%3]);sh=m_('#4a4030')
            if i%5!=3: forma(c,pol([(x-8,ym-44),(x+8,ym-44),(x+4+v*.5,ym+l*.4),(x+v,ym+l),(x-5+v*.5,ym+l*.4)]),co,[(pol([(x+1,ym-44),(x+14,ym-44),(x+8+v,ym+l)]),sh)],1,3,0)
            if i%4!=2 and 0<i<12: y=yb+16-abs(x/w)**2*70;l*=.8;forma(c,pol([(x-8,y+14),(x+8,y+14),(x+3+v*.5,y-l*.5),(x+v,y-l),(x-4+v*.5,y-l*.5)]),co,[(pol([(x+1,y+14),(x+14,y+14),(x+8+v,y-l)]),sh)],1,3,0)
        c.restore()
        if not M.aux:   # pele esticada nos cantos
            for s in(-1,1): [traco(c,[(s*w*.97,ym+10+i*J*.10),(s*w*(.72-.04*i),ym+J*(.16+.10*i)),(s*w*.86,ym+J*(.30+.11*i))],m_('#6a4a60'),7-i) for i in range(3)]
        emite(c,lambda c:[c.drawPath(oval((-.6+i*.4)*w,ym+40+((t*.8+i*.37)%1)**1.6*J*.8,3,12),_t('#e8e8f4',a=.6*(1-sil))) for i in range(4)],(-w,ym,w,yb+10))
    if cai:
        M.aux or c.drawPath(cur([(-170,-60),(-180,-190),(-96,-296),(0,-318),(96,-296),(180,-190),(170,-60),(132,-150),(70,-214),(12,-236),(-24,-206),(-84,-196),(-138,-140)]),tin(C1));M.aux or [traco(c,[(x*.2,-312),(x*.75,-280),(x,-190+abs(x)*.4)],C3 if i%2 else C2,6) for i,x in enumerate(range(-160,161,26))]
    # raiz do cabelo falhada: mechas finas, sem touca
    for i,x in enumerate(range(-138,139,23)):
        y=-150-math.sqrt(max(0,1-(x/150)**2))*106;g=1 if cai else -1
        if cai: fio(c,[(x*.6,-262),(x*1.02,-170),(x*1.05+10*math.sin(t*9+i),-20+60*(i%3)),(x*1.18+16*math.sin(t*8+i),160+110*((i*5)%4))],(9 if 3<i<10 else 17),C1 if i%3 else C2,C3 if i%2 else None) if i in(0,1,2,5,9,11,12) else None
        else: fio(c,[(x*.80,y+44+26*(i%2)),(x*.95,y-6),(x*1.05+4*math.sin(t+i),y-150),(x*1.2,y-420)],24,C1 if i%2 else C2,C3)
    c.restore()
def dela(q,T,y=-2380.,sil=.0,x=HX,z=HZ,e=.95,gira=0.,**k): q.bb(x,y,z,e,ela,rot=180+gira,t=T,**k)
def cort(q,T,x=HX,z=HZ,L=2050.,w=330.,y=-2900.,e=1.): q.bb(x,y,z,e,cabelo,T=T,L=L,w=w)
# ---------------- o quarto
def lavaL(c,T,a=1.):
    forma(c,pol([(-70,0),(70,0),(46,-90),(-46,-90)]),'#8a8fa8',[(ret(20,-100,90,10),'#3a3f58')],1,5,4);v=pol([(-46,-90),(46,-90),(76,-330),(40,-440),(-40,-440),(-76,-330)]);forma(c,v,'#7a1c5a',(),1,5,10);forma(c,pol([(-44,-436),(44,-436),(26,-500),(-26,-500)]),'#8a8fa8',(),1,5,4)
    def f(c):
        _r(c,0,-270,560,'#ff6a3a',.42*a);c.save();c.clipPath(v,skia.ClipOp.kIntersect,True);c.drawPaint(_t('#ff3a7a',a=.45*a))
        for i in range(6): u=(T*(.05+.013*i)+i*.37)%1;y=-120-300*(.5-.5*math.cos(u*6.283));r=17+13*((i*7)%5)/4;c.drawPath(oval(34*math.sin(T*.5+i*2.2),y,r*(1+.15*math.sin(T+i)),r*1.25),_t('#ffd060',a=.95*a))
        c.restore()
    emite(c,f,(-560,-830,560,290))
def cabide(c,T,co,s=0,w=120,l=620): g=2.6*math.sin(T*1.6+s);c.save();c.rotate(g);traco(c,[(0,-60),(0,0)],'#c8ccd8',6);forma(c,cur([(-34,0),(-w*.8,34),(-w*1.25,210),(-w*1.12,420),(-w*.86,410),(-w*.80,190),(-w*.78,l),(0,l+14),(w*.78,l),(w*.80,190),(w*.86,410),(w*1.12,420),(w*1.25,210),(w*.8,34),(34,0),(0,30)]),co,[(cur([(20,0),(w+40,20),(w+50,440),(w*.9,l+20),(30,l+20),(50,200)]),mistura(co,'#0a0618',.55))],1,5,5);M.aux or [traco(c,[(x,120),(x*1.2,l*.5),(x,l-20)],mistura(co,'#0a0618',.55),6) for x in(-40,10)];c.restore()
def armario(q,T,ab=0.,x=930.,w=960.,zf=2420.,dentro=None):
    co,c2='#8a5238','#6a3a28';h=2250.
    if ab>.01:
        q.plano(None,(x,-h,Z1-8),(1,0,0),(0,1,0),w,h,1,'#1a0e14');q.plano(None,(x,-120,zf),(1,0,0),(0,0,1),w,Z1-zf,1,'#3a2018')
        for i,(k,g) in enumerate((('#c83a4a',90),('#e8a030',300),('#3a7ab8',520),('#6a4a9a',720),('#2f8a6a',880))): q.bb(x+g,-h+230,zf+230,1.,cabide,T=T,co=k,s=i*1.3,l=760+60*(i%3))
        q.plano(None,(x,-h+170,zf+225),(1,0,0),(0,1,0),w,16,1,'#c8ccd8')
        dentro and dentro()
    q.plano(None,(x,-h,zf),(0,0,1),(0,1,0),Z1-zf,h,1,c2);q.plano(None,(x-20,-h-70,zf-20),(1,0,0),(0,1,0),w+40,80,1,'#a06a48');q.plano(None,(x,-120,zf-2),(1,0,0),(0,1,0),w,120,1,c2)
    for s in(0,1):
        a=ab*(1.75 if s else .55);a=min(a,1.9);O=(x+(w if s else 0),zf);d=(-math.cos(a) if s else math.cos(a),-math.sin(a));l=w/2-6;q.plano(None,(O[0],-h+10,O[1]),(d[0],0,d[1]),(0,1,0),l,h-135,1,co)
        for y0,y1 in((.05,.46),(.53,.95)): q.plano(None,(O[0]+d[0]*60-d[1]*0,-h+10+(h-135)*y0,O[1]+d[1]*60-7),(d[0],0,d[1]),(0,1,0),l-120,(h-135)*(y1-y0),1,c2);q.plano(None,(O[0]+d[0]*78,-h+28+(h-135)*y0,O[1]+d[1]*78-12),(d[0],0,d[1]),(0,1,0),l-156,(h-135)*(y1-y0)-36,1,'#9a6044')
        q.bb(O[0]+d[0]*(l-34),-1130,O[1]+d[1]*(l-34)-18,1.,lambda c:forma(c,oval(0,0,15,46),'#e8c060',(),1,4,0))
def colcha(c,T,ac=0.):
    """a beira da coberta, na altura do peito"""
    r=6*math.sin(T*1.5);co,S_='#d8464e','#741a3c';forma(c,cur([(-650,-30),(-430,-70-r),(-200,-96-r),(40,-104-r),(280,-80-r),(480,-50),(650,-20),(690,350),(-690,350)]),co,[(cur([(150,-140),(330,-130),(400,300),(300,370),(120,370),(230,300)]),S_),(cur([(-420,-120),(-330,-120),(-300,400),(-420,370),(-520,370),(-400,300)]),S_)],1,8,0);forma(c,cur([(-650,-44),(-430,-88-r),(-200,-114-r),(40,-122-r),(280,-98-r),(480,-66),(650,-38),(650,30),(470,4),(280,-22-r),(40,-44-r),(-200,-36-r),(-430,-10-r),(-650,30)]),'#f4ead8',[(cur([(150,-140),(700,-100),(700,60),(300,30)]),'#9a86a8')],1,7,0)
def camaS(q,T,quem=None,x=50.,z=1500.,vazia=False,ac=0.):
    """cama de solteiro vista dos pés, com vão embaixo"""
    r=math.sin(T*1.5);co,S_,Z_='#d8464e','#741a3c','#ff8a7a';q.bb(x,0,z+920,1.,lambda c:forma(c,cur([(-650,-1180),(0,-1290),(650,-1180),(670,0),(-670,0)]),'#7a4a34',[(cur([(180,-1310),(720,-1200),(720,20),(380,20)]),'#3a1e20')],1,8,0))
    q.bb(x,-800,z+850,1.,lambda c:forma(c,cur([(-440,-150),(0,-200),(440,-150),(470,130),(0,170),(-470,130)]),'#eaf0fa',[(cur([(120,-210),(520,-190),(520,200),(150,190)]),'#8a92c0')],1,6,0))
    q.plano(None,(x-600,-330,z+40),(1,0,0),(0,0,1),1200,860,1,'#2a1218')
    if quem:
        quem();q.bb(x,-690-190*ac*0,z+600,1.,colcha,T=T,ac=ac)
    def cob(c):
        k=(1-ac);P=[(-660,-500),(-520,-650-10*r*k),(-330,-740-60*k-18*r*k),(-120,-760-80*k-20*r*k),(110,-740-50*k-14*r*k),(330,-690-10*r*k),(530,-640),(660,-500)];forma(c,cur(P+[(690,-250),(560,-190),(420,-250),(260,-180),(80,-240),(-120,-170),(-300,-240),(-470,-180),(-690,-250)]),co,[(cur([(-140,-900),(20,-640),(140,-330),(110,-160),(-60,-150),(-80,-420)]),S_),(cur([(430,-700),(720,-640),(720,-160),(520,-160),(560,-420)]),S_)],1,8,0)
        if not M.aux: [traco(c,p,Z_ if i%2 else S_,9) for i,p in enumerate(([(-520,-560),(-440,-400),(-480,-230)],[(-300,-690),(-240,-480),(-300,-260)],[(220,-650),(280,-450),(230,-250)],[(360,-620),(400,-420),(350,-260)]))]
    for s in(-1,1): q.bb(x+s*590,0,z+30,1.,lambda c:forma(c,ret(-34,-300,34,0),'#7a4a34',(),1,6,4))
    q.bb(x,0,z,1.,cob)
def chinelo(c): [forma(c,cur([(s*70-46,0),(s*70-40,-46),(s*70+6,-70),(s*70+50,-40),(s*70+50,4)]),'#3a9ad8',[(cur([(s*70+10,-80),(s*70+70,-50),(s*70+60,10),(s*70+20,10)]),'#1a4a8a')],1,5,0) for s in(-1,1)]
def roupao(c,T,g=0.):
    c.save();c.rotate(3*math.sin(T*1.3)+g);co,S='#f0b43a','#8a4428'
    forma(c,cur([(-46,0),(-170,50),(-250,330),(-290,700),(-210,730),(-170,470),(-190,900),(-210,1230),(-60,1250),(60,1240),(210,1230),(190,900),(170,470),(210,730),(290,700),(250,330),(170,50),(46,0),(0,40)]),co,[(cur([(40,0),(330,40),(330,760),(230,1260),(70,1270),(110,700),(60,300)]),S)],1,8,6)
    [forma(c,cur([(s*50,-6),(s*96,30),(s*60,330),(s*4,560),(s*10,300),(s*20,60)]),'#fff0c8',[(cur([(s*60,60),(s*110,60),(s*70,360),(s*10,570)]),'#c89a5a')],1,5,4) for s in(-1,1)];forma(c,pol([(-186,560),(186,560),(188,630),(-188,630)]),'#d8464e',(),1,5,5);forma(c,pol(tubo(cat([(30,600),(60,760),(40,900)],7),[24,26,26,26,24,24,22])),'#d8464e',(),1,5,3)
    if not M.aux: [traco(c,p,S,9) for p in([(-130,680),(-110,900),(-140,1180)],[(110,690),(140,900),(120,1190)],[(-190,140),(-176,300),(-184,440)])]
    c.restore()
def janP(c,T,l=1.):
    forma(c,ret(-430,-480,430,480),'#efe6d8',[(ret(300,-490,440,490),'#8a7a9a')],1,7,4);forma(c,ret(-380,-430,380,430),'#1d3f8c',(),1,5,2)
    emite(c,lambda c:(_r(c,90,-90,820,'#8ab4ff',.42*l),c.drawPath(oval(90,-90,120,120),_t('#fbfaf0')),[c.drawPath(oval(90+a,-90+b,r,r),_t('#cdd6e0')) for a,b,r in((-36,-30,22),(44,16,30),(-14,56,16))]),(-760,-900,900,760))
    [forma(c,ret(-388,-436+i*106,388,-406+i*106),'#cfd8e6',(),1,3,2) for i in range(9)];forma(c,ret(-12,-430,12,430),'#efe6d8',(),1,3,2)
def luzinhas(q,T,a=1.):
    P=[(X0+60+i*250,-2560+90*math.sin(i*math.pi/3)**2) for i in range(17)]
    def fio(c): traco(c,[(x,y+2560) for x,y in P],'#141020',7)
    q.bb(0,-2560,Z1-16,1.,fio)
    for i,(x,y) in enumerate(P):
        co=('#ffb030','#ff4a6a','#3ad0ff','#7aff8a')[i%4];f=a*(.70+.30*math.sin(T*2.1+i*1.7));q.bb(x,y+34,Z1-20,1.,lambda c,co=co,f=f:(forma(c,cur([(-10,-24),(10,-24),(17,10),(0,34),(-17,10)]),co,(),1,3,0),emite(c,lambda c:(_r(c,0,6,170,co,.55*f),c.drawPath(oval(0,6,11,17),_t(mistura(co,'#ffffff',.6),a=f))),(-170,-170,170,180))))
def vent(c,T,v=5.):
    traco(c,[(0,-170),(0,0)],'#c8ccd8',16);[forma(c,cur([(0,-14),(math.cos(T*v+i*2.094)*250,-22+math.sin(T*v+i*2.094)*30),(math.cos(T*v+i*2.094)*540,math.sin(T*v+i*2.094)*66),(math.cos(T*v+i*2.094+.16)*520,18+math.sin(T*v+i*2.094+.16)*66),(0,16)]),'#b88a5a',(),1,5,0) for i in range(3)];forma(c,oval(0,4,70,40),'#e0d8c8',(),1,5,0)
def quartoC(q,T,quem=None,gav=0.,porta=1.,l=1.,lav=1.,antes=None,acesa=1.,dentro=None,cama_=True,ac=0.,rou=True):
    """gav = guarda-roupa aberto; porta = ângulo da porta do quarto"""
    q.expo=1.5;q.amb=(.115*l,.120*l,.190*l);q.neb=('#0c1230',11000.);q.molha=.42;q.rim=(.20,.26,.5)
    caixaS(q,X0,X1,-1200,Z1,AL,'piso','#3d6f8e','#34607e','#4a5a8e','#e6dcc8')
    # vão da porta e parede atrás dela
    q.plano(None,(-1560,-2150,Z1-4),(1,0,0),(0,1,0),760,2150,1,'#0a0e22');q.plano(None,(-1640,-2230,Z1-8),(1,0,0),(0,1,0),80,2230,1,'#e6dcc8');q.plano(None,(-800,-2230,Z1-8),(1,0,0),(0,1,0),80,2230,1,'#e6dcc8');q.plano(None,(-1640,-2230,Z1-8),(1,0,0),(0,1,0),920,80,1,'#e6dcc8')
    if rou: q.bb(-1890,-1880,Z1-40,1.,roupao,T=T);q.bb(-1890,-1900,Z1-46,1.,lambda c:forma(c,oval(0,0,26,26),'#e8c060',(),1,4,0))
    a=porta;d=(math.cos(a),-math.sin(a));q.plano(None,(-1555,-2145,Z1-14),(d[0],0,d[1]),(0,1,0),750,2145,1,'#b4583a')
    for y0,y1 in((-2030,-1220),(-1040,-120)): q.plano(None,(-1555+d[0]*90,y0,Z1-22+d[1]*90),(d[0],0,d[1]),(0,1,0),570,y1-y0,1,'#7c3428')
    q.bb(-1555+d[0]*690,-1050,Z1-30+d[1]*690,1.,lambda c:forma(c,oval(0,0,30,30),'#e8c060',(),1,5,0))
    q.bb(50,-2050,Z1-10,1.,janP,T=T,l=l);None
    q.plano(None,(-900,-5,640),(1,0,0),(0,0,1),1750,860,1,'#7a3a8a');q.plano(None,(-840,-7,690),(1,0,0),(0,0,1),1630,760,1,'#c85a8a')
    luzinhas(q,T,acesa);armario(q,T,gav,dentro=dentro)
    q.bb(-600,-1650,Z1-14,.8,poster,i=1,T=T)
    if antes: antes()
    q.bb(800,0,2560,1.,lambda c:forma(c,ret(-120,-640,120,0),'#a06a48',[(ret(40,-650,130,10),'#4a2a28')],1,7,4));q.bb(800,-640,2540,1.,lavaL,T=T,a=lav)
    if lav>.02: q.lz((760,-900,2380),'#ff7a4a',1.25*lav,2500)
    if cama_: camaS(q,T,quem,ac=ac)
    q.bb(-640,0,1560,1.,chinelo);q.bb(300,-2790,1500,1.,vent,T=T)
    q.lz((60,-2000,2600),'#9ac0ff',1.0*l,3300,True);q.lz((-500,-2500,1500),'#8a6aff',.50*acesa*l,3200);q.lz((700,-2300,900),'#6ad0ff',.42*l,3000);q.lz((100,-1500,300),'#ffc8b0',.55*l,2700)
def gato(c,T,boca=0.,olho=1.,sil=0.):
    A,S='#2c2638','#120e1c';p=cur([(-230,150),(-300,-60),(-240,-230),(-110,-330),(60,-340),(220,-250),(290,-70),(240,150)]);forma(c,p,A,[(cur([(60,-360),(340,-260),(340,170),(120,170),(170,-80)]),S)],1,6,0)
    for s in(-1,1): forma(c,pol([(s*60,-150),(s*176,-262),(s*182,-60)]),A,[(pol([(s*96,-150),(s*158,-214),(s*160,-90)]),'#a04a6a')],1,6,6);forma(c,pol(tubo(cat([(s*120,60),(s*150,120),(s*140,190)],7),[52,50,48,46,46,50,44])),A,(),1,6,0)
    forma(c,cur(lados([(0,-150),(90,-146),(168,-76),(170,30),(108,110+70*boca),(0,140+100*boca)])),A,[(cur([(50,-170),(240,-120),(240,190),(50,240),(100,40)]),S)],1,7,0)
    for s in(-1,1):
        forma(c,cur([(s*24,-10),(s*62,-58),(s*124,-44),(s*112,10),(s*62,22)]),'#c8f04a',(),1,5,0);M.aux or c.drawPath(oval(s*74,-18,8,32),tin('#04060a'));emite(c,lambda c,s=s:(_r(c,s*74,-18,150,'#b8ff4a',.6*olho),c.drawPath(oval(s*62,-32,8,9),_t('#ffffff',a=olho))),(s*74-150,-170,s*74+150,140))
    forma(c,pol([(-18,30),(18,30),(0,50)]),'#d86a8a',(),1,3,4)
    if boca>.1:
        forma(c,cur([(-66,64),(0,54),(66,64),(52,70+80*boca),(0,84+92*boca),(-52,70+80*boca)]),'#7a1430',[(cur([(-30,90+50*boca),(30,90+50*boca),(26,140+70*boca),(-26,140+70*boca)]),'#e86a80')],1,5,0);[forma(c,pol([(s*40-11,62),(s*40+11,62),(s*38,62+56*boca)]),'#f4f0e0',(),1,3,0) for s in(-1,1)];[forma(c,pol([(s*28-8,78+82*boca),(s*28+8,78+82*boca),(s*28,78+44*boca)]),'#f4f0e0',(),1,3,0) for s in(-1,1)]
    M.aux or [traco(c,[(s*60,52+i*12),(s*180,30+i*30),(s*270,34+i*46)],'#e0dcec',4) for s in(-1,1) for i in range(3)]
def debaixo(q,T,g=None,frente=False):
    """embaixo da cama, câmera no chão: estrado, caixas, poeira"""
    q.amb=(.07,.075,.13);q.neb=('#070a1c',5200.);q.molha=.5;caixaS(q,-2250,2050,-600,Z1,AL,'piso','#3d6f8e','#34607e','#10101e','#e6dcc8')
    q.plano(None,(-700,-430,900),(1,0,0),(0,0,1),1500,1700,1,'#2a1620');[q.plano(None,(-700,-428,1000+i*260),(1,0,0),(0,0,1),1500,110,1,'#5a3a30') for i in range(6)]
    q.bb(-420,0,2300,1.,lambda c:forma(c,ret(-210,-250,210,0),'#b8804a',[(ret(70,-260,220,10),'#5a3428'),(ret(-220,-190,220,-168),'#7a4a34')],1,6,4));q.bb(520,0,2050,1.,lambda c:(forma(c,oval(0,-110,110,110),'#e8503a',[(cur([(20,-230),(130,-200),(130,10),(10,10),(70,-90)]),'#6a1a34')],1,6,0),M.aux or traco(c,[(-100,-130),(0,-90),(100,-130)],'#f4e8d0',12)))
    for s,z in((-620,1000),(700,1000),(-620,2350),(700,2350)): q.bb(s,0,z,1.,lambda c:forma(c,ret(-44,-440,44,0),'#8a5238',[(ret(12,-450,50,10),'#3a1e20')],1,7,2))
    q.bb(330,0,1250,1.,chinelo)
    for i in range(7): q.bb(-500+i*170,-14,1200+(i*337)%1000,1.,lambda c,i=i:forma(c,cur([(-26,14),(-34,-8),(0,-26),(34,-6),(24,14)]),'#5a5a7a',(),1,3,0))
    if g and not frente: g()
    q.bb(50,-590,820,1.,lambda c:forma(c,cur([(-1100,-700),(1100,-700),(1100,190),(860,230),(560,170),(240,240),(-60,180),(-380,236),(-700,176),(-1100,230)]),'#d8464e',[(cur([(-500,-700),(-300,-700),(-240,230),(-420,230)]),'#741a3c'),(cur([(300,-700),(520,-700),(560,190),(340,220)]),'#741a3c')],1,8,0))
    if g and frente: g()
    q.lz((-1300,-500,1700),'#8ab4ff',1.5,3000,True);q.lz((900,-300,600),'#ffb070',.75,2300)
def olhao(c,T,ab=1.,ox=0.,oy=0.,pup=1.,fig=1.,med=0.):
    """o olho do Caio enchendo a tela; no reflexo, ela pendurada"""
    A,S,E,Z=_P[elenco.EST[13][0]]
    forma(c,ret(-1300,-1700,1300,1700),A,[(cur([(-1300,500),(-500,360),(100,460),(700,380),(1300,600),(1300,1700),(-1300,1700)]),mistura(A,S,.55)),(cur([(520,-1700),(1300,-1700),(1300,1700),(700,1700),(860,200)]),S)],None,1,0)
    a,b=470,250;l=ab;lid=cur([(-a,30),(-a*.62,-b*.82*l),(-20,-b*1.12*l),(a*.60,-b*.80*l),(a,-10),(a*.55,b*.66*l),(-10,b*.86*l),(-a*.55,b*.62*l)])
    forma(c,cur([(-a*1.16,30),(-a*.70,-b*1.25),(-20,-b*1.62),(a*.70,-b*1.22),(a*1.16,-14),(a*.62,b*1.0),(-10,b*1.24),(-a*.62,b*.96)]),S,(),None,1,0);forma(c,lid,'#f2ece4',(),1,14,0)
    if M.aux: return
    c.save();c.clipPath(lid,skia.ClipOp.kIntersect,True);c.drawPath(cur([(-a,-b*1.3),(a,-b*1.3),(a,-b*.35),(0,-b*.72*l),(-a,-b*.30)]),tin('#9a90b4',a=.8));px,py=ox*150,oy*90;R=196
    for i in range(12): s=-1 if i<6 else 1;y=(-110+44*(i%6));traco(c,[(s*a,y*.6),(s*(a-90),y+10*math.sin(i)),(s*(a-170-20*(i%3)),y*1.1)],'#c23a4a',5)
    c.drawPath(oval(px,py,R+12,R+12),tin('#0a1a14'));p=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial((px,py+40),R*1.05,[C('#a8f0a0'),C('#2f9a5a'),C('#0c4a34')],[0,.55,1]));c.drawPath(oval(px,py,R,R),p)
    for i in range(54): w=6.283*i/54;r0,r1=R*(.46+.06*math.sin(i*5)),R*(.90-.10*(i%3));traco(c,[(px+math.cos(w)*r0,py+math.sin(w)*r0),(px+math.cos(w+.03)*r1,py+math.sin(w+.03)*r1)],('#d8ffc0','#0a3a28','#58c87a')[i%3],5)
    c.drawPath(oval(px,py,R*.44*pup,R*.44*pup),tin('#030506'))
    c.restore()
    def rf(c):
        c.save();c.clipPath(lid,skia.ClipOp.kIntersect,True);c.clipPath(oval(px,py,R,R),skia.ClipOp.kIntersect,True);_r(c,px-60,py-60,230,'#8ac0ff',.40);c.drawPath(ret(px-128,py-150,px+92,py+120),_t('#b4d8ff',a=.86));[c.drawPath(ret(px-128,py-150+i*34,px+92,py-144+i*34),_t('#4a78b8',a=.8)) for i in range(8)];c.restore()
    def fg(c):   # a silhueta dela dentro do reflexo da janela
        c.save();c.clipPath(lid,skia.ClipOp.kIntersect,True);c.translate(px-18,py-22);c.scale(1.12,1.12);sw=5*math.sin(T*1.2);c.drawPath(cur([(-26,-104),(26,-104),(30,-60),(24,-40),(40+sw,110),(0+sw,122),(-40+sw,110),(-24,-40),(-30,-60)]),tin('#0a0410',a=fig));[c.drawPath(pol(tubo(cat([(s*20,-96),(s*74,-60),(s*58,-108)],7),[15,14,12,11,10,8,6])),tin('#0a0410',a=fig)) for s in(-1,1)];[c.drawPath(oval(s*9,-52,4.4,4.4),tin('#ffb060',a=fig)) for s in(-1,1)];c.restore()
    emite(c,lambda c:(rf(c),fg(c)),(-700,-500,700,500))
    traco(c,[(-a*1.02,34),(-a*.62,-b*.86*l),(-20,-b*1.17*l),(a*.60,-b*.84*l),(a*1.02,-10)],'#120a10',34)
    for i in range(13): u=-.92+1.84*i/12;x=u*a;y=-b*1.14*l*(1-abs(u)**2.2);traco(c,[(x,y),(x*1.10+u*24,y-62),(x*1.18+u*70,y-104-20*(i%2))],'#120a10',13)
    forma(c,cur([(-560,-470-med*50),(-300,-610-med*60),(60,-640),(430,-560),(620,-430),(420,-480),(60,-530),(-280,-490-med*40)]),mistura(_P[elenco.EST[13][0]][3],'#120a10',.96),(),None,1,0);[traco(c,[(-420+i*40,300+i*34),(0,390+i*36),(400-i*30,290+i*36)],E,9) for i in range(2)]
    emite(c,lambda c:(c.drawPath(oval(px+72,py-84,26,30),_t('#ffffff')),c.drawPath(oval(px+100,py+60,11,12),_t('#ffffff',a=.7)),c.drawPath(cur([(-a*.8,b*.52*l),(0,b*.74*l),(a*.8,b*.50*l)],False),_t('#ffffff',9,a=.6))),(-a,-b*1.3,a,b*1.1))
