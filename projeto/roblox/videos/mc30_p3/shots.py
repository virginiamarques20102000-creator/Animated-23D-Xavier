"""mc30_p3 - parte 3 do video longo "30 dias no Minecraft": dias 7-11 (portal em ruinas, caverna dos diamantes,
creeper, picareta de diamante, a fortaleza e o primeiro ataque).  W_(i) = start of word i of audio/words.json."""
import math, random
from shotkit import *
from rbx import core, voxel as VX, mcsets as MC
from mathutils import Vector

V = Video(__file__)
W_ = V.w
EYE = 1.62
RP = (-40, -22)            # ruined portal plot (in the western hills)
HOLE = (-22, -30)          # the huge opening in the ground

H7 = dict(hearts=10, food=9, armor=8, xp=0.3, level=4)
H8 = dict(hearts=10, food=8, armor=8, xp=0.5, level=5)
H10 = dict(hearts=10, food=10, armor=8, xp=0.4, level=8)


def title(t0, t1, txt):
    hud(t0 + 0.1, t1, title=txt)
    sfx(t0 + 0.05, "rise", 0.8); sfx(t0 + 0.17, "thud", 0.6)


def hero(loc, yaw=0, tool="sword", tier="iron", **kw):
    return MC.hero_at(loc, yaw=yaw, tool=tool, sword=tool is not None, tier=tier, armour="iron", **kw)


def portal_world(t0, t1, mode="day", sun=(30, -60)):
    x, y = RP
    def ed(g, H):
        MC.flatten(g, H, x - 9, y - 10, x + 12, y + 9, z=H.get((x, y), 2))
        z = H[(x, y)] + 1
        ex["portal"] = MC.ruined_portal(g, x, y, z)
        ex["z"] = z
    ex = {}
    g, H, e = MC.overworld(bounds=(x - 45, y - 35, x + 40, y + 40), mode=mode, sun=sun, edit=ed,
                           clear=lambda a, b: x - 10 <= a <= x + 13 and y - 11 <= b <= y + 10, animals=3, t_anim=(t0, t1))
    ex.update(e)
    return g, H, ex


def hole_world(t0, t1, mode="day", sun=(30, -50), build=True, edit=None):
    hx, hy = HOLE
    def ed(g, H):
        MC.flatten(g, H, hx - 12, hy - 12, hx + 12, hy + 12, z=0)
        MC.big_hole(g, hx, hy, r=7, depth=24)
        if edit:
            edit(g, H)
    return MC.overworld(bounds=(hx - 40, hy - 35, hx + 40, hy + 40), mode=mode, sun=sun, edit=ed, build=build,
                        clear=lambda a, b: abs(a - hx) < 13 and abs(b - hy) < 13)


def cavern_set(seed=21, size=(56, 44, 22), deep=False, lava=True, water=True, energy=0.5, fill=250):
    g = VX.Grid()
    floor, spots = MC.cavern(g, (0, 0, 0), size=size, seed=seed, deep=deep, lava=lava, water=water)
    return g, floor, spots


def cave_lit(spots, floor, energy=0.5, fill=250, torches=()):
    VX.sky("cave", 30, 0, haze=(14, 60))
    MC.cave_lights(spots, floor, (0, 0, 0), energy=energy, torches=torches)
    light("cvfill", "AREA", (0, 0, 14), energy=fill * 6, color=(0.55, 0.62, 1.0), size=30)
    light("cvfill2", "POINT", (-8, -4, 6), energy=900, color=(1, 0.75, 0.5), size=3)


def corridor(t0, t1, seed, ores=(), torches=(), L=30, drop=0, deep=False, fill=(0, 6, 3.6), fill_e=180):
    g, fl = MC.tunnel(seed, L=L, drop=drop, ores=ores, deep=deep)
    for i, p in enumerate(torches):
        VX.torch(f"ct{i}", p, energy=90)
    light(f"cfill{seed}", "AREA", fill, energy=fill_e, color=(0.55, 0.65, 1.0), size=6)
    VX.sky("cave", 30, 0, haze=(10, 45))
    return g, fl


def pov(cam, t0, t1, what="pick", tier="iron", step=0.23, start=0.2):
    grip = MC.pov_arm(cam, what=what, tier=tier)
    MC.swing_pov(grip, [t0 + start + step * i for i in range(int((t1 - t0 - start - 0.2) / step))], sound=False)
    return grip


def fortress(mode="day", sun=(30, -40), damaged=False, edit=None, torches=True):
    return MC.fortress_world(mode=mode, damaged=damaged, sun=sun, edit=edit, torches=torches)


# ----------------------------------------------------------------------------------------------- DIA 7
@V.shot(1, 0.0, W_(2), "DIA 7 title: morning over the plains toward the western mountains")
def s01():
    t0, t1 = 0.0, W_(2)
    g, H, ex = MC.overworld(bounds=(-100, -20, 20, 85), mode="dawn", sun=(10, -100), haze=(80, 260), animals=4, t_anim=(t0, t1))
    cam = Cam(lens=24)
    cam.key(t0, (4, -10, 14), (-60, 40, 14), lens=24)
    cam.key(t1, (2, -8, 12), (-60, 42, 14), lens=24)
    title(t0, t1, "DIA 7")


@V.shot(2, W_(2), W_(12), "Decidi sair em uma expedicao: he walks out across the meadow, crane up and over")
def s02():
    t0, t1 = W_(2), W_(12)
    g, H, ex = MC.overworld(bounds=(-60, -30, 30, 50), mode="day", sun=(25, -80), animals=5, t_anim=(t0, t1))
    h = hero((2, 0, MC.ground_z(H, 2, 0)), yaw=110)
    h.walk(t0, t1, (2, 0, MC.ground_z(H, 2, 0)), (-12, 5, MC.ground_z(H, -12, 5)), rate=2.0)
    cam = Cam(lens=26)
    cam.key(t0, (6, -4, 2.2), (1, 0.5, 1.8), lens=28)
    cam.key(t1, (2, -10, 13), (-14, 6, 1.5), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H7)
    sfx(t0, "wind", 0.4)


@V.shot(3, W_(12), W_(24), "atravessar uma floresta e algumas montanhas: he crosses a ridge, sweeping side cam")
def s03():
    t0, t1 = W_(12), W_(24)
    g, H, ex = MC.overworld(bounds=(-95, 10, -30, 75), mode="day", sun=(30, -60), haze=(70, 220), tufts=False)
    pts = [(-48, 26), (-56, 30), (-63, 36)]
    zs = [MC.ground_z(H, *p) for p in pts]
    h = hero((pts[0][0], pts[0][1], zs[0]), yaw=120)
    tm = (t0, (t0 + t1) / 2, t1)
    for i in range(2):
        h.walk(tm[i], tm[i + 1], (*pts[i], zs[i]), (*pts[i + 1], zs[i + 1]), rate=2.0)
    cam = Cam(lens=28)
    cam.key(t0, (pts[0][0] + 8, pts[0][1] - 10, zs[0] + 6), (pts[0][0], pts[0][1], zs[0] + 1), lens=26)
    cam.key(t1, (pts[2][0] + 14, pts[2][1] - 12, zs[2] + 9), (pts[2][0] - 6, pts[2][1] + 4, zs[2]), lens=24, ease="EASE_IN_OUT")
    hud(t0, t1, **H7)
    sfx(t0, "wind", 0.6)


@V.shot(4, W_(24), W_(37), "portal em ruinas: slow reveal orbit of the broken obsidian frame in the grass")
def s04():
    t0, t1 = W_(24), W_(37)
    g, H, ex = portal_world(t0, t1)
    pc = ex["portal"]
    h = hero((pc[0] - 6, pc[1] - 8, ex["z"]), yaw=-30)
    h.walk(t0 + 2, t0 + 6, (pc[0] - 6, pc[1] - 8, ex["z"]), (pc[0] - 2, pc[1] - 4.5, ex["z"]), rate=1.6)
    h.pose(t0 + 6.4, head=(-15, 0, 0))
    cam = Cam(lens=26)
    cam.orbit(t0, t1, (pc[0], pc[1], pc[2] - 0.5), 11, -60, 15, pitch=18, lens=26, steps=5, pitch1=10)
    hud(t0, t1, **H7)
    sfx(t0 + 0.4, "rise", 0.5); sfx(t0 + 1, "wind", 0.4)


@V.shot(5, W_(37), W_(46), "um bau com alguns itens: he crouches at the chest, lid sparkles")
def s05():
    t0, t1 = W_(37), W_(46)
    g, H, ex = portal_world(t0, t1)
    x, y = RP; z = ex["z"]
    cx, cy = x - 2, y - 2
    h = hero((cx + 0.5, cy - 1.4, z), yaw=0)
    h.pose(t0 + 1.0, armR=(-70, 0, 0), head=(20, 0, 0))
    VX.puffs("chestfx", (cx + 0.5, cy + 0.3, z + 1.2), t0 + 1.2, n=10, radius=0.8, life=0.9, size=0.14, color=(1, 0.9, 0.5))
    cam = Cam(lens=30)
    cam.key(t0, (cx + 3.5, cy - 3.5, z + 1.8), (cx + 0.5, cy + 0.2, z + 0.8), lens=30)
    cam.key(t1, (cx + 2.2, cy - 2.4, z + 1.6), (cx + 0.5, cy + 0.4, z + 0.8), lens=36, ease="EASE_IN_OUT")
    hud(t0, t1, **H7)
    sfx(t0 + 1.0, "door", 0.5); sfx(t0 + 1.2, "sparkle", 0.7)


