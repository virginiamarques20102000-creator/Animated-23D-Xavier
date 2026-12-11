# Texturas PBR procedurais e repetíveis (cor sRGB .jpg, normal .png, rugosidade .jpg), 1024 px.
import numpy as np
from PIL import Image
N = 1024; OUT = "../cena/assets/tex/"
rng = np.random.default_rng(5)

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
def salva(nome, cor, h=None, forca=4.0, rug=None):
    Image.fromarray((np.clip(cor, 0, 1) * 255).astype(np.uint8)).save(OUT + nome + ".jpg", quality=92)
    if h is not None: Image.fromarray(normal_de(h, forca)).save(OUT + nome + "_n.png")
    if rug is not None: Image.fromarray((np.clip(rug, 0, 1) * 255).astype(np.uint8)).save(OUT + nome + "_r.jpg", quality=92)
    print(nome)
def mistura(a, b, k): return a * (1 - k[..., None]) + b * k[..., None]
def C(h): h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
Y, X = np.mgrid[0:N, 0:N] / N

# grama: lâminas finas, falhas de terra, variação grande
lam = np.zeros((N, N))
for i in range(26000):
    x, y = rng.integers(0, N, 2); L = rng.integers(6, 22); ang = rng.normal(0, 0.5); v = rng.uniform(0.3, 1)
    for t in range(L):
        xx = int(x + np.sin(ang) * t) % N; yy = int(y - np.cos(ang) * t) % N; lam[yy, xx] = max(lam[yy, xx], v * (1 - t / L * 0.4))
from scipy.ndimage import gaussian_filter
lam = gaussian_filter(lam, 0.6, mode="wrap")
macro = ruido(beta=3.0); terra = faixa(ruido(beta=2.6) + 0.4 * ruido(beta=1.2), 1.3, 2.2) * (1 - faixa(lam, 0.05, 0.3))
cor = mistura(C("#3d5a22"), C("#6f8c3a"), faixa(lam, 0, 0.9)); cor = mistura(cor, C("#8d8a4a"), faixa(macro, 0.5, 2.0) * 0.5)
cor = mistura(cor, C("#2c3a18"), faixa(-macro, 0.6, 2.0) * 0.4); cor = mistura(cor, C("#5a4a34"), terra)
cor *= (0.75 + 0.35 * lam[..., None])
salva("grama", cor, lam * 1.5 + 0.2 * macro, 3.0, 0.75 + 0.15 * (1 - lam))

# asfalto: agregados, remendos, rachaduras
gr = rng.random((N, N)); pedr = gaussian_filter((gr > 0.985).astype(float), 1.0, mode="wrap") * 3 + gaussian_filter(gr, 0.7, mode="wrap")
manch = ruido(beta=2.8)
rach = np.zeros((N, N))
for i in range(14):
    x, y = rng.uniform(0, N, 2); a = rng.uniform(0, 6.28)
    for t in range(rng.integers(80, 300)):
        a += rng.normal(0, 0.25); x = (x + np.cos(a)) % N; y = (y + np.sin(a)) % N; rach[int(y), int(x)] = 1
rach = gaussian_filter(rach, 0.8, mode="wrap") * 3
v = 0.33 + 0.06 * (pedr - 1) + 0.04 * manch - 0.2 * np.clip(rach, 0, 1)
cor = np.stack([v, v * 1.0, v * 1.03], -1)
salva("asfalto", cor, pedr * 0.6 - rach * 2, 2.5, 0.85 - 0.1 * faixa(manch, 0.5, 2) )

# reboco (pintura clara, tingida no material): textura fina, escorrimentos de sujeira
fino = ruido(beta=1.0) * 0.5 + ruido(beta=2.2) * 0.5
escorre = gaussian_filter(rng.standard_normal((N, N)), (40, 1.5), mode="wrap"); escorre = faixa(escorre, 0.1, 0.6) * (0.4 + 0.6 * Y)
v = 0.92 + 0.03 * fino - 0.18 * escorre
salva("reboco", np.stack([v, v, v * 0.98], -1), fino, 1.2, 0.9 - 0.05 * fino)

# telha cerâmica (capa-canal): 8 fileiras x 10 colunas
fil, col = 8, 10; yy = (Y * fil) % 1; xx = (X * col + (np.floor(Y * fil) % 2) * 0.5) % 1
curva = np.sin(xx * np.pi) ** 0.7; deg = 1 - yy  # cada fileira sobrepõe a de baixo
h = curva * 0.7 + deg * 0.5 - 0.6 * (yy < 0.04)
var = rng.random((fil, col * 2))[np.floor(Y * fil).astype(int) % fil, np.floor(X * col * 2).astype(int) % (col * 2)]
cor = mistura(C("#9a4a2c"), C("#c06a40"), var * 0.8 + 0.2 * faixa(ruido(beta=2), -1, 2))
cor = mistura(cor, C("#4a4038"), faixa(ruido(beta=2.5), 0.8, 2.2) * 0.5)  # limo/sujeira
cor *= (0.7 + 0.3 * curva)[..., None] * (0.75 + 0.25 * faixa(yy, 0.0, 0.15))[..., None]
salva("telha", cor, h, 6.0, 0.75 - 0.15 * curva)

