"""tres: "Nessa cidade, a cada três segundos acontece alguma coisa." (9:16, ~59 s, PT-BR, ElevenLabs voices)
The narrator is the user's own character. Piano, pool street, forced dance, the neighbour who never finishes
"bom dia" (cow), 3-second barber, bus, wedding + meteor, then the silence... and a giant rubber duck."""
from shotkit import *
from rbx import story, skins
from rbx.story import *
from rbx import sets
import math, random
from mathutils import Vector

V = Video(__file__)
story.bind(V)
TEX = W.TEX
NAR = (-3.0, -38.0, 0.0)
FENCE_Y = -23.8
VIZ_P = (13.0, -22.3, 0.0)
ROW_Y = -15.0
DUCK_P = (0.0, -24.0, 0.0)


# ------------------------------------------------------------------ helpers
def golden(**kw):
    return W.golden_hour(**dict(V.cfg.get("sun", {}), **kw))


def vis(ob, t, on):
    for o in [ob] + list(ob.children_recursive):
        sets.set_obj_visible(o, t, on)


def appear(ob, t):
    vis(ob, max(0.0, t - 1.0 / 24), False)
    vis(ob, t, True)


def city(cars=True):
    W.sky(1.0)
    W.town(school=False)
    W.sun(4.2, rot=(44, 0, -32))
    for ob in list(D.objects):                 # tall blocks behind the camera would shade the street
        if ob.name.startswith(("tw_b", "tw_r")) and ob.location.y < -62 and abs(ob.location.x) < 90:
            D.objects.remove(ob)
    cols = ["#ff5a5f", "#ffc93c", "#3ec1d3", "#9b6ad6", "#ff8c42", "#6bd66b", "#f78fb3"]
    for i, x in enumerate((-39, -26, -13, 0)):
        h = (7.5, 9, 6.8, 8.2)[i]
        box(f"row{i}", (11, 8, h), (x, ROW_Y, h / 2), mat(f"rowc{i}", hexc(cols[i]), 0.6), 0.12)
        box(f"rowr{i}", (12, 9, 1.2), (x, ROW_Y, h + 0.6), mat("roof" + str(i % 3), hexc(("#a33b2f", "#4a5568", "#7a4a2a")[i % 3]), 0.7), 0.2)
        box(f"rowd{i}", (1.8, 0.2, 3.0), (x, ROW_Y - 4.05, 1.5), mat("hf_door", hexc("#6a3d22"), 0.5), 0.05)
        for dx in (-3.2, 3.2):
            box(f"roww{i}{dx}", (2.0, 0.2, 1.7), (x + dx, ROW_Y - 4.05, h - 3.0), mat("hf_win", hexc("#bfe6ff"), 0.05, emit=hexc("#9fd0ff"), estr=0.3), 0.05)
    for i, x in enumerate((27, 40)):
        h = (8.6, 7.2)[i]
        box(f"rowb{i}", (11, 8, h), (x, ROW_Y, h / 2), mat(f"rowbc{i}", hexc(cols[4 + i]), 0.6), 0.12)
        box(f"rowbr{i}", (12, 9, 1.2), (x, ROW_Y, h + 0.6), mat("roof1", hexc("#4a5568"), 0.7), 0.2)
    house_front(VIZ_P[0], ROW_Y)
    rnd = random.Random(11)
    for i in range(12):
        x = -54 + i * 10 + rnd.uniform(-2, 2); h = rnd.uniform(16, 34)
        box(f"sky{i}", (8.5, 8.5, h), (x, 8 + rnd.uniform(0, 10), h / 2), mat(f"skyc{i % 7}", hexc(cols[(i * 3) % 7]), 0.55), 0.1)
    if cars:
        for k, (x, col) in enumerate(((-26, "#3f7fd9"), (24, "#e8574a"), (33, "#63c06a"))):
            W.car(f"pk{k}", (x, -26.5, 0), col)
    Mp = mat("lamp_pole", hexc("#2a2d36"), 0.5, 0.6)
    Ml = mat("lamp_bulb", hexc("#fff2c0"), 0.3, emit=hexc("#ffe9a8"), estr=3.0)
    for k, x in enumerate((-18, 0, 18) if cars else ()):
        cyl(f"lp{k}", 0.16, 7, (x + 7, -34.2, 3.5), Mp, 10)
        sphere(f"lpb{k}", 0.45, (x + 7, -34.2, 7.2), Ml, seg=12)
    sign = card("city_sign", 7.0, 3.5, (-20, -24.6, 5.2), img_mat("tr_sign", os.path.join(TEX, "tr_sign.png"), 0.5), "-Y")
    cyl("city_sign_p1", 0.15, 4, (-22.8, -24.5, 2), Mp, 8)
    cyl("city_sign_p2", 0.15, 4, (-17.2, -24.5, 2), Mp, 8)
    return sign


def narrator(t0, t1, expr="grin"):
    ch = skins.host()
    for n in ("Host_mic_h", "Host_mic_b", "Host_mic"):
        ob = D.objects.get(n)
        if ob:
            D.objects.remove(ob)
    return story._live(ch, t0, t1, expr)


def neighbour(t0, t1, expr="happy"):
    ch = chars.Char("Viz", skin="#e9b98f", shirt="#f2c14e", shirt_kind="checker", shirt_c2="#e8574a",
                    pants="#5a3a2a", hair="bald", face="mustache", sleeves="short", extras=("glasses",))
    return story._live(ch, t0, t1, expr)


def townie_at(i, t0, t1, p, rot=0, expr="neutral", **kw):
    k = townie(i, t0, t1, expr, **kw)
    k.pose(t0, loc=p, rot=rot)
    return k


def dance(ch, t0, t1, rate=4.0, ph=0):
    t, k = t0, ph
    while t < t1:
        s = 1 if k % 2 == 0 else -1
        ch.pose(t, armL=(150 if s > 0 else 40, 35), armR=(40 if s > 0 else 150, 35), torso=(12 * s, 0, 8 * s),
                head=(-10 * s, -6, 6 * s), legL=(18 if s > 0 else -4, 4), legR=(-4 if s > 0 else 18, 4),
                hipz=-0.12 if k % 2 else 0.0)
        t += 1.0 / rate
        k += 1


