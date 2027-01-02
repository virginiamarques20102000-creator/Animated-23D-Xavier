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
