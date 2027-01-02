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

# ================= LUZ, CÉU E ACABAMENTO DO HOSPITAL
def nu_(a,b,k): return _am(a,b,k)
def ceuP(mar=0.,h=1.,cai=0.):
    """fim de tarde com o sol já posto: laranja no horizonte, rosa, violeta, estrelas; mar = mar de nuvens visto de cima; h = altura"""
    def f(d,T):
        y=d[...,1:2];yy=np.clip(y,0,1);az=np.clip(d[...,2:3]*.5+.5+.12*d[...,:1],0,1)
        C_=SB([.235,.070,.075])*(1-np.exp(-yy*3.2))+SB([.42,.17,.34])*np.exp(-yy*3.4)*.62+SB([.20,.36,1.30])*np.exp(-yy*9.5)*(.35+.85*az**2)+SB([.10,.55,1.60])*np.exp(-yy*26)*az**4*.8
        q=1/np.maximum(d[...,1]+.075,.05);a,b=d[...,0]*q*85+T*3,d[...,2]*q*85;n=.55*_am(a,b,1.)+.30*_am(a+300,b+90,2.6)+.15*_am(a+31,b+190,6.);n2=.55*_am(a+7,b-16,1.)+.30*_am(a+312,b+66,2.6)+.15*_am(a+38,b+174,6.);k=np.clip((n-.50)/.24,0,1)[...,None]*np.clip(y*9,0,1);re=np.clip(.45+(n-n2)*3.,0,1)[...,None];cl=SB([.30,.12,.17])*(1-re)+SB([.42,.46,1.25])*re*(.45+.75*az);C_=C_*(1-.82*k)+cl*.82*k
        u=(np.arctan2(d[...,0],d[...,2])/(2*np.pi)*4096)%4096;v=np.clip(np.arccos(np.clip(d[...,1],-1,1))/np.pi*2048,0,2047);s=_ST[(v.astype(int)//4)%512,u.astype(int)//4%1024];fu,fv=(u/4)%1-.5,(v/4)%1-.5;e=(s>.9965)*np.exp(-(fu**2+fv**2)*22)*(.6+.4*np.sin(T*3+s*9000))*np.clip(d[...,1]*3-.5,0,1);C_=C_+(e*2.)[...,None]*SB([1.1,1.,.95])*(1-k)
        if mar:
            z=d[...,1];q=26*h/np.maximum(-z,.004);a,b=d[...,0]*q,d[...,2]*q+T*6;w=np.clip(1-np.log2(np.maximum(q/260,1))*.35,0,1);no=lambda a,b:.56*_am(a*5,b*5,1.)+.28*_am(a*13+91,b*13,1.)+.16*_am(a*37,b*37+40,1.)*w;N=no(a,b);N2=no(a,b+9);re=np.clip(.50+(N2-N)*3.0+.6*(N-.5),0,1)[...,None];cl=SB([.34,.17,.24])*(1-re)+SB([.52,.55,1.30])*re*(.55+.6*az);hz=np.clip(np.exp(z*13),0,1)[...,None];cl=cl*(1-.75*hz)+.75*hz*SB([.36,.42,1.15])*(.4+.7*az);k=np.clip((.012-z)*90,0,1)[...,None];C_=C_*(1-k)+cl*k
        else: C_=np.where(y<0,SB([.10,.08,.10]),C_)
        return C_.astype(np.float32)
    return f
CEUR=ceuP();CEUM=ceuP(1.)
LUZJ=un_((-.84,.40,-.36))
def _cena(T,P,set_,trem,mao,sky,lk,canto):
    s=S_(T,cam6(T,P,trem,mao),set_,tuple(lk),0);s.si=0.;s.disco=0.;s.seco=1.;s.est=0;s.via=0;s.p['ceuf']=sky;s.p['env']=lambda T_:np.where(_ED[...,1:2]>-.02,sky(_ED,T_)*1.5,SB([.10,.07,.10]) if sky is CEUR else sky(_ED,T_)*1.3)*1.;s.esc=0.;s.fx=[];s.p['semchao']=1;s.canto=canto
    return s
def _fecha(s,T,neb=None):
    if s.canto>.02:
        h=lambda q:np.clip(np.abs((T*.55+q+np.array([0,2/3,1/3]))%1*6-3)-1,.05,1);s.l=s.l[:6]+[(nor3((-.7,.45,-.55)),tuple(2.3*s.canto*h(0)),.2,1),(nor3((.8,.35,-.4)),tuple(2.0*s.canto*h(.45)),.2,1)]
    def an(O,Z,T_,t_):
        if neb: O=neb(O,Z)
        for f_ in s.fx: O=f_(O,Z)
        return O
    s.p['antes']=an;return s
def sl(T,P,trem=0.,mao=1.,canto=0.,q='sala',f=1.,verde=0.,cai=0.):
    """interiores; f = luz das lâmpadas, verde = fumaça no ar, cai = luz de emergência"""
    pis=1+.03*math.sin(T*13)+.02*math.sin(T*31)
    if cai: pis*=.88+.12*math.sin(T*6+1)
    g=tuple;v=lambda *a:tuple(np.array(a)*f*pis*(1-.45*canto))
    if q=='sala':
        s=_cena(T,P,'sala',trem,mao,CEUR,(-.45,.62,-.64),canto);s.l=[((.9,2.28,-.25),v(4.3,2.95,1.75),.10,0),((-2.3,2.22,1.9),v(3.2,2.1,1.15),.10,0),(tuple(LUZJ),(2.3,1.05,2.3),.05,1),(nor3((.25,.30,-.9)),(.34,.33,.42),.35,1),(nor3((.72,.45,.52)),(.42,.42,.95),.20,1)];s.fog=.011;s.am=(.034,.034,.050)
    elif q=='enf':
        s=_cena(T,P,'enf',trem,mao,CEUR,(-.5,.62,-.6),canto);s.l=[((0,2.98,-2.6),v(3.1,2.6,1.85),.30,0),((0,2.98,.2),v(3.4,2.85,2.0),.30,0),(nor3((-.30,.42,.85)),(3.4,1.35,2.3),.05,1),(nor3((.25,.30,-.9)),(.24,.25,.33),.35,1),((-3.85,1.25,.75),(.3,.42,.6),.15,0)];s.fog=.012;s.am=(.034,.032,.042)
    elif q=='cir':
        s=_cena(T,P,'cir',trem,mao,CEUR,(-.3,.80,-.5),canto);s.l=[((.02,2.16,.55),v(4.3,4.5,4.2),.20,0),(nor3((.45,.42,.80)),(1.6,.7,1.5),.05,1),((-1.5,1.7,2.3),(1.1,.9,.6),.15,0),(nor3((.25,.30,-.9)),(.16,.22,.26),.35,1),((-2.2,2.3,-1.6),(1.6,1.0,.55),.3,0)];s.fog=.007;s.am=(.024,.034,.038)
    else:
        s=_cena(T,P,'corr',trem,mao,CEUR,(-.4,.72,-.56),canto);c=cpos6(s);z0=math.floor((c[2]+2)/4.)*4.;s.l=[((0,2.78,z0+4*i),v(3.4,2.9,2.15),.30,0) for i in(0,1,2,3)]+[((0,2.78,z0-4),v(3.4,2.9,2.15),.30,0),(nor3((.2,.3,-.9)),(.16,.17,.24),.35,1)];s.fog=.006;s.am=(.034,.032,.042)
    s.fill=(.2,.2,.24);s.ex=1.02;s.dof=1.5
    if verde>.02: s.fx.append(lambda O,Z:O+(1-np.exp(-np.minimum(Z,2e4)*.001*.075*verde))[...,None].astype(np.float32)*SB([.10,.26,.12])*1.0)
    return _fecha(s,T)
def ex100(T,P,trem=0.,mao=1.,canto=0.,mar=1,h=1.,f=1.,q='esp'):
    """lado de fora: no céu (mar=1) ou na rua"""
    s=_cena(T,P,q if mar else 'rua100',trem,mao,ceuP(1.,h) if mar else CEUR,(-.55,.50,-.66),canto);p=.5+.5*abs(math.sin(T*2.4))
    s.l=[(nor3((-.62,.34,-.70)),(1.55,1.02,1.25),.06,1),(nor3((.55,.30,.78)),(2.6,1.15,.85),.05,1),(nor3((.1,1.,.1)),(.30,.34,.72),.4,1)];s.am=(.10,.085,.14);s.fog=0.;s.fill=(.2,.2,.26);s.ex=1.02;s.dof=.55
    def neb(O,Z): z=np.minimum(Z,9e5)*.001;a=((1-np.exp(-np.maximum(z-20,0)/(300 if mar else 260)))*(Z<9e5)*.75)[...,None].astype(np.float32);return O*(1-a)+a*SB([.30,.24,.52])
    return _fecha(s,T,neb)
# ---------------- foco de lente de verdade, em quatro tamanhos
def _disco(r): k=np.zeros((2*r+1,)*2,np.float32);cv2.circle(k,(r,r),r,1,-1,cv2.LINE_AA);return k/k.sum()
_DK=[_disco(2),_disco(5),_disco(11)]
def foco100(O,Z,s):
    f0=s.foco or float(np.median(Z[800:1120,430:650]));z=np.maximum(cv2.resize(Z,(270,480),interpolation=cv2.INTER_NEAREST),100);c=np.clip(np.abs(1/z-1/f0)*f0*s.dof*1.5-.22,0,3.);fr=z<f0;c=np.where(fr,cv2.GaussianBlur(c*fr,(0,0),3)*1.2,c);c=cv2.GaussianBlur(c.astype(np.float32),(0,0),1.6)
    if c.max()<.05: return O
    c=cv2.resize(c,(W,H));m=cv2.resize(np.minimum(O,10),(W//2,H//2),interpolation=cv2.INTER_AREA);w=1+.35*np.minimum(m.max(2,keepdims=True),8);B_=[];n=m*w
    for k in _DK: B_.append(cv2.resize(cv2.filter2D(n,-1,k)/cv2.filter2D(w,-1,k)[...,None],(W,H)))
    L_=[O]+B_;o=O*np.clip(1-c,0,1)[...,None]
    for i in(1,2,3): o=o+L_[i]*np.clip(1-np.abs(c-i),0,1)[...,None] if i<3 else o+L_[i]*np.clip(c-2,0,1)[...,None]
    return o.astype(np.float32)
# ---------------- filme: contraste macio, realce creme, sombra petróleo, halo vermelho e grão
def cor100(O,ex,k,flash=0.,fade=0.,cromo=0.,quente=0.,sat=1.08):
    x=O*ex*.92;l=cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA).max(2);ha=cv2.GaussianBlur(np.clip(l-1.1,0,4),(0,0),7);x=x+cv2.resize(ha,(W,H))[...,None]*np.float32([.012,.030,.115])
    x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=np.power(np.clip(x,0,1),1/2.2).astype(np.float32);z=cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),8),(W,H));x=np.clip(x+.16*(x-z),0,1);m=(x@np.float32([.10,.60,.30]))[...,None];x=m+(x-m)*sat;so=(1-m)**2.4;lu=m**1.7;x=x+so*np.float32([.030,.012,-.006])+lu*np.float32([-.060,-.004,.014]);x=np.clip(x*_vg,0,1);x=x*.60+.40*x*x*(3-2*x);x=.014+x*.984
    if cromo>.02: n=int(18*cromo)+1;x=np.dstack([np.roll(x[...,0],-n,1),x[...,1],np.roll(x[...,2],n,1)])
    x=x+_sgr[k%4]*.014*(1.15-m);x=(x*(1-flash)+flash)*(1-fade);return np.clip(x*255,0,255).astype(np.uint8)
