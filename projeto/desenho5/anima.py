import cv2,numpy as np,json,sys,subprocess,math
cv2.setNumThreads(1);FPS=24;D=5.4;INI=.75;N=int(D*FPS);W,H=1080,1920
T=60;z=cv2.imread('z1.png');top=z[:4].mean(0);cor=(top[:,2]>190)&(top[:,0]<110)&(np.arange(1200)>350)&(np.arange(1200)<800);xs=np.where(cor)[0];z=cv2.copyMakeBorder(z,T,0,0,0,cv2.BORDER_CONSTANT,value=tuple(float(v) for v in z[4,4]))
cx_=np.linspace(500,672,60);cy_=T+4-13*np.cos((cx_-586)/86*np.pi/2)**.8;cu=np.stack([cx_,cy_],1).astype(np.int32)
cv2.fillPoly(z,[np.concatenate([cu,[[650,T+5],[525,T+5]]])],(185,205,235));cv2.polylines(z,[cu],False,(20,18,20),14,cv2.LINE_AA)
Z0=z.copy();z=z.astype(np.float32);OX,OY=120,230+T;zh,zw=z.shape[:2];Y,X=np.mgrid[:zh,:zw].astype(np.float32)
B={n:cv2.imread(f).astype(np.float32) for n,f in dict(x='t4_2.png',e='boca_e.png',a='boca_a.png',o='boca_o.png',m='boca_m.png').items()}
# recorte do personagem
g=Z0;ff=np.zeros((zh+2,zw+2),np.uint8)
for s in((3,3),(zw-4,3),(3,500),(zw-4,500)): cv2.floodFill(g,ff,s,0,(20,20,20),(20,20,20),4|cv2.FLOODFILL_FIXED_RANGE|cv2.FLOODFILL_MASK_ONLY|(255<<8))
fg=(ff[1:-1,1:-1]==0).astype(np.uint8);n,l,st,_=cv2.connectedComponentsWithStats(fg);fg=(l==1+st[1:,4].argmax()).astype(np.uint8);fg=cv2.erode(cv2.morphologyEx(fg,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)),np.ones((9,9),np.uint8));A=cv2.GaussianBlur(fg.astype(np.float32),(0,0),1.1)
# peito e mãos no mesmo tom rosado do rosto; borda branca vira luz do céu
h=cv2.cvtColor(z.astype(np.uint8),cv2.COLOR_BGR2HSV).astype(int);sk=(h[...,2]>105)&(h[...,1]>40)&(h[...,1]<138)&(h[...,0]<18)&(Y>1100)&(((X>360)&(X<830)&(Y<1580))|(Y>2010));sk=cv2.GaussianBlur(sk.astype(np.float32),(0,0),1.5)[...,None];z=z*(1-sk)+np.clip(np.array([128,130,232])*z.max(2,keepdims=True)/218.,0,255)*sk
br=((h[...,1]<60)&(h[...,2]>185)&(Y<1360)&(cv2.erode(fg,np.ones((61,61),np.uint8))==0)).astype(np.float32);br=cv2.GaussianBlur(br,(0,0),1)[...,None];z=z*(1-br)+np.array([190,150,255])*br
FY,FX=np.mgrid[:1024,:960].astype(np.float32);d=np.hypot((FX-460)/300,(FY-500)/470);FM=np.clip((1-d)/.10,0,1)[...,None]
def olhos(f,fr,dx):
    """fr = pálpebra (0 aberta, 1 fechada); dx = direção do olhar"""
    for P,cx,cy in((np.array([(290,352),(318,332),(350,334),(388,366),(352,382),(312,376)]),337,356),(np.array([(516,366),(548,334),(580,330),(612,348),(592,378),(546,384)]),566,356)):
        m=np.zeros(f.shape[:2],np.uint8);cv2.fillPoly(m,[P],255);ms=cv2.GaussianBlur(m,(0,0),1.2)[...,None]/255.
        if abs(dx)>.3:
            w=np.exp(-(((FX-cx)/34)**4+((FY-cy)/30)**4));q=cv2.remap(f,FX-dx*w,FY,cv2.INTER_LINEAR);f=f*(1-ms)+q*ms
        if fr>.02:
            y0,y1=P[:,1].min()-2,P[:,1].max()+1;x0,x1=P[:,0].min(),P[:,0].max();e=y0+(y1-y0)*min(fr,.80);c=e+5*(1-((FX-cx)/((x1-x0)/2))**2)*(.3+fr)
            t=np.clip(c-FY,0,1)[...,None]*ms;f=f*(1-t)+np.array([98,102,196])*t;ln=np.clip(3.2-abs(FY-c),0,1)[...,None]*ms;f=f*(1-ln)+np.array([16,12,18])*ln
    return f
