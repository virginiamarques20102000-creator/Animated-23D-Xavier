"""mc30_p5 - parte 5 do video longo "30 dias no Minecraft": dias 17-20 (olhos do Ender, fortaleza subterranea,
sala do portal, o End, cristais e a luta contra o Ender Dragon).  W_(i) = start of word i of audio/words.json."""
import math, random
from shotkit import *
from rbx import core, voxel as VX, mcsets as MC
from mathutils import Vector

V = Video(__file__)
W_ = V.w
EYE = 1.62

H17 = dict(hearts=10, food=10, armor=8, xp=0.2, level=16)
H19 = dict(hearts=10, food=9, armor=8, xp=0.4, level=17)


def title(t0, t1, txt):
    hud(t0 + 0.1, t1, title=txt)
    sfx(t0 + 0.05, "rise", 0.8); sfx(t0 + 0.17, "thud", 0.6)


def hero(loc, yaw=0, tool="sword", tier="diamond", armour="iron", **kw):
    return MC.hero_at(loc, yaw=yaw, tool=tool, sword=tool is not None, tier=tier, armour=armour, **kw)


def brick(x, y, z, rnd):
    r = rnd.random()
    return "mossy" if r < 0.18 else "cracked" if r < 0.32 else "bricks"


def stronghold(seed=3, L=36, library=False, rooms=True):
    """A stone-brick corridor along +Y (x in -1..1, floor z=0) with side doorways, iron-bar-ish windows and rooms."""
    rnd = random.Random(seed)
    g = VX.Grid()
    for x in range(-12, 13):
        for y in range(-3, L + 4):
            for z in range(-1, 7):
                g[x, y, z] = brick(x, y, z, rnd) if abs(x) <= 2 or (rooms and z in (-1, 0, 6)) or not rooms else "stone"
    for y in range(-3, L):
        for x in range(-1, 2):
            for z in range(1, 4):
                g[x, y, z] = None
    doors = []
    if rooms:
        for i, y0 in enumerate(range(6, L - 6, 12)):
            side = -1 if i % 2 else 1
            for x in range(2 * side, 11 * side, side):
                for y in range(y0 - 3, y0 + 4):
                    for z in range(1, 6):
                        g[x, y, z] = None
            for x in range(2 * side, 11 * side, side):
                for y in (y0 - 4, y0 + 4):
                    for z in range(1, 6):
                        g[x, y, z] = brick(x, y, z, rnd)
            for y in range(y0 - 4, y0 + 5):
                for z in range(1, 6):
                    g[11 * side, y, z] = brick(11, y, z, rnd)
            for y in range(y0 - 3, y0 + 4):
                for z in range(1, 4):
                    g[2 * side, y, z] = None if abs(y - y0) <= 1 else brick(2, y, z, rnd)
                for z in (4, 5):
                    g[2 * side, y, z] = brick(2, y, z, rnd)
            if library and i == 0:
                for y in range(y0 - 3, y0 + 4):
                    for z in range(1, 5):
                        g[10 * side, y, z] = "bookshelf"
                for x in range(4 * side, 10 * side, side):
                    g[x, y0 + 3, 1] = "bookshelf"; g[x, y0 + 3, 2] = "bookshelf"
                    g[x, y0 - 3, 1] = "bookshelf"; g[x, y0 - 3, 2] = "bookshelf"
                g[6 * side, y0, 4] = "cobweb"; g[8 * side, y0 + 2, 3] = "cobweb"; g[5 * side, y0 - 2, 5] = "cobweb"
            doors.append((side, y0))
    return g, doors


def sh_lights(L=36, step=8, energy=70, fill=60):
    for i, y in enumerate(range(3, L, step)):
        VX.torch(f"sht{i}", (-1.4 if i % 2 else 1.4, y + 0.5, 2.2), energy=energy, wall=(1 if i % 2 else -1, 0))
    light("shfill", "AREA", (0, L / 2, 3.6), energy=fill, color=(0.55, 0.65, 1.0), size=L / 3)
    VX.sky("cave", 30, 0, haze=(10, 50))


def portal_room(active=False):
    """The end portal room: brick hall, lava pool, steps up to a 12-frame ring around a 3x3 hole."""
    rnd = random.Random(7)
    g = VX.Grid()
    for x in range(-9, 10):
        for y in range(-12, 10):
            for z in range(-2, 11):
                edge = abs(x) == 9 or y in (-12, 9) or z in (-2, 10)
                if edge:
                    g[x, y, z] = brick(x, y, z, rnd)
            g[x, y, -1] = brick(x, y, -1, rnd)
    for x in range(-1, 2):
        for z in range(0, 4):
            g[x, -12, z] = None
    for x in range(-3, 4):                       # lava pool in front of the steps
        for y in range(-4, -2):
            g[x, y, -1] = "lava"
    for x in range(-3, 4):                       # steps
        g[x, -2, 0] = "bricks"
    for x in range(-3, 4):
        for y in range(-1, 4):
            g[x, y, 0] = "bricks"
    ring = []
    for i in range(-1, 2):
        ring += [(i, -1, 1), (i, 3, 1), (-2, i + 1 + 0, 1), (2, i + 1, 1)]
    for p in ring:
        g[p] = "frame"
    centre = [(x, y, 0) for x in range(-1, 2) for y in range(0, 3)]
    for p in centre:
        g[p] = "end_portal" if active else None
    if not active:
        for p in centre:
            g[p[0], p[1], -1] = "bricks"
    return g, ring, centre


def room_lights(fill=400):
    VX.sky("cave", 30, 0, haze=(10, 60))
    for i, (x, y) in enumerate(((-8, -8), (8, -8), (-8, 8), (8, 8))):
        VX.torch(f"prt{i}", (x * 0.98, y * 0.98, 3), energy=110)
    light("lavaGlow", "POINT", (0, -3.5, 0.6), energy=300, color=(1, 0.45, 0.15), size=1.5)
    light("prfill", "AREA", (0, -2, 9), energy=fill, color=(0.55, 0.6, 1.0), size=12)


def end_world(t0, t1, crystals=True, alive=None, spawn=False):
    g = VX.Grid()
    H, tops = MC.end_island(g)
    if spawn:
        for x in range(-2, 3):
            for y in range(-50, -45):
                g[x, y, 6] = "obsidian"
    VX.build(g, "end")
    VX.sky("end", 60, 0, haze=(60, 220))
    MC.end_lights()
    crs = []
    if crystals:
        for i, p in enumerate(tops):
            if alive is None or i in alive:
                crs.append((i, MC.crystal(f"cr{i}", p, t0, t1)))
    return g, H, tops, crs


def crystal_boom(cr, t, cam=None):
    core_, cage, l = cr
    for ob in (core_, cage):
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t) - 1)
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t))
    l.data.energy = 400; l.data.keyframe_insert("energy", frame=F(t) - 1)
    l.data.energy = 0; l.data.keyframe_insert("energy", frame=F(t))
    MC.explosion(core_.name + "_x", tuple(core_.location), t, cam=cam, big=0.8)


def ez(H, x, y):
    return H.get((int(math.floor(x)), int(math.floor(y))), 0) + 1


def beam(name, a, b, t0, t1):
    """Pink healing beam from a crystal (a) to the dragon (b), visible t0..t1."""
    a, b = Vector(a), Vector(b)
    d = b - a
    m = mat(name + "_m", (1, 0.5, 0.9), emit=(1, 0.45, 0.9), estr=8)
    ob = core.box(name, (0.15, 0.15, d.length), tuple((a + b) / 2), m, bev=0)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t0) - 1)
    ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t0))
    ob.keyframe_insert("hide_render", frame=F(t1) - 1)
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t1))
    return ob


