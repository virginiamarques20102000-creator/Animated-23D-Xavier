"""lugar32.py — a cidade afundada e a cozinha da avó (seca e no fundo). metros, y para cima"""
from molda4 import *
import random
PAR_=ph('par_mof','worn_mossy_plasterwall',c=(1.05,1.05,1.),ru=1.);PAA=ph('par_azul','blue_plaster_weathered',c=(1.,1.,1.),ru=1.);PAY=ph('par_am','yellow_plaster',c=(.8,.75,.66),ru=1.);PAB=ph('par_br','damaged_plaster',c=(.95,.95,.95),ru=1.);TEL=ph('telha','clay_roof_tiles_02',c=(1.,.95,.9),ru=1.);PED=ph('calcada','cobblestone_floor_04',c=(1.,1.,1.),ru=1.);LOD=ph('lodo','damp_sand',c=(.62,.62,.52),ru=1.);MUS=ph('musgo','mossy_rock',c=(.8,.9,.7),ru=1.);MAD=ph('madeira','worn_planks',c=(.62,.60,.52),ru=.9);MAE_=ph('madesc','dark_wood',c=(1.,.8,.6),ru=.8);FER=ph('ferro','rusty_metal_02',c=(.9,.85,.8),ru=.8,re=.4);BRO=ph('bronze','rusty_metal_02',c=(.75,.85,.62),ru=.55,me=.0,re=.8)
PRE=mat('dentro_preto',c=(.012,.016,.018),ru=.9);VID=mat('vidro',c=(1,1,1),ru=.08,re=.8,tipo=1);CHU=mat('vidrochuva',c=(1,1,1),ru=.9,re=.9,tipo=1);AGU=mat('superficie',c=(1,1,1),ru=.1,re=1.,tipo=7);LUZ=mat('lampada',c=(1.,.66,.30),em=9.,tipo=2);JAN=mat('janela_acesa',c=(1.,.62,.26),em=2.2,tipo=2);ALG=mat('alga',c=(.07,.13,.05),ru=.7,re=.2);AL2=mat('alga2',c=(.12,.16,.05),ru=.7,re=.2)
from scipy.ndimage import zoom as _zo
def morro(x0,x1,z0,z1,nx,nz,f,m,esc=1.):
    X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(z0,z1,nz));Y=f(X,Z);gx=np.gradient(Y,axis=1)/((x1-x0)/(nx-1));gz=np.gradient(Y,axis=0)/((z1-z0)/(nz-1));N=np.stack([-gx,np.ones_like(Y),-gz],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);G=np.concatenate([np.stack([X,Y,Z],-1),N,np.stack([X/esc,Z/esc],-1)],-1);a,b,c,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];poe(np.stack([np.stack([a,b,c],2),np.stack([a,c,d],2)],2).reshape(-1,3,8),m)
_rg=np.random.default_rng(5);_nz=[_zo(_rg.random((n,n)),256/n,order=3)[:256,:256] for n in(9,24,60)]
def ond(X,Z,e=.09):
    r=0
    for a,n,k in zip((1.,.45,.18),_nz,(1.,1.,1.)): r=r+a*map_coordinates(n,[((Z*3.1+90)%255).ravel(),((X*3.1+90)%255).ravel()],order=1).reshape(X.shape)
    return (r-.8)*e
def parede(p0,ux,larg,alt,n,m,furos=(),esp=.22):
    """parede com janelas de verdade: p0 canto, ux direção horizontal; furos=(a,b,y0,y1)"""
    p0,ux,n=[np.array(q,float) for q in(p0,ux,n)];xs=sorted({0.,larg}|{q for f in furos for q in f[:2]});ys=sorted({0.,alt}|{q for f in furos for q in f[2:]})
    for a,b in zip(xs,xs[1:]):
        for c,d in zip(ys,ys[1:]):
            if any(f[0]-1e-6<=a and b<=f[1]+1e-6 and f[2]-1e-6<=c and d<=f[3]+1e-6 for f in furos): continue
            quad(p0+ux*a+[0,c,0],ux*(b-a),(0,d-c,0),m,(a/2,-c/2,b/2,-d/2),n)
    for a,b,c,d in furos:
        for O,U in((p0+ux*a+[0,c,0],ux*(b-a)),(p0+ux*a+[0,d,0],ux*(b-a))): quad(O,U,-n*esp,m,(0,0,(b-a)/2,esp/2),(0,1 if c==O[1]-p0[1] else -1,0))
        for O,s in((p0+ux*a+[0,c,0],1),(p0+ux*b+[0,c,0],-1)): quad(O,(0,d-c,0),-n*esp,m,(0,0,(d-c)/2,esp/2),ux*s)
