# ===================================================== A RUA E A LAJE À NOITE (x ao longo da rua; calçada dele z 2.5..5.5; asfalto 5.5..13; casa em z=15)
LY=3.45;CX0,CX1=-2.0,9.6;GAR=PLA7
def _luz(n,c,em): return mat(n,c=c,em=em,tipo=2)
JLQ=[_luz('jl0',(1.,.55,.18),.62),_luz('jl1',(1.,.70,.36),.50),_luz('jl2',(.35,.62,1.),.42),_luz('jl3',(1.,.38,.10),.5)]
LAMP=[_luz(f'lamp{i}',c,4.2) for i,c in enumerate(((1.,.62,.20),(1.,.22,.12),(.20,.9,.35),(.25,.5,1.),(1.,.30,.75)))]
GELO=mat('gelo8',None,'ph/tx/dark_rock_n.jpg',c=(.62,.84,.98),ru=.10,re=1.8,nf=.5);GEL1=mat('gel1',c=(.72,.05,.04),ru=.20,re=1.4);GEL2=mat('gel2',c=(.80,.82,.84),ru=.2,re=1.4);SOMP=mat('somp','ph/tx/fabric_leather_02_d.jpg','ph/tx/fabric_leather_02_n.jpg',c=(.10,.10,.12),ru=.6,re=.8);CONE=mat('cone8',c=(.05,.05,.06),ru=.35,re=1.2);ANEL=mat('anel8',c=(.55,.56,.60),ru=.25,me=.6,re=1.6)
CARN=mat('carn8',None,'ph/tx/dark_rock_n.jpg',c=(.17,.036,.018),ru=.32,re=1.2,nf=1.);GORD=mat('gord8',None,'ph/tx/dark_rock_n.jpg',c=(.47,.215,.060),ru=.26,re=1.2,nf=.6);MIOL=mat('miol8','ph/tx/coast_sand_01_d.jpg','ph/tx/dark_rock_n.jpg',c=(3.0,2.5,1.45),ru=.7,nf=.8);SALS=mat('sals8',c=(.05,.30,.03),ru=.4,re=1.);BIG=mat('big8',c=(.03,.022,.02),ru=.7,tipo=11)
BALC=[mat(f'bal{i}',c=c,ru=.10,re=2.2) for i,c in enumerate(((.90,.05,.05),(.95,.60,.03),(.04,.35,.85),(.05,.60,.16),(.85,.10,.50),(.45,.12,.80)))]
def bola_(p,e,k,pit=0.,yaw=0.):
    b=roda(ESF,0,(.155*e,.195*e,.155*e));b=b.copy();y=b[...,1];b[...,0]*=1+.28*y/(.2*e);b[...,2]*=1+.28*y/(.2*e);return [(roda(b,yaw,1.,p,pit),BALC[k%6]),(roda(rev([(-.03,.018),(-.005,.006),(0,.0)],8),yaw,e,np.array(p)+[0,-.195*e,0],pit),BALC[k%6])]
def portao(ab=1.):
    """portão de ferro de duas folhas; ab 1 aberto (para dentro), 0 fechado"""
    R=[]
    for s in(-1,1):
        L=1.30;b=[tubo3([(0,y,0),(L,y,0)],.028,PRT,7) for y in(.12,1.25,2.45)]+[tubo3([(x,.12,0),(x,2.45+.16*math.sin(x/L*math.pi/2),0)],.017,PRT,6) for x in np.linspace(0,L,10)]+[tubo3([(q,1.25+.24*math.sin(a),0) for q,a in((L*.25+.0,0),)]+[(L*.25+.24*math.cos(a),1.25+.24*math.sin(a),0) for a in np.linspace(0,6.283,17)],.013,ANEL,5) if 0 else tubo3([(L*.5+.22*math.cos(a),1.85+.22*math.sin(a),0) for a in np.linspace(0,6.283,21)],.014,ANEL,5)]
        an=ab*98
        for v,m in b: R.append((roda(v,(180 if s>0 else 0)+(an if s>0 else -an),1.,(s*1.33,.15,15.08)),m))
    return R
