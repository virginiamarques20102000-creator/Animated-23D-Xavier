"""mc30_p6 - parte 6 do video longo "30 dias no Minecraft": dias 21-26 (o castelo, o creeper na muralha, defesas e
armadilhas, a sombra na floresta e a fuga do Warden).  W_(i) = start of word i of audio/words.json."""
import math, random
from shotkit import *
from rbx import core, voxel as VX, mcsets as MC
from mathutils import Vector

V = Video(__file__)
W_ = V.w
EYE = 1.62
G = MC.GATE_Y

H21 = dict(hearts=10, food=9, armor=8, xp=0.2, level=30)
H25 = dict(hearts=10, food=8, armor=8, xp=0.5, level=31)


def title(t0, t1, txt):
    hud(t0 + 0.1, t1, title=txt)
    sfx(t0 + 0.05, "rise", 0.8); sfx(t0 + 0.17, "thud", 0.6)


def hero(loc, yaw=0, tool="sword", tier="diamond", armour="iron", **kw):
    return MC.hero_at(loc, yaw=yaw, tool=tool, sword=tool is not None, tier=tier, armour=armour, **kw)


def castle_cells(g):
    """The castle upgrade on top of the fortress: tall corner towers, gate towers, iron gate, keep windows."""
    cells = {}
    rnd = random.Random(4)
    def put(p, k):
        cells[p] = k
    for tx, ty in ((-12, -12), (12, -12), (-12, 12), (12, 12)):
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                ring = max(abs(dx), abs(dy)) == 3
                for z in range(10, 17):
                    if ring:
                        put((tx + dx, ty + dy, z), "bricks" if rnd.random() > 0.15 else "mossy")
                if ring and (dx + dy) % 2 == 0:
                    put((tx + dx, ty + dy, 17), "bricks")
                if not ring:
                    put((tx + dx, ty + dy, 16), "dark_planks")
        put((tx, ty, 17), "glowstone")
    for gx in (-4, 4):                               # gate towers
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                for z in range(1, 11):
                    put((gx + dx, G - 1 + dy, z), "bricks")
            put((gx + dx, G - 2, 11), "bricks")
    for z in range(1, 5):
        for x in range(-1, 2):
            put((x, G, z), "iron_block")
    for x in range(-2, 3):
        put((x, G, 5), "gold_block")
    return cells


def castle(mode="day", sun=(30, -50), stage=2, damaged=False, edit=None, torches=True, hole=None, moat=False):
    """stage 0: plain fortress, 2: castle. hole=(x0, x1) knocks a hole in the gate wall."""
    def ed(g):
        if stage >= 2:
            for p, k in castle_cells(g).items():
                g[p] = k
        if hole:
            for x in range(hole[0], hole[1] + 1):
                for z in range(1, 7):
                    g[x, G, z] = None
                    g[x, G + 1, z] = None if z > 1 else g[x, G + 1, z]
        if moat:
            for x in range(-17, 18):
                for y in range(-17, 18):
                    if max(abs(x), abs(y)) in (16, 17) and not (abs(x) <= 1 and y < 0):
                        g[x, y, 0] = "lava"
        if edit:
            edit(g)
    g, info = MC.fortress_world(mode=mode, damaged=damaged, sun=sun, edit=ed, torches=torches)
    return g


def woods(mode="night", sun=(35, 60), edit=None, sculk=True, haze=(8, 45)):
    def ed(g, H):
        if sculk:
            rnd = random.Random(9)
            for (x, y), h in H.items():
                if x > 80 and g[x, y, h] in ("grass", "dirt") and rnd.random() < 0.5:
                    g[x, y, h] = "sculk"
        if edit:
            edit(g, H)
    g, H, ex = MC.overworld(bounds=(44, -30, 112, 25), mode=mode, sun=sun, dark_forest=True, tufts=False, haze=haze,
                            edit=ed, clear=lambda x, y: x < 104 and abs(y + 3) < 4.5)
    light("wfill", "AREA", (88, -3, 30), energy=40000, color=(0.4, 0.55, 1.0), size=40)
    night = mode == "night"
    for i, x in enumerate(range(64, 106, 6)):          # moonlight leaking under the canopy
        light(f"wl{i}", "POINT", (x, -3 + (i % 2) * 2 - 1, MC.ground_z(H, x, -3) + 3.2), energy=260 if night else 120,
              color=(0.45, 0.6, 1.0), size=2.5)
    return g, H, ex


def gz(H, x, y):
    return MC.ground_z(H, x, y)


def sonic(name, a, b, t):
    """Warden sonic boom: a line of expanding cyan rings from a to b."""
    a, b = Vector(a), Vector(b)
    for i in range(6):
        p = a.lerp(b, i / 5)
        VX.puffs(f"{name}{i}", tuple(p), t + i * 0.06, n=8, radius=0.6 + 0.2 * i, life=0.5, size=0.18, color=(0.5, 0.95, 1.0))
    sfx(t, "boom", 0.8); sfx(t + 0.05, "glitch", 0.6)


# ----------------------------------------------------------------------------------------------- DIA 21
@V.shot(1, 0.0, W_(4), "DIA 21 title over the old fortress")
def s01():
    t0, t1 = 0.0, W_(4)
    castle(mode="dawn", sun=(8, -70), stage=0)
    cam = Cam(lens=22)
    cam.key(t0, (30, -40, 22), (0, -2, 2), lens=22)
    cam.key(t1, (27, -37, 20), (0, -2, 2), lens=22)
    title(t0, t1, "DIA 21")


@V.shot(2, W_(4), W_(17), "voltei para casa, a fortaleza precisava de melhorias: he walks up to the plain walls")
def s02():
    t0, t1 = W_(4), W_(17)
    castle(stage=0, sun=(25, -60))
    h = hero((0.5, G - 14, 1), yaw=0)
    h.walk(t0, t0 + 5, (0.5, G - 16, 1), (0.5, G - 6, 1), rate=1.8)
    h.pose(t0 + 5.5, head=(-15, 0, 30)); h.pose(t0 + 8, head=(-15, 0, -30)); h.pose(t1, head=(-10, 0, 0))
    cam = Cam(lens=24)
    cam.key(t0, (4, G - 20, 3), (0.5, G - 10, 2.5), lens=24)
    cam.key(t1, (3, G - 1 - 14, 2.2), (0.5, G, 4), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H21)


@V.shot(3, W_(17), W_(34), "a base ainda nao era tao impressionante: he shrugs in front of the plain keep, pull back")
def s03():
    t0, t1 = W_(17), W_(34)
    castle(stage=0, sun=(30, -60))
    h = hero((0.5, -6, 1), yaw=0)
    h.pose(t0 + 1, armR=(-40, 0, 40), armL=(-40, 0, -40), head=(10, 0, 0)); h.pose(t0 + 2.5, armR=(-10, 0, 0), armL=(-10, 0, 0))
    cam = Cam(lens=28)
    cam.key(t0, (0.5, -10.5, 2.0), (0.5, -6, 1.8), lens=28)
    cam.key(t1, (-5, -10, 5.5), (0.5, -5, 2), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H21)


