# ================= FELIZ ANO... DE NOVO
VP=VI(3.6,LY,17.2);HV=VP+VI(0,1.22,.03)   # cadeira e olhos dele
a1=ww('n01','já',-.10);a2=v0('n02')-.12;a3=v0('n03')-.12;a4=ww('n03','ceia',-.08);a5=v0('n04')-.10;a6=ww('n04','tudo',-.08);AL=a2+1.0;ACH=ww('n04','volta',.0)
B0=v0('p01')-.38;B1=ww('p01','que',-.12);B2=v0('v01')-.12;B3=v0('n05')-.22;BF=ww('n05','foi',-.06)
C0=fv('n05')+.02;C1=C0+.72;C2=v0('n06')-.20;C3_=ww('n06','planetas',-.05)
D0=v0('p02')-.16;D1=ww('p02','teus',-.10);D2=v0('v02')-.10;D3=v0('p03')-.12;D4=v0('v03')-.10;DV=ww('v03','eles',-.05);D5=fv('v03')+.0;D6=v0('p04')-.14;D6b=ww('p04','e',-.10);D7=v0('p05')-.14;D8=v0('p06')-.14;D9=v0('p07')-.10;D10=v0('v04')-.24
E0=v0('n07')-.30;E0b=ww('n07','que',-.05);E1=v0('v05')-.12;E2=v0('p08')-.10;E3=fv('p08')+.02;E4=v0('p09')-.14
F0=v0('n08')-.25;FR=ww('n08','deu',-.02);F1=v0('n09')-.12;F2=v0('n10')-.06;F3=v0('n11')-.06
G0=fv('n11')+.08;G1=v0('n12')-.24;G2=ww('n12','vampiro',-.05);G3_=v0('n13')-.06;G4=ww('n13','pagar',-.10);G5=ww('n13','de',-.06);G6=v0('p10')-.30;G7=ww('p10','isso',-.10);H0=v0('v06')-.20;X0=fv('v06')+.02;X1=X0+.75;XB=X1+.10
def dinheiro(s,T,c,n=12,L=(3.,1.2),h=3.2,fogo=1.,v=.55,e=1.15,s0=0):
    P=[]
    for i in range(n):
        a=_pt[(i*3+s0)%250];u=(T*v*(.7+.5*a[0])/h+a[1])%1;p=VI(c[0]+(a[2]-.5)*2*L[0]+.25*math.sin(T*1.7+i),c[1]+h*(1-u),c[2]+(a[3]-.5)*2*L[1]+.2*math.cos(T*1.3+i));s.d+=nota9(p,40*i+T*60,25*math.sin(T*2+i),30*math.cos(T*1.6+i),T,e,1. if i%3<2 and fogo else 0.,i)
        if i%3<2 and fogo: P.append(p)
    return P
def queimando(O,s,Z,T,P,f=1.): return O+cv2.resize(CI.fogo(s.cm,Z,T,P,n=9*len(P),alt=.24,r0=.035,C_=FAR,f=1.9*f,chao=False),(W,H)) if P else O
def casal(s,T,x,z,br=0.,ch='c'):
    """forró agarradinho: dois pra lá, dois pra cá, e roda"""
    w=T*2*np.pi*1.05;g=T*75+24*math.sin(w);a=math.radians(g);dx,dz=.20*math.sin(a),-.20*math.cos(a);b=.05*abs(math.sin(w));q=.10*math.sin(w)
    s.g3('vampiro',nl(x-dx+q*math.cos(a),z-dz+q*math.sin(a),-b*.6),T,g,.3,ch=ch+'h',queim=8,modo='anda',fase=w,passo=.13,me=(-340,250,330),md=(150,420,330),mE='aberta',mD='aberta',sorri=.9,ab=.8,boca=.3,lat=7*math.sin(w),cab=(0,0,9*math.sin(w)))
    s.g3('cacadora',nl(x+dx+q*math.cos(a),z+dz+q*math.sin(a),-.10-b*.6),T,g+180,.3,ch=ch+'m',modo='anda',fase=w+math.pi,passo=.11,me=(-160,180,320),md=(330,180,320),mE='aberta',mD='aberta',sorri=1.,ab=.85,boca=.35,lat=-8*math.sin(w),cab=(0,-4,-9*math.sin(w)))
def piloto(s,T,x,z,lado=1,k=0,emp=0.,ch='m',q=5):
    """moto com piloto; lado 1 anda para +x"""
    y=.03+.01*math.sin(T*40);s.d+=moto9((x,y,z),0 if lado>0 else 180,T,k,emp);s.g3('vampiro',(x-.17*lado,1.62+y+.02*math.sin(T*33),z),T,90*lado,.2,ch=ch+str(k),queim=q,modo='senta',incl=20,pes=((.17,.42,.12),(-.17,.42,.10)),me=(-320,520,520),md=(320,520,520),mE='segura',mD='segura',sorri=.9,boca=.5,ab=1.,cab=(0,-10,0));return VI(x-.86*lado,y+.42,z+.17*lado)
def pipoco(O,s,Z,T,p,lado,per=.21,f=1.):
    """estouro do escapamento"""
    j=int(T/per);u=T-j*per;O=lampejo(O,s.cm,p-VI(.12*lado,0,0),1.6*f*math.exp(-u*24),(.35,1.2,2.6),.11);return CI.faiscas(s.cm,Z,T,j*per,tuple(p),(-lado,.15,0),16,4.,.3,FAR*1.6,O,j%7,.5)
def tiros(O,s,Z,T,f=1.):
    """clarões no morro, longe, e riscos de luz subindo"""
    for j in range(int(T/.17)-5,int(T/.17)+1):
        a=_fo[(j*3+90)%400];u=T-j*.17
        if a[5]<.42 or u<0: continue
        p=VI(-95+150*a[0],22+34*a[1],150.);O=lampejo(O,s.cm,p,1.3*f*math.exp(-u*30),(.6,1.3,2.),.9)
        q=p+VI((a[2]-.5)*60,95,10)*u*1.1;r=VI((a[2]-.5)*60,95,10)*.02
        if u<.8: O=O+cv2.resize(CI.bolas(s.cm,Z,np.array([q+r*i for i in range(5)]),np.full(5,.22),np.tile(SB([.25,.7,2.3]),(5,1)),np.full(5,1.1*f*(1-u/.8)),None),(W,H))
    return O
def festa9(s,T,quem=(0,1,2,3),par=True,br=0.,**kw):
    laje8(s,T,br,quem=quem,churr=True,sofa=False,**kw)
    if par: casal(s,T,7.0,17.9)
def ceuF(O,s,Z,T,f=1.,lado=1): O=fogos_ceu(O,s,Z,T,f=f,lado=lado);return tiros(O,s,Z,T) if lado>0 else O
# ---- A: a laje, o dinheiro queimando e a pedra que deu a volta
aM=a2-1.12
PA=planos([[(0,(2.75,LY+1.55,14.9),(3.66,LY+1.08,17.2),-7,960),(aM-.01,(3.75,LY+1.32,15.35),(3.62,LY+1.13,17.2),2,900)],
 [(aM,(5.0,.62,4.9),(1.2,1.5,14.),-9,540),(aM+.55,(4.5,.9,5.0),(2.2,2.3,15.),0,560),(a2-.01,(4.0,2.6,6.2),(3.4,LY+1.2,17.),5,680)],
 [(a2,(2.55,LY+1.55,15.75),(3.62,LY+1.16,17.2),6,900),(a3-.01,(3.05,LY+1.30,15.95),(3.66,LY+1.17,17.2),-3,1020)],
 [(a3,(8.6,LY+1.1,15.4),(7.0,LY+1.15,17.9),-7,760),(a4-.01,(7.2,LY+1.5,15.3),(7.0,LY+1.25,17.9),4,800)],
 [(a4,(5.6,LY+1.45,17.3),(4.7,LY+.85,18.6),-6,760),(a5-.01,(4.9,LY+1.25,17.25),(4.6,LY+.90,18.6),5,860)],
 [(a5,(4.0,LY+.6,16.0),(3.6,LY+9.,36.),-10,540),(a6-.01,(4.2,LY+.9,16.2),(3.4,LY+12.,36.),6,520)],
 [(a6,(3.4,.9,-3.4),(-3.6,.5,2.2),-8,800),(ACH,(3.0,.5,-2.2),(-.3,.35,2.2),0,860),(B0-.01,(3.9,.3,-1.9),(1.7,.35,2.1),6,900)]])
