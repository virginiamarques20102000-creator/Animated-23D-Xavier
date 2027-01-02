"""atores33.py — Caio astronauta (corpo inteiro com braços e pernas livres, costas, rosto de perto) e a Jurema da Central. 1000 un = 1 m"""
import sys;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/nv/k32']
from gente32 import *
from gente32 import _r,_t,_B
from motor import noi
S,C=math.sin,math.cos;rot=lambda a:np.array([C(math.radians(a)),S(math.radians(a))])
W1,W2='#eef1f5','#75809e';LG,LS='#f2b01e','#8a5208';ES,ES2='#2a3140','#0c1018'
JUR=len(E_);E_.append((3,'#8e2f3a',4,'#1f6f74',0,.99))
pisca=lambda T,s=0.:.03 if ((T+s)%3.1)<.11 else 1.
def ik(o,a,l1=235.,l2=215.,lado=1):
    """cotovelo/joelho: de o até a"""
    o=np.array(o,float);a=np.array(a,float);v=a-o;L=np.linalg.norm(v)+1e-6;u=v/L;L=min(L,(l1+l2)*.985);a=o+u*L;x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-x*x));return o+u*x+np.array([-u[1],u[0]])*h*lado,a
def dobras(T,p,d,r,n=3,p0=0.): u=un(d);q=pr(u);[T.risco([np.array(p)+u*(p0+i*26)-q*r*.8,np.array(p)+u*(p0+i*26+7),np.array(p)+u*(p0+i*26)+q*r*.8],W2,6,.9) for i in range(n)]
def anel(T,p,d,r,cor=LG,cs=LS,e=11): u=un(d);q=pr(u);p=np.array(p,float);T.peca([curva([p-q*r,p+u*5,p+q*r],[e]*3)],cor,cs,k=2,linha=5,brilho=.5)
def membroB(T,o,c,m,lado,funde=None,luva_='aberta',polegar=1,mdir=None):
    """braço do traje: manga grossa, dobras no cotovelo, faixa, punho de metal e luva"""
    d=un(np.array(m)-c) if mdir is None else un(mdir);mao(T,np.array(m)+d*4,d,1.34,LG,LS,polegar,luva_)
    T.peca(braco(o,c,m,1.12,1.18,lado),W1,W2,k=22,brilho=.35,**(dict(funde=funde) if funde else {}));a=un(np.array(c)-o);b=un(np.array(m)-c);dobras(T,np.array(c)-un(a+b)*30,a+b,48,3);anel(T,np.array(o)*.56+np.array(c)*.44,a,57,'#d8433a','#6a1420',12);anel(T,np.array(m)-b*6,b,38,'#aeb8c6','#4a5468',12)
def membroP(T,q,j,t,s,cor=(W1,W2),pe=None):
    d=un(np.array(t)-j);p=un(pe if pe is not None else d*.45+np.array([s*.55,.5]));t=np.array(t,float)
    T.peca([curva([t-d*20,t+d*26],[52,56]),curva([t+d*30,t+d*34+p*46,t+d*32+p*96],[50,48,36])],'#c6cedb','#4f5a76',k=18,brilho=.35);T.peca([curva([t+d*66-p*26,t+d*72+p*40,t+d*62+p*112],[13,13,11])],ES,ES2,k=2,linha=5)
    T.peca(perna(q,j,t,1.16,1.24,-s,-s*.4),cor[0],cor[1],k=26,brilho=.3);a=un(np.array(j)-q);dobras(T,np.array(j)-un(a+d)*34,a+d,58,3);anel(T,np.array(q)*.52+np.array(j)*.48,a,72,'#d8433a','#6a1420',12);anel(T,t-d*14,d,46,'#aeb8c6','#4a5468',12)