# ----------------------------------------------------------------------------------------------- DIA 17
@V.shot(1, 0.0, W_(2), "DIA 17 title over the meadow")
def s01():
    t0, t1 = 0.0, W_(2)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 60), mode="dawn", sun=(8, -70), animals=4, t_anim=(t0, t1))
    cam = Cam(lens=24)
    cam.key(t0, (-20, -30, 15), (5, 10, 3), lens=24)
    cam.key(t1, (-17, -27, 13), (5, 10, 3), lens=24)
    title(t0, t1, "DIA 17")


@V.shot(2, W_(2), W_(14), "Com os Olhos do Ender preparados: close on the glowing eye in his hand")
def s02():
    t0, t1 = W_(2), W_(14)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 60), mode="day", sun=(30, -60))
    h = hero((0.5, 0.5, 1), yaw=10, tool=None)
    e = VX.item("heye", "eye", px=0.035)
    h.hold(e)
    h.pose(t0, armR=(-75, 0, 0), head=(20, 0, 0)); h.pose(t1, armR=(-80, 0, 0), head=(15, 0, 5))
    light("eyeL", "POINT", (0.5, -0.4, 2.0), energy=20, color=(0.3, 1, 0.6), size=0.3)
    cam = Cam(lens=34)
    cam.key(t0, (1.8, -2.6, 2.4), (0.4, 0.0, 1.8), lens=34)
    cam.key(t1, (1.2, -2.0, 2.2), (0.4, 0.0, 1.9), lens=40, ease="EASE_IN_OUT")
    hud(t0, t1, **H17)
    sfx(t0 + 0.5, "sparkle", 0.5)


@V.shot(3, W_(14), W_(25), "Lancei um deles para o ceu e segui: the eye flies off, he follows")
def s03():
    t0, t1 = W_(14), W_(25)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 60), mode="day", sun=(30, -60))
    h = hero((0.5, 0.5, 1), yaw=0, tool=None)
    e = VX.item("eye", "eye", px=0.06)
    tt = t0 + 1.2
    h.pose(tt - 0.5, armR=(-40, 0, 0)); h.pose(tt, armR=(-170, 0, 0)); h.pose(tt + 0.6, armR=(-30, 0, 0))
    MC.appear(e, tt)
    for i, p in enumerate([(0.7, 0.2, 2.8), (1.5, 6, 7), (3, 14, 9), (4, 24, 9.5)]):
        e.location = p; e.keyframe_insert("location", frame=F(tt + i * 1.5))
    e.keyframe_insert("rotation_euler", frame=F(tt)); e.rotation_euler = (0, 0, 12); e.keyframe_insert("rotation_euler", frame=F(t1))
    for i in range(5):
        VX.puffs(f"et{i}", (1 + i * 0.6, 3 + i * 4, 5 + i), tt + 0.5 + i * 0.9, n=6, radius=0.6, life=0.8, size=0.08, color=(0.6, 0.4, 1.0))
    h.walk(tt + 1.5, t1, (0.5, 0.5, 1), (3, 14, MC.ground_z(H, 3, 14)), rate=2.6, swing=45)
    cam = Cam(lens=26)
    cam.key(t0, (-2, -4.5, 2.4), (0.5, 0.5, 2.2), lens=28)
    cam.key(tt + 0.8, (-1.5, -4.0, 2.8), (1.5, 6, 6), lens=26)
    cam.key(t1, (0, 4, 4), (4, 20, 6), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H17)
    sfx(tt, "whoosh", 0.6); sfx(tt + 0.1, "sparkle", 0.6)


@V.shot(4, W_(25), W_(30), "Atravessei florestas, rios e montanhas: fast drone tracking him across the river")
def s04():
    t0, t1 = W_(25), W_(30)
    g, H, ex = MC.overworld(bounds=(-60, -10, 40, 50), mode="day", sun=(30, -60), animals=4, t_anim=(t0, t1))
    pts = [(-20, 8), (-22, 16), (-24, 26)]
    zs = [MC.ground_z(H, *p) for p in pts]
    h = hero((*pts[0], zs[0]), yaw=180, tool=None)
    h.walk(t0, (t0 + t1) / 2, (*pts[0], zs[0]), (*pts[1], max(zs[1], 1)), rate=3.4, swing=50)
    h.walk((t0 + t1) / 2, t1, (*pts[1], max(zs[1], 1)), (*pts[2], zs[2]), rate=3.4, swing=50)
    cam = Cam(lens=22)
    cam.key(t0, (-12, 2, 9), (-20, 9, 1), lens=22)
    cam.key(t1, (-16, 22, 12), (-24, 27, 2), lens=22)
    hud(t0, t1, **H17)
    sfx(t0, "whoosh", 0.4); sfx(t0 + 1.5, "splat", 0.3)


@V.shot(5, W_(30), W_(46), "o olho apontando diretamente para o chao: the eye dives into the ground at his feet")
def s05():
    t0, t1 = W_(30), W_(46)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 60), mode="day", sun=(25, -60), clear=lambda x, y: abs(x - 10) < 6 and abs(y + 10) < 6)
    p = (10.5, -9.5, MC.ground_z(H, 10, -10))
    h = hero((p[0], p[1] - 2.5, p[2]), yaw=0, tool=None)
    e = VX.item("eye", "eye", px=0.06)
    tt = t0 + 2.0
    h.pose(tt - 0.4, armR=(-40, 0, 0)); h.pose(tt, armR=(-170, 0, 0)); h.pose(tt + 0.6, armR=(-30, 0, 0))
    MC.appear(e, tt)
    for i, q in enumerate([(p[0], p[1] - 2.3, p[2] + 1.6), (p[0], p[1] - 1, p[2] + 6), (p[0], p[1], p[2] + 6.5), (p[0], p[1], p[2] + 0.2)]):
        e.location = q; e.keyframe_insert("location", frame=F(tt + i * 1.6))
    e.keyframe_insert("rotation_euler", frame=F(tt)); e.rotation_euler = (0, 0, 12); e.keyframe_insert("rotation_euler", frame=F(t1))
    VX.puffs("ehit", (p[0], p[1], p[2] + 0.3), tt + 4.8, n=10, radius=0.7, life=0.8, size=0.1, color=(0.6, 0.4, 1.0))
    h.pose(tt + 5.0, head=(35, 0, 0))
    cam = Cam(lens=26)
    cam.key(t0, (p[0] + 4, p[1] - 7, p[2] + 2), (p[0], p[1] - 1, p[2] + 1.5), lens=26)
    cam.key(tt + 3.2, (p[0] + 4, p[1] - 6, p[2] + 2.6), (p[0], p[1], p[2] + 5), lens=26)
    cam.key(t1, (p[0] + 1.8, p[1] - 3.6, p[2] + 2.8), (p[0], p[1], p[2]), lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, **H17)
    sfx(tt, "whoosh", 0.6); sfx(tt + 4.8, "ding", 0.6)


