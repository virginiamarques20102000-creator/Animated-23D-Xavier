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
HOMEM = "caricature of a gaunt italian marathon runner, extremely long pointed nose, droopy eyelids, small pale blue eyes, salmon pink skin, red blush cheeks, black mustache, stubble, khaki legionnaire cap with neck flap"
NEG = "3d render, cgi, photo, realistic, text, letters, watermark, signature, deformed face, deformed eyes, extra fingers, blurry"
CORPO = ", blue running tank top with race bib, black backpack straps"

# nome: (prompt, força, semente, fundo para compor o personagem)
T = {
  "bg_largada": ("painted background, desert marathon start line at morning, red banner arch, colorful flags, crowd of runners with caps and backpacks, black berber tents, rocky mesas, sand", 0.6, 21, None),
  "bg_dunas": ("painted background, endless golden sand dunes of the sahara, bright blue sky, strong sun, no people", 0.6, 22, None),
  "bg_temp": ("painted background, giant wall of a sandstorm swallowing the sahara dunes, dark orange dust clouds, tiny runner, dramatic", 0.6, 23, None),
  "bg_vazio": ("painted background, empty sahara dunes under blinding white sun, heat haze, tiny lonely runner, footprints in the sand", 0.6, 24, None),
  "bg_sant": ("painted background, small abandoned white domed shrine on sand dunes at pink sunset, tiny man walking, footprints", 0.6, 25, None),
  "bg_int": ("painted background, dark interior of an old stone desert shrine, bright doorway, light beam, bats hanging from the dome ceiling", 0.58, 26, None),
  "bg_ceu": ("painted background, deep blue desert sky with small white clouds, strong sun, dune edge at the bottom, no people", 0.55, 27, None),
  "aviao": ("small white propeller airplane with red tail, side view, flat cartoon", 0.45, 28, (90, 150, 220)),
  "bg_por": ("painted background, sahara dunes at purple and orange sunset, long shadows, no people", 0.6, 29, None),
  "bg_noite": ("painted background, sahara dunes at night, full moon, starry sky, glowing clouds on the horizon, blue moonlight, no people", 0.58, 30, None),
  "bg_pegadas": ("painted background, a long line of footprints across sahara dunes to a tiny man far away, blue sky, sun", 0.6, 31, None),
  "bg_oasis": ("painted background, desert oasis with palm trees and water pool, a young nomad girl with blue headscarf and red striped dress, goats, tent, sunny", 0.58, 32, None),
  "bg_mapa": ("old parchment map of the sahara desert, dashed border line, hand drawn dunes, compass rose, no text", 0.55, 33, None),
  "bg_hosp": ("painted background, simple hospital room, pale green walls, window with sunlight, iv drip stand, no people", 0.58, 34, None),
  "m1": (HOMEM + CORPO + ", close-up portrait, confident slight smile, sunny desert morning", 0.5, 41, "bg_largada"),
  "m2": (HOMEM + CORPO + ", running toward the viewer, fists, sunny desert", 0.42, 42, "bg_dunas"),
  "m3": (HOMEM + CORPO + ", close-up, eyes squeezed shut, sand blowing in his face, sandstorm, orange dust", 0.5, 43, "bg_temp"),
  "m4": (HOMEM + CORPO + ", close-up, scared, lost, looking to the side, sweaty, sand on face, blinding sun", 0.5, 44, "bg_vazio"),
  "m5": (HOMEM + CORPO + ", holding a plastic water bottle with yellow liquid, disgusted, sand on face, harsh sun", 0.5, 45, "bg_vazio"),
  "m6": (HOMEM + CORPO + ", holding a dead bat in his hand, eating it, dark shrine interior, warm light", 0.5, 46, "bg_int"),
  "m7": (HOMEM + CORPO + ", both arms raised waving open hands, shouting, looking up at the sky, fingers", 0.45, 47, "bg_ceu"),
  "m8": (HOMEM + CORPO + ", close-up, eyes closed, head down, hopeless, sunset light", 0.5, 48, "bg_por"),
  "m9": (HOMEM + CORPO + ", close-up, determined, night, blue moonlight", 0.5, 49, "bg_noite"),
  "m10": (HOMEM + CORPO + ", close-up, exhausted, relieved, teary smile, sunny oasis", 0.5, 50, "bg_oasis"),
  "m11": ("caricature of a very thin italian man, extremely long pointed nose, droopy eyelids, small pale blue eyes, salmon pink skin, black mustache, short black hair, hospital gown, close-up, faint smile", 0.5, 51, "bg_hosp"),
  "m12": (HOMEM + CORPO + ", close-up portrait, big happy smile, warm sunrise light", 0.5, 52, "bg_largada"),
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
