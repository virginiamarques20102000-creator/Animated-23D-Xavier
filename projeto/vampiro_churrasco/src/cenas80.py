# ================= SEM SER CONVIDADO
for _i,(_c,_h) in enumerate((((.90,.89,.85),(.95,.94,.90)),((.05,.22,.62),(.86,.70,.34)),((.55,.09,.30),(.10,.10,.12)),((.10,.42,.16),(.92,.92,.88)),((.80,.62,.06),(.62,.05,.05)))):
    G3.MH.append(dict(G3.MH[_i%3],roupa=mat(f'rb8{_i}',None,G3.G+'solto_n.png',G3.G+'solto_o.png',c=_c,ru=1.,tipo=11)));G3.CHAP.append(mat(f'chb8{_i}',c=_h,ru=.8,tipo=11))
G3.MT['moca'].update(roupa=mat('rm8',None,G3.G+'vestido_n.png',G3.G+'vestido_o.png',c=(.92,.42,.05),ru=1.,tipo=11),cabelo=mat('cm8',G3.G+'cab_md.a.png',G3.G+'cab_md_n.png',G3.G+'cab_md_o.png',c=(.13,.32,.55),ru=1.,tipo=12))
YP=lambda z:.15*(1-float(sm(5.30,5.55,z)))+.15*float(sm(12.9,13.15,z))
em=lambda x,z,dy=0.:(x,1.72+YP(z)+dy,z)
nl=lambda x,z,dy=0.:(x,1.72+LY+dy,z)
PLZ=15.0
TB=1.0;A2=1.38;TL=A2+.95;A3=TL+.38;R0=v0('n02')-.14;R1=ww('n02','entra',-.05);R2=ww('n02','convidar',.05);S0=v0('n03')-.12;S1=ww('n03','picanha',-.55)
B0=v0('n04')-.18;B1=ww('n04','do',-.30);B2=v0('v02')-.14;B3=v0('n05')-.12;B4=ww('n05','você',-.10);BN=ww('n05','não',-.02)
C0=v0('n06')-.40;C1=v0('v03')-.14;C2=v0('n07')-.14;CP=ww('n07','pega',-.02);C3_=v0('p01')-.10;C4=v0('n08')-.08;CF=ww('n08','portão',.10);C5=ww('n08','na',-.02)
D0=v0('n09')-.50;D1_=ww('n09','com',-.30);D2=ww('n09','de',-.10,0);D3=v0('n10')-.10;DB=ww('n10','invisível',-.02);D4=ww('n10','também',.0);D5=ww('n10','andar',-.05);D6=v0('v01')-.12
E0=v0('n11')-.55;EG=ww('n11','higênio',-.02);E2=v0('n12')-.10;E3=ww('n12','mas',-.10);E4=ww('n12','fumaça',-.12)
F0=v0('n13')-.80;F1=v0('n14')-.12;F2=v0('n15')-.10;F3=v0('n16')-.10;DE=ww('n16','derrete',-.35);F4=v0('n17')-.14;F5=v0('v04')-.42;FD=ww('v04','dentro',.0)
H0=v0('n18')-.40;HP=ww('n18','espeto',-.25);HM=ww('n18','morde',.10);H1=v0('n19')-.10;H2=v0('n20')-.12;H3=v0('v05')-.14;X0=fv('v05')+.16;X1=X0+.62;X2=X1+1.02;X3=v0('p03')-.14;X4=fv('p03')+.03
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
# ---- A: bate de cara; a regra; a picanha
PA=planos([[(0,(.40,1.05,17.4),(0,1.45,9),-8,600),(TB-.06,(.12,1.62,16.7),(0,1.74,13),0,600),(TB+.05,(.02,1.72,16.15),(0,1.80,14.8),4,700),(A2-.01,(.04,1.74,16.0),(0,1.80,14.8),7,720)],
 [(A2,(4.6,1.5,12.6),(.2,2.0,13.6),7,600),(A2+.45,(4.9,1.7,9.6),(-.1,2.9,8.8),0,580),(TL,(4.1,1.4,7.4),(-.4,.8,4.0),-6,640),(A3-.01,(3.8,1.3,7.2),(-.4,.75,3.9),-4,680)],
 [(A3,(.55,1.15,6.5),(-.40,1.10,3.8),5,760),(R0-.01,(-.05,1.25,5.75),(-.40,1.16,3.8),-3,880)],
 [(R0,(2.3,1.45,12.9),(.05,1.62,14.6),-5,760),(R1,(1.75,1.62,13.3),(.08,1.72,14.75),0,860),(S0-.01,(1.25,1.80,13.0),(.05,1.72,14.75),4,900)],
 [(S0,(-1.2,1.0,11.0),(.8,2.2,15.),-6,600),(S0+.6,(1.4,LY+.9,11.8),(5.4,LY+1.0,17.8),0,620),(S1-.01,(4.6,LY+2.3,14.4),(7.4,LY+1.0,20.4),4,700)],
 [(S1,(GRX-.62,LY+1.62,GRZ-1.25),(GRX+.02,LY+1.02,GRZ-.06),-5,820),(B0-.01,(GRX-.18,LY+1.42,GRZ-.92),(GRX+.04,LY+1.02,GRZ-.04),3,960)]])
