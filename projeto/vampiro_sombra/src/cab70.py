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
def av(T,P,trem=0.,q=.35,mao=1.,forno=0.,canto=0.,R=0.,n=None,c0=0.,mar=True):
    """a avenida ao meio-dia com tudo ligado; devolve a cena"""
    s=S_(T,cam6(T,P,trem,mao),'rua',tuple(SOLD),0);s.si=0.;s.disco=0.;s.seco=1.;s.est=0;s.via=0;sky=ceu61(0.);s.p['ceuf']=sky;s.p['env']=lambda T_:np.where(_ED[...,1:2]>-.02,sky(_ED,T_),SB([.42,.50,.56]))*1.;s.esc=0.
    s.l=[(tuple(SOLD),(6.6,5.7,4.3),.010,1),(nor3((.42,.50,-.76)),(.95,.94,.92),.25,1),(nor3((-.80,.35,-.35)),(.32,.42,.58),.35,1)]
    if forno: s.l+=[((0,2.75,16.1),(4.6*forno,3.3*forno,1.9*forno),.25,0)]
    s.am=(.125,.135,.155);s.fill=(.35,.36,.38);s.ex=.70;s.fog=.0;s.p['quente']=.05
    if mar: s.d+=mar7(T)
    if canto>.02:
        for g_,dr in((T*1.1,(-.8,.35,-.5)),(T*1.1+.5,(.8,.25,-.45))): s.l.append((nor3(dr),tuple(5.5*canto*np.clip(np.abs((g_+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)),.2,1))
    def an(O,Z,T_,t_):
        O=neblina(O,Z,0.,.45);O=calor(O,Z,T,q) if q else O
        for f_ in s.fx: O=f_(O,Z)
        return O
    s.fx=[];s.p['antes']=an;s.p['semchao']=1;return s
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
VV=v0;SBR=lambda k,T:sm(v0(k)-.05,v0(k)+.10,T)*(1-sm(fv(k)-.05,fv(k)+.12,T))
def ginga(T,k):
    """quando ele canta: balança e as luzes coloridas acendem"""
    a=SBR(k,T);w=T*2*np.pi*104/60;return a,dict(lat=9*a*math.sin(w*.5),cab=(8*a*math.sin(w*.5+.6),-5*a,10*a*math.sin(w*.5)),tor=8*a*math.sin(w*.5))
def salpica(O,s,Z,T,T0,p,f=1.,n=120): return CI.faiscas(s.cm,Z,T,T0,p,(0,1.,0),n,3.4*f,1.0,SB([[1.5,1.35,1.1],[1.1,.95,.7],[.6,.45,.28],[.3,.2,.1]])*.55,O,5,1.1)
