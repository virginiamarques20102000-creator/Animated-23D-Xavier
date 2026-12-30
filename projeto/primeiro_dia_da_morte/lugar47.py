"""lugar47.py — a cidade na chuva, o salão da viúva, a moto em chamas e a foice (metros, y para cima; frente = -z)"""
from molda import *
import random,skia as _sk
from corpo32 import *
from corpo32 import curva as _curva
def tx_poca():
    """poças: mapa de aspereza (liso onde tem água) e relevo do asfalto"""
    a,b=B+'k47/t/poca_r.png',B+'k47/t/poca_n.png'
    if not os.path.exists(a):
        r=np.random.default_rng(4);n=1024;f=lambda k:cv2.resize(np.pad(r.random((k,k)).astype(np.float32),((0,1),(0,1)),'wrap'),(n,n),interpolation=cv2.INTER_CUBIC);m=.5*f(5)+.3*f(11)+.2*f(26);w=np.clip((m-.47)/.10,0,1);g=f(400)*.5+f(200)*.5;ru=.07+w*(.30+.22*g);cv2.imwrite(a,np.repeat((ru*255).clip(0,255).astype(np.uint8)[...,None],3,2))
        h=g*w*5.+f(60)*.5;gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);N=np.dstack([np.ones_like(h),.5*gy,-.5*gx]);N/=np.linalg.norm(N,axis=2,keepdims=True);cv2.imwrite(b,((N*.5+.5)*255).astype(np.uint8))
    return 'k47/t/poca_n.png','k47/t/poca_r.png'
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
def letreiro(x,y,z,l,h,s,m,seed):
    """letreiro vertical: placa preta, moldura e traços de neon"""
    r=random.Random(seed);a,b=min(x,x+s*l),max(x,x+s*l);caixa((a,y,z-.10),(b,y+h,z+.10),PRT);
    for q in(a+.05,b-.05): poe(*tubo3([(q,y+.06,z-.14),(q,y+h-.06,z-.14)],.026,m,7))
    for q in(y+.06,y+h-.06): poe(*tubo3([(a+.05,q,z-.14),(b-.05,q,z-.14)],.026,m,7))
    k=int(h/.75);m2=r.choice(NEO)
    for i in range(k):   # sinais inventados, sem palavra nenhuma
        cy=y+.45+i*(h-.6)/max(1,k);c=(a+b)/2;w=l*.24
        for _ in range(3): poe(*tubo3(suave([(c+r.uniform(-w,w),cy+r.uniform(-.2,.2),z-.15) for _ in range(3)],9),.028,m2,7))
