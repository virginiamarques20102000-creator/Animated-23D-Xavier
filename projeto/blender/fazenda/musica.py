# "A Turma do Bolota" — clipe musical 3D (abertura de desenho): a turma canta e dança no quintal.
# Reaproveita cena.py + anim.py (personagens, quintal, bexigas, confete) e anima tudo no ritmo da música.
# Uso: python3 musica.py <musica.wav> <roteiro.json> <pasta_saida> [fps=12] [W=960] [H=540] [spp=6] [quadros]
# roteiro.json: {"bpm": 128, "beat0": 0.0, "dur": 60, "secoes": [{"t0": 0, "nome": "Intro", "cantam": ["pd","ls"]}, ...]}
import os, sys, json, math, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
M_SONG, M_ROT, M_OUT = sys.argv[1], sys.argv[2], sys.argv[3]
M_FPS = int(sys.argv[4]) if len(sys.argv) > 4 else 12
W_, H_, SPP_ = (sys.argv[5:8] + ["960", "540", "6"][len(sys.argv[5:8]):])
M_SEL = sys.argv[8] if len(sys.argv) > 8 else None
os.environ["ANIM_LIB"] = "1"; sys.argv = ["anim.py", "/tmp/anim_lib", "12", W_, H_, SPP_]
__file__ = os.path.join(HERE, "anim.py")
exec(open(os.path.join(HERE, "anim.py")).read())
os.makedirs(M_OUT, exist_ok=True)
R = json.load(open(M_ROT)); BPM = R["bpm"]; B0 = R.get("beat0", 0.0); DURM = R["dur"]; SEC = R["secoes"]

# ---------------- música → energia da voz (faixa 250–3500 Hz) e batida ----------------
def env_of(filt):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", M_SONG, "-af", filt, "-f", "s16le", "-ac", "1", "-ar", "48000", "-"])
    a = np.frombuffer(raw, np.int16).astype(float) / 32768
    n = len(a) // 480; v = np.sqrt((a[: n * 480].reshape(n, 480) ** 2).mean(1)); return v
VOX = env_of("highpass=f=250,lowpass=f=3500")
LOW = env_of("lowpass=f=150")
VOX = VOX - np.convolve(VOX, np.ones(80) / 80, "same") * 0.7  # tira o fundo contínuo da banda
VOX = np.clip(VOX / np.percentile(VOX[VOX > 0], 92), 0, 1)
def SING(t):
    i = int(t * 100); return float(VOX[max(0, i - 2):i + 3].mean()) if i < len(VOX) else 0.0
def sec_at(t):
    s = SEC[0]
    for x in SEC:
        if x["t0"] <= t: s = x
    return s
def beat(t): return (t - B0) * BPM / 60.0

