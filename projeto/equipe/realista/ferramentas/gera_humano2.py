# gera_humano2.py — versão 2: humano MakeHuman COMPLETO (pele de foto + ROUPA, CABELO, SOBRANCELHA, CÍLIOS, DENTES e
# OLHOS de malha do próprio MakeHuman, CC0), com esqueleto game_engine e shape keys de rosto que movem também
# sobrancelha/cílios/dentes. Resolve os defeitos da v1: sem "aba" de pele no pescoço (gola é malha de verdade) e
# sobrancelha fina de foto em vez da pintada. Homem e mulher.
#   venv/bin/python gera_humano2.py ../personagens/kevin.json saida.glb
import sys, os, json, gzip
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__))
MH = os.path.join(AQUI, "..", "assets", "mh"); MH2 = os.path.join(AQUI, "..", "assets", "mh2")
C = dict(sexo="male", idade=0.5, peso=0.5, musculo=0.5, africano=0, europeu=1, asiatico=0, extras={}, peles=[["young_lightskinned_male_diffuse.png", 1]],
         tom=[1, 1, 1], partes=[], olho_escuro=0.45, tex=1024, olheira=0.0, barba=0.0)
C.update(json.load(open(sys.argv[1]))); SAIDA = os.path.abspath(sys.argv[2])

def le_obj(p):
    V, VT, F = [], [], []; g = None
    for ln in open(p):
        if ln.startswith("v "): V.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith("vt "): VT.append([float(x) for x in ln.split()[1:3]])
        elif ln.startswith("g "): g = ln.split()[1]
        elif ln.startswith("f "):
            it = [q.split("/") for q in ln.split()[1:]]; F.append(([int(a[0]) - 1 for a in it], [int(a[1]) - 1 for a in it], g))
    return np.array(V), np.array(VT), F
V, VT, FACES = le_obj(os.path.join(MH, "base.obj")); NV = len(V)
def target(nome):
    p = os.path.join(MH, "targets", nome + ".target.gz"); d = np.zeros((NV, 3))
    if not os.path.exists(p): print("sem target", nome); return d
    for ln in gzip.open(p, "rt"):
        s = ln.split()
        if len(s) == 4 and not ln.startswith("#"): d[int(s[0])] = [float(x) for x in s[1:]]
    return d
old = max(0.0, (C["idade"] - 0.5) * 2)
def tri(v, a, b, c): return {a: max(0, (0.5 - v) * 2), c: max(0, (v - 0.5) * 2), b: 1 - abs(v - 0.5) * 2}
X = V.copy()
for ida, wi in (("young", 1 - old), ("old", old)):
    if wi <= 0: continue
    for mu, wm in tri(C["musculo"], "minmuscle", "averagemuscle", "maxmuscle").items():
        for pe, wp in tri(C["peso"], "minweight", "averageweight", "maxweight").items():
            if wi * wm * wp > 1e-3: X += wi * wm * wp * target(f"macrodetails/universal-{C['sexo']}-{ida}-{mu}-{pe}")
    for r, k in (("african", "africano"), ("caucasian", "europeu"), ("asian", "asiatico")):
        if C[k] * wi > 1e-3: X += C[k] * wi * target(f"macrodetails/{r}-{C['sexo']}-{ida}")
for n, w in C["extras"].items(): X += w * target(n)
grp = {}
for vs, ts, g in FACES: grp.setdefault(g, set()).update(vs)
centro = lambda g: X[sorted(grp[g])].mean(0)
WJ = json.load(open(os.path.join(MH, "rigs", "weights.game_engine.json")))["weights"]; RIG = json.load(open(os.path.join(MH, "rigs", "rig.game_engine.json")))
OSSOS = list(RIG); io_ = {n: i for i, n in enumerate(OSSOS)}
WM = np.zeros((NV, len(OSSOS)))
for o, l in WJ.items():
    for i, w in l: WM[i, io_[o]] += w
WM /= np.maximum(1e-9, WM.sum(1))[:, None]
DOM = np.array([OSSOS[i] for i in WM.argmax(1)])
yankle = (centro("joint-l-ankle")[1] + centro("joint-r-ankle")[1]) / 2; yjoelho = (centro("joint-l-knee")[1] + centro("joint-r-knee")[1]) / 2

