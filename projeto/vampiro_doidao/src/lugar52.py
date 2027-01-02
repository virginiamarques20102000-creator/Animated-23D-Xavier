import os
"""lugar49.py — o prédio e a piscina no amanhecer, o corredor e o apartamento dela (metros, y para cima; frente = -z)"""
from molda import *
import random,skia as _sk
from corpo32 import *
from corpo32 import curva as _curva
def tx_poca():
    """poças: mapa de aspereza (liso onde tem água) e relevo do asfalto"""
    a,b=B+'k52/t/poca_r.png',B+'k52/t/poca_n.png'
    if not os.path.exists(a):
        r=np.random.default_rng(4);n=1024;f=lambda k:cv2.resize(np.pad(r.random((k,k)).astype(np.float32),((0,1),(0,1)),'wrap'),(n,n),interpolation=cv2.INTER_CUBIC);m=.5*f(5)+.3*f(11)+.2*f(26);w=np.clip((m-.47)/.10,0,1);g=f(400)*.5+f(200)*.5;ru=.07+w*(.30+.22*g);cv2.imwrite(a,np.repeat((ru*255).clip(0,255).astype(np.uint8)[...,None],3,2))
        h=g*w*5.+f(60)*.5;gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);N=np.dstack([np.ones_like(h),.5*gy,-.5*gx]);N/=np.linalg.norm(N,axis=2,keepdims=True);cv2.imwrite(b,((N*.5+.5)*255).astype(np.uint8))
    return 'k52/t/poca_n.png','k52/t/poca_r.png'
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
# ================= MATERIAIS DE CINEMA (texturas escaneadas + desenhadas)
T_='k52/t/'
CORT=mat('cort49','ph/tx/velour_velvet_d.jpg','ph/tx/velour_velvet_n.jpg',c=(.46,.014,.030),ru=.42,re=.5,tipo=3,nf=.9);PAZ=mat('dam',T_+'dam_d.png',T_+'dam_n.png',T_+'dam_r.png',c=(.17,.40,.36),ru=1.,re=1.1,nf=1.2);PAZR=mat('damr',T_+'dam_d.png',T_+'dam_n.png',T_+'dam_r.png',c=(.50,.115,.115),ru=1.,re=1.1,nf=1.2);PAP=PAZ
LAM=ph('lamb','dark_paneled_wood',c=(2.6,2.3,2.1),ru=.62,re=1.3,nf=1.5);MAD=ph('mad49','rosewood_veneer1',c=(.62,.44,.36),ru=.42,re=1.2,nf=.8);TAP=mat('tap49',T_+'tap_d.jpg','ph/tx/dirty_carpet_n.jpg',c=(1.25,1.2,1.2),ru=.95,re=.12,nf=.8,tipo=3)
LIN=ph('linho','rough_linen',c=(3.0,1.72,.98),ru=.9,re=.2,nf=1.,tipo=3);LIN=mat('linho2',None,'ph/tx/rough_linen_n.jpg',c=(.66,.62,.56),ru=.9,re=.2,nf=1.,tipo=3);RENDA=mat('renda',None,'ph/tx/floral_jacquard_n.jpg',c=(.52,.36,.14),ru=.35,me=.7,re=1.)
CHA=ph('chao49','herringbone_parquet',c=(.72,.50,.40),ru=.34,re=2.2,nf=.7);GES=mat('ges49',None,'ph/tx/white_plaster_rough_01_n.jpg',c=(.50,.44,.38),ru=.7,re=.3,nf=.8);CAPN=mat('capn','ph/tx/velour_velvet_d.jpg','ph/tx/velour_velvet_n.jpg',c=(.050,.040,.070),ru=.5,re=.5,tipo=3);MAR=ph('marm','marble_01',c=(.95,.92,.90),ru=.40,re=1.3,nf=.5);MARP=mat('marmp','ph/tx/dark_rock_d.jpg','ph/tx/leather_white_n.jpg',c=(.42,.42,.46),ru=.10,re=2.2,nf=.05)
TIJ=ph('tij49','brick_wall_006',c=(.40,.32,.30),ru=.9,re=.3,nf=1.5);BRASA=mat('brasa',None,'ph/tx/dark_rock_n.jpg',c=(1.,.20,.03),em=2.6);LENHA=ph('lenha','dark_wood',c=(.40,.26,.18),ru=.9,nf=1.6)
LUZ_=mat('luz49',c=(1.,.66,.34),em=4.2,tipo=2);CHAMA=mat('chama49',c=(1.,.56,.17),em=11.,tipo=2)
CON=ph('conc49','concrete_wall_008',c=(.66,.60,.58),ru=.9,re=.4,nf=1.6);CON2=ph('conc249','concrete_wall_008',c=(.52,.52,.58),ru=.8,re=.4,nf=1.2);AZJ=ph('azj','rectangular_facade_tiles_02',c=(.95,.66,.56),ru=.8,re=.9,nf=1.6);DEC=ph('deck52','plank_flooring_04',c=(1.1,.85,.68),ru=.5,re=1.,nf=1.3);JAZ=mat('jaz49',None,'ph/tx/leather_white_n.jpg',c=(.030,.045,.065),ru=.05,re=3.2,me=.30,nf=.03)
JAN=mat('jan49',T_+'jan_d.jpg',c=(1.,.92,.82),em=2.3,tipo=2);CID=[mat(f'cid{i}',T_+f'cid{i}_d.png',None,T_+f'cid{i}_r.png',c=(1.25,1.2,1.25),ru=1.,re=.9,em=2.6,tipo=10) for i in range(4)];AGU=mat('agua49',T_+'cau_d.jpg',c=(.30,.70,.80),ru=.04,re=3.4,em=.34);ESPU=mat('espuma',None,'ph/tx/white_plaster_rough_01_n.jpg',c=(.62,.80,.86),ru=.12,re=2.2,me=.25,nf=1.2,em=.10)
FERP=mat('ferp','ph/tx/metal_plate_02_d.jpg','ph/tx/metal_plate_02_n.jpg',c=(.10,.10,.12),ru=.4,re=1.,me=.4);VERM=mat('verm',c=(1.,.06,.03),em=8.,tipo=2);GRA=ph('gra','granite_tile',c=(1.5,1.4,1.45),ru=.5,re=1.2);COU=ph('cour','brown_leather',c=(2.2,.55,.45),ru=.6,re=.8);ESTO=mat('esto',None,'ph/tx/rough_linen_n.jpg',c=(.86,.80,.72),ru=.9,tipo=3)
MIO=ph('miolo','white_plaster_rough_01',c=(1.05,.74,.36),ru=.55,re=.5,nf=1.6);FOLV=ph('folv','leafy_grass',c=(.34,.62,.28),ru=.8,nf=2.);FAR=mat('farol',c=(1.,.92,.75),em=7.,tipo=2);LUZF=mat('luzf',c=(.12,.10,.07),ru=.4,em=.5,re=1.);BULB=mat('bulbo',c=(1.,.72,.40),em=3.4,tipo=2);CHAMAS=[]   # chamas de vela: ganham movimento a cada quadro
def malha(P,uv,m,flip=False,so=False):
    """grade de pontos -> malha com normais suaves"""
    du=np.gradient(P,axis=1);dv=np.gradient(P,axis=0);n=np.cross(du,dv);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;n=-n if flip else n;G=np.concatenate([P,n,uv],-1);a,b,c,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];v=np.stack([np.stack([a,b,c],2),np.stack([a,c,d],2)],2).reshape(-1,3,8).astype(np.float32)
    if so: return v
    poe(v,m)
def cortinao(g,xf,xd,T,y0=.02,y1=3.0,z=None,n=9,s=0.):
    """metade da cortina de veludo com pregas fundas; xf preso, xd solto"""
    z=ZJ-.20 if z is None else z;nu,nv_=n*18+1,34;u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv_));l=abs(xd-xf);cp=min(1.,1.64/max(l,.2));A=.050+.028*(cp-1);A=min(A,.105);k=1-v
    f=2*np.pi*n*u+.7*np.sin(u*9+s)+.35*np.sin(k*2.2+u*14+s+T*.5)*k;am=A*(.55+.45*np.minimum(1,k*3))*(1+.25*np.sin(u*23+s*3));X=xf+(xd-xf)*u+.018*np.sin(2*f)*(.4+k)+.012*np.sin(T*.8+u*5)*k;Z=z-am*np.sin(f)-.022*np.sin(f*2+1.+k*1.5)*k+.012*np.sin(T*1.1+u*7+k*2)*k*k;Y=y0+(y1-y0)*v+.012*np.sin(f)*(v<.02);P=np.stack([X,Y,Z],-1)
    q=malha(P,np.stack([u*1.7*1.7,-v*3.0*1.0],-1),None,so=True);sg=np.sign((q[...,5]).mean());q[...,3:6]*=(-1 if sg>0 else 1);return q
def bando(xs,y,z,m,f0=.16,f1=.36):
    """bandô drapeado: gomos em meia-lua com franja dourada"""
    for i,(a,b) in enumerate(zip(xs,xs[1:])):
        u,v=np.meshgrid(np.linspace(0,1,40),np.linspace(0,1,40));q=4*u*(1-u);X=a+(b-a)*u;Y=y-v*(f0*.55+f1*q**.8);Z=z-.045-.05*q-.024*np.sin(v*np.pi*2*5.2+q*1.2)*(.35+q)*np.minimum(1,v*4);P=np.stack([X,Y,Z],-1);w=malha(P,np.stack([u*1.2,v*.8],-1),None,so=True);w[...,3:6]*=(-1 if w[...,5].mean()>0 else 1);poe(w,m);B_=P[-1]
        poe(*tubo3(B_,.012,DOU,7))
        for k in range(0,40): e=B_[k];poe(*tubo3([e,e+np.array([0,-.055,0])],.0045,DOU,4))
    for x in xs:   # borla
        poe(roda(lat([(0,.0),(-.03,.028),(-.05,.022),(-.07,.034),(-.20,.040),(-.205,0)][::-1],14),0,1.,(x,y-.10,z-.06)),DOU)