def geladeira(p,yaw=0.,rol=0.):
    R=[(caixa((-.38,.06,-.34),(.38,1.80,.34),GEL1,so=True),GEL1),(caixa((-.375,1.22,-.375),(.375,1.79,-.33),GEL1,so=True),GEL1),(caixa((-.375,.08,-.375),(.375,1.19,-.33),GEL1,so=True),GEL1),(caixa((-.38,1.195,-.36),(.38,1.215,-.32),PRT,so=True),PRT)]+[tubo3([(.28,a,-.38),(.28,a+.02,-.44),(.28,b-.02,-.44),(.28,b,-.38)],.016,ANEL,7) for a,b in((1.32,1.62),(.72,1.10))]+[(caixa((-.34,.0,-.30),(.34,.07,.30),PRT,so=True),PRT)]
    for i,(x,y) in enumerate(((-.2,1.6),(-.05,1.5),(-.22,1.40),(-.15,.95),(.02,1.02))): R.append((caixa((x-.04,y-.04,-.385),(x+.04,y+.04,-.374),COL5[i%5],so=True),COL5[i%5]))
    return [(roda(v,yaw,1.,p,0,rol),m) for v,m in R]
def som_(p,yaw=0.,der=0.,bat=0.,T=0.):
    """paredão de som; der = quanto derreteu"""
    R=[]
    for k,(y0,h,r) in enumerate(((0,.95,.30),(.97,.72,.22))):
        n=9;w=.42;d=.32
        for a,b,c in((0,0,1),(0,0,-1),(1,0,0),(-1,0,0),(0,1,0)):   # faces bem divididas para poder escorrer
            U,V=np.meshgrid(np.linspace(-1,1,n),np.linspace(0,1,14))
            if c: P=np.stack([U*w*c*-1,y0+V*h,0*U+c*d],-1)
            elif a: P=np.stack([0*U+a*w,y0+V*h,U*d*a],-1)
            else: P=np.stack([U*w,0*U+y0+h,(V*2-1)*d],-1)
            v=malha(P,np.stack([U,V*2],-1),None,so=True);v[...,3:6]=F((a,b,c));R.append((v,SOMP))
        yc=y0+h*.45;q=1+.05*bat;cn=rev([(-.03,r*1.10),(0,r*1.12),(.0,r*1.0),(-.02*q,r*.98),(-.12,r*.35),(-.08*q,r*.33),(-.05*q,.0)],26);R.append((roda(cn,0,1.,(0,yc,-d-.01),-90),CONE));a=np.linspace(0,6.283,33);R.append(tubo3(np.stack([r*1.08*np.cos(a),yc+r*1.08*np.sin(a),0*a-d-.02],1),.016,ANEL,6))
        R.append((roda(ESF,0,(r*.3,r*.3,.04),(0,yc,-d+.05-.02*bat)),ANEL))
    if der>0:
        O=[]
        for v,m in R:
            v=v.copy();P=v[...,:3];y=P[...,1].copy();f=der*np.clip(y/1.7,0,1);on=np.sin(P[...,0]*9+T*2.)*np.cos(P[...,2]*8+1);P[...,1]=y*(1-.62*der)-.0*f;ex=1+der*(1.05*np.exp(-(P[...,1]/.16)**2)+.25*np.sin(y*5+T*1.7));P[...,0]*=ex;P[...,2]*=ex;P[...,0]+=.22*der*np.sin(y*3.2+T*1.3)*np.clip(y,0,1.7);P[...,1]=np.maximum(.012+.02*(on+1)*der,P[...,1]+.05*der*on);O.append((v,m))
        R=O
    return [(roda(v,yaw,1.,p),m) for v,m in R]
