"""mc30_p7 - parte 7 (final) do video longo "30 dias no Minecraft": dias 27-30 (preparativos e tempestade, a horda
cerca o castelo, o castelo destruido, a ultima batalha e a retrospectiva).  W_(i) = start of word i of audio/words.json."""
import math, random
from shotkit import *
from rbx import core, voxel as VX, mcsets as MC
from mathutils import Vector

V = Video(__file__)
W_ = V.w
EYE = 1.62
G = MC.GATE_Y
WZ = MC.WALK_Z

H27 = dict(hearts=10, food=10, armor=8, xp=0.6, level=31)
H28 = dict(hearts=9, food=8, armor=8, xp=0.7, level=32)
H29 = dict(hearts=5, food=5, armor=5, xp=0.1, level=34)
H30 = dict(hearts=6, food=3, armor=4, xp=0.3, level=34)


def title(t0, t1, txt):
    hud(t0 + 0.1, t1, title=txt)
    sfx(t0 + 0.05, "rise", 0.8); sfx(t0 + 0.17, "thud", 0.6)


def hero(loc, yaw=0, tool="sword", tier="diamond", armour="iron", **kw):
    return MC.hero_at(loc, yaw=yaw, tool=tool, sword=tool is not None, tier=tier, armour=armour, **kw)


def castle_cells():
    """Same castle upgrade as part 6: tall corner towers, gate towers, iron gate."""
    cells = {}
    rnd = random.Random(4)
    for tx, ty in ((-12, -12), (12, -12), (-12, 12), (12, 12)):
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                ring = max(abs(dx), abs(dy)) == 3
                for z in range(10, 17):
                    if ring:
                        cells[(tx + dx, ty + dy, z)] = "bricks" if rnd.random() > 0.15 else "mossy"
                if ring and (dx + dy) % 2 == 0:
                    cells[(tx + dx, ty + dy, 17)] = "bricks"
                if not ring:
                    cells[(tx + dx, ty + dy, 16)] = "dark_planks"
        cells[(tx, ty, 17)] = "glowstone"
    for gx in (-4, 4):
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                for z in range(1, 11):
                    cells[(gx + dx, G - 1 + dy, z)] = "bricks"
            cells[(gx + dx, G - 2, 11)] = "bricks"
    for z in range(1, 5):
        for x in range(-1, 2):
            cells[(x, G, z)] = "iron_block"
    for x in range(-2, 3):
        cells[(x, G, 5)] = "gold_block"
    return cells


RUIN = random.Random(29)
HOLES = [(-10, -6, G), (5, 9, G)]          # day 29: big gaps in the gate wall (x0, x1, y)


def castle(mode="day", sun=(30, -50), ruined=False, edit=None, torches=True, moat=True, gate=True):
    def ed(g):
        for p, k in castle_cells().items():
            if gate or not (abs(p[0]) <= 1 and p[1] == G):
                g[p] = k
        if moat:
            for x in range(-17, 18):
                for y in range(-17, 18):
                    if max(abs(x), abs(y)) in (16, 17) and not (abs(x) <= 1 and y < 0):
                        g[x, y, 0] = "lava"
        if ruined:
            rnd = random.Random(29)
            for x0, x1, y in HOLES:
                for x in range(x0, x1 + 1):
                    top = rnd.randint(0, 2)
                    for z in range(1 + top, 12):
                        for yy in (y, y + 1, y - 1):
                            if g[x, yy, z] in ("bricks", "mossy", "cracked", "cobble", "planks"):
                                g[x, yy, z] = None
            for tx, ty in ((12, -12),):                 # a broken tower top
                for dx in range(-3, 4):
                    for dy in range(-3, 4):
                        for z in range(12, 18):
                            if rnd.random() < 0.7:
                                g[tx + dx, ty + dy, z] = None
            for _ in range(40):
                x, y = rnd.randint(-11, 11), rnd.randint(-11, 11)
                if g[x, y, 0] in ("grass", "gravel"):
                    g[x, y, 0] = "dirt"
        if edit:
            edit(g)
    g, info = MC.fortress_world(mode=mode, damaged=ruined, sun=sun, edit=ed, torches=torches)
    return g


def storm_lights(t0, t1, seed=1, every=2.6, at=None):
    """Lightning: the sky blinks white with a crack of thunder."""
    rnd = random.Random(seed)
    L = light("bolt", "SUN", (0, 0, 60), energy=0, color=(0.8, 0.85, 1.0), rot=(0.3, 0.2, 0))
    d = bpy.data.lights["bolt"]
    times = at if at is not None else []
    if at is None:
        t = t0 + rnd.uniform(0.4, 1.2)
        while t < t1 - 0.3:
            times.append(t); t += every * rnd.uniform(0.7, 1.3)
    d.energy = 0; d.keyframe_insert("energy", frame=F(t0))
    for t in times:
        for dt, e in ((0, 0), (0.04, 9), (0.1, 1), (0.16, 7), (0.32, 0)):
            d.energy = e; d.keyframe_insert("energy", frame=F(t + dt) + (1 if dt == 0 else 0))
        sfx(t + 0.1, "boom", 0.5)
    return times


