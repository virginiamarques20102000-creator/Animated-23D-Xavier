"""filme.py — O saco do Krampus, dark cartoon, 1080x1920. ini passo de ate | v nome t…"""
from base import *
FIM=84.
LAMPB=lambda t,q=1.:luzp('#ffd08a',(0,-4),[(-200,-430,900,'#ffb04a',.40*q),(430,200,900,'#3a7aff',.36),(0,1000,800,'#0a0a30',.5)])
GELO=lambda t:luzp('#8ff0ff',(-3,-4),[(-430,-200,900,'#2ab8ff',.46+.06*math.sin(t*9)),(420,900,900,'#160a40',.5)])
FEST=lambda t:luzp('#ffe6a0',(3,-3),[(-430,0,760,CORES[int(t*3)%5],.26),(430,-260,900,'#ffc04a',.44),(0,1000,800,'#5a1a6a',.30)])
AURO=lambda t:luzp('#ffe0a0',(4,-3),[(430,-200,1000,'#ffb04a',.46),(-430,800,900,'#5a3aa0',.40)])
LUARF=lambda t:luzp('#b8d4ff',(3,-4),[(430,-300,900,'#5a9aff',.42),(-420,900,900,'#0a0a3a',.5)])
def bu(c,x,y,e,fn,t,**k): c.save();c.translate(x,y);c.scale(e,e);fn(c,t,**k);c.restore()
def rL(on):
    """reflexo das lâmpadas no olho"""
    def f(c,x,y,s):
        for i,o in enumerate(on): c.drawPath(oval(x-14+i*7,y-13+abs(i-2)*2,2.6,3.4),tin('#ffd88a' if o>.3 else '#3a4a80'));o>.3 and rad(c,x-14+i*7,y-12,14,'#ffb04a',.8)
    return f
def rK(k=1.):
    """reflexo do Krampus no olho"""
    def f(c,x,y,s):
        for q in(-1,1): c.drawPath(cur([(x+q*3,y+2),(x+q*10,y-9),(x+q*16,y-6)],False),tin(AZ,2.6,a=k));c.drawPath(oval(x+q*3.4,y+5,2.4,1.8),tin('#ffffff',a=k));rad(c,x+q*4,y+5,16,AZ,.9*k)
    return f
def rO(c,x,y,s): brilhoX(c,x,y,34,'#ffd23d',1.,20);rad(c,x,y,40,'#ffb02e',.7)
def olhosV(c,t,d,T,lz,fundo,**q):
    k=Cam(c,t,d,(540,925,2.45),(540,915,3.1),mao=1.2,vai=.25);k.p(1);c.drawRect(GR,tin(fundo));lz(t);a=dict(yaw=.08*noi(t*2,1),ab=pis(t,.34),ox=-.7+1.4*sm(.30,.42,t),medo=1.);a.update(q);bu(c,540,940,1.05,valdir,t,**a);risco(c,540,922,700,'#8fd0ff',.20);neve(c,t,16,4)
def olhosK(c,t,d,T,**q):
    k=Cam(c,t,d,(540,895,2.3),(540,885,3.1),mao=.8,vai=.35);k.p(1);c.drawRect(GR,tin('#0a0a2c'));GELO(t);a=dict(ab=min(1,t/.12)*.95,raiva=.9,boca=BL(T,'k')*.6);a.update(q);bu(c,540,930,1.05,krampus,t,**a);[(risco(c,540+s*82,884,560,AZ,.40),brilhoX(c,540+s*96,868,80,AZ,.5,t*30*s)) for s in(-1,1)];brasas(c,t,540,1300,700,900,24,3,AZ)
def grande(c,t,d,T,t0,z=(1.5,1.1)):
    """badalada em primeiro plano"""
    u=T-t0;ang=0 if u<0 else 24*math.exp(-u*1.1)*math.sin(u*6.2);k=Cam(c,t,d,(540,960,z[0]),(540,960,z[1]),trem=BATE(T));k.p(1);g=skia.Paint(Shader=skia.GradientShader.MakeRadial((540,900),1300,[C('#2a3a9a'),C('#141048'),C('#050318')],[0,.5,1]));c.drawRect(GR,g);p=math.exp(-max(0,u)*1.6) if u>=0 else 0;raios(c,540,900,1700,'#ffc04a',.26*p+.06,t,14,2);raios(c,540,900,1500,AZ,.16,t,9,5,-.1);[anel(c,540,1000,(u-q)/1.0,1300,co,1.) for q,co in((0,'#ffe08a'),(.14,AZ),(.30,'#ffb04a'))];sino(c,t,540,560,1.5,ang,.35+.65*p);estouro(c,540,1130,u/.9,'#ffd05a',46,1000,4);neve(c,t,60);u>=0 and u<.12 and rad(c,540,1100,1300,'#fff2c0',1-u/.12)
    if 0<=u<.9: ONDA.append((W/2,H*.53,u*1500,26*(1-u/.9)))
    G['cromo']=.9*p if u>=0 else 0
# ---- 1 casa no escuro
def a_sino(c,t,d,T): grande(c,t,d,T,.15)
def vfala(c,t,d,T,a,b,fn,lz,sig=7,ref=None,e=1.0,xy=(540,1000),bf=True,mao=1.,nv=0,gest=None,**q):
    """plano de fala do Valdir: câmera a→b, cabeça acentua com a voz"""
    k=Cam(c,t,d,a,b,mao=mao,vai=.5,trem=BATE(T)*.6);k.f(fn,.6,sig);lz(t);E_=EN(T);A=dict(yaw=.14*noi(t*1.1,2),pit=.03+.05*E_,gira=2.4*noi(t*1.2,4)-3*E_,boca=BL(T),ab=pis(t,.9,2.4),ox=.5*noi(t*1.6,5),resp=math.sin(t*4),refl=ref);A.update(q);c.save();c.translate(*xy);c.scale(e,e*(1+.010*math.sin(t*4)));c.rotate(.9*noi(t*.8,7));valdir(c,t,**A);gest and gest(c,t,EN(T),A.get('neg',0.));c.restore();bf and bafo(c,t,xy[0]+30,xy[1]+190*e,BL(T),2,e);neve(c,t,nv) if nv else poeira(c,t,n=26,tam=.5);return k
