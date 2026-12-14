"""vidro: "A CASA DE VIDRO" challenge show (9:16, ~58 s) - the user is the host on his own stand.
Eight contestants locked in a glass house: it shrinks every hour (challenge 1), slime rain (challenge 2),
hoisted above the clouds on a crane (challenge 3). Contestants talk; the host only announces."""
from shotkit import *
from rbx import story, skins, skins2
from rbx.story import *
import math, random
from mathutils import Vector

V = Video(__file__)
story.bind(V)
TEX = W.TEX
CASE_P = (11.5, -9.0, 0.0)
INK = None

def prize(t_open=None, loc=CASE_P):
    """Pedestal + briefcase full of money. t_open = when the lid pops open."""
    x, y, _ = loc
    cyl("ped", 1.5, 3.0, (x, y, 1.5), mat("ped", hexc("#f4f0ff"), 0.3), 32, bev=0.1)
    cyl("ped_band", 1.55, 0.35, (x, y, 2.6), mat("rim", hexc("#ffd23c"), 0.35, 0.3), 32)
    Mc = mat("case", hexc("#2a2a33"), 0.35, metal=0.5)
    base = box("case", (2.6, 1.6, 0.5), (x, y, 3.25), Mc, 0.08)
    Mbill = img_mat("dz_bill", os.path.join(TEX, "dz_bill.png"), 0.6)
    for i in range(3):
        for j in range(2):
            box(f"bills{i}{j}", (0.7, 0.62, 0.36), (x - 0.8 + i * 0.8, y - 0.36 + j * 0.72, 3.42), Mbill, 0.02)
    hinge = empty("case_hinge", (x, y + 0.8, 3.5))
    box("case_lid", (2.6, 1.6, 0.25), (0, -0.8, 0.12), Mc, 0.08, parent=hinge)
    box("case_handle", (0.8, 0.15, 0.25), (0, -1.62, 0.1), mat("gold", hexc("#e8b830"), 0.25, 0.8), 0.04, parent=hinge)
    glow = light("case_glow", "POINT", (x, y, 4.2), 0, (1.0, 0.85, 0.4), 0.5)
    if t_open is None:
        hinge.rotation_euler[0] = math.radians(-105)
        glow.data.energy = 300
    else:
        key(hinge, "rotation_euler", F(t_open), (0, 0, 0))
        key(hinge, "rotation_euler", F(t_open + 0.18), (math.radians(-120), 0, 0))
        key(hinge, "rotation_euler", F(t_open + 0.32), (math.radians(-105), 0, 0))
        glow.data.energy = 0
        glow.data.keyframe_insert("energy", frame=F(t_open))
        glow.data.energy = 400
        glow.data.keyframe_insert("energy", frame=F(t_open + 0.2))
    return (x, y, 3.6)



def host(t0, t1, expr="grin"):
    ch = skins.host()
    ch.root.scale = tuple(v * CS for v in ch.root.scale)
    return story._live(ch, t0, t1, expr)



def contestant(key, t0, t1, expr="neutral"):
    """A contestant with a premium skin and a numbered chest badge (1..10 in skins.ORDER)."""
    ch = skins2.make(key)
    num = skins2.ORDER.index(key) + 1
    if True:                               # Rafa's jersey already shows his 9
        cyl(ch.name + "_badge", 0.36, 0.06, (0.52, -0.62, 1.55), mat("badge", hexc("#ffffff"), 0.4), 28,
            rot=(90, 0, 0), parent=ch.hip, coll=ch.coll)
        text(ch.name + "_num", str(num), (0.52, -0.66, 1.54), 0.42, mat("ink", hexc("#18181f"), 0.6), extrude=0.01,
             coll=ch.coll, parent=ch.hip, font=skins.FONT)
    ch.root.scale = tuple(v * CS for v in ch.root.scale)
    return story._live(ch, t0, t1, expr)



def polar(deg, r):
    a = math.radians(deg)
    return (round(math.cos(a) * r, 3), round(math.sin(a) * r, 3), 0.0)



def E(i):
    return V.words[i]["end"]



def ST(i, t0, t1, desc=""):
    """Shot keyed by raw times (for the silent action beats)."""
    def deco(fn):
        V.shot(i, t0, t1, desc)(lambda: (random.seed(i), fn(t0, t1)))
        return fn
    return deco



def sweat(c):
    """Two sweat drops on the head that slide down and loop."""
    Ms = mat("sweat", hexc("#9fdcff"), 0.05, emit=hexc("#9fdcff"), estr=0.6)
    for k, (x, z) in enumerate(((0.66, 0.35), (-0.64, 0.15))):
        d = sphere(f"{c.name}_sweat{k}", 0.11, (x, -0.45, z), Ms, (0.8, 0.8, 1.3), parent=c.head, coll=c.coll, seg=10)
        noise(d, "location", 2, 0.12, 6)



def sweat2(c):
    Ms = mat("sweat", hexc("#9fdcff"), 0.05, emit=hexc("#9fdcff"), estr=0.6)
    for k, (x, z) in enumerate(((0.42, 0.12), (-0.44, 0.02))):
        d = sphere(f"{c.name}_sweatb{k}", 0.09, (x, -0.66, z), Ms, (0.8, 0.8, 1.3), parent=c.head, coll=c.coll, seg=10)
        noise(d, "location", 2, 0.18, 4 + k)



def tired(c, t, k=1.0):
    """Exhausted after hours standing: bent over, hands near the knees, knees bent, panting, sweat."""
    c.act(t, "slump", strength=0.8 * k, expr="sleepy")
    c.pose(t + 0.25, hipz=-0.45 * k, legL=(26 * k, 0), legR=(26 * k, 0), torso=(0, 12 * k, 0), head=(0, 6 * k, 0),
           armL=(22 * k, 14), armR=(22 * k, 14))
    c.face(t + 0.3, eyes="half", mouth="ah")
    noise(c.hip, "location", 2, 0.07 * k, 4)            # fast panting
    noise(c.neck, "rotation_euler", 0, 0.06 * k, 5)
    sweat(c)
    sweat2(c)



def cash(ch):
    """A fat stack of money in the right hand."""
    root = empty(ch.name + "_cash", (0, -0.3, -1.5), parent=ch.shR, coll=ch.coll)
    Mbill = img_mat("dz_bill", os.path.join(TEX, "dz_bill.png"), 0.6)
    for i in range(4):
        box(f"{ch.name}_bill{i}", (0.9, 0.5, 0.18), (0, -0.05 * i, 0.2 * i - 0.3), Mbill, 0.02, parent=root, coll=ch.coll)
    card(ch.name + "_tag", 1.6, 0.8, (0, -0.1, 0.9), img_mat("vd_5mil", os.path.join(TEX, "vd_5mil.png"), 0.4, emit=0.3),
         "-Y", parent=root, coll=ch.coll)
    return root



def chute(c, t, color="#ff5a4a"):
    """Parachute that pops open above the character at t."""
    root = empty(c.name + "_chute", (0, 0, 4.2), parent=c.hip, coll=c.coll)
    can = sphere(c.name + "_canopy", 2.6, (0, 0, 2.2), mat("chute" + color, hexc(color), 0.6), (1, 1, 0.5),
                 parent=root, coll=c.coll, seg=20)
    Ml = mat("chute_line", hexc("#f4f4f4"), 0.5)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        ln = cyl(f"{c.name}_line{k}", 0.03, 2.4, (math.cos(a) * 1.2, math.sin(a) * 1.2, 1.0), Ml, 6, parent=root, coll=c.coll)
        ln.rotation_euler = (math.radians(-28 * math.sin(a)), math.radians(28 * math.cos(a)), 0)
    root.scale = (0.01,) * 3
    root.keyframe_insert("scale", frame=F(t))
    root.scale = (1.15,) * 3
    root.keyframe_insert("scale", frame=F(t + 0.18))
    root.scale = (1.0,) * 3
    root.keyframe_insert("scale", frame=F(t + 0.32))
    sfx(t, "pop")
    return root



def night_world(flashes=()):
    W.sky(0.6, top=(0.015, 0.016, 0.02), bottom=(0.17, 0.175, 0.19))
    light("moon", "SUN", (0, 0, 50), 1.6, (0.78, 0.84, 1.0), 2, rot=(55, 0, -25))
    fl = light("flash", "SUN", (0, 0, 60), 0.0, (0.85, 0.9, 1.0), 2, rot=(20, 10, 40))
    for t in flashes:
        fl.data.energy = 0
        fl.data.keyframe_insert("energy", frame=F(t - 0.05))
        fl.data.energy = 9
        fl.data.keyframe_insert("energy", frame=F(t))
        fl.data.energy = 2
        fl.data.keyframe_insert("energy", frame=F(t + 0.08))
        fl.data.energy = 7
        fl.data.keyframe_insert("energy", frame=F(t + 0.14))
        fl.data.energy = 0
        fl.data.keyframe_insert("energy", frame=F(t + 0.4))
        sfx(t + 0.1, "boom", 0.45)



