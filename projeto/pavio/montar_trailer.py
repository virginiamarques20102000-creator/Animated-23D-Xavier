"""Junta os quadros do trailer: repete os da lembrança (12 qps), preto nos cortes, título, cor nostálgica e grão.
uso: montar_trailer.py PASTA som.wav saida.mp4 FONTE.ttf"""
import sys, os, subprocess, re, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, zoom
q, som, saida, fonte = sys.argv[1:5]; W, H, FPS = 1080, 1920, 24
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "trailer.py")).read(); CORTES = eval(re.search(r"^CORTES = (\[.*?\]);", src, re.M).group(1)); FIM = 40.75; MEM = ("mem1", "mem2", "sombra", "f_mem")
rg = np.random.default_rng(3); GR = [gaussian_filter(rg.standard_normal((H // 2, W // 2)), .55).astype(np.float32) for _ in range(12)]; GR = [np.asarray(Image.fromarray(g).resize((W, H), 2)) for g in GR]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); rr = np.hypot((xx / W - .5) * 1.0, (yy / H - .5) * 1.15)
vig_p = 1 - .55 * np.clip(rr - .30, 0, 1) ** 1.3; vig_m = 1 - 1.25 * np.clip(rr - .26, 0, 1) ** 1.25
def cv(p): p = np.array(p); return np.interp(np.arange(256) / 255, p[:, 0], p[:, 1]).astype(np.float32)
PRES = [cv([(0, .060), (.08, .150), (.30, .405), (1, .99)]), cv([(0, .058), (.08, .147), (.30, .392), (1, .975)]), cv([(0, .084), (.08, .186), (.30, .412), (1, .93)])]
LEMB = [cv([(0, .105), (.10, .200), (.40, .52), (1, .99)]), cv([(0, .078), (.10, .160), (.40, .455), (1, .93)]), cv([(0, .066), (.10, .125), (.40, .345), (1, .74)])]
F = ImageFont.truetype(fonte, 210)
def titulo(t):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); s = "PAVIO"; esp = 26 + 8 * t; ws = [d.textlength(c, font=F) for c in s]; x = (W - sum(ws) - esp * 4) / 2
    for c, w in zip(s, ws): d.text((x, 820), c, font=F, fill=255); x += w + esp
    a = np.asarray(im, np.float32) / 255; g = gaussian_filter(np.asarray(im.resize((W // 4, H // 4)), np.float32) / 255, 9); g = np.asarray(Image.fromarray(g).resize((W, H), 2)); fl = 1 + .10 * np.sin(t * 23) + .07 * np.sin(t * 37 + 1)
    k = np.clip(t / .35, 0, 1) * np.clip((2.15 - t) / .22, 0, 1); lum = np.clip((yy - 800) / 330, 0, 1); base = np.stack([1.0 - .10 * lum, .80 - .32 * lum, .52 - .36 * lum], 2)
    return (a[..., None] * base * fl + g[..., None] * np.array([1.0, .42, .12]) * .75 * fl) * k
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", som, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-vf", "scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", "-shortest", saida], stdin=subprocess.PIPE)
ult = None; faltou = []
a0, b0 = (int(x) for x in os.environ.get("FAIXA", f"0-{int(FIM * FPS)}").split("-"))
for i in range(a0, b0):
    T = i / FPS; nome, t0 = [c for c in CORTES if c[1] <= T + 1e-6][-1]; mem = nome in MEM; t = T - t0; f = f"{q}/{i:05d}.png"
    if nome == "preto": x = np.zeros((H, W, 3), np.float32) + np.array([.012, .011, .016]); x = x + (titulo(T - 33.8) if 33.8 <= T < 36 else 0)
    else:
        g = i
        if mem and g % 2: g = g - 1 if (g - 1) / FPS >= t0 - 1e-6 else g + 1
        f = f"{q}/{g:05d}.png"
        if os.path.exists(f): im = Image.open(f).convert("RGB")
        else: faltou.append(i); im = ult or Image.new("RGB", (540, 960))
        ult = im; k = i // 2; esc = 1.02 if mem else 1.0; big = im.resize((int(W * esc), int(H * esc)), Image.LANCZOS)
        if mem: dx, dy = (int(10 + 5 * np.sin(k * 1.9)), int(18 + 7 * np.sin(k * 1.3) + 5 * np.sin(k * 2.9))); big = big.crop((dx, dy, dx + W, dy + H))  # janela do projetor tremendo
        else: big = big.filter(ImageFilter.UnsharpMask(2.2, 55, 2))
        x = np.asarray(big, np.float32) / 255
        sm = np.asarray(big.resize((W // 8, H // 8), Image.BOX), np.float32) / 255; hi = np.clip(sm - .52, 0, 1) * 2; gl = np.stack([gaussian_filter(hi[..., c], 6 if not mem else 9) for c in range(3)], 2) * np.array([1.0, .72, .48]); gl = np.stack([np.asarray(Image.fromarray(gl[..., c].astype(np.float32)).resize((W, H), 2)) for c in range(3)], 2)
        x = 1 - (1 - x) * (1 - np.clip(gl * (.75 if mem else .55), 0, 1)); u = (np.clip(x, 0, 1) * 255).astype(np.uint8)
        m = 0 if not mem else (1 if nome != "sombra" else float(np.clip(1 - (t - 1.0) / 2.4, 0, 1))); x = np.stack([LEMB[c][u[..., c]] * m + PRES[c][u[..., c]] * (1 - m) for c in range(3)], 2)
        x *= (vig_m * m + vig_p * (1 - m))[..., None]
        if mem:  # luz vazando, oscilação e riscos do filme
            lz = np.exp(-((xx / W - 1.05 - .12 * np.sin(T * 1.7)) / .28) ** 2) * (.5 + .5 * np.sin(T * 2.3)) * .22 * m; x += lz[..., None] * np.array([1, .42, .10]); x *= 1 + .035 * np.sin(k * 2.4) + .02 * np.sin(k * 5.1); r2 = np.random.default_rng(k)
            for _ in range(r2.integers(0, 3)): cx, w_ = r2.integers(40, W - 40), r2.integers(1, 3); x[:, cx:cx + w_] += .07
            for _ in range(r2.integers(1, 5)): cx, cy, s = r2.integers(20, W - 20), r2.integers(20, H - 20), r2.integers(2, 6); x[cy:cy + s, cx:cx + s] *= .35
        if nome != "frio" and t < 1 / FPS and nome.startswith("f_"): x = x * 1.5 + .06  # clarão nos cortes rápidos
        if nome == "fim": x *= min(1, t / .5)
    n = GR[int(rg.integers(12))]; n = n[::-1] if rg.random() < .5 else n; x = x + n[..., None] * (.030 if mem else .017)
    p.stdin.write((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("faltaram", len(faltou), faltou[:10])
