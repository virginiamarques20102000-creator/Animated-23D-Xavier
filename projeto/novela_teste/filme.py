import sys,os,math,random,numpy as np,cv2,torch,subprocess
from face import *
from prep import sr
from scipy.ndimage import gaussian_filter1d as gf
FPS=24;D=10.;N=int(D*FPS);V='voz/B0.mp3';OFF=2.3
W=[('se',0,.24),('essa',.24,.48),('carta',.48,.86),('for',.86,1.1),('verdade',1.1,1.6),('o',2.18,2.4),('meu',2.4,2.54),('filho',2.54,2.88),('nao',2.88,3.08),('morreu',3.08,3.58),('e',4.04,4.28),('alguem',4.28,4.6),('nesta',4.6,4.9),('familia',4.9,5.36),('sempre',5.36,5.82),('soube',5.82,6.38)]
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',V,'-ac','1','-ar','24000','-f','f32le','-'],capture_output=True).stdout,np.float32)
env=np.zeros(N*4)
for i in range(N*4):
    s=int((i/(4*FPS)-OFF)*24000);x=a[max(0,s-300):max(0,s+300)];env[i]=np.sqrt((x**2).mean()) if len(x) else 0
env=np.clip(env/np.percentile(env[env>.005],80),0,1.15)**.6
VI={'a':(62,0,0),'e':(34,9,0),'i':(14,13,0),'o':(36,0,13),'u':(14,0,18),'m':(-8,0,2),'b':(-8,0,2),'p':(-8,0,2),'f':(2,3,0),'v':(2,3,0),'l':(24,3,0),'s':(12,7,0),'d':(14,3,0),'t':(12,3,0),'n':(16,3,0),'r':(16,2,2)}
v=np.zeros((N*4,3))
for w,t0,t1 in W:
    L=[c for c in w if c not in'gh'];wt=[1.5 if c in'aeiou' else .8 for c in L];e=np.cumsum([0]+wt)/sum(wt)
    for j,c in enumerate(L):
        A,B=[int((OFF+t0+(t1-t0)*x)*FPS*4) for x in e[j:j+2]];v[A:B]=VI.get(c,(15,2,0))
sh=v[:,0]<0;v*=np.where(sh,1,np.clip(env*1.05,0,1.1))[:,None];v=gf(v,2.6,axis=0)[1::4]   # ~1 quadro de antecedencia
def ks(t,P):   # curva suave por pontos
    for (a_,x),(b,y) in zip(P,P[1:]):
        if t<=b: u=max(0,min(1,(t-a_)/(b-a_)));u=u*u*(3-2*u);return x+(y-x)*u
    return P[-1][1]
def pisca(t,T): return sum(max(0,1-abs(t-x)/(.09 if t<x else .15)) for x in T)
def rn(t,s,f=.7): return math.sin(t*f*2.1+s)*.6+math.sin(t*f*4.7+s*2.3)*.3+math.sin(t*f*9.1+s*1.7)*.1
CORTES=[0,3.98,6.22,7.6,D]
def ela(t,i):
    b=pisca(t,[1.05,3.2,4.35,8.95 if 0 else 99]);aa,ee,wo=v[i]
    d=ks(t,[(0,1),(3.3,1),(4.55,1),(4.8,0),(7.6,0)])           # 1 = lendo
    scan=(math.sin(t*2.6)*5 if d>.5 else 0)
    ac=ks(t,[(5.1,0),(5.3,1),(5.8,0)])+ks(t,[(7.7,0),(7.95,1),(8.4,0)])
    choque=ks(t,[(4.7,0),(5.0,1),(6.2,.8),(7.6,.1)]);fecha=ks(t,[(7.6,0),(8.2,.4),(8.9,1)])
    vira=ks(t,[(7.6,1),(8.05,1),(8.35,0)])  if t>7.6 else 0     # olha de lado e encara
    return dict(p=8*d+rn(t,1)*1.3+ac*2.6+fecha*3-1,y=scan*.5+rn(t,4)*1.8+vira*7,r=rn(t,7)*1.4+fecha*-1.5+choque*1.5,olho=-32*min(1,b)-9*d+5*choque-6*fecha,px=scan+vira*13+rn(t,3,1.6)*1.2,py=-17*d,sob=9*choque-11*fecha,aaa=aa,eee=ee,woo=wo)
