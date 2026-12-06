"""Block-world sets and shot helpers shared by every part of the "30 dias" video.
Import in a shots.py after `from shotkit import *`:   from rbx import mcsets as MC
Units: 1 block = 1 m. A column of terrain height h has its top block at z=h, so you stand at z=h+1."""
import math, random
import bpy
from mathutils import Vector
from rbx.core import F, Cam, mat, box, light, sfx, empty, D
from rbx import core, fx, voxel as VX

GATE_Y = -12          # fortress: wall on the -Y side (the gate wall)
WALK_Z = 6            # fortress: top of the walkway (hero feet)
CREEP = (0.5, GATE_Y + 2.5, WALK_Z)


# ----------------------------------------------------------------------------------------------- people
def hero_at(loc, yaw=0.0, sword=True, cracked=False, tier="iron", tool=None, name="hero", armour=None):
    """The narrator's character. tool: None | 'sword' | 'pick' | 'axe' (overrides sword). armour: None | iron | diamond | gold."""
    h = VX.Mob(name, f"hero_{armour}" if armour else "hero", loc, yaw=yaw)
    what = tool or ("sword" if sword else None)
    if what:
        h.hold(VX.item(f"{name}_{what}", what, cracked=cracked, tier=tier))
    return h


def idle(m, t0, t1, seed=1, head=True, breathe=True):
    """Small life: head looks around, arms sway. Keeps characters from freezing."""
    rnd = random.Random(seed)
    t = t0
    while t < t1:
        if head and "head" in m.piv:
            m.rot(t, "head", rnd.uniform(-8, 6), 0, rnd.uniform(-25, 25))
        if breathe and "armR" in m.piv:
            a = rnd.uniform(-6, 6)
            m.rot(t, "armR", a, 0, 0); m.rot(t, "armL", -a, 0, 0)
        t += rnd.uniform(0.7, 1.4)
    return m


def graze(m, t0, t1, seed=1):
    """Animal: head down to eat, up again; tiny shuffles."""
    rnd = random.Random(seed)
    t = t0 + rnd.uniform(0, 0.6)
    while t < t1:
        m.rot(t, "head", 0, 0, rnd.uniform(-10, 10))
        m.rot(t + 0.3, "head", 35, 0, 0)
        m.rot(t + 1.0, "head", 30, 0, 0)
        m.rot(t + 1.3, "head", -5, 0, rnd.uniform(-20, 20))
        t += rnd.uniform(1.6, 2.6)
    return m


def wander(m, t0, t1, p0, seed=1, r=2.0, speed=1.2):
    """Walk to a few random points around p0."""
    rnd = random.Random(seed)
    p = Vector(p0); t = t0
    while t < t1 - 0.5:
        q = Vector(p0) + Vector((rnd.uniform(-r, r), rnd.uniform(-r, r), 0))
        dt = max(0.6, (q - p).length / speed)
        t2 = min(t1, t + dt)
        m.walk(t, t2, tuple(p), tuple(p.lerp(q, (t2 - t) / dt)), rate=2.2, swing=28)
        p = p.lerp(q, (t2 - t) / dt)
        t = t2 + rnd.uniform(0.3, 1.0)
        m.at(t, tuple(p), interp="LINEAR")
    return m


def shake(cam, t0, t1, amp=0.03, seed=3, decay=True):
    """Camera shake on the delta channels (does not fight the camera's own keys)."""
    rnd = random.Random(seed)
    ob = cam.ob
    n = max(1, int((t1 - t0) * 30))
    for i in range(n + 1):
        t = t0 + i / 30
        k = amp * ((1 - i / n) ** 1.5 if decay else 1.0)
        ob.delta_rotation_euler = (rnd.uniform(-k, k), rnd.uniform(-k, k) * 0.5, rnd.uniform(-k, k) * 0.6)
        ob.keyframe_insert("delta_rotation_euler", frame=F(t))
    ob.delta_rotation_euler = (0, 0, 0)
    ob.keyframe_insert("delta_rotation_euler", frame=F(t1) + 1)


def bob(cam, t0, t1, amp=0.035, rate=3.6):
    """First-person walk bob on delta_location."""
    ob = cam.ob
    n = int((t1 - t0) * rate * 2)
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / max(1, n)
        ob.delta_location = (amp * 0.4 * (1 if i % 4 < 2 else -1), 0, -amp if i % 2 else 0)
        ob.keyframe_insert("delta_location", frame=F(t))
    ob.delta_location = (0, 0, 0)
    ob.keyframe_insert("delta_location", frame=F(t1) + 1)


def pov_arm(cam, what="sword", tier="iron", cracked=False, block=None):
    """First-person right arm (+ an item or a held block) parented to the camera (camera space: -Z ahead).
    Returns the grip empty: key its rotation_euler for swings (see swing_pov)."""
    grip = core.empty("pov_grip", (0.36, -0.34, -0.75), parent=cam.ob)
    VX.POV.update(cam=cam, grip=grip, what=what, tier=tier, cracked=cracked, block=block)
    core.box("pov_arm", (0.09, 0.09, 0.34), (0.05, -0.04, 0.2), mat("pov_sleeve", (0.30, 0.30, 0.11), rough=0.9),
             bev=0.0, rot=(-110, 0, 20), parent=grip)
    core.box("pov_hand", (0.095, 0.095, 0.09), (0.0, 0.0, 0.0), mat("pov_skin", (0.94, 0.72, 0.55), rough=0.8),
             bev=0.0, rot=(-110, 0, 20), parent=grip)
    if what in ("sword", "pick", "axe"):
        sw = VX.item("pov_item", what, cracked=cracked, px=0.022, tier=tier)
        sw.parent = grip
        sw.location = (0.0, 0.0, 0.0)
        sw.scale = (-1, 1, 1)
        sw.rotation_euler = (math.radians(-80), math.radians(0), math.radians(-35))
    elif block:
        b = VX.cube("pov_block", block, (-0.02, 0.06, -0.08), size=0.16)
        b.parent = grip
        b.rotation_euler = (math.radians(15), math.radians(-20), math.radians(35))
    return grip


def swing_pov(grip, times, sound=True, hard=False):
    VX.POV.setdefault("swings", []).extend((t, hard) for t in times)
    base = grip.rotation_euler.copy()
    for t in times:
        for tt, dx, dz in ((t - 0.12, 0, 0), (t - 0.05, 25, -10), (t + 0.08, -55 if hard else -40, 35), (t + 0.28, 0, 0)):
            grip.rotation_euler = (base[0] + math.radians(dx), base[1], base[2] + math.radians(dz))
            grip.keyframe_insert("rotation_euler", frame=F(tt))
        if sound:
            sfx(t, "whoosh", 0.45)


