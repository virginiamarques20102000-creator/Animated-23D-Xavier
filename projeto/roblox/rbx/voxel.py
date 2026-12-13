"""Block-world (voxel) toolkit inside Blender: terrain and buildings as culled block meshes on a pixel atlas,
blocky mobs with limb rigs, pixel items, debris / explosion puffs, night or day skies with distance haze."""
import math, os, random
import bpy
from mathutils import Matrix, Vector
from . import ASSETS, vtex
from .core import D, F, _link, key, set_interp, fcurves, mat, sfx

VDIR = None
BS = 1.0                     # one block = 1 m;  one model pixel = 1.8/32 m
PX = 1.8 / 32
_M = {}


def assets():
    global VDIR
    import rbx
    VDIR = os.path.join(rbx.ASSETS, "voxel")
    atlas = os.path.join(VDIR, "atlas.png")
    if not os.path.exists(atlas) or os.path.getmtime(atlas) < os.path.getmtime(vtex.__file__):
        vtex.make_atlas(atlas)
    return VDIR


def _img(path):
    im = D.images.load(path, check_existing=True)
    return im


def plant_mat(path):
    """Atlas material where pure black is see-through (crossed-quad plants), two-sided."""
    if "blocks_plant" in _M:
        return _M["blocks_plant"]
    m = pixel_mat("blocks_plant", path)
    nt = m.node_tree
    tx = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tx.outputs["Color"], sep.inputs[0])
    a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "ADD"
    a2 = nt.nodes.new("ShaderNodeMath"); a2.operation = "ADD"
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.01
    nt.links.new(sep.outputs[0], a1.inputs[0]); nt.links.new(sep.outputs[1], a1.inputs[1])
    nt.links.new(a1.outputs[0], a2.inputs[0]); nt.links.new(sep.outputs[2], a2.inputs[1])
    nt.links.new(a2.outputs[0], gt.inputs[0]); nt.links.new(gt.outputs[0], b.inputs["Alpha"])
    m.use_backface_culling = False
    for attr, v in (("surface_render_method", "DITHERED"), ("blend_method", "HASHED")):
        try:
            setattr(m, attr, v)
        except Exception:
            pass
    return m


def pixel_mat(name, path, emit=0.0, rough=0.92, tint_socket=False):
    """Nearest-neighbour image material. A 'hurt' value (0..1) tints toward red, 'flash' toward white."""
    if name in _M:
        return _M[name]
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = _img(path)
    tx.interpolation = "Closest"
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.15
    except KeyError:
        pass
    col = tx.outputs["Color"]
    if tint_socket:
        hurt = nt.nodes.new("ShaderNodeValue"); hurt.name = "hurt"; hurt.outputs[0].default_value = 0.0
        flash = nt.nodes.new("ShaderNodeValue"); flash.name = "flash"; flash.outputs[0].default_value = 0.0
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        mx.inputs["B"].default_value = (0.9, 0.05, 0.03, 1)
        nt.links.new(hurt.outputs[0], mx.inputs["Factor"])
        nt.links.new(col, mx.inputs["A"])
        mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"
        mx2.inputs["B"].default_value = (1, 1, 1, 1)
        nt.links.new(flash.outputs[0], mx2.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], mx2.inputs["A"])
        col = mx2.outputs["Result"]
        nt.links.new(col, b.inputs["Emission Color"])
        em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"
        em.inputs[1].default_value = 4.0
        nt.links.new(flash.outputs[0], em.inputs[0])
        nt.links.new(em.outputs[0], b.inputs["Emission Strength"])
    nt.links.new(col, b.inputs["Base Color"])
    if emit:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    _M[name] = m
    return m


MOBS = []      # every Mob of the shot being built (rbx/polish.py walks them on the ground)
GRIDS = []     # (grid, origin) of the static block meshes of the shot
POV = {}       # first-person bits of the shot (mcsets.pov_arm / swing_pov): rbx/polish.py turns them into a third-person shot
PLACED = []    # (t, (x, y, z) block centre) of blocks put down during the shot (place_blocks)


def reset_cache():
    _M.clear()
    MOBS.clear(); GRIDS.clear(); PLACED.clear(); POV.clear()