def casco_(c,frente,cor='#7fc8ff',lum=.5,quente=0.):
    """capacete; coordenadas da cabeça (olhos em 0,0)"""
    P=cur([(0,-296),(150,-262),(234,-150),(250,0),(222,130),(150,214),(0,240),(-150,214),(-222,130),(-250,0),(-234,-150),(-150,-262)])
    if not frente:
        Q=cur([(0,-338),(180,-298),(284,-168),(300,0),(272,160),(184,262),(0,292),(-184,262),(-272,160),(-300,0),(-284,-168),(-180,-298)]);forma(c,Q,W1,[(cur([(70,-340),(330,-300),(330,300),(60,300),(220,100),(230,-120)]),W2)],1,7,0);[forma(c,oval(s*290,10,34,70),'#c6cedb',[(oval(s*290+12,30,30,60),'#4f5a76')],1,5,0) for s in(-1,1)];c.drawPath(P,tin('#070a14'));c.save();c.clipPath(P,skia.ClipOp.kIntersect,True);_r(c,0,190,250,'#6fb4ff',.40);c.restore()
    else:
        c.save();c.clipPath(P,skia.ClipOp.kIntersect,True);c.drawPath(P,tin(cor,a=.07))
        for q,a_ in(([(-250,40),(-90,-300),(-28,-300),(-206,150)],.20),([(-180,190),(20,-300),(38,-300),(-160,214)],.14),([(236,-120),(214,120),(186,150),(214,-130)],.26)): c.drawPath(pol(q),tin('#ffffff',a=a_,blur=4))
        if quente: _r(c,120,-190,240,'#ff7a28',.55*quente);c.drawPath(oval(118,-188,58,40),_t('#ffd9a0',a=.55*quente,blur=6));c.drawPath(oval(118,-188,40,27),_t('#160406',a=.75*quente,blur=3))
        c.restore();c.drawPath(P,tin('#0a0610',26));c.drawPath(P,tin('#c08a1c',16));Z=skia.Path(P);Z.offset(-3,-4);c.drawPath(Z,tin('#ffe6a0',4,a=.85))
def cab_ast(T,x,y,g,t,gira=0.,quente=0.,**a):
    """cabeça dentro do capacete"""
    def f(c): casco_(c,False);c.save();P=cur([(0,-296),(150,-262),(234,-150),(250,0),(222,130),(150,214),(0,240),(-150,214),(-222,130),(-250,0),(-234,-150),(-150,-262)]);c.clipPath(P,skia.ClipOp.kIntersect,True);forma(c,cur([(-90,170),(90,170),(170,300),(-170,300)]),ES,(),1,4,0);c.scale(.93,.93)
    cabeca(T,x,y,g,CAIO,gira=gira,atras=f,frente=lambda c:(c.restore(),casco_(c,True,quente=quente)),**a)
def peito(T,x=0.,y=0.,mais=()):
    """tronco do traje, com painel e mangueiras; ombros em y=-260, quadril em 260"""
    OE,OD=(-190+x,-250+y),(190+x,-250+y);_,CT=tronco_n(T,(OE,OD),((-84,250),(84,250)),W1,W2,brilho=.35,g=1.16,mais=list(mais)+[curva([(-70,262),(70,262)],[92,92])],k=30);T.peca([curva([(-140,226),(0,246),(140,226)],[24,26,24],30)],LG,LS,k=3,linha=5,recorte=(CT,30),brilho=.4)
    [T.risco(P,W2,8) for P in([(-150+x,-120),(-110,-60),(-126,60)],[(150+x,-120),(112,-60),(128,60)],[(-100,160),(-40,176),(-4,164)],[(100,160),(44,178),(4,164)])]
    T.peca([curva([(-86+x,-60+y),(86+x,-60+y)],[62,62]),curva([(-86,20),(86,20)],[52,52])],'#c6cedb','#4f5a76',k=10,linha=6,brilho=.4);T.peca([curva([(-70+x,-66),(10,-66)],[30,30])],'#0d2a34','#04121a',k=2,linha=5);[T.peca([curva([(60+i*0+x,-86+i*40),(72+x,-86+i*40)],[13,13])],c,None,k=2,linha=4,brilho=.6) for i,c in enumerate(('#ff4a3a','#ffc22e','#3adf8a'))];[T.risco([(-92+x+i*26,-60),(-84+x+i*26,-84+(i%2)*26),(-72+x+i*26,-62)],'#5dffd0',6) for i in range(4)]
    for s in(-1,1): T.peca([curva([(s*92,14),(s*176,-10),(s*168,-150),(s*104,-236)],[17]*4,40)],'#d8433a' if s<0 else '#3a7ad8','#5a1420' if s<0 else '#142a5a',k=2,linha=5,brilho=.5)
    return OE,OD,CT
def mochila(T,x=0.,y=0.): T.peca([curva([(-150+x,-250+y),(-150,170)],[84,80]),curva([(150+x,-250+y),(150,170)],[84,80]),curva([(0,-270+y),(0,160)],[110,110])],'#c6cedb','#4f5a76',k=30,brilho=.3)
def solto(t,s=0.,pern=1.):
    """pernas boiando"""
    R=[]
    for q in(-1,1): a=C(t*1.15+q*1.1+s);b=S(t*1.0+q*.9+s);j=(q*(150+26*a)*pern,560+22*b);tt=(q*(118+44*b)*pern+20*a,880+36*a);R.append((q,(q*84,240),j,tt))
    return R