def shadow_disc(name, loc, t0, t1, r0, r1, alpha=0.55):
    d = cyl(name, 1.0, 0.04, loc, mat(name + "_m", (0.02, 0.02, 0.04), 0.9, alpha=alpha), 48)
    d.scale = (r0, r0, 1); d.keyframe_insert("scale", frame=F(t0))
    d.scale = (r1, r1, 1); d.keyframe_insert("scale", frame=F(t1))
    return d


def drop(ob, t0, t1, z0, z1=0.0):
    ob.location.z = z0; ob.keyframe_insert("location", index=2, frame=F(t0))
    ob.location.z = z1; ob.keyframe_insert("location", index=2, frame=F(t1))
    set_interp(ob, "location", F(t0), "BEZIER", "EASE_IN")


def impact(cam_ob, t, amp=0.35, n=6):
    """Shake on delta_location keys (works over any camera move)."""
    for i in range(n + 1):
        a = amp * (1 - i / n) * (1 if i % 2 else -1)
        cam_ob.delta_location = (a * 0.6, 0, a)
        cam_ob.keyframe_insert("delta_location", frame=F(t) + i)


# ------------------------------------------------------------------ props
def piano(loc):
    r = empty("piano", loc)
    Mb = mat("piano_black", hexc("#121216"), 0.15, coat=1.0)
    Mw = mat("piano_keys", hexc("#f6f4ee"), 0.3)
    box("piano_body", (3.4, 1.6, 2.2), (0, 0, 2.3), Mb, 0.1, parent=r)
    box("piano_lid", (3.5, 1.7, 0.16), (0, 0, 3.45), Mb, 0.05, parent=r)
    box("piano_shelf", (3.4, 0.7, 0.3), (0, -1.1, 1.7), Mb, 0.05, parent=r)
    box("piano_keys", (3.1, 0.55, 0.1), (0, -1.12, 1.88), Mw, 0.02, parent=r)
    for i in range(10):
        box(f"piano_bk{i}", (0.12, 0.32, 0.1), (-1.35 + i * 0.3, -1.0, 1.96), Mb, 0.0, parent=r)
    for x in (-1.5, 1.5):
        box(f"piano_leg{x}", (0.28, 0.28, 1.2), (x, -1.2, 0.6), Mb, 0.05, parent=r)
    return r


def cow(loc, rot=0):
    r = empty("cow", loc, rot=(0, 0, rot))
    Mw = mat("cow_w", hexc("#f7f5f0"), 0.7); Mk = mat("cow_k", hexc("#1d1d22"), 0.7)
    Mp = mat("cow_pink", hexc("#f4a6b4"), 0.5)
    box("cow_body", (4.2, 2.2, 2.0), (0, 0, 2.4), Mw, 0.25, parent=r)
    for i, (x, y, z) in enumerate(((-1.0, -1.12, 2.6), (0.9, -1.12, 2.1), (1.4, 1.12, 2.7), (-0.5, 1.12, 2.0), (0.2, 0, 3.42))):
        sphere(f"cow_spot{i}", 0.55, (x, y, z), Mk, (1.1, 0.25 if abs(y) > 0.5 else 1.0, 0.8 if abs(y) > 0.5 else 0.2), parent=r, seg=12)
    box("cow_head", (1.4, 1.5, 1.5), (-2.6, 0, 3.0), Mw, 0.2, parent=r)
    box("cow_snout", (0.5, 1.2, 0.8), (-3.35, 0, 2.7), Mp, 0.15, parent=r)
    for s in (-1, 1):
        sphere(f"cow_eye{s}", 0.17, (-3.25, s * 0.45, 3.35), Mk, seg=10, parent=r)
        cyl(f"cow_horn{s}", 0.1, 0.6, (-2.6, s * 0.6, 3.9), mat("horn", hexc("#e8dcb0"), 0.5), 8, parent=r)
        box(f"cow_ear{s}", (0.3, 0.6, 0.2), (-2.4, s * 0.95, 3.4), Mk, 0.05, parent=r)
    for i, (x, y) in enumerate(((-1.5, -0.7), (-1.5, 0.7), (1.5, -0.7), (1.5, 0.7))):
        box(f"cow_leg{i}", (0.5, 0.5, 1.5), (x, y, 0.75), Mw, 0.08, parent=r)
        box(f"cow_hoof{i}", (0.52, 0.52, 0.25), (x, y, 0.12), Mk, 0.04, parent=r)
    box("cow_udder", (0.9, 0.8, 0.4), (0.9, 0, 1.3), Mp, 0.15, parent=r)
    return r


def duck(loc, s=1.0):
    r = empty("duck", loc)
    r.scale = (s, s, s)
    My = mat("duck_y", hexc("#ffd31a"), 0.25, coat=0.6)
    Mo = mat("duck_o", hexc("#ff7a1a"), 0.3, coat=0.5)
    Mk = mat("duck_k", hexc("#101014"), 0.1, coat=1.0)
    sphere("duck_body", 10.0, (0, 0, 7.0), My, (1.0, 1.3, 0.72), parent=r, seg=40)
    sphere("duck_tail", 4.0, (0, 11.5, 10.5), My, (1.0, 1.0, 1.0), parent=r, seg=24)
    sphere("duck_head", 6.6, (0, -8.5, 17.0), My, parent=r, seg=40)
    sphere("duck_beak", 3.6, (0, -14.6, 15.8), Mo, (1.15, 0.95, 0.42), parent=r, seg=28)
    for x in (-1, 1):
        sphere(f"duck_eye{x}", 1.2, (x * 2.7, -14.3, 19.4), Mk, parent=r, seg=20)
        sphere(f"duck_hl{x}", 0.38, (x * 2.7 - 0.3, -15.4, 19.9), mat("duck_hl", (1, 1, 1), 0.2, emit=(1, 1, 1), estr=1.5), parent=r, seg=10)
        sphere(f"duck_wing{x}", 5.0, (x * 8.8, 1.0, 8.5), My, (0.35, 1.0, 0.6), parent=r, seg=24)
    return r