def voo(T,a,b,p,q,h): u=np.clip((T-a)/(b-a),0,1);return mx(p,q,u)+VI(0,4*h*u*(1-u),0),u
def A1(t,d,T):
    s=vl(T,PA,.03+.5*pul(T,TB,6.)+.4*pul(T,TL,6.));s.d+=portao(1.);p=s.pt
    if T<A2:
        u=min(1.,T/TB);z=7.6+(14.60-7.6)*u;hit=T>=TB;k=sm(TB,TB+.06,T)
        if not hit: s.g3('vampiro',em(0,z),T,180,.2,ch='v',modo='corre',fase=z/2.3*2*math.pi,ab=1.1,sorri=.9,boca=.45,olha=VI(0,1.7,17))
        else: s.g3('vampiro',em(0,14.66),T,180,.1,ch='v',modo='pe',me=(-300,-120,200),md=(320,30,200),mE='aberta',mD='aberta',ab=1.15,boca=.55*(1-.4*k),medo=.6,treme=2.*math.exp(-(T-TB)*5),cab=(24,-6,10),pes=((.24,.34,.18),(-.22,.24,.20)),incl=6,olha=None)
    elif T<A3:
        o,u=voo(T,A2,TL,VI(0,1.9,14.5),VI(LIX[0],1.15,LIX[1]+.1),1.9);lz=T>=TL
        if not lz: s.g3('vampiro',tuple(o),T,180,.2,ch='v',modo='cai',arf=-35-330*u,me=(-420,-60,200),md=(420,-60,200),mE='aberta',mD='aberta',boca=.9,medo=1.,ab=1.15)
        else: w=T*16;s.g3('vampiro',(LIX[0],1.10,LIX[1]),T,180,.2,ch='v',arf=-150,pes=((.22,.30+.10*math.sin(w),.1),(-.22,.26-.10*math.sin(w),.0)),ab=1.);voa_lixo(s,T,TL)
    elif T<R0:
        k=sm(A3+.1,A3+.45,T);s.g3('vampiro',no_lixo(-.45*(1-k)),T,180,.2,ch='v',modo='pe',ab=.75,medo=.2,boca=.15,me=(-330,330,160),md=(330,330,160),mE='solta',mD='solta',cab=(16*math.sin(T*3.3),0,14*math.sin(T*3.3+1)),lat=5*math.sin(T*3.3),olha=None);s.d+=pombo(T,(LIX[0]+.80,.55,LIX[1]+.42),150,0,1.,vira=25*math.sin(T*2.))
        saco(s)
    elif T<S0:
        tq=lambda a:sm(a-.16,a,T)*(1-sm(a+.10,a+.35,T));k=max(tq(R1),tq(R1+.55),tq(R2),tq(R2+.30));s.g3('vampiro',em(0,14.18),T,180,.2,ch='v',me=(-60,150-20*k,430+210*k),mE='aponta',md=(260,520,160),ab=.9+.2*k,sobe=.6,bico=.4,medo=.25*k,olha=VI(0,1.72,15.05),cab=(0,0,8*math.sin(T*1.7)))
    elif T<S1: laje8(s,T);s.g3('vampiro',em(.2,13.9),T,180,.2,ch='v',cab=(0,-22,0),ab=1.);dono(s,T,nl(7.0,18.8),150,me=(-160,300,300),mE='segura')
    else:
        laje8(s,T,quem=(),churr=False);s.d+=espeto((GRX+.05,LY+1.16,GRZ-.62),(0,-.10,1.),0,1.25)
    def fx(O,Z):
        if T<A2: O=barreira(O,s,Z,T,TB,(0,1.72,14.99),1.3,2.6)
        elif T<A3: O=barreira(O,s,Z,T,TB,(0,1.72,14.99),1.0,2.6,1.3);O=baque_(s,T,Z,O,TL) if T>=TL else fum(s,T,Z,O,p['v']['topo'],30,.3,.08,(.6,.62,.7),1.2,(0,0,1.8),.5)
        elif T<R0: O=baque_(s,T,Z,O,TL);O=tonto(O,s,Z,T,p['v']['topo'])
        elif T<S0:
            for a in(R1,R1+.55,R2,R2+.30): O=barreira(O,s,Z,T,a,(-.02,1.72,15.0),.55,.95,.7)
        else: O=brasa(s,T,Z,O,1.)
        return O
    s.fx.append(fx);s.p['flash']=.35*pul(T,TB,14)+.12*pul(T,TL,10)+.12*pul(T,S1,9);s.dof=.05*(T>=S1)
    if T>=S1:
        s.ex=.62;q=s.l[4];s.l[4]=(q[0],tuple(np.array(q[1])*.55),*q[2:])
    return s
# ---- B: só a pontinha
PB=planos([[(B0,(1.55,.55,13.5),(.05,.55,14.75),7,760),(B1-.01,(1.05,.24,14.15),(.12,.22,14.92),-4,980)],
 [(B1,(-.75,1.55,16.6),(.02,1.72,14.5),-6,800),(B2-.01,(-.35,1.66,16.2),(.02,1.76,14.5),2,960)],
 [(B2,(.75,1.45,16.6),(.02,1.68,14.45),6,820),(B3-.01,(.05,1.62,16.2),(.02,1.74,14.45),-4,900)],
 [(B3,(.75,.48,17.2),(.05,.55,14.9),-7,700),(B4-.01,(.50,.60,17.1),(.05,.78,14.9),2,760)],
 [(B4,(3.6,1.2,11.2),(0,1.35,13.6),6,700),(BN,(3.0,1.25,11.6),(0,1.45,14.3),0,740),(C0-.01,(2.6,1.0,11.0),(.0,.75,12.8),-6,800)]])
