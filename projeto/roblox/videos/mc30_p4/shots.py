"""mc30_p4 - parte 4 do video longo "30 dias no Minecraft": dias 12-16 (portal do Nether, Ghast, fortaleza do Nether,
Blazes e Wither Skeletons, volta para casa, caca aos Endermen).  W_(i) = start of word i of audio/words.json."""
import math, random
from shotkit import *
from rbx import core, voxel as VX, mcsets as MC
from mathutils import Vector

V = Video(__file__)
W_ = V.w
EYE = 1.62
PORTAL = (4, -24)              # nether portal in the fortress courtyard (frame along x, 4 wide)
NFX = (14, -6)                 # nether fortress x0, y0

H12 = dict(hearts=10, food=10, armor=8, xp=0.2, level=10)
H13 = dict(hearts=9, food=8, armor=7, xp=0.4, level=10)
H15 = dict(hearts=10, food=10, armor=8, xp=0.6, level=14)


def title(t0, t1, txt):
    hud(t0 + 0.1, t1, title=txt)
    sfx(t0 + 0.05, "rise", 0.8); sfx(t0 + 0.17, "thud", 0.6)


def hero(loc, yaw=0, tool="sword", tier="diamond", **kw):
    return MC.hero_at(loc, yaw=yaw, tool=tool, sword=tool is not None, tier=tier, armour="iron", **kw)


def base(mode="day", sun=(30, -50), portal=True, edit=None, torches=True):
    px, py = PORTAL
    st = {}
    def ed(g):
        if portal:
            st["pc"] = MC.nether_portal(g, px, py, 1)
        if edit:
            edit(g)
    g, info = MC.fortress_world(mode=mode, damaged=False, sun=sun, edit=ed, torches=torches)
    if portal:
        pc = st["pc"]
        light("npl", "POINT", (pc[0], pc[1] - 1.2, pc[2]), energy=400, color=(0.6, 0.25, 1.0), size=2)
    return g, st.get("pc")


def nether(bounds=(-40, -40, 40, 40), seed=8, fortress=False, edit=None, fill=6000, los=()):
    g = VX.Grid()
    H = MC.nether_land(g, bounds=bounds, seed=seed)
    ex = {"H": H}
    if fortress:
        ex["door"] = MC.nether_fortress(g, NFX[0], NFX[1], 12)
    if edit:
        edit(g, H)
    if callable(los):
        los = los(H, ex)
    for a, b, *fr in los:
        MC.carve_los(g, a, b, frac=fr[0] if fr else 1.0)
    VX.build(g, "nether")
    VX.sky("nether", 30, 0, haze=(25, 110))
    light("nfill", "AREA", (0, 0, 45), energy=fill, color=(1, 0.45, 0.25), size=70)
    return g, H, ex


def nz(H, x, y):
    return max(H.get((int(math.floor(x)), int(math.floor(y))), 0), 0) + 1


def corridor_nf(t0, t1, L=34, edit=None):
    """Inside the nether fortress: a dark nether-brick corridor along +Y, with window slits and soul fire light."""
    g = VX.Grid()
    g.fill(-4, -3, 0, 4, L + 3, 6, "nether_bricks")
    for y in range(-3, L):
        for x in range(-2, 3):
            for z in range(1, 5):
                g[x, y, z] = None
    for y in range(2, L, 6):
        g[-3, y, 3] = None; g[3, y, 3] = None
        g[-3, y, 2] = "glowstone" if y % 12 == 2 else "nether_bricks"
    if edit:
        edit(g)
    VX.build(g, "nf")
    VX.sky("nether", 30, 0, haze=(10, 50))
    for i, y in enumerate(range(4, L, 8)):
        light(f"nfl{i}", "POINT", (0, y, 3.6), energy=140, color=(1, 0.5, 0.2), size=0.6)
    return g


# ----------------------------------------------------------------------------------------------- DIA 12
@V.shot(1, 0.0, W_(2), "DIA 12 title over the fortress at sunrise")
def s01():
    t0, t1 = 0.0, W_(2)
    g, pc = base(mode="dawn", sun=(8, -70), portal=False)
    cam = Cam(lens=22)
    cam.key(t0, (30, -40, 22), (0, -2, 2), lens=22)
    cam.key(t1, (27, -37, 20), (0, -2, 2), lens=22)
    title(t0, t1, "DIA 12")


@V.shot(2, W_(2), W_(14), "construi meu portal para o Nether: obsidian frame rises, flint spark, purple fills it")
def s02():
    t0, t1 = W_(2), W_(14)
    px, py = PORTAL
    st = {}
    def ed(g):
        st["pc"] = MC.nether_portal(g, px, py, 1)
        frame = sorted([p for p in g.b if g.b[p] == "obsidian" and p[1] == py], key=lambda p: (p[2], p[0]))
        inner = [p for p in g.b if g.b[p] == "portal"]
        MC.place_blocks("ob", g, frame, t0 + 0.4, t0 + 6.0)
        st["inner"] = MC.place_blocks("pp", g, inner, t0 + 7.2, t0 + 7.6, sound=False)
    g, info = MC.fortress_world(mode="day", damaged=False, sun=(30, -50), edit=ed)
    pc = st["pc"]
    L = light("npl", "POINT", (pc[0], pc[1] - 1.2, pc[2]), energy=0, color=(0.6, 0.25, 1.0), size=2)
    l = bpy.data.lights["npl"]; l.energy = 0; l.keyframe_insert("energy", frame=F(t0 + 7.2)); l.energy = 500; l.keyframe_insert("energy", frame=F(t0 + 7.8))
    h = hero((pc[0] + 3.0, pc[1] - 2.5, 1), yaw=50, tool=None)
    for k in range(9):
        h.swing(t0 + 0.4 + k * 0.62)
    h.swing(t0 + 7.0, big=True)
    VX.puffs("spark", (pc[0], pc[1] - 0.4, 1.4), t0 + 7.05, n=8, radius=0.5, life=0.4, size=0.1, color=(1, 0.8, 0.3))
    VX.puffs("pfx", (pc[0], pc[1] - 0.3, pc[2]), t0 + 7.4, n=16, radius=1.6, life=2.0, size=0.12, color=(0.7, 0.3, 1.0))
    cam = Cam(lens=26)
    cam.key(t0, (pc[0] + 5, pc[1] - 9, 3), (pc[0], pc[1], 2.5), lens=26)
    cam.key(t1, (pc[0] + 2, pc[1] - 7, 2.4), (pc[0], pc[1], 2.6), lens=28, ease="EASE_IN_OUT")
    hud(t0, t1, **H12)
    sfx(t0 + 7.0, "click", 0.8); sfx(t0 + 7.3, "teleport", 0.6)


@V.shot(3, W_(14), W_(25), "Preparei comida, armadura, espada e blocos: gear pops in around him, orbit")
def s03():
    t0, t1 = W_(14), W_(25)
    g, pc = base()
    p = (pc[0] + 3, pc[1] - 4, 1)
    h = hero(p, yaw=0)
    kit = ["hay", "iron_block", "cobble", "cobble", "hay", "diamond_block"]
    for i, k in enumerate(kit):
        a = math.radians(-70 + i * 28)
        ob = VX.cube(f"kb{i}", k, (p[0] + 1.6 * math.sin(a), p[1] - 1.6 * math.cos(a), 2.6 + 0.25 * (i % 2)), size=0.35)
        tt = t0 + 0.5 + i * 1.0
        MC.pop_in(ob, tt)
        ob.keyframe_insert("rotation_euler", frame=F(tt)); ob.rotation_euler = (0, 0, 4); ob.keyframe_insert("rotation_euler", frame=F(t1))
        sfx(tt, "pop", 0.5)
    cam = Cam(lens=28)
    cam.orbit(t0, t1, (p[0], p[1], 1.8), 5.5, -30, 40, pitch=8, lens=28, steps=4, pitch1=4)
    hud(t0, t1, **H12)


