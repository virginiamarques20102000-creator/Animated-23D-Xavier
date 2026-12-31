"""lugar61.py — a laje no Rio a 50 graus: morro, praia, baía, morro de pedra, e os bichos (metros, y para cima; +z = mar)"""
from lugar52 import *
from scipy.interpolate import PchipInterpolator as Pch
F=np.float32;T1='k61/t/';SEA=-46.;_r1=np.random.default_rng(61)
SOLD=np.array((-.30,.60,.74));SOLD/=np.linalg.norm(SOLD)      # direção do sol, atrás dele e no alto
PRE_=[mat(f'pre{k}',T1+f'pre{k}.jpg',T1+f'pre{k}_n.jpg',T1+f'pre{k}_r.png',c=(1.05,1.,.98),ru=1.,re=1.1,nf=1.) for k in range(4)]
CLC=mat('clc',T1+'calc.jpg',T1+'calc_n.jpg',c=(1.,.98,.95),ru=.7,re=.6);ARE=ph('are','coast_sand_01',c=(2.5,2.35,2.05),ru=.95,nf=1.3);SED=mat('sed',T1+'seda.jpg',T1+'seda_n.jpg',c=(1.,.98,.95),ru=.75,re=.4,nf=1.);CIZ=mat('ciz',T1+'cinza.jpg',T1+'cinza_n.jpg',c=(1.1,1.08,1.05),ru=.95,nf=1.6);CIE=mat('cie',T1+'cinza.jpg',T1+'cinza_n.jpg',c=(.30,.28,.28),ru=.95,nf=1.6)
PENA=mat('pena',T1+'pena.jpg',c=(.95,1.,1.1),ru=.8,tipo=11);PEN2=mat('pen2',T1+'pena.jpg',c=(.38,.40,.50),ru=.8,tipo=11);PEVE=mat('peve',c=(.08,.36,.30),ru=.30,tipo=11);PERO=mat('pero',c=(.42,.16,.40),ru=.30,tipo=11);BICO=mat('bico',c=(.10,.09,.11),ru=.5,tipo=11);PATA=mat('pata',c=(.88,.26,.24),ru=.8,tipo=11);BRC=mat('brc',c=(.95,.93,.90),ru=.8,tipo=11);OVE=mat('ove',c=(1.,.80,.74),ru=.3,tipo=11);IRV=mat('irv',c=(.95,.05,.03),ru=.3,tipo=11);PRT=mat('prt',c=(.02,.015,.02),ru=.3,tipo=11)
CAR1=mat('car1',c=(.80,.46,.17),ru=.8,tipo=11);CAR2=mat('car2',c=(.95,.76,.50),ru=.8,tipo=11);LIN1=mat('lin1',c=(.92,.36,.40),ru=.35,tipo=11);BRR=mat('brr',T1+'cinza.jpg','ph/tx/dark_rock_n.jpg',c=(1.,.17,.015),em=11.);BRF=mat('brf',None,'ph/tx/dark_rock_n.jpg',c=(.10,.05,.045),ru=.8,em=.0)
MAR=mat('mar61',None,'k61/t2/agua_n.png',c=(.006,.085,.115),ru=.13,re=1.6,nf=.55);VEG=ph('veg','leafy_grass',c=(.24,.36,.15),ru=.95,nf=2.2);PDR=ph('pdr','rock_face_03',c=(.62,.56,.52),ru=.85,nf=1.8);MNT=ph('mnt','aerial_grass_rock',c=(.36,.43,.36),ru=.97,nf=2.);ASF6=ph('asf6','concrete_wall_008',c=(.20,.20,.22),ru=.8,nf=.8)
PSO=[ph('pso0','grey_plaster_02',c=(.92,.87,.83),ru=.95,re=.3,nf=.9),ph('pso1','grey_plaster_02',c=(.52,.50,.50),ru=.24,re=2.4,nf=.6)];CMT=ph('cmt','rough_plasterbrick_05',c=(1.,.97,.93),ru=.9,nf=1.4);VID6=mat('vid6',c=(.05,.08,.11),ru=.08,re=1.8);ISO=mat('iso',None,'ph/tx/white_plaster_rough_01_n.jpg',c=(.75,.10,.08),ru=.7,nf=.5);PIP=mat('pip',c=(.05,.45,.85),ru=.25,re=1.);PIA=mat('pia',None,'k61/t2/agua_n.png',c=(.03,.38,.50),ru=.05,re=2.2,nf=.20);FERR=ph('ferr','rusty_metal_02',c=(.8,.55,.45),ru=.8,me=.3);TOL=[mat(f'tol{i}','ph/tx/rough_linen_d.jpg','ph/tx/rough_linen_n.jpg',c=c,ru=.85) for i,c in enumerate(((2.3,.35,.30),(.35,1.4,2.2),(2.5,1.9,.35),(.5,1.7,.6)))]
BAF=ph('baf','red_brick_plaster_patch_02',c=(1.12,1.0,.95),ru=.95,nf=1.6);RBO=[ph(f'rbo{i}',t,c=q,ru=.95,nf=1.3) for i,(t,q) in enumerate((('rough_plasterbrick_05',(1.15,1.08,1.)),('worn_plaster_wall',(1.25,1.15,.95)),('plastered_wall_04',(1.05,.72,.42)),('plastered_wall_04',(.50,.80,.86)),('plastered_wall_04',(1.0,.52,.46)),('worn_plaster_wall',(1.5,1.45,1.35))))];ZIF=ph('zif','rusty_corrugated_iron',c=(1.1,.9,.8),ru=.8,nf=1.5);ZI2=ph('zi2','corrugated_iron_02',c=(1.6,1.6,1.6),ru=.5,re=1.,me=.3,nf=1.5)
# fantasma: não aparece, só faz sombra (a nuvem)
SOM=mat('som',c=(0,0,0),tipo=20)
def cima(v): v[...,3:6]*=-1 if v[...,4].mean()<0 else 1;return v
def rui(x,z,s=0.): return .5*np.sin(x*.9+s)*np.cos(z*.8+s*2)+.28*np.sin(x*2.1+z*1.7+s)+.16*np.sin(x*4.3-z*3.9+s*3)+.08*np.sin(x*9.1+z*8.3)
sms=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
orla=lambda x:150+.0022*np.minimum(np.abs(x),520.)**2
def alt(x,z):
    d=orla(x)-z;h=38*sms(45,150,d)+.22*np.maximum(0,d-150);mo=h*np.exp(-(x/85.)**2);vd=105*np.exp(-(((x+330)/120.)**2+((z+30)/110.)**2))+85*np.exp(-(((x-350)/130.)**2+((z+60)/120.)**2))+130*np.exp(-(((x+60)/220.)**2+((z+420)/130.)**2))
    return SEA+.9+np.where(d<27,-2.5,0)+(mo+vd)*sms(44,70,d)+(1.6*rui(x*.07,z*.07)+.6*rui(x*.3,z*.3,2))*sms(50,90,d)
