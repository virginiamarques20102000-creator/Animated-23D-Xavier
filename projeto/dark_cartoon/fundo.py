"""fundo.py — encruzilhada à noite em planos que andam separados: céu, lua, nuvens, morros, árvores, cerca, névoa, poeira"""
from tinta import *
def ceu(c,t,ca=(0,0),lua=(560,520,300)):
    g=skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(0,H)],[C('#0b1230'),C('#1a2d68'),C('#36549c'),C('#5b6fb0')],[0,.38,.72,1]));c.drawRect(skia.Rect.MakeLTRB(-400,-400,W+400,H+500),g);r=random.Random(4)
    for i in range(110): x=(r.random()*1300-100+ca[0]*.05)%1300-100;y=r.random()*1150;s=r.choice((1.5,2,2.6,3.6));c.drawPath(oval(x,y+ca[1]*.05,s,s),tin('#dfe9ff',a=.35+.45*abs(math.sin(t*(.8+r.random()*1.6)+i))))
    x,y,R=lua[0]+ca[0]*.10,lua[1]+ca[1]*.10,lua[2];rad(c,x,y,R*2.5,'#6f9cff',.60);rad(c,x,y,R*1.45,'#a8c4ff',.40);m=oval(x,y,R,R);c.save();c.clipPath(m,skia.ClipOp.kIntersect,True);c.drawPath(m,tin('#7f9ad2'));c.drawPath(oval(x+R*.10,y-R*.04,R*.98,R*.98),tin('#a9bee6'));c.drawPath(oval(x+R*.17,y-R*.07,R*.95,R*.96),tin('#cfdcf3'))
    for a,b,s in((-.36,-.26,.20),(.22,-.46,.12),(.38,.08,.24),(-.52,.20,.09),(-.16,.42,.17),(.04,-.02,.07),(.10,.66,.11),(-.08,-.66,.08)): c.drawPath(oval(x+a*R,y+b*R,s*R,s*R),tin('#93abd9'));c.drawPath(oval(x+a*R+s*R*.12,y+b*R+s*R*.12,s*R*.86,s*R*.86),tin('#b4c7ea'))
    c.restore()
def nuvem(c,x,y,w,a,cor,s):
    r=random.Random(s);n=9;T_=[(x-w/2+w*i/n,y-a*(.25+.75*r.random())*math.sin(math.pi*(i+.3)/(n+.6))) for i in range(n+1)];B_=[(x+w/2-w*i/n,y+a*.5*(.3+.7*r.random())*math.sin(math.pi*(i+.3)/(n+.6))) for i in range(n+1)];c.drawPath(cur(T_+B_),tin(cor))
def nuvens(c,t,ca,frente=False):
    for i,(x,y,w,a,v,cor,f) in enumerate(((180,300,520,46,9,'#1b2f6c',0),(900,430,620,54,-7,'#223a7d',0),(300,690,760,60,12,'#1a2c66',0),(980,800,560,50,-10,'#1f3574',0),(520,560,420,30,16,'#2a4488',1),(80,900,640,60,8,'#22397c',0))): nuvem(c,(x+v*t*2.2+ca[0]*.18+600)%2300-600,y+ca[1]*.15,w,a,cor,i)
def arvore(c,x,y,e,cor,t,s,lado=1,luz=None):
    """árvore seca e torta, galhos balançam"""
    r=random.Random(s);c.save();c.translate(x,y);c.scale(e*lado,e)
    def galho(p,an,L,w,n):
        bal=.018*math.sin(t*1.1+n*1.3+s)*(6-n);q=[p];a=an+bal;m=4
        for i in range(m): a+=r.uniform(-.24,.24);q.append((q[-1][0]+math.sin(a)*L/m,q[-1][1]-math.cos(a)*L/m))
        P=pol(tubo(q,[w,w*.72,w*.5]));c.drawPath(P,tin(cor,canto=4))
        if luz and w>14: c.drawPath(pol(tubo([(u-w*.32*(1-.4*i/m),v) for i,(u,v) in enumerate(q)],[w*.12,w*.08])),tin(luz))
        if n>1:
            for d in((-.62,.50) if n<4 else (-.5,.12,.62)): galho(q[-1],a+d+r.uniform(-.2,.2),L*r.uniform(.60,.78),w*.52,n-1)
            if n>2: galho(q[2],a+r.choice((-1,1))*.95,L*.5,w*.34,n-2)
    galho((0,30),.08,330,74,5);c.drawPath(pol([(-92,44),(-40,-26),(36,-30),(96,44)]),tin(cor,canto=8));c.restore()
