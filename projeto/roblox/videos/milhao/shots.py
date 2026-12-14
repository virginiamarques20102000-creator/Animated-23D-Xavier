"""milhao: the full 1-minute challenge show "QUEM FICA COM O MILHÃO?" - the user is the host.
Intro, challenge 1 (the circle, 6 hours), challenge 2 (slime course, colourful), challenge 3 (the case above the clouds, grey night -> sunrise for the winner). Contestants talk among themselves, the host only announces."""
from shotkit import *
from rbx import story, skins
from rbx.story import *
import math, random
from mathutils import Vector

V = Video(__file__)
story.bind(V)
TEX = W.TEX
R_RING = 7.0                       # the challenge circle
HOST_P = (0.0, -11.5, 0.0)         # host stands at the front of the ring
CASE_P = (9.0, -8.0, 0.0)          # prize pedestal
SIGN_P = (0.0, 17.0, 9.0)


# ------------------------------------------------------------------ set
def arena():
    W.sky(1.0)
    plane("grass", 400, 400, (0, 0, -0.02), mat("grass", hexc("#6cbf4a"), 0.9))
    cyl("floor", 19.0, 0.3, (0, 0, -0.14), mat("floor", hexc("#7b5cd6"), 0.4), 96, bev=0.08)
    cyl("floor_rim", 19.4, 0.24, (0, 0, -0.17), mat("rim", hexc("#ffd23c"), 0.35, 0.3), 96)
    cyl("ring_red", R_RING + 0.35, 0.06, (0, 0, 0.03), mat("ring", hexc("#e8323c"), 0.35, emit=hexc("#ff3040"), estr=0.6), 96)
    cyl("ring_in", R_RING - 0.35, 0.08, (0, 0, 0.04), mat("ring_in", hexc("#f4f0ff"), 0.4), 96)
    # bulbs around the floor
    Mb = mat("bulb", hexc("#fff2b0"), 0.2, emit=hexc("#ffe080"), estr=6.0)
    for i in range(48):
        a = 2 * math.pi * i / 48
        sphere(f"bulb{i}", 0.22, (math.cos(a) * 18.6, math.sin(a) * 18.6, 0.2), Mb, seg=10)
    # big sign on a truss
    Mt = mat("truss", hexc("#2b2b38"), 0.4, metal=0.6)
    for sx in (-11, 11):
        box(f"truss{sx}", (0.8, 0.8, 14), (sx, SIGN_P[1], 7), Mt, 0.05)
    box("truss_top", (23, 0.8, 0.8), (0, SIGN_P[1], 13.6), Mt, 0.05)
    card("show_sign", 20, 7.5, SIGN_P, img_mat("dz_show", os.path.join(TEX, "dz_show.png"), 0.4, emit=0.35), "-Y")
    # side pillars with stripes
    cols = ["#ff4a5a", "#ffb02e", "#3cc86a", "#3c8cff"]
    for i, (x, y) in enumerate(((-17, 8), (17, 8), (-19, -6), (19, -6))):
        for k in range(5):
            cyl(f"pil{i}_{k}", 1.0, 1.6, (x, y, 0.8 + k * 1.6), mat(f"pil{k % 4}", hexc(cols[(k + i) % 4]), 0.35), 24)
        sphere(f"pil{i}_top", 1.2, (x, y, 8.8), mat("piltop", hexc("#ffe27a"), 0.2, emit=hexc("#ffd040"), estr=3.0))
    # trees far away
    for i in range(18):
        a = 2 * math.pi * i / 18 + 0.2
        r = 42 + (i % 3) * 7
        x, y = math.cos(a) * r, math.sin(a) * r
        cyl(f"trk{i}", 0.7, 4, (x, y, 2), mat("trunk", hexc("#7a5030"), 0.8), 12)
        sphere(f"tree{i}", 3.4, (x, y, 6.2), mat("leaf", hexc("#4aa83a"), 0.8), seg=12)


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


def board4(loc=(-10.5, 10, 5.5), lit_from=None):
    """'3 DESAFIOS' screen on legs."""
    Mt = mat("truss", hexc("#2b2b38"), 0.4, metal=0.6)
    for sx in (-4.5, 4.5):
        box(f"b4leg{sx}", (0.5, 0.5, loc[2]), (loc[0] + sx, loc[1], loc[2] / 2), Mt, 0.03)
    card("board4", 10, 5, loc, img_mat("dz_board4", os.path.join(TEX, "dz_board4.png"), 0.4, emit=0.6), "-Y",
         rot_extra=0)
    return loc


def tarp_tower(loc=(0, 75, 0)):
    """Challenge 2 teaser: a giant structure under a red tarp with a '?', lit by searchlights."""
    x, y, z = loc
    Mt = img_mat("dz_tarp", os.path.join(TEX, "dz_tarp.png"), 0.8, emit=0.15)
    box("tarp", (36, 30, 46), (x, y, 23), mat("tarp_red", hexc("#aa1420"), 0.8), 1.2)
    card("tarp_q", 30, 30, (x, y - 15.7, 24), Mt, "-Y")
    Mb = mat("beam", hexc("#fff4c0"), 0.2, emit=hexc("#fff0b0"), estr=1.5, alpha=0.18)
    for k, sx in enumerate((-24, -12, 12, 24)):
        b = cyl(f"beam{k}", 3.5, 70, (x + sx, y - 22, 30), Mb, 24, r2=0.6)
        b.rotation_euler = (math.radians(15), math.radians(sx * 0.9), 0)
        noise(b, "rotation_euler", 1, 0.08, 18)


# ------------------------------------------------------------------ cast
def host(t0, t1, expr="grin"):
    return story._live(skins.host(), t0, t1, expr)


INK = None


def contestant(key, t0, t1, expr="neutral"):
    """A contestant with a premium skin and a numbered chest badge (1..10 in skins.ORDER)."""
    ch = skins.make(key)
    num = skins.ORDER.index(key) + 1
    if key != "rafa":                               # Rafa's jersey already shows his 9
        cyl(ch.name + "_badge", 0.36, 0.06, (0.52, -0.62, 1.55), mat("badge", hexc("#ffffff"), 0.4), 28,
            rot=(90, 0, 0), parent=ch.hip, coll=ch.coll)
        text(ch.name + "_num", str(num), (0.52, -0.66, 1.54), 0.42, mat("ink", hexc("#18181f"), 0.6), extrude=0.01,
             coll=ch.coll, parent=ch.hip, font=skins.FONT)
    return story._live(ch, t0, t1, expr)


def polar(deg, r):
    a = math.radians(deg)
    return (round(math.cos(a) * r, 3), round(math.sin(a) * r, 3), 0.0)


SPOT = {"bia": polar(-112, 4.5), "leo": polar(-68, 4.5), "theo": polar(-22, 4.6), "duda": polar(28, 4.5),
        "caio": polar(68, 4.5), "nina": polar(122, 4.6), "rafa": polar(168, 4.5), "gabi": polar(-90, 1.7),
        "kenji": polar(25, 1.9), "lia": polar(150, 1.9)}
HEAD = 4.6


def head(key, dz=0.0):
    return up(SPOT[key], HEAD + dz)


def ring_cast(t0, t1, gone=(), skip=(), expr="determined", sway=True):
    """Everyone still in the game, standing inside the ring, facing the middle-front; gone = already out
    (not on the set any more)."""
    cs = {}
    for k in skins.ORDER:
        if k in gone or k in skip:
            continue
        c = contestant(k, t0, t1, expr)
        p = SPOT[k]
        c.pose(t0, loc=p, rot=facing(p, (0, -3)))
        if sway:
            noise(c.hip, "rotation_euler", 2, 0.05, 12)
        cs[k] = c
    return cs


def face_each_other(a, b, ka, kb, t):
    a.pose(t, rot=facing(SPOT[ka], SPOT[kb]))
    b.pose(t, rot=facing(SPOT[kb], SPOT[ka]))


def ots(cam, t0, t1, speaker, listener, side=1.0, d=3.2, push=0.8, lens=30):
    """Over-the-shoulder: behind the listener, looking at the speaker's face, slow push."""
    s, l = Vector(SPOT[speaker]), Vector(SPOT[listener])
    back = (l - s).normalized()
    perp = Vector((-back.y, back.x, 0)) * side
    p0 = l + back * d + perp * 1.3 + Vector((0, 0, 5.3))
    p1 = l + back * (d - push) + perp * 1.2 + Vector((0, 0, 5.2))
    tgt = Vector(head(speaker))
    cam.key(t0, tuple(p0), tuple(tgt), lens=lens, focus=tuple(tgt), fstop=2.8)
    cam.key(t1, tuple(p1), tuple(tgt), lens=lens, focus=tuple(tgt), fstop=2.8)
    cam.handheld(0.5)


def view(cam, t0, t1, speaker, listener=None, dist=8.5, ang=38, lens=26, push=1.0, dz=0.0, toward=None):
    """Camera in front of the speaker (toward the listener, +-ang degrees), on whichever side lies further
    outside the ring, so nobody stands between the lens and the face."""
    sp = Vector(SPOT[speaker])
    to = Vector(SPOT[listener]) if listener else Vector(toward or (0, -12, 0))
    base = math.atan2(to.y - sp.y, to.x - sp.x)
    best = None
    for a in (base + math.radians(ang), base - math.radians(ang)):
        d = Vector((math.cos(a), math.sin(a), 0))
        p = sp + d * dist
        if best is None or p.length > best[0].length:
            best = (p, d)
    p, d = best
    tgt = Vector(head(speaker, -0.15 + dz))
    p0 = p + Vector((0, 0, 4.9 + dz))
    p1 = sp + d * (dist - push) + Vector((0, 0, 4.8 + dz))
    cam.key(t0, tuple(p0), tuple(tgt), lens=lens, focus=tuple(tgt), fstop=2.8)
    cam.key(t1, tuple(p1), tuple(tgt), lens=lens, focus=tuple(tgt), fstop=2.8)
    cam.handheld(0.5)


def duel_cam(cam, t0, t1, lean=0.0, crash=False):
    """Leo and Bia full-body, from outside the front of the ring (nobody between them and the lens)."""
    tgt0 = (lean * 0.6, -4.2, 3.3)
    tgt1 = (lean * 0.9, -4.2, 3.4)
    cam.key(t0, (lean * 1.5, -15.4, 5.6), tgt0, lens=21)
    cam.key(t1, (lean * 1.8, -14.2, 5.3), tgt1, lens=21)
    if crash:
        cam.crash(t0 + 0.04, 22, 26, 0.08)
    cam.handheld(0.5)


def two_shot(cam, t0, t1, ka, kb, side=-1, d=8.5, lens=28, drift=12):
    a, b = Vector(SPOT[ka]), Vector(SPOT[kb])
    mid = (a + b) / 2
    ab = (b - a).normalized()
    n = Vector((-ab.y, ab.x, 0))
    if n.dot(mid) < 0:
        n = -n
    yaw = math.degrees(math.atan2(n.x, -n.y))
    cam.orbit(t0, t1, up(tuple(mid), 4.3), d, yaw - drift / 2, yaw + drift / 2, pitch=6, lens=lens)
    cam.handheld(0.5)


def close(cam, t0, t1, key, d0=7.5, d1=6.2, yaw=None, lens=28, pitch=4):
    p = SPOT[key]
    yaw = yaw if yaw is not None else facing(p, (0, -3))
    cam.push(t0, t1, head(key, -0.2), d0, d1, yaw=yaw, pitch=pitch, lens=lens)
    cam.handheld(0.5)