def B1_(t,d,T):
    s=vl(T,PB,.03+.35*pul(T,BN,6.),canto=SBR('v02',T));s.d+=portao(1.);p=s.pt;k=sm(B0+.3,B1+.4,T)
    if T<B3:
        c=SBR('v02',T);a,g=ginga(T,'v02');pe=((.13,.10+.06*k+.02*math.sin(T*22)*k,.10+.29*k),(-.13,.075,-.10));kw=dict(modo='pe',pes=pe,lat=-5*k,incl=-6*k,me=(-360,330-120*k,60),md=(360,330-120*k,60),mE='aberta',mD='aberta',ab=.9,mau=.35*(1-c),bico=.7*(T<B2),sobe=.5,olha=VI(.1,.3,15.) if T<B2 else None,boca=0)
        if T>=B2: kw.update(boca=fal(T,'v02',g=1.),sorri=.5,ab=.8,**{q:v for q,v in g.items() if q!='lat'})
        s.g3('vampiro',em(0,14.45),T,180,.2,ch='v',**kw)
    elif T<B4:
        u=np.clip((T-B3-.10)/.50,0,1);q=mx(VI(.13,.30,14.95),VI(.20,.17,16.35),u)+VI(0,.75*4*u*(1-u)*.7,0);s.d+=chinelo_(tuple(q),105+360*(1-u)*1.5,rol=300*(1-u) if u<1 else 0);s.g3('vampiro',em(0,14.52),T,180,.2,ch='v',me=(-260,60,300),md=(260,60,300),mE='aberta',mD='aberta',ab=1.05,boca=.4,medo=.4,olha=VI(.2,.2,16.3))
    else:
        if T<BN: u=sm(B4,BN,T);z=12.4+(14.62-12.4)*u**1.6;s.g3('vampiro',em(0,z),T,180-60*u,.2,ch='v',modo='corre',fase=z/2.*2*math.pi,mau=.8,ab=.9,boca=.2)
        else: u=min(1,(T-BN)/.55);z=14.62-2.0*u;s.g3('vampiro',(0,1.72+YP(z)-.86*sm(.55,1.,u)+.55*4*u*(1-u),z),T,180,.2,ch='v',modo='senta' if u>.6 else 'cai',arf=0 if u>.6 else -30*u,me=(-380,200 if u<.6 else 620,-60),md=(380,200 if u<.6 else 620,-60),mE='aberta',mD='aberta',ab=1.1,boca=.6*(1-sm(.6,1.4,T-BN))+.1,medo=.8*(1-sm(.6,1.4,T-BN)),cab=(12*math.sin(T*5)*(u>=1),0,8*math.sin(T*4)*(u>=1)))
        s.d+=chinelo_((.20,.17,16.35),105)
    def fx(O,Z):
        if T<B2:
            for a in(B1-.55,B1+.05): O=barreira(O,s,Z,T,a,(.13,.28,14.98),.5,.7,.8)
        elif T<B3: O=barreira(O,s,Z,T,ww('v02','pontinha'),(0,1.4,14.99),.5,1.6,.9)
        elif T<B4: O=barreira(O,s,Z,T,B3+.12,(.13,.3,14.98),.6,1.0,.8)
        else: O=barreira(O,s,Z,T,BN,(0,1.5,14.99),1.2,2.4);O=fum(s,T,Z,O,VI(0,.2,12.6),30,.6,.12,(.5,.48,.46),2.*pul(T,BN+.55,3.),(0,0,-.3),.9)
        return O
    s.fx.append(fx);s.p['flash']=.10*(1-sm(0,.1,t))+.30*pul(T,BN,14);return s
# ---- C: entregador de gelo
PC=planos([[(C0,(.95,.95,17.2),(.1,1.35,12.),-7,640),(C0+1.4,(.45,1.35,16.6),(.05,1.55,13.6),0,760),(C1-.01,(-.35,1.55,16.3),(.03,1.62,14.1),5,860)],
 [(C1,(-.65,1.50,16.1),(.0,1.62,14.2),-5,900),(C2-.01,(.45,1.62,15.9),(.0,1.70,14.2),5,980)],
 [(C2,(2.05,1.75,12.6),(.0,1.55,15.1),5,820),(C3_-.01,(1.5,1.85,12.75),(-.02,1.60,15.3),-2,900)],
 [(C3_,(.42,1.70,14.45),(-.05,1.74,15.9),4,820),(C4-.01,(.34,1.72,14.40),(-.05,1.76,15.9),-3,880)],
 [(C4,(1.9,1.35,11.8),(0,1.5,15.),-5,700),(C5-.01,(1.3,1.5,12.4),(0,1.6,15.),3,800)],
 [(C5,(.34,1.66,16.7),(.08,1.76,14.8),-4,840),(D0-.01,(.12,1.72,16.3),(.10,1.77,14.85),4,1040)]])
