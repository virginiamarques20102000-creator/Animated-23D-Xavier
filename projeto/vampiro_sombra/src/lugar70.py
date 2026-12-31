"""lugar61.py — a laje no Rio a 50 graus: morro, praia, baía, morro de pedra, e os bichos (metros, y para cima; +z = mar)"""
from lugar52 import *
from scipy.interpolate import PchipInterpolator as Pch
F=np.float32;T1='k61/t/';SEA=-2.4;_r1=np.random.default_rng(61)
SOLD=np.array((-.27,.84,.47));SOLD/=np.linalg.norm(SOLD)      # direção do sol, atrás dele e no alto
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
HC=60.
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
# ===================================================== A RUA AO MEIO-DIA (x = ao longo da avenida; z: praia < 0 < asfalto < 11 < padaria em 15)
ASF7=ph('asf7','asphalt_02',c=(.42,.42,.45),ru=.85,re=.5,nf=1.5);FAIX=mat('faix','ph/tx/white_plaster_rough_01_d.jpg','ph/tx/asphalt_02_n.jpg',c=(.80,.79,.75),ru=.75,re=.4,nf=1.2);CAL7=ph('cal7','concrete_pavement',c=(.80,.84,.92),ru=.85,nf=1.4);ARE7=ph('are7','coast_sand_01',c=(1.08,.98,.84),ru=.95,nf=1.5)
PLA7=[ph(f'pla7{i}',t,c=q,ru=.92,nf=1.4) for i,(t,q) in enumerate((('plastered_wall_04',(1.55,1.02,.30)),('plastered_wall_04',(.42,.95,1.10)),('worn_plaster_wall',(1.5,.72,.62)),('worn_plaster_wall',(1.55,1.50,1.40)),('plastered_wall_04',(.62,1.15,.62)),('plastered_wall_04',(1.35,.55,.42))))]
TIL7=[mat('til70',T2+'tij1.jpg','ph/tx/white_plaster_rough_01_n.jpg',c=(1.15,1.15,1.15),ru=.4,re=1.,nf=.5)];AZU=ph('azu7','interior_tiles',c=(1.35,1.35,1.3),ru=.25,re=1.2,nf=.8);MAD=ph('mad7','dark_wood',c=(1.7,1.35,1.0),ru=.55,re=.7,nf=1.3);MAD2=ph('mad72','plank_flooring_04',c=(1.2,1.0,.8),ru=.5,re=.7,nf=1.)
TOA=mat('toa','ph/tx/rough_linen_d.jpg','ph/tx/rough_linen_n.jpg',c=(2.6,.34,.22),ru=.85);TOB=mat('tob','ph/tx/rough_linen_d.jpg','ph/tx/rough_linen_n.jpg',c=(2.9,2.75,2.45),ru=.85);INOX=mat('inox7',None,'ph/tx/metal_plate_02_n.jpg',c=(.52,.54,.57),ru=.28,me=.5,re=1.5,nf=.3)
PQ1=mat('pq1','ph/tx/coast_sand_01_d.jpg','ph/tx/dark_rock_n.jpg',c=(2.9,1.95,.62),ru=.55,re=.7,nf=.8);PQ2=mat('pq2','ph/tx/dark_rock_d.jpg','ph/tx/dark_rock_n.jpg',c=(7.5,3.6,1.0),ru=.6,re=.6,nf=1.);PAF=mat('paf','ph/tx/coast_sand_01_d.jpg','ph/tx/dark_rock_n.jpg',c=(2.1,1.12,.38),ru=.6,re=.6,nf=.8)
LUZ7=mat('luz7',c=(1.,.80,.50),em=5.,tipo=2);BUS1=mat('bus1',c=(.95,.30,.03),ru=.22,re=1.3);BUS2=mat('bus2',c=(.95,.95,.92),ru=.22,re=1.3);BUS3=mat('bus3',c=(.03,.16,.55),ru=.22,re=1.3);VBUS=mat('vbus',c=(.025,.045,.06),ru=.06,re=2.2);PNEU=mat('pneu',c=(.03,.03,.032),ru=.85,re=.3);FARL=mat('farl',c=(1.,.95,.8),em=3.,tipo=2);LANT=mat('lant',c=(.9,.03,.02),em=1.6,tipo=2)
CASCA_P=mat('cascap','ph/tx/dark_wood_d.jpg','ph/tx/dark_wood_n.jpg',c=(1.9,1.6,1.25),ru=.9,nf=1.5);PALM=[mat(f'palm{i}',c=c,ru=.55,re=.7) for i,c in enumerate(((0.05, 0.131, 0.019),(0.077, 0.169, 0.031),(0.131, 0.169, 0.038)))];MARR=mat('mar7',None,'k61/t2/agua_n.png',c=(.006,.10,.14),ru=.12,re=1.5,nf=.6);ESPU=mat('espu',c=(.92,.96,.96),ru=.9);FERV=mat('ferv',c=(.05,.20,.10),ru=.4,re=.9)
def _qr():
    p=B+'k70/t2/qr.png'
    if not os.path.exists(p):
        r=np.random.default_rng(3);n=25;m=(r.random((n,n))<.5).astype(np.uint8)
        for a,b in((0,0),(0,n-7),(n-7,0)): m[max(0,a-1):a+8,max(0,b-1):b+8]=0;m[a:a+7,b:b+7]=1;m[a+1:a+6,b+1:b+6]=0;m[a+2:a+5,b+2:b+5]=1
        I=np.full((n+4,n+4),250,np.uint8);I[2:-2,2:-2]=np.where(m,12,250);cv2.imwrite(p,cv2.cvtColor(cv2.resize(I,(928,928),interpolation=cv2.INTER_NEAREST),cv2.COLOR_GRAY2BGR))
    return 'k70/t2/qr.png'
