# Texturas procedurais (cor sRGB .jpg, normal .png, rugosidade .jpg), repetíveis, escala de formiga.
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
N = 1024; OUT = "../cena/assets/tex/"
rng = np.random.default_rng(11)

def ruido(n=N, beta=2.0, sem=None):
    r = np.random.default_rng(sem) if sem is not None else rng
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2; f[0, 0] = 1
    x = np.real(np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) / f ** (beta / 2)))
    return (x - x.mean()) / x.std()
def faixa(x, a, b): return np.clip((x - a) / (b - a), 0, 1)
def normal_de(h, forca):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * forca; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * forca
    n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)
def salva(nome, cor, h=None, forca=4.0, rug=None, alfa=None):
    c8 = (np.clip(cor, 0, 1) * 255).astype(np.uint8)
    if alfa is not None: Image.fromarray(np.dstack([c8, (np.clip(alfa, 0, 1) * 255).astype(np.uint8)])).save(OUT + nome + ".png")
    else: Image.fromarray(c8).save(OUT + nome + ".jpg", quality=93)
    if h is not None: Image.fromarray(normal_de(h, forca)).save(OUT + nome + "_n.png")
    if rug is not None: Image.fromarray((np.clip(rug, 0, 1) * 255).astype(np.uint8)).save(OUT + nome + "_r.jpg", quality=92)
    print(nome)
