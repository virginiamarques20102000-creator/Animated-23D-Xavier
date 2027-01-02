# ================= HOSPITAL ANTIGO: sala de doação, enfermaria, cirurgia, corredor, prédio que voa e a rua
T0_='k100/t/';X_=lambda n,c,**k:mat(n,c=c,**k)
PISO=mat('piso100',T0_+'piso.jpg',T0_+'piso_n.jpg',T0_+'piso_r.png',c=(.80,.80,.78),ru=1.,re=1.9,nf=.5)
_az=lambda n,c:mat(n,T0_+'azu.jpg',T0_+'azu_n.jpg',T0_+'azu_r.png',c=c,ru=1.15,re=1.5,nf=.7)
AZV=_az('azv',(.36,.66,.54));AZT=_az('azth',(.10,.36,.36));AZB=_az('azbh',(.80,.80,.74));FAX=X_('fax',(.03,.15,.11),ru=.25,re=1.2)
PCR=ph('pcr','worn_plaster_wall',c=(1.75,1.62,1.28),ru=.95,nf=1.);TET=ph('tet','white_plaster_rough_01',c=(1.25,1.2,1.05),ru=.95,nf=.5);MDV=ph('mdv','dark_wood',c=(1.9,1.35,.9),ru=.55,re=.9);MVD=X_('mvd',(.10,.34,.29),ru=.35,re=1.1)
CROM=X_('crom',(.72,.73,.75),ru=.16,me=1.,re=1.7);ESB_=X_('esmb',(.84,.83,.76),ru=.24,re=1.3);COU=mat('cou','ph/tx/leather_white_d.jpg','ph/tx/leather_white_n.jpg',c=(.07,.42,.38),ru=.42,re=1.3,nf=.9);COV=mat('cov','ph/tx/leather_white_d.jpg','ph/tx/leather_white_n.jpg',c=(.62,.10,.07),ru=.42,re=1.2,nf=.9)
LEN=ph('len','rough_linen',c=(1.5,1.48,1.42),ru=.95,nf=.6);COBV=ph('cobv','rough_linen',c=(.10,.52,.42),ru=.9,nf=.8);COBA=mat('coba',T0_+'bol.jpg','ph/tx/rough_linen_n.jpg',c=(1.,1.,1.),ru=.95,nf=.6);CORT=[ph(f'cort{i}','rough_linen',c=c,ru=.9,nf=.8) for i,c in enumerate(((.80,.52,.22),(.22,.56,.52),(.78,.34,.28)))]
LUZF=_luz('luzfh',(1.,.93,.78),7.);JANP=_luz('janp',(1.,.66,.32),.85);NEOS=_luz('neos',(1.,.50,.30),1.9);LUZT=_luz('luzt',(1.,.62,.28),9.);LUZC=_luz('luzc',(.86,.97,1.),9.);TVM=mat('tvm',T0_+'tv.jpg',em=2.2,tipo=2);NEOR=_luz('neorh',(1.,.045,.085),2.6);NEOV=_luz('neov',(.10,1.,.45),5.);VERQ=_luz('verqh',(.02,.95,.12),3.)
CARTZ=[mat(f'cartz{i}',T0_+f'cart{i+1}.jpg',ru=.6,re=.4) for i in range(3)];PLAC=mat('placa',T0_+'placa.jpg',ru=.35,re=.7,em=.0);PLAE=mat('placae',T0_+'placa.jpg',em=.55)
BARRO=ph('barro','terracotta_floor_tiles',c=(1.0,.50,.30),ru=.8,nf=.4);BARR=X_('barr',(.50,.17,.075),ru=.75,re=.4);BISC=X_('bisc',(.78,.44,.14),ru=.75,tipo=11);SUCO=X_('suco',(1.,.44,.02),ru=.12,re=1.3,tipo=11);LOUC=X_('louc',(.94,.93,.90),ru=.14,re=1.4)
SANV=X_('sanv',(.03,.62,.10),ru=.10,re=1.6,em=.16);SANR=X_('sanr',(.50,.008,.012),ru=.10,re=1.6);GES=mat('gesh',None,'ph/tx/rough_linen_n.jpg',c=(.95,.94,.90),ru=.95,nf=.8,tipo=11);AGUL=X_('agul',(.80,.82,.86),ru=.12,me=1.,re=2.);SERB=X_('serb',(.90,.91,.88),ru=.3,re=1.,tipo=11);SERP=X_('serp',(.10,.10,.12),ru=.5,tipo=11);SERV=X_('serv',(.06,.75,.22),ru=.2,re=1.,tipo=11,em=.10);CORA=X_('cora',(.86,.03,.06),ru=.4,tipo=11);PANB=X_('panb',(.95,.95,.94),ru=.8,tipo=11)
TERR=ph('terr','cliff_side',c=(.66,.46,.36),ru=.95,nf=2.);GRA=ph('grah','leafy_grass',c=(.42,.62,.22),ru=.95,nf=2.);CREM1=ph('crem1','white_plaster_rough_01',c=(1.75,1.45,1.0),ru=.95,nf=.7);MENT=ph('ment','white_plaster_rough_01',c=(.20,.62,.50),ru=.9,nf=.8);CAIA=X_('caia',(.05,.25,.66),ru=.35,re=1.);ORE=X_('ore',(.03,.34,.50),ru=.20,re=1.5);ORL=X_('orl',(.95,.52,.06),ru=.25,re=1.3);KOB=X_('kob',(.92,.88,.76),ru=.14,re=1.6);KOV=X_('kov',(.62,.045,.045),ru=.14,re=1.6);VIDE=X_('vide',(.03,.05,.07),ru=.06,re=2.2);PNEU=X_('pneuh',(.03,.03,.035),ru=.8);CALP=ph('calp','marble_mosaic_tiles',c=(1.,.96,.90),ru=.7,re=.8);PARA=ph('para','cobblestone_floor_04',c=(.80,.72,.66),ru=.75,re=.9,nf=1.3)
def pega(fn,*a,**k):
    """monta com poe() e devolve a geometria solta"""
    i,j=len(EV),len(GV);fn(*a,**k);R=[]
    for V,M_,q in((EV,EM,i),(GV,GM,j)):
        if len(V)>q: R.append((np.concatenate(V[q:]).astype(F),np.concatenate(M_[q:]).astype(np.int32)));del V[q:];del M_[q:]
    return R