QRM=mat('qrm',_qr(),c=(1.,1.,1.),ru=.5,re=.4)
CLC7=mat('clc7',T1+'calc.jpg',T1+'calc_n.jpg',c=(.66,.65,.63),ru=.7,re=.6);AZB=mat('azb','ph/tx/interior_tiles_d.jpg','ph/tx/interior_tiles_n.jpg',c=(.55,.95,1.5),ru=.2,re=1.4,nf=.8)
TETO=mat('teto',None,'ph/tx/white_plaster_rough_01_n.jpg',c=(.78,.74,.66),ru=.9,nf=.5)
def palma(p,h,s=0,inc=.6):
    r=np.random.default_rng(100+s);p=np.array(p,float);t=np.linspace(0,1,26);C_=p+np.stack([inc*t**2,h*t,.3*inc*t**2*math.sin(s)],1);poe(*tubo3(C_,(.17-.07*t)*(1+.07*np.sin(t*95))+.10*np.exp(-t*14),CASCA_P,14,.6,1.));top=C_[-1]
    for i in range(5): poe(roda(ESF,0,.13,top+[.18*math.cos(i*1.3),-.12,.18*math.sin(i*1.3)]),PALM[2])
    T=[[],[],[]]
    for k in range(20):
        a=k*2.4+r.uniform(-.2,.2);el=.95-1.25*(k/20);L=r.uniform(2.3,2.9);u=np.linspace(0,1,34);d=np.array([math.cos(a),0,math.sin(a)]);y=u*math.sin(el)*L*.9-u**2*1.75;x=u*L*(.55+.45*math.cos(el))*(1-.12*u);R=top+x[:,None]*d+y[:,None]*np.array([0,1.,0]);poe(*tubo3(R,.026*(1-.8*u),PALM[2],5));sd=np.array([-d[2],0,d[0]]);g=k%3
        for i in range(3,33):
            l=.62*math.sin(min(1,u[i]*1.15+.12)*math.pi*.93)**.6+.05
            for q in(-1,1):
                b=R[i];e=b+sd*q*l*.86+d*l*.38+np.array([0,-.30*l-.05*r.random(),0]);w=(R[min(33,i+1)]-R[i-1])*.42;n=np.array([d[0]*.1,1.,d[2]*.1])+sd*q*.35;n/=np.linalg.norm(n);T[g].append([[*(b-w),*n,0,0],[*(b+w),*n,0,0],[*e,*n,0,0]])
    for g in range(3): poe(np.array(T[g],F),PALM[g])
def pao_q(p,e=1.,s=0):
    """pão de queijo: bolinha dourada, torradinha por cima, com rachadinhas"""
    u=np.linspace(0,np.pi,26);a=np.linspace(0,2*np.pi,41);U,A=np.meshgrid(u,a,indexing='ij');k=.040*e*(1+.035*np.sin(A*3+s)*np.sin(U)+.030*rui(np.cos(A)*np.sin(U)*5+s,np.sin(A)*np.sin(U)*5+np.cos(U)*4,s));X,Z=k*np.sin(U)*np.cos(A),k*np.sin(U)*np.sin(A);Y=k*np.cos(U)*.82;Y=np.maximum(Y,-.022*e);v=malha(np.stack([X,Y+.022*e,Z],-1),np.stack([A/6.28*.5,U*.16],-1),None,so=True);v[...,3:6]*=np.sign((v[...,:3]*v[...,3:6]).sum(-1).mean());v[...,:3]+=F(p);t=v[...,1].mean(1)>p[1]+.036*e;return [(v[~t],PQ1),(v[t],PQ2)]
def paof(p,l=.10,yaw=0.,r=.032): t=np.linspace(-1,1,12);v=tubo3(np.stack([t*l,0*t,0*t],1),r*np.sqrt(np.clip(1-np.abs(t)**3,0,1))+.001,PAF,10,1.,3.)[0];return [(roda(v,yaw,1.,p),PAF)]
def cel(p,yaw=0.,pit=0.,e=1.,luz=1.):
    c=[(caixa((-.038,0,-.079),(.038,.009,.079),PRT,so=True),PRT),(quad((-.034,.0095,-.074),(.068,0,0),(0,0,.148),TEL7 if luz>.5 else VBUS,(0,0,1,1),(0,1,0),so=True),TEL7 if luz>.5 else VBUS)];return [(roda(v,yaw,e,p,pit),m) for v,m in c]
