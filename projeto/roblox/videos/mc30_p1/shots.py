"""mc30_p1 - parte 1 do video longo "30 dias no Minecraft": abertura + dias 1-3 (voz pm_santa).
Shot times come from the narration (W_(i) = start of word i of audio/words.json)."""
import math, random
from shotkit import *
from rbx import voxel as VX, mcsets as MC
from mathutils import Vector

V = Video(__file__)
W_ = V.w
INTRO = dict(armor=3, xp=0.42, level=12)


def cutaway(g, sx, sy):
    """Take out the hut's +X wall (the camera sits in its place for the indoor shots)."""
    for y in range(sy + 1, sy + 3):
        for z in range(1, 4):
            g[sx + 4, y, z] = None


def intro_hud():
    hud(W_(10), W_(20) - 0.87, hearts=4.0, hearts1=3.5, food=2.0, food1=1.5, cross=True, **INTRO)
    hud(W_(20) - 0.87, W_(20), hearts=3.5, food=1.5, cross=True, **INTRO)
    hud(W_(20), W_(27), hearts=3.5, food=1.5, **INTRO)
    hud(W_(30), W_(39), hearts=3.5, food=1.5, **INTRO)


@V.shot(1, 0.0, W_(5), "Eu estava cercado por monstros: aerial over the besieged fortress")
def s01():
    MC.fortress_world()
    MC.horde(n=22, t_walk=(0, 4))
    MC.ring(n=26, t=(0, 4))
    h = MC.hero_at((0.5, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=0, cracked=True)
    h.pose(0, armR=(-30, 0, 0), armL=(10, 0, 0))
    h.pose(1.0, armR=(-60, 0, 10), armL=(-10, 0, 0))
    cam = Cam(lens=24)
    cam.key(0.0, (-24, -40, 26), (0, -6, 2), lens=22)
    cam.key(W_(5), (-9, -27, 11), (0.5, MC.GATE_Y - 2, 4), lens=26, ease="EASE_OUT")
    sfx(0.0, "zombie", 0.9); sfx(0.6, "wind", 0.6)


@V.shot(2, W_(5), W_(10), "Minha fortaleza estava sendo destruida: wall blocks blasted out")
def s02():
    hits = [(W_(6) + 0.05, (7, 9)), (W_(8), (3, 5)), (W_(9) + 0.1, (9, 11))]
    loose_sets = []

    def edit(g):
        for k, (t, (xa, xb)) in enumerate(hits):
            cells = [(x, MC.GATE_Y, z) for x in range(xa, xb + 1) for z in range(2, 5)]
            loose_sets.append(MC.blast(g, cells, t, (sum((xa, xb)) / 2 + 0.5, MC.GATE_Y + 3, 2.5), seed=k + 2))
    MC.fortress_world(edit=edit)
    MC.horde(n=16, y_range=(-24, -15), x_range=(-2, 14), t_walk=(W_(5) - 2, W_(10) + 2), seed=21)
    cam = Cam(lens=30)
    cam.key(W_(5), (19, -27, 3.0), (6, MC.GATE_Y, 3.5), lens=28)
    cam.key(W_(10), (14, -21, 2.2), (6, MC.GATE_Y, 3.8), lens=32, ease="EASE_OUT")
    for k, (t, (xa, xb)) in enumerate(hits):
        c = ((xa + xb) / 2 + 0.5, MC.GATE_Y - 0.2, 3.5)
        VX.puffs(f"pf{k}", c, t, n=10, radius=2.2, life=0.9, seed=k)
        VX.flash_light(f"fl{k}", (c[0], c[1] - 1.5, c[2]), t, energy=40000, dur=0.3)
        VX.debris(f"db{k}", c, "cobble", n=10, t=t, speed=5, up=5, seed=k + 9)
        MC.shake(cam, t, t + 0.45, amp=0.035, seed=k)
        sfx(t - 0.03, "boom", 0.8 - 0.1 * k)
    sfx(W_(5), "zombie", 0.8)


@V.shot(3, W_(10), W_(20), "POV: cracked sword, swinging at a zombie on the walkway; low hearts and food (HUD)")
def s03():
    intro_hud()
    MC.fortress_world()
    eye = Vector((-1.5, MC.GATE_Y + 1.5, MC.WALK_Z + 1.62))
    z1 = VX.Mob("zw", "zombie", (4.5, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=-90)
    z1.walk(W_(10), W_(13), (5.5, MC.GATE_Y + 1.5, MC.WALK_Z), (1.4, MC.GATE_Y + 1.5, MC.WALK_Z), rate=1.8, zombie=True)
    MC.horde(n=14, y_range=(-26, -15), x_range=(-6, 10), t_walk=(W_(10) - 2, W_(20) + 1), seed=33)
    cam = Cam(lens=22)
    look = Vector((4, MC.GATE_Y + 1.6, MC.WALK_Z + 1.2))
    cam.key(W_(10), tuple(eye), tuple(look), lens=22)
    cam.key(W_(13), tuple(eye + Vector((0.15, 0, -0.05))), tuple(look + Vector((-1, 0, 0.1))), lens=22)
    arm = MC.pov_arm(cam, cracked=True)
    hits = [W_(13) + 0.05, W_(14) + 0.1, W_(16) + 0.05]
    base = arm.rotation_euler.copy()
    for i, t in enumerate(hits):
        for tt, dx, dz in ((t - 0.12, 0, 0), (t - 0.05, 25, -10), (t + 0.08, -55, 35), (t + 0.3, 0, 0)):
            arm.rotation_euler = (base[0] + math.radians(dx), base[1], base[2] + math.radians(dz))
            arm.keyframe_insert("rotation_euler", frame=F(tt))
        z1.hurt(t + 0.06)
        p = Vector((1.4 + 0.8 * (i + 1), MC.GATE_Y + 1.5, MC.WALK_Z))
        z1.at(t + 0.06, tuple(p - Vector((0.8, 0, 0))), interp="LINEAR")
        z1.at(t + 0.28, tuple(p), interp="BEZIER")
        sfx(t, "whoosh", 0.6); sfx(t + 0.05, "thud", 0.9)
        VX.debris(f"sp{i}", (p.x - 0.4, p.y, MC.WALK_Z + 1.3), "iron_ore", n=5, t=t + 0.06, speed=2, up=2, size=0.08, seed=i)
        MC.shake(cam, t + 0.05, t + 0.3, amp=0.012, seed=i + 4)
    # look down at the empty hand, then back up ("pouquissima comida")
    cam.key(W_(17), tuple(eye + Vector((0.2, 0, -0.05))), tuple(look + Vector((-0.5, 0, 0))), lens=22)
    cam.key(W_(19) + 0.1, tuple(eye + Vector((0.1, 0, -0.1))), tuple(eye + Vector((2.5, -0.6, -1.6))), lens=24)
    cam.key(W_(20), tuple(eye + Vector((0.1, 0, -0.1))), tuple(eye + Vector((2.6, -0.8, -1.4))), lens=24)
    sfx(W_(18), "glitch", 0.5); sfx(W_(19), "buzzer", 0.35)


@V.shot(4, W_(20), W_(27), "Na minha frente, dezenas de zumbis: over the shoulder, the horde in front")
def s04():
    MC.fortress_world()
    h = MC.hero_at((0.5, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=0, cracked=True)
    h.pose(W_(20), armR=(-40, 0, 0), armL=(-15, 0, 0), head=(-18, 0, 0))
    h.pose(W_(24), armR=(-55, 0, 8), armL=(-15, 0, 0), head=(-24, 0, 8))
    MC.horde(n=46, y_range=(-40, -14), x_range=(-16, 17), t_walk=(W_(20) - 3, W_(27) + 1), seed=44)
    cam = Cam(lens=28)
    cam.key(W_(20), (2.0, MC.GATE_Y + 3.4, MC.WALK_Z + 2.9), (-1.5, -26, 1.5), lens=24)
    cam.key(W_(27), (1.6, MC.GATE_Y + 2.7, MC.WALK_Z + 2.5), (-1.0, -23, 1.5), lens=27, ease="EASE_IN_OUT")
    sfx(W_(20), "zombie", 1.0); sfx(W_(23), "crowd", 0.6)


@V.shot(5, W_(27), W_(30), "invadir minha base: zombies hammering the gate, low angle")
def s05():
    gate_x = (-1, 1)
    MC.fortress_world()
    rnd = random.Random(9)
    ms = []
    for i in range(9):
        x = rnd.uniform(-2.2, 2.6); y = MC.GATE_Y - 0.9 - (i // 4) * 0.9 - rnd.uniform(0, 0.4)
        m = VX.Mob(f"gz{i}", "zombie", (x, y, 1), yaw=180 + rnd.uniform(-12, 12))
        MC.pound(m, W_(27) - 0.1 * i, W_(30) + 0.3, rate=2.6 + rnd.random())
        ms.append(m)
    MC.horde(n=20, y_range=(-30, -16), x_range=(-10, 10), t_walk=(W_(27) - 2, W_(30) + 1), seed=55)
    h = MC.hero_at((0.5, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=0, cracked=True)
    h.pose(W_(27), head=(-35, 0, 0), armR=(-30, 0, 0))
    cam = Cam(lens=20)
    cam.key(W_(27), (3.2, MC.GATE_Y - 9.5, 1.7), (0.3, MC.GATE_Y, 3.0), lens=22)
    cam.key(W_(30), (2.2, MC.GATE_Y - 8.0, 1.5), (0.4, MC.GATE_Y, 6.2), lens=22, ease="EASE_IN_OUT")
    for k, t in enumerate((W_(27) + 0.2, W_(28) + 0.05, W_(29) + 0.1)):
        VX.debris(f"gd{k}", (rnd.uniform(-1, 1) + 0.5, MC.GATE_Y - 0.4, 1.5 + k * 0.5), "dark_planks", n=6, t=t,
                  speed=3, up=3, size=0.14, seed=k)
        MC.shake(cam, t, t + 0.25, amp=0.015, seed=k)
        sfx(t, "hammer", 0.7)




@V.shot(6, W_(30), W_(39), "Atras de mim, um Creeper: whip around to the creeper right behind him, fuse")
def s06():
    MC.fortress_world()
    h = MC.hero_at((0.5, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=0, cracked=True)
    h.pose(W_(30), head=(-10, 0, 0), armR=(-35, 0, 0))
    h.pose(W_(32), head=(0, 0, 70), armR=(-35, 0, 0))
    h.pose(W_(34), head=(0, 0, 150), armR=(-50, 0, 0), armL=(-20, 0, 0))
    h.at(W_(34), yaw=0); h.at(W_(34) + 0.35, yaw=180)
    h.pose(W_(34) + 0.35, head=(0, 0, 0))
    c = VX.Mob("creeper", "creeper", MC.CREEP, yaw=180)
    c.at(W_(30), MC.CREEP)
    c.fuse(W_(36), W_(39) + 0.5, pulses=5)
    MC.horde(n=24, y_range=(-32, -15), x_range=(-12, 12), t_walk=(W_(30) - 2, W_(39) + 1), seed=66)
    cam = Cam(lens=30)
    front = (1.6, MC.GATE_Y - 3.0, MC.WALK_Z + 1.9)
    cam.key(W_(30), front, (0.5, MC.GATE_Y + 1.5, MC.WALK_Z + 1.5), lens=34)
    cam.key(W_(33), (1.3, MC.GATE_Y - 2.4, MC.WALK_Z + 1.8), (0.5, MC.GATE_Y + 1.5, MC.WALK_Z + 1.55), lens=34)
    # whip over his shoulder to the creeper
    cam.key(W_(34) + 0.15, (-1.6, MC.GATE_Y + 0.2, MC.WALK_Z + 2.4), (0.5, MC.GATE_Y + 2.5, MC.WALK_Z + 1.2), lens=26, ease="EASE_IN_OUT")
    cam.key(W_(39), (-1.0, MC.GATE_Y + 0.6, MC.WALK_Z + 1.9), (0.5, MC.GATE_Y + 2.5, MC.WALK_Z + 1.25), lens=30)
    sfx(W_(34) - 0.05, "whoosh", 0.9); sfx(W_(34) + 0.15, "rise", 0.6)
    sfx(W_(36) - 0.05, "hiss", 1.0)


@V.shot(7, W_(39), W_(46), "Eu tinha construido tudo aquilo do zero: daylight timelapse, the fortress rises block by block")
def s07():
    g = VX.Grid()
    VX.terrain(g, -64, -64, 64, 64, base=0, amp=5, flat=(0, 0, 18, 0), trees=0.012, seed=4,
               keep_clear=lambda x, y: abs(x) < 22 and -40 < y < 22)
    ground = dict(g.b)
    VX.build(g, "ground")
    f = VX.Grid()
    VX.fortress(f, 0, 0, 1, half=12, wall_h=5)
    t0, t1 = W_(39), W_(46)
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




# ================================================================ montage: "Havia enfrentado criaturas ..."
@V.shot(8, W_(46), W_(49), "Havia enfrentado criaturas: night field, hero cuts down a spider and a zombie")
def s08():
    t0, t1 = W_(46), W_(49)
    g, H, ex = MC.overworld(bounds=(-30, -30, 30, 30), mode="night", sun=(35, 40), tufts=True)
    h = MC.hero_at((0, 0, 1), yaw=180, tier="iron")
    sp = VX.Mob("spider", "spider", (0, 2.6, 1), yaw=180)
    zb = VX.Mob("zomb", "zombie", (1.8, 3.2, 1), yaw=200)
    zb.walk(t0, t1, (2.4, 4.5, 1), (1.4, 2.4, 1), rate=1.8, zombie=True)
    ta, tb = t0 + 0.35, t0 + 1.25
    h.swing(ta, big=True); h.swing(tb, big=True)
    h.at(t0, yaw=180); h.at(tb - 0.1, yaw=200)
    sp.hurt(ta + 0.05); sp.at(ta + 0.05, (0, 2.6, 1)); sp.at(ta + 0.3, (0, 3.6, 1.3)); sp.at(ta + 0.6, (0, 3.9, 1))
    zb.hurt(tb + 0.05)
    for i, t in enumerate((ta, tb)):
        VX.debris(f"hit{i}", (0.6 * i, 2.8 + 0.4 * i, 1.6), "wool", n=5, t=t + 0.05, speed=2, up=2, size=0.08, seed=i)
        sfx(t, "whoosh", 0.7); sfx(t + 0.05, "thud", 0.9)
    VX.torch("ft", (-2.5, 1.5, 1.6), energy=260)
    cam = Cam(lens=26)
    cam.key(t0, (4.5, -4.5, 2.4), (0.5, 2.0, 1.4), lens=26)
    cam.key(t1, (3.2, -3.6, 1.6), (0.7, 2.3, 1.3), lens=30, ease="EASE_OUT")
    MC.shake(cam, tb + 0.05, tb + 0.3, amp=0.02)


@V.shot(9, W_(49), W_(51), "explorado cavernas: torchlit cave, lava pool, ore veins")
def s09():
    t0, t1 = W_(49), W_(51)
    g = VX.Grid()
    floor, spots = MC.cavern(g, (0, 0, 0), size=(36, 30, 16), seed=5)
    VX.build(g, "cave")
    VX.sky("cave", 30, 0, haze=(18, 70))
    F = lambda x, y: floor.get((x, y), 0) + 1
    fz = F(-6, -3)
    tor = [(-9, -6, F(-9, -6) + 1.2), (-3, 2, F(-3, 2) + 1.5), (0, -7, F(0, -7) + 1.5)]
    MC.cave_lights(spots, floor, (0, 0, 0), energy=0.9, torches=tor)
    light("cavekey", "POINT", (-8, -5, fz + 3.5), energy=400, color=(1, 0.7, 0.4), size=1.5)
    light("cavefill2", "AREA", (-2, -3, fz + 9), energy=500, color=(0.5, 0.6, 1.0), size=16)
    h = MC.hero_at((-9, -3, F(-9, -3)), yaw=-90, tool="pick", tier="iron")
    h.walk(t0, t1, (-9, -3, F(-9, -3)), (-5, -2.5, F(-5, -3)), rate=2.2)
    cam = Cam(lens=20)
    cam.key(t0, (-13, -6, F(-13, -6) + 2.0), (0, -2, fz + 1.5), lens=20)
    cam.key(t1, (-12, -7, F(-12, -7) + 1.8), (3, -1, fz + 1.8), lens=22)
    sfx(t0, "wind", 0.4)


@V.shot(10, W_(51), W_(55), "viajado para outras dimensoes: walks into the nether portal, purple swirl, flash")
def s10():
    t0, t1 = W_(51), W_(55)
    g, H, ex = MC.overworld(bounds=(-24, -24, 24, 24), mode="night", sun=(30, 60), tufts=True)
    pc = MC.nether_portal(g, -2, 4, 1)
    VX.build(g, "portalframe")
    light("plight", "POINT", (pc[0], pc[1] - 1.5, pc[2]), energy=1800, color=(0.6, 0.25, 1.0), size=2)
    h = MC.hero_at((0.5, -3, 1), yaw=0, tier="iron")
    h.walk(t0, t1 - 0.3, (0.5, -3, 1), (0.5, 4.2, 1), rate=2.0)
    cam = Cam(lens=24)
    cam.key(t0, (2.2, -8, 2.4), (0.3, 3, 2.4), lens=24)
    cam.key(t1, (0.6, 1.5, 2.6), (0.5, 6, 2.8), lens=20, ease="EASE_IN")
    MC.white_flash(cam, t1 - 0.25, peak=30, dur=0.25)
    sfx(t0 + 0.2, "rise", 0.7); sfx(t1 - 0.3, "glitch", 0.6)


@V.shot(11, W_(55), W_(61), "e ate derrotado o Ender Dragon: the End, crystals, dragon swoops and falls")
def s11():
    t0, t1 = W_(55), W_(61)
    g = VX.Grid()
    H, tops = MC.end_island(g)
    VX.build(g, "end")
    VX.sky("end", 60, 0, haze=(60, 220))
    MC.end_lights()
    for i, p in enumerate(tops):
        MC.crystal(f"cr{i}", p, t0, t1)
    d = MC.Dragon("dragon", (30, 10, 26), yaw=110, scale=1.3)
    d.path([(t0, (28, 6, 24), 120), (t0 + 2.2, (4, -6, 12), 150), (t1, (-22, -10, 18), 110)])
    d.flap(t0, t1, rate=1.1); d.sway(t0, t1)
    d.roar(t0 + 1.6)
    hz = H.get((2, -16), 0) + 1
    h = MC.hero_at((2, -16, hz), yaw=200, tier="diamond")
    h.swing(t0 + 2.0, big=True); h.swing(t0 + 2.5, big=True)
    cam = Cam(lens=22)
    cam.key(t0, (10, -26, hz + 2.5), (12, 4, 20), lens=20)
    cam.key(t0 + 2.2, (8, -24, hz + 2.0), (3, -6, 12), lens=22)
    cam.key(t1, (8, -25, hz + 3), (-14, -8, 16), lens=22)
    MC.shake(cam, t0 + 2.1, t0 + 2.8, amp=0.03)
    sfx(t0 + 2.0, "whoosh", 0.8); sfx(t0 + 2.05, "thud", 1.0); sfx(t0 + 2.5, "thud", 1.0)


@V.shot(12, W_(61), W_(71) + 0.2, "Mas agora... perder absolutamente tudo: creeper fuse at the fortress, BOOM, white, black")
def s12():
    t0, t1 = W_(61), W_(71) + 0.2
    tb = W_(70) + 0.15
    cells = [(x, y, z) for x in range(-2, 4) for y in (MC.GATE_Y, MC.GATE_Y + 1, MC.GATE_Y + 2) for z in range(3, MC.WALK_Z)]
    MC.fortress_world(edit=lambda g: MC.blast(g, cells, tb, (MC.CREEP[0], MC.CREEP[1], MC.WALK_Z - 0.5), push=7, up=6, seed=12, life=1.8))
    h = MC.hero_at((0.5, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=180, cracked=True)
    h.pose(t0, armR=(-60, 0, 0), armL=(-30, 0, 0), head=(-5, 0, 0))
    h.pose(tb - 0.6, armR=(-80, 0, 0), armL=(-60, 0, 0), head=(-10, 0, 0))
    h.at(tb, (0.5, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=180)
    h.hurt(tb)
    for k in range(1, 7):
        tt = 0.9 * k / 6
        h.at(tb + tt, (0.5 + 0.6 * tt, MC.GATE_Y + 1.5 - 6.5 * tt, MC.WALK_Z + 5 * tt - 6.5 * tt * tt), interp="LINEAR")
    h.pose(tb + 0.1, armR=(-170, 0, 20), armL=(-170, 0, -20), legR=(30, 0, 0), legL=(-30, 0, 0))
    c = VX.Mob("creeper", "creeper", MC.CREEP, yaw=180, scale=1.12)
    c.walk(t0, t0 + 1.0, (0.5, MC.GATE_Y + 4.2, MC.WALK_Z), MC.CREEP, rate=1.6)
    c.fuse(t0 + 1.2, tb, pulses=5)
    c.vanish(tb)
    MC.horde(n=24, y_range=(-32, -15), x_range=(-12, 12), t_walk=(t0 - 2, t1 + 1), seed=66)
    VX.puffs("boom", (MC.CREEP[0], MC.CREEP[1] - 0.5, MC.WALK_Z + 0.8), tb, n=26, radius=4.5, life=1.3, size=1.3)
    VX.flash_light("boomL", (MC.CREEP[0], MC.CREEP[1] - 1, MC.WALK_Z + 2), tb, energy=900000, dur=0.5)
    VX.debris("bd", (MC.CREEP[0], MC.CREEP[1], MC.WALK_Z), "planks", n=18, t=tb, speed=8, up=7, seed=3)
    cam = Cam(lens=26)
    cam.key(t0, (-1.2, MC.GATE_Y + 0.4, MC.WALK_Z + 1.9), (0.5, MC.GATE_Y + 2.5, MC.WALK_Z + 1.2), lens=26)
    cam.key(tb - 0.05, (-0.6, MC.GATE_Y + 0.9, MC.WALK_Z + 1.7), (0.5, MC.GATE_Y + 2.5, MC.WALK_Z + 1.3), lens=32)
    cam.key(tb + 0.15, (5.4, MC.GATE_Y - 5.4, MC.WALK_Z + 2.8), (0.5, MC.GATE_Y + 1.0, MC.WALK_Z + 1.5), lens=22)
    cam.key(t1, (6.5, MC.GATE_Y - 8.5, MC.WALK_Z + 1.5), (0.5, MC.GATE_Y - 5, MC.WALK_Z - 2), lens=24)
    MC.shake(cam, tb, tb + 1.2, amp=0.09, seed=8)
    MC.white_flash(cam, tb, peak=80, dur=0.45)
    MC.fade(t1 - 0.55, t1 - 0.05, 0.0, -9.0)
    hud(t0, tb, hearts=3.5, food=1.5, **INTRO)
    hud(tb, t1 - 0.4, hearts=0.5, food=1.0, armor=1, xp=0.42, level=12, hurt_at=tb)
    sfx(tb - 0.03, "boom", 1.5); sfx(tb + 0.05, "window", 0.6); sfx(tb + 0.4, "thud", 0.8)


@V.shot(13, W_(71) + 0.2, W_(88), "E o pior... quando comecei minha jornada: from black, dawn clouds, tilt down to an empty meadow")
def s13():
    t0, t1 = W_(71) + 0.2, W_(88)
    g, H, ex = MC.overworld(bounds=(-45, -40, 45, 45), mode="dawn", sun=(6, -70), animals=6, t_anim=(t0, t1))
    h = MC.hero_at((0.5, 0.5, 1.12), yaw=0, sword=False)
    h.root.rotation_euler = (math.radians(-90), 0, 0)
    cam = Cam(lens=24)
    cam.key(t0, (-6, -22, 30), (-30, -80, 50), lens=24)
    cam.key(t0 + 2.2, (-6, -22, 26), (-14, -60, 22), lens=24)
    cam.key(t1, (-3, -10, 6), (0.5, 1.0, 1), lens=28, ease="EASE_IN_OUT")
    MC.fade(t0, t0 + 1.6, -9.0, 0.0)
    sfx(t0 + 0.4, "wind", 0.7); sfx(t0 + 2.4, "sparkle", 0.4)


@V.shot(14, W_(88), W_(96), "Tudo comecou quando acordei: close on the hero waking up on the grass")
def s14():
    t0, t1 = W_(88), W_(96)
    g, H, ex = MC.overworld(bounds=(-30, -30, 30, 30), mode="dawn", sun=(8, -70), animals=4, t_anim=(t0, t1))
    h = MC.hero_at((0.5, 0.5, 1.12), yaw=0, sword=False)
    R = h.root
    R.rotation_euler = (math.radians(-90), 0, 0); R.keyframe_insert("rotation_euler", frame=F(t0 + 1.6))
    R.location = (0.5, 0.5, 1.12); R.keyframe_insert("location", frame=F(t0 + 1.6))
    R.rotation_euler = (0, 0, 0); R.keyframe_insert("rotation_euler", frame=F(t0 + 2.4))
    R.location = (0.5, 0.5, 1.0); R.keyframe_insert("location", frame=F(t0 + 2.4))
    h.pose(t0, head=(10, 0, 0))
    h.pose(t0 + 1.0, head=(10, 0, 30)); h.pose(t0 + 1.5, head=(10, 0, -30))
    h.pose(t0 + 2.6, head=(0, 0, 0), armR=(-20, 0, 0), armL=(-20, 0, 0))
    h.pose(t0 + 3.4, head=(-5, 0, 45)); h.pose(t0 + 4.4, head=(-5, 0, -45)); h.pose(t1, head=(0, 0, 0))
    cam = Cam(lens=30)
    cam.key(t0, (0.5, -0.6, 3.6), (0.5, 0.8, 1.2), lens=30)
    cam.key(t0 + 1.6, (0.4, -1.8, 2.8), (0.5, 0.6, 1.3), lens=30)
    cam.key(t1, (2.4, -4.2, 2.0), (0.5, 0.5, 1.7), lens=32, ease="EASE_IN_OUT")
    sfx(t0 + 1.7, "whoosh", 0.4)


@V.shot(15, W_(96), W_(98), "praticamente tudo: a creeper peeks out from behind a tree")
def s15():
    t0, t1 = W_(96), W_(98)
    g, H, ex = MC.overworld(bounds=(-20, -24, 20, 20), mode="dawn", sun=(8, -70), tree_density=0.0,
                            edit=lambda g, H: VX.tree(g, 2, 4, MC.ground_z(H, 2, 4), random.Random(3)))
    z = MC.ground_z(H, 3, 5)
    c = VX.Mob("creep", "creeper", (3.9, 4.8, z), yaw=200)
    c.at(t0, (3.9, 4.8, z)); c.at(t0 + 0.6, (2.9, 4.4, z))
    c.rot(t0, "head", 0, 0, 0); c.rot(t0 + 0.8, "head", 0, 0, -25)
    cam = Cam(lens=40)
    cam.key(t0, (0.5, -2, z + 1.2), (2.6, 4.5, z + 1.0), lens=36)
    cam.key(t1, (0.6, -1.4, z + 1.2), (2.8, 4.5, z + 1.0), lens=42)
    sfx(t0 + 0.2, "hiss", 0.6)


@V.shot(16, W_(98), W_(101), "queria me matar: zombie and spider stare out of the bushes, red eyes")
def s16():
    t0, t1 = W_(98), W_(101)
    g, H, ex = MC.overworld(bounds=(-20, -20, 20, 24), mode="night", sun=(20, 60), tree_density=0.08)
    z = MC.ground_z(H, 0, 4)
    zb = VX.Mob("zb", "zombie", (-0.8, 4.5, z), yaw=180)
    zb.walk(t0, t1, (-0.8, 5.0, z), (-0.8, 3.6, z), rate=1.6, zombie=True)
    sp = VX.Mob("sp", "spider", (1.6, 3.8, MC.ground_z(H, 1.6, 3.8)), yaw=190)
    sp.walk(t0, t1, (1.8, 4.6, MC.ground_z(H, 1.8, 4.6)), (1.4, 3.2, MC.ground_z(H, 1.4, 3.2)), rate=3)
    light("eyes", "POINT", (0.4, 2.0, z + 1.2), energy=60, color=(1, 0.3, 0.2), size=0.5)
    cam = Cam(lens=30)
    cam.key(t0, (0.4, -3.2, z + 1.3), (0.4, 4, z + 1.0), lens=28)
    cam.key(t1, (0.4, -2.2, z + 1.2), (0.4, 4, z + 1.0), lens=34)
    sfx(t0, "zombie", 0.9)


# ================================================================ DIA 1
@V.shot(17, W_(101), W_(103), "DIA 1 title over a sunrise flyover")
def s17():
    t0, t1 = W_(101), W_(103)
    g, H, ex = MC.overworld(bounds=(-55, -40, 50, 60), mode="dawn", sun=(10, -60), animals=6, t_anim=(t0, t1))
    MC.hero_at((0.5, 0.5, 1), yaw=20, sword=False)
    cam = Cam(lens=22)
    cam.key(t0, (-20, -34, 22), (0, 10, 4), lens=22)
    cam.key(t1, (-12, -30, 18), (4, 10, 4), lens=22)
    hud(t0 + 0.1, t1, title="DIA 1")
    sfx(t0, "rise", 0.8); sfx(t0 + 0.12, "thud", 0.6)


@V.shot(18, W_(103), W_(115), "Quando abri os olhos: POV, eyes open from black, look around the block world")
def s18():
    t0, t1 = W_(103), W_(115)
    g, H, ex = MC.overworld(bounds=(-45, -35, 45, 50), mode="day", sun=(25, -60), animals=8, t_anim=(t0, t1))
    eye = Vector((0.5, 0.5, 1 + 1.62))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), tuple(eye + Vector((0, 10, 6))), lens=24)
    cam.key(t0 + 1.2, tuple(eye), tuple(eye + Vector((0, 10, 1))), lens=24)
    cam.key(t0 + 3.0, tuple(eye), tuple(eye + Vector((-10, 6, 0))), lens=24)
    cam.key(t0 + 4.8, tuple(eye), tuple(eye + Vector((8, 8, 0.5))), lens=24)
    cam.key(t1, tuple(eye + Vector((0, 0.4, 0))), tuple(eye + Vector((3, 10, 0))), lens=24)
    vs = bpy.context.scene.view_settings
    for tt, ev in ((t0, -9), (t0 + 0.25, -2), (t0 + 0.4, -9), (t0 + 0.8, 0)):     # blink open
        vs.exposure = ev; vs.keyframe_insert("exposure", frame=F(tt))
    hud(t0 + 0.8, t1, hearts=10, food=10, xp=0.0, level=0, cross=True)
    sfx(t0 + 0.8, "wind", 0.5)


@V.shot(19, W_(115), W_(120), "Tudo era feito de blocos: macro glide over grass blocks, a block pops out")
def s19():
    t0, t1 = W_(115), W_(120)
    g, H, ex = MC.overworld(bounds=(-20, -20, 20, 25), mode="day", sun=(30, -50), tufts=True)
    p = (2, 3, H[(2, 3)])
    MC.mine_block("b0", g, p, t0 + 0.4, t0 + 0.9, drop=True)
    VX.build(g, "world2")
    cam = Cam(lens=30)
    cam.key(t0, (-1.5, -0.5, 1.5), (2.5, 3.5, 0.6), lens=28, focus=(2.5, 3.5, 0.5), fstop=2.0)
    cam.key(t1, (0.0, 0.6, 1.3), (2.5, 3.5, 0.6), lens=34, focus=(2.5, 3.5, 0.5), fstop=2.0)


@V.shot(20, W_(120), W_(124), "As arvores eram quadradas: low angle up a blocky tree")
def s20():
    t0, t1 = W_(120), W_(124)
    g, H, ex = MC.overworld(bounds=(-20, -20, 20, 25), mode="day", sun=(40, -40), tree_density=0.0,
                            edit=lambda g, H: [VX.tree(g, x, y, H[(x, y)] + 1, random.Random(x)) for x, y in ((3, 6), (-5, 10), (8, 12))])
    z = H[(3, 6)] + 1
    cam = Cam(lens=18)
    cam.key(t0, (0.0, 1.0, z + 0.4), (3.5, 6.5, z + 6), lens=18)
    cam.key(t1, (-1.0, 0.0, z + 0.7), (3.5, 6.5, z + 6.5), lens=20)


@V.shot(21, W_(124), W_(128), "os animais pareciam brinquedos: pig, cow and sheep grazing up close")
def s21():
    t0, t1 = W_(124), W_(128)
    g, H, ex = MC.overworld(bounds=(-20, -20, 20, 20), mode="day", sun=(35, -30), tree_density=0.01)
    ms = []
    for i, (k, p, yw) in enumerate((("pig", (-1.5, 2, 1), 160), ("cow", (1.2, 4, 1), 210), ("sheep", (3.6, 2.6, 1), 230),
                                    ("sheep", (-3.5, 5, 1), 140), ("pig", (5.5, 6, 1), 250))):
        m = VX.Mob(f"a{i}", k, p, yaw=yw)
        MC.graze(m, t0, t1, seed=i)
        ms.append(m)
    ms[0].walk(t0, t0 + 1.6, (-1.5, 2, 1), (-0.7, 1.3, 1), rate=2.4)
    cam = Cam(lens=30)
    cam.key(t0, (-3.5, -3.5, 1.4), (0.5, 3, 1.0), lens=28)
    cam.key(t1, (0.5, -3.8, 1.3), (1.5, 3, 1.0), lens=30)
    sfx(t0 + 0.3, "crowd", 0.15)


@V.shot(22, W_(128), W_(135), "ate as montanhas tinham formatos estranhos: wide over the stepped mountains")
def s22():
    t0, t1 = W_(128), W_(135)
    g, H, ex = MC.overworld(bounds=(-100, -10, -10, 85), mode="day", sun=(30, -110), tufts=False, haze=(80, 260))
    cam = Cam(lens=26)
    cam.key(t0, (-18, -6, 10), (-70, 40, 20), lens=26)
    cam.key(t1, (-22, -2, 13), (-58, 66, 18), lens=28)
    sfx(t0, "wind", 0.6)


@V.shot(23, W_(135), W_(139), "Eu estava no Minecraft!: hero throws his arms up, fast orbit")
def s23():
    t0, t1 = W_(135), W_(139)
    g, H, ex = MC.overworld(bounds=(-30, -30, 30, 30), mode="day", sun=(35, -40), animals=4, t_anim=(t0, t1))
    h = MC.hero_at((0.5, 0.5, 1), yaw=0, sword=False)
    h.pose(t0, armR=(0, 0, 0), armL=(0, 0, 0))
    h.pose(t0 + 0.25, armR=(-175, 0, 15), armL=(-175, 0, -15), head=(-15, 0, 0))
    h.at(t0, (0.5, 0.5, 1)); h.at(t0 + 0.25, (0.5, 0.5, 1.6)); h.at(t0 + 0.5, (0.5, 0.5, 1))
    h.at(t0 + 0.75, (0.5, 0.5, 1.5)); h.at(t0 + 1.0, (0.5, 0.5, 1))
    h.pose(t1, armR=(-160, 0, 20), armL=(-160, 0, -20), head=(-10, 0, 0))
    cam = Cam(lens=24)
    cam.orbit(t0, t1, (0.5, 0.5, 1.4), 4.5, -30, 60, pitch=-6, lens=22, steps=4, pitch1=4)
    cam.crash(t0, 30, 20, dur=0.15)
    sfx(t0, "sparkle", 0.7); sfx(t0 + 0.05, "whoosh", 0.6)


@V.shot(24, W_(139), W_(149), "Mas havia um pequeno problema: he looks at his empty hands, HUD with nothing")
def s24():
    t0, t1 = W_(139), W_(149)
    g, H, ex = MC.overworld(bounds=(-30, -30, 30, 30), mode="day", sun=(35, -40), animals=4, t_anim=(t0, t1))
    h = MC.hero_at((0.5, 0.5, 1), yaw=0, sword=False)
    h.pose(t0, armR=(-20, 0, 0), armL=(-20, 0, 0), head=(0, 0, 0))
    h.pose(t0 + 1.6, armR=(-70, 0, 10), armL=(-70, 0, -10), head=(30, 0, 0))     # looks at hands
    h.pose(t0 + 3.0, armR=(-70, 0, 10), armL=(-70, 0, -10), head=(30, 0, 0))
    h.pose(t0 + 3.6, armR=(-40, 0, 40), armL=(-40, 0, -40), head=(-5, 0, 0))    # shrug
    h.pose(t1, armR=(-35, 0, 45), armL=(-35, 0, -45), head=(-5, 0, 10))
    cam = Cam(lens=30)
    cam.key(t0, (2.2, -4.5, 2.4), (0.5, 0.5, 1.6), lens=28)
    cam.key(t1, (1.2, -2.6, 2.0), (0.5, 0.5, 1.6), lens=34, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=10, food=10, xp=0.0, level=0)
    sfx(t0 + 3.6, "buzzer", 0.3)


@V.shot(25, W_(149), W_(158), "Sem ferramentas, sem comida e muito menos uma casa: crane up, he is tiny and alone")
def s25():
    t0, t1 = W_(149), W_(158)
    g, H, ex = MC.overworld(bounds=(-50, -45, 50, 50), mode="day", sun=(30, -50), animals=6, t_anim=(t0, t1))
    h = MC.hero_at((0.5, 0.5, 1), yaw=0, sword=False)
    MC.idle(h, t0, t1)
    cam = Cam(lens=26)
    cam.key(t0, (0.5, -4, 2.2), (0.5, 0.5, 1.6), lens=26)
    cam.key(t1, (6, -14, 26), (0.5, 0.5, 1), lens=26, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.7)


@V.shot(26, W_(158), W_(164), "Minha primeira preocupacao era conseguir madeira: walks up to a tree, looks up")
def s26():
    t0, t1 = W_(158), W_(164)
    def ed(g, H):
        VX.tree(g, 4, 6, H[(4, 6)] + 1, random.Random(11))
    g, H, ex = MC.overworld(bounds=(-30, -30, 30, 30), mode="day", sun=(30, -50), tree_density=0.01, edit=ed)
    z = H[(4, 6)] + 1
    h = MC.hero_at((0.5, 0.5, 1), yaw=0, sword=False)
    h.walk(t0, t1 - 1.2, (0.5, 0.5, 1), (4.5, 5.0, z), rate=2.0)
    h.pose(t1 - 1.0, head=(-35, 0, 0)); h.pose(t1, head=(-40, 0, 0))
    cam = Cam(lens=26)
    cam.key(t0, (-3, -4, 2.4), (1.5, 2.5, 1.8), lens=26)
    cam.key(t1, (2.5, 1.0, 1.6), (4.5, 6.5, z + 4), lens=22, ease="EASE_IN_OUT")


@V.shot(27, W_(164), W_(169), "Comecei derrubando algumas arvores: POV punching logs, they break and drop")
def s27():
    t0, t1 = W_(164), W_(169)
    g = None
    def ed(g, H):
        VX.tree(g, 4, 6, H[(4, 6)] + 1, random.Random(11))
    g, H, ex = MC.overworld(bounds=(-30, -30, 30, 30), mode="day", sun=(30, -50), tree_density=0.01, edit=ed, build=False)
    z = H[(4, 6)] + 1
    MC.mine_block("log0", g, (4, 6, z), t0 + 0.1, t0 + 1.5)
    MC.mine_block("log1", g, (4, 6, z + 1), t0 + 1.8, t0 + 3.1)
    VX.build(g, "world")
    eye = Vector((4.5, 4.4, z + 1.62))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (4.5, 6.5, z + 0.6), lens=24)
    cam.key(t0 + 1.7, tuple(eye), (4.5, 6.5, z + 1.4), lens=24)
    cam.key(t1, tuple(eye), (4.5, 6.5, z + 1.6), lens=24)
    grip = MC.pov_arm(cam, what=None)
    MC.swing_pov(grip, [t0 + 0.2 + 0.22 * i for i in range(6)] + [t0 + 1.9 + 0.22 * i for i in range(6)], sound=False)
    hud(t0, t1, hearts=10, food=9.5, xp=0.05, level=0, cross=True)


@V.shot(28, W_(169), W_(173), "e fabricando minhas primeiras ferramentas: crafting table pops, a wooden pickaxe appears")
def s28():
    t0, t1 = W_(169), W_(173)
    g, H, ex = MC.overworld(bounds=(-25, -25, 25, 25), mode="day", sun=(30, -50), tree_density=0.01)
    ct = VX.cube("ctable", "crafting", (1.5, 2.5, 1.5))
    MC.pop_in(ct, t0 + 0.2)
    h = MC.hero_at((0.5, 0.5, 1), yaw=-20, sword=False)
    pk = VX.item("pick_w", "pick", tier="wood")
    h.hold(pk)
    pk.hide_render = True; pk.keyframe_insert("hide_render", frame=F(t0 + 1.4) - 1)
    pk.hide_render = False; pk.keyframe_insert("hide_render", frame=F(t0 + 1.4))
    h.pose(t0, armR=(-30, 0, 0)); h.pose(t0 + 1.4, armR=(-110, 0, 0), head=(-10, 0, 0)); h.pose(t1, armR=(-120, 0, 10))
    VX.puffs("spark", (0.3, 0.2, 2.6), t0 + 1.4, n=8, radius=0.8, life=0.6, size=0.18, color=(1, 0.95, 0.6))
    cam = Cam(lens=30)
    cam.key(t0, (-1.6, -3.4, 2.4), (1.0, 1.6, 1.6), lens=30)
    cam.key(t1, (-1.0, -2.6, 2.2), (0.6, 0.8, 2.0), lens=34)
    sfx(t0 + 0.2, "place", 0.8); sfx(t0 + 1.4, "sparkle", 0.8)


@V.shot(29, W_(173), W_(178), "Depois de conseguir algumas pedras: POV mining stone with the wooden pick")
def s29():
    t0, t1 = W_(173), W_(178)
    def ed(g, H):
        for x in range(-2, 6):
            for y in range(4, 7):
                for zz in range(1, 4):
                    g[x, y, zz] = "stone" if (x + zz) % 5 else "cobble"
        g[2, 4, 2] = "coal_ore"
    g, H, ex = MC.overworld(bounds=(-25, -25, 25, 25), mode="day", sun=(25, -40), tree_density=0.01, edit=ed, build=False)
    MC.mine_block("st0", g, (1, 4, 1), t0 + 0.1, t0 + 1.4)
    MC.mine_block("st1", g, (2, 4, 1), t0 + 1.7, t0 + 2.9)
    MC.mine_block("st2", g, (1, 4, 2), t0 + 3.1, t0 + 4.2)
    VX.build(g, "world")
    eye = Vector((1.8, 2.2, 1 + 1.62))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (1.5, 4.5, 1.5), lens=24)
    cam.key(t0 + 1.6, tuple(eye), (2.5, 4.5, 1.5), lens=24)
    cam.key(t1, tuple(eye), (1.5, 4.5, 2.5), lens=24)
    grip = MC.pov_arm(cam, what="pick", tier="wood")
    MC.swing_pov(grip, [t0 + 0.2 + 0.24 * i for i in range(17)], sound=False)
    hud(t0, t1, hearts=10, food=9, xp=0.12, level=0, cross=True)


@V.shot(30, W_(178), W_(184), "preparei uma picareta e uma espada: hero raises a stone sword, sparkle, orbit")
def s30():
    t0, t1 = W_(178), W_(184)
    g, H, ex = MC.overworld(bounds=(-25, -25, 25, 25), mode="day", sun=(22, -40), tree_density=0.012)
    h = MC.hero_at((0.5, 0.5, 1), yaw=0, tool="sword", tier="stone")
    h.pose(t0, armR=(-40, 0, 0))
    h.pose(t0 + 0.4, armR=(-170, 0, 10), head=(-15, 0, 0))
    h.swing(t0 + 2.6, big=True); h.swing(t0 + 3.2, big=True)
    VX.puffs("spark2", (0.0, 0.5, 3.2), t0 + 0.45, n=8, radius=0.8, life=0.6, size=0.18, color=(1, 0.95, 0.6))
    cam = Cam(lens=26)
    cam.orbit(t0, t1, (0.5, 0.5, 1.7), 4.2, 20, 110, pitch=-8, lens=26, steps=4, pitch1=6)
    sfx(t0 + 0.4, "sparkle", 0.8); sfx(t0 + 2.6, "whoosh", 0.6); sfx(t0 + 3.2, "whoosh", 0.6)


@V.shot(31, W_(184), W_(190), "O sol estava comecando a baixar: sun sinks fast, shadows stretch (time-lapse)")
def s31():
    t0, t1 = W_(184), W_(190)
    g, H, ex = MC.overworld(bounds=(-45, -40, 45, 45), mode="dusk", sun=(16, -100), animals=4, t_anim=(t0, t1))
    sun = ex["sun"]
    sun.rotation_euler = (math.radians(55), 0, math.radians(-100)); sun.keyframe_insert("rotation_euler", frame=F(t0))
    sun.rotation_euler = (math.radians(84), 0, math.radians(-100)); sun.keyframe_insert("rotation_euler", frame=F(t1))
    h = MC.hero_at((0.5, 0.5, 1), yaw=60, tool="sword", tier="stone")
    h.pose(t0, head=(-10, 0, 30))
    cam = Cam(lens=22)
    cam.key(t0, (6, 6, 2.5), (-30, -10, 6), lens=22)
    cam.key(t1, (5, 5.5, 2.2), (-30, -12, 3), lens=24)
    sfx(t0, "wind", 0.6)


@V.shot(32, W_(190), W_(197), "precisava encontrar um lugar seguro rapidamente: running at dusk, tracking cam")
def s32():
    t0, t1 = W_(190), W_(197)
    g, H, ex = MC.overworld(bounds=(-30, -30, 35, 30), mode="dusk", sun=(8, -100))
    h = MC.hero_at((-12, -10, 1), yaw=0, tool="sword", tier="stone")
    pts = [(-12, -10), (-4, -3), (3, 4)]
    tm = [t0, t0 + (t1 - t0) * 0.5, t1]
    for i in range(2):
        a, b = pts[i], pts[i + 1]
        h.walk(tm[i], tm[i + 1], (a[0], a[1], MC.ground_z(H, *a)), (b[0], b[1], MC.ground_z(H, *b)), rate=3.6, swing=50)
    cam = Cam(lens=26)
    cam.key(t0, (-16, -7, 3.0), (-11, -9, 2), lens=26)
    cam.key(t1, (-1, 7, 3.0), (3, 4, 2), lens=26)
    MC.bob(cam, t0, t1, amp=0.03)
    sfx(t0, "whoosh", 0.4)


@V.shot(33, W_(197), W_(205), "Encontrei uma pequena area perto de um rio: reveal of the river bank at dusk")
def s33():
    t0, t1 = W_(197), W_(205)
    g, H, ex = MC.overworld(bounds=(-30, -15, 40, 40), mode="dusk", sun=(8, -100), shelter="clear")
    h = MC.hero_at((2, 2, 1), yaw=0, tool="sword", tier="stone")
    h.walk(t0, t0 + 2.6, (2, 2, 1), (6, 7, 1), rate=2.2)
    h.pose(t0 + 3.0, head=(0, 0, 25)); h.pose(t1, head=(5, 0, -20))
    cam = Cam(lens=24)
    cam.key(t0, (-2, -4, 3.5), (6, 10, 1.5), lens=24)
    cam.key(t1, (12, 4, 4.5), (5, 12, 0.5), lens=22, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.3)


@V.shot(34, W_(205), W_(212), "comecei a construir um abrigo improvisado: dirt blocks pop up one by one")
def s34():
    t0, t1 = W_(205), W_(212)
    sx, sy = MC.SHELTER
    cells = []
    def ed(g, H):
        MC.box_hut(g, sx, sy, 1, w=5, d=4, h=3, kind="dirt", door=(2, 0))
        cells.extend(sorted([p for p, k in g.b.items() if k == "dirt" and sx <= p[0] < sx + 5 and sy <= p[1] < sy + 4 and p[2] >= 1],
                            key=lambda p: (p[2], math.atan2(p[1] - sy - 2, p[0] - sx - 2.5))))
        MC.place_blocks("hut", g, cells, t0 + 0.3, t1 - 0.6)
    g, H, ex = MC.overworld(bounds=(-25, -15, 35, 35), mode="dusk", sun=(6, -100), shelter="clear", edit=ed)
    h = MC.hero_at((sx + 2.5, sy - 1.6, 1), yaw=0, tool=None, sword=False)
    for k in range(int((t1 - t0 - 0.6) / 0.35)):
        h.swing(t0 + 0.3 + k * 0.35, dur=0.25)
    cam = Cam(lens=24)
    cam.orbit(t0, t1, (sx + 2.5, sy + 2, 1.8), 10, -60, 20, pitch=24, lens=24, steps=3, pitch1=18)


@V.shot(35, W_(212), W_(219), "Nao era bonito, nao era grande: slow comic push on the ugly dirt box")
def s35():
    t0, t1 = W_(212), W_(219)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-25, -15, 35, 35), mode="dusk", sun=(5, -100), shelter=True)
    h = MC.hero_at((sx + 2.5, sy - 2.4, 1), yaw=20, sword=False)
    h.pose(t0, head=(-5, 0, 0)); h.pose(t0 + 2.4, head=(0, 0, -30)); h.pose(t1, head=(0, 0, 25))
    pig = VX.Mob("pig", "pig", (sx + 6.5, sy - 1.5, 1), yaw=90)
    pig.rot(t0, "head", 0, 0, 0); pig.rot(t0 + 2.4, "head", 0, 0, 40)
    cam = Cam(lens=30)
    cam.key(t0, (sx + 2.5, sy - 9, 2.0), (sx + 2.5, sy + 2, 2.0), lens=28)
    cam.key(t1, (sx + 2.5, sy - 6.5, 1.8), (sx + 2.5, sy + 2, 2.1), lens=30)
    sfx(t0 + 2.4, "crowd", 0.1)


@V.shot(36, W_(219), W_(230), "provavelmente era a pior casa: pull back far, the box is a speck by the river")
def s36():
    t0, t1 = W_(219), W_(230)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-60, -40, 60, 60), mode="dusk", sun=(4, -100), shelter=True, animals=6, t_anim=(t0, t1))
    MC.hero_at((sx + 2.5, sy - 2.4, 1), yaw=20, sword=False)
    cam = Cam(lens=30)
    cam.key(t0, (sx + 2.5, sy - 7, 3.0), (sx + 2.5, sy + 2, 1.8), lens=30)
    cam.key(t1, (sx - 14, sy - 36, 30), (sx + 2.5, sy + 2, 1.5), lens=28, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.5)