@V.shot(6, W_(46), W_(59), "recursos de ouro: gold blocks and nuggets float out of the chest, spin, xp up")
def s06():
    t0, t1 = W_(46), W_(59)
    g, H, ex = portal_world(t0, t1)
    x, y = RP; z = ex["z"]
    cx, cy = x - 2 + 0.5, y - 2 + 0.5
    for i, (k, dx, dz) in enumerate((("gold_block", -0.7, 1.6), ("gold_block", 0.0, 2.0), ("iron_block", 0.7, 1.6),
                                     ("obsidian", -0.35, 2.6), ("gold_block", 0.35, 2.7))):
        c = VX.cube(f"loot{i}", k, (cx + dx, cy, z + 0.6), size=0.32)
        tt = t0 + 0.6 + i * 0.9
        MC.pop_in(c, tt)
        c.keyframe_insert("location", frame=F(tt))
        c.location = (cx + dx, cy - 0.3, z + dz); c.keyframe_insert("location", frame=F(tt + 0.6))
        c.keyframe_insert("rotation_euler", frame=F(tt))
        c.rotation_euler = (0, 0, 9.0); c.keyframe_insert("rotation_euler", frame=F(t1))
        sfx(tt, "pop", 0.5)
    light("goldL", "POINT", (cx, cy - 1.2, z + 2.5), energy=120, color=(1, 0.85, 0.4), size=0.5)
    cam = Cam(lens=30)
    cam.key(t0, (cx + 0.3, cy - 4.2, z + 1.6), (cx, cy, z + 1.6), lens=30)
    cam.key(t1, (cx - 0.6, cy - 3.4, z + 2.1), (cx, cy, z + 2.0), lens=34)
    hud(t0, t1, hearts=10, food=9, armor=8, xp=0.3, xp1=0.9, level=4)
    sfx(t0 + 0.5, "sparkle", 0.8); sfx(t0 + 4.5, "coin", 0.6)


@V.shot(7, W_(59), W_(63), "Aquilo despertou minha curiosidade: low angle, he looks up at the frame")
def s07():
    t0, t1 = W_(59), W_(63)
    g, H, ex = portal_world(t0, t1)
    pc = ex["portal"]
    h = hero((pc[0], pc[1] - 3.0, ex["z"]), yaw=0, tool=None)
    h.pose(t0, head=(-25, 0, 0)); h.pose(t1, head=(-30, 0, 8))
    cam = Cam(lens=24)
    cam.key(t0, (pc[0] + 1.6, pc[1] - 5.5, ex["z"] + 0.5), (pc[0], pc[1], pc[2] + 1.5), lens=22)
    cam.key(t1, (pc[0] + 1.0, pc[1] - 5.0, ex["z"] + 0.4), (pc[0], pc[1], pc[2] + 1.8), lens=24)
    hud(t0, t1, **H7)


@V.shot(8, W_(63), W_(74), "outras dimensoes: camera pushes through the frame, purple shimmer, flash")
def s08():
    t0, t1 = W_(63), W_(74)
    g, H, ex = portal_world(t0, t1, mode="dusk", sun=(10, -60))
    pc = ex["portal"]
    light("pglow", "POINT", (pc[0], pc[1] - 0.5, pc[2]), energy=10, color=(0.6, 0.2, 1.0), size=1.5)
    L = bpy.data.lights["pglow"]
    for tt, e in ((t0, 10), (t1 - 2, 300), (t1 - 0.3, 2500)):
        L.energy = e; L.keyframe_insert("energy", frame=F(tt))
    VX.puffs("ppurple", (pc[0], pc[1], pc[2]), t1 - 3.5, n=18, radius=1.6, life=2.5, size=0.12, color=(0.7, 0.3, 1.0))
    cam = Cam(lens=26)
    cam.key(t0, (pc[0], pc[1] - 10, pc[2] + 0.6), (pc[0], pc[1], pc[2]), lens=26)
    cam.key(t1, (pc[0], pc[1] - 0.6, pc[2]), (pc[0], pc[1] + 5, pc[2]), lens=18, ease="EASE_IN")
    MC.white_flash(cam, t1 - 0.3, peak=30, dur=0.3)
    hud(t0, t1, **H7)
    sfx(t0 + 1, "rise", 0.6); sfx(t1 - 0.35, "teleport", 0.8)


@V.shot(9, W_(74), W_(83), "algo muito maior: a red glimpse of the Nether, lava sea and netherrack cliffs")
def s09():
    t0, t1 = W_(74), W_(83)
    g = VX.Grid()
    MC.nether_land(g, bounds=(-40, -40, 40, 40))
    VX.build(g, "nether")
    VX.sky("nether", 30, 0, haze=(30, 120))
    light("nfill", "AREA", (0, 0, 40), energy=8000, color=(1, 0.45, 0.25), size=60)
    cam = Cam(lens=22)
    cam.key(t0, (-20, -30, 26), (10, 10, 4), lens=22)
    cam.key(t1, (-12, -24, 22), (14, 14, 4), lens=24)
    MC.fade(t1 - 0.8, t1, 0.0, -6)
    sfx(t0, "wind", 0.7); sfx(t0 + 2, "hiss", 0.3)


@V.shot(10, W_(83), W_(95), "nao tinha equipamentos suficientes: he steps back from the portal, looks at his iron gear")
def s10():
    t0, t1 = W_(83), W_(95)
    g, H, ex = portal_world(t0, t1, mode="dusk", sun=(12, -60))
    pc = ex["portal"]
    h = hero((pc[0], pc[1] - 3.0, ex["z"]), yaw=0)
    h.walk(t0 + 0.5, t0 + 2.5, (pc[0], pc[1] - 3.0, ex["z"]), (pc[0], pc[1] - 5.0, ex["z"]), rate=1.2, face=False)
    h.pose(t0 + 3, armR=(-60, 0, 20), head=(25, 0, -15)); h.pose(t0 + 6, armR=(-20, 0, 0), head=(5, 0, 10))
    cam = Cam(lens=30)
    cam.key(t0, (pc[0] + 3, pc[1] - 8.5, ex["z"] + 1.6), (pc[0], pc[1] - 3.5, ex["z"] + 1.4), lens=30)
    cam.key(t1, (pc[0] + 1.5, pc[1] - 8.0, ex["z"] + 1.5), (pc[0], pc[1] - 5, ex["z"] + 1.6), lens=36)
    hud(t0, t1, **H7)


@V.shot(11, W_(95), W_(103), "voltei para casa: he walks away at sunset, the portal behind him")
def s11():
    t0, t1 = W_(95), W_(103)
    g, H, ex = portal_world(t0, t1, mode="dusk", sun=(6, 60))
    pc = ex["portal"]
    p0, p1 = (pc[0] + 1, pc[1] - 5), (pc[0] + 12, pc[1] - 12)
    h = hero((*p0, MC.ground_z(H, *p0)), yaw=-120)
    h.walk(t0, t1, (*p0, MC.ground_z(H, *p0)), (*p1, MC.ground_z(H, *p1)), rate=1.8)
    cam = Cam(lens=28)
    cam.key(t0, (pc[0] - 4, pc[1] - 3, ex["z"] + 3), (pc[0] + 3, pc[1] - 7, ex["z"] + 1), lens=26)
    cam.key(t1, (pc[0] - 5, pc[1] - 4, ex["z"] + 4), (pc[0] + 9, pc[1] - 11, ex["z"] + 1), lens=30)
    hud(t0, t1, **H7)
    sfx(t0, "wind", 0.4)


@V.shot(12, W_(103), W_(109), "Minha proxima missao seria encontrar diamantes: a diamond ore block glints in the dark")
def s12():
    t0, t1 = W_(103), W_(109)
    g, fl = corridor(t0, t1, 31, ores=[((2, 6, 1), "diamond_ore"), ((2, 6, 2), "diamond_ore")], torches=[(-0.6, 4.5, 1.2)],
                     fill=(0, 5, 3.4), fill_e=90)
    VX.build(g, "cave")
    VX.puffs("dglint", (1.9, 6.5, 1.8), t0 + 0.8, n=10, radius=0.9, life=1.2, size=0.12, color=(0.6, 1, 1))
    light("dl", "POINT", (1.2, 6.5, 1.8), energy=40, color=(0.4, 1, 0.95), size=0.3)
    cam = Cam(lens=30)
    cam.key(t0, (-0.4, 2.5, 2.2), (2, 6.5, 1.8), lens=26)
    cam.key(t1, (0.6, 5.0, 2.0), (2, 6.5, 1.9), lens=40, ease="EASE_IN_OUT")
    sfx(t0 + 0.8, "sparkle", 0.9); sfx(t0 + 0.2, "ding", 0.4)


# ----------------------------------------------------------------------------------------------- DIA 8
@V.shot(13, W_(109), W_(111), "DIA 8 title over the stone hills")
def s13():
    t0, t1 = W_(109), W_(111)
    g, H, ex = hole_world(t0, t1, mode="dawn", sun=(10, -60))
    hx, hy = HOLE
    cam = Cam(lens=24)
    cam.key(t0, (hx + 30, hy - 30, 18), (hx, hy, 0), lens=24)
    cam.key(t1, (hx + 27, hy - 27, 16), (hx, hy, 0), lens=24)
    title(t0, t1, "DIA 8")