def toalha(c,lx,lz,y,h,m,r=.10,n=300,s=0.):
    """toalha de linho: tampo com vinco e saia com pregas que nascem na quina da mesa"""
    a=np.linspace(0,2*np.pi,n+1);co,si=np.cos(a),np.sin(a);e=.16;bx=np.sign(co)*np.abs(co)**e*(lx/2);bz=np.sign(si)*np.abs(si)**e*(lz/2);L_=np.concatenate([[0],np.cumsum(np.hypot(np.diff(bx),np.diff(bz)))]);t=L_/L_[-1]
    q=np.interp(np.linspace(0,1,n+1),t,np.arange(n+1));bx=np.interp(q,np.arange(n+1),bx);bz=np.interp(q,np.arange(n+1),bz);tx,tz=np.gradient(bx),np.gradient(bz);w=np.hypot(tx,tz)+1e-9;nx,nz=tz/w,-tx/w;sg=1 if (nx*bx+nz*bz).mean()>0 else -1;nx*=sg;nz*=sg
    th=np.linspace(0,2*np.pi,n+1);dob=.5+.5*np.sin(th*17+1.3*np.sin(th*3+s)+s);dob=.65*dob+.35*(.5+.5*np.sin(th*31+2*np.sin(th*2)));V_=np.linspace(0,1,22);P=[];
    for v in V_: o=.004+.012*min(1,v*10)+(.012+.125*dob)*v**.9;P.append(np.stack([c[0]+bx+nx*o,np.full(n+1,y-(h*v if v>.05 else h*v*.7))+.018*np.sin(th*17+s)*v*v,c[1]+bz+nz*o],-1))
    P=np.array(P);u=np.tile(np.linspace(0,1,n+1)*L_[-1]*2.2,(22,1));w=malha(P,np.stack([u,np.repeat(V_[:,None]*h*2.2,n+1,1)],-1),None,so=True);C_=np.array([c[0],0,c[1]]);d=((w[...,:3]-C_)*[1,0,1]*w[...,3:6]).sum(-1).mean();w[...,3:6]*=1 if d>0 else -1;poe(w,m)
    k=np.linspace(0,1,14);T2=np.stack([np.stack([c[0]+bx*q_,np.full(n+1,y+.0018*np.sin(bx*q_*9+bz*q_*5)),c[1]+bz*q_],-1) for q_ in k]);w=malha(T2,T2[...,[0,2]]*2.2,None,so=True);w[...,3:6]*=np.where(w[...,4:5]<0,-1,1);poe(w,m)
    poe(*tubo3(P[-1]+[0,.006,0],.0045,RENDA,5))
def chama(p,e=1.): CHAMAS.append((p,e))
def vela(p,h=.16,e=1.): poe(roda(lat([(0,.014),(h*.7,.0125),(h,.0118),(h+.002,.009),(h-.002,.004),(h-.002,0)],14),0,1.,p),CER);poe(*tubo3([(p[0],p[1]+h-.002,p[2]),(p[0]+.001,p[1]+h+.009,p[2])],.0012,FER,4));chama((p[0],p[1]+h+.006,p[2]),e)
_CH=lat([(0,.001),(.010,.0085),(.022,.0085),(.040,.0048),(.060,.0003)],10)
def chamas_(T,nome,l=1.):
    """todas as chamas do cenário, cada uma dançando no seu tempo"""
    R=[]
    for i,(p,e) in enumerate(CH_SET.get(nome,())):
        v=_CH.copy();h=v[...,1]/.06;q=1+.16*math.sin(T*11+i*2.1)+.10*math.sin(T*23+i);v[...,1]*=q;v[...,0]+=h**2*(.0065*math.sin(T*5.3+i*1.7)+.003*math.sin(T*17+i));v[...,2]+=h**2*.005*math.sin(T*6.1+i*2.9);v[...,:3]=v[...,:3]*e+np.array(p);R.append(v)
    return [(np.concatenate(R),CHAMA)] if R else []
CH_SET={}
def fecha(nome): CH_SET[nome]=list(CHAMAS);CHAMAS.clear();guarda(nome)
def arandela(c,n,U,e=1.):
    """arandela dourada com dois braços e velas; c na parede, n para fora"""
    c,n,U=[np.array(q,float) for q in(c,n,U)];V=np.array([0,1.,0]);poe(roda(ESF,0,(.055*e if abs(n[0])<.5 else .018,.12*e,.018 if abs(n[0])<.5 else .055*e),c+n*.015),DOU);poe(roda(ESF,0,.022*e,c+n*.04+V*.10*e),DOU);poe(roda(ESF,0,.026*e,c+n*.04-V*.11*e),DOU)
    for s in(-1,1):
        Q=suave([c+n*.03-V*.02,c+n*.10+U*s*.05-V*.09,c+n*.13+U*s*.11-V*.03,c+n*.12+U*s*.12+V*.05],12);poe(*tubo3(Q,.0085*e,DOU,8));q=Q[-1];poe(roda(lat([(0,.008),(.008,.030),(.014,.034),(.018,.012)],14),0,1.,q),DOU);vela((q[0],q[1]+.016,q[2]),.085,1.05)
def quadro_(nome,c,n,e):
    """quadro escaneado na parede; o modelo tem as costas em z=0 e a frente em -z"""
    yaw={(0,0,-1):0,(0,0,1):180,(1,0,0):90,(-1,0,0):-90}[tuple(int(round(q)) for q in n)];obj(nome,tuple(np.array(c,float)+np.array(n,float)*.004),yaw=_yaw(n),esc=e,**({}))
def _yaw(n):
    for y in(0,90,180,-90):
        v=roda(np.array([[0,0,0,0,0,-1.,0,0]],np.float32),y)[0,3:6]
        if np.dot(v,n)>.9: return y
def painel(a,b,y0,y1,x,n,m):
    """filete em relevo formando painel na parede (parede em x= ou z= constante)"""
    n=np.array(n,float);f=lambda t,y:np.array([x,y,t]) if abs(n[0])>.5 else np.array([t,y,x])
    Q=[f(a,y0),f(b,y0),f(b,y1),f(a,y1)]
    for p,q in zip(Q,Q[1:]+Q[:1]): poe(*tubo3([p+n*.010,q+n*.010],.013,m,8))
def roupeiro_capa(p):
    poe(roda(lat([(0,.22),(.03,.20),(.05,.03),(1.85,.022),(1.9,.05),(1.95,0)],18),0,1.,p),MAD)
    for k in range(4): b=k*1.57+.5;poe(*tubo3(suave([(p[0],1.72,p[2]),(p[0]+.14*math.cos(b),1.76,p[2]+.14*math.sin(b)),(p[0]+.18*math.cos(b),1.86,p[2]+.18*math.sin(b))],8),.014,DOU,7))
    u,v=np.meshgrid(np.linspace(0,1,90),np.linspace(0,1,30));k=1-v;w=(.12+.22*k**.7);f=u*2*np.pi*6;X=p[0]+.05+(u-.5)*2*w+.012*np.sin(2*f)*k;Z=p[2]-.16-.055*np.cos((u-.5)*3)-.035*np.sin(f)*(.3+k);P=np.stack([X,.35+1.42*v,Z],-1);q=malha(P,np.stack([u*1.4,v*2],-1),None,so=True);q[...,3:6]*=-1 if q[...,5].mean()>0 else 1;poe(q,CAPN)
# ================= AUDITÓRIO ANOS 90: três portas, relógio, TVs de tubo, plateia e teto que abre
T2='k52/t2/';ZP=3.0;PX=(-1.75,0.,1.75);LPO,HPO=1.06,2.25
FUN=mat('fundop',T2+'fundo.jpg','ph/tx/white_plaster_rough_01_n.jpg',c=(1.,1.,1.),ru=.55,re=.6,nf=.4);POR=[mat(f'porta{i}',T2+f'porta{i}.jpg','ph/tx/leather_white_n.jpg',c=(1.05,1.05,1.05),ru=.30,re=1.,nf=.25) for i in(1,2,3)];PIS=mat('piso51',T2+'piso.jpg',None,T2+'piso_r.png',c=(.9,.9,.9),ru=.55,re=2.4)
DO5=mat('ouro51','ph/tx/metal_plate_02_d.jpg','ph/tx/metal_plate_02_n.jpg',c=(2.4,1.45,.42),ru=.30,me=.9,re=1.5,nf=.5);PLA=mat('plast51',None,'ph/tx/leather_white_n.jpg',c=(.055,.05,.062),ru=.45,re=.8,nf=.6);MDT=ph('mdtv','rosewood_veneer1',c=(.55,.36,.26),ru=.4,re=1.,nf=.6);VTV=mat('vtv',c=(.02,.03,.035),ru=.06,re=2.2);FOT=mat('fogotx',T2+'fogos.jpg','ph/tx/rough_linen_n.jpg',c=(.95,.95,.95),ru=.6,re=.5,nf=.4);PAPEL=mat('papelf',c=(.75,.08,.06),ru=.6,re=.4);PAPEL2=mat('papelf2',c=(.10,.25,.75),ru=.6,re=.4);PONT=mat('pontf',c=(.95,.75,.10),ru=.5,re=.5)
ALHO5=mat('alho51',T2+'alho.jpg','ph/tx/leather_white_n.jpg',c=(1.,.97,.92),ru=.48,re=.7,nf=.4);LED=mat('led',c=(1.,.10,.03),em=7.,tipo=2);LEDA=mat('leda',c=(.10,.010,.006),em=.8,tipo=2);LT=[mat('lt0',c=(1.,.72,.30),em=6.,tipo=2),mat('lt1',c=(1.,.72,.30),em=1.1,tipo=2)];NEP=mat('nep',c=(1.,.10,.62),em=5.,tipo=2);NEA=mat('nea',c=(.08,.75,1.),em=5.,tipo=2)
TETO=ph('teto51','metal_plate',c=(.30,.28,.34),ru=.6,re=.7,nf=1.2) if 0 else mat('teto51','ph/tx/metal_plate_02_d.jpg','ph/tx/metal_plate_02_n.jpg',c=(.42,.40,.48),ru=.6,re=.6,me=.3,nf=1.);PLAT=mat('plateia',c=(.012,.010,.020),ru=.9,re=.2);AZU=mat('azul51','ph/tx/rectangular_facade_tiles_02_d.jpg','ph/tx/rectangular_facade_tiles_02_n.jpg',c=(.35,.95,1.15),ru=.35,re=1.2,nf=.8);PRE5=mat('pre51',None,'ph/tx/concrete_wall_008_n.jpg',c=(.045,.040,.055),ru=.9,nf=1.);PAT=mat('patinho',c=(1.,.62,.03),ru=.35,re=.8);BICO=mat('bico',c=(1.,.24,.02),ru=.4,re=.6);LAT=mat('latao',c=(.95,.62,.22),ru=.22,me=1.,re=1.4)
def tvtubo(c,e=1.):
    """televisão de tubo: caixa de madeira, tela curva, botões e antena"""
    c=np.array(c,float);b=lambda a,q,m:poe(caixa(c+np.array(a)*e,c+np.array(q)*e,m,1.,so=True),m);b((-.42,0,-.02),(.42,.66,.40),MDT);b((-.37,.06,-.045),(.20,.60,-.018),PLA);b((.23,.06,-.040),(.38,.60,-.018),PLA)
    u,v=np.meshgrid(np.linspace(-1,1,17),np.linspace(-1,1,13));q=np.stack([c[0]+(-.085+u*.255*(1-.03*v*v))*e,c[1]+(.33+v*.235*(1-.03*u*u))*e,c[2]+(-.052-.045*(1-(u*u+v*v)*.5))*e],-1);w=malha(q,np.stack([u,v],-1),None,so=True);w[...,3:6]*=-1 if w[...,5].mean()>0 else 1;poe(w,VTV)
    for y in(.50,.38): poe(roda(lat([(0,.032),(.030,.028),(.032,0)],14),0,e,tuple(c+np.array([.305,y,-.04])*e),pit=-90),DO5)
    for i in range(5): b((.26,.12+i*.03,-.046),(.35,.13+i*.03,-.040),PRE5)
    for s in(-1,1): poe(*tubo3([c+np.array([0,.66,.2])*e,c+np.array([s*.30,1.10,.22])*e],.006*e,DO5,6))
    b((-.10,.655,.12),(.10,.70,.28),PLA);return c
