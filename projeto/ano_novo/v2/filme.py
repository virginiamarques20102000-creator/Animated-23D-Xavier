"""filme.py — "O Demônio do Ano Novo", 2D sombrio, 120 fps. ini passo de ate | v nome t…"""
from elenco import *
from demo import *
import elenco,json,os
from elenco import _r,_t
FPS=120;FIM=99.6
VOZ=dict(n0_0=.4,n1_1=8.3,c0_1=15.7,n3_1=21.5,s0_2=25.2,n4_0=32.7,n5_1=35.2,n6_1=42.6,k0_3=48.6,n7_1=52.4,s1_0=59.6,g0_1=65.2,n9_1=72.1,s3_2=76.5,n10_1=81.5,k1_2=86.1,n11_0=88.9,s2_0=93.7)
W_={}
W_.update(json.load(open(B+'k28/w.json')))
palco.PV.clear();palco.PV.update({k:[(w if any(x.isalpha() for x in w) else 'a',a,b) for w,a,b in v] for k,v in W_.items() if k in VOZ});palco.VOZ.clear();palco.VOZ.update(VOZ)
def BL(T,q): return sum(palco.boca(n,T) for n in VOZ if n[0] in q)
WT=lambda n,i:VOZ[n]+W_[n][i][1]
pul=lambda t,a,v=5.: 0. if t<a else math.exp(-(t-a)*v)
pis=lambda t,*q:.92*(1-max([max(0,1-abs(t-x)/.08) for x in q]+[0]))
fg=lambda t,s=0:.82+.13*math.sin(t*11+s)+.09*math.sin(t*17.3+s*2)+.06*math.sin(t*29+s)
QT,AZL,LUZ='#ffb060','#5a80ff','#ff6a24';CORES=('#ff3a4a','#ffc83a','#3ae08a','#4aa0ff','#ff6ad0','#fff0d0')
# ---------- fogos
def fogo(c,t,cor,R,s,vaso=0):
    """explosão no (0,0): faíscas com freio e queda, rastro e miolo"""
    if not 0<=t<2.4: return
    r=random.Random(s);n=84;w=s%3==0;at=.34 if w else .17;ca=2.4 if w else 3.1;u=1-math.exp(-t*ca);u0=1-math.exp(-max(0,t-at)*ca);cor='#ffcf6a' if w else cor;a=max(0,1-t/2.3)**.8;P=skia.Path();P2=skia.Path();P3=skia.Path();c2=CORES[(s*3+1)%6]
    if t<.3: _r(c,0,0,R*.95,cor,.5*(1-t/.3));_r(c,0,0,R*.16,'#ffffff',.9*(1-t/.3))
    _r(c,0,120*t*t,R*1.1,cor,.30*a)
    for i in range(n):
        an=6.283*i/n+r.uniform(-.04,.04);v=R*(1 if i%2 else .62)*r.uniform(.9,1.06);co,si=math.cos(an),math.sin(an);x,y=co*v*u,si*v*u+130*t*t;x0,y0=co*v*u0,si*v*u0+130*max(0,t-at)**2;Z=P if i%2 else P2;Z.moveTo(x0,y0);Z.lineTo(x,y)
        if t>.7 and math.sin(t*34+i*7)>.35: q=R*(.016+.014*(i%3));P3.moveTo(x-q,y);P3.lineTo(x+q,y);P3.moveTo(x,y-q);P3.lineTo(x,y+q)
    e=R*.021*(1-.45*t/2.4);c.drawPath(P,_t(cor,e*2.4,a=a*.35));c.drawPath(P2,_t(c2,e*2.,a=a*.35));c.drawPath(P,_t(mistura(cor,'#ffffff',.45*a),e,a=a));c.drawPath(P2,_t(mistura(c2,'#ffffff',.5*a),e*.9,a=a));c.drawPath(P3,_t('#fff6dc',R*.007,a=min(1,a*1.3)))
def sobe(c,t,H_,cor='#ffd890'):
    """rastro subindo até (0,0) em t=0; começa em t=-.8"""
    if -.8<t<0: u=1-((-t)/.8)**1.6;y=H_*(1-u);c.drawPath(pol(tubo(cat([(0,y),(8*math.sin(t*30),y+H_*.10),(0,y+H_*.2*(1-u)+40)],5),[16,9,1])),_t(cor,a=.9));_r(c,0,y,160,cor,.8)
FX=[(i*.36+.17*math.sin(i*4.1)-.6,-2300+(i*1511)%4600,-5600-(i*877)%2000,CORES[(i*5)%6],1750+(i*337)%1300,i) for i in range(60)]
def show(q,t,z=8200,g=1.,luz=1.):
    """fogos contínuos + a luz deles em quem olha"""
    for t0,x,y,cor,R,s in FX:
        u=t-t0
        if -.8<u<2.4: q.bb(x,y,z,1,lambda c,u=u,cor=cor,R=R,s=s,y=y:emite(c,lambda c:(sobe(c,u,-y),fogo(c,u,cor,R*g,s)),(-R*1.55,-R*1.55,R*1.55,max(R*2.2,-y if u<0 else 0))))
def luzes(q,t,k=1.):
    f=sorted([(math.exp(-(t-a[0])*1.8),a) for a in FX if 0<=t-a[0]<1.8],key=lambda x:-x[0])[:3]
    if f: M.fil=mistura('#7f9cff',f[0][1][3],min(1,f[0][0]*1.3))
    for i,(v,a) in enumerate(f): q.lz((q.cam.o[0]+a[1]*.35,-3200,q.cam.o[2]-150),a[3],1.7*v*k,6000)
def refs(t): return [(a[3],math.exp(-(t-a[0])*1.6),min(1,(t-a[0])*2.4)) for a in FX if 0<=t-a[0]<1.5][:3]
# ---------- cidade
_r0=random.Random(12);PRE=[]
for z,n,hh in((7700,13,(2600,5200)),(6300,11,(1900,3900)),(5000,9,(1200,2500))):
    for i in range(n): w=_r0.uniform(620,980)*z/6300;PRE.append((z,(i-(n-1)/2)*(9800*z/6300)/n+_r0.uniform(-120,120),w,_r0.uniform(*hh)*(1.15-.5*math.exp(-((i-(n-1)/2)/1.3)**2)),_r0.choice(('#28305a','#332a54','#1f3558','#3a2f4e','#2a2646')),len(PRE)))
def predio(c,w,h,cor,s,luz):
    forma(c,pol([(-w/2,-h),(w/2,-h),(w/2,0),(-w/2,0)]),cor,[(pol([(w*.22,-h-9),(w,-h-9),(w,9),(w*.30,9)]),mistura(cor,'#05040c',.55))],1,6,2)
    if s%3==0: forma(c,pol([(-w*.3,-h-150),(w*.12,-h-150),(w*.12,-h),(-w*.3,-h)]),mistura(cor,'#05040c',.3),(),1,5,2)
    if s%3==1: forma(c,pol([(-14,-h-520),(14,-h-520),(22,-h),(-22,-h)]),'#15101f',(),1,4,2);luz>.5 and emite(c,lambda c:_r(c,0,-h-520,120,'#ff2020',.9),(-120,-h-640,120,-h-400))
    if s%3==2: forma(c,pol([(-w*.4,-h),(-w*.2,-h-190),(w*.2,-h-190),(w*.4,-h)]),mistura(cor,'#05040c',.2),(),1,5,2)
    if M.aux: return
    r=random.Random(s);A=skia.Path();Bz=skia.Path();nx=max(3,int(w/150));dx=w/(nx+.4)
    for i in range(nx):
        for j in range(int((h-160)/190)): (A if r.random()<.42 else Bz).addRect(skia.Rect.MakeXYWH(-w/2+dx*(.45+i),-h+110+j*190,dx*.5,104))
    c.drawPath(Bz,_t(mistura(cor,'#05040c',.6)));c.drawPath(A,_t(mistura(cor,'#05040c',.45)))
    if luz>.02: emite(c,lambda c:(c.drawPath(A,_t(('#ffc864','#ffdc9a','#ffb050')[s%3],a=luz)),),(-w/2,-h,w/2,0))
def cidade(q,t,luz=lambda i,z:1.,estrela=True,lado=True,relo=None):
    if estrela: q.bb(0,-1500,8750,1,lambda c:emite(c,lambda c:[c.drawPath(oval((i*977)%9000-4500,-(i*613)%6000-700,7+i%5,7+i%5),_t('#c8d4ff',a=.35+.3*math.sin(t*2+i))) for i in range(70)]))
    for z,x,w,h,cor,s in PRE: q.bb(x,0,z,1,predio,w=w,h=h,cor=cor,s=s,luz=luz(s,z))
    if relo is not None: q.bb(-1500,0,4700,1,torre,t=t,relo=relo)
    q.plano('azulejo',(-7000,0,-1500),(1,0,0),(0,0,1),14000,10400,2.2);q.plano(None,(-7000,-1,-1500),(1,0,0),(0,0,1),14000,10400,1,'#1c2348',.62)
    if lado:
        for s in(-1,1):
            for i,z in enumerate((4200,2900)): q.bb(s*(2350+i*250),0,z,1,poste,t=t,l=luz(i+s*3,z))
def poste(c,t,l=1.):
    forma(c,pol(tubo([(0,0),(0,-2300)],[44,30])),'#1a1626',(),1,4,2);forma(c,oval(0,-2370,86,86),'#e8c890',(),1,4,0);l>.02 and emite(c,lambda c:(_r(c,0,-2370,600,'#ffc070',.6*l),c.drawPath(oval(0,-2370,80,80),_t('#fff0c8',a=l))),(-600,-2970,600,-1770))
def torre(c,t,relo):
    forma(c,pol([(-330,-3300),(330,-3300),(360,0),(-360,0)]),'#4a3a52',[(pol([(120,-3310),(400,-3310),(400,10),(150,10)]),'#1c1428')],1,6,2);forma(c,pol([(-400,-3300),(0,-4050),(400,-3300)]),'#7a2a38',[(pol([(20,-4060),(420,-3290),(120,-3290)]),'#30101c')],1,6,6);c.save();c.translate(0,-2850);relogio(c,*relo,R=250);emite(c,lambda c:_r(c,0,0,520,'#ffe0a0',.35),(-520,-520,520,520));c.restore();[forma(c,cur([(-60,y),(-60,y-190),(0,y-260),(60,y-190),(60,y)]),'#120c1c',(),1,4,0) for y in(-1900,-1200)]
def luaT(q,t,x=500,y=-6000,z=8500,e=2.6,**k): q.bb(x,y,z,e,lua_olho,t=t,**k)
MEIA=(359.5,354,354)
GT=[(-1500,3300,7,.3),(-820,3400,2,1.1),(-150,3300,5,2.7),(560,3400,4,.9),(1300,3300,1,3.),(-1150,2500,3,1.9),(-430,2600,6,4.),(330,2500,2,2.2),(1050,2550,7,.6),(-760,1750,4,3.3),(50,1800,1,5.1),(820,1750,3,1.5)]
def povo(q,t,anim=1.,quem=GT,**k):
    """multidão de branco; anim=0 = congelada"""
    for x,z,i,f in quem:
        a=t*anim+f*3;p=dict(k=i,t=a,pernas=-1,yaw=.3*math.sin(a*1.2),pit=-.35,gira=5*math.sin(a*1.7),oy=-.5,sorri=.9,boca=.35*(math.sin(a*3)>.3),ab=.92 if not anim else pis(a%2.7,1.3),resp=math.sin(a*3),maos=(((-330,-40-90*math.sin(a*4),-10),(330,-40+90*math.sin(a*4),10)) if int(f*10)%2 else ((-330,740,None),(330,-90-60*math.sin(a*4),12))));p.update({n:(v(i,a) if callable(v) else v) for n,v in k.items()});q.bb(x,-1500-26*anim*abs(math.sin(a*4.4)),z,1.,pessoa,**p)