@V.shot(37, W_(230), W_(242), "INDOOR um lugar para passar a primeira noite: inside the hut, torch, zombies groan outside")
def s37():
    t0, t1 = W_(230), W_(242)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-25, -15, 35, 35), mode="night", sun=(20, 60), shelter=True,
                            edit=lambda g, H: [g.__setitem__((sx + 2, sy, 1), "dirt"), g.__setitem__((sx + 2, sy, 2), "dirt"), cutaway(g, sx, sy)])
    VX.torch("intorch", (sx + 1.3, sy + 2.9, 2.2), energy=110)
    h = MC.hero_at((sx + 2.6, sy + 1.6, 1), yaw=200, sword=False)
    h.pose(t0, head=(5, 0, 0)); h.pose(t0 + 4.0, head=(0, 0, -40)); h.pose(t0 + 6.5, head=(0, 0, 40)); h.pose(t1, head=(0, 0, 0))
    zb = VX.Mob("zout", "zombie", (sx + 2.5, sy - 4, 1), yaw=0)
    zb.walk(t0, t1, (sx - 3, sy - 3, 1), (sx + 2.5, sy - 1.2, 1), rate=1.6, zombie=True)
    cam = Cam(lens=20)
    cam.key(t0, (sx + 4.5, sy + 2.0, 2.5), (sx + 1.5, sy + 1.4, 1.8), lens=18)
    cam.key(t1, (sx + 4.4, sy + 1.9, 2.4), (sx + 1.8, sy + 1.2, 1.9), lens=20)
    sfx(t0 + 3.5, "zombie", 0.7); sfx(t0 + 7.5, "zombie", 0.6)