def house_front(x, y, col="#9b8fd6"):
    box("hf_body", (11, 8, 7), (x, y, 3.5), mat("hf_wall", hexc(col), 0.7), 0.1)
    box("hf_roof", (12, 9, 1.4), (x, y, 7.7), mat("hf_roof", hexc("#a33b2f"), 0.6), 0.2)
    box("hf_door", (1.8, 0.2, 3.2), (x, y - 4.05, 1.6), mat("hf_door", hexc("#6a3d22"), 0.5), 0.05)
    Mwin = mat("hf_win", hexc("#bfe6ff"), 0.05, emit=hexc("#9fd0ff"), estr=0.3)
    for dx in (-3.4, 3.4):
        box(f"hf_win{dx}", (2.2, 0.2, 1.8), (x + dx, y - 4.05, 4.0), Mwin, 0.05)
    Mf = mat("fence", hexc("#ffffff"), 0.5)
    for i in range(15):
        box(f"fence{i}", (0.3, 0.2, 1.6), (x - 7 + i, FENCE_Y, 0.8), Mf, 0.04)
    box("fence_rail", (15, 0.15, 0.25), (x, FENCE_Y - 0.05, 1.1), Mf, 0.02)


def bus(loc):
    r = empty("bus", loc)
    My = mat("bus_y", hexc("#ffb81c"), 0.35, coat=0.5)
    Mg = mat("bus_glass", hexc("#203048"), 0.05, coat=1.0)
    Mk = mat("bus_tyre", hexc("#18181c"), 0.8)
    box("bus_body", (15, 4.2, 4.6), (0, 0, 2.9), My, 0.4, parent=r)
    box("bus_stripe", (15.05, 4.25, 0.5), (0, 0, 1.6), mat("bus_s", hexc("#2a7fd9"), 0.4), 0.1, parent=r)
    for i in range(6):
        box(f"bus_win{i}", (1.9, 0.1, 1.5), (-5.6 + i * 2.2, -2.12, 3.8), Mg, 0.05, parent=r)
    box("bus_front", (0.1, 3.6, 2.0), (7.52, 0, 3.6), Mg, 0.05, parent=r)
    for x in (-4.8, 4.8):
        for y in (-2.0, 2.0):
            cyl(f"bus_wh{x}{y}", 0.95, 0.6, (x, y, 0.95), Mk, 24, rot=(90, 0, 0), parent=r)
    return r


def timer(loc, t_keys, h=4.0):
    """Digital street timer on a pole; t_keys = [(t, "03"), ...] swaps the face."""
    x, y, z = loc
    cyl("tm_pole", 0.2, h, (x, y + 0.3, h / 2), mat("lamp_pole", hexc("#2a2d36"), 0.5, 0.6), 10)
    box("tm_box", (5.0, 0.6, 2.7), (x, y + 0.45, h + 1.2), mat("tm_case", hexc("#30323c"), 0.4, 0.4), 0.1)
    faces = {}
    for n in ("00", "03", "06", "10"):
        faces[n] = card(f"tm_{n}", 4.6, 2.3, (x, y + 0.1, h + 1.2),
                        img_mat(f"tr_t{n}", os.path.join(TEX, f"tr_t{n}.png"), 0.4, emit=1.6), "-Y")
    t_prev = None
    for k, (t, n) in enumerate(t_keys):
        for m, ob in faces.items():
            vis(ob, t, m == n)
    return faces


# ================================================================== 1. HOOK
@S(1, 0, 6, "HOOK: aerial over the town of TIC-TAC, crane down to the narrator waving")
def s01(t0, t1):
    city()
    N = narrator(t0, t1, "grin")
    N.pose(t0, loc=NAR, rot=-20)
    N.act(t0 + 0.6, "wave")
    N.pose(t0 + 1.0, armR=(150, 25)); N.pose(t0 + 1.3, armR=(170, 30)); N.pose(t0 + 1.6, armR=(150, 25))
    car = D.objects.get("pk1")
    for dt, z in ((0.0, 0), (1.5, 0), (1.75, 2.5), (2.05, 0)):
        car.location.z = z; car.keyframe_insert("location", index=2, frame=F(w(4) + dt - 1.5))
    cam = Cam()
    cam.key(t0, (40, -110, 62), up(NAR, 3), lens=26)
    cam.key(t1, (6, -54, 5.5), up(NAR, 3.6), lens=26, ease="EASE_OUT")
    cam.handheld(0.5)
    sfx(t0, "whoosh", 0.8)
    for k in range(3):
        sfx(t0 + 0.2 + k * 0.55, "click", 0.7)
    sfx(w(4) + 0.25, "boing", 0.7)


@S(2, 6, 9, "narrator to camera, a poof pops behind him on 'alguma coisa'")
def s02(t0, t1):
    city()
    N = narrator(t0, t1, "grin")
    N.pose(t0, loc=NAR, rot=-15)
    lips(N, t0, t1)
    N.act(t0 + 0.1, "shrug")
    N.act(w(8), "point")
    W2.poof("pf", (NAR[0] + 6, NAR[1] + 9, 1.5), w(8) + 0.1, s=1.6)
    cam = Cam()
    cam.push(t0, t1, up(NAR, 3.6), 11.5, 9.0, yaw=-22, pitch=4, lens=30, yaw1=-12)
    cam.handheld(0.6)
    sfx(w(8) + 0.1, "pop", 0.8)


# ================================================================== 2. EXAMPLES
@S(3, 9, 14, "a piano falls from the sky right in front of a walker")
def s03(t0, t1):
    city()
    P = (2.0, -34.0, 0.0)
    hit = w(11) + 0.3
    K = townie_at(3, t0, t1, (-6, -36.5, 0), rot=-90, expr="happy")
    K.walk(t0, hit - 0.05, (-6, -36.5, 0), (-1.5, -36.5, 0), rate=2.2)
    K.face(hit, "shock"); K.act(hit, "recoil"); K.pose(hit + 0.3, rot=-30)
    K.face(hit + 0.9, "terror")
    pn = piano(P)
    pn.rotation_euler = (0, 0, math.radians(25))
    drop(pn, w(10), hit, 45.0)
    shadow_disc("pshadow", (P[0], P[1], 0.06), w(10), hit, 0.3, 2.3)
    W2.poof("pdust", (P[0], P[1] - 1, 0.6), hit, s=1.8, n=8)
    W.crater("pcr", P, 2.6)
    cam = Cam()
    cam.push(t0, t1, (0.0, -35.0, 3.5), 15, 11.5, yaw=28, pitch=-4, lens=22, yaw1=18)
    impact(cam.ob, hit, 0.5)
    sfx(w(10), "whoosh", 0.9)
    sfx(hit, "boom", 1.0)
    sfx(hit + 0.02, "clink", 0.9)