def ani(n,p,e,yaw=0.,**k):
    c=(n,str(k))
    if c not in _anc: _anc[c]=obj(n,(0,0,0),so=True,**k)
    for v,m in _anc[c]: poe(roda(v,yaw,e,p),m)
_anc={}
def morro(c,prof,s,m,uv=(6,4),nz=.10,n=110,ex=(1.,1.)):
    """montanha de pedra a partir do perfil (y,r)"""
    P=np.array(prof,float);t=np.linspace(0,1,70);y=np.interp(t,np.linspace(0,1,len(P)),P[:,0]);r=np.interp(t,np.linspace(0,1,len(P)),P[:,1]);a=np.linspace(0,2*np.pi,n+1);Y,A=np.meshgrid(y,a,indexing='ij');R=r[:,None]*(1+nz*(rui(np.cos(A)*3+s,np.sin(A)*3+Y*.02,s)+.5*rui(np.cos(A)*9+s,np.sin(A)*9+Y*.05,s+1)));v=malha(np.stack([c[0]+R*np.cos(A)*ex[0],Y,c[1]+R*np.sin(A)*ex[1]],-1),np.stack([A/6.283*uv[0],t[:,None]*uv[1]+0*A],-1),None,so=True);q=((v[...,0]-c[0])*v[...,3]+(v[...,2]-c[1])*v[...,5]).mean();v[...,3:6]*=1 if q>0 else -1;poe(v,m)
def janela(x,y,z,w,h,lado=-1,quem=0):
    """janela de alumínio com vidro escuro, na face z"""
    e=.05*lado;cx((x-.05,y-.05,min(z,z+e)),(x+w+.05,y+h+.05,max(z,z+e)),CMT if quem%3 else CERC);cx((x,y,min(z,z+e*1.3)),(x+w,y+h,max(z,z+e*1.3)),VID6);cx((x+w/2-.02,y,min(z,z+e*1.7)),(x+w/2+.02,y+h,max(z,z+e*1.7)),GRD)
def casas():
    """o morro inteiro: casas empilhadas, caixas d'água, antenas, varais e gatos de luz"""
    r=np.random.default_rng(14);M=[BAF,BAF,BAI,*RBO,BAF];k=0
    for gz in np.arange(-150,104,6.4):
        for gx in np.arange(-122,123,7.):
            x=gx+r.uniform(-1.6,1.6);z=gz+r.uniform(-1.2,1.2);y=float(alt(np.array(x),np.array(z)))
            if abs(x)<8.6 and -8.6<z<7.2: continue
            if y<SEA+4.5 or r.random()<.06: continue
            w,d=r.uniform(4.6,6.6),r.uniform(4.4,5.8);n=int(r.choice([1,2,2,3]));h=n*2.6+r.uniform(0,.3);top=y+h
            if z>0 and abs(x)<62: top=min(top,-1.9-.17*max(0,z-5)-(.8 if abs(x)<12 else 0));h=top-y
            if z<-6 and abs(x)<14: top=min(top,y+5.2);h=top-y
            if h<1.2: continue
            m=M[int(r.integers(len(M)))];k+=1;cx((x-w/2,y-4,z-d/2),(x+w/2,top,z+d/2),m,2.6 if m not in(BAI,BAF) else (1.35 if m==BAI else 2.1));tt=r.random()
            if tt<.45: poe(roda(caixa((-w/2-.25,0,-d/2-.3),(w/2+.25,.07,d/2+.3),ZIN,1.6,so=True),0,1.,(x,top+.12,z),r.uniform(-4,4),r.uniform(-3,3)),(ZIF if tt<.10 else ZI2 if tt<.26 else TELH))
            else:   # laje com mureta
                cx((x-w/2-.1,top,z-d/2-.1),(x+w/2+.1,top+.12,z+d/2+.1),CMT)
                for a,b in(((x-w/2,z-d/2),(x+w/2,z-d/2+.12)),((x-w/2,z+d/2-.12),(x+w/2,z+d/2)),((x-w/2,z-d/2),(x-w/2+.12,z+d/2)),((x+w/2-.12,z-d/2),(x+w/2,z+d/2))): cx((a[0],top,a[1]),(b[0],top+.55,b[1]),BAF if r.random()<.6 else m,1.9)
                if r.random()<.6: poe(roda(rev([(0,.42),(.62,.52),(.66,.55),(.80,.30),(.84,0)],14),0,1.15,(x+r.uniform(-1,1),top+.12,z+r.uniform(-1,1))),CXA)
                if r.random()<.35:
                    xs=np.linspace(-w*.4,w*.4,5)
                    for i,q in enumerate(xs): poe(quad((x+q-.22,top+.75,z),(.42,0,0),(0,.62,0),TOL[(i+k)%4],(0,0,.6,.8),(0,0,-1),so=True),TOL[(i+k)%4])
            if r.random()<.4: poe(roda(rev([(0,.0),(.02,.20),(.09,.36),(.10,.36),(.03,.0)],14),r.uniform(-30,30),1.,(x-w*.3,top+.75,z-.4),50),GRD);poe(*tubo3([(x-w*.3,top,z-.4),(x-w*.3,top+.8,z-.4)],.02,GRD,5))
            pe=max(1,int(h/2.6))
            for s in(-1,1):
                if (z>0)==(s>0) and abs(x)<30 and z<30 and 0: continue
                for a in range(pe):
                    for q in(-.27,.20):
                        if r.random()<.74: janela(x+q*w-.35,top-1.75-a*2.6,z+s*d/2,r.uniform(.8,1.15),.95,s,int(r.integers(9)))
    # postes e fios
    P=[(-13,9),(-9,-13),(14,8),(13,-14),(-30,14),(31,17),(-17,34),(22,42)];Q=[]
    for x,z in P: y=float(alt(np.array(x),np.array(z)));h=2.6-.06*max(0,z);Q.append(np.array((x,h,z)));poe(*tubo3([(x,y-1,z),(x,h+.5,z)],.13,CMT,8));cx((x-.8,h,z-.05),(x+.8,h+.1,z+.05),CERC)
    t=np.linspace(0,1,18)
    for i,j in((0,1),(2,3),(0,4),(2,5),(4,6),(5,7),(1,3),(6,7)):
        for k_ in range(4): o=np.array((-.7+k_*.45,.12,0));A,B_=Q[i]+o,Q[j]+o;poe(*tubo3(A+(B_-A)*t[:,None]-np.array([0,1,0])*(np.sin(t*np.pi)*(1.1+.25*k_))[:,None],.016,K7P,4))
