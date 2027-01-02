"""atores47.py — a Morte novata e a viúva Dona Morgana. 1000 un = 1 m; origem entre os olhos"""
import sys;sys.path[:0]=['/caminho/do/projeto/nv/k32']
from gente32 import *
from gente32 import _r,_t,_B
S,C=math.sin,math.cos;rot=lambda a:np.array([C(math.radians(a)),S(math.radians(a))])
elenco._P=elenco._P+(('#e2c4b8','#8f6070','#4a2a3e','#fff0ea'),)
VIU=len(E_);E_.append((5,'#1a1018',0,'#2a1622',0,.92));WA,WS=elenco._P[5][:2]
pisca=lambda T,s=0.:.03 if ((T+s)%3.1)<.11 else 1.
def ik(o,a,l1=225.,l2=205.,lado=1):
    o=np.array(o,float);a=np.array(a,float);v=a-o;L=np.linalg.norm(v)+1e-6;u=v/L;L=min(L,(l1+l2)*.985);a=o+u*L;x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-x*x));return o+u*x+np.array([-u[1],u[0]])*h*lado,a
# ---------------- a Morte
CP,CPS='#2b2740','#0b0916';FO,FOS='#1c1630','#07050f';OS,OSS='#f1ead8','#8c86ae';FG,FG2='#38c8ff','#0a50d8'
def fogo_olho(c,x,y,r,t,f=1.,medo=0.):
    """brasa azul dentro da órbita, com língua de fogo"""
    _r(c,x,y,r*2.7,FG2,.85*f);_r(c,x,y,r*1.6,FG,.95*f)
    for k,(e,co) in enumerate(((1.,'#1a7aff'),(.72,'#4fd8ff'),(.42,'#eaffff'))):
        P=[]
        for i in range(12):
            a=i*6.283/12-1.571;q=1+.16*S(t*13+i*1.9+k)+(.75*(1-.6*medo)*(1+.35*S(t*17+k)) if i==0 else .30 if i in(1,11) else 0);P.append((x+C(a)*r*e*q*.92,y+S(a)*r*e*q+4))
        c.drawPath(cur(P),_t(co,blur=2+3*(k==0)))
def caveira(c,t,boca=0.,ox=0.,oy=0.,yaw=0.,ab=1.,medo=0.,sorri=0.,raiva=0.,fogo=1.,triste=0.):
    X=yaw*44;q=26+boca*92
    # queixo solto
    c.save();c.translate(X*.8,boca*58);J=cur([(-104,96),(-112,30),(-98,150),(-62,226),(0,244),(62,226),(98,150),(112,30),(104,96),(70,150),(0,166),(-70,150)]);forma(c,cur([(-116,40),(-108,140),(-66,226),(0,246),(66,226),(108,140),(116,40),(88,60),(66,150),(0,168),(-66,150),(-88,60)]),OS,[(cur([(20,150),(130,20),(140,200),(20,270),(70,190)]),OSS)],1,6,0)
    for i in range(-3,4): forma(c,cur([(i*21-9,176-abs(i)*4),(i*21-9,148-abs(i)*5),(i*21,142-abs(i)*5),(i*21+9,148-abs(i)*5),(i*21+9,176-abs(i)*4)]),'#fffbee',(),1,3.6,0)
    c.restore()
    if boca>.05: c.save();c.translate(X*.8,0);forma(c,cur([(-74,112),(0,104),(74,112),(66,134+boca*58),(0,150+boca*62),(-66,134+boca*58)]),'#0a0414',(),0,1,0);_r(c,0,136+boca*30,70,FG2,.6*boca);c.restore()
    P=cur([(0,-206),(104,-190),(166,-112),(168,-18),(136,44),(120,92),(74,116),(0,122),(-74,116),(-120,92),(-136,44),(-168,-18),(-166,-112),(-104,-190)]);forma(c,P,OS,[(cur([(60,-230),(220,-170),(210,110),(60,140),(112,60),(126,-60)]),OSS)],1,7,0)
    c.save();c.clipPath(P,skia.ClipOp.kIntersect,True);_r(c,-64,-140,120,'#ffffff',.9);_r(c,-150,40,80,'#7fb8ff',.35);[traco(c,p,OSS,w) for p,w in(([(96,-196),(82,-160),(104,-132),(90,-104)],6),([(82,-160),(60,-146)],5),([(-120,-150),(-136,-110)],4))];c.restore()
    for s in(-1,1):   # órbitas que fazem expressão
        x=s*68+X;h=(52+16*medo)*max(.08,ab);w=46+9*medo;ti=(26*raiva-24*max(medo*.8,triste))*s
        O=cur([(x-w,-22+ti*.0-ti*.35),(x-w*.62,-22-h*.92-ti*.75),(x+w*.10,-22-h*1.02),(x+w*.78,-22-h*.80+ti*.75),(x+w*1.02,-20+ti*.25),(x+w*.66,-22+h*.82),(x-w*.05,-22+h*.98),(x-w*.74,-22+h*.70)]);forma(c,O,'#0b0418',(),1,6,0)
        if ab>.15 and fogo>.01: c.save();c.clipPath(O,skia.ClipOp.kIntersect,True);fogo_olho(c,x+ox*20,-16+oy*18,(25-7*medo)*min(1,.4+.6*ab),t+s,fogo,medo);c.restore()
        traco(c,[(x-s*w*.95,-22-h*1.10+18*medo*0-ti*s*.0-(18 if medo>.4 else 0)+(raiva*26)),(x,-22-h*1.32-(14 if medo>.4 else 0)+raiva*8),(x+s*w*.95,-22-h*1.02-raiva*14+triste*14)],OSS,9)
        if sorri>.2: traco(c,[(s*104+X,52),(s*122+X,72),(s*116+X,94)],OSS,6)
    forma(c,cur([(X,18),(X+17,60),(X+5,64),(X,52),(X-5,64),(X-17,60)]),'#0b0418',(),1,4,0)
    for i in range(-4,5): x=i*19+X*.9;y=94-abs(i)*2.5-sorri*abs(i)*3;forma(c,cur([(x-8.6,y-12),(x+8.6,y-12),(x+8,y+16),(x,y+21),(x-8,y+16)]),'#fffbee',(),1,3.6,0)