@V.shot(6, W_(46), W_(57), "Comecei a cavar e encontrei uma estrutura gigantesca: cutaway, he digs down into a brick corridor")
def s06():
    t0, t1 = W_(46), W_(57)
    g, doors = stronghold(seed=6, L=30, rooms=False)
    for x in range(-12, 13):
        for y in range(-3, 34):
            for z in range(7, 14):
                g[x, y, z] = "dirt" if z < 13 else "grass"
            g[x, y, 7] = "stone"
    shaft = [(0, 12, z) for z in range(13, 3, -1)]
    for x in range(-12, 13):                     # cutaway: remove everything in front (-X side) for the view
        for y in range(-3, 34):
            for z in range(-1, 14):
                if x < -3:
                    g[x, y, z] = None
    for x in range(-3, -1):
        for y in range(-3, 34):
            for z in range(-1, 14):
                g[x, y, z] = None
    n = len(shaft)
    for k, p in enumerate(shaft):
        if g[p]:
            MC.mine_block(f"dig{k}", g, p, t0 + 0.2 + k * 0.6, t0 + 0.6 + k * 0.6, drop=False)
    VX.build(g, "sh")
    VX.sky("day", 30, -60, haze=(60, 160))
    sh_lights(L=30, fill=120)
    light("sun2", "AREA", (-8, 12, 18), energy=3000, color=(1, 0.95, 0.85), size=12)
    h = hero((0.5, 12.5, 14), yaw=180, tool="pick", tier="diamond")
    for k in range(n):
        tz = 14 - k
        h.at(t0 + 0.6 + k * 0.6, loc=(0.5, 12.5, max(tz - 1, 1)))
        h.swing(t0 + 0.25 + k * 0.6)
    cam = Cam(lens=24)
    cam.key(t0, (-14, 6, 15), (0.5, 12.5, 12), lens=24)
    cam.key(t1, (-14, 2, 6), (0, 14, 2), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H17)


@V.shot(7, W_(57), W_(65), "corredores de pedra, escadas e salas abandonadas: walking the stronghold corridor, torch light")
def s07():
    t0, t1 = W_(57), W_(65)
    g, doors = stronghold(seed=7, L=40)
    VX.build(g, "sh")
    sh_lights(L=40, energy=130, fill=220)
    h = hero((0.5, 2, 1), yaw=180, tool="sword")
    h.walk(t0, t1, (0.5, 2, 1), (0.5, 16, 1), rate=1.6)
    h.pose(t0 + 3, head=(0, 0, 40)); h.pose(t0 + 5, head=(0, 0, -30)); h.pose(t1, head=(0, 0, 0))
    cam = Cam(lens=22)
    cam.key(t0, (0.6, -2.5, 3.0), (0.5, 8, 2), lens=22)
    cam.key(t1, (0.6, 11.0, 3.0), (0.5, 24, 2), lens=22)
    hud(t0, t1, **H17)


@V.shot(8, W_(65), W_(73), "finalmente tinha encontrado a fortaleza do End!: he throws his arms up at the crossroads")
def s08():
    t0, t1 = W_(65), W_(73)
    g, doors = stronghold(seed=8, L=30)
    for y in range(12, 17):
        for x in range(-10, 11):
            for z in range(1, 4):
                g[x, y, z] = None
    VX.build(g, "sh")
    sh_lights(L=30, fill=90)
    h = hero((0.5, 14.5, 1), yaw=0)
    h.pose(t0 + 0.4, armR=(-170, 0, 20), armL=(-170, 0, -20), head=(-10, 0, 0))
    h.pose(t0 + 2.5, armR=(-160, 0, 20), armL=(-160, 0, -20)); h.pose(t1, armR=(-20, 0, 0), armL=(-10, 0, 0))
    cam = Cam(lens=24)
    cam.orbit(t0, t1, (0.5, 14.5, 1.8), 4.4, 60, 110, pitch=8, lens=24, steps=3, pitch1=12)
    hud(t0, t1, **H17)
    sfx(t0 + 0.4, "cheer", 0.4)


@V.shot(9, W_(73), W_(81), "ainda precisava encontrar a sala do portal: he peers into a dark side corridor")
def s09():
    t0, t1 = W_(73), W_(81)
    g, doors = stronghold(seed=9, L=30)
    VX.build(g, "sh")
    sh_lights(L=12, fill=40)
    h = hero((0.5, 4, 1), yaw=180)
    h.walk(t0, t0 + 2.5, (0.5, 2, 1), (0.5, 5, 1), rate=1.4)
    h.pose(t0 + 3, head=(5, 0, 0))
    cam = Cam(lens=26)
    cam.key(t0, (0.4, -1.5, 2.6), (0.5, 6, 2), lens=26)
    cam.key(t1, (0.4, 1.0, 2.4), (0.5, 20, 2), lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, **H17)


# ----------------------------------------------------------------------------------------------- DIA 18
@V.shot(10, W_(81), W_(83), "DIA 18 title in the stronghold")
def s10():
    t0, t1 = W_(81), W_(83)
    g, doors = stronghold(seed=10, L=40)
    VX.build(g, "sh")
    sh_lights(L=40)
    cam = Cam(lens=22)
    cam.key(t0, (0.5, -2, 2.6), (0.5, 20, 2), lens=22)
    cam.key(t1, (0.5, 0, 2.6), (0.5, 22, 2), lens=22)
    title(t0, t1, "DIA 18")


@V.shot(11, W_(83), W_(92), "muito maior do que eu imaginava: cutaway crane over the maze of corridors and rooms")
def s11():
    t0, t1 = W_(83), W_(92)
    g, doors = stronghold(seed=11, L=50)
    for p in list(g.b):
        if p[2] >= 5:
            g[p] = None
    VX.build(g, "sh")
    sh_lights(L=50, fill=200)
    VX.sky("night", 30, 0, haze=(40, 160))
    light("over", "AREA", (0, 25, 30), energy=6000, color=(0.6, 0.7, 1.0), size=40)
    h = hero((0.5, 6, 1), yaw=180)
    h.walk(t0, t1, (0.5, 6, 1), (0.5, 18, 1), rate=1.6)
    cam = Cam(lens=24)
    cam.key(t0, (-14, 0, 16), (0, 14, 1), lens=24)
    cam.key(t1, (-18, 12, 26), (0, 26, 1), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H17)


@V.shot(12, W_(92), W_(101), "bibliotecas abandonadas: dusty library, cobwebs, bookshelves")
def s12():
    t0, t1 = W_(92), W_(101)
    g, doors = stronghold(seed=12, L=24, library=True)
    VX.build(g, "sh")
    sh_lights(L=24, fill=60)
    side, y0 = doors[0]
    VX.torch("libt", (6 * side, y0, 1.2), energy=100)
    h = hero((3 * side, y0, 1), yaw=90 * side)
    h.walk(t0, t1, (2.5 * side, y0, 1), (6 * side, y0 + 0.5, 1), rate=1.3)
    h.pose(t0 + 2, head=(-10, 0, 30)); h.pose(t1, head=(-10, 0, -30))
    cam = Cam(lens=22)
    cam.key(t0, (9 * side, y0 - 2.5, 4), (3 * side, y0, 1.8), lens=22)
    cam.key(t1, (9.5 * side, y0 + 2.5, 3.5), (5 * side, y0, 1.8), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H17)
    sfx(t0, "wind", 0.3)