def astro(T,t,me=None,md=None,le=1,ld=-1,pe=None,mE='aberta',mD='aberta',gira=0.,boca=0.,medo=.4,ox=0.,oy=0.,yaw=0.,pit=0.,ab=None,sorri=0.,grito=0.,treme=0.,quente=0.,dE=None,dD=None,meio=None,cabx=0.,caby=0.):
    """corpo inteiro de frente; me/md = onde ficam os pulsos; meio(T) desenha algo entre o peito e os braços"""
    x=treme*6*S(t*59);y=8*S(t*1.5)+treme*5*S(t*47);P=pe or solto(t);mochila(T,x,y)
    for q,a,j,tt in P: membroP(T,a,j,tt,q)
    OE,OD,CT=peito(T,x,y);meio and meio(T)
    for o,m,l,mm,s,dd in((OE,me if me is not None else (-430+22*S(t*1.2),20+40*S(t*.9)),le,mE,-1,dE),(OD,md if md is not None else (440+20*S(t*1.1+1),-10+44*S(t*.8+2)),ld,mD,1,dD)): c,m=ik(o,m,lado=l);membroB(T,o,c,m,-s,(CT,30,(o[0]-s*36,o[1]+20),84,130),mm,-s,dd)
    T.peca([curva([(-120+x,-318+y),(0,-300+y),(120+x,-318+y)],[34,38,34],24)],'#aeb8c6','#4a5468',k=3,linha=6,brilho=.6);cab_ast(T,x+cabx,-566+y+caby,.84,t,gira=gira+2*S(t*1.1),quente=quente,ab=pisca(t) if ab is None else ab,boca=boca,medo=medo,ox=ox,oy=oy,yaw=yaw,pit=pit,sorri=sorri,grito=grito)
MC,MS='#3f7fb8','#142c4c'
def manga(T,P,r=74.,bico=True,n=70):
    """mangueira grossa sanfonada com bico de metal na ponta P[-1]"""
    q=curva(P,[r]*len(P),n);T.peca([q],MC,MS,k=4,linha=7,brilho=.55);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]
    for z in np.arange(26,d[-1]-70,40): i=min(n-2,int(np.searchsorted(d,z)));u=un(q[min(n-1,i+1),:2]-q[max(0,i-1),:2]);v=pr(u);T.risco([q[i,:2]-v*r*.93,q[i,:2]+u*16,q[i,:2]+v*r*.93],'#0e2038',9)
    if bico:
        u=un(q[-1,:2]-q[-4,:2]);e=q[-1,:2];v=pr(u)
        for k_,w_,r_,c1,c2 in((-34,1.22,20,LG,LS),(4,1.55,26,'#c6cedb','#4a5468'),(44,1.30,16,'#8f9bb0','#39435a')): T.peca([curva([e+u*k_-v*r*w_,e+u*k_+v*r*w_],[r_,r_])],c1,c2,k=2,linha=6,brilho=.7)
def abraca(T,t,boca=0.,medo=.5,ox=0.,oy=0.,forca=1.,**k):
    """agarrado numa mangueira maior do que ele, que sacode"""
    w=S(t*5.2)*forca;w2=S(t*3.7+1)*forca;P=[(-1100,1080),(-760,820+60*w2),(-420,560-50*w),(-60+30*w,130),(150+40*w2,-120),(470+60*w,-560+50*w2),(560+110*w2,-900+40*w)]
    astro(T,t,(250+30*w2,-150+18*w),(-170+24*w,130+10*w2),-1,1,mE='aberta',mD='aberta',dE=(.9,.45),dD=(-.95,-.1),boca=boca,medo=medo,ox=ox,oy=oy,treme=.5*forca,gira=-9+6*w,cabx=-46,meio=lambda T:manga(T,P,92.),**k)
