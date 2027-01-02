"""texturas do auditório anos 90: fundo com raios de sol e estrelas, portas numeradas, piso xadrez, caixas de fogos, tela de TV"""
import cv2,numpy as np,math
O='/caminho/do/projeto/nv/k52/t2/';import os;os.makedirs(O,exist_ok=True);rg=np.random.default_rng(1)
def env(a,f=.10): h,w=a.shape[:2];n=cv2.resize(rg.random((h//32,w//32)).astype(np.float32),(w,h),interpolation=3);n2=rg.random((h,w)).astype(np.float32);return np.clip(a*(1-f+f*n[...,None])*(.985+.03*n2[...,None]),0,255)
def estrela(im,c,r,cor,rot=-90,k=.45,bor=None,e=8):
    P=np.array([[c[0]+(r if i%2==0 else r*k)*math.cos(math.radians(rot+i*36)),c[1]+(r if i%2==0 else r*k)*math.sin(math.radians(rot+i*36))] for i in range(10)]);cv2.fillPoly(im,[np.int32(P*16)],cor,cv2.LINE_AA,4)
    if bor: cv2.polylines(im,[np.int32(P*16)],True,bor,e,cv2.LINE_AA,4)
# fundo 2048x1536: raios roxos e azuis saindo do relógio
w,h=2048,1536;y,x=np.mgrid[0:h,0:w].astype(np.float32);an=np.arctan2(y-h*.34,x-w/2);k=(np.sin(an*18)>0);r=np.hypot(x-w/2,y-h*.34)/w;a=np.where(k[...,None],np.float32([150,40,96]),np.float32([92,16,44]))*(1.25-r[...,None]*.9)
a=np.ascontiguousarray(np.clip(a,0,255).astype(np.uint8))
for i in range(26):
    c=(int(rg.random()*w),int(rg.random()*h));
    if abs(c[0]-w/2)<520 and c[1]<760: continue
    estrela(a,c,rg.integers(26,70),[(60,190,255),(190,90,255),(230,220,80)][i%3],rot=rg.random()*360)
cv2.imwrite(O+'fundo.jpg',env(a),[1,92])
# portas
for n,(c1,c2,c3) in enumerate((((40,30,200),(25,14,120),(70,210,255)),((200,120,20),(120,60,8),(240,250,250)),((30,170,240),(10,100,190),(60,20,150))),1):
    a=np.zeros((1536,768,3),np.uint8);yy,xx=np.mgrid[0:1536,0:768];l=((xx+yy)//96)%2;a[:]=np.where(l[...,None]==0,np.uint8(c1),np.uint8(np.array(c1)*.86));cv2.rectangle(a,(0,0),(767,1535),c2,56);cv2.rectangle(a,(64,64),(703,1471),c3,10,cv2.LINE_AA)
    estrela(a,(384,620),330,c3,bor=(20,10,20),e=14,k=.62);T=str(n);(tw,th),_=cv2.getTextSize(T,cv2.FONT_HERSHEY_DUPLEX,12,70);cv2.putText(a,T,(384-tw//2,620+th//2),cv2.FONT_HERSHEY_DUPLEX,12,(20,10,20),92,cv2.LINE_AA);cv2.putText(a,T,(384-tw//2,620+th//2),cv2.FONT_HERSHEY_DUPLEX,12,(245,245,250),56,cv2.LINE_AA)
    for q in(1080,1200,1320): cv2.line(a,(150,q),(618,q),c3,12,cv2.LINE_AA)
    cv2.imwrite(O+f'porta{n}.jpg',env(a),[1,94])
# piso xadrez brilhante com estrela central
a=np.zeros((2048,2048,3),np.uint8);yy,xx=np.mgrid[0:2048,0:2048];a[:]=np.where((((xx//256)+(yy//256))%2)[...,None]==0,np.uint8([38,14,30]),np.uint8([196,186,196]));cv2.imwrite(O+'piso.jpg',env(a,.18),[1,92])
r=np.full((1024,1024,3),255,np.uint8);n=cv2.resize(rg.random((40,40)).astype(np.float32),(1024,1024),interpolation=3);r[...,1]=np.clip(30+50*n,0,255);r[...,0]=0;cv2.imwrite(O+'piso_r.png',r)
# caixas de fogos
a=np.zeros((1024,1024,3),np.uint8);a[:]=(30,30,190);yy,xx=np.mgrid[0:1024,0:1024];a[((xx+yy)//64)%2==0]=(24,24,160);estrela(a,(512,400),300,(40,210,255),bor=(10,20,60),e=16,k=.5);estrela(a,(512,400),170,(250,250,255),k=.5);cv2.rectangle(a,(0,740),(1024,900),(40,210,255),-1)
for i in range(7): cv2.circle(a,(110+i*134,820),44,(20,20,140),-1,cv2.LINE_AA);cv2.circle(a,(110+i*134,820),20,(250,250,255),-1,cv2.LINE_AA)
cv2.imwrite(O+'fogos.jpg',env(a),[1,92])
# alho: casca branca com veios roxos
a=np.zeros((512,512,3),np.float32);yy,xx=np.mgrid[0:512,0:512].astype(np.float32);v=np.sin(xx/512*2*np.pi*13+1.2*np.sin(yy/60))*.5+.5;a[:]=np.float32([205,226,236]);a-=(v**7)[...,None]*np.float32([40,90,60])*(.4+.6*yy/512)[...,None];a[yy<70]*=np.float32([.72,.82,.88]);cv2.imwrite(O+'alho.jpg',env(a,.12),[1,93])
print('ok')