@V.shot(13, W_(101), W_(107), "monstros espalhados pelo caminho: a zombie and a skeleton jump out, quick sword kills")
def s13():
    t0, t1 = W_(101), W_(107)
    g, doors = stronghold(seed=13, L=24, rooms=False)
    VX.build(g, "sh")
    sh_lights(L=24)
    h = hero((0.5, 5, 1), yaw=180)
    z = VX.Mob("z", "zombie", (0.5, 9, 1), yaw=0)
    z.walk(t0, t0 + 1.2, (0.5, 11, 1), (0.5, 6.6, 1), rate=1.8, zombie=True)
    s = VX.Mob("s", "skeleton", (-0.4, 12, 1), yaw=0)
    s.hold(VX.item("sb", "bow"))
    s.pose(t0, armR=(-90, 0, 0), armL=(-90, 0, 20))
    h.swing(t0 + 1.3, big=True); h.swing(t0 + 1.8, big=True); z.hurt(t0 + 1.4); z.vanish(t0 + 2.0)
    VX.puffs("zp", (0.5, 6.6, 1.4), t0 + 2.0, n=8, radius=0.8, life=0.6)
    MC.arrow("a1", (-0.4, 11.5, 2.3), (0.5, 5.4, 1.9), t0 + 2.4, t0 + 2.8)
    h.walk(t0 + 3, t0 + 4.2, (0.5, 5, 1), (0, 10.6, 1), rate=3)
    h.swing(t0 + 4.3, big=True); s.hurt(t0 + 4.4); s.vanish(t0 + 5)
    VX.puffs("sp", (-0.4, 12, 1.4), t0 + 5, n=8, radius=0.8, life=0.6)
    cam = Cam(lens=26)
    cam.key(t0, (1.2, 1.0, 2.6), (0.5, 8, 1.8), lens=26)
    cam.key(t1, (1.2, 6.5, 2.6), (0, 12, 1.8), lens=28)
    hud(t0, t1, hearts=10, hearts1=8, food=9, armor=8, xp=0.2, xp1=0.5, level=16)
    sfx(t0 + 0.2, "zombie", 0.6); sfx(t0 + 1.3, "whoosh", 0.5); sfx(t0 + 2.0, "poof", 0.5); sfx(t0 + 5, "poof", 0.5)


@V.shot(14, W_(107), W_(115), "Passei bastante tempo procurando: walking past doorway after doorway, torches go by")
def s14():
    t0, t1 = W_(107), W_(115)
    g, doors = stronghold(seed=14, L=60)
    VX.build(g, "sh")
    sh_lights(L=60, step=6)
    h = hero((0.5, 2, 1), yaw=180)
    h.walk(t0, t1, (0.5, 2, 1), (0.5, 40, 1), rate=2.6)
    cam = Cam(lens=26)
    cam.key(t0, (1.0, 2, 1.8), (-0.2, -2, 2.0), lens=26)
    cam.key(t1, (1.0, 40, 1.8), (-0.2, 36, 2.0), lens=26, interp="LINEAR")
    hud(t0, t1, **H17)


@V.shot(15, W_(115), W_(129), "uma enorme sala com uma estrutura de pedra no centro: reveal of the portal room")
def s15():
    t0, t1 = W_(115), W_(129)
    g, ring, centre = portal_room()
    VX.build(g, "room")
    room_lights()
    h = hero((0.5, -13, 1), yaw=0)
    h.walk(t0, t0 + 4, (0.5, -14, 1), (0.5, -8, 1), rate=1.6)
    h.pose(t0 + 4.4, head=(-10, 0, 0))
    cam = Cam(lens=20)
    cam.key(t0, (0.5, -11.0, 2.6), (0.5, -4, 1.5), lens=22)
    cam.key(t0 + 4, (3.5, -10.5, 4.5), (0.5, 1, 1), lens=20)
    cam.key(t1, (-6, -9, 7), (0.5, 1, 0.5), lens=20, ease="EASE_IN_OUT")
    hud(t0, t1, **H17)
    sfx(t0 + 4, "rise", 0.6)


@V.shot(16, W_(129), W_(136), "Coloquei os Olhos do Ender que faltavam: eyes pop onto the frames one by one")
def s16():
    t0, t1 = W_(129), W_(136)
    g, ring, centre = portal_room()
    VX.build(g, "room")
    room_lights()
    for i, p in enumerate(ring):
        e = VX.cube(f"fe{i}", "end_portal", (p[0] + 0.5, p[1] + 0.5, p[2] + 1.05), size=0.32)
        tt = t0 + 0.2 + i * (t1 - t0 - 1) / len(ring) if i >= 4 else t0 - 1
        if i >= 4:
            MC.pop_in(e, tt); sfx(tt, "click", 0.5)
    h = hero((-3.0, -0.5, 1), yaw=-90)
    for k in range(8):
        h.swing(t0 + 0.2 + k * 0.75)
    cam = Cam(lens=24)
    cam.key(t0, (-6, -5, 5.5), (0.5, 1.5, 1.2), lens=24)
    cam.key(t1, (-4.5, -4, 4.6), (0.5, 1.5, 1.0), lens=26)
    hud(t0, t1, **H17)


@V.shot(17, W_(136), W_(140), "O portal foi ativado: the starry surface pops in with a flash")
def s17():
    t0, t1 = W_(136), W_(140)
    g, ring, centre = portal_room()
    for p in centre:
        g[p] = "end_portal"
    MC.place_blocks("ep", g, list(centre), t0 + 0.3, t0 + 0.6, sound=False)
    VX.build(g, "room")
    room_lights()
    for i, p in enumerate(ring):
        VX.cube(f"fe{i}", "end_portal", (p[0] + 0.5, p[1] + 0.5, p[2] + 1.05), size=0.32)
    l = light("epL", "POINT", (0.5, 1.5, 1.5), energy=0, color=(0.4, 1.0, 0.8), size=2)
    L = bpy.data.lights["epL"]; L.energy = 0; L.keyframe_insert("energy", frame=F(t0 + 0.3)); L.energy = 800; L.keyframe_insert("energy", frame=F(t0 + 0.5))
    VX.puffs("epfx", (0.5, 1.5, 1.2), t0 + 0.3, n=20, radius=2.0, life=1.5, size=0.1, color=(0.6, 1.0, 0.9))
    cam = Cam(lens=24)
    cam.key(t0, (0.5, -5, 5), (0.5, 1.5, 0.5), lens=24)
    cam.key(t1, (0.5, -3.5, 4.6), (0.5, 1.5, 0.5), lens=28)
    MC.white_flash(cam, t0 + 0.3, peak=15, dur=0.3)
    sfx(t0 + 0.3, "teleport", 1.0); sfx(t0 + 0.35, "boom", 0.4)


@V.shot(18, W_(140), W_(146), "Fiquei alguns segundos observando: he stands at the rim looking down, slow orbit")
def s18():
    t0, t1 = W_(140), W_(146)
    g, ring, centre = portal_room(active=True)
    VX.build(g, "room")
    room_lights()
    for i, p in enumerate(ring):
        VX.cube(f"fe{i}", "end_portal", (p[0] + 0.5, p[1] + 0.5, p[2] + 1.05), size=0.32)
    light("epL", "POINT", (0.5, 1.5, 1.5), energy=600, color=(0.4, 1.0, 0.8), size=2)
    h = hero((0.5, -1.6, 2), yaw=0)
    h.pose(t0, head=(30, 0, 0))
    cam = Cam(lens=26)
    cam.orbit(t0, t1, (0.5, -1.0, 2.2), 5, 200, 150, pitch=22, lens=26, steps=3)
    hud(t0, t1, **H17)


