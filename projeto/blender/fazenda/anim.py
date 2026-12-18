# "O Balão do Bolota" — animação 3D (Blender, tudo por código). Monta a cena de cena.py, acrescenta o quintal e o morro,
# e renderiza quadro a quadro (retomável: pula quadros já prontos).
# Uso: python3 anim.py <pasta_saida> [fps=12] [largura=960] [altura=540] [amostras=6] [quadros "a-b" ou lista]
import os, sys, json, math, random, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUTDIR = sys.argv[1]; FPS = int(sys.argv[2]) if len(sys.argv) > 2 else 12
W_ = sys.argv[3] if len(sys.argv) > 3 else "960"; H_ = sys.argv[4] if len(sys.argv) > 4 else "540"; SPP_ = sys.argv[5] if len(sys.argv) > 5 else "6"
SEL = sys.argv[6] if len(sys.argv) > 6 else None
os.makedirs(OUTDIR, exist_ok=True)
os.environ["NORENDER"] = "1"; sys.argv = ["cena.py", "/tmp/x.png", W_, H_, SPP_]
__file__ = os.path.join(HERE, "cena.py")
exec(open(os.path.join(HERE, "cena.py")).read())
from mathutils import Vector, Euler
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

# ---------------- voz → energia por personagem ----------------
LJ = json.load(open(os.path.join(ROOT, "out/bolota/lines.json"))); DUR = LJ["total"]
ENV = {k: np.zeros(int(DUR * 100) + 10) for k in "NPLV"}
for l in LJ["lines"]:
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", os.path.join(ROOT, "out/bolota/vo/%02d.wav" % l["i"]), "-f", "s16le", "-ac", "1", "-ar", "48000", "-"])
    a = np.frombuffer(raw, np.int16).astype(float) / 32768
    for k in range(len(a) // 480):
        i = int(l["t0"] * 100) + k
        if i < len(ENV[l["who"]]): ENV[l["who"]][i] = np.sqrt(np.mean(a[k * 480:(k + 1) * 480] ** 2))
for k in ENV:
    v = ENV[k]; m = np.percentile(v[v > 0], 90) if (v > 0).any() else 1; ENV[k] = np.clip(v / m, 0, 1)
def E(who, t):
    i = int(t * 100); v = ENV[who]; return float(v[max(0, i - 3):i + 4].mean()) if i < len(v) else 0.0
def line_of(t):
    for l in LJ["lines"]:
        if l["t0"] <= t <= l["t1"]: return l
    return None

# ---------------- utilidades ----------------
O = bpy.data.objects
def kids(o):
    out = []
    for c in o.children: out.append(c); out += kids(c)
    return out
DESC = {}
EXTRA_HIDE = set()
def show(root, vis, keep_hidden=()):
    if root not in DESC: DESC[root] = kids(O[root])
    for c in DESC[root]:
        if c.name in keep_hidden: continue
        if c.name in EXTRA_HIDE: c.hide_render = True; continue
        c.hide_render = not vis
def place(root, loc, rz=0.0, vis=True):
    O[root].location = loc; O[root].rotation_euler = (0, 0, rz); show(root, vis, HIDDEN.get(root, ()))
# partes que ficam escondidas por padrão (pálpebras, corpo do bezerro, língua...)
HIDDEN = {"pd_raiz": {"pd_palp-1", "pd_palp1", "pd_corte"}, "ll_raiz": {"ll_palp-1", "ll_palp1", "ll_corte"}, "ls_raiz": {"ls_palp-1", "ls_palp1", "ls_corte"},
          "bz_raiz": {"bz_lingua", "bz_palp-1", "bz_palp1", "bz_corpo", "bz_mancha", "bz_rabo"} | {o.name for o in O if o.name.startswith(("bz_perna", "bz_casco"))},
          "vo_raiz": set()}
sm = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1.0, max(0.0, x)))
lerp = lambda a, b, k: a + (b - a) * k
def lerpv(a, b, k): return Vector(a).lerp(Vector(b), k)
def blink(t, seed):
    per = 2.6 + (seed % 5) * 0.37; ph = (t + seed * 0.71) % per
    return ph < 0.11