@V.shot(4, W_(25), W_(29), "Quando atravessei o portal: he walks into the purple, flash")
def s04():
    t0, t1 = W_(25), W_(29)
    g, pc = base()
    h = hero((pc[0], pc[1] - 3.5, 1), yaw=0)
    h.walk(t0, t1 - 0.4, (pc[0], pc[1] - 3.5, 1), (pc[0], pc[1] + 0.2, 1), rate=1.8)
    VX.puffs("pfx", (pc[0], pc[1] - 0.3, pc[2]), t0, n=16, radius=1.6, life=3.0, size=0.12, color=(0.7, 0.3, 1.0))
    cam = Cam(lens=26)
    cam.key(t0, (pc[0] + 1, pc[1] - 8.5, 2.2), (pc[0], pc[1], 2.2), lens=26)
    cam.key(t1, (pc[0] + 0.2, pc[1] - 3.5, 2.4), (pc[0], pc[1], 2.4), lens=22, ease="EASE_IN")
    MC.white_flash(cam, t1 - 0.3, peak=30, dur=0.3)
    sfx(t0 + 0.6, "teleport", 0.9)


@V.shot(5, W_(29), W_(34), "encontrei um lugar completamente diferente: he steps out of a portal into red light")
def s05():
    t0, t1 = W_(29), W_(34)
    def ed(g, H):
        for x in range(-3, 6):
            for y in range(-6, 4):
                for z in range(H.get((x, y), 4) + 1, 16):
                    g[x, y, z] = None
                for z in range(-2, 5):
                    g[x, y, z] = "netherrack"
                H[(x, y)] = 4
        ex2["pc"] = MC.nether_portal(g, 0, 2, 5)
    ex2 = {}
    g, H, ex = nether(edit=ed)
    pc = ex2["pc"]
    light("npl", "POINT", (pc[0], pc[1] - 1.2, pc[2]), energy=300, color=(0.6, 0.25, 1.0), size=2)
    h = hero((pc[0], pc[1] + 0.2, 5), yaw=180)
    h.walk(t0 + 0.3, t0 + 2.8, (pc[0], pc[1] - 0.2, 5), (pc[0], pc[1] - 4, 5), rate=1.6)
    h.pose(t0 + 3.2, head=(-10, 0, 30)); h.pose(t1, head=(-10, 0, -30))
    cam = Cam(lens=24)
    cam.key(t0, (pc[0] + 3, pc[1] - 9, 6.6), (pc[0], pc[1], 6.2), lens=24)
    cam.key(t1, (pc[0] + 5, pc[1] - 8, 7.4), (pc[0] - 2, pc[1] - 4, 6), lens=24)
    MC.white_flash(cam, t0, peak=20, dur=0.4)
    hud(t0, t1, **H12)
    sfx(t0, "teleport", 0.6); sfx(t0 + 1, "wind", 0.6)


@V.shot(6, W_(34), W_(45), "lava por todos os lados, criaturas e penhascos: huge crane over the lava sea, ghast far away")
def s06():
    t0, t1 = W_(34), W_(45)
    g, H, ex = nether(bounds=(-50, -50, 50, 50))
    gh = VX.Mob("gh", "ghast", (14, 22, 20), yaw=200, scale=3.5)
    MC.hover(gh, t0, t1, amp=0.8)
    for i, (x, y) in enumerate(((-10, 6), (4, -14))):
        b = VX.Mob(f"bz{i}", "blaze", (x, y, nz(H, x, y) + 1), yaw=0)
        MC.hover(b, t0, t1, amp=0.3)
    cam = Cam(lens=22)
    cam.key(t0, (-26, -30, 10), (0, 0, 6), lens=22)
    cam.key(t1, (-30, -22, 28), (10, 15, 6), lens=20, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.7); sfx(t0 + 4, "hiss", 0.3)


@V.shot(7, W_(45), W_(51), "O ambiente parecia um verdadeiro inferno: slow push into red haze, embers drift")
def s07():
    t0, t1 = W_(45), W_(51)
    g, H, ex = nether(seed=11, los=[((-16, -20, 28), (4, 6, 4), 0.5), ((-11, -14, 26), (6, 8, 4), 0.5)])
    VX.puffs("emb", (0, 0, 8), t0, n=30, radius=10, life=6, size=0.08, color=(1, 0.5, 0.15))
    cam = Cam(lens=26)
    cam.key(t0, (-16, -20, 28), (4, 6, 4), lens=24)
    cam.key(t1, (-11, -14, 26), (6, 8, 4), lens=26)
    sfx(t0, "wind", 0.6)


@V.shot(8, W_(51), W_(58), "precisava tomar muito cuidado: he places a cobble bridge over the lava, block by block")
def s08():
    t0, t1 = W_(51), W_(58)
    cells = [(x, 0, 3) for x in range(0, 12)]
    def ed(g, H):
        for x in range(-8, 1):
            for y in range(-3, 4):
                for z in range(-2, 4):
                    g[x, y, z] = "netherrack"
                H[(x, y)] = 3
        for x in range(1, 16):
            for y in range(-6, 7):
                for z in range(-2, 14):
                    g[x, y, z] = None
                g[x, y, -1] = "lava"; H[(x, y)] = -1
        for p in cells:
            g[p] = "cobble"
        MC.place_blocks("br", g, cells, t0 + 0.3, t1 - 0.4)
    g, H, ex = nether(seed=8, edit=ed)
    h = hero((0.5, 0.5, 4), yaw=-90, tool=None)
    h.walk(t0 + 0.3, t1, (-0.5, 0.5, 4), (9.5, 0.5, 4), rate=1.4, face=True)
    for k in range(int((t1 - t0) / 0.55)):
        h.swing(t0 + 0.3 + k * 0.55)
    cam = Cam(lens=26)
    cam.key(t0, (-3, -6, 6.5), (2, 0.5, 4), lens=26)
    cam.key(t1, (6, -6.5, 6.5), (10, 0.5, 3.5), lens=26)
    hud(t0, t1, **H12)


@V.shot(9, W_(58), W_(73), "Uma unica queda... perderia todos os equipamentos: his pickaxe tumbles down into the lava and burns")
def s09():
    t0, t1 = W_(58), W_(73)
    def ed(g, H):
        for x in range(-6, 14):
            for y in range(-2, 3):
                g[x, y, 3] = "cobble"
        for x in range(-6, 14):
            for y in list(range(-10, -2)) + list(range(3, 10)):
                for z in range(0, 14):
                    g[x, y, z] = None
                g[x, y, -1] = "lava"
    g, H, ex = nether(seed=8, edit=ed)
    h = hero((3.5, 0.5, 4), yaw=0)
    h.pose(t0, head=(30, 0, 0))
    tf = t0 + 3.0
    items = []
    for i, (what, tier) in enumerate((("pick", "diamond"), ("sword", "diamond"), ("axe", "iron"))):
        it = VX.item(f"fall{i}", what, tier=tier, px=0.05)
        x0 = 3.5 + (i - 1) * 0.8
        it.location = (x0, -2.6, 3.6); it.keyframe_insert("location", frame=F(tf + i * 1.4))
        it.rotation_euler = (0, 0, 0); it.keyframe_insert("rotation_euler", frame=F(tf + i * 1.4))
        it.location = (x0 + 0.4, -3.4, -0.6); it.keyframe_insert("location", frame=F(tf + i * 1.4 + 1.3))
        it.rotation_euler = (6, 3, 1); it.keyframe_insert("rotation_euler", frame=F(tf + i * 1.4 + 1.3))
        it.hide_render = False; it.keyframe_insert("hide_render", frame=F(tf + i * 1.4 + 1.5) - 1)
        it.hide_render = True; it.keyframe_insert("hide_render", frame=F(tf + i * 1.4 + 1.5))
        VX.puffs(f"burn{i}", (x0 + 0.4, -3.4, -0.3), tf + i * 1.4 + 1.4, n=6, radius=0.4, life=0.8, size=0.25, color=(0.3, 0.3, 0.3))
        sfx(tf + i * 1.4 + 1.4, "hiss", 0.6)
    cam = Cam(lens=26)
    cam.key(t0, (3.5, -1.0, 7), (3.5, -4, -1), lens=26)
    cam.key(t1, (4.5, -1.5, 6), (3.8, -3.6, -1), lens=32, ease="EASE_IN_OUT")
    hud(t0, t1, **H12)


