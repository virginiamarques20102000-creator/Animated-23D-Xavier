# ================= O VAMPIRO FUMOU O BILHETE PREMIADO
def C_w(k,p,x=-.10,n=0): return ww(k,p,x,n)
a1=1.15;a2=C_w('n01','300',-.10);a3=v0('p01')-.10;a4=v0('v01')-.10
B0=v0('n02')-.12;b1=C_w('n02','ele',-.06);b2=C_w('n02','e',-.06);b3=v0('v02')-.10
C0=v0('n03')-.10;c1=C_w('n03','e',.0);c2=C_w('n03','que',.02);c3=C_w('n03','era',-.05);D0=v0('p02')-.10;d1=v0('p03')-.12;D42=C_w('p03','42',-.04)
E0=v0('v03')-.08;e1=v0('v04')-.10;e2=C_w('v04','cadê',-.04);EP=v0('n04')-.10;ep2=v0('n05')-.215
F0=v0('n05')-.22;f1=C_w('n05','dourada',-.10);f2=C_w('n05','e',-.05);f3=v0('p04')-.10;f4=v0('p05')-.08
G0=v0('n06')-.12;g1=C_w('n06','com',-.10);g2=v0('v05')-.10;g3=C_w('v05','dinheiro',-.05)
H0=v0('n07')-.16;h1=v0('p06')-.10;h2=v0('v06')-.10
I0=v0('n08')-.12;iRe=C_w('n08','a',-.10);i2=C_w('n08','e',-.08);i3=v0('n09')-.10;i4=C_w('n09','só',-.06)
J0=v0('v07')-.10;j1=v0('n10')-.06;j2=C_w('n10','nem',-.06);JL=65.-.80
def ST(s,T,x,z,rumo=0.,y=0.,ch='v',**kw): s.g3('vampiro',(x,1.72+y,z),T,rumo,.2,ch=ch,**dict(dict(modo='pe',ab=.7),**kw));return s.pt[ch]
def roda_notas(T,n=46,c=(0,1.38,.9),R0=.42,R1=1.5,f=1.,sd=0,z0=-.35,z1=1.5,e=1.):
    """redemoinho de dinheiro em volta do rosto"""
    L=[]
    for i in range(n):
        a=_po[i+sd];g=a[0]*6.283+T*(1.5+.7*a[1])*(1 if 1 else -1);r=R0+(R1-R0)*a[2]+.06*math.sin(T*2+i);z=z0+(z1-z0)*a[3];r*=1+.25*max(0,z);L.append((VI(c[0]+r*f*math.cos(g),c[1]+r*f*1.15*math.sin(g),c[2]+z),math.degrees(T*2+i*1.7),40*math.sin(T*3+i)+20,math.degrees(g)+T*60,e*(.75+.5*a[1])))
    return L
def jorro(T,T0,p,d,n=60,v=3.2,ab=.9,sd=100,e=1.,g=1.1,dur=3.):
    """dinheiro explodindo de um ponto"""
    u=T-T0;L=[]
    if u<0: return L
    for i in range(n):
        a=_po[(i+sd)%400];w=u-a[3]*.9
        if w<=0 or w>dur: continue
        q=un_(VI(*d)+ab*(a[:3]-.5)*2);k=(1-math.exp(-1.6*w))/1.6;P=VI(*p)+q*v*(.6+.8*a[1])*k-VI(0,g*w*w*.35,0);L.append((P,T*200*a[0]+i*40,T*170*a[1]+i*30,50*math.sin(T*3+i),e*min(1,.25+w*3)*(.7+.5*a[2])))
    return L
PA=planos([[(-1.,(-.26,1.50,-.16),(.055,1.325,.50),8,1300),(0,(-.095,1.44,-.06),(.068,1.315,.50),-5,1360),(.55,(-.03,1.435,-.08),(.066,1.315,.50),-1,1420),(a1-.01,(.07,1.42,-.10),(.060,1.318,.50),5,1540)],
 [(a1,(-.22,1.37,.06),(.085,1.285,.33),-9,1500),(a2-.01,(-.15,1.355,.05),(.075,1.285,.34),6,1900)],
 [(a2,(.02,1.38,-.28),(.01,1.35,.58),-3,1000),(a2+.5,(.02,1.36,-.95),(.0,1.36,.6),3,960),(a3-.01,(-.25,1.55,-1.95),(.03,1.42,.8),-5,980)],
 [(a3,(.30,1.50,-1.15),(.68,1.52,2.4),-4,1700),(a3+1.3,(.50,1.50,-.95),(.80,1.52,2.4),3,1900),(a4-.01,(.58,1.50,-.80),(.82,1.52,2.4),5,2050)],
 [(a4,(.10,1.12,-1.25),(-.04,1.33,.6),-6,1300),(a4+.9,(.24,1.20,-.95),(-.05,1.35,.6),5,1400),(B0-.01,(-.12,1.24,-.85),(-.05,1.36,.6),-3,1500)]])
