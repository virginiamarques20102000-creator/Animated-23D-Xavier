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
def ceu61(R=0.,esc=0.,n=None,c0=0.,raio=0.):
    """R = raio da nuvem de fumaça; esc = 0 dia .. 1 temporal; n,c0 = rasgo por onde o sol volta"""
    def f(d,T):
        y=d[...,1];mu=np.clip(d@SB(SOLD),0,1);h=np.exp(-np.maximum(y,0)*5.)[...,None];C_=SB([1.05,.52,.17])*(1-.35*np.clip(y,0,1))[...,None]*(1-h)+h*SB([1.02,.98,.92]);q=1/np.maximum(y+.06,.05);u,v=d[...,0]*q,d[...,2]*q
        c=np.clip((.6*_am(u*95+T*2,v*95,1.)+.4*_am(u*95+T*3,v*95+77,2.7)-.60)/.16,0,1)[...,None]*np.clip(y*9,0,1)[...,None]*.55;C_=C_*(1-c)+c*SB([1.35,1.33,1.30])
        C_=C_+(np.clip((mu-.9990)*2600,0,1)*26+mu**700*4.+mu**60*.75+mu**9*.22)[...,None]*SB([.66,.90,1.])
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
def rio(T,P,trem=0.,R=0.,n=None,c0=0.,esc=0.,q=1.,raio=0.,mao=1.,chuva=0.,varal=True,seco=False):
    """a laje com tudo ligado; devolve a cena"""
    m=esc>.75 and not seco or seco=='m';s=S_(T,cam6(T,P,trem,mao),'lajem' if m else 'laje',tuple(SOLD),0);s.si=0.;s.disco=0.;s.seco=1.;s.est=0;s.via=0;sky=ceu61(max(R,min(17*R,46.)) if n is None else R,esc,n,c0,raio);s.p['ceuf']=sky;s.p['env']=lambda T_:np.where(_ED[...,1:2]>-.02,sky(_ED,T_),SB([.42,.50,.56])*(1-.75*esc))*1.;s.esc=esc
    k=1-esc;s.l=[(tuple(SOLD),(8.2*k,7.1*k,5.4*k) if n is None else (8.2,7.1,5.4),.010,1),(nor3((.42,.50,-.76)),(1.15*k+.62*esc,1.12*k+.74*esc,1.05*k+1.0*esc),.25,1),(nor3((-.80,.35,-.35)),(.40*k+.30*esc,.52*k+.42*esc,.70*k+.62*esc),.35,1)]
    if raio>.02: s.l.append((nor3((-.5,.7,.3)),(5*raio,6*raio,8*raio),.05,1))
    s.am=tuple(SB((.15,.17,.20))*k+SB((.12,.135,.165))*esc);s.fill=(.35,.36,.38);s.ex=.70+.66*esc;s.fog=.0;s.p['quente']=.05*k;s.d+=mar(T)
    if R>0: s.d+=sombra(R,n,c0,T=T)
    if varal: s.d+=roupas(T,1+1.8*esc)
    def an(O,Z,T_,t_):
        O=neblina(O,Z,esc)
        if esc<.5: O=calor(O,Z,T,q)
        for f_ in s.fx: O=f_(O,Z)
        if chuva>.02: O=CI.chuva(O,Z,s.cm,T,(.80,.72,.66),.85*chuva,n=1100)
        return O
    if esc<.5 and R<20: s.d+=pipas(T)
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
# ================= CENAS
_1=v0('n01');_2=v0('n02');_3=v0('n03');_4=v0('n04');_5=v0('n05');_6=v0('n06');_7=v0('v01');_8=v0('n07');_9=v0('n08');_10=v0('n09');_11=v0('n10');_12=v0('n11');_13=v0('v02');_14=v0('n12');_15=v0('v03');_16=v0('n13');_17=v0('n14')
# ---- A: a laje, ele e o monstro no ombro
PA=planos([[(0,(-1.35,2.62,-.55),(-.95,2.55,.55),-14,640),(.45,(-1.25,2.25,-1.35),(-.42,1.95,.2),-9,680),(1.3,(-.12,1.10,-1.75),(-.14,1.62,0),4,740),(2.35,(.85,.80,-1.85),(-.16,1.72,.1),7,740)],
 [(2.36,(1.4,1.95,-1.25),(-.35,1.72,.6),-7,740),(3.6,(.45,2.05,-1.55),(-.22,1.85,1.2),-2,780),(_2-.08,(-.70,1.95,-1.5),(-.12,1.80,1.),4,800)],
 [(_2-.07,(.55,1.55,-1.05),(-.04,1.66,0),-6,860),(_2+1.1,(.12,1.62,-.78),(-.03,1.68,0),1,900),(_3-.2,(-.22,1.66,-.64),(-.01,1.68,0),4,930)]])
