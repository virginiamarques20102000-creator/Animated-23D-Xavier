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
