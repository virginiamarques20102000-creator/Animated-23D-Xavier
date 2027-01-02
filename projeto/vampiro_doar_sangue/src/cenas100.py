# ================= O VAMPIRO FOI DOAR SANGUE
def C_w(k,p,x=-.10,n=0): return ww(k,p,x,n)
a1=C_w('n01','morre');a2=v0('p01')-.16;a3=v0('v01')-.12
B0=v0('n02')-.14;b1=C_w('n02','por');b2=v0('p02')-.18;b3=v0('v02')-.12
C0=v0('n03')-.18;c1=C_w('n03','soltando');c2=C_w('n03','e')
D0=v0('n04')-.18;d1=v0('n05')-.10;DL=C_w('n05','levantou',-.02);d2=C_w('n05','dançar',-.12);d3=v0('p03')-.14;d4=C_w('p03','qual')
E0=v0('n06')-.22;e1=C_w('n06','procurar');e2=v0('p04')-.16;e3=v0('p05')-.12
F0=v0('n07')-.20;f1=C_w('n07','corrida',-.12);f2=fv('n07')+.10
G0=v0('n08')-.20;GS=C_w('n08','saiu',-.05);g1=fv('n08')+.05;g2=v0('v03')-.20;g3=v0('p06')-.16;g4=v0('v04')-.12
H0=v0('n09')-.22;h1=C_w('n09','e');HC_=C_w('n09','começou',-.05,1);h2=fv('n09')+.02;h3=v0('p07')-.15;h4=C_w('p07','só',-.10);h5=v0('p08')-.12;h6=v0('v05')-.12
I0=v0('n10')-.18;iLan=C_w('n10','pensou',-.12);IA=fv('n10')+.02;IP=IA+.95;i2=v0('n11')-.10;i3=C_w('n11','mas',-.06)
J0=v0('n12')-.18;j1=v0('p09')-.14;j2=v0('v06')-.12;j3=C_w('v06','o',-.12);JM=fv('v06')+.28
ENFP=(-1.02,0,.15)
def treme_(T,f=1.): return VI(math.sin(T*47)*.004,math.sin(T*53+1)*.003,math.sin(T*41+2)*.004)*f
PA=planos([[(0,(.10,1.48,-1.75),(-.34,1.16,.45),6,1100),(.9,(.06,1.46,-1.50),(-.32,1.18,.45),1,1130),(a1-.01,(-.10,1.42,-1.05),(-.15,1.26,.5),-3,1160)],
 [(a1,(.62,1.52,-.52),(.00,1.395,.52),-4,1180),(a2-.01,(.46,1.46,-.34),(.00,1.395,.52),2,1330)],
 [(a2,(-.10,1.36,-1.75),(-.80,1.38,.10),3,1060),(a3-.01,(-.22,1.42,-1.45),(-.84,1.42,.10),-1,1120)],
 [(a3,(.10,1.05,-1.30),(.02,1.32,.6),-5,1000),(a3+1.0,(.22,1.15,-1.05),(.02,1.34,.6),4,1100),(B0-.01,(-.10,1.18,-.95),(.02,1.35,.6),-2,1160)]])
def A1(t,d,T):
    c=SBR('v01',T) if T>=a3 else 0.;s=sl(T,PA,canto=c,trem=.02+.05*pul(T,a2-.05,4));s.d+=ventil((-.6,2.66,.3),T);med=1-sm(a3-.1,a3+.1,T)
    if T<a3:
        v=vamp(s,T,ab=1.12,medo=.95,treme=1.1,cab=(-16*(T<a2)+4*math.sin(T*9),-3,3*math.sin(T*23)),me=(-400,600,270),md=(400,600,270),mE='punho',mD='punho',incl=-9);e=beck9(s,T,.36,dl=(.55,-.14+.05*math.sin(T*31),.85) if T<a1 else (-.95,-.10+.05*math.sin(T*31),.45))
    else:
        g=T*2*np.pi*1.45;v=vamp(s,T,ab=.55,sorri=.55,boca=bo('v01',T,1.),cab=(10*math.sin(g*.5),-7*c,9*math.sin(g*.5)),me=(-255,250,360),mE='pinca',md=(400,610,270),tor=5*math.sin(g*.5),lat=4*math.sin(g*.5));e=beckm(s,T,.40,dl=(-.35,.85,.45))
    k=sm(.1,a1-.2,T)
    if T<a1: tp=VI(-.13,1.36,.30)+VI(-.13,.03,-.16)*(1-k)+treme_(T,.4);u=VI(.93,-.07,.30)
    elif T<a2: tp=VI(-.20,1.33,.25)+VI(.03*math.sin(T*3),.02*math.sin(T*4),0);u=VI(.80,-.05,.60)
    elif T<a3: tp=VI(-.38,1.30,-.10)+VI(0,.015*math.sin(T*5),0);u=VI(.93,.10,-.35)
    else: tp=VI(-.42,1.18,.20);u=VI(.85,-.10,.45)
    p=aplica(s,T,tp,u,.92,.75,sorri=.95,boca=bo('p01',T),ab=.95,cab=(-8 if T<a2 else 0,2,6*math.sin(T*2.4)),olha=tuple(s.pt['v']['olhos']) if T<a2 or T>a3 else None)
    b=soro(s,T,(.92,0,.92),.12,0.,liga=s.pt['v']['coD']+VI(0,.03,-.03),fluxo=0.)
    def fx(O,Z):
        O=fumo(s,T,Z,O,e)
        if T<a3: O=suor(O,s,Z,T);O=brilha(O,s,T,tp,.55*pul(T,.35,3.)+.8*pul(T,a1+.15,3.)+.10,(1.0,1.1,1.0),.008)
        return O
    s.fx.append(fx);return s
PB=planos([[(B0,(.75,1.52,-1.25),(.35,1.28,.6),-3,960),(b1-.01,(.35,1.46,-1.05),(.35,1.28,.7),1,1060)],
 [(b1,(2.02,1.16,.06),(2.50,.94,.66),-5,1260),(b2-.01,(2.14,1.06,.22),(2.52,.94,.68),3,1480)],
 [(b2,(.66,1.38,-.92),(-.60,1.45,.30),-3,1060),(b3-.01,(.56,1.42,-.80),(-.66,1.48,.30),2,1120)],
 [(b3,(.20,1.46,-1.05),(-.10,1.40,.52),4,1080),(C0-.01,(.12,1.43,-.82),(-.10,1.41,.52),-2,1130)]])