def capuz_fundo(T,x,y,t,gira=0.):
    g=math.radians(gira);R=lambda P:[(x+p[0]*C(g)-p[1]*S(g),y+p[0]*S(g)+p[1]*C(g)) for p in P]
    T.peca([curva(R([(0,-90),(0,30),(0,170)]),[222,226,176]),curva(R([(-40,-210),(16,-312),(70,-352+8*S(t*2.1))]),[96,44,7])],CP,CPS,k=46,linha=9,brilho=.18,macio=.2);T.peca([curva(R([(0,-66),(0,30),(0,130)]),[186,190,150])],FO,FOS,k=30,linha=7,macio=.2)
def capuz_frente(T,x,y,t,gira=0.):
    g=math.radians(gira);R=lambda P:[(x+p[0]*C(g)-p[1]*S(g),y+p[0]*S(g)+p[1]*C(g)) for p in P];v=5*S(t*2.3)
    T.peca([curva(R([(-176,196),(-206+v,70),(-196,-70),(-140,-188),(-10,-246),(130,-196),(194,-76),(204+v,70),(172,196)]),[46,34,32,38,46,40,32,34,46],70)],CP,CPS,k=8,linha=8,brilho=.55,macio=.18)
    for P in([(-198,60),(-190,-40),(-150,-150)],[(196,50),(190,-50),(150,-150)],[(-90,-236),(-10,-262),(80,-240)]): T.risco(R(P),'#8f86d8',7,.8)
