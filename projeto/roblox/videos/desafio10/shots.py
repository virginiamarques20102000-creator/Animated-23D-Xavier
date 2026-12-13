"""desafio10: challenge show "QUEM FICA COM O MILHÃO?" - the user is the host.
Draft = intro + challenge 1 (last one out of the circle). Shots keyed to script word indices."""
from shotkit import *
from rbx import story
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
    """'4 DESAFIOS' screen on legs."""
    Mt = mat("truss", hexc("#2b2b38"), 0.4, metal=0.6)
    for sx in (-4.5, 4.5):
        box(f"b4leg{sx}", (0.5, 0.5, loc[2]), (loc[0] + sx, loc[1], loc[2] / 2), Mt, 0.03)
    card("board4", 10, 5, loc, img_mat("dz_board4", os.path.join(TEX, "dz_board4.png"), 0.4, emit=0.6), "-Y",
         rot_extra=0)
    return loc


# ------------------------------------------------------------------ cast
def host(t0, t1, expr="grin"):
    """The user's character: red bandana with a gem, ginger beard, big pink nose, angry brows, olive outfit,
    backpack straps."""
    H = chars.Char("Host", skin="#f1d0b0", shirt="#6f7a3a", pants="#4a4a2c", hair="none", face="hero",
                   sleeves="short", extras=("beard:#c8622a",))
    c = H.coll
    Mr = mat("bandana", hexc("#d8262e"), 0.6)
    cyl("Host_band", 0.665, 0.34, (0, 0, 0.36), Mr, 40, bev=0.06, parent=H.head, coll=c)
    sphere("Host_dome", 0.64, (0, 0, 0.42), Mr, (1, 1, 0.5), parent=H.head, coll=c, seg=20)
    for k, (dx, dz, ry) in enumerate(((0.12, 0.32, 25), (-0.12, 0.22, -30))):
        box(f"Host_knot{k}", (0.18, 0.5, 0.12), (dx, 0.86, dz), Mr, 0.05, rot=(0, ry, 0), parent=H.head, coll=c)
    sphere("Host_gem", 0.12, (0, -0.68, 0.38), mat("gem", hexc("#3cd0ff"), 0.05, emit=hexc("#40d8ff"), estr=2.5),
           (1, 0.6, 1.2), parent=H.head, coll=c, seg=8)
    sphere("Host_nose", 0.17, (0, -0.68, -0.05), mat("nose", hexc("#f08a9a"), 0.45), (1.0, 0.8, 0.85), parent=H.head,
           coll=c, seg=16)
    Ms = mat("straps", hexc("#3a3322"), 0.7)
    for sx in (-0.55, 0.55):
        box(f"Host_strap{sx}", (0.24, 0.06, 2.0), (sx, -0.52, 1.0), Ms, 0.02, parent=H.hip, coll=c)
    box("Host_pack", (1.6, 0.7, 1.5), (0, 0.82, 1.1), mat("pack", hexc("#8a6a3a"), 0.7), 0.15, parent=H.hip, coll=c)
    # microphone in the right hand
    mic = empty("Host_mic", (0, -0.15, -1.45), parent=H.shR, coll=c, rot=(90, 0, 0))
    cyl("Host_mic_h", 0.12, 0.9, (0, 0, 0.3), mat("mic", hexc("#202028"), 0.3, 0.6), 12, parent=mic, coll=c)
    sphere("Host_mic_b", 0.22, (0, 0, 0.82), mat("micb", hexc("#9a9aa8"), 0.4, 0.8), parent=mic, coll=c, seg=12)
    return story._live(H, t0, t1, expr)


CONTESTANTS = [
    dict(name="Bia", skin="#e6b896", shirt="#e84a8a", pants="#3a2a5a", hair="bob", hair_color="#2a1a14", face="girl"),
    dict(name="Leo", skin="#f1dfc6", shirt="#2ec4d8", pants="#2a3a5a", hair="spiky", hair_color="#6a3a1e", face="kid"),
]


def contestant(i, t0, t1, expr="neutral"):
    """i 0..9. 0 = Bia, 1 = Leo, the rest crowd kids. Each wears a number bib."""
    if i < 2:
        ch = chars.Char(**CONTESTANTS[i])
    else:
        ch = chars.kid(i + 3)
    box(ch.name + "_bib", (1.1, 0.05, 0.85), (0, -0.53, 1.1), mat("bib", hexc("#ffffff"), 0.6), 0.04, parent=ch.hip,
        coll=ch.coll)
    text(ch.name + "_num", str(i + 1), (0, -0.565, 1.08), 0.72, mat("ink", hexc("#18181f"), 0.6), extrude=0.01,
         coll=ch.coll, parent=ch.hip, font="/usr/share/fonts/opentype/inter/InterDisplay-Black.otf")
    return story._live(ch, t0, t1, expr)