@V.shot(10, W_(73), W_(85), "estava determinado: close push on his face, red rim light")
def s10():
    t0, t1 = W_(73), W_(85)
    tg = lambda H: (0.5, 0.5, nz(H, 0, 0) + 1.7)
    g, H, ex = nether(seed=13, los=lambda H, ex: [(orbit_pos(tg(H), 5.4, 20, 2), tg(H))])
    x, y = 0, 0
    z = nz(H, x, y)
    h = hero((x + 0.5, y + 0.5, z), yaw=20)
    h.pose(t0, head=(-5, 0, 0)); h.pose(t0 + 2, armR=(-70, 0, 0), head=(-10, 0, 0))
    light("rim", "POINT", (x + 2, y + 3, z + 3), energy=500, color=(1, 0.35, 0.1), size=0.5)
    cam = Cam(lens=30)
    cam.push(t0, t1, (x + 0.5, y + 0.5, z + 1.7), 5.0, 2.4, yaw=20, pitch=2, lens=30, lens1=38)
    hud(t0, t1, **H12)


# ----------------------------------------------------------------------------------------------- DIA 13
@V.shot(11, W_(85), W_(87), "DIA 13 title: wide nether")
def s11():
    t0, t1 = W_(85), W_(87)
    g, H, ex = nether(bounds=(-50, -50, 50, 50), seed=17)
    cam = Cam(lens=22)
    cam.key(t0, (-30, -30, 24), (0, 0, 4), lens=22)
    cam.key(t1, (-27, -28, 22), (0, 0, 4), lens=22)
    title(t0, t1, "DIA 13")


def bridge_set(t0, t1, edit=None):
    def ed(g, H):
        for x in range(-25, 26):
            for y in range(-12, 13):
                for z in range(-1, 20):
                    g[x, y, z] = None
                g[x, y, -2] = "lava"; H[(x, y)] = -2
        for x in range(-25, 26):
            g[x, 0, 6] = "cobble"
        for x in range(-25, -18):
            for y in range(-3, 4):
                for z in range(-2, 7):
                    g[x, y, z] = "netherrack"
        if edit:
            edit(g, H)
    return nether(seed=19, bounds=(-60, -50, 60, 50), edit=ed)


@V.shot(12, W_(87), W_(96), "fui atacado por um Ghast: a ghast rises from behind the cliff, screams")
def s12():
    t0, t1 = W_(87), W_(96)
    g, H, ex = bridge_set(t0, t1)
    gh = VX.Mob("gh", "ghast", (2, 22, -6), yaw=180, scale=4.0)
    gh.at(t0, loc=(2, 22, -6)); gh.at(t0 + 3.5, loc=(2, 18, 12))
    MC.hover(gh, t0 + 3.5, t1, amp=0.6)
    h = hero((-6, 0.5, 7), yaw=-90)
    h.walk(t0, t0 + 2.5, (-12, 0.5, 7), (-6, 0.5, 7), rate=1.6)
    h.at(t0 + 3.0, yaw=0); h.pose(t0 + 3.4, head=(-20, 0, 0))
    cam = Cam(lens=24)
    cam.key(t0, (-8, -9, 9), (-6, 2, 7.5), lens=24)
    cam.key(t0 + 3.5, (-9, -8, 8), (0, 18, 13), lens=22, ease="EASE_IN_OUT")
    cam.key(t1, (-8, -7, 7.6), (1, 18, 13), lens=26)
    hud(t0, t1, **H13)
    sfx(t0 + 3.3, "aww", 0.6); sfx(t0 + 3.4, "hiss", 0.4)


@V.shot(13, W_(96), W_(112), "bolas de fogo e quase destruiu a ponte: fireballs blast the bridge apart behind him")
def s13():
    t0, t1 = W_(96), W_(112)
    hits = [t0 + 1.6, t0 + 5.2, t0 + 8.8]
    xs = [-2, 4, 9]
    def ed(g, H):
        for k, (tt, x) in enumerate(zip(hits, xs)):
            MC.blast(g, [(x + d, 0, 6) for d in (-1, 0, 1)], tt, (x, 0, 6.5), push=4, up=4, seed=k)
    g, H, ex = bridge_set(t0, t1, edit=ed)
    gh = VX.Mob("gh", "ghast", (2, 18, 12), yaw=180, scale=4.0)
    MC.hover(gh, t0, t1, amp=0.6)
    h = hero((10, 0.5, 7), yaw=90)
    h.walk(t0, t1 - 1, (12, 0.5, 7), (-14, 0.5, 7), rate=3.4, swing=50)
    cam = Cam(lens=24)
    cam.key(t0, (16, -9, 10), (8, 0.5, 7), lens=24)
    cam.key(t1, (-8, -10, 10), (-12, 0.5, 7), lens=24)
    for k, (tt, x) in enumerate(zip(hits, xs)):
        MC.fireball(f"fb{k}", (2, 16, 13), (x, 0.3, 6.6), tt - 1.2, tt, cam=cam)
        VX.debris(f"bd{k}", (x, 0, 6.5), "cobble", n=10, t=tt, speed=5, up=4, seed=k)
    hud(t0, t1, hearts=9, hearts1=6, food=8, armor=7, xp=0.4, level=10)
    sfx(t0 + 0.3, "aww", 0.5)


@V.shot(14, W_(112), W_(120), "Consegui escapar, mas estava completamente perdido: he stops, looks left and right in the haze")
def s14():
    t0, t1 = W_(112), W_(120)
    g, H, ex = nether(seed=23)
    x, y = 2, -4
    z = nz(H, x, y)
    h = hero((x + 0.5, y + 0.5, z), yaw=0)
    h.pose(t0, head=(0, 0, 50)); h.pose(t0 + 2, head=(0, 0, -50)); h.pose(t0 + 4, head=(-10, 0, 10)); h.pose(t1, head=(10, 0, 0))
    cam = Cam(lens=26)
    cam.orbit(t0, t1, (x + 0.5, y + 0.5, z + 1.3), 6, 10, -50, pitch=14, lens=26, steps=3, pitch1=24)
    hud(t0, t1, hearts=6, food=7, armor=7, xp=0.4, level=10)
    sfx(t0, "wind", 0.6)


@V.shot(15, W_(120), W_(129), "alguns recursos interessantes: POV mining glowstone and gold")
def s15():
    t0, t1 = W_(120), W_(129)
    g = VX.Grid()
    g.fill(-4, 3, 0, 4, 6, 6, "netherrack")
    g.fill(-4, -6, 0, 4, 3, 0, "netherrack")
    cells = [(-1, 3, 2), (0, 3, 2), (1, 3, 3), (0, 3, 3)]
    for i, p in enumerate(cells):
        g[p] = "glowstone" if i % 2 == 0 else "gold_block"
    dt = (t1 - t0 - 0.3) / len(cells)
    for k, p in enumerate(cells):
        MC.mine_block(f"ns{k}", g, p, t0 + 0.15 + k * dt, t0 + 0.15 + (k + 0.75) * dt)
    VX.build(g, "nwall")
    VX.sky("nether", 30, 0, haze=(10, 60))
    light("nfill", "AREA", (0, -3, 8), energy=600, color=(1, 0.45, 0.25), size=10)
    eye = Vector((0.5, 0.6, 1 + EYE))
    cam = Cam(lens=24)
    for k, p in enumerate(cells):
        cam.key(t0 + k * dt + 0.1, tuple(eye), (p[0] + 0.5, p[1] + 0.5, p[2] + 0.5), lens=24)
    cam.key(t1, tuple(eye), (0.5, 3.5, 2.5), lens=24)
    grip = MC.pov_arm(cam, what="pick", tier="diamond")
    MC.swing_pov(grip, [t0 + 0.2 + 0.22 * i for i in range(int((t1 - t0 - 0.4) / 0.22))], sound=False)
    hud(t0, t1, cross=True, hearts=6, food=7, armor=7, xp=0.4, xp1=0.8, level=10)