cxs=lambda a,b,m,e=1.:(caixa(a,b,m,e,so=True),m)
def almof(a,b,m,r=.05,n=12,e=.28):
    """almofada: caixa de cantos redondos"""
    a,b=np.array(a,float),np.array(b,float);c=(a+b)/2;h=(b-a)/2;u=np.linspace(-np.pi/2,np.pi/2,n);v=np.linspace(-np.pi,np.pi,2*n+1);U,V=np.meshgrid(u,v,indexing='ij');g=lambda x:np.sign(x)*np.abs(x)**e;P=np.stack([c[0]+h[0]*g(np.cos(U))*g(np.cos(V)),c[1]+h[1]*g(np.sin(U)),c[2]+h[2]*g(np.cos(U))*g(np.sin(V))],-1);w=malha(P,np.stack([P[...,0]*2+P[...,1],P[...,2]*2],-1),None,so=True);d=w[...,:3]-c;w[...,3:6]*=np.sign((w[...,3:6]*d).sum(-1,keepdims=True)+1e-9);return (w.astype(F),m)
def par_(eixo,p,lado,a0,a1,h,furos=(),az=AZV,ci=PCR,y1=1.45,esp=.16):
    """parede: azulejo embaixo, faixa, reboco em cima; furos=(a0,a1,y0,y1)"""
    A=sorted({a0,a1,*[x for f in furos for x in f[:2]]})
    for u,v in zip(A,A[1:]):
        Y=[(0,h)]
        for f in furos:
            if f[0]<=u+1e-6 and f[1]>=v-1e-6: Y=[q for c,d in Y for q in((c,min(d,f[2])),(max(c,f[3]),d)) if q[1]-q[0]>.005]
        for c,d in Y:
            for m,lo,hi,e in((az,0,y1,1.2),(FAX,y1,y1+.07,1.),(ci,y1+.07,h,2.2)):
                lo,hi=max(lo,c),min(hi,d)
                if hi-lo<.004: continue
                q=(p,p+lado*esp);q=(min(q),max(q));f_=.012 if m is FAX else 0.
                if eixo=='x': O=(p-lado*f_,lo,u);poe(quad(O,(0,0,v-u),(0,hi-lo,0),m,(u/e,lo/e,v/e,hi/e),(-lado,0,0),so=True),m)
                else: O=(u,lo,p-lado*f_);poe(quad(O,(v-u,0,0),(0,hi-lo,0),m,(u/e,lo/e,v/e,hi/e),(0,0,-lado),so=True),m)
    for f in furos:   # batente fundo
        for c,d in(((f[0],f[2]),(f[0],f[3])),((f[1],f[2]),(f[1],f[3])),((f[0],f[2]),(f[1],f[2])),((f[0],f[3]),(f[1],f[3]))):
            a,b=(min(c[0],d[0])-.03,min(c[1],d[1])-.03),(max(c[0],d[0])+.03,max(c[1],d[1])+.03);q0,q1=min(p-lado*.02,p+lado*esp),max(p-lado*.02,p+lado*esp)
            poe(*(cxs((q0,a[1],a[0]),(q1,b[1],b[0]),MVD) if eixo=='x' else cxs((a[0],a[1],q0),(b[0],b[1],q1),MVD)))
def persiana(eixo,p,a0,a1,y0,y1,desce=.55,m=None):
    m=m or ESB_;n=int((y1-y0)*desce/.055)
    for i in range(n):
        y=y1-.05-i*.055;v=caixa((-.022,-.0016,-(a1-a0)/2+.03),(.022,.0016,(a1-a0)/2-.03),m,so=True);w=roda(v,0,1.,(0,0,0),0,34)
        poe(roda(w,0 if eixo=='x' else 90,1.,((p,y,(a0+a1)/2) if eixo=='x' else ((a0+a1)/2,y,p))),m)
def chao_(x0,x1,z0,z1,m=None,y=0.,e=1.6): m=m or PISO;poe(quad((x0,y,z0),(x1-x0,0,0),(0,0,z1-z0),m,(x0/e,z0/e,x1/e,z1/e),(0,1,0),so=True),m)
def teto_(x0,x1,z0,z1,h): poe(quad((x0,h,z0),(x1-x0,0,0),(0,0,z1-z0),TET,(x0/3,z0/3,x1/3,z1/3),(0,-1,0),so=True),TET)
def cartaz(i,x,y,z,w=.62,eixo='z',lado=1):
    h=w*4/3
    if eixo=='z': v=quad((x-w/2,y+h/2,z-.016*lado),(w,0,0),(0,-h,0),CARTZ[i],(0,0,1,1),(0,0,-lado),so=True)
    else: v=quad((x-.016*lado,y+h/2,z-w/2*lado*-1),(0,0,-w*lado),(0,-h,0),CARTZ[i],(0,0,1,1),(-lado,0,0),so=True)
    poe(v,CARTZ[i])
def tvtubo(p,yaw=0.,ligada=True):
    """TV de tubo, caixa de madeira e antena"""
    R=[almof((-.34,0,-.20),(.34,.50,.22),MDV,e=.14),almof((-.29,.05,-.215),(.17,.45,-.17),PRT,e=.25)];U,V=np.meshgrid(np.linspace(-1,1,13),np.linspace(-1,1,11));P=np.stack([-.06+.205*U*(1-.05*V*V),.25+.172*V*(1-.05*U*U),-.222-.018*(1-.5*U*U-.5*V*V)],-1);v=malha(P,np.stack([(U+1)/2,(1-V)/2],-1),None,so=True);v[...,3:6]=[0,0,-1];R.append((v,TVM if ligada else VIDE))
    for y in(.38,.27): R.append((roda(rev([(0,.0),(.004,.032),(.03,.026),(.032,0)],14),0,1.,(.25,y,-.20),-90),CROM))
    for i in range(5): R.append(cxs((.20,.07+i*.022,-.212),(.30,.078+i*.022,-.204),PRT))
    for s in(-1,1): R.append(tubo3([(0,.50,.02),(s*.26,.92,.04)],.005,CROM,6))
    poe_(R,p,yaw)
def poe_(R,p=(0,0,0),yaw=0.,e=1.):
    for v,m in R: poe(roda(v,yaw,e,p),m)
