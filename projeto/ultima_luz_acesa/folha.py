import sys;from concurrent.futures import ProcessPoolExecutor as P
sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv/k32')
def f(j):
    import gente32 as G
    n,w,h,e,ox,oy,fil=j;T=G.Tela(w,h,e,ox/e,oy/e,fil=fil);getattr(G,n)(T);G.np.save(G._B+f'k32/{n}.npy',T.C);return n
J=[('caio_pe',1240,2000,1.,740,1930,'#7fd0ff'),('avo_pe',1000,2000,1.,560,1930,'#ffc27a'),('caio_nada',1560,820,1.4,860,560,'#7fd0ff'),('avo_fundo',1100,1420,1.,550,640,'#3f8f98')]
if __name__=='__main__':
    import cv2,numpy as np,time;J=[j for j in J if len(sys.argv)<2 or j[0] in sys.argv[1:]];t=time.time()
    with P(4) as p: print(list(p.map(f,J)),time.time()-t)
    B='/tmp/claude-0/s/651813703852/scratchpad/nv/k32/';R=[]
    for n,*_ in J: C=np.load(B+n+'.npy');I=C[...,:3]+(1-C[...,3:])*np.array([.36,.42,.48]);I=(I[...,::-1]*255).clip(0,255).astype(np.uint8);k=1100/I.shape[0];R.append(cv2.resize(I,None,fx=k,fy=k,interpolation=cv2.INTER_AREA))
    cv2.imwrite(B+'p.jpg',np.hstack(R))
