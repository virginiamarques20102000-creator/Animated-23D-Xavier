# ================= E SE VOCÊ FUMASSE UM BASEADÃO DESSE NO RIO A 50 GRAUS?
VI=lambda *a:np.array(a,float);SB=np.float32;_pt=np.random.default_rng(2).random((260,4));un_=lambda v:np.array(v,float)/np.linalg.norm(v)
AGC=SB([[1.7,1.45,1.2],[1.3,1.02,.80],[.85,.62,.48],[.45,.32,.26]]);FAR=SB([[.45,1.3,2.4],[.20,.75,1.7],[.08,.38,1.0],[.03,.12,.4]])
_v=(np.arange(64)+.5)/64*np.pi;_u=((np.arange(128)+.5)/128-.5)*2*np.pi;_ED=np.stack([np.sin(_v)[:,None]*np.sin(_u)[None],np.cos(_v)[:,None]*np.ones(128)[None],np.sin(_v)[:,None]*np.cos(_u)[None]],-1)
bafo=lambda T,*ts:max([sm(a,a+.10,T)*(1-sm(a+b-.25,a+b,T)) for a,b in ts]+[0.])
def cam6(T,P,trem=0.,mao=1.):
    K=[p for p in P if p[0][0]<=T+1e-6][-1] if P[0][0][0]<=T else P[0];t=[k[0] for k in K];X=np.array([[*k[1],*k[2],k[3],k[4]*1.12] for k in K],float);q=X[0] if len(K)==1 else Pch(t,X)(min(max(T,t[0]),t[-1]));p,al=q[:3],q[3:6]
    c=mira((p[0]*1000,-p[1]*1000,p[2]*1000,0,0,float(q[6]),float(q[7])),al);return P3(T%977,1e9,c,c,mao=mao,trem=trem)
def planos(P): CORTES.extend([math.ceil(p[0][0]*FPS-1e-6)/FPS for p in P]);return P
def cpos6(s): return np.array(s.cm.o)*[.001,-.001,.001]
O0=VI(0,1.72,0)
# ---------------- o céu: calor, nuvens de verdade e a nuvem de fumaça que cresce
CC=SOLD[[0,2]]*HC/SOLD[1]
_am=lambda a,b,k:cv2.remap(_nub,((a*k)%1023).astype(np.float32),((b*k)%1023).astype(np.float32),cv2.INTER_LINEAR)
# céu de fotografia (HDRI), girado para o sol ficar no lugar certo
_H=cv2.imread(B+'ph/tx/kloofendal_48d_partly_cloudy_puresky.hdr',-1)[:1040];_l=_H.mean(2);_az0=214.19/360*4096;_H=np.minimum(_H,1.25);_m=_H.mean(2,keepdims=True);_H=np.maximum(_m+(_H-_m)*1.30,0)*np.float32([1.10,1.12,.98])*1.18;_H=_H.astype(np.float32);_ES=math.degrees(math.asin(SOLD[1]));_AS=math.atan2(SOLD[0],SOLD[2])
def foto(d,T):
    el=np.degrees(np.arcsin(np.clip(d[...,1],-1,1)));eh=np.where(el<_ES,np.maximum(el,.25)*47.9/_ES,47.9+(el-_ES)*(90-47.9)/(90-_ES));a=(np.arctan2(d[...,0],d[...,2])-_AS)/(2*np.pi)*4096+_az0+T*1.2;return cv2.remap(_H,(a%4095.).astype(np.float32),np.clip((90-eh)/180*2048,0,1036).astype(np.float32),cv2.INTER_LINEAR)
def tapete(d,T,C_):
    """mar de nuvens visto de cima"""
    y=d[...,1];q=26/np.maximum(-y,.004);u,v=d[...,0]*q,d[...,2]*q;w=np.clip(1-np.log2(np.maximum(q/260,1))*.35,0,1);no=lambda a,b:.58*_am(a*5,b*5,1.)+.27*_am(a*13+91,b*13,1.)+.15*_am(a*37,b*37+40,1.)*w;N=no(u,v);N2=no(u+SOLD[0]*7,v+SOLD[2]*7);re=np.clip(.62+(N-N2)*2.6+.55*(N-.5),0,1)[...,None];cl=SB([.62,.50,.42])*(1-re)+SB([1.55,1.50,1.46])*re;mu=np.clip(d[...,0]*SOLD[0]+d[...,2]*SOLD[2],0,1)[...,None]**6;cl=cl+mu*re*SB([.30,.42,.50]);hz=np.clip(np.exp(y*16),0,1)[...,None];cl=cl*(1-.8*hz)+.8*hz*SB([1.30,1.22,1.14]);k=np.clip((.012-y)*90,0,1)[...,None];return C_*(1-k)+cl*k
def ceu61(R=0.,esc=0.,n=None,c0=0.,raio=0.,alto=0.):
    """R = raio da nuvem de fumaça; esc = 0 dia .. 1 temporal; n,c0 = rasgo por onde o sol volta"""
    def f(d,T):
        y=d[...,1];mu=np.clip(d@SB(SOLD),0,1);h=np.exp(-np.maximum(y,0)*7.)[...,None];C_=foto(d,T);C_=C_*(1-.30*h)+.30*h*SB([.98,.90,.80])
        if alto: C_=tapete(d,T,C_*SB([1.,.93,.88]))
        C_=C_+(np.clip((mu-(.9990-.0050*alto))*2600,0,1)*26+mu**(700-450*alto)*1.6*(1+2*alto)+mu**60*(.16+.6*alto)+mu**9*.04)[...,None]*SB([.66,.90,1.])
        if R>.05:
            h_=np.maximum(y,.012);px,pz=d[...,0]*HC/h_-CC[0],d[...,2]*HC/h_-CC[1];r=np.hypot(px,pz);k=1/max(26.,R*.16);A_,B_=px*k*60+T*3,pz*k*60;no=lambda a,b:.55*_am(a,b,1.)+.30*_am(a+91,b+T*5,2.6)+.15*_am(a+17,b+33,6.1);N=no(A_,B_);N2=no(A_-SOLD[0]*9,B_-SOLD[2]*9);D=np.clip((1.12*R*(.62+.75*N)-r)/(.20*R+2),0,1)
            if n is not None: nn=np.array(n,float)/np.linalg.norm(n);l=px*nn[0]+pz*nn[1]-c0*3.2+(N-.5)*34;D=D*np.clip(l/12,0,1)
            D=D*np.clip((y+.01)*60,0,1);rel=np.clip(.55+(N-N2)*3.4+.35*(N-.5),0,1)[...,None];cl=SB([.36,.52,.38])*(1-rel)+SB([.92,1.10,.92])*rel;cl=cl*(1-esc)+esc*(SB([.125,.100,.085])*(1-rel)+SB([.36,.31,.28])*rel);cl=cl*(1-.35*D[...,None]*(1-esc))+(mu**14*.9*(1-D))[...,None]*SB([.6,.9,1.])+raio*SB([1.2,1.0,.9])*(.25+N[...,None]**2*2);C_=C_*(1-D[...,None])+cl*D[...,None]
        if esc>0: C_=C_*(1-.45*esc*h)
        return C_
    return f
def neblina(O,Z,esc=0.,k=1.):
    z=np.minimum(Z,9e5)*.001;a=((1-np.exp(-np.maximum(z-14,0)/(2300-1500*esc)*k))*(Z<9e5)*.92)[...,None].astype(np.float32);return O*(1-a)+a*(SB([1.02,.90,.78])*(1-esc)+esc*SB([.34,.30,.28]))
