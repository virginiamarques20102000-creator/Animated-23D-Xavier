"""folha de teste dos atores 3D"""
import sys,os;_B='/caminho/do/projeto/nv/';sys.path[:0]=[_B+'k48',_B+'k29',_B+'k32'];os.environ['S2']='1'
from base import *
import c4 as C3,gente3d as G,time
from c4 import *
CH=mat('chao_t',c=(.35,.30,.28),ru=.35,re=.4);quad((-6,0,-6),(12,0,0),(0,0,12),CH);quad((-6,0,3),(12,0,0),(0,6,0),mat('par_t',c=(.42,.36,.42),ru=.9));guarda('t');pronto();usa('t')
LZ=[((-1.6,3.0,-2.6),(8,6.5,5.),.25,0),((2.4,2.2,-1.2),(2.5,3,4.5),.3,0),((0,2.8,2.2),(4,3.5,5),.2,0)]
def foto(ats,cam,al,f=900,w=540,h=960,n=8,T=1.2):
    c=(cam[0]*1000,-cam[1]*1000,cam[2]*1000,0,0,0,f);v=np.array([al[0]*1000-c[0],-al[1]*1000-c[1],al[2]*1000-c[2]]);cm=Cam3(*c[:3],-math.degrees(math.atan2(v[0],v[2])),math.degrees(math.atan2(v[1],math.hypot(v[0],v[2]))),0,f);D=[]
    for a in ats: D+=G.ator(*a[0],cam=cam,**a[1])[0]
    for k in range(n): O,Z=C3.quadro(cm,T,LZ,D,(.03,.03,.04),0,0,1.,w,h,k,k==0)
    O=np.nan_to_num(O);O=O*1.0;O=O*(2.51*O+.03)/(O*(2.43*O+.59)+.14);return (np.clip(O,0,1)**(1/2.2)*255).astype(np.uint8)
if __name__=='__main__':
    R=[];t=time.time();V=(-.0,1.72,0)
    C2=(0.05,1.62,-1.2)
    for k in(dict(),dict(boca=.8),dict(sorri=.9),dict(sorri=.6,boca=.6,mau=.6)): R.append(foto([(('cacadora',(0,1.64,0),1.,-10),dict(olha=C2,**k))],C2,(0,1.58,0),3800))
    print(time.time()-t);cv2.imwrite(B+'k48/z.jpg',np.hstack(R))
