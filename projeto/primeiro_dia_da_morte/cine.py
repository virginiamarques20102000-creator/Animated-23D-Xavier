"""cine.py — camada de cinema: luz volumétrica, reflexo planar dos personagens, chuva, fogo, faísca, raio, céu de tempestade, brilho e cor"""
import numpy as np,cv2,math,numba as nb,os
B='/caminho/do/projeto/nv/';W,H=1080,1920
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1.,max(0.,(x-a)/(b-a))))
_ry,_rx=np.mgrid[0:H,0:W].astype(np.float32)
def _nz(n=256,s=2,o=5):
    """ruído que emenda nas bordas"""
    r=np.random.default_rng(s);k=np.hypot(np.fft.fftfreq(n)[:,None],np.fft.fftfreq(n)[None])*n;F=np.fft.fft2(r.normal(0,1,(n,n)))/np.maximum(k,3.)**1.75;F[0,0]=0;a=np.fft.ifft2(F).real;q=np.argsort(np.argsort(a.ravel())).reshape(n,n)/(n*n-1.);return (.5*q+.5*(a-a.min())/(a.max()-a.min())).astype(np.float32)
NZ=_nz()
def eixos(cm):
    """matriz da câmera em metros, y para cima: linhas = direita, cima, frente"""
    R=np.array(cm.R,float);return np.array([[R[0,0],-R[0,1],R[0,2]],[-R[1,0],R[1,1],-R[1,2]],[R[2,0],-R[2,1],R[2,2]]]),np.array([cm.o[0]/1000,-cm.o[1]/1000,cm.o[2]/1000])
def pj(cm,P):
    """pontos (n,3) em metros -> x,y na tela e profundidade em m"""
    R,o=eixos(cm);v=(np.asarray(P,float)-o)@R.T;z=v[:,2];q=np.maximum(z,.05);return 540+cm.f*v[:,0]/q,960-cm.f*v[:,1]/q,z
# ---------------- luz volumétrica (marcha de raio em 1/6)
@nb.njit(fastmath=True,cache=True)
def _vol(Zq,R,o,f,L,T,nz,out,neb,sem):
    h,w=Zq.shape;n=nz.shape[0]
    for j in range(h):
        for i in range(w):
            x=((i+.5)*1080/w-540)/f;y=-((j+.5)*1920/h-960)/f;dx=R[0,0]*x+R[1,0]*y+R[2,0];dy=R[0,1]*x+R[1,1]*y+R[2,1];dz=R[0,2]*x+R[1,2]*y+R[2,2];zm=min(Zq[j,i],38.);N=30;ju=((i*7+j*13+sem*5)%16)/16.;a=0.;b=0.;c=0.
            for k in range(N):
                u=(k+ju)/N;t=zm*u**1.4;dt=zm*1.4*max(u,.02)**.4/N;px=o[0]+dx*t;py=o[1]+dy*t;pz=o[2]+dz*t
                q=nz[int((px*13+pz*5+T*9)%n),int((py*15-T*5+pz*9)%n)];q=.35+1.3*q*q*1.6
                for l in range(L.shape[0]):
                    vx=px-L[l,0];vy=py-L[l,1];vz=pz-L[l,2];d2=vx*vx+vy*vy+vz*vz+.05;d=math.sqrt(d2)
                    if L[l,9]>0:
                        ca=(vx*L[l,3]+vy*L[l,4]+vz*L[l,5])/d;e=(ca-L[l,9])/(1-L[l,9]);
                        if e<=0: continue
                        g=min(1.,e*1.8)**1.5/(1.+.10*d2)
                    else: g=.42/(d2+.30)
                    g*=q*dt*neb/(1+.012*t*t);a+=g*L[l,6];b+=g*L[l,7];c+=g*L[l,8]
            out[j,i,0]=c;out[j,i,1]=b;out[j,i,2]=a
