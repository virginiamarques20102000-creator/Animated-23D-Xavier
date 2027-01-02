"""cena.py ini passo | v t… — encruzilhada no estilo dark cartoon"""
import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/d8')
from gente import *
from fundo import *
import json
B='/tmp/claude-0/s/651813703852/scratchpad/';FPS=24;PV=json.load(open(B+'p7/palavras.json'))
V=dict(a=1.,á=1.,ã=.85,e=.62,é=.75,ê=.6,i=.40,í=.40,o=.72,ó=.9,õ=.7,ô=.7,u=.38,ú=.4,m=0.,b=0.,p=0.,f=.12,v=.12)
def _b(n,t):
    for w,a,b in PV[n]:
        b=min(b,a+.75)
        if a-.02<=t<b: l=[c for c in w.lower() if c.isalpha()];return V.get(l[min(len(l)-1,max(0,int((t-a)/(b-a)*len(l))))],.30)
    return 0.
def boca(n,t): return sum(_b(n,t+d*.036)*k for d,k in((-2,.1),(-1,.22),(0,.36),(1,.22),(2,.1)))
def enf(n,t): return sum(math.exp(-((t-a-.10)/.13)**2)*min(1,.35+(b-a)) for w,a,b in PV[n])      # cabeça acompanha as palavras fortes
def pis(t,*q): return 1-max([max(0,1-abs(t-x)/.09) for x in q]+[0])
def cam(c,x,y,z,r=0.): c.translate(W/2,H/2);c.scale(z,z);c.rotate(r);c.translate(-x,-y)
def ini(c,t,lua,ca,arv=True):
    ceu(c,t,ca,lua);nuvens(c,t,ca);morros(c,ca)
    if arv: arvore(c,70+ca[0]*.5,1430,1.15,'#0e1738',t,3,1,'#2a3f82');arvore(c,1050+ca[0]*.5,1410,.95,'#0f1a40',t,8,-1,'#2a3f82')
def s1(c,t,d):
    """Tião, bêbado, pede socorro para o céu"""
    s=t-.55;b=boca('h0_0',s);z=1.02+.07*sm(0,d,t);cam(c,540,960,z,.6*math.sin(t*.9));ca=(-14*t,10*t);ini(c,t,(700,470,290),ca);nevoa(c,t,1430,.25);sob=sm(.2,.7,t)*(1-sm(2.25,2.6,t));me=.25+.55*sob
    c.save();c.translate(520+26*math.sin(t*1.25),1010+8*math.sin(t*2));c.rotate(3.2*math.sin(t*1.25+.3));c.scale(1.12,1.12);tiao(c,t,yaw=.18+.35*sob+.12*noi(t,2),pit=.25-1.0*sob-.10*enf('h0_0',s)+.10*math.sin(t*1.6),boca=b,ab=pis(t,.35,2.35),ox=.5*sob+.2*noi(t*.7,1),oy=-.9*sob,medo=me,gira=-7*sob+4*math.sin(t*1.25-.4),resp=math.sin(t*2.6),sono=.75*(1-sob));c.restore();nevoa(c,t,1880,.25,s=2);poeira(c,t,ca)
def s2(c,t,d):
    """o Exu chega andando pela estrada"""
    P=330;cic=1.12;e=.47;X=(d-t)*(2*P/cic)*e+22*(d-t);cam(c,540,1010+30*sm(0,d,t),1.05+.13*sm(0,d,t));ca=(40-22*t,0);ini(c,t,(560,760,400),ca);nevoa(c,t,1490,.35);estrada(c,t,(ca[0],0))
    for i,(x,y,co) in enumerate(((150,1690,'#b3202c'),(300,1610,'#e9e6dc'),(890,1630,'#b3202c'),(985,1720,'#241a2c'))): vela(c,x+ca[0]*.9,y,t+5*i,co,.8*sm(.25*i,.25*i+.15,t)+.001,i)
    f=t/cic+.1;bob=9*math.cos(4*math.pi*(f-.045));gx=560+X;ch=1700;c.save();c.translate(gx,ch-1500*e);c.scale(-e,e);rad(c,40,1515,520,'#050816',.75,skia.BlendMode.kSrcOver,.10)
    grupo(c);pernas(c,f,P,'#2a2338','#17111f','#3a2320',hy=960,chao=1500);c.restore();c.translate(0,bob);c.rotate(1.3*math.sin(2*math.pi*f));exu(c,t,yaw=.62,pit=.1,ab=pis(t,1.6)*.8,vento=-.9+.45*math.sin(4*math.pi*f),resp=math.sin(t*2),sobr=-.2,gira=1.4*math.sin(4*math.pi*(f-.1)),ox=.2);c.restore();nevoa(c,t,1900,.30,s=1);capim(c,t,ca);poeira(c,t,ca,70)
