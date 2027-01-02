"""base.py — cenário, objetos e efeitos do vídeo do Krampus"""
import sys;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/k9','/tmp/claude-0/s/651813703852/scratchpad/d8']
import palco
from krampus import *
VOZ=dict(v0_0=.9,v1_0=7.1,v2_1=12.9,v3_0=16.2,v4_0=22.0,v5_0=28.7,v6_1=32.2,v7_0=36.5,v8_0=43.5,k0_0=47.3,v9_0=50.0,k1_0=51.8,v10_0=53.9,v11_1=58.3,k2_0=61.6,v12_1=66.4,v13_0=72.9,v14_0=75.4,v15_0=79.4)
W_={}
for i in range(4): W_.update(json.load(open(B+f'k9/w{i}.json')))
W_={k:[(w.replace('40','quarenta'),a,b) for w,a,b in v] for k,v in W_.items() if k in VOZ}
palco.PV.clear();palco.PV.update(W_);palco.VOZ.clear();palco.VOZ.update(VOZ)
BL=lambda T,q='v': sum(boca(n,T) for n in VOZ if n[0]==q)
EN=lambda T,q='v': sum(enf(n,T) for n in VOZ if n[0]==q)
SINO=[.15,3.25,6.75,36.1,43.0,83.0]           # badaladas: cada uma apaga uma luz
BATE=lambda T:sum(imp(T,x,.8) for x in SINO)
ONDA=[]                                      # ondas de choque que entortam a imagem: (x,y,raio,força)
AZ='#4ad8ff';CORES=('#ff3d4d','#3df08a','#ffd23d','#3da8ff','#ff7ae0')
def brilhoX(c,x,y,r,cor='#ffffff',a=1.,g=0.):
    """estrela de lente"""
    if a<=.02: return
    c.save();c.translate(x,y);c.rotate(g)
    for q,k in((0,1.),(90,.62),(45,.34),(135,.34)): c.save();c.rotate(q);c.drawPath(pol([(-r*k,0),(0,-r*.026),(r*k,0),(0,r*.026)]),tin(mistura(cor,'#ffffff',.6),a=a,mode=skia.BlendMode.kPlus));c.restore()
    c.restore();rad(c,x,y,r*.55,cor,.7*a)
def anel(c,x,y,u,R,cor,a=1.):
    if not 0<u<1: return
    e=1-(1-u)**2.2
    for k,w,q in((1,30,.30),(1,9,.85),(.80,5,.45),(.62,3,.3)): c.drawPath(oval(x,y,R*e*k,R*e*k),tin(cor,w*(1-u)+1,a=a*q*(1-u),blur=0 if w<20 else 14,mode=skia.BlendMode.kPlus))
def risco(c,x,y,L0,cor,a): c.drawPath(pol([(x-L0,y),(x,y-5),(x+L0,y),(x,y+5)]),tin(mistura(cor,'#ffffff',.4),a=min(1,a),mode=skia.BlendMode.kPlus,blur=3))
def sino(c,t,x,y,e,ang=0.,g=.4,esc=1.):
    c.save();c.translate(x,y);c.scale(e,e);c.rotate(ang);K='#1a0c08';rad(c,0,190,430,'#ffb02e',.42*g);c.drawPath(oval(0,-10,34,40),tin('#6a3c10',26));c.drawPath(oval(0,-10,34,40),tin('#e6a02e',13))
    c.save();c.rotate(-ang*1.5);c.drawPath(pol([(0,60),(0,390)],False),tin('#2a160c',18));forma(c,oval(0,400,44,48),'#a86a1e',[(oval(14,412,36,40),'#5a3010')],K,6,0);c.restore()
    P=[(-60,28),(0,14),(60,28),(112,90),(134,210),(160,300),(226,362),(232,392),(-232,392),(-226,362),(-160,300),(-134,210),(-112,90)];corpo=pol(P)
    forma(c,corpo,'#e29a26',[(pol([(40,0),(260,0),(260,420),(96,420),(70,220)]),'#a8621a'),(pol([(104,60),(260,60),(260,420),(176,420),(120,250)]),'#5e2f14'),(pol([(-250,420),(-140,300),(-116,120),(-70,40),(-46,50),(-86,130),(-100,300),(-180,420)]),'#ffd05a')],K,8,12)
    c.save();c.clipPath(corpo,skia.ClipOp.kIntersect,True);u=(t*.42)%1.5-.25
    for k,w,a in((0,46,.55),(74,16,.4)): X=-260+u*560+k;c.drawPath(pol([(X,-20),(X+w,-20),(X+w-70,430),(X-70,430)]),tin('#fff2b8',a=a*(.4+.6*g),blur=5,mode=skia.BlendMode.kPlus))
    c.drawPath(oval(20,470,250,130),tin(AZ,a=.30*g,blur=18,mode=skia.BlendMode.kPlus));c.restore()
    for yy,w in((262,152),(290,164)): c.drawPath(cur([(-w,yy),(0,yy+20),(w,yy)],False),tin('#5e2f14',7))
    for i in range(6):                                                    # floco de gelo gravado, aceso
        c.save();c.translate(0,186);c.rotate(i*60)
        for co,w,a in(('#5e2f14',12,1.),(AZ,5,.35+.65*g)): c.drawPath(pol([(0,0),(0,-58)],False),tin(co,w,a=a));[c.drawPath(pol([(0,-34),(s*17,-50)],False),tin(co,w*.8,a=a)) for s in(-1,1)]
        c.restore()
    rad(c,0,186,120,AZ,.55*g)
    brilhoX(c,-92,110,150*(.6+.4*g),'#ffe08a',.55+.45*g,t*20);brilhoX(c,206,372,110,'#ffd05a',.4+.4*math.sin(t*5)**2,-t*14);c.restore()
