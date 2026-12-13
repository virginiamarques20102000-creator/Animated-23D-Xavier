"""The "100 dias em um unico bloco" world: a floating island that grows from one block, day by day.
Everything is a function of the DAY, so any shot can rebuild exactly the island of its day.
Units: 1 block = 1 m. The magic block is cell (0, 0, 0) (centre (0.5, 0.5, 0.5)); you stand at z = 1."""
import math, random
import bpy
from mathutils import Vector
from rbx.core import F, mat, box, sfx, D
from rbx import core, voxel as VX, mcsets as MC

VIGIA = Vector((58, 44, 0))           # the Watcher's island (cell of its centre)
CORE = {1: "grass", 2: "stone", 3: "snow", 4: "water", 5: "jungle_log", 6: "sand", 7: "netherrack",
        8: "bricks", 9: "sculk", 10: "end_stone"}
PHASES = {1: "A PLANÍCIE", 2: "O SUBTERRÂNEO", 3: "O REINO DE GELO", 4: "O OCEANO", 5: "A SELVA",
          6: "O DESERTO PERDIDO", 7: "O NETHER", 8: "A PONTE", 9: "O ABISMO", 10: "O FIM"}
WINGS = {  # phase: (first day, centre, radius x, radius y, top block)
    "snow": (21, (13, 0), 4.2, 3.6, "snow"),
    "ocean": (31, (-13, 0), 4.2, 4.2, "sand"),
    "jungle": (41, (0, -13), 4.0, 4.2, "grass"),
    "desert": (51, (0, 13), 4.2, 4.0, "sand"),
    "nether": (61, (11, -11), 3.6, 3.6, "netherrack"),
    "end": (91, (-11, 11), 3.6, 3.6, "end_stone"),
}
BRIDGE_A = Vector((7.5, 6.5, 0))


