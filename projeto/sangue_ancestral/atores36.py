"""atores36.py — Zuleica (vampira de 400 anos) e Dona Sônia (caçadora). 1000 un = 1 m; origem nos olhos"""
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

# ================= FAMÍLIA DE LOBISOMENS
LUP=len(E_);E_.append((2,'#7a5a48',4,'#4a3024',0,1.06));BRU=len(E_);E_.append((0,'#3a2418',3,'#24140c',2,1.12));LUN=len(E_);E_.append((3,'#3a1c44',4,'#1c0e24',0,.92))
LA,LS=elenco._P[2][:2];BA,BS_=elenco._P[0][:2];UA,US_=elenco._P[3][:2];PF,PFS='#8a5e40','#3e2318';PG,PGS='#b9845c','#6a4028'
def _olho_l(c,X,Y,r,br=1.):
    _r(c,X,Y,r*2.6,'#ffc030',.55*br);c.drawPath(oval(X,Y,r*1.12,r*.92),tin('#1a0a08'));c.drawPath(oval(X,Y,r,r*.8),_t('#ffc838'));c.drawPath(oval(X,Y,r*.62,r*.6),_t('#ffe890'));c.drawPath(oval(X,Y,r*.17,r*.62),_t('#140604'))
def pelos(T,P,cor,l=26,e=9,q=3):
    """tufos de pelo na borda"""
    r=random.Random(5)
    for (x,y),(a,b) in zip(P,P[1:]):
        for i in range(q): u=(i+.5)/q;px,py=x+(a-x)*u,y+(b-y)*u;n=un((-(b-y),a-x));k=l*r.uniform(.6,1.2);T.peca([curva([(px,py),(px+n[0]*k*.6+r.uniform(-4,4),py+n[1]*k*.6+k*.3),(px+n[0]*k,py+n[1]*k+k*.8)],[e,e*.7,1.5],8)],cor,PFS,k=2,linha=5)
def _bracos(T,OE,OD,me,md,mE,mD,cA,cS,pA,pS,CT,g=1.,gm=1.2,punho_=None,l=(225.,205.),pel=0):
    for s,o,m,p in((1,OD,md,mD),(-1,OE,me,mE)):
        if m[0]>9000: continue
        c,m=ik(o,m,*l,lado=-s if m[1]>470 else s);d=un(m-c);T.peca(braco(o,c,m,g,g,-s),cA,cS,k=18,funde=(CT,36,(o[0]-s*36,o[1]+20),84,132));T.risco([c+pr(d)*30*g,c+d*10,c-pr(d)*28*g],cS,8)
        if pel: pelos(T,[tuple(m-d*70-pr(d)*36*g),tuple(m-d*8-pr(d)*30*g)],pA,24,9,3);pelos(T,[tuple(m-d*8+pr(d)*30*g),tuple(m-d*70+pr(d)*36*g)],pA,24,9,3)
        mao(T,m,d,gm,pA,pS,-s,p)
        if punho_: T.peca([curva([m-d*34-pr(d)*42*g,m-d*30,m-d*34+pr(d)*42*g],[13,19,13])],*punho_,k=3,linha=5)
