"""lugar60.py — o espelho, o mundo dentro da cabeça dele e a coxinha devoradora (metros, y para cima, -z = para onde eles correm)"""
from lugar52 import *
from scipy.interpolate import PchipInterpolator as Pch
T0_='k60/t/';F=np.float32
CRO=mat('crosta',T0_+'crosta.jpg',T0_+'crosta_n.png',T0_+'crosta_r.png',c=(1.05,.92,.80),ru=.95,re=1.,nf=1.5);BOCA=mat('bocab',T0_+'boca.jpg',T0_+'boca_n.png',c=(1.5,1.1,1.1),ru=.20,re=1.4,nf=1.2,em=.10);LING=mat('lingb',T0_+'boca.jpg',T0_+'boca_n.png',c=(3.2,3.2,3.4),ru=.22,re=1.3,nf=.8);DNT=mat('dntb',T2+'papel.jpg',c=(1.0,.94,.78),ru=.18,re=1.3);OLB=mat('olb',c=(1.,.93,.72),ru=.10,re=1.2,em=.55);PUP=mat('pupb',c=(.02,.01,.01),ru=.08,re=1.2);IRI=mat('irib',c=(1.,.16,.02),ru=.1,re=1.,em=1.3)
CHM=mat('chaom',T0_+'chaom.jpg',T0_+'chaom_n.jpg','ph/tx/mossy_rock_r.jpg',c=(.95,1.05,1.0),ru=.85,re=.9,nf=2.);TAB=ph('tab6','worn_planks',c=(1.15,.95,.78),ru=.62,re=1.3,nf=1.7);PED=ph('ped6','mossy_rock',c=(.80,.90,1.05),ru=.72,re=1.,nf=2.2);CORD=mat('cord6','ph/tx/rough_linen_d.jpg','ph/tx/rough_linen_n.jpg',c=(.9,.75,.5),ru=.9)
CRI=[mat('cri0',None,'ph/tx/rock_face_03_n.jpg',c=(.10,.75,1.),ru=.10,re=1.6,em=.85,nf=.6),mat('cri1',None,'ph/tx/rock_face_03_n.jpg',c=(1.,.14,.75),ru=.10,re=1.6,em=.85,nf=.6),mat('cri2',None,'ph/tx/rock_face_03_n.jpg',c=(.42,.18,1.),ru=.10,re=1.6,em=.95,nf=.6)]
BRI=[mat('bri0',c=(.25,1.,.95),em=2.4,tipo=2),mat('bri1',c=(1.,.35,.85),em=2.2,tipo=2),mat('bri2',c=(1.,.72,.28),em=3.4,tipo=2)];LAM=mat('lam6',c=(.75,.95,.35),ru=.35,re=.8,em=.10);ROX=mat('rox6',c=(.20,.055,.42),em=.30,tipo=2);PNR=mat('pnr',c=(.10,.045,.02),ru=.6)
NY=-.62       # nível da lagoa
_hq=cv2.imread(B+'k60/t/crosta_h.png',0).astype(F)/255;_hq=cv2.GaussianBlur(_hq,(0,0),3.2,borderType=cv2.BORDER_REFLECT);_hq=(_hq-_hq.min())/(_hq.max()-_hq.min())
def hq(u,v): return cv2.remap(_hq,((u%1)*511).astype(F),((v%1)*511).astype(F),cv2.INTER_LINEAR)
_rr=np.random.default_rng(60)
def rui(x,z,s=0.): return .5*np.sin(x*.9+s)*np.cos(z*.8+s*2)+.28*np.sin(x*2.1+z*1.7+s)+.16*np.sin(x*4.3-z*3.9+s*3)+.08*np.sin(x*9.1+z*8.3)
def cristal(p,h,r,k,rol=0.,pit=0.,yaw=0.):
    q=rev([(0,.62),(.12,.85),(.72,1.),(1.,.02)],6);t=q.copy();P=q[...,:3];a=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9;s=np.sign((a*q[...,3:6].mean(1)).sum(1,keepdims=True));t[...,3:6]=(a*s)[:,None];return roda(t,yaw,(r,h,r),p,pit,rol),CRI[k]
