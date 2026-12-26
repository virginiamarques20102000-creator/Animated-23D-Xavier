"""parado.py — quanto a imagem muda por segundo em cada cena (quadros prontos); baixo = parece foto"""
import sys;sys.argv=['x','t']
from filme import *
from concurrent.futures import ThreadPoolExecutor as P
le=lambda i:cv2.GaussianBlur(cv2.imread(B+f'k29/f/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_8),(0,0),1.).astype(np.float32)
J=[(f.__name__,a+k/3,b-a) for (a,f),(b,_) in zip(CENAS,CENAS[1:]) for k in range(max(1,int((b-a-.4)*3)))]
def d(j): i=int((j[1]+.12)*60);x,y=le(i),le(i+15);return abs(x-y).mean()/(x.mean()+8)*100
with P(3) as p: V=list(p.map(d,J))
R={}
for (n,_,l),v in zip(J,V): R.setdefault((n,round(l,1)),[]).append(round(float(v),1))
for k,v in sorted(R.items(),key=lambda x:min(x[1][:-1] or x[1])): print(*k,v)