def phone(ch):
    root = empty(ch.name + "_phone", (0, -0.35, -1.45), parent=ch.shR, coll=ch.coll, rot=(0, 0, 0))
    box(ch.name + "_phoneb", (0.42, 0.12, 0.8), (0, 0, 0), mat("phone", hexc("#18181f"), 0.2, 0.5), 0.05,
        parent=root, coll=ch.coll)
    card(ch.name + "_phones", 0.36, 0.7, (0, -0.07, 0), mat("screen", hexc("#7ad8ff"), 0.2, emit=hexc("#7ad8ff"),
                                                             estr=1.5), "-Y", parent=root, coll=ch.coll)


def pizza(name, loc, t, s=1.0):
    """Giant pizza that pops in at t."""
    root = empty(name, loc)
    cyl(name + "_crust", 1.6, 0.25, (0, 0, 0), mat("crust", hexc("#e0a050"), 0.7), 40, bev=0.1, parent=root)
    cyl(name + "_sauce", 1.42, 0.27, (0, 0, 0.02), mat("cheese", hexc("#ffd060"), 0.5), 40, parent=root)
    rnd = random.Random(3)
    for i in range(9):
        a, r = rnd.uniform(0, math.tau), rnd.uniform(0.2, 1.1)
        cyl(f"{name}_pep{i}", 0.22, 0.3, (math.cos(a) * r, math.sin(a) * r, 0.05), mat("pep", hexc("#c8261e"), 0.5), 16,
            parent=root)
    root.scale = (0.01,) * 3
    root.keyframe_insert("scale", frame=F(t))
    root.scale = (s * 1.2,) * 3
    root.keyframe_insert("scale", frame=F(t + 0.15))
    root.scale = (s,) * 3
    root.keyframe_insert("scale", frame=F(t + 0.3))
    sfx(t, "pop")
    return root


def face_cam(ob):
    c = ob.constraints.new("TRACK_TO")
    c.target = bpy.context.scene.camera
    c.track_axis = "TRACK_Z"
    c.up_axis = "UP_Y"


def leave(c, key, t, dur=1.4, mode="walk"):
    """Walk (or hop) straight out of the ring and off the floor."""
    p0 = Vector(SPOT[key])
    d = Vector((p0.x, p0.y, 0)).normalized() if p0.length > 0.5 else Vector((0, -1, 0))
    p1 = p0 + d * 10.0
    if mode == "walk":
        c.walk(t, t + dur, tuple(p0), tuple(p1))
    else:
        c.pose(t, rot=facing(tuple(p0), tuple(p1)))
        n = 5
        for i in range(n + 1):
            k = i / n
            q = p0 + (p1 - p0) * k * 0.6
            c.pose(t + dur * k, loc=(q.x, q.y, 0.0 if i % 2 == 0 else 1.1), legL=(70, 0), legR=(0, 0))
    return tuple(p1)


def host_call(t0, t1, expr="shout", gesture="point", cam_yaw=-30):
    """Host announces (elimination / rules): mid close-up with a crash zoom."""
    arena()
    ring_cast(t0, t1, gone=GONE_AT(t0), sway=False)
    H = host(t0, t1, expr)
    H.pose(t0, loc=HOST_P, rot=-25)
    H.act(t0 + 0.03, gesture, expr=expr, armR=(95, 25) if gesture == "point" else None) if gesture == "point" else \
        H.act(t0 + 0.03, gesture, expr=expr)
    lips(H, t0, t1)
    cam = Cam()
    cam.push(t0, t1, up(HOST_P, 4.4), 6.5, 5.2, yaw=cam_yaw, pitch=4, lens=26)
    cam.crash(t0 + 0.05, 26, 32, 0.08)
    cam.handheld(0.9)
    return H


def E(i):
    return V.words[i]["end"]


def ST(i, t0, t1, desc=""):
    """Shot keyed by raw times (for the silent action beats)."""
    def deco(fn):
        V.shot(i, t0, t1, desc)(lambda: (random.seed(i), fn(t0, t1)))
        return fn
    return deco


T_CAIO = E(56) - 0.6            # Caio is off the floor
T_RAFA = E(56) + 0.35            # Rafa nods off
T_GABI = T_RAFA + 1.25           # Gabi's legs give out


def GONE_AT(t):
    out = []
    if t >= T_RAFA:
        out.append("caio")
    if t >= T_GABI:
        out.append("rafa")
    if t >= w(57):
        out.append("gabi")
    return tuple(out)


# ------------------------------------------------------------------ extra helpers
TIRED_T = w(39) + 1.4            # after the 6-hour time-lapse everyone is exhausted


def sweat(c):
    """Two sweat drops on the head that slide down and loop."""
    Ms = mat("sweat", hexc("#9fdcff"), 0.05, emit=hexc("#9fdcff"), estr=0.6)
    for k, (x, z) in enumerate(((0.66, 0.35), (-0.64, 0.15))):
        d = sphere(f"{c.name}_sweat{k}", 0.11, (x, -0.45, z), Ms, (0.8, 0.8, 1.3), parent=c.head, coll=c.coll, seg=10)
        noise(d, "location", 2, 0.12, 6)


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


def sweat2(c):
    Ms = mat("sweat", hexc("#9fdcff"), 0.05, emit=hexc("#9fdcff"), estr=0.6)
    for k, (x, z) in enumerate(((0.42, 0.12), (-0.44, 0.02))):
        d = sphere(f"{c.name}_sweatb{k}", 0.09, (x, -0.66, z), Ms, (0.8, 0.8, 1.3), parent=c.head, coll=c.coll, seg=10)
        noise(d, "location", 2, 0.18, 4 + k)


# host's own stage, away from the challenge circle
HOST_STAND = (-3.2, -12.2, 0.0)
HOST_Z = 0.9
HOST_AT = (HOST_STAND[0], HOST_STAND[1], HOST_Z)
HOST_FACE = (6.0, -22.0)           # 3/4 to the audience camera, the ring on his left


def host_stage():
    x, y, _ = HOST_STAND
    cyl("hstage", 2.6, HOST_Z, (x, y, HOST_Z / 2), mat("hstage", hexc("#ffd23c"), 0.3, 0.3), 40, bev=0.08)
    cyl("hstage_rim", 2.7, 0.14, (x, y, HOST_Z - 0.02), mat("hrim", hexc("#ff3fa4"), 0.3, emit=hexc("#ff3fa4"), estr=2.5), 40)
    light("host_spot", "SPOT", (x - 2, y - 4, 12), 2500, (1.0, 0.92, 0.75), 0.6, target=(x, y, 3.0), spot=30)


def host_at_stand(t0, t1, expr="grin"):
    host_stage()
    H = host(t0, t1, expr)
    H.pose(t0, loc=HOST_AT, rot=facing(HOST_STAND, HOST_FACE))
    return H


def cash(ch):
    """A fat stack of money in the right hand."""
    root = empty(ch.name + "_cash", (0, -0.3, -1.5), parent=ch.shR, coll=ch.coll)
    Mbill = img_mat("dz_bill", os.path.join(TEX, "dz_bill.png"), 0.6)
    for i in range(4):
        box(f"{ch.name}_bill{i}", (0.9, 0.5, 0.18), (0, -0.05 * i, 0.2 * i - 0.3), Mbill, 0.02, parent=root, coll=ch.coll)
    card(ch.name + "_tag", 1.6, 0.8, (0, -0.1, 0.9), img_mat("mm_10mil", os.path.join(TEX, "mm_10mil.png"), 0.4, emit=0.3),
         "-Y", parent=root, coll=ch.coll)
    return root


def topple(c, t, dur=0.5, sfx_name="thud"):
    """Fall flat on the face, pivoting at the feet."""
    r = c.root
    key(r, "rotation_euler", F(t), None, index=0)
    r.rotation_euler[0] = math.radians(92)
    key(r, "rotation_euler", F(t + dur), None, index=0)
    r.rotation_euler[0] = math.radians(86)
    key(r, "rotation_euler", F(t + dur + 0.12), None, index=0)
    sfx(t + dur, sfx_name)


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


# ================================================================== INTRO
LINE_POS = {}
for _i, _k in enumerate(skins.ORDER):                 # two rows of five; the back row stands on a riser
    _row, _j = _i % 2, _i // 2
    LINE_POS[_k] = (-4.0 + _j * 2.0 + (0.5 if _row else 0.0), 0.0 + _row * 2.2, 1.2 * _row)


def lineup(t0, t1, exprs=None, dy=0.0):
    box("riser", (11.5, 2.2, 1.2), (0.3, 2.2 + dy, 0.6), mat("riser", hexc("#ffd23c"), 0.35, 0.2), 0.08)
    cs = {}
    for i, k in enumerate(skins.ORDER):
        c = contestant(k, t0, t1, (exprs or {}).get(k, "determined"))
        x, y, z = LINE_POS[k]
        c.pose(t0, loc=(x, y + dy, z), rot=0)
        noise(c.hip, "rotation_euler", 2, 0.05, 12)
        cs[k] = c
    return cs


@S(1, 0, 2, "HOOK: all ten contestants in their skins, crane down (everyone in frame)")
def s01(t0, t1):
    arena()
    cs = lineup(t0, t1)
    for i, (k, c) in enumerate(cs.items()):
        c.face(t0, "smile" if i % 3 else "gasp")
        c.act(t0 + 0.05 + 0.03 * i, "cheer" if i % 2 else "wave", strength=0.9)
    cam = Cam()
    cam.key(t0, (0, -27, 16), (0, 1, 3.0), lens=22)
    cam.key(t1, (0, -19.5, 6.2), (0, 1, 3.4), lens=22, ease="EASE_OUT")
    cam.handheld(0.6)
    sfx(t0, "whoosh")
    sfx(t0 + 0.1, "crowd", 0.6)


@S(2, 2, 4, "'3 DESAFIOS' screen")
def s02(t0, t1):
    arena()
    b = board4()
    cam = Cam()
    cam.whip(t0, t0 + 0.2, (2, -20, 6), (4, 0, 4), (-9.8, -10, 6.2), b, lens=24)
    cam.key(t1, (-10.2, -7.5, 5.8), b, lens=24)
    sfx(t0 + 0.2, "ding")


@S(3, 4, 11, "Host IN FRONT of all ten contestants: 'So uma vai sair daqui...' slow push, everyone in frame")
def s03(t0, t1):
    arena()
    cs = lineup(t0, t1, dy=1.0)
    for i, (k, c) in enumerate(cs.items()):
        c.face(t0 + 0.2 + 0.05 * i, ("sus", "determined", "smug", "worried")[i % 4])
    look_at(cs["leo"], t0 + 0.5, up(LINE_POS["bia"], 4.6))
    look_at(cs["bia"], t0 + 0.7, up(LINE_POS["leo"], 5.8))
    H = host(t0, t1, "grin")
    hp = (0.4, -6.0, 0.0)
    H.pose(t0, loc=hp, rot=-8)
    H.act(t0 + 0.05, "point", expr="grin", armR=(100, 0))
    H.act(t0 + 0.9, "fists", expr="joy")
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (1.2, -20.5, 5.4), (0.2, -1.0, 3.3), lens=24)
    cam.key(t1, (0.6, -18.5, 5.0), (0.2, -1.0, 3.3), lens=24)
    cam.handheld(0.5)