def cidade():
    x=np.linspace(-760,760,230);z=np.concatenate([np.linspace(-620,-160,30),np.linspace(-150,170,130),np.linspace(180,760,40)]);X,Z=np.meshgrid(x,z);Y=alt(X,Z);d=orla(X)-Z;Y=np.where(d<-4,SEA-6,Y);poe(cima(malha(np.stack([X,Y,Z],-1),np.stack([X*.11,Z*.11],-1),None,so=True)),VEG)
    xs=np.linspace(-515,515,420)
    def faixa(d0,d1,y0,y1,m,e,n=8,rug=0.):
        u=np.linspace(0,1,n);U,XX=np.meshgrid(u,xs,indexing='ij');D=d0+(d1-d0)*U;Zz=orla(XX)-D;Yy=y0+(y1-y0)*U+rug*rui(XX*.4,Zz*.4);poe(cima(malha(np.stack([XX,Yy,Zz],-1),np.stack([XX*e,D*e],-1),None,so=True)),m)
    faixa(-9,27,SEA-.55,SEA+1.15,ARE,.16,26,.10);faixa(26.9,34,SEA+1.22,SEA+1.26,CLC,.13);faixa(34,43,SEA+1.02,SEA+1.02,ASF6,.12);faixa(43,46,SEA+1.2,SEA+1.2,CMT,.2)
    r=np.random.default_rng(8)
    for fi,d0 in enumerate((53,76,100,126,154,186)):
        x=-505.
        while x<505:
            w=r.uniform(12,20);xc=x+w/2;zc=float(orla(xc))-d0-r.uniform(-1,2);hl=float(alt(np.array(xc),np.array(zc)))-SEA
            if hl<9 and abs(xc)>(66 if fi else 40): h=r.uniform(16,34)*(1.+.12*fi)*(.55 if abs(xc)<80 else 1);m=PRE_[int(r.integers(4))];dp=r.uniform(12,16);b=caixa((-w/2,0,-dp/2),(w/2,h,dp/2),m,1.,so=True);P=b[...,:3];N=np.abs(b[...,3:6]);b[...,6]=np.where(N[...,2]>.5,P[...,0],P[...,2])/16+.5;b[...,7]=-P[...,1]/23;b[...,6:8]*=np.where(N[...,1:2]>.5,.02,1);ya=-math.degrees(math.atan(.0044*xc));poe(roda(b,ya*1.,1.,(xc,SEA+hl-1,zc)),m);poe(roda(caixa((-w*.22,h,-dp*.25),(w*.15,h+3,dp*.2),CMT,1.,so=True),ya,1.,(xc,SEA+hl-1,zc)),CMT)
            x+=w+r.uniform(2,6)
    # pedra famosa na boca da baía, morrinho ao lado, serra ao fundo, ilhas e barcos
    morro((150,690),[(SEA-4,125),(-20,112),(20,98),(62,84),(98,66),(124,44),(138,24),(144,9),(145,0)],1.3,PDR,(7,4),.055,130,(1.,1.15));morro((45,640),[(SEA-4,120),(-30,98),(-8,74),(10,48),(18,22),(20,0)],4.,MNT,(9,3),.10,110,(1.15,.9));morro((290,860),[(SEA-4,170),(-10,130),(30,82),(52,40),(60,0)],7.,MNT,(9,3),.12);morro((-420,980),[(SEA-4,210),(0,150),(60,92),(96,40),(108,0)],9.,MNT,(9,3),.12);morro((-250,760),[(SEA-4,70),(-34,52),(-22,24),(-19,0)],3.,MNT,(6,2),.14)
    for k,(z0,h0,x0) in enumerate(((1700,150,0),(2350,280,300),(3050,430,-200))):
        X,U=np.meshgrid(np.linspace(-3400,3400,260),np.linspace(0,1,22));q=X*.0021+k*7;H_=h0*(.45+.55*np.abs(np.sin(q*1.3))**1.4+.30*np.sin(q*3.1+k)+.14*np.sin(q*7.3)+.07*np.sin(q*17));Y=SEA-5+np.maximum(6,H_)*U**1.2+8*rui(X*.02,U*9,k)*U*(1-U);poe(cima(malha(np.stack([X,Y,z0+U*420],-1),np.stack([X*.006,U*4],-1),None,so=True)),MNT)
    A,B_,C_=np.array((48.,21,640)),np.array((150.,146,690)),np.array((-30.,SEA+8,420));t=np.linspace(0,1,24)
    for a,b in((A,B_),): poe(*tubo3(a+(b-a)*t[:,None]-np.array([0,1,0])*(np.sin(t*np.pi)*7)[:,None],.28,K7P,4));p=a+(b-a)*.55-[0,8.4,0];cx(p-[3,3,2],p+[3,0,2],CAN[0])
    for i in range(14):
        x,z=r.uniform(-260,300),r.uniform(235,560);s=r.uniform(.8,1.5);cx((x-3*s,SEA-.2,z-1*s),(x+3*s,SEA+.9*s,z+1*s),CAN[0])
        if i%2: poe(np.array([[[x-.3,SEA+1,z,0,0,-1,0,0],[x-.3,SEA+10*s,z,0,0,-1,0,1],[x+4*s,SEA+1.4,z,0,0,-1,1,0]]],F),CAN[0])
        else: cx((x-1.5*s,SEA+.9*s,z-.7*s),(x+1.2*s,SEA+2.*s,z+.7*s),VID6)
    # guarda-sóis na areia
    for i in range(70):
        x=r.uniform(-230,230);dd=r.uniform(7,24)
        if abs(x-12)<9 and dd<20: continue
        sol_praia((x,SEA-.55+(dd+9)/36*1.7,float(orla(x))-dd),i,r.uniform(-9,9))
