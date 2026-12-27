"""filme.py — "A última luz acesa": o Caio mergulha na cidade afundada. 1080x1920, 60 fps"""
from base32 import *
VEL=1.0;W_=json.load(open(B+K+'w.json'))
SEQ=[('n0_1',.70),('n1_1',.25),('n2_1',2.75),('v0_0',.45),('n3_1',1.25),('n4_0',1.45),('s0_0',2.0),('v1_0',1.55)]
VOZ={};DUR={};_a=0.
for n,g in SEQ:
    v=VEL if n[0]=='n' else 1.;x0_=max(0,W_[n][0][1]-.10);x1_=W_[n][-1][2]+.12;_a+=g;VOZ[n]=round(_a-x0_/v,3);W_[n]=[(w,a/v,b/v) for w,a,b in W_[n]];DUR[n]=x1_/v;_a=VOZ[n]+DUR[n]
K_={n[:2]:n for n in VOZ};lp=lambda s:re.sub(r'[^\wà-ú]','',s.lower())
def ww(n,p,x=-.06,k=0): i=[i for i,q in enumerate(W_[K_[n]]) if lp(q[0])==p][k];return VOZ[K_[n]]+W_[K_[n]][i][1]+x
v0=lambda n,x=0.:VOZ[K_[n]]+W_[K_[n]][0][1]+x
fv=lambda n:VOZ[K_[n]]+DUR[K_[n]]
SINO_=round(fv('n1')+.10,3);HOMEM=round(SINO_+1.25,3);CLI1=round(fv('v0')+.62,3);PORTA=round(fv('n4')+1.02,3);VIRA=round(fv('s0')+.55,3);CLI2=round(fv('v1')+.42,3);SUS=round(CLI2+1.15,3);FIM0=SUS+1.45;ACENDE=round(FIM0+1.75,3);FIM=ACENDE+1.75
def fala(T,n): return any(VOZ[K_[n]]+a-.03<T<VOZ[K_[n]]+b+.03 for _,a,b in W_[K_[n]])
boca=lambda T,n:(.15+.55*abs(math.sin(T*10.3))*abs(math.sin(T*4.1+.5))) if fala(T,n) else 0.
JL=lambda z:(z,1.55)
def jan(on=1.): MA[JAN].em=2.6*on;MA[LUZ].em=9.*on;C4.pronto()
# ---------------- a represa
def a1(t,d,T):   # desce sozinho no escuro; a luz lá embaixo
    u=t/d;jan();s=S_(P3(t,d,(-300,-13800,15000,2,30,-6,860),(-200,-11600,17200,3,24,3,980)),'rua',.40).lampjan(1.25);s.ator('nada',(-.15+.1*math.sin(T),13.0-2.0*u,18.1+1.6*u),T,1.,rol=54,lan=dict(z=.55,f=34),bol=.6);s.foco=4200;s.fill=(.025,.05,.06);return s
def a2(t,d,T):   # a cidade inteira por cima dos telhados
    u=t/d;s=S_(P3(t,d,(1600,-8800,3000,8,24,5,820),(300,-6600,10500,4,17,-3,900),e=1.),'rua',.50).lampjan(1.3);s.ator('costas',(.25-.5*u,6.9-1.7*u,6.8+8.*u),T,1.,rol=8*math.sin(T*.8),lan=dict(z=1.6,f=34,y=-.4),bol=1.2);s.ag['ab']=(.095,.048,.038);s.fill=(.025,.05,.06);return s
def b1(t,d,T):   # nadando entre os postes
    u=t/d;z=4.2+4.6*u*d/2.;s=S_(P3(t,d,(-1900,-1500,z*1000+500,-90,-4,3,760),(-1750,-1750,z*1000+300,-90,2,-2,820),e=.0001),'rua',.42);s.cm.o=np.array([-1900+150*u,-1550-150*u,(z+.35)*1000]);s.ator('nada',(.85,1.75+.05*math.sin(T*1.7),z),T,1.,rol=4*math.sin(T*1.1),lan=dict(z=.10,f=26),bol=.2);s.foco=2750;s.dof=.25;s.fill=(.035,.065,.08);return s