def rain(c, t0, t1, n=160, r=14, h=14, seed=3):
    """Falling streaks around c, looping."""
    rnd = random.Random(seed)
    m = mat("rain_m", (0.6, 0.68, 0.85), emit=(0.5, 0.6, 0.8), estr=0.6, alpha=0.5)
    for i in range(n):
        x = c[0] + rnd.uniform(-r, r); y = c[1] + rnd.uniform(-r, r)
        ob = core.box(f"rain{i}", (0.03, 0.03, 0.7), (x, y, c[2] + h), m, bev=0)
        per = rnd.uniform(0.5, 0.7)
        off = rnd.uniform(0, per)
        ob.location.z = c[2] + h; ob.keyframe_insert("location", index=2, frame=F(t0 - off))
        ob.location.z = c[2]; ob.keyframe_insert("location", index=2, frame=F(t0 - off + per))
        for fc in core.fcurves(ob.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
            fc.modifiers.new("CYCLES")
    sfx(t0, "wind", 0.5)


def mobs_mix(prefix, n, seed, y_range=(-34, -17), x_range=(-14, 14), t_walk=(0, 25), rate=1.6, target_y=-13.2):
    return MC.horde(n=n, seed=seed, y_range=y_range, x_range=x_range, t_walk=t_walk, rate=rate, target_y=target_y,
                    kinds=["zombie", "skeleton", "zombie", "spider", "creeper", "zombie"], prefix=prefix)


def poof(m, t, loc):
    m.hurt(t); m.vanish(t + 0.5)
    VX.puffs(f"pf_{m.root.name}", (loc[0], loc[1], loc[2] + 0.9), t + 0.5, n=8, radius=0.6, life=0.6, size=0.25,
             color=(0.85, 0.85, 0.85))
    sfx(t, "bonk", 0.5); sfx(t + 0.5, "poof", 0.4)


# ----------------------------------------------------------------------------------------------- DIA 27
@V.shot(1, 0.0, W_(4), "DIA 27 title: the castle at dawn")
def s01():
    t0, t1 = 0.0, W_(4)
    castle(mode="dawn", sun=(8, -70))
    cam = Cam(lens=22)
    cam.key(t0, (32, -42, 24), (0, -2, 4), lens=22)
    cam.key(t1, (29, -39, 22), (0, -2, 4), lens=22)
    title(t0, t1, "DIA 27")


@V.shot(2, W_(4), W_(12), "faltavam apenas tres dias: he stands on the gate tower looking out, push in")
def s02():
    t0, t1 = W_(4), W_(12)
    castle(mode="dawn", sun=(10, -80))
    h = hero((-4, G - 1, 11), yaw=0)
    MC.idle(h, t0, t1, seed=2)
    cam = Cam(lens=26)
    cam.key(t0, (-4, G - 12, 14), (-4, G - 1, 12.4), lens=26)
    cam.key(t1, (-4, G - 6, 13), (-4, G - 1, 12.6), lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, **H27)


@V.shot(3, W_(12), W_(20), "ja tinha enfrentado o Nether: flash of the nether lava sea")
def s03():
    t0, t1 = W_(12), W_(20)
    g = VX.Grid()
    H = MC.nether_land(g, bounds=(-30, -30, 30, 30), seed=8)
    VX.build(g, "nether")
    VX.sky("nether", 30, 0, haze=(25, 110))
    light("nfill", "AREA", (0, 0, 45), energy=6000, color=(1, 0.45, 0.25), size=70)
    gh = VX.Mob("gh", "ghast", (6, 18, 16), yaw=200, scale=1.2)
    MC.hover(gh, t0, t1)
    cam = Cam(lens=22)
    cam.key(t0, (-20, -24, 18), (4, 10, 6), lens=22)
    cam.key(t1, (-12, -24, 16), (8, 12, 8), lens=22)
    MC.fade(t0, t0 + 0.4, -4, 0)
    hud(t0, t1, **H27)


@V.shot(4, W_(20), W_(23), "derrotado o Ender Dragon: the dragon roars over the end island")
def s04():
    t0, t1 = W_(20), W_(23)
    g = VX.Grid()
    H, tops = MC.end_island(g)
    VX.build(g, "end")
    VX.sky("end", 60, 0, haze=(60, 220))
    MC.end_lights()
    d = MC.Dragon("dragon", (10, 6, 22), yaw=120, scale=1.4)
    d.path([(t0, (14, 8, 24), 120), (t1, (-6, -2, 22), 120)])
    d.flap(t0, t1); d.roar(t0 + 0.6)
    cam = Cam(lens=24)
    cam.key(t0, (-34, -36, 18), (6, 4, 20), lens=24)
    cam.key(t1, (-32, -34, 17), (0, 0, 20), lens=26)
    hud(t0, t1, **H27)
    sfx(t0 + 0.6, "aww", 0.8)


@V.shot(5, W_(23), W_(27), "construido uma fortaleza gigantesca: high sweep over the castle")
def s05():
    t0, t1 = W_(23), W_(27)
    castle(mode="day", sun=(35, -50))
    cam = Cam(lens=20)
    cam.key(t0, (-30, -36, 34), (0, 0, 4), lens=20)
    cam.key(t1, (-12, -44, 28), (0, 0, 4), lens=20)
    hud(t0, t1, **H27)


@V.shot(6, W_(27), W_(38), "ainda precisava sobreviver ate o ultimo dia: he walks down into the courtyard, determined")
def s06():
    t0, t1 = W_(27), W_(38)
    castle(mode="day", sun=(30, -60))
    h = hero((0.5, -3.5, 1), yaw=0)
    h.walk(t0, t1 - 2, (0.5, -3.5, 1), (0.5, -8, 1), rate=1.6)
    cam = Cam(lens=26)
    cam.key(t0, (3.5, -10.5, 2.8), (0.5, -4, 2), lens=26)
    cam.key(t1, (2.5, -10.8, 2.2), (0.5, -8, 2.0), lens=32, ease="EASE_IN_OUT")
    hud(t0, t1, **H27)


@V.shot(7, W_(38), W_(51), "organizando baus, equipamentos extras, comida: storage room, items pop up")
def s07():
    t0, t1 = W_(38), W_(51)
    g = VX.Grid()
    g.fill(-8, -6, 0, 8, 6, 0, "planks")
    for x in range(-8, 9):
        for z in range(1, 6):
            g[x, 6, z] = "bricks"
    for y in range(-6, 7):
        for z in range(1, 6):
            g[-8, y, z] = "bricks"; g[8, y, z] = "bricks"
    for x in range(-7, 8):
        for z in (1, 2):
            g[x, 5, z] = "chest"; g.front[(x, 5, z)] = "chest_front"
    g[-2, 1, 1] = "crafting"; g[2, 1, 1] = "furnace"
    VX.build(g, "room")
    VX.sky("night", 30, 0, haze=(30, 120))
    for i, x in enumerate((-6, 0, 6)):
        VX.torch(f"st{i}", (x, 4.5, 3.4), energy=100)
    light("rf", "AREA", (0, -3, 7), energy=900, color=(1, 0.85, 0.7), size=12)
    h = hero((0.5, -0.8, 1), yaw=180, tool=None)
    for k in range(int((t1 - t0) / 0.6)):
        h.swing(t0 + 0.3 + k * 0.6)
    rnd = random.Random(7)
    for i, (w, tier) in enumerate((("sword", "diamond"), ("pick", "iron"), ("axe", "iron"), ("bow", "iron"),
                                   ("shield", "iron"), ("arrow", "iron"), ("sword", "iron"), ("pick", "diamond"))):
        it = VX.item(f"it{i}", w, tier=tier, px=0.04)
        x = -3.5 + i
        tt = t0 + 0.6 + i * (t1 - t0 - 2) / 8
        it.location = (x, 1.6, 2.6); it.rotation_euler = (1.57, 0, 0)
        MC.appear(it, tt)
        it.keyframe_insert("location", frame=F(tt))
        it.location = (x, 1.6, 2.9); it.keyframe_insert("location", frame=F(tt + 0.3))
        it.location = (x, 1.6, 2.7); it.keyframe_insert("location", frame=F(tt + 0.6))
        sfx(tt, "pop", 0.4)
    for i in range(6):
        b = VX.cube(f"food{i}", "hay", (-5.5 + i * 0.6, 3.6, 0.8), size=0.5)
        MC.pop_in(b, t0 + 2 + i * 0.9)
    cam = Cam(lens=26)
    cam.key(t0, (-4, -5.5, 3.4), (0, 1.5, 2), lens=26)
    cam.key(t1, (4, -5.5, 3.2), (0, 1.5, 2), lens=26, ease="EASE_IN_OUT")
    hud(t0, t1, **H27)


@V.shot(8, W_(51), W_(62), "reparei as partes danificadas e reforcei os portoes: blocks fill a crack, gate shines")
def s08():
    t0, t1 = W_(51), W_(62)
    cells = [(x, G, z) for z in range(2, 6) for x in range(6, 11)]
    def ed(g):
        for p in cells:
            g[p] = "bricks"
        MC.place_blocks("fx", g, cells, t0 + 0.3, t0 + 6)
    castle(mode="day", sun=(30, -60), edit=ed, moat=True)
    h = hero((8.5, G - 3, 1), yaw=180, tool=None)
    for k in range(10):
        h.swing(t0 + 0.4 + k * 0.56)
    VX.puffs("gfx", (0.5, G - 0.6, 3), t0 + 7.5, n=12, radius=1.4, life=0.8, size=0.12, color=(1, 1, 0.9))
    cam = Cam(lens=24)
    cam.key(t0, (13, G - 9, 3.6), (8.5, G, 3.4), lens=24)
    cam.key(t0 + 6.5, (8, G - 10, 3.2), (4, G, 3), lens=24)
    cam.key(t1, (2, G - 8, 2.8), (0.5, G, 3), lens=28, ease="EASE_IN_OUT")
    hud(t0, t1, **H27)
    sfx(t0 + 7.5, "clink", 0.8)


@V.shot(9, W_(62), W_(71), "subi na muralha para observar o horizonte: he climbs onto the wall, wide behind him")
def s09():
    t0, t1 = W_(62), W_(71)
    castle(mode="dusk", sun=(10, -80))
    h = hero((-6, G + 1.5, WZ), yaw=0)
    h.walk(t0, t0 + 3, (-8, G + 1.5, WZ), (-3, G + 1.5, WZ), rate=1.6)
    h.at(t0 + 3.2, yaw=0)
    cam = Cam(lens=24)
    cam.key(t0, (-3, G + 9, WZ + 3), (-5, G + 1, WZ + 1.4), lens=24)
    cam.key(t1, (-3, G + 6, WZ + 2.4), (-3, G - 30, WZ), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H27)
    sfx(t0 + 3.5, "wind", 0.4)


@V.shot(10, W_(71), W_(82), "o ceu escurecendo, uma tempestade: storm rolls in, lightning")
def s10():
    t0, t1 = W_(71), W_(82)
    castle(mode="storm", sun=(10, -80))
    rain((0, -20, 0), t0, t1, n=120, r=22, h=20)
    storm_lights(t0, t1, every=3.0)
    cam = Cam(lens=20)
    cam.key(t0, (6, 10, 16), (0, -40, 10), lens=20)
    cam.key(t1, (4, 8, 15), (0, -40, 14), lens=20)
    hud(t0, t1, **H27)


@V.shot(11, W_(82), W_(88), "uma sensacao muito ruim: push on his face in the rain")
def s11():
    t0, t1 = W_(82), W_(88)
    castle(mode="storm", sun=(10, -80))
    h = hero((-7.5, G + 1.5, WZ), yaw=0)
    h.pose(t0, head=(-5, 0, 0)); h.pose(t1, head=(0, 0, 10))
    rain((-7.5, G, WZ), t0, t1, n=90, r=6, h=8)
    storm_lights(t0, t1, at=[t0 + 2.6])
    cam = Cam(lens=30)
    cam.key(t0, (-7.5, G - 2.5, WZ + 1.9), (-7.5, G + 1.5, WZ + 1.5), lens=30)
    cam.key(t1, (-7.5, G - 1.2, WZ + 1.8), (-7.5, G + 1.5, WZ + 1.55), lens=38, ease="EASE_IN")
    MC.fade(t1 - 0.8, t1)
    hud(t0, t1, **H27)


# ----------------------------------------------------------------------------------------------- DIA 28
@V.shot(12, W_(88), W_(92), "DIA 28 title: dark storm over the castle")
def s12():
    t0, t1 = W_(88), W_(92)
    castle(mode="storm", sun=(8, -80))
    storm_lights(t0, t1, at=[t0 + 1.0])
    cam = Cam(lens=22)
    cam.key(t0, (-32, -42, 24), (0, -2, 4), lens=22)
    cam.key(t1, (-29, -39, 22), (0, -2, 4), lens=22)
    title(t0, t1, "DIA 28")


@V.shot(13, W_(92), W_(105), "olhei para fora, nao consegui acreditar: over his shoulder, the field fills with dark shapes")
def s13():
    t0, t1 = W_(92), W_(105)
    castle(mode="night", sun=(30, 60))
    mobs_mix("m", 40, 3, y_range=(-60, -30), x_range=(-30, 30), t_walk=(t0, t1 + 20), rate=1.4)
    h = hero((0.5, G + 1.5, WZ), yaw=0)
    h.pose(t0 + 3, head=(-10, 0, 0))
    storm_lights(t0, t1, every=4.0)
    cam = Cam(lens=26)
    cam.key(t0, (1.6, G + 4.5, WZ + 2.2), (0.5, G - 20, WZ - 3), lens=26)
    cam.key(t1, (1.4, G + 3.8, WZ + 2.0), (0.5, G - 34, 1), lens=40, ease="EASE_IN_OUT")
    hud(t0, t1, **H28)
    sfx(t0 + 2, "zombie", 0.6); sfx(t0 + 6, "zombie", 0.5)


@V.shot(14, W_(105), W_(115), "uma horda inteira vindo: wide, the horde marches toward the castle")
def s14():
    t0, t1 = W_(105), W_(115)
    castle(mode="night", sun=(30, 60))
    mobs_mix("m", 46, 5, y_range=(-52, -24), x_range=(-28, 28), t_walk=(t0 - 6, t1 + 10), rate=1.5)
    cam = Cam(lens=22)
    cam.key(t0, (-30, -60, 18), (0, -30, 2), lens=22)
    cam.key(t1, (-22, -58, 14), (0, -24, 2), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H28)
    sfx(t0, "crowd", 0.5); sfx(t0 + 3, "zombie", 0.6)


@V.shot(15, W_(115), W_(121), "zumbis, esqueletos, aranhas e Creepers: low dolly along the front line")
def s15():
    t0, t1 = W_(115), W_(121)
    castle(mode="night", sun=(30, 60))
    kinds = ["zombie", "skeleton", "spider", "creeper", "zombie", "skeleton", "spider", "creeper"]
    for i, k in enumerate(kinds):
        x = -10 + i * 3
        m = VX.Mob(f"f{i}", k, (x, -30, 1), yaw=180)
        m.walk(t0, t1, (x, -31, 1), (x, -28, 1), rate=1.4, zombie=k == "zombie")
    VX.torch("ft", (-6, -26, 1.3), energy=200); VX.torch("ft2", (6, -26, 1.3), energy=200)
    cam = Cam(lens=28)
    cam.key(t0, (-12, -24.5, 1.6), (-9, -30, 1.4), lens=28)
    cam.key(t1, (10, -24.5, 1.6), (12, -30, 1.4), lens=28)
    hud(t0, t1, **H28)
    sfx(t0 + 0.3, "zombie", 0.5); sfx(t0 + 2.2, "hiss", 0.4)


@V.shot(16, W_(121), W_(127), "todos avancavam para minha base: top-down, the ring of monsters closes in")
def s16():
    t0, t1 = W_(121), W_(127)
    castle(mode="night", sun=(30, 60))
    MC.ring(n=40, seed=11, r=(20, 34), t=(t0 - 4, t1 + 6))
    cam = Cam(lens=20)
    cam.key(t0, (0.5, -20, 60), (0.5, 0, 0), lens=20)
    cam.key(t1, (0.5, -16, 52), (0.5, 0, 0), lens=20)
    hud(t0, t1, **H28)


@V.shot(17, W_(127), W_(132), "comecei a defender as muralhas: he shoots arrows from the wall")
def s17():
    t0, t1 = W_(127), W_(132)
    castle(mode="night", sun=(30, 60))
    zs = mobs_mix("m", 18, 6, y_range=(-30, -18), x_range=(-10, 10), t_walk=(t0 - 6, t1 + 6), rate=1.5)
    h = hero((-8, G + 1.5, WZ), yaw=0, tool=None)
    bow = VX.item("bow", "bow"); h.hold(bow)
    for k in range(4):
        tt = t0 + 0.4 + k * 1.1
        h.pose(tt - 0.3, armR=(-90, 0, 0), armL=(-90, 0, 20)); h.pose(tt, armR=(-80, 0, 0), armL=(-90, 0, 0))
        tgt = Vector(zs[k * 3].root.location)
        MC.arrow(f"ha{k}", (-8, G + 0.5, WZ + 1.5), (tgt.x, -22 + k, 1.5), tt, tt + 0.5)
    cam = Cam(lens=24)
    cam.key(t0, (-10.5, G + 4, WZ + 2.6), (-6, G - 10, WZ - 2), lens=24)
    cam.key(t1, (-11, G + 3, WZ + 2.4), (-5, G - 14, 2), lens=24)
    hud(t0, t1, cross=False, **H28)


@V.shot(18, W_(132), W_(136), "os esqueletos disparavam flechas: skeletons fire, arrows thunk into the wall")
def s18():
    t0, t1 = W_(132), W_(136)
    castle(mode="night", sun=(30, 60))
    for i in range(5):
        x = -8 + i * 4
        s = VX.Mob(f"sk{i}", "skeleton", (x, -24, 1), yaw=180)
        s.hold(VX.item(f"skb{i}", "bow"))
        s.pose(t0 + 0.2 + i * 0.3, armR=(-90, 0, 0), armL=(-90, 0, 10))
        MC.arrow(f"sa{i}", (x, -23.4, 2.4), (x + 0.3, G - 0.4, 3 + i % 3), t0 + 0.4 + i * 0.4, t0 + 0.9 + i * 0.4, sound=i % 2 == 0)
    cam = Cam(lens=26)
    cam.key(t0, (10, G - 4, 4), (0, -20, 2), lens=26)
    cam.key(t1, (9, G - 4.5, 4.4), (0, G, 3), lens=26)
    hud(t0, t1, **H28)


@V.shot(19, W_(136), W_(144), "os zumbis tentavam alcancar os portoes: zombies pound on the iron gate")
def s19():
    t0, t1 = W_(136), W_(144)
    castle(mode="night", sun=(30, 60))
    for i in range(6):
        x = -1.2 + (i % 3) * 1.2
        y = G - 1.2 - (i // 3) * 1.1
        z = VX.Mob(f"zg{i}", "zombie", (x, y, 1), yaw=180)
        MC.pound(z, t0, t1, rate=2.4 + i * 0.2)
    cam = Cam(lens=24)
    cam.key(t0, (4.5, G - 7, 1.8), (0.5, G, 2.2), lens=24)
    cam.key(t1, (-3.5, G - 6.5, 2.2), (0.5, G, 2.4), lens=24, ease="EASE_IN_OUT")
    MC.shake(cam, t0, t1, amp=0.008, decay=False)
    hud(t0, t1, **H28)
    for k in range(6):
        sfx(t0 + 0.3 + k * 1.2, "bonk", 0.45)


@V.shot(20, W_(144), W_(149), "Creepers explodiam perto das paredes: a creeper blasts a chunk of wall")
def s20():
    t0, t1 = W_(144), W_(149)
    tb = t0 + 1.2
    def ed(g):
        cells = [(x, y, z) for x in range(-10, -6) for y in (G, G + 1) for z in range(1, 5) if g[x, y, z]]
        MC.blast(g, cells, tb, (-8, G - 1.5, 1.5), push=6, up=5, seed=8)
    castle(mode="night", sun=(30, 60), edit=ed)
    c = VX.Mob("cr", "creeper", (-8, G - 1.5, 1), yaw=180)
    c.fuse(t0, tb, pulses=4); c.vanish(tb)
    cam = Cam(lens=24)
    cam.key(t0, (0, G - 12, 4), (-8, G, 2.5), lens=24)
    cam.key(t1, (2, G - 15, 5), (-8, G, 2.5), lens=24)
    MC.explosion("ex", (-8, G - 1.5, 1.5), tb, cam=cam, big=1.0)
    MC.white_flash(cam, tb, peak=20, dur=0.2)
    hud(t0, t1, **H28)


@V.shot(21, W_(149), W_(158), "atacada por todos os lados: high orbit, mobs on all sides, fires")
def s21():
    t0, t1 = W_(149), W_(158)
    castle(mode="night", sun=(30, 60))
    MC.ring(n=44, seed=21, r=(15, 26), t=(t0 - 2, t1 + 4))
    for i, (x, y) in enumerate(((-13, -4), (13, 6), (-5, 13), (8, -13))):
        fx.fire_cluster(f"wf{i}", (x, y, 3), spread=(1.2, 1.2, 0), n=3, h=(1.2, 2.2), w=(0.8, 1.3), seed=i + 3)
        light(f"wfl{i}", "POINT", (x, y, 4.5), energy=700, color=(1, 0.45, 0.15), size=1.0)
    cam = Cam(lens=22)
    cam.orbit(t0, t1, (0, 0, 3), 40, -30, 40, pitch=34, lens=22, steps=6)
    hud(t0, t1, **H28)
    sfx(t0, "crowd", 0.5)


@V.shot(22, W_(158), W_(170), "derrotar varios, mas nao tinha fim: on the gate tower he slashes mobs that climb")
def s22():
    t0, t1 = W_(158), W_(170)
    castle(mode="night", sun=(30, 60))
    h = hero((1.5, G + 1.5, WZ), yaw=0)
    zs = []
    for k in range(6):
        tk = t0 + 0.6 + k * 1.8
        x = 1.5 + (k % 2 - 0.5) * 1.6
        z = VX.Mob(f"zc{k}", "zombie" if k % 3 else "skeleton", (x, G - 1, WZ), yaw=180)
        z.at(t0, loc=(x, G - 1, 1)); z.at(tk - 0.6, loc=(x, G - 1, 1)); z.at(tk - 0.1, loc=(x, G - 0.2, WZ))
        MC.appear(z, tk - 0.6)
        h.swing(tk, big=True)
        poof(z, tk + 0.05, (x, G - 0.2, WZ))
    mobs_mix("m", 20, 9, y_range=(-34, -18), x_range=(-12, 12), t_walk=(t0 - 8, t1 + 4), rate=1.4)
    cam = Cam(lens=24)
    cam.key(t0, (4.5, G + 5, WZ + 2.6), (1, G - 2, WZ + 0.8), lens=24)
    cam.key(t1, (-2, G + 5, WZ + 2.8), (1.5, G - 4, WZ), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=9, hearts1=6, food=8, food1=6, armor=8, armor1=6, xp=0.7, xp1=1.0, level=32)


@V.shot(23, W_(170), W_(175), "passei a noite inteira lutando: time-lapse, the moon arcs over the battle")
def s23():
    t0, t1 = W_(170), W_(175)
    castle(mode="night", sun=(30, 60))
    sun = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    for s in sun[:1]:
        for k, (el, az) in enumerate(((20, 100), (60, 0), (15, -100))):
            s.rotation_euler = (math.radians(90 - el), 0, math.radians(az)); s.keyframe_insert("rotation_euler", frame=F(t0 + (t1 - t0) * k / 2))
    MC.ring(n=30, seed=23, r=(14, 24), t=(t0, t1 + 4))
    cam = Cam(lens=20)
    cam.orbit(t0, t1, (0, 0, 3), 44, 140, 220, pitch=22, lens=20, steps=4)
    hud(t0, t1, hearts=6, food=6, armor=6, xp=0.2, level=33)
    for k in range(5):
        sfx(t0 + k, "clink", 0.3)


@V.shot(24, W_(175), W_(190), "o sol comecou a nascer, a batalha nao tinha terminado: dawn, mobs still at the walls")
def s24():
    t0, t1 = W_(175), W_(190)
    castle(mode="dawn", sun=(4, -80))
    zs = mobs_mix("m", 22, 12, y_range=(-28, -16), x_range=(-12, 12), t_walk=(t0 - 10, t1), rate=1.3)
    h = hero((0.5, G + 1.5, WZ), yaw=0)
    h.pose(t0 + 1, head=(-10, 0, 0)); h.pose(t0 + 5, head=(5, 0, 20))
    cam = Cam(lens=24)
    cam.key(t0, (0.5, G + 5, WZ + 4), (0.5, G - 20, 0), lens=22)
    cam.key(t1, (4, G + 3, WZ + 2), (0.5, G + 1.5, WZ + 1.5), lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=6, food=5, armor=6, xp=0.2, level=33)
    sfx(t0 + 3, "zombie", 0.5)


# ----------------------------------------------------------------------------------------------- DIA 29
@V.shot(25, W_(190), W_(194), "DIA 29 title: the wrecked castle, smoke")
def s25():
    t0, t1 = W_(190), W_(194)
    castle(mode="dawn", sun=(8, -70), ruined=True)
    VX.puffs("sm", (-8, G, 6), t0, n=12, radius=4, life=6, size=1.4, color=(0.35, 0.35, 0.35))
    cam = Cam(lens=22)
    cam.key(t0, (30, -42, 22), (0, -2, 4), lens=22)
    cam.key(t1, (27, -39, 20), (0, -2, 4), lens=22)
    title(t0, t1, "DIA 29")


@V.shot(26, W_(194), W_(201), "fiquei completamente desesperado: he walks out of the keep, stops, hands on head")
def s26():
    t0, t1 = W_(194), W_(201)
    castle(mode="day", sun=(20, -70), ruined=True)
    h = hero((0.5, -2.5, 1), yaw=0, cracked=True)
    h.walk(t0, t0 + 2.5, (0.5, -2.5, 1), (0.5, -6, 1), rate=1.4)
    h.pose(t0 + 3, armR=(-160, 0, 20), armL=(-160, 0, -20), head=(15, 0, 0))
    cam = Cam(lens=28)
    cam.key(t0, (0.5, -11, 2.4), (0.5, -4, 2), lens=28)
    cam.key(t1, (0.5, -9.4, 2.0), (0.5, -6, 2.0), lens=34, ease="EASE_IN_OUT")
    hud(t0, t1, **H29)
    sfx(t0 + 3, "aww", 0.5)


@V.shot(27, W_(201), W_(216), "buracos enormes, recursos espalhados: slow crane past the gaps, items on the ground")
def s27():
    t0, t1 = W_(201), W_(216)
    castle(mode="day", sun=(20, -70), ruined=True)
    rnd = random.Random(5)
    for i in range(14):
        w = rnd.choice(["sword", "pick", "axe", "arrow", "bow", "shield"])
        it = VX.item(f"sp{i}", w, tier=rnd.choice(["iron", "diamond", "gold"]), px=0.035)
        it.location = (rnd.uniform(-10, 10), rnd.uniform(-10, -2), 1.05); it.rotation_euler = (1.57, 0, rnd.uniform(0, 6))
    for i in range(10):
        VX.cube(f"rb{i}", rnd.choice(["bricks", "mossy", "cracked", "gold_block", "chest"]), (rnd.uniform(-11, 11), rnd.uniform(-11, -3), 1.25), size=0.5)
    VX.puffs("sm", (-8, G, 6), t0, n=10, radius=4, life=8, size=1.2, color=(0.4, 0.4, 0.4))
    cam = Cam(lens=22)
    cam.key(t0, (-9, -5, 3), (-8, G, 3), lens=22)
    cam.key(t1, (9, -5, 8), (7, G, 4), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H29)
    sfx(t0, "wind", 0.5)


@V.shot(28, W_(216), W_(224), "alguns monstros ainda dentro do patio: zombies wander in the courtyard")
def s28():
    t0, t1 = W_(216), W_(224)
    castle(mode="day", sun=(15, -70), ruined=True)
    for i, (a, b) in enumerate((((-7, -9), (-3, -5)), ((6, -5), (2, -10)), ((-2, -10), (3, -7)))):
        z = VX.Mob(f"zi{i}", "zombie" if i != 1 else "spider", (a[0], a[1], 1))
        z.walk(t0, t1, (a[0], a[1], 1), (b[0], b[1], 1), rate=1.1, zombie=i != 1)
    cam = Cam(lens=24)
    cam.key(t0, (-9, -3.6, 5), (0, -8, 1.4), lens=24)
    cam.key(t1, (-7, -3.6, 4.5), (0, -8, 1.4), lens=24)
    hud(t0, t1, **H29)
    sfx(t0 + 1, "zombie", 0.6)


@V.shot(29, W_(224), W_(238), "tantos dias construindo... quase tudo destruido: he sits on rubble, slow pull back")
def s29():
    t0, t1 = W_(224), W_(238)
    castle(mode="day", sun=(15, -70), ruined=True)
    h = hero((-8, -8, 1), yaw=0, cracked=True, tool=None)
    h.at(t0, loc=(-8, -8, 0.6))
    h.pose(t0, legR=(-90, 0, 0), legL=(-90, 0, 0), head=(20, 0, 0), armR=(-30, 0, 0), armL=(-30, 0, 0))
    VX.cube("seat", "cobble", (-8, -7.9, 0.25), size=0.5)
    cam = Cam(lens=30)
    cam.key(t0, (-8, -10.8, 1.6), (-8, -8, 1.4), lens=30)
    cam.key(t1, (-3, -10.6, 7), (-8, -6, 2), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H29)


@V.shot(30, W_(238), W_(242), "Mas nao podia desistir: he stands up, grips the sword")
def s30():
    t0, t1 = W_(238), W_(242)
    castle(mode="day", sun=(18, -70), ruined=True)
    h = hero((-8, -8, 0.6), yaw=0, cracked=True)
    h.pose(t0, legR=(-90, 0, 0), legL=(-90, 0, 0), head=(20, 0, 0))
    h.pose(t0 + 0.8, legR=(0, 0, 0), legL=(0, 0, 0), head=(-5, 0, 0), armR=(-60, 0, 0))
    h.at(t0, loc=(-8, -8, 0.6)); h.at(t0 + 0.8, loc=(-8, -8, 1))
    cam = Cam(lens=26)
    cam.key(t0, (-8, -10.8, 1.2), (-8, -8, 1.6), lens=26)
    cam.key(t1, (-8, -10.6, 1.0), (-8, -8, 2.4), lens=24)
    hud(t0, t1, **H29)
    sfx(t0 + 0.8, "clink", 0.6)


@V.shot(31, W_(242), W_(259), "recolhi equipamentos e comecei a reparar: POV picking up and placing blocks in the gap")
def s31():
    t0, t1 = W_(242), W_(259)
    cells = [(x, G, z) for z in range(1, 5) for x in range(5, 10)]
    def ed(g):
        for p in cells:
            g[p] = "cobble"
        MC.place_blocks("fix", g, cells, t0 + 3, t1 - 0.6)
    castle(mode="day", sun=(20, -70), ruined=True, edit=ed)
    eye = Vector((7.5, G + 4.5, 1 + EYE))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (7.5, G + 2, 0.6), lens=24)
    cam.key(t0 + 2.4, tuple(eye), (5.5, G, 1.5), lens=24)
    cam.key(t1, tuple(eye), (9, G, 4.2), lens=24)
    grip = MC.pov_arm(cam, what=None, block="cobble")
    MC.swing_pov(grip, [t0 + 3 + i * (t1 - t0 - 3.6) / len(cells) for i in range(0, len(cells), 2)], sound=False)
    for i in range(3):
        it = VX.item(f"pk{i}", ("sword", "shield", "bow")[i], px=0.035)
        it.location = (6.5 + i, G + 2.5, 1.05); it.rotation_euler = (1.57, 0, i)
        MC.appear(it, t0)
        it.hide_render = True; it.keyframe_insert("hide_render", frame=F(t0 + 0.6 + i * 0.5))
        sfx(t0 + 0.6 + i * 0.5, "pop", 0.5)
    hud(t0, t1, cross=True, **H29)


@V.shot(32, W_(259), W_(264), "proteger o portao principal: the iron gate is rebuilt, gold trim")
def s32():
    t0, t1 = W_(259), W_(264)
    gate = [(x, G, z) for z in range(1, 6) for x in range(-1, 2)]
    def ed(g):
        for p in gate:
            g[p] = "iron_block" if p[2] < 5 else "gold_block"
        MC.place_blocks("gt", g, gate, t0 + 0.3, t1 - 1.2)
    castle(mode="day", sun=(20, -70), ruined=True, edit=ed)
    cam = Cam(lens=24)
    cam.key(t0, (0.5, G - 7, 2.4), (0.5, G, 2.8), lens=24)
    cam.key(t1, (2, G - 6, 2.2), (0.5, G, 2.8), lens=26)
    hud(t0, t1, **H29)
    sfx(t1 - 1, "clink", 0.8)


@V.shot(33, W_(264), W_(274), "monstros se aproximando novamente: dusk, a new wave over the hills")
def s33():
    t0, t1 = W_(264), W_(274)
    castle(mode="dusk", sun=(4, -80), ruined=True)
    mobs_mix("m", 36, 33, y_range=(-60, -34), x_range=(-30, 30), t_walk=(t0, t1 + 12), rate=1.4)
    h = hero((-4, G - 1, 11), yaw=0, cracked=True)
    cam = Cam(lens=30)
    cam.key(t0, (-2, G + 2.5, 13), (-4, G - 30, 4), lens=30)
    cam.key(t1, (-2.3, G + 2, 12.8), (-4, G - 44, 1), lens=44, ease="EASE_IN_OUT")
    hud(t0, t1, **H29)
    sfx(t0 + 2, "zombie", 0.5)


@V.shot(34, W_(274), W_(290), "mais um dia, nao pretendia morrer agora: he raises his sword on the tower, sunset")
def s34():
    t0, t1 = W_(274), W_(290)
    castle(mode="dusk", sun=(3, -80), ruined=True)
    h = hero((-4, G - 1, 11), yaw=0, cracked=True)
    h.pose(t0 + 6, armR=(-170, 0, 0), head=(-10, 0, 0))
    cam = Cam(lens=26)
    cam.orbit(t0, t1, (-4, G - 1, 12.4), 6, -40, 30, pitch=-6, lens=26, steps=4)
    MC.fade(t1 - 1.0, t1)
    hud(t0, t1 - 1, **H29)
    sfx(t0 + 6, "clink", 0.7)


# ----------------------------------------------------------------------------------------------- DIA 30
@V.shot(35, W_(290), W_(296), "DIA 30 title: last day, sky red")
def s35():
    t0, t1 = W_(290), W_(296)
    castle(mode="dawn", sun=(5, -60), ruined=True)
    cam = Cam(lens=22)
    cam.key(t0, (-32, -42, 24), (0, -2, 4), lens=22)
    cam.key(t1, (-29, -39, 22), (0, -2, 4), lens=22)
    title(t0, t1, "DIA 30")


@V.shot(36, W_(296), W_(311), "cansado, fortaleza destruida, recursos acabado: empty chest, broken armour, slow track")
def s36():
    t0, t1 = W_(296), W_(311)
    castle(mode="dawn", sun=(8, -70), ruined=True)
    h = hero((6.5, 4.6, 1), yaw=180, cracked=True)
    h.pose(t0 + 1, head=(25, 0, 0), armR=(-60, 0, 0))
    VX.puffs("dust", (6.5, 6.5, 2), t0 + 3, n=6, radius=0.5, life=0.8, size=0.15, color=(0.6, 0.55, 0.5))
    cam = Cam(lens=28)
    cam.key(t0, (10, 3.4, 2.8), (6.8, 5.6, 1.5), lens=28)
    cam.key(t1, (9.4, 2.6, 2.5), (6.6, 5.4, 1.6), lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, **H30)
    sfx(t0 + 1, "door", 0.6)


@V.shot(37, W_(311), W_(315), "mas ainda estava vivo: close on the hearts / his face, he looks up")
def s37():
    t0, t1 = W_(311), W_(315)
    castle(mode="dawn", sun=(10, -70), ruined=True)
    h = hero((6.5, 4.6, 1), yaw=0, cracked=True)
    h.pose(t0, head=(25, 0, 0)); h.pose(t0 + 1.2, head=(-5, 0, 0))
    cam = Cam(lens=34)
    cam.push(t0, t1, (6.5, 4.6, 2.4), 3.0, 2.0, yaw=0, pitch=2, lens=34, lens1=40)
    hud(t0, t1, **H30)
    sfx(t0 + 1.2, "ding", 0.4)


@V.shot(38, W_(315), W_(327), "espada, escudo, enfrentar os ultimos: gear up, he walks forward, low hero shot")
def s38():
    t0, t1 = W_(315), W_(327)
    castle(mode="day", sun=(14, -70), ruined=True)
    h = hero((0.5, -4.5, 1), yaw=0, cracked=True)
    h.hold(VX.item("shield", "shield"), arm="armL")
    h.pose(t0 + 0.6, armR=(-100, 0, 0)); h.pose(t0 + 1.6, armL=(-70, 0, 30)); h.pose(t0 + 3, armR=(-20, 0, 0), armL=(-30, 0, 10))
    h.walk(t0 + 3.5, t1, (0.5, -4.5, 1), (0.5, -8.5, 1), rate=1.4)
    cam = Cam(lens=22)
    cam.key(t0, (1.6, -8.5, 1.4), (0.5, -4.5, 2.2), lens=22)
    cam.key(t1, (1.6, -11.0, 1.2), (0.5, -8.5, 2.2), lens=22)
    hud(t0, t1, **H30)
    sfx(t0 + 0.6, "clink", 0.6); sfx(t0 + 1.6, "clink", 0.5)


@V.shot(39, W_(327), W_(334), "a batalha dentro da propria fortaleza: wide courtyard, mobs pour through the gaps")
def s39():
    t0, t1 = W_(327), W_(334)
    castle(mode="day", sun=(14, -70), ruined=True)
    rnd = random.Random(39)
    for i in range(14):
        x0 = rnd.choice((-8, 7)) + rnd.uniform(-1.5, 1.5)
        m = VX.Mob(f"in{i}", rnd.choice(["zombie", "zombie", "skeleton", "spider"]), (x0, G - 4, 1))
        m.walk(t0 + i * 0.3, t1, (x0, G - 4 - rnd.uniform(0, 4), 1), (x0 * 0.5, G + 3 + rnd.uniform(0, 2), 1), rate=1.6, zombie=True)
    h = hero((0.5, -5, 1), yaw=0, cracked=True)
    h.hold(VX.item("shield", "shield"), arm="armL")
    cam = Cam(lens=22)
    cam.key(t0, (0.5, -3.6, 6.5), (0.5, -11, 1), lens=22)
    cam.key(t1, (3, -3.6, 6), (0.5, -11, 1), lens=22)
    hud(t0, t1, **H30)
    sfx(t0, "crowd", 0.5)


@V.shot(40, W_(334), W_(343), "derrotar os zumbis do patio: fast sword fight, zombies poof")
def s40():
    t0, t1 = W_(334), W_(343)
    castle(mode="day", sun=(14, -70), ruined=True)
    h = hero((0.5, -6, 1), yaw=0, cracked=True)
    h.hold(VX.item("shield", "shield"), arm="armL")
    spots = [(0.5, -7.6), (-1.0, -7.2), (2.0, -7.4), (0.0, -7.8)]
    for k, (x, y) in enumerate(spots):
        tk = t0 + 0.8 + k * 1.9
        z = VX.Mob(f"zf{k}", "zombie", (x, y - 4, 1))
        z.walk(t0, tk, (x, y - 3, 1), (x, y, 1), rate=1.6, zombie=True)
        h.at(tk - 0.2, yaw=math.degrees(math.atan2(-(x - 0.5), (y + 6))) + 180)
        h.swing(tk, big=True)
        poof(z, tk + 0.05, (x, y, 1))
    cam = Cam(lens=26)
    cam.key(t0, (4.5, -3.6, 2.6), (0.5, -7, 1.6), lens=26)
    cam.key(t1, (-3.5, -3.6, 2.4), (0.5, -7, 1.6), lens=26, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=6, hearts1=4, food=3, armor=4, xp=0.3, xp1=0.8, level=34)


@V.shot(41, W_(343), W_(350), "escapei de uma explosao de Creeper: he dives away as it blows")
def s41():
    t0, t1 = W_(343), W_(350)
    tb = t0 + 2.2
    castle(mode="day", sun=(14, -70), ruined=True)
    c = VX.Mob("cr", "creeper", (2, -9.5, 1), yaw=180)
    c.walk(t0, t0 + 1.2, (2, -11, 1), (2, -9.5, 1), rate=1.2)
    c.fuse(t0 + 1.2, tb, pulses=4); c.vanish(tb)
    h = hero((2, -7.5, 1), yaw=0, cracked=True)
    h.at(t0 + 1.3, yaw=270)
    h.walk(t0 + 1.4, tb, (2, -7.5, 1), (5.5, -6.5, 1), rate=3.6, swing=55)
    h.at(tb + 0.1, loc=(5.5, -6.5, 1)); h.at(tb + 0.5, loc=(7.5, -6, 1.8)); h.at(tb + 0.8, loc=(8.5, -5.8, 1))
    h.hurt(tb + 0.1)
    cam = Cam(lens=22)
    cam.key(t0, (10.5, -9.5, 2.6), (3, -8, 1.6), lens=22)
    cam.key(t1, (10.8, -10.5, 3.2), (5, -7, 1.6), lens=22)
    MC.explosion("ex", (2, -9.5, 1.5), tb, cam=cam, big=1.0)
    VX.debris("dirt", (2, -9.5, 1), "dirt", n=12, t=tb, speed=5, up=4, seed=2)
    hud(t0, tb, hearts=4, food=3, armor=4, xp=0.8, level=34)
    hud(tb, t1, hearts=4, hearts1=2, food=3, armor=4, armor1=2, xp=0.8, level=34, hurt_at=tb + 0.1)
    sfx(t0 + 1.2, "hiss", 0.9)


@V.shot(42, W_(350), W_(356), "eliminar os ultimos inimigos: last skeleton, one big swing, slow-mo")
def s42():
    t0, t1 = W_(350), W_(356)
    castle(mode="day", sun=(14, -70), ruined=True)
    h = hero((0.5, -6, 1), yaw=0, cracked=True)
    s = VX.Mob("sk", "skeleton", (0.5, -7.6, 1), yaw=180)
    s.hold(VX.item("skb", "bow"))
    tk = t0 + 1.8
    h.walk(t0, tk - 0.2, (0.5, -4.5, 1), (0.5, -6.4, 1), rate=2.4)
    h.swing(tk, big=True, dur=0.6)
    poof(s, tk + 0.1, (0.5, -7.6, 1))
    cam = Cam(lens=26)
    cam.key(t0, (3.5, -7, 1.6), (0.5, -7, 1.6), lens=26)
    cam.key(tk, (3.0, -6.8, 1.5), (0.5, -7, 1.7), lens=32)
    cam.key(t1, (4.5, -5.5, 2.4), (0.5, -6.5, 1.6), lens=26)
    MC.white_flash(cam, tk + 0.1, peak=6, dur=0.2)
    hud(t0, t1, hearts=2, food=3, armor=2, xp=0.8, xp1=1.0, level=34)
    sfx(tk, "whoosh", 0.7)


@V.shot(43, W_(356), W_(365), "tudo em silencio, tinha conseguido: he stands alone in the courtyard, crane up, sunrise")
def s43():
    t0, t1 = W_(356), W_(365)
    castle(mode="dawn", sun=(10, -70), ruined=True)
    h = hero((0.5, -7, 1), yaw=0, cracked=True)
    h.pose(t0 + 3, armR=(-170, 0, 20), head=(-15, 0, 0))
    cam = Cam(lens=24)
    cam.key(t0, (0.5, -10.6, 1.8), (0.5, -7, 1.8), lens=26)
    cam.key(t1, (6, -26, 22), (0.5, -7, 2), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=2, food=3, armor=2, xp=0.0, level=35)
    sfx(t0 + 3, "cheer", 0.5)


# ----------------------------------------------------------------------------------------------- retrospective
@V.shot(44, W_(365), W_(373), "trinta dias atras eu nao tinha nada: day 1, alone in the empty meadow")
def s44():
    t0, t1 = W_(365), W_(373)
    g, H, ex = MC.overworld(mode="day", sun=(40, -30), tree_density=0.03, clear=lambda x, y: abs(x) < 9 and -18 < y < 5)
    z = MC.ground_z(H, 0.5, 0.5)
    h = MC.hero_at((0.5, 0.5, z), yaw=0, sword=False)
    MC.idle(h, t0, t1, seed=4)
    cam = Cam(lens=26)
    cam.key(t0, (0.5, -5, z + 1.8), (0.5, 0.5, z + 1.4), lens=28)
    cam.key(t1, (6, -14, z + 7), (0.5, 0.5, z + 1), lens=24, ease="EASE_IN_OUT")
    MC.fade(t0, t0 + 0.5, -4, 0)
    sfx(t0, "sparkle", 0.4)


@V.shot(45, W_(373), W_(377), "explorado cavernas: a lit cave tunnel, he walks with a torch")
def s45():
    t0, t1 = W_(373), W_(377)
    g, fl = MC.tunnel(3, L=30, drop=1)
    VX.build(g, "cave")
    VX.sky("cave", 30, 0, haze=(10, 45))
    for i, y in enumerate((3, 12, 21)):
        VX.torch(f"tt{i}", (-0.7, y + 0.5, fl(y) + 2.2), energy=90)
    light("tf", "POINT", (0, 6, fl(6) + 3), energy=300, color=(1, 0.8, 0.6), size=1)
    h = hero((0, 4, fl(4) + 1), yaw=180, tier="iron", armour=None, tool="pick")
    h.walk(t0, t1, (0, 2, fl(2) + 1), (0, 8, fl(8) + 1), rate=1.8)
    cam = Cam(lens=24)
    cam.key(t0, (0.4, -2, fl(0) + 2.6), (0, 4, fl(4) + 1.6), lens=24)
    cam.key(t1, (0.4, 3, fl(3) + 2.4), (0, 9, fl(9) + 1.4), lens=24)


@V.shot(46, W_(377), W_(379), "encontrado diamantes: diamond ore sparkles in the wall")
def s46():
    t0, t1 = W_(377), W_(379)
    ores = [((2, 6, z), "diamond_ore") for z in (1, 2)] + [((2, 7, 1), "diamond_ore")]
    g, fl = MC.tunnel(5, L=14, ores=ores, w=1)
    VX.build(g, "cave")
    VX.sky("cave", 30, 0, haze=(10, 45))
    light("dl", "POINT", (0.5, 5.5, 2.4), energy=180, color=(0.8, 0.95, 1), size=0.6)
    VX.torch("tt", (-0.7, 4.5, 2.2), energy=60)
    VX.puffs("spk", (2, 7, 2), t0 + 0.1, n=12, radius=0.9, life=0.8, size=0.06, color=(0.6, 1, 1))
    cam = Cam(lens=30)
    cam.key(t0, (-0.6, 3.6, 2.4), (2, 6.5, 2), lens=30)
    cam.key(t1, (-0.3, 4.6, 2.2), (2, 6.8, 1.9), lens=36)
    sfx(t0 + 0.1, "sparkle", 0.7)


@V.shot(47, W_(379), W_(382), "construido uma fortaleza: castle at golden hour")
def s47():
    t0, t1 = W_(379), W_(382)
    castle(mode="dusk", sun=(10, -70))
    cam = Cam(lens=22)
    cam.key(t0, (30, -30, 12), (0, 0, 6), lens=22)
    cam.key(t1, (34, -24, 13), (0, 0, 6), lens=22)


@V.shot(48, W_(382), W_(386), "viajado ate o Nether: he steps out of the portal into the nether")
def s48():
    t0, t1 = W_(382), W_(386)
    g = VX.Grid()
    H = MC.nether_land(g, bounds=(-30, -30, 30, 30), seed=8)
    z = max(H.get((0, 0), 0), 0) + 1
    for x in range(-2, 3):
        for y in range(-2, 3):
            g[x, y, z - 1] = "netherrack"
            for zz in range(z, z + 6):
                g[x, y, zz] = None
    MC.nether_portal(g, -1, 1, z)
    VX.build(g, "nether")
    VX.sky("nether", 30, 0, haze=(25, 110))
    light("nfill", "AREA", (0, 0, 45), energy=6000, color=(1, 0.45, 0.25), size=70)
    h = hero((0.5, 1, z), yaw=0)
    h.walk(t0, t1, (1.0, 1.2, z), (1.0, -2.5, z), rate=1.6)
    cam = Cam(lens=24)
    cam.key(t0, (2.5, -6, z + 1.8), (0.5, 0, z + 1.8), lens=24)
    cam.key(t1, (3, -7, z + 2.2), (0.5, -1, z + 1.8), lens=24)


@V.shot(49, W_(386), W_(391), "derrotado o Ender Dragon: the dragon bursts into light")
def s49():
    t0, t1 = W_(386), W_(391)
    g = VX.Grid()
    H, tops = MC.end_island(g)
    VX.build(g, "end")
    VX.sky("end", 60, 0, haze=(60, 220))
    MC.end_lights()
    d = MC.Dragon("dragon", (0, 0, 22), yaw=90, scale=1.4)
    d.flap(t0, t1, amp=20); d.roar(t0 + 0.4)
    tb = t0 + 2.2
    for i in range(8):
        a = i * math.pi / 4
        light(f"ray{i}", "POINT", (math.cos(a) * 3, math.sin(a) * 3, 22), energy=0, color=(1, 0.9, 1), size=0.5)
        L = bpy.data.lights[f"ray{i}"]
        L.energy = 0; L.keyframe_insert("energy", frame=F(tb))
        L.energy = 4000; L.keyframe_insert("energy", frame=F(tb + 1.5))
    d.root.scale = (1.4,) * 3; d.root.keyframe_insert("scale", frame=F(tb + 1.4))
    d.root.scale = (0.01,) * 3; d.root.keyframe_insert("scale", frame=F(tb + 1.8))
    cam = Cam(lens=26)
    cam.key(t0, (-30, -34, 20), (0, 0, 21), lens=30)
    cam.key(t1, (-28, -32, 20), (0, 0, 21), lens=32)
    MC.white_flash(cam, tb + 1.7, peak=40, dur=0.4)
    sfx(t0 + 0.4, "aww", 0.6); sfx(tb, "rise", 0.8); sfx(tb + 1.7, "boom", 0.9)


@V.shot(50, W_(391), W_(398), "sobrevivido a criaturas que quase acabaram comigo: the warden glowing in the dark")
def s50():
    t0, t1 = W_(391), W_(398)
    g, H, ex = MC.overworld(bounds=(44, -30, 112, 25), mode="night", sun=(35, 60), dark_forest=True, tufts=False, haze=(8, 45),
                            clear=lambda x, y: x < 104 and abs(y + 3) < 4.5)
    for i, x in enumerate(range(80, 98, 6)):
        light(f"wl{i}", "POINT", (x, -4, MC.ground_z(H, x, -4) + 3.2), energy=300, color=(0.45, 0.6, 1.0), size=2.5)
    light("wfill", "AREA", (88, -3, 30), energy=40000, color=(0.4, 0.55, 1.0), size=40)
    z = MC.ground_z(H, 90, -3)
    w = VX.Mob("wd", "warden", (90, -3, z), yaw=270)
    w.pose(t0 + 1.5, head=(-25, 0, 0), armR=(-60, 0, 30), armL=(-60, 0, -30)); w.pose(t1, head=(-10, 0, 0))
    light("heart", "POINT", (88.8, -3, z + 2.0), energy=100, color=(0.4, 0.95, 1.0), size=0.3)
    cam = Cam(lens=30)
    cam.key(t0, (84, -5, z + 1.8), (90, -3, z + 2.4), lens=30)
    cam.key(t1, (85.5, -4.4, z + 1.6), (90, -3, z + 2.6), lens=36)
    MC.shake(cam, t0 + 1.5, t0 + 2.5, amp=0.04)
    sfx(t0 + 1.5, "aww", 0.8)


@V.shot(51, W_(398), W_(408), "aquele mundo tentou me destruir: the ruined castle at sunset, slow orbit")
def s51():
    t0, t1 = W_(398), W_(408)
    castle(mode="dusk", sun=(5, -70), ruined=True)
    cam = Cam(lens=22)
    cam.orbit(t0, t1, (0, 0, 5), 40, -110, -50, pitch=20, lens=22, steps=5)


@V.shot(52, W_(408), W_(414), "Mas eu sobrevivi aos trinta dias: he raises the sword on the tower, sparkles, cheer")
def s52():
    t0, t1 = W_(408), W_(414)
    castle(mode="dusk", sun=(4, -70), ruined=True)
    h = hero((-11, -11, 17), yaw=0, cracked=True)
    h.pose(t0 + 0.5, armR=(-175, 0, 10), head=(-15, 0, 0))
    VX.puffs("conf", (-11, -11, 20), t0 + 0.6, n=30, radius=3, life=2.0, size=0.12, color=(1, 0.85, 0.3))
    cam = Cam(lens=24)
    cam.key(t0, (-7, -18, 20.5), (-11, -11, 18.4), lens=26)
    cam.key(t1, (-5, -20, 21.5), (-11, -11, 18.6), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=10, food=10, armor=8, xp=1.0, level=35)
    sfx(t0 + 0.5, "cheer", 0.9); sfx(t0 + 0.6, "sparkle", 0.6)


@V.shot(53, W_(414), V.end, "nunca mais olhar para um Creeper da mesma maneira: a creeper pops up beside him, he jumps, fade")
def s53():
    t0, t1 = W_(414), V.end
    castle(mode="dusk", sun=(4, -70), ruined=True)
    h = hero((0.5, -7, 1), yaw=0, cracked=True)
    MC.idle(h, t0, t0 + 2.4, seed=8)
    c = VX.Mob("cr", "creeper", (1.8, -6.8, 1), yaw=270)
    MC.appear(c, t0 + 1.8)
    tj = t0 + 2.6
    h.pose(tj - 0.2, head=(0, 0, 0)); h.pose(tj, head=(0, 0, -70))
    h.at(tj, loc=(0.5, -7, 1)); h.at(tj + 0.25, loc=(0.2, -7, 1.9)); h.at(tj + 0.55, loc=(-0.2, -7, 1))
    h.pose(tj + 0.1, armR=(-150, 0, 30), armL=(-150, 0, -30))
    cam = Cam(lens=30)
    cam.key(t0, (1.0, -11, 1.9), (0.8, -7, 1.6), lens=30)
    cam.key(t1, (1.0, -10.4, 1.8), (1.0, -7, 1.6), lens=32)
    MC.fade(t1 - 1.4, t1)
    hud(t0, t1 - 1.4, hearts=10, food=10, armor=8, xp=0.0, level=35)
    sfx(t0 + 2.0, "hiss", 0.6); sfx(tj, "boing", 0.8); sfx(tj + 0.3, "gasp", 0.6)