def ring_spot(i, r=4.6):
    """Start position of contestant i inside the ring (two loose rings)."""
    if i < 7:
        a = math.radians(-90 + i * 360 / 7 + 12)
        rr = r
    else:
        a = math.radians(-60 + (i - 7) * 120)
        rr = 1.6
    return (math.cos(a) * rr, math.sin(a) * rr, 0.0)


def ring_cast(t0, t1, out=(), expr="determined", jitter=True, skip=()):
    """All ten in the ring facing the centre-front, gently shuffling. out = indices already eliminated
    (stand outside, slumped)."""
    cs = {}
    for i in range(10):
        if i in skip:
            continue
        c = contestant(i, t0, t1, expr)
        if i in out:
            a = math.radians(-150 + 40 * list(out).index(i))
            p = (math.cos(a) * 10.5, math.sin(a) * 10.5 - 2, 0)
            c.pose(t0, loc=p, rot=facing(p, (0, -20)))
            c.act(t0, "slump", settle=0.01, expr="cry")
        else:
            p = ring_spot(i)
            c.pose(t0, loc=p, rot=facing(p, (0, -6)))
            if jitter:
                c.pose(t0, armL=(40, 18), armR=(40, 18), hipz=-0.15, torso=(0, 8, 0))
                noise(c.root, "location", 0, 0.12, 6)
                noise(c.root, "location", 1, 0.12, 6)
        cs[i] = c
    return cs


# ================================================================== INTRO
@S(1, 0, 2, "HOOK: ten contestants lined up on the stage, crane down")
def s01(t0, t1):
    arena()
    for i in range(10):
        c = contestant(i, t0, t1, "smile" if i % 3 else "gasp")
        p = (-9 + i * 2.0, -1.0 + (i % 2) * 0.6, 0)
        c.pose(t0, loc=p, rot=0)
        c.act(t0 + 0.05 + 0.03 * i, "cheer" if i % 2 else "wave", strength=0.9)
    cam = Cam()
    cam.key(t0, (0, -26, 15), (0, 0, 3.0), lens=22)
    cam.key(t1, (0, -19, 7), (0, 0, 3.4), lens=24, ease="EASE_OUT")
    cam.handheld(0.8)
    sfx(t0, "whoosh")
    sfx(t0 + 0.1, "crowd", 0.6)


@S(2, 2, 4, "'4 DESAFIOS' screen lights up")
def s02(t0, t1):
    arena()
    b = board4()
    cam = Cam()
    cam.whip(t0, t0 + 0.2, (2, -20, 6), (4, 0, 4), (-9.8, -10, 6.2), b, lens=24)
    cam.key(t1, (-10.2, -7.5, 5.8), b, lens=24)
    sfx(t0 + 0.2, "ding")


@S(3, 4, 10, "Worried faces: only one leaves with the money (slow orbit)")
def s03(t0, t1):
    arena()
    cs = {}
    for i in range(4):
        c = contestant(i, t0, t1, "worried")
        p = (-3 + i * 2.0, -1.0, 0)
        c.pose(t0, loc=p, rot=(-1) ** i * 8)
        cs[i] = c
    cs[2].face(t0 + 0.6, "gasp")
    look_at(cs[1], t0 + 0.8, (-3, -1, 4.6))
    cs[0].face(t0 + 1.0, "side_r")
    cam = Cam()
    cam.orbit(t0, t1, (0, -1, 4.6), 9.0, -30, 15, pitch=4, lens=30)
    cam.handheld(0.6)


@S(4, 10, 13, "The briefcase pops open: a million!")
def s04(t0, t1):
    arena()
    to = t0 + 0.12
    tgt = prize(to)
    cam = Cam()
    cam.push(t0, t1, tgt, 7.0, 5.0, yaw=-20, pitch=22, lens=30)
    cam.crash(to + 0.05, 30, 40, 0.1)
    confetti("cf", (tgt[0], tgt[1], tgt[2] + 4), (3, 3, 3), to + 0.1, n=50)
    sfx(to, "cashier")
    sfx(to + 0.1, "sparkle")


@S(5, 13, 17, "The host: 'I'm the host' - arms wide, push in")
def s05(t0, t1):
    arena()
    H = host(t0, t1, "grin")
    H.pose(t0, loc=HOST_P, rot=-25)
    H.act(t0 + 0.05, "cheer", expr="joy")
    H.act(t0 + 0.9, "point", expr="grin", armR=(60, -8))
    lips(H, t0, t1)
    cam = Cam()
    cam.push(t0, t1, up(HOST_P, 4.4), 9.0, 6.0, yaw=-25, pitch=6, lens=28, yaw1=-15)
    cam.handheld(0.6)
    sfx(t0, "rise", 0.6)