# ---- shape keys (deslocamentos na malha base; roupas/cabelo/etc. herdam pela ligação do mhclo)
EXPR = {
    "boca": {"mouth-open": 1}, "sorriso": {"mouth-corner-puller": 1}, "triste": {"mouth-depression": 1}, "bico": {"mouth-pursing": 1}, "boca_larga": {"mouth-retraction": 1},
    "nojo": {"nose-left-elevation": 1, "nose-right-elevation": 1, "mouth-elevation": 0.6, "nose-compression": 0.6},
    "piscaE": {"eye-left-closure": 1}, "piscaD": {"eye-right-closure": 1}, "aperta": {"eye-left-slit": 1, "eye-right-slit": 1},
    "arregalado": {"eye-left-opened-up": 1.3, "eye-right-opened-up": 1.3}, "sobrancelha_sobe": {"eyebrows-left-up": 1, "eyebrows-right-up": 1},
    "sobrancelha_brava": {"eyebrows-left-down": 1, "eyebrows-right-down": 1}, "sobrancelha_preocupada": {"eyebrows-left-inner-up": 1.2, "eyebrows-right-inner-up": 1.2},
}
def unid(n): return sum(target(f"expression/units/{r}/{n}") * 0.5 for r in ("african", "caucasian"))
KEYS = {k: sum(unid(n) * w for n, w in d.items()) for k, d in EXPR.items()}
CORPO = [f for f in FACES if f[2] == "body"]
N = np.zeros((NV, 3))
for vs, ts, g in CORPO:
    p = X[vs]; n = np.cross(p[1] - p[0], p[2] - p[0]) + (np.cross(p[2] - p[0], p[3] - p[0]) if len(vs) == 4 else 0); N[vs] += n
N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
bocaC = X[sorted(grp["helper-upper-teeth"])].mean(0)
labio = max((i for i in {v for f in CORPO for v in f[0]} if abs(X[i][0]) < 0.05 and abs(X[i][1] - bocaC[1]) < 0.12), key=lambda i: X[i][2]); LAB = X[labio]
d = np.zeros((NV, 3))   # bochecha estufada
for s in (1, -1):
    c = LAB + np.array([s * 0.42, -0.02, -0.42]); r = np.linalg.norm((X - c) / [0.33, 0.36, 0.42], axis=1); w = np.exp(-r ** 2) * (DOM == "head"); d += N * (w * 0.2)[:, None]
KEYS["bochecha"] = d + KEYS["bico"] * 0.45

# ---- partes (mhclo: cada vértice da peça preso a 3 vértices da base + deslocamento)
def le_mhclo(nome):
    esc = {}; verts = []; dele = set(); modo = None
    for ln in open(os.path.join(MH2, nome + ".mhclo")):
        s = ln.split()
        if not s or s[0].startswith("#"): continue
        if s[0] in ("x_scale", "y_scale", "z_scale"): esc[s[0][0]] = (int(s[1]), int(s[2]), float(s[3])); continue
        if s[0] == "verts": modo = "v"; continue
        if s[0] == "delete_verts": modo = "d"; continue
        if not s[0].isdigit(): continue
        if modo == "v":
            if len(s) == 1: verts.append(([int(s[0])] * 3, [1, 0, 0], [0, 0, 0]))
            elif len(s) >= 9: verts.append(([int(a) for a in s[:3]], [float(a) for a in s[3:6]], [float(a) for a in s[6:9]]))
        elif modo == "d":
            i = 0
            while i < len(s):
                a = int(s[i])
                if i + 2 < len(s) and s[i + 1] == "-": dele.update(range(a, int(s[i + 2]) + 1)); i += 3
                else: dele.add(a); i += 1
    S = np.array([abs(X[esc[k][0]][j] - X[esc[k][1]][j]) / esc[k][2] if k in esc else 1.0 for j, k in enumerate("xyz")])
    return np.array([v[0] for v in verts]), np.array([v[1] for v in verts]), np.array([v[2] for v in verts]) * S, dele