def costas(T,t,treme=0.,me=None,md=None):
    """de costas: mochila e capacete"""
    x=treme*6*S(t*59);y=8*S(t*1.5)
    for q,a,j,tt in solto(t,.7): membroP(T,a,j,tt,q)
    OE,OD=(-190+x,-250+y),(190+x,-250+y);tronco_n(T,(OE,OD),((-84,250),(84,250)),W1,W2,brilho=.3,g=1.16,k=30,mais=[curva([(-70,262),(70,262)],[92,92])])
    for o,m,l,s in((OE,me or (-450+22*S(t*1.2),-20+40*S(t*.9)),1,-1),(OD,md or (450+20*S(t*1.1+1),-40+44*S(t*.8+2)),-1,1)): c,m=ik(o,m,lado=l);membroB(T,o,c,m,-s,None,'aberta',s)
    T.pinta(lambda c:(c.save(),c.translate(x,-566+y),c.rotate(2*S(t*1.1)),c.scale(.84,.84),forma(c,cur([(0,-338),(180,-298),(284,-168),(300,0),(272,160),(184,262),(0,292),(-184,262),(-272,160),(-300,0),(-284,-168),(-180,-298)]),W1,[(cur([(70,-340),(330,-300),(330,300),(60,300),(220,100),(230,-120)]),W2)],1,7,0),[forma(c,oval(s*290,10,34,70),'#c6cedb',[(oval(s*290+12,30,30,60),'#4f5a76')],1,5,0) for s in(-1,1)],traco(c,[(-170,-240),(-60,-300),(60,-300),(170,-240)],'#d8433a',16),traco(c,[(-250,130),(0,200),(250,130)],W2,9),c.restore()))
    mochila(T,x,y);T.peca([curva([(-110,-150),(110,-150)],[60,60]),curva([(-110,60),(110,60)],[60,60])],W1,W2,k=8,linha=6,brilho=.4);[T.risco([(-150,z),(0,z+6),(150,z)],W2,7) for z in(-60,-30,140)];[T.peca([curva([(s*200,190),(s*206,250)],[34,44])],ES,ES2,k=2,linha=5) for s in(-1,1)];T.peca([curva([(-60,-150),(60,-150)],[17,17])],'#d8433a','#6a1420',k=2,linha=5,brilho=.6);T.peca([curva([(100,60),(104,60)],[15,15])],'#3adf8a',None,k=2,linha=4)
def busto(T,t,boca=0.,medo=.5,ox=0.,oy=0.,yaw=0.,pit=0.,ab=None,gira=0.,treme=0.,quente=0.,sorri=0.,grito=0.,mao_=None):
    """rosto de perto; origem nos olhos"""
    x=treme*7*S(t*59);y=7*S(t*1.6)+treme*5*S(t*47);OE,OD=(-236+x*.4,400+y*.4),(236+x*.4,400+y*.4);T.peca([curva([(-190,380),(-190,760)],[100,90]),curva([(190,380),(190,760)],[100,90])],'#c6cedb','#4f5a76',k=30,brilho=.3)
    BR=[];_,CT=tronco_n(T,(OE,OD),((-100,980),(100,980)),W1,W2,brilho=.35,g=1.42,k=34)
    T.peca([curva([(-90,640),(90,640)],[74,74]),curva([(-90,740),(90,740)],[64,64])],'#c6cedb','#4f5a76',k=10,linha=6,brilho=.4);T.peca([curva([(-76,632),(6,632)],[34,34])],'#0d2a34','#04121a',k=2,linha=5);[T.risco([(-104+i*28,640),(-96+i*28,612+(i%2)*30),(-82+i*28,636)],'#5dffd0',7) for i in range(4)];[T.peca([curva([(80,606+i*44),(92,606+i*44)],[14,14])],c,None,k=2,linha=4,brilho=.6) for i,c in enumerate(('#ff4a3a','#ffc22e','#3adf8a'))]
    for s in(-1,1): T.peca([curva([(s*100,720),(s*210,690),(s*214,540),(s*128,420)],[20]*4,40)],'#d8433a' if s<0 else '#3a7ad8','#5a1420' if s<0 else '#142a5a',k=2,linha=5,brilho=.5)
    for s,o in((-1,OE),(1,OD)):
        if mao_ and mao_.get(s): c,m=ik(o,mao_[s],270,250,lado=-s);membroB(T,o,c,m,-s,(CT,34,(o[0]-s*50,o[1]+30),96,150),'aberta',-s)
        else: c=np.array(o)+rot(90-s*16)*280;T.peca(braco(o,c,c+[s*10,200],1.3,1.3,-s),W1,W2,k=22,brilho=.35,funde=(CT,34,(o[0]-s*50,o[1]+30),96,150));anel(T,np.array(o)*.5+c*.5,c-np.array(o),70,'#d8433a','#6a1420',14)
    T.peca([curva([(-150+x,296+y),(0,322+y),(150+x,296+y)],[42,46,42],24)],'#aeb8c6','#4a5468',k=3,linha=6,brilho=.7);[T.peca([curva([(s*96+x,322+y)],[13])],LG,LS,k=2,linha=4,brilho=.7) for s in(-1,1)]
    cab_ast(T,x,y,1.,t,gira=gira+treme*1.4*S(t*43),quente=quente,ab=pisca(t) if ab is None else ab,boca=boca,medo=medo,ox=ox,oy=oy,yaw=yaw,pit=pit,sorri=sorri,grito=grito)
