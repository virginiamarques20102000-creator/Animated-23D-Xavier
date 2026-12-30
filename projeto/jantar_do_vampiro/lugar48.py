"""lugar48.py — o prédio e a piscina no amanhecer, o corredor e o apartamento dela (metros, y para cima; frente = -z)"""
from molda import *
import random,skia as _sk
from corpo32 import *
from corpo32 import curva as _curva
def tx_poca():
    """poças: mapa de aspereza (liso onde tem água) e relevo do asfalto"""
    a,b=B+'k48/t/poca_r.png',B+'k48/t/poca_n.png'
    if not os.path.exists(a):
        r=np.random.default_rng(4);n=1024;f=lambda k:cv2.resize(np.pad(r.random((k,k)).astype(np.float32),((0,1),(0,1)),'wrap'),(n,n),interpolation=cv2.INTER_CUBIC);m=.5*f(5)+.3*f(11)+.2*f(26);w=np.clip((m-.47)/.10,0,1);g=f(400)*.5+f(200)*.5;ru=.07+w*(.30+.22*g);cv2.imwrite(a,np.repeat((ru*255).clip(0,255).astype(np.uint8)[...,None],3,2))
        h=g*w*5.+f(60)*.5;gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);N=np.dstack([np.ones_like(h),.5*gy,-.5*gx]);N/=np.linalg.norm(N,axis=2,keepdims=True);cv2.imwrite(b,((N*.5+.5)*255).astype(np.uint8))
    return 'k48/t/poca_n.png','k48/t/poca_r.png'
_n,_r_=tx_poca()
ASF=mat('asf',None,_n,_r_,c=(.030,.033,.045),ru=1.,re=2.6,nf=.55);CAL=mat('calc','ph/tx/cobblestone_floor_04_d.jpg','ph/tx/cobblestone_floor_04_n.jpg',_r_,c=(.30,.30,.36),ru=1.1,re=2.2,nf=.8)
PRE=[ph('p1','plaster_brick_01',c=(.62,.44,.40),ru=.75,re=.6,nf=1.4),ph('p2','rock_face_03',c=(.36,.36,.44),ru=.7,re=.7,nf=1.),ph('p3','damaged_plaster',c=(.36,.42,.52),ru=.75,re=.6,nf=1.2),ph('p4','plaster_brick_01',c=(.34,.36,.50),ru=.65,re=.7,nf=1.4)]
LAJ=ph('laje','damaged_plaster',c=(.10,.11,.15),ru=.5,re=.7);FER=mat('ferro',c=(.035,.036,.045),ru=.32,re=1.,me=.3);PEB=ph('pedb','white_stucco',c=(.26,.26,.33),ru=.6,re=.5);MAD=ph('mad','dark_wood',c=(.75,.48,.36),ru=.34,re=1.);DOU=mat('ouro',c=(1.,.68,.26),ru=.22,me=1.,re=1.2);CRO=mat('cromo',c=(.86,.90,1.),ru=.10,me=1.,re=1.);PNE=mat('pneu',None,'ph/tx/leather_white_n.jpg',c=(.018,.018,.022),ru=.45,re=.8);PRT=mat('pretob',c=(.012,.010,.022),ru=.09,re=2.4,me=.25)
AZF=mat('azf',c=(.10,.55,1.),em=9.,tipo=2);BRA=mat('bra',c=(1.,.86,.62),em=9.,tipo=2);VID=mat('vid',tipo=1,re=1.);import c4 as _c4;_c4.VID=VID
NRS=mat('nrs',c=(1.,.10,.50),em=5.,tipo=2);NCI=mat('nci',c=(.08,.80,1.),em=5.,tipo=2);NRO=mat('nro',c=(.52,.16,1.),em=5.,tipo=2);NLA=mat('nla',c=(1.,.36,.06),em=5.,tipo=2);NVE=mat('nve',c=(.12,1.,.42),em=3.5,tipo=2);NEO=[NRS,NCI,NRO,NLA,NRS,NCI,NVE]
JAC=[mat('j1',c=(1.,.62,.26),em=2.4,tipo=2),mat('j2',c=(1.,.78,.48),em=1.7,tipo=2),mat('j3',c=(.45,.72,1.),em=1.6,tipo=2)];JAP=mat('jp',c=(.015,.02,.035),ru=.06,re=2.)
def anel(c,r,e,n,m,eixo=0):
    """aro (toro) no eixo dado"""
    P=[]
    for a in np.linspace(0,2*np.pi,n+1): q=[0,0,0];q[(eixo+1)%3]=r*math.cos(a);q[(eixo+2)%3]=r*math.sin(a);P.append(np.array(c)+q)
    return tubo3(P,e,m,10)[0]
