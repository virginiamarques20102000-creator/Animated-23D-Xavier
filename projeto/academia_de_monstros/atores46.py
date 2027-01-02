"""atores35.py — Zuleica (vampira de 400 anos) e Dona Sônia (caçadora). 1000 un = 1 m; origem nos olhos"""
import sys;sys.path[:0]=['/caminho/do/projeto/nv/k32']
from gente32 import *
from gente32 import _r,_t,_B
import atores as _at,inspect
_s=inspect.getsource(_at.nuca).replace('def nuca','def nuca2');_a=_s.index('forma(c,oval(0,-20,78,70)');_b=_s.index('        else:',_a);exec(_s[:_a]+'pass\n'+_s[_b:],vars(_at));nuca2=_at.nuca2
S,C=math.sin,math.cos;rot=lambda a:np.array([C(math.radians(a)),S(math.radians(a))])
elenco._P=elenco._P+(('#d3d6e2','#7c80a0','#33304c','#f2f4ff'),)
ZUL=len(E_);E_.append((5,'#1b1426',2,'#2a1622',0,.92));SON=len(E_);E_.append((2,'#d6d2da',4,'#d88aa0',0,1.))
ZA,ZS=elenco._P[5][:2];SA,SS=elenco._P[2][:2]
pisca=lambda T,s=0.:.03 if ((T+s)%3.1)<.11 else 1.
def ik(o,a,l1=225.,l2=205.,lado=1):
    o=np.array(o,float);a=np.array(a,float);v=a-o;L=np.linalg.norm(v)+1e-6;u=v/L;L=min(L,(l1+l2)*.985);a=o+u*L;x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-x*x));return o+u*x+np.array([-u[1],u[0]])*h*lado,a
def presa(c,x,y,l,w=9):
    forma(c,cur([(x-w,y-3),(x+w,y-3),(x+w*.55,y+l*.55),(x,y+l),(x-w*.55,y+l*.55)]),'#fbf6e6',[(cur([(x+1,y-4),(x+w+2,y-4),(x+4,y+l)]),'#a8a0b0')],1,2.6,0)
def olhos_v(c,yaw,ox,oy,ab,brilho=.7):
    if ab<.25: return
    for s in(-1,1):
        x=s*66+yaw*44+ox*15;y=-16+oy*9;c.save();c.clipPath(oval(s*66+yaw*44,-16,38,24*min(1,ab)),skia.ClipOp.kIntersect,True);_r(c,x,y,46,'#ff2a30',brilho);c.drawPath(oval(x,y,17,17),_t('#3a0206'));c.drawPath(oval(x,y,15,15),_t('#e8202c'));c.drawPath(oval(x,y+4,10,8),_t('#ff8a5a',a=.7,blur=2));c.drawPath(oval(x,y,3.6,13),_t('#080104'));c.drawPath(oval(x-5,y-6,4.4,4.4),_t('#ffffff'));c.restore()
V1,V2='#2a2036','#0b0714';VM,VMS='#a81a34','#3c0616'
def asas(T,t,a,ab=1.):
    """a capa aberta em asa de morcego"""
    for s in(-1,1):
        f=.5+.5*S(t*7.);R=np.array([s*120,330]);B=rot(-90+s*(62+34*f))*1.;p1=R+B*430*ab;tips=[p1+rot(-90+s*(80+30*f+k*30))*(560-60*k)*ab for k in range(4)]+[np.array([s*150,980])];P=[R,p1]
        for i,q in enumerate(tips):
            P.append(q)
            if i<4: m=(q+tips[i+1])/2;P.append(m*.72+R*.28)
        T.chapa([tuple(map(float,q)) for q in P],'#3a0c1e',1.,0,16);T.chapa([tuple(map(float,(np.array(q)-R)*.93+R)) for q in P],'#6a1228',.9,3)
        [T.peca([curva([p1,p1*.5+q*.5+[0,-20],q],[17,13,4])],V1,V2,k=3,linha=6,brilho=.4) for q in tips[:4]];T.peca([curva([R,R*.5+p1*.5+[0,16],p1],[34,28,20])],V1,V2,k=3,linha=6,brilho=.4);T.peca([curva([p1,p1+rot(-90+s*20)*70],[13,2])],'#d8d0c0','#5a5460',k=2,linha=5,brilho=.5)
def zuleica(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,me=None,md=None,mE='solta',mD='solta',asa=0.,treme=0.):
    """da cabeça à barra do vestido"""
    y=6*S(t*1.4);x=4*S(t*.9);lv=S(t*1.3);OE,OD=(-164+x,330+y),(164+x,330+y);a=(.62 if ab is None else ab)*pisca(t,.9)
    if asa>.05: asas(T,t,0,asa)
    else:   # capa caída, com forro vermelho
        for s in(-1,1): T.peca([curva([(s*150,330+y),(s*250+lv*8,700),(s*330+lv*22,1150),(s*380+lv*40,1560)],[70,90,110,120],30)],VM,VMS,k=8,linha=7,macio=.2);[T.risco([(s*(210+z*30),620),(s*(260+z*44)+lv*18,1100),(s*(290+z*60)+lv*34,1500)],VMS,8) for z in(0,1)]
    SA_=[curva([(i*30,760),(i*52+lv*4,1000),(i*78+lv*14,1300),(i*96+lv*24,1600+10*(i%2))],[50,66,74,66],28) for i in(-2.2,-1.1,0,1.1,2.2)];T.peca(SA_,V1,V2,k=26,macio=.2);[T.risco([(i*26,800),(i*48+lv*6,1100),(i*78+lv*20,1560)],'#07040c',9) for i in(-1.6,-.5,.6,1.7)]
    T.peca([curva([(x,130+y),(x,240+y),(x,330+y)],[46,47,64])],ZA,ZS,k=10)
    _,CT=tronco_n(T,(OE,OD),((-70,790),(70,790)),V1,V2,brilho=.2,k=34,fem=True);T.peca([curva([(-96+x,302+y),(-60+x,400+y),(x,470+y)],[26,32,10]),curva([(96+x,302+y),(60+x,400+y),(x,470+y)],[26,32,10]),curva([(x,300+y),(x,400+y)],[70,36])],ZA,ZS,k=16,linha=5)
    T.peca([curva([(-92+x,560),(-74,650),(-84,760)],[14]*3),curva([(92+x,560),(74,650),(84,760)],[14]*3)],VM,VMS,k=2,linha=5,brilho=.4);[T.risco([(-54,590+i*40),(54,612+i*40)],'#c8304a',7) for i in range(4)];[T.risco([(54,590+i*40),(-54,612+i*40)],'#c8304a',7) for i in range(4)];T.peca([curva([(-92,775),(0,790),(92,775)],[15]*3)],'#c8a04a','#5a3c10',k=2,linha=5,brilho=.7);T.peca([curva([(x,470+y),(x,478+y)],[24,22])],'#e01c30','#5a0412',k=2,linha=5,brilho=.9);T.risco([(-70+x,322+y),(-36+x,420+y),(x,452+y)],'#c8a04a',6);T.risco([(70+x,322+y),(36+x,420+y),(x,452+y)],'#c8a04a',6)
    for s in(-1,1): T.chapa([(s*60+x,300+y),(s*150+x,290+y),(s*262+x,40+y),(s*290+x,-70+y),(s*210+x,70+y),(s*110+x,230+y)],V1,1,0,12);T.chapa([(s*70+x,288+y),(s*140+x,268+y),(s*244+x,40+y),(s*266+x,-24+y),(s*196+x,86+y),(s*108+x,222+y)],VM)
    def cab():
        L=lambda c:(olhos_v(c,yaw,ox,oy,a),[presa(c,s*27+yaw*48,136-4*sorri+2*boca,30+6*boca) for s in(-1,1)],[c.drawPath(oval(s*150-yaw*20,70,9,16),tin('#e01c30')) for s in(-1,1)])
        cabeca(T,x*1.2,y,.90,ZUL,gira=gira+2*S(t*1.1),ab=a,boca=boca,sorri=sorri,ox=ox,oy=oy,yaw=yaw,frente=L)
    cab()
    for s,o,m,p in((1,OD,md or (150+x,700),mD),(-1,OE,me or (-150+x,700),mE)):
        c,m=ik(o,m,lado=-s if m[1]>470 else s);d=un(m-c)
        def ma(): mao(T,m,d,1.06,ZA,ZS,-s,'garra' if p=='solta' else p)
        if m[1]<600: ma()
        T.peca(braco(o,c,m,.96,.92,-s),V1,V2,k=18,brilho=.15,funde=(CT,34,(o[0]-s*34,o[1]+20),80,126));T.peca([curva([m-d*24-pr(d)*46,m-d*30,m-d*24+pr(d)*46],[13,20,13])],'#c8304a','#4a0816',k=3,linha=5);T.risco([c+pr(d)*30,c+d*10,c-pr(d)*28],'#07040c',7)
        if m[1]>=600: ma()