def face(prefix, t, who=None, look=None, nod=0.0, turn=0.0, eyes_big=1.0, lids=None):
    """boca falando pela energia da voz, piscadas, cabeça viva"""
    e = E(who, t) if who else 0.0
    cut = O.get(prefix + "corte")
    if cut: cut.scale.z = cut["h0"] * (0.55 + 0.9 * e) if who else cut["h0"]
    piv = O[prefix + "pivo"]
    piv.rotation_euler = (math.radians(4 * math.sin(t * 1.3 + len(prefix)) + nod + (6 * e * math.sin(t * 9) if who else 0)), 0, math.radians(turn + 3 * math.sin(t * 0.7)))
    closed = blink(t, len(prefix) * 3) if lids is None else lids
    for s in (-1, 1):
        pl = O.get(prefix + "palp%d" % s)
        if pl: pl.hide_render = not closed
        for part in ("esc", "iris", "pup", "b1", "b2"):
            ob = O.get(prefix + "o%d%s" % (s, part))
            if ob: ob.scale = Vector(ob["s0"]) * eyes_big
for o in O:
    if o.name.endswith("corte"): o["h0"] = o.scale.z
    if any(o.name.endswith(p) for p in ("esc", "iris", "pup", "b1", "b2")): o["s0"] = tuple(o.scale)
def arm(prefix, s, elbow, wrist):
    """reposiciona braço (curva), mão e polegar no espaço do personagem"""
    cu = O[prefix + "braco%d" % s].data.splines[0]
    sh = Vector(cu.points[0].co[:3])
    cu.points[1].co = (*elbow, 1); cu.points[2].co = (*wrist, 1)
    d = (Vector(wrist) - Vector(elbow)).normalized()
    O[prefix + "mao%d" % s].location = Vector(wrist) + d * 0.03
    O[prefix + "pol%d" % s].location = Vector(wrist) + d * 0.03 + Vector((-s * 0.03, -0.02, 0.025))
    O[prefix + "manga%d" % s].location = sh + (Vector(elbow) - sh) * 0.2
ARM0 = {}
for p in ("pd_", "ll_", "ls_"):
    for s in (-1, 1):
        cu = O[p + "braco%d" % s].data.splines[0]; ARM0[(p, s)] = (tuple(cu.points[1].co[:3]), tuple(cu.points[2].co[:3]))
def arms_rest(p):
    for s in (-1, 1): arm(p, s, *ARM0[(p, s)])
def arm_wave(p, s, t, H=0.8):
    arm(p, s, (s * 0.24, -0.04, H - 0.18), (s * (0.27 + 0.05 * math.sin(t * 10)), -0.06, H + 0.05))
def arm_down(p, s, H=0.8):
    arm(p, s, (s * 0.2, 0.0, H - 0.37), (s * 0.21, -0.03, H - 0.52))

# ---------------- quintal: cesto de roupa + bexigas ----------------
TERRA = MATS["vaso"]
box("telhado", (0.2, 4.6, 3.3), (7.4, 1.4, 0.12), TERRA, bevel=0.02, rot=(math.radians(-18), 0, 0))
wick = mat("vime", hexc("#c8924a"), 0.75, bump=(70, 0.6))
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.32, depth=0.42, location=(0, 0, 0.21)); bk = bpy.context.object; bk.name = "cesto"; bk.data.materials.append(wick)
md = bk.modifiers.new("oco", "SOLIDIFY"); md.thickness = 0.03; bm_ = bk.data
import bmesh as _bm
b2 = _bm.new(); b2.from_mesh(bm_); top = [f for f in b2.faces if f.normal.z > 0.9]; _bm.ops.delete(b2, geom=top, context="FACES"); b2.to_mesh(bm_); b2.free(); smooth(bk)
torus("cesto_borda", (0, 0, 0.42), 0.32, 0.025, wick)
basket = empty("cesto_raiz", (0, 0, 0)); bk.parent = basket; O["cesto_borda"].parent = basket
BCOL = ["#e2453c", "#ffd23a", "#3a8cf0", "#4fbf5a", "#f070b0", "#ff8a2a", "#9a6af0", "#e2453c", "#3a8cf0", "#ffd23a", "#f070b0", "#4fbf5a"]
BALLS = []
rb = random.Random(9)
for i, c in enumerate(BCOL):
    a = i * 2.4; r = 0.18 + 0.2 * (i % 3) / 2; p = Vector((r * math.cos(a), r * math.sin(a), 1.25 + 0.22 * (i % 4) + rb.uniform(0, 0.1)))
    b = sphere("bexiga%d" % i, p, 0.15, mat("bex%d" % i, hexc(c), 0.18, coat=1.0, sss=0.3), scale=(1, 1, 1.18)); b.parent = basket
    k = sphere("no%d" % i, p - Vector((0, 0, 0.18)), 0.02, b.data.materials[0]); k.parent = basket
    st = tube("fio%d" % i, [tuple(p - Vector((0, 0, 0.19))), tuple(p * 0.5 + Vector((0, 0, 0.2))), (p.x * 0.3, p.y * 0.3, 0.44)], 0.003, mat("fio", hexc("#f4f1ea"), 0.6)); st.parent = basket
    BALLS.append((b, k, st))