def A1_(t,d,T):
    X=T
    if T<a3:
        k=sm(a2-.05,a2+.5,T);s=cn(T,PA,trem=.05*pul(T,0.,4)+.08*pul(T,a2,4),ouro=.25+.35*k);u=sm(.0,a1+.6,T);L=.30-.05*sm(.2,a2,T);pv=.5+.5*math.sin(T*9);ac=min(1.,max(.45,sm(-.45,-.05,T)));hz=sm(-.34,-.02,T)
        if T<a2: v=vamp(s,T,p=SEG,ab=1.28-.28*sm(.5,a1,T),medo=.85*(1-sm(.5,a1,T)),sorri=.25+.5*sm(.5,a1,T),olha=(.12,1.27,.12),cab=(4*math.sin(T*3),-4,4*math.sin(T*2.1)),me=(-250,420,330),md=tuple(np.array((165,215,325))*(1-hz)+np.array((260,430,330))*hz),mE='aberta',mD='aberta' if T>-.03 else 'segura',sobe=.6)
        else: v=vamp(s,T,p=SEG,ab=.62+.3*math.sin(T*2)*0,sorri=.85,boca=.55*(1-sm(a2+.25,a2+.6,T)),cab=(7*math.sin(T*2.6),-10*k,7*math.sin(T*2.2)),me=(-470,130-60*k,230),md=(470,130-60*k,230),mE='aberta',mD='aberta')
        dl=(.34+.02*math.sin(T*3),-.20+.006*math.sin(T*23),.90) if T<a2 else (.62,-.10,.75)
        e=boqui(s,T,L,dl,1.);s.l.insert(1,((-.45,1.75,-.25),(.95,.72,.50),.10,0));s.l[0]=(tuple(e+VI(0,.05,-.02)),tuple(np.array((1.15,.62,.14))*(.75+.5*pv)*(1+.8*pul(T,a2,3))*ac),.03,0)
        N=roda_notas(T,52)
        if T>=a2: N+=jorro(T,a2,v['boca']+VI(0,0,-.06),(0,.15,-1.),90,3.4,.95,g=.6)
        s.d+=notas(livre(N,cpos6(s),v['olhos']+VI(0,-.05,0),.26 if T<a1 else .12 if T<a2 else .62,.14 if T<a2 else .14+.45*sm(a2+.2,a2+.6,T)),T)
        isq=v['mD']+VI(-.012,.085,.0)
        if T<-.005: s.d+=isqueiro(isq,20,-10)
        def fx(O,Z):
            O=fogos(O,s,Z,T,1,1.1,.34,5.,1.2)
            O=po(O,s,Z,T,(0,1.38,.5),1.1,1.0,110)
            if T<-.25: O=O+cv2.resize(CI.fogo(s.cm,Z,T,[isq],n=34,alt=.10,r0=.016,C_=LJ,chao=False),(W,H)) if 0 else lampejo(O,s.cm,isq+VI(0,.045,0),.16*sm(-.72,-.62,T)*(1-sm(-.40,-.26,T))*(1+.2*math.sin(T*40)),(.15,.75,2.4),.020)
            O=brasao(O,s,T,e,(1.0+.9*pv*(T<a1)+1.3*pul(T,0.,3))*ac)
            O=fagulha(O,s,Z,T,e,1.2*ac)
            O=fd(s,T,Z,O,e,1.3*ac,34,.55,.030,(-.12,0,.10),1.5)
            if T>=a2: w=T-a2;O=fd(s,T,Z,O,v['boca']+VI(0,0,-.05),1.9*(1-sm(a2+.5,a3,T)),46,.35,.065,(.75,-.25,-1.5),.75,5)
            return O
        s.fx.append(fx);s.p['flash']=.55*pul(T,a2,9.)*(T>=a2);s.foco=float(np.linalg.norm(cpos6(s)-(v['olhos'] if T>=a2 or T<a1 else e)))*1000;s.dof=.75 if T<a1 or T>=a2 else 1.5;return s
    c=SBR('v01',T) if T>=a4 else 0.;s=cn(T,PA,canto=c,ouro=.35,trem=.06*pul(T,a3,4));g=T*2*np.pi*1.27
    if T<a4: v=vamp(s,T,p=SEG,ab=.85,medo=.25*sm(a3+.15,a3+.4,T),olha=(1.3,1.6,2.6) if T>a3+.15 else None,cab=(38*sm(a3+.1,a3+.45,T),2,5),tor=14*sm(a3+.1,a3+.5,T),me=(-400,560,270),md=(400,560,270));e=boqui(s,T,.27,(-.50,-.10,.85));p=pessoa(s,8,.98,3.16,T,-20,y=.02,sorri=0.,ab=1.25,medo=.55,sobe=.9,boca=bo('p01',T,1.1),me=(-250,140+40*math.sin(T*9),260),md=(250,120+40*math.sin(T*9+1),260),mE='aberta',mD='aberta',olha=tuple(v['olhos']),incl=12,cab=(4*math.sin(T*6),0,5*math.sin(T*4)));s.l.append(((.9,1.9,1.9),(1.7,1.25,.75),.15,0));s.foco=float(np.linalg.norm(cpos6(s)-p['olhos']))*1000;s.dof=.55
    else: v=vamp(s,T,p=SEG,ab=.55,sorri=.55,boca=bo('v01',T,1.),cab=(10*math.sin(g*.5),-7*c,9*math.sin(g*.5)),me=(-255,250,360),mE='pinca',md=(400,560,270),tor=5*math.sin(g*.5),lat=4*math.sin(g*.5));e=maoq(s,T,.27)
    s.d+=notas([(VI(-1.9+3.8*a[0],.15+2.4*((a[1]-T*.13*(.6+a[2]))%1),.9+1.5*a[3]),T*90*a[2]+i*40,40*math.sin(T*2+i),30*math.sin(T*1.7+i),.95) for i,a in enumerate(_po[200:226])],T)
    def fx(O,Z): O=fogos(O,s,Z,T,1,1.,.42,5.);O=po(O,s,Z,T,(0,1.4,.9),.7,1.2,70);O=brasao(O,s,T,e,.7);return fd(s,T,Z,O,e,1.,30,.6,.032)
    s.fx.append(fx);return s
def A1(t,d,T): return A1_(t,d,T)
PB=planos([[(B0,(.85,1.80,2.3),(.05,1.18,-3.),5,1150),(b1-.01,(.42,1.62,1.75),(.03,1.18,-3.),-2,1400)],
 [(b1,(-.50,1.50,-.20),(.0,1.16,.20),-6,1060),(b2-.01,(-.26,1.44,-.28),(.0,1.20,.24),4,1180)],
 [(b2,(.55,1.18,-.95),(.0,1.35,.5),7,1180),(b3-.01,(.28,1.30,-.72),(.0,1.36,.55),-3,1400)],
 [(b3,(-.25,1.34,-.50),(.02,1.24,.35),-5,1250),(b3+.75,(-.08,1.34,-.50),(.02,1.26,.38),2,1300),(C0-.01,(.05,1.36,-.52),(.02,1.30,.45),4,1400)]])