# ================================================================ DIA 2
@V.shot(38, W_(242), W_(244), "DIA 2 title over a sunrise time-lapse at the shelter")
def s38():
    t0, t1 = W_(242), W_(244)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-40, -30, 45, 50), mode="dawn", sun=(4, -70), shelter=True)
    sun = ex["sun"]
    sun.rotation_euler = (math.radians(88), 0, math.radians(-70)); sun.keyframe_insert("rotation_euler", frame=F(t0))
    sun.rotation_euler = (math.radians(70), 0, math.radians(-70)); sun.keyframe_insert("rotation_euler", frame=F(t1))
    cam = Cam(lens=24)
    cam.key(t0, (sx - 10, sy - 16, 7), (sx + 2, sy + 2, 2), lens=24)
    cam.key(t1, (sx - 8, sy - 14, 6), (sx + 2, sy + 2, 2), lens=24)
    hud(t0 + 0.1, t1, title="DIA 2")
    sfx(t0, "rise", 0.8); sfx(t0 + 0.12, "thud", 0.6)


@V.shot(39, W_(244), W_(257), "Acordei e percebi...: he punches the dirt door open and steps into the morning")
def s39():
    t0, t1 = W_(244), W_(257)
    sx, sy = MC.SHELTER
    def ed(g, H):
        g[sx + 2, sy, 1] = "dirt"; g[sx + 2, sy, 2] = "dirt"
    g, H, ex = MC.overworld(bounds=(-30, -25, 40, 40), mode="dawn", sun=(14, -70), shelter=True, edit=ed, build=False)
    MC.mine_block("door0", g, (sx + 2, sy, 2), t0 + 0.3, t0 + 1.0, drop=False)
    MC.mine_block("door1", g, (sx + 2, sy, 1), t0 + 1.2, t0 + 1.9, drop=False)
    VX.build(g, "world")
    h = MC.hero_at((sx + 2.5, sy + 1.5, 1), yaw=0, tool="sword", tier="stone")
    h.swing(t0 + 0.3); h.swing(t0 + 0.6); h.swing(t0 + 1.2); h.swing(t0 + 1.5)
    h.walk(t0 + 2.2, t0 + 4.6, (sx + 2.5, sy + 1.5, 1), (sx + 2.5, sy - 3.0, 1), rate=2.0)
    h.pose(t0 + 5.2, head=(-10, 0, 30)); h.pose(t0 + 7.0, head=(-5, 0, -30)); h.pose(t1, head=(0, 0, 0))
    cam = Cam(lens=26)
    cam.key(t0, (sx + 2.5, sy - 7.5, 2.0), (sx + 2.5, sy, 1.8), lens=28)
    cam.key(t0 + 4.6, (sx + 3.5, sy - 8, 2.2), (sx + 2.5, sy - 2, 1.8), lens=28)
    cam.key(t1, (sx + 5.5, sy - 7.5, 2.6), (sx + 2.5, sy - 3, 1.9), lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=10, food=7, xp=0.2, level=1)