# madeira (tábuas na horizontal)
tab = 6; ty = (Y * tab) % 1; idt = np.floor(Y * tab)
veio = np.sin((ty * 9 + 0.35 * ruido(beta=2.8, sem=8) + idt * 0.37) * 6.28) * 0.6 + 0.25 * np.sin((ty * 13 + 0.3 * ruido(beta=2.2, sem=9)) * 6.28)
v = 0.55 + 0.1 * veio + 0.05 * ruido(beta=1.2)
cor = mistura(C("#5a3820"), C("#9a6a40"), np.clip(v, 0, 1)); cor *= (1 - 0.6 * (ty < 0.015))[..., None]
cor *= (0.85 + 0.3 * np.random.default_rng(3).random(tab)[idt.astype(int)])[..., None]
salva("madeira", cor, veio * 0.2 - (ty < 0.015) * 1.5, 3.0, 0.6 + 0.1 * veio)

# azulejo branco 15 cm (bloco de 1 m = 6,67 peças -> usamos 8 peças por repetição)
pz = 8; ay = (Y * pz) % 1; ax = (X * pz) % 1
rejunte = ((ay < 0.03) | (ax < 0.03)).astype(float); rejunte = gaussian_filter(rejunte, 0.8, mode="wrap")
var = np.random.default_rng(4).random((pz, pz))[np.floor(Y * pz).astype(int), np.floor(X * pz).astype(int)]
cor = mistura(C("#e8ebe8") * (0.97 + 0.04 * var[..., None]), C("#9a9a92"), rejunte)
salva("azulejo", cor, -rejunte + 0.02 * ruido(beta=2), 5.0, 0.12 + 0.6 * rejunte)

# piso cerâmico cinza 50 cm (2 peças por repetição de 1 m)
pz = 2; ay = (Y * pz) % 1; ax = (X * pz) % 1
rejunte = gaussian_filter(((ay < 0.012) | (ax < 0.012)).astype(float), 0.8, mode="wrap")
pedra = ruido(beta=1.8) * 0.5 + ruido(beta=0.8) * 0.2
cor = mistura(C("#8a8780") * (1 + 0.06 * pedra[..., None]), C("#4a4842"), rejunte)
salva("piso", cor, -rejunte + 0.05 * pedra, 4.0, 0.3 + 0.5 * rejunte)

# casca de árvore
casca = gaussian_filter(rng.standard_normal((N, N)), (30, 2), mode="wrap"); casca = (casca - casca.mean()) / casca.std()
cor = mistura(C("#2e2418"), C("#6a5a48"), faixa(casca, -1, 1.5))
salva("casca", cor, casca, 6.0, 0.9 + 0 * casca)

# concreto (calçada/varanda)
c1 = ruido(beta=2.2); c2 = ruido(beta=0.9)
v = 0.62 + 0.04 * c1 + 0.03 * c2 - 0.08 * faixa(ruido(beta=3), 0.8, 2)
salva("concreto", np.stack([v, v * 0.98, v * 0.95], -1), c2 * 0.3 + c1 * 0.2, 2.0, 0.85 + 0 * v)

# folhas (RGBA): aglomerado de folhas para árvores
im = np.zeros((512, 512, 4))
for i in range(260):
    cx, cy = rng.normal(256, 95, 2); a = rng.uniform(0, 6.28); L = rng.uniform(22, 40); W = L * 0.45
    yy, xx = np.mgrid[0:512, 0:512]; u = ((xx - cx) * np.cos(a) + (yy - cy) * np.sin(a)) / L; w = (-(xx - cx) * np.sin(a) + (yy - cy) * np.cos(a)) / W
    m = (np.abs(u) < 1) & (u ** 2 + w ** 2 * np.clip(1 + 0.6 * u, 0.3, 2) < 1) & (np.hypot(cx - 256, cy - 256) < 230)
    tom = rng.uniform(0.6, 1.1); cor = C(["#2f4a1c", "#3e5e22", "#4a6a2a", "#566f30"][i % 4]) * tom
    luz = 0.75 + 0.25 * (1 - np.abs(w))
    im[m, :3] = cor * luz[m, None]; im[m, 3] = 1
Image.fromarray((im * 255).astype(np.uint8)).save(OUT + "folhas.png"); print("folhas")

# areia de praia: grãos finos, ondulações do vento, pegadas e conchinhas
gr = rng.random((N, N)); grao = gaussian_filter(gr, 0.6, mode="wrap")
ond = np.sin((X * 9 + 0.35 * ruido(beta=3.2) * 0.25) * 2 * np.pi * 3) * 0.5 + 0.5
macro = ruido(beta=3.0)
peg = np.zeros((N, N))
for i in range(60):
    x, y = rng.uniform(0, N, 2); a = rng.uniform(0, 6.3)
    yy, xx = np.ogrid[0:N, 0:N]
    dx = ((xx - x + N / 2) % N - N / 2); dy = ((yy - y + N / 2) % N - N / 2)
    u = dx * np.cos(a) + dy * np.sin(a); v = -dx * np.sin(a) + dy * np.cos(a)
    peg = np.maximum(peg, np.clip(1 - (u / 22) ** 2 - (v / 9) ** 2, 0, 1))
peg = gaussian_filter(peg, 2, mode="wrap")
conc = gaussian_filter((gr > 0.9993).astype(float), 1.2, mode="wrap") * 6
v = 0.82 + 0.08 * (grao - 0.5) * 2 + 0.05 * macro
cor = np.stack([v * 0.93, v * 0.82, v * 0.62], -1)
cor = mistura(cor, C("#c7b089"), faixa(macro, 0.6, 2.0) * 0.4)
cor = mistura(cor, C("#f4efe6"), np.clip(conc, 0, 1))
h = grao * 0.4 + ond * 0.6 - peg * 1.5 + conc * 0.5 + macro * 0.3
salva("areia", cor, h, 3.0, 0.92 - 0.05 * grao)
