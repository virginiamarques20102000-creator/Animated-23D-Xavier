"""desafio10: challenge show "QUEM FICA COM O MILHÃO?" - the user is the host.
Part 1 = intro + challenge 1 (the circle; contestants talk among themselves, the host only announces). Shots keyed to script word indices."""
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


def view(cam, t0, t1, speaker, listener=None, dist=6.5, ang=38, lens=30, push=1.0, dz=0.0, toward=None):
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


def close(cam, t0, t1, key, d0=5.2, d1=4.2, yaw=None, lens=32, pitch=4):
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


def GONE_AT(t):
    out = []
    if t >= w(57):
        out.append("caio")
    if t >= w(68):
        out.append("rafa")
    if t >= w(83):
        out.append("gabi")
    return tuple(out)


# ================================================================== INTRO (host)
@S(1, 0, 2, "HOOK: the ten contestants in their skins, crane down")
def s01(t0, t1):
    arena()
    for i, k in enumerate(skins.ORDER):
        c = contestant(k, t0, t1, "smile" if i % 3 else "gasp")
        c.pose(t0, loc=(-9 + i * 2.0, -1.0 + (i % 2) * 0.8, 0), rot=0)
        c.act(t0 + 0.05 + 0.03 * i, "cheer" if i % 2 else "wave", strength=0.9)
    cam = Cam()
    cam.key(t0, (0, -26, 15), (0, 0, 3.0), lens=22)
    cam.key(t1, (0, -17, 6.5), (0, 0, 3.6), lens=24, ease="EASE_OUT")
    cam.handheld(0.8)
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


@S(3, 4, 10, "Faces: only one leaves with the money (slow orbit)")
def s03(t0, t1):
    arena()
    cs = {}
    for i, k in enumerate(("bia", "leo", "gabi", "caio")):
        c = contestant(k, t0, t1, "worried")
        c.pose(t0, loc=(-3 + i * 2.1, -1.0, 0), rot=(-1) ** i * 8)
        cs[k] = c
    cs["gabi"].face(t0 + 0.6, "gasp")
    look_at(cs["leo"], t0 + 0.8, (-3, -1, 4.6))
    cs["bia"].face(t0 + 1.0, "sus")
    cam = Cam()
    cam.orbit(t0, t1, (0.1, -1, 4.6), 9.5, -30, 15, pitch=4, lens=30)
    cam.handheld(0.6)


@S(4, 10, 15, "The briefcase pops open: a million!")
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


@S(5, 15, 19, "Host: 'Primeiro desafio: o circulo!' - DESAFIO 1 sign behind him")
def s05(t0, t1):
    arena()
    card("d1_sign", 9, 3.4, (3.5, -4, 6.8), img_mat("dz_d1", os.path.join(TEX, "dz_d1.png"), 0.4, emit=0.5), "-Y")
    for sx in (-0.6, 7.6):
        box(f"d1leg{sx}", (0.3, 0.3, 5.1), (sx, -4, 2.55), mat("truss", hexc("#2b2b38"), 0.4, metal=0.6), 0.03)
    H = host(t0, t1, "grin")
    H.pose(t0, loc=HOST_P, rot=-20)
    H.act(t0 + 0.05, "cheer", expr="joy")
    H.act(t0 + 1.3, "point_l", expr="grin")
    lips(H, t0, t1)
    cam = Cam()
    cam.push(t0, t1, up(HOST_P, 4.8), 11.0, 8.0, yaw=-20, pitch=8, lens=26, look=(1.5, -8, 5.2))
    cam.handheld(0.6)
    sfx(t0, "rise", 0.6)


@S(6, 19, 25, "Rules: everyone runs into the red circle (top crane), all inside by the end")
def s06(t0, t1):
    arena()
    for i, k in enumerate(skins.ORDER):
        c = contestant(k, t0, t1, "determined")
        p1 = SPOT[k]
        a = math.atan2(p1[1], p1[0]) if (p1[0] or p1[1]) else -1.57
        p0 = (math.cos(a) * 15, math.sin(a) * 15 - 2, 0)
        tr = t0 + 0.1 + 0.08 * i
        c.pose(t0, loc=p0)
        acting.run(c, tr, tr + 1.5, p0, p1)
        c.pose(tr + 1.55, rot=facing(p1, (0, -3)))
        c.act(tr + 1.6, "fists", expr="determined")
    cam = Cam()
    cam.key(t0, (0, -16, 30), (0, 2, 0), lens=22)
    cam.key(t1, (0, -21, 15), (0, 0, 2), lens=24, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0 + 0.1, "footsteps", 0.7)