@S(4, 14, 19, "the street turns into a swimming pool, people floating with rings")
def s04(t0, t1):
    city()
    rise = w(16)
    Mw = mat("water", hexc("#1fa8e8"), 0.04, alpha=0.72, coat=1.0)
    wt = box("water", (140, 70, 1.0), (0, -34, -1.0), Mw, 0)
    wt.keyframe_insert("location", frame=F(t0))
    wt.location.z = 1.6; wt.keyframe_insert("location", frame=F(rise + 0.5))
    set_interp(wt, "location", F(t0), "BEZIER", "EASE_OUT")
    ks = []
    for i, (p, r, e) in enumerate((((-4, -36, 0), 10, "joy"), ((3, -33, 0), -20, "gasp"), ((8, -38, 0), 30, "joy"))):
        k = townie_at(10 + i, t0, t1, p, rot=r, expr="neutral")
        k.face(rise, e)
        k.pose(rise + 0.3, loc=(p[0], p[1], 0.9), armL=(120, 40), armR=(120, 40))
        drift(k, 1.5)
        if i != 1:
            cyl(f"ring{i}", 1.15, 0.5, (0, 0, 2.0), mat(f"ring{i}", hexc(("#ff4f6d", "#ffd31a", "#43d17a")[i]), 0.3),
                24, parent=k.hip, coll=k.coll)
        ks.append(k)
    d = duck((5.5, -40.5, 1.35), 0.07)
    wt.select_set(False)
    cam = Cam()
    cam.push(t0, t1, (2.0, -36.0, 2.8), 16, 12, yaw=-14, pitch=10, lens=24, yaw1=-4)
    cam.handheld(0.8)
    sfx(w(15), "whoosh", 0.8)
    sfx(rise, "splat", 1.0)
    sfx(rise + 0.3, "kids_laugh", 0.5)


@S(5, 19, 26, "everyone dances without wanting to (confused faces), narrator included")
def s05(t0, t1):
    city()
    xs = (-8, -4, 0, 4, 8)
    ks = []
    for i, x in enumerate(xs):
        if i == 2:
            k = narrator(t0, t1, "worried")
        else:
            k = townie(20 + i, t0, t1, ("confused", "shock", "worried", "confused", "gasp")[i])
        k.pose(t0, loc=(x, -36 - abs(x) * 0.25, 0), rot=x * 2)
        dance(k, t0 + 0.15 * (i % 2), t1, rate=4.2, ph=i)
        ks.append(k)
    ks[1].face(w(23), "panic"); ks[3].face(w(24), "cry")
    cam = Cam()
    cam.orbit(t0, t1, (0, -37, 3.2), 15, -20, 18, pitch=6, lens=26)
    cam.handheld(0.6)
    sfx(t0 + 0.05, "glitch", 0.7)
    sfx(t0 + 0.3, "boing", 0.5)


@S(6, 26, 32, "narrator walks toward the neighbour's fence; the neighbour waves")
def s06(t0, t1):
    city(cars=False)
    Z = neighbour(t0, t1, "happy")
    Z.pose(t0, loc=VIZ_P, rot=20)
    Z.act(t0 + 1.2, "wave")
    N = narrator(t0, t1, "smile")
    N.walk(t0, t1 - 0.3, (-6, -26, 0), (7, -26.5, 0), rate=2.2)
    N.pose(t1 - 0.2, rot=200)
    lips(N, t0, t1)
    cam = Cam()
    cam.key(t0, (-3, -44, 4.2), (1, -26, 3.6), lens=28)
    cam.key(t1, (5, -43, 4.0), (10, -24.5, 3.8), lens=30, ease="EASE_IN_OUT")
    cam.handheld(0.6)
    sfx(t0, "footsteps", 0.5)


@S(7, 32, 34, "neighbour close-up: 'Bom d...' and a cow lands on him")
def s07(t0, t1):
    city(cars=False)
    Z = neighbour(t0, t1, "happy")
    Z.pose(t0, loc=VIZ_P, rot=-5)
    Z.act(t0, "wave")
    lips(Z, t0, w(33) + 0.3)
    hit = t1 - 0.12
    c = cow((VIZ_P[0], VIZ_P[1], 0.0), rot=20)
    drop(c, hit - 0.35, hit, 32.0, -0.6)
    W2.poof("cdust", (VIZ_P[0], VIZ_P[1] - 1.5, 0.8), hit, s=1.6)
    cam = Cam()
    cam.push(t0, t1, up(VIZ_P, 4.1), 9.0, 7.2, yaw=-8, pitch=2, lens=34)
    impact(cam.ob, hit, 0.4, 3)
    sfx(hit - 0.35, "whoosh", 0.8)
    sfx(hit, "boom", 1.0)


@S(8, 34, 44, "neighbour flattened under the cow, still waving; narrator sighs to camera")
def s08(t0, t1):
    city(cars=False)
    c = cow((VIZ_P[0] + 0.6, VIZ_P[1] - 0.2, -0.6), rot=20)
    noise(c, "rotation_euler", 1, 0.02, 10)
    Z = neighbour(t0, t1, "bored")
    Z.pose(t0, loc=(VIZ_P[0] - 2.3, VIZ_P[1] - 0.8, 0), rot=-40, armR=(160, 20), armL=(0, 4))
    Z.root.scale = (1.15, 1.15, 0.42)
    for k in range(int((t1 - t0) / 0.5)):
        Z.pose(t0 + 0.5 * k, armR=(160 if k % 2 else 140, 28 if k % 2 else 10))
    N = narrator(t0, t1, "bored")
    N.pose(t0, loc=(6.0, -28.0, 0), rot=-25)
    lips(N, t0, t1)
    N.act(w(41), "facepalm")
    N.face(w(41), "sleepy")
    cam = Cam()
    cam.push(t0, t1, (8.0, -26.0, 3.0), 15, 12.5, yaw=-18, pitch=6, lens=28, yaw1=-8)
    cam.handheld(0.5)
    sfx(t0 + 0.2, "snort", 0.7)
    sfx(w(41), "aww", 0.5)


