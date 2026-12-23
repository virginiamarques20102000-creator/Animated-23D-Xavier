# gera_humano.py — gera um HUMANO REALISTA (estilo PS2 / San Andreas / The Sims 2) em GLB, com esqueleto
# (game_engine, nomes estilo Unreal: pelvis, spine_01..03, neck_01, head, upperarm_l, ...), pele de FOTO
# (texturas CC0 do MakeHuman), roupa pintada na textura + "inflada" na malha, olhos, dentes, boca oca,
# chinelo, e shape keys de rosto (boca, piscar, arregalar, sobrancelhas, sorriso...).
#
# Fonte de tudo: MakeHuman / MPFB2 (malha base, targets, rig e pesos = CC0 — LICENSE.ASSETS.md do MPFB2;
# texturas de pele = "PUBLICDOMAIN MAKEHUMAN.ORG", CC0). Roupas/olhos/sola: feitos aqui (código nosso).
#
# Uso (Blender como módulo Python: pip install bpy==5.3.1 num venv):
#   venv/bin/python gera_humano.py config.json saida.glb
# config.json (tudo opcional), veja exemplos em ../personagens/*.json
import sys, os, json, gzip, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
MH = os.path.join(AQUI, "..", "assets", "mh")          # base.obj, rig, pesos, targets, peles
cfg = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {}
SAIDA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(AQUI, "..", "cena", "humano.glb")
C = dict(
    sexo="male", idade=0.6,          # 0,5 = 25 anos, 1 = 90 anos
    peso=0.62, musculo=0.5, africano=0.45, europeu=0.55, asiatico=0.0,
    pele="middleage_lightskinned_male_diffuse.png", pele2="middleage_darkskinned_male_diffuse.png", mistura_pele=0.35,
    tom=[1.0, 0.93, 0.86],                 # multiplica a cor da pele
    barba=0.8, sobrancelha=0.9, cor_pelo=[38, 28, 22], cabelo=0.0,   # cabelo: 0 careca (raspado já vem na pele)
    olho=[70, 42, 24],
    blusa=dict(tipo="moletom", cor=[128, 130, 134], mancha=[120, 82, 40], inflar=0.16),
    bermuda=dict(cor=[38, 52, 92], faixa=None, inflar=0.2, ate_joelho=0.06),
    meia=dict(cor=[236, 236, 232]), chinelo=dict(cor=[30, 70, 160], sola=[235, 235, 230]),
    tex=1024,
)
for k, v in cfg.items():
    if isinstance(v, dict) and isinstance(C.get(k), dict): C[k].update(v)
    else: C[k] = v

# ---------------------------------------------------------------- malha base (OBJ do MakeHuman, decímetros, Y pra cima)
V, VT, FACES = [], [], []
grupo = None
for ln in open(os.path.join(MH, "base.obj")):
    if ln.startswith("v "): V.append([float(x) for x in ln.split()[1:4]])
    elif ln.startswith("vt "): VT.append([float(x) for x in ln.split()[1:3]])
    elif ln.startswith("g "): grupo = ln.split()[1]
    elif ln.startswith("f "):
        it = [p.split("/") for p in ln.split()[1:]]
        FACES.append(([int(a[0]) - 1 for a in it], [int(a[1]) - 1 for a in it], grupo))
V = np.array(V); VT = np.array(VT); NV = len(V)

def target(nome):
    p = os.path.join(MH, "targets", nome + ".target.gz")
    d = np.zeros((NV, 3))
    if not os.path.exists(p): print("sem target", nome); return d
    for ln in gzip.open(p, "rt"):
        s = ln.split()
        if len(s) == 4 and not ln.startswith("#"): d[int(s[0])] = [float(x) for x in s[1:]]
    return d

# macros (mesma regra de pesos do MakeHuman)
old = max(0.0, (C["idade"] - 0.5) * 2); young = 1 - old
mw = {"minweight": max(0, (0.5 - C["peso"]) * 2), "maxweight": max(0, (C["peso"] - 0.5) * 2)}; mw["averageweight"] = 1 - mw["minweight"] - mw["maxweight"]
mm = {"minmuscle": max(0, (0.5 - C["musculo"]) * 2), "maxmuscle": max(0, (C["musculo"] - 0.5) * 2)}; mm["averagemuscle"] = 1 - mm["minmuscle"] - mm["maxmuscle"]
X = V.copy()
for ida, wi in (("young", young), ("old", old)):
    if wi <= 0: continue
    for mu, wm in mm.items():
        for pe, wp in mw.items():
            if wi * wm * wp > 1e-3: X += wi * wm * wp * target(f"macrodetails/universal-{C["sexo"]}-{ida}-{mu}-{pe}")
    for raca, wr in (("african", C["africano"]), ("caucasian", C["europeu"]), ("asian", C["asiatico"])):
        if wr * wi > 1e-3: X += wr * wi * target(f"macrodetails/{raca}-{C["sexo"]}-{ida}")

