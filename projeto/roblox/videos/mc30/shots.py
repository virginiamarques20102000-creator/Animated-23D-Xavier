"""mc30 - teste de 20 s: abertura do roteiro "30 dias" num mundo de blocos (noite, fortaleza sitiada)."""
import math, random
from shotkit import *
from rbx import voxel as VX
from mathutils import Vector

V = Video(__file__)
END = 20.0
V.end = END
W_ = V.w

GATE_Y = -12          # fortress wall on the -Y side (the gate wall)
WALK_Z = 6            # top of the walkway (hero feet)


def base_world(mode="night", damaged=True, seed=4, sun=(28, -30), torches=True, edit=None):
    g = VX.Grid()
    VX.terrain(g, -64, -64, 64, 64, base=0, amp=5, flat=(0, -6, 30, 0), trees=0.012, seed=seed,
               keep_clear=lambda x, y: abs(x) < 26 and -44 < y < 22)
    info = VX.fortress(g, 0, 0, 1, half=12, wall_h=5)
    for x in range(-11, 12):                       # courtyard floor
        for y in range(-11, 12):
            if g[x, y, 0] in ("grass", None):
                g[x, y, 0] = "gravel" if (x * 7 + y * 3) % 11 == 0 else "grass"
    for x, y in ((6, 6), (7, 6), (-7, 7)):          # chests
        g[x, y, 1] = "chest"; g.front[(x, y, 1)] = "chest_front"
    for x in range(-9, -4):                         # little farm
        for y in range(5, 9):
            g[x, y, 0] = "farmland"
    if damaged:
        rnd = random.Random(seed)
        for (x0, y0, x1, y1) in ((12, -4, 12, 2), (-12, 3, -12, 7), (-8, 12, -3, 12)):   # bites out of the walls
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    for z in range(1, 7):
                        if z > 1 + rnd.randint(0, 3) and rnd.random() < 0.85:
                            g[x, y, z] = None
        for _ in range(26):
            x, y = rnd.randint(-12, 12), rnd.choice((-12, 12))
            if g[x, y, 3]:
                g[x, y, 3] = "cracked"
    for x in range(-10, 11):                        # wider walkway on the gate wall
        g[x, GATE_Y + 2, WALK_Z - 1] = "planks"
    if edit:
        edit(g)
    VX.build(g, "world")
    sunob, to_sun = VX.sky(mode, *sun, haze=(40, 110) if mode == "night" else (60, 160))
    if torches and mode == "night":
        pts = [(-13.5, GATE_Y - 0.5, 4.0), (13.5, GATE_Y - 0.5, 4.0), (-2.5, GATE_Y - 0.6, 5.2), (2.5, GATE_Y - 0.6, 5.2),
               (-6, -3.6, 3.0), (6, 9, 2.0), (-13.5, 13.5, 4.0), (13.5, 13.5, 4.0)]
        pts += [(-9, -21, 1.5), (8, -24, 1.5), (-2, -31, 1.5), (14, -33, 1.5), (-15, -29, 1.5)]   # field posts
        for i, p in enumerate(pts):
            if p[2] == 1.5:
                g_post = core.box(f"post{i}", (0.2, 0.2, 1.4), (p[0], p[1], 1.7), mat("post_m", (0.3, 0.2, 0.1)), bev=0)
                p = (p[0], p[1], 2.6)
            VX.torch(f"torch{i}", p, energy=90 if i < 4 else 160 if p[2] == 1.5 else 60)
        fire = [(12.5, -1, 2.5), (-12.5, 5, 2.5), (-5, 12.5, 2.5)]
        for i, p in enumerate(fire):
            fx.fire_cluster(f"wf{i}", p, spread=(1.2, 1.2, 0), n=4, h=(1.4, 2.6), w=(0.9, 1.5), seed=i + 3)
            light(f"wfl{i}", "POINT", (p[0], p[1], p[2] + 1.5), energy=900, color=(1, 0.45, 0.15), size=1.0)
    return g, info