@V.shot(14, W_(111), W_(129), "procurando uma caverna profunda... diamantes e obsidiana: walking the hills, he scans the land")
def s14():
    t0, t1 = W_(111), W_(129)
    g, H, ex = MC.overworld(bounds=(-100, -10, -10, 85), mode="day", sun=(30, -110), haze=(80, 260), tufts=False)
    pts = [(-30, 20), (-40, 28), (-48, 32)]
    zs = [MC.ground_z(H, *p) for p in pts]
    h = hero((*pts[0], zs[0]), yaw=130, tool="pick", tier="iron")
    tm = (t0, (t0 + t1) / 2, t1)
    for i in range(2):
        h.walk(tm[i], tm[i + 1], (*pts[i], zs[i]), (*pts[i + 1], zs[i + 1]), rate=1.9)
    h.pose(tm[1], head=(0, 0, 40)); h.pose(tm[1] + 2, head=(0, 0, -40)); h.pose(t1, head=(0, 0, 0))
    cam = Cam(lens=28)
    cam.key(t0, (pts[0][0] + 6, pts[0][1] - 7, zs[0] + 3), (pts[0][0], pts[0][1], zs[0] + 1.5), lens=28)
    cam.key(tm[1], (pts[1][0] + 7, pts[1][1] - 6, zs[1] + 3.5), (pts[1][0], pts[1][1], zs[1] + 1.5), lens=28, interp="LINEAR")
    cam.key(t1, (pts[2][0] + 6, pts[2][1] - 10, zs[2] + 8), (pts[2][0] - 10, pts[2][1] + 10, zs[2] + 4), lens=24)
    hud(t0, t1, **H8)
    sfx(t0, "wind", 0.5)


@V.shot(15, W_(129), W_(139), "uma enorme abertura no chao: drone rises over the edge and looks straight down the pit")
def s15():
    t0, t1 = W_(129), W_(139)
    g, H, ex = hole_world(t0, t1)
    hx, hy = HOLE
    h = hero((hx - 0.5, hy - 9.5, 1), yaw=0, tool="pick")
    h.walk(t0, t0 + 2.4, (hx - 0.5, hy - 13, 1), (hx - 0.5, hy - 8.6, 1), rate=1.8)
    h.pose(t0 + 2.6, head=(35, 0, 0))
    light("pitL", "POINT", (hx, hy, -20), energy=3000, color=(1, 0.45, 0.15), size=3)
    cam = Cam(lens=24)
    cam.key(t0, (hx - 0.5, hy - 17, 3), (hx - 0.5, hy - 8, 1.5), lens=26)
    cam.key(t0 + 3, (hx - 0.5, hy - 14, 6), (hx, hy - 4, -2), lens=24)
    cam.key(t1, (hx + 0.5, hy - 3, 18), (hx, hy, -18), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H8)
    sfx(t0 + 3, "wind", 0.7)


