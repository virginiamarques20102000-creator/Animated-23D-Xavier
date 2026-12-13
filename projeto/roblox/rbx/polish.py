"""Passes run on every block-world shot after its shots.py function has built it (tools/shotkit.py calls run()).

builders(): the hero really builds - for each block put down with mcsets.place_blocks he turns to it, swings his
            arm to place it and, when it is out of reach, walks along the build to stay next to it.
ground():   mob and hero feet follow the blocks - nobody sinks into a hill, a step or a floor any more.
            A Mob with .ground = False is left exactly as keyed.
"""
import math
import bpy
from mathutils import Vector
from rbx.core import F, fcurves
from rbx import voxel as VX

NOT_SOLID = {"water", "lava", "portal", "end_portal", "cobweb"}
FLYERS = ("ghast", "blaze", "phantom", "bat", "dragon", "vex", "allay", "bee", "parrot")
REACH = 3.3          # blocks: farther than this the hero walks over to the block
STAND = 2.2          # distance he stands from the block he places
REACH_MAX = 11.0     # blocks put down farther than this from every hero are not his


# ------------------------------------------------------------------------------------------------ helpers
def _fc(ob, path, index):
    ad = ob.animation_data
    if not ad or not ad.action:
        return None
    for fc in fcurves(ad.action):
        if fc.data_path == path and fc.array_index == index:
            return fc
    return None


def loc_at(ob, f):
    out = []
    for i in range(3):
        fc = _fc(ob, "location", i)
        out.append(fc.evaluate(f) if fc else ob.location[i])
    return Vector(out)


def yaw_at(ob, f):
    fc = _fc(ob, "rotation_euler", 2)
    return fc.evaluate(f) if fc else ob.rotation_euler[2]


def _keys_in(ob, path, f0, f1):
    n = 0
    for i in range(3):
        fc = _fc(ob, path, i)
        if fc:
            n += sum(1 for k in fc.keyframe_points if f0 <= k.co[0] <= f1)
    return n


class Solid:
    """Which cells are solid at a frame: the static grids plus blocks already put down."""

    def __init__(self):
        self.cells = {}
        for g, o in VX.GRIDS:
            for (x, y, z), k in g.b.items():
                if k in NOT_SOLID or VX.BLOCKS.get(k, (None, "solid"))[1] == "plant":
                    continue
                self.cells[(x + int(o[0]), y + int(o[1]), z + int(o[2]))] = -1
        for t, c, _k in VX.PLACED:
            p = (math.floor(c[0]), math.floor(c[1]), math.floor(c[2]))
            self.cells.setdefault(p, F(t))

    def at(self, p, f):
        v = self.cells.get(p)
        return v is not None and v <= f


def _column_top(S, x, y, z, f, up=1.25, down=1.0):
    """Surface height for feet at height z over column (x, y): the top of the solid stack the feet are in
    (if any, up to `up` above), else the first block top below (up to `down`). None if nothing near."""
    zb = math.floor(z + 1e-3)
    if S.at((x, y, zb), f) and z - zb < 0.999:
        top = zb + 1
        while S.at((x, y, top), f) and top - z < up:
            top += 1
        return top if top - z <= up + 1e-6 else ("buried", top)
    for k in range(0, int(down) + 1):
        b = zb - 1 - k
        if S.at((x, y, b), f):
            return b + 1 if z - (b + 1) <= down + 1e-6 else None
    return None


def ground_at(S, p, f, r=0.22):
    tops = []
    for dx in (-r, r):
        for dy in (-r, r):
            t = _column_top(S, math.floor(p.x + dx), math.floor(p.y + dy), p.z, f)
            if isinstance(t, tuple):
                return t
            if t is not None:
                tops.append(t)
    return max(tops) if tops else None


def _write_z(ob, f0, f1, zs):
    fc = _fc(ob, "location", 2)
    if fc is None:
        ob.keyframe_insert("location", index=2, frame=f0)
        fc = _fc(ob, "location", 2)
    fc.keyframe_points.clear()
    for f, z in zip(range(f0, f1 + 1), zs):
        k = fc.keyframe_points.insert(f, z, options={"FAST"})
        k.interpolation = "LINEAR"
    fc.update()


