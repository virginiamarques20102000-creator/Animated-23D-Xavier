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

_ST=(lambda r:r)(np.random.default_rng(9).random((512,1024)));LUA_D=un_((-.42,.50,.76));LUA_L=un_((-.45,.70,-.55))
def ceu8(d,T):
    """noite do Rio: azul fundo, estrelas, lua, clarão da cidade no horizonte e nuvem fina"""
    y=d[...,1:2];C_=SB([.105,.042,.022])*np.clip(1.-y*.7,.35,1)+SB([.13,.085,.10])*np.exp(-np.maximum(y,0)*7.)+SB([.05,.07,.12])*np.exp(-np.maximum(y,0)*16.)
    u=(np.arctan2(d[...,0],d[...,2])/(2*np.pi)*4096)%4096;v=np.clip(np.arccos(np.clip(d[...,1],-1,1))/np.pi*2048,0,2047);iu,iv=u.astype(int)//4%1024,(v.astype(int)//4)%512;s=_ST[iv,iu];fu,fv=(u/4)%1-.5,(v/4)%1-.5;e=(s>.9965)*np.exp(-(fu**2+fv**2)*22)*(.6+.4*np.sin(T*3+s*9000))*np.clip(d[...,1]*6,0,1);C_=C_+(e*2.2)[...,None]*SB([1.1,1.,.9])
    q=1/np.maximum(np.abs(d[...,1])+.10,.06);a,b=d[...,0]*q*130+T*4,d[...,2]*q*130;n=.65*_am(a,b,1.)+.35*_am(a+300,b+90,2.6);n=np.clip((n-.52)/.30,0,1)[...,None]*np.clip(y*5,0,1);C_=C_*(1-.35*n)+n*SB([.115,.080,.075])
    mu=np.clip(d@SB(LUA_D),0,1);m=np.clip((mu-.99915)*9000,0,1);C_=C_+(m*2.6+mu**900*.55+mu**60*.10)[...,None]*SB([1.,.93,.82]);return C_.astype(np.float32)
def neb8(O,Z,k=1.):
    z=np.minimum(Z,9e5)*.001;a=((1-np.exp(-np.maximum(z-22,0)/520*k))*(Z<9e5)*.72)[...,None].astype(np.float32);return O*(1-a)+a*SB([.105,.060,.050])
