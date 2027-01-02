# ================= MEGA DA VIRADA: sala da vovó, estúdio do sorteio, orla no Réveillon, lotérica e o pulmão
T1_='k110/t/'
BILJ=mat('bilj',T1_+'bilj.jpg',T1+'seda_n.jpg',c=(1.,.97,.88),ru=.7,re=.5,nf=.5);BILH=mat('bilh',T1_+'bil.jpg',c=(1.,1.,1.),ru=.7,re=.4);NOTA=mat('nota110',T1_+'nota.jpg',c=(1.15,1.1,1.0),ru=.6,re=.6);CHEQ=mat('cheq',T1_+'cheque.jpg',c=(1.,1.,1.),ru=.7,re=.4);VERSO=mat('verso',c=(.90,.86,.70),ru=.8)
PAPEL=mat('papel110',T1_+'parede.jpg','ph/tx/rough_linen_n.jpg',c=(.95,.90,.85),ru=.75,re=.5,nf=.3);TACO=ph('taco','herringbone_parquet',c=(1.5,1.1,.75),ru=.45,re=1.2);TAPE=mat('tape','ph/tx/quatrefoil_jacquard_fabric_d.jpg','ph/tx/quatrefoil_jacquard_fabric_n.jpg',c=(1.5,.35,.22),ru=.95,nf=1.)
CALC=mat('calc110',T1_+'calca.jpg',T1_+'calca_n.jpg',c=(.95,.95,.95),ru=.35,re=1.3,nf=.8);TVM=mat('tvm110',T1_+'tv.jpg',em=2.4,tipo=2);PLAE=mat('placae110',T1_+'placa.jpg',em=.55);CARTZ=[mat(f'cartz110{i}',T1_+n+'.jpg',ru=.5,re=.5) for i,n in enumerate(('car0','car1','retr'))]
OURB=_luz('ourb',(1.,.66,.14),5.);OURL=_luz('ourl',(1.,.60,.10),1.6);OURO=X_('ouro110',(1.,.62,.14),ru=.18,me=1.,re=1.8);LANT=_luz('lant110',(1.,.78,.42),9.);CUP=_luz('cupula',(1.,.50,.16),1.5);NEOA=_luz('neoa',(.15,.55,1.),3.);NEOP=_luz('neop',(1.,.15,.60),3.)
PALC=X_('palc',(.05,.025,.13),ru=.06,re=2.6);CORV=ph('corv','velour_velvet',c=(.85,.06,.12),ru=.7,nf=1.);CORO=ph('coro','crepe_satin',c=(.75,.38,.06),ru=.3,re=1.4,nf=1.);ROXO=X_('roxo',(.22,.07,.45),ru=.3,re=1.2)
BOLN={n:mat(f'boln{n}',T1_+f'bola{n}.jpg',ru=.12,re=1.8) for n in(33,42,7,13,21,40)};BOLC=[X_(f'bolc{i}',c,ru=.12,re=1.8) for i,c in enumerate(((.95,.62,.06),(.85,.07,.10),(.06,.55,.22),(.08,.25,.80),(.85,.20,.55)))]
VERM=X_('verm110',(.80,.045,.03),ru=.15,re=2.);SACO=ph('saco110','rough_linen',c=(1.35,.74,.20),ru=.85,nf=.8);SACG=mat('sacg',c=(1.,.55,.10),em=.55,tipo=2);MANGA=X_('manga110',(.10,.10,.12),ru=.45,re=1.)
CARNE=mat('carne110','ph/tx/mossy_rock_d.jpg','ph/tx/rock_face_03_n.jpg',c=(2.6,.38,.42),ru=.25,re=1.8,nf=1.);VEIA=X_('veia',(.50,.03,.09),ru=.2,re=1.6);ASFA=ph('asfa','asphalt_02',c=(.62,.62,.70),ru=.35,re=1.5,nf=1.)
BRAS=mat('bras110',T1_+'brasa.jpg',em=5.5,tipo=2);QUEI=mat('quei110',T1_+'queim.jpg',ru=.95);CINZ=mat('cinz110',None,'ph/tx/dark_rock_n.jpg',c=(.13,.115,.11),ru=.95);TETV=X_('tetv',(.62,.50,.34),ru=.9);CREL=X_('crel',(.80,.70,.48),ru=.8);CREV=ph('crev','white_stucco',c=(.62,.34,.24),ru=.9,nf=.6)
ISQ=X_('isq',(.10,.75,.30),ru=.12,re=2.)
def jan_(x0,x1,y0,y1,z):
    """caixilho de madeira da janela aberta com duas folhas"""
    for s,x in((-1,x0),(1,x1)):
        w=(x1-x0)/2;R=[cxs((0,0,-.02),(w,.06,.02),MDV),cxs((0,y1-y0-.06,-.02),(w,y1-y0,.02),MDV),cxs((0,0,-.02),(.06,y1-y0,.02),MDV),cxs((w-.06,0,-.02),(w,y1-y0,.02),MDV),cxs((0,(y1-y0)/2-.02,-.015),(w,(y1-y0)/2+.02,.015),MDV)]
        R=[(v*F([-s,1,1,-s,1,1,1,1]),m) for v,m in R];R=[(v if s<0 else v,m) for v,m in R];poe_([(v[:,::-1] if s>0 else v,m) for v,m in R],(x,y0,z+.16),105*s)