# ------------------------------------------------------------------------------------------------ ground
def ground(f0, f1, log=print):
    S = Solid()
    if not S.cells:
        return
    for m in VX.MOBS:
        if not m.ground or any(k in m.kind for k in FLYERS):
            continue
        ob = m.root
        zfc = _fc(ob, "location", 2)
        zv = [k.co[1] for k in zfc.keyframe_points] if zfc else []
        free = len(zv) <= 2 or max(zv) - min(zv) < 1e-4       # z only from a walk: follow the ground both ways
        frames = list(range(f0, f1 + 1))
        locs = [loc_at(ob, f) for f in frames]
        tgt, buried = [], 0
        for f, p in zip(frames, locs):
            g = ground_at(S, p, f)
            if isinstance(g, tuple):
                buried += 1; g = None
            tgt.append(g)
        if buried > 0.3 * len(frames):
            continue                                                  # meant to be inside (rising, hidden)
        zs = []
        for i, p in enumerate(locs):
            g = tgt[i]
            if g is None:
                zs.append(p.z); continue
            win = [t for t in tgt[max(0, i - 1):i + 2] if t is not None]
            g = max(win)                                              # take a step a frame early, never late
            zs.append(g if free else max(p.z, g))
        if max(abs(a - p.z) for a, p in zip(zs, locs)) < 0.02:
            continue
        _write_z(ob, f0, f1, zs)
        log(f"polish: {m.name} feet kept on the ground (max {max(a - p.z for a, p in zip(zs, locs)):+.2f})")


# ------------------------------------------------------------------------------------------------ builders
def _yaw_to(src, dst, near):
    d = dst - src
    y = math.atan2(-d.x, d.y) + math.pi
    while y - near > math.pi:
        y -= 2 * math.pi
    while y - near < -math.pi:
        y += 2 * math.pi
    return y


def _free(S, p, z):
    x, y = math.floor(p.x), math.floor(p.y)
    zb = math.floor(z + 0.01)
    return not any(S.at((x, y, zb + k), 10 ** 9) for k in (0, 1))


def _path_free(S, a, b, z):
    n = max(2, int((b - a).length * 3))
    return all(_free(S, a.lerp(b, i / n), z) for i in range(n + 1))


def _route(S, a, goals, z, limit=900):
    """Shortest walk (cell centres) from a to the nearest of the goal cells, around anything solid."""
    from collections import deque
    start = (math.floor(a.x), math.floor(a.y))
    goals = set(goals)
    ok = lambda c: _free(S, Vector((c[0] + 0.5, c[1] + 0.5, z)), z)
    prev, q = {start: None}, deque([start])
    while q and len(prev) < limit:
        c = q.popleft()
        if c in goals:
            path = []
            while c is not None:
                path.append(Vector((c[0] + 0.5, c[1] + 0.5, z))); c = prev[c]
            path.reverse()
            return path[1:] if len(path) > 1 else path
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            n = (c[0] + dx, c[1] + dy)
            if n in prev or not ok(n):
                continue
            if dx and dy and not (ok((c[0] + dx, c[1])) and ok((c[0], c[1] + dy))):
                continue
            prev[n] = c; q.append(n)
    return None


def _show(ob, f, on):
    ob.hide_render = not on
    ob.keyframe_insert("hide_render", frame=f)


def _block_in_hand(h, kind, ta, tb):
    """While he builds he holds the block he is putting down (his sword or tool is put away)."""
    if kind in NOT_SOLID or VX.BLOCKS.get(kind, (None, "solid"))[1] == "plant":
        return
    b = VX.cube(f"{h.name}_inhand", kind, (0, 0, 0), size=0.26)
    b.parent = h.piv["armR"]
    b.location = (0, -0.05, -0.62)
    fa, fb = F(ta), F(tb)
    _show(b, 1, False); _show(b, fa, True); _show(b, fb, False)
    held = [h.held] + list(h.held.children_recursive) if h.held else []
    for ob in held:
        on = not ob.hide_render
        _show(ob, 1, on); _show(ob, fa, False); _show(ob, fb, on)


