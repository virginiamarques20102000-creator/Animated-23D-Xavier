# ================= SÓ PELA SOMBRA
BRR7=mat('rbranca',None,G3.G+'solto_n.png',G3.G+'solto_o.png',c=(.90,.89,.85),ru=1.,tipo=11);G3.MH.append(dict(G3.MH[0],roupa=BRR7));G3.CHAP.append(mat('chap9',c=(.95,.94,.90),ru=.8,tipo=11))
YP=lambda z:.15*(1-float(sm(-.30,.05,z)))+.15*float(sm(10.9,11.25,z))
em=lambda x,z,dy=0.:(x,1.72+YP(z)+dy,z)
A2=ww('n01','atravessar',-.10);A3=v0('n02')-.12;A4=ww('n02','virou',-.06);A5=v0('n03')-.10
B0=v0('n04')-.16;B2=ww('n04','é',-.10);B3=v0('n05')-.10;PQ=ww('n05','para',.0);AG=ww('n05','para',.0,1)
C0=v0('n06')-.40;CH0=C0+.95;C2=ww('n06','sombra',-.12);C3_=v0('n07')-.10;PT=ww('n07','essa',-.02);C4=v0('v02')-.16
D0=v0('n08')-.50;VT=ww('n08','vento',-.05);D2=v0('n09')-.12;D3=ww('n09','padaria',-.30);D4=ww('n09','o',-.05);D5=v0('v01')-.05
E0=v0('n10')-.42;E1=ww('n10','sem',-.12);E2=v0('n11')-.10;E3=ww('n11','fazer',-.12);FU=ww('n11','e',-.10);E4=v0('n12')-.12;E5=ww('n12','você',-.08);E6=v0('v03')-.14
F0=v0('n13')-.34;F1=v0('n14')-.12;PU=ww('n14','pula',-.06);F2=ww('n14','e',-.08);F3=v0('n15')-.42;F4=ww('n15','o',-.10);F5=v0('v04')-.12
G0=v0('n16')-.12;G1=v0('p01')-.12;G2=v0('n17')-.20;G3_=ww('n17','ficou',-.05);G4=v0('v05')-.42
FAR2=FAR
def fogo_(s,T,Z,O,p,f,r=.04,alt=.22,n=40): return O if f<.03 else O+cv2.resize(CI.fogo(s.cm,Z,T,[np.array(p,float)],n=n,alt=alt,r0=r,C_=FAR,f=f,chao=False),(W,H))
def fum(s,T,Z,O,p,n=30,alt=.7,r=.05,cor=(.86,.86,.88),f=1.,vel=(0,0,.05),dur=1.2,sd=0): return O if f<.03 else fumaca(O,s.cm,Z,T,p,n,alt,r,cor,f,vel,dur,sd)
def grande(s,T,x,z,rumo=0.,ch='g',k=1.45,y=None,**kw):
    """o cara enorme: o mesmo esqueleto, bem maior e com barriga"""
    y0=YP(z) if y is None else y;cam=cpos6(s);D,pt=G3.ator('vampiro',(x,1.72,z),T,rumo,cam=tuple(cam),queim=3,**kw);b=VI(x,0,z)
    def g(p):
        d=np.asarray(p,float)-b;yy=d[...,1:2];w=k*(1+.36*np.exp(-((yy-1.08)/.27)**2)+.12*np.exp(-((yy-1.42)/.16)**2));return np.concatenate([d[...,:1]*w,yy*k,d[...,2:3]*w],-1)+b+VI(0,y0,0)
    for v,m in D: v=v.copy();v[...,:3]=g(v[...,:3]);s.d.append((v,m))
    s.pt[ch]={a:(g(q) if a not in('frente','lado') else q) for a,q in pt.items()};return s.pt[ch]
def segura_gs(s,T,h,yaw=0.,pit=0.,rol=0.,alt=1.30,**kw):
    v=roda(np.array([[[0,alt,0,0,1,0,0,0]]*3],np.float32),yaw,1.,(0,0,0),pit,rol)[0,0,:3];p=np.array(h,float)-v;s.d+=guardasol(p,yaw,pit,rol,T,cor=0,**kw);return p
def padeiro(s,T,**kw):
    k=dict(modo='pe',me=(-210,520,300),md=(210,520,300),mE='mesa',mD='mesa',sorri=.5,ab=.8);k.update(kw);return s.g3('vampiro',(k.pop('x',.15),1.87,k.pop('z',16.85)),T,k.pop('rumo',0.),.2,ch='p',queim=6,**k)
PZ=VI(0,1.17,15.85)
def prato(T,p=PZ,e=1.9): return [(rev([(0,.0),(.0,.10),(.012,.15),(.018,.15),(.010,.02),(.010,0)],34)*SB([1,1,1,1,1,1,1,1])+SB([*p,0,0,0,0,0]),BUS2)]+pao_q(np.array(p)+[0,.012,0],e)
def brilho_ouro(O,s,Z,T,p,f=1.):
    O=lampejo(O,s.cm,np.array(p),.16*f*(1+.2*math.sin(T*5)),(.25,.75,1.5),.05);P=[];I=[]
    for i in range(12): a=i*2.4+T*.7;u=(T*.5+_pt[i,0])%1;P.append(np.array(p)+[.20*math.cos(a)*(.6+.4*_pt[i,1]),-.02+.30*u,.20*math.sin(a)]);I.append(1.6*f*math.sin(u*math.pi)*(.5+.5*math.sin(T*9+i*2)))
    return O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),np.full(12,.0035),np.tile(SB([.4,.85,1.3]),(12,1)),np.array(I),None),(W,H))
