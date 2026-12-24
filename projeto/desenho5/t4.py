from gera import *
from diffusers import StableDiffusionXLImg2ImgPipeline as I
import cv2,numpy as np
from PIL import Image
a=cv2.imread('rosto.png');H,W=a.shape[:2];Y,X=np.mgrid[:H,:W].astype(np.float32)
# saida->entrada: nariz mais comprido, queixo mais baixo
sy=np.interp(np.arange(H),[0,370,640,900,1023],[0,370,535,800,1023]).astype(np.float32);w=np.exp(-((X-450)/330)**6);MY=Y*(1-w)+sy[:,None]*w;MX=X.copy()
for ex,ey in((340,345),(560,340)):
    d=np.hypot((X-ex)/95,(Y-ey)/70);k=1-.42*np.clip(1-d,0,1)**.7;MX=ex+(MX-ex)*k;MY=ey+(MY-ey)*k
n=np.exp(-((Y-590)/90)**2)*np.exp(-((X-455)/110)**4);MX=455+(MX-455)*(1-.25*n)
b=cv2.remap(a,MX,MY,cv2.INTER_CUBIC)
h=cv2.cvtColor(b,cv2.COLOR_BGR2HSV).astype(int);face=((X>215)&(X<690)&(Y>130))
sk=face&(h[...,2]>125)&(h[...,1]>55)&(h[...,1]<150)&((h[...,0]<13)|(h[...,0]>165));sk=cv2.GaussianBlur(sk.astype(np.float32),(0,0),1.5)[...,None]
g=np.clip(b.max(2,keepdims=True)/225.,0,1.08);c=b*(1-sk)+np.clip(np.array([138,140,245])*g,0,255)*sk
for ex in(285,620):
    r=.45*np.exp(-(((X-ex)/75)**2+((Y-470)/70)**2))[...,None]*sk;c=c*(1-r)+np.array([85,75,235])*g*r
gr=face&(h[...,1]<40)&(h[...,2]>95)&(Y>450);gr=cv2.GaussianBlur(gr.astype(np.float32),(0,0),1)[...,None];c=c*(1-gr*.72)
c=np.clip(c,0,255).astype(np.uint8);cv2.imwrite('t4_in.png',c)
p=pipe(cls=I);im=Image.fromarray(c[...,::-1]);t=time.time()
P="flat color ink cartoon, thin wobbly black ink outlines, fine hatching, close up of ugly gaunt tired man in orange hood, long face, huge long pointed nose, heavy eyelids, small sad blue eyes, salmon pink skin, red blush cheeks, black hair, black stubble dots, closed frowning mouth"
with torch.inference_mode():
    for n,(gn,tt,st,s) in enumerate(((.5,.8,.4,1),(.4,.9,.52,2),(.5,.8,.65,3))):
        p.set_adapters(['l','gn','tt'],[1.,gn,tt]);p(P,image=im,strength=st,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(s)).images[0].save(f't4_{n}.png');print(n,round(time.time()-t),flush=True)
