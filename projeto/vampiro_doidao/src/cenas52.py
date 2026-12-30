# ================= A BRISA
_pt=np.random.default_rng(2).random((90,4))
VI=lambda *a:np.array(a,float)
SB=np.float32
_v=(np.arange(64)+.5)/64*np.pi;_u=((np.arange(128)+.5)/128-.5)*2*np.pi;_ED=np.stack([np.sin(_v)[:,None]*np.sin(_u)[None],np.cos(_v)[:,None]*np.ones(128)[None],np.sin(_v)[:,None]*np.cos(_u)[None]],-1)
def cor_brisa(d,T,sol=0.,forca=1.):
    y=d[...,1];a=np.arctan2(d[...,0],d[...,2])
    w=y*3.2+.55*np.sin(a*2.+T*.35)+.35*np.sin(a*5.-T*.5+y*4)+.22*np.sin(y*9+T*.7+np.sin(a*3)*2);c=np.stack([.5+.5*np.cos(6.283*(w*.42+q)) for q in(.02,.42,.20)],-1);C_=SB([.46,.13,.36])*c+SB([.13,.025,.085]);b=.5+.5*np.cos(6.283*w*1.7);C_*=(.62+.38*b**2)[...,None];C_*=(1-.55*np.clip(y*1.3-.1,0,1))[...,None]
    k=np.exp(-((y+.02)/.16)**2);C_+=k[...,None]*SB([.42,.20,.52])*.45
    if sol>0: C_+=sol*(np.exp(-np.maximum(y+.1,0)*4.5)[...,None]*SB([.10,.42,1.25])+np.exp(-((a-.5)/.35)**2-((y-.02)/.16)**2)[...,None]*SB([.22,.75,1.6]))
    return C_*forca