@V.shot(4, W_(34), W_(39), "um projeto gigantesco: top-down, the new tower outlines mark themselves out")
def s04():
    t0, t1 = W_(34), W_(39)
    st = {}
    def ed(g):
        out = [p for p in castle_cells(g) if p[2] == 10 or (p[2] == 1 and abs(p[0]) == 4)]
        for p in out:
            g[p] = "gold_block"
        st["c"] = MC.place_blocks("ol", g, out, t0 + 0.3, t1 - 1)
    castle(stage=0, edit=ed)
    cam = Cam(lens=24)
    cam.key(t0, (0.5, -26, 40), (0.5, 0, 0), lens=24)
    cam.key(t1, (0.5, -22, 37), (0.5, 0, 0), lens=24)
    hud(t0, t1, **H21)


@V.shot(5, W_(39), W_(59), "proteger todos os recursos, o centro do territorio: dreamy flyover of the finished castle")
def s05():
    t0, t1 = W_(39), W_(59)
    castle(mode="dusk", sun=(10, -70), stage=2)
    cam = Cam(lens=22)
    cam.orbit(t0, t1, (0, 0, 6), 40, -40, 80, pitch=26, lens=22, steps=8, pitch1=16)
    MC.fade(t0, t0 + 0.8, -4, 0)
    sfx(t0, "rise", 0.5)


@V.shot(6, W_(59), W_(66), "precisaria de muitos materiais: he opens an almost empty chest")
def s06():
    t0, t1 = W_(59), W_(66)
    g = VX.Grid()
    g.fill(-4, -4, 0, 4, 4, 0, "planks")
    g[0, 1, 1] = "chest"; g.front[(0, 1, 1)] = "chest_front"
    VX.build(g, "room")
    VX.sky("night", 30, 0, haze=(30, 120))
    VX.torch("rt", (-1.5, 1.5, 1.4), energy=80)
    light("rf", "AREA", (0, -2, 5), energy=400, color=(1, 0.85, 0.7), size=6)
    h = hero((0.5, -0.8, 1), yaw=180)
    h.pose(t0 + 0.6, armR=(-70, 0, 0), head=(25, 0, 0)); h.pose(t0 + 2.4, head=(15, 0, 20))
    VX.puffs("dust", (0.5, 1.5, 2.1), t0 + 0.8, n=6, radius=0.5, life=0.8, size=0.15, color=(0.6, 0.55, 0.5))
    cam = Cam(lens=30)
    cam.key(t0, (3.4, -0.6, 2.6), (0.4, 1.0, 1.5), lens=28)
    cam.key(t1, (2.8, -0.2, 2.3), (0.4, 1.2, 1.5), lens=32)
    hud(t0, t1, **H21)
    sfx(t0 + 0.6, "door", 0.6); sfx(t0 + 1.5, "crickets", 0.5)


@V.shot(7, W_(66), W_(72), "nova expedicao: madeira: POV with the axe, logs break fast")
def s07():
    t0, t1 = W_(66), W_(72)
    def ed(g, H):
        VX.tree(g, 4, 6, H[(4, 6)] + 1, random.Random(11))
    g, H, ex = MC.overworld(bounds=(-30, -30, 30, 30), mode="day", sun=(30, -50), tree_density=0.01, edit=ed, build=False)
    z = H[(4, 6)] + 1
    for k in range(3):
        MC.mine_block(f"log{k}", g, (4, 6, z + k), t0 + 0.1 + k * 1.6, t0 + 1.2 + k * 1.6)
    VX.build(g, "world")
    eye = Vector((4.5, 4.4, z + EYE))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (4.5, 6.5, z + 0.6), lens=24)
    cam.key(t1, tuple(eye), (4.5, 6.5, z + 2.6), lens=24)
    grip = MC.pov_arm(cam, what="axe", tier="diamond")
    MC.swing_pov(grip, [t0 + 0.2 + 0.2 * i for i in range(int((t1 - t0 - 0.4) / 0.2))], sound=False)
    hud(t0, t1, cross=True, **H21)


@V.shot(8, W_(72), W_(79), "pedra, vidro e outros blocos: POV mining a stone face, sand drops")
def s08():
    t0, t1 = W_(72), W_(79)
    def ed(g, H):
        for x in range(-2, 6):
            for y in range(4, 7):
                for zz in range(1, 4):
                    g[x, y, zz] = "stone" if (x + zz) % 3 else "sand"
    g, H, ex = MC.overworld(bounds=(-25, -25, 25, 25), mode="day", sun=(25, -40), tree_density=0.01, edit=ed, build=False)
    cells = [(1, 4, 1), (2, 4, 1), (1, 4, 2), (2, 4, 2), (3, 4, 1)]
    dt = (t1 - t0 - 0.3) / len(cells)
    for k, p in enumerate(cells):
        MC.mine_block(f"st{k}", g, p, t0 + 0.15 + k * dt, t0 + 0.15 + (k + 0.75) * dt)
    VX.build(g, "world")
    eye = Vector((2.0, 2.2, 1 + EYE))
    cam = Cam(lens=24)
    for k, p in enumerate(cells):
        cam.key(t0 + k * dt + 0.1, tuple(eye), (p[0] + 0.5, p[1] + 0.5, p[2] + 0.5), lens=24)
    grip = MC.pov_arm(cam, what="pick", tier="diamond")
    MC.swing_pov(grip, [t0 + 0.2 + 0.2 * i for i in range(int((t1 - t0 - 0.4) / 0.2))], sound=False)
    hud(t0, t1, cross=True, **H21)


# ----------------------------------------------------------------------------------------------- DIA 22
@V.shot(9, W_(79), W_(83), "DIA 22 title")
def s09():
    t0, t1 = W_(79), W_(83)
    castle(mode="dawn", sun=(8, -70), stage=0)
    cam = Cam(lens=22)
    cam.key(t0, (-30, -36, 18), (0, 0, 3), lens=22)
    cam.key(t1, (-27, -33, 16), (0, 0, 3), lens=22)
    title(t0, t1, "DIA 22")


@V.shot(10, W_(83), W_(89), "o dia inteiro construindo: on the wall he hammers, the sun sweeps past (time-lapse)")
def s10():
    t0, t1 = W_(83), W_(89)
    castle(stage=0, sun=(40, -60), torches=False)
    sun = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"]
    for s in sun[:1]:
        for k, (el, az) in enumerate(((40, -100), (10, -40), (40, 30))):
            s.rotation_euler = (math.radians(90 - el), 0, math.radians(az)); s.keyframe_insert("rotation_euler", frame=F(t0 + (t1 - t0) * k / 2))
    h = hero((-5, G + 1.5, MC.WALK_Z), yaw=0, tool="pick")
    for k in range(int((t1 - t0) / 0.4)):
        h.swing(t0 + 0.2 + k * 0.4)
    cam = Cam(lens=26)
    cam.key(t0, (-11, G + 6, MC.WALK_Z + 3), (-5, G + 1.5, MC.WALK_Z + 1), lens=26)
    cam.key(t1, (-1, G + 6, MC.WALK_Z + 3), (-5, G + 1.5, MC.WALK_Z + 1), lens=26)
    hud(t0, t1, **H21)
    for k in range(4):
        sfx(t0 + 0.3 + k * 1.4, "hammer", 0.4)