LAN=(2.50,.885,.68)
def B1_(t,d,T):
    s=sl(T,PB);s.d+=ventil((-.6,2.66,.3),T);olho=T<b1;v=vamp(s,T,ab=.50 if T>b1 else .8,olha=(2.5,.95,.7) if olho else None,sorri=.5*(T>fv('v02')-.5) if T>b3 else .35,boca=bo('v02',T) if T>b3 else .25*olho,cab=(0,0,0) if olho else (-24 if T<b3 else -4,-5,5*math.sin(T*2)),me=(-400,610,250) if T<b3 else (-250,265,350),mE='solta' if T<b3 else 'pinca',bico=.6*pul(T,fv('v02')-.1,2.)*0)
    e=beck9(s,T,.36,dl=(.45,-.12,.9)) if T<b3 else beckm(s,T,.38,dl=(-.35,.85,.45));balc(s,T,LAN,20);soro(s,T,(.92,0,.92),.12,0.,liga=v['coD']+VI(0,.03,-.03),fluxo=0.)
    if T>=b2: p=enf(s,T,(-.98,0,.02),rumo=40,sorri=.7,boca=bo('p02',T),cab=(6,4,4*math.sin(T*3)),me=(-60,400,330),md=(130,430,300),mE='pinca',mD='segura');prancheta(s,p)
    if b1<=T<b2: s.l[1]=((2.50,1.95,.62),(.95,.78,.5),.05,0);s.foco=540;s.dof=1.9
    def fx(O,Z):
        O=fumo(s,T,Z,O,e)
        if b1<=T<b2: O=brilho8(O,s,Z,T,VI(*LAN)+VI(0,.10,0),.28,.16);O=brilha(O,s,T,VI(*LAN)+VI(0,.14,.0),.03,(.5,1.0,1.5),.10)
        if T>b3: O=fum(s,T,Z,O,v['boca']+VI(0,0,-.03),26,.5,.03,(.50,.78,.55),1.4*sm(fv('v02')-.15,fv('v02')+.1,T),(.05,0,-.5),1.1)
        return O
    s.fx.append(fx);return s
HB=(.79,1.88,.92)   # bolsa pendurada
PC=planos([[(C0,(.22,1.02,-.10),(.50,.84,.56),5,1150),(C0+.9,(.52,1.20,.10),(.62,1.12,.72),0,1100),(c1-.01,(.72,1.58,.16),(.78,1.66,.92),-3,1150)],
 [(c1,(.62,1.70,.20),(.78,1.72,.92),4,1100),(c2-.01,(.88,1.76,.02),(.78,1.74,.92),-2,960)],
 [(c2,(.45,1.35,-2.05),(.05,1.35,.6),-4,900),(D0-.01,(.05,1.45,-1.55),(.10,1.40,.6),2,1000)]])
def C1_(t,d,T):
    k=sm(C0+.05,c1-.1,T);ch=.12+.70*sm(C0+.9,c2,T);s=sl(T,PC,verde=.5*sm(c1,D0,T));s.d+=ventil((-.6,2.66,.3),T);v=vamp(s,T,ab=.34,sorri=.75,cab=(6,-6,5*math.sin(T*1.6)));e=beck9(s,T,.34,dl=(-.45,-.08,.9));soro(s,T,(.92,0,.92),ch,1.,liga=v['coD']+VI(0,.035,-.02),fluxo=k);balc(s,T,LAN,20)
    a=v['coD']+VI(0,.05,-.02);s.d+=seringa(a+VI(-.01,-.02,0),VI(.2,-.45,.85),.13,.3) if T<c1 else []
    if T>c2-.3: q=sm(c2+.9,c2+1.25,T);p=enf(s,T,(1.35,0,.55),rumo=-52+20*q,sorri=.35+.5*q,ab=.7,cab=(-20*(1-q),-14*(1-q),12*q*math.sin(T*3)),me=(-190,250-20*q,330),md=(250,500-260*q,300),mE='pinca',mD='aberta' if q>.5 else 'solta')
    s.l.append(((HB[0],HB[1]-.1,HB[2]-.25),(.04,.30*sm(C0+1,c1+.4,T),.06),.1,0))
    def fx(O,Z):
        O=fumo(s,T,Z,O,e);b=VI(*HB);return fum(s,T,Z,O,[b,b+VI(.05,-.02,0),b+VI(-.05,-.02,0)],46,.85,.055,(.36,.78,.42),2.0*sm(c1-.25,c1+.35,T),(.05,0,-.04),1.7)
    s.fx.append(fx);return s
LT=(-.2,0,2.15)
PD=planos([[(D0,(-2.0,1.60,-1.0),(-1.7,1.10,2.2),-4,860),(d1-.01,(.9,1.55,-1.0),(.2,1.10,2.2),3,900)],
 [(d1,(1.25,1.50,.05),(-.15,1.0,2.3),3,960),(DL,(.75,1.42,.10),(-.18,1.12,2.2),-1,1020),(d2-.01,(.35,1.45,-1.1),(-.2,1.25,1.5),1,930)],
 [(d2,(-.55,.95,-2.3),(-.05,1.05,.3),-5,880),(d3-.01,(.35,1.10,-1.9),(-.05,1.10,.3),4,930)],
 [(d3,(.50,1.52,-1.30),(.0,1.42,.3),3,1160),(d4-.01,(.25,1.50,-1.05),(.0,1.45,.3),-2,1260)],
 [(d4,(-.35,.80,-1.9),(.0,.95,.3),-3,920),(E0-.01,(.10,1.15,-1.65),(.0,1.12,.3),3,980)]])
def deitado(s,T,x,q,ch,z=2.15,**kw):
    """deitado na maca, cabeça em +z"""
    k=dict(modo='pe',arf=-82,me=(-300,640,110),md=(300,640,110),ab=.3,sorri=.5);k.update(kw);return s.g3(q,(x,1.72-.78,z+.0),T,0,.3,ch=ch,**k)
def _leito(s,T,x,ch,q,**kw):
    c=VI(x,.93,2.72);o=VI(x,1.72+.02,2.05);return s.g3('vampiro',tuple(o),T,0,.3,ch=ch,queim=q,**dict(dict(modo='senta',incl=-52,pes=((.11,.86,.78),(-.11,.86,.78)),me=(-230,560,330),md=(230,560,330),ab=.32,sorri=.7,cab=(0,10,0)),**kw))
def D1_(t,d,T):
    vr=.5+.5*sm(D0,E0,T);s=sl(T,PD,q='enf',verde=vr*.45);lev=sm(DL,DL+.45,T)
    for x,ch,q in((-2.75,'p1',PA1),(2.75,'p2',PA2)):
        w=T*2.2+x;p=_leito(s,T,x,ch,q,cab=(18*math.sin(w*.4),8,12*math.sin(w)),me=(-280,300+90*math.sin(w),330) if T>d1 else (-230,560,330),boca=.3*abs(math.sin(w*1.3)));manga(s,p,MANG[q]);b=soro(s,T,(x+.62,0,2.75),.35+.3*(1-vr),1.,liga=p['coD'],fluxo=1.)
    if T<DL:
        o=_leito(s,T,LT[0],'o',OSV,ab=.28 if T<DL-.25 else 1.1,incl=-52+44*sm(DL-.5,DL,T));gesso(s,o);b=soro(s,T,(LT[0]+.62,0,2.75),.7,1.,liga=o['coD'],fluxo=sm(D0+.3,d1+.6,T))
    else:
        u=sm(DL,d2-.05,T);w=T*2*np.pi*1.05;gir=(T-d2)*150*sm(d2,d2+.3,T)*(T<d3) if T>d2 else 0;rm=gir+22*math.sin(w);z=1.35+(0.3-1.35)*u if T<d2 else .3;y=1.72+.30*math.sin(np.pi*min(1,u))*(T<d2)
        fal_=bo('p03',T);o=s.g3('vampiro',(-.05+.14*math.sin(w),y-.04*abs(math.sin(w)),z),T,rm,.3,ch='o',queim=OSV,modo='anda',fase=w,passo=.10,me=(-320,250+80*math.sin(w),330) if T<d4 else (-120-180*abs(math.sin(T*2.2)),760,260),md=(330,330,300),mE='aberta' if T<d4 else 'aponta',mD='segura',sorri=.95,ab=1.05 if T<d4 else .85,boca=max(fal_,.25*abs(math.sin(w*2))*(T<d3)),lat=8*math.sin(w),cab=(0,14*(T>d4),11*math.sin(w)),sobe=.5);gesso(s,o);h=o['mD'];b=soro(s,T,(h[0]+.0,0,h[2]-.0),.6,1.,180.,liga=o['coD'],fluxo=1.)
    s.d+=cab_(o,[]);s.d+=bigode(o,e=1.1);manga(s,o,MANG[OSV],.5)
    def fx(O,Z):
        O=fum(s,T,Z,O,[b,b+VI(.05,0,0)],30,.8,.05,(.36,.74,.42),1.4,(.05,0,0),1.6)
        for x in(-2.13,3.37): O=fum(s,T,Z,O,VI(x-.13,1.88,2.75),22,.7,.05,(.36,.74,.42),1.1,(.05,0,0),1.6)
        return fum(s,T,Z,O,VI(o['pe'+'E'][0],.1,o['peE'][2]),22,.35,.12,(.60,.56,.50),1.6*pul(T,DL+.42,3.),(0,.1,-.2),.9)
    s.fx.append(fx);return s