TX=Pch([a6-.2,ACH,B0+.1],[-6.2,-.1,2.2])
def A1(t,d,T):
    if T>=a6:
        s=es(T,PA,.03);x=float(TX(T));p=VI(x,.10+.22*abs(math.sin(T*9)),2.);c=T>ACH
        D,pt=planeta('terra',p,.95,T,yaw=mir(p,cpos6(s))[0],rol=8*math.sin(T*9),giro=T*160,ab=1.05,boca=.35+.25*abs(math.sin(T*9)) if not c else .7,sorri=.5+.5*c,suor=1,sob=.7,am=.06*math.sin(T*18),olha=(.5*(not c),0));s.d+=D;q=(-15.,6.5,17.);s.d+=[(roda(ESF9,T*9,4.2,q),SOLM)]+oculos(q,4.2,*mir(q,cpos6(s)))
        for z in(1.2,3.4): s.d.append(tubo3([(.1,-2.2,z),(.1,1.75,z)],.05,DENM,9))
        y=np.linspace(0,1,5)[:,None];z=np.linspace(1.2,3.4,15);w=.05*np.sin(z*5+T*7);P=np.stack([np.tile(.1+w,(5,1)),1.25+.55*np.tile(y,(1,15)),np.tile(z,(5,1))],-1);v=malha(P,np.stack([np.tile((z-1.2)/2.2,(5,1)),np.tile(y,(1,15))],-1),None,so=True);b=v.copy();b[...,3:6]*=-1;s.d+=[(v,CHEG),(b,CHEG)]
        # fita de chegada no peito
        u=max(0,x+.95) if T<ACH+.5 else 1.5;zz=np.linspace(-1.1,1.1,21);k=np.exp(-(zz/.75)**2);X=.1+np.minimum(1.6,u)*k*1.0;s.d.append(tubo3(np.stack([X,0*zz-.25,2.3+zz],1),.035,RJV[0],8))
        def fx(O,Z): O=CI.faiscas(s.cm,Z,T,ACH-.05,(0,.9,2.),(0,.8,0),170,4.2,1.9,FCOR[:4]*.9,O,5,1.8);return lampejo(O,s.cm,VI(*q),.10,(.2,.9,2.4),3.6)
        s.fx.append(fx);return s
    s=noite9(T,PA,trem=.05+.25*pul(T,0,3.));p=s.pt;P=[];M_=[]
    if aM<=T<a2:
        laje8(s,T,quem=(0,1,2));sentado(s,T,VP,0);s.d+=portao(0.)
        for k,(x0,z,l,v) in enumerate(((-2.6,7.4,1,7.6),(-6.5,9.6,1,11.),(9.,11.6,-1,10.))): M_.append((piloto(s,T,x0+v*l*(T-aM+.12),z,l,k,emp=14*(k==0)*sm(aM,aM+.4,T),q=(5,9,8)[k]),l))
    elif T<aM: festa9(s,T,(0,1,3));sentado(s,T,VP,0,me=(-330,455,120),md=(330,455,120),cab=(8*math.sin(T*1.2),0,4),ab=.45);beck9(s,T,.62,aceso=1.,dl=(.8,-.05,.6));P=dinheiro(s,T,(3.6,LY+.2,16.6),14,(2.4,.9))
    elif T<a3:
        festa9(s,T,(0,1),False);k=sm(AL-.1,AL+.1,T);e_=sm(AL+.35,AL+.8,T);sentado(s,T,VP,0,ab=.42+.1*math.sin(T*2),cab=(-10+14*math.sin((T-a2)*3.2),0,5),boca=.25*pul(T,AL+.6,2.),mau=.2);e=beck9(s,T,.66,aceso=k,dl=(-.85,.05,.55));q=e+VI(-.08,.02,-.02)+VI(-.5,.95,-.3)*(1-sm(a2-.2,AL,T))+VI(.10,-.9,-.2)*max(0,T-AL-.12)**1.5;s.d+=nota9(q,30+T*50,20,35*math.sin(T*2),T,.95,1.);P=[q]+dinheiro(s,T,(3.6,LY+.2,18.4),8,(2.2,.5))
    elif T<a4: laje8(s,T,quem=(0,1,2),sofa=False);casal(s,T,7.0,17.9)
    elif T<a5: laje8(s,T,quem=(0,1),sofa=False);s.d+=[(roda(v,0,1.25,(4.95,LY+.765,18.5)),m) for v,m in _bolo]+espumante((4.45,LY+.94,18.42),0,-8,1.25);P=dinheiro(s,T,(4.6,LY+.8,18.4),6,(.9,.4),1.6)
    else: P=dinheiro(s,T,(3.8,LY+1.,20.),16,(4.,2.),7.,v=1.6,e=1.6)
    def fx(O,Z):
        if T<aM: O=estouro(O,s,Z,T+.06,(.5,LY+12.,36.),9.,4,1.3);O=estouro(O,s,Z,T-.34,(8.,LY+15.,40.),9.,2,1.3);O=estouro(O,s,Z,T-.9,(-3.,LY+16.,40.),9.,0,1.2)
        if aM<=T<a2:
            O=estouro(O,s,Z,T-aM+.05,(2.5,17.,34.),9.,0,1.3);O=estouro(O,s,Z,T-aM-.26,(12.,22.,44.),9.,4,1.2);O=ceuF(O,s,Z,T)
            for m,l in M_: O=pipoco(O,s,Z,T,m,l);O=fum(s,T,Z,O,m,16,.25,.07,(.5,.5,.52),1.3,(-1.6*l,.1,0),.6)
            return O
        O=ceuF(O,s,Z,T,1.)
        if a5<=T: O=estouro(O,s,Z,T-a5,(1.5,LY+15,36.),9.,4,1.5);O=estouro(O,s,Z,T-a5-.25,(9.,LY+19,40.),10.,2,1.5);O=estouro(O,s,Z,T-a5-.42,(-5.,LY+20,42.),9.,3,1.4)
        if a4<=T<a5: O=CI.faiscas(s.cm,Z,T,a4+.12,(4.50,LY+1.2,18.42),(.1,1,-.1),70,3.,.7,SB([[2.,2.1,2.2],[1.3,1.5,1.7],[.8,.9,1.],[.3,.3,.4]])*.5,O,3,.5)
        O=queimando(O,s,Z,T,P)
        if 'pt' in p.get('v',{}) and T<a3: k=1. if T<aM else sm(AL,AL+.15,T);O=rolo(s,T,Z,O,p['v']['pt'],.55*k,1.,1.1,.045)
        if a2<=T<a3: O=fum(s,T,Z,O,p['v']['boca'],40,.3,.05,(.8,.9,.82),1.3*pul(T,AL+.5,1.6)*(T>AL+.5),(.5,.35,-.1),.8)
        return O
    s.fx.append(fx);s.p['flash']=.14*pul(T,0,9.)+.06*sum(pul(T,a,10) for a in(aM,a2,a3,a4,a5));return s
_bolo=[(v,m) for v,m in obj('strawberry_chocolate_cake',(0,0,0),so=True)]
# ---- B: segura aqui pra mim
PB=planos([[(B0,(2.0,LY+1.75,14.9),(5.0,LY+1.2,16.9),-7,640),(B1-.01,(2.5,LY+1.5,14.9),(4.35,LY+1.30,16.8),0,800)],
 [(B1,(3.75,LY+1.30,16.05),(4.72,LY+1.48,16.62),6,620),(B2-.01,(3.95,LY+1.40,16.15),(4.72,LY+1.55,16.62),-3,680)],
 [(B2,(3.1,LY+1.45,15.6),(3.62,LY+1.17,17.2),-6,900),(B3-.01,(3.35,LY+1.28,16.0),(3.62,LY+1.20,17.2),3,1000)],
 [(B3,(4.7,LY+1.65,14.3),(3.75,LY+1.05,17.2),6,760),(BF-.01,(3.9,LY+1.35,15.2),(3.68,LY+1.12,17.2),-2,860)],
 [(BF,(2.3,LY+2.0,12.6),(3.5,LY+1.2,17.),-8,700),(BF+.45,(1.9,LY+1.4,11.6),(3.55,LY+3.0,16.8),0,680),(C0-.005,(1.6,LY+.6,10.6),(3.6,LY+12.,16.5),7,620)]])
