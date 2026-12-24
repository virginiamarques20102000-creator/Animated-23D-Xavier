from gera import *
from diffusers import StableDiffusionXLImg2ImgPipeline as I
import cv2,numpy as np
from PIL import Image
a=cv2.imread('t4_2.png');H,W=a.shape[:2];Y,X=np.mgrid[:H,:W].astype(np.float32)
CX,CY=462,724
m0=np.zeros((H,W),np.uint8);cv2.rectangle(m0,(338,686),(592,736),255,-1);limpo=cv2.inpaint(a,m0,7,cv2.INPAINT_TELEA);limpo=np.where(m0[...,None]>0,cv2.GaussianBlur(limpo,(0,0),5),limpo);fechada=a;a=limpo
def queixo(img,d):   # abre o maxilar: tudo abaixo da boca desce d px
    w=np.exp(-((X-CX)/190)**6);sh=d*np.clip((Y-CY)/12,0,1)*np.clip((1010-Y)/150,0,1);return cv2.remap(img,X,Y-sh*w,cv2.INTER_CUBIC)
def boca(d,l,dentes=True):
    """d = abertura, l = meia largura"""
    b=queixo(a,d);cy=CY+d*.42;t=np.linspace(0,2*np.pi,90);S=4
    big=cv2.resize(b,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    def forma(l_,h1,h2): # cantos caídos, como no estilo
        x=np.cos(t)*l_;y=np.where(np.sin(t)<0,np.sin(t)*h1,np.sin(t)*h2)+(abs(np.cos(t))**2.5)*h2*.55;return (np.stack([CX+x,cy+y],1)*S).astype(np.int32)
    h=d*.62+7;cv2.fillPoly(big,[forma(l+9,h+9,h+13)],(88,92,205));cv2.polylines(big,[forma(l+9,h+9,h+13)],True,(18,14,16),4*S);F=forma(l,h,h);m=np.zeros(big.shape[:2],np.uint8);cv2.fillPoly(m,[F],255);cam=big.copy();cam[:]=(18,12,20)
    if dentes:
        cam_=cam.copy();L=6
        for i in range(L):
            if i==3: continue
            x0=CX-l*.78+i*l*1.56/L;top=cy-h;dn=cy-h*.12-(i%2)*2;cv2.rectangle(cam_,(int(x0*S),int((top-8)*S)),(int((x0+l*1.56/L-1.5)*S),int(dn*S)),(70,200,235),-1);cv2.rectangle(cam_,(int(x0*S),int((top-8)*S)),(int((x0+l*1.56/L-1.5)*S),int(dn*S)),(15,20,30),2*S)
            if d>24: cv2.rectangle(cam_,(int(x0*S),int((cy+h*.62)*S)),(int((x0+l*1.56/L-1.5)*S),int((cy+h*1.7)*S)),(62,180,215),-1);cv2.rectangle(cam_,(int(x0*S),int((cy+h*.62)*S)),(int((x0+l*1.56/L-1.5)*S),int((cy+h*1.7)*S)),(15,20,30),2*S)
        cam=cam_
    big[m>0]=cam[m>0];cv2.polylines(big,[F],True,(14,10,14),4*S);return cv2.resize(big,(W,H),interpolation=cv2.INTER_AREA)
G={'e':boca(12,84),'a':boca(48,80),'o':boca(30,46,False),'m':boca(27,90)}
p=pipe(cls=I);t=time.time();x0,y0,q=235,540,460
M=np.exp(-((X-CX)/150)**6-((Y-770)/165)**8)[...,None]
with torch.inference_mode():
    for n,b in G.items():
        cv2.imwrite(f'g_{n}.png',b);c=cv2.resize(b[y0:y0+q,x0:x0+q],(768,768),interpolation=cv2.INTER_CUBIC)
        P="flat color ink cartoon, thin black ink outlines, close up of ugly man "+("shouting with open mouth, crooked yellow teeth" if n in'am' else "with mouth slightly open, crooked yellow teeth" if n=='e' else "with small round open mouth, dark inside")+", salmon pink skin, long nose tip, black goatee beard"
        o=p(P,image=Image.fromarray(c[...,::-1]),strength=.5,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(3)).images[0];o=cv2.resize(np.array(o)[...,::-1],(q,q),interpolation=cv2.INTER_AREA);r=b.copy();r[y0:y0+q,x0:x0+q]=o;cv2.imwrite(f'boca_{n}.png',(r*M+b*(1-M)).astype(np.uint8));print(n,round(time.time()-t),flush=True)

    # corpo inteiro: cola o rosto novo e limpa a emenda
    k=cv2.imread('corpo.png').astype(np.float32);e=np.ones((H,W),np.float32);e[:46]*=np.linspace(0,1,46)[:,None];e[-90:]*=np.linspace(1,0,90)[:,None];e[:,:46]*=np.linspace(0,1,46);e[:,-46:]*=np.linspace(1,0,46);e=e[...,None]
    k[360:1384,300:1260]=k[360:1384,300:1260]*(1-e)+fechada*e;z=k[130:2263,180:1380].astype(np.uint8);cv2.imwrite('z0.png',z);c=cv2.resize(z,(768,1344),interpolation=cv2.INTER_AREA)
    o=p("flat color ink cartoon, thin black ink outlines, gaunt man in orange hooded raincoat holding backpack straps, wrinkled salmon pink hands, plain grey background",image=Image.fromarray(c[...,::-1]),strength=.5,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(4)).images[0];o=cv2.resize(np.array(o)[...,::-1],(1200,2133),interpolation=cv2.INTER_LANCZOS4);cv2.imwrite('z1.png',o);print('z',round(time.time()-t))