def g_sobe(c,t,E_,n): u=1-(1-min(1,max(0,t-.15)/.45))**3;vbraco(c,(400,450),(262,800-520*u-46*E_+8*math.sin(t*5)),1,'aberta',t,n,giro=16+12*E_)
def g_esfrega(c,t,E_,n): f=26*math.sin(t*11);vbraco(c,(-400,460),(-84,452+f),-1,'aberta',t,n,giro=34);vbraco(c,(400,460),(84,452-f),1,'aberta',t,n,giro=-34)
def g_palma(c,t,E_,n): u=sm(.5,1.,t);vbraco(c,(400,450),(236,900-470*u+10*math.sin(t*4)),1,'aberta',t,n,giro=28)
def g_reza(c,t,E_,n): f=16*math.sin(t*12);vbraco(c,(-400,460),(-66,440+f-30*E_),-1,'punho',t,n,giro=22);vbraco(c,(400,460),(66,440+f-30*E_),1,'punho',t,n,giro=-22)
def g_medo(c,t,E_,n): f=8*math.sin(t*17);vbraco(c,(-400,460),(-190,430+f),-1,'punho',t,n,giro=16);vbraco(c,(400,460),(200,420-f),1,'punho',t,n,giro=-16)
def a_val(c,t,d,T): vfala(c,t,d,T,(540,1010,1.05),(570,940,1.42),casa(t,T),LAMPB,ref=rL(ligadas(T)),medo=.8,yaw=-.35+.7*sm(.6,1.,t),ox=-.8+1.5*sm(.55,.75,t),gest=g_medo)
def a_luzes(c,t,d,T):
    k=Cam(c,t,d,(540,1000,1.55),(540,960,1.02),trem=BATE(T),vai=.7);k.p(1);casa(t,T)(c);LAMPB(t);bu(c,600-70*sm(.1,1.2,t),1010,.42+.03*sm(.1,1.2,t),valdirP,t,f=t*1.7 if t<1.18 else None,medo=1.,yaw=-.4+.9*sm(.1,.3,t),pit=-.18,ox=.5,oy=-.7,resp=math.sin(t*6),boca=BL(T));neve(c,t,14);G['piso']=1640;u=T-3.25;0<=u<.7 and ONDA.append((330,340,u*1500,18*(1-u/.7)))
def a_olhos(c,t,d,T): olhosV(c,t,d,T,LAMPB,'#2a1640',boca=BL(T),refl=rL(ligadas(T)),oy=-.3)
def a_apaga(c,t,d,T):
    u=T-6.75;on=1. if u<0 else max(0,1-u/.10);k=Cam(c,t,d,(540,900,1.5),(540,960,1.05),trem=BATE(T)*1.2);k.f(casa(t,T,pres=False),.6,10);lampada(c,t,540,560,on*(.8+.2*math.sin(t*60)),3.4,1);estouro(c,540,930,u/.75,'#ffc25a',60,1100,7);u>0 and(fumo(c,u,540,960,260,700,'#8fa8e8',.5*min(1,u*3),14,2,170),u<.12 and brilhoX(c,540,930,1500,'#ffffff',1-u/.12));neve(c,t,14)
    if 0<u<.8: ONDA.append((540,930,u*1500,30*(1-u/.8)));G['cromo']=.8*(1-u/.8)
def b_val2(c,t,d,T): vfala(c,t,d,T,(500,1000,1.5),(590,960,1.12),casa(t,T),LAMPB,ref=rL(ligadas(T)),medo=.75,yaw=.35-.5*sm(1.1,1.5,t),ox=.6-1.1*sm(1.0,1.2,t),oy=-.4,gest=g_sobe)
def b_dois(c,t,d,T):
    k=Cam(c,t,d,(300,420,1.9),(850,400,1.75),vai=.55);k.p(1);casa(t,T)(c)
    for i in range(3): fumo(c,t+i,LX[i],340,60,320,'#8fa8e8',.28,8,i,60)
    raios(c,855,340,1200,'#ffc04a',.16,t,10,1);neve(c,t,14)
def b_val3(c,t,d,T): vfala(c,t,d,T,(540,900,1.2),(540,950,1.75),casa(t,T),LAMPB,ref=rL(ligadas(T)),medo=1.,ox=0.,oy=-.1)
def b_janela(c,t,d,T):
    k=Cam(c,t,d,(525,760,2.0),(525,740,2.75),vai=.3);k.p(1);sala(c,t,CASA,1400,(330,420,400,640),True,False,'#a02438');x=250+520*sm(.2,1.7,t);c.save();c.clipRect(skia.Rect.MakeXYWH(330,420,400,640));neve(c,t*1.6,60,9);L['esc']=.93;L['luz']=[];L['luar']=AZ;bu(c,x,860,.44,krampus,t,yaw=-.4+.8*sm(.9,1.3,t),ab=sm(.9,1.1,t),lingua=0.);L['esc']=0.;c.restore();lumi(c,'#39407e',[(525,740,620,'#cfe2ff',1.)]);feixe(c,[(340,700),(720,700),(1000,1900),(60,1900)],'#8fc0ff',.4,24);a=sm(.2,1.6,t);c.save();c.clipRect(skia.Rect.MakeXYWH(330,420,400,640));c.translate(330,420);c.scale(400/W,640/H);gelo(c,1.3*a,3);c.restore();t>.9 and [risco(c,x+s*36,840,200,AZ,.7*sm(.9,1.1,t)) for s in(-1,1)];neve(c,t,14)
def b_pres(c,t,d,T):
    k=Cam(c,t,d,(300,1300,1.9),(560,1240,1.35),vai=.6);k.p(1);casa(t,T,pres=False)(c);pilha(c,t,540,1560,1.15,12,3);X=-200+1500*sm(.1,1.2,t);feixe(c,[(X,300),(X+60,300),(X+330,1700),(X-260,1700)],'#ffd88a',.5,24);[brilhoX(c,x,y,190,CORES[i],max(0,1-abs(t-.25-i*.2)/.22),t*50) for i,(x,y) in enumerate(((220,1420),(420,1230),(560,1080),(740,1250),(900,1400)))];brasas(c,t,540,1600,900,900,24,6,'#ffd05a',.6)
# ---- 2 a praça (volta no tempo, cor viva)
def praca(t,dx=0.,e=1.):
    def fn(c):
        vila(t)(c);pinheiro(c,t,540+dx,1600,1.5*e,1.);lumi(c,'#b8a8e8',[(540,900,1100,'#fff0d0',.8)])
        for j in range(2):
            P=[(x,430+j*190+70*math.sin((x+90)/1260*math.pi*2+j)) for x in range(-90,1200,90)];c.drawPath(cur(P,False),tin('#140a20',6));[(c.drawPath(oval(x,y+20,13,17),tin(CORES[(i+j)%5])),rad(c,x,y+20,96,CORES[(i+j)%5],.45+.45*math.sin(t*5+i*2+j))) for i,(x,y) in enumerate(P)]
    return fn
def c_praca(c,t,d,T):
    k=Cam(c,t,d,(540,1200,1.7),(540,1000,1.04),vai=.7);k.f(praca(t),.7,2);raios(c,540,420,1600,'#ffd86a',.16,t,12,2);FEST(t);a=.5+.5*math.sin(t*5);E_=EN(T);c.save();c.translate(540,1010);c.scale(.62,.62);valdirP(c,t,br=None,barba=1.,sorri=.8,boca=BL(T),yaw=.2*math.sin(t*2),gira=5*math.sin(t*3),ab=pis(t,1.4),resp=math.sin(t*5));vbraco(c,(-390,450),(-590,80-120*a),-1,'aberta',t,giro=-18-12*a);vbraco(c,(390,450),(600,-40+120*a),1,'aberta',t,giro=18+12*(1-a));c.restore();[bu(c,x,1560,.42,mulher,t+i,pele=(0,3,1,3)[i],cabelo=('puffs','longo','afro','puffs')[i],roupa=(('#1fa86a','#0f5a4a'),('#2f6ae0','#1a3a8a'),('#e8a02a','#8a4a1a'),('#8a3ad0','#4a1a7a'))[i],crianca=True,yaw=(.5 if x<540 else -.5),pit=-.2,sorri=1.,gira=5*math.sin(t*6+i)) for i,x in enumerate((130,320,770,960))];brasas(c,t,540,1700,1100,1500,40,6,'#ffd86a',.7);neve(c,t,0)
