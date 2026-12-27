import numpy as np,cv2
K='p1 p5 p25 p50 p75 p95 p99 media satHSV croma aSom bSom aLuz bLuz preto branco nitTopo nitMed contrLocal mov zoom vinheta topo meio base'.split()
A=np.load('est/ref.npz')['R'];B=np.load('est/nos.npz')['R']
med=lambda R,k:np.median(R[:,K.index(k)])
print('metrica  ref   nosso');[print(f'{k:10s} {med(A,k):8.3f} {med(B,k):8.3f}  | ref p10-p90 {np.percentile(A[:,j],10):.3f} {np.percentile(A[:,j],90):.3f}') for j,k in enumerate(K)]
print('faixa dinâmica p95-p5',np.median(A[:,5]-A[:,1]),np.median(B[:,5]-B[:,1]))
c=lambda R,n:[R[i:i+30] for i in range(0,len(R)-10,30)]
print('seg luz p5 p95 sat contr mov zoom foco(top/med) bSom bLuz')
for s,r in enumerate(c(A,30)):
    m=np.median(r,0);g=lambda k:m[K.index(k)];print(f"{s:2d} {g('media'):.2f} {g('p5'):.2f} {g('p95'):.2f} {g('satHSV'):.2f} {g('contrLocal'):.3f} {g('mov'):5.1f} {g('zoom'):+5.1f} {g('nitTopo')/max(1e-4,g('nitMed')):4.1f} {g('bSom'):4.0f} {g('bLuz'):4.0f}")
e=np.where(A[:,7]<.06)[0];print('quadros escuros (piscadas):',[ (int(x),round(x/30,2)) for x in e if x-1 not in e], len(e))