def filtro(p,yaw=0.):
    """filtro de barro"""
    R=[(rev([(0,.0),(0,.125),(.02,.135),(.24,.15),(.25,.155),(.27,.15)],26),BARR),(rev([(.27,.145),(.50,.138),(.52,.143),(.535,.138),(.56,.10),(.585,.03),(.60,.022),(.615,.0)],26),BARR),tubo3([(0,.055,-.13),(0,.055,-.20),(0,.03,-.205)],.012,PRT,8),cxs((-.008,.06,-.19),(.008,.10,-.18),PRT)];poe_(R,p,yaw)
def lanche(p,yaw=0.,T=0.,so=False):
    """o lanchinho: pires de biscoito e copo de suco"""
    R=[(rev([(0,0),(0,.05),(.006,.085),(.016,.115),(.020,.117),(.012,.085),(.006,.0)],26),LOUC)]
    for i in range(7):
        a=i*.9;q=.060 if i<6 else 0.;R.append((roda(rev([(0,0),(0,.034),(.004,.037),(.012,.037),(.016,.033),(.016,0)],18),i*33,1.,(q*math.cos(a),.018+(.016 if i%2 else 0)+(.018 if i==6 else 0),q*math.sin(a)),8*math.sin(i*2),6*math.cos(i)),BISC))
    R+=[(rev([(0,0),(0,.031),(.115,.040),(.115,0)],20),SUCO),(rev([(.0,.033),(.13,.043),(.13,.040),(.116,.040)],20),LOUC),tubo3([(.01,.04,0),(.02,.17,.02),(.05,.195,.03)],.0045,CORA,7)];k=len(R)-3;R=[(v if i<k else v+np.array([.17,0,.02,0,0,0,0,0],F),m) for i,(v,m) in enumerate(R)]
    R=[(roda(v,yaw,1.,p),m) for v,m in R]
    if so: return R
    for v,m in R: poe(v,m)
def poltrona(p,yaw=0.,m=None):
    """poltrona de doador: couro verde-água, braços largos e cromado"""
    m=m or COU;R=[];S=suave([(0,.28,-.50),(0,.40,-.46),(0,.46,-.34),(0,.475,-.05),(0,.475,.14),(0,.62,.30),(0,.98,.47),(0,1.32,.62)],40);X=np.linspace(-1,1,13);nn=np.gradient(S,axis=0);nn=np.stack([0*nn[:,0],nn[:,2],-nn[:,1]],1);nn/=np.linalg.norm(nn,axis=1,keepdims=True);go=.012*np.abs(np.sin(np.arange(40)*.5))
    for sg,o in((1,0.),(-1,-.13)):
        P=S[:,None]+np.stack([X*.31]*40)[...,None]*[1,0,0]+nn[:,None]*((o+(go[:,None] if sg>0 else 0)-.035*np.abs(X)[None]**6*(1 if sg>0 else -1))[...,None]);v=malha(P,np.stack([np.tile(X*.6,(40,1)),np.tile(np.linspace(0,2.6,40)[:,None],(1,13))],-1),None,so=True);c=(S-nn*.065);d=v[...,:3]-np.repeat(c[:-1],24,0)[:,None] if len(v)==39*24 else v[...,3:6];v[...,3:6]*=np.sign((v[...,3:6]*d).sum(-1,keepdims=True)+1e-9);R.append((v,m))
    for s in(-1,1): R+=[tubo3(S+nn*-.065+[s*.31,0,0],.062,m,12),almof((s*.44-.085,.66,-.42),(s*.44+.085,.75,.30),m,e=.3),tubo3([(s*.44,.66,-.34),(s*.44,.05,-.34)],.018,CROM,9),tubo3([(s*.44,.66,.22),(s*.44,.05,.30)],.018,CROM,9),tubo3([(s*.44,.05,-.42),(s*.44,.05,.42)],.022,CROM,9)]
    R+=[tubo3([(-.44,y,z),(.44,y,z)],.016,CROM,8) for y,z in((.05,-.34),(.05,.30),(.36,.0))]+[almof((-.20,1.22,.48),(.20,1.42,.66),LEN,e=.5)];poe_(R,p,yaw)
def suporte(p,yaw=0.,alt=1.95):
    """haste cromada com rodinhas"""
    R=[tubo3([(0,.08,0),(0,alt,0)],.013,CROM,10),tubo3([(-.15,alt-.02,0),(-.13,alt+.02,0),(.13,alt+.02,0),(.15,alt-.02,0)],.008,CROM,8)]+[tubo3([(0,.10,0),(.24*math.cos(a),.05,.24*math.sin(a))],.012,CROM,8) for a in np.arange(5)*1.2566]+[(roda(ESF,0,.03,(.24*math.cos(a),.03,.24*math.sin(a))),PRT) for a in np.arange(5)*1.2566];return [(roda(v,yaw,1.,p),m) for v,m in R]
def bolsa(p,T=0.,ch=.6,verde=1.,yaw=0.,e=1.):
    """bolsa de sangue pendurada"""
    b=.02*math.sin(T*2.1);R=[almof((-.085,-.26,-.026),(.085,0,.026),LOUC if 0 else ESB_,e=.35),almof((-.078,-.255,-.034),(.078,-.255+.22*max(.08,ch),.034),SANV if verde>.5 else SANR,e=.35),tubo3([(-.05,0,0),(0,.05,0),(.05,0,0)],.004,CROM,6),tubo3([(0,-.25,0),(0,-.31,0)],.008,ESB_,7),(quad((-.05,-.05,-.0365),(.10,0,0),(0,-.06,0),PANB,so=True),PANB)];return [(roda(v,yaw,e,p,0,b*57),m) for v,m in R]