def ele(t,i):
    b=pisca(t,[6.95]);e=ks(t,[(6.2,0),(6.45,0),(6.62,1),(7.05,1),(7.2,-.5)])
    return dict(p=rn(t,2)*1+ks(t,[(6.3,0),(7.0,4),(7.6,5)]),y=e*8+rn(t,5),r=rn(t,8)*1.2,olho=-32*min(1,b)+5,px=e*13,sob=8,woo=5*ks(t,[(7.0,0),(7.2,1),(7.4,0)]))
A2=cv2.imread('c/a2.png').astype(np.float32);H4=cv2.imread('c/h4.png');am=cv2.imread('c/am.png',0)/255.;hm=cv2.imread('c/hm.png',0)/255.
am[1085:]=1.
HX,HY,HL=165,70,410                                  # recorte do rosto dele em pixels da imagem
A1=cv2.imread('a1.png');H1=cv2.imread('h0.png')
FA=Face(A1[30:790,8:768]);FH=Face(H1[HY:HY+HL,HX:HX+HL])
def cola(B,f,x,y,l,z):   # B em escala z
    L=int(l*z);f=cv2.resize(f,(L,L),interpolation=cv2.INTER_AREA).astype(np.float32);m=np.zeros((L,L),np.float32);b=int(L*.035);m[b:-b,b:-b]=1;m=cv2.GaussianBlur(m,(0,0),b*.45)[...,None];C=B.copy();X,Y=int(x*z),int(y*z);C[Y:Y+L,X:X+L]=C[Y:Y+L,X:X+L]*(1-m)+f*m;return C