# ================================================================== 3. 3-SECOND LIFE
@S(9, 44, 53, "everyone lives at 3-second speed: people dash across, a timer pole ticks")
def s09(t0, t1):
    city()
    for i in range(6):
        y = -31 - i * 1.6
        a, b = (-22, 22) if i % 2 else (22, -22)
        k = townie(40 + i, t0, t1, ("determined", "smug", "determined", "happy", "determined", "grin")[i])
        st = t0 + (i % 3) * 0.6
        k.pose(t0, loc=(a, y, 0), rot=90 if a < b else -90)
        k.run(st, st + 1.4, (a, y, 0), (b, y, 0), rate=5.0)
    N = narrator(t0, t1, "smug")
    N.pose(t0, loc=(-2, -41, 0), rot=-10)
    lips(N, t0, t1)
    N.act(w(50), "point")
    cam = Cam()
    cam.push(t0, t1, (0, -36, 3.5), 18, 13, yaw=-6, pitch=8, lens=24, yaw1=6)
    cam.handheld(0.5)
    for k in range(4):
        sfx(t0 + 0.3 + k * 0.6, "whoosh", 0.5)
    sfx(w(51), "ding", 0.7)


@S(10, 53, 62, "3-second barber: the barber spins round the chair and the giant afro is gone")
def s10(t0, t1):
    city(cars=False)
    C = (4.0, -44.0, 0.0)
    box("bb_floor", (9, 7, 0.15), (C[0], C[1] - 0.5, 0.07), mat("bb_tile", hexc("#f0f0f0"), 0.3), 0.02)
    card("bb_sign", 6.0, 2.25, (C[0], C[1] + 3.6, 6.2), img_mat("tr_barber", os.path.join(TEX, "tr_barber.png"), 0.5), "-Y")
    box("bb_wall", (8, 0.4, 5.2), (C[0], C[1] + 3.8, 2.6), mat("bb_wall", hexc("#7fd3f0"), 0.6), 0.05)
    box("bb_mirror", (3.2, 0.1, 2.4), (C[0], C[1] + 3.55, 3.4), mat("bb_mir", hexc("#d8eef8"), 0.02, metal=0.9), 0.05)
    for k in range(6):
        cyl(f"bb_pole{k}", 0.34, 0.5, (C[0] - 4.6, C[1] + 3.4, 1.4 + k * 0.5),
            mat("pole" + str(k % 2), hexc(("#e8303a", "#ffffff")[k % 2]), 0.3), 16)
    box("bb_seat", (2.2, 2.0, 0.5), (C[0], C[1], 1.55), mat("bb_red", hexc("#c8262e"), 0.3), 0.15)
    box("bb_back", (2.2, 0.4, 2.0), (C[0], C[1] + 0.95, 2.6), mat("bb_red", hexc("#c8262e"), 0.3), 0.15)
    cyl("bb_base", 0.3, 1.3, (C[0], C[1], 0.65), mat("chrome", hexc("#d0d4dc"), 0.15, 0.9), 16)
    Cu = chars.Char("Cliente", skin="#8d5a3c", shirt="#43d17a", pants="#2a3a6a", hair="none", face="kid")
    story._live(Cu, t0, t1, "happy")
    Cu.pose(t0, loc=(C[0], C[1] - 0.2, 0.0), rot=0, hipz=-0.25, legL=(80, 4), legR=(80, 4), armL=(30, 10), armR=(30, 10))
    afro = sphere("afro", 1.55, (0, 0.15, 0.55), mat("afro", hexc("#2a1a12"), 0.95), (1.05, 1.0, 0.95), parent=Cu.head, coll=Cu.coll, seg=20)
    cut = w(59) - 0.05
    vis(afro, t0, True); vis(afro, cut, False)
    Cu.face(cut + 0.1, "shock"); Cu.face(cut + 0.9, "grin")
    B = chars.Char("Barbeiro", skin="#f1d0b0", shirt="#ffffff", pants="#30323c", hair="slick", hair_color="#1d1d22",
                   face="mustache", sleeves="long")
    story._live(B, t0, t1, "determined")
    t_spin0, t_spin1 = w(55), cut
    n = 14
    for i in range(n + 1):
        a = math.radians(-12 + i * 360 * 2.0 / n)
        p = (C[0] + 2.4 * math.cos(a), C[1] + 2.4 * math.sin(a), 0)
        B.pose(t_spin0 + (t_spin1 - t_spin0) * i / n, loc=p, rot=math.degrees(a) + 90 + 180, armR=(90, 10), armL=(60, -20),
               interp="LINEAR")
    B.pose(t0, loc=(C[0] + 2.6, C[1] - 0.6, 0), rot=60)
    B.pose(t_spin0 - 0.05, loc=(C[0] + 2.6, C[1] - 0.6, 0), rot=60)
    B.pose(cut + 0.3, loc=(C[0] + 2.6, C[1] - 1.8, 0), rot=-30)
    B.act(cut + 0.35, "cheer")
    B.face(cut + 0.35, "grin")
    W2.poof("hairpuff", up(C, 4.8), cut, s=0.9)
    cam = Cam()
    cam.push(t0, t1, (C[0], C[1], 3.4), 17, 14, yaw=-14, pitch=12, lens=26, yaw1=2)
    cam.handheld(0.5)
    for k in range(5):
        sfx(t_spin0 + k * (t_spin1 - t_spin0) / 5, "whoosh", 0.6)
    sfx(cut, "poof", 0.9)
    sfx(cut + 0.35, "ding", 0.8)