def C1_(t,d,T):
    s=vl(T,PC,.03+.4*pul(T,CF+.16,6.),canto=SBR('v03',T));p=s.pt;ab=1-sm(CF,CF+.16,T)**2+.05*math.exp(-max(0,T-CF-.16)*7)*abs(math.sin((T-CF)*30))*(T>CF+.16);s.d+=portao(ab)
    if T<C3_ or T>=C4:
        zz=float(np.interp(T,[C0,C0+1.75],[9.2,14.15]));an=T<C0+1.75;c=SBR('v03',T);a,g=ginga(T,'v03');h=sm(CP-.1,CP+.25,T) if T>=C2 else 0
        kw=dict(modo='anda' if an else 'pe',me=(-240,500+150*h,330-180*h),md=(240,500+150*h,330-180*h),mE='aberta',mD='aberta',ab=.95,sorri=.6,mau=0.)
        if an: kw.update(fase=zz/1.5*2*math.pi,passo=.36)
        if T>=C1: kw.update(boca=fal(T,'v03',g=1.),sobe=.6*c,**(g if c>.05 else {}))
        if C1<=T<C2: kw.update(medo=.35,sorri=.3)
        if T>=C5: kw=dict(modo='pe',me=(-274,60,320),md=(219,90,320),mE='segura',mD='segura',ab=1.0-.45*sm(C5+.7,C5+1.2,T),boca=.25*(1-sm(C5+.2,C5+.8,T)),medo=.5*(1-sm(C5+.5,C5+1.,T)),cab=(0,0,7*sm(C5+.4,C5+.9,T)),treme=1.5*pul(T,CF+.16,5.),olha=None)
        zz=14.72 if T>=C5 else zz+.25*sm(C4,CF,T);s.g3('vampiro',em(.10 if T>=C5 else 0,zz),T,180,.15,ch='v',**kw);v=p['v'];s.d+=disfarce(v,sm(C5+.55,C5+.95,T)*1.0)
        if h<.5 and T<C4: s.d+=caixa_gelo((v['mE']+v['mD'])/2+VI(0,-.13,.03),0)
    if C2-.1<=T<C5:
        h=sm(CP-.05,CP+.25,T);bk=sm(C4,CF+.2,T);z=16.1-.42*sm(CP-.3,CP,T)*(1-h)+.55*bk;dono(s,T,(0,1.87,z),0 if bk<.5 else 0,me=(-240,500-15*math.sin(T*2),330),md=(240,500-15*math.sin(T*2),330),mE='aberta',mD='aberta',boca=fal(T,'p01',g=1.),cab=(0,8*math.sin(max(0,T-ww('n07','agradece',0))*9)*(T>ww('n07','agradece',0))*(T<C3_),0),ab=.8,sorri=.85)
        if h>=.5: s.d+=caixa_gelo((p['d']['mE']+p['d']['mD'])/2+VI(0,-.13,-.03),180)
    def fx(O,Z):
        if C2<=T<C3_: O=barreira(O,s,Z,T,CP+.05,(0,1.45,15.0),.35,.8,.7)
        if T>=C4: O=CI.faiscas(s.cm,Z,T,CF+.16,(0,1.4,15.1),(0,.3,-.6),70,2.6,.6,SB([[.8,1.6,2.4],[.3,1.1,2.2],[.1,.5,1.4],[.0,.1,.4]]),O,5,1.2)
        q=p.get('v')
        return O
    s.fx.append(fx);s.p['flash']=.10*(1-sm(0,.1,t))+.22*pul(T,CF+.16,12);return s
# ---- D: por cima, de balão
NB=15;ESTO=[D4+.06+(D5-D4+.1)*(i/(NB-2))**.8 for i in range(NB-1)]
DX=Pch([D0,D1_,D2+.6,D3,DB,DB+.35,D6,D6+.3],[-.6,-.2,.9,1.6,1.9,1.9,1.9,1.9]);DY=Pch([D0,D1_,D2+.6,D3,DB,DB+.4,D4,D6],[1.95,3.6,5.6,6.5,6.6,6.5,6.4,5.9]);DZ=Pch([D0,D1_,D2+.6,D3,DB,DB+.35,D6],[11.2,11.3,12.0,13.0,14.35,13.9,14.0])
PT_=[(D6,VI(1.9,5.9,14.0)),(D6+.35,VI(3.6,7.6,12.4)),(D6+.70,VI(.6,8.2,10.6)),(D6+1.05,VI(2.8,6.6,8.6)),(D6+1.40,VI(-1.6,5.8,6.8)),(E0-.05,VI(LIX[0],1.0,LIX[1]))];_zz=Pch([a for a,_ in PT_],np.stack([b for _,b in PT_]))
def pd_(T): return _zz(min(T,E0-.05)) if T>=D6 else VI(float(DX(T)),float(DY(T)),float(DZ(T)))
def rd(L): return [(T,tuple(pd_(T)+VI(*a)),tuple(pd_(T)+VI(*b)),r,f) for T,a,b,r,f in L]
PD=planos([rd([(D0,(1.0,-.9,-1.9),(0,.35,0),8,560),(D1_-.01,(.8,-1.5,-2.1),(0,.55,0),-3,580)]),
 rd([(D1_,(-2.4,.6,-2.6),(0,.45,0),-8,620),(D2+.2,(-1.9,1.2,-2.9),(.2,.35,0),2,600),(D3-.01,(-.9,1.5,-3.4),(.3,-.1,0),6,600)]),
 [(D3,(3.0,LY+1.75,16.95),(1.95,LY+3.0,13.6),-6,600),(DB+.02,(2.6,LY+1.9,16.9),(1.9,LY+3.1,14.),0,640),(D4-.01,(2.3,LY+2.1,16.8),(1.9,LY+3.1,14.),5,680)],
 rd([(D4,(-1.7,.2,-2.2),(0,.55,0),6,640),(D6-.01,(-.6,.25,-1.9),(0,.28,0),-5,860)]),
 rd([(D6,(1.1,-.3,-2.8),(0,.15,0),5,560),(D6+.7,(-.6,-.9,-2.9),(0,.15,0),-9,560),(D6+1.25,(1.5,-.5,2.6),(0,.1,0),8,560),(E0-.01,(1.9,.35,2.9),(0,.1,0),-4,600)])])