def drusa(p,e,k,n=7,s=0):
    r=np.random.default_rng(900+s)
    for i in range(n): a=r.uniform(0,6.28);q=r.uniform(0,.55)*e;b=r.uniform(8,34)*(q/e*1.6);poe(*cristal((p[0]+q*math.cos(a),p[1]-.1,p[2]+q*math.sin(a)),e*r.uniform(.7,1.9)*(1.2-q/e),e*r.uniform(.12,.22),(k+(i%3==2))%3,-b*math.cos(a),b*math.sin(a),r.uniform(0,60)))
_ob={}
def inst(n,p,e,yaw=0.,rol=0.,pit=0.,**k):
    c=str(k)
    if (n,c) not in _ob: _ob[n,c]=obj(n,(0,0,0),so=True,**k)
    for v,m in _ob[n,c]: poe(roda(v,yaw,e,p,pit,rol),m)
def cogu(p,e,m,rol=0.,luz=0):
    """cogumelo com lamelas que brilham por baixo"""
    cogumelo(p,e,COG[m],rol)
    for i in range(26): a=i/26*6.283;q=quad((0,0,.20),(0,0,.66),(0,.055,.03),BRI[luz],(0,0,1,1),(1,0,0),so=True);poe(roda(roda(q,math.degrees(a),1.,(0,.775,0)),0,e,p,0,rol),BRI[luz])
GRA=[mat('gra0',c=(.16,.42,.10),ru=.55,re=.7,em=.05),mat('gra1',c=(.08,.40,.30),ru=.5,re=.8,em=.10),mat('gra2',c=(.34,.44,.08),ru=.55,re=.7,em=.05)];_tuf=[]
def tufo(p,e,k):
    """tufo de capim com folhas curvas"""
    if not _tuf:
        r=np.random.default_rng(71)
        for j in range(6):
            L=[]
            for i in range(22):
                a=r.uniform(0,6.28);h=r.uniform(.16,.42);b=r.uniform(.05,.26);t=np.linspace(0,1,5);o=r.normal(0,.055,2);C_=np.stack([o[0]+math.cos(a)*b*t**2,h*(t-.18*t**3),o[1]+math.sin(a)*b*t**2],1);w=.0085*(1-t**1.8)+.0004;sd=np.array([-math.sin(a),0,math.cos(a)]);v=malha(np.stack([C_-sd*w[:,None],C_+sd*w[:,None]],1),np.zeros((5,2,2)),None,so=True);v[...,3:6]=v[...,3:6]*.35+np.float32([0,.8,0]);v[...,3:6]/=np.linalg.norm(v[...,3:6],axis=-1,keepdims=True);L.append(v)
            _tuf.append(np.concatenate(L))
    poe(roda(_tuf[k%6],k*77%360,e,p),GRA[(k*7)%3])
def arco(z,s,R=5.4,h=0.):
    """arco de pedra com musgo por cima do caminho"""
    t=np.linspace(-.18,np.pi+.18,64);a=np.linspace(0,2*np.pi,30);T_,A=np.meshgrid(t,a,indexing='ij');cx,cy=np.cos(T_),np.sin(T_);rr=.95+.45*np.sin(T_*3+s)*.5+.40*rui(T_*5+s,A*1.0,s)+.35*np.abs(np.cos(T_))**3;X=cx*(R+rr*np.cos(A));Y=NY-.4+cy*(R*1.05+rr*np.cos(A));Z=z+rr*1.05*np.sin(A)+.8*np.sin(T_*2+s);v=malha(np.stack([X,Y,Z],-1),np.stack([T_*3.2,A*.62],-1),None,so=True);c=np.stack([np.cos(T_)*R,NY-.4+np.sin(T_)*R*1.05,z+.8*np.sin(T_*2+s)],-1);n=v[...,3:6];k=np.sign((n.mean(1)*(v[...,:3].mean(1)-np.stack([c[:-1,:-1].reshape(-1,3)]*2,1).reshape(-1,3))).sum(1));v[...,3:6]*=k[:,None,None];poe(v,CHM)
    for i in range(9): q=.35+i*.30;drusa((math.cos(q)*(R-.75),NY-.4+math.sin(q)*(R*1.05-.75),z+.8*math.sin(q*2+s)-.5),.42,i%3,4,int(s*10)+i) if i%2 else None