def pinheiro(c,t,x,Y,e=1.,on=1.,s=0):
    c.save();c.translate(x,Y);c.scale(e,e);c.drawRect(skia.Rect.MakeXYWH(-30,-90,60,90),tin('#3a2018'));r=random.Random(s)
    for i in range(4):
        y=-80-i*150;w=270-i*56;n=7;b=6*math.sin(t*1.3+i);P=[(b*1.6,y-250)]+[(w*(.35+.65*k),y-250+250*k) for k in(.45,1.)]+[(w-2*w*j/n,y+(26 if j%2 else -6)) for j in range(1,n)]+[(-w,y),(-w*.64,y-138)];forma(c,pol(P),'#1f6a4a',[(pol([(20,y-300),(400,y-300),(400,y+60),(60,y+60)]),'#124034'),(pol([(-400,y-300),(-20,y-300),(-w*.62,y+40),(-400,y+40)]),'#38966a')],'#07140f',5,5)
        for j in range(5): X=-w*.74+j*w*.37;Yy=y-34+20*math.sin(j*1.6);co=CORES[(i+j)%5];p=on*(.45+.55*max(0,math.sin(t*3.4+i*1.9+j*2.3)));c.drawPath(oval(X,Yy,13,15),tin(mistura('#20283a',co,.25+.75*on)));c.drawPath(oval(X-4,Yy-5,4,4),tin('#ffffff',a=.8*on+.1));on>.02 and rad(c,X,Yy,100,co,.75*p)
    if on>.02: brilhoX(c,0,-790,230,'#ffe28a',.9*on,t*16)
    c.drawPath(pol([(math.sin(k*math.pi/5)*(46 if k%2==0 else 20),-790-math.cos(k*math.pi/5)*(46 if k%2==0 else 20)) for k in range(10)]),tin(mistura('#4a3a2a','#ffd84a',on)));c.restore()