CORT=mat('cortv',None,'ph/tx/velour_velvet_n.jpg',c=(.17,.008,.016),ru=.45,re=.5,tipo=3,nf=.6);FOLH=mat('folh',c=(.05,.16,.07),ru=.4,re=.6)
# ================= SALÃO
PAP=ph('papel','quatrefoil_jacquard_fabric',c=(.06,.30,.27),ru=.46,re=.9,nf=1.4);CHA=ph('chao','herringbone_parquet',c=(.60,.40,.32),ru=.20,re=2.4,nf=.5);TAP=ph('tap','quatrefoil_jacquard_fabric',c=(.24,.035,.10),ru=.85,nf=1.6);GES=ph('ges','white_plaster_rough_01',c=(.42,.32,.36),ru=.7,re=.4);VEL=mat('velud',None,'ph/tx/velour_velvet_n.jpg',c=(.16,.010,.030),ru=.5,re=.6,nf=.8);TIJ=ph('tij','rock_face_03',c=(.30,.26,.30),ru=.6,re=.6);CER=mat('cer',c=(.95,.86,.70),ru=.35,re=.6);LAV_=mat('fogov',c=(1.,.50,.12),em=9.,tipo=2);NOI=mat('noit',c=(.05,.08,.20),em=1.,tipo=2);CRI=mat('crist',c=(.9,.95,1.),ru=.06,me=.8,re=1.6)
def moldura(c,l,h,n,U,m,vazio=False):
    """moldura dourada trabalhada; c centro na parede"""
    c,n,U=[np.array(q,float) for q in(c,n,U)];V=np.array([0,1.,0]);quad(c-U*l/2-V*h/2+n*.02,U*l,V*h,m,(0,1,1,0),n)
    for e,r,o in((.0,.034,.05),(.045,.026,.075),(.085,.020,.045)):
        a,b=l/2+e,h/2+e;Q=[c+U*x+V*y+n*o for x,y in((-a,-b),(a,-b),(a,b),(-a,b))]
        for p,q in zip(Q,Q[1:]+Q[:1]): poe(*tubo3([p,q],r,DOU,9))
        [poe(roda(ESF,0,r*1.7,q),DOU) for q in Q]
    poe(roda(ESF,0,(.09,.05,.09),c+V*(h/2+.11)+n*.05),DOU);poe(*tubo3([c+V*(h/2+.30)+n*.10-U*.12,c+V*(h/2+.30)+n*.16,c+V*(h/2+.30)+n*.10+U*.12],.018,DOU,7))