def D1(t,d,T):
    s=vl(T,PD,.03+.4*pul(T,DB,6.));s.d+=portao(0.);p=pd_(T);o=VI(*p);n=sum(1 for e in ESTO if T>=e);k=NB-n;ul=T>=D6;bt=math.exp(-max(0,T-DB)*3.)*(T>=DB)
    v=(pd_(T+.02)-pd_(T-.02))/.04 if ul else VI(0,0,0);bl=VI(.35*math.sin(T*1.7),0,.2*math.sin(T*1.3))
    laje8(s,T,quem=((2,3) if D3<=T<D4 else (0,1,2,3)) if T>=D1_ else (),churr=T>=D1_);
    if T>=D3: dono(s,T,nl(3.15,15.75),40 if 0 else 0,me=(-300,-100,200),mE='aponta',olha=o,ab=1.,boca=.3)
    kw=dict(modo='cai' if T<D3 or ul else 'boia',me=(-55,-330,60),md=(55,-420,60),mE='segura',mD='segura',ab=.95,sorri=.9,boca=.3,cab=(0,-6,8*math.sin(T*2)),lat=8*math.sin(T*1.7))
    if DB<=T: kw.update(sorri=.0,medo=.6,boca=.4*bt+.12,ab=1.1,olha=o+VI(0,1.,0) if T<D5 else None,cab=(0,-14 if T<D5 else 4,0))
    if ul: kw.update(boca=max(.2,fal(T,'v01',g=1.1)),grito=.3,medo=1.,ab=1.15,cab=(10*math.sin(T*17),0,0),treme=.6,rol=30*math.sin(T*9))
    s.g3('vampiro',tuple(o),T,(0 if T<D1_ else 180 if T<D4 else 0 if T<D6 else 200*T%360),.2,ch='v',**kw);h=(s.pt['v']['mE']+s.pt['v']['mD'])/2
    for i in range(NB):
        if i<n and i!=NB-1: continue
        a=i*2.4;r=.15+.42*math.sqrt(i/NB);q=h+VI(r*math.cos(a),.62+.62*(1-(i/NB))*1.0+.10*math.sin(T*2+i),r*math.sin(a))+bl*(.5+.3*(i%3))*.4+VI(0,0,-.25*bt)
        e=1.12
        if i==NB-1 and ul: u=(T-D6)/(E0-D6);e=1.12*(1-.75*u);w=T*21;q=h+VI(.12*math.sin(w),.42,.12*math.cos(w))
        s.d+=bola_(tuple(q),e,i,pit=8*math.sin(T*2+i));s.d.append(tubo3([q-VI(0,.2*e,0),(q+h)/2+VI(.02*math.sin(i),0,0),h],.0028,PRT,4) if isinstance(tubo3([q-VI(0,.2*e,0),(q+h)/2,h],.0028,PRT,4),tuple) else (tubo3([q-VI(0,.2*e,0),(q+h)/2,h],.0028,PRT,4),PRT))
    def fx(O,Z):
        O=barreira(O,s,Z,T,DB,(1.9,LY+3.4,15.0),1.4,3.4,1.4)
        for i,e in enumerate(ESTO):
            if e<=T<e+.5: a=i*2.4;q=h+VI(.4*math.cos(a),1.0,.4*math.sin(a));O=CI.faiscas(s.cm,Z,T,e,tuple(q),(0,.1,0),46,3.2,.45,SB([[.6,1.2,2.2],[1.8,.7,1.4],[.5,1.5,.6],[.2,.2,.3]]),O,i,1.1)
        if ul: O=fum(s,T,Z,O,h+VI(0,.3,0),50,.2,.10,(.7,.72,.78),1.6,tuple(-v*.10),.5)
        if T>D1_: O=brasa(s,T,Z,O,.8)
        return O
    s.fx.append(fx);s.p['flash']=.08*(1-sm(0,.1,t))+.28*pul(T,DB,13);return s
# ---- E: a fumaça pode
PE=planos([[(E0,(1.7,1.0,6.4),(-.38,.95,3.8),-7,740),(E0+.5,(.8,1.15,6.0),(-.40,1.12,3.8),0,820),(E2-.01,(-.05,1.22,5.6),(-.42,1.18,3.8),4,940)],
 [(E2,(1.35,1.75,5.9),(-.30,1.22,3.9),5,860),(E3-.01,(.85,1.60,5.8),(-.32,1.20,3.9),0,920)],
 [(E3,(.95,1.0,6.1),(-.35,1.35,3.95),-6,760),(E4-.02,(.45,1.05,5.95),(-.40,1.45,3.95),2,740)],
 [(E4,(.95,1.0,7.6),(-.35,1.6,4.0),6,560),(E4+.35,(-.6,1.5,7.6),(-.30,2.6,4.6),3,540),(E4+.85,(-2.4,3.6,6.4),(1.2,4.6,13.),0,540),(F0-.01,(-2.4,LY+3.4,9.2),(3.6,LY+1.0,17.6),-5,600)]])
def E1_(t,d,T):
    s=vl(T,PE,.03+.5*pul(T,E0+.02,5.),barato=sm(E4+.7,F0,T));p=s.pt;s.d+=portao(0.);voa_lixo(s,T,E0,n=5,f=.8);saco(s)
    k=sm(E0+.15,E0+.5,T)
    if T<E2: g=sm(EG-.12,EG+.06,T);s.g3('vampiro',no_lixo(-.5*(1-k)),T,180-0,.2,ch='v',me=(-170,330-420*g,260-60*g),mE='aponta' if g>.3 else 'solta',md=(330,430,160),ab=.55+.55*g,sorri=.75*g,boca=.2*g,sobe=.9*g,cab=(14*math.sin(T*3.2)*(1-g),-4*g,10*math.sin(T*3.)*(1-g)))
    elif T<E3: s.g3('vampiro',no_lixo(),T,180,.2,ch='v',me=(-120,170,480),mE='aponta',md=(300,430,160),ab=.8,mau=.3,sorri=.3,bico=.2,cab=(-10+22*math.sin((T-E2)*8)*(ww('n12','não')<T<E3-.2),0,0),olha=VI(0,2.,15))
    else:
        so=sm(E4-.30,E4-.12,T);fuma(s,T,no_lixo(.10),180,dl=(-.62,.20,.75),L=.80,aceso=1.,afasta=so,uma=True,md=(320,420,200),ab=.5+.4*so,sorri=.8*so,boca=.6*so,cab=(0,-14*so,0),bico=.0)
    if T>=E4: laje8(s,T,quem=(0,1,2,3))
    def fx(O,Z):
        if T<E2: O=baque_(s,T,Z,O,E0);O=tonto(O,s,Z,T,p['v']['topo'],1-sm(EG-.3,EG,T))
        if T<E2 and T>EG: O=lampejo(O,s.cm,p['v']['topo']+VI(0,.22,0),.30*math.exp(-(T-EG)*2.5)+.05,(.6,1.6,2.4),.05)
        if T>=E3: O=rolo(s,T,Z,O,p['v']['pt'],.5,1.,1.0,.05)
        if E4-.25<T: 
            u=T-E4+.25;q=p['v']['boca'];L_=[q*(1-a)+VI(2.6+2.*a,LY+1.5+.5*math.sin(a*9),17.)*a+VI(0,1.6*math.sin(a*math.pi),0) for a in np.linspace(.01,min(1.,u/1.35),9)];O=fum(s,T,Z,O,L_,120,.7,.36 if T>=E4 else .12,(.52,.80,.58),2.6,(.3,.4,.5),1.5,3);O=fum(s,T,Z,O,[x+VI(.1,.25,0) for x in L_],80,.7,.26 if T>=E4 else .10,(.80,1.,.86),1.8,(.3,.4,.5),1.5,9)
        O=neblina_verde(s,T,Z,O,sm(E4+.9,F0,T))
        return O
    s.fx.append(fx);s.p['flash']=.16*pul(T,E0,9)+.06*pul(T,E2,9);return s
