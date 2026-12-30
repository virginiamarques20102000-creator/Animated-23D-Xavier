# ================= FUMEI COM FOME
from lugar60 import _SP,_tb,_sup
VI=lambda *a:np.array(a,float);SB=np.float32;_pt=np.random.default_rng(2).random((260,4))
AGC=SB([[1.7,1.45,1.2],[1.3,1.02,.80],[.85,.62,.48],[.45,.32,.26]]);FAR=SB([[.45,1.3,2.4],[.20,.75,1.7],[.08,.38,1.0],[.03,.12,.4]])
_v=(np.arange(64)+.5)/64*np.pi;_u=((np.arange(128)+.5)/128-.5)*2*np.pi;_ED=np.stack([np.sin(_v)[:,None]*np.sin(_u)[None],np.cos(_v)[:,None]*np.ones(128)[None],np.sin(_v)[:,None]*np.cos(_u)[None]],-1)
bafo=lambda T,*ts:max([sm(a,a+.10,T)*(1-sm(a+b-.25,a+b,T)) for a,b in ts]+[0.])
def cam6(T,P,trem=0.,mao=1.,D=None):
    """P = planos; cada plano = lista de (tempo, posição, alvo, giro, foco); a câmera percorre uma curva suave, sem parar"""
    K=[p for p in P if p[0][0]<=T+1e-6][-1] if P[0][0][0]<=T else P[0];t=[k[0] for k in K];X=np.array([[*k[1],*k[2],k[3],k[4]*1.12] for k in K],float)
    q=X[0] if len(K)==1 else Pch(t,X)(min(max(T,t[0]),t[-1]));p,al=q[:3],q[3:6]
    if D is not None: p=p+D;al=al+D
    c=mira((p[0]*1000,-p[1]*1000,p[2]*1000,0,0,float(q[6]),float(q[7])),al);return P3(T%977,1e9,c,c,mao=mao,trem=trem)
def perto(P,al,k=1.24):
    """aproxima os planos de um personagem só"""
    for p in P:
        for i,q in enumerate(p):
            if abs(q[2][2]-al)<.03 and abs(q[2][0])!=.05 and math.dist(q[1],q[2])<1.75: p[i]=(q[0],q[1],(q[2][0],q[2][1]-.005,q[2][2]),q[3],q[4]*k)
    return P
def planos(P): CORTES.extend([math.ceil(p[0][0]*FPS-1e-6)/FPS for p in P]);return P
def cpos6(s): return np.array(s.cm.o)*[.001,-.001,.001]
def fumo(s,T,O,Z,f=1.,q='v'):
    if 'oB' in s.pt[q]: p=s.pt[q]['oB'];O=lampejo(O,s.cm,p,.12*f*(1+.4*math.sin(T*13)),(.2,.7,1.8),.008);O=fumaca(O,s.cm,Z,T,p,20,.55,.016,(.42,.36,.50),1.1,dur=1.7)
    return O
def solta(s,T,O,Z,I,q='v',cor=(.50,.40,.56)): return O if I<=.02 else fumaca(O,s.cm,Z,T,s.pt[q]['boca']+s.pt[q]['frente']*.05,34,.30,.05,cor,1.5*I,tuple(s.pt[q]['frente']*.7+VI(0,.05,0)),1.2)
# ---------------- céus
def ceu_quarto(d,T):
    y=np.clip(d[...,1:2],0,1);return SB([.10,.030,.030])*(1-y)**2+SB([.025,.008,.010])
def ceu_mente(verm=0.):
    def f(d,T):
        y=d[...,1];a=np.arctan2(d[...,0],d[...,2]);h=np.exp(-np.maximum(y+.02,0)*4.2)[...,None];C_=SB([.050,.012,.020])*(1-.5*np.clip(y,0,1))[...,None]+h*SB([.30,.045,.17])*.55
        for k,(cr,y0,w) in enumerate(((SB([.55,.62,.05]),.34,.10),(SB([.62,.10,.55]),.52,.13),(SB([.70,.35,.05]),.72,.12))):
            c=y0+.10*np.sin(a*2.+T*.10+k*2)+.05*np.sin(a*5.-T*.16+k);u=(y-c)/w;r=.55+.45*np.sin(a*26+3*np.sin(a*7+T*.3)+k*3+T*.5);C_=C_+(np.where(u>0,np.exp(-u*1.6),np.exp(-(u*3.2)**2))*(.35+.65*r)*.27)[...,None]*cr
        n=np.clip(np.sin(a*3+y*5+np.sin(a*7+y*9)*.8)*np.sin(y*7-a*2+1)*1.4-.2,0,1)[...,None];C_=C_+n*SB([.085,.018,.07])
        if verm: C_=C_*(1-.80*verm)+verm*(h*SB([.03,.10,.72])*.62+SB([.018,.010,.055])+n*SB([.006,.016,.09]))
        return C_
    return f
# ---------------- iluminações
def quar6(T,P,trem=0.,luz=1.,esp=1.):
    s=S_(T,cam6(T,P,trem),'quarto60',(0,1,0),0);s.si=0.;s.disco=0.;s.seco=1.;s.via=.3;s.est=.8;s.p['ceuf']=ceu_quarto;s.p['env']=lambda T_:ceu_quarto(_ED,T_)*.8;fl=1+.05*math.sin(T*13)*math.sin(T*5.3);pu=.8+.2*math.sin(T*1.6)
    s.am=(.014,.012,.026);s.l=[((1.50,.98,.82),(2.7*fl,1.35*fl,.42*fl),.10,0),((EX,1.15,EZ+.34),(1.0*esp*pu,.30*esp*pu,1.6*esp*pu),.32,0),(nor3((.20,.52,.80)),(.75,1.05,2.1),.02,1),((-1.95,2.35,1.6),(1.25,.13,.95),.25,0),((.55,1.95,-.95),(.75,.62,.66),.30,0),((EX,1.55,EZ-.45),(1.4*esp,1.1*esp,1.9*esp),.12,0)]
    s.d+=cama_(VI(0,0,.55));s.d+=lua6((3.2,6.2,14.),1.5);s.fill=(.16,.12,.20);s.ex=1.05;s.fog=.010;s.vol=[((.75,2.15,2.45),(-.10,-.62,-.80),(.7,1.0,1.9),34)];s.p['neb']=.022;s.p['quente']=.05;return s