ESM=mat('espm',c=(.92,.93,1.),ru=.05,me=1.,re=1.);TOA=ph('toalha','denim_fabric_03',c=(4.7,2.65,1.6),ru=.8,re=.3,nf=.4);LOU=mat('louca',c=(.93,.92,.95),ru=.12,re=1.4);PAZ=ph('pazul','quatrefoil_jacquard_fabric',c=(.045,.075,.20),ru=.42,re=.9,nf=1.4);VIN=mat('vinho',c=(.35,.005,.02),ru=.06,re=1.6);PAOM=ph('pao','rock_face_03',c=(1.5,.80,.30),ru=.7,re=.4,nf=.8);TAPV=ph('tapv','velour_velvet',c=(.62,.05,.09),ru=.8,nf=1.);PET=mat('petala',c=(.75,.015,.04),ru=.45,re=.6);PRTA=mat('prata',c=(.80,.83,.90),ru=.24,me=.35,re=1.6);CAPM=mat('capa_',None,'ph/tx/velour_velvet_n.jpg',c=(.55,.015,.06),ru=.45,re=.5,tipo=3,nf=.6)
VIDR=mat('caco',c=(.80,.92,1.),ru=.04,me=.7,re=2.);CON=ph('conc','white_stucco',c=(.86,.74,.66),ru=.7,re=.4);CON2=ph('conc2','white_stucco',c=(.40,.42,.52),ru=.6,re=.5);JAZ=mat('jaz',c=(.10,.16,.24),ru=.05,re=2.6,me=.35);DEC=ph('deck','worn_planks',c=(.95,.72,.55),ru=.5,re=.7);PISC=mat('piscf','ph/tx/interior_tiles_d.jpg','ph/tx/interior_tiles_n.jpg',c=(.10,.75,.90),ru=.3,re=.8);AGU=mat('aguap',c=(.015,.20,.26),ru=.04,re=2.8);FOL2=mat('fol2',c=(.07,.28,.09),ru=.5,re=.5);GUA=mat('guarda',c=(.85,.16,.10),ru=.7);PEL=mat('almof',c=(.92,.90,.86),ru=.8);LUZ_=mat('luzq',c=(1.,.62,.30),em=3.2,tipo=2);ALHO=mat('alho',c=(.95,.88,.80),ru=.5,re=.6)
YJ=62.7   # altura dos olhos no 20o andar
def predio():
    """fachada em z=0 virada para o sol, cidade em volta e a piscina lá embaixo"""
    rr=random.Random(4);H_=74.;P=3.2
    for y in np.arange(0,H_,P):   # andares
        caixa((-9,y,-.30),(9,y+.42,.4),CON,3.)
        for x in np.arange(-9,9.1,3.):
            caixa((x-.28,y+.42,-.16),(x+.28,y+P,.4),CON,3.)
        for x in np.arange(-7.5,8,3.):
            jan=abs(x)<.1 and abs(y-60.8)<.5
            if jan or (abs(x-0)<1.6 and 0): continue
            u=rr.random();quad((x-1.22,y+.42,.10),(2.44,0,0),(0,P-.42,0),JAZ if u>.14 else LUZ_,n=(0,0,-1));caixa((x-.03,y+.42,.02),(x+.03,y+P,.10),FER)
            if rr.random()<.3: caixa((x-1.2,y+.42,-1.1),(x+1.2,y+.52,0),CON,2.);[poe(*tubo3([(q,y+.52,-1.05),(q,y+1.35,-1.05)],.012,FER,5)) for q in np.arange(x-1.15,x+1.2,.23)];poe(*tubo3([(x-1.2,y+1.38,-1.05),(x+1.2,y+1.38,-1.05)],.025,FER,6))
    # a janela dela, sem centro: sai por aqui
    y=57.6;quad((-3,y+.42,.10),(1.78,0,0),(0,P-.42,0),JAZ,n=(0,0,-1)) if 0 else None
    for x0 in(-1.3,1.22): caixa((x0,61.2,-.10),(x0+.08,64.,.12),MAD)
    caixa((-9,-.0,2.),(9,H_,12),CON2,4.)
    quad((-1.5,60.8,1.9),(3.,0,0),(0,3.4,0),LUZ_,n=(0,0,-1))
    for s in(-1,1): caixa((s*1.12-.1,61.2,.12),(s*1.12+.1,64.,.3),CORT,1.)
    # deck e piscina
    a=.16
    for q0,q1 in(((-16,-.4,-3),(16,a,0)),((-16,-.4,-24),(16,a,-12)),((-16,-.4,-12),(-5,a,-3)),((5,-.4,-12),(16,a,-3))): caixa(q0,q1,DEC,2.2)
    for q0,q1 in(((-5.25,a,-3.25),(5.25,a+.07,-2.95)),((-5.25,a,-12.05),(5.25,a+.07,-11.75)),((-5.25,a,-12),(-4.95,a+.07,-3)),((4.95,a,-12),(5.25,a+.07,-3))): caixa(q0,q1,PEB,1.)
    quad((-5,-1.6,-12),(10,0,0),(0,0,9),PISC,(0,0,8,7),(0,1,0))
    for s in(-1,1):
        for z in(-4.6,-7.4,-10.2):
            x=s*7.4;caixa((x-.36,.42,z-.9),(x+.36,.56,z+.9),PEL,1.);poe(roda(caixa((-.36,-.05,-.40),(.36,.07,.40),PEL,1.,so=True),0,1.,(x,.76,z+1.05),pit=-42),PEL);[caixa((x+u*.3-.03,.16,z+v*.8-.03),(x+u*.3+.03,.44,z+v*.8+.03),FER) for u in(-1,1) for v in(-1,1)]
            if z!=-7.4: poe(*tubo3([(x+s*.8,.16,z),(x+s*.8,2.6,z)],.03,FER,7));poe(roda(lat([(0,1.35),(.42,.05),(.46,0)],12),0,1.,(x+s*.8,2.3,z)),GUA if z<-8 else PEL)
        for z in(-1.4,-13.5,-19.):
            x=s*(6.2+rr.random()*3);Q=suave([(x,.1,z),(x+.25*s,2.2,z),(x+.1*s,4.6,z)],14);poe(*tubo3(Q,np.linspace(.17,.10,14),MAD,8))
            for k in range(9):
                b=k*.698+z;e=Q[-1];L=[e,e+np.array([math.cos(b)*.9,.55,math.sin(b)*.9]),e+np.array([math.cos(b)*1.9,-.35,math.sin(b)*1.9])];S_=suave(L,9);d=np.array([-math.sin(b),0,math.cos(b)]);w=.26*np.sin(np.linspace(.25,3.0,9))
                for i in range(8):
                    A,B_,C_,D_=S_[i]-d*w[i],S_[i]+d*w[i],S_[i+1]+d*w[i+1],S_[i+1]-d*w[i+1];n=np.cross(B_-A,D_-A);n/=np.linalg.norm(n)+1e-9;n=n if n[1]>0 else -n;poe(np.array([[*p,*n,0,0] for p in(A,B_,C_,A,C_,D_)],np.float32).reshape(-1,3,8),FOL2)
    quad((-220,-.42,-260),(440,0,0),(0,0,420),LAJ,(0,0,60,60),(0,1,0))
    for i in range(150):   # cidade
        x=rr.uniform(-130,130);z=rr.uniform(-230,-34) if rr.random()<.72 else rr.uniform(-30,60)
        if abs(x)<22 and z>-32: x+=math.copysign(26,x)
        l=rr.uniform(8,15);h=rr.uniform(12,58)*(1 if z>-120 else 1.35);h=min(h,34) if abs(x)<26 and z>-90 else h;caixa((x,-.4,z),(x+l,h,z+l),(CON2,CON,CON2,LAJ)[i%4],4.)
        for y in np.arange(2,h-2,3.1):
            for lado in(0,1): quad((x+.5,y,z+(l+.03 if lado else -.03)),(l-1,0,0),(0,1.5,0),JAZ if rr.random()>.2 else JAC[i%2],n=(0,0,1 if lado else -1))
