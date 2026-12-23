# reduz.py entrada.glb saida.glb alvo.json — vira LOW POLY de PS2: decima cada malha guardando pesos, UV e shape keys
# (o Decimate do Blender não aceita shape keys: decima a base e transfere os deslocamentos pela superfície original)
import bpy, sys, json, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
ent, sai, A = sys.argv[-3], sys.argv[-2], json.load(open(sys.argv[-1]))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=ent, merge_vertices=True)
tot = 0
for o in [o for o in bpy.data.objects if o.name.startswith("Icosphere")]: bpy.data.objects.remove(o)
for ob in [o for o in bpy.data.objects if o.type == "MESH"]:
    me = ob.data; nome = me.materials[0].name if me.materials else ob.name; alvo = next((v for k, v in A["tris"].items() if k in nome), None); me.calc_loop_triangles(); n0 = len(me.loop_triangles)
    co = np.array([v.co[:] for v in me.vertices]); keys = {}
    if me.shape_keys:
        b = np.array([d.co[:] for d in me.shape_keys.key_blocks[0].data])
        for k in me.shape_keys.key_blocks[1:]: keys[k.name] = np.array([d.co[:] for d in k.data]) - b
        co = b
    tris = np.array([t.vertices[:] for t in me.loop_triangles]); bvh = BVHTree.FromPolygons([Vector(c) for c in co], [tuple(int(q) for q in t) for t in tris])
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    if keys: ob.shape_key_clear()
    if alvo and alvo < n0:
        gn = {g.index: g.name for g in ob.vertex_groups}
        w = np.full(len(co), 1.0)   # 1 = pode reduzir; menor = segura detalhe
        if "pele" in nome:
            for v in me.vertices:
                d = max(v.groups, key=lambda g: g.weight, default=None); nm = gn[d.group] if d else ""
                if any(q in nm for q in ("index", "middle", "ring", "pinky", "thumb")): w[v.index] = A.get("dedo", 0.35)
                elif nm.startswith("hand"): w[v.index] = 0.5
                elif nm == "head": w[v.index] = 0.45
            if keys:   # boca e pálpebras: onde os shape keys mexem forte
                m = np.zeros(len(co))
                for k, d in keys.items():
                    if k in ("boca", "piscaE", "piscaD"): m = np.maximum(m, np.linalg.norm(d, axis=1) / (np.linalg.norm(d, axis=1).max() + 1e-9))
                w = np.where(m > 0.1, A.get("rosto", 0.12), w)
                if "boca" in keys:   # lábios: onde vizinhos se separam ao abrir a boca, nenhum vértice some
                    d = keys["boca"]; tr = me.loop_triangles; ed = np.array([e.vertices[:] for e in me.edges]); g_ = np.linalg.norm(d[ed[:, 0]] - d[ed[:, 1]], axis=1); lim = 0.12 * np.linalg.norm(d, axis=1).max()
                    lab = {int(v) for e in ed[g_ > lim] for v in e}; print("LABIO", len(lab))
                    for v in lab: w[v] = 0.0
        if "suit" in nome:   # gola, manga e barra: a borda aberta não pode perder ponta (senão a gola "rasga")
            cont = {}
            for p in me.polygons:
                for e in p.edge_keys: cont[e] = cont.get(e, 0) + 1
            viz = {}
            for a, b_ in cont: viz.setdefault(a, []).append(b_); viz.setdefault(b_, []).append(a)
            bd = {v for e, n in cont.items() if n == 1 for v in e}; z = bd | {q for v in bd for q in viz[v]}
            topo = max(co[:, 2]) - 0.16 * (max(co[:, 2]) - min(co[:, 2]))
            for v in z: w[v] = 0.0 if co[v][2] > topo else 0.25
        g = ob.vertex_groups.new(name="_red"); [g.add([i], float(w[i]), "REPLACE") for i in range(len(w))]
        lo, hi = 0.0, 1.0
        def conta(r):
            m = ob.modifiers.new("d", "DECIMATE"); m.ratio = r; m.vertex_group = "_red"; m.vertex_group_factor = 1.0; m.use_collapse_triangulate = True
            dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); n = len(e.loop_triangles); ob.modifiers.remove(m); return n
        for _ in range(9):
            r = (lo + hi) / 2
            if conta(r) > alvo: hi = r
            else: lo = r
        for x in list(ob.modifiers):
            if x.type == "ARMATURE": x.show_viewport = False
        m = ob.modifiers.new("d", "DECIMATE"); m.ratio = hi; m.vertex_group = "_red"; m.vertex_group_factor = 1.0; m.use_collapse_triangulate = True
        while ob.modifiers[0].name != "d": bpy.ops.object.modifier_move_up(modifier="d")
        bpy.ops.object.modifier_apply(modifier="d")
        for x in ob.modifiers: x.show_viewport = True
        ob.vertex_groups.remove(ob.vertex_groups["_red"]); me = ob.data
        if me.normals_domain and me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        for p in me.polygons: p.use_smooth = True
    if "suit" in nome:   # tecido 5 mm pra fora: a pele decimada não fura a camisa
        me.update(); nr = [v.normal.copy() for v in me.vertices]
        for v, n in zip(me.vertices, nr): v.co += n * 0.005
    if keys:
        nv = np.array([v.co[:] for v in me.vertices]); ob.shape_key_add(name="Basis"); bar = []
        from mathutils.kdtree import KDTree
        kd = KDTree(len(co)); [kd.insert(c, i) for i, c in enumerate(co)]; kd.balance(); nn = [v.normal.copy() for v in me.vertices]
        for iv, c in enumerate(nv):
            _, q0, ds = kd.find(Vector(c))
            if ds < 1e-6: bar.append((np.array([q0, q0, q0]), np.array([1.0, 0, 0]))); continue
            ac = [(0, x) for x in bvh.find_nearest_range(Vector(c), 0.01) if x[1].dot(nn[iv]) > 0.2]
            p, _, i, _ = min((x[1] for x in ac), key=lambda x: x[3]) if ac else bvh.find_nearest(Vector(c)); t = tris[i]; a, b_, c_ = co[t]; M = np.stack([b_ - a, c_ - a], 1); s, *_ = np.linalg.lstsq(M, np.array(p) - a, rcond=None); u = np.clip([1 - s.sum(), s[0], s[1]], 0, 1); bar.append((t, u / u.sum()))
        for k, d in keys.items():
            kb = ob.shape_key_add(name=k); kb.value = 0
            for i, (t, u) in enumerate(bar): kb.data[i].co = Vector(nv[i] + u @ d[t])
    me.calc_loop_triangles(); tot += len(me.loop_triangles); print("RED", nome, n0, "->", len(me.loop_triangles)); ob.select_set(False)
    tam = next((v for k, v in A["tex"].items() if k in nome), 128)
    for mt in me.materials:
        for nd in mt.node_tree.nodes:
            if nd.type == "TEX_IMAGE" and nd.image and nd.image.size[0] > tam: w0, h0 = nd.image.size; nd.image.scale(tam, max(8, int(h0 * tam / w0))); nd.image.pack()
print("RED TOTAL", tot)
bpy.ops.export_scene.gltf(filepath=sai, export_format="GLB", export_morph=True, export_morph_normal=True, export_skins=True, export_animations=False, export_yup=True)