def seringa(p,d,L=.5,ch=.7,cor=None,rol=0.,emb=0.):
    """seringa: p = ponta da agulha, d = direção em que ela fura"""
    d=np.array(d,float);d/=np.linalg.norm(d);r=L*.085;Z_=lambda q,R_,m,n=24:(rev([(a*L,b*L) for a,b in q],n),m);R=[Z_([(0,0),(.02,.0035),(.34,.006),(.34,.0)],None,AGUL,10),Z_([(.33,0),(.33,.016),(.37,.022),(.385,.035),(.40,.035),(.40,0)],None,SERV if cor is None else cor),Z_([(.40,0),(.405,.05),(.43,.080),(.44+.40*ch,.080),(.44+.40*ch,0)],None,SERV if cor is None else cor),Z_([(.44+.40*ch,0),(.44+.40*ch,.082),(.48+.40*ch,.082),(.48+.40*ch,0)],None,SERP),Z_([(.48+.40*ch,.020),(.98+.20*ch,.020),(.98+.20*ch,0)],None,SERB,12),Z_([(.98+.20*ch,0),(.98+.20*ch,.075),(1.0+.20*ch,.075),(1.0+.20*ch,0)],None,SERB),Z_([(.885,.0),(.885,.135),(.905,.135),(.905,0)],None,SERB)]
    for i in range(7): a=.46+i*.055;R.append(Z_([(a,.0835),(a+.006,.0845),(a+.012,.0835)],None,SERP))
    R.append((rev([(.405*L,.055*L),(.43*L,.087*L),(.885*L,.087*L)],26),VID));up=np.array([0,1.,0]) if abs(d[1])<.95 else np.array([1.,0,0]);y=-d;x=np.cross(up,y);x/=np.linalg.norm(x);z=np.cross(x,y);M_=np.stack([x,y,z],1);O=[]
    for v,m in R: w=v.copy();w[...,:3]=v[...,:3]@M_.T+np.array(p,float);w[...,3:6]=v[...,3:6]@M_.T;O.append((w.astype(F),m))
    return O
def maca(p,yaw=0.,T=0.,giro=0.,col=None,rol=0.,enc=0.):
    """maca cromada; quem deita olha para cima com a cabeça em +z"""
    R=[almof((-.36,.66,-.98),(.36,.78,.98),LEN,e=.22),almof((-.25,.78,.58),(.25,.90,.94),LEN,e=.5),cxs((-.37,.60,-1.0),(.37,.665,1.0),ESB_)]
    if col is not None: R.append(almof((-.375,.62,-.99),(.375,.795,.25),col,e=.2))
    for s in(-1,1):
        R+=[tubo3([(s*.37,.62,-.9),(s*.37,.18,-.62)],.018,CROM,8),tubo3([(s*.37,.62,.9),(s*.37,.18,.62)],.018,CROM,8),tubo3([(s*.37,.20,-.80),(s*.37,.20,.80)],.016,CROM,8),tubo3([(s*.41,.70,-.55),(s*.41,.95,-.50),(s*.41,.95,.50),(s*.41,.70,.55)],.013,CROM,8)]
        for z in(-.78,.78): R+=[(roda(np.concatenate([roda(rev([(-.022,0),(-.022,.075),(-.012,.085),(.012,.085),(.022,.075),(.022,0)],18),0,1.,(0,0,0),0,90)]),0,1.,(s*.37,.085,z),giro+30*z),PNEU),tubo3([(s*.37,.085,z),(s*.37,.20,z)],.014,CROM,7)]
    for z in(-1.02,1.02): R.append(tubo3([(-.34,.62,z),(-.34,1.02 if z>0 else .92,z),(.34,1.02 if z>0 else .92,z),(.34,.62,z)],.018,CROM,9))
    return [(roda(v,yaw,1.,p,enc,rol),m) for v,m in R]
def lampF(x,z,h,eixo='z'):
    l=(.10,.60) if eixo=='z' else (.60,.10);poe(*cxs((x-l[0]-.05,h-.07,z-l[1]-.05),(x+l[0]+.05,h,z+l[1]+.05),ESB_));[poe(*tubo3([(x+d,h-.09,z-l[1]),(x+d,h-.09,z+l[1])] if eixo=='z' else [(x-l[0],h-.09,z+d),(x+l[0],h-.09,z+d)],.018,LUZF,10)) for d in(-.05,.05)]
def porta_h(eixo,p,c,lado,w=1.5,h=2.2):
    """porta vaivém com janelinha redonda acesa"""
    R=[]
    for s in(-1,1): R+=[cxs((s*w/4-w/4+.012,.01,-.05),(s*w/4+w/4-.012,h,0),MVD),cxs((s*w/4-w/4+.05,.06,-.058),(s*w/4+w/4-.05,.50,-.05),CROM),(roda(rev([(0,.0),(.0,.155),(.014,.17),(.02,.155),(.016,.0)],26),0,1.,(s*w/4,1.60,-.05),-90),CROM),(roda(rev([(0,.0),(.0,.14),(.004,.0)],26),0,1.,(s*w/4,1.60,-.073),-90),JANP),cxs((s*.05-.018,.95,-.085),(s*.05+.018,1.25,-.06),CROM)]
    R+=[cxs((-w/2-.09,0,-.06),(-w/2,h+.09,0),MDV),cxs((w/2,0,-.06),(w/2+.09,h+.09,0),MDV),cxs((-w/2-.09,h,-.06),(w/2+.09,h+.09,0),MDV)]
    poe_(R,(c,0,p) if eixo=='z' else (p,0,c),0 if eixo=='z' else (-90 if lado>0 else 90))
def ventil(p,T):
    """ventilador de teto de madeira"""
    R=[tubo3([(0,.0,0),(0,.42,0)],.014,CROM,8),(rev([(-.08,0),(-.07,.07),(-.03,.11),(.03,.11),(.06,.05),(.06,0)],20),CROM)]
    for i in range(4): R.append((roda(caixa((.10,-.008,-.065),(.72,.006,.065),MDV,1.,so=True),T*250+i*90,1.,(0,-.01,0)),MDV))
    return [(roda(v,0,1.,p),m) for v,m in R]