def grey_clouds(z, n=46, spread=70, seed=2, sea=True):
    mat("cloud_white", (0.42, 0.44, 0.48), 0.95, emit=(0.1, 0.1, 0.12), estr=0.4)
    W.cloud_field("gc", (0, 0, z), (spread, spread, 3), n, seed=seed, scale=(2.2, 4.2))
    if sea:
        plane("cloud_sea", 2 * HALL_X - 2, HALL_Y1 - HALL_Y0 - 2, (0, (HALL_Y0 + HALL_Y1) / 2, z - 2.0), mat("cloud_sea", (0.3, 0.32, 0.35), 0.95, emit=(0.06, 0.06, 0.07), estr=0.3))



def white_clouds(z, n=46, spread=70, seed=2):
    mat("cloud_white", (0.98, 0.9, 0.82), 0.9, emit=(0.9, 0.6, 0.4), estr=0.25)
    W.cloud_field("wc", (0, 0, z), (spread, spread, 3), n, seed=seed, scale=(2.2, 4.2))
    plane("cloud_sea", 2 * HALL_X - 2, HALL_Y1 - HALL_Y0 - 2, (0, (HALL_Y0 + HALL_Y1) / 2, z - 2.0), mat("cloud_sea", (0.95, 0.8, 0.7), 0.95, emit=(0.8, 0.5, 0.35), estr=0.25))




# ================================================================== the giant hall (indoor TV studio)
HALL_X, HALL_Y0, HALL_Y1, HALL_H = 72.0, -95.0, 72.0, 100.0
CS = 0.75                            # character scale: the house and the hall read huge around them
HZ = 4.62 * CS                       # root -> head centre


def _aim(ob, src, dst):
    d = Vector(src) - Vector(dst)
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def hall(mode="show", fz=0.0, flashes=(), screen="vd_show"):
    """Giant dark studio hall: glossy floor with a neon grid, round neon stage, a huge LED screen on the
    back wall, light strips, audience tiers with phone lights, ceiling trusses with coloured spots and
    visible beams. mode: show (party colours), storm (dim blue, strobe flashes), gold (winner)."""
    W.sky(0.2, top=(0.006, 0.004, 0.02), bottom=(0.03, 0.015, 0.06))
    cy, ly = (HALL_Y0 + HALL_Y1) / 2, HALL_Y1 - HALL_Y0
    plane("hall_floor", 2 * HALL_X, ly, (0, cy, -0.02), mat("hall_floor", hexc("#140c30"), 0.16, 0.4))
    grid_c = {"show": "#2ad4ff", "storm": "#3a5cff", "gold": "#ffc23a"}[mode]
    Mg = mat("hall_grid_" + mode, hexc(grid_c), 0.3, emit=hexc(grid_c), estr=1.6)
    for i in range(-5, 6):
        box(f"gx{i}", (0.12, ly, 0.03), (i * 12, cy, 0.0), Mg, 0.0)
    for j in range(-7, 6):
        box(f"gy{j}", (2 * HALL_X, 0.12, 0.03), (0, j * 12, 0.0), Mg, 0.0)
    # round stage with two neon rings
    rim_c = {"show": "#ff2fd0", "storm": "#5a7cff", "gold": "#ffd23c"}[mode]
    Mrim = mat("hall_rim_" + mode, hexc(rim_c), 0.3, emit=hexc(rim_c), estr=4.0)
    cyl("stage_rim", 26.5, 0.3, (0, 0, -0.06), Mrim, 96)
    cyl("stage", 26.0, 0.36, (0, 0, -0.04), mat("stage", hexc("#24104a"), 0.22, 0.3), 96)
    cyl("stage_ring", 18.4, 0.02, (0, 0, 0.15), Mrim, 96)
    cyl("stage_in", 18.0, 0.02, (0, 0, 0.16), mat("stage", hexc("#24104a"), 0.22, 0.3), 96)
    # walls
    Mw = mat("hall_wall", hexc("#0e0a24"), 0.6)
    box("wall_back", (2 * HALL_X, 1.0, HALL_H), (0, HALL_Y1, HALL_H / 2), Mw, 0.0)
    for sx in (-1, 1):
        box(f"wall_side{sx}", (1.0, ly, HALL_H), (sx * HALL_X, cy, HALL_H / 2), Mw, 0.0)
    plane("ceiling", 2 * HALL_X, ly, (0, cy, HALL_H), Mw)
    # giant LED screen
    sc_e = {"show": 1.3, "storm": 0.5, "gold": 1.6}[mode]
    card("screen", 64, 24, (0, HALL_Y1 - 0.7, 30), img_mat(screen + "_hall", os.path.join(TEX, screen + ".png"), 0.4, emit=sc_e), "-Y")
    box("screen_frame", (66.5, 0.4, 26.5), (0, HALL_Y1 - 0.4, 30), Mrim, 0.0)
    # light strips (vertical on all walls, horizontal bands on the back)
    cols = {"show": ("#2ad4ff", "#ff2fd0", "#9b5cff"), "storm": ("#3a5cff", "#1a2a6a", "#5a7cff"),
            "gold": ("#ffd23c", "#ff9a2a", "#fff0a0")}[mode]
    Ms = [mat(f"strip_{mode}{k}", hexc(c), 0.3, emit=hexc(c), estr=3.0) for k, c in enumerate(cols)]
    for i, x in enumerate(range(-66, 67, 12)):
        if abs(x) > 34:
            box(f"vs_b{i}", (0.7, 0.3, HALL_H), (x, HALL_Y1 - 0.6, HALL_H / 2), Ms[i % 3], 0.0)
    for k, z in enumerate((48, 62, 76, 90)):
        box(f"hs_b{k}", (2 * HALL_X, 0.3, 0.7), (0, HALL_Y1 - 0.6, z), Ms[k % 3], 0.0)
    for sx in (-1, 1):
        for i, y in enumerate(range(-80, 70, 14)):
            box(f"vs_s{sx}{i}", (0.3, 0.7, HALL_H), (sx * (HALL_X - 0.6), y, HALL_H / 2), Ms[(i + 1) % 3], 0.0)
        for k, z in enumerate((40, 60, 80)):
            box(f"hs_s{sx}{k}", (0.3, ly, 0.7), (sx * (HALL_X - 0.6), cy, z), Ms[(k + 2) % 3], 0.0)
    # audience tiers with phone lights
    Mt = mat("tier", hexc("#1c1440"), 0.5)
    Mc = img_mat("vd_crowd", os.path.join(TEX, "vd_crowd.png"), 0.6, emit=0.9 if mode != "storm" else 0.5)
    for sx in (-1, 1):
        for i in range(3):
            top = 4 + i * 7
            x = sx * (52 + i * 5)
            box(f"tier{sx}{i}", (5, 130, top), (x, -12, top / 2), Mt, 0.0)
            box(f"tier_led{sx}{i}", (0.2, 130, 0.3), (x - sx * 2.55, -12, top - 0.2), Ms[i % 3], 0.0)
            for j, y in enumerate((-60, -12, 36)):
                card(f"crowd{sx}{i}{j}", 48, 12, (x - sx * 1.5, y, top + 5.6), Mc, "+X" if sx < 0 else "-X")
    # ceiling trusses, a crane trolley and coloured spots with visible beams
    Mtr = mat("truss", hexc("#2b2b38"), 0.4, metal=0.6)
    zt = HALL_H - 8
    for x in range(-48, 49, 24):
        box(f"trx{x}", (1.2, ly, 1.2), (x, cy, zt), Mtr, 0.05)
    for y in range(-72, 61, 24):
        box(f"try{y}", (2 * HALL_X, 1.2, 1.2), (0, y, zt), Mtr, 0.05)
    box("crane_trolley", (6, 4, 3), (0, 0, zt - 2.2), mat("crane", hexc("#ffc23a"), 0.4, 0.4), 0.1)
    tgt = (0, 0, fz + 4)
    spot_c = {"show": ("#ff2fd0", "#2ad4ff", "#9b5cff", "#ffd23c"), "storm": ("#5a7cff",) * 4,
              "gold": ("#ffd23c", "#fff0a0", "#ff9a2a", "#ffd23c")}[mode]
    beam_a = {"show": 0.07, "storm": 0.035, "gold": 0.09}[mode]
    for i, (x, y) in enumerate(((-36, -24), (36, -24), (-30, 30), (30, 30), (-48, 6), (48, 6))):
        c = spot_c[i % 4]
        src = (x, y, zt - 1)
        dz = Vector(src) - Vector(tgt)
        light(f"spot{i}", "SPOT", src, 90000 if mode != "storm" else 30000, tuple(hexc(c)[:3]), 1.0,
              target=tgt, spot=14, blend=0.4, shadow=False)
        end = Vector(tgt) + dz * ((HF + HH + 3.0) / dz.z)      # beam stops above the house roof
        seg = Vector(src) - end
        L = seg.length
        bm = cyl(f"beam{i}", 4.0, L, tuple(end + seg / 2), mat(f"beam_{mode}{i % 4}", hexc(c), 0.5,
                 emit=hexc(c), estr=1.0, alpha=beam_a), 24, r2=0.6)
        _aim(bm, src, tuple(end))
        bm.visible_shadow = False
    # key / fill / rim for the people
    light("hall_key", "AREA", (0, -16, fz + 30), 16000 if mode != "storm" else 7000,
          (1.0, 0.92, 0.82) if mode != "gold" else (1.0, 0.8, 0.5), 30, rot=(28, 0, 0))
    light("hall_fill", "AREA", (0, -44, fz + 10), 5000, (0.8, 0.75, 1.0), 20, rot=(82, 0, 0), shadow=False)
    light("hall_rim", "AREA", (0, 22, fz + 22), 6000, tuple(hexc(cols[0])[:3]), 20, rot=(-45, 0, 0), shadow=False)
    if flashes:
        fl = light("strobe", "AREA", (0, -20, HALL_H - 4), 0.0, (0.85, 0.9, 1.0), 60, shadow=False)
        for t in flashes:
            fl.data.energy = 0
            fl.data.keyframe_insert("energy", frame=F(t - 0.05))
            fl.data.energy = 90000
            fl.data.keyframe_insert("energy", frame=F(t))
            fl.data.energy = 15000
            fl.data.keyframe_insert("energy", frame=F(t + 0.08))
            fl.data.energy = 70000
            fl.data.keyframe_insert("energy", frame=F(t + 0.14))
            fl.data.energy = 0
            fl.data.keyframe_insert("energy", frame=F(t + 0.4))
            sfx(t + 0.1, "boom", 0.45)