def mine_block(name, g, p, t0, t1, cam=None, drop=True):
    """Break one grid block between t0 and t1: crack overlay grows, then it pops into a small spinning drop.
    The block must still be in g (it is taken out of the static mesh here)."""
    kind = g[p]
    if not kind:
        return None
    g[p] = None
    c = Vector(p) + Vector((0.5, 0.5, 0.5))
    ob = VX.cube(name, kind, tuple(c))
    ob.keyframe_insert("scale", frame=F(t1) - 1)
    ob.scale = (0.001,) * 3
    ob.keyframe_insert("scale", frame=F(t1))
    # cracks: a dark slightly larger cube that fades in
    cr = core.box(name + "_crack", (1.012, 1.012, 1.012), tuple(c),
                  mat(name + "_crack_m", (0.02, 0.02, 0.02), rough=1, alpha=0.0), bev=0)
    m = cr.data.materials[0]
    try:
        m.surface_render_method = "BLENDED"
    except Exception:
        pass
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for tt, a in ((t0, 0.0), (t1 - 0.03, 0.55)):
        b.inputs["Alpha"].default_value = a
        b.inputs["Alpha"].keyframe_insert("default_value", frame=F(tt))
    cr.hide_render = False; cr.keyframe_insert("hide_render", frame=F(t1) - 1)
    cr.hide_render = True; cr.keyframe_insert("hide_render", frame=F(t1))
    n = int((t1 - t0) / 0.22)
    for i in range(n):
        sfx(t0 + i * 0.22, "thud", 0.25)
    VX.debris(name + "_bits", tuple(c), kind, n=8, t=t1, speed=2.5, up=3, size=0.12, seed=len(name))
    sfx(t1, "place", 0.7)
    if drop:
        d = VX.cube(name + "_drop", kind, tuple(c), size=0.28)
        d.hide_render = True; d.keyframe_insert("hide_render", frame=F(t1) - 1)
        d.hide_render = False; d.keyframe_insert("hide_render", frame=F(t1))
        for k in range(12):
            tt = t1 + k * 0.15
            d.location = (c.x, c.y, c.z - 0.3 + 0.08 * math.sin(k * 0.9) - min(0.15, k * 0.05))
            d.rotation_euler = (0, 0, k * 0.35)
            d.keyframe_insert("location", frame=F(tt)); d.keyframe_insert("rotation_euler", frame=F(tt))
    return ob


def pop_in(obs, t, dur=0.12):
    """Objects appear by scaling up from nothing at t (block placement)."""
    for ob in obs if isinstance(obs, (list, tuple)) else [obs]:
        s0 = tuple(ob.scale)
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t) - 1)
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t))
        ob.scale = (0.01, 0.01, 0.01); ob.keyframe_insert("scale", frame=F(t))
        ob.scale = s0; ob.keyframe_insert("scale", frame=F(t + dur))


def place_blocks(prefix, g, cells, t0, t1, cull_extra=None, sound=True):
    """Blocks that appear one by one between t0 and t1 (they are NOT in g's static mesh: call before VX.build
    with the same g; this removes them from g and builds each as its own object)."""
    cells = [p for p in cells if g[p]]
    kinds = [g[p] for p in cells]
    for p in cells:
        g[p] = None
    n = max(1, len(cells))
    for i, (p, k) in enumerate(zip(cells, kinds)):
        t = t0 + (t1 - t0) * i / n
        ob = VX.cube(f"{prefix}{i}", k, tuple(Vector(p) + Vector((0.5, 0.5, 0.5))))
        pop_in(ob, t)
        VX.PLACED.append((t, tuple(Vector(p) + Vector((0.5, 0.5, 0.5))), k))
        if sound and i % 2 == 0:
            sfx(t, "place", 0.35)
    return cells


def blast(g, cells, t, center, push=6.0, up=5.0, seed=5, life=1.6):
    """Take blocks out of the grid now; they sit still as loose cubes until t, then fly away from center."""
    rnd = random.Random(seed)
    loose = []
    for p in cells:
        kind = g[p]
        if not kind:
            continue
        g[p] = None
        c = Vector(p) + Vector((0.5, 0.5, 0.5))
        ob = VX.cube(f"bl_{p[0]}_{p[1]}_{p[2]}", kind, tuple(c))
        ob.keyframe_insert("location", frame=F(t)); ob.keyframe_insert("rotation_euler", frame=F(t))
        d = (c - Vector(center)); d.z = 0
        d = d.normalized() if d.length > 0.01 else Vector((0, -1, 0))
        v = d * push * rnd.uniform(0.6, 1.2) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), up * rnd.uniform(0.6, 1.2)))
        L = life * rnd.uniform(0.8, 1.1)
        for s_ in range(1, 7):
            tt = L * s_ / 6
            ob.location = c + v * tt + Vector((0, 0, -7 * tt * tt))
            ob.keyframe_insert("location", frame=F(t + tt))
            ob.rotation_euler = (tt * rnd.uniform(3, 8), tt * rnd.uniform(3, 8), tt * rnd.uniform(-3, 3))
            ob.keyframe_insert("rotation_euler", frame=F(t + tt))
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t + L))
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t + L) - 1)
        loose.append(ob)
    return loose


def explosion(name, c, t, cam=None, big=1.0):
    VX.puffs(name, c, t, n=int(20 * big), radius=3.5 * big, life=1.2, size=1.1 * big)
    VX.flash_light(name + "L", (c[0], c[1] - 1, c[2] + 1.5), t, energy=600000 * big, dur=0.45)
    VX.debris(name + "D", c, "dirt", n=12, t=t, speed=7, up=6, seed=3)
    if cam:
        shake(cam, t, t + 1.0, amp=0.07 * big, seed=8)
    sfx(t - 0.03, "boom", 1.3)


def white_flash(cam, t, peak=60.0, dur=0.25, name="wf"):
    flash = fx.white_flash(name, cam.ob, 0, 0)
    m = flash.data.materials[0]
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for tt, v in ((t - 0.02, 0.0), (t, peak), (t + dur, 0.0)):
        b.inputs["Emission Strength"].default_value = v
        b.inputs["Emission Strength"].keyframe_insert("default_value", frame=F(tt))
    flash.hide_render = True; flash.keyframe_insert("hide_render", frame=F(t) - 1)
    flash.hide_render = False; flash.keyframe_insert("hide_render", frame=F(t))
    flash.hide_render = True; flash.keyframe_insert("hide_render", frame=F(t + dur))
    return flash


def fade(t0, t1, ev0=0.0, ev1=-9.0):
    """Exposure ramp (fade to / from black)."""
    vs = bpy.context.scene.view_settings
    vs.exposure = ev0; vs.keyframe_insert("exposure", frame=F(t0))
    vs.exposure = ev1; vs.keyframe_insert("exposure", frame=F(t1))


# ----------------------------------------------------------------------------------------------- land
def land(g, x0, y0, x1, y1, hfun, depth=3, top="grass", under="dirt", stone_below=4):
    """Generic heightfield: hfun(x, y) -> int height of the top block."""
    H = {}
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            h = int(round(hfun(x, y)))
            H[(x, y)] = h
            g[x, y, h] = top(x, y, h) if callable(top) else top
            for z in range(h - depth, h):
                g[x, y, z] = under if z > h - stone_below else "stone"
    return H


def hills(seed=3, base=0, amp=4.0, scale=0.06, mountains=None, flat=None):
    """Height function: rolling hills; mountains=(cx, cy, r, height) raises a big peak area;
    flat=[(cx, cy, r, h), ...] flattens discs (soft edges)."""
    n1, n2, n3 = VX._vnoise(seed), VX._vnoise(seed + 9), VX._vnoise(seed + 21)

    def h(x, y):
        v = base + amp * (n1(x * scale, y * scale) - 0.5) * 2 + 1.5 * (n2(x * scale * 3, y * scale * 3) - 0.5)
        if mountains:
            for (cx, cy, r, mh) in ([mountains] if isinstance(mountains[0], (int, float)) else mountains):
                d = math.hypot(x - cx, y - cy)
                if d < r:
                    k = (1 - d / r) ** 1.4
                    v += mh * k * (0.75 + 0.5 * n3(x * 0.09, y * 0.09))
        for (cx, cy, r, fh) in (flat or []):
            d = math.hypot(x - cx, y - cy)
            k = min(1.0, max(0.0, (d - r) / 7.0))
            v = fh + (v - fh) * k
        return v
    return h


def mountain_top(x, y, h):
    return "stone" if h >= 16 else "grass"