def A1(t,d,T):
    s=rio(T,PA,.03+.25*pul(T,0,3.));cs=cpos6(s);u=T>_2-.07
    ombro(s,T,sorri=.35+.45*bafo(T,(_2+.9,1.6)),ab=.55+.35*bafo(T,(_2+.75,.8)),boca=.30*bafo(T,(_2+1.0,1.3)),md=(330,420+20*math.sin(T*2.1),190) if not u else (250,790,60),mD='aberta' if not u else 'solta',cab=(0,-2,5*math.sin(T*1.2)),olha=cs if T>1.0 else VI(-.9,2.6,.5),lat=3*math.sin(T*.9),mau=.25*u)
    if T>2.36 and not u: s.d+=pombo(T,(2.0,.62,3.63),160+20*math.sin(T),0)
    s.fx+=[lambda O,Z:vapor(s,T,Z,O,'v',1.1+.6*u),lambda O,Z:queima(s,T,Z,O,.35*bafo(T,(_2+1.2,1.4)),('topo',))]
    s.dof=.05*u;s.p['flash']=.9*(1-sm(0,.16,T))**2;return s
# ---- B: o sol acende
B0=_3-.2;AC=ww('n03','acende',-.02);_tp=O0+VI(-.02,.0,.0)
_lad=un_(np.cross(SOLD,[0,1,0]))
PB=planos([[(B0,(-1.9,1.25,-1.4),(-.05,1.85,.4),6,700),(AC-1.0,(-1.55,1.0,-1.35),(-.12,2.05,.5),2,740),(AC-.52,(-1.25,.95,-1.45),(-.12,2.15,.6),-3,780)],
 [(AC-.51,(.20,1.35,-.62),(-.52,2.62,1.30),-6,800),(AC+.15,(.10,1.75,-.05),(-.50,2.60,1.22),0,900),(_4-.22,(.55,2.05,.30),(-.46,2.42,1.12),6,900)],
 [(_4-.2,(1.05,1.50,-1.25),(-.10,1.60,0),-7,800),(_4+.8,(.25,1.66,-1.20),(-.15,1.62,0),2,820),(_5-.33,(-.10,1.40,-1.45),(-.18,1.58,0),7,800)]])
def B1(t,d,T):
    s=rio(T,PB,.03+.5*pul(T,AC,4.));q=T>_4-.2;ac=sm(AC-.05,AC+.12,T);f=sm(_4-.1,_4+.7,T)
    if not q: fuma(s,T,rumo=180.,dl=(.12,.62,.80),L=1.75,aceso=ac,uma=False,torce=0. if ac>.4 else 1.,ab=.45+.6*ac,sorri=.4,m1=.36,m2=.62,olha=VI(-.5,2.6,1.2))
    else: fuma(s,T,dl=(-.85,.03,.50),L=1.72,aceso=1.,ab=1.08,medo=.75*f,boca=.3*f,olha=s_o(T),cab=(0,3,7*math.sin(T*13)*f),lat=4*math.sin(T*11)*f,treme=.8*f,sobe=.5)
    p=s.pt['v']
    def fx(O,Z):
        if T<AC+.6 and not q:   # feixe de sol concentrado na ponta
            O=lampejo(O,s.cm,p['pt'],.9*sm(AC-.6,AC,T)*(.8+.2*math.sin(T*40)),(.7,1.3,1.9),.05);O=CI.faiscas(s.cm,Z,T,AC,tuple(p['pt']),(0,.6,0),130,3.2,.9,FAR,O,3,1.4)
        if ac>.1 and T<AC+1.6: O=O+cv2.resize(CI.fogo(s.cm,Z,T,[p['pt']+VI(0,.02,0)],n=90,alt=.60*(1-.6*sm(AC+.4,AC+1.5,T)),r0=.11,C_=FAR,f=1.7*ac,chao=False),(W,H))
        if ac>.5: O=rolo(s,T,Z,O,p['pt'],1.)
        return queima(s,T,Z,vapor(s,T,Z,O,'v',1.3),f)
    s.fx.append(fx);s.p['flash']=.30*pul(T,AC,6.)+.15*(1-sm(0,.1,t));return s