@V.shot(16, W_(139), W_(147), "Desci cuidadosamente e comecei a iluminar: a stair tunnel lit torch by torch")
def s16():
    t0, t1 = W_(139), W_(147)
    tor = [(-0.7, y + 0.5, -(y // 3) + 2.2) for y in range(3, 28, 5)]
    g, fl = corridor(t0, t1, 33, L=30, drop=1, fill=(0, 10, 0), fill_e=60)
    VX.build(g, "cave")
    n = len(tor)
    for i, p in enumerate(tor):
        tc = VX.torch(f"st{i}", p, energy=110)
        tt = t0 + 0.4 + i * (t1 - t0 - 1) / n
        MC.pop_in(tc, tt)
        L = bpy.data.lights[f"st{i}_L"]
        L.energy = 0; L.keyframe_insert("energy", frame=F(tt) - 1)
        L.energy = 110; L.keyframe_insert("energy", frame=F(tt))
        sfx(tt, "place", 0.5)
    h = hero((0.5, 1, fl(1) + 1), yaw=180, tool="pick")
    h.walk(t0, t1, (0.5, 1, fl(1) + 1), (0.5, 24, fl(24) + 1), rate=1.6)
    cam = Cam(lens=24)
    for k in range(4):
        t = t0 + (t1 - t0) * k / 3
        y = 1 + 23 * k / 3
        cam.key(t, (0.6, y - 4.5, fl(y - 4.5) + 3.0), (0.5, y + 3, fl(y) + 1.2), lens=24, interp="LINEAR" if 0 < k < 3 else "BEZIER")
    hud(t0, t1, **H8)


@V.shot(17, W_(147), W_(151), "A caverna era gigantesca: huge reveal, tiny hero on a ledge")
def s17():
    t0, t1 = W_(147), W_(151)
    g, floor, spots = cavern_set()
    VX.build(g, "cave")
    cave_lit(spots, floor, energy=0.5, fill=300)
    fz = lambda x, y: floor.get((x, y), 0) + 1
    h = hero((-16, -8, fz(-16, -8)), yaw=-60, tool="pick")
    VX.torch("lt0", (-15, -9.5, fz(-15, -9) + 0.3), energy=120)
    cam = Cam(lens=20)
    cam.key(t0, (-19, -11, fz(-19, -11) + 2.0), (-14, -6, fz(-14, -6) + 1.5), lens=24)
    cam.key(t1, (-18, -10, fz(-18, -10) + 5), (8, 6, 3), lens=18, ease="EASE_IN_OUT")
    hud(t0, t1, **H8)
    sfx(t0, "wind", 0.7)


@V.shot(18, W_(151), W_(162), "cachoeiras, lava, minerios: slow pan across the waterfall, lava pool and ores")
def s18():
    t0, t1 = W_(151), W_(162)
    g, floor, spots = cavern_set()
    VX.build(g, "cave")
    cave_lit(spots, floor, energy=0.5, fill=300)
    fz = lambda x, y: floor.get((x, y), 0) + 1
    fall = spots["fall"] or (-16, 13, 3)
    lava = spots["lava"][len(spots["lava"]) // 2] if spots["lava"] else (10, -5, 1)
    cam = Cam(lens=24)
    cam.key(t0, (fall[0] + 9, fall[1] - 9, fall[2] + 4), (fall[0], fall[1], fall[2] + 4), lens=26)
    cam.key(t1, (lava[0] - 9, lava[1] - 8, lava[2] + 5), (lava[0], lava[1], lava[2]), lens=24, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.5); sfx(t0 + 1, "splat", 0.2)


@V.shot(19, W_(162), W_(173), "finalmente encontrei meus primeiros diamantes: he spots them, close-up glint")
def s19():
    t0, t1 = W_(162), W_(173)
    ores = [((2, 7, 1), "diamond_ore"), ((2, 7, 2), "diamond_ore"), ((2, 8, 1), "diamond_ore")]
    g, fl = corridor(t0, t1, 35, ores=ores, torches=[(-0.6, 5.5, 1.2)], fill=(0, 6, 3.4), fill_e=120)
    VX.build(g, "cave")
    h = hero((0.5, 2, 1), yaw=180, tool="pick")
    h.walk(t0, t0 + 2.2, (0.5, 2, 1), (0.6, 6.4, 1), rate=1.6)
    h.at(t0 + 2.6, yaw=180); h.at(t0 + 3.2, yaw=-90)
    h.pose(t0 + 3.4, head=(5, 0, 0)); h.pose(t0 + 4.2, armR=(-80, 0, 0))
    VX.puffs("dglint", (1.9, 7.5, 1.8), t0 + 3.3, n=12, radius=1.0, life=1.2, size=0.12, color=(0.6, 1, 1))
    light("dl", "POINT", (1.2, 7.5, 1.8), energy=50, color=(0.4, 1, 0.95), size=0.3)
    cam = Cam(lens=28)
    cam.key(t0, (-0.5, 10.5, 2.4), (0.5, 4, 1.8), lens=28)
    cam.key(t0 + 3.2, (-0.6, 9.8, 2.4), (1.0, 6.5, 1.8), lens=30)
    cam.key(t1, (-0.2, 9.0, 2.0), (2.0, 7.6, 1.6), lens=40, ease="EASE_IN_OUT")
    hud(t0, t1, **H8)
    sfx(t0 + 3.3, "sparkle", 1.0); sfx(t0 + 3.4, "gasp", 0.4)


@V.shot(20, W_(173), W_(183), "Comecei a minerar, mas ouvi um barulho: POV mining diamond, then hiss and the view whips round")
def s20():
    t0, t1 = W_(173), W_(183)
    ores = [((2, 7, 1), "diamond_ore"), ((2, 7, 2), "diamond_ore"), ((2, 8, 1), "diamond_ore")]
    g, fl = corridor(t0, t1, 35, ores=ores, torches=[(-0.6, 5.5, 1.2)], fill=(0, 6, 3.4), fill_e=120)
    th = t0 + 4.6
    MC.mine_block("dia0", g, (2, 7, 2), t0 + 0.3, t0 + 2.2)
    VX.build(g, "cave")
    c = VX.Mob("cr", "creeper", (0.5, 4.8, 1), yaw=0)
    eye = Vector((0.4, 7.0, 1 + EYE))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (2.5, 7.5, 2.4), lens=24)
    cam.key(t0 + 2.4, tuple(eye), (2.5, 7.5, 1.5), lens=24)
    cam.key(th, tuple(eye), (2.5, 7.5, 1.6), lens=24)
    cam.key(th + 0.45, tuple(eye), (0.4, 2, 1.8), lens=24, ease="EASE_IN_OUT")
    cam.key(t1, tuple(eye), (0.45, 2, 1.9), lens=28)
    pov(cam, t0, t0 + 2.3, tier="iron")
    c.fuse(th - 0.3, t1, pulses=6)
    hud(t0, t1, cross=True, **H8)
    sfx(th - 0.4, "hiss", 0.9); sfx(th + 0.4, "gasp", 0.6)


@V.shot(21, W_(183), W_(193), "um Creeper encostado nas minhas costas: creeper face fills the frame, swelling, flashing")
def s21():
    t0, t1 = W_(183), W_(193)
    g, fl = corridor(t0, t1, 35, torches=[(-0.6, 5.5, 1.2)], fill=(0, 6, 3.4), fill_e=120)
    VX.build(g, "cave")
    c = VX.Mob("cr", "creeper", (0.5, 4.8, 1), yaw=0)
    c.fuse(t0, t1, pulses=10)
    h = hero((1.0, 6.8, 1), yaw=0, tool="pick")
    h.walk(t0 + 2, t1, (1.0, 6.8, 1), (1.0, 9.0, 1), rate=1.4, face=False)
    cam = Cam(lens=30)
    cam.key(t0, (-0.6, 8.8, 2.0), (0.5, 4.8, 1.7), lens=30)
    cam.key(t1, (-0.5, 7.6, 1.9), (0.5, 4.8, 1.8), lens=44, ease="EASE_IN")
    MC.shake(cam, t0 + 2, t1, amp=0.01, decay=False)
    hud(t0, t1, cross=True, **H8)


@V.shot(22, W_(193), W_(205), "A explosao destruiu o caminho, quase na lava: boom, he flies back to the lava edge")
def s22():
    t0, t1 = W_(193), W_(205)
    g, floor, spots = cavern_set(seed=23, size=(40, 30, 16))
    fz = lambda x, y: floor.get((x, y), 0) + 1
    lv = spots["lava"][0] if spots["lava"] else (7, -3, 0)
    hx, hy = lv[0] - 5, lv[1]
    tb = t0 + 0.4
    cells = [(hx - 3 + dx, hy + dy, fz(hx - 3 + dx, hy + dy) - 1) for dx in range(-1, 2) for dy in range(-1, 2)]
    loose = MC.blast(g, [c for c in cells if g[c]], tb, (hx - 3, hy, fz(hx - 3, hy)), seed=4)
    VX.build(g, "cave")
    cave_lit(spots, floor, energy=0.7, fill=500)
    c = VX.Mob("cr", "creeper", (hx - 3, hy, fz(hx - 3, hy)), yaw=-90)
    c.fuse(t0 - 0.6, tb, pulses=2)
    c.vanish(tb)
    MC.explosion("ex", (hx - 3, hy, fz(hx - 3, hy) + 0.8), tb)
    h = hero((hx - 1.6, hy, fz(int(hx - 1.6), hy)), yaw=-90, tool="pick")
    h.hurt(tb)
    h.at(tb, loc=(hx - 1.6, hy, fz(int(hx - 1.6), hy)))
    h.at(tb + 0.5, loc=(hx + 1.5, hy, fz(int(hx + 1.5), hy) + 1.0))
    h.at(tb + 0.9, loc=(hx + 3.2, hy, fz(int(hx + 3.2), hy)))
    h.rot(tb, "body", 0); h.rot(tb + 0.5, "body", 25); h.rot(tb + 1.2, "body", 0)
    h.pose(tb + 2.0, head=(25, 0, 30)); h.pose(tb + 4.0, head=(10, 0, 0))
    cam = Cam(lens=24)
    cam.key(t0, (hx + 1, hy - 7, fz(hx, hy) + 2.5), (hx - 2, hy, fz(hx, hy) + 1), lens=24)
    cam.key(tb + 1.2, (hx + 2, hy - 6.5, fz(hx, hy) + 2.6), (hx + 3, hy, fz(hx, hy) + 0.8), lens=26)
    cam.key(t1, (hx + 2.4, hy - 4.2, fz(int(hx + 3.2), hy) + 1.9), (hx + 3.6, hy, fz(int(hx + 3.2), hy) + 0.9), lens=26, ease="EASE_IN_OUT")
    MC.shake(cam, tb, tb + 0.8, amp=0.06)
    MC.white_flash(cam, tb, peak=40, dur=0.25)
    hud(t0, tb, **H8)
    hud(tb, t1, hearts=10, hearts1=3, food=8, armor=8, xp=0.5, level=5, hurt_at=tb)
    sfx(tb, "boom", 1.0)


@V.shot(23, W_(205), W_(210), "Consegui escapar por muito pouco: he scrambles away along the tunnel, running cam")
def s23():
    t0, t1 = W_(205), W_(210)
    g, fl = corridor(t0, t1, 37, L=30, torches=[(-0.6, 6.5, 1.2), (0.6, 18.5, 1.2)], fill=(0, 12, 3.4), fill_e=140)
    VX.build(g, "cave")
    h = hero((0.5, 22, 1), yaw=0, tool="pick")
    h.walk(t0, t1, (0.5, 22, 1), (0.5, 4, 1), rate=3.6, swing=50)
    cam = Cam(lens=24)
    cam.key(t0, (0.5, 18, 2.4), (0.5, 22, 1.8), lens=24)
    cam.key(t1, (0.5, 0.5, 2.4), (0.5, 4, 1.8), lens=24)
    MC.bob(cam, t0, t1, amp=0.03)
    hud(t0, t1, hearts=3, food=7, armor=8, xp=0.5, level=5)
    for k in range(4):
        sfx(t0 + 0.3 + k * 1.1, "footsteps", 0.35)


@V.shot(24, W_(210), W_(223), "um verdadeiro pesadelo: he sits against the wall, red eyes appear in the dark")
def s24():
    t0, t1 = W_(210), W_(223)
    g, fl = corridor(t0, t1, 39, L=30, torches=[(-0.6, 3.5, 1.2)], fill=(0, 4, 3.2), fill_e=40)
    VX.build(g, "cave")
    h = hero((0.6, 3.2, 1), yaw=180, tool="pick")
    h.pose(t0, legR=(-80, 0, 0), legL=(-80, 0, 0), head=(15, 0, 0))
    h.at(t0, loc=(0.6, 3.2, 0.45))
    for i, (x, y) in enumerate(((0.3, 16), (-0.4, 21), (0.6, 25))):
        e = light(f"eyes{i}", "POINT", (x, y, 1.4 + 0.3 * i), energy=0, color=(1, 0.05, 0.05), size=0.08)
        L = bpy.data.lights[f"eyes{i}"]
        tt = t0 + 3 + i * 2.5
        L.energy = 0; L.keyframe_insert("energy", frame=F(tt))
        L.energy = 6; L.keyframe_insert("energy", frame=F(tt + 0.4))
        sfx(tt, "zombie" if i % 2 == 0 else "hiss", 0.4)
    cam = Cam(lens=26)
    cam.key(t0, (0.4, -1.5, 2.2), (0.5, 6, 1.4), lens=26)
    cam.key(t1, (0.5, 0.2, 2.0), (0.5, 12, 1.4), lens=30, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=3, food=6, armor=8, xp=0.5, level=5)
    MC.fade(t1 - 0.8, t1)


# ----------------------------------------------------------------------------------------------- DIA 9
@V.shot(25, W_(223), W_(225), "DIA 9 title: the pit in the morning")
def s25():
    t0, t1 = W_(223), W_(225)
    g, H, ex = hole_world(t0, t1, mode="dawn", sun=(10, -50))
    hx, hy = HOLE
    cam = Cam(lens=24)
    cam.key(t0, (hx - 18, hy - 18, 14), (hx, hy, -4), lens=24)
    cam.key(t1, (hx - 16, hy - 16, 12), (hx, hy, -4), lens=24)
    title(t0, t1, "DIA 9")


@V.shot(26, W_(225), W_(234), "nao queria sair sem os diamantes: on the rim, he clenches his pick, looks down")
def s26():
    t0, t1 = W_(225), W_(234)
    g, H, ex = hole_world(t0, t1, mode="day", sun=(25, -50))
    hx, hy = HOLE
    h = hero((hx - 0.5, hy - 8.6, 1), yaw=0, tool="pick")
    h.pose(t0, head=(30, 0, 0)); h.pose(t0 + 3, armR=(-60, 0, 0), head=(20, 0, 0)); h.pose(t1, armR=(-80, 0, 0), head=(25, 0, 0))
    cam = Cam(lens=28)
    cam.key(t0, (hx + 4, hy - 12, 2.6), (hx - 0.5, hy - 8.6, 1.8), lens=28)
    cam.key(t1, (hx + 2.5, hy - 11.5, 2.2), (hx - 0.5, hy - 8.6, 2.0), lens=34)
    light("pitL", "POINT", (hx, hy, -20), energy=3000, color=(1, 0.45, 0.15), size=3)
    hud(t0, t1, hearts=10, food=9, armor=8, xp=0.5, level=5)


@V.shot(27, W_(234), W_(244), "voltei mais preparado: torches, bread, gear pop in around him (inventory moment)")
def s27():
    t0, t1 = W_(234), W_(244)
    g, H, ex = hole_world(t0, t1, mode="day", sun=(25, -50))
    hx, hy = HOLE
    p = (hx + 5, hy - 13, 1)
    h = hero(p, yaw=0, tool="pick")
    kit = [("torch", None), ("hay", "hay"), ("iron_block", "iron_block"), ("torch", None), ("hay", "hay"), ("diamond_block", None)]
    for i, (k, b) in enumerate(kit):
        a = math.radians(-60 + i * 30)
        loc = (p[0] + 1.6 * math.sin(a), p[1] - 1.6 * math.cos(a), 2.6 + 0.25 * (i % 2))
        if k == "torch":
            ob = VX.torch(f"kt{i}", loc, light=False)
        elif b:
            ob = VX.cube(f"kb{i}", b, loc, size=0.35)
        else:
            continue
        tt = t0 + 0.6 + i * 0.8
        MC.pop_in(ob, tt)
        ob.keyframe_insert("rotation_euler", frame=F(tt)); ob.rotation_euler = (0, 0, 4); ob.keyframe_insert("rotation_euler", frame=F(t1))
        sfx(tt, "pop", 0.5)
    h.pose(t0 + 0.4, armR=(-30, 0, 0)); h.pose(t1 - 1, armR=(-150, 0, 10), head=(-10, 0, 0))
    cam = Cam(lens=28)
    cam.orbit(t0, t1, (p[0], p[1], 1.8), 5.5, -25, 35, pitch=22, lens=28, steps=4, pitch1=16)
    hud(t0, t1, hearts=10, food=10, armor=8, xp=0.5, level=5)
    sfx(t1 - 1, "sparkle", 0.6)


@V.shot(28, W_(244), W_(254), "consegui coletar todos os diamantes: POV mining the diamond vein, drops fly to him")
def s28():
    t0, t1 = W_(244), W_(254)
    cells = [(2, 7, 1), (2, 8, 1), (2, 7, 2), (2, 8, 2), (2, 9, 1)]
    g, fl = corridor(t0, t1, 41, ores=[(c, "diamond_ore") for c in cells], torches=[(-0.6, 5.5, 1.2), (0.6, 9.5, 1.2)],
                     fill=(0, 7, 3.4), fill_e=150)
    dt = (t1 - t0 - 0.3) / len(cells)
    for k, p in enumerate(cells):
        MC.mine_block(f"dm{k}", g, p, t0 + 0.15 + k * dt, t0 + 0.15 + (k + 0.75) * dt)
    VX.build(g, "cave")
    eye = Vector((0.0, 7.8, 1 + EYE))
    cam = Cam(lens=24)
    for k, p in enumerate(cells):
        cam.key(t0 + k * dt + 0.1, tuple(eye), (p[0] + 0.5, p[1] + 0.5, p[2] + 0.5), lens=24)
    cam.key(t1, tuple(eye), (2.5, 8.0, 1.6), lens=24)
    pov(cam, t0, t1, tier="iron", step=0.2)
    hud(t0, t1, cross=True, hearts=10, food=10, armor=8, xp=0.5, xp1=0.95, level=5)
    sfx(t1 - 0.4, "coin", 0.6)


@V.shot(29, W_(254), W_(268), "uma regiao ainda mais profunda, lava e outros minerios: deepslate cavern with a lava lake")
def s29():
    t0, t1 = W_(254), W_(268)
    g, floor, spots = cavern_set(seed=29, size=(60, 46, 22), deep=True, water=False)
    VX.build(g, "cave")
    cave_lit(spots, floor, energy=0.9, fill=700)
    fz = lambda x, y: floor.get((x, y), 0) + 1
    h = hero((-14, 4, fz(-14, 4)), yaw=-90, tool="pick", tier="diamond")
    h.walk(t0, t1, (-14, 4, fz(-14, 4)), (-6, 2, fz(-6, 2)), rate=1.6)
    cam = Cam(lens=22)
    cam.key(t0, (-19, 8, fz(-19, 8) + 3.5), (-10, 2, fz(-10, 2) + 1), lens=24)
    cam.key(t1, (-12, -6, fz(-12, -6) + 4.5), (4, 2, 1), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=10, food=9, armor=8, xp=0.95, level=5)
    sfx(t0, "wind", 0.5); sfx(t0 + 3, "hiss", 0.2)


@V.shot(30, W_(268), W_(281), "minha primeira picareta de diamante: crafting table, flash, he lifts the diamond pickaxe")
def s30():
    t0, t1 = W_(268), W_(281)
    g, H, ex = MC.overworld(bounds=(-30, -30, 30, 30), mode="day", sun=(25, -50), tree_density=0.01)
    ct = VX.cube("ctable", "crafting", (1.5, 2.5, 1.5))
    for i in range(3):
        d = VX.cube(f"dgem{i}", "diamond_block", (1.2 + i * 0.3, 2.5, 2.25), size=0.18)
        MC.pop_in(d, t0 + 0.5 + i * 0.5); sfx(t0 + 0.5 + i * 0.5, "clink", 0.6)
        d.hide_render = False; d.keyframe_insert("hide_render", frame=F(t0 + 3.2) - 1)
        d.hide_render = True; d.keyframe_insert("hide_render", frame=F(t0 + 3.2))
    h = hero((0.5, 0.5, 1), yaw=-20, tool=None)
    pk = VX.item("pick_d", "pick", tier="diamond")
    h.hold(pk)
    pk.hide_render = True; pk.keyframe_insert("hide_render", frame=F(t0 + 3.2) - 1)
    pk.hide_render = False; pk.keyframe_insert("hide_render", frame=F(t0 + 3.2))
    h.pose(t0, armR=(-30, 0, 0)); h.pose(t0 + 3.2, armR=(-60, 0, 0)); h.pose(t0 + 3.8, armR=(-170, 0, 10), head=(-15, 0, 0))
    VX.puffs("dspark", (0.3, 0.2, 3.2), t0 + 3.3, n=14, radius=1.0, life=0.9, size=0.16, color=(0.6, 1, 1))
    cam = Cam(lens=28)
    cam.key(t0, (1.5, -2.8, 2.6), (1.5, 2.5, 1.8), lens=30)
    cam.key(t0 + 3.0, (0.8, -2.6, 2.4), (1.0, 1.5, 2.0), lens=30)
    cam.orbit(t0 + 3.2, t1, (0.5, 0.5, 2.0), 4.2, 10, 120, pitch=-6, lens=26, steps=4, pitch1=8)
    hud(t0, t1, hearts=10, food=9, armor=8, xp=0.95, level=5)
    sfx(t0 + 3.2, "sparkle", 1.0); sfx(t0 + 3.25, "rise", 0.5)


@V.shot(31, W_(281), W_(297), "conseguir obsidiana: water meets lava, obsidian forms, he mines it with the diamond pick")
def s31():
    t0, t1 = W_(281), W_(297)
    g, fl = corridor(t0, t1, 43, L=20, fill=(0, 8, 3.4), fill_e=150)
    for x in range(-1, 2):
        for y in range(8, 12):
            g[x, y, 0] = "obsidian"
    for x in range(-1, 2):
        for y in range(8, 12):
            g[x, y, -1] = "lava"
    VX.build(g, "cave")
    obs = [(x, y, 0) for x in range(-1, 2) for y in (8, 9)]
    for i, p in enumerate(obs):
        pass
    eye = Vector((0.5, 6.0, 1 + EYE))
    cam = Cam(lens=24)
    cam.key(t0, tuple(eye), (0.5, 9.5, 0.2), lens=24)
    cam.key(t1, tuple(eye), (0.5, 9.0, 0.0), lens=24)
    light("lavaUp", "POINT", (0.5, 10, 0.8), energy=200, color=(1, 0.45, 0.15), size=1)
    pov(cam, t0 + 1, t1, tier="diamond", step=0.25)
    for k in range(4):
        tt = t0 + 2 + k * 3.2
        VX.debris(f"obd{k}", (0.5 + (k % 3) - 1, 8.5 + k % 2, 0.6), "obsidian", n=8, t=tt, speed=2, up=2.5, size=0.12, seed=k)
        sfx(tt, "place", 0.7)
    hud(t0, t1, cross=True, hearts=10, food=9, armor=8, xp=0.1, level=6)


@V.shot(32, W_(297), W_(307), "comecando a ficar poderoso: hero pose on a hill at sunset, diamond pick raised, low angle")
def s32():
    t0, t1 = W_(297), W_(307)
    g, H, ex = MC.overworld(bounds=(-40, -40, 40, 40), mode="dusk", sun=(8, -80))
    h = hero((0.5, 0.5, 1), yaw=60, tool="pick", tier="diamond")
    h.pose(t0, armR=(-40, 0, 0)); h.pose(t0 + 1.2, armR=(-170, 0, 15), head=(-15, 0, 0)); h.pose(t1, armR=(-165, 0, 10), head=(-10, 0, 10))
    VX.puffs("pw", (0.3, 0.5, 3.5), t0 + 1.2, n=10, radius=0.8, life=0.8, size=0.14, color=(0.6, 1, 1))
    cam = Cam(lens=22)
    cam.orbit(t0, t1, (0.5, 0.5, 1.6), 3.8, 210, 260, pitch=2, lens=22, steps=3, pitch1=8)
    hud(t0, t1, hearts=10, food=9, armor=8, xp=0.15, level=6)
    sfx(t0 + 1.2, "sparkle", 0.8)


# ----------------------------------------------------------------------------------------------- DIA 10
@V.shot(33, W_(307), W_(309), "DIA 10 title over the meadow at sunrise")
def s33():
    t0, t1 = W_(307), W_(309)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="dawn", sun=(8, -70), animals=4, t_anim=(t0, t1))
    cam = Cam(lens=24)
    cam.key(t0, (-20, -30, 16), (5, 5, 2), lens=24)
    cam.key(t1, (-17, -27, 14), (5, 5, 2), lens=24)
    title(t0, t1, "DIA 10")


@V.shot(34, W_(309), W_(318), "Dez dias haviam passado: day-night time-lapse, sun races across, shadows swing")
def s34():
    t0, t1 = W_(309), W_(318)
    g, H, ex = MC.overworld(bounds=(-45, -40, 50, 50), mode="day", sun=(30, -60))
    sun = ex["sun"]
    for k, (el, az) in enumerate(((80, -100), (50, -70), (20, -10), (50, 40), (80, 80))):
        sun.rotation_euler = (math.radians(el), 0, math.radians(az))
        sun.keyframe_insert("rotation_euler", frame=F(t0 + (t1 - t0) * k / 4))
    h = hero((0.5, 0.5, 1), yaw=20, tool="sword")
    cam = Cam(lens=24)
    cam.key(t0, (-8, -9, 4), (0.5, 0.5, 1.5), lens=24)
    cam.key(t1, (-9, -7, 5), (0.5, 0.5, 1.5), lens=24)
    hud(t0, t1, **H10)
    sfx(t0, "rise", 0.4)


@V.shot(35, W_(318), W_(325), "Minha pequena casa estava ficando para tras: the little dirt hut, camera pulls far back")
def s35():
    t0, t1 = W_(318), W_(325)
    sx, sy = MC.SHELTER
    g, H, ex = MC.overworld(bounds=(-40, -35, 45, 50), mode="day", sun=(30, -60), shelter=True)
    cam = Cam(lens=30)
    cam.key(t0, (sx + 2.5, sy - 6, 2.0), (sx + 2.5, sy + 2, 1.6), lens=30)
    cam.key(t1, (sx - 12, sy - 26, 16), (sx + 2.5, sy + 2, 1), lens=26, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.4)


@V.shot(36, W_(325), W_(336), "bastante ferro, diamantes, comida: a storeroom, block piles pop in row by row")
def s36():
    t0, t1 = W_(325), W_(336)
    g = VX.Grid()
    g.fill(-6, -4, 0, 6, 6, 0, "planks")
    g.fill(-6, 6, 1, 6, 6, 5, "planks"); g.fill(-6, -4, 1, -6, 6, 5, "planks"); g.fill(6, -4, 1, 6, 6, 5, "planks")
    cells = []
    for row, k in enumerate(("iron_block", "diamond_block", "gold_block", "hay")):
        for i in range(-4, 5):
            for z in range(1, 3 if row < 2 else 2):
                p = (i, 4 - row * 2, z)
                g[p] = k
                cells.append(p)
    for i in range(-4, 5, 2):
        g[i, 5, 3] = "chest"
    MC.place_blocks("res", g, cells, t0 + 0.4, t1 - 2)
    VX.build(g, "room")
    VX.sky("night", 30, 0, haze=(30, 120))
    VX.torch("rt0", (-5.5, 0, 2.4), energy=120); VX.torch("rt1", (5.5, 0, 2.4), energy=120)
    light("rfill", "AREA", (0, -3, 6), energy=600, color=(1, 0.85, 0.7), size=8)
    h = hero((0.5, -2.5, 1), yaw=180, tool=None)
    h.pose(t0, head=(-10, 0, 0)); h.pose(t1, head=(-10, 0, 20))
    cam = Cam(lens=24)
    cam.key(t0, (0.5, -9, 3.5), (0.5, 2, 1.6), lens=24)
    cam.key(t1, (2.5, -7.5, 3.0), (0, 2.5, 1.6), lens=26)
    hud(t0, t1, **H10)


@V.shot(37, W_(336), W_(345), "transformar minha base em uma fortaleza: top-down, the wall outline marks itself out")
def s37():
    t0, t1 = W_(336), W_(345)
    def ed(g):
        ex_cells = [p for p in g.b if p[2] >= 1 and 10 <= max(abs(p[0]), abs(p[1])) <= 15]
        outline = [p for p in ex_cells if p[2] == 1]
        for p in ex_cells:
            if p[2] > 1:
                g[p] = None
        st["cells"] = sorted(outline, key=lambda p: math.atan2(p[1], p[0]))
    st = {}
    fortress(edit=lambda g: (ed(g), MC.place_blocks("ol", g, st["cells"], t0 + 0.5, t1 - 1.5)))
    h = hero((0.5, -16, 1), yaw=0, tool="pick", tier="diamond")
    cam = Cam(lens=24)
    cam.key(t0, (0.5, -30, 34), (0.5, 0, 0), lens=24)
    cam.key(t1, (0.5, -24, 30), (0.5, 0, 0), lens=26)
    hud(t0, t1, **H10)


@V.shot(38, W_(345), W_(355), "muralhas, torres de observacao e um portao enorme: the walls rise layer by layer, time-lapse")
def s38():
    t0, t1 = W_(345), W_(355)
    layers = {}
    def ed(g):
        for p in list(g.b):
            if p[2] >= 1 and 10 <= max(abs(p[0]), abs(p[1])) <= 15:
                layers.setdefault(p[2], []).append(p)
        for z, ps in layers.items():
            for p in ps:
                layers[z] = ps
    g, info = fortress(edit=ed, torches=False)
    # the static mesh has every wall layer: hide the layers above the current one by covering with per-layer
    # meshes would double; instead rebuild: remove the wall blocks from the static world and add one mesh per layer
    for ob in list(bpy.data.objects):
        if ob.name.startswith("world_"):
            bpy.data.objects.remove(ob)
    zs = sorted(layers)
    rest = [p for p in g.b if not (p[2] >= 1 and 10 <= max(abs(p[0]), abs(p[1])) <= 15)]
    VX.build(g, "base", keys=rest, cull=g.b, ground=True)
    for i, z in enumerate(zs):
        obs = VX.build(g, f"lay{z}", keys=layers[z], cull=g.b)
        tt = t0 + 0.3 + (t1 - t0 - 1.5) * i / len(zs)
        for ob in obs:
            ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(tt) - 1)
            ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(tt))
        sfx(tt, "place", 0.5)
    sun = bpy.data.objects.get("Sun") or None
    cam = Cam(lens=22)
    cam.orbit(t0, t1, (0.5, 0.5, 2), 36, -30, 40, pitch=26, lens=22, steps=5, pitch1=20)
    hud(t0, t1, **H10)
    sfx(t0, "hammer", 0.5)