def abajur(p,e=1.):
    R=[(rev([(0,0),(0,.11),(.02,.12),(.05,.05),(.20,.075),(.34,.03),(.40,.02),(.40,0)],24),VERM),(rev([(.34,.20),(.58,.12)],30),CUP),(rev([(.34,.197),(.58,.117)],30)[:,::-1],CUP),tubo3([(.2*math.cos(a),.34,.2*math.sin(a)) for a in np.linspace(0,6.283,25)],.007,OURO,6)];poe_(R,p,0,e)
def vovo():
    """sala da avó: papel de parede laranja, tacos, TV de tubo, relógio de pé e a janela dando para os fogos"""
    global MVD,FAX
    MVD,FAX=MDV,MDV;x0,x1,z0,z1,h=-2.7,2.7,-4.6,2.7,2.95;chao_(x0,x1,z0,z1,TACO,0.,1.4);poe(quad((x0,h,z0),(x1-x0,0,0),(0,0,z1-z0),TETV,(0,0,1,1),(0,-1,0),so=True),TETV);[poe(*cxs((x-.06,h-.10,z0),(x+.06,h,z1),MDV)) for x in(-1.8,-.6,.6,1.8)];par_('z',z1,1,x0,x1,h,[(-.15,1.75,.95,2.35)],MDV,PAPEL,.80);par_('x',x0,-1,z0,z1,h,(),MDV,PAPEL,.80);par_('x',x1,1,z0,z1,h,(),MDV,PAPEL,.80);par_('z',z0,-1,x0,x1,h,(),MDV,PAPEL,.80);jan_(-.15,1.75,.95,2.35,z1)
    poe(quad((-1.6,.012,-2.6),(3.2,0,0),(0,0,3.9),TAPE,(0,0,2,2.4),(0,1,0),so=True),TAPE);poe(*tubo3([(-.5,2.48,z1-.05),(2.1,2.48,z1-.05)],.02,OURO,8))
    for s,xa in((-1,-.40),(1,2.0)):   # cortina franzida
        u=np.linspace(-1,1,46);V=np.linspace(0,1,10)[:,None];P=np.stack([xa+u*.20*(1-.35*np.sin(V*2.6)),2.46-1.9*V+0*u,z1-.09+.035*np.sin(u*19)+0*V],-1);v=malha(P,np.stack([np.broadcast_to(u,P.shape[:2]),np.broadcast_to(V,P.shape[:2])*3],-1),None,so=True);v[...,3:6]*=np.where(v[...,5:6]>0,-1,1);poe(v,CORV)
    obj('ArmChair_01',(0,0,.66),0,1.06);obj('vintage_grandfather_clock_01',(-2.25,0,2.42),0,1.);obj('potted_plant_01',(2.3,0,2.2),40,1.05);obj('side_table_01',(1.15,0,.75),0,1.15);obj('fancy_picture_frame_01',(-1.15,1.55,z1-.03),0,1.) if 0 else None
    cartaz(2,-1.25,1.80,z1,.60);[poe(*cxs(a,b,OURO)) for a,b in(((-1.60,1.36,z1-.05),(-1.55,2.24,z1)),((-.95,1.36,z1-.05),(-.90,2.24,z1)),((-1.6,2.19,z1-.05),(-.90,2.24,z1)),((-1.6,1.36,z1-.05),(-.90,1.41,z1)))]
    abajur((1.15,.70,.75),.95);obj('painted_wooden_cabinet',(0,0,-3.15),180,(1.3,.62,1.));_i=len(EV);tvtubo((0,0,0),180);_t=EV[_i:];del EV[_i:];[EV.append(roda(v_,0,1.6,(0,.74,-3.05))) for v_ in _t];obj('potted_plant_02',(-1.6,0,-3.9),0,1.1);obj('potted_plant_04',(1.7,0,-3.9),0,1.2)
    [poe(*cxs(a,b,CREV)) for a,b in(((-6,-3,2.86),(-.2,6,2.92)),((1.8,-3,2.86),(6,6,2.92)),((-.2,-3,2.86),(1.8,.92,2.92)),((-.2,2.38,2.86),(1.8,6,2.92)))];poe(*cxs((-.3,.86,2.84),(1.9,.95,3.04),ESB_))
    r=np.random.default_rng(5);[predio8(x,44+8*(i%2),9,6+4*((i*5)%4),8,r,-1) for i,x in enumerate((-22,-10,2,13,24))];guarda('vovo')