def volume(O,Z,cm,luzes,T,neb=.05,k=0):
    """luzes=[(pos,dir ou None,cor,abertura em graus)]"""
    if not luzes: return O
    L=np.array([[*p,*(np.array(d,float)/np.linalg.norm(d) if d is not None else (0,0,0)),*c,(math.cos(math.radians(a)) if d is not None else -1.)] for p,d,c,a in luzes],np.float64);R,o=eixos(cm);w,h=180,320;Zq=np.minimum(cv2.resize(np.minimum(Z,6e4),(w,h),interpolation=cv2.INTER_NEAREST)/1000,60).astype(np.float64);out=np.zeros((h,w,3));_vol(Zq,R,o,float(cm.f),L,float(T),NZ.astype(np.float64),out,neb,int(k)%16);out=cv2.GaussianBlur(out.astype(np.float32),(0,0),1.5);return O+cv2.resize(out,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
# ---------------- reflexo planar no chão (y=0)
def piso(cm,Z,y0=0.,tol=.05):
    """máscara do chão e ângulo de vista"""
    R,o=eixos(cm);X=(_rx[::2,::2]-540)/cm.f;Y=-(_ry[::2,::2]-960)/cm.f;dy=R[0,1]*X+R[1,1]*Y+R[2,1];y=o[1]+dy*Z[::2,::2]/1000;m=((np.abs(y-y0)<tol+.004*Z[::2,::2]/1000)&(Z[::2,::2]<4e4)).astype(np.float32);l=np.sqrt(X*X+Y*Y+1);c=np.clip(-dy/l,.02,1);return m,.10+.90*(1-c)**3.2
def ondula(I,T,f=1.):
    """espelho d'água: treme e estica na vertical"""
    h,w=I.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);d=(np.sin(y*.09+T*5)+np.sin(y*.21-T*7)*.6)*2.4*f+(cv2.resize(NZ,(w,h))-.5)*9*f;I=cv2.remap(I,x+d,y+d*.8,cv2.INTER_LINEAR);return cv2.blur(cv2.GaussianBlur(I,(0,0),1.1),(3,13))