def dente_(n=9,m=7):
    """um dente de alho"""
    t=np.linspace(0,1,m);r=.5*np.sin(np.pi*np.clip(t,.0,1)**.75)**.8;r[-1]=.0;P=[(y,max(q,0)) for y,q in zip(t-.45,r)];a=np.linspace(0,2*np.pi,n+1);Y,A=np.meshgrid(t-.45,a,indexing='ij');Rr=r[:,None]*(1+.12*np.cos(A*3));Q=np.stack([Rr*np.cos(A)*.85+.10*(Y+.45)**2,Y,Rr*np.sin(A)*.70],-1);w=malha(Q,np.stack([A/6.283,t[:,None]*np.ones_like(A)],-1),None,so=True);d=(w[...,:3]*w[...,3:6]).sum(-1).mean();w[...,3:6]*=1 if d>0 else -1;return w
DEN=dente_()
ALHC=mat('alhc',None,'ph/tx/rock_boulder_cracked_n.jpg',c=(.62,.56,.48),ru=.7,nf=1.5)
def cabeca_alho(e=.05):
    """cabeça inteira: gomos em volta e talo"""
    n,m=16,9;t=np.linspace(0,1,m);r=np.interp(t,[0,.06,.25,.5,.72,.86,1],[.18,.7,1.,.93,.45,.16,.13]);y=np.interp(t,[0,.06,.25,.5,.72,.86,1],[-.62,-.6,-.35,.05,.42,.72,1.15]);a=np.linspace(0,2*np.pi,n+1);T_,A=np.meshgrid(t,a,indexing='ij');g=1-.16*np.abs(np.sin(A*4))**.5*np.sin(np.pi*T_)*0-.13*(1-np.abs(np.sin(A*4))**.6)*np.sin(np.pi*np.clip(T_*1.15,0,1));Q=np.stack([r[:,None]*g*np.cos(A),y[:,None]*np.ones_like(A),r[:,None]*g*np.sin(A)],-1)*e;w=malha(Q,np.stack([A/6.283*1.,1-T_],-1),None,so=True);d=(w[...,:3]*w[...,3:6]).sum(-1).mean();w[...,3:6]*=1 if d>0 else -1;return w
CAB=cabeca_alho()

def cx(a,b,m,e=1.): poe(caixa(a,b,m,e,so=True),m)
TI=[ph(f'tij51{i}','brick_wall_006',ru=.8) if 0 else mat(f'tij5{i}',T2+f'tij{i}.jpg','ph/tx/white_plaster_rough_01_n.jpg',c=(1.15,1.15,1.15),ru=.7,re=.6,nf=.6) for i in(1,2,3)];CONE=[mat(f'cone5{i}',T2+f'cone{i}.jpg',c=(1.1,1.1,1.1),ru=.5,re=.8) for i in(1,2,3)];COG=[mat(f'cog5{i}',T2+f'cog{i}.jpg',c=(1.15,1.15,1.15),ru=.35,re=1.1,em=.10) for i in(1,2,3)]
CABO5=mat('cabo5',None,'ph/tx/white_plaster_rough_01_n.jpg',c=(.88,.80,.70),ru=.8,nf=.6);LUA1=mat('lua51',T2+'lua1.jpg',c=(1.,1.,1.),em=1.15,tipo=2);LUA2=mat('lua52',T2+'lua2.jpg',c=(1.,1.,1.),em=1.15,tipo=2);PAPB=mat('papb',T2+'papel.jpg','ph/tx/rough_linen_n.jpg',c=(1.,.97,.90),ru=.8,nf=.5);CINZ=mat('cinz','ph/tx/dark_rock_d.jpg','ph/tx/dark_rock_n.jpg',c=(1.5,1.45,1.4),ru=.95,nf=2.);BRB=mat('brb','ph/tx/dark_rock_d.jpg','ph/tx/dark_rock_n.jpg',c=(1.,.22,.03),em=5.)
TVM=[mat('tvm0',T2+'tv0.jpg',c=(.75,.9,1.1),em=1.6,tipo=2),mat('tvm1',T2+'tv1.jpg',c=(1.,1.,1.),em=1.5,tipo=2)];K7=mat('k751',T2+'k7.jpg',c=(1.1,1.1,1.1),ru=.4,re=.8);K7P=mat('k7p',c=(.03,.026,.036),ru=.4,re=.8);GRM=ph('grm51','leafy_grass',c=(.42,.95,.34),ru=.85,nf=2.);TERR=ph('ter51','dark_rock',c=(1.5,.90,.80),ru=.9,nf=2.,em=.05);CERC=ph('cer51','dark_wood',c=(1.05,1.0,.80),ru=.8,re=.4,nf=1.4);PARQ=ph('parq51','yellow_plaster',c=(.75,.62,.56),ru=.9,nf=1.2)
JANQ=mat('janq',c=(1.,.62,.24),em=2.2,tipo=2);COL5=[mat(f'col5{i}',c=q,ru=.3,re=.9) for i,q in enumerate(((.95,.08,.10),(.06,.40,.95),(1.,.68,.04),(.12,.80,.30),(.75,.12,.85)))]
def disco3(r,m,n=64,y=0.,esc=1.,c=(0,0,0)):
    a=np.linspace(0,2*np.pi,n+1);t=np.array([[(0,0)]*n,[(r*math.cos(q),r*math.sin(q)) for q in a[:-1]],[(r*math.cos(q),r*math.sin(q)) for q in a[1:]]]).transpose(1,0,2);v=np.zeros((n,3,8),np.float32);v[...,0]=t[...,0]+c[0];v[...,2]=t[...,1]+c[2];v[...,1]=y+c[1];v[...,4]=1;v[...,6]=t[...,0]*esc;v[...,7]=t[...,1]*esc;return v
def face3(r,n=60):
    """disco de pé, voltado para -z, com a pintura inteira"""
    v=disco3(r,None,n);w=v.copy();w[...,1]=v[...,2];w[...,2]=0;w[...,3:6]=(0,0,-1);w[...,6]=.5-w[...,0]/(2*r)*-1;w[...,7]=.5-w[...,1]/(2*r);return w
def rev(P,n,uk=1.,vk=1.):
    """revolução com uv: P=(y,r)"""
    P=np.array(P,float);a=np.linspace(0,2*np.pi,n+1);Y,A=np.meshgrid(P[:,0],a,indexing='ij');r=P[:,1][:,None];V_=np.linspace(0,1,len(P))[:,None]*np.ones_like(A);w=malha(np.stack([r*np.cos(A),Y,r*np.sin(A)],-1),np.stack([A/6.2832*uk,V_*vk],-1),None,so=True);d=(w[...,[0,2]]*w[...,[3,5]]).sum(-1).mean();w[...,3:6]*=1 if d>0 else -1;return w
def cogumelo(p,e,m,rol=0.):
    k=np.linspace(0,1,14);poe(roda(rev([(0,.30),(.12,.22),(.5,.17),(.95,.20),(1.05,.16)],16),0,e,p,0,rol),CABO5);t=np.linspace(0,np.pi/2,14);poe(roda(rev([(.86+.62*math.sin(q),.98*math.cos(q)+.0) for q in t],36),0,e,p,0,rol),m);w=rev([(.92,.16),(.80,.60),(.80,.90),(.87,.98)],36);w[...,3:6]*=np.where(w[...,4:5]>0,-1,1);poe(roda(w,0,e,p,0,rol),CABO5)
def fita(e=1.): return [(caixa((-.55*e,-.345*e,-.06*e),(.55*e,.345*e,.06*e),K7P,1.,so=True),K7P),(quad((-.54*e,-.335*e,-.062*e),(1.08*e,0,0),(0,.67*e,0),K7,(0,1,1,0),(0,0,-1),so=True),K7)]
def piao(e=1.): return [(rev([(-.5,.0),(-.42,.02),(-.30,.05),(0,.36),(.14,.42),(.26,.36),(.32,.08),(.55,.05),(.56,0)],30)*np.float32([e,e,e,1,1,1,1,1]),CONE[2])]
def torre5(i):
    """torre com o vão da porta, janelinha acesa, ameias e telhado torto em espiral"""
    p=PX[i];m=TI[i];a,b=p-.86,p+.86;H=(3.55,3.55,3.55)[i];z0,z1=ZP,ZP+3.4;U=.55
    def pd(x0,x1,y0,y1): poe(quad((x0,y0,z0),(x1-x0,0,0),(0,y1-y0,0),m,(x0*U,y0*U,x1*U,y1*U),(0,0,-1),so=True),m)
    vx0,vx1=p-LPO/2-.03,p+LPO/2+.03;pd(a,vx0,0,H);pd(vx1,b,0,H);pd(vx0,vx1,HPO+.03,H)
    for x,n in((a,-1),(b,1)): poe(quad((x,0,z0),(0,0,z1-z0),(0,H,0),m,(0,0,(z1-z0)*U,H*U),(n,0,0),so=True),m)
    poe(quad((a,H,z0),(b-a,0,0),(0,0,z1-z0),m,(0,0,1,2),(0,1,0),so=True),m)
    for k in range(5): x=a+.02+k*.37;cx((x,H,z0-.06),(x+.22,H+.24,z0+.16),m,.5)
    cx((a-.04,H-.10,z0-.08),(b+.04,H,z0+.05),DO5,.5)
    R=[(0,1.02),(.10,1.12),(.14,.98)]+[(.14+2.5*q,.98*(1-q)**.9) for q in np.linspace(.05,1,12)];w=roda(rev(R,28,1.,2.4),0,(1,(1.0,1.35,.9)[i],1),(0,0,0));k=np.clip(w[...,1]/2.6,0,1.4);w[...,0]+=(.34,-.25,-.42)[i]*k**2;w[...,2]+=.1*np.sin(k*4);w[...,:3]+=np.float32([p,H+.95,z0+1.5]);poe(roda(rev([(0,.80),(1.0,.80)],24,3,1),0,1.,(p,H,z0+1.5)),m);poe(w,CONE[i])
    q=w.reshape(-1,8);q=q[q[:,1].argmax()];poe(roda(ESF,0,.10,(q[0],q[1],q[2])),LT[0]);poe(roda(ESF,0,(.20,.26,.03),(p,H+.52,z0+.70)),JANQ)
    for x in(p-LPO/2-.10,p+LPO/2+.10): cx((x-.09,0,ZP-.16),(x+.09,HPO+.22,ZP+.06),DO5,.5)
    cx((p-LPO/2-.19,HPO+.04,ZP-.17),(p+LPO/2+.19,HPO+.26,ZP+.06),DO5,.5);k=0
    for x in(p-LPO/2-.10,p+LPO/2+.10):
        for y in np.arange(.14,HPO+.05,.19): poe(roda(ESF,0,.026,(x,y,ZP-.175)),LT[k%2]);k+=1
    for x in np.linspace(p-LPO/2,p+LPO/2,7): poe(roda(ESF,0,.026,(x,HPO+.15,ZP-.185)),LT[k%2]);k+=1