def b2(t,d,T):   # o carro coberto de lodo
    u=t/d;s=S_(P3(t,d,(250,-700,11300,-10,-5,-4,820),(-100,-1000,12100,-13,-1,3,900)),'rua',.42);s.ator('nada',(2.7-2.9*u,2.15+.1*math.sin(T*1.5),17.9),T,1.,rol=6,lan=dict(z=-.75,f=26,y=-.30),bol=.9);s.foco=4200;s.fill=(.03,.06,.07);return s
def b3(t,d,T):   # o balanço que vai e vem sozinho
    u=t/d;a=27*math.sin(T*2.35);s=S_(P3(t,d,(300,-1050,23300,-26,-3,5,820),(700,-1250,24100,-24,0,-2,960)),'rua',.50);s.d=balanco(a);p=np.array([-.5,1.7,22.6]);s.l.insert(1,(p,(30,28,23.5),.02,2));s.cone=(nor3(np.array([1.9+.4*math.sin(T*.9),1.1,26.2])-p),20,7);s.foco=3100;s.dof=.3;return s
def b4(t,d,T):   # o rosto dele, lembrando
    u=t/d;s=S_(P3(t,d,(-150,-1620,20300,6,1,3,900),(-60,-1650,20700,2,0,-3,1060)),'rua',.42);s.ator('busto',(0,1.66+.02*math.sin(T*1.4),22.),T,1.,medo=.35,ox=.35*math.sin(T*.8)-.2,oy=.1,yaw=.12*math.sin(T*.6),bol=1.1);s.l.insert(1,((.5,1.15,21.5),(.62,.66,.62),.1,0));s.foco=1500;s.dof=.55;s.fill=(.035,.06,.07);return s
def b5(t,d,T):   # o sino toca do lado dele
    a=34*math.sin(t*5.4+.25)*math.exp(-t*.18);s=S_(P3(t,d,(-1500,-1650,20900,26,-3,6,760),(-1650,-1750,21250,25,-6,-2,820),trem=.45*pul(t,.04,3.)+.1),'rua',.55);s.d=sino(a);j=sm(.05,.22,t);s.ator('busto',(-1.45+.22*j,1.55-.10*j,22.35),T,1.,medo=.4+.6*j,ox=-.75*j,yaw=-.42*j,treme=.7*j,ab=1.,rol=-5*j);p=np.array([-1.6,1.55,21.7]);s.l.insert(1,(p,(22,20.5,17),.02,2));s.cone=(nor3(np.array([-3.,1.9,23.65])-p),30,12);s.foco=2300;s.fill=(.04,.07,.08);return s
def b6(t,d,T):   # a lanterna vira: um homem atrás do vidro
    q=sm(.10,.34,t);s=S_(P3(t,d,(-2500,-1600,18400,58,0,-3,820),(-2900,-1620,18000,88,0,2,900),e=.35,trem=.5*pul(t,.36,4)),'rua',.35);p=np.array([-2.0,1.45,18.35]);al=np.array([-5.0,1.50,20.6-2.72*q+.05*math.sin(T*23)*q]);s.l.insert(1,(p,(26,24.4,20.5),.02,2));s.cone=(nor3(al-p),17,8);s.ator('vizinho',(-5.05,1.70,17.87),T,1.,quem='antonio',yaw=.0,para=.8,fill=(.01,.02,.025));s.foco=2600;s.p=dict(cromo=.5*pul(t,.36,7));return s
# ---------------- a cozinha, anos atrás
def coz(cm,T,lz=1.,ang=None,on=1.):
    s=S_(cm,'coz',0.,agua=False);D,p=lampada(2.2*math.sin(T*1.5) if ang is None else ang,1.5*math.sin(T*1.1+1),on);r=.5+.5*math.sin(T*17)*math.sin(T*11.3);s.d=D;s.l=[(p,tuple(3.3*lz*on*q for q in(1.,.60,.27)),.06,0),((-.95,1.75,3.6),(.12,.18,.34),.3,0),((.32,1.05,3.35),(.10+.05*r,.055+.02*r,.02),.05,0)];s.ag['amb']=(.030*on+.004,.021*on+.006,.014*on+.012);s.fill=(.10*on+.004,.075*on+.007,.055*on+.013);s.p=dict(foto=.55);return s