AV_=lambda T,y,g,A='#f6e8d2',B='#b09a98':(T.chapa([(-92*g,500+y),(-40*g,512+y),(40*g,512+y),(92*g,500+y),(118*g,770),(-118*g,770)],A,1,0,8),T.chapa([(30*g,520+y),(84*g,512+y),(106*g,762),(44*g,762)],B,.45),T.chapa([(-124*g,770),(124*g,770),(176*g,1080),(196*g,1330),(150*g,1360),(98*g,1330),(50*g,1362),(0,1332),(-50*g,1362),(-98*g,1330),(-150*g,1360),(-196*g,1330),(-176*g,1080)],A,1,0,8),T.chapa([(60*g,780),(118*g,780),(186*g,1320),(150*g,1348),(98*g,1322)],B,.45),[T.risco([(i*46*g,800),(i*66*g,1060),(i*78*g,1310)],B,6) for i in(-1.5,-.5,.6)])
def lupe(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,me=None,md=None,mE='solta',mD='solta',treme=0.,olho=0.,cheira=0.):
    """a sogra: avental, bobes no cabelo, pelo saindo por tudo"""
    x=5*S(t*1.1)+treme*6*S(t*57);y=6*S(t*1.7)+treme*5*S(t*49);OE,OD=(-190+x,340+y),(190+x,340+y);a=(.95 if ab is None else ab)*pisca(t,1.1);VD,VDS='#2f8f7a','#123c40';AVE,AVS='#f6e8d2','#a08a90'
    T.peca([curva([(i*46,860),(i*70,1150),(i*92+8*S(t*1.2+i),1560)],[80,96,96],26) for i in(-1.6,-.55,.55,1.6)],VD,VDS,k=30,macio=.2)
    T.peca([curva([(x,130+y),(x,240+y),(x,330+y)],[62,64,84])],LA,LS,k=10);pelos(T,[(-120+x,300+y),(-40+x,372+y),(40+x,372+y),(120+x,300+y)][::-1],PF,30,11,4)
    fl=lambda X,Y,N:[('#f2c848',np.clip(.5-(np.hypot((X+31*(np.floor(Y/66)%2))%62-31,Y%66-33)-9)/2.4,0,1))]
    _,CT=tronco_n(T,(OE,OD),((-108,900),(108,900)),VD,VDS,brilho=.05,k=36,g=1.14,pad=fl)
    AV_(T,y,1.);[T.risco([(s*92+x,478+y),(s*120+x,380+y),(s*108+x,300+y)],AVE,15) for s in(-1,1)];T.peca([curva([(-128,770),(0,800),(128,770)],[17]*3)],'#d8485a','#5a1226',k=2,linha=6);T.peca([curva([(-60,930),(60,930)],[46,46]),curva([(-60,990),(60,990)],[44,44])],'#ecd6bc',AVS,k=10,linha=6)
    r=random.Random(3);[T.chapa([(px+rx*C(q),py+ry*S(q)) for q in np.linspace(0,6.1,14)],'#9a2430',.75) for px,py,rx,ry in((-60,620,22,15),(34,700,13,18),(70,1120,26,18),(-20,1220,15,22))]
    T.peca([curva([(z+x,300+y+26*C(z/60)),],[15]) for z in(-84,-56,-28,0,28,56,84)],'#f4f0e6','#8a8494',k=1,linha=5,brilho=.8)
    def rosto(c):
        for s in(-1,1):
            for i in range(6): px=s*(134-i*5)+yaw*14;py=26+i*27;traco(c,[(px,py),(px+s*22,py+16),(px+s*30,py+38)],PF,13)
            c.drawPath(oval(s*150-yaw*20,64,11,17),tin('#e0b040'))
            olho>.03 and _r(c,s*66+yaw*46,-16,74,'#ffc030',.8*olho)
        [presa(c,s*30+yaw*48,136-6*sorri+3*boca,34+8*boca,11) for s in(-1,1)];c.drawPath(oval(54+yaw*40,100,6,6),_t('#4a2418'));traco(c,[(56+yaw*40,98),(66+yaw*40,86)],'#2a140c',3)
        for i,(px,py,q) in enumerate(((-118,-176,-32),(-66,-232,-14),(66,-232,14),(118,-176,32))): c.save();c.translate(px-yaw*8,py);c.rotate(q);forma(c,cur([(-34,-24),(34,-24),(38,0),(34,24),(-34,24),(-38,0)]),('#f07aa0','#7ac8e0')[i%2],[(cur([(-34,4),(40,4),(40,30),(-34,30)]),('#a03a68','#38789a')[i%2])],1,5,0);[traco(c,[(z,-20),(z+3,20)],'#ffffff',3) for z in(-18,0,18)];c.restore()
        cheira>.02 and [traco(c,[(s*(34+k*12)+yaw*48,112+k*5),(s*(52+k*14)+yaw*48,104+k*5-8*S(t*30))],LS,6) for s in(-1,1) for k in(0,1)]
    cabeca(T,x*1.2,y+8*cheira*S(t*17),.94,LUP,gira=gira+2*S(t*1.2),ab=a,boca=boca,sorri=sorri,ox=ox,oy=oy,yaw=yaw,frente=rosto)
    _bracos(T,OE,OD,me or (-215+x,720),md or (215+x,720),mE,mD,VD,VDS,PF,PFS,CT,1.12,1.30,('#f07aa0','#7a2450'),pel=1)
def bruno(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,me=None,md=None,mE='solta',mD='solta',faca=0.,olho=0.):
    """o sogro: montanha de homem, barba e suspensório"""
    x=4*S(t*.7);y=9*S(t*1.1);OE,OD=(-290+x,390+y),(290+x,390+y);a=(.62 if ab is None else ab)*pisca(t,3.);CM,CMS='#b02c34','#4a0c1c'
    T.peca([curva([(-110,980),(-130,1250),(-138,1620)],[130,120,104]),curva([(110,980),(130,1250),(138,1620)],[130,120,104])],'#34405e','#141a30',k=16)
    T.peca([curva([(x,130+y),(x,240+y),(x,350+y)],[88,96,130])],BA,BS_,k=12)
    xz=lambda X,Y,N:[('#5a1020',np.clip(.5-(np.abs(X%92-46)-9)/2.4,0,1)*.75),('#5a1020',np.clip(.5-(np.abs(Y%92-46)-9)/2.4,0,1)*.75)]
    _,CT=tronco_n(T,(OE,OD),((-170,1000),(170,1000)),CM,CMS,brilho=0,k=44,g=1.75,pad=xz,mais=[curva([(0,640),(0,900)],[200,216])])
    [T.peca([curva([(s*160+x,350+y),(s*172,640),(s*150,1010)],[23]*3)],'#caa050','#5a3c14',k=2,linha=6) for s in(-1,1)];T.peca([curva([(-190,1020),(0,1046),(190,1020)],[26]*3)],'#3a2216','#140a08',k=2,linha=6);T.peca([curva([(-26,1040),(26,1040)],[24,24])],'#e0b040','#6a4810',k=2,linha=5,brilho=.8);pelos(T,[(-90+x,350+y),(0,410+y),(90+x,350+y)][::-1],PF,34,12,5)
    def rosto(c):
        [presa(c,s*30+yaw*48,178+3*boca,-34,11) for s in(-1,1)];traco(c,[(70+yaw*40,-74),(92+yaw*38,20),(84+yaw*38,62)],'#e8a888',9);traco(c,[(70+yaw*40,-74),(92+yaw*38,20),(84+yaw*38,62)],BS_,3)
        for s in(-1,1): olho>.03 and _r(c,s*66+yaw*46,-16,74,'#ffc030',.8*olho)
    cabeca(T,x*1.2,y,1.04,BRU,gira=gira+1.5*S(t*.8),ab=a,boca=boca,sorri=sorri,ox=ox,oy=oy,yaw=yaw,frente=rosto)
    if faca:   # afiando
        k=.5+.5*S(t*7.5);me=(-60,700);md=(110-60*k,690-70*k)
    P=[me or (-300+x,860),md or (300+x,860)]
    if faca:
        q=np.array([-20.,640.]);T.peca([curva([q+(-20,40),q+(60,-60),q+(150,-200)],[17,15,6])],'#8a94a2','#2c3440',k=1,linha=6,brilho=.7)
        b=np.array(P[1])+(-10,-50);T.chapa([tuple(b+z) for z in((-20,14),(20,28),(-150,-250),(-196,-300),(-190,-220))],'#dfe8f2',1,0,8);T.risco([tuple(b+(-10,4)),tuple(b+(-184,-262))],'#8296aa',7)
    _bracos(T,OE,OD,P[0],P[1],'punho' if 0 else 'garra' if faca else mE,'garra' if faca else mD,CM,CMS,PF,PFS,CT,1.42,1.62,None,(280.,262.),pel=1)