@V.shot(40, W_(257), W_(263), "Assim que sai do abrigo, encontrei: he stops dead, camera swings to the field")
def s40():
    t0, t1 = W_(257), W_(263)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-30, -40, 40, 40), mode="dawn", sun=(14, -70), shelter=True)
    h = MC.hero_at((sx + 2.5, sy - 3.0, 1), yaw=0, tool="sword", tier="stone")
    h.pose(t0, armR=(-30, 0, 0)); h.pose(t0 + 0.8, armR=(-70, 0, 0), head=(0, 0, 0))
    cam = Cam(lens=28)
    cam.key(t0, (sx + 4, sy - 0.5, 2.8), (sx + 2.5, sy - 8, 1.6), lens=26)
    cam.key(t1, (sx + 3.6, sy - 1.4, 2.7), (sx + 1, sy - 14, 1.4), lens=30)
    sfx(t0 + 0.6, "rise", 0.5)


@V.shot(41, W_(263), W_(270), "zumbis, esqueletos e aranhas espalhados: misty morning field full of mobs, zombies burning")
def s41():
    t0, t1 = W_(263), W_(270)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-40, -45, 40, 25), mode="dawn", sun=(10, -70), shelter=True, haze=(15, 70),
                            clear=lambda x, y: -16 < x < 26 and -34 < y < 14)
    rnd = random.Random(4)
    for i in range(14):
        kind = ("zombie", "skeleton", "spider")[i % 3]
        x, y = rnd.uniform(-14, 22), rnd.uniform(-30, -6)
        z = MC.ground_z(H, x, y)
        m = VX.Mob(f"mob{i}", kind, (x, y, z), yaw=rnd.uniform(-40, 40))
        if i % 2:
            m.walk(t0, t1, (x, y, z), (x + rnd.uniform(-2, 2), y + rnd.uniform(0, 3), z), rate=1.6, zombie=kind == "zombie")
        else:
            MC.idle(m, t0, t1, seed=i)
        if kind == "zombie" and i < 7:
            fx.fire_cluster(f"burn{i}", (x, y, z + 1.6), spread=(0.3, 0.3, 0), n=2, h=(0.5, 0.9), w=(0.4, 0.6), seed=i)
    cam = Cam(lens=32)
    cam.key(t0, (sx + 3, sy - 3, 3.2), (-6, -16, 1.5), lens=30)
    cam.key(W_(264) - 0.1, (sx + 3, sy - 3, 3.2), (-6, -16, 1.5), lens=30)
    cam.key(W_(264) + 0.15, (sx + 3, sy - 3, 3.2), (10, -20, 1.5), lens=34)
    cam.key(W_(266) - 0.1, (sx + 3, sy - 3, 3.2), (10, -20, 1.5), lens=34)
    cam.key(W_(266) + 0.15, (sx + 3, sy - 3, 3.2), (2, -12, 1.0), lens=36)
    cam.key(t1, (sx + 2, sy - 4, 4.0), (2, -16, 1.0), lens=26)
    sfx(t0, "zombie", 0.8); sfx(W_(264), "whoosh", 0.4); sfx(W_(266), "whoosh", 0.4)