@S(6, 17, 23, "Host points at the prize, camera swings to the case")
def s06(t0, t1):
    arena()
    tgt = prize()
    H = host(t0, t1, "grin")
    p = (CASE_P[0] - 4.2, CASE_P[1] - 1.2, 0)
    H.pose(t0, loc=p, rot=-60)
    H.act(t0 + 0.2, "point", expr="happy", armR=(92, 10))
    lips(H, t0, t1)
    cam = Cam()
    cam.key(t0, (p[0] - 4, p[1] - 14, 6), up(p, 3.6), lens=24)
    cam.key(t1, (CASE_P[0] - 3, CASE_P[1] - 12, 6.5), (CASE_P[0] - 1.5, CASE_P[1], 3.4), lens=24, ease="EASE_IN_OUT")
    cam.handheld(0.6)
    sfx(t0 + 0.2, "sparkle", 0.6)


# ================================================================== CHALLENGE 1
@S(7, 23, 30, "DESAFIO 1: everyone runs into the red circle, high crane")
def s07(t0, t1):
    arena()
    card("d1_sign", 14, 5.25, (0, 16.4, 4.2), img_mat("dz_d1", os.path.join(TEX, "dz_d1.png"), 0.4, emit=0.4), "-Y")
    for i in range(10):
        c = contestant(i, t0, t1, "determined")
        p1 = ring_spot(i)
        a = math.atan2(p1[1], p1[0])
        p0 = (math.cos(a) * 15, math.sin(a) * 15 - 3, 0)
        tr = t0 + 0.4 + 0.12 * i
        c.pose(t0, loc=p0)
        acting.run(c, tr, tr + 1.6, p0, p1)
        c.pose(tr + 1.7, rot=facing(p1, (0, -6)))
    cam = Cam()
    cam.key(t0, (0, -14, 30), (0, 4, 0), lens=22)
    cam.key(t1, (0, -20, 16), (0, 2, 2), lens=24, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0, "whoosh")
    sfx(t0 + 0.5, "footsteps", 0.7)


@S(8, 30, 34, "Close on a foot touching the red line - host waves 'out'")
def s08(t0, t1):
    arena()
    c = contestant(5, t0, t1, "worried")
    p = (0.8, -R_RING + 1.6, 0)
    c.pose(t0, loc=p, rot=0)
    c.pose(t0 + 0.5, legL=(25, 0))
    c.pose(t0 + 0.9, legL=(40, 0), loc=(0.8, -R_RING - 0.2, 0))
    c.face(t0 + 0.9, "shock")
    H = host(t0, t1, "angry")
    H.pose(t0, loc=HOST_P, rot=0)
    H.act(t0 + 1.0, "point", expr="shout", armR=(92, 20))
    cam = Cam()
    cam.push(t0, t1, (0.6, -R_RING - 1.5, 2.6), 13.0, 10.0, yaw=-55, pitch=10, lens=24, yaw1=-40)
    cam.handheld(0.8)
    sfx(t0 + 1.0, "buzzer", 0.7)


@S(9, 34, 35, "JÁ! host blows the start, everyone crouches")
def s09(t0, t1):
    arena()
    cs = ring_cast(t0, t1, jitter=False)
    for c in cs.values():
        c.act(t0 + 0.05, "brace", expr="determined")
    H = host(t0, t1, "shout")
    H.pose(t0, loc=HOST_P, rot=0)
    H.act(t0, "cheer", expr="shout")
    cam = Cam()
    cam.push(t0, t1, (0, -2, 2.5), 20.0, 17.0, yaw=0, pitch=24, lens=22)
    cam.crash(t0 + 0.05, 22, 28, 0.08)
    cam.handheld(1.2)
    sfx(t0, "alarm", 0.6)


