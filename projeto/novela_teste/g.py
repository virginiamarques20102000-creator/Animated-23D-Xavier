import torch,time,sys
from diffusers import StableDiffusionXLPipeline,DPMSolverMultistepScheduler
torch.set_num_threads(4);t=time.time()
p=StableDiffusionXLPipeline.from_pretrained('m',torch_dtype=torch.bfloat16,variant='fp16',use_safetensors=True)
p.scheduler=DPMSolverMultistepScheduler.from_config(p.scheduler.config);p.unet.to(memory_format=torch.channels_last);p.vae.enable_tiling()
print('carregou',round(time.time()-t),flush=True)
S='3d animated movie still, stylized cartoon characters, expressive face, big eyes, detailed fabric, warm golden light, soft shadows, shallow depth of field, '
P={'a':S+'elderly brazilian woman, silver hair in a bun, purple dress, pearl necklace, worried, holding an old letter, elegant living room',
'b':S+'young brazilian man with black curly hair and green eyes, yellow polo shirt, shocked face, standing in a luxurious living room, woman in red dress behind him with arms crossed'}
for n,q in P.items():
    im=p(q,negative_prompt='photo, deformed hands, extra fingers, text, watermark, ugly',width=768,height=1344,num_inference_steps=5,guidance_scale=2.,generator=torch.Generator().manual_seed(7)).images[0]
    im.save(n+'.png');print(n,round(time.time()-t),flush=True)