def B1_(t,d,T):
    s=cn(T,PB,tv=1.4);q=sm(b3+.10,b3+1.0,T);w=.5+.5*math.sin(T*3)
    if T<b1: v=vamp(s,T,p=SEG,ab=.62,sorri=.6,cab=(0,8,4*math.sin(T*2)),me=(-130,330,330),md=(150,330,330),mE='pinca',mD='pinca',olha=(0,1.1,.1))
    elif T<b2: v=vamp(s,T,p=SEG,ab=.7,sorri=.7,cab=(0,14,0),me=(-125,270,350),md=(125,270,350),mE='pinca',mD='pinca',olha=(0,1.16,.2))
    elif T<b3: v=vamp(s,T,p=SEG,ab=.95,sorri=-.45,sobe=.7,medo=.3,cab=(12*math.sin((T-b2)*5),6,0),me=(-215,235,330),md=(330,300,330),mE='pinca',mD='aberta',olha=(.2,1.2,-.2) if (T-b2)%.8<.4 else (-.3,1.2,-.2))
    else: v=vamp(s,T,p=SEG,ab=.55,sorri=.85,boca=bo('v02',T),cab=(4*math.sin(T*3),12-12*q,5*math.sin(T*2)),me=(-100+15*q,360-15*q,330),md=(100-15*q,360-15*q,330),mE='pinca',mD='pinca',olha=(0,1.14,.2) if T<b3+1.1 else None)
    m=(v['mE']+v['mD'])/2+VI(0,.055,-.01);ee=None
    if T<b2: s.d+=folha(BILH,m,v['lado'],VI(0,.9,.45) if T>=b1 else VI(0,.85,.5),.245,.165,T)
    elif T<b3: ee=boqui(s,T,.17,(.72,-.12,.60),g=.8,tx=SED);s.d+=folha(BILH,v['mE']+VI(0,.08,-.01),v['lado'],VI(0,1,.25),.20,.135,T)
    else:
        if q<.55: s.d+=folha(BILH,m,v['lado'],VI(0,.8,.55),.245*(1-.15*q),.165*(1-1.5*q),T,.03+.16*q)
        else: M_,_x=rolob(m-VI(.13,-.0,0),(1,.10,-.15),.24,0.,0.,T,.62+.25*(1-q));s.d+=M_
    if T<b2 or T>=b3: ee=boqui(s,T,.17,(-.72,-.12,.60),g=.8,tx=SED)
    N=[(VI(2.1*math.cos(i*1.1),.02,.6*math.sin(i*2.)-.6),i*50,0,0,.8) for i in range(0)]
    def fx(O,Z):
        O=fogos(O,s,Z,T,1,.8,.55,5.)
        if T<b2 or T>=b3: O=po(O,s,Z,T,m,.55,.22,40,40,.0035)
        return fumo(s,T,Z,O,ee,.55)
    s.fx.append(fx);s.foco=float(np.linalg.norm(cpos6(s)-(m if T<b2 or T>=b3 else v['olhos'])))*1000;return s
GC=VI(0,1.62,1.6);GR_=1.0
def bolas_(T,n=26,f=1.):
    R=[]
    for i in range(n):
        a=_po[i+300];w=T*f*(3.2+2.*a[3]);p=VI(math.sin(w*1.1+a[0]*9)*.8,math.sin(w*1.7+a[1]*9)*.72-.12,math.sin(w*1.3+a[2]*9)*.8);r=np.linalg.norm(p);p=p*min(1,.80/max(r,.01));R.append(bolan((7,13,21,40,0,1,2,3,4)[i%9],GC+p,.115,T*200+i*40,T*260+i*70,0))
    return R
def vem(T,T0,n,d=.62,alvo=(0,1.45,-1.35)):
    """a bola sorteada pula da gaiola e para na frente da câmera"""
    u=min(1,max(0,(T-T0)/d));k=1-(1-u)**3;p=VI(0,.72,.55)*(1-k)+VI(*alvo)*k+VI(0,.9*math.sin(u*math.pi),0)*(1-k*.3);return bolan(n,p,.14+.10*k,0+(1-k)*400,(1-k)*-720,6*math.sin(T*3)*k),p
PC=planos([[(C0,(-2.3,.7,-4.2),(.3,1.9,1.8),9,860),(c1-.01,(-.7,1.25,-3.1),(.3,1.65,1.6),0,980),(c2-.01,(.1,1.45,-2.6),(0,1.45,0.),-3,900)],
 [(c2,(-.45,1.42,-.75),(.05,1.34,.55),-6,1250),(c3-.01,(-.20,1.40,-.55),(.06,1.34,.55),3,1400)],
 [(c3,(.75,1.30,-.90),(.04,1.34,.55),8,1300),(c3+1.,(.10,1.26,-.85),(.04,1.36,.55),-2,1400),(D0-.01,(-.50,1.34,-.72),(.04,1.37,.55),-7,1500)],
 [(D0,(.9,1.35,-2.3),(.55,1.50,.6),7,820),(d1-.01,(.35,1.45,-2.35),(.25,1.50,.2),-3,940)],
 [(d1,(1.10,1.50,-1.05),(1.35,1.52,.75),-5,1100),(D42-.02,(1.25,1.52,-.55),(1.35,1.53,.75),2,1240)],
 [(D42,(-.25,1.15,-2.6),(0,1.45,0.),-10,760),(E0-.01,(.05,1.42,-2.05),(0,1.45,0.),4,1000)]])