def horde(n=34, seed=7, y_range=(-34, -15), x_range=(-14, 14), t_walk=(0, 25), rate=1.8, target_y=-13.2):
    """Zombies shuffling toward the gate wall (arms out)."""
    rnd = random.Random(seed)
    zs = []
    for i in range(n):
        x = rnd.uniform(*x_range); y = rnd.uniform(*y_range)
        z = VX.Mob(f"z{i}", "skeleton" if i % 7 == 3 else "zombie", (x, y, 1), yaw=rnd.uniform(-20, 20))
        t0, t1 = t_walk
        y1 = max(target_y - rnd.uniform(0, 1.5), y + (t1 - t0) * rnd.uniform(0.7, 1.1))
        z.walk(t0, t1, (x, y, 1), (x + rnd.uniform(-1, 1), min(y1, target_y - rnd.uniform(0, 2.0)), 1),
               rate=rate * rnd.uniform(0.85, 1.15), swing=30, zombie=z.kind == "zombie", face=False)
        z.at(t0, yaw=180 + rnd.uniform(-15, 15))
        zs.append(z)
    return zs


def ring(n=26, seed=11, r=(17, 30), t=(0, 25)):
    """Mobs on every side of the walls (so it reads 'surrounded')."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(*r)
        p = Vector((math.cos(a) * d, math.sin(a) * d, 1))
        q = Vector((p.x * 14.5 / d, p.y * 14.5 / d, 1))
        kind = "skeleton" if i % 5 == 1 else "zombie"
        m = VX.Mob(f"r{i}", kind, tuple(p))
        m.walk(t[0], t[1], tuple(p), tuple(p.lerp(q, 0.55)), rate=1.7, swing=30, zombie=kind == "zombie")
        out.append(m)
    return out


def hero_at(loc, yaw=0.0, sword=True, cracked=True):
    h = VX.Mob("hero", "hero", loc, yaw=yaw)
    if sword:
        h.hold(VX.item("sword", "sword", cracked=cracked))
    return h


def shake(cam, t0, t1, amp=0.03, seed=3, decay=True):
    """Camera shake on the delta channels (does not fight the camera's own keys)."""
    rnd = random.Random(seed)
    ob = cam.ob
    n = int((t1 - t0) * 30)
    for i in range(n + 1):
        t = t0 + i / 30
        k = amp * ((1 - i / n) ** 1.5 if decay else 1.0)
        ob.delta_rotation_euler = (rnd.uniform(-k, k), rnd.uniform(-k, k) * 0.5, rnd.uniform(-k, k) * 0.6)
        ob.keyframe_insert("delta_rotation_euler", frame=F(t))
    ob.delta_rotation_euler = (0, 0, 0)
    ob.keyframe_insert("delta_rotation_euler", frame=F(t1) + 1)


def blast(g, cells, t, center, push=6.0, up=5.0, seed=5, life=1.6):
    """Take blocks out of the grid now; they sit still as loose cubes until t, then fly away from center."""
    rnd = random.Random(seed)
    loose = []
    for p in cells:
        kind = g[p]
        if not kind:
            continue
        g[p] = None
        c = Vector(p) + Vector((0.5, 0.5, 0.5))
        ob = VX.cube(f"bl_{p[0]}_{p[1]}_{p[2]}", kind, tuple(c))
        ob.keyframe_insert("location", frame=F(t)); ob.keyframe_insert("rotation_euler", frame=F(t))
        d = (c - Vector(center)); d.z = 0
        d = d.normalized() if d.length > 0.01 else Vector((0, -1, 0))
        v = d * push * rnd.uniform(0.6, 1.2) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), up * rnd.uniform(0.6, 1.2)))
        L = life * rnd.uniform(0.8, 1.1)
        for s_ in range(1, 7):
            tt = L * s_ / 6
            ob.location = c + v * tt + Vector((0, 0, -7 * tt * tt))
            ob.keyframe_insert("location", frame=F(t + tt))
            ob.rotation_euler = (tt * rnd.uniform(3, 8), tt * rnd.uniform(3, 8), tt * rnd.uniform(-3, 3))
            ob.keyframe_insert("rotation_euler", frame=F(t + tt))
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t + L))
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t + L) - 1)
        loose.append(ob)
    return loose


