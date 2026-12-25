"""filme.py — "Não se mexe" (Krampus), 2.5D de terror. ini passo de ate | v nome t…"""
from seres import *
import seres,json,os
from seres import _r,_t
from motor import _pc
FPS=30;FIM=98.
VOZ=dict(n0_1=.8,n1_0=8.7,n2_0=11.3,n3_0=20.3,s0_0=25.0,n4_0=27.8,n5_1=33.5,s1_0=40.2,n6_0=44.0,n7_1=48.2,n8_1=51.5,s2_0=60.6,n9_0=66.3,k0_0=70.4,g0_0=76.0,n10_0=79.7,n11_0=86.4,n12_1=91.0,s3_1=93.6)
W_={}
for i in range(4): W_.update(json.load(open(B+f'k25/w{i}.json')))
palco.PV.clear();palco.PV.update({k:[(w if any(x.isalpha() for x in w) else 'a',a,b) for w,a,b in v] for k,v in W_.items() if k in VOZ});palco.VOZ.clear();palco.VOZ.update(VOZ)
def BL(T,q): return sum(palco.boca(n,T) for n in VOZ if n[0] in q)
SINO=[.25,22.15,24.55,40.0,96.45];pul=lambda t,a,v=5.: 0. if t<a else math.exp(-(t-a)*v)
pis=lambda t,*q:.92*(1-max([max(0,1-abs(t-x)/.08) for x in q]+[0]))
fg=lambda t,s=0:.82+.13*math.sin(t*11+s)+.09*math.sin(t*17.3+s*2)+.06*math.sin(t*29+s)
QT,AZL,LR='#ffb060','#4a78ff','#ff6a24'
# ---------- cenários
def caixa(q,L=1500,A=2700,z0=-900,z1=3000,par='papel',ch='piso',te='teto',lam=True):
    n=z1-z0;q.plano(te,(-L,-A,z0),(1,0,0),(0,0,1),2*L,n,1.5);q.plano(ch,(-L,0,z0),(1,0,0),(0,0,1),2*L,n,1.1)
    for x in(-L,L):
        q.plano(par,(x,-A,z0),(0,0,1),(0,1,0),n,A,1.2);s=-1 if x>0 else 1
        if lam: q.plano('madeira',(x+s*14,-720,z0),(0,0,1),(0,1,0),n,720,.9);q.plano('madeira',(x+s*30,-740,z0),(0,0,1),(0,1,0),n,44,.4)
    q.plano(par,(-L,-A,z1),(1,0,0),(0,1,0),2*L,A,1.2)
    if lam: q.plano('madeira',(-L,-720,z1-14),(1,0,0),(0,1,0),2*L,720,.9)
def frente(q,z,fn,x=0,y=0): q.bb(x,y,z,1,fn)
def portaT(c,ab=0.,luz=None,olhos=0.):
    forma(c,pol([(-330,-1950),(330,-1950),(330,0),(-330,0)]),'#2e1c14',(),1,4,4,'osso',.04,.8,True)
    forma(c,pol([(-270,-1890),(270-430*ab,-1890+60*ab),(270-430*ab,0),(-270,0)]),'#5a3826',(),1,4,3,'pelo',.05,.7)
    if ab<.5: [forma(c,pol([(x,y),(x+190,y),(x+190,y+h),(x,y+h)]),'#4c2e20',(),1,3,3,'pelo',.12,.7) for x in(-220,30) for y,h in((-1780,640),(-1020,300),(-600,480))];forma(c,oval(215,-900,30,30),'#b08a3c',(),1,3,0,'osso',.4)
    if ab>0: forma(c,pol([(270-430*ab,-1890),(270,-1890),(270,0),(270-430*ab,0)]),'#020204',(),None,1,0,None,.01);luz and emite(c,lambda c:(_r(c,60,-900,1500,luz,.35),c.drawPath(pol([(270-430*ab,-1890),(270,-1890),(270,0),(270-430*ab,0)]),_t(luz,a=.55))))
    if olhos>0: emite(c,lambda c:[(_r(c,s*48+90,-1560,150,'#ff5a1a',.7*olhos),c.drawPath(oval(s*48+90,-1560,11,13),_t('#ffe0a0',a=olhos))) for s in(-1,1)])
def quadroT(c,s=0):
    forma(c,pol([(-210,-270),(210,-270),(210,270),(-210,270)]),'#7a5a2a',(),1,4,4,'osso',.10,.9);forma(c,pol([(-160,-220),(160,-220),(160,220),(-160,220)]),'#14100f',(),1,2,0,None,.03);c.save();c.translate(0,-10);c.scale(.40,.40);c.clipRect(skia.Rect.MakeLTRB(-390,-520,390,560))
    [forma(c,oval(0,-60,120,160),'#8a7a6a',(),None,1,0,'pele',.3),forma(c,cur([(-300,560),(-220,200),(0,130),(220,200),(300,560)]),'#3a2a28',(),None,1,0,'pano',.3),[c.drawPath(oval(x,-90,22,14),tin('#050303')) for x in(-46,46)]];c.restore()
def janelaT(c,t,neve_=True):
    if not M.aux: _r(c,0,0,900,'#5a8aff',.16)
    forma(c,pol([(-300,-420),(300,-420),(300,420),(-300,420)]),'#31466e',(),None,1,0,None,.01,.5,True)
    if not M.aux: emite(c,lambda c:(c.save(),c.clipRect(skia.Rect.MakeLTRB(-290,-410,290,410)),_r(c,120,-210,165,'#cfe0ff',.55),[c.drawPath(oval((i*97+t*30*(1+i%3))%600-300,(i*53+t*150*(1+(i%4)*.3))%840-420,3+i%3,3+i%3),_t('#e8f0ff',a=.8)) for i in range(40)],c.restore()))
    for a in((-330,-450,660,50),(-330,400,660,60),(-330,-450,46,900),(284,-450,46,900),(-16,-420,32,840),(-300,-30,600,28)): forma(c,pol([(a[0],a[1]),(a[0]+a[2],a[1]),(a[0]+a[2],a[1]+a[3]),(a[0],a[1]+a[3])]),'#3c2a20',(),1,3,2,'pelo',.2,.6)
    for s in(-1,1): forma(c,cur([(s*250,-520),(s*430,-520),(s*460,560),(s*400,600),(s*300,560),(s*330,0)]),'#4a1420',[(pol([(s*(300+i*46),-520),(s*(318+i*46),-520),(s*(330+i*40),600),(s*(312+i*40),600)]),'#14050a') for i in range(3)],1,3,0,'pano',.12,1.)
def arvoreT(c,t,luz=1.):
    r=random.Random(4);membro(c,[(0,0),(0,-300)],[90,70],'#2c1c14','#100a08','pelo')
    for i in range(7):
        y=-190-i*235;w=560-i*72;forma(c,cur([(0,y-420),(w*.45,y-160),(w,y+20),(w*.5,y+50),(0,y+30),(-w*.5,y+50),(-w,y+20),(-w*.45,y-160)]),'#15301f',[(cur([(40,y-400),(w,y-40),(w,y+90),(60,y+90)]),'#061009')],1,3,0,'pelo',.26,1.);R,D=franja(f'arv{i}',cur([(-w,y+16),(0,y+30),(w,y+16)],False),260,80,90,55,50,i);pelos(c,R,D,'#1d4a2c',5,t);pelos(c,R[::3]-[0,40],D[::3],'#3c7a4c',3,t)
        for j in range(5): X=-w*.8+j*w*.4;Y=y+6+18*math.sin(j*2);co=('#ff3030','#ffb030','#30c060','#3080ff')[(i+j)%4];forma(c,oval(X,Y,24,24),mistura(co,'#100808',.35),(),1,2,0,None,.42);luz>.02 and emite(c,lambda c,X=X,Y=Y,co=co,p=luz*(.5+.5*math.sin(t*3+i+j*2)):(_r(c,X,Y,130,co,.7*p),c.drawPath(oval(X,Y,10,10),_t(mistura(co,'#ffffff',.6),a=p))))
def caixote(c,cor,s=1.,fita='#a88a3a'): forma(c,pol([(-150*s,-250*s),(150*s,-250*s),(150*s,0),(-150*s,0)]),cor,[(pol([(40*s,-260*s),(160*s,-260*s),(160*s,10),(70*s,10)]),mistura(cor,'#060408',.7))],1,4,4,'pano',.10,.8);forma(c,pol([(-26*s,-250*s),(26*s,-250*s),(26*s,0),(-26*s,0)]),fita,(),1,2,0,'pano',.3);[forma(c,cur([(0,-250*s),(q*40*s,-330*s),(q*100*s,-320*s),(q*70*s,-262*s)]),fita,(),1,3,0,'pano',.35) for q in(-1,1)]
def movel(q,t,luz=0.,arv=True):
    if arv: q.bb(-950,0,2300,1.05,arvoreT,t=t,luz=luz)
    q.bb(560,-1500,2960,1.15,janelaT,t=t)
    for i,(x,z,co) in enumerate(((-700,1900,'#5a1a22'),(-1150,1750,'#1a3a4a'),(-420,2050,'#3a4a1c'))): q.bb(x,0,z,1.,caixote,cor=co)
    q.bb(-360,-1600,2970,.9,quadroT)
def sala(q,t,luz=0.): caixa(q);movel(q,t,luz)
def corredor(q,t,desl=0.,L=720,n=9,fim=7600,lamp=1.):
    caixa(q,L,2500,-600,fim)
    for i in range(n):
        z=(i*1150-desl)%(n*1150)-400
        if z>fim-100: continue
        for s in(-1,1): q.plano('madeira',(s*(L-26),-1950,z),(0,0,1),(0,1,0),560,1950,.6);q.plano(None,(s*(L-34),-1890,z+50),(0,0,1),(0,1,0),460,1890,1,'#24140e');q.plano('caixa',(s*(L-40),-1890,z+50),(0,0,1),(0,1,0),460,1890,.7)
        if i%2==0 and lamp>0: q.lz((0,-2250,z+500),QT,1.5*lamp*fg(t,i)*(1 if (math.sin(t*23+i*5)>-.8) else .15),1900)
def ceuT(q,t):
    if M.aux: return
    c=q.c;g=skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,H)],[C('#0a1230'),C('#22386e'),C('#5a78a8')],[0,.55,1]));c.drawPaint(g)
def lua(q,x,y,z,r):
    X,Y,Z=q.cam.p((x,y,z));R=r*q.cam.f/Z;q.fx.insert(0,lambda c:(_r(c,X,Y,R*4,'#7aa0ff',.42),)) if False else None
    if not M.aux: c=q.c;_r(c,X,Y,R*5,'#8ab0ff',.5);c.drawPath(oval(X,Y,R,R),_t('#ffffff'))