def c_foto(c,t,d,T):
    f=pul(t,.12,5)*(t>.12)+pul(t,1.0,6)*(t>1.0);k=Cam(c,t,d,(540,980,1.0),(540,940,1.35),vai=.5);k.f(praca(t),.6,8);FEST(t);L['esc']=0;bu(c,540,900,.92,valdir,t,barba=1.,sorri=1.,boca=BL(T),yaw=.1*math.sin(t*3),gira=3*math.sin(t*7)*(T>21.1),ab=pis(t,.35),resp=math.sin(t*14)*(T>21.1));bu(c,190,1330,.62,mulher,t,pele=3,cabelo='puffs',cc='#6a3a24',roupa=('#1fa86a','#0f5a4a'),crianca=True,sorri=1.,yaw=.2,gira=6);bu(c,890,1350,.62,mulher,t+1,pele=0,cabelo='afro',roupa=('#2f6ae0','#1a3a8a'),crianca=True,sorri=1.,yaw=-.2,gira=-6);G['flash']=.95*f;brilhoX(c,860,360,900,'#ffffff',f);brasas(c,t,540,1800,1100,1500,30,6,'#ffd86a',.7)
def c_doa(c,t,d,T):
    k=Cam(c,t,d,(500,1150,1.5),(560,1080,1.1),vai=.55);k.f(praca(t),.5,9);raios(c,540,1000,1500,'#ffd86a',.22,t,13,2);pilha(c,t,540,1560,1.05,11,1);forma(c,pol([(150,1400),(930,1400),(880,1960),(200,1960)]),'#a05a30',[(pol([(620,1380),(960,1380),(960,1990),(700,1990)]),'#6a3420')],'#120a14',8,6);[traco(c,[(160+j*6,1500+j*130),(540,1512+j*130),(918-j*6,1500+j*130)],'#4a2216',9) for j in range(3)]
    for i in range(7):
        u=(t-.05-i*.30)/.55
        if 0<u<1: x=200+i*113;y=-150+1380*u*u;c.save();c.translate(x,y);c.rotate((1-u)*50*(-1)**i);(urso(c,0,60,.7,'#e8b0c0') if i%3==1 else presente(c,0,60,170,150,CORES[i%5],'#ffffff',t));c.restore()
        elif 1<=u<1.7: estouro(c,200+i*113,1290,(u-1)/.7,CORES[i%5],16,300,i)
    brasas(c,t,540,1500,900,1200,40,7,'#ffd86a',.8)
def c_orf(c,t,d,T):
    k=Cam(c,t,d,(540,900,1.05),(540,930,1.4),vai=.35);k.p(1);c.drawRect(GR,tin('#2a3a78'));[c.drawPath(pol([(x,y),(x+120,y),(x+120,y+50),(x,y+50)]),tin(('#33458c','#26346e')[(i+j)%2],canto=5)) for j,y in enumerate(range(-200,2200,60)) for i,x in enumerate(range(-200+(j%2)*65,1300,130))];R=skia.Rect.MakeXYWH(150,480,780,980);c.drawRect(R,tin('#d88a34'));rad(c,540,800,620,'#ffd070',.35);c.save();c.clipRect(R);AURO(t);[bu(c,x,y,.74,mulher,t+i,pele=(3,0,1)[i],cabelo=('puffs','afro','longo')[i],roupa=(('#d8262e','#7a1028'),('#1fa86a','#0f5a4a'),('#8a3ad0','#4a1a7a'))[i],crianca=True,sorri=.9,pit=-.12,oy=-.4,ab=pis(t+.3*i,.7),gira=3*math.sin(t*3+i)) for i,(x,y) in enumerate(((290,1120),(790,1120),(540,1210)))];c.restore()
    for a in((130,460,820,30),(130,1450,820,46),(130,460,30,1000),(920,460,30,1000),(528,460,24,1000),(130,900,820,20)): c.drawRect(skia.Rect.MakeXYWH(*a),tin('#6a3a24'))
    c.drawPath(cur([(110,1454),(300,1420),(540,1440),(800,1416),(970,1454),(960,1480),(120,1480)]),tin('#eef4ff'));[(c.drawPath(oval(150+i*97,440+14*(i%2),14,18),tin(CORES[i%5])),rad(c,150+i*97,440,110,CORES[i%5],.5+.4*math.sin(t*5+i))) for i in range(9)];feixe(c,[(170,1400),(910,1400),(1150,2100),(-70,2100)],'#ffc04a',.4,24)
def c_chave(c,t,d,T):
    k=Cam(c,t,d,(540,900,1.1),(580,960,1.32),vai=.5);k.f(praca(t),.5,14);FEST(t);bu(c,420,1160,1.,valdir,t,barba=.6,sorri=1.,boca=BL(T),yaw=.45,ox=.8,oy=-.5,ab=.7*pis(t,.9));a=18*math.sin(t*5)*math.exp(-t*.7)
    def ch(c): c.save();c.translate(0,-86);c.rotate(a);c.drawPath(oval(0,50,34,34),tin('#6a3c10',22));c.drawPath(oval(0,50,34,34),tin('#ffc83a',12));forma(c,pol([(-9,80),(9,80),(9,250),(46,250),(46,226),(28,226),(28,206),(46,206),(46,184),(9,184)]),'#ffc83a',[(pol([(2,70),(60,70),(60,260),(2,260)]),'#b06a1a')],'#3a2208',5,3);c.restore()
    c.save();c.translate(420,1160);vbraco(c,(380,420),(330,-190),1,'punho',t,giro=0);c.save();c.translate(330,-140);c.scale(1.5,1.5);ch(c);c.restore();c.restore();brilhoX(c,755,1130,260,'#ffe08a',.75*max(0,math.sin(t*4)),t*40);brasas(c,t,740,1200,300,700,30,2,'#ffe08a',.8)
