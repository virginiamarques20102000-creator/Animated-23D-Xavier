from gera import *
p=pipe()
P="flat color ink cartoon, thin wobbly black outlines, gaunt tired man in bright orange hooded raincoat, hood up, front view, facing viewer, long narrow face, huge long nose, half closed eyes, black messy hair, salmon pink skin, frowning mouth, wrinkled hands folded on wooden cane, waist up, plain pale background"
F="painted animation background, no people, ruined city street, overgrown trees and vines, pink purple sky, glowing sun rays, green grass on asphalt, soft shapes, anime film background, depth haze"
t=time.time()
with torch.inference_mode():
    for n,(gn,tt,s) in enumerate(((.45,.9,11),(.45,.9,12),(.7,.6,13))):
        p.set_adapters(['l','gn','tt'],[1.,gn,tt]);p(P,width=768,height=1344,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(s)).images[0].save(f't2_{n}.png');print(n,round(time.time()-t),flush=True)
    p.set_adapters(['l','gn','tt'],[1.,.15,.2]);p(F,width=768,height=1344,num_inference_steps=8,guidance_scale=0.,generator=torch.Generator().manual_seed(5)).images[0].save('t2_3.png');print('fundo',round(time.time()-t))