def host(s,T,x=1.35,z=.75,rumo=10.,**kw): return pessoa(s,3,x,z,T,rumo,y=0.,**dict(dict(sorri=.9,ab=1.1,sobe=.6,me=(-360,330+30*math.sin(T*6),300),md=(200,330,300),mE='aberta',mD='segura',cab=(5*math.sin(T*3),-3,6*math.sin(T*4))),**kw))
def C1_(t,d,T):
    if c2<=T<D0:
        k=pul(T,c2,3.);n=sm(c3,D0,T);s=cn(T,PC,tv=1.8,ouro=.15+.35*n,trem=.04*k);pu=sm(c3,c3+.5,T)*(1-sm(c3+.9,c3+1.3,T))
        if T<c3: v=vamp(s,T,p=SEG,ab=1.1,sorri=.9,boca=.3*k,sobe=.8,cab=(0,-6*k,6*math.sin(T*9)),me=(-330,150,300),md=(330,150,300),mE='punho',mD='punho');e=boqui(s,T,.34,(.45,-.10,.9))
        else: v=vamp(s,T,p=SEG,ab=.62-.22*n,sorri=.5,bico=.0,cab=(5*math.sin(T*2),-6*n,6*math.sin(T*1.6)),me=(-400,560,270),md=(400,560,270));e=boqui(s,T,.30-.07*n,(.40,-.16,.88))
        def fx(O,Z):
            O=fogos(O,s,Z,T,1,.8,.5,5.);O=brasao(O,s,T,e,.6+1.8*pu);O=fd(s,T,Z,O,e,1.1,32,.6,.032);O=po(O,s,Z,T,(0,1.4,.6),.6*n,1.,70)
            return fd(s,T,Z,O,v['boca']+VI(0,0,-.05),2.2*sm(c3+1.15,c3+1.4,T),40,.35,.06,(.05,.1,-.9),.9,4)
        s.fx.append(fx);return s
    s=cn(T,PC,'estu',trem=.03+.06*pul(T,D42,4)*(T>=D42));turb=1.+.0*T;s.d+=gaiola(GC,GR_,-T*110);s.d+=bolas_(T)
    al=None
    if T<c2: b,al=vem(T,c1,7,.60,(.1,1.44,-1.55))
    elif T<d1: b,al=vem(T,D0-.15,33,.55,(.38,1.62,-.75));s.d+=[]
    elif T>=D42: b,al=vem(T,D42-.22,42,.5,(.0,1.44,-1.15))
    else: b=None
    if b is not None and al is not None and (T>=c1 or T>=D0): s.d.append(b)
    p=host(s,T,1.35,.75,10 if T<D42 else 24,boca=fal(T,'p02','p03',g=1.1),**(dict(medo=.3,cab=(0,4,3*math.sin(T*9)),olha=None) if d1<=T<D42 else {}))
    s.d+=cab_(p,_escuros(_OE),(0,-.002,.016));h_=p['mD'];s.d+=[tubo3([h_+VI(0,-.07,0),h_+VI(0,.07,0)],.014,PRT,10),(roda(ESB,0,.034,h_+VI(0,.10,0)),CROM)];manga(s,p,G3.MH[PID[3]-3]['roupa'],1.2)
    cf=[]
    if T>=D42: s.d+=notas([],T)
    def fx(O,Z):
        for i,(x,y,z) in enumerate(((-2.45,3.,3.3),(2.45,3.,3.3),(-3.,4.9,4.6),(3.,4.9,4.6))): O=lampejo(O,s.cm,VI(x,y,z),.10,(.5,.9,1.4),.10)
        if al is not None and T>=c1: O=po(O,s,Z,T,al,.8,.45,50,10,.005)
        if T>=D42: O=CI.faiscas(s.cm,Z,T,D42,(-1.6,.2,.8),(.2,1.,-.1),160,6.,1.6,LJ,O,5,.5);O=CI.faiscas(s.cm,Z,T,D42,(1.6,.2,.8),(-.2,1.,-.1),160,6.,1.6,LJ,O,6,.5)
        return O
    s.fx.append(fx);s.foco=float(np.linalg.norm(cpos6(s)-(al if al is not None and (c1<T<d1 or T>=D42) and T>D0-9 and (T<c2 or T>=D0) else p['olhos'] if T>=d1 else GC)))*1000;s.p['flash']=.35*pul(T,D42,8.)*(T>=D42);return s
PE=planos([[(E0,(-.55,.85,-2.3),(.0,1.55,.1),-9,800),(E0+.8,(.25,.80,-1.95),(.0,1.60,.1),5,860),(e1-.01,(.35,1.1,-1.75),(.0,1.60,.1),-3,900)],
 [(e1,(.22,1.66,-1.25),(.0,1.56,.1),3,1400),(EP-.01,(-.05,1.60,-.95),(.0,1.56,.1),-2,1450)],
 [(EP,(.05,1.5,-2.2),(.2,1.3,5.),-20,620),(ep2,(.10,1.35,.4),(.2,1.45,5.),14,760)],
 [(ep2,(-.10,1.60,-.62),(.0,1.63,.1),4,1300),(ep2+.3,(.06,1.62,-.55),(.0,1.65,.1),-3,1500)]])
def E1_(t,d,T):
    if EP<=T<ep2:
        s=cn(T,PE,'pulm');P=VI(.05,1.42+.10*math.sin(T*3),1.0);s.d+=folha(BILH,P+VI(.12,.05,1.1),(1,.2,-.3),(-.2,1,.2),.9,.6,T,.10)
        for i in range(12): a=_po[i+60];s.d+=folha(BILH if i%2 else VERSO,VI(-1.+2*a[0],.5+1.9*((a[1]+T*.12)%1),.5+6*a[2]),(math.cos(T*2+i),.3,math.sin(T*2+i)),(0,1,math.sin(i)),.13,.10,T+i,.10)
        def fx(O,Z): O=fd(s,T,Z,O,[(x,.3,z) for x in(-.8,0,.8) for z in(5.,7.)],.9,40,1.6,.26,(.1,0,-.6),2.2);return po(O,s,Z,T,(0,1.4,2.5),1.4,1.4,160,0,.010)
        s.fx.append(fx);s.foco=3400.;s.p['flash']=.5*pul(T,EP,12.);return s
    g=T*2*np.pi*2.2;pl=abs(math.sin((T-E0)*5.2))*.14*(T<e1);s=cn(T,PE,tv=1.6,ouro=.3,trem=.05*pul(T,E0,3))
    if T<e1: v=ST(s,T,0,.1,y=pl,sorri=1.,ab=1.15,boca=bo('v03',T,1.),sobe=.9,grito=.2,cab=(0,-10,8*math.sin(g*.5)),me=(-330,-230+60*math.sin(g),90),md=(330,-230-60*math.sin(g),90),mE='punho',mD='punho',lat=5*math.sin(g*.5),pes=((.17,.09+pl*.6,.06),(-.17,.09+pl*.6,.06)) if pl>.02 else None);e=boqui(s,T,.17,(.55,-.05,.8))
    elif T<EP: w=(T-e1)*9;k=sm(e2,e2+.25,T);v=ST(s,T,0,.1,sorri=-.25,ab=1.1,medo=.45,sobe=.9,boca=bo('v04',T),cab=(22*math.sin((T-e1)*4.5)*(1-.0*k),16*(1-k),6*math.sin(T*3)),me=(-150-30*math.sin(w),470+80*math.sin(w),170),md=(150+30*math.sin(w+1.5),470+80*math.cos(w),170),mE='solta',mD='solta',olha=None);e=boqui(s,T,.12,(.78,-.08,.58),g=1.)
    else: q=sm(ep2+.05,ep2+.3,T);v=ST(s,T,0,.1,sorri=-.35,ab=1.2,medo=.8,sobe=1.,olha=(.06,1.44,-.10),cab=(0,8*q,0),me=(-300,450,200),md=(300,450,200));e=boqui(s,T,.095,(.62,-.08,.75),g=.95)
    N=[(VI(-1.5+3*a[0],.1+2.7*((a[1]-T*.35*(.6+a[2]))%1),-.9+2.6*a[3]),T*200*a[2]+i*40,T*160*a[1],30*math.sin(T*3+i),.5) for i,a in enumerate(_po[100:140])] if T<e1 else []
    for i,(p,a,b,c,z) in enumerate(N): s.d.append((roda(caixa((-.022,-.0008,-.035),(.022,.0008,.035),BOLC[i%5],so=True),a,1.,p,b,c),BOLC[i%5]))
    def fx(O,Z): O=fogos(O,s,Z,T,1,1.3,.28,5.,1.25);O=brasao(O,s,T,e,.6);O=fd(s,T,Z,O,e,1.,28,.5,.030);return fd(s,T,Z,O,[v['boca']+VI(0,.0,-.04)],1.6*(T>=ep2),30,.5,.045,(0,.05,-.25),1.3,3)
    s.fx.append(fx);return s