def vl(T,P,trem=0.,mao=1.,canto=0.,barato=0.,ouro=0.):
    """a rua e a laje à noite; barato = laje chapada; ouro = luz de campeão no portão"""
    s=S_(T,cam6(T,P,trem,mao),'vila',tuple(LUA_L),0);s.si=0.;s.disco=0.;s.seco=1.;s.est=0;s.via=0;s.p['ceuf']=ceu8;s.p['env']=lambda T_:np.where(_ED[...,1:2]>-.02,ceu8(_ED,T_)*2.2+.02,SB([.05,.045,.05]))*1.;s.esc=0.
    f=1+.05*math.sin(T*13)+.03*math.sin(T*31);b=barato;h=lambda q:np.clip(np.abs((T*.45+q+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)
    s.l=[(tuple(LUA_L),(.75,1.05,1.85),.02,1),((3.9,6.7,6.8),(34.,21.5,11.),.12,0),((0,2.55+.0*b,16.1),tuple(np.array((5.2,3.3,1.6))*(1+2.4*ouro)),.10,0),((3.4,LY+2.55,17.9),tuple(np.array((7.2,4.7,2.5))*(1-.6*b)+7*b*h(0)),.25,0),((GRX,LY+1.15,GRZ-.6),(2.7*f,.95*f,.20*f),.12,0),((6.6,LY+2.6,20.6),tuple(np.array((6.2,4.,2.1))*(1-.6*b)+7*b*h(.45)),.25,0)]
    _c=cpos6(s)
    if _c[2]<9.5 and _c[1]<3.2: s.l.append(((1.1,3.0,6.3),(5.2,3.9,2.9),.25,0))
    if canto>.02:
        for g_,dr in((T*1.1,(-.8,.35,-.5)),(T*1.1+.5,(.8,.25,-.45))): s.l.append((nor3(dr),tuple(2.6*canto*np.clip(np.abs((g_+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)),.2,1))
    s.am=(.050,.060,.095);s.fill=(.20,.21,.26);s.ex=1.05;s.fog=.0;s.p['quente']=.02
    def an(O,Z,T_,t_):
        O=neb8(O,Z)
        for f_ in s.fx: O=f_(O,Z)
        return O
    s.fx=[];s.p['antes']=an;s.p['semchao']=1;return s

# ================= SEM SER CONVIDADO
for _i,(_c,_h) in enumerate((((.90,.89,.85),(.95,.94,.90)),((.05,.22,.62),(.86,.70,.34)),((.55,.09,.30),(.10,.10,.12)),((.10,.42,.16),(.92,.92,.88)),((.80,.62,.06),(.62,.05,.05)))):
    G3.MH.append(dict(G3.MH[_i%3],roupa=mat(f'rb8{_i}',None,G3.G+'solto_n.png',G3.G+'solto_o.png',c=_c,ru=1.,tipo=11)));G3.CHAP.append(mat(f'chb8{_i}',c=_h,ru=.8,tipo=11))
G3.MT['moca'].update(roupa=mat('rm8',None,G3.G+'vestido_n.png',G3.G+'vestido_o.png',c=(.92,.42,.05),ru=1.,tipo=11),cabelo=mat('cm8',G3.G+'cab_md.a.png',G3.G+'cab_md_n.png',G3.G+'cab_md_o.png',c=(.13,.32,.55),ru=1.,tipo=12))
YP=lambda z:.15*(1-float(sm(5.30,5.55,z)))+.15*float(sm(12.9,13.15,z))
em=lambda x,z,dy=0.:(x,1.72+YP(z)+dy,z)
nl=lambda x,z,dy=0.:(x,1.72+LY+dy,z)
_sofa=[(v,m) for v,m in obj('Sofa_01',(0,0,0),so=True)];_lixo=[(v,m) for v,m in obj('trashbag',(0,0,0),so=True)]
def fum(s,T,Z,O,p,n=30,alt=.7,r=.05,cor=(.86,.86,.88),f=1.,vel=(0,0,.05),dur=1.2,sd=0): return O if f<.03 else fumaca(O,s.cm,Z,T,p,n,alt,r,cor,f,vel,dur,sd)
def grande(s,T,x,z,rumo=0.,ch='g',k=1.30,y=LY,**kw):
    """o churrasqueiro enorme"""
    y0=y;cam=cpos6(s);D,pt=G3.ator('vampiro',(x,1.72,z),T,rumo,cam=tuple(cam),**dict(dict(queim=6),**kw));b=VI(x,0,z)
    def g(p):
        d=np.asarray(p,float)-b;yy=d[...,1:2];w=k*(1+.36*np.exp(-((yy-1.08)/.27)**2)+.12*np.exp(-((yy-1.42)/.16)**2));return np.concatenate([d[...,:1]*w,yy*k,d[...,2:3]*w],-1)+b+VI(0,y0,0)
    for v,m in D: v=v.copy();v[...,:3]=g(v[...,:3]);s.d.append((v,m))
    s.pt[ch]={a:(g(q) if a not in('frente','lado') else q) for a,q in pt.items()};return s.pt[ch]
def barreira(O,s,Z,T,T0,p,f=1.,R=2.4,dur=1.1,eixo='z'):
    """a parede invisível acende em ondas quando ele bate"""
    u=T-T0
    if u<0 or u>dur: return O
    P=[];I=[];C_=[]
    for k in range(5):
        r=R*(1-math.exp(-(u*2.6)))*(1-.17*k)+.05
        if r<.06: continue
        n=int(26+46*r);a=np.arange(n)/n*2*np.pi+k*.3;q=r*(1+.025*np.sin(a*6+T*8));X=np.stack([p[0]+q*np.cos(a),p[1]+q*np.sin(a),np.full(n,p[2])],1);ok=X[:,1]>.03;P.append(X[ok]);I.append(np.full(ok.sum(),1.25*f*(1-u/dur)**1.3*(1-.13*k)));C_.append(np.tile(SB([[2.4,1.5,.35],[2.1,.7,1.3],[1.2,2.0,.7]])[k%3],(ok.sum(),1)))
    g=np.arange(-6,7)*.34;X,Y=np.meshgrid(g,g);X=X+(np.arange(13)%2)[:,None]*.17;d=np.hypot(X,Y);w=np.exp(-((d-R*(1-math.exp(-u*2.6)))/.38)**2);ok=(w>.05)&(p[1]+Y>.05);P.append(np.stack([p[0]+X[ok],p[1]+Y[ok],0*X[ok]+p[2]],1));I.append(1.5*f*w[ok]*(1-u/dur));C_.append(np.tile(SB([2.2,1.6,.9]),(ok.sum(),1)))
    P=np.concatenate(P);I=np.concatenate(I);C_=np.concatenate(C_);O=lampejo(O,s.cm,np.array(p,float)-VI(0,0,.1),.34*f*math.exp(-u*11),(2.2,1.5,.9),.14);return O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(len(P),.017),C_,I,None),(W,H))
def vapor8(s,T,Z,O,q='v',f=1.): p=s.pt[q];return fum(s,T,Z,O,[p['topo'],p['omE'],p['omD']],30,.7,.06,(.75,.76,.82),f)
def brasa(s,T,Z,O,f=1.):
    O=fum(s,T,Z,O,[VI(GRX+a,LY+1.1,GRZ+.05) for a in(-.3,0,.3)],46,1.5,.10,(.60,.56,.54),1.5*f,(.1,0,.0),1.8);p=[];I=[]
    for i in range(16): u=(T*(.5+.4*_pt[i,0])+_pt[i,1])%1;p.append(VI(GRX-.45+.9*_pt[i,2]+.12*math.sin(T*3+i),LY+.9+1.5*u,GRZ-.1));I.append(1.8*(1-u)*f)
    return O+cv2.resize(CI.bolas(s.cm,Z,np.array(p),np.full(16,.007),np.tile(SB([.15,.7,2.4]),(16,1)),np.array(I),None),(W,H))
GEN=[('vampiro',5,(3.0,19.9),25),('cacadora',0,(2.4,18.0),20),('vampiro',8,(5.9,17.2),-40),('vampiro',9,(4.4,20.4),160),('vampiro',7,(6.4,19.6),-100)]
def festa8(s,T,quem=(0,1,2,3),br=0.,**kw):
    """convidados dançando; br = quão chapados"""
    for i in quem:
        q,c,(x,z),rm=GEN[i];v=(1-.62*br);w=T*2*np.pi*1.73*v*.5+i*1.7;ps=dict(modo='pe',me=(-280-50*math.sin(w),160+190*math.sin(w+1),150),md=(280+50*math.sin(w+.8),160+190*math.sin(w+2.6),150),mE='solta',mD='solta',sorri=.75,boca=.15+.2*abs(math.sin(w*.5)),ab=.85-.45*br,lat=(8+7*br)*math.sin(w),tor=12*math.sin(w+.4),cab=(12*math.sin(w*.5),-4-8*br,(7+8*br)*math.sin(w+.3)),q0=(.04*math.sin(w),-.025-.025*math.cos(2*w),0));ps.update(kw);s.g3(q,nl(x,z,0 if q=='vampiro' else -.10),T,rm+14*math.sin(w*.35)*(1+br),.35,ch=f'f{i}',**(dict(ps,queim=c) if c else ps))
def dono(s,T,o,rumo=0.,**kw): return s.g3('vampiro',o,T,rumo,.2,ch='d',queim=7,**dict(dict(sorri=.8,ab=.85),**kw))
def laje8(s,T,br=0.,quem=(0,1,2,3),churr=True,gel=True,som=True,sofa=True,der=0.):
    if gel: s.d+=geladeira((6.0,LY,23.5))
    if som: s.d+=som_((2.4,LY,23.5),0,der,abs(math.sin(T*2*np.pi*1.73*.5)),T)
    if sofa: s.d+=[(roda(v,0,1.,(4.1,LY,22.6)),m) for v,m in _sofa]
    if churr: grande(s,T,GRX-.05,GRZ-1.25,180,me=(-120,420+60*math.sin(T*5),420),md=(200,460,380),mE='segura',mD='segura',ab=.7,sorri=.4)
    if quem: festa8(s,T,quem,br)
def neblina_verde(s,T,Z,O,f=1.):
    return O if f<.03 else fum(s,T,Z,O,[VI(CX0+1+1.15*i,LY+.5+.4*(i%3),15.8+2.3*((i*5)%4)) for i in range(9)],90,1.6,.55,(.36,.62,.42),1.5*f,(.5,0,.1),3.2,5)
def voa_lixo(s,T,T0,p=LIX,n=7,f=1.):
    u=T-T0
    if u<0: return
    for i in range(n):
        a=i*2.4;v=f*(1.2+1.3*_pt[i,0]);h=f*(3.0+1.8*_pt[i,1]);y=.35+h*u-4.9*u*u;k=min(u,(h+math.sqrt(h*h+4.9*.8))/9.8)
        s.d+=[(roda(m_,u*200+i*50 if k==u else i*70+k*200,.95,(p[0]+v*math.cos(a)*k,max(.15,y),p[1]+.6+abs(v*math.sin(a))*k*.7),_pt[i,2]*200*k),q) for m_,q in _lixo]
def baque_(s,T,Z,O,T0,p=LIX): 
    O=CI.faiscas(s.cm,Z,T,T0,(p[0],.5,p[1]),(0,.9,.3),150,4.6,1.0,SB([[.55,.5,.45],[.35,.30,.28],[.2,.2,.18],[.1,.1,.1]])*.6,O,5,1.8);return fum(s,T,Z,O,[VI(p[0]+.8*math.cos(a),.3,p[1]+.5*math.sin(a)) for a in np.arange(7)*.9],60,1.2,.20,(.46,.44,.44),2.6*pul(T,T0,1.6),(0,.1,.2),1.4)
def tonto(O,s,Z,T,p,f=1.):
    """estrelinhas girando na cabeça"""
    P=[np.array(p,float)+VI(.23*math.cos(T*5+k*1.047),.16+.03*math.sin(T*7+k),.23*math.sin(T*5+k*1.047)) for k in range(6)];return O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),np.full(6,.014),np.tile(SB([.4,1.6,2.2]),(6,1)),np.full(6,1.7*f),None),(W,H))
