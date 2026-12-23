"""Sobrevivente realista: corpo do manequim (Quaternius CC0) + roupa com simulação de tecido + máscara e botas escaneadas (Poly Haven CC0)."""
import bpy, bmesh, math, os, sys, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pavio"))
C = bpy.context; PH = os.environ["PH"]; ANIM = os.environ["PAVIO_ANIM"]

def img(p, dado=False):
    i = bpy.data.images.load(p, check_existing=True)
    if dado: i.colorspace_settings.name = "Non-Color"
    return i

def mat_foto(nome, tex, esc=1.0, cor=None, mist=1.0, rmin=.0, rmax=1.0, nor=1.0, sujo=0.0, sheen=0.0, coord="rest", proj="BOX"):
    """Material de foto projetado em caixa na posição de repouso; cor = tinta por cima do tecido."""
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes["Principled BSDF"]
    if coord == "rest": a = N("ShaderNodeAttribute"); a.attribute_name = "rest"; v = a.outputs["Vector"]
    else: v = N("ShaderNodeTexCoord").outputs[coord]
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (esc,) * 3; L(v, mp.inputs[0])
    def t(s, d):
        n = N("ShaderNodeTexImage"); n.image = img(f"{PH}/tex/{tex}_{s}.jpg", d); n.projection = proj; n.projection_blend = .25; L(mp.outputs[0], n.inputs[0]); return n.outputs[0]
    c = t("Diffuse", False)
    if cor:
        bw = N("ShaderNodeRGBToBW"); L(c, bw.inputs[0]); mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = .02; mr.inputs[2].default_value = .45; mr.inputs[3].default_value = .55; mr.inputs[4].default_value = 1.35; L(bw.outputs[0], mr.inputs[0])
        mu = N("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; mu.inputs[6].default_value = (*cor, 1); L(mr.outputs[0], mu.inputs[7]); c = mu.outputs[2]
    if sujo:
        g = N("ShaderNodeTexNoise"); g.inputs["Scale"].default_value = 5; g.inputs["Detail"].default_value = 8; g.inputs["Roughness"].default_value = .7; L(v, g.inputs[0]); r = N("ShaderNodeMapRange"); r.inputs[1].default_value = .48; r.inputs[2].default_value = .75; r.inputs[4].default_value = sujo; L(g.outputs[0], r.inputs[0])
        mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(r.outputs[0], mx.inputs[0]); L(c, mx.inputs[6]); mx.inputs[7].default_value = (.045, .034, .026, 1); c = mx.outputs[2]
    L(c, p.inputs["Base Color"]); mr = N("ShaderNodeMapRange"); mr.inputs[3].default_value = rmin; mr.inputs[4].default_value = rmax; L(t("Rough", True), mr.inputs[0]); L(mr.outputs[0], p.inputs["Roughness"])
    nm = N("ShaderNodeNormalMap"); nm.inputs[0].default_value = nor; L(t("nor_gl", True), nm.inputs[1])
    if proj == "BOX":  # caixa não tem tangente: usa a altura como relevo
        b = N("ShaderNodeBump"); b.inputs["Strength"].default_value = .5 * nor; b.inputs["Distance"].default_value = .004; hp = f"{PH}/tex/{tex}_Displacement.jpg"; L(t("Displacement", True) if os.path.exists(hp) else t("Rough", True), b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"])
    else: L(nm.outputs[0], p.inputs["Normal"])
    if sheen: p.inputs["Sheen Weight"].default_value = sheen
    return m

def repouso(o):
    a = o.data.attributes.new("rest", "FLOAT_VECTOR", "POINT"); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); a.data.foreach_set("vector", v)

def liso(o): o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))

def importa(a):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f"{PH}/{a}/{a}.gltf"); return [o for o in bpy.data.objects if o not in b]

def dom(o):
    """Osso dominante de cada vértice."""
    g = {v.index: v.name for v in o.vertex_groups}; return [g[max(v.groups, key=lambda x: x.weight).group] if v.groups else "" for v in o.data.vertices]

