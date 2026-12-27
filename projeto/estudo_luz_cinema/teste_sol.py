import sys;V=sys.argv[1:];sys.argv=['x','t'];sys.path[:0]=['k30','est']
import filme as F,cinema as C,numpy as np,cv2
G={};o3=F.acaba3
def pega(O,Z,X,A,s,t,d,T,k):
    G['a']=o3(O.copy(),Z.copy(),X,A,s,t,d,T,k);H,W=F.H,F.W;O=np.maximum(cv2.resize(O,(W,H),interpolation=cv2.INTER_CUBIC),0);O=np.maximum(O+.5*(O-cv2.GaussianBlur(O,(0,0),1.)),0);Z=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST)
    j=s.cm.p((0,-1700,8950));sol=j[:2] if (s.cm.v((0,-1700,8950))[2]>0 and N!='b1') else None;f0=s.foco or (s.cz if s.quem else float(np.median(Z[800:1120,430:650])))
    def caio(O):
        if X is None: return O
        z=cv2.GaussianBlur((Z>s.cz-60).astype(np.float32),(0,0),.8);al=(cv2.GaussianBlur(A,(0,0),.6)*z)[...,None];return O*(1-al)+X*1.0*al
    Zc=Z if X is None else np.where(A>.5,np.minimum(Z,s.cz),Z)
    O=caio(O)[...,::-1].copy();O=C.nevoa(O,Zc,.42,11000.,sol,.085);
    if sol is not None: O=C.raios(O,sol,1.1,corte=.35)
    O=C.foco(O,Zc,f0,.42)
    if N=='a2': v=np.full(Z.shape,95.,np.float32)*np.clip(1600/np.maximum(Z,300),.2,2.5);O=C.borrao(O,v,v*0)
    x,e=C.tom(C.halo(O),alvo=.46,forca=.85);print(N,'expo',round(float(e),2));G['b']=(x[...,::-1]*255 if BGR else x*255).astype(np.uint8);return G['a']
BGR=True;F.acaba3=pega;S0=F.S_.__init__
R=[]
for N in V:
    n,u=N.split(':');N=n;i=[f.__name__ for _,f in F.CENAS].index(n);a=F.CENAS[i][0];b=F.CENAS[i+1][0];T0=a+(b-a)*float(u)
    fn=F.CENAS[i][1]
    def g(t,d,T,fn=fn): s=fn(t,d,T);s.l=[(p,(30,23.5,15.) if e else tuple(q*1.2 for q in c),r,e) for p,c,r,e in s.l];s.am=(.085,.095,.105);s.vol=1.5;s.fog*=1.2;return s
    for j in range(8): F.quadro(T0+(j-7)/600.,j,zera=j==0)
    A_=G['a']
    F.CENAS[i]=(a,g)
    for j in range(8): F.quadro(T0+(j-7)/600.,j,zera=j==0)
    R+=[A_,G['b']]
    for q in(A_,G['b']): Y=q[...,::-1].astype(float)/255@[.2126,.7152,.0722];print(n,'luz p5/50/95',np.percentile(Y,[5,50,95]).round(2))
cv2.imwrite('est/ad.jpg',np.hstack([cv2.resize(q,(540,960),interpolation=cv2.INTER_AREA) for q in R]),[1,94])
