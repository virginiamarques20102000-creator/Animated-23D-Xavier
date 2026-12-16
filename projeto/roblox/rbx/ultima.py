"""Cast, painted backdrops and sets for the "A Ultima Mulher" series (runs inside Blender).
from rbx import ultima as U
    U.ela(t0, t1, "scared")             heroine: long dark hair with a purple streak, olive tank top,
                                         armpit hair (shows when she raises her arms), backpack with a venus patch
    U.homem(i, t0, t1)                  macabre men (faces creep1..5, dirty clothes), i picks the look
    U.julia(...), U.bia(...)            the two captured women
    U.rua(night=False)                  painted 2D street at dusk / night + asphalt ground + light
    U.quarto(), U.porao(), U.galpao()   painted interiors / warehouse
The painted cards are emissive (shadeless): what was painted is what the camera sees."""
import math, os, random
import bpy
from mathutils import Vector
from . import ASSETS
from .core import (D, F, mat, hexc, box, cyl, sphere, plane, card, empty, light, collection, noise,
                   set_interp, poly_extrude, text)
from . import chars, acting  # noqa: F401  (acting patches Char)

BG = os.path.join(ASSETS, "bg")
FH = 4.62


# ------------------------------------------------------------------ painted cards
def paint_mat(name, fname, strength=1.0, alpha=True):
    key = "PM_" + name
    if key in D.materials:
        return D.materials[key]
    m = D.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    for n in list(N):
        if n.type != "OUTPUT_MATERIAL":
            N.remove(n)
    out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
    tx = N.new("ShaderNodeTexImage")
    tx.image = D.images.load(os.path.join(BG, fname), check_existing=True)
    tx.interpolation = "Linear"; tx.extension = "CLIP"
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = strength
    L.new(tx.outputs["Color"], em.inputs["Color"])
    if alpha:
        tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
        L.new(tx.outputs["Alpha"], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2])
        L.new(mx.outputs[0], out.inputs["Surface"])
        try:
            m.surface_render_method = "DITHERED"
        except Exception:
            pass
    else:
        L.new(em.outputs[0], out.inputs["Surface"])
    return m


def paint_card(name, fname, width, y, z_base=0.0, base_row=None, x=0.0, strength=1.0, alpha=True, facing="-Y"):
    """Vertical painted card. base_row (0..1 from the image top) is put at height z_base."""
    im = D.images.load(os.path.join(BG, fname), check_existing=True)
    w, h = im.size
    H = width * h / w
    br = 0.5 if base_row is None else base_row
    zc = z_base - H * (0.5 - br)
    ob = card(name, width, H, (x, y, zc), paint_mat(name, fname, strength, alpha), facing=facing)
    ob.visible_shadow = False
    return ob


def floor(name, fname, size=(200, 140), loc=(0, -20, 0), tile=6.0, rough=0.85, tint=1.0):
    m = D.materials.new("FL_" + name)
    m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1)
    tx = N.new("ShaderNodeTexImage"); tx.image = D.images.load(os.path.join(BG, fname), check_existing=True)
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], tx.inputs[0])
    if tint != 1.0:
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        hsv = N.new("ShaderNodeHueSaturation"); hsv.inputs["Value"].default_value = tint
        L.new(tx.outputs["Color"], hsv.inputs["Color"]); L.new(hsv.outputs[0], b.inputs["Base Color"])
    else:
        L.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return plane(name, size[0], size[1], loc, m)


def world_color(col, strength):
    w = D.worlds.new("UW")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength
    return w


def sun(rot, energy, color, angle=3.0, name="U_sun"):
    s = light(name, "SUN", (0, 0, 30), energy, color, size=angle)
    s.rotation_euler = tuple(math.radians(a) for a in rot)
    return s


