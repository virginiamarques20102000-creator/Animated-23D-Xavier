import sys;sys.argv,A=['x','t'],sys.argv[1:]
from motor import *
from base import *
import corpo,elenco
def quad(arq,a,t,k,vira=False,maos=None,gira=0,y=-900,z=2200,f=1150):
    M.T=5+t;M.corte=None;cm=Cam3(0,y,0,f=f);cm.foco=z;cm.dof=0;q=Q(cm);q.amb=(.3,.33,.42);q.lz((-900,-2400,900),'#ffe0c0',1.5,5000);q.teto=.7
    at=corpo.Ator(q,arq,a,200,0,z,k=k,vira=vira,gira=gira).pose(t);m=at.P[corpo.HP];at.P=at.P-[m[0],0,m[2]-z]
    for i,s in enumerate((-1,1)):
        if maos and maos[i]: h=at.P[corpo.HD];at.alcanca(s,h+np.array(maos[i],float));at.abre[i]=1
    def m_(q): q.plano('piso',(-3000,0,-500),(1,0,0),(0,0,1),6000,5000,1.);q.plano(None,(-3000,-3400,3600),(1,0,0),(0,1,0),6000,3400,1,'#5a7a8a');at.cena((lambda c:corpo.nuca(c,5+t,k)) if vira else (lambda c:elenco.cabecaG(c,5+t,k,ab=.85)),[((-600,-2700,1500),.6)],costas=vira)
    return cv2.resize(fim(revela(q,m_),0),(480,853),interpolation=cv2.INTER_AREA)
R=[quad('08_04',20,.5,10),quad('08_04',20,1.0,10),quad('08_04',20,.8,10,True),quad('18_08',668,.6,10,y=-1250,z=1300),quad('40_10',300,.5,11),quad('79_73',150,.5,12,maos=((-330,60,-300),(300,40,-320))),quad('40_10',300,.5,10,y=-1300,z=1000,maos=((-300,120,-200),(280,60,-250))),quad('18_08',600,.5,10,gira=50)]
if __name__=='__main__': cv2.imwrite('k29/corpos.jpg',np.vstack([np.hstack(R[:4]),np.hstack(R[4:])]))
