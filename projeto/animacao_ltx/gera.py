"""gera.py larg alt quadros semente nome... — imagem -> vídeo"""
import torch,time,sys,os,numpy as np,cv2
from diffusers import LTXConditionPipeline,LTXVideoTransformer3DModel,AutoencoderKLLTXVideo,FlowMatchEulerDiscreteScheduler
from diffusers.pipelines.ltx.pipeline_ltx_condition import LTXVideoCondition
from PIL import Image
os.chdir('/tmp/claude-0/s/651813703852/scratchpad/ltx');t=time.time();w,h,n,s=map(int,sys.argv[1:5]);f='m/ltxv-2b-0.9.8-distilled.safetensors';D=torch.bfloat16
tr=LTXVideoTransformer3DModel.from_single_file(f,config='m/cfg',subfolder='transformer',torch_dtype=D).eval()
va=AutoencoderKLLTXVideo.from_single_file(f,config='m/cfg',subfolder='vae',torch_dtype=D).eval()
p=LTXConditionPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained('m/cfg/scheduler'),vae=va,text_encoder=None,tokenizer=None,transformer=tr);p.set_progress_bar_config(disable=True);print('carregou',round(time.time()-t),flush=True)
TS=[1000,993.7,987.5,981.2,975,909.4,725]
def cb(p_,i,ts,k): print('  passo',i,round(time.time()-t),flush=True);return {}
with torch.inference_mode():
    for q in sys.argv[5:]:
        e,m=torch.load(f'i/{q}.pt');z=torch.zeros_like(e);im=Image.open(f'i/{q}.png').convert('RGB').resize((w,h),Image.LANCZOS)
        r=p(conditions=[LTXVideoCondition(image=im,frame_index=0)],prompt_embeds=e,prompt_attention_mask=m,negative_prompt_embeds=z,negative_prompt_attention_mask=m,width=w,height=h,num_frames=n,frame_rate=24,timesteps=TS,guidance_scale=1.,decode_timestep=.05,decode_noise_scale=.025,image_cond_noise_scale=0.,generator=torch.Generator().manual_seed(s),output_type='np',callback_on_step_end=cb).frames[0]
        v=(np.clip(r,0,1)*255).astype(np.uint8)[...,::-1];np.save(f'o/{q}_{s}.npy',v);k=np.linspace(0,n-1,8).astype(int);cv2.imwrite(f'o/{q}_{s}.jpg',np.hstack([v[j] for j in k]));print(q,round(time.time()-t),flush=True)