# ------------------------------------------------------------------ cast
def _long_hair(ch, col, streak):
    n, h, c = ch.name, ch.head, ch.coll
    M = mat(n + "_lhair", hexc(col), rough=0.4, coat=0.25)
    S = mat(n + "_streak", hexc(streak), rough=0.4, coat=0.25)
    sphere(n + "_lcap", 0.75, (0, 0.1, 0.3), M, (1.03, 1.02, 0.84), parent=h, coll=c, seg=32)
    box(n + "_lback", (1.42, 0.42, 2.25), (0, 0.42, -0.62), M, 0.18, parent=h, coll=c)
    for s in (-1, 1):
        box(f"{n}_lside{s}", (0.24, 0.9, 1.75), (s * 0.66, 0.02, -0.42), M, 0.1, parent=h, coll=c)
    box(n + "_lfringe", (0.95, 0.3, 0.32), (0.16, -0.5, 0.47), M, 0.12, parent=h, coll=c, rot=(0, -9, 0))
    box(n + "_lstreak", (0.3, 0.32, 0.34), (-0.4, -0.5, 0.44), S, 0.1, parent=h, coll=c, rot=(0, 12, 0))
    box(n + "_lstreak2", (0.22, 0.34, 1.5), (-0.66, -0.36, -0.36), S, 0.08, parent=h, coll=c)


def _pit_hair(ch, col="#2a1a14", skin="#e6bf9a"):
    """Armpit hair: a bare skin patch on each side of the tank top under the shoulder, with dark tufts that
    stick out forward and sideways, plus tufts on the inner top of each arm. Hidden while the arms hang,
    clearly visible when she raises them (stretch, hands on head)."""
    M = mat(ch.name + "_pit", hexc(col), rough=0.95)
    Ms = mat(ch.name + "_pitskin", hexc(skin), rough=0.5)
    rnd = random.Random(5)
    for s in (-1, 1):
        box(f"{ch.name}_pitskin{s}", (0.22, 0.86, 0.72), (s * 1.0, 0.0, 1.62), Ms, 0.06, parent=ch.hip, coll=ch.coll)
        for k in range(26):
            sphere(f"{ch.name}_pit{s}_{k}", rnd.uniform(0.09, 0.14),
                   (s * (1.08 + rnd.uniform(0.0, 0.12)), rnd.uniform(-0.42, 0.25), rnd.uniform(1.35, 1.92)), M,
                   (0.7, 0.9, 1.9), parent=ch.hip, coll=ch.coll, seg=8,
                   rot=(rnd.uniform(-35, 35), rnd.uniform(-25, 25) * s, 0))
    for piv, side in ((ch.shL, 1), (ch.shR, -1)):
        for k in range(14):
            sphere(f"{ch.name}_apit{side}_{k}", rnd.uniform(0.08, 0.12),
                   (-side * (0.52 + rnd.uniform(0, 0.08)), rnd.uniform(-0.42, 0.3), rnd.uniform(-0.15, 0.4)), M,
                   (0.7, 0.9, 1.7), parent=piv, coll=ch.coll, seg=8, rot=(rnd.uniform(-30, 30), 0, 0))


def _backpack(ch):
    M = mat("ela_pack", hexc("#3b2f2a"), 0.7)
    Ms = mat("ela_strap", hexc("#1e1816"), 0.7)
    box(ch.name + "_bp", (1.6, 0.7, 1.7), (0, 0.85, 1.05), M, 0.14, parent=ch.hip, coll=ch.coll)
    box(ch.name + "_bpp", (1.2, 0.25, 0.8), (0, 1.27, 0.8), M, 0.1, parent=ch.hip, coll=ch.coll)
    for s in (-1, 1):
        box(f"{ch.name}_strap{s}", (0.22, 0.08, 1.9), (s * 0.55, -0.52, 1.0), Ms, 0.03, parent=ch.hip, coll=ch.coll)
        box(f"{ch.name}_strapt{s}", (0.22, 1.1, 0.08), (s * 0.55, 0.0, 2.02), Ms, 0.03, parent=ch.hip, coll=ch.coll)
    # purple venus patch on the pack
    Mp = mat("venus_purple", hexc("#7b3aa8"), 0.5)
    Mw = mat("venus_white", hexc("#f2ece4"), 0.5)
    cyl(ch.name + "_patch", 0.36, 0.04, (0, 1.4, 0.85), Mp, 24, rot=(90, 0, 0), parent=ch.hip, coll=ch.coll)
    ring = cyl(ch.name + "_vring", 0.15, 0.05, (0, 1.425, 0.93), Mw, 20, rot=(90, 0, 0), parent=ch.hip, coll=ch.coll)
    cyl(ch.name + "_vhole", 0.09, 0.06, (0, 1.43, 0.93), Mp, 20, rot=(90, 0, 0), parent=ch.hip, coll=ch.coll)
    box(ch.name + "_vbar", (0.05, 0.05, 0.2), (0, 1.425, 0.7), Mw, 0.0, parent=ch.hip, coll=ch.coll)
    box(ch.name + "_vbar2", (0.16, 0.05, 0.05), (0, 1.425, 0.7), Mw, 0.0, parent=ch.hip, coll=ch.coll)