PE=planos([[(E0,(.95,1.72,-1.50),(-.20,1.28,.85),-4,960),(e1-.01,(.50,1.62,-1.20),(-.24,1.34,.85),2,1040)],
 [(e1,(.10,1.50,-1.25),(-.34,1.34,.85),4,980),(e2-.01,(-.05,1.55,-1.0),(-.38,1.42,.85),-1,1060)],
 [(e2,(.02,1.62,-.52),(-.42,1.60,.72),-3,1120),(e3-.01,(-.12,1.64,-.36),(-.42,1.61,.72),2,1240)],
 [(e3,(.62,1.46,.20),(.0,1.12,1.42),4,1120),(F0-.01,(.52,1.42,.34),(.0,1.12,1.42),-2,1200)]])
def E1_(t,d,T):
    s=sl(T,PE,q='cir',verde=.55);s.d+=lampC((.05,2.34,.75),T);w=T*2.1;pr=e1<T<e2
    c=s.g3('vampiro',(-.55,1.72-.02*abs(math.sin(w)),.80),T,30+(22*math.sin(w*.8) if pr else -16 if T>=e2 else 0),.3,ch='c',queim=CIRU,modo='pe',ab=.36,boca=bo('p04',T),me=(-240,420,330) if not pr else (-150+120*math.sin(w),330+260*math.sin(w*.6)**2,300),md=(250,430,330) if T<e2 else (330,150,160),mE='solta',mD='solta',sorri=0.,cab=((28*math.sin(w*.9),16,0) if pr else (10*math.sin(w*.7),0,8*math.sin(w*.5))),sobe=.7,lat=3*math.sin(w*.6))
    s.d+=oculosf(c);manga(s,c,MANG[CIRU])
    u=sm(e3-.15,e3+.1,T);p=s.g3('vampiro',(0,1.70,1.06),T,0,.3,ch='p',queim=PA3,modo='senta',incl=-74+22*u,pes=((.10,.84,.9),(-.10,.84,.9)),me=(-250,520,60),md=(250,520,60),ab=.30+.35*u,boca=bo('p05',T),sorri=.15,cab=(-18*u,24*u+4,-5*u));s.d.append(almof((-.40,.84,.08),(.40,1.17,1.12),COBV,e=.6));manga(s,p,MANG[PA3],.5);b=soro(s,T,(.72,0,1.75),.6,1.,liga=p['coD'],fluxo=1.)
    tl=np.linspace(0,1,90);x0=1.95;f=(tl*3-T*.9)%1;y=.20*np.exp(-((f-.5)/.025)**2)-.08*np.exp(-((f-.56)/.02)**2);s.d+=[almof((1.5,1.05,1.9),(2.3,1.72,2.45),ESB_,e=.2),cxs((1.56,1.12,1.885),(2.24,1.64,1.90),VIDE),tubo3(np.stack([1.60+.60*tl,1.36+y,0*tl+1.875],1),.0075,NEOV,5)]
    s.fx.append(lambda O,Z:fum(s,T,Z,O,b,30,.8,.05,(.36,.74,.42),1.4,(.05,0,0),1.6));return s
PAL100=mat('pal100',c=(.55,.85,.80),ru=.8,tipo=11)
VZ=lambda T:5.6*(T-F0)+.9*(T-F0)**1.5
PF=planos([[(F0,(.9,.62,-1.6),(-.1,.95,3.2),-6,760),(f1-.01,(-.6,.95,VZ(f1)-.9),(.1,1.0,VZ(f1)+3.4),4,800)],
 [(f1,(-1.45,1.55,VZ(f1)+5.6),(.2,1.0,VZ(f1)+2.2),-5,820),(f2-.01,(-.2,1.1,VZ(f2)+5.0),(.0,1.05,VZ(f2)+2.),4,860)],
 [(f2,(1.25,2.35,VZ(f2)+4.9),(-.1,.8,VZ(f2)+1.9),5,800),(G0-.01,(.55,.70,VZ(G0)+4.6),(-.1,1.05,VZ(G0)+2.),-5,860)]])
def F1_(t,d,T):
    s=sl(T,PF,q='corr',verde=.35,trem=.05);z=VZ(T);P=[]
    for i,(x,q,dz,col) in enumerate(((-.72,PA1,.0+.55*math.sin((T-F0)*2.1),COBA),(.72,PA2,.15-.55*math.sin((T-F0)*2.1),COBV))):
        zz=z+dz+2.;w=T*6+i*2;em=5*max(0,math.sin((T-f2)*5+i*3))*(T>f2);s.d+=maca((x,0,zz),180,giro=zz*200,col=col,rol=2.0*math.sin(w),enc=-em)
        p=s.g3('vampiro',(x,1.72+.10+.02*math.sin(w*2),zz-.25),T,180,.3,ch=f'c{i}',queim=q,modo='senta',incl=26,pes=((.20,.90,.45),(-.20,.90,.45)),me=(-250,420,430) if i else (-330,110+50*math.sin(w),300),md=(250,420,430),mE='segura' if i else 'punho',mD='segura',ab=.62,boca=.75,sorri=.9,grito=.25,cab=(8*math.sin(w*.4),-20,8*math.sin(w*.7)));manga(s,p,MANG[q]);b=VI(x-.33,1.86,zz-.85);s.d+=[tubo3([(x-.33,.66,zz-.85),(x-.33,1.92,zz-.85)],.012,CROM,8)]+bolsa(b,T*3,.6,1.,90);P+=[b]
        for r_ in(-1,1): P.append(VI(x+.3*r_,.12,zz-.8))
    zf=VZ(f1)+.6;u=T-(F0+1.05);ps=[]
    for i in range(16):   # papéis da prancheta voando
        a=_pt[i];k=max(0,T-F0-.35-.14*i);zz=3+i*1.35;q=VI(-1.4+2.8*a[0],.3+1.5*min(1,k*3)*a[1]+.1*math.sin(T*3+i),zz+2.2*min(1,k)*a[2])
        if k>0: s.d.append((roda(caixa((-.10,-.001,-.14),(.10,.001,.14),PANB,so=True),T*200*a[3]+i*50,1.,q,T*260*a[1],T*190*a[2]),PANB))
    def fx(O,Z):
        O=fum(s,T,Z,O,[P[0],P[3]],60,.55,.085,(.38,.78,.44),2.2,(0,0,-2.6),1.1)
        for j in(1,2,4,5): O=CI.faiscas(s.cm,Z,T,math.floor(T/.16)*.16,tuple(P[j]),(0,.35,-1.),12,3.4,.28,FAR*1.1,O,j,.5)
        return O
    s.fx.append(fx);return s