def pound(m, t0, t1, rate=3.0):
    """Zombie hammering at a door: arms forward, bobbing."""
    n = int((t1 - t0) * rate * 2)
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        a = -100 if i % 2 else -70
        m.rot(t, "armR", a); m.rot(t, "armL", -170 - a)


def pov_arm(cam):
    """First-person right arm + cracked sword in one grip, parented to the camera (camera space: -Z ahead)."""
    grip = core.empty("pov_grip", (0.36, -0.34, -0.75), parent=cam.ob)
    core.box("pov_arm", (0.09, 0.09, 0.34), (0.05, -0.04, 0.2), mat("pov_sleeve", (0.30, 0.30, 0.11), rough=0.9),
             bev=0.0, rot=(-110, 0, 20), parent=grip)
    core.box("pov_hand", (0.095, 0.095, 0.09), (0.0, 0.0, 0.0), mat("pov_skin", (0.94, 0.72, 0.55), rough=0.8),
             bev=0.0, rot=(-110, 0, 20), parent=grip)
    sw = VX.item("pov_sword", "sword", cracked=True, px=0.022)
    sw.parent = grip
    sw.location = (0.0, 0.0, 0.0)
    sw.scale = (-1, 1, 1)
    sw.rotation_euler = (math.radians(-80), math.radians(0), math.radians(-35))
    return grip


# ----------------------------------------------------------------------------------------------- shots
@V.shot(1, 0.0, W_(5), "Eu estava cercado por monstros: aerial over the besieged fortress")
def s01():
    base_world()
    horde(n=22, t_walk=(0, 4))
    ring(n=26, t=(0, 4))
    h = hero_at((0.5, GATE_Y + 1.5, WALK_Z), yaw=0)
    h.pose(0, armR=(-30, 0, 0), armL=(10, 0, 0))
    h.pose(1.0, armR=(-60, 0, 10), armL=(-10, 0, 0))
    cam = Cam(lens=24)
    cam.key(0.0, (-24, -40, 26), (0, -6, 2), lens=22)
    cam.key(W_(5), (-9, -27, 11), (0.5, GATE_Y - 2, 4), lens=26, ease="EASE_OUT")
    sfx(0.0, "zombie", 0.9); sfx(0.6, "wind", 0.6)


@V.shot(2, W_(5), W_(10), "Minha fortaleza estava sendo destruida: wall blocks blasted out")
def s02():
    hits = [(W_(6) + 0.05, (7, 9)), (W_(8), (3, 5)), (W_(9) + 0.1, (9, 11))]
    loose_sets = []

    def edit(g):
        for k, (t, (xa, xb)) in enumerate(hits):
            cells = [(x, GATE_Y, z) for x in range(xa, xb + 1) for z in range(2, 5)]
            loose_sets.append(blast(g, cells, t, (sum((xa, xb)) / 2 + 0.5, GATE_Y + 3, 2.5), seed=k + 2))
    base_world(edit=edit)
    horde(n=16, y_range=(-24, -15), x_range=(-2, 14), t_walk=(W_(5) - 2, W_(10) + 2), seed=21)
    cam = Cam(lens=30)
    cam.key(W_(5), (19, -27, 3.0), (6, GATE_Y, 3.5), lens=28)
    cam.key(W_(10), (14, -21, 2.2), (6, GATE_Y, 3.8), lens=32, ease="EASE_OUT")
    for k, (t, (xa, xb)) in enumerate(hits):
        c = ((xa + xb) / 2 + 0.5, GATE_Y - 0.2, 3.5)
        VX.puffs(f"pf{k}", c, t, n=10, radius=2.2, life=0.9, seed=k)
        VX.flash_light(f"fl{k}", (c[0], c[1] - 1.5, c[2]), t, energy=40000, dur=0.3)
        VX.debris(f"db{k}", c, "cobble", n=10, t=t, speed=5, up=5, seed=k + 9)
        shake(cam, t, t + 0.45, amp=0.035, seed=k)
        sfx(t - 0.03, "boom", 0.8 - 0.1 * k)
    sfx(W_(5), "zombie", 0.8)