TEL7=mat('tel7',c=(.35,.75,1.),em=1.7,tipo=2)
def guardasol(p,yaw=0.,pit=0.,rol=0.,T=0.,vira=0.,bate=0.,cor=0,e=1.,poste=(-.25,2.45)):
    """guarda-sol de praia com gomos, franja e varetas; vira=1: do avesso"""
    R=[];n=8;V=[[],[]];hy=2.45
    for j in range(n):
        a=np.linspace(j/n,(j+1)/n,9)*2*np.pi;u=np.linspace(0,1,12);U,A=np.meshgrid(u,a,indexing='ij');g=np.cos((A*n/2)%np.pi-np.pi/2)**2;r=1.28*U*(1-.05*g*U)*(1-.25*vira*U);y=hy-(.55*U**1.7+.05*g*U)*(1-vira)+vira*(.85*U**1.4)+bate*.05*np.sin(T*17+A*3+U*4)*U;v=cima(malha(np.stack([r*np.cos(A),y,r*np.sin(A)],-1),np.stack([U,A],-1),None,so=True));R.append((v,(COL5[cor],BUS2)[j%2]))
        w=np.linspace(0,1,2);W_,A2=np.meshgrid(w,a,indexing='ij');re=1.28*(1-.05*g[-1])*(1-.25*vira);y0=y[-1];v=malha(np.stack([re*np.cos(A2),y0-W_*(.13+.02*np.sin(A2*24))*(1-1.6*vira),re*np.sin(A2)],-1),np.stack([W_,A2],-1),None,so=True);v[...,3:6]*=np.sign((v[...,0]*v[...,3]+v[...,2]*v[...,5]).mean());R.append((v,(COL5[cor],BUS2)[j%2]))
        b=2*np.pi*j/n;k=1.28*(1-.25*vira);ye=hy-.56*(1-vira)+.85*vira-.02;R.append(tubo3([(0,hy-.02,0),(k*.5*math.cos(b),(hy+ye)/2+.05,k*.5*math.sin(b)),(k*math.cos(b),ye,k*math.sin(b))],.007,GRD,4))
    R.append(tubo3([(0,poste[0],0),(0,poste[1]+.12,0)],.021,INOX,9));return [(roda(v,yaw,e,p,pit,rol),m) for v,m in R]
def _barra(z0,z1,y0,y1,L,m,r=.0): return caixa((-L/2,y0,z0),(L/2,y1,z1),m,so=True)
_BUS={}
def onibus(x,z,T=0.,rod=0.,inc=0.,freio=0.,rumo=1):
    """ônibus urbano: 10,6 x 2,5 x 3,15 m; frente para +x"""
    if not _BUS:
        L,WB=10.6,1.25;R=[]
        # casca: perfil arredondado (z,y) puxado ao longo de x, com a ponta suavizada
        th=np.linspace(0,2*np.pi,97);sq=lambda c,p: np.sign(c)*np.abs(c)**p;pz=WB*sq(np.cos(th),.30);py=1.74+1.40*sq(np.sin(th),.24);xs=np.array([-1.,-.997,-.988,-.975,-.95,0,.95,.975,.988,.997,1.])*L/2;ks=np.array([.93,.965,.985,.996,1,1,1,.996,.985,.965,.93])
        def pele(m,a,b):
            ok=(py[:-1]+py[1:])/2;G_=np.stack([np.stack([np.full(97,x),1.74+(py-1.74)*k,pz*k],1) for x,k in zip(xs,ks)]);v=malha(G_,np.stack(np.meshgrid(th/6.28*4,xs*.3),-1),None,so=True);v[...,3:6]*=np.sign((v[...,2]*v[...,5]+(v[...,1]-1.74)*v[...,4]).mean());c=v[...,1].mean(1);return v[(c>=a)&(c<b)]
        R+=[(pele(BUS1,0,1.02),BUS1),(pele(BUS2,1.02,1.32),BUS2),(pele(BUS2,1.32,9),BUS2)]
        for s in(-1,1):   # tampas da frente e de trás
            r=np.linspace(0,1,6);Q,A=np.meshgrid(r,th,indexing='ij');v=malha(np.stack([np.full_like(Q,s*L/2),1.74+1.40*.93*sq(np.sin(A),.24)*Q,WB*.93*sq(np.cos(A),.30)*Q],-1),np.stack([Q,A],-1),None,so=True);v[...,3:6]=F([s,0,0]);cy=v[...,1].mean(1);R+=[(v[cy<1.02],BUS1),(v[cy>=1.02],BUS2)]
        for s in(-1,1):   # vidros, faixa azul, colunas, frisos
            z=s*(WB+.006);f=lambda a,b,y0,y1,m,e=.012: R.append((caixa((a,y0,min(z,z+s*e)),(b,y1,max(z,z+s*e)),m,so=True),m))
            f(-L/2+.45,L/2-.35,1.50,2.52,VBUS);f(-L/2+.3,L/2-.3,1.06,1.16,BUS3)
            for i in range(9): f(-L/2+.45+i*1.09-.03,-L/2+.45+i*1.09+.03,1.48,2.54,PRT,.022)
            f(-L/2+.45,L/2-.35,1.47,1.51,INOX,.02);f(-L/2+.45,L/2-.35,2.51,2.55,INOX,.02);f(-L/2+.45,L/2-.35,2.16,2.18,PRT,.02)
        for a in(3.55,-1.1):   # portas (lado da calçada: -z)
            z=-WB-.02
            for q in(0,.56): R+=[(caixa((a+q-.27,.42,z-.02),(a+q+.27,2.58,z),INOX,so=True),INOX),(caixa((a+q-.21,.55,z-.03),(a+q+.21,2.45,z-.01),VBUS,so=True),VBUS)]
        x=L/2+.004;R+=[(caixa((x,1.32,-1.02),(x+.02,2.42,1.02),VBUS,so=True),VBUS),(caixa((x,2.54,-.80),(x+.02,2.86,.80),PRT,so=True),PRT),(caixa((x,2.60,-.62),(x+.03,2.80,.62),LUZ7,so=True),LUZ7),(caixa((x-.02,.38,-1.16),(x+.09,.66,1.16),PRT,so=True),PRT),(caixa((-x-.09,.38,-1.16),(-x+.02,.66,1.16),PRT,so=True),PRT),(caixa((-x-.02,1.62,-.95),(-x,2.45,.95),VBUS,so=True),VBUS)]
        for s in(-1,1): R+=[(roda(ESF,0,(.05,.13,.17),(x,.86,s*.88)),FARL),(caixa((-x-.03,.80,s*.98-.11),(-x,1.25,s*.98+.11),LANT,so=True),LANT),tubo3([(x-.1,2.5,s*1.15),(x+.28,2.45,s*1.38),(x+.30,2.2,s*1.42)],.022,PRT,6),(caixa((x+.27,1.82,s*1.42-.10),(x+.33,2.22,s*1.42+.10),PRT,so=True),PRT)]
        R+=[(caixa((-2.2,3.12,-.7),(.2,3.34,.7),BUS2,so=True),BUS2),(caixa((-L/2+.5,.30,-1.05),(L/2-.5,.55,1.05),PRT,so=True),PRT)]
        for a in(3.0-.0,-3.0):
            for s in(-1,1): q=np.linspace(0,np.pi,20);R.append(tubo3(np.stack([a+.60*np.cos(q),.50+.60*np.sin(q),0*q+s*(WB+.01)],1),.045,PRT,7))
        _BUS['c']=R;r=np.array([0,.20,.24,.30,.44,.50,.52,.50,.44,0]);h=np.array([.10,.10,.06,.08,.13,.10,0,-.10,-.13,-.13]);W2=rev(np.stack([h,r],1),32);cr=np.linalg.norm(W2[...,[0,2]],axis=-1).mean(1);_BUS['r']=[(roda(W2[cr>=.30],0,1.,(0,0,0),90),PNEU),(roda(W2[cr<.30],0,1.,(0,0,0),90),INOX)]+[(roda(ESF,0,.032,(.15*math.cos(k*1.047),.15*math.sin(k*1.047),.10)),PRT) for k in range(6)]
    y=.012*math.sin(T*31)+.008*math.sin(T*19);O=[(roda(v,0 if rumo>0 else 180,1.,(x,y,z),0,inc),m) for v,m in _BUS['c']]
    for a in(3.0,-3.0):
        for s in(-1,1):
            for v,m in _BUS['r']: w=roda(v,0,1.,(0,0,0),0,-math.degrees(rod));O.append((roda(w,0 if s>0 else 180,1.,(x+a*rumo,.52,z+s*1.08)),m))
    return O