@V.shot(42, W_(270), W_(284), "Eu ainda estava usando equipamentos basicos: he backs off from the crowd, sword up")
def s42():
    t0, t1 = W_(270), W_(284)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-30, -40, 40, 30), mode="day", sun=(18, -70), shelter=True, haze=(25, 90))
    h = MC.hero_at((sx + 2.5, sy - 4, 1), yaw=180, tool="sword", tier="stone")
    h.walk(t0 + 1.5, t1 - 2, (sx + 2.5, sy - 4, 1), (sx + 2.5, sy - 2.2, 1), rate=1.4, face=False)
    h.at(t0, yaw=180)
    h.pose(t0, armR=(-80, 0, 0))
    for i, (k, x, y) in enumerate((("zombie", sx + 0.5, sy - 13), ("zombie", sx + 4.5, sy - 15), ("skeleton", sx - 2, sy - 18),
                                   ("spider", sx + 6.5, sy - 11), ("zombie", sx + 1, sy - 20))):
        z = MC.ground_z(H, x, y)
        m = VX.Mob(f"m{i}", k, (x, y, z), yaw=0)
        m.walk(t0, t1, (x, y, z), (x, y + 5, MC.ground_z(H, x, y + 5)), rate=1.5, zombie=k == "zombie")
    cam = Cam(lens=26)
    cam.key(t0, (sx + 3.6, sy - 1.5, 3.4), (sx + 2, sy - 16, 1.4), lens=24)
    cam.key(t1, (sx + 3.0, sy + 0.2, 3.2), (sx + 2, sy - 14, 1.4), lens=28)
    hud(t0, t1, hearts=10, food=7, xp=0.2, level=1)
    sfx(t0 + 2, "zombie", 0.6)