def corredor():
    """corredor do prédio até a porta dela (z=0) e o hall do outro lado"""
    X,Hh=1.35,2.9;quad((-X,0,-16),(2*X,0,0),(0,0,16),CHA,(0,0,1.7,10),(0,1,0));quad((-X,Hh,-16),(2*X,0,0),(0,0,16),GES,(0,0,1.4,8),(0,-1,0));quad((-.62,.008,-16),(1.24,0,0),(0,0,15.7),TAPV,(0,0,1.2,15),(0,1,0))
    for s in(-1,1): caixa((s*.60-.02,.008,-16),(s*.60+.02,.013,-.3),DOU)
    for s in(-1,1):
        quad((s*X,1.0,-16),(0,0,16),(0,Hh-1,0),PAZ,(0,0,16,1.9),(-s,0,0));quad((s*X,0,-16),(0,0,16),(0,1,0),MAD,(0,0,11,.8),(-s,0,0));caixa((s*X-.05,.96,-16),(s*X+.05,1.05,0),DOU);caixa((s*X-.07,0,-16),(s*X+.07,.15,0),MAD);caixa((s*X-.10,Hh-.13,-16),(s*X+.10,Hh,0),GES)
        for i,z in enumerate(np.arange(-14.5,-1,2.7)):
            if i%2==(s>0): caixa((s*X-.10,0,z-.55),(s*X+.10,2.25,z+.55),MAD,1.);caixa((s*X-.12,0,z-.46),(s*X+.12,2.16,z+.46),PRT);poe(roda(ESF,0,.035,(s*(X-.15),1.05,z-.36)),DOU)
            else:
                x=s*(X-.14);poe(*tubo3([(s*X,1.72,z),(x,1.70,z),(x,1.80,z)],.018,DOU,7));poe(roda(lat([(0,.05),(.02,.085),(.20,.055)],14),0,1.,(x,1.80,z)),LUZ_)
    quad((-X,0,-16),(2*X,0,0),(0,Hh,0),PAZ,(0,0,2.7,2.9),(0,0,1));moldura((0,1.6,-15.97),.9,1.2,(0,0,1),(1,0,0),LUZ_)
    for z in np.arange(-14,-.5,2.7): poe(roda(lat([(0,.16),(.05,.20),(.10,.05)],16),0,1.,(0,Hh-.12,z)),DOU);poe(roda(ESF,0,(.15,.05,.15),(0,Hh-.12,z)),LUZ_)
    a=.55;T=2.2   # parede da porta
    for x0,x1 in((-X,-a),(a,X)): quad((x0,0,0),(x1-x0,0,0),(0,Hh,0),PAZ,(0,0,.8,2.9),(0,0,-1));quad((x0,0,.12),(x1-x0,0,0),(0,Hh,0),PAP,(0,0,.8,2.9),(0,0,1))
    quad((-a,T,0),(2*a,0,0),(0,Hh-T,0),PAZ,(0,0,1.1,.7),(0,0,-1))
    for x in(-a,a): caixa((x-.09,0,-.07),(x+.09,T+.09,.16),MAD,1.);caixa((x-.10,0,-.085),(x-.085,T+.1,-.07),DOU);caixa((x+.085,0,-.085),(x+.10,T+.1,-.07),DOU)
    caixa((-a-.09,T,-.07),(a+.09,T+.18,.16),MAD,1.);caixa((-a,0,-.08),(a,.02,.14),DOU)
    quad((-.50,.012,-1.15),(1.0,0,0),(0,0,.62),mat('capacho','ph/tx/dirty_carpet_d.jpg','ph/tx/dirty_carpet_n.jpg',c=(.75,.55,.38),ru=.9),(0,0,1,.6),(0,1,0))
    # hall de dentro
    quad((-2,0,.12),(4,0,0),(0,0,4.4),CHA,(0,0,2.4,3),(0,1,0));quad((-2,Hh,.12),(4,0,0),(0,0,4.4),GES,(0,0,2,2),(0,-1,0));[quad((s*2,0,.12),(0,0,4.4),(0,Hh,0),PAP,(0,0,4,2.8),(-s,0,0)) for s in(-1,1)];quad((-2,0,4.5),(4,0,0),(0,Hh,0),PAP,(0,0,3.8,2.8),(0,0,-1));moldura((-.75,1.65,4.47),.7,.95,(0,0,-1),(1,0,0),ph('tela','peeling_painted_wall',c=(.9,.35,.25),ru=.5));obj('ClassicConsole_01',(.75,0,4.2),yaw=180);obj('antique_ceramic_vase_01',(.75,.80,4.2))
    for z in(1.6,3.2): poe(roda(ESF,0,(.16,.05,.16),(0,Hh-.05,z)),LUZ_)
