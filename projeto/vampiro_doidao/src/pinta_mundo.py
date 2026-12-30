"""texturas da brisa: lua chapada, tijolo de castelo, chapéu de cogumelo, papel do cigarro, telas de TV, fita cassete, olho vermelho"""
import cv2,numpy as np,math,sys
sys.path.insert(0,'/caminho/do/projeto/nv/k52');N_='/caminho/do/projeto/nv/';O=N_+'k52/t2/';rg=np.random.default_rng(5)
AA=cv2.LINE_AA
def nz(h,w,k,s=0): return cv2.resize(np.random.default_rng(s).random((k,k)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
def lua(nome,ab,boca):
    n=1024;y,x=np.mgrid[0:n,0:n].astype(np.float32);r=np.hypot(x-512,y-512)/512;a=np.float32([150,226,250])*(1.06-.30*r[...,None]**2)*np.where(((x-512)*.6-(y-512)*.5)<0,1.,.95)[...,None];a=np.ascontiguousarray(np.clip(a,0,255).astype(np.uint8))
    for cx,cy,rr in((250,250,70),(780,300,46),(820,690,84),(330,850,50),(610,150,34),(160,600,40)): cv2.circle(a,(cx,cy),rr,(118,196,226),-1,AA);cv2.ellipse(a,(cx,cy),(rr,rr),0,200,330,(80,150,190),7,AA)
    for s in(-1,1):
        c=(512+s*185,470);cv2.ellipse(a,c,(128,104),0,0,360,(214,218,250),-1,AA)
        for k in range(7): t=rg.uniform(0,6.28);p=(int(c[0]+122*math.cos(t)),int(c[1]+98*math.sin(t)));q=(int(c[0]+60*math.cos(t+.2)),int(c[1]+48*math.sin(t+.2)));cv2.line(a,p,q,(60,60,220),5,AA)
        cv2.circle(a,(c[0]+10,c[1]+34),50,(30,20,24),-1,AA);cv2.circle(a,(c[0]+26,c[1]+18),14,(255,255,255),-1,AA)
        L=int(-104+208*(1-ab));P=cv2.ellipse2Poly(c,(134,110),0,0,360,4);m=np.zeros((n,n),np.uint8);cv2.fillPoly(m,[P],255);m[c[1]+L:]=0;a[m>0]=(126,190,222);cv2.line(a,(c[0]-int(134*math.sqrt(max(0,1-(L/110)**2))),c[1]+L),(c[0]+int(134*math.sqrt(max(0,1-(L/110)**2))),c[1]+L),(40,30,40),15,AA);cv2.ellipse(a,c,(130,106),0,0,360,(40,30,40),13,AA);cv2.ellipse(a,(c[0],c[1]+118),(92,26),0,10,170,(100,150,196),10,AA)
        cv2.ellipse(a,(c[0],c[1]-150),(110,38),s*7,195,345,(40,30,40),20,AA)
    if boca: cv2.ellipse(a,(512,700),(190,120),0,0,180,(50,24,90),-1,AA);cv2.ellipse(a,(512,790),(100,40),0,180,360,(110,90,235),-1,AA);cv2.ellipse(a,(512,700),(190,120),0,0,180,(40,30,40),14,AA);cv2.line(a,(312,700),(712,700),(40,30,40),14,AA)
    else: cv2.ellipse(a,(512,650),(200,110),0,20,160,(40,30,40),17,AA)
    cv2.circle(a,(512,512),505,(40,30,40),16,AA);cv2.imwrite(O+nome,a,[1,94])
lua('lua1.jpg',.42,0);lua('lua2.jpg',.62,1)
# tijolos roxos
def tij(nome,c,cl):
    n=1024;a=np.zeros((n,n,3),np.float32);a[:]=np.float32(c)*.42;h=128
    for j in range(8):
        for i in range(-1,5):
            x0=i*256+(j%2)*128;v=rg.uniform(.82,1.12);t=np.float32(c)*v+np.float32(cl)*(rg.random()<.12)*.5;cv2.rectangle(a,(x0+9,j*h+9),(x0+247,j*h+h-9),[float(q) for q in t],-1);cv2.line(a,(x0+16,j*h+17),(x0+240,j*h+17),[float(q)*1.25 for q in t],8);cv2.line(a,(x0+16,j*h+h-17),(x0+240,j*h+h-17),[float(q)*.72 for q in t],8)
    a*=(.86+.28*nz(n,n,14,3))[...,None];cv2.imwrite(O+nome,np.clip(a,0,255),[1,93])
tij('tij1.jpg',(150,78,104),(200,150,60));tij('tij2.jpg',(148,110,60),(90,200,200));tij('tij3.jpg',(96,92,170),(60,200,240))
def bolas(nome,c,p,n=22):
    a=np.zeros((512,1024,3),np.float32);a[:]=c
    for i in range(n): x,y,r=int(rg.random()*1024),int(40+rg.random()*400),int(rg.integers(20,58));[cv2.circle(a,(x+d,y),r,p,-1,AA) for d in(-1024,0,1024)]
    cv2.imwrite(O+nome,np.clip(a*(.9+.2*nz(512,1024,20,7))[...,None],0,255),[1,93])
bolas('cog1.jpg',(52,40,214),(236,240,250));bolas('cog2.jpg',(210,90,150),(120,235,250));bolas('cog3.jpg',(190,170,30),(230,250,240))
# telhado em espiral
for i,(c1,c2) in enumerate((((40,40,205),(80,200,250)),((190,110,30),(240,235,235)),((40,170,235),(150,50,130))),1):
    y,x=np.mgrid[0:512,0:1024];a=np.where((((x*4/1024*2+y/128)%2)<1)[...,None],np.float32(c1),np.float32(c2));cv2.imwrite(O+f'cone{i}.jpg',a*(.88+.2*nz(512,1024,18,i))[...,None],[1,93])
a=np.full((256,1024,3),(196,222,234),np.float32);a*=(.84+.28*nz(256,1024,60,2))[...,None]
for k in range(40): x=int(rg.random()*1024);cv2.line(a,(x,0),(x+int(rg.integers(-50,50)),256),(150,184,204),2,AA)
cv2.imwrite(O+'papel.jpg',np.clip(a,0,255),[1,93])
# TV com olho chapado
a=np.zeros((384,512,3),np.uint8);a[:]=(120,60,20);y,x=np.mgrid[0:384,0:512]
a[(y//8)%2==0]=(140,76,30)
for s in(-1,1): c=(256+s*110,170);cv2.ellipse(a,c,(82,70),0,0,360,(220,225,255),-1,AA);cv2.circle(a,(c[0],c[1]+20),32,(30,16,16),-1,AA);cv2.rectangle(a,(c[0]-90,c[1]-76),(c[0]+90,c[1]-4),(140,76,30),-1);cv2.line(a,(c[0]-84,c[1]-4),(c[0]+84,c[1]-4),(255,240,160),10,AA)
cv2.ellipse(a,(256,280),(90,40),0,10,170,(255,240,160),12,AA);cv2.imwrite(O+'tv1.jpg',a,[1,93])
b=(rg.random((96,128))*255).astype(np.uint8);cv2.imwrite(O+'tv0.jpg',cv2.resize(cv2.merge([b,b,b]),(512,384),interpolation=cv2.INTER_NEAREST),[1,90])
# cassete (frente)
a=np.zeros((640,1024,3),np.uint8);a[:]=(34,30,40);cv2.rectangle(a,(70,56),(954,452),(230,238,244),-1)
for i,c in enumerate(((60,60,230),(40,150,250),(60,220,250))): cv2.rectangle(a,(70,250+i*52),(954,302+i*52),c,-1)
cv2.rectangle(a,(260,180),(764,350),(20,18,24),-1)
for x in(350,674):
    cv2.circle(a,(x,265),66,(240,240,245),-1,AA)
    for k in range(6): t=k*1.047;cv2.line(a,(x,265),(int(x+62*math.cos(t)),int(265+62*math.sin(t))),(30,26,34),12,AA)
    cv2.circle(a,(x,265),30,(30,26,34),-1,AA)
cv2.fillPoly(a,[np.int32([(230,640),(280,500),(744,500),(794,640)])],(58,52,66));cv2.imwrite(O+'k7.jpg',a,[1,93])
# olho vermelho de chapado
import os
p=[q for q in(N_+'k52/g3/olho_v.jpg',N_+'k29/g3/olho_v.jpg') if os.path.exists(q)];print(p)
e=cv2.imread(p[0]).astype(np.float32);l=e.min(2,keepdims=True);m=np.clip((l-120)/70,0,1);h,w=e.shape[:2];v=np.zeros((h,w),np.float32)
for i in range(220):
    q=np.array([rg.random()*w,rg.random()*h]);d=rg.uniform(0,6.28)
    for k in range(16): d+=rg.normal(0,.35);q2=q+np.array([math.cos(d),math.sin(d)])*w*.011;cv2.line(v,tuple(int(z) for z in q),tuple(int(z) for z in q2),1.,max(1,w//700),AA);q=q2
v=v[...,None];R=e*np.float32([.70,.70,1.])*(1-.65*v)+np.float32([50,40,205])*.65*v;cv2.imwrite(O+'olho_ch.jpg',e*(1-m)+R*m,[1,95]);cv2.imwrite(N_+'k52/lua_t.jpg',np.hstack([cv2.resize(cv2.imread(O+x),(400,400)) for x in('lua1.jpg','lua2.jpg','tij1.jpg','cog1.jpg','cone1.jpg','tv1.jpg','k7.jpg','olho_ch.jpg')]))