def presente(c,x,Y,w,h,cor='#c42a30',fita='#ffd05a',t=0.,s=0):
    K='#120a14';e=mistura(cor,'#0a0618',.45);forma(c,pol([(x-w/2,Y-h),(x+w/2,Y-h),(x+w/2,Y),(x-w/2,Y)]),cor,[(pol([(x+w*.14,Y-h-9),(x+w,Y-h-9),(x+w,Y+9),(x+w*.24,Y+9)]),e),(pol([(x-w/2-9,Y-h-9),(x-w*.34,Y-h-9),(x-w*.40,Y+9),(x-w/2-9,Y+9)]),mistura(cor,'#ffffff',.25))],K,5,5);c.drawRect(skia.Rect.MakeXYWH(x-w*.08,Y-h,w*.16,h),tin(fita));forma(c,pol([(x-w*.56,Y-h-h*.05),(x+w*.56,Y-h-h*.05),(x+w*.56,Y-h*.78),(x-w*.56,Y-h*.78)]),cor,[(pol([(x+w*.14,Y-h*1.2),(x+w,Y-h*1.2),(x+w,Y),(x+w*.14,Y)]),e)],K,5,5);c.drawRect(skia.Rect.MakeXYWH(x-w*.08,Y-h*1.05,w*.16,h*.27),tin(fita))
    for q in(-1,1): forma(c,cur([(x,Y-h*1.05),(x+q*w*.12,Y-h*1.32),(x+q*w*.34,Y-h*1.34),(x+q*w*.30,Y-h*1.10)]),fita,[(cur([(x+q*w*.08,Y-h*1.08),(x+q*w*.18,Y-h*1.22),(x+q*w*.28,Y-h*1.2),(x+q*w*.24,Y-h*1.1)]),mistura(fita,'#5a2010',.5))],K,4,0)
    brilhoX(c,x-w*.3,Y-h*.9,w*.45,fita,.55*max(0,math.sin(t*2.6+x+s))**3,t*20)
def urso(c,x,Y,e,cor='#c98a4a',t=0.):
    c.save();c.translate(x,Y);c.scale(e,e);S=mistura(cor,'#1a0a18',.42);K='#120a14'
    for s in(-1,1): forma(c,oval(s*58,-26,38,32),cor,[(oval(s*58+12,-14,30,26),S)],K,5,0);forma(c,oval(s*84,-108,28,44),cor,[(oval(s*84+12,-100,20,40),S)],K,5,0);forma(c,oval(s*58,-262,30,30),cor,[(oval(s*58+6,-256,16,16),S)],K,5,0)
    forma(c,oval(0,-90,82,86),cor,[(oval(40,-70,70,80),S)],K,5,0);forma(c,oval(0,-204,84,72),cor,[(oval(44,-190,66,66),S)],K,5,0);c.drawPath(oval(0,-180,34,26),tin('#f0d8b0'));c.drawPath(oval(0,-192,12,8),tin(K));[(c.drawPath(oval(s*32,-216,9,11),tin(K)),c.drawPath(oval(s*32-3,-220,3,4),tin('#fff'+'fff'))) for s in(-1,1)];forma(c,pol([(-46,-146),(46,-146),(40,-120),(-40,-120)]),'#c42a30',(),K,4,6);c.restore()
def pilha(c,t,x,Y,e=1.,n=9,s=0):
    r=random.Random(s);c.save();c.translate(x,Y);c.scale(e,e);C2=('#d8262e','#1fa86a','#2f6ae0','#e8a02a','#8a3ad0','#e84a9a')
    for i in range(n):
        ln=0 if i<n*.45 else 1 if i<n*.8 else 2;k=i-(0 if ln==0 else math.ceil(n*.45) if ln==1 else math.ceil(n*.8));N=max(1,(math.ceil(n*.45),math.ceil(n*.8)-math.ceil(n*.45),n-math.ceil(n*.8))[ln]);X=(k-(N-1)/2)*190+r.uniform(-14,14);yy=-ln*168
        if i%4==2: urso(c,X,yy,.78,('#c98a4a','#e8b0c0')[i%8==2],t)
        else: presente(c,X,yy,r.uniform(150,184),r.uniform(130,166),C2[(i+s)%6],('#ffd05a','#ffffff')[i%2],t,i)
    c.restore()
def chama(c,t,x,Y,w,h,cs=('#ff5a1a','#ffa82e','#fff0a0'),a=1.):
    for j,(co,k) in enumerate(zip(cs,(1,.66,.34))):
        P=[(x-w*k*.5,Y)]
        for i in range(1,8): u=i/8;P.append((x-w*k*.5+w*k*u,Y-h*k*((.55+.45*math.sin(t*9+i*1.9+j)) if i%2 else .30)*math.sin(math.pi*u)**.5))
        c.drawPath(cur(P+[(x+w*k*.5,Y),(x,Y+12)]),tin(co,a=a,blur=2))
    rad(c,x,Y-h*.4,w*1.6,cs[0],.75*a)