def ceu_brisa(sol=0.,forca=1.):
    """céu da viagem: faixas de cor que derretem e giram, estrelas e a claridade do sol chegando"""
    def f(O,Z,cm,T):
        m=(Z>9e5).astype(np.float32)
        if m.max()<1: return O
        R,_=CI.eixos(cm);X=(_rx[::4,::4]-540)/cm.f;Y=-(_ry[::4,::4]-960)/cm.f;d=np.stack([R[0,k]*X+R[1,k]*Y+R[2,k] for k in range(3)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);
        C_=cor_brisa(d,T,sol,1.)
        C_=cv2.resize((C_*forca).astype(np.float32),(W,H));return O*m[...,None]*.9+O*(1-m[...,None])+C_*m[...,None]
    return f
NUVQ=lambda O,Z,cm,T:ceu_sol(O,Z,cm,T,SOLS,1.)
def arde(O,Z,s,T,q='v',f=1.,vel=(0,.5,0),n=70,cab=False,r=.105):
    p=s.pt[q];z=np.array(s.cm.o)*[.001,-.001,.001]-p['peito'];z/=np.linalg.norm(z);S1=CI.fogo(s.cm,None,T,[p[k]+z*.05+VI(0,.04,0) for k in('omE','omD','omE','omD','coE','coD','topo')],vel,n//4,.60,r,CI.LJ,f*.62,chao=False);S1=cv2.resize(S1,(W,H));return O*(1-.70*np.clip(S1.max(2,keepdims=True),0,1))+S1*np.float32([.5,.8,1.15])
CORF=np.float32([[[1.6,.5,.3],[1.,.25,.15]],[[.3,.6,2.2],[.1,.25,1.4]],[[.4,1.6,2.2],[.1,.8,1.5]],[[.6,2.,.5],[.15,1.1,.2]],[[2.,.5,1.8],[1.,.15,1.]]])
def fogos(O,s,Z,T,T0,p,k,vel=6.,n=130,dur=1.5):
    c=CORF[k%5];return CI.faiscas(s.cm,Z,T,T0,p,(0,.22,-.05),n,vel,dur,np.float32([c[0]*.9,c[0]*.65,c[0]*.42,c[1]*.3]),O,k,1.8)

_cam0=cam
def cam(T,K,trem=0.,mao=1.): return _cam0(T,[(*k[:4],k[4]*1.3,k[5]) for k in K],trem,mao)
SEN=VI(0,1.27,.62);BED=VI(0,0,.55)            # olhos dele sentado / beirada da cama
CORI=SB([.8,1.1,1.5])
def vamp(s,T,o,rumo=0.,**kw):
    k=dict(ab=.56,sorri=.35);k.update(kw);k['ab']=k['ab']+.12 if k['ab']<.6 else k['ab'];return s.g3('vampiro',o,T,rumo,.28,**k)
def cor_dia(d,T):
    y=np.clip(d[...,1:2]*1.7+.12,0,1);C_=SB([.30,.95,1.75])*(1-y)**1.6+SB([1.35,.80,.34])*y**.7
    a=np.arctan2(d[...,0],d[...,2]);r=np.hypot(a-.22,d[...,1]-.42);b=.5+.5*np.sin(np.arctan2(d[...,1]-.42,a-.22)*12+T*.5);C_=C_*(1+.16*(b>.5)[...,None]*np.clip(1.4-r,0,1)[...,None])
    return C_
def ceu_dia(q=1.):
    """céu branco de calor: amarelo no horizonte, azul lavado em cima"""
    def f(O,Z,cm,T):
        m=(Z>9e5).astype(np.float32)
        if m.max()<1: return O
        R,_=CI.eixos(cm);X=(_rx[::4,::4]-540)/cm.f;Y=-(_ry[::4,::4]-960)/cm.f;d=np.stack([R[0,k]*X+R[1,k]*Y+R[2,k] for k in range(3)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);C_=cor_dia(d,T);C_=cv2.resize(C_.astype(np.float32),(W,H));return O*(1-m[...,None])+C_*q*m[...,None]
    return f
def tremor(f,T,y0=.45):
    """ar quente que treme"""
    def g(O):
        k=np.clip((_ry/H-y0)*1.6+.35,.15,1)*f;return cv2.remap(O,_rx+k*.42*(4.5*np.sin(_ry*.035-T*9)+2.5*np.sin(_ry*.083-T*15+_rx*.01)),_ry+k*2.*np.sin(_ry*.05-T*11),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    return g
def suor(s,T,O,Z,f=1.,cor=(2.0,1.6,1.1)):
    """gotas que brotam e escorrem"""
    p=s.pt['v'];z=cpos(s)-p['olhos'];z/=np.linalg.norm(z);P=[];I=[];c=p['olhos'];lx=p['lado']
    for i in range(16):
        u=(T*(.45+.25*((i*7)%5)/5)+i*.37)%1.;a=((i*37)%16)/16-.5
        q=c+lx*a*.13+VI(0,.075-.19*u**1.5,0)+z*(.062-.05*abs(a)) if i<9 else p['peito']+lx*a*.26+VI(0,.16-.30*u**1.4,0)+z*.12;P.append(q);I.append(f*.75*min(1,u*6)*min(1,(1-u)*5))
    P=np.array(P);return O+cv2.resize(CI.bolas(s.cm,None,P,np.full(16,.0026),np.tile(SB(cor),(16,1)),np.array(I),None,est=None),(W,H))
LJJ=SB([[.55,1.35,2.3],[.16,.85,2.4],[.06,.45,2.1],[.04,.12,1.0]])
def jato(s,O,Z,T,I,alvo=None,P=None,alc=1.):
    """língua de fogo que sai do ventilador"""
    if I<=.02: return O
    P=VEN if P is None else P;al=s.pt['v']['olhos'] if alvo is None else np.array(alvo,float);d=(al-P)*alc;S1=0
    for k in range(3): S1=S1+CI.fogo(s.cm,None,T*1.5+k*3.1,[P+d*.05+VI(0,.05*(k-1)-.03,0)],tuple(d*(1.30+.22*k)),60,.10,.075+.028*k,LJJ,(4.6-.6*k)*I,chao=False)
    S1=cv2.resize(S1,(W,H));O=lampejo(O,s.cm,P+d*.06,.16*I,(.15,.7,1.9),.06);return O*(1-.80*np.clip(S1.max(2,keepdims=True)*1.2,0,1))+S1*SB([.55,.85,1.15])
def quar(T,K,trem=0.,T0=None,fogo=0.,ri=0.,set_='quarto',merc=1.,ven=True,cama=True,fv_=1.,eng=0.):
    """o quarto. T0 = quando as paredes vão embora"""
    voa=T0 is not None and T>T0-.5;s=S_(T,cam(T,[(*k[:4],k[4]*(1.18 if not(T0 is not None and k[0]>T0+.2) else 1.),k[5]) for k in K],trem),'vazio' if voa else set_,(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=.0;s.est=.0;u=sm(T0+.1,T0+1.2,T) if voa else 0.;ru=set_=='ruina'
    def ceu(O,Z,cm,T_): a=ceu_dia()(O,Z,cm,T_);return a if u<=0 else a*(1-u)+ceu_brisa()(O,Z,cm,T_)*u
    s.p['ceuf']=ceu;s.p['env']=lambda T_:(lambda a:a if u<=0 else a*(1-u)+cor_brisa(_ED,T_)*u)(cor_dia(_ED,T_)*(.62 if ru else .9))
    if voa: s.d+=quintal_(T0,T,cpos(s));s.d+=[(v+SB([0,-9*u*u,14*u,0,0,0,0,0]),m) for v,m in FORA] if u<.98 else []
    if u<.6: s.d+=sol6((3.6,9.5,24.),2.7,ri>.25,T) if ru else sol6((2.9+u,3.65+5*u,12.2),1.35*(1-u*.6),ri>.25,T)
    fl=1+.16*math.sin(T*23)*math.sin(T*9)
    s.am=(.115+.07*u,.105+.055*u,.115+.10*u) if not ru else (.16,.16,.19);s.l=[(nor3((.10,.62,.66)),(11.*(1-u),7.9*(1-u),4.5*(1-u)),.012,1),(nor3((-.55,.65,-.60)),(1.25*u+.02,.92*u+.02,.72*u+.02),.45,1),((-1.35,1.95,-1.5),(2.7,2.15,1.65),.30,0),((1.9,1.5,1.0),(.45,.62,.95),.30,0),(nor3((.85,.25,-.2)),(.40*u,.30*u,1.05*u),.5,1)]
    if ru: s.l[1]=(nor3((-.55,.65,-.60)),(2.6,2.05,1.55),.12,1)
    if fogo>.02: s.l.append((tuple(VEN+VI(-.35,.12,-.05)),(8.6*fogo*fl,3.2*fogo*fl,.60*fogo*fl),.10,0))
    if ven: s.d+=venti_(VEN,T*1300*fv_,-63+0*T,-10+1.5*math.sin(T*31)*fogo,2*math.sin(T*27)*(.3+fogo)+8*math.sin(T*41)*eng,1+.05*eng*math.sin(T*55))
    if not voa and not ru: s.d+=coluna(merc)
    if cama: s.d+=cama_(BED,suja=ru)
    s.fill=(.20,.17,.16);s.ex=.98;s.fog=.0024*(1-u) if not ru else .0008;s.p['quente']=.10*(1-u)
    if not voa and not ru: s.vol=[((.75,2.15,2.45),(-.10,-.62,-.80),(2.6,1.9,1.1),34)];s.p['neb']=.026
    return s
FORA=fora_()
def lamb(s,T,sol=0.,fala=0.,luzp=None,c=(0,0,0),T0=None,ond=1.,nivel=.10):
    """a lagoa da brisa; c = onde a cama está"""
    s.si=0.;s.disco=0.;s.seco=1.;s.via=.5;s.est=.6;s.p['ceuf']=ceu_brisa(sol,1.05);s.p['env']=lambda T_:cor_brisa(_ED,T_,sol,1.5);s.d+=lua5(T,(1.0,23.5,46.),6.0,fala)+cacho_(T)+lagoa_(T,c,nivel,T0,ond);G=[]
    s.d+=termo_(VI(-1.95,-.22+.05*math.sin(T*1.9),2.9+c[2]),GR(T),-8+4*math.sin(T*.7),6*math.sin(T*1.6),1.75)
    for v,m in boiando(T): s.d.append((v+SB([0,2.5,14,0,0,0,0,0]),m))
    s.am=(.060,.050,.085);s.l=[(nor3((.12,.62,.70)),(2.6,2.2,2.7),.03,1),(nor3((-.55,.70,-.62)),(1.75,1.25,1.35),.25,1),(nor3((.9,.25,-.1)),(.25,.95,1.45),.3,1),(nor3((-.9,.15,.3)),(1.35,.35,1.05),.3,1)]
    if luzp: s.l+=luzp
    s.fill=(.17,.14,.22);s.ex=1.0;s.fog=.0010;s.p['neb']=.03;return s
def ef6(s,T,extra=None,c=(0,0,0)):
    def an(O,Z,T_,t_):
        O=fumaca(O,s.cm,Z,T,[VI(-1.2,.4,22.),VI(1.2,.4,22.),VI(0,.4,21.6)],20,3.,.9,(.62,.52,.66),.7,(0,0,-1.),1.8)
        P=(_pt[:,:3]*[13,5.5,15]+np.array([.14*T,.16*T,-c[2]*0])+.25*np.sin(T*.7+_pt[:,3:4]*20)-np.array([0,0,c[2]]))%[13,5.5,15]+[-6.5,.15,-7.+c[2]];cr=SB([[1.4,1.,.3],[.4,1.3,.9],[1.2,.4,1.4]])[np.arange(90)%3];O=O+cv2.resize(CI.bolas(s.cm,Z,P,.008+.013*_pt[:,3],cr,(.12+.6*np.sin(T*1.7+_pt[:,3]*40)**2),None),(W,H));return extra(O,Z) if extra else O
    s.p['antes']=an
def trago(s,T,O,Z,f=1.):
    if 'oB' in s.pt['v']: p=s.pt['v']['oB'];O=lampejo(O,s.cm,p,.10*f*(1+.4*math.sin(T*13)),(.2,.7,1.8),.008);O=fumaca(O,s.cm,Z,T,p,18,.50,.016,(.50,.48,.52),1.0,dur=1.5)
    return O
MESA=dict(me=(-230,640,235),md=(230,640,235),mE='mesa',mD='mesa')
def bafo(T,*ts): return max([sm(a,a+.10,T)*(1-sm(a+b-.25,a+b,T)) for a,b in ts]+[0.])
# ---------------- CENAS
GR=lambda T:np.interp(T,[0,ww('c1','graus')+.4,fv('x1'),v0('x2')-.2,v0('x2')+.4,T_V,v0('v2'),v0('v4'),v0('v5'),fv('v6'),v0('x3')],[44,50,51,52.5,55,55.5,56.5,57.5,58.6,59.,60.])   # a contagem do desafio
T_V=fv('v1')+1.02                 # as paredes vão embora
T_P=v0('c2')-.62                  # a cama cai na lagoa
def QT(t,d,T):   # dia normal: fogo na cara, canta o calor
    fm=d;c=v0('c1');x=v0('x1');xs=ww('x1','sol');xq=ww('x1','quarto');xg=ww('x1','graus');xe=ww('x1','eu',k=1);qt=ww('c1','50');gr=ww('c1','graus');a=v0('n1');ve=ww('n1','ventilador');fo=ww('n1','fogo');ca=ww('n1','cara');S=SEN;ba=math.sin(T*5.2)
    K=[(0,(.30,1.42,-.55),(.02,1.22,.60),9,760,'l'),(.34,(.10,1.28,-.62),(0,1.20,.60),-3,820,'g'),(qt-.05,(-.02,1.26,-.72),(0,1.18,.60),2,820,'l'),(gr+.12,(-.85,1.62,-2.75),(.10,1.12,.9),-6,800,'g'),(x-.08,(-.75,1.55,-2.55),(.10,1.12,.9),-3,830,'l'),(x+.10,(-.25,1.32,-.85),(.05,1.19,.6),4,860,'g'),(xs-.16,(.42,1.52,.35),(.81,1.70,2.4),5,1060,'g'),(xq-.14,(.50,1.54,.55),(.81,1.70,2.4),3,1100,'l'),(xq+.12,(-.95,1.70,.65),(-1.36,1.78,2.28),-6,850,'g'),(xe-.12,(-1.10,1.82,1.05),(-1.36,1.95,2.28),-3,880,'l'),(xe+.10,(.04,1.27,-.42),(0,1.19,.6),4,880,'g'),(fv('x1')+.10,(.02,1.27,-.52),(0,1.19,.6),2,880,'l'),(a-.02,(-.35,1.34,-.85),(.05,1.18,.6),3,840,'g'),(ve,(-.28,1.32,-.80),(.10,1.17,.55),1,860,'l'),(ve+.30,(-.55,1.12,-.70),tuple(VEN),-8,900,'g'),(fo-.12,(-.42,1.13,-.62),tuple(VEN+VI(-.05,0,0)),-5,940,'l'),(fo+.18,(.05,1.30,-1.25),(.25,1.18,.45),6,820,'g'),(ca+.30,(.12,1.28,-1.05),(.10,1.18,.5),2,880,'l'),(fm+.1,(.0,1.27,-.70),(0,1.19,.6),-2,880,'l')]
    I=max(1.*(1-sm(.28,.62,T)),bafo(T,(gr+.10,.9),(fo-.03,1.05)))
    s=quar(T,K,.02+.05*I,fogo=I,ri=fal(T,'c1')+bafo(T,(fo+.1,.8),(xs-.1,.9)),merc=TG(GR(T)),fv_=1.,eng=sm(ve+.35,fo-.05,T)*(T<fo+.1));vira=sm(fo-.06,fo+.06,T)*(1-sm(fo+.75,fo+1.0,T));canta=T<x-.1;xp=bafo(T,(xe-.05,.95))
    vamp(s,T+.3,S,0,modo='senta',boca=max(fal(T,'c1',g=1.2),fal(T,'x1',g=1.05),fal(T,'n1',g=1.)),sorri=.15 if canta else .0,medo=.45*canta+.8*vira+.75*(x-.1<T<a-.2),ab=(.50+.35*(x<T<a-.2) if not vira>.3 else .12) if not canta else .62,sobe=.8*canta,grito=.25*vira,olha=(cpos(s) if not ve+.1<T<fo else VEN) if T<gr or T>x-.3 else VI(-.5,2.1,-2.5),me=tuple(mx((-230,640,235),(-400,250+45*ba,220),sm(c+.2,c+.5,T)*(1-sm(x-.45,x-.1,T))+.9*xp)),md=tuple(mx(mx((230,640,235),(400,250-45*ba,220),sm(c+.2,c+.5,T)*(1-sm(x-.45,x-.1,T))+.9*xp),(150,40,240),max(vira,sm(ve,ve+.2,T)*(1-sm(fo-.2,fo,T))*0))),mE='aberta' if c<T<x-.3 or xp>.3 else 'mesa',mD='aberta' if vira>.3 or c<T<x-.3 or xp>.3 else 'mesa',cab=(-22*vira,-6*canta-10*vira,(9*ba if canta else 4*math.sin(T*1.7))),lat=6*ba*canta-7*vira,incl=2)
    def ex(O,Z,T_,t_):
        O=suor(s,T,O,Z,1.);O=jato(s,O,Z,T,I);O=CI.faiscas(s.cm,Z,T,fo-.02,tuple(VEN+VI(-.1,0,0)),(-1.,.25,.4),70,3.2,.8,CI.LJ,O,3)
        if ve+.45<T<fo+.3: O=fumaca(O,s.cm,Z,T,[VEN+VI(-.08,.05,0)],20,.5,.07,(.13,.11,.11),1.1*sm(ve+.45,fo-.1,T),(-.3,0,0),.7)
        if T>fo+.5: O=fumaca(O,s.cm,Z,T,[s.pt['v']['topo']],14,.45,.045,(.10,.09,.09),1.1*sm(fo+.5,fo+.9,T),dur=1.2)
        return O
    s.p['antes']=ex;s.p['rosto']=tremor(1.+1.2*I,T);s.p['flash']=.75*(1-sm(0,.16,T))**2;s.p['cromo']=.5*pul(T,fo,4)+.4*(1-sm(0,.3,T));s.dof=.05;return s
def QV(t,d,T):   # vampiro fugindo do sol; acende no fogo do ventilador; as paredes vão embora
    T0=T-t;fm=T0+d;a=v0('x2');so=ww('x2','duas');mo=ww('x2','ainda');asd=mo;v=v0('v1');fu=ww('v1','fumar');re=ww('v1','refresca');ac=re+.30;sub=max(0,T-T_V-.9);yy=2.6*sub*sub;B_=BED+VI(0,yy,0);S=SEN+VI(0,yy,0)
    K=[(T0,(-.92,1.66,.70),(-1.36,1.76,2.28),-6,860,'g'),(a+.80,(-1.08,1.80,1.05),(-1.36,1.90,2.28),-2,880,'l'),(a+1.0,(.45,1.35,-.62),(0,1.19,.6),-5,880,'g'),(so-.10,(.36,1.33,-.55),(0,1.20,.6),-3,900,'l'),(so+.12,(.42,1.52,.35),(.81,1.70,2.4),5,1060,'g'),(fv('x2')+.12,(.50,1.54,.60),(.81,1.70,2.4),2,1100,'l'),(v+.02,(-.30,1.28,-.85),(.05,1.18,.6),4,860,'g'),(re-.05,(-.22,1.27,-.80),(.08,1.18,.6),2,880,'l'),(ac-.02,(-.20,1.24,-.95),(.34,1.13,.40),-6,860,'g'),(ac+.30,(-.16,1.24,-.90),(.30,1.14,.40),-4,900,'l'),(T_V-.30,(.05,1.24,-.42),(0,1.19,.6),3,860,'g'),(T_V-.02,(.04,1.24,-.46),(0,1.19,.6),1,880,'l'),(T_V+.38,(1.3,1.9,-3.6),(0,1.3,.9),-8,780,'g'),(T_V+1.0,(1.0,1.5,-3.9),(0,1.8,.9),-3,760,'l'),(fm+.15,(.7,.7,-3.7),(0,4.,.9),7,760,'l')]
    I=bafo(T,(ac-.10,.55))*(T<T_V);s=quar(T,K,.02+.20*sm(T_V-.3,T_V+.2,T),T_V,fogo=I,merc=TG(GR(T)),ri=.6*(so-.1<T<so+1.4),ven=T<T_V+.55,cama=False);s.d+=cama_(B_,0,4*math.sin(T*6)*min(1,sub*2));pega=sm(ac-.32,ac-.02,T)*(1-sm(ac+.26,ac+.5,T));solta=sm(ac+.42,ac+.62,T)*(1-sm(T_V+.35,T_V+.8,T));bk=1 if T>v-.35 else 0
    if T>T_V+.1 and T<T_V+2.2 and T>=T_V+.55: u=T-T_V-.55;s.d+=venti_(VEN+VI(1.2*u,3.2*u*u+.5*u,.4*u),T*500,-63+200*u,120*u,90*u)
    al=cpos(s) if T>so-.3 or T>a+1. else VI(-1.36,1.9,2.2);al=VEN+VI(-.2,-.05,-.1) if pega>.2 else al;al=mx(cpos(s),VI(1.5,3.,2.),sm(T_V-.2,T_V+.15,T)) if T>T_V-.3 else al
    vamp(s,T+.5,S,0,modo='senta',bk=bk,boca=max(fal(T,'x2',g=1.),fal(T,'v1',g=1.),.30*solta),medo=.5*(T<v-.1),sorri=.1*(T>v)+.5*(v<T<ac-.3)+.35*(T>T_V),ab=.46+.45*sm(T_V-.05,T_V+.2,T)*(1-sm(T_V+.9,T_V+1.2,T)),sobe=.6*(T>v)+.4*sm(T_V,T_V+.2,T),olha=al,me=(-230,640,235),md=tuple(mx((230,640,235),(330,330+30*math.sin(T*8),250),bafo(T,(a+.3,1.2),(mo,.9),(fu,.8)))),mE='mesa',mD='aberta' if bafo(T,(a+.3,1.2),(mo,.9),(fu,.8))>.4 else 'mesa',lat=-13*pega+4*math.sin(T*1.1),incl=9*pega,cab=(0,-9*solta,6*math.sin(T*1.4)+8*pega))
    def ex(O,Z,T_,t_):
        O=suor(s,T,O,Z,1.*(T<T_V));O=jato(s,O,Z,T,I,s.pt['v'].get('oB') if T>v else None,alc=1. if T>v else .8)
        if T>ac: O=trago(s,T,O,Z,1.+2.*bafo(T,(ac,.5)))
        if solta>.02: O=fumaca(O,s.cm,Z,T,s.pt['v']['boca']+VI(0,0,-.04),28,.34,.055,(.52,.46,.56),1.4*solta,(-.06,.03,-.6),1.1)
        if T>T_V: O=poeira(s,T,(0,0,.6),T_V,1.1,(.20,.26,.42),1.5,2.4)(O,Z,T,t)
        return O
    s.p['antes']=ex;u_=sm(T_V,T_V+.5,T);s.p['rosto']=tremor(1.*(1-u_),T) if u_<1 else (lambda O:O);s.p['flash']=.9*sm(fm-.16,fm,T)**2;s.p['cromo']=.9*pul(T,T_V,2.5);s.dof=.05*(T<T_V);return s
def cz(T): return -.42*max(0,T-T_P-.2)          # a cama desce o rio
def barco(T,extra=0.):
    """posição da beirada da cama e dos olhos dele, balançando"""
    b=.022*math.sin(T*2.1)+.012*math.sin(T*3.3);c=VI(.10*math.sin(T*.5),-.20+b+extra,cz(T)+.55);return c,c+SEN-BED,2.2*math.sin(T*1.7),1.6*math.sin(T*2.1+1)
def LG(t,d,T):   # cai na lagoa; "que brisa é essa?"
    T0=T-t;fm=T0+d;c=v0('c2');es=ww('c2','essa');u=max(0,T_P-T);y=6.4*u**1.35;im=max(0,T-T_P);am=-.20*math.exp(-im*3.2)*math.sin(im*9)*(im>0);B_,O_,rl,pt_=barco(T,y+am);z0=cz(T)
    K=[(T0,(1.9,6.8,-5.4),(0,5.8,.4),12,620,'l'),(T_P-.10,(1.6,1.5,-4.4),(0,1.2,.5),5,700,'l'),(T_P+.28,(1.1,.75,-3.6),(0,1.0,.4),-5,780,'g'),(c-.06,(.95,.85,-3.3),(0,1.05,.4),-2,800,'l'),(ww('c2','brisa')+.10,(.05,1.18,-1.05),(0,1.10,.4),4,860,'g'),(es-.02,(-.05,1.2,-1.10),(0,1.10,.4),-3,840,'l'),(es+.50,(-1.0,1.9,-8.0),(0,3.6,4.),-5,760,'g'),(fm+.2,(-.5,2.2,-9.0),(0,4.0,4.),2,740,'l')]
    s=S_(T,cam(T,K,.02+.5*pul(T,T_P,6)),'mundo6',(0,1,0),0);lamb(s,T,.12,fal(T,'c2'),None,(0,0,z0),T_P);s.d+=cama_(B_,0,rl+9*math.sin(T*5)*min(1,u*2),pt_);ca=T>c-.12;ba=math.sin(T*4.4)
    vamp(s,T,O_,0,modo='senta',bk=1,me=(-430,60+40*ba,170) if ca else (-420,330+80*math.sin(T*13),180),md=(430,60-40*ba,170) if ca else (420,330-80*math.sin(T*12),180),mE='aberta',mD='aberta',boca=max(fal(T,'c2',g=1.15),.5*(u>0)),sorri=.95 if ca else .1,medo=.7*(u>0),ab=.52 if ca else 1.05,sobe=.8,olha=cpos(s) if ca else None,cab=(0,-5*ca,9*ba*ca),lat=6*ba*ca)
    def ex(O,Z):
        if 0<im<1.6: O=CI.faiscas(s.cm,Z,T,T_P,(0,.15,.6),(0,.95,0),150,5.2,1.5,SB([[1.6,1.35,1.1],[1.3,1.,.8],[.9,.65,.5],[.5,.35,.3]]),O,2,1.6);O=fumaca(O,s.cm,Z,T,[VI(-.9,.2,.3),VI(.9,.2,.3),VI(0,.2,-.2)],24,1.1,.20,(.85,.72,.80),1.5*(1-sm(.3,1.2,im)),dur=.8)
        return trago(s,T,O,Z,.6)
    ef6(s,T,ex,(0,0,z0));s.p['flash']=.9*(1-sm(0,.14,t))**2;s.p['cromo']=.9*pul(T,T_P,5);return s
T_F=fv('v3')+.55                 # o canudo acha o buraco
T_E=T_F+.42                      # o coco estoura
def CO(t,d,T):   # coco gigante gelado: pressa, buraco, estouro
    T0=T-t;fm=T0+d;a=v0('v2');ge=ww('v2','gelado');en=ww('v2','enfiar');v=v0('v3');pr=ww('v3','compreça');bu=ww('v3','buraco');B_,O_,rl,pt_=barco(T);z0=cz(T);D=VI(0,0,z0);ch=sm(T0-.2,a+.55,T);g=T-T_E;inch=sm(T_F,T_E,T)
    C0=mx((2.0,.26,-1.7),(.46,.26+.02*math.sin(T*2.6),.10),ch)+D;tre=.012*math.sin(T*60)*inch;e_=.62*(1+.22*inch);topo=C0+VI(tre,.415*e_*.94,-.0);
    K=[(T0,(1.1,1.0,-3.6),(.3,.85,-.4),8,780,'l'),(a+.05,(.9,1.15,-2.6),(.1,.95,.1),3,820,'g'),(ge-.05,(.75,1.35,-1.45),(.12,.80,.05),-4,820,'l'),(ge+.35,(.70,1.42,-1.25),(.10,.85,.1),-5,860,'g'),(en-.05,(.62,1.40,-1.20),(.08,.88,.12),-2,880,'l'),(en+.30,(-.55,1.20,-1.45),(.05,.98,.15),5,860,'g'),(v-.12,(-.48,1.20,-1.38),(.05,.99,.15),2,880,'l'),(v+.16,(.05,1.30,-1.25),(.02,1.05,.4),-3,880,'g'),(pr+.35,(.05,1.28,-1.15),(.02,1.04,.4),0,900,'l'),(bu-.25,(.80,1.30,-.62),(.40,.68,.12),7,820,'g'),(T_F+.05,(.76,1.24,-.56),(.42,.66,.12),4,860,'l'),(T_E-.10,(.10,1.05,-1.9),(.04,1.0,.2),-3,820,'g'),(T_E+.22,(.25,1.05,-3.6),(.0,1.35,.2),5,760,'g'),(fm+.1,(.10,1.10,-2.9),(0,1.25,.3),-2,780,'l')]
    K=[(k[0],tuple(np.array(k[1])+D),tuple(np.array(k[2])+D),*k[3:]) for k in K]
    s=S_(T,cam(T,K,.015+.10*inch+1.0*pul(T,T_E,3.)),'mundo6',(0,1,0),0);lamb(s,T,.15,0,[(tuple(topo+VI(0,.3,-.2)),(2.2*inch,3.*inch,2.6*inch),.2,0)] if inch>.05 and g<.4 else None,(0,0,z0),T_E if g>0 else None);s.d+=cama_(B_,0,rl,pt_)
    if g<.0: s.d+=coco_(C0+VI(tre,0,0),T*8,4*math.sin(T*1.9)-6,4*math.sin(T*2.3),e_)
    elif g<1.5: s.d+=[(roda(v_,g*500*(1 if k else -1),1.,C0+VI((-1.6 if k else 1.7)*g,(4.2+.8*k)*g-4.9*g*g,-(1.4+k)*g),g*300),m) for k in(0,1) for v_,m in(MEIO[k])]
    busca=sm(en-.1,en+.35,T);err=0. if T>T_F-.06 else 1.;jx=err*(.13*math.sin(T*8.7)+.05*math.sin(T*21)*(T>v));jz=err*.08*math.cos(T*6.9);bate=abs(math.sin(T*8.7))*err;pon=topo+VI(jx,.03+.09*(1-bate) if err else .02-.20*sm(T_F-.06,T_F+.10,T),jz)   # ponta do canudo
    tem=a+1.0<T and g<.05;mao_=pon+VI(.02,.30,.08);upO=(pon-mao_)/np.linalg.norm(pon-mao_) if tem else None;l=loc(O_,0,mao_-VI(0,0,0));mdr=mx((230,640,235),l,sm(a+.95,en+.2,T));gr=sm(T_E-.02,T_E+.05,T)
    if g<.10: vamp(s,T,O_,0,modo='senta',me=(-230,640,235) if T<ge or T>en else (-300,420+30*math.sin(T*9),280),mE='mesa' if T<ge or T>en else 'aberta',md=tuple(mdr),mD='solta',oD='canudo' if tem else None,upO=upO,boca=max(fal(T,'v2',g=1.),fal(T,'v3',g=1.1)),sorri=.75*(T<v)+.0,medo=.55*(T>v),ab=.60 if T<v else .85,sobe=.8,olha=topo if (T>a+.2 and not v-.05<T<bu-.3) else cpos(s),incl=9*busca,cab=(0,0,5*math.sin(T*3)),treme=.35*(T>v)*(g<0),lat=3*math.sin(T*2))
    else: w=g-.10;vamp(s,T,O_+VI(0,.0,.12*sm(0,.2,w)),0,modo='senta',me=(-420,120+60*math.sin(w*17),200),md=(420,120-60*math.sin(w*16),200),mE='aberta',mD='aberta',boca=.8,grito=.55,medo=.6,ab=.15,incl=-14,cab=(0,-14,6*math.sin(w*14)))
    def ex(O,Z):
        if T_F<T<T_E+.05: O=CI.faiscas(s.cm,Z,T,T_F,tuple(topo),(0,1.2,-.1),60,2.6,.7,AGC,O,4)
        if T<T_E: O=fumaca(O,s.cm,Z,T,[C0+VI(-.2,.3,0),C0+VI(.2,.3,0)],16,.25,.07,(.80,.72,.70),.55*ch,(0,-.35,0),1.6)
        if -.02<g<1.7:
            for k in range(4): O=CI.faiscas(s.cm,Z,T,T_E+.12*k,tuple(C0+VI(0,.25,.05)),(0,1.15,.15 if k%2 else -.5),130,6.2-.6*k,1.25,AGC,O,k,1.25)
            c_=sm(0,.06,g)*(1-sm(.45,1.05,g));P=np.stack([C0+VI((_pt[i,0]-.5)*(.35+1.6*g),.1+3.4*_pt[i,1]*min(1,g*4)-2.6*g*g*_pt[i,2],(_pt[i,3]-.5)*(.4+1.4*g)) for i in range(90)]);O=O+cv2.resize(CI.bolas(s.cm,Z,P,.05+.10*_pt[:,2],np.tile(SB([.95,.80,.66]),(90,1)),.32*c_*(.4+_pt[:,3]),None),(W,H));O=fumaca(O,s.cm,Z,T,[C0+VI(0,.5,0),C0+VI(-.4,.3,0),C0+VI(.4,.3,0)],26,1.6,.24,(.90,.82,.80),1.5*c_,(0,0,-.5),.7)
        return O
    ef6(s,T,ex,(0,0,z0));s.dof=.05*(g<0);s.p['cromo']=.9*pul(T,T_E,4);s.p['flash']=.55*pul(T,T_E,10)
    def lente(O):   # respingos na lente
        if g<.12 or g>2.2: return O
        r=_pt[:26];m=np.zeros((H//4,W//4),np.float32)
        for i,q in enumerate(r): cv2.circle(m,(int(q[0]*W/4),int((q[1]+.05*max(0,g-.3)*q[2]*3)*H/4)),int(3+15*q[3]**2),1.,-1)
        m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.6),(W,H))*sm(.12,.2,g)*(1-sm(1.2,2.2,g));gx=cv2.Sobel(m,5,1,0,ksize=5);gy=cv2.Sobel(m,5,0,1,ksize=5);O=cv2.remap(O,np.clip(_rx+gx*260,0,W-1),np.clip(_ry+gy*260,0,H-1),cv2.INTER_LINEAR);return O*(1+.10*m[...,None])+np.maximum(0,-gy-gx*.5)[...,None]*SB([.30,.28,.26])*1.2
    s.p['rosto']=lente;return s
AGC=SB([[1.7,1.45,1.2],[1.3,1.02,.80],[.85,.62,.48],[.45,.32,.26]])
def _metades():
    R=[[],[]]
    for v,m in coco_((0,0,0),e=.62):
        x=v[...,0].mean(1)
        for k in(0,1): q=(x<0) if k else (x>=0);R[k].append((v[q],m)) if q.any() else None
    return R
MEIO=_metades()
def pinga(s,T,O,Z):
    k=(T*2.2)%1;P=np.stack([s.pt['v'][q]+VI(0,-.05-.6*((k+i*.27)%1)**1.6,-.05) for i,q in enumerate(('orE','orD','omE','omD','mL','mR'))]);return suor(s,T*1.7,O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(6,.010),np.tile(SB([2.0,1.5,.9]),(6,1)),np.full(6,.8),None,est=None),(W,H)),Z,1.3)
def MO(t,d,T):   # encharcado; depois sente o cheiro e flutua cantando
    T0=T-t;fm=T0+d;a=v0('v4');di=ww('v4','direito');to=ww('v4','todo');c=v0('c3');ch=ww('c3','churrasco');v=v0('v5');cu=ww('v5','churrasco');B_,O0,rl,pt_=barco(T);z0=cz(T);D=VI(0,0,z0);so=sm(c-.35,c+.55,T);b=math.sin(T*2.4);O_=O0+VI(.10*math.sin(T*1.1)*so,(.78+.10*b)*so,-.25*so)
    K=[(T0,(.45,1.25,-1.25),(0,1.08,.4),6,840,'l'),(a+.05,(.20,1.22,-.95),(0,1.10,.4),3,860,'g'),(to-.12,(.08,1.20,-.85),(0,1.10,.4),0,880,'l'),(to+.18,(-.24,1.18,-.62),(0,1.10,.4),-5,900,'g'),(c-.42,(-.20,1.20,-.60),(0,1.12,.4),-2,920,'l'),(c+.12,(.9,1.5,-3.1),(0,1.75,.1),-9,760,'g'),(ch-.05,(-.9,1.75,-3.2),(0,1.8,.1),6,770,'l'),(ch+.40,(-.10,1.95,-1.55),(0,1.88,.1),-4,840,'g'),(v-.10,(.12,1.95,-1.45),(0,1.88,.1),3,860,'l'),(v+.16,(.02,1.92,-1.02),(0,1.86,.1),0,880,'g'),(fm,(.0,1.92,-.78),(0,1.87,.1),-1,960,'l')]
    K=[(k[0],tuple(np.array(k[1])+D),tuple(np.array(k[2])+D),*k[3:]) for k in K]
    s=S_(T,cam(T,K,.015),'mundo6',(0,1,0),0);can=sm(c-.1,c+.2,T)*(1-sm(v-.2,v,T));lamb(s,T,.15,fal(T,'c3'),None,(0,0,z0));s.d+=cama_(B_,0,rl,pt_);fr=sm(v+.05,v+.25,T);G=[]
    if so>.02:
        for k in range(12):
            an=k*6.283/12+T*(.8*(1-fr)+.02);r=1.05+.35*(k%3);p=O_+VI(r*math.cos(an),-.35+.55*(k%4)/2+.12*math.sin(T*2+k),r*math.sin(an)*.8+.15);e=min(1.,so*1.6);s.d+=espeto_(p,T*60+k*50,25*math.sin(T*2+k)+20,.80*e) if np.linalg.norm(p-cpos(s))>1.15 else []
        px=VI(.9,.12,.9+z0);s.d+=patinho((px[0]-1.9*(T-c)*.35,.10,px[2]-2.2),-70,.9,6*math.sin(T*7))
    vamp(s,T,O_,0,modo='senta' if so<.12 else 'boia',arf=-14*so*(1-fr) if so>=.12 else 0.,rol=9*b*so*(1-fr) if so>=.12 else 0.,me=tuple(mx((-230,640,235),(-420,130+60*b,180),so)),md=tuple(mx((230,640,235),(420,130-60*b,180),so)),mE='aberta' if so>.3 else 'mesa',mD='aberta' if so>.3 else 'mesa',boca=max(fal(T,'v4',g=1.),fal(T,'c3',g=1.15),fal(T,'v5',g=1.)),sorri=.95*can+.15*(T>to)*(T<c),ab=(.44 if T<c-.3 else .40)+.65*fr,sobe=.35+.5*so,medo=.55*fr,olha=cpos(s) if so<.05 or fr>.1 else cpos(s)+VI(0,.35,0),cab=(0,-8*can,8*b*can+5*math.sin(T*1.3)*(1-so)))
    def ex(O,Z):
        O=pinga(s,T,O,Z) if so<.4 else O
        if so>.05:   # fio de cheiro que entra no nariz
            u=np.linspace(0,1,70);nz_=s.pt['v']['boca']+VI(0,.035,-.03);P=np.stack([nz_[0]+(1-u)*(2.6+.0*u)*np.cos(u*2.2)+.16*np.sin(u*14-T*5)*(1-u),nz_[1]-(1-u)*.55+.20*np.sin(u*9-T*4)*(1-u),nz_[2]-.25*(1-u)+.8*(1-u)**2],1);O=O+cv2.resize(CI.bolas(s.cm,Z,P,.045*(1.15-u),np.tile(SB([.35,.85,1.45]),(70,1)),.30*so*(1-fr)*np.minimum(1,u*6)*(.55+.45*np.sin(u*30-T*12)),None),(W,H))
        if fr>.1: O=fumaca(O,s.cm,Z,T,[s.pt['v']['omE'],s.pt['v']['omD'],s.pt['v']['topo']],20,.6,.06,(.12,.10,.12),1.2*fr,dur=1.1)
        return O
    ef6(s,T,ex,(0,0,z0));s.dof=.05
    fo_=.75*so*(1-fr)
    def der(O):
        if fo_<.02: return O
        yy=_ry/H;w=9*fo_;O=cv2.remap(O,_rx+w*np.sin(yy*15+T*3.2)+.6*w*np.sin(yy*31-T*4),_ry+w*np.sin(_rx/W*11+T*2.6),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);r=np.hypot((_rx-540)/540,(_ry-900)/960);l=O.mean(2,keepdims=True);h=6.283*(r*.55-T*.55);tn=np.stack([1+.55*np.cos(h+k*2.094) for k in range(3)],-1).astype(np.float32);m=np.clip(r*1.25-.42,0,1)[...,None]*.75*fo_;return O*(1-m)+(O*.45+l*.75)*tn*m
    s.p['rosto']=der;s.p['cromo']=.4*so*(1-fr)+.8*pul(T,cu,3)*0;s.p['flash']=.8*sm(fm-.07,fm,T);return s
T_B=fv('x3')+.05                 # explosão
def AC(t,d,T):   # volta seco: o churrasco é ele
    T0=T-t;fm=T0+d;a=v0('v6');en=ww('v6','então');er=ww('v6','era');S=SEN;ab_=sm(fv('v6')+.02,fv('v6')+.15,T);inc=sm(fv('v6')+.1,T_B,T);x=v0('x3')
    K=[(T0,(.0,1.27,-.50),(0,1.19,.6),0,960,'l'),(T0+.18,(.85,1.55,-1.95),(.05,1.10,.6),-7,820,'g'),(a+.35,(.70,1.50,-1.75),(.05,1.12,.6),-3,840,'l'),(en-.12,(.62,1.48,-1.65),(.05,1.12,.6),-2,850,'l'),(en+.16,(.06,1.26,-.72),(0,1.17,.6),3,860,'g'),(fv('v6'),(.04,1.26,-.62),(0,1.18,.6),1,900,'l'),(fv('v6')+.18,(-.95,1.72,.65),(-1.36,1.86,2.28),-8,860,'g'),(x-.06,(-1.14,1.90,1.20),(-1.36,2.02,2.28),-3,900,'l'),(x+.12,(.05,1.27,-.58),(0,1.18,.6),5,880,'g'),(fm,(.02,1.25,-.20),(0,1.17,.6),-3,960,'l')]
    s=quar(T,K,.03+.25*pul(t,0,6)+.35*inc,fogo=.9,merc=TG(GR(T)),fv_=1+2.*inc);w1=max(0,1-abs(T-(en-.30))/.10);y=S
    s.l.append(((.0,1.5,.2),(3.0*(1+.2*math.sin(T*17)),1.4,.40),.3,0));olh=S+VI(.3,-.3,-.2) if a+.2<T<en-.15 else VI(-1.36,1.95,2.2) if fv('v6')-.02<T<x-.05 else cpos(s)
    vamp(s,T,S,0,modo='senta',bk=1,queim=1,ab=(.46+.6*ab_)*(1-.9*w1),boca=max(fal(T,'v6',g=.95),fal(T,'x3',g=1.3)),grito=.5*(T>x),sorri=.0 if T<en else .30*(1-ab_),medo=.8*ab_,olha=olh,sobe=.5*(T>en),cab=(0,0,6*math.sin(T*1.1)),**(MESA if T<x-.1 else dict(me=(-400,190+60*math.sin(T*23),210),md=(400,190-60*math.sin(T*22),210),mE='aberta',mD='aberta')))
    def ex(O,Z,T_,t_):
        O=arde(O,Z,s,T,f=4.2,vel=(0,.55,.1),n=120,r=.062);O=jato(s,O,Z,T,.55+.9*inc);O=fumaca(O,s.cm,Z,T,[s.pt['v']['topo'],s.pt['v']['omD']],20,.9,.07,(.07,.06,.06),1.,dur=1.2)
        if inc>.1:
            for k in range(5): O=CI.faiscas(s.cm,Z,T,fv('v6')+.02+.11*k,tuple(VEN),(-.3,.8,-.6),46,2.6,.5,CI.LJ,O,k)
            O=lampejo(O,s.cm,VEN,.9*inc**3,(.5,1.2,2.2),.12)
        return O
    s.p['antes']=ex;s.p['rosto']=tremor(1.6,T);s.p['flash']=.8*(1-sm(0,.10,t))**2+1.*sm(fm-.05,fm,T);s.p['cromo']=.9*pul(t,0,5)+.8*inc;return s
def tl(T): u=T-T_B;return min(u,.16)+.24*max(0,min(u,1.05)-.16)+max(0,u-1.05)*1.1
def EX(t,d,T):   # EXPLOSÃO vista de fora: as paredes abrem e ele voa sentado na cama
    T0=T-t;fm=T0+d;u=tl(T);B_=BED+VI(-.15*u,2.6*u-2.1*u*u,-1.9*u);S=B_+SEN-BED
    K=[(T0,(.3,1.4,-3.2),(.1,1.3,.5),-9,760,'l'),(T0+.16,(.7,.75,-6.2),(0,1.6,.4),6,720,'g'),(T0+1.0,(-.6,.95,-5.7),(0,1.75,.2),11,780,'l'),(fm,(-.2,1.2,-5.9),(0,1.9,0),-3,740,'g')]
    s=quar(T,K,.25+1.1*pul(t,0,3.2),fogo=0,set_='ruina',ven=False,cama=False,ri=1.);s.l+=[((.5,1.4,-.2),tuple(np.array((9.,4.4,1.5))*math.exp(-t*3.8)),.5,0)];s.d+=cama_(B_,20*u,14*u,-16*u)
    for k,(vs,p,d_) in enumerate(PEC):   # cada pedaço para fora
        if vs[0][1]==CIM or (vs[0][1]==BAI and p[1]<.3): continue
        q=p-VI(.4,1.0,.1);r=np.linalg.norm(q)+.3;w=q/r*(6.2/(.6+.45*r));h=((k*53)%17/17-.5);P=p+w*u*1.5+VI(h*1.2,1.6+1.2*((k*29)%13)/13,0)*u+VI(0,-3.6*u*u,0)
        if P[1]<-.5 or np.linalg.norm(P-cpos(s))<1.3: continue
        s.d+=[(roda(v,420*h*u,1.,P,520*h*u,380*((k*29)%13/13-.5)*u),m) for v,m in vs]
    s.d+=venti_(VEN+VI(1.0*u,3.6*u-2.4*u*u,-3.6*u),T*900,-63+500*u,320*u,200*u)
    s.g3('vampiro',S,T,0,.35,modo='senta',queim=1,rol=14*u,arf=-16*u,grito=.7,medo=.9,ab=1.15,me=(-430,60+90*math.sin(u*13),150),md=(440,40+90*math.sin(u*14),140),mE='aberta',mD='aberta')
    def ex(O,Z,T_,t_):
        c=VI(.6,1.1,-.1);O=lampejo(O,s.cm,c,1.0*math.exp(-t*8),(.3,1.1,2.4),.30)
        for j in range(3): O=O+cv2.resize(CI.fogo(s.cm,Z,u*1.6+j,[c+VI(.9*(j-1),-.6+.4*j,.3)],(0,1.4,-.4),70,1.3,.42,LJJ,2.0*math.exp(-u*3.4),chao=False),(W,H))
        O=fumaca(O,s.cm,Z,u*1.4,[c+VI(0,.4,.6),c+VI(-1.2,.2,.6)],34,3.2,.50,(.10,.09,.09),1.1*sm(.05,.3,u),(.2,.3,-.4),1.7);O=CI.faiscas(s.cm,Z,u,0.,c,(0,.6,-.6),130,8.,1.0,CI.LJ*.6,O,1,1.5)
        for k_ in range(5): O=fogos(O,s,Z,u,.05+k_*.07,c+VI(-1.6+.8*k_,2.2+.5*(k_%3),.4),k_,3.8,70,1.1)
        return O
    s.p['antes']=ex;s.p['flash']=1.*math.exp(-t*13.);s.p['cromo']=1.6*math.exp(-t*2.4);return s
def FI(t,d,T):   # sem parede, tostado: fumo outro ou compro um ar?
    T0=T-t;fm=T0+d;x=v0('x4');xs=ww('x4','sol');xm=ww('x4','morri');c=v0('c4');ou=ww('c4','ou');co=ww('c4','compro');ar=ww('c4','ar');S=SEN;ba=math.sin(T*4.2);qd=T0+.42;q=max(0,qd-T);B_=BED+VI(0,3.4*q**1.3,0);S=SEN+VI(0,3.4*q**1.3-.05*pul(T,qd,6)*math.sin((T-qd)*30)*(T>qd),0);fi=sm(fm-.34,fm-.04,T)
    K=[(T0,(-.5,1.3,-3.9),(0,1.25,.6),7,760,'l'),(qd+.05,(-.35,1.2,-3.1),(0,1.1,.6),-3,780,'l'),(x-.05,(-.32,1.22,-2.9),(0,1.1,.6),-2,790,'l'),(x+.14,(-.20,1.22,-.95),(.02,1.16,.6),-4,860,'g'),(xs-.12,(-.16,1.21,-.88),(.03,1.17,.6),-2,870,'l'),(xs+.12,(-.55,1.05,-1.7),(.5,1.75,2.4),6,780,'g'),(xm-.22,(-.45,1.06,-1.6),(.5,1.75,2.4),3,800,'l'),(xm-.02,(.02,1.27,-.80),(0,1.18,.6),2,880,'g'),(c-.06,(.0,1.27,-.86),(0,1.17,.6),0,880,'l'),(c+.20,(.10,1.26,-1.05),(0,1.14,.6),4,860,'g'),(ou-.08,(.02,1.27,-.95),(0,1.15,.6),-2,880,'l'),(ou+.25,(.9,2.0,-4.4),(.2,1.7,2.),-5,780,'g'),(co+.45,(.6,1.9,-4.2),(.2,1.7,2.),-2,790,'l'),(ar+.05,(-.06,1.26,-.95),(0,1.17,.6),3,880,'g'),(fm,(.22,1.36,-.62),(.02,1.21,.6),7,800,'l')]
    s=quar(T,K,.02+.3*pul(T,qd,6),fogo=.6*fi,set_='ruina',ri=fal(T,'c4')+.5*(T<c),ven=False,cama=False);s.d+=cama_(B_,suja=True);ca=T>c-.1;ve=min(1,max(0,(T-T0-.65)/.35));yv=3.2*(1-ve*ve)
    s.d+=venti_(VEN+VI(0,yv+.04*abs(math.sin(min(1,max(0,T-T0-1.0)*2.5)*3.14)),0),T*(300+900*fi),-63,-10,9*math.sin(T*11)*(T<c)+6);s.d.append((caixa((1.05,0,-.25),(1.47,.60,.15),CARV,.7,so=True),CARV))
    vamp(s,T,S,0,modo='senta',queim=1,bk=1,ab=.46 if T>qd+.4 else 1.1,boca=max(fal(T,'x4',g=1.),fal(T,'c4',g=1.2)),sorri=.9 if ca else .1,medo=.6*(T<qd+.3),sobe=.8*ca,olha=VI(1.6,3.2,-.4) if x+.1<T<xm-.05 else cpos(s),me=tuple(mx((-230,640,235),(-390,210-50*ba,230),sm(c-.1,c+.2,T))),md=tuple(mx((230,640,235),(390,210+50*ba,230),sm(c-.1,c+.2,T))),mE='aberta' if ca else 'mesa',mD='aberta' if ca else 'mesa',cab=(0,0,8*ba*ca),lat=6*ba*ca)
    def ex(O,Z,T_,t_):
        O=fumaca(O,s.cm,Z,T,[s.pt['v']['topo'],VI(-1.7,.4,1.8),VI(1.6,.3,2.1),VI(-.8,.3,2.3)],30,1.6,.12,(.12,.11,.11),1.,dur=1.8);O=poeira(s,T,(0,0,.6),qd,1.1,(.30,.30,.32),1.3,1.6)(O,Z,T,t);O=trago(s,T,O,Z,.8);O=suor(s,T,O,Z,.8);return jato(s,O,Z,T,1.3*fi,mx(s.pt['v']['olhos'],cpos(s),.55))
    s.p['antes']=ex;s.p['rosto']=tremor(1.2,T);s.p['flash']=.5*(1-sm(0,.2,t))**2+.70*sm(fm-.10,fm,T)**2;s.p['cromo']=.5*pul(T,qd,4);return s
CENAS=[(0,QT),(v0('x2')-.20,QV),(T_V+1.62,LG),(v0('v2')-.42,CO),(v0('v4')-.32,MO),(fv('v5')+.10,AC),(T_B,EX),(T_B+1.55,FI)]
CENAS=[(round(math.ceil(a*FPS-1e-6)/FPS,5),f_) for a,f_ in CENAS]
cama_((0,0,0));venti_((0,0,0),0);espeto_((0,0,0));C3.pronto()