def cx2(p0,ux,n,a,b,c,d,e0,e1,m):
    q=np.array([np.array(p0)+np.array(ux)*x+np.array([0,y,0])+np.array(n)*z for x,y,z in((a,c,e0),(b,d,e1))]);caixa(q.min(0),q.max(0),m,.8)
import c4;c4.VID=VID
JANS=[]   # (centro da janela, normal para a rua)
def casa(lado,z0,larg,alt,m,furos,porta=None,telha=True,acesa=False):
    """casa na beira da rua; lado -1 esquerda, 1 direita"""
    x=lado*4.6;n=np.array([-lado,0,0.]);p0=(x,0,z0);ux=(0,0,1);F=list(furos)+([porta] if porta else [])
    parede(p0,ux,larg,alt,n,m,F);prof=5.
    for z,s in((z0,-1),(z0+larg,1)): quad((x,0,z),(lado*prof,0,0),(0,alt,0),m,(0,0,2.5,-alt/2),(0,0,s));q=quad((x,alt,z),(lado*prof,0,0),(lado*prof/2,1.5,0),m,(0,0,2.5,-.8),(0,0,s),so=True)[:1];poe(q,m)
    xi=x+lado*1.9;quad((xi,0,z0),(0,0,larg),(0,alt,0),PRE,n=n);quad((x,.02,z0),(lado*1.9,0,0),(0,0,larg),PRE,n=(0,1,0))
    for a,b,c,d in furos:
        JANS.append((np.array([x+lado*.0,(c+d)/2,z0+(a+b)/2]),n));
        for q in((a-.07,a,c-.07,d+.07),(b,b+.07,c-.07,d+.07),(a,b,d,d+.07),(a-.10,b+.10,c-.10,c)): cx2(p0,ux,n,*q,-.04,.07,MAD)
        cx2(p0,ux,n,(a+b)/2-.02,(a+b)/2+.02,c,d,-.10,-.06,MAD);cx2(p0,ux,n,a,b,(c+d)/2-.018,(c+d)/2+.018,-.10,-.06,MAD)
        quad(np.array(p0)+np.array(ux)*a+[0,c,0]-n*.08,np.array(ux)*(b-a),(0,d-c,0),VID,n=n,vidro=True)
    if porta:
        a,b,c,d=porta
        for q in((a-.08,a,c,d+.08),(b,b+.08,c,d+.08),(a,b,d,d+.08)): cx2(p0,ux,n,*q,-.04,.06,MAD)
        if not acesa: cx2(p0,ux,n,a,b,c,d,-.16,-.12,MAD)
    if telha:   # duas águas, cumeeira ao longo da rua
        for xa,xb,s in((x-lado*.45,x+lado*prof/2,-lado),(x+lado*(prof+.3),x+lado*prof/2,lado)):
            O=np.array([xa,alt-.18,z0-.25]);V_=np.array([xb-xa,1.75,0]);quad(O,(0,0,larg+.5),V_,TEL,(0,0,(larg+.5)/1.6,-np.linalg.norm(V_)/1.6),(s*.55,.83,0));quad(O-[0,.09,0],(0,0,larg+.5),V_,MAE_,(0,0,2,1),(-s*.55,-.83,0))
        caixa((min(x-lado*.47,x-lado*.40),alt-.28,z0-.25),(max(x-lado*.47,x-lado*.40),alt-.17,z0+larg+.25),MAE_)
def poste(x,z,rol=0.):
    obj('street_lamp_01',(x,-.05,z),yaw=90,rol=rol,c=(.55,.75,.62))