# ---------------- a fumaça dourada desce para a praia
FP=((0,-3.6,4.2,182),(5,-1.5,5.2,176),(6,1.1,4.4,186),(9,3.3,5.4,172),(7,-5.6,6.0,170),(11,5.4,4.3,192),(1,-2.6,7.2,180),(12,2.5,7.4,184),(13,.1,6.5,178),(2,4.5,7.3,176))
def gente_(s,T,quem=None,k=1.,**kw):
    for j,(n,x,z,r) in enumerate(FP):
        if quem is not None and n not in quem: continue
        w=T*2*np.pi*1.27+j*1.3;h=.5+.5*math.sin(w*.5+j);pessoa(s,n,x,z,T,r+12*math.sin(w*.25),**dict(dict(sorri=.9*k+.1,ab=1.05-.5*k,boca=.25*h*k,sobe=.4,cab=(6*math.sin(w*.5),-8*k,9*math.sin(w*.5)*k),lat=7*math.sin(w*.5)*k,me=(-300,120-260*h*k+300*(1-k),200),md=(300,120-260*(1-h)*k+300*(1-k),200),mE='aberta',mD='aberta'),**kw.get(f'p{n}',{})))
PF=planos([[(F0,(1.05,1.62,3.55),(.72,1.56,2.1),-5,1500),(f1-.01,(.55,1.70,4.5),(.72,1.62,2.1),4,1500)],
 [(f1,(-9.,9.5,15.),(4.,2.2,-6.),-8,720),(f2-.01,(-3.,4.6,12.5),(1.5,1.6,.0),2,760)],
 [(f2,(-4.4,1.75,9.4),(-1.6,1.45,4.6),-5,800),(f3-.01,(1.1,1.60,8.9),(1.2,1.5,4.4),4,860)],
 [(f3,(-3.5,1.25,7.3),(-3.55,1.55,4.2),-7,860),(f4-.01,(-3.2,1.45,6.3),(-3.6,1.62,4.2),4,1000)],
 [(f4,(3.9,1.62,7.35),(3.3,1.62,5.4),6,900),(G0-.01,(3.6,1.66,6.95),(3.3,1.68,5.4),-3,1020)]])
def F1_(t,d,T):
    if T<f1:
        s=cn(T,PF,ouro=.0);q=sm(F0,f1,T);v=ST(s,T,.72,2.10,rumo=180,sorri=.35,ab=.62,boca=.45*sm(F0+.1,F0+.3,T),bico=.0,incl=10,cab=(5*math.sin(T*3),-5,6*math.sin(T*2)),me=(-330,470,330),md=(330,470,330));e=boqui(s,T,.10,(.78,-.08,.58),rumo=180,g=1.);s.l.insert(1,((1.5,2.1,3.7),(1.5,1.1,.75),.15,0))
        def fx(O,Z): O=brasao(O,s,T,e,.6);O=fd(s,T,Z,O,v['boca']+VI(0,0,.05),1.7*sm(F0+.12,F0+.35,T),50,.30,.075,(-.85,-.30,1.6),1.1);O=fd(s,T,Z,O,[(.3,1.2,2.9),(.0,1.3,3.1),(-.1,1.5,3.0)],1.1*q,40,.9,.16,(-.5,.1,.6),1.6,7);return po(O,s,Z,T,(.7,1.6,2.9),1.2,.9,110,0,.005)
        s.fx.append(fx);return s
    s=cn(T,PF,'orla',ouro=.35*sm(f1,f2+.6,T),trem=.01);k=sm(f2+.2,f2+1.1,T)
    an=dict(p0=dict(boca=bo('p04',T,1.1),sorri=1.,ab=.85,sobe=.8,me=(-520,40,160),md=(520,40,160)) if T>=f3-.05 and T<f4 else {},p9=dict(boca=bo('p05',T,1.1),sorri=.8,ab=.5,me=(-170,160+40*math.sin(T*9),330),mE='aponta',md=(330,420,200)) if T>=f4-.05 else {})
    gente_(s,T,None,k if T>=f2 else .0,**an)
    def fx(O,Z):
        O=fogos(O,s,Z,T,-1,1.3 if T<f3 else .8,.30,2.,1.25);u=sm(f1,f2+.5,T)
        O=fd(s,T,Z,O,[(x,.3+1.5*(1-u),z) for x in np.arange(-8,9,2.) for z in(2.6,5.6)],(.9*u+.2)*(1 if T<f3 else .55),92,1.5,.50,(.8,0,-.3),3.,0)
        if T<f2: O=fd(s,T,Z,O,[(-6+1.8*i,6.5-.62*i+.3*math.sin(i),11.5-1.1*i) for i in range(9)],2.4,90,.7,.42,(2.,-.9,-1.2),1.3,5)
        return po(O,s,Z,T,(cpos6(s)+VI(0,0,-3.))*VI(1,0,1)+VI(0,1.7,0),1.2,2.6,170,0,.011)
    s.fx.append(fx);s.foco=None
    if f3<=T<f4: s.foco=float(np.linalg.norm(cpos6(s)-s.pt['f0']['olhos']))*1000
    elif T>=f4: s.foco=float(np.linalg.norm(cpos6(s)-s.pt['f9']['olhos']))*1000
    else: s.foco=6500.
    s.dof=.7 if T>=f3 else .25;return s