POP = [28.55, 28.95, 29.35]  # três POFs
def balloons(n, popped=0, t=0):
    for i, (b, k, st) in enumerate(BALLS):
        vis = i < n and not (i >= n - popped)
        for ob in (b, k, st): ob.hide_render = not vis
        b.location.z = b.get("z0", b.location.z); b["z0"] = b.get("z0", b.location.z)
        b.location.x += 0.0
# estouro: esferas de confete
CONF = [sphere("confete%d" % i, (0, 0, -5), 0.02, mat("conf%d" % (i % 4), hexc(["#e2453c", "#ffd23a", "#3a8cf0", "#f070b0"][i % 4]), 0.4), seg=8) for i in range(30)]
def confetti(t):
    for i, c in enumerate(CONF):
        k = i // 10; age = t - POP[k] if k < 3 else -1
        if 0 <= age < 0.9:
            b = BALLS[len(BALLS) - 1 - k][0]; w = b.matrix_world.translation
            a = i * 2.39; v = Vector((math.cos(a) * 1.2, math.sin(a) * 1.2, 1.4 + (i % 3) * 0.4))
            c.location = w + v * age + Vector((0, 0, -4.9 * age * age)); c.hide_render = False
        else: c.hide_render = True

# ---------------- morro no pôr do sol ----------------
HX = 80.0
sphere("morro", (HX, 0, -29.0), 30, MATS["grama"], seg=96)
for (dx, dy, r, c) in [(-25, 40, 18, "#4f8a4a"), (20, 45, 22, "#5a7a5a"), (0, 60, 26, "#6a6a7a")]: sphere("colina%d" % dx, (HX + dx, dy, -r * 0.75), r, mat("colina%d" % dx, hexc(c), 0.9), seg=48)
skym = bpy.data.materials.new("ceu_tarde"); skym.use_nodes = True; nt = skym.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
emi = nt.nodes.new("ShaderNodeEmission"); emi.inputs["Strength"].default_value = 1.6
geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])
mp = nt.nodes.new("ShaderNodeMapRange"); mp.inputs["From Min"].default_value = -2; mp.inputs["From Max"].default_value = 40
ramp = nt.nodes.new("ShaderNodeValToRGB"); rr = ramp.color_ramp
rr.elements[0].position = 0.0; rr.elements[0].color = (*hexc("#ffc27a"), 1); rr.elements[1].position = 1.0; rr.elements[1].color = (*hexc("#6a5ab8"), 1)
e1 = rr.elements.new(0.18); e1.color = (*hexc("#ff9aa0"), 1); e2 = rr.elements.new(0.45); e2.color = (*hexc("#c47ab8"), 1)
nt.links.new(sep.outputs["Z"], mp.inputs["Value"]); nt.links.new(mp.outputs["Result"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], emi.inputs["Color"])
nt.links.new(emi.outputs["Emission"], nt.nodes["Material Output"].inputs["Surface"])
dome = sphere("cupula", (HX, 0, 0), 70, skym, seg=64)