def vela(p,h=.16): poe(roda(lat([(0,.014),(h,.012),(h+.004,0)],12),0,1.,p),CER);poe(roda(lat([(0,.001),(.013,.008),(.032,.006),(.056,.0002)],9),0,1.,(p[0],p[1]+h+.006,p[2])),LAV_)
def prato(p,r=.14): poe(roda(lat([(.0,r*.55),(.004,r*.6),(.018,r),(.022,r),(.010,r*.62),(.008,0)],30),0,1.,p),LOU);poe(anel((p[0],p[1]+.021,p[2]),r*.985,.0025,34,DOU,1),DOU)
def taca3(p,v=1.): poe(roda(lat([(0,.034),(.004,.032),(.008,.005),(.09,.004),(.10,.018),(.13,.037),(.17,.040),(.21,.034)],20),0,1.,p),CRI);v and poe(roda(lat([(.104,.017),(.13,.0385),(.165,.0408),(.166,0)],20),0,1.,p),VIN)
XE=-3.2;ZE=(3.0,5.2);YE=(1.0,2.35)   # espelho na parede da esquerda
ZJ=7.2
def sala():
    rr=random.Random(5);X,ZF,Hh=3.2,ZJ,3.5;quad((-X,0,-1.8),(2*X,0,0),(0,0,ZF+1.8),CHA,(0,0,3.6,5.),(0,1,0));quad((-X,Hh,-1.8),(2*X,0,0),(0,0,ZF+1.8),GES,(0,0,3,4.4),(0,-1,0));quad((-X,0,-1.8),(2*X,0,0),(0,Hh,0),PAZ,(0,0,6.4,3.4),(0,0,1))
    for s in(-1,1): quad((s*X,1.0,-1.8),(0,0,ZF+1.8),(0,Hh-1,0),PAZ,(0,0,9,2.4),(-s,0,0));quad((s*X,0,-1.8),(0,0,ZF+1.8),(0,1.,0),MAD,(0,0,6,.8),(-s,0,0));caixa((s*X-.05,.96,-1.8),(s*X+.05,1.05,ZF),DOU);caixa((s*X-.07,0,-1.8),(s*X+.07,.16,ZF),MAD);caixa((s*X-.14,Hh-.16,-1.8),(s*X+.14,Hh,ZF),GES);caixa((s*X-.17,Hh-.21,-1.8),(s*X+.17,Hh-.18,ZF),DOU)
    a,b,y0,y1=-1.4,1.4,.30,2.85
    for O,U,V,uv in(((-X,1.,ZF),(X+a,0,0),(0,Hh-1,0),(0,0,1.8,2.4)),((b,1.,ZF),(X-b,0,0),(0,Hh-1,0),(0,0,1.8,2.4)),((a,y1,ZF),(b-a,0,0),(0,Hh-y1,0),(0,0,2.8,.6))): quad(O,U,V,PAZ,uv,(0,0,-1))
    for O,U,V in(((-X,0,ZF),(X+a,0,0),(0,1,0)),((b,0,ZF),(X-b,0,0),(0,1,0)),((a,0,ZF),(b-a,0,0),(0,y0,0))): quad(O,U,V,MAD,(0,0,2,.8),(0,0,-1))
    for x in(a,b): caixa((x-.09,y0,ZF-.10),(x+.09,y1+.05,ZF+.25),MAD)
    for y in(y0,y1): caixa((a-.09,y-.09,ZF-.12),(b+.09,y+.09,ZF+.25),MAD)
    for x in(-.47,.47): caixa((x-.022,y0,ZF+.04),(x+.022,y1,ZF+.10),MAD)
    quad((a,y0,ZF+.07),(b-a,0,0),(0,y1-y0,0),VID,n=(0,0,-1),vidro=True)
    for i in range(60):   # cidade ao amanhecer
        x=rr.uniform(-60,60);z=rr.uniform(26,120);h=rr.uniform(-22,3);l=rr.uniform(5,10);caixa((x,-60,z),(x+l,h,z+5),(CON2,LAJ)[i%2],5.);[quad((x+.4,yy,z-.03),(l-.8,0,0),(0,1.2,0),JAZ if rr.random()>.3 else JAC[0],n=(0,0,-1)) for yy in np.arange(h-14,h-1.4,2.6)]
    poe(*tubo3([(-2.2,3.02,ZF-.20),(2.2,3.02,ZF-.20)],.03,DOU,10));[poe(roda(ESF,0,.065,(x,3.02,ZF-.20)),DOU) for x in(-2.22,2.22)]
    # espelho grande com moldura dourada, aparador e velas
    moldura((-X+.02,sum(YE)/2,sum(ZE)/2),ZE[1]-ZE[0],YE[1]-YE[0],(1,0,0),(0,0,1),ESM);caixa((-X,.80,3.2),(-X+.34,.86,5.0),MAD,1.);[caixa((-X+.04,.0,z),(-X+.30,.80,z+.06),MAD) for z in(3.25,4.9)]
    for z in(3.35,3.5,4.75,4.88): vela((-X+.18,.86,z),.10+.05*(z%.3))
    obj('brass_pot_02',(-X+.2,.86,4.1),esc=.8)
    # mesa posta: toalha branca caída, pratos, taças, castiçal, pão de alho, rosas
    for z0,z1 in((3.15,4.05),): caixa((-1.15,.735,z0),(1.15,.765,z1),TOA,.8)
    for zq,s in((3.15,0),(4.05,1)): v,_=cortina(-1.15,1.15,.20,.765,zq+.03,0,.0,None,s*2.);poe(v,TOA)
    for s in(-1,1): v,_=cortina(-.45,.45,.20,.765,0.,0,.0,None,s);poe(roda(v,90,1.,(s*1.15,0,3.6)),TOA)
    for s in(-1,1): prato((s*.42,.766,3.80));taca3((s*.62+.02,.766,3.62)) if s<0 else None;[caixa((s*.42+q,.767,3.70),(s*.42+q+.012,.772,3.92),PRTA) for q in(-.20,.19,.22)]
    poe(roda(lat([(0,.07),(.012,.065),(.02,.015),(.20,.012),(.21,.03)],16),0,1.,(-.98,.766,3.62)),DOU)
    for q in(-.16,0,.16): poe(*tubo3(suave([(-.98,.96,3.62),(-.98+q*.6,.95,3.62),(-.98+q,1.03,3.62)],9),.009,DOU,7));poe(roda(lat([(0,.012),(.012,.026),(.02,.02)],12),0,1.,(-.98+q,1.03,3.62)),DOU);vela((-.98+q,1.045,3.62),.15+.03*(q==0))
    prato((-.10,.766,3.80),.17)
    for k in range(6): poe(roda(ESF,k*40+20,(.062,.026,.036),(-.10+.085*math.cos(k*1.05),.80+.012*(k%2),3.80+.075*math.sin(k*1.05))),PAOM);poe(roda(ESF[::2],k*40+20,(.050,.010,.026),(-.10+.085*math.cos(k*1.05),.823+.012*(k%2),3.80+.075*math.sin(k*1.05))),CER)
    for k in range(3): q=(.20+.055*k,.785,3.70+.03*(k%2));poe(roda(lat([(-.018,.004),(-.012,.022),(.004,.027),(.018,.015),(.04,.004),(.055,.003)],12),0,1.,q),ALHO)
    poe(roda(lat([(0,.04),(.05,.05),(.12,.028),(.15,.034)],16),0,1.,(.86,.766,3.45)),LOU)
    for k in range(7): b=k*.9;q=(.86+.07*math.cos(b)*(k>0),1.0+.03*(k%3),3.45+.07*math.sin(b)*(k>0));poe(*tubo3([(.86,.88,3.45),q],.004,FOL2,5));poe(roda(ESF,0,(.036,.032,.036),q),PET);poe(roda(anel((0,0,0),.024,.010,14,PET,1),k*30,1.,(q[0],q[1]+.018,q[2])),PET)
    for x,y in((-.42,8),(.42,-8)):   # cadeiras de veludo
        z=4.72;caixa((x-.24,.42,z-.42),(x+.24,.50,z+.02),VEL,.6);v=roda(caixa((-.24,0,-.035),(.24,.72,.035),VEL,.6,so=True),0,1.,(x,.48,z),pit=8);poe(v,VEL);[poe(*tubo3([(x+u*.22,0,z+w),(x+u*.22,1.22 if w>0 else .45,z+w+(.10 if w>0 else 0))],.02,DOU,7)) for u in(-1,1) for w in(-.38,.0)];poe(roda(ESF,0,.032,(x-.22,1.24,z+.1)),DOU);poe(roda(ESF,0,.032,(x+.22,1.24,z+.1)),DOU)
    # a capa dele pendurada no cabideiro
    p=(-2.35,0,5.9);poe(roda(lat([(0,.22),(.03,.20),(.05,.03),(1.85,.022),(1.9,.05),(1.95,0)],14),0,1.,p),MAD)
    for k in range(4): b=k*1.57+.5;poe(*tubo3(suave([(p[0],1.72,p[2]),(p[0]+.14*math.cos(b),1.76,p[2]+.14*math.sin(b)),(p[0]+.18*math.cos(b),1.86,p[2]+.18*math.sin(b))],8),.014,MAD,6))
    v,_=cortina(-.26,.26,.35,1.76,0,0,.0,None,1.);v[...,0]*=.45+.55*np.clip((1.76-v[...,1:2][...,0])/.7,0,1);poe(roda(v,0,1.,(p[0]+.05,0,p[2]-.20)),CAPM)
    # resto do apartamento
    obj('Sofa_01',(2.35,0,1.2),yaw=-90);quad((-2.0,.010,2.2),(4.0,0,0),(0,0,3.6),TAP,(0,0,5,5),(0,1,0));[caixa(p,q,DOU) for p,q in(((-2.,.010,2.2),(2.,.016,2.25)),((-2.,.010,5.75),(2.,.016,5.8)),((-2.,.010,2.2),(-1.95,.016,5.8)),((1.95,.010,2.2),(2.,.016,5.8)))]
    obj('vintage_grandfather_clock_01',(2.95,0,5.0),yaw=-90);obj('ClassicNightstand_01',(2.8,0,6.6),yaw=-90);obj('antique_ceramic_vase_01',(2.8,.72,6.6));obj('potted_plant_01',(-2.75,0,6.75),esc=1.3) if 0 else None
    for i,z in enumerate((3.0,4.05)): moldura((X-.02,1.85,z),.62,.85,(-1,0,0),(0,0,-1),ph(f'tl{i}',('peeling_painted_wall','moon_01')[0],c=((.9,.3,.2),(.2,.5,.8))[i],ru=.5))
    obj('Chandelier_02',(0,2.45,3.7),esc=1.25)
    for i in range(8): q=i*.785;p=(.52*math.cos(q),2.52,3.7+.52*math.sin(q));vela(p,.09)
    poe(anel((0,2.51,3.7),.52,.014,40,DOU,1),DOU)

