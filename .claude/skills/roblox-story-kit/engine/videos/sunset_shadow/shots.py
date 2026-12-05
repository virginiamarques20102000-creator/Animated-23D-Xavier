"""sunset_shadow: "In this world, the longer your shadow, the stronger you are." 20 s test, 16:9, golden hour
(video.json: light=golden, sun 10 degrees up at the west end of the street, so every shadow runs long down it)."""
from shotkit import *
from rbx import story
from rbx.story import *
import math, random
from mathutils import Vector

V = Video(__file__)
story.bind(V)
HERO = (0.0, -40.0, 0.0)          # sunlit lawn south of the school street (the street itself is in a house shadow)
SUNDIR = Vector((-1.0, 0.035, 0.0))      # ground direction toward the sun (az -88: straight down the street); shadows run the other way


def ray(t0, t1, expr="smug"):
    return story._live(chars.Char("Ray", skin="#e9b98f", shirt="#f2862e", pants="#5a3a2a", hair="spiky",
                                  hair_color="#2b1d14", face="hero", vneck="#ffd27a"), t0, t1, expr)


def golden(**kw):
    return W.golden_hour(**dict(V.cfg.get("sun", {}), **kw))


def car_on_finger(ch, color="#2f8fd0", scale=0.62):
    """A car balanced on the tip of the right arm (raised arm = armR (180, 0)). Follows every arm move."""
    c = W.car("lift_car", (0, 0, 0), color)
    c.parent = ch.shR
    c.location = (0, 0, -1.6 - 0.5 * scale)
    c.rotation_euler = (math.radians(180), 0, math.radians(90))
    c.scale = (scale,) * 3
    return c


def arm_up(ch, t, wob=0.0):
    ch.pose(t, armR=(180 + wob, 4), armL=(10, 10))


def street(t0, t1, people=0, seed=2):
    town_scene()
    rnd = random.Random(seed)
    out = []
    for i in range(people):
        p = (rnd.uniform(-26, 22), rnd.uniform(-50, -34), 0)
        k = townie(30 + i, t0, t1, "happy")
        k.pose(t0, loc=p, rot=rnd.uniform(-40, 40))
        out.append(k)
    return out


# ================================================================== HOOK
@S(1, 0, 8, "HOOK: Ray balances a car on one finger, low angle, crash zoom")
def s01(t0, t1):
    street(t0, t1)
    golden()
    R = ray(t0, t1, "smug")
    R.pose(t0, loc=HERO, rot=-45)
    arm_up(R, t0)
    for k, t in enumerate((t0 + 0.4, t0 + 0.9, t0 + 1.5, t1)):
        arm_up(R, t, (-6, 5, -3, 2)[k])
    car_on_finger(R)
    R.face(w(5), "grin")
    cam = Cam()
    cam.push(t0, t1, up(HERO, 5.5), 15.0, 11.0, yaw=-60, pitch=-8, lens=24, yaw1=-40)
    cam.crash(t0 + 0.05, 18, 24, 0.14)
    cam.handheld(1.0)
    sfx(t0, "whoosh", 0.7)
    sfx(w(6), "ding", 0.6)


@S(2, 8, 13, "In this world: wide golden town, sun on the horizon, long shadows")
def s02(t0, t1):
    ks = street(t0, t1, people=6, seed=3)
    golden()
    for k in ks:
        k.walk(t0, t1, tuple(k.root.location), tuple(Vector(k.root.location) + Vector((random.uniform(-3, 3), 4, 0))))
    cam = Cam()
    cam.key(t0, (34, -40, 3.0), (-60, -42, 7.0), lens=20)
    cam.key(t1, (34, -43, 10.0), (-60, -44, 4.0), lens=20, ease="EASE_IN_OUT")
    cam.handheld(0.6)
    sfx(t0, "wind", 0.5)