def mundo5():
    poe(disco3(6.6,PIS,72,0.,1/2.56,(0,0,-.6)),PIS)
    t=np.linspace(0,2*np.pi,90);n_=np.random.default_rng(8);w=[]
    P=np.stack([6.65*np.cos(t),-.10+.05*np.sin(t*17),-.6+6.65*np.sin(t)],1);poe(*tubo3(P,.26,GRM,10,1.,2.))
    q=rev([(-7.5,.2),(-5.,1.8),(-3.,3.6),(-1.4,5.6),(-.35,6.6),(-.1,6.7)],40,6,3);g=1+.12*np.sin(np.arctan2(q[...,2],q[...,0])*7)+.07*np.sin(q[...,1]*5+np.arctan2(q[...,2],q[...,0])*13);q[...,0]*=g;q[...,2]*=g;q[...,2]-=.6;poe(q,TERR)
    for i in range(3): torre5(i)
    a,b=PX[0]-.80,PX[0]+.80   # sala escura da porta 1
    poe(quad((a,0,ZP+3.2),(b-a,0,0),(0,2.6,0),PRE5,(0,0,1,1),(0,0,-1),so=True),PRE5)
    for x,n in((a,1),(b,-1)): poe(quad((x,0,ZP+.07),(0,0,3.13),(0,2.6,0),PRE5,(0,0,1,1),(n,0,0),so=True),PRE5)
    poe(quad((a,2.6,ZP+.07),(b-a,0,0),(0,0,3.13),PRE5,(0,0,1,1),(0,-1,0),so=True),PRE5);rr=random.Random(4)
    for (x,y,z,e) in((-.46,0,1.75,.60),(.14,0,1.95,.62),(.58,0,1.7,.42),(-.48,.60,1.85,.52),(.05,.62,2.0,.56),(.54,.42,1.8,.42),(-.46,1.12,1.9,.46),(.08,1.18,2.05,.5),(-.56,0,1.05,.38),(.58,0,1.0,.36),(-.56,.38,1.1,.32)):
        poe(roda(caixa((-e/2,0,-e/2),(e/2,e,e/2),FOT,e,so=True),rr.uniform(-9,9),1.,(PX[0]+x,y,ZP+z)),FOT)
        for i in range(4):
            p=(PX[0]+x+rr.uniform(-.33,.33)*e,y+e*.86,ZP+z+rr.uniform(-.33,.33)*e);m=PAPEL if i%2 else PAPEL2;poe(roda(rev([(0,.030),(.26,.030)],12),0,1.,p,pit=rr.uniform(-9,9),rol=rr.uniform(-12,12)),m);poe(roda(rev([(.25,.046),(.36,.001)],12),0,1.,p),PONT)
    a,b=PX[1]-.62,PX[1]+.62;poe(quad((a,0,ZP+2.),(b-a,0,0),(0,2.6,0),AZU,(0,0,1.2,2.4),(0,0,-1),so=True),AZU)
    for x,n in((a,1),(b,-1)): poe(quad((x,0,ZP+.07),(0,0,1.93),(0,2.6,0),AZU,(0,0,1.9,2.4),(n,0,0),so=True),AZU)
    a,b=PX[2]-.75,PX[2]+.75;poe(quad((a,0,ZP+1.8),(b-a,0,0),(0,2.6,0),DO5,(0,0,1.2,2.4),(0,0,-1),so=True),DO5)
    for x,n in((a,1),(b,-1)): poe(quad((x,0,ZP+.07),(0,0,1.73),(0,2.6,0),DO5,(0,0,1.9,2.4),(n,0,0),so=True),DO5)
    for x,z,e,m,r in((-3.9,2.2,2.0,0,6),(5.1,2.1,1.6,1,-7),(4.6,3.3,2.7,2,-4),(-4.9,-.6,1.2,2,9),(5.0,-1.2,1.0,0,-8),(-3.1,.6,.62,1,5),(3.0,.1,.55,2,-6),(-4.9,4.6,3.0,1,5)): cogumelo((x,0,z),e,COG[m],r)
    # brinquedos de infância, gigantes
    for v,m in fita(1.5): poe(roda(v,-28,1.,(-3.55,.56,-1.9),-14),m)
    for v,m in piao(1.5): poe(roda(v,0,1.,(3.55,.72,-2.3),0,14),m)
    for k,(x,z,r) in enumerate(((-2.6,-2.7,.20),(-2.15,-3.0,.14),(2.55,-3.1,.17),(4.3,-.1,.24),(-4.0,-3.2,.26))): poe(roda(ESF,0,r,(x,r,z)),COL5[k])
    tvtubo((-2.95,0,1.75),1.0);tvtubo((3.05,0,1.0),.85)
    for x,z in((-2.75,-.5),(2.75,-1.0)):   # postes tortos de lampião
        P=suave([(x,0,z),(x+.12,.9,z),(x-.10,1.8,z),(x+.25,2.5,z),(x+.55,2.45,z)],24);poe(*tubo3(P,.035,PLA,8));poe(roda(ESF,0,.13,(x+.55,2.28,z)),LT[0])
    obj('vintage_grandfather_clock_01',(-2.95,0,.95),yaw=20,rol=8)
    fecha('mundo')
# --------- o beck gigante deitado em cima do castelo: é o relógio
def beck_(q):
    """q 0 inteiro .. 1 acabou"""
    x0=2.75;xe=-2.75+5.1*q;y,z=3.98,ZP+.10;n=max(3,int(26*(1-q))+2);X=np.linspace(x0,xe,n);r=.20-.05*np.clip((X-1.4)/1.35,0,1)+.006*np.sin(X*9);R=[(tubo3(np.stack([X,y+.03*np.sin(X*1.7),np.full(n,z)],1),r,PAPB,18,.4,1.)[0],PAPB)];a=np.linspace(xe,xe-.07,3);yy=y+.03*math.sin(xe*1.7);R.append((tubo3(np.stack([a,np.full(3,yy),np.full(3,z)],1),[.202,.200,.19],BRB,18)[0],BRB));a=np.linspace(xe-.06,xe-.40,7);R.append((tubo3(np.stack([a,yy+.02*np.sin(a*22),np.full(7,z)],1),[.196,.19,.182,.17,.15,.11,.01],CINZ,16)[0],CINZ));return R,np.array((xe-.08,yy,z))
def telas5(T): 
    R=[]
    for (x,y,z,e) in((-2.95,0,1.75,1.),(3.05,0,1.0,.85)):
        k=0 if (T*1.1+x)%3.<.35 else 1;R.append((quad((x-.345*e,y+.09*e,z-.10*e),(.52*e,0,0),(0,.48*e,0),TVM[k],(0,1,1,0),(0,0,-1),so=True),TVM[k]))
    return R
def lua5(T,p,r=3.,fala=0.):
    m=LUA2 if fala>.25 else LUA1;return [(roda(face3(r),0,1.,p,0,6*math.sin(T*.6)),m)]
def boiando(T,f=1.):
    """tralha flutuando no céu da brisa"""
    R=[]
    for k,(fn,p,e) in enumerate(((lambda:fita(1.),(-4.6,5.0,8.),1.5),(lambda:piao(1.),(3.2,7.8,9.),1.7),(lambda:patinho((0,0,0)),(5.6,5.0,7.),2.4),(lambda:[(CAB*np.float32([12,12,12,1,1,1,1,1]),ALHO5)],(-2.2,9.0,10.),1.),(lambda:[(ESF,COL5[4])],(1.0,10.4,12.),.5),(lambda:fita(1.),(6.5,9.6,13.),1.8))):
        o=np.array(p)+np.array([.5*math.sin(T*.5+k*2),.45*math.sin(T*.8+k),0]);R+=[(roda(v,25*math.sin(T*.6+k),e,o,18*math.sin(T*.5+k*3),22*math.sin(T*.7+k)),m) for v,m in fn()]
    return R
