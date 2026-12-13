"""mc30_p2 - parte 2 do video longo "30 dias no Minecraft": dias 4-6 (casa, caverna de ferro, armadura, fazenda).
Shot times come from the narration (W_(i) = start of word i of audio/words.json)."""
import math, random
from shotkit import *
from rbx import core, voxel as VX, mcsets as MC
from mathutils import Vector

V = Video(__file__)
W_ = V.w
HX, HY = -16, 2            # the new house (7x6, door on -Y), farm in front of it
EYE = 1.62


# ----------------------------------------------------------------------------------------------- helpers
def home(g, H, house=True, farm=1, pen=False, inside=False, stage=None):
    """Flatten the home plot and build the house (+ farm, + animal pen). stage: None = done,
    'none' = empty plot. inside=True takes out the +X wall for indoor shots."""
    for x in range(HX - 6, 3):
        for y in range(HY - 16, HY + 10):
            if (x, y) not in H:
                continue
            for z in range(1, 14):
                g[x, y, z] = None
            for z in range(-3, 0):
                if g[x, y, z] is None:
                    g[x, y, z] = "dirt"
            g[x, y, 0] = "grass"; H[(x, y)] = 0
            g[x, y, 1] = None
    if stage == "none":
        return
    if house:
        MC.house(g, HX, HY, 1, w=7, d=6, h=4, door_dx=3)
        g[HX + 1, HY + 4, 1] = "bed"; g[HX + 2, HY + 4, 1] = "bed"
        g[HX + 5, HY + 4, 1] = "chest"; g[HX + 5, HY + 3, 1] = "chest"
        g[HX + 1, HY + 1, 1] = "crafting"; g[HX + 5, HY + 1, 1] = "furnace"; g.front[(HX + 5, HY + 1, 1)] = "furnace_front"
        if inside:
            for y in range(HY + 1, HY + 5):
                for z in range(1, 5):
                    g[HX + 6, y, z] = None
    if farm >= 1:
        MC.farm_plot(g, HX, HY - 9, 0, w=7, d=5, crop="wheat")
    if farm >= 2:
        MC.farm_plot(g, HX + 9, HY - 9, 0, w=6, d=5, crop="potatoes")
        MC.farm_plot(g, HX + 9, HY - 3, 0, w=6, d=3, crop="carrots", water=False)
    if pen:
        for x in range(-7, 2):
            for y in (HY + 1, HY + 8):
                g[x, y, 1] = "log"
        for y in range(HY + 1, HY + 9):
            for x in (-7, 1):
                g[x, y, 1] = "log"
        g[-3, HY + 1, 1] = None
        for i in range(4):
            g[-5 + i * 2, HY + 1, 2] = "planks" if i % 2 else None


def world(t0, t1, mode="day", sun=(35, -50), bounds=(-50, -40, 30, 40), animals=0, hk=None, edit=None, clear=None, **kw):
    """The overworld with the home plot. hk: kwargs for home() (default: house + small farm)."""
    c2 = clear
    clear = lambda x, y: (HX - 8 <= x <= 4 and HY - 18 <= y <= HY + 12) or bool(c2 and c2(x, y))
    hk = {} if hk is None else hk

    def ed(g, H):
        home(g, H, **hk)
        if edit:
            edit(g, H)
    return MC.overworld(bounds=bounds, mode=mode, sun=sun, clear=clear, animals=animals, t_anim=(t0, t1), edit=ed, **kw)


def appear(mob, t):
    for ob in [mob.root] + list(mob.root.children_recursive):
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t) - 1)
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t))


def arrow(name, p0, p1, t0, t1):
    a = VX.item(name, "arrow", px=0.035)
    d = Vector(p1) - Vector(p0)
    a.rotation_euler = (0, -math.atan2(d.z, d.xy.length), math.atan2(d.y, d.x))
    a.location = p0
    a.hide_render = True; a.keyframe_insert("hide_render", frame=F(t0) - 1)
    a.hide_render = False; a.keyframe_insert("hide_render", frame=F(t0))
    a.keyframe_insert("location", frame=F(t0))
    a.location = p1; a.keyframe_insert("location", frame=F(t1))
    for fc in core.fcurves(a.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
    sfx(t0, "whoosh", 0.35); sfx(t1, "thud", 0.3)
    return a


def tunnel(seed=1, L=30, drop=0, ores=(), w=1):
    """A dug corridor through stone along +Y, x in [-w, w]; every 3 blocks it steps down `drop`.
    Returns (g, floor(y) -> z of the floor block)."""
    g = VX.Grid()
    lo = -2 - drop * (L // 3)
    g.fill(-w - 4, -3, lo - 3, w + 4, L + 3, 7, "stone")
    rnd = random.Random(seed)
    fl = {}
    for y in range(-3, L):
        f = -drop * (max(0, y) // 3)
        fl[y] = f
        for x in range(-w, w + 1):
            for z in range(f + 1, f + 4):
                g[x, y, z] = None
    for p in list(g.b):
        if g.b[p] == "stone":
            r = rnd.random()
            if r < 0.035:
                g[p] = "coal_ore"
            elif r < 0.06:
                g[p] = "cobble"
            elif r < 0.075 and p[2] < -6:
                g[p] = "deepslate"
    for p, k in ores:
        g[p] = k
    return g, (lambda y: fl.get(int(math.floor(y)), 0))


def cave_sky():
    VX.sky("cave", 30, 0, haze=(10, 45))


def fill_light(loc, energy=400, color=(0.55, 0.65, 1.0), size=8):
    light(f"fill{len(core.CUES)}_{int(loc[0])}_{int(loc[1])}", "AREA", loc, energy=energy, color=color, size=size)


HUD4 = dict(hearts=10, food=8, xp=0.3, level=1)
HUD5 = dict(hearts=10, food=7, xp=0.55, level=2)
HUD6 = dict(hearts=10, food=9, armor=8, xp=0.2, level=4)


# ----------------------------------------------------------------------------------------------- DIA 4
@V.shot(1, 0.0, W_(2), "DIA 4 title over the dirt shelter at dawn")
def s01():
    t0, t1 = 0.0, W_(2)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-40, -30, 45, 50), mode="dawn", sun=(8, -70), shelter=True)
    cam = Cam(lens=24)
    cam.key(t0, (sx - 12, sy - 18, 8), (sx + 2, sy + 2, 2), lens=24)
    cam.key(t1, (sx - 9, sy - 15, 6.5), (sx + 2, sy + 2, 2), lens=24)
    hud(t0 + 0.1, t1, title="DIA 4")
    sfx(t0 + 0.05, "rise", 0.8); sfx(t0 + 0.17, "thud", 0.6)


@V.shot(2, W_(2), W_(16), "Depois de passar alguns dias naquele abrigo: he steps out and looks back at the dirt box")
def s02():
    t0, t1 = W_(2), W_(16)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-30, -25, 40, 40), mode="day", sun=(25, -60), shelter=True, animals=4, t_anim=(t0, t1))
    d = (sx + 2.5, sy - 0.5, 1)
    h = MC.hero_at((sx + 2.5, sy + 1.5, 1), yaw=0, tool="sword", tier="stone")
    h.walk(t0 + 0.3, t0 + 2.6, (sx + 2.5, sy + 1.5, 1), (sx + 2.5, sy - 3.5, 1), rate=2.0)
    h.at(t0 + 3.4, yaw=0); h.at(t0 + 4.2, yaw=180)
    h.pose(t0 + 4.4, head=(10, 0, 0)); h.pose(t0 + 6.5, head=(-8, 0, 15)); h.pose(t0 + 8.5, head=(-8, 0, -15))
    h.pose(t1, head=(0, 0, 0))
    cam = Cam(lens=28)
    cam.key(t0, (sx + 7, sy - 6, 2.4), (sx + 2.5, sy + 1, 1.8), lens=28)
    cam.key(t0 + 4.2, (sx + 6, sy - 7.5, 2.2), (sx + 2.5, sy - 1, 1.8), lens=28)
    cam.key(t1, (sx - 0.5, sy - 8.5, 2.0), (sx + 2.5, sy - 2, 2.0), lens=32, ease="EASE_IN_OUT")
    hud(t0, t1, **HUD4)