def mente():
    r=np.random.default_rng(61)
    # ilha da conversa: chão com relevo
    u=np.linspace(-1,1,190);X,Z=np.meshgrid(u*13,3.2+u*9.5);d=np.sqrt((X/11.5)**2+((Z-3.6)/6.6)**2);beira=np.clip((d-.60)/.42,0,1);Y=-.015+.05*rui(X,Z)*np.clip((np.hypot(X,Z-.2)-1.3)/2,0,1)-1.35*beira**1.4+.95*np.clip((Z-3.2)/5,0,1)*(1-beira)+.30*rui(X*.5,Z*.5,2)*np.clip((Z-2.4)/3,0,1)*(1-beira);poe(malha(np.stack([X,Y,Z],-1),np.stack([X*.30,Z*.30],-1),None,so=True)*F([1,1,1,-1,-1,-1,1,1]) if malha(np.stack([X,Y,Z],-1),np.stack([X,Z],-1),None,so=True)[...,4].mean()<0 else malha(np.stack([X,Y,Z],-1),np.stack([X*.30,Z*.30],-1),None,so=True),CHM)
    alt=lambda x,z:float(np.interp(0,[0],[0])) if 0 else float(Y[int(np.clip((z-3.2)/9.5*95+95,0,189)),int(np.clip(x/13*95+95,0,189))])
    # tronco onde sentam
    P=np.array([(x,.30+.03*math.sin(x*2.2),.86+.10*math.sin(x*1.1)) for x in np.linspace(-1.75,1.75,40)]);rt=.235+.02*np.sin(P[:,0]*5)+.05*np.clip(np.abs(P[:,0])-1.3,0,1);poe(*tubo3(P,rt,CERC,26,1.6,3.))
    for x in(-1.75,1.75): poe(roda(disco3(.27,None,26),0,1.,(x,.30,.86),0,90 if x<0 else -90),TAB)
    for i in range(26):
        a=r.uniform(0,6.28);q=r.uniform(.35,.80);x,z=11.5*q*math.cos(a),3.6+6.6*q*math.sin(a)
        if abs(x)<2.6 and z<3.4: continue
        0
    for i in range(330):
        a=r.uniform(0,6.28);q=math.sqrt(r.uniform(.0,.75));x,z=11.*q*math.cos(a),3.6+6.4*q*math.sin(a)
        if abs(x)<2.1 and -1.<z<1.7 and r.random()<.93: continue
        if abs(x)<1.3 and z<0: continue
        tufo((x,alt(x,z)-.02,z),r.uniform(.6,1.25),i)
    for x,z,e,m,o,l in((-3.4,3.3,2.0,0,8,0),(3.6,2.7,1.45,1,-9,1),(5.6,5.0,3.1,2,-6,0),(-6.3,5.8,3.6,1,6,1),(-2.2,5.6,1.3,2,-5,2),(2.0,6.3,1.9,0,7,2),(-4.9,1.2,.8,1,10,0),(4.9,.8,.62,0,-12,2),(-2.55,1.9,.42,2,8,2),(2.45,1.6,.36,1,-10,0)): cogu((x,alt(x,z)-.05,z),e,m,o,l)
    for x,z,e,k in((-2.9,1.1,.40,0),(3.1,1.5,.5,1),(-5.2,3.4,.9,2),(5.0,3.4,.75,0),(.9,7.2,.9,1),(-7.2,3.2,1.1,0),(7.4,3.,1.2,2)): drusa((x,alt(x,z),z),e,k,8,int(x*10+99))
    for x,z,e in((-2.6,.2,6.),(3.0,.1,7.),(-4.2,.2,11.),(6.,.8,14.),(-7.6,1.6,15.),(2.8,4.4,9.),(-1.6,4.2,7.)): inst('moon_rock_03',(x,alt(x,z)-.06,z),e,r.uniform(0,360),c=(.75,.85,.95))
    # margens dos dois lados, por todo o caminho da fuga
    zz=np.linspace(16,-118,560);us=np.linspace(0,1,46)
    for s in(-1,1):
        U,Z=np.meshgrid(us,zz);b=6.6+1.5*np.sin(Z*.13+s)+1.0*np.sin(Z*.31+s*2);X=s*(b+U**1.25*30);Y=NY-.5+5.2*U**.75*(1+.30*np.sin(Z*.21+s*3))+.85*rui(X*.55,Z*.55,s)*np.clip(U*7,.15,1)+9*np.clip(U-.45,0,1)**1.4*(1+.5*np.sin(Z*.16+s))+.22*rui(X*1.9,Z*1.9,s+1);v=malha(np.stack([X,Y,Z],-1),np.stack([X*.21,Z*.21],-1),None,so=True);v[...,3:6]*=-1 if v[...,4].mean()<0 else 1;poe(v,CHM);G=lambda x,z:float(Y[int(np.clip((16-z)/134*559,0,559)),int(np.clip(((max(0,abs(x)-b[int(np.clip((16-z)/134*559,0,559)),0]))/30)**.8*45,0,45))])
        z=9.
        while z>-112:
            q=r.uniform(.4,3.6);bb=6.6+1.5*math.sin(z*.13+s)+math.sin(z*.31+s*2);x=s*(bb+q);y=G(x,z);k=int(r.integers(7))
            if k in(0,1,2): cogu((x,y-.1,z),r.uniform(1.0,3.6),int(r.integers(3)),-s*r.uniform(2,14),int(r.integers(3)))
            elif k in(3,4): drusa((x-s*.6,y-.1,z),r.uniform(.7,2.0),int(r.integers(3)),8,int(z*7)%991)
            elif k==5:
                for v,m in flor6((x,y+r.uniform(1.8,3.6),z),r.uniform(1.,2.),int(r.integers(4)),rol=s*r.uniform(8,24),pit=-r.uniform(8,28),s=r.random(),ab=r.uniform(.75,1.)): poe(v,m)
            else: inst('moon_rock_03',(x-s*.8,y-.3,z),r.uniform(16,40),r.uniform(0,360),c=(.75,.85,.95))
            if r.random()<.45: x2=s*(bb+r.uniform(5,11));cogu((x2,G(x2,z)-.1,z),r.uniform(3.5,6.5),int(r.integers(3)),-s*r.uniform(0,8),int(r.integers(3)))
            z-=r.uniform(1.3,2.6)
        for k in range(420): z=r.uniform(-85,10);bb=6.6+1.5*math.sin(z*.13+s)+math.sin(z*.31+s*2);x=s*(bb+.3+3.5*r.random()**1.6);tufo((x,G(x,z)-.03,z),r.uniform(1.,2.2),k)
        for k in range(22): z=10-k*5.6+r.uniform(-1,1);x=s*r.uniform(3.0,5.4);inst('moon_rock_03',(x,NY-.12,z),r.uniform(9,22),r.uniform(0,360),c=(.65,.80,.95))
    for i,z in enumerate((-15,-33)): arco(z,.7+i*1.9,5.6+.5*(i%2))
    # ilhas no céu com cachoeira de luz
    for i,(x,y,z,e) in enumerate(((-13,13,8,1.5),(15,16,-6,1.9),(-16,18,-22,2.2),(13,14,-38,1.6),(-12,16,-55,1.8),(17,19,-70,2.3),(-9,21,-92,2.4),(10,17,-100,1.9))):
        for v,m in ilha6((x,y,z),e,i): poe(v,m)
        cogu((x-e*.5,y+e*.45,z-.3),e*.8,i%3,5,i%3);cogu((x+e*.8,y+e*.3,z),e*.45,(i+1)%3,-8,(i+1)%3);drusa((x,y-e*1.0,z-e*.3),e*.5,i%3,5,i+50)
    guarda('mente')