# ---- A: o dedo no sol; a rua; a regra; o prêmio
VZ=-3.86
PA=planos([[(0,(.40,1.60,-2.30),(-.12,1.52,-3.35),7,900),(.55,(.34,1.60,-2.42),(-.10,1.56,-3.4),3,960),(A2-.02,(.30,1.74,-2.55),(-.02,1.78,-3.8),-5,880)],
 [(A2,(-.9,2.0,-1.7),(.1,1.8,14),-7,760),(A2+1.2,(-.2,3.4,-1.9),(0,1.6,14),3,740),(A3-.02,(1.0,9.5,-3.4),(0,.8,12),-3,660)],
 [(A3,(.62,.40,-2.75),(.05,.42,-3.55),6,820),(A3+1.0,(.46,.34,-2.85),(.08,.34,-3.50),-2,960),(A4-.02,(.38,.38,-2.90),(.10,.40,-3.40),-6,1000)],
 [(A4,(.15,.95,-1.25),(0,.42,-2.5),0,820),(A5-.02,(-.12,.62,-1.55),(0,.36,-2.5),5,980)],
 [(A5,(.30,1.42,15.25),(0,1.235,15.85),-6,900),(A5+.95,(-.12,1.38,15.15),(0,1.24,15.85),3,960),(A5+1.9,(-.35,1.9,10.5),(0,1.7,15.6),2,860),(ww('n03','do',-.45),(.35,2.0,-1.),(0,1.7,15.5),-1,860),(ww('n03','outro',.1),(.55,1.95,-4.9),(-.05,1.72,8),-2,760),(B0-.02,(.42,1.90,-4.75),(-.05,1.78,8),-3,860)]])
def A1(t,d,T):
    s=av(T,PA,forno=1.);TQ=.42;q=T>=TQ;f=sm(TQ,TQ+.10,T);r_=sm(TQ+.30,TQ+.50,T);cs=cpos6(s);kw={}
    if T<A2:
        k=sm(0,TQ,T);kw=dict(me=(-150,250-10*k,430+190*k-300*r_),mE='aponta',ab=1.12*(1-.0*r_)+.0,sorri=.5*(1-f),medo=.95*f,boca=.10+.75*f*(1-.5*r_),olha=VI(-.05,1.45,-3.1),sobe=.7*f,treme=.8*f,lat=6*math.sin(T*17)*r_)
        if r_>.5 and T<1.4: kw.update(me=(-60+60*math.sin(T*34),210,330),mE='solta')
        if T>1.35: kw=dict(me=(-30,95,250),mE='aponta',bico=.9,ab=.8,olha=VI(0,1.7,-3.4),sobe=.5)
        s.g3('vampiro',em(0,VZ),T,180,.2,ch='v',**kw)
    elif T<A3: s.g3('vampiro',em(0,VZ),T,0+8*math.sin(T) if 0 else 180,.2,ch='v',me=(-140,-60,190),mE='aberta',cab=(26*math.sin((T-A2)*1.7),0,0),ab=.7);grande(s,T,3.6-1.0*(T-A2),-1.3,-90,modo='anda',fase=T*4.4,passo=.36);xb=-13+11.*(T-A2);s.d+=onibus(xb,4.75,T,rod=xb/.5);xb=22-9.*(T-A2);s.d+=[(roda(v,180,1.,(xb,0,8.2)),m) for v,m in onibus(0,0,T,rod=-xb/.5)]
    elif T<A5:
        u=T-ww('n02','pisou',-.02);k=sm(0,.16,u)*(1-sm(.62,.80,u));kw=dict(pes=((.10,.075+.12*sm(0,.1,u)*(1-sm(.1,.2,u))*1+.10*math.sin(max(0,u-.65)*30)*(u>.65)*math.exp(-max(0,u-.65)*4),.10+.42*k),(-.13,.075,-.02)))
        s.g3('vampiro',em(0,VZ-.02),T,180,.2,ch='v',medo=.6,ab=1.05,olha=VI(0,.2,-3.3),**kw)
        if T>=A4: s.d=[x for x in s.d if 0]+mar7(T);u=T-A4;ab=sm(.35,.5,u)*(1-(abs(u-.92)<.06));s.d+=[(roda(v,180,1.25,(0,.15,-2.5)),m) for v,m in cinzas(T,abre=ab,sobe=sm(.3,.5,u),olha=(math.sin(T*4)*.8,.1),boca=.7*sm(.6,.7,u))]+chinelo_((.26,.155,-2.12),160)+chinelo_((-.24,.155,-2.08),205)
    else:
        s.d+=prato(T);padeiro(s,T,x=.75,rumo=20,ab=.55)
        if T>A5+1.6: s.g3('vampiro',em(-.05,VZ),T,0 if 0 else 180,.35,ch='v',me=(-150,-40,210),mE='aberta',ab=.9,sorri=.8,boca=.2)
        if T>ww('n03','outro'): grande(s,T,-4.2+1.35*(T-ww('n03','outro')),1.0,90,modo='anda',fase=T*4.4,passo=.36)
    def fx(O,Z):
        if T<A2:
            p=s.pt['v'];h=p['mE']+p['frente']*(.10 if T<1.35 else .06)*1.0;O=fogo_(s,T,Z,O,h,2.6*f*(1-sm(1.25,1.5,T)),.030,.30,60);O=CI.faiscas(s.cm,Z,T,TQ,tuple(h),(0,.7,.4),90,2.2,.7,FAR,O,3,1.3);O=fum(s,T,Z,O,h,26,.6,.035,(.35,.33,.33),1.4*f)
            O=lampejo(O,s.cm,h,.35*f*(1-r_),(.25,.8,2.),.05)
        elif T<A3: pass
        elif T<A4:
            u=T-ww('n02','pisou',.10);p=s.pt['v']['peD'];k=sm(0,.12,u);q=np.array(p)+[0,-.02,.06];O=fogo_(s,T,Z,O,q,2.4*k,.05,.34,60);O=fum(s,T,Z,O,q,30,.7,.05,(.4,.38,.38),1.6*k);O=CI.faiscas(s.cm,Z,T,ww('n02','pisou',.10),tuple(q),(0,.7,.4),80,2.0,.7,FAR,O,5,1.3)
        elif T<A5: u=T-A4;O=fum(s,T,Z,O,[VI(.2*math.cos(a),.2,-2.5+.2*math.sin(a)) for a in range(6)],44,1.0,.09,(.55,.54,.53),2.4*math.exp(-u*1.2)+.35,(0,0,0),1.3)
        elif T<A5+2.6: O=brilho_ouro(O,s,Z,T,PZ+VI(0,.05,0),1-sm(A5+1.2,A5+2.4,T));O=fum(s,T,Z,O,PZ+VI(0,.10,0),20,.30,.018,(1.,.97,.92),.8,(0,0,0),1.3)
        return O
    s.fx.append(fx);s.p['flash']=.12*pul(T,A2,9)+.35*pul(T,A4,9);s.dof=.05*(A5<=T<A5+1.2);return s