LAQ=[(.9,2.34,-.25),(-2.3,2.3,1.9)]
def sala():
    """sala de doação"""
    x0,x1,z0,z1,h=-3.3,3.3,-5.2,3.3,3.1;chao_(x0,x1,z0,z1);teto_(x0,x1,z0,z1,h);par_('z',z1,1,x0,x1,h);par_('x',x0,-1,z0,z1,h,[(-2.6,-.7,.95,2.55),(.25,2.15,.95,2.55)]);par_('x',x1,1,z0,z1,h);par_('z',z0,-1,x0,x1,h)
    for a,b in((-2.6,-.7),(.25,2.15)):
        persiana('x',x0-.07,a,b,.95,2.55,.62);[poe(*cxs((x0-.10,.95,c-.02),(x0-.04,2.55,c+.02),MVD)) for c in((a+b)/2,)]
    porta_h('z',z1,1.55,1);cartaz(0,-.30,1.98,z1,.66);cartaz(2,-1.20,1.98,z1,.60);cartaz(1,x1,1.95,1.5,.62,'x',1);obj('wall_clock',(.52,2.62,z1-.01),0,1.3)
    obj('painted_wooden_cabinet',(-2.35,0,2.98),0,(1.25,1.,1.));tvtubo((-2.35,1.18,2.98),8);obj('potted_plant_02',(-1.25,0,2.75),40,1.15);obj('potted_plant_01',(2.85,0,2.75),100,1.05)
    poe(*cxs((1.45,.78,-.55),(2.35,.82,.05),MDV));[poe(*cxs((a,0,b),(a+.05,.78,b+.05),MDV)) for a in(1.47,2.28) for b in(-.53,-.02)] if 0 else None
    for a in(2.72,): poe(*cxs((a-.42,.0,.30),(a+.42,.84,1.25),MVD));poe(*cxs((a-.46,.84,.26),(a+.46,.88,1.29),MDV))
    filtro((2.85,.88,1.02),-70);obj('vintage_radio_transceiver',(2.80,.88,.55),-80,.75);obj('metal_trash_can',(-2.75,0,-.9),30,.75);obj('plastic_monobloc_chair_01',(-2.65,0,.95),100)
    for x,y,z in LAQ: obj('hanging_industrial_lamp',(x,h if 0 else y+.72,z),20,.62);poe(roda(ESF,0,.052,(x,y-.02,z)),LUZT);poe(*tubo3([(x,y+.72,z),(x,h,z)],.006,PRT,6))
    poltrona((0,0,.55));guarda('sala')
def enferm():
    """enfermaria comprida: três leitos e janelas grandes atrás"""
    x0,x1,z0,z1,h=-4.2,4.2,-5.4,3.4,3.2;chao_(x0,x1,z0,z1);teto_(x0,x1,z0,z1,h);W_=[(-3.2,-1.3,1.15,2.65),(-.95,.95,1.15,2.65),(1.3,3.2,1.15,2.65)];par_('z',z1,1,x0,x1,h,W_,az=AZB);par_('x',x0,-1,z0,z1,h,az=AZB);par_('x',x1,1,z0,z1,h,az=AZB);par_('z',z0,-1,x0,x1,h,az=AZB)
    for a,b,c,d in W_: persiana('z',z1+.07,a,b,c,d,.30);poe(*cxs(((a+b)/2-.02,c,z1+.03),((a+b)/2+.02,d,z1+.09),MVD))
    for i,x in enumerate((-2.75,2.75)): poe_(maca((0,0,0),0,col=(COBA,COBV)[i]),(x,0,2.15))
    poe_(maca((0,0,0),0),(-.2,0,2.15))
    for x in(-1.55,1.55): poe(*tubo3([(x,2.35,3.3),(x,2.35,.9)],.012,CROM,8))
    for x,s in((-1.55,0),(1.55,2)):
        U,V=np.meshgrid(np.linspace(0,1,46),np.linspace(0,1,12));z=1.55+1.7*U;P=np.stack([x+.055*np.sin(U*58+s)*(.6+.4*V),2.33-2.05*V,z],-1);v=malha(P,np.stack([U*2,V*2],-1),None,so=True);w=v.copy();w[...,3:6]*=-1;poe(v,CORT[s]);poe(w,CORT[s])
    for z in(-2.6,.2): lampF(0,z,h)
    obj('side_table_01',(1.15,0,2.95),0,1.1);obj('potted_plant_04',(1.15,.61,2.95),0,1.2);obj('wall_clock',(0,2.92,z1-.01),0,1.1);obj('potted_plant_01',(3.85,0,-.2),0,1.1);cartaz(1,x0,1.95,-.3,.7,'x',-1);tvtubo((-3.95,.9,.6),60);poe(*cxs((-4.18,0,.25),(-3.6,.9,.95),MVD));guarda('enf')
def cirur():
    """centro cirúrgico antigo, azulejo até o teto"""
    x0,x1,z0,z1,h=-3.,3.,-5.,2.8,3.2;chao_(x0,x1,z0,z1);teto_(x0,x1,z0,z1,h);W_=[(1.1,2.4,1.3,2.5)];par_('z',z1,1,x0,x1,h,W_,az=AZT,y1=2.62);par_('x',x0,-1,z0,z1,h,az=AZT,y1=2.62);par_('x',x1,1,z0,z1,h,az=AZT,y1=2.62);par_('z',z0,-1,x0,x1,h,az=AZT,y1=2.62);persiana('z',z1+.07,1.1,2.4,1.3,2.5,.5)
    porta_h('z',z1,-1.5,1);poe(*almof((-.42,.70,.10),(.42,.86,1.75),COBV,e=.22));poe(*cxs((-.16,.0,.35),(.16,.74,.95),ESB_));poe(*cxs((-.35,0,.1),(.35,.10,1.2),CROM));poe(*almof((-.24,.86,1.25),(.24,.98,1.66),LEN,e=.5))
    poe(*cxs((1.05,.86,.0),(1.75,.89,.5),CROM));[poe(*tubo3([(a,0,b),(a,.86,b)],.014,CROM,8)) for a in(1.08,1.72) for b in(.03,.47)];r=np.random.default_rng(2)
    for i in range(7): poe(*tubo3([(1.13+i*.09,.90,.08),(1.15+i*.09,.90,.38)],.006+.003*(i%3),CROM if i%3 else MDV,7))
    obj('vintage_cabinet_01',(-.05,0,2.62),0,(.75,.95,.6));poe(*cxs((1.55,0,1.9),(2.35,1.05,2.5),ESB_));guarda('cir')
def lampC(p,T,ab=1.):
    """foco cirúrgico redondo de cinco lâmpadas"""
    R=[tubo3([(0,.0,0),(.1,.5,0),(.1,1.1,0)],.03,ESB_,10),(rev([(-.02,.50),(.05,.50),(.13,.30),(.16,0)],32),ESB_),(rev([(-.02,.50),(-.03,.47),(-.02,0)],32),CROM)]
    for i in range(6): a=i*1.0472;q=.31 if i else 0;R.append((roda(rev([(-.045,0),(-.04,.095),(-.02,.10)],18),0,1.,(q*math.cos(a),0,q*math.sin(a))),LUZC))
    return [(roda(v,0,1.,p,-16,8),m) for v,m in R]