# ---- F: a laje chapada
SFY=lambda T:2.1*sm(F2+.2,F3,T)+2.2*sm(F3-.1,F3+.8,T)
PF=planos([[(F0,(1.2,LY+2.7,14.2),(4.8,LY+1.0,19.6),-8,600),(F0+1.4,(1.5,LY+2.1,15.4),(4.6,LY+1.1,19.0),2,620),(F1-.01,(3.4,LY+1.75,15.6),(4.7,LY+1.2,18.8),7,660)],
 [(F1,(8.7,LY+1.5,21.7),(6.0,LY+1.45,23.),-5,720),(F2-.01,(8.0,LY+1.75,22.0),(5.95,LY+1.70,23.05),4,880)],
 [(F2,(5.4,LY+.9,20.1),(4.1,LY+1.0,22.4),7,700),(F3-.01,(3.2,LY+.45,20.0),(4.1,LY+2.3,22.4),-7,620)],
 [(F3,(3.9,LY+1.5,20.7),(2.4,LY+.9,23.4),-6,720),(F4-.01,(3.1,LY+1.25,20.8),(2.4,LY+.55,23.4),5,820)],
 [(F4,(.9,2.6,10.9),(2.7,LY+.9,15.6),7,680),(F4+1.2,(2.0,LY+1.5,12.6),(3.1,LY+1.45,15.7),0,860),(F5-.01,(2.7,LY+1.75,13.3),(3.2,LY+1.55,15.7),-5,960)],
 [(F5,(.70,1.05,17.0),(0,1.6,13.8),7,640),(FD,(.25,1.45,17.1),(0,1.70,15.0),0,740),(H0-.01,(-.45,1.7,17.15),(.0,1.78,15.6),-6,820)]])
def F1_(t,d,T):
    s=vl(T,PF,.03,canto=SBR('v04',T),barato=1. if T<F5 else .3,ouro=.55*sm(F5,FD,T) if T>=F5 else 0.);p=s.pt;s.d+=portao(1. if T>=F5 else 0.);w=T*1.9
    if T<F5:
        a=T>=F2 and T<F3;der=sm(DE,DE+.9,T) if T>=F3 else .0;laje8(s,T,1.,quem=(0,1,2) if T<F1 else (3,) if T<F2 else () if T<F3 else (0,) if T<F4 else (2,),churr=False,gel=True,sofa=False,der=der)
        if T<F2 or T>=F4: grande(s,T,6.0,22.95,180,incl=5,me=(-315,560+15*math.sin(w),350),md=(315,740+15*math.sin(w),350),mE='aberta',mD='aberta',ab=.32,sorri=.95,cab=(34,6,12*math.sin(w)),lat=6*math.sin(w))
        y=SFY(T) if a else (0. if T<F2 else SFY(T));ro=7*math.sin(T*1.6)*(y>0.02);c=VI(4.1,LY+y,22.4);s.d+=[(roda(v,18*math.sin(T*.8)*min(1,y),1.,c,4*math.sin(T*1.2),ro),m) for v,m in _sofa]
        for x,q,qm in((-.42,'vampiro',9),(.42,'cacadora',0)): s.g3(q,(c[0]+x,c[1]+1.72-.42-(0 if qm else .10),c[2]-.12),T,0,.3,ch='s'+q[0],modo='senta',**(dict(queim=qm) if qm else {}),me=(-300,-190+60*math.sin(w+x),120) if y>.05 else (-240,520,220),md=(300,-190+60*math.cos(w),120) if y>.05 else (240,520,220),mE='aberta',mD='aberta',ab=.5,sorri=.9,boca=.2+.3*(y>.05),cab=(0,-4,9*math.sin(w+x*3)),rol=0)
        if T>=F3: s.d+=[]
        if T<F1 or T>=F4:
            g=T>=F4;f=fal(T,'p02',g=1.);on=v0('p02')-.1<T;dono(s,T,nl(3.2,15.72) if g else nl(6.7,17.2),0 if g else 30,me=(-330,-60-150*on+70*math.sin(T*9)*on,200),mE='aberta',md=(230,300,330),mD='aberta',ab=.42,sorri=.9,boca=f if g else .2,cab=(0,-6*on,10*math.sin(w)),lat=6*math.sin(w))
        s.g3('vampiro',em(1.6,13.2),T,180,.2,ch='v',cab=(0,-24,0),me=(-120,300,300),md=(120,300,300),mE='solta',mD='solta',ab=1.) if T>=F4 else None
    else:
        z=float(np.interp(T,[F5,FD,H0],[13.3,14.92,15.75]));a,g=ginga(T,'v04');u=sm(FD-.05,FD+.25,T);s.g3('vampiro',em(0,z),T,180,.2,ch='v',**dict(g,modo='anda',fase=z/1.25*2*math.pi,passo=.30,me=(-300-90*u,330-330*u,170),md=(300+90*u,330-330*u,170),mE='aberta',mD='aberta',boca=fal(T,'v04',g=1.),sorri=.8,ab=.75,medo=.3*(1-u),incl=-6*u))
    def fx(O,Z):
        if T<F5:
            O=neblina_verde(s,T,Z,O,.35 if F1<=T<F2 else 1.);O=brasa(s,T,Z,O,.7) if T<F1 else O
            if F2<T<F3: c=VI(4.1,LY+SFY(T),22.4);O=fum(s,T,Z,O,[c+VI(a,-.05,0) for a in(-.7,0,.7)],46,.4,.12,(.85,.7,1.),1.6*sm(F2+.2,F2+.5,T),(0,-1.4,0),.8);O=brilho8(O,s,Z,T,c+VI(0,.5,0),1.2)
        else:
            O=barreira(O,s,Z,T,FD-.02,(0,1.6,15.),1.1,3.0,1.2);O=CI.faiscas(s.cm,Z,T,FD-.02,(0,2.7,15.0),(0,.5,.5),150,3.6,1.5,SB([[.6,1.6,2.4],[.5,1.1,2.2],[.9,.6,1.6],[.2,.2,.5]])*.45,O,5,1.);O=brilho8(O,s,Z,T,p['v']['peito'],1.6*sm(F5,FD,T),1.1)
        return O
    s.fx.append(fx);s.p['flash']=.10*(1-sm(0,.1,t))+.16*pul(T,FD,5);s.p['quente']=.02;return s
