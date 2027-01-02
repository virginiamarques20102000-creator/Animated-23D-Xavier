"""lugar34.py — cova e cemitério, cidade de noite, quarto da Dona Sônia; e os braços/asas do vampiro em primeira pessoa"""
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
cemiterio();guarda('cemit')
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
cidade();guarda('cidade')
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
quarto();guarda('quarto')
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