# ---- B: o cara enorme
GV=1.12;gz=lambda T:-2.75+GV*max(0.,min(T,PQ+.30)-B2);gf=lambda T:(min(T,PQ+.30)-B2)*GV/1.856*2*math.pi
PB=planos([[(B0,(1.35,.55,-1.05),(-.35,1.6,-2.9),-9,700),(B0+1.0,(1.30,.70,-.85),(-.05,1.85,-2.9),-3,760),(B2-.02,(1.05,1.15,-.75),(.05,1.90,-3.0),4,860)],
 [(B2,(-2.35,1.45,-2.7),(.05,1.42,-3.0),5,760),(B2+.9,(-2.30,1.40,-2.0),(.05,1.40,-2.4),0,780),(B3-.02,(-2.2,1.5,-.5),(.05,1.42,-1.1),-4,800)],
 [(B3,(1.75,1.6,.75),(.0,1.55,-.75),6,900),(AG-.10,(1.45,1.55,.9),(.0,1.5,-.6),2,940),(AG+.5,(1.35,1.5,.85),(.02,1.35,-.65),-3,980),(C0,(1.05,1.55,1.0),(.02,1.48,-.7),-6,1060)]])
def B1(t,d,T):
    s=av(T,PB,.03+.10*max([pul(T,B0+x,9.) for x in(.25,.75)]+[0]));z=gz(T);an=B2<=T<PQ+.30;ag=sm(AG-.12,AG+.32,T);p=s.pt
    ka=dict(modo='anda',fase=gf(T),passo=.32) if an else dict(modo='pe',pes=((.17,.09,.30),(-.17,.09,-.22)))
    if ag>0: ka.update(q0=(0,-.60*ag,-.05*ag),incl=62*ag,me=(-60,1010 if 1 else 0,470),md=(120,1010,470),mE='pinca',mD='pinca',cab=(0,10*ag,0));ka.update(me=tuple(np.array((-250,790,60))*(1-ag)+np.array((-70,900+60*math.sin(T*9),430))*ag),md=tuple(np.array((250,790,60))*(1-ag)+np.array((130,900+60*math.cos(T*9),430))*ag))
    if T<B2: u=sm(B0+.1,B0+.8,T);ka=dict(modo='anda' if u<1 else 'pe',**(dict(fase=(1-u)*4.,passo=.22) if u<1 else {}),me=(-330,560,40),md=(330,560,40),mE='punho',mD='punho',mau=.35,ab=.6);x=-1.6*(1-u)
    else: x=0.
    grande(s,T,x,z,180,**ka)
    ex=sm(AG+.10,AG+.45,T);zv=z-.60-.03*0;kv=dict(modo='anda',fase=gf(T),passo=.46,incl=24,cab=(0,-8,0)) if an else dict(modo='pe',incl=18+10*ag)
    if T<B2: s.g3('vampiro',em(.10,VZ),T,180,.2,ch='v',olha=p['g']['olhos'],ab=1.1,boca=.35,sobe=.8,me=(-160,300,260),md=(160,300,260),mE='aberta',mD='aberta',q0=(0,-.02,0))
    else:
        b=-.10-.10*ag;s.g3('vampiro',em(.06,zv,b),T,180,.2,ch='v',**dict(kv,me=(-190,330,250),md=(190,330,250),mE='solta',mD='solta',ab=.75+.45*ex,sorri=.55*(1-ag),medo=1.*ex,boca=.8*ex,treme=ex,sobe=ex,mau=.4*(1-ex)*(T<B3),olha=None if T<AG else VI(0,.8,z)))
    def fx(O,Z):
        for x_ in(.25,.75): 
            if T<B2: O=fum(s,T,Z,O,VI(-1.6*(1-sm(B0+.1,B0+.8,T)),.2,-2.75),20,.35,.09,(.62,.58,.52),1.6*pul(T,B0+x_,4.),(0,0,.4),.8)
        if ex>0: O=queima(s,T,Z,O,1.7*ex,('omE','omD','topo','coE'))
        return O
    s.fx.append(fx);s.p['flash']=.12*(1-sm(0,.1,t));return s
# ---- C: o ônibus
GX=(0.,gz(99));BX0=1.2
def bx(T):
    if T<CH0+.4: u=max(0.,(CH0+.4-T));return BX0-9.5*u*(1 if u>.8 else .5+.5*u/.8)
    u=max(0,T-PT);return BX0+.5*2.7*u*u if u<2.1 else BX0+.5*2.7*4.41+5.67*(u-2.1)
VJ=C2-.42;VC0=C4+.10
vx=lambda T:float(np.interp(T,[VC0,VC0+.5,VC0+1.2,VC0+2.0,D0],[.7,1.5,4.8,9.2,13.4]))
PC=planos([[(C0,(-2.6,1.35,-1.6),(1.5,1.55,3.),-6,600),(CH0+.35,(-2.4,1.5,-1.4),(1.0,1.6,3.),0,620),(C2-.02,(-1.6,1.6,-.9),(.6,1.5,2.7),4,680)],
 [(C2,(-.45,1.55,1.25),(.75,1.62,2.9),-4,780),(C3_,(.05,1.60,1.35),(.75,1.64,2.9),2,840),(PT+.35,(.35,1.62,1.35),(.75,1.62,2.9),4,800),(C4-.02,(1.9,1.7,.9),(.6,1.55,2.9),-3,720)],
 [(C4,(3.2,1.25,1.5),(.9,1.55,2.9),7,860),(C4+.8,(4.7,1.45,1.3),(2.6,1.6,2.9),2,880),(C4+1.5,(8.4,1.6,1.1),(6.6,1.6,2.9),-3,880),(D0,(15.0,1.75,.9),(12.9,1.6,2.8),-6,860)]])