def alga(x,z,h,r,n=5):
    for _ in range(n):
        a=r.uniform(0,6.28);b=np.array([x+r.gauss(0,.18),0,z+r.gauss(0,.18)]);l=h*r.uniform(.5,1.1);P=[b+np.array([math.cos(a)*.16*l*u*u+.05*math.sin(u*9+a),l*u,math.sin(a)*.16*l*u*u+.05*math.cos(u*8+a)]) for u in np.linspace(0,1,9)];poe(*tubo3(P,np.linspace(.013,.003,9),r.choice((ALG,AL2)),4))
def rua():
    r=random.Random(4);morro(-60,60,-25,95,150,150,lambda X,Z:-.10+ond(X,Z,.05)+.02*np.maximum(0,np.abs(X)-14)**1.3*.6,LOD,2.2);quad((-2.9,-.015,-10),(5.8,0,0),(0,0,58),PED,(0,0,2.9,29),(0,1,0))
    morro(-3.1,3.1,-10,48,70,560,lambda X,Z:-.035+ond(X,Z,.13)+.05*np.clip(np.abs(X)-2.2,0,1),LOD,1.5)
    for s in(-1,1):
        caixa((min(s*2.9,s*4.7),-.1,-10),(max(s*2.9,s*4.7),.12,48),PAB,1.6);morro(min(s*2.95,s*4.65),max(s*2.95,s*4.65),-10,48,20,420,lambda X,Z:.095+ond(X+9,Z,.10),LOD,1.5)
    J=lambda a,b=1.15:(a,a+b,.95,2.15)
    casa(-1,-6,6.5,3.2,PAA,[J(1.),J(4.2)],(2.7,3.6,.1,2.2));casa(-1,1.2,6.2,3.5,PAR_,[J(.7),J(4.3)],(2.6,3.5,.1,2.25));casa(-1,8.4,7.4,3.1,PAY,[J(.8),J(5.2)],(3.,3.9,.1,2.2));casa(-1,16.6,6.,3.4,PAB,[J(.7),J(4.1)],(2.4,3.3,.1,2.2))
    casa(1,-5,7.,3.4,PAY,[J(.9),J(4.9)],(2.9,3.8,.1,2.2));casa(1,2.8,6.4,3.1,PAR_,[J(.7),J(4.4)],(2.6,3.5,.1,2.2));casa(1,10.,6.6,3.5,PAA,[J(.8),J(4.5)],(2.7,3.6,.1,2.2));casa(1,17.4,5.2,3.2,PAY,[J(.6),J(3.4)],None)
    for z in(3.,11.,19.,27.,35.): poste(-3.15,z,r.uniform(-3,3));poste(3.15,z+3.6,r.uniform(-4,4))
    obj('covered_car',(1.75,-.02,15.2),yaw=8,c=(.62,.66,.52));morro(.7,2.8,12.9,17.5,16,34,lambda X,Z:.16*np.exp(-((X-1.75)/.75)**2-((Z-15.2)/1.9)**2)+ond(X,Z,.10),LOD,1.2)
    # balanço na praça
    for z in(25.,27.4):
        for s in(-1,1): poe(*tubo3([(1.9+s*.75,0,z),(1.9,2.3,z)],.035,FER,9,.5))
    poe(*tubo3([(1.9,2.3,24.9),(1.9,2.3,27.5)],.04,FER,9,.5))
    # capelinha com o sino baixo
    for z in(22.95,24.35): caixa((-3.25,0,z-.17),(-2.75,2.5,z+.17),PAB,1.2)
    caixa((-3.3,2.5,22.7),(-2.7,2.85,24.6),PAB,1.2);poe(*tubo3([(-3.,2.36,22.8),(-3.,2.36,24.5)],.045,MAE_,8))
    # igreja no fim da rua
    z=46.;parede((-4.6,0,z),(1,0,0),6.4,6.5,(0,0,-1),PAB,[(2.3,4.1,0,3.),(2.8,3.6,4.2,5.4)]);q=np.array(quad((-4.6,6.5,z),(6.4,0,0),(3.2,2.4,0),PAB,(0,0,3.2,-1.2),(0,0,-1),so=True));q=q[:1];poe(q,PAB);quad((-4.6,0,z+1.5),(6.4,0,0),(0,6.5,0),PRE,n=(0,0,-1))
    for s,xa in((-1,-4.9),(1,2.1)): quad((xa,6.4,z-.2),(-1.4+3.3*s*-1+1.4 if 0 else (-1.4-xa),2.6,0),(0,0,12),TEL,(0,0,2.4,7),(s*.6,.8,0))
    quad((-4.6,0,z),(0,0,12),(0,6.5,0),PAB,(0,0,6,-3.2),(-1,0,0));
    T0=(1.8,0,z-.5);parede(T0,(1,0,0),3.,13.,(0,0,-1),PAB,[(.85,2.15,9.6,11.9)]);parede((1.8,0,z+2.5),(0,0,-1),3.,13.,(-1,0,0),PAB,[(.85,2.15,9.6,11.9)]);quad((4.8,0,z-.5),(0,0,3),(0,13,0),PAB,(0,0,1.5,-6.5),(1,0,0));quad((1.8,0,z+2.5),(3,0,0),(0,13,0),PAB,(0,0,1.5,-6.5),(0,0,1))
    ap=np.array([3.3,16.4,z+1.]);cs=[np.array(q,float) for q in((1.6,13,z-.7),(5.,13,z-.7),(5.,13,z+2.7),(1.6,13,z+2.7))]
    for a,b in zip(cs,cs[1:]+cs[:1]): n=np.cross(ap-a,b-a);n=n/np.linalg.norm(n);n=n if n[1]>0 else -n;poe(np.array([[*a,*n,0,0],[*b,*n,2,0],[*ap,*n,1,-2]],np.float32),TEL)
    caixa((3.26,16.3,z+.96),(3.34,17.5,z+1.04),FER);caixa((2.9,17.0,z+.96),(3.7,17.08,z+1.04),FER)
    # casa da avó, a única acesa
    n=len(JANS);casa(-1,30.5,7.4,3.3,PAY,[J(.9,1.3),J(5.,1.3)],(3.1,4.1,.1,2.25),acesa=True)
    for a in(.9,5.): quad((-4.9,.95,30.5+a),(0,0,1.3),(0,1.2,0),JAN,n=(1,0,0))
    quad((-4.85,.1,33.6),(0,0,1.),(0,2.15,0),JAN,n=(1,0,0));casa(1,30.,6.5,3.2,PAR_,[J(.8),J(4.4)],(2.6,3.5,.1,2.2))
    for _ in range(95): s=r.choice((-1,1));alga(s*r.uniform(2.7,4.4),r.uniform(-6,44),r.uniform(.25,1.0),r,r.randint(3,6))