def _live(ch, t0, t1, expr, br=0.8):
    ch.face(t0, expr)
    ch.blink(t0, t1)
    ch.breathe(br)
    return ch


def ela(t0, t1, expr="neutral", pack=True, name="Ela"):
    ch = chars.Char(name, skin="#e6bf9a", shirt="#56603a", pants="#2a3148", hair="none", face="mulher",
                    sleeves="none")
    _long_hair(ch, "#24161a", "#8a3fc0")
    _pit_hair(ch)
    if pack:
        _backpack(ch)
    return _live(ch, t0, t1, expr)


def julia(t0, t1, expr="worried"):
    ch = chars.Char("Julia", skin="#e2b994", shirt="#8a7f72", shirt_kind="burnt", shirt_c2="#3a2a20",
                    pants="#4a4540", hair="none", face="moca", sleeves="short")
    _long_hair(ch, "#5a3622", "#5a3622")
    return _live(ch, t0, t1, expr, 0.5)


def bia(t0, t1, expr="scared"):
    ch = chars.Char("Bia", skin="#94603e", shirt="#a0503c", pants="#2e2a2a", hair="none", face="moca",
                    sleeves="short")
    _long_hair(ch, "#140e0c", "#140e0c")
    return _live(ch, t0, t1, expr, 0.6)


MEN = [  # face, skin, shirt, shirt_kind, pants, hair, hair_color, extras
    ("creep1", "#e8c3a0", "#5a4a3a", "burnt", "#2f2a26", "buzz", "#3a2a20", ()),
    ("creep2", "#cfa27c", "#3b4a52", None, "#24252a", "bald", "#000000", ()),
    ("creep3", "#a8714a", "#6a2e26", "burnt", "#3a3430", "messy", "#1a1210", ()),
    ("creep4", "#e0b48c", "#4a5a38", None, "#2a2620", "cap", "#5a4a30", ("beard:#3a2a20",)),
    ("creep5", "#f0d0b0", "#8a8478", "burnt", "#30343c", "slick", "#151212", ()),
    ("creep1", "#7a4e33", "#2e3a4a", None, "#1e1e22", "short", "#0e0a08", ()),
    ("creep3", "#d9b48f", "#7a6a50", "burnt", "#3c3226", "cap", "#2a2a30", ()),
    ("creep2", "#efd2b4", "#5a2f3a", None, "#2a2a2e", "messy", "#6a4a2a", ("beard:#4a3020",)),
    ("creep4", "#b07d56", "#3e3e3e", "burnt", "#22201e", "buzz", "#1a1a1a", ()),
    ("creep5", "#c99a72", "#4c3b2e", None, "#262a30", "short", "#3a2416", ()),
]


def homem(i, t0, t1, expr="grin", name=None):
    f, sk, sh, kind, pa, hr, hc, ex = MEN[i % len(MEN)]
    ch = chars.Char(name or f"Homem{i}", skin=sk, shirt=sh, shirt_kind=kind, shirt_c2="#2a1a14", pants=pa,
                    hair=hr, hair_color=hc, face=f, sleeves="long", extras=ex, seed=i)
    ch.face(t0, expr)
    ch.blink(t0, t1, every=(3.5, 6.0))     # they almost never blink
    ch.breathe(0.4)
    return ch