def C1(t,d,T):
    s=av(T,PC,.03+.10*(CH0<T<CH0+.45));xb=bx(T);s.d+=onibus(xb,4.75,T,rod=xb/.5,inc=(1.2*pul(T,CH0+.4,4)*math.sin((T-CH0)*14) if T>CH0+.4 else 0)-(.9*sm(PT,PT+.2,T) if T>PT else 0))
    if T<C4+1.0: grande(s,T,*GX,180,modo='pe',pes=((.17,.09,.30),(-.17,.09,-.22)),q0=(0,-.60,-.05),incl=62,me=(-70,900+60*math.sin(T*9),430),md=(130,900+60*math.cos(T*9),430),mE='pinca',mD='pinca')
    z0=gz(99)-.60;j=np.clip((T-VJ)/.42,0,1);zv=z0+(3.0-z0)*j;xv=.06+.64*j
    if T<VJ: e_=1.;s.g3('vampiro',em(xv,z0,-.2),T,180,.2,ch='v',incl=26,ab=1.15,medo=.9,boca=.6,treme=1,sobe=1,me=(-190,-60,190),md=(190,-60,190),mE='aberta',mD='aberta',olha=VI(-1.5,1.6,3) if T<CH0 else VI(xb,1.6,4))
    elif T<C2-.0: s.g3('vampiro',(xv,1.72+1.0*4*j*(1-j)*.55,zv),T,180-40*(1-j),.2,ch='v',modo='pe',pes=((.30,.30,.35),(-.24,.42,-.30)) if j<1 else None,me=(-420,-120,120),md=(420,-120,120),mE='aberta',mD='aberta',boca=.8,medo=.5,ab=1.1)
    elif T<VC0:
        k=sm(PT+.10,PT+.5,T);s.g3('vampiro',(.70,1.72,3.0),T,12+(50*k),.2,ch='v',modo='pe',cont=1.,me=(-260,560,-40),md=(430-200*k,-110+400*k,-60),mD='aberta',ab=.42+.75*k,sorri=.95*(1-k),medo=.7*k,boca=.15*(1-k)+.4*k,lat=7*(1-k),incl=-7*(1-k),olha=None if T<PT+.05 else VI(xb+4*k,1.8,3.6),cab=(0,-6,-7*(1-k)) if T<PT else (0,0,0))
    else:
        a=fal(T,'v02',g=1.);w=T*2*np.pi*104/60;s.g3('vampiro',(vx(T),1.72,3.0),T,90+14*0,.2,ch='v',modo='corre',fase=(vx(T))/2.2*2*math.pi,ab=1.05,medo=.5,boca=a,sorri=.25,sobe=.6,md=(330,-190+60*math.sin(T*15),160),mD='aberta',cab=(-38,-4,8*math.sin(w*.5)))
    ex=1-j if T<C2 else sm(VC0+.5,VC0+1.2,T)*(.6+.4*math.sin(T*9))
    def fx(O,Z):
        if T<C2: O=queima(s,T,Z,O,1.7*(1-sm(.5,1.,j)),('omE','omD','topo','coE'));O=fum(s,T,Z,O,[s.pt['v'][k_]+VI(0,.05,0) for k_ in('omE','omD','topo')],40,.9,.08,(.92,.92,.94),1.8*sm(.8,1,j),(0,0,0),1.)
        elif T<C4: O=fum(s,T,Z,O,[s.pt['v'][k_]+VI(0,.05,0) for k_ in('omE','omD','topo')],36,.8,.07,(.92,.92,.94),1.2*math.exp(-(T-C2)*.8),(0,0,0),1.)
        else: O=queima(s,T,Z,O,1.1*ex,('omE','omD'))
        if CH0-.2<T<CH0+1.2: O=fum(s,T,Z,O,[VI(xb-3,.15,3.5),VI(xb+3,.15,3.5)],40,.8,.16,(.75,.72,.68),1.8*pul(T,CH0-.1,1.8),(-.8,0,-.3),1.1)
        if T>PT: O=fum(s,T,Z,O,VI(xb-5.4,.5,4.2),50,1.1,.18,(.16,.15,.16),2.2*sm(PT,PT+.2,T),(-1.2,0,-.2),1.4)
        return O
    s.fx.append(fx);s.p['flash']=.12*(1-sm(0,.1,t));return s
# ---- D: o guarda-sol e o vento
GS=VI(16.6,.15,-1.0);TU=[D0,VT-.05,VT+.35,D2,D2+1.3,D3+.5,D4,D4+.5,D5+.6,D5+1.3,E0]
FX=Pch(TU,[13.4,16.35,16.4,15.5,11.5,5.5,2.0,1.4,.6,.2,0.]);FY=Pch(TU,[0,0,1.0,9.5,17.5,23.,25.5,24.6,17.5,8.5,0.]);FZ=Pch(TU,[2.9,-1.05,-1.0,-3.5,-5.,-1.5,3.,3.8,5.6,6.8,7.5])
PV=lambda T:VI(float(FX(T)),1.72+float(FY(T)),float(FZ(T)))
def rel(T,a,b=(0,0,0)): return tuple(PV(T)+VI(*a)),tuple(PV(T)+VI(*b))
def pl_(L): return [(T,*rel(T,a,b),r,f) for T,a,b,r,f in L]
PD=planos([[(D0,(14.2,1.5,-3.9),(15.4,1.5,.3),5,620),(D0+.75,(14.5,1.55,-3.7),(16.2,1.7,-1.),0,660),(VT-.1,(14.9,1.5,-3.3),(16.4,1.85,-1.),-4,700),(VT+.35,(14.9,1.4,-3.4),(16.4,2.7,-1.),-8,680),(D2-.02,(14.6,1.7,-4.2),(15.9,9.4,-3.2),-12,640)],
 pl_([(D2,(2.6,-.2,2.4),(0,.15,-.2),8,560),(D2+.9,(1.6,.7,3.1),(0,.1,-.3),2,560),(D3-.02,(-.4,1.6,3.3),(0,.0,-.6),-5,580)]),
 pl_([(D3,(-1.7,.05,-2.0),(0,-.65,.6),6,600),(D4-.02,(.9,.75,-2.2),(0,-.65,.5),-4,640)]),
 pl_([(D4,(.95,.85,-1.0),(0,-.25,.1),-6,640),(D4+.6,(.6,1.0,-.85),(0,-.35,.1),3,640),(D5-.02,(-.7,.95,-.85),(0,-.4,.1),12,680)]),
 pl_([(D5,(.6,-1.25,-1.5),(0,-.15,0),-10,640),(D5+1.,(-.5,-1.2,-1.35),(0,-.15,0),9,680),(E0-.02,(-.1,-.9,-1.5),(0,-.2,0),-6,720)])])