no_lixo=lambda dy=0.:(LIX[0],1.72-.46+dy,LIX[1]+.12)
def saco(s): s.d+=[(roda(m_,a,e,(LIX[0]+x,.12,LIX[1]+z)),q) for a,e,x,z in((25,1.25,-.16,.50),(110,1.15,.24,.56)) for m_,q in _lixo]

brilho8=None
def brilho8(O,s,Z,T,p,f=1.,R=.9):
    P=[];I=[]
    for i in range(26): a=i*2.4+T*.6;u=(T*.45+_pt[i,0])%1;P.append(np.array(p,float)+[R*math.cos(a)*(.4+.6*_pt[i,1]),-.6+1.4*u,R*math.sin(a)*.5]);I.append(1.5*f*math.sin(u*math.pi)*(.5+.5*math.sin(T*9+i*2)))
    return O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),np.full(26,.009),np.tile(SB([.5,1.3,1.9]),(26,1)),np.array(I),None),(W,H))

_VIA=cv2.imread(B+'k31/terra/night-sky.png').astype(np.float32)/255
def ceuE(d,T):
    """espaço: via láctea, estrelas nítidas e nebulosa colorida"""
    h,w=_VIA.shape[:2];u=((np.arctan2(d[...,0],d[...,2])/(2*np.pi)+.12)%1*(w-1)).astype(np.float32);v=(np.arccos(np.clip(d[...,1]*.86+d[...,0]*.5,-1,1))/np.pi*(h-1)).astype(np.float32);C_=cv2.remap(_VIA,u,v,cv2.INTER_LINEAR)**1.5*1.5
    a,b=d[...,0]*260+d[...,2]*120+T*1.2,d[...,1]*260-d[...,2]*90;n=.6*_am(a,b,1.)+.4*_am(a+200,b+70,2.7);m=.6*_am(a+500,b+300,.8)+.4*_am(a+90,b+430,2.2);n=np.clip((n-.42)/.4,0,1)[...,None]**1.6;m=np.clip((m-.44)/.4,0,1)[...,None]**1.6;C_=C_+n*SB([.34,.06,.20])*.75+m*SB([.22,.17,.03])*.75+SB([.020,.010,.012])
    u=(np.arctan2(d[...,0],d[...,2])/(2*np.pi)*4096)%4096;v=np.clip(np.arccos(np.clip(d[...,1],-1,1))/np.pi*2048,0,2047);s=_ST[(v.astype(int)//4)%512,u.astype(int)//4%1024];fu,fv=(u/4)%1-.5,(v/4)%1-.5;e=(s>.993)*np.exp(-(fu**2+fv**2)*24)*(.6+.4*np.sin(T*3+s*9000));return (C_+(e*2.4)[...,None]*SB([1.1,1.,.95])).astype(np.float32)
SOLE=un_((-.52,.46,-.72))
def es(T,P,trem=0.,mao=1.,canto=0.,quente=0.):
    """cena no espaço"""
    s=S_(T,cam6(T,P,trem,mao),'esp',tuple(SOLE),0);s.si=0.;s.disco=0.;s.seco=1.;s.est=0;s.via=0;s.p['ceuf']=ceuE;s.p['env']=lambda T_:ceuE(_ED,T_)*1.6+SB([.06,.045,.05]);s.esc=0.
    s.l=[(tuple(SOLE),(3.5,3.05,2.35),.02,1),(nor3((.75,.25,-.60)),(.38,.52,1.10),.25,1),(nor3((.15,.35,.95)),(1.25,.55,1.05),.15,1)]
    if canto>.02:
        for g_,dr in((T*1.1,(-.8,.35,-.5)),(T*1.1+.5,(.8,.25,-.45))): s.l.append((nor3(dr),tuple(2.8*canto*np.clip(np.abs((g_+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1)),.2,1))
    s.am=(.085,.075,.125);s.fill=(.22,.21,.28);s.ex=1.02;s.fog=0.;s.p['quente']=.03+quente
    def an(O,Z,T_,t_):
        for f_ in s.fx: O=f_(O,Z)
        return O
    s.fx=[];s.p['antes']=an;s.p['semchao']=1;return s
_fd=(lambda i:np.stack([np.cos(i*2.39996)*np.sqrt(1-(1-2*(i+.5)/120)**2),1-2*(i+.5)/120,np.sin(i*2.39996)*np.sqrt(1-(1-2*(i+.5)/120)**2)],1))(np.arange(120))
FCOR=SB([[.35,.75,2.6],[.5,2.0,2.5],[2.4,1.0,.5],[1.7,.5,2.3],[.8,2.3,.7],[1.9,1.8,2.0]])
def estouro(O,s,Z,u,p,R=6.,c=0,f=1.,dur=1.7,forma=None):
    """flor de fogos; u = tempo desde a explosão (pode andar para trás)"""
    if u<0 or u>dur: return O
    D=_fd if forma is None else forma;P=[];I=[];r=[];C_=[];n=len(D);z=max(1.,float(np.linalg.norm(np.array(p,float)-cpos6(s))))
    for k,a in enumerate((0,.05,.11,.18)):
        v=max(0,u-a);q=R*(1-math.exp(-3.4*v));P.append(np.array(p)+D*q-np.array([0,.16*R*v*v,0]));cin=.55+.45*np.sin(u*40+np.arange(n)*2.1)*(u>dur*.5);I.append(f*(2.0,1.1,.6,.3)[k]*(1-u/dur)**.9*cin);r.append(np.full(n,max(.018*R,z*.0011)*(1,.85,.7,.6)[k]));C_.append(np.tile(FCOR[c%6]*(1 if k else 1.25)+(.5 if k==0 else 0),(n,1)))
    O=O+cv2.resize(CI.bolas(s.cm,Z,np.concatenate(P),np.concatenate(r),np.concatenate(C_),np.concatenate(I),None),(W,H));return lampejo(O,s.cm,np.array(p,float),f*.7*math.exp(-u*10),tuple(FCOR[c%6]*.8),.10*R)
_fo=np.random.default_rng(77).random((400,6))
def fogos_ceu(O,s,Z,T,per=.42,f=1.,lado=1,x0=3.,perto=1.):
    """céu de Réveillon inteiro; lado 1 = atrás da laje, -1 = do lado da rua"""
    j1=int(T/per)
    for j in range(j1-6,j1+1):
        a=_fo[(j*7+(0 if lado>0 else 150))%400];u=T-j*per-.55;p=(x0-20+44*a[0],13+15*a[1],(46+26*a[2]) if lado>0 else -(26+26*a[2]))
        if -.55<u<0: q=np.array(p)-[0,(-u/.55)**1.6*(p[1]-3),0];O=lampejo(O,s.cm,q,.5*f,(.4,1.1,1.9),.07)
        elif u>=0: O=estouro(O,s,Z,u,p,(4.5+4.5*a[3])*perto,int(a[4]*6),.95*f)
    return O
def luz_fogos(s,T,per=.42,f=1.):
    j=int((T-.55)/per);u=(T-.55)-j*per;c=FCOR[int(_fo[(j*7)%400][4]*6)][::-1];s.l.append((nor3((.3*math.sin(j),.55,.45)),tuple(float(x)*.55*f*math.exp(-u*6) for x in c),.15,1));return s
def noite9(T,P,f=1.,**k):
    s=vl(T,P,**k);luz_fogos(s,T,f=f);return s
# todo mundo de branco
for _i,_m in enumerate(G3.MH): _m['roupa']=mat(f'rb9{_i}',None,G3.G+'solto_n.png',G3.G+'solto_o.png',c=((.95,.94,.92),(.93,.95,.97),(.97,.94,.86),(.95,.95,.95),(.96,.93,.90),(.94,.94,.95))[_i%6],ru=1.,tipo=11)
G3.MT['moca'].update(roupa=mat('rm9',None,G3.G+'vestido_n.png',G3.G+'vestido_o.png',c=(.97,.95,.92),ru=1.,tipo=11),cabelo=mat('cm9',G3.G+'cab_md.a.png',G3.G+'cab_md_n.png',G3.G+'cab_md_o.png',c=(.13,.32,.55),ru=1.,tipo=12))
EOY=float(G3.corpo('vampiro').olho[1])
def sentado(s,T,p,rumo=0.,quem='vampiro',ch='v',pit=0.,rol=0.,solto=0.,cad=True,dy=.50,rc=-.03,**kw):
    """na cadeira de praia; p = pé da cadeira"""
    p=np.array(p,float);a=math.radians(rumo);fr_=VI(math.sin(a),0,-math.cos(a));o=p+VI(0,1.72-dy,0)-fr_*rc;fy=p[1]-(o[1]-EOY)+.085;w=T*1.9;k=dict(modo='senta',incl=-9,pes=((.15,fy+solto*(.10+.05*math.sin(w)),.60+.1*solto),(-.15,fy+solto*(.06+.05*math.sin(w+1.4)),.55+.1*solto)),me=(-300,455,170),md=(300,455,170),ab=.5);k.update(kw)
    if cad: s.d+=cadeira(p,-rumo,pit,rol)
    s.g3(quem,tuple(o),T,rumo,.2,ch=ch,**k);return o
def beck9(s,T,L=.60,ch='v',aceso=1.,dl=(.30,-.10,.95),rumo=0.):
    """baseado no canto da boca"""
    p=s.pt[ch];a=math.radians(rumo);w=VI(dl[0]*math.cos(a)+dl[2]*math.sin(a),dl[1],dl[0]*math.sin(a)-dl[2]*math.cos(a));d=un_(w);M_,e=bomba(p['boca']-d*.015,d,L,aceso,0.,T);s.d+=M_;p['pt']=e;return e
