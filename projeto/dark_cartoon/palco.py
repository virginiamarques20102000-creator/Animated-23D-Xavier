"""palco.py — câmera viva, luz multiplicada, bloom, fogo, fumaça, interiores, mãos e figurantes"""
import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/d8')
from gente import *
from fundo import *
import json,cv2
B='/tmp/claude-0/s/651813703852/scratchpad/';FPS=24;PV=json.load(open(B+'d8/palavras.json'))
VOZ=dict(e0_0=1.9,n0_0=5.9,n1_0=12.1,n2_0=20.4,n3_0=25.6,h0_0=31.7,e1_0=39.9,n4_0=47.9,h1_0=85.6,e2_0=89.4,h2_0=92.0,e3_0=94.6,h3_1=96.9,c0_0=106.5)
V=dict(a=1.,á=1.,ã=.85,e=.62,é=.75,ê=.6,i=.40,í=.40,o=.72,ó=.9,õ=.7,ô=.7,u=.38,ú=.4,m=0.,b=0.,p=0.,f=.12,v=.12)
def _b(n,t):
    for w,a,b in PV[n]:
        b=min(b,a+.75)
        if a-.02<=t<b: l=[c for c in w.lower() if c.isalpha()];return V.get(l[min(len(l)-1,max(0,int((t-a)/(b-a)*len(l))))],.30)
    return 0.
def boca(n,T): t=T-VOZ[n];return sum(_b(n,t+d*.036)*k for d,k in((-2,.1),(-1,.22),(0,.36),(1,.22),(2,.1)))
def enf(n,T): t=T-VOZ[n];return sum(math.exp(-((t-a-.10)/.13)**2)*min(1,.35+(b-a)) for w,a,b in PV[n])
def pis(t,*q): return 1-max([max(0,1-abs(t-x)/.09) for x in q]+[0])
def imp(t,t0,a=1.): return 0. if t<t0 else a*math.exp(-(t-t0)*7)*math.sin((t-t0)*62)
def pul(t,t0,v=5.): return 0. if t<t0 else math.exp(-(t-t0)*v)
G=dict(flash=0.,cor='#ffffff',cromo=0.,chic=0.,frio=0.,bloom=1.,fade=0.)
class Cam:
    """câmera: chega rápido, freia e continua deslizando; planos do fundo seguem com atraso (paralaxe)"""
    def __init__(s,c,t,d,a,b,mao=1.,trem=0.,vai=.60,vel=4.5):
        s.c=c;e=(vai*(1-math.exp(-vel*t))+(1-vai)*t/d);x,y,z=[u+(v-u)*e for u,v in zip(a,b)];s.x=x+(8*noi(t*1.3,1)*mao+30*trem)/z;s.y=y+(8*noi(t*1.15,5)*mao+22*trem)/z;s.z=z;s.r=.5*mao*noi(t*.9,3)+1.2*trem;c.save()
    def _m(s,c,k): c.translate(W/2,H/2);z=1+(s.z-1)*k if s.z>1 else s.z**k;c.scale(z,z);c.rotate(s.r);c.translate(-540-(s.x-540)*k,-960-(s.y-960)*k)
    def p(s,k=1.): s.c.restore();s.c.save();s._m(s.c,k)
    def f(s,fn,k=.45,sig=5):
        """fundo desfocado, meia resolução"""
        q=skia.Surface(W//2,H//2);cc=q.getCanvas();cc.scale(.5,.5);s._m(cc,k);fn(cc);a=q.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType);a=cv2.GaussianBlur(a,(0,0),sig) if sig else a;a[...,3]=255;im=skia.Image.fromarray(a.copy(order='C'),skia.kRGBA_8888_ColorType);s.c.restore();s.c.drawImageRect(im,skia.Rect.MakeWH(W,H),skia.SamplingOptions(skia.FilterMode.kLinear));s.c.save();s._m(s.c,1.)
    def fim(s): s.c.restore()
GR=skia.Rect.MakeLTRB(-900,-900,W+900,H+1100)
def lumi(c,amb,luzes):
    """mapa de luz: escurece tudo na cor do ambiente e só abre onde a luz bate"""
    p=skia.Paint();p.setBlendMode(skia.BlendMode.kMultiply);c.saveLayer(GR,p);c.drawRect(GR,tin(amb))
    for l in luzes: rad(c,*l[:3],l[3],l[4],ex=l[5] if len(l)>5 else 1.)
    c.restore()
def feixe(c,P,cor,a=.4,bl=26):
    """facho de luz com volume (P: 2 pontos na fonte, 2 no fim)"""
    m0=np.mean(P[:2],0);m1=np.mean(P[2:],0);p=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([tuple(map(float,m0)),tuple(map(float,m1))],[C(cor,a),C(cor,a*.5),C(cor,0)],[0,.5,1]));p.setBlendMode(skia.BlendMode.kPlus);p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,bl));c.drawPath(pol(P),p)
def raios(c,x,y,R,cor,a,t,n=11,s=0,g=.12):
    for i in range(n):
        an=2*math.pi*i/n+t*g+.4*math.sin(i*2.3+s);w=.05+.05*(1+math.sin(i*3.7+t*.9));k=a*(.55+.45*math.sin(t*1.7+i*2.1));p0=(x,y);A,Bq=an-w,an+w;feixe(c,[(x-2,y),(x+2,y),(x+R*math.cos(Bq),y+R*math.sin(Bq)),(x+R*math.cos(A),y+R*math.sin(A))],cor,max(0,k),12)