HO=VI(0,.15,15.1)
SUB=lambda T:0. if T<GS else .55*(T-GS)+2.3*(T-GS)**2.1
PG=planos([[(G0,(2.6,1.0,-2.6),(-.2,5.0,15.),-4,640),(GS,(2.2,.9,-1.4),(-.2,5.6,15.),1,670),(g1-.01,(1.6,.8,-.6),(-.2,11.2,15.),4,690)],
 [(g1,(-17.,-3.5,-24.),(0,2.5,4.),8,900),(g2-.01,(-9.,1.5,-22.),(0,3.2,4.),-3,980)],
 [(g2,(2.3,12.4,-2.9),(.40,12.0,1.0),-5,930),(g2+1.1,(1.5,12.2,-2.1),(.42,12.0,1.0),3,960),(g3-.01,(1.0,12.1,-1.9),(.42,12.05,1.0),-3,1020)],
 [(g3,(1.15,12.12,.62),(.92,11.92,2.9),4,960),(g4-.01,(.95,12.16,.92),(.92,11.98,2.9),-1,1020)],
 [(g4,(.86,12.20,1.85),(.50,12.10,2.85),-3,900),(H0-.01,(.74,12.18,1.98),(.50,12.10,2.85),2,960)]])
TEL=10.4+.26
def G1_(t,d,T):
    if T<g1:   # decola
        y=SUB(T);tr=sm(G0,GS,T)*(1-sm(GS+1.,GS+2.,T));s=ex100(T,PG,mar=0,trem=.10*tr+.10*pul(T,GS,2.));s.foco=17500.;s.dof=.35;k=dict(rol=.9*math.sin(T*9)*tr+1.6*sm(GS,g1,T)*math.sin(T*2));o=tuple(HO+VI(.03*math.sin(T*50)*tr,y,0));hosp(s,T,o,V_=HOSPR,**k);s.d+=kombi((-5.6,0,4.6),8,T)
        for i,(x,z,rm,q) in enumerate(((4.9,9.3,160,FL[1]),(6.1,10.1,200,FC[3]))): s.g3('vampiro',(x,1.72+.15,z),T,rm-180+180,.3,ch=f'u{i}',queim=q,me=(-250,60,150),md=(250,60,150),mE='aberta',mD='aberta',olha=(0,y+6,15),boca=.6,medo=.7,grito=.3*(T>GS))
        def fx(O,Z):
            O=soltaf(s,T,Z,O,o,1.1,**k);O=fum(s,T,Z,O,[(x,.4,14.6+.4*math.sin(x*3)) for x in np.linspace(-8.4,8.4,15)],110,3.0,.75,(.52,.44,.40),2.6*max(.5*tr,pul(T,GS,.9)),(0,0,-2.6),1.7);O=fum(s,T,Z,O,[(x,y-.4,17+.0*x) for x in np.linspace(-6,6,7)],60,-2.6,.9,(.34,.72,.40),2.2*sm(GS,GS+.3,T),(0,0,-.5),1.3,4);return CI.faiscas(s.cm,Z,T,GS,(0,.6,14.4),(0,.8,-.5),110,7.,1.3,SB([[.5,.45,.42],[.35,.3,.28],[.2,.18,.17],[.1,.1,.1]])*.7,O,3,3.)
        s.fx.append(fx);return s
    c=SBR('v03',T);s=ex100(T,PG,canto=c,h=1.);b=.35*math.sin(T*1.1);o=(0,b-.35*math.sin(T*1.1)*(T>g2),0);k=dict(rol=1.2*math.sin(T*.9)*(T<g2));hosp(s,T,o,**k);s.l.append(((0,12.2,-.6),(7.*(.8+.2*math.sin(T*8)),.5,.9),.3,0));s.l.append(((1.9,13.2,-1.2),(4.,3.,2.),.25,0))
    if T>=g2:
        g=T*2*np.pi*1.45;zt=1.05 if T<g3 else 2.85;v=s.g3('vampiro',(.5,TEL+1.72+.0,zt),T,(18 if T<g3 else 34 if T<g4 else 14)+10*c*math.sin(g*.5),.25,ch='v',modo='pe',ab=.42,sorri=.75,boca=max(bo('v03',T,1.),bo('v04',T)),me=(-250,215,330) if T<g3 else (-230,500,260) if T<g4 else (-270,780,70),md=(430+60*math.sin(g*.5)*c,330-140*c,200),mE='pinca',mD='aberta',cab=(9*math.sin(g*.5)*c,-8*c,10*c*math.sin(g*.5)),lat=6*c*math.sin(g*.5),q0=(.03*math.sin(g*.5)*c,-.02*abs(math.sin(g))*c,0));e=beckm(s,T,.46,dl=(-.60,.80,.20) if T<g3 else (-.30,.85,.45),rumo=15 if T<g3 else 34) if T<g4 else beck9(s,T,.36,dl=(-.55,-.10,.85),rumo=14)
        if T>=g3: p=enf(s,T,(1.38,TEL,zt+.02),rumo=-24 if T<g4 else -60,medo=.65,ab=1.15,boca=bo('p06',T),sorri=0.,olha=(2.6,9.,-4) if T<C_w('p06','aqui') else tuple(v['olhos']),me=(-190,420,300),md=(300,210,240),mD='aponta',mE='punho')
    else: e=None
    def fx(O,Z):
        O=nuvens(O,s,Z,T,0.,.8,10,9. if T<g2 else 12.)
        if T<g2: O=soltaf(s,T,Z,O,o,1.2,**k)
        else: O=fum(s,T,Z,O,[(x,10.9,-.2) for x in(-3.,-1.6,3.2,4.4)],40,2.6,.30,(.34,.72,.40),1.0,(.5,0,.3),2.4,3)
        return fumo(s,T,Z,O,e,1.2) if e is not None else O
    s.fx.append(fx);return s
QD=lambda T:0. if T<HC_ else 3.*(T-HC_)**1.9
PH=planos([[(H0,(-.55,1.40,-.72),(.05,1.34,.58),-3,1080),(h1-.01,(-.25,1.42,-.50),(.04,1.37,.58),2,1220)],
 [(h1,(13.,8.5,-23.),(0,5.,4.),-5,900),(HC_,(12.,9.,-22.),(0,4.5,4.),-2,940),(h2+.14,(10.,5.5,-21.),(0,4.,4.),8,880)],
 [(h2+.15,(.85,1.5,-1.9),(.0,1.25,.5),14,860),(h3-.01,(.75,1.5,-1.75),(.0,1.25,.5),-12,880)],
 [(h3,(.95,1.35,-1.55),(-.55,1.42,.20),9,940),(h4-.01,(.75,1.42,-1.35),(-.6,1.46,.20),-7,1020)],
 [(h4,(.40,1.20,-3.05),(-1.05,1.28,.0),-9,860),(h5-.01,(.20,1.30,-2.75),(-1.0,1.30,.0),8,900)],
 [(h5,(-.55,1.42,-2.45),(-1.72,1.42,-.55),6,960),(h6-.01,(-.50,1.45,-2.2),(-1.68,1.45,-.55),-6,1040)],
 [(h6,(.12,1.02,-1.30),(.02,1.32,.6),10,1000),(h6+.8,(.28,1.12,-1.10),(.02,1.34,.6),-8,1080),(I0-.01,(-.05,1.2,-.95),(.02,1.35,.6),5,1160)]])
