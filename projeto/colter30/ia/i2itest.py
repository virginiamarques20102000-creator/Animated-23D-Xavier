import torch, time
from PIL import Image
from diffusers import StableDiffusionXLImg2ImgPipeline, EulerDiscreteScheduler, AutoencoderKL
torch.set_num_threads(4)
M="/home/user/modelos"; DT=torch.bfloat16
vae=AutoencoderKL.from_pretrained(f"{M}/vaefix",torch_dtype=DT)
p=StableDiffusionXLImg2ImgPipeline.from_pretrained(f"{M}/sdxl",vae=vae,torch_dtype=DT,variant="fp16",use_safetensors=True)
p.load_lora_weights(f"{M}/sdxl_lightning_4step_lora.safetensors",adapter_name="light")
p.load_lora_weights(f"{M}/lora/line-art-flat-colors-sdxl.safetensors",adapter_name="line")
p.set_adapters(["light","line"],adapter_weights=[1.0,0.9])
p.scheduler=EulerDiscreteScheduler.from_config(p.scheduler.config,timestep_spacing="trailing")
p.set_progress_bar_config(disable=True)
P=("lineart, flat colors, thin black ink outlines, ink hatching, cartoon caricature of a gaunt frontier trapper, extremely long pointed nose, droopy eyelids, small pale blue eyes, salmon pink skin, red blush cheeks, long black hair, stubble, crooked yellow teeth")
NEG="3d render, photo, realistic, text, letters, watermark, deformed eyes, blurry"
S="/tmp/claude-0/s/787531288776/scratchpad"
for src,tag in [(f"{S}/f3/foto_6.90.png","close"),(f"{S}/f3/foto_2.00.png","medio")]:
    im=Image.open(src).convert("RGB")
    im=im.crop((0,0,1080,1440)).resize((768,1024))  # sem a legenda
    for s in (0.55,0.7):
        t=time.time()
        o=p(prompt=P,negative_prompt=NEG,image=im,strength=s,num_inference_steps=int(round(4/s))+1,guidance_scale=0,generator=torch.Generator().manual_seed(4)).images[0]
        o.save(f"{S}/i2i_{tag}_{s}.png"); print(tag,s,f"{time.time()-t:.0f}s",flush=True)