def raio(T,T0): x=T-T0;return max(0,math.exp(-abs(x)*22),.7*math.exp(-abs(x-.13)*18)) if x>-.1 else 0.
def vapor(o,T):
    """fumaça da panela"""
    def f(O,T_,t):
        X,Y,Z=o
        A=np.zeros((480,270),np.float32)
        for i in range(16): u=((T*.42+i/16)%1);x=X/4+(10+34*u)*math.sin(T*.9+i*1.7+u*4)*.35;y=Y/4-u*95;r=6+22*u;cv2.circle(A,(int(x*16),int(y*16)),int(r*16),.045*math.sin(u*math.pi),-1,cv2.LINE_8,4) if False else None;yy,xx=np.ogrid[0:480,0:270];A+=.055*math.sin(u*math.pi)*np.exp(-((xx-x)**2+(yy-y)**2)/(r*r))
        A=cv2.resize(A,(W,H))[...,None];return O+A*np.float32([.55,.75,1.])
    return f
def c1(t,d,T):   # a avó no fogão, olhando para a porta
    u=t/d;s=coz(P3(t,d,(1100,-1450,250,14,2,2,760),(700,-1420,850,10,1,-2,900)),T);s.d+=porta(0);s.ator('avo',(-.10,0,3.0),T,.96,sorri=.15,ox=.35,oy=.1,yaw=.12,alvo=(-250+16*math.sin(T*2.6),-900+10*math.cos(T*2.6)),pose='solta',so=True);s.foco=2500;s.dof=.25;s.p['antes']=vapor(s.cm.p(mm((.32,1.18,3.6))),T);return s
def c2(t,d,T):   # a lâmpada que não apaga
    u=t/d;s=coz(P3(t,d,(500,-1560,350,10,-4,-3,860),(150,-1500,620,2,-2,3,1050)),T,1.1);s.d+=porta(0);s.ator('avo',(-.62,0,2.95),T,.96,sorri=.05,ox=.5*math.sin(T*.8),yaw=.10*math.sin(T*.8),alvo=(-170,-860),pose='solta',so=True);s.foco=1100+900*sm(.3,.8,u);s.dof=.6;return s
def c3(t,d,T):   # a porta fechada; ela espera
    u=t/d;s=coz(P3(t,d,(-500,-1300,3550,184,3,2,760),(-250,-1350,3000,181,2,-1,860)),T);s.d+=porta(0);s.foco=3000;s.dof=.2;s.ator('avo',(-1.05,0,.6),T,.96,sorri=.0,ox=.7,yaw=.35,alvo=(-190,-840),pose='solta',so=True);return s
def c4(t,d,T):   # ele chega molhado
    u=t/d;ab=72*sm(.0,.32,u);r=raio(T,ENTRA+.42);s=coz(P3(t,d,(200,-1350,2000,178,2,-3,760),(80,-1420,1250,180,1,2,860)),T);s.d+=porta(ab);s.l.append(((0,1.9,-2.6),(.25+9*r,.34+11*r,.6+15*r),.15,0));s.ator('molhado',(-.02,.01,-1.45+.45*sm(.35,1.,u)),T,1.,k=sm(.35,.95,u),sorri=.25+.2*u,ox=.1,so=True);s.foco=2700;s.p['flash']=.10*r;return s
def c5(t,d,T):   # Entra, meu filho
    u=t/d;s=coz(P3(t,d,(250,-1440,300,8,0,2,860),(-20,-1490,850,2,-1,-2,1000)),T,1.1);s.ator('avo',(-.02,0,2.25-.05*u),T,.96,boca=boca(T,'v0'),sorri=.45+.25*u,ox=.05,oy=.05,yaw=.04*math.sin(T*2),ab=.85 if (T%2.9)>.11 else .03,so=True);s.foco=1700;s.dof=.45;return s