predio();guarda('queda');corredor();guarda('corredor');sala();guarda('sala')
SETS['vazio']=[(np.zeros((0,3,8),np.float32),np.zeros(0,np.int32))]*2
def porta(ab):
    """folha da porta: ab 0 fechada .. 1 aberta para dentro"""
    R=[];ad=lambda v,m:R.append((roda(v,-100*ab,1.,(-.55,0,.05)),m));ad(caixa((0,.02,-.03),(1.10,2.2,.03),MAD,1.,so=True),MAD)
    for x0,x1,y0,y1 in((.12,.50,.18,.95),(.60,.98,.18,.95),(.12,.50,1.12,2.05),(.60,.98,1.12,2.05)):
        for s in(-1,1): ad(caixa((x0,y0,s*.03-.012),(x1,y1,s*.03+.012),PRT,1.,so=True),PRT);[ad(tubo3([p,q],.008,DOU,6)[0],DOU) for p,q in(((x0,y0,s*.045),(x1,y0,s*.045)),((x0,y1,s*.045),(x1,y1,s*.045)),((x0,y0,s*.045),(x0,y1,s*.045)),((x1,y0,s*.045),(x1,y1,s*.045)))]
    for s in(-1,1): ad(roda(ESF,0,.036,(1.02,1.03,s*.08)),DOU);ad(roda(ESF,0,(.028,.05,.012),(1.02,1.03,s*.035)),DOU)
    ad(roda(ESF,0,.018,(.55,1.55,-.035)),LUZ_);ad(anel((.55,1.55,-.034),.024,.006,18,DOU,2),DOU);return R