def brasas(c,t,x,y,w,h,n=40,s=0,cor='#ff9a3a',v=1.):
    r=random.Random(s)
    for i in range(n): u=(r.random()+t*(.16+.22*r.random())*v)%1;X=x+(r.random()-.5)*w*(1+.5*u)+40*math.sin(t*1.6+i+u*5);Y=y-h*u;q=r.uniform(2,6.5)*(1-.6*u);a=min(1,u*9)*(1-u);c.drawPath(oval(X,Y,q,q*1.3),tin(mistura(cor,'#fff2c0',.55*(1-u)),a=a));rad(c,X,Y,q*7,cor,.42*a)
def fumo(c,t,x,y,w,h,cor,a=.4,n=16,s=0,R=150,v=1.,mode=skia.BlendMode.kSrcOver,gira=0.):
    r=random.Random(s)
    for i in range(n): u=(i/n+t*.20*v)%1;q=r.random()*6.28;X=x+math.cos(q+gira*u*6)*w*(.25+.75*u)*.6+50*noi(t*.6+i,s)*u;Y=y-h*u;rad(c,X,Y,R*(.45+1.0*u),cor,a*math.sin(math.pi*min(1,u*1.05))**.8,mode)
def estouro(c,x,y,u,cor,n=26,R=700,s=0):
    """fagulhas que voam de um impacto (u de 0 a 1)"""
    if not 0<u<1: return
    r=random.Random(s)
    for i in range(n): an=r.uniform(0,6.28);v=r.uniform(.35,1);k=1-(1-u)**2.4;d=R*v*k;L0=60*v*(1-u);X,Y=x+math.cos(an)*d,y+math.sin(an)*d+260*u*u;c.drawPath(pol(tubo([(X-math.cos(an)*L0,Y-math.sin(an)*L0),(X,Y)],[1,7*(1-u)+1])),tin(mistura(cor,'#ffffff',.5*(1-u)),a=1-u));rad(c,X,Y,30,cor,.4*(1-u))
