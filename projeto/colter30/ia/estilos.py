import torch, time
from diffusers import StableDiffusionXLPipeline, EulerDiscreteScheduler, AutoencoderKL
torch.set_num_threads(4)
M="/home/user/modelos"; DT=torch.bfloat16
vae=AutoencoderKL.from_pretrained(f"{M}/vaefix",torch_dtype=DT)
p=StableDiffusionXLPipeline.from_pretrained(f"{M}/sdxl",vae=vae,torch_dtype=DT,variant="fp16",use_safetensors=True)
p.load_lora_weights(f"{M}/sdxl_lightning_4step_lora.safetensors",adapter_name="light")
ok=[]
for f,n in [("line-art-flat-colors-sdxl.safetensors","line"),("araminta_k_painted_illustration.safetensors","paint"),("szn/pytorch_lora_weights.safetensors","szn")]:
    try: p.load_lora_weights(f"{M}/lora/{f}",adapter_name=n); ok.append(n); print("carregou",n,flush=True)
    except Exception as e: print("falhou",n,str(e)[:120],flush=True)
p.scheduler=EulerDiscreteScheduler.from_config(p.scheduler.config,timestep_spacing="trailing")
p.set_progress_bar_config(disable=True)
SUJ=("caricature of a gaunt frontier trapper, very long pointed nose, droopy heavy eyelids, small pale blue eyes, pink skin, red blush cheeks, long black hair, stubble, yellow crooked teeth, brown fur coat, pink sunset, sun rays, blurred background")
NEG="3d render, photo, realistic, anime, text, watermark, deformed eyes"
cfg=[("line",["light","line"],[1.0,0.9],"lineart, flat colors, thin ink outlines, "),
     ("paint",["light","paint"],[1.0,0.9],"painted illustration, ink outlines, "),
     ("szn",["light","szn"],[1.0,0.9],"szn style cartoon illustration, ink outlines, ")]
for nome,ad,w,pre in [c for c in cfg if c[0] in ok]:
    p.set_adapters(ad,adapter_weights=w); t=time.time()
    im=p(prompt=pre+SUJ,negative_prompt=NEG,width=768,height=1344,num_inference_steps=4,guidance_scale=0,generator=torch.Generator().manual_seed(11)).images[0]
    im.save(f"/tmp/claude-0/s/787531288776/scratchpad/est_{nome}.png"); print(nome,f"{time.time()-t:.0f}s",flush=True)