def luna(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,me=None,md=None,mE='solta',mD='solta',olho=0.,treme=0.):
    """a namorada: jaqueta, colar de lua; olho=1 fica amarelo"""
    x=5*S(t*1.);y=6*S(t*1.5);OE,OD=(-158+x,322+y),(158+x,322+y);a=(.88 if ab is None else ab)*pisca(t,.4);JQ,JQS='#3a4a8a','#141c44'
    for k_ in (3,2,1,0):
        for s in(-1,1): q=s*(70+k_*21);w=(9+3*k_)*S(t*1.3+k_*.8);T.peca([curva([(s*(40+k_*12)+x*1.2,-176+k_*20+y),(q*1.45+x,-60+y),(q*1.32+s*8+w*.4,90+y),(q*1.62+w,230+k_*10+y),(q*1.35+w*1.4,360-k_*34+y),(q*1.5+w*1.8,440-k_*44+y)],[40,50,42,38,27,3],34)],('#3a1c44','#44224f')[k_%2],'#150a1c',k=6,linha=6,macio=.18)
    T.peca([curva([(-52,820),(-64,1150),(-60,1600)],[78,66,52]),curva([(52,820),(64,1150),(60,1600)],[78,66,52])],'#26203a','#0c0a18',k=16)
    T.peca([curva([(x,130+y),(x,230+y),(x,310+y)],[44,45,62])],UA,US_,k=10);_,CT=tronco_n(T,(OE,OD),((-76,830),(76,830)),JQ,JQS,brilho=.15,k=34,fem=True)
    T.chapa([(-66+x,316+y),(0+x,392+y),(66+x,316+y),(80,560),(72,800),(-72,800),(-80,560)],'#e8b8d0',1,0,6);[T.peca([curva([(s*70+x,316+y),(s*78+x,450+y),(s*66,620),(s*70,810)],[25,28,18,17])],'#4a5ca4',JQS,k=6,linha=6) for s in(-1,1)]
    T.risco([(-56+x,320+y),(0+x,402+y),(56+x,320+y)],'#d8d0e0',5);T.chapa([(x+26*C(q),430+y+26*S(q)) for q in np.linspace(.6,5.4,16)]+[(x+15*C(q)+9,430+y+17*S(q)) for q in np.linspace(5.2,.8,12)],'#ffe9a0',1,0,5)
    def rosto(c):
        for s in(-1,1): olho>.03 and _olho_l(c,s*66*.94+yaw*44+ox*10,-14+oy*6,27*min(1,olho*1.2)*max(.15,min(1,a*1.2)),olho)
        olho>.4 and [presa(c,s*26+yaw*48,138+3*boca,24*olho+6*boca,8) for s in(-1,1)]
    cabeca(T,x*1.2,y,.88,LUN,gira=gira+2*S(t*1.),ab=a,boca=boca,sorri=sorri,ox=ox,oy=oy,yaw=yaw,frente=rosto)
    _bracos(T,OE,OD,me or (-150+x,700),md or (150+x,700),mE,mD,JQ,JQS,UA,US_,CT,.92,1.02,('#4a5ca4',JQS))