def s3(c,t,d):
    """rosto do Exu: 'Eu tiro. Mas palavra dada comigo não volta.'"""
    s=t-.25;b=boca('e1_0',s);en=enf('e1_0',s);z=1.0+.20*sm(0,d,t);cam(c,560,930-30*sm(0,d,t),z,-.7+1.2*sm(0,d,t));ca=(-9*t,0);ini(c,t,(640,560,340),ca);nevoa(c,t,1420,.25);br=sm(1.0,1.75,t)
    c.save();c.translate(610,985);c.scale(1.04,1.04);exu(c,t,yaw=-.40+.45*sm(1.35,2.0,t)+.10*noi(t*.8,4)-.2*sm(3.1,3.6,t),pit=-.05+.16*en+.08*noi(t,1),boca=b,ab=pis(t,.12,1.55,3.3)*(.72+.14*en),ox=-.35+.4*sm(1.3,1.9,t),braco=max(.001,br*(1+.05*noi(t*1.6,3))),gira=-2+4*sm(1.4,2.1,t)+1.4*noi(t*.9,2),sobr=.55*en-.1,resp=math.sin(t*1.9),vento=.4*noi(t*.7,7),sorri=.5*sm(3.7,4.2,t));c.restore();nevoa(c,t,1880,.22,s=3);poeira(c,t,ca)
def s4(c,t,d):
    """os dois: 'O que você me dá?'"""
    s=t+4.15;b=boca('e1_0',s) if s>4.9 else 0;en=enf('e1_0',s) if s>4.9 else 0;cam(c,540+30*sm(0,d,t),960,1.10-.09*sm(0,d,t));ca=(18*t-30,0);ini(c,t,(520,520,330),ca);nevoa(c,t,1430,.28);r=sm(2.6,3.2,t)
    c.save();c.translate(262-16*r,1235);c.scale(.80,.80);tiao(c,t+3,yaw=.62-.25*sm(2.75,3.2,t),pit=-.16+.14*r+.05*noi(t*2,3),boca=.10+.38*sm(.5,.9,t)*(1-sm(1.6,2.1,t))+.25*r,ab=pis(t,.45,1.9,2.05),ox=.9-.7*r,oy=-.35+.4*r,medo=.75+.25*r,gira=-3-3*r,resp=math.sin(t*4.5));c.restore()
    c.save();c.translate(735+14*math.sin(t*.8),985);c.scale(.90,.90);exu(c,t+3,yaw=-.75+.18*sm(.7,1.2,t)-.05*noi(t,3),pit=.10+.15*en,boca=b,ab=pis(t,.8,3.1)*.76,ox=-.7,oy=.3,gira=3+3*sm(.6,1.3,t),sobr=.8*sm(1.7,2.2,t)*(1-.4*r),resp=math.sin(t*1.9+1),vento=.4*noi(t*.7,2),sorri=.95*sm(2.7,3.1,t));c.restore();nevoa(c,t,1880,.25,s=3);poeira(c,t,ca)
CEN=[(s1,2.7),(s2,3.2),(s3,4.35),(s4,3.9)];TOT=sum(d for _,d in CEN)
def quadro(T,k=0):
    s=skia.Surface(W,H);c=s.getCanvas();t=T
    for f,d in CEN:
        if t<d or f is s4: break
        t-=d
    c.save();f(c,t,d);c.restore();v=skia.Paint(Shader=skia.GradientShader.MakeRadial((W/2,H*.47),1250,[C('#060a20',0),C('#060a20',.12),C('#04060f',.78)],[0,.52,1]));c.drawRect(skia.Rect.MakeWH(W,H),v);grao(c,int(T*8),.34);return s.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3]
if __name__=='__main__':
    import cv2
    if sys.argv[1]=='v': cv2.imwrite(B+'p6/m.jpg',np.hstack([cv2.resize(quadro(float(x)),(540,960),interpolation=cv2.INTER_AREA) for x in sys.argv[2:]]))
    else:
        for i in range(int(sys.argv[1]),int(TOT*FPS),int(sys.argv[2])): cv2.imwrite(B+f'd8/f/{i:04d}.png',quadro(i/FPS,i))