@V.shot(43, W_(284), W_(297), "Decidi aproveitar a luz do dia para explorar: aerial follow over hills in bright sun")
def s43():
    t0, t1 = W_(284), W_(297)
    g, H, ex = MC.overworld(bounds=(-60, -60, 30, 10), mode="day", sun=(45, -40), animals=8, t_anim=(t0, t1),
                            clear=lambda x, y: abs((x - y)) < 7 and x < 2)
    pts = [(-4, -6), (-18, -20), (-34, -34)]
    h = MC.hero_at((-4, -6, MC.ground_z(H, -4, -6)), yaw=180, tool="sword", tier="stone")
    tm = [t0, (t0 + t1) / 2, t1]
    for i in range(2):
        a, b = pts[i], pts[i + 1]
        h.walk(tm[i], tm[i + 1], (a[0], a[1], MC.ground_z(H, *a)), (b[0], b[1], MC.ground_z(H, *b)), rate=2.6)
    cam = Cam(lens=26)
    cam.key(t0, (4, 2, 9), (-4, -6, 1.5), lens=28)
    cam.key(t1, (-26, -26, 9), (-34, -34, 2), lens=28)


@V.shot(44, W_(297), W_(299), "Consegui carvao: POV pick hits a coal ore block")
def s44():
    t0, t1 = W_(297), W_(299)
    def ed(g, H):
        for x in range(-2, 5):
            for y in range(3, 6):
                for zz in range(1, 4):
                    g[x, y, zz] = "stone"
        g[1, 3, 2] = "coal_ore"; g[2, 3, 1] = "coal_ore"
    g, H, ex = MC.overworld(bounds=(-20, -20, 20, 20), mode="day", sun=(40, -40), edit=ed, build=False)
    MC.mine_block("coal", g, (1, 3, 2), t0 + 0.05, t1 - 0.3)
    VX.build(g, "world")
    eye = Vector((1.5, 1.0, 1 + 1.62))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (1.5, 3.5, 2.5), lens=24)
    cam.key(t1, tuple(eye), (1.7, 3.5, 2.4), lens=24)
    grip = MC.pov_arm(cam, what="pick", tier="stone")
    MC.swing_pov(grip, [t0 + 0.1 + 0.22 * i for i in range(int((t1 - t0) / 0.22))], sound=False)
    hud(t0, t1, hearts=10, food=6.5, xp=0.3, level=1, cross=True)


@V.shot(45, W_(299), W_(313), "preparei varias tochas... iluminar a regiao ao redor da minha casa: torches pop on at dusk")
def s45():
    t0, t1 = W_(299), W_(313)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-35, -30, 40, 40), mode="dusk", sun=(5, -100), shelter=True)
    pts = [(sx - 2, sy - 2), (sx + 7, sy - 2), (sx - 2, sy + 6), (sx + 7, sy + 6), (sx + 2.5, sy - 5), (sx - 5, sy + 2),
           (sx + 10, sy + 2), (sx + 2.5, sy - 9), (sx - 7, sy - 6), (sx + 12, sy - 6)]
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        t = t0 + 1.0 + (t1 - t0 - 2.0) * i / n
        z = MC.ground_z(H, x, y)
        post = core.box(f"tp{i}", (0.12, 0.12, 0.6), (x, y, z + 0.3), mat("torch_stick", (0.35, 0.24, 0.12)), bev=0)
        tob = VX.torch(f"tt{i}", (x, y, z + 0.75), energy=150)
        MC.pop_in(post, t)
        MC.pop_in(tob, t)
        lo = bpy.data.objects[f"tt{i}_L"]
        e = lo.data.energy
        lo.data.energy = 0; lo.data.keyframe_insert("energy", frame=F(t) - 1)
        lo.data.energy = e; lo.data.keyframe_insert("energy", frame=F(t) + 2)
        sfx(t, "place", 0.5)
    h = MC.hero_at((sx + 2.5, sy - 3, 1), yaw=0, sword=False)
    MC.idle(h, t0, t1)
    cam = Cam(lens=24)
    cam.orbit(t0, t1, (sx + 2.5, sy + 1, 1.5), 15, -70, 40, pitch=26, lens=24, steps=4, pitch1=20)
    sun = ex["sun"]
    sun.rotation_euler = (math.radians(80), 0, math.radians(-100)); sun.keyframe_insert("rotation_euler", frame=F(t0))
    sun.rotation_euler = (math.radians(92), 0, math.radians(-100)); sun.keyframe_insert("rotation_euler", frame=F(t1))


@V.shot(46, W_(313), W_(318), "Tambem encontrei algumas ovelhas: sheep in a sunny meadow")
def s46():
    t0, t1 = W_(313), W_(318)
    g, H, ex = MC.overworld(bounds=(-25, -25, 25, 25), mode="day", sun=(35, -40), tree_density=0.012)
    for i, (x, y, yw) in enumerate(((0, 3, 160), (2.5, 5, 220), (-2.5, 6, 140), (4.5, 2.5, 250), (-1, 8, 190))):
        m = VX.Mob(f"sh{i}", "sheep", (x, y, MC.ground_z(H, x, y)), yaw=yw)
        MC.graze(m, t0, t1, seed=i)
    h = MC.hero_at((-3.5, -1.5, 1), yaw=-30, tool="sword", tier="stone")
    h.walk(t0, t1, (-4.5, -2.5, 1), (-2.5, -0.5, 1), rate=2.0)
    cam = Cam(lens=28)
    cam.key(t0, (-7, -6, 2.6), (0.5, 4, 1.2), lens=28)
    cam.key(t1, (-5.5, -5, 2.4), (0.5, 4, 1.2), lens=30)


@V.shot(47, W_(318), W_(322), "e consegui la: wool blocks pop off the sheep")
def s47():
    t0, t1 = W_(318), W_(322)
    g, H, ex = MC.overworld(bounds=(-25, -25, 25, 25), mode="day", sun=(35, -40), tree_density=0.012)
    m = VX.Mob("sheep", "sheep", (0.5, 2.5, 1), yaw=200)
    MC.graze(m, t0, t1)
    h = MC.hero_at((-0.6, 0.4, 1), yaw=-30, sword=False)
    for k in range(3):
        t = t0 + 0.4 + k * 0.7
        h.swing(t)
        w = VX.cube(f"wool{k}", "wool_white", (0.5, 2.5, 1.6), size=0.3)
        MC.pop_in(w, t + 0.05)
        for s_ in range(6):
            tt = s_ * 0.12
            w.location = (0.5 + (k - 1) * 0.5 * tt * 3, 2.5 - 0.6 * tt * 3, 1.6 + 2.5 * tt - 6 * tt * tt + 0.1)
            w.keyframe_insert("location", frame=F(t + 0.05 + tt))
        sfx(t, "place", 0.5)
    cam = Cam(lens=32)
    cam.key(t0, (2.5, -2.5, 2.2), (0.3, 1.8, 1.3), lens=32)
    cam.key(t1, (2.0, -2.0, 2.0), (0.3, 1.8, 1.4), lens=34)