def calor(O,Z,T,f=1.):
    a=f*np.clip((cv2.erode(Z,np.ones((9,9)))*.001-25)/120,0,1)*1.7;return cv2.remap(O,(_rx+a*np.sin(_ry*.11-T*15+np.sin(_rx*.02))).astype(np.float32),(_ry+.7*a*np.sin(_ry*.07+_rx*.03-T*11)).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def rio(T,P,trem=0.,R=0.,n=None,c0=0.,esc=0.,q=1.,raio=0.,mao=1.,chuva=0.,varal=True,seco=False,alto=0.,agua=.33,ferve=0.,canto=0.):
    """a laje com tudo ligado; devolve a cena"""
    m=esc>.75 and not seco or seco=='m';s=S_(T,cam6(T,P,trem,mao),'alto' if alto else 'lajem' if m else 'laje',tuple(SOLD),0);s.si=0.;s.disco=0.;s.seco=1.;s.est=0;s.via=0;sky=ceu61(max(R,min(17*R,46.)) if n is None else R,esc,n,c0,raio,alto);s.p['ceuf']=sky;s.p['env']=lambda T_:np.where(_ED[...,1:2]>-.02,sky(_ED,T_),SB([.42,.50,.56])*(1-.75*esc))*1.;s.esc=esc
    k=1-esc;s.l=[(tuple(SOLD),(8.4*k,7.1*k,5.2*k) if n is None else (8.4,7.1,5.2),.010,1),(nor3((.42,.50,-.76)),(.92*k+.62*esc,.90*k+.74*esc,.86*k+1.0*esc),.25,1),(nor3((-.80,.35,-.35)),(.30*k+.30*esc,.40*k+.42*esc,.56*k+.62*esc),.35,1)]
    if raio>.02: s.l.append((nor3((-.5,.7,.3)),(5*raio,6*raio,8*raio),.05,1))
    s.am=tuple(SB((.115,.13,.155))*k+SB((.12,.135,.165))*esc);s.fill=(.35,.36,.38);s.ex=.70+.66*esc;s.fog=.0;s.p['quente']=.05*k;s.d+=(mar(T)+agua_(T,agua,ferve)) if not alto else []
    if canto>.02:
        for g_,dr in((T*1.1,(-.8,.35,-.5)),(T*1.1+.5,(.8,.25,-.45))): s.l.append((nor3(dr),tuple(5.5*canto*np.clip(np.abs((g_+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)),.2,1))
    if R>0: s.d+=sombra(R,n,c0,T=T)
    if varal and not alto: s.d+=roupas(T,1+1.8*esc)
    def an(O,Z,T_,t_):
        O=neblina(O,Z,esc,.45)
        if esc<.5 and not alto: O=calor(O,Z,T,q)
        for f_ in s.fx: O=f_(O,Z)
        if chuva>.02: O=CI.chuva(O,Z,s.cm,T,(.80,.72,.66),.85*chuva,n=1100)
        return O
    if alto: s.p['semchao']=1
    s.fx=[];s.p['antes']=an;return s
# ---------------- ele e o baseadão
def loc(p,o=O0,rumo=0.):
    a=math.radians(rumo);v=np.array(p,float)-o;return (1000*(v[0]*math.cos(a)+v[2]*math.sin(a)),-1000*v[1],1000*(v[0]*math.sin(a)-v[2]*math.cos(a)))
def fuma(s,T,o=O0,rumo=0.,dl=(-.55,.05,.80),L=1.75,aceso=1.,ch='v',torce=0.,afasta=0.,m1=.40,m2=.62,uma=True,**kw):
    """as duas mãos seguram o baseadão na boca; dl = direção no corpo dele"""
    dl=un_(dl);af=VI(.02,-.16,.10)*afasta;b=VI(0,-.070,.030)+af;h=lambda q:tuple((b+dl*q+VI(0,-.045,0))*[1000,-1000,1000]);k=dict(me=h(m1),md=h(m2),mE='segura',mD='segura',ab=.62,modo='pe')
    if uma: k.pop('md');k.pop('mD')
    k.update(kw);s.g3('vampiro',o,T,rumo,.25,ch=ch,**k);p=s.pt[ch];a=math.radians(rumo);w=lambda v:VI(v[0]*math.cos(a)+v[2]*math.sin(a),v[1],v[0]*math.sin(a)-v[2]*math.cos(a));B_=p['boca']+w(af)*(afasta>0);hm=(p['mE']+p['mD'])/2+VI(0,.045,0) if not uma else p['mE']+VI(0,.045,0);d=un_(un_(hm-B_)*.65+w(dl)*.35);M_,e=bomba(B_-d*.02,d,L,aceso,torce,T);s.d+=M_;p['pt']=e;p['dir']=d;return p
def ombro(s,T,o=O0,rumo=0.,L=1.75,aceso=0.,ch='v',torce=1.,lado=1,**kw):
    k=dict(me=(-100,325,320),mE='segura',modo='pe',ab=.62);k.update(kw);s.g3('vampiro',o,T,rumo,.25,ch=ch,**k);p=s.pt[ch];h=p['mE']+p['frente']*.03;q=p['omE']*.72+p['orE']*.28+VI(0,.075,0)-p['lado']*.05;d=un_(q-h);M_,e=bomba(h-d*.09,d,L,aceso,torce,T);s.d+=M_;p['pt']=e;p['dir']=d;return p
def rolo(s,T,Z,O,p,f=1.,L=1.,alt=2.6,r=.10,luz=1.):
    """a fumaça grossa que sai da brasa"""
    O=lampejo(O,s.cm,p,.10*f*(1+.35*math.sin(T*13)+.2*math.sin(T*31)),(.10,.55,2.2),.05);return fumaca(fumaca(O,s.cm,Z,T,p,46,alt,r*1.25,tuple(SB((.40,.50,.42))*luz),2.6*f,(-.25,0,.35),2.0),s.cm,Z,T,p+VI(-.05,.06,.03),46,alt*1.03,r*1.0,tuple(SB((.84,.96,.86))*luz),1.9*f,(-.32,0,.35),2.0,9)
def vapor(s,T,Z,O,q='v',f=1.): p=s.pt[q];return fumaca(O,s.cm,Z,T,[p['topo'],p['omE']+VI(0,.05,0),p['omD']+VI(0,.05,0),p['coE'],p['coD'],p['topo']],40,.60,.075,(.86,.86,.88),.62*f,(0,0,.05),1.1)
def queima(s,T,Z,O,f,pts=('omE','omD','coE'),q='v'):
    if f<.03: return O
    P=[s.pt[q][k]+VI(0,.04,0) for k in pts];O=O+cv2.resize(CI.fogo(s.cm,Z,T,P,n=46,alt=.38,r0=.055,C_=FAR,f=3.*f,chao=False),(W,H));return fumaca(O,s.cm,Z,T,P,26,.8,.06,(.10,.10,.11),.8*f,(0,0,.1),1.2)
def salta(O,Z,s,T,f=1.):
    """respingos no chão da laje"""
    P=[];I=[]
    for i in range(150): a=_pt[i];c=T*2.6+a[0]*7;j=int(c);u=c-j;r=_pt[(i*7+j*13)%260];P.append((-4+8*r[0],.02+.10*u*(1-u)*4*(.4+r[2]),-4+7.4*r[1]));I.append((1-u)*.55*f)
    return O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),np.full(150,.011),np.tile(SB([.8,.72,.66]),(150,1)),np.array(I),None),(W,H))
# ================= CENAS (v2)
VV=v0;SBR=lambda k,T:sm(v0(k)-.05,v0(k)+.10,T)*(1-sm(fv(k)-.05,fv(k)+.12,T))
def ginga(T,k):
    """quando ele canta: balança e as luzes coloridas acendem"""
    a=SBR(k,T);w=T*2*np.pi*104/60;return a,dict(lat=9*a*math.sin(w*.5),cab=(8*a*math.sin(w*.5+.6),-5*a,10*a*math.sin(w*.5)),tor=8*a*math.sin(w*.5))
