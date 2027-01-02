"""lugar36.py — cova e cemitério, cidade de noite, quarto da Dona Sônia; e os braços/asas do vampiro em primeira pessoa"""
from seres3 import *
import cv2
CET=mat('cetim',None,'ph/tx/velour_velvet_n.jpg',c=(.30,.012,.03),ru=.42,re=.45,nf=.5);TER_=ph('terra_','damp_sand',c=(.42,.30,.22),ru=1.);GRA=ph('grama','leafy_grass',c=(.30,.38,.26),ru=1.);PED=ph('lapide','mossy_rock',c=(1.1,1.12,1.1),ru=.9,nf=1.2);PEB=ph('lapide2','white_stucco',c=(.55,.58,.62),ru=.9);MAD=ph('madeira','dark_wood',c=(1.,.85,.7),ru=.5,re=.5);TAB=ph('tabua','worn_planks',c=(.7,.55,.45),ru=.9);FER=mat('ferro_',c=(.06,.065,.075),ru=.4,me=.6,re=.8);DOU=mat('dourado',c=(.95,.62,.20),ru=.28,me=1.,re=1.);OSS=mat('marfim',c=(.92,.86,.70),ru=.35,re=.5);BRI=mat('luzquarto',c=(1.,.66,.32),em=6.,tipo=2);VID=mat('vidro_',c=(.10,.13,.16),ru=.05,re=1.,tipo=1)
PALI=mat('palida',c=(.36,.40,.47),ru=.5,re=.35,tipo=4);GARR=mat('garrap',c=(.05,.03,.04),ru=.2,re=1.);MAN=mat('mangap',None,'ph/tx/velour_velvet_n.jpg',c=(.035,.026,.05),ru=.8,re=.25,nf=.8);PUN=mat('punhop',None,'ph/tx/denim_fabric_03_n.jpg',c=(.80,.78,.76),ru=.9,nf=.5);MEM=mat('membrana',None,'ph/tx/leather_white_n.jpg',c=(.10,.030,.045),ru=.6,re=.4,tipo=3,nf=1.3);FOR=mat('forro',None,'ph/tx/velour_velvet_n.jpg',c=(.45,.015,.04),ru=.5,re=.4,nf=.5)
import c4 as _c4;_c4.VID=VID
def malha_(x0,x1,z0,z1,nx,nz,f,m,esc=1.,ok=None):
    X,Z_=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(z0,z1,nz));Y=f(X,Z_);gx=np.gradient(Y,axis=1)/((x1-x0)/(nx-1));gz=np.gradient(Y,axis=0)/((z1-z0)/(nz-1));n=np.stack([-gx,np.ones_like(X),-gz],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);G=np.concatenate([np.stack([X,Y,Z_],-1),n,np.stack([X/esc,Z_/esc],-1)],-1);a,b,c,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];v=np.stack([np.stack([a,b,c],2),np.stack([a,c,d],2)],2).reshape(-1,3,8)
    if ok is not None: v=v[ok(v[...,0].mean(1),v[...,2].mean(1))]
    poe(v,m)
def capim(n,x0,x1,z0,z1,h0,ok,mats,s=3):
    r=np.random.default_rng(s);x=r.uniform(x0,x1,n);z=r.uniform(z0,z1,n);k=ok(x,z);x,z=x[k],z[k];n=len(x);h=h0*(.5+r.random(n)**1.5);d=r.random(n)*6.283;w=.004+.004*r.random(n);bx,bz=np.cos(d),np.sin(d);inc=.2+.7*r.random(n);y=chao(x,z);T=[]
    P=lambda k,s_:np.stack([x+bx*h*inc*k*k-bz*w*s_*(1-k**2),y+h*k,z+bz*h*inc*k*k+bx*w*s_*(1-k**2)],-1);no=np.stack([-bx*.5,np.ones(n)*.85,-bz*.5],-1);f=lambda p:np.concatenate([p,no,np.zeros((n,2))],-1);A_,B_,C_,D_=P(0,-1),P(0,1),P(.6,1),P(.6,-1);t=np.concatenate([np.stack([f(A_),f(B_),f(C_)],1),np.stack([f(A_),f(C_),f(D_)],1),np.stack([f(D_),f(C_),f(P(1,0))],1)]);c=np.tile(r.integers(0,len(mats),n),3)
    for i,m in enumerate(mats): poe(t[c==i],m)
chao=lambda X,Z:.10*np.sin(X*.55+1)*np.cos(Z*.42)+.04*np.sin(X*1.7+Z*1.3)-.10*np.exp(-((X/1.2)**2+(Z/1.8)**2))
FOL=mat('folha',c=(.085,.15,.07),ru=.6,re=.3);FO2=mat('folha2',c=(.15,.17,.09),ru=.6,re=.3)
naC=lambda x,z,m=0.:(np.abs(x)>.44+m)|(np.abs(z)>1.14+m)
def lapide(x,z,h,l,tp,yaw,m,inc=0.):
    if tp==0:
        a=np.linspace(0,math.pi,14);P=[(-l,0)]+[(-l*math.cos(q),h-l*.8+l*.8*math.sin(q)) for q in a]+[(l,0)];e=.075;T=[]
        for s in(-1,1):
            for i in range(1,len(P)-1): T+=[[p[0],p[1],s*e,0,0,s,p[0],p[1]] for p in(P[0],P[i],P[i+1])]
        for p,q in zip(P,P[1:]): d=np.array([q[0]-p[0],q[1]-p[1]]);n=np.array([-d[1],d[0]])/np.linalg.norm(d);n=n if n[1]>-.01 or abs(n[0])>.9 else -n;A=[(p[0],p[1],-e),(q[0],q[1],-e),(q[0],q[1],e),(p[0],p[1],e)];T+=[[*A[i],n[0],n[1],0,A[i][1],A[i][2]] for i in(0,1,2,0,2,3)]
        v=np.array(T,np.float32).reshape(-1,3,8);v=np.concatenate([v,caixa((-l*1.25,0,-.16),(l*1.25,.12,.16),m,so=True)])
    else: v=np.concatenate([caixa((-.075,0,-.06),(.075,h*1.25,.06),m,so=True),caixa((-l,h*.78,-.055),(l,h*.78+.15,.055),m,so=True),caixa((-l*.9,0,-.22),(l*.9,.18,.22),m,so=True)])
    poe(roda(v,yaw,1.,(x,float(chao(np.array(x),np.array(z)))-.04,z),pit=inc,rol=inc*.7),m)
def galho(p,d,l,r_,n,rr):
    if n==0 or r_<.006: return
    q=[np.array(p,float)];d=np.array(d,float)
    for i in range(5): d=d+np.array([rr.gauss(0,.16),rr.gauss(.02,.12),rr.gauss(0,.16)]);d/=np.linalg.norm(d);q.append(q[-1]+d*l/5)
    poe(*tubo3(suave(q,12),np.linspace(r_,r_*.55,12)*(1+.10*np.sin(np.arange(12)*2.1)),TRO,9,.6))
    for _ in range(3 if n>2 else 2): e=d+np.array([rr.gauss(0,.65),rr.gauss(.12,.35),rr.gauss(0,.65)]);galho(q[-1] if _<2 else q[3],e/np.linalg.norm(e),l*rr.uniform(.6,.85),r_*.55,n-1,rr)