def recorta(corpo, cond, nome, infla, sub=1):
    """Tira uma peça de roupa do corpo: mesma malha e mesmos pesos, um pouco maior."""
    o = corpo.copy(); o.data = corpo.data.copy(); o.name = nome; C.collection.objects.link(o); d = dom(o); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not cond(d[v.index], v.co)], context="VERTS"); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0008)
    bm.normal_update(); nn = {v: v.normal.copy() for v in bm.verts}
    for v in bm.verts: v.co += nn[v] * (infla(v.co) if callable(infla) else infla)
    if sub: bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=sub, use_grid_fill=True, smooth=.3)
    bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); liso(o); return o

class Sobrevivente:
    def __init__(s, clip="Walk_Loop", fase=.12, sim=True, cor=(.62, .075, .02), atua=None, nq=0):
        import base; from base import Rig; R0 = Rig
        antes = set(bpy.data.objects); s.r = r = Rig("sobrev", lambda n: 1.0)
        # Rig apaga as malhas; reimporta o manequim e prende neste esqueleto
        b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ANIM); n = [o for o in bpy.data.objects if o not in b]; corpo = [o for o in n if o.name.startswith("Mannequin")][0]
        mw = corpo.matrix_world.copy(); corpo.parent = None; corpo.matrix_world = mw
        for o in n:
            if o is not corpo: bpy.data.objects.remove(o)
        bpy.context.view_layer.objects.active = corpo; corpo.data.transform(corpo.matrix_world); corpo.matrix_world = Matrix()
        dz = r.P["DEF-hips"][0].z - .92
        for m in list(corpo.modifiers): corpo.modifiers.remove(m)
        s.corpo = corpo; s.partes = []; P = r.P
        T = lambda *k: (lambda d, c: any(x in d for x in k))
        quad = P["DEF-hips"][0].z
        import base as B; B.M.setdefault("tmp", bpy.data.materials.new("tmp"))
        quad = P["DEF-hips"][0].z; zn = P["DEF-neck"][0].z; H = P["DEF-head"][0]
        def peca(partes, corta, nome, vox, ossos, sub=0):
            o = B.massa(partes, "tmp", vox, 5, name=nome); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if corta(v.co)], context="VERTS")
            # borda reta: alisa o contorno dos cortes
            for _ in range(6):
                bd = [v for v in bm.verts if v.is_boundary]; nv = {v: sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / max(1, sum(e.is_boundary for e in v.link_edges)) for v in bd}
                for v, q in nv.items(): v.co = v.co.lerp(q, .6)
            bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); liso(o); r.pele(o, ossos, 5); o.modifiers.clear(); repouso(o); return o
        prof = [(quad - .27, .205, .165), (quad - .12, .200, .160), (quad, .190, .150), (quad + .12, .172, .138), (quad + .28, .178, .142), (quad + .42, .186, .145), (quad + .50, .165, .125), (quad + .56, .115, .100)]
        jp = []
        for (z0, a0, b0), (z1, a1, b1) in zip(prof, prof[1:]):
            n = 5
            for k in range(n): t = k / n; jp.append(((0, .012, z0 + (z1 - z0) * t), (a0 + (a1 - a0) * t, b0 + (b1 - b0) * t, .055)))
        for k in "LR":
            a, b = P["DEF-upper_arm." + k]; e, h = P["DEF-forearm." + k]; sh = Vector((a.x * .55, a.y - .02, a.z - .01)); jp += [(sh, a, .098, .092), (a, b, .092, .074), (e, h, .074, .058)]
        jp += [((0, H.y + .025, H.z + .100), (.128, .150, .165)), ((0, .045, zn + .02), (.105, .100, .09)), ((0, H.y + .05, H.z + .165), (.108, .125, .10)), ((0, -.045, zn - .015), (.085, .075, .055))]
        fc = Vector((0, H.y - .13, H.z + .085)); xc = abs(P["DEF-hand.L"][0].x) + .005
        jaq = peca(jp, lambda c: c.z < quad - .27 or abs(c.x) > xc or (c.y < H.y - .045 and ((c.x / .098) ** 2 + ((c.z - fc.z) / .145) ** 2) < 1), "jaqueta", .0125, ["DEF-hips", "DEF-spine.001", "DEF-spine.002", "DEF-spine.003", "DEF-neck", "DEF-head"] + [f"DEF-{b}.{k}" for b in ("shoulder", "upper_arm", "forearm") for k in "LR"])
        cp = [((0, .012, quad + .05), (.165, .125, .10)), ((0, .015, quad - .03), (.165, .13, .09))]
        for k, s_ in (("L", 1), ("R", -1)):
            a, b = P["DEF-thigh." + k]; e, h = P["DEF-shin." + k]; cp += [(a, b, .108, .088), (e, e.lerp(h, .28), .088, .066), (e.lerp(h, .28), h, .062, .050)]
        cp2 = lambda c: c.z > quad + .10 or c.z < .125
        calca = peca(cp, cp2, "calca", .0125, ["DEF-hips"] + [f"DEF-{b}.{k}" for b in ("thigh", "shin") for k in "LR"])
        luva = recorta(corpo, lambda d, c: "hand" in d or "f_" in d or "thumb" in d or ("forearm" in d and abs(c.x) > .70), "luvas", .005, 0); repouso(luva)
        s.jaq, s.calca, s.luva = jaq, calca, luva; s.H = H
        # corpo só serve de apoio (colisão)
        for o in (corpo, jaq, calca, luva): o.parent = r.o; m = o.modifiers.new("arm", "ARMATURE"); m.object = r.o
        # pose: T -> andar
        r.pose(("A_TPose", 0, 1)); s.chave(1); r.pose((clip, fase, 1)); s.postura(); s.chave(26); s.chave(48)
        if atua:  # atuação inteira: 24 quadros para chegar na pose, 6 parado, depois n quadros
            s.r.o.animation_data_clear(); r.pose(("A_TPose", 0, 1)); s.chave(1)
            for f in range(nq + 1): atua(s, f / 24); s.chave(30 + f) if f else (s.chave(24), s.chave(30))
            s.fim = 30 + nq; s.simula(); return
        if sim: s.simula()
        C.scene.frame_set(46); C.view_layer.update()
    def postura(s):
        s.r.gira("DEF-spine.002", (1, 0, 0), .06); s.r.gira("DEF-neck", (1, 0, 0), .22); s.r.gira("DEF-head", (1, 0, 0), .20)  # olha para o chão
        for k, q in (("L", 1), ("R", -1)): s.r.gira("DEF-upper_arm." + k, (0, 1, 0), -.10 * q)
    def chave(s, f):
        for b in s.r.pb: b.keyframe_insert("rotation_quaternion", frame=f); b.keyframe_insert("location", frame=f)
    def simula(s):
        w = s.corpo.modifiers.new("solda", "WELD"); w.merge_threshold = .001; d = s.corpo.modifiers.new("magro", "DISPLACE"); d.strength = -.007; d.mid_level = 0
        s.corpo.modifiers.new("col", "COLLISION"); s.corpo.collision.thickness_outer = .004; s.corpo.hide_render = True; s.corpo.collision.cloth_friction = 12
        def pano(o, pin, massa, dobra, encolhe):
            g = o.vertex_groups.new(name="pino")
            for v in o.data.vertices: w = pin(v.co); (g.add([v.index], w, "REPLACE") if w > 0 else None)
            m = o.modifiers.new("pano", "CLOTH"); c = m.settings; c.quality = 8; c.mass = massa; c.tension_stiffness = c.compression_stiffness = 22; c.shear_stiffness = 10; c.bending_stiffness = dobra; c.tension_damping = 8; c.air_damping = 2; c.vertex_group_mass = "pino"; c.shrink_min = encolhe; m.collision_settings.distance_min = .004; m.collision_settings.collision_quality = 4; m.point_cache.frame_start = 1; m.point_cache.frame_end = getattr(s, "fim", 48)
        zc = s.r.P["DEF-neck"][0].z
        q = s.r.P["DEF-hips"][0].z; xm = abs(s.r.P["DEF-hand.L"][0].x)
        pano(s.jaq, lambda c: 1.0 if c.z > zc + .02 else (.9 if abs(c.x) > xm - .035 else max(0, min(.6, (c.z - (zc - .13)) / .15 * .6)) if abs(c.x) < .22 else 0), .32, .35, -.045)
        fi = float(os.environ.get("FIRME", 0))   # pernas abertas: segura o tecido no corpo para o gancho não descer
        pano(s.calca, lambda c: 1 if c.z > q + .05 else max(fi, min(.95, (.36 - c.z) / .12)), .30, .4, -.045)
        s.calca.modifiers.new("col", "COLLISION"); s.calca.collision.thickness_outer = .004; s.calca.collision.cloth_friction = 5
        if hasattr(s, "fim"):
            s.quadros = {"jaq": [], "calca": []}
            for f in range(1, s.fim + 1):
                C.scene.frame_set(f)
                if f < 30: continue
                dg = C.evaluated_depsgraph_get()
                for k, o in (("jaq", s.jaq), ("calca", s.calca)): m = o.evaluated_get(dg).data; v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", v); s.quadros[k].append(v)
            return
        for f in range(1, 47): C.scene.frame_set(f)

    def veste(s):
        """Botas, máscara com filtro e mochila: escaneados ou esculpidos, presos no esqueleto em repouso."""
        import base as B; r = s.r; P = r.P; s.pecas = [s.luva]
        fr = C.scene.frame_current; C.scene.frame_set(0); ant = [(b, b.rotation_quaternion.copy(), b.location.copy()) for b in r.pb]
        n = importa("rubber_boots")
        for o in n:
            if o.type != "MESH": continue
            if "dirt" not in o.name: bpy.data.objects.remove(o); continue
            k = "R" if o.name.endswith("_r") else "L"; o.parent = None; o.data.transform(o.matrix_world); o.matrix_world = Matrix(); v = o.data.vertices; cx = (min(q.co.x for q in v) + max(q.co.x for q in v)) / 2
            an = P["DEF-foot." + k][0]; sc = 1.13; ap = max(q.co.z for q in v) * sc
            topo = [q.co.y for q in v if q.co.z > .30]; ty = sum(topo) / len(topo); jo = P["DEF-shin." + k][0]
            for q in v:
                z = q.co.z * sc; t = max(0, min(1, z / ap)); e = 1 + .22 * t; q.co = Vector(((q.co.x - cx) * sc * e + an.x + (jo.x - an.x) * t * .7, (q.co.y - ty) * sc * e + an.y + .005 + (jo.y - an.y) * t * .7, z))
            print("BOTA", k, "alto", round(ap, 3), "boca", [round(max(getattr(q.co, x) for q in v if q.co.z > ap - .06) - min(getattr(q.co, x) for q in v if q.co.z > ap - .06), 3) for x in "xy"], "joelho", jo[:], "tornozelo", an[:])
            r.pele(o, [f"DEF-{b}.{k}" for b in ("shin", "foot", "toe")], 5); s.pecas.append(o)
        g = [o for o in importa("old_gas_mask") if o.type == "MESH"][0]; g.parent = None; g.data.transform(g.matrix_world); g.matrix_world = Matrix(); H = s.H
        for q in g.data.vertices:  # máscara na cabeça; filtro pendurado no peito com a mangueira em curva
            c = q.co; t = max(0, min(1, (-.10 - c.z) / .35)); t = t * t * (3 - 2 * t); z = c.z if c.z > -.10 else -.10 + (c.z + .10) * .52
            q.co = Vector((c.x * 1.04 * (1 - .15 * t), (c.y * 1.04 + .012) + (.012) * t - .075 * math.sin(math.pi * min(1, t * .9)) - .035 * t, z * 1.0)) + Vector((0, H.y + .005, H.z + .108))
        vh = g.vertex_groups.new(name="DEF-head"); vs = g.vertex_groups.new(name="DEF-spine.003")
        for q in g.data.vertices:
            t = max(0, min(1, (H.z + .01 - q.co.z) / .26)); t = t * t * (3 - 2 * t); vh.add([q.index], 1 - t, "REPLACE"); vs.add([q.index], t, "REPLACE")
        g.parent = r.o; m = g.modifiers.new("a", "ARMATURE"); m.object = r.o; s.masc = g; s.pecas.append(g)
        # mochila
        B.M["lona"] = mat_foto("lona", "denim_fabric_04", 4, (.115, .135, .06), sujo=.75, nor=1.6); B.M["couro"] = mat_foto("couro2", "brown_leather", 5, (.16, .07, .03), rmin=.35, rmax=.7, sujo=.4); B.M["colcha"] = mat_foto("colcha", "waffle_pique_cotton", 4, (.02, .19, .22), sujo=.55, nor=1.5); B.M["metal"] = B.mat("metal", (.35, .3, .22), .35) if False else None
        me = bpy.data.materials.new("fivela"); me.use_nodes = True; p = me.node_tree.nodes["Principled BSDF"]; p.inputs["Metallic"].default_value = 1; p.inputs["Roughness"].default_value = .38; p.inputs["Base Color"].default_value = (.42, .33, .2, 1); B.M["metal"] = me
        T3 = P["DEF-spine.003"]; y0 = .165; z0 = P["DEF-hips"][0].z + .02; z1 = P["DEF-neck"][0].z - .06; a = (z1 - z0)
        def cx(x, y, z, lx, ly, lz, n=4, r_=.05):
            n = int(n * 2.2)  # caixa macia feita de esferas
            out = []
            for i in np.linspace(-1, 1, n):
                for k in np.linspace(-1, 1, n + 1): out.append(((x + i * (lx - r_), y, z + k * (lz - r_)), (r_ * 1.15, ly * (1 - .18 * abs(k) ** 3), r_ * 1.15)))
            return out
        def rug(o, f=26, k=.006):
            for q in o.data.vertices: c = q.co; q.co = c + q.normal * (noise.noise(Vector((c.x * f, c.y * f, c.z * f * .45))) * k + noise.noise(c * f * 2.4) * k * .35)
        pr = []
        def add(o, k=None): liso(o); repouso(o); r.gruda(o, "DEF-spine.003"); pr.append(o); s.pecas.append(o); return o
        zc_ = (z0 + z1) / 2
        o = B.massa(cx(0, y0 + .055, zc_, .165, .115, a / 2, 5, .07), "lona", .009, 6, name="mochila"); rug(o, 14, .011); add(o)
        o = B.massa(cx(0, y0 + .150, z0 + .13, .115, .055, .095, 4, .05), "lona", .008, 4, name="bolso"); rug(o, 20, .007); add(o)
        o = B.massa(cx(0, y0 + .070, z1 - .015, .175, .125, .055, 5, .05) + cx(0, y0 + .175, z1 - .07, .15, .022, .075, 5, .04), "lona", .008, 4, name="tampa"); rug(o, 18, .008); add(o)
        for q in (1, -1): o = B.massa(cx(q * .185, y0 + .05, z0 + .12, .045, .07, .10, 3, .035), "lona", .008, 4, name="lat"); rug(o, 22, .006); add(o)
        # colchonete enrolado (espiral de verdade)
        bm = bmesh.new(); ant_ = None; N_ = 130
        for i in range(N_):
            an = i / N_ * 9 * math.pi * 2 / 2; ra = .018 + .052 * i / N_; ln = []
            for j in range(41): x = -.225 + .45 * j / 40; k = 1 - .09 * math.exp(-((abs(x) - .12) / .018) ** 2); ln.append(bm.verts.new((x, math.cos(an) * ra * k + noise.noise(Vector((x * 9, an, 0))) * .003, math.sin(an) * ra * k + noise.noise(Vector((x * 9, an, 5))) * .003)))
            if ant_: [bm.faces.new((ant_[j], ant_[j + 1], ln[j + 1], ln[j])) for j in range(40)]
            ant_ = ln
        m = bpy.data.meshes.new("rolo"); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new("rolo", m); C.collection.objects.link(o); m.materials.append(B.M["colcha"]); m.transform(Matrix.Translation((0, y0 + .085, z1 + .095))); add(o); so = o.modifiers.new("e", "SOLIDIFY"); so.thickness = .007
        def fita(pts, larg, mat, normal, nome, esp=.004, gr=True):
            P_ = [Vector(p) for p in pts]; bm = bmesh.new(); L_ = None; n = len(P_)
            for i, p in enumerate(P_):
                t = (P_[min(i + 1, n - 1)] - P_[max(i - 1, 0)]).normalized(); nr = Vector(normal(p)).normalized(); b = t.cross(nr).normalized() * larg / 2; l = [bm.verts.new(p + b * k) for k in (-1, -.33, .33, 1)]
                if L_: [bm.faces.new((L_[k], L_[k + 1], l[k + 1], l[k])) for k in range(3)]
                L_ = l
            m = bpy.data.meshes.new(nome); bm.to_mesh(m); bm.free(); o = bpy.data.objects.new(nome, m); C.collection.objects.link(o); m.materials.append(B.M[mat]); liso(o); repouso(o)
            if gr: add(o)
            q = o.modifiers.new("e", "SOLIDIFY"); q.thickness = esp; q.offset = 0; return o
        for q in (.12, -.12):  # cintas do rolo e da tampa
            c0 = Vector((q, y0 + .085, z1 + .095)); fita([c0 + Vector((0, math.cos(a_) * .069, math.sin(a_) * .069)) for a_ in np.linspace(0, 2 * math.pi, 26)], .024, "couro", lambda p: p - c0, "cinta")
            fita([(q * .62, y0 + .205 + .012 * math.sin(k * 3), z1 - .03 - k * .17) for k in np.linspace(0, 1, 9)], .024, "couro", lambda p: (0, 1, 0), "cinta2")
            bpy.ops.mesh.primitive_torus_add(major_radius=.016, minor_radius=.0028, major_segments=4, location=(q * .62, y0 + .222, z1 - .16), rotation=(math.pi / 2, math.pi / 4, 0)); o = C.object; o.data.materials.append(me); o.data.transform(o.matrix_world); o.matrix_world = Matrix(); add(o)
        # alças por cima dos ombros, encostadas na jaqueta a cada quadro
        s.alcas = []
        for q in (1, -1):
            pt = [(q * .10, .19, z1 + .0), (q * .105, .15, z1 + .075), (q * .11, .05, z1 + .115), (q * .115, -.06, z1 + .06), (q * .12, -.15, z1 - .06), (q * .135, -.17, z1 - .18), (q * .155, -.15, z1 - .25), (q * .19, -.08, z1 - .31), (q * .20, .06, z1 - .34)]
            cv = [Vector(p) for p in pt]; den = [cv[int(t)].lerp(cv[min(int(t) + 1, 8)], t % 1) for t in np.linspace(0, 8, 60)]
            for _ in range(8): den = [den[0]] + [(den[i - 1] + den[i] * 2 + den[i + 1]) / 4 for i in range(1, 59)] + [den[-1]]
            o = fita(den, .052, "lona", lambda p: (p.x * .3, p.y - .01, p.z - (z1 - .12)), "alca", .010, False); r.pele(o, ["DEF-spine.002", "DEF-spine.003", "DEF-shoulder.L", "DEF-shoulder.R"], 5)
            w = o.modifiers.new("cola", "SHRINKWRAP"); w.target = s.jaq; w.wrap_method = "NEAREST_SURFACEPOINT"; w.wrap_mode = "ABOVE_SURFACE"; w.offset = .009
            sm = o.modifiers.new("macio", "SMOOTH"); sm.factor = .5; sm.iterations = 14; ms = o.modifiers; ms.move(ms.find("cola"), ms.find("e")); ms.move(ms.find("macio"), ms.find("e")); s.pecas.append(o); s.alcas.append(o)
        for b, q, l in ant: b.rotation_quaternion, b.location = q, l
        C.scene.frame_set(fr); return s
    def calca_pernas(s):
        """Calça com duas pernas separadas, cada uma presa só à própria coxa e canela e entrando na bota (a peça única era puxada para o meio e a perna sumia)."""
        import base as B; r = s.r; P = r.P; arq = []; qz = P["DEF-hips"][0].z
        def dobras(o, k):
            a, e, h = P["DEF-thigh." + k][0], P["DEF-shin." + k][0], P["DEF-shin." + k][1]; liso(o); nn = [v.normal.copy() for v in o.data.vertices]
            for v, n in zip(o.data.vertices, nn):
                z = v.co.z; ce = a.lerp(e, max(0, min(1, (a.z - z) / (a.z - e.z)))) if z > e.z else e.lerp(h, min(1, (e.z - z) / (e.z - h.z))); an = math.atan2(v.co.y - ce.y, v.co.x - ce.x)
                w = .35 + .9 * math.exp(-((z - e.z) / .09) ** 2) + 1.1 * math.exp(-((z - .47) / .07) ** 2); q = Vector((math.cos(an) * 1.1 + (3 if k == "L" else 7), math.sin(an) * 1.1, z * 15 + .9 * math.sin(an + z * 9)))
                v.co += n * (.0085 * w * (abs(noise.noise(q)) * 2 - .55) + .003 * noise.noise(q * 2.3))
        for k in "LR":
            a, b = P["DEF-thigh." + k]; e, h = P["DEF-shin." + k]; m = e.lerp(h, .30); p = [(a, a.lerp(b, .45), .078, .090), (a.lerp(b, .45), b, .090, .080), (e, m, .080, .070), (m, h, .062, .040)]
            o = B.massa(p, "tmp", .0125, 5, name="perna" + k); dobras(o, k); boca = .41; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < boca - .07], context="VERTS")   # dentro da bota não precisa de tecido
            for v in bm.verts:
                if v.co.z < boca + .02: ce = e.lerp(h, (e.z - v.co.z) / (e.z - h.z)); d = v.co - ce; d.z = 0; v.co -= d * .30 * min(1, (boca + .02 - v.co.z) / .05)
            bm.to_mesh(o.data); bm.free(); r.pele(o, [f"DEF-{x}.{k}" for x in ("thigh", "shin")], 6); o.modifiers.clear(); o.parent = None; arq.append(o)
        o = B.massa([((0, .008, qz + .02), (.135, .092, .10))], "tmp", .0125, 5, name="quadril"); r.pele(o, ["DEF-hips"], 5); o.modifiers.clear(); o.parent = None; arq.append(o)
        bpy.ops.object.select_all(action="DESELECT")
        for o in arq: o.select_set(True)
        bpy.context.view_layer.objects.active = arq[0]; bpy.ops.object.join(); o = arq[0]; o.name = "calca"; o.data.materials.clear(); liso(o); repouso(o); o.parent = r.o; o.modifiers.new("arm", "ARMATURE").object = r.o
        bpy.data.objects.remove(s.calca); s.calca = o; return s
    def materiais(s, cor=(.70, .10, .012)):
        s.jaq.data.materials.append(mat_foto("jaqueta", "denim_fabric_06", 3.5, cor, rmin=.28, rmax=.62, sujo=.6, nor=.9)); s.calca.data.materials.append(mat_foto("jeans", "denim_fabric_04", 3, (.05, .062, .085), sujo=.7)); s.luva.data.materials.append(mat_foto("couro", "brown_leather", 5, (.10, .055, .03), sujo=.4))
        e = s.jaq.modifiers.new("esp", "SOLIDIFY"); e.thickness = .006; e.offset = -1
        for o in (s.jaq, s.calca): m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 1
        return s