@V.shot(11, W_(89), W_(102), "muralhas maiores, torres enormes, entrada resistente: the castle rises layer by layer")
def s11():
    t0, t1 = W_(89), W_(102)
    def ed(g):
        cells = sorted(castle_cells(g).items(), key=lambda pk: (pk[0][2], pk[0][0], pk[0][1]))
        for p, k in cells:
            g[p] = k
        MC.place_blocks("cb", g, [p for p, k in cells if p[2] >= 9 or abs(p[0]) <= 5], t0 + 0.4, t1 - 1.5, sound=False)
    castle(stage=0, edit=ed, torches=False)
    cam = Cam(lens=22)
    cam.orbit(t0, t1, (0, -2, 6), 38, -60, -10, pitch=22, lens=22, steps=5)
    for k in range(10):
        sfx(t0 + 0.5 + k * 1.1, "place", 0.35)
    hud(t0, t1, **H21)


@V.shot(12, W_(102), W_(119), "uma area de armazenamento: rows of chests and block piles, slow dolly")
def s12():
    t0, t1 = W_(102), W_(119)
    g = VX.Grid()
    g.fill(-8, -6, 0, 8, 6, 0, "planks")
    for x in range(-8, 9):
        for z in range(1, 6):
            g[x, 6, z] = "bricks"
    for y in range(-6, 7):
        for z in range(1, 6):
            g[-8, y, z] = "bricks"; g[8, y, z] = "bricks"
    cells = []
    for x in range(-7, 8):
        for z in (1, 2):
            g[x, 5, z] = "chest"; g.front[(x, 5, z)] = "chest_front"; cells.append((x, 5, z))
    for i, k in enumerate(("iron_block", "gold_block", "diamond_block", "hay", "obsidian", "glowstone")):
        x = -6 + i * 2.4
        for dz in (1, 2):
            g[int(x), 1, dz] = k; cells.append((int(x), 1, dz))
    MC.place_blocks("sto", g, cells, t0 + 0.4, t0 + 8)
    VX.build(g, "room")
    VX.sky("night", 30, 0, haze=(30, 120))
    for i, x in enumerate((-6, 0, 6)):
        VX.torch(f"st{i}", (x, 4.5, 3.4), energy=100)
    light("rf", "AREA", (0, -3, 7), energy=900, color=(1, 0.85, 0.7), size=12)
    h = hero((-5, -1, 1), yaw=90)
    h.walk(t0 + 0.3, t1, (-5, -1, 1), (5, -1, 1), rate=1.2)
    cam = Cam(lens=24)
    cam.key(t0, (-6, -5.5, 3.4), (-2, 3, 1.8), lens=24)
    cam.key(t1, (6, -5.5, 3.4), (2, 3, 1.8), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H21)


@V.shot(13, W_(119), W_(129), "um verdadeiro castelo: golden-hour orbit, hero on the gate tower")
def s13():
    t0, t1 = W_(119), W_(129)
    castle(mode="dusk", sun=(10, -70), stage=2)
    h = hero((-4, G - 1, 10), yaw=0)
    cam = Cam(lens=22)
    cam.orbit(t0, t1, (0, -2, 6), 34, -20, 30, pitch=18, lens=22, steps=4, pitch1=12)
    hud(t0, t1, **H21)
    sfx(t0, "wind", 0.4)


@V.shot(14, W_(129), W_(141), "aconteceu algo que quase destruiu tudo: low push toward the forest, a creeper peeks, fade")
def s14():
    t0, t1 = W_(129), W_(141)
    castle(mode="dusk", sun=(6, -70), stage=2)
    c = VX.Mob("cr", "creeper", (8, G - 22, 1), yaw=0)
    c.walk(t0 + 4, t1, (8, G - 24, 1), (8, G - 19, 1), rate=1.2)
    cam = Cam(lens=26)
    cam.key(t0, (10, G - 6, 2.2), (8, G - 22, 1.5), lens=26)
    cam.key(t1, (9.5, G - 10, 1.8), (8, G - 20, 1.4), lens=36, ease="EASE_IN_OUT")
    MC.fade(t1 - 1.0, t1)
    hud(t0, t1, **H21)
    sfx(t1 - 3, "hiss", 0.4)


# ----------------------------------------------------------------------------------------------- DIA 23
@V.shot(15, W_(141), W_(145), "DIA 23 title: the castle in the morning")
def s15():
    t0, t1 = W_(141), W_(145)
    castle(mode="dawn", sun=(8, -70))
    cam = Cam(lens=22)
    cam.key(t0, (30, -40, 22), (0, -2, 4), lens=22)
    cam.key(t1, (27, -37, 20), (0, -2, 4), lens=22)
    title(t0, t1, "DIA 23")


@V.shot(16, W_(145), W_(157), "terminando os ultimos detalhes, ouvi um barulho familiar: he places blocks outside, hiss")
def s16():
    t0, t1 = W_(145), W_(157)
    cells = [(x, G, z) for x in range(6, 9) for z in (6, 7)]
    def ed(g):
        for p in cells:
            g[p] = "gold_block"
        MC.place_blocks("tr", g, cells, t0 + 0.4, t0 + 6)
    castle(stage=2, edit=ed)
    h = hero((7.5, G - 3.5, 1), yaw=180, tool=None)
    for k in range(9):
        h.swing(t0 + 0.4 + k * 0.62)
    h.pose(t1 - 2.6, head=(0, 0, 0)); h.pose(t1 - 1.6, head=(0, 0, 60))
    cam = Cam(lens=28)
    cam.key(t0, (11, G - 9, 3), (7.5, G - 2, 3.5), lens=28)
    cam.key(t1, (10, G - 8, 2.4), (7.5, G - 3.5, 2), lens=34, ease="EASE_IN_OUT")
    hud(t0, t1, **H21)
    sfx(t1 - 2.4, "hiss", 0.9)


@V.shot(17, W_(157), W_(169), "um Creeper encostado na minha muralha: he whips round, the creeper is right at the wall, fusing")
def s17():
    t0, t1 = W_(157), W_(169)
    castle(stage=2)
    c = VX.Mob("cr", "creeper", (7.5, G - 1.4, 1), yaw=180)
    c.fuse(t0, t1, pulses=10)
    h = hero((7.5, G - 3.5, 1), yaw=60, tool=None)
    h.walk(t0 + 1, t1, (7.5, G - 3.5, 1), (10.5, G - 7, 1), rate=1.6, face=False)
    cam = Cam(lens=28)
    cam.key(t0, (5, G - 7, 1.9), (7.5, G - 1.4, 1.4), lens=28)
    cam.key(t1, (6.4, G - 4.6, 1.6), (7.5, G - 1.4, 1.4), lens=40, ease="EASE_IN")
    MC.shake(cam, t0 + 4, t1, amp=0.008, decay=False)
    hud(t0, t1, **H21)


