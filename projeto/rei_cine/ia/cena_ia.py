# Gera cenas completas (personagem + cenário + ângulo) com SDXL + Lightning + LoRA de traço, direto do texto.
# Uso: python3 cena_ia.py <arquivo.json> [regex]   -> ../cenas/<nome>.png
import torch, json, sys, re, os, time
from diffusers import StableDiffusionXLPipeline, EulerDiscreteScheduler, AutoencoderKL
from transformers import CLIPVisionModelWithProjection
from PIL import Image
import glob
torch.set_num_threads(4)
M = "/home/user/modelos"; DT = torch.bfloat16
AQUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(AQUI, "..", "cenas"); os.makedirs(OUT, exist_ok=True)
ESTILO = "flat 2d animation still, bold black ink outlines, fine ink hatching texture, flat bright colors, cinematic lighting, "
NEG = "shirtless, bare chest, naked, nude, muscles, fur coat, duplicate face, two heads, two faces, 3d render, photo, realistic, text, letters, watermark, signature, deformed, extra fingers, blurry, frame, border"
vae = AutoencoderKL.from_pretrained(f"{M}/vaefix", torch_dtype=DT)
enc = CLIPVisionModelWithProjection.from_pretrained(f"{M}/ipadapter/models/image_encoder", torch_dtype=DT)
p = StableDiffusionXLPipeline.from_pretrained(f"{M}/sdxl", vae=vae, image_encoder=enc, torch_dtype=DT, variant="fp16", use_safetensors=True)
p.load_ip_adapter(f"{M}/ipadapter", subfolder="sdxl_models", weight_name="ip-adapter-plus_sdxl_vit-h.safetensors")
FORCA = float(os.environ.get("ESTILO", "1.0"))
p.set_ip_adapter_scale({"up": {"block_0": [0.0, FORCA, 0.0]}})  # só o estilo (InstantStyle)
REFS = [Image.open(f).convert("RGB") for f in sorted(glob.glob(os.path.join(AQUI, "..", "estilo", "*.png")))]
p.load_lora_weights(f"{M}/sdxl_lightning_4step_lora.safetensors", adapter_name="light")
p.load_lora_weights(f"{M}/lora/line-art-flat-colors-sdxl.safetensors", adapter_name="line")
p.set_adapters(["light", "line"], adapter_weights=[1.0, float(os.environ.get("LINHA", "0.75"))])
p.scheduler = EulerDiscreteScheduler.from_config(p.scheduler.config, timestep_spacing="trailing")
p.set_progress_bar_config(disable=True)
cenas = json.load(open(sys.argv[1])); rx = re.compile(sys.argv[2] if len(sys.argv) > 2 else ".")
for c in cenas:
    if not rx.search(c["nome"]): continue
    t0 = time.time()
    p.set_ip_adapter_scale({"up": {"block_0": [0.0, c.get("estilo", FORCA), 0.0]}})
    img = p(prompt=ESTILO + c["prompt"], negative_prompt=NEG, width=c.get("w", 768), height=c.get("h", 1344), num_inference_steps=4, guidance_scale=0,
            ip_adapter_image=[REFS], generator=torch.Generator().manual_seed(c.get("seed", 1))).images[0]
    img.save(f"{OUT}/{c['nome']}{os.environ.get('SUF', '')}.png"); print(c["nome"], f"{time.time()-t0:.0f}s", flush=True)