@S(4, 11, 14, "The briefcase pops open: a million!")
def s04(t0, t1):
    arena()
    to = t0 + 0.15
    tgt = prize(to)
    cam = Cam()
    cam.push(t0, t1, tgt, 7.0, 5.0, yaw=-20, pitch=22, lens=30)
    cam.crash(to + 0.05, 30, 40, 0.1)
    confetti("cf", (tgt[0], tgt[1], tgt[2] + 4), (3, 3, 3), to + 0.1, n=50)
    sfx(to, "cashier")
    sfx(to + 0.1, "sparkle")


# ================================================================== CHALLENGE 1: the circle
@S(5, 14, 18, "Host IN FRONT of the contestants: 'Desafio um: o circulo.' - DESAFIO 1 sign, ring between them")
def s05(t0, t1):
    arena()
    card("d1_sign", 8, 3.0, (0, 9.5, 9.6), img_mat("dz_d1", os.path.join(TEX, "dz_d1.png"), 0.4, emit=0.5), "-Y")
    cs = lineup(t0, t1, dy=0.0)
    for i, c in enumerate(cs.values()):
        c.face(t0 + 0.3 + 0.04 * i, "gasp" if i % 2 else "determined")
        c.act(t0 + 0.3 + 0.04 * i, "brace" if i % 2 else "fists", strength=0.7)
    H = host(t0, t1, "grin")
    H.pose(t0, loc=(0.0, -9.0, 0.0), rot=-10)
    H.act(t0 + 0.05, "cheer", expr="joy")
    H.act(t0 + 1.3, "point_l", expr="grin")
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (2.2, -22.5, 6.2), (0, -1.5, 3.6), lens=23)
    cam.key(t1, (1.2, -20.5, 5.6), (0, -1.5, 3.6), lens=23)
    cam.handheld(0.6)
    sfx(t0, "rise", 0.6)


@S(6, 18, 22, "'Quem sair, ta eliminado!' everyone runs into the red circle (top crane)")
def s06(t0, t1):
    arena()
    for i, k in enumerate(skins.ORDER):
        c = contestant(k, t0, t1, "determined")
        p1 = SPOT[k]
        a = math.atan2(p1[1], p1[0]) if (p1[0] or p1[1]) else -1.57
        p0 = (math.cos(a) * 15, math.sin(a) * 15 - 2, 0)
        tr = t0 + 0.05 + 0.07 * i
        c.pose(t0, loc=p0)
        acting.run(c, tr, tr + 1.4, p0, p1)
        c.pose(tr + 1.45, rot=facing(p1, (0, -3)))
        c.act(tr + 1.5, "brace", expr="determined")
    cam = Cam()
    cam.key(t0, (0, -16, 30), (0, 2, 0), lens=22)
    cam.key(t1, (0, -21, 15), (0, 0, 2), lens=24, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0 + 0.1, "footsteps", 0.7)
    sfx(t1 - 0.4, "alarm", 0.5)