def s_o(T): return VI(.35,1.45,-.3) if math.sin(T*3.1)>0 else VI(-.4,1.4,-.2)
# ---- C: a sombra que salva
C0=_5-.32;PR=ww('n06','parar',-.12);VC=fv('n06')-.75
PC=planos([[(C0,(1.15,.60,-2.0),(-.25,1.55,.2),-6,700),(C0+1.1,(.2,1.25,-1.75),(-.30,1.75,.3),0,720),(_6-.04,(-.7,2.15,-1.65),(-.20,1.35,.2),6,720)],
 [(_6-.03,(1.05,1.30,-1.25),(-.24,1.72,-.15),5,780),(PR-.05,(.10,1.52,-1.60),(-.28,1.72,-.15),-2,820)],
 [(PR-.04,(.75,.55,-1.5),(.0,.25,-.1),-9,740),(PR+.75,(.35,.38,-1.15),(0,.18,-.05),-3,760)],
 [(PR+.76,(.62,1.5,-1.35),(0,1.62,0),-5,820),(_7-.08,(.45,1.55,-1.15),(0,1.66,0),-2,860)],
 [(_7-.07,(-.42,1.50,-1.05),(-.02,1.66,0),6,900),(_8-.45,(.10,1.60,-.72),(-.01,1.67,0),-2,940)]])
def C1(t,d,T):
    pa=sm(PR-.05,PR+.15,T)*(1-sm(VC,VC+.22,T));R=np.interp(T,[C0+.15,C0+1.3,_6,PR,PR+.7,VC,VC+.4,_8],[.0,1.3,2.0,2.2,.42,.30,2.0,3.2]);s=rio(T,PC,.02+.2*pa,R=R);med=max(pa,1-sm(C0+.5,C0+1.3,T));su=bafo(T,(C0+.2,1.6),(_6+.2,1.4),(VC+.1,.8))
    p=fuma(s,T,dl=(-.60,.04,.74),L=np.interp(T,[C0,_8],[1.70,1.52]),afasta=pa*1.6,boca=max(fal(T,'v01',g=1.1),.5*pa),ab=.50+.65*med,medo=.8*med,sorri=.45*(1-med),olha=VI(0,.1,-.4) if pa>.4 else (cpos6(s) if T>_7-.1 else VI(-.8,1.6,-1.2)),sobe=.3+.4*med,cab=(0,-7*su*(1-pa),4*math.sin(T*1.1)),treme=.9*pa,mau=.35*(T>_7-.1))
    def fx(O,Z):
        O=rolo(s,T,Z,O,p['pt'],1.1*(1-.75*pa),alt=3.4,r=.13);O=vapor(s,T,Z,O,'v',.6*med+.15)
        O=queima(s,T,Z,O,.8*pa,('peE','peD','joD'));return fumaca(O,s.cm,Z,T,p['boca']+p['frente']*.05,30,.35,.05,(.72,.78,.74),1.0*bafo(T,(_6+1.5,1.0),(fv('v01')-.1,.8)),tuple(p['frente']*.6),1.2)
    s.fx.append(fx);s.dof=.045*(T>_7-.1);s.p['flash']=.12*(1-sm(0,.1,t));return s