def sol_praia(p,i=0,rol=0.,e=1.):
    a=np.linspace(0,2*np.pi,9);V=[[],[]]
    for j in range(8):
        q=[(0,2.45,0),(1.15*math.cos(a[j]),1.98,1.15*math.sin(a[j])),(1.15*math.cos(a[j+1]),1.98,1.15*math.sin(a[j+1]))];n=(math.cos((a[j]+a[j+1])/2)*.4,.92,math.sin((a[j]+a[j+1])/2)*.4);V[j%2].append([[*k,*n,0,0] for k in q])
    poe(roda(np.array(V[0],F),0,e,p,0,rol),COL5[i%5]);poe(roda(np.array(V[1],F),0,e,p,0,rol),CAN[0] if i%3 else COL5[(i+2)%5]);poe(roda(tubo3([(0,-.2,0),(0,2.45,0)],.022,GRD,6)[0],0,e,p,0,rol),GRD)
LX,LZ0,LZ1=4.3,-4.4,3.7   # tamanho da laje
def laje(mol):
    P=PSO[mol];u=np.linspace(-LX,LX,90);w=np.linspace(LZ0,LZ1,90);X,Z=np.meshgrid(u,w);poe(cima(malha(np.stack([X,.012*rui(X*1.1,Z*1.1)-.010,Z],-1),np.stack([X*.52,Z*.52],-1),None,so=True)),P)
    cx((-LX-.1,-7,LZ0-.1),(LX+.1,-.03,LZ1+.1),BAF,2.1)
    # mureta de tijolo com capa de cimento; na frente (z-) fica aberto para a câmera
    for a,b in(((-LX,LZ1-.14),(LX,LZ1)),((-LX,LZ0),(-LX+.14,LZ1)),((LX-.14,LZ0),(LX,LZ1))): cx((a[0],-.03,a[1]),(b[0],.56,b[1]),BAF,2.1);cx((a[0]-.03,.56,a[1]-.03),(b[0]+.03,.62,b[1]+.03),CMT,1.)
    for x in(-LX+.12,LX-.12,1.55):   # colunas esperando o próximo andar
        z=LZ1-.12;cx((x-.11,-.03,z-.11),(x+.11,1.05,z+.11),CMT,1.)
        for q in((-.07,-.07),(.07,-.07),(-.07,.07),(.07,.07)): poe(*tubo3([(x+q[0],1.,z+q[1]),(x+q[0]*1.1,1.55,z+q[1]),(x+q[0]*1.6+.03,1.95+q[0],z+q[1]*1.4)],.0085,FERR,6))
    # caixa d'água na base de tijolo
    cx((2.35,-.02,1.75),(3.75,.95,3.1),BAF,2.1);cx((2.28,.95,1.68),(3.82,1.05,3.17),CMT);poe(roda(rev([(0,.46),(.10,.50),(.62,.60),(.66,.64),(.70,.64),(.80,.40),(.86,.12),(.88,0)],40),0,1.18,(3.05,1.05,2.42)),CXA);poe(*tubo3([(3.05,1.12,1.85),(3.05,1.12,1.62),(3.05,.15,1.62),(3.6,.10,1.62)],.028,CAN[0],9))
    # varal
    for x in(-3.9,-1.35): poe(*tubo3([(x,0,2.9),(x,2.12,2.9)],.03,FERR,8))
    t=np.linspace(0,1,16);P_=np.array((-3.9,2.08,2.9))+np.array((2.55,0,0))*t[:,None]-np.array([0,.10,0])*np.sin(t*np.pi)[:,None];poe(*tubo3(P_,.005,K7P,5))
    # piscininha, isopor, cadeira, antena, vasos, bola
    c=(-2.75,0,.55);a=np.linspace(0,2*np.pi,49)
    for i,y in enumerate((.07,.20,.33)): poe(*tubo3(np.stack([c[0]+.86*np.cos(a),y+0*a,c[2]+.86*np.sin(a)],1),.078,(PIP,CAN[0],PIP)[i],14))
    cx((1.95,0,-.35),(2.62,.36,.10),ISO,1.);cx((1.92,.36,-.38),(2.65,.44,.13),ISO,1.);obj('plastic_monobloc_chair_01',(2.75,0,1.0),yaw=-160);obj('potted_plant_01',(3.72,.0,-.6),esc=1.2);obj('potted_plant_04',(-3.75,.0,1.95),esc=2.6);obj('potted_plant_02',(3.75,.0,.35),esc=1.1);obj('cardboard_box_01',(3.6,0,-1.6),yaw=25);obj('pot_enamel_01',(2.25,.44,-.14),yaw=30)
    poe(roda(rev([(0,.0),(.03,.22),(.10,.38),(.14,.44),(.15,.44),(.05,.0)],30),-25,1.,(-3.95,1.15,-.9),58),GRD);poe(*tubo3([(-4.2,.6,-.9),(-4.1,1.0,-.9),(-3.95,1.18,-.9)],.025,FERR,7))
    casas();cidade();guarda(('laje','lajem')[mol])
def roupas(T,ven=1.):
    """varal com toalhas ao vento"""
    R=[]
    for k,(x,w,h) in enumerate(((-3.62,.52,.85),(-2.95,.44,.62),(-2.38,.50,.92),(-1.76,.40,.55))):
        U,V=np.meshgrid(np.linspace(0,1,14),np.linspace(0,1,14));z=2.9+ven*V**1.3*(.10*np.sin(T*2.3+U*4+k)+.05*np.sin(T*4.1+U*7+V*5+k*2)-.05);R.append((malha(np.stack([x+U*w,2.03-V*h+.02*np.sin(U*6),z],-1),np.stack([U*.6,V*.9],-1),None,so=True),TOL[k]))
    return R
def mar(T):
    a,b,c,d=-2600,60,2600,3900;e=.075;v=quad((a,SEA,b),(c-a,0,0),(0,0,d-b),MAR,(a*e+T*.05,b*e-T*.09,c*e+T*.05,d*e-T*.09),(0,1,0),so=True);return [(v,MAR)]