def c_sorri(c,t,d,T): vfala(c,t,d,T,(560,980,1.25),(540,930,1.85),praca(t),FEST,9,rO,barba=.9*(1-sm(.05,.35,t)),sorri=1.,ab=.6*pis(t,.8),yaw=.2-.3*sm(.4,.7,t),ox=.7-.7*sm(.4,.6,t),bf=False,gest=g_esfrega);brasas(c,t,540,1900,1000,1500,30,3,'#ffd86a',.7)
def c_carro(c,t,d,T):
    k=Cam(c,t,d,(540,1150,1.6),(540,1080,1.05),vai=.6);k.f(vila(t),.7,4);LUARF(t);y=1220;K='#120a14';b=5*math.sin(t*14)*math.exp(-t*2);c.save();c.translate(0,b);forma(c,pol([(130,1640),(120,1180),(210,800),(330,700),(750,700),(870,800),(960,1180),(950,1640)]),'#1f8a9a',[(pol([(620,680),(980,680),(980,1660),(760,1660)]),'#125468')],K,9,20);c.drawPath(pol([(220,1330),(260,830),(350,760),(730,760),(820,830),(860,1330)]),tin('#1a1030',canto=20));c.save();c.clipPath(pol([(220,1350),(260,830),(350,760),(730,760),(820,830),(860,1350)]));rad(c,540,1100,520,'#ffb84a',.8);pilha(c,t,540,1350,.80,12,5);c.restore();[(forma(c,pol([(540+s*400-46,1240),(540+s*400+46,1240),(540+s*400+46,1420),(540+s*400-46,1420)]),'#ff2a2a',(),K,6,10),rad(c,540+s*400,1330,360,'#ff2a1a',.85),risco(c,540+s*400,1330,330,'#ff4a3a',.5)) for s in(-1,1)];forma(c,pol([(110,1500),(970,1500),(960,1620),(120,1620)]),'#c8d4ea',[(pol([(100,1565),(980,1565),(980,1640),(100,1640)]),'#6a7aa8')],K,7,12);[c.drawPath(oval(540+s*300,1680,90,70),tin('#0c0814')) for s in(-1,1)];c.restore();fumo(c,t,250,1700,300,260,'#c8d8ff',.35,10,3,120);[brilhoX(c,x,yy,230,'#ffe08a',max(0,math.sin(t*4+i*2))**2,t*30) for i,(x,yy) in enumerate(((400,980),(660,1120),(540,860)))];neve(c,t,10)
def c_olho(c,t,d,T): olhosV(c,t,d,T,FEST,'#4a1a50',medo=0.,sorri=1.,ab=.7*pis(t,.7),ox=-.5+1.*sm(.7,.9,t),refl=rO,boca=BL(T));brasas(c,t,540,1300,700,700,20,3,'#ffd23d')
def d_neve(c,t,d,T): 
    vfala(c,t,d,T,(540,1040,1.05),(540,930,1.55),vila(t),LUARF,4,None,pit=-.22*sm(.4,.8,t),oy=-.8*sm(.4,.7,t),ox=.2,medo=.35*sm(1.3,1.8,t),yaw=-.2+.3*sm(.3,.8,t),nv=int(20+90*sm(.4,2,t)),gest=g_palma);u=sm(.0,1.1,t);x,y=700-150*u+30*math.sin(t*4),200+760*u;brilhoX(c,x,y,120,'#cfeaff',1.,t*70)
def telhado(c,t):
    c.drawPath(pol([(-300,1640),(540,1180),(1400,1660),(1400,2300),(-300,2300)]),tin('#1c1f4a'));[c.drawPath(cur([(-300,1700+j*90),(540,1240+j*90),(1400,1720+j*90)],False),tin('#0e1030',9)) for j in range(9)];c.drawPath(cur([(-320,1660),(100,1410),(540,1150),(980,1390),(1420,1670),(1400,1730),(980,1460),(700,1290),(540,1230),(380,1300),(100,1480),(-300,1730)]),tin('#e8f0ff'))
def d_rua(c,t,d,T):
    k=Cam(c,t,d,(540,1500,1.25),(560,900,1.12),vai=.75,vel=3.);k.p(.6);vila(t)(c);k.p(1);raios(c,690,430,1600,'#8fc0ff',.22,t,13,1);L.update(luar=AZ,lado=(-3,-4),luz=[],esc=.80,e=6.);a=sm(.5,1.,t);bu(c,620,690,.40,krampusP,t,yaw=-.3,ab=a,lingua=a,gira=-6+8*sm(.6,1.2,t),vento=1.);[risco(c,620+s*30,676,300,AZ,.8*a) for s in(-1,1)];telhado(c,t);neve(c,t*2,190,4);fumo(c,t,540,1900,1300,700,'#9ab8ff',.25,12,2,260);gelo(c,.8*sm(.4,1.8,t),5)
# ---- 3 ele está dentro
def e_quarta(c,t,d,T):
    k=Cam(c,t,d,(750,420,2.0),(540,960,1.03),trem=BATE(T),vai=.75);k.p(1);casa(t,T)(c);LAMPB(t,.6);bu(c,560-110*sm(.15,1.1,t),1010,.42,valdirP,t,f=t*1.9 if t<1.05 else None,medo=1.,yaw=.3,pit=-.15,ox=.6,oy=-.6,boca=BL(T),resp=math.sin(t*8));u=T-36.1;0<=u<.8 and(ONDA.append((750,340,u*1500,24*(1-u/.8))),G.update(cromo=.8*(1-u/.8)));G['piso']=1640
def e_pegada(c,t,d,T):
    k=Cam(c,t,d,(560,900,1.4),(520,1250,1.12),vai=.5);k.p(1);c.drawRect(GR,tin('#5a3030'));[(c.drawPath(pol([(540+i*120,300),(540+i*120+5,300),(540+i*330+16,2300),(540+i*330,2300)]),tin('#1a0a14')),) for i in range(-9,10)];r=random.Random(3);[c.drawRect(skia.Rect.MakeXYWH(r.uniform(-300,1300),r.uniform(300,2000),r.uniform(80,240),4),tin('#3a1c22')) for _ in range(60)];lumi(c,'#3a3f86',[(960,300,1000,'#ffb050',.65),(520,1200,900,'#5ac0ff',.55)]);feixe(c,[(-100,200),(200,200),(760,2000),(100,2000)],'#7fb0ff',.3,30)
    for i,(x,y,e) in enumerate(((690,560,.62),(420,730,.78),(690,960,1.0),(400,1250,1.28),(700,1640,1.62))): a=min(1,max(0,(t-.12-i*.36)/.26));pegada(c,x,y,e,a,(-1)**i*7,.72);0<a<1 and(estouro(c,x,y,a,AZ,18,330*e,i),anel(c,x,y,a,300*e,AZ));a>0 and fumo(c,t,x,y,70*e,170*e,'#bfeaff',.22,5,i,60*e)
    neve(c,t,20)
def e_val(c,t,d,T): vfala(c,t,d,T,(540,960,1.3),(540,940,1.9),casa(t,T),lambda t:(LAMPB(t,.5),L['luz'].append((0,900,900,'#2ab8ff',.5))),medo=1.,oy=.7-.8*sm(.5,.6,t),pit=.15-.12*sm(.5,.7,t),ox=0.,refl=rL([0,0,0,0,1]),gest=g_medo)
def e_casco(c,t,d,T):
    k=Cam(c,t,d,(540,1000,1.0),(540,960,1.9),vai=.45);k.p(1);c.drawRect(GR,tin('#43262c'));[c.drawRect(skia.Rect.MakeXYWH(x,-300,6,2700),tin('#1a0a14')) for x in range(-200,1400,170)];lumi(c,'#3a4aa0',[(540,960,900,'#9ae0ff',.9)]);raios(c,540,960,1100,AZ,.30,t,14,3);pegada(c,540,960,2.6,.75+.25*sm(0,.7,t),4);brasas(c,t,540,1100,700,900,40,5,AZ,.8);fumo(c,t,540,1100,400,700,'#bfeaff',.25,12,3,150);[brilhoX(c,x,y,170,'#dffaff',max(0,math.sin(t*6+i*2.2)),t*40) for i,(x,y) in enumerate(((400,760),(700,800),(720,1200),(380,1180)))]