def stare(ch, t, cam_loc, settle=0.4):
    """Turn the head to look straight at a point (the lens): the men stare at the viewer."""
    r = Vector(ch.root.location); d = Vector(cam_loc) - r
    yaw = math.degrees(math.atan2(d.x, -d.y)) - math.degrees(ch.root.rotation_euler[2])
    yaw = max(-70, min(70, yaw))
    ch.look(t, yaw=yaw, pitch=0, settle=settle)


def facing(p, q):
    d = Vector(q) - Vector(p)
    return math.degrees(math.atan2(d.x, -d.y))


# ------------------------------------------------------------------ sets
def rua(night=False, houses=True, ground=True, light_rig=True):
    """Painted street. Action area: x -15..15, y -20..20 (houses card at y=45). Camera looks +Y."""
    if night:
        paint_card("bg_sky", "sky_night.png", 640, 320, 70, 0.5, alpha=False, strength=1.0)
        paint_card("bg_far", "city_far_night.png", 420, 200, 0.0, 1900 / 2400)
        paint_card("bg_mid", "city_mid_night.png", 250, 110, 0.0, 2000 / 2400)
    else:
        paint_card("bg_sky", "sky_dusk.png", 640, 320, 40, 0.5, alpha=False, strength=1.0)
        paint_card("bg_far", "city_far.png", 420, 200, 0.0, 1900 / 2400)
        paint_card("bg_mid", "city_mid.png", 250, 110, 0.0, 2000 / 2400)
        if houses:
            paint_card("bg_houses", "houses_dusk.png", 150, 46, 0.0, 2150 / 2400)
    if ground:
        floor("asphalt", "asphalt.png", (240, 130), (0, -20, 0), tile=10, tint=0.45 if night else 1.0)
        # sidewalk curb lines
        Mc = mat("curb", hexc("#5a5250" if not night else "#2a2a34"), 0.9)
        for y in (18, -26):
            box(f"curb{y}", (240, 3.0, 0.35), (0, y, 0.17), Mc, 0.05)
    if light_rig:
        if night:
            world_color((0.06, 0.07, 0.14), 1.0)
            sun((58, 0, 150), 3.2, (0.55, 0.65, 1.0), name="moon")
            sun((60, 0, -30), 0.9, (0.45, 0.5, 0.9), angle=15, name="moon_fill")
        else:
            world_color((0.22, 0.1, 0.16), 1.0)
            sun((80, 0, 175), 4.5, (1.0, 0.55, 0.28), name="dusk_sun")      # low, behind (rim light)
            sun((50, 0, -25), 3.2, (0.85, 0.62, 0.8), angle=12, name="fill")  # purple fill from the front


def quarto():
    paint_card("bg_room", "bedroom.png", 22, 7, 0.0, (2000 - 140) / 2000, alpha=False, strength=0.9)
    floor("wood", "wood.png", (40, 30), (0, -8, 0), tile=6, tint=0.6)
    world_color((0.07, 0.05, 0.08), 1.0)
    light("win_key", "AREA", (-6, 2, 7), 420, (1.0, 0.55, 0.3), size=5, target=(0, -2, 3))


def bed(loc=(4.5, 0, 0)):
    r = empty("bed", loc)
    box("bed_frame", (6.0, 9.0, 1.4), (0, 0, 0.7), mat("bed_wood", hexc("#4a3022"), 0.7), 0.1, parent=r)
    box("bed_mat", (5.6, 8.6, 0.9), (0, 0, 1.75), mat("bed_sheet", hexc("#c9c2b8"), 0.8), 0.25, parent=r)
    box("bed_blanket", (5.8, 5.5, 0.5), (0, -1.6, 2.25), mat("bed_blanket", hexc("#6e2a3a"), 0.8), 0.22, parent=r)
    box("bed_pillow", (4.0, 1.6, 0.7), (0, 3.3, 2.45), mat("bed_pillow", hexc("#e8e2d8"), 0.8), 0.3, parent=r)
    box("bed_head", (6.0, 0.5, 4.0), (0, 4.6, 2.0), mat("bed_wood", hexc("#4a3022"), 0.7), 0.1, parent=r)
    return r


