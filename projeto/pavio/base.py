"""Pavio: ferramentas (materiais, malhas, esqueleto com captura de movimento)."""
import bpy, bmesh, math, random, os, hashlib
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise

ANIM = os.environ["PAVIO_ANIM"]  # AnimationLibrary_Godot_Standard.glb (Quaternius, CC0)
C = bpy.context
CACHE = os.environ.get("PAVIO_CACHE", "/tmp/pavio_cache"); os.makedirs(CACHE, exist_ok=True)
R = random.Random(7)

# ---------------------------------------------------------------- materiais
FOG = (0.0150, 0.0160, 0.0330)

def mat(name, build, fog=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    sh = build(nt, N, L)
    out = N("ShaderNodeOutputMaterial")
    if fog:
        cam = N("ShaderNodeCameraData"); lp = N("ShaderNodeLightPath")
        mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = 7; mr.inputs[2].default_value = 24
        mr.inputs[3].default_value = 0; mr.inputs[4].default_value = 0.72 * fog
        L(cam.outputs["View Distance"], mr.inputs[0])
        mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"
        L(mr.outputs[0], mu.inputs[0]); L(lp.outputs["Is Camera Ray"], mu.inputs[1])
        em = N("ShaderNodeEmission"); em.name = "FOG"; em.inputs[0].default_value = (*FOG, 1)
        mx = N("ShaderNodeMixShader"); L(mu.outputs[0], mx.inputs[0]); L(sh, mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); sh = mx.outputs[0]
    L(sh, out.inputs[0])
    return m

def ramp(N, L, src, stops):
    r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = (*c, 1)
    L(src, r.inputs[0]); return r.outputs[0]

def surf(c1, c2, c3, scale=(1, 1, 1), nscale=4, detail=3.5, rough=0.75, bump=0.25, metal=0, fine=40, perobj=0.0, sss=0, coords="Object", glow=None):
    """Superfície gasta: mancha grande + veio + sujeira fina + relevo."""
    def b(nt, N, L):
        tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = scale
        L(tc.outputs[coords], mp.inputs[0])
        oi = N("ShaderNodeObjectInfo")
        n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = nscale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = 0.65
        k = N("ShaderNodeVectorMath"); k.operation = "MULTIPLY_ADD"; k.inputs[1].default_value = (50, 31, 17); L(oi.outputs["Random"], k.inputs[0]); L(mp.outputs[0], k.inputs[2]); L(k.outputs[0], n.inputs["Vector"])
        col = ramp(N, L, n.outputs[0], [(0.3, c1), (0.5, c2), (0.72, c3)])
        f = N("ShaderNodeTexNoise"); f.inputs["Scale"].default_value = fine; f.inputs["Detail"].default_value = 0; L(mp.outputs[0], f.inputs["Vector"])
        big = N("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 0.9; big.inputs["Detail"].default_value = 1; L(tc.outputs[coords], big.inputs["Vector"])
        g = ramp(N, L, big.outputs[0], [(0.35, (0.35,) * 3), (0.65, (1.0,) * 3)])
        m1 = N("ShaderNodeMix"); m1.data_type = "RGBA"; m1.blend_type = "MULTIPLY"; m1.inputs[0].default_value = 0.8; L(col, m1.inputs[6]); L(g, m1.inputs[7])
        colr = m1.outputs[2]
        if perobj:
            hs = N("ShaderNodeHueSaturation"); mr = N("ShaderNodeMapRange"); mr.inputs[3].default_value = 1 - perobj; mr.inputs[4].default_value = 1 + perobj
            L(oi.outputs["Random"], mr.inputs[0]); L(mr.outputs[0], hs.inputs["Value"]); L(colr, hs.inputs["Color"]); colr = hs.outputs[0]
        p = N("ShaderNodeBsdfPrincipled"); L(colr, p.inputs["Base Color"]); p.inputs["Metallic"].default_value = metal
        rr = N("ShaderNodeMapRange"); rr.inputs[3].default_value = rough + 0.15; rr.inputs[4].default_value = rough - 0.25; L(n.outputs[0], rr.inputs[0]); L(rr.outputs[0], p.inputs["Roughness"])
        ad = N("ShaderNodeMath"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = 0.35; L(f.outputs[0], ad.inputs[0]); L(n.outputs[0], ad.inputs[2])
        bp = N("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.06; L(ad.outputs[0], bp.inputs["Height"]); L(bp.outputs[0], p.inputs["Normal"])
        if glow:  # cera acesa por dentro: brilho perto do topo
            sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sx.inputs[0])
            gr = ramp(N, L, sx.outputs[2], [(0.35, (0, 0, 0)), (0.8, (0.30, 0.075, 0.012)), (1.0, (1.0, 0.36, 0.08))])
            L(gr, p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value = glow; p.name = "CERA"
        return p.outputs[0]
    return b

def emis(color, strength, name="E"):
    def b(nt, N, L):
        e = N("ShaderNodeEmission"); e.name = name; e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = strength; return e.outputs[0]
    return b

M = {}
def materiais():
    M["piso"] = mat("piso", surf((.028, .013, .009), (.085, .040, .026), (.17, .088, .058), scale=(9, 0.7, 9), nscale=2.2, rough=.58, bump=.55, perobj=.38))
    M["madeira"] = mat("madeira", surf((.022, .014, .012), (.066, .042, .034), (.13, .088, .070), scale=(8, 8, .7), nscale=2.0, rough=.7, bump=.5, perobj=.25))
    M["madeira_x"] = mat("madeira_x", surf((.022, .014, .012), (.066, .042, .034), (.14, .094, .072), scale=(.7, 8, 8), nscale=2.0, rough=.66, bump=.5, perobj=.25))
    M["parede"] = mat("parede", surf((.030, .036, .054), (.056, .062, .088), (.100, .100, .122), scale=(1.6, 1.6, .5), nscale=1.6, rough=.88, bump=.45, perobj=.22))
    M["ferro"] = mat("ferro", surf((.012, .012, .015), (.035, .034, .040), (.11, .060, .038), nscale=5, rough=.55, metal=.6, bump=.3))
    M["latao"] = mat("latao", surf((.05, .028, .012), (.24, .145, .055), (.42, .27, .11), nscale=3.5, rough=.48, metal=.85, bump=.18))
    M["esmalte"] = mat("esmalte", surf((.05, .035, .035), (.17, .20, .24), (.27, .30, .33), nscale=2.4, rough=.45, bump=.12))
    M["pano"] = mat("pano", surf((.085, .070, .060), (.19, .160, .135), (.30, .26, .21), scale=(3, 3, 1), nscale=4, fine=90, rough=.95, bump=.5))
    M["vestido"] = mat("vestido", surf((.013, .010, .014), (.036, .025, .030), (.078, .052, .052), scale=(5, 5, .8), nscale=3, fine=90, rough=.92, bump=.6))
    M["avental"] = mat("avental", surf((.07, .058, .052), (.17, .145, .125), (.27, .235, .20), scale=(3, 3, 1), nscale=3, fine=90, rough=.95, bump=.4))
    M["pele"] = mat("pele", surf((.12, .075, .066), (.27, .19, .16), (.42, .33, .28), nscale=7, fine=60, rough=.6, bump=.55))
    M["pele_p"] = mat("pele_p", surf((.22, .14, .10), (.40, .28, .20), (.52, .40, .29), nscale=6, rough=.65, bump=.15))
    M["cabelo"] = mat("cabelo", surf((.05, .048, .05), (.13, .125, .13), (.24, .23, .23), scale=(14, 14, 2), nscale=3, rough=.6, bump=.9))
    M["cera"] = mat("cera", surf((.50, .37, .24), (.68, .55, .39), (.78, .67, .50), nscale=3, rough=.42, bump=.10, glow=1.0))
    M["cera_fria"] = mat("cera_fria", surf((.20, .17, .145), (.36, .32, .27), (.46, .42, .36), nscale=3, rough=.5, bump=.2))
    M["preto"] = mat("preto", surf((.004,) * 3, (.006,) * 3, (.010,) * 3, rough=.4, bump=0), fog=0)
    M["olho"] = mat("olho", surf((.003,) * 3, (.004,) * 3, (.006,) * 3, rough=.3, bump=0), fog=0)
    M["silhueta"] = mat("silhueta", surf((.006, .005, .006), (.012, .010, .011), (.022, .018, .018), rough=.9, bump=.3), fog=0)
    M["ceu"] = mat("ceu", emis((.30, .42, .75), 1.3), fog=0)
    M["brilho"] = mat("brilho", emis((1, 1, 1), 3), fog=0)
    M["olhinhos"] = mat("olhinhos", emis((.95, .80, .55), 1.6), fog=0)
    def chama(nt, N, L):
        tc = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], s.inputs[0])
        c = ramp(N, L, s.outputs[2], [(0.0, (.10, .16, .9)), (.18, (1, .42, .08)), (.5, (1, .68, .25)), (1.0, (1, .35, .04))])
        e = N("ShaderNodeEmission"); e.name = "E"; e.inputs[1].default_value = 9; L(c, e.inputs[0]); return e.outputs[0]
    M["chama"] = mat("chama", chama, fog=0)
    def raio(nt, N, L):  # facho de luar falso (barato): emissão transparente
        uv = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); L(uv.outputs["UV"], s.inputs[0])
        a = ramp(N, L, s.outputs[0], [(0, (0,) * 3), (.5, (1,) * 3), (1, (0,) * 3)]); b_ = ramp(N, L, s.outputs[1], [(0, (0,) * 3), (.4, (.45,) * 3), (1, (1,) * 3)])
        mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(a, mu.inputs[0]); L(b_, mu.inputs[1])
        e = N("ShaderNodeEmission"); e.inputs[0].default_value = (.35, .45, .85, 1); st = N("ShaderNodeMath"); st.operation = "MULTIPLY"; st.inputs[1].default_value = .055; L(mu.outputs[0], st.inputs[0]); L(st.outputs[0], e.inputs[1])
        t = N("ShaderNodeBsdfTransparent"); ad = N("ShaderNodeAddShader"); L(t.outputs[0], ad.inputs[0]); L(e.outputs[0], ad.inputs[1]); return ad.outputs[0]
    M["raio"] = mat("raio", raio, fog=0)

# ---------------------------------------------------------------- malhas
def obj(name, bm, m, smooth=False, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); me.materials.append(M[m] if isinstance(m, str) else m); o.location = loc
    C.collection.objects.link(o); return o

def caixa(c, s, m, bev=.03, rot=(0, 0, 0), torto=.0, cuts=0):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    if cuts:
        ax = max(range(3), key=lambda i: s[i]); es = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co)[ax]) > .5 * s[ax]]
        bmesh.ops.subdivide_edges(bm, edges=es, cuts=cuts)
    if bev: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0) > .5], offset=min(bev, min(s) * .4), segments=2, affect="EDGES")
    if torto:
        k = R.random() * 99
        for v in bm.verts: v.co += torto * noise.noise_vector(v.co * .8 + Vector((k, k, 0)))
    o = obj("cx", bm, m, loc=c); o.rotation_euler = rot; return o