@V.shot(16, W_(129), W_(144), "atravessar uma regiao enorme de lava: he crosses a long nether-brick bridge, drone tracks")
def s16():
    t0, t1 = W_(129), W_(144)
    def ed(g, H):
        for x in range(-30, 31):
            for y in range(-10, 11):
                for z in range(-1, 20):
                    g[x, y, z] = None
                g[x, y, -2] = "lava"; H[(x, y)] = -2
        MC.nether_bridge(g, -30, 30, 0, 6)
    g, H, ex = nether(seed=29, bounds=(-60, -50, 60, 50), edit=ed)
    h = hero((-20, 0.5, 7), yaw=-90)
    h.walk(t0, t1, (-20, 0.5, 7), (14, 0.5, 7), rate=2.0)
    cam = Cam(lens=24)
    cam.key(t0, (-24, -10, 14), (-18, 0.5, 7), lens=24)
    cam.key(t1, (8, -12, 16), (16, 0.5, 7), lens=24)
    hud(t0, t1, hearts=7, food=6, armor=7, xp=0.8, level=10)
    sfx(t0, "wind", 0.6)


@V.shot(17, W_(144), W_(149), "avistei uma construcao gigantesca: the nether fortress looms out of the haze")
def s17():
    t0, t1 = W_(144), W_(149)
    g, H, ex = nether(bounds=(-30, -50, 70, 40), seed=31, fortress=True,
                      los=[((-20, -36, 30), (34, 2, 16), 0.5), ((-16, -32, 30), (34, 2, 16), 0.5)])
    cam = Cam(lens=26)
    cam.key(t0, (-20, -36, 30), (34, 2, 16), lens=26)
    cam.key(t1, (-16, -32, 30), (34, 2, 16), lens=32, ease="EASE_IN_OUT")
    sfx(t0, "rise", 0.6)


@V.shot(18, W_(149), W_(155), "Exatamente o que eu estava procurando: low angle, he faces the fortress")
def s18():
    t0, t1 = W_(149), W_(155)
    def l18(H, ex):
        z = nz(H, 6, -24)
        return [((6.5 - 1.4, -23.5 - 3.4, z + 2.4), (6.5, -23.5, z + 1.6), 1.0), ((6.5, -23.5, z + 1.6), (14, -2, z + 7), 0.6)]
    g, H, ex = nether(bounds=(-30, -50, 70, 40), seed=31, fortress=True, los=l18)
    x, y = 6, -24
    z = nz(H, x, y)
    h = hero((x + 0.5, y + 0.5, z), yaw=200)
    h.pose(t0, head=(-15, 0, 0)); h.pose(t1, armR=(-70, 0, 0), head=(-15, 0, 0))
    cam = Cam(lens=22)
    cam.key(t0, (x + 0.5 - 1.4, y + 0.5 - 3.4, z + 2.4), (x + 3, y + 10, z + 2.6), lens=24)
    cam.key(t1, (x + 0.5 - 1.2, y + 0.5 - 3.0, z + 2.3), (x + 5, y + 16, z + 5), lens=26)
    hud(t0, t1, hearts=7, food=6, armor=7, xp=0.8, level=10)


@V.shot(19, W_(155), W_(165), "entrar naquele lugar seria muito perigoso: push toward the dark gate, eyes and blaze glow inside")
def s19():
    t0, t1 = W_(155), W_(165)
    def l19(H, ex):
        d = ex["door"]
        return [((d[0] - 2, d[1] - 18, d[2] + 3), (d[0], d[1] - 1.5, d[2] + 1.5)), ((d[0] - 0.5, d[1] - 7, d[2] + 2), (d[0], d[1] - 1.5, d[2] + 1.5))]
    g, H, ex = nether(bounds=(-30, -50, 70, 40), seed=31, fortress=True, los=l19)
    d = ex["door"]
    b = VX.Mob("bz", "blaze", (d[0], d[1] + 3, d[2] + 0.5), yaw=180)
    MC.hover(b, t0, t1, amp=0.3)
    light("bzL", "POINT", (d[0], d[1] + 2.5, d[2] + 1.5), energy=200, color=(1, 0.6, 0.2), size=0.6)
    cam = Cam(lens=26)
    cam.key(t0, (d[0] - 2, d[1] - 18, d[2] + 3), (d[0], d[1], d[2] + 1.5), lens=26)
    cam.key(t1, (d[0] - 0.5, d[1] - 7, d[2] + 2), (d[0], d[1] + 3, d[2] + 1.5), lens=30, ease="EASE_IN")
    sfx(t0 + 2, "hiss", 0.4); sfx(t0 + 6, "zombie", 0.3)


# ----------------------------------------------------------------------------------------------- DIA 14
@V.shot(20, W_(165), W_(167), "DIA 14 title: the fortress hall")
def s20():
    t0, t1 = W_(165), W_(167)
    g, H, ex = nether(bounds=(-30, -50, 70, 40), seed=31, fortress=True)
    cam = Cam(lens=24)
    cam.key(t0, (60, -30, 30), (30, 2, 16), lens=24)
    cam.key(t1, (57, -27, 28), (30, 2, 16), lens=24)
    title(t0, t1, "DIA 14")


@V.shot(21, W_(167), W_(185), "cheia de criaturas: Blazes, Wither Skeletons, corredores escuros: tracking down the corridor")
def s21():
    t0, t1 = W_(167), W_(185)
    g = corridor_nf(t0, t1, L=40)
    rnd = random.Random(4)
    for i in range(3):
        y = 12 + i * 9
        w = VX.Mob(f"ws{i}", "wither_skeleton", (rnd.uniform(-1, 1), y, 1), yaw=180, scale=1.25)
        w.hold(VX.item(f"wsw{i}", "sword", tier="stone"))
        w.walk(t0, t1, (rnd.uniform(-1, 1), y + 4, 1), (rnd.uniform(-1, 1), y - 2, 1), rate=1.2)
    for i in range(3):
        b = VX.Mob(f"bz{i}", "blaze", (rnd.uniform(-1.2, 1.2), 18 + i * 7, 1.6), yaw=180)
        MC.hover(b, t0, t1, amp=0.3)
        light(f"bzl{i}", "POINT", (0, 18 + i * 7, 2.6), energy=120, color=(1, 0.6, 0.2), size=0.5)
    h = hero((0, 1, 1), yaw=180)
    h.walk(t0, t1, (0, 0, 1), (0, 8, 1), rate=1.3)
    cam = Cam(lens=24)
    cam.key(t0, (0.6, -4, 2.8), (0, 10, 2), lens=24)
    cam.key(t1, (0.6, 3.5, 2.8), (0, 18, 2), lens=24)
    hud(t0, t1, hearts=8, food=6, armor=6, xp=0.8, level=10)
    sfx(t0 + 1, "hiss", 0.4); sfx(t0 + 6, "zombie", 0.3); sfx(t0 + 11, "hiss", 0.4)