def e_ultima(c,t,d,T):
    u=T-43.;tr=on=1. if u<0 else max(0,1-u/.10);k=Cam(c,t,d,(540,760,1.5),(540,980,1.12),trem=BATE(T)*1.4);k.f(casa(t,T,[0,0,0,0,0],arv=.1,pres=False),.5,10);LAMPB(t,1.4*on);L['esc']=.88*(1-on);bu(c,540,1230,.80,valdir,t,medo=1.,pit=-.3,oy=-.95,ox=0.,ab=1.,refl=rL([0,0,on,0,0]),resp=math.sin(t*9));p=on*(.75+.25*math.sin(t*50)*(t>.3));lampada(c,t,540,330,p,2.1,1);estouro(c,540,560,u/.6,'#ffc25a',50,1000,7);u>0 and u<.12 and brilhoX(c,540,560,1400,'#ffffff',1-u/.12);0<u and ONDA.append((540,560,u*1500,28*max(0,1-u/.8)))
def e_escuro(c,t,d,T):
    k=Cam(c,t,d,(540,940,1.3),(540,930,1.8),vai=.3);k.p(1);c.drawRect(GR,tin('#040312'));luzp('#3a6aff',(3,-3),[],esc=.90);bu(c,540,960,1.,valdir,t,medo=1.,boca=BL(T),ox=-.8+1.6*sm(.45,.6,t),yaw=.25*sm(.5,.7,t),ab=pis(t,.35));[(c.drawPath(oval(540+s*79+(-9+18*sm(.45,.6,t)),940,30,26*pis(t,.35)+1),tin('#dfe9ff',a=.55)),c.drawPath(oval(540+s*79+(-19+38*sm(.45,.6,t)),940,8,8),tin('#05040f'))) for s in(-1,1)];bafo(c,t,570,1150,.6);gelo(c,.9*sm(0,.8,t),2)
def f_olhos(c,t,d,T):
    a=sm(.2,.35,t)*(1-.95*(abs(t-.62)<.06));f=sm(.85,1.15,t);k=Cam(c,t,d,(850,1240,1.5),(830,1200,2.1),vai=.3);k.p(1);casa(t,T,[0]*5,.95*f,1.,a,arv=0.,pres=True)(c);raios(c,850,1240,1200,AZ,.34*f+.12*a,t,14,3);fumo(c,t,850,1400,500,500,'#9ae0ff',.35*a,14,1,150);f>0 and(brasas(c,t,850,1400,400,900,50,2,AZ),estouro(c,850,1250,(t-.85)/.7,AZ,50,900,2));0<t-.85<.7 and ONDA.append((W/2,H*.52,(t-.85)*1600,26*(1-(t-.85)/.7)));gelo(c,.8,2)
def f_sai(c,t,d,T):
    u=1-(1-min(1,t/.85))**3;k=Cam(c,t,d,(540,1250,1.35),(540,930,1.0),trem=.5*pul(t,.1,3)+imp(t,.8,.8),vai=.8);k.p(1);casa(t,T,[0]*5,1.,1.,0.,arv=0.,pres=False)(c);raios(c,540,1100,1700,AZ,.36,t,16,3);fumo(c,t,540,1650,900,1100,'#5aa8ff',.35,18,1,240);GELO(t);c.save();c.translate(850-310*u,1300-500*u);e=.22+.50*u;c.scale(e,e);c.rotate(14*(1-u));kbraco(c,(-420,430),(-600-40*math.sin(t*3),150),-1,'aberta',t,giro=-30,L1=330);krampusP(c,t,ab=1.,boca=.75*sm(.4,.8,t),yaw=-.3*(1-u),raiva=1.,vento=1.,pit=.08);kbraco(c,(420,430),(600+40*math.sin(t*3),150),1,'aberta',t,giro=30,L1=330);c.restore();estouro(c,850-200*u,1250,t/.9,AZ,60,1300,5);brasas(c,t,540,1800,1200,1700,70,2,AZ,1.3);neve(c,t*3,120,3);G['cromo']=.7*pul(t,0,3);t<.8 and ONDA.append((W*.7,H*.6,t*1700,34*(1-t/.8)))
def kfala(c,t,d,T,a,b,fn=None,e=1.,xy=(540,900),bracos=False,**q):
    k=Cam(c,t,d,a,b,vai=.5,mao=.9);k.f(fn or casa(t,T,[0]*5,1.,1.,0.,arv=.0,pres=False),.6,8);raios(c,850,1300,1500,AZ,.26,t,13,3);fumo(c,t,540,1900,1200,900,'#3a7aff',.30,14,1,260);GELO(t);E_=EN(T,'k');A=dict(boca=BL(T,'k'),yaw=.14*noi(t,1),pit=.12+.10*E_,gira=3*noi(t*.9,2)+4*E_,ab=.9*pis(t,1.2),resp=math.sin(t*2.4),raiva=.6+.4*E_,vento=.6*noi(t*2,3));A.update(q);c.save();c.translate(*xy);c.scale(e,e);krampus(c,t,**A)
    if bracos: u=1-(1-min(1,max(0,t-.1)/.5))**3;kbraco(c,(430,440),(395,900-560*u-50*E_+10*math.sin(t*3)),1,'aberta',t,giro=8+10*E_+4*math.sin(t*2.2),L1=330)
    c.restore();bafo(c,t,xy[0],xy[1]+190*e,.3+BL(T,'k'),2,1.6)
    for i,x in enumerate((-186,-66,66,186)): brilhoX(c,xy[0]+x*e,xy[1]+(590 if abs(x)>100 else 660)*e,150,'#ffd05a',max(0,math.sin(t*3.1+x))**2,t*40)
    brasas(c,t,540,1900,1200,1600,46,2,AZ);neve(c,t*1.6,50,5);return k
def f_fala(c,t,d,T): kfala(c,t,d,T,(540,1150,1.35),(540,930,1.0),e=.92,bracos=True)
def g_val(c,t,d,T): 
    k=vfala(c,t,d,T,(540,1050,1.0),(540,960,1.35),casa(t,T,[0]*5,1.,1.,0.,arv=0.),GELO,ref=rK(),medo=1.,yaw=.1*math.sin(t*8),pit=-.12,oy=-.6,ox=0.,gira=4*math.sin(t*7));c.save();c.translate(540,1000);vbraco(c,(-400,460),(-292,330+16*math.sin(t*13)),-1,'aberta',t,giro=-10);vbraco(c,(400,460),(292,336-16*math.sin(t*12)),1,'aberta',t,giro=10);c.restore();neve(c,t*2,40,2)
def g_tira(c,t,d,T): kfala(c,t,d,T,(540,900,1.05),(540,860,1.75),pit=.22-.1*sm(.2,.6,t),gira=-10*sm(.0,.5,t),raiva=1.,ox=0.,oy=.4)
def puxa(c,t,T,x,y,e,neg,**q):
    f=math.sin(t*9);c.save();c.translate(x,y);c.scale(e,e);valdir(c,t,neg=neg,**q);vbraco(c,(-400,450),(-172,-190-26*f),-1,'punho',t,neg,giro=28);vbraco(c,(400,450),(190,-196+20*f),1,'punho',t,neg,giro=-28);c.restore()