# --------- o quintal em pedaços (inteiro, ou saindo voando)
PEC=[];LV=random.Random(7)
T6=T2
BAI=mat('bai',T6+'baiano.jpg',T6+'baiano_n.png',T6+'baiano_r.png',c=(1.10,1.02,.98),ru=1.,re=.6,nf=1.9);TERM=mat('term',T6+'termo.jpg',c=(1.,1.,1.),ru=.4,re=.6);SOL_=[mat(f'sol6{i}',T6+f'sol{i}.a.png',c=(1.,1.,1.),em=1.5,tipo=2) for i in(1,2)];LENC=mat('lenc',T6+'lencol.jpg','ph/tx/rough_linen_n.jpg',c=(.80,.80,.80),ru=.8,nf=.8);PET=[mat(f'pet{i}',T6+f'pet{i}.jpg',c=(1.15,1.15,1.15),ru=.45,re=.7,em=.12) for i in range(4)];COCV=mat('cocv',T6+'coco.jpg',T6+'coco_n.png',c=(1.05,1.05,1.),ru=.26,re=1.7,nf=.8);COCT=mat('coct',T6+'cocot.jpg',c=(1.1,1.1,1.1),ru=.4,re=.8);CARN=mat('carn',T6+'carne.jpg','ph/tx/dark_rock_n.jpg',c=(1.35,1.2,1.1),ru=.35,re=1.1,nf=.6)
CIM=ph('cim','concrete_wall_008',c=(.50,.17,.11),ru=.34,re=2.2,nf=.45);TELH=ph('telh','clay_roof_tiles_02',c=(1.,.8,.7),ru=.85,nf=1.6);ZIN=ph('zin','box_profile_metal_sheet',c=(.55,.58,.64),ru=.42,re=1.4,me=.55);COLC=mat('colc','ph/tx/rough_linen_d.jpg','ph/tx/rough_linen_n.jpg',c=(1.2,1.15,1.05),ru=.85);VMR=mat('vmr',c=(.85,.05,.05),ru=.35,re=.8);AZT=mat('azt',c=(.06,.42,.72),ru=.28,re=1.);GRD=mat('grd',c=(.90,.93,.95),ru=.25,re=1.,me=.2);PAH=mat('pah',c=(.10,.62,.85),ru=.2,re=1.2);CAN=[mat('can0',c=(.95,.95,.95),ru=.3,re=.7),mat('can1',c=(.92,.05,.09),ru=.3,re=.7)];CARV=ph('carv','dark_rock',c=(.30,.26,.25),ru=.95,nf=2.);BRS=mat('brs6',c=(1.,.24,.03),em=4.,tipo=2);LAG=mat('lag',None,T6+'agua_n.png',c=(.004,.085,.125),ru=.05,re=2.4,nf=.30);CACH=mat('cach',T6+'cachoeira.jpg',T6+'cachoeira_n.png',c=(.85,1.,1.1),ru=.18,re=1.4,em=.38,nf=.9);FOLH=ph('folh6','leafy_grass',c=(.35,1.05,.55),ru=.8,nf=2.);CAUL=mat('caul6','ph/tx/leafy_grass_d.jpg','ph/tx/crepe_satin_n.jpg' if os.path.exists(B+'ph/tx/crepe_satin_n.jpg') else None,c=(.25,1.35,.85),ru=.38,re=1.2,nf=.8);MIO=mat('mio6',c=(1.,.72,.10),ru=.6,re=.5,em=.35)
CASA6=[ph(f'casa6{i}',t,c=c,ru=.9) for i,(t,c) in enumerate((('yellow_plaster',(1.0,.78,.40)),('blue_plaster_weathered',(.7,.95,1.1)),('yellow_plaster',(1.05,.45,.40)),('white_stucco',(.85,.82,.76))))];CXA=mat('cxa6',c=(.04,.22,.72),ru=.5,re=.6)
# --------- o quarto de tijolo: pedaços soltos (inteiro no começo, voando depois)
PEC=[];HQ=2.72;JNL=(.30,1.32,1.20,2.12)   # janela (x0,x1,y0,y1) na parede do fundo
def _pc(vs,p,d): PEC.append(([(v-np.float32([*p,0,0,0,0,0]),m) for v,m in vs],np.array(p,float),d))
def quarto6():
    g=.62
    for i in range(-4,5):
        for j in range(-4,5): x,z=i*g,.1+j*g;_pc([(caixa((x-g/2,-.16,z-g/2),(x+g/2,0,z+g/2),CIM,1.6,so=True),CIM)],(x,0,z),math.hypot(x,z-.6)+.1)
    zb=2.35;xs=np.linspace(-2.3,2.3,9);ys=[0,.42,.80,1.20,1.62,2.12,HQ];esc=1.35
    def par(ax,c0,a0,a1,y0,y1,d):
        e=.13;a,b=((a0,y0,c0),(a1,y1,c0+e)) if ax=='z' else ((c0,y0,a0),(c0+e,y1,a1));m=((a[0]+b[0])/2,(y0+y1)/2,(a[2]+b[2])/2);v=caixa(a,b,BAI,1.,so=True);P=v[...,:3];N=np.abs(v[...,3:6]);u=np.where(N[...,2]>.5,P[...,0],np.where(N[...,0]>.5,P[...,2]+.37,P[...,0]));w=np.where(N[...,1]>.5,P[...,2],-P[...,1]);v[...,6]=u/esc;v[...,7]=w/esc;_pc([(v,BAI)],m,d)
    xb=[-2.3,-1.65,-1.0,-.35,JNL[0],(JNL[0]+JNL[1])/2,JNL[1],1.80,2.3]
    for a,b in zip(xb,xb[1:]):
        for c,d in zip(ys,ys[1:]):
            if a>=JNL[0]-.01 and b<=JNL[1]+.01 and c>=1.19 and d<=2.13: continue
            par('z',zb,a,b,c,d,2.+abs((a+b)/2)*.3+(HQ-c)*.35)
    zs=np.linspace(-2.6,2.35,8)
    for s in(-1,1):
        for a,b in zip(zs,zs[1:]):
            for c,d in zip(ys,ys[1:]): par('x',s*2.3-(.13 if s<0 else 0),a,b,c,d,2.3+(HQ-c)*.35+(b<0)*.3)
    # telhado: caibros e telhas de zinco, com frestas de sol
    for i in range(6): z=-2.3+i*.95;_pc([(caixa((-2.4,HQ,z),(2.4,HQ+.11,z+.07),CERC,1.,so=True),CERC)],(0,HQ,z),3.6)
    for i in range(5):
        for j in range(4): x,z=-1.92+i*.96,-1.85+j*1.35;_pc([(roda(caixa((-.46,0,-.72),(.46,.03,.72),ZIN,1.2,so=True),((i*7+j*5)%5-2)*1.2,1.,(x,HQ+.12+.02*((i+j)%2),z)),ZIN)],(x,HQ+.12,z),4.+.1*i)
    a,b,c,d=JNL;W_=[(caixa((a-.06,c-.07,zb-.03),(b+.06,c,zb+.16),CERC,1.,so=True),CERC),(caixa((a-.06,d,zb-.03),(b+.06,d+.07,zb+.16),CERC,1.,so=True),CERC)]
    for x in(a-.06,b-.01,(a+b)/2-.02): W_.append((caixa((x,c,zb+.02),(x+.05,d,zb+.09),CERC,1.,so=True),CERC))
    _pc(W_,((a+b)/2,1.66,zb),2.8)
    # tralha do quarto
    o=lambda n,p,y=0.,e=1.,d=1.6,**k:PEC.append((obj(n,(0,0,0),yaw=y,esc=e,so=True,**k),np.array(p,float),d))
    o('plastic_monobloc_chair_01',(1.65,0,1.55),25);o('football',(-1.65,0,-.75));o('cardboard_box_01',(-1.85,0,1.75),14,1.1);o('wall_clock',(-.72,2.18,2.33),180,1.05) if 0 else 0
    _pc([(caixa((-1.62,1.02,2.29),(-1.14,2.34,2.35),VMR,1.,so=True),VMR),(quad((-1.62,1.02,2.284),(.48,0,0),(0,1.32,0),TERM,(0,1,1,0),(0,0,-1),so=True),TERM)],(-1.38,1.7,2.3),2.6)
    F_=[];a=np.array((-2.3,2.42,1.9));b=np.array((2.3,2.40,1.2));t=np.linspace(0,1,16);P=a+(b-a)*t[:,None]-np.array([0,1.,0])*(np.sin(t*np.pi)*.20)[:,None];F_.append((tubo3(P,.005,K7P,5)[0],K7P))
    for k,(i,m,w,h) in enumerate(((1,CAN[1],.26,.34),(6,AZT,.20,.24),(11,COL5[2],.24,.32),(13,CAN[0],.30,.36))): q=P[i];U_,V_=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,7));F_.append((malha(np.stack([q[0]+U_*w/2,q[1]-V_*h,q[2]+.012*np.sin(U_*5+k)*V_],-1),np.stack([U_,V_],-1),None,so=True),m))
    _pc(F_,(0,2.3,1.5),3.2)
    _pc([(tubo3([(-.1,HQ,.2),(-.1,2.30,.2)],.006,K7P,5)[0],K7P),(roda(ESF,0,(.045,.06,.045),(-.1,2.25,.2)),LT[1])],(-.1,2.3,.2),3.)
    _pc([(caixa((1.05,0,-.25),(1.47,.60,.15),CERC,.7,so=True),CERC)],(1.26,0,-.05),1.)     # caixote do ventilador
def coluna(q):
    """mercúrio do termômetro: q 0..1 chega nos 50; >1 estoura"""
    y0=1.02+1.32*(190/1400);y1=y0+(1.02+1.32*(1238/1400)-y0)*min(1.,q);R=[(caixa((-1.62+.48*.452,y0,2.276),(-1.62+.48*.548,y1,2.283),VMR,1.,so=True),VMR)];return R
def TG(g): return (980-(60-g)*19)/1048   # altura do mercúrio para g graus
def termo_(P,g,yaw=0.,rol=0.,e=1.):
    """termômetro gigante solto, em pé (1,32 x .48 m vezes e)"""
    w,h=.48*e,1.32*e;y0=h*190/1400;y1=y0+(h*1238/1400-y0)*min(1.,TG(g));R=[(caixa((-w/2,0,.006),(w/2,h,.06*e),VMR,1.,so=True),VMR),(quad((-w/2,0,.0),(w,0,0),(0,h,0),TERM,(0,1,1,0),(0,0,-1),so=True),TERM),(caixa((-w*.048,y0,-.012),(w*.048,y1,-.004),VMR,1.,so=True),VMR)]
    return [(roda(v,yaw,1.,P,rol),m) for v,m in R]
def cama_(p,yaw=0.,rol=0.,pit=0.,suja=False):
    """cama de solteirão: pés, estrado, colchão, lençol amassado e travesseiro. p = chão embaixo da beirada onde ele senta"""
    if not CAMA:
        for x in(-1.0,.93):
            for z in(.0,.88): CAMA.append((caixa((x,0,z),(x+.07,.30 if z<.5 else .30,z+.07),CERC,1.,so=True),CERC))
        CAMA.append((caixa((-1.02,.24,-.02),(1.02,.31,.98),CERC,1.,so=True),CERC));CAMA.append((caixa((-1.10,0.,-.04),(-1.02,.92,1.0),CERC,1.,so=True),CERC));u=np.linspace(-1,1,40);U,V_=np.meshgrid(u,u);se=lambda a:np.sign(a)*np.minimum(1,np.abs(a)*1.12);X,Z=se(U)*1.01,.48+se(V_)*.50;bo=np.maximum(np.abs(U),np.abs(V_));Y=.52+.014*np.sin(X*9+Z*5)*np.cos(Z*11)-.23*np.clip((bo-.90)/.1,0,1)**.7-.03*np.exp(-((X/.3)**2+((Z-.2)/.25)**2));v=malha(np.stack([X,Y,Z],-1),np.stack([X*.8,Z*.8],-1),None,so=True);v[...,3:6]*=np.where(v[...,4].mean()<0,-1,1);CAMA.append((v,LENC))
        t=esfera(14,20);v=t.copy();v[...,:3]=np.sign(t[...,:3])*np.abs(t[...,:3])**.62*np.float32([.24,.085,.33]);CAMA.append((v+np.float32([-.74,.60,.50,0,0,0,0,0]),COLC))
    return [(roda(v,yaw,1.,p,pit,rol),(CARV if suja and m!=LENC else m)) for v,m in CAMA]
