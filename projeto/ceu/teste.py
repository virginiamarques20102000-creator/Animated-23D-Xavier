"""teste.py SAIDA LARG ALT AMOSTRAS CAMERA — imagem parada para aprovar o gráfico."""
import sys, time; from cidade import *
S0 = os.environ["OUT0"]; saida, W, H, SP, CAM = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; t = time.time()
bpy.ops.wm.open_mainfile(filepath=S0 + "/cidade.blend"); S = bpy.context.scene
with bpy.data.libraries.load(S0 + "/pessoa.blend") as (a, b): b.objects = [n for n in a.objects]
with bpy.data.libraries.load(S0 + "/flut.blend") as (a, b2): b2.objects = list(a.objects)
raiz = bpy.data.objects.new("raiz", None); S.collection.objects.link(raiz)
for o in b.objects:
    if o and o.type == "MESH" and o.name.startswith("ok_"): S.collection.objects.link(o)
for o in b.objects:
    if o and o.name.startswith("ok_"): o.parent = raiz
fl = [o for o in b2.objects]
if fl:  # quem olhou por mais de três segundos
    G = random.Random(3)
    for d, el, az in ((13, 37, -.17), (19, 33, -.10), (26, 41, -.20), (34, 36, -.05), (44, 31, -.16), (52, 43, -.10), (60, 38, -.24), (30, 28.5, -.215)):
        o = bpy.data.objects.new("fl", fl[0].data); e_ = math.radians(el); o.location = (-.35 + az * d / math.cos(e_), -4.35 + d, d * math.tan(e_) - 2.6); o.rotation_euler = (G.uniform(-.6, .4), G.uniform(-.35, .35), G.uniform(0, 6)); S.collection.objects.link(o)
poe_nevoa()
raiz.location = (.50, .75, 0); raiz.rotation_euler.z = .10; S.frame_set(46); raiz.location.z = -float(os.environ.get("BAIXA", 0))
CS = {"frente": ((-.35, -4.35, 1.75), (.22, .2, .50), 27), "costas": ((1.35, 4.6, 2.0), (.3, -2, .35), 25), "rua": ((0, -9, 2.2), (0, 6, 1.5), 24)}
p, a, l = CS[CAM]; c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(c); S.camera = c; c.location = p; c.data.lens = l; c.data.sensor_fit = "HORIZONTAL"; c.data.sensor_width = 24; c.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); c.data.dof.use_dof = True; c.data.dof.focus_distance = (Vector((.55, 1.15, 1)) - Vector(p)).length; c.data.dof.aperture_fstop = 4; c.data.clip_end = 800
fr = -1 if CAM == "frente" else 1
al = bpy.data.objects.new("rebate", bpy.data.lights.new("rebate", "AREA")); al.data.energy = 260; al.data.size = 3.5; al.data.color = (1, .80, .88); al.location = (-2.6 * -fr, fr * 4.2, 3.6); al.rotation_euler = (Vector((.5, 1.1, 1)) - al.location).to_track_quat("-Z", "Y").to_euler(); al.visible_glossy = False; S.collection.objects.link(al)
S.render.engine = "CYCLES"; y = S.cycles; y.samples = SP; y.use_adaptive_sampling = True; y.adaptive_threshold = .02; y.use_denoising = True; y.max_bounces = 6; y.diffuse_bounces = 2; y.glossy_bounces = 3; y.transparent_max_bounces = 12; y.sample_clamp_indirect = 6; y.caustics_reflective = False
S.render.resolution_x, S.render.resolution_y = W, H; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = float(os.environ.get("EXP", .8)); S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("NT", 4)); S.render.filepath = saida; S.render.use_persistent_data = False
print("T abre", time.time() - t); bpy.ops.render.render(write_still=True); print("T fim", time.time() - t)