PAO8=mat('pao8','ph/tx/coast_sand_01_d.jpg','ph/tx/dark_rock_n.jpg',c=(2.1,.98,.27),ru=.42,re=1.,nf=.35);TOST=mat('tost8',c=(.13,.045,.012),ru=.6);CREM=mat('crem8',None,'ph/tx/dark_rock_n.jpg',c=(.95,.86,.56),ru=.28,re=1.5,nf=.4)
def espeto(p,d,tipo=0,e=1.,n=4,comido=0,fr=None):
    """espeto na direção d a partir do cabo p; 0 picanha, 1 pão de alho; fr = lado do corte do pão"""
    d,u,w=_eixo(d);p=np.array(p,float);R=[tubo3([p-d*.10*e,p+d*.02*e],.012*e,MAD,8),tubo3([p,p+d*(.62 if tipo==0 else .60)*e],.0042*e,ANEL,6)]
    if fr is not None: w=np.array(fr,float);w-=d*(w@d);w/=np.linalg.norm(w);u=np.cross(d,w)
    for i in range(n if tipo==0 else 3):
        if i>=(n if tipo==0 else 3)-comido: continue
        if tipo==0:
            c=p+d*(.17+i*.118)*e;t=np.linspace(-1,1,19);q=np.sqrt(np.clip(1-np.abs(t)**3.4,0,1));k_=1+.10*np.sin(t*7+i*2.1);R.append((tubo3(c+t[:,None]*u*.074*e-w*.004*e*np.cos(t*3)[:,None],.050*e*q*k_+.001,CARN,20,1.,3.)[0],CARN))
            R.append((tubo3(c+w*.021*e+t[:,None]*u*.070*e,.0385*e*q*k_+.001,GORD,18,1.,3.)[0],GORD));g=np.random.default_rng(i+int(abs(p[0])*90)%50)
            for x_ in(-.6,-.2,.2,.6): an=np.linspace(-.7,.7,9);R.append((tubo3(c+u*(x_+.12*an[:,None])*.070*e+w*.021*e+(.0385*e*(1+.10*math.sin(x_*7+i*2.1))*math.sqrt(1-abs(x_)**3.4)+.0005)*(np.cos(an)[:,None]*w+np.sin(an)[:,None]*d),.0034*e,TOST,6)[0],TOST))
            for x_ in range(9): a_,b_=g.uniform(-.7,.7),g.uniform(-.8,.8);R.append((roda(ESF,0,.0032*e,c+u*b_*.070*e+w*.021*e+.0385*e*math.sqrt(1-abs(b_)**3.4)*(math.cos(a_)*w+math.sin(a_)*d)),GEL2))
        else:
            c=p+d*(.175+i*.150)*e;t=np.linspace(-1,1,17);q=np.sqrt(np.clip(1-np.abs(t)**3.,0,1));L_=.070*e;R.append((tubo3(c+t[:,None]*d*L_,.043*e*q+.001,PAO8,18,1.,2.)[0],PAO8))
            sg=(c+w*.018*e)[None]+t[:,None]*d*L_*.84;R.append((tubo3(sg,.0285*e*q+.001,CREM,14,1.,2.)[0],CREM))
            for k in(-.62,-.2,.22,.64):   # marcas da grelha dos dois lados do corte
                for sd in(-1,1):
                    an=np.linspace(.62,1.9,8)*sd;C_=c+d*(k+.10*np.linspace(0,1,8)[:,None]*1.)*L_+(.0432*e*np.sqrt(1-abs(k)**3))*(np.cos(an)[:,None]*w+np.sin(an)[:,None]*u);R.append((tubo3(C_,.0042*e,TOST,6)[0],TOST))
            g=np.random.default_rng(i+3)
            for q_ in range(26): R.append((roda(ESF,0,.0050*e*(.6+g.random()*.7),c+d*g.uniform(-.052,.052)*e+u*g.uniform(-.017,.017)*e+w*.0445*e),SALS))
    return R