@V.shot(22, W_(185), W_(197), "hastes de Blaze para fabricar Olhos do Ender: a rod turns into a glowing green eye")
def s22():
    t0, t1 = W_(185), W_(197)
    g = corridor_nf(t0, t1, L=14)
    rod = VX.item("rod", "rod", px=0.06)
    rod.location = (0, 6, 1.6); rod.rotation_euler = (0, 0, 0)
    rod.keyframe_insert("rotation_euler", frame=F(t0)); rod.rotation_euler = (0, 0, 6); rod.keyframe_insert("rotation_euler", frame=F(t0 + 6))
    rod.hide_render = False; rod.keyframe_insert("hide_render", frame=F(t0 + 6) - 1)
    rod.hide_render = True; rod.keyframe_insert("hide_render", frame=F(t0 + 6))
    eye = VX.item("eye", "eye", px=0.08)
    eye.location = (0.6, 6, 1.6)
    MC.appear(eye, t0 + 6)
    eye.keyframe_insert("rotation_euler", frame=F(t0 + 6)); eye.rotation_euler = (0, 0, 6); eye.keyframe_insert("rotation_euler", frame=F(t1))
    VX.puffs("ef", (0.4, 6, 2.0), t0 + 6, n=16, radius=1.0, life=1.0, size=0.12, color=(0.4, 1, 0.7))
    light("eyeL", "POINT", (0.4, 5, 2.2), energy=60, color=(0.3, 1, 0.6), size=0.4)
    cam = Cam(lens=34)
    cam.key(t0, (0.4, 2.6, 2.2), (0.4, 6, 2.0), lens=34)
    cam.key(t1, (0.4, 3.4, 2.1), (0.4, 6, 2.0), lens=40)
    sfx(t0 + 6, "sparkle", 1.0); sfx(t0 + 6.05, "teleport", 0.4)


@V.shot(23, W_(197), W_(212), "Comecei a enfrentar as criaturas: sword fight with a blaze and a wither skeleton, rods drop")
def s23():
    t0, t1 = W_(197), W_(212)
    g = corridor_nf(t0, t1, L=24)
    h = hero((0, 6, 1), yaw=180)
    w = VX.Mob("ws", "wither_skeleton", (0.3, 10, 1), yaw=0, scale=1.25)
    w.hold(VX.item("wsw", "sword", tier="stone"))
    w.walk(t0, t0 + 1.6, (0.3, 13, 1), (0.3, 7.6, 1), rate=1.4)
    b = VX.Mob("bz", "blaze", (-1, 14, 1.6), yaw=0)
    MC.hover(b, t0, t1, amp=0.3)
    light("bzl", "POINT", (-1, 13.5, 2.6), energy=150, color=(1, 0.6, 0.2), size=0.5)
    for k in range(4):
        ts = t0 + 2 + k * 0.8
        h.swing(ts, big=True); w.swing(ts + 0.4, big=True)
        w.hurt(ts + 0.1)
        if k == 1:
            h.hurt(ts + 0.5)
    w.vanish(t0 + 5.4)
    VX.puffs("wp", (0.3, 7.6, 1.4), t0 + 5.4, n=10, radius=1.0, life=0.7, color=(0.2, 0.2, 0.2))
    for k in range(3):
        tf = t0 + 6.5 + k * 1.6
        MC.fireball(f"bf{k}", (-1, 13.5, 2.4), (0.2 + 0.3 * k, 6.6, 1.8), tf, tf + 0.5)
        if k == 1:
            h.hurt(tf + 0.5)
    h.walk(t0 + 10, t0 + 11.4, (0, 6, 1), (-0.6, 12.4, 1), rate=3.0)
    h.swing(t0 + 11.5, big=True); h.swing(t0 + 12.0, big=True)
    b.hurt(t0 + 11.6); b.vanish(t0 + 12.2)
    VX.puffs("bp", (-1, 14, 2), t0 + 12.2, n=10, radius=1.0, life=0.7, color=(1, 0.7, 0.3))
    rods = []
    for i in range(3):
        r = VX.item(f"drop{i}", "rod", px=0.03)
        r.location = (-1 + i * 0.3, 13.6, 1.3)
        MC.appear(r, t0 + 12.3)
        r.keyframe_insert("rotation_euler", frame=F(t0 + 12.3)); r.rotation_euler = (0, 0, 5); r.keyframe_insert("rotation_euler", frame=F(t1))
    cam = Cam(lens=24)
    cam.key(t0, (1.6, 1.5, 3.0), (0, 9, 1.8), lens=24)
    cam.key(t0 + 6, (1.6, 2.5, 3.0), (0, 10, 2.0), lens=24)
    cam.key(t1, (1.4, 8.5, 2.8), (-0.8, 13.6, 1.4), lens=28, ease="EASE_IN_OUT")
    MC.shake(cam, t0 + 2, t0 + 9, amp=0.01, decay=False)
    hud(t0, t1, hearts=8, hearts1=4, food=5, armor=6, armor1=3, xp=0.8, xp1=0.3, level=10, level1=11)
    for k in range(4):
        sfx(t0 + 2 + k * 0.8, "whoosh", 0.5)
    sfx(t0 + 5.4, "poof", 0.5); sfx(t0 + 12.2, "poof", 0.6); sfx(t0 + 12.4, "coin", 0.6)


@V.shot(24, W_(212), W_(222), "armadura danificada e comida acabando: he kneels, cracked armour, HUD almost empty")
def s24():
    t0, t1 = W_(212), W_(222)
    g = corridor_nf(t0, t1, L=14)
    h = hero((0, 6, 1), yaw=200, cracked=True)
    h.pose(t0, legR=(-80, 0, 0), head=(20, 0, 0))
    h.at(t0, loc=(0, 6, 0.6))
    cam = Cam(lens=30)
    cam.key(t0, (1.5, 2.5, 2.2), (0, 6, 1.4), lens=30)
    cam.key(t1, (1.0, 3.6, 1.8), (0, 6, 1.5), lens=36)
    hud(t0, t1, hearts=4, food=2, food1=1, armor=3, xp=0.3, level=11)


@V.shot(25, W_(222), W_(229), "decidi voltar para o mundo normal: he runs into the nether portal, flash")
def s25():
    t0, t1 = W_(222), W_(229)
    def ed(g, H):
        for x in range(-3, 6):
            for y in range(-8, 4):
                for z in range(H.get((x, y), 4) + 1, 16):
                    g[x, y, z] = None
                for z in range(-2, 5):
                    g[x, y, z] = "netherrack"
                H[(x, y)] = 4
        ex2["pc"] = MC.nether_portal(g, 0, 2, 5)
    ex2 = {}
    g, H, ex = nether(edit=ed)
    pc = ex2["pc"]
    light("npl", "POINT", (pc[0], pc[1] - 1.2, pc[2]), energy=300, color=(0.6, 0.25, 1.0), size=2)
    h = hero((pc[0], pc[1] - 7, 5), yaw=0, cracked=True)
    h.walk(t0, t1 - 0.4, (pc[0], pc[1] - 7, 5), (pc[0], pc[1] + 0.2, 5), rate=3.2)
    cam = Cam(lens=24)
    cam.key(t0, (pc[0] + 1, pc[1] - 11, 6.8), (pc[0], pc[1] - 4, 6.2), lens=24)
    cam.key(t1, (pc[0] + 0.3, pc[1] - 4, 6.6), (pc[0], pc[1], 6.6), lens=22, ease="EASE_IN")
    MC.white_flash(cam, t1 - 0.3, peak=30, dur=0.3)
    hud(t0, t1, hearts=4, food=1, armor=3, xp=0.3, level=11)
    sfx(t1 - 0.4, "teleport", 0.9)


