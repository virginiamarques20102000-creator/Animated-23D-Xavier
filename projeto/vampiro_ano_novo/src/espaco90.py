# ===================================================== O ESPAÇO: planetas com cara, cadeira de praia, rojão, moto
T9='k90/t/'
PSK={n:mat('pl_'+n,T9+f'{n}.jpg',T9+f'{n}_n.jpg',c=c,ru=.8,re=.35,nf=.22) for n,c in dict(jupiter=(1.,.97,.92),saturno=(1.,.95,.86),marte=(1.05,.95,.9),venus=(1.,.95,.88),netuno=(1.,1.,1.05),plutao=(1.,.95,.9)).items()}
PSK['terra']=mat('pl_terra','k31/terra/earth-blue-marble.jpg',c=(1.9,1.9,1.75),ru=.45,re=.6);SOLM=mat('solm',T9+'sol.jpg',c=(1.,.92,.75),em=2.6,tipo=2)
PAL={n:mat('pa_'+n,c=c,ru=.7,tipo=11) for n,c in dict(jupiter=(.62,.33,.18),saturno=(.74,.56,.30),marte=(.55,.15,.07),venus=(.80,.50,.15),netuno=(.07,.24,.66),plutao=(.50,.36,.27),terra=(.06,.24,.50),sol=(.95,.45,.05)).items()}
BOCM=mat('bocm',c=(.05,.008,.012),ru=.6);LINM=mat('linm',c=(.80,.16,.18),ru=.35,re=1.,tipo=11);DENM=mat('denm',c=(.96,.94,.86),ru=.3,re=.8,tipo=11);OLB=mat('olb',c=(1.,.80,.76),ru=.16,re=1.3);VEI=mat('vei',c=(.80,.05,.05),ru=.5);PRE9=mat('pre9',c=(.012,.010,.014),ru=.35,re=1.);BRI9=mat('bri9',c=(1.,1.,1.),em=1.6,tipo=2);LENT=mat('lent',c=(.012,.012,.02),ru=.05,re=3.);SUO=mat('suo',c=(.55,.82,1.),ru=.06,re=2.4)
IRI={n:mat('ir_'+n,c=c,ru=.2,re=1.,tipo=11) for n,c in dict(jupiter=(.34,.16,.05),saturno=(.40,.28,.06),marte=(.10,.06,.05),venus=(.12,.36,.12),netuno=(.04,.14,.30),plutao=(.20,.12,.08),terra=(.05,.34,.16)).items()}
def _esf9(nu=96,nv=48):
    U,V=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1));a=U*2*np.pi;b=np.clip(V,.002,.998)*np.pi;P=np.stack([np.sin(b)*np.cos(a),np.cos(b),np.sin(b)*np.sin(a)],-1);v=malha(P,np.stack([U,V],-1),None,so=True);v[...,3:6]=v[...,:3];return v
