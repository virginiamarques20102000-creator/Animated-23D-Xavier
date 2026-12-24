"""lado.py — personagem de lado/três quartos animado à mão: esqueleto, pernas e braços desenhados inteiros a nanquim, pé preso no chão"""
import cv2,numpy as np,math
B='/tmp/claude-0/s/651813703852/scratchpad/p6/a/';S=2;T=(26,20,24)
def bez(p0,p1,p2,n=14): t=np.linspace(0,1,n)[:,None];return (1-t)**2*np.array(p0,float)+2*t*(1-t)*np.array(p1,float)+t*t*np.array(p2,float)
def spl(P,n=8,fecha=False):
    P=np.array(P,float);Q=np.vstack([P[-1],P,P[0],P[1]]) if fecha else np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not fecha: o.append(P[-1])
    return np.array(o)
class Tela:
    """folha RGBA em que tudo é desenhado (coordenadas do desenho, S px por unidade)"""
    def __init__(s,w,h,ox,oy): s.c=np.zeros((h*S,w*S,3),np.uint8);s.a=np.zeros((h*S,w*S),np.uint8);s.o=np.array([ox,oy],float)
    def q(s,P): return np.round((np.asarray(P,float)+s.o)*S*16).astype(np.int32)
    def poli(s,P,cor,al=True):
        q=[s.q(P)];cv2.fillPoly(s.c,q,tuple(int(v) for v in cor),cv2.LINE_AA,4)
        if al: cv2.fillPoly(s.a,q,255,cv2.LINE_AA,4)
    def lin(s,P,e=6,cor=T,al=True,fino=False):
        """traço de nanquim: grosso no meio, afinando na ponta quando fino"""
        P=np.asarray(P,float)
        if not fino:
            q=[s.q(P)];g=max(1,round(e*S));cv2.polylines(s.c,q,False,cor,g,cv2.LINE_AA,4)
            if al: cv2.polylines(s.a,q,False,255,g,cv2.LINE_AA,4)
            return
        d=np.gradient(P,axis=0);d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None];n=np.stack([-d[:,1],d[:,0]],1);k=np.sin(np.linspace(0,np.pi,len(P)))[:,None]*e/2;s.poli(np.vstack([P+n*k,(P-n*k)[::-1]]),cor,al)
    def cola(s,im,al,M):
        """peça do desenho original com matriz M (px da peça -> coordenadas do desenho)"""
        M=np.vstack([M,[0,0,1]]);M=np.array([[S,0,s.o[0]*S],[0,S,s.o[1]*S],[0,0,1.]])@M;h,w=s.a.shape;c=np.array([[0,0,1],[im.shape[1],0,1],[0,im.shape[0],1],[im.shape[1],im.shape[0],1.]]).T;q=(M@c)[:2];x0,y0=np.maximum(np.floor(q.min(1)).astype(int),0);x1,y1=np.minimum(np.ceil(q.max(1)).astype(int),[w,h])
        if x1<=x0 or y1<=y0: return
        M[0,2]-=x0;M[1,2]-=y0;p=cv2.warpAffine(im,M[:2],(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);a=cv2.warpAffine(al,M[:2],(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);k=a[...,None];r=s.c[y0:y1,x0:x1];r[:]=(p*k+r*(1-k)).astype(np.uint8);r=s.a[y0:y1,x0:x1];r[:]=np.maximum(r,a*255).astype(np.uint8)
def gira(px,py,ang,x,y,e=1.,dentro=1.): c,s=math.cos(ang)*e*dentro,math.sin(ang)*e*dentro;return np.array([[c,-s,x-c*px+s*py],[s,c,y-s*px-c*py]])
def ik(a,b,l1,l2,lado):
    a,b=np.array(a,float),np.array(b,float);d=b-a;L=np.linalg.norm(d);L2=min(max(L,abs(l1-l2)+1),(l1+l2)*.9985);u=d/max(L,1e-6);k=(l1*l1-l2*l2+L2*L2)/(2*L2);h=math.sqrt(max(l1*l1-k*k,0));n=np.array([u[1],-u[0]])*lado;return a+u*k+n*h,a+u*L2
def limpa(Q,p,w):
    """tira o laço que sobra no lado de dentro da dobra e redistribui os pontos"""
    N=len(Q);d=np.sqrt(((Q[:,None]-p[None])**2).sum(2))-w[None]*.94;k=d.min(1)>0;k[[0,-1]]=1;Q=Q[k];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))];u=np.linspace(0,L[-1],N);return np.stack([np.interp(u,L,Q[:,0]),np.interp(u,L,Q[:,1])],1)