@S(7, 22, 29, "Leo: 'Bia, sai dai que eu te dou...'")
def s07(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    L, B = cs["leo"], cs["bia"]
    face_each_other(L, B, "leo", "bia", t0)
    L.face(t0, "smug")
    L.act(t0 + 0.4, "point_l", expr="smug")
    lips(L, t0, t1)
    cam = Cam()
    duel_cam(cam, t0, t1, lean=0.6)


@S(8, 29, 32, "'...metade do premio!' two-shot, Bia suspicious")
def s08(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    L, B = cs["leo"], cs["bia"]
    face_each_other(L, B, "leo", "bia", t0)
    L.act(t0 + 0.1, "reach", expr="grin")
    B.face(t0 + 0.3, "sus")
    B.act(t0 + 0.5, "cross", expr="sus")
    lips(L, t0, t1)
    cam = Cam()
    duel_cam(cam, t0, t1, lean=0.0)


@S(9, 32, 34, "Bia: 'Nem pensar!' close, crash zoom")
def s09(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    B = cs["bia"]
    face_each_other(cs["leo"], B, "leo", "bia", t0)
    B.act(t0 + 0.02, "cross", expr="angry")
    acting.shake(B, t0 + 0.1)
    lips(B, t0, t1, "shout")
    cam = Cam()
    duel_cam(cam, t0, t1, lean=-0.6, crash=True)
    sfx(t0, "whoosh", 0.5)


@S(10, 34, 39, "Bia: 'Eu quero o milhao inteiro!'; Leo facepalms")
def s10(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    L, B = cs["leo"], cs["bia"]
    face_each_other(L, B, "leo", "bia", t0)
    B.act(t0 + 0.1, "fists", expr="shout")
    lips(B, t0, t1, "shout")
    L.act(w(37), "facepalm", expr="worried")
    cam = Cam()
    duel_cam(cam, t0, t1, lean=-0.3)


@S(11, 39, 44, "'Ja se passaram seis horas.' TIME-LAPSE: sun sinks, everyone slumps, 6 HORAS clock")
def s11(t0, t1):
    arena()
    W.golden_hour(elev=32, az=-30, strength=12)
    sun_ = D.objects["golden_sun"]
    key(sun_, "rotation_euler", F(t0), None, index=0)
    sun_.rotation_euler[0] = math.radians(90 - 9)
    key(sun_, "rotation_euler", F(t1), None, index=0)
    Mt = mat("truss", hexc("#2b2b38"), 0.4, metal=0.6)
    box("clk_leg", (0.5, 0.5, 8), (-6.0, 9.4, 4.0), Mt, 0.03)
    clk = card("clock", 7, 7, (-6.0, 9.0, 10.5), img_mat("mm_6h", os.path.join(TEX, "mm_6h.png"), 0.4, emit=0.5), "-Y")
    cs = ring_cast(t0, t1, sway=False)
    for i, c in enumerate(cs.values()):
        tired(c, t0 + 0.4 + 0.08 * i)
    cam = Cam()
    cam.orbit(t0, t1, (-2, 2, 4.0), 24, -20, 5, pitch=24, lens=22)
    sfx(t0, "rise", 0.6)
    sfx(t0 + 0.3, "wind", 0.5)


@S(12, 44, 51, "The exhausted ring fills the frame; host on HIS stand at the side, cash in hand: 'Quem sair agora leva dez mil reais'")
def s12(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    for c in cs.values():
        tired(c, t0 - 0.3)
    for k, c in cs.items():
        look_at(c, t0 + 0.8, up(HOST_AT, 4.6))
    H = host_at_stand(t0, t1, "smug")
    cash(H)
    H.act(t0 + 0.05, "reach", expr="smug", armR=(110, 8))
    acting.wiggle(H, t0 + 0.6, t1, "armR", (12, 6), 4.0, (115, 8))
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (0.8, -22.5, 5.8), (-2.3, -5.0, 3.6), lens=21)
    cam.key(t1, (0.5, -21.0, 5.5), (-2.3, -5.0, 3.6), lens=21)
    cam.handheld(0.6)
    sfx(t0 + 0.1, "cashier", 0.8)

@S(13, 51, 54, "Caio (exhausted) hears 'Dez mil?' - eyes go wide")
def s13(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    for c in cs.values():
        tired(c, t0 - 0.3)
    C_ = cs["caio"]
    C_.face(t0 + 0.05, "gasp")
    C_.act(t0 + 0.05, "recoil", expr="gasp")
    lips(C_, t0, t1)
    cam = Cam()
    hc = head("caio", -0.6)
    cam.key(t0, (hc[0] - 1.0, hc[1] - 6.0, hc[2] + 10.0), hc, lens=26)
    cam.key(t1, (hc[0] - 0.8, hc[1] - 5.4, hc[2] + 9.2), hc, lens=26)
    cam.crash(t0 + 0.05, 26, 30, 0.08)
    sfx(t0, "ding", 0.7)


@ST(14, w(54), T_RAFA, "'Foi mal, galera!' Caio sprints out of the circle; the others are shocked")
def s14(t0, t1):
    arena()
    cs = ring_cast(t0, t1, skip=("caio",))
    for c in cs.values():
        tired(c, t0 - 0.3)
    C_ = contestant("caio", t0, t1, "joy")
    C_.pose(t0, loc=SPOT["caio"], rot=facing(SPOT["caio"], (0, -12)))
    lips(C_, t0, E(56))
    p0 = Vector(SPOT["caio"])
    p1 = p0 + Vector((2.0, -10.0, 0))
    acting.run(C_, t0 + 0.2, t1, tuple(p0), tuple(p1))
    for k, c in cs.items():
        c.face(t0 + 0.4, "gasp")
        look_at(c, t0 + 0.4, head("caio"))
    cam = Cam()
    cam.key(t0, (14, -9, 6.5), (3, 2, 2.6), lens=22)
    cam.key(t1, (15, -8, 6.0), (4, -3, 2.6), lens=22)
    cam.handheld(0.8)
    sfx(t0 + 0.2, "footsteps", 0.7)


@ST(15, T_RAFA, T_GABI, "Rafa falls asleep standing and topples face-first over the line")
def s15(t0, t1):
    arena()
    cs = ring_cast(t0, t1, gone=("caio",), skip=("rafa",))
    for c in cs.values():
        tired(c, t0 - 0.3)
    R = contestant("rafa", t0, t1, "sleepy")
    out = tuple(Vector(SPOT["rafa"]) * 3)
    R.pose(t0, loc=SPOT["rafa"], rot=facing(SPOT["rafa"], out))
    R.act(t0, "slump", expr="yawn")
    R.face(t0 + 0.35, eyes="closed", mouth="wavy")
    topple(R, t0 + 0.45, 0.5)
    for c in cs.values():
        look_at(c, t0 + 0.7, (SPOT["rafa"][0] * 1.8, SPOT["rafa"][1] * 1.8, 1))
        c.face(t0 + 0.75, "shock")
    p = Vector(SPOT["rafa"]).normalized()
    side = Vector((-p.y, p.x, 0))
    tgt = p * 7.0
    cam = Cam()
    cam.key(t0, tuple(tgt + side * 11 + Vector((0, 0, 3.2))), (tgt.x, tgt.y, 2.2), lens=24)
    cam.key(t1, tuple(tgt + side * 10 + Vector((0, 0, 2.6))), (tgt.x, tgt.y, 1.0), lens=24)
    cam.handheld(0.7)


@ST(16, T_GABI, w(57), "Gabi's legs give out: she wobbles and stumbles backwards over the line")
def s16(t0, t1):
    arena()
    cs = ring_cast(t0, t1, gone=("caio", "rafa"), skip=("gabi",))
    for c in cs.values():
        tired(c, t0 - 0.3)
    G = contestant("gabi", t0, t1, "worried")
    p0 = Vector(SPOT["gabi"])
    p1 = Vector(polar(-45, 8.4))
    G.pose(t0, loc=tuple(p0), rot=facing(polar(-45, 8), (0, 0)), hipz=-0.3, legL=(20, 0), legR=(20, 0))
    acting.wiggle(G, t0, t0 + 0.4, "legL", (14, 6), 9.0, (20, 0))
    acting.panic(G, t0 + 0.3, t1)
    G.face(t0 + 0.3, "panic")
    n = 6
    for i in range(1, n + 1):
        k = i / n
        q = p0 + (p1 - p0) * k
        G.pose(t0 + 0.3 + (t1 - t0 - 0.35) * k, loc=(q.x + (0.35 if i % 2 else -0.35), q.y, 0), rot=facing(polar(-45, 8), (0, 0)) + (i % 2) * 18 - 9,
               legL=(35 if i % 2 else -10, 0), legR=(-10 if i % 2 else 35, 0))
    G.pose(t1 - 0.05, hipz=-0.9)
    sfx(t1 - 0.1, "thud", 0.8)
    for c in cs.values():
        c.face(t0 + 0.4, "gasp")
    cam = Cam()
    cam.key(t0, polar(-40, 14.0)[:2] + (12.0,), polar(-45, 3.6)[:2] + (2.2,), lens=26)
    cam.key(t1, polar(-42, 14.5)[:2] + (11.0,), polar(-45, 6.4)[:2] + (1.2,), lens=26)
    cam.handheld(0.9)


OUT1 = {"caio": (-5.6, -5.8, 0.0), "rafa": (-8.6, -1.2, 0.0), "gabi": (6.6, -4.8, 0.0)}
OUT_CAM = {"caio": (-15.0, -13.0), "rafa": (-18.0, -6.0), "gabi": (4.0, -16.0)}


def circle_jury(t0, t1, expr_out="worried"):
    """Seven still in the ring + the three who left, standing just outside the line, all facing the host."""
    arena()
    cs = ring_cast(t0, t1, gone=("caio", "rafa", "gabi"), sway=False)
    for c in cs.values():
        tired(c, t0 - 0.3)
    outs = {}
    for k, p in OUT1.items():
        c = contestant(k, t0, t1, expr_out)
        c.pose(t0, loc=p, rot=facing(p, HOST_STAND))
        tired(c, t0 - 0.3)
        c.act(t0, "hands_face" if k != "caio" else "think", expr=expr_out, strength=0.8)
        outs[k] = c
    return cs, outs


@ST(17, w(57), E(59), "SUSPENSE host on his stand at the side, the whole exhausted ring in frame: 'Os eliminados sao...'")
def s17(t0, t1):
    cs, outs = circle_jury(t0, t1)
    H = host_at_stand(t0, t1, "smug")
    H.act(t0 + 0.05, "think", expr="smug")
    lips(H, t0, t1)
    for c in list(cs.values()) + list(outs.values()):
        look_at(c, t0 + 0.2, up(HOST_AT, 4.6))
    cam = Cam()
    cam.key(t0, (1.2, -22.5, 5.8), (-2.2, -5.0, 3.6), lens=21)
    cam.key(t1, (0.7, -20.5, 5.4), (-2.2, -5.0, 3.6), lens=21)
    cam.handheld(0.5)
    sfx(t0, "heartbeat", 0.9)
    sfx(t0 + 0.1, "tension", 0.7)

@ST(18, E(59), (E(59) + w(60)) / 2, "SUSPENSE the three outside the line, sweating, slow push")
def s18(t0, t1):
    cs, outs = circle_jury(t0, t1, "scared")
    for k, c in outs.items():
        c.face(t0 + 0.05, "scared")
        noise(c.hip, "rotation_euler", 1, 0.05, 9)
    host_at_stand(t0, t1, "smug")
    mid = (-6.8, -3.9, 3.2)
    cam = Cam()
    cam.key(t0, (-10.5, -18.0, 5.6), mid, lens=24)
    cam.key(t1, (-10.3, -16.6, 5.3), mid, lens=24)
    cam.handheld(0.8)
    sfx(t0, "drumroll", 0.9)


@ST(19, (E(59) + w(60)) / 2, w(60), "SUSPENSE slow push across the exhausted faces in the ring")
def s19(t0, t1):
    cs, outs = circle_jury(t0, t1, "scared")
    host_at_stand(t0, t1, "smug")
    for i, c in enumerate(cs.values()):
        c.face(t0 + 0.05 * i, "scared")
    cam = Cam()
    cam.key(t0, (1.5, -15.0, 8.0), (0.0, 0.0, 3.4), lens=25)
    cam.key(t1, (1.2, -13.6, 7.6), (0.0, 0.0, 3.5), lens=26)
    cam.handheld(0.7)

def out_close(t0, t1, k, wi):
    """Close-up of one eliminated contestant as the host calls their number: buzzer, they crumble."""
    cs, outs = circle_jury(t0, t1, "scared")
    host_at_stand(t0, t1, "shout")
    c = outs[k]
    c.pose(t0, rot=facing(OUT1[k], OUT_CAM[k]))
    c.face(t0, "scared")
    tb = w(wi) + 0.05
    sfx(tb, "buzzer")
    c.act(tb + 0.12, "slump" if k == "rafa" else "hands_head", expr="cry")
    p = Vector(OUT1[k])
    d = (Vector(OUT_CAM[k] + (0,)) - p).normalized()
    side = Vector((-d.y, d.x, 0))
    hd = p + Vector((0, 0, 4.0))
    cam = Cam()
    cam.key(t0, tuple(p + d * 6.8 + side * 1.0 + Vector((0, 0, 4.6))), tuple(hd), lens=30)
    cam.key(t1, tuple(p + d * 5.6 + side * 0.8 + Vector((0, 0, 4.4))), tuple(hd), lens=30)
    cam.crash(t0 + 0.04, 30, 36, 0.07)
    cam.handheld(0.6)


@ST(20, w(60), w(61) - 0.3, "REVEAL 'Cinco,' - close on Caio (#5): buzzer, he crumbles")
def s20(t0, t1):
    out_close(t0, t1, "caio", 60)
    sfx(t0, "sting")


@ST(21, w(61) - 0.3, w(62), "REVEAL 'nove' - close on Rafa (#9): buzzer")
def s20b(t0, t1):
    out_close(t0, t1, "rafa", 61)


@ST(22, w(62), E(63) + 0.25, "REVEAL 'e quatro!' - close on Gabi (#4): buzzer, she cries")
def s20c(t0, t1):
    out_close(t0, t1, "gabi", 63)


@ST(23, E(63) + 0.25, w(64), "the seven still in cheer, confetti; the three walk off crying")
def s20d(t0, t1):
    cs, outs = circle_jury(t0, t1, "cry")
    host_at_stand(t0, t1, "joy")
    for i, c in enumerate(cs.values()):
        c.act(t0 + 0.02 * i, "cheer" if i % 2 else "fists", expr="joy")
    for c in outs.values():
        c.act(t0, "slump", expr="cry")
    cam = Cam()
    cam.key(t0, (2.0, -19.0, 7.5), (0, -2.0, 3.0), lens=22)
    cam.key(t1, (2.6, -21.0, 9.0), (0, -1.5, 2.8), lens=22, ease="EASE_OUT")
    cam.handheld(0.6)
    confetti("cf", (0, 0, 14), (10, 10, 6), t0 - 0.2, n=80)
    sfx(t0 - 0.2, "cheer")

# ================================================================== CHALLENGE 2: the slime course (colourful)
TOP = 3.0                                   # platform tops
PL = {1: (-12, -2), 2: (-8, 2), 3: (-4, -2), 4: (0, 2), 5: (4, -2), 6: (8, 2), 7: (12, -2)}
SW_C = (2.0, 0.0)                           # spinning sweeper post
SW_R = 7.4
SLIME_Z = 0.4
T_THEO = E(95) + 0.15 + 0.45                # the arm hits Theo


def sw_angle(t):
    """Arm direction (deg); it lines up with Theo's platform at T_THEO and turns 45 deg/s."""
    a_theo = math.degrees(math.atan2(PL[6][1] - SW_C[1], PL[6][0] - SW_C[0]))
    return a_theo + 45.0 * (t - T_THEO)


def P(n, dz=0.0):
    x, y = PL[n]
    return (x, y, TOP + dz)


START = (-18.0, 0.0)
FINISH = (18.0, 0.0)


def deck_pos(side, dx=0.0, dy=0.0):
    c = START if side == "start" else FINISH
    return (c[0] + dx, c[1] + dy, TOP)


def slime_course(t0, t1):
    W.sky(1.0)
    plane("grass", 400, 400, (0, 0, -0.02), mat("grass", hexc("#6cbf4a"), 0.9))
    # the slime pool
    Msl = mat("slime", hexc("#7dff2a"), 0.06, emit=hexc("#4ee01a"), estr=0.35, coat=0.6)
    pool = plane("slime", 34, 20, (0, 0, SLIME_Z), Msl)
    noise(pool, "location", 2, 0.05, 8)
    Mw = [mat("tube_pink", hexc("#ff4fa3"), 0.3), mat("tube_cyan", hexc("#2ad4ff"), 0.3), mat("tube_yel", hexc("#ffd92e"), 0.3)]
    for i in range(9):
        cyl(f"tubeN{i}", 1.0, 3.8, (-15.2 + i * 3.8, 10.6, 0.9), Mw[i % 3], 24, rot=(0, 90, 0))
        cyl(f"tubeS{i}", 1.0, 3.8, (-15.2 + i * 3.8, -10.6, 0.9), Mw[(i + 1) % 3], 24, rot=(0, 90, 0))
    # stepping platforms (candy colours, striped)
    cols = ["#ff4a5a", "#ffb02e", "#3cc86a", "#3c8cff", "#b45cff", "#ff5ec8", "#2ad4ff"]
    for n, (x, y) in PL.items():
        cyl(f"pl{n}", 1.6, TOP - 0.3, (x, y, (TOP - 0.3) / 2), mat(f"plc{n}", hexc(cols[n - 1]), 0.3), 32, bev=0.1)
        cyl(f"pl{n}_top", 1.7, 0.3, (x, y, TOP - 0.15), mat("pltop", hexc("#ffffff"), 0.3), 32, bev=0.08)
    # start / finish decks
    for nm, (x, y), c in (("start", START, "#3c8cff"), ("finish", FINISH, "#ff4fa3")):
        box(f"deck_{nm}", (6, 10, TOP), (x, y, TOP / 2), mat(f"deck_{nm}", hexc(c), 0.35), 0.15)
        box(f"deck_{nm}_t", (6.2, 10.2, 0.25), (x, y, TOP - 0.1), mat("deck_top", hexc("#ffd92e"), 0.35), 0.1)
    # finish arch with sign
    Mar = mat("arch", hexc("#ff4a5a"), 0.35)
    for sy in (-4.2, 4.2):
        cyl(f"arch{sy}", 0.6, 8, (FINISH[0] + 1.5, sy, TOP + 4), Mar, 20)
    card("finish_sign", 9.6, 2.4, (FINISH[0] + 1.5, 0, TOP + 8.4), img_mat("mm_finish", os.path.join(TEX, "mm_finish.png"), 0.4, emit=0.5),
         "-X", rot_extra=0)
    # the big challenge sign on a truss behind the course
    Mt = mat("truss", hexc("#2b2b38"), 0.4, metal=0.6)
    for sx in (-11, 11):
        box(f"truss{sx}", (0.8, 0.8, 16), (sx, 22, 8), Mt, 0.05)
    card("d2_sign", 22, 8.25, (0, 21.5, 12), img_mat("mm_d2", os.path.join(TEX, "mm_d2.png"), 0.4, emit=0.4), "-Y")
    # giant inflatables / balloon arches all around
    rnd = random.Random(5)
    bcols = ["#ff4a5a", "#ffb02e", "#3cc86a", "#3c8cff", "#b45cff", "#ff5ec8", "#2ad4ff", "#ffd92e"]
    for k in range(26):
        a = math.pi * k / 25
        x, y = math.cos(a) * 28, 14 + math.sin(a) * 16
        sphere(f"bal{k}", 1.3, (x, y, 1.3 + math.sin(a) * 14), mat(f"bal{k % 8}", hexc(bcols[k % 8]), 0.25, coat=0.5), seg=14)
    for i, (x, y) in enumerate(((-26, 4), (26, 4), (-24, 18), (24, 18), (-8, 30), (8, 30))):
        for j in range(4):
            sphere(f"tow{i}_{j}", 2.4 - j * 0.35, (x, y, 2.2 + j * 3.6), mat(f"bal{(i + j) % 8}", hexc(bcols[(i + j) % 8]), 0.25, coat=0.5), seg=18)
    # spinning sweeper
    cyl("sw_post", 0.6, TOP + 2.0, (SW_C[0], SW_C[1], (TOP + 2.0) / 2), mat("sw_post", hexc("#ffd92e"), 0.3), 24)
    piv = empty("sw_piv", (SW_C[0], SW_C[1], TOP + 1.2))
    box("sw_arm", (SW_R * 2, 0.6, 0.6), (0, 0, 0), mat("sw_arm", hexc("#ff3b3b"), 0.3), 0.2, parent=piv)
    for sx in (-1, 1):
        cyl(f"sw_pad{sx}", 0.55, 1.6, (sx * (SW_R - 0.8), 0, 0), mat("sw_pad", hexc("#2a2a33"), 0.5), 20, rot=(0, 90, 0), parent=piv)
    cyl("sw_hub", 1.0, 1.0, (0, 0, 0), mat("sw_post", hexc("#ffd92e"), 0.3), 24, parent=piv)
    ta, tb = t0 - 0.3, t1 + 0.3
    piv.rotation_euler[2] = math.radians(sw_angle(ta))
    piv.keyframe_insert("rotation_euler", index=2, frame=F(ta))
    piv.rotation_euler[2] = math.radians(sw_angle(tb))
    piv.keyframe_insert("rotation_euler", index=2, frame=F(tb))
    set_interp(piv, "rotation_euler", F(ta), "LINEAR")
    set_interp(piv, "rotation_euler", F(tb), "LINEAR")


def splash(name, loc, t, s=1.0):
    """Slime splash: a crown of green blobs and a ring."""
    Msl = mat("slime_blob", hexc("#7dff2a"), 0.08, emit=hexc("#4ee01a"), estr=0.5)
    rnd = random.Random(hash(name) % 1000)
    for i in range(12):
        a = i / 12 * math.tau + rnd.uniform(-0.2, 0.2)
        ob = sphere(f"{name}_{i}", 0.35 * s, (loc[0], loc[1], SLIME_Z), Msl, seg=10)
        ob.scale = (0.01,) * 3
        ob.keyframe_insert("scale", frame=F(t - 0.04))
        ob.scale = (1,) * 3
        ob.keyframe_insert("scale", frame=F(t + 0.05))
        ob.keyframe_insert("location", frame=F(t))
        r = rnd.uniform(1.5, 3.2) * s
        ob.location = (loc[0] + math.cos(a) * r * 0.6, loc[1] + math.sin(a) * r * 0.6, SLIME_Z + rnd.uniform(2.0, 3.8) * s)
        ob.keyframe_insert("location", frame=F(t + 0.25))
        ob.location = (loc[0] + math.cos(a) * r, loc[1] + math.sin(a) * r, SLIME_Z)
        ob.keyframe_insert("location", frame=F(t + 0.6))
        ob.scale = (0.01,) * 3
        ob.keyframe_insert("scale", frame=F(t + 0.65))
    ring = cyl(f"{name}_ring", 1.0, 0.15, (loc[0], loc[1], SLIME_Z + 0.05), Msl, 32)
    ring.scale = (0.1, 0.1, 1)
    ring.keyframe_insert("scale", frame=F(t))
    ring.scale = (3.2 * s, 3.2 * s, 1)
    ring.keyframe_insert("scale", frame=F(t + 0.5))
    ring.scale = (0.01, 0.01, 1)
    ring.keyframe_insert("scale", frame=F(t + 0.9))
    sfx(t, "splat")


def hop(c, t, p0, p1, h=1.8, dur=0.5):
    p0, p1 = Vector(p0), Vector(p1)
    c.pose(t, loc=tuple(p0), hipz=-0.35, rot=facing(tuple(p0), tuple(p1)))
    mid = (p0 + p1) / 2 + Vector((0, 0, h))
    c.pose(t + dur * 0.5, loc=tuple(mid), hipz=0, legL=(40, 0), legR=(-20, 0), armL=(140, 30), armR=(140, 30))
    c.pose(t + dur, loc=tuple(p1), hipz=-0.3, legL=(0, 0), legR=(0, 0), armL=(30, 30), armR=(30, 30))
    c.pose(t + dur + 0.12, hipz=0.0)


def fall_in(c, t, p0, p1, dur=0.55, spin=1.0, splash_s=1.0):
    """Fly from p0 into the slime at p1 (ends waist-deep, flailing)."""
    p0, p1 = Vector(p0), Vector(p1)
    c.pose(t, loc=tuple(p0))
    mid = (p0 + p1) / 2 + Vector((0, 0, 1.6))
    c.pose(t + dur * 0.45, loc=tuple(mid), armL=(160, 50), armR=(160, 50), legL=(30, 10), legR=(-20, 10))
    c.pose(t + dur, loc=(p1.x, p1.y, SLIME_Z - 2.9))
    r = c.root
    key(r, "rotation_euler", F(t), None, index=0)
    r.rotation_euler[0] = math.radians(70 * spin)
    key(r, "rotation_euler", F(t + dur * 0.6), None, index=0)
    r.rotation_euler[0] = 0
    key(r, "rotation_euler", F(t + dur + 0.1), None, index=0)
    c.face(t, "panic")
    splash(c.name + "_spl", (p1.x, p1.y), t + dur, splash_s)
    acting.panic(c, t + dur + 0.1, t + dur + 3.0)
    c.face(t + dur + 0.15, "cry")


def in_slime(c, t0, t1, xy, expr="cry"):
    c.pose(t0, loc=(xy[0], xy[1], SLIME_Z - 2.9))
    acting.panic(c, t0, t1, 5.0)
    c.face(t0, expr)


SLIMED = {"lia": (-1.8, 0.4), "duda": (-10.6, 0.4), "kenji": (-9.0, -0.8), "theo": (7.0, 5.4)}


def course_host(t0, t1, loc=None, rot=-90, expr="grin"):
    H = host(t0, t1, expr)
    H.pose(t0, loc=loc or deck_pos("finish", 0.5, -3.2), rot=rot)
    return H


@S(24, 64, 69, "REVEAL 'Desafio dois: o chao e slime!' crane over the colourful slime course")
def s19(t0, t1):
    slime_course(t0, t1)
    H = host(t0, t1, "joy")
    H.pose(t0, loc=deck_pos("start", 1.6, -3.6), rot=-60)
    H.act(t0 + 0.05, "cheer", expr="joy")
    H.act(t0 + 1.1, "point", expr="grin", armR=(100, -10))
    lips(H, t0, t1)
    for i, k in enumerate(("bia", "leo", "theo", "duda", "kenji", "nina", "lia")):
        c = contestant(k, t0, t1, "gasp")
        c.pose(t0, loc=deck_pos("start", -1.6 + (i % 2) * 1.6, -3.6 + i * 1.2), rot=-90)
        c.act(t0 + 0.4 + 0.05 * i, "shock" if i % 2 else "hands_head", expr="gasp")
    cam = Cam()
    cam.key(t0, (-4, -30, 26), (2, 4, 2), lens=22)
    cam.key(t1, (-22, -20, 9), (-6, 2, 3), lens=22, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0, "whoosh")
    sfx(t0 + 0.2, "rise", 0.7)
    sfx(t0 + 0.4, "crowd", 0.5)


@S(25, 69, 75, "'So tres chegam do outro lado!' wide: Bia hops to the finish, the arm swats Lia into the slime")
def s20(t0, t1):
    slime_course(t0, t1)
    H = course_host(t0, t1)
    lips(H, t0, t1)
    H.act(t0 + 0.1, "point", expr="shout")
    N = contestant("nina", t0, t1, "determined")
    N.pose(t0, loc=deck_pos("finish", -1.2, 1.0), rot=-90)
    N.act(t0 + 0.6, "fists", expr="grin")
    B = contestant("bia", t0, t1, "determined")
    hop(B, t0 + 0.1, P(6), P(7), 1.6, 0.55)
    hop(B, t0 + 0.9, P(7), deck_pos("finish", -1.6, -1.0), 1.8, 0.6)
    B.act(t0 + 1.6, "cheer", expr="joy")
    L_ = contestant("lia", t0, t1, "worried")
    t_hit = T_THEO - 1.41 - 8.0
    L_.pose(t0, loc=P(4), rot=-90)
    L_.act(t0, "brace", expr="worried")
    fall_in(L_, t_hit, P(4), (SLIMED["lia"][0], SLIMED["lia"][1], 0), 0.6)
    sfx(t_hit, "bonk")
    D_ = contestant("duda", t0, t1, "worried")
    D_.pose(t0, loc=P(1), rot=-60)
    K = contestant("kenji", t0, t1, "determined")
    K.pose(t0, loc=P(2), rot=-120)
    for nm, dy in (("leo", -2.0), ("theo", 1.0)):
        c = contestant(nm, t0, t1, "determined")
        c.pose(t0, loc=deck_pos("start", 1.5, dy), rot=-90)
    cam = Cam()
    cam.key(t0, (-1, -27, 10), (3, 0, 3.0), lens=24)
    cam.key(t1, (3, -26, 9), (5, 0, 3.0), lens=24)
    cam.handheld(0.5)


@S(26, 75, 78, "Duda slipping on her platform: 'Kenji, me puxa!'")
def s21(t0, t1):
    slime_course(t0, t1)
    D_ = contestant("duda", t0, t1, "panic")
    K = contestant("kenji", t0, t1, "worried")
    D_.pose(t0, loc=P(1), rot=facing(P(1), P(2)))
    K.pose(t0, loc=P(2), rot=facing(P(2), P(1)))
    acting.panic(D_, t0, t1, 6.0)
    noise(D_.hip, "rotation_euler", 1, 0.18, 4)
    D_.pose(t0, hipz=-0.3, legL=(25, 12), legR=(-15, 12))
    lips(D_, t0, t1, "shout")
    K.act(t0 + 0.4, "reach", expr="worried")
    in_slime(contestant("lia", t0, t1), t0, t1, SLIMED["lia"])
    cam = Cam()
    cam.push(t0, t1, up(P(1), 4.2), 9.8, 8.2, yaw=facing(P(1), P(2)) - 35, pitch=6, lens=26)
    cam.handheld(0.9)
    sfx(t0, "wind", 0.4)


@S(27, 78, 84, "'Eu divido o premio com voce!' Kenji leans out, they grab hands")
def s22(t0, t1):
    slime_course(t0, t1)
    D_ = contestant("duda", t0, t1, "scared")
    K = contestant("kenji", t0, t1, "determined")
    D_.pose(t0, loc=P(1), rot=facing(P(1), P(2)))
    K.pose(t0, loc=P(2), rot=facing(P(2), P(1)))
    D_.act(t0 + 0.05, "reach", expr="scared", armR=(95, 0), armL=(95, 0))
    K.act(t0 + 0.05, "reach", expr="determined", armR=(95, 0), armL=(95, 0), torso=(0, 25, 0))
    noise(D_.hip, "rotation_euler", 1, 0.12, 5)
    noise(K.hip, "rotation_euler", 1, 0.08, 6)
    lips(D_, t0, t1, "shout")
    mid = (Vector(P(1)) + Vector(P(2))) / 2
    a, b = Vector(P(1)), Vector(P(2))
    n = Vector((-(b - a).y, (b - a).x, 0)).normalized()
    if n.y > 0:
        n = -n
    yaw = math.degrees(math.atan2(n.x, -n.y))
    cam = Cam()
    cam.orbit(t0, t1, up(tuple(mid), 4.0), 9.5, yaw - 8, yaw + 8, pitch=8, lens=26)
    cam.handheld(0.6)


@ST(28, w(84), E(87), "Kenji: 'Ta escorregando!' feet sliding on the slimy platform")
def s23(t0, t1):
    slime_course(t0, t1)
    D_ = contestant("duda", t0, t1, "scared")
    K = contestant("kenji", t0, t1, "panic")
    D_.pose(t0, loc=P(1), rot=facing(P(1), P(2)))
    D_.act(t0, "reach", expr="scared", armR=(95, 0), armL=(95, 0))
    K.pose(t0, loc=P(2), rot=facing(P(2), P(1)))
    K.act(t0, "reach", expr="panic", armR=(95, 0), armL=(95, 0), torso=(0, 25, 0))
    acting.wiggle(K, t0, t1, "legL", (30, 8), 7.0, (10, 8))
    acting.wiggle(K, t0 + 0.07, t1, "legR", (30, 8), 7.0, (-10, 8))
    noise(K.root, "location", 0, 0.15, 3)
    lips(K, t0, t1, "shout")
    cam = Cam()
    cam.push(t0, t1, up(P(2), 4.0), 8.8, 7.2, yaw=facing(P(2), P(1)) + 30, pitch=5, lens=26)
    cam.handheld(1.3)


@ST(29, E(87), w(88), "Both fall into the slime: SPLASH")
def s24(t0, t1):
    slime_course(t0, t1)
    in_slime(contestant("lia", t0, t1), t0, t1, SLIMED["lia"])
    D_ = contestant("duda", t0, t1, "panic")
    K = contestant("kenji", t0, t1, "panic")
    D_.pose(t0, rot=facing(P(1), P(2)))
    K.pose(t0, rot=facing(P(2), P(1)))
    fall_in(D_, t0, P(1), (SLIMED["duda"][0], SLIMED["duda"][1], 0), 0.5)
    fall_in(K, t0 + 0.06, P(2), (SLIMED["kenji"][0], SLIMED["kenji"][1], 0), 0.5, spin=-1)
    cam = Cam()
    cam.key(t0, (-8, -19, 8.0), (-10, 0, 3.5), lens=22)
    cam.key(t1, (-8.5, -18, 6.0), (-10, 0, 1.5), lens=22)
    cam.handheld(1.0)
    cam.crash(t0 + 0.5, 24, 28, 0.08)


@ST(30, w(88), w(92), "Theo blocks the narrow platform, arms wide: 'Ninguem passa por mim!' Leo behind him")
def s24b(t0, t1):
    slime_course(t0, t1)
    L = contestant("leo", t0, t1, "angry")
    T = contestant("theo", t0, t1, "smug")
    L.pose(t0, loc=P(5), rot=facing(P(5), P(6)))
    T.pose(t0, loc=P(6), rot=facing(P(6), P(5)))
    T.act(t0 + 0.05, "brace", expr="smug", armL=(80, -70), armR=(80, -70))
    lips(T, t0, t1, "shout")
    L.act(t0 + 0.3, "fists", expr="angry")
    for k in ("lia", "duda", "kenji"):
        in_slime(contestant(k, t0, t1), t0, t1, SLIMED[k])
    mid = (Vector(P(5)) + Vector(P(6))) / 2
    tgt = (mid.x + 1.0, mid.y, TOP + 3.4)
    cam = Cam()
    cam.key(t0, (P(6)[0] + 9.0, P(6)[1] - 9.5, TOP + 6.0), tgt, lens=24)
    cam.key(t1, (P(6)[0] + 8.0, P(6)[1] - 8.5, TOP + 5.6), tgt, lens=24)
    cam.handheld(0.6)
    sfx(t0, "stomp", 0.6)


@ST(31, w(92), E(95) + 0.15, "Leo behind Theo: 'Sai da frente, Theo!' - he jumps the sweeper arm")
def s25(t0, t1):
    slime_course(t0, t1)
    L = contestant("leo", t0, t1, "shout")
    T = contestant("theo", t0, t1, "worried")
    L.pose(t0, loc=P(5), rot=facing(P(5), P(6)))
    T.pose(t0, loc=P(6), rot=facing(P(6), P(7)))
    T.act(t0 + 0.1, "brace", expr="worried")
    L.act(t0 + 0.05, "point", expr="shout")
    lips(L, t0, t1, "shout")
    t_leo = T_THEO - 1.41 - 0.28
    acting.jump(L, t_leo, 2.3, 0.6, loc=P(5))
    sfx(t_leo, "boing", 0.6)
    look_at(T, t0 + 0.6, (P(5)[0], P(5)[1], P(5)[2] + 4.6))
    for k in ("lia", "duda", "kenji"):
        in_slime(contestant(k, t0, t1), t0, t1, SLIMED[k])
    cam = Cam()
    cam.key(t0, (8.5, 11.0, 8.2), (5.0, -1.0, TOP + 3.6), lens=26)
    cam.key(t1, (8.0, 10.0, 7.8), (5.0, -1.0, TOP + 3.8), lens=26)
    cam.handheld(0.7)


@ST(32, E(95) + 0.15, w(99), "WHAM: the arm sweeps Theo off into the slime; Leo leaps past")
def s26(t0, t1):
    slime_course(t0, t1)
    L = contestant("leo", t0, t1, "determined")
    T = contestant("theo", t0, t1, "worried")
    L.pose(t0, loc=P(5), rot=facing(P(5), P(6)))
    T.pose(t0, loc=P(6), rot=facing(P(6), P(7)))
    T.face(T_THEO - 0.25, "terror")
    fall_in(T, T_THEO, P(6), (SLIMED["theo"][0], SLIMED["theo"][1], 0), 0.6)
    sfx(T_THEO, "bonk")
    hop(L, T_THEO + 0.35, P(5), P(6), 1.8, 0.5)
    L.act(T_THEO + 0.95, "fists", expr="grin")
    for k in ("lia", "duda", "kenji"):
        in_slime(contestant(k, t0, t1), t0, t1, SLIMED[k])
    cam = Cam()
    cam.key(t0, (10, -16, 8), (7, 1, 3.5), lens=24)
    cam.key(t1, (11, -17, 7), (9, 3, 2.5), lens=24)
    cam.handheld(0.8)
    cam.crash(T_THEO + 0.02, 24, 29, 0.08)


FIN_POS = {"bia": (1.0, -2.0), "leo": (1.0, 0.0), "nina": (1.0, 2.0)}


def finish_lineup(t0, t1, expr="worried"):
    cs = {}
    for k, (dx, dy) in FIN_POS.items():
        c = contestant(k, t0, t1, expr)
        c.pose(t0, loc=deck_pos("finish", dx, dy), rot=-90)
        cs[k] = c
    for k in ("theo", "lia", "duda", "kenji"):
        in_slime(contestant(k, t0, t1), t0, t1, SLIMED[k])
    return cs


@ST(33, w(99), E(103), "SUSPENSE host IN FRONT of the three on the finish deck: 'E os tres finalistas sao...'")
def s27(t0, t1):
    slime_course(t0, t1)
    cs = finish_lineup(t0, t1)
    for c in cs.values():
        tired(c, t0 - 0.3, 0.5)
    hp = deck_pos("finish", -2.4, 0.0)
    H = course_host(t0, t1, loc=hp, rot=-78, expr="smug")
    H.act(t0 + 0.05, "think", expr="smug")
    lips(H, t0, t1)
    tgt = (hp[0] + 1.2, hp[1], hp[2] + 3.3)
    cam = Cam()
    cam.key(t0, (hp[0] - 12.5, hp[1] - 3.0, hp[2] + 5.0), tgt, lens=24)
    cam.key(t1, (hp[0] - 10.5, hp[1] - 2.4, hp[2] + 4.6), tgt, lens=24)
    cam.handheld(0.5)
    sfx(t0, "heartbeat", 0.9)
    sfx(t0 + 0.1, "tension", 0.7)


@ST(34, E(103), w(104), "SUSPENSE the three finalists panting, sweat, slow push; drumroll")
def s28(t0, t1):
    slime_course(t0, t1)
    cs = finish_lineup(t0, t1, "scared")
    for c in cs.values():
        tired(c, t0 - 0.3, 0.5)
        c.face(t0 + 0.1, "scared")
    hp = deck_pos("finish", -2.4, 0.0)
    course_host(t0, t1, loc=hp, rot=-78, expr="smug")
    c3 = deck_pos("finish", 1.0, 0.0)
    tgt = (c3[0], c3[1], c3[2] + 3.6)
    cam = Cam()
    cam.key(t0, (c3[0] - 9.0, c3[1] + 6.5, c3[2] + 5.2), tgt, lens=26)
    cam.key(t1, (c3[0] - 7.8, c3[1] + 5.6, c3[2] + 4.8), tgt, lens=26)
    cam.handheld(0.8)
    sfx(t0, "drumroll", 0.9)


@S(35, 104, 108, "REVEAL 'Bia, Leo e Nina!' host IN FRONT of the three finalists, they celebrate, confetti")
def s29(t0, t1):
    slime_course(t0, t1)
    cs = finish_lineup(t0, t1, "joy")
    hp = deck_pos("finish", -2.4, 0.0)
    H = course_host(t0, t1, loc=hp, rot=-78, expr="shout")
    H.act(t0 + 0.05, "point_l", expr="shout")
    H.act(t0 + 0.9, "cheer", expr="joy")
    lips(H, t0, t1, "shout")
    for i, (k, c) in enumerate(cs.items()):
        c.act(w(104 + i) + 0.05, "cheer", expr="joy")
        acting.jump(c, w(104 + i) + 0.3, 1.0, 0.45, loc=deck_pos("finish", *FIN_POS[k]))
    tgt = (hp[0] + 1.6, hp[1], hp[2] + 3.4)
    cam = Cam()
    cam.key(t0, (hp[0] - 11.0, hp[1] - 3.4, hp[2] + 5.0), tgt, lens=23)
    cam.key(t1, (hp[0] - 13.0, hp[1] - 4.5, hp[2] + 6.4), tgt, lens=23, ease="EASE_OUT")
    cam.crash(t0 + 0.04, 23, 26, 0.08)
    cam.handheld(0.6)
    confetti("cf", (FINISH[0], 0, TOP + 10), (5, 5, 3), t0 + 0.1, n=70)
    sfx(t0, "sting")
    sfx(t0 + 0.05, "cheer")
    sfx(t0 + 0.05, "confetti")


# ================================================================== CHALLENGE 3: the case above the clouds (grey night)
ZT = 70.0                                     # platform height at the top
DECK = 0.3                                    # deck surface above the platform root
LOC3 = {"bia": (-1.5, 0.9), "leo": (1.5, 0.9), "nina": (0.0, 1.95), "host": (-3.6, -0.6)}
CASE_TOP = 2.75                               # case height above the deck


def p3(k, z, dx=0.0, dy=0.0):
    x, y = LOC3[k]
    return (x + dx, y + dy, z + DECK)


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
        plane("cloud_sea", 600, 600, (0, 0, z - 2.0), mat("cloud_sea", (0.3, 0.32, 0.35), 0.95, emit=(0.06, 0.06, 0.07), estr=0.3))


def white_clouds(z, n=46, spread=70, seed=2):
    mat("cloud_white", (0.98, 0.9, 0.82), 0.9, emit=(0.9, 0.6, 0.4), estr=0.25)
    W.cloud_field("wc", (0, 0, z), (spread, spread, 3), n, seed=seed, scale=(2.2, 4.2))
    plane("cloud_sea", 600, 600, (0, 0, z - 2.0), mat("cloud_sea", (0.95, 0.8, 0.7), 0.95, emit=(0.8, 0.5, 0.35), estr=0.25))


def platform3(z0, z1=None, t0=0.0, t1=0.0, open_t=None, warm=False):
    """Round steel platform on a giant column, with the million case on a pedestal in the middle."""
    root = empty("plat", (0, 0, z0))
    Ms = mat("steel", hexc("#5a5d63"), 0.35, metal=0.7)
    Md = mat("deck3", hexc("#3a3c41"), 0.6, metal=0.3)
    cyl("deck3", 4.6, 0.5, (0, 0, DECK - 0.25), Md, 64, bev=0.06, parent=root)
    for k in range(16):
        a = k / 16 * math.tau
        box(f"hz{k}", (1.6, 0.35, 0.08), (math.cos(a) * 4.35, math.sin(a) * 4.35, DECK + 0.02),
            mat("hz_y" if k % 2 else "hz_k", hexc("#e8c23a") if k % 2 else hexc("#1a1a1d"), 0.5), 0.02,
            rot=(0, 0, math.degrees(a) + 90), parent=root)
    cyl("column", 1.5, 400, (0, 0, -200), Ms, 32, parent=root)
    for k in range(4):
        a = k / 4 * math.tau + math.pi / 4
        b = box(f"brace{k}", (0.3, 0.3, 5.4), (math.cos(a) * 2.6, math.sin(a) * 2.6, -2.0), Ms, 0.03, parent=root)
        b.rotation_euler = (math.radians(38 * math.sin(a)), math.radians(-38 * math.cos(a)), 0)
    cyl("ped3", 0.6, 2.2, (0, 0, DECK + 1.1), mat("ped3", hexc("#d8d8dc"), 0.3), 32, bev=0.05, parent=root)
    Mc = mat("case", hexc("#2a2a33"), 0.35, metal=0.5)
    box("case3", (2.0, 1.2, 0.45), (0, 0, DECK + 2.42), Mc, 0.06, parent=root)
    box("case3_band", (2.02, 1.22, 0.1), (0, 0, DECK + 2.42), mat("gold", hexc("#e8b830"), 0.25, 0.8), 0.02, parent=root)
    hinge = empty("case3_hinge", (0, 0.6, DECK + 2.64), parent=root)
    box("case3_lid", (2.0, 1.2, 0.2), (0, -0.6, 0.1), Mc, 0.06, parent=hinge)
    Mbill = img_mat("dz_bill", os.path.join(TEX, "dz_bill.png"), 0.6)
    for i in range(3):
        box(f"bills3{i}", (0.55, 0.5, 0.3), (-0.6 + i * 0.6, 0, DECK + 2.55), Mbill, 0.02, parent=root)
    glow = light("case3_glow", "POINT", (0, 0, DECK + 3.4), 0, (1.0, 0.82, 0.4), 0.5)
    glow.parent = root
    if open_t is not None:
        key(hinge, "rotation_euler", F(open_t), (0, 0, 0))
        key(hinge, "rotation_euler", F(open_t + 0.18), (math.radians(-120), 0, 0))
        key(hinge, "rotation_euler", F(open_t + 0.32), (math.radians(-105), 0, 0))
        glow.data.energy = 0
        glow.data.keyframe_insert("energy", frame=F(open_t))
        glow.data.energy = 500
        glow.data.keyframe_insert("energy", frame=F(open_t + 0.2))
    else:
        glow.data.energy = 60
    # work light over the deck (warm pool of light in the grey night)
    if not warm:
        lt = light("deck_light", "AREA", (0, -3, z0 + 11), 2600, (1.0, 0.88, 0.7), 6, rot=(15, 0, 0))
        if z1 is not None:
            lt.keyframe_insert("location", frame=F(t0))
            lt.location = (0, -3, z1 + 11)
            lt.keyframe_insert("location", frame=F(t1))
    if z1 is not None:
        root.keyframe_insert("location", frame=F(t0))
        root.location = (0, 0, z1)
        root.keyframe_insert("location", frame=F(t1))
    return root


def cast3(t0, t1, z, who=("bia", "leo", "nina"), grab=True, expr="determined", z1=None, tr0=None, tr1=None):
    cs = {}
    for k in who:
        c = host(t0, t1, "grin") if k == "host" else contestant(k, t0, t1, expr)
        c.pose(t0, loc=p3(k, z), rot=facing(LOC3[k], (0, 0)))
        if z1 is not None:
            c.pose(tr0, loc=p3(k, z))
            c.pose(tr1, loc=p3(k, z1))
        if grab and k != "host":
            c.pose(t0, armL=(62, -14), armR=(62, -14), torso=(0, 12, 0))
        noise(c.hip, "rotation_euler", 1, 0.06, 5)
        cs[k] = c
    return cs


def wind_on(cs):
    for c in cs.values():
        noise(c.hip, "rotation_euler", 0, 0.05, 3)


@S(36, 108, 110, "INDOOR 'Ultimo desafio:' dark grey night, the platform on the ground under a work light, lightning")
def s29(t0, t1):
    night_world(flashes=(t0 + 0.25,))
    plane("yard", 400, 400, (0, 0, 0), mat("yard", hexc("#4a4c50"), 0.85))
    platform3(0.0)
    cast3(t0, t1, 0.0, who=("bia", "leo", "nina", "host"), grab=False, expr="worried")
    Mt = mat("truss", hexc("#2b2b38"), 0.4, metal=0.6)
    for sx in (-9, 9):
        box(f"t3{sx}", (0.6, 0.6, 12), (sx, 12, 6), Mt, 0.05)
    card("d3_sign", 18, 6.75, (0, 11.6, 9), img_mat("mm_d3", os.path.join(TEX, "mm_d3.png"), 0.4, emit=0.6), "-Y")
    cam = Cam()
    cam.push(t0, t1, (0, 0, 4.0), 17, 14, yaw=-8, pitch=6, lens=24)
    cam.handheld(0.5)
    sfx(t0, "rise", 0.6)


@S(37, 110, 115, "INDOOR 'segurem a mala do milhao.' three pairs of hands grab the gold-banded case")
def s30(t0, t1):
    night_world()
    plane("yard", 400, 400, (0, 0, 0), mat("yard", hexc("#4a4c50"), 0.85))
    platform3(0.0)
    cs = cast3(t0, t1, 0.0, who=("bia", "leo", "nina"), grab=False, expr="determined")
    for i, k in enumerate(("bia", "leo", "nina")):
        c = cs[k]
        c.pose(t0 + 0.2 + 0.15 * i, armL=(20, 0), armR=(20, 0))
        c.pose(t0 + 0.5 + 0.15 * i, armL=(62, -14), armR=(62, -14), torso=(0, 12, 0))
        c.face(t0 + 0.5 + 0.15 * i, "determined")
        sfx(t0 + 0.5 + 0.15 * i, "click", 0.6)
    cam = Cam()
    cam.orbit(t0, t1, (0, 0, DECK + 3.2), 7.5, -30, 25, pitch=26, lens=28)
    cam.handheld(0.4)


@S(38, 115, 122, "INDOOR 'A plataforma vai subir ate as nuvens!' the platform rockets up through grey clouds")
def s31(t0, t1):
    night_world(flashes=(t1 - 0.5,))
    plane("yard", 400, 400, (0, 0, 0), mat("yard", hexc("#4a4c50"), 0.85))
    tr0, tr1 = t0 + 0.3, t1 + 0.4
    zr = 46.0
    platform3(0.0, zr, tr0, tr1)
    cast3(t0, t1, 0.0, who=("bia", "leo", "nina", "host"), z1=zr, tr0=tr0, tr1=tr1)
    grey_clouds(34, n=30, spread=50, sea=False)
    cam = Cam()
    cam.key(t0, (0, -20, 3), (0, 0, 5), lens=24)
    cam.key(t0 + 1.2, (0, -27, 6), (0, 0, 16), lens=22)
    cam.key(t1, (0, -30, 12), (0, 0, zr + 3), lens=22, ease="EASE_IN")
    cam.handheld(0.8)
    sfx(t0 + 0.2, "rise")
    sfx(t0 + 0.4, "rocket", 0.6)
    sfx(t0 + 1.0, "wind", 0.7)


@S(39, 122, 127, "INDOOR Nina, way up, looks down: 'Eu tenho medo de altura...' (vertigo high angle)")
def s32(t0, t1):
    night_world()
    platform3(ZT)
    grey_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT)
    wind_on(cs)
    N = cs["nina"]
    N.face(t0, "scared")
    N.pose(t0 + 0.3, head=(0, 30, 0))
    lips(N, t0, t1)
    acting.wiggle(N, t0, t1, "armL", (6, 3), 9.0, (62, -14))
    cs["bia"].face(t0, "determined")
    cs["leo"].face(t0, "worried")
    tgt = (0.0, 1.95, ZT + DECK + 4.5)
    cam = Cam()
    cam.key(t0, (0.0, -4.2, ZT + DECK + 3.2), tgt, lens=34, focus=tgt, fstop=2.8)
    cam.key(t1, (0.0, -3.4, ZT + DECK + 3.1), tgt, lens=34, focus=tgt, fstop=2.8)
    cam.handheld(0.8)
    sfx(t0, "wind", 0.8)


@ST(40, w(127), w(132), "INDOOR 'Eu tenho medo de altura!' Nina lets go - parachute - and jumps off")
def s33(t0, t1):
    night_world(flashes=(E(131) - 0.1,))
    platform3(ZT)
    grey_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT)
    wind_on(cs)
    N = cs["nina"]
    N.face(t0, "panic")
    lips(N, t0, E(131), "shout")
    tl = E(131) - 0.35
    N.pose(tl, armL=(150, 30), armR=(150, 30), torso=(0, 0, 0))
    N.face(tl, "scream")
    chute(N, tl + 0.15, "#ff5ec8")
    pe = p3("nina", ZT, 0, 2.6)
    N.pose(tl + 0.5, loc=pe, rot=0)
    N.pose(tl + 0.8, loc=(pe[0], pe[1] + 1.6, pe[2] + 0.8))
    N.pose(t1 + 0.4, loc=(pe[0] + 0.5, pe[1] + 3.5, pe[2] - 5.5))
    sfx(tl, "gasp", 0.7)
    for k in ("bia", "leo"):
        cs[k].face(tl + 0.2, "shock")
    cam = Cam()
    cam.key(t0, (-10.0, 4.5, ZT + 6.5), (0.0, 2.6, ZT + 3.4), lens=24)
    cam.key(t1, (-11.0, 5.5, ZT + 5.0), (0.0, 4.0, ZT + 1.0), lens=24)
    cam.handheld(0.8)


@S(41, 132, 139, "INDOOR Leo across the case: 'Bia, solta que eu te dou metade!'")
def s34(t0, t1):
    night_world()
    platform3(ZT)
    grey_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT, who=("bia", "leo"))
    wind_on(cs)
    L, B = cs["leo"], cs["bia"]
    L.face(t0, "smug")
    lips(L, t0, t1)
    acting.look(L, t0 + 0.1, yaw=-30)
    B.face(t0 + 0.6, "sus")
    acting.look(B, t0 + 0.5, yaw=30)
    tgt = (0, 0.9, ZT + DECK + 4.2)
    cam = Cam()
    cam.key(t0, (0.4, -9.2, ZT + 5.2), tgt, lens=28, focus=tgt, fstop=2.8)
    cam.key(t1, (0.2, -7.6, ZT + 5.0), tgt, lens=28, focus=tgt, fstop=2.8)
    cam.handheld(0.6)
    sfx(t0, "wind", 0.5)


@S(42, 139, 149, "INDOOR Bia close, smirking: 'Voce ja me ofereceu isso, Leo!'")
def s35(t0, t1):
    night_world()
    platform3(ZT)
    grey_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT, who=("bia", "leo"))
    wind_on(cs)
    B = cs["bia"]
    B.face(t0, "smug")
    acting.look(B, t0 + 0.05, yaw=-25)
    lips(B, t0, t1)
    hb = Vector(p3("bia", ZT)) + Vector((0, 0, 4.5))
    cam = Cam()
    cam.key(t0, tuple(hb + Vector((1.8, -7.6, 0.6))), tuple(hb + Vector((0, 0, -0.8))), lens=28)
    cam.key(t1, tuple(hb + Vector((1.5, -6.8, 0.5))), tuple(hb + Vector((0, 0, -0.8))), lens=28)
    cam.handheld(0.6)


@S(43, 149, 153, "INDOOR Leo shaking: 'Eu nao aguento mais!' - lets go, parachute, gone")
def s36(t0, t1):
    night_world(flashes=(E(152) + 0.15,))
    platform3(ZT)
    grey_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT, who=("bia", "leo"))
    wind_on(cs)
    L, B = cs["leo"], cs["bia"]
    tired(L, t0)
    L.pose(t0 + 0.25, armL=(62, -14), armR=(62, -14))
    acting.wiggle(L, t0, E(152), "armR", (8, 4), 10.0, (62, -14))
    L.face(t0, "cry")
    lips(L, t0, E(152), "shout")
    tl = E(152) + 0.05
    L.pose(tl, armL=(150, 30), armR=(150, 30), torso=(0, 0, 0))
    chute(L, tl + 0.12, "#3c8cff")
    pe = p3("leo", ZT, 2.8, 0)
    L.pose(tl + 0.45, loc=pe)
    L.pose(tl + 0.75, loc=(pe[0] + 1.6, pe[1], pe[2] + 0.8))
    L.pose(t1 + 0.4, loc=(pe[0] + 3.5, pe[1] - 0.5, pe[2] - 5.0))
    B.face(tl + 0.2, "gasp")
    hl = Vector(p3("leo", ZT)) + Vector((0, 0, 4.4))
    cam = Cam()
    cam.key(t0, tuple(hl + Vector((-1.8, -7.6, 0.6))), tuple(hl + Vector((0, 0, -0.8))), lens=28)
    cam.key(tl, tuple(hl + Vector((-1.6, -7.0, 0.5))), tuple(hl + Vector((0, 0, -0.8))), lens=28)
    cam.key(t1, tuple(hl + Vector((1.0, -9.0, 1.5))), tuple(hl + Vector((1.5, 0, -1.0))), lens=26)
    cam.handheld(0.9)