def globo(p,T=None):
    """a gaiola dourada do sorteio, no pedestal"""
    R=[tubo3([(-1.15,0,0),(-1.15,1.5,0)],.07,OURO,14),tubo3([(1.15,0,0),(1.15,1.5,0)],.07,OURO,14),almof((-1.5,-.2,-.6),(1.5,.06,.6),ROXO,e=.2),cxs((-1.45,.0,-.62),(1.45,.03,-.58),OURB)];return [(v+F([*p,0,0,0,0,0]),m) for v,m in R]
def gaiola(c,R_,g):
    O=[]
    for k in range(9): a=np.linspace(0,2*np.pi,49);y=math.radians(k*20);P=np.stack([R_*np.cos(a),R_*np.sin(a)*math.cos(y),R_*np.sin(a)*math.sin(y)],1);O.append((tubo3(P,.010,OURO,6)[0]))
    for x in(-.62,-.3,0,.3,.62): r=R_*math.sqrt(1-x*x);a=np.linspace(0,2*np.pi,49);O.append(tubo3(np.stack([0*a+x*R_,r*np.cos(a),r*np.sin(a)],1),.010,OURO,6)[0])
    v=np.concatenate(O);return [(roda(v,0,1.,c,g),OURO)]
_bo=roda(ESB,0,1.)
def bolan(n,p,e=.11,yaw=0.,pit=0.,rol=0.):
    """bola numerada: o número olha para -z com yaw 0"""
    v=_bo.copy();P=v[...,:3];a=np.arctan2(P[...,0],-P[...,2]);b=np.arcsin(np.clip(P[...,1],-1,1));m=np.abs(a-a[:,:1])>3;a=np.where(m&(a<0),a+2*np.pi,a);v[...,6]=.25+a/(2*np.pi);v[...,7]=.5-b/np.pi;v[...,3:6]=P;return (roda(v,yaw,e,p,pit,rol),BOLN[n] if n in BOLN else BOLC[n%5])