ALT=lambda T:13.*max(0.,T-BF-.10)**2.2+.06*(T>BF)
def voa(s,T,o,rumo=0.,pit=0.,rol=0.,rj=1.,**kw):
    """ele na cadeira segurando o rojão aceso"""
    kw=dict(dict(me=(-45,430,420),md=(45,330,420),mE='segura',mD='segura',ab=1.15,boca=.8,medo=1.,solto=1.,treme=1.),**kw);sentado(s,T,o,rumo,pit=pit,rol=rol,**kw);h=(s.pt['v']['mE']+s.pt['v']['mD'])/2;M_,r,f=rojao9(h+VI(0,.02,0),(.05*math.sin(T*9),1,.02),1.15*rj,0.);s.d+=M_;return r
def jato(O,s,Z,T,r,f=1.,vel=(0,-1.,0)):
    O=lampejo(O,s.cm,np.array(r,float),min(.30,.20*f)*(1+.3*math.sin(T*50)),(.3,1.1,2.6),.09);P=[];I=[];C_=[];R=[]
    for i in range(44): a=_pt[i];u=(T*(3+2*a[0])+a[1])%1;P.append(np.array(r)+np.array(vel)*u*1.9+VI((a[2]-.5),0,(a[3]-.5))*.55*u);I.append(1.1*min(f,1.2)*(1-u));R.append(.04+.07*u);C_.append(SB([1.2,2.,2.6])*(1-u)+SB([.1,.5,2.2])*u)
    O=O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),np.array(R),np.array(C_),np.array(I),None),(W,H));return fum(s,T,Z,O,np.array(r)+np.array(vel)*.7,60,.1,.16,(.66,.62,.60),2.2*f,tuple(np.array(vel)*3.2),.8)
def amigo(s,T,x,z,rumo,esc=1.,pav=1.,boca=0.,**kw):
    kw=dict(dict(me=(-70,430,380),md=(70,300,380),mE='segura',mD='segura',sorri=.95,ab=1.1,boca=boca),**kw);s.g3('vampiro',nl(x,z),T,rumo,.15,ch='a',queim=7,**kw);h=(s.pt['a']['mE']+s.pt['a']['mD'])/2;M_,r,f=rojao9(h+VI(0,.05*esc,0)+s.pt['a']['frente']*.02*esc,(0,1,0),esc,pav);s.d+=M_;return r,f
def faisq(O,s,Z,T,f,k=1.): O=lampejo(O,s.cm,np.array(f),.13*k*(1+.4*math.sin(T*47)),(.5,1.4,2.4),.035);j=int(T/.06);return CI.faiscas(s.cm,Z,T,j*.06,tuple(f),(0,.4,0),14,1.5*k,.28,SB([[1.6,2.1,2.5],[.5,1.3,2.4],[.1,.5,1.7],[.05,.1,.5]]),O,j%9,1.6)
def B1_(t,d,T):
    s=noite9(T,PB,trem=.04+.9*pul(T,BF,2.5));p=s.pt;pav=1-.9*sm(B0,BF,T);f=None;r=None;P=[]
    if T<B2:
        festa9(s,T,(0,1,2) if T>=B1 else (2,),T<B1);x=float(np.interp(T,[B0,B0+.75],[8.4,4.72]));an=T<B0+.75;r,f=amigo(s,T,x,16.62,-72 if not an else -90,1.,pav,fal(T,'p01',g=1.),modo='corre' if an else 'pe',**(dict(fase=x/2.*6.28) if an else {}),cab=(0,0,6*math.sin(T*9)),treme=.5);sentado(s,T,VP,35,ab=.6,cab=(20,0,0),olha=p['a']['olhos']);beck9(s,T,.55,rumo=35)
    elif T<B3: festa9(s,T,(0,1),False);b=fal(T,'v01',g=1.1);k=sm(B2,B2+.15,T);r,f=amigo(s,T,4.62,16.55,-60,1.,pav,0);sentado(s,T,VP,0,me=(-330,330-210*k,300),md=(330,330-210*k,300),mE='aberta',mD='aberta',ab=1.1,sobe=.8,boca=b,medo=.35,cab=(-14,-4,-7),incl=-16,olha=f)
    elif T<BF: festa9(s,T,(0,1),False);x=float(np.interp(T,[B3+.1,BF],[4.7,8.8]));s.g3('vampiro',nl(x,16.4),T,90,.2,ch='a',queim=7,modo='corre',fase=x/2.*6.28,ab=1.1,sorri=.6,boca=.5);sentado(s,T,VP,0,me=(-45,420,400),md=(45,320,400),mE='segura',mD='segura',ab=.8+.35*sm(BF-.35,BF,T),bico=.3,sobe=.5,cab=(0,8,4));h=(p['v']['mE']+p['v']['mD'])/2;M_,r,f=rojao9(h+VI(0,.05,-.01),(0,1,0),1.15,pav);s.d+=M_;f=f if f is not None else None
    else: laje8(s,T,quem=(0,1,2,3),sofa=False);casal(s,T,7.0,17.9);s.d+=portao(0.);r=voa(s,T,VP+VI(.02*math.sin(T*40),ALT(T),-.9*sm(BF,BF+.4,T)),0,pit=-4,rol=6*math.sin(T*9))
    def fx(O,Z):
        O=ceuF(O,s,Z,T,1.,1 if T>=B2 else -1)
        if T<BF: O=faisq(O,s,Z,T,f)
        if T<B2: O=rolo(s,T,Z,O,p['v']['pt'],.5,1.,1.,.045)
        if T>=BF: O=jato(O,s,Z,T,r,1.3);O=fum(s,T,Z,O,[VP+VI(a,.2,-.5) for a in(-.6,0,.6)],70,1.4,.35,(.62,.58,.56),3.*math.exp(-(T-BF)*.9),(0,.2,-.6),1.3);O=CI.faiscas(s.cm,Z,T,BF,tuple(VP+VI(0,.6,-.4)),(0,-.2,-.4),160,6.,.9,FAR*1.5,O,4,2.)
        return O
    s.fx.append(fx);s.p['flash']=.06*pul(T,B0,9)+.45*pul(T,BF,8);return s
# ---- C: do morro para o espaço
YC=lambda T:np.interp(T,[C0,C1],[16.,95.]);RY_=lambda T:C0
PC=planos([[(C0,(5.2,19.5,13.2),(3.6,16.4,16.4),-10,640),(C0+.36,(5.6,57.5,13.0),(3.6,55.8,16.3),0,600),(C1-.01,(5.0,93.,12.9),(3.6,95.,16.3),14,640)],
 [(C1,(1.8,-3.6,1.0),(0,-5.0,8.),-12,620),(C2-.01,(1.2,1.6,-5.6),(0,.9,1.),6,700)],
 [(C2,(-3.6,2.9,-6.4),(.1,1.3,3.),-8,760),(C3_,(.4,2.0,-7.6),(.15,1.35,5.),0,960),(D0-.01,(2.4,1.3,-6.2),(.1,1.35,5.),5,1000)]])