def sobrado(x0,x1,h,k,r,porta=True):
    """casa antiga de dois andares, com sacada, cornija e loja embaixo; fachada em z=15"""
    m=PLA7[k%6];z=15.;cx((x0,.1,z),(x1,h,z+8),m,2.4);cx((x0-.05,h-.02,z-.16),(x1+.05,h+.16,z+8),PLA7[3],2.);poe(cima(malha(*(lambda U,V:(np.stack([x0-.1+(x1-x0+.2)*U,h+.12+1.1*V,z-.25+8*V],-1),np.stack([U*w*.4 if 0 else U*(x1-x0)*.5,V*4],-1)))(*np.meshgrid(np.linspace(0,1,3),np.linspace(0,1,3))),None,so=True)),TELH);cx((x0,3.42,z-.10),(x1,3.60,z+.1),PLA7[3],2.);w=x1-x0
    for i in range(int(w/.42)): cx((x0+.12+i*.42,h-.20,z-.12),(x0+.28+i*.42,h-.02,z),PLA7[3])
    n=max(1,int(w/2.1))
    for i in range(n):
        xc=x0+w*(i+.5)/n
        if h>5.6:
            cx((xc-.62,4.1,z-.05),(xc+.62,6.0,z+.02),PLA7[3],2.);cx((xc-.50,4.2,z-.07),(xc+.50,5.9,z),VID6)
            for q in(-.5,.0): cx((xc+q+.01,4.2,z-.11),(xc+q+.49,5.9,z-.07),FERV if k%2 else MAD,1.)
            for q in range(9 if not i%2 else 0): 
                for s in(-1,1): cx((xc+s*.26-.21,4.28+q*.17,z-.135),(xc+s*.26+.21,4.40+q*.17,z-.105),FERV if k%2 else MAD)
            if i%2==0:
                cx((xc-.85,3.92,z-.62),(xc+.85,4.02,z),PLA7[3])
                for q in np.linspace(-.82,.82,15): poe(*tubo3([(xc+q,4.02,z-.58),(xc+q,4.78,z-.58)],.012,PRT,5))
                poe(*tubo3([(xc-.83,4.80,z),(xc-.83,4.80,z-.58),(xc+.83,4.80,z-.58),(xc+.83,4.80,z)],.022,PRT,6))
        if porta:   # loja: porta de aço ou vitrine com toldo
            if (i+k)%2==0: obj('rollershutter_door',(xc-(1.0 if (i+k)%4 else -1.0)*1.35*(1 if (i+k)%4 else 0)*1.,.15,z-.02),yaw=0,esc=(1.35,1.18,1.)) if 0 else (cx((xc-.80,.15,z-.03),(xc+.80,2.75,z+.02),PRT),[cx((xc-.78,.17+q*.10,z-.07),(xc+.78,.255+q*.10,z-.03),INOX if k%3 else PLA7[1]) for q in range(26)])
            else:
                cx((xc-.88,.15,z-.05),(xc+.88,2.80,z),PLA7[3]);cx((xc-.80,.55,z-.08),(xc+.80,2.70,z-.04),VID6);v=malha(*(lambda U,V:(np.stack([xc-1.+2.*U,3.12-.62*V+.03*np.sin(U*40)*V,z-.02-1.05*V],-1),np.stack([U*2,V],-1)))(*np.meshgrid(np.linspace(0,1,21),np.linspace(0,1,6))),None,so=True);poe(cima(v),TOL[(k+i)%4])
    if r.random()<.8: obj('exterior_aircon_unit',(x0+w*.5+.5,3.75 if h<5.6 else 6.15,z-.25),yaw=180,pula=('rusted',))