def agua6(T,cz=0.,T0=None,ond=1.):
    """lagoa que espelha o céu"""
    x=np.concatenate([np.linspace(-34,-9,16),np.linspace(-8.6,8.6,120),np.linspace(9,34,16)]);z=np.concatenate([np.linspace(-46,-13,30),np.linspace(-12.6,9,150),np.linspace(9.5,60,40)])+round(cz*2)/2;X,Z=np.meshgrid(x,z)
    def f(X,Z):
        h=ond*(.022*np.sin(X*1.7+T*1.6)+.018*np.sin(Z*2.3-T*2.0+X)+.009*np.sin(X*4.7+Z*4.1+T*2.9))
        if T0 is not None and T>T0: r=np.hypot(X,Z-34);h=h+.30*np.exp(-(T-T0)*.35)*np.sin(r*1.1-(T-T0)*9)*np.exp(-r*.02)*np.clip((T-T0)*2,0,1)
        return h
    Y=f(X,Z);e=.03;nx=-(f(X+e,Z)-f(X-e,Z))/(2*e);nz=-(f(X,Z+e)-f(X,Z-e))/(2*e);n=np.stack([nx,np.ones_like(X),nz],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);G=np.concatenate([np.stack([X,Y+NY,Z],-1),n,np.stack([X*.30+T*.02,Z*.30-T*.03],-1)],-1);a,b,c_,d=G[:-1,:-1],G[:-1,1:],G[1:,1:],G[1:,:-1];return [(np.stack([np.stack([a,b,c_],2),np.stack([a,c_,d],2)],2).reshape(-1,3,8).astype(F),LAG)]
