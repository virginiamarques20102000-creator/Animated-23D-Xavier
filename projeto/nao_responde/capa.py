"""capa.py — capa de canal 2560x1440: câmera aberta em pé, com recorte da faixa do meio (S2=2.3704)"""
import sys;o=sys.argv[1];ROL=float(sys.argv[2]) if len(sys.argv)>2 else 0;sys.argv=['x','t']
from filme import *
T=50.;t=1.;M.T=T;M.corte=('seco','seco');M.lado=1;M.golpe=0;M.sol=None
P_=(0,-1625,0,0,0,ROL,562.5)
q=livreK(t,3.,P_,P_,T,foco=2050,vai=0.,dof=.3,lzs=[((-2300,-1700,2500),'#ff6a28',1.3,3000),((2300,-1700,2500),'#ff6a28',1.3,3000),((0,-1900,300),'#ffd8b0',.8,2300),((-900,-2300,900),'#b8ccff',1.35,2900),((900,-2300,900),'#b8ccff',1.2,2900),((0,-1500,2150),'#ff6a28',1.5,2100)]);q.fx.clear()
E_=[(-860,2000,LUC,-1590,.35,'40_10',600),(860,2000,MAE,-1560,.35,'40_10',2420),(-440,1880,10,-1600,.2,'40_10',900),(440,1880,CAIO,-1600,-.2,'40_10',300)]
def m(q):
    estrada(q,T,brasas=1.)
    [q.bb(x,10,z,1.,fogoP,t=T+x*.01,f=.85,e=e) for x,y,z,e in((-3900,120,4300,5.2),(-2550,60,3900,4.),(-1900,0,3600,3.),(3900,120,4300,5.2),(2600,60,3900,4.),(1950,0,3600,3.))]
    D(q,T,0,-1745,2500,1.12,boca=.16,gira=0,maos=[(-560,330,-24,1.15),(560,330,24,1.15)])
    for x,z,k,y,yw,c,a in E_: vig(q,t,T,x,z,k=k,y=y,clip=(c,a),mov=0.,yaw=yw*.5,pit=0.,ab=.95,ox=0.,oy=0.,medo=.45,suor=.3,refl=RV(0,.8,1),maos=None)()
I=fim(revela(q,m),0,sat=1.34);h,w=I.shape[:2];b=int(w*9/16);I=I[h//2-b//2:h//2-b//2+b];I=cv2.resize(I,(2560,1440),interpolation=cv2.INTER_AREA);cv2.imwrite(o,I)
v=I.copy();cv2.rectangle(v,(507,508),(2053,931),(255,255,255),4);cv2.imwrite(o[:-4]+'_ver.jpg',np.vstack([cv2.resize(v,(1280,720)),cv2.resize(I[508:931,507:2053],(1280,350))]))