@V.shot(18, W_(169), W_(176), "ele explodiu!: the wall blasts apart")
def s18():
    t0, t1 = W_(169), W_(176)
    tb = t0 + 0.3
    def ed(g):
        cells = [(x, y, z) for x in range(6, 9) for y in (G, G + 1) for z in range(1, 8) if g[x, y, z]]
        MC.blast(g, cells, tb, (7.5, G - 1.4, 1.5), push=7, up=6, seed=3)
    castle(stage=2, edit=ed)
    c = VX.Mob("cr", "creeper", (7.5, G - 1.4, 1), yaw=180)
    c.fuse(t0 - 0.5, tb, pulses=2); c.vanish(tb)
    cam = Cam(lens=24)
    cam.key(t0, (4, G - 14, 4), (7.5, G, 3), lens=24)
    cam.key(t1, (3, G - 17, 5), (7.5, G, 3), lens=24)
    MC.explosion("ex", (7.5, G - 1.4, 1.5), tb, cam=cam, big=1.4)
    MC.white_flash(cam, tb, peak=50, dur=0.3)
    hud(t0, tb, **H21)
    hud(tb, t1, hearts=10, hearts1=6, food=9, armor=8, armor1=6, xp=0.2, level=30, hurt_at=tb)


@V.shot(19, W_(176), W_(183), "Uma parte inteira foi destruida: smoke clears over a huge hole in the wall")
def s19():
    t0, t1 = W_(176), W_(183)
    castle(stage=2, hole=(6, 8))
    VX.puffs("sm", (7.5, G, 3), t0, n=16, radius=3, life=6, size=1.0, color=(0.35, 0.35, 0.35))
    cam = Cam(lens=24)
    cam.key(t0, (3, G - 17, 5), (7.5, G, 3), lens=24)
    cam.key(t1, (7.5, G - 11, 3), (7.5, G, 3), lens=24, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.5)


@V.shot(20, W_(183), W_(187), "Eu nao podia acreditar: push on his stunned face")
def s20():
    t0, t1 = W_(183), W_(187)
    castle(stage=2, hole=(6, 8))
    h = hero((7.5, G - 5, 1), yaw=-30)
    h.pose(t0, head=(-5, 0, 0), armR=(-30, 0, 30), armL=(-30, 0, -30))
    cam = Cam(lens=30)
    cam.push(t0, t1, (7.5, G - 5, 2.2), 3.6, 2.0, yaw=-30, pitch=4, lens=30, lens1=38)
    hud(t0, t1, hearts=6, food=9, armor=6, xp=0.2, level=30)
    sfx(t0, "aww", 0.4)


@V.shot(21, W_(187), W_(202), "horas construindo, um unico Creeper: he stands in the gap, rubble, wide")
def s21():
    t0, t1 = W_(187), W_(202)
    castle(stage=2, hole=(6, 8))
    for i in range(8):
        VX.cube(f"rub{i}", random.choice(["bricks", "mossy", "gold_block", "cracked"]), (5 + i * 0.6, G - 2 - (i % 3), 0.7), size=0.4)
    h = hero((7.5, G + 0.5, 1), yaw=0)
    h.pose(t0, head=(20, 0, 0))
    cam = Cam(lens=24)
    cam.key(t0, (7.5, G - 8, 2), (7.5, G, 2.5), lens=24)
    cam.key(t1, (2, G - 20, 8), (7.5, G, 3), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=6, food=9, armor=6, xp=0.2, level=30)


@V.shot(22, W_(202), W_(211), "melhorar todas as defesas: he looks along the wall, thinking, camera drifts")
def s22():
    t0, t1 = W_(202), W_(211)
    castle(stage=2, hole=(6, 8))
    h = hero((-4, G + 1.5, MC.WALK_Z), yaw=90)
    h.pose(t0, head=(0, 0, -30)); h.pose(t1, head=(10, 0, 30))
    cam = Cam(lens=28)
    cam.key(t0, (-9, G + 4, MC.WALK_Z + 2), (-4, G + 1.5, MC.WALK_Z + 1.6), lens=28)
    cam.key(t1, (-8, G + 5, MC.WALK_Z + 2.4), (2, G, MC.WALK_Z), lens=26)
    hud(t0, t1, hearts=7, food=9, armor=6, xp=0.2, level=30)


@V.shot(23, W_(211), W_(221), "nao queria passar reconstruindo paredes: POV, he refills the hole fast")
def s23():
    t0, t1 = W_(211), W_(221)
    cells = [(x, G, z) for z in range(1, 6) for x in range(6, 9)]
    def ed(g):
        for x in range(6, 9):
            for z in range(1, 7):
                g[x, G, z] = None
        for p in cells:
            g[p] = "bricks"
        MC.place_blocks("fix", g, cells, t0 + 0.4, t1 - 0.6)
    castle(stage=2, edit=ed)
    eye = Vector((7.5, G + 4.5, 1 + EYE))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (6.5, G, 1.5), lens=24)
    cam.key(t1, tuple(eye), (8.5, G, 4.5), lens=24)
    grip = MC.pov_arm(cam, what=None, block="bricks")
    MC.swing_pov(grip, [t0 + 0.4 + i * (t1 - t0 - 1) / len(cells) for i in range(0, len(cells), 2)], sound=False)
    hud(t0, t1, cross=True, hearts=7, food=8, armor=6, xp=0.2, level=30)


# ----------------------------------------------------------------------------------------------- DIA 24
@V.shot(24, W_(221), W_(225), "DIA 24 title")
def s24():
    t0, t1 = W_(221), W_(225)
    castle(mode="dawn", sun=(8, -70))
    cam = Cam(lens=22)
    cam.key(t0, (-30, -40, 22), (0, -2, 4), lens=22)
    cam.key(t1, (-27, -37, 20), (0, -2, 4), lens=22)
    title(t0, t1, "DIA 24")


@V.shot(25, W_(225), W_(236), "uma verdadeira maquina de defesa: drone over the castle at dusk, torches everywhere")
def s25():
    t0, t1 = W_(225), W_(236)
    castle(mode="dusk", sun=(6, -70), moat=True)
    for i, a in enumerate(range(0, 360, 20)):
        r = 20
        VX.torch(f"ot{i}", (math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, 1.3), energy=120)
    cam = Cam(lens=22)
    cam.key(t0, (-36, -36, 30), (0, 0, 4), lens=22)
    cam.key(t1, (-10, -46, 24), (0, 0, 4), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H21)


@V.shot(26, W_(236), W_(246), "mais tochas, novas torres, portoes reforcados: torches pop, iron gate shines")
def s26():
    t0, t1 = W_(236), W_(246)
    castle(mode="dusk", sun=(8, -70))
    pts = [(x + 0.5, G - 1.5, 1.2) for x in range(-10, 11, 3)]
    for i, p in enumerate(pts):
        tc = VX.torch(f"pt{i}", p, energy=110)
        tt = t0 + 0.3 + i * 0.7
        MC.pop_in(tc, tt)
        L = bpy.data.lights[f"pt{i}_L"]; L.energy = 0; L.keyframe_insert("energy", frame=F(tt) - 1); L.energy = 110; L.keyframe_insert("energy", frame=F(tt))
        sfx(tt, "place", 0.4)
    VX.puffs("gfx", (0.5, G - 0.6, 3), t0 + 6.5, n=12, radius=1.4, life=0.8, size=0.12, color=(1, 1, 0.9))
    cam = Cam(lens=24)
    cam.key(t0, (-12, G - 10, 3), (0, G, 2.5), lens=24)
    cam.key(t1, (4, G - 8, 2.4), (0.5, G, 3), lens=26, ease="EASE_IN_OUT")
    hud(t0, t1, **H21)
    sfx(t0 + 6.5, "clink", 0.8)