@V.shot(48, W_(322), W_(325), "INDOOR para fabricar uma cama: a red bed pops into the hut")
def s48():
    t0, t1 = W_(322), W_(325)
    sx, sy = MC.SHELTER
    def ed(g, H):
        g[sx + 2, sy, 1] = "dirt"; g[sx + 2, sy, 2] = "dirt"; cutaway(g, sx, sy)
    g, H, ex = MC.overworld(bounds=(-20, -15, 30, 30), mode="dusk", sun=(5, -100), shelter=True, edit=ed)
    VX.torch("intorch", (sx + 1.3, sy + 2.9, 2.2), energy=110)
    bed = [VX.cube("bed0", "bed", (sx + 2.5, sy + 1.5, 1.28), size=1.0), VX.cube("bed1", "bed", (sx + 2.5, sy + 2.5, 1.28), size=1.0)]
    for b in bed:
        b.scale = (1, 1, 0.56)
    MC.pop_in(bed, t0 + 0.5, dur=0.18)
    cam = Cam(lens=20)
    cam.key(t0, (sx + 4.5, sy + 1.0, 2.5), (sx + 2.3, sy + 2.0, 1.3), lens=20)
    cam.key(t1, (sx + 4.4, sy + 1.2, 2.4), (sx + 2.3, sy + 2.0, 1.3), lens=22)
    sfx(t0 + 0.5, "place", 0.8); sfx(t0 + 0.55, "sparkle", 0.6)


@V.shot(49, W_(325), W_(342), "INDOOR nao precisaria mais passar a noite inteira: lies down, night flashes by, morning")
def s49():
    t0, t1 = W_(325), W_(342)
    sx, sy = MC.SHELTER
    def ed(g, H):
        g[sx + 2, sy, 1] = "dirt"; g[sx + 2, sy, 2] = "dirt"
        g[sx + 2, sy + 1, 1] = "bed"; g[sx + 2, sy + 2, 1] = "bed"; cutaway(g, sx, sy)
    g, H, ex = MC.overworld(bounds=(-20, -15, 30, 30), mode="night", sun=(20, 60), shelter=True, edit=ed)
    VX.torch("intorch", (sx + 1.3, sy + 2.9, 2.2), energy=110)
    h = MC.hero_at((sx + 3.4, sy + 1.4, 1), yaw=90, sword=False)
    tl = t0 + 2.0
    h.walk(t0, tl - 0.4, (sx + 3.4, sy + 1.4, 1), (sx + 2.5, sy + 1.5, 1), rate=2)
    R = h.root
    R.location = (sx + 2.5, sy + 1.5, 1); R.keyframe_insert("location", frame=F(tl))
    R.rotation_euler = (0, 0, math.radians(180)); R.keyframe_insert("rotation_euler", frame=F(tl))
    R.location = (sx + 2.5, sy + 1.1, 1.7); R.keyframe_insert("location", frame=F(tl + 0.4))
    R.rotation_euler = (math.radians(90), 0, math.radians(180)); R.keyframe_insert("rotation_euler", frame=F(tl + 0.4))
    cam = Cam(lens=22)
    cam.key(t0, (sx + 4.5, sy + 1.0, 2.6), (sx + 2.3, sy + 2.0, 1.3), lens=20)
    cam.key(t1, (sx + 4.4, sy + 1.2, 2.5), (sx + 2.3, sy + 2.0, 1.3), lens=22)
    vs = bpy.context.scene.view_settings
    for tt, ev in ((tl + 0.8, 0), (tl + 1.8, -9), (tl + 3.4, -9), (tl + 4.6, 1.2), (t1, 0.6)):
        vs.exposure = ev; vs.keyframe_insert("exposure", frame=F(tt))
    sfx(tl + 1.5, "whoosh", 0.4); sfx(tl + 3.6, "sparkle", 0.6)


@V.shot(50, W_(342), W_(352), "Mas eu ainda precisava resolver um problema muito maior: comida - hungry hero, food bar flashing")
def s50():
    t0, t1 = W_(342), W_(352)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-30, -30, 40, 40), mode="day", sun=(30, -60), shelter=True)
    h = MC.hero_at((sx + 2.5, sy - 3, 1), yaw=10, tool="sword", tier="stone")
    h.pose(t0, head=(0, 0, 0)); h.pose(t0 + 1.5, head=(20, 0, 0), armL=(-40, 0, 20))
    h.pose(t1 - 1.5, head=(25, 0, 0), armL=(-45, 0, 25))
    cam = Cam(lens=30)
    cam.key(t0, (sx + 3.4, sy - 7.5, 2.4), (sx + 2.5, sy - 3, 2.0), lens=30)
    cam.key(t1 - 0.8, (sx + 2.9, sy - 5.2, 2.3), (sx + 2.5, sy - 3, 2.2), lens=36)
    cam.crash(W_(351), 36, 60, dur=0.18)
    cam.key(t1, (sx + 2.9, sy - 5.0, 2.3), (sx + 2.5, sy - 3, 2.25), lens=60)
    hud(t0, t1, hearts=10, food=3, food1=1.5, xp=0.35, level=1)
    sfx(W_(351), "glitch", 0.5); sfx(W_(351) + 0.05, "buzzer", 0.35)


# ================================================================ DIA 3
@V.shot(51, W_(352), W_(354), "DIA 3 title: hero walking out at sunrise")
def s51():
    t0, t1 = W_(352), W_(354)
    g, H, ex = MC.overworld(bounds=(-10, -40, 50, 30), mode="dawn", sun=(12, -80), village=False)
    h = MC.hero_at((10, -4, 1), yaw=-90, tool="sword", tier="stone")
    h.walk(t0, t1, (10, -4, MC.ground_z(H, 10, -4)), (13, -4, MC.ground_z(H, 13, -4)), rate=2.2)
    cam = Cam(lens=24)
    cam.key(t0, (6, -14, 6), (14, 0, 3), lens=24)
    cam.key(t1, (8, -13, 5), (15, 0, 3), lens=24)
    hud(t0 + 0.1, t1, title="DIA 3")
    sfx(t0, "rise", 0.8); sfx(t0 + 0.12, "thud", 0.6)


@V.shot(52, W_(354), W_(367), "Enquanto explorava uma regiao proxima: hiking up a hill crest, back view")
def s52():
    t0, t1 = W_(354), W_(367)
    def ed(g, H):
        for (x, y), h in list(H.items()):
            d = math.hypot(x - 26, y + 4)
            if d < 8 and abs(x - 26) < 8:
                top = int(4 * (1 - d / 8)) + h
                for z in range(h, top + 1):
                    g[x, y, z] = "dirt"
                g[x, y, top] = "grass"; H[(x, y)] = top
    g, H, ex = MC.overworld(bounds=(0, -30, 75, 25), mode="day", sun=(30, -80), village=True, edit=ed, tufts=True)
    h = MC.hero_at((14, -4, 1), yaw=-90, tool="sword", tier="stone")
    pts = [(14, -4), (21, -4), (26, -4)]
    tm = [t0, t0 + (t1 - t0) * 0.55, t1 - 0.6]
    for i in range(2):
        a, b = pts[i], pts[i + 1]
        h.walk(tm[i], tm[i + 1], (a[0], a[1], MC.ground_z(H, *a)), (b[0], b[1], MC.ground_z(H, *b)), rate=2.2)
    cam = Cam(lens=26)
    cam.key(t0, (9, -2.5, 3.5), (16, -4, 2), lens=26)
    cam.key(t1, (21.5, -3.2, MC.ground_z(H, 21.5, -3.2) + 2.6), (28, -4, MC.ground_z(H, 26, -4) + 1.6), lens=26)


@V.shot(53, W_(367), W_(369), "Uma vila!: over the crest, the village below, crash zoom")
def s53():
    t0, t1 = W_(367), W_(369)
    g, H, ex = MC.overworld(bounds=(10, -40, 80, 35), mode="day", sun=(30, -80), village=True, animals=6, t_anim=(t0, t1))
    vx, vy = MC.VILLAGE
    for i in range(5):
        x, y = vx - 8 + i * 4, vy - 4 + (i % 2) * 3
        m = VX.Mob(f"vil{i}", "villager", (x, y, 1), yaw=random.Random(i).uniform(0, 360))
        MC.wander(m, t0, t1, (x, y, 1), seed=i, r=2.0, speed=0.8)
    MC.hero_at((26, -4, MC.ground_z(H, 26, -4)), yaw=-90, tool="sword", tier="stone")
    cam = Cam(lens=24)
    cam.key(t0, (22, -3.6, MC.ground_z(H, 22, -4) + 2.8), (vx, vy, 2), lens=24)
    cam.crash(t0 + 0.05, 24, 40, dur=0.2)
    cam.key(t1, (22.5, -3.6, MC.ground_z(H, 22, -4) + 2.8), (vx, vy, 2), lens=40)
    sfx(t0, "sparkle", 0.9); sfx(t0, "crowd", 0.2)


@V.shot(54, W_(369), W_(378), "Havia casas, plantacoes, animais e varios aldeoes: drone flight through the village")
def s54():
    t0, t1 = W_(369), W_(378)
    vx, vy = MC.VILLAGE
    g, H, ex = MC.overworld(bounds=(vx - 32, vy - 32, vx + 30, vy + 24), mode="day", sun=(35, -60), village=True, tufts=False)
    rnd = random.Random(3)
    for i in range(8):
        x, y = vx + rnd.uniform(-12, 12), vy + rnd.uniform(-8, 6)
        m = VX.Mob(f"vil{i}", "villager", (x, y, 1), yaw=rnd.uniform(0, 360))
        MC.wander(m, t0, t1, (x, y, 1), seed=i, r=2.5, speed=0.9)
    for i, k in enumerate(("cow", "pig", "sheep", "pig")):
        x, y = vx - 16 + i * 2.5, vy - 4 - i
        m = VX.Mob(f"va{i}", k, (x, y, 1), yaw=rnd.uniform(0, 360)); MC.graze(m, t0, t1, seed=i)
    cam = Cam(lens=24)
    cam.key(t0, (vx - 24, vy - 22, 14), (vx - 6, vy, 2), lens=24)
    cam.key(t0 + (t1 - t0) * 0.5, (vx - 6, vy - 26, 10), (vx, vy - 12, 1.5), lens=24)
    cam.key(t1, (vx + 14, vy - 16, 9), (vx + 2, vy + 2, 2.5), lens=26)
    sfx(t0, "crowd", 0.25)


@V.shot(55, W_(378), W_(388), "Pela primeira vez... realmente seguro: hero strolls along the village path, relaxed")
def s55():
    t0, t1 = W_(378), W_(388)
    vx, vy = MC.VILLAGE
    g, H, ex = MC.overworld(bounds=(vx - 32, vy - 25, vx + 25, vy + 22), mode="day", sun=(30, -70), village=True, tufts=False)
    h = MC.hero_at((vx - 18, vy, 1), yaw=-90, tool="sword", tier="stone")
    h.walk(t0, t1 - 1.0, (vx - 18, vy, 1), (vx - 6, vy, 1), rate=1.8)
    h.pose(t1 - 0.6, head=(-10, 0, 20))
    v = VX.Mob("vil", "villager", (vx - 4, vy + 1, 1), yaw=90)
    v.walk(t0, t1, (vx - 2, vy + 1.2, 1), (vx - 10, vy + 1.2, 1), rate=1.6)
    cam = Cam(lens=28)
    cam.key(t0, (vx - 22, vy - 4.5, 2.4), (vx - 16, vy, 1.8), lens=28)
    cam.key(t1, (vx - 9, vy - 4.5, 2.4), (vx - 5, vy, 1.9), lens=30)
    hud(t0, t1, hearts=10, food=2, xp=0.4, level=1)