@V.shot(3, W_(10), W_(20), "POV: cracked sword, swinging at a zombie on the walkway; low hearts and food (HUD)")
def s03():
    base_world()
    eye = Vector((-1.5, GATE_Y + 1.5, WALK_Z + 1.62))
    z1 = VX.Mob("zw", "zombie", (4.5, GATE_Y + 1.5, WALK_Z), yaw=-90)
    z1.walk(W_(10), W_(13), (5.5, GATE_Y + 1.5, WALK_Z), (1.4, GATE_Y + 1.5, WALK_Z), rate=1.8, zombie=True)
    horde(n=14, y_range=(-26, -15), x_range=(-6, 10), t_walk=(W_(10) - 2, W_(20) + 1), seed=33)
    cam = Cam(lens=22)
    look = Vector((4, GATE_Y + 1.6, WALK_Z + 1.2))
    cam.key(W_(10), tuple(eye), tuple(look), lens=22)
    cam.key(W_(13), tuple(eye + Vector((0.15, 0, -0.05))), tuple(look + Vector((-1, 0, 0.1))), lens=22)
    arm = pov_arm(cam)
    hits = [W_(13) + 0.05, W_(14) + 0.1, W_(16) + 0.05]
    base = arm.rotation_euler.copy()
    for i, t in enumerate(hits):
        for tt, dx, dz in ((t - 0.12, 0, 0), (t - 0.05, 25, -10), (t + 0.08, -55, 35), (t + 0.3, 0, 0)):
            arm.rotation_euler = (base[0] + math.radians(dx), base[1], base[2] + math.radians(dz))
            arm.keyframe_insert("rotation_euler", frame=F(tt))
        z1.hurt(t + 0.06)
        p = Vector((1.4 + 0.8 * (i + 1), GATE_Y + 1.5, WALK_Z))
        z1.at(t + 0.06, tuple(p - Vector((0.8, 0, 0))), interp="LINEAR")
        z1.at(t + 0.28, tuple(p), interp="BEZIER")
        sfx(t, "whoosh", 0.6); sfx(t + 0.05, "thud", 0.9)
        VX.debris(f"sp{i}", (p.x - 0.4, p.y, WALK_Z + 1.3), "iron_ore", n=5, t=t + 0.06, speed=2, up=2, size=0.08, seed=i)
        shake(cam, t + 0.05, t + 0.3, amp=0.012, seed=i + 4)
    # look down at the empty hand, then back up ("pouquissima comida")
    cam.key(W_(17), tuple(eye + Vector((0.2, 0, -0.05))), tuple(look + Vector((-0.5, 0, 0))), lens=22)
    cam.key(W_(19) + 0.1, tuple(eye + Vector((0.1, 0, -0.1))), tuple(eye + Vector((2.5, -0.6, -1.6))), lens=24)
    cam.key(W_(20), tuple(eye + Vector((0.1, 0, -0.1))), tuple(eye + Vector((2.6, -0.8, -1.4))), lens=24)
    sfx(W_(18), "glitch", 0.5); sfx(W_(19), "buzzer", 0.35)


