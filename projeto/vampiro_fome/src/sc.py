"""sc.py — procura quadro preto, congelado, faltando ou com pulo"""
import cv2,numpy as np,os,sys
from concurrent.futures import ThreadPoolExecutor as E
cv2.setNumThreads(1);a,b=int(sys.argv[1]),int(sys.argv[2]);F=[i for i in range(a,b) if os.path.exists(f'k60/f/{i:05d}.jpg')]
print('faltam',b-a-len(F));g=lambda i:(lambda I:(I.astype(np.float32) if I is not None else np.zeros((240,135),np.float32)))(cv2.imread(f'k60/f/{i:05d}.jpg',cv2.IMREAD_REDUCED_GRAYSCALE_8))
with E(3) as e: I=list(e.map(g,F))
m=np.array([x.mean() for x in I]);d=np.array([0]+[abs(I[k]-I[k-1]).mean() for k in range(1,len(I))])
print('escuros',[F[k] for k in range(len(I)) if m[k]<4]);print('parados',[F[k] for k in range(1,len(I)) if d[k]<.12][:40]);md=np.array([np.median(d[max(0,k-6):k+7]) for k in range(len(d))]);print('pulos',[(F[k],round(F[k]/60,2),round(float(d[k]),1),round(float(md[k]),1)) for k in range(1,len(I)) if d[k]>5*md[k]+6])