def padaria():
    x0,x1,z=-3.9,3.9,15.;yb,yt=.15,3.05
    cx((x0,yt,z),(x1,5.0,z+6),PLA7[0],2.4);cx((x0-.05,4.98,z-.18),(x1+.05,5.18,z+6),PLA7[3],2.)
    for a,b in((x0,-3.15),(3.15,x1)): cx((a,.1,z),(b,yt,z+6),PLA7[0],2.4);cx((a-.01,.15,z-.03),(b+.01,1.15,z),AZB,1.)
    cx((-3.15,yb-.1,z),(3.15,yb,z+6),AZU,1.);cx((-3.15,yb,z+4.2),(3.15,yt,z+4.4),AZU,1.);cx((-3.15,yt-.05,z),(3.15,yt+.02,z+5),TETO)
    # toldo listrado
    n=14
    for i in range(n):
        U,V=np.meshgrid(np.linspace(i/n,(i+1)/n,4),np.linspace(0,1,7));y=3.55-.62*V**1.15;Z=z-.02-1.75*V;poe(cima(malha(np.stack([-3.7+7.4*U,y,Z],-1),np.stack([U*7,V*1.8],-1),None,so=True)),(TOA,TOB)[i%2]);U,V=np.meshgrid(np.linspace(i/n,(i+1)/n,9),np.linspace(0,1,4));q=(U*n)%1.0001;w=malha(np.stack([-3.7+7.4*U,2.93-V*(.16+.10*np.sin(np.clip(q,0,1)*np.pi)),0*U+z-1.77],-1),np.stack([U*7,V*.3],-1),None,so=True);w[...,3:6]*=np.sign(-w[...,5].mean());poe(w,(TOA,TOB)[i%2])
    for x in(-3.6,3.6): poe(*tubo3([(x,2.9,z-1.75),(x,2.55,z)],.022,INOX,7))
    # placa: pão dourado gigante em cima
    cx((-1.7,3.75,z-.14),(1.7,4.80,z),MAD,1.);cx((-1.60,3.85,z-.17),(1.60,4.70,z-.13),BUS3)
    for v,m in pao_q((0,3.98,z-.30),9.5): poe(v,m)
    for x,yw in((-1.02,20),(1.02,-20)): [poe(v,m) for v,m in paof((x,4.28,z-.28),.42,yw,.15)]
    # balcão, estufa, prateleiras
    cx((-2.9,yb,z+.62),(2.9,1.10,z+1.25),AZB,1.);cx((-2.98,1.10,z+.52),(2.98,1.17,z+1.32),MAR7,1.);cx((-2.98,.15,z+.60),(2.98,.27,z+.64),INOX)
    for j,(ex0,ex1) in enumerate(((-2.8,-1.15),(1.15,2.8))):   # estufa de vidro cheia de salgados
        cx((ex0,1.17,z+.60),(ex1,1.23,z+1.22),INOX);cx((ex0,1.72,z+.60),(ex1,1.77,z+1.22),INOX);cx((ex0,1.46,z+.66),(ex1,1.475,z+1.2),INOX)
        for x in(ex0+.02,ex1-.02):
            for zz in(z+.62,z+1.20): poe(*tubo3([(x,1.2,zz),(x,1.75,zz)],.016,INOX,6))
        cx((ex0+.1,1.70,z+.70),(ex1-.1,1.72,z+.78),LUZ7)
        for i in range(8):
            for q in range(2): [poe(v,m) for v,m in paof((ex0+.18+i*.185,1.27,z+.76+q*.22),.07,60,.035)]
            if j: obj('croissant',(ex0+.18+i*.185,1.478,z+.85),yaw=70,esc=.9)
            else: [poe(v,m) for v,m in paof((ex0+.18+i*.185,1.51,z+.86),.075,90,.036)]
    r=np.random.default_rng(5)
    for y in(1.35,1.85,2.35):
        cx((-3.0,y-.03,z+3.75),(3.0,y,z+4.2),MAD,1.)
        for i in range(24):
            x=-2.85+i*.25
            if y>2: poe(roda(rev([(0,.055),(.02,.06),(.17,.06),(.22,.025),(.26,.022),(.27,0)],12),0,1.,(x,y,z+3.95)),COL5[i%5])
            else: [poe(v,m) for v,m in paof((x,y+.05,z+3.9+.08*(i%2)),.17 if y<1.5 else .13,82+r.uniform(-12,12),.05)]
    for x in(-1.7,0,1.7): poe(*tubo3([(x,3.0,z+.5),(x,2.62,z+.5)],.008,PRT,5));poe(roda(rev([(0,.17),(.05,.15),(.13,.05),(.16,.02)],20),0,1.,(x,2.45,z+.5)),PRT);poe(roda(ESF,0,.06,(x,2.46,z+.5)),LUZ7)
    obj('wall_clock',(2.2,2.72,z+4.18),yaw=180,esc=.8) if 0 else None