def river(g, H, pts, width=3.0, level=0, bank=1):
    """Carve a river along a polyline of (x, y): water at `level` (top block), sand banks."""
    def dist(x, y):
        best = 1e9
        for a, b in zip(pts, pts[1:]):
            ax, ay = a; bx, by = b
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy or 1
            k = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L2))
            best = min(best, math.hypot(x - ax - k * dx, y - ay - k * dy))
        return best
    for (x, y), h in list(H.items()):
        d = dist(x, y)
        if d < width:
            for z in range(level - 2, h + 1):
                g[x, y, z] = None
            g[x, y, level - 2] = "sand"
            g[x, y, level - 1] = "water" if d < width - 1 else "sand"
            g[x, y, level] = "water" if d < width - 0.6 else None
            H[(x, y)] = level - 1
        elif d < width + bank:
            for z in range(level + 1, h + 1):
                g[x, y, z] = None
            g[x, y, level] = "sand"
            H[(x, y)] = level


def trees(g, H, density=0.02, seed=4, keep_clear=None, kind="oak", near=None):
    rnd = random.Random(seed)
    for (x, y), h in sorted(H.items()):
        if keep_clear and keep_clear(x, y):
            continue
        if g[x, y, h] != "grass":
            continue
        d = density if not near else density * near(x, y)
        if rnd.random() < d:
            (dark_tree if kind == "dark" else VX.tree)(g, x, y, h + 1, rnd)


def dark_tree(g, x, y, z, rnd=None):
    """Dark oak: 2x2 trunk, wide flat canopy."""
    rnd = rnd or random
    th = rnd.randint(5, 7)
    for k in range(th):
        for dx in (0, 1):
            for dy in (0, 1):
                g[x + dx, y + dy, z + k] = "dark_log"
    top = z + th
    for dz in (-1, 0, 1):
        r = 3 if dz < 1 else 2
        for dx in range(-r, r + 2):
            for dy in range(-r, r + 2):
                if abs(dx - 0.5) + abs(dy - 0.5) > r + 1.2:
                    continue
                if g[x + dx, y + dy, top + dz] is None:
                    g[x + dx, y + dy, top + dz] = "dark_leaves"


def grass_tufts(g, H, density=0.06, seed=7, keep_clear=None, flowers=0.15):
    rnd = random.Random(seed)
    for (x, y), h in H.items():
        if keep_clear and keep_clear(x, y):
            continue
        if g[x, y, h] == "grass" and g[x, y, h + 1] is None and rnd.random() < density:
            g[x, y, h + 1] = "flower" if rnd.random() < flowers else "tall_grass"


def ground_z(H, x, y):
    return H.get((int(math.floor(x)), int(math.floor(y))), 0) + 1


# ----------------------------------------------------------------------------------------------- builds
def box_hut(g, x0, y0, z, w=5, d=4, h=3, kind="dirt", door=(2, 0), window=None, roof=None):
    """Hollow box house. door=(dx, side 0=-Y) gap 2 high. Returns interior centre."""
    for x in range(x0, x0 + w):
        for y in range(y0, y0 + d):
            for k in range(h):
                edge = x in (x0, x0 + w - 1) or y in (y0, y0 + d - 1)
                if edge:
                    g[x, y, z + k] = kind
            g[x, y, z + h] = roof or kind
    dx = door[0]
    g[x0 + dx, y0, z] = None; g[x0 + dx, y0, z + 1] = None
    if window:
        for (wx, wy, wz) in window:
            g[wx, wy, wz] = "glass"
    return (x0 + w / 2, y0 + d / 2, z)