def casaT(c,t,luz=1.,cor='#4a3a38',s=0):
    forma(c,pol([(-700,-1500),(700,-1500),(700,0),(-700,0)]),cor,[(pol([(200,-1520),(720,-1520),(720,10),(330,10)]),'#120c14')],1,4,2,'pelo',.05,.7,True);forma(c,pol([(-860,-1440),(0,-2380),(860,-1440)]),'#c4cfe0',[(pol([(40,-2400),(880,-1430),(160,-1430)]),'#5a6a90')],1,4,14,'pele',.10,.5);[(forma(c,pol([(x-120,-1080),(x+120,-1080),(x+120,-700),(x-120,-700)]),'#c8883a' if luz>0 and (i+s)%2==0 else '#0c1020',(),1,4,2,None,.05),luz>0 and (i+s)%2==0 and emite(c,lambda c,x=x:(_r(c,x,-890,420,'#ff9a3a',.5*luz),c.drawRect(skia.Rect.MakeXYWH(x-112,-1072,224,364),_t('#ffb85a',a=.55*luz)),c.drawRect(skia.Rect.MakeXYWH(x-6,-1072,12,364),_t('#1a0c08')),c.drawRect(skia.Rect.MakeXYWH(x-112,-900,224,10),_t('#1a0c08'))))) for i,x in enumerate((-380,380))];forma(c,pol([(-120,-640),(120,-640),(120,0),(-120,0)]),'#3a2018',(),1,3,3,'pelo',.1)
def neve3(q,t,n=170,v=1.,s=0,cor='#eaf2ff',Z=3200):
    def f(c):
        r=np.random.default_rng(s);P=r.random((n,3));o=q.cam.o
        for a,b,z in P: x=o[0]+((a+.05*math.sin(t*1.3+b*9)+t*.03*v)%1-.5)*3000;y=o[1]+((b+t*(.10+.05*a)*v)%1-.5)*3600;zz=o[2]+q.cam.R[2,2]*(120+z*Z);X,Y,Zc=q.cam.p((x,y,zz));k=q.cam.f/Zc;g=5.*k;c.drawPath(oval(X,Y,g,g*1.1),_t(cor,a=min(.85,.25+.5*z) if Zc>420 else .30,blur=0 if Zc>420 else g*.4))
    q.fx.append(f)
def po(q,t,n=60,cor='#ffd8a0',a=.45):
    def f(c):
        r=np.random.default_rng(3);P=r.random((n,3));o=q.cam.o
        for u,b,z in P: x=o[0]+((u+.02*math.sin(t+b*9))%1-.5)*2200;y=o[1]+((b+t*.012)%1-.5)*2400;X,Y,Z=q.cam.p((x,y,o[2]+150+z*1800));k=q.cam.f/Z;_r(c,X,Y,7*k,cor,a*(.4+.6*math.sin(t*2+u*40)**2))
    q.fx.append(f)
def nevoaT(q,t,y=1500,cor='#3a5a9a',a=.22,n=12,R=420):
    def f(c):
        r=random.Random(5)
        for i in range(n): _r(c,(r.random()*1500+t*46*(1+r.random()))%1700-300,y+r.uniform(-160,260),R*r.uniform(.6,1.2),cor,a*(.6+.4*math.sin(t+i)),skia.BlendMode.kScreen)
    q.fx.append(f)
def lanterna(q,alvo,i=5.,cone=.955,cor='#fff0d0'):
    o=q.cam.o;R=q.cam.R;p=o+R.T@np.array([90,170,20.]);q.lz(p,cor,i,5200,True,alvo,cone);X,Y,Z=q.cam.p(alvo);q.fx.append(lambda c:(_r(c,X,Y,520,cor,.10),c.drawPath(pol([(760,2050),(980,2050),(X+260,Y),(X-260,Y)]),_t(cor,a=.045,blur=40,mode=KP))))
def sinoT(c,t,ang,brilho=1.):
    c.rotate(ang);forma(c,pol(tubo(cat([(0,-1200),(0,0)],5),[16,16])),'#3a2a1c',(),1,2,0,'pelo',.4);p=cur([(-52,24),(0,0),(52,24),(104,96),(126,220),(150,330),(214,410),(206,440),(0,462),(-206,440),(-214,410),(-150,330),(-126,220),(-104,96)]);forma(c,oval(18*math.sin(t*5),462,48,52),'#6a4a22',(),1,3,0,'osso',.4);forma(c,p,'#a8782e',[(cur([(40,0),(240,20),(240,480),(90,470),(60,220)]),'#3a2010'),(cur([(-130,90),(-80,60),(-110,330),(-190,410)]),'#e8c070')],1,4,0,'osso',.30,1.)
    for y,w in((250,126),(300,140),(384,186)): forma(c,pol(tubo(cat([(-w,y),(0,y+26),(w,y)],15),[12,12])),'#c49a48',(),None,1,3,'osso',.5,.8)
    traco(c,[(30,40),(64,120),(40,170),(90,230)],'#1c0e06',9,True);traco(c,[(64,120),(110,150)],'#1c0e06',7,True);[traco(c,[(x,330),(x+4,330+l)],'#4a0a10',15) for x,l in((-90,70),(-40,110),(20,60),(70,96))];emite(c,lambda c:_r(c,-60,120,170,'#ffe0a0',.35*brilho))
def pegadaT(c,g=0.,a=1.):
    c.rotate(g)
    for s in(-1,1): forma(c,cur([(s*8,-110),(s*56,-92),(s*84,-10),(s*70,80),(s*22,98),(s*8,24)]),'#12060a',(),1,3,0,'pele',.3);
    r=random.Random(3);[c.drawPath(oval(r.uniform(-130,130),r.uniform(-140,140),r.uniform(3,13),r.uniform(3,10)),tin('#2a0a0e',a=.9)) for _ in range(16)]
# ---------- cenas: cada uma devolve (quadro, mundo, pós)
def a1(t,d,T):
    u=T-.25;an=0 if u<0 else 26*math.exp(-u*.5)*math.sin(u*4.2);cm=cam(t,(0,-1450,-300,0,2,6,1500),(60,-1500,150,3,0,-4,1300),d,trem=.5*pul(T,.25,4));cm.foco=900;q=Q(cm);q.amb=(.03,.04,.08);q.lz((-420,-1300,200),QT,2.2*fg(t),1700,True);q.lz((500,-1800,1100),AZL,2.2,1800)
    def m(q): caixa(q);q.bb(0,-1720,700,1.,sinoT,t=t,ang=an)
    po(q,t);nevoaT(q,t,1650,a=.12);return q,m,dict(cromo=.5*pul(T,.25,3),flash=.25*pul(T,.25,9)*(T>=.25))
def a2(t,d,T):
    q=Q(cam(t,(-700,-1650,-820,-16,3,-5),(140,-1330,120,4,1,2),d,vai=.55));q.lz((-1150,-1000,700),QT,2.7*fg(t),3000,True);q.lz((560,-1900,2500),AZL,2.6,2600)
    def m(q): sala(q,t,.5);q.bb(60,-1500,1300,1,valdir,t=t,medo=.7,pernas=-1,yaw=.25*math.sin(t*1.3),ox=.6*math.sin(t*3),resp=math.sin(t*6),maos=((-200,340,14),(210,350,-12)),tipo=('punho','punho'))
    po(q,t);return q,m,{}
def rostoV(t,d,T,a,b,lz=None,z=900,esq=None,trem=0.,fundo=None,**k):
    """plano fechado do Valdir com câmera viva"""
    cm=cam(t,a,b,d,trem=trem);cm.foco=z-cm.o[2];q=Q(cm);(lz or (lambda q:(q.lz((-520,-1320,420),QT,1.35*fg(t),1700,True),q.lz((560,-1800,800),AZL,1.3,1700))))(q);A=dict(medo=1.,resp=math.sin(t*6),yaw=.12*noi(t*1.4,2),pit=.05*noi(t*1.2,5),gira=3*noi(t*1.1,4),ab=pis(t,.55,2.1),ox=.5*noi(t*2.3,7),oy=.2*noi(t*2,3));A.update(k)
    def m(q): (fundo or (lambda q:sala(q,t)))(q);q.bb(0,-1500,z,1,valdir,t=t,**A);esq and esq(q)
    po(q,t,40);return q,m,{}
def a3(t,d,T): return rostoV(t,d,T,(-60,-1500,300,-4,0,-3),(20,-1510,500,2,0,3),ox=-.8+1.6*sm(.35,.5,t),ab=pis(t,.42))
def a4(t,d,T):
    q=Q(cam(t,(-330,-700,-500,-6,-20,-9),(-260,-820,-120,-2,-19,-4),d));u=sm(.2,1.5,t);q.cam.foco=1000;q.amb=(.03,.04,.08);q.lz((-900,-700,200),LR,2.2*fg(t),2600,True);q.lz((500,-2100,2300),AZL,3.4,2400)
    def m(q): sala(q,t);q.bb(-560,-1000-1080*u,1750,1.2,krampus,t=t,olho=u,yaw=-.2,gira=-14+20*u,boca=.1+.2*u,maos=((-520,260-300*u,-20,1.,1.),(520,240-330*u,20,1.,1.)));q.bb(140,-1500,1000,1,valdir,t=t,medo=1.,pernas=-1,ox=-.9*sm(.9,1.1,t),yaw=-.25*sm(.9,1.2,t),ab=pis(t,.5),resp=math.sin(t*7))
    nevoaT(q,t,1750,a=.18);return q,m,{}
def rostoK(t,d,T,a,b,lz=None,z=900,trem=0.,x=0,y=-1500,fundo=None,rot=0.,extra=None,**k):
    cm=cam(t,a,b,d,trem=trem);cm.foco=z-cm.o[2];q=Q(cm);q.amb=(.02,.03,.06);(lz or (lambda q:(q.lz((-480,-900,330),LR,1.7*fg(t),1800,True),q.lz((620,-2100,1000),AZL,2.1,1900))))(q);A=dict(yaw=.16*noi(t*1.1,1)+.12*(noi(t*7,4)>.75),pit=.05*noi(t,3),gira=6*noi(t*.9,2)+7*(noi(t*6,8)>.7),resp=math.sin(t*3));A.update(k)
    def m(q): (fundo or (lambda q:sala(q,t)))(q);q.bb(x,y,z,1,krampus,rot=rot,t=t,**A);extra and extra(q)
    po(q,t,30,'#ff9a5a');return q,m,{}