# ---------------- decoração de festa: varal de bandeirinhas + bexigas soltas ----------------
FLAG_C = ["#e2453c", "#ffd23a", "#3a8cf0", "#4fbf5a", "#f070b0", "#ff8a2a"]
def bunting(name, a, b, n, sag):
    a, b = Vector(a), Vector(b); pts = []
    for k in range(n + 1):
        u = k / n; p = a.lerp(b, u); p.z -= sag * 4 * u * (1 - u); pts.append(p)
    tube(name + "_fio", [tuple(p) for p in pts[:: max(1, n // 6)]] + [tuple(pts[-1])], 0.006, mat("fio_b", hexc("#f4f1ea"), 0.6))
    for k in range(n):
        p = pts[k].lerp(pts[k + 1], 0.5); d = (pts[k + 1] - pts[k]).normalized()
        me = bpy.data.meshes.new(name + "m%d" % k); w = 0.09
        me.from_pydata([tuple(p - d * w), tuple(p + d * w), tuple(p + Vector((0, 0, -0.2)))], [], [(0, 1, 2)])
        ob = bpy.data.objects.new(name + "%d" % k, me); bpy.context.collection.objects.link(ob)
        sol = ob.modifiers.new("e", "SOLIDIFY"); sol.thickness = 0.008
        ob.data.materials.append(mat("band%d" % (k % 6), hexc(FLAG_C[k % 6]), 0.6, sss=0.2))
bunting("band1", (-2.6, 5.0, 2.25), (1.4, 7.4, 2.1), 16, 0.35)
bunting("band2", (-2.4, 7.6, 2.2), (1.0, 4.95, 2.2), 14, 0.3)
EXTRA_B = []
for i, (x, y, c) in enumerate([(-2.3, 5.6, "#ffd23a"), (-2.15, 5.75, "#3a8cf0"), (-2.4, 5.8, "#f070b0"), (1.25, 5.7, "#e2453c"), (1.4, 5.85, "#4fbf5a"), (1.15, 5.9, "#9a6af0")]):
    z = 1.35 + 0.18 * (i % 3)
    b = sphere("bx_solta%d" % i, (x, y, z), 0.15, mat("bxs%d" % i, hexc(c), 0.18, coat=1.0, sss=0.3), scale=(1, 1, 1.18))
    tube("bx_fio%d" % i, [(x, y, z - 0.18), (x + 0.03, y, z - 0.7), (x - 0.02 + (0.4 if x > 0 else -0.1), y, 0.02)], 0.003, mat("fio", hexc("#f4f1ea"), 0.6))
    EXTRA_B.append((b, Vector((x, y, z))))

# ---------------- a turma em fila, de frente para a câmera ----------------
GY = 6.3
POS = {"vo": (-1.45, GY + 0.05), "pd": (-0.72, GY + 0.15), "ls": (-0.08, GY + 0.2), "bz": (0.62, GY + 0.1)}
HK = {"pd_": 0.8, "ls_": 0.74}
def vo_arm(s, elbow, wrist):
    cu = O["vo_braco%d" % s].data.splines[0]; cu.points[1].co = (*elbow, 1); cu.points[2].co = (*wrist, 1)
    O["vo_mao%d" % s].location = Vector(wrist) + Vector((0, -0.04, 0))
VO_H = 1.42
def dance_kid(p, t, b, move, k=1.0):
    """passos por compasso: pump (braço alternado), palmas, maos_alto, onda"""
    H = HK[p]; ph = b * math.pi
    for s in (-1, 1):
        if move == "palmas":
            c = abs(math.sin(ph)); arm(p, s, (s * 0.22, -0.1, H - 0.3), (s * (0.02 + 0.12 * c), -0.22, H - 0.22 + 0.04 * c))
        elif move == "maos_alto":
            w = math.sin(ph + (0 if s > 0 else math.pi)) * 0.06
            arm(p, s, (s * 0.24, -0.03, H - 0.12), (s * (0.27 + w), -0.05, H + 0.12))
        elif move == "onda":
            arm_wave(p, s, t + (0.3 if s > 0 else 0), H)
        else:  # pump
            up = max(0, math.sin(ph + (0 if s > 0 else math.pi)))
            arm(p, s, (s * 0.22, -0.08, H - 0.3 + 0.1 * up), (s * 0.2, -0.16 - 0.04 * up, H - 0.22 + 0.32 * up))
def bob(root, b, amp=0.045, sway=0.12, off=0.0):
    ph = (b + off) * math.pi
    O[root].location.z += amp * abs(math.sin(ph))
    O[root].rotation_euler.z += sway * math.sin(ph / 2)
MOVES = ["pump", "palmas", "maos_alto", "onda"]

def cast(t):
    b = beat(t); sc = sec_at(t); bar = int(b // 4)
    outside_cast("yard", t, bz_in_basket=False); balloons(0); show("cesto_raiz", False)
    EXTRA_HIDE.add("vo_cabelo_x")
    place("vo_raiz", (*POS["vo"], 0), math.pi); place("pd_raiz", (*POS["pd"], 0), math.pi + 0.12)
    place("ls_raiz", (*POS["ls"], 0), math.pi - 0.1); place("bz_raiz", (*POS["bz"], 0.47), math.pi - 0.35)
    energy = 1.0 if sc["nome"].lower().startswith(("refr", "final")) else 0.7
    bob("pd_raiz", b, 0.05 * energy); bob("ls_raiz", b, 0.06 * energy, off=0.5); bob("vo_raiz", b, 0.025, 0.08)
    # Bolota pula no tempo e balança o rabo
    hop = abs(math.sin(b * math.pi)) * (0.08 if energy > 0.9 else 0.04); O["bz_raiz"].location.z += hop
    O["bz_rabo"].rotation_euler.z = 0.5 * math.sin(b * math.pi * 2)
    mv = sc.get("passo") or MOVES[bar % len(MOVES)]
    if energy > 0.9 and bar % 2 == 0: mv = "maos_alto"
    dance_kid("pd_", t, b, mv); dance_kid("ls_", t, b + 0.5, MOVES[(bar + 1) % 4] if mv != "maos_alto" else "maos_alto")
    # vó bate palmas no tempo
    c = abs(math.sin(b * math.pi))
    for s in (-1, 1): vo_arm(s, (s * 0.26, -0.12, VO_H - 0.52), (s * (0.03 + 0.12 * c), -0.3, VO_H - 0.42))
    who = set(sc.get("cantam", []))
    e = SING(t)
    for p, k in (("pd_", "pd"), ("ls_", "ls"), ("vo_", "vo"), ("bz_", "bz")):
        sing = k in who
        cut = O.get(p + "corte")
        face(p, t, nod=(6 * math.sin(b * math.pi) if p != "bz_" else 10 * math.sin(b * math.pi)), turn=4 * math.sin(b * math.pi / 2))
        if cut: cut.scale.z = cut["h0"] * ((0.5 + 1.1 * e) if sing else 0.6)
    # bexigas soltas balançam
    for i, (bb, p0) in enumerate(EXTRA_B): bb.location = p0 + Vector((0.04 * math.sin(t * 1.3 + i), 0, 0.03 * math.sin(t * 2 + i)))
    # confete caindo no refrão
    for i, c_ in enumerate(CONF):
        if energy > 0.9:
            ph = (t * 0.35 + i * 0.137) % 1.0
            c_.location = (-1.9 + (i * 0.71) % 3.0 + 0.1 * math.sin(t * 2 + i), GY - 0.4 + (i * 0.37) % 1.4, 2.4 - ph * 2.4); c_.hide_render = False
        else: c_.hide_render = True

# ---------------- câmeras: um plano a cada 2 compassos ----------------
CX0 = -0.4
def cam_for(t):
    b = beat(t); k = int(max(0, b) // 8); u = (max(0, b) % 8) / 8; sc = sec_at(t)
    if t < 2.0:  # abre do céu descendo para a turma
        uu = sm(t / 2.0); camera(lerpv((CX0, 10.5, 3.2), (CX0, 9.6, 1.4), uu), lerpv((CX0, 6.0, 3.0), (CX0, 6.3, 0.9), uu), 24); return
    shots = [
        lambda u: move((CX0 - 1.0, 9.4, 1.2), (CX0 + 1.0, 9.4, 1.25), u, (CX0, GY, 0.85), (CX0, GY, 0.85), (26, 26)),  # geral passando
        lambda u: move((-0.72, 8.2, 1.0), (-0.6, 8.0, 0.97), u, (-0.72, GY, 0.78), (-0.72, GY, 0.78), (40, 42), focus=(-0.72, GY, 0.85)),  # Pedro
        lambda u: move((-0.08, 8.15, 0.95), (0.02, 7.95, 0.93), u, (-0.08, GY, 0.72), (-0.08, GY, 0.72), (40, 42), focus=(-0.08, GY, 0.78)),  # Lulu
        lambda u: move((0.85, 7.9, 0.9), (0.6, 7.75, 0.95), u, (0.62, GY, 0.75), (0.62, GY, 0.78), (38, 40), focus=(0.62, GY - 0.1, 0.78)),  # Bolota
        lambda u: move((CX0 + 0.3, 8.1, 0.35), (CX0 - 0.3, 8.0, 0.4), u, (CX0, GY, 1.0), (CX0, GY, 1.05), (22, 22)),  # baixo, heroico
        lambda u: move((-1.45, 8.5, 1.5), (-1.3, 8.3, 1.45), u, (-1.45, GY, 1.15), (-1.45, GY, 1.18), (36, 38), focus=(-1.45, GY, 1.3)),  # Vó
        lambda u: move((CX0 + 2.0, 8.6, 1.6), (CX0 - 2.0, 8.6, 1.6), u, (CX0, GY, 0.85), (CX0, GY, 0.85), (24, 24)),  # arco largo
    ]
    order = sc.get("planos") or list(range(len(shots)))
    shots[order[k % len(order)]](u)

def render_all():
    scn.render.use_persistent_data = True
    N = int(math.ceil(DURM * M_FPS)); frames = range(N)
    if M_SEL:
        frames = range(*(lambda a, b: (a, min(b + 1, N)))(*map(int, M_SEL.split("-")))) if "-" in M_SEL else [int(x) for x in M_SEL.split(",")]
    for f in frames:
        out = os.path.join(M_OUT, "f%04d.png" % f)
        if os.path.exists(out) and not M_SEL: continue
        t = f / M_FPS
        cast(t); cam_for(t); light_for("yard", tuple(CAM.location), (CX0, GY, 0.9))
        scn.render.filepath = out; bpy.ops.render.render(write_still=True)
        print("QUADRO", f, flush=True)
render_all()