def mistura(a, b, k): return a * (1 - k[..., None]) + b * k[..., None]
def C(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
Y, X = np.mgrid[0:N, 0:N] / N

def graos(n_graos, rmin, rmax, sem, wrap=True):
    """campo de altura com grãos arredondados (areia/terra) + cor por grão"""
    r = np.random.default_rng(sem); h = np.zeros((N, N)); idc = np.zeros((N, N))
    for i in range(n_graos):
        cx, cy = r.uniform(0, N, 2); rad = r.uniform(rmin, rmax); v = r.uniform(0, 1)
        x0, x1, y0, y1 = int(cx - rad - 1), int(cx + rad + 2), int(cy - rad - 1), int(cy + rad + 2)
        yy, xx = np.mgrid[y0:y1, x0:x1]; d = 1 - ((xx - cx) ** 2 + (yy - cy) ** 2) / rad ** 2
        m = d > 0; hh = np.sqrt(np.clip(d, 0, 1)) * rad * 0.6
        yy %= N; xx %= N
        sel = m & (hh > h[yy, xx]); h[yy[sel], xx[sel]] = hh[sel]; idc[yy[sel], xx[sel]] = v
    return h, idc

# terra do jardim (escala: 1 repetição = 60 mm) — grãos de areia de 0,2–1,2 mm
h, idc = graos(26000, 2.5, 14, 3)
macro = ruido(beta=2.8, sem=4)
base = mistura(C("#7a5236"), C("#9c6b43"), faixa(macro, -1, 1.5))
cor = mistura(base, C("#c8a27a"), faixa(idc, 0.7, 1.0) * 0.8)            # grãos claros
cor = mistura(cor, C("#4a3020"), faixa(idc, 0.0, 0.18) * 0.7)           # grãos escuros
cor = mistura(cor, C("#e9dcc8"), (idc > 0.96) * 0.9)                    # quartzo brilhante
cor *= (0.62 + 0.5 * np.clip(h / 8, 0, 1))[..., None]
salva("terra", cor, h + 0.6 * macro, 0.9, 0.85 - 0.3 * (idc > 0.96))

# barro da câmara do formigueiro (mais liso, alaranjado, com marcas de mandíbula)
macro = ruido(beta=2.4, sem=8); fino = ruido(beta=1.2, sem=9)
marcas = np.sin((X * 40 + 0.6 * ruido(beta=3, sem=10)) * 6.28) * 0.5 + 0.5
hc = macro * 1.2 + fino * 0.35 + marcas * 0.15
cor = mistura(C("#9a5a2e"), C("#c98a50"), faixa(macro, -1.2, 1.4)); cor = mistura(cor, C("#6b3a1c"), faixa(-fino, 0.8, 2.5) * 0.5)
cor *= (0.95 + 0.04 * marcas)[..., None]
salva("barro", cor, hc, 2.0, 0.8 + 0.1 * fino)

# toalha de piquenique xadrez vermelha e branca, trama visível (1 repetição = 40 mm → 2 quadrados de 20 mm)
fios = 160  # fios por repetição
u = (X * fios) % 1; v = (Y * fios) % 1
tramaH = np.sin(u * np.pi) ** 0.6; tramaV = np.sin(v * np.pi) ** 0.6
cruz = ((np.floor(X * fios) + np.floor(Y * fios)) % 2 == 0)
alt = np.where(cruz, tramaH * (0.6 + 0.4 * np.sin(v * np.pi)), tramaV * (0.6 + 0.4 * np.sin(u * np.pi)))
qx = (X * 2) % 1 < 0.5; qy = (Y * 2) % 1 < 0.5
verm = C("#d9272e"); bran = C("#f6f1ea")
k = (qx.astype(float) + qy.astype(float)) / 2          # 0 = branco, .5 = rosado, 1 = vermelho
cor = mistura(np.ones((N, N, 3)) * bran, np.ones((N, N, 3)) * verm, k ** 0.8)
cor *= (0.78 + 0.25 * alt)[..., None]
fiapo = gaussian_filter(rng.standard_normal((N, N)), 1.0); cor *= (1 + 0.05 * fiapo)[..., None]
salva("toalha", cor, alt * 1.5 + 0.3 * fiapo, 2.2, 0.92 - 0.05 * alt)

# biscoito de chocolate (topo): relevo de florzinhas e pontinhos, assado, migalhas
r = np.hypot(X - 0.5, Y - 0.5); a = np.arctan2(Y - 0.5, X - 0.5)
rel = 0.6 * (np.abs(np.sin(a * 6)) * (np.abs(r - 0.3) < 0.04)) + 0.8 * ((np.abs(r - 0.42) < 0.015))
rel += 0.8 * ((r < 0.18) & (np.abs(np.sin(a * 4) * np.cos(r * 60)) > 0.6))
for kk in range(12):                                                   # furinhos
    aa = kk / 12 * 6.283 + 0.26; rel -= 0.7 * (np.hypot(X - 0.5 - 0.36 * np.cos(aa), Y - 0.5 - 0.36 * np.sin(aa)) < 0.012)
rel = gaussian_filter(rel.astype(float), 2.0) + 0.25 * ruido(beta=1.6, sem=12) + 0.4 * ruido(beta=3, sem=13)
cor = mistura(C("#3a1d10"), C("#5a2f19"), faixa(ruido(beta=2.5, sem=14), -1.5, 1.5)); cor *= (0.8 + 0.3 * faixa(rel, -0.5, 1.2))[..., None]
salva("biscoito", cor, rel, 3.0, 0.72 - 0.1 * faixa(rel, 0, 1))

# recheio (creme de baunilha, levemente poroso)
p = ruido(beta=1.3, sem=15); cor = mistura(np.ones((N, N, 3)) * C("#f7efdd"), np.ones((N, N, 3)) * C("#ebdcbc"), faixa(p, -1, 2) * 0.6)
salva("creme", cor, p * 0.4 + 0.3 * ruido(beta=2.5, sem=16), 1.4, 0.55 + 0.1 * p)

# folha verde com nervuras (alfa recortado), vista de cima; nervura central no eixo y
xx = (X - 0.5) * 2; yy = Y
borda = np.abs(xx) < np.sin(np.clip(yy, 0, 1) * np.pi) ** 0.8 * 0.92 * (1 + 0.04 * np.sin(yy * 70))
nerv = np.exp(-(xx / 0.012) ** 2) * 1.0
for kk in range(1, 12):
    yk = kk / 12
    lado = np.abs(np.abs(xx) * 0.55 - (yy - yk)) ; nerv += np.exp(-(lado / 0.006) ** 2) * (yy > yk) * 0.6 * (np.abs(xx) < 0.85)
nerv = np.clip(nerv, 0, 1); var = ruido(beta=2.2, sem=17)
cor = mistura(C("#3f9a2b"), C("#7fcf3c"), faixa(var, -1.5, 1.5)); cor = mistura(cor, C("#c9ef7a"), nerv * 0.7)
cor *= (0.9 + 0.15 * (1 - np.abs(xx)))[..., None]
salva("folha", cor, -nerv * 1.0 + 0.2 * var, 2.5, 0.55 + 0.1 * var, alfa=gaussian_filter(borda.astype(float), 1.0))

# pétala genérica (branca → tingida no JS), veios finos, alfa
xx = (X - 0.5) * 2; yy = Y
forma = np.abs(xx) < (np.sin(np.clip(yy, 0, 1) * np.pi * 0.9 + 0.15) ** 0.7) * (0.55 + 0.45 * yy) * (1 - 0.15 * (np.abs(np.sin(yy * 3.14)) < 0.2) * (yy > 0.9))
veio = 0.5 + 0.5 * np.sin(xx * 60 + 4 * ruido(beta=3, sem=18) * 0.3)
cor = np.ones((N, N, 3)) * (0.86 + 0.12 * veio[..., None]) * (0.85 + 0.15 * yy[..., None])
salva("petala", cor, veio * 0.5, 1.5, 0.6 + 0.0 * veio, alfa=gaussian_filter(forma.astype(float), 1.2))

# lâmina de grama (tira vertical com nervuras e pontinhos) — sem alfa, a forma vem da geometria
var = ruido(beta=2.0, sem=19)
nerv = 0.5 + 0.5 * np.cos((X - 0.5) * 2 * np.pi * 9)
cor = mistura(C("#3f8f2a"), C("#8fd14a"), faixa(Y, 0, 1) * 0.7 + 0.15 * faixa(var, -1, 2))
cor *= (0.82 + 0.2 * nerv)[..., None]; cor = mistura(cor, C("#c2e06a"), np.exp(-((X - 0.5) / 0.03) ** 2) * 0.5)
salva("grama", cor, nerv * 0.6 + 0.2 * var, 2.0, 0.5 + 0.1 * nerv)
