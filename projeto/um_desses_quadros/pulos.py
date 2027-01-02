"""pulos.py — mede, sem renderizar, se mão, pé ou cabeça do Caio salta de um quadro para o outro (>70 mm)"""
import sys;sys.argv=['x','t']
from filme import *
L_=[];i0=corpo.Ator.__init__
def ini(s,*a,**k): i0(s,*a,**k);L_.append(s)
corpo.Ator.__init__=ini;nm=dict(cabeca=corpo.HD,maoE=corpo.LH,maoD=corpo.RH,peE=corpo.LF,peD=corpo.RF)
for i,(a,fn) in enumerate(CENAS):
    if fn.__name__ not in 'b1 b3 b5 c4 d1 d8 e1 e3'.split(): continue
    d=(CENAS[i+1][0])-a;V=[]
    for k in range(1,int(d*FPS)-1): L_.clear();s=fn(k/FPS,d,a+k/FPS);s.quem(Q(s.cm));V.append(L_[-1].P[list(nm.values())].copy())
    s=np.linalg.norm(np.diff(np.array(V),axis=0),axis=2);b=[(n,int(s[:,j].argmax()),int(s[:,j].max())) for j,n in enumerate(nm) if s[:,j].max()>70];print(fn.__name__,len(V),'PULO' if b else 'ok',b or '')
