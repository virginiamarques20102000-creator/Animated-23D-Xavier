"""fila2.py — fila com texto->imagem e desenho->desenho: [nome,prompt,semente,larg,alt,entrada|null,força]"""
import sys,os,json;os.chdir('/tmp/claude-0/s/651813703852/scratchpad/ia');sys.path.insert(0,'.')
from gera import *
from diffusers import StableDiffusionXLImg2ImgPipeline as I
from PIL import Image
p=pipe();q=I(**p.components);q.set_progress_bar_config(disable=True);t=time.time();S="flat color ink cartoon, thin wobbly black outlines, fine hatching, ";E=", plain pale grey background";C="cinematic concept art, highly detailed digital painting with fine ink linework, dramatic volumetric light, "
with torch.inference_mode():
    while 1:
        J=[j for j in json.load(open('../p6/fila2.json')) if not os.path.exists(f'../p6/a/{j[0]}.png')]
        if not J:
            if os.path.exists('../p6/PARA'): break
            time.sleep(2);continue
        n,P,s,w,h,en,f=J[0];c=n.startswith('c_');p.set_adapters(['l','gn','tt'],[1.,.35,0.] if c else [1.,.45,.9]);P=(C+P+', no people, empty') if c else S+P+E;k=dict(num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(s))
        r=q(P,image=Image.open(en).convert('RGB').resize((w,h)),strength=f,**k) if en else p(P,width=w,height=h,**k);r.images[0].save(f'../p6/a/{n}.png');print(n,round(time.time()-t),flush=True)
