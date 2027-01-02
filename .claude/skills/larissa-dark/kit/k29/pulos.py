"""pulos.py — mede, sem renderizar, se alguma mão, pé ou cabeça salta de um quadro para o outro (>70 mm por quadro)"""
import sys;sys.argv=['x','t']
from filme import *
L_=[];i0=corpo.Ator.__init__
def ini(s,*a,**k): i0(s,*a,**k);L_.append(s)
corpo.Ator.__init__=ini;corpo.Ator.desenha=lambda *a,**k:None;corpo.Ator.cena=lambda *a,**k:None;Q.bb=lambda *a,**k:None;Q.plano=lambda *a,**k:None
nm=dict(cabeca=corpo.HD,maoE=corpo.LH,maoD=corpo.RH,peE=corpo.LF,peD=corpo.RF,cotE=corpo.LFA,cotD=corpo.RFA)
for i,(a,fn) in enumerate(CENAS):
    if fn in(preto,preto1): continue
    d=(CENAS[i+1][0] if i+1<len(CENAS) else FIM)-a;V=[]
    for k in range(int(d*FPS)):
        T=a+k/FPS;M.T=T;M.corte=('seco','seco');M.lado=1;M.golpe=0;L_.clear();q,m,p=fn(k/FPS,d,T);q.c=skia.Surface(8,8).getCanvas();m(q)
        if L_: V.append(L_[-1].P[list(nm.values())].copy())
    if len(V)>1:
        s=np.linalg.norm(np.diff(np.array(V),axis=0),axis=2);b=[(n,'quadro',int(s[:,j].argmax()),'mm',int(s[:,j].max())) for j,n in enumerate(nm) if s[:,j].max()>70];print(fn.__name__,len(V),'PULO' if b else 'ok',b or '')
