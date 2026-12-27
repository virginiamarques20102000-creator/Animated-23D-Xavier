import sys;from concurrent.futures import ProcessPoolExecutor as P
sys.path.insert(0,'/tmp/claude-0/s/651813703852/scratchpad/nv/k32')
D={'n':(1900,1000,900,600,'nada'),'c':(900,1800,450,1050,'costas'),'b':(900,1200,450,330,'busto'),'m':(800,2000,400,1930,'molhado'),'a':(1100,1900,640,1800,'avo'),'v':(800,1100,400,380,'vizinho'),'s':(760,1150,380,1090,'sentado'),'f':(1100,1400,550,600,'morta'),'i':(800,500,120,240,'bracomorto')}
def f(j):
    import atores as G,cv2,numpy as np;k,kw=j;w,h,ox,oy,n=D[k];e=2.;T=G.Tela(int(w/e),int(h/e),e,ox/e,oy/e,fil='#7fd0ff')
    try: getattr(G,n)(T,**kw)
    except Exception:
        import traceback;print(k,traceback.format_exc()[-700:])
    C=T.C;I=C[...,:3]+(1-C[...,3:])*np.array([.30,.40,.46]);return (I[...,::-1]*255).clip(0,255).astype(np.uint8)
def folha(J,saida,alt=520,col=6):
    import cv2,numpy as np
    with P(4) as p: R=list(p.map(f,J))
    R=[cv2.resize(r,None,fx=alt/r.shape[0],fy=alt/r.shape[0],interpolation=cv2.INTER_AREA) for r in R];L=[np.hstack(R[i:i+col]) for i in range(0,len(R),col)];w=max(l.shape[1] for l in L);cv2.imwrite(saida,np.vstack([np.pad(l,((0,0),(0,w-l.shape[1]),(0,0))) for l in L]))
if __name__=='__main__':
    B='/tmp/claude-0/s/651813703852/scratchpad/nv/k32/'
    if sys.argv[1]=='1': folha([('n',dict(t=t)) for t in(0,.21,.42,.63,.84,1.05)],B+'q1.jpg',330,3)
    if sys.argv[1]=='2': folha([('c',dict(t=.3)),('b',dict(t=.5,medo=.7)),('m',dict(t=.4,k=.5)),('a',dict(t=.4,boca=.4)),('a',dict(t=1.,alvo=(-420,-1330),pose='aponta')),('v',dict(t=.4)),('v',dict(t=.4,quem='celia',yaw=.4)),('v',dict(t=.4,quem='tio',yaw=-.4)),('s',dict(t=.4,i=0)),('s',dict(t=.4,i=1)),('s',dict(t=.4,i=2)),('s',dict(t=.4,i=3,vira=.9)),('f',dict(t=.4,b=.05)),('f',dict(t=.6,b=1.,alc=1.)),('i',dict(t=.4))],B+'q2.jpg',560,5)
