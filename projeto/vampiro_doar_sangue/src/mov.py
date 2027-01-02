import cv2,glob,sys,numpy as np
# conferência de movimento: saltos entre quadros vizinhos que não são cortes
L=sorted(p for p in glob.glob('k100/f/?????.jpg'));d={};a=None;ia=None
st=int(sys.argv[1]) if len(sys.argv)>1 else 0
for p in L:
    i=int(p[-9:-4])
    if i<st: continue
    x=cv2.imread(p,cv2.IMREAD_REDUCED_COLOR_8)
    if x is None: print('RUIM',p);continue
    x=x.astype(float)
    if ia==i-1: d[i]=abs(x-a).mean()
    a,ia=x,i
k=sorted(d);m=np.array([d[i] for i in k])
for j,i in enumerate(k):
    v=np.median(m[max(0,j-6):j+7])
    if m[j]>3*v+2.: print(i,round(i/60,2),round(m[j],1),round(v,1))
print(len(L),'mediana',np.median(m))