def mao_osso(T,p,d,g=1.,lado=1,pose='solta'):
    """mão de esqueleto, dedos em ossinhos"""
    p=np.array(p,float);d=un(d);n=pr(d)*lado;w=lambda x,y:p+n*x*g+d*y*g;F={'solta':((-20,-6),(-6,-2),(8,4),(20,10)),'aberta':((-24,-30),(-8,-10),(9,10),(25,30)),'aponta':((-20,-2),(-6,150),(8,150),(20,150))}[pose if pose in('solta','aberta','aponta') else 'solta'];D=[]
    for i,(x,a) in enumerate(F):
        l=(62,70,64,52)[i]*(1. if a<100 else .5);a=math.radians(a if a<100 else 4);e=(x,40);q=[w(x*.5,4),w(*e)];r=[8,11]
        for k in(.40,.34,.26): m=(e[0]+math.sin(a)*l*k*.5,e[1]+math.cos(a)*l*k*.5);e=(e[0]+math.sin(a)*l*k,e[1]+math.cos(a)*l*k);q+=[w(*m),w(*e)];r+=[7,10]
        D.append(curva(q,np.array(r)*g,40))
    a=math.radians(-58 if pose=='aberta' else -34);q=[w(-14,8),w(-26,20),w(-26+math.sin(a)*22,20+math.cos(a)*22),w(-26+math.sin(a)*42,20+math.cos(a)*46)];D.append(curva(q,np.array([12,10,7.5,8])*g,20))
    T.peca([curva([w(0,-18),w(0,10),w(0,34)],np.array([18,23,27])*g)]+D,OS,OSS,k=5*g,linha=5.5,brilho=.7);[T.risco([w(x*.55,8),w(x*.9,34)],OSS,5*g) for x in(-13,0,13)]
def punho_osso(T,p,e,g=1.):
    """dedos de osso fechados em volta do cabo (e = direção do cabo)"""
    p=np.array(p,float);e=un(e);n=pr(e);n=n if n[1]<0 else -n
    T.peca([curva([p-e*30*g-n*16*g,p+e*30*g-n*16*g],np.array([24,24])*g)]+[curva([p+e*z*g-n*30*g,p+e*z*g-n*8*g,p+e*(z+1)*g+n*12*g,p+e*z*g+n*26*g],np.array([10,12,8.5,11])*g,24) for z in(-32,-11,10,31)],OS,OSS,k=4*g,linha=5.5,brilho=.7)
def manga(T,o,c,m,lado,funde=None,g=1.):
    """manga larga de monge, a boca abre no pulso"""
    o,c,m=[np.array(q,float) for q in(o,c,m)];d=un(m-c);T.peca([curva([o,(o+c)/2,c,c*.5+m*.5,m-d*20],np.array([74,72,70,76,92])*g,44)]+[curva([c*.4+m*.6,m*.8+c*.2+np.array([0,70*g])],[60*g,34*g])],CP,CPS,k=24,linha=7,brilho=.32,macio=.18,funde=funde);n=pr(d);T.peca([curva([m-d*22-n*52*g,m-d*10,m-d*22+n*52*g],np.array([16,30,16])*g)],FO,FOS,k=4,linha=5);T.risco([c-n*40*g,c+d*30,c+n*30*g],CPS,8);T.risco([o+un(c-o)*30-pr(un(c-o))*30*lado,(o+c)/2-pr(un(c-o))*36*lado],'#8f86d8',6,.6)
