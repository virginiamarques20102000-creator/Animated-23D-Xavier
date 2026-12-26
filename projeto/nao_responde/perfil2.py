"""perfil.py — foto de perfil quadrada (pensada para o corte redondo)"""
import sys;o=sys.argv[1];sys.argv=['x','t']
from filme import *
T=50.;t=1.;M.T=T;M.corte=('seco','seco');M.lado=1;M.golpe=0;M.sol=None
P_=(20,-1490,560,0,0,0,1330)
q=livreK(t,3.,P_,P_,T,foco=1040,vai=0.,dof=.35,lzs=[((-100,-1150,700),'#fff0d0',1.9,1900),((-520,-1950,900),'#b8ccff',1.25,2100),((0,-1600,1900),'#6aa0ff',1.5,2600)])
q.fx.clear()
g=vig(q,t,T,0,1600,k=CAIO,y=-1500,clip=('40_10',300),mov=0.,ab=1.,ox=0.,oy=0.,yaw=0.,pit=0.,medo=.12,suor=0.,sorri=0.,refl=RV(0,0,1),maos=None,gira=0)
def m(q): q.plano(None,(-6000,-7000,3000),(1,0,0),(0,1,0),12000,9000,1,'#24509a');g()
I=fim(revela(q,m),0,sat=1.34,cromo=0.);h,w=I.shape[:2];c=int(h*.5);I=I[c-w//2-int(w*.03):c-w//2-int(w*.03)+w]
cv2.imwrite(o,I);k=cv2.resize(I,(600,600),interpolation=cv2.INTER_AREA);r=np.zeros_like(k);cv2.circle(r,(300,300),300,(1,1,1),-1);cv2.imwrite(o[:-4]+'_ver.jpg',np.hstack([k,k*r,cv2.copyMakeBorder(cv2.resize(k*r,(110,110),interpolation=cv2.INTER_AREA),245,245,20,20,cv2.BORDER_CONSTANT)]))