def c6(t,d,T):   # a mão no interruptor: clique
    k=T-CLI1;on=1. if k<0 else 0.;x=.16*(1-sm(-.42,-.08,k));s=coz(P3(t,d,(500,-1360,-950,196,0,3,900),(620,-1370,-1050,193,0,-1,1020)),T,on=on);s.l.append(((.4,1.6,-.6),(.35*on,.21*on,.09*on),.1,0));s.d+=porta(0);s.ator('bracomorto',(.86-x-.0,1.37+.25*x-.012*pul(k,0,9),-1.56),T,1.,viva=True,so=True,flip=False,yaw=180);s.foco=600;s.dof=.3;s.p['fade']=0. if k<0 else .55;return s
# ---------------- a rua, agora com todo mundo
def gente(s,T,alvo,so_=None):
    """moradores nas janelas; as cabeças seguem o alvo"""
    for i,(c,n) in enumerate(JANS):
        if so_ is not None and i not in so_: continue
        q=('moco','celia','tio','menina','antonio')[i%5];p=c-n*.42;R=s.cm.R;ex=np.array([R[0,0],0,R[0,2]]);dx=float((np.array(alvo)-p)@ex);y=float(np.clip(dx*.28,-.75,.75));s.ator('vizinho',(p[0],1.70 if q!='menina' else 1.62,p[2]),T+i,1.,quem=q,yaw=y,ox=float(np.sign(y)*min(.7,abs(y)*1.3)),para=.5,mao_=i%2==0,fill=(.02,.045,.045))
    return s
def d1(t,d,T):   # corte seco: seu Antônio na janela
    u=t/d;z=12.9+2.6*u;s=S_(P3(t,d,(-300,-1500,14300,-90,-1,2,800),(100,-1560,14700,-92,0,-2,900)),'rua',.42);al=(2.6,1.6,z-.6);s.ator('nada',(2.35,1.50+.04*math.sin(T*1.6),z-1.2),T,.92,rol=3*math.sin(T),medo=.6,lan=dict(z=.45,f=26),bol=.4)
    c=JANS[13][0];s.ator('vizinho',(5.02,1.72,c[2]),T,1.,quem='antonio',yaw=float(np.clip(-(z-.9-c[2])*.4,-.75,.75)),ox=float(np.clip(-(z-.9-c[2])*.6,-.7,.7)),para=.6,fill=(.03,.06,.06));s.l.insert(2,((3.9,2.5,c[2]-.5),(.55,.75,.70),.1,0));s.foco=4300;s.fill=(.03,.06,.07);return s
def d2(t,d,T):   # dona Célia
    u=t/d;c=JANS[4][0];s=S_(P3(t,d,(-2700,-1560,c[2]*1000+500,96,1,-4,820),(-3150,-1600,c[2]*1000+100,91,0,2,980),trem=.06),'rua',.42);y=-.7+1.0*sm(.15,.75,u);s.ator('vizinho',(-5.0,1.68,c[2]),T,1.,quem='celia',yaw=y*.8,ox=y,para=.6,fill=(.02,.04,.04));p=np.array([-2.6,1.35,c[2]+.55]);s.l.insert(1,(p,(17,16,13.4),.02,2));s.cone=(nor3(np.array([-5.,1.55,c[2]+.12*math.sin(T*3)])-p),24,9);s.foco=2000;return s
def d3(t,d,T):   # ele olha em volta
    u=t/d;s=S_(P3(t,d,(250,-1600,9300,-5,1,-5,940),(80,-1640,9650,3,0,4,1080),trem=.08),'rua',.42);x=math.sin(T*3.4);s.ator('busto',(.05,1.64,11.),T,1.,medo=.9,ox=.8*x,yaw=.35*x,treme=.5,bol=.3);s.l.insert(1,((.6,1.15,10.4),(.62,.66,.62),.1,0));gente(s,T,(0,1.6,10.),(4,5,12,13));s.foco=1500;s.dof=.35;s.fill=(.035,.06,.07);return s