NG,NGS='#f0b8c4','#8a4a6a'
bolin=lambda X,Y,N:[('#d8485a',np.clip(.5-(np.hypot((X+23*(np.floor(Y/54)%2))%54-27,Y%54-27)-7)/2.4,0,1))]
def sonia_costas(T,t,gira=0.,ferro=0.,boca=0.):
    """de costas, sentada na beira da cama; xale tapando o pescoço; ferro=1 mostra a gola de ferro"""
    y=5*S(t*1.6);OE,OD=(-190,330+y),(190,330+y)
    _,CT=tronco_n(T,(OE,OD),((-96,860),(96,860)),NG,NGS,brilho=0,k=36,g=1.12,pad=bolin,mais=[curva([(-110,900),(110,900)],[130,130])])
    for s,o in((-1,OE),(1,OD)): c=np.array(o)+rot(90-s*13)*220;m=c+rot(90+s*30)*190;T.peca(braco(o,c,m,1.1,1.1,-s),NG,NGS,k=18,pad=bolin,funde=(CT,36,(o[0]-s*40,o[1]+20),90,140))
    T.peca([curva([(0,130+y),(0,230+y),(0,320+y)],[62,62,80])],SA,SS,k=10);T.risco([(-20,180+y),(-16,240+y),(-20,300+y)],SS,5,.7);T.risco([(20,180+y),(16,240+y),(20,300+y)],SS,5,.7)
    if ferro>0: T.peca([curva([(-66,206+y),(0,222+y),(66,206+y)],[44,48,44],24)],'#8a94a2','#2a303c',k=4,linha=7,brilho=.9);[T.peca([curva([(z,250+y-abs(z)*.1)],[8])],'#c8a04a','#5a3c10',k=1,linha=4,brilho=.8) for z in(-56,-19,19,56)];T.risco([(14,190+y),(24,212+y),(18,236+y)],'#10141c',9);T.risco([(24,212+y),(44,220+y)],'#10141c',5)
    k=ferro*95;T.peca([curva([(-190,360+y+k*.7),(-90,268+y+k),(0,252+y+k*1.25),(90,268+y+k),(190,360+y+k*.7)],[52,56,56,56,52],34),curva([(0,300+y+k),(0,520+y+k)],[70,30]),curva([(-90,330+y+k),(-40,470+y+k)],[60,30]),curva([(90,330+y+k),(40,470+y+k)],[60,30])],'#7a5ab0','#2e1c52',k=34,macio=.2,linha=7);[T.risco([(z,290+y+k),(z*.8,380+y+k),(z*.4,480+y+k)],'#2e1c52',7) for z in(-110,-60,0,60,110)]
    g=math.radians(gira+2*S(t*1.1));R=lambda P:[(p[0]*C(g)-p[1]*S(g),y+p[0]*S(g)+p[1]*C(g)) for p in P]
    T.peca([curva(R([(-22,-262),(22,-262)]),[50,50])],'#c4bfce','#77728a',k=14,linha=7);[T.risco(R([(z*16-6,-300+abs(z)*6),(z*22,-262),(z*14,-226)]),'#7d788c',5) for z in(-1,0,1)];nuca2(T,0,y,.90,'#b9b4c2','coque',t,gira+2*S(t*1.1),(SA,SS))
    for i in range(-5,6): T.risco(R([(i*23,148-abs(i)*9),(i*25,40),(i*19,-90),(i*9,-196+abs(i)*2)]),'#7d788c',6)
    T.risco(R([(-44,-216),(0,-206),(44,-216)]),'#c84a6a',13)
def estaca(T,p,d,l=560.,g=1.):
    d=un(d);p=np.array(p,float);T.peca([curva([p-d*130*g,p,p+d*l*.62,p+d*l],[37*g,41*g,33*g,2.5],40)],'#b87a42','#4a2410',k=3,linha=7,brilho=.25);n=pr(d);[T.risco([p+d*(q*l)+n*z,p+d*(q*l+90)+n*(z*.8+4),p+d*(q*l+170)+n*z*.6],'#5a3014',6) for q,z in((-.14,12),(.06,-14),(.18,10),(.36,-6))]
    T.peca([curva([p+d*l*.80,p+d*l*.92,p+d*l],[17*g,10*g,2])],'#f0cf98','#a8743c',k=2,linha=0)
def sonia(T,t,boca=0.,mau=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,est=0.,grito=0.,treme=0.,me=None,md=None):
    """de frente; mau=0 vovó, 1 caçadora; est=0..1 ergue a estaca"""
    x=treme*6*S(t*59);y=5*S(t*1.6)+treme*5*S(t*47);OE,OD=(-186+x,330+y),(186+x,330+y);a=(.92-.22*mau if ab is None else ab)*pisca(t,1.7)
    T.peca([curva([(x,140+y),(x,240+y),(x,320+y)],[58,58,76])],SA,SS,k=10);_,CT=tronco_n(T,(OE,OD),((-96,980),(96,980)),NG,NGS,brilho=0,k=36,g=1.12,pad=bolin)
    T.peca([curva([(-92+x,302+y),(-50+x,360+y),(x,384+y)],[20,24,12]),curva([(92+x,302+y),(50+x,360+y),(x,384+y)],[20,24,12])],'#fbeef0','#a08098',k=6,linha=5);T.peca([curva([(-60+x,212+y),(x,232+y),(60+x,212+y)],[42,46,42],24)],'#8a94a2','#2a303c',k=4,linha=7,brilho=.9);[T.peca([curva([(z+x,262+y-abs(z)*.1)],[8])],'#c8a04a','#5a3c10',k=1,linha=4,brilho=.8) for z in(-52,0,52)]
    # cartucheira de presas
    P=[(-170+x,340+y),(-60,560),(90,800)];T.peca([curva(P,[27]*3,40)],'#6a3a1c','#2a1208',k=2,linha=6,recorte=(CT,36));q=curva(P,[27]*3,40)
    for i in range(3,38,4): p=q[i,:2];T.peca([curva([p+[0,-12],p+[2,14],p+[0,44]],[10,9,1.5])],'#f6f0de','#8a8090',k=2,linha=4,brilho=.4)
    def rosto(c):
        if mau>.2:
            for s in(-1,1): traco(c,[(s*22+yaw*48,-44),(s*62+yaw*46,-70),(s*112+yaw*40,-92)],'#8f8a98',17);traco(c,[(s*20+yaw*50,-40),(s*12+yaw*52,-76)],'#7a4a4a',6);_r(c,s*66+yaw*44+ox*15,-16+oy*9,34,'#ffd060',.55*mau)
        for s in(-1,1): traco(c,[(s*104+yaw*30,20),(s*124+yaw*26,34),(s*136+yaw*24,56)],SS,5);traco(c,[(s*60+yaw*46,150),(s*74+yaw*44,172),(s*70+yaw*42,196)],SS,6)
    cabeca(T,x*1.2,y,.94,SON,gira=gira+2*S(t*1.1)+treme*2*S(t*41),ab=a,boca=boca,sorri=sorri,grito=grito,ox=ox,oy=oy,yaw=yaw,frente=rosto)
    A=md or (250-40*est,700-330*est);B=me or (-250,720-160*est)
    for s,o,m in((-1,OE,B),(1,OD,A)):
        c,m=ik(o,m,lado=-s);d=un(m-c)
        def ma():
            if s>0: punho(T,m,un((-.6,-.3)),(-.9,-.30-.4*est),1.16,SA,SS,lambda q:estaca(T,q,(-.94,-.24+.10*S(t*3)),700,1.35),1)
            else: mao(T,m,d,1.10,SA,SS,1,'aberta')
        if s<0 or est<.05: mao(T,m,d,1.10,SA,SS,-s,'solta' if est<.05 else 'aberta')
        T.peca(braco(o,c,m,1.08,1.08,-s),NG,NGS,k=18,pad=bolin,funde=(CT,36,(o[0]-s*38,o[1]+20),88,138));T.peca([curva([m-d*26-pr(d)*38,m-d*22+pr(d)*38],[15,15])],'#fbeef0','#a08098',k=2,linha=5)
        if s>0 and est>=.05: ma()