HC=95.
def pipas(T,f=1.):
    """pipas no céu do morro"""
    R=[]
    for k,(x,y,z,e) in enumerate(((-6.5,8.4,15,1.0),(5.6,11.2,21,1.15),(-1.5,15.5,34,1.3),(11,8.,30,1.2))):
        p=np.array((x+1.3*math.sin(T*.7*f+k*2),y+.7*math.sin(T*1.1*f+k),z));ro=22*math.sin(T*1.3*f+k*1.7);a=[(0,.75,0),(.62,.12,.10),(0,-.75,0),(-.62,.12,.10)];v=np.zeros((4,3,8),F)
        for i,(A,B_) in enumerate(((0,1),(1,2),(2,3),(3,0))): v[i,0,:3]=(0,.12,0);v[i,1,:3]=a[A];v[i,2,:3]=a[B_]
        v[...,5]=-1
        for i in range(2): R.append((roda(v[i::2],0,e,p,-18,ro),COL5[(k+i*2)%5]))
        w=v.copy();w[...,:3]=w[...,:3]*1.09;w[...,2]+=.02;R.append((roda(w,0,e,p,-18,ro),PRT));t=np.linspace(0,1,22);c,q=math.cos(math.radians(ro)),math.sin(math.radians(ro));b=p+e*np.array((q*.75,-c*.75,0));R.append((tubo3(b+np.stack([.32*np.sin(t*9-T*5+k)*t+.8*t,-2.6*t,0*t],1),.045*(1.1-t),COL5[(k+1)%5],5)[0],COL5[(k+1)%5]));j=np.array((x*2.2,-3,z+16.));R.append((tubo3(p+(j-p)*t[:,None]-np.array([0,1,0])*(np.sin(t*np.pi)*1.2)[:,None],.008,CAN[0],3)[0],CAN[0]))
    return R
def raioN(a,R,s=0.,k=1.): return R*(1+k*(.10*np.sin(a*5+s)+.06*np.sin(a*11-s*2)+.035*np.sin(a*23+s*3)))
def sombra(R,n=None,s=0.,T=0.):
    """nuvem como tampa do sol: círculo de sombra no chão (raio R em volta dele), cortado pela reta n.q>s"""
    if R<=.05: return []
    of=SOLD*(HC/SOLD[1]);a=np.linspace(0,2*np.pi,181)[:-1];c=np.zeros(2);D=np.stack([np.cos(a),np.sin(a)],1);r=raioN(a,R,T*.1)
    if n is not None:
        n=np.array(n,float);n/=np.linalg.norm(n);c=n*max(0.,s+min(40.,R*.5));q=-(D@n);l=(c@n-s);g=np.where(q>1e-3,l/np.maximum(q,1e-3),1e9);g=g*(1+0*a);r=np.minimum(r,g)
    P=c+D*r[:,None]
    if n is not None: t_=P@np.array([-n[1],n[0]]);bo=np.abs(P@n-s)<.02+.001*R;P=P+(n[None]*(.10*np.sin(t_*2.1)+.06*np.sin(t_*5.3+1)+.03*np.sin(t_*11))[:,None])*bo[:,None]
    Q=np.stack([P[:,0]+of[0],np.full(180,HC),P[:,1]+of[2]],1);C_=np.array([c[0]+of[0],HC,c[1]+of[2]]);v=np.zeros((180,3,8),F);v[:,0,:3]=C_;v[:,1,:3]=Q;v[:,2,:3]=np.roll(Q,-1,0);v[...,4]=-1;return [(v,SOM)]
# ================= coisas que acontecem
PCI=(-2.75,0,.55)
def agua_(T,nivel=.33,ferve=0.):
    """água da piscininha: ondula e borbulha"""
    if nivel<.04: return []
    r=np.linspace(0,.84,26);a=np.linspace(0,2*np.pi,61);Q,A=np.meshgrid(r,a,indexing='ij');X,Z=Q*np.cos(A),Q*np.sin(A);h=.006*np.sin(X*9+T*3)*np.cos(Z*8-T*2.4)+ferve*(.030*np.sin(X*23+T*19)*np.sin(Z*21-T*23)+.022*np.sin(X*41-T*31+Z*37))*(1-(Q/.84)**4);R=[(cima(malha(np.stack([PCI[0]+X,nivel+h,PCI[2]+Z],-1),np.stack([X*.8+T*.05,Z*.8],-1),None,so=True)),PIA)]
    for i in range(int(46*min(1,ferve))):
        q=_b61[i];u=(T*(1.6+1.5*q[3])+q[0])%1;b=q[1]**.5*.78;j=int(T*(1.6+1.5*q[3])+q[0]);an=(q[2]+j*.37)*6.283;e=.018+.050*q[0]*u;R.append((roda(ESF,0,(e,e*.8,e),(PCI[0]+b*math.cos(an),nivel+.02+.05*u,PCI[2]+b*math.sin(an))),PIA))
    return R
_b61=np.random.default_rng(4).random((80,4));OVC=mat('ovc',c=(.96,.95,.92),ru=.28,re=1.);OVB=mat('ovb',c=(.62,.34,.12),ru=.5,re=.5);OVG=mat('ovg',c=(1.,.52,.02),ru=.12,re=1.5)
def ovo(T,T0,p,e=1.):
    """ovo cai do céu e frita no chão da laje; T0 = hora que bate"""
    p=np.array(p,float);u=T-T0
    if u<0: q=p+[0,.045-9*u*.9 if u>-.6 else 9,0];return [(roda(roda(ESF,0,(.036*e,.047*e,.036*e)),T*500,1.,q,T*300),OVC)]
    k=1-(1-min(1,u/.22))**3;r=np.linspace(0,1,22);a=np.linspace(0,2*np.pi,73);Q,A=np.meshgrid(r,a,indexing='ij');Rr=.150*e*k*Q*(1+.16*np.sin(A*3+1)+.10*np.sin(A*5+2)+.05*np.sin(A*11));f=min(1,max(0,u-.15)*1.5);bo=.004*f*np.sin(Rr*170+T*17)*np.sin(A*9+T*13)*(Q>.35);h=.020*e*(1-Q**5)+bo+.012*f*np.exp(-((Q-.90)/.08)**2)*(1+np.sin(A*17+T*9));X,Z=Rr*np.cos(A),Rr*np.sin(A);R=[(cima(malha(np.stack([p[0]+X,p[1]+h+.002,p[2]+Z],-1),np.stack([X,Z],-1),None,so=True)),OVC)]
    b=cima(malha(np.stack([p[0]+X*(1+.05*f),p[1]+.0025+0*X,p[2]+Z*(1+.05*f)],-1),np.stack([X,Z],-1),None,so=True));R.append((b,OVB));w=1+.14*math.sin(u*30)*math.exp(-u*7);g=p+[.02*e,.022*e,.01*e];R.append((roda(ESF,0,(.052*e*k/w**.5,.030*e*w,.052*e*k/w**.5),g),OVG))
    for i in range(int(16*f)):
        q=_b61[i];z=(T*(2+2*q[3])+q[0])%1;an=q[2]*6.283;d=.05+.09*q[1];s=.010*e*(z if z<.85 else 0)+.0005;R.append((roda(ESF,0,s,p+[d*e*math.cos(an),.020*e,d*e*math.sin(an)]),OVC))
    return R