def noite(q,k=1.): q.molha=.62;M.fil='#7f9cff';q.ceu=k;q.amb=(.10*k,.115*k,.23*k);q.neb=('#0e1436',9000.)
def chuva(q,t,n=170,v=1.,s=0,cor='#eaf2ff',Z=3200,g0=5.,alonga=1.1,gira=False):
    def f(c):
        r=np.random.default_rng(s);P=r.random((n,3));o=q.cam.o
        for j,(a,b,z) in enumerate(P):
            x=o[0]+((a+.05*math.sin(t*1.3+b*9))%1-.5)*3000;y=o[1]+((b+t*(.10+.05*a)*v)%1-.5)*3600;X,Y,Zc=q.cam.p((x,y,o[2]+q.cam.R[2,2]*(120+z*Z)));k=q.cam.f/Zc;g=g0*k;co=cor if isinstance(cor,str) else cor[j%len(cor)]
            if gira: w=abs(math.cos(t*5*(.6+a)+j))*1.6+.2;c.save();c.translate(X,Y);c.rotate(j*37+t*90*(a-.5));c.drawRect(skia.Rect.MakeXYWH(-g*w,-g*.8,2*g*w,1.6*g),_t(co,a=.9));c.restore()
            else: c.drawPath(oval(X,Y,g,g*alonga),_t(co,a=min(.85,.25+.5*z)))
    q.fx.append(f)
def po(q,t,n=50,cor='#ffd8a0',a=.4):
    def f(c):
        r=np.random.default_rng(3);P=r.random((n,3));o=q.cam.o
        for u,b,z in P: x=o[0]+((u+.02*math.sin(t+b*9))%1-.5)*2200;y=o[1]+((b+t*.012)%1-.5)*2400;X,Y,Z=q.cam.p((x,y,o[2]+150+z*1800));_r(c,X,Y,7*q.cam.f/Z,cor,a*(.4+.6*math.sin(t*2+u*40)**2))
    q.fx.append(f)
def brasas(q,t,n=70,cor=('#ff7a2a','#ffb040','#ff4a1a'),v=1.):
    """brasas subindo e rodando no vento"""
    def f(c):
        r=np.random.default_rng(8);P=r.random((n,4))
        for j,(a,b,z,w) in enumerate(P): y=1980-((b+t*v*(.10+.16*w))%1)*2050;x=(a*1300+t*60*(w-.3)+46*math.sin(t*1.9+j)+26*math.sin(t*4.3+j*2))%1200-60;e=(1.6+4.2*z**2);l=.55+.45*math.sin(t*9+j*3);_r(c,x,y,e*7,cor[j%3],.5*l);c.drawPath(oval(x,y,e*.8,e*1.3),_t('#ffe0a0',a=l))
    q.fx.append(f)
def papeis(q,t,n=13):
    """folhas de calendário queimadas voando"""
    def f(c):
        for j in range(n):
            z=.35+.9*((j*37)%n)/n;u=(t*(.16+.10*z)+j*.219)%1;x=-160+1400*u;y=(j*431)%1700+150+130*math.sin(t*1.7+j*2)-240*u;c.save();c.translate(x,y);c.rotate(j*50+t*110*(-1)**j);c.scale(.55*z*(.25+.75*abs(math.cos(t*2.6+j))),.55*z);p=pol([(-70,-60),(74,-52),(70,66),(30,92),(10,64),(-30,98),(-66,70)]);c.drawPath(p,_t('#0a0610',9));c.drawPath(p,_t('#a08c6c'));c.drawPath(pol([(-66,46),(-20,30),(30,52),(72,28),(70,66),(30,92),(10,64),(-30,98),(-66,70)]),_t('#2a1410'));[c.drawRect(skia.Rect.MakeXYWH(-50+k*27,-40+l*22,17,13),_t('#4a3430',a=.8)) for k in range(4) for l in range(3)];_r(c,0,80,46,'#ff6a20',.5+.3*math.sin(t*12+j));c.restore()
    q.fx.append(f)
def feixe(q,x0,x1,X0,X1,y1=1700,cor='#8ab0ff',a=.10):
    """facho de luz com poeira"""
    q.fx.append(lambda c:[c.drawPath(pol([(x0+k*18,-40),(x1-k*18,-40),(X1-k*46,y1),(X0+k*46,y1)]),skia.Paint(AntiAlias=True,BlendMode=KP,Shader=skia.GradientShader.MakeLinear([(0,0),(0,y1)],[C(cor,a),C(cor,0.)]))) for k in range(3)])