# ================================================================== the glass house
HW, HD, HH = 15.0, 9.4, 10.5        # inner width (x), depth (y), height at scale 1
HF = 0.5                            # floor top
S1, S2 = 0.84, 0.72                 # after the 1st and 2nd "hour"
T_SHR1 = (w(22), w(24) + 0.3)       # "a casa encolhe!"
T_SHR2 = (w(30) + 0.2, w(33) + 0.4)  # while Caio complains
HOUSE_C = (0.0, 0.0)
BASE = {"theo": (-5.4, -2.0), "caio": (-1.8, -2.0), "bia": (1.8, -2.0), "kenji": (5.4, -2.0),
        "nina": (-4.5, 2.3), "leo": (-1.5, 2.3), "duda": (1.5, 2.3), "rafa": (4.5, 2.3)}
CAST = list(BASE)
DOOR_Y = 0.0                        # door in the +X side wall


def hscale(t):
    if t <= T_SHR1[0]:
        return 1.0
    if t <= T_SHR1[1]:
        return 1.0 + (S1 - 1.0) * (t - T_SHR1[0]) / (T_SHR1[1] - T_SHR1[0])
    if t <= T_SHR2[0]:
        return S1
    if t <= T_SHR2[1]:
        return S1 + (S2 - S1) * (t - T_SHR2[0]) / (T_SHR2[1] - T_SHR2[0])
    return S2


def hpos(k, t, s=None):
    s = hscale(t) if s is None else s
    x, y = BASE[k]
    return (x * s, y * s, HF)


def house(t0=None, t1=None, s=None, name="house", loc=(0, 0, 0), door_t=(), slime=None, parent=None, front=True):
    """Glass house: gold frame, glass walls with shine streaks, white floor, a red door in the +X wall.
    s = fixed scale (geometry built at that size); with s None it shrinks with hscale() over t0..t1.
    door_t = times the door swings open (stays open 0.9 s). slime = (t_start, t_full) slime level rising."""
    k = 1.0 if s is None else s
    root = empty(name, loc, parent=parent)
    w_, d_, h_ = HW * k, HD * k, HH
    Mg = mat("glass", hexc("#e8fbff"), 0.02, alpha=0.05, spec=0.9)
    Mf = mat("hframe", hexc("#ffd23c"), 0.25, 0.85)
    Msh = mat("shine", hexc("#ffffff"), 0.1, emit=hexc("#ffffff"), estr=0.8, alpha=0.14)
    box(name + "_base", (w_ + 1.2, d_ + 1.2, HF), (0, 0, HF / 2), mat("hbase", hexc("#1c1236"), 0.3, 0.3), 0.1, parent=root)
    box(name + "_floor", (w_, d_, 0.06), (0, 0, HF + 0.01), mat("hfloor", hexc("#f6f2ff"), 0.4), 0.0, parent=root)
    cyl(name + "_neon", 0.08, 1, (0, 0, 0), Mf, 8, parent=root).hide_render = True
    # glass panes (front/back/left, right wall split around the door)
    if front:
        box(name + "_gF", (w_, 0.08, h_), (0, -d_ / 2, HF + h_ / 2), Mg, 0.0, parent=root)
    box(name + "_gB", (w_, 0.08, h_), (0, d_ / 2, HF + h_ / 2), Mg, 0.0, parent=root)
    box(name + "_gL", (0.08, d_, h_), (-w_ / 2, 0, HF + h_ / 2), Mg, 0.0, parent=root)
    dw = 2.2
    side = (d_ - dw) / 2
    for sy in (-1, 1):
        box(f"{name}_gR{sy}", (0.08, side, h_), (w_ / 2, sy * (dw / 2 + side / 2), HF + h_ / 2), Mg, 0.0, parent=root)
    # shine streaks on the front glass
    for i, (x, sw) in enumerate(((-0.3, 0.3), (0.28, 0.18)) if front else ()):
        st = box(f"{name}_sh{i}", (sw, 0.02, h_ * 0.9), (x * w_, -d_ / 2 - 0.06, HF + h_ / 2), Msh, 0.0, parent=root)
        st.rotation_euler[1] = math.radians(28)
    # gold frame
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"{name}_post{sx}{sy}", (0.3, 0.3, h_), (sx * w_ / 2, sy * d_ / 2, HF + h_ / 2), Mf, 0.04, parent=root)
    for sy in (-1, 1):
        box(f"{name}_topx{sy}", (w_ + 0.3, 0.3, 0.3), (0, sy * d_ / 2, HF + h_), Mf, 0.04, parent=root)
    for sx in (-1, 1):
        box(f"{name}_topy{sx}", (0.3, d_ + 0.3, 0.3), (sx * w_ / 2, 0, HF + h_), Mf, 0.04, parent=root)
        box(f"{name}_boty{sx}", (0.3, d_ + 0.3, 0.3), (sx * w_ / 2, 0, HF + 0.15), Mf, 0.04, parent=root)
    for sy in (-1, 1):
        box(f"{name}_botx{sy}", (w_ + 0.3, 0.3, 0.3), (0, sy * d_ / 2, HF + 0.15), Mf, 0.04, parent=root)
    # door + EXIT sign
    hinge = empty(name + "_hinge", (w_ / 2, -dw / 2, HF), parent=root)
    box(name + "_door", (0.12, dw, 4.6), (0, dw / 2, 2.3), mat("door", hexc("#ff3b4a"), 0.3), 0.04, parent=hinge)
    box(name + "_doorbar", (0.22, 1.2, 0.14), (-0.1, dw / 2 + 0.3, 2.2), Mf, 0.03, parent=hinge)
    card(name + "_exit", 1.8, 0.9, (w_ / 2 + 0.1, 0, HF + 5.3), img_mat("vd_exit", os.path.join(TEX, "vd_exit.png"), 0.4, emit=0.8), "+X", parent=root)
    for td in door_t:
        key(hinge, "rotation_euler", F(td - 0.05), (0, 0, 0))
        key(hinge, "rotation_euler", F(td + 0.15), (0, 0, math.radians(-95)))
        key(hinge, "rotation_euler", F(td + 0.95), (0, 0, math.radians(-95)))
        key(hinge, "rotation_euler", F(td + 1.25), (0, 0, 0))
        sfx(td, "door", 0.8)
    # luxury: neon base trim, red carpet to the door, chandelier, roof sign
    Mn = mat("hneon", hexc("#ff2fd0"), 0.2, emit=hexc("#ff2fd0"), estr=4.0)
    for sy in (-1, 1):
        box(f"{name}_nb{sy}", (w_ + 1.3, 0.14, 0.14), (0, sy * (d_ + 1.2) / 2, HF - 0.05), Mn, 0.0, parent=root)
    for sx in (-1, 1):
        box(f"{name}_nbx{sx}", (0.14, d_ + 1.3, 0.14), (sx * (w_ + 1.2) / 2, 0, HF - 0.05), Mn, 0.0, parent=root)
    box(name + "_carpet", (7.0, 2.6, 0.06), (w_ / 2 + 4.1, 0, 0.03), mat("carpet", hexc("#c8102e"), 0.7), 0.0, parent=root)
    for k in range(2):
        box(f"{name}_step{k}", (0.6, 2.6, HF * (1 - k * 0.5)), (w_ / 2 + 0.9 + k * 0.6, 0, HF * (1 - k * 0.5) / 2), Mf, 0.02, parent=root)
    cz = HF + h_ - 1.6
    cyl(name + "_chrod", 0.05, 1.4, (0, 0, HF + h_ - 0.7), Mf, 8, parent=root)
    sphere(name + "_chand", 0.55, (0, 0, cz), Mf, (1, 1, 0.6), seg=16, parent=root)
    Mbulb = mat("chbulb", hexc("#fff2c0"), 0.2, emit=hexc("#ffe08a"), estr=6.0)
    for k in range(8):
        a = k / 8 * math.tau
        sphere(f"{name}_chb{k}", 0.16, (math.cos(a) * 0.95, math.sin(a) * 0.95, cz - 0.15), Mbulb, seg=8, parent=root)
    if front:
        card(name + "_roofsign", 7.2, 2.7, (0, -d_ / 2 + 0.6, HF + h_ + 1.6), img_mat("vd_show", os.path.join(TEX, "vd_show.png"), 0.4, emit=1.0), "-Y", parent=root)
    # LED strip on the roof edge
    box(name + "_led", (w_ + 0.5, 0.12, 0.12), (0, -d_ / 2 - 0.18, HF + h_ - 0.2), mat("hled", hexc("#2ad4ff"), 0.2, emit=hexc("#2ad4ff"), estr=4.0), 0.0, parent=root)
    if slime:
        ta, tb = slime
        Msl = mat("slime_in", hexc("#7dff2a"), 0.06, emit=hexc("#4ee01a"), estr=0.35, coat=0.6)
        sl = box(name + "_slime", (w_ - 0.15, d_ - 0.15, 1.0), (0, 0, HF), Msl, 0.05, parent=root)
        sl.scale = (1, 1, 0.02)
        sl.keyframe_insert("scale", frame=F(ta))
        sl.scale = (1, 1, 1.5)
        sl.keyframe_insert("scale", frame=F(tb))
        noise(sl, "location", 2, 0.04, 8)
    if s is None and t0 is not None:
        root.scale = (hscale(t0), hscale(t0), 1)
        root.keyframe_insert("scale", frame=F(t0))
        for tk in (T_SHR1[0], T_SHR1[1], T_SHR2[0], T_SHR2[1]):
            if t0 < tk < t1:
                root.scale = (hscale(tk), hscale(tk), 1)
                root.keyframe_insert("scale", frame=F(tk))
        root.scale = (hscale(t1), hscale(t1), 1)
        root.keyframe_insert("scale", frame=F(t1))
    return root