def cidade():
    rr=random.Random(11);LA=3.3;CA=5.0
    quad((-LA,0,-30),(2*LA,0,0),(0,0,190),ASF,(0,0,2.2,64),(0,1,0))
    for s in(-1,1):
        a,b=sorted((s*LA,s*CA));quad((a,.14,-30),(b-a,0,0),(0,0,190),CAL,(0,0,1.,110),(0,1,0));quad((s*LA,0,-30),(0,0,190),(0,.14,0),PEB,(0,0,120,.1),(-s,0,0))
        z=-30.
        while z<160:
            pr=rr.uniform(8,12);h=rr.uniform(17,42);m=rr.choice(PRE);xf=s*CA;a,b=sorted((xf,xf+s*11));alvo=(s>0 and z<=14.<z+pr);n=np.array((-s,0,0))
            if s>0 and z<8<z+pr+0 : pass
            caixa((a,0,z),(b,h,z+pr-.05),m,3.);caixa((a-.18,h,z-.1),(b+.18,h+.7,z+pr+.05),LAJ,4.);caixa((min(xf,xf-s*.16),4.2,z),(max(xf,xf-s*.16),4.5,z+pr-.05),PEB,2.)
            xs=xf-s*.03;y=5.2
            while y<h-2:
                for zz in np.arange(z+.9,z+pr-1.4,1.9):
                    u=rr.random();mm=JAP if u>.34 else rr.choice(JAC);quad((xs,y,zz),(0,0,1.05),(0,1.75,0),mm,n=n);A=lambda y0,y1,z0,z1,e:caixa((min(xf,xf-s*e),y0,z0),(max(xf,xf-s*e),y1,z1),PEB,1.);A(y-.14,y,zz-.12,zz+1.17,.20);A(y+1.75,y+1.90,zz-.12,zz+1.17,.14)
                    if y<16: caixa((min(xs,xs-s*.05),y,zz+.50),(max(xs,xs-s*.05),y+1.75,zz+.55),FER);caixa((min(xs,xs-s*.05),y+.9,zz),(max(xs,xs-s*.05),y+.95,zz+1.05),FER)
                y+=3.1
            # térreo: vitrines acesas, toldo e canos de neon
            c=rr.choice(NEO);quad((xs,.55,z+.9),(0,0,pr-3.),(0,2.5,0),rr.choice((JAC[1],JAC[2],JAP)),n=n);[caixa((min(xf,xf-s*.12),.14,q),(max(xf,xf-s*.12),3.3,q+.12),FER) for q in(z+.8,z+(pr-1.2)/2,z+pr-2.1)];poe(*tubo3([(xf-s*.22,3.55,z+.7),(xf-s*.22,3.55,z+pr-.8)],.035,c,8));poe(*tubo3([(xf-s*.22,3.75,z+.7),(xf-s*.22,3.75,z+pr-.8)],.022,rr.choice(NEO),8));quad((xs,.14,z+pr-1.9),(0,0,1.1),(0,2.4,0),MAD,(0,0,1,2),n)
            letreiro(xf-s*.05,rr.uniform(4.8,7.5),z+rr.uniform(1.,pr-1.),1.25,rr.uniform(3.2,6.5),-s,rr.choice(NEO),int(z*7+s))
            if rr.random()<.6: letreiro(xf-s*.05,rr.uniform(12,15),z+rr.uniform(1.,pr-1.),1.5,rr.uniform(4,7),-s,rr.choice(NEO),int(z*9+s+3))
            poe(*tubo3([(xf-s*.12,.14,z+.25),(xf-s*.12,h,z+.25)],.055,FER,7));caixa((a+3,h+.7,z+2),(a+6,h+2.4,z+5),LAJ,3.);poe(*tubo3([(a+2,h+.7,z+2),(a+2,h+7,z+2)],.05,FER,6));poe(roda(ESF,0,.16,(a+2,h+7,z+2)),NRS)
            z+=pr
    for z in np.arange(-26,150,13.):   # postes e fios
        for s in(-1,1): poe(*tubo3(suave([(s*3.7,.1,z),(s*3.7,4.4,z),(s*3.5,5.2,z),(s*2.7,5.4,z)],16),.06,FER,8));poe(roda(ESF,0,(.32,.09,.16),(s*2.6,5.34,z)),BRA);poe(roda(lat([(0,.16),(.12,.12),(.5,.07)],10),0,1.,(s*3.7,.1,z)),FER)
        for k in range(3): poe(*tubo3(suave([(-5,8.5+k*2.6,z+k),(0,7.7+k*2.6,z+k+.8),(5,8.8+k*2.6,z+k+2)],16),.018,FER,5))
    for i in range(26): z=rr.uniform(-8,130);s=rr.choice((-1,1));e=rr.uniform(.35,.6);caixa((s*4.6-e/2,.14,z),(s*4.6+e/2,.14+e*rr.uniform(.8,1.5),z+e),(MAD,LAJ,FER)[i%3],.6)
    # o prédio dela: porta com arco, sacada no terceiro andar
    x=4.78;caixa((4.55,7.7,12.2),(5.,7.9,16.4),PEB,1.);caixa((3.55,7.72,12.4),(5.,7.88,16.2),PEB,1.)
    for z in np.arange(12.5,16.2,.19): poe(*tubo3(suave([(3.62,7.88,z),(3.54,8.2,z),(3.64,8.5,z),(3.62,8.85,z)],7),.013,FER,5))
    for y in(8.86,7.98): poe(*tubo3([(3.62,y,12.45),(3.62,y,16.15)],.024,FER,7))
    for z in(12.45,16.15): poe(*tubo3([(3.62,8.86,z),(5.,8.86,z)],.022,FER,6));[poe(*tubo3([(q,7.88,z),(q,8.86,z)],.013,FER,5)) for q in np.arange(3.8,5,.19)]
    quad((4.93,7.9,13.2),(0,0,2.2),(0,2.7,0),mat('jviu',c=(1.,.50,.20),em=1.1,tipo=2),n=(-1,0,0));[caixa((4.80,7.9,q),(4.99,10.75,q+.14),PEB) for q in(13.06,15.4)];caixa((4.72,10.6,12.95),(4.99,10.85,15.65),PEB);caixa((4.86,7.9,14.26),(4.95,10.6,14.33),MAD);[poe(np.concatenate([cortina(0,.75,0,2.65,0,1.,.0,None,q)[0]]),CORT) if 0 else None for q in(0,)]
    for i,z in enumerate((12.8,13.5,15.0,15.8)): poe(roda(lat([(0,.10),(.22,.13),(.24,.0)],10),0,1.,(3.95,7.88,z)),PRE[0]);[poe(roda(ESF[::2],k*50,(.05,.05,.05),(3.95+.12*math.cos(k*1.3),8.18+.05*(k%3),z+.12*math.sin(k*1.3))),NRS if k%2 else FOLH) for k in range(7)]