def d4(t,d,T):   # todas as janelas
    u=t/d;s=S_(P3(t,d,(-2600,-2300,4400,-36,4,4,640),(-2400,-1900,6600,-42,1,-3,720)),'rua',.55);s.ator('costas',(-.7+.3*u,1.85,8.0+1.7*u),T,1.,rol=5*math.sin(T),lan=dict(z=1.2,f=26,y=-.05),bol=.2);gente(s,T,(-.6,1.6,8.5+1.7*u),(10,11,12,13,14,15));s.l.append(((2.2,3.2,9.),(3.0,4.6,4.4),.3,0));s.foco=5200;s.fill=(.03,.06,.07);return s
# ---------------- a cozinha afundada
def cof(cm,T,on=1.,forca=1.):
    s=S_(cm,'cof',0.,fog=.05,ne=(.0016,.011,.016),ab=(.11,.06,.05));a=15*math.sin(T*1.25);D,p=lampada(a,6*math.sin(T*.9+1),on);s.d=D;s.l=[(p,tuple(4.2*on*forca*q for q in(1.,.62,.28)),.06,0)];s.ag['amb']=(.010*on+.002,.014*on+.006,.012*on+.009);s.fill=(.055*on+.004,.060*on+.010,.050*on+.014);s.p=dict(onde=p);return s
def familia(s,T,para=0.,vira=(0,0,0),t0=0.):
    for i,(x,q) in enumerate(((-.72,0),(.24,1),(.72,2))): s.ator('sentado',(x,.52,1.10),T if not para else t0,.96,i=q,para=para,vira=vira[i],so=(i==1))
    return s
def e1(t,d,T):   # a mesa posta
    u=t/d;s=cof(P3(t,d,(350,-1650,-1500,2,8,4,700),(150,-1560,-1150,1,7,-2,780)),T);familia(s,T);s.ator('costas',(.95-.12*u,1.30,-.10+.35*u),T,.92,rol=6+3*math.sin(T),lan=dict(z=1.2,f=7,y=-.1),bol=.4);s.foco=2700;return s
def e2(t,d,T):   # só uma cadeira vazia
    u=t/d;s=cof(P3(t,d,(-700,-1750,-900,-12,18,-4,800),(-300,-1480,-150,-3,17,2,960)),T,1.,1.1);familia(s,T);s.foco=1300;s.dof=.15;return s
def e3(t,d,T):   # o ar entrando no vermelho
    u=t/d;s=cof(P3(t,d,(0,-1330,-900,3,4,-4,900),(30,-1310,-800,0,3,3,1000),trem=.12),T);s.ator('manometro',(.03,1.30,-.10),T,.62,p=.19-.12*sm(.1,.9,u),fill=(.16,.17,.16));s.foco=750;s.dof=.6;return s
def e4(t,d,T):   # a porta fecha atrás dele
    q=T-PORTA;ab=78*(1-sm(-.30,0,q)**2);s=cof(P3(t,d,(-250,-1500,1000,184,2,3,760),(-100,-1540,700,181,1,-3,840),trem=.55*pul(q,0,5)),T);s.d+=porta(max(0,ab));j=sm(.02,.3,q);s.ator('busto',(.12,1.50,-.45),T,1.,medo=.5+.5*j,ox=.9*j-.2,yaw=.5*j,treme=.6*j,ab=1.);s.foco=1500;return s
def e5(t,d,T):   # Vó?
    u=t/d;s=cof(P3(t,d,(60,-1520,900,181,0,-3,900),(0,-1530,640,180,0,3,1150),trem=.05),T);s.d+=porta(0);b=.45*abs(math.sin(T*8)) if fala(T,'s0') else .06;s.ator('busto',(0,1.52,-.60),T,1.,medo=1.,ox=.15*math.sin(T*5),oy=.1,treme=.75,boca=b,bol=.7);s.foco=1400;s.dof=.4;return s