def _clear(ob, path, fa, fb):
    ad = ob.animation_data
    if not ad or not ad.action:
        return
    for fc in fcurves(ad.action):
        if fc.data_path == path:
            for k in [k for k in fc.keyframe_points if fa <= k.co[0] <= fb][::-1]:
                fc.keyframe_points.remove(k)


def _orbit(S, h, jobs, f0, log):
    """Fast builds (a whole house in a few seconds): he walks around the build, facing it, placing as he goes."""
    ob = h.root
    ta, tb = jobs[0][0], jobs[-1][0]
    xs = [c.x for t, c in jobs]; ys = [c.y for t, c in jobs]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    hx, hy = (max(xs) - min(xs)) / 2 + 1.9, (max(ys) - min(ys)) / 2 + 1.9
    per = 4 * (hx + hy)

    def at(u):                                   # point on the rectangle, u in metres along it
        u %= per
        for (x0, y0, x1, y1) in ((cx - hx, cy - hy, cx + hx, cy - hy), (cx + hx, cy - hy, cx + hx, cy + hy),
                                 (cx + hx, cy + hy, cx - hx, cy + hy), (cx - hx, cy + hy, cx - hx, cy - hy)):
            L = abs(x1 - x0) + abs(y1 - y0)
            if u <= L:
                k = u / L if L else 0
                return Vector((x0 + (x1 - x0) * k, y0 + (y1 - y0) * k))
            u -= L
        return Vector((cx - hx, cy - hy))
    pos = loc_at(ob, F(ta))
    cam = bpy.context.scene.camera
    grid_u = [i * per / 240 for i in range(240)]
    near = lambda v: min(grid_u, key=lambda u: (at(u) - v.xy).length)
    ob.keyframe_insert("location", frame=f0)
    if not _fc(ob, "rotation_euler", 2):
        ob.keyframe_insert("rotation_euler", index=2, frame=f0)
    yaw = yaw_at(ob, F(ta))
    for part in ["armR"] + [g[0] for g in h.gait]:
        _clear(h.piv[part], "rotation_euler", F(ta - 0.3), F(tb + 0.5))
    t, k, cur = ta - 0.3, 0, pos.copy()
    u = near(cur)
    walked = 0
    while t <= tb + 0.25:
        # where he heads: the side of the build that faces the camera, sweeping a few blocks to and fro
        uc = near(loc_at(cam, F(t))) if cam else u
        goal = uc + 3.0 * math.sin(2 * math.pi * (t - ta) / 4.0)
        d = (goal - u + per / 2) % per - per / 2
        u += max(-0.65, min(0.65, d))                        # 2.6 m/s at most
        q = at(u).to_3d(); q.z = pos.z
        if (q - cur).length > 1.5:                            # first steps from where he stood
            q = cur + (q - cur) * (1.5 / (q - cur).length)
        if _free(S, q, pos.z) and _path_free(S, cur, q, pos.z):
            if (q - cur).length > 0.05:
                walked += 1
            cur = q
        ob.location = cur; ob.keyframe_insert("location", frame=F(t))
        yaw = _yaw_to(cur, Vector((cx, cy, cur.z)), yaw)
        ob.rotation_euler[2] = yaw; ob.keyframe_insert("rotation_euler", index=2, frame=F(t))
        for part, sign, axis in h.gait:
            v = [0, 0, 0]; v[axis] = 26 * sign * (1 if k % 2 else -1)
            h.rot(t, part, *v)
        h.rot(t, "armR", -30)
        h.rot(t + 0.1, "armR", -85, 0, -12)
        k += 1; t += 0.25
    for part, sign, axis in h.gait:
        h.rot(t, part, 0, 0, 0)
    h.rot(t, "armR", -15)
    log(f"polish: {h.name} builds {len(jobs)} blocks walking around them ({walked} steps)")