def h_puxa(c,t,d,T):
    k=Cam(c,t,d,(540,1150,1.0),(540,1000,1.22),trem=.25*abs(math.sin(t*9)),vai=.6,mao=1.6);k.f(casa(t,T,[0]*5,1.,1.,0.,arv=0.),.6,6);raios(c,540,900,1400,AZ,.2,t,12,3);GELO(t);puxa(c,t,T,540,1050,.98,.15*t/d,medo=1.,boca=BL(T),ab=pis(t,.5),gira=6*math.sin(t*9),yaw=.15*math.sin(t*4.5),refl=rK());brasas(c,t,540,1900,1200,1600,40,2,AZ);neve(c,t*2,50,2)
def h_costura(c,t,d,T):
    u=sm(0,.95,t);k=Cam(c,t,d,(430,1120,1.8),(560,1010,2.0),vai=.4,trem=.1);k.p(1);c.drawRect(GR,tin('#0c0a30'));GELO(t);bu(c,540,520,1.1,valdir,t,medo=1.);c.save();r=random.Random(5);P=[(540+math.cos(a)*(40+900*u)*(1+.16*math.sin(a*9+t*4)),1080+math.sin(a)*(40+900*u)*(1+.16*math.cos(a*7))) for a in np.linspace(0,6.28,60)[:-1]];c.clipPath(pol(P),skia.ClipOp.kIntersect,True);bu(c,540,520,1.1,valdir,t,medo=1.,neg=1.);c.restore();p=pol(P);c.drawPath(p,tin(AZ,22,blur=14,mode=skia.BlendMode.kPlus));c.drawPath(p,tin('#eafcff',6,mode=skia.BlendMode.kPlus))
    for i in range(14): an=6.28*i/14+.3;Q=[(540+math.cos(an+.12*math.sin(j*2.1+i))*j*130*u,1080+math.sin(an+.12*math.sin(j*1.7+i))*j*130*u) for j in range(8)];c.drawPath(pol(Q,False),tin(AZ,5,a=.8,mode=skia.BlendMode.kPlus,blur=2))
    brasas(c,t,540,1300,900,900,60,4,AZ,1.6);estouro(c,540,1080,t/.8,AZ,40,800,3)
def h_rosto(c,t,d,T):
    n=.35+.25*t/d;k=Cam(c,t,d,(540,960,1.3),(540,930,1.75),vai=.45,mao=1.6);k.f(casa(t,T,[0]*5,1.,1.,0.,arv=0.),.6,8);GELO(t);puxa(c,t,T,540,1000,1.,n,medo=1.,boca=BL(T),ab=pis(t,.8),gira=5*math.sin(t*9),azul=.2,refl=rK(),chif=.0);bafo(c,t,560,1190,BL(T));brasas(c,t,540,1900,1200,1600,40,2,AZ);gelo(c,.5*t/d,4)
def h_azul(c,t,d,T): olhosV(c,t,d,T,GELO,'#0a0a3a',neg=.6,azul=sm(.1,.6,t),ox=0.,ab=1.);u=sm(.1,.6,t);[(risco(c,540+s*80,922,520,AZ,.45*u),brilhoX(c,540+s*64,900,90*u,AZ,.5*u,t*60)) for s in(-1,1)]
def h_dev(c,t,d,T):
    k=Cam(c,t,d,(540,1000,1.25),(540,980,1.0),vai=.55);k.f(casa(t,T,[0]*5,1.,1.,0.,arv=0.,pres=False),.6,7);raios(c,540,700,1600,AZ,.28,t,14,2);GELO(t);bu(c,560,640,.95,krampus,t,pit=.3,oy=.9,boca=.1,ab=.9,gira=4*noi(t,3),resp=math.sin(t*2));fumo(c,t,540,1700,1100,800,'#3a7aff',.28,12,1,240);GELO(t);c.save();c.translate(470,1380);c.scale(.78,.78);valdir(c,t,medo=1.,neg=.7,azul=.5,boca=BL(T),pit=-.1,gira=5*math.sin(t*6),chif=.25*t/d,ab=pis(t,.6),refl=rK());vbraco(c,(-390,460),(-190,430+14*math.sin(t*11)),-1,'punho',t,.7,giro=20);vbraco(c,(390,460),(180,430+14*math.sin(t*11)),1,'punho',t,.7,giro=-20);c.restore();brasas(c,t,540,1900,1200,1600,46,2,AZ);neve(c,t*2,50,2)
def h_dev2(c,t,d,T): vfala(c,t,d,T,(540,900,1.25),(540,960,1.75),casa(t,T,[0]*5,1.,1.,0.,arv=0.),GELO,ref=rK(),medo=1.,neg=.8,azul=.6,chif=.25+.35*t/d,pit=-.12,oy=-.5,ox=0.,gira=5*math.sin(t*6),gest=g_reza);brasas(c,t,540,1900,1200,1600,46,2,AZ);gelo(c,.5,4)
def i_fala(c,t,d,T): kfala(c,t,d,T,(560,1350,1.7),(540,900,1.0),e=.92,bracos=True,raiva=.9)
def i_garra(c,t,d,T):
    u=sm(.5,d-.15,t)**2;k=kfala(c,t,d,T,(540,900,1.15),(540,860,1.45),raiva=1.);c.save();c.translate(540,1500-560*u);e=.6+3.8*u;c.scale(e,e);GELO(t);c.rotate(-8+10*u);mao(c,0,0,0,'aberta',gar()['pl'],1.4,t,un='#efe2c4');c.restore();G['fade']=sm(d-.35,d-.08,t)
# ---- 4 manhã
def manha(t):
    def fn(c):
        g=skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,-200),(0,1450)],[C('#3a4ab0'),C('#e86a8a'),C('#ffc86a')],[0,.55,1]));c.drawRect(GR,g);rad(c,540,1280,800,'#ffa04a',.40);c.drawPath(oval(540,1270,150,150),tin('#fff4c8'));raios(c,540,1270,2000,'#ffb86a',.16,t,16,2,.05)
        for i in range(6): x=((i*310+t*16)%1700)-300;nuvem(c,x,260+i*120,190+i*18,.75,'#ffb0a0',i) if False else c.drawPath(cur([(x-200,300+i*115),(x-60,270+i*115),(x+90,284+i*115),(x+240,304+i*115),(x+40,320+i*115)]),tin('#ff9a9a',a=.6,blur=3))
        c.drawPath(cur([(-900,1500),(100,1330),(500,1400),(1000,1320),(1980,1500),(1980,2900),(-900,2900)]),tin('#a88ad0'));c.drawPath(cur([(-900,1620),(200,1480),(700,1560),(1300,1470),(1980,1600),(1980,2900),(-900,2900)]),tin('#cdb4e0'))
    return fn