def morte(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,medo=0.,raiva=0.,triste=0.,me=None,md=None,mE='solta',mD='solta',cabo=None,treme=0.,fogo=1.,moto=0.,vento=0.,incl=0.,gotas=1.):
    """cabo = direção do cabo da foice nas duas mãos; moto = sentado, joelhos abertos"""
    x=3*S(t*1.1)+treme*7*S(t*61)+incl;y=6*S(t*1.7)+treme*6*S(t*53);OE,OD=(-170+x,336+y),(170+x,336+y);a=(1. if ab is None else ab)*pisca(t,.4);vv=vento
    if vv>0:   # capa voando para trás
        for s in(-1,1): T.peca([curva([(s*130,340+y),(s*(300+40*S(t*9+s)),360-60*vv),(s*(500+60*S(t*11+s)),300-130*vv+50*S(t*13+s)),(s*(690+50*S(t*12)),250-160*vv+80*S(t*14+s))],[90,110,84,16],34)],CP,CPS,k=20,linha=8,macio=.2,brilho=.3)
    capuz_fundo(T,x*1.2,y,t,gira)
    if moto:
        for s in(-1,1):
            j=(s*330,960+8*S(t*31));T.peca([curva([(s*80,800),(s*220,880),j],[110,104,78]),curva([j,(s*318,1150),(s*286,1330)],[76,70,66])],CP,CPS,k=24,linha=8,brilho=.5,macio=.18);T.peca([curva([(s*288,1390),(s*290,1440)],[50,46])],'#171320','#050308',k=8,linha=7,brilho=.9);T.risco([(s*200,850),(s*280,900),(s*330,930)],'#8f86d8',7,.7)
    else:
        pass
    _,CT=tronco_n(T,(OE,OD),((-96,820),(96,820)),CP,CPS,brilho=.25,k=40,g=1.06)
    if not moto:
        n=(-2.4,-1.3,-.2,.9,2.0);T.peca([curva([(i*36,790),(i*64+10*S(t*1.6+i),1050),(i*92+20*S(t*1.6+i),1400),(i*104+30*S(t*1.6+i),1660+34*((int(i*10))%2)-(20 if i<0 else 0))],[60,80,84,26],30) for i in n],CP,CPS,k=34,linha=8,brilho=.16,macio=.2);[T.risco([(i*28,760),(i*62+10*S(t*1.6+i),1100),(i*92+24*S(t*1.6+i),1560)],CPS,11) for i in(-1.7,-.7,.4,1.5)];[T.risco([(i*28,800),(i*58,1000),(i*84+14*S(t*1.6+i),1300)],'#7a70c8',7,.55) for i in(-2.2,-.2,1.9)]
    T.peca([curva([(-190+x,330+y),(-96+x,270+y),(0+x,300+y),(96+x,270+y),(190+x,330+y)],[56,62,58,62,56],40),curva([(-60+x,330+y),(x,470+y),(60+x,330+y)],[50,24,50])],CP,CPS,k=22,linha=7,brilho=.4,macio=.18);T.peca([curva([(x-14,380+y),(x+14,380+y)],[26,26])],'#dfe6f4','#5a6484',k=2,linha=6,brilho=1.);T.pinta(lambda c:_r(c,x,380+y,46,FG,.85));T.peca([curva([(-126,770),(0,792),(126,770)],[15]*3)],'#8a7aa8','#2e2440',k=3,linha=6,brilho=.5);T.peca([curva([(34,790),(46+10*S(t*2),900),(40+18*S(t*2),1000)],[11,10,12])],'#8a7aa8','#2e2440',k=3,linha=5)
    def f(c): c.save();c.translate(x*1.2,y);c.rotate(gira);c.scale(.98,.98);M.emi=[];M.aux=False;caveira(c,t,boca,ox,oy,yaw,a,medo,sorri,raiva,fogo,triste);c.restore()
    T.pinta(f);capuz_frente(T,x*1.2,y,t,gira)
    for s,o,m,p in((1,OD,md or (250,790),mD),(-1,OE,me or (-250,790),mE)):
        c_,m=ik(o,m,235.,235.,lado=-s if m[1]>430 else s);d=un(m-c_);manga(T,o,c_,m,s,(CT,34,(o[0]-s*34,o[1]+10),84,130))
        if cabo is not None and p=='cabo': punho_osso(T,m+d*18,cabo,1.18)
        else: mao_osso(T,m+d*14,d,1.34,-s,p)
    if gotas:   # água escorrendo do capuz
        r=random.Random(5)
        for i in range(9): u=(t*(.7+.5*r.random())+r.random())%1;px=r.choice((-1,1))*r.uniform(120,230);y0=r.uniform(-120,240);T.peca([curva([(px,y0+260*u*u-9),(px,y0+260*u*u)],[1.5,6*(1-u*.4)])],'#d8f0ff','#5a90d0',k=1,linha=2.4,brilho=1.)