def builders(f0, f1, log=print):
    heroes = [m for m in VX.MOBS if m.kind.startswith("hero")]
    if not heroes or not VX.PLACED:
        return
    S = Solid()
    ev = sorted(((t, Vector(c)) for t, c, k in VX.PLACED if f0 <= F(t) <= f1), key=lambda e: e[0])
    kinds = {round(t, 4): k for t, c, k in VX.PLACED}
    work = {}
    for t, c in ev:
        f = F(t)
        best = min(heroes, key=lambda h: (loc_at(h.root, f).xy - c.xy).length)
        if (loc_at(best.root, f).xy - c.xy).length <= REACH_MAX:
            work.setdefault(best.name, (best, []))[1].append((t, c))
    for name, (h, jobs) in work.items():
        ob = h.root
        ta, tb = jobs[0][0], jobs[-1][0]
        _block_in_hand(h, kinds.get(round(ta, 4), "planks"), ta - 0.3, tb + 0.4)
        can_walk = _keys_in(ob, "location", F(ta) - 6, F(tb) + 6) == 0 and _keys_in(ob, "location", f0, f1) <= 1
        if can_walk and len(jobs) / max(0.1, tb - ta) > 4 and len(jobs) > 12:
            _orbit(S, h, jobs, f0, log)
            continue
        # one swing per block, at most every 0.3 s (fast builds share swings)
        swings, last = [], -9
        for t, c in jobs:
            if t - last >= 0.24:
                swings.append((t, [c])); last = t
            else:
                swings[-1][1].append(c)
        pos = loc_at(ob, F(ta))
        yaw = yaw_at(ob, F(ta))
        if can_walk:
            ob.keyframe_insert("location", frame=f0)
        if not _fc(ob, "rotation_euler", 2):
            ob.keyframe_insert("rotation_euler", index=2, frame=f0)
        tprev, moved, stride = ta - 0.3, 0, 0
        for t, cs in swings:
            c = cs[0]
            if can_walk and (pos.xy - c.xy).length > REACH:
                goals = [(math.floor(c.x) + dx, math.floor(c.y) + dy) for dx in range(-3, 4) for dy in range(-3, 4)
                         if 1.4 <= math.hypot(dx, dy) <= 3.0]
                path = _route(S, pos, goals, pos.z)
                if path:
                    path[0] = path[0] if len(path) > 1 or (path[0] - pos).length > 0.05 else pos
                    budget = 3.4 * max(0.05, t - tprev)          # walking speed
                    pts, cur = [], pos
                    for w in path:
                        d = (w - cur).length
                        if d <= budget:
                            pts.append(w); budget -= d; cur = w
                        else:
                            if budget > 0.05:
                                cur = cur + (w - cur) * (budget / d); pts.append(cur)
                            break
                    if pts:
                        ob.location = pos; ob.keyframe_insert("location", frame=F(tprev))
                        total = sum((b2 - a2).length for a2, b2 in zip([pos] + pts[:-1], pts))
                        run, prevp = 0.0, pos
                        for w in pts:
                            run += (w - prevp).length; prevp = w
                            ob.location = w
                            ob.keyframe_insert("location", frame=max(F(tprev) + 1, F(tprev + (t - tprev) * run / max(total, 1e-6))))
                        if (pts[-1] - pos).length > 0.3:
                            yaw = _yaw_to(pos, pts[-1], yaw)
                            ob.rotation_euler[2] = yaw
                            ob.keyframe_insert("rotation_euler", index=2, frame=F(tprev) + 2)
                        for part, sign, axis in h.gait:
                            v = [0, 0, 0]; v[axis] = 30 * sign * (1 if stride % 2 else -1)
                            h.rot(t, part, *v)
                        stride += 1
                        pos = pts[-1]; moved += 1
            elif stride:
                for part, sign, axis in h.gait:
                    h.rot(t, part, 0, 0, 0)
                stride = 0
            if __import__("os").environ.get("POLISH_DEBUG"):
                log(f"  t={t:.2f} c=({c.x:.1f},{c.y:.1f},{c.z:.1f}) pos=({pos.x:.1f},{pos.y:.1f}) d={(pos.xy - c.xy).length:.1f}")
            yaw = _yaw_to(pos, c, yaw)
            ob.rotation_euler[2] = yaw
            ob.keyframe_insert("rotation_euler", index=2, frame=F(t - 0.1))
            reach = max(-120, min(-45, -70 - 25 * (c.z - pos.z - 1.4)))      # arm higher for blocks up high
            h.rot(t - 0.1, "armR", -25)
            h.rot(t, "armR", reach, 0, -12)
            h.rot(t + 0.16, "armR", -30)
            if "head" in h.piv:
                elev = max(-35, min(35, math.degrees(math.atan2(c.z - pos.z - 1.6, (c.xy - pos.xy).length))))
                h.rot(t, "head", -elev)
            tprev = t
        if "head" in h.piv:
            h.rot(tb + 0.5, "head", 0)
        log(f"polish: {name} builds {len(jobs)} blocks ({len(swings)} swings, {moved} moves, walk={'yes' if can_walk else 'no'})")