def slime_rain(t0, t1, s, z0=0.0, n=40, parent=None):
    """Green drops pouring from sprinkler bars under the roof, looping."""
    Msl = mat("slime_blob", hexc("#7dff2a"), 0.08, emit=hexc("#4ee01a"), estr=0.5)
    Mp = mat("pipe", hexc("#e0e0e8"), 0.3, 0.7)
    for sy in (-1, 1):
        cyl(f"sprk{sy}", 0.18, HW * s - 0.6, (0, sy * HD * s * 0.25, z0 + HF + HH - 0.5), Mp, 12, rot=(0, 90, 0), parent=parent)
    rnd = random.Random(11)
    top, bot = z0 + HF + HH - 0.7, z0 + HF + 0.4
    for i in range(n):
        x = rnd.uniform(-0.45, 0.45) * HW * s
        y = rnd.choice((-1, 1)) * HD * s * 0.25 + rnd.uniform(-0.3, 0.3)
        d = sphere(f"drop{i}", 0.16, (x, y, top), Msl, (0.8, 0.8, 1.6), seg=8, parent=parent)
        per = rnd.uniform(0.45, 0.7)
        tt = t0 - rnd.uniform(0, per)
        while tt < t1:
            d.location = (x, y, top)
            d.keyframe_insert("location", frame=F(tt))
            d.location = (x, y, bot)
            d.keyframe_insert("location", frame=max(F(tt) + 1, F(tt + per) - 1))
            tt += per
        set_all_linear(d)


def set_all_linear(ob):
    ad = ob.animation_data
    if ad and ad.action:
        for fc in fcurves(ad.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def slimed(c, heavy=1.0):
    """Green slime cap + drips on the head."""
    Msl = mat("slime_blob", hexc("#7dff2a"), 0.08, emit=hexc("#4ee01a"), estr=0.5)
    sphere(c.name + "_slcap", 0.78, (0, 0, 0.62), Msl, (1.0, 1.0, 0.45 * heavy), parent=c.head, coll=c.coll, seg=14)
    for k, (x, z) in enumerate(((0.5, 0.1), (-0.45, 0.25), (0.1, 0.35))):
        d = sphere(f"{c.name}_sld{k}", 0.13, (x, -0.62, z), Msl, (0.8, 0.8, 1.6), parent=c.head, coll=c.coll, seg=8)
        noise(d, "location", 2, 0.15, 5 + k)


def show_set(sign=True):
    """Colourful outdoor show floor around the house."""
    W.sky(1.0)
    plane("grass", 400, 400, (0, 0, -0.02), mat("grass", hexc("#6cbf4a"), 0.9))
    cyl("floor", 21.0, 0.3, (0, 0, -0.14), mat("floor", hexc("#7b5cd6"), 0.4), 96, bev=0.08)
    cyl("floor_rim", 21.4, 0.24, (0, 0, -0.17), mat("rim", hexc("#ffd23c"), 0.35, 0.3), 96)
    Mb = mat("bulb", hexc("#fff2b0"), 0.2, emit=hexc("#ffe080"), estr=6.0)
    for i in range(48):
        a = 2 * math.pi * i / 48
        sphere(f"bulb{i}", 0.22, (math.cos(a) * 20.6, math.sin(a) * 20.6, 0.2), Mb, seg=10)
    if sign:
        Mt = mat("truss", hexc("#2b2b38"), 0.4, metal=0.6)
        for sx in (-11, 11):
            box(f"truss{sx}", (0.8, 0.8, 16), (sx, 16, 8), Mt, 0.05)
        box("truss_top", (23, 0.8, 0.8), (0, 16, 15.6), Mt, 0.05)
        card("show_sign", 20, 7.5, (0, 15.5, 11), img_mat("vd_show", os.path.join(TEX, "vd_show.png"), 0.4, emit=0.4), "-Y")
    cols = ["#ff4a5a", "#ffb02e", "#3cc86a", "#3c8cff"]
    for i, (x, y) in enumerate(((-18, 9), (18, 9), (-20, -6), (20, -6))):
        for k in range(5):
            cyl(f"pil{i}_{k}", 1.0, 1.6, (x, y, 0.8 + k * 1.6), mat(f"pil{k % 4}", hexc(cols[(k + i) % 4]), 0.35), 24)
        sphere(f"pil{i}_top", 1.2, (x, y, 8.8), mat("piltop", hexc("#ffe27a"), 0.2, emit=hexc("#ffd040"), estr=3.0))
    for i in range(18):
        a = 2 * math.pi * i / 18 + 0.2
        r = 44 + (i % 3) * 7
        x, y = math.cos(a) * r, math.sin(a) * r
        cyl(f"trk{i}", 0.7, 4, (x, y, 2), mat("trunk", hexc("#7a5030"), 0.8), 12)
        sphere(f"tree{i}", 3.4, (x, y, 6.2), mat("leaf", hexc("#4aa83a"), 0.8), seg=12)


HOST_STAND = (-9.6, -11.5, 0.0)
HOST_Z = 0.9
HOST_AT = (HOST_STAND[0], HOST_STAND[1], HOST_Z)
HOST_FACE = (2.0, -24.0)


def host_stage(z=0.0, loc=None):
    x, y, _ = loc or HOST_STAND
    cyl("hstage", 2.6, HOST_Z, (x, y, z + HOST_Z / 2), mat("hstage", hexc("#ffd23c"), 0.3, 0.3), 40, bev=0.08)
    cyl("hstage_rim", 2.7, 0.14, (x, y, z + HOST_Z - 0.02), mat("hrim", hexc("#ff3fa4"), 0.3, emit=hexc("#ff3fa4"), estr=2.5), 40)
    light("host_spot", "SPOT", (x - 2, y - 4, z + 12), 2500, (1.0, 0.92, 0.75), 0.6, target=(x, y, z + 3.0), spot=30)


def host_at_stand(t0, t1, expr="grin", z=0.0, loc=None):
    p = loc or HOST_STAND
    host_stage(z, p)
    H = host(t0, t1, expr)
    H.pose(t0, loc=(p[0], p[1], z + HOST_Z), rot=facing(p, HOST_FACE))
    return H


def inside(t0, t1, who=None, expr="determined", s=None, gone=(), tiredk=0.0):
    """Contestants standing in the house (positions follow the shrinking walls)."""
    cs = {}
    for k in (who or CAST):
        if k in gone:
            continue
        c = contestant(k, t0, t1, expr)
        c.pose(t0, loc=hpos(k, t0, s), rot=0)
        if s is None:
            for tk in (T_SHR1[0], T_SHR1[1], T_SHR2[0], T_SHR2[1]):
                if t0 < tk < t1:
                    c.pose(tk, loc=hpos(k, tk))
            c.pose(t1, loc=hpos(k, t1))
        noise(c.hip, "rotation_euler", 2, 0.05, 12)
        if tiredk:
            tired(c, t0 - 0.3, tiredk)
        cs[k] = c
    return cs


def house_cam(cam, t0, t1, d0=16.5, d1=15.0, x=0.6, z=6.8, tz=3.3, lens=22):
    cam.key(t0, (x, -d0, z), (0, -0.5, tz), lens=lens)
    cam.key(t1, (x * 0.7, -d1, z - 0.4), (0, -0.5, tz), lens=lens)
    cam.handheld(0.5)


def face_cam(cam, t0, t1, k, t_pos=None, d0=6.2, d1=5.2, side=0.6, lens=28, dz=0.0, s=None):
    """Close-up of one contestant through the front glass."""
    p = Vector(hpos(k, t_pos if t_pos is not None else t0, s))
    hd = p + Vector((0, 0, HZ + dz * CS))
    cam.key(t0, tuple(hd + Vector((side, -d0, 0.7)) * CS * 1.15), tuple(hd), lens=lens, focus=tuple(hd), fstop=2.8)
    cam.key(t1, tuple(hd + Vector((side * 0.7, -d1, 0.6)) * CS * 1.15), tuple(hd), lens=lens, focus=tuple(hd), fstop=2.8)
    cam.handheld(0.5)


def exit_run(c, t, k, s, dur=1.2, mode="run"):
    """Walk to the door in the +X wall and out onto the stage."""
    p0 = Vector(hpos(k, t, s))
    pd = Vector((HW * s / 2 - 0.6, DOOR_Y, HF))
    pout = Vector((HW * s / 2 + 5.0, -2.5, 0.0))
    acting.run(c, t, t + dur * 0.5, tuple(p0), tuple(pd))
    acting.run(c, t + dur * 0.5, t + dur, tuple(pd), tuple(pout))
    sfx(t, "footsteps", 0.6)


# ------------------------------------------------------------------ INTRO
@S(1, 0, 7, "HOOK: crane down to the glass house, all eight inside knocking on the glass")
def s01(t0, t1):
    hall("show")
    house(t0, t1)
    cs = inside(t0, t1)
    for i, (k, c) in enumerate(cs.items()):
        c.face(t0 + 0.05 * i, ("gasp", "determined", "smug", "worried")[i % 4])
        if BASE[k][1] < 0:
            c.act(t0 + 0.2 + 0.06 * i, "push", strength=0.9)
            sfx(t0 + 0.5 + 0.1 * i, "window", 0.35)
        else:
            c.act(t0 + 0.2 + 0.06 * i, "cheer" if i % 2 else "wave")
    cam = Cam()
    cam.key(t0, (0.5, -36, 26), (0, 0, 3.5), lens=22)
    cam.key(t1, (0.8, -25.0, 9.0), (0, -0.5, 4.6), lens=22, ease="EASE_OUT")
    cam.handheld(0.5)
    sfx(t0, "whoosh")
    sfx(t0 + 0.1, "crowd", 0.5)


@S(2, 7, 11, "Host on his stand in front of the house: 'Quem sair por ultimo...'")
def s02(t0, t1):
    hall("show")
    house(t0, t1)
    cs = inside(t0, t1)
    for k, c in cs.items():
        look_at(c, t0 + 0.3, up(HOST_AT, HZ))
    H = host_at_stand(t0, t1, "grin")
    H.act(t0 + 0.05, "point_l", expr="grin")
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (-4.8, -33.0, 7.5), (-5.2, -4.5, 4.2), lens=21)
    cam.key(t1, (-5.0, -30.5, 7.0), (-5.2, -4.5, 4.2), lens=21)
    cam.handheld(0.5)