CAMA=[];VEN=np.array((1.26,1.00,-.05))
def venti_(P,ang,yaw=0.,pit=0.,rol=0.,e=1.):
    """ventilador de mesa: P = centro da grade; sopra para -z com yaw 0"""
    if not VENT:
        a=np.linspace(0,2*np.pi,30)
        for z,r in((-.075,.10),(-.070,.17),(-.055,.225),(-.02,.255),(.02,.255),(.05,.225),(.06,.15)): VENT.append((tubo3(np.stack([r*np.cos(a),r*np.sin(a),np.full(30,z)],1),.0042,GRD,5)[0],GRD))
        for k in range(22): q=k/22*6.2832;t=np.array([(.03,-.078),(.10,-.075),(.17,-.070),(.225,-.055),(.257,-.0),(.225,.05),(.10,.062)]);VENT.append((tubo3(np.stack([t[:,0]*math.cos(q),t[:,0]*math.sin(q),t[:,1]],1),.0026,GRD,4)[0],GRD))
        VENT.append((roda(rev([(-.012,.0),(-.010,.05),(.004,.052),(.006,0)],20),0,1.,(0,0,-.080),pit=90),AZT));VENT.append((roda(rev([(0,.0),(.0,.075),(.12,.07),(.15,.03),(.155,0)],20),0,1.,(0,0,.05),pit=90),AZT));VENT.append((tubo3([(0,-.03,.13),(0,-.26,.12),(0,-.38,.10)],[.022,.024,.03],AZT,10)[0],AZT));VENT.append((roda(rev([(0,.0),(.0,.15),(.02,.15),(.045,.10),(.05,0)],26),0,1.,(0,-.40,.08)),AZT))
        for k in range(3):
            u,w=np.meshgrid(np.linspace(0,1,8),np.linspace(-1,1,6));r=.035+.185*u;h=w*(.35+.55*np.sin(u*2.6))*.62;A=k*2.0944+h;VEP.append((malha(np.stack([r*np.cos(A),r*np.sin(A),h*.055-.012],-1),np.stack([u,w],-1),None,so=True),PAH))
    R=[(roda(v,yaw,e,P,pit,rol),m) for v,m in VENT];R+=[(roda(roda(v,0,1.,(0,0,0),0,ang),yaw,e,P,pit,rol),m) for v,m in VEP];return R
VENT=[];VEP=[]
def fora_():
    """a vizinhança no sol: casas empilhadas, caixa d'água, varal"""
    rr=np.random.default_rng(14);R=[(quad((-60,-3.2,2.6),(120,0,0),(0,0,80),TERR,(0,0,30,20),(0,1,0),so=True),TERR)]
    for k in range(46):
        l=k//12;x=-17+(k%12)*3.1+rr.uniform(-.6,.6);z=9+l*4.2+rr.uniform(-.8,.8);y=-3.2+l*1.7;w,h=rr.uniform(2.5,3.4),rr.uniform(2.4,3.6);m=BAI if k%3==0 else CASA6[int(rr.integers(4))];R.append((caixa((x,y-2,z),(x+w,y+h,z+3),m,2.2,so=True),m));R.append((caixa((x-.12,y+h,z-.15),(x+w+.12,y+h+.10,z+3),ZIN,2.,so=True),ZIN));jx=x+w*rr.uniform(.2,.5);R.append((caixa((jx,y+h*.45,z-.03),(jx+.8,y+h*.78,z+.01),K7P if k%4 else CERC,1.,so=True),K7P if k%4 else CERC))
        if k%3==1: R.append((roda(rev([(0,.42),(.62,.52),(.66,.55),(.80,.30),(.84,0)],16),0,1.,(x+w*.6,y+h+.1,z+1.3)),CXA))
    return R
def quarto6_():
    quarto6()
    for vs,p,d in PEC:
        for v,m in vs: poe(v+np.float32([*p,0,0,0,0,0]),m)
    for v,m in fora_(): poe(v,m)
    guarda('quarto')
    # depois da explosão: chão, tocos de parede, vizinhança
    rr=np.random.default_rng(6)
    for vs,p,d in PEC:
        pa=vs[0][1]==BAI;ch=vs[0][1]==CIM
        if ch or(pa and p[1]<(.30 if abs(p[0])<1.2 or rr.random()<.45 else .75)):
            for v,m in vs: poe(roda(v,rr.uniform(-4,4)*pa,1.,p,0,rr.uniform(-3,3)*pa),m)
    for k in range(46):
        a=rr.uniform(0,6.28);r=rr.uniform(1.0,3.6);x,z=r*math.cos(a),.6+r*math.sin(a)
        if z<.4 and abs(x)<1.2 or (abs(x)<1.2 and z<1.7): continue
        s=rr.uniform(.05,.16);v=caixa((-s*1.6,-s*.6,-s),(s*1.6,s*.6,s),BAI if k%4 else CARV,1.35,so=True);poe(roda(v,rr.uniform(0,360),1.,(x,s*.5 if abs(x)<2.5 and z>-2.4 and z<2.6 else -.1,z),rr.uniform(-25,25),rr.uniform(-25,25)),BAI if k%4 else CARV)
    for v,m in fora_(): poe(v,m)
    poe(quad((-40,-.17,-40),(80,0,0),(0,0,42.6),TERR,(0,0,26,14),(0,1,0),so=True),TERR);guarda('ruina')
def flor6(p,e,m,rol=0.,pit=0.,yaw=0.,n=11,ab=1.,s=0.,caule=True):
    """flor gigante; ab 0 botão .. 1 aberta"""
    R=[];t=np.linspace(0,1,9);w=np.linspace(-1,1,7);T_,W_=np.meshgrid(t,w,indexing='ij')
    for cam,(k0,re_) in enumerate(((1.,1.),(.72,.62))):
        for i in range(n):
            a=(i+.5*cam)/n*6.2832+s;op=(1.35 if cam==0 else .80)*ab+.12;L=re_*T_;ro=.10+L*np.sin(op*(.55+.45*T_));y=L*np.cos(op*(.55+.45*T_))*.9-.10*T_**2.5*ab;la=.30*re_*np.sin(np.pi*np.clip(T_*.86+.10,0,1))**.75;X=ro;Z=W_*la;Y=y+.10*W_**2*re_;c,s_=math.cos(a),math.sin(a);R.append((malha(np.stack([X*c-Z*s_,Y,X*s_+Z*c],-1),np.stack([(W_+1)/2,T_],-1),None,so=True),PET[(m+cam)%4]))
    R.append((roda(ESF,0,(.17,.11,.17),(0,.05,0)),MIO))
    if caule: P=suave([(0,0,0),(.10,-.9,.05),(-.10,-2.0,0),(.05,-3.4,0)],16);R.append((tubo3(P,.055,CAUL,8)[0],CAUL))
    return [(roda(v,yaw,e,p,pit,rol),q) for v,q in R]
def ilha6(p,e,s=0):
    """ilha que flutua, com cachoeira"""
    q=rev([(-2.6,.05),(-1.9,.5),(-1.1,1.05),(-.45,1.6),(-.08,1.85)],30,4,2);an=np.arctan2(q[...,2],q[...,0]);g=1+.13*np.sin(an*5+s)+.07*np.sin(q[...,1]*6+an*9);q[...,0]*=g;q[...,2]*=g;t=rev([(-.10,1.9),(.05,1.75),(.22,1.1),(.30,.4),(.31,0)],30,4,1);an=np.arctan2(t[...,2],t[...,0]);g=1+.13*np.sin(an*5+s);t[...,0]*=g;t[...,2]*=g;R=[(roda(q,0,e,p),TERR),(roda(t,0,e,p),FOLH)];return R