@V.shot(19, W_(146), W_(161), "prestes a entrar na dimensao do End: he jumps in, falls through stars, fade")
def s19():
    t0, t1 = W_(146), W_(161)
    g, ring, centre = portal_room(active=True)
    VX.build(g, "room")
    room_lights()
    for i, p in enumerate(ring):
        VX.cube(f"fe{i}", "end_portal", (p[0] + 0.5, p[1] + 0.5, p[2] + 1.05), size=0.32)
    light("epL", "POINT", (0.5, 1.5, 1.5), energy=600, color=(0.4, 1.0, 0.8), size=2)
    h = hero((0.5, -1.6, 2), yaw=0)
    tj = t0 + 6
    h.pose(t0, head=(20, 0, 0)); h.pose(tj - 0.6, armR=(-30, 0, 0), armL=(-30, 0, 0))
    h.at(tj - 0.4, loc=(0.5, -1.6, 2)); h.at(tj, loc=(0.5, 0.0, 3.0)); h.at(tj + 0.5, loc=(0.5, 1.5, -2))
    h.vanish(tj + 0.5)
    VX.puffs("jfx", (0.5, 1.5, 0.6), tj + 0.4, n=20, radius=1.5, life=1.4, size=0.1, color=(0.6, 1.0, 0.9))
    cam = Cam(lens=26)
    cam.key(t0, (0.5, -6.5, 3.5), (0.5, -1, 2.4), lens=26)
    cam.key(tj, (0.5, -4.5, 4.5), (0.5, 0.5, 1.5), lens=26)
    cam.key(t1, (0.5, 1.4, 4.2), (0.5, 1.5, -6), lens=18, ease="EASE_IN")
    MC.fade(t1 - 2.0, t1)
    hud(t0, t1 - 2, **H17)
    sfx(tj, "whoosh", 0.7); sfx(tj + 0.5, "teleport", 0.9)


# ----------------------------------------------------------------------------------------------- DIA 19
@V.shot(20, W_(161), W_(163), "DIA 19 title: the End island from afar")
def s20():
    t0, t1 = W_(161), W_(163)
    g, H, tops, crs = end_world(t0, t1)
    cam = Cam(lens=24)
    cam.key(t0, (-60, -70, 36), (0, 0, 8), lens=24)
    cam.key(t1, (-56, -66, 34), (0, 0, 8), lens=24)
    title(t0, t1, "DIA 19")


@V.shot(21, W_(163), W_(174), "apareci em uma ilha cercada pelo vazio: he lands on the obsidian platform, the void below")
def s21():
    t0, t1 = W_(161 + 2), W_(174)
    g, H, tops, crs = end_world(t0, t1, spawn=True)
    h = hero((0.5, -47.5, 7), yaw=0)
    MC.appear(h, t0 + 0.3)
    VX.puffs("arr", (0.5, -47.5, 8), t0 + 0.3, n=16, radius=1.2, life=1.0, size=0.1, color=(0.7, 0.5, 1.0))
    h.pose(t0 + 1, head=(-10, 0, 30)); h.pose(t0 + 3, head=(30, 0, -20)); h.pose(t1, head=(0, 0, 0))
    cam = Cam(lens=24)
    cam.key(t0, (6, -54, 9), (0.5, -47.5, 7.5), lens=24)
    cam.key(t1, (-6, -56, 4), (0.5, -40, 6), lens=22, ease="EASE_IN_OUT")
    MC.white_flash(cam, t0 + 0.3, peak=12, dur=0.3)
    hud(t0, t1, **H19)
    sfx(t0 + 0.3, "teleport", 0.8); sfx(t0 + 1, "wind", 0.6)


@V.shot(22, W_(174), W_(187), "ceu escuro e enormes torres de obsidiana: low pan across the pillars and crystals")
def s22():
    t0, t1 = W_(174), W_(187)
    g, H, tops, crs = end_world(t0, t1)
    cam = Cam(lens=22)
    cam.key(t0, (-10, -30, ez(H, -10, -30) + 2.5), (-20, 10, 18), lens=22)
    cam.key(t1, (12, -30, ez(H, 12, -30) + 2.5), (22, 10, 18), lens=22, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.6)


@V.shot(23, W_(187), W_(195), "algo muito maior chamando minha atencao: he turns, looks up, a shadow sweeps over")
def s23():
    t0, t1 = W_(187), W_(195)
    g, H, tops, crs = end_world(t0, t1)
    p = (10, -27)
    h = hero((p[0] + 0.5, p[1] + 0.5, ez(H, *p)), yaw=180)
    h.pose(t0 + 1, head=(-35, 0, 0)); h.at(t0 + 1.2, yaw=200)
    d = MC.Dragon("dragon", (30, 0, 30), yaw=90, scale=1.3)
    d.path([(t0 + 2, (30, -10, 26), 270), (t1, (-30, -18, 24), 270)])
    d.flap(t0, t1)
    cam = Cam(lens=26)
    cam.key(t0, (p[0] - 2, p[1] - 5, ez(H, *p) + 1.2), (p[0] + 0.5, p[1], ez(H, *p) + 1.8), lens=26)
    cam.key(t1, (p[0] - 2.5, p[1] - 5.5, ez(H, *p) + 0.8), (p[0], p[1] + 4, ez(H, *p) + 10), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H19)
    sfx(t0 + 3, "whoosh", 0.7)


@V.shot(24, W_(195), W_(203), "O Ender Dragon estava voando sobre a ilha: the dragon glides across the pillars")
def s24():
    t0, t1 = W_(195), W_(203)
    g, H, tops, crs = end_world(t0, t1)
    d = MC.Dragon("dragon", (30, 10, 26), yaw=110, scale=1.4)
    d.path([(t0, (34, 12, 30), 110), (t0 + (t1 - t0) / 2, (4, -2, 24), 140), (t1, (-30, -6, 28), 100)])
    d.flap(t0, t1, rate=1.0); d.sway(t0, t1)
    cam = Cam(lens=24)
    cam.key(t0, (-6, -34, 10), (30, 10, 28), lens=24)
    cam.key(t1, (-10, -34, 12), (-26, -4, 26), lens=24)
    sfx(t0 + 1, "whoosh", 0.6); sfx(t0 + 3, "aww", 0.6)


@V.shot(25, W_(203), W_(213), "o chefe mais poderoso: the dragon swoops right past the camera, roars")
def s25():
    t0, t1 = W_(203), W_(213)
    g, H, tops, crs = end_world(t0, t1)
    d = MC.Dragon("dragon", (40, -10, 26), yaw=90, scale=1.5)
    d.path([(t0, (40, -12, 26), 90), (t0 + 4, (4, -22, 9), 90), (t1, (-30, -18, 22), 80)])
    d.flap(t0, t1, rate=1.1); d.roar(t0 + 3.6)
    cam = Cam(lens=22)
    cam.key(t0, (0, -30, 6), (30, -14, 22), lens=24)
    cam.key(t0 + 4, (-2, -30, 6), (4, -22, 9), lens=22)
    cam.key(t1, (-4, -30, 6), (-28, -18, 20), lens=24)
    MC.shake(cam, t0 + 3.6, t0 + 4.6, amp=0.05)
    hud(t0, t1, **H19)
    sfx(t0 + 3.6, "aww", 1.0); sfx(t0 + 3.65, "boom", 0.5)


@V.shot(26, W_(213), W_(229), "os cristais estavam regenerando a vida do dragao: pink beams from crystals to the dragon")
def s26():
    t0, t1 = W_(213), W_(229)
    g, H, tops, crs = end_world(t0, t1)
    dp = (2, 4, 30)
    d = MC.Dragon("dragon", dp, yaw=200, scale=1.4)
    d.path([(t0, dp, 200), (t1, (2, 4, 31), 230)])
    d.flap(t0, t1, rate=0.7); d.sway(t0, t1)
    for i, p in enumerate(tops[:5]):
        beam(f"bm{i}", p, dp, t0 + 1 + i * 0.6, t1)
        sfx(t0 + 1 + i * 0.6, "rise", 0.25)
    p = (8, -24)
    h = hero((p[0] + 0.5, p[1] + 0.5, ez(H, *p)), yaw=200)
    h.pose(t0, head=(-30, 0, 0))
    cam = Cam(lens=22)
    cam.key(t0, (p[0] + 4, p[1] - 6, ez(H, *p) + 2), dp, lens=22)
    cam.key(t1, (p[0] - 4, p[1] - 8, ez(H, *p) + 3), dp, lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H19)