# ---- D: cresce e pega o Rio inteiro
D0=_8-.44;DV=ww('n08','rio',-.1);PO=_10-.18;MT_=VI(12.,SEA+.40,float(orla(12.))-10.5)
PD=planos([[(D0,(-.25,1.45,-1.35),(-.05,1.75,0),4,780),(D0+.75,(-1.2,2.9,-5.),(0,2.6,4.),-6,660),(_8+1.2,(1.6,8.5,-13.),(0,6.,20.),-3,600),(_9-.06,(4.,17.,-24.),(0,11.,50.),6,600)],
 [(_9-.05,(2.15,.42,-2.75),(1.42,.42,-1.5),-7,900),(DV-.02,(1.55,.50,-2.50),(1.42,.44,-1.5),3,960)],
 [(DV,tuple(MT_+VI(-1.4,.9,-1.9)),tuple(MT_+VI(-.12,1.35,0)),-6,760),(PO-.02,tuple(MT_+VI(.55,1.5,-1.45)),tuple(MT_+VI(.02,1.48,0)),4,800)],
 [(PO,(-1.45,.20,-2.55),(-.72,.36,-1.75),7,880),(PO+1.1,(-.30,.26,-2.62),(-.22,.38,-1.75),0,880),(_11-.42,(.72,.42,-2.50),(.32,.40,-1.74),-6,860)]])
def D1(t,d,T):
    R=np.interp(T,[D0,D0+.8,_8+1.2,_9,PO,_11],[3.2,12.,55.,150.,300.,460.]);e=.35*sm(D0+1,PO+1,T);s=rio(T,PD,.02,R=R,esc=e*.9,q=1-e);bei=DV<=T<PO;s.l[1]=(s.l[1][0],tuple(SB(s.l[1][1])*1.25),.25,1)
    L_=np.interp(T,[D0,_11],[1.5,1.05]);p=None
    if not bei:
        sent=T>=PO;p=fuma(s,T,o=O0 if not sent else VI(-.95,1.72,.75),rumo=0 if not sent else -8,dl=(-.55,.10,.80) if not sent else (.55,.05,.80),L=L_,ab=.46,sorri=.45,olha=VI(0,6,8) if not sent and T<D0+.7 else None,cab=(0,-6,6*math.sin(T*1.1)),lat=4*math.sin(T*.8))
        s.d+=cao(T,(1.5,0,-1.35),12)
    if bei:   # o vendedor de mate, na brisa
        fs=T*3.1;o=MT_+VI(-.25+.30*(T-DV),1.72,0);s.g3('vampiro',tuple(o),T,-22,.25,ch='h',modo='anda',fase=fs,passo=.13,queim=3,ab=.42,sorri=.8,boca=.12+.1*math.sin(T*2),me=(-330,690,60),md=(330,690,60),mE='segura',mD='segura',cab=(0,-6,9*math.sin(T*1.6)),lat=5*math.sin(T*1.6),olha=None);q=s.pt['h']
        for m_,g in(('mE',0),('mD',180)): s.d+=galao(q[m_]-VI(0,.60,0),g+10*math.sin(T*3));s.d.append(tubo3([q[m_]-VI(0,.10,0),q[m_]-VI(.10,.02,0),q[m_]+VI(0,.01,0),q[m_]-VI(-.10,.02,0),q[m_]-VI(0,.10,0)],.010,GRD,7))
        for k_,(x,z) in enumerate(((-3.2,2.6),(2.8,3.4),(.2,5.),(4.6,1.6))):
            if '_sp' not in globals(): globals()['_sp']=1
        def fx(O,Z): return fumaca(O,s.cm,Z,T,[MT_+VI(x,.2,z) for x,z in((-4,3),(-1.5,4),(1.5,3.5),(4,4),(0,6))],40,1.4,.9,(.74,.82,.76),.75,(.5,0,-.4),4.)
        s.fx.append(fx)
    else:
        s.fx.append(lambda O,Z:rolo(s,T,Z,O,p['pt'],1.3,alt=5. if T<_9 else 3.,r=.22 if T<_9 else .12))
        if T>=_9-.05: s.fx.append(lambda O,Z:fumaca(O,s.cm,Z,T,[VI(x,.05,z) for x,z in((-3,1.5),(-1,2),(1,1.8),(3,1.),(2.6,-.2),(-2.5,-.4))],36,.7,.42,(.74,.82,.76),.60,(.3,0,-.3),4.))
    if T>=PO:
        u=T-PO;x=-.95+.62*u;pa=u>1.55;s.d+=pombo(T,(min(x,-.95+.62*1.55),0,-1.75),18*math.sin(T*.9)*.3,(min(u,1.55))*11.,1.25,.42 if not pa else .30+.6*sm(1.6,1.75,u)*(1-sm(1.95,2.1,u)),.5*bafo(u,(1.75,.9)),rol=3*math.sin(T*2.2),vira=25*sm(1.55,1.8,u))
        s.dof=.10;s.foco=None
    s.p['flash']=.10*(1-sm(0,.1,t));return s