_lam=lambda z:[]
def mun6(s,T,cz=0.,verm=0.,lamp=(),boca=None,key=1.,T0=None,ond=1.):
    s.si=0.;s.disco=0.;s.seco=1.;s.via=.8*(1-verm*.7);s.est=1.1*(1-.6*verm);s.vr=base_(20,-35,40);s.p['ceuf']=ceu_mente(verm);s.p['env']=lambda T_:ceu_mente(verm)(_ED,T_)*1.25;s.d+=agua6(T,cz,T0,ond);k=1-verm
    s.am=(.020+.012*verm,.019,.040);s.l=[(nor3((.22,.52,.82)),(1.0*k+1.7*verm,1.4*k+.34*verm,2.7*k+.16*verm),.02,1),(nor3((-.86,.28,.05)),(1.7,.30,1.25),.12,1),(nor3((.88,.30,-.30)),(.12,.95,1.25),.12,1),(nor3((-.30,.62,-.72)),(.85*key,.72*key,.72*key),.25,1)]
    for p in lamp[:3]: s.l.append((tuple(p),(2.3,1.25,.42),.07,0))
    if boca is not None: s.l.append((tuple(boca),(26.,7.5,2.),.8,0))
    s.fill=(.13,.12,.20);s.ex=1.10;s.fog=.0022;s.p['neb']=.016;return s
def vaga(O,s,Z,T,cz=0.,f=1.,n=200,alvo=None):
    """vaga-lumes e pólen; com alvo, tudo corre para a boca"""
    P=(_pt[:n,:3]*[17,7,24]+np.array([.12*T,.15*T,0])+.3*np.sin(T*.7+_pt[:n,3:4]*20)-[0,0,cz])%[17,7,24]+[-8.5,-.4,cz-12.];cr=SB([[1.5,1.2,.25],[.35,1.4,1.],[1.5,.4,1.4]])[np.arange(n)%3]
    if alvo is not None: u=((T*(.7+_pt[:n,3])+_pt[:n,0])%1)[:,None];P=P*(1-u**2)+np.array(alvo)*u**2
    return O+cv2.resize(CI.bolas(s.cm,Z,P,.007+.014*_pt[:n,3],cr,f*(.15+.75*np.sin(T*1.7+_pt[:n,3]*40)**2),None),(W,H))
_TR=[lambda:fita(1.),lambda:piao(1.),lambda:[cristal((0,-.5,0),1.4,.22,0)],lambda:[cristal((0,-.5,0),1.4,.22,1)],lambda:[(ESF*SB([.5,.4,.5,1,1,1,1,1]),PED)],lambda:[(_tb,TAB)],lambda:[(roda(rev([(.35*math.sin(q),.6*math.cos(q)) for q in np.linspace(0,1.57,9)],20),0,1.),COG[0]),(rev([(-.5,.12),(0,.14)],12),CABO5)],lambda:patinho((0,0,0)),lambda:[(roda(ESF,0,.35),CARN)]]
_trc={}
def tralha(s,T,boca,cz,n=26,f=1.):
    """o mundo sendo sugado"""
    c=cpos6(s)
    for k in range(n):
        j=k%len(_TR)
        if j not in _trc: _trc[j]=_TR[j]()
        a=_pt[k];u=(T*(.42+.18*a[0])*f+a[1])%1.;sd=1 if k%2 else -1;p=desliza_((sd*(3.5+7*a[2]),-.4+3.5*a[3]*u,cz-9+16*a[0]),boca,u**1.4);e=(.7+1.1*a[3])*min(1.,u*7)*(1-.7*max(0,u-.7)/.3)
        if np.linalg.norm(p-c)<1.6 or(abs(p[0])<1.1 and p[2]<cz+1.5 and p[1]<2.6): continue
        s.d+=[(roda(v,300*u*(a[2]+.3),e,p,360*u*(a[0]+.4),200*u),m) for v,m in _trc[j]]
V0=4.35;INI=-1.15
def fuga(T,tau,gap,P,trem=.05,m=.8,verm=1.,capa=None,vv=None,vr=None,key=1.,tapa=0.):
    """a corrida: tau = segundos de corrida; gap = distância da boca"""
    zr=INI-V0*tau;D=VI(0,0,zr);s=S_(T,cam6(T,P,trem,1.4,D),'mente',(0,1,0),0);bz=zr+gap+7.;cor=lambda x:math.sin(T*x);pb=VI(1.0*math.sin(T*1.3),-4.6+.7*abs(math.sin(T*3.6)),bz)
    bra=((-6.5+1.5*cor(3.6),8.+4*cor(3.6),-12.5-3*cor(3.6)),(6.5+1.5*cor(3.6),8.-4*cor(3.6),-12.5+3*cor(3.6)))
    M6,bp=bicho(T,pb,m,3*cor(1.8),-9+3*cor(3.6),1.22,bra,1.,(0,-.55));frente=lambda z:(z-(zr-9.5))/V0;atras=lambda z:(z-(zr+min(2.6,gap*.35)))/V0
    ps,lz=postes(T,frente,atras,c=cpos6(s));lz=sorted(lz,key=lambda q:abs(q[2]-zr+.6));mun6(s,T,zr,verm,lz[:2],bp['boca']+VI(0,.5,-1.5),key);s.d+=M6;s.d+=passarela(T,frente,atras,bp['boca'],420)+ps;s.p['bp']=bp;s.p['zr']=zr;tralha(s,T,bp['boca'],zr)
    fs=T*8.0;kv=dict(modo='corre',fase=fs,ab=1.02,medo=.6,olha=None,cab=(0,4,5*math.sin(fs)));kv.update(vv or {});kr=dict(modo='corre',fase=fs+2.3,ab=1.,medo=.35,mau=.2,cab=(0,4,-5*math.sin(fs)),queim=2);kr.update(vr or {});ox=.10*math.sin(T*1.7)
    s.g3('vampiro',(-.50+ox,1.72+kv.pop('dy',0.),zr+kv.pop('dz',0.)),T,kv.pop('rumo',0.),.25,ch='v',**kv);s.g3('vampiro',(.52-ox*.6,1.72+kr.pop('dy',0.),zr+.45+kr.pop('dz',0.)),T+.8,kr.pop('rumo',0.),.25,ch='r',**kr)
    def an(O,Z,T_,t_):
        O=fumaca(O,s.cm,Z,T,[VI(x,NY,bz-7.5) for x in(-7,-3.5,0,3.5,7)],36,4.2,1.35,(.36,.24,.34),1.1,(0,0,-3.),1.3);O=vaga(O,s,Z,T,zr,1.2,200,bp['boca']);O=lampejo(O,s.cm,bp['boca']+VI(0,.3,1.),.035*m,(.1,.45,2.),2.2)
        if kv.get('bk'): O=fumo(s,T,O,Z,.7)
        return O
    s.p['antes']=an;s.p['cromo']=0;s.dof=.03;return s