_sgr=CI._sg;_vg=(1-.42*np.clip(((_rx/W-.5)/.80)**2+((_ry/H-.47)/.84)**2-.20,0,1.1))[...,None].astype(np.float32);CI.cor=cor100
# ---------------- figurino
def _novo(est,pele,cam,cab=(1,1,1),touca=(.1,.4,.3),tx=None,sap=(1.,1.,1.)):
    i=len(G3.MH);G3.MH.append(dict(G3.MH[pele],estilo=est,roupa=mat(f'r100{i}',tx,G3.G+'solto_n.png',G3.G+'solto_o.png',c=cam,ru=1.,tipo=11),cabelo=mat(f'c100{i}',G3.G+'cab_vd.a.png',G3.G+'cab_vd_n.png',G3.G+'cab_vd_o.png',ru=1.,tipo=12,c=cab),sapato=mat(f's100{i}',G3.G+'chinelo.png',ru=.6,tipo=11,c=sap)))
    while len(G3.CHAP)<i: G3.CHAP.append(G3.CHAP[0])
    G3.CHAP.append(mat(f'h100{i}',c=touca,ru=.8,tipo=11));return i+3
OSV=_novo('cabelo',0,(.55,.80,.88),(9.,9.,9.2));CIRU=_novo('touca',1,(.06,.40,.30),touca=(.06,.42,.32));PA1=_novo('cabelo',2,(.55,.80,.88),(2.2,1.3,.9));PA2=_novo('cabelo',1,(.90,.62,.66),(1.5,1.4,1.4));PA3=_novo('cabelo',0,(.62,.86,.58),(3.2,2.0,1.2))
FL=[_novo('bone',i%3,c,touca=h) for i,(c,h) in enumerate((((.85,.20,.10),(.10,.12,.30)),((.95,.72,.10),(.05,.35,.16)),((.10,.28,.66),(.85,.75,.60)),((.16,.50,.22),(.70,.10,.10))))];FC=[_novo('cabelo',(i+1)%3,c,h) for i,(c,h) in enumerate((((.55,.22,.60),(1.2,1.2,1.3)),((.90,.88,.80),(2.6,1.5,.8)),((.12,.12,.14),(1.3,1.1,1.)),((.90,.42,.10),(1.2,1.2,1.2))))]
MANG={OSV:G3.MH[OSV-3]['roupa'],CIRU:G3.MH[CIRU-3]['roupa'],**{k:G3.MH[k-3]['roupa'] for k in(PA1,PA2,PA3)}}
G3.MT['moca'].update(roupa=mat('renf',None,G3.G+'vestido_n.png',G3.G+'vestido_o.png',c=(.93,.95,.96),ru=1.,tipo=11),cabelo=mat('cenf',G3.G+'cab_md.a.png',G3.G+'cab_md_n.png',G3.G+'cab_md_o.png',c=(.62,.34,.24),ru=1.,tipo=12))
def _rc(p,R,o):
    w=(p[:,::-1] if np.linalg.det(R)<0 else p).copy();p=w.copy();w[...,:3]=p[...,:3]@R.T+np.array(o);w[...,3:6]=p[...,3:6]@R.T;return w.astype(F)