MARG=lambda z,s:4.1+.9*math.sin(z*.33+s*1.7)+.6*math.sin(z*.77+s)
def mundo6():
    """a lagoa da brisa: rio largo entre margens de flor, cachoeira do céu no fundo"""
    zz=np.linspace(26,-30,70)
    for s in(-1,1):
        u=np.array([-.02,.04,.10,.25,.55,1.]);P=np.array([[(s*(MARG(z,s)+(0 if k==0 else a*14)),[-.6,.02,.30,.55,1.2+.5*math.sin(z*.5),3.0+1.4*math.sin(z*.31+s*2)][k],z) for k,a in enumerate(u)] for z in zz]);v=malha(P,np.stack([P[...,0]*.45,P[...,2]*.45],-1),None,so=True);v[...,3:6]*=np.where(v[...,4].mean()<0,-1,1);poe(v,FOLH)
    rr=np.random.default_rng(21)
    for k in range(34):
        s=-1 if k%2 else 1;z=24-k*1.55;x=s*(MARG(z,s)+rr.uniform(.5,2.2));t=k%4
        if t in(0,2): e=rr.uniform(.9,1.9);h=rr.uniform(1.5,3.3)
        if t in(0,2):
            for v,m in flor6((x,h,z),e,int(rr.integers(4)),rol=s*rr.uniform(8,24),pit=-rr.uniform(8,28),s=rr.random(),ab=rr.uniform(.75,1.)): poe(v,m)
        elif t==1: cogumelo((x,.25,z),rr.uniform(.8,2.3),COG[int(rr.integers(3))],rr.uniform(-9,9))
        else:
            P=suave([(x,.2,z),(x-s*.3,1.6,z),(x-s*.2,3.0,z),(x-s*.8,4.4,z)],18);poe(*tubo3(P,np.linspace(.16,.09,18),CERC,9))
            for i in range(9):
                a=i/9*6.283;L=1.5;t_=np.linspace(0,1,8);C_=np.stack([math.cos(a)*L*t_,.45*t_-1.15*t_**2,math.sin(a)*L*t_],1)+P[-1];w=.16*np.sin(np.pi*np.clip(t_*.93+.05,0,1))+.01;sd=np.array([-math.sin(a),0,math.cos(a)]);poe(malha(np.stack([C_-sd*w[:,None]-[0,.05,0],C_,C_+sd*w[:,None]-[0,.05,0]],1),np.stack([np.tile([0,.5,1],(8,1)),np.tile(t_[:,None],(1,3))],-1),None,so=True),CAUL)
            for i in range(4): poe(roda(ESF,0,.13,P[-1]+np.array([.15*math.cos(i*1.6),-.16,.15*math.sin(i*1.6)])),COCV)
    # vitórias-régias
    for k in range(20):
        z=20-k*2.3;x=(1 if k%2 else -1)*rr.uniform(1.9,3.3);r=rr.uniform(.25,.62);poe(roda(rev([(0,0),(.012,.7),(.016,.93),(.10,1.0),(.10,.97),(.02,.90)],22),0,r,(x,.105,z)),CAUL)
        if k%3==0:
            for v,m in flor6((x,.16,z),.26,int(rr.integers(4)),caule=False,n=8,ab=.8): poe(v,m)
    # ilha-mãe com cachoeira caindo na lagoa e ilhas menores
    for v,m in ilha6((0,8.4,29.),3.1): poe(v,m)
    for p,e,s in(((-10,9.5,22.),1.1,2),((9.5,12.5,26.),1.5,4),((-6.,14.,34.),1.3,1),((12.,7.,14.),.8,3)):
        for v,m in ilha6(p,e,s): poe(v,m)
        for i in range(3):
            for v,m in flor6((p[0]+(i-1)*e*.8,p[1]+e*(.9+.3*i),p[2]-.3*i),e*.45,i+s,pit=-20,rol=(i-1)*-12): poe(v,m)
    cogumelo((-2.6,9.2,28.),2.1,COG[1],6);cogumelo((3.0,9.1,29.),1.5,COG[2],-8)
    for v,m in flor6((.6,12.6,29.),2.4,0,pit=-25): poe(v,m)
    obj('vintage_grandfather_clock_01',(-4.9,.45,-6.),yaw=24,rol=9,esc=1.3);tvtubo((4.7,.42,-3.2),1.35);tvtubo((-5.0,.5,-15.),1.4)
    for v,m in fita(1.6): poe(roda(v,-24,1.,(4.8,1.0,-9.5),-10),m)
    for v,m in piao(1.8): poe(roda(v,0,1.,(-4.9,1.0,1.5),0,12),m)
    guarda('mundo6')
def cacho_(T):
    """a cachoeira que desce da ilha"""
    U_,V_=np.meshgrid(np.linspace(-1,1,15),np.linspace(0,1,34));Y=8.7-8.7*V_;Z=23.6-1.6*np.sqrt(V_)+.10*np.sin(U_*9+V_*14-T*9);X=U_*(1.5+.5*V_)+.05*np.sin(V_*20-T*11);v=malha(np.stack([X,Y,Z],-1),np.stack([U_*.7,V_*3.2-T*1.1],-1),None,so=True);v[...,3:6]*=np.where(v[...,5].mean()>0,-1,1);return [(v,CACH)]
def lagoa_(T,c,nivel=.10,T0=None,ond=1.):
    """água da lagoa em volta do ponto c, com ondinha, rastro da cama e o anel da queda"""
    x=np.linspace(-9,9,110)+c[0];z=np.concatenate([np.linspace(-9,6,110),np.linspace(6.6,34,30)])+c[2];X,Z=np.meshgrid(x,z);cx,cz=c[0],c[2]+.4
    def f(X,Z):
        h=.020*np.sin(X*2.1+T*1.7)+.016*np.sin(Z*2.9-T*2.1+X)+.008*np.sin(X*4.9+Z*4.3+T*3.);r=np.hypot((X-cx)*.8,Z-cz);h=h*ond+.016*np.sin(r*9-T*7)*np.exp(-r*.9)
        if T0 is not None and T>T0: u=T-T0;h=h+.34*np.exp(-u*1.2)*np.sin(r*4.4-u*10)*np.exp(-r*.32)*np.clip((u*3.4-r)*2+.6,0,1)
        return h
    Y=f(X,Z);e=.03;nx=-(f(X+e,Z)-f(X-e,Z))/(2*e);nz=-(f(X,Z+e)-f(X,Z-e))/(2*e);N=np.stack([nx,np.ones_like(X),nz],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);G=np.concatenate([np.stack([X,Y+nivel,Z],-1),N,np.stack([X*.34+T*.020,Z*.34-T*.030],-1)],-1);a,b,c_,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];return [(np.stack([np.stack([a,b,c_],2),np.stack([a,c_,d],2)],2).reshape(-1,3,8).astype(np.float32),LAG)]
def sol6(p,r,ri=False,T=0.): return [(roda(face3(r),0,1.,p,0,8*math.sin(T*1.3)),SOL_[1 if ri else 0])]
_COCO=[]
def coco_(P,yaw=0.,pit=0.,rol=0.,e=1.,furo=1.):
    """coco verde gigante, tampa cortada para cima (y)"""
    if not _COCO:
        t=np.linspace(0,np.pi*.80,22);p=[(-.52*math.cos(q),.46*math.sin(q)*(1+.03*math.sin(q*3))) for q in t];yt,rt=p[-1];_COCO.extend([(rev(p,40),COCV),(roda(disco3(rt,None,40,0.),0,1.,(0,yt+.001,0)),COCT),(rev([(-.60,.0),(-.60,.05),(-.50,.07)],10),CERC)]);v=_COCO[1][0];v[...,6]=.5+v[...,0]/(2*rt);v[...,7]=.5+v[...,2]/(2*rt);v[...,3:6]=(0,1,0);_COCO.append(yt)
    return [(roda(v,yaw,e,P,pit,rol),m) for v,m in _COCO[:3]]
def espeto_(P,yaw=0.,rol=0.,e=1.,pit=0.):
    if not ESPT:
        ESPT.append((tubo3([(0,-.42,0),(0,.42,0)],[.008,.006],GRD,6)[0],GRD));ESPT.append((tubo3([(0,-.55,0),(0,-.40,0)],.02,CERC,8)[0],CERC))
        for i in range(4): v=ESF.copy();v[...,:3]=np.sign(v[...,:3])*np.abs(v[...,:3])**.75;ESPT.append((roda(v,i*50,(.105,.075,.085),(.01*(-1)**i,-.22+.165*i,0),rol=(-1)**i*8),CARN))
    return [(roda(v,yaw,e,P,pit,rol),m) for v,m in ESPT]
ESPT=[]
def quintal_(T0,T,cam=None):
    """pedaços depois que a brisa bate: primeiro tremem, depois sobem girando, do mais longe para o mais perto"""
    R=[]
    for k,(vs,p,d) in enumerate(PEC):
        a=.05+max(0,(4.6-d))*.16+.10*((k*37)%11)/11;u=T-T0-a;r=((k*53)%17/17-.5);tr=.012*math.sin(T*60+k)*min(1,max(0,T-T0+.5)) if u<0 else 0
        if u<=0: q=p+np.array([0,tr,0]);R+=[(v+np.float32([*q,0,0,0,0,0]),m) for v,m in vs];continue
        if u>2.4: continue
        if cam is not None and np.linalg.norm(p+np.array([p[0]*.95*u,3.6*u*u+u,(p[2]-.5)*.95*u+.5*u*u])-cam)<1.5: continue
        q=p+np.array([p[0]*.95*u+r*1.2*u,3.6*u*u+1.*u,(p[2]-.5)*.95*u+.5*u*u]);R+=[(roda(v,80*r*u,1.,q,130*r*u,150*((k*29)%13/13-.5)*u),m) for v,m in vs]
    return R
SOFA=[]
def sofa_(p,yaw=0.,rol=0.,pit=0.):
    if not SOFA: SOFA.extend(obj('Sofa_01',(0,0,0),so=True))
    return [(roda(v,yaw,(1.05,1.,1.),p,pit,rol),m) for v,m in SOFA]
def folha(i,ab):
    """porta i (0..2): ab 0 fechada, 1 aberta para fora (dobradiça à esquerda)"""
    p=PX[i]-LPO/2;v=caixa((0,.01,-.035),(LPO,HPO,.035),PLA,1.,so=True);f=quad((LPO,.01,-.037),(-LPO,0,0),(0,HPO,0),POR[i],(1,1,0,0),(0,0,-1),so=True);t=quad((0,.01,.037),(LPO,0,0),(0,HPO,0),POR[i],(0,1,1,0),(0,0,1),so=True);k=[(roda(ESF,0,.045,(LPO-.12,1.05,-.08)),LAT)];ad=lambda q,m:(roda(q,100*ab,1.,(p,0,ZP)),m);return [ad(v,PLA),ad(f,POR[i]),ad(t,POR[i])]+[ad(*q) for q in k]
def folha_solta(i,P,rx,ry,rz): v=[caixa((-LPO/2,-HPO/2,-.035),(LPO/2,HPO/2,.035),PLA,1.,so=True),quad((LPO/2,-HPO/2,-.037),(-LPO,0,0),(0,HPO,0),POR[i],(1,1,0,0),(0,0,-1),so=True)];return [(roda(v[0],ry,1.,P,rx,rz),PLA),(roda(v[1],ry,1.,P,rx,rz),POR[i])]
CADC=np.array((PX[2]+LPO/2-.20,1.12,ZP-.10))
def cadeado(ab=0.):
    c=CADC;R=[(caixa(c-[.085,.13,.035],c+[.085,.02,.035],LAT,.3,so=True),LAT)];t=np.linspace(0,np.pi,14);R.append((tubo3(np.stack([c[0]+.052*np.cos(t)+.05*ab,c[1]+.02+.05*ab+.075*np.sin(t),np.full(14,c[2])],1),.013,DO5,9)[0],DO5));R.append((anel((c[0],c[1]-.045,c[2]-.037),.019,.006,18,PRE5,2),PRE5));R.append((caixa(c+[-.006,-.095,-.038],c+[.006,-.05,-.034],PRE5,1.,so=True),PRE5));return R
def chave_():
    """chave antiga: y = haste, dentes na ponta"""
    R=[(tubo3([(0,-.02,0),(0,.13,0)],.0075,LAT,8)[0],LAT),(anel((0,-.055,0),.033,.0085,20,LAT,2),LAT),(caixa((0,.095,-.004),(.034,.107,.004),LAT,1.,so=True),LAT),(caixa((0,.118,-.004),(.028,.130,.004),LAT,1.,so=True),LAT)];return R