ESF9=_esf9();ESB=_esf9(28,16);_g9=np.random.default_rng(12);_ve=[(_g9.uniform(0,6.28),_g9.uniform(.45,.75),_g9.uniform(-.5,.5)) for _ in range(9)]
fc9=lambda x,y,k=1.:np.stack([np.asarray(x,float)*k,np.asarray(y,float)*k,-np.sqrt(np.clip(1-np.asarray(x,float)**2-np.asarray(y,float)**2,.02,1))*k],-1)
def _gr9(P,m): v=malha(P,np.zeros(P.shape[:2]+(2,)),None,so=True);s=np.sign((v[...,:3]*v[...,3:6]).sum(-1).mean());v[...,3:6]*=s if s else 1;return (v,m)
def planeta(n,p,R,T,yaw=0.,pit=0.,rol=0.,ab=.5,boca=0.,sorri=.35,olha=(0,0),sob=0.,bravo=0.,giro=None,am=0.,suor=0.,cara=True,ol=1.,careta=0.):
    """planeta chapado; olha para -z com yaw 0. ab = pálpebra aberta, sorri -1..1, sob = sobrancelha em pé, am = amassa (squash)"""
    R_=[];g=giro if giro is not None else T*6;v=roda(ESF9,g);R_+=[(v,PSK[n])];C_=[(casca(v,.016),G3CON)]
    if cara:
        ex,ey,re_=.30,.20,.235*ol;pk=(T+R*3.1)%3.1;ab=ab*(1-max(0.,1-abs(pk-.1)/.1)) if ab>.12 else ab;L=PAL[n]
        for s in(-1,1):
            c=fc9(s*ex,ey,.955);E=np.array([re_,re_*1.10,re_*.62]);R_.append((roda(ESB,0,E,c),OLB));C_.append((casca(roda(ESB,0,E,c),.012),G3CON));lx,ly=np.clip(olha[0],-1,1)*.48,np.clip(olha[1],-1,1)*.48;sup=lambda x,y,k=1.:c+E*np.array([x,y,-math.sqrt(max(.04,1-x*x-y*y))])*k
            for a,r,w in _ve: t=np.linspace(0,1,7)[:,None];P=np.array([sup(math.cos(a+w*q*.6)*(.97-(.97-r)*q),math.sin(a+w*q*.6)*(.97-(.97-r)*q),1.004) for q in t[:,0]]);R_.append((tubo3(P,np.linspace(.0062,.0015,7),VEI,5)[0],VEI))
            i=sup(lx,ly,1.);R_+=[(roda(ESB,0,(.105*ol,.110*ol,.019),i),IRI[n]),(roda(ESB,0,((.052+.012*(1-ab))*ol,(.055+.012*(1-ab))*ol,(.013)),i+[0,0,-.010]),PRE9),(roda(ESB,0,(.019*ol,.019*ol,.010),i+[-.035,.040,-.018]),BRI9)]
            for cima_ in(1,0):   # pálpebras de visor
                f0=math.radians((-52+124*min(1.1,ab)) if cima_ else -44-16*ab);f1=math.radians(118 if cima_ else -118);A,B_=np.meshgrid(np.linspace(.0,np.pi,22),np.linspace(f0,f1,9));tl=math.radians((10*s*(1 if n!='marte' else -1)-16*s*bravo)*cima_);X,Y,Z_=np.cos(A),np.sin(A)*np.sin(B_),-np.sin(A)*np.cos(B_);X,Y=X*math.cos(tl)-Y*math.sin(tl),X*math.sin(tl)+Y*math.cos(tl);Q=np.stack([X,Y,Z_],-1)*E*np.array([1.085,1.085,1.24])
                v=malha(Q,np.zeros(Q.shape[:2]+(2,)),None,so=True);v[...,3:6]*=np.sign((v[...,:3]*v[...,3:6]).sum(-1).mean());v=v.copy();v[...,:3]+=F(c);R_.append((v,L));R_.append((tubo3(Q[0]*1.01+c,.013 if cima_ else .008,PRE9,7)[0],PRE9))
            t=np.linspace(-1,1,9);yb=ey+re_*1.28+.05*sob+.03*(1-t*t)*(1+sob)-.07*bravo*(-s*t)*1.-.02*(1-ab)+.05*careta*s*t;R_.append((tubo3(fc9(s*ex+t*.185,yb,1.035),.030*(1-.55*np.abs(t)**2.5),PRE9,9)[0],PRE9))
        w=.27+.10*max(0,sorri)-.07*boca;x=np.linspace(-1,1,25);m0=-.27-.02*sorri;yu=m0+(.13*sorri)*x**2+.015*np.cos(x*9)*.2;o=.004+.30*boca;yl=yu-o*np.sqrt(np.clip(1-x**2,0,1))**.8
        if o>.02:
            k=np.linspace(0,1,7)[:,None];R_.append(_gr9(fc9(np.tile(x*w,(7,1)),yu+(yl-yu)*k,1.008),BOCM));kt=np.linspace(.50,1.,6)[:,None];xt=x*.72;R_.append(_gr9(fc9(np.tile(xt*w,(6,1)),np.interp(xt,x,yu)+(np.interp(xt,x,yl)-np.interp(xt,x,yu))*(kt+(1-kt)*.35*xt**2)*.985,1.016),LINM));h=min(.055,o*.42);R_.append(_gr9(fc9(np.tile(x*w*.90,(4,1)),np.interp(x*.9,x,yu)-h*np.linspace(0,1,4)[:,None]*np.sqrt(np.clip(1-x**4,0,1)),1.020),DENM))
            a=np.concatenate([np.stack([x*w,yu],1),np.stack([x[::-1]*w,yl[::-1]],1)[1:]]);R_.append((tubo3(fc9(a[:,0],a[:,1],1.018),.018,L,8)[0],L));R_.append((tubo3(fc9(a[:,0],a[:,1],1.006),.030,PRE9,8)[0],PRE9))
        else: R_.append((tubo3(fc9(x*w,yu,1.012),.017*(1-.5*np.abs(x)**4),PRE9,8)[0],PRE9))
        for s in(-1,1): R_.append((tubo3(fc9(s*(w+.02)+np.linspace(-.02,.03,5)*s,yu[-1]+np.array([-.045,-.02,0,.025,.04]),1.008),.011,PRE9,6)[0],PRE9))
        if suor:
            for i in range(7): u=(T*.55+i*.37)%1;x0=(-.55,.58,-.36,.40,-.70,.72,.02)[i];y0=(.52,.50,.72,.74,.1,.05,.80)[i]-.55*u*u;R_.append((roda(ESB,0,(.022,.034,.018),fc9(x0,y0,1.01)),SUO))
    M_=np.array([1+am*.5,1-am,1+am*.5])*R;o=[(roda(v,yaw,M_,p,pit,rol),m) for v,m in R_+C_];q=lambda x,y,k=1.:roda(np.array([[[*fc9(x,y,k),0,0,1,0,0]]*3],F),yaw,M_,p,pit,rol)[0,0,:3].astype(float)
    bx=(.16,m0-.03) if cara else (0,0);return o,dict(boca=q(*bx,1.02),fora=q(bx[0]*1.1,bx[1],1.5),topo=q(0,.9,1.1),olhos=q(0,.2),q=q,p=np.array(p,float),R=R)