def salpica(O,s,Z,T,T0,p,f=1.,n=120): return CI.faiscas(s.cm,Z,T,T0,p,(0,1.,0),n,3.4*f,1.0,SB([[1.5,1.35,1.1],[1.1,.95,.7],[.6,.45,.28],[.3,.2,.1]])*.55,O,5,1.1)
A_=0.;A2=1.62;A3=v0('n02')-.10;B0=v0('n03')-.18;AC=ww('n03','acende',-.02);B3=v0('n04')-.16;P0=v0('n05')-.10;SP=ww('n05','piscina',.12);FV=ww('n05','ferve',-.02);C0=v0('n06')-.42;C2=v0('n07')-.08;PR=ww('n07','parou',-.10);VC=v0('v01')-.30;C5=v0('v01')-.07
D0=v0('n08')-.32;D2=v0('n09')-.08;DV=ww('n09','rio',-.1);PO=v0('n10')-.14;AV=ww('n10','avião',-.20);E0=v0('n11')-.30;CH_=ww('n11','chove',-.05);E2=v0('n12')-.10;E3=ww('n12','você',-.10);E4=v0('v02')-.10
F0=fv('v02')+.12;PG=v0('n13')-.16;F3=v0('v03')-.18;F4=v0('n14')-.12;G0=fv('n14')+.02;U0=v0('n16')-.22;S0=v0('n17')-.30;S2=ww('n17','lá',-.12);S3=v0('v04')-.12;H0=fv('v04')+.62;H2=v0('n19')-.10;OL=ww('n19','você',.25);J0=v0('v05')-.14;J1=fv('v05')+.04
# ---- A: ovo frito no chão, ele e o monstro no ombro
EG=VI(-.20,.012,-1.06);TE=.34
PA=planos([[(0,(.30,.50,-2.05),(-.20,.80,-.2),8,640),(.50,(.34,.44,-2.02),(-.20,.90,-.1),5,650),(A2-.02,(.42,1.10,-1.62),(-.16,1.72,.2),-3,690)],
 [(A2,(1.5,2.05,-1.35),(-.32,1.70,.6),-7,740),(A2+1.,(.55,2.05,-1.60),(-.22,1.85,1.2),-2,780),(A3-.02,(-.60,1.90,-1.5),(-.12,1.78,1.),4,800)],
 [(A3,(.55,1.55,-1.05),(-.04,1.66,0),-6,860),(A3+1.2,(.12,1.62,-.78),(-.03,1.68,0),1,900),(B0,(-.22,1.66,-.64),(-.01,1.68,0),4,930)]])
def A1(t,d,T):
    s=rio(T,PA,.03+.22*pul(T,TE,5.));cs=cpos6(s);u=T>=A3;_2=v0('n02')
    kA=dict() if T>=A2 else dict(uma=True,ac=0.,tomba=-.42,fura=.30,L=1.75,modo='pe',me=(-300,250,260))
    (ombro if T>=A2 else foguete)(s,T,*(() if T>=A2 else (O0,)),**kA,**dict(torce=1.),sorri=.35+.45*bafo(T,(_2+.9,1.6)),ab=.55+.35*bafo(T,(_2+.75,.8)),boca=.30*bafo(T,(_2+1.0,1.3)),md=(330,420+20*math.sin(T*2.1),190) if not u else (250,790,60),mD='aberta' if not u else 'solta',cab=(0,8*(T<A2)*(1-sm(.6,1.3,T))-2,5*math.sin(T*1.2)),olha=(EG if T<1.0 else cs) if T<A2 or u else VI(-.9,2.6,.5),lat=3*math.sin(T*.9),mau=.25*u)
    if T<A2+.2: s.d+=ovo(T,TE,EG,1.15)
    if A2<=T<A3: s.d+=pombo(T,(2.0,.62,3.63),160+20*math.sin(T),0)
    s.fx+=[lambda O,Z:vapor(s,T,Z,O,'v',1.1+.6*u),lambda O,Z:queima(s,T,Z,O,.35*bafo(T,(_2+1.2,1.4)),('topo',))]
    if TE<T<A2: s.fx.append(lambda O,Z:fumaca(O,s.cm,Z,T,[EG+VI(a,.03,b) for a,b in((0,0),(.08,.03),(-.07,.04),(.02,-.07))],34,.55,.045,(.88,.88,.90),1.0*sm(TE,TE+.4,T),(0,0,.05),.9))
    s.dof=.05*u;s.p['flash']=.7*(1-sm(0,.14,T))**2;return s
# ---- B: o sol acende o baseado... e ele
PB=planos([[(B0,(-1.9,1.25,-1.4),(-.05,1.85,.4),6,700),(AC-1.0,(-1.55,1.0,-1.35),(-.12,2.05,.5),2,740),(AC-.52,(-1.25,.95,-1.45),(-.12,2.15,.6),-3,780)],
 [(AC-.51,(.95,1.95,.10),(-.42,2.45,1.15),-8,780),(AC+.15,(.72,2.05,.22),(-.46,2.52,1.18),-2,860),(B3-.02,(.55,2.05,.30),(-.46,2.42,1.12),6,900)],
 [(B3,(1.05,1.50,-1.25),(-.10,1.60,0),-7,800),(B3+.7,(.25,1.66,-1.20),(-.15,1.62,0),2,840),(P0,(-.10,1.45,-1.35),(-.18,1.60,0),7,820)]])
CRV=mat('crv',c=(.018,.016,.015),ru=.95,re=.15);BRV=mat('brv',c=(1.,.22,.02),ru=.9,em=1.0)
def s_o(T): return VI(.35,1.45,-.3) if math.sin(T*5.1)>0 else VI(-.4,1.4,-.2)
def B1(t,d,T):
    s=rio(T,PB,.03+.5*pul(T,AC,4.)+.12*(T>B3+.3));q=T>=B3;ac=sm(AC-.05,AC+.12,T);f=sm(B3+.05,B3+.5,T)
    if not q: fuma(s,T,rumo=180.,dl=(.12,.62,.80),L=1.75,aceso=ac,uma=False,torce=0. if ac>.4 else 1.,ab=.45+.6*ac,sorri=.4,m1=.36,m2=.62,olha=VI(-.5,2.6,1.2))
    else: fuma(s,T,dl=(-.85,.03,.50),L=1.72,aceso=1.,ab=1.08,medo=.85*f,boca=.4*f,olha=s_o(T),cab=(0,3,9*math.sin(T*15)*f),lat=5*math.sin(T*13)*f,treme=1.*f,sobe=.5)
    p=s.pt['v']
    if not q and ac>.4:   # borda queimada: papel preto, folha em brasa
        h=np.random.default_rng(5);d=un_(p['pt']-p['boca']);u_=un_(np.cross(d,(0,1,0)));w_=np.cross(u_,d);e=p['pt']-d*.03;re=float(rbj(np.array([1.75]))[0]);k=sm(AC,AC+.35,T);t_=np.linspace(0,1,7)
        s.d.append(tubo3(e-d*(.10+.06*k)+t_[:,None]*d*(.135+.06*k),re*(1.035+.03*np.sin(t_*9)),CRV,26))
        for i in range(60):
            g=i*2.39996;r_=re*1.0*math.sqrt((i+.5)/60);n=u_*math.cos(g)+w_*math.sin(g);b=e+n*r_;fo_=e+n*(r_*1.30+.008)+d*(.05+.055*h.random());s.d.append(tubo3([b,(b+fo_)/2+n*.006,fo_],[.011,.017,.003],CRV if i%5 else BRV,7))
    def fx(O,Z):
        if T<AC+.6 and not q: O=lampejo(O,s.cm,p['pt'],.9*sm(AC-.6,AC,T)*(1-.80*sm(AC+.08,AC+.30,T))*(.8+.2*math.sin(T*40)),(.30,.95,2.2),.05);O=CI.faiscas(s.cm,Z,T,AC,tuple(p['pt']),(0,.6,0),130,3.2,.9,FAR,O,3,1.4)
        if ac>.1 and T<AC+1.6: O=O+cv2.resize(CI.fogo(s.cm,Z,T,[p['pt']+VI(0,.02,0)],n=90,alt=.60*(1-.6*sm(AC+.4,AC+1.5,T)),r0=.11,C_=FAR,f=1.7*ac,chao=False),(W,H))
        if ac>.5: O=rolo(s,T,Z,O,p['pt'],1.)
        return queima(s,T,Z,vapor(s,T,Z,O,'v',1.3),1.5*f,('omE','omD','coE','topo') if f>.5 else ('omE','omD'))
    s.fx.append(fx);s.p['flash']=.30*pul(T,AC,6.)+.15*(1-sm(0,.1,t));return s
