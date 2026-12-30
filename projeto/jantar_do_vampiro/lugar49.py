"""lugar49.py — o prédio e a piscina no amanhecer, o corredor e o apartamento dela (metros, y para cima; frente = -z)"""
from molda import *
import random,skia as _sk
from corpo32 import *
from corpo32 import curva as _curva
def tx_poca():
    """poças: mapa de aspereza (liso onde tem água) e relevo do asfalto"""
    a,b=B+'k49/t/poca_r.png',B+'k49/t/poca_n.png'
    if not os.path.exists(a):
        r=np.random.default_rng(4);n=1024;f=lambda k:cv2.resize(np.pad(r.random((k,k)).astype(np.float32),((0,1),(0,1)),'wrap'),(n,n),interpolation=cv2.INTER_CUBIC);m=.5*f(5)+.3*f(11)+.2*f(26);w=np.clip((m-.47)/.10,0,1);g=f(400)*.5+f(200)*.5;ru=.07+w*(.30+.22*g);cv2.imwrite(a,np.repeat((ru*255).clip(0,255).astype(np.uint8)[...,None],3,2))
        h=g*w*5.+f(60)*.5;gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);N=np.dstack([np.ones_like(h),.5*gy,-.5*gx]);N/=np.linalg.norm(N,axis=2,keepdims=True);cv2.imwrite(b,((N*.5+.5)*255).astype(np.uint8))
    return 'k49/t/poca_n.png','k49/t/poca_r.png'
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
T_='k49/t/'
CORT=mat('cort49','ph/tx/velour_velvet_d.jpg','ph/tx/velour_velvet_n.jpg',c=(.46,.014,.030),ru=.42,re=.5,tipo=3,nf=.9);PAZ=mat('dam',T_+'dam_d.png',T_+'dam_n.png',T_+'dam_r.png',c=(.17,.40,.36),ru=1.,re=1.1,nf=1.2);PAZR=mat('damr',T_+'dam_d.png',T_+'dam_n.png',T_+'dam_r.png',c=(.50,.115,.115),ru=1.,re=1.1,nf=1.2);PAP=PAZ
LAM=ph('lamb','dark_paneled_wood',c=(2.6,2.3,2.1),ru=.62,re=1.3,nf=1.5);MAD=ph('mad49','rosewood_veneer1',c=(.62,.44,.36),ru=.42,re=1.2,nf=.8);TAP=mat('tap49',T_+'tap_d.jpg','ph/tx/dirty_carpet_n.jpg',c=(1.25,1.2,1.2),ru=.95,re=.12,nf=.8,tipo=3)
LIN=ph('linho','rough_linen',c=(3.0,1.72,.98),ru=.9,re=.2,nf=1.,tipo=3);LIN=mat('linho2',None,'ph/tx/rough_linen_n.jpg',c=(.66,.62,.56),ru=.9,re=.2,nf=1.,tipo=3);RENDA=mat('renda',None,'ph/tx/floral_jacquard_n.jpg',c=(.52,.36,.14),ru=.35,me=.7,re=1.)
CHA=ph('chao49','herringbone_parquet',c=(.72,.50,.40),ru=.34,re=2.2,nf=.7);GES=mat('ges49',None,'ph/tx/white_plaster_rough_01_n.jpg',c=(.50,.44,.38),ru=.7,re=.3,nf=.8);CAPN=mat('capn','ph/tx/velour_velvet_d.jpg','ph/tx/velour_velvet_n.jpg',c=(.050,.040,.070),ru=.5,re=.5,tipo=3);MAR=ph('marm','marble_01',c=(.95,.92,.90),ru=.40,re=1.3,nf=.5);MARP=mat('marmp','ph/tx/dark_rock_d.jpg','ph/tx/leather_white_n.jpg',c=(.42,.42,.46),ru=.10,re=2.2,nf=.05)
TIJ=ph('tij49','brick_wall_006',c=(.40,.32,.30),ru=.9,re=.3,nf=1.5);BRASA=mat('brasa',None,'ph/tx/dark_rock_n.jpg',c=(1.,.20,.03),em=2.6);LENHA=ph('lenha','dark_wood',c=(.40,.26,.18),ru=.9,nf=1.6)
LUZ_=mat('luz49',c=(1.,.66,.34),em=4.2,tipo=2);CHAMA=mat('chama49',c=(1.,.56,.17),em=11.,tipo=2)
CON=ph('conc49','concrete_wall_008',c=(.66,.60,.58),ru=.9,re=.4,nf=1.6);CON2=ph('conc249','concrete_wall_008',c=(.52,.52,.58),ru=.8,re=.4,nf=1.2);AZJ=ph('azj','rectangular_facade_tiles_02',c=(.95,.66,.56),ru=.8,re=.9,nf=1.6);DEC=ph('deck49','plank_flooring_04',c=(1.1,.85,.68),ru=.5,re=1.,nf=1.3);JAZ=mat('jaz49',None,'ph/tx/leather_white_n.jpg',c=(.030,.045,.065),ru=.05,re=3.2,me=.30,nf=.03)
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
YJ=62.7   # altura dos olhos no 20o andar
def torre(x,z,l,w,h,t,rr,y0=-.4,e=36.):
    """prédio da cidade com janelas escaneáveis dos quatro lados e coisas no telhado"""
    m=CID[t];o=rr.random();a=rr.random();q=h-y0
    for O,U,n,c in(((x,y0,z),(l,0,0),(0,0,-1),l),((x,y0,z+w),(l,0,0),(0,0,1),l),((x,y0,z),(0,0,w),(-1,0,0),w),((x+l,y0,z),(0,0,w),(1,0,0),w)): quad(O,U,(0,q,0),m,(o,a,o+c/e,a-q/e),n)
    quad((x,h,z),(l,0,0),(0,0,w),LAJ,(0,0,3,3),(0,1,0));caixa((x-.25,h-.5,z-.25),(x+l+.25,h+.5,z+w+.25),CON2,4.);b=l*.3;caixa((x+b,h,z+b),(x+b+l*.35,h+rr.uniform(1.5,3.5),z+b+w*.3),CON2,4.)
    if rr.random()<.45: H_=h+rr.uniform(5,11);poe(*tubo3([(x+l*.7,h,z+w*.5),(x+l*.7,H_,z+w*.5)],.10,FER,5));poe(roda(ESF,0,.28,(x+l*.7,H_,z+w*.5)),VERM)
    if rr.random()<.30: s=rr.choice(NEO);yy=h*rr.uniform(.45,.8);hh=rr.uniform(4,9);caixa((x+l*.1,yy,z-.35),(x+l*.1+1.3,yy+hh,z-.1),PRT);[caixa((x+l*.1+.2,yy+.4+k*hh/4,z-.42),(x+l*.1+1.1,yy+.4+k*hh/4+hh/6,z-.36),s) for k in range(4)]