def becko(pt,L=1.,T=0.,aceso=1.,e=1.):
    """baseado na boca do planeta; devolve malha e a ponta acesa"""
    d=pt['fora']-pt['boca'];d=d/np.linalg.norm(d)+np.array([.25,.10+.03*math.sin(T*2),0]);M_,f=bomba((0,0,0),d,1.2,aceso,0.,T);s=L*pt['R']*.62;return [(roda(v,0,s,pt['boca']),m) for v,m in M_],pt['boca']+np.array(f)*s
def oculos(p,R,yaw=0.,pit=0.):
    """óculos escuros do Sol"""
    O=[]
    for s in(-1,1):
        t=np.linspace(0,2*np.pi,40);rr=(.245*(np.abs(np.cos(t))**3.2+np.abs(np.sin(t))**3.2)**(-1/3.2));k=np.linspace(0,1,7)[:,None];X=s*.29+rr*np.cos(t)*k*1.06;Y=.17+rr*np.sin(t)*k*.86;O.append(_gr9(fc9(X,Y,1.055),LENT));O.append((tubo3(fc9(X[-1],Y[-1],1.055),.020,PRE9,8)[0],PRE9))
    O.append((tubo3(fc9(np.linspace(-.09,.09,7),.27+0*np.linspace(0,1,7),1.07),.022,PRE9,8)[0],PRE9));x=np.linspace(-1,1,21);O.append((tubo3(fc9(x*.30,-.34+.10*x**2+.03*x,1.02),.022*(1-.5*np.abs(x)**4),PRE9,8)[0],PRE9));return [(roda(v,yaw,R,p,pit),m) for v,m in O]
