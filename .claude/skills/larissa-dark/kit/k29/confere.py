"""confere.py — depois do render: quadro faltando, piscada de 1 quadro, imagem parada; e folhas F1/F2 do filme inteiro"""
import sys;sys.argv=['x','t']
from filme import *
from concurrent.futures import ThreadPoolExecutor
N_=int(FIM*FPS);ar=lambda i:B+f'k29/f/{i:05d}.jpg';fa=[i for i in range(N_) if not os.path.exists(ar(i))];print('quadros',N_,'faltando',len(fa),fa[:20])
if fa: sys.exit('renderize os que faltam antes de juntar: o vídeo seria cortado ali')
g=lambda i:cv2.imread(ar(i),cv2.IMREAD_REDUCED_GRAYSCALE_8).astype(np.float32)
with ThreadPoolExecutor(3) as e: X=np.stack(list(e.map(g,range(N_))))
d=np.abs(np.diff(X,axis=0)).mean((1,2));p=[i for i in range(1,N_-1) if min(d[i-1],d[i])>2.5 and np.abs(X[i+1]-X[i-1]).mean()<.5*min(d[i-1],d[i])]
print('piscadas de 1 quadro',len(p),p[:25]);z=np.where(d<.02)[0];print('parados',len(z),[round(float(x)/FPS,2) for x in z[:10]])
I=list(np.linspace(8,N_-20,120).astype(int))
for k in(0,1): F=[cv2.resize(cv2.imread(ar(i),cv2.IMREAD_REDUCED_COLOR_4),(200,356)) for i in I[k*60:k*60+60]];cv2.imwrite(B+f'k29/F{k+1}.jpg',np.vstack([np.hstack(F[r:r+12]) for r in range(0,60,12)]))