# ---- passarela que nasce na frente e é engolida atrás
_tb=caixa((-1.12,-.07,-.155),(1.12,0,.155),TAB,.9,so=True);PZ=.35;_pr=np.random.default_rng(3).random((420,6))
def desliza_(p,alvo,u):
    """caminho de quem é sugado: gira e entra na boca"""
    p=np.array(p,float);a=np.array(alvo,float);k=min(1.,u);e=k*k*(3-2*k);q=p*(1-e)+a*e;w=math.sin(k*math.pi);an=k*7+p[0];return q+np.array([math.cos(an)*2.6*w,2.6*w+math.sin(an)*2.*w,0])
def passarela(T,frente,atras=None,alvo=None,ate=400):
    """frente(z) = segundos desde que a tábua nasceu; atras(z) = segundos desde que foi arrancada"""
    V=[]
    for i in range(ate):
        z=-.95-i*PZ;a=frente(z)
        if a<=0: continue
        r=_pr[i%420];y=-1.6*math.exp(-a*7)*math.cos(a*13) if a<1.2 else 0.;p=np.array([.05*(r[0]-.5)+.30*math.sin(z*.07)*0,y+.02*math.sin(T*2+z*.8),z]);yw=(r[1]-.5)*5;pt=0.;rl=(r[2]-.5)*2;e=1.
        b=atras(z) if atras else 0
        if b>0:
            u=b/(1.05+.5*r[3])
            if u>=1: continue
            p=desliza_(p,alvo,u**1.5);yw+=500*u*(r[4]-.5);pt+=700*u*(r[5]-.5);rl+=400*u*(r[3]-.5);e=1-.55*max(0,u-.6)
        V.append(roda(_tb,yw,(.94+.10*r[4])*e,p,pt,rl))
    return [(np.concatenate(V),TAB)] if V else []
def postes(T,frente,atras=None,cada=4.2,c=None):
    """postes com cogumelo-lanterna; devolve malhas e as luzes"""
    R=[];L=[]
    for i in range(26):
        z=-2.2-i*cada;a=frente(z)
        if a<=0 or(atras and atras(z)>0): continue
        s=-1 if i%2 else 1;x=s*1.75
        if c is not None and math.hypot(x-c[0],z-c[2])<1.25: continue
        k=min(1.,1-math.exp(-a*6)*math.cos(a*11));y=-1.9*(1-k);R.append((tubo3([(x,NY-.6+y,z),(x+.02*s,.5+y,z),(x-.03*s,1.42+y,z)],[.055,.045,.035],CERC,8)[0],CERC));t=np.linspace(0,np.pi/2,9);R.append((roda(rev([(.12*math.sin(q),.21*math.cos(q)) for q in t],18),0,1.,(x-.03*s,1.42+y,z)),COG[i%3]));R.append((roda(ESF,0,(.085,.075,.085),(x-.03*s,1.40+y,z)),BRI[2]));L.append((x-.03*s,1.28+y,z))
    return R,L