elenco._P=elenco._P+(('#aab4a6','#5d6e70','#28333c','#d4dccf'),)
OSV=len(E_);E_.append((6,'#c4c6cc',1,'#dfe3e0',0,.86));OA,OS_=elenco._P[6][:2]
JA,JAS='#e2e8e6','#74869a';LU,LUS='#4fb8b0','#174e5a';MB,MBS='#8fd0d8','#3f7f94'
def _dente(c,x,y,l,w,a):
    """dente torto apontando no ângulo a"""
    d=np.array([C(a),S(a)]);n=np.array([-d[1],d[0]]);p=np.array([x,y]);P=[p-n*w,p+n*w,p+d*l*.55+n*w*.62,p+d*l,p+d*l*.55-n*w*.62]
    forma(c,cur([tuple(q) for q in P]),'#efe6c8',[(cur([tuple(q) for q in (p+n*w*.1,p+n*w*1.1,p+d*l*.6+n*w*.7,p+d*l)]),'#9a8f84')],1,3,0)
def boca_monstro(c,ab,t,yaw=0.,longe=560.):
    """a boca que rasga do nariz ao peito, só dentes"""
    r=random.Random(4);h=60+longe*ab;W_=(70+74*ab);y0=66;f=lambda u:W_*(S(math.pi*min(1,u*.86+.12))**.55)*(1+.05*S(t*31+u*9)*ab);N=26
    E1=[(-f(i/N)+yaw*30,y0+h*i/N) for i in range(N+1)];D1=[(f(i/N)+yaw*30,y0+h*i/N) for i in range(N,-1,-1)];P=cur(E1+D1)
    forma(c,P,'#1a0206',(),1,11,0);c.save();c.clipPath(P,skia.ClipOp.kIntersect,True)
    for k in range(5): q=1-k*.17;c.drawPath(oval(yaw*30,y0+h*.52,W_*q,h*.52*q),_t(('#6a0f1c','#520a18','#3a0612','#22030a','#080002')[k]))
    for fi,(rec,l0) in enumerate(((.52,34),(.26,52),(0,78))):   # três fileiras
        for i in range(1,N,1 if fi else 2):
            u=i/N
            for sd in(-1,1): w=f(u);_dente(c,sd*(w*(1-rec))+yaw*30,y0+h*u,(l0*(.7+.6*r.random()))*(.45+.55*ab),(9+4*r.random())*(.6+.5*ab),(0 if sd<0 else math.pi)+r.uniform(-.35,.35)+(.5-u)*sd*-.9)
        for j in range(-3,4): _dente(c,j*W_*.22*(1-rec)+yaw*30,y0+h*(.05+rec*.3),l0*(.7+.5*r.random()),11,math.pi/2+r.uniform(-.2,.2));_dente(c,j*W_*.20*(1-rec)+yaw*30,y0+h*(.97-rec*.3),l0*(.6+.5*r.random()),11,-math.pi/2+r.uniform(-.2,.2))
    c.restore();[traco(c,[(sd*(f(u)+4)+yaw*30,y0+h*u),(sd*(f(u)+26),y0+h*u+8),(sd*(f(u)+44),y0+h*u+2)],OS_,6) for sd in(-1,1) for u in(.18,.34,.5,.66,.82)]
def osvaldo(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,masc=1.,abre=0.,me=None,md=None,mE='solta',mD='solta',treme=0.,olho=0.):
    """dentista magro e comprido; masc 1..0 a máscara cai; abre 0..1 a boca"""
    x=5*S(t*.8)+treme*7*S(t*57);y=7*S(t*1.2)+treme*6*S(t*49);OE,OD=(-168+x,372+y),(168+x,372+y);a=(.80 if ab is None else ab)*pisca(t,2.2)
    T.peca([curva([(x*.6+i*50,900),(i*62,1200),(i*78+6*S(t*1.1),1620)],[74,82,80],26) for i in(-1.6,-.55,.55,1.6)],JA,JAS,k=30,macio=.2);T.risco([(0,900),(2,1250),(6,1640)],'#46566a',9)
    T.peca([curva([(x,130+y),(x*.9,250+y),(x*.8,380+y)],[44,42,66])],OA,OS_,k=10);[T.risco([(s*16+x,190+y),(s*20+x,280+y),(s*9+x,350+y)],OS_,6) for s in(-1,1)]
    _,CT=tronco_n(T,(OE,OD),((-84,960),(84,960)),JA,JAS,brilho=.1,k=36)
    T.peca([curva([(-104+x,338+y),(-54+x,430+y),(-8+x,560+y)],[24,30,10]),],'#f2f5f3',JAS,k=6,linha=6);T.peca([curva([(104+x,338+y),(54+x,430+y),(8+x,560+y)],[24,30,10])],'#f2f5f3',JAS,k=6,linha=6);T.peca([curva([(x,400+y),(x,520+y)],[24,17]),],'#7a1a2a','#3a0812',k=4,linha=5,brilho=.3)
    [T.peca([curva([(4,640+i*96)],[9])],'#8a94a2','#3a4250',k=1,linha=4,brilho=.7) for i in range(4)];T.risco([(60,640),(128,634)],'#46566a',7);[T.peca([curva([(76+i*22,596-i*7),(78+i*22,650)],[5,6])],'#c4ccd6','#5a6474',k=1,linha=4,brilho=.9) for i in range(3)]
    r=random.Random(8);[T.risco([(q:=(r.uniform(-90,90),r.uniform(640,1500))),(q[0]+r.uniform(-14,14),q[1]+r.uniform(10,46))],'#9a7a5a',r.uniform(5,11),.55) for _ in range(12)]
    def rosto(c):
        [traco(c,[(s*(46+j*22)+yaw*40,34+j*9),(s*(70+j*26)+yaw*34,60+j*22)],OS_,5) for s in(-1,1) for j in range(2)]
        if abre>.02 or masc<.98: boca_monstro(c,max(.10,abre),t,yaw)
        k=1-masc
        if masc>.02 or k<1:
            c.save();c.translate(yaw*34+34*k,300*k*k+4*boca);c.rotate(26*k);b=10*boca;P=cur([(-122,34),(-60,16),(0,8),(60,16),(122,34),(118,120+b),(70,196+b),(0,222+b),(-70,196+b),(-118,120+b)]);k<.15 and [traco(c,[(s*118,46),(s*150,16),(s*154,-20)],'#e8f4f4',7) for s in(-1,1)]
            forma(c,P,MB,[(cur([(40,-10),(150,10),(150,240),(20,260),(70,120)]),MBS)],1,5,0);[traco(c,[(-104,68+i*36+b*i*.3),(0,82+i*38+b*i*.4),(104,68+i*36+b*i*.3)],MBS,6) for i in range(3)];traco(c,[(-52,24),(0,16),(52,24)],'#eafafa',7);c.restore()
        for s in(-1,1):   # óculos grossos
            X=s*66+yaw*44;c.drawPath(oval(X,-14,52,50),tin('#1a1420',17));c.drawPath(oval(X,-14,52,50),tin('#c8a04a',8));c.drawPath(oval(X,-14,46,44),_t('#dff4ff',a=.13+.30*olho));c.drawPath(pol([(X-34,-30),(X-8,-50),(X+4,-46),(X-30,-14)]),_t('#ffffff',a=.62));olho>.05 and _r(c,X,-14,70,'#ffe9a0',.75*olho)
        traco(c,[(-14+yaw*46,-20),(0+yaw*48,-28),(14+yaw*46,-20)],'#c8a04a',9);traco(c,[(-140,-138),(-60,-156),(40,-156),(140,-138)],'#1a1420',26);traco(c,[(-138,-138),(-60,-156),(40,-156),(138,-138)],'#6a3a1c',15)
        X=yaw*40;c.drawPath(oval(X,-176,58,58),tin('#1a1420',14));forma(c,oval(X,-176,54,54),'#c4d2e0',[(oval(X+20,-158,50,50),'#66788e')],1,3,0);c.drawPath(oval(X,-176,13,13),_t('#141018'));c.drawPath(oval(X-20,-198,14,9),_t('#ffffff',a=.95));_r(c,X-14,-190,46,'#ffffff',.55)
    cabeca(T,x*1.3,y,.90,OSV,gira=gira+2*S(t*1.),ab=a,boca=0,ox=ox,oy=oy,yaw=yaw,frente=rosto)
    for s,o,m,p in((-1,OE,me or (-230,790),mE),(1,OD,md or (230,790),mD)):
        c,m=ik(o,m,290.,275.,lado=-s if m[1]>470 else s);d=un(m-c)
        T.peca(braco(o,c,m,.98,.88,-s),JA,JAS,k=18,funde=(CT,36,(o[0]-s*36,o[1]+20),82,130));T.risco([c+pr(d)*30,c+d*10,c-pr(d)*28],'#46566a',8);mao(T,m,d,1.22,LU,LUS,-s,p);T.peca([curva([m-d*34-pr(d)*42,m-d*30,m-d*34+pr(d)*42],[13,18,13])],'#2f8f8c','#123c46',k=3,linha=5)