# ---------------- voando de aspirador atrás do dinheiro
VX=lambda T:VI(-62+15.*(T-G0),6.6+.9*math.sin(T*1.3)-1.2*sm(g2,g2+1.,T),10.2+1.6*math.sin(T*.9))
PG=planos([[(G0,(4.9,1.5,-3.9),(.2,.5,0),-9,900),(g1-.01,(3.4,.9,-2.5),(.3,.65,0),3,1000)],
 [(g1,(-2.9,1.7,-1.5),(1.3,.5,.1),9,900),(g2-.01,(-2.7,1.9,1.5),(1.5,.5,0),-6,900)],
 [(g2,(2.3,1.0,-1.75),(.25,.90,0),-7,1150),(g3,(2.0,1.2,-1.35),(.18,1.05,0),3,1300),(H0-.01,(2.2,1.5,-1.0),(.18,1.05,0),8,1350)]])
def G1_(t,d,T):
    o=VX(T);s=cn(T,desl(PG,o),'orla',ouro=.12,trem=.06,canto=SBR('v05',T)*.7);c=SBR('v05',T);ch=.10+.85*sm(G0+.4,H0,T);bk=9*math.sin(T*1.7);pi=5*math.sin(T*2.1)+4
    s.d+=aspir(o,-90,pi,bk,ch,T);v=vamp(s,T,p=o+VI(-.05,.16,0),rumo=90,ab=.75 if T<g2 else .8,sorri=.55 if T<g2 else .2,boca=bo('v05',T,1.),incl=16,cab=(6*math.sin(T*3),-9*c-4,6*math.sin(T*2.5)),me=(-130,430,480),md=(130,400,520),mE='segura',mD='segura',pes=((.27,.50,.28),(-.27,.50,.28)),vento=1.)
    if c>.05 or T>=g2: e=maoq(s,T,.20,(-.35,.85,.45),'mE',rumo=90)
    else: e=boqui(s,T,.17,(-.5,-.05,.8),rumo=90)
    hE,hD=v['mE'],v['mD'];bi=hD+VI(.62,-.34,.16)+VI(0,.05*math.sin(T*6),.08*math.sin(T*5));f0=o+VI(.56,.10,0)
    s.d+=[tubo3(suave([f0,f0+VI(.28,.02,.0),hD+VI(-.06,-.06,0),hD,(hD+bi)/2,bi],40),.042*(1+.10*np.sin(np.arange(40)*2.6)),MANGA,12),tubo3([bi,bi+VI(.05,0,0),bi+VI(.16,-.02,0),bi+VI(.24,-.03,0)],[.045,.06,.13,.17],CROM,18)]
    b=bi+VI(.24,-.03,0);N=[]
    for i in range(64):
        a=_po[i+20];u=(T*(.75+.3*a[3])+a[0])%1;w=(1-u);N.append((b+VI(11.*w**1.15,(a[1]-.42)*4.2*w**1.1+.25*math.sin(T*5+i)*w,(a[2]-.5)*5.*w**1.1),T*240+i*50,T*200+i*30,60*math.sin(T*4+i),(.35+.75*min(1,w*3))*1.15))
    s.d+=notas(N,T);s.l.insert(0,(tuple(o+VI(1.6,1.2,-1.2)),(2.6,1.8,.9),.3,0))
    def fx(O,Z):
        O=fogos(O,s,Z,T,-1 if cpos6(s)[2]>o[2] else 1,1.,.34,o[0],1.3)
        O=fd(s,T,Z,O,[b+VI(9,1.2*math.sin(k),1.5*math.cos(k*2)) for k in range(7)],2.0,60,.2,.30,(-8.4,0,0),.9,0);O=po(O,s,Z,T*3,b+VI(2.5,.2,0),1.3,2.6,130,0,.011);return brasao(fd(s,T,Z,O,e,.9,26,.10,.03,(-.9,.1,0),.8,9),s,T,e,.6)
    s.fx.append(fx);s.foco=float(np.linalg.norm(cpos6(s)-v['olhos']))*1000;return s
# ---------------- na lotérica
SAC=VI(.84,0,.10)
def sacao(s,T,p,b=.62,ab=0.,m=None):
    """o saco cheio de dinheiro"""
    w=1+.02*math.sin(T*5);E=roda(ESF,0,(b*w,b*1.02,b*.96),(p[0],p[1]+b*.94,p[2]));E[...,:3]+=E[...,3:6]*(.016*np.sin(E[...,0:1]*24)*np.sin(E[...,2:3]*17));s.d.append((E,SACO));t=VI(p[0],p[1]+b*1.90,p[2]);s.d+=[tubo3([t,t+VI(0,.06,0),t+VI(0,.12+.03*ab,0),t+VI(0,.17-.05*ab,0)],[.16,.07+.10*ab,.11+.10*ab,.15+.10*ab],SACO,20)]
    if ab<.5: a=np.linspace(0,6.283,20);s.d.append(tubo3(np.stack([t[0]+.082*np.cos(a),0*a+t[1]+.06,t[2]+.082*np.sin(a)],1),.014,CORA,7))
    return t+VI(0,.14,0)
ATZ=2.02
PH=planos([[(H0,(-1.9,1.25,-3.6),(.2,1.35,.6),-8,860),(H0+1.3,(-1.1,1.35,-2.6),(.30,1.35,.5),0,1000),(h1-.01,(-.9,1.40,-2.2),(.35,1.30,.4),4,1100)],
 [(h1,(.50,1.48,.18),(.08,1.47,2.0),6,1050),(h2-.01,(.30,1.50,.30),(.06,1.50,2.0),-3,1250)],
 [(h2,(-.30,1.45,1.70),(-.05,1.50,-.1),-6,1250),(h2+.9,(.28,1.50,1.45),(-.05,1.54,-.1),5,1350),(I0-.01,(.05,1.55,1.25),(-.05,1.56,-.1),-2,1400)]])