# ---------------------------------------------------------------------------------------------- blocks
BLOCKS = {  # name: (top, side, bottom), group
    "grass": (("grass_top", "grass_side", "dirt"), "solid"),
    "dirt": (("dirt",) * 3, "solid"), "stone": (("stone",) * 3, "solid"), "cobble": (("cobble",) * 3, "solid"),
    "bricks": (("stone_bricks",) * 3, "solid"), "mossy": (("mossy_bricks",) * 3, "solid"),
    "cracked": (("cracked_bricks",) * 3, "solid"),
    "log": (("log_top", "log_side", "log_top"), "solid"), "planks": (("planks",) * 3, "solid"),
    "dark_planks": (("dark_planks",) * 3, "solid"), "gate": (("dark_planks", "gate", "dark_planks"), "solid"),
    "leaves": (("leaves",) * 3, "solid"), "sand": (("sand",) * 3, "solid"), "gravel": (("gravel",) * 3, "solid"),
    "glass": (("glass",) * 3, "solid"), "obsidian": (("obsidian",) * 3, "solid"),
    "coal_ore": (("coal_ore",) * 3, "solid"), "iron_ore": (("iron_ore",) * 3, "solid"),
    "diamond_ore": (("diamond_ore",) * 3, "solid"), "netherrack": (("netherrack",) * 3, "solid"),
    "end_stone": (("end_stone",) * 3, "solid"), "bedrock": (("bedrock",) * 3, "solid"),
    "wool": (("wool_red",) * 3, "solid"), "farmland": (("farmland", "dirt", "dirt"), "solid"),
    "chest": (("chest_top", "chest_side", "chest_top"), "solid"),
    "water": (("water",) * 3, "solid"),
    "lava": (("lava",) * 3, "glow"),
    "crafting": (("crafting_top", "crafting_side", "planks"), "solid"),
    "furnace": (("furnace_side", "furnace_side", "furnace_side"), "solid"),
    "wool_white": (("wool_white",) * 3, "solid"), "hay": (("hay_top", "hay_side", "hay_top"), "solid"),
    "bookshelf": (("planks", "bookshelf", "planks"), "solid"), "nether_bricks": (("nether_bricks",) * 3, "solid"),
    "soul_sand": (("soul_sand",) * 3, "solid"), "glowstone": (("glowstone",) * 3, "glow"),
    "frame": (("frame_top", "frame_side", "end_stone"), "solid"), "end_portal": (("end_portal",) * 3, "glow"),
    "portal": (("portal",) * 3, "glow"), "dark_leaves": (("dark_leaves",) * 3, "solid"),
    "dark_log": (("log_top", "dark_log", "log_top"), "solid"), "sculk": (("sculk",) * 3, "solid"),
    "deepslate": (("deepslate",) * 3, "solid"), "magma": (("magma",) * 3, "glow"),
    "iron_block": (("iron_block",) * 3, "solid"), "gold_block": (("gold_block",) * 3, "solid"),
    "diamond_block": (("diamond_block",) * 3, "solid"), "door": (("planks", "door", "planks"), "solid"),
    "bed": (("bed_top", "wool_red", "planks"), "solid"),
    "snow": (("snow", "snow_side", "dirt"), "solid"), "snow_block": (("snow",) * 3, "solid"),
    "ice": (("ice",) * 3, "solid"), "jungle_log": (("log_top", "jungle_log", "log_top"), "solid"),
    "jungle_leaves": (("jungle_leaves",) * 3, "solid"), "cactus": (("cactus_top", "cactus_side", "cactus_top"), "solid"),
    "sandstone": (("sandstone",) * 3, "solid"), "prismarine": (("prismarine",) * 3, "solid"),
    "sea_lantern": (("sea_lantern",) * 3, "glow"), "melon": (("melon_top", "melon_side", "melon_top"), "solid"),
    "tnt": (("tnt_top", "tnt_side", "tnt_top"), "solid"), "purpur": (("purpur",) * 3, "solid"),
    "ancient_debris": (("ancient_debris",) * 3, "solid"),
    "wheat": (("wheat",) * 3, "plant"), "carrots": (("carrots",) * 3, "plant"), "potatoes": (("potatoes",) * 3, "plant"),
    "flower": (("flower",) * 3, "plant"), "tall_grass": (("tall_grass",) * 3, "plant"), "cobweb": (("cobweb",) * 3, "plant"),
}
PLANT_QUADS = [[(0.1, 0.1, 0), (0.9, 0.9, 0), (0.9, 0.9, 1), (0.1, 0.1, 1)],
               [(0.9, 0.1, 0), (0.1, 0.9, 0), (0.1, 0.9, 1), (0.9, 0.1, 1)]]
DIRS = [((1, 0, 0), [(1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)]),
        ((-1, 0, 0), [(0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)]),
        ((0, 1, 0), [(1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)]),
        ((0, -1, 0), [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)]),
        ((0, 0, 1), [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]),
        ((0, 0, -1), [(0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0)])]


def _tile_uv(name):
    i = vtex.TILE_INDEX[name]
    r, c = divmod(i, vtex.COLS)
    e = 0.0008
    u0, u1 = c / vtex.COLS + e, (c + 1) / vtex.COLS - e
    v0, v1 = 1 - (r + 1) / vtex.ROWS + e, 1 - r / vtex.ROWS - e
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