@ST(44, w(153), E(158), "INDOOR SUSPENSE host IN FRONT of Bia on the platform: 'E quem fica com o milhao... e...'")
def s37(t0, t1):
    night_world(flashes=(t0 + 0.6,))
    platform3(ZT)
    grey_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT, who=("bia", "host"))
    B, H = cs["bia"], cs["host"]
    wind_on(cs)
    tired(B, t0 - 0.2, 0.5)
    B.pose(t0 + 0.3, armL=(62, -14), armR=(62, -14))
    H.pose(t0, loc=p3("host", ZT, 1.4, -2.0), rot=-15)
    H.act(t0 + 0.05, "think", expr="smug")
    lips(H, t0, t1)
    c0 = Vector(p3("host", ZT, 2.6, 0.2)) + Vector((0, 0, 3.6))
    cam = Cam()
    cam.key(t0, tuple(c0 + Vector((1.5, -11.5, 1.6))), tuple(c0), lens=24)
    cam.key(t1, tuple(c0 + Vector((1.2, -10.0, 1.3))), tuple(c0), lens=24)
    cam.handheld(0.6)
    sfx(t0, "heartbeat", 0.9)
    sfx(t0 + 0.1, "tension", 0.7)


@ST(45, E(158), (E(158) + w(159)) / 2, "INDOOR SUSPENSE Bia alone holding the case, arms shaking, sweat, wind")
def s38(t0, t1):
    night_world(flashes=(t0 + 0.9,))
    platform3(ZT)
    grey_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT, who=("bia",))
    B = cs["bia"]
    wind_on(cs)
    tired(B, t0 - 0.2, 0.5)
    B.pose(t0 + 0.3, armL=(62, -14), armR=(62, -14))
    acting.wiggle(B, t0, t1, "armR", (6, 3), 11.0, (62, -14))
    B.face(t0 + 0.1, "scared")
    hb = Vector(p3("bia", ZT)) + Vector((0, 0, 3.6))
    cam = Cam()
    cam.key(t0, tuple(hb + Vector((1.6, -8.5, 1.0))), tuple(hb), lens=26)
    cam.key(t1, tuple(hb + Vector((1.3, -7.2, 0.8))), tuple(hb), lens=26)
    cam.handheld(0.8)
    sfx(t0, "drumroll", 1.0)


