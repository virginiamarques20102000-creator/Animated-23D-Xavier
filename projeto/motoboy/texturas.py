# Monta as texturas "de foto" do estilo realista a partir de fotos CC0 (ambientCG) e peles/roupas CC0 (MakeHuman).
#   python3 texturas.py <pasta com fotos (p/ e k/)> <pasta painted-plaster> <pasta com os GLB em alta>
import sys, os, json, struct, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P, PP, HD = sys.argv[1:4]; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cena", "real"); MH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "equipe", "realista", "assets", "mh2")
def ab(n, t=512):
    for q in (f"{P}/k/{n}.jpg", *[f"{P}/p/{c}@{n}.jpg" for c in ("facade road asphalt bricks concrete corrugated-steel roofing-tiles fabric leather painted-metal metal metal-plates plastic rock ground paving-stones grass bark rust").split()], f"{PP}/{n}/1K-JPG/{n}_1K-JPG_Color.jpg"):
        if os.path.exists(q): return np.asarray(Image.open(q).convert("RGB").resize((t, t), Image.LANCZOS), np.float32) / 255
    raise SystemExit("falta " + n)
def salva(n, a, q=88): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/{n}", **({"quality": q} if n.endswith("jpg") else {}))
lum = lambda a: a.mean(2, keepdims=True)
def sat(a, k): l = lum(a); return l + (a - l) * k
def norm(a, alvo=0.8, k=0.0): l = lum(a); b = l + (a - l) * k; return np.clip(b / b.mean() * alvo, 0, 1)
def ruido(t, esc, sem, oit=5):
    r = np.random.default_rng(sem); s = np.zeros((t, t), np.float32); am = 1
    for o in range(oit):
        n = max(2, int(esc * 2 ** o)); g = r.random((n, n)).astype(np.float32); g = np.pad(g, ((0, 1), (0, 1)), mode="wrap"); s += am * np.asarray(Image.fromarray(g).resize((t, t), Image.BICUBIC, box=(0, 0, n, n))); am *= 0.5
    return ((s - s.min()) / (s.max() - s.min()))[..., None]
def cola(a, b, x, y): h, w = b.shape[:2]; a[y:y + h, x:x + w] = b
def redim(a, w, h): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
def sombra(a, x, y, w, h, f=0.45, b=7):   # sombra macia em volta/abaixo de um elemento
    m = Image.new("L", (a.shape[1], a.shape[0]), 0); ImageDraw.Draw(m).rectangle([x - 2, y, x + w + 3, y + h + 9], fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(b)), np.float32)[..., None] / 255; a *= 1 - m * f
def escorre(a, x, y, w, alt, sem, f=0.35):   # sujeira de chuva descendo do peitoril
    r = np.random.default_rng(sem); H = a.shape[0]
    for i in range(int(w / 3)):
        cx = int(x + r.random() * w); L = int(alt * r.random() ** 0.6); la = r.integers(1, 5); y2 = min(H, y + L)
        if y2 > y + 3: a[y:y2, max(0, cx):cx + la] *= (1 - f * r.random() * np.linspace(1, 0, y2 - y))[:, None, None]