# ---- E: pesa e chove
E0=_11-.4;CH_=ww('n10','chove',-.05);E2=_12-.12;E3=ww('n11','você',-.12);E4=_13-.22
PE=planos([[(E0,(-1.0,.85,-1.7),(-.15,2.2,1.2),6,680),(CH_-.1,(.30,1.0,-1.8),(-.1,2.5,1.8),-3,680),(E2-.02,(.8,1.5,-2.0),(-.1,1.85,.6),-6,700)],
 [(E2,(-2.6,3.1,-4.0),(0,1.55,.6),-9,660),(E2+1.,(.2,1.9,-3.1),(0,1.55,.5),0,680),(E3-.02,(2.0,1.2,-2.7),(0,1.65,.4),7,700)],
 [(E3,(.9,.40,-2.4),(0,1.85,.1),-7,720),(E4-.02,(-.7,.62,-1.9),(0,1.80,.1),5,740)],
 [(E4,(-.40,1.60,-1.15),(0,1.66,0),5,880),(_14-1.5,(.18,1.62,-.78),(0,1.67,0),-3,920)]])
_viz=((3,VI(-1.75,1.72,.75),0.),(4,VI(1.55,1.72,.60),1.4),(5,VI(.85,1.72,1.75),2.6))
def festa(s,T,quem=(0,1,2),**kw):
    for i in quem:
        q,o,f=_viz[i];w=T*7.2+f;pu=abs(math.sin(w*.5+f));k=dict(modo='pe',me=(-300-60*math.sin(w),-250+130*math.sin(w+1),90),md=(300+60*math.sin(w*1.0+1),-250+130*math.sin(w+2.4),90),mE='aberta',mD='aberta',boca=.45+.35*math.sin(T*5+f),sorri=.85,ab=.72,lat=10*math.sin(w*.5),cab=(18*math.sin(w*.5),-12,8*math.sin(w*.5+1)),tor=14*math.sin(w*.5+.5),pes=None);k.update(kw);s.g3('vampiro',tuple(o+VI(.10*math.sin(w*.5),.13*pu,0)),T+f,14*math.sin(w*.25),.4,ch=f'h{i}',queim=q,**k)
def E1(t,d,T):
    e=.32+.68*sm(E0-.1,CH_-.15,T);rn=.8*max(pul(T,CH_-.42,7.),pul(T,CH_-.22,6.),.7*pul(T,E3+.2,7.));ch=sm(CH_-.05,CH_+.5,T);s=rio(T,PE,.03+.35*pul(T,CH_-.42,4.),R=600.,esc=e,raio=rn,chuva=ch,q=0,seco=('m' if T>CH_+.35 else True));ale=T>CH_
    L=np.interp(T,[E0,_14],[1.02,.90]);kv=dict(ab=.55+.45*bafo(T,(CH_-.4,.9)),olha=VI(0,5,2.) if T<E2 else (cpos6(s) if T>E3 else None),sorri=.3+.55*ale)
    if T<E2: p=fuma(s,T,L=L,dl=(-.55,.22,.75),cab=(0,-10,3*math.sin(T)),**kv)
    elif T<E3: w=T*7.2;p=ombro(s,T+0,o=O0+VI(.06*math.sin(w*.5),.08*abs(math.sin(w*.5)),0),L=L,aceso=1.,torce=0.,md=(330,-230+110*math.sin(w),90),mD='aberta',boca=.4,lat=8*math.sin(w*.5),**kv)
    else: p=ombro(s,T,L=L,aceso=1.,torce=0.,md=tuple(mx((330,-260,120),(380,330,260),sm(E4,E4+.25,T))),mD='aberta' if T>E4 else 'punho',boca=fal(T,'v02',g=1.25),mau=.2,lat=3*math.sin(T*2),**kv)
    if T>=E2: festa(s,T,(0,1,2) if T<E4 else (0,1))
    def fx(O,Z):
        O=rolo(s,T,Z,O,p['pt'],.9,alt=1.8,r=.09,luz=.55)
        if ch>.3: O=salta(O,Z,s,T,ch);O=fumaca(O,s.cm,Z,T,[VI(x,.03,z) for x,z in((-3,.5),(-1.,1.5),(1.2,1.),(3,0),(0,-1.5))],30,.6,.40,(.42,.40,.38),.55,(.3,0,0),3.)
        return O
    s.fx.append(fx);s.dof=.06*(T>E4);s.p['flash']=.35*pul(T,CH_-.42,9.);return s