class Grid:
    """Sparse block grid. g[x, y, z] = "stone"."""

    def __init__(self):
        self.b = {}
        self.front = {}   # (x,y,z) -> "chest_front" style face override for -Y face

    def __setitem__(self, k, v):
        if v is None:
            self.b.pop(tuple(k), None)
        else:
            self.b[tuple(k)] = v

    def __getitem__(self, k):
        return self.b.get(tuple(k))

    def fill(self, x0, y0, z0, x1, y1, z1, kind):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.b[(x, y, z)] = kind

    def clear(self, x0, y0, z0, x1, y1, z1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    self.b.pop((x, y, z), None)

    def top(self, x, y, zmax=80):
        for z in range(zmax, -40, -1):
            if (x, y, z) in self.b:
                return z
        return None


def build(g, name="world", coll=None, keys=None, origin=(0, 0, 0), cull=None, ground=None):
    """Mesh the grid (faces between two blocks are skipped). keys: only these positions (others count as
    neighbours for culling only if cull is given)."""
    assets()
    if (keys is None) if ground is None else ground:
        GRIDS.append((g, tuple(origin)))
    atlas = os.path.join(VDIR, "atlas.png")
    groups = {}
    positions = keys if keys is not None else g.b.keys()
    occ = cull if cull is not None else g.b
    for p in positions:
        kind = g.b[p]
        (top, side, bot), grp = BLOCKS[kind]
        x, y, z = p
        if grp == "plant":
            for qd in PLANT_QUADS:
                groups.setdefault(grp, []).append(([(x + c[0] - origin[0], y + c[1] - origin[1], z + c[2] - origin[2])
                                                    for c in qd], _tile_uv(top)))
            continue
        for n, corners in DIRS:
            q = (x + n[0], y + n[1], z + n[2])
            nb = occ.get(q) if isinstance(occ, dict) else (q if q in occ else None)
            if nb is not None and not (nb == "glass" and kind != "glass") and not (nb == "water" and kind != "water") \
                    and BLOCKS.get(nb, (None, "solid"))[1] != "plant":
                continue
            t = top if n[2] == 1 else bot if n[2] == -1 else side
            if n == (0, -1, 0) and p in g.front:
                t = g.front[p]
            groups.setdefault(grp, []).append(([(x + c[0] - origin[0], y + c[1] - origin[1], z + c[2] - origin[2])
                                                for c in corners], _tile_uv(t)))
    obs = []
    for grp, faces in groups.items():
        verts, polys, uvs = [], [], []
        for vs, uv in faces:
            k = len(verts)
            verts.extend(vs)
            polys.append((k, k + 1, k + 2, k + 3))
            uvs.extend(uv)
        me = D.meshes.new(f"{name}_{grp}")
        me.from_pydata(verts, [], polys)
        uvl = me.uv_layers.new(name="UV")
        uvl.data.foreach_set("uv", [c for uv in uvs for c in uv])
        me.materials.append(plant_mat(atlas) if grp == "plant" else
                            pixel_mat("blocks_glow" if grp == "glow" else "blocks", atlas, emit=6.0 if grp == "glow" else 0.0))
        ob = D.objects.new(f"{name}_{grp}", me)
        _link(ob, coll)
        ob.location = origin
        obs.append(ob)
    return obs


def cube(name, kind, loc, size=1.0, coll=None, parent=None):
    """One loose block (for animation), centred at loc."""
    g = Grid(); g[0, 0, 0] = kind
    obs = build(g, name, coll, keys=list(g.b))   # keys: a loose block is not part of the ground
    for ob in obs:
        me = ob.data
        for v in me.vertices:
            v.co = (Vector(v.co) - Vector((0.5, 0.5, 0.5))) * size
        ob.location = loc
        if parent:
            ob.parent = parent
    return obs[0]


# ---------------------------------------------------------------------------------------------- terrain
def _vnoise(seed):
    rnd = random.Random(seed)
    table = [rnd.random() for _ in range(4096)]

    def h(ix, iy):
        return table[(ix * 73856093 ^ iy * 19349663) % 4096]

    def n(x, y):
        ix, iy = math.floor(x), math.floor(y)
        fx, fy = x - ix, y - iy
        sx, sy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a, b = h(ix, iy), h(ix + 1, iy)
        c, d = h(ix, iy + 1), h(ix + 1, iy + 1)
        return (a + (b - a) * sx) + ((c + (d - c) * sx) - (a + (b - a) * sx)) * sy
    return n


def terrain(g, x0, y0, x1, y1, base=0, amp=4.0, scale=0.06, seed=3, flat=None, depth=3, trees=0.0,
            sand_below=None, keep_clear=None):
    """Grass hills. flat=(cx, cy, r, h): flatten a disc to height h (for a base)."""
    n1, n2 = _vnoise(seed), _vnoise(seed + 9)
    rnd = random.Random(seed)
    heights = {}
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            h = base + amp * (n1(x * scale, y * scale) - 0.5) * 2 + 1.5 * (n2(x * scale * 3, y * scale * 3) - 0.5)
            if flat:
                cx, cy, r, fh = flat
                d = math.hypot(x - cx, y - cy)
                k = min(1.0, max(0.0, (d - r) / 8.0))
                h = fh + (h - fh) * k
            h = int(round(h))
            heights[(x, y)] = h
            g[x, y, h] = "sand" if sand_below is not None and h <= sand_below else "grass"
            for z in range(h - depth, h):
                g[x, y, z] = "dirt"
    if trees:
        for (x, y), h in heights.items():
            if keep_clear and keep_clear(x, y):
                continue
            if rnd.random() < trees and g[x, y, h] == "grass":
                tree(g, x, y, h + 1, rnd)
    return heights


def tree(g, x, y, z, rnd=None):
    rnd = rnd or random
    th = rnd.randint(4, 6)
    for k in range(th):
        g[x, y, z + k] = "log"
    top = z + th
    for dz in (-2, -1, 0, 1):
        r = 2 if dz < 0 else 1
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                if abs(dx) == r and abs(dy) == r and (dz >= 0 or rnd.random() < 0.5):
                    continue
                if g[x + dx, y + dy, top + dz] is None:
                    g[x + dx, y + dy, top + dz] = "leaves"


def fortress(g, cx, cy, z, half=12, wall_h=6, tower=3, gate_w=3, kind="bricks", rnd=None):
    """Square walled keep: walls with battlements, four corner towers, a gate on the -Y side."""
    rnd = rnd or random.Random(5)
    x0, x1, y0, y1 = cx - half, cx + half, cy - half, cy + half
    def wallblock():
        r = rnd.random()
        return "mossy" if r < 0.12 else "cracked" if r < 0.2 else "cobble" if r < 0.32 else kind
    for x in range(x0, x1 + 1):
        for y in (y0, y1):
            for k in range(wall_h):
                g[x, y, z + k] = wallblock()
            if x % 2 == 0:
                g[x, y, z + wall_h] = wallblock()
    for y in range(y0, y1 + 1):
        for x in (x0, x1):
            for k in range(wall_h):
                g[x, y, z + k] = wallblock()
            if y % 2 == 0:
                g[x, y, z + wall_h] = wallblock()
    # walkway behind the walls
    for x in range(x0 + 1, x1):
        for y in (y0 + 1, y1 - 1):
            g[x, y, z + wall_h - 1] = "planks"
    for y in range(y0 + 1, y1):
        for x in (x0 + 1, x1 - 1):
            g[x, y, z + wall_h - 1] = "planks"
    th = wall_h + 4
    for tx, ty in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        for dx in range(-tower // 2 - 1, tower // 2 + 2):
            for dy in range(-tower // 2 - 1, tower // 2 + 2):
                for k in range(th):
                    g[tx + dx, ty + dy, z + k] = wallblock()
                if (abs(dx) == tower // 2 + 1 or abs(dy) == tower // 2 + 1) and (dx + dy) % 2 == 0:
                    g[tx + dx, ty + dy, z + th] = wallblock()
    # gate
    gx0 = cx - gate_w // 2
    g.clear(gx0, y0, z, gx0 + gate_w - 1, y0, z + 3)
    for x in range(gx0, gx0 + gate_w):
        for k in range(4):
            g[x, y0, z + k] = "gate"
    # keep in the middle
    for x in range(cx - 4, cx + 5):
        for y in range(cy - 3, cy + 6):
            for k in range(7):
                edge = x in (cx - 4, cx + 4) or y in (cy - 3, cy + 5)
                if edge:
                    g[x, y, z + k] = "planks" if k < 5 else "dark_planks"
            g[x, y, z + 7] = "dark_planks"
    for k in range(3):
        g[cx, cy - 3, z + k] = None
    for x, y in ((cx - 4, cy), (cx + 4, cy), (cx, cy + 5)):
        g[x, y, z + 3] = "glass"; g[x, y, z + 4] = "glass"
    return dict(x0=x0, x1=x1, y0=y0, y1=y1, z=z, wall_h=wall_h, gate=(gx0, gx0 + gate_w - 1))


def torch(name, loc, coll=None, light=True, energy=60, wall=None):
    """Stick + glowing tip; a warm point light."""
    m_stick = mat("torch_stick", (0.35, 0.24, 0.12), rough=0.9)
    m_fire = mat("torch_fire", (1, 0.75, 0.3), emit=(1, 0.62, 0.2), estr=25)
    st = D.meshes.new(name)
    ob = _box_ob(name, (0.12, 0.12, 0.6), m_stick, coll)
    ob.location = loc
    tip = _box_ob(name + "_tip", (0.14, 0.14, 0.14), m_fire, coll)
    tip.parent = ob
    tip.location = (0, 0, 0.32)
    if wall is not None:
        ob.rotation_euler = (math.radians(22) * wall[1], -math.radians(22) * wall[0], 0)
    if light:
        ld = D.lights.new(name + "_L", "POINT")
        ld.energy = energy
        ld.color = (1.0, 0.62, 0.3)
        ld.shadow_soft_size = 0.2
        try:
            ld.use_shadow = False
        except Exception:
            pass
        lo = D.objects.new(name + "_L", ld)
        _link(lo, coll)
        lo.location = Vector(loc) + Vector((0, 0, 0.55))
    return ob


def _box_ob(name, size, m, coll):
    import bmesh
    me = D.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    bm.to_mesh(me); bm.free()
    me.materials.append(m)
    ob = D.objects.new(name, me)
    _link(ob, coll)
    return ob


# ---------------------------------------------------------------------------------------------- mobs
_SKIN_UV = {}


def _skin(kind):
    assets()
    path = os.path.join(VDIR, f"skin_{kind}.png")
    if kind not in _SKIN_UV:
        _SKIN_UV[kind] = vtex.pack_skin(vtex.paint_skin(kind), path)
    return path, _SKIN_UV[kind]


def _part_mesh(name, size, uvmap, part, m, center):
    """Box in model px (w, d, h) centred on `center` (metres), faces UV'd to their painted rects."""
    w, d, h = [s * PX for s in size]
    cx, cy, cz = center
    x0, x1, y0, y1, z0, z1 = cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2, cz - h / 2, cz + h / 2
    faces = {  # face: corners BL, BR, TR, TL as seen from outside
        "front": [(x1, y0, z0), (x0, y0, z0), (x0, y0, z1), (x1, y0, z1)],   # -Y; char's right (-X) on viewer's left
        "back": [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
        "right": [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)],   # -X side, seen from -X
        "left": [(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)],
        "top": [(x1, y0, z1), (x0, y0, z1), (x0, y1, z1), (x1, y1, z1)],
        "bottom": [(x1, y1, z0), (x0, y1, z0), (x0, y0, z0), (x1, y0, z0)],
    }
    verts, polys, uvs = [], [], []
    for f, cs in faces.items():
        u0, v0, u1, v1 = uvmap[(part, f)]
        e = 0.0004
        k = len(verts)
        verts.extend(cs)
        polys.append((k, k + 1, k + 2, k + 3))
        uvs.extend([(u0 + e, v0 + e), (u1 - e, v0 + e), (u1 - e, v1 - e), (u0 + e, v1 - e)])
    me = D.meshes.new(name)
    me.from_pydata(verts, [], polys)
    me.validate()
    uvl = me.uv_layers.new(name="UV")
    uvl.data.foreach_set("uv", [c for uv in uvs for c in uv])
    me.materials.append(m)
    return me


class Mob:
    """kind: hero | zombie | skeleton | creeper. Faces -Y at yaw 0. Root at the feet."""

    def __init__(self, name, kind="hero", loc=(0, 0, 0), yaw=0.0, coll=None, scale=1.0):
        self.name, self.kind = name, kind
        self.ground = True     # rbx/polish.py keeps the feet on the blocks (False: leave as keyed)
        MOBS.append(self)
        path, uv = _skin(kind)
        self.m = pixel_mat(f"skin_{name}", path, tint_socket=True)
        self.root = D.objects.new(name, None)
        _link(self.root, coll)
        self.root.location = loc
        self.root.rotation_euler = (0, 0, math.radians(yaw))
        self.root.scale = (scale,) * 3
        self.coll = coll
        self.piv = {}
        self.base = {}
        if kind in vtex.RIGS:
            P, lay, self.gait = vtex.RIGS[kind]
        elif kind == "creeper":
            P = vtex.CREEPER_PARTS
            lay = {  # part: (pivot px, mesh centre relative to pivot px)
                "legFR": ((-2, -4, 6), (0, 0, -3)), "legFL": ((2, -4, 6), (0, 0, -3)),
                "legBR": ((-2, 4, 6), (0, 0, -3)), "legBL": ((2, 4, 6), (0, 0, -3)),
                "body": ((0, 0, 6), (0, 0, 6)), "head": ((0, 0, 18), (0, 0, 4)),
            }
            self.gait = [("legFR", 1, 0), ("legBL", 1, 0), ("legFL", -1, 0), ("legBR", -1, 0)]
        else:
            P = vtex.SKELETON_PARTS if kind == "skeleton" else vtex.PARTS
            aw = P["armR"][0]
            lay = {
                "legR": ((-2, 0, 12), (0, 0, -6)), "legL": ((2, 0, 12), (0, 0, -6)),
                "body": ((0, 0, 12), (0, 0, 6)), "head": ((0, 0, 24), (0, 0, 4)),
                "armR": ((-4 - aw / 2, 0, 22), (0, 0, -4)), "armL": ((4 + aw / 2, 0, 22), (0, 0, -4)),
            }
            self.gait = [("legR", 1, 0), ("legL", -1, 0)]
        for part in lay:                                   # parents first
            pv, c = lay[part][0], lay[part][1]
            par = lay[part][2] if len(lay[part]) > 2 else None
            e = D.objects.new(f"{name}_{part}", None)
            _link(e, coll)
            e.parent = self.piv[par] if par else self.root
            e.location = tuple(v * PX for v in pv)
            e.rotation_mode = "XYZ"
            me = _part_mesh(f"{name}_{part}_m", P[part], uv, part, self.m, tuple(v * PX for v in c))
            ob = D.objects.new(f"{name}_{part}_g", me)
            _link(ob, coll)
            ob.parent = e
            self.piv[part] = e
        if kind == "spider":                               # legs splayed and drooping
            for part in self.piv:
                if part.startswith("leg"):
                    sx = -1 if part[3] == "R" else 1
                    i = int(part[4])
                    self.base[part] = (0, sx * 28, -sx * (i - 1.5) * 22)
                    self.piv[part].rotation_euler = tuple(math.radians(v) for v in self.base[part])
        if kind.startswith("hero"):
            bp = _part_mesh(f"{name}_pack", (6, 3, 8), uv, "body", mat("pack_m", (0.24, 0.16, 0.09), rough=0.9),
                            (0, 3.5 * PX, 7 * PX))
            pk = D.objects.new(f"{name}_pack", bp); _link(pk, coll); pk.parent = self.piv["body"]
            pk.location = (0, 0, 0)
        self.held = None

    # -- keys
    def at(self, t, loc=None, yaw=None, interp="BEZIER"):
        f = F(t)
        if loc is not None:
            self.root.location = loc
            self.root.keyframe_insert("location", frame=f)
            set_interp(self.root, "location", f, interp)
        if yaw is not None:
            self.root.rotation_euler[2] = math.radians(yaw)
            self.root.keyframe_insert("rotation_euler", index=2, frame=f)
            set_interp(self.root, "rotation_euler", f, interp)
        return self

    def rot(self, t, part, x=0.0, y=0.0, z=0.0, interp="BEZIER"):
        e = self.piv[part]
        bx, by, bz = self.base.get(part, (0, 0, 0))
        e.rotation_euler = (math.radians(x + bx), math.radians(y + by), math.radians(z + bz))
        e.keyframe_insert("rotation_euler", frame=F(t))
        set_interp(e, "rotation_euler", F(t), interp)
        return self

    def pose(self, t, interp="BEZIER", **parts):
        for p, v in parts.items():
            if isinstance(v, (int, float)):
                v = (v, 0, 0)
            self.rot(t, p, *v, interp=interp)
        return self

    def walk(self, t0, t1, p0, p1, rate=2.0, swing=38, arms=True, zombie=False, face=True):
        """Limb swing walk from p0 to p1 (root linear)."""
        p0, p1 = Vector(p0), Vector(p1)
        if face and (p1 - p0).length > 0.01:
            d = p1 - p0
            yaw = math.degrees(math.atan2(-d.x, d.y)) + 180
            self.at(t0, yaw=yaw)
        self.at(t0, p0, interp="LINEAR"); self.at(t1, p1, interp="LINEAR")
        n = max(2, int((t1 - t0) * rate * 2))
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            s = swing * (1 if i % 2 else -1) if 0 < i < n else 0
            for part, sign, axis in self.gait:
                v = [0, 0, 0]; v[axis] = s * sign * (0.5 if axis == 2 else 1)
                self.rot(t, part, *v)
            if "armR" in self.piv:
                if zombie:
                    self.rot(t, "armR", -90 + s * 0.15); self.rot(t, "armL", -90 - s * 0.15)
                elif arms:
                    self.rot(t, "armR", -s * 0.8); self.rot(t, "armL", s * 0.8)
        return self

    def swing(self, t, arm="armR", dur=0.25, big=False):
        """Attack / mine swing."""
        a = -120 if big else -95
        self.rot(t, arm, 0 if arm not in self._zarms() else -90)
        self.rot(t + dur * 0.4, arm, a, 0, -20)
        self.rot(t + dur, arm, -20 if arm not in self._zarms() else -90)
        return self

    def _zarms(self):
        return ("armR", "armL") if self.kind == "zombie" else ()

    def hurt(self, t, dur=0.18):
        """A short red flash (Minecraft-style), stepped so it never lingers in between hits."""
        n = self.m.node_tree.nodes["hurt"]
        s = n.outputs[0]
        for fr, v in ((F(t) - 1, 0.0), (F(t), 0.5), (F(t + dur), 0.0)):
            s.default_value = v
            s.keyframe_insert("default_value", frame=fr)
        try:
            for fc in self.m.node_tree.animation_data.action.fcurves:
                if "hurt" in fc.data_path:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "CONSTANT"
        except Exception:
            pass
        return self

    def fuse(self, t0, t1, pulses=4):
        """Creeper about to blow: white flashes + swelling."""
        s = self.m.node_tree.nodes["flash"].outputs[0]
        s.default_value = 0; s.keyframe_insert("default_value", frame=F(t0))
        sc0 = self.root.scale[0]
        self.root.keyframe_insert("scale", frame=F(t0))
        n = pulses * 2
        for i in range(1, n + 1):
            t = t0 + (t1 - t0) * i / n
            on = i % 2 == 1
            s.default_value = 0.85 if on else 0.0
            s.keyframe_insert("default_value", frame=F(t))
            k = sc0 * (1 + 0.18 * i / n * (1.0 if on else 0.7))
            self.root.scale = (k * 1.05, k * 1.05, k)
            self.root.keyframe_insert("scale", frame=F(t))
            sfx(t - 0.01, "hiss", 0.5) if i == 1 else None
        return self

    def vanish(self, t):
        for ob in [self.root] + list(self.root.children_recursive):
            ob.hide_render = False
            ob.keyframe_insert("hide_render", frame=F(t) - 1)
            ob.hide_render = True
            ob.keyframe_insert("hide_render", frame=F(t))
            ob.hide_viewport = False
        return self

    def hold(self, item_ob, arm="armR"):
        """Held like in the game's third-person view: the sprite stands in the arm's side plane, the handle
        in the fist and the blade/head pointing forward and a little up."""
        item_ob.parent = self.piv[arm]
        self.held = item_ob
        sp = item_ob.get("sprite")
        if sp is None:                                       # not a pixel item (a block, an eye...): old placement
            item_ob.location = (0, -0.06, -11 * PX)
            item_ob.rotation_euler = (math.radians(-90), 0, math.radians(90))
            return item_ob
        if sp == "shield":                                   # flat, facing forward, on the forearm
            px = item_ob.get("px", 0.04)
            w, h = item_ob.get("size", (12, 16))
            item_ob.rotation_euler = (0, 0, 0)
            item_ob.location = (-(w / 2 - 1.5) * px, -0.16, -8 * PX - (h / 2 - 0.5) * px)
            return item_ob
        up = math.radians(item_ob.get("tilt", 25))
        fwd = lambda a: Vector((0, -math.cos(a), math.sin(a)))
        xa, za = fwd(up - math.radians(45)), fwd(up + math.radians(45))
        R = Matrix((xa, za.cross(xa), za)).transposed()
        item_ob.rotation_euler = R.to_euler()
        px = item_ob.get("px", 0.04)
        grip = R @ Vector((1.6 * px, 0, 1.6 * px))           # a pixel or two up the handle sits in the fist
        item_ob.location = Vector((0, -1.2 * PX, -10.5 * PX)) - grip
        self.held = item_ob
        return item_ob


def item(name, sprite="sword", coll=None, px=0.04, cracked=False, tier="iron"):
    """Extruded pixel item (one thin cube per pixel), handle at the origin."""
    rows = vtex.ITEMS[sprite]
    verts, polys, cols = [], [], []
    H = len(rows)
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            if cracked and ch in "WL" and (r * 7 + c * 3) % 5 == 0:
                ch = "K"
            x0, z0 = (c - 1.5) * px, (H - 1 - r - 0.5) * px
            x1, z1 = x0 + px, z0 + px
            y0, y1 = -px / 2, px / 2
            k = len(verts)
            verts += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                      (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
            polys += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4),
                      (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
            cols += [ch] * 6
    me = D.meshes.new(name)
    me.from_pydata(verts, [], polys)
    letters = sorted(set(cols))
    tw, tl = vtex.TIERS.get(tier, vtex.TIERS["iron"])
    for L in letters:
        hx = tw if L == "W" else tl if L == "L" else vtex.ITEM_COLS[L]
        me.materials.append(mat(f"item_{L}_{tier if L in 'WL' else ''}", tuple(vtex.hexc(hx) / 255.0), rough=0.6,
                                metal=0.3 if L in "WL" and tier in ("iron", "diamond", "gold") else 0.0))
    me.polygons.foreach_set("material_index", [letters.index(L) for L in cols])
    ob = D.objects.new(name, me)
    ob["px"] = px
    ob["sprite"] = sprite
    ob["size"] = (max(len(r) for r in rows), H)
    _link(ob, coll)
    return ob


# ---------------------------------------------------------------------------------------------- fx
def debris(prefix, center, kind="cobble", n=14, t=0.0, speed=5.0, up=4.0, life=1.4, size=0.22, coll=None,
           seed=1, spread=0.5, g=14.0):
    """Little block chunks flying out from center at time t (ballistic, tumbling), then gone."""
    rnd = random.Random(seed)
    obs = []
    for i in range(n):
        ob = cube(f"{prefix}_{i}", kind, center, size * rnd.uniform(0.6, 1.3), coll)
        p0 = Vector(center) + Vector([rnd.uniform(-spread, spread) for _ in range(3)])
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)).normalized() * speed * rnd.uniform(0.4, 1.0)
        v.z = up * rnd.uniform(0.5, 1.3)
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t) - 1)
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t))
        L = life * rnd.uniform(0.7, 1.1)
        steps = 6
        for s in range(steps + 1):
            tt = L * s / steps
            p = p0 + v * tt + Vector((0, 0, -0.5 * g * tt * tt))
            ob.location = p
            ob.keyframe_insert("location", frame=F(t + tt))
            ob.rotation_euler = (tt * rnd.uniform(4, 9), tt * rnd.uniform(4, 9), 0)
            ob.keyframe_insert("rotation_euler", frame=F(t + tt))
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t + L))
        for fc in fcurves(ob.animation_data.action):
            if fc.data_path in ("location", "rotation_euler"):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        obs.append(ob)
    return obs