JU,SA,MA9,VE,NE,PL=VI(-3.3,1.5,6.0),VI(3.5,1.5,6.2),VI(-1.25,-1.55,3.7),VI(.35,4.3,8.6),VI(3.9,-2.1,9.2),VI(1.75,-1.05,2.5)
mir=lambda p,a:(math.degrees(math.atan2(-(a[0]-p[0]),-(a[2]-p[2]))),math.degrees(math.atan2(a[1]-p[1],math.hypot(a[0]-p[0],a[2]-p[2])))*.6)
SL_=VI(-11.,8.,34.)
def roda9(CE,T,alvo=None,fala=None,ri=0.,quem='jsmvnp',sol=True,terra=True,**kx):
    """a rodinha: cada um chapado do seu jeito; fala = (letra, abertura da boca)"""
    s=CE;alvo=VI(0,.9,0) if alvo is None else np.array(alvo,float);c=cpos6(s);b=lambda l:(fala[1] if fala and fala[0]==l else 0.);r=ri*abs(math.sin(T*15));w=lambda a,f,i:a*math.sin(T*f+i);E_={};G9=s.p.setdefault('gp',{})
    def pos(l,p,R,n,bk=None,mix=.30,**k):
        if l not in quem: return
        k.update(kx.get(l,{}));p=p+VI(w(.05,.8,ord(l)),w(.10,1.1,ord(l)),0)+VI(0,.10*R*r,0);q=alvo*mix+c*(1-mix);ya,pi_=mir(p,q);D,pt=planeta(n,p,R,T,yaw=ya,pit=pi_,rol=k.pop('rol',0)+w(4,.9,ord(l)),am=.07*r,**k);s.d+=D;G9[l]=pt
        if bk: D,e=becko(pt,bk,T);s.d+=D;E_[l]=(e,R)
    on=lambda l:1. if b(l)>.02 else 0.
    pos('j',JU,2.05,'jupiter',None if fala and fala[0]=='j' else 1.,ab=.40-.1*ri,boca=max(b('j'),.75*ri*(.5+.5*r)),sorri=.15+.8*ri,sob=.2,olha=(0,-.3))
    pos('s',SA,1.25,'saturno',None if fala and fala[0]=='s' else .9,ab=.36-.05*ri,boca=max(b('s'),.9*ri*(.4+.6*r)),sorri=.35+.6*ri,rol=-12,olha=(w(.5,.9,0),.3),sob=.5)
    pos('m',MA9,.72,'marte',None,ab=1.12,boca=max(b('m'),.18+.4*ri*r),sorri=-.45+.9*ri,sob=.8,olha=(math.copysign(.95,math.sin(T*4.4))*(1-ri),0),careta=.4)
    pos('v',VE,1.15,'venus',None,ab=.22,boca=.55+.4*abs(math.sin(T*13)),sorri=1.,sob=.7)
    pos('n',NE,1.35,'netuno',None,ab=.0,boca=.22+.12*math.sin(T*1.6),sorri=-.1,rol=24)
    pos('p',PL,.33,'plutao',None,ab=1.,boca=max(b('p'),.3*abs(math.sin(T*5))),sorri=.6,sob=.8)
    if sol: s.d+=[(roda(ESF9,T*5,4.2,SL_),SOLM)]+oculos(SL_,4.2,*mir(SL_,c))
    if terra:
        a=T*.55+.4;p=VI(5.5*math.sin(a)+1.,-.2,23.+3*math.cos(a));D,pt=planeta('terra',p,1.15,T,yaw=10,giro=T*50,ab=1.,boca=.3,sorri=.9,suor=0,sob=.3);s.d+=D;G9['t']=pt
    def fx(O,Z):
        if sol: O=lampejo(O,s.cm,SL_,.09,(.2,.9,2.4),3.6)
        for l,(e,R) in E_.items(): O=fum(s,T,Z,O,e,44,1.5*R**.5,.085*R**.6,(.66,.84,.70),2.4,(.1,0,.1),2.2);O=lampejo(O,s.cm,e,.22*(1+.4*math.sin(T*9+R)),(.1,.55,2.2),.05*R)
        if 's' in quem:   # anel de fumaça, soltando argolas
            a=np.arange(60)/60*2*np.pi+T*.35;t_=math.radians(20);X=np.stack([np.cos(a),np.sin(a)*math.sin(t_),np.sin(a)*math.cos(t_)],1)
            for q,cr in((1.55,(.72,.66,.60)),(1.95,(.60,.72,.64)),(2.3,(.62,.58,.72))): O=fum(s,T,Z,O,G9['s']['p']+X*1.25*q,90,.10,.10,cr,1.9,(0,0,0),1.6)
            g=G9['s']['boca']
            for i in range(2): u=(T*.45+i*.5)%1;f=g-alvo;f=-f/np.linalg.norm(f);a=np.arange(18)/18*6.283;rr=.10+.34*u;y=np.cross(f,[0,1,0]);y/=np.linalg.norm(y);z=np.cross(y,f);O=fum(s,T,Z,O,g+f*(.2+1.5*u)+rr*(np.cos(a)[:,None]*y+np.sin(a)[:,None]*z),36,.03,.045,(.85,.88,.9),2.2*(1-u),(0,0,0),.9) if not on('s') else O
        if 'j' in quem: O=fum(s,T,Z,O,G9['j']['topo'],26,1.2,.3,(.52,.68,.56),.9,(.3,0,0),3.)
        if 'n' in quem:   # baba e sono
            q=G9['n'];O=O
        if terra:
            q=G9['t']
            for i in range(9): a=_fo[(i*11+int(T*2.2+i*.3)*5)%400];u=(T*2.2+i*.3)%1;k=q['q'](1.5*(a[0]-.5),1.3*(a[1]-.5),1.10);O=lampejo(O,s.cm,k,1.1*math.exp(-u*5),tuple(FCOR[i%6]*.8),.10)
        return O
    s.fx.append(fx);return E_
def C1_(t,d,T):
    if T<C1:
        s=vl(T,PC,.25);y=float(YC(T));o=VI(3.6,y,16.3);laje8(s,T,quem=(0,1,2,3),sofa=False);r=voa(s,T,o,-20+T*240%360*.3,pit=8*math.sin(T*9),rol=14*math.sin(T*7))
        s.fx.append(lambda O,Z:jato(estouro(estouro(ceuF(O,s,Z,T,.8),s,Z,T-C0-.02,(19.,44.,34.),8.,3,1.1),s,Z,T-C0-.3,(-12.,66.,38.),9.,1,1.1),s,Z,T,r,1.5,(0,-1.3,0)));s.p['flash']=.1*pul(T,C0,9);return s
    s=es(T,PC,.20*(T<C2)+.03);o=ONDE(T)
    if T<C2:
        D,pt=planeta('terra',(0,-31.,24.),26.,T,giro=T*3+120,cara=False);s.d+=D;r=voa(s,T,o,150+T*260,pit=10*math.sin(T*8),rol=20*math.sin(T*6))
        s.fx.append(lambda O,Z:jato(O,s,Z,T,r,1.6,(0,-1.2,.35)))
    else:
        u=sm(C2,C2+.6,T);roda9(s,T,quem='jsmvnp');k=sentado(s,T,o,180+540*(1-u),solto=1,ab=1.,boca=.3*(1-u),medo=.6*(1-u)+.2,rol=18*(1-u),me=(-330,300,200),md=(330,300,200),mE='aberta',mD='aberta');
        s.fx.append(lambda O,Z:fum(s,T,Z,O,o+VI(0,.2,0),40,.3,.15,(.6,.58,.58),2.4*(1-sm(C2+.5,C2+1.2,T)),(0,-1.5,-1.),.9))
    s.p['flash']=.25*pul(T,C1,9)+.10*pul(T,C2,9);return s
