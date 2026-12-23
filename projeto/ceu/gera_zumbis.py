import sys, time; from zumbi import *
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
t = time.time(); Z = [Zumbi(**e) for e in ELENCO]; carrega_ual2()
Z[0].r.pose(("Zombie_Walk_Fwd_Loop", .1, 1)); Z[1].r.pose(("Zombie_Walk_Fwd_Loop", .6, 1)); Z[2].r.pose(("Zombie_Idle_Loop", .3, 1)); Z[3].r.pose(("Zombie_Scratch", .4, 1))
for i, z in enumerate(Z): z.r.o.location = ((i - 1.5) * .85, 0, 0)
C.view_layer.update(); print("T", time.time() - t, [sum(len(o.data.vertices) for o in z.obs) for z in Z])
if len(sys.argv) > 1:
    S = C.scene; S.render.engine = "CYCLES"; S.cycles.samples = 24; w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; n = w.node_tree; e = n.nodes.new("ShaderNodeTexEnvironment"); e.image = img(f"{PH}/hdr/pink_sunrise.hdr"); n.links.new(e.outputs[0], n.nodes["Background"].inputs[0]); S.view_settings.exposure = 1.0
    c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); C.collection.objects.link(c); S.camera = c
    for i, (p, a, l, W, H) in enumerate((((0, -5.5, 1.3), (0, 0, .92), 50, 1100, 720), ((-1.0, -1.35, 1.55), (-1.28, 0, 1.5), 60, 550, 550), ((.55, -1.45, 1.6), (.42, 0, 1.55), 60, 550, 550))):
        c.location = p; c.data.lens = l; c.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); S.render.resolution_x, S.render.resolution_y = W, H; S.render.filepath = f"{sys.argv[1]}/zz{i}.png"; bpy.ops.render.render(write_still=True)