MAR7=ph('mar70t','marble_01',c=(1.15,1.12,1.08),ru=.15,re=1.6,nf=.3)
QX,QZ=0.,-5.0   # quiosque
def quiosque():
    a,b=QX-3.1,QX+3.1;cx((a+.5,.15,-6.6),(b-.5,1.05,-6.0),MAD,1.);cx((a+.4,1.05,-6.7),(b-.4,1.12,-5.85),MAR7)
    for x in(a+.25,b-.25):
        for z in(-6.9,-2.65): poe(*tubo3([(x,.1,z),(x,2.65,z)],.075,MAD2,10,.5,.5))
    U,V=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,10));poe(cima(malha(np.stack([a-.2+(b-a+.4)*U,2.70+.55*np.sin(V*np.pi)+.012*np.sin(U*240),-7.2+5.*V],-1),np.stack([U*6,V*4],-1),None,so=True)),PALH)
    v=cima(malha(np.stack([a-.2+(b-a+.4)*U,2.60+.55*np.sin(V*np.pi),-7.2+5.*V],-1),np.stack([U*6,V*4],-1),None,so=True));v[...,3:6]*=-1;poe(v,MAD2)
    for i in range(150):   # palha caindo na borda
        x=a-.2+(b-a+.4)*i/149;q=.12+.10*abs(math.sin(i*7.3));poe(*tubo3([(x,2.74,-2.2),(x+.02*math.sin(i),2.68-q,-2.17)],[.022,.004],PALH,4))
    for x in(a+.9,a+1.6,b-1.6,b-.9): poe(roda(rev([(0,.17),(.03,.18),(.66,.03),(.68,.19),(.73,.19),(.74,0)],18),0,1.,(x,.15,-5.35)),INOX)
    for i in range(7): poe(roda(ESF,0,(.12,.13,.12),(a+.95+i*.30,1.24,-6.35)),FERV)
    # mesinha no sol, onde ele larga o celular
    x,z=MESA;poe(roda(rev([(0,.24),(.03,.24),(.05,.03),(.70,.03),(.72,.34),(.76,.35),(.765,0)],34),0,1.,(x,.15,z)),FERV)
MESA=(2.3,-1.3);PALH=mat('palh','ph/tx/dark_wood_d.jpg','ph/tx/ribbed_corduroy_n.jpg' if os.path.exists(B+'ph/tx/ribbed_corduroy_n.jpg') else None,c=(1.5,1.25,.82),ru=.95,nf=1.6)
def tira(x0,x1,z0,z1,y,m,e=.4,nx=2,nz=2,h=None):
    X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(z0,z1,nz));Y=np.full_like(X,y) if h is None else h(X,Z);poe(cima(malha(np.stack([X,Y,Z],-1),np.stack([X*e,Z*e],-1),None,so=True)),m)