FJ = ab("Facade018A", 1024); PAN = [(int(1024 / 6 * i + 128), int(1024 / 6 * j + 128)) for j in range(5) for i in range(5)]
def janela(w, h, sem, grade=True, corm=(0.82, 0.82, 0.8)):   # vidro de foto + caixilho + grade com sombra
    r = np.random.default_rng(sem); fx, fy = PAN[r.integers(len(PAN))]; v = redim(FJ[fy:fy + 92, fx:fx + 108], w, h) * np.linspace(0.7, 1.35, h)[:, None, None]; v = v * 0.8 + 0.05
    v[: h // 7] *= np.linspace(0.35, 1, h // 7)[:, None, None]; v[:, : w // 12] *= 0.55; m = redim(ab("Metal011", 256), w, h) * np.array(corm); e = max(3, w // 22)
    v[:e] = m[:e]; v[-e:] = m[-e:] * 0.8; v[:, :e] = m[:, :e] * 0.9; v[:, -e:] = m[:, -e:]; c = w // 2; v[:, c - e // 2:c + e // 2 + 1] = m[:, c - e // 2:c + e // 2 + 1]
    if grade:
        for i in range(1, 9): x = int(i * w / 9); v[:, x + 2:x + 4] *= 0.5; v[:, x - 1:x + 1] = m[:, x - 1:x + 1] * 0.75; v[:, x - 1:x] *= 1.2
        for y in (h // 3, 2 * h // 3): v[y + 2:y + 4] *= 0.55; v[y - 1:y + 1] = m[y - 1:y + 1] * 0.7
    return v
def porta(w, h, cor, sem):
    m = norm(redim(ab(["PaintedMetal012", "PaintedMetal013", "PaintedMetal010"][sem % 3]), w, h), 0.75, 0.6) * np.array(cor); e = w // 9
    for (x0, y0, x1, y1) in [(e, e, w - e, h // 2 - e // 2), (e, h // 2 + e // 2, w - e, h - e)]: m[y0:y0 + 3, x0:x1] *= 0.45; m[y0:y1, x0:x0 + 3] *= 0.5; m[y1 - 3:y1, x0:x1] *= 1.35; m[y0:y1, x1 - 3:x1] *= 1.3; m[y0 + 4:y1 - 4, x0 + 4:x1 - 4] *= 0.93
    m *= np.linspace(1.05, 0.78, h)[:, None, None]; m[-h // 9:] *= 0.8 + 0.3 * ruido(512, 6, sem)[: h // 9 + (h % 9 > 0), :w][: m[-h // 9:].shape[0]]; m[:3] *= 0.4; m[:, :3] *= 0.5; m[:, -3:] *= 0.5; return m
# --- paredes das casas (T=512 ~ 4,4 m)
BASES = [("Bricks021", 0.75), ("PaintedPlaster014", 0.8), ("PaintedPlaster018", 0.6), ("PaintedPlaster008", 0.7), ("PaintedPlaster013", 0.5), ("Bricks004", 0.85), ("PaintedPlaster006", 0.8), ("PaintedPlaster011", 0.9), ("PaintedPlaster007", 0.5)]
CON = ab("Concrete019")
for n, (b, k) in enumerate(BASES):
    a = sat(ab(b), k); r = np.random.default_rng(n + 3)
    if b == "Bricks021": a = a * np.array([1.02, 0.8, 0.7])
    if b == "Bricks004": a = a * np.array([0.98, 0.78, 0.68])
    a = a * (0.72 + 0.5 * ruido(512, 3, n)); a[-110:] *= np.linspace(1, 0.68, 110)[:, None, None]
    if b.startswith("Bricks"):   # laje e pilares de concreto aparentes
        a[:34] = CON[:34] * 0.95; a[34:44] *= 0.55; a[:, :26] = CON[:, 100:126] * 0.9; a[:, 26:31] *= 0.6; a[:, -26:] = CON[:, 200:226] * 0.85
    else: a[:16] = CON[:16] * 0.9; a[16:26] *= 0.6
    esq = r.random() < 0.8
    J = [(54, 122, 150, 128), (308, 122, 150, 128)] if n % 3 else [(60, 112, 190, 140), (330, 150, 100, 92)]
    for i, (x, y, w, h) in enumerate(J):
        sombra(a, x - 6, y - 6, w + 12, h + 12); a[y - 8:y, x - 8:x + w + 8] = CON[:8, :w + 16] * 1.05; cola(a, janela(w, h, n * 7 + i, r.random() < 0.7), x, y); a[y + h:y + h + 9, x - 9:x + w + 9] = CON[50:59, :w + 18] * 1.12; a[y + h + 9:y + h + 14, x - 9:x + w + 9] *= 0.5; escorre(a, x - 8, y + h + 10, w + 16, 130, n * 9 + i)
    salva(f"laje{n}.jpg", a)
    cor = [(0.5, 0.42, 0.36), (0.75, 0.76, 0.76), (0.36, 0.5, 0.46), (0.62, 0.55, 0.45)][n % 4]; sombra(a, 206, 292, 112, 220, 0.5); cola(a, porta(112, 220, cor, n), 206, 292); escorre(a, 0, 20, 512, 150, n + 90, 0.25); salva(f"casa{n}.jpg", a)
# --- casa da cliente e do vizinho (reboco sem janela) e materiais soltos
def parede(b, k, sem, cor=(1, 1, 1)): a = sat(ab(b), k) * np.array(cor) * (0.75 + 0.45 * ruido(512, 3, sem)); escorre(a, 0, 0, 512, 260, sem, 0.3); a[-70:] *= np.linspace(1, 0.62, 70)[:, None, None]; return a
salva("reboco_a.jpg", sat(ab("PaintedPlaster018"), 0.62) * np.array([1.04, 1.0, 0.96]) * (0.78 + 0.4 * ruido(512, 3, 1))); salva("reboco_b.jpg", parede("PaintedPlaster008", 0.8, 2, (1.1, 1.12, 1.12))); salva("reboco_int.jpg", parede("PaintedPlaster015", 0.6, 4, (0.95, 1.08, 1.0)))
salva("tijolo.jpg", sat(ab("Bricks021"), 0.75) * np.array([1.02, 0.8, 0.7]) * (0.75 + 0.45 * ruido(512, 3, 8))); salva("concreto.jpg", sat(CON, 0.5) * 1.05); salva("piso.jpg", sat(ab("Tiles026") if os.path.exists(f"{PP}/Tiles026") else ab("Concrete008"), 0.6)); salva("porta.jpg", porta(256, 512, (0.42, 0.58, 0.5), 3)); salva("porta_v.jpg", porta(256, 512, (1.0, 0.98, 0.93), 4)); salva("janela.jpg", janela(256, 256, 5))
z = np.stack([0.62 + 0.3 * np.sin(np.linspace(0, 2 * np.pi * 12, 512, endpoint=False))] * 512)[..., None]; salva("zinco.jpg", sat(ab("Metal020"), 0.8) * z * 1.35)
# --- prédios de Copacabana: foto clareada
for i, (n, cor, g) in enumerate([("Facade018A", (1.0, 0.95, 0.86), 0.42), ("Facade020A", (1.0, 1.0, 0.95), 0.42), ("Facade019A", (1.0, 0.98, 0.94), 0.42), ("Facade006", (1.0, 0.97, 0.9), 0.62)]): a = np.clip(sat(ab(n), 0.55), 0, 1) ** g * np.array(cor); a = a * (0.85 + 0.25 * ruido(512, 4, i + 40)); salva(f"predio{i}.jpg", a)
# --- chão
a = sat(ab("Road007", 1024), 0.6); s = ruido(1024, 5, 11); a = a ** 0.62 * (0.82 + 0.3 * s); c = ab("Asphalt021", 1024); c = c / c.mean(); a *= np.clip(c, 0.55, 1.1) ** 0.9
for x in (300, 724): a[:, x - 60:x + 60] *= 0.93 + 0.07 * np.abs(np.linspace(-1, 1, 120))[None, :, None]
salva("avenida.jpg", a)
a = sat(ab("Asphalt021", 1024), 0.5) ** 0.75 * 1.12 * (0.7 + 0.5 * ruido(1024, 5, 12)); q = np.clip((ruido(1024, 3, 13) - 0.56) * 9, 0, 1); a = a * (1 - q) + np.asarray(sat(ab("Concrete020", 1024), 0.6)) * 1.05 * q; q = np.clip((ruido(1024, 9, 14) - 0.7) * 6, 0, 1); a *= 1 - 0.45 * q; salva("rua.jpg", np.clip(sat(a, 0.5) * np.array([1.16, 1.12, 1.03]), 0, 1))
t = 512; yy, xx = np.mgrid[0:t, 0:t] / t; onda = np.sin(2 * np.pi * (yy * 2 + 0.22 * np.sin(2 * np.pi * xx))); m = np.clip(onda * 14 + 0.5, 0, 1)[..., None]; p1 = lum(ab("PavingStones014")); p1 = np.concatenate([np.concatenate([p1[::2, ::2]] * 2, 0)] * 2, 1); p1 = p1 / p1.mean(); salva("calcadao.jpg", (0.2 + 0.52 * m) * np.clip(p1, 0.45, 1.3) * (0.85 + 0.25 * ruido(512, 4, 15)) * np.array([1, 0.985, 0.95]))
salva("areia.jpg", sat(ab("Ground016"), 0.9) * np.array([1.12, 1.03, 0.86]) * (0.88 + 0.22 * ruido(512, 5, 16)))
w = ruido(512, 6, 17) * 0.6 + np.asarray(Image.fromarray(ruido(512, 40, 18, 3)[..., 0]).resize((512, 512))).reshape(512, 512, 1) * 0.4; w = np.concatenate([redim(np.repeat(w, 3, 2), 512, 170)] * 4, 0)[:512]; esp = np.clip((w - 0.62) * 5, 0, 1); salva("mar.jpg", np.array([0.2, 0.34, 0.38]) * (0.7 + 0.7 * w) + esp * 0.35)
v = ruido(512, 7, 19); r_ = sat(ab("Rock010"), 0.8) * 2.0; g = sat(ab("Grass003"), 0.6) * 1.1 * (0.5 + ruido(512, 30, 20, 3)); q = np.clip((v - 0.42) * 7, 0, 1); q[330:] = np.maximum(q[330:], np.linspace(0, 1, 182)[:, None, None]); salva("morro.jpg", r_ * (1 - q) + g * q)
# --- céu de mormaço (equirretangular)
W = 1024; y = np.linspace(0, 1, 512)[:, None, None]; topo = np.array([0.3, 0.52, 0.76]); hor = np.array([0.88, 0.85, 0.77]); k = np.clip(y / 0.5, 0, 1) ** 1.4; ceu = topo * (1 - k) + hor * k; ceu = np.repeat(ceu, W, 1); n = np.concatenate([ruido(512, 4, 21, 7), ruido(512, 4, 21, 7)], 1); n = np.asarray(Image.fromarray(n[..., 0]).resize((W, 1024))).reshape(1024, W, 1)[:1024:2] ; nv = np.clip((n - 0.47) * 3.2, 0, 1) * np.clip(1.15 - np.abs(y / 0.5 - 0.62) * 1.5, 0, 1); som = np.clip((np.roll(n, -9, 0) - n) * 5 + 0.5, 0, 1); ceu = ceu * (1 - nv * 0.85) + (0.8 + 0.17 * som) * nv * 0.85; ceu[256:] = hor * 0.9; salva("ceu.jpg", ceu, 92)
# --- moto e objetos
salva("limpo.jpg", norm(ab("Metal012"), 0.9, 0.1) * (0.88 + 0.16 * ruido(512, 4, 31)) * (1 - 0.35 * np.clip((ruido(512, 7, 32) - 0.72) * 6, 0, 1))); salva("grunge.jpg", norm(ab("PaintedMetal012"), 0.86, 0.15) * (0.86 + 0.2 * ruido(512, 5, 22))); salva("plastico.jpg", norm(ab("Plastic018B"), 0.84) * (0.85 + 0.25 * ruido(512, 6, 23))); salva("metal.jpg", norm(ab("Metal010"), 0.8, 0.4) * (0.75 + 0.4 * ruido(512, 6, 24))); salva("couro.jpg", norm(ab("Leather026"), 0.55) * (0.8 + 0.35 * ruido(512, 5, 25))); salva("ferrugem.jpg", sat(ab("Metal022"), 0.7)); salva("tecido.jpg", norm(ab("Fabric019"), 0.86) * (0.85 + 0.25 * ruido(512, 5, 26)))
kr = np.array([0.72, 0.56, 0.38]) * norm(ab("Fabric001"), 1.0) * (0.82 + 0.3 * ruido(512, 5, 27)); dob = np.clip(1 + 0.5 * (ruido(512, 5, 28) - np.roll(ruido(512, 5, 28), 5, 0)) * 6, 0.7, 1.25); salva("papel.jpg", kr * dob)
pl = np.repeat(ruido(512, 5, 29), 3, 2); rr = np.random.default_rng(3); im = Image.new("RGB", (512, 512), (112, 80, 52)); d = ImageDraw.Draw(im)
for i in range(16000): x, y0 = rr.random(2) * 512; L = rr.uniform(8, 22); c = rr.uniform(0.55, 1.35); an = rr.normal(0, 0.22); d.line([x, y0, x + np.sin(an) * L * 0.5, y0 + L], fill=tuple(int(q * c) for q in (118, 84, 54)), width=1)
salva("pelo.jpg", np.asarray(im, np.float32) / 255 * (0.75 + 0.5 * pl)); salva("azul.jpg", sat(ab("Plastic008"), 0.75) * 1.5 * (0.7 + 0.5 * ruido(512, 5, 30)))
# folha de palmeira com transparência
im = Image.new("RGBA", (256, 512), (70, 90, 50, 0)); d = ImageDraw.Draw(im)
for i in range(120):
    yy_ = 14 + i * 4.1; L = 112 * np.sin(np.pi * (0.12 + 0.86 * i / 120)) ** 0.7
    for sx in (-1, 1): c = rr.uniform(0.7, 1.3); d.line([128, yy_, 128 + sx * L, yy_ - 46 + rr.uniform(-6, 6)], fill=(int(82 * c), int(104 * c), int(54 * c), 255), width=4)
d.line([128, 0, 128, 511], fill=(150, 140, 90, 255), width=5); im.save(f"{OUT}/folha.png")
# --- gente: extrai a pele e roupas originais em alta
def glb(p):
    b = open(f"{HD}/{p}.glb", "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); bi = b[28 + n:]; o = {}
    for im in j["images"]: v = j["bufferViews"][im["bufferView"]]; k = v.get("byteOffset", 0); o[im["name"]] = Image.open(io.BytesIO(bi[k:k + v["byteLength"]]))
    return o
def dobra(nome, k=1.0):
    n = np.asarray(Image.open(f"{MH}/{nome}_normal.png").convert("RGB").resize((1024, 1024)), np.float32) / 127.5 - 1; ao = np.asarray(Image.open(f"{MH}/{nome}_ao.png").convert("L").resize((1024, 1024)), np.float32)[..., None] / 255; return np.clip(1 + (n[..., 0:1] * 0.5 + n[..., 1:2] * 0.9) * k, 0.35, 1.7) * (0.35 + 0.65 * ao)
def tec(n, t=1024, rep=3, k=0.2): a = norm(ab(n), 1.0, k); a = redim(np.clip(a / 1.6, 0, 1), t // rep + 1, t // rep + 1) * 1.6; return np.tile(a, (rep, rep, 1))[:t, :t]
s3 = np.asarray(Image.open(f"{MH}/male_casualsuit03_diffuse.png").convert("RGB"), np.float32) / 255; s6 = np.asarray(Image.open(f"{MH}/male_casualsuit06_diffuse.png").convert("RGB"), np.float32) / 255
def calca(o, tinta=None, k=0.75): a = sat(o, k) * 1.02; return a if tinta is None else np.clip(lum(o) / 0.42, 0.3, 1.7) * np.array(tinta)
Y = np.arange(1024)[:, None, None] / 1024; X_ = np.arange(1024)[None, :, None] / 1024; topo3 = (Y < 0.596) & (X_ < 0.78) & ~((X_ < 0.125) & (Y > 0.2)) & ~((np.abs(X_ - 0.46) < 0.022) & (Y > 0.28)); topo6 = Y >= 0.43   # onde fica a calça
def suit3(camisa, sem, listra=None, calc=None, suor=0):
    f = camisa if isinstance(camisa, np.ndarray) else tec("Fabric019", rep=8, k=0) * np.array(camisa); f = f * dobra("male_casualsuit03", 0.6) * (0.8 + 0.35 * ruido(1024, 6, sem))
    if suor: f *= 1 - suor * np.clip((ruido(1024, 4, sem + 5) - 0.5) * 6, 0, 1) * np.array([0.9, 0.8, 0.65])
    if listra is not None:   # faixa refletiva nas mangas e no peito
        for x0, x1, y0, y1 in ((0.655, 0.695, 0.55, 1), (0.02, 0.22, 0.79, 0.83), (0.28, 0.55, 0.79, 0.83), (0.8, 1, 0.36, 0.4)): m = (X_ >= x0) & (X_ < x1) & (Y >= y0) & (Y < y1); f = np.where(m, np.array(listra) * (0.75 + 0.35 * ruido(1024, 40, 3, 2)), f)
    return np.where(topo3, calca(s3, calc), f)
def suit6(camisa, sem, calc=None): f = camisa if isinstance(camisa, np.ndarray) else tec("Fabric019", rep=4) * np.array(camisa); return np.where(topo6, calca(s6, calc), f * dobra("male_casualsuit06", 1.3) * (0.82 + 0.3 * ruido(1024, 6, sem)))
lis = lambda c1, c2, n: np.where(np.sin(X_ * 2 * np.pi * n) > 0.2, np.array(c1), np.array(c2)) * tec("Fabric019", rep=4)
def flores(f, cs, sem, n=420):
    im = Image.new("RGB", (1024, 1024), tuple(int(c * 255) for c in f)); d = ImageDraw.Draw(im); r = np.random.default_rng(sem)
    for i in range(n):
        x, y = r.random(2) * 1024; R = r.uniform(5, 11); c = tuple(int(q * 255) for q in cs[i % len(cs)])
        for k in range(5): a = k * 1.2566 + i; d.ellipse([x + np.cos(a) * R - R * .7, y + np.sin(a) * R - R * .7, x + np.cos(a) * R + R * .7, y + np.sin(a) * R + R * .7], fill=c)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(210, 180, 90))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1)), np.float32) / 255 * tec("Fabric019", rep=4)
R_ = {"motoboy": suit3((0.17, 0.24, 0.36), 1, (0.75, 0.77, 0.76)), "social": suit3((0.66, 0.74, 0.82), 2, None, (0.42, 0.37, 0.3), 0.32), "cliente": suit6(lis((0.72, 0.6, 0.76), (0.88, 0.85, 0.86), 34), 3, (0.24, 0.24, 0.3)), "vovo": suit6(flores((0.62, 0.42, 0.46), [(0.85, 0.78, 0.72), (0.74, 0.5, 0.52)], 4), 4, (0.3, 0.34, 0.42))}
for p in ("motoboy", "cliente", "social", "vovo"):
    for k, im in glb(p).items():
        k = k.split("_", 1)[1]
        if k == "pele": a = np.asarray(im.convert("RGB"), np.float32) / 255; a = np.clip(sat(a, 0.76), 0, 1) ** 0.84; Image.fromarray((a * 255).astype(np.uint8)).save(f"{OUT}/{p}_pele.jpg", quality=90)
        elif k.startswith("cabelo"): im.resize((512, 512), Image.LANCZOS).save(f"{OUT}/{p}_cabelo.png")
        elif k == "olho": im.convert("RGB").resize((256, 256), Image.LANCZOS).save(f"{OUT}/{p}_olho.jpg", quality=92)
        elif k.startswith("rosto_eyebrow"): im.resize((256, 256), Image.LANCZOS).save(f"{OUT}/{p}_sobr.png")
    salva(f"{p}_roupa.jpg", R_[p], 88)
im = Image.open(f"{MH}/shoes02_diffuse.png").convert("RGB").resize((512, 512), Image.LANCZOS); im.save(f"{OUT}/tenis.jpg", quality=88)
for i, (c, f, q) in enumerate([((0.2, 0.22, 0.24), None, None), ((0.5, 0.18, 0.16), None, None), ((0.3, 0.4, 0.33), None, (0.3, 0.28, 0.25)), ((0.78, 0.78, 0.76), None, None), (None, lis((0.3, 0.4, 0.55), (0.8, 0.8, 0.78), 22), (0.25, 0.27, 0.32)), ((0.72, 0.62, 0.3), None, None)]): salva(f"gente{i}.jpg", redim(np.clip(suit6(f if f is not None else c, 50 + i, q), 0, 1), 512, 512))
print("ok", sum(os.path.getsize(f"{OUT}/{f}") for f in os.listdir(OUT)) // 1024, "KB")