def zuleica_grana(T,t,conta=0.,**k):
    """contando dinheiro: maço na mão, notas passando"""
    u=(t*3.2)%1.;zuleica(T,t,me=(-86,560+8*S(t*20)),md=(96,545),mE='solta',mD='solta',**k);A=np.array([-6.,500.])
    for i in range(7): a=math.radians(-118+i*9);d=np.array([C(a),S(a)]);n=pr(d);p=A+np.array([i*4-12,i*2]);Q=[p-n*38,p+n*38,p+n*38+d*190,p-n*38+d*190];T.chapa([tuple(q) for q in Q],('#5fa86a','#4a9258')[i%2],1,0,6);m=p+d*104;T.chapa([tuple(m+np.array([22*C(z),30*S(z)])) for z in np.linspace(0,6.1,12)],'#bfe0b4');T.risco([tuple(p-n*26+d*18),tuple(p-n*26+d*170)],'#2c6a3c',4)
    a=math.radians(-120+150*u);d=np.array([C(a),S(a)]);n=pr(d);p=A+[30,6];T.chapa([tuple(q) for q in (p-n*36,p+n*36,p+n*36+d*180,p-n*36+d*180)],'#6fba78',1,0,6);T.chapa([tuple(p+d*96+np.array([20*C(z),26*S(z)])) for z in np.linspace(0,6.1,12)],'#cfeac2')
    mao(T,np.array([44.,560.]),un((-.35,-.9)),1.06,ZA,ZS,-1,'garra')
def espelho(T,t,gira=0.,cheio=0.,boca=0.):
    """espelhinho de dentista; gira 0..1 vira para ele; cheio = quanto o rosto toma o vidro"""
    k=max(.05,abs(C(math.pi*gira)));lado=gira>.5;R=430
    T.peca([curva([(0,R*.96),(8,R+220),(60,1500)],[26,30,34])],'#aeb8c6','#3c4656',k=3,linha=8,brilho=.9)
    T.peca([curva([(R*k*C(a),R*S(a)) for a in np.linspace(0,6.283,40)],[30]*40,90)],'#ccd6e2','#4a5668',k=2,linha=8,brilho=.9)
    def f(c):
        c.save();c.scale(k,1);c.clipPath(oval(0,0,R-16,R-16),skia.ClipOp.kIntersect,True);c.drawPath(oval(0,0,R,R),_t('#16283a'));_r(c,-60,-140,430,'#3f6f86',.8)
        if not lado:   # a cadeira vazia
            forma(c,cur([(-120,-190),(0,-226),(120,-190),(134,60),(120,190),(-120,190),(-134,60)]),'#7a2a30',[(cur([(20,-240),(160,-200),(150,200),(50,200)]),'#3c1016')],1,8,0);forma(c,cur([(-80,-300),(0,-322),(80,-300),(84,-214),(0,-196),(-84,-214)]),'#8a3238',[(cur([(20,-330),(100,-300),(100,-200),(30,-190)]),'#4a141a')],1,8,0)
            for s in(-1,1): forma(c,cur([(s*130,40),(s*250,60),(s*262,100),(s*140,96)]),'#6a5a50',(),1,7,0);traco(c,[(s*196,46),(s*206,110)],'#c89a5a',20)
            for i in range(-1,2): traco(c,[(i*60,-150),(i*64,150)],'#4a141a',7)
        else:
            z=.9+.75*cheio;c.scale(-z,z);c.translate(0,-60);forma(c,cur([(0,-330),(130,-290),(186,-140),(180,60),(140,330),(0,460),(-140,330),(-180,60),(-186,-140),(-130,-290)]),OA,[(cur([(30,-340),(220,-280),(220,400),(60,460),(120,60)]),OS_)],1,9,0)
            for s in(-1,1): c.drawPath(oval(s*74,-130,46,40),_t('#050106'));_r(c,s*74,-130,60,'#ffe070',.55);c.drawPath(oval(s*74+6*S(t*3),-128,9,9),_t('#fff3b0'))
            c.translate(0,-60);boca_monstro(c,.62+.05*boca,t,0,520)
        c.restore();c.save();c.scale(k,1);c.drawPath(pol([(-300,-180),(-150,-330),(-90,-330),(-330,-90)]),_t('#ffffff',a=.20));c.restore()
    T.pinta(f)
CX=dict(zuleica=(1900,2300,950,560),sonia_costas=(900,1450,450,380),sonia=(1350,1450,740,380),osvaldo=(1300,2100,650,420),zuleica_grana=(1000,2000,500,560),espelho=(1000,2000,500,480))

# ================= ACADEMIA: o vampiro, o personal, a múmia e os alunos
elenco._P=elenco._P+(('#8fae7c','#48664e','#22332c','#bcd6a4'),('#e8e0c8','#8f8672','#4a4236','#fffbea'))
FRA=len(E_);E_.append((7,'#14161c',1,'#dfe3e0',0,1.12));FA,FS=elenco._P[7][:2]
VLA=len(E_);E_.append((5,'#17121e',0,'#1a1622',0,.98))
RED,REDS='#d8283c','#6a0c22';PRT,PRTS='#26222e','#0a0810';BRC,BRCS='#ece8e2','#9a93a6'
def _faixa_cab(c,yaw,cor=RED,cs=REDS,y=-150):
    forma(c,cur([(-160+yaw*12,y+16),(-80+yaw*20,y-14),(0+yaw*24,y-22),(80+yaw*20,y-14),(160+yaw*12,y+16),(158+yaw*12,y+62),(80+yaw*20,y+34),(0+yaw*24,y+26),(-80+yaw*20,y+34),(-158+yaw*12,y+62)]),cor,[(cur([(50,y-40),(190,y-20),(190,y+80),(70,y+50)]),cs)],1,4,0)
def suor_(T,t,n=7,s=1.,x0=0.,y0=-60.,L=190):
    r=random.Random(3)
    for i in range(n):
        u=(t*(1.1+.5*r.random())+r.random())%1;a=r.choice((-1,1));x=x0+a*(L*.75+u*170*s);y=y0-120*s*math.sin(u*2.6)+90*r.random()+160*u*u;e=(1-u)*11+3;T.peca([curva([(x,y-e*1.5),(x,y)],[2,e])],'#bfe4ff','#5a90c0',k=2,linha=4,brilho=.9)