@S(7, 25, 26, "'Valendo!' - host throws his arms up, horn, everyone braces")
def s07(t0, t1):
    arena()
    cs = ring_cast(t0, t1, sway=False)
    for c in cs.values():
        c.act(t0 + 0.05, "brace", expr="determined")
    H = host(t0, t1, "shout")
    H.pose(t0, loc=HOST_P, rot=0)
    H.act(t0, "cheer", expr="shout")
    lips(H, t0, t1)
    cam = Cam()
    cam.push(t0, t1, (0, -3, 2.5), 21.0, 18.0, yaw=0, pitch=22, lens=22)
    cam.crash(t0 + 0.05, 22, 27, 0.08)
    cam.handheld(1.0)
    sfx(t0, "alarm", 0.5)
    sfx(t0 + 0.05, "crowd", 0.5)


# ================================================================== CHALLENGE 1: the contestants talk
@S(8, 26, 30, "Leo: 'Bia, sai do circulo...' (over Bia's shoulder)")
def s08(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    L, B = cs["leo"], cs["bia"]
    face_each_other(L, B, "leo", "bia", t0)
    L.face(t0, "smug")
    L.act(t0 + 0.4, "point_l", expr="smug")
    lips(L, t0, t1)
    cam = Cam()
    view(cam, t0, t1, "leo", "bia")


@S(9, 30, 37, "Leo: '...que eu te dou metade do premio!' two-shot, Bia suspicious")
def s09(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    L, B = cs["leo"], cs["bia"]
    face_each_other(L, B, "leo", "bia", t0)
    L.act(t0 + 0.1, "shrug", expr="happy")
    L.act(t0 + 0.9, "reach", expr="grin")
    B.face(t0 + 0.3, "sus")
    B.act(t0 + 0.5, "cross", expr="sus")
    lips(L, t0, t1)
    cam = Cam()
    two_shot(cam, t0, t1, "leo", "bia", side=-1)


@S(10, 37, 38, "Bia: 'Metade?' close, crash zoom")
def s10(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    B = cs["bia"]
    face_each_other(cs["leo"], B, "leo", "bia", t0)
    B.face(t0, "confused")
    B.act(t0 + 0.02, "shrug", expr="confused")
    lips(B, t0, t1)
    cam = Cam()
    view(cam, t0, t1, "bia", "leo", dist=4.8, ang=30, push=0.6)
    cam.crash(t0 + 0.04, 32, 40, 0.08)
    sfx(t0, "whoosh", 0.5)


@S(11, 38, 43, "Bia: 'Eu quero o milhao inteiro!' (over Leo's shoulder); Leo facepalms")
def s11(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    L, B = cs["leo"], cs["bia"]
    face_each_other(L, B, "leo", "bia", t0)
    B.act(t0 + 0.1, "cross", expr="angry")
    B.act(t0 + 0.9, "fists", expr="shout")
    lips(B, t0, t1, "shout")
    L.act(w(42), "facepalm", expr="worried")
    cam = Cam()
    view(cam, t0, t1, "bia", "leo")


@S(12, 43, 48, "Duda leans to Caio: 'Caio, se voce sair agora...'")
def s12(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    D_, C_ = cs["duda"], cs["caio"]
    face_each_other(D_, C_, "duda", "caio", t0)
    D_.act(t0 + 0.1, "lean", expr="smug")
    lips(D_, t0, t1)
    C_.face(t0 + 0.4, "confused")
    cam = Cam()
    view(cam, t0, t1, "duda", "caio")


@S(13, 48, 54, "'...eu te pago uma pizza gigante' - a giant pizza pops in, Caio dreams")
def s13(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    D_, C_ = cs["duda"], cs["caio"]
    face_each_other(D_, C_, "duda", "caio", t0)
    D_.act(t0, "shrug", expr="wink")
    lips(D_, t0, t1)
    pz = Vector(head("caio", 2.4))
    pzo = pizza("pizza", tuple(pz), w(52), 0.9)
    C_.face(w(52) + 0.1, eyes="happy", mouth="open_smile")
    look_at(C_, w(52) + 0.1, tuple(pz))
    cam = Cam()
    view(cam, t0, t1, "caio", "duda", dist=7.5, ang=35, lens=28, dz=0.6)
    face_cam(pzo)
    sfx(w(52), "sparkle", 0.6)


@S(14, 54, 56, "Caio: 'Pizza gigante?' close, delighted")
def s14(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    C_ = cs["caio"]
    face_each_other(cs["duda"], C_, "duda", "caio", t0)
    C_.act(t0 + 0.05, "hands_face", expr="joy")
    lips(C_, t0, t1, "laugh")
    cam = Cam()
    view(cam, t0, t1, "caio", "duda", dist=4.8, ang=30, push=0.8)


@S(15, 56, 57, "'Fechado!' Caio walks happily out of the circle; the others gasp")
def s15(t0, t1):
    arena()
    cs = ring_cast(t0, t1, skip=("caio",))
    C_ = contestant("caio", t0, t1, "joy")
    C_.pose(t0, loc=SPOT["caio"], rot=facing(SPOT["caio"], SPOT["duda"]))
    lips(C_, t0, t1, "laugh")
    leave(C_, "caio", t0 + 0.05, 1.6)
    for k, c in cs.items():
        c.face(t0 + 0.3, "gasp" if k != "duda" else "smug")
        look_at(c, t0 + 0.3, head("caio"))
    cam = Cam()
    cam.key(t0, (14, -6, 7), (3, 2, 2.4), lens=22)
    cam.key(t1, (15, -3, 6.5), (5, 5, 2.4), lens=22)
    cam.handheld(0.8)


@S(16, 57, 60, "Host: 'Numero cinco, eliminado!' buzzer")
def s16(t0, t1):
    host_call(t0, t1)
    sfx(t0 + 0.05, "buzzer")


@S(17, 60, 65, "Rafa: 'Ai, minha perna ta dormindo...' wincing, holding his leg")
def s17(t0, t1):
    arena()
    cs = ring_cast(t0, t1, gone=GONE_AT(t0))
    R = cs["rafa"]
    out = tuple(Vector(SPOT["rafa"]) * 3)
    R.pose(t0, legL=(40, 0), rot=facing(SPOT["rafa"], out))
    R.act(t0 + 0.05, "reach", expr="worried", armR=(40, -10), armL=(40, -10))
    noise(R.hip, "rotation_euler", 1, 0.08, 4)
    lips(R, t0, t1)
    cam = Cam()
    view(cam, t0, t1, "rafa", None, dist=7.0, ang=25, lens=26, push=1.2, dz=-0.8, toward=out)


@S(18, 65, 68, "'ai, ai, ai!' Rafa hops on one leg right over the red line")
def s18(t0, t1):
    arena()
    cs = ring_cast(t0, t1, gone=GONE_AT(t0), skip=("rafa",))
    R = contestant("rafa", t0, t1, "scream")
    R.pose(t0, loc=SPOT["rafa"])
    lips(R, t0, t1, "shout")
    leave(R, "rafa", t0, t1 - t0 + 0.2, mode="hop")
    for c in cs.values():
        c.face(t0 + 0.3, "shock")
        look_at(c, t0 + 0.3, head("rafa"))
    p = Vector(SPOT["rafa"])
    cam = Cam()
    edge = p.normalized() * 7.0
    cam.key(t0, (edge.x + 2.0, edge.y - 13.0, 5.0), (edge.x, edge.y, 2.6), lens=24)
    cam.key(t1, (edge.x + 2.5, edge.y - 13.5, 5.4), (edge.x * 1.3, edge.y * 1.3, 2.8), lens=24)
    cam.handheld(1.2)
    for i in range(3):
        sfx(t0 + i * (t1 - t0) / 3, "boing", 0.5)


@S(19, 68, 71, "Host: 'Numero nove, eliminado!'")
def s19(t0, t1):
    host_call(t0, t1, cam_yaw=-10)
    sfx(t0 + 0.05, "buzzer")


@S(20, 71, 77, "Gabi on the phone: 'Alo, mae? To ganhando um milhao!'")
def s20(t0, t1):
    arena()
    cs = ring_cast(t0, t1, gone=GONE_AT(t0))
    G = cs["gabi"]
    phone(G)
    G.act(t0 + 0.02, "phone", expr="joy")
    lips(G, t0, t1)
    cam = Cam()
    close(cam, t0, t1, "gabi", 5.6, 4.4, lens=30, yaw=-15)
    sfx(t0, "chat", 0.5)


@S(21, 77, 83, "'Como assim, lavar a louca agora?' Gabi shocked, stomps out of the ring")
def s21(t0, t1):
    arena()
    cs = ring_cast(t0, t1, gone=GONE_AT(t0), skip=("gabi",))
    G = contestant("gabi", t0, t1, "shock")
    G.pose(t0, loc=SPOT["gabi"], rot=112)
    phone(G)
    G.act(t0 + 0.02, "phone", expr="shock")
    lips(G, t0, t1, "shout")
    G.act(w(81), "slump", expr="cry")
    leave(G, "gabi", w(81) + 0.15, t1 - w(81) + 0.4)
    for c in cs.values():
        look_at(c, t0 + 0.4, head("gabi"))
        c.face(t0 + 0.4, "confused")
    cam = Cam()
    cam.push(t0, t1, up(SPOT["gabi"], 4.2), 11.0, 9.5, yaw=112, pitch=42, lens=28)
    cam.handheld(0.7)


@S(22, 83, 86, "Host: 'Numero quatro, eliminado!'")
def s22(t0, t1):
    host_call(t0, t1, cam_yaw=-40)
    sfx(t0 + 0.05, "buzzer")


@S(23, 86, 88, "'Sobraram sete!' high wide: seven in the ring cheering, confetti")
def s23(t0, t1):
    arena()
    cs = ring_cast(t0, t1, gone=GONE_AT(t0), sway=False)
    for i, c in enumerate(cs.values()):
        c.act(t0 + 0.05 + 0.04 * i, "cheer" if i % 2 else "fists", expr="joy" if i % 2 else "grin")
    H = host(t0, t1, "joy")
    H.pose(t0, loc=HOST_P, rot=0)
    H.act(t0 + 0.05, "cheer", expr="joy")
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (0, -24, 13), (0, -1, 2), lens=24)
    cam.key(t1, (5, -28, 20), (0, 0, 1), lens=24, ease="EASE_OUT")
    cam.handheld(0.6)
    confetti("cf", (0, 0, 14), (12, 12, 6), t0 + 0.1, n=90)
    sfx(t0 + 0.05, "cheer")
    sfx(t0 + 0.05, "confetti")


@S(24, 88, 93, "Leo: 'Agora ninguem mais sai daqui!' fists, the others nod")
def s24(t0, t1):
    arena()
    cs = ring_cast(t0, t1, gone=GONE_AT(t0))
    L = cs["leo"]
    L.pose(t0, rot=facing(SPOT["leo"], (0, -12)))
    L.act(t0 + 0.05, "fists", expr="determined")
    lips(L, t0, t1, "shout")
    for k, c in cs.items():
        if k != "leo":
            c.act(t0 + 0.4, "cross", expr="determined")
            acting.nod(c, t0 + 0.8)
    cam = Cam()
    cam.push(t0, t1, head("leo", -0.4), 8.5, 6.0, yaw=facing(SPOT["leo"], (0, -12)) + 15, pitch=10, lens=26)
    cam.handheld(0.6)


@S(25, 93, 100, "Host: 'Os sete vao para o proximo desafio.' Host walks forward, the seven behind him")
def s25(t0, t1):
    arena()
    ring_cast(t0, t1, gone=GONE_AT(t0))
    H = host(t0, t1, "grin")
    H.walk(t0, t1, (0, -9.0, 0), (0, -14.0, 0))
    H.pose(t0 + 0.3, armR=(70, -6))
    lips(H, t0, t1)
    cam = Cam()
    cam.track(H, t0, t1, offset=(2.0, -9.0, 1.5), look_up=4.2, lens=26)
    cam.handheld(0.5)


@S(26, 100, None, "'E esse e muito maior.' Crane up: a giant tarp-covered structure with a '?' behind the arena")
def s26(t0, t1):
    arena()
    tarp_tower()
    ring_cast(t0, t1, gone=GONE_AT(t0))
    H = host(t0, t1, "smug")
    H.pose(t0, loc=(0, -14, 0), rot=170)
    H.act(t0 + 0.1, "point", expr="smug", armR=(130, -5))
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (3, -24, 4), (0, -12, 5), lens=26)
    cam.key(t1, (2, -30, 14), (0, 40, 22), lens=24, ease="EASE_IN_OUT")
    sfx(t0 + 0.2, "rise")
    sfx(t1 - 0.6, "boom", 0.7)