def cigarro_(): return [(lat([(-.035,.0052),(.045,.0075),(.052,.0070)],10),mat('papel5',c=(.90,.86,.78),ru=.8,tipo=11)),(lat([(.052,.0072),(.058,.0055),(.060,0)],10),BRASA)]
def isqueiro_(): return [(caixa((-.013,-.035,-.007),(.013,.035,.007),PAPEL,1.,so=True),PAPEL),(caixa((-.012,.035,-.006),(.012,.050,.006),LAT,1.,so=True),LAT)]
def patinho(P,yaw=0.,e=1.,rol=0.):
    R=[];ad=lambda v,m:R.append((roda(v,yaw,e,P,0,rol),m));a=np.linspace(0,2*np.pi,30);ad(anel((0,.10,0),.30,.105,40,PAT,1),PAT);ad(roda(ESF,0,(.135,.13,.13),(0,.38,-.30)),PAT);ad(roda(ESF,0,(.07,.028,.075),(0,.36,-.44)),BICO);ad(tubo3([(0,.12,-.28),(0,.30,-.31)],[.10,.085],PAT,12)[0],PAT)
    for s in(-1,1): ad(roda(ESF,0,(.022,.03,.015),(s*.055,.42,-.41)),PRE5)
    return R
# --------- onda que sai da porta 2
def onda_(u):
    """u = segundos desde que a porta abriu: parede de água que cai e corre pelo palco"""
    if u<=0: return []
    nx,nz=70,80;U,Vv=np.meshgrid(np.linspace(-1,1,nx),np.linspace(0,1,nz));fr=min(9.5,.2+5.6*u);z=ZP+.4-Vv*fr;L=.56+np.clip((ZP-.1-z)*.85,0,3.9);X=PX[1]+U*L;d=Vv*fr;hf=max(.05,1.95*math.exp(-max(0,u-.10)*1.15));crista=np.exp(-((d-(fr-.55))/.55)**2);H=(hf*np.exp(-d*.42/(1+u))*(.55+.45*math.exp(-u*2))+crista*(1.15*math.exp(-u*.75)))*np.sqrt(np.clip(1-U**4,0,1))
    H*=np.clip((fr-d)/.30,0,1)**.6;n=.09*np.sin(X*3.1+u*9)*np.sin(z*2.7-u*11)+.035*np.sin(X*6-u*14+z*3)+.010*np.sin(z*11+X*9+u*20);H=H*(1+n*1.6)+n*.35*np.clip(H*3,0,1);fade=np.clip(1.9-u*.72,0,1);Y=np.maximum(-.02,H*fade+.012*(H>.01)-.012);zz=z-.35*crista*np.clip(H,0,1);P=np.stack([X,Y,zz],-1);w=malha(P,np.stack([X*.5+n*.2,z*.5+u*1.3],-1),None,so=True);w[...,3:6]*=np.where(w[...,4:5].mean(1,keepdims=True)<0,-1,1);k=(w[...,1].mean(1)>-.012);R=[(w[k],AGU)] if k.any() else []
    # espuma na crista e gotas
    r=_CR[:170];t=u-.02-r[:,0]*.9;q=t>0;p0=np.stack([PX[1]+(r[:,1]-.5)*.9,.3+1.6*r[:,2],np.full(170,ZP-.1)],1);v=np.stack([(r[:,3]-.5)*4.6,1.+3.8*r[:,4],-2.2-5.0*r[:,5]],1);P=p0+v*t[:,None]+np.array([0,-4.9,0])*(t**2)[:,None];q&=P[:,1]>0
    if q.any(): R.append((np.concatenate([_GOT*F32(.018+.055*a**2)*F32([1,1,1,1/(.018+.055*a**2),1/(.018+.055*a**2),1/(.018+.055*a**2),0,0])+F32([*p,0,0,0,0,0]) for p,a in zip(P[q],r[q,6])]),ESPU))
    return R
F32=lambda x:np.array(x,np.float32);_GOT=esfera(7,10)
# --------- avalanche de alho
_NA=1700;_ra=np.random.default_rng(12).random((_NA,12))
def monte(x,z,k=1.):
    """altura final do monte"""
    d=np.hypot((x-PX[2]*.62)/2.15,(z-1.0)/2.35);return k*1.62*np.clip(1-d,0,1)**.85+k*.10*np.clip(1.5-d,0,1)
def avalanche(u,T=0.):
    """u = segundos desde que a porta 3 estourou: dentes e cabeças que voam, caem e empilham"""
    if u<=0: return []
    r=_ra;at=r[:,0]**1.2*1.15;t=u-at;q=t>0;R=np.sqrt(r[:,1])*1.08;A=r[:,2]*6.283;tx=PX[2]*.62+R*np.cos(A)*2.15;tz=np.minimum(1.0+R*np.sin(A)*2.35,ZP-.35);cresce=min(1.,(u/1.35)**.8);ty=monte(tx,tz,1.)*(.88+.16*r[:,3])+.03
    p0=np.stack([PX[2]+(r[:,4]-.5)*.8,.25+1.9*r[:,5],np.full(_NA,ZP+.1)],1);D=.34+.42*r[:,6];v=np.stack([(tx-p0[:,0])/D,(ty-p0[:,1])/D+4.9*D,(tz-p0[:,2])/D],1);tt=np.clip(t,0,D);P=p0+v*tt[:,None]+np.array([0,-4.9,0])*(tt**2)[:,None];ex=np.clip(t-D,0,9);P[:,1]+=.10*np.abs(np.sin(np.minimum(ex*9,np.pi)))*(1-r[:,7])*(ex<.36);giro=(tt*9+.3*np.minimum(ex,.3))*(.5+r[:,8]);O=[];i_=np.nonzero(q)[0];a=r[i_,9:12]*6.283+giro[i_,None]*F32([1,.7,.4]);c,s=np.cos(a),np.sin(a)
    M_=np.stack([np.stack([c[:,0]*c[:,1],-s[:,0]*c[:,2]+c[:,0]*s[:,1]*s[:,2],s[:,0]*s[:,2]+c[:,0]*s[:,1]*c[:,2]],-1),np.stack([s[:,0]*c[:,1],c[:,0]*c[:,2]+s[:,0]*s[:,1]*s[:,2],-c[:,0]*s[:,2]+s[:,0]*s[:,1]*c[:,2]],-1),np.stack([-s[:,1],c[:,1]*s[:,2],c[:,1]*c[:,2]],-1)],1).astype(np.float32)
    for cab in(0,1):
        k=(r[i_,6]>.62) if cab else (r[i_,6]<=.62)
        if not k.any(): continue
        B0=(CAB*F32([2.5,2.5,2.5,1,1,1,1,1])) if cab else DEN*F32([.21,.21,.21,1,1,1,1,1]);M1=M_[k];e=(.75+.5*r[i_][k,3])[:,None,None,None];v=np.broadcast_to(B0,(k.sum(),*B0.shape)).copy();v[...,:3]=np.einsum('nij,ntkj->ntki',M1,B0[...,:3][None].repeat(k.sum(),0),optimize=True)*e+P[i_][k][:,None,None,:];v[...,3:6]=np.einsum('nij,ntkj->ntki',M1,B0[...,3:6][None].repeat(k.sum(),0),optimize=True);O.append(v.reshape(-1,3,8))
    # miolo do monte, sob os dentes
    U,Vv=np.meshgrid(np.linspace(-2.4,2.4,44),np.linspace(-2.6,1.75,44));X=PX[2]*.62+U;Z=1.0+Vv;Y=monte(X,Z,.84*cresce)+.045*np.sin(X*23)*np.sin(Z*19)-.05;w=malha(np.stack([X,Y,Z],-1),np.stack([X*2.2,Z*2.2],-1),None,so=True);w[...,3:6]*=np.where(w[...,4:5].mean(1,keepdims=True)<0,-1,1);return [(np.concatenate(O).astype(np.float32),ALHO5),(w[(w[...,1].max(1)>.02)&(np.hypot(w[...,0].mean(1)-PX[2],w[...,2].mean(1)-ZP)<.3+5.*u)],ALHC)]
def cascas(n=26):
    r=np.random.default_rng(3).random((n,4));return [(np.concatenate([roda(DEN*F32([.035,.02,.035,1,1,1,1,1]),a*360,1.,(PX[2]+(b-.5)*.95,.012,ZP-.10-c*.38),pit=d*60) for a,b,c,d in r]),ALHO5)]

quarto6_();mundo6()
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
    Y=f(X,Z);e=.03;nx=-(f(X+e,Z)-f(X-e,Z))/(2*e);nz=-(f(X,Z+e)-f(X,Z-e))/(2*e);N=np.stack([nx,np.ones_like(X),nz],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);G=np.concatenate([np.stack([X,Y,Z],-1),N,np.stack([X*.40+.03*np.sin(Z*1.3+T*.9)+T*.012,Z*.40+.03*np.sin(X*1.1-T*.8)],-1)],-1);a,b,c,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];return [(np.stack([np.stack([a,b,c],2),np.stack([a,c,d],2)],2).reshape(-1,3,8).astype(np.float32),AGU)]
_CR=np.random.default_rng(8).random((170,12))
def cacos(u,o,d=(0,.6,-1.),vel=5.,g=9.8,n=170,larg=(1.15,1.2)):
    """vidro estourando a partir da janela: u = tempo desde o estouro"""
    r=_CR[:n];p0=np.array(o)+np.stack([(r[:,0]-.5)*2*larg[0],(r[:,1]-.5)*2*larg[1],np.zeros(n)],1);v=np.array(d,float)*vel*(.35+r[:,2:3])+np.stack([(r[:,0]-.5)*5,(r[:,1]-.35)*4,(r[:,3]-.5)*2],1);P=p0+v*u+np.array([0,-g/2,0])*u*u;T=[]
    for i in range(n):
        a=r[i,4:7]*6.28+u*(r[i,7:10]-.5)*22;c,s=np.cos(a),np.sin(a);R=np.array([[c[0]*c[1],-s[0]*c[2]+c[0]*s[1]*s[2],s[0]*s[2]+c[0]*s[1]*c[2]],[s[0]*c[1],c[0]*c[2]+s[0]*s[1]*s[2],-c[0]*s[2]+s[0]*s[1]*c[2]],[-s[1],c[1]*s[2],c[1]*c[2]]]);e=.03+.13*r[i,10]**2.;q=np.array([[-.6,-.4,0],[.7,-.3+.4*r[i,11],0],[-.1+.4*r[i,3],.8,0]])*e@R.T+P[i];N=R[:,2];T.append([[*w,*N,0,0] for w in q])
    return [(np.array(T,np.float32),VIDR)]