def puffs(prefix, center, t, n=16, radius=3.0, life=1.0, coll=None, seed=2, color=(0.82, 0.82, 0.82), size=0.9):
    """Explosion smoke: blocky grey puffs that pop out and shrink."""
    rnd = random.Random(seed)
    m = mat(prefix + "_m", color, rough=1.0, emit=(1, 0.85, 0.6), estr=0.6)
    for i in range(n):
        ob = _box_ob(f"{prefix}_{i}", (1, 1, 1), m, coll)
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 1))).normalized()
        p0 = Vector(center) + d * 0.3
        p1 = Vector(center) + d * radius * rnd.uniform(0.5, 1.0) + Vector((0, 0, rnd.uniform(0.5, 1.5)))
        s = size * rnd.uniform(0.6, 1.4)
        t0 = t + rnd.uniform(0, 0.12)
        L = life * rnd.uniform(0.6, 1.2)
        ob.scale = (0.01,) * 3; ob.location = p0
        ob.keyframe_insert("scale", frame=F(t0)); ob.keyframe_insert("location", frame=F(t0))
        ob.scale = (s,) * 3; ob.location = p0.lerp(p1, 0.55)
        ob.keyframe_insert("scale", frame=F(t0 + L * 0.25)); ob.keyframe_insert("location", frame=F(t0 + L * 0.25))
        ob.scale = (0.01,) * 3; ob.location = p1
        ob.keyframe_insert("scale", frame=F(t0 + L)); ob.keyframe_insert("location", frame=F(t0 + L))
        ob.rotation_euler = (rnd.random(), rnd.random(), rnd.random())