def lua6(p,r,fala=0.,T=0.,rol=0.): return [(roda(face3(r),0,1.,p,0,rol+5*math.sin(T*.6)),LUA2 if fala>.25 else LUA1)]
def tc(P,r,m,n=12): R_=float(np.mean(r));return tubo3(P,r,m,n,.115,max(.12,6.283*R_*.115))[0]
# ================= A COXINHA DEVORADORA
_f=Pch([0,.03,.10,.22,.36,.52,.66,.78,.88,.95,1.],[0,.52,.84,1.,.965,.80,.56,.345,.185,.095,.0]);HB=22.;RB=8.4
_s=np.linspace(-1,1,230);_A=np.pi*np.sign(_s)*(.42*np.abs(_s)+.58*np.abs(_s)**2.4);_V=np.linspace(0,1,170)**1.05;_A2,_V2=np.meshgrid(_A,_V)
def _sup(a,v): r=RB*_f(np.clip(v,0,1));return np.stack([np.sin(a)*r,v*HB,-np.cos(a)*r],-1)
_H1=hq(_A2*RB/7.,_V2*HB/7.)*.26+hq(_A2*RB/19.+.3,_V2*HB/19.)*.80;_SP=_sup(_A2,_V2);_SN=np.stack([np.sin(_A2),.35+0*_A2,-np.cos(_A2)],-1);_DS=_SN*((_H1-.45)*np.clip(_f(_V2)*2,0,1))[...,None];_SB=_SP;_SP=_SP+_DS
def bicho(T,p,m=.5,yaw=0.,inc=0.,esc=1.,bra=None,raiva=1.,olha=(0,0),pisca=0.,mole=0.):
    """m boca 0..1.3; inc inclina para a frente; bra=((x,y,z) mão E, mão D) no corpo; devolve malhas e pontos"""
    vm=.375;vh=.018+.150*m;aw=.62+.20*m;q=np.sqrt((_A2/aw)**2+((_V2-vm+.045*m*0)/vh)**2);ce=.035*np.cos(np.clip(_A2/aw,-1.6,1.6)*np.pi/2)   # sorriso torto
    q=np.sqrt((_A2/aw)**2+((_V2-vm-ce*0-.03*(np.abs(_A2)/aw)**2)/vh)**2);P=_SB+_DS*np.clip((q-.95)*1.6,.12,1)[...,None];res=1+.012*math.sin(T*3.1);P[...,0]*=res;P[...,2]*=res
    d=np.clip(1-q,0,1);P[...,2]+=(np.minimum(1,d*2.6)**.6*7.2)*min(1,m*3+.15);P[...,0]*=1-.12*np.minimum(1,d*2);sobr=np.exp(-((q-1.10)/.13)**2)*.38;P+=_SN*sobr[...,None];P[...,1]-=np.where(_V2<vm,1,0)*np.exp(-((_A2/1.2)**2))*np.clip((_V2)/.3,0,1)*1.1*m
    if mole: P[...,0]+=mole*np.sin(_V2*6+T*7)*_V2*1.2
    v=malha(P,np.stack([_A2*RB/8.7,-_V2*HB/8.7],-1),None,so=True);c=v[...,:3].mean(1);fo=np.sign((v[...,3:6].mean(1)*(c-np.array([0,9.,0]))).sum(1).mean());v[...,3:6]*=fo;qt=(lambda G:np.stack([np.stack([G[:-1,:-1],G[:-1,1:],G[1:,1:]],-1),np.stack([G[:-1,:-1],G[1:,1:],G[1:,:-1]],-1)],2).reshape(-1,3))(q).mean(1);den=qt<.965;R=[(v[~den],CRO),(v[den],BOCA)]
    bo=lambda t,k=1.,z=0.:(lambda a,y:_sup(a,y)+np.array([0,(-1.1*m*math.exp(-(a/1.2)**2)*min(1,y/.3) if y<vm else 0),z]))(aw*k*math.cos(t),vm+.03*(abs(math.cos(t))*k)**2+vh*k*math.sin(t))
    L=np.array([bo(t) for t in np.linspace(0,2*np.pi,72)]);R.append((tc(L+np.array([0,0,-.08]),.42+.10*np.sin(np.arange(72)*1.7)*.6,CRO,12),CRO))
    for fila,(k,z,n,h) in enumerate(((.93,.25,12,1.75),(.80,1.5,10,1.35))):
        for lado in(1,-1):
            for i in range(n):
                t=np.pi*(.10+.80*(i+.5*fila)/(n-1+.5*fila));g=bo(lado*t,k,z);e=h*(.75+.45*((i*7+fila*3)%5)/4)*(.55+.45*math.sin(t))*min(1.15,.35+m*1.1);R.append((tubo3([g+np.array([0,lado*.25,0]),g-np.array([0,lado*e*.45,-.05]),g-np.array([0,lado*e,.12])],[.40,.30,.02],DNT,8)[0],DNT))
    yl=_sup(0,vm-vh*.55)[1]-1.0*m;on=.25*math.sin(T*5);t=np.linspace(0,1,14);LP=np.stack([.5*np.sin(t*3+T*3)*t,yl+on*t+1.0*np.sin(t*2.4)*m-1.1*t**3*m,-2.0-RB*.93*t],1);w=tubo3(LP,2.3*np.sqrt(np.clip(1-(t-.35)**2*2.1,.02,1)),LING,18,2.,2.)[0];R.append((w,LING))
    olhos=[]
    for s in(-1,1):
        c=_sup(np.array(s*.36),np.array(.625))+np.array([0,0,.10]);ey=1.25;olhos.append(c);R.append((roda(ESF,0,ey,tuple(c)),OLB));dr=np.array([olha[0]-s*.10,olha[1],-1.]);dr/=np.linalg.norm(dr);R.append((roda(ESF,0,.70,tuple(c+dr*.68)),IRI));R.append((roda(ESF,0,(.30,.52,.30),tuple(c+dr*1.13)),PUP))
        fe=.35+.65*pisca;g=np.array([c+np.array([x_,1.05-.55*raiva*(1-(s*x_+1.5)/3)*1.5-1.1*pisca+.25*math.cos(x_),-.95+.12*x_*x_]) for x_ in np.linspace(-1.6,1.6,9)]);R.append((tc(g,[.18,.42,.55,.62,.62,.58,.5,.38,.15],CRO,10),CRO))
    bra=bra or((-9.5,7.+math.sin(T*2),-6.5),(9.5,7.-math.sin(T*2.2),-6.5));mao=[]
    for s,h in zip((-1,1),bra):
        o=_sup(np.array(s*1.45),np.array(.40))*np.array([.9,1,.9]);h=np.array(h,float);co=(o+h)/2+np.array([s*2.6,-1.2,1.]);Q=suave([o,o*.6+co*.4+np.array([s*.6,.3,0]),co,h],22);R.append((tc(Q,np.linspace(1.75,1.05,22)+.12*np.sin(np.arange(22)*2.1),CRO,20),CRO));R.append((roda(ESF,0,(1.5,1.35,1.2),tuple(h)),CRO));di=h-co;di/=np.linalg.norm(di);la=np.cross(di,[0,1,0]);la/=np.linalg.norm(la)+1e-6;ci=np.cross(la,di)
        for k in range(4): f=(k-1.4)*.62;a=h+la*f+di*.7;b=a+di*1.3+la*f*.5+ci*.25;e=b+di*.9-ci*.9;R.append((tc([a,b,e],[.52,.46,.30],CRO,12),CRO));R.append((tubo3([e,e+di*.35-ci*.75],[.27,.02],DNT,7)[0],DNT))
        mao.append(h)
    out=[(roda(v_,yaw,esc,p,inc),m_) for v_,m_ in R];W_=lambda q:roda(np.array([[[*q,0,1,0,0,0]]*3],F),yaw,esc,p,inc)[0,0,:3].astype(float);return out,dict(boca=W_((0,HB*vm-.4*m,-RB*.75)),olhos=[W_(c+np.array([0,0,-1.6])) for c in olhos],topo=W_((0,HB,0)),pe=W_((0,0,-RB*.8)))