def loba(T,t,abre=0.,ox=0.,me=None,md=None,gira=0.,treme=0.,branca=0.,baba=1.):
    """a sogra transformada: cabeça de lobo, ainda de avental"""
    x=treme*8*S(t*61);y=6*S(t*3.)+treme*7*S(t*53);A,Q,B=(('#8a5e40','#3e2318','#c89a70') if not branca else ('#c8c4cc','#5c5870','#f0ecf0'));OE,OD=(-250+x,350+y),(250+x,350+y)
    T.peca([curva([(-40,900),(-110,1250),(-90,1600)],[130,110,80]),curva([(40,900),(110,1250),(90,1600)],[130,110,80])],A,Q,k=20);_,CT=tronco_n(T,(OE,OD),((-130,960),(130,960)),A,Q,brilho=0,k=44,g=1.55);AV_(T,y+20,1.35);[T.risco([(s*100,500+y),(s*140,400+y),(s*120,310+y)],'#f6e8d2',16) for s in(-1,1)];[T.chapa([(px+rx*C(q),py+ry*S(q)) for q in np.linspace(0,6.1,14)],'#9a2430',.8) for px,py,rx,ry in((-60,720,28,19),(44,840,18,26))]
    R=[(-250+x,160+y),(-290+x,300+y),(-190+x,420+y),(0+x,480+y),(190+x,420+y),(290+x,300+y),(250+x,160+y)];pelos(T,R[::-1],A,80,24,4);T.peca([curva([(x,60+y),(x,250+y),(x,330+y)],[170,200,190])],A,Q,k=30)
    def f(c):
        c.save();c.translate(x,y);c.rotate(gira);j=170*abre
        for s in(-1,1):
            forma(c,cur([(s*70,-190),(s*120,-330),(s*190,-420),(s*214,-300),(s*190,-120)]),A,[(cur([(s*150,-400),(s*230,-420),(s*230,-100),(s*170,-150)]),Q)],1,7,0);forma(c,cur([(s*110,-210),(s*150,-310),(s*182,-366),(s*186,-270),(s*166,-170)]),'#c07a78',(),1,3,0)
        r=random.Random(9);P=[]
        for i in range(34):
            q=i/34*6.283-1.57;k=1+(.13 if i%2 else -.02)*(1 if S(q)>-.75 else .35);P.append((212*C(q)*k,-60+190*S(q)*k*(1.05 if S(q)>0 else .98)))
        forma(c,pol(P),A,[(cur([(60,-300),(280,-240),(280,220),(90,230),(140,40)]),Q)],1,8,0)
        # boca aberta por baixo do focinho
        forma(c,cur([(-104,60),(104,60),(128,110+j*.4),(92,150+j),(0,176+j*1.12),(-92,150+j),(-128,110+j*.4)]),B,[(cur([(20,60),(140,60),(140,200+j),(10,220+j)]),A)],1,7,0)
        if abre>.03:
            I=cur([(-92,72),(92,72),(104,108+j*.4),(74,128+j*.94),(0,142+j),(-74,128+j*.94),(-104,108+j*.4)]);forma(c,I,'#2a040a',(),1,5,0);c.save();c.clipPath(I,skia.ClipOp.kIntersect,True);forma(c,cur([(-50,120+j*.5),(0,100+j*.45),(50,120+j*.5),(62,160+j),(0,190+j*1.05),(-62,160+j)]),'#c84a5e',[(cur([(6,100+j*.4),(70,110+j*.5),(70,200+j),(6,200+j)]),'#7a1c34')],1,5,0);c.restore()
            for i in range(-3,4): _dente(c,i*25,136+j*.98-abs(i)*7-abs(i)**2*1.6,(34 if abs(i)!=2 else 66)*min(1,abre*2.4),10,-math.pi/2)
        # focinho
        forma(c,cur([(-60,-70),(0,-92),(60,-70),(96,10),(124,62),(96,108),(40,96),(0,84),(-40,96),(-96,108),(-124,62),(-96,10)]),B,[(cur([(14,-90),(80,-80),(140,60),(100,120),(44,100),(50,20)]),A)],1,7,0)
        for i,l in((-3,44),(-2,96),(-1,40),(1,40),(2,96),(3,44)): _dente(c,i*32,(92 if abs(i)<3 else 94),l*(.45+.55*min(1,abre*2.5)),13 if abs(i)==2 else 9,math.pi/2)
        forma(c,cur([(-46,-22),(0,-38),(46,-22),(34,14),(0,30),(-34,14)]),'#1c1014',[(oval(16,6,30,24),'#050204')],1,4,0);c.drawPath(oval(-14,-18,11,6),_t('#ffffff',a=.75));traco(c,[(0,30),(0,82)],'#1c1014',6);[c.drawPath(oval(s*(60+k*13),44+k*12,4,4),_t('#1c1014')) for s in(-1,1) for k in(0,1,2)]
        [traco(c,[(s*52,-40+i*18-abre*20),(s*86,-26+i*16-abre*20)],Q,6) for s in(-1,1) for i in(0,1,2)]
        for s in(-1,1): X=s*92;_olho_l(c,X+ox*8,-108,33,1.);forma(c,cur([(s*30,-112),(s*70,-162),(s*156,-190),(s*150,-158),(s*84,-130)]),Q,(),1,4,0)
        if not branca:
            for i,(px,py,q) in enumerate(((-66,-236,-14),(66,-236,14))): c.save();c.translate(px,py);c.rotate(q+8*S(t*9+i));forma(c,cur([(-36,-24),(36,-24),(40,0),(36,24),(-36,24),(-40,0)]),('#f07aa0','#7ac8e0')[i],[(cur([(-34,4),(40,4),(40,30),(-34,30)]),('#a03a68','#38789a')[i])],1,5,0);c.restore()
        if baba>.05: [traco(c,[(px,130+j),(px+3*S(t*4),130+j+l*baba),(px,150+j+l*baba)],'#d8ecf4',e) for px,l,e in((-58,110,7),(66,70,5))]
        c.restore()
    T.pinta(f);_bracos(T,OE,OD,me or (-360+x,760),md or (360+x,760),'garra','garra',A,Q,A,Q,CT,1.35,1.75,None,(290.,270.),pel=1)