@S(3, 13, 17, "the longer your shadow: high angle sliding down Ray's very long shadow")
def s03(t0, t1):
    street(t0, t1)
    golden()
    R = ray(t0, t1, "smug")
    R.pose(t0, loc=HERO, rot=0)
    R.act(t0, "idle")
    R.pose(t0, armL=(10, 30), armR=(10, 30))
    R.act(t0 + 0.6, "fists", 0.7)
    H = Vector(HERO)
    cam = Cam()
    cam.key(t0, tuple(H + Vector((-9, -17, 12))), tuple(H + Vector((12, 0, 0.5))), lens=22)
    cam.key(t1, tuple(H + Vector((-2, -19, 15))), tuple(H + Vector((20, 0, 0))), lens=22, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0, "whoosh", 0.5)


@S(4, 17, 21, "the stronger you are: Ray flexes, crash zoom on the face")
def s04(t0, t1):
    street(t0, t1)
    golden()
    R = ray(t0, t1, "determined")
    R.pose(t0, loc=HERO, rot=-45)
    tf = w(18)
    R.act(tf, "fists", expr="grin")
    R.pose(tf + 0.5, armL=(70, 28), armR=(70, 28), torso=(0, 8, 0))
    cam = Cam()
    cam.push(t0, t1, up(HERO, 4.2), 9.0, 6.0, yaw=-60, pitch=2, lens=26, yaw1=-45)
    cam.crash(tf, 26, 38, 0.1)
    cam.handheld(1.2)
    sfx(tf, "stomp", 0.9)


@S(5, 21, 29, "every evening, when the sun gets low: townsfolk backlit, watching the sun sink")
def s05(t0, t1):
    street(t0, t1)
    s, to_sun = golden(elev=6.0)
    disc = D.objects.get("golden_sun_disc")
    disc.keyframe_insert("location", frame=F(t0))
    disc.location = tuple(Vector(disc.location) - Vector((0, 0, 12)))
    disc.keyframe_insert("location", frame=F(t1))
    base = Vector((-4, -41, 0))
    for i in range(4):
        p = base + Vector((random.uniform(-1.5, 1.5), (-7.5, -4.2, 4.2, 7.5)[i], 0))
        k = townie(40 + i, t0, t1, "lookup")
        k.pose(t0, loc=tuple(p), rot=facing(tuple(p), tuple(p + SUNDIR * 10)))
        k.pose(t0, head=(0, -6, 0))
    dp = Vector(disc.location)
    cam = Cam()
    cam.key(t0, tuple(base - SUNDIR * 18 + Vector((0, 2.5, 2.2))), tuple(dp + Vector((0, 0, 160))), lens=28)
    cam.key(t1, tuple(base - SUNDIR * 15 + Vector((0, 2.0, 2.0))), tuple(dp - Vector((0, 0, 60))), lens=28,
            ease="EASE_IN_OUT")
    cam.handheld(0.5)


@S(6, 29, 34, "the whole town goes crazy: crowd cheering and jumping")
def s06(t0, t1):
    street(t0, t1)
    golden()
    src = crowd_src("CHEER", t0, t1, [3, 5, 7, 9, 11], mode="cheer", spread=3.0, seed=2)
    crowd(src, t0, t1, 9, ((-16, 16), (-50, -34)), seed=4)
    confetti("cf", (0, -42, 8), (10, 8, 4), t0 + 0.3, dur=2.0, n=60)
    cam = Cam()
    cam.orbit(t0, t1, (0, -42, 3.5), 26, -75, -50, pitch=12, lens=22)
    cam.handheld(1.0)
    sfx(t0, "cheer")
    sfx(t0 + 0.3, "confetti", 0.6)