# ---- P: pula na piscina e a piscina ferve
PZ_=VI(-2.75,1.72,.50);PP=planos([[(P0,(-.55,1.0,-2.35),(-1.2,1.35,.2),-6,680),(SP,(-1.55,1.15,-2.35),(-2.55,1.15,.5),4,720),(SP+.42,(-1.85,1.05,-2.0),(-2.70,.95,.5),6,740)],
 [(SP+.43,(-2.15,1.55,-1.05),(-2.74,1.35,.5),-6,820),(FV-.02,(-2.45,1.35,-1.15),(-2.76,1.25,.5),0,860)],
 [(FV,(-1.55,2.35,-1.2),(-2.72,.70,.45),-8,720),(C0,(-2.10,1.75,-1.45),(-2.74,1.15,.45),5,760)]])
def P1(t,d,T):
    fe=sm(SP+.45,FV+.15,T);s=rio(T,PP,.03+.4*pul(T,SP,5.)+.10*fe,agua=.34-.20*sm(FV,C0+.3,T),ferve=1.5*fe);j=np.clip((T-(P0+.18))/(SP-P0-.18),0,1);o=mx(VI(-.75,1.72,.05),PZ_,j)+VI(0,.95*4*j*(1-j)*.55,0);na=T>=SP;q=T>FV
    if not na: p=ombro(s,T,o=o,rumo=-35*(1-j),aceso=1.,torce=0.,L=1.7,modo='corre' if T<P0+.18 else 'pe',fase=T*11,md=(420,-260,80),mD='aberta',boca=.6,medo=.8,ab=1.1,sobe=.6,olha=PZ_-VI(0,1.2,0),pes=((.26,.30,.22),(-.22,.42,.10)) if 0<j<1 else None)
    else: k=math.exp(-(T-SP)*5);p=ombro(s,T,o=o-VI(0,.10*k*math.cos((T-SP)*16),0),aceso=1.,torce=0.,L=1.7,md=(330,560+40*math.sin(T*3),240) if not q else (380,-120+50*math.sin(T*17),150),mD='solta' if not q else 'aberta',sorri=.7*(1-fe),ab=.40+.75*fe,medo=.95*sm(FV-.3,FV,T),boca=.05+.6*sm(FV-.05,FV+.1,T),olha=None if T<SP+.6 else VI(-2.75,.35,.1),cab=(0,-4*(1-fe),8*math.sin(T*19)*fe),treme=.9*fe,sobe=.7*fe)
    def fx(O,Z):
        w=PZ_*[1,0,1]+VI(0,.34,0);O=salpica(O,s,Z,T,SP,tuple(w),1.25,170);O=salpica(O,s,Z,T,FV+.05,tuple(w),.7,60)
        if T<SP: O=queima(s,T,Z,O,1.6,('omE','omD','topo'))
        else: O=fumaca(O,s.cm,Z,T,[s.pt['v'][k]+VI(0,.04,0) for k in('omE','omD','topo')],40,.9,.09,(.92,.92,.94),1.6*math.exp(-(T-SP)*1.3)+.2,(0,0,.1),.9)
        O=rolo(s,T,Z,O,p['pt'],.9)
        if fe>.05: O=fumaca(O,s.cm,Z,T,[w+VI(.6*math.cos(a),-.05,.6*math.sin(a)) for a in np.arange(7)*.9],70,1.5,.17,(.95,.95,.97),(1.1+1.2*sm(FV,C0,T))*fe,(0,0,-.10),1.0,3)
        return O
    s.fx.append(fx);s.p['flash']=.10*(1-sm(0,.1,t))+.55*sm(C0-.22,C0,T)**2;return s
# ---- C: a sombra que salva
PC=planos([[(C0,(1.15,.60,-2.0),(-.25,1.55,.2),-6,700),(C0+1.3,(.2,1.25,-1.75),(-.30,1.75,.3),0,720),(C2-.02,(-.7,2.15,-1.65),(-.20,1.35,.2),6,720)],
 [(C2,(1.05,1.30,-1.25),(-.24,1.72,-.15),5,780),(PR-.05,(.10,1.52,-1.60),(-.28,1.72,-.15),-2,820)],
 [(PR-.04,(.75,.55,-1.5),(.0,.25,-.1),-9,740),(PR+.70,(.35,.38,-1.15),(0,.18,-.05),-3,760)],
 [(PR+.71,(.62,1.5,-1.35),(0,1.62,0),-5,820),(C5-.02,(.45,1.55,-1.15),(0,1.66,0),-2,860)],
 [(C5,(-.62,1.45,-1.25),(-.02,1.62,0),8,820),(C5+1.1,(.12,1.55,-.92),(-.02,1.65,0),-5,860),(D0,(.42,1.60,-1.05),(-.01,1.66,0),-9,840)]])
def C1(t,d,T):
    pa=sm(PR-.05,PR+.15,T)*(1-sm(VC,VC+.22,T));R=np.interp(T,[C0+.15,C0+1.3,C2,PR,PR+.7,VC,VC+.4,D0],[.0,1.3,2.0,2.2,.42,.30,2.0,3.2]);ca,gk=ginga(T,'v01');s=rio(T,PC,.02+.2*pa,R=R,agua=.10,canto=ca);med=max(pa,1-sm(C0+.5,C0+1.3,T));su=bafo(T,(C0+.2,1.6),(C2+.3,1.4),(VC+.05,.5));k=dict(cab=(0,-7*su*(1-pa),4*math.sin(T*1.1)));k.update(gk if ca>.02 else {})
    if T<C5: p=fuma(s,T,dl=(-.60,.04,.74),L=np.interp(T,[C0,D0],[1.70,1.52]),afasta=pa*1.6,boca=.5*pa,ab=.50+.65*med,medo=.8*med,sorri=.45*(1-med),olha=VI(0,.1,-.4) if pa>.4 else VI(-.8,1.6,-1.2),sobe=.3+.4*med,treme=.9*pa,**k)
    else: p=ombro(s,T,L=1.52,aceso=1.,torce=0.,boca=fal(T,'v01',g=1.2),sorri=.55,mau=.25,ab=.55,olha=cpos6(s),md=(360,-60+130*math.sin(T*5.4),230),mD='aberta',**k)
    def fx(O,Z):
        O=rolo(s,T,Z,O,p['pt'],1.1*(1-.75*pa),alt=3.4,r=.13);O=vapor(s,T,Z,O,'v',.6*med+.15);O=queima(s,T,Z,O,1.*pa,('peE','peD','joD'))
        return fumaca(O,s.cm,Z,T,s.pt['v']['boca']+s.pt['v']['frente']*.05,30,.35,.05,(.72,.78,.74),1.0*bafo(T,(C2+1.6,1.0)),tuple(s.pt['v']['frente']*.6),1.2)
    s.fx.append(fx);s.dof=.04*(T>C5);s.p['flash']=.60*(1-sm(0,.28,t))**2;return s