def caixa_gelo(p,yaw=0.):
    R=[(caixa((-.22,0,-.16),(.22,.25,.16),BALC[2],so=True),BALC[2]),(caixa((-.225,.09,-.165),(.225,.14,.165),GEL2,so=True),GEL2),(caixa((-.235,.235,-.175),(.235,.26,.175),GEL2,so=True),GEL2)];g=np.random.default_rng(8)
    for i in range(16): c=g.uniform((-.17,.25,-.11),(.17,.31,.11));R.append((roda(caixa((-.045,-.045,-.045),(.045,.045,.045),GELO,so=True),g.uniform(0,90),1.,c,g.uniform(-40,40),g.uniform(-40,40)),GELO))
    return [(roda(v,yaw,1.,p),m) for v,m in R]
def disfarce(pt,cai=0.):
    """boné de entregador e bigode de mentira"""
    f=np.array(pt['frente'],float);f/=np.linalg.norm(f);yaw=math.degrees(math.atan2(-f[0],-f[2]));t=np.array(pt['topo'],float);R=[]
    U,V=np.meshgrid(np.linspace(0,2*np.pi,33),np.linspace(0,1,9));H_=np.stack([.112*np.cos(U)*np.cos(V*np.pi/2)**.6,.125*np.sin(V*np.pi/2),.132*np.sin(U)*np.cos(V*np.pi/2)**.6],-1);v=malha(H_,np.stack([U,V],-1),None,so=True);v[...,3:6]*=np.sign((v[...,:3]*v[...,3:6]).sum(-1).mean());R.append((v,CHPB))
    U,V=np.meshgrid(np.linspace(-1,1,15),np.linspace(0,1,7));P=np.stack([.105*U*(1-.12*V),.012-.03*V-.03*U*U*V,-.095-.13*V*np.sqrt(np.clip(1-.75*U*U,0,1))],-1)
    for dy,sn in((0,1),(-.008,-1)): v=cima(malha(P+[0,dy,0],np.stack([U,V],-1),None,so=True));v[...,3:6]*=sn;R.append((v,CHPB))
    R.append((roda(ESF,0,.014,(0,.126,0)),BUS2));O=[(roda(v,yaw,1.,t+[0,-.045,0]-f*.03),m) for v,m in R]
    b=np.array(pt['boca'],float)+f*.018+[0,.024-cai*1.2,0];l=np.array([f[2],0,-f[0]]);a=np.linspace(0,1,9)
    for s in(-1,1): O.append((tubo3(b+s*a[:,None]*l*.055+np.stack([0*a,.004+.010*np.sin(a*np.pi)-.018*a**2+.016*a**6,0*a],1)+f*(-.010*a[:,None]),.0125*(1-a**2*.85),BIG,9)[0],BIG))
    return O
CHPB=mat('chpb',c=(.95,.42,.03),ru=.7,tipo=11)
def vira_z(i0,j0,K):
    """espelha o que foi posto desde i0: a fachada passa a olhar para +z"""
    for L,i in((C3_EV,i0),(C3_GV,j0)):
        for k in range(i,len(L)): L[k]=roda(L[k],180,1.,(0,0,K)).astype(F)
import c4 as _c4;C3_EV,C3_GV=_c4.EV,_c4.GV
def acesas(x0,x1,z,y0,y1,lado,r,dx=1.5,dy=2.9,f=.42,w=.8,h=1.1):
    """janelas acesas numa parede; lado -1 olha para -z"""
    for y in np.arange(y0,y1-h,dy):
        for x in np.arange(x0+.5,x1-w-.2,dx):
            if r.random()<f: m=JLQ[int(r.choice([0,0,1,1,2,3]))];poe(quad((x,y,z+lado*.03),(w,0,0),(0,h,0),m,n=(0,0,lado),so=True),m)
def predio8(x,z,w,h,d,r,lado): predio(x,z,w,h,d,r);acesas(x-w/2,x+w/2,z+lado*d/2,1.2,h-.5,lado,r,1.35,2.75,.40,.62,1.05)
def lixo_(cx_,cz_):
    r=np.random.default_rng(3)
    for i in range(11): a=i*2.4;q=.25+.62*math.sqrt(i/11);obj('trashbag',(cx_+q*1.25*math.cos(a),.15+.28*(i%3==0)*(i<7),cz_+q*.65*math.sin(a)),yaw=i*67,esc=1.25)