def jurema(T,t,boca=0.,sorri=0.,ox=0.,oy=0.,yaw=0.,ab=None,gira=0.,pose='cafe',k=0.,medo=0.):
    """controladora: óculos, fone, cabelo vermelho preso; origem nos olhos. pose: cafe (k=0..1 leva a caneca à boca), lixa, queixo"""
    y=5*S(t*1.5);V1,V2='#23858a','#0c3440';OE,OD=(-176,330+y),(176,330+y);PA,PS_='#c98a62','#7a4434'
    PA,PS_=[ '#%02x%02x%02x'%tuple(int(round(z)) if z>1 else int(z*255) for z in hx(q)) if not isinstance(q,str) else q for q in elenco._P[3][:2]]
    T.peca([curva([(0,140+y),(0,240+y),(0,310+y)],[50,52,66])],PA,PS_,k=10);_,CT=tronco_n(T,(OE,OD),((-90,900),(90,900)),V1,V2,brilho=0,k=34,g=1.08,fem=True)
    T.peca([curva([(-120,300+y),(-60,390+y),(0,470+y)],[24,28,14]),curva([(120,300+y),(60,390+y),(0,470+y)],[24,28,14])],'#e8e2d4','#8a8490',k=6,linha=5);T.peca([curva([(-60,430+y),(-70,560)],[7,7]),curva([(60,430+y),(-50,560)],[7,7])],'#d8433a','#6a1420',k=2,linha=4);T.peca([curva([(-60,580),(-60,660)],[44,44])],'#f4f0e6','#9a94a0',k=2,linha=5);T.peca([curva([(-60,590),(-60,596)],[20,20])],PA,PS_,k=2,linha=3);[T.risco([(-88,z),(-60,z),(-32,z)],'#3a4a6a',6) for z in(640,664)]
    [T.risco(P,V2,8) for P in([(-110,520),(-76,640),(-100,790)],[(110,520),(76,640),(104,790)])]
    if pose=='cafe': A=(-150+100*k,560-330*k+y);B=(210,700)
    elif pose=='lixa': A=(-96+4*S(t*2),500+y);B=(66+34*S(t*11),440+y)
    else: A=(-120,300+y);B=(200,690)
    def cab():
        L=lambda c:(oculos_(c),fone(c));cabeca(T,yaw*10,y,.90,JUR,gira=gira+1.6*S(t*1.1),ab=(.72*pisca(t,1.1) if ab is None else ab),boca=boca,sorri=sorri,ox=ox,oy=oy,yaw=yaw,medo=medo,frente=L)
    cab()
    for o,m,l,s in((OD,B,-1,1),(OE,A,1,-1)):
        c,m=ik(o,m,225,205,lado=l if s>0 else 1);d=un(m-c)
        def ma():
            if pose=='cafe' and s<0: punho(T,m,un((.6,-.35)),(-.05,1),1.12,PA,PS_,lambda q:caneca(T,q+np.array([10,-6]),t,-26*k),1)
            elif pose=='lixa' and s>0: punho(T,m,un((-.7,-.6)),(-1,.35),1.05,PA,PS_,lambda q:T.peca([curva([q+[60,-22],q+[-130,46]],[9,9])],'#e88aa8','#8a3a5a',k=2,linha=4),1)
            else: mao(T,m,d if pose!='lixa' else (.45,-.9),1.08,PA,PS_,-s,'aberta' if pose=='lixa' else 'solta')
        ma() if pose!='cafe' or s>0 else None
        T.peca(braco(o,c,m,1.,1.,-s),V1,V2,k=18,funde=(CT,34,(o[0]-s*36,o[1]+20),84,132));T.peca([curva([m-d*26-pr(d)*30,m-d*22+pr(d)*30],[13,13])],'#e8e2d4','#8a8490',k=2,linha=5);[T.risco([c+pr(d)*z-d*8,c+pr(d)*z*.3+d*16,c-pr(d)*z+d*6],V2,6) for z in(34,)]
        if pose=='cafe' and s<0: ma()