def cab_(pt,R,o=(0,0,0)):
    """prende peças na cabeça; coordenadas a partir do meio dos olhos (x lado, y cima, z frente)"""
    Q=pt['Rcab'];b=pt['pcab'](pt['eo']+np.array(o,float));return [(_rc(v,Q,b),m) for v,m in R]
def contorno(R,e=.0032): return R+[(casca(v,e),G3CON) for v,m in R]
def _toucaE():
    """chapeuzinho de enfermeira com coração"""
    a=np.linspace(-1.25,1.25,21);b=np.linspace(0,1,5);A,B_=np.meshgrid(a,b);r=.098+.016*B_;P=np.stack([r*np.sin(A)*1.0,.075*B_*(1-.10*np.cos(A)*0),r*np.cos(A)*1.05],-1);v=malha(P,np.zeros(P.shape[:2]+(2,)),None,so=True);v[...,3:6]*=np.sign((v[...,3:6]*(v[...,:3]-[0,.03,0])).sum(-1).mean());w=v.copy();w[...,:3]-=w[...,3:6]*.006;w[...,3:6]*=-1;t=np.linspace(0,2*np.pi,30);h=np.stack([.9*.020*np.sin(t)**3,.045+.020*(.75*np.cos(t)-.29*np.cos(2*t)-.11*np.cos(3*t)-.05*np.cos(4*t)),.1235+0*t],1);ce=h.mean(0);tr=np.zeros((29,3,8),F)
    for i in range(29): tr[i,:,:3]=[ce,h[i],h[i+1]]
    tr[...,5]=1;return contorno([(v.astype(F),PANB),(w.astype(F),PANB)],.0025)[:3]+[(v[:0].astype(F),PANB),(tr,CORA)]