@V.shot(39, W_(355), W_(369), "iluminei toda a regiao: dusk, torches pop on all around the walls")
def s39():
    t0, t1 = W_(355), W_(369)
    g, info = fortress(mode="dusk", sun=(6, -60), torches=False)
    pts = []
    for k in range(-10, 11, 4):
        pts += [(k + 0.5, -13.5, 3.0), (k + 0.5, 13.5, 3.0), (-13.5, k + 0.5, 3.0), (13.5, k + 0.5, 3.0)]
    pts += [(x, y, 1.2) for x in (-6, 6) for y in (-6, 8)]
    pts += [(-9, -21, 1.2), (8, -24, 1.2), (-2, -31, 1.2), (14, -33, 1.2), (-15, -29, 1.2)]
    pts.sort(key=lambda p: math.atan2(p[1], p[0]))
    for i, p in enumerate(pts):
        tc = VX.torch(f"lt{i}", p, energy=90)
        tt = t0 + 0.4 + (t1 - t0 - 2) * i / len(pts)
        MC.pop_in(tc, tt)
        L = bpy.data.lights[f"lt{i}_L"]
        L.energy = 0; L.keyframe_insert("energy", frame=F(tt) - 1)
        L.energy = 90; L.keyframe_insert("energy", frame=F(tt))
        if i % 3 == 0:
            sfx(tt, "place", 0.35)
    cam = Cam(lens=22)
    cam.key(t0, (-30, -34, 20), (0, 0, 2), lens=22)
    cam.key(t1, (-36, -10, 22), (0, 0, 2), lens=22, ease="EASE_IN_OUT")
    hud(t0, t1, **H10)