def pastel(T,p,e=1.,yaw=0.,m=.5):
    """pastel com cara, pequeno terror do final"""
    u=np.linspace(0,np.pi,40);w=np.linspace(0,1,18);U,Wv=np.meshgrid(u,w);X=np.cos(U)*Wv*1.0;Y=np.sin(U)*Wv*.78;b=np.clip(1-Wv/.86,0,1);fo=np.clip(np.sin(U)*Wv*3,0,1);gr=.24*np.sqrt(b)*fo+.03*hq(X*.5,Y*.5)*(b>0)+.03;Z=-gr-.02*np.sin(U*34)*(Wv>.84);v=malha(np.stack([X,Y,Z],-1),np.stack([X*.6,Y*.6],-1),None,so=True);v[...,3:6]*=-1 if v[...,5].mean()>0 else 1;R=[(v,CRO)];q=v.copy();q[...,2]*=-1;q[...,5]*=-1;R.append((q,CRO))
    for s in(-1,1): R+=[(roda(ESF,0,.125,(s*.24,.46,-.20)),OLB),(roda(ESF,0,.066,(s*.225,.46,-.29)),IRI),(roda(ESF,0,.030,(s*.22,.46,-.345)),PUP)]
    R.append((roda(ESF,0,(.34,.05+.11*m,.07),(0,.19,-.225)),BOCA))
    for i in range(7):
        x=(i-3)*.085;R+=[(tubo3([(x,.19+(.05+.10*m)*math.sqrt(1-(x/.34)**2),-.27),(x,.20+.02*(1-m),-.30)],[.036,.004],DNT,6)[0],DNT)]
    return [(roda(v_,yaw,e,p,0,8*math.sin(T*9)),m_) for v_,m_ in R]