def moca_(s,T,**kw): return pessoa(s,14,.06,ATZ,T,0,y=0.,**dict(dict(sorri=.3,ab=.95,me=(-230,430,330),md=(230,430,330)),**kw))
def H1_(t,d,T):
    c=SBR('v06',T) if T>=h2 else 0.;s=cn(T,PH,'lote',canto=c,ouro=.0);g=T*2*np.pi*1.27;wk=sm(H0,H0+1.1,T);z=-.15-1.5*(1-wk);x=.0-.5*(1-wk)
    if T<h2: an=T<H0+1.0;v=ST(s,T,x,z,rumo=180-12*(1-wk),sorri=.6,ab=.62,modo='anda' if an else 'pe',fase=(T-H0)*7.5 if an else 0.,me=(-230,300,330),mE='pinca',md=(330,420,120),mD='punho',cab=(0,-3,5*math.sin(T*2)),passo=.22 if an else 0.);e=maoq(s,T,.15,(-.35,.85,.45),rumo=180)
    else: v=ST(s,T,0,-.15,rumo=180,ab=.55,sorri=.55,boca=bo('v06',T,1.),cab=(10*math.sin(g*.5),-7*c,9*math.sin(g*.5)),me=(-240,250,360),mE='pinca',md=(330,420,120),mD='punho',tor=5*math.sin(g*.5),lat=4*math.sin(g*.5));e=maoq(s,T,.15,(-.35,.85,.45),rumo=180)
    sacao(s,T,SAC+VI(-.45*(1-wk),.05*abs(math.sin(T*7))*(1-wk),-1.5*(1-wk)))
    moca_(s,T,boca=bo('p06',T),cab=(-6,4,4*math.sin(T*3)),olha=(.84,.9,.1) if T>=C_w('p06','tem') and T<h2 else tuple(v['olhos']),sobe=.5 if T>h1+.8 else .1,me=(-120,330,420) if T>=h1 else (-230,430,330),mE='aponta' if T>=h1 else 'solta')
    def fx(O,Z): O=brasao(O,s,T,e,.5);O=po(O,s,Z,T,SAC+VI(0,.9,0),.6,.8,50);return fd(s,T,Z,O,e,.9,28,.5,.028)
    s.fx.append(fx)
    if h1<=T<h2: s.foco=float(np.linalg.norm(cpos6(s)-s.pt['f14']['olhos']))*1000
    else: s.foco=float(np.linalg.norm(cpos6(s)-v['olhos']))*1000
    return s
PI_=planos([[(I0,(1.55,1.75,-1.75),(.60,1.20,.2),7,880),(iRe-.01,(.95,1.50,-1.75),(.55,1.45,.5),-4,860)],
 [(iRe,(-.42,1.50,.70),(.06,1.50,2.0),-5,980),(i2-.01,(-.16,1.54,.95),(.06,1.55,2.0),4,1120)],
 [(i2,(-.36,1.66,.80),(.05,1.10,1.44),-10,1060),(i3-.01,(-.08,1.55,.94),(.05,1.08,1.42),4,1260)],
 [(i3,(.0,.95,2.2),(.0,1.60,-.3),-6,760),(i3+.8,(.25,1.25,1.75),(.0,1.72,-.3),4,800),(i4-.01,(.15,1.35,1.55),(.0,1.68,-.3),0,860)],
 [(i4,(.12,1.58,.85),(.0,1.58,-.15),3,980),(J0-.01,(.0,1.59,.48),(.0,1.60,-.15),-2,1160)]])
CHP=VI(.06,1.062,1.38)
def I1_(t,d,T):
    op=sm(I0+.25,I0+.65,T);s=cn(T,PI_,'lote',ouro=(.9*op if T<iRe else .16),trem=.05*pul(T,I0+.4,3)*(T>I0+.4));N=[]
    if T<i3:
        v=ST(s,T,0,-.15,rumo=180-35*(T<iRe),sorri=.8,ab=.55,cab=(0,-4,5*math.sin(T*2)),me=(-240,330,330),md=(420,330,260) if T<iRe else (330,420,160),mE='solta',mD='punho');e=boqui(s,T,.15,(-.4,-.05,.9),rumo=180-35*(T<iRe));t_=sacao(s,T,SAC,.62-.10*sm(I0+.4,i3,T),op);N=jorro(T,I0+.3,t_,(0,1.,0),90,3.2,.75,g=.9)
        q=sm(iRe+.15,iRe+.6,T);w=sm(i2+.1,i3,T)
        if T<i2: p=moca_(s,T,ab=1.05-.62*q,sorri=.1+.85*q,sobe=.6*(1-q),bico=0.,cab=(0,-16*pul(T,iRe+.15,2.)*(T>iRe+.15)-4*q,8*math.sin(T*2.4)*q),me=(-260,420,330),md=(260,420,330))
        else: p=moca_(s,T,ab=.45,sorri=.95,cab=(0,16,5*math.sin(T*3)),me=(-60+70*w,470+10*math.sin(T*22),500),mE='pinca',md=(260,450,380),olha=tuple(CHP))
        if T>=i2-.4:
            s.d+=folha(CHEQ,CHP,(-1,0,0) if 0 else (1,0,0),(0,.02,1),.46,.21,0.,.004)
            h_=p['mE'];u=un_(h_-(CHP+VI(.10+.10*w,0,.05)));b_=h_-u*.10;s.d+=[tubo3([b_,b_+u*.02,b_+u*.17],[.001,.008,.009],CORA,9),tubo3([b_+u*.17,b_+u*.19],[.009,.006],OURO,9)]
        fo=p['olhos'] if iRe<=T<i2 else CHP if T>=i2 else t_
    else:
        k=sm(i4-.05,i4+.6,T);y=.10*abs(math.sin((T-i3)*5.))*(T<i4);v=ST(s,T,0,-.15,y=y,rumo=180,sorri=1.-1.25*k,ab=1.05,sobe=.7,boca=.35*(T<i4)*(.5+.5*math.sin(T*9)),cab=(0,-6+8*k,7*math.sin(T*6)*(1-k)),me=(-190,-235,210) if T<i4 else (-130,420,300),md=(190,-235,210) if T<i4 else (330,430,200),mE='pinca',mD='pinca' if T<i4 else 'solta',olha=(.05,1.42,.2) if T>i4+.4 else None);e=boqui(s,T,.15-.05*k,(.80,-.08,.55),1.-.0*k,rumo=180,g=1.)
        if T<i4: s.d+=folha(CHEQ,(v['mE']+v['mD'])/2+VI(0,.10,.03),(-1,0,0),(0,1,0),.56,.26,T,.02)
        else: s.d+=folha(CHEQ,v['mE']+VI(0,.05,.03),(-1,0,0),(0,1,0),.30,.14,T,.02)
        N=[(VI(-1.7+3.4*a[0],.1+2.7*((a[1]-T*.3*(.6+a[2]))%1),-1.9+3.0*a[3]),T*150*a[2]+i*40,T*120*a[1],30*math.sin(T*3+i),1.) for i,a in enumerate(_po[100:150])];moca_(s,T,ab=.4,sorri=.95,rumo=0) if 0 else None;fo=v['olhos'];sacao(s,T,SAC,.50,1.)
    s.d+=notas([n_ for n_ in N if n_[0][1]>.02],T)
    def fx(O,Z):
        O=brasao(O,s,T,e,.6*(1-.8*sm(i4+.9,J0,T)) if T>=i4 else .6)
        if T<i3: O=fd(s,T,Z,O,t_,2.6*op,60,1.3,.16,(-.5,.2,1.1),1.4);O=fd(s,T,Z,O,[(.5,1.5,1.3),(0,1.5,1.5),(-.3,1.3,1.4)],(.55*sm(iRe-.2,iRe+.3,T)*(1-.85*sm(iRe+.5,iRe+.9,T))),44,.25,.09,(-.05,.05,.45),1.1,6)
        O=po(O,s,Z,T,(.2,1.5,.6),1.1*op,1.6,130,0,.008);return fd(s,T,Z,O,e,.8,26,.5,.028)
    s.fx.append(fx);s.foco=float(np.linalg.norm(cpos6(s)-np.array(fo,float)))*1000;return s
