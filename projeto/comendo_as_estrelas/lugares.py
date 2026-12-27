"""lugares.py — a nave e o quintal de noite"""
from seres3 import *
# ================= NAVE (casco visto de perto; comprimento em z)
PLA=ph('placa','metal_plate_02',c=(1.45,1.45,1.5),ru=.65,re=1.,nf=1.);PL2=ph('placa2','metal_plate',c=(1.2,1.22,1.28),ru=.6,re=1.);AZU=ph('azul','blue_metal_plate',c=(1.,1.,1.),ru=.5,re=1.);ESC=mat('escuro',c=(.035,.037,.042),ru=.5,re=.7);MAN=mat('manta','ph/tx/leather_white_d.jpg','ph/tx/leather_white_n.jpg',c=(.60,.61,.64),ru=.8,nf=1.3)
def _ouro():
    r=np.random.default_rng(4);n=768;h=sum(a*cv2.resize(np.tile(r.random((k,k)).astype(np.float32),(1,1)),(n,n),interpolation=cv2.INTER_LINEAR) for k,a in((14,1.),(30,.55),(70,.25)));h=np.abs(h-h.mean());gx=cv2.Sobel(h,5,1,0,ksize=3)*9;gy=cv2.Sobel(h,5,0,1,ksize=3)*9;z=1/np.sqrt(gx*gx+gy*gy+1);cv2.imwrite(B+'k31/t/ouro_n.png',(np.dstack([z,-gy*z*-1,-gx*z])*127.5+127.5).clip(0,255))
    # painel solar
    s=np.zeros((512,512,3),np.uint8);s[:]=(70,30,14);
    for i in range(0,512,64): s[:,i:i+3]=(190,190,185);s[i:i+3]=(190,190,185)
    for i in range(16,512,16): s[:,i:i+1]=np.maximum(s[:,i:i+1],(110,70,40))
    cv2.imwrite(B+'k31/t/solar.png',s)
if not os.path.exists(B+'k31/t/ouro_n.png'): _ouro()
OUR=mat('ouro',None,'k31/t/ouro_n.png',c=(1.,.62,.18),ru=.24,me=1.,nf=1.2,re=1.);SOLAR=mat('solar','k31/t/solar.png',None,c=(1.2,1.2,1.3),ru=.18,re=1.);LVM=mat('luzverm',c=(1.,.06,.03),em=9.,tipo=2);LAM=mat('luzquente',c=(1.,.62,.25),em=7.,tipo=2);LVD=mat('luzverde',c=(.2,1.,.45),em=5.,tipo=2);VSC=mat('vidrosc',c=(.01,.012,.016),ru=.05,re=1.)
def curva(R_,a0,a1,z0,z1,m,e=.03,uv=1.):
    """placa curva do cilindro (ângulo em rad, 0 = topo)"""
    n=max(2,int(abs(a1-a0)*14));a=np.linspace(a0,a1,n+1);T=[]
    for p,q in zip(a,a[1:]):
        P=[(R_*math.sin(t),R_*math.cos(t),z) for t,z in((p,z0),(q,z0),(q,z1),(p,z1))];N=[(math.sin(t),math.cos(t),0) for t in(p,q,q,p)];U=[(t*R_*uv,z*uv) for t,z in((p,z0),(q,z0),(q,z1),(p,z1))]
        T+=[[*P[k],*N[k],*U[k]] for k in(0,1,2,0,2,3)]
    v=np.array(T,np.float32).reshape(-1,3,8);poe(v,m)
    for t,s in((a0,-1),(a1,1)): n_=np.array([math.cos(t)*s,-math.sin(t)*s,0]);o=np.array([R_*math.sin(t),R_*math.cos(t),z0]);quad(o,(0,0,z1-z0),-o*[1,1,0]/R_*e,m,(0,0,z1-z0,e),n_)
    for z,s in((z0,-1),(z1,1)):
        for p,q in zip(a,a[1:]): A_=np.array([R_*math.sin(p),R_*math.cos(p),z]);C_=np.array([R_*math.sin(q),R_*math.cos(q),z]);quad(A_,C_-A_,-A_*[1,1,0]/R_*e,m,(0,0,.3,e),(0,0,s))