rua();EV_=len(EV);guarda('rua')
SETS['cima']=[SETS['rua'][0],(np.concatenate([SETS['rua'][1][0],quad((-150,16,-150),(300,0,0),(0,0,300),AGU,(0,0,1,1),(0,1,0),so=True)]),np.concatenate([SETS['rua'][1][1],np.full(2,AGU,np.int32)]))]
SINO=lat([(-.62,.42),(-.60,.40),(-.50,.33),(-.30,.27),(-.12,.25),(-.02,.19),(.03,.07),(.06,.0)],28)
def sino(ang):
    p=(-3.,2.34,23.65);return [(roda(SINO,0,1.,p,pit=0,rol=0) if 0 else roda(roda(SINO,0,1.,(0,-.05,0)),0,1.,p,rol=ang),BRO),(roda(roda(ESF,0,.075,(0,-.66,0)),0,1.,p,rol=ang*1.5),FER),(roda(caixa((-.09,-.03,-.28),(.09,.09,.28),MAE_,so=True),0,1.,p,rol=ang),MAE_)]
def balanco(ang):
    c=np.array([1.9,2.3,26.2]);a=math.radians(ang);d=np.array([math.sin(a),-math.cos(a),0]);R=[tubo3([c+(0,0,s*.24),c+d*1.75+(0,0,s*.24)],.011,FER,6) for s in(-1,1)];R.append((roda(caixa((-.13,-1.79,-.27),(.13,-1.75,.27),MAD,so=True),0,1.,c,rol=ang),MAD));return R