LISM=mat('lism',T9+'listra.jpg','ph/tx/rough_linen_n.jpg',c=(1.,1.,1.),ru=.85,tipo=11);CHEG=mat('cheg',T9+'chegada.jpg','ph/tx/rough_linen_n.jpg',ru=.8);NOTA=mat('nota',T9+'nota.jpg',c=(1.,1.,1.),ru=.7);NOTB=mat('notb',c=(1.,.30,.04),em=5.,tipo=2);ALU=mat('alu9',c=(.72,.74,.78),ru=.25,me=.6,re=1.6)
def cadeira(p,yaw=0.,pit=0.,rol=0.):
    """cadeira de praia listrada; encosto para trás (+z), quem senta olha para -z"""
    R=[];S=suave([(0,.36,-.26),(0,.315,-.05),(0,.30,.14),(0,.42,.30),(0,.72,.46),(0,1.02,.60)],26);X=np.linspace(-.27,.27,7)
    for dy,sg in((0,1),(-.012,-1)):
        P=np.stack([np.tile(X,(26,1)),S[:,1:2]-.03*np.cos(X/.27*1.5)[None]+dy,np.tile(S[:,2:3],(1,7))],-1);U,V=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1.,26));v=malha(P,np.stack([U,V],-1),None,so=True);n=v[...,3:6];v[...,3:6]*=np.sign((n*F([0,1,-.6])).sum(-1).mean())*sg;R.append((v,LISM))
    for s in(-1,1): x=s*.29;R+=[tubo3(S+[x,0,0],.014,ALU,9),tubo3([(x,.37,-.27),(x,.02,-.10),(x,.0,.10)],.012,ALU,8),tubo3([(x,.0,-.20),(x,.30,.16),(x,.55,.36)],.012,ALU,8),tubo3([(x,.56,.37),(x,.55,.05),(x,.52,-.16),(x,.34,-.22)],.013,ALU,8),(roda(caixa((-.03,-.012,-.17),(.03,.012,.17),DENM,so=True),0,1.,(x,.565,.02)),DENM)]
    R+=[tubo3([(-.29,a,b),(.29,a,b)],.012,ALU,8) for a,b in((.36,-.26),(1.02,.60),(.0,.10),(.0,-.20))];return [(roda(v,yaw,1.,p,pit,rol),m) for v,m in R]
RJV=[mat('rj0',c=(.90,.04,.05),ru=.35,re=1.,tipo=11),mat('rj1',c=(.98,.80,.10),ru=.35,re=1.,tipo=11),mat('rj2',c=(.05,.20,.75),ru=.35,re=1.,tipo=11)]
def rojao9(p,d,e=1.,pav=1.,bico=1):
    """rojão: p = meio do tubo, d = para onde aponta; devolve malhas, rabo e ponta do pavio"""
    d,u,w=_eixo(d);p=np.array(p,float);K=lambda a,b,r0,r1,m,n=18:(tubo3([p+d*(a+(b-a)*t)*e for t in(0,.001,.5,.999,1.)],np.array([.001,r0,(r0+r1)/2,r1,.001])*e,m,n)[0],m);R=[K(-.17,.17,.052,.052,RJV[0]),K(-.172,-.14,.054,.054,RJV[1]),K(.14,.172,.054,.054,RJV[1]),K(.17,.30,.066,.003,RJV[2])];t=np.linspace(0,1,60);h=.0535*e
    for k in(0,1): a=t*9+k*math.pi;R.append((tubo3(p+d*((-.12+.24*t)*e)[:,None]+h*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w),.0085*e,RJV[1],6)[0],RJV[1]))
    R.append((tubo3([p-d*.02*e+u*.06*e,p-d*.85*e+u*.06*e],.0085*e,MAD,7)[0],MAD));f=suave([p-d*.17*e,p-d*.21*e-w*.01*e,p-d*(.21+.07*pav)*e-w*.05*e,p-d*(.20+.12*pav)*e-w*.09*pav*e],10);R.append((tubo3(f,.006*e,DENM,6)[0],DENM));return con_(R,.004*e),p-d*.18*e,f[-1]
