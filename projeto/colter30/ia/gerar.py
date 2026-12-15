# Gera imagens com SDXL + LoRA Lightning (4 passos) na CPU.
import torch, time, sys, json
from diffusers import StableDiffusionXLPipeline, StableDiffusionXLImg2ImgPipeline, StableDiffusionXLInpaintPipeline, EulerDiscreteScheduler, AutoencoderKL
torch.set_num_threads(4)
M="/home/user/modelos"
DT=torch.bfloat16
_p={}
def pipe():
    if "t" not in _p:
        vae=AutoencoderKL.from_pretrained(f"{M}/vaefix",torch_dtype=DT)
        p=StableDiffusionXLPipeline.from_pretrained(f"{M}/sdxl",vae=vae,torch_dtype=DT,variant="fp16",use_safetensors=True)
        p.load_lora_weights(f"{M}/sdxl_lightning_4step_lora.safetensors"); p.fuse_lora()
        p.scheduler=EulerDiscreteScheduler.from_config(p.scheduler.config,timestep_spacing="trailing")
        p.set_progress_bar_config(disable=True)
        _p["t"]=p
    return _p["t"]
def _load(cls):
    vae=AutoencoderKL.from_pretrained(f"{M}/vaefix",torch_dtype=DT)
    p=cls.from_pretrained(f"{M}/sdxl",vae=vae,torch_dtype=DT,variant="fp16",use_safetensors=True)
    p.load_lora_weights(f"{M}/sdxl_lightning_4step_lora.safetensors"); p.fuse_lora(); p.unload_lora_weights()
    p.scheduler=EulerDiscreteScheduler.from_config(p.scheduler.config,timestep_spacing="trailing")
    p.set_progress_bar_config(disable=True); return p
def i2i():
    if "i" not in _p: _p["i"]=_load(StableDiffusionXLImg2ImgPipeline)
    return _p["i"]
def inp():
    if "n" not in _p: _p["n"]=_load(StableDiffusionXLInpaintPipeline)
    return _p["n"]
ESTILO=("2d animated cartoon still, flat cel colors, thin black ink outlines with hand-drawn line hatching, "
        "editorial comic illustration style, exaggerated caricature, painted soft background with depth of field, cinematic lighting")
NEG="3d render, cgi, photo, photorealistic, anime, chibi, blurry face, deformed, extra fingers, text, watermark, logo, signature, frame"
def gen(prompt,out,w=768,h=1344,seed=1,steps=4):
    t=time.time()
    g=torch.Generator().manual_seed(seed)
    im=pipe()(prompt=prompt+", "+ESTILO,negative_prompt=NEG,width=w,height=h,num_inference_steps=steps,guidance_scale=0,generator=g).images[0]
    im.save(out); print(out,f"{time.time()-t:.0f}s",flush=True); return im
if __name__=="__main__":
    gen(sys.argv[1],sys.argv[2],seed=int(sys.argv[3]) if len(sys.argv)>3 else 1)