CRL=44.
def corredor():
    """corredor comprido, piso encerado"""
    x0,x1,z0,z1,h=-1.9,1.9,-7.,CRL,3.0;r=np.random.default_rng(8)
    for z in np.arange(z0,z1,6.): chao_(x0,x1,z,min(z+6,z1));teto_(x0,x1,z,min(z+6,z1),h)
    par_('z',z1,1,x0,x1,h,[(-1.,1.,.9,2.5)]);par_('z',z0,-1,x0,x1,h)
    for s in(-1,1):
        par_('x',s*1.9,s,z0,z1,h)
        for i,z in enumerate(np.arange(-2.5+(1.8 if s>0 else 0),CRL-1,5.2)): porta_h('x',s*1.9,z,s,1.25);poe(*cxs((s*1.9-.05-.0,2.42,z-.16) if s>0 else (-1.9,2.42,z-.16),(s*1.9,2.56,z+.16) if s>0 else (-1.85,2.56,z+.16),(NEOV,LUZT,NEOR)[(i+(s>0))%3]))
        for i,z in enumerate(np.arange(.1+(1.8 if s>0 else 0),CRL-2,5.2)):
            k=(i+(s>0)*1)%4
            if k==0: obj('painted_wooden_bench',(s*1.62,0,z),s*90+0,1.)
            elif k==1: obj('potted_plant_02',(s*1.58,0,z),i*50,1.05)
            elif k==2: cartaz(i%3,s*1.9,1.95,z,.66,'x',s);obj('plastic_monobloc_chair_01',(s*1.55,0,z),s*90)
            else: obj('metal_trash_can',(s*1.60,0,z),s*90,.7);cartaz((i+1)%3,s*1.9,1.95,z+.6,.60,'x',s)
    for z in np.arange(-4.,CRL,4.): lampF(0,z,h)
    guarda('corr')
def coracao_(p,R=1.,m=None,r=.05):
    t=np.linspace(0,2*np.pi,60);return [tubo3(np.stack([p[0]+R*.9*np.sin(t)**3,p[1]+R*(.75*np.cos(t)-.29*np.cos(2*t)-.11*np.cos(3*t)-.05*np.cos(4*t)),np.full(60,p[2])],1),r,m or NEOR,9)]
def predioH():
    """o hospital: três andares, curva de marquise, cobogó, caixa d'água azul; frente em z=0 olhando -z"""
    w,d,H_=8.,9.,10.4;poe(*cxs((-w,0,0),(w,H_,d),CREM1,2.6));r=np.random.default_rng(21)
    for y in(3.35,6.75,H_-.05): poe(*cxs((-w-.12,y,-.14),(w+.12,y+.26,d+.14),MENT,2.))
    poe(*cxs((-w-.05,0,-.06),(w+.05,.75,d+.06),MENT,2.))
    for i in range(7):
        x=-w+.15+i*(2*w-.3)/6
        if abs(x)>.5: poe(*cxs((x-.17,0,-.10),(x+.17,H_,0),MENT,2.))
    def jan(x,y,z,ax,s,k):
        R=[cxs((-.86,-.06,-.05),(.86,1.62,.01),ESB_),cxs((-.78,.02,-.075),(.78,1.54,-.045),(JLQ[k] if k<4 else VID6)),cxs((-.02,.02,-.10),(.02,1.54,-.07),MVD),cxs((-.78,.76,-.10),(.78,.80,-.07),MVD),cxs((-.95,-.14,-.20),(.95,-.05,.0),MENT)];poe_(R,(x,y,z),ax)
    for a in range(1,3):
        for i in range(6):
            x=-w+.15+(i+.5)*(2*w-.3)/6;jan(x,1.05+a*3.4,0,0,0,int(r.integers(0,6)) if (i+a)%3 else 1)
        for i in range(3):
            for s in(-1,1): jan(s*w,1.05+a*3.4,1.6+i*2.9,-90 if s>0 else 90,0,int(r.integers(0,6)))
            jan(-5+i*5,1.05+a*3.4,d,180,0,int(r.integers(0,6)))
    for x in(-5.35,5.35):   # cobogó no térreo
        poe(*cxs((x-1.1,.85,-.03),(x+1.1,3.1,.01),JLQ[1]))
        for i in range(11):
            for j in range(11): poe(roda(rev([(-.05,.100),(.05,.100),(.05,.072),(-.05,.072),(-.05,.100)],8),0,1.,(x-1.+i*.2,.97+j*.2,-.07),90),CREM1)
    poe(*cxs((-2.6,.0,-.05),(2.6,3.05,.02),VID6));poe(*cxs((-1.05,.05,-.09),(1.05,2.55,-.05),JLQ[1]));[poe(*cxs((x-.03,0,-.13),(x+.03,2.6,-.06),CROM)) for x in(-1.05,0,1.05)]
    t=np.linspace(0,1,22);ba=np.stack([-3.9+7.8*t,-1.2-1.55*np.sin(t*np.pi)**.55],1)   # marquise curva
    for a,b in zip(ba,ba[1:]):
        for y,n_ in((3.20,-1),(3.48,1)): poe(quad((a[0],y,a[1]),(b[0]-a[0],0,b[1]-a[1]),(0,0,-b[1]),MENT,n=(0,n_,0),so=True),MENT) if 0 else poe(np.array([[[a[0],y,a[1],0,n_,0,a[0],a[1]],[b[0],y,b[1],0,n_,0,b[0],b[1]],[b[0],y,0,0,n_,0,b[0],0]],[[a[0],y,a[1],0,n_,0,a[0],a[1]],[b[0],y,0,0,n_,0,b[0],0],[a[0],y,0,0,n_,0,a[0],0]]],F),MENT)
        n=np.array([b[1]-a[1],0,-(b[0]-a[0])]);n/=np.linalg.norm(n);poe(quad((a[0],3.20,a[1]),(b[0]-a[0],0,b[1]-a[1]),(0,.28,0),CREM1,n=tuple(n),so=True),CREM1);poe(*tubo3([(a[0],3.18,a[1]),(b[0],3.18,b[1])],.030,LUZT,6))
    for x in(-2.5,2.5): poe(*tubo3([(x,0,-2.2),(x,3.2,-2.2)],.09,ESB_,14))
    for s in(1,): poe(quad((-3.4,4.72,-.55),(6.8,0,0),(0,-1.20,0),PLAE,(0,0,1,1),(0,0,-1),so=True),PLAE);poe(*cxs((-3.45,3.48,-.54),(3.45,4.77,-.40),MVD))
    for i in range(3): poe(*cxs((-1.9-.35*i,-.0,-.6-.35*(2-i)-.0),(1.9+.35*i,.18-.055*i,0),ESB_)) if 0 else None
    for q,m,rr in((0,NEOR,.055),(.16,NEOS,.022)): poe(*coracao_((0,12.35,.35-q*.3),1.25+q,m,rr)[0])
    for x in(-.8,.8): poe(*tubo3([(x,H_,.45),(x*.45,12.0,.45)],.05,PRT,8))
    poe(*cxs((-w,H_+.2,0),(w,H_+.75,.16),CREM1,2.));[poe(*cxs((s*w-.08,H_+.2,0),(s*w+.08,H_+.75,d),CREM1,2.)) for s in(-1,1)]
    for x in(-5.2,-3.1): poe(roda(rev([(0,.0),(0,.80),(.95,.98),(1.0,1.02),(1.05,1.0),(1.25,.45),(1.30,0)],28),0,1.,(x,H_+.35,3.2)),CAIA)
    for x,z in((3.2,2.),(5.6,5.)): poe(*tubo3([(x,H_,z),(x,H_+2.3,z)],.025,PRT,6));[poe(*tubo3([(x-.55+.05*i,H_+1.5+.18*i,z),(x+.55-.05*i,H_+1.5+.18*i,z)],.014,CROM,5)) for i in range(5)]
    obj('exterior_aircon_unit',(-2.55,5.3,-.25),180);obj('exterior_aircon_unit',(5.3,8.75,-.25),180)