sphere("sol_tarde", (HX - 8, 66, 4), 4.5, mat("disco_sol", hexc("#fff0c0"), 0.5, emit=((1, 0.85, 0.55), 12)))
CLOUD = mat("nuvem", hexc("#ffb6c8"), 0.9, sss=0.6, emit=((1.0, 0.72, 0.8), 0.6))
def cloud(name, c, s, seed):
    r = random.Random(seed); el = [("BALL", Vector((r.uniform(-1, 1) * s, r.uniform(-0.3, 0.3) * s, r.uniform(0, 0.5) * s)), s * r.uniform(0.35, 0.6), None) for _ in range(9)]
    o = metaball(name, el, CLOUD, res=0.03 * s); o.location = c; return o
cloud("nuvem_perto", (HX + 0.8, 0.6, 1.98), 0.3, 1)
for i, (x, y, z, s) in enumerate([(-12, 40, 10, 4), (10, 45, 14, 5), (25, 50, 8, 4), (-28, 48, 16, 5), (3, 30, 6, 2.2)]): cloud("nuvem%d" % i, (HX + x, y, z), s, i + 3)
for i in range(40):
    a = i * 0.7; rr_ = 3 + (i % 7) * 0.8
    sphere("florzinha%d" % i, (HX + rr_ * math.cos(a), rr_ * math.sin(a) - 1, 0.95 - 0.02 * rr_ * rr_ / 3), 0.03, [MATS["flor_rosa"], MATS["amarela"], MATS["hortensia"]][i % 3], seg=8)

# ---------------- luzes por cena ----------------
SUN = O["sol"]; FILL = O["preench"]; RIM = O["contorno"]
def light_for(kind, cam_loc, target):
    if kind == "kitchen":
        SUN.rotation_euler = Vector((0.75, 0.55, -0.55)).to_track_quat("-Z", "Y").to_euler(); SUN.data.color = (1.0, 0.86, 0.68); SUN.data.energy = 5.5
    elif kind == "yard":
        SUN.rotation_euler = Vector((-0.45, -0.7, -0.55)).to_track_quat("-Z", "Y").to_euler(); SUN.data.color = (1.0, 0.88, 0.7); SUN.data.energy = 5.0
    else:  # morro: sol baixo atrás, contraluz quente
        SUN.rotation_euler = Vector((0.1, -1.0, -0.25)).to_track_quat("-Z", "Y").to_euler(); SUN.data.color = (1.0, 0.6, 0.38); SUN.data.energy = 4.0
    FILL.location = Vector(cam_loc) + Vector((0.3, 0, 0.9)); FILL.rotation_euler = (Vector(target) - FILL.location).to_track_quat("-Z", "Y").to_euler()
    FILL.data.energy = 140 if kind == "kitchen" else 110; FILL.data.color = (1.0, 0.9, 0.8) if kind != "hill" else (1.0, 0.75, 0.7)
    RIM.data.energy = 140 if kind == "kitchen" else 0

CAM = O["cam"]
def camera(loc, target, lens=26, focus=None):
    CAM.location = Vector(loc); CAM.rotation_euler = (Vector(target) - CAM.location).to_track_quat("-Z", "Y").to_euler(); CAM.data.lens = lens
    CAM.data.dof.focus_distance = ((Vector(focus) if focus else Vector(target)) - CAM.location).length
def move(a, b, u, la, lb, lens=(26, 26), focus=None):
    k = sm(u); camera(lerpv(a, b, k), lerpv(la, lb, k), lerp(lens[0], lens[1], k), focus)
    return lerpv(a, b, k), lerpv(la, lb, k)