@S(7, 34, 37, "Grandma tosses trucks: she launches a truck over the roofs")
def s07(t0, t1):
    street(t0, t1)
    golden()
    G = grandma(t0, t1, "joy")
    gp = (-4.0, -42.0, 0.0)
    G.pose(t0, loc=gp, rot=-55)
    G.pose(t0, armL=(165, 8), armR=(165, 8), torso=(0, -10, 0))
    tt = t0 + 0.45
    G.act(tt, "push", expr="joy")
    tr = W.car("truck", (0, 0, 0), "#c8532e")
    box("truck_bed", (4.4, 4.5, 2.2), (0, 3.6, 3.4), mat("truck_bed", hexc("#9a3a20"), 0.5), 0.2, parent=tr)
    tr.scale = (0.55,) * 3
    tr.location = up(gp, 6.6); tr.rotation_euler = (0, 0, math.radians(60))
    tr.keyframe_insert("location", frame=F(t0)); tr.keyframe_insert("location", frame=F(tt))
    tr.keyframe_insert("rotation_euler", frame=F(tt))
    tr.location = (30, 40, 40); tr.rotation_euler = (math.radians(300), math.radians(200), math.radians(140))
    tr.keyframe_insert("location", frame=F(t1 + 0.6)); tr.keyframe_insert("rotation_euler", frame=F(t1 + 0.6))
    set_interp(tr, "location", F(tt), "LINEAR")
    cam = Cam()
    cam.push(t0, t1, up(gp, 5.0), 11.0, 13.0, yaw=-55, pitch=4, lens=22, yaw1=-40, look=up(gp, 6.5))
    cam.handheld(1.2)
    sfx(tt, "whoosh")
    sfx(tt, "thud", 0.5)


@S(8, 37, 42, "Kids kick footballs into space: ball rockets up into the warm sky")
def s08(t0, t1):
    street(t0, t1)
    golden()
    kp = (6.0, -43.0, 0.0)
    K = townie(12, t0, t1, "grin")
    K.pose(t0, loc=kp, rot=160)
    tk = w(38) + 0.05
    K.pose(t0, legR=(0, 0), armL=(10, 10), armR=(10, 10))
    K.pose(tk - 0.25, legR=(-55, 0), torso=(0, -8, 0))
    K.pose(tk, legR=(85, 0), torso=(0, 6, 0), armL=(40, 30), armR=(-30, 20))
    K.pose(tk + 0.4, legR=(20, 0), torso=(0, 0, 0))
    K.face(tk + 0.1, "joy")
    bp = (kp[0] + 0.0, kp[1] + 2.2, 0.75)
    ball = sphere("ball", 0.75, bp, mat("ball", (0.95, 0.95, 0.92), 0.4), seg=20)
    for j in range(6):
        a = j / 6 * math.tau
        sphere(f"ball_p{j}", 0.24, (math.cos(a) * 0.62, math.sin(a) * 0.62, 0.3 * (j % 2 * 2 - 1)),
               mat("ball_dark", hexc("#1d1d22"), 0.5), parent=ball)
    ball.keyframe_insert("location", frame=F(tk))
    ball.location = (bp[0] - 10, bp[1] + 40, 160)
    ball.keyframe_insert("location", frame=F(t1))
    set_interp(ball, "location", F(tk), "BEZIER", "EASE_IN")
    spin(ball, tk, t1, 0, (3, 2, 1))
    cam = Cam()
    cam.key(t0, (kp[0] + 7, kp[1] - 8, 2.0), (kp[0], kp[1] + 1, 2.4), lens=24)
    cam.key(tk, (kp[0] + 7, kp[1] - 8.5, 2.0), (kp[0], kp[1] + 1.5, 2.6), lens=24)
    cam.key(t1, (kp[0] + 8, kp[1] - 10, 1.5), (bp[0] - 6, bp[1] + 26, 70), lens=20, ease="EASE_IN")
    cam.handheld(1.0)
    sfx(tk, "bonk")
    sfx(tk + 0.05, "rocket", 0.8)