def retrato(i,p):
    """foto do ex, com arranhões"""
    g=skia.Surface(512,640);c=g.getCanvas();c.clear(skia.Color(*((60,74,70),(84,62,50),(50,58,86),(80,54,72),(66,72,50))[i%5]));_r(c,200,200,360,('#c8d8b8','#f0c890','#a8b8f0','#f0b0c8','#d8d890')[i%5],.6);M.aux=False;M.emi=[];M.T=1.
    k=(EXS[i%5]);c.save();c.translate(256,300);forma(c,cur([(-230,400),(-210,280),(-110,210),(110,210),(210,280),(230,400)]),('#6a2a34','#2a5a6a','#7a6a2a','#3a3a5a','#2a6a4a')[i%5],[(cur([(20,180),(260,240),(260,420),(60,420)]),'#1a1424')],1,8,0);c.scale(.98,.98);elenco.cabecaG(c,1.+i,k,(.1,-.12,.05,-.05,.12)[i%5],0,(.0,.1,0,.2,0)[i%5],.95,0,0,(0,.2,0,0,.1)[i%5],0,(.7,.2,.9,.5,.3)[i%5]);c.restore();r=random.Random(i+4)
    X=r.uniform(120,220);[(forma(c,cur([(X+z*62,70+z*16),(X+z*62+60,300),(X+z*62+96,560-z*20),(X+z*62+74,560-z*20),(X+z*62+34,300)]),'#120a0c',(),1,2,0)) for z in range(3)]
    cv2.imwrite(p,g.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].copy())
EXS=[]
for q in((0,'#2a1a14',0,'#1a100c',0,1.),(2,'#c89040',6,'#8a5a20',0,.96),(1,'#141014',3,'#0c080c',1,1.),(3,'#5a2a18',0,'#3a180c',2,1.),(2,'#38302c',6,'#28201c',1,1.05)): EXS.append(len(E_));E_.append(q)
CX=dict(lupe=(1300,2050,650,470),bruno=(1500,2150,750,470),luna=(1100,2050,550,420),loba=(1700,2100,850,560),zuleica=(1900,2300,950,560),sonia_costas=(900,1450,450,380),sonia=(1350,1450,740,380),osvaldo=(1300,2100,650,420),zuleica_grana=(1000,2000,500,560),espelho=(1000,2000,500,480))

# ================= SANGUE ANCESTRAL

while len(E_)%4: E_.append(E_[0])
ADR=len(E_);E_.append((2,'#2a1c1a',5,'#1a100e',0,.92));MAEE=len(E_);E_.append((3,'#15101a',4,'#0c0810',0,.92));HOM=len(E_);E_.append((len(elenco._P),'#0e0c14',0,'#08060a',0,1.0));PAII=len(E_);E_.append((len(elenco._P),'#1c1a24',5,'#121018',3,1.0));E2_=len(E_)
elenco._P=elenco._P+(('#c9c6d6','#6c6888','#2c2840','#eceaf8'),);PV=len(elenco._P)-1
XA,XS=elenco._P[2][:2];QA,QS=elenco._P[PV][:2]
def _t2(e,p):
    e=list(e);return tuple(e)
def pernas_(T,x,l,A,B,y0=820,g=1.): T.peca([curva([(s*l*.8+x*.3,y0),(s*l,1150),(s*l*.98,1500)],[78*g,66*g,52*g]) for s in(-1,1)],A,B,k=16);[T.peca([curva([(s*(l-4),1530),(s*(l+22),1548),(s*(l+52),1560)],[44,40,26])],'#d8d4dc','#5a5670',k=6,linha=7) for s in(-1,1)]
def adrian(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,medo=0.,me=None,md=None,mE='solta',mD='solta',treme=0.,cap=0.):
    """o protagonista: casaco escuro, moletom vinho por baixo"""
    x=4*S(t*1.)+treme*5*S(t*55);y=6*S(t*(1.6+1.6*medo))+treme*4*S(t*47);OE,OD=(-168+x,326+y),(168+x,326+y);a=(.95 if ab is None else ab)*pisca(t,.7);CA,CB='#2b3350','#0d1124'
    pernas_(T,x,52,'#23202e','#0a0912')
    T.peca([curva([(x,130+y),(x,230+y),(x,310+y)],[46,48,66])],XA,XS,k=10);_,CT=tronco_n(T,(OE,OD),((-84,850),(84,850)),CA,CB,brilho=.12,k=34)
    T.chapa([(-74+x,312+y),(0+x,384+y),(74+x,312+y),(84,560),(80,836),(-80,836),(-84,560)],'#8a1f35',1,0,6);T.chapa([(10+x,390+y),(74+x,316+y),(84,560),(80,832),(22,832)],'#54101f',.55)
    [T.risco([(s*30+x,392+y),(s*34+x+3*S(t*1.8+s),470+y),(s*32+x+5*S(t*1.8+s),560+y)],'#e8dcd4',7) for s in(-1,1)]
    T.peca([curva([(-104+x,300+y),(-60+x,352+y),(0+x,392+y),(60+x,352+y),(104+x,300+y)],[34,36,30,36,34],34)],'#9c2a40','#4a0e1c',k=12,linha=6)
    [T.peca([curva([(s*88+x,330+y),(s*98+x,470+y),(s*92,660),(s*92,850)],[24,26,18,16])],'#3a4468',CB,k=6,linha=6) for s in(-1,1)]
    cabeca(T,x*1.2,y,.90,ADR,gira=gira+2*S(t*1.1),ab=a,boca=boca,sorri=sorri,medo=medo,ox=ox,oy=oy,yaw=yaw)
    _bracos(T,OE,OD,me or (-165+x,730),md or (165+x,730),mE,mD,CA,CB,XA,XS,CT,.98,1.08,('#8a1f35','#4a0e1c'))