# ---------------- posições padrão (cozinha) ----------------
K = {"pd": ((-0.5, 0.45, 0), 0.45), "ll": ((CX, CY - 0.06, 0.25), -0.75), "vo": ((0.15, 3.3, 0), math.radians(160)), "bz": ((2.55, 4.3, 1.12), math.radians(-18))}
PAPER = O["desenho"]
def kitchen_cast(t):
    EXTRA_HIDE.clear()
    place("pd_raiz", *K["pd"]); place("ll_raiz", *K["ll"]); place("vo_raiz", *K["vo"]); place("bz_raiz", *K["bz"]); place("ls_raiz", (60, 0, 0), 0, False)
    O["copo"].hide_render = O["leite_copo"].hide_render = False; PAPER.hide_render = False
    O["cesto_raiz"].location = (40, 0, 0); show("cesto_raiz", False)
    O["vo_pivo"].rotation_euler = (0, 0, math.radians(5 * math.sin(t * 1.1)))
    arms_rest("pd_"); arms_rest("ll_")
    # vó mexendo a frigideira
    O["vo_mao1"].location.x = 0.12 + 0.03 * math.sin(t * 5)
def outside_cast(where, t, bz_in_basket=True):
    EXTRA_HIDE.clear(); EXTRA_HIDE.update({"desenho", "copo", "leite_copo"})
    PAPER.hide_render = True; O["copo"].hide_render = O["leite_copo"].hide_render = True
    place("ll_raiz", (60, 0, 0), 0, False); show("cesto_raiz", True)
    for n in HIDDEN["bz_raiz"]:
        if n.startswith(("bz_corpo", "bz_mancha", "bz_rabo", "bz_perna", "bz_casco")): O[n].hide_render = bz_in_basket
    arms_rest("pd_"); arms_rest("ls_")

# ---------------- cenas ----------------
T = lambda i: LJ["lines"][i]["t0"] - 0.08
SHOTS = []
def shot(t0):
    def deco(f): SHOTS.append((t0, f)); return f
    return deco

@shot(0.0)
def s_kitchen_wide(t, u):
    kitchen_cast(t); light_for("kitchen", (0.3, -2.3, 1.2), (0.4, 1.6, 0.9))
    move((0.2, -2.6, 1.35), (0.35, -1.6, 1.05), u, (0.3, 1.6, 0.95), (0.6, 1.8, 0.95), (24, 26), focus=(0.2, 2.0, 0.9))
    face("pd_", t, look=(0.2, 0)); face("ll_", t); face("bz_", t)
@shot(4.3)
def s_window(t, u):
    kitchen_cast(t); light_for("kitchen", (1.9, 2.2, 1.3), (2.55, 4.3, 1.25))
    move((1.7, 2.0, 1.32), (2.05, 2.75, 1.3), u, (2.5, 4.3, 1.25), (2.55, 4.3, 1.27), (35, 40))
    face("bz_", t, turn=-10 + 20 * sm((t - 5.5) / 0.6)); face("ll_", t)
@shot(T(1))
def s_pedro(t, u):
    kitchen_cast(t); light_for("kitchen", (0.0, -1.4, 1.0), (-0.3, 0.5, 0.8))
    move((-0.05, -1.05, 0.95), (-0.15, -0.65, 0.92), u, (-0.35, 0.5, 0.82), (-0.4, 0.5, 0.84), (30, 32), focus=(-0.5, 0.45, 0.85))
    face("pd_", t, who="P", look=(0.3, 0.05), eyes_big=1.05); face("ll_", t); face("bz_", t)
    O["pd_raiz"].location.z = 0.02 * abs(math.sin(t * 6))  # pulinhos de empolgação
@shot(T(2))
def s_lulu(t, u):
    kitchen_cast(t); light_for("kitchen", (0.5, 0.6, 0.95), (1.05, 1.6, 0.85))
    move((0.5, 0.2, 1.0), (0.56, 0.35, 0.99), u, (1.02, 1.6, 0.9), (1.03, 1.6, 0.9), (36, 40))
    face("ll_", t, who="L", look=(-0.3, 0.1), nod=-6); face("pd_", t)
@shot(T(3))
def s_bolota_susto(t, u):
    kitchen_cast(t); light_for("kitchen", (2.1, 3.2, 1.3), (2.55, 4.3, 1.25))
    move((2.25, 3.25, 1.28), (2.35, 3.45, 1.28), u, (2.55, 4.3, 1.25), (2.55, 4.3, 1.26), (40, 46))
    lt = t - T(3); big = 1.0 + 0.3 * sm((lt - 0.2) / 0.25)
    face("bz_", t, eyes_big=big, lids=False)
    drop = 0.06 * math.sin(min(1, max(0, (lt - 2.1) / 0.9)) * math.pi)  # chupeta escorrega e volta
    O["bz_chup"].location.z = 0.07 - drop; O["bz_argola"].location.z = 0.07 - drop