@S(3, 11, 15, "'...leva quinhentos mil reais!' the briefcase pops open")
def s03(t0, t1):
    hall("show")
    house(t0, t1)
    inside(t0, t1)
    to = t0 + 0.15
    tgt = prize(to, loc=CASE_P)
    cam = Cam()
    cam.push(t0, t1, tgt, 10.0, 7.5, yaw=-20, pitch=18, lens=30)
    cam.crash(to + 0.05, 30, 40, 0.1)
    confetti("cf", (tgt[0], tgt[1], tgt[2] + 4), (3, 3, 3), to + 0.1, n=50)
    sfx(to, "cashier")
    sfx(to + 0.1, "sparkle")


@S(4, 15, 19, "Host close on his stand: 'Mas tem um detalhe:' smug")
def s04(t0, t1):
    hall("show")
    house(t0, t1)
    inside(t0, t1)
    H = host_at_stand(t0, t1, "smug")
    H.act(t0 + 0.05, "think", expr="smug")
    lips(H, t0, t1)
    hd = Vector(HOST_AT) + Vector((0, 0, HZ))
    cam = Cam()
    cam.key(t0, tuple(hd + Vector((1.2, -8.5, 0.6)) * CS), tuple(hd), lens=28)
    cam.key(t1, tuple(hd + Vector((1.0, -7.0, 0.5)) * CS), tuple(hd), lens=28)
    cam.crash(t0 + 0.04, 28, 32, 0.08)
    cam.handheld(0.5)
    sfx(t0, "tension", 0.6)


@S(5, 19, 25, "'a cada hora, a casa encolhe!' +1 HORA clock, the glass walls slide in, everyone squeezed")
def s05(t0, t1):
    hall("show")
    house(t0, t1)
    cs = inside(t0, t1)
    for i, c in enumerate(cs.values()):
        c.face(T_SHR1[0] + 0.05 * i, "shock")
        c.act(T_SHR1[0] + 0.05 * i, "shock")
    clk = card("clock", 4.2, 4.2, (7.0, -6.0, 12.5), img_mat("vd_hour", os.path.join(TEX, "vd_hour.png"), 0.4, emit=0.6), "-Y")
    clk.scale = (0.01,) * 3
    clk.keyframe_insert("scale", frame=F(t0 + 0.1))
    clk.scale = (1.1,) * 3
    clk.keyframe_insert("scale", frame=F(t0 + 0.3))
    clk.scale = (1.0,) * 3
    clk.keyframe_insert("scale", frame=F(t0 + 0.45))
    cam = Cam()
    cam.key(t0, (1.2, -27.0, 13.0), (0.4, -0.5, 5.0), lens=22)
    cam.key(t1, (0.8, -22.5, 10.5), (0.2, -0.5, 4.6), lens=22)
    cam.handheld(0.6)
    sfx(t0 + 0.1, "ding")
    sfx(T_SHR1[0], "alarm", 0.6)
    sfx(T_SHR1[0] + 0.1, "rise", 0.8)
    sfx(T_SHR1[1], "stomp")


# ------------------------------------------------------------------ CHALLENGE 1: the shrinking house
@S(6, 25, 30, "Theo squeezed against the glass: 'Ei, para de me empurrar!' Leo shoves")
def s06(t0, t1):
    hall("show")
    house(t0, t1, front=False)
    cs = inside(t0, t1, tiredk=0.5)
    T, L = cs["theo"], cs["leo"]
    T.pose(t0, loc=up(hpos("theo", t0), 0), rot=20)
    T.act(t0 + 0.05, "shrug", expr="angry")
    lips(T, t0, t1, "shout")
    L.act(t0 + 0.1, "push", expr="smug")
    look_at(L, t0, head_of(T))
    cam = Cam()
    face_cam(cam, t0, t1, "theo", d0=6.0, d1=5.0, side=1.2)
    cam.crash(t0 + 0.04, 28, 32, 0.08)
    sfx(t0 + 0.1, "window", 0.6)


def head_of(c):
    return tuple(Vector(c.root.location) + Vector((0, 0, HZ)))


@S(7, 30, 36, "Caio's face pressed on the glass as the walls close in again: 'Nao tem mais espaco aqui dentro!'")
def s07(t0, t1):
    hall("show")
    house(t0, t1, front=False)
    cs = inside(t0, t1, tiredk=0.7)
    C_ = cs["caio"]
    C_.act(t0 + 0.05, "hands_head", expr="panic")
    lips(C_, t0, t1, "shout")
    for k, c in cs.items():
        if k != "caio":
            c.face(T_SHR2[0], "shock")
    cam = Cam()
    face_cam(cam, t0, t1, "caio", t_pos=t1, d0=6.5, d1=5.0, side=-0.6)
    sfx(T_SHR2[0], "alarm", 0.5)
    sfx(T_SHR2[1], "stomp")


@S(8, 36, 43, "Host on his stand with a stack of cash, the squeezed house behind: 'Quem sair agora leva cinco mil reais.'")
def s08(t0, t1):
    hall("show")
    house(t0, t1)
    cs = inside(t0, t1, tiredk=0.8)
    for c in cs.values():
        look_at(c, t0 + 0.6, up(HOST_AT, HZ))
    H = host_at_stand(t0, t1, "smug")
    cash(H)
    H.act(t0 + 0.05, "reach", expr="smug", armR=(110, 8))
    acting.wiggle(H, t0 + 0.6, t1, "armR", (12, 6), 4.0, (115, 8))
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (-4.8, -33.0, 7.5), (-5.2, -4.5, 4.2), lens=21)
    cam.key(t1, (-5.0, -30.5, 7.0), (-5.2, -4.5, 4.2), lens=21)
    cam.handheld(0.6)
    sfx(t0 + 0.1, "cashier", 0.8)