def f1(t,d,T):   # todo mundo para; as cabeças viram juntas
    q=T-VIRA;v=[sm(.02,.26,q-.05*i) for i in(1,0,2)];s=cof(P3(t,d,(100,-1540,-900,1,9,2,820),(0,-1500,-420,0,8,0,900)),VIRA if q>0 else T,.75+.25*(math.sin(T*31)>-.6));familia(s,VIRA+.0*q if q>0 else T,1.,v,VIRA);s.foco=1700;return s
def f2(t,d,T):   # a mão enrugada chega no interruptor
    k=T-CLI2;on=1. if k<0 else 0.;x=.24*(1-sm(-.95,-.10,k));s=cof(P3(t,d,(430,-1370,-880,197,0,-4,860),(640,-1370,-1080,192,0,2,1050)),T,on);s.l.append(((.4,1.6,-.6),(.42*on,.27*on,.13*on),.1,0));s.d+=porta(0);s.ator('bracomorto',(.86-x,1.37+.2*x-.012*pul(k,0,9),-1.56),T,1.,viva=False,so=True,yaw=180,fill=(.05*on,.06*on,.05*on));s.foco=600;s.dof=.3;s.p['fade']=sm(0,.05,k);return s
def g0(t,d,T):   # escuro, um segundo de silêncio
    s=cof(P3(t,d,(0,-1500,-300,0,0,0,900),(0,-1500,-300,0,0,0,900)),T,0.);s.p['fade']=1.;return s
def h1(t,d,T):   # a lanterna volta e ela está na cara dele
    u=min(1,t/.14);v=sm(.55,1.40,t);z=1.02-.34*u-.16*v;fl=1. if t<.5 or math.sin(t*61)>-.55 else .12;s=S_(P3(t,d,(0,-1500,-300,0,0,-5,860),(0,-1500,-300,0,0,5,960),trem=.95*(1-.4*v)),'cof',0.,fog=.04,ne=(.001,.008,.012),ab=(.10,.06,.05));p=np.array([.16,1.32,-.36]);s.l=[(p,(3.4*fl,3.3*fl,2.9*fl),.02,0),((0,2.2,1.6),(.25,.9,1.0),.2,0)];s.fill=(.10*fl,.12*fl,.12*fl)
    s.ator('morta',(.012*math.sin(t*49),1.52-.03*u,-.3+z),T*1.6,.78,b=min(1.,t*8)*(.86+.14*math.sin(t*43))+.0,alc=sm(.0,.35,t),gira=5+9*math.sin(t*23),rol=5*math.sin(t*31));s.foco=700;s.p=dict(cromo=.8*(1-.5*v),flash=.55*pul(t,0,18),fade=sm(d-.10,d-.01,t),semrastro=1);return s
# ---------------- a represa de cima
def z1(t,d,T):
    k=T-ACENDE;on=0. if k<0 else (1.-.7*pul(k,.0,9)*(math.sin(k*70)>0));jan(on);bo=FIM0+.75;s=S_(P3(t,d,(1500,-23500,20500,14,50,-4,900),(-1200,-21500,23500,5,54,2,1000)),'cima',.42,agua=2,ab=(.050,.030,.024),ne=(.0012,.008,.014),amb=(.003,.008,.012),fog=.022);s.l+=[((-3.4,1.7,32.0),(75*on,43*on,16*on),.3,0),((-3.4,1.7,36.1),(75*on,43*on,16*on),.3,0)];s.p=dict(onda=(-3.2,30.5,bo),est=1.);s.ex=1.15
    if k>0: s.glow=[((-3.6,16.,31.6),(1.,.62,.24),2.6,.30*on)]
    def bolha(O,T_,t_):
        u=T_-bo
        if -.9<u<0.: X,Y,Z=s.cm.p(mm((-3.2,16.05,30.5)));r=(3+17*sm(-.9,-.05,u))*s.cm.f/Z*3.0*1.;A=np.zeros((H,W),np.uint8);cv2.ellipse(A,(int(X*16),int(Y*16)),(int(r*16),int(r*13)),0,0,360,120,2,cv2.LINE_AA,4);cv2.ellipse(A,(int(X*16),int(Y*16)),(int(r*11),int(r*9)),0,190,280,235,3,cv2.LINE_AA,4);O=O+(cv2.GaussianBlur(A,(0,0),1.).astype(np.float32)/255)[...,None]*np.float32([1.,.95,.7])
        return O
    s.p['antes']=bolha;s.p['fade']=0.;return s