AVB=mat('avb',c=(.93,.94,.96),ru=.25,re=1.1,em=.30);AVV=mat('avv',c=(.04,.07,.10),ru=.08,re=1.6);AVC=mat('avc',c=(.55,.58,.62),ru=.35,me=.4,re=1.)
def aviao(T,p,yaw=0.,pit=0.,rol=0.,e=1.,torto=0.):
    """avião de passageiro (nariz em +z), molinho de brisa"""
    z=np.linspace(-1,1,40);r=.105*np.clip(1-np.maximum(0,(z-.72)/.28)**2.2,0,1)**.5*np.clip(1-np.maximum(0,(-z-.35)/.68)**1.6*.86,.05,1)+.001;y=.10*np.maximum(0,-z-.35)**1.5+torto*.10*np.sin(z*3.+T*4)*np.abs(z);x=torto*.08*np.sin(z*2.6+T*3.1)
    C_=np.stack([x,y,z],1);R=[(tubo3(C_,r,AVB,24)[0],AVB)]
    def asa(P,Q,c0,c1,h0,h1,m):   # chapa fina entre raiz P e ponta Q
        P,Q=np.array(P,float),np.array(Q,float);t=np.linspace(0,1,14)[:,None];a=np.linspace(0,2*np.pi,21)[None];c=c0+(c1-c0)*t;h=h0+(h1-h0)*t;up=np.array([0,1.,0]) if abs(Q[1]-P[1])<abs(Q[0]-P[0]) else np.array([1.,0,0]);B0=P+(Q-P)*t;be=np.sin(t*2+T*5)*torto*.05*t;G_=B0[:,None]+np.array([0,0,1.])*(np.cos(a)*c/2)[...,None]+up*(np.sin(a)*h/2*(1-.6*np.cos(a))/1.2+be)[...,None];v=malha(G_,np.zeros((14,21,2)),None,so=True);ce=(P+Q)/2;n=v[...,3:6];q=((v[...,:3]-np.interp(0,[0],[0])-ce)*n*up).sum(-1).mean();v[...,3:6]*=1 if q>0 else -1;R.append((v,m))
    for s in(-1,1):
        asa((s*.07,-.04,.12),(s*1.02,.06,-.36),.40,.12,.045,.012,AVB);asa((s*.02,.10,-.86),(s*.36,.14,-1.02),.20,.09,.02,.008,AVB)
        q=np.linspace(-.13,.13,8);R.append((tubo3(np.stack([0*q+s*.36,0*q-.065,q+.10],1),.046*np.array([.8,1,1,1,.95,.85,.7,.5]),AVC,16)[0],AVC));R.append((tubo3([(s*.36,-.065,.226),(s*.36,-.065,.232)],[.036,.030],AVV,14)[0],AVV))
        for i in range(17): zz=.58-i*.066;R.append((roda(ESF,0,(.006,.011,.010),(np.interp(zz,z,x)+s*.1005,np.interp(zz,z,y)+.022,zz)),AVV))
        R.append((roda(ESF,0,(.030,.018,.040),(s*.035,.052,.865)),AVV))
    asa((np.interp(-.85,z,x),.09,-.80),(np.interp(-1,z,x),.44,-1.02),.30,.14,.02,.010,COL5[3]);return [(roda(v,yaw,e,p,pit,rol),m) for v,m in con_(R,.004)]
# ================= o baseado gigante
def _eixo(d):
    d=np.array(d,float);d/=np.linalg.norm(d);u=np.cross(d,[0,1,0]);u=u/np.linalg.norm(u) if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]);return d,u,np.cross(u,d)
rbj=lambda s:.020+.072*np.clip(s/1.65,0,1)**.62
def casca(v,e):
    """casca virada para dentro: vira o contorno preto"""
    w=v.copy();c=np.cross(w[:,1,:3]-w[:,0,:3],w[:,2,:3]-w[:,0,:3]);q=(c*w[:,:,3:6].sum(1)).sum(1)>0;w[q]=w[q][:,::-1];w[...,:3]+=w[...,3:6]*e;return w