# ================= COZINHA (x -2.1..2.1, z -1.6..4, porta na parede z=-1.6)
def cozinha(f):
    """f=0 seca, 1 no fundo da represa"""
    s=str(f);AZ=ph('azul'+s,'interior_tiles',c=(.95,.97,1.) if not f else (.55,.75,.66),ru=.55 if not f else .8,re=.7);RB=ph('reb'+s,'yellow_plaster' if not f else 'worn_mossy_plasterwall',c=(.92,.84,.70) if not f else (.85,1.,.9),ru=1.);CH=ph('chao'+s,'terracotta_floor_tiles',c=(.95,.82,.75) if not f else (.5,.55,.48),ru=.75,re=.6);TE=ph('teto'+s,'white_stucco',c=(.8,.78,.72) if not f else (.35,.45,.4),ru=1.);k=(1,1,1) if not f else (.55,.68,.58)
    X=2.1
    for O,U,n in(((-X,0,4),(4.2,0,0),(0,0,-1)),((-X,0,-1.6),(0,0,5.6),(1,0,0)),((X,0,-1.6),(0,0,5.6),(-1,0,0))):
        w=np.linalg.norm(U);u=np.array(U)/w;fu=[(.55,1.75,1.15,2.05)] if n[2] else [];parede(O,u,w,1.5,n,AZ,[(a,b,c,1.5) for a,b,c,d in fu]);parede(np.array(O)+[0,1.5,0],u,w,1.25,n,RB,[(a,b,0,d-1.5) for a,b,c,d in fu]);a=np.array(O)+[0,1.5,0]
        if not n[2]: q=[a+np.array(n)*-.0,a+u*w+np.array(n)*.018+[0,.035,0]];caixa(np.minimum(*q),np.maximum(*q),PAA if not f else MUS)
    parede((-X,0,-1.6),(1,0,0),4.2,2.75,(0,0,1),RB,[(1.62,2.58,0,2.12)],.12)
    quad((-X,0,-1.6),(4.2,0,0),(0,0,5.6),CH,(0,0,2.8,3.7),(0,1,0));quad((-X,2.75,-1.6),(4.2,0,0),(0,0,5.6),TE,(0,0,2,2.8),(0,-1,0))
    for q in((-.55,-.47,0,2.2),(.47,.55,0,2.2),(-.55,.55,2.12,2.2)): caixa((q[0],q[2],-1.64),(q[1],q[3],-1.55),MAD,.8)
    # janela com chuva
    for a,b in(((-1.6,1.08,3.93),(-.3,1.15,4.02)),((-1.6,2.05,3.95),(-.3,2.12,4.02)),((-1.6,1.1,3.95),(-1.53,2.1,4.02)),((-.37,1.1,3.95),(-.3,2.1,4.02)),((-.97,1.1,3.96),(-.93,2.1,4.0)),((-1.55,1.58,3.96),(-.35,1.62,4.))): caixa(a,b,MAD,.8)
    quad((-1.55,1.15,3.985),(1.2,0,0),(0,.9,0),CHU if not f else VID,(0,0,1.2,.9),(0,0,-1),vidro=True);quad((-3,0,5.2),(5,0,0),(0,3.5,0),PRE,n=(0,0,-1))
    # fogão, armário, bancada
    obj('electric_stove',(.42,0,3.62),yaw=0,esc=1.02,c=k);obj('painted_wooden_cabinet',(1.42,0,3.62),yaw=0,esc=(1.05,1.0,1.),c=k);obj('painted_wooden_cabinet',(-1.0,0,3.66),yaw=0,esc=(1.05,.78,.9),c=k)
    obj('pot_enamel_01',(.32,.88,3.6),yaw=30,esc=1.5,c=k);obj('tea_set_01',(1.35,1.18,3.6),esc=.8,c=k);obj('potted_plant_01',(-.85,.62,3.75),esc=.45,c=k);obj('wall_clock',(1.05,2.12,3.97),yaw=0,esc=1.5,c=k)
    for n,p,y,e in(('hanging_picture_frame_01',(-2.07,1.95,1.2),-90,1.),('hanging_picture_frame_02',(-2.07,1.98,2.1),-90,1.),('hanging_picture_frame_03',(2.07,1.95,1.5),90,1.)):
        try: obj(n,p,yaw=y,esc=e,c=k)
        except Exception as x: print(n,x)
    obj('WoodenTable_01',(0,0,1.75),esc=(1.08,1.38,1.35),c=(1.15,.95,.8) if not f else (.55,.6,.5))
    for x in(-.72,.24,.72): obj('painted_wooden_chair_01',(x,0,1.22),yaw=180,c=k)
    obj('painted_wooden_chair_01',(-.24,0,1.02),yaw=168,c=k)
    for x in(-.55,.0,.55): obj('painted_wooden_chair_01',(x,0,2.42),yaw=0,c=k)
    LOU=mat('louca'+s,c=(.86,.86,.82) if not f else (.45,.55,.48),ru=.25,re=.8);PR=lat([(.0,.05),(.004,.09),(.018,.125),(.022,.125),(.010,.09),(.006,.0)],26);CO=lat([(0,.03),(.10,.036),(.10,.032),(.01,.026),(.01,0)],18)
    for x in(-.72,-.24,.24,.72):
        for z in(1.52,1.98):
            if z>1.8 and abs(x)>.6: continue
            poe(roda(PR,0,1.,(x,.76,z)),LOU);poe(roda(CO,0,1.,(x+.17,.76,z+.10)),LOU);caixa((x-.165,.762,z-.09),(x-.150,.767,z+.09),FER)
    obj('wooden_bowl_01',(0,.76,1.76),c=k);obj('brass_pot_02',(.42,.76,1.76),yaw=40,c=k);T_=mat('toalha'+s,'ph/tx/quatrefoil_jacquard_fabric_d.jpg','ph/tx/quatrefoil_jacquard_fabric_n.jpg',c=(1.3,.9,.8) if not f else (.5,.6,.5),ru=.95);caixa((-.35,.755,1.31),(.35,.760,2.19),T_,.8)
    # interruptor ao lado da porta
    caixa((.80,1.30,-1.6),(.90,1.43,-1.585),LOU)
    if f:
        morro(-2.1,2.1,-1.6,4.,50,60,lambda X_,Z:.0+.025+ond(X_,Z,.10),LOD,1.2);r=random.Random(8)
        for _ in range(16): alga(r.choice((-1.9,1.9))+r.gauss(0,.1),r.uniform(-1.3,3.6),r.uniform(.2,.7),r,4)
    else:
        for i in range(9): a=i*.698;poe(roda(lat([(0,.006),(.030,.004),(.045,.0)],6),0,1.,(.32+.085*math.cos(a),.885,3.6+.085*math.sin(a))),FOG)