CORT=mat('cortv',None,'ph/tx/velour_velvet_n.jpg',c=(.42,.012,.045),ru=.45,re=.5,tipo=3,nf=.6);FOLH=mat('folh',c=(.05,.16,.07),ru=.4,re=.6)
# ================= SALÃO
PAP=ph('papel','quatrefoil_jacquard_fabric',c=(.06,.30,.27),ru=.46,re=.9,nf=1.4);CHA=ph('chao','herringbone_parquet',c=(.60,.40,.32),ru=.20,re=2.4,nf=.5);TAP=ph('tap','quatrefoil_jacquard_fabric',c=(.24,.035,.10),ru=.85,nf=1.6);GES=ph('ges','white_plaster_rough_01',c=(.42,.32,.36),ru=.7,re=.4);VEL=mat('velud',None,'ph/tx/velour_velvet_n.jpg',c=(.30,.02,.09),ru=.5,re=.6,nf=.8);TIJ=ph('tij','rock_face_03',c=(.30,.26,.30),ru=.6,re=.6);CER=mat('cer',c=(.95,.86,.70),ru=.35,re=.6);LAV_=mat('fogov',c=(1.,.50,.12),em=9.,tipo=2);NOI=mat('noit',c=(.05,.08,.20),em=1.,tipo=2);CRI=mat('crist',c=(.9,.95,1.),ru=.06,me=.8,re=1.6)
def quadro_(i):
    """retrato pintado de cada marido (o oitavo está vazio)"""
    p=f'k47/t/mar{i}.png'
    if os.path.exists(B+p): return p
    import elenco;from motor import M;from base import _r as R_
    w,h=384,512;sf=_sk.Surface(w,h);c=sf.getCanvas();cor=('#3a2a1c','#1c2e2a','#2c1c34','#3a1c1c','#1c2438','#33301a','#20301e','#1a1420')[i];c.clear(_sk.Color4f(*[int(cor[k:k+2],16)/255 for k in(1,3,5)],1));M.aux=False;M.T=1.;M.emi=[];R_(c,140,150,300,'#c8a070',.45)
    if i<7:
        c.save();c.translate(192,220);c.scale(.86,.86);import atores47 as AT;AT.forma(c,AT.cur([(-190,430),(-170,270),(-70,200),(70,200),(170,270),(190,430)]),('#1a1a24','#2a3a5a','#5a1a22','#1c3a2a','#3a2a1a','#26262e','#40306a')[i],(),1,6,0);AT.forma(c,AT.pol([(-40,196),(40,196),(0,330)]),'#efe8e0',(),1,4,0);AT.forma(c,AT.pol([(-14,220),(14,220),(20,310),(0,340),(-20,310)]),('#8a1020','#d0a030','#101018','#a02040','#204a80','#c04010','#101010')[i],(),1,4,0);AT._r;elenco.cabecaG(c,1.,(0,1,5,8,3,9,6)[i],(-.2,.2,0,.25,-.15,.1,-.1)[i],0,0,(.9,.35,1.05,.6,.9,.5,1.)[i],0,0,(.8,0,1.,.2,.9,0,1.)[i],0,(0,.6,0,0,0,.4,0)[i]);c.restore()
    else: R_(c,192,250,220,'#38c8ff',.35)
    a=sf.makeImageSnapshot().toarray(colorType=_sk.kBGRA_8888_ColorType)[...,:3].astype(np.float32);t=cv2.resize(cv2.imread(B+'ph/tx/denim_fabric_03_d.jpg',0),(w,h)).astype(np.float32);a=a*(.86+.28*(t/t.mean()-1)[...,None])*np.float32([.85,.95,1.02]);cv2.imwrite(B+p,a.clip(0,255).astype(np.uint8));return p