def carrega(n, modo="RGBA", t=None):
    im = Image.open(os.path.join(MH2 if os.path.exists(os.path.join(MH2, n)) else MH, n)).convert(modo)
    return im if t is None else im.resize((t, t), Image.LANCZOS)
partes = []; APAGA = set()
def corta(lim, p, dom):   # True = fora (peça cortada ali)
    if "manga" in lim and dom.startswith(("upperarm", "lowerarm", "hand")):
        l = dom[-1]; a, b = centro(f"joint-{l}-shoulder"), centro(f"joint-{l}-elbow")
        if np.dot(p - a, b - a) / np.dot(b - a, b - a) > lim["manga"]: return True
    return "perna" in lim and p[1] < yankle + (yjoelho - yankle) * lim["perna"]
def pinta(nome, im, p):
    a = np.asarray(im, np.float32).copy(); rgb = a[..., :3]; T = rgb.shape[0]
    f = os.path.join(MH2, nome + "_ao.png"); so = 1.0
    if os.path.exists(f): so = np.asarray(Image.open(f).convert("L").resize((T, T)), np.float32)[..., None] / 255
    f = os.path.join(MH2, nome + "_normal.png")
    if os.path.exists(f) and p.get("dobras"):   # dobras do mapa normal viram sombra pintada (PS2)
        n = np.asarray(Image.open(f).convert("RGB").resize((T, T)), np.float32) / 127.5 - 1; so = so * np.clip(1 + (n[..., 0:1] * 0.4 + n[..., 1:2] * 0.8) * p["dobras"], 0.35, 1.9)
    lum = rgb.mean(2, keepdims=True); rng = np.random.default_rng(5); modo = p.get("pinta")
    trama = 1 + (rng.random((T, T, 1)) - 0.5) * 0.16
    azul = np.clip((rgb[..., 2:3] - rgb[..., 0:1]) / 40, 0, 1)
    if modo == "kevin":     # camiseta preta lisa + jeans preto
        topo = np.zeros((T, T, 1)); topo[: int(T * 0.435)] = 1
        rgb = np.where(topo > 0, np.array(p.get("camiseta", [46, 45, 50]), np.float32) * trama, np.array([34, 35, 42], np.float32) * np.clip(lum / 120, 0.3, 1.7) * trama)
    elif modo == "pescador":  # camisa listrada azul/creme desbotada + calça cáqui
        ver = np.clip((rgb[..., 0:1] - rgb[..., 2:3]) / 45, 0, 1)
        camisa = (np.array([176, 192, 190]) * (1 - ver) + np.array([140, 168, 176]) * ver) * np.clip(0.85 + lum / 500, 0, 1.2) * trama
        rgb = np.where(azul > 0.35, np.array([150, 126, 88]) * np.clip(lum / 125, 0.5, 1.45) * trama, camisa)
    elif modo == "floral":
        base = np.zeros((T, T, 3), np.float32) + np.array(p.get("fundo", [150, 38, 62]), np.float32); im2 = Image.fromarray(base.astype(np.uint8)); dr = ImageDraw.Draw(im2)
        bola = lambda x, y, r, c: dr.ellipse([x - r, y - r, x + r, y + r], fill=c)
        for i in range(620):
            x, y = rng.random(2) * T; r = T * rng.uniform(0.007, 0.013); a0 = rng.random() * 6.28
            for k in range(2): bola(x + np.cos(a0 + 2 + k * 2) * r * 2.2, y + np.sin(a0 + 2 + k * 2) * r * 2.2, r * .8, (52, 104, 66))
            cor = [(244, 226, 196), (240, 168, 60), (238, 140, 160)][i % 3]
            for k in range(5): bola(x + np.cos(a0 + k * 1.2566) * r, y + np.sin(a0 + k * 1.2566) * r, r * .72, cor)
            bola(x, y, r * .45, (120, 60, 30))
        rgb = np.asarray(im2.filter(ImageFilter.GaussianBlur(0.8)), np.float32) * trama
    elif modo == "cor": rgb = np.array(p["cor"], np.float32) * np.clip(lum / p.get("ref", 110), p.get("min", 0.25), p.get("max", 1.8))
    if p.get("alfa"): a[..., 3] = np.clip(a[..., 3] * p["alfa"], 0, 255)
    a[..., :3] = np.clip(rgb * so, 0, 255); return Image.fromarray(a.astype(np.uint8))
