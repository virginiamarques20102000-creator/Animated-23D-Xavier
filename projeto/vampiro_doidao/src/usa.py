import sys,json;sys.path[:0]=['k52'];sys.argv=['x','t']
exec(open('k52/filme.py').read().replace("if __name__=='__main__':","if 0:"))
import numpy as np
print(len(C3._t),'texturas');us=set()
for k,v in C3.SETS.items():
    for _,m in v: us|=set(np.unique(m).tolist())
# materiais que aparecem em quadros móveis
import c4;orig=c4.L.malha
S=set();ql=C3.quadro
def esp(cm,T,l,din=(),*a,**k):
    for x in din:
        S.update([int(x[1])] if np.isscalar(x[1]) else np.unique(x[1]).tolist())
    raise StopIteration
C3.quadro=esp
for T in np.arange(0,FIM,.12):
    try: quadro(float(T))
    except StopIteration: pass
us|=S;inv={v:k for k,v in C3._t.items()};uso=set()
for i in us: m=C3.MA[i];uso|={m.d,m.n,m.r}
nao=[p for p,i in C3._t.items() if i not in uso and 'moon' not in p and 'night-sky' not in p and 'k46' not in p and 'k52/t2' not in p]
json.dump(nao,open('k52/naousa.json','w'));print(len(nao),nao[:80])