# ---- D: cresce e pega o Rio inteiro
MT_=VI(12.,SEA+.40,float(orla(12.))-10.5);AC_=VI(4.6,13.4,15.);PT=PO+1.12
PD=planos([[(D0,(-.25,1.45,-1.35),(-.05,1.75,0),4,780),(D0+.7,(-1.2,2.9,-5.),(0,2.6,4.),-6,660),(D0+1.55,(1.6,8.5,-13.),(0,6.,20.),-3,600),(D2-.02,(4.,17.,-24.),(0,11.,50.),6,600)],
 [(D2,(2.15,.42,-2.75),(1.42,.42,-1.5),-7,900),(DV-.02,(1.55,.50,-2.50),(1.42,.44,-1.5),3,960)],
 [(DV,tuple(MT_+VI(-1.4,.9,-1.9)),tuple(MT_+VI(-.12,1.35,0)),-6,760),(PO-.02,tuple(MT_+VI(.55,1.5,-1.45)),tuple(MT_+VI(.02,1.48,0)),4,800)],
 [(PO,(-1.55,.24,-2.70),(-.80,.42,-1.75),7,820),(PT-.15,(-.45,.40,-2.75),(-.10,.62,-1.75),-3,800),(PT+.25,(.05,.46,-2.85),(.38,.26,-1.75),0,860),(AV-.02,(.22,.50,-2.70),(.42,.24,-1.75),4,900)],
 [(AV,(-.9,.95,-2.6),(1.4,6.0,8.),-8,640),(E0,(.3,1.10,-2.9),(1.9,6.8,9.),8,660)]])
def D1(t,d,T):
    R=np.interp(T,[D0,D0+.8,D0+1.6,D2,PO,E0],[3.2,12.,55.,150.,300.,460.]);e=.35*sm(D0+1,PO+1,T);s=rio(T,PD,.02+.3*pul(T,PT,8.),R=R,esc=e*.9,q=1-e,agua=.10);bei=DV<=T<PO;s.l[1]=(s.l[1][0],tuple(SB(s.l[1][1])*1.25),.25,1)
    L_=np.interp(T,[D0,E0],[1.5,1.05]);p=None
    if not bei:
        sent=PO<=T<AV;p=fuma(s,T,o=O0 if not sent else VI(-.95,1.72,.75),rumo=0 if not sent else -8,dl=(-.55,.10,.80) if not sent else (.55,.05,.80),L=L_,ab=.46+.3*(T>=AV),sorri=.45,olha=VI(0,6,8) if not sent and (T<D0+.7 or T>=AV) else None,cab=(0,-6,6*math.sin(T*1.1)),lat=4*math.sin(T*.8));s.d+=cao(T,(1.5,0,-1.35),12)
    if bei:   # o vendedor de mate, na brisa
        fs=T*3.1;o=MT_+VI(-.25+.30*(T-DV),1.72,0);s.g3('vampiro',tuple(o),T,-22,.25,ch='h',modo='anda',fase=fs,passo=.13,queim=3,ab=.42,sorri=.8,boca=.12+.1*math.sin(T*2),me=(-330,690,60),md=(330,690,60),mE='segura',mD='segura',cab=(0,-6,9*math.sin(T*1.6)),lat=5*math.sin(T*1.6),olha=None);q=s.pt['h']
        for m_,g in(('mE',0),('mD',180)): s.d+=galao(q[m_]-VI(0,.60,0),g+10*math.sin(T*3));s.d.append(tubo3([q[m_]-VI(0,.10,0),q[m_]-VI(.10,.02,0),q[m_]+VI(0,.01,0),q[m_]-VI(-.10,.02,0),q[m_]-VI(0,.10,0)],.010,GRD,7))
        s.fx.append(lambda O,Z:fumaca(O,s.cm,Z,T,[MT_+VI(x,.2,z) for x,z in((-4,3),(-1.5,4),(1.5,3.5),(4,4),(0,6))],40,1.4,.9,(.74,.82,.76),.75,(.5,0,-.4),4.))
    else:
        s.fx.append(lambda O,Z:rolo(s,T,Z,O,p['pt'],1.3,alt=5. if T<D2 or T>=AV else 3.,r=.22 if T<D2 or T>=AV else .12))
        if T>=D2: s.fx.append(lambda O,Z:fumaca(O,s.cm,Z,T,[VI(x,.05,z) for x,z in((-3,1.5),(-1,2),(1,1.8),(3,1.),(2.6,-.2),(-2.5,-.4))],36,.7,.42,(.74,.82,.76),.50,(.3,0,-.3),4.))
    if PO<=T<AV:   # o pombo corre, bate asa... e cai duro
        u=T-PO;v_=PT-PO;x=-1.15+1.45*min(1,u/v_)+.12*sm(PT,PT+.3,T);j=np.clip((u-.45)/(v_-.45),0,1);y=.55*4*j*(1-j) if j<1 else .05*abs(math.sin((T-PT)*12))*math.exp(-(T-PT)*7);cx_=sm(PT-.18,PT+.03,T);s.d+=pombo(T,(x,y+.385*cx_,-1.75),0,u*24 if j<1 else .8+.5*math.sin(T*30)*math.exp(-(T-PT)*5),1.25,.75-.45*cx_,.7*cx_,rol=-14*(j>0)*(1-cx_)+4*math.sin(T*22)*(0<j<1),pit=176*cx_,asa=(.6+.9*math.sin(T*55))*(0<j<1)+.15*cx_)
        s.fx.append(lambda O,Z:poeira(s,T,(x,.03,-1.75),PT,1.3,(.62,.62,.58),.9,.45)(O,Z,T,t));s.dof=.07;s.foco=None
    if T>=AV:   # o avião faz um looping bêbado
        th=lambda q:-.9+(q-AV)*3.7
        def pos(q): a=th(q);return AC_+VI(3.6*math.sin(a)+1.2*(q-AV)-1.3,-3.2*math.cos(a),0)
        a=th(T);p_=pos(T);dv=pos(T+.02)-pos(T-.02);an=math.degrees(math.atan2(dv[1],dv[0]));s.d+=aviao(T,p_,90,-an,14*math.sin(T*5),6.2,1.)
        s.fx.append(lambda O,Z:fumaca(O,s.cm,None if 0 else Z,T,[pos(T-k*.05)-VI(0,.1,0) for k in range(4,28)],72,.3,.62,(1.,1.,1.),1.5,(0,0,0),1.1))
    s.p['flash']=.10*(1-sm(0,.1,t));return s
# ---- E: pesa e chove
PE=planos([[(E0,(-1.0,.85,-1.7),(-.15,2.2,1.2),6,680),(CH_-.1,(.30,1.0,-1.8),(-.1,2.5,1.8),-3,680),(E2-.02,(.8,1.5,-2.0),(-.1,1.85,.6),-6,700)],
 [(E2,(-2.6,3.1,-4.0),(0,1.55,.6),-9,660),(E2+1.,(.2,1.9,-3.1),(0,1.55,.5),0,680),(E3-.02,(2.0,1.2,-2.7),(0,1.65,.4),7,700)],
 [(E3,(.9,.40,-2.4),(0,1.85,.1),-7,720),(E4-.02,(-.7,.62,-1.9),(0,1.80,.1),5,740)],
 [(E4,(-.70,1.45,-1.45),(0,1.62,0),7,800),(F0,(.25,1.60,-.86),(0,1.67,0),-6,900)]])
_viz=((3,VI(-1.75,1.72,.75),0.),(4,VI(1.55,1.72,.60),1.4),(5,VI(.85,1.72,1.75),2.6))
def festa(s,T,quem=(0,1,2),**kw):
    for i in quem:
        q,o,f=_viz[i];w=T*7.2+f;pu=abs(math.sin(w*.5+f));k=dict(modo='pe',me=(-300-60*math.sin(w),-250+130*math.sin(w+1),90),md=(300+60*math.sin(w*1.0+1),-250+130*math.sin(w+2.4),90),mE='aberta',mD='aberta',boca=.45+.35*math.sin(T*5+f),sorri=.85,ab=.72,lat=10*math.sin(w*.5),cab=(18*math.sin(w*.5),-12,8*math.sin(w*.5+1)),tor=14*math.sin(w*.5+.5),pes=None);k.update(kw);s.g3('vampiro',tuple(o+VI(.10*math.sin(w*.5),.13*pu,0)),T+f,14*math.sin(w*.25),.4,ch=f'h{i}',queim=q,**k)