def orelhao(p,yaw=0.):
    """orelhão"""
    v=roda(ESB,0,(.46,.58,.46));c=v[...,:3].mean(1);ab=(c[:,2]<-.02)&(np.hypot(c[:,0]/.40,(c[:,1]+.10)/.50)<1.)|(c[:,1]<-.46);v=v[~ab];w=v.copy();w[...,:3]*=.965;w[...,3:6]*=-1;R=[(v,ORE),(w,ORL),cxs((-.13,-.22,.10),(.13,.16,.28),VIDE),cxs((-.11,-.02,.08),(.11,.14,.10),CROM),tubo3([(-.10,.08,.05),(-.10,-.12,.05)],.028,PRT,9),tubo3([(-.10,-.13,.05),(-.06,-.34,.02),(.04,-.30,.06),(.08,-.16,.10)],.010,PRT,7),tubo3([(0,-.40,.30),(0,-1.42,.30)],.05,ORE,12)];return [(roda(q,yaw,1.,np.array(p)+[0,1.42,0]),m) for q,m in R]
def kombi(p,yaw=0.,T=0.,giro=0.,sir=1.):
    """Kombi ambulância saia e blusa"""
    n=110;q_=np.sin(np.linspace(-np.pi/2,np.pi/2,n));u=np.arcsin(np.clip(np.sign(q_)*np.abs(q_)**(1/.34),-1,1));t_=np.sin(np.linspace(0,np.pi/2,60));c_=np.arccos(t_**(1/.30));d_=np.arcsin(t_**(1/.30));q_=np.unique(np.concatenate([c_,d_]).round(5));q_=q_[np.r_[True,np.diff(q_)>1e-4]];h_=np.unique(np.concatenate([q_,np.pi-q_]).round(5));v=np.unique(np.concatenate([-h_,h_]).round(5));U,V=np.meshgrid(u,v,indexing='ij');g=lambda x,e:np.sign(x)*np.abs(x)**e
    def casc(k,e=.30): P=np.stack([2.12*k*g(np.cos(U),e)*g(np.cos(V),e),1.12+.86*k*g(np.sin(U),.34),.84*k*g(np.cos(U),e)*g(np.sin(V),e)],-1);P[...,0]-=np.clip(P[...,1]-1.15,0,1)*.24*np.sign(P[...,0])*(P[...,0]<0);P[...,2]*=1-.10*np.clip(P[...,1]-1.15,0,1);w=malha(P,np.stack([U,V],-1),None,so=True);d=w[...,:3]-np.array([0,1.12,0],F);w[...,3:6]*=np.sign((w[...,3:6]*d).sum(-1,keepdims=True)+1e-9);return w
    w=casc(1.);c=w[...,:3].mean(1);fr=np.clip((-c[:,0]-1.6)/.5,0,1)*(.34*(1-np.abs(c[:,2])/.84));R=[(w[c[:,1]<1.10-fr],KOV),(w[c[:,1]>=1.10-fr],KOB)];k=casc(1.006);c=k[...,:3].mean(1);la=np.abs(c[:,2])>.66;ja=(c[:,1]>1.24)&(c[:,1]<1.70);xs=c[:,0];vao=np.zeros(len(c),bool)
    for a,b in((-1.72,-1.08),(-.98,-.28),(-.18,.52),(.62,1.32),(1.42,1.84)): vao|=(xs>a)&(xs<b)
    R.append((k[(la&ja&vao)|((~la)&ja&(np.abs(c[:,2])>.035)&(np.abs(c[:,2])<.62))],VIDE))
    R+=[tubo3([(-2.0,1.10,s*.845),(2.0,1.10,s*.845)],.014,CROM,6) for s in(-1,1)]+[tubo3([(x,.44,-.72),(x*1.05,.44,0),(x,.44,.72)],.055,KOB,9) for x in(-2.14,2.14)]
    for s in(-1,1): R+=[(roda(rev([(0,0),(.0,.13),(.04,.14),(.05,.11),(.07,0)],20),0,1.,(-2.06,.84,s*.52),0,90),CROM),(roda(rev([(.0,.0),(.0,.105),(.03,.06),(.035,0)],20),0,1.,(-2.11,.84,s*.52),0,90),FARO)]
    for x in(-1.25,1.25):
        for s in(-1,1): R+=[(roda(roda(rev([(-.09,0),(-.09,.27),(-.06,.31),(.06,.31),(.09,.27),(.09,0)],24),0,1.,(0,0,0),90),0,1.,(x,.31,s*.74),0,giro),PNEU),(roda(rev([(0,.0),(.0,.17),(.03,.15),(.06,0)],20),0,1.,(x,.31,s*.83),90*s),KOB)]
    f=.5+.5*math.sin(T*13);R+=[cxs((-1.45,1.95,-.30),(-1.25,1.99,.30),CROM),almof((-1.44,1.98,-.28),(-1.26,2.12,-.04),NEOR if f>.5 and sir else CORA,e=.5),almof((-1.44,1.98,.04),(-1.26,2.12,.28),NEOR if f<=.5 and sir else CORA,e=.5)];q=coracao_((0,0,0),.20,CORA,.03)[0]
    for s in(-1,1):
        t=np.linspace(0,2*np.pi,40);h_=np.stack([.9*.26*np.sin(t)**3,.26*(.75*np.cos(t)-.29*np.cos(2*t)-.11*np.cos(3*t)-.05*np.cos(4*t)),0*t],1);ce=h_.mean(0);tr=np.zeros((39,3,8),F)
        for i in range(39): tr[i,:,:3]=[ce,h_[i],h_[i+1]];
        tr[...,5]=s;tr[...,:3]+=[.55,.78,s*.856];R.append((tr,CORA))
    return [(roda(a,yaw,1.,p),m) for a,m in R]