@V.shot(27, W_(229), W_(237), "Eu precisava destrui-los: he draws his bow, aims at a pillar top")
def s27():
    t0, t1 = W_(229), W_(237)
    g, H, tops, crs = end_world(t0, t1)
    p = (10, -27)
    z = ez(H, *p)
    h = hero((p[0] + 0.5, p[1] + 0.5, z), yaw=200, tool=None)
    h.hold(VX.item("bow", "bow"))
    tp = tops[1]
    yaw = -math.degrees(math.atan2(tp[0] - p[0], tp[1] - p[1])) + 180
    h.at(t0 + 0.6, yaw=yaw)
    h.pose(t0 + 1, armR=(-110, 0, 0), armL=(-110, 0, 25), head=(-30, 0, 0))
    cam = Cam(lens=30)
    cam.key(t0, (p[0] - 1.0, p[1] - 3.0, z + 1.4), (p[0] + 2, p[1] + 6, z + 4), lens=24)
    cam.key(t1, (p[0] - 0.6, p[1] - 2.2, z + 1.5), tp, lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, **H19)


@V.shot(28, W_(237), W_(246), "muito mais dificil do que imaginava: tiny hero under the towering pillars, fade")
def s28():
    t0, t1 = W_(237), W_(246)
    g, H, tops, crs = end_world(t0, t1)
    p = (6, -22)
    h = hero((p[0] + 0.5, p[1] + 0.5, ez(H, *p)), yaw=200)
    cam = Cam(lens=18)
    cam.key(t0, (p[0] - 3, p[1] - 6, ez(H, *p) + 0.6), (0, 10, 22), lens=18)
    cam.key(t1, (p[0] - 6, p[1] - 12, ez(H, *p) + 2), (0, 10, 20), lens=18, ease="EASE_IN_OUT")
    MC.fade(t1 - 0.8, t1)
    hud(t0, t1 - 0.8, **H19)
    sfx(t0, "wind", 0.6)


# ----------------------------------------------------------------------------------------------- DIA 20
@V.shot(29, W_(246), W_(248), "DIA 20 title: the island, dragon circling")
def s29():
    t0, t1 = W_(246), W_(248)
    g, H, tops, crs = end_world(t0, t1)
    d = MC.Dragon("dragon", (20, 20, 30), yaw=0, scale=1.3)
    d.path([(t0, (20, 20, 30), 30), (t1, (10, 26, 30), 60)]); d.flap(t0, t1)
    cam = Cam(lens=24)
    cam.key(t0, (-50, -60, 30), (0, 0, 10), lens=24)
    cam.key(t1, (-47, -57, 29), (0, 0, 10), lens=24)
    title(t0, t1, "DIA 20")


@V.shot(30, W_(248), W_(258), "destruir os cristais com arco e flechas: arrow flies up, the crystal explodes")
def s30():
    t0, t1 = W_(248), W_(258)
    g, H, tops, crs = end_world(t0, t1)
    p = (10, -27)
    z = ez(H, *p)
    h = hero((p[0] + 0.5, p[1] + 0.5, z), yaw=200, tool=None)
    h.hold(VX.item("bow", "bow"))
    tp = tops[1]
    yaw = -math.degrees(math.atan2(tp[0] - p[0], tp[1] - p[1])) + 180
    h.at(t0, yaw=yaw)
    h.pose(t0, armR=(-110, 0, 0), armL=(-110, 0, 25), head=(-30, 0, 0))
    ta = t0 + 1.2
    MC.arrow("ar", (p[0] + 0.5, p[1] + 0.9, z + 1.6), tp, ta, ta + 1.4)
    cam = Cam(lens=26)
    cam.key(t0, (p[0] - 2, p[1] - 2.5, z + 1.8), tp, lens=28)
    cam.key(ta + 1.2, (p[0] - 3, p[1] - 4, z + 3), tp, lens=24)
    cam.key(t1, (p[0] - 3.5, p[1] - 5, z + 3.2), tp, lens=24)
    crystal_boom(dict(crs)[1], ta + 1.4, cam)
    hud(t0, t1, hearts=10, food=9, armor=8, xp=0.4, xp1=0.6, level=17)


@V.shot(31, W_(258), W_(272), "O dragao voava em minha direcao, tentava me jogar no vazio: dragon charges, knocks him to the edge")
def s31():
    t0, t1 = W_(258), W_(272)
    g, H, tops, crs = end_world(t0, t1, alive=[0, 2, 3, 4, 5, 6, 7])
    edge = (0, -31)
    z = ez(H, *edge)
    h = hero((edge[0] + 0.5, edge[1] + 4.5, z), yaw=0)
    th = t0 + 4.2
    d = MC.Dragon("dragon", (0, 20, 20), yaw=180, scale=1.4)
    d.path([(t0, (0, 30, 22), 180), (th, (0.5, edge[1] + 6, z + 2.5), 180), (t1, (2, -60, 18), 180)])
    d.flap(t0, t1, rate=1.2); d.roar(th - 0.8)
    h.hurt(th)
    h.at(th, loc=(edge[0] + 0.5, edge[1] + 4.5, z)); h.at(th + 0.5, loc=(edge[0] + 0.5, edge[1] + 1.4, z + 1.2))
    h.at(th + 0.8, loc=(edge[0] + 0.5, edge[1] + 0.9, z))
    h.rot(th + 0.8, "body", 0); h.rot(th + 1.0, "body", -22); h.rot(th + 1.6, "body", 8); h.rot(th + 2.2, "body", 0)
    h.pose(th + 0.9, armR=(-60, 0, 40), armL=(-60, 0, -40)); h.pose(th + 2.2, armR=(-20, 0, 0), armL=(-10, 0, 0))
    cam = Cam(lens=24)
    cam.key(t0, (edge[0] + 5, edge[1] - 4, z + 2), (0, edge[1] + 10, z + 6), lens=24)
    cam.key(th, (edge[0] + 5, edge[1] - 4.5, z + 2.2), (0.5, edge[1] + 5, z + 2), lens=24)
    cam.key(t1, (edge[0] + 4, edge[1] - 3, z - 1.5), (0.5, edge[1] + 1, z + 1.2), lens=28, ease="EASE_IN_OUT")
    MC.shake(cam, th, th + 0.8, amp=0.06)
    hud(t0, th, hearts=10, food=9, armor=8, xp=0.6, level=17)
    hud(th, t1, hearts=10, hearts1=6, food=9, armor=8, armor1=6, xp=0.6, level=17, hurt_at=th)
    sfx(th - 0.8, "aww", 0.9); sfx(th, "bonk", 0.8); sfx(th + 1.0, "gasp", 0.6)