def mae(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,me=None,md=None,mE='solta',mD='solta',olho=0.,treme=0.):
    """a mãe: vestido longo escuro, broche; olho=1 dourado e presas"""
    x=4*S(t*.9);y=6*S(t*1.4);OE,OD=(-156+x,322+y),(156+x,322+y);a=(.85 if ab is None else ab)*pisca(t,1.6);VA,VB='#5a2140','#1e0a1c'
    for k_ in(3,2,1,0):
        for s in(-1,1): q=s*(66+k_*20);w=(8+3*k_)*S(t*1.2+k_*.8);T.peca([curva([(s*(40+k_*12)+x*1.2,-170+k_*20+y),(q*1.45+x,-50+y),(q*1.34+w*.4,120+y),(q*1.5+w,300+y),(q*1.3+w*1.4,470-k_*30+y),(q*1.42+w*1.8,580-k_*44+y)],[40,50,42,38,27,3],34)],('#1a1420','#28202f')[k_%2],'#08060c',k=6,linha=6,macio=.18)
    T.peca([curva([(i*28,800),(i*50,1120),(i*74+8*S(t*1.1),1600)],[56,72,80],26) for i in(-1.7,-.6,.6,1.7)],VA,VB,k=28,macio=.2)
    T.peca([curva([(x,130+y),(x,230+y),(x,310+y)],[43,44,62])],UA,US_,k=10);_,CT=tronco_n(T,(OE,OD),((-74,820),(74,820)),VA,VB,brilho=.2,k=34,fem=True)
    T.peca([curva([(-80+x,300+y),(-40+x,352+y),(x,372+y),(40+x,352+y),(80+x,300+y)],[22]*5,30)],'#c8a04a','#5a3c10',k=2,linha=6,brilho=.7);T.peca([curva([(x,382+y),(x,396+y)],[20,17])],'#ffd860','#8a5a10',k=2,linha=5,brilho=.9);T.peca([curva([(-80,812),(0,826),(80,812)],[15]*3)],'#c8a04a','#5a3c10',k=2,linha=5,brilho=.7)
    def rosto(c):
        for s in(-1,1): olho>.03 and _olho_l(c,s*66*.94+yaw*44+ox*10,-14+oy*6,28*min(1,olho*1.2)*max(.15,min(1,a*1.2)),olho)
        olho>.4 and [presa(c,s*26+yaw*48,134+3*boca,38*olho+6*boca,9) for s in(-1,1)]
    cabeca(T,x*1.2,y,.88,MAEE,gira=gira+2*S(t*1.),ab=a,boca=boca,sorri=sorri,ox=ox,oy=oy,yaw=yaw,frente=rosto)
    _bracos(T,OE,OD,me or (-150+x,700),md or (150+x,700),mE,mD,VA,VB,UA,US_,CT,.92,1.02,('#c8a04a','#5a3c10'))
def homem(T,t,boca=0.,ox=0.,oy=0.,yaw=0.,gira=0.,ab=None,sorri=0.,me=None,md=None,mE='garra',mD='garra',brilho=.8,treme=0.,k=None,forro='#5a0c1c'):
    """o vampiro do Conselho: sobretudo preto, gola alta, olhos vermelhos"""
    x=4*S(t*.8);y=7*S(t*1.);OE,OD=(-196+x,350+y),(196+x,350+y);a=(.8 if ab is None else ab)*pisca(t,2.4);PA,PB='#23202c','#07060c'
    for s in(-1,1): T.peca([curva([(s*160,400+y),(s*250+6*S(t*1.3),760),(s*300+16*S(t*1.3+s),1150),(s*340+26*S(t*1.3+s),1600)],[80,96,112,120],30)],'#17141e','#040308',k=10,linha=7,macio=.2)
    T.peca([curva([(i*40,860),(i*60,1180),(i*80+8*S(t*1.2),1620)],[70,86,88],26) for i in(-1.6,-.55,.55,1.6)],PA,PB,k=30,macio=.2)
    T.peca([curva([(x,130+y),(x,240+y),(x,340+y)],[54,56,78])],QA,QS,k=10);_,CT=tronco_n(T,(OE,OD),((-104,900),(104,900)),PA,PB,brilho=.2,k=38,g=1.1)
    T.chapa([(-60+x,330+y),(x,520+y),(60+x,330+y),(34+x,300+y),(-34+x,300+y)],'#e6e2ea',1,0,6);T.peca([curva([(x,340+y),(x,430+y),(x,512+y)],[26,24,6])],'#7a1024','#30040e',k=4,linha=5,brilho=.4);[T.peca([curva([(s*74,600+i*90)],[10])],'#b8bcc8','#40424e',k=1,linha=4,brilho=.9) for s in(-1,1) for i in range(3)]
    for s in(-1,1): T.chapa([(s*50+x,340+y),(s*150+x,330+y),(s*236+x,90+y),(s*250+x,-10+y),(s*186+x,90+y),(s*100+x,240+y)],'#1a1722',1,0,12);T.chapa([(s*62+x,326+y),(s*140+x,306+y),(s*220+x,90+y),(s*230+x,26+y),(s*176+x,104+y),(s*98+x,234+y)],forro)
    L=lambda c:(olhos_v(c,yaw,ox,oy,a,brilho),[presa(c,s*27+yaw*48,136-4*sorri+3*boca,32+6*boca) for s in(-1,1)])
    cabeca(T,x*1.2,y,.96,k or HOM,gira=gira+1.5*S(t*.9),ab=a,boca=boca,sorri=sorri,ox=ox,oy=oy,yaw=yaw,frente=L)
    _bracos(T,OE,OD,me or (-215+x,780),md or (215+x,780),mE,mD,PA,PB,QA,QS,CT,1.08,1.25,('#e6e2ea','#8a8698'),(250.,232.))