def estu():
    """estúdio de TV dos anos 90: piso espelhado, escada de luz, cortina dourada e néon"""
    poe(quad((-9,0,-9),(18,0,0),(0,0,18),PALC,(0,0,1,1),(0,1,0),so=True),PALC)
    u=np.linspace(-7.5,7.5,420);V=np.linspace(0,1,8)[:,None];P=np.stack([np.broadcast_to(u,(8,420)),9.-9*V+0*u,5.2-.012*u**2+.10*np.sin(u*8.5)+0*V],-1);v=malha(P,np.stack([np.broadcast_to(u*.8,P.shape[:2]),np.broadcast_to(V*4,P.shape[:2])],-1),None,so=True);v[...,3:6]*=np.where(v[...,5:6]>0,-1,1);poe(v,CORO)
    for R_,m,z in((3.0,NEOP,4.5),(3.5,NEOA,4.7),(4.0,OURB,4.9)): a=np.linspace(0,np.pi,60);poe(*tubo3(np.stack([R_*np.cos(a),R_*np.sin(a)*1.25,0*a+z],1),.045,m,8))
    for i in range(4): poe(*cxs((-4.5+.35*i,0,3.9-.45*i+.0),(4.5-.35*i,.62-.155*i,4.35-.45*i),ROXO));poe(*cxs((-4.5+.35*i,.60-.155*i,3.88-.45*i),(4.5-.35*i,.635-.155*i,3.91-.45*i),OURB))
    for s in(-1,1):
        for k in range(6): a=s*(2.45+.0*k);poe(roda(ESF,0,.07,(a,.5+.5*k,3.3)),LANT)
        poe(*tubo3([(s*2.45,0,3.4),(s*2.45,3.2,3.4)],.05,OURO,10))
    poe_(globo((0,.1,1.6)));guarda('estu')
def orla():
    """a orla do Rio no Réveillon: calçadão de ondas, areia, coqueiros, avenida e prédios acesos (x ao longo; mar em -z)"""
    for x in np.arange(-120,120,8.): poe(quad((x,.15,0),(8,0,0),(0,0,7.5),CALC,(x/4,0,(x+8)/4,1.875),(0,1,0),so=True),CALC);poe(quad((x,0,7.5),(8,0,0),(0,0,13),ASFA,(x/4,0,(x+8)/4,3.25),(0,1,0),so=True),ASFA);poe(*cxs((x,-1.,-.22),(x+8,.28,0),ESB_));poe(*cxs((x,0,7.4),(x+8,.16,7.55),ESB_));poe(*cxs((x+1,.005,13.9),(x+5,.012,14.1),OURL))
    poe(quad((-130,.15,20.5),(260,0,0),(0,0,8),ASFA,(0,0,60,2),(0,1,0),so=True),ASFA)
    X,Z_=np.meshgrid(np.linspace(-130,130,160),np.linspace(-34,-.2,30));Y=-.35-2.3*np.clip((-Z_-10)/18,0,1)**1.3+.07*rui(X*1.3,Z_*1.3,4.);poe(cima(malha(np.stack([X,Y,Z_],-1),np.stack([X/3,Z_/3],-1),None,so=True)),ARE)
    r=np.random.default_rng(12);x=-118
    i=0
    while x<118: w=float(r.uniform(9,15));predio8(x+w/2,30+float(r.uniform(-1,2)),w-.6,float(r.uniform(17,36)),11,r,-1);x+=w;i+=1
    for i,x in enumerate(range(-112,113,14)): palma((x+2,.1,-1.6),6.+1.3*((i*7)%3)/2,i,.7*(-1)**i);obj('street_lamp_01',(x+8,.15,6.7),0,1.3);poe(roda(ESF,0,.13,(x+8,5.05,6.7)),LANT)
    guarda('orla')