def a5(t,d,T): return rostoK(t,d,T,(0,-1540,330,0,0,-6),(20,-1520,540,0,0,5),olho=sm(.12,.25,t)*(1-(abs(t-.45)<.05)),boca=.08+.3*sm(.5,.9,t))
def salto(t,d,z0,z1,y=-800,fundo=None,**k):
    u=(t/d)**1.7;cm=cam(t,(0,-950,-900,0,0,-5),(0,-900,-860,0,0,6),d,trem=.5+.8*u);cm.dof=.4;q=Q(cm);q.amb=(.02,.03,.06);q.lz((-500,-1500,-500),LR,2.8,3000,True);q.lz((300,-2200,1500),AZL,2.4,2800);z=z0+(z1-z0)*u;q.lz((-250,-1500,z-650),LR,1.5,1900)
    def m(q): (fundo or (lambda q:sala(q,t)))(q);q.bb(60*math.sin(t*9),y+90*math.sin(t*22),z,1,krampus4,t=t,f=t*3.1,boca=.35+.65*u,**k)
    return q,m,dict(cromo=.9*u,chic=.10*u)
def a6(t,d,T): q,m,p=salto(t,d-.12,2300,-690);p['fade']=float(t>d-.13);return q,m,p
def fora(q,t,luz=1.):
    ceuT(q,t);lua(q,900,-6200,8600,560);q.plano('neve',(-6000,0,-800),(1,0,0),(0,0,1),12000,9500,1.4)
    for i,(x,z,s) in enumerate(((-2600,5200,1.),(2500,5600,1.1),(-900,7000,1.),(1100,7300,.9))): q.bb(x,0,z,s,casaT,t=t,luz=.7*luz,s=i,cor=('#4a3a38','#2e3a48','#4a4636','#3a2e40')[i])
def b0(t,d,T):
    q=Q(cam(t,(-900,-3300,-900,-9,14,-4),(-200,-900,900,-2,2,2),d,vai=.6,vel=2.));q.amb=(.12,.16,.30);q.neb=('#1a2a52',9000.);q.lz((900,-4200,4200),'#8ab0ff',1.3,8000);q.lz((-380,-900,2500),QT,2.4*fg(t),1700)
    def m(q): fora(q,t,.5);q.bb(0,0,3300,1.,casaT,t=t,luz=fg(t),cor='#4a2e2a');q.bb(-1500,0,2600,1.5,galho,t=t);q.bb(1500,0,2300,1.7,galho,t=t+3,s=5)
    neve3(q,t,240,1.6);nevoaT(q,t,1600,'#8ab0e8',.16);return q,m,{}
def galho(c,t,s=1):
    r=random.Random(s)
    def rm(p,a,l,w,n):
        a2=a+2.2*math.sin(t*1.1+n)*(6-n)*.3;e=(p[0]+math.cos(math.radians(a2))*l,p[1]+math.sin(math.radians(a2))*l);forma(c,pol(tubo(cat([p,((p[0]+e[0])/2+r.uniform(-12,12),(p[1]+e[1])/2),e],5),[w,w*.66])),'#1a1418',(),None,1,3,'pelo',.3)
        if n>0: [rm(e,a+q+r.uniform(-12,12),l*.72,w*.62,n-1) for q in(-30,26)]
    rm((0,0),-90,560,110,5)