@V.shot(27, W_(246), W_(253), "armadilhas ao redor: a lava moat fills in around the walls")
def s27():
    t0, t1 = W_(246), W_(253)
    def ed(g):
        cells = []
        for x in range(-17, 18):
            for y in range(-17, 18):
                if max(abs(x), abs(y)) in (16, 17) and not (abs(x) <= 1 and y < 0):
                    g[x, y, 0] = "lava"; cells.append((x, y, 0))
        cells.sort(key=lambda p: math.atan2(p[1], p[0]))
        MC.place_blocks("mo", g, cells, t0 + 0.3, t1 - 0.8, sound=False)
    castle(mode="dusk", sun=(8, -70), edit=ed)
    cam = Cam(lens=22)
    cam.key(t0, (24, -30, 18), (0, 0, 1), lens=22)
    cam.key(t1, (30, -20, 20), (0, 0, 1), lens=22)
    hud(t0, t1, **H21)
    sfx(t0 + 0.3, "hiss", 0.4)


@V.shot(28, W_(253), W_(264), "nenhum monstro entraria: a zombie walks into the moat and burns up")
def s28():
    t0, t1 = W_(253), W_(264)
    castle(mode="night", sun=(35, 60), moat=True)
    z = VX.Mob("z", "zombie", (8, -24, 1), yaw=0)
    tm = t0 + 4.0
    z.walk(t0, tm, (8.5, -24, 1), (8.5, -16.5, 1), rate=1.6, zombie=True)
    z.at(tm, loc=(8.5, -16.5, 1)); z.at(tm + 0.4, loc=(8.5, -16.5, 0.3))
    z.hurt(tm); z.hurt(tm + 0.8); z.vanish(tm + 1.8)
    VX.puffs("burn", (8.5, -16.5, 1.2), tm + 0.2, n=12, radius=0.8, life=1.4, size=0.4, color=(0.3, 0.28, 0.26))
    light("zfire", "POINT", (8.5, -17.5, 1.5), energy=300, color=(1, 0.45, 0.15), size=0.6)
    cam = Cam(lens=28)
    cam.key(t0, (13, -24, 3), (8.5, -19, 1.5), lens=28)
    cam.key(t1, (12, -21, 2.4), (8.5, -16.5, 1), lens=32)
    sfx(t0, "zombie", 0.6); sfx(tm, "hiss", 0.8); sfx(tm + 1.8, "poof", 0.5)


@V.shot(29, W_(264), W_(279), "observava a floresta, uma sombra enorme entre as arvores: from the tower, a shape moves in the dark woods")
def s29():
    t0, t1 = W_(264), W_(279)
    g, H, ex = woods(mode="dusk", sun=(5, -100))
    w = VX.Mob("wd", "warden", (90, 4, gz(H, 90, 4)), yaw=90)
    w.walk(t0, t1, (92, 6, gz(H, 92, 6)), (86, -6, gz(H, 86, -6)), rate=0.8)
    light("heart", "POINT", (89, 1, gz(H, 89, 1) + 2.0), energy=30, color=(0.4, 0.95, 1.0), size=0.3)
    cam = Cam(lens=50)
    cam.key(t0, (54, -6, 9), (90, 4, 3), lens=50)
    cam.key(t1, (54, -6, 9), (86, -4, 3), lens=65, ease="EASE_IN_OUT")
    hud(t0, t1, **H21)
    sfx(t0 + 3, "thud", 0.4); sfx(t0 + 7, "thud", 0.4)


@V.shot(30, W_(279), W_(287), "nao parecia ser um zumbi comum: closer, the glowing chest flickers between trunks")
def s30():
    t0, t1 = W_(279), W_(287)
    g, H, ex = woods(mode="night")
    w = VX.Mob("wd", "warden", (88, -3, gz(H, 88, -3)), yaw=270)
    MC.idle(w, t0, t1, seed=2)
    l = light("heart", "POINT", (87.2, -3, gz(H, 88, -3) + 2.0), energy=40, color=(0.4, 0.95, 1.0), size=0.3)
    L = bpy.data.lights["heart"]
    for k in range(int((t1 - t0) / 0.5)):
        L.energy = 60 if k % 2 else 15; L.keyframe_insert("energy", frame=F(t0 + k * 0.5))
    cam = Cam(lens=40)
    cam.key(t0, (76, -4, 2.4), (88, -3, 2.8), lens=40)
    cam.key(t1, (78, -4, 2.2), (88, -3, 2.8), lens=50)
    sfx(t0 + 1, "thud", 0.5)


@V.shot(31, W_(287), W_(296), "eu estava prestes a descobrir: slow push into the black forest, fade")
def s31():
    t0, t1 = W_(287), W_(296)
    g, H, ex = woods(mode="night")
    cam = Cam(lens=26)
    cam.key(t0, (68, -3, 2.2), (90, -3, 2), lens=26)
    cam.key(t1, (76, -3, 2.0), (95, -3, 2), lens=30, ease="EASE_IN")
    MC.fade(t1 - 1.2, t1)
    sfx(t0, "wind", 0.5)


# ----------------------------------------------------------------------------------------------- DIA 25
@V.shot(32, W_(296), W_(300), "DIA 25 title: the dark forest")
def s32():
    t0, t1 = W_(296), W_(300)
    g, H, ex = woods(mode="dusk", sun=(8, -100), haze=(20, 90))
    cam = Cam(lens=22)
    cam.key(t0, (58, -26, 20), (90, 0, 4), lens=22)
    cam.key(t1, (60, -24, 18), (90, 0, 4), lens=22)
    title(t0, t1, "DIA 25")


@V.shot(33, W_(300), W_(304), "Decidi investigar: he walks to the forest edge")
def s33():
    t0, t1 = W_(300), W_(304)
    g, H, ex = woods(mode="dusk", sun=(8, -100), haze=(20, 90))
    h = hero((66, -3, gz(H, 66, -3)), yaw=-90)
    h.walk(t0, t1, (64, -3, gz(H, 64, -3)), (70, -3, gz(H, 70, -3)), rate=1.8)
    cam = Cam(lens=26)
    cam.key(t0, (60, -6, 3), (66, -3, 2), lens=26)
    cam.key(t1, (63, -6.5, 3), (72, -3, 2), lens=26)
    hud(t0, t1, **H25)


