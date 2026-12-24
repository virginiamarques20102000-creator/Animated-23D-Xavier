import torch,sys,time,json
from diffusers import StableDiffusionXLPipeline,EulerDiscreteScheduler,AutoencoderKL
torch.set_num_threads(4)
def pipe(gn=.8,tt=.5,cls=StableDiffusionXLPipeline):
    p=cls.from_pretrained('sdxl',vae=AutoencoderKL.from_pretrained('vae',torch_dtype=torch.bfloat16),torch_dtype=torch.bfloat16,variant='fp16',use_safetensors=True)
    p.scheduler=EulerDiscreteScheduler.from_config(p.scheduler.config,timestep_spacing='trailing')
    p.load_lora_weights('lora/sdxl_lightning_8step_lora.safetensors',adapter_name='l');p.load_lora_weights('lora/gn/Graphic_Novel_Illustration-000007.safetensors',adapter_name='gn');p.load_lora_weights('lora/tt/pytorch_lora_weights.safetensors',adapter_name='tt')
    p.set_adapters(['l','gn','tt'],[1.0,gn,tt]);p.unet.to(memory_format=torch.channels_last);p.set_progress_bar_config(disable=True);return p