def house(g, x0, y0, z, w=7, d=6, h=4, wall="planks", frame="log", roof="dark_planks", door_dx=3, beds=0):
    """Village house: log corners, plank walls, glass windows, stepped roof, door on -Y."""
    for x in range(x0, x0 + w):
        for y in range(y0, y0 + d):
            g[x, y, z - 1] = "cobble"
            for k in range(h):
                corner = x in (x0, x0 + w - 1) and y in (y0, y0 + d - 1)
                edge = x in (x0, x0 + w - 1) or y in (y0, y0 + d - 1)
                if corner:
                    g[x, y, z + k] = frame
                elif edge:
                    g[x, y, z + k] = "cobble" if k == 0 else wall
    for x in range(x0 + 1, x0 + w - 1, 2):                    # windows
        for y in (y0, y0 + d - 1):
            g[x, y, z + 1] = "glass"
    for y in range(y0 + 2, y0 + d - 2, 2):
        for x in (x0, x0 + w - 1):
            g[x, y, z + 1] = "glass"
    g[x0 + door_dx, y0, z] = "door"; g[x0 + door_dx, y0, z + 1] = "door"
    for k in range((d + 1) // 2 + 1):                          # gable roof along X
        for x in range(x0 - 1, x0 + w + 1):
            for y in (y0 - 1 + k, y0 + d - k):
                g[x, y, z + h + k] = roof
        if y0 - 1 + k >= y0 + d - k:
            break
    return (x0 + door_dx + 0.5, y0 - 0.5, z)


def farm_plot(g, x0, y0, z, w=6, d=5, crop="wheat", water=True):
    for x in range(x0, x0 + w):
        for y in range(y0, y0 + d):
            g[x, y, z] = "farmland"
            g[x, y, z + 1] = crop if not (water and x == x0 + w // 2) else None
        if water:
            pass
    if water:
        for y in range(y0, y0 + d):
            g[x0 + w // 2, y, z] = "water"
    for x in range(x0 - 1, x0 + w + 1):                        # log border
        for y in (y0 - 1, y0 + d):
            g[x, y, z] = "log"
    for y in range(y0, y0 + d):
        for x in (x0 - 1, x0 + w):
            g[x, y, z] = "log"


def well(g, x0, y0, z):
    for x in range(x0, x0 + 4):
        for y in range(y0, y0 + 4):
            edge = x in (x0, x0 + 3) or y in (y0, y0 + 3)
            g[x, y, z] = "cobble" if edge else "water"
            g[x, y, z - 1] = "cobble"
    for (x, y) in ((x0, y0), (x0 + 3, y0), (x0, y0 + 3), (x0 + 3, y0 + 3)):
        g[x, y, z + 1] = "planks"; g[x, y, z + 2] = "planks"
    for x in range(x0, x0 + 4):
        for y in range(y0, y0 + 4):
            g[x, y, z + 3] = "cobble"


def path(g, H, pts, width=1.2, kind="gravel"):
    for (x, y), h in H.items():
        for a, b in zip(pts, pts[1:]):
            ax, ay = a; bx, by = b
            dx, dy = bx - ax, by - ay
            L2 = dx * dx + dy * dy or 1
            k = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L2))
            if math.hypot(x - ax - k * dx, y - ay - k * dy) < width and g[x, y, h] == "grass":
                g[x, y, h] = kind
                if g[x, y, h + 1] in ("tall_grass", "flower"):
                    g[x, y, h + 1] = None


# ----------------------------------------------------------------------------------------------- fortress
def fortress_world(mode="night", damaged=True, seed=4, sun=(28, -30), torches=True, edit=None):
    """The fortress of the intro and the late days (same layout everywhere)."""
    g = VX.Grid()
    VX.terrain(g, -64, -64, 64, 64, base=0, amp=5, flat=(0, -6, 30, 0), trees=0.012, seed=seed,
               keep_clear=lambda x, y: abs(x) < 26 and -44 < y < 22)
    info = VX.fortress(g, 0, 0, 1, half=12, wall_h=5)
    for x in range(-11, 12):
        for y in range(-11, 12):
            if g[x, y, 0] in ("grass", None):
                g[x, y, 0] = "gravel" if (x * 7 + y * 3) % 11 == 0 else "grass"
    for x, y in ((6, 6), (7, 6), (-7, 7)):
        g[x, y, 1] = "chest"; g.front[(x, y, 1)] = "chest_front"
    for x in range(-9, -4):
        for y in range(5, 9):
            g[x, y, 0] = "farmland"
    if damaged:
        rnd = random.Random(seed)
        for (x0, y0, x1, y1) in ((12, -4, 12, 2), (-12, 3, -12, 7), (-8, 12, -3, 12)):
            for x in range(x0, x1 + 1):
                for y in range(y0, y1 + 1):
                    for z in range(1, 7):
                        if z > 1 + rnd.randint(0, 3) and rnd.random() < 0.85:
                            g[x, y, z] = None
        for _ in range(26):
            x, y = rnd.randint(-12, 12), rnd.choice((-12, 12))
            if g[x, y, 3]:
                g[x, y, 3] = "cracked"
    for x in range(-10, 11):
        g[x, GATE_Y + 2, WALK_Z - 1] = "planks"
    if edit:
        edit(g)
    VX.build(g, "world")
    sunob, to_sun = VX.sky(mode, *sun, haze=(40, 110) if mode == "night" else (60, 160))
    if torches and mode == "night":
        pts = [(-13.5, GATE_Y - 0.5, 4.0), (13.5, GATE_Y - 0.5, 4.0), (-2.5, GATE_Y - 0.6, 5.2), (2.5, GATE_Y - 0.6, 5.2),
               (-6, -3.6, 3.0), (6, 9, 2.0), (-13.5, 13.5, 4.0), (13.5, 13.5, 4.0)]
        pts += [(-9, -21, 1.5), (8, -24, 1.5), (-2, -31, 1.5), (14, -33, 1.5), (-15, -29, 1.5)]
        for i, p in enumerate(pts):
            if p[2] == 1.5:
                core.box(f"post{i}", (0.2, 0.2, 1.4), (p[0], p[1], 1.7), mat("post_m", (0.3, 0.2, 0.1)), bev=0)
                p = (p[0], p[1], 2.6)
            VX.torch(f"torch{i}", p, energy=90 if i < 4 else 160 if p[2] == 1.5 else 60)
        fire = [(12.5, -1, 2.5), (-12.5, 5, 2.5), (-5, 12.5, 2.5)]
        if damaged:
            for i, p in enumerate(fire):
                fx.fire_cluster(f"wf{i}", p, spread=(1.2, 1.2, 0), n=4, h=(1.4, 2.6), w=(0.9, 1.5), seed=i + 3)
                light(f"wfl{i}", "POINT", (p[0], p[1], p[2] + 1.5), energy=900, color=(1, 0.45, 0.15), size=1.0)
    return g, info


def horde(n=34, seed=7, y_range=(-34, -15), x_range=(-14, 14), t_walk=(0, 25), rate=1.8, target_y=-13.2,
          kinds=None, prefix="z"):
    """Mobs shuffling toward the gate wall (arms out). kinds: list to cycle through."""
    rnd = random.Random(seed)
    zs = []
    for i in range(n):
        x = rnd.uniform(*x_range); y = rnd.uniform(*y_range)
        kind = kinds[i % len(kinds)] if kinds else ("skeleton" if i % 7 == 3 else "zombie")
        z = VX.Mob(f"{prefix}{i}", kind, (x, y, 1), yaw=rnd.uniform(-20, 20))
        t0, t1 = t_walk
        y1 = max(target_y - rnd.uniform(0, 1.5), y + (t1 - t0) * rnd.uniform(0.7, 1.1))
        z.walk(t0, t1, (x, y, 1), (x + rnd.uniform(-1, 1), min(y1, target_y - rnd.uniform(0, 2.0)), 1),
               rate=rate * rnd.uniform(0.85, 1.15), swing=30, zombie=z.kind == "zombie", face=False)
        z.at(t0, yaw=180 + rnd.uniform(-15, 15))
        zs.append(z)
    return zs


def ring(n=26, seed=11, r=(17, 30), t=(0, 25)):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(*r)
        p = Vector((math.cos(a) * d, math.sin(a) * d, 1))
        q = Vector((p.x * 14.5 / d, p.y * 14.5 / d, 1))
        kind = "skeleton" if i % 5 == 1 else "zombie"
        m = VX.Mob(f"r{i}", kind, tuple(p))
        m.walk(t[0], t[1], tuple(p), tuple(p.lerp(q, 0.55)), rate=1.7, swing=30, zombie=kind == "zombie")
        out.append(m)
    return out


def pound(m, t0, t1, rate=3.0):
    """Zombie hammering at a door: arms forward, bobbing."""
    n = max(1, int((t1 - t0) * rate * 2))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        a = -100 if i % 2 else -70
        m.rot(t, "armR", a); m.rot(t, "armL", -170 - a)


# ----------------------------------------------------------------------------------------------- the overworld map
# One map for the early days so places stay put between shots:
#   spawn meadow (0, 0) . river along y~16 . shelter (5, 10) on the south bank . mountains in the west
#   village around (48, -4) . dark forest from x~72 . stone hills / cave mouth south (0, -40)
RIVER = [(-90, 22), (-50, 18), (-20, 16), (5, 17), (30, 15), (60, 18), (100, 14)]
SHELTER = (4, 9)          # x0, y0 of the 5x4 dirt hut (door on -Y)
VILLAGE = (48, -4)


def overworld(bounds=(-50, -40, 50, 45), seed=12, mode="day", sun=(40, -30), haze=None, tufts=True,
              shelter=False, village=False, dark_forest=False, edit=None, tree_density=0.03, clear=None,
              animals=0, t_anim=(0, 10), build=True):
    """Build the shared overworld (only the given bounds). Returns (g, H, extras dict)."""
    x0, y0, x1, y1 = bounds
    vx, vy = VILLAGE
    hf = hills(seed, base=0, amp=3.0, scale=0.05,
               mountains=[(-70, 40, 38, 26), (-40, 70, 30, 18), (20, 75, 30, 14)],
               flat=[(0, 0, 9, 0), (SHELTER[0] + 2, SHELTER[1] + 2, 5, 0), (vx, vy, 20, 0)])
    g = VX.Grid()
    H = land(g, x0, y0, x1, y1, hf, top=lambda x, y, h: "stone" if h >= 14 else "grass")
    river(g, H, RIVER, width=3.4, level=0)
    ex = {}
    keep = []
    if shelter:
        keep.append(lambda x, y: SHELTER[0] - 3 <= x <= SHELTER[0] + 8 and SHELTER[1] - 4 <= y <= SHELTER[1] + 6)
    if village:
        keep.append(lambda x, y: abs(x - vx) < 22 and abs(y - vy) < 20)
    keep.append(lambda x, y: math.hypot(x, y) < 7)
    if clear:
        keep.append(clear)
    kc = lambda x, y: any(k(x, y) for k in keep)
    df = lambda x, y: x > 72
    fn = VX._vnoise(seed + 40)
    trees(g, H, density=tree_density, seed=seed, keep_clear=lambda x, y: kc(x, y) or df(x, y),
          near=lambda x, y: 1.0 if fn(x * 0.07, y * 0.07) > 0.62 else 0.1)
    if dark_forest:
        trees(g, H, density=0.09, seed=seed + 3, keep_clear=lambda x, y: not df(x, y) or kc(x, y), kind="dark")
    if tufts:
        grass_tufts(g, H, keep_clear=kc)
    if shelter:
        sx, sy = SHELTER
        for x in range(sx - 1, sx + 6):
            for y in range(sy - 1, sy + 5):
                for z in range(1, 6):
                    g[x, y, z] = None
                g[x, y, 0] = "grass"; H[(x, y)] = 0
        if shelter in (True, "done", "lit", "bed"):
            box_hut(g, sx, sy, 1, w=5, d=4, h=3, kind="dirt", door=(2, 0))
            g[sx + 1, sy + 2, 1] = "crafting"
            if shelter == "bed":
                g[sx + 3, sy + 1, 1] = "bed"; g[sx + 3, sy + 2, 1] = "bed"
        ex["shelter_door"] = (sx + 2.5, sy - 0.5, 1)
    if village:
        ex["doors"] = []
        for (hx, hy, w, d) in ((vx - 14, vy + 4, 7, 6), (vx - 3, vy + 7, 8, 6), (vx + 9, vy + 3, 7, 7),
                               (vx - 12, vy - 12, 6, 5), (vx + 8, vy - 12, 7, 6)):
            ex["doors"].append(house(g, hx, hy, 1, w=w, d=d, h=4, door_dx=w // 2))
        farm_plot(g, vx - 4, vy - 14, 0, w=7, d=5, crop="wheat")
        farm_plot(g, vx + 1, vy - 22, 0, w=6, d=4, crop="carrots")
        farm_plot(g, vx - 9, vy - 22, 0, w=6, d=4, crop="potatoes")
        well(g, vx - 1, vy - 3, 1)
        path(g, H, [(vx - 25, vy), (vx + 20, vy)], 1.3)
        path(g, H, [(vx + 1, vy - 25), (vx + 1, vy + 8)], 1.3)
        for i, (cx, cy) in enumerate(((vx + 4, vy + 1), (vx - 6, vy + 1))):
            g[cx, cy, 1] = "chest"; g.front[(cx, cy, 1)] = "chest_front"
        g[vx + 3, vy - 8, 1] = "hay"; g[vx + 3, vy - 7, 1] = "hay"; g[vx + 3, vy - 8, 2] = "hay"
    if edit:
        edit(g, H)
    if build:
        VX.build(g, "world")
    hz = haze or ((50, 160) if mode == "day" else (30, 110) if mode == "night" else (45, 140))
    ex["sun"], ex["to_sun"] = VX.sky(mode, *sun, haze=hz)
    if animals:
        rnd = random.Random(seed + 5)
        ex["animals"] = []
        for i in range(animals):
            for _ in range(30):
                x, y = rnd.uniform(x0 + 4, x1 - 4), rnd.uniform(y0 + 4, y1 - 4)
                h = H.get((int(x), int(y)))
                if h is not None and g[int(x), int(y), h] == "grass" and g[int(x), int(y), h + 1] in (None, "tall_grass", "flower") \
                        and not kc(x, y):
                    break
            kind = ("pig", "cow", "sheep", "sheep")[i % 4]
            m = VX.Mob(f"an{i}", kind, (x, y, h + 1), yaw=rnd.uniform(0, 360))
            if i % 2:
                graze(m, *t_anim, seed=i)
            else:
                wander(m, *t_anim, (x, y, h + 1), seed=i, r=1.5, speed=0.8)
            ex["animals"].append(m)
    return g, H, ex


# ----------------------------------------------------------------------------------------------- caves
def _h3(x, y, z, seed):
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + seed * 144665) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def noise3(seed=1, s=0.12):
    """Smooth 3D value noise in 0..1."""
    def f(x, y, z):
        x, y, z = x * s, y * s, z * s
        xi, yi, zi = math.floor(x), math.floor(y), math.floor(z)
        xf, yf, zf = x - xi, y - yi, z - zi
        u, v, w = (xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf), zf * zf * (3 - 2 * zf))
        acc = 0.0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    k = (u if dx else 1 - u) * (v if dy else 1 - v) * (w if dz else 1 - w)
                    acc += k * _h3(xi + dx, yi + dy, zi + dz, seed)
        return acc
    return f


def cavern(g, c=(0, 0, 0), size=(40, 34, 20), seed=3, lava=True, water=True, ores=True, deep=False,
           tunnel_to=None, ravine=False):
    """A big lit-by-lava cavern carved out of a stone block. Floor near c.z. Returns floor height map + spots."""
    cx, cy, cz = c
    sx, sy, sz = size
    n = noise3(seed, 0.11)
    rnd = random.Random(seed)
    base = "deepslate" if deep else "stone"
    floor = {}
    for x in range(cx - sx // 2 - 3, cx + sx // 2 + 4):
        for y in range(cy - sy // 2 - 3, cy + sy // 2 + 4):
            dx, dy = (x - cx) / (sx / 2), (y - cy) / (sy / 2)
            r2 = dx * dx + dy * dy
            fl = cz + int(3 * (n(x, y, 0) - 0.5) * 2 + (r2 * 3))
            ce = cz + int(sz * (1 - 0.65 * r2) + 4 * (n(x, y, 40) - 0.5))
            if ravine and abs(dx) < 0.18:
                fl = cz - 14
            for z in range(cz - 16 if ravine else cz - 4, cz + sz + 4):
                inside = r2 < 1.0 and fl < z < ce
                if not inside:
                    if g[x, y, z] is None:
                        g[x, y, z] = base
            if r2 < 1.0:
                floor[(x, y)] = fl
    spots = {"lava": [], "ore": [], "fall": None}
    if lava:
        lx, ly = cx + int(sx * 0.18), cy - int(sy * 0.12)
        for x in range(lx - 5, lx + 6):
            for y in range(ly - 4, ly + 5):
                if (x - lx) ** 2 / 25 + (y - ly) ** 2 / 16 < 1 and (x, y) in floor:
                    f = floor[(x, y)]
                    g[x, y, f] = "lava"; g[x, y, f - 1] = "magma"
                    spots["lava"].append((x, y, f))
    if ravine:
        for (x, y), f in floor.items():
            if f <= cz - 14:
                g[x, y, f] = "lava"
    if water:
        wx, wy = cx - int(sx * 0.3), cy + int(sy * 0.3)
        if (wx, wy) in floor:
            for z in range(floor[(wx, wy)] + 1, cz + sz + 2):
                g[wx, wy, z] = "water"; g[wx + 1, wy, z] = "water"
            for x in range(wx - 2, wx + 4):
                for y in range(wy - 2, wy + 3):
                    if (x, y) in floor:
                        g[x, y, floor[(x, y)]] = "water"
            spots["fall"] = (wx + 1, wy + 0.5, floor[(wx, wy)] + 1)
    if ores:
        kinds = ["coal_ore"] * 6 + ["iron_ore"] * 4 + ["diamond_ore"] * (2 if deep else 1)
        for p in list(g.b.keys()):
            if g.b.get(p) != base:
                continue
            x, y, z = p
            if abs(x - cx) > sx // 2 + 1 or abs(y - cy) > sy // 2 + 1:
                continue
            exposed = any(g[x + a, y + b, z + c_] is None for a, b, c_ in ((1, 0, 0), (-1, 0, 0), (0, 1, 0),
                                                                          (0, -1, 0), (0, 0, 1), (0, 0, -1)))
            if exposed and rnd.random() < 0.035:
                k = rnd.choice(kinds)
                g[p] = k
                spots["ore"].append((p, k))
    return floor, spots


def cave_lights(spots, floor, c, energy=1.0, torches=()):
    """Lava glow + torches. Caves are dark: these are the only light."""
    for i, (x, y, z) in enumerate(spots["lava"][::9]):
        light(f"lavaL{i}", "POINT", (x + 0.5, y + 0.5, z + 2), energy=2500 * energy, color=(1, 0.42, 0.12), size=2.5)
    for i, p in enumerate(torches):
        VX.torch(f"ctorch{i}", p, energy=120 * energy)
    # very faint blue fill so the rock reads
    sd = D.lights.new("cavefill", "SUN"); sd.energy = 0.06 * energy; sd.color = (0.55, 0.65, 1.0)
    so = D.objects.new("cavefill", sd); bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(30), 0, math.radians(40))


# ----------------------------------------------------------------------------------------------- nether
def nether_land(g, bounds=(-40, -40, 40, 40), seed=8, lava_level=0, fortress=False):
    """Netherrack cliffs over a lava sea, soul sand patches, glowstone and magma."""
    x0, y0, x1, y1 = bounds
    hf = hills(seed, base=4, amp=9.0, scale=0.07)
    n = noise3(seed + 2, 0.15)
    rnd = random.Random(seed)
    H = {}
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            h = int(round(hf(x, y)))
            if n(x, y, 0) > 0.62:
                h += int((n(x, y, 0) - 0.62) * 40)                 # spires
            H[(x, y)] = h
            for z in range(lava_level - 2, h + 1):
                g[x, y, z] = "netherrack"
            if h <= lava_level:
                for z in range(h + 1, lava_level + 1):
                    g[x, y, z] = "lava"
                H[(x, y)] = lava_level
            elif n(x, y, 20) > 0.7:
                g[x, y, h] = "soul_sand"
            elif rnd.random() < 0.01:
                g[x, y, h] = "magma"
    for _ in range(18):
        x, y = rnd.randint(x0, x1), rnd.randint(y0, y1)
        h = H[(x, y)]
        if h > lava_level + 6:
            for k in range(3):
                g[x + rnd.randint(-1, 1), y + rnd.randint(-1, 1), h + 1 + k] = "glowstone"
    return H


def nether_bridge(g, x0, x1, y, z, w=3):
    """Nether-brick bridge along X with railings and pillars down into the lava."""
    for x in range(x0, x1 + 1):
        for dy in range(-(w // 2), w // 2 + 1):
            g[x, y + dy, z] = "nether_bricks"
        g[x, y - w // 2 - 1, z + 1] = "nether_bricks"; g[x, y + w // 2 + 1, z + 1] = "nether_bricks"
        if x % 9 == 0:
            for zz in range(z - 12, z):
                for dy in range(-(w // 2), w // 2 + 1):
                    g[x, y + dy, zz] = "nether_bricks"


def nether_portal(g, x, y, z, w=4, h=5, axis="x"):
    """Obsidian frame with the purple portal inside. Returns the centre of the portal plane."""
    for i in range(w):
        for k in range(h):
            edge = i in (0, w - 1) or k in (0, h - 1)
            p = (x + i, y, z + k) if axis == "x" else (x, y + i, z + k)
            g[p] = "obsidian" if edge else "portal"
    return (x + w / 2, y + 0.5, z + h / 2) if axis == "x" else (x + 0.5, y + w / 2, z + h / 2)


# ----------------------------------------------------------------------------------------------- the end
def end_island(g, r=34, seed=9, pillars=8):
    """End stone island in the void with obsidian pillars (crystal spots returned) and the exit portal."""
    n = VX._vnoise(seed)
    rnd = random.Random(seed)
    H = {}
    for x in range(-r - 6, r + 7):
        for y in range(-r - 6, r + 7):
            d = math.hypot(x, y) / r + 0.25 * (n(x * 0.08, y * 0.08) - 0.5)
            if d < 1:
                h = int(2 * (n(x * 0.05 + 7, y * 0.05) - 0.5) * 2)
                depth = int(10 * (1 - d) ** 0.7) + 2
                for z in range(h - depth, h + 1):
                    g[x, y, z] = "end_stone"
                H[(x, y)] = h
    tops = []
    for i in range(pillars):
        a = 2 * math.pi * i / pillars
        px, py = int(math.cos(a) * r * 0.62), int(math.sin(a) * r * 0.62)
        rad = 2 + (i % 3 == 0)
        ph = 16 + (i * 7) % 14
        for x in range(px - rad, px + rad + 1):
            for y in range(py - rad, py + rad + 1):
                if (x - px) ** 2 + (y - py) ** 2 <= rad * rad + 1:
                    for z in range(-2, ph):
                        g[x, y, z] = "obsidian"
        g[px, py, ph] = "bedrock"
        tops.append((px + 0.5, py + 0.5, ph + 1.6))
    for x in range(-3, 4):                                         # exit portal bowl
        for y in range(-3, 4):
            if x * x + y * y <= 10:
                g[x, y, 0] = "bedrock"
    for z in range(1, 5):
        g[0, 0, z] = "bedrock"
    return H, tops


def crystal(name, loc, t0=0.0, t1=10.0):
    """End crystal: glowing pink cube in a spinning cage."""
    core_ = core.box(name, (0.7, 0.7, 0.7), loc, mat("crystal_m", (1, 0.45, 0.85), emit=(1, 0.4, 0.85), estr=12), bev=0)
    cage = core.box(name + "_cage", (1.2, 1.2, 1.2), loc, mat("cage_m", (0.8, 0.85, 1.0), rough=0.1, alpha=0.25), bev=0)
    for ob, sp in ((core_, 2.5), (cage, -1.6)):
        ob.rotation_euler = (math.radians(45), math.radians(35), 0); ob.keyframe_insert("rotation_euler", frame=F(t0))
        ob.rotation_euler = (math.radians(45), math.radians(35), sp * (t1 - t0)); ob.keyframe_insert("rotation_euler", frame=F(t1))
        for fc in core.fcurves(ob.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    l = light(name + "_L", "POINT", loc, energy=400, color=(1, 0.45, 0.85), size=0.5)
    return core_, cage, l


def end_lights():
    for i, (x, y) in enumerate(((20, -25), (-25, 15))):
        light(f"endfill{i}", "AREA", (x, y, 40), energy=40000, color=(0.7, 0.6, 1.0), size=30)


class Dragon:
    """Big blocky black dragon. Root faces -Y; wings flap; neck and tail follow by delay."""

    def __init__(self, name="dragon", loc=(0, 0, 20), yaw=0.0, scale=1.0):
        self.root = core.empty(name, loc, size=1)
        self.root.rotation_euler = (0, 0, math.radians(yaw))
        self.root.scale = (scale,) * 3
        body_m = mat("dragon_m", (0.06, 0.05, 0.07), rough=0.7)
        dark_m = mat("dragon_d", (0.12, 0.1, 0.13), rough=0.8)
        eye_m = mat("dragon_eye", (0.8, 0.3, 1.0), emit=(0.85, 0.35, 1.0), estr=25)
        R = self.root
        self.body = core.box(name + "_body", (2.4, 5.0, 2.2), (0, 0, 0), body_m, bev=0, parent=R)
        for k in range(4):                                          # spine plates
            core.box(f"{name}_sp{k}", (0.3, 0.6, 0.6), (0, -1.6 + k * 1.1, 1.4), dark_m, bev=0, parent=R)
        self.neck = []
        par, off = R, (0, -2.7, 0.6)
        for k in range(4):
            e = core.empty(f"{name}_n{k}", off, parent=par, size=0.3)
            core.box(f"{name}_nb{k}", (1.0, 1.1, 1.0), (0, -0.5, 0), body_m, bev=0, parent=e)
            self.neck.append(e); par, off = e, (0, -1.1, 0)
        self.head = core.empty(name + "_head", (0, -1.1, 0), parent=par, size=0.3)
        core.box(name + "_skull", (1.6, 2.0, 1.2), (0, -1.0, 0.1), body_m, bev=0, parent=self.head)
        core.box(name + "_snout", (1.1, 1.4, 0.6), (0, -2.6, -0.05), body_m, bev=0, parent=self.head)
        self.jaw = core.empty(name + "_jawp", (0, -1.8, -0.4), parent=self.head, size=0.2)
        core.box(name + "_jaw", (1.0, 1.6, 0.35), (0, -0.8, -0.1), dark_m, bev=0, parent=self.jaw)
        for sx in (-1, 1):
            core.box(f"{name}_eye{sx}", (0.12, 0.35, 0.18), (sx * 0.8, -1.5, 0.35), eye_m, bev=0, parent=self.head)
            core.box(f"{name}_horn{sx}", (0.25, 0.25, 0.7), (sx * 0.5, -0.4, 0.9), dark_m, bev=0, parent=self.head)
        self.tail = []
        par, off = R, (0, 2.6, 0.2)
        for k in range(8):
            e = core.empty(f"{name}_t{k}", off, parent=par, size=0.3)
            s_ = 0.9 - k * 0.07
            core.box(f"{name}_tb{k}", (s_, 1.1, s_), (0, 0.55, 0), body_m, bev=0, parent=e)
            core.box(f"{name}_tp{k}", (0.15, 0.5, 0.4), (0, 0.55, s_ / 2 + 0.15), dark_m, bev=0, parent=e)
            self.tail.append(e); par, off = e, (0, 1.1, 0)
        self.wings = []
        wing_m = mat("dragon_w", (0.1, 0.08, 0.12), rough=0.9)
        for sx in (-1, 1):
            sh = core.empty(f"{name}_wing{sx}", (sx * 1.2, -0.8, 0.7), parent=R, size=0.3)
            core.box(f"{name}_wbone{sx}", (5.5, 0.3, 0.3), (sx * 2.75, 0, 0.2), dark_m, bev=0, parent=sh)
            core.box(f"{name}_wmem{sx}", (5.5, 3.2, 0.08), (sx * 2.75, 1.6, 0.1), wing_m, bev=0, parent=sh)
            tip = core.empty(f"{name}_wtip{sx}", (sx * 5.5, 0, 0.2), parent=sh, size=0.3)
            core.box(f"{name}_wbone2{sx}", (5.0, 0.25, 0.25), (sx * 2.5, 0, 0), dark_m, bev=0, parent=tip)
            core.box(f"{name}_wmem2{sx}", (5.0, 2.6, 0.06), (sx * 2.5, 1.3, 0), wing_m, bev=0, parent=tip)
            self.wings.append((sx, sh, tip))
        for sx in (-1, 1):
            for fy in (-1.6, 1.6):
                core.box(f"{name}_leg{sx}{fy}", (0.5, 0.5, 1.4), (sx * 1.1, fy, -1.5), body_m, bev=0, parent=R)

    def flap(self, t0, t1, rate=0.9, amp=38):
        n = max(2, int((t1 - t0) * rate * 2))
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            up = i % 2 == 0
            for sx, sh, tip in self.wings:
                sh.rotation_euler = (0, math.radians(-sx * (amp if up else -amp * 0.8)), 0)
                sh.keyframe_insert("rotation_euler", frame=F(t))
                tip.rotation_euler = (0, math.radians(-sx * (amp * 0.6 if up else -amp * 0.9)), 0)
                tip.keyframe_insert("rotation_euler", frame=F(t + 0.08))
            self.root.delta_location = (0, 0, -0.6 if up else 0.6)
            self.root.keyframe_insert("delta_location", frame=F(t))

    def sway(self, t0, t1, amp=12, rate=0.6):
        """Neck and tail undulate (each segment a little later than the last)."""
        n = max(2, int((t1 - t0) * rate * 4))
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            for k, e in enumerate(self.neck + [self.head]):
                a = amp * math.sin(i * math.pi / 2 - k * 0.6)
                e.rotation_euler = (math.radians(a * 0.4), 0, math.radians(a * 0.5))
                e.keyframe_insert("rotation_euler", frame=F(t))
            for k, e in enumerate(self.tail):
                a = amp * math.sin(i * math.pi / 2 + k * 0.7)
                e.rotation_euler = (math.radians(a * 0.3), 0, math.radians(a))
                e.keyframe_insert("rotation_euler", frame=F(t))

    def roar(self, t, dur=0.8):
        for tt, a in ((t, 0), (t + 0.15, 40), (t + dur, 35), (t + dur + 0.2, 0)):
            self.jaw.rotation_euler = (math.radians(a), 0, 0)
            self.jaw.keyframe_insert("rotation_euler", frame=F(tt))
        sfx(t, "rise", 0.8)

    def path(self, keys):
        """keys: [(t, (x, y, z), yaw_deg)] - linear-ish flight path."""
        for t, loc, yaw in keys:
            self.root.location = loc; self.root.keyframe_insert("location", frame=F(t))
            self.root.rotation_euler = (0, 0, math.radians(yaw)); self.root.keyframe_insert("rotation_euler", frame=F(t))


# ----------------------------------------------------------------------------------------------- shared helpers (parts 3+)
def appear(mob, t):
    """A mob (or plain object) pops into existence at t."""
    obs = [mob.root] + list(mob.root.children_recursive) if hasattr(mob, "root") else [mob] + list(mob.children_recursive)
    for ob in obs:
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t) - 1)
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t))


def arrow(name, p0, p1, t0, t1, sound=True):
    """An arrow flying straight from p0 to p1 between t0 and t1 (stays stuck at p1)."""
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
    if sound:
        sfx(t0, "whoosh", 0.35); sfx(t1, "thud", 0.3)
    return a


def tunnel(seed=1, L=30, drop=0, ores=(), w=1, deep=False):
    """A dug corridor through stone along +Y, x in [-w, w]; every 3 blocks the floor steps down `drop`.
    Returns (g, floor(y) -> z of the floor block)."""
    g = VX.Grid()
    lo = -2 - drop * (L // 3)
    base = "deepslate" if deep else "stone"
    g.fill(-w - 4, -3, lo - 3, w + 4, L + 3, 7, base)
    rnd = random.Random(seed)
    fl = {}
    for y in range(-3, L):
        f = -drop * (max(0, y) // 3)
        fl[y] = f
        for x in range(-w, w + 1):
            for z in range(f + 1, f + 4):
                g[x, y, z] = None
    for p in list(g.b):
        if g.b[p] == base:
            r = rnd.random()
            if r < 0.035:
                g[p] = "coal_ore"
            elif r < 0.06:
                g[p] = "cobble"
            elif r < 0.075 and (p[2] < -6 or deep):
                g[p] = "iron_ore"
    for p, k in ores:
        g[p] = k
    return g, (lambda y: fl.get(int(math.floor(y)), 0))


def flatten(g, H, x0, y0, x1, y1, z=0, top="grass"):
    """Level a rectangle of the map to height z (everything above goes, holes get dirt)."""
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if (x, y) not in H:
                continue
            for k in range(z + 1, z + 30):
                g[x, y, k] = None
            for k in range(z - 4, z):
                if g[x, y, k] is None:
                    g[x, y, k] = "dirt"
            g[x, y, z] = top
            H[(x, y)] = z


def ruined_portal(g, x, y, z, seed=3):
    """A broken obsidian frame (opening along x) on a patch of netherrack, magma and mossy stone, a chest by it."""
    rnd = random.Random(seed)
    for dx in range(-5, 7):
        for dy in range(-4, 5):
            if dx * dx / 36 + dy * dy / 20 < 1 and rnd.random() < 0.8:
                g[x + dx, y + dy, z - 1] = rnd.choice(["netherrack", "netherrack", "magma", "mossy", "cobble"])
    frame = [(i, 0) for i in range(4)] + [(i, 4) for i in range(4)] + [(0, k) for k in range(1, 4)] + [(3, k) for k in range(1, 4)]
    missing = {(3, 4), (2, 4), (3, 3), (0, 2)}
    for (i, k) in frame:
        if (i, k) not in missing:
            g[x + i, y, z + k] = "obsidian"
    for p in ((x + 4, y + 1, z - 1), (x - 1, y - 1, z - 1), (x + 2, y + 2, z - 1)):
        g[p] = "obsidian"
    g[x + 5, y - 2, z] = "gold_block"
    g[x - 2, y - 2, z] = "chest"; g.front[(x - 2, y - 2, z)] = "chest_front"
    return (x + 2, y, z + 2)


def big_hole(g, cx, cy, r=6, depth=24, top=0):
    """A huge round opening in the ground going down into the dark, with rough stone walls."""
    for x in range(cx - r - 4, cx + r + 5):
        for y in range(cy - r - 4, cy + r + 5):
            d = math.hypot(x - cx, y - cy)
            for z in range(top - depth - 2, top + 1):
                if d < r - 0.3 * math.sin(z * 0.7 + x):
                    g[x, y, z] = None
                elif d < r + 4 and g[x, y, z] is None and z < top - 2:
                    g[x, y, z] = "stone" if (x * 3 + y * 5 + z) % 9 else ("coal_ore" if z > top - 12 else "iron_ore")
                elif d < r + 4 and z < top - 2:
                    g[x, y, z] = "stone" if (x * 3 + y * 5 + z) % 9 else ("coal_ore" if z > top - 12 else "iron_ore")
    for x in range(cx - r, cx + r + 1):
        for y in range(cy - r, cy + r + 1):
            if math.hypot(x - cx, y - cy) < r:
                g[x, y, top - depth - 2] = "stone"
                if (x + y) % 5 == 0:
                    g[x, y, top - depth - 2] = "lava"


# ----------------------------------------------------------------------------------------------- nether / end creatures
def hover(m, t0, t1, amp=0.35, rate=0.5, sway=12):
    """Floating mobs (ghast, blaze): bob up and down; tentacles sway, blaze rods spin."""
    z0 = m.root.location.z
    n = max(2, int((t1 - t0) * rate * 4))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        m.root.location.z = z0 + amp * math.sin(i * math.pi / 2)
        m.root.keyframe_insert("location", index=2, frame=F(t))
        for part in m.piv:
            if part.startswith("t") and part[1:].isdigit():
                k = int(part[1:])
                m.rot(t, part, sway * math.sin(i * math.pi / 2 + k), sway * 0.6 * math.cos(i * math.pi / 2 + k * 0.7))
    if "ring" in m.piv:
        r = m.piv["ring"]
        r.rotation_euler = (0, 0, 0); r.keyframe_insert("rotation_euler", frame=F(t0))
        r.rotation_euler = (0, 0, (t1 - t0) * 3.0); r.keyframe_insert("rotation_euler", frame=F(t1))
        for fc in core.fcurves(r.animation_data.action):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def fireball(name, p0, p1, t0, t1, boom=True, cam=None):
    """A ghast / blaze fireball: glowing cube + light flying p0 -> p1, small explosion at the end."""
    m = mat(name + "_m", (1, 0.5, 0.1), emit=(1, 0.45, 0.08), estr=18)
    b = box(name, (0.5, 0.5, 0.5), p0, m, bev=0)
    ld = D.lights.new(name + "_L", "POINT"); ld.energy = 600; ld.color = (1, 0.5, 0.15); ld.shadow_soft_size = 0.4
    lo = D.objects.new(name + "_L", ld); bpy.context.scene.collection.objects.link(lo); lo.parent = b
    for ob, a, c in ((b, True, False),):
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t0) - 1)
        ob.hide_render = False; ob.keyframe_insert("hide_render", frame=F(t0))
        ob.keyframe_insert("hide_render", frame=F(t1) - 1)
        ob.hide_render = True; ob.keyframe_insert("hide_render", frame=F(t1))
    ld.energy = 0; ld.keyframe_insert("energy", frame=F(t0) - 1)
    ld.energy = 600; ld.keyframe_insert("energy", frame=F(t0))
    ld.keyframe_insert("energy", frame=F(t1) - 1)
    ld.energy = 0; ld.keyframe_insert("energy", frame=F(t1))
    b.location = p0; b.keyframe_insert("location", frame=F(t0))
    b.rotation_euler = (0, 0, 0); b.keyframe_insert("rotation_euler", frame=F(t0))
    b.location = p1; b.keyframe_insert("location", frame=F(t1))
    b.rotation_euler = (3, 2, 4); b.keyframe_insert("rotation_euler", frame=F(t1))
    VX.puffs(name + "_tr", tuple((Vector(p0) + Vector(p1)) / 2), t0 + (t1 - t0) * 0.5, n=6, radius=0.6, life=0.6, size=0.4,
             color=(0.35, 0.3, 0.3))
    sfx(t0, "whoosh", 0.5)
    if boom:
        explosion(name + "_ex", p1, t1, cam=cam, big=0.7)
    return b


def nether_fortress(g, x0, y0, z, L=40, W=14, H=10):
    """A dark nether-brick fortress block: a long hall on pillars with arched windows, two towers and a walkway."""
    for x in range(x0, x0 + L):
        for y in range(y0, y0 + W):
            edge = x in (x0, x0 + L - 1) or y in (y0, y0 + W - 1)
            g[x, y, z] = "nether_bricks"
            for k in range(1, H):
                if edge:
                    win = 3 <= k <= 5 and (x - x0) % 5 == 2 and y in (y0, y0 + W - 1)
                    g[x, y, z + k] = None if win else "nether_bricks"
            g[x, y, z + H] = "nether_bricks"
            if edge and (x + y) % 2 == 0:
                g[x, y, z + H + 1] = "nether_bricks"
        if (x - x0) % 6 == 0:
            for zz in range(z - 16, z):
                for dy in (0, W - 1):
                    g[x, y0 + dy, zz] = "nether_bricks"
    for tx in (x0 - 3, x0 + L - 2):
        for dx in range(5):
            for dy in range(5):
                for k in range(-16, H + 8):
                    if dx in (0, 4) or dy in (0, 4):
                        g[tx + dx, y0 + W // 2 - 2 + dy, z + k] = "nether_bricks"
    for k in range(1, 4):
        g[x0 + L // 2, y0, z + k] = None; g[x0 + L // 2 + 1, y0, z + k] = None
    return (x0 + L // 2 + 1, y0, z + 1)


def carve_los(g, a, b, r=1.6, frac=1.0, keep=("nether_bricks", "lava", "obsidian", "portal")):
    """Clear terrain blocks along the segment a -> b (only the first `frac` of it) so a camera at a is never inside
    rock and sees b. Blocks below the segment's lower half-radius stay (keeps a floor)."""
    a, b = Vector(a), Vector(b)
    d = b - a
    L = d.length
    n = max(2, int(L * frac / 0.5))
    for i in range(n + 1):
        p = a + d * (frac * i / n)
        for x in range(int(math.floor(p.x - r)), int(math.floor(p.x + r)) + 1):
            for y in range(int(math.floor(p.y - r)), int(math.floor(p.y + r)) + 1):
                for z in range(int(math.floor(p.z - r * 0.6)), int(math.floor(p.z + r)) + 1):
                    if (Vector((x + 0.5, y + 0.5, z + 0.5)) - p).length <= r and g[x, y, z] and g[x, y, z] not in keep:
                        g[x, y, z] = None