def pos(a,k,T,ini):
    """bloom, risco de luz da lente, contraste, aberração e chicote (a: BGR uint8)"""
    if ini>0: n=int(150*ini)|1;a=cv2.blur(a,(n,1)) if G['chic']>=0 else cv2.blur(a,(1,n))
    s=cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA);l=s.max(2,keepdims=True).astype(np.float32);h=(s*np.clip((l-188)/75,0,1)).astype(np.float32);g=cv2.GaussianBlur(h,(0,0),5)*.30+cv2.resize(cv2.GaussianBlur(cv2.resize(h,(W//16,H//16),interpolation=3),(0,0),6),(W//4,H//4))*.34+cv2.blur(cv2.blur(h,(91,1)),(61,3))*np.array([.30,.20,.14],np.float32);g=cv2.GaussianBlur(g,(0,0),2);a=cv2.add(a,cv2.resize(np.clip(g*G['bloom'],0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_LINEAR));a=cv2.LUT(a,CURVA)
    if G['cromo']>.02: q=int(16*G['cromo'])+1;a=np.dstack([np.roll(a[...,0],-q,1),a[...,1],np.roll(a[...,2],q,1)])
    if G['frio']>0: g=a.mean(2,keepdims=True);a=np.clip(a*(1-G['frio'])+g*np.array([1.18,.98,.80])*G['frio'],0,255).astype(np.uint8)
    if G['flash']>.01: m=np.array([int(G['cor'][i:i+2],16) for i in(5,3,1)],np.float32);a=np.clip(a+(m-a*.2)*min(1,G['flash']),0,255).astype(np.uint8)
    if G['fade']>0: a=(a*(1-G['fade'])).astype(np.uint8)
    return a
_x=np.arange(256)/255.;_c=_x+.10*np.sin(2*np.pi*(_x-.5))*_x*(1-_x)*2.2;CURVA=np.stack([np.clip((_c*.985+.010)*255,0,255),np.clip(_c*255,0,255),np.clip((_c*1.03-.004)*255,0,255)],1).astype(np.uint8)[:,None]
# ---------------- interiores
def janela(c,t,x,y,w,h,mold,rico=False,cort='#6d1a33'):
    c.save();c.clipRect(skia.Rect.MakeXYWH(x,y,w,h));c.save();c.translate(x+w*.5-540,y+h*.42-520);ceu(c,t,(0,0),(560,520,w*.36));nuvens(c,t,(0,0));c.restore();c.restore()
    for a in((x-14,y-14,w+28,24),(x-14,y+h-8,w+28,30),(x-14,y,22,h),(x+w-8,y,22,h),(x+w/2-7,y,14,h),(x,y+h*.45,w,12)): c.drawRect(skia.Rect.MakeXYWH(*a),tin(mold));c.drawRect(skia.Rect.MakeXYWH(a[0],a[1],a[2],5),tin('#8fa9dd',a=.35))
    if rico:
        for s in(-1,1):
            X=x+w/2+s*(w/2+20);b=10*math.sin(t*1.1+s);P=[(X-s*70,y-70),(X+s*90,y-70),(X+s*100+b,y+h+170),(X+s*10+b,y+h+180),(X-s*24,y+h*.6),(X-s*62,y+h*.3)];forma(c,cur(P),cort,[(pol([(X+s*(20+i*30),y-80),(X+s*(36+i*30),y-80),(X+s*(40+i*28)+b,y+h+190),(X+s*(22+i*28)+b,y+h+190)]),mistura(cort,'#0d0716',.45)) for i in range(3)],'#0d0716',4)
        forma(c,pol([(x-110,y-100),(x+w+110,y-100),(x+w+110,y-54)]+[(x+w+110-(w+220)*i/8,y-54+(34 if i%2 else 0)) for i in range(1,8)]+[(x-110,y-54)]),mistura(cort,'#ffffff',.08),(),'#0d0716',4)
def sala(c,t,P,Y=1350,jan=None,rico=True,quad=True,cort='#6d1a33'):
    """P: parede alta, parede baixa, listra, lambri, chão, traço"""
    g=skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,-300),(0,Y)],[C(P[0]),C(P[1])]));c.drawRect(skia.Rect.MakeLTRB(-900,-900,1980,Y),g)
    for i in range(-7,18): x=i*110;c.drawRect(skia.Rect.MakeXYWH(x,-900,44 if rico else 5,Y+900),tin(P[2],a=.55 if rico else .4))
    if rico:
        for i in range(-7,18):
            for j in range(-3,8): X,Yy=i*110+77,j*170+(85 if i%2 else 0);c.drawPath(pol([(X,Yy-24),(X+13,Yy),(X,Yy+24),(X-13,Yy)]),tin(P[2],a=.7))
        c.drawRect(skia.Rect.MakeLTRB(-900,Y-290,1980,Y),tin(P[3]));c.drawRect(skia.Rect.MakeLTRB(-900,Y-300,1980,Y-276),tin(mistura(P[3],'#ffffff',.16)))
        for i in range(-4,9): x=i*210;c.drawPath(pol([(x+22,Y-245),(x+188,Y-245),(x+188,Y-50),(x+22,Y-50)]),tin(P[5],6));c.drawPath(pol([(x+34,Y-232),(x+176,Y-232)],False),tin(mistura(P[3],'#ffffff',.2),4))
    else:
        r=random.Random(6)
        for i in range(9): x,y=r.uniform(-200,1200),r.uniform(100,Y-150);c.drawPath(cur([(x+r.uniform(50,130)*math.cos(q),y+r.uniform(30,90)*math.sin(q)) for q in np.linspace(0,5.5,8)]),tin(P[3],a=.45));traco(c,[(x,y),(x+30,y+60),(x+10,y+120),(x+50,y+190)],P[5],6,True)
        for i in range(5): x=760+(i%3)*78+(i//3)*38;y=900+(i//3)*44;c.drawRect(skia.Rect.MakeXYWH(x,y,70,36),tin('#5f3230'))
    c.drawRect(skia.Rect.MakeLTRB(-900,Y,1980,H+1100),tin(P[4]))
    for i in range(-14,15): c.drawPath(pol([(540+i*90,Y),(540+i*90+4,Y),(540+i*300+16,H+700),(540+i*300,H+700)]),tin(P[5],a=.6))
    c.drawRect(skia.Rect.MakeLTRB(-900,Y-22,1980,Y+8),tin(P[5]))
    if quad and rico:
        for x,y,w,h in((90,420,170,230),(840,360,190,150)): c.drawRect(skia.Rect.MakeXYWH(x,y,w,h),tin('#8a5a1e'));c.drawRect(skia.Rect.MakeXYWH(x+14,y+14,w-28,h-28),tin('#20183a'));c.drawPath(oval(x+w/2,y+h*.45,w*.17,w*.2),tin('#5a4378'));c.drawPath(oval(x+w/2,y+h*.95,w*.33,h*.28),tin('#5a4378'));c.drawRect(skia.Rect.MakeXYWH(x,y,w,6),tin('#e6ac3b'))
    if jan: janela(c,t,*jan,mistura(P[3],'#0a0714',.3),rico,cort)
RICO=('#241a4a','#4a2a6b','#5a3580','#33204f','#2a1a35','#130c22');NOITE=('#141536','#262655','#30306a','#1e1d45','#181430','#0a0818');POBRE=('#1d3040','#34505a','#2a434e','#27404c','#3b2c2b','#152029')
def porta(c,x,Y,w,h,luz=0.,giro=0.,cor='#5a2f22',lc='#ff3a22',bate=0.):
    c.save();c.translate(bate,0)
    if luz>0: rad(c,x,Y-h/2,h*.85,lc,.40*luz)
    c.drawRect(skia.Rect.MakeLTRB(x-w/2-34,Y-h-34,x+w/2+34,Y),tin(mistura(cor,'#0a0714',.45)));c.drawRect(skia.Rect.MakeLTRB(x-w/2-34,Y-h-34,x+w/2+34,Y-h-24),tin(mistura(cor,'#ffffff',.2)))
    if luz>0: c.drawRect(skia.Rect.MakeLTRB(x-w/2-7,Y-h-7,x+w/2+7,Y+6),tin(mistura(lc,'#fff0b0',.6),blur=5,a=luz))
    forma(c,pol([(x-w/2,Y-h),(x+w/2,Y-h),(x+w/2,Y-8),(x-w/2,Y-8)]),cor,[(pol([(x+w*.12,Y-h),(x+w/2,Y-h),(x+w/2,Y),(x+w*.22,Y)]),mistura(cor,'#0a0714',.35))],'#0a0714',6,4)
    for a,b in((-.40,-.05),(.05,.40)):
        for u,v in((.06,.46),(.54,.93)): q=pol([(x+w*a,Y-h*(1-u)),(x+w*b,Y-h*(1-u)),(x+w*b,Y-h*(1-v)),(x+w*a,Y-h*(1-v))]);c.drawPath(q,tin(mistura(cor,'#0a0714',.28)));c.drawPath(q,tin('#1a0d14',5));c.drawPath(pol([(x+w*a,Y-h*(1-v)),(x+w*b,Y-h*(1-v))],False),tin(mistura(cor,'#ffffff',.25),4))
    mx,my=x+w*.41,Y-h*.47;c.drawPath(pol([(mx-20,my-66),(mx+20,my-66),(mx+20,my+88),(mx-20,my+88)]),tin('#6a4310',canto=10));c.drawPath(pol([(mx-14,my-60),(mx+14,my-60),(mx+14,my+82),(mx-14,my+82)]),tin('#c98f2e',canto=8));c.drawPath(oval(mx,my+50,7,9),tin(mistura('#1a0d14',lc,luz)));luz>0 and rad(c,mx,my+50,110,lc,.8*luz)
    c.save();c.translate(mx,my);c.rotate(giro);forma(c,pol([(-92,-12),(6,-18),(18,0),(6,18),(-92,14),(-104,0)]),'#e6ac3b',[(pol([(-110,3),(20,3),(20,30),(-110,30)]),'#94601a')],'#3a2208',5,8);c.restore();c.restore()
def lamp(c,t,x,y,L0,a=.12,cor='#ffc46a'):
    g=a*math.sin(t*1.9);X,Y=x+math.sin(g)*L0,y+math.cos(g)*L0;c.drawPath(pol([(x,y),(X,Y)],False),tin('#0a0714',7));c.save();c.translate(X,Y);c.rotate(-math.degrees(g));forma(c,pol([(-26,-10),(26,-10),(110,74),(-110,74)]),'#2f5a50',[(pol([(10,-20),(120,-20),(120,80),(40,80)]),'#1b3a38')],'#0a0714',5);c.drawPath(oval(0,80,38,26),tin('#fff3c4'));c.restore();rad(c,X,Y+80,420,cor,.55);feixe(c,[(X-90,Y+80),(X+90,Y+80),(X+560,Y+1050),(X-560,Y+1050)],cor,.34,30);return X,Y+80
# ---------------- mãos e braços
PT=(TP,T1,T2);PE=(PELE,PEL1,PEL2)
def mao(c,x,y,g,tipo='aberta',pl=PT,e=1.,t=0.,obj=None,esp=1,un='#c99a80'):
    """mão com os dedos para cima (-y) antes do giro"""
    c.save();c.translate(x,y);c.rotate(g);c.scale(e*esp,e);A,S,K=pl;D=lambda P,w=36:dedo(c,P,w,A,K,un);b=3*math.sin(t*3.1)
    if tipo=='aberta':
        for i,(X,L0,f) in enumerate(((-40,106,-17),(-14,134,-5),(14,128,6),(40,98,19))): D([(X,-46),(X+f*.7,-46-L0*.5),(X+f*1.7+b*(i-1.5)*.5,-46-L0)])
        D([(-44,16),(-86,-12),(-112,-58)],38);forma(c,pol([(-58,40),(52,40),(62,-20),(54,-66),(0,-76),(-54,-66),(-66,-20)]),A,[(pol([(14,60),(80,60),(80,-90),(30,-90),(34,-20)]),S)],K,5,14);traco(c,[(-46,-20),(-6,-34),(40,-26)],K,5);traco(c,[(-40,6),(-10,-6),(4,30)],K,5)
    elif tipo=='punho':
        forma(c,pol([(-56,40),(50,40),(62,-10),(58,-70),(-58,-70),(-66,-10)]),A,[(pol([(16,60),(80,60),(80,-90),(34,-90)]),S)],K,5,14)
        for i in range(4): X=-42+i*28;D([(X,-64),(X+1,-36),(X,-10)],33)
        dedo(c,[(-58,18),(-28,12),(18,2)],35,A,K,un)
    else:
        forma(c,pol([(-46,46),(44,46),(54,-10),(50,-74),(-30,-78),(-54,-20)]),S,(),K,5,14)
        if obj: c.save();c.scale(esp,1);obj(c);c.restore()
        for i in range(4): Y=-66+i*29;D([(50,Y-4),(20,Y-9),(-30,Y)],33)
        D([(46,42),(4,46),(-34,30)],36)
    c.restore()
def capsula(a,b,ra,rb):
    """gomo do braço: dois círculos ligados pelas tangentes"""
    v=b-a;v=v/max(1e-6,np.linalg.norm(v));n=np.array([-v[1],v[0]]);p=pol([a+n*ra,b+n*rb,b-n*rb,a-n*ra]);return skia.Op(skia.Op(p,oval(*a,ra,ra),skia.kUnion_PathOp),oval(*b,rb,rb),skia.kUnion_PathOp)
def braco(c,S,M,w,cor,lado=1,tipo='aberta',giro=None,pl=PT,punho=None,obj=None,L1=None,e=1.,t=0.,esp=1,gr=True,cx=0.):
    """braço inteiro: ombro S, mão M; cotovelo sempre para fora e para baixo; silhueta única, sem emenda"""
    S,M=np.array(S,float),np.array(M,float);v=M-S;d=np.linalg.norm(v);L1=max(L1 or 285,d*.505);q=v/d;n=np.array([-q[1],q[0]]);o=1 if S[0]>cx else -1;h=math.sqrt(max(0,L1*L1-d*d/4));J=[S+v/2+n*h*z for z in(1,-1)];j=max(J,key=lambda p:p[1]+1.1*o*p[0]);a=M-j;a=a/np.linalg.norm(a);P1=M-a*36*e
    if gr: grupo(c)
    A,K=cor;r0,r1,r2=w*.50,w*.45,w*.37;F_=skia.Op(capsula(S,j,r0,r1),capsula(j,P1,r1,r2),skia.kUnion_PathOp);k=np.array([w*.26,w*.20]);G_=skia.Op(capsula(S+k,j+k,r0*.86,r1*.80),capsula(j+k,P1+k,r1*.80,r2*.80),skia.kUnion_PathOp);forma(c,F_,A,[(G_,K,0)],'#07050d',5,0)
    b=(S-j)/np.linalg.norm(S-j)+(P1-j)/np.linalg.norm(P1-j);nb=np.linalg.norm(b)
    if nb>.25: b=b/nb;z=np.array([-b[1],b[0]]);[traco(c,[j+b*r1*.92+z*r1*.1*g,j+b*r1*.35+z*r1*.30*g,j-b*r1*.10+z*r1*.62*g],mistura(K,'#07050d',.35),7) for g in(-1,1)]
    ns=np.array([-a[1],a[0]]);k=r2*1.12
    if punho: forma(c,pol([P1+ns*k-a*14,P1-ns*k-a*14,P1-ns*k*.95+a*24,P1+ns*k*.95+a*24]),punho,(),'#07050d',4,6)
    else: traco(c,[P1+ns*r2*.98,P1+a*r2*.3,P1-ns*r2*.98],mistura(K,'#07050d',.35),7)
    mao(c,M[0]+a[0]*14,M[1]+a[1]*14,(math.degrees(math.atan2(a[0],-a[1])) if giro is None else giro),tipo,pl,e,t,obj,esp)
    if gr: fecha(c)
CAM=('#c3c8d6','#8f98b8');CAPA=('#191326','#2b2340');TERNO=('#5b2f86','#371b58')
def garrafa(c,y=-20): c.save();c.translate(0,y);forma(c,pol([(-15,-190),(15,-190),(17,-110),(44,-70),(46,120),(-46,120),(-44,-70),(-17,-110)]),'#2f7a4a',[(pol([(8,-200),(60,-200),(60,130),(12,130)]),'#1b5238')],'#0a1a14',5,8);c.drawRect(skia.Rect.MakeXYWH(-42,-30,84,90),tin('#e2d3a0'));c.drawPath(pol([(-34,-60),(-26,-66),(-26,-36),(-34,-36)]),tin('#bff0c8'));c.drawRect(skia.Rect.MakeXYWH(-17,-206,34,24),tin('#b3202c'));c.restore()
def taca(c): c.save();c.translate(0,-120);c.drawPath(pol([(-3,40),(3,40),(3,150),(-3,150)]),tin('#dfe9ff'));forma(c,cur([(-46,-70),(46,-70),(38,10),(0,44),(-38,10)]),'#8fa9dd',[(pol([(-60,-34),(60,-34),(60,60),(-60,60)]),'#ffcf5a')],'#dfe9ff',5,0);c.restore()
def fone(c,luz=1.): c.save();c.translate(0,-50);forma(c,pol([(-52,-110),(52,-110),(52,110),(-52,110)]),'#14101f',(),'#4a4170',5,14);c.drawPath(pol([(-42,-96),(42,-96),(42,96),(-42,96)]),tin('#8fd0ff',a=luz,canto=8));c.restore()
# ---------------- Tião rico: mesmo rosto, magro, barba feita, terno roxo
def rico(c,t,yaw=0.,pit=0.,boca=0.,ab=1.,ox=0.,oy=0.,medo=0.,gira=0.,resp=0.,sorri=0.,lag=0.,pij=False,triste=0.,inteiro=False):
    h=Cab(yaw,pit);K='#0f0a1a';b=resp*8;tr=medo*2.4;c.save();c.translate(tr*math.sin(t*41),tr*.6*math.sin(t*37+1));grupo(c);A,A1,A2=('#7f9fd0','#5673a8','#3d5385') if pij else('#5b2f86','#42206a','#2a1348')
    forma(c,pol([(-110,200),(-230,262-b),(-300,350-b),(-300,560),(-205,800),(-215,1020),(215,1020),(205,800),(300,560),(300,350-b),(230,262-b),(110,200)] if inteiro else [(-110,200),(-230,262-b),(-330,350-b),(-372,560),(-330,1120),(330,1120),(372,560),(330,350-b),(230,262-b),(110,200)]),A,[(pol([(70,190),(420,190),(420,1120),(130,1120),(170,620),(110,380)]),A1),(pol([(270,250),(420,250),(420,1120),(270,1120),(300,560)]),A2)],K,5)
    forma(c,pol([(-88,236),(88,236),(44,560),(0,700),(-44,560)]),'#efe6d8' if not pij else TP,[(pol([(10,230),(100,230),(50,700),(20,700)]),'#b9aec0' if not pij else T1)],K);forma(c,pol([(-66,236),(66,236),(20,400),(0,440),(-20,400)]),TP,[(pol([(-70,236),(70,236),(40,310),(-50,300)]),T1)],K)
    if not pij:
        pm=skia.PathMeasure(cur([(-92,290),(-60,440),(0,520),(60,440),(92,290)],False),False)
        for i in range(12): r=pm.getPosTan(pm.getLength()*(i+.5)/12);c.save();c.translate(r[0].x(),r[0].y());c.rotate(math.degrees(math.atan2(r[1].y(),r[1].x())));c.drawPath(oval(0,0,17,9),tin('#6a4310',11));c.drawPath(oval(0,0,17,9),tin('#f0b93c',6));c.restore()
        c.drawPath(oval(0,548,32,32),tin('#6a4310'));c.drawPath(oval(0,548,26,26),tin('#f0b93c'));c.drawPath(oval(-7,540,9,9),tin('#fff0b0'))
    for s in(-1,1):
        forma(c,pol([(s*62,226),(s*150,230),(s*214,372),(s*158,410),(s*176,450),(s*20,760),(s*6,700),(s*84,420)]),'#7a45ad' if not pij else '#a8c2ea',[(pol([(s*150,230),(s*230,372),(s*160,420),(s*180,450),(s*20,770),(s*120,430)]),A1)],K,5)
        traco(c,[(s*300,440),(s*284,600),(s*300,760)],A2,8)
    if not pij: c.drawPath(pol([(150,520),(232,500),(224,560),(196,540),(176,572)]),tin('#e8412f',canto=4))
    c.save();c.translate(0,240);c.rotate(gira);c.translate(0,-240);jw=boca*28;q=.84;HH=lambda P,d=40:h([(x*q,y) for x,y in P],d)
    forma(c,pol(HH([(-178,20),(-186,-90),(-150,-200),(-70,-250),(0,-262),(70,-250),(150,-200),(186,-90),(178,20)],4)),'#1b1424',[(pol(HH([(40,-280),(260,-280),(260,80),(120,80),(130,-150)],4)),'#0e0a14')],K,4,14)
    for s in(-1,1): x=s*150-yaw*28;c.save();c.translate(x,0-pit*14);c.scale(1-.5*max(0,yaw*s),1);forma(c,cur([(0,-40),(s*34,-50),(s*46,-10),(s*28,36),(0,40)]),TP,[(cur([(s*8,-20),(s*28,-28),(s*30,4),(s*12,22)]),T2)],K,4,0);c.drawPath(oval(s*22,36,7,7),tin('#fff0b0'));c.restore()
    forma(c,pol(HH([(-150,-170),(-60,-196),(60,-196),(150,-170),(178,-60),(172,60),(120,180+jw),(50,232+jw),(-50,232+jw),(-120,180+jw),(-172,60),(-178,-60)],8)),TP,[(pol(HH([(50,-200),(220,-200),(220,240),(60,240),(110,100),(80,0),(112,-80)],22)),T1),(pol(HH([(146,-200),(240,-200),(240,240),(120,240),(158,60)],16)),T2),(pol(HH([(-190,-50),(-160,-90),(-140,20),(-120,90),(-190,70)],14)),T3)],K,5,14)
    for i in range(2 if medo<.3 else 3): traco(c,HH([(-70,-128+i*19-medo*8),(-24,-138+i*19-medo*10),(26,-136+i*19-medo*10),(72,-126+i*19-medo*8)],40),T2,5)
    for s in(-1,1):
        forma(c,cur(HH([(s*16,-40),(s*60,-84),(s*122,-66),(s*136,-20),(s*100,28),(s*44,26)],42)),T2,canto=0);e=1+.18*medo;olho(c,h,s*63,-26,41*e,36*e,ab,ox,oy,'#5a3a22','#f1eee0',TP,T1,brilha=False,tilt=s*-3,d=52,r=.62-.20*medo);traco(c,HH([(s*34,28),(s*78,42),(s*122,20)],46),T2,6)
        y=-92-24*medo-10*triste;forma(c,pol(HH([(s*18,y+10-34*max(medo,triste)),(s*60,y-18-10*medo),(s*112,y-8),(s*152,y+22+10*medo),(s*146,y+34+10*medo),(s*108,y+16),(s*60,y+10),(s*24,y+28-32*max(medo,triste))],56)),'#1b1424',canto=6)
    by=134;A=12+boca*54;w=54-boca*6+sorri*16;u=6*medo+8*triste-22*sorri
    forma(c,pol(HH([(-120,120),(-70,112),(-66,176+jw),(0,196+jw),(66,176+jw),(70,112),(120,120),(108,190+jw),(46,240+jw),(-46,240+jw),(-108,190+jw)],34)),'#1f1728',[(pol(HH([(20,100),(140,100),(140,260),(20,260)],34)),'#120d1a')],K,4,8)
    forma(c,pol(HH([(-w,by+u),(-w*.5,by-12+u*.2),(w*.5,by-12+u*.2),(w,by+u),(w*.75,by+A*.8),(0,by+A+sorri*8),(-w*.75,by+A*.8)],54)),'#2a0a18',[(pol(HH([(-44,by+A*.6),(0,by+A*.42),(44,by+A*.6),(40,by+100),(-40,by+100)],54)),'#a63b48')],'#0d0812',6,10)
    if boca>.12 or medo>.4 or sorri>.2:
        for i in range(-2,3): x=i*20;c.drawPath(pol(HH([(x-9.5,by-11+u*.2),(x+9.5,by-11+u*.2),(x+8,by+4+min(12,A*.24)),(x-8,by+4+min(12,A*.24))],54)),tin('#f0b93c' if i==-1 else '#f4efe2',canto=3))
    forma(c,pol(HH([(0,92),(50,88),(98,106),(112,124),(60,118),(0,112),(-60,118),(-112,124),(-98,106),(-50,88)],58)),'#1f1728',(),K,3,6)
    forma(c,cur(HH([(-16,-30),(18,-30),(34,24),(62,56),(46,86),(0,94),(-46,86),(-60,56),(-32,24)],74)),'#8a5140',[(pol(HH([(12,-40),(90,-40),(90,110),(10,110),(30,50)],74)),T1),(cur(HH([(-36,48),(-18,38),(-14,56),(-32,64)],74)),T3)],T2,5,0)
    for s in(-1,1): c.drawPath(oval(*HH([(s*28,80)],72)[0],11,6),tin('#1a0d16'))
    if medo>.2:
        for i,(x,y0,fs) in enumerate(((-118,-120,0),(104,-90,.45),(-150,10,.7),(134,30,.25),(60,-150,.6))): uu=(t*.6+fs)%1;X,Y=HH([(x,y0+110*uu*uu)],40)[0];a=min(1,uu*6)*(1-uu)**.4;c.drawPath(cur([(X,Y-18),(X+9,Y+4),(X,Y+13),(X-9,Y+4)]),tin('#bfe0ff',a=a))
    if lag>0:
        for s,fs in((-1,0),(1,.4)): uu=(t*.42+fs)%1;X,Y=HH([(s*78,14+170*uu**1.4)],50)[0];c.drawPath(cur([(X,Y-26),(X+11,Y+4),(X,Y+17),(X-11,Y+4)]),tin('#cfeaff',a=lag*(1-uu*.6)));traco(c,HH([(s*78,8),(s*80,60),(s*76,14+170*uu**1.4)],50),'#9cc8f0',5)
    c.restore();fecha(c);c.restore()
# ---------------- mulheres e filha
PK=(('#7a4636','#55303a','#371e2e','#a4694f'),('#a8694a','#7c4640','#54303a','#cf916c'),('#5a3530','#3f2430','#2a1726','#80503f'))
def mulher(c,t,pele=0,cabelo='longo',roupa=('#b3202c','#7d1326'),yaw=0.,pit=0.,boca=0.,ab=1.,ox=0.,oy=0.,sorri=0.,choro=0.,gira=0.,resp=0.,crianca=False,cc='#1b1424',lab='#a8323f',corpo=True):
    h=Cab(yaw,pit);A,A1,A2,A3=PK[pele];K='#120d1c';b=resp*8;hs=mistura(cc,'#07050f',.45);hl=mistura(cc,'#8a78b8',.30);grupo(c);bal=8*math.sin(t*1.6)
    if cabelo=='longo': forma(c,cur([(-120,-190),(0,-238),(120,-190),(190,-60),(196,120),(214+bal,330),(140+bal,400),(-140+bal,400),(-214+bal,330),(-196,120),(-190,-60)]),cc,[(pol([(60,-240),(260,-240),(260,420),(110,420)]),hs)],K,5,0)
    if cabelo=='afro': n=22;forma(c,pol([(math.cos(a)*(252 if i%2 else 232),-70+math.sin(a)*(232 if i%2 else 214)) for i,a in enumerate(np.linspace(0,2*math.pi,2*n,endpoint=False))]),cc,[(cur([(70,-320),(290,-200),(290,120),(110,170),(180,-60)]),hs),(cur([(-230,-130),(-150,-260),(-60,-290),(-140,-200),(-200,-80)]),hl)],K,5,16)
    if cabelo=='puffs':
        for s in(-1,1): forma(c,pol([(s*168+math.cos(a)*(98 if i%2 else 86),-168+bal*.4*s+math.sin(a)*(98 if i%2 else 86)) for i,a in enumerate(np.linspace(0,2*math.pi,26,endpoint=False))]),cc,[(oval(s*168+44,-140,70,80),hs)],K,5,10);c.drawPath(oval(s*122,-118,24,24),tin('#ffb02e'))
    if corpo:
        w=.72 if crianca else 1.;forma(c,pol([(-70*w,200),(-190*w,268-b),(-262*w,360-b),(-290*w,620),(-300,1120),(300,1120),(290*w,620),(262*w,360-b),(190*w,268-b),(70*w,200)]),roupa[0],[(pol([(50*w,190),(330,190),(330,1120),(100,1120),(140*w,620),(80*w,380)]),roupa[1])],K,5);forma(c,cur([(-104*w,236),(0,226),(104*w,236),(70*w,300),(0,322),(-70*w,300)]),A,[(cur([(-90*w,236),(90*w,236),(40*w,290),(-60*w,282)]),A1)],K,4,0)
        for s in(-1,1): traco(c,[(s*216*w,430),(s*206*w,600),(s*226*w,820)],mistura(roupa[1],'#07050f',.35),8)
    forma(c,pol([(-52,120),(52,120),(58,250),(0,276),(-58,250)]),A1,(),K,4)
    c.save();c.translate(0,230);c.rotate(gira);c.translate(0,-230);jw=boca*22
    for s in(-1,1): x=s*146-yaw*26;c.save();c.translate(x,8);c.scale(1-.5*max(0,yaw*s),1);forma(c,cur([(0,-34),(s*28,-40),(s*38,-6),(s*22,30),(0,34)]),A,(),K,4,0);not crianca and(c.drawPath(oval(s*18,62+3*math.sin(t*2.3),15,20),tin('#6a4310',9)),c.drawPath(oval(s*18,62+3*math.sin(t*2.3),15,20),tin('#f0b93c',5)));c.restore()
    forma(c,cur(h([(-126,-150),(0,-186),(126,-150),(158,-30),(140,84),(74,176+jw),(0,204+jw),(-74,176+jw),(-140,84),(-158,-30)],10)),A,[(cur(h([(60,-200),(220,-200),(220,240),(40,240),(96,110),(66,20),(100,-80)],24)),A1),(cur(h([(-170,-40),(-140,-80),(-122,20),(-104,80),(-160,60)],16)),A3)],K,5,0)
    for s in(-1,1):
        forma(c,cur(h([(s*20,-30),(s*62,-68),(s*116,-52),(s*122,-6),(s*84,26),(s*38,18)],42)),A2,canto=0);e=1.12 if crianca else 1.;olho(c,h,s*66,-18,40*e,35*e,ab,ox,oy,'#6a4020','#f4f1e6',A,A1,brilha=False,tilt=s*-6,d=52,r=.66)
        yy=-18-35*e+70*e*(1-ab)*.9
        if not crianca:
            for j in range(3): traco(c,h([(s*(92+j*9),yy+8+j*7),(s*(106+j*11),yy-4+j*6),(s*(114+j*13),yy-18+j*7)],54),K,6)
        y=-78-12*choro;traco(c,h([(s*26,y+12-22*choro),(s*70,y-12),(s*122,y+10+8*choro)],54),cc,15 if not crianca else 11)
    if cabelo in('longo','coque','puffs','tranca'): forma(c,cur(h([(-160,-10),(-152,-120),(-70,-204),(0,-214),(70,-204),(152,-120),(160,-10),(128,-86),(60,-134),(-20,-138),(-90,-104),(-136,-60)],22)),cc,[(pol(h([(40,-220),(200,-220),(200,20),(90,20),(110,-120)],22)),hs),(cur(h([(-120,-130),(-60,-180),(0,-190),(-50,-160),(-104,-104)],22)),hl)],K,5,0)
    if cabelo=='coque': forma(c,cur([(-74,-236),(0,-292),(74,-236),(50,-184),(-50,-184)]),cc,[(oval(40,-220,46,60),hs)],K,5,0)
    if cabelo=='afro': forma(c,cur(h([(-160,0),(-160,-110),(-70,-200),(70,-200),(160,-110),(160,0),(120,-96),(40,-132),(-40,-132),(-120,-96)],20)),cc,(),None,4,0)
    by=112;A_=9+boca*42;w=38-boca*6+sorri*20;u=-16*sorri+12*choro;forma(c,cur(h([(-w,by+u),(-w*.4,by-13),(0,by-7),(w*.4,by-13),(w,by+u),(w*.55,by+A_+9),(0,by+A_+14),(-w*.55,by+A_+9)],56)),lab if not crianca else A2,(),K,4,0);forma(c,cur(h([(-w*.8,by+u*.8),(0,by-1),(w*.8,by+u*.8),(w*.4,by+A_*.8+2),(0,by+A_+2),(-w*.4,by+A_*.8+2)],57)),'#2a0a18',canto=0)
    if boca>.15 or sorri>.3: c.drawPath(pol(h([(-w*.62,by+u*.55),(0,by),(w*.62,by+u*.55),(w*.5,by+5+min(9,A_*.25)),(-w*.5,by+5+min(9,A_*.25))],57)),tin('#f7f3ea',canto=5))
    forma(c,cur(h([(-10,-16),(12,-16),(22,30),(36,52),(24,68),(0,72),(-24,68),(-34,52),(-20,30)],70)),A,[(pol(h([(6,-20),(60,-20),(60,80),(4,80),(18,40)],70)),A1)],A2,4,0)
    if choro>.2:
        for s,fs in((-1,0),(1,.45)): uu=(t*.55+fs)%1;X,Y=h([(s*76,16+150*uu**1.4)],50)[0];traco(c,h([(s*74,10),(s*80,60),(s*76,16+150*uu**1.4)],50),'#9cc8f0',5);c.drawPath(cur([(X,Y-22),(X+10,Y+4),(X,Y+15),(X-10,Y+4)]),tin('#cfeaff',a=1-uu*.5))
    c.restore();fecha(c)
def exuP(c,t,f=None,luz=0.,**k):
    """Exu de corpo inteiro, de frente. (0,0)=rosto, sola em y=1500; f = fase do passo para a câmera"""
    grupo(c)
    for s in(-1,1):
        up=0. if f is None else max(0,math.sin(2*math.pi*f+(0 if s>0 else math.pi)));Y=1500-up*92;X=s*92;forma(c,pol(tubo([(s*70,900),(s*(82+18*up),1190-up*30),(X,Y-46)],[165,130,104])),'#2a2338',[(pol(tubo([(s*70+44,900),(s*(82+18*up)+38,1190-up*30),(X+30,Y-46)],[90,70,56])),'#17111f')],'#07050d',5,12);forma(c,pol([(X-52,Y-66),(X+52,Y-66),(X+66+s*10,Y-14),(X+56+s*10,Y+16),(X-56+s*10,Y+16),(X-66+s*10,Y-14)]),'#3a2320',[(pol([(X-80,Y+2),(X+90,Y+2),(X+90,Y+30),(X-80,Y+30)]),'#0d0915'),(oval(X-20,Y-34,22,9),'#8a5a40')],'#07050d',5,14)
    fecha(c);b=0. if f is None else 13*abs(math.sin(2*math.pi*f));c.save();c.translate(0,-b);c.rotate(0 if f is None else 1.6*math.sin(2*math.pi*f));exu(c,t,**k)
    if luz>0: [(rad(c,s*68+k.get('yaw',0)*50,-34,130,'#ff7a1a',.85*luz),c.drawPath(oval(s*68+k.get('yaw',0)*50,-34,26,15),tin('#ffd978',a=luz))) for s in(-1,1)]
    c.restore()