# ================= CENAS
RW0=fv('v02')+.35     # rebobina
def F1(t,d,T):   # começo já na fuga
    r1=v0('r01');v2=v0('v02');u=T+6.2
    global PF1
    s=fuga(T,u,11.5-1.2*T*.6,PF1,.06,.55+.45*math.sin(T*2.2)**2,vv=dict(boca=max(fal(T,'v01',g=1.15),fal(T,'v02')),grito=.35*(T<v0('v01')+1.),olha=None if T<v2-.1 else VI(.6,1.5,INI-V0*u-1.),cab=(0,3,4*math.sin(T*8))),vr=dict(boca=fal(T,'r01'),mau=.6,olha=VI(-.5,1.72,INI-V0*u-.2) if r1-.1<T<v2+.6 else None))
    s.p['flash']=.9*(1-sm(0,.14,T))**2+.9*sm(d-.10,d,T)**2;q=sm(d-.38,d,T)
    if q>0:   # rebobinando
        s.p['cromo']=1.0*q
        def rb(O): dx=60*q*np.sign(np.sin(_ry*.045+T*60))*(np.sin(_ry*.013-T*31)>.2);return cv2.remap(O,_rx+dx.astype(np.float32),((_ry+q*260*np.sin(T*50))%H).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*(1-.25*q*(np.sin(_ry*1.2)>0))[...,None]
        s.p['rosto']=rb
    return s
_r1=v0('r01');_v2=v0('v02')
PF1=planos([[(0,(-.75,.55,-2.0),(0,2.6,2.6),-8,700),(1.3,(.55,.80,-2.5),(0,2.3,2.4),5,740),(_r1-.08,(1.15,1.15,-2.4),(.1,1.9,1.5),7,780)],[(_r1-.05,(1.55,1.70,-1.15),(.30,1.62,.40),-5,820),(_v2-.05,(.70,1.62,-1.35),(.30,1.62,.40),-2,860)],[(_v2,(-1.25,1.45,-1.20),(-.42,1.66,.0),6,860),(RW0,(-.10,1.55,-1.12),(-.40,1.66,.0),-4,900)]])
SEN=VI(0,1.27,.62)
Q0=RW0;EP=VI(EX,1.40,EZ);PUX=fv('r04')-.10      # a mão puxa
_a=v0('v03');_b=v0('v04');_c=v0('r02');_d=v0('v05');_e=v0('v06');_f1=v0('r03');_g=v0('v07');_h=v0('r04')
PQ=planos(perto([[(Q0,(1.55,2.15,-1.30),(-.05,1.05,.7),-7,700),(_a+1.2,(.75,1.62,-.95),(0,1.12,.65),-3,780),(_a+2.6,(-.05,1.36,-.38),(0,1.19,.6),2,840),(_b-.03,(-.42,1.30,-.24),(0,1.20,.6),4,860)],
 [(_b,(-1.45,1.05,-.35),(0,1.15,.62),7,820),(_b+1.8,(-.62,1.22,-.42),(0,1.20,.62),2,860),(_b+3.4,(.55,1.36,-.30),(0,1.21,.62),-4,880),(_c-.02,(.90,1.42,-.05),(0,1.21,.62),-6,880)],
 [(_c,(.62,1.62,1.62),(-.35,1.30,-1.2),5,760),(_d+.35,(.40,1.52,1.35),(-.45,1.30,-1.6),2,800)],
 [(_d+.36,(.55,1.30,-.35),(0,1.20,.62),-4,880),(_e+.35,(.15,1.28,-.12),(0,1.21,.62),-1,900),(_f1-.04,(-.30,1.30,-.10),(0,1.21,.62),3,900)],
 [(_f1-.03,(.75,1.35,.55),(EX+.1,1.30,EZ),-5,760),(_f1+1.1,(-.35,1.42,-.55),(EX,1.42,EZ-.4),-2,840),(_g-.02,(-.70,1.45,-.82),(EX,1.45,EZ-.5),1,860)],
 [(_g,(-.75,1.18,-.30),(0,1.20,.62),5,860),(_g+1.3,(-.10,1.25,-.20),(0,1.21,.62),1,890),(_h-.03,(.28,1.28,-.12),(0,1.21,.62),-3,890)],
 [(_h,(.35,1.48,.75),(EX,1.38,EZ-.2),-4,800),(_h+1.25,(-.45,1.45,-.35),(EX,1.42,EZ-.4),0,820),(PUX,(-.72,1.45,-.95),(EX,1.42,EZ-.5),4,780),(PUX+.42,(EX,1.36,EZ-.75),(EX,1.36,EZ-3.),60,560)]],.62))
def refl(s,T,**kw):
    k=dict(modo='pe',ab=.86,mau=.25,queim=2,rumo=180.,me=(-240,760,40),md=(240,760,40));k.update(kw);r=k.pop('rumo');o=k.pop('o',(EX,1.72,EZ-.42));return s.g3('vampiro',o,T+1.7,r,.2,ch='r',**k)
def QN(t,d,T):   # noite, quarto, a paz... e o espelho
    s=quar6(T,PQ,.02+.25*sm(PUX-.1,PUX+.2,T),esp=1+.5*(T>_c)+1.2*sm(_h+.8,PUX,T));sol=bafo(T,(_a+.02,1.3),(fv('v03')+.0,.9));vira=sm(_e-.15,_e+.35,T);ls=VI(EX,1.45,EZ);cx_=cpos6(s);lk=ls if vira>.5 and not(_g+.9<T<_h) else (VI(.4,2.6,-1.6) if _b+.8<T<_b+3.6 else cx_)
    if vira<.5 and _c+.3<T: lk=VI(.8,1.3,-1.6)
    ge=bafo(T,(_b+1.0,2.6));dr=.10*math.sin(T*.9)
    vamp6(s,T,SEN,0,modo='senta',bk=1,boca=max(fal(T,'v03'),fal(T,'v04'),fal(T,'v05'),fal(T,'v06'),fal(T,'v07'),.35*sol),sorri=.55*(T<_e-.1)*(1-sol),ab=.50+.55*sm(_e-.1,_e+.1,T)-.35*sol,medo=.55*sm(_e-.05,_e+.15,T),sobe=.35+.4*(T>_e),olha=lk,md=tuple(mx((230,640,235),(300+60*math.sin(T*3.1),150+70*math.sin(T*4.2),260),ge)),me=(-230,640,235),mE='mesa',mD='aberta' if ge>.4 else 'mesa',cab=(0,-10*sol,7*math.sin(T*1.1)+5*ge),lat=4*math.sin(T*.8),incl=8*sm(_g,_g+.8,T))
    if T>_c-.5 or 1:
        pu=sm(_h+1.0,PUX-.05,T);bk_=bafo(T,(_f1+.1,1.0));fr=math.sin(T*3.3)
        refl(s,T,boca=max(fal(T,'r02'),fal(T,'r03'),fal(T,'r04')),olha=cx_ if (_f1-.1<T<_g) else VI(*SEN),sorri=.5*(T>_h+.7),o=(EX,1.72,EZ-.42+.12*pu),me=tuple(mx((-240,760,40),(-170,190+20*fr,560),max(bk_,pu))),md=tuple(mx((240,760,40),(130,60,830),pu)),mE='aberta',mD='aberta',incl=9*pu,cab=(0,0,5*math.sin(T*1.3)))
    def an(O,Z,T_,t_):
        O=fumo(s,T,O,Z,1.+1.6*sol);O=solta(s,T,O,Z,1.2*sol+.5*bafo(T,(_b-.45,.5)));P=np.stack([EX+(_pt[:70,0]-.5)*1.3,.1+1.9*((_pt[:70,1]+T*.12*(.5+_pt[:70,2]))%1),EZ+.02+.5*_pt[:70,3]**2],1);O=O+cv2.resize(CI.bolas(s.cm,Z,P,.004+.007*_pt[:70,3],np.tile(SB([1.7,.5,1.5]),(70,1)),.5*np.sin(T*2+_pt[:70,2]*30)**2,None),(W,H));return fumaca(O,s.cm,Z,T,[VI(EX-.4,.1,EZ+.15),VI(EX+.4,.1,EZ+.15),VI(EX,.05,EZ+.3)],22,.5,.12,(.26,.06,.19),.30+.6*sm(_h,PUX,T),(0,0,.3),2.2)
    s.p['antes']=an;s.dof=.075;q=sm(PUX,PUX+.42,T)
    if q>0:
        def ro(O): r=np.hypot(_rx-540,_ry-960)/960;a=np.arctan2(_ry-960,_rx-540)+q*q*3.2*np.exp(-r*1.3);R_=r*960*(1-.35*q);return cv2.remap(O,(540+np.cos(a)*R_).astype(np.float32),(960+np.sin(a)*R_).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        s.p['rosto']=ro
    s.p['flash']=.9*(1-sm(0,.2,t))**2+sm(d-.12,d-.01,t)**2;s.p['cromo']=.8*(1-sm(0,.35,t))+1.2*q;return s
def vamp6(s,T,o,rumo=0.,**kw): k=dict(ab=.52,sorri=.35);k.update(kw);return s.g3('vampiro',o,T,rumo,.25,ch='v',**k)
M0=PUX+.42;VA=VI(-.46,1.27,.70);RA=VI(.50,1.27,.72);LUA0=VI(9.,21.,60.)
_i=v0('c01');_j=v0('r05');_k=v0('v08');_l=v0('r06');_m=v0('v09');_n=v0('r07');_o=v0('v10');_p=v0('r08');_q=v0('v11');_r=v0('r09');_s6=v0('v12');RO=fv('v10')+.0
PM=planos(perto([[(M0,(3.5,9.5,-17.),(0,3.5,6.),14,560),(M0+1.1,(-2.6,4.2,-9.5),(0,2.4,3.),-7,680),(_i+.3,(-1.5,1.75,-3.6),(0,1.6,1.),-3,760),(_i+1.6,(.3,1.35,-1.75),(0,1.35,.7),1,800),(_j-.03,(.75,1.32,-1.45),(.02,1.30,.7),3,820)],
 [(_j,(-1.25,1.42,-.65),(.35,1.25,.72),-5,820),(_j+1.6,(-.55,1.34,-.85),(.32,1.25,.72),-1,860),(_k-.02,(-.10,1.30,-.72),(.38,1.24,.72),2,880)],
 [(_k,(.85,1.22,-.50),(-.38,1.24,.70),5,850),(_l-.05,(.10,1.30,-.42),(-.40,1.24,.70),0,890)],
 [(_l-.04,(-.05,1.40,-.55),(.45,1.25,.72),-3,900),(_m-.35,(.45,1.32,-.62),(.42,1.24,.72),2,900)],
 [(_m-.34,(2.9,1.1,-1.3),(0,1.7,1.8),8,700),(_m+1.2,(1.3,1.6,-2.4),(0,1.8,2.),3,700),(_n+.4,(-.6,1.9,-2.7),(0,1.75,1.8),-3,720),(_o-.05,(-1.9,1.5,-1.9),(0,1.4,1.),-6,760)],
 [(_o-.04,(-1.10,1.05,-.45),(-.40,1.10,.70),6,820),(_o+1.0,(-.55,1.18,-.55),(-.42,1.17,.70),2,870),(_p-.03,(-.20,1.24,-.48),(-.42,1.21,.70),-2,880)],
 [(_p-.02,(-.30,1.50,-.70),(.45,1.26,.72),-6,840),(_p+1.6,(.75,1.38,-.70),(.40,1.25,.72),4,860),(_p+3.2,(1.35,1.45,-1.15),(.05,1.25,.70),7,800),(_q-.02,(.9,1.40,-1.5),(-.05,1.25,.7),4,800)],
 [(_q,(-1.05,1.32,-.60),(-.36,1.22,.70),-6,840),(_r-.05,(-.30,1.27,-.42),(-.40,1.22,.70),-1,900)],
 [(_r-.04,(.20,1.36,-.35),(.48,1.26,.72),3,900),(_s6-.03,(.55,1.33,-.42),(.48,1.26,.72),0,930)],
 [(_s6-.02,(.05,1.28,-.80),(-.10,1.30,.70),2,860),(fv('v12')+.35,(.10,1.22,-1.9),(0,1.75,1.5),-3,760)]],.71,1.22))
def dupla(s,T,**kw):
    """os dois sentados no tronco, com vida própria"""
    B6=T>_o;cv,cr=[k for k in(VI(*VA),VI(*RA))]
    fv_=max(fal(T,'c01',g=1.1),fal(T,'v08'),fal(T,'v09'),fal(T,'v10'),fal(T,'v11'),fal(T,'v12'));fr=max(fal(T,'r05'),fal(T,'r06'),fal(T,'r07'),fal(T,'r08'),fal(T,'r09'));cx_=cpos6(s);ce=VI(1.,5.5,-9.)
    lv=ce if T<_j or _m-.3<T<_n-.05 else (RA+VI(0,0,-.05) if (_j<T<_k+.3 or _l-.1<T<_l+.8 or _p-.1<T<_q+.2 or _r<T<_s6+.2) else cx_);lr=VA if not(_n-.1<T<_n+.9 or _l+.3<T<_l+1.4) else cx_;lr=ce if _p+2.0<T<_p+3.3 else lr;gi=bafo(T,(_i+.1,1.5));pa=bafo(T,(_o-.1,1.7));ap=bafo(T,(_p+1.5,2.6));tem=sm(RO,RO+.1,T)
    vamp6(s,T,VA+VI(0,.01*tem*math.sin(T*50)*0,0),0,modo='senta',bk=1,boca=fv_,sorri=.65*(T<_k)+.35*(_o<T<_p)+.2,ab=.50+.25*gi+.45*(T>_q)*(T<_q+.6),sobe=.4+.4*gi,medo=.45*(T>_q),olha=lv,me=tuple(mx(mx((-230,640,235),(-440,90+50*math.sin(T*2.6),170),gi),(-165,470,215),pa)),md=tuple(mx(mx((230,640,235),(420,90-50*math.sin(T*2.6),170),gi),(165,440,215),pa)),mE='aberta' if gi>.4 else 'mesa',mD='aberta' if gi>.4 else 'mesa',lat=6*math.sin(T*1.3)*(1 if T<_p else .3),cab=(0,-4*gi,8*math.sin(T*1.3+.6)*(1 if T<_p else .4)),incl=6*(T>_q),treme=.25*tem*(T<RO+.8))
    s.g3('vampiro',tuple(RA),T+1.7,0,.25,ch='r',modo='senta',queim=2,boca=fr,mau=.3*(T<_p),sorri=.35*(_l<T<_m),ab=.88+.25*(T>_p),medo=.65*(T>_p),olha=lr,md=tuple(mx((230,640,235),(420,170+40*math.sin(T*6),300),ap)),me=(-230,640,235),mE='mesa',mD='aberta' if ap>.4 else 'mesa',cab=(0,0,4*math.sin(T*.9)),lat=-3*math.sin(T*1.1),incl=5*(T>_p))
def MU(t,d,T):   # dentro da cabeça dele: conversa
    s=S_(T,cam6(T,PM,.02+.10*bafo(T,(RO,.9))+.10*sm(_s6+.8,M0+d,T)),'mente',(0,1,0),0);fr=lambda z:9. if z>-4.2 else 0.;ps,lz=[],[];mun6(s,T,0,0,[lz[0],(-1.35,1.0,-.55)] if lz else [(-1.35,1.,-.55)],None,.75);s.d+=passarela(T,fr,None,None,12)+ps+lua6(LUA0,7.5,fal(T,'c01'),T);dupla(s,T)
    def an(O,Z,T_,t_):
        O=vaga(O,s,Z,T,2.,1.);O=fumo(s,T,O,Z,1.);O=solta(s,T,O,Z,bafo(T,(_i-.9,.8),(_m-.65,.6)));O=fumaca(O,s.cm,Z,T,[VI(x,NY+.05,z) for x,z in((-5,-3),(5,-4),(-8,4),(8,5),(0,-8))],24,.55,.75,(.30,.13,.26),.55,(.4,0,0),4.);return O
    s.p['antes']=an;s.dof=.06*sm(_i,_i+1.,T);s.p['flash']=(1-sm(0,.22,t))**2;s.p['cromo']=.9*(1-sm(0,.5,t));return s
N0=fv('v12')+.40;BO=v0('b01');_t6=v0('v13');_u6=v0('r10');CO_=fv('r10')+.12
PN=planos([[(N0,(-.9,1.0,-3.1),(0,2.6,3.),-4,640),(N0+1.2,(.2,.75,-4.2),(0,6.,14.),2,600),(BO-.1,(1.6,1.1,-5.4),(0,8.6,20.),5,600),(BO+1.0,(.6,1.6,-3.2),(0,8.4,20.),-3,640),(fv('b01'),(0,1.9,-2.2),(0,8.,20.),-6,700)],
 [(fv('b01')+.02,(.9,1.52,-1.05),(-.05,1.45,.4),-7,820),(_u6-.02,(.35,1.55,-1.30),(-.02,1.48,.4),-2,820),(CO_+.02,(0,1.5,-2.0),(0,1.6,.4),3,760)]])
LSO=lambda T:sm(N0+1.1,BO+.1,T)
def NA(t,d,T):   # ela nasce atrás dos dois e engole a lua
    sb=sm(N0+.0,N0+1.7,T);gr=bafo(T,(BO,fv('b01')-BO+.1));s=S_(T,cam6(T,PN,.10+.35*bafo(T,(N0,1.4))+.9*gr),'mente',(0,1,0),0);ms=max(.10,1.15*LSO(T)*(1-sm(BO-.55,BO-.30,T)),1.2*gr*(.8+.2*math.sin(T*30)),.45*(T>fv('b01')));y=-32+28.6*sb;pb=VI(0,y,27.)
    br=((-10+1*math.sin(T),6+9*LSO(T)*(1-sm(BO-.6,BO,T))+5*gr,-7),(10,6+9*LSO(T)*(1-sm(BO-.6,BO,T))+5*gr,-7));Mb,bp=bicho(T,pb,ms,4*math.sin(T*1.1),8*(sb-1)-7*gr-3,1.35,br,1.,(0,-.25+.8*LSO(T)*(T<BO-.4)),mole=.3*(1-sb));vm_=sm(BO-.7,BO+.1,T)
    ps,lz=[],[];mun6(s,T,0,vm_,[(-1.35,1.,-.55)],bp['boca']+VI(0,.5,-2.) if vm_>.05 else None,.7,N0+.1,1+1.5*sb);s.d+=Mb+passarela(T,lambda z:9. if z>-4.2 else (T-_u6)*1.+(z+4.2)*.12,None,None,40)+ps;u=sm(N0+1.0,BO-.45,T)
    if u<1: s.d+=lua6(tuple(desliza_(LUA0-VI(4,0,12),bp['boca']+VI(0,0,2.),u*.999)),6.5*(1-.45*u),.6*(u>.1),T,u*200)
    le_=T>_t6-.5;vo=VI(-.50,1.27+.45*sm(_t6-.4,_t6,T),.70-.45*sm(_t6-.4,_t6,T));ro=VI(.52,1.27+.45*sm(_t6-.5,_t6-.1,T),.72-.45*sm(_t6-.5,_t6-.1,T));em=T>_t6-.05
    bv=bp['boca'];ov=bv if T<_t6+.2 else (VI(.5,1.7,.3) if T<_u6 else None);kv=dict(modo='pe' if em else 'senta',ab=1.1,medo=.9,boca=max(fal(T,'v13'),.35*(T<BO+1.)*(T>N0+.8)),olha=ov,bk=1,grito=.3*(T>N0+1.)*(T<BO));kr=dict(modo='pe' if em else 'senta',ab=1.1,medo=.8,boca=max(fal(T,'r10',g=1.2),.3*(T>BO)*(T<_t6)),olha=bv if T<_u6-.15 else VI(-.5,1.7,.3),queim=2,grito=.35*(T>_u6))
    if em: kv.update(me=(-330,330,260),md=(300,300,280),mE='aberta',mD='aberta');kr.update(me=(-300,300,300),md=(330,360,220),mE='aberta',mD='aberta')
    s.g3('vampiro',tuple(vo),T,0,.25,ch='v',**kv);s.g3('vampiro',tuple(ro),T+1.7,0,.25,ch='r',**kr)
    if vm_>.2: tralha(s,T,bp['boca'],3.,18)
    def an(O,Z,T_,t_):
        for k in range(4): O=CI.faiscas(s.cm,Z,T,N0+.25+.22*k,(-5+3.3*k,.3,26.),(0,1.2,-.3),120,13.,2.0,AGC,O,k,1.4)
        O=fumaca(O,s.cm,Z,T,[VI(x,NY,25.) for x in(-9,-5,0,5,9)],40,6.,1.9,(.42,.30,.40),1.5*sm(N0,N0+.4,T)*(1-.6*sm(BO,BO+1,T)),(0,0,-2.),1.8);O=vaga(O,s,Z,T,2.,1.,200,bp['boca'] if vm_>.3 else None);O=fumo(s,T,O,Z,.8)
        if gr>.05: O=O+cv2.resize(CI.bolas(s.cm,Z,np.stack([bv+(np.array([(a[0]-.5)*26,(a[1]-.35)*18,0])*k+VI(0,0,-26*k)) for a in _pt[:120] for k in[(a[3]+T*1.6)%1]]),.04+.10*_pt[:120,2],np.tile(SB([.5,.9,1.4]),(120,1)),.7*gr*np.ones(120),None),(W,H))
        return O
    s.p['antes']=an;s.p['cromo']=.08*gr;q=gr
    def on(O):
        if q<.05: return O
        r=np.hypot(_rx-540,_ry-760);k=9*q*np.sin(r*.035-T*42)/(r+40);return cv2.remap(O,(_rx+(_rx-540)*k).astype(np.float32),(_ry+(_ry-760)*k).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    s.p['rosto']=on;return s
_1=v0('v14');_2=v0('r11');_3=v0('v15');_4=v0('r12');_5=v0('v16');_6=v0('v17');_7=v0('r13');_8=v0('v18');PA=fv('v16')+.05;SA=_8+.45;FE=fv('v18')+.30
PC=planos([[(CO_,(4.6,2.6,1.6),(0,1.7,1.0),-8,640),(_1-.3,(3.0,1.3,-2.6),(0,2.4,2.2),-3,680),(_1+.5,(-.3,.80,-2.9),(-.1,2.7,3.),4,720),(_2-.03,(-1.4,1.25,-2.0),(-.2,2.,1.4),7,780)],
 [(_2,(1.7,1.75,-.9),(.35,1.62,.45),-6,800),(_3-.15,(.2,1.55,-1.35),(.25,1.62,.45),2,840)],
 [(_3-.14,(-1.3,1.30,-1.3),(-.42,1.62,.0),8,820),(_3+.9,(-.35,1.58,-1.10),(-.45,1.66,.0),0,880),(_4-.05,(.35,1.75,-1.35),(-.35,1.66,.1),-5,860)],
 [(_4-.04,(4.2,8.2,-9.5),(0,2.2,2.),-10,640),(_4+.9,(-1.6,5.2,-7.),(0,2.4,1.8),5,660),(_5-.03,(-2.4,1.9,-3.4),(0,1.9,.8),8,720)],
 [(_5,(.45,1.50,-1.25),(-.45,1.66,.0),-3,860),(_5+1.2,(-.55,1.62,-.95),(-.48,1.68,.0),1,900),(PA+.05,(-1.2,1.50,-1.5),(-.2,1.62,.1),5,820)],
 [(PA+.06,(-1.9,1.15,-3.3),(0,2.8,2.),-6,680),(_7-.05,(.6,1.35,-2.9),(0,2.9,2.),3,700)],
 [(_7-.04,(1.55,1.62,-.70),(.50,1.66,.45),-4,860),(_7+1.4,(.75,1.68,-.72),(.48,1.67,.45),1,900),(_8-.05,(.1,1.66,-.90),(.35,1.67,.4),4,880)],
 [(_8-.04,(-.95,1.35,-1.5),(-.45,1.72,.0),7,820),(SA,(-1.2,.95,-2.2),(-.3,2.4,1.),4,720),(FE-.2,(-.5,1.2,-3.6),(0,5.,5.),-6,660),(FE+.02,(0,1.6,-3.4),(0,5.6,6.),-10,700)]])
def tau6(T):
    """corre, e para em PA"""
    u=T-CO_;p=PA-CO_-.35;return u if u<p else p+.5*min(.7,u-p)*(2-min(.7,u-p)/.7)
def CH(t,d,T):   # correndo da larica e discutindo
    ta=tau6(T);zr=INI-V0*ta;par=sm(PA-.35,PA+.30,T);g=np.interp(T,[CO_,_1,_3,_4,_5,PA,_7,_8,FE],[13.5,12,10.5,12,10,9.6,9.3,8.8,7.5]);fz=1.;kv=dict(boca=max(fal(T,'v14',g=1.15),fal(T,'v15',g=1.1),fal(T,'v16'),fal(T,'v17'),fal(T,'v18',g=1.2)));kr=dict(boca=max(fal(T,'r11',g=1.15),fal(T,'r12',g=1.15),fal(T,'r13')));L=lambda p:VI(*p)+VI(0,0,zr);oV,oR=L((-.5,1.72,0)),L((.52,1.72,.45))
    es=ww('v15','esqueci') if any(lp(w[0])=='esqueci' for w in W_[K_['v15']]) else _3+1.4
    if _1<T<_1+1.0: kv.update(olha=oR)
    if _2<T<_2+1.5: kr.update(olha=oV,mau=.7)
    if _3<T<_4: ide=sm(_3,_3+.15,T)*(1-sm(es-.45,es-.25,T));kv.update(md=(250,-90*ide+300*(1-ide),220),mD='aponta',sobe=1.*ide,sorri=.5*ide,medo=.2+.5*(1-ide),olha=L((0,1.9,-6)))
    if _4<T<_5: kr.update(olha=oV,me=(-330,240+60*math.sin(T*9),330),mE='aberta')
    if _5<T<PA: kv.update(sorri=.35,mau=.4,sobe=.5,ab=.8,medo=.0,olha=L((0,1.8,-6)))
    if par>.25:
        pw=sm(SA,FE,T);kv.update(modo='pe',rumo=180*sm(PA-.2,PA+.25,T) if T<_7-.1 else 180.,olha=L((0,5.5,12)) if T<_7+.2 or T>_7+2. else oR,ab=1.05 if T<_8 else .85,medo=.8*(T<_7)+.3*(_7<T<_8),mau=.6*(T>_8),me=(-300,420,240),md=(300,420,240));kr.update(modo='pe',rumo=180 if T<_7-.1 else 90,olha=L((0,5.5,12)) if T<_7-.1 else (oV if T<_8 else L((0,5.,8))),medo=.6*(T<_7),sorri=.45*(_7<T<_8),ab=1.05 if T<_7 else .72,me=(-260,560,200),md=(tuple(mx((260,560,200),(300,250,330),bafo(T,(_7,2.2))))),mD='aberta')
        kv['fase']=T*8
        if T>SA-.35:   # agacha e pula
            ag=sm(SA-.35,SA-.05,T)*(1-sm(SA-.02,SA+.10,T));w=max(0,T-SA);k=w/(FE-SA)
            if w>0: kv.update(modo='cai',arf=-30*min(1,k*2)+55*k,me=(-430,-120,260),md=(430,-120,260),mE='aberta',mD='aberta',grito=.8,dy=5.8*k-1.5*k*k+.0,dz=g*.92*k,ab=1.1)
            else: kv.update(dy=-.22*ag,incl=22*ag,me=(-330,620,-150*ag),md=(330,620,-150*ag),grito=.4*sm(_8,_8+.2,T))
    m=(.55+.35*math.sin(T*2.6)**2) if T<_8 else .6+.75*sm(_8,FE-.2,T);s=fuga(T,ta,g,PC,.05+.10*(T>_8),m,1.,vv=kv,vr=kr);s.p['flash']=.5*(1-sm(0,.1,t))**2;s.p['fade']=sm(FE-.10,FE,T);return s
E0=FE+.02;NH=.42;EX6=E0+1.55     # noite na boca, mordida, explosão
PE=planos([[(E0,(0,2.1,-2.),(0,2.6,8.),0,640),(E0+NH,(0,2.2,1.),(0,2.4,8.),8,560)],[(E0+NH+.01,(4.5,3.5,-15.),(0,6.4,6.),6,660),(EX6,(-1.2,1.6,-12.5),(0,7.,6.),-5,680),(EX6+.9,(-3.2,1.2,-17.),(0,6.5,4.),-9,600),(EX6+2.2,(1.4,2.6,-20.),(0,5.,3.),4,620)]])
_cq=np.random.default_rng(77);_cs=_cq.integers(0,_SP.shape[0]*_SP.shape[1],520);_cp=_SP.reshape(-1,3)[_cs];_cr=_cq.random((520,6));_peda=(ESF*SB([1,.7,.85,1,1,1,1,1])).copy();_peda[...,:3]*=(.8+.5*hq(_peda[...,6]*2,_peda[...,7]*2))[...,None]
def tl6(T): u=T-EX6;return min(u,.12)+.42*max(0,min(u,1.3)-.12)+max(0,u-1.3)*1.0
def ES_(t,d,T):   # dentro da boca, a mordida e a coxinha estoura
    zz=INI-V0*tau6(FE);D=VI(0,0,zz)
    if T<E0+NH:
        s=S_(T,cam6(T,PE,.3,1.,VI(0,0,zz)),'vazio',(0,1,0),0);u=(T-E0)/NH;ab=(1-u)**1.3;s.si=0.;s.disco=0.;s.est=0;s.via=0;s.p['ceuf']=lambda d,T_:ceu_mente(1.)(d,T_)*1.6;s.p['env']=lambda T_:_ED*0+SB([.02,.03,.12]);s.am=(.12,.03,.02);s.l=[((0,3.,zz+9.),(26,7,2.),.5,0),((0,2.5,zz-5),(14,3,1.),.5,0)];a=np.linspace(-1,1,60);b=np.linspace(0,1,40)
        for sd in(1,-1):
            A6,B6=np.meshgrid(a*3.2,b*13-2);Y=2.4+sd*(.35+2.4*ab)+sd*(1.6-.42*A6**2*.35)*.6;s.d.append((malha(np.stack([A6*1.6,Y+.12*np.sin(A6*7+B6*3),B6+zz],-1),np.stack([A6*.4,B6*.3],-1),None,sd<0,so=True),BOCA))
            for i in range(9): x=(i-4)*.92;s.d.append((tubo3([(x,2.4+sd*(.9+2.4*ab),zz+4.6+.25*x*x*.2),(x,2.4+sd*(.35+2.4*ab),zz+4.55),(x*1.0,2.4+sd*(-.55+2.4*ab),zz+4.45)],[.44,.36,.03],DNT,12)[0],DNT))
        s.fog=.02;s.ex=1.;s.p['flash']=0;s.p['fade']=.85*(1-sm(0,.08,t))+sm(NH-.05,NH,t);s.p['cromo']=.4;return s
    s=S_(T,cam6(T,PE,.05+.5*sm(EX6-.6,EX6,T)+1.3*pul(T,EX6,1.8),1.,D),'mente',(0,1,0),0);u=tl6(T);an_=max(0,T-E0-NH);mast=abs(math.sin(an_*11))*(T<EX6-.45);inc=sm(EX6-.5,EX6,T);bz=zz+14.;pb=VI(0,-3.6,bz);vm_=1-sm(EX6+.1,EX6+1.6,T);boc=pb+VI(0,8,-7)
    fr=lambda z:9. if z>zz-9 else 0.;at=lambda z:(5. if z>zz+2.5 else 0.);ps,lz=postes(T,fr,at,c=cpos6(s));mun6(s,T,zz,vm_,sorted(lz,key=lambda q:abs(q[2]-zz))[:2],None,1.);s.d+=ps
    s.l.append((tuple(pb+VI(0,9,-9 if T<EX6 else -2)),tuple(np.array((120.,62.,16.))*(inc*.8 if T<EX6 else math.exp(-(T-EX6)*1.9)*2.2)),1.2,0))
    if T<EX6: s.d+=passarela(T,fr,at,boc,420);Mb,bp=bicho(T,pb,.05+.22*mast+.10*inc*math.sin(T*47),2*math.sin(T*9)+5*inc*math.sin(T*43),-3,(1+.13*inc+.02*math.sin(T*50)*inc),((-6.5,6.+1.*mast,-9.5),(6.5,6.+1.*mast,-9.5)),1.-1.6*sm(EX6-.6,EX6-.4,T),(0,.0),pisca=.0,mole=.15*mast+.4*inc*math.sin(T*31));s.d+=Mb
    else:
        s.d+=passarela(T,fr,at,boc,420);V6=[]
        c=np.array([0,8.,0])
        for i in range(520):
            q=_cp[i];r=_cr[i];n=(q-c)/(np.linalg.norm(q-c)+1e-6);v=n*(7+15*r[0])+np.array([0,7*r[1],-6*r[2]]);p=pb+q*(1+.02)+v*u*1.5+np.array([0,-6.5*u*u,0])
            if p[1]<NY-.4 or np.linalg.norm(p-cpos6(s))<1.6: continue
            e=(.35+1.15*r[3]**2)*(1-.25*min(1,u));V6.append(roda(_peda,500*r[4]*u+360*r[5],(e,e*(.5+.5*r[1]),e),p,600*(r[0]-.5)*u+90*r[2],500*(r[1]-.5)*u))
        if V6: s.d.append((np.concatenate(V6),CRO))
        w=T-EX6;s.g3('vampiro',tuple(pb+VI(-1.5*u,6.6+5.5*u-6.*u*u,-6-40.*u)),T,0,.3,ch='v',modo='cai',arf=-200*u,me=(-430,-60,200),md=(430,-60,200),mE='aberta',mD='aberta',sorri=.95,boca=.6,ab=1.)
    s.g3('vampiro',(.52,1.72,zz+.45),T,180 if T<EX6+.1 else 150,.25,ch='r',modo='pe',queim=2,ab=1.1,medo=.8,boca=.3+.5*(T>EX6),olha=pb+VI(0,8,-6),me=(-330,-40 if T>EX6 else 420,220),md=(330,-40 if T>EX6 else 420,220),mE='aberta',mD='aberta')
    def an(O,Z,T_,t_):
        O=vaga(O,s,Z,T,zz,1.)
        if T<EX6: return lampejo(O,s.cm,pb+VI(0,9,-8.5),.8*inc**2,(.4,1.2,2.4),1.2)
        w=T-EX6;c=pb+VI(0,8,-3);O=lampejo(O,s.cm,c,1.5*math.exp(-w*5),(.6,1.5,2.6),3.2)
        for k in range(4): O=CI.faiscas(s.cm,Z,EX6+u,EX6+.02*k,tuple(c),(0,.5,-.4),130,24.-3*k,1.1,FAR if k%2 else AGC,O,k,1.6)
        O=fumaca(O,s.cm,Z,u*1.6,[c+VI(x,y,0) for x,y in((-5,-4),(0,-2),(5,-4),(-3,3),(3,3))],44,8.,2.6,(.16,.26,.42),1.2*sm(0,.12,u)*(1-sm(.7,1.4,u)),(0,0,-6.),1.5)
        for k_,cr in enumerate(((1.,.5,.3),(.4,.8,1.8),(1.6,.5,1.5))): O=CI.faiscas(s.cm,Z,EX6+u,EX6+.25+.12*k_,(-6+6*k_,17+2*(k_%2),bz-4),(0,.2,0),90,10.,1.3,SB([np.array(cr)*1.8,np.array(cr)*1.2,np.array(cr)*.8,np.array(cr)*.4]),O,k_+9,1.8)
        return O
    s.p['antes']=an;s.p['flash']=.95*pul(T,EX6,5.)+sm(d-.16,d-.01,t)**2;s.p['cromo']=.3*inc+.45*pul(T,EX6,2.5);s.p['fade']=1-sm(0,.05,t-NH);return s
H0=v0('v19')-.95;_x1=v0('v19');_x2=v0('r14');_x3=v0('v20');_x4=ww('v20','ou')
PH=planos(perto([[(H0,(.9,2.3,-1.55),(0,.85,.7),10,620),(_x1+.2,(.30,1.48,-.65),(0,1.15,.62),3,780),(_x1+1.4,(-.15,1.30,-.22),(0,1.20,.62),-1,880),(_x2-.05,(-.35,1.28,-.12),(0,1.20,.62),-3,900)],
 [(_x2-.04,(.85,1.60,1.25),(-.55,1.30,-1.5),5,740),(_x2+1.3,(-.20,1.48,-.35),(EX,1.38,EZ-.3),0,820),(_x2+2.6,(-.72,1.42,-.80),(EX,1.36,EZ-.5),-3,840),(_x3-.12,(-.95,1.38,-.90),(EX+.02,1.32,EZ-.6),3,860)],
 [(_x3-.11,(-.80,1.15,-.35),(0,1.20,.62),6,840),(_x3+1.3,(-.05,1.26,-.28),(0,1.21,.62),1,880),(_x4+.1,(.40,1.36,-.35),(0,1.20,.62),-3,860),(fv('v20'),(.12,1.30,-.02),(0,1.22,.62),-1,900),(FIM+.05,(.02,1.28,.08),(0,1.22,.62),2,940)]],.62,1.18))
_mig=np.random.default_rng(8).random((26,4))
def HO(t,d,T):   # de volta: barriga cheia, e o reflexo ficou lá
    s=quar6(T,PH,.02,esp=1+.3*(T>_x2-.3)+.4*abs(math.sin(T*7))*(_x2<T<_x3));ol=T>_x2+.15;so=bafo(T,(H0+.35,1.0),(_x3-.35,.45));mo=T>_x4
    if '_cx6' not in globals(): globals()['_cx6']=G3.coxa_()
    for i,a in enumerate(_mig):
        x,z=(-.95+1.9*a[0],-.05-.75*a[1]) if i%3 else (-.98+1.9*a[0],.75+.5*a[1]);y=.025 if i%3 else .57
        if abs(x)<.3 and i%3==0: continue
        s.d+=[(roda(v,a[2]*360,.95,(x,y,z),80+20*a[3],a[2]*200),m) for v,m in _cx6]
    vamp6(s,T,SEN,0,modo='senta',bk=1 if T>_x3-.6 else 0,oD='coxa',boca=max(fal(T,'v19'),fal(T,'v20'),.25*so),sorri=.75*(T<_x2)+.35*(T>_x4),ab=.46+.6*bafo(T,(_x2+.1,1.2)),medo=.6*bafo(T,(_x2+.1,1.8)),sobe=.4+.5*(T>_x4),olha=(VI(EX,1.4,EZ) if ol and not(_x3+.1<T<_x3+1.2 or T>_x4+.1) else cpos6(s)),me=tuple(mx((-70,470,210),(-230,640,235),sm(_x2,_x2+.3,T))),mE='aberta' if T<_x2 else 'mesa',md=tuple(mx((190,430,300),(215,160,310),max(bafo(T,(_x4-.1,3.))*0,bafo(T,(H0+.2,.8))))),mD='solta',incl=-5*(T<_x2),lat=4*math.sin(T*.9),cab=(0,-8*so,7*math.sin(T*1.2)))
    pp0=sm(_x2+1.7,_x2+2.3,T);k=math.sin(T*19);dentro=T>_x2-.25
    if dentro: refl(s,T,o=(EX-.20*pp0,1.72,EZ-.36),boca=max(fal(T,'r14',g=1.2),.3),grito=.3*(_x2<T<_x3),ab=1.1,medo=.9,mau=0.,olha=cpos6(s) if T<_x2+2.1 or T>_x3 else VI(EX+.3,1.2,EZ-1.2),me=(-150,60,375+30*k),md=(150,40,375-30*k),mE='aberta',mD='aberta',treme=.4);pp=sm(_x2+1.9,_x2+2.5,T);s.d+=pastel(T,(EX+.33,-.55+1.52*pp+.05*math.sin(T*9),EZ-.80),.50,180,.5+.5*math.sin(T*12))
    def an(O,Z,T_,t_):
        O=fumo(s,T,O,Z,1.) if T>_x3-.6 else O;O=solta(s,T,O,Z,so) if T>_x3-.6 else O;O=poeira(s,T,(0,.55,.5),H0+.02,.7,(.10,.16,.26),1.4,1.)(O,Z,T,t);P=np.stack([EX+(_pt[:70,0]-.5)*1.3,.1+1.9*((_pt[:70,1]+T*.12*(.5+_pt[:70,2]))%1),EZ+.02+.5*_pt[:70,3]**2],1);return O+cv2.resize(CI.bolas(s.cm,Z,P,.004+.007*_pt[:70,3],np.tile(SB([1.7,.5,1.5]),(70,1)),.5*np.sin(T*2+_pt[:70,2]*30)**2,None),(W,H))
    s.p['antes']=an;s.dof=.075;s.p['flash']=(1-sm(0,.22,t))**2+.8*sm(d-.08,d,t)**2;s.p['cromo']=.8*(1-sm(0,.4,t));return s
CENAS=[(0,F1),(Q0,QN),(M0,MU),(N0,NA),(CO_,CH),(E0,ES_),(H0,HO)]
CENAS=[(round(math.ceil(a*FPS-1e-6)/FPS,5),f_) for a,f_ in CENAS];CORTES[:]=sorted(set(round(c,5) for c in CORTES))
cama_((0,0,0));C3.pronto()