@ST(46, (E(158) + w(159)) / 2, w(159), "INDOOR SUSPENSE host IN FRONT of Bia, mic up, slow push, lightning")
def s39(t0, t1):
    night_world(flashes=(t0 + 0.3,))
    platform3(ZT)
    grey_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT, who=("bia", "host"))
    B, H = cs["bia"], cs["host"]
    wind_on(cs)
    tired(B, t0 - 0.2, 0.5)
    B.pose(t0 + 0.3, armL=(62, -14), armR=(62, -14))
    B.face(t0, "scared")
    H.pose(t0, loc=p3("host", ZT, 1.4, -2.0), rot=-15)
    H.face(t0, "sus")
    hh = Vector(p3("host", ZT, 1.9, -1.0)) + Vector((0, 0, 3.8))
    cam = Cam()
    cam.key(t0, tuple(hh + Vector((1.0, -8.8, 0.8))), tuple(hh), lens=26)
    cam.key(t1, tuple(hh + Vector((0.8, -7.4, 0.6))), tuple(hh), lens=26)
    cam.handheld(0.7)


@S(47, 159, 160, "'Bia!' - the sun bursts over the clouds: host IN FRONT points at Bia, the colour comes back")
def s40(t0, t1):
    W.golden_hour(elev=6, az=-30, strength=14)
    platform3(ZT, warm=True)
    white_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT, who=("bia", "host"))
    B, H = cs["bia"], cs["host"]
    H.pose(t0, loc=p3("host", ZT, 1.4, -2.0), rot=-15)
    H.act(t0 + 0.03, "point", expr="shout", armR=(95, -30))
    lips(H, t0, t1, "shout")
    B.face(t0 + 0.05, "joy")
    B.act(t0 + 0.15, "fists", expr="joy")
    c0 = Vector(p3("host", ZT, 2.6, 0.2)) + Vector((0, 0, 3.6))
    cam = Cam()
    cam.key(t0, tuple(c0 + Vector((1.5, -10.5, 1.4))), tuple(c0), lens=24)
    cam.key(t1, tuple(c0 + Vector((1.8, -11.5, 1.8))), tuple(c0), lens=24)
    cam.crash(t0 + 0.05, 24, 28, 0.08)
    cam.handheld(0.6)
    sfx(t0, "sting")
    sfx(t0 + 0.05, "rise")
    sfx(t0 + 0.1, "sparkle")