@shot(T(4))
def s_quintal(t, u):
    lt = t - T(4); outside_cast("yard", t)
    place("pd_raiz", (-1.15, 6.15, 0), math.pi + 0.5); place("ls_raiz", (0.25, 6.35, 0), math.pi - 0.5); place("vo_raiz", (40, 0, 0), 0, False)
    O["cesto_raiz"].location = (-0.45, 6.0, 0); place("bz_raiz", (-0.45, 6.0, 0.38), math.pi)
    n = min(len(BALLS), int(1 + lt * 2.6)); balloons(n)
    light_for("yard", (-0.4, 9.2, 1.2), (-0.45, 6.0, 0.8))
    move((1.2, 9.4, 1.5), (-0.2, 8.9, 1.25), u, (-0.45, 6.0, 0.9), (-0.45, 6.0, 1.0), (28, 30))
    face("pd_", t, look=(0.2, 0.2)); face("ls_", t, look=(-0.2, 0.2)); face("bz_", t, look=(0, 0.3))
    arm_wave("pd_", 1, t * 0.6); arm_wave("ls_", -1, t * 0.5, 0.74)
@shot(T(5))
def s_segura(t, u):
    outside_cast("yard", t); balloons(len(BALLS))
    place("pd_raiz", (-1.15, 6.15, 0), math.pi + 0.5); place("ls_raiz", (0.25, 6.35, 0), math.pi - 0.5)
    O["cesto_raiz"].location = (-0.45, 6.0, 0); place("bz_raiz", (-0.45, 6.0, 0.38), math.pi)
    light_for("yard", (-1.2, 7.7, 1.0), (-1.15, 6.15, 0.8))
    move((-1.2, 7.6, 0.95), (-1.2, 7.35, 0.93), u, (-1.05, 6.15, 0.82), (-1.05, 6.15, 0.82), (38, 40))
    face("pd_", t, who="P", look=(0.4, 0)); arm("pd_", 1, (0.22, -0.1, 0.62), (0.3, -0.2, 0.72))
@shot(T(6))
def s_sobe(t, u):
    lt = t - T(6); outside_cast("yard", t); balloons(len(BALLS))
    place("pd_raiz", (-1.15, 6.15, 0), math.pi + 0.5); place("ls_raiz", (0.25, 6.35, 0), math.pi - 0.5)
    up = 0.22 * sm((lt - 1.2) / 1.2); sway = 0.08 * math.sin(lt * 4) * min(1, lt)
    O["cesto_raiz"].location = (-0.45, 6.0, up); O["cesto_raiz"].rotation_euler = (sway, sway * 0.5, 0)
    place("bz_raiz", (-0.45, 6.0, 0.38 + up), math.pi); O["bz_raiz"].rotation_euler = (sway, sway * 0.5, math.pi)
    light_for("yard", (-0.4, 9.0, 1.0), (-0.45, 6.0, 1.0))
    move((-0.45, 8.6, 0.6), (-0.45, 8.4, 0.75), u, (-0.45, 6.0, 1.1), (-0.45, 6.0, 1.2), (28, 28))
    face("pd_", t, eyes_big=1.15, look=(0.3, 0.3)); face("ls_", t, eyes_big=1.15, look=(-0.3, 0.3)); face("bz_", t, eyes_big=1.2, lids=False)
    arm_wave("pd_", 1, t); arm_wave("ls_", -1, t, 0.74)