def flash_light(name, loc, t, energy=200000, dur=0.35, color=(1, 0.8, 0.5), coll=None):
    ld = D.lights.new(name, "POINT"); ld.color = color; ld.shadow_soft_size = 1.0
    ob = D.objects.new(name, ld); _link(ob, coll); ob.location = loc
    for tt, e in ((t - 0.04, 0), (t, energy), (t + dur, 0)):
        ld.energy = e; ld.keyframe_insert("energy", frame=F(tt))
    return ob


# ---------------------------------------------------------------------------------------------- sky / light
def sky(mode="night", sun_elev=35.0, sun_az=-30.0, haze=(60, 140), coll=None):
    """Sets world colour, the sun or moon lamp (+ a square disc), and distance haze in the compositor."""
    sc = bpy.context.scene
    w = D.worlds.new(mode); sc.world = w; w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nrm = nt.nodes.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"
    nt.links.new(tc.outputs["Generated"], nrm.inputs[0]); nt.links.new(nrm.outputs[0], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    cr = ramp.color_ramp
    if mode == "night":
        cols = [(0.0, (0.035, 0.05, 0.12)), (0.25, (0.012, 0.02, 0.06)), (1.0, (0.004, 0.006, 0.02))]
        strength, lcol, lstr, disc = 1.0, (0.62, 0.72, 1.0), 3.6, (0.85, 0.9, 1.0)
        fog = (0.03, 0.045, 0.1)
    elif mode == "dusk":
        cols = [(0.0, (1.0, 0.55, 0.3)), (0.18, (0.55, 0.45, 0.6)), (1.0, (0.12, 0.18, 0.4))]
        strength, lcol, lstr, disc = 1.0, (1, 0.6, 0.35), 3.5, (1, 0.7, 0.4)
        fog = (0.7, 0.5, 0.45)
    elif mode == "dawn":
        cols = [(0.0, (1.0, 0.62, 0.42)), (0.15, (0.6, 0.6, 0.85)), (1.0, (0.2, 0.35, 0.75))]
        strength, lcol, lstr, disc = 1.0, (1, 0.75, 0.55), 3.8, (1, 0.8, 0.55)
        fog = (0.85, 0.65, 0.6)
    elif mode == "cave":
        cols = [(0.0, (0.0, 0.0, 0.0)), (1.0, (0.0, 0.0, 0.0))]
        strength, lcol, lstr, disc = 0.0, (0.6, 0.7, 1.0), 0.0, None
        fog = (0.01, 0.01, 0.015)
    elif mode == "nether":
        cols = [(0.0, (0.35, 0.06, 0.03)), (1.0, (0.12, 0.02, 0.01))]
        strength, lcol, lstr, disc = 1.0, (1.0, 0.45, 0.3), 1.2, None
        fog = (0.4, 0.07, 0.03)
    elif mode == "end":
        cols = [(0.0, (0.04, 0.02, 0.07)), (1.0, (0.01, 0.0, 0.02))]
        strength, lcol, lstr, disc = 1.0, (0.75, 0.68, 0.95), 1.8, None
        fog = (0.05, 0.03, 0.08)
    elif mode == "storm":
        cols = [(0.0, (0.16, 0.17, 0.2)), (1.0, (0.05, 0.055, 0.07))]
        strength, lcol, lstr, disc = 1.0, (0.65, 0.7, 0.85), 1.2, None
        fog = (0.12, 0.13, 0.16)
    else:
        cols = [(0.0, (0.3, 0.5, 1.0)), (0.2, (0.14, 0.32, 0.95)), (1.0, (0.05, 0.15, 0.7))]
        strength, lcol, lstr, disc = 1.0, (1, 0.96, 0.88), 4.5, (1, 1, 0.85)
        fog = (0.3, 0.5, 1.0)
    cr.elements[0].position, cr.elements[0].color = cols[0][0], (*cols[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = cols[-1][0], (*cols[-1][1], 1)
    for pos, c in cols[1:-1]:
        e = cr.elements.new(pos); e.color = (*c, 1)
    # light the scene less than the camera sees (the sky colour is mostly for looks)
    lp = nt.nodes.new("ShaderNodeLightPath")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = {"night": 5.0, "cave": 0.0, "nether": 2.5, "end": 4.0, "storm": 1.2}.get(mode, 0.6)
    mr.inputs["To Max"].default_value = strength
    nt.links.new(lp.outputs["Is Camera Ray"], mr.inputs["Value"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(mr.outputs["Result"], bg.inputs["Strength"])
    if mode in ("night", "end"):   # stars
        vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 160
        nt.links.new(nrm.outputs[0], vor.inputs["Vector"])
        cmp = nt.nodes.new("ShaderNodeMath"); cmp.operation = "LESS_THAN"; cmp.inputs[1].default_value = 0.035
        nt.links.new(vor.outputs["Distance"], cmp.inputs[0])
        above = nt.nodes.new("ShaderNodeMath"); above.operation = "GREATER_THAN"; above.inputs[1].default_value = 0.12
        nt.links.new(sep.outputs["Z"], above.inputs[0])
        both = nt.nodes.new("ShaderNodeMath"); both.operation = "MULTIPLY"
        nt.links.new(cmp.outputs[0], both.inputs[0]); nt.links.new(above.outputs[0], both.inputs[1])
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs["B"].default_value = (0.9, 0.9, 1, 1)
        nt.links.new(both.outputs[0], mx.inputs["Factor"]); nt.links.new(ramp.outputs["Color"], mx.inputs["A"])
        nt.links.new(mx.outputs["Result"], bg.inputs["Color"])
    el, az = math.radians(sun_elev), math.radians(sun_az)
    to_sun = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    ld = D.lights.new("sun", "SUN"); ld.energy = lstr; ld.color = lcol; ld.angle = math.radians(1.0)
    sun = D.objects.new("sun", ld); _link(sun, coll)
    sun.rotation_euler = (-to_sun).to_track_quat("-Z", "Y").to_euler()
    if disc:
        m = mat("disc_m", disc, emit=disc, estr=6 if mode != "night" else 3)
        dob = _box_ob("sky_disc", (26, 26, 1), m, coll)
        dob.location = to_sun * 420
        dob.rotation_euler = to_sun.to_track_quat("Z", "Y").to_euler()
        for a in ("visible_shadow", "visible_diffuse", "visible_glossy"):
            try:
                setattr(dob, a, False)
            except Exception:
                pass
    if haze:
        set_haze(*haze, fog)
    return sun, to_sun


def set_haze(start, depth, color):
    sc = bpy.context.scene
    sc.view_layers[0].use_pass_mist = True
    ms = sc.world.mist_settings
    ms.start, ms.depth, ms.falloff = start, depth, "QUADRATIC"
    ng = sc.compositing_node_group
    if ng is None:
        return
    rl = next(n for n in ng.nodes if n.type == "R_LAYERS")
    out = next(n for n in ng.nodes if n.type == "GROUP_OUTPUT")
    src = out.inputs[0].links[0].from_socket if out.inputs[0].links else rl.outputs["Image"]
    mx = ng.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["B"].default_value = (*color, 1)
    mul = ng.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.85
    ng.links.new(rl.outputs["Mist"], mul.inputs[0])
    lt = ng.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.9999
    ng.links.new(rl.outputs["Mist"], lt.inputs[0])                       # the sky itself keeps its own gradient
    keep = ng.nodes.new("ShaderNodeMath"); keep.operation = "MULTIPLY"
    ng.links.new(mul.outputs[0], keep.inputs[0]); ng.links.new(lt.outputs[0], keep.inputs[1])
    ng.links.new(keep.outputs[0], mx.inputs["Factor"])
    ng.links.new(src, mx.inputs["A"])
    ng.links.new(mx.outputs["Result"], out.inputs[0])