# grupos de vértices (cubos das juntas)
grp = {}
for vs, ts, g in FACES:
    grp.setdefault(g, set()).update(vs)
def centro(g): return X[sorted(grp[g])].mean(0)

# pesos do esqueleto
W = json.load(open(os.path.join(MH, "rigs", "weights.game_engine.json")))["weights"]
RIG = json.load(open(os.path.join(MH, "rigs", "rig.game_engine.json")))
dom = np.full(NV, "", dtype=object); domw = np.zeros(NV)
for osso, lst in W.items():
    for i, w in lst:
        if w > domw[i]: domw[i] = w; dom[i] = osso

CORPO = [f for f in FACES if f[2] == "body"]
usados_corpo = sorted({i for f in CORPO for i in f[0]})
# normais por vértice (só corpo)
N = np.zeros((NV, 3))
for vs, ts, g in CORPO:
    p = X[vs]; n = np.cross(p[1] - p[0], p[2] - p[0]) + (np.cross(p[2] - p[0], p[3] - p[0]) if len(vs) == 4 else 0)
    N[vs] += n
N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]

# ---------------------------------------------------------------- roupa: classifica vértices
yk = (centro("joint-l-knee")[1] + centro("joint-r-knee")[1]) / 2
ya = (centro("joint-l-ankle")[1] + centro("joint-r-ankle")[1]) / 2
ycint = centro("joint-pelvis")[1] + 0.55 if "joint-pelvis" in grp else X[:, 1].max() * 0.55
TRONCO = {"spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r"}
blusa = np.zeros(NV, bool); bermuda = np.zeros(NV, bool); meia = np.zeros(NV, bool); pe = np.zeros(NV, bool)
yp = X[:, 1]
pulso = {l: centro(f"joint-{l}-hand")[1] for l in "lr"}
for i in usados_corpo:
    d = dom[i]
    if d in TRONCO or (d == "pelvis" and yp[i] > ycint) or (d == "neck_01" and yp[i] < centro("joint-neck")[1] - 0.05):
        blusa[i] = True
    if (d in ("pelvis", "thigh_l", "thigh_r") and yp[i] <= ycint) or (d in ("calf_l", "calf_r") and yp[i] > yk - C["bermuda"]["ate_joelho"] * 10):
        bermuda[i] = True
    if d.startswith(("foot", "ball")) or (d.startswith("calf") and yp[i] < ya + 0.9): meia[i] = True
    if d.startswith(("foot", "ball")): pe[i] = True
# ombro do moletom: vértices do braço (upperarm) já entram; mão nunca
infl = np.zeros(NV)
infl[blusa] = C["blusa"]["inflar"]; infl[bermuda & ~blusa] = C["bermuda"]["inflar"]
infl[meia & ~bermuda] = 0.025
# suaviza a borda da roupa (sem "espinhos" de pele esticada no pescoço/punho)
viz = [[] for _ in range(NV)]
for vs, ts, g in CORPO:
    for a in range(len(vs)): viz[vs[a]] += [vs[a - 1], vs[(a + 1) % len(vs)]]
for _ in range(C.get("suaviza_roupa", 2)):
    infl = np.array([max(infl[i], np.mean(infl[viz[i]]) * 0.9) if viz[i] else infl[i] for i in range(NV)])
X2 = X + N * infl[:, None]

# ---------------------------------------------------------------- textura
TX = 2048
def carrega(n): return np.asarray(Image.open(os.path.join(MH, n)).convert("RGB").resize((TX, TX)), dtype=np.float32)
pele = carrega(C["pele"]) * (1 - C["mistura_pele"]) + carrega(C["pele2"]) * C["mistura_pele"]
pele *= np.array(C["tom"], np.float32)
ds = C.get("dessatura", 0.18); pele = pele.mean(2, keepdims=True) * ds + pele * (1 - ds)
lum = pele.mean(2, keepdims=True); lum_m = np.median(lum)
def mascara(sel_vert, modo="todos"):
    im = Image.new("L", (TX, TX), 0); dr = ImageDraw.Draw(im)
    for vs, ts, g in CORPO:
        s = sel_vert[vs]
        if (s.all() if modo == "todos" else s.any()):
            dr.polygon([(VT[t][0] * TX, (1 - VT[t][1]) * TX) for t in ts], fill=255)
    return np.asarray(im.filter(ImageFilter.MaxFilter(5)), np.float32)[..., None] / 255