ONDE=lambda T:VI(0,-6.+6.*sm(C1-.1,C2,T)-.9*math.exp(-max(0,T-C2)*6)*(T>=C2),8.*(1-sm(C1,C2,T))-1.5*(1-sm(C2-.05,C2+.5,T)))
# ---- D: a rodinha conversa
ve=VI(0,1.20,.0)
PD=planos([[(D0,(1.7,1.55,-1.7),(-2.2,1.35,6.),-6,860),(D1-.01,(.9,1.35,-.5),(-2.8,1.4,6.),0,1000)],
 [(D1,(-4.6,.2,1.0),(-3.2,1.45,6.),7,760),(D2-.01,(-3.9,.7,1.4),(-3.2,1.35,6.),-3,740)],
 [(D2,(.75,1.35,2.1),(.0,1.18,.0),5,820),(D3-.01,(.35,1.28,1.75),(.0,1.20,.0),-3,900)],
 [(D3,(1.6,1.0,.4),(3.4,1.45,6.2),-7,760),(D4-.01,(2.5,1.25,1.6),(3.45,1.42,6.2),4,900)],
 [(D4,(-.8,1.3,2.0),(0,1.18,0),-6,800),(DV,(-.5,1.25,1.9),(0,1.2,0),0,860),(D5-.01,(-.15,1.22,1.55),(0,1.22,0),4,940)],
 [(D5,(.5,1.4,-5.0),(.1,1.35,5.),-5,860),(D6-.01,(.1,1.7,-6.0),(.1,1.35,5.),6,860)],
 [(D6,(-1.2,2.6,1.2),(-3.3,1.5,6.),-8,720),(D6b-.01,(-2.0,1.9,1.8),(-3.25,1.45,6.),0,860)],
 [(D6b,(-3.9,.9,1.2),(-3.25,1.35,6.),5,820),(D7-.01,(-3.2,1.2,2.2),(-3.25,1.35,6.),-4,940)],
 [(D7,(-.3,-1.1,1.7),(-1.25,-1.55,3.7),8,720),(D8-.01,(-.85,-1.35,2.0),(-1.25,-1.52,3.7),-5,860)],
 [(D8,(1.0,-.4,.8),(1.75,-1.02,2.5),-7,700),(D9-.01,(1.45,-.85,1.25),(1.75,-1.00,2.5),5,900)],
 [(D9,(-2.0,1.5,1.2),(-3.25,1.45,6.),-3,800),(D10-.01,(-2.4,1.5,1.7),(-3.25,1.45,6.),2,880)],
 [(D10,(1.4,1.5,3.0),(0,1.0,0),8,820),(v0('v04')+1.,(.2,1.2,2.2),(0,1.08,0),0,900),(E0-.01,(-.7,1.35,2.5),(0,1.02,0),-7,820)]])
def vamp(s,T,**kw):
    o=VI(.0,.04*math.sin(T*1.3),0);sentado(s,T,o,180,pit=3*math.sin(T*.9),rol=4*math.sin(T*.7),solto=1.,**kw);return o
def D1_(t,d,T):
    s=es(T,PD,.03,canto=SBR('v04',T));p=s.pt;b=None
    if D2<=T<D3 or D4<=T<D5 or T>=D10:
        c=SBR('v04',T);s.d+=[(roda(ESF9,T*5,3.6,(7.5,6.5,-26.)),SOLM)]+oculos((7.5,6.5,-26.),3.6,*mir((7.5,6.5,-26.),cpos6(s)));D,pt=planeta('terra',(-4.2,-1.4,-13.),1.5,T,yaw=180+20,giro=T*50,ab=1.,boca=.4,sorri=.9);s.d+=D
        if T<D3: vamp(s,T,boca=fal(T,'v02',g=1.05),ab=.48,sorri=.25,me=(-300,300,330),mE='aberta',md=(300,455,170),cab=(6*math.sin(T*2),0,5),sobe=.3,olha=JU)
        elif T<D5: e=sm(DV-.1,DV+.1,T);vamp(s,T,boca=fal(T,'v03',g=1.05),ab=.48+.5*e,sorri=.8,me=(-300,300-190*e,330),md=(300,300-190*e,330),mE='aberta',mD='aberta',cab=(8*math.sin(T*3),-4*e,6*math.sin(T*4)),sobe=.8*e)
        else: a,g=ginga(T,'v04');vamp(s,T,**dict(g,boca=fal(T,'v04',g=1.),ab=.5,sorri=.9,me=(-330,80,300),md=(300,420,250),mE='aberta',mD='solta',sobe=.5*a))
        if T>=D10 or T<D3: beck9(s,T,.55,rumo=180,dl=(.9,-.05,.5)) if T<D2+.0 or T>fv('v04')+.02 else None
        k=1. if T>=D10 else .5;s.fx.append(lambda O,Z:fum(s,T,Z,lampejo(O,s.cm,VI(7.5,6.5,-26.),.09,(.2,.9,2.4),3.),[VI(-1.0,.3,-1.),VI(1.0,.1,-1.1)],50,1.1,.16,(.52,.74,.58),.9*k,(0,.1,-.1),2.4))
        if T>=D10: s.fx.append(lambda O,Z:brilho8(O,s,Z,T,VI(0,1.1,0),1.3*c,1.3))
    else:
        f=('j',fal(T,'p02','p04','p07',g=1.05)) if T<D2 or D6<=T<D7 or T>=D9 else ('s',fal(T,'p03',g=1.05)) if T<D4 else ('m',fal(T,'p05',g=1.05)) if D7<=T<D8 else ('p',fal(T,'p06',g=1.05)) if D8<=T else None
        ri=sm(D5,D5+.1,T)*(T<D6)
        sa=dict(ab=.25+.75*sm(ww('p03','ah',-.05),ww('p03','ah',.1),T),olha=(0,.6*(1-sm(ww('p03','ah',-.05),ww('p03','ah',.1),T))),sob=.3+.9*sm(ww('p03','ah',-.05),ww('p03','ah',.1),T)) if D3<=T<D4 else {}
        ju=dict(ab=.34,sorri=-.35,bravo=.5,sob=-.2,olha=(0,-.2)) if D6<=T<D7 else dict(ab=.24,sorri=-.25,olha=(.5,-.5),bravo=.2) if T>=D9 else dict(ab=.38,sorri=-.1,bravo=.35) if T<D2 else {}
        pl=dict(ab=1.1,sorri=.9,sob=1.,rol=10*math.sin(T*12)) if T>=D8 else {}
        al=VI(0,1.,0) if not T>=D9 else PL;roda9(s,T,al,f,ri,quem='jsmvnp' if T<D1 or D5<=T<D6 or D7<=T<D8 else 'jmv' if T<D2 or D6<=T<D7 or T>=D9 else 'svnp' if T<D4 else 'jsmvnp',sol=D5<=T<D6 or D6<=T<D7,**({'s':sa} if sa else {}),**({'j':ju} if ju else {}),**({'p':pl} if pl else {}))
        if T<D1 or D5<=T<D6: vamp(s,T,sorri=.9,ab=.6,boca=.5*ri,cab=(-12 if T<D1 else 0,-10*ri,8*math.sin(T*11)*ri),me=(-300,455,170),md=(300,455,170))
        if T<D2:   # o barulho da Terra chega em ondas
            def fx(O,Z):
                q=s.p['gp'].get('t')
                if q is None: return O
                for i in range(3): u=(T*.9+i/3)%1;a=np.arange(40)/40*6.283;r=1.3+5.*u;P=q['p']+np.stack([r*np.cos(a),r*np.sin(a),0*a],1);O=O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(40,.07),np.tile(SB([.5,.9,2.]),(40,1)),np.full(40,.8*(1-u)**1.5),None),(W,H))
                return O
            s.fx.append(fx)
    s.p['flash']=.05*sum(pul(T,a,10) for a in(D0,D2,D3,D4,D6,D7,D8,D9))+.10*pul(T,D10,7);return s
# ---- E: só um peguinha
TE0=VI(2.3,.55,2.6)
PE=planos([[(E0,(1.3,1.9,-4.4),(.9,.95,2.2),-7,860),(E0b-.01,(.9,1.6,-3.6),(1.05,.9,2.2),2,940)],
 [(E0b,(.9,.35,.2),(2.3,.65,2.6),6,700),(E1-.01,(1.1,.7,.4),(2.3,.62,2.6),-3,780)],
 [(E1,(1.25,1.35,1.75),(.05,1.15,.05),-6,760),(E2-.01,(.95,1.3,1.45),(.1,1.12,.1),3,840)],
 [(E2,(.8,.8,.1),(2.3,.62,2.6),7,720),(E3-.01,(1.1,.75,.5),(2.3,.60,2.6),-2,840)],
 [(E3,(1.05,.7,.1),(2.3,.62,2.6),0,800),(E3+.75,(1.4,.68,.8),(2.3,.58,2.6),-6,900),(E4-.01,(.6,.9,-.6),(2.3,.62,2.6),8,700)],
 [(E4,(1.0,.5,.2),(2.3,.62,2.6),-12,760),(F0-.01,(1.3,.7,.7),(2.3,.62,2.6),14,820)]])