# ---- F: a gota
F0=_14-1.5;PG=F0+1.02;F2=fv('n12')+.10;F3=_15-.22;G0=_16-.75
PF=planos([[(F0,(-1.30,2.95,-1.45),(-.56,2.75,-.73),-9,800),(F0+.55,(-1.15,2.12,-1.42),(-.56,2.15,-.73),-3,860),(PG,(-1.00,1.92,-1.22),(-.55,1.80,-.73),2,980),(_14-.05,(-.80,2.02,-1.22),(-.52,1.85,-.72),4,960)],
 [(_14-.04,(.62,1.48,-1.35),(-.10,1.63,-.1),-6,800),(_14+1.2,(.15,1.55,-1.20),(-.10,1.65,-.1),0,840),(F2-.02,(-.25,1.62,-1.05),(-.08,1.66,-.05),3,860)],
 [(F2,(-.5,1.9,-3.0),(.15,2.5,3.),5,660),(F2+.8,(1.0,1.9,-2.5),(.35,.75,.8),-3,680),(F3-.02,(1.35,.75,-1.9),(.25,.2,.0),-7,720)],
 [(F3,(-.34,1.60,-1.02),(0,1.66,0),4,880),(fv('v03')+.05,(.05,1.63,-.80),(0,1.67,0),-1,920)],
 [(fv('v03')+.06,(.85,.32,-1.05),(.05,.10,-.05),-8,780),(G0,(.45,.25,-.80),(.05,.10,-.05),-3,820)]])
NN=VI(-1.,-.45)   # lado que ainda tem sombra
def F1(t,d,T):
    ab_=sm(F2-.1,F2+.7,T);c0=np.interp(T,[F2-.1,F2+.6,F3,fv('v03'),G0-.05,G0+.1],[-9.,-4.3,-1.0,-.42,.05,.3]) if T>F2-.001 else 0;s=rio(T,PF,.02,R=600.,esc=1-.35*ab_,n=NN if T>F2-.001 else None,c0=c0,chuva=1-sm(F2-.5,F2+.3,T),q=0,seco='m');ap=T>PG;L=.88
    s.ex=1.0
    if T<F3: p=fuma(s,T,L=L,dl=(-.70,.05,.72),aceso=0. if ap else 1.,m1=.36,ab=.55 if T<PG+.2 else 1.05,sorri=.6*(T<PG),medo=.6*(T>PG+.15),olha=VI(-.7,1.7,-.8) if T<F2 else VI(1.5,.2,.9),boca=.25*(T>F2),sobe=.4,cab=(0,0,3*math.sin(T)))
    else: p=ombro(s,T,L=L,aceso=0.,torce=0.,md=(290,330,330),mD='aberta',ab=1.05,medo=.7,sorri=.3*(T<_15+.8),boca=fal(T,'v03',g=1.2),olha=cpos6(s) if T<fv('v03')+.0 else VI(0,0,-.2),sobe=.7)
    if T>F2: festa(s,T,(0,2),me=(-260,700,60),md=(260,700,60),mE='solta',mD='solta',boca=.25,sorri=0.,medo=.5,ab=1.05,cab=(0,0,0),lat=0,tor=0,olha=VI(.4,.6,.0))
    def fx(O,Z):
        e=p['pt'];lz=.65
        if not ap: O=rolo(s,T,Z,O,e,.9,alt=1.2,r=.06,luz=lz)
        if F0+.15<T<PG:   # a gota, em câmera lenta
            u=(T-F0-.15)/(PG-F0-.15);q=e+VI(0,.05+1.35*(1-u**1.7),0);x,y,z_=pj1(s.cm,q);O=CI.gota(O,x,y,s.cm.f*.026/z_,T,1.)
        if T>PG: w=T-PG;O=fumaca(O,s.cm,Z,T,[e,e+VI(0,.03,0)],54,.9,.075,(.78,.78,.80),2.0*math.exp(-w*.8)+.12,(0,0,.1),1.1);O=CI.faiscas(s.cm,Z,T,PG,tuple(e),(0,.8,0),16,.9,.4,AGC*.35,O,4,1.)
        if T>F2:
            O=volu(O,Z,s,T,c0)
            if T>fv('v03')+.0: O=queima(s,T,Z,O,1.3*sm(G0-.45,G0-.1,T),('peD','peE','joD'))
        return O if T>F2 else salta(O,Z,s,T,.8)
    s.fx.append(fx);s.dof=.09*(T<_14) + .05*(F3<T<fv('v03'));s.p['flash']=.95*sm(G0-.14,G0,T)**2;s.p['quente']=.05*ab_;return s
