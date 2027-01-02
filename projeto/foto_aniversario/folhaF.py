import sys;sys.argv=['x','t']
from filme import *
import filme as F
# as fotos são tiradas das próprias cenas
def tira(n,fn,t,d,T):
    M.T=T;M.corte=None;M.golpe=0;M.lado=1;M.fil='#ffc890';q,m,p=fn(t,d,T);p.pop('flash',0);p['cromo']=0;I=fim(revela(q,m),0,**(p|dict(sat=1.05,cor=(1.05,.97,.80))));h,w_=I.shape[:2];H=int(w_*1.27);y=int((h-H)*.45);cv2.imwrite(B+f't/foto_{n}.png',cv2.resize(I[y:y+H],(560,int(560*1.27)),interpolation=cv2.INTER_AREA));return I
R=[tira('18',lambda t,d,T:yard(t,d,T,(120,-1500,-450,0,0,2,1050),(120,-1500,-450,0,0,2,1050),foco=1900,vz=4300,sil=.3),.5,1.,2.),
tira('25',lambda t,d,T:K(t,d,T,(200,-1550,-500,1,0,2,1050),(200,-1550,-500,1,0,2,1050),luz=1.,festa=True,k=12,sorri=.8,medo=0,ab=.8,ox=0,oy=0,dof=.2,atras=lambda q:D(q,T,700,-1880,3050,1.,sil=.2,boca=.05,maos=[(-330,300,-20,1),(330,240,20,1)])),.5,1.,2.),
tira('32',lambda t,d,T:(lambda r:(r[0],lambda q:(r[1](q),maoC(q,T,1.,300,-1270,1290)),{}))(K(t,d,T,(100,-1650,-350,0,0,-2,1050),(100,-1650,-350,0,0,-2,1050),luz=1.,festa=True,k=10,sorri=.7,medo=0,ab=.8,ox=0,oy=0,dof=.2,atras=lambda q:D(q,T,430,-2150,2050,1.,sil=.15,boca=.05,maos=None))),.5,1.,2.),
tira('33',lambda t,d,T:K(t,d,T,(0,-2000,560,0,36,3,1050),(0,-2000,560,0,36,3,1050),luz=.45,vela=0.,medo=.7,ab=.12,suor=1.,dof=.2,rosto=.42),.5,1.,2.)]
cv2.imwrite(B+'k29/fotos.jpg',np.hstack([cv2.resize(r,(480,853),interpolation=cv2.INTER_AREA) for r in R]))