def nota9(p,a,b,c,T,e=1.,fogo=0.,k=0):
    """nota de dinheiro ondulando"""
    x=np.linspace(-1,1,9);z=np.linspace(-1,1,5);X,Z_=np.meshgrid(x,z);Y=.10*np.sin(X*2.6+T*6+k)+.05*np.sin(Z_*3+T*5);P=np.stack([X*.15,Y*.15,Z_*.068],-1)*e;v=malha(P,np.stack([(X+1)/2,(Z_+1)/2],-1),None,so=True);b2=v.copy();b2[...,3:6]*=-1;b2[...,:3]+=b2[...,3:6]*.0015;R=[(v,NOTA),(b2,NOTA)]
    if fogo: q=P[:,-1];R.append((tubo3(q,.007*e,NOTB,6)[0],NOTB))
    return [(roda(v,a,1.,p,b,c),m) for v,m in R]
MOT=[mat('mo0',c=(.75,.03,.04),ru=.22,re=1.6,tipo=11),mat('mo1',c=(.03,.14,.60),ru=.22,re=1.6,tipo=11)];FARO=mat('faro',c=(1.,.95,.80),em=7.,tipo=2);LAN9=mat('lan9',c=(1.,.05,.03),em=3.,tipo=2)
def moto9(p,yaw=0.,T=0.,k=0,emp=0.):
    """moto de rua; anda para +x com yaw 0; emp = empina"""
    M=MOT[k%2];a=np.linspace(0,2*np.pi,29);R=[]
    for x in(-.62,.66):
        R+=[tubo3(np.stack([x+.27*np.cos(a),.31+.27*np.sin(a),0*a],1),.052,PNEU,10),tubo3(np.stack([x+.20*np.cos(a),.31+.20*np.sin(a),0*a],1),.014,ALU,7)]+[tubo3([(x,.31,0),(x+.20*math.cos(b+T*25),.31+.20*math.sin(b+T*25),0)],.008,ALU,5) for b in np.arange(6)*1.047]+[(roda(ESB,0,(.05,.05,.06),(x,.31,0)),ALU)]
    for s in(-1,1): R+=[tubo3([(.66,.31,s*.075),(.50,.82,s*.075),(.44,.98,s*.075)],.020,ALU,8),tubo3([(-.62,.31,s*.07),(-.05,.40,s*.06)],.020,PRE9,8),tubo3([(-.55,.36,s*.10),(-.38,.72,s*.09)],.022,ALU,8),tubo3(suave([(.42,1.0,s*.04),(.40,1.03,s*.20),(.30,1.02,s*.36)],9),.013,ALU,7),tubo3([(.32,1.02,s*.30),(.28,1.02,s*.40)],.019,PRE9,7)]
    R+=[tubo3(suave([(.36,.92,0),(.20,.93,0),(-.02,.86,0),(-.12,.78,0)],14),np.interp(np.linspace(0,1,14),[0,.3,.8,1],[.05,.135,.12,.05]),M,16),tubo3(suave([(-.10,.80,0),(-.35,.79,0),(-.62,.86,0),(-.80,.92,0)],14),np.interp(np.linspace(0,1,14),[0,.3,.7,1],[.09,.115,.10,.03]),PRE9,14),tubo3(suave([(.95,.52,0),(.72,.66,0),(.42,.56,0)],12),.045,M,10),tubo3([(-.86,.60,0),(-.60,.66,0),(-.36,.62,0)],.045,M,10),(roda(ESB,0,(.20,.17,.13),(.05,.45,0)),ALU),(roda(ESB,0,(.13,.18,.11),(.15,.60,0),0,-18),ALU),tubo3(suave([(.18,.44,.13),(.0,.27,.15),(-.35,.28,.16),(-.82,.40,.17)],14),np.interp(np.linspace(0,1,14),[0,.5,.6,1],[.02,.022,.045,.050]),ALU,10),(roda(ESB,0,(.08,.095,.095),(.58,.86,0)),PRE9),(roda(ESB,0,(.03,.078,.078),(.645,.86,0)),FARO),(roda(ESB,0,(.025,.04,.06),(-.84,.80,0)),LAN9)]
    R=[(r[0],r[1]) for r in R];return [(roda(roda(v,0,1.,(.62,-.31,0)),yaw,1.,np.array(p,float)+[-.62*math.cos(math.radians(yaw)),.31,.62*math.sin(math.radians(yaw))],0,emp),m) for v,m in con_(R[:0],.004)+R]