def D1(t,d,T):
    s=av(T,PD,.03+.10*sm(VT,VT+.3,T)*(T<D2)+.16*(T>D4),q=.35 if T<D2 else 0);p=PV(T);v=sm(D4-.05,D4+.12,T);ro=6*math.sin(T*3.1)*(T>VT)+26*v*math.sin(T*6);pi=(-14 if T<D3 else 20)*sm(VT,VT+.4,T)*(1-v)+18*v*math.sin(T*5)
    xb=bx(T);T<D2 and s.d.extend(onibus(xb,4.75,T,rod=xb/.5));g=T>=D0+.72;yaw=0 if T<D2 else 20*math.sin(T*.9)
    if T<D0+.72:   # mergulho até o cabo
        j=(T-D0)/.72;s.d+=guardasol(GS,T=T,bate=.3);q=mx(VI(13.4,1.72,2.9),VI(16.35,1.87,-1.05),j)+VI(0,.7*4*j*(1-j)*.5,0);s.g3('vampiro',tuple(q),T,130,.2,ch='v',modo='corre' if j<.35 else 'pe',fase=T*13,pes=((.24,.32,.34),(-.22,.38,-.30)) if j>=.35 else None,me=(-200,-60,420),md=(200,-60,420),mE='aberta',mD='aberta',boca=.7,medo=.7,ab=1.1)
    else:
        vo=sm(VT+.05,VT+.4,T);n=T>=D4;gr=1.0 if n else 0.;fl=n*fal(T,'v01',g=1.1)
        kw=dict(modo='cai' if vo>.3 else 'pe',me=(-50,-150,170),md=(45,-270,170),mE='segura',mD='segura',ab=1.12 if vo>.2 else .5,sorri=.6*(1-vo)+.7*(D2<T<D4)*(T>D2+.8),medo=.75*vo*(0 if D2+.8<T<D4 else 1),boca=max(.55*vo*(T<D2+.5),.35*(D2+.8<T<D4),fl),grito=.25*n,sobe=vo,cab=(0,(14 if D2+.4<T<D4 else -4)+16*n,6*math.sin(T*5)*vo),treme=.7*n,lat=10*math.sin(T*2.6)*vo)
        if T<D2: rm=20
        elif T<D3: rm=180
        else: rm=0
        o=tuple(p) if T>=VT-.05 else (16.35,1.87,-1.05);s.g3('vampiro',o,T,rm,.2,ch='v',**kw);h=(s.pt['v']['mE']+s.pt['v']['mD'])/2;segura_gs(s,T,h,yaw,pi,ro,1.30,vira=v,bate=(.6+.8*sm(VT-.5,VT,T)) if not n else 1.6)
    def fx(O,Z):
        if VT-.5<T<D2: O=fum(s,T,Z,O,[GS+VI(a,.1,b) for a,b in((-1,0),(0,.6),(.8,-.5),(-.5,-1))],50,1.0,.12,(.95,.86,.70),2.0*sm(VT-.5,VT,T)*(1-sm(D2-.6,D2,T)),(1.6,.3,0),1.1)
        if T<VT: O=fum(s,T,Z,O,[s.pt['v']['topo'],s.pt['v']['omE']],30,.7,.06,(.92,.92,.94),1.,(0,0,0),1.)
        if T>D4: O=queima(s,T,Z,O,1.1*sm(D4+.2,D4+.6,T),('omE','omD','topo'))
        return O
    s.fx.append(fx);s.p['flash']=.10*(1-sm(0,.1,t));return s
# ---- E: no meio da rua; a própria sombra
QE=E3+.35;EZ=VI(0,0,7.5);LEV=E1-.05
PE=planos([[(E0,(1.7,.75,5.7),(0,.35,7.4),-9,760),(E0+.8,(1.3,.60,5.9),(-.1,.42,7.4),-3,860),(E1-.02,(.9,.9,5.8),(0,.9,7.4),3,860)],
 [(E1,(.35,1.75,5.9),(0,1.66,7.5),0,860),(E1+.45,(.8,3.2,4.9),(0,1.2,7.5),3,760),(E2-.02,(2.8,11.5,-.8),(0,0,7.8),9,680)],
 [(E2,(-.75,1.66,6.25),(0,1.70,7.5),-6,940),(E3-.02,(-.25,1.72,6.15),(0,1.72,7.5),2,1040)],
 [(E3,(1.3,1.3,5.7),(0,1.75,7.5),6,820),(QE+.35,(1.0,1.2,5.6),(0,1.85,7.5),3,800),(FU+.3,(.7,.75,5.2),(0,2.25,7.5),0,700),(E4-.02,(-.6,.95,5.3),(0,2.15,7.5),-5,760)],
 [(E4,(-1.0,1.7,6.1),(0,1.74,7.5),4,900),(E5,(-.45,1.70,6.0),(0,1.74,7.5),0,1000),(E6-.02,(.30,1.72,6.2),(0,1.76,7.5),-5,1120)],
 [(E6,(1.1,1.5,5.6),(0,1.68,7.5),-6,860),(F0,(-.9,1.6,5.5),(0,1.68,7.5),6,880)]])
def nuvem(s,T,Z,O,p,f,vel=(0,0,0),R=1.):
    """a nuvenzinha de fumaça em cima dele"""
    if f<.03: return O
    P=[np.array(p,float)+VI(.62*R*math.cos(a)*b,2.62+.18*math.sin(a*3+T),.42*R*math.sin(a)*b) for a,b in((0,1),(1.05,.9),(2.1,1),(3.14,.95),(4.2,1),(5.2,.9),(0,0),(1.5,.45),(4.,.5))]
    O=fumaca(O,s.cm,Z,T,P,90,.45,.30,(.34,.42,.37),2.8*f,vel,2.2,3);return fumaca(O,s.cm,Z,T,[q+VI(-.05,.14,.02) for q in P],90,.45,.27,(.90,.98,.92),2.3*f,vel,2.2,8)