@S(48, 160, None, "Bia: Eu sou milionaria! case bursts open, money confetti, host cheers, pull out")
def s41(t0, t1):
    W.golden_hour(elev=6, az=-30, strength=14)
    to = t0 + 0.25
    platform3(ZT, open_t=to, warm=True)
    white_clouds(ZT - 24)
    cs = cast3(t0, t1, ZT, who=("bia", "host"), grab=False)
    B, H = cs["bia"], cs["host"]
    B.pose(t0, rot=facing(LOC3["bia"], (-2.5, -8.5)))
    H.pose(t0, rot=facing(LOC3["host"], (-2.5, -8.5)))
    B.act(t0 + 0.05, "hands_face", expr="cry")
    B.act(to + 0.3, "cheer", expr="joy")
    acting.jump(B, to + 0.6, 1.2, 0.5, loc=p3("bia", ZT))
    acting.jump(B, to + 1.4, 1.2, 0.5, loc=p3("bia", ZT))
    H.act(t0 + 0.05, "point", expr="joy", armR=(100, 10))
    H.act(to + 0.9, "cheer", expr="joy")
    lips(B, t0, V.words[-1]["end"], "shout")
    confetti("cf", (0, 0, ZT + 12), (6, 6, 3), to + 0.1, n=90)
    Mbill = img_mat("dz_bill", os.path.join(TEX, "dz_bill.png"), 0.6)
    rnd = random.Random(9)
    for i in range(40):
        p = (rnd.uniform(-1, 1), rnd.uniform(-1, 1), ZT + DECK + 3)
        b = box(f"fly_bill{i}", (0.5, 0.25, 0.02), p, Mbill, 0.0)
        b.scale = (0.01,) * 3
        b.keyframe_insert("scale", frame=F(to))
        b.scale = (1,) * 3
        b.keyframe_insert("scale", frame=F(to + 0.05))
        b.keyframe_insert("location", frame=F(to))
        b.location = (p[0] * 8 + rnd.uniform(-4, 4), p[1] * 8 + rnd.uniform(-4, 4), ZT + rnd.uniform(6, 12))
        b.keyframe_insert("location", frame=F(to + 0.8))
        b.location = (b.location[0] * 1.6, b.location[1] * 1.6, ZT - rnd.uniform(2, 10))
        b.keyframe_insert("location", frame=F(t1 + 0.5))
        for ax in range(3):
            noise(b, "rotation_euler", ax, 3.0, 5)
    cam = Cam()
    c0 = (0, 0, ZT + 4.0)
    cam.key(t0, (-2.5, -8.5, ZT + 5.2), c0, lens=26)
    cam.key(to + 1.2, (-5, -14, ZT + 7), c0, lens=24)
    cam.key(t1, (-20, -34, ZT + 13), (0, 0, ZT + 2), lens=24, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(to, "cashier")
    sfx(to + 0.05, "confetti")
    sfx(to + 0.1, "cheer")
    sfx(to + 0.2, "coin", 0.6)