def b0b(t,d,T): return rostoV(t,d,T,(260,-1560,120,14,3,4),(120,-1500,380,7,0,-2),lambda q:(q.lz((-420,-900,500),LR,1.5*fg(t),1700,True),q.lz((520,-1900,1300),AZL,1.8,1700)),yaw=-.5+.3*sm(.3,1.2,t),pit=.22-.1*sm(.5,1.3,t),medo=.35,ox=-.6,oy=.5,ab=.6*pis(t,.8),suor=0.)
def crianca(c,t,i=0,carta=True):
    A,S,E,Z=(('#7a4a38','#4a2a2a','#26141a','#a06a50'),('#a8714f','#6a3e34','#331b20','#cc9670'),('#5c3a30','#38211f','#1c1014','#805444'),('#c08a6a','#7a4c40','#3a2024','#deb090'))[i%4];cb=('#1a1216','#3a2218','#120d12','#6a4626')[i%4];ro=('#2e6a44','#2e4e9a','#a8701c','#7a2a5a')[i%4];yaw=.3*math.sin(t*1.4+i);pit=-.10+.06*math.sin(t*2.2+i);h=lambda P,d=30:vira(P,yaw,pit,d);ab=pis(t+.3*i,.8,1.6)
    if i%2==0: forma(c,cur([(0,-214),(150,-160),(190,-20),(186,120),(130,190),(-130,190),(-186,120),(-190,-20),(-150,-160)]),mistura(cb,'#000000',.3),(),1,4,0,'pelo',.2,1.);R,D=franja(f'cl{i}',cur([(-150,120),(-176,-60),(0,-190),(176,-60),(150,120)],False),700,70,90,12,10,i);pelos(c,R,D,mistura(cb,'#000000',.3),6,t,.05)
    forma(c,cur([(-90,190),(-190,240),(-236,380),(-250,900),(250,900),(236,380),(190,240),(90,190)]),ro,[(cur([(60,200),(260,260),(260,900),(110,900),(150,500)]),mistura(ro,'#0a0610',.7))],1,4,0,'pano',.24,1.);forma(c,cur([(-56,120),(56,120),(64,240),(0,266),(-64,240)]),S,(),1,3,0,'pele',.3);k=cat([(-130,236),(0,280),(130,236)],13);forma(c,pol(tubo(k,[60,70,60])),('#a82a2a','#c8a030','#2a5a9a','#d0d0d0')[i%4],(),1,3,6,'pano',.36,1.)
    c.save();c.translate(0,170);c.rotate(5*math.sin(t*2.6+i));c.translate(0,-170)
    for s in(-1,1): forma(c,oval(s*142-yaw*16,12,26,36),A,(),1,3,0,'pele',.36)
    forma(c,cur(h(lados([(0,-190),(92,-172),(142,-90),(146,20),(120,100),(66,158),(0,176)]),12)),A,[(cur(h([(60,-190),(190,-140),(190,150),(60,190),(110,60)],14)),S)],1,4,0,'pele',.30,.6)
    for s in(-1,1): macio(c,oval(*h([(s*84,72)],34)[0],44,32),mistura(A,'#c0503c',.45),.6,.3,.3)
    for s in(-1,1): x,y=h([(s*62,-2)],40)[0];olhoV(c,x,y,40,34,.95*ab,-.1*yaw,-.35,('#5a3418','#3a5a7a','#4a2a14','#4a6a3a')[i%4],A,mistura(S,A,.6),1.);traco(c,h([(s*24,-64),(s*60,-80),(s*100,-62)],46),mistura(cb,'#000000',.2),11)
    forma(c,cur(h([(0,26),(18,46),(20,62),(0,70),(-20,62),(-18,46)],54)),mistura(A,Z,.3),(),None,1,0,'pele',.45)
    m=cur(h([(-54,98),(0,108),(54,98),(34,132),(0,142),(-34,132)],46));forma(c,m,'#3a0a10',(),1,3,0,None,.3);c.save();c.clipPath(m,skia.ClipOp.kIntersect,True);forma(c,cur(h([(-46,96),(0,106),(46,96),(40,114),(0,120),(-40,114)],46)),'#e8e0d0',(),None,1,0,None,.3);c.restore();[traco(c,h([(s*50,90),(s*62,98)],44),S,6) for s in(-1,1)]
    R,D=franja(f'cf{i}',cur([(-140,-60),(-120,-150),(0,-196),(120,-150),(140,-60)],False),620,84,90,34,16,i+5);R=R+[yaw*8,0];D=D*np.where(R[:,1:]<-120,.8,1.);pelos(c,R,D,cb,6,t,.03);pelos(c,R[::3],D[::3],mistura(cb,'#c8a080',.35),2.4,t,.06)
    if i%2: g=cur([(-150,-70),(-140,-170),(0,-232),(140,-170),(150,-70),(0,-104)]);forma(c,g,('#a82a2a','#2a6a8a')[i//2],(),1,4,0,'pano',.26,1.1);fofo(c,f'cg{i}',[(-152,-74),(0,-108),(152,-74)],420,34,t,'#d8d2d0',i,1.);fofo(c,f'cp{i}',[(20,-250),(0,-232),(-20,-250)],200,36,t,'#d8d2d0',i+3,.7,90,170)
    c.restore()
    if carta:
        c.save();c.translate(0,470+10*math.sin(t*3+i));c.rotate(6*math.sin(t*2+i));forma(c,pol([(-130,-90),(130,-90),(130,90),(-130,90)]),'#d0c2a0',(),1,3,2,'papelao',.03,.4);traco(c,[(-128,-88),(0,16),(128,-88)],'#6a5a40',5,True);forma(c,oval(0,14,24,22),'#8a1a1e',(),1,2,0,'pele',.4);[palco._mao0(c,s*140,30,-s*70,'punho',palco.PK[i%2][:3],.55,t,None,s) for s in(-1,1)];c.restore()
def praca(q,t):
    fora(q,t);q.bb(300,0,3600,1.7,arvoreT,t=t)
    for i in range(12): x=-1900+i*350;y=-2300+260*math.sin(i*.9);q.bb(x,y,2500,1,lambda c,i=i:(forma(c,oval(0,0,30,38),('#ff5040','#ffc040','#40d070','#50a0ff')[i%4],(),1,2,0,None,.4),emite(c,lambda c:_r(c,0,0,190,('#ff5040','#ffc040','#40d070','#50a0ff')[i%4],.8*(.6+.4*math.sin(t*4+i))))))
LP=lambda q,t:(q.lz((0,-350,100),'#ffb070',.42,2600),q.lz((-900,-2300,500),'#ffc070',1.25,4600),q.lz((1100,-1700,600),'#ff7050',.6,3200),q.lz((900,-4200,4200),'#8ab0ff',1.1,8000))
def b1(t,d,T):
    q=Q(cam(t,(-1100,-1250,-800,-24,-1,-4),(700,-1350,-500,18,0,4),d,vai=.35));q.amb=(.16,.17,.28);q.neb=('#1a2a52',9000.);LP(q,t);a=math.sin(t*5)
    def m(q):
        praca(q,t);q.bb(0,-1560,1300,1,valdir,t=t,sorri=.9,pernas=-1,gira=6*math.sin(t*3),yaw=.3*math.sin(t*1.8),ab=pis(t,.9),resp=math.sin(t*4),maos=((-470,60-90*a,-16),(470,60+90*a,16)))
        for i,(x,z) in enumerate(((-620,1000),(620,980),(-330,820),(360,800))): q.bb(x,-820+22*abs(math.sin(t*6+i)),z,.62,crianca,t=t+i,i=i)
    neve3(q,t,110);return q,m,{}
def b2(t,d,T):
    cm=cam(t,(-420,-900,150,-8,-2,3),(420,-860,240,8,-2,-3),d,vai=.2);cm.foco=640;q=Q(cm);q.amb=(.15,.16,.26);q.neb=('#1a2a52',9000.);LP(q,t);q.lz((-300,-1300,250),'#ffc070',.45,1500)
    def m(q): praca(q,t);[q.bb(x,-860+18*abs(math.sin(t*5+i)),z,.72,crianca,t=t+i,i=i) for i,(x,z) in enumerate(((-560,900),(560,900),(-190,820),(200,820)))]
    neve3(q,t,80);return q,m,{}
def pilhaT(q,t,z=1100,n=14,s=0,x0=0):
    r=random.Random(s);co=('#6a1a22','#1a3a5a','#2a5a30','#7a5a1c','#4a1f5a')
    for i in range(n): l=2 if i<4 else 1 if i<9 else 0;k=i-(0 if i<4 else 4 if i<9 else 9);q.bb(x0+(k-2)*330+r.uniform(-30,30),-l*262,z+(2-l)*-120+r.uniform(-20,20),1.05,caixote,cor=co[i%5],fita=('#c8a040','#b8b8c0')[i%2])
def b3(t,d,T):
    cm=cam(t,(-500,-1100,-300,-14,8,-6),(260,-820,150,6,6,3),d);q=Q(cm);q.amb=(.05,.06,.11);X=-900+1900*sm(.1,1.3,t);lanterna(q,(X,-420,900),1.5,.90);q.lz((300,-1900,300),'#6a8ad0',1.1,2600);q.lz((-150,-1000,150),'#ffb070',1.2,1500);g=sm(.5,1.1,t)
    def m(q): caixa(q,par='tijolo',lam=False,z1=1700);pilhaT(q,t);k=(300-120*g,-900+260*g);q.bb(k[0],k[1],560,1.,lambda c:(membro(c,[(520,-420),(300,-200),(60,-40)],[190,160,130],'#7e1a20','#22060a','pano',1.),palco._mao0(c,0,0,-130,'aberta' if t<1.05 else 'punho',('#a07058','#5a3430','#1d0e14'),1.5,t,None,1)))
    po(q,t,80);return q,m,{}
def saco(c,t,cor='#4a3624'):
    b=8*math.sin(t*4);forma(c,cur([(-110,-820),(110,-820),(210,-620),(440,-300+b),(420,-40),(0,20),(-420,-40),(-440,-300-b),(-210,-620)]),cor,[(cur([(60,-800),(460,-400),(460,30),(120,30),(200,-400)]),'#120b08')],1,4,0,'pano',.26,1.2);[traco(c,[(x*.3,-760),(x,-420),(x*1.1,-120)],'#140c08',14) for x in(-300,-120,90,260)];forma(c,cur([(-150,-960),(0,-900),(150,-960),(110,-800),(0,-780),(-110,-800)]),cor,(),1,4,0,'pano',.3,1.2);forma(c,pol(tubo(cat([(-116,-816),(0,-796),(116,-816)],7),[34,34])),'#8a7040',(),1,3,3,'pelo',.4)
def b4(t,d,T):
    q=Q(cam(t,(700,-500,-700,20,-9,6),(240,-900,-200,8,-4,-3),d));q.amb=(.10,.13,.25);q.neb=('#16244a',8000.);q.lz((-900,-2300,500),QT,2.4,3600,True);q.lz((200,-1200,200),'#ffb070',.5,2600);q.lz((900,-4200,4200),'#8ab0ff',1.3,8000);x=-520+640*t/d;f=t*1.7
    def m(q): fora(q,t,.4);q.bb(x+620,0,1500,1.,saco,t=t);q.bb(x,-1500-12*abs(math.sin(2*math.pi*f)),1350,1,valdir,t=t,pernas=f,yaw=-.45+1.1*sm(.8,1.1,t),ox=-.6+1.2*sm(.75,.9,t),medo=.2,sorri=.7,gira=-6,ab=.8,maos=((-250,480,None),(420,520,None)),tipo=('punho','punho'),suor=0.)
    neve3(q,t,200,1.4);return q,m,{}
def b5(t,d,T): return rostoV(t,d,T,(120,-1420,260,6,-5,-5),(0,-1500,470,0,0,4),lambda q:(q.lz((-380,-900,480),'#ffb040',1.7*fg(t),1500,True),q.lz((560,-1900,900),AZL,1.4,1700)),fundo=lambda q:(caixa(q,par='tijolo',lam=False),pilhaT(q,t,1900)),medo=0.,sorri=1.,boca=.25+.2*math.sin(t*9)**2,ab=.62*pis(t,.9),ox=-.6+1.1*sm(.6,.8,t),pit=.1,gira=5*math.sin(t*2.4),suor=0.,maos=((-86,430+22*math.sin(t*11),34),(86,430-22*math.sin(t*11),-34)))
def relogio(c,t,T):
    forma(c,pol([(-330,-420),(330,-420),(330,1700),(-330,1700)]),'#3a2216',(),1,5,8,'pelo',.12,.9);forma(c,cur([(-330,-420),(0,-640),(330,-420)]),'#4a2c1c',(),1,5,0,'pelo',.2,.9);forma(c,oval(0,-60,270,270),'#8a6a30',(),1,4,0,'osso',.16);forma(c,oval(0,-60,230,230),'#7e7258',(),1,3,0,'pele',.12,.9)
    for i in range(12): a=i*math.pi/6;traco(c,[(math.sin(a)*176,-60-math.cos(a)*176),(math.sin(a)*212,-60-math.cos(a)*212)],'#1a1010',16 if i%3==0 else 9,True)
    m_=-6*(1-sm(.6,.72,t))+1.2*math.sin(t*50)*pul(t,.72,12)
    for a,l,w in((m_/12-.0,120,24),(m_,184,16)): r=math.radians(a);forma(c,pol([(-w/2,-60),(0,-60-l),(w/2,-60),(0,-30)]) if False else pol(tubo([(0,-40),(math.sin(r)*l*.6,-60-math.cos(r)*l*.6),(math.sin(r)*l,-60-math.cos(r)*l)],[w,w,2])),'#1a0e0e',(),1,2,0,None,.4)
    forma(c,oval(0,-60,18,18),'#8a6a30',(),1,2,0,None,.4);forma(c,pol([(-200,330),(200,330),(200,1500),(-200,1500)]),'#0c0708',(),1,3,6,None,.05);c.save();c.translate(0,300);c.rotate(11*math.sin(t*4.4));forma(c,pol(tubo([(0,0),(0,760)],[14,14])),'#a88238',(),1,2,0,None,.4);forma(c,oval(0,800,92,92),'#b88e3c',(),1,3,0,'osso',.4);c.restore()
def c1(t,d,T):
    cm=cam(t,(-300,-1100,-500,-10,-12,-7),(0,-1700,150,0,0,3),d,vai=.6);q=Q(cm);q.lz((-700,-1300,250),QT,2.4*fg(t),2300,True);q.lz((700,-2300,700),AZL,1.8,2300)
    def m(q): caixa(q,z1=1500);q.bb(0,-1660,1200,1,relogio,t=t,T=T)
    po(q,t);return q,m,{}
def abajur(c,t,on=1.):
    forma(c,pol(tubo([(0,0),(0,-1150)],[34,26])),'#6a4a24',(),1,3,3,'osso',.4);forma(c,oval(0,0,150,30),'#5a3c1e',(),1,3,0,'osso',.4);p=pol([(-130,-1560),(130,-1560),(230,-1140),(-230,-1140)]);forma(c,p,mistura('#4a3220','#d08a3c',on),(),1,4,8,'pano',.14,.8);on>.02 and emite(c,lambda c:(_r(c,0,-1330,620,'#ff9a3a',.36*on),c.drawPath(p,_t('#ffb050',a=.25*on,blur=10,mode=KP))))
def poltrona(c): forma(c,cur([(-480,300),(-470,-150),(-300,-420),(0,-470),(300,-420),(470,-150),(480,300),(440,900),(-440,900)]),'#2c2a1c',(),1,5,0,'pano',.2,1.);[forma(c,cur([(s*320,380),(s*560,340),(s*600,480),(s*580,900),(s*360,900)]),'#383420',(),1,5,0,'pano',.26,1.) for s in(-1,1)]
def c2(t,d,T):
    s=sm(.62,.72,t);cm=cam(t,(500,-1300,-500,14,3,4),(-120,-1200,80,-5,1,-3),d,trem=.5*pul(T,22.15,4));q=Q(cm);q.lz((-650,-1350,760),QT,1.35*fg(t),2400,True);q.lz((560,-1900,2400),AZL,2.2,2600)
    def m(q): sala(q,t,.7);q.bb(-650,0,1150,1.,abajur,t=t);q.bb(0,-1050,1180,1.,poltrona);q.bb(0,-1130+40*s-60*s,1050,1,valdir,t=t,medo=s,ab=.45+.5*s,yaw=-.3+.9*s,ox=.8*s,pit=.2-.2*s,gira=8-12*s,resp=math.sin(t*(2+5*s)),maos=((-300,560-160*s,None),(300,560-190*s,None)),tipo=('punho','aberta'),sorri=.4*(1-s),suor=s)
    po(q,t);return q,m,dict(cromo=.4*pul(T,22.15,4))
def c3(t,d,T):
    u=T-22.15;q=Q(cam(t,(-120,-1400,-500,-4,1,-6),(40,-1500,2500,2,-1,5),d,vai=.15));q.amb=(.03,.04,.08);q.lz((0,-1500,5400),LR,3.,2400)
    def m(q): corredor(q,t,0,lamp=.55);q.bb(0,-1950,5600,1.5,sinoT,t=t,ang=22*math.exp(-max(0,u)*.3)*math.sin(u*4.2),brilho=2.)
    po(q,t);nevoaT(q,t,1650,a=.16);return q,m,{}
def c4(t,d,T): return rostoV(t,d,T,(100,-1500,240,5,1,3),(-20,-1505,430,-2,0,-3),boca=BL(T,'s')*.75,ox=.9*sm(.1,.25,t)-1.5*sm(1.2,1.35,t)+.6*sm(2.,2.2,t),trem=.10,maos=((-150,430,18),None),tipo=('punho','aberta'))
def c5(t,d,T):
    ab=sm(.2,1.1,t);q=Q(cam(t,(-250,-1450,-650,-7,0,4),(60,-1500,100,2,0,-2),d));q.amb=(.03,.04,.08);q.lz((-900,-1500,300),QT,2.*fg(t),2600,True);q.lz((100,-1500,1500),'#8ab0ff',1.7,2300)
    def m(q): caixa(q);q.bb(100,0,2950,1.05,portaT,ab=.85*ab,olhos=sm(.6,.75,t));q.bb(-330,-1430,760,1,costas)
    po(q,t);nevoaT(q,t,1700,a=.15);return q,m,{}
def costas(c,neg=0.):
    forma(c,cur([(-110,196),(-250,250),(-352,350),(-392,560),(-380,1100),(380,1100),(392,560),(352,350),(250,250),(110,196)]),'#701a20',[(cur([(60,200),(420,260),(430,1080),(140,1080),(210,640)]),'#2a0a10')],1,4,0,'pano',.2,1.);forma(c,cur([(0,-200),(130,-170),(156,-20),(130,170),(0,230),(-130,170),(-156,-20),(-130,-170)]),'#6a4438',(),1,3,0,'pele',.3);forma(c,cur([(-166,90),(-164,-160),(-60,-310),(60,-330),(176,-200),(230,-60),(200,40),(166,90)]),'#7e1a20',(),1,4,0,'pano',.26,1.);fofo(c,'cg',[(-170,86),(0,112),(170,86)],900,46,0.,'#c8c0be',12,1.5);fofo(c,'cgo',[(-200,250),(0,290),(200,250)],600,56,0.,'#b8b0ae',13,1.4)
def d1(t,d,T):
    on=1. if t<.55 else max(0,1-(t-.55)/.08);on*=1 if t<.15 or (t*30)%7>2 else .35;cm=cam(t,(300,-1400,-200,10,0,5),(-60,-1380,420,-2,0,-4),d,trem=.4*pul(t,.55,5));q=Q(cm);q.amb=(.025,.035,.07);q.lz((-330,-1330,800),QT,1.1*on,2600,True);q.lz((560,-1900,2400),AZL,2.,2600)
    def m(q): sala(q,t,on);q.bb(-330,0,1100,1.,abajur,t=t,on=on);v=sm(.55,.7,t);q.bb(260,-1450+60*v,1250,1,valdir,t=t,medo=.5+.5*v,yaw=-.4+.5*v,ox=-.6+1.2*v,pernas=-1,gira=8*v,maos=((-200+30*v,340-250*v,-10),(220,360-260*v,14)))
    if t>.55: u=(t-.55)/.7;q.fx.append(lambda c:palco.estouro(c,*q.cam.p((-330,-1330,1050))[:2],u,'#ffb050',50,900,3))
    po(q,t);return q,m,dict(flash=.5*pul(t,.55,14)*(t>.55))
def d2(t,d,T):
    X=-900+1500*sm(.1,.9,t)-900*sm(1.1,1.7,t);Y=-900-500*math.sin(t*2.2);q=Q(cam(t,(0,-1450,-500,-14,2,-4),(0,-1400,150,9,0,4),d,mao=2.4,vai=.3));q.amb=(.016,.022,.045);q.lz((560,-1900,2500),AZL,1.3,2200);lanterna(q,(X,Y,2300),4.4);g=sm(.95,1.05,t)*(1-sm(1.25,1.32,t))
    def m(q): sala(q,t);g>0 and q.bb(300+900*sm(.95,1.35,t),-1700,2500,1.1,krampus,t=t,olho=.5*g,yaw=.5)
    po(q,t,90);return q,m,{}
def d3(t,d,T): return rostoV(t,d,T,(-120,-1380,330,-6,-6,-4),(60,-1440,470,3,-3,3),lambda q:(q.lz((60,-1080,600),'#fff0d0',.85,1300,True),q.lz((560,-1900,1000),AZL,1.2,1500)),pit=-.05,ox=.8*math.sin(t*3),gira=5*math.sin(t*2),boca=.12)
def d3b(t,d,T):
    q=Q(cam(t,(-300,-1300,-300,-8,0,-6),(100,-1350,300,3,0,5),d,mao=2.));q.amb=(.016,.022,.045);X=500-700*t/d;lanterna(q,(X,-1000,1500),6.);x=700-1700*sm(.25,.75,t)
    def m(q): sala(q,t);q.bb(x,-1000,1350,1.,krampus4,t=t,f=t*2.5,yaw=-.6,olho=.8)
    po(q,t,70);return q,m,dict(chic=.05,cromo=.3*sm(.3,.5,t))
PEG=[(-260,600),(150,900),(-240,1250),(160,1600),(-220,1950),(170,2300),(-180,2620)]
def pegs(q,n,par=0):
    for i,(x,z) in enumerate(PEG):
        if i<n and q.cam.v((x,-4,z))[2]>200: p=lambda c,i=i:pegadaT(c,(-1)**i*8);X,Y,Z=q.cam.p((x,-4,z));M.z=Z-14;M.lift=0;M.esc=1;f=q.cam.f/Z;c=q.c;c.save();c.translate(X,Y);k=max(.12,abs((q.cam.o[1])/Z)*.95);c.scale(f*1.5,f*1.5*k);p(c);c.restore()
    for i in range(par): q.bb(120+(-1)**i*170,-330-i*330,2975,1.25,pegadaT,g=(-1)**i*9)
def d4(t,d,T):
    u=t/d;q=Q(cam(t,(-120,-1250,-500,-3,30,-4),(60,-1300,500,2,20,4),d,mao=2.,vai=.2));q.amb=(.016,.022,.045);lanterna(q,(60*math.sin(t*3),0,700+1500*u),2.6,.93)
    def m(q): sala(q,t) if False else (caixa(q));pegs(q,1+int(t/.26))
    po(q,t,60);return q,m,{}
def d5(t,d,T):
    u=sm(.2,d-.1,t);q=Q(cam(t,(0,-1200,900,0,12,-3),(80,-1250,1150,2,-34,5),d,mao=2.,vai=.12));q.amb=(.016,.022,.045);lanterna(q,(110,-200-2300*u,2950),3.2,.92)
    def m(q): caixa(q);pegs(q,7,8)
    po(q,t,60);return q,m,{}
def d6(t,d,T):
    u=sm(.1,1.0,t);v=sm(1.35,1.6,t);q=Q(cam(t,(0,-1150,900,4,-46,-8),(-60,-1300,1500,-4,-58,6),d,mao=2.2,vai=.2,trem=.5*pul(t,1.4,4)*(t>1.4)));q.cam.dof=.4;q.amb=(.014,.02,.04);q.lz((600,-2000,1000),AZL,1.2,2200);lanterna(q,(900-900*u,-2500,2500-300*u),2.2*(1-.90*v),.93)
    def m(q): caixa(q);q.bb(0,-2250+330*v,2350-500*v,1.15+.2*v,krampus4,rot=180+16*v,t=t,f=.1+.05*math.sin(t*2)+.5*v,olho=v,boca=.05+.85*v,yaw=.3*(1-v))
    po(q,t,60);return q,m,dict(cromo=.8*pul(t,1.4,3)*(t>1.4))
EE=lambda q,t:(q.lz((560,-2000,600),AZL,1.05,1900),q.lz((-520,-1100,500),LR,.75*fg(t),1500,True))
def e1(t,d,T):
    u=1-(1-min(1,t/1.9))**2
    def k(q): q.bb(430,-2700+960*u,1300,.95,krampus,rot=180+6*math.sin(t*1.4),t=t,olho=sm(.7,1.2,t),boca=.10,gira=9*math.sin(t*1.1),maos=((-420,40,-20,1.,1.),(420,60,20,1.,1.)))
    q,m,p=rostoV(t,d,T,(-140,-1560,60,-5,-3,4),(-20,-1600,260,-1,-3,-3),lambda q:EE(q,t),boca=BL(T,'s')*.6,gira=0.,yaw=0.,ox=.8*sm(1.,1.2,t),ab=pis(t,.7));m0=m;q.amb=(.02,.03,.06);A=dict(t=t,medo=1.,boca=BL(T,'s')*.6,ox=.75*sm(1.,1.2,t),oy=-.2,ab=pis(t,.7),resp=.5*math.sin(t*9))
    def m(q): sala(q,t);k(q);q.bb(-130,-1470,900,1,valdir,**A)
    return q,m,p
def dois(t,d,T,a,b,xk,yk,rk,z=880,vk={},vv={},lz=None):
    cm=cam(t,a,b,d);cm.foco=900-cm.o[2];q=Q(cm);q.amb=(.02,.03,.06);(lz or EE)(q,t)
    def m(q): sala(q,t);q.bb(xk,yk,z+90,.92,krampus,rot=rk,t=t,**{**dict(olho=1.,boca=.10,cheira=0.),**vk});q.bb(-150,-1450,z,1,valdir,t=t,**{**dict(medo=1.,resp=.4*math.sin(t*9),ab=.95,ox=.2),**vv})
    po(q,t,30,'#ff9a5a');return q,m,{}
def e2(t,d,T): return dois(t,d,T,(-420,-1500,40,-16,0,-6),(300,-1540,200,12,0,5),330+20*math.sin(t*2),-1560+30*math.sin(t*1.5),174+8*math.sin(t*2.2),vk=dict(yaw=.5,boca=.12+.05*math.sin(t*5),lingua=.2),vv=dict(boca=BL(T,'s')*.6,yaw=-.12,ox=.8*(noi(t*2,1)>0)))
def e3(t,d,T): c_=.5+.5*math.sin(t*9);return dois(t,d,T,(200,-1560,250,5,0,8),(60,-1500,430,2,0,-3),250-60*sm(.2,1.4,t),-1500,180+7*math.sin(t*3),vk=dict(yaw=.6,cheira=c_,boca=.08,lingua=.1,resp=c_),vv=dict(ab=pis(t,1.1)*(1-.6*sm(1.2,1.4,t)),yaw=-.3*sm(.6,1.4,t)))
def e4(t,d,T):
    u=sm(.15,1.5,t);cm=cam(t,(80,-1420,390,3,2,-7),(-40,-1470,500,-1,0,5),d);cm.foco=900-cm.o[2];q=Q(cm);q.amb=(.02,.03,.06);EE(q,t)
    def m(q):
        sala(q,t);q.bb(480,-1620,980,.95,krampus,rot=150,t=t,yaw=.5,boca=.3,lingua=0.,olho=1.);q.bb(-120,-1450,880,1,valdir,t=t,medo=1.,ab=.12+.75*(1-u),yaw=-.35*u,gira=-7*u,boca=.1);X,Y=380-60*u,-1500
        def l(c): w=math.sin(t*5);k=cat([(330,-60),(180,30+14*w),(20,120-160*u),(-20-30*u,60-230*u),(-60-10*w,-10-250*u)],24);forma(c,pol(tubo(k,[96,84,70,48,14])),'#7a1c2a',[(pol(tubo(k+[8,18],[44,38,30,20,6])),'#300610')],1,3,6,'pele',.36,.9);traco(c,[tuple(p) for p in k[::4]],'#2c0610',7);traco(c,[(p[0]-14,p[1]-16) for p in k[2:21:3]],'#c86a78',6)
        q.bb(5,-1360,820,1.,l)
    return q,m,{}
def olhoM(t,d,T,lz,emi=0.,neg=0.,**k):
    """macro de um olho só"""
    cm=cam(t,(60,-1520,520,0,0,-4),(68,-1518,640,0,0,5),d,vai=.25,mao=.7);cm.foco=880-cm.o[2];q=Q(cm);q.amb=(.03,.04,.08);lz(q);A=dict(medo=1.,ab=pis(t,.4),yaw=0.);A.update(k)
    def m(q): caixa(q);q.bb(0,-1500,880,1,valdir,t=t,emi=emi,neg=neg,**A)
    return q,m,{}
def e5(t,d,T): return olhoM(t,d,T,lambda q:EE(q,t),ox=.9*sm(.3,.4,t),oy=.7*sm(.5,.6,t))
def fone(c,t): forma(c,pol([(-150,-300),(150,-300),(150,300),(-150,300)]),'#0c0c10',(),1,4,26,None,.06);c.save();emite(c,lambda c:(_r(c,0,0,900,'#6ab0ff',.35+.2*math.sin(t*22)),c.drawRect(skia.Rect.MakeLTRB(-130,-270,130,270),_t('#bfe0ff',a=.95,canto=10)),c.drawPath(oval(0,-90,62,62),_t('#5a7a9a')),c.drawPath(oval(-64,180,38,38),_t('#e03030')),c.drawPath(oval(64,180,38,38),_t('#30c050')),[c.drawPath(oval(64,180,38+u*70,38+u*70),_t('#30c050',5,a=.6*(1-u))) for u in((t*1.8)%1,(t*1.8+.5)%1)]));c.restore()
def e6(t,d,T):
    v=9*math.sin(t*70)*(1 if (t*2)%1<.6 else 0);on=float(t>.35);cm=cam(t,(0,-900,150,0,6,-5),(40,-960,330,0,2,6),d,trem=.2*on);cm.foco=620;q=Q(cm);q.amb=(.02,.03,.06);EE(q,t);q.lz((60,-1020,560),'#7ab8ff',.4*on,1500)
    def m(q): sala(q,t);q.bb(330,-1560,1150,1,krampus,rot=176,t=t,yaw=.4*(1-on),gira=-30*sm(.75,.85,t),olho=1.);q.bb(-120,-1450,1000,1,valdir,t=t,medo=1.,oy=.9*on,ab=.95,pit=.15*on);on and q.bb(70+v,-930,800,.62,fone,t=t)
    return q,m,dict(flash=.18*pul(t,.35,8)*on)
def e7(t,d,T): u=sm(.28,.45,t);q,m,p=rostoK(t,d,T,(0,-1500,150,0,0,10),(0,-1440,560,0,3,-6),lambda q:(q.lz((-300,-1000,380),'#7ab8ff',2.4,1600,True),q.lz((600,-2100,1000),LR,2.,1900)),trem=.9*u,rot=180-180*sm(.12,.3,t),boca=.05+.95*u,gira=0.,yaw=.5*(1-u),lingua=.8*u,maos=((-470,60,-24,1.2,1.1),(470,40,24,1.2,1.1)));p.update(cromo=.8*u,chic=.05*u);return q,m,p
def corre(t,d,T,z=1050,a=(0,-1150,-500,0,-3,-5),b=(0,-1300,-300,0,-1,5),kz=2300,kf=1.,boca=.8,grito=.45):
    f=t*2.7;s=math.sin(2*math.pi*f);cm=cam(t,a,b,d,trem=.45,mao=2.);cm.dof=.7;cm.foco=z-cm.o[2];q=Q(cm);q.amb=(.03,.04,.075);q.lz((-250,-1600,z-700),'#ffc080',1.3,1700);q.lz((0,-1500,kz+500),LR,2.2,2200)
    def m(q):
        corredor(q,t,-t*3100,n=8,lamp=1.2);q.bb(50*math.sin(t*8),-900+60*abs(math.sin(t*9)),kz,1.15,krampus4,t=t,f=t*2.9,boca=.8,olho=1.)
        q.bb(26*s,-1480-46*abs(math.cos(2*math.pi*f)),z,1,valdir,t=t,pernas=f,medo=1.,grito=grito,boca=boca*.4,yaw=.22*s-.55*(sm(.5,.6,t%1.6)-sm(.85,.95,t%1.6)),gira=7*s,ox=-.4,ab=.95,maos=((-330,430-170*s,None),(330,430+170*s,None)),tipo=('punho','punho'))
    return q,m,dict(chic=.03,cromo=.25)
def f1(t,d,T): return corre(t,d,T)
def f2(t,d,T): u=t/d;q,m,p=salto(t+.1,d*1.5,3400,500,-850,fundo=lambda q:corredor(q,t,t*2600,n=8,lamp=1.));return q,m,p
def f3(t,d,T): return corre(t+.4,d,T,900,(200,-1500,150,6,0,7),(-160,-1500,300,-5,0,-7),1500-450*t/d)
def f4(t,d,T):
    u=t/d;q=Q(cam(t,(-100,-1400,-500,-3,1,-7),(0,-1450,3300,0,1,6),d,vai=0.,mao=3.,trem=.5));q.amb=(.03,.04,.075);q.lz((0,-1900,4800),'#cfe0ff',3.6,2200)
    def m(q): corredor(q,t,0,n=5,fim=5200,lamp=1.2);q.bb(0,0,5150,1.05,portaT,ab=.75)
    return q,m,dict(chic=.04+.05*u,cromo=.3)
def f5(t,d,T): return salto(t,d,2000,-650,-800,fundo=lambda q:corredor(q,t,0,n=6,lamp=.9))
BAT=[57.0,57.55,58.1]
def f6(t,d,T):
    b=sum(pul(T,x,9)*(T>=x) for x in BAT);cm=cam(t,(350,-1200,-200,12,0,6),(-60,-1420,150,-3,0,-4),d,trem=.9*b);q=Q(cm);q.lz((-500,-2200,300),'#d8e8ff',2.2*(1-.6*b),2700,True);q.lz((0,-60,1500),LR,1.8+2*b,900)
    def m(q): caixa(q,1100,2500,-600,1500,'azulejo','azulejo','teto',False);q.bb(0+14*b,0,1480,1.08,portaT);q.bb(20*b,-1420+70*(1-math.exp(-t*2))-16*b,1150-60*b,1,valdir,t=t,pernas=-1,medo=1.,grito=.25*b,yaw=.4*math.sin(t*3),ox=.9*math.sin(t*4),resp=math.sin(t*12),boca=.35+.2*math.sin(t*12),gira=-5+8*b,maos=((-440,300,-60),(440,310,60)))
    po(q,t,40,'#cfe0ff');return q,m,dict(cromo=.6*b)
def espelho(q,t,dentro,larg=1000,alt=1500,z=1500,cy=-1650):
    """parede de azulejo com espelho: o reflexo fica atrás da moldura"""
    x=larg/2;y0,y1=cy-alt/2,cy+alt/2;caixa(q,1500,2700,-600,3600,'azulejo','azulejo','teto',False);dentro(q)
    for a in((-1500,-2700,1500-x,2700),(x,-2700,1500-x,2700),(-x,-2700,larg,y0+2700),(-x,y1,larg,-y1)): q.plano('azulejo',(a[0],a[1],z),(1,0,0),(0,1,0),a[2],a[3],1.)
    def mo(c):
        for a in((-x-60,y0-60,larg+120,70),(-x-60,y1-10,larg+120,70),(-x-60,y0-60,70,alt+120),(x-10,y0-60,70,alt+120)): forma(c,pol([(a[0],a[1]),(a[0]+a[2],a[1]),(a[0]+a[2],a[1]+a[3]),(a[0],a[1]+a[3])]),'#5a4a30',(),1,4,6,'osso',.3,.9)
        traco(c,[(x*.3,y0),(x*.1,y0+260),(x*.35,y0+420),(x*.2,y0+700)],'#a8c0c8',5,True);traco(c,[(x*.1,y0+260),(-x*.3,y0+380)],'#a8c0c8',4,True)
    q.bb(0,0,z-10,1,mo);q.bb(0,-760,z-150,1.,lambda c:(forma(c,cur([(-420,0),(420,0),(380,200),(200,300),(-200,300),(-380,200)]),'#a8aca4',(),1,4,0,'pele',.24,.6),forma(c,oval(0,12,330,44),'#40484a',(),1,3,0,None,.2),forma(c,pol(tubo(cat([(0,-40),(0,-150),(60,-170),(100,-110)],9),[40,34,28])),'#8a8a84',(),1,3,3,'osso',.4)))
def banheiroL(q,t,s=1.): f=1 if math.sin(t*31)+math.sin(t*7.3)>-1.25 else .5;q.amb=(.03,.045,.06);q.lz((0,-2560,1000),'#c8f0e0',2.5*s*f,2600,True);q.lz((0,-2300,1700),'#c8f0e0',1.5*s*f,1600);q.lz((-800,-900,300),LR,.8,2000)
def g1(t,d,T):
    q=Q(cam(t,(-420,-1750,-500,-9,3,-5),(-160,-1660,200,-3,1,2),d));banheiroL(q,t);pr=dict(t=t,medo=1.,resp=math.sin(t*7),yaw=.2,ox=.3,boca=.2,maos=((-230,400,20),(240,410,-20)),tipo=('punho','punho'))
    def m(q): espelho(q,t,lambda q:q.bb(0,-1640,2050,1.,valdir,**pr));q.bb(-600,-1600,560,.95,costas)
    po(q,t,40,'#cfe8e0');return q,m,{}
def puxa(t): f=math.sin(t*7);return ((-190,286-46*max(0,f),26),(190,280-52*max(0,-f),-26))
def g2(t,d,T): return rostoV(t,d,T,(90,-1440,200,4,1,4),(-10,-1450,400,0,0,-3),lambda q:(q.lz((100,-2150,500),'#c8f0e0',1.7*(1 if math.sin(t*31)+math.sin(t*7.3)>-1.25 else .3),1500,True),q.lz((-560,-1100,600),LR,.7,1500)),fundo=lambda q:caixa(q,1300,2700,-600,1900,'azulejo','azulejo','teto',False),trem=.12,boca=BL(T,'s')*.85,pit=.16-.12*sm(1.2,1.6,t),oy=.8-.9*sm(1.2,1.5,t),ox=.1*math.sin(t*9),maos=puxa(t),tipo=('punho','punho'),gira=4*math.sin(t*7),neg=.12*t/d)
def g4(t,d,T): return rostoV(t,d,T,(-60,-1490,360,-2,0,-5),(30,-1500,520,1,0,4),lambda q:(q.lz((100,-2150,500),'#c8f0e0',1.6,1500,True),q.lz((-560,-1100,600),LR,.7,1500)),fundo=lambda q:caixa(q,1300,2700,-600,1900,'azulejo','azulejo','teto',False),trem=.16,boca=BL(T,'s'),medo=1.,ab=.8*pis(t,.5,1.2),oy=.1,neg=.22+.1*t/d,gira=5*math.sin(t*8),maos=puxa(t),tipo=('punho','punho'))
def carne(t,d,T,u,pux=1.):
    """macro: o tecido estica e puxa a pele junto"""
    cm=cam(t,(-160,-1500,250,-6,0,-8),(80,-1480,470,2,0,6),d,trem=.12);cm.foco=900-cm.o[2];q=Q(cm);q.amb=(.03,.04,.06);q.lz((-420,-1900,500),'#c8f0e0',1.15,1700,True);q.lz((420,-1100,600),LR,.7,1300);e=pux*(70+46*math.sin(t*7))
    def m(q):
        def f(c):
            forma(c,pol([(-900,-1200),(900,-1200),(900,1200),(-900,1200)]),'#9a6a54',[(cur([(100,-900),(900,-900),(900,900),(-100,900),(300,0)]),'#4a2420')],None,1,0,'pele',.02,1.);r=random.Random(4)
            for i in range(70): x=-440+i*12.6;y=-60+36*math.sin(i*1.3);l=(150+90*r.random())*(.5+.5*u)+e*.5;P=[(x,y-e*.4),(x+r.uniform(-16,16),y-l*.4),(x+r.uniform(-34,34),y-l)];forma(c,pol(tubo(cat(P,9),[15,6,15])),('#8a3034','#a05044','#5a1a20')[i%3],(),None,1,3,'pele',.42,.8)
            for i in range(12): a=r.uniform(-2.6,-.5);P=[(-380+i*70,-150)];[P.append((P[-1][0]+math.cos(a+r.uniform(-.7,.7))*70*u,P[-1][1]+math.sin(a+r.uniform(-.7,.7))*70*u)) for _ in range(5)];traco(c,P,'#2c0c1c',13)
            forma(c,cur([(-900,30-e*.2),(-440,-70),(-200,10-e),(0,-50-e*1.2),(200,10-e),(440,-60),(900,40-e*.2),(900,1200),(-900,1200)]),mistura('#7e1a20','#4a1a1e',u),[(cur([(100,60),(900,60),(900,1200),(0,1200),(300,500)]),'#22060a')],1,5,0,'pano' if u<.75 else 'pele',.14,1.2);[traco(c,[(x,30-e*.6),(x*1.06,240),(x*1.2,620)],'#2a080c',16) for x in range(-600,601,150)]
            R,D=franja('carn',cur([(-700,-10),(-200,10),(200,10),(700,-10)],False),1700,80,-70,70,24,3);pelos(c,R-np.stack([np.zeros(len(R)),e*.9*np.exp(-(R[:,0]/260)**2)],1),D*(1-.6*u),'#5a4a4a',2.8,t);pelos(c,R[::3]-np.stack([np.zeros(len(R[::3])),e*.9*np.exp(-(R[::3,0]/260)**2)],1),D[::3]*(1-.6*u),'#a89a98',1.4,t)
            for s in(-1,1): c.save();c.translate(s*150,70-e*1.1);palco._mao0(c,0,0,s*-14,'punho',('#a07058','#5a3430','#1d0e14'),1.35,t,None,s);c.restore()
            emite(c,lambda c:[c.drawPath(oval(-420+i*52+7*math.sin(i),-70+30*math.sin(i*2.1),5,3),_t('#ffd0c0',a=.55)) for i in range(17)])
        q.bb(0,-1480,900,1.,f)
    return q,m,{}
def g3(t,d,T): return carne(t,d,T,.25+.2*t/d)
def g5(t,d,T): return carne(t+3,d,T,.5+.5*t/d,1.3)
def g6(t,d,T):
    v=sm(.95,1.1,t);q=Q(cam(t,(-120,-1680,-100,-3,1,3),(20,-1680,500,1,0,-3),d,vai=.3,trem=.4*pul(t,1.05,4)*(t>1.05)));banheiroL(q,t,.8);q.amb=(.02,.03,.045)
    def m(q): espelho(q,t,lambda q:(q.bb(420,-2060,2700,1.2,krampus,t=t,olho=v,boca=.08+.25*v,gira=12*v,yaw=-.2,maos=((-480,120,-16,1.,1.),(480,120,16,1.,1.))),q.bb(-40,-1560,2050,1.,valdir,t=t,medo=1.,neg=.35,pit=.2-.2*sm(.5,.8,t),oy=.7-.9*sm(.5,.7,t),ox=.5*v,resp=math.sin(t*8),ab=.95)));q.bb(-300,-1600,600,.95,costas)
    return q,m,dict(cromo=.6*pul(t,1.05,4)*(t>1.05),frio=0) if False else dict(cromo=.6*pul(t,1.05,4)*(t>1.05))
LK=lambda q,t:(q.lz((-440,-820,380),LR,1.9*fg(t),1700,True),q.lz((560,-2150,900),'#a8e0d0',1.7,1800))
BZ=lambda q:caixa(q,1300,2700,-600,1900,'azulejo','azulejo','teto',False)
def h1(t,d,T): return rostoK(t,d,T,(-240,-1380,0,-8,-4,-8),(20,-1450,330,1,-2,4),lambda q:LK(q,t),fundo=BZ,boca=.10+.55*BL(T,'k'),lingua=.35,maos=((-430,150,-18,1.,1.),(430,120,18,1.,1.)))
def h1b(t,d,T): return rostoK(t,d,T,(120,-1520,380,3,0,7),(0,-1470,560,0,1,-4),lambda q:LK(q,t),fundo=BZ,boca=.08+.55*BL(T,'k'),lingua=.3,gira=14*sm(.3,.5,t))
def h2(t,d,T): return olhoM(t,d,T,lambda q:LK(q,t),emi=.8*sm(.4,.9,t),neg=.3+.25*t/d,ox=.1)
def h3(t,d,T): u=sm(.05,d,t);q,m,p=rostoK(t,d,T,(0,-1420,380,0,2,0),(0,-1200,640,0,3,8),lambda q:LK(q,t),fundo=BZ,trem=.8,boca=.2+1.1*u,lingua=1.,gira=0.,maos=((-330,240-200*u,-10,1.5,1.2),(330,240-200*u,10,1.5,1.2)));p['cromo']=.6*u;return q,m,p
def h4(t,d,T):
    u=t/d;z=700+2600*u**1.4;q=Q(cam(t,(0,-420,-200,0,-3,-8),(60,-480,100,0,0,9),d,mao=2.,trem=.4));q.cam.dof=.4;q.amb=(.03,.04,.07);q.lz((-300,-1200,z-650),'#ffc080',1.7,2200);q.lz((0,-1300,3800),LR,3.4,2600);s=math.sin(t*13)
    def m(q): corredor(q,t,0,n=7,lamp=.6);q.bb(0,-1200,z+700,1.25,krampus,t=t,boca=.6,pit=.2,maos=((-260,620,150,1.1,1.),(260,620,-150,1.1,1.)));q.bb(20*s,-430,z,.92,valdir,t=t,grito=.9*(.6+.4*BL(T,'g')),medo=1.,neg=.45,gira=9*s,pit=-.2,maos=((-330+40*s,-60-60*s,-20),(330+40*s,-60+60*s,20)))
    return q,m,dict(chic=.03,cromo=.3)
def h5(t,d,T):
    u=sm(.05,1.15,t);q,m,p=rostoK(t,d,T,(0,-1380,120,0,-6,-6),(0,-1420,300,0,-6,8),lambda q:LK(q,t),fundo=lambda q:corredor(q,t,0,lamp=.5),trem=.4,boca=.5,pit=.25)
    def f(c):
        R=1150*(1-u)+1;r=random.Random(3);P=[(540+math.cos(a)*R*(1+.10*math.sin(a*11+t*3)),930+math.sin(a)*R*(1+.10*math.cos(a*9))) for a in np.linspace(0,6.283,120)[:-1]];p_=pol(P);p_.setFillType(skia.PathFillType.kInverseWinding);c.drawPath(p_,_t('#0a0605'))
        c.save();c.clipPath(p_,skia.ClipOp.kIntersect,True)
        for i in range(60): a=i*6.283/60;c.drawPath(pol([(540+math.cos(a)*R,930+math.sin(a)*R),(540+math.cos(a+.02)*1700,930+math.sin(a+.02)*1700),(540+math.cos(a+.07)*1700,930+math.sin(a+.07)*1700)]),_t(('#3a2a1a','#1c130c')[i%2],a=.55*(1-u*.7),blur=6))
        c.restore();c.drawPath(pol(P),_t('#6a4a2a',12*(1-u)+1,a=.8*(1-u),blur=3))
    q.fx.append(f);p['fade']=sm(1.1,1.3,t);return q,m,p
OL=[(random.Random(i).uniform(90,990),random.Random(i+99).uniform(420,1500),random.Random(i+50).uniform(.35,1.),random.Random(i+7).uniform(0,1)) for i in range(34)]
def i1(t,d,T):
    q=Q(cam(t,(0,-1500,0,0,0,-3),(0,-1500,200,0,0,3),d));q.amb=(.012,.016,.03);q.neb=('#030206',7000.);n=1 if t<1.5 else 2+int((t-1.5)*13)
    def f(c):
        for i,(x,y,e,p) in enumerate(OL[:n]):
            x,y=(540,930) if i==0 else(x,y);e=1.2 if i==0 else e;b=1-(abs((t*.8+p*3)%2.2-1)<.05);z=1+.12*t;x=540+(x-540)*z;y=960+(y-960)*z
            for s in(-1,1): _r(c,x+s*40*e,y,70*e,'#ff5a1a',.6*b);c.drawPath(oval(x+s*40*e,y,8*e,(9*b+.5)*e),_t('#ffdca0'))
    q.fx.append(f);return q,lambda q:None,dict(fade=1-sm(0,.2,t) if t<.2 else 0)
SA=[(-820,1900,.3),(760,1850,1.3),(-420,1500,2.),(430,1450,3.1),(0,1750,4.2),(-1250,2500,.6),(1200,2450,2.6),(-620,2600,3.7),(560,2550,1.9),(0,2700,5.),(-980,3200,2.2),(900,3150,4.4)]
def mortos(q,t,k=1.):
    for i,(x,z,s) in enumerate(sorted(SA,key=lambda a:-a[1])): q.bb(x+14*math.sin(t*.9+s),-1450-70*math.sin(s*5),z,1,valdir,t=t+s,morto=1.,neg=(.0,.5,1.)[i%3],ab=.8,emi=1.,ox=0,oy=0,yaw=.3*math.sin(s*3+t*.4),gira=16*math.sin(s*7)+5*math.sin(t*1.3+s),boca=.15+.25*(i%2),pernas=-1,suor=0.,medo=0.)
def i2(t,d,T):
    f=[0,1,.2,1,.1,1,1][min(6,int(t*11))] if t<.65 else (.25 if math.sin(t*37)>.88 else 1.);q=Q(cam(t,(-500,-1700,-500,-9,3,-6),(150,-1480,300,3,0,4),d,vai=.3));q.amb=(.02,.03,.06);q.neb=('#0a0a12',4200.);q.lz((0,-2600,700),'#cfe0ff',3.4*f,3600,True);q.lz((0,-300,300),LR,1.5*f,2600)
    def m(q): caixa(q,2200,3200,-900,3800,'caixa','caixa','caixa',False);mortos(q,t)
    nevoaT(q,t,1650,'#5a6a8a',.12);return q,m,{}
def i2b(t,d,T):
    cm=cam(t,(-900,-1500,250,-10,0,5),(700,-1500,500,8,0,-5),d,vai=.15);cm.foco=700;q=Q(cm);q.amb=(.02,.03,.06);q.neb=('#0a0a12',3800.);q.lz((cm.o[0]+200,-2300,600),'#cfe0ff',2.4,2200,True);q.lz((cm.o[0]-300,-700,500),LR,1.4,2000);v=sm(1.0,1.12,t)
    def m(q):
        caixa(q,2200,3200,-900,3800,'caixa','caixa','caixa',False);mortos(q,t)
        for i,x in enumerate((-640,60,720)): q.bb(x,-1480,1050,1,valdir,t=t+i,morto=1.,neg=(0,.6,1.)[i],emi=1.,ab=.75,ox=(cm.o[0]-x)/600*v,yaw=(cm.o[0]-x)/900*v,gira=(12,-15,9)[i]*(1-v),boca=.2,suor=0.,medo=0.)
    return q,m,{}
def telha(q):
    q.plano('piso',(-3000,-900,1500),(1,0,0),(0,.55,-.835),6000,2400,1.);q.plano('neve',(-3000,-930,1500),(1,0,0),(0,.55,-.835),6000,520,1.)
def i3(t,d,T):
    q=Q(cam(t,(-900,-1300,-1500,-12,-8,-5),(500,-1700,-1100,9,-10,4),d,vai=.25));q.amb=(.12,.16,.30);q.neb=('#1a2a52',9500.);q.lz((700,-3600,3400),'#a8c8ff',5.,5200);q.lz((-900,-2300,300),LR,2.2,3000);x=-900+1500*t/d;b=26*abs(math.sin(t*5));f=math.sin(t*5)
    def m(q): ceuT(q,t);lua(q,300,-4900,8000,1700);q.bb(x-560,-900-b,1650,1.15,saco,t=t);q.bb(x,-2150-b,1560,.95,krampus,t=t,yaw=.5,gira=8+5*f,olho=1.,boca=.15,maos=((-420,300,None or 0,1.,1.),(430,420-90*f,20,1.,1.)));telha(q)
    neve3(q,t,260,2.2);nevoaT(q,t,1750,'#8ab0e8',.14);return q,m,{}
def i4(t,d,T):
    u=1-(1-min(1,t/.7))**3;w=sm(1.1,1.6,t);cm=cam(t,(300,-900,-300,10,4,6),(0,-700,250,0,3,-4),d,trem=.2*pul(t,.1,3));cm.foco=950;q=Q(cm);q.amb=(.10,.13,.25);q.neb=('#16244a',7000.);q.lz((-800,-1900,300),'#8ab0ff',2.8,3400,True);q.lz((0,-520,960),LR,1.0,900)
    def m(q): ceuT(q,t);q.plano('neve',(-3000,0,-800),(1,0,0),(0,0,1),6000,7000,1.4);q.bb(0,-1330+420*(1-w),1220,.8,valdir,t=t,neg=1.,emi=w,medo=0.,suor=0.,ab=.7,pit=.2,boca=.1);q.bb(0,20,1100,1.25,saco,t=t*3);[q.bb(s*250,-1010+420*(1-u),1000,1.,lambda c,s=s:garra(c,0,0,s*24,1.15,1.,t,'#6a5a60','#241a22',.4*u,s)) for s in(-1,1)]
    neve3(q,t,150);nevoaT(q,t,1650,'#8ab0e8',.14);return q,m,{}
def quarto(q,t): caixa(q,1300,2600,-700,3000);q.bb(-850,-1500,2980,1.,janelaT,t=t)
def i5(t,d,T):
    q=Q(cam(t,(200,-700,-500,4,-6,-6),(-60,-900,100,-1,-4,3),d,vai=.3));q.amb=(.025,.035,.07);q.lz((350,-1500,3100),'#ffb870',4.2,2600);q.lz((-850,-1900,2400),AZL,2.,2200);q.lz((-500,-1300,900),AZL,.7,2600)
    def m(q): quarto(q,t);q.bb(350,0,2960,1.12,portaT,ab=.95,luz='#ffb870');q.bb(300-60*t/d,-1480,2450-700*sm(.7,d,t),1.05,valdir,t=t,neg=1.,emi=1.,medo=0.,pernas=-1 if t<.7 else t*1.2,gira=-12+8*math.sin(t*2),yaw=.1,suor=0.,ab=.8,maos=((-400,880,None),(400,880,None)),garras=True);q.bb(0,-60,520,1.,lambda c:forma(c,cur([(-1100,300),(-900,20),(-300,-60),(0,10),(320,-70),(900,10),(1100,300),(1100,900),(-1100,900)]),'#3a4260',(),1,4,0,'pano',.12,1.))
    po(q,t,40,'#ffc890');nevoaT(q,t,1650,a=.12);return q,m,{}
def i6(t,d,T):
    u=t/d;q,m,p=rostoV(t,d,T,(160,-1420,-150,6,-3,8),(0,-1480,480,0,0,-3),lambda q:(q.lz((420,-1500,1500),'#ffb870',2.2,1500),q.lz((-420,-1050,480),LR,1.25*fg(t),1500,True),q.lz((500,-2000,650),AZL,1.2,1600)),fundo=lambda q:quarto(q,t),neg=1.,emi=1.,medo=0.,suor=0.,boca=BL(T,'s')*.8,ab=.78*pis(t,1.4),ox=0.,oy=0.,gira=-10+8*u+2*math.sin(t*1.4),yaw=.08*math.sin(t),pit=.08,sorri=.5*sm(2.2,2.9,t));return q,m,p
def i7(t,d,T): u=min(1,t/(d-.12));q,m,p=rostoK(t,d,T,(0,-1460,60,0,0,-10),(0,-1240,700,0,2,10),lambda q:LK(q,t),fundo=lambda q:quarto(q,t),trem=1.3,boca=.4+.9*sm(0,.25,t),lingua=1.,gira=0.,maos=((-330,60,-16,1.6,1.2),(330,60,16,1.6,1.2)));p.update(cromo=1.*u,flash=.5*pul(t,0,12),fade=float(t>d-.12));return q,m,p
def fimP(t,d,T): return Q(Cam3(0,0,0)),lambda q:None,dict(fade=1.)
CENAS=[(0,a1),(1.45,a2),(3.0,a3),(4.35,a4),(5.95,a5),(6.95,a6),(8.05,b0),(9.75,b0b),(11.2,b1),(13.1,b2),(14.8,b3),(16.5,b4),(18.3,b5),(20.05,c1),(21.4,c2),(23.0,c3),(24.55,c4),(26.6,c5),(27.6,d1),(28.95,d2),(30.7,d3),(32.1,d3b),(33.2,d4),(35.4,d5),(37.4,d6),(39.7,e1),(42.0,e2),(44.0,e3),(45.8,e4),(47.9,e5),(49.35,e6),(50.55,e7),(51.5,f1),(52.8,f2),(53.8,f3),(54.8,f4),(55.75,f5),(56.55,f6),(58.7,g1),(60.45,g2),(62.75,g3),(64.3,g4),(66.2,g5),(68.6,g6),(70.35,h1),(72.4,h2),(73.55,h1b),(75.15,h3),(75.95,h4),(77.35,h5),(78.9,i1),(82.4,i2),(84.2,i2b),(86.2,i3),(88.5,i4),(90.7,i5),(93.15,i6),(96.45,i7),(97.35,fimP)]
CHIC={'a2','a4','b1','b3','c2','c5','d2','d3b','e7','f1','f2','f3','f4','f5','f6','h3','h4','i2','i4'}
def quadro(T,k=0):
    i=max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6);a,fn=CENAS[i];d=(CENAS[i+1][0] if i+1<len(CENAS) else FIM)-a;t=T-a;q,m,p=fn(t,d,T)
    if fn is fimP or p.get('fade',0)>=1: return np.zeros((H,W,3),np.uint8)
    I=revela(q,m,k)
    if fn.__name__ in CHIC: p['chic']=max(p.get('chic',0),max(0,1-t/.13)**1.5*.8)
    return fim(I,k,**p)
if __name__=='__main__':
    import traceback
    if sys.argv[1]=='v':
        r=[]
        for x in sys.argv[3:]:
            try: r.append(cv2.resize(quadro(float(x)),(360,640),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((640,360,3),np.uint8))
        cv2.imwrite(B+f'k25/{sys.argv[2]}.jpg',np.hstack(r))
    else:
        for i in range(int(sys.argv[1]),int(sys.argv[4]),int(sys.argv[2])):
            o=B+f'k25/f/{i:04d}.jpg'
            if i<int(sys.argv[3]) or os.path.exists(o): continue
            try: cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,96]);os.rename(o[:-4]+'.tmp.jpg',o)
            except Exception: print(i,traceback.format_exc()[-300:],flush=True)