@V.shot(3, W_(16), W_(28), "caixa de terra para sempre: comic slow push on the ugly dirt box, a block falls off")
def s03():
    t0, t1 = W_(16), W_(28)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-30, -25, 40, 40), mode="day", sun=(30, -60), shelter=True, build=False)
    MC.mine_block("crumble", g, (sx + 4, sy, 3), t0 + 4.5, t0 + 5.0, drop=True)
    VX.build(g, "world")
    cam = Cam(lens=30)
    cam.key(t0, (sx + 2.5, sy - 12, 2.2), (sx + 2.5, sy + 2, 2.0), lens=30)
    cam.key(t1, (sx + 2.5, sy - 6.5, 1.8), (sx + 2.5, sy + 2, 2.1), lens=36, ease="EASE_IN_OUT")
    sfx(t0 + 0.4, "crickets", 0.4)


@V.shot(4, W_(28), W_(42), "procurar um terreno adequado: he walks along the river bank, tracking side cam")
def s04():
    t0, t1 = W_(28), W_(42)
    g, H, ex = MC.overworld(bounds=(-45, -10, 25, 40), mode="day", sun=(35, -40), animals=6, t_anim=(t0, t1),
                            clear=lambda x, y: -28 < x < 16 and -1 < y < 13)
    pts = [(10, 9), (0, 10), (-10, 9), (-20, 9)]
    tm = [t0 + (t1 - t0) * k / 3 for k in range(4)]
    h = MC.hero_at((10, 9, MC.ground_z(H, 10, 9)), yaw=90, tool="sword", tier="stone")
    for i in range(3):
        a, b = pts[i], pts[i + 1]
        h.walk(tm[i], tm[i + 1], (a[0], a[1], MC.ground_z(H, *a)), (b[0], b[1], MC.ground_z(H, *b)), rate=2.0)
    h.pose(tm[1] + 0.3, head=(0, 0, 40)); h.pose(tm[1] + 1.6, head=(0, 0, -30)); h.pose(tm[2] + 1, head=(0, 0, 0))
    cam = Cam(lens=30)
    cam.key(t0, (12, 2.5, 3.2), (9, 9, 2), lens=30)
    cam.key(tm[1], (2, 3.5, 3.4), (-1, 10, 2), lens=30, interp="LINEAR")
    cam.key(tm[2], (-8, 2.5, 3.6), (-11, 9, 2), lens=30, interp="LINEAR")
    cam.key(t1, (-16, 1, 5.5), (-22, 7, 2), lens=28)
    sfx(t0, "wind", 0.3)


@V.shot(5, W_(42), W_(48), "coletar madeira: POV chopping a log with the stone axe")
def s05():
    t0, t1 = W_(42), W_(48)
    def ed(g, H):
        VX.tree(g, -24, -2, H[(-24, -2)] + 1, random.Random(3))
    g, H, ex = world(t0, t1, edit=ed, build=False, tree_density=0.03, hk=dict(stage="none"))
    z = H[(-24, -2)] + 1
    for k in range(3):
        MC.mine_block(f"log{k}", g, (-24, -2, z + k), t0 + 0.1 + k * 1.15, t0 + 1.0 + k * 1.15)
    VX.build(g, "world")
    eye = Vector((-23.5, -4.0, z + EYE))
    light("povfill", "POINT", (-23.5, -5.5, z + 2.5), energy=250, color=(1, 0.95, 0.85), size=1)
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (-23.5, -1.5, z + 0.5), lens=24)
    cam.key(t0 + 1.2, tuple(eye), (-23.5, -1.5, z + 1.5), lens=24)
    cam.key(t1, tuple(eye), (-23.5, -1.5, z + 2.6), lens=24)
    grip = MC.pov_arm(cam, what="axe", tier="stone")
    MC.swing_pov(grip, [t0 + 0.2 + 0.23 * i for i in range(int((t1 - t0 - 0.4) / 0.23))], sound=False)
    hud(t0, t1, cross=True, **HUD4)


@V.shot(6, W_(48), W_(55), "e pedra: POV mining a stone outcrop, cobble drops pile up")
def s06():
    t0, t1 = W_(48), W_(55)
    def ed(g, H):
        for x in range(-22, -17):
            for y in range(-10, -7):
                for zz in range(1, 4):
                    g[x, y, zz] = "stone" if (x + zz) % 4 else "cobble"
    g, H, ex = world(t0, t1, edit=ed, build=False, hk=dict(stage="none"))
    b = 0
    cells = [(-20, -10, 1), (-19, -10, 1), (-20, -10, 2), (-19, -10, 2)]
    dt = (t1 - t0 - 0.3) / len(cells)
    for k, p in enumerate(cells):
        MC.mine_block(f"st{k}", g, p, t0 + 0.15 + k * dt, t0 + 0.15 + (k + 0.8) * dt)
    VX.build(g, "world")
    eye = Vector((-19.0, -12.4, 1 + EYE))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (-19.5, -9.5, 1.4), lens=24)
    cam.key(t0 + dt * 2, tuple(eye), (-19.0, -9.5, 1.6), lens=24)
    cam.key(t1, tuple(eye), (-19.5, -9.5, 2.4), lens=24)
    grip = MC.pov_arm(cam, what="pick", tier="stone")
    MC.swing_pov(grip, [t0 + 0.25 + 0.24 * i for i in range(int((t1 - t0 - 0.4) / 0.24))], sound=False)
    hud(t0, t1, cross=True, **HUD4)


@V.shot(7, W_(55), W_(72), "construindo paredes, colocando janelas: the house rises block by block, orbit")
def s07():
    t0, t1 = W_(55), W_(72)
    g, H, ex = world(t0, t1, build=False, hk=dict(farm=0))
    cells = sorted([p for p in g.b if HX - 1 <= p[0] <= HX + 7 and HY - 1 <= p[1] <= HY + 6 and p[2] >= 1],
                   key=lambda p: (p[2], math.atan2(p[1] - HY - 3, p[0] - HX - 3)))
    MC.place_blocks("hb", g, cells, t0 + 0.3, t1 - 1.2)
    VX.build(g, "world")
    h = MC.hero_at((HX + 3.5, HY - 2.0, 1), yaw=0, tool=None)
    for k in range(int((t1 - t0 - 1.5) / 0.6)):
        h.swing(t0 + 0.3 + k * 0.6)
    c = (HX + 3.5, HY + 3, 2.5)
    cam = Cam(lens=24)
    cam.orbit(t0, t1, c, 15, -35, 55, pitch=24, lens=24, steps=6, pitch1=14)
    hud(t0, t1, **HUD4)