def poe(*a): partes.append(a)   # (material, vértices, uvs, faces, pesos, keys, imagem)
for P_ in C["partes"]:
    nome = P_["arq"]; _, vt, fs = le_obj(os.path.join(MH2, nome + ".obj")); I, W, D, dele = le_mhclo(nome); lim = P_.get("corta", {})
    p = (X[I] * W[..., None]).sum(1) + D; pesos = (WM[I] * W[..., None]).sum(1); dom = [OSSOS[i] for i in pesos.argmax(1)]
    if P_.get("tortos"):   # dentes tortos (cada dente é um pedaço solto da malha) e um da frente faltando
        pai = list(range(len(p)))
        def raiz(i):
            while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
            return i
        for f in fs:
            for i in f[0][1:]: pai[raiz(i)] = raiz(f[0][0])
        gr_ = {}; rd = np.random.default_rng(P_["tortos"])
        for i in range(len(p)): gr_.setdefault(raiz(i), []).append(i)
        de = [np.array(g) for g in gr_.values() if len(g) < 200 and np.ptp(p[g][:, 0]) < 0.16]; meio_y = np.median([p[g][:, 1].mean() for g in de]); print("dentes", len(de), [len(g) for g in gr_.values()][:6])
        zf = max(p[g][:, 2].mean() for g in de)
        for g in de:
            c = p[g].mean(0); a, b = rd.normal(0, 0.20), rd.normal(0, 0.16); q = p[g] - c; R1 = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); R2 = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
            p[g] = q @ R1.T @ R2.T * rd.uniform(0.86, 1.12) + c + rd.normal(0, 0.008, 3)
        alvo = min((g for g in de if p[g][:, 1].mean() > meio_y and p[g][:, 0].mean() > 0.01), key=lambda g: abs(p[g][:, 0].mean() - 0.05)); fal = set(alvo.tolist()); fs = [f for f in fs if f[0][0] not in fal]
    fora = np.array([bool(corta(lim, a, b)) for a, b in zip(p, dom)])
    if P_.get("tipo") in ("roupa", "sapato"): APAGA |= {i for i in dele if not corta({k: v + (-0.16 if k == "manga" else 0.35) for k, v in lim.items()}, X[i], DOM[i])}
    if P_.get("franja"):   # abre a franja: gira a cortina da frente em volta da cabeça, mais quanto mais baixo
        ol = (centro("joint-l-eye") + centro("joint-r-eye")) / 2; cc = X[DOM == "head"].mean(0)
        k = np.clip((ol[1] + 0.75 - p[:, 1]) / 1.3, 0, 1); k = k * k * (3 - 2 * k); fr = np.clip((p[:, 2] - cc[2]) / 0.9 + 0.3, 0, 1); a = -P_["franja"] * k * fr
        x, z = p[:, 0] - cc[0], p[:, 2] - cc[2]; p = np.stack([cc[0] + x * np.cos(a) + z * np.sin(a), p[:, 1], cc[2] - x * np.sin(a) + z * np.cos(a)], 1)
    if P_.get("afasta"): p = p + np.array([0, 0, P_["afasta"]])
    if P_.get("prende"): pesos[:] = 0; pesos[:, io_[P_["prende"]]] = 1
    fs = [f for f in fs if not fora[f[0]].any()]
    ks = {k: (d[I] * W[..., None]).sum(1) for k, d in KEYS.items()} if P_.get("tipo") == "rosto" else {k: (KEYS[k][I] * W[..., None]).sum(1) * v for k, v in P_.get("chaves", {}).items()}
    if P_.get("franja"):   # a bochecha estufada empurra o cabelo junto
        cc = X[DOM == "head"].mean(0); dd = np.zeros_like(p)
        for sg in (1, -1):
            c = LAB + np.array([sg * 0.42, -0.02, -0.42]); w = np.exp(-np.linalg.norm((p - c) / [0.55, 0.55, 0.7], axis=1) ** 2); e = p - cc; e[:, 1] *= 0.2; dd += e / np.linalg.norm(e, axis=1)[:, None] * (w * 0.32)[:, None]
        ks["bochecha"] = dd
    poe(P_.get("tipo", "x") + "_" + nome, p, vt, fs, pesos, ks, pinta(nome, carrega(nome + "_diffuse.png", "RGBA", P_.get("tex", 1024)), P_))