def E1_(t,d,T):
    s=av(T,PE,.03+.8*pul(T,E0+.02,5.),canto=SBR('v03',T));fu=sm(QE+.45,FU+.35,T);R=1.25*fu;s.d+=sombrinha(VI(0,1.0,7.5),R,T,1.9) if T>=E3 else []
    s.d+=guardasol((2.6,.55,9.2),40,0,68,T,vira=0.,bate=.0)
    s.d+=pombo(T,(-1.5+.25*(T-E2),.03,8.3),0 if 1 else 0,T*7,1.) if T>E3 else []
    lv=sm(LEV,LEV+.30,T)
    if lv<1: s.g3('vampiro',(0,1.72-(.90-.0)*(1-lv),7.5-.0),T,180-30*(1-lv),.2,ch='v',modo='pe',arf=84*(1-lv),pes=((.22,.10,.05),(-.24,.10,-.05)),me=(-420,120,60) if lv<.5 else None,md=(420,60,60) if lv<.5 else None,mE='aberta',mD='aberta',ab=.05 if T<E0+.7 else 1.0,medo=.5*(T>E0+.7),olha=None)
    elif T<E2:
        f=1.;w=T*13;s.g3('vampiro',(.12*math.sin(T*5),1.72+.05*abs(math.sin(w)),7.5),T,45*math.sin(T*5),.2,ch='v',me=(-330,-190+90*math.sin(T*21),120),md=(330,-190+90*math.cos(T*19),120),mE='aberta',mD='aberta',boca=.8,grito=.4,medo=1.,ab=1.15,treme=1.,sobe=1.,cab=(26*math.sin(T*8),0,0),pes=((.13,.08+.16*max(0,math.sin(w)),.05),(-.13,.08+.16*max(0,-math.sin(w)),-.02)))
    elif T<E3:
        k=sm(ww('n11','gênio',-.10),ww('n11','gênio',.10),T);s.g3('vampiro',(0,1.72,7.5),T,0,.2,ch='v',me=(-150,170-330*k,260),mE='aponta',md=(300,500,120),ab=.7+.5*k,sorri=.75*k,boca=.25*k,sobe=k,treme=.5*(1-k),medo=.3*(1-k),olha=None,cab=(8*math.sin(T*3)*(1-k),-3-5*k,0))
    elif T<E4:
        so=sm(QE+.35,QE+.55,T);pu=sm(QE-.2,QE+.05,T)*(1-so);p=fuma(s,T,(0,1.72,7.5),0,dl=(-.62,.18,.75),L=.95,aceso=1.,afasta=so,uma=True,torce=0.,md=(320,420-560*sm(FU+.45,FU+.7,T),200),mD='solta' if T<FU+.5 else 'aberta',ab=.45+.6*so*(1-fu),sorri=.85*so,boca=.55*so*(1-sm(QE+1.2,QE+1.5,T)),cab=(0,-16*so*(1-sm(FU+.2,FU+.6,T)),0),lat=6*math.sin(T*2)*fu)
    else:
        es=sm(E5-.05,E5+.35,T);a,g=ginga(T,'v03');c=T>=E6-.1
        k=dict(rumo=0,dl=(-.62,.05,.75),L=.90,aceso=1.,afasta=0.,torce=0.)
        ombro_=dict(me=(-190,330,330),mE='segura')
        kk=dict(ab=.40+.20*es+.45*c,sorri=.8*(1-es)+.2*c,boca=fal(T,'v03',g=1.) if c else .0,sobe=.7*es,md=(300,560,120) if es<.1 else (145,-105+18*math.sin(T*9),60),mD='solta',cab=(0,-3,12*es*math.sin(T*1.6)),medo=.0,lat=4*math.sin(T*2.),olha=None if es<.2 or c else VI(-1.2,3.0,5.5))
        if c: kk.update({q:v for q,v in g.items()});kk['cab']=g['cab']
        s.g3('vampiro',(0,1.72,7.5),T,0,.2,ch='v',**dict(ombro_,**kk));p=s.pt['v'];h=p['mE'];dd=un_(VI(-.90,.34,.10));M_,e=bomba(h-dd*.10,dd,.50,1.,0.,T);s.d+=M_;p['pt']=e;p['dir']=dd
    def fx(O,Z):
        p=s.pt['v']
        if T<E2:
            O=CI.faiscas(s.cm,Z,T,E0,(0,.1,7.5),(0,.8,0),170,5.,1.0,SB([[.9,.85,.8],[.6,.55,.5],[.4,.37,.33],[.2,.18,.16]])*.6,O,5,1.8);O=fum(s,T,Z,O,[VI(1.0*math.cos(a),.1,7.5+1.0*math.sin(a)) for a in np.arange(9)*.7],80,1.2,.24,(.70,.67,.62),3.*pul(T,E0-.05,1.5),(0,.1,-.3),1.4);O=queima(s,T,Z,O,.5+1.4*lv,('omE','omD','topo','coE','coD'))
        elif T<E3: O=queima(s,T,Z,O,1.2,('omE','omD','topo'))
        else:
            O=queima(s,T,Z,O,1.2*(1-sm(.3,.9,fu)),('omE','omD','topo'));O=rolo(s,T,Z,O,p['pt'],.6,1.,1.2,.06)
            if QE+.35<T<E4:
                q=sm(QE+.35,QE+.5,T)*(1-sm(QE+1.4,QE+1.8,T));O=fumaca(O,s.cm,Z,T,[p['boca']+VI(0,.05+.18*i,-.10-.02*i) for i in range(8)],100,1.6,.17,(.90,.98,.92),3.6*q,(0,1.3,.10),1.2,4)
            O=nuvem(s,T,Z,O,VI(0,0,7.45),fu)
        return O
    s.fx.append(fx);s.p['flash']=.55*(1-sm(0,.16,t))+.10*pul(T,E3,9);return s