ENTRA=ww('n2','podia',-.12)
CENAS=[(0,a1),(ww('n0','essa'),a2),(v0('n1',-.10),b1),(ww('n1','quando'),b2),(ww('n1','todo'),b3),(ww('n1','minha'),b4),(SINO_,b5),(HOMEM,b6),(v0('n2',-.16),c1),(ww('n2','não'),c2),(ww('n2','enquanto'),c3),(ENTRA,c4),(v0('v0',-.22),c5),(CLI1-.62,c6),(CLI1+.42,d1),(ww('n3','a'),d2),(ww('n3','eu'),d3),(fv('n3')+.06,d4),(v0('n4',-.20),e1),(ww('n4','só'),e2),(fv('n4')+.02,e3),(PORTA-.38,e4),(v0('s0',-.28),e5),(fv('s0')+.16,f1),(v0('v1',.30),f2),(CLI2+.06,g0),(SUS,h1),(FIM0,z1)]
def cena(T): return max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6)
cena0=lambda T:CENAS[cena(T)][0]
def quadro(T,k=0,zera=False):
    i=cena(T);a,fn=CENAS[i];b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;t=T-a;s=fn(t,b-a,T);return monta(s,t,b-a,T,k,zera or t<1/FPS-1e-6)
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='t': print({n:round(v,2) for n,v in VOZ.items()});print([(round(a,2),f.__name__) for a,f in CENAS],'fim',round(FIM,2));print(len(JANS),[(i,j[0].round(1).tolist()) for i,j in enumerate(JANS)])
    elif sys.argv[1]=='c':
        r=[]
        for x in sys.argv[3:]:
            i=[f.__name__ for _,f in CENAS].index(x.split(':')[0]);u=float(x.split(':')[1]) if ':' in x else .55;b=CENAS[i+1][0] if i+1<len(CENAS) else FIM;T0=CENAS[i][0]+(b-CENAS[i][0])*u;n=5;t1=time.time()
            try:
                for j in range(n): I=quadro(T0+(j-n+1)/600.,j,zera=j==0)
                r.append(cv2.resize(I,(360,640),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-600:]);r.append(np.zeros((640,360,3),np.uint8))
        cv2.imwrite(B+K+f'{sys.argv[2]}.jpg',np.hstack(r))
    else:
        N=int(FIM*FPS);PD_=[]
        for j,(a,_) in enumerate(CENAS):
            i0=math.ceil(a*FPS-1e-6);i1=min(N,math.ceil((CENAS[j+1][0] if j+1<len(CENAS) else FIM)*FPS-1e-6));n=max(1,round((i1-i0)/75));PD_+=[(i0+(i1-i0)*q//n,i0+(i1-i0)*(q+1)//n) for q in range(n)]
        for a,b in PD_:
            fs=[i for i in range(a,b) if not os.path.exists(B+K+f'f/{i:05d}.jpg')]
            if not fs: continue
            try: os.close(os.open(B+K+f'f/{a:05d}.trava',os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            ult=-9
            for i in fs:
                o=B+K+f'f/{i:05d}.jpg'
                try:
                    if ult!=i-1:
                        for j in range(5,0,-1):
                            if i>=j and (i-j)/FPS>=cena0(i/FPS)-1e-6: quadro((i-j)/FPS,i-j,zera=j==5)
                    cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,94]);os.rename(o[:-4]+'.tmp.jpg',o);ult=i
                except Exception: print(i,traceback.format_exc()[-400:],flush=True)