@V.shot(34, W_(304), W_(312), "espada, escudo e arco: gear check, orbit")
def s34():
    t0, t1 = W_(304), W_(312)
    g, H, ex = woods(mode="dusk", sun=(8, -100), haze=(20, 90))
    p = (70, -3, gz(H, 70, -3))
    h = hero(p, yaw=-90)
    h.hold(VX.item("shield", "shield"), arm="armL")
    bow = VX.item("bow", "bow"); bow.parent = h.piv["body"]; bow.location = (0, 0.2, 0.2); bow.rotation_euler = (0, 0.6, 1.57)
    h.pose(t0 + 0.5, armR=(-100, 0, 0)); h.pose(t0 + 2, armL=(-80, 0, 30)); h.pose(t1, armR=(-30, 0, 0), armL=(-20, 0, 0))
    cam = Cam(lens=26)
    cam.orbit(t0, t1, (p[0], p[1], p[2] + 1.6), 4.2, 250, 330, pitch=6, lens=26, steps=3)
    hud(t0, t1, **H25)
    sfx(t0 + 0.5, "clink", 0.5)


@V.shot(35, W_(312), W_(324), "a floresta era extremamente escura: walking among black trunks on sculk, tracking")
def s35():
    t0, t1 = W_(312), W_(324)
    g, H, ex = woods(mode="night")
    h = hero((80, -3, gz(H, 80, -3)), yaw=-90)
    h.walk(t0, t1, (76, -3, gz(H, 76, -3)), (88, -3, gz(H, 88, -3)), rate=1.4)
    VX.torch("ht", (77, -1.8, gz(H, 77, -2) + 0.2), energy=120)
    cam = Cam(lens=24)
    cam.key(t0, (73, -6, gz(H, 73, -6) + 2.6), (77, -3, 2), lens=24)
    cam.key(t1, (85, -6, gz(H, 85, -6) + 2.6), (89, -3, 2), lens=24)
    hud(t0, t1, **H25)
    sfx(t0 + 2, "crickets", 0.3)


@V.shot(36, W_(324), W_(329), "O chao comecou a tremer: shake, sculk pulses cyan, he freezes")
def s36():
    t0, t1 = W_(324), W_(329)
    g, H, ex = woods(mode="night")
    h = hero((88, -3, gz(H, 88, -3)), yaw=90)
    h.pose(t0, head=(20, 0, 0)); h.pose(t0 + 1.5, head=(25, 0, 30))
    for i in range(5):
        VX.puffs(f"sk{i}", (90 + i, -3 + (i % 3) - 1, gz(H, 90, -3) + 0.2), t0 + 0.3 + i * 0.7, n=8, radius=1.2, life=0.6, size=0.12, color=(0.4, 0.95, 1.0))
    cam = Cam(lens=26)
    cam.key(t0, (84, -6, gz(H, 84, -6) + 2.2), (88, -3, 1.8), lens=26)
    cam.key(t1, (85, -5.5, gz(H, 85, -5) + 2.0), (88, -3, 1.6), lens=30)
    MC.shake(cam, t0, t1, amp=0.03, decay=False)
    hud(t0, t1, **H25)
    sfx(t0, "thud", 0.8); sfx(t0 + 1.4, "thud", 0.8); sfx(t0 + 2.8, "thud", 0.9)


@V.shot(37, W_(329), W_(338), "uma criatura gigantesca surgiu debaixo da terra: the warden rises out of the ground")
def s37():
    t0, t1 = W_(329), W_(338)
    g, H, ex = woods(mode="night")
    z = gz(H, 93, -3)
    w = VX.Mob("wd", "warden", (93, -3, z - 3.2), yaw=270)
    w.at(t0, loc=(93, -3, z - 3.2)); w.at(t0 + 5, loc=(93, -3, z))
    w.pose(t0 + 5, head=(-20, 0, 0), armR=(-40, 0, 0), armL=(-40, 0, 0)); w.pose(t1, head=(0, 0, 0), armR=(0, 0, 0), armL=(0, 0, 0))
    for i in range(6):
        VX.debris(f"wd{i}", (93, -3, z), "dirt", n=6, t=t0 + i * 0.8, speed=2.5, up=3, seed=i)
    light("heart", "POINT", (92.2, -3, z + 2.0), energy=50, color=(0.4, 0.95, 1.0), size=0.3)
    h = hero((88, -3, gz(H, 88, -3)), yaw=90)
    cam = Cam(lens=24)
    cam.key(t0, (85, -7, gz(H, 85, -7) + 1.6), (93, -3, z + 0.5), lens=24)
    cam.key(t1, (85, -7.5, gz(H, 85, -7) + 1.2), (93, -3, z + 3), lens=22, ease="EASE_IN_OUT")
    MC.shake(cam, t0, t0 + 5, amp=0.04, decay=False)
    hud(t0, t1, **H25)
    sfx(t0, "rise", 0.6); sfx(t0 + 1, "thud", 0.8); sfx(t0 + 3, "thud", 0.9)


@V.shot(38, W_(338), W_(341), "Era um Warden!: close on the warden, it roars, heart glows")
def s38():
    t0, t1 = W_(338), W_(341)
    g, H, ex = woods(mode="night")
    z = gz(H, 93, -3)
    w = VX.Mob("wd", "warden", (93, -3, z), yaw=270)
    w.pose(t0, head=(0, 0, 0)); w.pose(t0 + 0.4, head=(-25, 0, 0), armR=(-60, 0, 30), armL=(-60, 0, -30)); w.pose(t1, head=(-10, 0, 0))
    light("heart", "POINT", (91.8, -3, z + 2.0), energy=120, color=(0.4, 0.95, 1.0), size=0.3)
    cam = Cam(lens=30)
    cam.key(t0, (88.5, -4.5, z + 2.0), (93, -3, z + 2.6), lens=30)
    cam.key(t1, (89.5, -4, z + 1.8), (93, -3, z + 2.8), lens=40, ease="EASE_IN")
    MC.shake(cam, t0 + 0.4, t1, amp=0.05, decay=False)
    sfx(t0 + 0.4, "aww", 1.0); sfx(t0 + 0.45, "boom", 0.6)


@V.shot(39, W_(341), W_(359), "nunca imaginei tao perto da minha base: crane up, castle torches glow beyond the trees")
def s39():
    t0, t1 = W_(341), W_(359)
    g, H, ex = woods(mode="night", haze=(20, 120))
    z = gz(H, 93, -3)
    w = VX.Mob("wd", "warden", (93, -3, z), yaw=270)
    MC.idle(w, t0, t1, seed=3)
    light("heart", "POINT", (91.8, -3, z + 2.0), energy=60, color=(0.4, 0.95, 1.0), size=0.3)
    h = hero((88, -3, gz(H, 88, -3)), yaw=90)
    h.walk(t0 + 1, t1, (88, -3, gz(H, 88, -3)), (85, -3, gz(H, 85, -3)), rate=0.8, face=False)
    for i, y in enumerate((-12, -6, 0, 6)):
        light(f"far{i}", "POINT", (62, y, 3), energy=400, color=(1, 0.6, 0.25), size=0.5)
    cam = Cam(lens=24)
    cam.key(t0, (90, -9, 3), (90, -3, 2), lens=24)
    cam.key(t1, (93, -6, 4.2), (64, -3, 3), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H25)
    sfx(t0 + 2, "thud", 0.5)