FRIA=('#1a6aff','#4ad8ff','#e8fcff')
def lareira(c,t,x,Y,fogo_=1.,frio=0.,olhos=0.,racha=0.):
    K='#0a0714';forma(c,pol([(x-270,Y-520),(x+270,Y-520),(x+270,Y),(x-270,Y)]),'#7a3a34',[(pol([(x+170,Y-540),(x+300,Y-540),(x+300,Y+9),(x+190,Y+9)]),'#4a1f28')],K,6,4)
    for j in range(9):
        for i in range(8): X=x-268+i*70-(35 if j%2 else 0);(x-262<X<x+215) and c.drawPath(pol([(X,Y-508+j*57),(X+60,Y-508+j*57),(X+60,Y-462+j*57),(X,Y-462+j*57)]),tin(('#8f4a3c','#6d3230','#82403a')[(i*3+j)%3],canto=6))
    c.drawPath(pol([(x-180,Y),(x-180,Y-300),(x-110,Y-372),(x+110,Y-372),(x+180,Y-300),(x+180,Y)]),tin('#07040c',canto=10));c.drawPath(pol([(x-180,Y),(x-180,Y-300),(x-110,Y-372),(x+110,Y-372),(x+180,Y-300),(x+180,Y)]),tin('#2a1218',12,canto=10))
    forma(c,pol([(x-320,Y-580),(x+320,Y-580),(x+300,Y-516),(x-300,Y-516)]),'#6a3c26',[(pol([(x-330,Y-545),(x+330,Y-545),(x+330,Y-500),(x-330,Y-500)]),'#3a1f1a')],K,6,5)
    for i,co in enumerate(('#d8262e','#1fa86a','#d8262e')): X=x-200+i*200;b=5*math.sin(t*1.7+i);forma(c,pol([(X-34,Y-520),(X+34,Y-520),(X+36+b,Y-420),(X+76+b,Y-394),(X+60+b,Y-362),(X-24+b,Y-372)]),co,[(pol([(X+8,Y-530),(X+90,Y-530),(X+90,Y-350),(X+16,Y-350)]),mistura(co,'#0a0618',.45))],K,5,10);forma(c,pol([(X-42,Y-536),(X+42,Y-536),(X+42,Y-504),(X-42,Y-504)]),'#e9edf8',(),K,4,8)
    if fogo_>.02: chama(c,t,x,Y-14,250*fogo_,280*fogo_,('#ff5a1a','#ffa82e','#fff0a0') if frio<.5 else FRIA)
    if olhos>.02: [(rad(c,x+s*46,Y-190,130,AZ,.95*olhos),c.drawPath(oval(x+s*46,Y-190,24,17*olhos),tin('#d8fbff')),c.drawRect(skia.Rect.MakeXYWH(x+s*46-11,Y-193,22,6),tin('#07121c')),risco(c,x+s*46,Y-190,260*olhos,AZ,.6*olhos)) for s in(-1,1)]
LX=(120,330,540,750,960)
def lampada(c,t,x,y,on,e=1.,s=0,T=None,t0=None):
    """lâmpada de vidro com filamento; on 0..1; ao apagar solta faísca e fumaça"""
    c.save();c.translate(x,y);c.scale(e,e);g=3*math.sin(t*1.4+s);c.rotate(g);forma(c,pol([(-24,-6),(24,-6),(20,46),(-20,46)]),'#4a4050',[(pol([(4,-10),(30,-10),(30,60),(4,60)]),'#231c2c')],'#07050d',4,4);fl=on*(.9+.1*math.sin(t*23+s))
    c.drawPath(cur([(-20,44),(20,44),(50,96),(48,136),(0,170),(-48,136),(-50,96)]),tin(mistura('#26304a','#ffb84a',.9*on),a=.95));c.drawPath(cur([(-20,44),(20,44),(50,96),(48,136),(0,170),(-48,136),(-50,96)]),tin('#0c0a18',5));traco(c,[(-16,60),(-10,110),(0,84),(10,110),(16,60)],mistura('#0c0a18','#fff8d0',on),6);c.drawPath(cur([(-36,84),(-28,66),(-22,100),(-34,122)]),tin('#ffffff',a=.55))
    c.restore()
    if on>.02: rad(c,x,y+105*e,300*e,'#ff9a2a',.42*fl);rad(c,x,y+105*e,70*e,'#ffe0a0',.55*fl);brilhoX(c,x,y+105*e,150*e,'#ffc86a',.40*fl,t*9+s*30)