def torrao():
    """o pedaço de chão que subiu junto"""
    n,m=72,26;r=np.random.default_rng(6);a=np.linspace(0,2*np.pi,n+1);t=np.linspace(0,1,m);ru=sum((.10/k)*np.sin(a*k*2+r.uniform(0,6)) for k in(1,2,3,5,8));A,T_=np.meshgrid(a,t);P=[]
    fo=(1-T_**1.5)*.95+.05;no=1+ru[None]*(.5+1.6*T_)+.10*np.sin(A*7+T_*19)*T_+.07*np.sin(A*13-T_*31)*np.minimum(1,T_*4);X=12.2*np.cos(A)*fo*no;Z=4.2+9.6*np.sin(A)*fo*no;Y=-10.5*T_**1.15*(1+.10*np.sin(A*5));v=malha(np.stack([X,Y,Z],-1),np.stack([A*3,T_*3],-1),None,so=True);d=v[...,:3]-np.array([0,-3,4.2],F);v[...,3:6]*=np.sign((v[...,3:6]*d).sum(-1,keepdims=True)+1e-9);poe(v,TERR)
    c=np.array([0,.02,4.2]);q=np.stack([X[0],0*X[0]+.02,Z[0]],1);tr=np.zeros((n,3,8),F)
    for i in range(n): tr[i,:,:3]=[c,q[i],q[i+1]];tr[i,:,6]=tr[i,:,0]/3;tr[i,:,7]=tr[i,:,2]/3
    tr[...,4]=1;poe(tr,GRA);poe(quad((-3.6,.05,-5.2),(7.2,0,0),(0,0,5.3),CALP,(0,0,3,2.2),(0,1,0),so=True),CALP)
    for i in range(16):
        g=r.uniform(0,6.28);k=r.uniform(.35,.8);p=np.array([10*math.cos(g)*k,-7.*(1-k)-1.5,4.2+7.6*math.sin(g)*k]);L_=r.uniform(1.5,4.);s=np.linspace(0,1,12);poe(*tubo3(p+np.stack([.5*np.sin(s*5+i)*s,-L_*s,.5*np.cos(s*4+i)*s],1),.10*(1-.8*s)+.01,CASCA_P if i%3 else FERR,7))
def _H():
    predioH();torrao();palma((-7.4,0,-2.6),5.2,1,.5);palma((7.6,0,-2.2),4.4,2,-.5);obj('street_lamp_01',(4.2,0,-4.1),0,1.15);poe(roda(ESF,0,.10,(4.2,4.35,-4.1)),LUZT);poe_(orelhao((0,0,0)),(-4.2,0,-4.2),0)
HOSPV=pega(_H)
def _H2(): predioH();poe(*cxs((-8.6,-.9,-.6),(8.6,.0,9.6),TERR,2.))
HOSPR=pega(_H2)
def rua100():
    """a rua do hospital: paralelepípedo, calçada de mosaico, sobrados e um terreno com a cratera"""
    for x in np.arange(-36,36,8.):
        for z in np.arange(-14,7,7.): poe(quad((x,0,z),(8,0,0),(0,0,7),PARA,(x/2.6,z/2.6,(x+8)/2.6,(z+7)/2.6),(0,1,0),so=True),PARA)
        poe(quad((x,.15,7.),(8,0,0),(0,0,8.),CALP,(x/2.2,0,(x+8)/2.2,3.6),(0,1,0),so=True),CALP);poe(*cxs((x,0,6.88),(x+8,.16,7.02),ESB_))
    poe(quad((-9.5,.14,14.9),(19,0,0),(0,0,14),TERR,(0,0,5,4),(0,1,0),so=True),TERR)
    for a,b,h,k in((-33,-26,6.6,1),(-26,-18.5,5.0,2),(-18.5,-10.2,7.0,4),(10.2,17.,6.8,3),(17.,25,5.2,0),(25,33,7.1,2)): sobrado(a,b,h,k,np.random.default_rng(k+40))
    r=np.random.default_rng(9);[predio8(x,40+6*(i%3),9+2*(i%2),13+5*((i*7)%4),8,r,-1) for i,x in enumerate((-38,-25,25,38))];palma((-15.5,.15,9.5),6.2,3,.5);palma((12.2,.15,9.2),5.6,5,-.5);obj('street_lamp_01',(-6.,.15,7.8),0,1.15);poe(roda(ESF,0,.10,(-6.,4.5,7.8)),LUZT);obj('street_lamp_01',(8.6,.15,7.8),0,1.15);poe(roda(ESF,0,.10,(8.6,4.5,7.8)),LUZT);poe_(orelhao((0,0,0)),(-7.4,.15,8.6),10)
    for i,x in enumerate((-30,-14,11.,26,40)): poe(*tubo3([(x,0,7.6),(x,8.2,7.6)],.11,MAD,8))
    for k in range(3):
        for a,b in((-30,-14),(-14,11),(11,26),(26,40)): u=np.linspace(0,1,14);poe(*tubo3(np.stack([a+(b-a)*u,7.9-.22*k-1.0*4*u*(1-u)*.35,0*u+7.6+.1*k],1),.014,PRT,5))
    guarda('rua100')