@S(9, 43, 47, "Rafa: 'Cinco mil? To fora!' - he bolts out of the door")
def s09(t0, t1):
    hall("show")
    td = w(45) - 0.1
    house(t0, t1, door_t=(td,))
    cs = inside(t0, t1, who=[k for k in CAST if k != "rafa"], tiredk=0.8)
    R = contestant("rafa", t0, t1, "joy")
    R.pose(t0, loc=hpos("rafa", t0), rot=90)
    R.act(t0 + 0.05, "fists", expr="joy")
    lips(R, t0, t1, "shout")
    exit_run(R, td, "rafa", S2, 1.3)
    for c in cs.values():
        c.face(td + 0.2, "gasp")
        look_at(c, td + 0.2, (HW * S2 / 2 + 1, 0, 4))
    cam = Cam()
    cam.key(t0, (16.5, -16.5, 7.5), (3.6, 0.0, 4.0), lens=24)
    cam.key(t1, (18.5, -15.0, 7.0), (5.5, -0.5, 3.6), lens=24)
    cam.handheld(0.6)


@S(10, 47, 52, "Nina: 'Eu tambem! Abre essa porta!' - she pounds the glass, the door opens, she runs")
def s10(t0, t1):
    hall("show")
    td = w(51)
    house(t0, t1, door_t=(td,))
    cs = inside(t0, t1, who=[k for k in CAST if k not in ("rafa", "nina")], tiredk=0.8)
    N = contestant("nina", t0, t1, "panic")
    pn = Vector((HW * S2 / 2 - 0.9, DOOR_Y - 0.8, HF))
    N.pose(t0, loc=tuple(pn), rot=90)
    N.act(t0 + 0.05, "push", expr="panic")
    acting.wiggle(N, t0 + 0.1, td, "armR", (20, 6), 6.0, (90, 8))
    lips(N, t0, t1, "shout")
    for k in range(3):
        sfx(t0 + 0.2 + k * 0.35, "window", 0.6)
    pout = Vector((HW * S2 / 2 + 5.0, -2.5, 0.0))
    acting.run(N, td + 0.15, t1, tuple(pn), tuple(pout))
    for c in cs.values():
        c.face(td, "gasp")
    cam = Cam()
    cam.key(t0, (16.0, -10.0, 6.5), (4.6, -0.6, 4.0), lens=26)
    cam.key(t1, (17.5, -12.0, 6.2), (6.5, -1.5, 3.6), lens=26)
    cam.handheld(0.6)


# ------------------------------------------------------------------ CHALLENGE 2: slime rain
LEFT2 = ("theo", "caio", "bia", "kenji", "leo", "duda")
T_SL = w(54)


@S(11, 52, 57, "Host on his stand with the DESAFIO 2 sign: 'Desafio dois: chuva de slime!' - the sprinklers open")
def s11(t0, t1):
    hall("show")
    card("d2_sign", 16, 6.0, (0, 16, 16), img_mat("vd_d2", os.path.join(TEX, "vd_d2.png"), 0.4, emit=0.5), "-Y")
    house(t0, t1, s=S2, slime=(T_SL, T_SL + 3.5))
    slime_rain(T_SL, t1, S2)
    cs = inside(t0, t1, who=LEFT2, s=S2, tiredk=0.6)
    for i, c in enumerate(cs.values()):
        c.act(T_SL + 0.2 + 0.05 * i, "hands_head", expr="panic")
    H = host_at_stand(t0, t1, "joy")
    H.act(t0 + 0.05, "cheer", expr="joy")
    lips(H, t0, t1, "shout")
    cam = Cam()
    cam.key(t0, (-4.6, -33.0, 8.5), (-4.2, -3.0, 4.8), lens=21)
    cam.key(t1, (-2.5, -28.0, 8.0), (-2.6, -2.0, 4.6), lens=21)
    cam.handheld(0.6)
    sfx(t0, "rise", 0.6)
    sfx(T_SL, "splat")
    sfx(T_SL + 0.1, "hiss", 0.6)


def slime_scene(t0, t1, who=LEFT2, expr="panic"):
    hall("show")
    house(t0, t1, s=S2, slime=(T_SL, T_SL + 3.5), front=False)
    slime_rain(t0, t1, S2, n=30)
    cs = inside(t0, t1, who=who, s=S2, expr=expr, tiredk=0.4)
    for c in cs.values():
        slimed(c)
    return cs


@S(12, 57, 62, "Kenji drenched in slime: 'Ta entrando no meu nariz!'")
def s12(t0, t1):
    cs = slime_scene(t0, t1)
    K = cs["kenji"]
    acting.panic(K, t0, t1, 6.0)
    K.face(t0, "panic")
    lips(K, t0, t1, "shout")
    cam = Cam()
    face_cam(cam, t0, t1, "kenji", s=S2, d0=5.6, d1=4.8, side=-0.8)
    sfx(t0 + 0.1, "splat", 0.7)


@S(13, 62, 71, "Leo leans to Duda in the slime: 'Duda, sai daqui que eu te dou cem mil.'")
def s13(t0, t1):
    cs = slime_scene(t0, t1)
    L, D = cs["leo"], cs["duda"]
    L.pose(t0, rot=facing(hpos("leo", t0, S2), hpos("duda", t0, S2)))
    D.pose(t0, rot=facing(hpos("duda", t0, S2), hpos("leo", t0, S2)) * 0.5)
    L.act(t0 + 0.05, "lean", expr="smug")
    lips(L, t0, t1)
    D.face(t0 + 0.2, "sus")
    mid = (Vector(hpos("leo", t0, S2)) + Vector(hpos("duda", t0, S2))) / 2 + Vector((0, 0, HZ))
    cam = Cam()
    cam.key(t0, tuple(mid + Vector((0.5, -10.5, 1.4)) * CS), tuple(mid), lens=26)
    cam.key(t1, tuple(mid + Vector((0.3, -9.2, 1.2)) * CS), tuple(mid), lens=26)
    cam.handheld(0.5)


@ST(14, w(71), w(78), "Duda laughs: 'Cem mil? Eu vou levar os quinhentos!' - behind her Kenji and Caio sneak out the door")
def s14(t0, t1):
    td = w(77) + 0.5
    hall("show")
    house(t0, t1, s=S2, slime=(T_SL, T_SL + 3.5), door_t=(td,), front=False)
    slime_rain(t0, t1, S2, n=30)
    cs = inside(t0, t1, who=("theo", "bia", "leo", "duda"), s=S2, tiredk=0.4)
    for c in cs.values():
        slimed(c)
    D = cs["duda"]
    D.act(t0 + 0.05, "cross", expr="joy")
    lips(D, t0, E(77))
    for k in ("kenji", "caio"):
        c = contestant(k, t0, t1, "worried")
        c.pose(t0, loc=hpos(k, t0, S2), rot=90)
        slimed(c)
        exit_run(c, td, k, S2, 1.6)
    hd = Vector(hpos("duda", t0, S2)) + Vector((0, 0, HZ))
    cam = Cam()
    cam.key(t0, tuple(hd + Vector((-1.6, -6.4, 0.8)) * CS), tuple(hd + Vector((0.6, 0, 0)) * CS), lens=26)
    cam.key(t1, tuple(hd + Vector((-2.2, -7.6, 1.0)) * CS), tuple(hd + Vector((1.2, 0, 0)) * CS), lens=26)
    cam.handheld(0.5)
    sfx(t0 + 0.1, "splat", 0.5)


# suspense: who gave up?
OUT2 = {"kenji": (9.0, -5.6, 0.0), "caio": (11.0, -3.6, 0.0)}


def jury2(t0, t1, front=True):
    hall("show")
    house(t0, t1, s=S2, slime=(T_SL, T_SL + 3.5), front=front)
    cs = inside(t0, t1, who=("theo", "bia", "leo", "duda"), s=S2, tiredk=0.6)
    for c in cs.values():
        slimed(c)
    outs = {}
    for k, p in OUT2.items():
        c = contestant(k, t0, t1, "scared")
        c.pose(t0, loc=p, rot=facing(p, HOST_STAND))
        slimed(c)
        tired(c, t0 - 0.3)
        outs[k] = c
    return cs, outs


@ST(15, w(78), E(80), "SUSPENSE host on his stand, the slimy house behind: 'Quem desistiu foi...' heartbeat")
def s15(t0, t1):
    cs, outs = jury2(t0, t1)
    H = host_at_stand(t0, t1, "smug")
    H.act(t0 + 0.05, "think", expr="smug")
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (-3.0, -34.0, 8.0), (-3.4, -4.0, 4.4), lens=21)
    cam.key(t1, (-3.2, -31.0, 7.5), (-3.4, -4.0, 4.4), lens=21)
    cam.handheld(0.5)
    sfx(t0, "heartbeat", 0.9)
    sfx(t0 + 0.1, "tension", 0.7)


@ST(16, E(80), w(81), "SUSPENSE the four still inside, slimed and sweating, slow push; drumroll")
def s16(t0, t1):
    cs, outs = jury2(t0, t1, front=False)
    host_at_stand(t0, t1, "smug")
    for i, c in enumerate(cs.values()):
        c.face(t0 + 0.05 * i, "scared")
    cam = Cam()
    cam.key(t0, (0.4, -16.5, 7.4), (0.0, 0.0, 4.4), lens=24)
    cam.key(t1, (0.3, -14.5, 7.0), (0.0, 0.0, 4.4), lens=25)
    cam.handheld(0.7)
    sfx(t0, "drumroll", 0.9)