def moldura(c,l,h,n,U,m,vazio=False):
    """moldura dourada trabalhada; c centro na parede"""
    c,n,U=[np.array(q,float) for q in(c,n,U)];V=np.array([0,1.,0]);quad(c-U*l/2-V*h/2+n*.02,U*l,V*h,m,(0,1,1,0),n)
    for e,r,o in((.0,.034,.05),(.045,.026,.075),(.085,.020,.045)):
        a,b=l/2+e,h/2+e;Q=[c+U*x+V*y+n*o for x,y in((-a,-b),(a,-b),(a,b),(-a,b))]
        for p,q in zip(Q,Q[1:]+Q[:1]): poe(*tubo3([p,q],r,DOU,9))
        [poe(roda(ESF,0,r*1.7,q),DOU) for q in Q]
    poe(roda(ESF,0,(.09,.05,.09),c+V*(h/2+.11)+n*.05),DOU);poe(*tubo3([c+V*(h/2+.30)+n*.10-U*.12,c+V*(h/2+.30)+n*.16,c+V*(h/2+.30)+n*.10+U*.12],.018,DOU,7))
def cadeira_(p,yaw): pass
FZ=(-2.95,0,4.1)
def salao():
    rr=random.Random(5);X,ZF,Hh=3.,7.2,4.7;quad((-X,0,-1.6),(2*X,0,0),(0,0,ZF+1.6),CHA,(0,0,3.4,5.),(0,1,0));quad((-X,Hh,-1.6),(2*X,0,0),(0,0,ZF+1.6),GES,(0,0,3,4.4),(0,-1,0))
    for s in(-1,1): quad((s*X,1.0,-1.6),(0,0,ZF+1.6),(0,Hh-1.0,0),PAP,(0,0,8.8,2.7),(-s,0,0));quad((s*X,0,-1.6),(0,0,ZF+1.6),(0,1.,0),MAD,(0,0,6,.8),(-s,0,0));caixa((s*X-.05,.96,-1.6),(s*X+.05,1.05,ZF),DOU);caixa((s*X-.07,0,-1.6),(s*X+.07,.16,ZF),MAD);caixa((s*X-.16,Hh-.18,-1.6),(s*X+.16,Hh,ZF),GES);caixa((s*X-.19,Hh-.24,-1.6),(s*X+.19,Hh-.20,ZF),DOU);[caixa((s*X-.03,.25,z),(s*X+.03,.28,z+.9),DOU) for z in np.arange(-1.4,7,1.1)];[caixa((s*X-.03,.84,z),(s*X+.03,.87,z+.9),DOU) for z in np.arange(-1.4,7,1.1)]
    # parede do fundo com janelão
    a,b,y0,y1=-1.0,1.0,.45,3.1
    for O,U,V,uv in(((-X,1.,ZF),(X+a,0,0),(0,Hh-1,0),(0,0,2,2.7)),((b,1.,ZF),(X-b,0,0),(0,Hh-1,0),(0,0,2,2.7)),((a,y1,ZF),(b-a,0,0),(0,Hh-y1,0),(0,0,2,.6))): quad(O,U,V,PAP,uv,(0,0,-1))
    for O,U,V in(((-X,0,ZF),(X+a,0,0),(0,1,0)),((b,0,ZF),(X-b,0,0),(0,1,0)),((a,0,ZF),(b-a,0,0),(0,y0,0))): quad(O,U,V,MAD,(0,0,2,.8),(0,0,-1))
    for s in(-1,1): caixa((s*X if s<0 else b,.96,ZF-.05),(a if s<0 else X,1.05,ZF+.05),DOU)
    for x in(a,b): caixa((x-.09,y0,ZF-.10),(x+.09,y1+.05,ZF+.25),MAD)
    for y in(y0,y1): caixa((a-.09,y-.09,ZF-.12),(b+.09,y+.09,ZF+.25),MAD)
    for x in(-.34,.34): caixa((x-.025,y0,ZF+.04),(x+.025,y1,ZF+.10),MAD)
    for y in(1.35,2.25): caixa((a,y-.02,ZF+.04),(b,y+.02,ZF+.10),MAD)
    quad((a,y0,ZF+.07),(b-a,0,0),(0,y1-y0,0),VID,n=(0,0,-1),vidro=True)
    # cidade lá fora
    for i in range(46):
        x=rr.uniform(-26,26);z=rr.uniform(22,60);h=rr.uniform(-2,17);l=rr.uniform(3,5);caixa((x,-30,z),(x+l,h,z+3),LAJ,5.)
        for _ in range(16): yy=rr.uniform(-9,h-.8);quad((x+rr.uniform(.2,l-.8),yy,z-.03),(.5,0,0),(0,.8,0),rr.choice(JAC),n=(0,0,-1))
        if rr.random()<.5: quad((x+.3,rr.uniform(-4,h-2),z-.05),(.35,0,0),(0,3.,0),rr.choice(NEO),n=(0,0,-1))
    for s in(-1,1):
        v,_=cortina(0,.95,.02,3.35,0,1.,.0,None,s);v=roda(v,0,1.,((a-.72) if s<0 else (b-.23),0,ZF-.12));poe(v,CORT)
    poe(*tubo3([(-1.95,3.36,ZF-.18),(1.95,3.36,ZF-.18)],.035,DOU,10));[poe(roda(ESF,0,.075,(x,3.36,ZF-.18)),DOU) for x in(-1.97,1.97)]
    # retratos dos sete maridos na parede da direita, a oitava moldura vazia
    for i in range(8): z=.35+(i%4)*1.50;y=2.42 if i<4 else 1.42;y=(2.72,1.62)[i//4];moldura((X-.02,y,z+.25*(i//4)),.62,.80,(-1,0,0),(0,0,-1),mat(f'mar{i}',quadro_(i),None,c=(1.,1.,1.),ru=.35,re=.8))
    # lareira na esquerda
    x,_,z=FZ;caixa((-X,0,z-.95),(-X+.42,1.35,z-.55),TIJ,.8);caixa((-X,0,z+.55),(-X+.42,1.35,z+.95),TIJ,.8);caixa((-X,1.15,z-.95),(-X+.42,1.42,z+.95),TIJ,.8);caixa((-X,1.42,z-1.08),(-X+.52,1.52,z+1.08),PEB,1.);quad((-X+.02,0,z-.55),(0,0,1.1),(0,1.15,0),PRT,n=(1,0,0))
    for i in range(4): poe(*tubo3([(-X+.12+.05*(i%2),.10+.09*(i//2),z-.36+.05*i),(-X+.30-.05*(i%2),.12+.09*(i//2),z+.36-.06*i)],.055,MAD,9))
    for z2 in(z-.9,z-.75,z+.72,z+.88): h=.14+.06*(z2>z);poe(roda(lat([(0,.05),(.02,.05),(.03,.028),(h,.026),(h+.004,0)],14),0,1.,(-X+.30,1.52,z2)),CER);poe(roda(lat([(0,.001),(.014,.010),(.034,.007),(.06,.0002)],10),0,1.,(-X+.30,1.53+h,z2)),LAV_)
    obj('mantel_clock_01',(-X+.26,1.52,z),yaw=90);moldura((-X+.02,2.45,z),1.0,1.15,(1,0,0),(0,0,1),mat('espm',c=(.92,.93,1.),ru=.07,me=1.,re=1.))
    quad((-1.7,.012,1.5),(3.4,0,0),(0,0,4.4),TAP,(0,0,5.2,6.8),(0,1,0));[caixa(p,q,DOU) for p,q in(((-1.7,.012,1.5),(1.7,.018,1.56)),((-1.7,.012,5.84),(1.7,.018,5.9)),((-1.7,.012,1.5),(-1.64,.018,5.9)),((1.64,.012,1.5),(1.7,.018,5.9)))]
    obj('Sofa_01',(1.95,0,5.9),yaw=-150);obj('ClassicNightstand_01',(-2.55,0,6.5),yaw=90);obj('antique_ceramic_vase_01',(-2.55,.72,6.5));obj('marble_bust_01',(2.55,.0,2.9),yaw=-90,esc=1.6) if 0 else None;obj('vintage_grandfather_clock_01',(-2.72,0,1.9),yaw=90);obj('GothicCommode_01',(2.68,0,1.1),yaw=-90) if 0 else None
    obj('Chandelier_02',(0,3.35,4.0),esc=1.55)
    for k,(R,n,y) in enumerate(((.62,10,3.48),(.36,6,3.71))):
        poe(anel((0,y,4.),R,.016,40,DOU,1),DOU)
        for i in range(n):
            q=i*6.283/n+k*.3;p=(R*math.cos(q),y,4.+R*math.sin(q));poe(roda(lat([(0,.03),(.02,.04),(.025,.014),(.11,.014),(.112,0)],10),0,1.,p),CER);poe(roda(lat([(0,.001),(.016,.012),(.04,.008),(.07,.0002)],9),0,1.,(p[0],p[1]+.115,p[2])),LAV_)
            for j in range(4): poe(roda(ESF[::3],0,(.013,.024,.013),(p[0],p[1]-.05-j*.05,p[2])),CRI)
    # porta de entrada atrás da câmera e colunas
    for s in(-1,1):
        for z in(-.35,6.95): poe(roda(lat([(0,.20),(.1,.20),(.16,.14),(4.2,.12),(4.3,.19),(4.7,.22)],22),0,1.,(s*2.82,0,z)),PEB);poe(anel((s*2.82,.20,z),.15,.03,26,DOU,1),DOU);poe(anel((s*2.82,4.24,z),.14,.03,26,DOU,1),DOU)
cidade();guarda('cidade');salao();guarda('salao')
SETS['vazio']=[(np.zeros((0,3,8),np.float32),np.zeros(0,np.int32))]*2
# ================= MOTO
def _moto():
    R=[];ad=lambda v,m:R.append((v,m));T=lambda P,r,m,n=12:ad(tubo3(suave(P,max(12,6*len(P))),r if np.isscalar(r) else np.interp(np.linspace(0,1,max(12,6*len(P))),np.linspace(0,1,len(r)),r),m,n)[0],m)
    for z,r,e in((-.86,.36,.075),(.80,.36,.115)):
        ad(anel((0,.44,z),r,e,44,PNE),PNE);[ad(anel((s*e*.86,.44,z),r-.055,.012,44,AZF),AZF) for s in(-1,1)];ad(anel((0,.44,z),r-.10,.026,44,CRO),CRO);ad(roda(lat([(-.09,.0),(-.09,.06),(.09,.06),(.09,0)],16),0,1.,(0,.44,z),rol=90),CRO)
        for i in range(10): a=i*.6283;T([(0,.44,z),(0,.44+(r-.1)*math.cos(a),z+(r-.1)*math.sin(a))],.010,CRO,6)
    for s in(-1,1):
        T([(s*.13,.44,-.86),(s*.13,.80,-.70),(s*.12,1.10,-.56)],[.034,.036,.030],CRO);T([(s*.10,1.12,-.55),(s*.22,1.20,-.50),(s*.40,1.16,-.40),(s*.48,1.13,-.30)],.022,CRO);T([(s*.40,1.16,-.40),(s*.50,1.12,-.28)],.030,PNE);T([(s*.30,1.18,-.46),(s*.36,1.36,-.44)],.010,CRO);ad(roda(ESF,0,(.07,.045,.02),(s*.37,1.38,-.44)),CRO)
        T([(s*.12,.44,.80),(s*.16,.62,.55),(s*.15,.70,.20)],.030,FER);T([(s*.17,.50,-.10),(s*.24,.34,.05),(s*.25,.32,.45),(s*.26,.40,1.05),(s*.27,.46,1.28)],[.045,.05,.055,.062,.075],CRO,16);T([(s*.17,.62,-.05),(s*.30,.46,.10),(s*.30,.46,.55),(s*.31,.55,1.15)],[.036,.04,.045,.06],CRO,16);T([(s*.10,.42,.05),(s*.34,.42,.02)],.022,CRO)
        for k in range(5): ad(roda(lat([(-.012,.0),(-.012,.115),(.012,.115),(.012,0)],18),0,1.,(s*.09,.56+k*.035,-.12+k*.012),rol=s*-24),CRO);ad(roda(lat([(-.012,.0),(-.012,.105),(.012,.105),(.012,0)],18),0,1.,(s*.09,.56+k*.035,.16-k*.012),rol=s*-24),CRO)
    ad(molda([eli((0,.93,-.18),(.17,.13,.30)),eli((0,.96,-.30),(.14,.11,.18))],(),70,.06),PRT);ad(molda([eli((0,.86,.30),(.17,.055,.24)),eli((0,.93,.60),(.15,.07,.18)),eli((0,.84,.80),(.12,.06,.20))],(),70,.08),PRT);ad(molda([cap((0,.45,-.05),(0,.45,.30),.15)],(),50,.03),FER);[ad(anel((0,.93,-.18+z),.172-abs(z)*.12,.008,30,AZF,2),AZF) for z in(0,)]
    T([(0,.80,-1.02),(0,.88,-.86),(0,.86,-.62),(0,.70,-.46)],[.05,.075,.075,.05],PRT,14);T([(0,.62,1.22),(0,.86,1.0),(0,.90,.74),(0,.84,.50)],[.06,.10,.10,.07],PRT,14)
    ad(roda(ESF,0,(.115,.13,.11),(0,1.02,-.70)),CRO);ad(roda(ESF,0,(.085,.095,.05),(0,1.02,-.775)),BRA);[ad(roda(ESF,0,(.035,.05,.03),(s*.20,.98,-.66)),NLA) for s in(-1,1)]
    return R
MOTO=_moto()
def moto(p,yaw=0.,lean=0.,emp=0.,giro=0.):
    """yaw 0 = de frente para -z"""
    a=math.radians(giro);out=[]
    for v,m in MOTO: out.append((roda(v,yaw,1.,p,pit=emp,rol=lean),m))
    return out
# ================= FOICE
LAM=mat('lamina','ph/tx/metal_plate_d.jpg','ph/tx/metal_plate_n.jpg',c=(1.25,1.35,1.6),ru=.13,me=1.,nf=.35,re=1.15);FIO=mat('fio',c=(.25,.75,1.),em=5.,tipo=2);CAB=ph('cabo','dark_wood',c=(.55,.40,.42),ru=.35,re=1.,nf=1.3)
def _foice():
    """cabo ao longo de +y (0 = mão de baixo), lâmina para -x no topo"""
    y=np.linspace(-.55,1.62,60);P=np.stack([.045*np.sin(y*2.6),y,np.zeros(60)],1);R=[tubo3(P,.024+.004*np.sin(y*17),CAB,14,3.)]
    for q in(-.50,-.30,.32,1.34,1.50): R.append(tubo3([(.045*math.sin(q*2.6),q-.035,0),(.045*math.sin(q*2.6),q+.035,0)],.034,DOU,14))
    n=48;u=np.linspace(0,1,n);th=np.radians(8+118*u);C_=np.stack([.05-1.18*np.sin(th)*1.,1.02+.62*np.cos(th)*1.+.02],1);C_[:,0]=.05-1.25*u**.92;C_[:,1]=1.56+.17*np.sin(u*2.2)-.62*u**2.3;d=np.gradient(C_,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);nn=np.stack([-d[:,1],d[:,0]],1);nn*=np.sign(-nn[:,1:2]+1e-9);w=.20*(1-u)**.55*(1-.25*np.exp(-u*18))+.002;I=C_+nn*w[:,None];T=[]
    for s in(-1,1):
        M_=C_+nn*(w*.38)[:,None]
        for (A_,za),(B_,zb),nz in(((C_,.004),(M_,.022),-.3),((M_,.022),(I,.0006),.5)):
            for i in range(n-1):
                q=[(A_[i],za),(A_[i+1],za),(B_[i+1],zb),(B_[i],zb)];N=np.array([nn[i][0]*nz,nn[i][1]*nz,s]);N/=np.linalg.norm(N);T+=[[*q[k][0],s*q[k][1],*N,q[k][0][0]*1.5,q[k][0][1]*1.5] for k in(0,1,2,0,2,3)]
    R.append((np.array(T,np.float32).reshape(-1,3,8),LAM));R.append(tubo3(np.c_[I,np.zeros(n)],np.linspace(.0075,.002,n),FIO,7));R.append(tubo3(suave([(.05,1.42,0),(-.05,1.52,0),(-.12,1.60,0)],10),.030,DOU,12));cr=roda(ESF,0,(.062,.072,.062),(.06,1.66,0));R.append((cr,DOU));[R.append((roda(ESF,0,.017,(.06+q*.024,1.665,-.055)),AZF)) for q in(-1,1)];return R
FOICE=_foice()
def foice(p,di,la,esc=1.):
    """p = mão de baixo; di = direção do cabo; la = para onde aponta a lâmina"""
    p,y,x=np.array(p,float),np.array(di,float),-np.array(la,float);y/=np.linalg.norm(y);x-=y*(x@y);x/=np.linalg.norm(x);z=np.cross(x,y);R=np.stack([x,y,z],1);out=[]
    for v,m in FOICE: w=v.copy();w[...,:3]=(v[...,:3]*esc)@R.T+p;w[...,3:6]=v[...,3:6]@R.T;out.append((w,m))
    return out
def ponta(p,di,la,u=.55,esc=1.):
    p,y,x=np.array(p,float),np.array(di,float),-np.array(la,float);y/=np.linalg.norm(y);x-=y*(x@y);x/=np.linalg.norm(x);q=np.array([.05-1.25*u**.92,1.56+.17*math.sin(u*2.2)-.62*u**2.3]);return p+(x*q[0]+y*q[1])*esc