TRO=ph('tronco','dark_wood',c=(.34,.29,.28),ru=.95,nf=1.5)
def cemiterio():
    malha_(-16,16,-9,34,130,170,chao,GRA,1.6,lambda x,z:naC(x,z));capim(60000,-7,7,-4,16,.17,lambda x,z:naC(x,z,.10)&(r_n(x,z)>.2),(FOL,FOL,FO2));rr=random.Random(5)
    # cova: paredes de terra, montes e caixão
    for O,U,n in(((-.44,-1.6,-1.14),(0,0,2.28),(1,0,0)),((.44,-1.6,-1.14),(0,0,2.28),(-1,0,0)),((-.44,-1.6,-1.14),(.88,0,0),(0,0,1)),((-.44,-1.6,1.14),(.88,0,0),(0,0,-1))): quad(O,U,(0,1.62,0),TER_,(0,0,2,1.4),n)
    for i in range(70): a=rr.uniform(0,6.28);R=rr.uniform(.05,.16);x=.52*math.cos(a)*1.12;z=1.22*math.sin(a)*1.04;x+=math.copysign(.10,x);poe(roda(ESF,rr.uniform(0,90),(R,R*.6,R*1.1),(x,.0+rr.uniform(-.02,.05),z)),TER_)
    v=molda([eli((1.15,.05,.2),(.55,.42,.9)),eli((1.25,.05,-.6),(.45,.30,.5)),eli((1.0,.0,.9),(.4,.25,.4))],(),60,.12,uv=1.2,rug=.05,marg=.12,sem=3);poe(v,TER_);poe(*tubo3([(1.35,.25,.25),(1.55,1.35,.05)],.018,MAD,8));poe(roda(caixa((-.12,-.32,-.012),(.12,.0,.012),FER,so=True),12,1.,(1.34,.32,.26),rol=-12),FER)
    caixa((-.36,-1.26,-1.08),(.36,-1.22,1.08),MAD)
    for a,b in(((-.36,-1.22,-1.08),(-.325,-.64,1.08)),((.325,-1.22,-1.08),(.36,-.64,1.08)),((-.36,-1.22,-1.08),(.36,-.64,-1.045)),((-.36,-1.22,1.045),(.36,-.64,1.08))): caixa(a,b,MAD)
    for s in(-1,1):   # cetim acolchoado
        for i in range(9):
            for j in range(3): poe(roda(ESF,0,(.030,.105,.125),(s*.325,-1.13+j*.19,-.96+i*.24+(j%2)*.03)),CET)
    for i in range(4):
        for j in range(3): poe(roda(ESF,0,(.095,.105,.030),(-.24+i*.16,-1.13+j*.19,1.045)),CET);poe(roda(ESF,0,(.095,.105,.030),(-.24+i*.16,-1.13+j*.19,-1.045)),CET)
    malha_(-.33,.33,-1.05,1.05,40,120,lambda x,z:-1.215+.035*np.abs(np.sin(x*19))*np.abs(np.sin(z*19))+.0*x,CET,.6)
    # lápides, cruzes, árvores, grade e capela
    k=0
    for z in(-1.7,3.2,5.6,8.2,11.,14.,17.5,21.5):
        for x in(-9.5,-7.1,-4.9,-2.7,-.2,2.5,4.8,7.,9.4):
            k+=1
            if abs(x)<1.2 and z<14: continue
            if rr.random()<.16: continue
            lapide(x+rr.uniform(-.5,.5),z+rr.uniform(-.5,.5),rr.uniform(.75,1.25),rr.uniform(.28,.42),int(rr.random()<.32),rr.uniform(-14,14),(PED,PED,PEB)[k%3],rr.uniform(-7,7))
    lapide(0,-1.62,1.25,.40,1,0,PED)
    for x,z,l,s in((-5.4,7.,1.9,2),(6.2,9.5,2.2,7),(-9.,16.,2.4,4),(4.0,19.,2.3,9),(8.8,2.5,1.8,11)): galho((x,-.1,z),(rr.uniform(-.15,.15),1,0),l,.20,6,random.Random(s))
    for x in np.arange(-15,15.1,.32): z=26.;poe(*tubo3([(x,-.1,z),(x,1.75,z)],.016,FER,6));poe(roda(lat([(0,.034),(.12,.0)],6),0,1.,(x,1.75,z)),FER)
    for y in(.35,1.5): caixa((-15,y,25.97),(15,y+.05,26.03),FER)
    caixa((-3.2,-.2,27.5),(-.2,3.4,31),PEB);v=np.array([[-3.5,3.4,27.3],[.1,3.4,27.3],[-1.7,5.6,27.3]]);poe(np.array([[*p,0,0,-1,p[0],p[1]] for p in v],np.float32).reshape(-1,3,8),PEB)
    for s in(-1,1): quad((-1.7,5.65,27.2),(s*1.95,-2.35,0),(0,0,4),FER,(0,0,2,3),(s*.7,.7,0))
    caixa((-1.76,5.5,27.25),(-1.64,6.9,27.37),FER);caixa((-2.1,6.3,27.25),(-1.3,6.42,27.37),FER);quad((-2.2,0,27.47),(1.,0,0),(0,2.1,0),BRI2,(0,0,1,1),(0,0,-1))
r_n=lambda x,z:np.abs(np.sin(x*12.9898+z*78.233)*43758.5453)%1
BRI2=mat('luzcapela',c=(1.,.50,.18),em=1.3,tipo=2)
#
_tampa=[(np.concatenate([caixa((-.37,0,-1.09),(.37,.035,1.09),MAD,so=True),caixa((-.06,.035,-.75),(.06,.055,.55),DOU,so=True),caixa((-.22,.035,-.42),(.22,.055,-.30),DOU,so=True)]),MAD)]
_tc=np.concatenate([roda(ESF,0,(.112,.034,.152),(-.32+i*.16+(j%2)*.0,-.002,-.92+j*.23)) for i in range(5) for j in range(9)]);_tb=np.concatenate([roda(ESF[::2],0,.012,(-.24+i*.16,-.026,-.805+j*.23)) for i in range(4) for j in range(8)])
def tampa(p,yaw=0.,pit=0.,rol=0.): return [(roda(v,yaw,1.,p,pit,rol),m) for v,m in _tampa+[(_tc,CET),(_tb,DOU)]]
# ================= CIDADE
JAC=[mat('jan1',c=(1.,.66,.30),em=3.2,tipo=2),mat('jan2',c=(1.,.80,.52),em=2.6,tipo=2),mat('jan3',c=(.55,.80,1.),em=2.2,tipo=2)];JAP=mat('janap',c=(.02,.028,.04),ru=.08,re=1.);PRE=[ph('pred1','white_stucco',c=(.50,.50,.56),ru=.9),ph('pred2','plaster_brick_01',c=(.75,.62,.58),ru=.95),ph('pred3','damaged_plaster',c=(.48,.55,.62),ru=.95),ph('pred4','box_profile_metal_sheet',c=(.4,.45,.55),ru=.6,re=.6)];ASF=mat('asfalto',None,'ph/tx/damp_sand_n.jpg',c=(.022,.024,.032),ru=.55,re=.35,nf=.8);FAX=mat('faixar',c=(.7,.7,.66),ru=.8);NEO=[mat('neon1',c=(1.,.10,.35),em=7.,tipo=2),mat('neon2',c=(.12,.75,1.),em=6.,tipo=2),mat('neon3',c=(.3,1.,.45),em=5.,tipo=2)]
LAJ=ph('laje','damaged_plaster',c=(.10,.115,.15),ru=.95)
def cidade():
    rr=random.Random(8);quad((-120,0,-40),(240,0,0),(0,0,400),ASF,(0,0,80,130),(0,1,0));Q={m:[] for m in JAC+[JAP]}
    def q(O,U,V_,m,n): Q[m].append(quad(O,U,V_,m,n=n,so=True))
    for ix,x0 in enumerate((-86,-62,-38,-13.5,13.5,38,62,86)):
        z=-30.
        while z<330:
            pr=rr.uniform(13,21);l=rr.uniform(8,9.5) if abs(x0)<20 else 10.;h=rr.uniform(20,58)*(1. if abs(x0)<20 else 1.15);m=rr.choice(PRE);s=-1 if x0>0 else 1;xf=x0+(-s)*0;a=x0-l if s>0 else x0;b=x0 if s>0 else x0+l;z1=z+pr-.8
            caixa((a,0,z),(b,h,z1),m,6.);caixa((a-.25,h,z-.25),(b+.25,h+.9,z1+.25),LAJ,6.);xs=b+.02 if s>0 else a-.02;ns=(1,0,0) if s>0 else (-1,0,0);perto=abs(x0)<40
            for y in np.arange(4.,h-2.,3.1):
                for zz in np.arange(z+1.2,z1-1.6,2.5):
                    u=rr.random();mm=JAP if u>.42 else rr.choice(JAC)
                    if perto or mm!=JAP: q((xs,y,zz),(0,0,1.35),(0,1.7,0),mm,ns)
                for xx in np.arange(a+.9,b-1.5,2.5):
                    u=rr.random();mm=JAP if u>.42 else rr.choice(JAC)
                    if perto or mm!=JAP: q((xx,y,z-.02),(1.35,0,0),(0,1.7,0),mm,(0,0,-1))
            if perto:
                for y in np.arange(3.6,h-2,3.1): caixa((min(xs,xs+s*.5),y,z+.4),(max(xs,xs+s*.5),y+.12,z1-.4),m,6.)
                c=((a+b)/2+rr.uniform(-2,2),h+.9,(z+z1)/2);poe(roda(lat([(0,1.3),(2.4,1.3),(3.1,.0)],14),0,1.,c),PRE[3]);poe(*tubo3([(a+1.5,h,z+2),(a+1.5,h+6,z+2)],.06,FER,6));poe(roda(ESF[::2],0,.22,(a+1.5,h+6,z+2)),NEO[0])
                if rr.random()<.55: n_=rr.choice(NEO);y=rr.uniform(6,h*.6);zz=z+rr.uniform(2,pr-4);caixa((min(xs,xs+s*1.6),y,zz),(max(xs,xs+s*1.6),y+rr.uniform(3,7),zz+.25),n_)
            z+=pr
    for m,v in Q.items(): poe(np.concatenate(v),m)
    for z in np.arange(-30,330,7.): caixa((-.15,.01,z),(.15,.03,z+3.4),FAX)
    for z in np.arange(-28,330,18.):
        for s in(-1,1): poe(*tubo3(suave([(s*11.8,0,z),(s*11.8,7,z),(s*11.3,8.4,z),(s*9.2,8.7,z)],14),.09,FER,7));poe(roda(ESF,0,(.55,.16,.25),(s*9.0,8.6,z)),BRI)