# ------------------------------------------------------------------------------------------------ no POV
def _cam_at(cam, f):
    sc = bpy.context.scene
    sc.frame_set(f)
    m = cam.matrix_world.copy()
    fwd = (m.to_3x3() @ Vector((0, 0, -1))).normalized()
    return m.translation.copy(), fwd


def _clear_anim(ob):
    if ob.animation_data:
        ob.animation_data_clear()


def _los(S, a, b, f=10 ** 9):
    n = max(2, int((b - a).length * 4))
    for i in range(1, n):
        p = a.lerp(b, i / n)
        if S.at((math.floor(p.x), math.floor(p.y), math.floor(p.z)), f):
            return False
    return True


def third_person(f0, f1, sid, log=print):
    """The user wants no first-person shots: the hero is put where the eye was, doing the same thing
    (same tool, same swings), and the camera becomes a drone above him or a side camera, in turn."""
    from rbx import mcsets as MC
    sc = bpy.context.scene
    cam = sc.camera
    if cam is None:
        return
    P = VX.POV
    step = 4
    frames = list(range(f0, f1 + 1, step))
    if frames[-1] != f1:
        frames.append(f1)
    samples = [(f,) + _cam_at(cam, f) for f in frames]
    # the first-person arm goes away
    grip = P.get("grip")
    swings = list(P.get("swings", []))
    if grip is not None:
        if not swings and grip.animation_data and grip.animation_data.action:
            ks = sorted({k.co[0] for fc in fcurves(grip.animation_data.action) for k in fc.keyframe_points})
            last = -99
            for k in ks:
                if k - last > 5:
                    swings.append(((k - 1) / bpy.context.scene.render.fps, False)); last = k
        for ob in [grip] + list(grip.children_recursive):
            bpy.data.objects.remove(ob, do_unlink=True)
    what = P.get("what") if P.get("grip") is not None else None
    S = Solid()
    # the hero stands where the eye was
    e0 = samples[0][1]
    z_feet = e0.z - 1.62
    tool = what if what in ("sword", "pick", "axe") else None
    h = MC.hero_at((e0.x, e0.y, z_feet), yaw=0, tool=tool, tier=P.get("tier", "iron"), sword=False, name="hero_tp")
    yaw = 0.0
    for f, e, fwd in samples:
        p = Vector((e.x, e.y, z_feet))
        h.root.location = p; h.root.keyframe_insert("location", frame=f)
        yaw = _yaw_to(p, p + Vector((fwd.x, fwd.y, 0)), yaw) if fwd.xy.length > 0.05 else yaw
        h.root.rotation_euler[2] = yaw; h.root.keyframe_insert("rotation_euler", index=2, frame=f)
        pitch = math.degrees(math.asin(max(-1, min(1, fwd.z))))
        h.rot((f - 1) / sc.render.fps, "head", max(-40, min(40, -pitch)))
    moving = (samples[-1][1].xy - samples[0][1].xy).length > 1.0
    if moving:                                     # walk cycle while the eye travelled
        T0, T1 = (f0 - 1) / sc.render.fps, (f1 - 1) / sc.render.fps
        n = max(2, int((T1 - T0) * 4))
        for i in range(n + 1):
            s = 30 * (1 if i % 2 else -1) if 0 < i < n else 0
            for part, sign, axis in h.gait:
                v = [0, 0, 0]; v[axis] = s * sign
                h.rot(T0 + (T1 - T0) * i / n, part, *v)
    for t, hard in swings:
        h.swing(t, big=hard)
    # the camera: drone above or side view, whichever sees him clearly the whole shot
    drone_first = sid % 2 == 1
    angs = (90, -90, 60, -60, 120, -120, 35, -35, 150, -150, 0, 180)
    groups = {"drone": [("drone", a, 6.5, 6.5) for a in angs],
              "side": [("side", a, 3.8, 1.6) for a in angs],
              "low": [("low", a, 2.8, 2.2) for a in angs],
              "tight": [("tight", a, d, 1.9) for d in (2.3, 1.8) for a in angs]}
    order = ["drone", "side"] if drone_first else ["side", "drone"]
    cands = groups[order[0]] + groups[order[1]] + groups["low"] + groups["tight"]
    f_first = samples[0][2]
    base = math.atan2(f_first.y, f_first.x) if f_first.xy.length > 0.05 else 0.0

    def cam_pos(c, f, e, fwd, k):
        mode, ang, dist, hgt = c
        a = base + math.pi + math.radians(ang) + math.radians(12) * (k - 0.5)       # slow drift
        feet = Vector((e.x, e.y, z_feet))
        look = feet + Vector((fwd.x, fwd.y, 0)) * (0.8 if mode == "drone" else 0.6) + Vector((0, 0, 1.1))
        pos = feet + Vector((math.cos(a) * dist, math.sin(a) * dist, hgt))
        return pos, look

    best, chosen = 10 ** 9, None
    for c in cands:
        bad = 0
        for j, (f, e, fwd) in enumerate(samples):
            k = j / max(1, len(samples) - 1)
            pos, look = cam_pos(c, f, e, fwd, k)
            head = Vector((e.x, e.y, z_feet + 1.5))
            cell = (math.floor(pos.x), math.floor(pos.y), math.floor(pos.z))
            if S.at(cell, 10 ** 9) or not _los(S, pos, head) or not _los(S, pos, look) \
                    or not _los(S, pos, head - Vector((0, 0, 1.0))):
                bad += 1
        if bad < best:
            best, chosen = bad, c
        if bad == 0:
            break
    lens = {"drone": 26, "side": 30, "low": 26, "tight": 22}[chosen[0]]
    _clear_anim(cam)
    if cam.data.animation_data:
        cam.data.animation_data_clear()
    cam.data.lens = lens
    for c in [c for c in cam.constraints]:
        cam.constraints.remove(c)
    from rbx.core import aim
    for j, (f, e, fwd) in enumerate(samples):
        k = j / max(1, len(samples) - 1)
        pos, look = cam_pos(chosen, f, e, fwd, k)
        cam.location = pos
        aim(cam, tuple(look), 0.0)
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
    ad = cam.animation_data
    prev = None
    for fc in fcurves(ad.action):                  # no 360-degree flips between keys
        if fc.data_path == "rotation_euler":
            prev = None
            for kp in fc.keyframe_points:
                if prev is not None:
                    while kp.co[1] - prev > math.pi:
                        kp.co[1] -= 2 * math.pi
                    while kp.co[1] - prev < -math.pi:
                        kp.co[1] += 2 * math.pi
                prev = kp.co[1]
            fc.update()
    log(f"polish: shot {sid} first person -> {chosen[0]} camera ({chosen[1]} deg, {best} blocked), hero with {tool}, {len(swings)} swings")


def run(f0, f1, log=print, desc="", sid=0):
    if VX.POV or "POV" in desc:
        third_person(f0, f1, sid, log)
    if not VX.MOBS:
        return
    builders(f0, f1, log)
    ground(f0, f1, log)