@V.shot(26, W_(229), W_(235), "Eu tinha conseguido o que precisava: back in the courtyard at dusk, he lifts the blaze rods")
def s26():
    t0, t1 = W_(229), W_(235)
    g, pc = base(mode="dusk", sun=(10, -60))
    h = hero((pc[0], pc[1] - 1.5, 1), yaw=0, tool=None, cracked=True)
    rod = VX.item("hrod", "rod", px=0.04)
    h.hold(rod)
    h.walk(t0, t0 + 1.4, (pc[0], pc[1] - 0.2, 1), (pc[0], pc[1] - 2.6, 1), rate=1.6, face=False)
    h.pose(t0 + 1.8, armR=(-165, 0, 10), head=(-15, 0, 0))
    cam = Cam(lens=26)
    cam.key(t0, (pc[0] + 2, pc[1] - 8, 2.0), (pc[0], pc[1] - 2, 2.2), lens=26)
    cam.key(t1, (pc[0] + 1, pc[1] - 6.5, 1.6), (pc[0], pc[1] - 2.5, 2.6), lens=28)
    VX.puffs("rspark", (pc[0], pc[1] - 2.6, 3.3), t0 + 1.9, n=10, radius=0.8, life=0.8, size=0.12, color=(1, 0.8, 0.3))
    hud(t0, t1, hearts=6, food=4, armor=3, xp=0.3, level=11)
    sfx(t0 + 1.9, "sparkle", 0.8)


@V.shot(27, W_(235), W_(246), "mais perto de encontrar a dimensao do End: glimpse of the End island under a starry void")
def s27():
    t0, t1 = W_(235), W_(246)
    g = VX.Grid()
    H, tops = MC.end_island(g)
    VX.build(g, "end")
    VX.sky("end", 60, 0, haze=(60, 220))
    MC.end_lights()
    for i, p in enumerate(tops):
        MC.crystal(f"cr{i}", p, t0, t1)
    cam = Cam(lens=24)
    cam.key(t0, (-50, -60, 40), (0, 0, 10), lens=24)
    cam.key(t1, (-38, -46, 30), (0, 0, 12), lens=26, ease="EASE_IN_OUT")
    MC.fade(t0, t0 + 0.6, -6, 0)
    MC.fade(t1 - 0.6, t1, 0, -6)
    sfx(t0, "wind", 0.6); sfx(t0 + 1, "rise", 0.4)


# ----------------------------------------------------------------------------------------------- DIA 15
@V.shot(28, W_(246), W_(248), "DIA 15 title over the fortress in daylight")
def s28():
    t0, t1 = W_(246), W_(248)
    g, pc = base(mode="day", sun=(30, -50))
    cam = Cam(lens=22)
    cam.key(t0, (-30, -36, 20), (0, -2, 2), lens=22)
    cam.key(t1, (-27, -33, 18), (0, -2, 2), lens=22)
    title(t0, t1, "DIA 15")


@V.shot(29, W_(248), W_(258), "percebi o quanto havia evoluido: he walks in through the big gate")
def s29():
    t0, t1 = W_(248), W_(258)
    g, pc = base(mode="day", sun=(30, -50), edit=lambda g: [g.__setitem__((x, MC.GATE_Y, z), None) for x in range(-1, 2) for z in range(1, 5)])
    h = hero((0.5, MC.GATE_Y - 8, 1), yaw=0)
    h.walk(t0, t1 - 1, (0.5, MC.GATE_Y - 8, 1), (0.5, MC.GATE_Y + 4, 1), rate=1.8)
    cam = Cam(lens=24)
    cam.key(t0, (0.5, MC.GATE_Y - 14, 2.4), (0.5, MC.GATE_Y, 3), lens=24)
    cam.key(t1, (3.5, MC.GATE_Y + 9, 3.0), (0.5, MC.GATE_Y + 2, 2), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H15)


@V.shot(30, W_(258), W_(275), "comecei sem nada, agora diamantes, fortaleza e recursos do Nether: trophy room orbit")
def s30():
    t0, t1 = W_(258), W_(275)
    g = VX.Grid()
    g.fill(-7, -7, 0, 7, 7, 0, "planks")
    for x in range(-7, 8):
        for z in range(1, 6):
            g[x, 7, z] = "bookshelf" if z < 4 else "planks"; g[x, -7, z] = "planks" if z > 3 or x % 4 else "glass"
    for y in range(-7, 8):
        for z in range(1, 6):
            g[7, y, z] = "planks"; g[-7, y, z] = "planks"
    piles = [("diamond_block", -4, -2), ("gold_block", -4, 2), ("iron_block", 4, -2), ("nether_bricks", 4, 2),
             ("glowstone", 0, 4), ("obsidian", 0, -4)]
    cells = []
    for k, x, y in piles:
        for dx in range(2):
            for dy in range(2):
                for z in range(1, 3 if k != "glowstone" else 2):
                    g[x + dx, y + dy, z] = k
                    cells.append((x + dx, y + dy, z))
    MC.place_blocks("tr", g, cells, t0 + 0.5, t0 + 7)
    VX.build(g, "room")
    VX.sky("night", 30, 0, haze=(30, 120))
    VX.torch("rt0", (-6.5, 0, 2.4), energy=120); VX.torch("rt1", (6.5, 0, 2.4), energy=120)
    light("rfill", "AREA", (0, 0, 7), energy=900, color=(1, 0.85, 0.7), size=10)
    h = hero((0.5, 0.5, 1), yaw=0)
    h.pose(t0 + 8, armR=(-150, 0, 10), head=(-10, 0, 0))
    cam = Cam(lens=22)
    cam.orbit(t0, t1, (0.5, 0.5, 1.8), 6.0, -40, 80, pitch=20, lens=22, steps=6, pitch1=12)
    hud(t0, t1, **H15)


@V.shot(31, W_(275), W_(281), "ainda faltava meu maior objetivo: night, he looks up at the stars from the tower")
def s31():
    t0, t1 = W_(275), W_(281)
    g, pc = base(mode="night", sun=(30, 60))
    tz = 11
    h = hero((-12, -12, tz), yaw=180)
    h.pose(t0, head=(-30, 0, 0)); h.pose(t1, head=(-40, 0, 10))
    cam = Cam(lens=26)
    cam.key(t0, (-14.5, -8.5, tz + 1.4), (-12, -12, tz + 1.8), lens=26)
    cam.key(t1, (-15.5, -9.5, tz + 0.8), (-10, -16, tz + 6), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H15)


@V.shot(32, W_(281), W_(287), "Eu queria encontrar o Ender Dragon: the dragon roars over the End pillars")
def s32():
    t0, t1 = W_(281), W_(287)
    g = VX.Grid()
    H, tops = MC.end_island(g)
    VX.build(g, "end")
    VX.sky("end", 60, 0, haze=(60, 220))
    MC.end_lights()
    for i, p in enumerate(tops):
        MC.crystal(f"cr{i}", p, t0, t1)
    d = MC.Dragon("dragon", (20, 0, 26), yaw=90, scale=1.4)
    d.path([(t0, (26, 4, 28), 100), (t1, (-6, -2, 24), 100)])
    d.flap(t0, t1); d.roar(t0 + 2.0)
    cam = Cam(lens=24)
    cam.key(t0, (6, -28, 20), (20, 2, 26), lens=24)
    cam.key(t1, (0, -24, 18), (-4, -2, 24), lens=26, ease="EASE_IN_OUT")
    sfx(t0 + 2.0, "aww", 0.8); sfx(t0 + 2.05, "boom", 0.4)