bgi=cv2.imread('t2_3.png');bgi=cv2.resize(bgi,(1320,2310),interpolation=cv2.INTER_CUBIC);bg=cv2.GaussianBlur(bgi,(0,0),11).astype(np.float32);bg=np.clip(bg*1.05+4,0,255)
SIL=dict(Faz='a',quarenta='aea',e='e',um='o',dias='ea',que='e',eu='eo',**{'não':'ao'},olho='oo',pro='o',**{'céu':'aeo'})
K=[]
for w,a,b in json.load(open('w.json')):
    s=SIL.get(w.strip('.,…').lower(),SIL.get(w.strip('.,…'),'aeaeo' if any(c.isdigit() for c in w) else 'e'));u=(b-a)/len(s);K+=[(INI+a+i*u,INI+a+(i+1)*u,v) for i,v in enumerate(s)]
au=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','f1.mp3','-f','f32le','-ac','1','-ar','24000','-'],capture_output=True).stdout,np.float32);en=np.array([np.sqrt((au[max(0,i*1000-500):i*1000+900]**2).mean()) if i*1000<len(au) else 0 for i in range(N)]);en/=np.percentile(en[en>0],92)
def boca(i):
    t=i/FPS;e=en[max(0,min(N-1,int(round((t-INI)*FPS))))] if t>=INI else 0;v=next((v for a,b,v in K if a<=t<b),None)
    if v is None or e<.16: return 'x'
    if e<.38: return 'e'
    return {'a':'a' if e>.72 else 'm','o':'o','e':'m' if e>.85 else 'e'}[v]
Bo=[boca(i) for i in range(N)]
for i in range(1,N-1):  # nada de tremido: cada boca dura pelo menos 2 quadros
    if Bo[i]!=Bo[i-1] and Bo[i]!=Bo[i+1]: Bo[i]=Bo[i-1]