# olhos (malha auxiliar da base) com textura de foto da íris
img = np.asarray(carrega("olho.png", "RGB", 512), np.float32).copy(); sat = np.clip((img[..., 0:1] - img[..., 2:3] - 45) / 40, 0, 1)
img = img * (1 - sat) + img * np.array([0.62, 0.45, 0.38]) * (C["olho_escuro"] + 0.2) * sat
FO, VTO = [], []   # UV do olho: projeção angular a partir do centro do globo (íris bem no meio)
for g in ("helper-l-eye", "helper-r-eye"):
    c = X[sorted(grp[g])].mean(0)
    for vs, ts, q in FACES:
        if q != g: continue
        t = []
        for i in vs:
            e = X[i] - c; e = e / np.linalg.norm(e); th = np.arccos(np.clip(e[2], -1, 1)); r = min(th / (np.pi / 2) * 0.35, 0.275); n = np.hypot(e[0], e[1]) + 1e-9
            t.append(len(VTO)); VTO.append([0.2925 + e[0] / n * r, 0.30 + e[1] / n * r])
        FO.append((vs, t, g))
poe("olho", X, np.array(VTO), FO, WM, {}, Image.fromarray(img.clip(0, 255).astype(np.uint8)))
# pele
TX = 2048; pele = sum(np.asarray(carrega(n, "RGB", TX), np.float32) * w for n, w in C["peles"]) * np.array(C["tom"], np.float32)
def uvmasc(pts, r, desf):   # mancha macia em volta de pontos 3D (olheira, barba...)
    im = Image.new("L", (TX, TX), 0); dr = ImageDraw.Draw(im)
    for vs, ts, g in CORPO:
        if DOM[vs[0]] != "head": continue
        c = X[vs].mean(0); q = min(np.linalg.norm((c - a) / r) for a in pts)
        if q < 1: dr.polygon([(VT[t][0] * TX, (1 - VT[t][1]) * TX) for t in ts], fill=int(255 * (1 - q)))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(desf)), np.float32)[..., None] / 255
if C["olheira"]:
    m = uvmasc([np.array([a[0], a[1] - 0.1, LAB[2] - 0.35]) for a in (centro("joint-l-eye"), centro("joint-r-eye"))], np.array([0.42, 0.3, 0.9]), 9) * C["olheira"]; pele = pele * (1 - m) + pele * np.array([0.62, 0.5, 0.6]) * m
if C["barba"]:
    m = uvmasc([LAB + np.array([x, -0.33 - 0.05 * abs(x), -0.3 - abs(x) * 0.5]) for x in np.linspace(-0.6, 0.6, 9)] + [LAB + np.array([x, 0.17, -0.1]) for x in (-0.25, 0, 0.25)], np.array([0.34, 0.3, 0.5]), 12)
    m = m * C["barba"] * (0.35 + 0.55 * (np.random.default_rng(3).random((TX, TX, 1)) < 0.55)); pele = pele * (1 - m) + np.array(C.get("cor_barba", [70, 62, 58])) * m