def phase(d):
    return max(1, min(10, (d - 1) // 10 + 1))


def radius(d):
    if d <= 1:
        return 0.0
    if d <= 3:
        return 1.0
    return min(8.5, 1.6 + (d - 3) * 0.6)


def _noise(x, y, seed=3):
    return (math.sin(x * 1.7 + seed) * math.cos(y * 1.3 - seed) + math.sin((x + y) * 0.9 + 2 * seed)) * 0.5


def _blob(g, cx, cy, rx, ry, top, depth=6, under="dirt", deep="stone", seed=1, z=0):
    cells = []
    for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            dx, dy = (x - cx) / max(rx, 0.01), (y - cy) / max(ry, 0.01)
            k = math.hypot(dx, dy) * (1 + 0.1 * _noise(x, y, seed))
            if k > 1.0 + 0.5 / max(rx, 1):
                continue
            dep = max(1, int((1.05 - k) * depth) + 1)
            g[x, y, z] = top
            for zz in range(z - dep, z):
                g[x, y, zz] = under if zz >= z - 2 else deep
            cells.append((x, y))
    return cells


def bridge_cells(n, a=BRIDGE_A, b=None):
    b = b or (VIGIA + Vector((-4, -3, 0)))
    d = (b - a)
    L = d.length
    out = []
    for i in range(int(min(n, L))):
        p = a + d * (i / L)
        out.append((int(math.floor(p.x)), int(math.floor(p.y))))
    seen, res = set(), []
    for c in out:
        if c not in seen:
            seen.add(c); res.append(c)
    return res


def island(d, extra=None):
    """Grid of the main island on day d (+ dict of handy spots)."""
    g = VX.Grid()
    ph = phase(d)
    r = radius(d)
    spots = {}
    if r <= 0:
        g[0, 0, 0] = CORE[1]
    else:
        _blob(g, 0, 0, r + 0.45, r + 0.45, "grass", depth=int(2 + r * 1.1), seed=2)
    rnd = random.Random(d * 7 + 1)
    # sculk creeps over the top in the abyss and after
    if d >= 81:
        p = min(0.75, (d - 80) * 0.09)
        for (x, y, z), k in list(g.b.items()):
            if z == 0 and k == "grass" and rnd.random() < p:
                g[x, y, z] = "sculk"
    # wings of the later phases
    for name, (d0, (cx, cy), rx, ry, top) in WINGS.items():
        if d >= d0:
            _blob(g, cx, cy, rx, ry, top, depth=5, under="sand" if top == "sand" else "netherrack" if top == "netherrack"
                  else "end_stone" if top == "end_stone" else "dirt", seed=len(name))
            # a land bridge to the main island
            for k in range(3, 10):
                x, y = int(round(cx * k / 13)), int(round(cy * k / 13))
                for dx in (-1, 0, 1):
                    if g[x + dx, y, 0] is None and g[x, y + dx, 0] is None:
                        g[x + dx, y, 0] = top if k > 6 else "grass"
                        g[x + dx, y, -1] = "dirt"
    # ---- props, all cumulative
    if d >= 2:
        g[1, 1, 1] = "crafting"
    if d == 3:
        g[-1, 1, 1] = "flower"
    if d >= 4:
        tx, ty = (-2, 1) if d < 10 else (-4, 3)
        spots["tree"] = (tx, ty)
        h = 4 if d < 10 else 5
        for k in range(1, h + 1):
            g[tx, ty, k] = "log"
        for dz in (h - 1, h, h + 1):
            rr = 2 if dz < h + 1 else 1
            for dx in range(-rr, rr + 1):
                for dy in range(-rr, rr + 1):
                    if abs(dx) + abs(dy) <= rr + 1 and g[tx + dx, ty + dy, dz] is None:
                        g[tx + dx, ty + dy, dz] = "leaves"
    if d >= 6:                                    # the little roof
        for x in range(1, 4):
            for y in range(-3, 0):
                g[x, y, 4] = "planks"
        for x, y in ((1, -3), (3, -3), (1, -1), (3, -1)):
            if g[x, y, 0]:
                for z in (1, 2, 3):
                    g[x, y, z] = "log"
        spots["hut"] = (2, -2)
    if d >= 8:
        g[0, 2, 1] = "chest"; spots["chest"] = (0, 2)
    if d >= 9:
        for x in (-3, -2):
            for y in (-2, -1):
                if g[x, y, 0]:
                    g[x, y, 0] = "farmland"; g[x, y, 1] = "wheat" if d < 49 else ("carrots" if (x + y) % 2 else "wheat")
        spots["farm"] = (-2.5, -1.5)
    if d >= 14:                                   # cellar under the hut
        for x in range(1, 4):
            for y in range(-3, 0):
                for z in (-3, -2, -1):
                    g[x, y, z] = None
                g[x, y, -4] = "cobble"
    if d >= 15:
        g[2, 2, 1] = "furnace"
    if d >= 49:
        g[-4, -1, 1] = "melon"; g[-4, -2, 1] = "melon"
    if d >= 22:                                   # igloo on the snow wing
        cx, cy = WINGS["snow"][1]
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                rr = abs(dx) + abs(dy)
                if rr in (2, 3) or (abs(dx) == 2 and abs(dy) == 2):
                    if not (dx == 0 and dy == -2):
                        g[cx + dx, cy + dy, 1] = "snow_block"
                        if rr <= 3 and max(abs(dx), abs(dy)) < 2:
                            pass
                if max(abs(dx), abs(dy)) <= 1:
                    g[cx + dx, cy + dy, 3] = "snow_block"
                if max(abs(dx), abs(dy)) == 2:
                    g[cx + dx, cy + dy, 2] = "snow_block"
        spots["igloo"] = (cx, cy)
    ice = {25: 7, 26: 3, 27: 11, 28: 15, 29: 24}.get(d, 0)
    if ice:
        for x, y in bridge_cells(ice, a=Vector((16.5, 2.5, 0)), b=VIGIA + Vector((-6, -5, 0))):
            g[x, y, 0] = "ice"
    if d >= 32:                                   # glass water tank on the ocean wing
        cx, cy = WINGS["ocean"][1]
        for x in range(cx - 2, cx + 2):
            for y in range(cy - 2, cy + 2):
                edge = x in (cx - 2, cx + 1) or y in (cy - 2, cy + 1)
                g[x, y, 1] = "glass" if edge else "water"
                if edge:
                    g[x, y, 2] = "glass"
        if d >= 36:
            for x in range(cx - 2, cx + 2):
                for y in range(cy - 2, cy + 2):
                    g[x, y, 3] = "glass"
        spots["tank"] = (cx - 0.5, cy - 0.5)
    if d >= 41:                                   # jungle trees
        cx, cy = WINGS["jungle"][1]
        for i, (dx, dy, h) in enumerate(((-2, -1, 7), (2, 1, 6), (0, -3, 5))):
            x, y = cx + dx, cy + dy
            for k in range(1, h + 1):
                g[x, y, k] = "jungle_log"
            for dz in (h - 1, h, h + 1):
                rr = 3 if dz < h + 1 else 2
                for ax in range(-rr, rr + 1):
                    for ay in range(-rr, rr + 1):
                        if ax * ax + ay * ay <= rr * rr + 1 and g[x + ax, y + ay, dz] is None:
                            g[x + ax, y + ay, dz] = "jungle_leaves"
    if d >= 45:                                   # temple hanging under the jungle wing
        cx, cy = WINGS["jungle"][1]
        for x in range(cx - 2, cx + 3):
            for y in range(cy - 2, cy + 3):
                for z in (-3, -2):
                    if abs(x - cx) == 2 or abs(y - cy) == 2 or z == -3:
                        g[x, y, z] = "mossy" if (x + y + z) % 3 else "cobble"
    if d >= 51:                                   # desert: cactus, well, small pyramid
        cx, cy = WINGS["desert"][1]
        for x, y, h in ((cx - 2, cy + 2, 3), (cx + 3, cy - 1, 2)):
            for k in range(1, h + 1):
                g[x, y, k] = "cactus"
        if d >= 54:
            for x in range(cx - 1, cx + 2):
                for y in range(cy - 1, cy + 2):
                    if (x, y) != (cx, cy):
                        g[x, y, 1] = "cobble"
            g[cx, cy, 0] = "water"
            spots["well"] = (cx, cy)
        if d >= 56:
            px, py = cx + 1, cy + 3
            for lvl in range(3):
                for x in range(px - 2 + lvl, px + 3 - lvl):
                    for y in range(py - 1 + lvl // 2, py + 2 - lvl // 2):
                        g[x, y, 1 + lvl] = "sandstone"
            if d == 56:
                g[px, py - 1, 1] = "tnt"
    if d >= 59:                                   # the lighthouse
        for z in range(1, 7):
            g[-1, 5, z] = "cobble"
        g[-1, 5, 7] = "glowstone"
        spots["beacon"] = (-1, 5)
    if d >= 61:                                   # nether wing: lava pool, walls, portal
        cx, cy = WINGS["nether"][1]
        for x, y in ((cx, cy), (cx + 1, cy), (cx, cy + 1)):
            g[x, y, 0] = "lava"
        if d >= 62:
            for x in range(cx - 1, cx + 3):
                for y in (cy - 1, cy + 2):
                    g[x, y, 1] = "cobble"
            for y in range(cy - 1, cy + 3):
                g[cx - 1, y, 1] = "cobble"; g[cx + 2, y, 1] = "cobble"
        if d >= 63:
            px, py = cx - 3, cy + 3
            for z in range(1, 6):
                g[px, py, z] = "obsidian"; g[px + 3, py, z] = "obsidian"
            for x in range(px, px + 4):
                g[x, py, 1] = "obsidian"; g[x, py, 5] = "obsidian"
            if d >= 64:
                for x in range(px + 1, px + 3):
                    for z in range(2, 5):
                        g[x, py, z] = "portal"
            spots["portal"] = (px + 1.5, py)
    # the long bridge to the Watcher's island
    bl = 0
    if 71 <= d <= 87:
        bl = min(200, (d - 70) * 11)
    if d >= 94:
        bl = 200
    if 88 <= d <= 93:
        bl = 0
    if bl:
        kind = "obsidian" if d >= 94 else "bricks"
        cells = bridge_cells(bl)
        for i, (x, y) in enumerate(cells):
            if d == 74 and 18 <= i <= 23:
                continue
            for w in (0, 1):
                g[x + w, y, 0] = kind
            if kind == "bricks" and d >= 73 and i % 5 == 0:
                g[x, y, 1] = "bricks"; g[x, y, 2] = "bricks"; g[x + 1, y, 3] = "bricks"; g[x, y, 3] = "bricks"
        spots["bridge"] = cells
    if d >= 91:
        cx, cy = WINGS["end"][1]
        g[cx, cy, 1] = "purpur"; g[cx, cy, 2] = "purpur"
    # the Wither tears the island apart
    if d >= 98 and d < 100:
        k = 0.12 if d == 98 else 0.28
        rnd2 = random.Random(98)
        for (x, y, z) in list(g.b):
            if math.hypot(x, y) > 3 and rnd2.random() < k * (1 + 0.1 * z):
                g[x, y, z] = None
    g[0, 0, 0] = CORE[ph]
    if extra:
        extra(g)
    return g, spots


def vigia_island(d):
    g = VX.Grid()
    cx, cy = int(VIGIA.x), int(VIGIA.y)
    _blob(g, cx, cy, 5.2, 4.6, "grass" if d < 81 else "sculk", depth=6, seed=9)
    for x in range(cx - 4, cx - 1):
        g[x, cy - 3, 0] = "bricks"
    if d >= 76:   # the abandoned base
        for x in range(cx - 2, cx + 3):
            for y in range(cy - 2, cy + 2):
                edge = x in (cx - 2, cx + 2) or y in (cy - 2, cy + 1)
                for z in (1, 2, 3):
                    if edge and not (y == cy - 2 and x == cx and z < 3):
                        g[x, y, z] = "mossy" if (x * 3 + y + z) % 4 == 0 else "bricks"
                g[x, y, 4] = "dark_planks"
        g[cx - 1, cy, 1] = "cobweb"; g[cx + 1, cy - 1, 2] = "cobweb"; g[cx + 1, cy, 1] = "chest"
    g[cx + 3, cy + 2, 1] = "glowstone"
    if d >= 87:   # portal frame on the side
        for x in range(cx - 1, cx + 2):
            g[x, cy + 4, 0] = "frame"
    return g


# ----------------------------------------------------------------------------------------------- scene
def sky(mode="day", haze=None):
    """VX.sky plus a void below the horizon (the ramp is stretched to the whole sphere)."""
    sun, to_sun = VX.sky(mode, sun_elev={"day": 42, "dusk": 9, "dawn": 9}.get(mode, 35), sun_az=-35,
                         haze=haze or ((140, 400) if mode in ("day", "dusk", "dawn") else (80, 220)))
    nt = bpy.context.scene.world.node_tree
    ramp = next(n for n in nt.nodes if n.type == "VALTORGB")
    sep = next(n for n in nt.nodes if n.type == "SEPXYZ")
    ma = nt.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"
    ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
    nt.links.new(sep.outputs["Z"], ma.inputs[0]); nt.links.new(ma.outputs[0], ramp.inputs["Fac"])
    els = list(ramp.color_ramp.elements)
    for e in els:
        e.position = 0.5 + 0.5 * e.position
    void = {"day": (0.16, 0.26, 0.55), "dusk": (0.25, 0.14, 0.2), "dawn": (0.3, 0.25, 0.4),
            "night": (0.002, 0.003, 0.01), "storm": (0.03, 0.035, 0.05), "nether": (0.06, 0.01, 0.005),
            "end": (0.003, 0.0, 0.008)}.get(mode, (0.01, 0.01, 0.02))
    e = ramp.color_ramp.elements.new(0.0); e.color = (*void, 1)
    for a in ("above",):
        pass
    for n in nt.nodes:                       # stars only up (the threshold used the old Z)
        if n.type == "MATH" and n.operation == "GREATER_THAN":
            n.inputs[1].default_value = 0.12
    return sun, to_sun


def symbols(t0, t1, d, coll=None):
    """Glowing marks on the magic block: the countdown (visible from day 6)."""
    if d < 6:
        return
    col = {9: (0.3, 1, 1), 10: (0.9, 0.5, 1)}.get(phase(d), (0.45, 0.9, 1.0))
    m = mat("runes", col, emit=col, estr=4.0)
    rnd = random.Random(d)
    c = Vector((0.5, 0.5, 0.5))
    for side, (n, u) in enumerate((((0, -1, 0), (1, 0, 0)), ((1, 0, 0), (0, 1, 0)), ((0, 1, 0), (-1, 0, 0)),
                                   ((-1, 0, 0), (0, -1, 0)))):
        n, u = Vector(n), Vector(u)
        for k in range(4):
            a = rnd.uniform(-0.3, 0.3); b = rnd.uniform(-0.32, 0.25)
            w = rnd.choice((0.08, 0.16, 0.22))
            p = c + n * 0.505 + u * a + Vector((0, 0, b))
            size = (abs(u.x) * w + abs(n.x) * 0.01 + 0.03 * abs(u.y), abs(u.y) * w + abs(n.y) * 0.01 + 0.03 * abs(u.x),
                    0.05 if k % 2 else 0.14)
            box(f"rune_{side}_{k}", size, tuple(p), m, bev=0, coll=coll)
    nd = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    s = nd.inputs["Emission Strength"]
    t = t0
    i = 0
    while t < t1 + 0.6:
        s.default_value = 3.0 + 2.5 * (i % 2)
        s.keyframe_insert("default_value", frame=F(t))
        t += 0.6; i += 1


def torches(g, d):
    if d < 13:
        return
    spots = [(-1, -2), (3, 1), (-3, 3), (2, -4), (0, 4), (-4, -3), (5, -1), (-5, 1)]
    for i, (x, y) in enumerate(spots):
        if g[x, y, 0] and not g[x, y, 1] and math.hypot(x, y) < radius(d) + 0.3:
            VX.torch(f"tch{i}", (x + 0.5, y + 0.5, 1.3), energy=120)


def build_world(d, t0, t1, mode="day", extra=None, vigia=True, core_obj=True):
    """Island of day d, the Watcher's island far away, sky. Returns (grid, spots)."""
    g, spots = island(d, extra)
    kind = g[0, 0, 0]
    if core_obj:
        g[0, 0, 0] = None                       # the magic block is its own object (it breaks and comes back)
    VX.build(g, "isle", cull={**g.b, (0, 0, 0): kind})
    if core_obj:
        g[0, 0, 0] = kind
        spots["core_ob"] = VX.cube("core", kind, (0.5, 0.5, 0.5))
    if vigia:
        vg = vigia_island(d)
        VX.build(vg, "vigia")
        if d >= 10:
            ld = D.lights.new("vigia_L", "POINT"); ld.energy = 4000; ld.color = (1, 0.7, 0.35)
            lo = D.objects.new("vigia_L", ld); bpy.context.scene.collection.objects.link(lo)
            lo.location = (VIGIA.x + 3.5, VIGIA.y + 2.5, 2.5)
    symbols(t0, t1, d)
    clouds(d, mode)
    if mode in ("night", "storm", "end", "nether", "dusk") or d >= 81:
        torches(g, d)
    sky(mode)
    return g, spots


def clouds(d, mode):
    """Flat blocky clouds above and below the island (they sell the height)."""
    if mode in ("nether", "end", "cave"):
        return
    col = {"night": (0.08, 0.09, 0.14), "storm": (0.35, 0.36, 0.4), "dusk": (1.0, 0.75, 0.65),
           "dawn": (1.0, 0.85, 0.8)}.get(mode, (1, 1, 1))
    m = mat("cloud_m", col, rough=1, emit=col, estr=0.35 if mode == "night" else 0.9)
    rnd = random.Random(11)
    for i in range(26):
        z = rnd.choice((26, 30, -22, -30, -40))
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(20, 110)
        w, l = rnd.uniform(6, 18), rnd.uniform(4, 12)
        ob = box(f"cloud{i}", (w, l, 1.6), (math.cos(a) * r, math.sin(a) * r, z), m, bev=0)
        ob.visible_shadow = False


def core_break(spots, t0, t1, kind, n=None, seed=1):
    """The magic block breaks (debris) and is back in an instant, again and again."""
    ob = spots.get("core_ob")
    if ob is None:
        return []
    times = []
    t = t0 + 0.5
    while t < t1 - 0.4 and (n is None or len(times) < n):
        times.append(t)
        t += 1.3
    ob.scale = (1, 1, 1); ob.keyframe_insert("scale", frame=F(t0))
    for i, t in enumerate(times):
        ob.scale = (1, 1, 1); ob.keyframe_insert("scale", frame=F(t) - 1)
        ob.scale = (0.01, 0.01, 0.01); ob.keyframe_insert("scale", frame=F(t))
        ob.keyframe_insert("scale", frame=F(t + 0.25))
        ob.scale = (1, 1, 1); ob.keyframe_insert("scale", frame=F(t + 0.4))
        VX.debris(f"cb{i}_{seed}", (0.5, 0.5, 0.6), kind if kind not in ("water",) else "prismarine", n=7, t=t,
                  speed=2.2, up=3.0, size=0.12, seed=i + seed)
        VX.puffs(f"cp{i}_{seed}", (0.5, 0.5, 0.6), t + 0.25, n=5, radius=0.8, life=0.5, size=0.25, color=(0.7, 0.95, 1.0))
        sfx(t, "place", 0.5); sfx(t + 0.25, "pop", 0.35)
    return times


def spawn_fx(name, loc, t):
    VX.puffs(name, loc, t, n=8, radius=1.2, life=0.7, size=0.35, color=(0.7, 0.95, 1.0))
    sfx(t, "poof", 0.5)