S=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))));bump=lambda c,w,t:math.exp(-((t-c)/w)**2)
R=np.random.RandomState(4);PO=[(R.rand()*W,R.rand()*H,R.uniform(3,11),R.uniform(-26,-8),R.uniform(10,40),R.rand()*6) for _ in range(42)];GY,GX=np.mgrid[:H,:W].astype(np.float32)
def quadro(i):
    t=i/FPS;f=B['x'] if Bo[i]=='x' else B[Bo[i]];f=f.copy()
    sob=14*bump(1.75,.35,t)+9*bump(3.2,.3,t)-6*S(4.35,4.8,t)   # sobrancelhas
    w=np.exp(-(((FX-450)/250)**4+((FY-265)/85)**4));f=cv2.remap(f,FX,FY+sob*w,cv2.INTER_LINEAR)
    pis=max(bump(.42,.06,t),bump(2.52,.055,t),bump(4.28,.06,t));f=olhos(f,max(.22+.10*S(0,3,t)-.12*S(4.4,4.7,t),min(1,pis*1.15)),-9*S(2.6,2.9,t)*(1-S(3.7,3.9,t))+11*S(4.42,4.62,t))
    c=z.copy();r=c[OY:OY+1024,OX:OX+960];c[OY:OY+1024,OX:OX+960]=r*(1-FM)+f*FM
    # cabeça gira no pescoço, ombros respiram
    ang=math.radians(2.6*math.sin(t*1.25-.5)+2.4*bump(1.8,.35,t)-3.0*bump(3.05,.4,t)+2.2*S(4.4,4.9,t));dy=7*math.sin(t*2.3)+13*bump(1.2,.2,t)+15*bump(2.05,.2,t)+18*bump(3.75,.25,t)+16*S(4.45,5.0,t);dx=8*math.sin(t*.9)
    wy=1-np.clip((Y-1070)/420,0,1);wy=wy*wy*(3-2*wy);px,py=580,1390;ca,sa=math.cos(ang),math.sin(ang);xr=(X-px-dx)*ca+(Y-py-dy)*sa+px;yr=-(X-px-dx)*sa+(Y-py-dy)*ca+py;mx=X*(1-wy)+xr*wy;my=Y*(1-wy)+yr*wy;my=my+7*math.sin(t*2.1)*np.clip((zh-Y)/900,0,1)*(1-wy)
    # câmera chega perto devagar, com leve balanço de mão
    k=S(-1.2,D+.6,t);e=1.0+.17*k;cxm=585+9*math.sin(t*1.1)+20*k;cym=1050-85*k+5*math.sin(t*1.7);wv=W/(.92*e);x0=cxm-wv/2;M=np.array([[W/wv,0,-x0*W/wv],[0,W/wv,H*.5-cym*W/wv]],np.float32)
    iM=cv2.invertAffineTransform(M);ux=GX*iM[0,0]+iM[0,2];uy=GY*iM[1,1]+iM[1,2];sx=cv2.remap(mx,ux,uy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);sy=cv2.remap(my,ux,uy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    p=cv2.remap(c,sx,sy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);a=cv2.remap(A,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,None]
    s=1.0+.06*k;b=cv2.warpAffine(bg,np.array([[s,0,-150-26*k-10*math.sin(t*1.1)],[0,s,-250-30*k]],np.float32),(W,H),borderMode=cv2.BORDER_REPLICATE)
    b+=np.array([10,20,34])*(.5+.5*np.sin((GX*.8+GY*.42)/150+t*.35))[...,None]**3*np.clip(1-GY/1500,0,1)[...,None]*2.2
    # luz: sol rosa por trás (borda) e rosto mais claro em cima
    bl=cv2.GaussianBlur(cv2.resize(a[...,0],(W//4,H//4)),(0,0),7);bl=cv2.resize(bl,(W,H));rim=np.clip((1-bl)*2.0,0,1)[...,None]*a*np.clip(1.25-GY/1500,0,1)[...,None];lu=p.mean(2,keepdims=True);p=np.clip((lu+(p-lu)*1.14)*np.array([1.0,.98,1.0])*(1.10-.13*GY[...,None]/H)+rim*np.array([120,70,150])*.62,0,255)
    o=b*(1-a)+p*a
    so=S(4.3,4.75,t)*(1-.55*S(5.0,5.4,t));edge=S(4.3,4.9,t)*2700-300;sh=np.clip((edge-(GX*.35+GY))/240,0,1)*.52*S(4.3,4.4,t);o=o*(1-sh[...,None]*np.array([.72,.95,1.0]))
    for X0,Y0,q,vx,vy,f0 in PO:
        x=(X0+vx*t*2+18*math.sin(t+f0))%W;y=(Y0-vy*t)%H;q2=int(q*2.2);xa,ya=int(x)-q2,int(y)-q2
        if xa<0 or ya<0 or xa+2*q2>=W or ya+2*q2>=H: continue
        yy,xx=np.mgrid[:2*q2,:2*q2];gl=np.exp(-((xx+.0-q2-(x%1))**2+(yy-q2-(y%1))**2)/(q*.62)**2)[...,None];o[ya:ya+2*q2,xa:xa+2*q2]+=gl*np.array([150,170,235])*(.34+.2*math.sin(t*2+f0))
    vi=1-.24*(((GX-W/2)/(W*.72))**2+((GY-H/2)/(H*.72))**2);o=o*vi[...,None]+np.random.RandomState(i).normal(0,1.1,(H,W,1));return np.clip(o,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='info': print(''.join(Bo));sys.exit()
    qs=[int(q) for q in sys.argv[3:]] if sys.argv[2]=='q' else range(int(sys.argv[2]),N,int(sys.argv[3]))
    for i in qs: cv2.imwrite(f'{sys.argv[1]}/{i:04d}.png',quadro(i),[cv2.IMWRITE_PNG_COMPRESSION,1])