@V.shot(4, W_(20), W_(27), "Na minha frente, dezenas de zumbis: over the shoulder, the horde in front")
def s04():
    base_world()
    h = hero_at((0.5, GATE_Y + 1.5, WALK_Z), yaw=0)
    h.pose(W_(20), armR=(-40, 0, 0), armL=(-15, 0, 0), head=(-18, 0, 0))
    h.pose(W_(24), armR=(-55, 0, 8), armL=(-15, 0, 0), head=(-24, 0, 8))
    horde(n=46, y_range=(-40, -14), x_range=(-16, 17), t_walk=(W_(20) - 3, W_(27) + 1), seed=44)
    cam = Cam(lens=28)
    cam.key(W_(20), (2.0, GATE_Y + 3.4, WALK_Z + 2.9), (-1.5, -26, 1.5), lens=24)
    cam.key(W_(27), (1.6, GATE_Y + 2.7, WALK_Z + 2.5), (-1.0, -23, 1.5), lens=27, ease="EASE_IN_OUT")
    sfx(W_(20), "zombie", 1.0); sfx(W_(23), "crowd", 0.6)


@V.shot(5, W_(27), W_(30), "invadir minha base: zombies hammering the gate, low angle")
def s05():
    gate_x = (-1, 1)
    base_world()
    rnd = random.Random(9)
    ms = []
    for i in range(9):
        x = rnd.uniform(-2.2, 2.6); y = GATE_Y - 0.9 - (i // 4) * 0.9 - rnd.uniform(0, 0.4)
        m = VX.Mob(f"gz{i}", "zombie", (x, y, 1), yaw=180 + rnd.uniform(-12, 12))
        pound(m, W_(27) - 0.1 * i, W_(30) + 0.3, rate=2.6 + rnd.random())
        ms.append(m)
    horde(n=20, y_range=(-30, -16), x_range=(-10, 10), t_walk=(W_(27) - 2, W_(30) + 1), seed=55)
    h = hero_at((0.5, GATE_Y + 1.5, WALK_Z), yaw=0)
    h.pose(W_(27), head=(-35, 0, 0), armR=(-30, 0, 0))
    cam = Cam(lens=20)
    cam.key(W_(27), (3.2, GATE_Y - 9.5, 1.7), (0.3, GATE_Y, 3.0), lens=22)
    cam.key(W_(30), (2.2, GATE_Y - 8.0, 1.5), (0.4, GATE_Y, 6.2), lens=22, ease="EASE_IN_OUT")
    for k, t in enumerate((W_(27) + 0.2, W_(28) + 0.05, W_(29) + 0.1)):
        VX.debris(f"gd{k}", (rnd.uniform(-1, 1) + 0.5, GATE_Y - 0.4, 1.5 + k * 0.5), "dark_planks", n=6, t=t,
                  speed=3, up=3, size=0.14, seed=k)
        shake(cam, t, t + 0.25, amp=0.015, seed=k)
        sfx(t, "hammer", 0.7)


CREEP = (0.5, GATE_Y + 2.5, WALK_Z)


@V.shot(6, W_(30), W_(39), "Atras de mim, um Creeper: whip around to the creeper right behind him, fuse")
def s06():
    base_world()
    h = hero_at((0.5, GATE_Y + 1.5, WALK_Z), yaw=0)
    h.pose(W_(30), head=(-10, 0, 0), armR=(-35, 0, 0))
    h.pose(W_(32), head=(0, 0, 70), armR=(-35, 0, 0))
    h.pose(W_(34), head=(0, 0, 150), armR=(-50, 0, 0), armL=(-20, 0, 0))
    h.at(W_(34), yaw=0); h.at(W_(34) + 0.35, yaw=180)
    h.pose(W_(34) + 0.35, head=(0, 0, 0))
    c = VX.Mob("creeper", "creeper", CREEP, yaw=180)
    c.at(W_(30), CREEP)
    c.fuse(W_(36), W_(39) + 0.5, pulses=5)
    horde(n=24, y_range=(-32, -15), x_range=(-12, 12), t_walk=(W_(30) - 2, W_(39) + 1), seed=66)
    cam = Cam(lens=30)
    front = (1.6, GATE_Y - 3.0, WALK_Z + 1.9)
    cam.key(W_(30), front, (0.5, GATE_Y + 1.5, WALK_Z + 1.5), lens=34)
    cam.key(W_(33), (1.3, GATE_Y - 2.4, WALK_Z + 1.8), (0.5, GATE_Y + 1.5, WALK_Z + 1.55), lens=34)
    # whip over his shoulder to the creeper
    cam.key(W_(34) + 0.15, (-1.6, GATE_Y + 0.2, WALK_Z + 2.4), (0.5, GATE_Y + 2.5, WALK_Z + 1.2), lens=26, ease="EASE_IN_OUT")
    cam.key(W_(39), (-1.0, GATE_Y + 0.6, WALK_Z + 1.9), (0.5, GATE_Y + 2.5, WALK_Z + 1.25), lens=30)
    sfx(W_(34) - 0.05, "whoosh", 0.9); sfx(W_(34) + 0.15, "rise", 0.6)
    sfx(W_(36) - 0.05, "hiss", 1.0)


@V.shot(7, W_(39), 16.95, "Eu tinha construido tudo aquilo do zero: daylight timelapse, the fortress rises block by block")
def s07():
    g = VX.Grid()
    VX.terrain(g, -64, -64, 64, 64, base=0, amp=5, flat=(0, 0, 18, 0), trees=0.012, seed=4,
               keep_clear=lambda x, y: abs(x) < 22 and -40 < y < 22)
    ground = dict(g.b)
    VX.build(g, "ground")
    f = VX.Grid()
    VX.fortress(f, 0, 0, 1, half=12, wall_h=5)
    t0, t1 = W_(39), 16.95
    layers = sorted({p[2] for p in f.b})
    allocc = dict(ground); allocc.update(f.b)
    n = len(layers)
    for i, z in enumerate(layers):
        keys = [p for p in f.b if p[2] == z]
        obs = VX.build(f, f"lay{z}", keys=keys, cull=allocc)
        tt = t0 + 0.15 + (t1 - t0 - 0.5) * i / n
        for ob in obs:
            for v in ob.data.vertices:
                v.co.z -= z
            ob.location = (0, 0, z)
            ob.scale = (1, 1, 0.001); ob.keyframe_insert("scale", frame=F(tt))
            ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(tt) - 1)
            ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(tt))
            ob.scale = (1, 1, 1); ob.keyframe_insert("scale", frame=F(tt) + 3)
        sfx(tt, "place", 0.5)
    sun, _ = VX.sky("day", 40, -60, haze=(70, 170))
    # the sun swings across: shadows sweep (time-lapse)
    sun.rotation_euler = (math.radians(70), 0, math.radians(-80)); sun.keyframe_insert("rotation_euler", frame=F(t0))
    sun.rotation_euler = (math.radians(40), 0, math.radians(60)); sun.keyframe_insert("rotation_euler", frame=F(t1))
    h = VX.Mob("hero", "hero", (3.5, -6.5, 1), yaw=200)
    for k in range(int((t1 - t0) / 0.3)):
        h.swing(t0 + k * 0.3, dur=0.25)
    cam = Cam(lens=24)
    cam.orbit(t0, t1, (0, 0, 3), 34, -40, 10, pitch=32, lens=24, steps=3, pitch1=24)
    sfx(t0, "rise", 0.5); sfx(t0, "sparkle", 0.5)


