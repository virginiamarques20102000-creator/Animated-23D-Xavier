"""Opening teaser: a fast montage of what is coming (no narration), re-shot with the camera language of the
reference intro the user sent (studied frame by frame):
  * rise      - starts close and oblique on the subject, then shoots up and back to a near top-down view
                (fast at first, settling: ease-out), the subject ends up small in a big world
  * high      - very high oblique view, slow drift sideways (the "alone in a huge world" hold)
  * orbit     - slow orbit of a finished build from high up (reveal after a before/after wipe)
  * low       - low camera, slow orbit around the subject, looking up
  * push      - slow push in on the subject
  * dolly     - ground-level slide along the subject (low, a little above the grass)
  * spin      - straight-down view turning slowly
Each clip reuses a shot of the film (its world, its animation) with a new camera, ~2.2-3 s long.
    blender -b -P tools/teaser.py -- [ids]      (renders videos/mc30_p0/clips/cNN/####.jpg)"""
import importlib.util, json, math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shotkit  # noqa: E402
from rbx.core import F, aim, fcurves  # noqa: E402
from rbx import voxel as VX, polish  # noqa: E402

OUT = os.path.join(shotkit.STUDIO, "videos", "mc30_p0")
# (part, shot, where in the shot 0..1, seconds, move, subject, transition into the next clip)
CLIPS = [
    (1, 25, 0.10, 2.8, "rise", "hero", "cut"),            # alone on day 1 -> tiny in a huge world
    (2, 29, 0.50, 2.2, "high", "origin", "slide"),        # the little base ...
    (6, 5, 0.40, 2.6, "orbit", "castle", "cut"),          # ... becomes a castle (wipe like the reference)
    (4, 6, 0.50, 2.4, "high", "ghast", "cut"),            # the Nether lava sea
    (5, 24, 0.40, 2.6, "low", "dragon", "cut"),           # the dragon over the pillars
    (6, 38, 0.30, 2.4, "push", "warden", "cut"),          # the warden rises
    (7, 14, 0.50, 2.4, "dolly", "centroid", "cut"),       # the horde marches
    (7, 21, 0.40, 3.0, "rise", "castle", "flash"),        # fortress under siege, pull up to the sky
]