def bomba(p,d,L,aceso=1.,torce=0.,T=0.,cz=.05):
    """p = ponta da boca, d = direção, L = quanto sobrou; aceso 0..1; torce = pontinha enrolada (antes de acender)"""
    d,u,w=_eixo(d);p=np.array(p,float);s=np.linspace(0,L,60);r=rbj(s)*(1+.030*np.sin(s*23)+.02*np.sin(s*51+1));O=.012*np.sin(s*7.)[:,None]*u+.010*np.sin(s*5.+1)[:,None]*w;C_=p+s[:,None]*d+O;R=[(tubo3(C_,r,SED,28,1.4,2.)[0],SED)];e=C_[-1];re=r[-1]
    fim=np.linspace(0,1,5);R.append((tubo3(p-d*.001+fim[:,None]*d*.09,np.full(5,rbj(0)*1.03),CER6,16)[0],CER6))   # piteira
    if torce>0:   # ponta aberta, cheia de folha verde
        t=np.linspace(0,1,5);R.append((tubo3(e-d*.02+t[:,None]*d*.035,re*np.array([1.,1.03,1.05,1.05,.96]),SED,26,1.,1.)[0],SED));h=np.random.default_rng(5)
        for i in range(46):   # folhas saindo pela boca do papel
            g=i*2.39996;q=re*.98*math.sqrt((i+.5)/46);k=u*math.cos(g)+w*math.sin(g);b=e+k*q-d*.005;l=.055+.050*h.random();f=e+k*(q*1.35+.012)+d*l;R.append((tubo3([b,(b+f)/2+k*.006,f],[.010,.017,.003],VRD if i%3 else VR2,7)[0],VRD if i%3 else VR2))
    else:
        t=np.linspace(0,1,7);R.append((tubo3(e-d*.035+t[:,None]*d*.05,np.full(7,re*1.012),CIE,26,1.,1.)[0],CIE));q=np.linspace(0,1,9);R.append((tubo3(e+q[:,None]*d*(.025+cz),re*np.sqrt(np.clip(1-q**2.4,0,1))*.96+.0005,BRR if aceso>.35 else BRF,26,2.,2.)[0],BRR if aceso>.35 else BRF))
        a=_r1.permutation(1)*0;gg=np.linspace(0,6.283,15)[:-1]
        for i,g in enumerate(gg): b=e+d*(.012+.012*math.sin(i*5))+(u*math.cos(g)+w*math.sin(g))*re*.90;R.append((roda(ESF,0,(.014+.006*math.sin(i*3),.012,.014),b),CIZ))
    R.append((casca(R[0][0],.0045),G3CON));return R,e+d*.03
VRD=mat('vrd',c=(.22,.42,.10),ru=.95,re=.2);VR2=mat('vr2',c=(.36,.50,.16),ru=.95,re=.2);CER6=mat('cer6',T1+'seda.jpg',c=(.88,.55,.22),ru=.7,re=.4);G3CON=None
def con_(R,e=.004):
    """contorno preto de desenho"""
    o=[]
    for v,m in R: o.append((casca(v,e),G3CON))
    return R+o
_e=lambda p,r,m,pit=0.,yaw=0.,rol=0.:(roda(ESF,yaw,r,p,pit,rol),m)
def tubg(P,r,m,n=14): return (tubo3(suave(P,18),np.interp(np.linspace(0,1,18),np.linspace(0,1,len(r)),r),m,n,3.,3.)[0],m)
def pombo(T,p,yaw=0.,fase=0.,e=1.,olho=.5,bico=0.,rol=0.,pit=0.,asa=0.,baba=1.,vira=0.):
    """pombo chapado; olha para +x com yaw 0; fase = passo"""
    hb=.045*(lambda u:(u*4 if u<.25 else 1-(u-.25)/.75))((fase/math.pi)%1.)-.02;R=[_e((0,.20,0),(.175,.112,.108),PENA,0,0,14),tubg([(.08,.22,0),(.15+hb*.5,.29,0),(.185+hb,.375,0)],(.098,.068,.048),PEVE)]
    h=np.array((.20+hb,.405,0));H=[_e((0,0,0),(.056,.052,.050),PEN2),tubg([(.040,-.004,0),(.075,-.010,0),(.100,-.026,0)],(.018,.012,.003),BICO,9),_e((.050,.010,0),(.016,.011,.016),BRC)]+([tubg([(.040,-.016,0),(.070,-.026-.03*bico,0),(.088,-.036-.04*bico,0)],(.013,.009,.003),BICO,8)] if bico>.05 else [])
    for s in(-1,1): H+=[_e((.018,.014,s*.043),(.021,.021,.012),OVE),_e((.021,.012,s*.052),(.012,.012,.006),IRV),_e((.023,.012,s*.057),(.0055,.0055,.003),PRT)];pl=ESF[(ESF[...,1].mean(1)>-.15*0+(1-2*olho)*-.6)].copy();H.append((roda(pl,0,(.0245,.0245,.0165),(.018,.014,s*.0435)),PEN2))
    R+=[(roda(v,vira,1.,h),m) for v,m in H]
    for s in(-1,1):
        t=np.linspace(0,1,14);U,V=np.meshgrid(t,np.linspace(-1,1,10));lw=.075*np.sin(np.clip(U*.93+.07,0,1)*np.pi)**.6*(1-.35*U);x=.11-.34*U;y=.235+V*lw-.05*U;z=s*(.108-.055*U-.02*V*V+asa*.25*(1-V)*.3);aq=abs(asa)>.2;an=asa*.95
        if aq: ww_=U;x=.02-.05*ww_+V*.078*(1-.55*ww_**2)-.17*ww_**2;y=.265+.36*ww_*math.sin(an)+.012*(1-V*V);z=s*(.07+.40*ww_*max(.12,math.cos(an)))
        w=malha(np.stack([x,y,z],-1),np.stack([U*2.2,V*.8],-1),None,so=True);w[...,3:6]*=s if w[...,5].mean()*s*s>0 else -s;w[...,3:6]*=np.sign((w[...,5]*s).mean());R.append((w,PENA))
        u=fase+(0 if s>0 else math.pi);sx=.055*math.cos(u);sy=.045*max(0,-math.sin(u));q=(.01,.115,s*.045);k=(-.01+sx*.5,.065+sy,s*.047);f=(.005+sx,.010+sy,s*.050);R.append((tubo3([q,k,f],[.013,.009,.008],PATA,8)[0],PATA))
        for a in(-.5,0,.5): R.append((tubo3([f,(f[0]+.052*math.cos(a),.006+sy,f[2]+.052*math.sin(a))],[.008,.004],PATA,6)[0],PATA))
        R.append((tubo3([f,(f[0]-.03,.006+sy,f[2])],[.008,.004],PATA,6)[0],PATA))
    U,V=np.meshgrid(np.linspace(0,1,8),np.linspace(-1,1,9));w=cima(malha(np.stack([-.13-.17*U,.185-.055*U-.012*V*V,V*(.045+.035*U)],-1),np.stack([U,V*.5],-1),None,so=True));b=w.copy();b[...,1]-=.012;b[...,3:6]*=-1;R+=[(w,PEN2),(b,PEN2)]
    return [(roda(v,yaw,e,p,pit,rol),m) for v,m in con_(R,.0032)]