@shot(T(7))
def s_pof(t, u):
    lt = t - T(7); outside_cast("yard", t)
    popped = sum(1 for p in POP if t >= p); balloons(len(BALLS), popped); confetti(t)
    place("pd_raiz", (-1.15, 6.15, 0), math.pi + 0.5); place("ls_raiz", (0.25, 6.35, 0), math.pi - 0.5)
    sh = sum(0.03 * math.exp(-(t - p) * 8) * math.sin((t - p) * 60) for p in POP if t >= p)
    O["cesto_raiz"].location = (-0.45, 6.0, 0.22); O["cesto_raiz"].rotation_euler = (0, 0, 0)
    place("bz_raiz", (-0.45, 6.0, 0.6), math.pi)
    light_for("yard", (-0.4, 8.0, 1.3), (-0.45, 6.0, 1.5))
    move((-0.45 + sh, 7.9, 1.2 + sh), (-0.45 + sh, 7.8, 1.2 + sh), u, (-0.45, 6.0, 1.45), (-0.45, 6.0, 1.45), (30, 32))
    face("bz_", t, eyes_big=1.0 + 0.25 * (popped > 0), lids=False); face("pd_", t, eyes_big=1.2); face("ls_", t, eyes_big=1.2)
@shot(T(8))
def s_desce(t, u):
    lt = t - T(8); outside_cast("yard", t); balloons(len(BALLS) - 3); confetti(-1)
    place("pd_raiz", (-1.15, 6.15, 0), math.pi + 0.5); place("ls_raiz", (0.25, 6.35, 0), math.pi - 0.5)
    up = 0.22 * (1 - sm(lt / 2.2)); O["cesto_raiz"].location = (-0.45, 6.0, up); place("bz_raiz", (-0.45, 6.0, 0.38 + up), math.pi)
    light_for("yard", (-0.45, 7.6, 0.8), (-0.45, 6.0, 0.6))
    move((-0.45, 7.3, 0.75), (-0.45, 7.05, 0.7), u, (-0.45, 6.0, 0.62), (-0.45, 6.0, 0.6), (40, 44))
    face("bz_", t, nod=12 * sm((lt - 1.5) / 0.6), look=(0, -0.4)); face("pd_", t); face("ls_", t)
@shot(T(9))
def s_vo_chama(t, u):
    outside_cast("yard", t); balloons(len(BALLS) - 3)
    place("vo_raiz", (-1.75, 4.75, 0), math.pi); place("pd_raiz", (-1.15, 6.15, 0), math.pi + 0.5); place("ls_raiz", (0.25, 6.35, 0), math.pi - 0.5)
    O["cesto_raiz"].location = (-0.45, 6.0, 0); place("bz_raiz", (-0.45, 6.0, 0.38), math.pi)
    light_for("yard", (-1.6, 6.6, 1.5), (-1.75, 4.75, 1.3))
    move((-1.5, 6.9, 1.45), (-1.55, 6.6, 1.45), u, (-1.75, 4.75, 1.3), (-1.75, 4.75, 1.32), (34, 36))
    face("vo_", t, who="V")
    O["vo_braco1"].hide_render = False
@shot(T(10))
def s_morro(t, u):
    lt = t - T(10); outside_cast("hill", t, bz_in_basket=False); show("cesto_raiz", False); confetti(-1)
    walk = sm(lt / 3.2); z = 1.0
    place("vo_raiz", (HX - 0.9, lerp(-2.2, -0.2, walk), z - 0.08), 0); place("pd_raiz", (HX - 0.2, lerp(-2.0, 0.0, walk), z - 0.02), 0)
    place("ls_raiz", (HX + 0.35, lerp(-1.9, 0.1, walk), z - 0.02), 0); place("bz_raiz", (HX + 0.95, lerp(-1.8, 0.2, walk), z + 0.47), 0)
    for r in ("vo_raiz", "pd_raiz", "ls_raiz", "bz_raiz"): O[r].location.z += 0.025 * abs(math.sin(t * 7 + len(r))) * (1 - walk)
    O["vo_raiz"].rotation_euler.z = math.pi; O["pd_raiz"].rotation_euler.z = math.pi; O["ls_raiz"].rotation_euler.z = math.pi; O["bz_raiz"].rotation_euler.z = math.pi
    light_for("hill", (HX, -6, 1.6), (HX, 0, 1.4))
    move((HX + 0.2, -6.5, 1.0), (HX + 0.1, -5.0, 1.7), u, (HX, 2, 1.8), (HX, 2, 2.2), (30, 32))
    face("pd_", t); face("ls_", t); face("bz_", t); face("vo_", t)