MAQ=mat('maq9',c=(.95,.72,.05),ru=.35,re=1.,tipo=11);PAPN=mat('papn',c=(.97,.96,.92),ru=.8,tipo=11);RIS=mat('ris9',c=(.20,.20,.24),ru=.8);VERT=mat('vert9',c=(.15,1.,.35),em=2.4,tipo=2)
def maquina(p,yaw=0.,pit=0.,rol=0.,sai=0.,T=0.,e=1.):
    """maquininha de cartão cuspindo recibo; sai = metros de papel"""
    R=[(caixa((-.040,-.085,-.016),(.040,.075,.016),MAQ,so=True),MAQ),(caixa((-.044,.045,-.020),(.044,.095,.022),MAQ,so=True),MAQ),(caixa((-.031,.018,-.0185),(.031,.066,-.0155),VERT,so=True),VERT)]+[(caixa((-.030+.022*i,-.072+.020*j,-.021),(-.014+.022*i,-.058+.020*j,-.015),(PRE9 if j else RJV[i%3]),so=True),(PRE9 if j else RJV[i%3])) for i in range(3) for j in range(4)];R=con_(R,.002)
    if sai>.01:
        n=int(12+sai*30);s=np.linspace(0,sai,n);y=.095+np.where(s<.10,s,.10+.012*np.sin((s-.1)*6)-np.maximum(0,s-.16)*.96);z=-.004-.10*np.clip(s/.16,0,1)**2-.03*np.sin(s*7+T*3)*np.clip(s-.1,0,1);P=np.stack([0*s,y,z],1);X=np.array([-.027,.027]);Q=P[:,None]+np.stack([X,0*X,0*X],-1)[None]
        for g in(1,-1): v=malha(Q+[0,0,-.0006*g],np.zeros((n,2,2)),None,so=True);v[...,3:6]*=np.sign(-v[...,5].mean() or 1)*g;R.append((v,PAPN))
        for i in range(int(sai/.022)): q=(i+.5)*.022;c=np.array([0,np.interp(q,s,y),np.interp(q,s,z)]);w=.010+.011*((i*7)%5)/5;R.append((tubo3([c+[-.022,0,-.0025],c+[-.022+w*1.9,0,-.0025]],.0016,RIS,4)[0],RIS))
    return [(roda(v,yaw,e,p,pit,rol),m) for v,m in R]
GFV=mat('gfv',c=(.02,.16,.05),ru=.07,re=2.2);OUR9=mat('our9',c=(1.,.72,.22),ru=.25,me=.6,re=1.6);ESPM=mat('espm',c=(1.,.97,.88),ru=.5,tipo=11)
def espumante(p,yaw=0.,rol=0.,e=1.):
    """garrafa de espumante; p = meio do corpo"""
    R=[(rev([(-.14,0),(-.14,.042),(.04,.043),(.09,.030),(.13,.016),(.17,.015)],22),GFV),(rev([(.085,.0325),(.13,.0185),(.172,.0175),(.178,.0)],20),OUR9),(rev([(-.07,.0440),(.02,.0445)],22),OUR9)];return [(roda(v,yaw,e,p,0,rol),m) for v,m in con_(R,.002)]
poe(roda(ESB,0,.01,(0,-3000,0)),PRE9);guarda('esp')