#
# ================= QUARTO
PAP=ph('papel','decrepit_wallpaper',c=(.62,.66,.60),ru=.9);CHA=ph('chaoq','herringbone_parquet',c=(1.,.85,.7),ru=.35,re=.8);TAPE=ph('tapete','dirty_carpet',c=(.85,.35,.35),ru=1.);BRA_=mat('gesso',c=(.24,.20,.17),ru=.9);REN=mat('renda',None,'ph/tx/denim_fabric_03_n.jpg',c=(.75,.73,.70),ru=.95,tipo=3,nf=.4);COB=ph('colcha','quatrefoil_jacquard_fabric',c=(.42,.20,.26),ru=.95);LAT=mat('latao',c=(.9,.6,.25),ru=.3,me=1.,re=1.)
GENG=mat('gengiva',c=(.42,.07,.09),ru=.35,re=.6)
def dentes_v(p,e=1.,ang=0.):
    """um par de presas com gengiva de osso"""
    R=[tubo3(suave([(-.075,.012,.0),(-.04,.0,-.028),(0,-.002,-.036),(.04,.0,-.028),(.075,.012,0)],16),.017,GENG,8)[0]]
    for i in range(-3,4): x=i*.021;l=.075 if abs(i)==2 else .026;z=-.036+.45*x*x/.075;R.append(tubo3([(x,0,z),(x*1.02,-l*.55,z-.004),(x*1.0,-l,z+.004)],[.0105,.0085 if abs(i)==2 else .009,.0008 if abs(i)==2 else .006],OSS,8)[0])
    return roda(R[0],0,e,p,rol=ang),roda(np.concatenate(R[1:]),0,e,p,rol=ang)
def quarto():
    rr=random.Random(6);quad((-3,0,0),(6,0,0),(0,0,6),CHA,(0,0,3,3),(0,1,0));quad((-3,3.1,0),(6,0,0),(0,0,6),BRA_,n=(0,-1,0));quad((-3,0,0),(0,0,6),(0,3.1,0),PAP,(0,0,3,1.55),(1,0,0));quad((3,0,0),(0,0,6),(0,3.1,0),PAP,(0,0,3,1.55),(-1,0,0));quad((-3,0,6),(6,0,0),(0,3.1,0),PAP,(0,0,3,1.55),(0,0,-1))
    for O,U,n in(((-3,0,0),(2.1,0,0),0),((.9,0,0),(2.1,0,0),0)): quad(O,U,(0,3.1,0),PAP,(0,0,1,1.55),(0,0,1));quad(np.array(O)-(0,0,.22),U,(0,3.4,0),PRE[0],(0,0,1,1.7),(0,0,-1))
    quad((-.9,2.35,0),(1.8,0,0),(0,.75,0),PAP,n=(0,0,1));quad((-.9,2.35,-.22),(1.8,0,0),(0,1.05,0),PRE[0],n=(0,0,-1))
    for a,b in(((-.98,0,-.26),(-.86,2.42,.04)),((.86,0,-.26),(.98,2.42,.04)),((-.98,2.32,-.26),(.98,2.42,.04))): caixa(a,b,TAB)
    for a,b in(((-3,0,5.95),(3,.16,6)),((-3,0,0),(-2.95,.16,6)),((2.95,0,0),(3,.16,6)),((-3,2.98,5.9),(3,3.1,6)),((-3,2.98,0),(-2.9,3.1,6)),((2.9,2.98,0),(3,3.1,6))): caixa(a,b,MAD)
    # portas abertas e varanda
    for s in(-1,1): v=roda(np.concatenate([caixa((0,0,0),(.09,2.3,.04),TAB,so=True),caixa((.77,0,0),(.86,2.3,.04),TAB,so=True),*[caixa((0,y,0),(.86,y+.07,.04),TAB,so=True) for y in(0,.75,1.5,2.23)]]),(-100 if s>0 else -80)+0,1.,(s*.9,0,-.2));poe(v,TAB)
    quad((-2.6,0,-1.7),(5.2,0,0),(0,0,1.7),PRE[2],(0,0,3,1),(0,1,0));caixa((-2.6,-.2,-1.7),(2.6,0,0),PRE[2])
    for x in np.arange(-2.55,2.56,.17): poe(*tubo3([(x,0,-1.62),(x+.02,.5,-1.62),(x,1.,-1.62)],.012,FER,6))
    caixa((-2.6,1.,-1.66),(2.6,1.05,-1.58),FER);quad((-4,-1,-.23),(8,0,0),(0,1.,0),PRE[0],n=(0,0,-1));quad((-6,3.4,-.23),(12,0,0),(0,4,0),PRE[0],(0,0,6,2),(0,0,-1));quad((-6,-1,-.23),(3.05,0,0),(0,4.4,0),PRE[0],(0,0,1.5,2),(0,0,-1));quad((2.95,-1,-.23),(3.05,0,0),(0,4.4,0),PRE[0],(0,0,1.5,2),(0,0,-1))
    # cama atravessada, com a colcha
    obj('GothicBed_01',(-.35,0,3.55),yaw=90,esc=(1.25,1.,1.35));malha_(-1.35,.95,2.85,4.25,60,40,lambda x,z:.64+.03*np.sin(x*5+z*3)*np.cos(z*4)+.012*np.sin(x*17),COB,.9);[poe(roda(ESF,rr.uniform(-6,6),(.24,.10,.36),(-1.25,.76,3.2+i*.72)),REN) for i in(0,1)]
    quad((-1.9,.012,1.),(3.6,0,0),(0,0,4.6),TAPE,(0,0,2,2.6),(0,1,0))
    obj('ClassicNightstand_01',(1.75,0,4.9),yaw=-90,esc=1.05);poe(roda(lat([(0,.10),(.02,.10),(.05,.03),(.22,.025),(.24,.0)],16),0,1.,(1.75,.74,4.9)),LAT);poe(roda(lat([(.20,.17),(.42,.10)],22),0,1.,(1.75,.74,4.9)),ABA);poe(roda(ESF,0,.045,(1.75,1.02,4.9)),BRI)
    obj('GothicCommode_01',(-2.65,0,1.2),yaw=90);obj('ornate_mirror_01',(-2.97,1.95,1.2),yaw=90,esc=1.6);obj('vintage_grandfather_clock_01',(2.70,0,1.4),yaw=-90);obj('Chandelier_02',(0,2.15,2.2),esc=1.1);obj('tea_set_01',(-2.6,1.22,1.2),yaw=60)
    for i in range(5): a=i*1.2566;poe(roda(ESF[::2],0,.028,(.33*math.cos(a),2.72,2.2+.33*math.sin(a))),BRI3)
    # parede dos troféus
    for j in range(5):
        for i in range(8):
            x=-2.55+i*.73+.0*(j%2);y=.62+j*.50
            v=roda(lat([(0,.0),(.0,.20),(.03,.20),(.045,.165),(.045,.0)],26),0,(1.,1.,.88),(x,y,5.98),pit=-90);poe(v,MAD);g_,d_=dentes_v((x,y+.045,5.915),1.55,rr.uniform(-4,4));poe(g_,GENG);poe(d_,OSS);caixa((x-.05,y-.135,5.922),(x+.05,y-.105,5.935),LAT)
    for x in(-2.9,2.9): poe(*tubo3(suave([(x,2.9,5.9),(x+.02,2.2,5.88),(x,1.2,5.9)],20),.008,TAB,6));[poe(roda(ESF,i*40,(.055,.05,.055),(x+.03*math.sin(i*2),2.8-i*.13,5.86)),REN) for i in range(12)]