def vampiro(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,grito=0.,medo=0.,me=None,md=None,mE='solta',mD='solta',ag=0.,bar=0.,suor=0.,treme=0.,pernas=True,traje=1,punhos=False,rubor=0.,incl=0.):
    """o vampiro: roupa de treino; ag 0..1 agacha; bar = barriga cheia; punhos = segura uma barra na altura das mãos"""
    x=3*S(t*1.1)+treme*7*S(t*61)+incl;y=6*S(t*1.7)+treme*6*S(t*53);OE,OD=(-150+x,318+y),(150+x,318+y);a=(.92 if ab is None else ab)*pisca(t,.4);qy=790;pe=1590-610*ag;g=.86
    if traje:   # capinha curta de vampiro nas costas
        for s in(-1,1): T.peca([curva([(s*120,320+y),(s*190+10*S(t*2.1),560),(s*(230+30*ag)+16*S(t*2.1+s),860)],[60,80,84],24)],RED if s*1>9 else '#8e1a30','#3a0616',k=8,linha=7,macio=.2)
    PN=[]
    if pernas:
        for s in(-1,1):
            j=np.array([s*(88+190*ag),qy+(pe-qy)*.5-40*ag]);p=np.array([s*(96+110*ag),pe-60.]);q=(s*62,qy)
            T.peca(perna(q,j,p,g,.86,-s,-s*.5),ZA,ZS,k=26);T.risco([j+[-26,-6],j+[0,8],j+[26,-6]],ZS,6)
            T.peca([curva([(p[0],p[1]-64),(p[0],p[1]-8)],[36,37])],BRC,BRCS,k=3,linha=5);T.risco([(p[0]-34,p[1]-46),(p[0]+34,p[1]-46)],RED,9)
            T.peca([curva([(p[0]-s*6,p[1]+18),(p[0]+s*28,p[1]+26),(p[0]+s*66,p[1]+34)],[42,42,32])],RED,REDS,k=12,brilho=.5);T.peca([curva([(p[0]-s*40,p[1]+62),(p[0]+s*88,p[1]+62)],[11,11])],'#f4f0e8','#8a8496',k=2,linha=5)
            T.peca([curva([q,(np.array(q)*.42+j*.58)],[92,84])],PRT,PRTS,k=10,linha=6);e_=np.array(q)*.42+j*.58;T.risco([e_+[-70,34],e_+[0,50],e_+[70,34]],RED,10)
    T.peca([curva([(x,130+y),(x,230+y),(x,310+y)],[44,45,62])],ZA,ZS,k=10)
    _,CT=tronco_n(T,(OE,OD),((-66,qy),(66,qy)),PRT,PRTS,brilho=.12,k=34,g=.92)
    if bar>0:
        b=bar;w=1+.02*S(t*3.1);T.peca([curva([(x,560),(x,660)],[(150+110*b)*w,(160+125*b)*w])],PRT,PRTS,k=20,brilho=.25);T.peca([curva([(x,720+40*b),(x,738+40*b)],[(120+95*b)*w,(116+90*b)*w])],ZA,ZS,k=20,brilho=.35,linha=6);T.risco([(x-12,770+52*b),(x,784+52*b),(x+12,770+52*b)],ZS,9);T.risco([(x-(150+70*b),650+22*b),(x,700-26*b),(x+(150+70*b),650+22*b)],'#0a0810',9)
    else: T.peca([curva([(-88,qy-14),(0,qy),(88,qy-14)],[24]*3)],PRT,PRTS,k=3,linha=5);T.risco([(-104,qy-22),(0,qy-6),(104,qy-22)],RED,10)
    T.peca([curva([(-70+x,300+y),(-40+x,372+y),(x,400+y)],[30,30,16]),curva([(70+x,300+y),(40+x,372+y),(x,400+y)],[30,30,16]),curva([(x,300+y),(x,370+y)],[56,30])],ZA,ZS,k=16,linha=5)
    if traje and not bar:   # morceguinho no peito
        T.chapa([(x-70,500),(x-38,476),(x-16,496),(x-9,480),(x,490),(x+9,480),(x+16,496),(x+38,476),(x+70,500),(x+42,506),(x+26,524),(x,512),(x-26,524),(x-42,506)],RED)
    for s in(-1,1): T.chapa([(s*58+x,296+y),(s*128+x,286+y),(s*204+x,150+y),(s*214+x,96+y),(s*150+x,150+y),(s*92+x,240+y)],'#8e1a30',1,0,10)
    def L(c):
        olhos_v(c,yaw,ox,oy,a,.35);[presa(c,s*26+yaw*48,136-6*sorri+3*boca+8*grito,30+7*boca+8*grito,8) for s in(-1,1)]
        if rubor: [_r(c,s*92+yaw*36,66,46,'#ff5a7a',.55*rubor) for s in(-1,1)]
        if traje: _faixa_cab(c,yaw)
    def atr(c):
        for s in(-1,1): forma(c,cur([(s*146-yaw*20,-30),(s*214-yaw*20,-96),(s*196-yaw*20,-10),(s*160-yaw*20,40)]),ZA,[(cur([(s*160-yaw*20,-26),(s*200-yaw*20,-74),(s*184-yaw*20,-10)]),ZS)],1,4,0)
    cabeca(T,x*1.2,y,.94,VLA,gira=gira+2*S(t*1.3)+treme*3*S(t*47),ab=a,boca=boca,sorri=sorri,grito=grito,medo=medo,ox=ox,oy=oy,yaw=yaw,frente=L,atras=atr)
    if suor: suor_(T,t,int(8*suor),1.)
    for s,o,m,p in((1,OD,md or (215,770),mD),(-1,OE,me or (-215,770),mE)):
        c,m=ik(o,m,215.,200.,lado=-s if m[1]>400 else s);d=un(m-c);o=np.array(o,float)
        T.peca(braco(o,c,m,.92,.80,-s),ZA,ZS,k=18,funde=(CT,34,(o[0]-s*34,o[1]+20),70,112) if 0 else None);T.peca([curva([o+(s*-30,-14),o+(s*8,2),o+un(c-o)*40],[46,54,50])],PRT,PRTS,k=8,linha=6);T.peca([curva([m-d*26-pr(d)*30,m-d*26+pr(d)*30],[19,19])],RED,REDS,k=3,linha=5)
        if punhos: punho(T,m,un((0,-.2)) if m[1]<500 else un((0,1.)),(1,0),1.06,ZA,ZS,lambda q:None,1)
        else: mao(T,m,d,1.04,ZA,ZS,-s,p)
def vampiro_costas(T,t,me=(-190,640),md=(190,640),gira=0.,ag=0.):
    """de costas, da cabeça às coxas"""
    y=6*S(t*1.7);OE,OD=(-150,318+y),(150,318+y)
    for s in(-1,1): T.peca(perna((s*62,790),(s*84,1170),(s*92,1520),.86,.86,-s,-s*.5),ZA,ZS,k=26);T.peca([curva([(s*62,790),(s*74,1000)],[94,86])],PRT,PRTS,k=10,linha=6)
    T.peca([curva([(0,130+y),(0,310+y)],[45,60])],ZA,ZS,k=10);_,CT=tronco_n(T,(OE,OD),((-66,790),(66,790)),PRT,PRTS,brilho=.1,k=34,g=.92)
    for s,o,m in((-1,OE,me),(1,OD,md)): c,m=ik(o,m,215.,200.,lado=-s);o=np.array(o,float);T.peca(braco(o,c,m,.92,.80,-s),ZA,ZS,k=18);T.peca([curva([o+(s*-30,-14),o+(s*8,2),o+un(c-o)*40],[46,54,50])],PRT,PRTS,k=8,linha=6);mao(T,m,un(m-c),1.04,ZA,ZS,s,'solta')
    T.peca([curva([(i*34,300+y),(i*66+8*S(t*2+i),560),(i*92+14*S(t*2+i),830)],[46,62,66],24) for i in(-1.6,-.5,.5,1.6)],'#8e1a30','#3a0616',k=30,macio=.2);[T.risco([(i*30,360),(i*60,580),(i*90+14*S(t*2),860)],'#3a0616',8) for i in(-1.1,0,1.1)]
    def f(c):
        c.save();c.translate(0,y);c.rotate(gira);c.scale(.94,.94)
        for s in(-1,1): forma(c,cur([(s*146,-30),(s*214,-96),(s*196,-10),(s*160,40)]),ZA,[(cur([(s*160,-26),(s*200,-74),(s*184,-10)]),ZS)],1,4,0)
        forma(c,cur([(-154,-20),(-176,-110),(-150,-206),(-96,-262),(-14,-292),(74,-280),(142,-226),(178,-120),(156,-20),(130,110),(60,176),(0,190),(-60,176),(-130,110)]),'#17121e',[(cur([(40,-310),(210,-280),(200,200),(60,200),(110,-60)]),'#07050c')],1,5,0);[traco(c,[(x,-240),(x*1.25,-60),(x*.8,140)],'#3a3450',7) for x in(-96,-48,0,50,98)];_faixa_cab(c,0);c.restore()
    T.pinta(f)