def mini(T=0.,mord=1.):
    """a coxinha pequena, mordida, para a mão"""
    t=np.linspace(0,1,24);r=_f(t)*.036;P=np.stack([t*0,(t*.105 if not mord else np.minimum(t,.62)*.105),t*0],1);R=[(tubo3(P,np.maximum(r,.0004) if not mord else np.where(t<.62,r,np.maximum(0,.021*(1-(t-.62)/.38))),CRO,18,.3,1.)[0],CRO)];return R
# ================= O ESPELHO
EX,EZ=-.86,-1.86;ES=2.86
def espelho_():
    v,m=obj('ornate_mirror_01',(0,0,0),so=True)[0];P=v[...,:3];a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1);z=P[...,2].mean(1);vid=((np.abs(z+.0037)<.0006)|(np.abs(z+.0074)<.0006))&(np.abs(v[:,0,5])>.9)
    poe(roda(v[~vid],0,(ES,ES,ES*1.5),(EX,.02+.41*ES,EZ)),m);x0,x1,y0,y1=EX-.225*ES,EX+.225*ES,.003,.02+(.41+.27)*ES
    for q in((quad((x0,y0,EZ-1.25),(x1-x0,0,0),(0,y1-y0,0),ROX,(0,0,1,1),(0,0,1),so=True)),(quad((x0,y0,EZ-1.25),(0,0,1.24),(0,y1-y0,0),ROX,(0,0,1,1),(1,0,0),so=True)),(quad((x1,y0,EZ-1.25),(0,0,1.24),(0,y1-y0,0),ROX,(0,0,1,1),(-1,0,0),so=True)),(quad((x0,y1,EZ-1.25),(x1-x0,0,0),(0,0,1.24),ROX,(0,0,1,1),(0,-1,0),so=True)),(quad((x0,y0,EZ-1.25),(x1-x0,0,0),(0,0,1.24),PNR,(0,0,1,1),(0,1,0),so=True))): poe(q,ROX if q[0,0,4]<.5 else PNR)
def parede_():
    """parede de tijolo atrás do espelho, com o vão onde mora o reflexo"""
    x0,x1,y1=EX-.215*ES,EX+.215*ES,.02+(.41+.10)*ES;z=EZ-.03;R=.215*ES
    def pe(P): P=np.array(P,float);v=np.zeros((len(P),3,8),F);v[...,:3]=P;v[...,3:6]=(0,0,1);v[...,6]=P[...,0]/1.35;v[...,7]=1-P[...,1]/1.35;return v
    T_=[]
    for a,b,c,d in((-2.45,0,x0,3.),(x1,0,2.45,3.)): T_+=[[(a,b,z),(c,b,z),(c,d,z)],[(a,b,z),(c,d,z),(a,d,z)]]
    q=np.linspace(np.pi,0,40);cx=(x0+x1)/2;A=[(cx+R*math.cos(a),y1+R*.62*math.sin(a)) for a in q]
    for a,b in zip(A,A[1:]): T_+=[[(*a,z),(*b,z),(b[0],3.,z)],[(*a,z),(b[0],3.,z),(a[0],3.,z)]]
    poe(pe(T_),BAI)
def quarto60():
    v,m=SETS['quarto'][0];c=v[...,:3].mean(1);k=~((c[:,0]>-1.64)&(c[:,0]<-1.12)&(c[:,1]>1.)&(c[:,1]<2.36)&(c[:,2]>2.27)&(c[:,2]<2.37));poe(v[k],0);EM[-1]=np.asarray(m)[k];espelho_();parede_();v=obj('vintage_oil_lamp',(0,0,0),so=True)
    obj('ClassicNightstand_01',(1.62,0,.95),yaw=180,esc=.85);inst('vintage_oil_lamp',(1.55,.52,.9),.9);obj('potted_plant_04',(1.95,0,-1.5),esc=2.4);obj('vintage_radio_transceiver',(-1.75,0,.95),yaw=150,esc=1.1)
    guarda('quarto60')
quarto60();mente()