def pai(T,t,**k): homem(T,t,**{**dict(k=PAII,forro='#d8d4e4',brilho=.9),**k})
_AL=[]
for q in((1,'#141014',3,'#0c080c',0,.95),(3,'#5a2a18',4,'#3a180c',0,.92),(0,'#c89040',7,'#8a5a20',0,.95),(1,'#38302c',6,'#28201c',0,.95),(2,'#2a1a14',7,'#1a100c',0,.95),(2,'#7a2a18',4,'#4a180c',0,.92)): _AL.append(len(E_));E_.append(q)
def aluno(T,t,i=0,susto=0.,**k):
    """estudantes de capa preta, cada um com a cor do clã"""
    x=5*S(t*1.1+i);y=6*S(t*1.5+i*2);OE,OD=(-162+x,326+y),(162+x,326+y);C1,C2=(('#c8ccd8','#4a5060'),('#e0b040','#6a4810'),('#4a4660','#14121e'),('#c02838','#50081a'))[i%4];RA,RB='#1e1c2c','#07060e';P=elenco._P[E_[_AL[i%6]][2]]
    T.peca([curva([(j*36,780),(j*62,1150),(j*84,1600)],[70,86,92],26) for j in(-1.6,-.55,.55,1.6)],RA,RB,k=30,macio=.2);T.peca([curva([(x,130+y),(x,230+y),(x,310+y)],[46,48,66])],P[0],P[1],k=10);_,CT=tronco_n(T,(OE,OD),((-90,840),(90,840)),RA,RB,brilho=.1,k=34)
    [T.peca([curva([(s*84+x,304+y),(s*50+x,420+y),(s*30,620),(s*34,850)],[18,20,14,14])],C1,C2,k=4,linha=5,brilho=.3) for s in(-1,1)]
    cabeca(T,x*1.2,y,.90,_AL[i%6],gira=2*S(t+i),ab=(.85+.35*susto)*pisca(t,i*.7),boca=.15*susto+.35*susto*(i%2),medo=susto,**k);h=susto*sm_(i)
    _bracos(T,OE,OD,(-150+x+40*h,710-330*h),(150+x-40*h,710-330*h),'aberta' if h>.3 else 'solta','aberta' if h>.3 else 'solta',RA,RB,P[0],P[1],CT,.95,1.05)
sm_=lambda i:1. if i%3 else 0.
def diretor(T,t,boca=0.,susto=0.,me=None,md=None,**k):
    """idoso, barba, túnica azul"""
    x=4*S(t*.8);y=6*S(t*1.1);OE,OD=(-180+x,340+y),(180+x,340+y);TA,TB='#27406a','#0a1430'
    T.peca([curva([(j*40,840),(j*66,1180),(j*88,1620)],[80,96,100],26) for j in(-1.6,-.55,.55,1.6)],TA,TB,k=30,macio=.2);T.peca([curva([(x,130+y),(x,230+y),(x,330+y)],[54,56,74])],LA,LS,k=10);_,CT=tronco_n(T,(OE,OD),((-104,900),(104,900)),TA,TB,brilho=.15,k=36,g=1.08);[T.peca([curva([(s*92+x,316+y),(s*56+x,440+y),(s*34,640),(s*38,1000),(s*44,1600)],[22,24,18,18,20])],'#c8a04a','#5a3c10',k=4,linha=6,brilho=.4) for s in(-1,1)]
    cabeca(T,x*1.2,y,.94,DIR_,gira=2*S(t),ab=(.75+.4*susto)*pisca(t,3.),boca=boca,medo=susto,**k);_bracos(T,OE,OD,me or (-190+x,740),md or (190+x,740),'aberta','aberta',TA,TB,LA,LS,CT,1.05,1.12,('#c8a04a','#5a3c10'))