def E1_(t,d,T):
    s=es(T,PE,.03+.10*sm(E3+.5,E3+.9,T)*(T<E4));p=s.pt;ch=sm(E3+.35,E4+.1,T);te=TE0+VI(3.5*(1-sm(E0,E0+1.3,T)),.06*math.sin(T*2),2.5*(1-sm(E0,E0+1.3,T)))
    tos=(T>E3+.72)*abs(math.sin((T-E3)*19))*(1-sm(E4-.15,E4,T));off=T>=E2
    if E1<=T<E2:
        roda9(s,T,quem='',sol=False,terra=False);k=sm(E1,E1+.25,T);vamp(s,T,boca=fal(T,'v05',g=1.05),ab=.5,sorri=.85,sobe=.5,me=(-300,455,170),md=(260,250,470),mD='segura',olha=te,cab=(8,0,7));h=p['v']['mD'];d=un_(VI(.75,.25,.55));M_,e=bomba(h-d*.16,d,.62,1.,0.,T);s.d+=M_;p['pt']=e;s.d+=[(roda(ESF9,T*5,3.6,(7.5,6.5,-26.)),SOLM)]+oculos((7.5,6.5,-26.),3.6,*mir((7.5,6.5,-26.),cpos6(s)));D,pj_=planeta('marte',(-2.6,1.9,-5.),.8,T,yaw=200,ab=1.1,boca=.2,sob=.8,sorri=-.3);s.d+=D
        s.fx.append(lambda O,Z:rolo(s,T,Z,O,e,.6,1.,1.1,.05));return s
    roda9(s,T,te if T>=E0+.6 else None,quem='jsv' if T<E0b else 'svn' if 1 else '',sol=False,terra=False)
    if T<E0b: vamp(s,T,ab=.5,sorri=.7,cab=(14,0,5),olha=te);beck9(s,T,.55,rumo=180)
    bf=fal(T,'p08','p09',g=1.05);c=cpos6(s);ya,pi_=mir(te,VI(0,1.1,0)*.45+c*.55)
    if T<E0b: k=dict(ab=1.,sorri=.5,boca=.15,sob=.4,olha=(-.2,0))
    elif T<E1: k=dict(ab=1.1,sorri=.05,boca=.05,sob=.8,olha=(math.sin(T*3)*.8,-.1),careta=.5)
    elif T<E3: k=dict(ab=.95,sorri=.25,boca=bf,sob=.8,olha=(-.5,-.3),careta=.5,rol=-6)
    elif T<E4: k=dict(ab=1.05-.5*ch+.15*tos,sorri=-.1,boca=.02 if T<E3+.6 else .15+.7*tos,sob=.9,suor=1,rol=6*tos,am=-.05*sm(E3,E3+.55,T)*(T<E3+.65)+.10*tos)
    else: w=T-E4;k=dict(ab=.30+.06*math.sin(w*3),sorri=.5,boca=bf,sob=.6,olha=(.8*math.cos(w*4.2),.7*math.sin(w*4.2)),rol=16*math.sin(w*2.4),giro=T*20)
    D,pt=planeta('terra',te,.92,T,yaw=ya,pit=pi_,**k);s.d+=D;e=None
    if E2+.55<T<E3+.68: D,e=becko(pt,1.25,T);s.d+=D
    def fx(O,Z):
        if e is not None: O=rolo(s,T,Z,O,e,.8+1.2*sm(E3,E3+.5,T),1.,1.3,.06)
        if T>E3+.66: u=T-E3-.66;O=fum(s,T,Z,O,pt['boca'],70,.6,.12,(.60,.86,.66),1.3*math.exp(-u*.7),tuple((pt['fora']-pt['boca'])*2.2),1.2);O=fum(s,T,Z,O,[pt['q'](-.95,.2),pt['q'](.95,.2)],50,.5,.10,(.70,.92,.76),1.5*math.exp(-u*.7),(0,.3,0),1.)
        if T>=E4: O=fum(s,T,Z,O,[te+VI(1.1*math.cos(a),-.3+.5*math.sin(a*2),.8*math.sin(a)) for a in np.arange(8)*.8],60,.8,.20,(.50,.76,.56),.28,(0,.1,0),2.4);O=tonto9(O,s,Z,T,te+VI(0,1.05,0))
        return O
    s.fx.append(fx);s.p['flash']=.05*pul(T,E0,9)+.05*pul(T,E2,9)+.10*pul(T,E3+.68,7);return s
def tonto9(O,s,Z,T,p,R=.8): P=[p+VI(R*math.cos(T*4+k*.785),.10*math.sin(T*6+k),R*math.sin(T*4+k*.785)) for k in range(8)];return O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),np.full(8,.045),np.tile(SB([.4,1.6,2.2]),(8,1)),np.full(8,1.5),None),(W,H))
# ---- F: a Terra deu ré
ANG=lambda T:.7*max(0,T-F0)-1.5*max(0,T-FR)**1.5-1.3*max(0,T-FR)
SO=VI(0,0,9.)
def orb(T,v=1.): a=.35+ANG(T)*v;return SO+VI(7.2*math.sin(a),-.5*math.cos(a)-.4,-7.2*math.cos(a)*.72)
PF=planos([[(F0,(3.2,1.3,-3.0),(2.9,.1,6.),-8,800),(FR,(2.6,1.3,-3.8),(3.2,.2,7.),0,800),(F1-.01,(-1.4,2.8,-7.5),(-.9,.0,7.),9,800)],
 [(F1,(5.6,LY+1.5,13.6),(4.3,LY+2.4,18.5),-7,560),(F2-.01,(4.4,LY+1.3,14.1),(4.3,LY+1.7,18.5),5,620)],
 [(F2,(4.1,LY+1.2,16.9),(4.9,LY+1.32,18.0),7,760),(F3-.01,(4.5,LY+1.3,17.0),(4.9,LY+1.34,18.0),-4,860)],
 [(F3,(.5,7.5,-9.),(0,0,9.),-20,820),(G0-.01,(-1.5,10.,-6.),(0,0,9.),25,760)]])