@V.shot(33, W_(287), W_(304), "Ender Pearls e Olhos do Ender... fortaleza subterranea: he throws an eye, it flies off sparkling")
def s33():
    t0, t1 = W_(287), W_(304)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 60), mode="dusk", sun=(10, -60))
    h = hero((0.5, 0.5, 1), yaw=0, tool=None)
    e = VX.item("eye", "eye", px=0.06)
    tt = t0 + 3.0
    h.pose(tt - 0.5, armR=(-40, 0, 0)); h.pose(tt, armR=(-170, 0, 0)); h.pose(tt + 0.6, armR=(-30, 0, 0))
    pts = [(0.7, 0.2, 2.8), (1.5, 6, 6), (3, 14, 8), (4, 24, 8.5)]
    MC.appear(e, tt)
    for i, p in enumerate(pts):
        e.location = p; e.keyframe_insert("location", frame=F(tt + i * 1.6))
    e.keyframe_insert("rotation_euler", frame=F(tt)); e.rotation_euler = (0, 0, 12); e.keyframe_insert("rotation_euler", frame=F(t1))
    for i in range(5):
        VX.puffs(f"et{i}", (1 + i * 0.6, 3 + i * 4, 4 + i), tt + 0.6 + i * 0.9, n=6, radius=0.6, life=0.8, size=0.08, color=(0.6, 0.4, 1.0))
    light("eyeL", "POINT", (2, 10, 6), energy=40, color=(0.4, 1, 0.6), size=0.5)
    h.walk(tt + 2, t1, (0.5, 0.5, 1), (2.5, 12, 1), rate=1.8)
    cam = Cam(lens=26)
    cam.key(t0, (-2.5, -4.5, 2.4), (0.5, 0.5, 2.2), lens=28)
    cam.key(tt + 0.6, (-2.0, -4.0, 2.4), (1.5, 6, 5), lens=26)
    cam.key(t1, (-1, -3, 3.5), (4, 22, 7), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H15)
    sfx(tt, "whoosh", 0.6); sfx(tt + 0.1, "sparkle", 0.6)


@V.shot(34, W_(304), W_(317), "organizando meus equipamentos: chests, armour stand, everything lined up, pull back")
def s34():
    t0, t1 = W_(304), W_(317)
    g = VX.Grid()
    g.fill(-6, -5, 0, 6, 5, 0, "planks")
    for x in range(-6, 7):
        for z in range(1, 5):
            g[x, 5, z] = "planks"
    for i, x in enumerate(range(-5, 6, 2)):
        g[x, 4, 1] = "chest"; g.front[(x, 4, 1)] = "chest_front"
        g[x, 4, 2] = "chest"; g.front[(x, 4, 2)] = "chest_front"
    g[-1, 4, 3] = "crafting"; g[1, 4, 3] = "furnace"; g.front[(1, 4, 3)] = "furnace_front"
    VX.build(g, "room")
    VX.sky("night", 30, 0, haze=(30, 120))
    light("rfill", "AREA", (0, -2, 7), energy=700, color=(1, 0.85, 0.7), size=10)
    VX.torch("rt0", (-5.5, 3.5, 3.4), energy=100); VX.torch("rt1", (5.5, 3.5, 3.4), energy=100)
    h = hero((0.5, 2.6, 1), yaw=180, tool=None)
    for k in range(6):
        h.swing(t0 + 0.6 + k * 1.6)
    for i, (w, tr) in enumerate((("sword", "diamond"), ("pick", "diamond"), ("axe", "iron"), ("eye", None), ("pearl", None), ("rod", None))):
        it = VX.item(f"it{i}", w, tier=tr or "iron", px=0.04)
        it.location = (-3 + i * 1.2, 3.6, 4.2)
        MC.pop_in(it, t0 + 0.9 + i * 1.6)
        sfx(t0 + 0.9 + i * 1.6, "pop", 0.5)
    cam = Cam(lens=26)
    cam.key(t0, (0.5, -2.0, 2.6), (0.5, 4, 2.6), lens=28)
    cam.key(t1, (0.5, -5.5, 3.4), (0.5, 4, 2.4), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H15)


@V.shot(35, W_(317), W_(327), "a parte mais importante da minha jornada: sunset, he stands on the wall, flag-like wide")
def s35():
    t0, t1 = W_(317), W_(327)
    g, pc = base(mode="dusk", sun=(5, -100))
    h = hero((-5, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=180)
    h.pose(t0, head=(-5, 0, 0)); h.pose(t1, head=(-10, 0, 15))
    cam = Cam(lens=24)
    cam.key(t0, (-5, MC.GATE_Y - 8, MC.WALK_Z + 1), (-5, MC.GATE_Y + 1.5, MC.WALK_Z + 1.6), lens=26)
    cam.key(t1, (-16, MC.GATE_Y - 18, MC.WALK_Z + 7), (-5, MC.GATE_Y + 1.5, MC.WALK_Z + 1.4), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H15)


# ----------------------------------------------------------------------------------------------- DIA 16
@V.shot(36, W_(327), W_(329), "DIA 16 title: night plains")
def s36():
    t0, t1 = W_(327), W_(329)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="night", sun=(35, 60))
    cam = Cam(lens=24)
    cam.key(t0, (-20, -30, 14), (5, 5, 2), lens=24)
    cam.key(t1, (-17, -27, 12), (5, 5, 2), lens=24)
    title(t0, t1, "DIA 16")


@V.shot(37, W_(329), W_(334), "procurando Endermans: he walks the night meadow, sword drawn")
def s37():
    t0, t1 = W_(329), W_(334)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="night", sun=(35, 60))
    h = hero((-6, -6, 1), yaw=-40)
    h.walk(t0, t1, (-6, -6, 1), (0, 0, 1), rate=1.6)
    light("moon", "AREA", (0, -4, 12), energy=1500, color=(0.5, 0.6, 1.0), size=14)
    cam = Cam(lens=26)
    cam.key(t0, (-9, -11, 2.6), (-5, -5, 1.6), lens=26)
    cam.key(t1, (-3, -7, 2.6), (0, 0, 1.6), lens=26)
    hud(t0, t1, **H15)


@V.shot(38, W_(334), W_(350), "conseguiam se teleportar: an enderman blinks from place to place in purple puffs")
def s38():
    t0, t1 = W_(334), W_(350)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="night", sun=(35, 60))
    light("moon", "AREA", (0, 0, 12), energy=1500, color=(0.5, 0.6, 1.0), size=16)
    spots = [(6, 6), (-4, 9), (2, -2), (-7, 1), (1, 3)]
    n = len(spots)
    for i, (x, y) in enumerate(spots):
        e = VX.Mob(f"en{i}", "enderman", (x, y, MC.ground_z(H, x, y)), yaw=180 + i * 30)
        ta = t0 + (t1 - t0) * i / n
        tb = t0 + (t1 - t0) * (i + 1) / n
        if i > 0:
            MC.appear(e, ta)
        if i < n - 1:
            e.vanish(tb)
        VX.puffs(f"ep{i}", (x, y, MC.ground_z(H, x, y) + 1.5), ta, n=14, radius=1.0, life=0.8, size=0.12, color=(0.75, 0.3, 1.0))
        light(f"eeye{i}", "POINT", (x, y - 0.6, MC.ground_z(H, x, y) + 2.6), energy=6, color=(0.8, 0.3, 1.0), size=0.1)
        sfx(ta, "teleport", 0.7)
    h = hero((0, -6, 1), yaw=0)
    for i, (x, y) in enumerate(spots):
        h.at(t0 + (t1 - t0) * i / n + 0.3, yaw=math.degrees(math.atan2(-(x - 0), (y + 6))) * 1.0)
    cam = Cam(lens=24)
    cam.key(t0, (2, -12, 4), (0, 3, 2), lens=24)
    cam.key(t1, (-3, -11, 4), (0, 3, 2), lens=24)
    hud(t0, t1, **H15)