def agua_(T,T0=None,p=(0,-7),n=46):
    """superfície da piscina com ondinhas e os anéis da queda"""
    x=np.linspace(-5,5,n);z=np.linspace(-12,-3,n);X,Z=np.meshgrid(x,z);f=lambda X,Z:.012*np.sin(X*2.3+T*1.9)+.010*np.sin(Z*3.1-T*2.3+X)+.006*np.sin(X*5.3+Z*4.1+T*3.1)+(0 if T0 is None or T<T0 else (lambda r,u:.16*np.exp(-u*.9)*np.sin(r*5.-u*9)*np.exp(-r*.35)*np.clip((u*2.6-r)*2+.6,0,1))(np.hypot(X-p[0],Z-p[1]),T-T0))
    Y=f(X,Z);e=.03;nx=-(f(X+e,Z)-f(X-e,Z))/(2*e);nz=-(f(X,Z+e)-f(X,Z-e))/(2*e);N=np.stack([nx,np.ones_like(X),nz],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);G=np.concatenate([np.stack([X,Y,Z],-1),N,np.zeros((n,n,2))],-1);a,b,c,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];return [(np.stack([np.stack([a,b,c],2),np.stack([a,c,d],2)],2).reshape(-1,3,8).astype(np.float32),AGU)]