def casaP(c,x,Y,i,t,ab=0.):
    co=('#c8485a','#3a8a9a','#d8883a','#5a5ab8','#4a9a6a')[i%5];K='#1a0e1e';forma(c,pol([(x-250,Y-620),(x+250,Y-620),(x+250,Y),(x-250,Y)]),co,[(pol([(x+80,Y-640),(x+280,Y-640),(x+280,Y+9),(x+140,Y+9)]),mistura(co,'#2a1050',.45))],K,7,4);[c.drawRect(skia.Rect.MakeXYWH(x-244,Y-560+j*70,488,5),tin(mistura(co,'#1a0a30',.35))) for j in range(8)];forma(c,pol([(x-310,Y-600),(x,Y-930),(x+310,Y-600)]),'#d8ccf0',[(pol([(x+20,Y-960),(x+340,Y-590),(x+80,Y-590)]),'#8f80c8')],K,7,8)
    porta(c,x-60,Y,190,380,.35,0,('#7a2430','#2a4a6a','#6a3a24')[i%3],'#ffc04a');c.drawPath(oval(x-60,Y-270,44,44),tin('#1f7a4a',24));c.drawPath(oval(x-60,Y-270,44,44),tin('#38a86a',10));[c.drawPath(oval(x-60+44*math.cos(q),Y-270+44*math.sin(q),8,8),tin('#ff3d4d')) for q in np.linspace(0,6.28,7)]
    c.drawRect(skia.Rect.MakeXYWH(x+90,Y-420,110,150),tin('#f0a850'));c.drawRect(skia.Rect.MakeXYWH(x+90,Y-420,110,150),tin('#fff4ff',11));c.drawRect(skia.Rect.MakeXYWH(x+142,Y-420,8,150),tin('#fff4ff'));rad(c,x+145,Y-345,200,'#ff9a3a',.25);[(c.drawPath(oval(x-290+j*64,Y-590+12*(j%2),11,14),tin(CORES[(i+j)%5])),rad(c,x-290+j*64,Y-590,70,CORES[(i+j)%5],.5)) for j in range(10)]
    presente(c,x-60,Y+36,150,130,CORES[(i*2+1)%5],'#ffffff',t,i)
def rua_m(c,t,x0,n=8):
    for i in range(-2,n): casaP(c,x0+i*640,1330,i%5,t)
    c.drawRect(skia.Rect.MakeLTRB(-3000,1325,6000,3000),tin('#b9a4dc'));c.drawPath(cur([(-3000,1330)]+[(x,1330+16*math.sin(x*.01)) for x in range(-2800,5800,200)]+[(6000,1330),(6000,1370),(-3000,1370)]),tin('#e6d8f6'))
    for i in range(-2,n): presente(c,x0+i*640-60,1372,150,130,CORES[(i%5*2+1)%5],'#ffffff',t,i);[pegada(c,x0+i*640-60+(-1)**j*34+j*20,1440+j*105,.36+j*.10,1.,0,.6,True) for j in range(5)]
def j_manha(c,t,d,T):
    k=Cam(c,t,d,(540,700,1.3),(540,1050,1.0),vai=.6,vel=2.5);k.f(manha(t),.5,2);rua_m(c,t,-60);AURO(t);feixe(c,[(460,1000),(620,1000),(1500,2100),(-400,2100)],'#ffb06a',.16,30);poeira(c,t,n=60,cor='#fff0c0');G['fade']=1-sm(0,.4,t);brilhoX(c,700,420,420,'#ffc88a',.5,8)
def j_portas(c,t,d,T):
    k=Cam(c,t,d,(540,1130,1.35),(540,1130,1.25),vai=.3);k.f(manha(t),.5,3);x=200-880*t+60*math.sin(t*2);rua_m(c,t,x,8);feixe(c,[(460,900),(620,900),(1600,2100),(-500,2100)],'#ffb06a',.13,30);poeira(c,t*2,n=50,cor='#fff0c0');G['chic2']=.35
def j_crianca(c,t,d,T):
    k=Cam(c,t,d,(540,1130,1.05),(540,1040,1.45),vai=.5);k.p(1);c.drawRect(GR,tin('#c8485a'));[c.drawRect(skia.Rect.MakeXYWH(-300,j*110-200,1700,8),tin('#7a2440')) for j in range(22)];c.drawRect(skia.Rect.MakeXYWH(210,330,660,1300),tin('#d8c8ec'));c.drawRect(skia.Rect.MakeXYWH(250,370,580,1260),tin('#e08a30'));rad(c,540,1000,560,'#ffb84a',.5);raios(c,540,1000,1400,'#ffc06a',.14,t,14,2);AURO(t);j=-26*abs(math.sin(t*7));bu(c,540,1010+j,.86,mulher,t,pele=0,cabelo='puffs',roupa=('#1fa86a','#0f5a4a'),crianca=True,sorri=1.,boca=.4+.4*math.sin(t*9)**2,gira=6*math.sin(t*7),ab=pis(t,1.1));presente(c,540,1660+j,520,400,'#d8262e','#ffd05a',t);brasas(c,t,540,1500,700,1300,60,3,'#ffe08a');c.drawRect(skia.Rect.MakeLTRB(-900,1650,1980,3000),tin('#cbbce6'));[brilhoX(c,x,y,240,'#ffe8a0',max(0,math.sin(t*5+i*2)),t*30) for i,(x,y) in enumerate(((300,1300),(780,1380),(540,1230)))]
def j_peg(c,t,d,T):
    k=Cam(c,t,d,(540,1750,1.25),(540,700,1.1),vai=.45,vel=3.);k.p(1);c.drawRect(GR,tin('#b0a0dc'));r=random.Random(4);[c.drawPath(oval(r.uniform(-200,1300),r.uniform(-300,2300),r.uniform(80,260),r.uniform(20,60)),tin(('#d0c4f0','#9484c8')[i%2],a=.7,blur=14)) for i in range(40)]
    for i in range(11): y=2150-i*230;pegada(c,380+(-1)**i*66+40*math.sin(i*.7),y,.95,1.,6,1.,True);x=740+(-1)**i*46+40*math.sin(i*.7);q=i/10;pegada(c,x,y+60,.68,1.,-4,1.,True) if i>4 else(c.drawPath(oval(x,y+30,38,66),tin('#5a74b8')),c.drawPath(oval(x,y+118,30,30),tin('#5a74b8')))
    lumi(c,'#8a80c8',[(540,300,1100,'#e8a070',.6)]);feixe(c,[(300,-300),(700,-300),(1300,1900),(300,1900)],'#ff9a5a',.16,40);u=sm(1.1,1.7,t);[rad(c,380+(-1)**i*66+40*math.sin(i*.7),2150-i*230,170,AZ,.55*u) for i in range(11)];neve(c,t,60);gelo(c,.6*u,5)
