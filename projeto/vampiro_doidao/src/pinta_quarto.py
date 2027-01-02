"""texturas do quarto quente e do lugar bonito: tijolo baiano, termômetro, sol rindo, lençol, pétalas, coco, carne"""
import cv2,numpy as np,math
O='/caminho/do/projeto/nv/k52/t2/';rg=np.random.default_rng(5);AA=cv2.LINE_AA;F=np.float32
nz=lambda h,w,k,s=0:cv2.resize(np.random.default_rng(s).random((k,k)).astype(F),(w,h),interpolation=cv2.INTER_CUBIC)
sv=lambda n,a:cv2.imwrite(O+n,np.clip(a,0,255).astype(np.uint8),[1,94])
# tijolo baiano deitado, com os riscos e a massa escorrida
n=2048;a=np.zeros((n,n,3),F);a[:]=F([128,142,150])*(.75+.5*nz(n,n,90,1))[...,None];hh=np.zeros((n,n),F);h=n//10;w=n//5
for j in range(10):
    for i in range(-1,6):
        x0=i*w+(j%2)*w//2+int(rg.integers(-5,6));y0=j*h+int(rg.integers(-4,5));t=F([58,104,196])*rg.uniform(.80,1.14)*F([rg.uniform(.85,1.15),1,1]);p0,p1=(x0+11,y0+11),(x0+w-11,y0+h-11);cv2.rectangle(a,p0,p1,[float(q) for q in t],-1);cv2.rectangle(hh,p0,p1,1.,-1)
        for k in range(1,7): y=y0+11+k*(h-22)//7;cv2.line(a,(x0+13,y),(x0+w-13,y),[float(q)*.66 for q in t],7);cv2.line(a,(x0+13,y+6),(x0+w-13,y+6),[float(q)*1.18 for q in t],4);cv2.line(hh,(x0+13,y),(x0+w-13,y),.55,8)
m=nz(n,n,60,3);k=np.clip((m-.72)/.05,0,1)*np.clip((nz(n,n,9,4)-.45)*4,0,1);a=a*(1-k[...,None])+F([140,152,160])*k[...,None];a*=(.80+.36*nz(n,n,24,5))[...,None];hh=cv2.GaussianBlur(hh+k*.5+.12*nz(n,n,300,6),(0,0),2.2);sv('baiano.jpg',a)
gx,gy=np.gradient(hh,axis=1),np.gradient(hh,axis=0);N=np.dstack([np.ones_like(hh),gy*7,-gx*7]);N/=np.linalg.norm(N,axis=2,keepdims=True);sv('baiano_n.png',(N*.5+.5)*255)
# termômetro grande de parede, 50 graus (sem a coluna, que é objeto)
a=np.zeros((1400,460,3),np.uint8);a[:]=(60,40,200);cv2.rectangle(a,(26,26),(434,1374),(236,244,250),-1);cv2.circle(a,(230,1210),92,(30,24,30),-1,AA);cv2.circle(a,(230,1210),78,(40,20,225),-1,AA);cv2.rectangle(a,(196,150),(264,1180),(30,24,30),-1);cv2.rectangle(a,(208,162),(252,1180),(250,250,250),-1)
for i,g in enumerate((60,50,40,30,20)):
    y=230+i*190
    if g==60: cv2.fillPoly(a,[np.int32([[348+(112 if k%2==0 else 74)*math.cos(k*math.pi/9),y+(112 if k%2==0 else 74)*math.sin(k*math.pi/9)] for k in range(18)])],(40,190,255),AA)
    cv2.putText(a,str(g),(286,y+26),cv2.FONT_HERSHEY_DUPLEX,2.1 if g<60 else 2.6,(30,24,30) if g<60 else (30,20,215),7,AA);cv2.line(a,(110,y),(180,y),(30,24,30),10)
    for q in range(1,5): cv2.line(a,(146,y+q*38),(180,y+q*38),(30,24,30),5)