r_=random.Random(4);PO=[(r_.random(),r_.random(),r_.uniform(.3,1),r_.random()*9) for _ in range(46)]
yy,xx=np.mgrid[0:1920,0:1080].astype(np.float32);VG=1-.30*np.clip(((xx/1080-.5)**2*1.5+(yy/1920-.47)**2*1.5)*2,0,1)**1.2
def quadro(i):
    t=i/FPS;s=next(k for k in range(4) if t<CORTES[k+1]);u=(t-CORTES[s])/(CORTES[s+1]-CORTES[s])
    with torch.autocast('cpu',torch.bfloat16): f=(FH(**ele(t,i)) if s==2 else FA(**ela(t,i)))
    f=sr(f)
    if s==2: z=4;B=cola(H4.astype(np.float32),f,HX,HY,HL,z);M=hm
    else: z=2;B=cola(A2,f,8,30,760,z);M=am
    e=u*u*(3-2*u);hx,hy=rn(t,11,1.1)*2.2,rn(t,13,1.3)*2.2
    # janela da camera: centro x, centro y, altura (pixels da imagem)
    if s==0: cx,cy,h=[p+(q-p)*ks(t,[(0,0),(.5,0),(2.5,1),(4,1)]) for p,q in((384,384),(672,540),(1330,960))];h-=60*u
    elif s==1: cx,cy,h=385,440-15*e,800-110*u
    elif s==2: cx,cy,h=355+18*u,330,640-60*u
    else: cx,cy,h=392+10*e,440+25*e,640-130*ks(t,[(7.6,0),(9.9,1)])
    if t>8.42 and s==3: q=math.exp(-(t-8.42)*7);hx+=9*q*math.sin(t*70);hy+=9*q*math.cos(t*61);h-=26*q
    cx+=hx;cy+=hy;k=h/1920;w=1080*k;cx=min(max(cx,w/2+7),768-w/2-7);cy=min(max(cy,h/2+7),1344-h/2-7)
    X=cx+(xx-540)*k;Y=cy+(yy-960)*k
    m=cv2.remap(cv2.GaussianBlur(M.astype(np.float32),(0,0),9),X,Y,1,borderMode=1)
    par=(rn(t,17,.6)*4+(u-.5)*9)*(.5 if s==2 else 1);X2=X+par*(1-m)                # fundo anda diferente
    br=math.sin(t*2.1+(1.2 if s>0 else 0));nk=(560 if s==2 else 760);g=np.clip((Y-nk)/170,0,1);Y2=Y+g*br*2.6*m
    if s!=2: p=np.clip((Y-1090)/40,0,1);X2=X2+p*math.sin(t*9)*.7;Y2=Y2+p*(math.sin(t*13)*.5+math.sin(t*1.7)*3)
    R=cv2.remap(B,X2*z,Y2*z,cv2.INTER_LANCZOS4 if k*z<1 else cv2.INTER_AREA,borderMode=1)
    # luz
    L=R/255.;luz=1+.035*rn(t,21,2.2)
    if s==2: L*=np.array([.80,.80,.92],np.float32);L*=(.62+.5*np.clip(1.15-xx/1080,0,1))[...,None]
    esc=ks(t,[(7.6,0),(8.5,.5),(9.6,1)]) if s==3 else 0;L*=luz*(1-.24*esc)
    bl=cv2.resize(cv2.GaussianBlur(np.clip(cv2.resize(L,(270,480),interpolation=3)-.62,0,1),(0,0),11),(1080,1920));L=L+bl*np.float32([.35,.5,.62])
    if s!=2:   # feixe da janela
        fx=np.clip(1-np.abs((xx+yy*.32)/1080-(.42+.03*math.sin(t*.8)))/.26,0,1)**2*np.clip(1-yy/1500,0,1);L+=fx[...,None]*np.float32([.045,.085,.13])*(1-.5*esc)
    P=np.zeros((480,270),np.float32)
    for a_,b_,c_,d_ in PO: cv2.circle(P,(int(((a_+.02*math.sin(t*.7+d_)+t*.012*c_)%1)*2160),int(((b_-t*.018*c_)%1)*3840)),int(5+9*c_),(.55+.45*math.sin(t*1.9+d_))*(1 if a_<.6 else .4),-1,cv2.LINE_AA,3)
    P=cv2.resize(cv2.GaussianBlur(P,(0,0),.9),(1080,1920));L+=P[...,None]*np.float32([.13,.2,.26])*(.5 if s==2 else 1)
    L=np.clip(L,0,1.25);L=L/(1+.12*L)*1.19;c=L-.5;L=.5+c*1.07;g_=L.mean(2,keepdims=True);L=g_+(L-g_)*1.08
    L*=(VG-(.2*esc)*(1-VG))[...,None]
    L+=np.random.default_rng(i).normal(0,.010,(1920,1080,1)).astype(np.float32)
    if t>9.72: L*=0
    return (np.clip(L,0,1)*255).astype(np.uint8)
if __name__=='__main__':
    n,k=int(sys.argv[2]),int(sys.argv[3])
    torch.set_num_threads(int(sys.argv[4]) if len(sys.argv)>4 else 2);cv2.setNumThreads(2)
    if sys.argv[1]=='ver': 
        for i in [int(float(x)*FPS) for x in sys.argv[5:]][k::n]: cv2.imwrite(f'c/v{i:03d}.jpg',cv2.resize(quadro(i),(405,720),interpolation=3))
    else:
        for i in range(k,N,n):
            p=f'f/{i:04d}.jpg'
            if not os.path.exists(p): cv2.imwrite('f/t%d.jpg'%k,quadro(i),[1,96]);os.replace('f/t%d.jpg'%k,p)