def fio(c,t,on,y=230,T=0.,quando=None):
    c.drawPath(cur([(-80,y-50)]+[p for i,x in enumerate(LX) for p in((x,y),)]+[(1160,y-50)],False),tin('#07050d',9))
    for i,x in enumerate(LX): lampada(c,t,x,y+5,on[i],1.,i)
    if quando:
        for i,t0 in quando:
            u=T-t0
            if 0<u<1.6: estouro(c,LX[i],y+110,u/.8,'#ffc25a',26,420,i);u<.14 and brilhoX(c,LX[i],y+110,900,'#ffffff',1-u/.14);fumo(c,u,LX[i],y+120,60,300,'#9ab0e0',.35*min(1,u*3)*(1-u/1.6),7,i,60)
CASA=('#4a2036','#7a3444','#8a4050','#4f2430','#4a2a28','#1a0a14')
AP=[(0,.15),(1,3.25),(2,6.75),(3,36.1),(4,43.0)]
def ligadas(T): return [1. if T<t0 else max(0,1-(T-t0)/.10) for _,t0 in AP]
def casa(t,T,on=None,fogo_=.0,frio=0.,olhos=0.,neve_=True,pres=True,arv=None,jan=True):
    on=ligadas(T) if on is None else on;q=sum(on)/5
    def fn(c):
        sala(c,t,CASA,1400,(400,560,250,360) if jan else None,True,False,'#a02438')
        if jan: c.save();c.clipRect(skia.Rect.MakeXYWH(400,560,250,360));neve(c,t,30,9);c.restore()
        pinheiro(c,t,150,1450,.98,.25+.75*q if arv is None else arv);lareira(c,t,850,1420,fogo_,frio,olhos)
        if pres: pilha(c,t,330,1540,.62,8,2)
        lumi(c,mistura('#1c2258','#5a4a80',q),[(x,330,820,'#ffb65a',.40*o) for x,o in zip(LX,on)]+[(525,740,560,'#8ab4ff',.55),(150,1050,560,'#ff9a6a',.35+.3*q),(850,1250,760,'#ff8a3a' if frio<.5 else '#3ac0ff',.9*fogo_+.5*olhos)]);feixe(c,[(410,600),(650,600),(520,1950),(60,1950)],'#7fb0ff',.22,24)
        fio(c,t,on,230,T,AP)
    return fn
def pegada(c,x,y,e,a,g=0.,b=1.,neve_=False):
    """casco fendido: buraco escuro com gelo aceso em volta"""
    if a<=0: return
    c.save();c.translate(x,y);c.scale(e,e*b);c.rotate(g);r=random.Random(int(x*3+y))
    if not neve_:
        for i in range(16): an=6.28*i/16+r.uniform(-.1,.1);R=(100+r.uniform(30,120))*a;p1=(math.cos(an)*60,math.sin(an)*76);p2=(math.cos(an)*R,math.sin(an)*R*1.1);traco(c,[p1,p2],'#c8f2ff',5,True);[traco(c,[(p1[0]+(p2[0]-p1[0])*.6,p1[1]+(p2[1]-p1[1])*.6),(math.cos(an+q)*R*.92,math.sin(an+q)*R)],'#8fdcff',3,True) for q in(-.22,.22)]
        rad(c,0,0,260,AZ,.65*a)
    for s in(-1,1): P=[(s*8,-84),(s*44,-70),(s*64,-6),(s*56,64),(s*18,78),(s*8,20)];c.drawPath(cur(P),tin('#0a1430' if not neve_ else '#5a74b8',a=a));c.drawPath(cur(P),tin('#dffaff' if not neve_ else '#8fa8dc',6,a=a))
    c.restore()
def gelo(c,a,s=1):
    """gelo crescendo nas bordas da tela"""
    r=random.Random(s)
    for i in range(46):
        q=i%4;p=r.random();x,y,an=((p*W,0,1.57),(p*W,H,-1.57),(0,p*H,0),(W,p*H,3.14))[q];L0=r.uniform(90,330)*a;an+=r.uniform(-.5,.5);X,Y=x+math.cos(an)*L0,y+math.sin(an)*L0;c.drawPath(pol([(x,y),(X,Y)],False),tin('#dff6ff',4,a=.55*a))
        for k in range(1,5): u=k/5;[c.drawPath(pol([(x+(X-x)*u,y+(Y-y)*u),(x+(X-x)*u+math.cos(an+z)*L0*.3*(1-u),y+(Y-y)*u+math.sin(an+z)*L0*.3*(1-u))],False),tin('#bfeaff',3,a=.5*a)) for z in(-.8,.8)]
    for x,y in((0,0),(W,0),(0,H),(W,H)): rad(c,x,y,520,'#8fdcff',.35*a)