def out_close2(t0, t1, k, wi):
    cs, outs = jury2(t0, t1)
    host_at_stand(t0, t1, "shout")
    c = outs[k]
    p = Vector(OUT2[k])
    camd = Vector((0.8, -1.0, 0)).normalized()
    c.pose(t0, rot=facing(tuple(p), tuple(p + camd * 5)))
    c.face(t0, "scared")
    tb = w(wi) + 0.05
    sfx(tb, "buzzer")
    c.act(tb + 0.12, "hands_head", expr="cry")
    hd = p + Vector((0, 0, HZ))
    cam = Cam()
    cam.key(t0, tuple(hd + (camd * 6.5 + Vector((0, 0, 0.6))) * CS), tuple(hd), lens=30)
    cam.key(t1, tuple(hd + (camd * 5.4 + Vector((0, 0, 0.5))) * CS), tuple(hd), lens=30)
    cam.crash(t0 + 0.04, 30, 36, 0.07)
    cam.handheld(0.6)


@ST(17, w(81), w(83) - 0.1, "REVEAL 'Kenji' - close: buzzer, he cries")
def s17(t0, t1):
    out_close2(t0, t1, "kenji", 81)
    sfx(t0, "sting")


@ST(18, w(83) - 0.1, E(83) + 0.3, "REVEAL '...e Caio!' - close: buzzer")
def s18(t0, t1):
    out_close2(t0, t1, "caio", 83)


@ST(19, E(83) + 0.3, w(84), "the four inside cheer in the slime, confetti")
def s19(t0, t1):
    cs, outs = jury2(t0, t1)
    host_at_stand(t0, t1, "joy")
    for i, c in enumerate(cs.values()):
        c.act(t0 + 0.02 * i, "cheer" if i % 2 else "fists", expr="joy")
    for c in outs.values():
        c.act(t0, "slump", expr="cry")
    cam = Cam()
    cam.key(t0, (1.5, -25.0, 9.5), (0.5, -1.0, 4.4), lens=22)
    cam.key(t1, (2.0, -28.0, 11.0), (0.5, -1.0, 4.2), lens=22, ease="EASE_OUT")
    cam.handheld(0.6)
    confetti("cf", (0, 0, 14), (10, 8, 6), t0 - 0.2, n=70)
    sfx(t0 - 0.1, "cheer")


# ------------------------------------------------------------------ CHALLENGE 3: the house above the clouds
ZT = 60.0
FIN = ("theo", "bia", "leo", "duda")
POS3 = {"duda": (-2.2, -1.5), "bia": (2.2, -1.5), "theo": (-2.2, 1.9), "leo": (2.2, 1.9)}


def cable_house(t0, t1, z0, z1=None, tr=None, door_t=(), sway=True, slime=True, front=True):
    """The (shrunk) glass house hanging from a crane cable; returns its root."""
    root = house(s=S2, name="h3", loc=(0, 0, z0), door_t=door_t, slime=(t0 - 5, t0 - 4) if slime else None, front=front)
    Mc = mat("cable", hexc("#1a1a1d"), 0.4, 0.6)
    for sx in (-1, 1):
        cb = cyl(f"cable{sx}", 0.07, 9.0, (sx * 3.0, 0, HF + HH + 4.0), Mc, 8, parent=root)
        cb.rotation_euler[1] = math.radians(-sx * 14)
    cyl("hook", 0.5, 0.8, (0, 0, HF + HH + 8.2), mat("hookm", hexc("#e8c23a"), 0.4, 0.6), 16, parent=root)
    cyl("cable_main", 0.09, 120, (0, 0, HF + HH + 68), Mc, 8, parent=root)
    if z1 is not None:
        key(root, "location", F(tr[0]), (0, 0, z0))
        key(root, "location", F(tr[1]), (0, 0, z1))
    if sway:
        noise(root, "rotation_euler", 1, 0.035, 14)
        noise(root, "rotation_euler", 0, 0.02, 18)
    return root


def cast_in(root, t0, t1, who, expr="scared"):
    cs = {}
    for k in who:
        c = contestant(k, t0, t1, expr)
        c.root.parent = root
        x, y = POS3[k]
        c.pose(t0, loc=(x, y, HF), rot=0)
        noise(c.hip, "rotation_euler", 1, 0.06, 5)
        slimed(c, 0.6)
        cs[k] = c
    return cs


def jump_out(c, root, k, t, dur=1.1):
    """Through the open door and off into the sky, parachute pops."""
    x, y = POS3[k]
    pd = (HW * S2 / 2 - 0.5, 0.0, HF)
    acting.run(c, t, t + 0.45, (x, y, HF), pd)
    c.pose(t + 0.5, loc=(HW * S2 / 2 + 1.6, -0.4, HF + 1.6), armL=(160, 40), armR=(160, 40))
    c.pose(t + dur, loc=(HW * S2 / 2 + 5.0, -2.5, HF - 4.0))
    c.pose(t + dur + 2.0, loc=(HW * S2 / 2 + 8.0, -4.0, HF - 14.0))
    c.face(t + 0.4, "scream")
    chute(c, t + 0.75, random.choice(["#ff5a4a", "#2ad4ff", "#ffd92e"]))
    sfx(t + 0.45, "whoosh")


@S(20, 84, 86, "INDOOR 'Ultimo desafio:' grey night, the slimy house on the ground hooked to a crane cable, DESAFIO FINAL sign, lightning")
def s20(t0, t1):
    hall("storm", flashes=(t0 + 0.2,), screen="vd_d3")
    card("d3_sign", 14, 5.25, (0, 14, 13), img_mat("vd_d3", os.path.join(TEX, "vd_d3.png"), 0.4, emit=0.7), "-Y")
    root = cable_house(t0, t1, 0.0, sway=False)
    cast_in(root, t0, t1, FIN, "worried")
    light("work", "AREA", (0, -6, 14), 3000, (1.0, 0.88, 0.7), 8, rot=(20, 0, 0))
    cam = Cam()
    cam.key(t0, (1.0, -30.0, 7.0), (0, 0, 7.0), lens=22)
    cam.key(t1, (0.8, -27.0, 6.5), (0, 0, 7.2), lens=22)
    cam.handheld(0.5)
    sfx(t0, "wind", 0.6)


@S(21, 86, 93, "INDOOR 'a casa vai subir ate as nuvens!' the house is hoisted up through grey clouds")
def s21(t0, t1):
    hall("storm", flashes=(t1 - 0.6,), screen="vd_d3")
    grey_clouds(ZT - 20)
    root = cable_house(t0, t1, 2.0, ZT, (t0 + 0.2, t1 + 0.4))
    cs = cast_in(root, t0, t1, FIN, "scared")
    for i, c in enumerate(cs.values()):
        c.act(t0 + 0.4 + 0.05 * i, "hands_head", expr="scream")
    light("work", "AREA", (0, -8, ZT + 14), 2500, (1.0, 0.88, 0.7), 8, rot=(25, 0, 0))
    cam = Cam()
    cam.key(t0, (2.0, -30.0, 6.0), (0, 0, 7.5), lens=22)
    cam.key(t0 + 1.0, (2.5, -30.0, 16.0), (0, 0, 24.0), lens=22)
    cam.key(t1, (2.0, -26.0, ZT + 11.0), (0, 0, ZT + 5.5), lens=22)
    cam.handheld(0.8)
    sfx(t0 + 0.2, "rocket", 0.6)
    sfx(t0 + 0.4, "rise")


def sky3(t0, t1, flashes=(), door_t=(), who=FIN, expr="scared", front=True):
    hall("storm", fz=ZT, flashes=flashes, screen="vd_d3")
    grey_clouds(ZT - 20)
    root = cable_house(t0, t1, ZT, door_t=door_t, front=front)
    cs = cast_in(root, t0, t1, who, expr)
    light("work", "AREA", (0, -8, ZT + 14), 2500, (1.0, 0.88, 0.7), 8, rot=(25, 0, 0))
    return root, cs


@S(22, 93, 98, "INDOOR Theo, the house swinging: 'Ta balancando! Eu vou pular!' - he jumps, parachute")
def s22(t0, t1):
    td = w(97) - 0.2
    root, cs = sky3(t0, t1, flashes=(t0 + 0.4,), door_t=(td,))
    T = cs["theo"]
    T.act(t0 + 0.05, "hands_head", expr="scream")
    lips(T, t0, t1, "shout")
    jump_out(T, root, "theo", td + 0.1)
    for k, c in cs.items():
        if k != "theo":
            c.act(t0 + 0.2, "brace", expr="scared")
    cam = Cam()
    c0 = Vector((1.5, 0.0, ZT + 4.6))
    cam.key(t0, tuple(c0 + Vector((7.0, -16.0, 2.0))), tuple(c0), lens=24)
    cam.key(t1, tuple(c0 + Vector((9.5, -16.5, 0.5))), tuple(c0 + Vector((3.5, -0.5, -1.5))), lens=24)
    cam.handheld(1.0)
    sfx(t0, "wind", 0.8)