ABA=mat('abajur',c=(1.,.55,.26),em=1.5,tipo=2);BRI3=mat('velaq',c=(1.,.62,.28),em=4.,tipo=2)
#
SETS['vazio']=[(np.zeros((0,3,8),np.float32),np.zeros(0,np.int32))]*2
# ================= BRAÇOS DO VAMPIRO
def garras_(f,ab,pol):
    R=[]
    for i,J in enumerate(dedos(f,ab,pol)): J=J[0]+(J-J[0])*(1.10 if i<4 else 1.04);d=J[-1]-J[-2];d/=np.linalg.norm(d);b=J[-1]+d*.004;R.append(tubo3(suave([b-d*.004,b+d*.012,b+d*.030+np.array([0,-.004,0])],7),[.0084,.0078,.0068,.0054,.004,.002,.0002],GARR,8)[0])
    return np.concatenate(R)
_gr={}
def bracov(p,di,cima,ombro,lado=1,fecha=.3,abre=.3,pol=.4,cot=(0,-.10,0),esc=1.):
    """mão pálida com garras, punho de camisa e manga de veludo"""
    p,di,om=np.array(p,float),np.array(di,float),np.array(ombro,float);di=di/np.linalg.norm(di);v,_=luva2(fecha,abre,pol);k=(tuple(np.round(np.broadcast_to(fecha,4),2)),round(abre,2),round(pol,2))
    if k not in _gr: _gr[k]=garras_(*k)
    R=[(eixo(v,p,di,cima,.98*esc,lado),PALI),(eixo(_gr[k],p,di,cima,.98*esc,lado),GARR)];b=p-di*.030;m=(b+om)/2+np.array(cot);Q=suave([b,b*.55+m*.45-di*.02,m,om],80);s=np.linspace(0,1,80);R+=[tubo3([p-di*.045,p-di*.005,p+di*.012],np.array([.040,.043,.046])*esc,PUN,26),tubo3(Q,(.050+.026*np.minimum(1,s*2.)+.0035*np.sin(s*46+.9*np.sin(s*19)))*esc,MAN,26,6,3)];return R
def asa(T,s,o,f,ab=1.,fr=(0,0,1)):
    """asa em primeira pessoa: s lado, o olho, f batida -1..1; ossos e membrana"""
    o=np.array(o,float);om=o+(s*.26,-.66,.30);co=o+(s*.40,-.52+.10*f,.72);pu=o+(s*.36,-.20+.24*f,1.12);D=[]
    for k in range(4): a=math.radians(28+36*k+16*f);l=(1.05,1.10,1.0,.86)[k];D.append(pu+np.array([s*math.sin(a)*l,math.cos(a)*l*.9,.22-.10*k+.12*f])*ab)
    R=[tubo3(suave([om,co,pu],26),np.linspace(.055,.026,26)*(1+.1*np.sin(np.arange(26)*1.3)),MAN,14,4),tubo3([pu,pu+(0,.06,.03),pu+(-s*.02,.13,.04)],[.016,.012,.001],OSS,8)]
    for q in D: R.append(tubo3(suave([pu,pu*.5+q*.5+(0,.05,0),q],18),np.linspace(.020,.004,18),MAN,9,4))
    P=[om+(s*.10,-.35,.1)]+D[::-1];n=9
    for a,b in zip(P,P[1:]):   # membrana entre os dedos, com barriga
        u=np.linspace(0,1,n);G=[]
        for i in u:
            pa=pu*(1-i)+a*i;pb=pu*(1-i)+b*i;l=[]
            for j in u: bal=math.sin(math.pi*j);x=pa*(1-j)+pb*j;x=x+(pu-x)*.20*bal*i*i+np.array([0,-.10*bal*i-.02*math.sin(T*16+i*5+j*4)*i,0]);l.append(x)
            G.append(l)
        G=np.array(G);du=np.gradient(G,axis=1);dv=np.gradient(G,axis=0);N=np.cross(du,dv);N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9;N*=np.sign(N[...,1:2]+1e-6);X=np.concatenate([G,N,np.stack(np.meshgrid(u*2,u*2),-1)],-1);A_,B_,C_,D_=X[:-1,:-1],X[:-1,1:],X[1:,1:],X[1:,:-1];R.append((np.stack([np.stack([A_,B_,C_],2),np.stack([A_,C_,D_],2)],2).reshape(-1,3,8).astype(np.float32),MEM))
    return R
# ================= CONSULTÓRIO NO PORÃO
import skia as _sk
def _etq():
    p='k36/t/etq.png'
    if os.path.exists(p): return p
    g=_sk.Surface(512,256);c=g.getCanvas();c.clear(_sk.Color(222,205,165));r=random.Random(2)
    for i in range(220): c.drawCircle(r.uniform(0,512),r.uniform(0,256),r.uniform(2,26),_sk.Paint(Color=_sk.Color(150,110,60,r.randint(4,22)),AntiAlias=True))
    P=_sk.Paint(Color=_sk.Color(70,24,16),AntiAlias=True);c.drawString('HOJE',62,186,_sk.Font(_sk.Typeface('DejaVu Serif',_sk.FontStyle.BoldItalic()),148),P);P.setStyle(_sk.Paint.kStroke_Style);P.setStrokeWidth(9);c.drawLine(56,214,456,204,P);c.drawRect(_sk.Rect.MakeLTRB(12,12,500,244),P)
    cv2.imwrite(p,g.makeImageSnapshot().toarray(colorType=_sk.kBGRA_8888_ColorType)[...,:3].copy());return p