# ---- F: a nuvem vai embora, o passo que falta, o pulo
F1Z=9.75;zF=lambda T:float(np.interp(T,[F0,F0+.55,F1,F2-.15],[7.5,7.7,9.75,9.75]));PF_=VI(.25,0,12.75)
def pul_(T):
    u=np.clip((T-PU)/(F3-PU),0,1);return VI(.25*u,1.72+.15*u+1.15*4*u*(1-u),9.75+3.0*u)
PF=planos([[(F0,(-1.8,1.4,5.8),(0,1.95,7.7),-6,760),(F1-.02,(-1.9,1.5,7.6),(.1,1.7,9.3),4,820)],
 [(F1,(.75,.32,11.9),(0,.40,9.9),5,860),(F1+.9,(.45,.30,11.6),(0,.55,9.8),-2,900),(F2-.02,(.40,.85,11.4),(0,1.45,9.75),-5,900)],
 [(F2,(-2.4,1.2,10.6),(.0,1.6,10.0),-5,720),(PU+.1,(-2.5,1.2,11.0),(.1,1.95,10.6),0,700),(F3,(-2.4,1.4,11.6),(.2,1.75,12.4),6,720)],
 [(F3+.001,(1.4,1.45,11.2),(.2,1.45,13.2),-6,760),(F4-.02,(.8,1.65,11.6),(.15,1.62,13.6),0,860)],
 [(F4,(-1.35,1.75,13.1),(.15,1.52,14.7),6,880),(F5-.02,(-.95,1.70,13.2),(.12,1.52,14.5),-3,960)],
 [(F5,(-1.0,1.3,10.7),(.2,1.72,13.2),-6,800),(G0,(1.0,1.5,10.7),(.2,1.80,13.2),5,860)]])
def F1_(t,d,T):
    s=av(T,PF,.03+.45*pul(T,F3,5.),forno=1.,canto=SBR('v04',T));vn=ww('n13','leva',-.05);dr=max(0,T-vn);cx_=VI(3.2*dr*dr+.5*dr,0,zF(T)+.3*dr);fu=1-sm(F1-.25,F1+.1,T);fr=1-sm(F1-.6,F1-.1,T);p=s.pt
    if T<F1:
        s.d+=sombrinha(VI(cx_[0],1.0,cx_[2]),1.2*fr,T,1.9);k=sm(vn,vn+.4,T);s.g3('vampiro',em(min(.35,.5*dr),zF(T)),T,60*(1-0) if 0 else 180-0 if T<vn-.1 else 0+30*0,.2,ch='v',modo='anda' if T>vn else 'pe',fase=T*9,passo=.36,me=(-200,-260*k+400*(1-k),260),md=(260,-240*k+400*(1-k),260),mE='aberta',mD='aberta',ab=.6+.5*k,medo=.9*k,boca=.6*k,olha=VI(cx_[0],2.9,cx_[2]))
    elif T<PU:
        k=sm(PU-.38,PU-.08,T);s.g3('vampiro',em(0,9.75),T,180,.2,ch='v',modo='pe',me=(-300,420+200*k,60-360*k),md=(300,420+200*k,60-360*k),mE='aberta',mD='aberta',q0=(0,-.26*k,0),incl=30*k,ab=1.1,mau=.7*k,medo=.7*(1-k),boca=.4,treme=.8,olha=VI(0,.2,12.2),pes=((.12,.08,.10+.10*math.sin(T*18)*(1-k)),(-.12,.08,-.08)))
    elif T<F3:
        u=(T-PU)/(F3-PU);o=pul_(T);s.g3('vampiro',tuple(o),T,180,.2,ch='v',modo='pe',arf=0,incl=24,pes=((.16,.52,.55),(-.16,.38,-.50)),me=(-330,-140,320),md=(330,-140,320),mE='aberta',mD='aberta',boca=.9,grito=.5,ab=1.1,mau=.3)
    elif T<F4:
        u=T-F3;z=12.75+.55*(1-math.exp(-u*5));lv=sm(.75,1.05,u);s.g3('vampiro',(.25,1.87-.42*(1-lv),z),T,180 if u<.95 else 0+180*0 if u>1.6 else 180*(1-sm(.95,1.6,u)),.2,ch='v',modo='pe',q0=(0,0,0),pes=((.20,.08+.42*(1-lv),.35*(1-lv)),(-.20,.08+.42*(1-lv),-.25*(1-lv))),incl=18*(1-lv),me=(-300,560-820*lv,200),md=(300,560-820*lv,200),mE='punho' if lv>.5 else 'aberta',mD='punho' if lv>.5 else 'aberta',ab=.8+.3*lv,sorri=.95*lv,boca=.65*lv)
        padeiro(s,T,ab=1.1,sobe=.8,boca=.3,olha=p['v']['olhos']);s.d+=prato(T)
    elif T<F5:
        q=sm(ww('n15','queijo',-.05),ww('n15','é',.05),T);pp=mx(PZ,VI(.10,1.47,14.55),q);padeiro(s,T,x=.6,sorri=.8,ab=.9,me=tuple((loc(pp+VI(.12,-.02,.12),VI(.6,1.87,16.85),0.)) if q<.98 else (-210,520,300)),mE='pinca');s.g3('vampiro',em(.05,13.95),T,0 if 0 else 180,.2,ch='v') if 0 else s.g3('vampiro',(.1,1.87,14.05),T,150 if 0 else 0+180*0+165,.2,ch='v',me=(-60,300,340),md=(90,300,340),mE='aberta',mD='aberta',sorri=.95,boca=.35,ab=1.15,sobe=.9,olha=pp)
        s.d+=pao_q(pp,1.9);p['pao']=pp
    else:
        a,g=ginga(T,'v04');s.g3('vampiro',(.2,1.87+.05*abs(math.sin(T*10.9))*a,13.2),T,0,.2,ch='v',**dict(g,me=(-250,-330+30*math.sin(T*8),130),mE='aberta',md=(330,-150+90*math.sin(T*10.9),110),mD='punho',boca=fal(T,'v04',g=1.),sorri=.55,ab=.85,sobe=.3));pp=p['v']['mE']+VI(0,.035,0);s.d+=pao_q(pp,1.9);p['pao']=pp;padeiro(s,T,ab=.4,sorri=0.,mau=.4,cab=(0,0,7))
    def fx(O,Z):
        v=p['v']
        if T<F1: O=nuvem(s,T,Z,O,cx_,fu,(2.5*min(1,dr*2),0,.3));O=queima(s,T,Z,O,1.4*sm(vn+.45,vn+.9,T),('omE','omD','topo'))
        elif T<F3: O=queima(s,T,Z,O,1.9,('omE','omD','topo','coE','coD')+(('peE','peD') if T>PU else ()));O=fum(s,T,Z,O,[v['omE'],v['omD']],40,.9,.07,(.25,.24,.24),1.4,(0,0,-.6 if T>PU else 0),1.1)
        elif T<F4: O=fum(s,T,Z,O,[VI(.25+a,.2,12.8) for a in(-.4,0,.4)],60,.8,.16,(.80,.76,.70),2.6*pul(T,F3,2.),(0,0,-.4),1.2);O=fum(s,T,Z,O,[v[k]+VI(0,.05,0) for k in('omE','omD','topo')],44,.9,.08,(.93,.93,.95),1.7*math.exp(-(T-F3)*.7),(0,0,0),1.1)
        else: O=brilho_ouro(O,s,Z,T,p['pao']+VI(0,.05,0),1.)
        return O
    s.fx.append(fx);s.p['flash']=.12*(1-sm(0,.1,t))+.20*pul(T,F3,8);return s