def F1_(t,d,T):
    if T<F1 or T>=F3:
        s=es(T,PF,.04+.15*(T>=FR)*pul(T,FR,2.));s.d+=[(roda(ESF9,-T*20,2.6,SO),SOLM)]+oculos(SO,2.6,*mir(SO,cpos6(s)))
        if T>=F3: a=-(T-F3)*11.-1.;P_=lambda q:SO+VI(7.2*math.sin(q),-.4,-7.2*math.cos(q)*.72);p=P_(a);tr=[P_(a+.10*i) for i in range(1,30)]
        else: p=orb(T);tr=[orb(max(FR,T-.02*i)) for i in range(1,22)] if T>FR else []
        r=T>=FR;ya,pi_=mir(p,cpos6(s));D,pt=planeta('terra',p,1.15,T,yaw=ya+(25 if r else 0),pit=pi_,rol=10*math.sin(T*7),giro=-T*420 if r else T*30,ab=.45 if not r else .8,boca=.3 if not r else .7,sorri=.7,sob=.9,olha=(.6*r,0),am=.06*math.sin(T*16)*r);s.d+=D
        # pisca-alerta de ré
        on=r and math.sin(T*22)>0
        def fx(O,Z):
            O=lampejo(O,s.cm,SO,.10,(.2,.9,2.4),2.3)
            for i,q in enumerate(tr): O=fum(s,T,Z,O,q,4,.2,.30,(.50,.78,.58),1.3*(1-i/len(tr)),(0,0,0),1.) if i%2==0 else O
            if tr: O=O+cv2.resize(CI.bolas(s.cm,Z,np.array(tr),np.full(len(tr),.22),np.tile(SB([.7,1.9,.9]),(len(tr),1)),np.linspace(.8,0,len(tr)),None),(W,H))
            if on:
                for x in(-.8,.8): O=lampejo(O,s.cm,pt['q'](x,-.35,1.12),1.5,(.15,.25,2.6),.13)
            return O
        s.fx.append(fx);s.p['flash']=.10*pul(T,FR,8)+.10*pul(T,F3,8);return s
    TR=2*F2-T+.3   # o tempo anda para trás na laje
    s=noite9(T,PF);p=s.pt;u=T-F1;laje8(s,-T*1.5,quem=(0,1,2) if T<F2 else (0,),sofa=False);casal(s,-T*1.6,7.0,17.9)
    if T<F2:
        def fx(O,Z):
            for i,(q,R,c,dt) in enumerate((((1.,LY+12.,34.),8.,0,.0),((9.,LY+15.,36.),8.,4,.25),((-4.,LY+16.,38.),8.,3,.5),((5.,LY+20.,40.),9.,2,.75),((14.,LY+12.,38.),7.,5,.4))):
                v=1.15+dt-u*1.25
                if v>=0: O=estouro(O,s,Z,v,q,R,c,1.4)
                else: k=min(1.,-v/.45);b=np.array(q)*(1-k**.8)+np.array((q[0]*.2+4.,LY+.3,20.))*k**.8;O=O+cv2.resize(CI.bolas(s.cm,Z,np.array([b+VI(0,.35*j,.1*j) for j in range(6)]),np.linspace(.16,.05,6),np.tile(FCOR[c]*.9,(6,1)),np.linspace(1.6,.2,6)*(k<1),None),(W,H))
            return O
        s.g3('vampiro',nl(2.5,16.7),T,20,.2,ch='z',queim=8,me=(-330,-120,260),md=(330,-120,260),mE='aberta',mD='aberta',ab=1.1,boca=.5,medo=.5,cab=(0,-25,0))
    else:
        k=sm(F2+.1,F3-.45,T);s.g3('vampiro',nl(4.95,18.0),T,0,.15,ch='z',queim=8,me=(-90,300,330),md=(120,380,330),mE='segura',mD='segura',ab=1.15,boca=.45,medo=.6,sobe=.9,olha=VI(4.75,LY+1.55,17.6));h=(p['z']['mE']+p['z']['mD'])/2;g=h+VI(0,.05,-.05);s.d+=espumante(g,0,18,1.25);B9=g+VI(-.07,.21,0);cq=sm(F3-.42,F3-.25,T);s.d+=[(roda(rev([(-.02,.012),(.01,.013),(.012,.018),(.03,.016),(.032,0)],12),0,1.25,B9+VI(-.55,.75,-.2)*(1-cq)),CAR2)]
        def fx(O,Z):
            P=[];I=[];R=[];n=150
            for i in range(n):
                a=_pt[i];w=(a[0]+T*-1.9)%1;L_=max(0.,1-k)
                if w>L_: continue
                P.append(B9+VI(-.55*w-.25*(a[1]-.5)*w,1.15*w-1.0*w*w+.12*(a[2]-.5)*w,-.35*(a[3]-.5)*w));I.append(.55);R.append(.014+.030*w)
            return O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),np.array(R),np.tile(SB([.85,1.05,1.2]),(len(P),1)),np.array(I),None),(W,H)) if P else O
    s.fx.append(fx);s.p['flash']=.08*pul(T,F1,9)+.05*pul(T,F2,9);s.p['cromo']=.5;return s
# ---- G: volta todo mundo e paga de novo
YG=lambda T:LY+34.*(1-np.clip((T-G0)/(G1-G0),0,1)**1.5)
PG=planos([[(G0,(5.6,LY+33.,12.5),(3.6,LY+35.,17.),-12,640),(G0+0.2*(G1-G0),(5.70,LY+31.16,12.6),(3.6,LY+31.96,17.1),-9,640),(G0+0.4*(G1-G0),(5.80,LY+25.60,12.6),(3.6,LY+26.40,17.1),-6,640),(G0+0.6*(G1-G0),(5.90,LY+18.40,12.6),(3.6,LY+19.20,17.1),-4,640),(G0+0.8*(G1-G0),(6.00,LY+9.87,12.6),(3.6,LY+10.67,17.1),-1,640),(G0+0.92*(G1-G0),(6.06,LY+4.20,12.6),(3.6,LY+5.00,17.1),1,640),(G1-.02,(6.0,LY+2.6,12.4),(3.6,LY+2.4,17.2),0,600),(G2-.01,(5.0,LY+1.7,13.9),(3.6,LY+.95,17.2),6,760)],
 [(G2,(4.5,LY+1.5,15.0),(3.62,LY+1.13,17.2),-5,860),(G3_-.01,(3.7,LY+1.3,15.5),(3.62,LY+1.17,17.2),3,980)],
 [(G3_,(3.3,LY+1.75,15.6),(4.4,LY+1.35,19.0),7,560),(G4-.01,(3.8,LY+1.55,16.2),(4.3,LY+1.45,19.0),-3,660)],
 [(G4,(4.7,LY+1.45,16.0),(4.35,LY+1.25,17.0),-8,760),(G5-.01,(4.45,LY+1.25,16.05),(4.34,LY+.95,17.0),5,820)],
 [(G5,(4.2,LY+1.5,13.4),(3.9,LY+1.25,18.),5,760),(G6-.01,(3.9,LY+1.4,14.8),(3.8,LY+1.25,18.),-2,780)],
 [(G6,(2.9,LY+1.5,18.9),(5.0,LY+1.4,16.6),-7,620),(G7-.01,(3.2,LY+1.2,18.3),(4.9,LY+1.5,16.6),2,700)],
 [(G7,(5.5,LY+1.25,14.75),(4.45,LY+1.45,16.62),7,560),(H0-.01,(4.9,LY+1.30,14.95),(4.50,LY+1.60,16.62),-4,640)]])
def parados(s,T,cara=1.):
    """a laje inteira encarando"""
    for i,(q,c,x,z,rm) in enumerate((('vampiro',5,2.7,19.3,0),('cacadora',0,3.75,19.6,0),('vampiro',8,4.75,19.2,-4),('vampiro',9,5.7,19.8,-12),('vampiro',6,1.95,18.4,14),('vampiro',10,6.5,18.9,-22))):
        cz=i%3;s.g3(q,nl(x,z,0 if q=='vampiro' else -.10),T,rm,.3,ch=f'f{i}',**(dict(queim=c) if c else {}),me=((-170,430,150) if cz==0 else (-235,640,60)),md=((170,430,150) if cz==0 else (235,640,60)),mE='solta',mD='solta',ab=.80,mau=.9*cara,sorri=0.,boca=.0,olha=HV if T>=G1 else VI(3.6,YG(T),17.))
def cobrador(s,T,sai):
    s.g3('vampiro',nl(4.55,17.35),T,18,.15,ch='k',queim=8,me=(-250,240,430),mE='segura',md=(235,640,60),mau=.8,ab=.85,olha=HV if T<G4 else None,boca=.0);h=s.pt['k']['mE'];s.d+=maquina(h+VI(-.0,.07,-.05),0,8,0,sai,T,1.45);return h
