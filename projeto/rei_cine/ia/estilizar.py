# img2img + estilo da referência (IP-Adapter só no bloco de estilo). Uso: python3 estilizar.py entrada.png saida.png "prompt" forca seed
import torch, sys, os, glob, numpy as np
from PIL import Image, ImageFilter
from diffusers import StableDiffusionXLImg2ImgPipeline, EulerDiscreteScheduler, AutoencoderKL
from transformers import CLIPVisionModelWithProjection
torch.set_num_threads(4)
M = "/home/user/modelos"; DT = torch.bfloat16; AQUI = os.path.dirname(os.path.abspath(__file__))
ESTILO = "flat 2d animation still, bold black ink outlines, fine ink hatching texture, flat colors, cinematic lighting, "
NEG = "3d render, photo, realistic, text, letters, watermark, deformed, extra fingers, blurry"
vae = AutoencoderKL.from_pretrained(f"{M}/vaefix", torch_dtype=DT)
enc = CLIPVisionModelWithProjection.from_pretrained(f"{M}/ipadapter/models/image_encoder", torch_dtype=DT)
p = StableDiffusionXLImg2ImgPipeline.from_pretrained(f"{M}/sdxl", vae=vae, image_encoder=enc, torch_dtype=DT, variant="fp16", use_safetensors=True)
p.load_ip_adapter(f"{M}/ipadapter", subfolder="sdxl_models", weight_name="ip-adapter-plus_sdxl_vit-h.safetensors")
p.set_ip_adapter_scale({"up": {"block_0": [0.0, float(os.environ.get("ESTILO", "1.0")), 0.0]}})
p.load_lora_weights(f"{M}/sdxl_lightning_4step_lora.safetensors", adapter_name="light")
p.load_lora_weights(f"{M}/lora/line-art-flat-colors-sdxl.safetensors", adapter_name="line")
p.set_adapters(["light", "line"], adapter_weights=[1.0, float(os.environ.get("LINHA", "0.6"))])
p.scheduler = EulerDiscreteScheduler.from_config(p.scheduler.config, timestep_spacing="trailing")
p.set_progress_bar_config(disable=True)
REFS = [Image.open(f).convert("RGB") for f in sorted(glob.glob(os.path.join(AQUI, "..", "estilo", "*.png")))]
def rodar(src, prompt, forca, seed):
    w, h = src.size; k = (1.05e6 / (w * h)) ** 0.5; tw, th = int(w * k) // 8 * 8, int(h * k) // 8 * 8
    x = src.convert("RGB").resize((tw, th), Image.LANCZOS)
    o = p(prompt=ESTILO + prompt, negative_prompt=NEG, image=x, strength=forca, num_inference_steps=int(np.ceil(4 / forca)), guidance_scale=0,
          ip_adapter_image=[REFS], generator=torch.Generator().manual_seed(seed)).images[0]
    return o.resize((w, h), Image.LANCZOS)
if __name__ == "__main__":
    a = sys.argv[1:]
    rodar(Image.open(a[0]), a[2], float(a[3]), int(a[4])).save(a[1])