def fran(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,grito=0.,me=None,md=None,mE='solta',mD='solta',ag=0.,conta=0.):
    """o personal: Frankenstein enorme, regata, apito e costuras"""
    x=4*S(t*.9);y=7*S(t*1.5);OE,OD=(-290+x,360+y),(290+x,360+y);a=(.72 if ab is None else ab)*pisca(t,1.3);qy=960;pe=1880-700*ag
    for s in(-1,1):
        j=np.array([s*(120+170*ag),qy+(pe-qy)*.5-30*ag]);p=np.array([s*(136+90*ag),pe-70.]);q=(s*88,qy);T.peca(perna(q,j,p,1.1,1.1,-s,-s*.5),'#4a4e62','#1c1e2c',k=26);T.risco([j+[-30,-8],j+[0,8],j+[30,-8]],'#1c1e2c',7);T.peca([curva([(p[0]-s*6,p[1]+14),(p[0]+s*36,p[1]+22),(p[0]+s*80,p[1]+36)],[56,56,42])],'#30262a','#0e0a0e',k=12,brilho=.4);T.peca([curva([(p[0]-s*50,p[1]+74),(p[0]+s*110,p[1]+74)],[15,15])],'#8a8a90','#3a3a44',k=2,linha=5)
    T.peca([curva([(x,120+y),(x,240+y),(x,350+y)],[84,92,120])],FA,FS,k=12);[T.risco([(x+z*18,214+y+abs(z)*2),(x+z*18+4,250+y+abs(z)*2)],FS,7) for z in(-3,-2,-1,0,1,2,3)];T.risco([(x-72,232+y),(x,240+y),(x+72,232+y)],FS,6)
    C_=[curva([(s*150+x,400+y),(s*160+x,560),(s*110,760),(s*90,qy)],[130,136,104,100],26) for s in(-1,1)]+[curva([(-240+x,372+y),(x,372+y),(240+x,372+y)],[84,104,84])]
    T.peca(C_,'#6a3ab8','#2a1258',k=40,brilho=.10);CT=C_
    T.peca([curva([(-84,qy+6),(0,qy+14),(84,qy+6)],[92,100,92])],'#4a4e62','#1c1e2c',k=20);T.peca([curva([(-150,qy-62),(0,qy-46),(150,qy-62)],[26,26,26],24)],'#e0a020','#6a4406',k=3,linha=6,brilho=.6);T.peca([curva([(-14,qy-46),(14,qy-46)],[36,36])],'#f2d060','#8a5a10',k=2,linha=5,brilho=.8)
    T.peca([curva([(-96+x,322+y),(-64+x,430+y),(x,482+y)],[46,44,20]),curva([(96+x,322+y),(64+x,430+y),(x,482+y)],[46,44,20]),curva([(x,320+y),(x,430+y)],[84,40])],FA,FS,k=18,linha=6);T.risco([(x-70,440+y),(x,494+y),(x+70,440+y)],'#c8a4ff',9)
    T.chapa([(x-70,640),(x-92,600),(x-60,566),(x-34,596),(x+34,596),(x+60,566),(x+92,600),(x+70,640),(x+92,680),(x+60,712),(x+34,684),(x-34,684),(x-60,712),(x-92,680)],'#e8dcff')   # osso no peito
    T.risco([(x-104,330+y),(x-54,470+y),(x-6,560+y)],'#ffd23a',9);T.risco([(x+104,330+y),(x+54,470+y),(x+6,560+y)],'#ffd23a',9);T.peca([curva([(x-16,572+y),(x+20,572+y)],[24,17])],'#ffd23a','#a06a08',k=3,linha=5,brilho=.8)
    [T.risco([(x+z,520+18*k),(x+z*1.1,526+18*k)],'#2a1258',5) for z in() for k in range(2)]
    def atr(c):
        for s in(-1,1): forma(c,cur([(s*150,96),(s*232,92),(s*232,146),(s*150,150)]),'#aab2bc',[(cur([(s*150,122),(s*236,122),(s*236,150),(s*150,152)]),'#4a5260')],1,5,0);forma(c,cur([(s*224,78),(s*252,80),(s*252,160),(s*224,162)]),'#c8d0da',(),1,5,0)
    def fr(c):
        # topo reto, franja, sobrancelhão e costuras
        forma(c,cur([(-186+yaw*12,-96),(-196+yaw*10,-216),(-170+yaw*8,-272),(0+yaw*8,-280),(170+yaw*8,-272),(196+yaw*10,-216),(186+yaw*12,-96),(150+yaw*18,-150),(110+yaw*22,-118),(66+yaw*25,-150),(20+yaw*26,-112),(-28+yaw*26,-150),(-74+yaw*24,-116),(-116+yaw*22,-150),(-150+yaw*18,-120)]),'#14161c',[(cur([(50,-300),(220,-290),(220,-80),(140,-130),(120,-170)]),'#050608')],1,5,0);[traco(c,[(z,-262),(z*1.04,-190)],'#3a4256',7) for z in(-120,-70,-20,36,90)]
        for P in([(44,-106),(96,-60),(120,-8)],[(-128,60),(-96,112),(-86,170)]):
            q=[(p[0]+yaw*40,p[1]) for p in P];traco(c,q,'#22332c',8);q=np.array(q,float)
            for i in range(4): u=i/3;m=q[0]*(1-u)+q[-1]*u+(q[1]-(q[0]+q[2])/2)*2*u*(1-u);d=un(q[-1]-q[0]);n=np.array([-d[1],d[0]]);traco(c,[tuple(m-n*16),tuple(m+n*16)],'#22332c',6)
        if sorri>.3: pass
    cabeca(T,x*1.2,y,1.10,FRA,gira=gira+2*S(t*1.1),ab=a,boca=boca,sorri=sorri,grito=grito,ox=ox,oy=oy,yaw=yaw,frente=fr,atras=atr)
    for s,o,m,p in((1,OD,md or (390,900),mD),(-1,OE,me or (-390,900),mE)):
        c,m=ik(o,m,300.,280.,lado=-s if m[1]>420 else s);d=un(m-c);o=np.array(o,float);T.peca(braco(o,c,m,1.62,1.5,-s),FA,FS,k=26,brilho=.12);T.peca([curva([o+(s*-60,-20),o+(s*6,-6)],[72,82])],'#6a3ab8','#2a1258',k=8,linha=6);n=pr(un(c-o));z=o+(c-o)*.72;T.risco([z-n*70,z,z+n*70],'#22332c',8);[T.risco([z+n*w-un(c-o)*18,z+n*w+un(c-o)*18],'#22332c',6) for w in(-46,-16,16,46)]
        T.peca([curva([m-d*34-pr(d)*46,m-d*34+pr(d)*46],[24,24])],'#30262a','#0e0a0e',k=3,linha=5,brilho=.3);mao(T,m,d,1.62,FA,FS,-s,p)
BA,BS='#e6dcc0','#857a62'
def _bandas(c,P,n,w,semente=1,cor='#a89c80'):
    r=random.Random(semente)