def load(part):
    vdir = os.path.join(shotkit.STUDIO, "videos", f"mc30_p{part}")
    spec = importlib.util.spec_from_file_location(f"shots_p{part}", os.path.join(vdir, "shots.py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod.V


def subject_at(kind, f):
    sc = bpy.context.scene
    sc.frame_set(f)
    if kind == "origin":
        return Vector((0, 0, 4))
    if kind == "castle":
        return Vector((0, 0, 10))
    if kind == "centroid":
        ps = [m.root.matrix_world.translation for m in VX.MOBS if not m.kind.startswith("hero")]
        return (sum(ps, Vector()) / len(ps)) if ps else Vector((0, 0, 2))
    for m in VX.MOBS:
        if kind in m.kind:
            return m.root.matrix_world.translation + Vector((0, 0, 1.0))
    ob = bpy.data.objects.get(kind)
    if ob:
        return ob.matrix_world.translation.copy()
    return Vector((0, 0, 2))


def ease(k, how):
    if how == "out":
        return 1 - (1 - k) ** 3
    return k * k * (3 - 2 * k)


def move(kind, s, k, a0):
    """Camera position and look point for subject s at progress k (0..1); a0 = base angle (rad)."""
    d = lambda a: Vector((math.cos(a), math.sin(a), 0))
    if kind == "rise":
        e = ease(k, "out")
        dist = 6 + 14 * e
        h = 2.5 + 38 * e
        return s + d(a0 + 0.35 * e) * dist + Vector((0, 0, h)), s + Vector((0, 0, 1.0 - 1.0 * e))
    if kind == "high":
        e = ease(k, "io")
        return s + d(a0) * 26 + d(a0 + math.pi / 2) * (4 * e - 2) + Vector((0, 0, 30)), s
    if kind == "orbit":
        e = ease(k, "io")
        return s + d(a0 + math.radians(32) * e) * 34 + Vector((0, 0, 20)), s
    if kind == "low":
        e = ease(k, "io")
        return s + d(a0 + math.radians(35) * e) * 10 + Vector((0, 0, -s.z + 1.6 + (s.z - 1.6) * 0.25)), s
    if kind == "push":
        e = ease(k, "io")
        return s + d(a0) * (8.5 - 3.5 * e) + Vector((0, 0, 1.6 - 0.4 * e)), s + Vector((0, 0, 0.8))
    if kind == "dolly":
        e = ease(k, "io")
        return s + d(a0) * 8 + d(a0 + math.pi / 2) * (7 * e - 3.5) + Vector((0, 0, -s.z + 0.9)), s + Vector((0, 0, 0.8))
    if kind == "spin":
        e = ease(k, "io")
        return s + d(a0 + math.radians(30) * e) * 0.01 + Vector((0, 0, 34)), s
    raise ValueError(kind)


GROUND = [None]


def ground(x, y, z):
    """Top of the blocks under (x, y), searching down from z."""
    S = GROUND[0]
    for zz in range(int(math.floor(z)) + 4, int(math.floor(z)) - 30, -1):
        if S.at((math.floor(x), math.floor(y), zz), 10 ** 9):
            return zz + 1
    return None


def lift(kind, pos):
    """Low moves stay a little above the ground under the camera."""
    if kind in ("dolly", "low", "push") and GROUND[0] is not None:
        g = ground(pos.x, pos.y, pos.z + 3)
        if g is not None and pos.z < g + (0.9 if kind == "dolly" else 1.4):
            pos = Vector((pos.x, pos.y, g + (0.9 if kind == "dolly" else 1.4)))
    return pos


def pick_angle(kind, subj, f0, f1, S):
    """The base angle whose path is clear of blocks for the whole clip (fewest blocked samples)."""
    best, ba = 10 ** 9, 0.0
    for i in range(16):
        a0 = math.radians(i * 22.5 - 90)
        bad = 0
        for j in range(9):
            k = j / 8
            f = int(f0 + (f1 - f0) * k)
            s = subj[f]
            pos, look = move(kind, s, k, a0)
            pos = lift(kind, pos)
            if S.at((math.floor(pos.x), math.floor(pos.y), math.floor(pos.z)), 10 ** 9) or not polish._los(S, pos, look):
                bad += 1
        if bad < best:
            best, ba = bad, a0
        if bad == 0:
            break
    return ba, best


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sel = [int(x) for x in argv[0].split(",")] if argv else list(range(len(CLIPS)))
    pct = int(argv[1]) if len(argv) > 1 else 100
    meta = []
    for ci in sel:
        part, sid, where, dur, kind, subj_kind, tr = CLIPS[ci]
        V = load(part)
        S0 = V.build(sid, samples=1, pct=pct)
        sc = bpy.context.scene
        t0 = S0["t0"] + max(0.0, (S0["t1"] - S0["t0"] - dur)) * where
        f0, f1 = F(t0), F(t0) + int(round(dur * 24)) - 1
        f1 = min(f1, F(S0["t1"]) - 1)
        subj = {f: subject_at(subj_kind, f) for f in range(f0, f1 + 1)}
        S = polish.Solid()
        GROUND[0] = S
        a0, bad = pick_angle(kind, subj, f0, f1, S)
        cam = sc.camera
        cam.animation_data_clear()
        if cam.data.animation_data:
            cam.data.animation_data_clear()
        for c in list(cam.constraints):
            cam.constraints.remove(c)
        cam.data.lens = 24 if kind in ("rise", "low", "dolly") else 28
        cam.data.dof.use_dof = False
        for f in range(f0, f1 + 1):
            k = (f - f0) / max(1, f1 - f0)
            pos, look = move(kind, subj[f], k, a0)
            pos = lift(kind, pos)
            cam.location = pos
            aim(cam, tuple(look), 0.0)
            cam.keyframe_insert("location", frame=f)
            cam.keyframe_insert("rotation_euler", frame=f)
        for fc in fcurves(cam.animation_data.action):
            if fc.data_path == "rotation_euler":
                prev = None
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
                    if prev is not None:
                        while kp.co[1] - prev > math.pi:
                            kp.co[1] -= 2 * math.pi
                        while kp.co[1] - prev < -math.pi:
                            kp.co[1] += 2 * math.pi
                    prev = kp.co[1]
                fc.update()
        if os.environ.get("RBX_TURBO"):
            for L in bpy.data.lights:
                if L.type != "SUN":
                    L.use_shadow = False
            sc.eevee.shadow_resolution_scale = 0.5
        sc.render.use_motion_blur = False
        sc.render.image_settings.file_format = "JPEG"
        sc.render.image_settings.quality = 94
        sc.frame_start, sc.frame_end = f0, f1
        d = os.path.join(OUT, "clips", f"c{ci:02d}")
        os.makedirs(d, exist_ok=True)
        for fn in os.listdir(d):
            os.remove(os.path.join(d, fn))
        if argv and len(argv) > 2 and argv[2] == "still":
            sc.frame_set((f0 + f1) // 2)
            sc.render.filepath = os.path.join(OUT, "clips", f"still_{ci:02d}.jpg")
            bpy.ops.render.render(write_still=True)
        else:
            sc.render.filepath = os.path.join(d, "")
            bpy.ops.render.render(animation=True)
        print(f"teaser clip {ci}: p{part} s{sid} {kind} on {subj_kind} t={t0:.2f} {f1 - f0 + 1} frames, blocked {bad}", flush=True)
        meta.append(dict(clip=ci, part=part, shot=sid, t0=t0, f0=f0, frames=f1 - f0 + 1, move=kind, transition=tr))
    mp = os.path.join(OUT, "clips.json")
    old = json.load(open(mp)) if os.path.exists(mp) else []
    old = [m for m in old if m["clip"] not in sel] + meta
    json.dump(sorted(old, key=lambda m: m["clip"]), open(mp, "w"), indent=1)


main()