def tubo(a,b,c,wa,wb,wc,cor,t,sombra,dobra=1,traz=1,ponta=True,vinco=True,e=6):
    """perna/braço de pano desenhado inteiro: a->b->c com larguras; dobra na junta sem quina"""
    a,b,c=[np.array(v,float) for v in(a,b,c)];p=np.vstack([a+(b-a)*np.linspace(0,.80,9)[:,None],bez(a+(b-a)*.86,b,b+(c-b)*.14,7),b+(c-b)*np.linspace(.20,1,9)[:,None]]);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];L/=L[-1];f=np.linalg.norm(b-a)/(np.linalg.norm(b-a)+np.linalg.norm(c-b))
    w=np.interp(L,[0,f*.55,f,f+(1-f)*.45,1],[wa,(wa*.55+wb*.45),wb,(wb*.5+wc*.5)*1.02,wc])/2;d=np.gradient(p,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n=np.stack([d[:,1],-d[:,0]],1);dp=spl(p,4);dw=np.interp(np.linspace(0,1,len(dp)),np.linspace(0,1,len(w)),w);F=limpa(spl(p+n*w[:,None],3),dp,dw);A=limpa(spl(p-n*w[:,None],3),dp,dw);v1=(b-a)/np.linalg.norm(b-a);v2=(c-b)/np.linalg.norm(c-b);fle=abs(v1[0]*v2[1]-v1[1]*v2[0])
    P=np.vstack([F,A[::-1]]);t.poli(P,cor);tr,fr=(A,F) if traz>0 else (F,A);k=np.interp(np.linspace(0,1,len(tr)),[0,.16,.4,.55,1],[.0,.22,.30,.40,.30])[:,None];t.poli(np.vstack([tr,(tr+(fr-tr)*k)[::-1]]),sombra,False)
    t.lin(F,e);t.lin(A,e)
    if ponta: t.lin([F[-1],A[-1]],e)
    if vinco:
        i=int(len(tr)*f);am=.22+.5*min(1,fle*1.3)
        for j0,j1,g in((-5,-1,5.5),(2,1,7),(8,4,5)):
            A0=tr[min(max(i+j0,0),len(tr)-1)];k1=min(max(i+j1,0),len(tr)-1);B0=tr[k1]*(1-am)+fr[k1]*am;t.lin(bez(A0,(A0+B0)/2+(p[len(p)//2]-b)*.0+np.array([0,(-4 if j0<0 else 5)]),B0),g*(.35+.65*min(1,fle*1.4)),al=False,fino=True)
        m=len(tr);z=lambda u,r:tr[int((m-1)*r)]*(1-u)+fr[int((m-1)*r)]*u
        t.lin(np.array([z(.62,r) for r in np.linspace(.60,.93,9)]),3.2,al=False,fino=True);t.lin(np.array([z(.55,r) for r in np.linspace(.12,.36,9)]),3.2,al=False,fino=True)
    return F,A
def masc(im,P,b=1.2):
    m=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(m,[np.round(np.array(P)*16).astype(np.int32)],255,cv2.LINE_AA,4);return cv2.GaussianBlur(m,(0,0),b).astype(np.float32)/255
def sem_fundo(im,f,t0=14,t1=34): d=np.abs(im.astype(np.float32)-np.array(f,np.float32)).max(2);return np.clip((d-t0)/(t1-t0),0,1)