_TE=None
def enf(s,T,o,rumo=0.,ch='e',**kw):
    """a enfermeira"""
    global _TE
    _TE=_TE or _toucaE();k=dict(modo='pe',sorri=.6,ab=.9);k.update(kw);p=s.g3('cacadora',(o[0],o[1]+1.62,o[2]),T,rumo,.25,ch=ch,**k);s.d+=cab_(p,_TE,(0,.078,-.090));return p
def manga(s,p,m,L=.62):
    for a,b in(('omE','coE'),('omD','coD')):
        A,B_=p[a],p[b];C_=(p['omE']+p['omD'])/2;v=tubo3(suave([A+(C_-A)*.55+VI(0,.010,0),A+(C_-A)*.12+VI(0,.0,0),A+(B_-A)*.28,A+(B_-A)*L],14),np.interp(np.linspace(0,1,14),[0,.35,.6,1],[.066,.098,.086,.082]),m,16)[0];s.d+=[(v,m),(casca(v,.0035),G3CON)]
def gesso(s,p,br=('E',),pr=('E','D'),col=True):
    """gesso grosso em braço e pernas"""
    R=[]
    for q in br: a,b,c=p['om'+q],p['co'+q],p['m'+q];R.append(tubo3(suave([a+(b-a)*.25,b+(a-b)*.12,b,b+(c-b)*.15,b+(c-b)*.72],16),np.interp(np.linspace(0,1,16),[0,.5,1],[.070,.074,.060]),GES,16))
    for q in pr: a,b=p['jo'+q],p['pe'+q];g=p['quadril']+(a-p['quadril'])*.45;R.append(tubo3(suave([a+(g-a)*.35,a,a+(b-a)*.5,b+(b-a)*.02],18),np.interp(np.linspace(0,1,18),[0,.4,1],[.112,.108,.090]),GES,18))
    if col: o=(p['omE']+p['omD'])/2;h=(p['orE']+p['orD'])/2;R.append(tubo3([o+(h-o)*.22,o+(h-o)*.45,o+(h-o)*.60],[.098,.088,.092],GES,18))
    s.d+=contorno(R,.004)
def oculosf(p,m=None):
    """óculos de grau redondo"""
    R=[];t=np.linspace(0,2*np.pi,28)
    for x in(-.034,.034): R.append(tubo3(np.stack([x+.027*np.cos(t),.027*np.sin(t),.020+0*t-.006*np.abs(np.cos(t))],1),.0032,m or PRT,7));R.append(tubo3([(x*1.78,.004,.012),(x*2.2,.006,-.02),(x*2.3,.004,-.08)],.0026,m or PRT,6))
    R.append(tubo3([(-.008,.006,.026),(0,.010,.029),(.008,.006,.026)],.0026,m or PRT,6));return cab_(p,R,(0,-.004,.022))
BIGB=mat('bigb',c=(.90,.90,.92),ru=.8,tipo=11);SOBB=BIGB
def bigode(p,m=None,e=1.):
    R=[]
    for s in(-1,1): R.append(tubo3(suave([(0,-.056,.034),(s*.016*e,-.057,.034),(s*.032*e,-.066,.024),(s*.042*e,-.080,.014)],12),np.interp(np.linspace(0,1,12),[0,.3,.7,1],[.0075,.0095,.0070,.0010])*e,m or BIGB,9))
    return cab_(p,contorno(R,.002))
def prancheta(s,p,q='mD'): h=p[q];u=un_(p['olhos']-h)*.35+VI(0,.75,0);u=un_(u);f=un_(np.cross(p['lado'],u));R_=np.stack([np.cross(u,-f),u,-f],1);s.d+=[(_rc(caixa((-.11,-.06,-.006),(.11,.24,.006),MDV,1.,so=True),R_,h+p['frente']*.04),MDV),(_rc(caixa((-.10,-.05,-.009),(.10,.22,.009),PANB,1.,so=True),R_,h+p['frente']*.04),PANB)]
# ---------------- ele: sentado, com o baseado na boca ou na mão
def beckm(s,T,L=.42,ch='v',q='mE',dl=(.15,.75,.65),rumo=0.,aceso=1.):
    """baseado na mão, entre os dedos"""
    p=s.pt[ch];a=math.radians(rumo);d=un_(VI(dl[0]*math.cos(a)+dl[2]*math.sin(a),dl[1],dl[0]*math.sin(a)-dl[2]*math.cos(a)));M_,e=bomba(p[q]-d*.07+VI(0,.012,0),d,L,aceso,0.,T);s.d+=M_;p['pt']=e;return e
