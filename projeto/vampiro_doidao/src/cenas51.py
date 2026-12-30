# ================= A BRISA
_pt=np.random.default_rng(2).random((90,4))
VI=lambda *a:np.array(a,float)
SB=np.float32
def ceu_brisa(sol=0.,forca=1.):
    """céu da viagem: faixas de cor que derretem e giram, estrelas e a claridade do sol chegando"""
    def f(O,Z,cm,T):
        m=(Z>9e5).astype(np.float32)
        if m.max()<1: return O
        R,_=CI.eixos(cm);X=(_rx[::4,::4]-540)/cm.f;Y=-(_ry[::4,::4]-960)/cm.f;d=np.stack([R[0,k]*X+R[1,k]*Y+R[2,k] for k in range(3)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);y=d[...,1];a=np.arctan2(d[...,0],d[...,2])
        w=y*3.2+.55*np.sin(a*2.+T*.35)+.35*np.sin(a*5.-T*.5+y*4)+.22*np.sin(y*9+T*.7+np.sin(a*3)*2);c=np.stack([.5+.5*np.cos(6.283*(w*.42+q)) for q in(.02,.42,.20)],-1);C_=SB([.46,.13,.36])*c+SB([.13,.025,.085]);b=.5+.5*np.cos(6.283*w*1.7);C_*=(.62+.38*b**2)[...,None];C_*=(1-.55*np.clip(y*1.3-.1,0,1))[...,None]
        k=np.exp(-((y+.02)/.16)**2);C_+=k[...,None]*SB([.42,.20,.52])*.45
        if sol>0: C_+=sol*(np.exp(-np.maximum(y+.1,0)*4.5)[...,None]*SB([.10,.42,1.25])+np.exp(-((a-.5)/.35)**2-((y-.02)/.16)**2)[...,None]*SB([.22,.75,1.6]))
        C_=cv2.resize((C_*forca).astype(np.float32),(W,H));return O*m[...,None]*.9+O*(1-m[...,None])+C_*m[...,None]
    return f
NUVQ=lambda O,Z,cm,T:ceu_sol(O,Z,cm,T,SOLS,1.)
def br_(T,K,trem=0.,sol=0.,q=.0,luzp=None,fala=0.,ch=None,tr=True):
    """o mundo da brisa. q = quanto do beck gigante já queimou"""
    s=S_(T,cam(T,K,trem),'mundo',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=.5;s.est=.5;s.p['ceuf']=ceu_brisa(sol);fl=1+.10*math.sin(T*9)*math.sin(T*5.3)
    D,pb=beck_(q);s.d+=D+telas5(T)+lua5(T,(-2.4,16.8,15.),3.5,fala)+boiando(T);s.pb=pb
    s.am=(.085,.055,.115);s.l=[(nor3((-.45,.75,-.62)),(1.75,1.35,1.62),.06,1),(nor3((.85,.30,.35)),(.35,1.05,1.55),.2,1),(nor3((-.8,.25,.5)),(1.25,.30,.95),.2,1),(tuple(pb+VI(0,-.1,-.5)),(3.4*fl,1.4*fl,.40*fl),.2,0),((-2.2,2.2,-.6),(1.5,1.0,.45),.13,0),((3.3,2.2,-1.1),(1.5,1.0,.45),.13,0)]
    if luzp: s.l+=luzp
    s.fill=(.30+.25*sol,.20+.14*sol,.34);s.ex=1.0;s.fog=.0010;s.p['neb']=.014;s.p['esp']=.7;s.vol=[(tuple(pb),None,(1.6*fl,.6*fl,.15*fl),0)]
    ch=ch or (0.,0.,0.)
    for i in range(3): s.d+=[] if ch[i] is None else folha(i,ch[i])
    if tr and (ch[2] or 0)<=0: s.d+=cadeado(0.)
    s.d+=cascas();return s
def ef(s,T,extra=None,pistas=True):
    """fumaça do beck gigante, vaga-lumes e as pistas nos pés das portas"""
    def an(O,Z,T_,t_):
        O=fumaca(O,s.cm,Z,T,s.pb+VI(0,.1,0),20,2.6,.30,(.34,.27,.36),.85,(-.6,0,-.2),2.4)
        P=(_pt[:,:3]*[11,4.5,9]+np.array([.12*T,.10*T,0])+.2*np.sin(T*.7+_pt[:,3:4]*20))%[11,4.5,9]+[-5.5,.1,-5.5];c=np.float32([[1.3,.9,.3],[.4,1.2,.8],[1.1,.4,1.3]])[(np.arange(90)%3)];O=O+cv2.resize(CI.bolas(s.cm,Z,P,.006+.010*_pt[:,3],c,(.10+.5*np.sin(T*1.7+_pt[:,3]*40)**2),None),(W,H))
        if pistas:
            ve=lambda p:(lambda x,y,z:z>.3 and 0<=x<W and 0<=y<H and Z[int(y),int(x)]>z*1000-260)(*pj1(s.cm,p))
            for k in range(3): O=O if not ve((PX[0]-.3+.3*k,.10,ZP-.12)) else CI.faiscas(s.cm,Z,T%1.2,.1+k*.36,(PX[0]-.3+.3*k,.05,ZP-.12),(0,.6,-.5),26,1.5,.45,CI.LJ,O,k+int(T/1.2)*3)
            u=(T*1.6)%1.;P=np.array([(PX[1]-.3+.2*k,max(.02,.14-.0*k)*1.,ZP-.14) for k in range(4)]);O=O+cv2.resize(CI.bolas(s.cm,Z,P-[0,.12,0],np.full(4,.03+.03*u),np.tile(np.float32([1.6,1.2,.5]),(4,1)),np.full(4,.5*(1-u)),None),(W,H))
        return extra(O,Z) if extra else O
    s.p['antes']=an
SOF=VI(0,0,.85);SEN=VI(0,1.21,.62)   # sofá e olhos dele sentado
def arde(O,Z,s,T,q='v',f=1.,vel=(0,.5,0),n=70,cab=False,r=.105):
    p=s.pt[q];z=np.array(s.cm.o)*[.001,-.001,.001]-p['peito'];z/=np.linalg.norm(z);S1=CI.fogo(s.cm,None,T,[p[k]+z*.05+VI(0,.04,0) for k in('omE','omD','omE','omD','coE','coD','topo')],vel,n//4,.60,r,CI.LJ,f*.62,chao=False);S1=cv2.resize(S1,(W,H));return O*(1-.38*np.clip(S1.max(2,keepdims=True),0,1))+S1*np.float32([.8,1.1,1.5])
def vamp(s,T,o,rumo=0.,**kw):
    k=dict(ab=.56,sorri=.35,capa=1);k.update(kw);k['ab']=k['ab']+.12 if k['ab']<.6 else k['ab'];k['bk']=k.get('bk',0 if k.get('queim') else 1);return s.g3('vampiro',o,T,rumo,.28,**k)
def ruiva(s,T,o,rumo=0.,**kw):
    k=dict(ab=1.,sorri=.5,me=(-235,760,70),md=(235,760,70));k.update(kw);return s.g3('cacadora',o,T+.4,rumo,.30,**k)
def quin(T,K,trem=0.,T0=None):
    voa=T0 is not None and T>T0-.5;s=S_(T,cam(T,K,trem),'vazio' if voa else 'quintal',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=.8;s.est=.6;u=sm(T0+.1,T0+1.2,T) if voa else 0.
    def ceu(O,Z,cm,T_):
        a=NUVQ(O,Z,cm,T_);return a if u<=0 else a*(1-u)+ceu_brisa()(O,Z,cm,T_)*u
    s.p['ceuf']=ceu
    if voa: s.d+=quintal_(T0,T,cpos(s))
    s.am=(.040,.050,.080);s.l=[(nor3((-.5,.8,-.55)),(.62,.80,1.25),.04,1),((2.7,3.2,1.6),(4.6,3.1,1.5),.15,0),((-1.6,2.3,.9),(2.2,1.45,.62),.35,0),((1.2,2.35,-.4),(1.9,1.2,.55),.35,0),(nor3((.7,.3,.6)),(.40,.55,.95),.2,1)]
    s.fill=(.17,.17,.25);s.ex=1.05;s.fog=.0012;s.pl=[lua((.20,.46,.86),.085)];s.p['neb']=.02;s.vol=[((2.7,3.3,2.2),(0,-1,0),(1.8,1.2,.55),48)];return s
FT=lambda s,q='D':s.pt['v']['o'+q]
def trago(s,T,O,Z,f=1.,q='B'):
    """ponta acesa e fio de fumaça"""
    if 'o'+q in s.pt['v']: p=s.pt['v']['o'+q];O=lampejo(O,s.cm,p,.10*f*(1+.4*math.sin(T*13)),(.2,.7,1.8),.008);O=fumaca(O,s.cm,Z,T,p,18,.50,.016,(.50,.48,.52),1.0,dur=1.5)
    return O
T_V=ww('n1','foi')-.12          # o quintal começa a ir embora
T_P=v0('c1')-.50                # o sofá pousa
def QU(t,d,T):   # quintal de noite; ele traga; o quintal vai embora
    a=v0('n1');q1=ww('n1','quintal');e=ww('n1','e');fm=d;q2=ww('n1','quintal',k=1);pux=1-sm(.30,.62,T);sop=sm(.45,.75,T)*(1-sm(a+1.0,a+1.5,T));so=max(0,T-T_V-.95)
    so_y=3.4*so*so;S=SOF+VI(0,so_y,0);O_=SEN+VI(0,so_y,0)
    K=[(0,(.10,1.13,-.02),(.03,1.15,.6),-8,1000,'l'),(.42,(.05,1.14,-.22),(0,1.15,.6),-3,930,'l'),(q1-.22,(-.10,1.18,-.40),(0,1.14,.6),2,900,'l'),(q1+.14,(-1.5,1.35,-3.1),(.15,.95,.9),7,900,'g'),(e+.05,(-1.0,1.25,-3.0),(.15,1.0,.9),3,940,'l'),(e+.36,(.22,1.18,-.42),(.0,1.16,.6),-6,900,'g'),(T_V-.05,(.16,1.18,-.50),(.0,1.15,.6),-2,920,'l'),(T_V+.32,(1.7,2.1,-3.5),(0,1.2,.9),-10,800,'g'),(T_V+.95,(1.3,1.6,-3.9),(0,1.7,.9),-4,780,'l'),(fm+.2,(.9,.6,-3.6),(0,3.6,.9),8,780,'l')]
    s=quin(T,K,.03+.22*sm(T_V-.3,T_V+.2,T),T_V);s.d+=sofa_(S,0,5*math.sin(T*7)*min(1,so*2));s.d+=patinho((-1.05,0,-.35),30,.55) if T<T_V+.2 else patinho((-1.05,2.5*(T-T_V-.2)**2,-.35),30+200*(T-T_V-.2),.55)
    bd=(62,118,150);mo=mx((235,600,250),(75,225,175),1-sm(.28,.70,T));olh=cpos(s) if T<T_V-.4 else mx(cpos(s),VI(1.5,3.,2.),sm(T_V-.35,T_V+.1,T)*(1-sm(T_V+.6,T_V+.9,T)))
    vamp(s,T+.5,O_,0,modo='senta',oD='isqa' if T<.26 else 'isq' if T<.8 else None,md=tuple(mo),me=(-230,612,235),mE='mesa',mD='solta' if T>.6 else 'mesa',boca=max(fal(T,'n1',g=1.05),.28*sop*(T<a)),sorri=.55 if T>q1 else .2,ab=.46+.16*sm(T_V-.1,T_V+.2,T),sobe=.7*(q1<T<e)+.8*sm(T_V,T_V+.3,T),olha=olh,cab=(0,-7*sop*(T<a+.4),6*math.sin(T*1.3)),lat=5*math.sin(T*1.1),incl=-4);s.dof=.10
    def ex(O,Z,T_,t_):
        O=trago(s,T,O,Z,1.+2.6*pux)
        if T<.26: O=lampejo(O,s.cm,s.pt['v']['oL'],.13*(1+.2*math.sin(T*40)),(.3,.9,2.),.02)
        if T<a+1.7: O=fumaca(O,s.cm,Z,T,s.pt['v']['boca']+VI(0,0,-.04),26,.34,.050,(.42,.40,.46),1.25*sm(.42,.75,T)*(1-sm(a+.9,a+1.7,T)),(-.10,.02,-.55),1.1)
        if T>T_V: O=poeira(s,T,(0,0,.6),T_V,1.1,(.20,.16,.24),1.5,2.2)(O,Z,T,t)
        return O
    s.p['antes']=ex;s.p['flash']=.25*(1-sm(0,.10,T))+.9*sm(fm-.16,fm,T)**2;s.p['cromo']=.9*pul(T,T_V,2.5);return s
def CH(t,d,T):   # o sofá cai do céu e pousa; ele canta; a câmera mostra o mundo
    T0=T-t;c=v0('c1');bz=ww('c1','brisa');es=ww('c1','essa?'.strip('?'));u=max(0,T_P-T);y=6.2*u**1.35*(1 if u>0 else 0);P=VI(0,0,-.2);imp=max(0,T-T_P);am=.16*math.exp(-imp*7)*math.sin(imp*26)*(imp>0);S=P+VI(0,y+max(0,am)*.5,0);O_=SEN-SOF+P+VI(0,y+am*.35,0)
    K=[(T0,(1.7,6.5,-5.6),(0,5.6,0),14,640,'l'),(T_P-.12,(1.5,1.7,-4.6),(0,1.5,0),5,700,'l'),(T_P+.25,(.9,.55,-3.5),(0,1.1,0),-6,800,'g'),(c-.05,(.8,.60,-3.3),(0,1.15,0),-3,820,'l'),(bz+.10,(.05,1.20,-1.75),(0,1.12,-.4),4,900,'g'),(es-.05,(-.05,1.22,-1.85),(0,1.12,-.4),-3,860,'l'),(es+.45,(-.9,1.5,-7.6),(0,3.0,1.5),-5,820,'g'),(T0+d,(-.4,1.7,-8.2),(0,3.3,1.5),2,820,'l')]
    s=br_(T,K,.02+.55*pul(T,T_P,6),q=.02,fala=fal(T,'c1'));s.d+=sofa_(S,0,9*math.sin(T*5)*min(1,u*2));ca=T>c-.12;ba=math.sin(T*4.4)
    vamp(s,T,O_,0,modo='senta',me=(-430,60+40*ba,170) if ca else (-420,330+80*math.sin(T*13),180),md=(430,60-40*ba,170) if ca else (420,330-80*math.sin(T*12),180),mE='aberta',mD='aberta',boca=max(fal(T,'c1',g=1.15),.5*(u>0)),sorri=.95 if ca else .1,medo=.7*(u>0),ab=.52 if ca else 1.05,sobe=.8,olha=cpos(s) if ca else None,cab=(0,-5*ca,9*ba*ca),lat=6*ba*ca)
    ef(s,T,lambda O,Z:poeira(s,T,(0,0,-.2),T_P,1.2,(.30,.22,.34),1.2,1.5)(O,Z,T,t));s.p['flash']=.9*(1-sm(0,.14,t))**2;s.p['cromo']=1.*pul(T,T_P,5);return s
RP=VI(.62,1.64,-.45);VQ=VI(-.45,1.72,-.35)
def DE(t,d,T):   # a ruiva: três portas, o beck, o sol
    T0=T-t;h=v0('h1');po=ww('h1','portas');ca=ww('h1','casa');qd=ww('h1','quando');ap=ww('h1','apagar');na=ww('h1','nasce');fm=T0+d;so=sm(na-.1,na+.35,T)*(1-.75*sm(fm-.3,fm,T))
    K=[(T0,(.45,1.55,-2.7),(.60,1.35,-.45),9,820,'l'),(po-.05,(.52,1.58,-2.2),(.60,1.45,-.45),3,860,'l'),(po+.32,(0,1.5,-1.9),(0,1.65,3.),-6,760,'g'),(ca-.45,(.0,1.55,-1.5),(0,1.65,3.),0,780,'l'),(ca-.05,(.95,1.62,-1.45),(.60,1.56,-.45),-6,900,'g'),(qd-.05,(.90,1.63,-1.52),(.60,1.56,-.45),-2,920,'l'),(qd+.40,(-1.9,3.4,.6),(-1.6,3.9,3.),9,820,'g'),(ap+.22,(-2.1,3.6,1.1),(-2.0,3.95,3.),4,900,'l'),(na+.12,(.10,1.45,-2.35),(.55,2.3,1.),-9,700,'g'),(fm,(.05,1.5,-2.5),(.45,2.0,1.),-3,720,'l')]
    a1=sm(po-.1,po+.2,T)*(1-sm(ca-.5,ca-.2,T));gi=1-sm(T0,T0+.42,T);k=sm(qd-.1,qd+.15,T)*(1-sm(na-.1,na+.1,T));z=sm(na,na+.25,T)
    s=br_(T,K,.02+.2*pul(T,na+.1,5),sol=.9*so,q=.05);s.d+=sofa_((-2.5,0,.2),24)
    ruiva(s,T,RP+VI(0,.55*math.sin(math.pi*min(1,t/.42))*(t<.42),0),0 if gi<=0 else 540*gi,boca=fal(T,'h1',g=1.1),ab=1.05,sorri=.7,sobe=.5+.4*z,olha=cpos(s) if not(po<T<ca-.4) else VI(-.4,1.6,3),md=tuple(mx(mx((230,480+40*math.sin(T*7),270),(420,150,-160),a1),(330,-120,140),max(k,z))),mD='aponta' if max(a1,k)>.3 else 'aberta',me=tuple(mx((-230,560-50*math.sin(T*7),260),(-330,-120,140),z)),mE='aberta',lat=4*math.sin(T*3),cab=(0,0,6*math.sin(T*3.3)),incl=3)
    vamp(s,T,VQ+VI(-.25,0,.05),14,olha=VI(0,1.5,3) if a1>.3 else RP if T<na else VI(1.,1.4,-5),ab=.44+.4*z,sorri=.4*(1-z),medo=.5*z,cab=(0,0,7*math.sin(T*1.2)),lat=4*math.sin(T*1.1))
    def ex(O,Z):
        for i in range(3):
            g=po+.10+i*.17
            if g<T<g+.45: O=lampejo(O,s.cm,(PX[i],1.4,ZP-.3),.55*(1-(T-g)/.45),[(.4,.5,2.),(1.8,1.,.4),(.4,1.3,2.)][i],.22)
        O=lampejo(O,s.cm,s.pb,.22*(1+.3*math.sin(T*11)),(.2,.7,1.9),.09);return trago(s,T,O,Z,.6) if T<po else O
    ef(s,T,ex);s.dof=.06;s.p['cromo']=.6*pul(t,0,5);s.p['quente']=.6*so;return s
def ES(t,d,T):   # "um, dois ou três?" para quem assiste; a câmera passa pelas pistas
    T0=T-t;a=v0('v1');fa=ww('v1','fala');ra=ww('v1','rápido');pe=ww('v1','que');o=VI(-.05,1.72,-.6);fm=T0+d;n=sum(T>ww('v1',w)-.02 for w in('um','dois','três'))
    K=[(T0,(.25,1.60,-1.75),(-.05,1.66,-.6),-7,860,'g'),(a+.1,(.14,1.66,-1.55),(-.05,1.68,-.6),-4,880,'g'),(fa-.10,(-.05,1.66,-1.42),(-.05,1.68,-.6),2,940,'l'),(fa+.20,(PX[0]-.1,.42,1.75),(PX[0],.22,3.),-12,820,'g'),(pe-.12,(PX[2]+.05,.42,1.75),(PX[2],.22,3.),10,820,'l'),(pe+.22,(-.32,1.60,-1.48),(-.05,1.67,-.6),6,960,'g'),(fm,(-.20,1.64,-1.36),(-.05,1.68,-.6),1,1040,'l')]
    s=br_(T,K,.02,q=.10+.05*t/d);cu=['solta','aponta','aberta','aberta'][min(3,n)];y=[330,150,130,110][min(3,n)]
    vamp(s,T,o,0,boca=fal(T,'v1',g=1.05),sorri=.7,ab=.46-.18*sm(pe+.2,fm-.1,T),sobe=.55,olha=cpos(s) if not(fa+.1<T<pe) else None,me=(-270,y+8*math.sin(T*5),250),mE=cu,cab=(0,0,9*math.sin(T*1.5)),lat=5*math.sin(T*1.2),incl=3);s.dof=.09;ef(s,T,lambda O,Z:trago(s,T,O,Z,.7));s.p['cromo']=.5*pul(t,0,5);return s
T_B=fv('v2')+.42                 # explosão
def P1(t,d,T):   # porta 1: escuro, isqueiro, fogos
    T0=T-t;a=v0('v2');de=ww('v2','deixa');ac=ww('v2','acender')+.12;fm=T0+d;ab=sm(T0+.05,T0+.50,T);lz=sm(ac,ac+.10,T);o=anda(T,[(T0,(PX[0]+.15,1.72,1.9)),(a+.5,(PX[0],1.72,3.25))]);fl=1+.12*math.sin(T*23)*math.sin(T*9);t3=T_B-T
    K=[(T0,(-.7,1.6,.1),(PX[0],1.3,3.),8,760,'l'),(a-.10,(-1.0,1.6,.6),(PX[0],1.4,3.2),3,780,'g'),(a+.22,(PX[0]+.28,1.50,4.42),(PX[0],1.62,3.25),-6,820,'g'),(ac-.08,(PX[0]+.20,1.54,4.30),(PX[0],1.64,3.25),-2,880,'l'),(ac+.45,(PX[0]+.42,1.78,2.55),(PX[0]-.05,.85,4.8),7,600,'g'),(fv('v2')+.02,(PX[0]+.34,1.80,2.65),(PX[0]-.05,.80,4.8),4,620,'l'),(fv('v2')+.16,(PX[0]+.06,1.62,3.98),(PX[0],1.66,3.25),-3,980,'g'),(fm,(PX[0]+.02,1.64,3.90),(PX[0],1.67,3.25),0,1120,'l')]
    s=br_(T,K,.02+.10*sm(ac+.6,fm,T),q=.16,ch=(ab,0.,0.),luzp=[((PX[0]+.22,1.52,3.72),(2.6*lz*fl,1.35*lz*fl,.40*lz*fl),.05,0)])
    pav=T>fv('v2')-.1
    vamp(s,T,o,180,modo='anda' if T<a+.35 else 'pe',fase=(T-T0)*7,boca=fal(T,'v2',g=1.),olha=VI(PX[0],1.0,4.9) if not pav else cpos(s),ab=.5+.62*sm(fv('v2')+.10,fv('v2')+.22,T),sorri=.3*(not pav),medo=.6*pav*sm(fv('v2')+.1,fv('v2')+.25,T),sobe=.6*(T>ac)+.3,oD='isqa' if lz>.3 else 'isq',md=(170,215,470),cab=(0,0,5*math.sin(T*2)),capa=1)
    def ex(O,Z):
        if lz>.1: p=s.pt['v']['oL'];O=lampejo(O,s.cm,p,.16*lz*fl,(.35,.9,1.9),.022)
        for k in range(6):
            g=ac+.55+k*.12
            O=CI.faiscas(s.cm,Z,T,g,(PX[0]-.3+.13*k,.72+.1*(k%3),4.72),(0,.8,-.4),40,1.6,.5,CI.LJ,O,k)
        return O
    ef(s,T,ex,False);s.dof=.07;s.p['flash']=1.*sm(fm-.05,fm,T);return s
CORF=np.float32([[[1.6,.5,.3],[1.,.25,.15]],[[.3,.6,2.2],[.1,.25,1.4]],[[.4,1.6,2.2],[.1,.8,1.5]],[[.6,2.,.5],[.15,1.1,.2]],[[2.,.5,1.8],[1.,.15,1.]]])
def fogos(O,s,Z,T,T0,p,k,vel=6.,n=130,dur=1.5):
    c=CORF[k%5];return CI.faiscas(s.cm,Z,T,T0,p,(0,.22,-.05),n,vel,dur,np.float32([c[0]*.9,c[0]*.65,c[0]*.42,c[1]*.3]),O,k,1.8)
def tl(T):   # câmera lenta no meio da explosão
    u=T-T_B;return min(u,.16)+.22*max(0,min(u,1.05)-.16)+max(0,u-1.05)*1.1
def EX(t,d,T):   # EXPLOSÃO
    T0=T-t;fm=T0+d;u=tl(T);o=VI(PX[0]+.35+2.6*u,1.65+1.9*u-1.5*u*u,2.0-7.2*u);o[1]=max(o[1],1.0)
    K=[(T0,(.1,1.35,-3.4),(PX[0]+.5,1.5,2.6),-9,760,'l'),(T0+.18,(.2,1.05,-4.4),(-.8,1.9,2.),6,700,'g'),(T0+.95,(-.35,1.35,-4.0),(-.8,2.0,0.),12,800,'l'),(fm,(.3,1.3,-4.4),(-.2,2.0,0.),-4,760,'g')]
    s=br_(T,K,.25+1.1*pul(t,0,3.2),q=.24,ch=(None,0.,0.),luzp=[((PX[0],1.4,2.4),tuple(np.array((14.,7.,2.6))*math.exp(-t*4.5)),.5,0),((PX[0]+.6,3.2,1.),tuple(np.array((6.,3.,9.))*(.5+.5*math.sin(T*19))*math.exp(-t*.8)),.5,0)]);k=u
    s.d+=folha_solta(0,VI(PX[0]+.9*k*2,1.2+3.6*k-3.2*k*k,2.7-7.0*k),190*k,120*k,300*k)
    s.g3('vampiro',o,u*2.+.3,0,.35,modo='cai',queim=1,capa=1,rol=-35*u,arf=-22-40*u,grito=.7,medo=.9,ab=1.15,me=(-430,60+90*math.sin(u*13),150),md=(440,40+90*math.sin(u*14),140),mE='aberta',mD='aberta',vento=.3)
    def ex(O,Z):
        c=VI(PX[0],1.4,2.5);O=lampejo(O,s.cm,c,1.7*math.exp(-t*8),(.6,1.4,2.4),.30)
        for j in range(3): O=O+cv2.resize(CI.fogo(s.cm,Z,u*1.6+j,[c+VI(.35*(j-1),-.6+.4*j,-.3)],(0,1.0,-.9),70,1.0,.34,CI.LJ,1.7*math.exp(-u*4.),chao=False),(W,H))
        O=fumaca(O,s.cm,Z,u*1.4,c+VI(0,.2,-.4),30,2.4,.42,(.11,.09,.12),1.0*sm(.05,.3,u),(.2,.2,-1.),1.7);O=CI.faiscas(s.cm,Z,u,0.,c,(0,.5,-1.),110,7.,1.0,CI.LJ*.5,O,1,1.4)
        for k_ in range(9): O=fogos(O,s,Z,u,.03+k_*.055,c+VI(-1.3+.8*(k_%5),1.9+.8*(k_%4),-.4+.5*(k_%3)),k_,4.3+.5*(k_%3),80,1.1)
        O=arde(O,Z,s,T,f=.40,vel=(0,.6,.5),n=80,r=.055);return O
    ef(s,T,ex,False);s.p['flash']=1.*math.exp(-t*14.);s.p['cromo']=1.6*math.exp(-t*2.4);return s
def BR(t,d,T):   # a brisa da brisa: ele boia num mar de cor sentindo cheiro de pão de alho
    T0=T-t;fm=T0+d;c=v0('c2');al=ww('c2','alho');b=math.sin(T*2.2);o=VI(.15*math.sin(T*.9),2.5+.22*b,-.6)
    K=[(T0,(.1,2.3,-4.4),(0,2.4,-.6),-16,700,'l'),(c+.1,(-.6,2.45,-2.3),(0,2.45,-.6),6,840,'g'),(al-.05,(.25,2.55,-1.85),(0,2.5,-.6),-8,900,'l'),(al+.35,(.05,2.52,-1.50),(0,2.52,-.6),5,940,'g'),(fm,(-.1,2.55,-1.9),(0,2.5,-.6),16,820,'l')]
    s=br_(T,K,.01,q=.30,ch=(None,0.,0.),fala=fal(T,'c2'),luzp=[(tuple(o+VI(0,-.4,-1.6)),(1.1+.5*b,.7,1.3-.5*b),.5,0)]);G=[]
    for k in range(26):
        a=k*2.4+T*(.5+.25*(k%3));r=1.0+.9*((k*7)%11)/11;p=o+VI(r*math.cos(a),-.5+1.9*(((k*5)%13)/13-.4)+.15*math.sin(T*2+k),r*math.sin(a)*.8+.2);G.append(roda(CAB*np.float32([2.4,2.4,2.4,1,1,1,1,1]) if k%3==0 else DEN*np.float32([.16,.16,.16,1,1,1,1,1]),T*90+k*40,1.,p,T*60+k*20,k*30))
    s.d.append((np.concatenate(G),ALHO5))
    s.g3('vampiro',o,T,0,.3,modo='boia',queim=1,capa=1,rol=12*b,arf=-16+6*math.sin(T*1.4),boca=fal(T,'c2',g=1.15),sorri=.95,ab=.40,sobe=.9,me=(-420,130+60*b,180),md=(420,130-60*b,180),mE='aberta',mD='aberta',vento=.12,cab=(0,-10,9*b),olha=cpos(s))
    ef(s,T,lambda O,Z:fumaca(O,s.cm,Z,T,[s.pt['v']['topo']],16,.6,.05,(.45,.35,.50),.9,dur=1.4),False);fo_=sm(T0,T0+.25,T)
    def der(O):   # derrete e gira a cor
        yy=_ry/H;w=11*fo_;O=cv2.remap(O,_rx+w*np.sin(yy*15+T*3.2)+.6*w*np.sin(yy*31-T*4),_ry+w*np.sin(_rx/W*11+T*2.6),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);r=np.hypot((_rx-540)/540,(_ry-900)/960);l=O.mean(2,keepdims=True);h=6.283*(r*.55-T*.55);tn=np.stack([1+.55*np.cos(h+k*2.094) for k in range(3)],-1).astype(np.float32);m=np.clip(r*1.25-.42,0,1)[...,None]*.85*fo_;return O*(1-m)+(O*.45+l*.75)*tn*m
    s.p['rosto']=der;s.p['cromo']=.5+.4*b*b;s.p['flash']=.6*(1-sm(0,.2,t))**2;return s
VC=VI(-.1,1.22,-.7)
def AC(t,d,T):   # corta a brisa: capa pegando fogo
    T0=T-t;fm=T0+d;h=v0('h2');su=ww('h2','sua');v=v0('v3');en=ww('v3','então');r_=VI(.62,1.52,-.35)
    K=[(T0,(.70,1.55,-2.2),(.18,1.30,-.55),-8,800,'l'),(su-.10,(.60,1.52,-2.05),(.18,1.32,-.55),-3,840,'l'),(su+.24,(-.95,1.35,-1.9),(.0,1.22,-.5),8,820,'g'),(v-.15,(-.85,1.33,-1.85),(.0,1.24,-.5),4,840,'l'),(v+.14,(-.12,1.26,-1.55),(-.1,1.20,-.7),-4,900,'g'),(fm,(-.10,1.25,-1.42),(-.1,1.20,-.7),1,980,'l')]
    s=br_(T,K,.03+.25*pul(t,0,6),q=.55,ch=(None,0.,0.),sol=.25,luzp=[((-.1,1.3,.1),(3.4*(1+.2*math.sin(T*17)),1.6,.45),.3,0)]);pis=.09
    ab=.46;w1=max(0,1-abs(T-(en-.32))/.10);olh=r_+VI(0,0,0) if T<su+.4 else VI(.35,1.0,.2) if T<en-.15 and T>v-.4 else cpos(s)
    vamp(s,T,VC,0,modo='senta',queim=1,ab=ab*(1-.9*w1),boca=fal(T,'v3',g=.9),sorri=.0 if T<en else .3,olha=olh,sobe=.5*(T>en),me=(-220,640,230),md=(220,640,230),mE='mesa',mD='mesa',cab=(0,0,6*math.sin(T*1.1)));ag=math.sin(T*22)
    if T<v+.05: ruiva(s,T,r_,18,boca=fal(T,'h2',g=1.2),grito=.35,medo=.35,ab=1.15,sorri=0.,olha=VC,me=(-250-40*ag,260+80*ag,330),md=(270+40*ag,240-80*ag,330),mE='aberta',mD='aberta',incl=16,lat=-4)
    s.d+=[(caixa((-.45,0,-1.0+.35),(.25,.44,-.35),TERR,1.,so=True),PLAT)] if 0 else [(roda(ESF,0,(.40,.24,.34),(-.1,.22,-.50)),COG[2])]
    ef(s,T,lambda O,Z:arde(O,Z,s,T,f=1.15,vel=(0,.7,.2),n=95,r=.075),False);s.p['flash']=.8*(1-sm(0,.10,t))**2;s.p['cromo']=.9*pul(t,0,5);return s
T_A=fv('v3')+.95                 # porta 2 abre: onda
def P2(t,d,T):   # corre pegando fogo, abre a porta 2, leva a onda; todo molhado
    T0=T-t;fm=T0+d;u=T-T_A;a=v0('v4');ap=u>.10;o=anda(T,[(T0,(-.6,1.72,-2.4)),(T_A-.05,(PX[1]+.12,1.72,2.25))]);mol=T>a-.35;of=VI(-.05,1.22,-1.3)
    K=[(T0,(.9,1.0,-3.6),(-.3,1.3,-1.),-12,720,'l'),(T_A-.10,(.8,1.2,-1.2),(0,1.4,3.),-5,740,'l'),(T_A+.25,(1.1,1.5,-4.4),(0,1.1,1.),8,680,'g'),(a-.50,(.6,1.0,-5.0),(0,.9,-.6),-6,720,'l'),(a-.10,(.18,1.05,-2.75),(-.05,1.12,-1.3),4,860,'g'),(ww('v4','e')-.05,(.10,1.12,-2.55),(-.05,1.15,-1.3),0,920,'l'),(ww('v4','todo'),(-.20,1.16,-2.20),(-.05,1.17,-1.3),-6,900,'g'),(fm,(-.14,1.17,-2.05),(-.05,1.18,-1.3),-1,980,'l')]
    s=br_(T,K,.04+.5*pul(T,T_A,3.),q=.66,ch=(None,sm(T_A-.12,T_A+.10,T),0.),sol=.35);s.d+=onda_(u) if u<2.7 else []
    if not mol:
        if u<.12: vamp(s,T,o,180,modo='corre',fase=(T-T0)*13,queim=1,medo=.6,ab=1.1,grito=.5,me=(-330,150+80*math.sin(T*21),240),md=(330,150-80*math.sin(T*21),240),mE='aberta',mD='aberta')
        else: v=u-.12;s.g3('vampiro',VI(.12+.2*v,1.5+.9*v-.75*v*v,2.1-2.9*v),v*2+.2,0,.35,modo='cai',queim=1,capa=1,rol=140*v,arf=-60*v,grito=.6,medo=.7,ab=1.15,me=(-420,90+80*math.sin(v*15),150),md=(420,90-80*math.sin(v*14),150),mE='aberta',mD='aberta')
    else: vamp(s,T,of,6,modo='senta',ab=.42,boca=fal(T,'v4',g=1.),sorri=.1 if T<ww('v4','todo') else .4,sobe=.35,olha=cpos(s),me=(-230,612,235),md=(230,612,235),mE='mesa',mD='mesa',cab=(0,4,7*math.sin(T*1.2)));px=-1.9+2.1*(T-a+.1);s.d+=patinho((px,.02+.03*math.sin(T*9),-.62),-90,.95,6*math.sin(T*7))
    if mol: s.d.append((roda(ESF,0,(.44,.24,.36),(-.05,.22,-1.10)),COG[1]))
    def ex(O,Z):
        if not mol: O=arde(O,Z,s,T,f=.9*(1-sm(.12,.30,u)),vel=(0,.6,-.9),n=90,r=.075) if u<.30 else O
        if .1<u<1.2: O=fumaca(O,s.cm,Z,T,s.pt['v']['peito'],22,1.3,.14,(.60,.58,.60),1.3*(1-sm(.6,1.2,u)),dur=1.)
        if mol: 
            k=(T*2.2)%1;P=np.stack([s.pt['v'][q]+VI(0,-.05-.7*((k+i*.27)%1)**1.6,-.05) for i,q in enumerate(('orE','orD','omE','omD','mL','mR'))]);O=O+cv2.resize(CI.bolas(s.cm,Z,P,np.full(6,.010),np.tile(np.float32([2.0,1.5,.9]),(6,1)),np.full(6,.8),None,est=None),(W,H));O=fumaca(O,s.cm,Z,T,[s.pt['v']['topo']],12,.5,.05,(.55,.52,.56),.6,dur=1.5)
        return O
    ef(s,T,ex,False);s.dof=.06*(T>a-.4);s.p['cromo']=.8*pul(T,T_A,4);return s
T_K=fv('v5')+.22                 # a chave entra
T_G=T_K+.62                      # estoura o alho
def P3_(t,d,T):   # cadeado, pressa, clique, luz dourada, avalanche
    T0=T-t;fm=T0+d;h=v0('h3');en=ww('h3','enfia');a=v0('v5');bu=ww('v5','não');g=T-T_G;o=VI(CADC[0]-.26,1.72,CADC[2]-.62);so=.45+.55*sm(T_K,T_G,T);tr=math.sin(T*31);c0=CADC+VI(0,-.045,-.15);err=0. if T>T_K-.08 else .055*math.sin(T*9.5)+.02*math.sin(T*23);avan=.5+.5*math.sin(T*9.5*2)
    K=[(T0,(.35,1.75,.3),(1.55,1.45,2.4),-8,760,'l'),(en-.05,(.55,1.70,.55),(1.6,1.40,2.5),-3,800,'l'),(en+.28,(2.75,1.45,1.55),(1.75,1.25,2.6),9,860,'g'),(a-.10,(2.72,1.42,1.62),(1.75,1.25,2.6),4,900,'l'),(a+.20,(2.42,1.62,1.62),(1.62,1.62,2.3),-6,900,'g'),(bu-.12,(2.40,1.62,1.64),(1.62,1.62,2.3),-3,940,'l'),(bu+.18,(2.30,1.18,2.32),tuple(CADC+VI(0,-.03,0)),6,900,'g'),(T_K+.10,(2.28,1.17,2.36),tuple(CADC+VI(0,-.03,0)),2,980,'l'),(T_G-.05,(.75,1.45,-.7),(1.5,1.35,3.),-8,760,'g'),(T_G+.30,(.4,1.75,-3.6),(1.1,1.2,1.4),6,700,'g'),(fm,(.75,1.35,-2.5),(1.05,.95,.8),-4,760,'l')]
    ab=sm(T_G-.03,T_G+.09,T);s=br_(T,K,.05+.25*(T<T_G)*sm(T_K-.4,T_G,T)+.9*pul(T,T_G,3.),q=min(1.,.72+.27*sm(T0,T_G,T)),ch=(None,1.,ab if ab>0 else 0.),sol=so,tr=False,luzp=[((PX[2],1.3,ZP-.35),tuple(np.array((7.,4.8,1.6))*sm(T_K+.05,T_G,T)*(1-sm(.1,.8,g))),.3,0)])
    if g<=0: s.d+=cadeado(sm(T_K+.05,T_K+.12,T))
    s.d+=avalanche(g+.02) if g>-.02 else []
    kp=c0+VI(err,.35*err*math.sin(T*13),-.045*(1-avan) if T<T_K-.08 else .055*sm(T_K-.05,T_K+.04,T))
    if g<.12:
        l=loc(o,180-14,kp+VI(.055,-.10,-.03));vamp(s,T,o,180-14,boca=fal(T,'v5',g=1.1),medo=.5,ab=.62 if T<T_K else 1.,sorri=0.,oD='chave',md=tuple(l),vento=.16,olha=CADC if not(a<T<bu) else CADC+VI(.35,.15,-.3),treme=.5,incl=7,cab=(0,0,4*tr))
    else: w=g-.12;s.g3('vampiro',VI(o[0]-.55*w,max(1.05,1.62+.6*w-1.3*w*w),o[2]-1.6*w),w*2,0,.35,modo='cai',capa=1,rol=-30*w,arf=-40*w,grito=.75,medo=.9,ab=1.15,me=(-420,60+80*math.sin(w*15),150),md=(420,60-80*math.sin(w*14),150),mE='aberta',mD='aberta')
    if T<T_G+.25: rx_=VI(.55,1.64,1.75);ruiva(s,T,rx_,140,boca=fal(T,'h3',g=1.2),grito=.25,medo=.3,sorri=.1,ab=1.1,olha=CADC if T<a+.1 or T>bu else o,md=(280,330+60*tr,300),me=(-260,340-60*tr,300),mD='aponta',mE='aberta',incl=10)
    def ex(O,Z):
        if T_K-.02<T<T_K+.3: O=lampejo(O,s.cm,CADC+VI(0,-.02,-.06),.5*(1-(T-T_K)/.3),(.5,1.3,2.),.03)
        for k in range(3):
            q=T_K-1.0+k*.34
            if T<T_K: O=CI.faiscas(s.cm,Z,T,q,CADC+VI(0,-.04,-.05),(0,.5,-.7),22,1.2,.30,CI.LJ,O,k)
        O=lampejo(O,s.cm,(PX[2],1.3,ZP-.2),.9*sm(T_K+.1,T_G,T)*(1-sm(.0,.5,g)),(.5,1.3,2.),.30);O=lampejo(O,s.cm,s.pb,.2,(.2,.7,1.9),.1);return O
    ef(s,T,ex,False);s.p['quente']=.5*so
    def lente(O):   # um dente de alho bate na lente; depois tudo fica branco de alho
        if g<.42: return O
        b=sm(.95,1.35,g);r=np.hypot((_rx-540)/620,(_ry-1010)/1080);m=np.clip((b*1.9-r)*3,0,1)[...,None]*0+np.clip((r-(1.55-1.75*b))*3.,0,1)[...,None]*(b>0);return O*(1-m)+m*np.float32([.62,.80,.88])
    s.p['rosto']=lente;s.p['flash']=.75*pul(T,T_G,9)+.9*sm(fm-.10,fm,T)**2;s.p['cromo']=.9*pul(T,T_G,4);return s
def VO(t,d,T):   # acorda no quintal... ou não
    T0=T-t;fm=T0+d;a=v0('v6');br=ww('v6','era');c=v0('c3');ou=ww('c3','ou');fi=ww('c3','fico');pt=fv('v6')+.05;px=-6.2+4.2*(T-pt)
    K=[(T0,(.10,1.16,-.32),(0,1.15,.6),10,900,'l'),(a+.05,(.06,1.18,-.55),(0,1.15,.6),4,880,'g'),(br-.05,(.0,1.18,-.62),(0,1.14,.6),0,900,'l'),(br+.35,(-.75,1.35,-2.7),(0,1.25,.9),-5,860,'g'),(pt+.15,(-.70,1.4,-2.8),(0,1.4,1.2),-3,860,'l'),(c-.30,(-.35,1.25,-3.2),(0,2.2,2.6),3,800,'g'),(c+.05,(.0,1.20,-3.0),(0,1.9,2.),-2,820,'l'),(ou-.12,(.10,1.22,-1.15),(0,1.16,.6),5,900,'g'),(fi+.05,(.04,1.20,-.95),(0,1.15,.6),-3,940,'l'),(fm,(.0,1.14,-.22),(.02,1.15,.6),4,1000,'l')]
    s=quin(T,K,.02+.10*pul((T-pt)%.42,0,9)*(pt<T<c+1.2));s.d+=sofa_(SOF);ca=T>c-.1;ba=math.sin(T*4.2);olh=cpos(s) if T<pt+.2 or T>c+.15 else VI(px,3.2,4.6)
    if T>pt-.3 and px<7: s.d+=patinho((px,.2+.22*abs(math.sin(T*7.4)),4.35),-90 if T<c else -90+75*sm(c,c+.4,T),4.6,5*math.sin(T*7.4))
    al=T<br+.6;p=(230,600,245)
    vamp(s,T,SEN,0,modo='senta',ab=(1.1 if T<T0+.30 else .46)+.5*(pt+.25<T<c-.1),boca=max(fal(T,'v6',g=.95),fal(T,'c3',g=1.15)),sorri=.95 if ca else .5*(T>br),medo=.35*(pt+.25<T<c-.1),sobe=.8*(T>pt),olha=olh,md=tuple(mx(p,(340,240+50*ba,250),sm(c-.1,c+.2,T))),me=tuple(mx((-230,612,235),(-380,200-50*ba,230),sm(c-.1,c+.2,T))),mE='aberta' if ca else 'mesa',cab=(0,0,8*ba*ca+4*math.sin(T*1.2)),lat=6*ba*ca)
    top=s.pt['v']['topo'];s.d.append((np.concatenate([roda(CAB*np.float32([.95,.95,.95,1,1,1,1,1]),20,1.,top+VI(.02,.018,.0),0,14),roda(DEN*np.float32([.05,.05,.05,1,1,1,1,1]),0,1.,top+VI(-.06,-.005,-.02),30,80)]),ALHO5));L_=sm(pt+.3,c,T)
    if L_>0: s.pl=[lua((.20,.46,.86),.085*(1-L_))];s.d+=lua5(T,(3.0,6.95,13.),.9+1.1*L_,fal(T,'c3'))
    s.p['antes']=lambda O,Z,T_,t_:trago(s,T,O,Z,.8);s.dof=.08*(T<br or T>ou);s.p['flash']=.9*(1-sm(0,.22,t))**2;s.p['cromo']=.5*pul(T,pt,4);return s
CENAS=[(0,QU),(T_V+1.62,CH),(v0('h1')-.38,DE),(fv('h1')+.18,ES),(fv('v1')+.20,P1),(T_B,EX),(v0('c2')-.42,BR),(v0('h2')-.12,AC),(fv('v3')+.12,P2),(fv('v4')+.16,P3_),(T_G+1.45,VO)]
CENAS=[(round(math.ceil(a*FPS-1e-6)/FPS,5),f_) for a,f_ in CENAS]
sofa_((0,0,0));C3.pronto()