def planta(p,e=1.,n='potted_plant_02',yaw=0): obj(n,p,yaw=yaw,esc=e)
def predio():
    """fachada em z=0 virada para o sol, cidade em volta e a piscina lá embaixo"""
    rr=random.Random(4);H_=74.;P=3.2;XM=12.
    caixa((-XM,-.0,2.2),(XM,H_,12),CON2,4.)
    for y in np.arange(0,H_,P):
        k=int(round(y/P));perto=52<y<66
        caixa((-XM-.2,y,-.34),(XM+.2,y+.34,.45),CON,2.4);caixa((-XM-.2,y+.34,-.42),(XM+.2,y+.42,.45),CON,2.4)   # viga e pingadeira
        for x in np.arange(-XM,XM+.1,3.): caixa((x-.30,y+.42,-.22),(x+.30,y+P,.45),AZJ,1.6);caixa((x-.36,y+P-.22,-.27),(x+.36,y+P,.45),CON,2.)
        for j,x in enumerate(np.arange(-XM+1.5,XM,3.)):
            jan=abs(x)<1.51 and abs(y-60.8)<.5 or (abs(x)<1.51 and False);a,b,c,d=x-1.20,x+1.20,y+.42,y+P-.02
            if abs(y-60.8)<.5 and abs(x)<3.: continue
            u=rr.random();ac=u<.40
            for q0,q1 in(((a,c,.00),(a+.07,d,.16)),((b-.07,c,.00),(b,d,.16)),((a,c,.00),(b,c+.07,.16)),((a,d-.07,.00),(b,d,.16)),((x-.035,c,.02),(x+.035,d,.14)),((a,d-.75,.03),(b,d-.69,.13))): caixa(q0,q1,FERP,1.)
            if ac: t=rr.randrange(8);u0,v0=(t%4)/4+.004,(t//4)/2;quad((a,c,.62),(b-a,0,0),(0,d-c,0),JAN,(u0,v0+.498,u0+.242,v0+.004),(0,0,-1));[quad((s_,c,.05),(0,0,.57),(0,d-c,0),CON2,(0,0,.5,2),(n_,0,0)) for s_,n_ in((a,1),(b,-1))];quad((a,c+.0,.05),(b-a,0,0),(0,0,.57),MAD,(0,0,2,.5),(0,1,0))
            else:
                quad((a,c,.10),(b-a,0,0),(0,d-c,0),JAZ,(0,0,1.2,1.4),(0,0,-1))
            e=rr.random()
            if e<.34:   # sacada
                caixa((x-1.3,y+.30,-1.25),(x+1.3,y+.46,-.2),CON,2.);[poe(*tubo3([(q,y+.46,-1.18),(q,y+1.42,-1.18)],.011,FER,5)) for q in np.arange(x-1.24,x+1.26,.155)];[poe(*tubo3([(x+s_*1.24,y+h_,-1.18),(x+s_*1.24,y+h_,-.2)],.016,FER,5)) for s_ in(-1,1) for h_ in(.9,1.42)];poe(*tubo3([(x-1.26,y+1.44,-1.18),(x+1.26,y+1.44,-1.18)],.030,DOU if e<.1 else FERP,7));poe(*tubo3([(x-1.26,y+.56,-1.18),(x+1.26,y+.56,-1.18)],.014,FER,5))
                if perto: planta((x+.80,y+.46,-.75),.85,yaw=rr.random()*360)
                elif rr.random()<.6: poe(roda(lat([(0,.15),(.28,.20),(.30,.17)],10),0,1.,(x+.8,y+.46,-.75)),GUA);[poe(roda(ESF[::3],rr.random()*360,(.20,.26,.20),(x+.8+rr.uniform(-.13,.13),y+.95+rr.uniform(-.1,.2),-.75+rr.uniform(-.13,.13))),FOL2) for _ in range(4)]
            elif e<.52: obj('exterior_aircon_unit',(x-.42,y+.80,-.02),esc=1.) if (perto or y<14) else caixa((x-.8,y+.55,-.42),(x+.05,y+1.12,-.05),CON2)
    for x in(-XM+.55,XM-.55): poe(*tubo3([(x,0,-.36),(x,H_,-.36)],.07,FERP,8))
    # a janela dela, estourada: sai por aqui, com a sala acesa dentro
    for x0 in(-1.32,1.24): caixa((x0,61.2,-.14),(x0+.08,64.,.14),MAD)
    caixa((-1.32,64.-.08,-.14),(1.32,64.,.14),MAD);caixa((-1.45,61.1,-.30),(1.45,61.22,.14),CON,1.);caixa((-3.2,61.2,-.05),(-1.32,64.,.10),AZJ,1.6);caixa((1.32,61.2,-.05),(3.2,64.,.10),AZJ,1.6)
    quad((-1.5,60.8,2.1),(3.,0,0),(0,3.4,0),PAZ,(0,0,2,2.2),(0,0,-1));quad((-1.5,61.2,.1),(3,0,0),(0,0,2),CHA,(0,0,2,1.5),(0,1,0));quad((-1.5,64,.1),(3,0,0),(0,0,2),LUZ_,n=(0,-1,0));[quad((s*1.5,61.2,.1),(0,0,2),(0,2.8,0),PAZ,(0,0,1.4,2),(-s,0,0)) for s in(-1,1)]
    for s in(-1,1): v=cortinao(s,s*1.30,s*.98,0.,61.22,63.9,.22,4,s);poe(v,CORT)
    # deck e piscina iluminada
    a=.16
    for q0,q1 in(((-18,-.4,-3),(18,a,0)),((-18,-.4,-24),(18,a,-12)),((-18,-.4,-12),(-5,a,-3)),((5,-.4,-12),(18,a,-3))): caixa(q0,q1,DEC,2.4)
    for q0,q1 in(((-5.35,a,-3.30),(5.35,a+.07,-2.90)),((-5.35,a,-12.10),(5.35,a+.07,-11.70)),((-5.35,a,-12),(-4.95,a+.07,-3)),((4.95,a,-12),(5.35,a+.07,-3))): caixa(q0,q1,GRA,.9)
    for s in(-1,1):
        for z in np.arange(-11,-3,2.): caixa((s*4.93-.02,.02,z-.35),(s*4.93+.02,.10,z+.35),NCI)
        for z in(-4.6,-7.4,-10.2):
            x=s*7.4;caixa((x-.36,.42,z-.9),(x+.36,.58,z+.9),ESTO,.6);poe(roda(caixa((-.36,-.05,-.40),(.36,.09,.40),ESTO,.6,so=True),0,1.,(x,.78,z+1.05),pit=-42),ESTO);poe(roda(ESF,0,(.24,.07,.13),(x,.98,z+1.12)),COU);caixa((x-.40,.36,z-.95),(x+.40,.42,z+.95),MAD,1.);[caixa((x+u*.33-.03,.16,z+v*.8-.03),(x+u*.33+.03,.40,z+v*.8+.03),MAD) for u in(-1,1) for v in(-1,1)]
            for k in range(5): caixa((x-.30+k*.13,.581,z-.9),(x-.27+k*.13,.584,z+.9),COU) if z<-5 else None
            if z!=-7.4: poe(*tubo3([(x+s*.8,.16,z),(x+s*.8,2.7,z)],.032,MAD,9));poe(roda(lat([(0,1.45),(.44,.06),(.50,0)],16),0,1.,(x+s*.8,2.3,z)),ESTO if z>-8 else COU)
            else: obj('outdoor_table_chair_set_01',(x+s*2.3,a,z),yaw=70*s)
        for z in np.arange(-3.4,-12,-2.1): poe(roda(lat([(0,.05),(.42,.05),(.43,0)],9),0,1.,(s*5.75,a,z)),FERP);poe(roda(lat([(0,.055),(.10,.055)],9),0,1.,(s*5.75,a+.30,z)),LUZ_)
        for z in(-1.5,-13.2): obj('planter_box_02',(s*4.2,a,z),esc=1.2);[planta((s*4.2+dx,a+.25,z),1.0,yaw=dx*200) for dx in(-.35,.35)]
        for z in(-1.4,-13.5,-19.):
            x=s*(6.4+rr.random()*3);Q=suave([(x,.1,z),(x+.25*s,2.2,z),(x+.1*s,5.2,z)],20);poe(*tubo3(Q,np.linspace(.19,.10,20)*(1+.10*np.sin(np.arange(20)*2.6)),LENHA,9))
            for k in range(17):
                b=k*2.4+z;f=1. if k<9 else .62;e=Q[-1];L_=[e,e+np.array([math.cos(b)*.9,.55*f+.25*(f<1),math.sin(b)*.9]),e+np.array([math.cos(b)*2.1,-.55*f,math.sin(b)*2.1])];S_=suave(L_,14);d=np.array([-math.sin(b),0,math.cos(b)])
                poe(*tubo3(S_,np.linspace(.018,.004,14),FOL2,4))
                for i in range(1,13):
                    for g in(-1,1): lf=.52*math.sin(.35+i/13*2.6);A=S_[i];t_=(S_[i+1]-S_[i-1]);t_/=np.linalg.norm(t_);B_=A+(d*g*.86+t_*.42)*lf+np.array([0,-.30*lf,0]);w=t_*.035;n=np.cross(B_-A,t_);n/=np.linalg.norm(n)+1e-9;n=n if n[1]>0 else -n;poe(np.array([[*q,*n,0,0] for q in(A-w,A+w,B_)],np.float32).reshape(-1,3,8),FOL2)
    # jardim em volta: grama, caminho de pedra, cerca viva, postes acesos
    GR_=ph('grama49','leafy_grass',c=(.55,.85,.42),ru=.9,nf=1.4);PDR=ph('pedra49','cobblestone_floor_04',c=(.75,.70,.70),ru=.8,re=.6,nf=1.4)
    for s in(-1,1):
        quad((s*18 if s>0 else -46,-.05,-26),(28,0,0),(0,0,34),GR_,(0,0,14,17),(0,1,0));caixa((s*18.6-.5,-.4,-24),(s*18.6+.5,1.0,0),FOLV,1.2)
        for z in(-22.,-13.,-4.): poe(*tubo3([(s*17.2,a,z),(s*17.2,3.4,z)],.05,FERP,8));poe(roda(ESF,0,.22,(s*17.2,3.55,z)),LUZ_)
        for k in range(16): x=s*rr.uniform(20,42);z=rr.uniform(-24,2);poe(*tubo3([(x,0,z),(x,1.8,z)],.12,LENHA,6));[poe(roda(ESF,rr.random()*360,(rr.uniform(.8,1.5),rr.uniform(.7,1.2),rr.uniform(.8,1.5)),(x+rr.uniform(-.8,.8),2.4+rr.uniform(0,1.4),z+rr.uniform(-.8,.8))),FOLV) for _ in range(5)]
    quad((-18,a+.004,-24),(36,0,0),(0,0,5.5),PDR,(0,0,14,2.2),(0,1,0));caixa((-17,-.2,-25),(17,1.1,-24.2),FOLV,1.2);quad((-5.3,a+.004,-18.5),(10.6,0,0),(0,0,6.3),PDR,(0,0,4.2,2.5),(0,1,0))
    for i in range(26): x=-200+i*16+rr.uniform(-3,3);z=(-28.4,-29.8)[i%2];cor_=FAR if i%2 else VERM;caixa((x,-.2,z-.8),(x+4,.7,z+.8),(PRT,CON2,COU)[i%3]);caixa((x+.9,.7,z-.7),(x+3.1,1.25,z+.7),JAZ);[quad((x+4.02,.25,z+q),(0,0,.3),(0,.18,0),cor_,n=(1,0,0)) for q in(-.7,.4)];quad((x+(4.5 if i%2 else -5),-.40,z-.9),(4.5,0,0),(0,0,1.8),LUZF if i%2 else LAJ,n=(0,1,0))
    quad((-260,-.42,-300),(520,0,0),(0,0,480),ASF,(0,0,90,80),(0,1,0))
    for z in(-27.,-31.): quad((-200,-.40,z),(400,0,0),(0,0,.25),PEL,n=(0,1,0))
    for i in range(210):
        x=rr.uniform(-150,150);z=rr.uniform(-250,-38) if rr.random()<.74 else rr.uniform(-30,60)
        if abs(x)<24 and z>-36: x+=math.copysign(28,x)
        l=rr.uniform(8,16);w=rr.uniform(8,16);h=rr.uniform(12,56)*(1 if z>-120 else 1.4);h=min(h,30) if abs(x)<30 and z>-100 else h;h=min(h,9) if (x*-.80+z*-.56)/(math.hypot(x,z)*.977)>.95 else h;torre(x,z,l,w,h,rr.randrange(4),rr)
def corredor():
    """corredor do prédio até a porta dela (z=0) e o hall do outro lado"""
    X,Hh=1.35,2.9;quad((-X,0,-16),(2*X,0,0),(0,0,16),CHA,(0,0,1.7,10),(0,1,0));quad((-X,Hh,-16),(2*X,0,0),(0,0,16),GES,(0,0,1.4,8),(0,-1,0))
    for k in range(7): z0=-15.9+k*2.24;quad((-.72,.010,z0),(1.44,0,0),(0,0,2.22),TAP,(0,0,1,1),(0,1,0))
    for z in np.arange(-15.2,0,1.8): caixa((-X,Hh-.14,z-.09),(X,Hh,z+.09),MAD,1.)
    for s in(-1,1):
        n=(-s,0,0);quad((s*X,1.0,-16),(0,0,16),(0,Hh-1,0),PAZR,(0,0,27,3.2),n);quad((s*X,0,-16),(0,0,16),(0,1,0),LAM,(0,0,12.8,.8),n);caixa((s*X-.06,.95,-16),(s*X+.06,1.00,0),MAD,1.);caixa((s*X-.035,1.0,-16),(s*X+.035,1.03,0),DOU);caixa((s*X-.05,0,-16),(s*X+.05,.17,0),MAD,1.);caixa((s*X-.12,Hh-.17,-16),(s*X+.12,Hh,0),MAD,1.);caixa((s*X-.135,Hh-.20,-16),(s*X+.135,Hh-.17,0),DOU)
        for i,z in enumerate(np.arange(-14.5,-1,2.7)):
            if i%2==(s>0):
                caixa((s*X-.12,0,z-.60),(s*X+.12,2.32,z+.60),MAD,1.);caixa((s*X-.09,0,z-.47),(s*X+.13,2.17,z+.47),LAM,1.2);poe(roda(ESF,0,.036,(s*(X-.16),1.05,z-.36)),DOU);poe(*tubo3([(s*X,1.05,z-.36),(s*(X-.16),1.05,z-.36)],.012,DOU,7));poe(roda(ESF,0,(.01,.05,.05),(s*(X-.095),1.62,z)),DOU)
                for y0,y1 in((.2,.95),(1.15,2.05)): painel(z-.34,z+.34,y0,y1,s*(X-.09),n,DOU)
            else: arandela((s*X,1.78,z),n,(0,0,1.),1.);painel(z-.95,z+.95,1.16,2.52,s*X,n,MAD)
        z=-1.10 if s<0 else -4.9
    quadro_('fancy_picture_frame_01',(-X,1.62,-2.55),(1,0,0),1.25);quadro_('fancy_picture_frame_02',(X,1.72,-3.75),(-1,0,0),1.1)
    quad((-X,0,-16),(2*X,0,0),(0,Hh,0),PAZR,(0,0,4.5,4.9),(0,0,1));quadro_('fancy_picture_frame_02',(0,1.7,-15.98),(0,0,1),2.);arandela((-.95,1.8,-16),(0,0,1),(1.,0,0));arandela((.95,1.8,-16),(0,0,1),(1.,0,0))
    planta((-1.02,0,-.62),.80,'potted_plant_01',40);planta((1.0,0,-5.4),1.05,'potted_plant_01',160)
    for z in np.arange(-14.3,-.4,3.6):   # lustre pequeno de bronze e vidro
        poe(*tubo3([(0,Hh,z),(0,Hh-.16,z)],.010,DOU,7));poe(roda(lat([(0,.05),(.03,.17),(.05,.18),(.06,.17)],22),0,1.,(0,Hh-.27,z)),DOU);poe(roda(lat([(-.10,.0),(-.075,.09),(-.02,.155),(.03,.165)],22),0,1.,(0,Hh-.27,z)),LUZ_);[poe(anel((0,Hh-.27+q,z),r,.006,30,DOU,1),DOU) for q,r in((.03,.172),(-.05,.13))]
    a=.55;T=2.2   # parede da porta
    for x0,x1 in((-X,-a),(a,X)): quad((x0,1.,0),(x1-x0,0,0),(0,Hh-1,0),PAZR,(0,0,1.35,3.2),(0,0,-1));quad((x0,0.,0),(x1-x0,0,0),(0,1,0),LAM,(0,0,.64,.8),(0,0,-1));caixa((x0,.95,-.05),(x1,1.0,.0),MAD,1.);caixa((x0,1.,-.03),(x1,1.03,0),DOU);quad((x0,0,.12),(x1-x0,0,0),(0,Hh,0),PAZ,(0,0,.9,3.),(0,0,1))
    quad((-a,T,0),(2*a,0,0),(0,Hh-T,0),PAZR,(0,0,1.85,1.18),(0,0,-1))
    for x in(-a,a): s=1 if x>0 else -1;caixa((x-.10,0,-.08),(x+.10,T+.09,.16),MAD,1.);caixa((x-.13,0,-.10),(x+.13,.24,.16),MAD,1.);[caixa((x+q-.006,.24,-.092),(x+q+.006,T,-.08),DOU) for q in(-.05,0,.05)];caixa((x-.13,T,-.11),(x+.13,T+.20,.16),MAD,1.)
    caixa((-a-.09,T,-.08),(a+.09,T+.18,.16),MAD,1.);caixa((-a-.20,T+.18,-.13),(a+.20,T+.24,.18),MAD,1.);caixa((-a-.17,T+.165,-.115),(a+.17,T+.18,.16),DOU);caixa((-a,0,-.08),(a,.02,.14),DOU)
    arandela((-1.0,1.78,0),(0,0,-1),(1.,0,0),.9);arandela((1.0,1.78,0),(0,0,-1),(1.,0,0),.9)
    quad((-.50,.016,-1.15),(1.0,0,0),(0,0,.62),mat('capacho','ph/tx/dirty_carpet_d.jpg','ph/tx/dirty_carpet_n.jpg',c=(.85,.62,.42),ru=.9,tipo=3),(0,0,1,.6),(0,1,0))
    # hall de dentro: parece casa de verdade
    quad((-2,0,.12),(4,0,0),(0,0,4.4),CHA,(0,0,2.4,3),(0,1,0));quad((-2,Hh,.12),(4,0,0),(0,0,4.4),GES,(0,0,2,2),(0,-1,0));quad((-1.05,.010,.9),(2.1,0,0),(0,0,2.1),TAP,(0,0,1,1),(0,1,0))
    for s in(-1,1): n=(-s,0,0);quad((s*2,1.,.12),(0,0,4.4),(0,Hh-1,0),PAZ,(0,0,7.3,3.2),n);quad((s*2,0.,.12),(0,0,4.4),(0,1,0),LAM,(0,0,3.6,.8),n);caixa((s*2-.05,.95,.12),(s*2+.05,1.02,4.5),DOU);caixa((s*2-.12,Hh-.17,.12),(s*2+.12,Hh,4.5),MAD,1.)
    quad((-2,1.,4.5),(4,0,0),(0,Hh-1,0),PAZ,(0,0,6.7,3.2),(0,0,-1));quad((-2,0,4.5),(4,0,0),(0,1,0),LAM,(0,0,3.2,.8),(0,0,-1));caixa((-2,.95,4.45),(2,1.02,4.5),DOU);caixa((-2,Hh-.17,4.38),(2,Hh,4.5),MAD,1.)
    quadro_('fancy_picture_frame_02',(-.85,1.75,4.49),(0,0,-1),1.25);obj('ClassicConsole_01',(.75,0,4.2),yaw=0);obj('brass_vase_01',(.55,.80,4.2),esc=.8);obj('marble_bust_01',(1.05,.80,4.2));quadro_('ornate_mirror_01',(.78,1.92,4.49),(0,0,-1),1.35);arandela((0.02,1.85,4.5),(0,0,-1),(1.,0,0));arandela((-1.70,1.85,4.5),(0,0,-1),(1.,0,0));planta((-1.6,0,4.0),1.15,'potted_plant_01',90);obj('ArmChair_01',(-1.45,0,2.6),yaw=_yaw((1,0,0)),c=(1.5,.4,.4));obj('book_encyclopedia_set_01',(.30,.80,4.28),esc=.45)
    for z in(1.4,3.2): poe(*tubo3([(0,Hh,z),(0,Hh-.16,z)],.010,DOU,7));poe(roda(lat([(-.10,.0),(-.075,.09),(-.02,.155),(.03,.165)],22),0,1.,(0,Hh-.27,z)),LUZ_);poe(anel((0,Hh-.24,z),.172,.008,30,DOU,1),DOU)
def prato(p,r=.14):
    poe(roda(lat([(.0,r*.7),(.003,r*1.16),(.008,r*1.18),(.007,r*.9)],40),0,1.,p),DOU);p=(p[0],p[1]+.006,p[2]);poe(roda(lat([(.0,r*.55),(.004,r*.6),(.018,r),(.022,r),(.010,r*.62),(.008,0)],44),0,1.,p),LOU);poe(anel((p[0],p[1]+.021,p[2]),r*.985,.0022,44,DOU,1),DOU);poe(anel((p[0],p[1]+.0125,p[2]),r*.70,.0012,40,DOU,1),DOU)
TACAS=[];CRI2=mat('aro',c=(.8,.86,.92),ru=.08,me=.6,re=1.6)
CRI=mat('crist49','k49/t/vidro.a.png',c=(.75,.82,.90),ru=.05,me=.5,re=2.2)
def taca3(p,v=1.): poe(anel((p[0],p[1]+.21,p[2]),.034,.0009,30,CRI2,1),CRI2);TACAS.append(roda(lat([(0,.034),(.004,.032),(.008,.005),(.09,.004),(.10,.018),(.13,.037),(.17,.040),(.21,.034)],28),0,1.,p));v and poe(roda(lat([(.104,.017),(.13,.0385),(.165,.0408),(.166,0)],28),0,1.,p),VIN)
def garrafa(p,m,rot,h=1.):
    poe(roda(lat([(0,.030),(.004,.037),(.19,.037),(.225,.030),(.245,.015),(.315,.0135),(.318,.016),(.330,.016),(.331,0)],24),0,h,p),m);poe(roda(lat([(.055,.0376),(.14,.0376)],24),0,h,p),rot);poe(roda(lat([(.268,.0150),(.332,.0170),(.3325,0)],20),0,h,p),COU)
def lareira(z0=5.9):
    """lareira de mármore na parede direita, com lenha em brasa; frente em -x"""
    X=3.2;f=X-.42
    for s in(-1,1): z=z0+s*.72;caixa((f,0,z-.15),(X,1.14,z+.15),MAR,1.1);caixa((f-.04,0,z-.19),(X,.16,z+.19),MAR,1.1);caixa((f-.04,1.02,z-.18),(X,1.14,z+.18),MAR,1.1);[caixa((f-.012,.22,z+q-.012),(f,.96,z+q+.012),DOU) for q in(-.07,0,.07)]
    caixa((f-.02,.92,z0-.60),(X,1.16,z0+.60),MAR,1.1);poe(roda(ESF,0,(.03,.085,.16),(f-.03,1.04,z0)),DOU);[poe(roda(ESF,0,(.02,.03,.09),(f-.026,1.04,z0+s*.27)),DOU) for s in(-1,1)];caixa((f-.12,1.16,z0-1.02),(X,1.22,z0+1.02),MARP,1.);caixa((f-.09,1.13,z0-.98),(X,1.16,z0+.98),DOU)
    quad((X-.03,0,z0-.6),(0,0,1.2),(0,.95,0),TIJ,(0,0,1.,.8),(-1,0,0));[quad((f+.02,0,z0+s*.57),(X-f,0,0),(0,.95,0),TIJ,(0,0,.4,.8),(0,0,-s)) for s in(-1,1)];caixa((f-.45,.0,z0-1.0),(X,.045,z0+1.0),MARP,1.)
    for k,(x,y,a,r) in enumerate(((X-.16,.15,.36,.055),(X-.28,.14,.34,.050),(X-.21,.24,.30,.045),(X-.20,.31,.22,.036))): d=(-1)**k*.10;poe(*tubo3(suave([(x+d,y,z0-a),(x,y+.02,z0),(x-d,y+.01,z0+a)],10),r*(1+.08*np.sin(np.arange(10)*2.2)),LENHA,9))
    rb=random.Random(3);[poe(roda(ESF,rb.random()*360,(.035,.02,.035),(X-rb.uniform(.08,.36),.075,z0+rb.uniform(-.38,.38))),BRASA) for _ in range(46)]
    for s in(-1,1): poe(*tubo3(suave([(f+.02,.05,z0+s*.30),(f-.02,.20,z0+s*.30),(f-.02,.40,z0+s*.30)],8),.012,DOU,7));poe(roda(ESF,0,.032,(f-.02,.43,z0+s*.30)),DOU);poe(*tubo3([(f+.0,.10,z0+s*.30),(X-.1,.10,z0+s*.30)],.012,FER,6))
    obj('mantel_clock_01',(X-.22,1.22,z0),yaw=_yaw((-1,0,0)),esc=1.5);obj('marble_bust_01',(X-.22,1.22,z0+.78),yaw=_yaw((-1,0,0))+20,esc=.95);obj('brass_vase_01',(X-.20,1.22,z0-.80),esc=.62);[ (poe(roda(lat([(0,.045),(.012,.04),(.02,.012),(.13+.05*k,.010),(.14+.05*k,.028),(.15+.05*k,.028)],16),0,1.,(X-.22,1.22,z0+q)),DOU),vela((X-.22,1.37+.05*k,z0+q),.13)) for k,q in((0,-.52),(1,-.36),(1,.36),(0,.52))]
    quadro_('fancy_picture_frame_02',(X,2.18,z0),(-1,0,0),1.75)
XE=-3.2;ZE=(3.0,5.2);YE=(1.0,2.35)   # espelho na parede da esquerda
ZJ=7.2;ZL=5.9
def sala():
    rr=random.Random(5);X,ZF,Hh=3.2,ZJ,3.5;quad((-X,0,-1.8),(2*X,0,0),(0,0,ZF+1.8),CHA,(0,0,3.6,5.),(0,1,0));quad((-X,Hh,-1.8),(2*X,0,0),(0,0,ZF+1.8),GES,(0,0,3,4.4),(0,-1,0));quad((-X,1,-1.8),(2*X,0,0),(0,Hh-1,0),PAZ,(0,0,10.7,4.17),(0,0,1));quad((-X,0,-1.8),(2*X,0,0),(0,1,0),LAM,(0,0,5,.8),(0,0,1))
    for x in(-1.6,0,1.6): caixa((x-.10,Hh-.17,-1.8),(x+.10,Hh,ZF),MAD,1.)
    for z in np.arange(-.6,7.2,1.5): caixa((-X,Hh-.17,z-.10),(X,Hh,z+.10),MAD,1.)
    for s in(-1,1):
        n=(-s,0,0);quad((s*X,1.0,-1.8),(0,0,ZF+1.8),(0,Hh-1,0),PAZ,(0,0,15,4.17),n);quad((s*X,0,-1.8),(0,0,ZF+1.8),(0,1.,0),LAM,(0,0,7.2,.8),n);caixa((s*X-.06,.95,-1.8),(s*X+.06,1.0,ZF),MAD,1.);caixa((s*X-.035,1.,-1.8),(s*X+.035,1.03,ZF),DOU);caixa((s*X-.05,0,-1.8),(s*X+.05,.18,ZF),MAD,1.);caixa((s*X-.16,Hh-.34,-1.8),(s*X+.16,Hh-.17,ZF),MAD,1.);caixa((s*X-.18,Hh-.37,-1.8),(s*X+.18,Hh-.34,ZF),DOU)
    a,b,y0,y1=-1.4,1.4,.30,2.85
    for O,U,V,uv in(((-X,1.,ZF),(X+a,0,0),(0,Hh-1,0),(0,0,3.0,4.17)),((b,1.,ZF),(X-b,0,0),(0,Hh-1,0),(0,0,3.0,4.17)),((a,y1,ZF),(b-a,0,0),(0,Hh-y1,0),(0,0,4.67,1.08))): quad(O,U,V,PAZ,uv,(0,0,-1))
    for O,U,V,uv in(((-X,0,ZF),(X+a,0,0),(0,1,0),(0,0,1.44,.8)),((b,0,ZF),(X-b,0,0),(0,1,0),(0,0,1.44,.8)),((a,0,ZF),(b-a,0,0),(0,y0,0),(0,0,2.2,.25))): quad(O,U,V,LAM,uv,(0,0,-1))
    for x0,x1 in((-X,a),(b,X)): caixa((x0,.95,ZF-.06),(x1,1.0,ZF),MAD,1.);caixa((x0,1.,ZF-.035),(x1,1.03,ZF),DOU);caixa((x0,0,ZF-.05),(x1,.18,ZF),MAD,1.)
    caixa((-X,Hh-.34,ZF-.16),(X,Hh-.17,ZF),MAD,1.);caixa((-X,Hh-.37,ZF-.18),(X,Hh-.34,ZF),DOU)
    for x in(a,b): caixa((x-.09,y0,ZF-.10),(x+.09,y1+.05,ZF+.25),MAD,1.)
    for y in(y0,y1): caixa((a-.09,y-.09,ZF-.12),(b+.09,y+.09,ZF+.25),MAD,1.)
    for x in(-.47,.47): caixa((x-.022,y0,ZF+.04),(x+.022,y1,ZF+.10),MAD,1.)
    caixa((a,2.25,ZF+.045),(b,2.29,ZF+.095),MAD,1.)
    quad((a,y0,ZF+.07),(b-a,0,0),(0,y1-y0,0),VID,n=(0,0,-1),vidro=True)
    for i in range(130):   # a cidade lá fora
        z=rr.uniform(26,190);x=rr.uniform(-1,1)*(18+z*.75);h=rr.uniform(-26,2)+(z>70)*rr.uniform(0,16);torre(x,z,rr.uniform(6,13),rr.uniform(6,12),h,rr.randrange(4),rr,-62.,30.)
    poe(*tubo3([(-1.95,3.03,ZF-.20),(1.95,3.03,ZF-.20)],.03,DOU,10));caixa((-1.92,3.02,ZF-.34),(1.92,3.13,ZF),MAD,1.);caixa((-1.95,3.13,ZF-.37),(1.95,3.16,ZF),DOU);caixa((-1.93,3.0,ZF-.35),(1.93,3.02,ZF),DOU);bando(np.linspace(-1.86,1.86,4),3.02,ZF-.31,CORT)
    for s in(-1,1): arandela((s*2.02,1.95,ZF),(0,0,-1),(1.,0,0),1.1);painel(1.78*s,3.04*s,1.16,3.0,ZF,(0,0,-1),MAD)
    quadro_('fancy_picture_frame_02',(2.62,1.95,ZF),(0,0,-1),1.12);quadro_('hanging_picture_frame_03',(-2.62,2.05,ZF),(0,0,-1),1.5);quadro_('fancy_picture_frame_01',(-2.62,1.38,ZF),(0,0,-1),.78)
    # espelho grande, aparador e velas
    moldura((-X+.02,sum(YE)/2,sum(ZE)/2),ZE[1]-ZE[0],YE[1]-YE[0],(1,0,0),(0,0,1),ESM);caixa((-X,.80,3.1),(-X+.40,.86,5.1),MARP,1.);[poe(roda(lat([(0,.030),(.05,.018),(.40,.030),(.62,.020),(.80,.036)],12),0,1.,(-X+.32,0,z)),MAD) for z in(3.2,5.0)]
    for z in(3.25,3.42,4.78,4.95): vela((-X+.18,.86,z),.10+.05*(z%.3))
    obj('brass_pot_02',(-X+.2,.86,4.1),esc=.8);arandela((-X,1.75,5.62),(1,0,0),(0,0,1.),1.);arandela((-X,1.75,2.55),(1,0,0),(0,0,1.),1.)
    # mesa posta
    toalha((0,3.6),2.32,.94,.766,.50,LIN)
    for s in(-1,1): prato((s*.42,.767,3.80));[caixa((s*.42+q,.768,3.70),(s*.42+q+.012,.773,3.92),PRTA) for q in(-.215,.205,.235)];gx=s*.42 if s>0 else -.70;gy=.790 if s>0 else .769;poe(roda(caixa((-.055,0,-.075),(.055,.010,.075),CORT,.4,so=True),s*14,1.,(gx,gy,3.80 if s>0 else 3.86)),CORT);poe(anel((gx,gy+.008,3.80 if s>0 else 3.86),.030,.006,20,DOU,2),DOU)
    taca3((-.60,.767,3.62));taca3((-.64,.767,3.48),0);taca3((.72,.767,3.70),0);garrafa((-.33,.767,3.40),PRT,ESTO)
    poe(roda(lat([(0,.07),(.012,.065),(.02,.015),(.08,.022),(.12,.012),(.20,.012),(.21,.03)],20),0,1.,(-.98,.767,3.62)),DOU)
    for q in(-.16,0,.16): poe(*tubo3(suave([(-.98,.96,3.62),(-.98+q*.6,.95,3.62),(-.98+q,1.03,3.62)],12),.009,DOU,8));poe(roda(lat([(0,.012),(.012,.026),(.02,.02)],16),0,1.,(-.98+q,1.03,3.62)),DOU);vela((-.98+q,1.045,3.62),.15+.03*(q==0),1.15)
    prato((-.10,.767,3.80),.17)
    for k in range(6): b_=(-.10+.085*math.cos(k*1.05),.806+.012*(k%2),3.80+.075*math.sin(k*1.05));poe(roda(ESF,k*40+20,(.062,.026,.036),b_),PAOM);poe(roda(ESF,k*40+20,(.049,.0125,.0255),(b_[0],b_[1]+.0165,b_[2])),MIO);[poe(roda(ESF[::4],k*50+j*77,(.006,.003,.004),(b_[0]+.028*math.cos(j*2.1+k),b_[1]+.033,b_[2]+.014*math.sin(j*2.1+k))),FOL2) for j in range(5)]
    for k in range(3): q=(.20+.055*k,.786,3.70+.03*(k%2));poe(roda(lat([(-.018,.004),(-.012,.022),(.004,.027),(.018,.015),(.04,.004),(.055,.003)],16),0,1.,q),ALHO)
    obj('croissant',(.33,.767,3.42),yaw=30,esc=.8)
    poe(roda(lat([(0,.04),(.05,.05),(.12,.028),(.15,.034)],22),0,1.,(.86,.767,3.45)),LOU)
    for k in range(9):
        b=k*.785;q=(.86+.075*math.cos(b)*(k<8),1.0+.03*(k%3),3.45+.075*math.sin(b)*(k<8));poe(*tubo3([(.86,.88,3.45),q],.004,FOL2,5));poe(roda(ESF,0,(.026,.028,.026),q),PET)
        for j in range(3): poe(roda(lat([(-.022,.010),(-.008,.024+.004*j),(.010,.026+.005*j),(.020-.004*j,.022+.007*j)],12),k*30+j*40,1.,q,pit=6*j),PET)
        poe(roda(ESF[::3],b*57,(.040,.004,.018),(q[0]+.03*math.cos(b),q[1]-.05,q[2]+.03*math.sin(b))),FOL2)
    for s in(-1,1): obj('GreenChair_01',(s*.42,-.02,4.60),yaw=0,esc=(.86,1.16,1.),c=(3.4,.42,.62))
    for s in(-1,1): obj('GreenChair_01',(s*1.72,0,3.55),yaw=_yaw((-s,0,0)),esc=(.86,1.1,1.),c=(3.4,.42,.62))
    roupeiro_capa((-2.30,0,6.05));planta((-2.78,0,6.72),1.45,'potted_plant_01',70)
    # resto do apartamento
    lareira(ZL);obj('Sofa_01',(2.35,0,.9),yaw=-90);quad((-2.05,.012,2.05),(4.1,0,0),(0,0,4.1),TAP,(0,0,1,1),(0,1,0))
    obj('vintage_cabinet_01',(X-.30,0,3.15),yaw=_yaw((-1,0,0)));obj('vintage_grandfather_clock_01',(2.95,0,4.55),yaw=-90);obj('GothicCabinet_01',(-X+.52,0,1.2),yaw=_yaw((1,0,0)));obj('ArmChair_01',(2.0,0,4.9),yaw=_yaw((-1,0,0))+40,c=(1.5,.35,.38)) if 0 else None
    for k,(z,e) in enumerate(((2.55,1.),(3.7,.9))): obj('book_encyclopedia_set_01',(X-.30,1.02,z),yaw=_yaw((-1,0,0)),esc=e)
    obj('Chandelier_03',(0,Hh-.05,3.7),esc=1.05,pula=('glass',));[poe(roda(x_[1],0,1.05,(0,Hh-.05,3.7)),BULB) for x_ in gltf('Chandelier_03') if 'glass' in x_[0]];[chama((.36*math.cos(k*.698)*1.05,Hh-.05-.60*1.05,3.7+.36*math.sin(k*.698)*1.05),.5) for k in range(0)]

predio();fecha('queda');corredor();fecha('corredor');sala();fecha('sala')

_co=np.random.default_rng(5).random((4,160))
def coroa_(u,p=(0,-7.2)):
    """coroa de água que sobe no impacto: lâminas com pontas que caem"""
    if u<=0 or u>1.25: return []
    R=[]
    for q,(vy,vr,r0,at) in enumerate(((5.0,1.5,.35,0.),(3.4,2.7,.5,.05),(6.4,.55,.16,.14))):
        t=u-at
        if t<=0: continue
        n=160;a=np.linspace(0,2*np.pi,n+1);b=_co[q%4];b=np.convolve(np.r_[b[-4:],b,b[:4]],[.1,.25,.3,.25,.1],'same')[4:-4];b=np.r_[b,b[0]];b=(b-b.min())/(b.max()-b.min());pt=.35+.65*b**2;hh=np.maximum(.0,(vy*t-4.9*t*t))*pt;k=np.linspace(0,1,16)[:,None];r=r0+vr*t*(.55+.45*k)+.10*k*k*pt;Y=-.02+hh*k**.8;w=.03*np.sin(a*23+k*7+u*9);P=np.stack([p[0]+(r+w)*np.cos(a),Y,p[1]+(r+w)*np.sin(a)],-1);R.append((malha(P,np.stack([np.tile(a*2,(16,1)),np.repeat(k*3,n+1,1)],-1),None,so=True),ESPU))
    return R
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