VF=lambda a,b,y,z,m,n=(0,0,-1):poe(quad((a[0],a[1],z),(b[0]-a[0],0,0),(0,b[1]-a[1],0),m,(0,1,1,0),n,so=True),m)
def lote():
    """a lotérica: balcão, vidro com buraco, cartazes, piso quadriculado e letreiro aceso"""
    x0,x1,z0,z1,h=-2.6,2.6,-5.,3.2,3.0;chao_(x0,x1,z0,z1,PISO,0.,1.5);poe(quad((x0,h,z0),(x1-x0,0,0),(0,0,z1-z0),TETV,(0,0,1,1),(0,-1,0),so=True),TETV);par_('z',z1,1,x0,x1,h,(),AZV,CREL,1.2);par_('x',x0,-1,z0,z1,h,(),AZV,CREL,1.2);par_('x',x1,1,z0,z1,h,(),AZV,CREL,1.2);par_('z',z0,-1,x0,x1,h,(),AZV,CREL,1.2)
    poe(*cxs((-2.6,0,.95),(2.6,1.0,1.25),AZT,1.));poe(*cxs((-2.6,1.0,.80),(2.6,1.05,1.55),MDV));poe(*cxs((-2.6,.86,.935),(2.6,.92,.95),OURL))
    for x in(-2.58,-1.2,1.2,2.56): poe(*cxs((x-.025,1.05,1.20),(x+.025,2.35,1.25),CROM))
    poe(*cxs((-2.6,2.33,1.18),(2.6,2.39,1.27),CROM));VF((-1.5,2.42),(1.5,2.95),0,1.16,PLAE);poe(*cxs((-1.55,2.39,1.17),(1.55,2.98,1.30),MDV))
    for x in(-1.55,1.55): poe(*tubo3([(x,2.40,1.13),(x,2.97,1.13)],.014,NEOV,6))
    poe(*tubo3([(-1.55,2.40,1.13),(1.55,2.40,1.13)],.014,NEOV,6));poe(*tubo3([(-1.55,2.97,1.13),(1.55,2.97,1.13)],.014,NEOV,6))
    cartaz(0,-1.55,1.85,z1,.72);cartaz(1,1.55,1.85,z1,.66);cartaz(0,x0,1.8,-.3,.7,'x',-1);cartaz(1,x1,1.8,-.3,.7,'x',1);obj('wall_clock',(0,2.5,z1-.01),0,1.2);obj('potted_plant_01',(-2.2,0,-.0),0,1.05);obj('potted_plant_02',(2.2,0,.2),0,1.1);obj('vintage_radio_transceiver',(-1.65,1.05,1.42),170,.6);obj('painted_wooden_cabinet',(0,0,2.95),0,(1.5,.9,1.))
    for z in(-2.2,.2,2.4): lampF(0,z,h,'x')
    poe(*almof((1.25,1.05,1.0),(1.75,1.22,1.40),PRT,e=.3));poe(*cxs((1.36,1.22,1.25),(1.64,1.42,1.28),PANB));guarda('lote')
def pulmao():
    """por dentro do pulmão"""
    n,m=90,80;a=np.linspace(0,2*np.pi,n);z=np.linspace(-3,16,m);A,Z_=np.meshgrid(a,z);R_=1.75+.22*np.sin(Z_*2.6)+.16*np.sin(A*5+Z_*1.7)+.10*np.sin(A*9-Z_*3.1)-.045*np.clip(Z_-4,0,20);v=malha(np.stack([R_*np.cos(A)+.5*np.sin(Z_*.35),1.4+R_*np.sin(A),Z_],-1),np.stack([A*1.2,Z_*.5],-1),None,so=True);d=np.stack([.5*np.sin(v[...,2]*.35)-v[...,0],1.4-v[...,1]],-1);v[...,3:6]*=np.sign((v[...,3:5]*d).sum(-1,keepdims=True)+1e-9);poe(v,CARNE);r=np.random.default_rng(8)
    for i in range(14): t=np.linspace(0,1,30);g=r.uniform(0,6.28)+t*r.uniform(-1.5,1.5);zz=r.uniform(-2,4)+t*9;q=1.62-.045*np.clip(zz-4,0,20)+.2*np.sin(zz*2.6);poe(*tubo3(np.stack([q*np.cos(g)+.5*np.sin(zz*.35),1.4+q*np.sin(g),zz],1),.045*(1-.5*t),VEIA,7))
    guarda('pulm')