@V.shot(40, W_(359), W_(371), "afastar lentamente, mas reagiu aos meus movimentos: he backs off, its head snaps toward him")
def s40():
    t0, t1 = W_(359), W_(371)
    g, H, ex = woods(mode="night")
    z = gz(H, 93, -3)
    w = VX.Mob("wd", "warden", (93, -3, z), yaw=270)
    w.pose(t0, head=(0, 0, 0)); w.pose(t0 + 4, head=(0, 0, 0)); w.pose(t0 + 4.3, head=(0, 0, -25)); w.pose(t1, head=(0, 0, -15))
    w.walk(t0 + 5, t1, (93, -3, z), (89, -3.5, gz(H, 89, -3)), rate=0.9)
    light("heart", "POINT", (91.8, -3, z + 2.0), energy=60, color=(0.4, 0.95, 1.0), size=0.3)
    h = hero((86, -3, gz(H, 86, -3)), yaw=90)
    h.walk(t0, t1, (86, -3, gz(H, 86, -3)), (82, -3, gz(H, 82, -3)), rate=0.7, face=False)
    for i in range(4):
        VX.puffs(f"vib{i}", (84 - i, -3, gz(H, 84, -3) + 0.3), t0 + 1 + i * 2.5, n=6, radius=0.8, life=0.5, size=0.1, color=(0.4, 0.95, 1.0))
    cam = Cam(lens=26)
    cam.key(t0, (88, -7, 3), (89, -3, 2), lens=24)
    cam.key(t1, (84, -7, 3), (86, -3, 2), lens=24)
    hud(t0, t1, **H25)
    sfx(t0 + 4.3, "hiss", 0.6)


@V.shot(41, W_(371), W_(379), "nao conseguiria vencer: it smashes, his shield flies, he's thrown back")
def s41():
    t0, t1 = W_(371), W_(379)
    g, H, ex = woods(mode="night")
    z = gz(H, 86, -3)
    w = VX.Mob("wd", "warden", (85, -3, z), yaw=270)
    h = hero((82, -3, gz(H, 82, -3)), yaw=90)
    sh = VX.item("shield", "shield")
    h.hold(sh, arm="armL")
    h.pose(t0, armL=(-80, 0, 30))
    th = t0 + 1.4
    w.swing(th - 0.3, big=True); w.swing(th + 2.2, big=True)
    h.hurt(th); h.at(th, loc=(82, -3, gz(H, 82, -3))); h.at(th + 0.5, loc=(79.5, -3, gz(H, 80, -3) + 0.8)); h.at(th + 0.8, loc=(79, -3, gz(H, 79, -3)))
    sonic("sb", (84.5, -3, z + 2.6), (79, -3, gz(H, 79, -3) + 1.6), th + 2.2)
    h.hurt(th + 2.4)
    cam = Cam(lens=24)
    cam.key(t0, (82, -7, 2.6), (83.5, -3, 2.2), lens=22)
    cam.key(t1, (79, -7, 2.2), (82, -3, 2), lens=22)
    MC.shake(cam, th, th + 0.5, amp=0.06); MC.shake(cam, th + 2.2, th + 2.8, amp=0.07, seed=5)
    hud(t0, th, **H25)
    hud(th, t1, hearts=10, hearts1=3, food=8, armor=8, armor1=4, xp=0.5, level=31, hurt_at=th)
    sfx(th, "bonk", 0.9)


@V.shot(42, W_(379), W_(384), "Minha unica chance era fugir: he turns and sprints")
def s42():
    t0, t1 = W_(379), W_(384)
    g, H, ex = woods(mode="night")
    h = hero((79, -3, gz(H, 79, -3)), yaw=90)
    h.walk(t0 + 0.3, t1, (79, -3, gz(H, 79, -3)), (70, -3, gz(H, 70, -3)), rate=3.6, swing=55)
    cam = Cam(lens=26)
    cam.key(t0, (75, -3.5, gz(H, 75, -3) + 1.8), (79, -3, 2), lens=26)
    cam.key(t1, (66, -3.5, gz(H, 66, -3) + 1.8), (70, -3, 2), lens=26)
    MC.bob(cam, t0, t1, amp=0.03)
    hud(t0, t1, hearts=3, food=7, armor=4, xp=0.5, level=31)
    sfx(t0 + 0.3, "whoosh", 0.5)


# ----------------------------------------------------------------------------------------------- DIA 26
@V.shot(43, W_(384), W_(388), "DIA 26 title: the forest at dawn")
def s43():
    t0, t1 = W_(384), W_(388)
    g, H, ex = woods(mode="dawn", sun=(6, -100), haze=(15, 90))
    cam = Cam(lens=22)
    cam.key(t0, (60, -26, 18), (90, 0, 4), lens=22)
    cam.key(t1, (62, -24, 16), (90, 0, 4), lens=22)
    title(t0, t1, "DIA 26")


@V.shot(44, W_(388), W_(393), "continuava me seguindo: the warden stomps through the trees after him")
def s44():
    t0, t1 = W_(388), W_(393)
    g, H, ex = woods(mode="dawn", sun=(6, -100), haze=(10, 60))
    w = VX.Mob("wd", "warden", (94, -3, gz(H, 94, -3)), yaw=90)
    w.walk(t0, t1, (96, -3, gz(H, 96, -3)), (90, -3, gz(H, 90, -3)), rate=1.0)
    cam = Cam(lens=24)
    cam.key(t0, (86, -2, gz(H, 86, -2) + 0.6), (95, -3, 3), lens=22)
    cam.key(t1, (86.5, -2.5, gz(H, 86, -2) + 0.5), (91, -3, 3.4), lens=22)
    for k in range(4):
        sfx(t0 + 0.3 + k * 1.1, "thud", 0.8); MC.shake(cam, t0 + 0.3 + k * 1.1, t0 + 0.6 + k * 1.1, amp=0.03, seed=k)


@V.shot(45, W_(393), W_(405), "Tentei me esconder, atravessei corredores: he hides in a stone passage, the warden passes")
def s45():
    t0, t1 = W_(393), W_(405)
    g, fl = MC.tunnel(5, L=30, deep=True)
    for y in range(10, 14):
        for x in range(2, 4):
            for z in range(1, 4):
                g[x, y, z] = None
    VX.build(g, "cave")
    VX.sky("cave", 30, 0, haze=(10, 45))
    for i, y in enumerate((4, 18)):
        VX.torch(f"tt{i}", (-0.6, y + 0.5, 1.2), energy=250)
    light("tf", "POINT", (1.5, 12, 3.2), energy=500, color=(0.55, 0.65, 1.0), size=3)
    h = hero((2.8, 11.5, 1), yaw=-90)
    h.walk(t0, t0 + 2, (0.5, 4, 1), (2.8, 11.5, 1), rate=3)
    h.at(t0 + 2.2, yaw=-90); h.pose(t0 + 2.4, head=(0, 0, 40))
    w = VX.Mob("wd", "warden", (0, 2, 1), yaw=180, scale=0.9)
    w.walk(t0 + 3.5, t1, (0, 0, 1), (0, 15, 1), rate=0.9)
    light("heart", "POINT", (0, 3, 2.6), energy=40, color=(0.4, 0.95, 1.0), size=0.3)
    cam = Cam(lens=24)
    cam.key(t0, (0.2, 19.5, 2.4), (2.0, 11.5, 1.7), lens=24)
    cam.key(t1, (0.0, 19.0, 2.3), (0.8, 12, 2.0), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=3, food=6, armor=4, xp=0.5, level=31)
    for k in range(5):
        sfx(t0 + 3.6 + k * 1.4, "thud", 0.6)