@S(10, 35, 36, "EMPURRA! shoving close-up, handheld")
def s10(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    for i, c in cs.items():
        c.act(t0 + 0.05 * (i % 3), "push", expr="angry" if i % 2 else "furious")
    cam = Cam()
    cam.push(t0, t1, (0, -3.5, 3.6), 8.0, 6.5, yaw=-20, pitch=8, lens=26)
    cam.handheld(2.2)
    sfx(t0, "stomp")


@S(11, 36, 37, "EMPURRA! reverse angle, bodies colliding")
def s11(t0, t1):
    arena()
    cs = ring_cast(t0, t1)
    for i, c in cs.items():
        c.act(t0 + 0.04 * (i % 4), "push" if i % 2 else "brace", expr="furious" if i % 2 else "shout")
    cam = Cam()
    cam.push(t0, t1, (0, 0, 2.6), 15.0, 13.0, yaw=150, pitch=18, lens=24, yaw1=165)
    cam.handheld(2.2)
    sfx(t0, "thud", 0.8)


def fall_out(c, t, p_from, dist=3.6, spin=0.0):
    """Shoved out of the ring: slide outward and fall flat on the back."""
    p0 = Vector(p_from)
    d = Vector((p0.x, p0.y, 0)).normalized()
    p1 = p0 + d * dist
    c.pose(t, loc=tuple(p0), rot=facing(tuple(p0), (0, 0)))
    c.pose(t + 0.35, loc=tuple(p1), interp="BEZIER")
    c.root.rotation_euler[0] = 0
    c.root.keyframe_insert("rotation_euler", index=0, frame=F(t))
    c.root.rotation_euler[0] = math.radians(-82)
    c.root.keyframe_insert("rotation_euler", index=0, frame=F(t + 0.35))
    c.act(t, "recoil", expr="scream")
    c.pose(t + 0.3, armL=(150, 40), armR=(150, 40), legL=(30, 0), legR=(10, 0))
    return tuple(p1)


@S(12, 37, 38, "CAIU! #7 flies out of the circle and lands flat")
def s12(t0, t1):
    arena()
    cs = ring_cast(t0, t1, skip=(6,))
    c = contestant(6, t0, t1, "scream")
    tf = t0 + 0.05
    p1 = fall_out(c, tf, ring_spot(6, 6.2))
    for i, o in cs.items():
        look_at(o, tf + 0.2, up(p1, 2))
        o.face(tf + 0.2, "gasp")
    cam = Cam()
    cam.push(t0, t1, up(p1, 1.0), 10.0, 8.0, yaw=facing(p1, (0, 0)) - 70, pitch=14, lens=26)
    cam.handheld(1.5)
    sfx(tf + 0.35, "thud")
    sfx(tf, "whoosh", 0.7)


@S(13, 38, 39, "FORA! host shouts and points, buzzer")
def s13(t0, t1):
    arena()
    ring_cast(t0, t1, out=(6,))
    H = host(t0, t1, "shout")
    H.pose(t0, loc=HOST_P, rot=-30)
    H.act(t0 + 0.03, "point", expr="shout", armR=(95, 25))
    lips(H, t0, t1)
    cam = Cam()
    cam.push(t0, t1, up(HOST_P, 4.4), 6.5, 5.0, yaw=-35, pitch=4, lens=26)
    cam.crash(t0 + 0.05, 26, 34, 0.08)
    cam.handheld(1.2)
    sfx(t0 + 0.03, "buzzer")


@S(14, 39, 41, "MAIS UM! two more shoved out at once, whip pan")
def s14(t0, t1):
    arena()
    cs = ring_cast(t0, t1, out=(6,), skip=(3, 8))
    tf = t0 + 0.12
    a = contestant(3, t0, t1, "scream")
    b = contestant(8, t0, t1, "scream")
    pa = fall_out(a, tf, ring_spot(3, 6.3))
    pb = fall_out(b, tf + 0.25, ring_spot(8, 6.3) if False else (-1.2, 6.0, 0), dist=3.8)
    for o in cs.values():
        o.face(tf + 0.2, "shock" if o.name != "Bia" else "smug")
    cam = Cam()
    cam.whip(t0, t0 + 0.18, (0, -18, 9), (0, 0, 2), (12, -10, 8), up(pa, 1))
    cam.key(t1, (14, -6, 7), (1, 4, 1.5), lens=22)
    cam.handheld(1.2)
    sfx(tf + 0.35, "thud")
    sfx(tf + 0.6, "thud", 0.8)


@S(15, 41, None, "SOBRARAM SETE! high wide: seven in the ring, three outside slumped, host cheers")
def s15(t0, t1):
    arena()
    cs = ring_cast(t0, t1, out=(6, 3, 8), jitter=False)
    for i, c in cs.items():
        if i not in (6, 3, 8):
            c.act(t0 + 0.1 + 0.04 * i, "cheer" if i % 2 else "fists", expr="joy" if i % 2 else "grin")
    H = host(t0, t1, "joy")
    H.pose(t0, loc=HOST_P, rot=0)
    H.act(t0 + 0.05, "cheer", expr="joy")
    lips(H, t0, V.words[-1]["end"])
    cam = Cam()
    cam.key(t0, (0, -24, 12), (0, -1, 2), lens=24)
    cam.key(t1, (6, -30, 22), (0, 0, 1), lens=24, ease="EASE_OUT")
    cam.handheld(0.6)
    confetti("cf", (0, 0, 14), (12, 12, 6), t0 + 0.15, n=90)
    sfx(t0 + 0.1, "cheer")
    sfx(t0 + 0.1, "confetti")