def fumo(q,t,y=1600,cor='#4a4a8a',a=.18,n=12,R=440):
    def f(c):
        s=skia.Surface(W//6,H//6);k=s.getCanvas();k.clear(0);k.scale(1/6,1/6);r=random.Random(5)
        for i in range(n): _r(k,(r.random()*1500+t*46*(1+r.random()))%1700-300,y+r.uniform(-160,260),R*r.uniform(.6,1.2),cor,a*(.6+.4*math.sin(t+i)),skia.BlendMode.kScreen)
        p=skia.Paint();p.setBlendMode(skia.BlendMode.kScreen);c.drawImageRect(s.makeImageSnapshot(),skia.Rect.MakeWH(W,H),skia.SamplingOptions(skia.FilterMode.kLinear),p)
    q.fx.append(f)
# ---------- depósito
def galpao(q,t,buraco=0.,porta=0.):
    q.molha=.22;q.ceu=.8 if buraco else 0.
    if not M.aux and not getattr(q,'fx_g',0) and q.c is not None: q.fx_g=1;M.fil='#86a8ff' if not buraco else '#a070ff'
    n=4200;q.plano('piso',(-1700,0,-900),(1,0,0),(0,0,1),3400,n,1.4)
    for x in(-1700,1700): q.plano('tijolo',(x,-3000,-900),(0,0,1),(0,1,0),n,3000,1.3)
    q.plano('tijolo',(-1700,-3000,3300),(1,0,0),(0,1,0),3400,3000,1.3)
    if buraco<=0: q.plano('madeira',(-1700,-3000,-900),(1,0,0),(0,0,1),3400,n,1.4)
    else:
        q.plano('madeira',(-1700,-3000,-900),(1,0,0),(0,0,1),3400,1300,1.4);q.plano('madeira',(-1700,-3000,2500),(1,0,0),(0,0,1),3400,800,1.4)
        for s in(-1,1): q.plano('madeira',(-1700 if s<0 else 900,-3000,400),(1,0,0),(0,0,1),800,2100,1.4)
    q.bb(900,-1900,3260,1.,janelao,t=t)
def janelao(c,t):
    forma(c,pol([(-330,-330),(330,-330),(330,330),(-330,330)]),'#22346e',(),1,6,2);[forma(c,pol(p),'#1a1220',(),1,4,2) for p in([(-14,-330),(14,-330),(14,330),(-14,330)],[(-330,-14),(330,-14),(330,14),(-330,14)])]
def caixaF(c,cor='#8a5c34',s=0,cheia=True):
    if cheia: [c.save() and None or (c.translate(x,-330),c.scale(.62,.62),c.rotate(g),rojao(c,0,0,False,co),c.restore()) for x,g,co in((-110,-8,'#c8202c'),(0,3,'#2a7a4a'),(105,9,'#b06a18'))]
    forma(c,pol([(-210,-330),(210,-330),(210,0),(-210,0)]),cor,[(pol([(70,-340),(230,-340),(230,10),(110,10)]),mistura(cor,'#0a0410',.6))],1,5,3);[traco(c,[(-206,y),(206,y)],mistura(cor,'#0a0410',.5),8,True) for y in(-220,-110)];forma(c,cur([(0,-250),(46,-190),(66,-120),(30,-64),(0,-54),(-30,-64),(-66,-120),(-30,-170)]),'#c02a1c',[(cur([(0,-170),(30,-120),(20,-70),(-20,-70),(-30,-120)]),'#f0b030')],1,3,0)
def pilha(q,s=0,x0=0,z0=2300,n=9):
    r=random.Random(s)
    for i in range(n): l=2 if i<4 else 1 if i<7 else 0;k=i-(0 if i<4 else 4 if i<7 else 7);l=2-l;q.bb(x0+(k-(1.5-l*.5))*450+r.uniform(-20,20),-l*338,z0+l*30,1.,caixaF,cor=('#8a5c34','#7a4a30','#96703c')[i%3],cheia=(l==2 or i==3))
# ---------- cenas
def heroi(t,d,T,a,b,mundo,lz=None,z=900,x=0,trem=0.,extra=None,**k):
    cm=cam(t,a,b,d,trem=trem);cm.foco=z-cm.o[2];q=Q(cm);noite(q);(lz or (lambda q:(q.lz((-560,-1500,250),QT,1.05*fg(t),1900),q.lz((620,-1900,500),AZL,1.3,2100))))(q);A=dict(k=0,medo=1.,suor=1.,resp=math.sin(t*6),yaw=.12*noi(t*1.4,2),pit=.05*noi(t*1.2,5),gira=3*noi(t*1.1,4),ab=pis(t,.55,2.1),ox=.5*noi(t*2.3,7),oy=.2*noi(t*2,3));A.update(k)
    def m(q): mundo(q);q.bb(x,-1500,z,1,pessoa,t=t,**A);extra and extra(q)
    return q,m,{}
def a1(t,d,T):
    q=Q(cam(t,(-900,-900,-1300,-10,-22,-5),(300,-2300,300,3,-17,3),d,vai=.45,vel=2.2));noite(q);q.cam.dof=0;luzes(q,T,1.);q.lz((0,-1500,-600),QT,.6,4600);fumo(q,t,1750,'#7a5aa0',.14)
    def m(q): show(q,T);luaT(q,t,iris=0,brilho=.5);cidade(q,t,relo=(358,350,T*6));povo(q,T,quem=GT[:9])
    chuva(q,T,90,1.3,2,CORES,3000,8,gira=True);return q,m,dict(flash=.6*pul(T,0,7))
def a2(t,d,T):
    q=Q(cam(t,(-900,-1350,-500,-20,-5,4),(700,-1420,-250,17,-5,-3),d,vai=.3));noite(q);luzes(q,T,1.);q.lz((q.cam.o[0],-1500,-300),QT,.5,3500)
    def m(q): show(q,T);cidade(q,t);povo(q,T)
    chuva(q,T,110,1.3,2,CORES,2400,8,gira=True);return q,m,{}
def fundoC(T,luz=lambda i,z:1.,**k): return lambda q:cidade(q,T,luz,**k)
def a3(t,d,T): q,m,p=heroi(t,d,T,(130,-1500,80,3,0,6),(30,-1512,420,0,0,-3),fundoC(T),lambda q:luzes(q,T,.42),medo=.55,suor=.5,ox=-.2+.6*sm(.5,.8,t),oy=-.6,pit=-.25,refl=refs(T),ab=pis(t,.35));chuva(q,T,40,1.3,2,CORES,900,6,gira=True);return q,m,p
def a4(t,d,T):
    e=WT('n0_0',17)-T+t;v=sm(e-.12,e+.12,t);cl=max([pul(t,x,3.2) for x in(.1,.85,1.5,2.1)]);q=Q(cam(t,(-200,-900,-600,-2,-24,4),(100,-1100,700,1,-26,-3),d,trem=.5*pul(t,e,3)));noite(q,.9);q.cam.dof=0;luzes(q,T,.8);q.lz((-900,-4500,5200),'#ff6a4a',2.4*cl,7000)
    def m(q): show(q,T,8600,.9);q.bb(150,-3900+400*(1-sm(0,d,t)),6000,1.45,virada,t=t,sil=.55,iris=v,ab=1.,py=.8*v,boca=.05+.25*v,brasa=v,brilho=.7+.6*v,maos=((-1250,700,-14,1.4,1.),(1250,500,14,1.4,1.)));cidade(q,t,estrela=False);povo(q,T,quem=GT[:5])
    return q,m,dict(flash=.5*pul(t,e,8),cromo=.7*pul(t,e,2.5))
def barraca(q,t):
    fio=[(x,-2350+240*math.cos((x+1800)/600*3.14)) for x in range(-1800,1801,300)]
    for i,(x,y) in enumerate(fio): q.bb(x,y,1900,1,lambda c,i=i:(forma(c,oval(0,0,34,42),'#ffd070',(),1,3,0),emite(c,lambda c:(_r(c,0,0,230,'#ffb850',.6*(.7+.3*math.sin(t*5+i))),c.drawPath(oval(0,0,24,30),_t('#fff2c8'))),(-230,-230,230,230))))
    q.bb(0,-2700,2000,1,lambda c:[forma(c,pol([(x,-260),(x+400,-260),(x+400,150),(x+200,230),(x,150)]),('#b8242c','#d8ccc0')[i%2],[(pol([(x+250,-260),(x+400,-260),(x+400,200),(x+290,200)]),('#4a0c1c','#6a6080')[i%2])],1,5,3) for i,x in enumerate(range(-1600,1600,400))])
def balcao(c):
    forma(c,pol([(-1300,-720),(1300,-720),(1300,0),(-1300,0)]),'#7a4a2a',[(pol([(-1300,-640),(1300,-640),(1300,-560),(-1300,-560)]),'#2a1420')],1,6,2);[traco(c,[(x,-640),(x+5,0)],'#3a2018',12,True) for x in range(-1200,1300,240)];forma(c,pol([(-1360,-790),(1360,-790),(1360,-700),(-1360,-700)]),'#a8703c',(),1,5,3)
LB=lambda q,t:(q.lz((-700,-2300,300),'#ffb860',1.5,3600),q.lz((900,-2000,200),'#ff7a50',.7,3000),q.lz((600,-3000,-200),AZL,.6,4000))
def b1(t,d,T):
    q=Q(cam(t,(-900,-1500,-700,-22,-2,-5),(420,-1450,-250,10,0,3),d,vai=.35));noite(q);LB(q,t);u=(t*1.1)%1
    def m(q):
        cidade(q,t,lado=False);barraca(q,t);[pilha(q,s,x,2300,7) for s,x in((1,-1300),(2,1300))];g=sm(.4,.9,t)-sm(1.2,1.6,t);q.bb(0,-1560,1750,1,pessoa,t=t,k=0,sorri=1.,yaw=.35*math.sin(t*2.2),gira=6*math.sin(t*3),resp=math.sin(t*4),ab=pis(t,.8),maos=((-360,330-200*g,-20),(360,120+240*g,10)),tipo=('punho','aberta'),oy=.3);q.bb(-370,-1190-200*g,1690,.8,rojao,rot=-8+16*math.sin(t*4),t=t);q.bb(0,0,1560,1,balcao);[q.bb(x,-790,1540,.8,caixaF,s=i) for i,x in enumerate((-900,850))]
        for i,(x,k) in enumerate(((-760,6),(640,4),(1180,3))): q.bb(x,-1480-20*abs(math.sin(t*5+i)),1050,1,costas,t=t+i,k=k,g=1.)
    po(q,t);return q,m,{}
def costas(c,t,k,g=0.,pernas=True):
    pl,cb,est,ro,_,lg=EST[k];A,S,E,Z=elenco._P[pl];RS=mistura(ro,'#4a5490',.62);u=math.sin(t*4)
    if pernas: [(membro(c,[(s*78,860),(s*82,1150),(s*80,1440)],[180,136,110],'#cfc4b0','#5a5478'),forma(c,cur([(s*80-50,1410),(s*80+50,1410),(s*80+58,1500),(s*80-58,1500)]),'#3a2620',(),1,3,0)) for s in(-1,1)]
    if g: membro(c,[(200,420),(330,240),(300,-60+60*u)],[100,86,70],A,S);palco._mao0(c,300,-90+60*u,8,'punho',(A,S,'#1d0e14'),.86,t,None,1)
    forma(c,cur([(-80,190),(-190,240),(-280,320),(-290,600),(-262,1000),(262,1000),(290,600),(280,320),(190,240),(80,190)]),ro,[(cur([(60,190),(400,250),(400,1050),(120,1050),(170,640)]),RS)],1,4,0);forma(c,pol([(-66,120),(66,120),(76,250),(-76,250)]),S,(),1,3,8);c.save();c.rotate(4*u);[forma(c,oval(s*150*lg,10,26,38),A,(),1,3,0) for s in(-1,1)];R=190 if est in(2,3) else 156;forma(c,cur([(0,-226),(R*.7,-180),(R,-60),(R*.9,90),(R*.6,300 if est==2 else 176),(0,330 if est==2 else 190),(-R*.6,300 if est==2 else 176),(-R*.9,90),(-R,-60),(-R*.7,-180)]),cb,[(cur([(40,-240),(240,-200),(240,300),(60,330),(110,40)]),mistura(cb,'#000000',.55))],1,4,0);[traco(c,[(x,-150),(x*1.2,-20),(x*1.1,100)],mistura(cb,'#9aa4d0',.25),6) for x in(-80,-20,50)];c.restore()
def b2(t,d,T):
    def nota(c):
        for i in range(7): c.save();c.rotate(-36+i*12+4*math.sin(t*9+i*.6));forma(c,pol([(-70,-330),(70,-330),(70,-30),(-70,-30)]),('#5a9a62','#7aae5a','#4a8a7a')[i%3],[(pol([(20,-340),(80,-340),(80,0),(30,0)]),'#1c3a34')],1,3,3);c.drawPath(oval(0,-180,34,44),tin('#2a5a3a',7,a=.8));c.restore()
        palco._mao0(c,0,0,0,'punho',elenco._P[0][:2]+('#1d0e14',),1.2,t,None,1)
    q,m,p=heroi(t,d,T,(-200,-1470,60,-10,2,-7),(60,-1490,330,3,0,4),lambda q:(cidade(q,t,lado=False),barraca(q,t)),lambda q:LB(q,t),medo=0.,suor=0.,sorri=1.,ab=.62*pis(t,1.2),ox=.6*math.sin(t*2),oy=.4,pit=.1,gira=-7+5*math.sin(t*2.4),boca=.15*abs(math.sin(t*7)),extra=lambda q:q.bb(250,-1190-12*math.sin(t*8),760,.62,nota,rot=10));return q,m,p
def mesaF(q,t,tx='madeira'): q.plano(tx,(-1600,0,-300),(1,0,0),(0,0,1),3200,2600,1.3)
def b3(t,d,T):
    """tira a pólvora preta de dentro do rojão"""
    cm=cam(t,(-420,-900,-250,-16,10,8),(120,-760,60,4,10,-4),d);cm.foco=700;q=Q(cm);noite(q,.7);q.lz((-300,-1500,100),QT,2.6*fg(t),2600);q.lz((700,-1300,700),AZL,2.2,2400);g=26*sm(.1,.7,t)
    def mm(q):
        q.plano('tijolo',(-2200,-2600,1900),(1,0,0),(0,1,0),4400,2600,1.4);mesaF(q,t);pilha(q,3,-700,1500,7);pilha(q,4,900,1600,7)
        q.bb(230,-20,800,1,lambda c:forma(c,cur([(-260,20),(-150,-70-60*sm(.4,d,t)),(0,-110-70*sm(.4,d,t)),(150,-60-60*sm(.4,d,t)),(270,20)]),'#4a4460',[(cur([(30,-200),(300,-60),(300,40),(60,40)]),'#241e34')],1,4,0))
        def rj(c): c.save();c.rotate(98+g);c.scale(1.1,1.1);c.translate(0,150);rojao(c,t,0);c.restore();[palco._mao0(c,x,y,a,'punho',elenco._P[0][:2]+('#1d0e14',),1.35,t,None,s) for x,y,a,s in((-190,-40,70,1),)];membro(c,[(-900,260),(-560,120),(-270,-20)],[150,130,100],elenco._P[0][0],elenco._P[0][1])
        q.bb(-60,-420+8*math.sin(t*20),780,1,rj)
        q.bb(230,-360,770,1,lambda c:[c.drawPath(oval(-20+46*RA[i%60][0]*(.4+(t*2.2+i*.137)%1),340*((t*2.2+i*.137)%1)**2+30*RA[i%60][1],7+i%5,9+i%5),tin(('#2a2438','#5a5272')[i%2])) for i in range(60) if t>.35])
    po(q,t);return q,mm,{}
def b4(t,d,T):
    """areia entrando no tubo"""
    cm=cam(t,(300,-1000,-200,12,8,-6),(-40,-900,130,0,6,4),d);cm.foco=690;q=Q(cm);noite(q,.7);q.lz((-420,-1500,200),QT,1.7*fg(t),2300);q.lz((700,-1300,900),AZL,1.2,2000);AR='#e8c47a'
    def mm(q):
        q.plano('tijolo',(-2200,-2600,1900),(1,0,0),(0,1,0),4400,2600,1.4);mesaF(q,t);pilha(q,3,-900,1500,7);pilha(q,4,1000,1600,7)
        def tb(c): forma(c,pol([(-150,-520),(150,-520),(150,0),(-150,0)]),'#c8202c',[(pol([(50,-530),(170,-530),(170,10),(60,10)]),'#4a0a1c')],1,5,3);[forma(c,pol([(-150,y),(150,y-70),(150,y-10),(-150,y+60)]),'#f0c040',(),None,1,0) for y in(-380,-230,-80)];forma(c,oval(0,-520,150,44),'#2a0c14',(),1,5,0);forma(c,oval(0,-512+18*(1-t/d),118,30),AR,(),None,1,0);forma(c,cur([(-330,30),(-200,-20),(0,-36),(220,-16),(340,30)]),AR,[(cur([(40,-60),(360,-10),(360,40),(80,40)]),'#8a6440')],1,4,0)
        q.bb(0,0,800,1,tb)
        def mao(c): membro(c,[(720,-560),(420,-330),(130,-90)],[170,150,110],elenco._P[0][0],elenco._P[0][1]);palco._mao0(c,40,-20,-128,'punho',elenco._P[0][:2]+('#1d0e14',),1.7,t,None,1)
        q.bb(10+10*math.sin(t*5),-1010,770,1,mao)
        def ar(c):
            forma(c,pol(tubo(cat([(0,-420),(6*math.sin(t*20),-250),(0,20)],7),[26,40,60])),AR,[(pol([(8,-430),(60,-430),(60,30),(10,30)]),'#a87c48')],None,1,0)
            if not M.aux: [c.drawPath(oval(70*math.sin(i*7.3+t),-420+440*((t*1.9+i*.0713)%1)**1.6,3+i%4,4+i%4),tin(('#fff0c0',AR,'#b08850')[i%3])) for i in range(70)]
        q.bb(0,-540,765,1,ar)
    po(q,t,70);return q,mm,{}
RA=[(random.Random(j).uniform(-1,1),random.Random(j+99).uniform(-1,1),random.Random(j+55).random()) for j in range(60)]
def c1(t,d,T):
    q=Q(cam(t,(600,-1000,-600,14,-9,5),(-300,-1250,-300,-6,-7,-4),d));noite(q);q.lz((-300,-2600,-200),'#ffb870',1.4,5200);q.lz((900,-3200,200),AZL,.9,5200)
    def m(q): cidade(q,t,relo=(359.4,353.5,330+6*max(0,T-15.7)));povo(q,T,boca=lambda i,a:.25+.6*BL(T,'c'),maos=lambda i,a:((-330,-150-60*math.sin(T*7),-10),(330,-150-60*math.sin(T*7),10)))
    chuva(q,T,60,1.,2,CORES,2400,7,gira=True);return q,m,{}
def c2(t,d,T):
    q=Q(cam(t,(-120,-1500,100,-5,0,-6),(0,-1500,420,0,0,2),d,trem=.12*pul((T-15.7)%.8,0,7)));noite(q);q.cam.dof=0;q.lz((-500,-2000,200),QT,1.2,2600);s=int((T-15.7)/.8)
    def m(q): q.plano('tijolo',(-3000,-4000,1500),(1,0,0),(0,1,0),6000,6000,1.4);q.bb(0,-1500,1250,1.35,lambda c:relogio(c,359.6,354.5,336+6*(s+min(1,((T-15.7)%.8)*12)),1.6*math.sin(t*50)*pul((T-15.7)%.8,.08,9)))
    return q,m,{}
def rojoes(q,t,z=1100,on=True,y=-360,n=6,sobe_=0.,ap=0.):
    for i in range(n):
        x=(i-(n-1)/2)*330;u=max(0,sobe_-.07*i);Y=y-3600*u*u*1.4
        q.bb(x,Y,z+(i%2)*240,1.,rojao,t=t,pavio=max(.05,1-t*.6),aceso=on and u<=0,cor=('#c8202c','#2a7a4a','#b06a18','#3a4ab0')[i%4],s=i)
        u>0 and q.bb(x,Y,z+(i%2)*240,1,lambda c:emite(c,lambda c:(_r(c,0,30,260,'#ff9a3a',.9),c.drawPath(pol(tubo(cat([(0,0),(12*math.sin(t*60),170),(0,420)],5),[60,40,2])),_t('#ffd070',a=.9)),c.drawPath(pol(tubo(cat([(0,0),(0,240)],3),[26,2])),_t('#ffffff')))))
def c3(t,d,T):
    q=Q(cam(t,(-700,-420,-100,-22,-3,7),(260,-500,60,10,-5,-4),d,vai=.3));q.cam.foco=1150;noite(q);q.lz((0,-250,700),'#ff9a40',1.7*fg(t),1700);q.lz((-400,-1800,-100),AZL,1.,3200)
    def m(q): cidade(q,t);povo(q,T,quem=GT[:9]);rojoes(q,t)
    return q,m,{}
def c4(t,d,T): q,m,p=heroi(t,d,T,(80,-1500,250,3,0,5),(0,-1510,560,0,0,-3),fundoC(T),lambda q:(q.lz((-500,-1100,300),'#ff9a40',1.1*fg(t),1900),q.lz((600,-1900,500),AZL,1.1,2100)),medo=.8,ab=pis(t,.25),ox=.7*math.sin(t*9),sorri=.2);return q,m,p
def d1(t,d,T):
    q=Q(cam(t,(0,-600,-500,0,-8,-3),(0,-1300,-250,0,-34,3),d,vai=.75,vel=3.,trem=.3*pul(t,.2,2)));q.cam.dof=0;noite(q);q.lz((0,-500,300),'#ffa040',2.4*pul(t,.15,2),3400);q.lz((600,-2600,-200),AZL,.8,5200)
    def m(q):
        luaT(q,t,iris=0,brilho=.6);cidade(q,t);povo(q,T,quem=GT[:5]);rojoes(q,t,sobe_=max(0,t-.12),n=7)
        for i in range(7):
            u=t-.95-.07*i;x=(i-3)*640;y=-5600-300*math.sin(i*2)
            if u>0: q.bb(x,y,6500,1,lambda c,u=u,i=i:emite(c,lambda c:(_r(c,0,0,500*(.4+u),'#c8a878',.55*max(0,1-u*1.2)),[c.drawPath(oval(520*RA[j][0]*u**.6,1500*u*u*(.4+RA[j][2])+420*RA[j][1]*u**.6,13+9*RA[j][2],16+11*RA[j][2]),_t('#e8c68c',a=max(0,.95-u*.45))) for j in range(60)])))
    return q,m,{}
def d2(t,d,T):
    s=1-sm(.5,1.4,t);q=Q(cam(t,(-500,-1450,-250,-13,-3,-3),(450,-1500,-50,12,-2,2),d,vai=.15));noite(q);q.lz((-600,-2500,-100),AZL,1.1,5200);q.lz((500,-1700,-200),QT,.75,3400)
    def m(q): cidade(q,t);povo(q,T,anim=.35,sorri=lambda i,a:.9*s,boca=lambda i,a:.1+.25*(1-s),medo=.6*(1-s),pit=-.45,oy=-.8,maos=lambda i,a:((-315,120+620*(1-s),None),(315,60+680*(1-s),None)))
    chuva(q,T,230,6.,4,'#e8c484',2600,4.5,1.8);return q,m,{}
def apagado(i,z): return .0
def d3(t,d,T):
    q=Q(cam(t,(0,-900,-900,0,-16,0),(0,-1500,-500,0,-24,1.5),d,vai=.1));q.cam.dof=0;noite(q,.8);q.lz((400,-5000,-600),AZL,1.2,9000);k=1-sm(.4,1.5,t)
    def m(q): luaT(q,t,iris=0,brilho=.8);cidade(q,t,lambda i,z:.25+.75*k,relo=MEIA);povo(q,3.,anim=0,quem=GT[:9],sorri=0.,boca=.12)
    return q,m,{}
LN=lambda q,t:(q.lz((-520,-1900,200),'#8aa8ff',1.35,2300),q.lz((560,-1100,500),'#ffb060',.55*fg(t),1700))
GELO=[g for g in GT if abs(g[0])>300]
def gelo(q,t,luz=lambda i,z:.3,quem=GELO): cidade(q,t,luz,relo=MEIA);povo(q,3.,anim=0,quem=quem,sorri=0.,boca=.12)
def e1(t,d,T): q,m,p=heroi(t,d,T,(-220,-1470,40,-9,1,-5),(-40,-1500,400,-1,0,3),lambda q:gelo(q,t),lambda q:LN(q,t),boca=BL(T,'s'),oy=.5-1.1*sm(.8,1.,t),yaw=-.2+.3*sm(.8,1.2,t),pit=.2-.25*sm(.8,1.1,t),ab=pis(t,.75));return q,m,p
def e2(t,d,T):
    q=Q(cam(t,(150,-1500,300,6,0,8),(0,-1500,640,0,0,-3),d));noite(q);q.cam.dof=0;q.lz((-500,-2000,200),'#9ab4ff',.8,2600);tq=pul(t%.62,.0,6)
    def m(q): q.plano('tijolo',(-3000,-4000,1500),(1,0,0),(0,1,0),6000,6000,1.4);q.bb(0,-1500,1250,1.35,lambda c:relogio(c,*MEIA,4.5*tq*math.cos(t*46)))
    return q,m,dict(cromo=.25*tq)
def e3(t,d,T): q,m,p=heroi(t,d,T,(60,-1510,420,3,0,-5),(-30,-1510,610,0,0,3),lambda q:gelo(q,t),lambda q:LN(q,t),boca=BL(T,'s')*1.2,ox=.9*math.sin(t*6),oy=-.2,trem=.12);return q,m,p
def e4(t,d,T):
    q=Q(cam(t,(-1100,-1450,-150,-14,1,3),(900,-1500,0,15,-1,-3),d,vai=.08));noite(q);q.lz((q.cam.o[0]-300,-2600,-100),'#8aa8ff',1.5,4600);x=-700+1300*t/d
    def m(q):
        gelo(q,t,quem=[g for g in GT if g[1]>2000]);q.bb(x,-1500-14*abs(math.sin(t*6)),1750,1,pessoa,t=t,k=0,medo=.9,suor=1.,yaw=.5*math.sin(t*2.6),ox=.7*math.sin(t*3.4),pernas=t*1.5,gira=4*math.sin(t*4),resp=math.sin(t*6),maos=((-250,400,-10),(260,380,10)))
        for x1,k in((-1000,6),(1080,2)): q.bb(x1,-1500,1250,1,pessoa,t=2.,k=k,pernas=-1,sorri=.2,boca=.3,pit=-.3,oy=-.7,maos=((-300,60,-12),(300,20,12)))
        def taca(c):
            forma(c,pol([(-60,-230),(60,-230),(34,-60),(8,-30),(8,100),(50,120),(-50,120),(-8,100),(-8,-30),(-34,-60)]),'#b8c8e0',(),1,4,8);[emite(c,lambda c,a=a,l=l:(c.drawPath(oval(math.cos(a)*l,-260+math.sin(a)*l*.8,15,20),_t('#ffd070')),c.drawPath(oval(math.cos(a)*l-4,-266+math.sin(a)*l*.8,4,5),_t('#ffffff')))) for a,l in[(-1.5+.35*i,110+37*(i%4)) for i in range(-4,5)]]
        q.bb(150,-1560,1150,.8,taca,rot=24)
    po(q,t,90,'#9ab0ff');return q,m,{}
def f1(t,d,T):
    e=WT('n5_1',3)-T+t;ab=1-max(0,1-abs(t-e-.12)/.13);q=Q(cam(t,(0,-1300,-600,0,-20,-3),(120,-1500,500,1,-30,3),d,vai=.2));q.cam.dof=0;noite(q,.7);q.lz((400,-5000,-600),AZL,1.3*ab,9000)
    def m(q): luaT(q,t,400,-6300,8500,3.2,iris=0,ab=ab,brilho=1.1);cidade(q,t,lambda i,z:.22*ab,estrela=ab>.4,relo=MEIA);q.bb(-120,-1500,1900,1,costas,t=t*.4,k=0)
    return q,m,dict(fade=.55*(1-ab))
def f2(t,d,T): q,m,p=heroi(t,d,T,(110,-1530,560,3,0,-6),(66,-1522,690,1,0,3),lambda q:cidade(q,t,apagado),lambda q:LN(q,t),ox=0.,oy=-.45,pit=0.,gira=0.,ab=1.,luaolho=sm(.25,.6,t));return q,m,p
def f3(t,d,T):
    e=WT('n5_1',12)-T+t;v=sm(e-.1,e+.1,t);q=Q(cam(t,(0,-1500,0,0,0,-4),(0,-1500,500+700*v,0,0,4),d,vai=.1,trem=.9*pul(t,e,2.6)));q.cam.dof=0;noite(q,.6);q.neb=('#0a0e28',9000.);q.lz((-600,-2600,300),AZL,1.2,5000)
    def m(q): q.bb(0,-1500,2800,2.5,virada,t=t,iris=v,ab=1-.9*max(0,1-abs(t-e+.14)/.10),px=.9*math.sin(t*9)*v*(t<e+.5),py=.8*sm(e+.45,e+.6,t),fen=.30-.18*sm(e,e+.3,t),sil=1-.45*v,corpo=False,boca=.02,brasa=0.,brilho=.8+.5*v)
    return q,m,dict(cromo=.9*pul(t,e,2.4),flash=.25*pul(t,e,9))
LV=lambda q,t,g=1.:(setattr(M,'fil','#ff6a3a'),brasas(q,t),papeis(q,t),q.lz((-900,-900,q.cam.o[2]+300),LUZ,1.5*g*fg(t),5200),q.lz((1100,-3600,q.cam.o[2]+100),AZL,1.7*g,7000))
def erguer(q,t,u,x=0,z=6000,e=1.6,**k): q.bb(x,-1100-3750*u,z,e,virada,t=t,**k)
def g1(t,d,T):
    u=1-(1-min(1,t/1.5))**2.4;q=Q(cam(t,(-500,-700,-900,-7,-14,6),(200,-900,-300,2,-24,-4),d,trem=.7*pul(t,.1,1.3)));q.cam.dof=0;noite(q,.8);q.neb=('#141a44',12000.);q.lz((-2600,-1200,4600),LUZ,3.2,8000);q.lz((2400,-7000,4000),AZL,3.,9000)
    def m(q):
        erguer(q,t,u,boca=.1+.75*sm(1.2,1.6,t),gira=-9+12*u+2*math.sin(t*7)*sm(1.2,1.5,t),py=.7,maos=((-1000,900-500*u,-22,1.5,1.),(1000,1000-500*u,22,1.5,1.)));cidade(q,t,lambda i,z:.25*(math.sin(t*31+i*5)>0),estrela=False);povo(q,3.,anim=0,quem=GT[:5],sorri=0.);q.bb(60,-1500,1700,1,costas,t=t*3,k=0)
        for i in range(24): f=(t*.9+i*.13)%1.4;q.bb(-2600+i*230,-1800-900*math.sin(i)+3000*f*f,4850,1,lambda c,i=i:forma(c,pol([(-50,-40),(40,-60),(66,30),(-20,56)]),'#2a2446',(),1,4,3),rot=i*40+t*200)
    fumo(q,t,1700,'#6a4a7a',.2);brasas(q,t);papeis(q,t);M.fil='#ff7a4a';return q,m,dict(cromo=.4*pul(t,1.3,2))
def dem(t,d,T,a,b,fundo=None,z=1500,e=1.,x=0,trem=0.,y=-1500,extra=None,g=1.,**k):
    q=Q(cam(t,a,b,d,trem=trem));q.cam.dof=0;noite(q,.6);q.neb=('#0e1438',9000.);LV(q,t,g);A=dict(gira=5*noi(t*.9,2)+4*(noi(t*6,8)>.7),yaw=.3*noi(t*1.1,1),px=.6*noi(t*1.7,4),boca=.15);A.update(k)
    def m(q): (fundo or (lambda q:cidade(q,t,apagado)))(q);q.bb(x,y,z,e,virada,t=t,**A);extra and extra(q)
    fumo(q,t,1700,'#6a3a5a',.16);return q,m,{}
def g2(t,d,T):
    """engole o relógio da torre"""
    u=sm(.2,1.0,t);v=sm(1.0,1.3,t)
    def eng(c,y): u<1 and v<1 and (c.save(),c.translate(0,y+260*(1-u)-10),c.rotate(60*(1-u)+20*math.sin(t*9)),c.scale(.9-.35*u,.9-.35*u),relogio(c,*MEIA,6*math.sin(t*40),R=230),c.restore())
    q,m,p=dem(t,d,T,(-260,-1100,-200,-6,-3,-7),(90,-1080,330,2,-1,5),z=1700,trem=.5*pul(t,1.12,4),boca=.95*(1-sm(1.02,1.14,t))+.12*abs(math.sin(t*14))*(t>1.2),engole=eng,py=.8,corpo=True,extra=lambda q:t<1.05 and q.bb(-230,-560+260*(1-u),1560,1.3,lambda c:garra(c,0,0,18,1.2,.8,t,'#43345a','#1c1228',.6*u,1)));return q,m,p
def g3(t,d,T):
    e=WT('n6_1',13)-T+t;q=Q(cam(t,(500,-1200,-500,12,-8,5),(-100,-1000,-100,-1,-14,-4),d));q.cam.dof=0;noite(q,.8);q.neb=('#141a44',12000.);q.lz((-1200,-2600,-100),'#ffb050',1.2,5200);q.lz((1400,-5000,2600),AZL,2.4,7000);q.lz((-2200,-1500,4200),LUZ,2.4,7000);w=sm(e,e+.4,t)
    def m(q):
        erguer(q,t,.80,z=5600,e=1.6,boca=.3,py=.9,px=-.9+.9*w,gira=-14+12*w,maos=((-900,700,-10,1.4,1.),(900,900,14,1.4,1.)));cidade(q,t,apagado,estrela=False);povo(q,3.,anim=0,sorri=0.,quem=[g for g in GELO if g[1]>2000])
        q.bb(20,-1500,1600,1,pessoa,t=t,k=0,medo=1.,suor=1.,pernas=-1,grito=.25*w,yaw=.2,oy=-.7,resp=math.sin(t*8),maos=((-220,330,10),(220,330,-10)))
    M.fil='#ff7a4a';brasas(q,t,60);papeis(q,t,9);return q,m,{}
def k1(t,d,T): b=BL(T,'k');q,m,p=dem(t,d,T,(120,-1300,-250,3,-1,6),(-30,-1260,260,0,-1,-5),z=1500,boca=.10+.5*b,py=.55,px=.25*math.sin(t*1.7),ab=1-.9*max(0,1-abs(t-2.1)/.11),gira=5*noi(t*.8,3)+4*b,yaw=.3*math.sin(t*1.2),maos=((-620,880,-14,.62,1.),(640,820,18,.62,1.)));return q,m,dict(cromo=.12*b)
def rua(q,t,desl,luz=lambda z:1.,n=8,fim=8200):
    """rua entre prédios que passa correndo"""
    for i in sorted(range(n),key=lambda i:-((i*1100-desl)%(n*1100))):
        z=(i*1100-desl)%(n*1100)-300
        for s in(-1,1): q.plano('tijolo',(s*1500,-3800-500*((i*7+s)%3),z),(0,0,1),(0,1,0),1000,3800+500*((i*7+s)%3),1.6);l=luz(z);[q.plano(None,(s*1488,-3300+j*800,z+150+k*430),(0,0,1),(0,1,0),240,430,1,'#ffc864' if l>.3 and (i+j+k)%2 else '#0c0a18') for j in range(4) for k in range(2)]
        l=luz(z);z>200 and q.bb(1180*(-1)**i,0,z+500,1,poste,t=t,l=l)
    q.plano('piso',(-1500,0,-600),(1,0,0),(0,0,1),3000,fim+600,2.);q.plano(None,(-1500,-1,-600),(1,0,0),(0,0,1),3000,fim+600,1,'#1a1c3c',.7)
CORRE=lambda t,k=2.9:dict(pernas=t*k,gira=7*math.sin(t*k*6.28),resp=math.sin(t*12),maos=((-210,360+170*math.sin(t*k*6.28),-8),(210,360-170*math.sin(t*k*6.28),8)),tipo=('punho','punho'),medo=1.,suor=1.)
def h1(t,d,T):
    fr=7600-6800*sm(.1,1.6,t);q=Q(cam(t,(-300,-1000,-500,-8,-4,-6),(260,-1150,-350,6,-6,5),d,vai=.3,trem=.35));q.cam.dof=.5;noite(q,.8);q.neb=('#141a44',15000.);q.lz((-300,-1900,-200),'#ffb860',1.5,2800);q.lz((0,-2600,3600),LUZ,3.2,6500)
    def m(q): rua(q,t,-t*2600,lambda z:1.*(z<fr));q.bb(0,-4500,6700,1.9,virada,t=t,boca=.5+.2*math.sin(t*9),py=.8,gira=8*math.sin(t*5),maos=((-900,1000,-20,1.3,1.),(900,900,20,1.3,1.)));q.bb(30*math.sin(t*9),-1500-70*abs(math.sin(t*18.2)),1350,1,pessoa,t=t,k=0,grito=.5,ox=.6*math.sin(t*5),yaw=.4*math.sin(t*3),**CORRE(t))
    M.fil='#ff8a4a';brasas(q,t,60);papeis(q,t,9);return q,m,{}
def h2(t,d,T):
    u=sm(.25,.62,t);q=Q(cam(t,(-200,-1700,-900,-5,3,5),(200,-1500,-600,4,0,-6),d,trem=.3+1.2*pul(t,.62,4)));q.cam.dof=.4;noite(q,.8);q.lz((400,-2600,-300),'#8aa8ff',1.6,4200);q.lz((-900,-900,600),LUZ,1.3,2600)
    def m(q):
        rua(q,t,t*2600,lambda z:.9*(z>1500));q.bb(60*math.sin(t*7),-1500-70*abs(math.sin(t*18.2)),2100,1,costasC,t=t)
        q.bb(-250,-3600+2500*u,1450,1.,lambda c:(membro(c,[(-500,-2600),(-260,-1300),(0,120)],[260,230,200],CV,CVS),garra(c,0,60,178,4.2,1.1,t,'#43345a','#1c1228',.25,1)))
        if t>.6: [q.bb(-300+math.cos(i*.9)*900*(t-.6)*2,-100-(1500*(t-.6)-2600*(t-.6)**2)*(.5+.5*math.sin(i*3)**2),1350,1,lambda c,i=i:forma(c,pol([(-60,-40),(50,-60),(70,40),(-30,60)]),'#3a3658',(),1,4,3),rot=i*50+t*300) for i in range(16)]
    fumo(q,t,1700,'#8a7aa0',.4*pul(t,.6,1.5)+.1);return q,m,{}
def costasC(c,t):
    f=t*2.9*6.283;[membro(c,[(s*78,860),(s*100,1140-130*max(0,math.sin(f+(0 if s>0 else 3.14)))),(s*80,1440-250*max(0,math.sin(f+(0 if s>0 else 3.14))))],[180,136,104],'#cfc4b0','#5a5478') for s in(-1,1)]
    for s in(-1,1): membro(c,[(s*250,400),(s*350,620),(s*230,560-190*s*math.sin(f))],[110,92,70],'#cfcbd0','#6a6a98')
    costas(c,t*3,0,0.,False)
def h3(t,d,T): q,m,p=heroi(t,d,T,(-140,-1480,150,-6,0,8),(70,-1500,360,3,0,-6),lambda q:(setattr(q,'neb',('#141a44',14000.)),rua(q,t,-t*2600,lambda z:.6*(z<2500)),q.lz((0,-2000,2600),LUZ,3.,5500),q.bb(500,-2900,5000,1.3,virada,t=t,boca=.6,py=.6,gira=9*math.sin(t*6))),lambda q:(q.lz((-520,-1300,250),'#ffb060',1.2,1900),q.lz((620,-1700,600),AZL,1.5,2100)),trem=.5,grito=.25+.35*abs(math.sin(t*6)),pit=.1*math.sin(t*18),x=26*math.sin(t*18));return q,m,p
def h4(t,d,T):
    u=sm(.35,.5,t);q=Q(cam(t,(-500,-1300,-300,-14,-1,5),(150,-1350,150,3,0,-3),d,trem=.6*pul(t,.4,4)+.6*pul(t,1.12,5)));noite(q,.45);q.lz((0,-1500,3500),'#8ab0ff',3.4*u*(1-.85*sm(1.05,1.12,t)),4200);q.lz((-300,-1700,-100),AZL,1.9,4600);q.lz((500,-1200,900),'#ffb060',.9,3000)
    def m(q):
        galpao(q,t);pilha(q,1,-1050,2300,9);pilha(q,2,1150,2200,9)
        def pt(c):
            w=360*u*(1-sm(1.05,1.12,t));forma(c,pol([(-430,-2150),(430,-2150),(430,0),(-430,0)]),'#241a2e',(),1,6,2);forma(c,pol([(-380,-2090),(380,-2090),(380,0),(-380,0)]),'#5a7ad0' if w>5 else '#0a0814',(),None,1,0);w>5 and emite(c,lambda c:_r(c,0,-1100,1500,'#8ab0ff',.4));[forma(c,pol([(s*w,-2090),(s*380,-2090),(s*380,0),(s*w,0)]) if w<370 else pol([(0,0),(1,0),(1,1)]),'#6a4630',[(pol([(s*(w+250),-2090),(s*400,-2090),(s*400,0),(s*(w+270),0)]),'#24121c')],1,5,2) for s in(-1,1)]
        q.bb(0,0,3250,1,pt);t>.42 and q.bb(0,-1500-50*abs(math.sin(t*18)),3150-1500*sm(.42,d,t),1,pessoa,t=t,k=0,grito=.2,yaw=.5*math.sin(t*4),ox=.7*math.sin(t*6),**CORRE(t))
    po(q,t,70,'#9ab0ff');return q,m,{}
def i1(t,d,T):
    g=sm(.55,.85,t);q=Q(cam(t,(600,-1200,-250,16,2,-6),(-60,-1100,150,-2,2,3),d));noite(q,.45);q.lz((-500,-2200,300),'#8aa8ff',1.7,3000);q.lz((100,-900,500),'#ffb060',1.0*g,1500)
    def m(q):
        galpao(q,t);pilha(q,1,-1100,2300,9);pilha(q,2,1150,2200,9);y=-1500+150*(1-g);q.bb(0,y,1100,1,pessoa,t=t,k=0,pernas=-1,medo=1.,suor=1.,pit=.35*(1-g),oy=.7-1.1*g,ab=pis(t,.7),resp=math.sin(t*9),maos=((-160+40*math.sin(t*15)*(1-g),560-240*g,20),(170,600-250*g-40*math.sin(t*15)*(1-g),-20)),tipo=('punho','punho'));g>.05 and q.bb(0,y+660-190*g,1040,.75,rojao,t=t,rot=12*math.sin(t*5));q.bb(0,40,1000,1.5,caixaF,cheia=False)
    feixe(q,40,260,300,900,1800);po(q,t,70,'#9ab0ff');return q,m,{}
def fosforo(c,t,fogo_=0.,x=0,y=0): forma(c,pol(tubo(cat([(x,y),(x-60,y-190)],3),[16,14])),'#d8b078',(),1,3,2);forma(c,oval(x-64,y-200,17,22),'#a01c1c',(),1,3,0);fogo_>.02 and emite(c,lambda c:(_r(c,x-64,y-250,480*fogo_,'#ff9030',.75),c.drawPath(cur([(x-64,y-250-130*fogo_*fg(t)),(x-34,y-240),(x-44,y-196),(x-84,y-196),(x-96,y-240)]),_t('#ffb040',a=fogo_)),c.drawPath(cur([(x-64,y-250-50*fogo_),(x-52,y-226),(x-64,y-200),(x-78,y-226)]),_t('#fff8e0',a=fogo_))))
def maosF(q,t,l,risca,z=760,y=-900,pav=1.,ac=False):
    PM=elenco._P[0][:2]+('#1d0e14',)
    q.bb(-90,y+120,z,1.,rojao,t=t,pavio=pav,aceso=ac);q.bb(-90,y+60,z-20,1,lambda c:(membro(c,[(-820,420),(-480,250),(-100,20)],[150,130,100],*PM[:2]),palco._mao0(c,-20,0,72,'punho',PM,1.35,t,None,1)))
    tr=9*math.sin(t*43)+6*math.sin(t*31);q.bb(300+tr-60*risca,y+330+tr*.6-70*risca,z-30,1,lambda c:(fosforo(c,t,l,-60,-60),membro(c,[(760,420),(440,250),(80,30)],[150,130,100],*PM[:2]),palco._mao0(c,0,0,-60,'punho',PM,1.35,t,None,-1)))
def i2(t,d,T):
    r=max(pul(t,.45,7),pul(t,1.15,7))*(t>.45);l=.9*max(pul(t,.5,9),pul(t,1.2,9));cm=cam(t,(-200,-1000,-60,-8,4,-6),(60,-880,120,2,3,4),d);cm.foco=700;q=Q(cm);noite(q,.4);q.lz((200,-900,500),'#ff9a40',2.8*l,1700);q.lz((-500,-2000,300),'#8aa8ff',1.35,2700)
    def m(q): galpao(q,t);pilha(q,1,-800,2000,9);pilha(q,2,900,1900,9);maosF(q,t,l,sm(.35,.5,t)-sm(.5,.8,t)+sm(1.05,1.2,t)-sm(1.2,1.5,t))
    return q,m,{}
def i3(t,d,T): l=max(pul(t,.3,6),pul(t,.95,6));q,m,p=heroi(t,d,T,(90,-1470,260,3,2,6),(0,-1500,520,0,0,-4),lambda q:(galpao(q,t),pilha(q,1,-800,2300,9)),lambda q:(q.lz((-60,-1050,560),'#ff9a40',2.2*l,1300),q.lz((-520,-1900,200),'#8aa8ff',1.2,2300)),boca=BL(T,'s')*1.1,oy=.7,pit=.15,ab=pis(t,1.2)*(1-.3*l));return q,m,p
def i4(t,d,T):
    u=sm(0,d,t);q=Q(cam(t,(-300,-1450,-250,-8,-1,-3),(100,-1500,-50,2,-3,3),d,vai=.1));noite(q,.4);q.cam.dof=.3;q.lz((-500,-1900,-100),'#8aa8ff',1.1,3000);q.lz((900,-1900,2900),'#ffb040',1.3,2200)
    def m(q):
        galpao(q,t);q.bb(900,-1900,3230,1.,lambda c:(c.save(),c.clipRect(skia.Rect.MakeLTRB(-320,-320,320,320)),c.translate(600-760*sm(.1,.8,t),40),c.scale(1.35,1.35),forma(c,pol([(-600,-600),(600,-600),(600,600),(-600,600)]),CVS,(),None,1,0),lua_olho(c,t,1-.9*max(0,1-abs(t-1.0)/.09),1.,-.6*sm(.8,.95,t),.5,.15,210,1.),c.restore(),[forma(c,pol(p),'#1a1220',(),1,4,2) for p in([(-14,-330),(14,-330),(14,330),(-14,330)],[(-330,-14),(330,-14),(330,14),(-330,14)])]));pilha(q,1,-1150,2500,9);q.bb(-120,-1390,1250,1,pessoa,t=t,k=0,pernas=-1,medo=1.,suor=1.,oy=.8-1.*sm(.85,1.,t),pit=.25*(1-sm(.85,1.,t)),ox=1.*sm(.9,1.05,t),yaw=.35*sm(.95,1.1,t),boca=BL(T,'s'),maos=((-90,420,14),(110,440,-14)),tipo=('punho','punho'))
    return q,m,{}
def bur(q,t):
    q.bb(0,-3080,1450,1.,lambda c:None)
def j1(t,d,T):
    u=sm(.0,.22,t);q=Q(cam(t,(-200,-1000,-500,-4,-17,-7),(150,-1100,-250,2,-15,6),d,trem=1.4*pul(t,.05,2.2)+.2));q.cam.dof=0;noite(q,.6);q.lz((-900,-2300,300),LUZ,1.5,4600);q.lz((700,-3400,300),AZL,1.5,5200)
    def m(q):
        luaT(q,t,-1500,-9000,8500,1.,iris=0,ab=0.,brilho=0.) if False else None;q.bb(-150,-5300+900*(1-u),3500,1.3,virada,t=t,boca=.25+.6*u,py=.9,gira=6*math.sin(t*7));galpao(q,t,1.);pilha(q,1,-1100,2500,9)
        q.bb(260,-3300+1500*u,1500,1.,lambda c:(membro(c,[(420,-2400),(330,-1100),(0,100)],[230,200,170],CV,CVS),garra(c,0,40,176+7*math.sin(t*6),3.4,1.15,t,'#43345a','#1c1228',.25,1)))
        for i in range(26): f=t*1.2+.02*i;q.bb(-1000+i*83,-2950+2600*f*f*(.7+.3*math.sin(i*4)),900+(i*211)%1500,1,lambda c,i=i:forma(c,pol([(-130,-20),(120,-34),(136,16),(-110,34)]),('#6a4630','#4a3040')[i%2],(),1,4,2),rot=i*47+t*260*(-1)**i)
        q.bb(-190,-1440,1250,1,pessoa,t=t,k=0,grito=.9*sm(.15,.35,t),medo=1.,oy=-.9,pit=-.3,maos=((-330,60,-20),(330,30,20)),pernas=-1)
    feixe(q,300,820,60,1050,1900,'#a8b8ff',.13);brasas(q,t,40);fumo(q,t,1300,'#8a7aa0',.35*pul(t,.05,1.));return q,m,dict(flash=.7*pul(t,0,10),cromo=1.*pul(t,0,2))
def j2(t,d,T):
    u=(t/d)**1.5;q,m,p=heroi(t,d,T,(0,-1500,150,0,0,10),(0,-1480,420,0,0,-6),lambda q:(galpao(q,t,1.),pilha(q,2,900,2300,9)),lambda q:(q.lz((-500,-900,250),LUZ,1.5,2000),q.lz((500,-2100,400),AZL,1.7,2300)),trem=.9,grito=1.,oy=-.3,ox=0.,extra=lambda q:[q.bb(s*(520-230*u),-1500+90*s,740,1,lambda c,s=s:garra(c,0,0,-s*(96-14*math.sin(t*5)),1.9,1.1-.25*u,t,'#43345a','#1c1228',.35*u,s)) for s in(-1,1)]);p['cromo']=.5*u;return q,m,p
def j3(t,d,T):
    l=sm(.18,.26,t);b=sm(.62,.7,t);cm=cam(t,(150,-1000,-40,6,4,6),(-60,-850,200,-2,2,-4),d,trem=.3);cm.foco=600;q=Q(cm);noite(q,.4);q.lz((150,-900,480),'#ff9a40',(2.1+1.1*b)*l*fg(t),2000);q.lz((-500,-2000,300),'#8aa8ff',1.,2700)
    def m(q): galpao(q,t,1.);pilha(q,1,-800,2000,9);maosF(q,t,l*1.1,sm(.1,.2,t),pav=1-.8*sm(.7,d,t),ac=b>.5)
    return q,m,dict(flash=.3*pul(t,.2,8))
def j4(t,d,T):
    u=max(0,t-.12);y=-700-9000*u**1.7;q=Q(cam(t,(-120,-900,-450,-2,-14,-5),(60,-1000,-300,1,-34,4),d,vai=.8,trem=.6));q.cam.dof=0;noite(q,.6);q.lz((0,max(-2800,y+200),1200),'#ffb050',3.,4200);q.lz((700,-3400,300),AZL,1.6,5200)
    def m(q): q.bb(0,-5200,4400,1.5,virada,t=t,boca=.7,py=.9);galpao(q,t,1.);pilha(q,1,-1100,2500,9);pilha(q,2,1100,2500,9);q.bb(0,y,1500+1500*u,1.,rojao,t=t,pavio=0);q.bb(0,y,1500+1500*u,1,lambda c:emite(c,lambda c:(_r(c,0,40,420,'#ff9a3a',1.),c.drawPath(pol(tubo(cat([(0,0),(14*math.sin(t*60),260),(0,800)],7),[80,60,4])),_t('#ffc060',a=.9)),c.drawPath(pol(tubo(cat([(0,0),(0,400)],3),[34,2])),_t('#ffffff')))))
    fumo(q,t,1500,'#c89060',.3);return q,m,{}
def j5(t,d,T):
    e=.12;u=max(0,t-e);v=min(1,u*1.4);q=Q(cam(t,(0,-1000,-900,0,-22,-5),(0,-900,-500,0,-21,4),d,trem=1.5*pul(t,e,1.5)));q.cam.dof=0;noite(q,.8);q.neb=('#2a1030',12000.);q.lz((0,-4800,3800),'#ff3a2a',(4.6*math.exp(-u*.9)+.4)*(t>e),9000);q.lz((0,-2600,-600),'#ff5a40',2.*math.exp(-u)*(t>e),7000)
    def m(q):
        q.bb(260*v,-4100+300*v+1500*sm(1.0,d,t),5700,1.5,virada,t=t,boca=.95,ab=max(.08,1-1.3*v),py=-.5,gira=10+16*v+3*math.sin(t*17),maos=((-560,-60+200*v,30,1.4,1.1),(760,60,-24,1.4,1.1)),brilho=.7);cidade(q,t,apagado,estrela=False);povo(q,3.,anim=0,quem=GT[:9],sorri=0.)
        for i,(dx,dy,dt,R,co) in enumerate(((0,0,0,2100,'#ff2a2a'),(-1500,-700,.28,1400,'#ff5a30'),(1500,-500,.42,1500,'#ff2a4a'),(-300,-1500,.7,1500,'#ffb030'))): q.bb(dx*.9,-4300+dy,5600,.92,lambda c,i=i,dt=dt,R=R,co=co:emite(c,lambda c:fogo(c,u-dt,co,R,i*7+3) if t>e else None))
    fumo(q,t,1700,'#b03a3a',.3);brasas(q,t,110,('#ff3a2a','#ffc040','#ff7a3a'),1.4);M.fil='#ff4a3a';return q,m,dict(flash=.95*pul(t,e,5)*(t>e),cromo=1.*pul(t,e,1.8))
def l1(t,d,T):
    e=WT('n9_1',2)-T+t;v=sm(e,e+.09,t);q=Q(cam(t,(0,-1500,420,0,0,4),(0,-1500,150,0,0,-2),d,trem=.4*pul(t,e,5)));noite(q);q.cam.dof=0;q.lz((-500,-2000,200),QT,.8+.4*v,2600)
    def m(q): q.plano('tijolo',(-3000,-4000,1500),(1,0,0),(0,1,0),6000,6000,1.4);q.bb(0,-1500,1250,1.35,lambda c:relogio(c,359.5+.5*v,354+6*v,354+6*v,3*math.sin(t*50)*pul(t,e+.05,7)+2*math.sin(t*40)*(t<e)))
    return q,m,dict(flash=.6*pul(t,e,5)*(t>=e))
AB=[(-900,2300,6,2),(700,2500,1,4),(-150,3100,5,3)]
def l2(t,d,T):
    q=Q(cam(t,(700,-1350,-600,16,-5,-4),(-500,-1450,-250,-11,-5,3),d,vai=.25));noite(q);luzes(q,T-63.7,1.);q.lz((0,-1700,-300),QT,1.2,4200)
    def m(q):
        show(q,T-63.7);cidade(q,t,relo=(0,0,(T-72.7)*6))
        for x,z,a,b in AB:
            for s,k in((-1,a),(1,b)): q.bb(x+s*(170-20*math.sin(t*3)),-1500-18*abs(math.sin(t*4+x)),z+s*25,1,pessoa,t=t+s,k=k,pernas=-1,sorri=1.,ab=.25+.2*math.sin(t*2+s),yaw=-s*.5,gira=-s*13,maos=((-s*0+(-330 if s<0 else -330),430,60),(330,430,-60)))
        povo(q,T,quem=[g for g in GT if g[1]>3200 and abs(g[0])>500])
    chuva(q,T,150,1.4,2,CORES,2600,9,gira=True);return q,m,{}
def l3(t,d,T):
    q=Q(cam(t,(-500,-1450,-350,-13,-2,4),(120,-1500,100,3,-1,-3),d,vai=.3));noite(q);luzes(q,T-63.7,.36);q.lz((0,-1700,-300),QT,.4,3600);al=.62-.25*sm(.8,2.2,t)
    def fan(c):
        if M.aux: return pessoa(c,t,**P)
        c.saveLayerAlpha(None,int(255*al));pessoa(c,t,**P);c.restore();emite(c,lambda c:_r(c,0,200,760,'#6a90ff',.22))
    P=dict(k=0,medo=1.,suor=0.,grito=.55*max(0,math.sin(t*5)),yaw=.5*math.sin(t*2.2),ox=.6*math.sin(t*2.2),maos=((-420,120-130*math.sin(t*9),-16),(420,120+130*math.sin(t*9),16)),resp=math.sin(t*7),pernas=-1)
    def m(q):
        show(q,T-63.7);cidade(q,t);povo(q,T,quem=[g for g in GT if g[1]>2400]);q.bb(0,-1500,1500,1,fan)
        for x,k,s in((-980+950*t/d,4,1),(1000-800*t/d,7,-1)): q.bb(x,-1500-20*abs(math.sin(t*6)),1150,1,pessoa,t=t,k=k,sorri=1.,yaw=.75*s,ox=.8*s,pernas=t*1.2,boca=.3*abs(math.sin(t*5)),maos=((-320,740,None),(330*s if s>0 else 300,60,10)))
    chuva(q,T,110,1.4,2,CORES,2200,8,gira=True);return q,m,{}
def m1(t,d,T):
    q=Q(cam(t,(0,-1500,300,0,0,-3),(60,-2300,-1500,1,-9,3),d,vai=.25,vel=2.));q.cam.dof=0;noite(q,.75);q.lz((-500,-4000,-900),'#8aa8ff',1.7,8000);k=sm(.0,.3,t)
    def m(q): luaT(q,t,300,-6400,8500,3.0,iris=0,brilho=.8);cidade(q,t,lambda i,z:.10,relo=MEIA);q.bb(0,-1500,1500,1,pessoa,t=t,k=0,medo=.8,pernas=-1,yaw=.6*math.sin(t*1.7),ox=.7*math.sin(t*1.7),resp=math.sin(t*4),maos=((-330,740,None),(330,740,None)))
    chuva(q,t*.05,120,.3,7,'#a8b4e0',3000,5);return q,m,dict(flash=.5*pul(t,0,6))
def m2(t,d,T):
    e=WT('n10_1',7)-T+t;v=sm(e-.05,e+.2,t);q=Q(cam(t,(0,-800,-900,0,-14,3),(0,-1000,-300,0,-20,-3),d,trem=.6*pul(t,e,3)));q.cam.dof=0;noite(q,.7);q.neb=('#0c1030',12000.);q.lz((-2000,-1500,4000),LUZ,2.6*v,8000);q.lz((0,-3500,-700),'#8aa8ff',1.2,7000)
    def m(q): q.bb(0,-4100,5900,1.9,virada,t=t,iris=v,ab=1-.95*max(0,1-abs(t-e+.05)/.14),sil=.8-.5*v,py=.95*v,boca=.03+.35*sm(e+.2,e+.8,t),brasa=v,maos=((-1000,1000-300*v,-12,1.5,1.),(1000,900-300*v,12,1.5,1.)));cidade(q,t,apagado,estrela=False);q.bb(0,-1500,1700,1,costas,t=t*.5,k=0)
    fumo(q,t,1700,'#4a3a6a',.2);papeis(q,t,9);brasas(q,t,int(60*v));return q,m,dict(cromo=.6*pul(t,e,2.5))
LO=lambda q,t:(q.lz((-480,-1150,330),'#ffb050',1.0*fg(t),1700),q.lz((560,-2000,450),AZL,1.4,2000))
def o1(t,d,T): q,m,p=heroi(t,d,T,(-160,-1440,-100,-6,-2,-6),(0,-1490,280,0,0,3),lambda q:cidade(q,t,apagado,relo=MEIA),lambda q:LO(q,t),boca=BL(T,'s'),medo=.25,suor=0.,ox=0.,oy=0.,yaw=.08*math.sin(t),gira=-8+6*sm(0,d,t),pit=.08,ab=.8*pis(t,1.5),luaolho=.0+.5*sm(1.,2.4,t),treme=0.);return q,m,p
def o2(t,d,T):
    f=1-sm(.35,.5,t);q=Q(cam(t,(300,-600,-50,14,-2,-6),(-40,-560,260,-1,-2,4),d));q.cam.foco=850;noite(q);q.lz((100,-400,700),'#ff9a40',2.*fg(t)*f+.05,1700);q.lz((-500,-1900,-100),AZL,1.1,3600)
    def m(q): cidade(q,t);povo(q,T,quem=GT[:9],anim=.6);q.bb(-60,-420,1050,1.1,rojao,t=t,pavio=max(.08,.7-t*1.3),aceso=f>.4)
    q.fx.append(lambda c:[_r(c,600+40*math.sin(i*3+t*2),1000-420*max(0,t-.45)-i*30,90+60*i*max(0,t-.4),'#b8b8c8',.16*sm(.45,.7,t),skia.BlendMode.kScreen) for i in range(9)]);return q,m,{}
def o3(t,d,T): q,m,p=heroi(t,d,T,(40,-1500,330,1,0,5),(0,-1500,640,0,0,-2),lambda q:cidade(q,t,apagado),lambda q:LO(q,t),boca=BL(T,'s'),medo=.1,suor=0.,ox=0.,oy=-.05,yaw=0.,gira=-2,pit=0.,ab=.86,luaolho=.8+.2*sm(.2,.8,t),sorri=.35*sm(1.0,1.5,t),treme=0.);return q,m,p
def p1(t,d,T):
    e=.55;ab=1-max(0,1-abs(t-e)/.12);v=sm(e,e+.08,t);q=Q(cam(t,(0,-1300,-600,0,-24,-3),(0,-1500,200,0,-28,2),d,vai=.1));q.cam.dof=0;noite(q,.8);q.lz((400,-5000,-600),AZL,1.3,9000)
    def m(q): luaT(q,t,0,-6500,8500,3.4,iris=v,ab=ab,py=.95*v,brilho=1.);cidade(q,t,lambda i,z:.5*(1-v),estrela=ab>.4);povo(q,T,quem=GT[:9],anim=.5)
    return q,m,dict(fade=.5*(1-ab))
def p2(t,d,T): u=min(1,t/(d-.05));q,m,p=dem(t,d,T,(0,-1350,-200,0,0,-12),(0,-1220,820,0,1,12),z=1500,trem=1.4,boca=.4+.75*sm(0,.2,t),py=.2,px=0.,gira=0.,yaw=0.,maos=((-560,300,-20,.8,1.2),(560,300,20,.8,1.2)),g=1.4);p.update(cromo=1.*u,flash=.6*pul(t,0,12));return q,m,p
OLHO=lambda q,t:(q.lz((-420,-1420,420),QT,1.1*fg(t),1700),q.lz((520,-1900,400),AZL,1.4,2000))
def x1(t,d,T): q,m,p=heroi(t,d,T,(20,-1512,500,1,0,-7,1350),(10,-1514,540,0,0,4,1650),fundoC(T),lambda q:luzes(q,T,.42),medo=.6,oy=-.5,refl=refs(T),ab=pis(t,.12));return q,m,p
def x2(t,d,T): q,m,p=heroi(t,d,T,(-20,-1512,510,-1,0,7,1350),(-10,-1512,545,0,0,-3,1700),lambda q:gelo(q,t),lambda q:LN(q,t),medo=1.,ox=.9*math.sin(t*7),oy=-.1,boca=BL(T,'s'),ab=pis(t,.4));return q,m,p
def a5(t,d,T):
    q=Q(cam(t,(800,-1300,-400,18,-6,-4),(-500,-1480,-150,-11,-7,4),d,vai=.35));noite(q);luzes(q,T,1.);q.lz((q.cam.o[0],-1500,-300),QT,.5,3500)
    def m(q): show(q,T);cidade(q,t);povo(q,T+3)
    chuva(q,T,110,1.3,2,CORES,2400,8,gira=True);return q,m,{}
def loja(q,t,k=1.): cidade(q,t,lado=False);barraca(q,t)
def q1(t,d,T):
    """o cliente sem rosto chega na barraca"""
    q=Q(cam(t,(-500,-900,-700,-16,-9,-5),(130,-1350,-120,3,-3,3),d,vai=.5));noite(q);q.lz((-600,-2500,300),'#ffb860',1.5,3200);q.lz((900,-2100,300),'#ff4a30',1.1,3200);M.fil='#ff6a4a'
    def m(q): loja(q,t);pilha(q,2,1300,2400,7);q.bb(40,-1560-60*(1-sm(0,.5,t)),1350,1,cliente,t=t,gira=5*noi(t*.8,3)-4*pul(t,.9,3));q.bb(-470+60*sm(0,d,t),-1430,760,1,costas,t=t,k=0,g=0.)
    fumo(q,t,1650,'#6a3a5a',.26);po(q,t);return q,m,{}
def q2(t,d,T):
    """mergulho no buraco onde devia ter um rosto"""
    u=t/d;q=Q(cam(t,(-120,-1530,150,-5,0,8),(0,-1520,420+240*u**2,0,0,-5),d,vai=.3));noite(q);q.cam.dof=.4;q.lz((-500,-2100,300),'#ffb860',1.3,2400);q.lz((600,-1700,300),'#ff3a24',1.4,2200);M.fil='#ff5a3a'
    def m(q): loja(q,t);q.bb(0,-1540,1050,1,cliente,t=t,gira=9*sm(.5,1.3,t)+2*math.sin(t*3),mao=False)
    fumo(q,t,1500,'#6a3a5a',.22);return q,m,{}
def x3(t,d,T): b=max(pul(t,.7,2.2),pul(t,.95,3));q,m,p=heroi(t,d,T,(150,-1480,120,6,1,-8),(0,-1505,500,0,0,5),lambda q:(cidade(q,t,apagado),q.bb(-700,-3300,5200,1.3,virada,t=t,boca=.5,gira=6*noi(t,2))),lambda q:(q.lz((-500,-1200,250),LUZ,1.6,2100),q.lz((560,-1900,450),AZL,1.5,2200)),grito=.75*b,boca=.2,trem=.5,yaw=.5*(1-sm(.3,.7,t))-.1,gira=-8*(1-sm(.3,.7,t)));return q,m,p
def q3(t,d,T):
    """a lembrança: dentro do buraco, o olho dele abre"""
    e=WT('n7_1',5)-T+t;v=sm(e-.05,e+.13,t);q=Q(cam(t,(0,-1200,-300,0,-5,6),(0,-1530,430,0,0,-6),d,vai=.45,trem=1.*pul(t,e,2.5)));noite(q);q.cam.dof=.4;q.lz((-500,-2100,300),'#ffb860',1.3*(1-.7*v),2600);q.lz((0,-1300,300),'#ff2a14',2.4*v,2600);M.fil='#ff3a24'
    def m(q): loja(q,t);q.bb(0,-1540,1050+20*math.sin(t*50)*pul(t,e,4),1,cliente,t=t,olho=v,sorri=sm(e+.15,e+.4,t),gira=-6+14*v+3*math.sin(t*4),mao=True)
    fumo(q,t,1500,'#8a2a3a',.25);brasas(q,t,int(70*v)+1);return q,m,dict(cromo=.9*pul(t,e,2.5),flash=.35*pul(t,e,9))
def k2(t,d,T):
    """desce pela ampulheta: as almas presas na areia"""
    q,m,p=dem(t,d,T,(60,-300,300,-3,-4,-6),(-40,560,420,1,2,5),z=1500,y=-1500,boca=.5,py=.9,maos=None,g=.9);return q,m,p
def l4(t,d,T): q,m,p=heroi(t,d,T,(130,-1480,80,4,1,7),(0,-1500,440,0,0,-4),lambda q:(show(q,T-63.7),cidade(q,t),povo(q,T,quem=[g for g in GT if g[1]>2400])),lambda q:(luzes(q,T-63.7,.3),q.lz((-500,-1700,200),'#8ab0ff',1.1,2000)),boca=BL(T,'s')*1.15,medo=.9,suor=0.,ox=.9*math.sin(t*2.6),yaw=.35*math.sin(t*2.6),pit=.1);chuva(q,T,60,1.4,2,CORES,1200,7,gira=True);return q,m,p
def k3(t,d,T):
    b=BL(T,'k');q,m,p=dem(t,d,T,(-420,-1500,-300,-14,2,-9),(40,-1200,330,0,-2,6),z=1500,boca=.08+.55*b,py=.7,px=0.,gira=-8+10*sm(.2,1.4,t)+4*b,yaw=.3,trem=.25*b,maos=((-560,820,-10,.7,.9),(600,860,14,.7,.9)));return q,m,dict(cromo=.15*b)
def q4(t,d,T):
    """ele voltou a vender; o patrão está atrás dele"""
    q,m,p=heroi(t,d,T,(-240,-1470,20,-12,1,8),(60,-1500,390,2,0,-4),lambda q:(loja(q,t),q.bb(330,-1660,1650,1.,cliente,t=t,olho=sm(.4,.6,t),sorri=sm(.5,.8,t),mao=False)),lambda q:(LB(q,t),q.lz((500,-1500,700),'#ff2a14',1.4*sm(.4,.6,t),1700)),medo=0.,suor=0.,sorri=.7,ab=.7*pis(t,.35),ox=0.,oy=0.,luaolho=sm(.2,.6,t),gira=-6+4*t,yaw=0.,treme=0.);return q,m,p
def q5(t,d,T):
    """a sua rua: um rojão na porta de cada casa, e os dois esperando no fim"""
    q=Q(cam(t,(-500,-700,-300,-10,-6,-8),(60,-1150,1300,1,-4,4),d,vai=.55));q.cam.dof=0;noite(q,.9);q.neb=('#141a44',12000.);q.lz((-300,-1900,q.cam.o[2]+700),'#ffb860',1.4,3400);q.lz((0,-3000,5200),LUZ,2.6,5200)
    def m(q):
        rua(q,t,0.,lambda z:1.);luaT(q,t,0,-6500,8400,2.4,iris=0,brilho=1.);[q.bb(s*(1050-30*i),-360,900+i*900,.95,rojao,t=t,pavio=.6,aceso=i%2==0,cor=('#c8202c','#2a7a4a','#b06a18')[i%3],s=i) for i in range(5) for s in(-1,1)]
        q.bb(330,-1560,4300,1.1,cliente,t=t,olho=1.,sorri=1.,mao=False);q.bb(-300,-1500,4100,1,pessoa,t=t,k=0,sorri=1.,luaolho=1.,ab=.8,pernas=-1,maos=((-330,740,None),(330,740,None)),treme=0.)
    fumo(q,t,1500,'#6a3a5a',.22);brasas(q,t,50);return q,m,{}
def b5(t,d,T): return b1(t,d,T)
def fimP(t,d,T): return Q(Cam3(0,0,0)),lambda q:None,dict(fade=1.)
CENAS=[(0,a1),(1.5,a2),(2.8,a3),(3.95,x1),(4.55,a5),(5.95,a4),(8.1,q1),(9.9,b3),(11.2,b4),(12.4,q2),(14.35,b2),(15.6,c1),(17.1,c2),(18.2,c3),(19.1,c4),(19.85,d1),(21.5,d2),(23.6,d3),(25.05,e1),(27.35,e2),(28.95,e3),(31.35,x2),(32.5,e4),(34.95,f1),(37.45,f2),(38.95,f3),(41.9,g1),(44.0,g2),(45.35,k2),(46.6,g3),(48.3,k1),(51.75,x3),(53.25,q3),(55.3,h1),(56.45,h2),(57.5,h3),(58.0,h4),(59.5,i1),(60.6,i2),(62.1,i3),(63.45,i4),(64.9,j1),(66.2,j2),(67.5,j3),(68.95,j4),(69.75,j5),(71.9,l1),(73.4,l2),(76.25,l3),(78.5,l4),(81.2,m1),(83.4,m2),(86.0,k3),(88.65,b5),(90.45,q4),(91.95,q5),(93.6,o2),(95.25,o3),(96.8,p1),(98.05,p2),(99.0,fimP)]
# corte de ENTRADA de cada cena
ENT=dict(a2='dir',a3='zoom',x1='zoom',a5='esq',a4='cima',q1='dir',b3='baixo',b4='zoom',q2='zoom',b2='esq',c1='dir',c2='zoom',c3='baixo',c4='zoom',d1='baixo',d2='cima',d3='abre',e1='seco',e2='zoom',e3='seco',x2='zoom',e4='esq',f1='cima',f2='zoom',f3='zoom',g1='baixo',g2='zoom',k2='baixo',g3='abre',k1='zoom',x3='gira',q3='zoom',h1='esq',h2='dir',h3='gira',h4='dir',i1='esq',i2='zoom',i3='zoom',i4='seco',j1='cima',j2='zoom',j3='gira',j4='cima',j5='abre',l1='zoom',l2='dir',l3='esq',l4='zoom',m1='abre',m2='seco',k3='zoom',b5='dir',q4='zoom',q5='esq',o2='baixo',o3='zoom',p1='cima',p2='zoom')
TETO=dict(b2=.6,h3=.6,h4=.42,i1=.42,q1=.7,q2=.7,q3=.7,x3=.6,l4=.6,q4=.6,k1=.55,k2=.6,k3=.55,g2=.55,p2=.6,g1=.8,g3=.8,m2=.8,b5=.8,x1=.7,x2=.7)
# golpes de zoom nas palavras fortes
GOLPE=[(WT(n,i),f) for n,i,f in(('n0_0',5,.07),('n0_0',8,.08),('n0_0',17,.12),('n1_1',5,.07),('n1_1',12,.08),('n1_1',17,.12),('n1_1',21,.09),('n3_1',1,.07),('n3_1',5,.08),('s0_2',6,.10),('s0_2',12,.12),('n4_0',2,.08),('n4_0',4,.10),('n5_1',3,.08),('n6_1',4,.08),('n6_1',13,.10),('k0_3',0,.07),('k0_3',2,.13),('n7_1',1,.13),('n7_1',5,.10),('n7_1',7,.10),('s1_0',0,.08),('s1_0',5,.08),('s1_0',8,.12),('g0_1',0,.10),('g0_1',1,.10),('g0_1',3,.12),('s3_2',0,.10),('s3_2',4,.10),('s3_2',9,.08),('n10_1',2,.08),('k1_2',0,.10),('k1_2',2,.13),('n11_0',3,.08),('n11_0',11,.13),('s2_0',4,.09),('s2_0',8,.10))]
def quadro(T,k=0):
    M.T=T;M.sol=None;M.fil='#7f9cff'
    i=max(j for j,s in enumerate(CENAS) if s[0]<=T+1e-6);a,fn=CENAS[i];d=(CENAS[i+1][0] if i+1<len(CENAS) else FIM)-a;t=T-a
    en=ENT.get(fn.__name__,'seco');sa=ENT.get(CENAS[i+1][1].__name__,'seco') if i+1<len(CENAS) else 'seco';M.corte=(en if i else 'abre',sa);M.lado=1 if i%2 else -1;M.golpe=sum(f*min(1,(T-g)/.05)*math.exp(-(T-g)*4.2) for g,f in GOLPE if T>g)
    q,m,p=fn(t,d,T);q.teto=TETO.get(fn.__name__,0.)
    if fn is fimP or p.get('fade',0)>=1: return np.zeros((H,W,3),np.uint8)
    I=revela(q,m,k);v=lambda e:'zoom' if e in('zoom','abre','gira') else e in('cima','baixo')
    c0=max(0,1-t/.13)**1.5*(.8 if en!='seco' else 0)*(i>0);c1=max(0,1-(d-t)/.10)**1.6*(.7 if sa!='seco' else 0)*(sa!='seco' and fn is not p2)
    if max(c0,c1)>p.get('chic',0): p['chic']=max(c0,c1);p['vert']=v(en if c0>=c1 else sa)
    return fim(I,k,**p)
if __name__=='__main__':
    import traceback,time
    if sys.argv[1]=='v':
        r=[]
        for x in sys.argv[3:]:
            try: r.append(cv2.resize(quadro(float(x)),(360,640),interpolation=cv2.INTER_AREA))
            except Exception: print(x,traceback.format_exc()[-480:]);r.append(np.zeros((640,360,3),np.uint8))
        cv2.imwrite(B+f'k28/{sys.argv[2]}.jpg',np.hstack(r))
    else:
        for i in range(int(sys.argv[1]),int(sys.argv[4]),int(sys.argv[2])):
            o=B+f'k28/g120/{i:05d}.jpg'
            if i<int(sys.argv[3]) or os.path.exists(o): continue
            try: cv2.imwrite(o[:-4]+'.tmp.jpg',quadro(i/FPS,i),[1,94]);os.rename(o[:-4]+'.tmp.jpg',o)
            except Exception: print(i,traceback.format_exc()[-300:],flush=True)