def _etq2():
    p='k36/t/etq2.png'
    if not os.path.exists(p):
        a=np.full((256,512,3),(150,190,208),np.uint8);r=random.Random(3)
        for y in(95,165):
            x=50
            while x<440: w=r.randint(16,40);cv2.ellipse(a,(x,y),(w//2,r.randint(14,30)),r.randint(-30,30),20,330,(30,30,70),7,16);x+=w
        cv2.rectangle(a,(12,12),(500,244),(30,30,70),7);cv2.imwrite(p,a)
    return p
ETQ=mat('etq',_etq(),c=(1.,1.,1.),ru=.95);ETQ2=mat('etq2',_etq2(),c=(.9,.9,.9),ru=.95)
AZL=ph('azul_','interior_tiles',c=(.62,.80,.74),ru=.45,re=.7);PEP=ph('pedrap','mossy_rock',c=(.85,.82,.78),ru=.9,nf=1.4);TIJ=ph('tijolo','plaster_brick_01',c=(.72,.55,.46),ru=.95,nf=1.3);CHP=ph('chaop','cobblestone_floor_04',c=(.62,.58,.56),ru=.5,re=.7,nf=1.2);INO=mat('inox',c=(.72,.76,.80),ru=.22,me=1.,re=1.);FEV=ph('ferrug','rusty_metal_02',c=(.9,.8,.75),ru=.6,re=.6);COU=mat('couro','ph/tx/leather_white_d.jpg','ph/tx/leather_white_n.jpg',c=(.42,.05,.06),ru=.45,re=.6,nf=1.);TIR=mat('tira','ph/tx/leather_white_d.jpg','ph/tx/leather_white_n.jpg',c=(.34,.17,.08),ru=.6,re=.4,nf=1.2);BOT=mat('bota','ph/tx/leather_white_d.jpg','ph/tx/leather_white_n.jpg',c=(.055,.045,.05),ru=.3,re=.9,nf=1.);CAL=mat('calca',None,'ph/tx/denim_fabric_03_n.jpg',c=(.004,.007,.030),ru=1.4,nf=.5);LAC=mat('lampc',c=(1.,.93,.80),em=2.2,tipo=2);LAV_=mat('vela_f',c=(1.,.55,.15),em=9.,tipo=2);CER=mat('cera',c=(.85,.78,.62),ru=.5,re=.4,tipo=4);VEL2=mat('forrog',None,'ph/tx/velour_velvet_n.jpg',c=(.10,.008,.014),ru=.8,re=.3,nf=.5);POT=mat('pote',c=(.42,.58,.50),ru=.08,re=1.,tipo=1);LARD=mat('forad',c=(1.,.62,.28),em=2.2,tipo=2)
def presa3(l,r=None):
    """presa curva: raiz na origem, ponta em +z"""
    r=r or l*.17;return tubo3(suave([(0,0,-l*.18),(0,.0,0),(0,l*.03,l*.4),(0,-l*.02,l*.75),(0,-l*.14,l)],26),r*np.interp(np.linspace(0,1,26),[0,.10,.2,.5,.8,1],[.45,.8,1.,.82,.42,.01]),OSS,14)[0]
def vela(p,h=.16,r=.024): poe(roda(lat([(0,r*1.5),(.01,r*1.4),(.015,r),(h,r*.92),(h+.004,.0)],14),0,1.,p),CER);poe(*tubo3([(p[0],p[1]+h,p[2]),(p[0],p[1]+h+.014,p[2])],.002,FER,5));poe(roda(lat([(0,.001),(.012,.0085),(.028,.006),(.05,.0002)],10),0,1.,(p[0],p[1]+h+.012,p[2])),LAV_)
JAN=(-2.6,1.45,2.55,2.75,3.95)   # x, y0, y1, z0, z1
def consultorio():
    rr=random.Random(12);X=2.6;Z0,Z1=-1.6,5.2;x,y0,y1,z0,z1=JAN
    quad((-X,0,Z0),(2*X,0,0),(0,0,Z1-Z0),CHP,(0,0,2.6,3.4),(0,1,0))
    # abóbada de tijolo
    n=14;P=[(X*math.cos(a),2.55+.75*math.sin(a)) for a in np.linspace(0,math.pi,n+1)]
    for (a,b),(c,d) in zip(P,P[1:]): v=quad((a,b,Z0),(c-a,d-b,0),(0,0,Z1-Z0),TIJ,(0,0,.5,4.2),(-(a+c)/2/X,-.8,0),so=True);poe(v,TIJ)
    for z in(.4,2.45,4.55):
        for (a,b),(c,d) in zip(P,P[1:]): m=np.array([(a+c)/2,(b+d)/2]);poe(*tubo3([(a*.985,b-.03,z),(c*.985,d-.03,z)],.085,PEP,8,2.))
        for s in(-1,1): caixa((s*X-.10,0,z-.12),(s*X+.10,2.6,z+.12),PEP,.8)
    # paredes: azulejo embaixo, pedra em cima
    for s in(-1,1):
        for a,b in(((Z0,Z1),) if s>0 else ((Z0,z0),(z1,Z1))): quad((s*X,0,a),(0,0,b-a),(0,1.3,0),AZL,(0,0,(b-a)/1.3,1),(-s,0,0));quad((s*X,1.3,a),(0,0,b-a),(0,1.3,0),PEP,(0,0,(b-a)/1.5,.85),(-s,0,0));caixa((s*X-.03,1.27,a),(s*X+.03,1.33,b),MAD)
    quad((-X,0,z0),(0,0,z1-z0),(0,1.3,0),AZL,(0,0,.92,1),(1,0,0));quad((-X,1.3,z0),(0,0,z1-z0),(0,y0-1.3,0),PEP,(0,0,.8,.1),(1,0,0));quad((-X,y1,z0),(0,0,z1-z0),(0,2.62-y1,0),PEP,(0,0,.8,.1),(1,0,0))
    for O,U,V_,m in(((-X-.35,y0,z0),(.35,0,0),(0,0,z1-z0),(0,1,0)),((-X-.35,y1,z0),(.35,0,0),(0,0,z1-z0),(0,-1,0)),((-X-.35,y0,z0),(.35,0,0),(0,y1-y0,0),(0,0,1)),((-X-.35,y0,z1),(.35,0,0),(0,y1-y0,0),(0,0,-1))): quad(O,U,V_,PEP,(0,0,.3,.8),m)
    for z in np.linspace(z0,z1,7)[1:-1]: poe(*tubo3([(-X-.12,y0,z),(-X-.12,y1,z)],.016,FER,8))
    poe(*tubo3([(-X-.12,(y0+y1)/2,z0),(-X-.12,(y0+y1)/2,z1)],.014,FER,8))
    for z,nz in((Z0,1),(Z1,-1)): quad((-X,0,z),(2*X,0,0),(0,1.3,0),AZL,(0,0,4,1),(0,0,nz));quad((-X,1.3,z),(2*X,0,0),(0,2.1,0),PEP,(0,0,3.2,1.3),(0,0,nz))
    # porta no fundo, com arco de pedra
    for a in np.linspace(0,math.pi,9): poe(roda(caixa((-.12,-.10,-.10),(.12,.10,.08),PEP,.6,so=True),0,1.,(1.35+.62*math.cos(a),1.85+.40*math.sin(a),Z1-.02),rol=math.degrees(a)+90),PEP)
    for s in(-1,1): caixa((1.35+s*.62-.11,0,Z1-.12),(1.35+s*.62+.11,1.88,Z1+.02),PEP,.7)
    quad((.80,0,Z1-.012),(1.1,0,0),(0,2.15,0),LARD,n=(0,0,-1))
    # estante com potes de dentes
    for y in(1.05,1.50,1.95):
        caixa((-1.9,y,Z1-.34),(.35,y+.035,Z1-.02),MAD)
        for i in range(8):
            px=-1.76+i*.27+rr.uniform(-.03,.03);h=rr.uniform(.17,.28);r=rr.uniform(.06,.085);pz=Z1-.18;poe(roda(lat([(0,r*.8),(.01,r),(h*.8,r),(h*.88,r*.72),(h,r*.72)],18),0,1.,(px,y+.036,pz)),POT,True);poe(roda(lat([(h,r*.78),(h+.03,r*.78),(h+.031,0)],14),0,1.,(px,y+.036,pz)),LAT)
            for k in range(26): poe(roda(presa3(rr.uniform(.035,.06)),rr.uniform(0,360),1.,(px+rr.uniform(-.7,.7)*r,y+.05+k*h*.024,pz+rr.uniform(-.7,.7)*r),pit=rr.uniform(-80,80)),OSS)
    for p in((-2.1,1.0,Z1-.55),(.62,1.05,Z1-.2),(.50,1.05,Z1-.14),(2.2,.95,3.7),(2.28,.95,3.85),(2.15,.95,3.95),(2.3,.95,1.5)): vela(p,rr.uniform(.08,.2))
    caixa((-2.3,.0,Z1-.75),(-1.95,1.0,Z1-.35),MAD)
    # bancada da direita, dentadura gigante de gesso e ferramentas
    caixa((1.95,0,1.0),(2.58,.90,4.2),MAD,.9);caixa((1.90,.90,.95),(2.6,.95,4.25),INO)
    for i in range(3): caixa((1.93,.12+i*.26,1.1),(1.955,.34+i*.26,2.4),MAD,.5);poe(roda(ESF,0,.022,(1.92,.24+i*.26,1.75)),LAT)
    g,d=dentes_v((0,0,0),1.);poe(roda(g,-90,4.2,(2.25,1.30,2.75)),GENG);poe(roda(d,-90,4.2,(2.25,1.30,2.75)),OSS)
    for i in range(9): z=1.15+i*.09;poe(*tubo3([(2.05,.965,z),(2.22,.965,z+.01),(2.30,.972,z)],[.007,.005,.002],INO,7))
    # bandeja ao lado
    poe(*tubo3([(.86,0,1.15),(.86,.86,1.15)],.022,INO,10));caixa((.62,.86,.98),(1.12,.875,1.34),INO)
    for i in range(7): x_=.68+i*.062;poe(*tubo3([(x_,.885,1.02),(x_+.01,.885,1.18),(x_,.895,1.28)],[.006,.0045,.0015],INO,7))
    # luminária de cinco bocas
    poe(*tubo3(suave([(.55,3.2,.95),(.55,2.75,.95),(.75,2.5,1.05),(.30,2.32,1.0)],26),.026,INO,10))
    v=[roda(lat([(0,.30),(.03,.335),(.09,.30),(.13,.08)],30),0,1.,(0,0,0))];C_=(.30,2.20,1.0);poe(roda(np.concatenate(v),0,1.,C_,pit=22),AZM)
    for i in range(6): a=i*1.2566;o=np.array([0,-.004,0]) if i==5 else np.array([.20*math.cos(a),-.004,.20*math.sin(a)]);poe(roda(roda(lat([(-.012,.0),(-.010,.05),(.0,.062)],16),0,1.,o),0,1.,C_,pit=22),LAC)
    # a cadeira: braços, apoio dos pés
    for s in(-1,1):
        poe(roda(ESF,0,(.075,.045,.30),(s*.36,.98,.40)),COU);poe(*tubo3([(s*.36,.95,.55),(s*.36,.5,.50),(s*.22,.4,.35)],.025,INO,10))
    poe(roda(ESF,0,(.27,.07,.62),(0,.70,.55),pit=-3),COU);poe(roda(ESF,0,(.22,.05,.24),(0,.70,1.16),pit=-6),COU);poe(*tubo3([(0,.0,.5),(0,.68,.5)],[.16,.09],INO,18));poe(roda(lat([(0,.42),(.05,.38),(.06,0)],26),0,1.,(0,0,.5)),INO)
AZM=mat('esmalte',c=(.30,.46,.42),ru=.25,re=.9)
#
def pernas(T,ferve=0.):
    R=[]
    for s in(-1,1):
        q=.006*math.sin(T*31+s)*ferve;h=np.array([s*.105,.84,-.12]);j=np.array([s*.125,.855,.66]);k=np.array([s*.120,.80,1.22])+[q,abs(q),0];R.append(tubo3(suave([h,(h+j)/2+[0,.025,0],j,(j+k)/2+[0,.02,.0],k],46),np.interp(np.linspace(0,1,46),[0,.45,.55,1],[.080,.066,.060,.048])*(1+.02*np.sin(np.arange(46)*1.7)),CAL,20,5,2))
        g=[]
        for a,b in((k+[0,.06,-.03],k+[0,-.02,.03]),): g.append(tubo3(suave([a,k,b],8),[.052,.058,.058,.058,.058,.058,.056,.054],BOT,20,4,2)[0])
        R+=[(g[0],BOT),(roda(_BT,s*-9,1.,k+np.array([0,-.03,.045]),pit=-38),BOT),(roda(_SL,s*-9,1.,k+np.array([0,-.03,.045]),pit=-38),FER)]
    return R
_BT=molda([cap((0,.02,-.02),(0,-.01,.04),.058,.056),cap((0,-.01,.03),(0,-.022,.15),.052,.044),eli((0,-.025,.17),(.049,.036,.062))],(),70,.02,uv=6.,marg=.02);_SL=np.concatenate([roda(ESF,0,(.052,.012,.125),(0,-.062,.10)),roda(ESF,0,(.045,.026,.04),(0,-.062,-.015))])
def presos(T,forca=0.,dir_livre=False,fe=(.52,.42)):
    """braços amarrados nos apoios da cadeira"""
    R=[]
    for i,s in enumerate((-1,1)):
        if s>0 and dir_livre: continue
        w=np.array([math.sin(T*39+s)*.005,abs(math.sin(T*33+s))*.012,math.sin(T*27)*.004])*forca;p=np.array([s*.355,1.055,.50])+w;R+=bracov(p,(s*-.05,-.03,1.),(0,1,.05),(s*.40,1.02,-.22),1 if s<0 else -1,fe[i],.35,.7,(s*.03,.0,0),1.02)
        a=np.linspace(-.3,math.pi+.3,22);R.append(tubo3([(s*.355+.080*math.cos(q),1.020+.078*math.sin(q)+w[1]*.6,.42) for q in a],.012,TIR,8,6));R.append((roda(caixa((-.022,-.008,-.020),(.022,.008,.020),LAT,so=True),0,1.,(s*.355,1.106+w[1]*.6,.42)),LAT))
    return R
def broca(p,d,T,liga=1.,esc=1.):
    """broca enorme: p = ponta, d = para onde aponta"""
    d=np.array(d,float);d/=np.linalg.norm(d);p=np.array(p,float);e=esc;a=T*46*liga;u=np.cross(d,(0,1,0));u/=np.linalg.norm(u);w=np.cross(d,u);t=np.linspace(0,1,64);R=[]
    q=lambda z:p-d*z*e
    for f in(0,math.pi): R.append(tubo3([q(.17*(1-k))+(u*math.cos(k*22+a+f)+w*math.sin(k*22+a+f))*.0125*e*(1-k)**.55 for k in t],np.linspace(.0052,.0008,64)*e,INO,7))
    R+=[tubo3([q(.17),q(.0)],[.0085*e,.0005],INO,10),tubo3([q(.165),q(.18),q(.215),q(.22)],np.array([.014,.026,.030,.020])*e,LAT,20),tubo3(suave([q(.215),q(.30),q(.44),q(.56)],30),np.interp(np.linspace(0,1,30),[0,.1,.3,.7,1],[.024,.034,.030,.040,.032])*e,INO,24),tubo3([q(.33),q(.40)],np.array([.0345,.0345])*e,FEV,24),tubo3(suave([q(.55),q(.75)+np.array([.05,.10,0]),q(1.0)+np.array([.25,.5,.05]),q(1.05)+np.array([.4,1.2,.1])],40),.013*e,FER,9)];return R
def gaveta(x,y,z,T,falta=False):
    """gaveta forrada com presas da menor à maior; cada uma com etiqueta"""
    W_,D_=.50,.27;R=[(np.concatenate([caixa((-W_,-.05,-D_),(W_,-.03,D_),MAD,so=True),*[caixa(a,b,MAD,so=True) for a,b in(((-W_,-.05,-D_-.025),(W_,.05,-D_)),((-W_,-.05,D_),(W_,.05,D_+.025)),((-W_-.025,-.05,-D_-.025),(-W_,.05,D_+.025)),((W_,-.05,-D_-.025),(W_+.025,.05,D_+.025)))]]),MAD),(quad((-W_,-.028,-D_),(2*W_,0,0),(0,0,2*D_),VEL2,(0,0,3,1.6),(0,1,0),so=True),VEL2),(roda(ESF,0,(.05,.018,.022),(0,.0,-D_-.05)),LAT)];xs=-.455
    for i in range(9):
        l=(.035,.05,.065,.085,.105,.13,.165,.205,.33)[i];g=l*.36+.030;xs+=g/2
        if not(falta and i==8): R.append((roda(presa3(l,l*(.17 if i<8 else .155)),180+(-1)**i*8,1.,(xs,-.02,.06),pit=-86),OSS))
        R.append((roda(quad((-.022,0,-.012),(.044,0,0),(0,0,.024),ETQ2,(0,1,1,0),(0,1,0),so=True),(-1)**i*7,1.,(xs,-.024,-.215)),ETQ2));R.append(tubo3([(xs,-.022,-.20),(xs,-.02,.05)],.0012,CER,5));xs+=g/2
    c=np.array([x,y,z]);O=[]
    for v,m in R: w=v.copy();w[...,:3]+=c;O.append((w.astype(np.float32),m))
    return O
def presa_mao(p,yaw,pit,rol,l=.33):
    """a maior, na mão, com a etiqueta pendurada"""
    c=np.array(p,float);return [(roda(presa3(l,l*.155),yaw,1.,p,pit,rol),OSS)]
def etiqueta(p,yaw,pit,rol,e=1.): return [(roda(quad((-.055*e,-.0275*e,0),(.11*e,0,0),(0,.055*e,0),ETQ,(0,1,1,0),(0,0,-1),so=True),yaw,1.,p,pit,rol),ETQ)]

# ================= A CASA DA SOGRA
import atores36 as _AT
def _im(n,f):
    p=f'k36/t/{n}.png'
    if not os.path.exists(p): f(p)
    return p
def _placa(p):
    g=_sk.Surface(512,160);c=g.getCanvas();c.clear(_sk.Color(196,150,62));P=_sk.Paint(Color=_sk.Color(52,26,10),AntiAlias=True);F=_sk.Font(_sk.Typeface('DejaVu Serif',_sk.FontStyle.Bold()),94);t='NOVATO';c.drawString(t,256-F.measureText(t)/2,114,F,P);P.setStyle(_sk.Paint.kStroke_Style);P.setStrokeWidth(8);c.drawRect(_sk.Rect.MakeLTRB(12,12,500,148),P);cv2.imwrite(p,g.makeImageSnapshot().toarray(colorType=_sk.kBGRA_8888_ColorType)[...,:3].copy())
RETR=[mat(f'retr{i}',_im(f'r{i}',lambda p,i=i:_AT.retrato(i,p)),c=(.95,.95,.95),ru=.6,re=.5) for i in range(5)];PLAC=mat('placa',_im('placa',_placa),c=(1.,1.,1.),ru=.35,me=.3,re=.8)
PPV=ph('papelv','decrepit_wallpaper',c=(.30,.50,.40),ru=.9);PPR=ph('papelr','quatrefoil_jacquard_fabric',c=(.36,.16,.17),ru=.9);TOA=mat('toalha',None,'ph/tx/quatrefoil_jacquard_fabric_n.jpg',c=(.30,.25,.20),ru=.9,nf=.8);PRC=mat('porcel',c=(.86,.84,.80),ru=.15,re=1.);PEL=mat('pelo','ph/tx/dirty_carpet_d.jpg','ph/tx/dirty_carpet_n.jpg',c=(.62,.36,.22),ru=1.,nf=2.2);PEB=mat('pelob',None,'ph/tx/dirty_carpet_n.jpg',c=(.36,.34,.39),ru=1.,nf=1.6);VES=mat('vestido',None,'ph/tx/denim_fabric_03_n.jpg',c=(.045,.27,.21),ru=.9,nf=.5);ROS=mat('rosa',c=(.80,.20,.36),ru=.4,re=.6);AST=mat('assado','ph/tx/rock_boulder_cracked_d.jpg','ph/tx/rock_boulder_cracked_n.jpg',c=(1.15,.42,.16),ru=.28,re=1.,nf=1.2);VID_=mat('vidj',c=(.30,.46,.80),em=.55,tipo=2);PDR=ph('fach','plaster_brick_01',c=(.52,.50,.56),ru=.95,nf=1.3);PTA=ph('portv','dark_wood',c=(1.25,.34,.22),ru=.45,re=.6);HAL=mat('luzpt',c=(1.,.62,.28),em=3.,tipo=2);NEG=mat('negro',c=(.012,.010,.014),ru=1.);SAL=mat('salada',c=(.12,.42,.08),ru=.6,re=.5)
def osso(l=.46,r=.030):
    """osso enorme em x, com carne no meio"""
    a=l/2;V=[tubo3([(-a,0,0),(-a*.6,.004,0),(0,0,0),(a*.6,.004,0),(a,0,0)],np.array([1.15,.86,.8,.86,1.15])*r,OSS,16)[0]]
    for s in(-1,1): V+=[roda(ESF,0,r*1.45,(s*(a+.012),q*r*.95,q*r*.35)) for q in(-1,1)]
    m=np.linspace(-a*.62,a*.62,30);return [(np.concatenate(V),OSS),tubo3([(x,.012*math.sin(x*30),.006*math.cos(x*23)) for x in m],r*(1.1+1.75*np.sin(np.linspace(.06,3.08,30))**.7+.10*np.sin(np.arange(30)*1.9)),AST,26,2,1)]
def move(D,p,yaw=0.,pit=0.,rol=0.,e=1.): return [(roda(v,yaw,e,p,pit,rol),m) for v,m in D]
OSSO=osso()
def prato(x,z,y=.775,c=1):
    poe(roda(lat([(0,.0),(.004,.07),(.008,.09),(.020,.135),(.024,.135),(.016,.09),(.010,0)],30),0,1.,(x,y,z)),PRC)
    if c: poe(roda(ESF,z*90,(.075,.030,.055),(x-.01,y+.034,z)),AST);[poe(roda(ESF[::2],i*40,(.022,.012,.016),(x+.07*math.cos(i*1.1),y+.026,z+.07*math.sin(i*1.1))),SAL) for i in range(5)]
    for s in(-1,1): poe(*tubo3([(x+s*.17,y+.006,z-.09),(x+s*.172,y+.006,z+.02),(x+s*.17,y+.008,z+.10)],[.006,.004,.010],LAT,7))
def moldura(O,U,m,placa=None,w=.05):
    """quadro com moldura dourada; O canto de baixo, U largura, altura fixa .62"""
    O,U=np.array(O,float),np.array(U,float);n=-np.cross(U,(0,1,0));n/=np.linalg.norm(n);h=np.array([0,.60,0]);u=U/np.linalg.norm(U);quad(O+n*.012,U,h,m,(0,1,1,0),n)
    for a,b in((O,O+U),(O+h,O+U+h),(O,O+h),(O+U,O+U+h)): poe(*tubo3([a+n*.02-(b-a)*.04,(a+b)/2+n*.024,b+n*.02+(b-a)*.04],w*.62,LAT,8))
    for q in(O,O+U,O+h,O+U+h): poe(roda(ESF,0,w*.95,q+n*.025),LAT)
    if placa: c=O+U/2-(0,.125,0);quad(c-u*.13-(0,.04,0)+n*.03,u*.26,(0,.08,0),placa,(0,1,1,0),n)
def sala():
    X=2.3;Z0,Z1,Y=-1.4,5.2,2.95;quad((-X,0,Z0),(2*X,0,0),(0,0,Z1-Z0),ph('taco2','herringbone_parquet',c=(.75,.5,.36),ru=.35,re=.8),(0,0,2.2,3.2),(0,1,0));quad((-X,Y,Z0),(2*X,0,0),(0,0,Z1-Z0),MAD,(0,0,2,3),(0,-1,0))
    for z in np.arange(-1.,5.2,.9): caixa((-X,Y-.16,z-.08),(X,Y,z+.08),MAD)
    def par(O,U,n):
        O,U=np.array(O,float),np.array(U,float);l=np.linalg.norm(U);quad(O,U,(0,.95,0),MAD,(0,0,l,.95),n);quad(O+(0,.95,0),U,(0,Y-.95,0),PPV,(0,0,l/2.,1.),n);a=O+(0,.93,0);b=O+U+(0,1.0,0);nn=np.array(n)*.03;caixa(np.minimum(a,b)-abs(nn),np.maximum(a,b)+abs(nn),MAD)
    par((-X,0,Z1),(2*X,0,0),(0,0,-1));par((-X,0,Z0),(2*X,0,0),(0,0,1));z0,z1,y0,y1=1.5,2.9,.95,2.45
    par((-X,0,Z0),(0,0,z0-Z0),(1,0,0));par((-X,0,z1),(0,0,Z1-z1),(1,0,0));quad((-X,0,z0),(0,0,z1-z0),(0,.95,0),MAD,(0,0,1.4,.95),(1,0,0));quad((-X,y1,z0),(0,0,z1-z0),(0,Y-y1,0),PPV,(0,0,.7,.3),(1,0,0))
    for a,b in(((-X-.05,y0-.06,z0-.08),(-X+.08,y0,z1+.08)),((-X-.05,y1,z0-.08),(-X+.08,y1+.08,z1+.08)),((-X-.05,y0,z0-.08),(-X+.06,y1,z0)),((-X-.05,y0,z1),(-X+.06,y1,z1+.08)),((-X-.02,y0,(z0+z1)/2-.02),(-X+.02,y1,(z0+z1)/2+.02)),((-X-.02,1.72,z0),(-X+.02,1.76,z1))): caixa(a,b,MAD)
    # parede direita com o vão da porta z -.05 .. .95
    a,b=.10,1.10;par((X,0,Z0),(0,0,a-Z0),(-1,0,0));par((X,0,b),(0,0,Z1-b),(-1,0,0));quad((X,2.15,a),(0,0,b-a),(0,Y-2.15,0),PPV,(0,0,.5,.4),(-1,0,0));[caixa(p,q,TAB) for p,q in(((X-.06,0,a-.10),(X+.04,2.22,a)),((X-.06,0,b),(X+.04,2.22,b+.10)),((X-.06,2.12,a-.1),(X+.04,2.22,b+.1)))];quad((X+1.6,0,-1.),(0,0,3.2),(0,3,0),NEG,n=(-1,0,0));quad((X,0,-1.),(1.6,0,0),(0,0,3.2),CHP,(0,0,1,2),(0,1,0))
    # mesa posta
    caixa((-.66,.74,.42),(.66,.768,3.25),TOA,.8)
    for O,U,n in(((-.66,.46,.42),(1.32,0,0),(0,0,-1)),((-.66,.46,.42),(0,0,2.83),(-1,0,0)),((.66,.46,.42),(0,0,2.83),(1,0,0))): quad(O,U,(0,.30,0),TOA,(0,0,1.4 if n[2] else 2.8,.3),n)
    for x in(-.56,.56):
        for z in(.52,3.12): caixa((x-.05,0,z-.05),(x+.05,.74,z+.05),MAD)
    prato(.42,1.35);prato(-.42,1.35);prato(0,2.95);prato(-.42,2.25);prato(.42,2.25)
    poe(roda(lat([(0,0),(.01,.24),(.03,.30),(.035,.30),(.02,.2)],34),0,(1.,1.,.75),(0,.772,1.90)),LAT);poe(roda(ESF,0,(.20,.115,.15),(0,.88,1.90)),AST)
    for s in(-1,1): poe(*tubo3([(s*.14,.90,1.86),(s*.24,.97,1.80),(s*.30,1.02,1.77)],[.055,.032,.018],AST,14));poe(roda(ESF,0,.026,(s*.315,1.035,1.76)),OSS)
    for i in range(16): a=i*.3927;poe(roda(ESF[::2],i*50,(.05,.02,.03),(.25*math.cos(a),.805,1.90+.18*math.sin(a))),SAL)
    for p,h in(((-.16,.768,1.30),.20),((.17,.768,2.50),.24),((-.20,.768,2.62),.15),((.24,.768,1.15),.12)): vela(p,h)
    for x,z in((.20,1.10),(-.62+.40,2.10),(.26,2.78)): poe(roda(lat([(0,.034),(.004,.034),(.008,.005),(.07,.005),(.085,.03),(.14,.040),(.145,.036),(.09,.002)],20),0,1.,(x,.77,z)),mat('vinho',c=(.45,.02,.05),ru=.1,re=1.))
    obj('vintage_grandfather_clock_01',(-1.95,0,4.75),yaw=170);obj('GothicCommode_01',(1.2,0,4.85),yaw=180);obj('mantel_clock_01',(1.2,1.22,4.85),yaw=180);obj('Chandelier_02',(0,1.95,1.95),esc=1.);obj('potted_plant_01',(-1.95,0,.7),esc=1.2) if os.path.exists('ph/potted_plant_01') else 0
    for i in range(5): a=i*1.2566;poe(roda(ESF[::2],0,.028,(.30*math.cos(a),2.47,1.95+.30*math.sin(a))),BRI3)
    for i,x in enumerate((-.95,-.10)): moldura((x,1.55,Z1-.015),(.50,0,0),RETR[(i*2)%5])
    for s in(-1,1): moldura((X-.02,1.5,1.9+s*.0) if s>0 else (X-.02,1.5,3.6),(0,0,-.5),RETR[1 if s>0 else 3])
sala();guarda('sala')
def corredor():
    X=.85;Z0,Z1,Y=-1.,6.5,2.75;quad((-X,0,Z0),(2*X,0,0),(0,0,Z1-Z0),TAB,(0,0,1,4),(0,1,0));quad((-X,Y,Z0),(2*X,0,0),(0,0,Z1-Z0),MAD,(0,0,1,4),(0,-1,0));quad((-.42,.006,Z0),(.84,0,0),(0,0,Z1-Z0),TAPE,(0,0,1,6),(0,1,0))
    for s in(-1,1):
        n=(-s,0,0);quad((s*X,0,Z0),(0,0,Z1-Z0),(0,.95,0),MAD,(0,0,7,.95),n);quad((s*X,.95,Z0),(0,0,Z1-Z0),(0,Y-.95,0),PPR,(0,0,6,1.5),n);caixa((s*X-.03,.92,Z0),(s*X+.03,1.0,Z1),MAD);caixa((s*X-.03,0,Z0),(s*X+.03,.14,Z1),MAD)
    quad((-X,0,Z1),(2*X,0,0),(0,.95,0),MAD,(0,0,1.7,.95),(0,0,-1));quad((-X,.95,Z1),(2*X,0,0),(0,Y-.95,0),PPR,(0,0,1.4,1.5),(0,0,-1));caixa((-X,.92,Z1-.03),(X,1.,Z1),MAD)
    k=0
    for z in(.7,1.75,2.8,3.85,4.9): moldura((-X+.02,1.32,z-.24),(0,0,.48),RETR[k%5],ETQ2);k+=1
    for z in(1.2,2.25,3.3,4.35): moldura((X-.02,1.32,z+.24),(0,0,-.48),RETR[(k+1)%5],ETQ2);k+=1
    moldura((-.27,1.30,Z1-.02),(.54,0,0),VEL2,PLAC,.065)
    for z in(1.45,3.55,5.4):
        for s in((-1,1) if z<5 else (-1,1)): poe(*tubo3(suave([(s*X,1.75,z),(s*(X-.10),1.72,z),(s*(X-.12),1.80,z)],12),.010,LAT,8));vela((s*(X-.12),1.80,z),.08,.014)
    # entrada
    for a,b in(((-X,0,Z0),(-.52,Y,Z0+.06)),((.52,0,Z0),(X,Y,Z0+.06)),((-X,2.15,Z0),(X,Y,Z0+.06))): caixa(a,b,MAD)
corredor();guarda('corr')
def entrada():
    """varanda da casa: parede, vão da porta e o hall aceso atrás"""
    X=3.;P_=.52;H_=2.15
    for a,b in((-X,-P_),(P_,X)): quad((a,0,0),(b-a,0,0),(0,3.6,0),PDR,(0,0,(b-a)/1.6,2.2),(0,0,-1))
    quad((-P_,H_,0),(2*P_,0,0),(0,3.6-H_,0),PDR,(0,0,.65,.9),(0,0,-1));[caixa(a,b,TAB) for a,b in(((-P_-.13,0,-.07),(-P_,H_+.12,.16)),((P_,0,-.07),(P_+.13,H_+.12,.16)),((-P_-.13,H_,-.07),(P_+.13,H_+.13,.16)))]
    quad((-X,0,-3.),(2*X,0,0),(0,0,3.),PRE[2],(0,0,3,1.5),(0,1,0));quad((-1.,0,0),(2.,0,0),(0,0,3.2),TAB,(0,0,1,2),(0,1,0))
    for s in(-1,1): quad((s*1.,0,0),(0,0,3.2),(0,2.8,0),PPR,(0,0,2.4,2.),(-s,0,0));caixa((s*1.-.02,.9,.1),(s*1.+.02,.97,3.2),MAD)
    quad((-1.,0,3.2),(2.,0,0),(0,2.8,0),PPR,(0,0,1.4,2.),(0,0,-1));quad((-1.,2.8,0),(2.,0,0),(0,0,3.2),MAD,n=(0,-1,0));moldura((-.75,1.35,3.18),(.5,0,0),RETR[2]);moldura((.25,1.35,3.18),(.5,0,0),RETR[0])
    for s in(-1,1): caixa((s*.98-.05,2.02,-.20),(s*.98+.05,2.06,0),FER);poe(roda(lat([(0,.07),(.18,.09),(.20,.02)],8),0,1.,(s*.98,1.80,-.16)),HAL);poe(roda(lat([(.18,.12),(.25,.03),(.27,.0)],8),0,1.,(s*.98,1.80,-.16)),FER)
    for x in(-2.4,-1.8,1.8,2.4): poe(*tubo3([(x,.35,-.3),(x+.03,.9,-.32),(x,1.5,-.25)],[.02,.012,.004],MAD,7));poe(roda(lat([(0,.13),(.3,.18),(.32,.15)],16),0,1.,(x,0,-.3)),PRE[0])
entrada();guarda('porta')
def folha(q,lado=-1):
    """porta vermelha com aldrava; q graus de abertura (para dentro)"""
    v=np.concatenate([caixa((0,0,-.03),(1.02,2.13,.03),PTA,so=True)]+[caixa((a,b,-.045),(a+.36,c,.045),PTA,so=True) for a in(.10,.56) for b,c in((.18,.95),(1.10,1.95))]);l=np.concatenate([roda(ESF,0,.035,(.93,1.02,-.08)),roda(lat([(-.012,.05),(.012,.05),(.012,.03),(-.012,.03)],18),0,1.,(.51,1.45,-.06),pit=90)]);return [(roda(v,q,1.,(-.51,0,.05)),PTA),(roda(l,q,1.,(-.51,0,.05)),LAT)]
_TR=None
def bracop(p,di,cima,ombro,lado=1,fecha=.3,abre=.3,pol=.4,cot=(0,-.10,0),esc=1.25,b=False):
    """braço peludo da família"""
    t={PALI:PEB if b else PEL,PUN:ROS if not b else PEB,MAN:VES if not b else PEB};R=[(v,t.get(m,m)) for v,m in bracov(p,di,cima,ombro,lado,fecha,abre,pol,cot,esc) if not(b and m==PUN)]
    if b: di=np.array(di,float);di/=np.linalg.norm(di);R.append((roda(ESF,0,.060*esc,np.array(p,float)-di*.045*esc),PEB))
    return R