rng = np.random.default_rng(7)
def ruido(esc, amp):
    r = rng.standard_normal((TX // esc, TX // esc)).astype(np.float32)
    return np.asarray(Image.fromarray(((r * 0.25 + 0.5) * 255).clip(0, 255).astype(np.uint8)).resize((TX, TX), Image.BILINEAR), np.float32)[..., None] / 255 * amp - amp / 2
def tecido(cor, grao=0.10):
    base = np.array(cor, np.float32)[None, None] * (1 + ruido(1, grao) + ruido(8, grao * 0.8) + ruido(64, 0.06))
    return base * np.clip((lum / lum_m) ** 0.55, 0.55, 1.25)   # leva as dobras/sombras da foto pra roupa
out = pele.copy()
# barba por fazer + sobrancelha grossa: pintadas no espaço UV a partir de pontos 3D do rosto
le, re_ = centro("joint-l-eye"), centro("joint-r-eye")
olhoY = (le[1] + re_[1]) / 2; olhoZ = (le[2] + re_[2]) / 2
bocaC = X[sorted(grp["helper-upper-teeth"])].mean(0)
vt_de = {}
for vs, ts, g in CORPO:
    for v, t in zip(vs, ts): vt_de.setdefault(v, t)
frente = np.array([i for i in usados_corpo if dom[i] == "head" and N[i][2] > 0.2 and X[i][1] > olhoY - 2.0])
FX = X[frente]
nariz = FX[np.argmax(FX[:, 2])]
def uv_de(x, y):
    j = np.argmin((FX[:, 0] - x) ** 2 + (FX[:, 1] - y) ** 2)
    t = VT[vt_de[frente[j]]]; return np.array([t[0] * TX, (1 - t[1]) * TX])
pelo = np.array(C["cor_pelo"], np.float32)[None, None]
if C["sobrancelha"] > 0:
    im = Image.new("L", (TX, TX), 0); dr = ImageDraw.Draw(im)
    esc_uv = np.linalg.norm(uv_de(0.55, olhoY + 0.3) - uv_de(-0.55, olhoY + 0.3)) / 1.1   # px por dm
    for s in (1, -1):
        xs = np.linspace(0.15, 0.64, 40); ant = None
        for k, x in enumerate(xs):
            u = (x - 0.15) / 0.49
            y = olhoY + 0.25 + 0.06 * math.sin(math.pi * min(1, u * 1.25)) - 0.04 * u
            r = esc_uv * (0.058 - 0.03 * u) * C.get("sobrancelha_grossura", 1.0)
            c = uv_de(s * x, y); dr.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=255)
            if ant is not None: dr.line([tuple(ant), tuple(c)], fill=255, width=int(2 * r))
            ant = c
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(2.5)), np.float32)[..., None] / 255
    fios = np.asarray(Image.fromarray((rng.random((TX // 2, TX // 2)) * 255).astype(np.uint8)).resize((TX, TX)).filter(ImageFilter.BoxBlur(1)), np.float32)[..., None] / 255
    k = np.clip(m * C["sobrancelha"] * (0.6 + 0.6 * fios), 0, 1)
    out = out * (1 - k) + pelo * 0.75 * k
if C["barba"] > 0:
    wv = np.zeros(NV)
    for i in usados_corpo:
        if dom[i] not in ("head", "neck_01") or N[i][2] < -0.3: continue
        x, y, z = X[i]
        if y > nariz[1] - 0.12 or y < olhoY - 2.2: continue
        if z < olhoZ - 1.0 and y > olhoY - 0.9: continue       # nada de barba atrás do queixo/orelha
        lab = abs(x) < 0.25 and abs(y - bocaC[1]) < 0.09 and z > bocaC[2] - 0.1
        if not lab: wv[i] = 1.0
    im = Image.new("L", (TX, TX), 0); dr = ImageDraw.Draw(im)
    for vs, ts, g in CORPO:
        w = wv[vs].mean()
        if w > 0.5: dr.polygon([(VT[t][0] * TX, (1 - VT[t][1]) * TX) for t in ts], fill=int(255 * w))
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(10)), np.float32)[..., None] / 255
    pont = (rng.random((TX, TX, 1)) < 0.5).astype(np.float32)
    k = m * C["barba"] * (0.25 + 0.55 * pont)
    out = out * (1 - k) + pelo * k
# meia, bermuda, blusa
blusa_t = blusa.copy()   # a pintura do moletom cobre também a borda inflada (sem aba de pele)
for i in np.where(blusa)[0]: blusa_t[viz[i]] = True
blusa_t &= (yp < centro("joint-neck")[1] - 0.05) | blusa
for sel, cor, gr in ((meia & ~bermuda, C["meia"]["cor"], 0.06), (bermuda, C["bermuda"]["cor"], 0.12), (blusa_t, C["blusa"]["cor"], 0.14)):
    m = mascara(sel, "algum" if sel is blusa_t else "todos")
    out = out * (1 - m) + tecido(cor, gr) * m
# faixa lateral da bermuda (opcional)
if C["bermuda"].get("faixa"):
  lat = np.zeros(NV, bool)
  for i in np.where(bermuda)[0]:
    if N[i][0] * np.sign(X[i][0]) > 0.97 and abs(X[i][0]) > 1.0: lat[i] = True
  m = mascara(lat, "algum"); out = out * (1 - m) + np.array(C["bermuda"]["faixa"], np.float32) * np.clip((lum / lum_m) ** 0.4, 0.6, 1.2) * m
# mancha na blusa (peito, lado esquerdo do personagem)
if C["blusa"].get("mancha"):
    bl = np.where(blusa & (N[:, 2] > 0.6))[0]; alvo = np.array([0.45, centro("joint-neck")[1] - 2.0, 3.0])
    j = bl[np.argmin(np.linalg.norm((X[bl] - alvo) * [1, 1, 0], axis=1))]
    c = VT[[t for vs, ts, g in CORPO for v, t in zip(vs, ts) if v == j][0]] * [TX, -TX] + [0, TX]
    im = Image.new("L", (TX, TX), 0); dr = ImageDraw.Draw(im); rr = np.random.default_rng(3)
    for _ in range(14):
        o = rr.normal(0, 28, 2); r = rr.uniform(10, 34); dr.ellipse([c[0] + o[0] - r, c[1] + o[1] - r * 1.3, c[0] + o[0] + r, c[1] + o[1] + r * 1.3], fill=255)
    for _ in range(6):   # respingos
        o = rr.normal(0, 70, 2); r = rr.uniform(3, 8); dr.ellipse([c[0] + o[0] - r, c[1] + o[1] - r, c[0] + o[0] + r, c[1] + o[1] + r], fill=230)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255 * 0.8
    out = out * (1 - m) + np.array(C["blusa"]["mancha"], np.float32) * m
img = Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((C["tex"], C["tex"]), Image.LANCZOS)
os.makedirs(os.path.join(AQUI, "..", "tmp"), exist_ok=True)
TEXP = os.path.join(AQUI, "..", "tmp", "pele_" + os.path.basename(SAIDA).replace(".glb", ".png"))
img.save(TEXP)

# ---------------------------------------------------------------- Blender
import bpy, bmesh
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
ground = centro("joint-ground")
def B(p): return Vector(((p[0] - ground[0]) * 0.1, -(p[2] - ground[2]) * 0.1, (p[1] - ground[1]) * 0.1))

INC = [f for f in FACES if f[2] in ("body", "helper-upper-teeth", "helper-lower-teeth", "helper-tongue")]
usados = sorted({i for f in INC for i in f[0]}); idx = {o: n for n, o in enumerate(usados)}
me = bpy.data.meshes.new("humano")
me.from_pydata([tuple(B(X2[i])) for i in usados], [], [[idx[i] for i in f[0]] for f in INC])
uv = me.uv_layers.new(name="UV")
li = 0
for fi, f in enumerate(INC):
    for t in f[1]: uv.data[li].uv = VT[t]; li += 1
mat_pele = bpy.data.materials.new("pele"); mat_pele.use_nodes = True
bs = mat_pele.node_tree.nodes["Principled BSDF"]; tn = mat_pele.node_tree.nodes.new("ShaderNodeTexImage")
tn.image = bpy.data.images.load(TEXP); tn.image.pack()
mat_pele.node_tree.links.new(tn.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.75
def mat_cor(nome, rgb, rough=0.6):
    m = bpy.data.materials.new(nome); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*[(c / 255) ** 2.2 for c in rgb], 1); b.inputs["Roughness"].default_value = rough; return m
me.materials.append(mat_pele); me.materials.append(mat_cor("dentes", [225, 215, 190], 0.4)); me.materials.append(mat_cor("lingua", [150, 60, 60], 0.5))
for p, f in zip(me.polygons, INC): p.material_index = {"body": 0, "helper-tongue": 2}.get(f[2], 1); p.use_smooth = True
ob = bpy.data.objects.new("humano", me); bpy.context.collection.objects.link(ob)

# shape keys de rosto (média africano/europeu das "expression units")
ob.shape_key_add(name="Basis")
EXPR = {
    "boca": [("mouth-open", 1.0)], "sorriso": [("mouth-corner-puller", 1.0)], "triste": [("mouth-depression", 1.0)],
    "bico": [("mouth-pursing", 1.0)], "boca_larga": [("mouth-retraction", 1.0)], "boca_aberta_largo": [("mouth-open", 1.0), ("mouth-retraction", 0.6)],
    "piscaE": [("eye-left-closure", 1.0)], "piscaD": [("eye-right-closure", 1.0)],
    "arregalado": [("eye-left-opened-up", 2.5), ("eye-right-opened-up", 2.5), ("eyebrows-left-up", 0.8), ("eyebrows-right-up", 0.8)],
    "sobrancelha_sobe": [("eyebrows-left-up", 1.8), ("eyebrows-right-up", 1.8), ("eyebrows-left-inner-up", 0.8), ("eyebrows-right-inner-up", 0.8)],
    "sobrancelha_brava": [("eyebrows-left-down", 1.0), ("eyebrows-right-down", 1.0)],
    "sobrancelha_preocupada": [("eyebrows-left-inner-up", 1.0), ("eyebrows-right-inner-up", 1.0)],
}
cache = {}
def unidade(n):
    if n not in cache:
        cache[n] = sum(target(f"expression/units/{r}/{n}") * w for r, w in (("african", 0.5), ("caucasian", 0.5)))
    return cache[n]
for nome, lst in EXPR.items():
    d = sum(unidade(n) * w for n, w in lst)
    sk = ob.shape_key_add(name=nome, from_mix=False)
    for o in usados:
        sk.data[idx[o]].co = B(X2[o] + d[o])

# esqueleto
arm = bpy.data.armatures.new("esqueleto"); arm_ob = bpy.data.objects.new("esqueleto", arm)
bpy.context.collection.objects.link(arm_ob); bpy.context.view_layer.objects.active = arm_ob
bpy.ops.object.mode_set(mode="EDIT")
def posj(spec):
    if spec["strategy"] == "CUBE": return B(centro(spec["cube_name"]))
    return B(X[spec["vertex_indices"]].mean(0))
eb = {}
for n, b in RIG.items():
    e = arm.edit_bones.new(n); e.head = posj(b["head"]); e.tail = posj(b["tail"])
    if (e.tail - e.head).length < 1e-4: e.tail = e.head + Vector((0, 0, 0.05))
    e.roll = b["roll"]; eb[n] = e
for n, b in RIG.items():
    if b["parent"]: eb[n].parent = eb[b["parent"]]
bpy.ops.object.mode_set(mode="OBJECT")
for osso, lst in W.items():
    vg = ob.vertex_groups.new(name=osso)
    for i, w in lst:
        if i in idx: vg.add([idx[i]], w, "REPLACE")
ob.parent = arm_ob; mod = ob.modifiers.new("arm", "ARMATURE"); mod.object = arm_ob

def junta(objs):
    for o in objs:
        if o.data.uv_layers: o.data.uv_layers[0].name = "UV"   # mesmo nome da camada UV do corpo (senão o join zera a UV)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.join()
def peso_total(o, osso):
    vg = o.vertex_groups.new(name=osso); vg.add(list(range(len(o.data.vertices))), 1.0, "REPLACE")

extras = []
# olhos: esferas UV com íris pintada no polo da frente
eye_img = Image.new("RGB", (64, 256), (188, 180, 170)); dr = ImageDraw.Draw(eye_img)
for y0, sg in ((0, 1), (255, -1)):
    dr.rectangle(sorted([y0, y0 + sg * 34])[0:1] and [0, min(y0, y0 + sg * 34), 64, max(y0, y0 + sg * 34)], fill=(40, 28, 20))
    dr.rectangle([0, min(y0, y0 + sg * 31), 64, max(y0, y0 + sg * 31)], fill=tuple(C["olho"]))
    dr.rectangle([0, min(y0, y0 + sg * 13), 64, max(y0, y0 + sg * 13)], fill=(12, 8, 6))
EYEP = TEXP.replace(".png", "_olho.png"); eye_img.save(EYEP)
mo = bpy.data.materials.new("olho"); mo.use_nodes = True; t2 = mo.node_tree.nodes.new("ShaderNodeTexImage"); t2.image = bpy.data.images.load(EYEP); t2.image.pack()
mo.node_tree.links.new(t2.outputs["Color"], mo.node_tree.nodes["Principled BSDF"].inputs["Base Color"]); mo.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.15
for lado in "lr":
    vs = sorted(grp[f"helper-{lado}-eye"]); c = X[vs].mean(0)
    # o helper do MakeHuman fica fundo; o globo vai pra frente até quase a linha das pálpebras
    palp = (centro(f"joint-{lado}-upperlid") + centro(f"joint-{lado}-lowerlid")) / 2
    R = C.get("raio_olho", 0.17); c = c.copy(); c[2] = palp[2] - C.get("olho_recuo", 0.17) - R
    c[1] = palp[1] * 0.6 + c[1] * 0.4
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=R * 0.1, location=B(c))
    e = bpy.context.active_object; e.rotation_euler = (math.pi / 2, 0, 0)   # polo de cima -> frente (-Y)
    bpy.ops.object.transform_apply(rotation=True)
    for p in e.data.polygons: p.use_smooth = True
    e.data.materials.append(mo); peso_total(e, "head"); extras.append(e)
# boca oca: esfera escura atrás dos lábios
mc = mat_cor("boca_dentro", [40, 12, 12], 0.9)
bo = [i for i in usados_corpo if dom[i] == "head"]
lab = X[sorted(grp["helper-upper-teeth"])].mean(0)
bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=0.028, location=B(lab + np.array([0, -0.15, -0.35])))
e = bpy.context.active_object; e.scale = (1.1, 1.0, 0.8); bpy.ops.object.transform_apply(scale=True); e.data.materials.append(mc); peso_total(e, "head"); extras.append(e)
# chinelo: sola (caixa) embaixo de cada pé + tira
msola = mat_cor("sola", C["chinelo"]["sola"], 0.8); mtira = mat_cor("tira", C["chinelo"]["cor"], 0.5)
for lado, osso in (("l", "foot_l"), ("r", "foot_r")):
    vs = [i for i in usados_corpo if pe[i] and (X[i][0] > 0) == (lado == "l")]
    P = np.array([B(X2[i]) for i in vs]); mn, mx = P.min(0), P.max(0)
    cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, cy, 0.008))
    s = bpy.context.active_object; s.scale = ((mx[0] - mn[0]) * 1.12, (mx[1] - mn[1]) * 1.06, 0.016)
    bpy.ops.object.transform_apply(scale=True); s.data.materials.append(msola); peso_total(s, osso); extras.append(s)
    # tira em "V" do dedão até as laterais (duas barrinhas finas)
    for sx in (-1, 1):
        x0, y0 = cx + (0.012 if lado == "l" else -0.012) * -1, mn[1] + (mx[1] - mn[1]) * 0.22
        x1, y1 = cx + sx * (mx[0] - mn[0]) * 0.5, mn[1] + (mx[1] - mn[1]) * 0.5
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0055, depth=math.hypot(x1 - x0, y1 - y0) * 1.1,
                                            location=((x0 + x1) / 2, (y0 + y1) / 2, 0.045))
        t = bpy.context.active_object; t.rotation_euler = (math.pi / 2, 0, math.atan2(x1 - x0, -(y1 - y0)) * -1)
        bpy.ops.object.transform_apply(rotation=True); t.data.materials.append(mtira); peso_total(t, osso); extras.append(t)
junta(extras)
bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True); arm_ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(SAIDA), export_format="GLB", use_selection=True, export_skins=True,
                          export_morph=True, export_morph_normal=False, export_animations=False, export_yup=True, export_apply=False)
print("OK", SAIDA, len(usados), "vértices")