@S(11, 62, 68, "the bus stops for 3 seconds; a guy on his phone misses it")
def s11(t0, t1):
    city(cars=False)
    stop_t, go_t = w(63) + 0.2, w(67) + 0.25
    b = bus((-70, -28.5, 0))
    b.keyframe_insert("location", frame=F(t0))
    b.location.x = 0; b.keyframe_insert("location", frame=F(stop_t))
    set_interp(b, "location", F(t0), "BEZIER", "EASE_OUT")
    b.keyframe_insert("location", frame=F(go_t))
    b.location.x = 80; b.keyframe_insert("location", frame=F(go_t + 0.8))
    set_interp(b, "location", F(go_t), "BEZIER", "EASE_IN")
    cyl("bs_pole", 0.12, 4.5, (6, -32.5, 2.25), mat("lamp_pole", hexc("#2a2d36"), 0.5, 0.6), 8)
    card("bs_sign", 1.6, 1.6, (6, -32.6, 4.6), img_mat("tr_bus", os.path.join(TEX, "tr_bus.png"), 0.5), "-Y")
    K = townie_at(50, t0, t1, (4.5, -35.5, 0), rot=-10, expr="neutral")
    K.act(t0, "phone")
    K.face(t0, "smug")
    K.face(go_t + 0.05, "shock"); K.act(go_t + 0.05, "reach")
    K.run(go_t + 0.25, t1, (4.5, -35.5, 0), (12, -33, 0), rate=4.5)
    K.face(go_t + 0.3, "panic")
    W2.poof("bdust", (8, -29, 0.6), go_t + 0.3, s=1.3)
    cam = Cam()
    cam.push(t0, t1, (2, -31, 3.2), 22, 19, yaw=-8, pitch=6, lens=22, yaw1=4)
    cam.handheld(0.5)
    sfx(stop_t - 0.4, "hiss", 0.7)
    sfx(go_t, "jet", 0.6)
    sfx(go_t + 0.1, "whoosh", 0.9)


@S(12, 68, 70, "'Piscou, perdeu': the guy alone in the dust")
def s12(t0, t1):
    city(cars=False)
    cyl("bs_pole", 0.12, 4.5, (6, -32.5, 2.25), mat("lamp_pole", hexc("#2a2d36"), 0.5, 0.6), 8)
    card("bs_sign", 1.6, 1.6, (6, -32.6, 4.6), img_mat("tr_bus", os.path.join(TEX, "tr_bus.png"), 0.5), "-Y")
    K = townie_at(50, t0, t1, (9, -33.5, 0), rot=-15, expr="cry")
    K.act(t0, "slump")
    W2.poof("bdust2", (11, -30, 0.5), t0, s=1.1)
    cam = Cam()
    cam.push(t0, t1, up((9, -33.5, 0), 3.6), 11, 9.5, yaw=-15, pitch=4, lens=28)
    cam.handheld(0.4)
    sfx(t0, "wind", 0.6)


@S(13, 70, 76, "the wedding: arch, bride and groom, guests, priest")
def s13(t0, t1):
    city(cars=False)
    A = (0.0, -46.0, 0.0)
    Mwh = mat("arch_w", hexc("#ffffff"), 0.4)
    for x in (-3.2, 3.2):
        box(f"arch{x}", (0.5, 0.5, 6.5), (A[0] + x, A[1] + 1.5, 3.25), Mwh, 0.08)
    box("arch_top", (7.0, 0.6, 0.6), (A[0], A[1] + 1.5, 6.6), Mwh, 0.08)
    rnd = random.Random(3)
    for i in range(26):
        x = rnd.uniform(-3.4, 3.4); z = 6.6 + rnd.uniform(-0.5, 0.6) if abs(x) < 3.0 else rnd.uniform(1, 6.8)
        sphere(f"fl{i}", 0.38, (A[0] + x, A[1] + 1.2, z), mat("fl" + str(i % 3), hexc(("#ff7fb0", "#ffffff", "#ffb3d1")[i % 3]), 0.5), seg=10)
    box("carpet", (2.4, 14, 0.05), (A[0], A[1] - 6, 0.03), mat("carpet", hexc("#d8262e"), 0.8), 0)
    wedding_cast(t0, t1, A)
    cam = Cam()
    cam.push(t0, t1, (A[0], A[1], 3.8), 20, 13, yaw=0, pitch=7, lens=26)
    cam.handheld(0.4)
    sfx(t0, "sparkle", 0.7)
    sfx(t0 + 0.2, "ding", 0.6)


def wedding_cast(t0, t1, A, faces=("happy", "joy", "neutral"), guests=True):
    G = chars.Char("Noivo", skin="#c98d68", shirt="#1d1d22", pants="#1d1d22", hair="slick", hair_color="#1d1d22",
                   face="hero", sleeves="long", vneck="#ffffff")
    story._live(G, t0, t1, faces[0]); G.pose(t0, loc=(A[0] + 1.4, A[1] - 0.4, 0), rot=80)
    Bz = chars.Char("Noiva", skin="#f1d0b0", shirt="#ffffff", pants="#ffffff", hair="bun", hair_color="#5a3320",
                    face="girl", sleeves="long")
    story._live(Bz, t0, t1, faces[1]); Bz.pose(t0, loc=(A[0] - 1.4, A[1] - 0.4, 0), rot=-80)
    cyl("skirt", 1.35, 2.1, (0, 0, -0.95), mat("dress", hexc("#ffffff"), 0.5), 24, parent=Bz.hip, coll=Bz.coll)
    for k in range(5):
        sphere(f"tiara{k}", 0.13, (-0.4 + k * 0.2, -0.2, 0.72), mat("tiara", hexc("#ffe27a"), 0.2, 0.8, emit=hexc("#ffd84a"), estr=1.0), seg=8, parent=Bz.head, coll=Bz.coll)
    P = chars.Char("Padre", skin="#e9b98f", shirt="#1d1d22", pants="#1d1d22", hair="bald", face="plain",
                   sleeves="long", extras=("collar:#ffffff",))
    story._live(P, t0, t1, faces[2]); P.pose(t0, loc=(A[0], A[1] + 2.4, 0), rot=0)
    P.act(t0, "hold")
    for i, x in enumerate((-6.5, -4.5, 4.5, 6.5) if guests else ()):
        k = townie(60 + i, t0, t1, "happy")
        k.pose(t0, loc=(A[0] + x, A[1] - 6.5, 0), rot=180 + (x * 4))
    return G, Bz, P