@V.shot(56, W_(388), W_(397), "Comecei a coletar alimentos nas plantacoes: POV harvesting wheat, crops pop")
def s56():
    t0, t1 = W_(388), W_(397)
    vx, vy = MC.VILLAGE
    g, H, ex = MC.overworld(bounds=(vx - 25, vy - 35, vx + 20, vy + 10), mode="day", sun=(30, -70), village=True,
                            tufts=False, build=False)
    fx0, fy0 = vx - 4, vy - 14
    crops = [(fx0 + i, fy0 + 1, 1) for i in range(7) if i != 3]
    for k, p in enumerate(crops):
        t = t0 + 0.5 + k * ((t1 - t0 - 1.2) / len(crops))
        MC.mine_block(f"crop{k}", g, p, t, t + 0.25, drop=False)
        it = VX.cube(f"wh{k}", "hay", (p[0] + 0.5, p[1] + 0.5, 1.3), size=0.22)
        MC.pop_in(it, t + 0.25)
    VX.build(g, "world")
    cam = Cam(lens=24)
    cam.key(t0, (fx0 - 0.5, fy0 - 1.2, 2.6), (fx0 + 1, fy0 + 1.5, 1.0), lens=24)
    cam.key(t1, (fx0 + 6.0, fy0 - 1.2, 2.6), (fx0 + 7, fy0 + 1.5, 1.0), lens=24)
    grip = MC.pov_arm(cam, what="sword", tier="stone")
    MC.swing_pov(grip, [t0 + 0.4 + k * ((t1 - t0 - 1.2) / len(crops)) for k in range(len(crops))], sound=False)
    hud(t0, t1, hearts=10, food=2, food1=4, xp=0.45, level=1, cross=True)


@V.shot(57, W_(397), W_(401), "bastante pao, cenouras e batatas: the loot piles up, food bar fills")
def s57():
    t0, t1 = W_(397), W_(401)
    vx, vy = MC.VILLAGE
    g, H, ex = MC.overworld(bounds=(vx - 25, vy - 35, vx + 20, vy + 10), mode="day", sun=(30, -70), village=True, tufts=False)
    cx, cy = vx - 1, vy - 17
    m_bread = mat("bread_m", (0.77, 0.52, 0.22), rough=0.8)
    m_car = mat("carrot_m", (0.95, 0.5, 0.08), rough=0.7)
    m_pot = mat("potato_m", (0.8, 0.64, 0.33), rough=0.9)
    rnd = random.Random(2)
    items = []
    for k in range(18):
        word = (W_(397), W_(398), W_(400))[k % 3]
        mm = (m_bread, m_car, m_pot)[k % 3]
        size = ((0.42, 0.18, 0.14), (0.08, 0.08, 0.3), (0.16, 0.13, 0.13))[k % 3]
        ob = core.box(f"it{k}", size, (cx + rnd.uniform(-0.8, 0.8), cy + rnd.uniform(-0.6, 0.6), 1.1 + 0.15 * (k // 3)), mm, bev=0.02,
                      rot=(0, rnd.uniform(0, 40), rnd.uniform(0, 180)))
        MC.pop_in(ob, word + 0.05 * (k // 3), dur=0.15)
        items.append(ob)
    for w in (W_(397), W_(398), W_(400)):
        sfx(w, "place", 0.7); sfx(w + 0.05, "sparkle", 0.4)
    cam = Cam(lens=34)
    cam.key(t0, (cx + 2.0, cy - 2.6, 2.4), (cx, cy, 1.3), lens=34)
    cam.key(t1, (cx + 1.4, cy - 2.0, 2.2), (cx, cy, 1.4), lens=38)
    hud(t0, t1, hearts=10, food=4, food1=10, xp=0.5, level=1)


@V.shot(58, W_(401), W_(408), "Tambem encontrei alguns baus: chest lid opens, golden light, sparkle")
def s58():
    t0, t1 = W_(401), W_(408)
    vx, vy = MC.VILLAGE
    cx, cy = vx + 4, vy + 1
    def ed(g, H):
        g[cx, cy, 1] = None
    g, H, ex = MC.overworld(bounds=(vx - 20, vy - 20, vx + 25, vy + 20), mode="day", sun=(30, -70), village=True, tufts=False, edit=ed)
    body = VX.cube("chestb", "chest", (cx + 0.5, cy + 0.5, 1.36), size=1.0)
    body.scale = (0.9, 0.9, 0.72)
    hinge = core.empty("hinge", (cx + 0.5, cy + 0.95, 1.72))
    lid = VX.cube("chestl", "chest", (0, -0.45, 0.13), size=1.0)
    lid.parent = hinge; lid.scale = (0.9, 0.9, 0.26)
    hinge.rotation_euler = (0, 0, 0); hinge.keyframe_insert("rotation_euler", frame=F(t0 + 0.8))
    hinge.rotation_euler = (math.radians(-95), 0, 0); hinge.keyframe_insert("rotation_euler", frame=F(t0 + 1.2))
    l = light("chestglow", "POINT", (cx + 0.5, cy + 0.5, 1.9), energy=0, color=(1, 0.85, 0.4), size=0.3)
    l.data.keyframe_insert("energy", frame=F(t0 + 0.8)); l.data.energy = 250; l.data.keyframe_insert("energy", frame=F(t0 + 1.2))
    VX.puffs("csp", (cx + 0.5, cy + 0.5, 1.9), t0 + 1.2, n=10, radius=0.9, life=0.8, size=0.12, color=(1, 0.95, 0.5))
    for k, kind in enumerate(("iron_ore", "gold_block", "diamond_block")):
        ob = VX.cube(f"loot{k}", kind, (cx + 0.5 + (k - 1) * 0.28, cy + 0.5, 1.9 + 0.08 * k), size=0.2)
        MC.pop_in(ob, t0 + 1.4 + 0.25 * k)
        ob.keyframe_insert("location", frame=F(t0 + 1.4 + 0.25 * k + 0.2))
        ob.location.z += 0.5; ob.keyframe_insert("location", frame=F(t1))
    h = MC.hero_at((cx + 0.5, cy - 1.6, 1), yaw=0, tool="sword", tier="stone")
    h.pose(t0 + 0.6, armR=(-60, 0, 0)); h.pose(t0 + 1.0, armR=(-20, 0, 0))
    cam = Cam(lens=30)
    cam.key(t0, (cx + 2.6, cy - 2.6, 2.8), (cx + 0.5, cy + 0.5, 1.4), lens=30)
    cam.key(t1, (cx + 1.8, cy - 1.8, 2.6), (cx + 0.5, cy + 0.5, 1.8), lens=34)
    sfx(t0 + 0.8, "window", 0.5); sfx(t0 + 1.2, "sparkle", 0.9)


@V.shot(59, W_(408), W_(420), "a vila estava muito proxima de uma floresta escura: pan from the village to the dark woods")
def s59():
    t0, t1 = W_(408), W_(420)
    vx, vy = MC.VILLAGE
    g, H, ex = MC.overworld(bounds=(vx - 15, vy - 30, vx + 55, vy + 30), mode="day", sun=(25, -70), village=True,
                            dark_forest=True, tufts=False)
    h = MC.hero_at((vx + 14, vy - 1, 1), yaw=-90, tool="sword", tier="stone")
    h.pose(t0, head=(0, 0, 0)); h.pose(t1 - 2, head=(-5, 0, 10))
    cam = Cam(lens=26)
    cam.key(t0, (vx + 20, vy - 14, 15), (vx + 4, vy, 2), lens=24)
    cam.key(t1, (vx + 18, vy - 12, 12), (vx + 34, vy + 2, 4), lens=26, ease="EASE_IN_OUT")
    sfx(t1 - 3, "wind", 0.6)


@V.shot(60, W_(420), W_(437), "monstros escondidos entre as arvores: inside the dark forest edge, eyes in the gloom")
def s60():
    t0, t1 = W_(420), W_(437)
    g, H, ex = MC.overworld(bounds=(60, -30, 110, 25), mode="night", sun=(40, 60), dark_forest=True, tufts=True, haze=(10, 55),
                            clear=lambda x, y: x < 80 and abs(y + 3) < 3)
    light("dfill", "AREA", (85, -3, 30), energy=60000, color=(0.45, 0.55, 1.0), size=40)
    light("dkey", "POINT", (74, -6, 4), energy=500, color=(0.6, 0.7, 1.0), size=2)
    rnd = random.Random(8)
    for i in range(8):
        kind = ("zombie", "spider", "creeper", "skeleton")[i % 4]
        x, y = rnd.uniform(78, 96), rnd.uniform(-14, 8)
        z = MC.ground_z(H, x, y)
        m = VX.Mob(f"dm{i}", kind, (x, y, z), yaw=90 + rnd.uniform(-30, 30))
        if i % 3 == 0:
            m.walk(t0, t1, (x, y, z), (x - 3, y + rnd.uniform(-2, 2), MC.ground_z(H, x - 3, y)), rate=1.4, zombie=kind == "zombie")
        else:
            MC.idle(m, t0, t1, seed=i)
        if kind == "spider":
            light(f"se{i}", "POINT", (x - 0.6, y, z + 0.6), energy=8, color=(1, 0.1, 0.05), size=0.1)
    cam = Cam(lens=26)
    cam.key(t0, (70, -4, MC.ground_z(H, 70, -4) + 1.8), (90, -3, 1.5), lens=26)
    cam.key(t1, (75, -3, MC.ground_z(H, 75, -3) + 1.6), (92, -3, 1.6), lens=30)
    sfx(t0 + 1, "zombie", 0.6); sfx(t0 + 6, "hiss", 0.3); sfx(t0 + 10, "zombie", 0.5)


@V.shot(61, W_(437), W_(448), "Decidi voltar para minha casa: walking home into the sunset")
def s61():
    t0, t1 = W_(437), W_(448)
    g, H, ex = MC.overworld(bounds=(-20, -25, 50, 30), mode="dusk", sun=(10, -95))
    h = MC.hero_at((30, -3, MC.ground_z(H, 30, -3)), yaw=90, tool="sword", tier="stone")
    h.walk(t0, t1, (30, -3, MC.ground_z(H, 30, -3)), (16, -1, MC.ground_z(H, 16, -1)), rate=2.0)
    cam = Cam(lens=30)
    cam.key(t0, (36, -8, 2.8), (28, -2, 2), lens=30)
    cam.key(t1, (24, -8, 2.4), (14, 0, 2.4), lens=28)


@V.shot(62, W_(448), V.end, "Agora tinha comida suficiente: wide sunset over the river and the hut, food bar full, fade")
def s62():
    t0, t1 = W_(448), V.end
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-45, -40, 45, 50), mode="dusk", sun=(4, -100), shelter="lit")
    for i, (x, y) in enumerate(((sx - 2, sy - 2), (sx + 7, sy - 2), (sx + 2.5, sy - 5))):
        VX.torch(f"lt{i}", (x, y, 1.75), energy=150)
    h = MC.hero_at((sx + 2.5, sy - 5, 1), yaw=0, tool="sword", tier="stone")
    h.walk(t0, t0 + 1.6, (sx + 4, sy - 9, 1), (sx + 2.5, sy - 4, 1), rate=2)
    cam = Cam(lens=24)
    cam.key(t0, (sx - 6, sy - 14, 5), (sx + 2.5, sy, 1.5), lens=24)
    cam.key(t1, (sx - 14, sy - 26, 14), (sx + 2.5, sy + 4, 1.5), lens=24, ease="EASE_IN_OUT")
    MC.fade(t1 - 0.8, t1, 0.0, -9.0)
    hud(t0, t1 - 0.8, hearts=10, food=10, xp=0.5, level=1)