def brilho8(O,s,Z,T,p,f=1.,R=.9):
    P=[];I=[]
    for i in range(26): a=i*2.4+T*.6;u=(T*.45+_pt[i,0])%1;P.append(np.array(p,float)+[R*math.cos(a)*(.4+.6*_pt[i,1]),-.6+1.4*u,R*math.sin(a)*.5]);I.append(1.5*f*math.sin(u*math.pi)*(.5+.5*math.sin(T*9+i*2)))
    return O+cv2.resize(CI.bolas(s.cm,Z,np.array(P),np.full(26,.009),np.tile(SB([.5,1.3,1.9]),(26,1)),np.array(I),None),(W,H))
# ---- H: o primeiro espeto
VH=VI(6.55,1.72+LY,18.9)
PH=planos([[(H0,(4.6,LY+1.2,16.7),(6.9,LY+1.35,19.4),-7,640),(HP+.2,(5.9,LY+1.55,16.9),(6.8,LY+1.5,19.),0,740),(HM,(6.0,LY+1.72,17.35),(6.6,LY+1.66,18.9),4,860),(H1-.01,(6.25,LY+1.70,17.5),(6.62,LY+1.66,18.9),-3,940)],
 [(H1,(7.35,LY+1.72,17.55),(6.6,LY+1.68,18.9),6,900),(H2-.01,(6.75,LY+1.72,17.35),(6.58,LY+1.70,18.9),-4,1040)],
 [(H2,(6.30,LY+1.72,17.35),(6.44,LY+1.70,18.7),-7,900),(H3-.01,(6.36,LY+1.72,17.62),(6.42,LY+1.71,18.7),5,1000)],
 [(H3,(6.55,LY+1.70,17.75),(6.55,LY+1.72,18.9),0,900),(X0-.01,(6.55,LY+1.71,17.95),(6.55,LY+1.73,18.9),6,1050)]])
def H1_(t,d,T):
    s=vl(T,PH,.03+.25*sm(H3,X0,T),barato=.45);p=s.pt;laje8(s,T,.8,quem=(1,3),churr=False);cr=sm(H3+.25,X0,T);k=sm(H0+.35,HP+.1,T);m_=sm(HM-.25,HM,T);mo=sm(HM,HM+.1,T);b=T>=HM+.12
    grande(s,T,GRX+.15,GRZ-1.3,180+20,me=(-120,420+40*math.sin(T*3),420),md=(200,460,380),mE='segura',mD='segura',ab=.35,sorri=.9,cab=(20*math.sin(T),0,10*math.sin(T*1.7)))
    dn_=sm(HM+.12,HM+.42,T);ma=.5+.5*math.sin(T*2*np.pi*2.6);co=b and T<H2;br=dict(me=(-150-150*m_-10*dn_,420-250*m_+130*dn_,430-190*m_+80*dn_),mE='segura',md=(260,460,180),mD='solta')
    if T<HM: kw=dict(br,ab=1.,sorri=.8,boca=.2+.75*sm(HM-.35,HM-.05,T),olha=VI(GRX-.3,LY+1.05,GRZ-.3) if k<.5 else None)
    elif T<H1: kw=dict(br,ab=.5,sorri=.7,boca=.10+.22*ma,cab=(0,-6,4*math.sin(T*3)))
    elif T<H2: e=sm(ww('n19','não'),ww('n19','picanha'),T);kw=dict(br,me=(-300,300,320),ab=.45+.65*e,sorri=.8*(1-e),boca=(.08+.2*ma)*(1-e)+.04,medo=.6*e,cab=(6*math.sin(T*2),-3,6*e))
    elif T<H3: kw=dict(br,me=(-215,330,340),ab=1.1,medo=.7,olha=VI(6.32,LY+1.65,18.5),boca=.12)
    else: kw=dict(me=(-330,120,220),md=(330,120,220),mE='aberta',mD='aberta',ab=1.18,medo=1.,boca=max(.35,fal(T,'v05',g=1.2)),grito=.5,treme=1.+4*cr,sobe=1.,olha=None,cab=(0,-4,6*math.sin(T*40)*cr))
    s.g3('vampiro',tuple(VH),T,0,.15,ch='v',**kw);h=p['v']['mE']
    if T<H3:
        dn=sm(HM+.12,HM+.42,T);dd=un_(mx(VI(.10,.95,-.15),un_(p['v']['boca']-h),m_*(1-dn))) if T<H1 else un_(VI(.10,.95,-.15))
        s.d+=espeto(h+VI(0,.0,-.0),dd,1,1.05 if T<H2 else 1.2,4,1 if b else 0,fr=(.15+math.sin(3.14*sm(H2-.02,H2+.30,T)),.1,math.cos(3.1416*sm(H2-.02,H2+.30,T))));p['es']=h+dd*.35
    def fx(O,Z):
        O=brasa(s,T,Z,O,.8);O=neblina_verde(s,T,Z,O,.35)
        if T<H1: O=brilho8(O,s,Z,T,p['es'],.9*(1-m_),.35)
        elif H2<=T<H3: O=fum(s,T,Z,O,p['es'],26,.35,.025,(.9,.88,.8),1.,(0,0,0),1.2)
        elif T>=H3:
            v=p['v'];O=fum(s,T,Z,O,[v['orE'],v['orD']],50,.35,.035,(.85,.87,.9),2.6*sm(H3+.1,H3+.3,T),(0,.25,0),.7);O=lampejo(O,s.cm,v['peito'],.35*cr**2,(.35,1.1,2.4),.12)
        return O
    s.fx.append(fx);s.p['flash']=.10*(1-sm(0,.1,t))+.10*pul(T,H2,9)+.5*cr**4;return s