def rua():
    r=np.random.default_rng(7);L=170
    tira(-L,L,0,11,0.,ASF7,.33,120,12,lambda X,Z:.012*rui(X*.7,Z*.7)-.012+.05*np.sin(np.clip(Z/11,0,1)*np.pi)-.03)
    tira(-L,L,-7.4,-.14,.15,CLC7,.30);cx((-L,-.1,-.16),(L,.155,.0),CMT);tira(-L,L,11.14,15.2,.15,CAL7,.42);cx((-L,-.1,11.),(L,.155,11.16),CMT)
    for i in range(12): zz=.55+i*.88;tira(-2.1,2.1,zz,zz+.46,.032,FAIX,.4,24,3,lambda X,Z:.012*rui(X*.7,Z*.7)-.004+.05*np.sin(np.clip(Z/11,0,1)*np.pi)-.03)
    for x in np.arange(-120,121,5.): 
        if abs(x)>4: tira(x-1.1,x+1.1,5.42,5.56,.036,FAIX,.4)
    for x in(-9.5,7.5,22,-31,43): obj('water_manhole_cover',(x,.012,3.1+(x%3)),esc=1.05)
    # areia, muretinha, mar parado perto (o mexido entra à parte)
    tira(-520,520,-62,-7.3,0.,ARE7,.33,420,70,lambda X,Z:.12-2.75*sms(0,1,(-7.3-Z)/46.)+.10*rui(X*.6,Z*.6)*sms(0,3,-7.3-Z)+.05*rui(X*2.3,Z*2.1)*sms(0,3,-7.3-Z)*(np.abs(X)<60))
    quiosque();padaria()
    x=3.98;k=1
    for w,h in((5.4,7.2),(4.4,6.9),(6.6,7.4),(5.,5.2),(5.6,7.2),(6.4,7.),(5.4,7.3)): sobrado(x,x+w-.06,h,k,r);x+=w;k+=1
    x=-3.98;k=4
    for w,h in((4.8,6.9),(6.2,7.3),(5.,7.),(5.6,5.3),(6.2,7.2),(5.2,7.)): sobrado(x-w+.06,x,h,k,r);x-=w;k+=1
    for s in(-1,1):   # prédios seguindo a avenida e atrás
        x=s*39.
        while abs(x)<168: w=r.uniform(12,18);h=r.uniform(15,26);predio(x+s*w/2,15+7,w,h,14,r);x+=s*(w+.6)
    for f,z in enumerate((44,64,88)):
        x=-190+f*7
        while x<190: w=r.uniform(12,18);predio(x+w/2,z,w,r.uniform(15,23)+f*5,13,r);x+=w+r.uniform(1,7)
    for x,s in((-14.5,1),(-24,2),(9.5,3),(17.5,4),(29,5),(-36,6),(44,7),(-52,8),(62,9),(80,10),(-74,11),(-96,12),(104,13)): palma((x,.1,-6.4+.6*math.sin(s*5)),6.2+1.3*math.sin(s*3)**2,s,.9*math.sin(s*2.1))
    for x,s in((-18,1),(-6.5,4),(12.5,2),(24,5)): palma((x,-.6,-15-3*(s%3)),5.6+.6*s%2,20+s,.8*math.cos(s))
    # postes com fios
    P=[-46,-22.5,-10.5,7.4,19.5,34,52]
    for x in P: poe(*tubo3([(x,0,11.7),(x,8.3,11.7)],.12,CMT,10));cx((x-.05,7.6,10.9),(x+.05,7.72,12.5),MAD);poe(roda(rev([(0,.20),(.5,.20),(.52,0)],14),0,1.,(x+.28,6.3,11.7)),INOX);poe(*tubo3([(x,6.9,11.7),(x,7.5,11.0),(x,7.55,9.6)],.035,INOX,7));cx((x-.10,7.44,9.0),(x+.10,7.56,9.7),INOX)
    t=np.linspace(0,1,20)
    for a,b in zip(P,P[1:]):
        for k_,zz in enumerate((10.95,11.35,12.0,12.4)): poe(*tubo3(np.stack([a+(b-a)*t,7.74-(.42+.09*k_)*np.sin(t*np.pi),0*t+zz],1),.013,K7P,4))
        poe(*tubo3(np.stack([a+(b-a)*t,6.2-.55*np.sin(t*np.pi),0*t+11.6],1),.026,K7P,5))
    # coisas de calçada
    for x in(-5.6,5.4): obj('planter_box_01',(x,.15,12.),yaw=0,esc=1.1)
    ani('metal_trash_can',(6.6,.15,12.3),1.,20,pula=('rust',));ani('utility_box_01',(-7.4,.15,14.5),1.1,180);obj('trashbag',(7.6,.15,14.2),yaw=30);obj('trashbag',(8.1,.15,14.3),yaw=130,esc=.9)
    for x,y in((-9.6,0),(9.2,0),(26,0)): ani('modular_street_seating',(x,.15,-2.2),1.,0)
    obj('covered_car',(-17,.0,9.5),yaw=90);obj('covered_car',(27.5,.0,9.5),yaw=-90)
    for x in(-20,14.2,38,-58): poe(*tubo3([(x,.1,-.8),(x,3.6,-.8),(x+.05,3.9,-.8)],.055,FERV,9));poe(roda(ESF,0,.17,(x,4.05,-.8)),CAN[0]);poe(roda(rev([(0,.13),(.1,.11),(.5,.06)],12),0,1.,(x,.12,-.8)),FERV)
    for x in(-3.4,3.4): poe(*tubo3([(x,.1,-.6),(x,3.1,-.6)],.05,GRD,9));cx((x-.14,2.35,-.72),(x+.14,3.1,-.48),PRT);[poe(roda(ESF,0,.085,(x,y,-.47)),m) for y,m in((2.93,LANT),(2.72,PRT),(2.51,PRT))]
    # praia cheia
    for i in range(130):
        x=r.uniform(-150,150);z=-r.uniform(11,42)
        if abs(x-1)<5 and z>-16: continue
        y=.12-2.75*float(sms(0,1,(-7.3-z)/46.));sol_praia((x,y,z),i,r.uniform(-9,9))
        if abs(x)<45: ani('plastic_monobloc_chair_01',(x+.8,y,z+.3),1.,r.uniform(0,360)) if i%3==0 else cx((x-.9,y+.02,z-.9),(x-.2,y+.05,z+.8),TOL[i%4])
    fundo();guarda('rua')
def predio(x,z,w,h,d,r):
    m=PRE_[int(r.integers(4))];b=caixa((-w/2,0,-d/2),(w/2,h,d/2),m,1.,so=True);P=b[...,:3];N=np.abs(b[...,3:6]);b[...,6]=np.where(N[...,2]>.5,P[...,0],P[...,2])/16+.5;b[...,7]=-P[...,1]/23;b[...,6:8]*=np.where(N[...,1:2]>.5,.02,1);poe(roda(b,0,1.,(x,0,z)),m);cx((x-w*.22,h,z-d*.25),(x+w*.15,h+2.6,z+d*.2),CMT);poe(roda(rev([(0,.42),(.62,.52),(.66,.55),(.80,.30),(.84,0)],14),0,1.9,(x+w*.3,h,z)),CXA);cx((x-w/2-.1,h-.1,z-d/2-.12),(x+w/2+.1,h+.35,z-d/2+.1),PLA7[3])