@V.shot(8, 16.95, END, "BOOM: the creeper blows the walkway apart, hero thrown, fade to black")
def s08():
    tb = 17.25
    cells = [(x, y, z) for x in range(-2, 4) for y in (GATE_Y, GATE_Y + 1, GATE_Y + 2) for z in range(3, WALK_Z)]
    base_world(edit=lambda g: blast(g, cells, tb, (CREEP[0], CREEP[1], WALK_Z - 0.5), push=7, up=6, seed=12, life=1.8))
    h = hero_at((0.5, GATE_Y + 1.5, WALK_Z), yaw=180)
    h.pose(16.95, armR=(-60, 0, 0), armL=(-30, 0, 0), head=(-5, 0, 0))
    h.at(tb, (0.5, GATE_Y + 1.5, WALK_Z), yaw=180)
    h.hurt(tb)
    for k in range(1, 7):     # flung out over the wall
        tt = 0.9 * k / 6
        h.at(tb + tt, (0.5 + 0.6 * tt, GATE_Y + 1.5 - 6.5 * tt, WALK_Z + 5 * tt - 6.5 * tt * tt), interp="LINEAR")
        h.root.rotation_euler[0] = math.radians(-120 * tt); h.root.keyframe_insert("rotation_euler", index=0, frame=F(tb + tt))
    h.pose(tb + 0.1, armR=(-170, 0, 20), armL=(-170, 0, -20), legR=(30, 0, 0), legL=(-30, 0, 0))
    c = VX.Mob("creeper", "creeper", CREEP, yaw=180, scale=1.12)
    c.fuse(16.95, tb, pulses=2)
    c.vanish(tb)
    horde(n=24, y_range=(-32, -15), x_range=(-12, 12), t_walk=(14, 21), seed=66)
    VX.puffs("boom", (CREEP[0], CREEP[1] - 0.5, WALK_Z + 0.8), tb, n=26, radius=4.5, life=1.3, size=1.3)
    VX.flash_light("boomL", (CREEP[0], CREEP[1] - 1, WALK_Z + 2), tb, energy=900000, dur=0.5)
    VX.debris("bd", (CREEP[0], CREEP[1], WALK_Z), "planks", n=18, t=tb, speed=8, up=7, seed=3)
    cam = Cam(lens=26)
    cam.key(16.95, (5.5, GATE_Y - 4.5, WALK_Z + 2.6), (0.5, GATE_Y + 2.0, WALK_Z + 1.2), lens=28)
    cam.key(tb, (5.0, GATE_Y - 4.2, WALK_Z + 2.4), (0.5, GATE_Y + 2.0, WALK_Z + 1.2), lens=30)
    cam.key(tb + 0.12, (5.4, GATE_Y - 5.4, WALK_Z + 2.8), (0.5, GATE_Y + 1.0, WALK_Z + 1.5), lens=22)
    cam.key(END, (6.5, GATE_Y - 8.5, WALK_Z + 1.5), (0.5, GATE_Y - 5, WALK_Z - 2), lens=24)
    shake(cam, tb, tb + 1.4, amp=0.09, seed=8)
    flash = fx.white_flash("wf", cam.ob, 0, 0)
    m = flash.data.materials[0]
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for tt, v in ((tb - 0.02, 0.0), (tb, 60.0), (tb + 0.25, 0.0)):
        b.inputs["Emission Strength"].default_value = v
        b.inputs["Emission Strength"].keyframe_insert("default_value", frame=F(tt))
        flash.hide_render = v == 0.0 and tt != tb - 0.02
    flash.hide_render = True; flash.keyframe_insert("hide_render", frame=F(tb) - 1)
    flash.hide_render = False; flash.keyframe_insert("hide_render", frame=F(tb))
    flash.hide_render = True; flash.keyframe_insert("hide_render", frame=F(tb + 0.25))
    sc = bpy.context.scene
    sc.view_settings.exposure = 0.0; sc.view_settings.keyframe_insert("exposure", frame=F(18.9))
    sc.view_settings.exposure = -9.0; sc.view_settings.keyframe_insert("exposure", frame=F(19.75))
    sfx(tb - 0.03, "boom", 1.4); sfx(tb + 0.05, "window", 0.6); sfx(tb + 0.4, "thud", 0.8)