def morros(c,ca,cores=('#2b4589','#1e3370','#152452')):
    for k,(y,am,s) in enumerate(((1190,70,3),(1270,90,7),(1370,60,11))): r=random.Random(s);P=[(-300+i*150+ca[0]*(.25+.13*k),y-am*r.random()+ca[1]*.3) for i in range(14)];c.drawPath(pol(P+[(2200,H+300),(-500,H+300)]),tin(cores[k],canto=34))
def nevoa(c,t,y,a,cor='#8fb0f0',v=22,s=0):
    for i in range(6): x=((i*330+v*t*(1+.2*i)+s*170)%2100)-500;rad(c,x,y+34*math.sin(t*.5+i+s),560,cor,a*.62,ex=.34)
def poeira(c,t,ca=(0,0),n=60,s=1,cor='#dbe7ff',tam=1.):
    """flocos/poeira na frente da lente: perto = grande e desfocado"""
    r=random.Random(s)
    for i in range(n): z=r.random()**2;x=(r.random()*1300+t*(14+50*z)+28*math.sin(t*.8+i)+ca[0]*(.4+1.1*z))%1300-110;y=(r.random()*2100+t*(26+95*z)+ca[1]*(.4+z))%2100-90;R=(2.2+13*z)*tam;c.drawPath(oval(x,y,R,R*.92),tin(cor,blur=.6+4.5*z,a=.75-.38*z))

def estrada(c,t,ca):
    """chão da encruzilhada com cerca, capim e velas"""
    X=ca[0];c.drawPath(pol([(-600,1500),(1700,1480),(1700,2300),(-600,2300)]),tin('#101d49',canto=20));c.drawPath(cur([(430+X*.5,1498),(620+X*.5,1498),(760+X*.75,1580),(1500+X,1760),(1700+X,2300),(-700+X,2300),(-420+X,1760),(300+X*.7,1590)]),tin('#2f4687'));c.drawPath(cur([(470+X*.5,1500),(570+X*.5,1500),(620+X*.75,1590),(980+X,1790),(1100+X,2300),(-100+X,2300),(120+X,1790),(380+X*.7,1590)]),tin('#3d5699'))
    r=random.Random(9)
    for i in range(26): x=r.uniform(-300,1500)+X;y=r.uniform(1600,1960);w=r.uniform(20,90);c.drawPath(oval(x,y,w,w*.13),tin('#253a78'))
    for i in range(12):
        x=-420+i*170+X*.62;y=1500+(i%3)*5
        if 330<x<760: continue
        a=(i*37%11-5)*.9;c.save();c.translate(x,y);c.rotate(a);forma(c,pol([(-11,-118),(0,-138),(11,-118),(12,26),(-12,26)]),'#0d1636',[(pol([(3,-140),(20,-140),(20,40),(3,40)]),'#080e26')]);c.restore()
        if not 160<x<700: c.drawPath(pol([(x-6,y-92),(x+176,y-84+(i%2)*10),(x+176,y-68+(i%2)*10),(x-6,y-76)]),tin('#0d1636'));c.drawPath(pol([(x-6,y-48),(x+176,y-40),(x+176,y-26),(x-6,y-34)]),tin('#0d1636'))
def capim(c,t,ca,y=1960,cor='#070c22',s=2):
    r=random.Random(s)
    for i in range(90): x=-250+i*18+ca[0]*1.35+r.uniform(-8,8);h=r.uniform(70,230)*(1.2-.75*math.exp(-((x-560)/330)**2));b=18*math.sin(t*1.3+x*.012)+r.uniform(-26,26);c.drawPath(pol([(x-9,y+400),(x+b*.4,y-h*.55),(x+b,y-h),(x+b*.4+9,y-h*.5),(x+11,y+400)]),tin(cor))
def vela(c,x,y,t,cor='#b3202c',e=1.,s=0):
    c.save();c.translate(x,y);c.scale(e,e);f=math.sin(t*9+s)*.5+math.sin(t*14.3+s*2)*.5;rad(c,0,-120,230,'#ff9a3a',.42+.06*f);rad(c,0,6,190,'#ff9a3a',.30,ex=.25);forma(c,pol([(-20,-86),(-8,-92),(12,-88),(20,-80),(22,0),(-22,0)]),cor,[(pol([(4,-100),(30,-100),(30,10),(4,10)]),mistura(cor,'#1a0716',.5))],'#0b0714',4,5);c.drawPath(pol([(-20,-84),(-14,-60),(-8,-84),(2,-50),(8,-84)]),tin(mistura(cor,'#ffffff',.35),canto=4));c.drawPath(cur([(0,-92),(-15,-114),(-6+f*5,-140),(4+f*10,-172-f*8),(9+f*4,-138),(15,-112)]),tin('#ff8a1e'));c.drawPath(cur([(0,-94),(-8,-112),(2+f*5,-142),(8,-112)]),tin('#fff0a8'));c.restore()