def morte_costas(T,t,me=(-330,300),md=(330,300),gira=0.,cabo=None):
    y=6*S(t*1.7);OE,OD=(-170,336+y),(170,336+y);n=(-2.4,-1.3,-.2,.9,2.0)
    _,CT=tronco_n(T,(OE,OD),((-96,820),(96,820)),CP,CPS,brilho=.3,k=40,g=1.08);T.peca([curva([(i*36,790),(i*64+10*S(t*1.6+i),1050),(i*92+20*S(t*1.6+i),1400),(i*104+30*S(t*1.6+i),1660)],[60,80,84,30],30) for i in n],CP,CPS,k=34,linha=8,brilho=.16,macio=.2);[T.risco([(i*28,840),(i*62,1100),(i*92+24*S(t*1.6+i),1560)],CPS,11) for i in(-1.7,-.7,.4,1.5)];T.peca([curva([(-126,770),(0,792),(126,770)],[15]*3)],'#8a7aa8','#2e2440',k=3,linha=6,brilho=.5)
    for s,o,m in((-1,OE,me),(1,OD,md)):
        c_,m=ik(o,m,235.,235.,lado=-s if m[1]>430 else s);manga(T,o,c_,m,s,(CT,34,(o[0]-s*34,o[1]+10),84,130));punho_osso(T,m+un(m-c_)*18,cabo,1.18) if cabo is not None else mao_osso(T,m+un(m-c_)*14,un(m-c_),1.34,s,'solta')
    g=math.radians(gira);R=lambda P:[(p[0]*C(g)-p[1]*S(g),y+p[0]*S(g)+p[1]*C(g)) for p in P];T.peca([curva(R([(0,-90),(0,30),(0,190)]),[222,228,190]),curva(R([(-40,-210),(16,-312),(70,-352+8*S(t*2.1))]),[96,44,7]),curva(R([(-150,300),(0,330),(150,300)]),[80,90,80])],CP,CPS,k=50,linha=9,brilho=.5,macio=.2)
    for P in([(-60,-240),(-20,-40),(-40,200)],[(90,-200),(110,-20),(70,220)]): T.risco(R(P),CPS,11)
    T.risco(R([(-140,-160),(-172,-20),(-150,150)]),'#8f86d8',8,.8)
