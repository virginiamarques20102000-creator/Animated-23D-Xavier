"""compara andares: teste.py saida arq:a:n:z ..."""
import sys;sys.argv,A=['x','t'],sys.argv[1:]
from filme import *
import corpo
def cena(arq,a,n,z):
    def f(t,d,T):
        q=livre(t,d,(-260,-620,150,-6,-5,-6,900),(120,-700,420,3,-4,4,980),T,foco=1500,luz=.9,teto=.66);q.lz((300,-1200,900),AMB,.7,1900)
        at=corpo.Ator(q,arq,a,n,0,z).pose(t);q.cam.foco=max(700,float(at.P[0][2]-q.cam.o[2]))
        def m(q):
            sala_(q,T,0);at.sombra([((0,-2780,1900),.55),((0,-2780,500),.4)]);at.desenha(lambda c:elenco.cabecaG(c,T,8,yaw=.1*noi(t,2),boca=BL(T,'n2')*.8,ab=.85*pis(t,1.),suor=.1,medo=0,refl=OL(T)))
        return q,m,{}
    return f
R=[]
for s in A[1:]:
    arq,a,n,z=s.split(':');f=cena(arq,int(a),int(n),float(z));r=[]
    for t in(.1,.45,.8,1.15,1.5,2.2,3.0): M.corte=('seco','seco');M.lado=1;M.golpe=0;M.T=14.79+t;M.sol=None;q,m,x=f(t,3.23,14.79+t);r.append(cv2.resize(fim(revela(q,m),1,**x),(300,533),interpolation=cv2.INTER_AREA))
    R.append(np.hstack(r))
cv2.imwrite(B+f'k29/{A[0]}.jpg',np.vstack(R))