DIR_=len(E_);E_.append((2,'#c4c2cc',0,'#dedce4',2,1.02))
def trono(p):
    """retrato antigo do pai no trono"""
    g=skia.Surface(640,900);c=g.getCanvas();c.clear(skia.Color(58,40,34));_r(c,320,330,430,'#d89a58',.75);M.aux=False;M.emi=[];M.T=1.
    forma(c,cur([(70,900),(80,330),(130,120),(320,30),(510,120),(560,330),(570,900)]),'#7a5420',[(cur([(340,20),(620,120),(620,900),(420,900),(470,300)]),'#3a220c')],1,10,0);forma(c,cur([(130,900),(136,360),(180,190),(320,120),(460,190),(504,360),(510,900)]),'#5a1018',[(cur([(330,110),(540,200),(540,900),(420,900)]),'#2a060c')],1,7,0)
    for x_,y_ in((130,120),(320,30),(510,120)): c.drawPath(oval(x_,y_,24,24),tin('#1a100c',8));c.drawPath(oval(x_,y_,22,22),_t('#e0b050'))
    T=Tela(int(1500/2.2),int(1700/2.2),2.2,750/2.2,470/2.2);pai(T,1.,gira=0,me=(-300,820),md=(300,820));a=T.C;x=np.uint8(np.clip(a,0,1)*255);im=skia.Image.fromarray(np.ascontiguousarray(np.dstack([np.uint8(np.clip(a[...,:3]*1.,0,1)*255),x[...,3]])),colorType=skia.kRGBA_8888_ColorType);c.drawImageRect(im,skia.Rect.MakeXYWH(-55,150,750,850),skia.SamplingOptions(skia.FilterMode.kLinear))
    I=g.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].astype(np.float32);m=I.mean(2,keepdims=True);I=(m*.45+I*.55)*np.float32([.78,.95,1.08]);r=np.random.default_rng(2);I+=cv2.GaussianBlur(r.normal(0,1,I.shape[:2]).astype(np.float32),(0,0),1.2)[...,None]*16
    for _ in range(26): p0=r.integers(0,640),r.integers(0,900);cv2.line(I,tuple(map(int,p0)),(int(p0[0]+r.integers(-50,50)),int(p0[1]+r.integers(-90,90))),(150,180,200),1,16)
    cv2.imwrite(p,np.clip(I,0,255).astype(np.uint8))
def verso(p):
    a=np.full((900,640,3),(150,196,216),np.float32);r=np.random.default_rng(5);a+=cv2.GaussianBlur(r.normal(0,1,(900,640)).astype(np.float32),(0,0),22)[...,None]*260+r.normal(0,5,(900,640,1));y,x=np.mgrid[0:900,0:640];b=np.minimum(np.minimum(x,639-x),np.minimum(y,899-y));a*=np.clip(.55+b/90,0,1)[...,None];a=np.clip(a,0,255).astype(np.uint8).copy();g=skia.Surface(640,900);c=g.getCanvas();c.clear(0);F=skia.Font(skia.Typeface('DejaVu Serif',skia.FontStyle.BoldItalic()),84)
    for i,s_ in enumerate(('A CRIANÇA','SOBRE-','VIVEU')): pass
    for i,(s_,z) in enumerate((('A CRIANÇA',84),('SOBREVIVEU.',74))): F.setSize(z);w=F.measureText(s_);c.save();c.translate(320,400+i*130);c.rotate(-3);c.drawString(s_,-w/2,0,F,skia.Paint(Color=skia.Color(70,8,14),AntiAlias=True));c.restore()
    c.drawPath(curva_(),skia.Paint(Color=skia.Color(70,8,14),AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeWidth=6));q=g.makeImageSnapshot().toarray(colorType=skia.kBGRA_8888_ColorType).astype(np.float32);l=q[...,3:]/255;cv2.imwrite(p,(a*(1-l)+q[...,:3]*l).astype(np.uint8))
def curva_():
    P=skia.Path();P.moveTo(110,596);P.cubicTo(230,560,380,620,540,566);return P
CX.update(adrian=(1000,2050,500,420),mae=(1100,2050,550,420),homem=(1300,2100,650,440),pai=(1300,2100,650,440),aluno=(1000,2000,500,420),diretor=(1100,2050,550,440))

if __name__=='__main__':
    F=[]
    for fn,k in((adrian,dict(t=.5)),(adrian,dict(t=1.,boca=.4,medo=.8,md=(150,380),mD='aberta')),(mae,dict(t=1.)),(mae,dict(t=1.3,olho=1.,boca=.4)),(homem,dict(t=1.,sorri=.4)),(pai,dict(t=1.3,boca=.3)),(aluno,dict(t=1.,i=1,susto=1.)),(diretor,dict(t=1.1,susto=.5))):
        w,h,ox,oy=CX[fn.__name__];e=3.1;T=Tela(int(w/e),int(h/e),e,ox/e,oy/e);M.T=k['t'];fn(T,**k);a=T.C[...,3:];x=np.uint8(np.clip(T.C[...,:3]+(1-a)*np.float32([.22,.27,.38]),0,1)*255)[...,::-1];y=np.zeros((680,x.shape[1],3),np.uint8);y[:min(680,x.shape[0])]=x[:680];F.append(y)
    trono(_B+'k37/t/trono.png');verso(_B+'k37/t/verso.png');F+=[cv2.resize(cv2.imread(_B+f'k37/t/{n}.png'),(484,680)) for n in('trono','verso')]
    l=[np.hstack(F[:5]),np.hstack(F[5:])];w=max(q.shape[1] for q in l);cv2.imwrite(_B+'k37/q.jpg',np.vstack([np.pad(q,((0,0),(0,w-q.shape[1]),(0,0))) for q in l]))