@S(23, 98, 104, "INDOOR Leo: 'Eu tambem, eu nao aguento mais!' - he jumps too")
def s23(t0, t1):
    td = w(102)
    root, cs = sky3(t0, t1, door_t=(td,), who=("bia", "leo", "duda"))
    L = cs["leo"]
    L.act(t0 + 0.05, "slump", expr="cry")
    lips(L, t0, t1, "shout")
    jump_out(L, root, "leo", td + 0.1)
    cam = Cam()
    c0 = Vector((2.2, 0.8, ZT + 4.6))
    cam.key(t0, tuple(c0 + Vector((5.0, -13.5, 1.5))), tuple(c0), lens=26)
    cam.key(t1, tuple(c0 + Vector((8.0, -14.5, 0.2))), tuple(c0 + Vector((3.5, -1.0, -1.5))), lens=26)
    cam.handheld(0.9)


@S(24, 104, 110, "INDOOR Bia crying, pounding the glass: 'Eu quero descer!' - Duda beside her, calm, arms crossed")
def s24(t0, t1):
    root, cs = sky3(t0, t1, flashes=(t0 + 1.4,), who=("bia", "duda"), front=False)
    B, D = cs["bia"], cs["duda"]
    B.act(t0 + 0.05, "push", expr="cry")
    acting.wiggle(B, t0 + 0.1, t1, "armR", (18, 6), 6.0, (90, 8))
    lips(B, t0, t1, "shout")
    for k in range(4):
        sfx(t0 + 0.3 + k * 0.6, "window", 0.5)
    D.act(t0 + 0.3, "cross", expr="determined")
    mid = Vector((0.0, -1.5, ZT + HF + HZ))
    cam = Cam()
    cam.key(t0, tuple(mid + Vector((0.6, -12.5, 1.0)) * 1.0), tuple(mid), lens=25)
    cam.key(t1, tuple(mid + Vector((0.4, -11.0, 0.8)) * 1.0), tuple(mid), lens=25)
    cam.handheld(0.7)


# host on his own floating stand next to the house
HOST3 = (-12.0, -7.0, 0.0)


def floating_stand(t0, t1, expr="smug"):
    x, y, _ = HOST3
    z = ZT
    cyl("fstand", 2.6, 0.6, (x, y, z + 0.6), mat("hstage", hexc("#ffd23c"), 0.3, 0.3), 40, bev=0.08)
    cyl("fstand_rim", 2.7, 0.14, (x, y, z + 0.88), mat("hrim", hexc("#ff3fa4"), 0.3, emit=hexc("#ff3fa4"), estr=2.5), 40)
    for k in range(4):
        a = k / 4 * math.tau
        cyl(f"jet{k}", 0.35, 0.8, (x + math.cos(a) * 2.0, y + math.sin(a) * 2.0, z), mat("jet", hexc("#2ad4ff"), 0.2, emit=hexc("#2ad4ff"), estr=5.0), 12)
    light("host_spot", "SPOT", (x - 2, y - 4, z + 12), 2500, (1.0, 0.92, 0.75), 0.6, target=(x, y, z + 3.0), spot=30)
    H = host(t0, t1, expr)
    H.pose(t0, loc=(x, y, z + 0.95), rot=facing(HOST3, (4, -26)))
    noise(H.root, "location", 2, 0.12, 30)
    return H


@ST(25, w(110), E(115), "INDOOR SUSPENSE host on his floating stand beside the house: 'E quem leva os quinhentos mil... e...'")
def s25(t0, t1):
    root, cs = sky3(t0, t1, flashes=(t1 - 0.3,), who=("bia", "duda"))
    for c in cs.values():
        c.act(t0, "brace", expr="scared")
    H = floating_stand(t0, t1, "smug")
    H.act(t0 + 0.05, "think", expr="smug")
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (-5.5, -35.0, ZT + 7.5), (-5.8, -4.0, ZT + 4.4), lens=21)
    cam.key(t1, (-5.7, -32.0, ZT + 7.0), (-5.8, -4.0, ZT + 4.4), lens=21)
    cam.handheld(0.5)
    sfx(t0, "heartbeat", 0.9)
    sfx(t0 + 0.1, "tension", 0.7)


T_BTN = w(116) - 1.3


@ST(26, E(115), T_BTN, "INDOOR SUSPENSE Bia and Duda face to face, shaking, lightning; drumroll")
def s26(t0, t1):
    root, cs = sky3(t0, t1, flashes=(t0 + 0.5,), who=("bia", "duda"), front=False)
    for c in cs.values():
        tired(c, t0 - 0.3, 0.7)
        c.face(t0 + 0.05, "scared")
    mid = Vector((0.0, -1.5, ZT + HF + HZ))
    cam = Cam()
    cam.key(t0, tuple(mid + Vector((0.3, -12.0, 0.8)) * 1.0), tuple(mid), lens=26)
    cam.key(t1, tuple(mid + Vector((0.2, -10.6, 0.7)) * 1.0), tuple(mid), lens=26)
    cam.handheld(0.8)
    sfx(t0, "drumroll", 0.9)


@ST(27, T_BTN, w(116), "INDOOR SUSPENSE Bia slams the red door bar and leaps out, parachute - Duda stays")
def s27(t0, t1):
    root, cs = sky3(t0, t1, door_t=(t0 + 0.2,), who=("bia", "duda"))
    B = cs["bia"]
    B.face(t0, "cry")
    jump_out(B, root, "bia", t0 + 0.15, 1.0)
    cs["duda"].face(t0 + 0.4, "gasp")
    c0 = Vector((3.0, 0.0, ZT + 4.4))
    cam = Cam()
    cam.key(t0, tuple(c0 + Vector((8.0, -15.0, 2.0))), tuple(c0), lens=24)
    cam.key(t1, tuple(c0 + Vector((10.5, -15.0, 0.5))), tuple(c0 + Vector((3.5, -1.0, -1.5))), lens=24)
    cam.handheld(0.9)


@S(28, 116, 117, "'Duda!' - the sun bursts over the clouds, host points from his floating stand, Duda alone in the house")
def s28(t0, t1):
    hall("gold", fz=ZT)
    white_clouds(ZT - 20)
    root = cable_house(t0, t1, ZT, slime=True)
    cs = cast_in(root, t0, t1, ("duda",), "joy")
    D = cs["duda"]
    D.act(t0 + 0.15, "fists", expr="joy")
    H = floating_stand(t0, t1, "shout")
    H.act(t0 + 0.03, "point", expr="shout", armR=(95, -30))
    lips(H, t0, t1, "shout")
    cam = Cam()
    cam.key(t0, (-5.5, -33.0, ZT + 7.5), (-6.0, -4.0, ZT + 4.4), lens=21)
    cam.key(t1, (-5.7, -35.0, ZT + 8.0), (-6.0, -4.0, ZT + 4.4), lens=21)
    cam.crash(t0 + 0.05, 22, 26, 0.08)
    cam.handheld(0.6)
    sfx(t0, "sting")
    sfx(t0 + 0.05, "rise")
    sfx(t0 + 0.1, "sparkle")


@S(29, 117, None, "Duda: 'Eu sou rica!' crying happily, money confetti rains in the house, pull out over the clouds")
def s29(t0, t1):
    hall("gold", fz=ZT)
    white_clouds(ZT - 20)
    root = cable_house(t0, t1, ZT, slime=True, front=False)
    cs = cast_in(root, t0, t1, ("duda",), "joy")
    D = cs["duda"]
    D.act(t0 + 0.05, "cheer", expr="joy")
    lips(D, t0, t1, "shout")
    Mbill = img_mat("dz_bill", os.path.join(TEX, "dz_bill.png"), 0.6)
    rnd = random.Random(4)
    for i in range(40):
        x, y = rnd.uniform(-3, 3), rnd.uniform(-2, 2)
        b = box(f"bill{i}", (0.7, 0.35, 0.02), (x, y, ZT + HF + HH - 0.3), Mbill, 0.0)
        ts = t0 + rnd.uniform(0, 1.5)
        b.keyframe_insert("location", frame=F(ts))
        b.location = (x + rnd.uniform(-0.5, 0.5), y, ZT + HF + 0.1)
        b.keyframe_insert("location", frame=F(ts + rnd.uniform(1.4, 2.4)))
        noise(b, "rotation_euler", 0, 0.8, 6)
        noise(b, "rotation_euler", 2, 0.8, 7)
    hd = Vector((POS3["duda"][0], POS3["duda"][1], ZT + HF + HZ))
    cam = Cam()
    cam.key(t0, tuple(hd + Vector((0.4, -6.0, 0.6)) * CS), tuple(hd), lens=28)
    cam.key(t1, tuple(hd + Vector((1.0, -32.0, 7.0))), tuple(hd + Vector((0, 0, 0.5))), lens=24, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    confetti("cf", (0, 0, ZT + 12), (8, 6, 4), t0, n=60)
    sfx(t0, "cheer")
    sfx(t0 + 0.1, "cashier")
    sfx(t0 + 0.3, "confetti")
