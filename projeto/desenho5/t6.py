from gera import *
from diffusers import StableDiffusionXLImg2ImgPipeline as I
import cv2,numpy as np
from PIL import Image
p=pipe(cls=I);z=cv2.imread('z0.png');c=cv2.resize(z,(768,1344),interpolation=cv2.INTER_AREA)
with torch.inference_mode(): o=p("flat color ink cartoon, thin black ink outlines, gaunt man in orange hooded raincoat holding backpack straps, wrinkled salmon pink hands, plain grey background",image=Image.fromarray(c[...,::-1]),strength=.5,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(4)).images[0]
cv2.imwrite('z1.png',cv2.resize(np.array(o)[...,::-1],(1200,2133),interpolation=cv2.INTER_LANCZOS4))