def l_teto(c,t,d,T):
    k=Cam(c,t,d,(540,1250,1.3),(560,860,1.05),vai=.6,vel=2.6);k.p(.6);vila(t)(c);k.p(1);raios(c,690,430,1700,'#8fc0ff',.24,t,13,1);L.update(luar=AZ,lado=(-3,-4),luz=[(-300,-200,900,'#2a7aff',.4)],esc=.45,e=5.);bu(c,690,700,.42,krampusP,t,yaw=-.2,ab=1.,vento=noi(t,1),boca=.1);bu(c,330,980,.28,valdirP,t,br='solto',neg=1.,azul=1.,chif=1.,yaw=.2,ab=1.);[risco(c,690+s*32,682,260,AZ,.6) for s in(-1,1)];telhado(c,t);neve(c,t,130,4);u=(t-1.4)/.9;0<u<1 and anel(c,640,960,u,700,'#ffd05a')
def final(c,t,d,T,a,b,**q):
    k=Cam(c,t,d,a,b,vai=.35,mao=.8);k.f(vila(t),.6,6);raios(c,690,430,1700,'#8fc0ff',.2,t,13,1);GELO(t);bu(c,850,640,.72,krampus,t,ab=.8*pis(t,1.7),yaw=-.4,pit=.15,ox=0.,oy=.3,boca=.05,resp=math.sin(t*2));c.save();c.translate(480,1090);GELO(t);E_=EN(T);valdir(c,t,**{**dict(neg=1.,azul=1.,chif=1.,boca=BL(T),yaw=.12*noi(t,2),pit=.05+.04*E_,gira=-3+3*noi(t*.8,2)-2*E_,ab=.72*pis(t,1.3),ox=0.,resp=math.sin(t*2.4),sorri=.25),**q});return k
def l_cont(c,t,d,T): k=final(c,t,d,T,(560,1100,1.05),(540,1030,1.3));g_sobe(c,t,EN(T),1.);c.restore();neve(c,t,90,4);bafo(c,t,500,1280,BL(T))
def m_final(c,t,d,T):
    k=final(c,t,d,T,(540,1100,1.0),(520,1040,1.32));a=10*math.sin(t*3.2)
    def ob(c): sino(c,t,0,-40,.62,a,.7)
    vbraco(c,(395,460),(400,330),1,'segura',t,1.,giro=0);c.save();c.translate(395,345);sino(c,t,0,0,.62,a,.8);c.restore();c.restore();neve(c,t,90,4);[anel(c,870,1560,((t*.6+q)%1),620,'#ffd05a',.35) for q in(0,.5)];bafo(c,t,500,1280,BL(T));gelo(c,.55*t/d,6)
def m_olho(c,t,d,T): olhosV(c,t,d,T,GELO,'#0a0a3a',medo=0.,neg=1.,azul=1.,ox=0.,ab=.8*pis(t,.3),boca=BL(T),chif=1.,yaw=0.,sorri=.4*sm(.4,1.,t));[(risco(c,540+s*80,922,620,AZ,.40),brilhoX(c,540+s*62,900,95,AZ,.5,t*40*s)) for s in(-1,1)];gelo(c,.8,6)
def m_sino(c,t,d,T): grande(c,t,d,T,83.,(1.05,1.6));G['fade']=sm(.28,.55,T-83.)
FPS=30
CENAS=[('a_sino',0,a_sino),('a_val',1.3,a_val),('a_luzes',3.12,a_luzes),('a_olhos',4.9,a_olhos),('a_apaga',6.6,a_apaga),('b_val2',7.75,b_val2),('b_dois',10.0,b_dois),('b_val3',11.5,b_val3),('b_janela',12.85,b_janela),('b_pres',14.65,b_pres),
('c_praca',16.05,c_praca),('c_foto',20.05,c_foto),('c_doa',21.95,c_doa),('c_orf',24.3,c_orf),('c_chave',25.65,c_chave),('c_sorri',27.3,c_sorri),('c_carro',28.65,c_carro),('c_olho',30.1,c_olho),('d_neve',31.7,d_neve),('d_rua',34.1,d_rua),
('e_quarta',35.95,e_quarta),('e_pegada',37.5,e_pegada),('e_val',39.5,e_val),('e_casco',41.05,e_casco),('e_ultima',42.2,e_ultima),('e_escuro',43.4,e_escuro),('f_olhos',44.35,f_olhos),('f_sai',46.0,f_sai),('f_fala',47.3,f_fala),('f_olhoK',49.0,olhosK),('g_val',49.95,g_val),('g_tira',51.65,g_tira),
('h_puxa',53.75,h_puxa),('h_costura',55.05,h_costura),('h_rosto',56.15,h_rosto),('h_azul',57.6,h_azul),('h_dev',58.3,h_dev),('h_dev2',59.6,h_dev2),('i_fala',61.45,i_fala),('i_garra',63.5,i_garra),('j_manha',65.8,j_manha),('j_portas',68.2,j_portas),('j_crianca',70.6,j_crianca),('j_peg',72.7,j_peg),
('l_teto',75.1,l_teto),('l_cont',77.8,l_cont),('m_final',79.25,m_final),('m_olho',81.85,m_olho),('m_sino',82.85,m_sino)]
CHIC={'a_luzes','c_foto','c_chave','c_carro','e_quarta','f_sai','g_val','h_dev','i_fala','j_portas','b_val2','c_praca'}
SAT=np.array([[1.20,-.12,-.05],[-.045,1.13,-.055],[-.045,-.12,1.20]],np.float32);gy,gx=np.mgrid[0:H:4,0:W:4].astype(np.float32)
def quadro(T,k=0):
    i=max(j for j,s in enumerate(CENAS) if s[1]<=T+1e-6);n,a,fn=CENAS[i];d=(CENAS[i+1][1] if i+1<len(CENAS) else FIM)-a;t=T-a;G.update(flash=0.,cor='#ffffff',cromo=0.,frio=0.,bloom=1.15,fade=0.,piso=0,chic2=0);ONDA.clear();luzp();s=skia.Surface(W,H);c=s.getCanvas();c.clear(skia.ColorBLACK);nn=c.getSaveCount();fn(c,t,d,T);c.restoreToCount(nn);v=skia.Paint(Shader=skia.GradientShader.MakeRadial((W/2,H*.47),1250,[C('#060a20',0),C('#060a20',.06),C('#04060f',.62)],[0,.55,1]));c.drawRect(skia.Rect.MakeWH(W,H),v);grao(c,int(T*8),.28);x=s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].copy()
    for ox,oy,R,f in ONDA:
        dx,dy=gx-ox,gy-oy;r=np.sqrt(dx*dx+dy*dy)+1;q=f*np.exp(-((r-R)/90)**2)/r;x=cv2.remap(x,cv2.resize(gx-dx*q,(W,H)),cv2.resize(gy-dy*q,(W,H)),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return cv2.transform(pos(x,k,T,max(0,1-t/.17)**1.5*.9 if n in CHIC else 0),SAT)
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='v':
        r=[]
        for x in sys.argv[3:]:
            try: r.append(cv2.resize(quadro(float(x)),(360,640),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-420:]);r.append(np.zeros((640,360,3),np.uint8))
        cv2.imwrite(B+f'k9/{sys.argv[2]}.jpg',np.hstack(r))
    else:
        for i in range(int(sys.argv[1]),int(sys.argv[4]),int(sys.argv[2])):
            if i>=int(sys.argv[3]): cv2.imwrite(B+f'k9/f/{i:04d}.jpg',quadro(i/FPS,i),[1,96])