def hill_group(t):
    outside_cast("hill", t, bz_in_basket=False); show("cesto_raiz", False); confetti(-1)
    place("vo_raiz", (HX - 0.6, 0.0, 0.92), 0); place("pd_raiz", (HX - 0.05, -0.15, 0.98), 0.15); place("ls_raiz", (HX + 0.45, -0.1, 0.98), -0.1)
    place("bz_raiz", (HX + 0.85, 0.05, 1.46), 0.35)
@shot(T(11))
def s_lambe(t, u):
    lt = t - T(11); hill_group(t)
    light_for("hill", (HX + 0.9, -1.2, 1.6), (HX + 0.85, 0.1, 1.8))
    move((HX + 1.6, -1.25, 1.62), (HX + 1.5, -0.95, 1.68), u, (HX + 0.95, 0.3, 1.82), (HX + 0.88, 0.4, 1.9), (30, 32))
    lick = sm((lt - 2.0) / 0.5) * (1 - sm((lt - 3.6) / 0.4))
    O["bz_lingua"].hide_render = lick < 0.1; O["bz_lingua"].scale.y = 1.4 * (0.6 + lick)
    O["bz_chup"].hide_render = O["bz_argola"].hide_render = lick > 0.1
    face("bz_", t, nod=-18 * sm((lt - 1.0) / 0.8), eyes_big=1.1, lids=False); face("ls_", t, look=(0.3, 0.4)); face("pd_", t, look=(0.4, 0.4))
@shot(T(12))
def s_vo_fala(t, u):
    hill_group(t); O["bz_chup"].hide_render = O["bz_argola"].hide_render = False; O["bz_lingua"].hide_render = True
    light_for("hill", (HX - 0.1, -2.6, 1.5), (HX - 0.1, 0, 1.6))
    move((HX - 0.3, -2.9, 1.45), (HX - 0.25, -2.2, 1.45), u, (HX - 0.15, 0.0, 1.62), (HX - 0.2, 0.0, 1.68), (32, 34), focus=(HX - 0.6, 0, 1.9))
    face("vo_", t, who="V"); face("pd_", t, look=(-0.4, 0.2)); face("ls_", t, look=(-0.5, 0.2)); face("bz_", t, look=(-0.5, 0))
@shot(T(13))
def s_fim(t, u):
    hill_group(t); O["bz_chup"].hide_render = O["bz_argola"].hide_render = False; O["bz_lingua"].hide_render = True
    light_for("hill", (HX + 0.3, -1.6, 1.4), (HX + 0.45, 0, 1.6))
    move((HX + 0.4, -1.3, 1.6), (HX + 0.3, -2.4, 1.6), u, (HX + 0.4, 0.0, 1.62), (HX + 0.15, 0.0, 1.7), (36, 32))
    face("ls_", t, who="L", eyes_big=1.05); face("pd_", t, look=(0.5, 0.1)); face("vo_", t); face("bz_", t)
    arm_wave("ls_", 1, t, 0.74)

# ---------------- render ----------------
if not os.environ.get("ANIM_LIB"):
    scn.render.use_persistent_data = True
    N = int(math.ceil(DUR * FPS))
    frames = range(N)
    if SEL:
        if "-" in SEL: a, b = map(int, SEL.split("-")); frames = range(a, min(b + 1, N))
        else: frames = [int(x) for x in SEL.split(",")]
    starts = [s[0] for s in SHOTS] + [DUR]
    for f in frames:
        out = os.path.join(OUTDIR, "f%04d.png" % f)
        if os.path.exists(out) and not SEL: continue
        t = f / FPS
        i = max(k for k in range(len(SHOTS)) if starts[k] <= t)
        t0, fn = SHOTS[i]; u = (t - t0) / max(0.01, starts[i + 1] - t0)
        fn(t, u)
        scn.render.filepath = out
        bpy.ops.render.render(write_still=True)
        print("QUADRO", f, "cena", i, flush=True)
