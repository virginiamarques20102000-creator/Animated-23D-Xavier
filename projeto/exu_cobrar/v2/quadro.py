"""quadro.py — luz de cinema em cima do desenho a nanquim (mesma receita do rei): degradê, contraluz, raios, brasas"""
import sys,os;B_='/tmp/claude-0/s/651813703852/scratchpad';sys.path[:0]=[B_+'/p5',B_+'/k3'];sys.path.append(B_+'/ia/rei')
from motor import *
from recorte import recorta
A6=B_+'/p6/a/'
def arte(p,w=1536):
    a=cv2.imread(p);return cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_CUBIC).astype(np.float32)
def carrega(n,sem,tol=16,**k):
    im=cv2.imread(A6+n+'.png');al=recorta(im,sem,tol,**k);x=A6+'x_'+n+'.png';h=cv2.imread(x) if os.path.exists(x) else cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC);al=np.clip((cv2.GaussianBlur(cv2.resize(al,(h.shape[1],h.shape[0]),interpolation=cv2.INTER_CUBIC),(0,0),1.6)-.5)*2.2+.4,0,1);return h.astype(np.float32),al
def halo(o,x,y,r,k,cor=(60,130,255)): d=((GX-x)**2+(GY-y)**2)/(r*r);return o+((np.exp(-d*6)*.9+.35/(1+d*9))*k)[...,None]*np.array(cor,np.float32)
def cola(o,i,a,x,y,e,rot=0,cx=.5,cy=.5,quente=(W*.1,H*1.05,1300,(70,150,255),.75),frio=(.62,.50,.50),rim=((70,90,255),.95,(-26,-14)),som=.55,lado=1,foco=0):
    """x,y: onde o ponto (cx,cy) do desenho cai na tela"""
    h,w=i.shape[:2];c,s=math.cos(rot)*e,math.sin(rot)*e;M=np.float32([[c,-s,x-c*cx*w+s*cy*h],[s,c,y-s*cx*w-c*cy*h]]);f=cv2.INTER_AREA if e<.6 else cv2.INTER_LINEAR;p=cv2.warpAffine(i*a[...,None],M,(W,H),flags=f);m=np.clip(cv2.warpAffine(a,M,(W,H),flags=f),0,1);p=p/np.maximum(m,1e-3)[...,None]
    t=p.mean(2,keepdims=True)/255;g=np.array(frio,np.float32)*p;qx,qy,qr,qc,qk=quente;d=np.exp(-(((GX-qx)**2+(GY-qy)**2)/qr**2))[...,None]*qk;g=g+p*d*np.array(qc,np.float32)/190+d*np.array(qc,np.float32)*.16*np.clip(t*2,0,1)
    b=cv2.GaussianBlur(m,(0,0),46);fo=np.clip((b-.5)*2,0,1)[...,None];g=g*(som+(1-som)*fo)       # volume: escurece perto da beirada
    rc,rk,(rx,ry)=rim;r=np.clip(m-cv2.warpAffine(m,np.float32([[1,0,rx],[0,1,ry]]),(W,H),borderMode=cv2.BORDER_REPLICATE),0,1);r1=cv2.GaussianBlur(r,(0,0),3)*m;r2=cv2.GaussianBlur(r,(0,0),34)*m;g=g+((r1*.9+r2*1.0)*rk)[...,None]*np.array(rc,np.float32)*(.30+t)
    m=m[...,None]
    if foco: q=borra(g*m,foco);m=borra(m[...,0],foco)[...,None];return o*(1-m)+q
    return o*(1-m)+g*m
def raio(o,t,cor=(120,120,255),k=.5,org=(.6,-.1),ang=1.7): return raios(o,t,cor,k,org,ang)
