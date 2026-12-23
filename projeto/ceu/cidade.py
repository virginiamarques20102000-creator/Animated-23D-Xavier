"""Rua abandonada: fachadas, carros, postes e plantas escaneados (Poly Haven CC0), asfalto molhado com poças-espelho e céu rosa/roxo com luzes."""
import random
from pessoa import *
RD = random.Random(7)
def colec(n):
    c = bpy.data.collections.new(n); return c
class Kit:
    """Guarda cada modelo uma vez e espalha cópias leves (instâncias)."""
    def __init__(s): s.c = {}
    def fonte(s, a):
        if a in s.c: return s.c[a]
        L = []
        for o in importa(a):
            if o.type == "MESH": mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = Matrix(); L.append(o)
        for o in L: [k.objects.unlink(o) for k in o.users_collection]
        for o in [o for o in C.scene.collection.all_objects if o.type == "EMPTY"]: bpy.data.objects.remove(o)
        s.c[a] = {o.name.split(".")[0]: o for o in L}; return s.c[a]
    def poe(s, a, nome, loc, rz=0, esc=1, rx=0, ry=0, centro=False, col=None):
        f = s.fonte(a); k = [n for n in f if nome in n] if nome else list(f)
        out = []
        for n in k:
            o = f[n]
            if centro and not o.get("ctr"):
                v = o.data.vertices; xs = [q.co for q in v]; ce = Vector((sum(q.x for q in xs) / len(xs), sum(q.y for q in xs) / len(xs), 0)); o.data.transform(Matrix.Translation(-ce)); o["ctr"] = 1
            d = bpy.data.objects.new(n + "_i", o.data); d.location = loc; d.rotation_euler = (rx, ry, rz); d.scale = (esc,) * 3 if not hasattr(esc, "__len__") else esc; (col or C.scene.collection).objects.link(d); out.append(d)
        return out

LARG = 5.2; CALC = 2.6   # meia rua, calçada
POCAS = [(0.2, -1.5, 2.7, 1.75), (-2.6, 3.5, 1.6, 2.2), (2.2, 6.5, 1.9, 2.8), (-1.0, 11, 2.2, 2.0), (1.5, 17, 2.6, 3.4), (-2.6, 24, 2.0, 5), (3.6, -6, 1.6, 3.0), (-3.4, -5.4, 1.4, 2.4), (1, 34, 3, 6)]

