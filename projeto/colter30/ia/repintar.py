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
HOMEM = "caricature of a gaunt frontier trapper, extremely long pointed nose, droopy eyelids, small pale blue eyes, salmon pink skin, red blush cheeks, long black jagged hair, stubble, black mustache"
NEG = "3d render, cgi, photo, realistic, text, letters, watermark, signature, deformed face, deformed eyes, extra fingers, blurry"

# nome: (prompt, força, semente, fundo para compor o personagem)
T = {
  "bg_sol": ("painted background, prairie meadow at pink sunset, low sun, distant purple hills, haze, tall grass, trees, no people", 0.6, 21, None),
  "bg_flo": ("painted background, sunny forest, tall trees with pink trunks, green leaves, sun rays, purple bushes, grass, no people", 0.6, 22, None),
  "bg_chao": ("painted forest floor, dirt, grass, thorny branches, drops of blood, side view, no people", 0.55, 23, None),
  "bg_rio": ("painted background, river at night, full moon, dark pine forest on far bank, dark blue water, stars, no people", 0.55, 24, None),
  "tr_rio": ("dark driftwood logs, moonlit edges, bark texture", 0.5, 25, (28, 38, 80)),
  "bg_plan": ("painted background, wide golden prairie at dawn, distant mountains, small wooden fort far away, sun rising, no people", 0.6, 26, None),
  "bg_forte": ("painted background, wooden palisade wall of a frontier fort, warm sunrise light, no people", 0.55, 27, None),
  "c1": (HOMEM + ", wearing buckskin shirt and dark fur shoulders, wrists tied with rope, sunset backlight", 0.5, 31, "bg_sol"),
  "c2": (HOMEM + ", close-up portrait, buckskin shirt, warm sunset light", 0.5, 32, "bg_sol"),
  "c3": ("bare legs running, bare feet, torn pale trousers, scratches, side view, cartoon", 0.42, 33, "bg_flo"),
  "c4": (HOMEM + ", shirtless, running toward the viewer, scratches on chest, fists", 0.42, 34, "bg_flo"),
  "c5": (HOMEM + ", shirtless, close-up, panting, blood dripping from nose", 0.5, 35, "bg_flo"),
  "c6": (HOMEM + ", shirtless, close-up, scared, looking to the side, blood from nose", 0.5, 35, "bg_flo"),
  "c7": (HOMEM + ", shirtless, angry, gritting teeth, holding a wooden spear with both hands, fingers", 0.5, 37, "bg_flo"),
  "c8": (HOMEM + ", wet hair, head in dark river water at night, moonlight", 0.5, 38, "bg_rio"),
  "c10": (HOMEM + ", shirtless, exhausted, close-up, warm sunrise light", 0.5, 40, "bg_forte"),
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