RC=2.2
def nave():
    curva(RC-.03,-math.pi,math.pi,-7,7,ESC);rr=random.Random(2)
    for i in range(-7,7):
        k=9
        for j in range(k):
            a=-math.pi+2*math.pi*(j+.5*(i%2))/k;m=rr.choice([PLA,PLA,PLA,PL2,MAN,MAN,OUR if i in(-3,2,3) else PLA])
            if i in(0,) and j in(4,): m=PL2
            curva(RC+rr.uniform(0,.012),a+.008,a+2*math.pi/k-.008,i+.015,i+.985,m,uv=.8)
    for z in np.arange(-7,7.1,1.):
        for a in np.arange(-math.pi,math.pi,math.pi/18): p=np.array([(RC+.012)*math.sin(a),(RC+.012)*math.cos(a),z+.05]);poe(roda(ESF[::3],0,.012,p),ANEL)
    for a in(-.55,.55,1.6,-1.6):   # corrimãos amarelos
        for z0 in np.arange(-6.5,6.,2.4): q=lambda r,z:(r*math.sin(a),r*math.cos(a),z);v,m=tubo3(suave([q(RC,z0),q(RC+.12,z0+.03),q(RC+.14,z0+.2),q(RC+.14,z0+1.5),q(RC+.12,z0+1.68),q(RC,z0+1.7)],30),.017,AMA,10);poe(v,m)
    for a,z,s in((.25,-1.9,.35),(-.95,1.2,.5),(.95,3.2,.45),(-.3,4.4,.4),(1.2,-3.5,.5),(-1.25,-4.,.45)):   # caixas técnicas
        v=np.concatenate([caixa((-s/2,0,-s*.7),(s/2,s*.45,s*.7),PL2,so=True)]);v=roda(v,0,1.,(0,RC,0));p=roda(v,0,1.,(0,0,z),rol=-math.degrees(a));poe(p,PL2);v=roda(caixa((-s*.4,s*.45,-s*.55),(s*.4,s*.47,s*.55),ESC,so=True),0,1.,(0,RC,0));poe(roda(v,0,1.,(0,0,z),rol=-math.degrees(a)),ESC);poe(roda(roda(ESF,0,.022,(s*.3,RC+s*.48,s*.45)),0,1.,(0,0,z),rol=-math.degrees(a)),(LVM,LVD,LAM)[int(z*3)%3])
    for x0,s in((-1,-1),(1,1)):   # painéis solares
        for z0 in(-5.5,2.8):
            quad((s*3.2,.05,z0),(s*9,0,0),(0,0,2.6),SOLAR,(0,0,9,2.6),(0,1,0));quad((s*3.2,.02,z0),(s*9,0,0),(0,0,2.6),OUR,(0,0,9,2.6),(0,-1,0));caixa((min(s*2,s*12.3),0,z0+1.26),(max(s*2,s*12.3),.07,z0+1.34),PL2)
            for i in range(10): caixa((s*(3.2+i)-.02,-.0,z0-.02),(s*(3.2+i)+.02,.07,z0+2.62),ANEL)
    # antena e torre
    for (x,z) in((.0,6.2),): v=lat([(-.0,.02),(.10,.45),(.28,.85),(.45,1.08),(.44,1.10),(.27,.88),(.08,.47),(-.03,.0)],30);poe(roda(v,0,1.,(x,RC+1.5,z),pit=-35),MAN);poe(*tubo3([(x,RC,z),(x,RC+1.5,z)],.06,PL2,10));poe(*tubo3([(x,RC+1.5,z),(x,RC+2.05,z-.6)],.02,ESC,8))
    for (n,l) in(((-.8,-5.),1.9),((.9,5.2),1.5)): poe(*tubo3([(n[0],RC-.2,n[1]),(n[0],RC+l,n[1])],[.03,.008],ANEL,8));poe(roda(ESF,0,.03,(n[0],RC+l,n[1])),LVM)
    # painel aberto do conserto em (0,topo,0)
    y=RC;caixa((-.34,y-.10,-.30),(.34,y+.035,-.27),PL2);caixa((-.34,y-.10,.27),(.34,y+.035,.30),PL2);caixa((-.34,y-.1,-.3),(-.31,y+.035,.3),PL2);caixa((.31,y-.1,-.3),(.34,y+.035,.3),PL2);caixa((-.31,y+.0,-.27),(.31,y+.005,.27),ESC);r2=random.Random(5)
    for i in range(12): c_=[LVM,AMA,BOR,LVD,AZU,MAN][i%6];c_=mat(f'fio{i%6}',c=((.8,.05,.03),(.95,.6,.05),(.06,.06,.07),(.05,.45,.15),(.05,.15,.7),(.85,.85,.85))[i%6],ru=.4,re=.5);z=-.24+i*.042;poe(*tubo3(suave([(-.31,y+.02,z),(-.12,y+.03+.04*r2.random(),z+r2.uniform(-.06,.06)),(.08,y+.03+.05*r2.random(),z+r2.uniform(-.06,.06)),(.31,y+.02,z+r2.uniform(-.04,.04))],24),.0075,c_,8))
    for x in(-.18,.0,.18): caixa((x-.05,y+.004,-.09),(x+.05,y+.05,.09),PL2 if x else ESC);poe(roda(ESF,0,.009,(x,y+.055,.05)),(LVM,LVD,LVM)[int(x*6)+1])
    v=roda(caixa((-.34,0,0),(.34,.02,.6),PLA,so=True),0,1.,(0,y+.04,.32),pit=62);poe(v,PLA)
    for x in(-.28,.28):
        for z in(-.285,.285): poe(roda(lat([(0,.018),(.012,.018),(.014,.0)],6),0,1.,(x,y+.035,z)),ANEL)
