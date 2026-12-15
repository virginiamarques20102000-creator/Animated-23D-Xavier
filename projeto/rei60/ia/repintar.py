# Repinta as camadas desenhadas por código com SDXL + Lightning (4 passos) + LoRA de traço de nanquim e cor chapada.
# Uso: python3 repintar.py <regex das camadas>   (saída em ../cena/ia/)
import torch, time, sys, re, os
import numpy as np
from PIL import Image, ImageFilter
from diffusers import StableDiffusionXLImg2ImgPipeline, EulerDiscreteScheduler, AutoencoderKL
torch.set_num_threads(4)
M = "/home/user/modelos"; DT = torch.bfloat16
AQUI = os.path.dirname(os.path.abspath(__file__))
CAM = os.path.join(AQUI, "..", "camadas"); OUT = os.path.join(AQUI, "..", "cena", "ia")
os.makedirs(OUT, exist_ok=True)

ESTILO = "lineart, flat colors, thin black ink outlines, ink hatching, 2d cartoon illustration, "
REI = "caricature of young king, very long pointed nose, droopy eyelids, small blue eyes, ginger hair, thin mustache, steel armor, red sash"
NEG = "3d render, cgi, photo, realistic, text, letters, watermark, signature, deformed face, deformed eyes, extra fingers, blurry"

# nome: (prompt, força, semente, fundo para compor o personagem)
T = {
  "bg_lisboa": ("painted background, medieval lisbon castle on a hill over the river at sunrise, white houses, galleons, golden light", 0.6, 21, None),
  "bg_trono": ("painted background, gothic royal throne room, golden throne, red carpet, banners, light rays from tall windows, no people", 0.58, 22, None),
  "bg_coroacao": ("painted background, gothic throne room, tiny child king on a huge golden throne, big crown, nobles bowing, light rays", 0.55, 23, None),
  "bg_conselho": ("painted background, dark council chamber, old noblemen in robes pleading, table with map, candles, window light", 0.55, 24, None),
  "bg_exercito": ("painted background, renaissance portuguese army in rows, pikes, white banners, dusty field at dawn", 0.58, 25, None),
  "bg_frota": ("painted background, fleet of renaissance galleons with red crosses on sails, ocean at sunset, dramatic sky", 0.58, 26, None),
  "bg_campo": ("painted background, desert battlefield, two distant armies facing each other, scorching white sun, heat haze", 0.6, 27, None),
  "bg_canhoes": ("painted background, renaissance bronze cannons on sand, soldiers, gun smoke, desert battle, harsh sun", 0.58, 28, None),
  "bg_ruina": ("painted background, aftermath of a desert battle, broken spears, fallen banners, fires, black smoke, blood red sky", 0.6, 29, None),
  "bg_coroa": ("painted background, golden royal crown and steel helmet lying in the sand, desert at dusk, smoke, stars", 0.55, 30, None),
  "bg_povo": ("painted background, crowd of grieving people in dark clothes on a grey beach, looking at the sea, overcast", 0.58, 31, None),
  "bg_nevoa": ("painted background, empty beach at dawn covered in thick fog, calm sea, soft light, mysterious", 0.6, 32, None),
  "r1": (REI + ", golden crown, close-up portrait, throne room", 0.5, 41, "bg_trono"),
  "r2": (REI + ", golden crown, close-up, ambitious stare, golden glow", 0.5, 42, "bg_trono"),
  "r3": ("raising a sword, shouting, " + REI + ", red cape, army behind", 0.48, 43, "bg_exercito"),
  "r4": ("sweating, squinting, " + REI + ", close-up, harsh desert sun", 0.5, 44, "bg_campo"),
  "r5": ("wounded, bloody, dirty face, shocked, " + REI + ", close-up, fire and smoke", 0.5, 45, "bg_ruina"),
  "r6": ("wounded, dirty face, defiant, " + REI + ", close-up, fire and smoke", 0.5, 46, "bg_ruina"),
}

_p = {}
def pipe():
    if "p" not in _p:
        vae = AutoencoderKL.from_pretrained(f"{M}/vaefix", torch_dtype=DT)
        p = StableDiffusionXLImg2ImgPipeline.from_pretrained(f"{M}/sdxl", vae=vae, torch_dtype=DT, variant="fp16", use_safetensors=True)
        p.load_lora_weights(f"{M}/sdxl_lightning_4step_lora.safetensors", adapter_name="light")
        p.load_lora_weights(f"{M}/lora/line-art-flat-colors-sdxl.safetensors", adapter_name="line")
        p.set_adapters(["light", "line"], adapter_weights=[1.0, 0.9])
        p.scheduler = EulerDiscreteScheduler.from_config(p.scheduler.config, timestep_spacing="trailing")
        p.set_progress_bar_config(disable=True)
        _p["p"] = p
    return _p["p"]

def tam(w, h, alvo=1.05e6):
    k = (alvo / (w * h)) ** 0.5
    return max(512, int(w * k) // 8 * 8), max(512, int(h * k) // 8 * 8)

def ia(img, prompt, forca, semente):
    w, h = img.size; tw, th = tam(w, h)
    x = img.convert("RGB").resize((tw, th), Image.LANCZOS)
    passos = int(np.ceil(4 / forca))
    o = pipe()(prompt=ESTILO + prompt, negative_prompt=NEG, image=x, strength=forca, num_inference_steps=passos,
               guidance_scale=0, generator=torch.Generator().manual_seed(semente)).images[0]
    o = o.resize((w, h), Image.LANCZOS)
    return o.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))

def config(nome):
    if nome in T: return T[nome]
    return T[re.sub(r"_[a-z0-9]+$", "", nome)]

def fazer(nome):
    t0 = time.time()
    src = Image.open(f"{CAM}/{nome}.png").convert("RGBA")
    prompt, forca, semente, fundo = config(nome)
    if nome.startswith("bg_"):
        ia(src, prompt, forca, semente).save(f"{OUT}/{nome}.png")
    else:
        # compõe o personagem sobre o cenário da cena (para a IA ver a luz certa), recorta, repinta e volta ao recorte do código
        if isinstance(fundo, tuple):
            base = Image.new("RGBA", src.size, fundo + (255,))
        else:
            b = Image.open(f"{CAM}/{fundo}.png").convert("RGBA")
            base = b.crop(((b.width - src.width) // 2, (b.height - src.height) // 2, (b.width + src.width) // 2, (b.height + src.height) // 2)).resize(src.size)
        base.alpha_composite(src)
        a = np.array(src)[:, :, 3]
        ys, xs = np.nonzero(a > 8)
        m = 48
        x0, y0 = max(0, xs.min() - m), max(0, ys.min() - m); x1, y1 = min(src.width, xs.max() + m), min(src.height, ys.max() + m)
        rep = ia(base.crop((x0, y0, x1, y1)), prompt, forca, semente)
        out = Image.new("RGBA", src.size, (0, 0, 0, 0))
        out.paste(rep.convert("RGBA"), (x0, y0))
        alfa = Image.fromarray(a).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.6))
        out.putalpha(alfa)
        out.save(f"{OUT}/{nome}.png")
    print(nome, f"{time.time() - t0:.0f}s", flush=True)

if __name__ == "__main__":
    rx = re.compile(sys.argv[1] if len(sys.argv) > 1 else ".")
    nomes = sorted([f[:-4] for f in os.listdir(CAM) if f.endswith(".png") and rx.search(f[:-4])], key=lambda n: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", n)])
    for n in nomes:
        if len(sys.argv) > 2 and sys.argv[2] == "pular" and os.path.exists(f"{OUT}/{n}.png"): continue
        fazer(n)
