"""atores34.py — Zuleica (vampira de 400 anos) e Dona Sônia (caçadora). 1000 un = 1 m; origem nos olhos"""
import sys;sys.path[:0]=['/tmp/claude-0/s/651813703852/scratchpad/nv/k32']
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
CX=dict(zuleica=(1900,2300,950,560),sonia_costas=(900,1450,450,380),sonia=(1350,1450,740,380))
if __name__=='__main__':
    F=[]
    for fn,k in((zuleica,dict(t=.4)),(zuleica,dict(t=1.3,me=(-260,240),mE='aponta',boca=.6,ox=.1)),(zuleica,dict(t=.35,asa=1.,sorri=.6,me=(-420,520),md=(420,520))),(sonia_costas,dict(t=.6)),(sonia_costas,dict(t=.6,ferro=1.)),(sonia,dict(t=1.4,sorri=.5)),(sonia,dict(t=1.,mau=1.,est=1.,sorri=.8,boca=.2)),(sonia,dict(t=1.2,mau=1.,est=1.,grito=.8,treme=1))):
        w,h,ox,oy=CX[fn.__name__];e=3.1;T=Tela(int(w/e),int(h/e),e,ox/e,oy/e);M.T=k['t'];fn(T,**k);a=T.C[...,3:];x=np.uint8(np.clip(T.C[...,:3]+(1-a)*np.float32([.22,.27,.38]),0,1)*255)[...,::-1];y=np.zeros((745,x.shape[1],3),np.uint8);y[:min(745,x.shape[0])]=x[:745];F.append(y)
    l=[np.hstack(F[:3]),np.hstack(F[3:])];w=max(q.shape[1] for q in l);cv2.imwrite(_B+'k34/q.jpg',np.vstack([np.pad(q,((0,0),(0,w-q.shape[1]),(0,0))) for q in l]))