def E1(t,d,T):
    e=.32+.68*sm(E0-.1,CH_-.15,T);rn=.8*max(pul(T,CH_-.42,7.),pul(T,CH_-.22,6.),.7*pul(T,E3+.2,7.));ch=sm(CH_-.05,CH_+.5,T);ca,gk=ginga(T,'v02');s=rio(T,PE,.03+.35*pul(T,CH_-.42,4.),R=600.,esc=e,raio=rn,chuva=ch,q=0,seco=('m' if T>CH_+.35 else True),agua=.10+.2*sm(CH_,E4,T),canto=ca);ale=T>CH_
    L=np.interp(T,[E0,F0],[1.02,.90]);kv=dict(ab=.55+.45*bafo(T,(CH_-.4,.9)),olha=VI(0,5,2.) if T<E2 else (cpos6(s) if T>E3 else None),sorri=.3+.55*ale)
    if T<E2: p=fuma(s,T,L=L,dl=(-.55,.22,.75),cab=(0,-10,3*math.sin(T)),**kv)
    elif T<E3: w=T*7.2;p=ombro(s,T+0,o=O0+VI(.06*math.sin(w*.5),.08*abs(math.sin(w*.5)),0),L=L,aceso=1.,torce=0.,md=(330,-230+110*math.sin(w),90),mD='aberta',boca=.4,lat=8*math.sin(w*.5),**kv)
    else: k=dict(lat=3*math.sin(T*2));k.update(gk if ca>.02 else {});p=ombro(s,T,L=L,aceso=1.,torce=0.,md=tuple(mx((330,-260,120),(380,330,260),sm(E4,E4+.25,T))),mD='aberta' if T>E4 else 'punho',boca=fal(T,'v02',g=1.35),mau=.2,**k,**kv)
    if T>=E2: festa(s,T,(0,1,2) if T<E4 else (0,1));s.d+=cao(T*1.8,(2.5,0,-1.2),40)
    def fx(O,Z):
        O=rolo(s,T,Z,O,p['pt'],.9,alt=1.8,r=.09,luz=.55)
        if ch>.3: O=salta(O,Z,s,T,ch);O=fumaca(O,s.cm,Z,T,[VI(x,.03,z) for x,z in((-3,.5),(-1.,1.5),(1.2,1.),(3,0),(0,-1.5))],30,.6,.40,(.42,.40,.38),.40,(.3,0,0),3.)
        return O
    s.fx.append(fx);s.dof=.05*(T>E4);s.p['flash']=.35*pul(T,CH_-.42,9.);return s
# ---- F: a gota apaga o baseado; o céu responde
PF=planos([[(F0,(-1.30,2.95,-1.45),(-.56,2.75,-.73),-9,800),(F0+.45,(-1.15,2.12,-1.42),(-.56,2.15,-.73),-3,860),(PG,(-1.00,1.92,-1.22),(-.55,1.80,-.73),2,980),(PG+.45,(-.80,2.02,-1.22),(-.52,1.85,-.72),4,960)],
 [(PG+.46,(.62,1.48,-1.35),(-.10,1.63,-.1),-6,800),(PG+1.6,(.15,1.55,-1.20),(-.10,1.65,-.1),0,840),(F3-.02,(-.25,1.62,-1.05),(-.08,1.66,-.05),3,860)],
 [(F3,(-.34,1.60,-1.02),(0,1.66,0),4,880),(F4-.02,(.05,1.63,-.80),(0,1.67,0),-1,920)],
 [(F4,(.70,.35,-1.75),(-.05,2.35,.6),-9,640),(G0,(.45,.30,-1.95),(-.05,2.55,.7),-4,640)]])
def F1(t,d,T):
    rn=.6*pul(T,PG+1.4,8.)+1.0*max(pul(T,F4+.12,9.),pul(T,F4+.45,8.));s=rio(T,PF,.02+.08*(T>F4),R=600.,esc=1.,chuva=1,q=0,seco='m',agua=.30,raio=rn);ap=T>PG;L=.92;s.ex=1.22
    if T<F3: p=fuma(s,T,L=L,dl=(-.70,.05,.72),aceso=0. if ap else 1.,m1=.36,ab=.55 if T<PG+.2 else 1.05,sorri=.6*(T<PG),medo=.6*(T>PG+.15),olha=VI(-.7,1.7,-.8),sobe=.4,cab=(0,0,3*math.sin(T)))
    else: p=ombro(s,T,L=L,aceso=0.,torce=0.,md=(290,330,330),mD='aberta',ab=1.0,medo=.6,sorri=.3*(T<v0('v03')+.6),boca=fal(T,'v03',g=1.2),olha=cpos6(s) if T<F4 else VI(0,9,4),cab=(0,-16*sm(F4,F4+.25,T),0),sobe=.7)
    if T>=F3: festa(s,T,(0,2),me=(-260,700,60),md=(260,700,60),mE='solta',mD='solta',boca=.25,sorri=0.,medo=.5,ab=1.05,cab=(0,-14 if T>F4 else 0,0),lat=0,tor=0,olha=VI(0,9,4) if T>F4 else VI(.0,1.6,.0))
    def fx(O,Z):
        e=p['pt']
        if not ap: O=rolo(s,T,Z,O,e,.9,alt=1.2,r=.06,luz=.6)
        if F0+.10<T<PG: u=(T-F0-.10)/(PG-F0-.10);q=e+VI(0,.05+1.35*(1-u**1.7),0);x,y,z_=pj1(s.cm,q);O=CI.gota(O,x,y,s.cm.f*.026/z_,T,1.)
        if T>PG: w=T-PG;O=fumaca(O,s.cm,Z,T,[e,e+VI(0,.03,0)],54,.9,.075,(.78,.78,.80),2.0*math.exp(-w*.8)+.12,(0,0,.1),1.1);O=CI.faiscas(s.cm,Z,T,PG,tuple(e),(0,.8,0),16,.9,.4,AGC*.35,O,4,1.)
        return salta(O,Z,s,T,.8)
    s.fx.append(fx);s.dof=.09*(T<PG+.46)+.05*(F3<T<F4);return s
# ---- G: o raio acende e o baseado vira foguete
def foguete(s,T,o,rumo=0.,tomba=0.,L=.98,emp=1.,uma=False,ch='v',ac=1.,torce=0.,fura=.40,**kw):
    """ele pendurado do lado do baseado, que cospe fogo por baixo"""
    k=dict(me=(-335,-215,170),md=(-215,-60,215),mE='segura',mD='segura',modo='boia',ab=1.,sobe=.7);k.update(kw);s.g3('vampiro',tuple(o),T,rumo,.25,ch=ch,**k);p=s.pt[ch];a=math.radians(rumo);r=lambda v:VI(v[0]*math.cos(a)+v[2]*math.sin(a),v[1],v[0]*math.sin(a)-v[2]*math.cos(a));d=un_(VI(.04,1,-.05)+r((tomba,0,0)));h=(p['mE'] if uma else (p['mE']+p['mD'])/2)+r((-.02,0,.035));b=h-d*fura;M_,e=bomba(b,d,L,ac,torce,T);s.d+=M_;p['pt']=e;p['cu']=b;p['dir']=d;return p