@V.shot(46, W_(405), W_(422), "muito mais poderoso: the warden's sonic boom splinters trees, he is flung")
def s46():
    t0, t1 = W_(405), W_(422)
    g, H, ex = woods(mode="dawn", sun=(8, -100), haze=(12, 70))
    z = gz(H, 90, -3)
    w = VX.Mob("wd", "warden", (90, -3, z), yaw=90)
    w.walk(t0, t0 + 3, (94, -3, gz(H, 94, -3)), (90, -3, z), rate=1.0)
    h = hero((82, -3, gz(H, 82, -3)), yaw=90)
    h.walk(t0, t0 + 3, (84, -3, gz(H, 84, -3)), (80, -3, gz(H, 80, -3)), rate=3.2)
    tb = t0 + 4.0
    w.pose(tb - 0.6, armR=(-60, 0, 30), armL=(-60, 0, -30), head=(-15, 0, 0))
    sonic("sb", (89.5, -3, z + 2.6), (80, -3, gz(H, 80, -3) + 1.5), tb)
    h.hurt(tb + 0.2)
    h.at(tb + 0.2, loc=(80, -3, gz(H, 80, -3))); h.at(tb + 0.8, loc=(75, -3, gz(H, 75, -3) + 1.5)); h.at(tb + 1.2, loc=(73.5, -3, gz(H, 73, -3)))
    h.rot(tb + 1.2, "body", 0); h.rot(tb + 1.4, "body", -40); h.rot(tb + 3.5, "body", 0)
    VX.debris("leaf", (82, -2, 5), "dark_leaves", n=14, t=tb + 0.1, speed=5, up=3, seed=4)
    cam = Cam(lens=22)
    cam.key(t0, (78, -7, 3.5), (86, -3, 2.5), lens=20)
    cam.key(t1, (72, -7, 3.2), (78, -3, 2), lens=22, ease="EASE_IN_OUT")
    MC.shake(cam, tb, tb + 0.8, amp=0.08)
    hud(t0, tb, hearts=4, food=6, armor=4, xp=0.5, level=31)
    hud(tb, t1, hearts=4, hearts1=2, food=6, armor=4, armor1=2, xp=0.5, level=31, hurt_at=tb + 0.2)
    for k in range(3):
        sfx(t0 + 0.3 + k * 1.0, "thud", 0.7)


@V.shot(47, W_(422), W_(435), "escapar por pouco, perdi equipamentos: he runs out of the woods, his bow and shield fall behind")
def s47():
    t0, t1 = W_(422), W_(435)
    g, H, ex = woods(mode="dawn", sun=(8, -100), haze=(15, 90))
    h = hero((80, -3, gz(H, 80, -3)), yaw=90, cracked=True)
    h.walk(t0, t1, (80, -3, gz(H, 80, -3)), (62, -3, gz(H, 62, -3)), rate=3.4, swing=55)
    for i, (w, tier) in enumerate((("bow", None), ("shield", None), ("pick", "diamond"))):
        it = VX.item(f"lost{i}", w, tier=tier or "iron", px=0.045)
        tx = 78 - i * 4
        tt = t0 + (80 - tx) / 18 * (t1 - t0)
        it.location = (tx, -2.8, 1.6 + gz(H, tx, -3) - 1); it.keyframe_insert("location", frame=F(tt))
        it.rotation_euler = (0, 0, 0); it.keyframe_insert("rotation_euler", frame=F(tt))
        it.location = (tx + 0.6, -2.4, gz(H, tx, -3) + 0.05); it.keyframe_insert("location", frame=F(tt + 0.5))
        it.rotation_euler = (1.57, 0, 2); it.keyframe_insert("rotation_euler", frame=F(tt + 0.5))
        MC.appear(it, tt)
        sfx(tt + 0.5, "clink", 0.4)
    cam = Cam(lens=24)
    cam.key(t0, (76, -7, 3), (79, -3, 2), lens=24)
    cam.key(t1, (66, -7, 3.5), (63, -3, 2), lens=24)
    MC.bob(cam, t0, t1, amp=0.02)
    hud(t0, t1, hearts=2, food=5, armor=2, xp=0.5, level=31)


@V.shot(48, W_(435), W_(446), "cheguei a minha fortaleza: he dashes through the gate, it slams shut behind him")
def s48():
    t0, t1 = W_(435), W_(446)
    gate = [(x, G, z) for x in range(-1, 2) for z in range(1, 5)]
    def ed(g):
        for p in gate:
            g[p] = "iron_block"
        MC.place_blocks("gt", g, gate, t0 + 5.5, t0 + 6.2)
    castle(mode="day", sun=(25, -60), edit=ed)
    h = hero((0.5, G - 16, 1), yaw=0, cracked=True)
    h.walk(t0, t0 + 5.2, (0.5, G - 16, 1), (0.5, G + 4, 1), rate=3.4, swing=55)
    cam = Cam(lens=24)
    cam.key(t0, (4, G - 20, 2.4), (0.5, G - 12, 2), lens=24)
    cam.key(t0 + 5.2, (3, G - 9, 2.6), (0.5, G, 2.5), lens=24)
    cam.key(t1, (2.5, G - 8, 2.4), (0.5, G, 2.6), lens=28)
    hud(t0, t1, hearts=2, food=5, armor=2, xp=0.5, level=31)
    sfx(t0 + 6.2, "thud", 1.0)


@V.shot(49, W_(446), W_(459), "muito mais proxima da minha casa: from the tower, a cyan glow at the forest edge")
def s49():
    t0, t1 = W_(446), W_(459)
    castle(mode="dusk", sun=(6, -100))
    h = hero((12, -12, 17), yaw=90, cracked=True)
    h.pose(t0, head=(10, 0, 0))
    w = VX.Mob("wd", "warden", (60, -6, 1), yaw=90)
    MC.idle(w, t0, t1, seed=4)
    light("heart", "POINT", (59, -6, 3), energy=200, color=(0.4, 0.95, 1.0), size=0.5)
    cam = Cam(lens=30)
    cam.key(t0, (9, -14, 19), (12, -12, 18.5), lens=28)
    cam.key(t1, (8.5, -13, 19.2), (60, -6, 2), lens=60, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=4, food=5, armor=2, xp=0.5, level=31)


@V.shot(50, W_(459), V.end, "nao queria encontra-la novamente: push on his worried face, fade")
def s50():
    t0, t1 = W_(459), V.end
    castle(mode="dusk", sun=(5, -100))
    h = hero((12, -12, 17), yaw=90, cracked=True)
    h.pose(t0, head=(5, 0, 0))
    cam = Cam(lens=30)
    cam.push(t0, t1, (12, -12, 18.6), 4.0, 2.2, yaw=90, pitch=2, lens=30, lens1=38)
    MC.fade(t1 - 1.0, t1)
    hud(t0, t1 - 1, hearts=4, food=5, armor=2, xp=0.5, level=31)