# ---- dinheiro voando: uma malha só por quadro
def _not(f,e=1.):
    x=np.linspace(-1,1,9);z=np.linspace(-1,1,4);X,Z_=np.meshgrid(x,z);Y=.20*np.sin(X*2.6+f)+.07*np.sin(Z_*3+f*.8);v=malha(np.stack([X*.15,Y*.15,Z_*.068],-1)*e,np.stack([(X+1)/2,(Z_+1)/2],-1),None,so=True);b=v.copy();b[...,3:6]*=-1;b[...,:3]+=b[...,3:6]*.0015;return np.concatenate([v,b]).astype(F)
def notas(L,T):
    """L = [(pos,yaw,pit,rol,escala)]"""
    V=[_not(T*6+k*.9) for k in range(7)];return [(np.concatenate([roda(V[i%7],a,e,p,b,c) for i,(p,a,b,c,e) in enumerate(L)]),NOTA)] if L else []
def folha(m,p,lado,cima_,w,h,T=0.,dobra=.03):
    """papel (bilhete ou cheque) ondulando; p = meio; lado e cima_ no mundo; frente = cima x lado"""
    l=np.array(lado,float);l/=np.linalg.norm(l);c=np.array(cima_,float);c-=l*c@l;c/=np.linalg.norm(c);n=np.cross(c,l);u=np.linspace(-1,1,15);X,Y=np.meshgrid(u,u);q=dobra*(np.sin(X*2.1+T*2.5)+.5*np.sin(Y*2.4+T*1.9));P=np.array(p,float)+X[...,None]*l*w/2+Y[...,None]*c*h/2+q[...,None]*n*w;v=malha(P,np.stack([(X+1)/2,(1-Y)/2],-1),None,so=True);v[...,3:6]*=np.sign((v[...,3:6]@n).mean());b=v.copy();b[...,3:6]*=-1;b[...,:3]-=(n*.0016).astype(F);return [(v.astype(F),m),(b.astype(F),VERSO)]
def rolob(p,d,L,aceso=1.,torce=0.,T=0.,g=1.25,tx=None):
    """o baseado feito com o bilhete: os números ficam na seda"""
    M_,e=bomba(p,d,L,aceso,torce,T);d=np.array(d,float)/np.linalg.norm(d);p=np.array(p,float);R=[]
    for v,m in M_:
        if torce<=0 and m in(BRR,BRF,CIZ,CIE): continue
        w=v.copy();q=v[...,:3]-p;ax=(q@d)[...,None]*d;w[...,:3]=p+ax+(q-ax)*g
        if m==SED and torce<=0: w[...,6]*=.25;w[...,7]*=1.55;m=tx or BILJ;ce=v[-60:,:,:3].reshape(-1,3).mean(0)
        R.append((w.astype(F),m))
    if torce>0: return R,np.array(e)
    c=p+(np.array(e)-d*.03-p);ax=((c-p)@d)*d;c=p+ax+(c-p-ax)*g;re=float(rbj(L))*g;_,u,w_=_eixo(d)
    A=np.linspace(0,2*np.pi,45);q=np.linspace(0,1,15)[:,None];lu=lambda k,l:.5*np.sin(A*3+k)+.3*np.sin(A*7+k*2)+.2*np.sin(A*13+k*3)
    def casq(z,r_,uv,m): P=c+z[...,None]*d+(r_*np.cos(A))[...,None]*u+(r_*np.sin(A))[...,None]*w_;v=malha(P,uv,-1) if 0 else malha(P,uv,None,so=True);x=v[...,:3]-(c-d*.02);v[...,3:6]*=np.sign((v[...,3:6]*x).sum(-1).mean());R.append((v.astype(F),m))
    uv=np.stack([np.broadcast_to(A/6.283,(15,45)),np.broadcast_to(q,(15,45))],-1)
    if aceso<.3:
        casq(re*2.4*q**1.15-.003,re*(1-q)**.8*(1+.10*lu(2,3)*np.sin(q*3.1))+.0012,uv,tx or BILJ);return R,c+d*re*2.2
    casq(-.022*(1-q)+.004*q+(.0045*lu(1,0)*(1-q)),re*(1.035-.03*q)+0*A,uv,QUEI)                                     # papel tostado, borda irregular
    casq(re*(.10+.50*np.sqrt(np.clip(1-(1-q)**2,0,1)))-.004+.05*re*lu(4,0)*np.sin(q*3.1),re*(.97*(1-q)**.75)*(1+.05*lu(2,0)),np.stack([.5+.42*(1-q)*np.cos(A),.5+.42*(1-q)*np.sin(A)],-1),BRAS)
    for i in range(11):   # cinza grudada na beirada
        a=i*2.39996+.3*math.sin(i);k=.55+.42*((i*7)%5)/5;s_=re*(.055+.05*((i*3)%4)/3);R.append((roda(ESB,i*50,(s_*1.5,s_*.55,s_),c+d*re*(.52*math.sqrt(max(0,1-k*k))+.13)+(math.cos(a)*u+math.sin(a)*w_)*re*k*.98,i*37,i*61),CINZ))
    return R,c+d*re*.5
