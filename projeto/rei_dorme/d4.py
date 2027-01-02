import sys,os;sys.path.insert(0,'.')
from gera import *
from diffusers import StableDiffusionXLImg2ImgPipeline as I
from PIL import Image
p=pipe();S="flat color ink cartoon, thin wobbly black outlines, fine hatching, ";N=", plain pale grey background"
A=[("corte",S+"side view full body gaunt samurai with black topknot, raising one long katana above head with both hands, attack stance, indigo blue kimono, red sash, barefoot, salmon pink skin"+N,3),
("punho",S+"close up of one fist tightly gripping a vertical wooden pole, side view, four knuckles and thumb, salmon pink skin, indigo blue sleeve coming from the right"+N,3),
("mao",S+"one human hand raised, back of hand, exactly five fingers spread, thumb and four fingers, salmon pink skin, wrist, indigo blue sleeve at bottom"+N,3),
("pes",S+"close up of bare feet of one man standing, front view, toes, ankles, indigo blue hakama hem, dark wooden floor boards, night"  ,2),
("cama",S+"very old king lying asleep on his back in bed, eyes closed, red blanket up to chest, white beard, golden crown, big pillow, view from above, night",2)]
t=time.time()
with torch.inference_mode():
    p.set_adapters(['l','gn','tt'],[1.,.45,.9])
    j=I(**p.components);j.set_progress_bar_config(disable=True);im=Image.open('rei/a/olho_1.png').convert('RGB')
    for k,st in((1,.55),(2,.7)): j(S+"extreme close up of one wide open eye of a very old king, golden yellow iris, bushy white eyebrow, deep wrinkles all around, wrinkled salmon pink skin",image=im,strength=st,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(k)).images[0].save(f'rei/a/olhov_{k}.png');print('olhov',k,round(time.time()-t),flush=True)
    for s in(3,4,5):
        for n,P,m in A:
            if s-3<m: p(P,width=768,height=1344,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(77*s+len(n))).images[0].save(f'rei/a/{n}_{s}.png');print(n,s,round(time.time()-t),flush=True)