FOG=mat('fogo',c=(.35,.55,1.),em=5.,tipo=2)
for f in(0,1): cozinha(f);guarda(('coz','cof')[f])
LAMP=obj('hanging_industrial_lamp',(0,0,0),so=True,c=(1.,.9,.75))
def lampada(ang=0.,ang2=0.,on=1.):
    """luminária pendurada no teto em (0,2.74,1.6); devolve peças e posição da luz"""
    c=(0,2.74,1.6);R=[(roda(v,0,1.,c,pit=ang2,rol=ang),m) for v,m in LAMP];p=roda(np.array([[[0,-1.29,0,0,1,0,0,0]]*3],np.float32),0,1.,c,pit=ang2,rol=ang)[0,0,:3];R.append((roda(roda(ESF,0,.045,(0,-1.25,0)),0,1.,c,pit=ang2,rol=ang),LUZ if on>.02 else PRE));return R,p-[0,.05,0]
POR_=caixa((0,0,0),(.94,2.1,.04),MAD,.8,so=True)
def porta(ab): return [(roda(POR_,ab,1.,(-.47,.01,-1.6)),MAD),(roda(roda(ESF,0,.032,(.86,1.02,.07)),ab,1.,(-.47,.01,-1.6)),FER)]
guarda('vazio');pronto()