# ---- G: só aceito Pix
CEL=VI(MESA[0],.917,MESA[1]);TP=G4
PG=planos([[(G0,(-.55,1.75,14.35),(.35,1.78,16.6),5,760),(G1-.02,(-.25,1.78,14.5),(.42,1.80,16.7),0,840)],[(G1,(.45,1.72,14.75),(.40,1.70,16.6),-3,820),(G2-.02,(.35,1.74,15.0),(.40,1.72,16.6),3,860)],
 [(G2,(-.75,1.75,15.1),(.2,1.70,13.6),-6,700),(G3_-.05,(-.35,1.85,14.6),(.2,1.65,13.3),0,700),(G3_+.35,(.75,1.95,12.6),(2.1,1.0,-1.3),3,720),(ww('n17','lado',.0),(1.85,1.6,3.0),(2.3,.98,-1.3),0,760),(ww('n17','rua',.1),(2.10,1.36,-.20),(2.3,.97,-1.3),-4,860),(G4,(2.2,1.30,-.36),(2.3,.98,-1.3),-4,900)],
 [(G4+.001,(.50,1.66,12.0),(.20,1.74,13.3),4,820),(FIM,(.28,1.72,12.35),(.20,1.76,13.3),-2,900)]])
def G1_(t,d,T):
    s=av(T,PG,forno=1.);p=s.pt;qr=sm(G1-.10,G1+.15,T);v3_=T>=G2
    if T<G2:
        padeiro(s,T,x=.45,z=16.75,boca=fal(T,'p01',g=1.),sorri=.0,ab=.52,mau=.25,me=(-215,250+300*(1-qr),420),mE='pinca',md=(230,500,320),cab=(0,0,6*math.sin(T*2)),sobe=.4*qr);h=p['p']['mE']+VI(0,.13,-.03)
        if qr>.05: s.d+=[(roda(caixa((-.115,-.115,.0),(.115,.115,.012),BUS2,so=True),0,1.,h,0,5),BUS2),(roda(quad((.10,-.10,-.002),(-.20,0,0),(0,.20,0),QRM,(0,1,1,0),(0,0,-1),so=True),0,1.,h,0,5),QRM)]
        if T<G1: pass
    ta=dict(modo='pe',sorri=.0,ab=1.1)
    if G2<=T<G3_+.5:
        k=math.sin(T*15);s.g3('vampiro',(.2,1.87,13.4),T,180,.2,ch='v',me=(-190,640+50*k,120),md=(190,640-50*k,120),mE='solta',mD='solta',ab=1.1,sobe=.7,medo=.35,olha=VI(0,.9,14.2) if T<G3_-.35 else VI(1.5,1,0));padeiro(s,T,x=1.4,ab=.5)
    if G3_+.2<T<G4: s.d+=pombo(T,(CEL[0]+.17,CEL[1],CEL[2]+.06),185+12*math.sin(T*1.3),T*3 if 0 else 0,.8,vira=20*math.sin(T*2.2))
    s.d+=cel(CEL,18,0,1.35,1. if (T*2.6)%1<.7 else 0.)
    if T>=G4: g=fal(T,'v05',g=.9);k=sm(ww('v05','não',-.1),ww('v05','não',.2),T);s.g3('vampiro',(.2,1.87,13.3),T,0,.2,ch='v',me=(-210,-40-60*k,90) if k>.05 else (-250,760,60),md=(210,-40-60*k,90) if k>.05 else (250,760,60),mE='aberta',mD='aberta',boca=g,ab=.9-.35*k,medo=.8,sobe=.7,cab=(0,6*k,7*k),olha=None if k>.5 else VI(1.5,1.1,0));padeiro(s,T,x=-.7,ab=.5,sorri=.7)
    def fx(O,Z):
        if G3_+.2<T<G4: O=lampejo(O,s.cm,CEL+VI(0,.03,0),.10,(1.2,.8,.4),.04)
        return O
    s.fx.append(fx);s.p['flash']=.10*(1-sm(0,.1,t));s.p['fade']=sm(FIM-.22,FIM-.02,T);return s
def zo(P,*ks):
    for i,k in enumerate(ks[:len(P)]): P[i][:]=[(*q[:4],q[4]*k) for q in P[i]]
zo(PA,1.45,1.12,1.45,1.25,1.25,1.);zo(PC,1.1,1.25,1.15);zo(PD,1.1,1.2,1.05,1.15,1.15);zo(PE,1.1,1.05,1.25,1.05,1.25,1.15);zo(PF,1.1,1.1,1.15,1.1,1.15,1.15);zo(PG,1.35,1.5,1.2,1.35)
CENAS=[(0,A1),(B0,B1),(C0,C1),(D0,D1),(E0,E1_),(F0,F1_),(G0,G1_)]
onibus(0,0);C3.pronto()
