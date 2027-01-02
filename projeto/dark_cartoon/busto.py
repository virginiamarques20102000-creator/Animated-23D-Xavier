import sys;sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/d8')
from gente import *
from fundo import *
import time
def cena(c,t,**k):
    ceu(c,t,lua=(600,560,330));nuvens(c,t,(0,0));morros(c,(0,0));arvore(c,60,1420,1.15,'#0e1738',t,3,1,'#2a3f82');arvore(c,1040,1400,.95,'#0f1a40',t,8,-1,'#2a3f82');nevoa(c,t,1400,.22)
    c.save();c.translate(262,1330);c.scale(.98,.98);tiao(c,t,yaw=.55,boca=.35,medo=1.,ox=.7,oy=-.3,gira=-3);c.restore()
    c.save();c.translate(690,960);c.scale(1.08,1.08);exu(c,t,yaw=-.35,boca=k.get('boca',.5),braco=k.get('braco',1.),ox=-.5,gira=2,vento=.3);c.restore()
    nevoa(c,t,1850,.20,s=3);poeira(c,t);grao(c,0)
if __name__=='__main__':
    s=skia.Surface(W,H);t0=time.time();cena(s.getCanvas(),1.);im=s.makeImageSnapshot();im.save('/tmp/claude-0/s/651813703852/scratchpad/p6/m.png',skia.kPNG);print(time.time()-t0)