def chao():
    nx, ny = 60, 240; me = bpy.data.meshes.new("rua"); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * LARG, v.co.y * 50 + 36, 0))
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("rua", me); C.collection.objects.link(o)
    m = bpy.data.materials.new("asfalto"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes["Principled BSDF"]; me.materials.append(m)
    g = N("ShaderNodeNewGeometry").outputs["Position"]
    def M(op, a, b=0.0, c_=0.0, cl=False):
        n = N("ShaderNodeMath"); n.operation = op; n.use_clamp = cl
        for i, x in enumerate((a, b, c_)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def T(tex, s_, esc, dado=True):
        mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (esc,) * 3; L(g, mp.inputs[0]); t = N("ShaderNodeTexImage"); t.image = img(f"{PH}/tex/{tex}_{s_}.jpg", dado); L(mp.outputs[0], t.inputs[0]); return t.outputs[0]
    def R(x, a, b, c_=0., d=1.):
        n = N("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; L(x, n.inputs[0]); [setattr(n.inputs[i + 1], "default_value", v) for i, v in enumerate((a, b, c_, d))]; return n.outputs[0]
    def MX(f, a, b, bt="MIX"):
        n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = bt
        for i, x in ((0, f), (6, a), (7, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            elif isinstance(x, tuple): n.inputs[i].default_value = (*x, 1)
            else: L(x, n.inputs[i])
        return n.outputs[2]
    def NO(esc, det=4, ro=.55): n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = esc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = ro; L(g, n.inputs[0]); return n.outputs[0]
    sx = N("ShaderNodeSeparateXYZ"); L(g, sx.inputs[0]); X, Y = sx.outputs[0], sx.outputs[1]
    h = T("road_damaged_2", "Displacement", .36); gr = NO(.42, 5); fino = NO(2.6, 6, .6)
    # nível da água: elipses deformadas por ruído + relevo da foto
    campo = None
    for (cx, cy, rx, ry) in POCAS:
        d = M("ADD", M("POWER", M("ABSOLUTE", M("DIVIDE", M("SUBTRACT", X, cx), rx)), 2.0), M("POWER", M("ABSOLUTE", M("DIVIDE", M("SUBTRACT", Y, cy), ry)), 2.0)); campo = d if campo is None else M("MINIMUM", campo, d)
    prof = M("SUBTRACT", 1.0, M("ADD", campo, M("ADD", M("MULTIPLY", M("SUBTRACT", fino, .5), 1.9), M("MULTIPLY", M("SUBTRACT", h, .5), .9))))
    agua = R(prof, -.02, .06); beira = R(prof, -1.1, .0)
    c = MX(R(gr, .35, .65), T("road_damaged_2", "Diffuse", .36, False), T("worn_asphalt", "Diffuse", .5, False)); c = MX(1.0, c, MX(R(NO(1.1, 6), .3, .7), (.55, .55, .6), (1.0, .95, .92)), "MULTIPLY")
    # faixa central amarela gasta e linhas brancas
    ab = M("ABSOLUTE", M("SUBTRACT", M("ABSOLUTE", X), .13)); am = M("MULTIPLY", R(ab, .065, .05), R(NO(7, 8, .7), .40, .56)); c = MX(M("MULTIPLY", am, .85), c, (.62, .30, .015))
    lb = M("MULTIPLY", R(M("ABSOLUTE", M("SUBTRACT", M("ABSOLUTE", X), 4.4)), .065, .05), R(NO(6, 8, .7), .42, .58)); c = MX(M("MULTIPLY", lb, .8), c, (.55, .53, .5))
    mus = M("MULTIPLY", R(NO(1.7, 8, .65), .55, .72), R(h, .55, .3)); c = MX(M("MULTIPLY", mus, .8), c, (.045, .085, .012))
    c = MX(M("MULTIPLY", beira, .62), c, (.008, .008, .009)); c = MX(M("MULTIPLY", agua, .9), c, (.006, .008, .010)); L(c, p.inputs["Base Color"])
    ro = M("ADD", M("MULTIPLY", T("road_damaged_2", "Rough", .36), .50), .20); ro = M("SUBTRACT", ro, M("MULTIPLY", beira, .16)); n = N("ShaderNodeMix"); L(agua, n.inputs[0]); L(ro, n.inputs[2]); n.inputs[3].default_value = .012; L(n.outputs[0], p.inputs["Roughness"])
    n = N("ShaderNodeMix"); L(agua, n.inputs[0]); n.inputs[2].default_value = 1.5; n.inputs[3].default_value = 1.62; L(n.outputs[0], p.inputs["IOR"])
    b = N("ShaderNodeBump"); b.inputs["Distance"].default_value = .06; L(M("ADD", h, M("MULTIPLY", T("worn_asphalt", "Displacement", .9), .45)), b.inputs["Height"]); L(M("SUBTRACT", 1.0, agua), b.inputs["Strength"])
    # ondinhas bem leves na água
    o4 = N("ShaderNodeTexNoise"); o4.noise_dimensions = "4D"; o4.inputs["Scale"].default_value = 3.2; o4.inputs["Detail"].default_value = 2; L(g, o4.inputs["Vector"]); o4.inputs["W"].default_value = 1; o4.name = "onda"
    b2 = N("ShaderNodeBump"); b2.inputs["Distance"].default_value = .004; 
    # anéis de quem pisa na água
    pt = N("ShaderNodeCombineXYZ"); pt.name = "pisada"; vm = N("ShaderNodeVectorMath"); vm.operation = "DISTANCE"; L(g, vm.inputs[0]); L(pt.outputs[0], vm.inputs[1]); dd = vm.outputs["Value"]; tq = N("ShaderNodeValue"); tq.name = "pisada_t"; aq = N("ShaderNodeValue"); aq.name = "pisada_f"; aq.outputs[0].default_value = 0
    an = M("MULTIPLY", M("MULTIPLY", M("SINE", M("SUBTRACT", M("MULTIPLY", dd, 42.0), M("MULTIPLY", tq.outputs[0], 34.0))), M("EXPONENT", M("MULTIPLY", dd, -2.2))), M("MULTIPLY", aq.outputs[0], R(M("SUBTRACT", M("MULTIPLY", tq.outputs[0], .81), dd), 0, .12)))
    L(M("ADD", o4.outputs[0], an), b2.inputs["Height"]); L(M("MULTIPLY", agua, .22), b2.inputs["Strength"]); L(b.outputs[0], b2.inputs["Normal"]); L(b2.outputs[0], p.inputs["Normal"])
    o.modifiers.clear(); return o

def molhado(m, k=.55, cor=.8):
    """Deixa um material escaneado com cara de recém-chovido."""
    p = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not p: return
    nt = m.node_tree; i = p.inputs["Roughness"]
    if i.links: s_ = i.links[0].from_socket; n = nt.nodes.new("ShaderNodeMath"); n.operation = "MULTIPLY"; n.inputs[1].default_value = k; nt.links.new(s_, n.inputs[0]); nt.links.new(n.outputs[0], i)
    else: i.default_value *= k

def pinta_fachada(m0, tom, i):
    n_ = f"{m0.name}_p{i}"; m = bpy.data.materials.get(n_)
    if m: return m
    m = m0.copy(); m.name = n_; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); q = p.inputs["Base Color"]
    if not q.links: return m
    s = q.links[0].from_socket; g = N("ShaderNodeNewGeometry").outputs["Position"]; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.3, 1.3, .16); L(g, mp.inputs[0]); a = N("ShaderNodeTexNoise"); a.inputs["Scale"].default_value = 1.6; a.inputs["Detail"].default_value = 8; a.inputs["Roughness"].default_value = .68; L(mp.outputs[0], a.inputs[0]); b = N("ShaderNodeTexNoise"); b.inputs["Scale"].default_value = .55; b.inputs["Detail"].default_value = 7; b.inputs["Roughness"].default_value = .65; L(g, b.inputs[0])
    def R(x, u, v, lo, hi): n = N("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; L(x, n.inputs[0]); [setattr(n.inputs[k + 1], "default_value", w) for k, w in enumerate((u, v, lo, hi))]; return n.outputs[0]
    def X(f_, a_, b_, t="MIX"):
        n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = t
        for k, w in ((0, f_), (6, a_), (7, b_)):
            if isinstance(w, tuple): n.inputs[k].default_value = (*w, 1)
            elif isinstance(w, (int, float)): n.inputs[k].default_value = w
            else: L(w, n.inputs[k])
        return n.outputs[2]
    c_ = X(R(b.outputs[0], .60, .50, .25, 1), s, tom, "MULTIPLY")          # tinta descascada
    c_ = X(R(a.outputs[0], .47, .72, 0, .85), c_, (.030, .026, .024))      # escorridos
    sz = N("ShaderNodeSeparateXYZ"); L(g, sz.inputs[0]); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(R(sz.outputs[2], 2.6, .1, 0, 1), mu.inputs[0]); L(R(b.outputs[0], .38, .55, .15, 1), mu.inputs[1]); c_ = X(mu.outputs[0], c_, (.030, .050, .012)); L(c_, q); return m

def predio(K, x, y0, lado, vaos, andares, tom, col):
    """Prédio modular: porta/janela por vão, cornija no topo. lado=+1 fica à direita olhando para -x."""
    a = "modular_urban_apartments_facade"; rz = -math.pi / 2 * lado
    def P(nome, u, z, dx0, dz0, dp=0):
        f = K.fonte(a).get(nome)
        if not f: return
        d = bpy.data.objects.new(nome, f.data); R_ = Matrix.Rotation(rz, 4, "Z"); d.matrix_world = Matrix.Translation((x, y0 + (u if lado < 0 else vaos * 3 - u) , z)) @ R_ @ Matrix.Translation((-dx0, -dp, -dz0)); col.objects.link(d)
        for sl in range(len(d.material_slots)):
            m0 = f.data.materials[sl]
            if m0 and "glass" not in m0.name.lower() and "window" not in m0.name.lower(): d.material_slots[sl].link = "OBJECT"; d.material_slots[sl].material = pinta_fachada(m0, tom, "%d%d%d" % tuple(int(q * 9) for q in tom))
        return d
    for i in range(vaos):
        u = i * 3; P("base_standard_01", u + 0, 0, -3, -2); P("dado_standard_standard_01", u, .75, -3, -1)
        for k in range(andares):
            z = 1.25 + k * 3.2; t = RD.choice(("centered_double", "centered_double", "centered_large", "centered_small")); X0 = {"centered_double": 16, "centered_large": 8, "centered_small": 12}[t]
            v = RD.choice(("01", "02", "03")); Z0 = {"01": 4, "02": 8, "03": 12}[v]
            if k == 0 and RD.random() < .3: P("wall_door_centered_large_01", u, z, 8, 0); P("door_centered_large_01", u, z, 8, 0)
            else:
                P(f"wall_window_{t}_{v}", u, z, X0, Z0)
                if RD.random() < .86: P(f"window_{t}_{v}", u, z, X0, Z0)
            P("cornice_standard_standard_01", u, z + 3.0, -3, 3.4)
        P("crown_standard_standard_01", u, 1.25 + andares * 3.2, -3, 4)
    H = 2 + andares * 3.2; bpy.ops.mesh.primitive_cube_add(size=1); o = C.object; o.name = "miolo"; o.scale = (6, vaos * 3 - .02, H - .3); o.location = (x + lado * 3.5, y0 + vaos * 1.5, H / 2); m = bpy.data.materials.get("escuro") or bpy.data.materials.new("escuro"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.012, .012, .016, 1); o.data.materials.append(m)

def torre(x, y, w, d, h, f, az=0):
    bpy.ops.mesh.primitive_cube_add(size=1); o = C.object; o.scale = (w, d, h); o.location = (x, y, h / 2); o.rotation_euler.z = az; bpy.ops.object.transform_apply(location=False, rotation=False)
    m = bpy.data.materials.get("torre" + f) or bpy.data.materials.new("torre" + f)
    if len(m.node_tree.nodes) < 4 if m.node_tree else True:
        m.use_nodes = True; nt = m.node_tree; p = nt.nodes["Principled BSDF"]; N = nt.nodes.new; L = nt.links.new; k = int(f)
        tc = N("ShaderNodeTexCoord").outputs["Object"]; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.12,) * 3; L(tc, mp.inputs[0]); t = N("ShaderNodeTexImage"); t.image = img(f"{PH}/tex/concrete_wall_008_Diffuse.jpg"); t.projection = "BOX"; L(mp.outputs[0], t.inputs[0])
        s = N("ShaderNodeSeparateXYZ"); L(tc, s.inputs[0]); a = N("ShaderNodeMath"); L(s.outputs[0], a.inputs[0]); L(s.outputs[1], a.inputs[1]); co = N("ShaderNodeCombineXYZ"); L(a.outputs[0], co.inputs[0]); L(s.outputs[2], co.inputs[1])
        b = N("ShaderNodeTexBrick"); b.offset = 0; b.inputs["Scale"].default_value = 1; b.inputs["Brick Width"].default_value = (1.6, 2.4, 3.2, 1.9)[k]; b.inputs["Row Height"].default_value = 3.3; b.inputs["Mortar Size"].default_value = (.32, .42, .30, .5)[k]; b.inputs["Mortar Smooth"].default_value = 0; b.inputs["Color1"].default_value = (.006, .008, .012, 1); b.inputs["Color2"].default_value = (.03, .035, .05, 1); L(co.outputs[0], b.inputs["Vector"])
        mt = N("ShaderNodeMix"); mt.data_type = "RGBA"; mt.blend_type = "MULTIPLY"; mt.inputs[0].default_value = 1; L(t.outputs[0], mt.inputs[6]); mt.inputs[7].default_value = ((.9, .75, .65, 1), (.55, .6, .7, 1), (.8, .6, .5, 1), (.7, .7, .75, 1))[k]; L(mt.outputs[2], b.inputs["Mortar"]); L(b.outputs[0], p.inputs["Base Color"]); r = N("ShaderNodeMapRange"); r.inputs[3].default_value = .08; r.inputs[4].default_value = .8; L(b.outputs[1], r.inputs[0]); L(r.outputs[0], p.inputs["Roughness"])
    o.data.materials.append(m); return o

def espalha(K, a, nome, n, onde, esc=(.8, 1.4), incl=.12):
    f = K.fonte(a); k = [q for q in f if nome in q]
    for _ in range(n):
        l = onde(); K.poe(a, RD.choice(k), l, RD.random() * 6.3, RD.uniform(*esc), RD.uniform(-incl, incl), RD.uniform(-incl, incl), centro=True)

def nevoa(cor=(.80, .27, .46), dens=.0042):
    """Névoa colorida dentro de cada material: não gasta amostra e não treme no vídeo."""
    g = bpy.data.node_groups.new("NEVOA", "ShaderNodeTree"); g.interface.new_socket("S", in_out="INPUT", socket_type="NodeSocketShader"); g.interface.new_socket("S", in_out="OUTPUT", socket_type="NodeSocketShader"); N = g.nodes.new; L = g.links.new
    i, o = N("NodeGroupInput"), N("NodeGroupOutput"); lp = N("ShaderNodeLightPath"); ge = N("ShaderNodeNewGeometry"); s = N("ShaderNodeSeparateXYZ"); L(ge.outputs["Position"], s.inputs[0])
    def M(op, a, b=0.0):
        n = N("ShaderNodeMath"); n.operation = op
        for k, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: L(x, n.inputs[k])
        return n.outputs[0]
    d = M("MAXIMUM", M("SUBTRACT", lp.outputs["Ray Length"], 6), 0); alt = M("ADD", M("MULTIPLY", M("EXPONENT", M("MULTIPLY", M("MAXIMUM", s.outputs[2], 0), -.06)), .8), .2); f = M("SUBTRACT", 1.0, M("EXPONENT", M("MULTIPLY", M("MULTIPLY", d, alt), -dens))); f = M("MULTIPLY", M("MINIMUM", f, .93), M("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]))
    rp = N("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].color = (.95, .34, .26, 1); e[1].color = (.50, .22, .85, 1); x = rp.color_ramp.elements.new(.35); x.color = (*cor, 1); L(M("DIVIDE", s.outputs[2], 70), rp.inputs[0])
    em = N("ShaderNodeEmission"); em.inputs[1].default_value = 1.0; L(rp.outputs[0], em.inputs[0]); mx = N("ShaderNodeMixShader"); L(f, mx.inputs[0]); L(i.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return g

def poe_nevoa():
    g = bpy.data.node_groups.get("NEVOA") or nevoa()
    for m in bpy.data.materials:
        if not m.node_tree or m.name.startswith("luz"): continue
        o = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if not o or not o.inputs[0].links or o.inputs[0].links[0].from_node.type == "GROUP": continue
        n = m.node_tree.nodes.new("ShaderNodeGroup"); n.node_tree = g; s = o.inputs[0].links[0].from_socket; m.node_tree.links.new(s, n.inputs[0]); m.node_tree.links.new(n.outputs[0], o.inputs[0])

def sol(forca=5.0):
    l = bpy.data.lights.new("sol", "SUN"); l.energy = forca; l.color = (1, .52, .34); l.angle = .035; o = bpy.data.objects.new("sol", l); C.collection.objects.link(o); d = Vector((.42, -1, -.52)); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def ceu(forca=1.5, giro=.80 + math.pi, lampadas=True):
    w = bpy.data.worlds.new("ceu"); C.scene.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes.new; L = nt.links.new; bg = nt.nodes["Background"]
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Rotation"].default_value[2] = giro; L(tc.outputs["Generated"], mp.inputs[0]); e = N("ShaderNodeTexEnvironment"); e.image = img(f"{PH}/hdr/pink_sunrise.hdr"); L(mp.outputs[0], e.inputs[0])
    # tinta por altura: horizonte laranja-rosa, alto roxo, saturado
    s = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], s.inputs[0]); r = N("ShaderNodeValToRGB"); cr = r.color_ramp; cr.elements[0].position = 0; cr.elements[0].color = (2.0, .62, .42, 1); cr.elements[1].position = 1; cr.elements[1].color = (.62, .20, 1.25, 1)
    for q, c_ in ((.12, (1.9, .55, .75, 1)), (.33, (1.75, .42, 1.15, 1)), (.62, (1.05, .28, 1.35, 1))): x = cr.elements.new(q); x.color = c_
    L(s.outputs[2], r.inputs[0]); h = N("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = 2.1; L(e.outputs[0], h.inputs["Color"]); m = N("ShaderNodeMix"); m.data_type = "RGBA"; m.blend_type = "MULTIPLY"; m.inputs[0].default_value = 1; L(h.outputs[0], m.inputs[6]); L(r.outputs[0], m.inputs[7])
    bw = N("ShaderNodeRGBToBW"); L(e.outputs[0], bw.inputs[0]); m2 = N("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs[0].default_value = 1; L(bw.outputs[0], m2.inputs[6]); L(r.outputs[0], m2.inputs[7]); m3 = N("ShaderNodeMix"); m3.data_type = "RGBA"; m3.inputs[0].default_value = .6; L(m.outputs[2], m3.inputs[6]); L(m2.outputs[2], m3.inputs[7]); m = m3
    # segura o branco do horizonte: o céu fica rosa em vez de estourar
    k1 = N("ShaderNodeMath"); k1.operation = "MULTIPLY_ADD"; k1.inputs[1].default_value = .95; k1.inputs[2].default_value = 1; L(bw.outputs[0], k1.inputs[0]); k2 = N("ShaderNodeMath"); k2.operation = "DIVIDE"; k2.inputs[0].default_value = 1.32; L(k1.outputs[0], k2.inputs[1]); m4 = N("ShaderNodeMix"); m4.data_type = "RGBA"; m4.blend_type = "MULTIPLY"; m4.inputs[0].default_value = 1; L(m3.outputs[2], m4.inputs[6]); L(k2.outputs[0], m4.inputs[7]); m = m4
    lp = N("ShaderNodeLightPath"); h2 = N("ShaderNodeHueSaturation"); h2.inputs["Saturation"].default_value = .75; h2.inputs["Value"].default_value = 1.75; L(e.outputs[0], h2.inputs["Color"]); v = N("ShaderNodeMath"); v.operation = "MAXIMUM"; L(lp.outputs["Is Camera Ray"], v.inputs[0]); L(lp.outputs["Is Glossy Ray"], v.inputs[1]); q = N("ShaderNodeMix"); q.data_type = "RGBA"; L(v.outputs[0], q.inputs[0]); L(h2.outputs[0], q.inputs[6]); L(m.outputs[2], q.inputs[7]); L(q.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = forca
    if lampadas:  # as luzes do céu: bonitas e erradas
        G = random.Random(4); bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10); b = C.object; b.name = "luz_base"; liso(b); ms = []
        for i, (c_, f) in enumerate((((1, .62, .22), 26), ((1, .25, .6), 22), ((.25, .6, 1), 24), ((.35, 1, .75), 18))):
            mt = bpy.data.materials.new(f"luz{i}"); mt.use_nodes = True; p = mt.node_tree.nodes["Principled BSDF"]; p.inputs["Emission Color"].default_value = (*c_, 1); p.inputs["Emission Strength"].default_value = f; p.inputs["Base Color"].default_value = (0, 0, 0, 1); nt2 = mt.node_tree; lw = nt2.nodes.new("ShaderNodeLayerWeight"); pw = nt2.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; iv = nt2.nodes.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; nt2.links.new(lw.outputs["Facing"], iv.inputs[1]); nt2.links.new(iv.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 3.2; em = nt2.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*c_, 1); em.inputs[1].default_value = f * .5; tr = nt2.nodes.new("ShaderNodeBsdfTransparent"); sh = nt2.nodes.new("ShaderNodeMixShader"); nt2.links.new(pw.outputs[0], sh.inputs[0]); nt2.links.new(tr.outputs[0], sh.inputs[1]); nt2.links.new(em.outputs[0], sh.inputs[2]); nt2.links.new(sh.outputs[0], next(n for n in nt2.nodes if n.type == "OUTPUT_MATERIAL").inputs[0])
            d = b.data.copy(); d.materials.append(mt); ms.append(d)
        bpy.data.objects.remove(b)
        for i in range(150):
            an = G.uniform(-1.25, 1.25) if i % 3 else G.uniform(0, 6.28); el = G.uniform(.10, 1.35); R_ = G.uniform(70, 170); o = bpy.data.objects.new("luzceu", G.choice(ms)); o.location = (R_ * math.sin(an) * math.cos(el), R_ * math.cos(an) * math.cos(el), R_ * math.sin(el)); q = G.choice((.5, .6, .8, 1.0, 1.4)) * R_ / 100; o.scale = (q, q, q * G.choice((1, 1, 1.6))); C.collection.objects.link(o); o.visible_diffuse = False; o.visible_shadow = False

def monta(perto=True):
    K = Kit(); chao(); col = C.scene.collection
    # calçadas
    mc = mat_foto("calcada", "concrete_pavement", .42, rmin=.08, rmax=.45, sujo=.85, coord="Object", cor=(.13, .125, .13))
    for q in (1, -1):
        bpy.ops.mesh.primitive_cube_add(size=1); o = C.object; o.dimensions = (CALC, 100, .17); o.location = (q * (LARG + CALC / 2), 36, .085); bpy.ops.object.transform_apply(location=True); b = o.modifiers.new("b", "BEVEL"); b.width = .02; b.segments = 3; o.data.materials.append(mc)
    y = {1: -14, -1: -14}; nt_ = 0; TINTAS = [(.80, .17, .10), (.16, .50, .50), (.95, .52, .10), (.75, .26, .30), (.90, .62, .20), (.20, .34, .62), (.42, .56, .22)]
    for q in (1, -1):
        for v, a in (((3, 4), (4, 5), (3, 3), (5, 6), (4, 4), (4, 5)) if q > 0 else ((4, 5), (3, 4), (5, 3), (3, 6), (5, 5), (4, 4))):
            predio(K, q * (LARG + CALC), y[q], q, v, a, TINTAS[nt_ % len(TINTAS)], col); nt_ += 1; y[q] += v * 3 + (.25 if RD.random() < .6 else 2.2)
    F = "0123"
    for (x, yy, w, d, h, f) in ((-30, 95, 22, 20, 70, 0), (26, 105, 20, 20, 92, 1), (-15, 150, 18, 18, 80, 2), (17, 165, 16, 20, 62, 3), (-46, 130, 24, 20, 95, 1), (50, 140, 26, 22, 75, 0), (3, 260, 26, 20, 70, 1), (-24, 70, 14, 14, 44, 3), (24, 66, 14, 14, 38, 2)): torre(x, yy, w, d, h, F[f], RD.uniform(-.12, .12)).visible_shadow = False
    # objetos grandes
    K.poe("covered_car", None, (-3.75, 2.9, 0), .10); K.poe("covered_car", None, (3.9, 9.4, 0), math.pi - .16); K.poe("covered_car", None, (-3.2, 16.5, 0), .75); K.poe("covered_car", None, (3.7, 23, 0), 3.0)
    for q, yy, r in ((1, 1.6, .02), (-1, 8.2, -.05), (1, 15, .16), (-1, 23, .02), (1, 31, 0), (-1, 38, .05)): K.poe("street_lamp_01", None, (q * (LARG + .45), yy, .17), math.pi / 2, 1.35, ry=r)
    K.poe("fire_hydrant", None, (LARG + .5, -1.2, .17), 1.2); K.poe("fire_hydrant", None, (-LARG - .5, 13, .17), .4)
    for x, yy, r in ((1.2, 27, .2), (-1.1, 27.6, -.3), (3.2, 26.4, .1), (-3.3, 27.2, .05)): K.poe("concrete_road_barrier", None, (x, yy, 0), r)
    for x, yy in ((LARG + 1.9, 3.1), (LARG + 2.1, 3.7), (LARG + 1.6, 3.6), (-LARG - 2, 6), (-LARG - 1.7, 6.5)): K.poe("trashbag", None, (x, yy, .17), RD.random() * 6, RD.uniform(.9, 1.2))
    for x, yy, z, rx in ((4.5, 4.6, 0, 0), (-4.4, 6.9, 0, 0)): K.poe("old_tyre", None, (x, yy, z), 1, 1, rx)
    K.poe("vintage_suitcase", None, (1.9, 2.6, 0), .7); K.poe("cardboard_box_01", None, (-LARG - 1.5, 1, .17), .4); K.poe("cardboard_box_01", None, (LARG + 1.5, 6.3, .17), 1.1)
    # mato na beira da calçada, nas rachaduras e nas paredes
    bei = lambda y0, y1: (lambda: (RD.choice((1, -1)) * (LARG - abs(RD.gauss(0, .16))), RD.uniform(y0, y1), 0)); par = lambda y0, y1: (lambda: (RD.choice((1, -1)) * (LARG + CALC - abs(RD.gauss(0, .22))), RD.uniform(y0, y1), .17)); rac = lambda: (RD.uniform(-4.5, 4.5), RD.uniform(1.5, 22), 0)
    espalha(K, "grass_medium_02", "grass", 420, bei(-4, 30), (1.0, 2.2)); espalha(K, "grass_medium_02", "grass", 260, par(-4, 30), (1, 2.4)); espalha(K, "grass_medium_01", "large", 90, rac, (.6, 1.2)); espalha(K, "weed_plant_02", "weed", 160, rac, (1, 2.2))
    espalha(K, "fern_02", "fern", 60, par(-4, 28), (.8, 1.5)); espalha(K, "periwinkle_plant", "peri", 120, par(-4, 26), (1, 1.8)); espalha(K, "periwinkle_plant", "peri", 60, bei(-3, 18), (.8, 1.4)); espalha(K, "flower_gazania", "gaz", 60, bei(-3, 18), (.8, 1.3)); espalha(K, "shrub_03", "shrub", 70, par(-4, 28), (1.2, 2.6)); espalha(K, "bark_debris_01", "bark", 14, rac, (.5, 1)); espalha(K, "dry_branches_medium_01", "", 6, bei(0, 20), (.6, 1))
    # trepadeiras descendo dos beirais e subindo do chão
    for _ in range(64):
        q = RD.choice((1, -1)); yy = RD.uniform(-3, 24); z = RD.choice((4.4, 7.6, 10.8, 14.0, RD.uniform(1, 3))); wx = q * (LARG + CALC - .06)
        for k in range(RD.randint(24, 70)):
            z -= RD.uniform(.05, .17); yy += RD.gauss(0, .10)
            if z < .2: break
            f = K.fonte("periwinkle_plant" if RD.random() < .55 else "shrub_04"); n = RD.choice(list(f)); d = bpy.data.objects.new("hera", f[n].data); d.location = (wx, yy + RD.gauss(0, .24), z); d.rotation_euler = Vector((-q, RD.gauss(0, .5), -.9 + RD.gauss(0, .5))).to_track_quat("Z", "Y").to_euler(); d.scale = (RD.uniform(1.6, 3.0),) * 3; col.objects.link(d)
    # fios atravessando a rua
    mf = bpy.data.materials.new("fio"); mf.use_nodes = True; mf.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.012, .012, .014, 1)
    for _ in range(11):
        y1 = RD.uniform(-6, 30); y2 = y1 + RD.uniform(-5, 5); z1, z2 = RD.uniform(6, 11), RD.uniform(6, 11); cu = bpy.data.curves.new("fio", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .014; sp = cu.splines.new("POLY"); sp.points.add(24); w = LARG + CALC; b = RD.uniform(.5, 1.4); cu.materials.append(mf)
        for k in range(25): t = k / 24; sp.points[k].co = (-w + 2 * w * t, y1 + (y2 - y1) * t, z1 + (z2 - z1) * t - b * 4 * t * (1 - t), 1)
        col.objects.link(bpy.data.objects.new("fio", cu))
    for m in bpy.data.materials:
        if m.use_nodes and any(k in m.name for k in ("facade", "covered_car", "lamp", "barrier", "hydrant", "suitcase", "trash", "tyre")): molhado(m)
    return K