def bafo(c,t,x,y,b,s=0,e=1.): fumo(c,t,x,y,120*e,190*e,'#dff0ff',.10+.32*b,7,s,62*e,2.2)
def gar(): return dict(pl=('#4a3f66','#2a2142','#130e22'),gr=True)
def krampusP(c,t,f=None,**k):
    grupo(c)
    for s in(-1,1):
        up=0. if f is None else max(0,math.sin(2*math.pi*f+(0 if s>0 else math.pi)));Y=1500-up*92;X=s*150;forma(c,pol(tufos(tubo([(s*150,980),(s*(196+14*up),1190-up*30),(X-s*6,1340-up*70),(X,Y-50)],[250,190,120,96]),20,20,t,4)),PELO,[(pol(tubo([(s*150+60,980),(s*(196+14*up)+44,1190-up*30),(X+30,1340-up*70),(X+30,Y-50)],[130,96,60,50])),PEL_1)],'#07050d',6,3)
        for q in(-1,1): forma(c,pol([(X+q*4,Y-64),(X+q*56,Y-60),(X+q*72,Y+8),(X+q*6,Y+12)]),'#8a7468',[(pol([(X+q*4+20,Y-70),(X+q*4+100,Y-70),(X+q*4+100,Y+20),(X+q*4+30,Y+20)]),'#4a3a40')],'#07050d',5,6)
    fecha(c);c.save();c.translate(0,0 if f is None else -13*abs(math.sin(2*math.pi*f)));krampus(c,t,**k);c.restore()
def kbraco(c,S,M,lado,tipo='aberta',t=0.,**k): braco(c,S,M,190,(PELO,PEL_1),lado,tipo,t=t,e=1.35,esp=lado,**{**gar(),**k})
VR=lambda n=0.:(mistura('#d8262e','#2a2340',n),mistura('#8f1430','#171128',n))
def vbraco(c,S,M,lado,tipo='aberta',t=0.,neg=0.,**k): braco(c,S,M,166,VR(neg),lado,tipo,t=t,punho=mistura('#e9edf8','#4a4468',neg),pl=('#d2946c','#a0644f','#5f3840') if neg<.5 else ('#8f93b8','#5c5c88','#33305a'),esp=lado,e=1.05,**k)
def valdirP(c,t,f=None,neg=0.,br='medo',**k):
    grupo(c);A,S=VR(neg)
    for s in(-1,1): up=0. if f is None else max(0,math.sin(2*math.pi*f+(0 if s>0 else math.pi)));Y=1500-up*80;forma(c,pol(tubo([(s*180,1040),(s*190,1230-up*30),(s*170,Y-120)],[270,190,150])),A,[(pol(tubo([(s*180+60,1040),(s*190+50,1230-up*30),(s*170+40,Y-120)],[140,100,80])),S)],'#07050d',6,10);forma(c,pol([(s*170-86,Y-170),(s*170+86,Y-170),(s*170+84,Y-60),(s*170+100+s*22,Y+10),(s*170-100+s*22,Y+10),(s*170-84,Y-60)]),'#2a2030',[(pol([(s*170+10,Y-180),(s*170+160,Y-180),(s*170+160,Y+20),(s*170+30,Y+20)]),'#120c18')],'#07050d',6,10)
    fecha(c);c.save();c.translate(0,0 if f is None else -11*abs(math.sin(2*math.pi*f)));valdir(c,t,neg=neg,**k)
    if br=='medo': u=10*math.sin(t*15);vbraco(c,(-390,455),(-210,430+u),-1,'punho',t,neg,giro=16);vbraco(c,(390,455),(330,190-u),1,'aberta',t,neg,giro=14)
    if br=='solto': u=10*math.sin(t*2);[vbraco(c,(s*400,460),(s*(470+u),960),s,'punho',t,neg,giro=180-s*4) for s in(-1,1)]
    c.restore()
def _x_():pass
def casinhas(c,t,Y=1480,n=7,dia=0.,s=21):
    vila(t)(c)