CAD=(0,.20,.60)
def vamp(s,T,p=CAD,rumo=0.,**kw): sentado(s,T,p,rumo,cad=False,**dict(dict(dy=.50,rc=-.05,me=(-400,610,250),md=(400,610,250),mE='solta',mD='solta',pes=((.15,.66,1.00),(-.15,.66,.97))),**kw));return s.pt['v']
def fumo(s,T,Z,O,e,f=1.,alt=.8): O=lampejo(O,s.cm,e,.055*f*(1+.3*math.sin(T*13)),(.10,.55,2.2),.035);return fum(s,T,Z,O,e,34,alt,.042,(.62,.72,.64),1.25*f,(.06,0,.02),1.9)
def soro(s,T,p,ch=.7,verde=1.,yaw=0.,liga=None,fluxo=1.,rol=0.):
    """haste com a bolsa; liga = ponto do braço"""
    s.d+=suporte(p,yaw);b=VI(p[0]-.13*math.cos(math.radians(yaw)),p[1]+1.88,p[2]-.13*math.sin(math.radians(yaw)));s.d+=bolsa(b,T,ch,verde,yaw)
    if liga is not None:
        a=b-[0,.31,0];l=np.array(liga,float);P=suave([a,a+[0,-.35,-.05],(a+l)/2+[0,-.22,-.10],l+[.05,.06,-.04],l],44);k=int(44*fluxo)
        if k>2: s.d.append(tubo3(P[::-1][:k] if verde<2 else P[:k],.0062,SANV if verde>.5 else SANR,8))
        if k<42: s.d.append(tubo3(P[:45-k],.0058,ESB_,7))
    return b
def balc(s,T,p,yaw=0.): s.d+=lanche(p,yaw,T,True)
def suor(O,s,Z,T,ch='v',f=1.):
    p=s.pt[ch];P=[];I=[]
    for i in range(7): u=(T*.55+_pt[i,0])%1;P.append(p['pcab'](p['eo']+np.array([(-1)**i*(.045+.03*_pt[i,1]),.075-.15*u,.030-.02*_pt[i,1]])));I.append(1.1*f*(1-u))
    return O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),np.full(7,.0040),np.tile(SB([.95,.9,.8]),(7,1)),np.array(I),None),(W,H))
def brilha(O,s,T,p,f=1.,c=(.5,1.1,1.6),r=.05): return lampejo(O,s.cm,np.array(p,float),f,c,r)
CHOVE=[np.random.default_rng(i).random((90,4)) for i in range(2)]
def nuvens(O,s,Z,T,v=0.,f=1.,n=14,perto=7.,base=None):
    """tufos de nuvem passando perto; v = velocidade para cima (queda)"""
    c=cpos6(s);R,_=CI.eixos(s.cm);fr=np.array([R[2,0],R[2,1],R[2,2]]);la=np.array([R[0,0],R[0,1],R[0,2]])
    for i in range(n):
        a=CHOVE[0][i];h=26.;y=((a[0]*h+T*v)%h)-h/2;x=(a[1]-.5)*26;z=perto+16*a[2];x+=(T*1.2*(1 if a[3]>.5 else .6)+13)%26-13 if v==0 else 0;p=c+fr*z+la*x+VI(0,y if v else -3.5-3*a[0],0);O=fum(s,T*.25,Z,O,[p+VI(.9*math.cos(k),.35*math.sin(k*2),.9*math.sin(k)) for k in range(5)],22,.8,1.15,(.62,.50,.86),.85*f,(0,0,0),3.,i)
    return O
def riscos(O,s,Z,T,f=1.,v=34.):
    """ar passando na queda"""
    c=cpos6(s);R,_=CI.eixos(s.cm);fr=R[2];la=R[0];P=[]
    for a in CHOVE[1]: P.append(c+fr*(4+18*a[2])+la*(a[1]-.5)*18+VI(0,(a[0]*30+T*v)%30-15,0))
    P=np.array(P);return O+cv2.resize(CI.bolas(s.cm,Z,np.concatenate([P+[0,k*.055,0] for k in range(16)]),np.full(1440,.011),np.tile(SB([.85,.72,.95]),(1440,1)),np.repeat(np.linspace(1,.1,16),90)*.16*f,None),(W,H))
def pino(s,V_,o=(0,0,0),yaw=0.,pit=0.,rol=0.): s.d+=[(roda(v,yaw,1.,o,pit,rol),m) for v,m in V_]
def hosp(s,T,o=(0,0,0),yaw=0.,pit=0.,rol=0.,V_=None): pino(s,V_ or HOSPV,o,yaw,pit,rol)
def hp(p,o=(0,0,0),yaw=0.,pit=0.,rol=0.): return roda(np.array([[[*p,0,1,0,0,0]]],F),yaw,1.,o,pit,rol)[0,0,:3].astype(float)
def soltaf(s,T,Z,O,o,f=1.,**k):
    """fumaça verde saindo pelas janelas"""
    P=[hp((x,y,-.3),o,**k) for x,y in((-6.6,5.3),(-1.3,5.3),(3.9,5.3),(-3.9,8.7),(1.3,8.7),(6.6,8.7),(0,1.6))];return fum(s,T,Z,O,P,80,4.4,.62,(.34,.72,.40),1.7*f,(.6,0,-1.1),2.4,3)