def fundo():
    # morro com casinhas atrás, montanhas da cidade e do outro lado da água
    r=np.random.default_rng(14);x=np.linspace(-520,520,170);z=np.linspace(96,560,90);X,Z=np.meshgrid(x,z);al=lambda X,Z:-1+(95*np.exp(-(((X+70)/95.)**2+((Z-250)/85.)**2))+125*np.exp(-(((X-170)/120.)**2+((Z-330)/110.)**2))+80*np.exp(-(((X+300)/130.)**2+((Z-300)/100.)**2)))*sms(96,150,Z)+(2.*rui(X*.07,Z*.07)+.8*rui(X*.3,Z*.3,2))*sms(96,130,Z);poe(cima(malha(np.stack([X,al(X,Z),Z],-1),np.stack([X*.11,Z*.11],-1),None,so=True)),VEG)
    M=[BAF,BAF,BAI,*RBO,BAF,*PLA7]
    for i in range(520):
        x=-70+r.normal(0,42);z=r.uniform(112,250);y=float(al(np.array(x),np.array(z)))
        if y<4: continue
        w=r.uniform(4.6,7);h=r.uniform(2.8,6.5);m=M[int(r.integers(len(M)))];cx((x-w/2,y-5,z-2.6),(x+w/2,y+h,z+2.6),m,2.2);cx((x-w/2-.2,y+h,z-2.8),(x+w/2+.2,y+h+.12,z+2.8),CMT if i%3 else ZI2)
        for q in(-.25,.2):
            if h>3: cx((x+q*w-.5,y+h-1.9,z-2.68),(x+q*w+.5,y+h-.8,z-2.6),VID6)
        if i%2==0: poe(roda(rev([(0,.42),(.62,.52),(.66,.55),(.80,.30),(.84,0)],10),0,1.3,(x+1,y+h+.1,z)),CXA)
    morro((60,620),[(-4,150),(40,122),(80,95),(120,66),(150,40),(168,18),(172,0)],3.,PDR,(8,4),.07,130)
    morro((-250,-760),[(-4,125),(26,112),(66,98),(108,84),(144,66),(170,44),(184,24),(190,9),(191,0)],1.3,PDR,(7,4),.055,130,(1.,1.15));morro((-120,-720),[(-4,120),(16,98),(38,74),(56,48),(64,22),(66,0)],4.,MNT,(9,3),.10,110,(1.15,.9));morro((260,-900),[(-4,170),(36,130),(76,82),(98,40),(106,0)],7.,MNT,(9,3),.12)
    for k,(z0,h0) in enumerate(((1700,150),(2350,280),(3050,430))):
        X,U=np.meshgrid(np.linspace(-3400,3400,220),np.linspace(0,1,18));q=X*.0021+k*7;H_=h0*(.45+.55*np.abs(np.sin(q*1.3))**1.4+.30*np.sin(q*3.1+k)+.14*np.sin(q*7.3)+.07*np.sin(q*17));Y=-7+np.maximum(6,H_)*U**1.2+8*rui(X*.02,U*9,k)*U*(1-U);poe(cima(malha(np.stack([X,Y,-z0-U*420],-1),np.stack([X*.006,U*4],-1),None,so=True)),MNT)
    for i in range(16):
        x,z=r.uniform(-260,300),-r.uniform(110,520);s=r.uniform(.8,1.5);cx((x-3*s,SEA-.2,z-1*s),(x+3*s,SEA+.9*s,z+1*s),CAN[0]);poe(np.array([[[x-.3,SEA+1,z,0,0,1,0,0],[x-.3,SEA+10*s,z,0,0,1,0,1],[x+4*s,SEA+1.4,z,0,0,1,1,0]]],F),CAN[0]) if i%2 else cx((x-1.5*s,SEA+.9*s,z-.7*s),(x+1.2*s,SEA+2.*s,z+.7*s),VID6)
def mar7(T):
    """mar e a espuma indo e vindo"""
    e=.075;R=[(quad((-2600,SEA,-3900),(5200,0,0),(0,0,3900-46),MARR,(-2600*e+T*.05,-3900*e+T*.09,2600*e+T*.05,-46*e+T*.09),(0,1,0),so=True),MARR)]
    x=np.linspace(-300,300,200)
    for k,(z0,w,am) in enumerate(((-47.5,1.6,1.5),(-52,1.0,2.),(-59,1.3,2.5),(-69,1.1,3.))):
        c=z0+am*math.sin(T*.55+k*1.9)+1.3*np.sin(x*.055+k+T*.12)+.5*np.sin(x*.21+k*3);V=np.linspace(0,1,4)[:,None];w_=w*(.6+.5*np.sin(x*.31+k*2+T*.3)**2);h=(.05 if k==0 else .10+.45*(k>1));P=np.stack([np.broadcast_to(x,(4,200)),SEA+.02+h*np.sin(V*np.pi)*(.5+.5*np.sin(x*.08+k))+.0*V,c+(V-.5)*w_],-1);R.append((cima(malha(P,np.zeros((4,200,2)),None,so=True)),ESPU))
    return R
def sombrinha(p,R,T=0.,alt=2.7):
    """nuvenzinha de fumaça logo acima dele: tampa o sol num círculo de raio R em volta de p"""
    if R<.05: return []
    c=np.array(p,float)+SOLD*(alt/SOLD[1]);a=np.linspace(0,2*np.pi,49)[:-1];r=raioN(a,R,T*.5);Q=np.stack([c[0]+r*np.cos(a),0*a+c[1],c[2]+r*np.sin(a)],1);v=np.zeros((48,3,8),F);v[:,0,:3]=c;v[:,1,:3]=Q;v[:,2,:3]=np.roll(Q,-1,0);v[...,4]=-1;return [(v,SOM)]
import gente3d as _g3;G3CON=_g3.CONV
rua();_anc.clear()
