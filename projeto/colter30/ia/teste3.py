import gerar, torch, time
from PIL import Image
P=("flat 2d cartoon illustration, thin black ink outlines, ink hatching lines, flat salmon pink skin, Primal cartoon style, "
   "caricature frontier trapper, extremely long pointed nose, small droopy eyelids, red blush cheeks, long black jagged hair, stubble, crooked yellow teeth, fur coat, blurred pink sunset background")
base=Image.open("/tmp/claude-0/s/787531288776/scratchpad/f3/foto_6.90.png").convert("RGB").resize((768,1344))
for s in (0.5,0.65):
    t=time.time(); g=torch.Generator().manual_seed(5)
    im=gerar.i2i()(prompt=P,negative_prompt=gerar.NEG,image=base,strength=s,num_inference_steps=8,guidance_scale=0,generator=g).images[0]
    im.save(f"/tmp/claude-0/s/787531288776/scratchpad/ia_i2i_{s}.png"); print("i2i",s,f"{time.time()-t:.0f}s",flush=True)
