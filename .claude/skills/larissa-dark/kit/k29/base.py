from bichos import *
from bichos import _r,_t,_P
import elenco
def po(q,t,n=50,cor='#ffd8a0',a=.4):
    def f(c):
        r=np.random.default_rng(3);P=r.random((n,3));o=q.cam.o
        for u,b,z in P: x=o[0]+((u+.02*math.sin(t+b*9))%1-.5)*2200;y=o[1]+((b+t*.012)%1-.5)*2400;X,Y,Z=q.cam.p((x,y,o[2]+150+z*1800));_r(c,X,Y,7*q.cam.f/Z,cor,a*(.4+.6*math.sin(t*2+u*40)**2))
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
def costas(c,t,k,g=0.,pernas=True):
    pl,cb,est,ro,_,lg=EST[k];A,S,E,Z=elenco._P[pl];RS=mistura(ro,'#4a5490',.62);u=math.sin(t*4);CAc=ro if k in(8,9) else '#cfc4b0'
    if pernas: [(membro(c,[(s*78,860),(s*82,1150),(s*80,1440)],[180,136,110],CAc,mistura(CAc,'#1a2050',.55)),forma(c,cur([(s*80-50,1410),(s*80+50,1410),(s*80+58,1500),(s*80-58,1500)]),'#3a2620',(),1,3,0)) for s in(-1,1)]
    if g: membro(c,[(200,420),(330,240),(300,-60+60*u)],[100,86,70],A,S);palco._mao0(c,300,-90+60*u,8,'punho',(A,S,'#1d0e14'),.86,t,None,1)
    forma(c,cur([(-80,190),(-190,240),(-280,320),(-290,600),(-262,1000),(262,1000),(290,600),(280,320),(190,240),(80,190)]),ro,[(cur([(60,190),(400,250),(400,1050),(120,1050),(170,640)]),RS)],1,4,0);forma(c,pol([(-66,120),(66,120),(76,250),(-76,250)]),S,(),1,3,8);c.save();c.rotate(4*u);[forma(c,oval(s*150*lg,10,26,38),A,(),1,3,0) for s in(-1,1)];R=190 if est in(2,3) else 156;forma(c,cur([(0,-226),(R*.7,-180),(R,-60),(R*.9,90),(R*.6,300 if est==2 else 176),(0,330 if est==2 else 190),(-R*.6,300 if est==2 else 176),(-R*.9,90),(-R,-60),(-R*.7,-180)]),cb,[(cur([(40,-240),(240,-200),(240,300),(60,330),(110,40)]),mistura(cb,'#000000',.55))],1,4,0);[traco(c,[(x,-150),(x*1.2,-20),(x*1.1,100)],mistura(cb,'#9aa4d0',.25),6) for x in(-80,-20,50)];c.restore()