def jato(s,T,Z,O,p,f=1.,n=120,comp=1.7,fum=1.):
    b,d=p['cu'],-p['dir']
    if f<.03: return O
    O=lampejo(O,s.cm,b,.26*f*(1+.3*math.sin(T*61)),(.5,1.3,2.4),.05);O=O+cv2.resize(CI.fogo(s.cm,Z,T*2.2,[b,b+d*.05,b+d*.12],vel=tuple(d*comp),n=n//3,alt=.05,r0=.085,C_=FAR,f=3.2*f,chao=False),(W,H));O=CI.faiscas(s.cm,Z,T%.35,0,tuple(b),tuple(d*1.6),40,3.,.35,FAR,O,int(T/.35),.8)
    return fumaca(O,s.cm,Z,T,[b+d*(comp*.8+.4*i) for i in range(6)],54,.25,.20,(.86,.88,.86),1.5*f*fum,tuple(d*1.3),.9)
RZ=G0+.40;alt_=lambda T:np.interp(T,[RZ+.05,RZ+.45,U0,S0],[0,.35,3.6,3.7])
PG_=planos([[(G0,(.95,.45,-2.7),(-.05,2.2,.4),-7,620),(RZ,(.75,.32,-2.35),(-.12,1.75,.1),-3,660),(RZ+.55,(.55,.28,-1.95),(-.15,1.95,.1),4,680),(U0,(.35,.22,-1.85),(-.12,5.1,.2),10,680)]])
def G1(t,d,T):
    rn=max(pul(T,G0,5.),.5*pul(T,G0+.22,7.));em=sm(RZ-.1,RZ+.2,T);s=rio(T,PG_,.10+.9*pul(T,G0,5.)+.30*em,R=600.,esc=1.,chuva=1,q=0,seco='m',agua=.30,raio=rn);s.ex=1.18;y=float(alt_(T));tr=T<RZ;x=.02*math.sin(T*71)*em
    p=foguete(s,T,O0+VI(x,y-.02,0),emp=em,medo=.9,boca=.35+.45*em,ab=1.15,olha=VI(0,9,3) if T<RZ+.5 else VI(.2,-2,-1.5),treme=1.,cab=(0,-8,10*math.sin(T*29)),modo='pe' if y<.03 else 'boia')
    if em>.2: s.l.append((tuple(p['cu']+VI(0,-.25,-.15)),(9*em,4.2*em,1.1*em),.10,0))
    festa(s,T,(0,1),me=(-190,-150,60),md=(190,-150,60),mE='aberta',mD='aberta',boca=.8,sorri=0.,medo=.8,ab=1.15,cab=(0,-14*sm(RZ,U0,T),0),lat=2*math.sin(T*9),tor=0,olha=VI(0,1.8+y,0));s.d+=cao(T,(2.5,0,-1.2),40)
    def fx(O,Z):
        O=CI.relampago(O,s.cm,Z,T,G0,p['pt']+VI(-7,26,16),p['pt'],5,.46,1.5);O=CI.faiscas(s.cm,Z,T,G0+.02,tuple(p['pt']),(0,.4,0),150,4.2,.8,FAR,O,3,1.5)
        O=salta(O,Z,s,T,.8);O=jato(s,T,Z,O,p,em)
        return fumaca(O,s.cm,Z,T,[VI(a*math.cos(b),.08,a*math.sin(b)) for a in(.3,.9,1.6) for b in np.arange(6)*1.05],80,.5,.34,(.66,.66,.64),1.3*em,(0,0,0),1.2)
    s.fx.append(fx);s.p['flash']=min(1.,1.0*(1-sm(0,.16,t))**1.5+.25*pul(T,G0+.22,12.));return s
# ---- U: sobe rasgando a nuvem
def hU(T): u=(T-U0)/(S0-U0);return 7.+86.*u**1.55
def PU(T):
    u=(T-U0)/(S0-U0);o=VI(0,hU(T),0);a=math.radians(np.interp(u,[0,1],[-28,46]));r=2.35-.3*u;return [[(T,tuple(o+VI(r*math.sin(a),np.interp(u,[0,.55,1],[1.55,.55,-1.0]),-r*math.cos(a))),tuple(o+VI(-.12,np.interp(u,[0,1],[-.95,-.35]),0)),np.interp(u,[0,1],[-10,8]),np.interp(u,[0,1],[610,680]))]]
def U1(t,d,T):
    u=(T-U0)/(S0-U0);y=hU(T);s=rio(T,PU(T),.30,R=600.,esc=1.,chuva=0,q=0,seco='m',agua=.30);s.ex=1.18;s.p['semchao']=1;x=.03*math.sin(T*47)
    p=foguete(s,T,VI(x,y,0),emp=1.,medo=.7*(1-u),sorri=.6*u,boca=.75,ab=1.1,olha=VI(0,y+9,1) if u>.55 else VI(.4,0,-1.),treme=.7,cab=(0,-6,12*math.sin(T*17)));s.l.append((tuple(p['cu']+VI(0,-.3,-.2)),(9,4.2,1.1),.10,0));k=sm(.52,.97,u)
    def fx(O,Z):
        O=CI.chuva(O,Z,s.cm,T,(.80,.72,.66),1.1*(1-k),vista=(0,34,0),n=1300,chao=False);O=jato(s,T,Z,O,p,1.,150,2.6,.7)
        if k>.01:   # dentro da nuvem: branco passando rápido
            v_=_am(_rx[::4,::4]*.22+40,_ry[::4,::4]*.10-T*1500*.25,1.);v_=cv2.resize(v_,(W,H))[...,None];dz=np.clip(Z*.001/5.,0,1)[...,None];al=np.clip(k*(.35+.9*v_)*(.25+.95*dz)+1.2*max(0,k-.72),0,1);O=O*(1-al)+al*(SB([.62,.58,.54])*(1-k)+SB([1.35,1.30,1.24])*k)*(.7+.5*v_)
        return O
    s.fx.append(fx);s.p['flash']=.10*(1-sm(0,.1,t))+.85*sm(S0-.16,S0,T)**2;return s
# ---- S: em cima da nuvem não tem sombra
def hS(T): u=T-S0;return 1.9*(1-math.exp(-u*3.2))-1.9+.05*math.sin(T*2.2)
SO_=VI(*SOLD);PS=planos([[(S0,(1.7,-.9,-2.6),(-.1,-.6,0),-10,640),(S0+.6,(.9,-.35,-2.3),(-.08,-.25,0),-3,700),(S2-.02,(.1,-.10,-1.75),(-.08,-.12,0),5,760)],
 [(S2,(.95,-.55,-2.1),(-.35,1.1,2.2),-7,640),(S3-.02,(.35,-.45,-1.75),(-.40,1.25,2.2),5,660)],
 [(S3,(.62,.10,-1.05),(-.05,-.04,0),-6,820),(fv('v04')+.02,(.34,.04,-.82),(-.05,-.02,0),2,880)],
 [(fv('v04')+.03,(-1.0,.35,-2.4),(-.05,-.45,0),8,700),(H0,(-.55,.10,-1.9),(-.05,-.45,0),0,740)]])
def S1(t,d,T):
    a=T<S2;v4=fv('v04');qe=sm(v4-.25,v4+.35,T);s=rio(T,PS,.02+.5*qe,q=0,alto=1.);y=hS(T);mo=1-sm(S0+.5,S0+1.1,T);b=S2<=T<S3
    s.ex=.66;p=foguete(s,T,VI(0,y,0),rumo=0 if not b else 200,emp=mo,uma=T>=S3,**(dict(me=(-330,-90,210),md=(270+30*math.sin(T*9),120+40*math.sin(T*13),260),mD='aberta') if T>=S3 else {}),sorri=.7*(a),ab=.55+.6*(T>S2),medo=.95*(T>=S3-.3),boca=max(.25*(T<S0+.7),fal(T,'v04',g=1.2) if T>S3 else 0,.8*qe),olha=None if a else (SO_*60 if b else (cpos6(s) if T<v4 else VI(0,3,-1))),treme=.3*mo+1.*qe,cab=(0,-5*b,4*math.sin(T*2)+10*math.sin(T*23)*qe))
    def fx(O,Z):
        O=jato(s,T,Z,O,p,mo*(.75+.25*math.sin(T*43)),120,1.6,.8)
        if mo<.6: O=fumaca(O,s.cm,Z,T,[p['cu']],22,-.5,.05,(.70,.72,.72),.8*(1-mo),(0,-.2,0),1.1)
        O=vapor(s,T,Z,O,'v',.3+.5*(T>S2)*sm(S2,S3,T));f=.6*sm(S3,v4,T)+2.2*qe;O=queima(s,T,Z,O,f,('omE','omD','topo','coE') if T>v4-.2 else ('topo','omD'))
        if qe>.3: O=queima(s,T,Z,O,2.*qe,('coD','joE','joD','peE','peD'))
        return O
    s.fx.append(fx);s.dof=.03*(S3<T<v4);s.p['flash']=.85*(1-sm(0,.30,t))**2+.99*sm(H0-.14,H0,T)**2;return s
# ---- H: a resposta
PZ=VI(.02,0,-.05);TX=H0+.42;TY=H0+.68;TB=H0+1.02
PH=planos([[(H0,(.75,1.9,-2.0),(-.02,.9,0),-9,680),(H0+.55,(.80,.70,-1.55),(-.05,.35,0),-4,740),(H2-.02,(.35,.40,-1.25),(-.03,.20,0),2,800)],
 [(H2,(-.42,.36,-1.05),(.03,.18,0),6,860),(OL+.4,(-.05,.27,-.86),(.03,.17,0),0,900),(J0-.02,(.10,.27,-.80),(.04,.18,0),-3,900)],
 [(J0,(-.85,.24,-1.95),(.34,.80,.1),7,690),(J0+1.4,(-.35,.20,-1.70),(.32,.74,.1),-3,700),(J1-.02,(.10,.22,-1.50),(.28,.62,.05),-6,720)],
 [(J1,(-.85,.50,-1.70),(.38,.74,.05),6,740),(J1+.7,(-.55,.40,-1.40),(.24,.50,0),0,760),(FIM+.05,(-.22,.32,-1.10),(.12,.30,0),-4,800)]])
def cai(T,T0,p,h=6.,k=.35):
    """queda com quique: devolve posição e giro que sobra"""
    if T<T0: q=T0-T;return VI(*p)+VI(0,min(9.,4.9*q*q*1.6+1.2*q),0),q
    u=T-T0;d1=.22;y=.10*4*(u/d1)*(1-u/d1) if u<d1 else 0;return VI(*p)+VI(0,max(0,y),0),-0.
def H1(t,d,T):
    ca,gk=ginga(T,'v05');s=rio(T,PH,.02+.25*(pul(T,TX,9.)+pul(T,TB,7.)),R=0.,q=1.,seco=False,agua=.12,canto=.8*ca);mt=sm(H0+.15,H0+1.15,T);tr=sm(J1+.10,J1+.45,T);fe=bafo(T,(OL+.40,.22),(J0-.45,.2));w=T*2*np.pi*104/60
    ab_=sm(OL,OL+.20,T)*(1-.94*fe)*(1-.45*sm(J1+.5,J1+.8,T));bc=max(.95*fal(T,'v05',g=1.2),.55*tr);oy=(.8*math.sin(max(0,T-OL-.4)*6)*(T<J0-.7)+.9*sm(J0-.6,J0-.4,T),.55*sm(J0-.6,J0-.4,T))
    M=[(roda(v,0,1.,(0,0,0)),m) for v,m in cinzas(T,ab_,.5*sm(OL-.2,OL,T)+.9*ca*abs(math.sin(w*.5)),1.,oy,boca=bc)];e=.35+.65*mt
    for v,m in M: v=roda(v,0,1.,(0,0,0),0,7*ca*math.sin(w*.5));v[...,1]*=e*(1+.10*ca*math.sin(w));v[...,0]*=.6+.4*mt;v[...,2]*=.6+.4*mt;v[...,:3]+=SB(PZ);s.d.append((v,m))
    a,g=cai(T,TX,PZ+VI(-.20,.0,-.36));s.d+=chinelo_(a,8+g*500,rol=g*420);a,g=cai(T,TY,PZ+VI(.17,.015,-.40));s.d+=chinelo_(a,-24-g*430,rol=g*390)
    en=sm(H2+.55,J0-.55,T);pg=sm(J0-.50,J0-.05,T);boc=PZ+VI(0,.105,-.275);o=mx(VI(2.9,1.72,.45),VI(.98,1.72,.22),en);an_=.01<en<.985;h=None
    if T>=H2+.3:
        if T<J1:   # chega, pega o baseado e leva um susto com a cinza cantando
            su=bafo(T,(v0('v05')+.05,1.2));kw=dict(ab=.6+.55*su,boca=.45*su,sobe=.8*su,medo=.6*su,olha=PZ+VI(0,.2,0),incl=0)
            if an_: s.g3('vampiro',tuple(o),T,75,.3,ch='h',queim=4,modo='anda',fase=T*9,sorri=.3,ab=.6)
            else: foguete(s,T,o=o+VI(.10*su,.05*abs(math.sin(T*30))*bafo(T,(v0('v05')+.05,.25)),0),rumo=34,L=.88,ac=0.,uma=True,tomba=-.35,fura=.25,modo='pe',me=(-290,230,270),ch='h',queim=4,md=(330,420-200*su,190),mD='aberta',lat=6*ca*math.sin(w*.5),**kw)
        else:   # passa a bola
            d=un_(VI(.70,.50,-.06));h=boc+d*(.62+.5*(1-tr));l=loc(h,o,12);M_,e_=bomba(boc+d*(.02+.5*(1-tr)),d,.86,1.,0.,T);s.d+=M_;s.g3('vampiro',tuple(o),T,12,.3,ch='h',queim=4,modo='pe',incl=26,me=(l[0],l[1]-8,l[2]),mE='segura',md=(240,760,60),sorri=.85,ab=.6,olha=PZ+VI(0,.2,0));p_=e_
    if T<J0-.42 or an_ or T<H2+.3:
        a,g=cai(T,TB,VI(-.55,.075,.42));M_,e_=bomba(a,un_(VI(.9,-.005+1.3*g,.10)),.88,0.,0.,T);s.d+=M_
    def fx(O,Z):
        q=T-H0
        if q<1.5: O=O+0;k=np.array([[PZ[0]+(a[0]-.5)*(.9*(1-mt)+.35),max(.03,(a[2]*5.5+.6-q*(3.4+1.4*a[3]))),PZ[2]+(a[1]-.5)*(.9*(1-mt)+.35)] for a in _pt[:240]]);f=(k[:,1]>.05)*1.;A=cv2.resize(CI.bolas(s.cm,Z,k,.010+.016*_pt[:240,3],np.ones((240,3)),f*.9,None),(W,H));A=np.clip(A[...,:1],0,1);O=O*(1-A)+A*SB([.20,.20,.21])
        O=fumaca(O,s.cm,Z,T,[PZ+VI(x,.18,z) for x,z in((0,0),(-.1,.05),(.1,-.05))],34,.9,.07,(.42,.43,.45),1.0*math.exp(-q*.55)*mt+.18,(0,0,.1),1.5)
        for a,b,c_ in((TX,PZ+VI(-.2,.02,-.36),.35),(TY,PZ+VI(.17,.02,-.4),.35),(H0+.75,PZ+VI(0,.05,0),.9),(TB,VI(-.1,.03,.45),.6)): O=poeira(s,T,tuple(b),a,1.1,(.50,.51,.52),1.1,c_)(O,Z,T,t)
        if T>=J1 and tr>.5: O=rolo(s,T,Z,O,p_,.35,alt=.8,r=.05);O=lampejo(O,s.cm,p_,.05+.10*sm(J1+.35,J1+.7,T),(.1,.55,2.2),.05);O=fumaca(O,s.cm,Z,T,[boc+VI(-.05,.0,-.03),PZ+VI(-.05,.31,0),PZ+VI(.05,.31,0)],46,.55,.055,(.86,.92,.86),1.8*sm(J1+.7,J1+.95,T),(0,0,-.15),1.1)
        return O
    s.fx.append(fx);s.dof=.05*(H2<T<J0);s.p['flash']=.99*(1-sm(0,.34,t))**2;return s
CENAS=[(0,A1),(B0,B1),(P0,P1),(C0,C1),(D0,D1),(E0,E1),(F0,F1),(G0,G1),(U0,U1),(S0,S1),(H0,H1)]
CENAS=[(round(math.ceil(a*FPS-1e-6)/FPS,5),f_) for a,f_ in CENAS];CORTES[:]=sorted(set(round(c,5) for c in CORTES))
C3.pronto()