# ---------------- acabou a seda
PJ=planos([[(J0,(.45,1.35,-1.25),(-.03,1.33,.5),6,1250),(J0+1.,(.25,1.40,-.95),(-.03,1.34,.5),-2,1350),(j1-.01,(.05,1.42,-.72),(-.02,1.34,.5),-4,1400)],
 [(j1,(-.30,1.34,-.45),(.0,1.20,.22),8,1080),(j1+.9,(.02,1.40,-.42),(.0,1.22,.25),-3,1080),(j2-.01,(.20,1.36,-.48),(.0,1.30,.40),-6,1060)],
 [(j2,(.30,1.50,-.62),(.02,1.35,.55),7,980),(JL-.01,(-.24,1.53,-.50),(.03,1.335,.55),9,840)]])
def J1_(t,d,T):
    if T>=JL-1e-4: X=T-65.;s=A1_(0,0,X);return s
    k=sm(j1,j1+.9,T);r=sm(j1+.45,j2-.1,T);s=cn(T,PJ,ouro=.2+.15*r,f=1.25,tv=1.6);ol=(0,1.2,.1)
    if T<j1: v=vamp(s,T,p=SEG,ab=.95,sorri=-.5,medo=.35,sobe=.8,boca=bo('v07',T),cab=(6*math.sin(T*3),6,5),me=(-280,330,330),md=(280,330,330),mE='pinca',mD='aberta',olha=(-.3,1.25,.1) if T>J0+.6 else None);e=boqui(s,T,.095,(.80,-.08,.55),.4,g=.95)
    elif T<j2: v=vamp(s,T,p=SEG,ab=.95-.4*k,sorri=-.3+1.2*k,sobe=.8,cab=(0,12-5*r,-7*k),me=(-105+30*r,265,335),md=(105-30*r,265,335),mE='pinca',mD='pinca',olha=ol if T<j1+1.1 else None);e=boqui(s,T,.085,(-.82,-.08,.52),.4,g=.9)
    else: q=sm(j2,j2+.35,T);v=vamp(s,T,p=SEG,ab=.55+.6*sm(j2+.4,JL,T),sorri=.95-.5*sm(j2+.4,JL,T),sobe=.6*q,cab=(4*math.sin(T*3),-4*q,5*math.sin(T*2)),me=(-250,420-60*(1-q),330),md=(150+15*q,300-85*q,330-5*q),mE='aberta' if q>.9 else 'pinca',mD='segura');e=boqui(s,T,.30,(.34,-.20,.90),0.)
    m=(v['mE']+v['mD'])/2+VI(0,.055,-.01)
    if T<j1: s.d+=folha(CHEQ,v['mE']+VI(.03,.07,-.01),v['lado'],VI(0,1,.25),.30,.14,T,.02)
    elif T<j2:
        if r<.55: s.d+=folha(CHEQ,m,v['lado'],VI(0,.8,.55),.30*(1-.1*r),.15*(1-1.4*r),T,.03+.16*r)
        else: M_,_x=rolob(m-VI(.14,-.0,0),(1,.08,-.15),.28,0.,0.,T,.72+.25*(1-r));s.d+=[(a_,CHEQ if b_==BILJ else b_) for a_,b_ in M_]
    s.d+=notas([(VI(-2.0+4.0*a[0],.15+2.5*((a[1]-T*.13*(.6+a[2]))%1),.9+1.4*a[3]),T*90*a[2]+i*40,40*math.sin(T*2+i),30*math.sin(T*1.7+i),.95) for i,a in enumerate(_po[200:226])]+(roda_notas(T-65.,52,f=1+1.6*(1-sm(j2,JL,T))) if T>=j2 else []),T)
    def fx(O,Z): O=fogos(O,s,Z,T-65.,1,1.1,.34,5.,1.2);O=po(O,s,Z,T-65.,(0,1.38,.5),.5+.6*sm(j2,JL,T),1.,110);return fum(s,T,Z,O,e,20,.4,.022,(.6,.6,.62),.5)
    s.fx.append(fx);return s
CENAS=[(0,A1),(B0,B1_),(C0,C1_),(E0,E1_),(F0,F1_),(G0,G1_),(H0,H1_),(I0,I1_),(J0,J1_)]
C3.MA[BRR].em*=.42
def aquece110(): bomba((0,0,0),(0,0,1),.4);bomba((0,0,0),(0,0,1),.4,1.,1.);cadeira((0,0,0));isqueiro((0,0,0));aspir((0,0,0));globo((0,0,0))
aquece110();C3.pronto()