def aquece():
    suporte((0,0,0));bolsa((0,0,0));seringa((0,0,0),(0,0,1));maca((0,0,0),col=COBA);ventil((0,0,0),0);lanche((0,0,0),so=True);kombi((0,0,0));lampC((0,0,0),0);cadeira((0,0,0));_toucaE();bomba((0,0,0),(0,0,1),.4);poltrona_s();
def poltrona_s(): return pega(poltrona,(0,0,0))
POLS=poltrona_s()

def aplica(s,T,tp,u,L=.80,ch_=.75,pega_=.66,mao=.40,**kw):
    """a enfermeira segura a seringa com a ponta em tp, furando na direção u"""
    tp=np.array(tp,float);u=un_(u);m=tp-u*L*pega_;f=un_(VI(u[0],0,u[2]));o=m-f*mao;y=1.62-m[1];rm=math.degrees(math.atan2(f[0],-f[2]));ab_=.035+.12*(L>1.2);p=enf(s,T,(o[0],0,o[2]),rumo=rm,**dict(dict(me=(-ab_*1000,y*1000,mao*1000+(0 if L<1.2 else -120)),md=(ab_*1000,y*1000+15,mao*1000+(50 if L<1.2 else 160)),mE='segura',mD='segura'),**kw));s.d+=seringa(tp,u,L,ch_);return p

# ---------------- fila: quinze pessoas, nenhuma igual à outra
_ft='k110/t/'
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
    if n==14: return C_(_casco(_pr,(.110,.130,.130),64,152,146,.003,20))
    return []
_w3=(3.3,3.1,3.0)
#        mulher estilo   cabelo        largura altura
PES={0:(0,'bone',(1.2,1.,.9),1.00,1.00),1:(0,'careca',(1,1,1),.93,1.05),2:(1,'careca',(1,1,1),1.14,1.00),3:(0,'careca',(1,1,1),.92,.94),4:(0,'careca',(1,1,1),1.30,.98),5:(1,'cabelo',(1.,1.,1.),.97,1.03),6:(0,'careca',(1,1,1),.96,1.07),7:(0,'careca',(1,1,1),1.16,.95),8:(1,'careca',(1,1,1),1.10,.87),9:(0,'careca',(1,1,1),.86,1.09),10:(0,'careca',(1,1,1),1.10,1.02),11:(1,'careca',(1,1,1),1.22,.96),12:(0,'cabelo',(1.9,1.2,.8),.95,.99),13:(0,'careca',(1,1,1),1.20,1.04),14:(1,'careca',(1,1,1),.88,.95)}
PID={n:_pes(n,mu,e,c) for n,(mu,e,c,_,_) in PES.items()};G3.CHAP[PID[0]-3]=_m('b0',(.92,.36,.04));_ad={}
_ad={n:_ade(n) for n in PES}   # tudo criado antes do C3.pronto()
def pessoa(s,n,x,z,T,rm,y=.15,**kk):
    """põe a pessoa n na fila, com corpo, roupa, cabelo e acessórios só dela"""
    mu,e,c,lx,ly=PES[n];k0=len(s.d);p=s.g3('cacadora' if mu else 'vampiro',(x,(1.62 if mu else 1.72)+y,z),T,rm,.3,ch=f'f{n}',queim=PID[n],**kk)
    if len(s.d)==k0: return p
    s.d+=cab_(p,_ad[n])
    if n in(1,8): s.d+=oculosf(p)
    if n==7: s.d+=oculosf(p)+cab_(p,_escuros(_OE),(0,-.004,.022))
    if n==3: s.d+=bigode(p,_cz,1.25)
    if n==12: manga(s,p,G3.MH[PID[12]-3]['roupa'],1.35)
    if n==13: manga(s,p,G3.MH[PID[13]-3]['roupa'],.80)
    if n==9:    # mochila
        o=(p['omE']+p['omD'])/2-p['frente']*.17-VI(0,.20,0);R_=np.stack([p['lado'],VI(0,1,0),np.cross(p['lado'],VI(0,1,0))],1);s.d+=contorno([(_rc(caixa((-.15,-.21,-.075),(.15,.21,.075),_FO,so=True),R_,o),_VC),(_rc(caixa((-.10,-.16,-.11),(.10,.02,.11),_FO,so=True),R_,o),_FO)])
    b=VI(x,y,z);S_=VI(lx,ly,lx)
    for j in range(k0,len(s.d)):
        v,m=s.d[j];w=v.copy();w[...,:3]=(v[...,:3]-b)*S_+b;q=v[...,3:6]/S_;w[...,3:6]=q/(np.linalg.norm(q,axis=-1,keepdims=True)+1e-9);s.d[j]=(w.astype(F),m)
    return p