def grandona(s,T,av=0.):
    """a seringa de dois metros"""
    k=.02*math.sin(T*9);tp=VI(-.17,1.30+k,.28)+VI(-.42,.03,-.22)*(1-av);d=VI(.93,-.04,.36);aplica(s,T,tp,d,2.15,.88,.62,sorri=.8,ab=1.1,medo=.25,boca=fal(T,'p07','p08',g=1.),cab=(4,0,5*math.sin(T*5)));return tp
def H1_(t,d,T):
    if h1<=T<h2+.15:
        s=ex100(T,PH,trem=.05*sm(HC_,HC_+.2,T),h=1.-.5*sm(HC_,h2,T));q=sm(HC_,HC_+.5,T);k=dict(rol=3*math.sin(T*3)+11*q*math.sin((T-HC_)*3.),pit=-5*q);o=(0,.25*math.sin(T*1.5)*(1-q)-.25*QD(T)*.35,0);hosp(s,T,o,**k);s.l.append(((0,12.2,-.6),(4.8+1.2*math.sin(T*7),.4,.8),.3,0))
        def fx(O,Z): O=soltaf(s,T,Z,O,o,.7*(1-.8*q),**k);O=nuvens(O,s,Z,T,20.*q,.9,12,9.);return riscos(O,s,Z,T,q) if q>.05 else O
        s.fx.append(fx);return s
    q=T>=h2;c=SBR('v05',T) if T>=h6 else 0.;s=sl(T,PH,trem=.10*q,canto=c,verde=0 if q else .5*(1-sm(H0,h1,T)),cai=1. if q else 0.,f=.9);s.d+=ventil((-.6,2.66,.3),T*(3 if q else 1));inc=9*math.sin(T*2.6)*q
    if q: s.l[3]=((-2.5,2.6,-.6),(2.6*(.55+.45*math.sin(T*6)),.2,.15),.2,0);s.l[2]=(tuple(LUZJ),(1.9+.4*math.sin(T*6),.80,1.75),.05,1)
    if T<h1:
        v=vamp(s,T,ab=.45+.55*sm(H0+.5,h1-.1,T),sorri=.5*(1-sm(H0+.4,h1-.3,T)),me=(-250,300,350),mE='pinca',cab=(0,-4+10*sm(H0+.4,h1,T),5),sobe=.8*sm(H0+.6,h1,T));e=beckm(s,T,.30,dl=(-.35,.85,.45),aceso=.5);soro(s,T,(.92,0,.92),.10,1.,liga=v['coD']+VI(0,.03,-.03),fluxo=1.)
        s.fx.append(lambda O,Z:fumo(s,T,Z,O,e,1-.85*sm(H0+.2,h1-.2,T)));return s
    g=T*2*np.pi*1.45
    if T<h6: v=vamp(s,T,ab=1.2,medo=1.,treme=1.6,boca=.35 if T>h4 else .15,grito=.25*(T>h4),cab=(-18+5*math.sin(T*7),-4,inc),lat=inc*.6,me=(-400,600,270),md=(400,600,270),mE='punho',mD='punho');e=beck9(s,T,.28,dl=(.60,-.12+.06*math.sin(T*37),.8))
    else: v=vamp(s,T,ab=.9,medo=.35,sorri=.25,boca=bo('v05',T,1.),cab=(10*math.sin(g*.5),-9*c,10*math.sin(g*.5)),me=(-255,250,360),mE='pinca',md=(400,610,270),lat=inc*.5+4*math.sin(g*.5));e=beckm(s,T,.28,dl=(-.35,.85,.45))
    b=soro(s,T,(.92+.10*math.sin(T*2.6),0,.92),.10,1.,liga=v['coD']+VI(0,.03,-.03),fluxo=1.,yaw=0)
    if T>=h4: tp=grandona(s,T,sm(h5,h6+1.2,T))
    elif T>=h3: p=enf(s,T,(-.95,0,-.02),rumo=36,medo=.9,ab=1.2,grito=.35,boca=bo('p07',T,1.),sorri=0,me=(-210,180+40*math.sin(T*11),330),md=(230,180+40*math.sin(T*11+1),330),mE='aberta',mD='aberta',lat=inc,treme=.6);tp=None
    else: tp=None
    for i in range(14):   # tudo flutuando na queda
        a=_pt[i+20];w=T*1.6+i;q_=VI(-2.3+4.6*a[0],.7+1.9*a[1]+.18*math.sin(w),.9+1.9*a[2])
        if i%3==0: s.d.append((roda(caixa((-.10,-.001,-.14),(.10,.001,.14),PANB,so=True),T*90*a[3]+i*50,1.,q_,T*80,T*60),PANB))
        elif i%3==1: s.d.append((roda(rev([(0,0),(0,.034),(.004,.037),(.012,.037),(.016,.033),(.016,0)],18),T*120,1.3,q_,T*100,40),BISC))
        else: s.d.append((roda(rev([(0,.030),(.10,.040),(.10,.036),(.005,.027),(.005,0)],18),0,1.,q_,T*70+i*30,T*50),BALC[i%6]))
    def fx(O,Z):
        O=fumo(s,T,Z,O,e,.5)
        if T<h6: O=suor(O,s,Z,T,f=1.3)
        return brilha(O,s,T,tp,.35+.9*pul(T,h4+.25,3.)+.6*pul(T,h5+.5,3.),(1.0,1.1,1.0),.008) if tp is not None else O
    s.fx.append(fx);return s
ALT=Pch([IA-.1,IA+.35,IA+.75,IP,IP+.05],[46.,20.,3.2,.0,.0])
PI_=planos([[(I0,(.18,1.40,-.62),(.02,1.37,.58),-4,1120),(iLan-.01,(.10,1.41,-.38),(.02,1.385,.58),2,1330)],
 [(iLan,(.26,.50,-.80),(.05,.09,.0),-8,1250),(IA-.01,(-.08,.30,-.46),(.05,.075,.0),6,1330)],
 [(IA,(3.2,1.3,-5.5),(0,11.,15.),-5,640),(IP,(2.6,1.0,-5.),(0,4.6,15.),3,680),(i2-.01,(2.2,1.2,-5.4),(0,4.8,15.),-1,700)],
 [(i2,(1.5,1.3,-5.2),(.4,5.2,15.),-4,740),(i3,(.2,1.5,-4.8),(.4,5.2,15.),0,780),(J0-.01,(-1.2,1.6,-4.4),(.4,5.4,15.),3,800)]])