@V.shot(8, W_(72), W_(81), "uma pequena plantacao ao lado da casa: wheat pops up row by row")
def s08():
    t0, t1 = W_(72), W_(81)
    g, H, ex = world(t0, t1, build=False, hk=dict(farm=1))
    crops = sorted([p for p in g.b if g.b[p] == "wheat"], key=lambda p: (p[1], p[0]))
    MC.place_blocks("wh", g, crops, t0 + 0.4, t1 - 1.5)
    VX.build(g, "world")
    h = MC.hero_at((HX + 8, HY - 6, 1), yaw=90, tool=None)
    h.pose(t0, armR=(-40, 0, 0)); h.pose(t1, armR=(-50, 0, 0), head=(15, 0, 0))
    cam = Cam(lens=26)
    cam.key(t0, (HX + 13, HY - 15, 6.5), (HX + 3.5, HY - 6.5, 0.5), lens=26)
    cam.key(t1, (HX + 10, HY - 14, 4.5), (HX + 3.5, HY - 6.5, 0.8), lens=28)
    hud(t0, t1, **HUD4)
    for k in range(4):
        sfx(t0 + 0.6 + k * 1.5, "pop", 0.3)


@V.shot(9, W_(81), W_(94), "INDOOR lugar confortavel para dormir: inside, bed, chests, furnace glow, torch")
def s09():
    t0, t1 = W_(81), W_(94)
    g, H, ex = world(t0, t1, mode="dusk", sun=(10, -80), hk=dict(inside=True))
    VX.torch("itorch", (HX + 3.5, HY + 4.6, 2.2), energy=80)
    light("fglow", "POINT", (HX + 5.5, HY + 0.4, 1.5), energy=60, color=(1, 0.5, 0.15), size=0.3)
    light("ifill", "AREA", (HX + 9, HY + 3, 4), energy=250, color=(1, 0.8, 0.6), size=4)
    h = MC.hero_at((HX + 3.5, HY + 2.2, 1), yaw=180, tool=None)
    h.walk(t0 + 0.5, t0 + 2.5, (HX + 3.5, HY + 1.5, 1), (HX + 3.5, HY + 3.2, 1), rate=1.6)
    h.at(t0 + 3.2, yaw=-90); h.pose(t0 + 4, head=(10, 0, 20)); h.pose(t0 + 7, head=(0, 0, -20)); h.pose(t1, head=(0, 0, 0))
    cam = Cam(lens=22)
    cam.key(t0, (HX + 10.5, HY + 1.5, 2.6), (HX + 2.5, HY + 3, 1.6), lens=22)
    cam.key(t1, (HX + 9.0, HY + 3.4, 2.4), (HX + 2, HY + 2.5, 1.6), lens=24)
    hud(t0, t1, **HUD4)
    sfx(t0 + 0.4, "door", 0.6)


@V.shot(10, W_(94), W_(100), "Mas ainda faltava uma coisa essencial: dusk, slow push on him in front of the house")
def s10():
    t0, t1 = W_(94), W_(100)
    g, H, ex = world(t0, t1, mode="dusk", sun=(8, -85))
    h = MC.hero_at((HX + 3.5, HY - 1.5, 1), yaw=0, tool="sword", tier="stone")
    h.pose(t0, head=(5, 0, 0)); h.pose(t1, head=(15, 0, 0), armR=(-25, 0, 0))
    cam = Cam(lens=30)
    cam.push(t0, t1, (HX + 3.5, HY - 1.5, 1.8), 6.5, 3.2, yaw=10, pitch=6, lens=30, lens1=36)
    hud(t0, t1, **HUD4)


@V.shot(11, W_(100), W_(118), "precisava de ferro... parar de ser derrotado: zombie knocks him down at night, red flash")
def s11():
    t0, t1 = W_(100), W_(118)
    g, H, ex = world(t0, t1, mode="night", sun=(35, 60))
    tm = t0 + 5.5
    h = MC.hero_at((HX + 3.5, HY - 3, 1), yaw=180, tool="sword", tier="stone")
    z = VX.Mob("z1", "zombie", (HX + 3.5, HY - 12, 1), yaw=0)
    z.walk(t0, tm, (HX + 3.5, HY - 12, 1), (HX + 3.5, HY - 4.3, 1), rate=1.6, zombie=True)
    z.swing(tm - 0.2, big=True); z.swing(tm + 1.4, big=True); z.swing(tm + 2.8, big=True)
    h.swing(tm - 1.0); h.hurt(tm); h.hurt(tm + 1.4); h.hurt(tm + 2.8)
    h.at(tm, loc=(HX + 3.5, HY - 3, 1)); h.at(tm + 0.3, loc=(HX + 3.5, HY - 2.2, 1))
    h.at(tm + 2.8, loc=(HX + 3.5, HY - 2.2, 1)); h.at(tm + 3.4, loc=(HX + 3.5, HY - 1.2, 0.6))
    h.rot(tm + 2.8, "body", 0); h.rot(tm + 3.4, "body", -70)
    sk = VX.Mob("sk1", "skeleton", (HX - 4, HY - 9, 1), yaw=-60)
    sk.hold(VX.item("sk1_bow", "bow"))
    sk.pose(t0, armR=(-90, 0, 0), armL=(-90, 0, 20))
    arrow("ar1", (HX - 3.5, HY - 9.2, 2.4), (HX + 3.4, HY - 3.1, 1.9), tm + 1.0, tm + 1.35)
    light("moonfill", "AREA", (HX + 3, HY - 8, 10), energy=1500, color=(0.5, 0.6, 1.0), size=12)
    cam = Cam(lens=26)
    cam.key(t0, (HX + 10, HY - 1, 3.0), (HX + 3.5, HY - 8, 1.6), lens=26)
    cam.key(tm, (HX + 9, HY - 1.5, 2.6), (HX + 3.5, HY - 4, 1.4), lens=28)
    cam.key(t1, (HX + 8, HY - 1.5, 2.0), (HX + 3.5, HY - 2, 0.8), lens=32)
    for k, tt in enumerate((tm, tm + 1.4, tm + 2.8)):
        MC.shake(cam, tt, tt + 0.35, amp=0.03, seed=k)
        sfx(tt, "bonk", 0.6)
    MC.fade(t1 - 1.2, t1)
    hud(t0, tm, hearts=10, food=6, xp=0.3, level=1)
    hud(tm, tm + 1.4, hearts=10, hearts1=7, food=6, xp=0.3, level=1, hurt_at=tm)
    hud(tm + 1.4, tm + 2.8, hearts=7, hearts1=4, food=6, xp=0.3, level=1, hurt_at=tm + 1.4)
    hud(tm + 2.8, t1, hearts=4, hearts1=0, food=6, xp=0.3, level=1, hurt_at=tm + 2.8)
    sfx(t0 + 0.5, "zombie", 0.7)


# ----------------------------------------------------------------------------------------------- DIA 5
@V.shot(12, W_(118), W_(120), "DIA 5 title: a dark cave mouth in a stone hill")
def s12():
    t0, t1 = W_(118), W_(120)
    g, H, ex = cave_hill(t0, t1)
    cam = Cam(lens=26)
    cam.key(t0, (CX - 4, CY + 15, 5), (CX + 1.5, CY - 2, 3), lens=26)
    cam.key(t1, (CX - 3, CY + 12.5, 4.2), (CX + 1.5, CY - 2, 2.6), lens=26)
    hud(t0 + 0.1, t1, title="DIA 5")
    sfx(t0 + 0.05, "rise", 0.8); sfx(t0 + 0.17, "thud", 0.6)


CX, CY = 10, -22          # cave mouth (tunnel along -Y into the hill)


