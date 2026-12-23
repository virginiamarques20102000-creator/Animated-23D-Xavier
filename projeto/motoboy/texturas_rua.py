"""Texturas extras do cenário (mato, copa, comércio de rua, retrovisor), compostas das fotos CC0. Uso: python3 texturas_rua.py <amb/p>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
P = sys.argv[1]; O = "cena/real/"; rg = np.random.default_rng(8)
ab = lambda n, s=512: Image.open(f"{P}/{n}.jpg").convert("RGB").resize((s, s), Image.LANCZOS)
def tom(im, m, sat=1.0):
    a = np.asarray(im, float) / 255; g = a.mean(2, keepdims=True); a = g + (a - g) * sat; return Image.fromarray((np.clip(a * np.array(m), 0, 1) * 255).astype("uint8"))
tom(ab("grass@Grass004", 256), (.95, .95, .85), .75).save(O + "grama.jpg", quality=86)
# copa: tufos de foto de mato recortados em folhas, com sombra embaixo
N = 256; c = Image.new("RGBA", (N, N)); g = ab("grass@Grass001", N)
for i in range(520):
    k = i / 520; a = rg.random() * 6.283; r = (rg.random() ** .55) * 112 * (1 - .12 * k); x = 128 + r * np.cos(a); y = 128 + r * np.sin(a) * .9; s = rg.uniform(8, 17); t = rg.random() * 3.14
    m = Image.new("L", (N, N)); ImageDraw.Draw(m).polygon([(x + s * np.cos(t), y + s * np.sin(t)), (x + s * .42 * np.cos(t + 1.57), y + s * .42 * np.sin(t + 1.57)), (x - s * np.cos(t), y - s * np.sin(t)), (x + s * .42 * np.cos(t - 1.57), y + s * .42 * np.sin(t - 1.57))], fill=255)
    luz = (.42 + .75 * k) * (1.12 - .45 * y / N) * rg.uniform(.8, 1.15); c.paste(tom(g, (luz * .92, luz, luz * .72), .8), (0, 0), m)
c.save(O + "copa.png")
# comércio: três portas (de enrolar fechada, de enrolar meio aberta, entrada do prédio) sobre reboco/azulejo
W, H = 1024, 360; base = Image.new("RGB", (W, H))
for i, n in enumerate(["reboco_b", "piso", "concreto"]):
    base.paste(Image.open(O + n + ".jpg").convert("RGB").resize((342, 360)), (i * 341, 0))
zi = Image.open(O + "zinco.jpg").convert("RGB").resize((512, 512)).rotate(90)
def porta(x, w, y0, cor, aberta=0):
    d = ImageDraw.Draw(base); d.rectangle([x - 7, y0 - 7, x + w + 7, H], fill=(70, 68, 66)); d.rectangle([x, y0, x + w, H], fill=(24, 24, 26)); h = int((H - y0) * (1 - aberta)); base.paste(tom(zi.resize((w, 256)).crop((0, 0, w, min(256, h))).resize((w, h)), cor, .5), (x, y0))
    if aberta:
        for j in range(7): xx = x + 8 + j * (w - 30) // 7; yy = H - 60 - int(rg.random() * 25); d.rectangle([xx, yy, xx + 22, H - 8], fill=tuple(int(v) for v in (90 + 50 * rg.random() + rg.integers(-22, 22, 3))))
porta(40, 250, 95, (.95, .97, 1.0)); porta(372, 270, 95, (.75, .9, .8), .55); pt = Image.open(O + "porta.jpg").convert("RGB").resize((120, 235)); base.paste(pt, (735, 125)); porta(890, 120, 95, (1, .85, .75))
a = np.asarray(base, float) / 255; yy = np.linspace(0, 1, H)[:, None, None]; suj = np.asarray(Image.fromarray((rg.random((12, 40)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC), float)[..., None] / 255
a = a * (1 - .4 * np.clip(yy - .72, 0, 1) / .28 * suj) * (.85 + .25 * suj); a[60:80] *= .55; Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.SHARPEN).save(O + "loja.jpg", quality=86)
sh = Image.new("RGB", (900, 370), (90, 90, 90)); [sh.paste(q.convert("RGB").resize(z), p) for q, p, z in ((Image.open(O + "loja.jpg"), (0, 0), (900, 316)),)]; sh.save("/tmp/claude-0/s/130717451166/scratchpad/lj.jpg"); q = Image.new("RGB", (560, 260), (190, 200, 205)); q.paste(c, (0, 0), c); q.paste(Image.open(O + "grama.jpg"), (290, 0)); q.save("/tmp/claude-0/s/130717451166/scratchpad/cp.jpg")