def aspir(p,yaw=0.,pit=0.,rol=0.,ch=.3,T=0.):
    """aspirador de pó antigo que voa; frente em -z; ch = quanto o saco está cheio"""
    R=[(roda(rev([(-.62,0),(-.62,.10),(-.55,.19),(-.40,.225),(.35,.225),(.50,.20),(.56,.12),(.56,0)],30),0,1.,(0,0,0),-90),VERM)]+[(roda(rev([(a,.231),(a+.04,.234),(a+.04,.226)],30),0,1.,(0,0,0),-90),CROM) for a in(-.42,.0,.33)]
    R+=[(roda(rev([(0,0),(0,.13),(.05,.11),(.06,0)],20),0,1.,(0,.02,-.55),-90),LANT),almof((-.16,.20,-.18),(.16,.29,.34),PRT,e=.4)]
    for s in(-1,1): R+=[tubo3([(s*.16,-.16,-.5),(s*.24,-.27,-.5),(s*.24,-.27,.5),(s*.16,-.16,.5)],.022,CROM,8),(roda(rev([(0,0),(0,.07),(.02,.10),(.20,.085),(.24,.05),(.24,0)],16),0,1.,(s*.27,-.10,.30),90),CROM)]
    b=.17+.62*ch;w=1+.03*math.sin(T*23)+.02*math.sin(T*37);E=roda(ESF9,0,(b*w,b*(1.02-.02*math.sin(T*19)),b*1.12),(0,.10+b*.62,.58+b*.95));E[...,:3]+=E[...,3:6]*(.018*np.sin(E[...,0:1]*26/max(b,.2)+E[...,2:3]*9))*b;R+=[(E,SACO),tubo3([(0,.02,.5),(0,.05,.66)],[.11,.09],CROM,14)]
    for k in(-1,0,1): a=np.linspace(0,2*np.pi,40);R.append(tubo3(np.stack([(b*w+.006)*np.cos(a)*math.cos(k*.6),.10+b*.62+b*1.02*np.sin(a)*math.cos(k*.6),.58+b*.95+b*1.12*math.sin(k*.6)+0*a],1),.010,CORA,6))
    return [(roda(v,yaw,1.,p,pit,rol),m) for v,m in R]
def isqueiro(p,yaw=0.,rol=0.):
    R=[almof((-.014,-.075,-.009),(.014,.0,.009),ISQ,e=.35),cxs((-.012,0,-.008),(.012,.014,.008),CROM),(roda(rev([(-.006,0),(-.006,.008),(.006,.008),(.006,0)],14),0,1.,(.004,.018,0),90),CROM)];return [(roda(v,yaw,1.25,p,0,rol),m) for v,m in R]
vovo();estu();orla();lote();pulmao();_anc.clear()