def cave_hill(t0, t1, mode="day", sun=(30, -40)):
    def ed(g, H):
        for x in range(CX - 16, CX + 18):
            for y in range(CY - 24, CY + 18):
                if (x, y) not in H:
                    continue
                for z in range(1, 16):
                    g[x, y, z] = None
                for z in range(-3, 0):
                    if g[x, y, z] is None:
                        g[x, y, z] = "dirt"
                g[x, y, 0] = "grass"; H[(x, y)] = 0
        for x in range(CX - 14, CX + 16):
            for y in range(CY - 22, CY + 1):
                d = ((x - CX - 1) / 13) ** 2 + ((y - CY + 11) / 12) ** 2
                if d > 1 or (x, y) not in H:
                    continue
                top = int(11 * (1 - d) ** 0.6) + max(0, H[(x, y)])
                for z in range(1, top + 1):
                    g[x, y, z] = "stone"
                g[x, y, top] = "grass" if top < 8 else "stone"
                H[(x, y)] = top
        for y in range(CY - 12, CY + 1):
            for x in range(CX, CX + 3):
                for z in range(1, 4):
                    g[x, y, z] = None
        for p in ((CX - 1, CY - 2, 2), (CX + 3, CY - 4, 3), (CX + 4, CY - 1, 5)):
            g[p] = "coal_ore"
    return world(t0, t1, mode=mode, sun=sun, bounds=(-30, -50, 40, 10), edit=ed,
                 clear=lambda x, y: CX - 16 <= x <= CX + 18 and CY - 24 <= y <= CY + 18)


@V.shot(13, W_(120), W_(140), "Preparei tochas, espada e picareta... caverna: he walks to the cave mouth, places a torch, enters")
def s13():
    t0, t1 = W_(120), W_(140)
    g, H, ex = cave_hill(t0, t1)
    h = MC.hero_at((CX + 1.5, CY + 10, 1), yaw=0, tool="pick", tier="stone")
    h.walk(t0, t0 + 3.5, (CX + 1.5, CY + 10, 1), (CX + 1.5, CY + 1.2, 1), rate=2.0)
    h.swing(t0 + 4.0)
    tc = VX.torch("mouthT", (CX + 0.3, CY + 0.4, 1.3), energy=120)
    MC.pop_in(tc, t0 + 4.2)
    sfx(t0 + 4.2, "place", 0.6)
    h.walk(t0 + 6.0, t1, (CX + 1.5, CY + 1.2, 1), (CX + 1.5, CY - 9, 1), rate=1.8)
    cam = Cam(lens=26)
    cam.key(t0, (CX + 6, CY + 14, 3.2), (CX + 1.5, CY + 4, 2), lens=26)
    cam.key(t0 + 4.5, (CX + 4.5, CY + 6, 2.6), (CX + 1.5, CY, 2), lens=28)
    cam.key(t1, (CX + 1.5, CY + 6, 2.2), (CX + 1.5, CY - 6, 1.8), lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, **HUD5)
    sfx(t0 + 8, "wind", 0.4)


def cave_shot(t0, t1, seed, L=30, drop=0, ores=(), torches=(), fill=(0, 0, 4), fill_e=150, sky=True):
    g, fl = tunnel(seed, L=L, drop=drop, ores=ores)
    for i, p in enumerate(torches):
        VX.torch(f"ct{i}", p, energy=90)
    light(f"cfill{seed}", "AREA", fill, energy=fill_e, color=(0.55, 0.65, 1.0), size=6)
    if sky:
        cave_sky()
    return g, fl


@V.shot(14, W_(140), W_(148), "No comeco, apenas carvao e pedra: POV mining coal in the corridor")
def s14():
    t0, t1 = W_(140), W_(148)
    g, fl = cave_shot(t0, t1, 3, ores=[((2, 6, 2), "coal_ore"), ((2, 7, 2), "coal_ore"), ((2, 6, 3), "coal_ore")],
                      torches=[(-0.6, 3.6, 1.2), (0.5, 12.5, 1.2)], fill=(0, 4, 3.6))
    cells = [(2, 6, 2), (2, 7, 2), (2, 6, 3)]
    dt = (t1 - t0 - 0.4) / 3
    for k, p in enumerate(cells):
        MC.mine_block(f"coal{k}", g, p, t0 + 0.2 + k * dt, t0 + 0.2 + (k + 0.8) * dt)
    VX.build(g, "cave")
    eye = Vector((0.2, 5.6, 1 + EYE))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (2.5, 6.5, 2.4), lens=24)
    cam.key(t0 + dt * 1.1, tuple(eye), (2.5, 7.5, 2.5), lens=24)
    cam.key(t1, tuple(eye), (2.5, 6.5, 3.4), lens=24)
    grip = MC.pov_arm(cam, what="pick", tier="stone")
    MC.swing_pov(grip, [t0 + 0.25 + 0.24 * i for i in range(int((t1 - t0 - 0.4) / 0.24))], sound=False)
    hud(t0, t1, cross=True, **HUD5)