# ---- X: bum; de volta para o lixo
PX=planos([[(X0,(2.6,2.4,7.6),(5.6,LY+2.0,17.),-7,600),(X1,(.6,1.4,4.0),(3.2,LY+4.4,12.),0,520),(X2,(.9,1.6,7.4),(LIX[0],1.6,LIX[1]+.4),8,600),(X3-.01,(.5,1.5,7.2),(LIX[0],.9,LIX[1]),2,660)],
 [(X3,(.7,LY+1.2,12.7),(1.9,LY+1.45,15.7),-6,800),(X4-.01,(1.5,LY+1.6,13.1),(1.95,LY+1.6,15.7),4,900)],
 [(X4,(.30,1.25,6.6),(LIX[0]+.05,1.10,LIX[1]),6,860),(FIM,(-.1,1.35,6.1),(LIX[0]+.05,1.15,LIX[1]),-3,960)]])
def X1_(t,d,T):
    s=vl(T,PX,.03+1.0*pul(T,X0,3.)+.6*pul(T,X2,6.),barato=.5);p=s.pt;s.d+=portao(1.);laje8(s,T,.6,quem=(1,2),churr=False)
    o,u=voo(T,X0+.10,X2,VH+VI(0,.6,-.6),VI(LIX[0],1.05,LIX[1]+.1),4.6);w=T*14
    if T<X2: s.g3('vampiro',tuple(o),T,20,.2,ch='v',modo='cai',arf=T*620%360,me=(-420,-60,200),md=(420,-60,200),mE='aberta',mD='aberta',boca=.9,medo=1.,ab=1.15)
    else: s.g3('vampiro',(LIX[0],1.02,LIX[1]+.05),T,180,.0,ch='v',arf=-158,pes=((.22,.24+.07*math.sin(w)*math.exp(-(T-X2)*1.2),.1),(-.24,.20-.07*math.sin(w)*math.exp(-(T-X2)*1.2),-.05)),ab=1.);voa_lixo(s,T,X2,n=7,f=.9)
    if T>=X3:
        on=1;dono(s,T,nl(1.9,15.68),0,me=(-360,-190+90*math.sin(T*11),160),mE='aberta',md=(230,300,330),mD='aberta',ab=.45,sorri=.95,boca=fal(T,'p03',g=1.),cab=(0,0,8*math.sin(T*2)))
        s.d+=pombo(T,(LIX[0]+.95,.50,LIX[1]+.35),100,0,1.,vira=30*math.sin(T*2.5))
        q=np.clip((T-X4-.15)/.35,0,1);ch=mx(VI(LIX[0]+.2,4.2,LIX[1]+.4),VI(LIX[0]+.28,.72,LIX[1]+.5),q*q);s.d+=chinelo_(tuple(ch),40+300*(1-q),rol=200*(1-q)) if q>0 else []
    def fx(O,Z):
        c=tuple(VH+VI(0,-.3,0));O=lampejo(O,s.cm,VI(*c),5.*math.exp(-(T-X0)*4.),(.45,1.5,2.8),.9);O=CI.faiscas(s.cm,Z,T,X0,c,(0,.8,-.2),260,9.,1.4,FAR*1.4,O,7,2.2);O=fum(s,T,Z,O,[VI(*c)+VI(1.1*math.cos(a),.3+.5*math.sin(a*2),.8*math.sin(a)) for a in np.arange(9)*.7],90,3.2,.55,(.62,.52,.40),3.2*math.exp(-(T-X0)*.8),(0,.8,-.2),1.9)
        if T<X2: O=fum(s,T,Z,O,p['v']['peito'],60,.4,.14,(.70,.66,.62),2.4,(1.0,.4,2.2),.7);O=queima(s,T,Z,O,1.2,('omE','omD','topo'))
        else: O=baque_(s,T,Z,O,X2);O=fum(s,T,Z,O,VI(LIX[0],.9,LIX[1]+.2),40,1.0,.08,(.62,.80,.62),1.5,(0,0,.1),1.5)
        return O
    s.fx.append(fx);s.p['flash']=.75*pul(T,X0,6.)+.2*pul(T,X2,9);s.p['fade']=sm(FIM-.22,FIM-.02,T);return s
CENAS=[(0,A1),(B0,B1_),(C0,C1_),(D0,D1),(E0,E1_),(F0,F1_),(H0,H1_),(X0,X1_)]
portao();geladeira((0,0,0));som_((0,0,0));espeto((0,0,0),(0,1,0),0);espeto((0,0,0),(0,1,0),1);bola_((0,0,0),1.,0);caixa_gelo((0,0,0));C3.pronto()