@S(14, 76, 78, "priest close-up: 'Você aceita?'")
def s14(t0, t1):
    city(cars=False)
    A = (0.0, -46.0, 0.0)
    G, Bz, P = wedding_cast(t0, t1, A, ("happy", "joy", "talk"))
    lips(P, t0, t1)
    cam = Cam()
    cam.push(t0, t1, (A[0], A[1] + 2.4, 4.4), 7.5, 6.3, yaw=-4, pitch=2, lens=34)
    cam.handheld(0.4)


@S(15, 78, 79, "bride close-up 'Ac...' and a meteor hits")
def s15(t0, t1):
    city(cars=False)
    A = (0.0, -46.0, 0.0)
    G, Bz, P = wedding_cast(t0, t1, A, ("joy", "joy", "happy"), guests=False)
    Bz.pose(t0, rot=-40)
    lips(Bz, t0, w(78) + 0.3)
    hit = t1 - 0.1
    m = sphere("meteor", 2.4, (40, -20, 70), mat("met", hexc("#ff7a1a"), 0.4, emit=hexc("#ff8a2a"), estr=18), seg=20)
    tail = sphere("meteor_tail", 2.0, (0, 0, 0), mat("met_t", hexc("#ffd060"), 0.4, emit=hexc("#ffc040"), estr=10, alpha=0.6),
                  (1.0, 1.0, 4.0), parent=m, seg=16)
    d = Vector((40, 26, 70)).normalized()
    tail.location = d * 6
    tail.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    m.keyframe_insert("location", frame=F(hit - 0.5))
    m.location = (A[0] + 3, A[1] - 2, 1.0); m.keyframe_insert("location", frame=F(hit))
    fl = light("met_flash", "POINT", (A[0] + 3, A[1] - 4, 4), 0, (1.0, 0.7, 0.35), 3.0)
    fl.data.keyframe_insert("energy", frame=F(hit) - 1)
    fl.data.energy = 4e5; fl.data.keyframe_insert("energy", frame=F(hit))
    W2.poof("mpoof", (A[0] + 2, A[1] - 3, 2), hit, s=3.0)
    cam = Cam()
    cam.push(t0, t1, up((A[0] - 1.4, A[1] - 0.4, 0), 4.2), 8.5, 7.6, yaw=-38, pitch=3, lens=32)
    impact(cam.ob, hit, 0.5, 3)
    sfx(hit - 0.5, "rocket", 0.8)
    sfx(hit, "boom", 1.0)


# ================================================================== 4. THE SILENCE
@S(16, 79, 85, "'Mas hoje...': calm street, narrator suspicious, slow push")
def s16(t0, t1):
    city()
    N = narrator(t0, t1, "sus")
    N.pose(t0, loc=NAR, rot=-10)
    lips(N, t0, t1)
    N.look(w(81), 30, 0); N.look(w(83), -30, 0)
    for i, (x, y) in enumerate(((-12, -33), (9, -32), (14, -36))):
        townie_at(70 + i, t0, t1, (x, y, 0), rot=(i - 1) * 40, expr="confused")
    cam = Cam()
    cam.push(t0, t1, up(NAR, 4.0), 16, 8.5, yaw=-10, pitch=6, lens=28)
    sfx(t0, "tension", 0.6)


@S(17, 85, 90, "the street timer counts 03, 06, 10: everyone frozen, eyes darting")
def s17(t0, t1):
    city()
    T = (4.5, -40.0, 0.0)
    timer(T, [(t0, "00"), (w(86), "03"), (w(88), "06"), (w(89), "10")])
    for i, (x, y, r) in enumerate(((-2, -37, 10), (1.5, -36, -5), (-6, -35, 20), (11, -36, -25))):
        k = townie_at(70 + i, t0, t1, (x, y, 0), rot=r, expr="scared")
        k.act(t0, "brace")
        k.face(w(87), "side_l" if i % 2 else "side_r")
        k.face(w(89), "terror")
    N = narrator(t0, t1, "worried")
    N.pose(t0, loc=(2.5, -41, 0), rot=-30)
    N.act(t0, "fists")
    cam = Cam()
    cam.push(t0, t1, (3.0, -38.5, 4.2), 18, 13, yaw=-10, pitch=6, lens=24, yaw1=-4)
    for t in (w(86), w(88), w(89)):
        sfx(t, "click", 0.9)
    sfx(t0, "crickets", 0.6)
    sfx(w(88), "heartbeat", 0.7)


@S(18, 90, 93, "'E nada aconteceu.': wide empty street, tumbleweed rolls by")
def s18(t0, t1):
    city()
    tw = sphere("tumble", 0.9, (-20, -31, 0.9), mat("tumble", hexc("#a0703a"), 0.95), seg=10)
    tw.keyframe_insert("location", frame=F(t0))
    tw.keyframe_insert("rotation_euler", frame=F(t0))
    tw.location.x = 14; tw.rotation_euler = (0, math.radians(1500), 0)
    tw.keyframe_insert("location", frame=F(t1)); tw.keyframe_insert("rotation_euler", frame=F(t1))
    for i, (x, y) in enumerate(((-6, -37), (5, -38), (12, -35))):
        townie_at(80 + i, t0, t1, (x, y, 0), rot=-20 + i * 20, expr="bored")
    cam = Cam()
    cam.push(t0, t1, (0, -34, 3.0), 30, 27, yaw=0, pitch=5, lens=22)
    sfx(t0, "crickets", 0.8)
    sfx(t0, "wind", 0.5)


@S(19, 93, 101, "the whole town stops and looks up: camera from the sky looking down at faces")
def s19(t0, t1):
    city()
    rnd = random.Random(5)
    for i in range(14):
        gx, gy = i % 5, i // 5
        p = (-11 + gx * 5.5 + rnd.uniform(-1, 1), -31 - gy * 4.5 + rnd.uniform(-1, 1), 0)
        if abs(p[0]) < 2.5 and abs(p[1] + 37) < 2.5:
            continue
        k = townie_at(90 + i, t0, t1, p, rot=rnd.uniform(-40, 40), expr="lookup")
        k.pose(t0, head=(0, -32, 0))
    N = narrator(t0, t1, "lookup")
    N.pose(t0, loc=(0, -37, 0), rot=0, head=(0, -32, 0))
    cam = Cam()
    cam.key(t0, (2, -52, 34), (0, -37, 3), lens=24)
    cam.key(t1, (1, -45, 22), (0, -37, 3), lens=24, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0, "wind", 0.6)