# ---------------- Dona Morgana, a viúva
VE,VES='#7d1236','#26041a';VP,VPS='#2a1030','#0a0412';LUV,LUVS='#191220','#050308'
def viuva(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,medo=0.,me=None,md=None,mE='solta',mD='solta',taca=0,cabo=None,mau=0.,veu=1.,incl=0.):
    x=4*S(t*.9)+incl;y=6*S(t*1.4);lv=S(t*1.3);OE,OD=(-158+x,332+y),(158+x,332+y);a=(.60 if ab is None else ab)*pisca(t,.9)
    # cabelo comprido em ondas, atrás
    T.peca([curva([(s*90+x,-110+y),(s*178+x,20+y),(s*196+x+8*lv,200+y),(s*232+x+14*lv,380+y),(s*206+x+20*lv,560+y),(s*226+x+24*lv,650+y)],[110,86,72,70,46,8],50) for s in(-1,1)],'#2a1724','#08040a',k=26,linha=8,brilho=.45,macio=.16);[T.risco([(s*170+x,40+y),(s*206+x+8*lv,220+y),(s*236+x+14*lv,390+y),(s*212+x+20*lv,550+y)],'#d9cfe6',11,.9) for s in(-1,)];[T.risco([(s*150+x,40+y),(s*176+x+8*lv,220+y),(s*200+x+14*lv,420+y)],'#8a5a80',7,.7) for s in(-1,1)]
    T.peca([curva([(x,130+y),(x,240+y),(x,330+y)],[43,43,62])],WA,WS,k=10);_,CT=tronco_n(T,(OE,OD),((-84,800),(84,800)),VE,VES,brilho=.5,k=34,fem=True,g=1.02)
    T.peca([curva([(i*34,776),(i*46+lv*4,1000),(i*66+lv*12,1300),(i*104+lv*24,1610+12*(int(i*10)%2))],[46,62,66,60],30) for i in(-2.2,-1.1,0,1.1,2.2)],VE,VES,k=26,linha=8,macio=.16,brilho=.30);[T.risco([(i*24,830),(i*44+lv*6,1120),(i*88+lv*20,1560)],VES,10) for i in(-1.7,-.6,.5,1.6)];[T.risco([(i*24,860),(i*40,1060),(i*62+lv*10,1330)],'#ff7aa0',8,.55) for i in(-2.3,-.1,2.1)]
    T.peca([curva([(-132+x,316+y),(-60+x,330+y),(x,350+y)],[36,48,46]),curva([(132+x,316+y),(60+x,330+y),(x,350+y)],[36,48,46]),curva([(x,300+y),(x,372+y)],[70,40])],WA,WS,k=18,linha=6)
    T.peca([curva([(-190+x,372+y),(-100+x,432+y),(x,420+y),(100+x,432+y),(190+x,372+y)],[24,36,24,36,24],50)],VP,VPS,k=8,linha=6,brilho=.6)
    for i in range(-5,6): q=(i*20+x,300+y+34*(1-(i/6)**2));T.peca([curva([q],[10.5])],'#fff6ee','#a89ab8',k=1,linha=4,brilho=1.)
    T.peca([curva([(x,350+y),(x,372+y)],[15,12])],'#e01c40','#5a0418',k=2,linha=5,brilho=1.);T.peca([curva([(-96,745),(0,764),(96,745)],[17]*3)],VP,VPS,k=2,linha=6,brilho=.8);T.peca([curva([(-10,758),(14,758)],[19,19])],'#f0c860','#7a4a10',k=2,linha=5,brilho=1.)
    def L(c):
        X=yaw*44;P=cur([(0,-214),(96,-196),(140,-112),(142,-10),(122,84),(72,160),(24,196),(0,200),(-24,196),(-72,160),(-122,84),(-142,-10),(-140,-112),(-96,-196)]);forma(c,P,WA,[(cur([(50,-230),(200,-190),(190,150),(20,220),(84,130),(108,20),(100,-90)]),WS)],1,6,0)
        c.save();c.clipPath(P,skia.ClipOp.kIntersect,True);_r(c,-60,-110,110,'#fff4f0',.8);[_r(c,s*84+X*.8,66,44,'#e8506a',.42) for s in(-1,1)];c.restore()
        for s in(-1,1):
            e=max(.05,min(1.15,a*1.15));ex=s*62+X;E=cur([(ex-s*42,-8),(ex-s*20,-20-20*e),(ex+s*12,-22-22*e),(ex+s*44,-24-6*e),(ex+s*26,-4+10*e),(ex-s*6,2+14*e)])
            c.drawPath(cur([(ex-s*46,-14),(ex-s*18,-50-16*e),(ex+s*24,-58-16*e),(ex+s*66,-52),(ex+s*44,-20)]),_t('#6a1a5a',a=.60,blur=5));forma(c,E,'#fdf6f2',(),1,3,0);c.save();c.clipPath(E,skia.ClipOp.kIntersect,True);ix=ex+ox*17+s*3;iy=-14+oy*8;co=('#c8143c' if mau>.4 else '#3f9a6a');c.drawPath(oval(ix,iy,20,21),_t('#0a0610'));c.drawPath(oval(ix,iy,17.5,18.5),_t(co));_r(c,ix,iy+7,18,'#ffd08a',.55);c.drawPath(oval(ix,iy,8.5,9.5),_t('#080308'));c.drawPath(oval(ix-7,iy-8,5.5,5.5),_t('#ffffff'));c.drawPath(cur([(ex-60,-70),(ex+60,-70),(ex+60,-24-10*e),(ex-60,-24-10*e)]),_t('#2a0a2a',a=.45,blur=5));c.restore()
            traco(c,[(ex-s*44,-6),(ex-s*18,-22-20*e),(ex+s*14,-24-22*e),(ex+s*64,-38-8*e)],'#0a0610',13);[traco(c,[(ex+s*(20+k*12),-24-20*e+k*4),(ex+s*(34+k*15),-46-18*e+k*5)],'#0a0610',7) for k in(0,1,2)]
            traco(c,[(ex-s*40,-74+18*mau),(ex+s*4,-100+4*mau-10*medo),(ex+s*58,-82-8*mau)],'#1a0c14',10)
            if mau>.05: _r(c,ix,iy,48,'#ff2a50',.60*mau)
        traco(c,[(6+X,20),(17+X*1.2,58),(2+X*1.2,68),(-10+X*1.2,64)],WS,6)
        c.drawPath(oval(52+X,72,5.5,5.5),_t('#1a0a14'));h=boca*26;k=8*sorri
        forma(c,cur([(-46+X,128-k),(-16+X,114),(0+X,119),(16+X,114),(46+X,128-k),(22+X,134+k*.4),(0+X,133+k*.5),(-22+X,134+k*.4)]),'#d8123a',(),1,3.5,0);forma(c,cur([(-44+X,128-k),(-20+X,136+h+k*.5),(0+X,138+h+k*.6),(20+X,136+h+k*.5),(44+X,128-k),(24+X,150+h+k*.6),(0+X,158+h+k*.7),(-24+X,150+h+k*.6)]),'#e01840',(),1,3.5,0);h>3 and c.drawPath(cur([(-34+X,130-k*.6),(0+X,131+k*.5),(34+X,130-k*.6),(18+X,137+h+k*.5),(0+X,140+h+k*.6),(-18+X,137+h+k*.5)]),_t('#2a0410'));c.drawPath(oval(-12+X,146+h+k*.6,11,4),_t('#ffb0c0',a=.9))
        for s in(-1,1): c.drawPath(oval(s*150-yaw*20,78,10,20),tin('#fff0e0'));c.drawPath(oval(s*150-yaw*20,78,10,20),tin('#0a0610',4))
        # franja ondulada de lado e chapeuzinho com véu
        forma(c,cur([(-158,-10),(-178,-120),(-130,-214),(-20,-256),(96,-234),(168,-140),(166,-20),(142,-90),(96,-150),(30,-160),(-40,-120),(-104,-104),(-138,-60)]),'#2a1724',[(cur([(60,-270),(220,-200),(200,0),(150,-60),(110,-150)]),'#0c0610')],1,6,0);traco(c,[(-150,-90),(-90,-150),(10,-196),(100,-184)],'#d9cfe6',12);traco(c,[(-120,-150),(-40,-204),(60,-214)],'#8a5a80',7)
        c.save();c.translate(48,-214);c.rotate(14);forma(c,oval(0,10,128,28),'#15101c',(),1,6,0);forma(c,cur([(-76,6),(-70,-62),(0,-78),(70,-62),(76,6),(0,20)]),'#1d1626',[(cur([(20,-90),(90,-70),(90,20),(20,24)]),'#07050c')],1,6,0);traco(c,[(-74,-8),(0,6),(74,-8)],'#c8143c',18);forma(c,oval(-58,-20,26,24),'#e01c48',[(oval(-50,-12,22,20),'#6a0620')],1,5,0);traco(c,[(-70,-24),(-58,-32),(-48,-20)],'#ff8aa8',5);c.restore()
        if veu>.02:   # rede fina até a altura dos olhos
            V=cur([(-168,-170),(0,-210),(178,-190),(176,-40),(120,30),(0,44),(-120,30),(-172,-50)]);c.save();c.clipPath(V,skia.ClipOp.kIntersect,True)
            for i in range(-9,10): traco(c,[(i*36-150,-230),(i*36+130,70)],'#0a0610',2.6);traco(c,[(i*36+150,-230),(i*36-130,70)],'#0a0610',2.6)
            c.restore();traco(c,[(-172,-50),(-120,30),(0,44),(120,30),(176,-40)],'#0a0610',5)
    def f(c): c.save();c.translate(x*1.2,y);c.rotate(gira+2*S(t*1.1));M.emi=[];M.aux=False;L(c);c.restore()
    T.pinta(f)
    for s,o,m,p in((1,OD,md or (170,740),mD),(-1,OE,me or (-170,740),mE)):
        c_,m=ik(o,m,lado=-s if m[1]>420 else s);d=un(m-c_);o=np.array(o,float)
        T.peca(braco(o,c_,m,.90,.86,-s),WA,WS,k=18,funde=(CT,34,(o[0]-s*34,o[1]+20),76,120));l=o*.35+c_*.65;T.peca([curva([l,c_+un(c_-o)*4,m],[42,40,27],30)],LUV,LUVS,k=10,linha=6,brilho=.95);T.peca([curva([l-pr(un(c_-o))*38,l+pr(un(c_-o))*38],[11,11])],'#3a2a4a','#120a1a',k=2,linha=4,brilho=.8)
        if cabo is not None and p=='cabo': punho(T,m,un((-s*.6,-.6)),cabo,1.02,LUV,LUVS,lambda q:None,1)
        else: mao(T,m,d,1.0,LUV,LUVS,-s,p)
        if taca and s==taca:
            q=m+d*46;T.peca([curva([q+[0,40],q+[0,-26]],[5,5])],'#dfe8ff','#7a86b0',k=1,linha=4,brilho=1.);T.peca([curva([q+[-30,44],q+[30,44]],[6,6])],'#dfe8ff','#7a86b0',k=1,linha=4);T.peca([curva([q+[0,-52],q+[0,-108]],[36,42])],'#c4d2f2','#6a7ab0',k=4,linha=5,brilho=1.);T.peca([curva([q+[0,-52],q+[0,-76]],[30,32])],'#c8102e','#50040e',k=4,linha=0,brilho=1.)
CX=dict(morte=(1900,2250,950,480),morte_costas=(1300,2250,650,480),viuva=(1300,2250,650,480))
class _x: pass