olE, olD = centro("joint-l-eye"), centro("joint-r-eye"); OLHO = (olE + olD) / 2; CAB = X[DOM == "head"].mean(0); rk = np.random.default_rng(12)
CORPO_CAB = [f for f in CORPO if DOM[f[0][0]] in ("head", "neck_01")]; VC = np.array(sorted({v for f in CORPO_CAB for v in f[0]}))
if C.get("monocelha"):   # pelinhos ralos entre as sobrancelhas
    m = uvmasc([np.array([x, OLHO[1] + 0.13, LAB[2] - 0.12]) for x in (-0.08, 0, 0.08)], np.array([0.14, 0.09, 0.4]), 4); r_ = np.asarray(Image.fromarray((rk.random((TX // 3, TX // 9)) * 255).astype(np.uint8)).resize((TX, TX), Image.BICUBIC), np.float32)[..., None] / 255
    m = np.clip(m * 1.6, 0, 1) * np.clip((r_ - 0.42) * 4, 0, 1) * C["monocelha"]; pele = pele * (1 - m) + np.array([24, 17, 14]) * m
if C.get("careca"):      # topo liso (sem a sombra de cabelo raspado da foto) e brilho de óleo
    q = uvmasc([np.array([x, CAB[1] + 0.95, CAB[2] + z]) for x in (-0.45, 0, 0.45) for z in (-0.6, -0.1, 0.4, 0.8)], np.array([0.75, 0.8, 0.75]), 26); q = np.clip(q * 2, 0, 1)
    testa = uvmasc([np.array([0, OLHO[1] + 0.45, LAB[2] - 0.2])], np.array([0.3, 0.2, 0.5]), 8); cor = (pele * testa).sum((0, 1)) / testa.sum(); det = pele - np.asarray(Image.fromarray(pele.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), np.float32)
    pele = pele * (1 - q) + (cor * 1.08 + det * 0.6) * q
def mechas(pts_l, raio, mat, cor, pesos_v, chaves={}):   # fios soltos: tubinhos triangulares
    vv, ff, tt = [], [], [[0.5, 0.5]]
    for pts in pts_l:
        b0 = len(vv)
        for i, c in enumerate(pts):
            e = raio * (1 - 0.75 * i / (len(pts) - 1))
            for k in range(3): vv.append(c + e * np.array([np.cos(k * 2.094), 0.2 * np.sin(k * 2.094), np.sin(k * 2.094)]))
        for i in range(len(pts) - 1):
            for k in range(3): a, b = b0 + i * 3 + k, b0 + i * 3 + (k + 1) % 3; ff.append(([a, b, b + 3, a + 3], [0, 0, 0, 0], "f"))
    n = len(vv); W_ = np.zeros((n, len(OSSOS))); W_[:] = pesos_v; poe(mat, np.array(vv), np.array(tt), ff, W_, {k: np.tile(d, (n, 1)) for k, d in chaves.items()}, Image.new("RGB", (8, 8), tuple(cor)))
PH = np.zeros(len(OSSOS)); PH[io_["head"]] = 1
if C.get("careca"):      # faixa rala de cabelo crespo dos lados e atrás: 6 cascas com fios em caracol
    orelha = np.linalg.norm(target("ears/l-ear-scale-incr"), axis=1) + np.linalg.norm(target("ears/r-ear-scale-incr"), axis=1) > 1e-4; NC = 6; LX, LY = 1536, 384
    y0, y1 = OLHO[1] - 0.95, OLHO[1] + 0.85; az = np.arctan2(X[:, 0] - CAB[0], -(X[:, 2] - CAB[2] - 0.0)); u_ = (az + np.pi) / (2 * np.pi); v_ = (X[:, 1] - y0) / (y1 - y0)
    fc = [f for f in CORPO_CAB if all(-0.02 < v_[i] < 1.02 and abs(az[i]) < 1.95 and not orelha[i] for i in f[0])]
    im = Image.new("L", (LX, LY * NC), 0); dr = ImageDraw.Draw(im); nf = 0
    while nf < 20000:
        a, b = rk.uniform(-1.9, 1.9), rk.random(); lado = min(1, abs(a) / 1.25); topo_ = 0.70 + 0.16 * lado - 0.05 * np.sin(a * 5); base_ = 0.10 + 0.30 * np.clip((abs(a) - 1.15) / 0.5, 0, 1)
        d_ = min((topo_ - b) / 0.22, (b - base_) / 0.10, (1.86 - abs(a)) / 0.16); 
        if rk.random() > np.clip(d_, 0, 1): continue
        nf += 1; x = (a + np.pi) / (2 * np.pi) * LX; y = (1 - b) * LY; g0 = rk.random() * 6.28; gr_ = rk.uniform(2.5, 5); al = rk.uniform(0.45, 1.0)
        for c in range(NC):
            if c / NC > al: break
            an = g0 + c * 1.1; xx = x + np.cos(an) * gr_ * c / 3; yy = y + np.sin(an) * gr_ * c / 3; dr.arc([xx - gr_, yy - gr_ + LY * c, xx + gr_, yy + gr_ + LY * c], np.degrees(an), np.degrees(an) + 200, fill=255, width=3 if c < 3 else 2)
    A = np.asarray(im); cor = np.zeros(A.shape + (4,), np.uint8); cl_ = (0.75 + 0.35 * np.repeat(np.arange(NC), LY)[:, None] / NC); cor[..., :3] = (np.array([44, 36, 33])[None, None] * cl_[..., None]).clip(0, 255); cor[..., 3] = A
    NC2, NA_, NB_ = 3, 18, 5; vs_, ts_, fs_ = [], [], []; cab_ = np.array([i for i in VC if not orelha[i]]); az_ = az[cab_]; y_ = X[cab_][:, 1]; hr = np.hypot(X[cab_][:, 0] - CAB[0], X[cab_][:, 2] - CAB[2])
    for c in range(NC2):
        cam_ = [0, 2, 5][c]
        for i in range(NA_):
            for j in range(NB_):
                a = -1.9 + 3.8 * i / (NA_ - 1); y = y0 + (y1 - y0) * (0.03 + 0.94 * j / (NB_ - 1)); d2 = (az_ - a) ** 2 * 2 + (y_ - y) ** 2; w = np.exp(-d2 / 0.02) + 1e-9; rr = (hr * w).sum() / w.sum() + 0.03 + c * 0.075 * (0.8 + 0.4 * rk.random())
                vs_.append([CAB[0] + np.sin(a) * rr, y, CAB[2] - np.cos(a) * rr]); ts_.append([(a + np.pi) / (2 * np.pi), (NC - 1 - cam_ + 0.03 + 0.94 * j / (NB_ - 1)) / NC])
        for i in range(NA_ - 1):
            for j in range(NB_ - 1): q = c * NA_ * NB_ + i * NB_ + j; f = [q, q + 1, q + NB_ + 1, q + NB_]; fs_.append((f, f, "c"))
    poe("crespo", np.array(vs_), np.array(ts_), fs_, np.tile(PH, (len(vs_), 1)), {}, Image.fromarray(cor))
    topo = [i for i in VC if X[i][1] > OLHO[1] + 0.9]; fios = []
    for k in range(9):
        i = min(topo, key=lambda q: abs(X[q][0] - rk.uniform(-0.45, 0.45)) + abs(X[q][2] - CAB[2] - rk.uniform(-0.4, 0.5))); c = X[i].copy(); w = rk.uniform(0.18, 0.42); g0 = rk.random() * 6.28; h_ = np.array([rk.uniform(-0.6, 0.6), 0, rk.uniform(-0.4, 0.4)])
        fios.append([c + N[i] * w * q + h_ * q * q * w + 0.035 * np.array([np.cos(g0 + q * 9), 0, np.sin(g0 + q * 9)]) * q for q in np.linspace(0, 1, 6)])
    mechas(fios, 0.018, "fios", [30, 24, 22], PH)
if C.get("verruga"):     # verruga com 2 pelos na bochecha, grudada na pele (mexe junto com a cara)
    al = LAB + np.array(C["verruga"]); i = min(VC, key=lambda q: np.linalg.norm((X[q] - al) * [1, 1, 0.4])); c = X[i] + N[i] * 0.012; vv, ff = [], []; r0 = 0.062
    for a in range(7):
        for b in range(12): vv.append(c + r0 * (1 + 0.12 * np.sin(b * 2.5 + a)) * np.array([np.sin(a / 6 * np.pi) * np.cos(b / 12 * 6.283), np.cos(a / 6 * np.pi), np.sin(a / 6 * np.pi) * np.sin(b / 12 * 6.283)]))
    for a in range(6):
        for b in range(12): ff.append(([a * 12 + b, a * 12 + (b + 1) % 12, (a + 1) * 12 + (b + 1) % 12, (a + 1) * 12 + b], [0] * 4, "v"))
    dk = {k: d[i] for k, d in KEYS.items()}; poe("verruga", np.array(vv), np.array([[0.5, 0.5]]), [(f[0][::-1], f[1], f[2]) for f in ff], np.tile(WM[i], (len(vv), 1)), {k: np.tile(d, (len(vv), 1)) for k, d in dk.items()}, Image.new("RGB", (8, 8), (150, 92, 78)))
    mechas([[c + N[i] * 0.03 + (N[i] * 0.16 + np.array([s * 0.05, -0.03, 0])) * q + np.array([0, -0.07 * q * q, 0]) for q in np.linspace(0, 1, 7)] for s in (1, -0.6)], 0.006, "pelo", [20, 15, 14], WM[i], dk)
poe("pele", X, VT, [f for f in CORPO if not any(i in APAGA for i in f[0])], WM, KEYS, Image.fromarray(pele.clip(0, 255).astype(np.uint8)).resize((C["tex"],) * 2, Image.LANCZOS))

# ---- monta no Blender e exporta
import bpy
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); gr = centro("joint-ground"); TMP = os.path.join(AQUI, "..", "tmp"); os.makedirs(TMP, exist_ok=True)
def B(p): q = (np.asarray(p) - gr); return np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1) * 0.1
arm = bpy.data.armatures.new("esqueleto"); ao = bpy.data.objects.new("esqueleto", arm); bpy.context.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode="EDIT")
pj = lambda s: Vector(B(centro(s["cube_name"]) if s["strategy"] == "CUBE" else X[s["vertex_indices"]].mean(0)).tolist())
eb = {}
for n, b in RIG.items():
    e = arm.edit_bones.new(n); e.head = pj(b["head"]); e.tail = pj(b["tail"])
    if (e.tail - e.head).length < 1e-4: e.tail = e.head + Vector((0, 0, 0.05))
    e.roll = b["roll"]; eb[n] = e
for n, b in RIG.items():
    if b["parent"]: eb[n].parent = eb[b["parent"]]
bpy.ops.object.mode_set(mode="OBJECT")
for mat, verts, vt, fs, pesos, keys, img in partes:
    us = np.array(sorted({i for f in fs for i in f[0]})); ix = {o: n for n, o in enumerate(us.tolist())}
    me = bpy.data.meshes.new(mat); me.from_pydata(B(verts[us]).tolist(), [], [[ix[i] for i in f[0]] for f in fs])
    uv = me.uv_layers.new(name="UV"); uv.data.foreach_set("uv", np.array([vt[t] for f in fs for t in f[1]], np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    m = bpy.data.materials.new(mat); m.use_nodes = True; bs = m.node_tree.nodes["Principled BSDF"]; tn = m.node_tree.nodes.new("ShaderNodeTexImage")
    ext = "png" if img.mode == "RGBA" and np.asarray(img)[..., 3].min() < 250 else "jpg"
    fp = os.path.join(TMP, os.path.basename(SAIDA)[:-4] + "_" + mat + "." + ext); (img if ext == "png" else img.convert("RGB")).save(fp, **({} if ext == "png" else {"quality": 92}))
    tn.image = bpy.data.images.load(fp); tn.image.pack(); m.node_tree.links.new(tn.outputs["Color"], bs.inputs["Base Color"])
    if ext == "png": m.node_tree.links.new(tn.outputs["Alpha"], bs.inputs["Alpha"])
    me.materials.append(m); ob = bpy.data.objects.new(mat, me); bpy.context.collection.objects.link(ob)
    if keys:
        ob.shape_key_add(name="Basis")
        for kn, d in keys.items(): ob.shape_key_add(name=kn, from_mix=False).data.foreach_set("co", B((verts + d)[us]).astype(np.float32).ravel())
    P = pesos[us]
    for j, o in enumerate(OSSOS):
        q = np.where(P[:, j] > 0.004)[0]
        if len(q):
            vg = ob.vertex_groups.new(name=o)
            for i in q: vg.add([int(i)], float(P[i, j]), "REPLACE")
    ob.parent = ao; md = ob.modifiers.new("arm", "ARMATURE"); md.object = ao
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=SAIDA, export_format="GLB", use_selection=True, export_skins=True, export_morph=True, export_morph_normal=False, export_animations=False, export_yup=True)
print("OK", SAIDA, os.path.getsize(SAIDA) // 1024, "KB  boca x,y,z (m):", ((LAB - gr) * 0.1).round(4).tolist())