# ================= LUZ DA MEGA DA VIRADA
LJ=CI.LJ;SEG=(0,.17,.60);DOU=(.20,.86,1.75);DOC=(.55,1.25,1.9)
CEUN=lambda d,T:ceu8(d,T)*.85
def cn(T,P,q='vovo',trem=0.,mao=1.,canto=0.,f=1.,ouro=0.,per=.55,tv=1.):
    s=_cena(T,P,q,trem,mao,CEUN if q not in('estu','lote','pulm') else (lambda d,T_:np.zeros(d.shape,np.float32)+SB([.035,.008,.016])),(-.45,.62,-.64),canto);s.p['env']=lambda T_:np.where(_ED[...,1:2]>-.02,ceu8(_ED,T_)*2.,SB([.05,.05,.07]))*1.
    j=int((T-.55)/per);u=(T-.55)-j*per;c=FCOR[int(_fo[(j*7)%400][4]*6)][::-1];fg=np.array([float(x) for x in c])*math.exp(-max(u,0)*4.5);fl=1+.10*math.sin(T*17)+.08*math.sin(T*29+1);g=lambda *a:tuple(np.array(a)*f*(.78 if q=='lote' else 1.)*(1-.45*canto))
    if q=='vovo':
        s.l=[((1.15,1.22,.72),g(2.5,1.45,.62),.12,0),((0,1.35,-3.2),tuple(np.array((1.35,1.5,2.5))*fl*tv),.25,0),(nor3((.25,.38,.9)),tuple(.25+1.1*fg),.15,1),(nor3((-.75,.45,-.30)),g(1.15,.78,.42),.15,1),(nor3((.5,.5,-.7)),(.30,.26,.30),.35,1)];s.am=(.072,.055,.058);s.fog=0.;s.fill=(.20,.17,.19);s.dof=1.3
    elif q=='estu':
        h=lambda q_:np.clip(np.abs((T*.35+q_+np.array([0,2/3,1/3]))%1*6-3)-1,.15,1);s.l=[((-1.6,4.6,-1.4),(6.2,5.0,4.0),.2,0),((2.2,4.4,-.8),(5.2,4.,3.6),.2,0),((-3.6,2.5,2.4),tuple(4.5*h(0)),.3,0),((3.6,2.5,2.4),tuple(4.5*h(.5)),.3,0),(nor3((.1,.35,-.9)),(.55,.5,.6),.4,1)];s.am=(.035,.024,.05);s.fog=0.;s.fill=(.22,.18,.25);s.dof=1.1
    elif q=='lote':
        s.l=[((0,2.85,-2.2),g(2.9,2.6,2.1),.35,0),((0,2.85,.2),g(3.3,2.9,2.25),.35,0),((0,2.85,2.4),g(2.9,2.5,1.95),.35,0),((0,2.3,.7),(.3,.95,.5),.3,0),(nor3((.3,.3,-.9)),(.30,.30,.36),.4,1)];s.am=(.048,.050,.054);s.fog=0.;s.fill=(.22,.22,.24);s.dof=1.2
    elif q=='pulm': b=.75+.35*max(0,math.sin(T*7.5))**3;s.l=[((0,1.6,5.5),(9*b,5.2*b,1.3*b),.3,0),((.3,2.2,-1.),(2.2*b,.9*b,.8*b),.3,0),((-.4,.9,2.4),(3.4*b,1.9*b,.4*b),.2,0)];s.am=(.07,.02,.025);s.fog=.05;s.fill=(.2,.1,.1);s.dof=.9
    else:
        x=cpos6(s)[0];xs=sorted([v_+8 for v_ in range(-112,113,14)],key=lambda v_:abs(v_-x))[:3];c_=cpos6(s);s.l=[((a,5.0,6.7),(17.,11.5,5.8),.12,0) for a in xs]+[(nor3((-.3,.55,-.78)),tuple(np.array((.15,.20,.38))+.55*fg),.05,1),(nor3((.35,.35,.85)),(.42,.26,.15),.25,1),(tuple(c_+VI(-.9,.9,.3)),(2.4,1.9,1.35),.2,0)];s.am=(.034,.032,.062);s.fog=0.;s.fill=(.22,.20,.24);s.dof=.5;s.d+=[(v_+F([0,0,24.,0,0,0,0,0]),m_) for v_,m_ in mar7(T)]
    s.ex=1.05;neb=None
    if q in('orla','vovo'):
        def neb(O,Z):
            z=np.minimum(Z,9e5)*.001
            if q=='vovo' and cpos6(s)[2]<2.7: far=cv2.GaussianBlur((z>7.).astype(np.float32),(0,0),.8)[...,None];O=O*(1-far)+far*(O*.13*SB([1.5,1.0,.8])+np.clip(O-.55,0,3)*SB([.5,.6,.7]))
            if q=='orla':
                R,_=CI.eixos(s.cm);zm=cpos6(s)[2]+z*(R[2,2]+R[0,2]*(_rx-540)/s.cm.f-R[1,2]*(_ry-960)/s.cm.f);fa=((zm>23.3)&(Z<9e5)).astype(np.float32)[...,None];O=O*(1-fa)+fa*(O*.30*SB([1.35,1.,.9])+np.clip(O-.42,0,3)*SB([.5,.75,.9]))
            a=((1-np.exp(-np.maximum(z-20,0)/170))*(Z<9e5)*.8)[...,None].astype(np.float32);return O*(1-a)+a*SB([.085,.045,.040])
    if ouro>.02: s.am=tuple(np.array(s.am)+np.array((.09,.055,.008))*ouro);s.fx.append(lambda O,Z:O+((1-np.exp(-np.minimum(Z,2.6e4 if q=='orla' else 4.5e3)*.001*.06*ouro))*(1-.75*(Z>9e5)))[...,None].astype(np.float32)*SB([.05,.30,.62]))
    return _fecha(s,T,neb)