@V.shot(15, W_(148), W_(159), "quanto mais fundo eu descia: he walks down a stair tunnel, torches on the walls")
def s15():
    t0, t1 = W_(148), W_(159)
    tor = [(-0.7, y + 0.5, -(y // 3) + 2.2) for y in range(2, 30, 6)]
    g, fl = cave_shot(t0, t1, 5, L=34, drop=1, torches=tor, fill=(0, 10, 1), fill_e=120)
    VX.build(g, "cave")
    ys = [1, 9, 17, 25]
    tm = [t0 + (t1 - t0) * k / 3 for k in range(4)]
    h = MC.hero_at((0.5, ys[0] + 0.5, fl(ys[0]) + 1), yaw=180, tool="pick", tier="stone")
    for i in range(3):
        h.walk(tm[i], tm[i + 1], (0.5, ys[i] + 0.5, fl(ys[i]) + 1), (0.5, ys[i + 1] + 0.5, fl(ys[i + 1]) + 1), rate=1.8)
    cam = Cam(lens=24)
    for i, t in enumerate(tm):
        y = ys[i] - 4.5
        cam.key(t, (0.6, y, fl(y) + 3.0), (0.5, ys[i] + 2, fl(ys[i]) + 1.5), lens=24, interp="LINEAR" if 0 < i < 3 else "BEZIER")
    hud(t0, t1, **HUD5)
    for k in range(6):
        sfx(t0 + 0.4 + k * 1.6, "footsteps", 0.25)


@V.shot(16, W_(159), W_(162), "Finalmente encontrei ferro!: close-up push on iron ore, sparkle")
def s16():
    t0, t1 = W_(159), W_(162)
    ores = [((2, 5, 1), "iron_ore"), ((2, 5, 2), "iron_ore"), ((2, 6, 2), "iron_ore"), ((2, 4, 2), "iron_ore"), ((2, 6, 1), "iron_ore")]
    g, fl = cave_shot(t0, t1, 7, ores=ores, torches=[(-0.6, 5.5, 1.2)], fill=(0, 5, 3.5), fill_e=200)
    VX.build(g, "cave")
    VX.puffs("glint", (1.9, 5.5, 2.0), t0 + 0.3, n=10, radius=1.2, life=1.0, size=0.14, color=(1, 0.9, 0.7))
    cam = Cam(lens=26)
    cam.key(t0, (-0.6, 3.0, 2.6), (2.0, 5.5, 2.0), lens=24)
    cam.key(t1, (0.6, 4.6, 2.3), (2.0, 5.5, 2.0), lens=34, ease="EASE_OUT")
    sfx(t0 + 0.2, "sparkle", 0.9); sfx(t0 + 0.1, "ding", 0.5)
    hud(t0, t1, cross=True, **HUD5)


@V.shot(17, W_(162), W_(170), "Comecei a minerar tudo: POV mining iron ore fast, drops float")
def s17():
    t0, t1 = W_(162), W_(170)
    cells = [(2, 5, 1), (2, 5, 2), (2, 6, 2), (2, 4, 2), (2, 6, 1)]
    g, fl = cave_shot(t0, t1, 7, ores=[(p, "iron_ore") for p in cells], torches=[(-0.6, 5.5, 1.2)], fill=(0, 5, 3.5), fill_e=200)
    dt = (t1 - t0 - 0.3) / len(cells)
    for k, p in enumerate(cells):
        MC.mine_block(f"iron{k}", g, p, t0 + 0.15 + k * dt, t0 + 0.15 + (k + 0.75) * dt)
    VX.build(g, "cave")
    eye = Vector((0.0, 5.3, 1 + EYE))
    cam = Cam(lens=24)
    for k, p in enumerate(cells):
        cam.key(t0 + k * dt + 0.1, tuple(eye), (p[0] + 0.5, p[1] + 0.5, p[2] + 0.5), lens=24)
    cam.key(t1, tuple(eye), (2.5, 5.5, 1.8), lens=24)
    grip = MC.pov_arm(cam, what="pick", tier="stone")
    MC.swing_pov(grip, [t0 + 0.2 + 0.22 * i for i in range(int((t1 - t0 - 0.4) / 0.22))], sound=False)
    hud(t0, t1, cross=True, hearts=10, food=7, xp=0.55, xp1=0.95, level=2)


@V.shot(18, W_(170), W_(181), "aquela caverna estava cheia de monstros: a big cavern, monsters in the dark")
def s18():
    t0, t1 = W_(170), W_(181)
    g = VX.Grid()
    floor, spots = MC.cavern(g, (0, 0, 0), size=(40, 32, 16), seed=11)
    VX.build(g, "cave")
    cave_sky()
    F_ = lambda x, y: floor.get((x, y), 0) + 1
    MC.cave_lights(spots, floor, (0, 0, 0), energy=0.45, torches=[(-8, -2, F_(-8, -2) + 1.2)])
    light("cf18", "AREA", (0, 0, F_(0, 0) + 9), energy=200, color=(0.5, 0.6, 1.0), size=18)
    rnd = random.Random(5)
    for i in range(7):
        kind = ("zombie", "skeleton", "spider", "zombie", "creeper", "skeleton", "zombie")[i]
        x, y = rnd.uniform(-4, 9), rnd.uniform(-7, 7)
        m = VX.Mob(f"cm{i}", kind, (x, y, F_(int(x), int(y))), yaw=110 + rnd.uniform(-30, 30))
        if i % 2:
            MC.idle(m, t0, t1, seed=i)
        else:
            x1 = x - 3
            m.walk(t0, t1, (x, y, F_(int(x), int(y))), (x1, y, F_(int(x1), int(y))), rate=1.3, zombie=kind == "zombie")
        if kind == "spider":
            light(f"eye{i}", "POINT", (x - 0.6, y, F_(int(x), int(y)) + 0.6), energy=8, color=(1, 0.1, 0.05), size=0.1)
    cam = Cam(lens=22)
    cam.key(t0, (-9, -3, F_(-9, -3) + 2.2), (3, 0, F_(3, 0) + 1.2), lens=24)
    cam.key(t1, (-7, -5, F_(-7, -5) + 1.8), (3, 0, F_(3, 0) + 1.2), lens=28)
    hud(t0, t1, **HUD5)
    sfx(t0 + 0.6, "zombie", 0.6); sfx(t0 + 4, "hiss", 0.3); sfx(t0 + 7, "zombie", 0.5)


@V.shot(19, W_(181), W_(196), "Um zumbi atras de mim, dois esqueletos disparando flechas")
def s19():
    t0, t1 = W_(181), W_(196)
    g, fl = cave_shot(t0, t1, 9, L=36, torches=[(-0.6, 4.5, 1.2), (0.6, 16.5, 1.2), (-0.6, 27.5, 1.2)],
                      fill=(0, 14, 3.6), fill_e=220, sky=True)
    VX.build(g, "cave")
    h = MC.hero_at((0.5, 12, 1), yaw=180, tool="sword", tier="stone")
    z = VX.Mob("zb", "zombie", (0.5, 4, 1), yaw=180)
    tz = t0 + 2.6
    z.walk(t0, tz, (0.5, 4, 1), (0.5, 10.8, 1), rate=1.6, zombie=True)
    z.swing(tz, big=True)
    h.hurt(tz + 0.15)
    h.at(tz + 0.4, yaw=180); h.at(tz + 0.8, yaw=0)
    h.swing(tz + 1.0, big=True); h.swing(tz + 1.6, big=True)
    z.hurt(tz + 1.1); z.hurt(tz + 1.7)
    z.at(tz + 1.0, loc=(0.5, 10.8, 1)); z.at(tz + 1.8, loc=(0.5, 9.2, 1))
    ta = t0 + 5.8
    sks = []
    for i, x in enumerate((-0.4, 1.4)):
        s = VX.Mob(f"sk{i}", "skeleton", (x, 24 + i * 1.5, 1), yaw=0)
        s.hold(VX.item(f"sk{i}_bow", "bow"))
        s.walk(t0 + 3, ta, (x, 26 + i * 1.5, 1), (x, 22 + i * 1.5, 1), rate=1.4)
        s.pose(ta, armR=(-90, 0, 0), armL=(-90, 0, 25))
        sks.append(s)
    h.at(ta - 0.6, yaw=0); h.at(ta - 0.2, yaw=180)
    for k in range(4):
        s = k % 2
        ts = ta + 0.4 + k * 1.3
        arrow(f"ar{k}", (sks[s].root.location.x, 22 + s * 1.5 - 0.6, 2.4), (0.5 + (k - 1.5) * 0.3, 12.6, 1.6 + 0.2 * k), ts, ts + 0.35)
        if k in (1, 3):
            h.hurt(ts + 0.35)
    h.walk(ta + 5.6, t1, (0.5, 12, 1), (0.5, 3, 1), rate=3.2)
    cam = Cam(lens=26)
    cam.key(t0, (1.5, 16.5, 2.5), (0.5, 9, 1.8), lens=26)
    cam.key(tz + 1.8, (1.4, 15.5, 2.4), (0.5, 9.5, 1.7), lens=28)
    cam.key(ta - 0.4, (0.8, 7.5, 2.6), (0.5, 20, 2.0), lens=26)
    cam.key(ta + 5.6, (0.8, 8.0, 2.6), (0.5, 18, 2.0), lens=30)
    cam.key(t1, (0.8, 0.5, 2.6), (0.5, 8, 1.6), lens=26)
    MC.shake(cam, tz, tz + 0.35, amp=0.03)
    hud(t0, tz, **HUD5)
    hud(tz, ta + 1.7, hearts=10, hearts1=8, food=7, xp=0.95, level=2, hurt_at=tz + 0.15)
    hud(ta + 1.7, t1, hearts=8, hearts1=5, food=7, xp=0.95, level=2, hurt_at=ta + 2.05)
    sfx(t0 + 0.5, "zombie", 0.7); sfx(tz + 1.1, "bonk", 0.5); sfx(ta, "gasp", 0.5)


@V.shot(20, W_(196), W_(209), "Tentei encontrar uma saida... passagem mais profunda: running down a dark tunnel")
def s20():
    t0, t1 = W_(196), W_(209)
    tor = [(-0.7, y + 0.5, -(y // 3) * 1 + 2.2) for y in range(4, 40, 9)]
    g, fl = cave_shot(t0, t1, 13, L=44, drop=1, torches=tor, fill=(0, 20, -4), fill_e=150)
    VX.build(g, "cave")
    h = MC.hero_at((0.5, 1.5, fl(1) + 1), yaw=180, tool="sword", tier="stone")
    pts = [1.5, 14.5, 27.5, 39.5]
    tm = [t0 + (t1 - t0) * k / 3 for k in range(4)]
    for i in range(3):
        h.walk(tm[i], tm[i + 1], (0.5, pts[i], fl(pts[i]) + 1), (0.5, pts[i + 1], fl(pts[i + 1]) + 1), rate=3.4, swing=50)
    cam = Cam(lens=24)
    for i, t in enumerate(tm):
        y = pts[i] - 3.8
        cam.key(t, (0.3, y, fl(y) + 2.6), (0.5, pts[i] + 4, fl(pts[i]) + 1.3), lens=24, interp="LINEAR" if 0 < i < 3 else "BEZIER")
    MC.bob(cam, t0, t1, amp=0.03)
    hud(t0, t1, hearts=5, food=6, xp=0.95, level=2)
    sfx(t0, "whoosh", 0.4)
    for k in range(8):
        sfx(t0 + 0.3 + k * 1.5, "footsteps", 0.3)


@V.shot(21, W_(209), W_(217), "Por pouco nao cai em uma enorme ravina: he skids at the edge, gravel falls into lava")
def s21():
    t0, t1 = W_(209), W_(217)
    g, fl = tunnel(17, L=12)
    for x in range(-12, 13):                      # the ravine: a deep cut across the corridor's end
        for y in range(12, 21):
            for z in range(-24, 9):
                g[x, y, z] = None
        for y in range(12, 21):
            g[x, y, -24] = "lava"; g[x, y, -25] = "magma"
        for y in (21, 22):
            for z in range(-25, 9):
                g[x, y, z] = "stone" if (x * 7 + z * 3) % 11 else "cobble"
        for z in range(-25, 9):
            g[x, 11, z] = g[x, 11, z] or "stone"
    for x in range(-1, 2):
        for z in range(1, 4):
            g[x, 11, z] = None
    for x in (-13, 13):
        for y in range(11, 23):
            for z in range(-25, 9):
                g[x, y, z] = "stone"
    for y in range(12, 21):
        for x in range(-12, 13):
            g[x, y, 9] = "stone"
    VX.build(g, "cave")
    cave_sky()
    for i, x in enumerate(range(-10, 11, 5)):
        light(f"rvl{i}", "POINT", (x, 16, -21), energy=900, color=(1, 0.42, 0.1), size=3)
    VX.torch("rt0", (-0.6, 7.5, 1.2), energy=90)
    light("rvfill", "POINT", (0.5, 6, 3), energy=60, color=(0.6, 0.7, 1.0), size=1)
    h = MC.hero_at((0.5, 3, 1), yaw=180, tool="sword", tier="stone")
    te = t0 + 1.4
    h.walk(t0, te, (0.5, 3, 1), (0.5, 11.4, 1), rate=3.4)
    h.rot(te, "body", 0); h.rot(te + 0.15, "body", -18); h.rot(te + 0.7, "body", 6); h.rot(te + 1.4, "body", 0)
    h.pose(te + 0.1, armR=(-60, 0, 40), armL=(-60, 0, -40)); h.pose(te + 1.4, armR=(-20, 0, 0), armL=(-10, 0, 0))
    h.at(te + 1.6, loc=(0.5, 11.4, 1)); h.at(te + 2.4, loc=(0.5, 10.2, 1))
    pb = VX.cube("pebble", "gravel", (0.6, 11.9, 0.8), size=0.4)
    pb.keyframe_insert("location", frame=F(te + 0.1))
    pb.location = (0.9, 14, -23.5); pb.keyframe_insert("location", frame=F(te + 1.8))
    cam = Cam(lens=24)
    cam.key(t0, (1.2, -1.5, 2.8), (0.5, 8, 1.8), lens=26)
    cam.key(te + 0.2, (1.4, 8.0, 2.6), (0.5, 12, 1.6), lens=26)
    cam.key(te + 1.8, (1.6, 10.4, 3.0), (0.6, 15, -18), lens=22)
    cam.key(t1, (1.6, 10.6, 3.1), (0.6, 15.5, -22), lens=20)
    MC.shake(cam, te, te + 0.5, amp=0.025)
    hud(t0, t1, hearts=5, food=6, xp=0.95, level=2)
    sfx(te, "gasp", 0.7); sfx(te + 1.8, "hiss", 0.4)


@V.shot(22, W_(217), W_(236), "Consegui escapar levando ferro: he bursts out of the cave into the late afternoon")
def s22():
    t0, t1 = W_(217), W_(236)
    g, H, ex = cave_hill(t0, t1, mode="dusk", sun=(12, -80))
    VX.torch("mouthT", (CX + 0.3, CY + 0.4, 1.3), energy=120)
    h = MC.hero_at((CX + 1.5, CY - 8, 1), yaw=180, tool="pick", tier="stone")
    h.walk(t0, t0 + 3.0, (CX + 1.5, CY - 8, 1), (CX + 1.5, CY + 4, 1), rate=3.4, swing=50)
    h.walk(t0 + 3.0, t0 + 4.6, (CX + 1.5, CY + 4, 1), (CX + 1.5, CY + 6, 1), rate=1.6)
    h.rot(t0 + 4.8, "body", 0); h.rot(t0 + 5.2, "body", 10); h.rot(t0 + 6.0, "body", 0)
    h.pose(t0 + 5.0, head=(-15, 0, 0)); h.pose(t0 + 6.5, head=(0, 0, 0))
    iron = [VX.cube(f"ing{i}", "iron_block", (CX + 1.5 + (i - 1) * 0.35, CY + 5.3, 2.4), size=0.22) for i in range(3)]
    for i, ob in enumerate(iron):
        MC.pop_in(ob, t0 + 6.5 + i * 0.25)
        ob.keyframe_insert("rotation_euler", frame=F(t0 + 6.5))
        ob.rotation_euler = (0, 0, 6.28); ob.keyframe_insert("rotation_euler", frame=F(t1))
    cam = Cam(lens=26)
    cam.key(t0, (CX + 1.5, CY + 12, 2.2), (CX + 1.5, CY - 2, 1.6), lens=26)
    cam.key(t0 + 4.6, (CX + 3.5, CY + 10, 2.4), (CX + 1.5, CY + 5.5, 1.8), lens=28)
    cam.key(t1, (CX + 7, CY + 13, 5.5), (CX + 1.5, CY + 4, 2.5), lens=28, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=5, food=5, xp=0.95, level=2)
    sfx(t0 + 6.5, "sparkle", 0.7); sfx(t0 + 3.0, "wind", 0.5)


# ----------------------------------------------------------------------------------------------- DIA 6
@V.shot(23, W_(236), W_(238), "DIA 6 title over the house and farm at sunrise")
def s23():
    t0, t1 = W_(236), W_(238)
    g, H, ex = world(t0, t1, mode="dawn", sun=(8, -70), animals=4)
    cam = Cam(lens=24)
    cam.key(t0, (HX + 18, HY - 22, 12), (HX + 3, HY - 3, 2), lens=24)
    cam.key(t1, (HX + 15, HY - 19, 10), (HX + 3, HY - 3, 2), lens=24)
    hud(t0 + 0.1, t1, title="DIA 6")
    sfx(t0 + 0.05, "rise", 0.8); sfx(t0 + 0.17, "thud", 0.6)


@V.shot(24, W_(238), W_(254), "fundir o ferro... primeira armadura completa: furnace glows, flash, iron armour reveal")
def s24():
    t0, t1 = W_(238), W_(254)
    g, H, ex = world(t0, t1, mode="day", sun=(20, -70))
    fz = (HX + 9.5, HY - 1.5, 1.5)
    fu = VX.cube("furn", "furnace", fz)
    fl = light("furnL", "POINT", (fz[0], fz[1] - 0.9, 1.4), energy=10, color=(1, 0.45, 0.1), size=0.3)
    ts = t0 + 5.5
    for k in range(int((ts - t0) / 0.3) + 1):
        bpy.data.lights["furnL"].energy = 25 + 25 * ((k * 7) % 3)
        bpy.data.lights["furnL"].keyframe_insert("energy", frame=F(t0 + k * 0.3))
    for i in range(3):
        ig = VX.cube(f"ingot{i}", "iron_block", (fz[0] - 0.3 + i * 0.3, fz[1] - 0.9, 2.15), size=0.2)
        MC.pop_in(ig, t0 + 1.4 + i * 1.2)
        sfx(t0 + 1.4 + i * 1.2, "clink", 0.6)
    h0 = MC.hero_at((HX + 7.5, HY - 2.5, 1), yaw=-90, tool=None, name="hero0")
    h0.pose(t0, head=(10, 0, 0))
    h0.vanish(ts)
    h1 = MC.hero_at((HX + 7.5, HY - 2.5, 1), yaw=-90, tool="sword", tier="iron", name="hero1", armour="iron")
    h1.hold(VX.item("shield", "shield", tier="iron"), arm="armL")
    appear(h1, ts)
    h1.at(ts + 1.0, yaw=-90); h1.at(ts + 2.0, yaw=0)
    h1.pose(ts + 2.2, armR=(-160, 0, 10), head=(-15, 0, 0)); h1.pose(ts + 4.5, armR=(-30, 0, 0), head=(0, 0, 0))
    VX.puffs("armfx", (HX + 7.5, HY - 2.5, 1.6), ts, n=14, radius=1.4, life=0.8, size=0.2, color=(1, 1, 1))
    cam = Cam(lens=28)
    cam.key(t0, (HX + 12.5, HY - 6.5, 2.4), (fz[0] - 0.5, fz[1], 1.5), lens=30)
    cam.key(ts - 0.2, (HX + 11, HY - 6.5, 2.3), (HX + 8.5, HY - 2, 1.6), lens=30)
    cam.orbit(ts, t1, (HX + 7.5, HY - 2.5, 1.7), 4.6, 30, 150, pitch=4, lens=28, steps=5, pitch1=12)
    hud(t0, ts, hearts=7, food=6, xp=0.95, level=2)
    hud(ts, t1, hearts=10, food=6, armor=8, xp=0.1, level=3)
    sfx(ts, "sparkle", 1.0); sfx(ts + 0.05, "rise", 0.5)


@V.shot(25, W_(254), W_(265), "uma espada melhor, um escudo e ferramentas extras: iron sword, shield, pick and axe on a chest")
def s25():
    t0, t1 = W_(254), W_(265)
    g, H, ex = world(t0, t1, mode="day", sun=(25, -60))
    h = MC.hero_at((HX + 7.5, HY - 2.5, 1), yaw=0, tool="sword", tier="iron", armour="iron")
    h.hold(VX.item("shield", "shield"), arm="armL")
    h.pose(t0, armL=(-60, 0, 30)); h.pose(t0 + 0.6, armL=(-80, 0, 40))
    h.swing(t0 + 1.8, big=True); h.swing(t0 + 2.4, big=True)
    tools = []
    for i, (what, tier) in enumerate((("pick", "iron"), ("axe", "iron"), ("pick", "stone"))):
        it = VX.item(f"tool{i}", what, tier=tier, px=0.045)
        it.location = (HX + 5.5 + i * 0.9, HY - 5.6, 1.25)
        it.rotation_euler = (0, 0, 0.2)
        MC.pop_in(it, t0 + 4.2 + i * 0.7)
        sfx(t0 + 4.2 + i * 0.7, "pop", 0.5)
        tools.append(it)
    cam = Cam(lens=28)
    cam.key(t0, (HX + 9.5, HY - 7.5, 2.2), (HX + 7.5, HY - 2.5, 1.8), lens=28)
    cam.key(t0 + 3.6, (HX + 9.5, HY - 7.8, 2.4), (HX + 7.2, HY - 3, 1.6), lens=30)
    cam.key(t1, (HX + 6.8, HY - 8.5, 2.6), (HX + 6.4, HY - 5.6, 1.4), lens=34, ease="EASE_IN_OUT")
    hud(t0, t1, **HUD6)
    sfx(t0 + 1.8, "whoosh", 0.6); sfx(t0 + 2.4, "whoosh", 0.6)


@V.shot(26, W_(265), W_(271), "Agora eu estava muito mais protegido: a zombie hits, he does not flinch, one swing")
def s26():
    t0, t1 = W_(265), W_(271)
    g, H, ex = world(t0, t1, mode="day", sun=(25, -60))
    h = MC.hero_at((HX + 7.5, HY - 11, 1), yaw=90, tool="sword", tier="iron", armour="iron")
    h.hold(VX.item("shield", "shield"), arm="armL")
    z = VX.Mob("zz", "zombie", (HX + 2, HY - 11, 1), yaw=-90)
    th = t0 + 1.6
    z.walk(t0, th, (HX + 2, HY - 11, 1), (HX + 6.4, HY - 11, 1), rate=1.6, zombie=True)
    z.swing(th, big=True)
    VX.puffs("clank", (HX + 7.0, HY - 11, 2.0), th + 0.1, n=6, radius=0.4, life=0.3, size=0.1, color=(1, 1, 0.8))
    h.pose(th + 0.2, head=(0, 0, -20)); h.pose(th + 0.9, head=(0, 0, 0))
    h.swing(th + 1.4, big=True)
    z.hurt(th + 1.5)
    z.at(th + 1.5, loc=(HX + 6.4, HY - 11, 1)); z.at(th + 2.0, loc=(HX + 4.4, HY - 11, 1.6)); z.at(th + 2.4, loc=(HX + 3.8, HY - 11, 1))
    z.vanish(th + 2.5)
    VX.puffs("zpoof", (HX + 3.8, HY - 11, 1.4), th + 2.5, n=10, radius=1.0, life=0.7)
    cam = Cam(lens=28)
    cam.key(t0, (HX + 5, HY - 16, 2.2), (HX + 5, HY - 11, 1.6), lens=28)
    cam.key(t1, (HX + 6, HY - 15.5, 2.0), (HX + 5.5, HY - 11, 1.6), lens=32)
    hud(t0, t1, **HUD6)
    sfx(th + 0.1, "clink", 0.8); sfx(th + 1.4, "whoosh", 0.6); sfx(th + 1.5, "bonk", 0.6); sfx(th + 2.5, "poof", 0.6)


@V.shot(27, W_(271), W_(281), "melhorar minha base: wide crane over the house, he hammers new blocks")
def s27():
    t0, t1 = W_(271), W_(281)
    g, H, ex = world(t0, t1, mode="day", sun=(30, -60), animals=4)
    h = MC.hero_at((HX - 2, HY + 2, 1), yaw=-90, tool="axe", tier="iron", armour="iron")
    for k in range(10):
        h.swing(t0 + 0.4 + k * 0.7)
    cells = [(HX - 1, HY + 1 + i, 1) for i in range(4)] + [(HX - 1, HY + 1 + i, 2) for i in range(4)]
    for p in cells:
        g[p] = "cobble"
    MC.place_blocks("wall", g, cells, t0 + 0.5, t1 - 2)
    cam = Cam(lens=24)
    cam.key(t0, (HX - 9, HY - 8, 3), (HX - 1, HY + 2, 1.8), lens=26)
    cam.key(t1, (HX - 12, HY - 12, 12), (HX + 3, HY, 1), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **HUD6)


@V.shot(28, W_(281), W_(297), "Aumentei a plantacao, cercas para os animais, baus: farm expands, animals in a pen")
def s28():
    t0, t1 = W_(281), W_(297)
    g, H, ex = world(t0, t1, mode="day", sun=(35, -50), hk=dict(farm=2, pen=True), build=False)
    newcrops = sorted([p for p in g.b if g.b[p] in ("potatoes", "carrots")], key=lambda p: (p[0], p[1]))
    MC.place_blocks("nc", g, newcrops, t0 + 0.4, t0 + 5.5)
    fence = sorted([p for p in g.b if g.b[p] == "log" and -7 <= p[0] <= 1 and HY + 1 <= p[1] <= HY + 8 and p[2] == 1],
                   key=lambda p: math.atan2(p[1] - HY - 4.5, p[0] + 3))
    MC.place_blocks("fn", g, fence, t0 + 6, t0 + 10)
    VX.build(g, "world")
    rnd = random.Random(2)
    for i, k in enumerate(("cow", "pig", "sheep", "cow", "pig", "sheep")):
        x, y = rnd.uniform(-6, 0), rnd.uniform(HY + 2.5, HY + 7)
        m = VX.Mob(f"pa{i}", k, (x, y, 1), yaw=rnd.uniform(0, 360))
        MC.wander(m, t0, t1, (x, y, 1), seed=i, r=1.0, speed=0.7)
        appear(m, t0 + 10.5 + i * 0.4)
        sfx(t0 + 10.5 + i * 0.4, "pop", 0.3)
    cam = Cam(lens=24)
    cam.key(t0, (HX + 18, HY - 16, 9), (HX + 10, HY - 6, 0.5), lens=26)
    cam.key(t0 + 6, (HX + 19, HY - 6, 9), (-3, HY + 4, 1), lens=26)
    cam.key(t1, (HX + 20, HY + 1, 7), (-3, HY + 4.5, 1), lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, **HUD6)


@V.shot(29, W_(297), W_(308), "uma verdadeira fazenda: high drone over the whole base, river behind")
def s29():
    t0, t1 = W_(297), W_(308)
    g, H, ex = world(t0, t1, mode="day", sun=(30, -40), hk=dict(farm=2, pen=True), bounds=(-60, -40, 35, 45))
    rnd = random.Random(2)
    for i, k in enumerate(("cow", "pig", "sheep", "cow", "pig", "sheep")):
        x, y = rnd.uniform(-6, 0), rnd.uniform(HY + 2.5, HY + 7)
        MC.wander(VX.Mob(f"pa{i}", k, (x, y, 1), yaw=rnd.uniform(0, 360)), t0, t1, (x, y, 1), seed=i, r=1.0, speed=0.7)
    h = MC.hero_at((HX + 3.5, HY - 2, 1), yaw=0, tool="sword", tier="iron", armour="iron")
    h.walk(t0, t1 - 2, (HX + 3.5, HY - 2, 1), (HX + 12, HY - 2.5, 1), rate=1.6)
    cam = Cam(lens=22)
    cam.key(t0, (HX - 8, HY - 24, 20), (HX + 6, HY - 2, 0), lens=22)
    cam.key(t1, (HX + 22, HY - 22, 17), (HX + 6, HY, 0), lens=22, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.3)


@V.shot(30, W_(308), W_(318), "senti que estava conseguindo controlar: sunset, he stands on the house roof looking out")
def s30():
    t0, t1 = W_(308), W_(318)
    g, H, ex = world(t0, t1, mode="dusk", sun=(7, -95), hk=dict(farm=2, pen=True))
    rz = 1 + 4 + 3 + 1
    h = MC.hero_at((HX + 3.5, HY + 3.5, rz), yaw=90, tool="sword", tier="iron", armour="iron")
    h.pose(t0, head=(-5, 0, 0)); h.pose(t1, head=(-10, 0, 10))
    cam = Cam(lens=30)
    cam.key(t0, (HX - 2.5, HY + 0.5, rz + 1.2), (HX + 6, HY + 3.5, rz + 1.6), lens=30)
    cam.key(t1, (HX - 3.5, HY + 6, rz + 2.4), (HX + 8, HY + 3, rz + 1.2), lens=32)
    hud(t0, t1, **HUD6)
    sfx(t0, "crickets", 0.3)


@V.shot(31, W_(318), W_(329), "nao queria passar os dias plantando batatas: POV planting potatoes, sighs, bored")
def s31():
    t0, t1 = W_(318), W_(329)
    g, H, ex = world(t0, t1, mode="day", sun=(35, -50), hk=dict(farm=2, pen=True), build=False)
    row = [(HX + 9 + i, HY - 9, 1) for i in range(6) if HX + 9 + i != HX + 12]
    for p in row:
        g[p] = "potatoes"
    MC.place_blocks("pt", g, row, t0 + 0.6, t0 + 5.0)
    VX.build(g, "world")
    eye = Vector((HX + 11.5, HY - 11.5, 1 + EYE))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (HX + 9.5, HY - 8.5, 0.6), lens=24)
    cam.key(t0 + 5.0, tuple(eye), (HX + 15, HY - 8.5, 0.6), lens=24)
    cam.key(t0 + 6.5, tuple(eye), (HX + 13, HY - 6, 2.2), lens=24)
    cam.key(t1, tuple(eye), (HX + 13, HY + 6, 4.2), lens=24)
    grip = MC.pov_arm(cam, what=None)
    MC.swing_pov(grip, [t0 + 0.6 + i * 0.9 for i in range(5)], sound=False)
    hud(t0, t1, cross=True, **HUD6)


@V.shot(32, W_(329), V.end, "queria encontrar diamantes: push toward far snowy mountains, a diamond glints, fade")
def s32():
    t0 = W_(329)
    t1 = V.end
    g, H, ex = MC.overworld(bounds=(-100, -10, -10, 85), mode="day", sun=(18, -110), tufts=False, haze=(80, 260))
    d = VX.cube("dia", "diamond_ore", (-52, 44, 22), size=3.0)
    d.keyframe_insert("rotation_euler", frame=F(t0)); d.rotation_euler = (0, 0, 3.1); d.keyframe_insert("rotation_euler", frame=F(t1))
    MC.pop_in(d, t0 + 2.0, dur=0.3)
    light("dial", "POINT", (-52, 40, 24), energy=4000, color=(0.4, 1.0, 0.95), size=2)
    cam = Cam(lens=26)
    cam.key(t0, (-18, -6, 10), (-52, 44, 20), lens=26)
    cam.key(t1, (-30, 12, 16), (-52, 44, 22), lens=34, ease="EASE_IN_OUT")
    MC.fade(t1 - 1.0, t1)
    sfx(t0 + 2.0, "sparkle", 0.9); sfx(t0 + 0.2, "wind", 0.6)