def volu(O,Z,s,T,c0):
    """poeira brilhando na beirada do sol"""
    n=np.array(NN)/np.linalg.norm(NN);t_=np.array([-n[1],n[0]]);P=[]
    for i in range(110): a=_pt[i];q=n*(c0-2.2*a[0])+t_*(-4+8*a[1]);y=(a[2]*2.6+T*.12*(.5+a[3]))%2.6;P.append((q[0]+SOLD[0]/SOLD[1]*y,y,q[1]+SOLD[2]/SOLD[1]*y))
    return O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),.004+.006*_pt[:110,3],np.tile(SB([.9,1.4,1.7]),(110,1)),.28*(.5+.5*np.sin(T*2+_pt[:110,0]*30)),None),(W,H))
# ---- G: a resposta
OL=fv('n13')+.30;ES=OL+1.15;NE=OL+.95;PG_=_17+.15;PZ=VI(.02,0,-.05)
FIM=round(fv('n14')+.12,3)
PH=planos([[(G0,(.7,2.0,-1.7),(-.05,.2,0),-11,720),(G0+1.1,(.85,.70,-1.20),(-.05,.20,0),-4,780),(OL-.1,(-.05,.36,-1.02),(.0,.19,0),2,840)],
 [(OL-.09,(-.22,.26,-.92),(.03,.18,0),3,900),(ES+.05,(.12,.27,-.80),(.03,.17,0),-2,920)],
 [(ES+.06,(-1.15,.32,-1.45),(.35,.80,.1),7,700),(_17-.35,(-.65,.6,-1.55),(.40,1.0,.2),2,700)],
 [(_17-.34,(.95,1.0,-2.3),(.42,1.55,.2),4,720),(_17+1.0,(.1,1.5,-1.7),(.30,1.75,.2),-3,760),(FIM+.03,(-.42,2.25,-.95),(.06,2.12,.35),-12,700)]])
