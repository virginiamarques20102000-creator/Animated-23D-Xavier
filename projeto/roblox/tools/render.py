"""Headless shot renderer for a studio video.
blender -b --factory-startup -P tools/render.py -- <slug> <mode> [ids] [samples]
  mode: preview  middle frame of each shot, 25% res  -> videos/<slug>/preview/shot_XX.png
        still:T   one frame at time T, 50% res       -> videos/<slug>/preview/still_XX_T.png
        final     every frame, full res              -> videos/<slug>/frames/####.png (+ blend/shot_XX.blend)
        cues      build every shot, collect sfx() cues -> videos/<slug>/audio/cues.json (no rendering)
  ids : "all" (default), "1-20", "3,5,9-12".   samples, pct: optional (final: 24, 100)."""
import importlib.util, json, os, sys, time, traceback
import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shotkit
from rbx.core import F, CUES
from rbx import core

argv = sys.argv[sys.argv.index("--") + 1:]
slug, mode = argv[0], argv[1]
sel = argv[2] if len(argv) > 2 else "all"
samples = int(argv[3]) if len(argv) > 3 else None
pct_final = int(argv[4]) if len(argv) > 4 else 100   # e.g. 67 = 720p on a 1080p video (fast on a CPU)
vdir = os.path.join(shotkit.STUDIO, "videos", slug)
spec = importlib.util.spec_from_file_location("video_shots", os.path.join(vdir, "shots.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
V = mod.V
ids = sorted(V.shots)
if sel != "all":
    ids = []
    for part in sel.split(","):
        if "-" in part:
            a, b = part.split("-"); ids += [i for i in range(int(a), int(b) + 1) if i in V.shots]
        else:
            ids.append(int(part))
for d in ("preview", "frames", "blend", "audio"):
    os.makedirs(os.path.join(vdir, d), exist_ok=True)
log = open(os.path.join(vdir, f"render_log_{mode.split(':')[0]}.txt"), "a", encoding="utf-8")


def say(*a):
    m = " ".join(str(x) for x in a); print(m, flush=True); log.write(m + "\n"); log.flush()


probs = V.check()
for p in probs:
    say("TIMELINE:", p)
all_cues = []
all_huds = []
for i in ids:
    t0 = time.time()
    try:
        if mode == "preview":
            S = V.build(i, samples=samples or 8, pct=25)
            sc = bpy.context.scene; sc.render.use_motion_blur = False
            sc.frame_set((F(S["t0"]) + F(S["t1"]) - 1) // 2)
            sc.render.filepath = os.path.join(vdir, "preview", f"shot_{i:02d}.png")
            bpy.ops.render.render(write_still=True)
        elif mode.startswith("still"):
            t = float(mode.split(":")[1])
            S = V.build(i, samples=samples or 16, pct=50)
            sc = bpy.context.scene; sc.frame_set(F(t))
            sc.render.filepath = os.path.join(vdir, "preview", f"still_{i:02d}_{t:.2f}.png")
            bpy.ops.render.render(write_still=True)
        elif mode == "final":
            S = V.build(i, samples=samples or 24, pct=pct_final)
            sc = bpy.context.scene
            sc.render.filepath = os.path.join(vdir, "frames", "")
            if os.environ.get("RBX_TURBO"):      # CPU speed: shadows only from the sun, half-res shadow maps, no blur
                for L in bpy.data.lights:
                    if L.type != "SUN":
                        L.use_shadow = False
                sc.eevee.shadow_resolution_scale = 0.5
                sc.render.use_motion_blur = False
            exp = os.environ.get("RBX_EXP", "")
            if "noshadow" in exp:
                sc.eevee.use_shadows = False
            if "shadow25" in exp:
                sc.eevee.shadow_resolution_scale = 0.25
            if "noclamp" in exp:
                sc.eevee.use_shadow_jitter_viewport = False
            if os.environ.get("RBX_BENCH"):      # time a few frames into /tmp instead of the real frames folder
                sc.frame_end = min(sc.frame_end, sc.frame_start + int(os.environ["RBX_BENCH"]) - 1)
                sc.render.filepath = os.path.join(os.environ.get("RBX_BENCH_DIR", "/tmp/rbx_bench"), "")
            if os.environ.get("RBX_JPEG"):       # long films: 1080p JPEG frames (a quarter of the disk of PNG)
                sc.render.image_settings.file_format = "JPEG"
                sc.render.image_settings.quality = 94
            if os.environ.get("RBX_STEP"):       # long films on a CPU: every Nth frame, the 60 fps pass fills the rest
                sc.frame_step = int(os.environ["RBX_STEP"])
            sc.render.use_overwrite = False      # resume: frames already on disk are skipped
            sc.render.use_placeholder = True
            if not os.environ.get("RBX_BENCH"):
                bpy.ops.wm.save_as_mainfile(filepath=os.path.join(vdir, "blend", f"shot_{i:02d}.blend"), copy=True)
            tr = time.time()
            bpy.ops.render.render(animation=True)
            say(f"render {sc.frame_end - sc.frame_start + 1} frames {time.time() - tr:.1f}s")
        elif mode == "cues":
            S = V.build(i, samples=1, pct=10)
            all_cues += [dict(c, shot=i) for c in CUES]
            all_huds += list(core.HUDS)
        say(f"shot {i:02d} ok {time.time() - t0:.1f}s")
    except Exception:
        say(f"shot {i:02d} FAILED\n" + traceback.format_exc())
if mode == "cues":
    all_cues.sort(key=lambda c: c["t"])
    json.dump(all_cues, open(os.path.join(vdir, "audio", "cues.json"), "w"), indent=1)
    say(f"cues: {len(all_cues)} -> audio/cues.json")
    if all_huds:
        all_huds.sort(key=lambda h: h["t0"])
        json.dump(all_huds, open(os.path.join(vdir, "hud.json"), "w"), indent=1)
        say(f"hud: {len(all_huds)} segments -> hud.json")
log.close()