def cao(T,p,yaw=0.,e=1.):
    """caramelo deitado, de língua de fora, na brisa; olha para -z com yaw 0"""
    rs=.012*math.sin(T*2.4);n=math.sin(T*1.1)*6;ab=math.sin(T*11);R=[tubg([(0,.17,.62),(.01,.19+rs,.35),(0,.20+rs,.08),(0,.26,-.10)],(.10,.150+rs,.155+rs,.105),CAR1,20),tubg([(0,.25,-.05),(0,.36,-.17)],(.10,.085),CAR1,16),tubg([(.02,.10,-.02),(0,.16,-.14)],(.12,.09),CAR2,14)]
    for s in(-1,1): R+=[tubg([(s*.11,.14,.0),(s*.13,.06,-.12),(s*.12,.035,-.42)],(.062,.045,.036),CAR1,12),_e((s*.12,.034,-.44),(.046,.034,.055),CAR2),tubg([(s*.13,.13,.52),(s*.20,.12,.36),(s*.20,.04,.28)],(.10,.085,.045),CAR1,14),_e((s*.21,.034,.20),(.045,.033,.085),CAR2)]
    q=np.linspace(0,1,8);w=math.sin(T*7)*.12;R.append(tubg([(0,.17,.68),(.08+w*.4,.20,.82),(.16+w,.30,.90),(.17+w*1.4,.40,.88)],(.040,.034,.026,.010),CAR1,10))
    H=[_e((0,0,0),(.100,.095,.105),CAR1),tubg([(0,-.012,-.06),(0,-.030,-.14),(0,-.034,-.205)],(.062,.050,.042),CAR2,14),_e((0,-.008,-.240),(.026,.020,.018),PRT),_e((0,-.072,-.13),(.036,.018+.003*ab,.080),CAR2),tubg([(.0,-.066,-.18),(.012,-.082,-.235),(.018,-.150+.012*ab,-.235)],(.024,.028,.020),LIN1,10)]
    for s in(-1,1): H+=[_e((s*.040,.030,-.086),(.024,.023,.016),OVE),_e((s*.040,.027,-.098),(.013,.013,.007),IRV),_e((s*.040,.027,-.104),(.006,.006,.003),PRT),(roda(ESF[ESF[...,1].mean(1)>-.10],0,(.028,.027,.021),(s*.040,.031,-.086)),CAR1),tubg([(s*.070,.070,.01),(s*.125,.075,.0),(s*.140,-.030,-.01)],(.034,.040,.012),CAR1,10)]
    R+=[(roda(v,8*math.sin(T*.7),1.,(0,.45,-.24),4,n),m) for v,m in H];return [(roda(v,yaw,e,p),m) for v,m in con_(R,.0045)]
def galao(p,rot=0.):
    """galão de mate"""
    return [(roda(v,rot,1.,p),m) for v,m in((rev([(0,.0),(.0,.135),(.02,.145),(.40,.145),(.44,.12),(.47,.06),(.50,.055),(.505,0)],26),LAT6),(rev([(.13,.147),(.30,.147)],26),COL5[2]),(tubo3([(0,.06,-.14),(0,.05,-.185)],.014,GRD,7)[0],GRD))]
LAT6=mat('lat6','ph/tx/metal_plate_02_d.jpg','ph/tx/metal_plate_02_n.jpg',c=(1.7,1.7,1.75),ru=.32,me=.6,re=1.5,nf=.4)
def cinzas(T=0.,abre=0.,sobe=0.,e=1.,olha=(0,0),boca=0.):
    """montinho de cinza que ainda é ele: dois olhos vermelhos e um par de chinelos"""
    u=np.linspace(0,1,40);a=np.linspace(0,2*np.pi,61);U,A=np.meshgrid(u,a,indexing='ij');h=.30*(1+.12*sobe)*np.exp(-(U*1.75)**2*1.3)*(1-U**6);Rr=.47*U*(1+.07*np.sin(A*3+1)+.05*np.sin(A*7));X,Z=Rr*np.cos(A),Rr*np.sin(A)*.85;Y=h*(1+.10*rui(X*9,Z*9))+.010*rui(X*30,Z*30)*(1-U)-.004+.006*sobe*math.sin(T*3);R=[(cima(malha(np.stack([X,Y,Z],-1),np.stack([X*1.3,Z*1.3],-1),None,so=True)),CIZ)]
    if abre>.02:
        for s in(-1,1):
            c=np.array((s*.082,.175+.02*sobe,-.150));k=abre;R+=[_e(c,(.052,.050*k,.036),OVE),_e(c+[olha[0]*.018,olha[1]*.014*k,-.026],(.026,.026*k,.016),IRV),_e(c+[olha[0]*.022,olha[1]*.017*k,-.038],(.012,.012*k,.007),PRT),_e(c+[0,.024*k+.010,.004],(.060,.030,.040),CIZ)]
        if boca>.03: R.append(_e((0,.085,-.262),(.045,.030*boca,.018),PRT))
    return [(roda(v,0,e,(0,0,0)),m) for v,m in R]
def chinelo_(p,yaw=0.,rol=0.,pit=0.):
    t=np.linspace(0,1,26);a=t*2*np.pi;C_=np.stack([.048*np.cos(a)*(1+.16*np.sin(a)),0*a,.128*np.sin(a)],1);U=np.array([0,.0,.022]);R=[]
    G=np.stack([C_*[0,1,0]+[0,.0,0],C_,C_+[0,.024,0],C_*[.96,1,.98]+[0,.026,0],C_*[0,1,0]+[0,.026,0]]);v=malha(G,np.zeros((5,26,2)),None,so=True);n=v[...,3:6];cc=v[...,:3]-F([0,.013,0]);v[...,3:6]*=np.sign((n*cc*F([1,6,1])).sum(-1).mean());R.append((v,CHZ))
    for s in(-1,1): R.append((tubo3(suave([(0,.028,.072),(s*.020,.060,.035),(s*.042,.030,-.020)],10),.0062,CHA2,7)[0],CHA2))
    return [(roda(v,yaw,1.,p,pit,rol),m) for v,m in con_(R,.0025)]
CHZ=mat('chz',c=(.03,.22,.80),ru=.6,tipo=11);CHA2=mat('cha2',c=(1.,.74,.05),ru=.6,tipo=11)
import gente3d as _g3;G3CON=_g3.CONV
laje(0);laje(1);_anc.clear();poe(quad((0,-900,0),(.1,0,0),(0,0,.1),CMT,so=True),CMT);guarda('alto')