@V.shot(40, W_(369), W_(376), "Passei o dia inteiro trabalhando: on the walkway he hammers, sun sweeps (time-lapse)")
def s40():
    t0, t1 = W_(369), W_(376)
    g, info = fortress(mode="day", sun=(40, -60), torches=False)
    sun = bpy.data.objects.get("sun") or bpy.data.objects.get("Sun")
    h = hero((-5, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=0, tool="pick", tier="diamond")
    for k in range(int((t1 - t0) / 0.45)):
        h.swing(t0 + 0.2 + k * 0.45)
    cam = Cam(lens=26)
    cam.key(t0, (-11, MC.GATE_Y + 6, MC.WALK_Z + 3), (-5, MC.GATE_Y + 1.5, MC.WALK_Z + 1), lens=26)
    cam.key(t1, (-1, MC.GATE_Y + 6, MC.WALK_Z + 3), (-5, MC.GATE_Y + 1.5, MC.WALK_Z + 1), lens=26)
    hud(t0, t1, **H10)
    for k in range(5):
        sfx(t0 + 0.3 + k * 1.3, "hammer", 0.4)


@V.shot(41, W_(376), W_(393), "subi em uma das torres para observar: he stands on the corner tower, big rising orbit")
def s41():
    t0, t1 = W_(376), W_(393)
    g, info = fortress(mode="dusk", sun=(12, -70))
    tz = 1 + 10
    h = hero((-12, -12, tz), yaw=200, tool="sword")
    h.pose(t0, head=(0, 0, 0)); h.pose(t1, head=(-5, 0, 20))
    cam = Cam(lens=24)
    cam.orbit(t0, t1, (-12, -12, tz + 1.4), 7, 150, 250, pitch=4, lens=24, steps=6, pitch1=26)
    hud(t0, t1, **H10)
    sfx(t0, "wind", 0.6)


@V.shot(42, W_(393), W_(398), "Foi quando percebi algo preocupante: push on his face, he turns")
def s42():
    t0, t1 = W_(393), W_(398)
    g, info = fortress(mode="dusk", sun=(8, -70))
    tz = 1 + 10
    h = hero((-12, -12, tz), yaw=200, tool="sword")
    h.pose(t0, head=(0, 0, 0)); h.pose(t0 + 1.2, head=(5, 0, -35))
    cam = Cam(lens=30)
    cam.push(t0, t1, (-12, -12, tz + 1.6), 4.0, 2.2, yaw=200, pitch=4, lens=30, lens1=40)
    hud(t0, t1, **H10)
    sfx(t0 + 1.2, "gasp", 0.5)


@V.shot(43, W_(398), W_(412), "muito mais monstros se aproximando: from the tower, a crowd of mobs pours out of the trees")
def s43():
    t0, t1 = W_(398), W_(412)
    g, info = fortress(mode="dusk", sun=(4, -70))
    MC.horde(n=26, y_range=(-52, -26), x_range=(-22, 22), t_walk=(t0, t1 + 4), seed=31,
             kinds=["zombie", "zombie", "skeleton", "zombie", "spider", "creeper"])
    tz = 1 + 10
    h = hero((-12, -12, tz), yaw=200, tool="sword")
    cam = Cam(lens=26)
    cam.key(t0, (-13, -9.5, tz + 2.4), (0, -36, 1), lens=26)
    cam.key(t1, (-12.5, -10.5, tz + 2.2), (2, -32, 1), lens=32, ease="EASE_IN_OUT")
    hud(t0, t1, **H10)
    sfx(t0 + 1, "zombie", 0.7); sfx(t0 + 5, "zombie", 0.6); sfx(t0 + 9, "hiss", 0.4)


# ----------------------------------------------------------------------------------------------- DIA 11
@V.shot(44, W_(412), W_(414), "DIA 11 title: the fortress at night, torches")
def s44():
    t0, t1 = W_(412), W_(414)
    g, info = fortress(mode="night", sun=(30, 60))
    cam = Cam(lens=22)
    cam.key(t0, (-30, -40, 22), (0, -4, 2), lens=22)
    cam.key(t1, (-27, -37, 20), (0, -4, 2), lens=22)
    title(t0, t1, "DIA 11")


@V.shot(45, W_(414), W_(420), "minha fortaleza foi atacada: aerial, the horde reaches the gate wall")
def s45():
    t0, t1 = W_(414), W_(420)
    g, info = fortress(mode="night", sun=(30, 60))
    MC.horde(n=24, t_walk=(t0 - 3, t1 + 2), seed=41)
    MC.ring(n=18, t=(t0 - 2, t1 + 2), seed=13)
    cam = Cam(lens=22)
    cam.key(t0, (-22, -40, 24), (0, -10, 2), lens=22)
    cam.key(t1, (-10, -32, 14), (0, -12, 3), lens=24, ease="EASE_OUT")
    sfx(t0, "zombie", 0.9); sfx(t0 + 0.6, "crowd", 0.3)


@V.shot(46, W_(420), W_(434), "zumbis nas muralhas, esqueletos disparando flechas de longe")
def s46():
    t0, t1 = W_(420), W_(434)
    g, info = fortress(mode="night", sun=(30, 60))
    zs = MC.horde(n=14, y_range=(-24, -15), x_range=(-10, 10), t_walk=(t0 - 2, t0 + 3), seed=43)
    for i, z in enumerate(zs):
        MC.pound(z, t0 + 3, t1, rate=2.5 + 0.2 * (i % 3)) if z.kind == "zombie" else None
    rnd = random.Random(5)
    for i in range(4):
        x, y = -14 + i * 9, -30 - rnd.uniform(0, 4)
        s = VX.Mob(f"ska{i}", "skeleton", (x, y, 1), yaw=rnd.uniform(-10, 10) + 180)
        s.hold(VX.item(f"skb{i}", "bow"))
        s.pose(t0, armR=(-95, 0, 0), armL=(-95, 0, 25))
        for k in range(3):
            ts = t0 + 1 + i * 0.7 + k * 3.1
            MC.arrow(f"ar{i}_{k}", (x, y + 0.6, 2.4), (x * 0.4 + rnd.uniform(-2, 2), MC.GATE_Y - 0.4, rnd.uniform(3, 6)), ts, ts + 0.5,
                     sound=k == 0)
    cam = Cam(lens=26)
    cam.key(t0, (16, -36, 5), (0, -16, 3), lens=26)
    cam.key(t1, (10, -30, 4), (-2, -14, 3.5), lens=28)
    sfx(t0 + 0.3, "zombie", 0.7)


@V.shot(47, W_(434), W_(442), "Precisei subir nas torres e defender: he runs up onto the walkway with a bow")
def s47():
    t0, t1 = W_(434), W_(442)
    g, info = fortress(mode="night", sun=(30, 60))
    MC.horde(n=14, y_range=(-24, -15), x_range=(-10, 10), t_walk=(t0 - 2, t0 + 3), seed=43)
    h = hero((-6, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=90, tool=None)
    h.hold(VX.item("hbow", "bow"))
    h.walk(t0, t0 + 2.6, (-9, MC.GATE_Y + 1.5, MC.WALK_Z), (-3, MC.GATE_Y + 1.5, MC.WALK_Z), rate=3.0)
    h.at(t0 + 3.0, yaw=0)
    h.pose(t0 + 3.4, armR=(-90, 0, 0), armL=(-90, 0, 20))
    cam = Cam(lens=26)
    cam.key(t0, (-11, MC.GATE_Y + 5, MC.WALK_Z + 2.5), (-7, MC.GATE_Y + 1.5, MC.WALK_Z + 1.5), lens=26)
    cam.key(t1, (-1, MC.GATE_Y + 5, MC.WALK_Z + 2.6), (-3, MC.GATE_Y - 4, MC.WALK_Z), lens=26, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=10, food=9, armor=8, xp=0.4, level=8)
    sfx(t0, "footsteps", 0.5)


@V.shot(48, W_(442), W_(448), "No comeco, consegui controlar: his arrows drop zombies, poofs")
def s48():
    t0, t1 = W_(442), W_(448)
    g, info = fortress(mode="night", sun=(30, 60))
    zs = MC.horde(n=10, y_range=(-24, -16), x_range=(-8, 8), t_walk=(t0 - 2, t1), seed=47)
    h = hero((-3, MC.GATE_Y + 1.5, MC.WALK_Z), yaw=0, tool=None)
    h.hold(VX.item("hbow", "bow"))
    h.pose(t0, armR=(-90, 0, 0), armL=(-90, 0, 20))
    for k, z in enumerate(zs[:5]):
        ts = t0 + 0.3 + k * 1.1
        zp = z.root.location
        MC.arrow(f"ha{k}", (-3, MC.GATE_Y + 0.6, MC.WALK_Z + 1.4), (zp.x, zp.y + 1.5, 1.6), ts, ts + 0.3)
        z.hurt(ts + 0.3); z.vanish(ts + 0.6)
        VX.puffs(f"zp{k}", (zp.x, zp.y + 1.5, 1.2), ts + 0.6, n=8, radius=0.8, life=0.6)
        sfx(ts + 0.6, "poof", 0.5)
    cam = Cam(lens=28)
    cam.key(t0, (-1.5, MC.GATE_Y + 3.5, MC.WALK_Z + 2.4), (-4, -20, 1.5), lens=28)
    cam.key(t1, (-1.0, MC.GATE_Y + 3.0, MC.WALK_Z + 2.2), (-2, -20, 1.5), lens=30)
    hud(t0, t1, hearts=10, food=9, armor=8, xp=0.4, xp1=0.8, level=8)


@V.shot(49, W_(448), W_(453), "Mas os monstros continuavam chegando: wide, an endless stream from the forest")
def s49():
    t0, t1 = W_(448), W_(453)
    g, info = fortress(mode="night", sun=(30, 60))
    MC.horde(n=36, y_range=(-60, -20), x_range=(-26, 26), t_walk=(t0 - 1, t1 + 3), seed=49)
    cam = Cam(lens=22)
    cam.key(t0, (24, -10, 14), (0, -36, 1), lens=22)
    cam.key(t1, (26, -16, 12), (-4, -40, 1), lens=22)
    sfx(t0, "zombie", 0.8); sfx(t0 + 1, "crowd", 0.3)


@V.shot(50, W_(453), W_(466), "um grupo no portao danificando a entrada: zombies pound the gate, blocks crack and fall")
def s50():
    t0, t1 = W_(453), W_(466)
    gx = (-1, 1)
    hits = [t0 + 4, t0 + 8]
    loose = []
    def ed(g):
        cells = [(x, MC.GATE_Y, z) for x in range(gx[0], gx[1] + 1) for z in (3, 4)]
        loose.append(MC.blast(g, cells, hits[1], (0.5, MC.GATE_Y - 2, 3), push=3, up=2, seed=7))
        for x in range(gx[0], gx[1] + 1):
            g[x, MC.GATE_Y, 2] = "cracked"
    g, info = fortress(mode="night", sun=(30, 60), edit=ed)
    for i, x in enumerate((-1.2, 0.5, 2.0, -0.2, 1.2)):
        z = VX.Mob(f"gz{i}", "zombie", (x, MC.GATE_Y - 1.0 - (i // 3) * 1.2, 1), yaw=0)
        MC.pound(z, t0, t1, rate=2.6 + 0.15 * i)
    cam = Cam(lens=26)
    cam.key(t0, (6, MC.GATE_Y - 8, 2.2), (0.5, MC.GATE_Y, 2.5), lens=26)
    cam.key(t1, (3, MC.GATE_Y - 6, 1.8), (0.5, MC.GATE_Y, 2.8), lens=32, ease="EASE_IN_OUT")
    for k, tt in enumerate(hits):
        MC.shake(cam, tt, tt + 0.4, amp=0.03, seed=k)
        VX.debris(f"gd{k}", (0.5, MC.GATE_Y - 0.4, 3), "planks", n=10, t=tt, speed=3, up=3, seed=k)
        sfx(tt, "thud", 0.9)
    for k in range(10):
        sfx(t0 + 0.4 + k * 1.2, "bonk", 0.35)
    sfx(t0, "zombie", 0.8)


@V.shot(51, W_(466), W_(476), "Desci da muralha e enfrentei os zumbis de perto: sword fight at the broken gate")
def s51():
    t0, t1 = W_(466), W_(476)
    g, info = fortress(mode="night", sun=(30, 60), edit=lambda g: [g.__setitem__((x, MC.GATE_Y, z), None)
                                                                     for x in range(-1, 2) for z in range(1, 5)])
    h = hero((0.5, MC.GATE_Y + 1.5, 1), yaw=0, tool="sword", tier="iron")
    rnd = random.Random(3)
    zs = []
    for i in range(5):
        x, y = rnd.uniform(-2.5, 3.5), MC.GATE_Y - 1.5 - rnd.uniform(0, 3)
        z = VX.Mob(f"fz{i}", "zombie", (x, y, 1), yaw=0)
        z.walk(t0, t0 + 1.0 + i * 0.6, (x, y - 2, 1), (x * 0.6 + 0.2, y, 1), rate=1.6, zombie=True)
        zs.append(z)
    for k, z in enumerate(zs):
        ts = t0 + 1.4 + k * 1.5
        h.swing(ts, big=True); z.hurt(ts + 0.1); z.vanish(ts + 0.45)
        zp = z.root.location
        VX.puffs(f"fp{k}", (zp.x * 0.6 + 0.2, zp.y, 1.2), ts + 0.45, n=8, radius=0.8, life=0.6)
        sfx(ts, "whoosh", 0.5); sfx(ts + 0.1, "bonk", 0.5); sfx(ts + 0.45, "poof", 0.4)
        h.at(ts - 0.2, yaw=math.degrees(math.atan2(zp.x * 0.6 + 0.2 - 0.5, -(zp.y - MC.GATE_Y - 1.5))) if False else -20 + k * 12)
        if k in (1, 3):
            h.hurt(ts - 0.3)
    cam = Cam(lens=24)
    cam.key(t0, (4.5, MC.GATE_Y + 5, 3.2), (0.5, MC.GATE_Y - 1, 1.6), lens=24)
    cam.key(t1, (-3.5, MC.GATE_Y + 4.5, 3.0), (0.5, MC.GATE_Y - 1.5, 1.6), lens=24, ease="EASE_IN_OUT")
    MC.shake(cam, t0, t1, amp=0.008, decay=False)
    hud(t0, t1, hearts=8, hearts1=4, food=8, armor=6, xp=0.8, level=8)


@V.shot(52, W_(476), W_(486), "consegui derrotar os ultimos monstros: the last zombie falls, he stands panting at the gate")
def s52():
    t0, t1 = W_(476), W_(486)
    g, info = fortress(mode="night", sun=(30, 60), damaged=True, edit=lambda g: [g.__setitem__((x, MC.GATE_Y, z), None)
                                                                                    for x in range(-1, 2) for z in range(1, 5)])
    h = hero((0.5, MC.GATE_Y - 1.5, 1), yaw=0, tool="sword")
    z = VX.Mob("lz", "zombie", (0.5, MC.GATE_Y - 3.0, 1), yaw=0)
    h.swing(t0 + 0.8, big=True); z.hurt(t0 + 0.9); z.vanish(t0 + 1.3)
    VX.puffs("lzp", (0.5, MC.GATE_Y - 3, 1.2), t0 + 1.3, n=10, radius=1.0, life=0.7)
    for k in range(6):
        h.rot(t0 + 2 + k * 0.8, "body", 6 if k % 2 else 0)
    h.pose(t0 + 2, armR=(-10, 0, 0), head=(15, 0, 0))
    cam = Cam(lens=28)
    cam.key(t0, (0.5, MC.GATE_Y - 7, 1.8), (0.5, MC.GATE_Y - 2, 1.5), lens=28)
    cam.key(t1, (2.5, MC.GATE_Y - 6, 2.4), (0.5, MC.GATE_Y - 1.5, 1.6), lens=32)
    hud(t0, t1, hearts=4, food=6, armor=5, xp=0.8, xp1=0.95, level=8)
    sfx(t0 + 0.8, "whoosh", 0.6); sfx(t0 + 1.3, "poof", 0.6)


@V.shot(53, W_(486), W_(493), "partes da construcao danificadas: dawn, pan along broken, smoking walls")
def s53():
    t0, t1 = W_(486), W_(493)
    g, info = fortress(mode="dawn", sun=(8, -70), damaged=True, torches=False)
    VX.puffs("smoke1", (12.5, -1, 3), t0, n=14, radius=2.0, life=6, size=1.0, color=(0.4, 0.4, 0.4))
    VX.puffs("smoke2", (-12.5, 5, 3), t0 + 1, n=14, radius=2.0, life=6, size=1.0, color=(0.4, 0.4, 0.4))
    cam = Cam(lens=24)
    cam.key(t0, (22, -10, 7), (12, 0, 3), lens=24)
    cam.key(t1, (18, 14, 9), (6, 6, 2), lens=24, ease="EASE_IN_OUT")
    sfx(t0, "wind", 0.6)


@V.shot(54, W_(493), W_(506), "minha base ainda nao estava preparada: he looks at the broken gate, slow push")
def s54():
    t0, t1 = W_(493), W_(506)
    g, info = fortress(mode="dawn", sun=(10, -70), damaged=True, torches=False,
                       edit=lambda g: [g.__setitem__((x, MC.GATE_Y, z), None) for x in range(-1, 2) for z in range(1, 5)])
    h = hero((0.5, MC.GATE_Y - 4, 1), yaw=180, tool="sword")
    h.pose(t0, head=(-10, 0, 0)); h.pose(t0 + 4, head=(-10, 0, 25)); h.pose(t0 + 8, head=(-10, 0, -20)); h.pose(t1, head=(0, 0, 0))
    cam = Cam(lens=28)
    cam.key(t0, (3, MC.GATE_Y - 11, 2.2), (0.5, MC.GATE_Y, 2.5), lens=26)
    cam.key(t1, (1.5, MC.GATE_Y - 8, 2.0), (0.5, MC.GATE_Y, 2.4), lens=32, ease="EASE_IN_OUT")
    hud(t0, t1, hearts=5, food=6, armor=5, xp=0.95, level=8)


@V.shot(55, W_(506), V.end, "equipamentos melhores e defesa mais eficiente: push to his face, determined, fade")
def s55():
    t0, t1 = W_(506), V.end
    g, info = fortress(mode="dawn", sun=(12, -70), damaged=True, torches=False)
    h = hero((0.5, -6, 1), yaw=0, tool="sword")
    h.pose(t0, head=(0, 0, 0)); h.pose(t0 + 1.5, armR=(-60, 0, 0), head=(-8, 0, 0))
    cam = Cam(lens=30)
    cam.push(t0, t1, (0.5, -6, 2.2), 5, 2.0, yaw=0, pitch=4, lens=30, lens1=40)
    MC.fade(t1 - 1.0, t1)
    hud(t0, t1 - 1, hearts=6, food=6, armor=5, xp=0.95, level=8)