def desl(P,o): o=np.array(o,float);return [[(t,tuple(np.array(c)+o),tuple(np.array(a)+o),r,f) for t,c,a,r,f in K_2] for K_2 in P]
def fd(s,T,Z,O,p,f=1.,n=36,alt=.9,r=.06,vel=(0,0,0),dur=1.6,sd=0,cl=0.):
    """fumaça dourada com miolo claro e poeira de ouro"""
    if f<.03: return O
    O=fum(s,T,Z,O,p,n,alt,r,DOU,f,vel,dur,sd);return fum(s,T,Z,O,p,n//2,alt*1.05,r*.6,DOC,f*.7,vel,dur,sd+11)
def po(O,s,Z,T,p,f=1.,R=1.,n=60,sd=0,rr=.007):
    """poeira de ouro brilhando em volta de p"""
    a=_po[sd:sd+n];P=np.array(p,float)+np.stack([(a[:,0]-.5)*2*R+.06*np.sin(T*1.3+a[:,3]*9),((a[:,1]+T*.10*(.5+a[:,3]))%1-.5)*2*R,(a[:,2]-.5)*2*R],1);I=f*1.5*np.clip(np.sin(T*(3+4*a[:,3])+a[:,0]*20),0,1)**2;return O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(n,rr),np.tile(SB([.35,1.2,2.1]),(n,1)),I,None),(W,H))
_po=np.random.default_rng(31).random((400,4))
def fogos(O,s,Z,T,lado=1,f=1.,per=.42,x0=3.,perto=1.): return fogos_ceu(O,s,Z,T+4.,per,f,lado,x0,perto)
def brasao(O,s,T,e,f=1.): k=1+.25*math.sin(T*13)+.15*math.sin(T*31);return lampejo(O,s.cm,e,.050*f*k,(.16,.95,2.3),.034)
def boqui(s,T,L,dl,aceso=1.,ch='v',rumo=0.,g=1.25,tx=None):
    """baseado do bilhete na boca"""
    p=s.pt[ch];a=math.radians(rumo);w=VI(dl[0]*math.cos(a)+dl[2]*math.sin(a),dl[1],dl[0]*math.sin(a)-dl[2]*math.cos(a));d=un_(w);M_,e=rolob(p['boca']-d*.015,d,L,aceso,0.,T,g,tx);s.d+=M_;p['dir']=d;aceso*=.35 if tx else 1;s.l.insert(0,(tuple(e),(1.0*aceso,.50*aceso,.10*aceso),.03,0));return e
def maoq(s,T,L=.30,dl=(-.35,.85,.45),q='mE',ch='v',rumo=0.,aceso=1.,g=.85):
    """baseado do bilhete na mão, entre os dedos"""
    p=s.pt[ch];a=math.radians(rumo);d=un_(VI(dl[0]*math.cos(a)+dl[2]*math.sin(a),dl[1],dl[0]*math.sin(a)-dl[2]*math.cos(a)));M_,e=rolob(p[q]-d*L*.30+VI(0,.03,0)+p['frente']*.02,d,L,aceso,0.,T,g);s.d+=M_;return e

def livre(L,c,f,r=.30,mi=.14):
    """abre o dinheiro para não tampar o rosto: empurra para longe da linha câmera-rosto"""
    c=np.array(c,float);f=np.array(f,float);d=f-c;n=np.linalg.norm(d);d=d/n;O=[]
    for q in L:
        x=q[0]-c;z=float(x@d);y=x-z*d;m=float(np.linalg.norm(y))+1e-6;R_=r*max(0.,z)/n if z<n+.1 else r*.55
        O.append((c+z*d+y/m*math.sqrt(m*m+R_*R_),)+tuple(q[1:]))
    return [q[:4]+(q[4]*float(sm(mi,mi+.25,np.linalg.norm(q[0]-c))),) for q in O if np.linalg.norm(q[0]-c)>mi]
def fagulha(O,s,Z,T,e,f=1.,n=40,sub=.9,r=.0016):
    """fagulhas subindo da brasa, em caracol"""
    a=_po[:n];u=(T*(.5+.5*a[:,0])+a[:,1])%1;g=a[:,2]*6.28+u*5;q=.02+.20*u*(.4+a[:,3]);P=np.array(e,float)+np.stack([q*np.cos(g),sub*u**1.1*(.5+.6*a[:,0]),q*np.sin(g)],1);return O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(n,r),np.tile(SB([.12,.75,2.6]),(n,1)),2.6*f*(1-u)*np.minimum(1,u*8),None),(W,H))