@V.shot(39, W_(350), W_(360), "encontrei um grupo durante a noite: three endermen stand in the field, purple eyes")
def s39():
    t0, t1 = W_(350), W_(360)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="night", sun=(35, 60))
    light("moon", "AREA", (4, 8, 12), energy=1500, color=(0.5, 0.6, 1.0), size=16)
    for i, (x, y) in enumerate(((3, 10), (6, 12), (0, 13))):
        e = VX.Mob(f"en{i}", "enderman", (x, y, MC.ground_z(H, x, y)), yaw=170 + i * 15)
        MC.idle(e, t0, t1, seed=i)
        light(f"ee{i}", "POINT", (x, y - 0.6, MC.ground_z(H, x, y) + 2.6), energy=6, color=(0.8, 0.3, 1.0), size=0.1)
    h = hero((2, 2, 1), yaw=0)
    cam = Cam(lens=28)
    cam.key(t0, (1, -2.5, 2.2), (3, 11, 2.4), lens=28)
    cam.key(t1, (1.6, -0.5, 2.2), (3, 11, 2.6), lens=34, ease="EASE_IN_OUT")
    hud(t0, t1, **H15)
    sfx(t0 + 1, "teleport", 0.3)


@V.shot(40, W_(360), W_(371), "uma pequena estrutura para me proteger: he builds a low cobble roof, endermen can't fit")
def s40():
    t0, t1 = W_(360), W_(371)
    def ed(g, H):
        cells = []
        for x in range(-1, 3):
            for y in range(-1, 3):
                edge = x in (-1, 2) or y in (-1, 2)
                if edge and not (y == 2 and x in (0, 1)):
                    g[x, y, 1] = "cobble"; cells.append((x, y, 1))
                g[x, y, 2] = "cobble"; cells.append((x, y, 2))
        st["cells"] = cells
        MC.place_blocks("sh", g, cells, t0 + 0.4, t1 - 2.5)
    st = {}
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="night", sun=(35, 60), edit=ed, clear=lambda x, y: abs(x) < 5 and abs(y) < 5)
    light("moon", "AREA", (0, -4, 12), energy=1500, color=(0.5, 0.6, 1.0), size=14)
    h = hero((0.5, 0.5, 1), yaw=0)
    for k in range(int((t1 - t0 - 3) / 0.6)):
        h.swing(t0 + 0.4 + k * 0.6)
    e = VX.Mob("en", "enderman", (0.8, 6, 1), yaw=180)
    e.walk(t0 + 4, t1 - 1, (0.8, 9, 1), (0.8, 4.2, 1), rate=1.0)
    light("ee", "POINT", (0.8, 3.6, 3.6), energy=6, color=(0.8, 0.3, 1.0), size=0.1)
    cam = Cam(lens=24)
    cam.key(t0, (6, -5, 4.5), (0.5, 1, 1.2), lens=24)
    cam.key(t1, (5, -6, 3.0), (0.5, 3, 1.6), lens=26, ease="EASE_IN_OUT")
    hud(t0, t1, **H15)


@V.shot(41, W_(371), W_(375), "A batalha foi complicada: the enderman lunges, he takes a hit, red flash")
def s41():
    t0, t1 = W_(371), W_(375)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="night", sun=(35, 60))
    light("moon", "AREA", (0, 0, 12), energy=1500, color=(0.5, 0.6, 1.0), size=14)
    h = hero((0.5, 0.5, 1), yaw=0)
    e = VX.Mob("en", "enderman", (0.5, 3.5, 1), yaw=180)
    e.walk(t0, t0 + 0.8, (0.5, 4.5, 1), (0.5, 2.0, 1), rate=2.4)
    e.swing(t0 + 0.9, big=True); e.swing(t0 + 2.3, big=True)
    h.hurt(t0 + 1.0); h.hurt(t0 + 2.4)
    h.swing(t0 + 1.6, big=True); e.hurt(t0 + 1.7)
    light("ee", "POINT", (0.5, 1.4, 3.6), energy=6, color=(0.8, 0.3, 1.0), size=0.1)
    cam = Cam(lens=26)
    cam.key(t0, (3, -3, 2.4), (0.5, 2, 2.2), lens=26)
    cam.key(t1, (2.4, -2.4, 2.2), (0.5, 2, 2.4), lens=28)
    MC.shake(cam, t0 + 1.0, t0 + 1.4, amp=0.04); MC.shake(cam, t0 + 2.4, t0 + 2.8, amp=0.04, seed=4)
    hud(t0, t1, hearts=10, hearts1=5, food=9, armor=8, armor1=5, xp=0.6, level=14, hurt_at=t0 + 1.0)
    sfx(t0 + 1.0, "bonk", 0.7); sfx(t0 + 1.6, "whoosh", 0.6); sfx(t0 + 2.4, "bonk", 0.7)


@V.shot(42, W_(375), W_(393), "achei que perderia a armadura, mas consegui derrotar e coletar Ender Pearls")
def s42():
    t0, t1 = W_(375), W_(393)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="night", sun=(35, 60))
    light("moon", "AREA", (0, 0, 12), energy=1500, color=(0.5, 0.6, 1.0), size=14)
    h = hero((0.5, 0.5, 1), yaw=0, cracked=True)
    ens = []
    for i, (x, y) in enumerate(((0.5, 2.6), (2.6, 1.6), (-1.6, 2.0))):
        e = VX.Mob(f"en{i}", "enderman", (x, y, 1), yaw=180 + (x - 0.5) * 20)
        if i:
            MC.appear(e, t0 + i * 4.5 - 0.3)
            VX.puffs(f"ap{i}", (x, y, 2.4), t0 + i * 4.5 - 0.3, n=12, radius=0.9, life=0.7, size=0.12, color=(0.75, 0.3, 1.0))
        ens.append(e)
    for i, e in enumerate(ens):
        ts = t0 + 0.6 + i * 4.5
        p = e.root.location
        h.at(ts - 0.4, yaw=-math.degrees(math.atan2(p.x - 0.5, p.y - 0.5)))
        for k in range(3):
            h.swing(ts + k * 0.7, big=True); e.hurt(ts + k * 0.7 + 0.1)
            sfx(ts + k * 0.7, "whoosh", 0.5)
        e.swing(ts + 0.35, big=True)
        if i < 2:
            h.hurt(ts + 0.45)
        e.vanish(ts + 2.3)
        VX.puffs(f"dp{i}", (p.x, p.y, 2.2), ts + 2.3, n=14, radius=1.0, life=0.8, size=0.12, color=(0.75, 0.3, 1.0))
        pr = VX.item(f"pearl{i}", "pearl", px=0.04)
        pr.location = (p.x, p.y, 1.3)
        MC.appear(pr, ts + 2.3)
        pr.keyframe_insert("rotation_euler", frame=F(ts + 2.3)); pr.rotation_euler = (0, 0, 8); pr.keyframe_insert("rotation_euler", frame=F(t1))
        sfx(ts + 2.3, "poof", 0.6); sfx(ts + 2.4, "coin", 0.5)
    cam = Cam(lens=24)
    cam.orbit(t0, t1, (0.5, 1.2, 1.8), 6.5, -20, 60, pitch=10, lens=24, steps=6, pitch1=16)
    MC.shake(cam, t0, t1, amp=0.006, decay=False)
    hud(t0, t1, hearts=5, hearts1=3, food=8, armor=5, armor1=2, xp=0.6, xp1=1.0, level=14)


@V.shot(43, W_(393), V.end, "Agora so precisava de mais algumas: pearls in his hand at dawn, push, fade")
def s43():
    t0, t1 = W_(393), V.end
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="dawn", sun=(6, -70))
    h = hero((0.5, 0.5, 1), yaw=20, tool=None, cracked=True)
    pr = VX.item("hpearl", "pearl", px=0.035)
    h.hold(pr)
    h.pose(t0, armR=(-80, 0, 0), head=(20, 0, 0))
    cam = Cam(lens=30)
    cam.push(t0, t1, (0.5, 0.5, 1.8), 4.6, 2.4, yaw=20, pitch=6, lens=30, lens1=38)
    MC.fade(t1 - 1.0, t1)
    hud(t0, t1 - 1, hearts=4, food=7, armor=2, xp=0.1, level=15)