def mumia(T,t,boca=0.,ox=0.,oy=0.,gira=0.,ab=None,sorri=0.,me=None,md=None,mE='solta',mD='solta',yaw=0.,tira=1.):
    """múmia magrinha, faixas soltas e um olho brilhando"""
    x=5*S(t*1.2);y=6*S(t*1.6);OE,OD=(-150+x,320+y),(150+x,320+y);a=(.9 if ab is None else ab)*pisca(t,2.)
    def lin(X,Y,N):
        k=(Y*1.+X*.32+30*np.sin(X*.011+Y*.004))%58;return [('#b4a888',np.clip(1-np.abs(k-29)/4.,0,1)*.0+np.clip(1-np.abs(k-4)/5.,0,1))]
    for s in(-1,1): T.peca(perna((s*62,800),(s*76,1190),(s*88,1560),.84,.86,-s,-s*.4),BA,BS,k=22,pad=lin);T.peca([curva([(s*88,1580),(s*150,1604)],[40,34])],BA,BS,k=12,pad=lin)
    for i,(p,l,f) in enumerate((((-104,700),230,0),((108,610),220,1.3),((130,350),300,2.))):   # tiras soltas
        p=np.array(p,float);T.peca([curva([p,p+[np.sign(p[0])*62+20*S(t*2.3+f),l*.45],p+[np.sign(p[0])*74+46*S(t*2.3+f+.6),l*tira]],[17,16,13])],BA,BS,k=3,linha=5)
    T.peca([curva([(x,130+y),(x,310+y)],[46,60])],BA,BS,k=10,pad=lin);_,CT=tronco_n(T,(OE,OD),((-62,800),(62,800)),BA,BS,k=34,pad=lin,g=.9);T.peca([curva([(-66,806),(0,818),(66,806)],[84,92,84])],BA,BS,k=20,pad=lin);T.risco([(-128,742),(0,764),(128,742)],'#857a62',7);T.risco([(-120,790),(0,812),(120,790)],'#a89c80',5)
    def f(c):
        c.save();c.translate(x*1.2,y);c.rotate(gira+3*S(t*1.2));P=cur([(0,-226),(98,-204),(150,-110),(152,10),(132,130),(76,214+boca*30),(0,236+boca*34),(-76,214+boca*30),(-132,130),(-152,10),(-150,-110),(-98,-204)]);forma(c,P,BA,[(cur([(44,-240),(200,-200),(200,220),(60,270),(112,120),(90,-40)]),BS)],1,5,0);c.save();c.clipPath(P,skia.ClipOp.kIntersect,True)
        for i in range(12): z=-214+i*42;q=(-1)**i*16;traco(c,[(-170,z+q),(-60,z+14-q*.4),(60,z+16+q*.4),(170,z-q)],'#a2957a' if i%2 else '#7d7159',7)
        c.restore()
        for s in(-1,1): X=s*62+yaw*40;forma(c,cur([(X-52,-30),(X,-56),(X+52,-30),(X+46,14),(X,30),(X-46,14)]),'#1a1210',(),1,4,0);h=30*max(.05,a);_r(c,X,-12,64,'#ffc83a',.55*a);forma(c,oval(X+ox*12,-12+oy*8,27,h*.86),'#ffd860',[(oval(X+ox*12,-12+oy*8,10,min(h*.7,14)),'#5a2a04')],1,3,0)
        forma(c,cur([(-58+yaw*40,128),(0+yaw*42,116-10*0),(58+yaw*40,128),(40+yaw*40,140+boca*50+10*sorri),(0+yaw*40,146+boca*62+14*sorri),(-40+yaw*40,140+boca*50+10*sorri)]),'#1a1210',(),1,4,0);sorri and None
        traco(c,[(-150,-140),(-40,-96),(70,-104),(156,-150)],BA,34);traco(c,[(-152,-156),(-40,-114),(70,-122),(156,-168)],'#7d7159',6);traco(c,[(-152,-122),(-40,-78),(70,-86),(156,-132)],'#7d7159',6);c.restore()
    T.pinta(f)
    for s,o,m,p in((1,OD,md or (220,780),mD),(-1,OE,me or (-220,780),mE)):
        c,m=ik(o,m,220.,205.,lado=-s if m[1]>400 else s);d=un(m-c);T.peca(braco(o,c,m,.92,.82,-s),BA,BS,k=18,pad=lin);mao(T,m,d,1.04,BA,BS,-s,p);q=c*.4+m*.6;T.peca([curva([q,q+[s*20+16*S(t*2.7),110],q+[s*14+40*S(t*2.7+.7),210]],[13,12,9])],BA,BS,k=3,linha=5)
OSC,OSS_='#efe8d2','#8f86a0'
def esqueleto(T,t,ciclo=1.7,sup=1):
    """esqueleto levantando peso"""
    u=.5-.5*math.cos(t*ciclo*2);y=60*u;p=lambda P,r,c=OSC,cs=OSS_,**k:T.peca([curva(P,r)],c,cs,k=6,linha=6,**k)
    for s in(-1,1): j=(s*(110+70*u),1130+y*.5);p([(s*60,800+y),j],[24,20]);p([j,(s*104,1540)],[21,18]);p([j,(j[0]+1,j[1]+1)],[32,32]);p([(s*96,1570),(s*160,1590)],[26,20])
    p([(0,190+y),(0,800+y)],[20,20]);[T.risco([(-12,z+y),(12,z+y)],OSS_,6) for z in range(560,780,34)]
    for i in range(5): z=350+i*46+y;w=150-abs(i-1.5)*14;T.peca([curva([(s*8,z),(s*w*.8,z-16),(s*w,z+26),(s*w*.5,z+44)],[12,12,11,9]) for s in(-1,1)],OSC,OSS_,k=5,linha=5)
    T.peca([curva([(-70,800+y),(70,800+y)],[44,44]),curva([(0,820+y),(0,850+y)],[30,20])],OSC,OSS_,k=20);h=(300-560*u)+y
    p([(-330,h),(330,h)],[13,13],'#aab2bc','#4a5260',brilho=.8)
    for s in(-1,1): T.peca([curva([(s*330,h-1),(s*392,h)],[110,110])],'#3a3648','#120e1c',k=3,linha=8,brilho=.3);T.peca([curva([(s*352,h),(s*372,h)],[52,52])],'#28d0a0','#0a5a4a',k=2,linha=6);o=(s*140,330+y);c,m=ik(o,(s*190,h),200.,200.,lado=s);p([o,c],[19,16]);p([c,m],[17,14]);p([m,m+np.array([1,1])],[30,30])
    def f(c):
        c.save();c.translate(0,y);c.rotate(4*S(t*3));forma(c,cur([(0,-220),(110,-200),(162,-100),(150,10),(104,70),(96,150),(0,176),(-96,150),(-104,70),(-150,10),(-162,-100),(-110,-200)]),OSC,[(cur([(50,-240),(200,-200),(200,160),(70,190),(110,40),(100,-90)]),OSS_)],1,6,0)
        for s in(-1,1): forma(c,oval(s*64,-24,42,46),'#120a18',(),1,4,0);_r(c,s*64,-20,34,'#5affc0',.9);c.drawPath(oval(s*64,-20,9,9),_t('#eafff4'))
        forma(c,cur([(0,30),(18,64),(-18,64)]),'#120a18',(),1,3,0);[traco(c,[(z,100),(z,150)],'#120a18',6) for z in range(-60,61,24)];traco(c,[(-80,124),(80,124)],'#120a18',6);_faixa_cab(c,0,'#28d0a0','#0a5a4a',-140);c.restore()
    T.pinta(f)