TORT=lambda T:(0. if T<IP else 6.5*(1-math.exp(-(T-IP)*5)*math.cos((T-IP)*13))+1.3*pul(T,i3+.3,3.)*math.sin((T-i3)*22)*(T>i3+.3))
def I1_(t,d,T):
    if T<iLan:
        s=sl(T,PI_,trem=.08,cai=1.,f=.9);s.d+=ventil((-.6,2.66,.3),T*3);f=sm(C_w('n10','fechou',.05),C_w('n10','olhos',.1),T);v=vamp(s,T,ab=1.1*(1-f),medo=.8*(1-f),sorri=.55*f,treme=1.2*(1-f),cab=(0,-4-5*f,0),me=(-400,600,270),md=(400,600,270),mE='punho',mD='punho');e=beck9(s,T,.28,dl=(.5,-.10,.85));tp=grandona(s,T,1.);soro(s,T,(.92,0,.92),.1,1.,liga=v['coD'],fluxo=1.);s.fx.append(lambda O,Z:suor(fumo(s,T,Z,O,e,.6),s,Z,T,f=1-f));return s
    if T<IA:   # o lanchinho no céu dourado
        s=_cena(T,PI_,'esp',0.,1.,ceuO,(-.4,.7,-.6),0.);s.l=[(nor3((-.5,.75,-.45)),(1.9,1.6,1.1),.06,1),(nor3((.5,.4,.8)),(1.7,1.1,.5),.08,1)];s.am=(.10,.08,.055);s.fill=(.15,.13,.1);s.ex=.80;s.foco=float(np.linalg.norm(cpos6(s)-VI(0,.06,0)))*1000;s.dof=.8;s.d+=lanche((-.04,.02+.02*math.sin(T*3),0),T*50,T,True)
        s.fx.append(lambda O,Z:brilho8(fum(s,T,Z,O,[(x,-.16,z) for x in(-.4,-.15,.15,.4) for z in(-.2,.15)],60,.10,.16,(.45,.62,.80),.8,(0,0,0),2.5),s,Z,T,VI(.03,.12,0),.45,.30));return _fecha(s,T)
    y=float(ALT(min(max(T,IA-.1),IP+.05)));cai=T<IP;s=ex100(T,PI_,mar=0,trem=.03+.30*pul(T,IP,3.5)+.05*cai);s.foco=17500.;s.dof=.35;k=dict(rol=(14*math.sin((T-IA)*9)*(1-sm(IA,IP,T)) if cai else 0)+TORT(T));o=tuple(HO+VI(0,y-.25*(not cai)*(1-math.exp(-(T-IP)*6)),0));V_=HOSPR
    if not cai: q=math.exp(-(T-IP)*7)*math.cos((T-IP)*16)*.05;V_=[(v*F([1+q,1-q,1+q,1,1,1,1,1]),m) for v,m in HOSPR]
    hosp(s,T,o,V_=V_,**k);s.d+=kombi((-5.6,.35*abs(math.sin((T-IP)*8))*pul(T,IP,3.)*(T>IP),4.6),8,T)
    if not cai: s.l.append((tuple(hp((0,12.2,-.8),o,**k)),(5.6+1.4*math.sin(T*6),.4,.8),.3,0))
    for i in range(10):   # telhas e tijolos pulando
        u=T-IP;a=_pt[i+40]
        if 0<u: yy=max(.22,.2+(4+4*a[0])*u-4.9*u*u);p=VI(-9+18*a[1],yy,13.8-3.5*min(u,1.3)*a[2]);s.d.append((roda(caixa((-.16,-.06,-.10),(.16,.06,.10),CREM1,so=True),a[3]*360+u*200*(yy>.23),1.4,p,u*300*(yy>.23)),CREM1))
    def fx(O,Z):
        O=soltaf(s,T,Z,O,o,1.5 if cai else .8,**k)
        if cai: O=fum(s,T,Z,O,[(x,y+.3,15+.5*math.sin(x)) for x in np.linspace(-7,7,9)],90,-3.6,.85,(.30,.80,.40),2.8*sm(IA+.15,IA+.45,T),(0,0,-.8),.7,4);return O+(.0)
        O=fum(s,T,Z,O,[(x,.4,14.2+.5*math.sin(x*3)) for x in np.linspace(-10,10,17)],130,2.6,.95,(.56,.48,.44),3.2*pul(T,IP,.75),(0,0,-3.4),1.9);return CI.faiscas(s.cm,Z,T,IP,(0,.6,14.),(0,.8,-.7),130,8.,1.4,SB([[.5,.45,.42],[.35,.3,.28],[.2,.18,.17],[.1,.1,.1]])*.7,O,3,3.2)
    s.fx.append(fx);return s
def ceuO(d,T):
    """o céu do lanchinho: dourado com raios girando"""
    y=d[...,1:2];a=np.arctan2(d[...,0:1],d[...,1:2]+.35);r=.5+.5*np.sin(a*18+T*.9);k=np.exp(-np.maximum(0,np.hypot(d[...,0:1],d[...,1:2]+.1))*1.6);return (.42*(SB([.10,.34,1.05])+SB([.22,.42,.55])*r*k+SB([.25,.50,.65])*k**2)*(.75+.35*np.clip(y+.5,0,1))).astype(np.float32)
# ---------------- fila: quinze pessoas, nenhuma igual à outra
_ft='k100/t/'
def _pes(n,mu,est,hc):
    b=G3.MT['moca'] if mu else G3.MH[0];i=len(G3.MH);a='m' if mu else 'v';o='vestido' if mu else 'solto'
    G3.MH.append(dict(b,estilo=est,corpo=mat(f'pf100{n}',_ft+f'pf{n}.png',None,G3.G+'pele_md_o.png' if mu else _ft+'oc.png' if est=='careca' else G3.G+'pele_sd_o.png',ru=1.,tipo=4),roupa=mat(f'rf100{n}',_ft+f'rf{n}.png',G3.G+o+'_n.png',G3.G+o+'_o.png',ru=1.,tipo=11),cabelo=mat(f'cf100{n}',(_ft+'cf5.a.png' if n==5 else G3.G+f'cab_{a}d.a.png'),G3.G+f'cab_{a}d_n.png',G3.G+f'cab_{a}d_o.png',ru=1.,tipo=12,c=hc)))
    if not mu: G3.MH[-1]['sapato']=mat(f'sf100{n}',G3.G+'chinelo.png',ru=.6,tipo=11,c=((1.,1.,1.),(.4,.4,.5),(1.5,.5,.3),(.3,1.3,.5),(1.6,1.5,.3))[n%5])
    while len(G3.CHAP)<=i: G3.CHAP.append(G3.CHAP[0])
    return i+3
_m=lambda n,c,ru=.85,**k:mat('fx100'+n,c=c,ru=ru,tipo=11,**k)
_HC=VI(0,.043,-.083)
def _casco(m,r=(.100,.125,.122),fr_=62,tr=122,la=100,rug=0.,fq=9,n=26,a=64):
    """cabelo ou pano que cobre a cabeça: desce menos na testa e mais na nuca"""
    A=np.linspace(0,2*np.pi,a);c=(1+np.cos(A))/2;L_=np.radians(la+(fr_-la)*np.clip(np.cos(A),0,1)**.8+(tr-la)*np.clip(-np.cos(A),0,1)**.8);u=np.linspace(0,1,n)[:,None];t=u*L_[None];g=1+rug*(np.sin(fq*A[None]+3*np.sin(t*7))*np.sin(t*fq*1.1+1)*.6+.4*np.sin(t*fq*2+A[None]*round(fq*1.7)))*np.sin(np.minimum(t,1.57))
    q=np.where(t>1.5708,1-.38*(1-np.sin(t)),np.sin(t));P=np.stack([r[0]*q*np.sin(A)*g,r[1]*np.cos(t)*g,r[2]*q*np.cos(A)*g],-1)+_HC;v=malha(P,np.zeros(P.shape[:2]+(2,)),None,so=True);v[...,3:6]*=np.sign((v[...,3:6]*(v[...,:3]-_HC)).sum(-1).mean());return [(v.astype(F),m)]