@S(20, 101, 108, "narrator close-up: realises something")
def s20(t0, t1):
    city()
    N = narrator(t0, t1, "lookup")
    N.pose(t0, loc=NAR, rot=-12, head=(0, -14, 0))
    lips(N, t0, t1)
    N.pose(w(104), head=(0, 0, 0))
    N.face(w(105), "shock")
    cam = Cam()
    cam.push(t0, w(105), up(NAR, 3.9), 11, 9.5, yaw=-14, pitch=2, lens=32)
    cam.push(w(105) + 0.04, t1, up(NAR, 4.1), 8.0, 7.2, yaw=-14, pitch=2, lens=34)
    sfx(w(105), "sting", 0.9)


@S(21, 108, 118, "a huge shadow grows over the street, light dims, people terrified")
def s21(t0, t1):
    city()
    sd = shadow_disc("bigshadow", (0, -34, 0.07), t0, t1, 2.0, 26.0, alpha=0.6)
    sun = D.objects.get("golden_sun") or next((o for o in D.objects if o.type == "LIGHT" and o.data.type == "SUN"), None)
    if sun:
        e = sun.data.energy
        sun.data.keyframe_insert("energy", frame=F(t0))
        sun.data.energy = e * 0.35; sun.data.keyframe_insert("energy", frame=F(t1))
    ks = []
    for i, (x, y, r) in enumerate(((-7, -36, 15), (-3, -33, -10), (5, -35, -15), (9, -37, 25))):
        k = townie_at(100 + i, t0, t1, (x, y, 0), rot=r, expr="lookup")
        k.pose(t0, head=(0, -30, 0))
        k.face(w(114), "terror"); k.act(w(114), "hands_head")
        ks.append(k)
    N = narrator(t0, t1, "scared")
    N.pose(t0, loc=(1, -40, 0), rot=-5, head=(0, -25, 0))
    lips(N, t0, t1)
    N.act(w(116), "brace")
    cam = Cam()
    cam.key(t0, (4, -58, 1.6), (0, -36, 6), lens=22)
    cam.key(t1, (3, -53, 1.4), (0, -34, 9), lens=22, ease="EASE_IN_OUT")
    cam.handheld(0.8)
    sfx(t0, "rise", 0.9)
    sfx(w(112), "tension", 0.8)
    sfx(w(116), "heartbeat", 0.9)


@S(22, 118, 120, "'Muito grande.': a GIANT rubber duck drops out of the sky and lands")
def s22(t0, t1):
    city()
    land = t1 - 1.0
    d = duck((DUCK_P[0], DUCK_P[1], 0.0), 1.0)
    d.rotation_euler = (0, 0, math.radians(35))
    drop(d, t0, land, 110.0, 0.0)
    shadow_disc("dshadow", (DUCK_P[0], DUCK_P[1], 0.07), t0, land, 18.0, 14.0, alpha=0.55)
    W2.poof("ddust1", (DUCK_P[0] - 12, DUCK_P[1] - 8, 1.5), land, s=4.0)
    W2.poof("ddust2", (DUCK_P[0] + 12, DUCK_P[1] - 10, 1.5), land, s=4.0, seed=3)
    for i, (x, y, r) in enumerate(((-8, -50, 160), (-3, -52, 180), (6, -51, 200), (10, -49, 190))):
        k = townie_at(110 + i, t0, t1, (x, y, 0), rot=r, expr="terror")
        k.pose(t0, head=(0, -30, 0)); k.act(land, "hands_head")
        k.jump(land, 0.8, 0.35)
    cam = Cam()
    cam.key(t0, (10, -66, 1.8), (0, -30, 26), lens=18)
    cam.key(t1, (9, -63, 1.6), (0, -30, 18), lens=18, ease="EASE_OUT")
    impact(cam.ob, land, 1.2, 8)
    sfx(t0, "whoosh", 1.0)
    sfx(land, "boom", 1.0)
    sfx(land + 0.05, "stomp", 1.0)


@S(23, 120, 122, "'BOM DIA!': the neighbour stands on the duck's head, arms up, finally says it")
def s23(t0, t1):
    city()
    d = duck((DUCK_P[0], DUCK_P[1], 0.0), 1.0)
    d.rotation_euler = (0, 0, math.radians(35))
    hz = 23.5
    hp = Vector((0, -8.5, 0)); hp.rotate(d.rotation_euler)
    top = (DUCK_P[0] + hp.x, DUCK_P[1] + hp.y, hz)
    Z = neighbour(t0, t1, "shout")
    Z.pose(t0, loc=top, rot=0)
    Z.act(t0, "cheer")
    lips(Z, t0, t1, mode="shout")
    Z.face(w(121) + 0.3, "joy")
    cam = Cam()
    cam.push(t0, t1, up(top, 2.0), 19, 16, yaw=-22, pitch=-14, lens=24)
    cam.handheld(0.6)
    sfx(t0, "cheer", 0.7)


@S(24, 122, None, "narrator amazed -> smiles; confetti; '...e ele conseguiu.'")
def s24(t0, t1):
    city()
    d = duck((DUCK_P[0], DUCK_P[1], 0.0), 1.0)
    d.rotation_euler = (0, 0, math.radians(35))
    N = narrator(t0, t1, "gasp")
    N.pose(t0, loc=(-6, -48, 0), rot=-25)
    lips(N, t0, w(123) + 0.6)
    N.face(w(124), "joy")
    N.act(w(126), "cheer")
    confetti("cf", (-6, -48, 9), (6, 4, 4), w(125), dur=2.6, n=60, fall=10)
    cam = Cam()
    cam.push(t0, t1, up((-6, -48, 0), 4.0), 11.0, 15.0, yaw=-20, pitch=6, lens=28, yaw1=-8, pitch1=10)
    cam.handheld(0.4)
    sfx(w(125), "confetti", 0.8)
    sfx(w(126), "cheer", 0.8)