_CR=np.random.default_rng(8).random((170,12))
def cacos(u,o,d=(0,.6,-1.),vel=5.,g=9.8,n=170,larg=(1.15,1.2)):
    """vidro estourando a partir da janela: u = tempo desde o estouro"""
    r=_CR[:n];p0=np.array(o)+np.stack([(r[:,0]-.5)*2*larg[0],(r[:,1]-.5)*2*larg[1],np.zeros(n)],1);v=np.array(d,float)*vel*(.35+r[:,2:3])+np.stack([(r[:,0]-.5)*5,(r[:,1]-.35)*4,(r[:,3]-.5)*2],1);P=p0+v*u+np.array([0,-g/2,0])*u*u;T=[]
    for i in range(n):
        a=r[i,4:7]*6.28+u*(r[i,7:10]-.5)*22;c,s=np.cos(a),np.sin(a);R=np.array([[c[0]*c[1],-s[0]*c[2]+c[0]*s[1]*s[2],s[0]*s[2]+c[0]*s[1]*c[2]],[s[0]*c[1],c[0]*c[2]+s[0]*s[1]*s[2],-c[0]*s[2]+s[0]*s[1]*c[2]],[-s[1],c[1]*s[2],c[1]*c[2]]]);e=.03+.13*r[i,10]**2.;q=np.array([[-.6,-.4,0],[.7,-.3+.4*r[i,11],0],[-.1+.4*r[i,3],.8,0]])*e@R.T+P[i];N=R[:,2];T.append([[*w,*N,0,0] for w in q])
    return [(np.array(T,np.float32),VIDR)]
