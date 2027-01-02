"""furos.py <0-3> — procura buraco em manga/calça (união de formas que falhou) em 1 de cada 4 quadros; rode 0 1 2 3 em paralelo"""
import sys;k0=int(sys.argv[1]);sys.argv=['x','t']
from filme import *
n_=[0];nova=corpo.une
def testa(*p):
    r=nova(*p);b=p[0].getBounds();B0=skia.Rect(b.left(),b.top(),b.right(),b.bottom());[B0.join(x.getBounds()) for x in p[1:]];s=90/max(B0.width(),B0.height(),1);A=[]
    for F in(p,(r,)):
        m=skia.Surface(96,96);c=m.getCanvas();c.scale(s,s);c.translate(-B0.left()+2/s,-B0.top()+2/s)
        for x in F:
            if F is p: x=skia.Path(x);x.setFillType(skia.PathFillType.kWinding)
            c.drawPath(x,skia.Paint(Color=0xffffffff))
        A.append(m.makeImageSnapshot().toarray()[...,3].astype(float).sum()/255)
    if A[0]-A[1]>A[0]*.012+6: n_[0]+=1
    return r
corpo.une=testa;Q.plano=lambda *a,**k:None;R=[]
for i in range(k0,int(FIM*FPS),4):
    T=i/FPS;j=cena(T);a,fn=CENAS[j];d=(CENAS[j+1][0] if j+1<len(CENAS) else FIM)-a;M.T=T;M.corte=('seco','seco');M.lado=1 if j%2 else -1;M.golpe=0;M.aux=False;M.emi=[];M.tapa=None;n_[0]=0;q,m,p=fn(T-a,d,T);s=skia.Surface(8,8);q.c=s.getCanvas();m(q)
    if n_[0]: R.append(i)
print(json.dumps(R))