def torno(prof, m, seg=32, loc=(0, 0, 0), ondas=0, amp=0, name="torno"):
    bm = bmesh.new(); rings = []
    for r, z in prof:
        k = 0 if not ondas else amp * (1 - z / max(p[1] for p in prof))
        rings.append([bm.verts.new((r * (1 + k * math.sin(ondas * a + 1.3 * math.sin(3 * a))) * math.cos(a), r * (1 + k * math.sin(ondas * a + 1.3 * math.sin(3 * a))) * math.sin(a), z)) for a in (2 * math.pi * i / seg for i in range(seg))])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg): bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, m, True, loc)

def massa(parts, m, vox=.01, smooth=4, wr=0, wrs=20, name="massa", post=None):
    """Escultura: junta bolas/cápsulas (a, b, ra, rb) ou elipsoides (c, (x,y,z)), refaz a malha e alisa."""
    # cache em disco: refazer a malha é a parte lenta da montagem
    ch = repr([[tuple(round(c, 5) for c in x) if hasattr(x, "__len__") or hasattr(x, "to_tuple") else round(x, 5) for x in p] for p in parts]) + repr((vox, smooth, wr, wrs))
    if post: ch += repr(post.__code__.co_code) + repr(post.__code__.co_consts[1:3]) + repr([c.cell_contents for c in post.__closure__ or () if isinstance(c.cell_contents, (int, float))])
    arq = os.path.join(CACHE, hashlib.md5(ch.encode()).hexdigest() + ".npz")
    if os.path.exists(arq):
        d = np.load(arq); me = bpy.data.meshes.new(name); nq = len(d["n"]); me.vertices.add(len(d["v"]) // 3); me.vertices.foreach_set("co", d["v"]); me.loops.add(len(d["l"])); me.loops.foreach_set("vertex_index", d["l"])
        me.polygons.add(nq); me.polygons.foreach_set("loop_start", d["n"]); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", [True] * nq)
        me.materials.append(M[m]); o = bpy.data.objects.new(name, me); C.collection.objects.link(o); return o
    bm = bmesh.new()
    for p in parts:
        if len(p) == 4:
            a, b, ra, rb = Vector(p[0]), Vector(p[1]), p[2], p[3]; d = (b - a).length; n = max(2, int(d / (min(ra, rb) * .35)) + 1)
            n = min(n, 60)
            for i in range(n):
                t = i / (n - 1); r = ra + (rb - ra) * t
                bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(a.lerp(b, t)))
        else:
            mx = Matrix.Translation(p[0]) @ (p[2].to_matrix().to_4x4() if len(p) == 3 else Matrix()) @ Matrix.Diagonal((*p[1], 1))
            bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1, matrix=mx)
    o = obj(name, bm, m, True)
    md = o.modifiers.new("r", "REMESH"); md.mode = "VOXEL"; md.voxel_size = vox; md.use_smooth_shade = True
    s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = smooth
    dg = C.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    if wr or post:
        for v in me.vertices:
            if wr: v.co += v.normal * wr * (noise.fractal(v.co * wrs, 1, 2, 3) - .1)
            if post: v.co = post(v.co)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); l = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", l); n = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", n)
    np.savez(arq + f".{os.getpid()}.npz", v=v, l=l, n=n); os.replace(arq + f".{os.getpid()}.npz", arq); return o