def _disco(m,r0,r1,y,cai=.0,n=5,a=48):
    A=np.linspace(0,2*np.pi,a);u=np.linspace(0,1,n)[:,None];R=r0+(r1-r0)*u;P=np.stack([R*np.sin(A),y-cai*u**1.5+0*A,1.12*R*np.cos(A)],-1)+VI(0,0,-.083);v=malha(P,np.zeros(P.shape[:2]+(2,)),None,so=True);v[...,3:6]*=np.sign(v[...,4].mean());w=v.copy();w[...,1]-=.006;w[...,3:6]*=-1;return [(v.astype(F),m),(w.astype(F),m)]
def _barba(m,comp=.05):
    R=[]
    for k in range(13):   # mechas do queixo até a costeleta, abaixo da boca
        g_=(k-6)/6;a=g_*1.45;l=math.cos(g_*1.2);x=.064*math.sin(a);z=.014-.066*(1-math.cos(a));y=-.097+.050*abs(g_)**1.6
        R.append(tubo3(suave([(x,y,z-.004),(x*1.02,y-.016,z+.002),(x*.95,y-.030-comp*.5*l,z+.001),(x*.80,y-.036-comp*l,z-.008)],9),[.006,.011,.0135,.014,.013,.011,.008,.005,.001],m,8))
    return R
def _dreads(m,n=17,comp=.34):
    R=[];r=np.random.default_rng(4)
    for k in range(n):
        a=math.radians(75+210*k/(n-1));l=comp*r.uniform(.75,1.05);p=_HC+VI(.088*math.sin(a),.035,.108*math.cos(a));q=p+VI(.035*math.sin(a),-.12,.03*math.cos(a));R.append(tubo3(suave([p,q,q+VI(.008*math.sin(a),-l*.55,.0),q+VI(0,-l,.01)],14),.0125*(1+.14*np.sin(np.arange(14)*2.4)),m,8))
    return R
def _mola(P,r,m,n=12,k=8): return [tubo3(suave(P,n),r,m,k)]
def _escuros(m):
    R=[]
    for x in(-.034,.034):
        t=np.linspace(0,2*np.pi,24);u=np.linspace(0,1,5)[:,None];Q=np.stack([x+.027*u*np.cos(t),.021*u*np.sin(t),.022-.004*u+0*t],-1);v=malha(Q,np.zeros(Q.shape[:2]+(2,)),None,so=True);v[...,3:6]*=np.sign(v[...,5].mean());R.append((v.astype(F),m))
    return R
_pr,_cz,_rv,_lr=_m('pr',(.025,.020,.020)),_m('cz',(.80,.80,.82)),_m('rv',(.50,.12,.025)),_m('lr',(.95,.10,.01),.5)
_PA=_m('pa',(.78,.58,.26));_RO=_m('ro',(.95,.08,.35));_TR=_m('tr',(.90,.50,.04));_FO=_m('fo',(.10,.10,.12),.4);_VC=_m('vc',(.10,.20,.12));_OE=mat('oe100',c=(.02,.02,.03),ru=.1,re=1.)
def _ade(n):
    """cabelo, chapéu, barba e acessórios; em volta dos olhos"""
    C_=contorno
    if n==1: return C_(_casco(_pr,(.150,.172,.158),58,128,96,.035,11))
    if n==2: return C_(_casco(_pr,(.172,.168,.176),54,136,112,.07,8))
    if n==3: return contorno(_casco(_m('cv',(.88,.88,.88)),(.096,.116,.118),40,128,92,.012,18),.002)
    if n==4: return contorno(_barba(_pr,.030),.0016)
    if n==6: return C_(_dreads(_pr))+C_(_casco(_m('t1',(.05,.28,.08)),(.108,.150,.128),60,104,84))+C_(_disco(_m('t2',(.90,.55,.03)),.094,.112,.090,.0))
    if n==7: return C_(_casco(_PA,(.100,.150,.122),58,66,60)+_disco(_PA,.085,.205,.088,.030))+_mola([(.104*math.sin(a),.094,-.083+.126*math.cos(a)) for a in np.linspace(0,6.283,13)],.009,_m('fi',(.60,.03,.02)),40)
    if n==8: return C_(_casco(_cz,(.098,.122,.120),50,118,96,.008,14)+_casco(_cz,(.055,.055,.052),180,180,180,.02,8)[:0]+[tubo3([_HC+VI(0,.085,-.085),_HC+VI(0,.100,-.100),_HC+VI(0,.125,-.118),_HC+VI(0,.150,-.132),_HC+VI(0,.160,-.138)],[.030,.050,.054,.036,.004],_cz,16)])
    if n==9: return C_([tubo3(suave([_HC+VI(0,.108*math.cos(a),.108*math.sin(a)),_HC+VI(0,(.235+.012*(k%2))*math.cos(a-.10),.205*math.sin(a-.14))],8),np.linspace(.024,.005,8),_RO,8) for k,a in enumerate(np.linspace(1.0,-1.75,13))])
    if n==10: return C_(_casco(_TR,(.118,.150,.138),62,82,76)+_disco(_TR,.100,.135,.088,.006))+C_([tubo3(suave([_HC+VI(0,.150*math.cos(a),.138*math.sin(a)) for a in np.linspace(1.0,-1.2,9)],20),.010,_TR,8)])+contorno(_barba(_pr,.0),.0016)
    if n==11: return C_(_casco(_m('tu',(.03,.30,.36)),(.104,.152,.130),54,150,122,.012,6)+[tubo3([(-.05,.190,-.045),(-.022,.198,-.035),(.022,.198,-.035),(.05,.190,-.045)],[.010,.034,.034,.010],_m('tv',(.03,.38,.44)),12)])
    if n==12: return C_([tubo3(suave([_HC+VI(.112*math.sin(a),.140*math.cos(a)-.01,.02) for a in np.linspace(-1.6,1.6,9)],24),.011,_FO,8)]+[tubo3([(x,-.012,-.063),(x*1.12,-.012,-.063),(x*1.30,-.012,-.063),(x*1.34,-.012,-.063)],[.030,.042,.040,.010],_m('fv',(.85,.05,.05),.4),16) for x in(-.094,.094)])
    if n==13: return contorno(_barba(_rv,.075),.0016)+C_(_casco(_m('go',(.90,.88,.82)),(.110,.100,.126),62,76,70)+[(tubo3([_HC+VI(0,.028,0),_HC+VI(0,.036,0),_HC+VI(0,.070,0),_HC+VI(0,.078,0)],[.118,.124,.124,.116],_m('gp',(.05,.10,.28)),40))])
    if n==14: return C_(_casco(_pr,(.108,.128,.128),52,152,138,.003,20))
    return []