@V.shot(32, W_(272), W_(278), "Cada torre representava um novo perigo: a crystal blows up close, debris rains")
def s32():
    t0, t1 = W_(272), W_(278)
    g, H, tops, crs = end_world(t0, t1)
    tp = tops[3]
    cam = Cam(lens=24)
    cam.key(t0, (tp[0] - 8, tp[1] - 8, tp[2] - 3), tp, lens=24)
    cam.key(t1, (tp[0] - 9, tp[1] - 9, tp[2] - 5), tp, lens=22)
    MC.arrow("ar", (tp[0] - 14, tp[1] - 14, tp[2] - 12), tp, t0 + 0.4, t0 + 1.2)
    crystal_boom(dict(crs)[3], t0 + 1.2, cam)
    VX.debris("pd", tp, "obsidian", n=14, t=t0 + 1.2, speed=6, up=4, seed=2)


@V.shot(33, W_(278), W_(290), "construir caminhos para alcancar os cristais mais altos: he pillars up, block under block")
def s33():
    t0, t1 = W_(278), W_(290)
    tps = {}
    g = VX.Grid()
    H, tops = MC.end_island(g)
    tp = tops[4]
    bx, by = int(tp[0]) + 3, int(tp[1])
    z0 = H.get((bx, by), 0) + 1
    zt = int(tp[2])
    col = [(bx, by, z) for z in range(z0, zt)]
    for p in col:
        g[p] = "cobble"
    MC.place_blocks("pl", g, col, t0 + 0.4, t1 - 2.5)
    VX.build(g, "end")
    VX.sky("end", 60, 0, haze=(60, 220))
    MC.end_lights()
    crs = [(i, MC.crystal(f"cr{i}", p, t0, t1)) for i, p in enumerate(tops)]
    h = hero((bx + 0.5, by + 0.5, z0), yaw=90)
    n = len(col)
    for k in range(n):
        tt = t0 + 0.4 + (t1 - t0 - 2.9) * k / n
        h.at(tt, loc=(bx + 0.5, by + 0.5, z0 + k)); h.at(tt + 0.12, loc=(bx + 0.5, by + 0.5, z0 + k + 1.1))
    h.at(t1 - 2.4, loc=(bx + 0.5, by + 0.5, zt))
    h.swing(t1 - 1.6, big=True)
    crystal_boom(dict(crs)[4], t1 - 1.4)
    cam = Cam(lens=24)
    cam.key(t0, (bx + 7, by - 7, z0 + 3), (bx, by, z0 + 2), lens=24)
    cam.key(t1, (bx + 7, by - 7, zt + 3), (tp[0], tp[1], tp[2]), lens=24)
    hud(t0, t1, hearts=7, food=8, armor=6, xp=0.6, xp1=0.8, level=17)


@V.shot(34, W_(290), W_(298), "consegui destruir todos eles: wide, the remaining crystals blow one after another")
def s34():
    t0, t1 = W_(290), W_(298)
    g, H, tops, crs = end_world(t0, t1)
    cam = Cam(lens=20)
    cam.key(t0, (-50, -50, 26), (0, 0, 14), lens=20)
    cam.key(t1, (-44, -46, 24), (0, 0, 14), lens=20)
    for k, (i, cr) in enumerate(crs):
        crystal_boom(cr, t0 + 0.4 + k * 0.6, cam if k == 0 else None)
    hud(t0, t1, hearts=7, food=8, armor=6, xp=0.8, xp1=1.0, level=17)


@V.shot(35, W_(298), W_(303), "Agora o dragao estava vulneravel: the dragon lands on the bedrock fountain")
def s35():
    t0, t1 = W_(298), W_(303)
    g, H, tops, crs = end_world(t0, t1, crystals=False)
    d = MC.Dragon("dragon", (0, 20, 20), yaw=180, scale=1.4)
    d.path([(t0, (0, 16, 14), 180), (t1, (0, 4, 5.5), 180)])
    d.flap(t0, t1, rate=0.7)
    cam = Cam(lens=24)
    cam.key(t0, (10, -16, 4), (0, 6, 8), lens=24)
    cam.key(t1, (8, -14, 3), (0, 4, 5), lens=26)
    sfx(t1 - 0.4, "thud", 0.8)


@V.shot(36, W_(303), W_(314), "Esperei o momento certo e comecei a atacar com a espada: he charges and slashes the dragon's head")
def s36():
    t0, t1 = W_(303), W_(314)
    g, H, tops, crs = end_world(t0, t1, crystals=False)
    d = MC.Dragon("dragon", (0, 4, 5.5), yaw=180, scale=1.4)
    d.path([(t0, (0, 4, 5.5), 180), (t1, (0, 4, 5.8), 185)])
    d.flap(t0, t1, rate=0.4, amp=15)
    h = hero((0.5, -14, 1), yaw=0)
    ta = t0 + 3.0
    h.walk(t0, ta, (0.5, -16, 1), (0.5, -3.5, 1), rate=3.2, swing=50)
    for k in range(8):
        h.swing(ta + 0.2 + k * 0.6, big=True)
        VX.puffs(f"hit{k}", (0.5, -2.2, 3.4), ta + 0.3 + k * 0.6, n=4, radius=0.5, life=0.4, size=0.12, color=(1, 0.4, 0.6))
        sfx(ta + 0.2 + k * 0.6, "whoosh", 0.4)
    d.roar(ta + 2.0)
    cam = Cam(lens=24)
    cam.key(t0, (5, -12, 3), (0.5, -6, 2.5), lens=24)
    cam.key(t1, (5, -6, 3.4), (0.5, -1, 3.5), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=7, food=7, armor=5, xp=0.1, level=18)
    sfx(ta + 2.0, "aww", 0.8)


@V.shot(37, W_(314), W_(318), "A batalha foi intensa: tight on the roaring dragon head, heavy shake")
def s37():
    t0, t1 = W_(314), W_(318)
    g, H, tops, crs = end_world(t0, t1, crystals=False)
    d = MC.Dragon("dragon", (0, 4, 5.5), yaw=180, scale=1.4)
    d.path([(t0, (0, 4, 5.5), 180), (t1, (0, 4, 6.2), 170)])
    d.roar(t0 + 0.3, dur=1.5); d.flap(t0, t1, rate=1.4, amp=30)
    cam = Cam(lens=26)
    cam.key(t0, (3, -6, 4), (0, -1, 5), lens=26)
    cam.key(t1, (2, -5, 3.6), (0, -1, 5), lens=34)
    MC.shake(cam, t0 + 0.3, t1, amp=0.06, decay=False)
    sfx(t0 + 0.3, "aww", 1.0); sfx(t0 + 0.35, "boom", 0.6)


@V.shot(38, W_(318), W_(330), "armadura quase quebrada e sem comida: a wing swat throws him back, HUD nearly empty")
def s38():
    t0, t1 = W_(318), W_(330)
    g, H, tops, crs = end_world(t0, t1, crystals=False)
    d = MC.Dragon("dragon", (0, 4, 5.5), yaw=180, scale=1.4)
    d.path([(t0, (0, 4, 5.5), 180), (t0 + 2, (0, 4, 5.8), 160), (t1, (0, 4, 5.6), 190)])
    d.flap(t0, t1, rate=0.8)
    h = hero((0.5, -3.5, 1), yaw=0, cracked=True)
    tw = t0 + 2.2
    h.hurt(tw)
    h.at(tw, loc=(0.5, -3.5, 1)); h.at(tw + 0.5, loc=(0.5, -7.5, 2.2)); h.at(tw + 0.9, loc=(0.5, -9, 1))
    h.rot(tw + 0.9, "body", 0); h.rot(tw + 1.1, "body", -30); h.rot(tw + 2.5, "body", 0)
    h.pose(tw + 3, head=(10, 0, 0), armR=(-40, 0, 0))
    cam = Cam(lens=26)
    cam.key(t0, (6, -11, 2.6), (0.5, -4, 2), lens=26)
    cam.key(t1, (4, -13, 2.0), (0.5, -8, 1.6), lens=30)
    MC.shake(cam, tw, tw + 0.6, amp=0.06)
    hud(t0, tw, hearts=6, food=3, armor=4, xp=0.3, level=18)
    hud(tw, t1, hearts=6, hearts1=2, food=3, food1=1, armor=4, armor1=1, xp=0.3, level=18, hurt_at=tw)
    sfx(tw, "bonk", 0.9); sfx(tw + 0.9, "thud", 0.6)