# ---------------------------------------------------------------- esqueleto + captura de movimento
class Rig:
    clips = {}
    def __init__(s, name, fator):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=ANIM)
        for o in set(bpy.data.objects) - before:
            if o.type == "ARMATURE": s.o = o
            else: bpy.data.objects.remove(o)
        s.o.name = name; s.o.animation_data_clear(); s.o.rotation_mode = "XYZ"
        if not Rig.clips: Rig._clips()
        C.view_layer.objects.active = s.o; bpy.ops.object.mode_set(mode="EDIT")
        eb = s.o.data.edit_bones
        for b in eb: b.use_connect = False
        old = {b.name: (b.head.copy(), b.tail.copy()) for b in eb}; new = {}
        def go(b):
            f = fator(b.name); h, t = old[b.name]
            if b.parent:
                ph, _ = old[b.parent.name]; nh = new[b.parent.name][0] + (h - ph) * fator(b.parent.name)
            else: nh = h
            new[b.name] = (nh, nh + (t - h) * f)
            for c in b.children: go(c)
        rolls = {b.name: b.roll for b in eb}
        go(eb["root"])
        for b in eb: b.head, b.tail = new[b.name]
        for b in eb: b.roll = rolls[b.name]
        # pés no chão
        dz = min(new["DEF-toe.L"][0].z, new["DEF-toe.L"][1].z)
        for b in eb:
            if b.name != "root": b.head.z -= dz; b.tail.z -= dz
        bpy.ops.object.mode_set(mode="OBJECT")
        s.P = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in s.o.data.bones}
        s.perna = fator("DEF-thigh.L"); s.pb = s.o.pose.bones
        for b in s.pb: b.rotation_mode = "QUATERNION"
    @staticmethod
    def _clips():
        for a in bpy.data.actions:
            d = {}
            for fc in a.layers[0].strips[0].channelbags[0].fcurves:
                if not fc.data_path.startswith("pose.bones"): continue
                b = fc.data_path.split('"')[1]; k = fc.data_path.rsplit(".", 1)[1]
                if k in ("location", "rotation_quaternion"): d.setdefault((b, k), {})[fc.array_index] = fc
            n = int(round(a.frame_range[1] - a.frame_range[0])); f0 = a.frame_range[0]
            T = {}
            for (b, k), fs in d.items(): T[b, k] = np.array([[fs[i].evaluate(f0 + t) if i in fs else (1.0 if k[0] == "r" and i == 0 else 0.0) for i in range(4 if k[0] == "r" else 3)] for t in range(n + 1)])
            Rig.clips[a.name.split(".")[0]] = (n, T)
    def pose(s, *mix):
        """mix: (clipe, fase em ciclos 0..1, peso)."""
        acc = {}; tot = 0
        for clip, ph, w in mix:
            if w <= 0: continue
            n, T = Rig.clips[clip]; x = (ph % 1.0) * n; i = int(x); f = x - i; j = min(i + 1, n); tot += w
            for key, v in T.items():
                p = v[i] * (1 - f) + (v[j] if key[1][0] != "r" or np.dot(v[i], v[j]) >= 0 else -v[j]) * f
                if key in acc:
                    if key[1][0] == "r" and np.dot(acc[key], p) < 0: p = -p
                    acc[key] = acc[key] + w * p
                else: acc[key] = w * p
        for (b, k), v in acc.items():
            if b not in s.pb: continue
            if k[0] == "r": q = Quaternion(v); q.normalize(); s.pb[b].rotation_quaternion = q
            elif b == "DEF-hips": s.pb[b].location = Vector(v / tot) * s.perna
    def gira(s, bone, eixo, ang):
        """Soma uma rotação em torno de um eixo do ESPAÇO DO BONECO (x = lado, y = frente/trás, z = cima)."""
        b = s.pb[bone]; r = b.bone.matrix_local.to_3x3().inverted() @ Vector(eixo)
        b.rotation_quaternion = Quaternion(r, ang) @ b.rotation_quaternion
    def cabeca(s, pitch, yaw, k=1.0, roll=0.0):
        """Aponta a cabeça direto no espaço do boneco: pitch > 0 olha para baixo; yaw gira para os lados. k = quanto manda sobre a captura."""
        C.view_layer.update(); b = s.pb["DEF-head"]; cur = b.matrix.to_quaternion()
        alvo = Quaternion((0, 0, 1), yaw) @ Quaternion((1, 0, 0), pitch) @ Quaternion((0, 1, 0), roll) @ b.bone.matrix_local.to_quaternion()
        b.matrix = Matrix.Translation(b.matrix.translation) @ cur.slerp(alvo, k).to_matrix().to_4x4(); C.view_layer.update()
    def pele(s, o, bones, k=4):
        """Pesos por distância ao osso (3 mais próximos)."""
        n = len(o.data.vertices); V = np.empty(n * 3); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); D = []
        for b in bones:
            a, c = (np.array(x) for x in s.P[b]); d = c - a; t = np.clip(((V - a) @ d) / (d @ d), 0, 1)[:, None]; D.append(np.linalg.norm(V - (a + t * d), axis=1))
        W = 1 / (np.array(D) + 1e-3) ** k; srt = np.sort(W, 0)[-min(3, len(bones))]; W[W < srt] = 0; W /= W.sum(0)
        for b, w in zip(bones, W):
            g = o.vertex_groups.new(name=b)
            for i in np.nonzero(w > .01)[0]: g.add([int(i)], float(w[i]), "REPLACE")
        s.gruda(o)
    def gruda(s, o, bone=None):
        if bone: g = o.vertex_groups.new(name=bone); g.add(list(range(len(o.data.vertices))), 1, "REPLACE")
        o.parent = s.o; m = o.modifiers.new("a", "ARMATURE"); m.object = s.o; return o
    def passo(s, clip):
        """Distância (m, no tamanho do boneco) que um ciclo anda sem o pé escorregar."""
        n = Rig.clips[clip][0]; ys = []
        for i in range(n):
            s.pose((clip, i / n, 1)); C.view_layer.update()
            ys.append([(s.pb["DEF-toe." + k].head.y, s.pb["DEF-toe." + k].head.z) for k in "LR"])
        ys = np.array(ys); v = []
        for i in range(n):
            j = (i + 1) % n; k = int(ys[i, 1, 1] < ys[i, 0, 1]); v.append(ys[j, k, 0] - ys[i, k, 0])
        return float(np.median([x for x in v if x > 0]) * n)