nave();EV.append(np.zeros((0,3,8),np.float32));EM.append(np.zeros(0,np.int32))
for z,s in((-7,-1),(7,1)):   # tampas: escotilha e bocais
    for r0,r1,z0,z1,m in((RC,1.5,0,.45,PLA),(1.5,.9,.45,.62,OUR),(.9,.0,.62,.66,PL2)): poe(roda(lat([(z0,r0),(z1,r1)],40),0,1.,(0,0,z),pit=90 if s>0 else -90),m)
    for a in range(4): poe(roda(lat([(.4,.10),(.62,.12),(.80,.26),(.79,.22),(.5,.05)],18),0,1.,(1.5*math.cos(a*1.571+.785),1.5*math.sin(a*1.571+.785),z),pit=90 if s>0 else -90),ESC)
guarda('nave')
SETS['longe']=[(roda(v,58,1.,(3.2,5.0,30.),pit=-14,rol=12),m) if len(v) else (v,m) for v,m in SETS['nave']]
# ================= QUINTAL
GRA=ph('grama','leafy_grass',c=(.22,.36,.15),ru=1.);FOL=mat('folha',c=(.11,.235,.045),ru=.55,re=.35);FO2=mat('folha2',c=(.19,.27,.07),ru=.55,re=.35);FO3=mat('folha3',c=(.065,.15,.04),ru=.5,re=.35);REB=ph('muro','white_stucco',c=(.72,.60,.46),ru=.95);POR=ph('porta','worn_planks',c=(.55,.75,.72),ru=.8);LUZ=mat('dentro',c=(1.,.66,.30),em=2.6,tipo=2);
for _m,_c in((PLA,(.50,.52,.55)),(PL2,(.27,.29,.32)),(AZU,(.42,.46,.54))): MA[_m].d=-1;MA[_m].c[:]=_c;MA[_m].me=0.;MA[_m].nf=.7
PIN=ph('pinho','dark_wood',c=(.8,.65,.5),ru=.8);LEN=mat('lencol',None,'ph/tx/denim_fabric_03_n.jpg',c=(.86,.84,.80),ru=.95,tipo=3,nf=.4);CAM=mat('camisa',None,'ph/tx/denim_fabric_03_n.jpg',c=(.75,.16,.10),ru=.95,tipo=3,nf=.4);TOA=mat('toalha',None,'ph/tx/denim_fabric_03_n.jpg',c=(.10,.34,.55),ru=.95,tipo=3,nf=.4);TEL=ph('telha','rusty_metal_02',c=(1.1,.7,.55),ru=.9);COR=mat('corda',c=(.75,.72,.62),ru=.9);BRT=mat('azulejo',c=(.85,.80,.66),ru=.3,re=.5);MOV=ph('armario','dark_wood',c=(1.1,.8,.5),ru=.6,re=.5)
def quintal():
    quad((-14,0,-9),(28,0,0),(0,0,18.5),GRA,(0,0,14,9),(0,1,0));r=np.random.default_rng(3)
    # capim em fios: denso perto do centro
    N_=75000;u=r.random(N_);R_=.25+5.8*u**.75;a=r.random(N_)*6.283;x=R_*np.cos(a);z=R_*np.sin(a)-.3;h=(.045+.075*r.random(N_)**1.5)*(1+.3*np.sin(x*2)*np.sin(z*2.3));dentro=((np.abs(x)<.78)&(z>-1.30)&(z<.62));h=np.where(dentro,h*.45,h)
    ok=z<4.9;x,z,h=x[ok],z[ok],h[ok];n=len(x);d=r.random(n)*6.283;w=.0032+.0032*r.random(n);bx,bz=np.cos(d),np.sin(d);inc=.25+.75*r.random(n);T=[]
    for (k0,k1) in((0,.55),(.55,1.)):
        def P(k,s): c_=inc*k*k;return np.stack([x+bx*h*c_-bz*w*s*(1-k**2),h*k*(1-.25*c_),z+bz*h*c_+bx*w*s*(1-k**2)],-1)
        no=np.stack([-bx*.55,np.ones(n)*.8,-bz*.55],-1);A_,B1,C1,D1=P(k0,-1),P(k0,1),P(k1,1),P(k1,-1);f=lambda p:np.concatenate([p,no,np.zeros((n,2))],-1);T.append(np.stack([f(A_),f(B1),f(C1)],1))
        if k1<1: T.append(np.stack([f(A_),f(C1),f(D1)],1))
    c_=r.integers(0,5,n)
    for q,m in enumerate((FOL,FOL,FO2,FO3,FO3)): s=c_==q;poe(np.concatenate([t[s] for t in T]),m)
    # casa ao fundo
    z=5.;quad((-9,0,z),(8.55,0,0),(0,3.1,0),REB,(0,0,5,1.8),(0,0,-1));quad((.55,0,z),(1.05,0,0),(0,3.1,0),REB,(0,0,.6,1.8),(0,0,-1));quad((-.45,2.12,z),(1.,0,0),(0,.98,0),REB,(0,0,.6,.6),(0,0,-1));quad((1.6,0,z),(1.4,0,0),(0,1.05,0),REB,(0,0,.8,.6),(0,0,-1));quad((1.6,2.05,z),(1.4,0,0),(0,1.05,0),REB,(0,0,.8,.6),(0,0,-1));quad((3.,0,z),(6,0,0),(0,3.1,0),REB,(0,0,3.5,1.8),(0,0,-1))
    for a_,b_ in(((-.53,0,z-.03),(-.45,2.2,z+.12)),((.55,0,z-.03),(.63,2.2,z+.12)),((-.53,2.12,z-.03),(.63,2.2,z+.12)),((1.52,.97,z-.06),(3.08,1.05,z+.12)),((1.52,2.05,z-.03),(3.08,2.12,z+.12)),((1.52,1.05,z-.03),(1.6,2.05,z+.12)),((3.,1.05,z-.03),(3.08,2.05,z+.12)),((2.27,1.05,z),(2.33,2.05,z+.04)),((1.6,1.53,z),(3.,1.57,z+.04))): caixa(a_,b_,POR,.8)
    # cozinha acesa por dentro
    quad((-1.4,0,z+2.4),(5,0,0),(0,3.,0),BRT,(0,0,3,2),(0,0,-1));quad((-1.4,0,z+.1),(0,0,2.3),(0,3,0),BRT,n=(1,0,0));quad((3.6,0,z+.1),(0,0,2.3),(0,3,0),BRT,n=(-1,0,0));quad((-1.4,0,z+.1),(5,0,0),(0,0,2.3),PIN,(0,0,3,1.5),(0,1,0));quad((-1.4,2.9,z+.1),(5,0,0),(0,0,2.3),BRT,n=(0,-1,0));caixa((1.2,0,z+1.7),(3.5,.9,z+2.35),MOV);caixa((1.2,.9,z+1.65),(3.5,.95,z+2.38),PL2);caixa((-.2,1.5,z+2.05),(1.1,2.2,z+2.38),MOV);poe(roda(ESF,0,.07,(.9,2.45,z+1.1)),LAM);poe(*tubo3([(.9,2.5,z+1.1),(.9,2.9,z+1.1)],.008,ESC,6))
    v=roda(caixa((0,0,0),(.96,2.08,.045),POR,.8,so=True),-118,1.,(-.45,.02,z+.02));poe(v,POR)
    for i in range(46): poe(*tubo3([(-9+i*.4,3.02,z-.55),(-9+i*.4,3.5,z+1.4)],.105,TEL,8,.8,2))
    caixa((-9.1,2.93,z-.55),(9.1,3.0,z+.2),PIN)
    # muro dos lados e do fundo
    quad((-7,0,-9),(0,0,14),(0,2.1,0),REB,(0,0,8,1.2),(1,0,0));quad((7,0,-9),(0,0,14),(0,2.1,0),REB,(0,0,8,1.2),(-1,0,0))
    # varal
    for x in(-3.6,3.4): poe(*tubo3([(x,0,2.3),(x,2.25,2.3)],.045,PIN,10,.5));caixa((x-.3,2.1,2.27),(x+.3,2.17,2.33),PIN)
    for dz in(0,): P=[(-3.6+7*t,2.18-.16*math.sin(math.pi*t),2.3) for t in np.linspace(0,1,30)];poe(*tubo3(P,.006,COR,6))
    obj('plastic_monobloc_chair_01',(-1.75,0,1.35),yaw=150);obj('football',(1.35,0,.55),pula=('defl',));obj('potted_plant_01',(1.05,-.40,4.6),esc=1.);obj('potted_plant_01',(-1.05,-.40,4.65),yaw=80,esc=.9)
quintal();guarda('quintal')
def varal(T,v=.10):
    R=[]
    for x0,x1,y1,l,m,s in((-2.9,-1.55,2.09,1.25,LEN,0),(-1.35,-.75,2.03,.65,CAM,2),(1.15,1.75,2.05,.80,TOA,4),(2.0,3.0,2.10,1.1,LEN,1)): R.append(cortina(x0,x1,y1-l,y1,2.33,T,v,m,s))
    return R
guarda('vazio');pronto()