def G1(t,d,T):
    se=T>OL+0;s=rio(T,PH,.02+.12*pul(T,ES,5.),R=0.,q=1.,seco=False);ab_=sm(OL,OL+.22,T)*(1-.94*bafo(T,(OL+.42,.24)))*(1-bafo(T,(ES-.16,.45)));aj=sm(ES-.5,ES-.1,T)*(1-sm(ES,ES+.1,T));ch=VI(.62,0,.25);vz=VI(.78,1.72,.45)
    s.d+=[(roda(v,0,1.,PZ+VI(0,0,0)),m) for v,m in cinzas(T,ab_*(1+.0*aj),aj-.6*pul(T,ES,8.),1.,(.75*sm(NE+.3,NE+.6,T),.5*sm(NE+.4,NE+.8,T)) if T>ES else (.8*math.sin(max(0,T-OL-.6)*7)*(T<ES-.4),0),boca=bafo(T,(ES-.35,.55)))]
    s.d+=chinelo_(PZ+VI(-.20,.0,-.36),8)+chinelo_(PZ+VI(.17,.015,-.40),-24,rol=0)
    pega=sm(ES+.55,_17-.42,T);an_=sm(NE-.1,ES+.45,T)   # o vizinho entra
    if T>ES+.05:
        o=VI(2.7,1.72,.55)*(1-an_)+VI(.50,1.72,.28)*an_;anda_=an_<.985
        if T<_17-.34: ag=bafo(T,(ES+.50,_17-.34-ES-.5+.6)) if not anda_ else 0;s.g3('vampiro',tuple(o-VI(0,.0,0)),T,75 if anda_ else 25,.3,ch='h',queim=4,modo='anda' if anda_ else 'pe',fase=T*9,ab=.95,olha=PZ+VI(0,.2,0),boca=.25,sobe=.6,me=tuple(mx((-160,820,360),(-330,300,400),sm(.42,.85,pega))) if not anda_ else None,md=(250,760,60) if not anda_ else None,incl=28*ag*(1-sm(.42,.85,pega)),mE='segura' if not anda_ else 'solta',sorri=.2,q0=(0,-.0,0))
        else: ombro(s,T,o=VI(.42,1.72,.22),rumo=0,L=.95+.80*sm(_17+.0,_17+.9,T)*0,aceso=0.,torce=0.,ch='h',queim=4,ab=.60+.3*(T<_17+.5),sorri=.75*sm(_17+.2,_17+.6,T),olha=cpos6(s) if T>_17+.4 else VI(-.2,2.1,.3),md=(330,420,190),mD='aberta',sobe=.6*(T<_17+.8))
    if T<_17-.34:   # o baseado caído
        if T<ES+.05 or pega<.45: M_,e=bomba((-.62,.075,-.30),(.80,.0,.45) if 0 else (.9,-.005,.62),.88,0.,0.,T)
        else: e0=s.pt['h']['mE'];dv=un_(VI(-.75*(1-sm(.42,.8,pega))-.18,.25+.9*sm(.42,.8,pega),-.12));M_,e=bomba(e0-dv*.18+VI(0,.0,-.03),dv,.88,0.,0.,T)
        M_=[(v,m) for v,m in M_];s.d+=[(v+SB([-.10,0,.42,0,0,0,0,0]) if pega<.45 or T<ES+.05 else v,m) for v,m in M_]
    def fx(O,Z):
        w=T-G0;O=fumaca(O,s.cm,Z,T,[PZ+VI(x,.18,z) for x,z in((0,0),(-.1,.05),(.1,-.05))],34,.9,.07,(.30,.31,.33),1.2*math.exp(-w*.55)+.25,(0,0,.1),1.5);O=poeira(s,T,tuple(PZ+VI(0,.1,0)),G0,1.1,(.42,.44,.46),1.5,1.)(O,Z,T,t)
        O=poeira(s,T,tuple(PZ+VI(0,.10,-.12)),ES,1.5,(.50,.52,.55),1.1,.62)(O,Z,T,t);k=[VI(PZ[0]+(a[0]-.5)*1.2+.2*math.sin(T+a[1]*9),1.6*((a[2]-T*.16*(.4+a[3]))%1),PZ[2]+(a[1]-.5)*1.2) for a in _pt[:60]]
        return O+cv2.resize(CI.bolas(s.cm,Z,np.array(k),np.full(60,.004),np.tile(SB([.5,.55,.6]),(60,1)),np.full(60,.35*math.exp(-w*.35)),None),(W,H))
    s.fx.append(fx);s.dof=.06*(T<ES);s.p['flash']=.98*(1-sm(0,.40,t))**2+.0;return s
CENAS=[(0,A1),(B0,B1),(C0,C1),(D0,D1),(E0,E1),(F0,F1),(G0,G1)]
CENAS=[(round(math.ceil(a*FPS-1e-6)/FPS,5),f_) for a,f_ in CENAS];CORTES[:]=sorted(set(round(c,5) for c in CORTES))
C3.pronto()
