from gera import *
from diffusers import StableDiffusionXLImg2ImgPipeline as I
import cv2,numpy as np
from PIL import Image
a=cv2.imread('t2_2.png');c=a[30:1010,95:655].copy();h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV).astype(int)
sk=(h[...,2]>120)&(h[...,1]<95)&(h[...,1]>18)&((h[...,0]<22)|(h[...,0]>170));m=np.zeros(sk.shape,np.uint8);m[60:470,110:460]=1;sk=cv2.GaussianBlur((sk&(m>0)).astype(np.float32),(0,0),1.5)[...,None]
g=c.max(2,keepdims=True)/215.;c=(c*(1-sk)+np.clip(np.array([128,132,242])*g,0,255)*sk).astype(np.uint8)
c=cv2.resize(c,(768,1344),interpolation=cv2.INTER_CUBIC);cv2.imwrite('t3_in.png',c)
p=pipe(cls=I);im=Image.fromarray(c[...,::-1])
P="flat color ink cartoon, thin wobbly black ink outlines, fine hatching, close up of gaunt tired man in bright orange hooded raincoat, facing viewer, long narrow face, huge long pointed nose, heavy eyelids, salmon pink skin, blush cheeks, black messy hair, stubble, closed frowning mouth, plain grey background"
t=time.time()
with torch.inference_mode():
    for n,(gn,tt,st,s) in enumerate(((.5,.8,.6,1),(.5,.8,.75,2),(.8,.4,.75,3))):
        p.set_adapters(['l','gn','tt'],[1.,gn,tt]);p(P,image=im,strength=st,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(s)).images[0].save(f't3_{n}.png');print(n,round(time.time()-t),flush=True)