def G1_(t,d,T):
    s=noite9(T,PG,f=.5,trem=.04+1.2*pul(T,G1,4.)) if T>=G6 or T<G2 else vl(T,PG,.03);p=s.pt;r=f=None;s.d+=geladeira((6.0,LY,23.5))+som_((2.4,LY,23.5))
    if T<G1: o=VI(3.6,float(YG(T)),17.2-.0);parados(s,T,.3);sentado(s,T,o,0,pit=-8,rol=16*math.sin(T*8),solto=1.,me=(-420,-120,120),md=(420,-120,120),mE='aberta',mD='aberta',ab=1.15,boca=.9,medo=1.)
    elif T<G6:
        parados(s,T)
        if T<G3_ or T>=G5: k=pul(T,G1,5.);sentado(s,T,VP+VI(0,-.0,0),0,ab=.85+.25*sm(G2,G2+.3,T),sorri=.55*(T>=G2),medo=.5*(T>=G2),boca=.05,cab=(10*math.sin(T*2.4)*(T>=G2),0,0),sobe=.6,me=(-320,455-120*k,170),md=(320,455-120*k,170),treme=2*k,bico=.1,estica=0) if 0 else sentado(s,T,VP,0,ab=.85+.25*sm(G2,G2+.3,T),sorri=.55*(T>=G2),medo=.5*(T>=G2),boca=.05,cab=(10*math.sin(T*2.4)*(T>=G2),0,0),sobe=.6,me=(-320,455-120*k,170),md=(320,455-120*k,170),treme=2*k)
        if T>=G3_: h=cobrador(s,T,1.15*sm(G4-.35,G5+.1,T))
    else:
        laje8(s,T,quem=(0,1,3),sofa=False);x=float(np.interp(T,[G6,G6+.55],[8.,4.95]));an=T<G6+.55;r,f=amigo(s,T,x,16.62,-76,2.6,.9,fal(T,'p10',g=1.),modo='corre' if an else 'pe',**(dict(fase=x/2.*6.28) if an else {}),me=(-170,420,430),md=(170,330,430),cab=(0,0,6*math.sin(T*8)));sentado(s,T,VP,35,ab=1.15,medo=.9,boca=.4,cab=(20,-10,0),olha=p['a']['olhos'])
    def fx(O,Z):
        if T>=G6: O=faisq(ceuF(O,s,Z,T,1.,-1),s,Z,T,f,1.5)
        else: O=tiros(O,s,Z,T,.5) if T<G1 else O
        if T<G1: O=fum(s,T,Z,O,p['v']['peito'],60,.3,.16,(.62,.84,.68),2.2,(0,3.5,0),.7)
        elif T<G3_: O=fum(s,T,Z,O,[VP+VI(.9*math.cos(a),.1,.7*math.sin(a)) for a in np.arange(8)*.8],80,.8,.22,(.60,.57,.55),3.*math.exp(-(T-G1)*1.5),(0,.1,-.3),1.4);O=CI.faiscas(s.cm,Z,T,G1,tuple(VP+VI(0,.2,0)),(0,.6,-.2),110,4.,.8,SB([[.9,.85,.8],[.5,.48,.45],[.3,.28,.26],[.1,.1,.1]])*.7,O,2,2.);O=tonto(O,s,Z,T,p['v']['topo'])
        if G4-.1<T<G5+.1: O=lampejo(O,s.cm,p['k']['mE']+VI(0,.12,-.1),.10*(math.sin(T*25)>0),(.4,2.2,.5),.03)
        return O
    s.fx.append(fx);s.p['flash']=.35*pul(T,G1,9)+.05*pul(T,G3_,9)+.05*pul(T,G6,9);return s
# ---- H: lá ele!
XV=lambda T:np.interp(T,[H0,X0],[2.2,6.6])
_mo=[(0,.16),(.05,.17),(.10,.40),(.16,.17),(.24,.12),(.34,.20),(.44,.38),(.56,.52),(.74,.50),(.92,.36),(1.10,.10),(1.0,.08),(.88,.0),(.80,-.16),(.68,-.08),(.56,-.10),(.48,-.26),(.36,-.16),(.24,-.18),(.10,-.36),(0,-.52)]
MORC=(lambda P:(lambda d:np.array([[sg*np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1])+.05,0] for sg in(1,-1) for u in np.linspace(0,d[-1],74)]))(np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]))(np.array(_mo))
PH=planos([[(H0,(4.6,LY+1.45,15.75),(2.5,LY+1.45,16.5),-6,620),(X0-.01,(8.7,LY+1.5,15.9),(6.5,LY+1.5,16.5),6,660)],
 [(X0,(4.0,LY+1.5,12.6),(6.8,LY+1.9,16.6),8,620),(X0+.38,(3.8,LY+1.45,12.6),(7.1,LY+5.2,19.),0,600),(X0+.72,(3.8,LY+1.45,12.6),(6.6,LY+11.5,30.),0,600),(FIM,(4.2,LY+1.9,14.0),(6.0,LY+14.5,36.),-4,680)]])
def H1_(t,d,T):
    s=noite9(T,PH,canto=SBR('v06',T),trem=.05+.7*pul(T,X0,3.)+.9*pul(T,XB,4.));p=s.pt;laje8(s,T,quem=(0,1,2) if T<X0 else (0,1,3),sofa=False);r=f=None
    if T<X0: x=float(XV(T));k=x/2.1*6.28;s.g3('vampiro',nl(x,16.5),T,90-22*SBR('v06',T),.2,ch='v',modo='corre',fase=k,boca=max(.15,fal(T,'v06',g=1.1)),ab=1.15,medo=.5,sorri=.3,sobe=.8,cab=(0,-4,8*math.sin(T*9)),me=(-380,-60+40*math.sin(k),200),md=(380,-60-40*math.sin(k),200),mE='aberta',mD='aberta');r,f=amigo(s,T,x-1.5,17.35,90,2.6,.5,.5,modo='corre',fase=k+1,me=(-170,420,430),md=(170,330,430))
    elif T<X1+.1:
        u=T-X0;o=VI(6.6+1.4*u,LY+1.9+15*u**1.8,16.6+12*u);M_,r,f=rojao9(o+VI(.0,-1.15,.05),(.10,1,.45),2.6,0.);s.d+=M_;s.g3('vampiro',tuple(o+VI(0,.75,0)),T,25,.2,ch='v',modo='cai',arf=-20,me=(-420,-60,200),md=(420,-60,200),mE='aberta',mD='aberta',boca=1.,medo=1.,ab=1.15,rol=14*math.sin(T*9));s.g3('vampiro',nl(4.6,16.7),T,60,.2,ch='a',queim=7,me=(-330,-180,200),md=(330,-180,200),mE='aberta',mD='aberta',sorri=1.,boca=.7,ab=1.1,cab=(0,-25,0))
    else: s.g3('vampiro',nl(4.6,16.7),T,60,.2,ch='a',queim=7,me=(-330,-180,200),md=(330,-180,200),mE='aberta',mD='aberta',sorri=1.,boca=.7,ab=1.1,cab=(0,-25,0))
    if T>XB+.25: u=T-XB-.25;c=VI(5.6+1.0*math.sin(u*3),LY+11.-6.2*u*u*.9-1.*u,25.);s.d+=[(roda(v,T*300,6.,c,T*210),m) for v,m in chinelo_((0,0,0))]
    def fx(O,Z):
        O=ceuF(O,s,Z,T,1. if T<XB else .45)
        if T<X0: O=faisq(O,s,Z,T,f,1.5)
        elif T<XB: O=jato(O,s,Z,T,r,2.,(-.1,-1.,-.45));O=CI.faiscas(s.cm,Z,T,X0,(6.6,LY+.6,16.6),(0,-.2,-.4),170,6.,.9,FAR*1.5,O,4,2.)
        if T>=XB: q=VI(6.0,LY+16.5,36.);O=estouro(O,s,Z,T-XB,q,13.,2,1.1,2.1);O=estouro(O,s,Z,T-XB-.10,q,11.5,0,2.6,2.6,MORC)
        return O
    s.fx.append(fx);s.p['flash']=.06*pul(T,H0,9)+.35*pul(T,X0,9)+.55*pul(T,XB,6.);s.p['fade']=sm(FIM-.22,FIM-.02,T);return s
CENAS=[(0,A1),(B0,B1_),(C0,C1_),(D0,D1_),(E0,E1_),(F0,F1_),(G0,G1_),(H0,H1_)]
portao();geladeira((0,0,0));som_((0,0,0));espeto((0,0,0),(0,1,0),0);espeto((0,0,0),(0,1,0),1);cadeira((0,0,0));rojao9((0,0,0),(0,1,0));nota9((0,0,0),0,0,0,0);moto9((0,0,0));moto9((0,0,0),k=1);maquina((0,0,0),sai=.2);espumante((0,0,0));C3.pronto()