def tv(loc=(-5, 1, 0), rot=25, on=True, screen="tv_news.png"):
    r = empty("tv", loc, rot=(0, 0, rot))
    box("tv_stand", (5, 2.2, 2.4), (0, 0, 1.2), mat("tv_stand", hexc("#2a1e18"), 0.7), 0.06, parent=r)
    box("tv_body", (5.4, 0.5, 3.2), (0, 0, 4.1), mat("tv_black", hexc("#0e0e10"), 0.3), 0.08, parent=r)
    if on:
        m = paint_mat("tv_screen", screen, strength=1.6, alpha=False)
    else:
        m = mat("tv_off", hexc("#101418"), 0.2)
    scr = plane("tv_scr", 5.0, 2.8, (0, -0.26, 4.1), m, rot=(90, 0, 0), parent=r)
    scr.visible_shadow = False
    if on:
        light("tv_glow", "AREA", (0, -1.2, 4.1), 140, (0.55, 0.65, 1.0), size=4, rot=(90, 0, 0)).parent = r
    return r


def porao():
    paint_card("bg_porao", "basement.png", 20, 6, 0.0, 0.93, alpha=False, strength=0.75)
    floor("concrete", "concrete.png", (40, 30), (0, -8, 0), tile=6, tint=0.5)
    world_color((0.02, 0.02, 0.025), 1.0)
    # hanging bulb
    cyl("bulb_wire", 0.03, 4.0, (0, -1, 11.0), mat("wire", hexc("#111111"), 0.6), 8)
    sphere("bulb", 0.3, (0, -1, 8.8), mat("bulb_m", (1, 0.85, 0.55), 0.3, emit=(1, 0.8, 0.5), estr=25.0), seg=16)
    b = light("bulb_l", "POINT", (0, -1, 8.5), 2200, (1.0, 0.72, 0.45), size=0.3)
    light("porao_fill", "AREA", (3, -9, 6), 120, (0.5, 0.55, 0.7), size=6, target=(0, 1, 3))
    noise(b.data, "energy", -1, 120, 3)       # flicker
    return b


def sink(loc=(3.5, 2.5, 0)):
    r = empty("sink", loc)
    Mc = mat("sink_cab", hexc("#4a4640"), 0.8)
    box("sink_cab", (6, 3, 3.4), (0, 0, 1.7), Mc, 0.06, parent=r)
    box("sink_top", (6.2, 3.2, 0.25), (0, 0, 3.5), mat("sink_steel", hexc("#9a9aa0"), 0.25, metal=0.8), 0.04, parent=r)
    box("sink_bowl", (2.6, 2.0, 0.3), (-0.8, -0.1, 3.5), mat("sink_dark", hexc("#2a2a2e"), 0.3, metal=0.6), 0.1, parent=r)
    cyl("tap", 0.1, 1.2, (-0.8, 1.0, 4.1), mat("sink_steel", hexc("#9a9aa0"), 0.25, metal=0.8), 12, parent=r)
    Md = mat("plate", hexc("#e8e4dc"), 0.3)
    for k in range(14):        # tower of dirty dishes
        cyl(f"plate{k}", 0.75 - 0.01 * (k % 3), 0.1, (1.6 + 0.04 * (k % 2), 0.0, 3.68 + k * 0.13), Md, 24, parent=r)
    for k in range(9):
        cyl(f"plateb{k}", 0.7, 0.1, (2.4, -0.6, 3.68 + k * 0.13), Md, 24, parent=r, rot=(8, 0, 0))
    for k, x in enumerate((-2.4, -2.0, 0.6)):
        cyl(f"cup{k}", 0.25, 0.5, (x, -0.9, 3.9), mat("cup", hexc("#c8b8a0"), 0.4), 16, parent=r)
    return r