LIX=(-.4,3.75)
def vila():
    r=np.random.default_rng(17);L=120
    tira(-L,L,5.5,13,0.,ASF7,.33,90,12,lambda X,Z:.012*rui(X*.7,Z*.7)-.012+.04*np.sin(np.clip((Z-5.5)/7.5,0,1)*np.pi)-.03);tira(-L,L,2.4,5.36,.15,CAL7,.42);cx((-L,-.1,5.34),(L,.155,5.5),CMT);tira(-L,L,13.14,15.2,.15,CAL7,.42);cx((-L,-.1,13.),(L,.155,13.16),CMT)
    for x in np.arange(-60,61,5.): tira(x-1.1,x+1.1,9.2,9.34,.03,FAIX,.4)
    for x in(-6.5,8.5): obj('water_manhole_cover',(x,.012,7.4),esc=1.0)
    # a casa do churrasco: térreo com portão, escada e a laje em cima
    P=PLA7[1];Z1=24.5
    cx((CX0,.1,15),(-1.36,LY-.1,15.25),P,2.4);cx((1.36,.1,15),(CX1,LY-.1,15.25),P,2.4);cx((-1.40,2.80,15.),(1.40,LY-.1,15.25),P,2.4)
    for s in(-1,1): cx((s*1.36-.09,.15,14.94),(s*1.36+.09,2.86,15.02),PLA7[3],2.)
    cx((-1.5,2.80,14.93),(1.5,2.98,15.02),PLA7[3],2.);cx((CX0,.15,14.95),(-1.45,1.0,15.),AZB,1.);cx((1.45,.15,14.95),(CX1,1.0,15.),AZB,1.)
    for x in(3.1,6.7):   # janelas acesas com grade
        cx((x-.75,1.25,14.92),(x+.75,2.55,15.),PLA7[3],2.);cx((x-.66,1.33,14.90),(x+.66,2.47,14.94),JLQ[1]);cx((x-.02,1.33,14.87),(x+.02,2.47,14.92),GRD);[poe(*tubo3([(x+q,1.30,14.84),(x+q,2.50,14.84)],.010,PRT,5)) for q in np.linspace(-.62,.62,9)]
    # corredor e escada
    cx((-1.55,.05,15.2),(1.55,.15,25),AZU,1.);cx((-1.60,.1,15.2),(-1.36,LY,Z1),PLA7[3],2.);cx((1.36,.1,15.2),(1.60,LY-.02,Z1),PLA7[3],2.)
    n=16;z0=17.3
    for i in range(n): cx((-1.36,.15,z0+i*.27),(1.36,.15+(i+1)*(LY-.15)/n,z0+(i+1)*.27),CMT,1.);cx((-1.36,.13+(i+1)*(LY-.15)/n,z0+i*.27-.02),(1.36,.155+(i+1)*(LY-.15)/n,z0+i*.27+.03),COL5[0])
    ZF=z0+n*.27;cx((-1.36,.1,ZF),(1.36,LY,Z1),CMT)
    poe(roda(ESF,0,.08,(0,2.62,16.2)),LAMP[0]);obj('potted_plant_04',(-1.05,.15,15.9),esc=2.0)
    # laje: piso com o vão da escada
    for a,b,c,d in((CX0,CX1,15.,17.3),(1.36,CX1,17.3,ZF),(CX0,-1.36,17.3,ZF),(CX0,CX1,ZF,Z1)): cx((a,LY-.22,c),(b,LY,d),AZB if 0 else CMT,1.2);tira(a,b,c,d,LY+.004,CAL7,.55)
    for a,b in(((CX0,15.),(CX1,15.16)),((CX0,15.),(CX0+.16,Z1)),((CX1-.16,15.),(CX1,Z1)),((CX0,Z1-.16),(CX1,Z1))): cx((a[0],LY-.25,a[1]),(b[0],LY+.80,b[1]),BAF if 0 else P,2.1);cx((a[0]-.04,LY+.80,a[1]-.04),(b[0]+.04,LY+.87,b[1]+.04),PLA7[3],1.)
    for x in(-1.36,1.36): poe(*tubo3([(x,LY,17.3),(x,LY+.9,17.3),(x,LY+.9,ZF-.3)],.022,PRT,6));[poe(*tubo3([(x,LY,q),(x,LY+.9,q)],.012,PRT,5)) for q in np.arange(17.6,ZF-.2,.4)]
    # churrasqueira de tijolo com brasa
    a,b=GRX-.62,GRX+.62;z=GRZ
    cx((a,LY,z-.38),(b,LY+.62,z+.42),BAF,1.6);cx((a,LY+.62,z-.38),(a+.12,LY+1.05,z+.42),BAF,1.6);cx((b-.12,LY+.62,z-.38),(b,LY+1.05,z+.42),BAF,1.6);cx((a,LY+.62,z+.32),(b,LY+1.9,z+.44),BAF,1.6);cx((a,LY+1.55,z-.30),(b,LY+1.9,z+.42),BAF,1.6);cx((a+.30,LY+1.9,z-.05),(b-.30,LY+3.0,z+.40),BAF,1.6);cx((a-.05,LY+.58,z-.44),(b+.05,LY+.64,z-.30),MAR7)
    for i in range(46): poe(roda(ESF,0,(.05+.02*r.random(),.035,.05),(r.uniform(a+.18,b-.18),LY+.66+.03*r.random(),r.uniform(z-.24,z+.26))),BRR if i%5 else CIZ)
    for q in np.linspace(a+.2,b-.2,6): [poe(v,m) for v,m in espeto((q,LY+1.03,z-.42),(0,.03,1.),0,1.12)]
    poe(*tubo3([(a,LY+.99,z-.20),(b,LY+.99,z-.20)],.012,ANEL,6));poe(*tubo3([(a,LY+1.02,z+.22),(b,LY+1.02,z+.22)],.012,ANEL,6))
    # mesa comprida
    x,z=MEX,MEZ;cx((x-1.0,LY+.72,z-.42),(x+1.0,LY+.76,z+.42),TOB,1.);v=malha(*(lambda U,V:(np.stack([x-1.02+2.04*U,LY+.765-.30*V+.0*U,z-.44+.02*np.sin(U*40)*V],-1),np.stack([U*3,V*.5],-1)))(*np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,6))),None,so=True);v[...,3:6]*=np.sign(-v[...,5].mean());poe(v,TOA)
    for i in(-.9,.9):
        for q in(-.34,.34): poe(*tubo3([(x+i,LY,z+q),(x+i,LY+.72,z+q)],.02,GRD,6))
    for i in range(9): poe(roda(rev([(0,.028),(.10,.036),(.105,.030),(.08,.028),(.079,0)],12),0,1.,(x-.8+i*.2,LY+.765,z-.22+.14*(i%3))),COL5[i%5])
    obj('wooden_bowl_01',(x-.45,LY+.765,z+.12),esc=1.2);obj('wooden_bowl_01',(x+.55,LY+.765,z+.18),esc=1.1);obj('wooden_cutting_board',(x+.05,LY+.765,z+.10),yaw=20,esc=1.2)
    for i in range(6): [poe(v,m) for v,m in paof((x+.05+.09*(i%3)-.1,LY+.81,z+.05+.09*(i//3)),.06,60+i*7,.028)]
    for q,yw in(((x-1.35,LY,z+.1),100),((x+1.4,LY,z+.2),-95),((x-.2,LY,z+.95),180)): ani('plastic_monobloc_chair_01',q,1.,yw)
    cx((x+1.9,LY,z-.7),(x+2.5,LY+.38,z-.3),ISO);cx((x+1.87,LY+.38,z-.73),(x+2.53,LY+.45,z-.27),BUS2)
    # postinhos e varais de luz
    V_=[(CX0+.1,15.1),(CX1-.1,15.1),(CX1-.1,Z1-.1),(CX0+.1,Z1-.1),(3.8,Z1-.1),(3.8,15.1)]
    for x,z in V_: poe(*tubo3([(x,LY,z),(x,LY+3.0,z)],.03,GRD,7))
    t=np.linspace(0,1,24);c=0
    for a,b in((0,4),(5,2),(5,3),(1,4),(0,5),(5,1),(3,4),(4,2),(1,2)):
        A,B_=np.array((V_[a][0],LY+2.95,V_[a][1])),np.array((V_[b][0],LY+2.95,V_[b][1]));n_=int(np.linalg.norm(A-B_)/.55);C_=A+(B_-A)*t[:,None]-np.array([0,.42,0])*np.sin(t*np.pi)[:,None];poe(*tubo3(C_,.007,PRT,4))
        for i in range(1,n_): u=i/n_;p=A+(B_-A)*u-np.array([0,.42*math.sin(u*math.pi)+.07,0]);poe(roda(ESF,0,(.036,.05,.036),p),LAMP[0 if (a,b) in((0,5),(5,1)) and i%2 else c%5]);c+=1
    # bandeirinhas
    for k,(a,b) in enumerate((((CX0,LY+2.6,17.),(CX1,LY+2.6,17.)),((CX0,LY+2.6,21.),(CX1,LY+2.6,21.)))):
        A,B_=np.array(a),np.array(b)
        for i in range(26): u=(i+.5)/26;p=A+(B_-A)*u-np.array([0,.35*math.sin(u*math.pi),0]);m=COL5[(i+k)%5];poe(np.array([[[p[0]-.12,p[1],p[2],0,0,-1,0,0],[p[0]+.12,p[1],p[2],0,0,-1,1,0],[p[0]-.12,p[1]-.26,p[2],0,0,-1,0,1]],[[p[0]+.12,p[1],p[2],0,0,-1,1,0],[p[0]+.12,p[1]-.26,p[2],0,0,-1,1,1],[p[0],p[1]-.17,p[2],0,0,-1,.5,.6]]],F),m)
    obj('potted_plant_01',(CX1-.6,LY,15.7),esc=1.2);obj('potted_plant_02',(CX0+.6,LY,15.7),esc=1.5);poe(roda(rev([(0,.46),(.10,.50),(.62,.60),(.66,.64),(.70,.64),(.80,.40),(.86,.12),(.88,0)],40),0,1.1,(-1.1,LY+.9,23.4)),CXA);cx((-1.8,LY,22.8),(-.4,LY+.9,24.1),BAF,1.6)
    # vizinhos dos dois lados da rua
    x=CX1+.05;k=2
    for w,h in((5.4,6.9),(4.6,5.2),(6.0,7.2),(5.2,6.6)): sobrado(x,x+w-.06,h,k,r);x+=w;k+=1
    x=CX0-.05;k=4
    for w,h in((4.8,5.2),(6.0,7.0),(5.2,5.2),(6.0,7.2)): sobrado(x-w+.06,x,h,k,r);x-=w;k+=1
    i0,j0=len(C3_EV),len(C3_GV);x=-26.;k=1
    for w,h in((5.4,7.2),(4.8,6.9),(6.4,7.4),(5.,7.),(5.6,7.2),(6.4,7.),(5.4,7.3),(6.,7.),(5.2,7.2)): sobrado(x,x+w-.06,h,k,r);x+=w;k+=1
    vira_z(i0,j0,17.4)
    for x in np.arange(-24,26,2.6):   # algumas janelas acesas nas casas
        if r.random()<.55: m=JLQ[int(r.integers(4))];poe(quad((x-.35,4.35,2.52),(.75,0,0),(0,1.3,0),m,n=(0,0,1),so=True),m)
        if r.random()<.5 and not CX0-1<x<CX1+1: m=JLQ[int(r.integers(4))];poe(quad((x-.35,4.35,14.88),(.75,0,0),(0,1.3,0),m,n=(0,0,-1),so=True),m)
    lixo_(*LIX);ani('metal_trash_can',(-2.3,.15,3.3),1.05,20,pula=('rust',));obj('cardboard_box_01',(1.35,.15,3.4),yaw=25,esc=1.1);obj('cardboard_box_01',(1.7,.15,4.1),yaw=70,esc=.8)
    # postes de luz
    for x in(-9.5,3.9,16.): poe(*tubo3([(x,0,5.0),(x,7.2,5.0)],.10,CMT,10));poe(*tubo3([(x,6.4,5.0),(x,6.9,5.5),(x,6.95,6.7)],.035,INOX,7));cx((x-.12,6.82,6.4),(x+.12,6.95,7.1),INOX);cx((x-.09,6.80,6.45),(x+.09,6.825,7.05),LAMP[0]);poe(roda(rev([(0,.20),(.5,.20),(.52,0)],14),0,1.,(x+.28,5.6,5.0)),INOX)
    t=np.linspace(0,1,20)
    for a,b in((-9.5,3.9),(3.9,16.),(16.,40.),(-34,-9.5)):
        for k_,zz in enumerate((4.6,4.9,5.3)): poe(*tubo3(np.stack([a+(b-a)*t,7.0-(.40+.09*k_)*np.sin(t*np.pi),0*t+zz],1),.013,K7P,4))
    obj('covered_car',(-8.5,.0,6.6),yaw=90);obj('covered_car',(12.5,.0,11.8),yaw=-90);ani('fire_hydrant',(7.6,.15,4.9),1.,0)
    # prédios e morro aceso
    for f,z in enumerate((36,56,82)):
        x=-150+f*9
        while x<150: w=r.uniform(11,17);predio8(x+w/2,z,w,r.uniform(9,14)+f*7,11,r,-1);x+=w+r.uniform(4,16)
    for f,z in enumerate((-20,-42,-70)):
        x=-150+f*7
        while x<150: w=r.uniform(12,18);predio8(x+w/2,z,w,r.uniform(13,22)+f*8,13,r,1);x+=w+r.uniform(2,9)
    x=np.linspace(-520,520,150);z=np.linspace(96,560,80);X,Z=np.meshgrid(x,z);al=lambda X,Z:-1+(100*np.exp(-(((X+45)/95.)**2+((Z-230)/80.)**2))+130*np.exp(-(((X-170)/120.)**2+((Z-330)/110.)**2))+80*np.exp(-(((X+300)/130.)**2+((Z-300)/100.)**2)))*sms(96,150,Z)+(2.*rui(X*.07,Z*.07)+.8*rui(X*.3,Z*.3,2))*sms(96,130,Z);poe(cima(malha(np.stack([X,al(X,Z),Z],-1),np.stack([X*.11,Z*.11],-1),None,so=True)),VEG)
    M=[BAF,BAF,BAI,*RBO,BAF,*PLA7]
    for i in range(620):
        x=(-45 if i%3 else 120)+r.normal(0,46);z=r.uniform(112,260);y=float(al(np.array(x),np.array(z)))
        if y<4: continue
        w=r.uniform(4.6,7);h=r.uniform(2.8,6.5);m=M[int(r.integers(len(M)))];cx((x-w/2,y-5,z-2.6),(x+w/2,y+h,z+2.6),m,2.2)
        for q in(-.27,.18):
            if r.random()<.72: m=JLQ[int(r.choice([0,0,1,3,2]))];poe(quad((x+q*w-.5,y+h-2.0,z-2.66),(1.0,0,0),(0,1.2,0),m,n=(0,0,-1),so=True),m)
    morro((-250,-760),[(-4,125),(26,112),(66,98),(108,84),(144,66),(170,44),(184,24),(190,9),(191,0)],1.3,PDR,(7,4),.055,90,(1.,1.15));morro((120,-720),[(-4,220),(36,160),(86,102),(118,50),(126,0)],4.,MNT,(9,3),.10,90,(1.15,.9))
    guarda('vila')
GRX,GRZ=8.2,20.6;MEX,MEZ=4.6,18.6
import gente3d as _g3;G3CON=_g3.CONV
vila();_anc.clear()