sv('termo.jpg',a)
# sol rindo
def sol(nome,boca):
    n=1024;y,x=np.mgrid[0:n,0:n].astype(F);r=np.hypot(x-512,y-512);an=np.arctan2(y-512,x-512);a=np.zeros((n,n,3),F);a[:]=F([30,150,250]);rai=360+95*np.abs(((an*8/np.pi+20)%1)*2-1);a[r<rai]=F([20,190,255]);a[r<345]=F([60,225,255]);a[(r<345)&(r>330)]=F([20,60,120]);a=np.ascontiguousarray(a.astype(np.uint8))
    for s in(-1,1):   # óculos escuros
        cv2.ellipse(a,(512+s*125,440),(112,80),0,0,360,(26,16,20),-1,AA);cv2.line(a,(512+s*160,400),(512+s*90,470),(220,200,190),14,AA);cv2.circle(a,(512+s*215,590),44,(70,150,255),-1,AA)
    cv2.line(a,(400,412),(624,412),(26,16,20),22,AA)
    if boca: cv2.ellipse(a,(512,590),(165,170),0,0,180,(40,20,110),-1,AA);cv2.ellipse(a,(512,715),(90,42),0,0,360,(110,90,240),-1,AA);cv2.rectangle(a,(372,590),(652,624),(250,250,250),-1);cv2.ellipse(a,(512,590),(165,170),0,0,180,(20,40,90),14,AA);cv2.line(a,(347,590),(677,590),(20,40,90),14,AA)
    else: cv2.ellipse(a,(512,570),(160,95),0,10,170,(20,40,90),18,AA)
    return a
y,x=np.mgrid[0:1024,0:1024].astype(F);r=np.hypot(x-512,y-512);an=np.arctan2(y-512,x-512);al=np.clip((358+95*np.abs(((an*8/np.pi+20)%1)*2-1)-r)*.7,0,1)*255
for i in(0,1): cv2.imwrite(O+f'sol{i+1}.a.png',np.dstack([sol(0,i),al]).astype(np.uint8))
# lençol listrado e colcha
a=np.zeros((1024,1024,3),F);C_=[(230,236,240),(190,120,40),(230,236,240),(60,170,245),(230,236,240),(90,60,215)]
for i in range(12): a[:,i*1024//12:(i+1)*1024//12]=C_[i%6]
sv('lencol.jpg',a*(.86+.2*nz(1024,1024,200,8))[...,None])
# pétalas: u ao longo (0 miolo .. 1 ponta)
for i,(c0,c1,c2) in enumerate((((40,230,255),(90,60,255),(200,60,240)),((60,250,250),(230,170,30),(250,90,120)),((240,250,255),(60,160,255),(60,60,250)),((250,240,120),(240,90,190),(190,40,120)))):
    y,x=np.mgrid[0:512,0:512]/512.;u=y[...,None];a=np.where(u<.25,F(c0)*(1-u*4)+F(c1)*u*4,F(c1)*(1-(u-.25)/.75)+F(c2)*(u-.25)/.75);v=np.abs(np.sin((x-.5)*30+np.sin(y*3)))**8;a=a*(1-.30*v[...,None]);pt=((np.hypot(((x*8)%1)-.5,((y*10)%1)-.5)<.17)&(y<.55)&(y>.15));a[pt]=F(c0);sv(f'pet{i}.jpg',a)
# coco verde: casca e a tampa cortada com o furo
a=np.zeros((512,1024,3),F);a[:]=F([50,165,80]);a*=(.75+.5*nz(512,1024,18,9))[...,None];x=np.arange(1024)/1024*6.283
a*=(1-.22*np.abs(np.sin(x*4))**12)[None,:,None];sv('coco.jpg',a)
n=512;y,x=np.mgrid[0:n,0:n];r=np.hypot(x-256,y-256)/256;a=np.zeros((n,n,3),F);a[:]=(70,150,80);a[r<.93]=(120,190,205);a[r<.80]=(46,84,128);a[r<.72]=(246,250,250);a*=(.92+.14*nz(n,n,30,10))[...,None];a[r<.17]=(30,34,40);a[(r>=.17)&(r<.21)]=(170,190,200);sv('cocot.jpg',a)
a=np.zeros((256,256,3),F);a[:]=(36,54,120);a*=(.7+.7*nz(256,256,9,11))[...,None]
for i in range(0,256,42): cv2.line(a,(i,0),(i+90,256),(14,16,34),9,AA)
a[:22]=(120,190,230);sv('carne.jpg',a)
cv2.imwrite(O+'../q.jpg',np.hstack([cv2.resize(cv2.imread(O+f),(300,300)) for f in('baiano.jpg','termo.jpg','sol1.a.png','sol2.a.png','lencol.jpg','pet0.jpg','pet3.jpg','cocot.jpg','carne.jpg')]))