def chain(name, p0, p1, links=None, size=0.22):
    """Chain of alternating torus-like links (flattened rings) between two points."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0; L = d.length
    n = links or max(3, int(L / (size * 1.6)))
    Mc = mat("chain_iron", hexc("#55585c"), 0.35, metal=0.9)
    root = empty(name, tuple(p0))
    q = d.to_track_quat("Z", "Y")
    for k in range(n):
        bpy.ops.mesh.primitive_torus_add(major_radius=size, minor_radius=size * 0.28, major_segments=12, minor_segments=6)
        ob = bpy.context.active_object
        ob.name = f"{name}_{k}"
        ob.data.materials.append(Mc)
        ob.scale = (1.0, 0.6, 1.0)
        ob.parent = root
        ob.location = tuple(d.normalized() * (k + 0.5) * L / n)
        ob.rotation_mode = "QUATERNION"
        rq = q.copy()
        from mathutils import Quaternion
        rq = rq @ Quaternion((1, 0, 0), math.radians(90)) @ Quaternion((0, 0, 1), math.radians(90 * (k % 2)))
        ob.rotation_quaternion = rq
    return root


def galpao():
    paint_card("bg_galpao", "galpao.png", 140, 70, 0.0, 2250 / 2400, alpha=False, strength=1.0)
    floor("dirt", "concrete.png", (200, 140), (0, 0, 0), tile=8, tint=0.35)
    world_color((0.02, 0.02, 0.05), 1.0)
    sun((60, 0, 160), 1.0, (0.5, 0.6, 1.0), name="moon")
    light("red_door", "POINT", (0, 40, 10), 30000, (1.0, 0.15, 0.1), size=2)


def old_car(name="carro", loc=(0, 0, 0), rot=0, color="#5a6a6e", rust=True, scale=1.45):
    """Old rusty car, roomy cabin so a character fits sitting low. Seat tops at z = 2.6 * scale
    (sitting root z = 2.6*scale - 1.5), seats at x = +-1.1*scale, y = 0.2*scale (local)."""
    r = empty(name, loc, rot=(0, 0, rot))
    r.scale = (scale,) * 3
    M = mat(name + "_paint", hexc(color), 0.55, metal=0.3)
    Mr = mat(name + "_rust", hexc("#6a3a22"), 0.9)
    Mg = mat(name + "_glass", hexc("#1a2228"), 0.05, metal=0.0, alpha=0.25)
    box(name + "_body", (4.8, 10, 2.0), (0, 0, 1.6), M, 0.35, parent=r)
    box(name + "_hood", (4.6, 3.0, 0.3), (0, -3.6, 2.7), M, 0.1, parent=r)
    for sx in (-1, 1):
        for sy in (-1.7, 1.7):
            box(f"{name}_pil{sx}{sy}", (0.22, 0.22, 2.8), (sx * 2.2, sy, 4.0), M, 0.05, parent=r)
    box(name + "_roof", (4.7, 3.8, 0.25), (0, 0, 5.45), M, 0.1, parent=r)
    for sx in (-1, 1):
        box(f"{name}_side{sx}", (0.04, 3.2, 2.6), (sx * 2.22, 0, 4.0), Mg, 0.0, parent=r).visible_shadow = False
    box(name + "_wind", (4.2, 0.04, 2.6), (0, -1.72, 4.0), Mg, 0.0, parent=r).visible_shadow = False
    box(name + "_rearw", (4.2, 0.04, 2.6), (0, 1.72, 4.0), Mg, 0.0, parent=r).visible_shadow = False
    Ms = mat("car_seat", hexc("#3a2a24"), 0.9)
    for sx in (-1, 1):
        box(f"{name}_seat{sx}", (1.8, 1.6, 0.5), (sx * 1.1, 0.2, 2.65), Ms, 0.15, parent=r)
        box(f"{name}_back{sx}", (1.8, 0.4, 2.0), (sx * 1.1, 1.15, 3.7), Ms, 0.15, parent=r)
    box(name + "_dash", (4.4, 0.8, 0.7), (0, -1.5, 3.0), mat("car_dash", hexc("#1e1a18"), 0.8), 0.1, parent=r)
    cyl(name + "_wheel", 0.5, 0.1, (1.1, -1.2, 3.6), mat("car_dash", hexc("#1e1a18"), 0.8), 20, rot=(60, 0, 0), parent=r)
    if rust:
        rnd = random.Random(len(name))
        for k in range(8):
            box(f"{name}_r{k}", (rnd.uniform(0.4, 1.2), 0.05, rnd.uniform(0.3, 0.8)),
                (rnd.uniform(-2.0, 2.0), -5.02, rnd.uniform(0.9, 2.2)), Mr, 0.02, parent=r)
            box(f"{name}_rs{k}", (0.05, rnd.uniform(0.6, 1.6), rnd.uniform(0.3, 0.8)),
                (2.42 * (1 if k % 2 else -1), rnd.uniform(-4, 4), rnd.uniform(0.9, 2.2)), Mr, 0.02, parent=r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"{name}_wh{sx}{sy}", 0.9, 0.6, (sx * 2.25, sy * 3.2, 0.9), mat("tire", hexc("#111111"), 0.7), 18,
                rot=(0, 90, 0), parent=r)
    for sx in (-1, 1):
        cyl(f"{name}_hl{sx}", 0.35, 0.1, (sx * 1.6, -5.02, 1.9), mat("hl_dead", hexc("#3a3a30"), 0.3), 16,
            rot=(90, 0, 0), parent=r)
    return r


def flashlight(ch, t_on=None, energy=4000, spot=22, beam=True, beam_strength=0.12, beam_len=14.0):
    """Torch in the right hand, pointing along the arm (raise the arm forward to aim: armR=(85, 0)).
    Spot light + a faint visible beam cone."""
    arm = ch.shR
    cyl(ch.name + "_torch", 0.17, 0.9, (0, -0.05, -1.75), mat("torch_m", hexc("#202020"), 0.3, metal=0.6), 12, parent=arm)
    cyl(ch.name + "_lens", 0.2, 0.06, (0, -0.05, -2.22), mat("torch_lens", (1, 0.97, 0.85), 0.2, emit=(1, 0.95, 0.8),
                                                             estr=30.0), 16, parent=arm)
    lamp = light(ch.name + "_spot", "SPOT", (0, -0.05, -2.3), energy, (1.0, 0.95, 0.8), size=0.1, spot=spot, blend=0.4)
    lamp.parent = arm
    lamp.rotation_euler = (0, 0, 0)
    out = [lamp]
    if beam:
        Mb = D.materials.get("torch_beam")
        if Mb is None:
            Mb = D.materials.new("torch_beam")
            Mb.use_nodes = True
            nt = Mb.node_tree; N, Lk = nt.nodes, nt.links
            for n in list(N):
                if n.type != "OUTPUT_MATERIAL":
                    N.remove(n)
            o = next(n for n in N if n.type == "OUTPUT_MATERIAL")
            em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1, 0.95, 0.8, 1)
            em.inputs["Strength"].default_value = beam_strength
            tr = N.new("ShaderNodeBsdfTransparent")
            add = N.new("ShaderNodeAddShader")
            Lk.new(em.outputs[0], add.inputs[0]); Lk.new(tr.outputs[0], add.inputs[1])
            Lk.new(add.outputs[0], o.inputs["Surface"])
            try:
                Mb.surface_render_method = "BLENDED"
            except Exception:
                pass
        ln = beam_len
        cone = cyl(ch.name + "_beam", math.tan(math.radians(spot / 2)) * ln, ln, (0, -0.05, -2.3 - ln / 2), Mb, 24,
                   parent=arm, r2=0.15)
        cone.visible_shadow = False
        out.append(cone)
    if t_on is not None:
        for ob in out:
            if ob.type == "LIGHT":
                e = ob.data.energy
                ob.data.energy = 0; ob.data.keyframe_insert("energy", frame=F(t_on) - 1)
                ob.data.energy = e; ob.data.keyframe_insert("energy", frame=F(t_on))
            else:
                ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t_on) - 1)
                ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t_on))
    return out