# ---------------- partículas somadas
def bolas(cm,Z,P,r,cor,I,som=None,esc=4,est=None):
    """manchas de luz: P (n,3) m, r raio m, cor (n,3) bgr, I intensidade; est = vetor (n,3) de esticamento"""
    som=np.zeros((H//esc,W//esc,3),np.float32) if som is None else som;x,y,z=pj(cm,P);ok=(z>.15)&(x>-300)&(x<W+300)&(y>-300)&(y<H+300)&(I>.004);h,w=som.shape[:2]
    for i in np.nonzero(ok)[0]:
        X,Y=x[i]/esc,y[i]/esc;s=min(120.,max(.7,cm.f*r[i]/z[i]/esc));xi,yi=int(X),int(Y)
        if Z is not None and 0<=xi*esc<W and 0<=yi*esc<H and Z[yi*esc,xi*esc]<z[i]*1000-r[i]*1000-60: continue
        k=2.6;x0,x1,y0,y1=max(0,int(X-k*s)),min(w,int(X+k*s)+2),max(0,int(Y-k*s)),min(h,int(Y+k*s)+2)
        if x1<=x0 or y1<=y0: continue
        gx=np.exp(-((np.arange(x0,x1)-X)/s)**2);gy=np.exp(-((np.arange(y0,y1)-Y)/s)**2);som[y0:y1,x0:x1]+=(gy[:,None]*gx[None])[...,None]*np.float32(cor[i])*I[i]
    return som
_R=np.random.default_rng(3).random((900,8))
AZ=np.float32([[2.6,2.0,1.35],[2.7,1.05,.16],[1.9,.36,.03],[.8,.06,.10]]);LJ=np.float32([[1.4,2.0,2.4],[.35,1.1,2.5],[.05,.35,1.8],[.05,.05,.5]])
def rampa(u,C_): k=np.clip(u,0,.999)*3;i=k.astype(int);f=(k-i)[:,None];return C_[i]*(1-f)+C_[i+1]*f
def fogo(cm,Z,T,bases,vel=(0,0,0),n=60,alt=.75,r0=.10,C_=AZ,f=1.,som=None,chao=True):
    """língua de fogo nascendo dos pontos bases (m,3), levada pelo vento"""
    m=len(bases);k=n*m;R=np.resize(_R,(k,8));u=(T*(1.5+1.3*R[:,0])+R[:,1])%1;b=np.repeat(np.array(bases,float),n,0);tb=.10+.22*u;P=b+np.stack([(R[:,2]-.5)*.20+np.sin(T*9+R[:,3]*6.3+u*5)*tb*.5,u*alt*(.45+.8*R[:,4]),(R[:,5]-.5)*.22+np.cos(T*8+R[:,6]*6.3+u*4)*tb*.4],1)+np.array(vel,float)[None]*(u**1.25)[:,None];I=(1-u)**1.3*np.minimum(1,u*9)*.150*f;r=r0*.80*(1.15-.80*u)*(.6+.8*R[:,7]);c=rampa(u*1.15,C_);som=bolas(cm,Z,P,r,c,I,som)
    if chao: Q=P*np.array([1,-1,1]);som=bolas(cm,None,Q[::2],r[::2]*1.6,c[::2],I[::2]*.42,som)
    h,w=som.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);g=lambda a,b,k:cv2.remap(NZ,((x*k+a)%256),((y*k*.55+b)%256),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP);z=cm.f/1000.;q=g(T*20,T*330,1.7);d=(q-.5)*16;som=cv2.remap(som,x+d,y+d*.5,cv2.INTER_LINEAR);return som*(.25+1.7*g(40,T*420,2.6)[...,None]**1.4)
def faiscas(cm,Z,T,T0,p,d,n=120,vel=5.,dur=.9,C_=LJ,O=None,s=0,abre=1.):
    """faíscas com gravidade, em risco"""
    if T<T0 or T>T0+dur: return O
    r=np.random.default_rng(s+7);v=(r.normal(0,1,(n,3))*.55*abre+np.array(d,float))*vel*(.35+r.random((n,1)));t=T-T0;L=dur*(.4+.6*r.random(n));f=lambda q:(lambda P:np.stack([P[:,0],np.where(P[:,1]<.02,np.abs(P[:,1])*.3+.02,P[:,1]),P[:,2]],1))(np.array(p,float)+v*q+np.array([0,-4.9,0])*q*q);a=pj(cm,f(t));b=pj(cm,f(max(0,t-.030)));G=np.zeros((H//2,W//2,3),np.float32)
    for i in range(n):
        if t>L[i] or a[2][i]<.7 or b[2][i]<.7 or max(abs(a[0][i]),abs(a[1][i]),abs(b[0][i]),abs(b[1][i]))>4000: continue
        c=rampa(np.array([t/L[i]*.9]),C_)[0]*3.2;cv2.line(G,(int(b[0][i]*8),int(b[1][i]*8)),(int(a[0][i]*8),int(a[1][i]*8)),[float(q) for q in c],min(3,max(1,int(cm.f*.0026/a[2][i]))),cv2.LINE_AA,4)
    return O+cv2.resize(G+cv2.GaussianBlur(G,(0,0),4)*1.0,(W,H))
_C=np.random.default_rng(12).random((1500,4))
def chuva(O,Z,cm,T,cor=(.95,.80,.75),f=1.,vista=(0,0,0),n=1100,alt=9.,chao=True):
    """gotas em volta da câmera, com profundidade; vista = velocidade da câmera (m/s) para o risco"""
    R,o=eixos(cm);V=np.array([.7,-11.,.4]);bx=np.array([9.,alt,14.]);c=o+R[2]*6.;P=_C[:n,:3]*bx+V*T*(.9+.2*_C[:n,3:4]);P=(P-c+bx/2)%bx+c-bx/2;D=(V-np.array(vista,float))*.017;a=pj(cm,P);b=pj(cm,P-D);G=np.zeros((H//2,W//2,3),np.float32)
    for i in range(n):
        z=a[2][i]
        if z<.45 or b[2][i]<.3: continue
        x0,y0,x1,y1=a[0][i],a[1][i],b[0][i],b[1][i]
        if not(-60<x0<W+60 and -200<y0<H+200) or abs(x1)>5000 or abs(y1)>5000: continue
        if Z[int(min(H-1,max(0,y0))),int(min(W-1,max(0,x0)))]<z*1000: continue
        k=.42*f*(.35+.8*_C[i,3])*min(1.,3.2/z);L=O[int(min(H-1,max(0,y0)))//8*8,int(min(W-1,max(0,x0)))//8*8];cv2.line(G,(int(x0*8),int(y0*8)),(int(x1*8),int(y1*8)),[float(k*(q*.35+min(1.4,l)*.9)) for q,l in zip(cor,L)],1 if z>1.3 else 2,cv2.LINE_AA,4)
    if chao:   # respingos no asfalto
        for i in range(260):
            u=(T*(3.2+_C[i,3])+_C[i,0])%1;g=int(T*(3.2+_C[i,3])+_C[i,0]);h=np.random.default_rng(i*131+g).random(2);p=np.array([[c[0]+(h[0]-.5)*8,.02,c[2]+(h[1]-.35)*13]]);x,y,z=pj(cm,p)
            if z[0]<.7 or not(0<x[0]<W and 0<y[0]<H) or Z[int(y[0]),int(x[0])]<z[0]*1000-150 or abs(p[0,0])>3.2: continue
            r=cm.f*(.02+.09*u)/z[0]/2;q=max(.12,abs((pj(cm,p+[[0,0,.1]])[1]-y)[0])/(cm.f*.1/z[0]));L=O[int(y[0]),int(x[0])];cv2.ellipse(G,(int(x[0]*4),int(y[0]*4)),(int(r*8),int(r*8*q)),0,0,360,[float((1-u)*.55*f*(.25+min(1.2,l))) for l in L],1,cv2.LINE_AA,3)
            if u<.5: e=cm.f*.10*u*(1-u*1.6)/z[0]/2+1;cv2.line(G,(int(x[0]*4),int(y[0]*4)),(int(x[0]*4),int((y[0]/2-e)*8)),[.6*f*(1-u)]*3,1,cv2.LINE_AA,3)
    return O+cv2.resize(cv2.GaussianBlur(G,(0,0),.5),(W,H))
_nu=None
def ceu(O,Z,cm,T,clar=0.,cor=(.050,.034,.034)):
    """nuvem de tempestade iluminada por baixo pela cidade e por dentro pelo raio"""
    global _nu
    m=(Z>9e5).astype(np.float32)
    if m.max()<1: return O
    if _nu is None: _nu=_nz(1024,8,8)
    R,_=eixos(cm);X=(_rx[::4,::4]-540)/cm.f;Y=-(_ry[::4,::4]-960)/cm.f;d=np.stack([R[0,k]*X+R[1,k]*Y+R[2,k] for k in range(3)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True);q=1/np.maximum(d[...,1]+.12,.05);u,v=d[...,0]*q*130+T*9,d[...,2]*q*130;g=lambda a,b,s:cv2.remap(_nu,((a*s)%1023).astype(np.float32),((b*s)%1023).astype(np.float32),cv2.INTER_LINEAR);n=g(u,v,1.)*.65+g(u+300,v+90+T*5,2.7)*.35;n=np.clip((n-.28)/.5,0,1);C_=(n[...,None]**1.6)*(np.float32(cor)*1.9+clar*np.float32([.80,.58,.52])*(n[...,None]**1.5))+np.float32([.028,.012,.018])+np.exp(-np.maximum(d[...,1:2],0)*5)*np.float32([.11,.040,.075]);C_=cv2.resize(C_,(W,H));return O*(1-m[...,None])+(C_+O*.0)*m[...,None]
def relampago(O,cm,Z,T,T0,a,b,s=1,dur=.42,f=1.):
    """raio ramificado entre dois pontos do mundo"""
    u=T-T0
    if u<0 or u>dur: return O
    k=(1. if u<.05 else .25 if u<.09 else 1.1 if u<.15 else max(0,1-(u-.15)/(dur-.15))**2)*f;r=np.random.default_rng(s+int(u/.07));G=np.zeros((H//2,W//2,3),np.float32);a,b=np.array(a,float),np.array(b,float)
    def ramo(a,b,e,n):
        P=[a,b]
        for j in range(6): L=np.linalg.norm(b-a)*.16*.55**j;P=[q for p0,p1 in zip(P,P[1:]) for q in(p0,(p0+p1)/2+r.normal(0,1,3)*L)]+[P[-1]]
        x,y,z=pj(cm,np.array(P))
        for i in range(len(P)-1):
            if z[i]>.5 and z[i+1]>.5 and max(abs(x[i]),abs(y[i]),abs(x[i+1]),abs(y[i+1]))<6000: cv2.line(G,(int(x[i]*8),int(y[i]*8)),(int(x[i+1]*8),int(y[i+1]*8)),[6.*k*e,5.*k*e,4.6*k*e],max(1,int(3*e)),cv2.LINE_AA,4)
        if n: [ramo(P[j],P[j]+((b-a)*r.uniform(.15,.4)+r.normal(0,1,3)*np.linalg.norm(b-a)*.16),e*.5,n-1) for j in r.integers(8,len(P)-8,4)]
    ramo(a,b,1.,2);return O+cv2.resize(G+cv2.GaussianBlur(G,(0,0),5)*1.4+cv2.GaussianBlur(G,(0,0),28)*1.5,(W,H))*np.float32([1.15,.85,.9])
def gota(O,x,y,r,T,a=1.):
    """gota de chuva gigante: lente que vira a cena de ponta-cabeça"""
    if a<=0 or r<4: return O
    w=1+.05*math.sin(T*23);h=1.10+.06*math.sin(T*23+1.6);x0,x1,y0,y1=int(max(0,x-r*1.3)),int(min(W,x+r*1.3)),int(max(0,y-r*1.6)),int(min(H,y+r*1.5))
    if x1<=x0 or y1<=y0: return O
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);u=(xx-x)/(r*w);v=(yy-y)/(r*h);v=np.where(v<0,v*.72,v);u=u/np.clip(1+np.minimum(v,0)*.92,.10,1);q=u*u+v*v;m=np.clip((1-q)*r/2.5,0,1)*a;n=np.sqrt(np.clip(1-q,0,1));k=1.9*(1-.55*n);S=cv2.GaussianBlur(np.minimum(O,5),(0,0),2.5);I=cv2.remap(S,x-u*r*k*2.1,y-v*r*k*2.6,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);bo=np.clip(1-n,0,1)**2.2;I=I*(1.15-.75*bo[...,None])+bo[...,None]*np.float32([.75,.42,.40])*.55;sp=np.exp(-(((u+.38)/.16)**2+((v+.42)/.11)**2))*3.2+np.exp(-(((u-.42)/.10)**2+((v-.45)/.16)**2))*1.2;I=I+sp[...,None]*np.float32([1.,.96,.92]);O=O.copy();O[y0:y1,x0:x1]=O[y0:y1,x0:x1]*(1-m[...,None])+I*m[...,None];return O
def brilho(O):
    """bloom em quatro larguras, risco anamórfico azul e halo quente do filme"""
    l=np.minimum(cv2.resize(O,(W//4,H//4),interpolation=cv2.INTER_AREA),16);b=np.maximum(l-.72,0);b=b*b/(b+.5);g=.16*cv2.GaussianBlur(b,(0,0),2.5)+.12*cv2.GaussianBlur(b,(0,0),9)+.085*cv2.GaussianBlur(b,(0,0),26)+.055*cv2.GaussianBlur(b,(0,0),62);s=np.maximum(l-2.2,0);an=cv2.blur(cv2.blur(s,(151,1)),(91,2))*np.float32([1.5,.75,.42])*.16;ha=cv2.GaussianBlur(np.maximum(l.max(2)-1.6,0),(0,0),5)[...,None]*np.float32([.01,.03,.10])*.35;return O+cv2.resize(g+an+ha,(W,H))
_vg=(1-.50*np.clip(((_rx/W-.5)/.78)**2+((_ry/H-.47)/.82)**2-.18,0,1.1))[...,None].astype(np.float32);_sg=[np.random.default_rng(i).normal(0,1,(H//2,W//2,1)).astype(np.float32) for i in range(4)];_sg=[cv2.resize(cv2.GaussianBlur(q,(0,0),.6),(W,H))[...,None]*1.6 for q in _sg]
def cor(O,ex,k,flash=0.,fade=0.,cromo=0.,quente=0.,sat=1.16):
    """curva de filme: sombra azul-petróleo, pele e luz quentes, preto fundo e realce macio"""
    x=O*ex;x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=np.power(np.clip(x,0,1),1/2.2).astype(np.float32);z=cv2.resize(cv2.GaussianBlur(cv2.resize(x,(W//8,H//8),interpolation=cv2.INTER_AREA),(0,0),9),(W,H));x=np.clip(x+.20*(x-z),0,1);m=(x@np.float32([.10,.60,.30]))[...,None];x=m+(x-m)*sat;so=(1-m)**2.2;lu=m**1.6;x=x+so*np.float32([.020,.004,-.010])*.9*(1-quente)+lu*np.float32([-.050,.004,.030]);x=np.clip(x*_vg,0,1);x=x*.50+.50*x*x*(3-2*x);x=np.maximum(x-.010,0)*1.012
    if cromo>.02: n=int(18*cromo)+1;x=np.dstack([np.roll(x[...,0],-n,1),x[...,1],np.roll(x[...,2],n,1)])
    x=x+_sg[k%4]*.011*(1.1-m);x=(x*(1-flash)+flash)*(1-fade);return np.clip(x*255,0,255).astype(np.uint8)