@V.shot(39, W_(330), W_(339), "continuei lutando ate derrotar o Ender Dragon: final blow, the dragon rises in beams of light")
def s39():
    t0, t1 = W_(330), W_(339)
    g, H, tops, crs = end_world(t0, t1, crystals=False)
    d = MC.Dragon("dragon", (0, 4, 5.5), yaw=180, scale=1.4)
    tk = t0 + 1.6
    d.path([(t0, (0, 4, 5.5), 180), (tk, (0, 4, 5.6), 180), (t1, (0, 4, 22), 300)])
    d.flap(t0, tk, rate=0.6)
    h = hero((0.5, -3.5, 1), yaw=0, cracked=True)
    h.walk(t0, t0 + 1.0, (0.5, -8, 1), (0.5, -3.5, 1), rate=3.2)
    h.swing(tk - 0.3, big=True)
    for i in range(10):
        a = i * 2 * math.pi / 10
        b = core.box(f"ray{i}", (0.25, 0.25, 30), (0, 4, 12), mat("ray_m", (1, 0.95, 0.8), emit=(1, 0.95, 0.8), estr=20), bev=0)
        b.rotation_euler = (math.cos(a) * 1.0, math.sin(a) * 1.0, 0)
        b.parent = d.root; b.location = (0, 0, 0)
        b.hide_render = True; b.keyframe_insert("hide_render", frame=F(tk + 0.4 + i * 0.25) - 1)
        b.hide_render = False; b.keyframe_insert("hide_render", frame=F(tk + 0.4 + i * 0.25))
    l = light("deathL", "POINT", (0, 4, 10), energy=0, color=(1, 0.95, 0.85), size=4)
    L = bpy.data.lights["deathL"]
    L.energy = 0; L.keyframe_insert("energy", frame=F(tk)); L.energy = 60000; L.keyframe_insert("energy", frame=F(t1))
    cam = Cam(lens=24)
    cam.key(t0, (6, -10, 2.4), (0.5, -1, 4), lens=24)
    cam.key(t1, (10, -20, 3), (0, 4, 16), lens=22, ease="EASE_IN_OUT")
    MC.shake(cam, tk, t1, amp=0.03, decay=False)
    MC.white_flash(cam, t1 - 0.5, peak=60, dur=0.5)
    hud(t0, t1, hearts=2, food=1, armor=1, xp=0.3, level=18)
    sfx(tk - 0.3, "whoosh", 0.7); sfx(tk, "aww", 1.0); sfx(tk + 2, "rise", 0.9); sfx(t1 - 0.5, "boom", 1.0)


@V.shot(40, W_(339), W_(342), "Eu tinha conseguido!: he throws his arms up, xp orbs burst")
def s40():
    t0, t1 = W_(339), W_(342)
    g, H, tops, crs = end_world(t0, t1, crystals=False)
    zh = ez(H, 0, -8)
    h = hero((0.5, -7.5, zh), yaw=0, cracked=True)
    h.pose(t0 + 0.2, armR=(-170, 0, 20), armL=(-170, 0, -20), head=(-15, 0, 0))
    VX.puffs("xp", (0.5, -7.5, zh + 1.5), t0 + 0.2, n=30, radius=3.0, life=1.6, size=0.14, color=(0.6, 1, 0.3))
    cam = Cam(lens=24)
    cam.orbit(t0, t1, (0.5, -7.5, zh + 1.2), 4.6, -20, 20, pitch=4, lens=24, steps=2)
    hud(t0, t1, hearts=2, food=1, armor=1, xp=0.3, xp1=1.0, level=18)
    sfx(t0 + 0.2, "cheer", 0.7); sfx(t0 + 0.3, "coin", 0.6)


@V.shot(41, W_(342), W_(354), "Depois de vinte dias, havia derrotado o maior chefe: wide, the exit portal lights up")
def s41():
    t0, t1 = W_(342), W_(354)
    g = VX.Grid()
    H, tops = MC.end_island(g)
    for x in range(-2, 3):
        for y in range(-2, 3):
            if x * x + y * y <= 5 and (x, y) != (0, 0):
                g[x, y, 0] = "end_portal"
    VX.build(g, "end")
    VX.sky("end", 60, 0, haze=(60, 220))
    MC.end_lights()
    light("exitL", "POINT", (0, 0, 1.5), energy=1500, color=(0.4, 1.0, 0.8), size=2)
    h = hero((0.5, -5.5, 1), yaw=0, cracked=True)
    cam = Cam(lens=22)
    cam.key(t0, (0.5, -12, 3), (0.5, 0, 1.5), lens=24)
    cam.key(t1, (-20, -40, 22), (0, 0, 2), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=4, food=2, armor=1, xp=0.1, level=30)
    sfx(t0, "rise", 0.6)


@V.shot(42, W_(354), W_(361), "minha aventura ainda nao tinha terminado: he looks into the exit portal, smiles")
def s42():
    t0, t1 = W_(354), W_(361)
    g = VX.Grid()
    H, tops = MC.end_island(g)
    for x in range(-2, 3):
        for y in range(-2, 3):
            if x * x + y * y <= 5 and (x, y) != (0, 0):
                g[x, y, 0] = "end_portal"
    VX.build(g, "end")
    VX.sky("end", 60, 0, haze=(60, 220))
    MC.end_lights()
    light("exitL", "POINT", (0, 0, 1.5), energy=1500, color=(0.4, 1.0, 0.8), size=2)
    zh = ez(H, 0, -3)
    h = hero((0.5, -3.0, zh), yaw=180, cracked=True)
    h.pose(t0, head=(25, 0, 0)); h.pose(t1, head=(10, 0, 0))
    cam = Cam(lens=28)
    cam.key(t0, (3.5, -7.5, zh + 2.4), (0.5, -1, zh), lens=28)
    cam.key(t1, (2.5, -6.5, zh + 2.0), (0.5, -1.5, zh + 0.6), lens=32)
    hud(t0, t1, hearts=4, food=2, armor=1, xp=0.1, level=30)


@V.shot(43, W_(361), V.end, "construir algo realmente impressionante: back home, sunset over the fortress, fade")
def s43():
    t0, t1 = W_(361), V.end
    g, info = MC.fortress_world(mode="dusk", damaged=False, sun=(5, -80))
    h = MC.hero_at((0.5, -16, 1), yaw=180, tool="sword", tier="diamond", armour="iron", cracked=True)
    h.pose(t0, head=(-10, 0, 0))
    cam = Cam(lens=24)
    cam.key(t0, (0.5, -24, 2.4), (0.5, -10, 5), lens=24)
    cam.key(t1, (-12, -40, 18), (0.5, 0, 4), lens=22, ease="EASE_IN_OUT")
    MC.fade(t1 - 1.0, t1)
    hud(t0, t1 - 1, hearts=6, food=6, armor=1, xp=0.1, level=30)