PL,PLS='#7a5a44','#2e1c1c'
def lobo(T,t,vel=9.):
    """lobisomem correndo de frente"""
    b=abs(S(t*vel))*46;y=-b
    r=lambda P,R,A=PL,S_=PLS,**k:T.peca([curva(P,R)],A,S_,k=16,**k)
    for s in(-1,1): f=S(t*vel+(0 if s>0 else math.pi));j=(s*104,1130-150*max(0,f)+y);r([(s*80,800+y),j],[104,72]);r([j,(s*110,1480-330*max(0,f)+y*.3)],[66,42]);r([(s*110,1510-330*max(0,f)),(s*130,1545-330*max(0,f))],[50,52]);r([(s*80,790+y),(s*92,950+y-60*max(0,f))],[108,96],'#e8a020','#6a3c08')
    T.peca([curva([(s*110,360+y),(s*110,560+y),(s*74,790+y)],[128,124,100]) for s in(-1,1)],PL,PLS,k=40);T.peca([curva([(0,420+y),(0,700+y)],[84,60])],'#b08a68','#5a3a30',k=10,linha=0)
    for s in(-1,1): f=S(t*vel+(math.pi if s>0 else 0));o=np.array([s*190,350+y]);c=o+[s*90,170];m=c+[-s*70,-130*f-40];T.peca(braco(o,c,m,1.35,1.2,-s),PL,PLS,k=18);r([m,m+un(m-c)*40],[52,46])
    def f(c):
        c.save();c.translate(0,y*1.1);c.rotate(3*S(t*vel))
        for s in(-1,1): forma(c,cur([(s*60,-150),(s*130,-330),(s*176,-120)]),PL,[(cur([(s*92,-160),(s*130,-280),(s*156,-130)]),'#c88a80')],1,6,0)
        forma(c,cur([(0,-210),(120,-180),(180,-40),(190,70),(110,110),(70,220),(0,246),(-70,220),(-110,110),(-190,70),(-180,-40),(-120,-180)]),PL,[(cur([(60,-230),(230,-150),(230,120),(60,260),(100,60)]),PLS)],1,6,0);forma(c,cur([(0,20),(70,60),(74,150),(0,186),(-74,150),(-70,60)]),'#c8a078',(),1,4,0);forma(c,cur([(-46,36),(0,20),(46,36),(0,84)]),'#120a0c',(),1,4,0);forma(c,cur([(-50,138),(0,128),(50,138),(20,240),(-10,250),(-30,200)]),'#e85a6a',(),1,4,0)
        for s in(-1,1): forma(c,oval(s*74,-40,34,28),'#ffd84a',[(oval(s*70,-36,11,14),'#1a0a04')],1,5,0);traco(c,[(s*24,-70),(s*70,-92),(s*120,-84)],PLS,18)
        _faixa_cab(c,0,'#e8a020','#6a3c08',-150);c.restore()
    T.pinta(f);suor_(T,t,6,1.2,0,-80,220)
def fantasma(T,t,cor='#cfe6ff'):
    """fantasma fazendo rosca com halteres"""
    y=30*S(t*1.8);T.peca([curva([(0,-60+y),(0,300+y),(20*S(t*1.4),700+y)],[190,240,250],30)]+[curva([(z*140+20*S(t*1.4),720+y),(z*170+40*S(t*1.7+z),930+y+40*(z%2))],[90,24]) for z in(-1,0,1)],cor,'#6a86c8',k=40,brilho=.25,macio=.2)
    for s in(-1,1): u=.5+.5*S(t*3+s);a=np.array([s*300,520-300*u+y]);T.peca([curva([(s*190,240+y),(s*290,400+y),a],[60,54,44])],cor,'#6a86c8',k=10);T.peca([curva([a-[90,0],a+[90,0]],[14,14])],'#aab2bc','#4a5260',k=2,linha=5,brilho=.8);[T.peca([curva([a+[q*84,0],a+[q*112,0]],[52,52])],'#ff4a8a','#7a0c3a',k=2,linha=6,brilho=.5) for q in(-1,1)]
    def f(c):
        c.save();c.translate(0,y)
        for s in(-1,1): forma(c,oval(s*72,-60,36,50),'#1a1636',(),1,4,0);c.drawPath(oval(s*72-8,-80,11,14),_t('#ffffff'));_r(c,s*124,20,40,'#ff7aa8',.6)
        forma(c,oval(0,50,26,20+14*abs(S(t*3))),'#1a1636',(),1,4,0);_faixa_cab(c,0,'#ff4a8a','#7a0c3a',-190);c.restore()
    T.pinta(f)
def zumbi(T,t):
    """zumbi pulando corda"""
    b=abs(S(t*6.2));y=-90*b;A,B_='#8a9a6a','#3e4a3a'
    q=t*6.2*2;T.peca([curva([(-330,520+y),(-420,500+1000*max(-.1,-C(q))),(0,900-1150*C(q)),(420,500+1000*max(-.1,-C(q))),(330,520+y)],[10]*5,60)],'#ff4a5a','#7a0c1a',k=2,linha=5) if C(q)<0 else None
    for s in(-1,1): T.peca(perna((s*62,800+y),(s*90,1160+y-20*b),(s*84,1520+y),.9,.86,-s,-s*.5),'#4a5a86','#1c2238',k=22);T.peca([curva([(s*84,1540+y),(s*130,1560+y)],[40,34])],'#c8c0b0','#5a5460',k=10)
    T.peca([curva([(0,130+y),(0,310+y)],[44,60])],A,B_,k=10);tronco_n(T,((-150,320+y),(150,320+y)),((-64,800+y),(64,800+y)),'#d86a2a','#5a2410',k=34,g=.95)
    for s in(-1,1): c,m=ik((s*150,320+y),(s*300,560+y+20*S(q)),220.,190.,lado=-s);T.peca(braco((s*150,320+y),c,m,.9,.8,-s),A,B_,k=18);mao(T,m,un(m-c),1.,A,B_,-s,'solta')
    def f(c):
        c.save();c.translate(0,y);c.rotate(8*S(t*3.1));forma(c,cur([(0,-220),(120,-196),(158,-60),(140,110),(70,214),(0,230),(-70,214),(-140,110),(-158,-60),(-120,-196)]),A,[(cur([(50,-230),(200,-190),(200,200),(60,250),(110,40)]),B_)],1,6,0)
        for s in(-1,1): c.drawPath(oval(s*62,-20,52,46),_t('#3a3a3a',a=.6));forma(c,oval(s*62,-20,34,32),'#f2efda',[(oval(s*56+6*S(t*4),-14,9,10),'#1a0a04')],1,5,0)
        forma(c,cur([(-70,110),(0,96),(70,110),(56,160),(0,172),(-56,160)]),'#2a0a10',(),1,5,0);[forma(c,cur([(z-10,106),(z+10,106),(z,130)]),'#e8e0b8',(),1,3,0) for z in(-36,-6,30)];forma(c,cur([(-150,-90),(-110,-240),(0,-270),(120,-236),(156,-90),(90,-160),(30,-120),(-40,-164)]),'#2a2620',(),1,5,0);c.restore()
    T.pinta(f)
CX.update(vampiro=(1500,2150,750,400),vampiro_costas=(1100,1950,550,400),fran=(2000,2600,1000,420),mumia=(1300,2100,650,340),esqueleto=(1100,2150,550,480),lobo=(1000,2000,500,420),fantasma=(1100,1400,550,360),zumbi=(1200,2100,600,560))

if __name__=='__main__':
    F=[]
    for fn,k in((vampiro,dict(t=.5,boca=.3,medo=.5)),(vampiro,dict(t=1.,bar=1.,traje=0,rubor=1.,ox=-.8,pernas=False,me=(-330,250),md=(330,250),mE='aberta',mD='aberta')),(vampiro,dict(t=1.2,ag=.8,me=(-150,470),md=(150,470),punhos=True,grito=.6,suor=1.)),(vampiro_costas,dict(t=1.)),(fran,dict(t=1.1,sorri=.6)),(fran,dict(t=1.5,boca=.8,ag=.8,md=(300,120),mD='aberta')),(mumia,dict(t=1.,boca=.4,md=(330,420),mD='aberta')),(esqueleto,dict(t=1.)),(lobo,dict(t=1.05)),(fantasma,dict(t=1.)),(zumbi,dict(t=1.3)),(sonia,dict(t=1.,sorri=.4))):
        w,h,ox,oy=CX[fn.__name__];e=4.2;T=Tela(int(w/e),int(h/e),e,ox/e,oy/e);M.T=k['t'];fn(T,**k);a=T.C[...,3:];x=np.uint8(np.clip(T.C[...,:3]+(1-a)*np.float32([.22,.27,.38]),0,1)*255)[...,::-1];y=np.zeros((620,x.shape[1],3),np.uint8);y[:min(620,x.shape[0])]=x[:620];F.append(y)
    l=[np.hstack(F[:6]),np.hstack(F[6:])];w=max(q.shape[1] for q in l);cv2.imwrite(_B+'k46/q.jpg',np.vstack([np.pad(q,((0,0),(0,w-q.shape[1]),(0,0))) for q in l]))