@S(9, 42, 44, "But tonight: Ray close-up, sun behind him, determined")
def s09(t0, t1):
    street(t0, t1)
    golden()
    R = ray(t0, t1, "determined")
    R.pose(t0, loc=HERO, rot=facing(HERO[:2], tuple(Vector(HERO[:2]) + Vector((SUNDIR.x, SUNDIR.y)) * -10)))
    look = up(HERO, 4.6)
    cam = Cam()
    cpos = Vector(HERO) - SUNDIR * 6.5 + Vector((0, 0, 4.0))
    cam.key(t0, tuple(cpos), look, lens=30, focus=look, fstop=2.8)
    cam.key(t1, tuple(Vector(HERO) - SUNDIR * 5.0 + Vector((0.8, 0, 4.2))), look, lens=32, focus=look, fstop=2.8)
    cam.handheld(1.0)
    sfx(t0, "rise", 0.6)


@S(10, 44, 50, "my shadow got longer than anyone's: Ray's shadow stretches across the whole town")
def s10(t0, t1):
    street(t0, t1, people=5, seed=9)
    s, _ = golden()
    s.rotation_euler[0] = math.radians(81)
    s.keyframe_insert("rotation_euler", index=0, frame=F(t0))
    s.rotation_euler[0] = math.radians(87.5)          # the sun drops: the shadow grows
    s.keyframe_insert("rotation_euler", index=0, frame=F(t1))
    R = ray(t0, t1, "grin")
    R.pose(t0, loc=HERO, rot=0)
    R.act(t0 + 0.2, "cheer")
    sd = -SUNDIR
    mid = Vector(HERO) + sd * 30
    cam = Cam()
    cam.key(t0, tuple(Vector(HERO) + Vector((-10, -20, 16))), tuple(Vector(HERO) + sd * 8), lens=22)
    cam.key(t1, tuple(Vector(HERO) + Vector((-6, -34, 34))), tuple(mid), lens=18, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0, "rise")


@S(11, 50, 52, "And now...: Ray looks up at the car, uh oh")
def s11(t0, t1):
    street(t0, t1)
    golden()
    R = ray(t0, t1, "worried")
    R.pose(t0, loc=HERO, rot=-45)
    arm_up(R, t0)
    arm_up(R, t1, -4)
    car_on_finger(R)
    R.pose(t0, head=(0, -25, 0))
    R.face(t0 + 0.3, "shock")
    look = up(HERO, 5.6)
    cam = Cam()
    cam.push(t0, t1, look, 6.0, 5.0, yaw=-55, pitch=-12, lens=24)
    cam.handheld(0.8)
    sfx(t0 + 0.3, "gasp", 0.7)


@S(12, 52, None, "I can't put the car down: Ray shakes his arm, the car stays stuck; pull out wide")
def s12(t0, t1):
    street(t0, t1)
    golden()
    R = ray(t0, t1, "panic")
    R.pose(t0, loc=HERO, rot=-45)
    arm_up(R, t0)
    car_on_finger(R)
    t, k = t0 + 0.3, 0
    while t < t1 - 0.2:
        s = 1 if k % 2 == 0 else -1
        R.pose(t, armR=(180 + 22 * s, 4 + 10 * s), armL=(60 + 20 * s, 30), torso=(0, 4, 6 * s))
        t += 0.2; k += 1
    for th in (t0 + 1.0, t0 + 2.4):               # little panic hops (root only, the arm keeps the car up)
        R.pose(th, loc=HERO); R.pose(th + 0.22, loc=up(HERO, 1.1)); R.pose(th + 0.44, loc=HERO)
    tgt = up(HERO, 5.0)
    cam = Cam()
    cam.push(t0, t1, tgt, 10.0, 26.0, yaw=-60, pitch=6, lens=24, yaw1=-35, pitch1=14, ease="EASE_IN_OUT")
    cam.handheld(1.0)
    sfx(t0 + 0.3, "boing", 0.7)
    sfx(V.words[-1]["end"] + 0.4, "rimshot", 0.7)