def oculos_(c):
    for s in(-1,1): c.drawPath(oval(s*66,-10,54,46),tin('#12080e',13));c.drawPath(oval(s*66,-10,54,46),tin('#e0563e',7));c.drawPath(oval(s*66,-10,50,42),tin('#a8e4ff',a=.10));c.drawPath(pol([(s*66-34,14),(s*66-6,-44),(s*66+8,-44),(s*66-20,24)]),tin('#ffffff',a=.28,blur=2));traco(c,[(s*118,-16),(s*150,-24)],'#e0563e',8)
    traco(c,[(-16,-16),(0,-24),(16,-16)],'#e0563e',8)
def fone(c): traco(c,[(-166,-10),(-176,-130),(-110,-250),(0,-282),(110,-250),(176,-130),(166,-10)],'#0a0610',30);traco(c,[(-166,-10),(-176,-130),(-110,-250),(0,-282),(110,-250),(176,-130),(166,-10)],'#3a4354',20);[forma(c,oval(s*166,4,34,54),'#3a4354',[(oval(s*166+14,20,30,46),'#12161f')],1,5,0) for s in(-1,1)];traco(c,[(-172,40),(-150,130),(-70,168)],'#0a0610',15);traco(c,[(-172,40),(-150,130),(-70,168)],'#5a657a',8);forma(c,oval(-58,168,20,14),'#12161f',(),1,4,0)
def caneca(T,o,t,g=0.):
    """caneca com fumaça"""
    u=rot(-90+g);v=pr(u);T.peca([curva([o+v*40-u*30,o+v*96-u*20,o+v*92+u*34,o+v*40+u*40],[12]*4,24)],'#f4f0e6','#9a94a0',k=3,linha=5);T.peca([curva([o-u*52,o+u*58],[60,62])],'#f4f0e6','#9a94a0',k=3,linha=6,brilho=.6);T.peca([curva([o+u*100-v*48,o+u*100+v*48],[13,13])],'#4a2410','#1c0a06',k=2,linha=5);T.peca([curva([o+u*6-v*10,o-u*10],[20,8]),curva([o+u*6+v*10,o-u*10],[20,8])],'#d8433a','#8a1a22',k=6,linha=0)
    if abs(g)<14: T.pinta(lambda c:[c.drawPath(skia.Path(cur([(o[0]+i*24-9,o[1]-120),(o[0]+i*24+18*S(t*2+i),o[1]-190),(o[0]+i*24+14*S(t*2.3+i+1),o[1]-280),(o[0]+i*24+9,o[1]-120)])),_t('#e8f4ff',a=.20,blur=9)) for i in(-1,0,1)])
CX=dict(astro=(1300,2100,650,950),abraca=(1800,2200,900,1020),costas=(1300,2100,650,950),busto=(1150,1350,575,420),jurema=(900,1250,450,380))
if __name__=='__main__':
    F=[]
    for fn,k in((astro,dict(t=.4,quente=1.)),(astro,dict(t=1.3,me=(-300,-520),md=(300,-540),grito=.5,medo=1.,gira=8)),(abraca,dict(t=.5,boca=.5)),(costas,dict(t=.6)),(busto,dict(t=.5,quente=1.,oy=-.5,ox=.2)),(busto,dict(t=.7,boca=.8,medo=1.,grito=.4,treme=1,yaw=.15)),(jurema,dict(t=1.4)),(jurema,dict(t=2.,k=1.)),(jurema,dict(t=1.,pose='lixa',boca=.4)),(jurema,dict(t=1.2,pose='queixo',sorri=.5,yaw=.1))):
        w,h,ox,oy=CX[fn.__name__];e=3.2;T=Tela(int(w/e),int(h/e),e,ox/e,oy/e);M.T=k['t'];fn(T,**k);a=T.C[...,3:];x=np.uint8(np.clip(T.C[...,:3]+(1-a)*np.float32([.22,.27,.38]),0,1)*255)[...,::-1];y=np.zeros((690,x.shape[1],3),np.uint8);y[:min(690,x.shape[0])]=x[:690];F.append(y)
    cv2.imwrite(_B+'k33/q.jpg',np.vstack([np.hstack([*F[:5],np.zeros((690,max(0,0),3),np.uint8)])[:,:2000],np.pad(np.hstack(F[5:]),((0,0),(0,2000),(0,0)))[:,:2000]]) if sum(f.shape[1] for f in F[:5])>=2000 else np.vstack([np.pad(np.hstack(q),((0,0),(0,2200),(0,0)))[:,:2200] for q in(F[:5],F[5:])]))