_w3=(3.3,3.1,3.0)
#        mulher estilo   cabelo        largura altura
PES={0:(0,'bone',(1.2,1.,.9),1.00,1.00),1:(0,'careca',(1,1,1),.93,1.05),2:(1,'careca',(1,1,1),1.14,1.00),3:(0,'careca',(1,1,1),.92,.94),4:(0,'careca',(1,1,1),1.30,.98),5:(1,'cabelo',(1.,1.,1.),.97,1.03),6:(0,'careca',(1,1,1),.96,1.07),7:(0,'careca',(1,1,1),1.16,.95),8:(1,'careca',(1,1,1),1.10,.87),9:(0,'careca',(1,1,1),.86,1.09),10:(0,'careca',(1,1,1),1.10,1.02),11:(1,'careca',(1,1,1),1.22,.96),12:(0,'cabelo',(1.9,1.2,.8),.95,.99),13:(0,'careca',(1,1,1),1.20,1.04),14:(1,'careca',(1,1,1),.88,.95)}
PID={n:_pes(n,mu,e,c) for n,(mu,e,c,_,_) in PES.items()};G3.CHAP[PID[0]-3]=_m('b0',(.92,.36,.04));_ad={}
_ad={n:_ade(n) for n in PES}   # tudo criado antes do C3.pronto()
def pessoa(s,n,x,z,T,rm,**kk):
    """põe a pessoa n na fila, com corpo, roupa, cabelo e acessórios só dela"""
    mu,e,c,lx,ly=PES[n];k0=len(s.d);p=s.g3('cacadora' if mu else 'vampiro',(x,(1.62 if mu else 1.72)+.15,z),T,rm,.3,ch=f'f{n}',queim=PID[n],**kk)
    if len(s.d)==k0: return p
    s.d+=cab_(p,_ad[n])
    if n in(1,8): s.d+=oculosf(p)
    if n==7: s.d+=oculosf(p)+cab_(p,_escuros(_OE),(0,-.004,.022))
    if n==3: s.d+=bigode(p,_cz,1.25)
    if n==12: manga(s,p,G3.MH[PID[12]-3]['roupa'],1.35)
    if n==13: manga(s,p,G3.MH[PID[13]-3]['roupa'],.80)
    if n==9:    # mochila
        o=(p['omE']+p['omD'])/2-p['frente']*.17-VI(0,.20,0);R_=np.stack([p['lado'],VI(0,1,0),np.cross(p['lado'],VI(0,1,0))],1);s.d+=contorno([(_rc(caixa((-.15,-.21,-.075),(.15,.21,.075),_FO,so=True),R_,o),_VC),(_rc(caixa((-.10,-.16,-.11),(.10,.02,.11),_FO,so=True),R_,o),_FO)])
    b=VI(x,.15,z);S_=VI(lx,ly,lx)
    for j in range(k0,len(s.d)):
        v,m=s.d[j];w=v.copy();w[...,:3]=(v[...,:3]-b)*S_+b;q=v[...,3:6]/S_;w[...,3:6]=q/(np.linalg.norm(q,axis=-1,keepdims=True)+1e-9);s.d[j]=(w.astype(F),m)
    return p
NF=15;FI=lambda i:(1.15-.10*i+(-1.02*max(0,i-3)),10.9-.42*i if i<6 else 8.4+.12*math.sin(i*2.1))
PJ=planos([[(J0,(-13.2,1.75,6.2),(-10.2,1.45,8.6),-3,820),(j1-.01,(-.9,1.70,7.3),(1.0,1.45,10.9),2,900)],
 [(j1,(2.35,1.62,9.35),(.98,1.62,10.95),-4,1080),(j2-.01,(2.15,1.66,9.55),(.98,1.64,10.95),2,1180)],
 [(j2,(.55,1.42,9.9),(-.02,1.28,12.3),4,980),(j3-.01,(.35,1.42,10.3),(-.02,1.30,12.3),0,1060)],
 [(j3,(-.35,1.40,10.75),(.0,1.33,12.3),-4,1120),(JM,(-.15,1.38,10.95),(.0,1.33,12.3),1,1220),(FIM,(.32,1.46,10.2),(.0,1.34,12.3),3,1000)]])
CADF=VI(0,.35,12.3)
def J1_(t,d,T):
    s=ex100(T,PJ,mar=0);s.dof=.9;k=dict(rol=6.5);o=tuple(HO+VI(0,-.25,0));hosp(s,T,o,V_=HOSPR,**k);s.d+=kombi((-9.4,0,4.9),8,T);s.l+=[((0,2.9,11.8),(5.2,3.4,1.7),.25,0),((-6.,4.3,7.4),(5.,3.,1.4),.15,0)];br=j2<=T
    L_=range(NF) if T<j1 else range(0,6)
    for i in L_:
        x,z=FI(i);w=T*1.7+i*1.9;rm=-96 if i>3 else -150 if i else 18 if T>=j1 and T<j2 else 180+40
        if i==0: rm=20 if T>=j1 else 150
        kk=dict(modo='pe',ab=.5,sorri=.6,lat=4*math.sin(w),cab=(14*math.sin(w*.5),0,7*math.sin(w)),me=(-250,790-380*(i%3==1),60+200*(i%3==1)),md=(250,790-430*(i%4==2),60+220*(i%4==2)))
        if i==0: kk.update(boca=bo('p09',T),sobe=.6,me=(-120,330,330),mE='aponta',cab=(8,2,6*math.sin(T*3)))
        pessoa(s,i,x,z,T,rm,**kk)
    s.d+=[(roda(v,0,1.,CADF-VI(0,.20,.05)),m) for v,m in POLS]
    u=sm(JM,JM+.30,T);mast=(.35+.35*math.sin(T*15))*(T>JM+.35);lv=sm(j3-.1,j3+.35,T);w_=u*(1-sm(JM+.50,JM+.85,T))
    v=vamp(s,T,tuple(CADF),0,ab=.40,sorri=.55+.35*sm(JM+.9,JM+1.3,T),boca=max(bo('v06',T),.8*pul(T,JM+.18,9.)*(T>JM),mast*.6),me=(-250,300,340),mE='pinca',md=(400-300*w_,610-440*w_-210*lv*(1-w_)*(1-sm(JM+.5,JM+.8,T)),270+90*lv*(1-w_)-60*w_),mD='pinca',cab=(-6+6*math.sin(T*1.4),-4,5*math.sin(T*1.9)));e=beckm(s,T,.34,dl=(-.45,.82,.40));h=v['mD']
    for i in range(18):   # farelos
        u_=T-JM-.24-.03*(i%5);a=_pt[i+60]
        if 0<u_<.9: s.d.append((roda(caixa((-.006,-.004,-.005),(.006,.004,.005),BISC,so=True),a[0]*360,1.,v['boca']+VI((a[1]-.5)*.5*u_,.35*a[2]*u_-2.6*u_*u_,-.03-.35*a[3]*u_),u_*500),BISC))
    s.d+=[(roda(rev([(0,0),(0,.034),(.004,.037),(.012,.037),(.016,.033),(.016,0)],22),0,1.25,h+VI(0,.045,-.02),80),BISC)] if T<JM+.28 else [];s.d+=lanche((.44,1.105-.0,12.12),30,T,True)
    def fx(O,Z):
        O=soltaf(s,T,Z,O,o,.28 if T>=j2 else .7,**k);O=fumo(s,T,Z,O,e,1.2)
        return fum(s,T,Z,O,v['boca']+VI(0,0,-.03),30,.6,.035,(.60,.80,.62),1.0*sm(FIM-1.1,FIM-.8,T),(.45,0,-.35),1.)
    s.fx.append(fx);s.p['fade']=sm(FIM-.16,FIM,T)*.0;return s
CENAS=[(0,A1),(B0,B1_),(C0,C1_),(D0,D1_),(E0,E1_),(F0,F1_),(G0,G1_),(H0,H1_),(I0,I1_),(J0,J1_)]
C3.MA[BRR].em*=.42;aquece();C3.pronto()
