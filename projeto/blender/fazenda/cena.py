# "O Balão do Bolota" — teste de estilo 3D (cozinha da fazenda da vó Tereza), tudo montado por código no Blender.
# Uso: python3 cena.py <saida.png> [largura] [altura] [amostras]
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Euler

OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/fazenda.png"
RW = int(sys.argv[2]) if len(sys.argv) > 2 else 1280
RH = int(sys.argv[3]) if len(sys.argv) > 3 else 720
SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 96
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
col = scn.collection

# ---------------- materiais ----------------
MATS = {}
def mat(name, color, rough=0.5, sss=0.0, metal=0.0, spec=0.5, coat=0.0, emit=None, transmission=0.0, bump=None, sheen=0.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.03
    if coat: b.inputs["Coat Weight"].default_value = coat
    if sheen: b.inputs["Sheen Weight"].default_value = sheen
    if transmission: b.inputs["Transmission Weight"].default_value = transmission
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    if bump:
        tex = nt.nodes.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = bump[0]; tex.inputs["Detail"].default_value = 6
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump[1]
        nt.links.new(tex.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    MATS[name] = m; return m

def hexc(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x ** 2.2 for x in c)  # sRGB -> linear

def node_mat(name, build):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; build(nt, b); return m

# ---------------- primitivas ----------------
def link(o):
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o); return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
def sphere(name, loc, r, m, scale=(1, 1, 1), seg=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale; smooth(o); o.data.materials.append(m); return o
def box(name, loc, size, m, bevel=0.0, rot=(0, 0, 0), seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    if bevel:
        bpy.ops.object.transform_apply(scale=True)
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = seg; md.limit_method = "NONE"; smooth(o)
        o.data.shade_smooth() if hasattr(o.data, "shade_smooth") else None
    return o
def cyl(name, loc, r, h, m, rot=(0, 0, 0), verts=48, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    if bevel:
        md = o.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 3; md.limit_method = "ANGLE"
        smooth(o); o.data.set_sharp_from_angle(angle=math.radians(40)) if hasattr(o.data, "set_sharp_from_angle") else None
    return o
def torus(name, loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=48, minor_segments=16)
    o = bpy.context.object; o.name = name; smooth(o); o.data.materials.append(m); return o
def tube(name, pts, r, m, r_end=None):
    """tubo liso por pontos (braços, pernas, alças): curva com bevel"""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1); sp.points[i].radius = 1 if r_end is None else 1 + (r_end / r - 1) * i / (len(pts) - 1)
    sp.use_endpoint_u = True; sp.order_u = min(4, len(pts))
    o = bpy.data.objects.new(name, cu); col.objects.link(o); cu.materials.append(m); return o
def metaball(name, elems, m, res=0.012):
    """elems: (tipo, posição, raio, escala) — bolhas que se fundem (cabelo cacheado, corpo macio)"""
    mb = bpy.data.metaballs.new(name); mb.resolution = mb.render_resolution = res; mb.threshold = 0.45
    for (t, p, r, s) in elems:
        e = mb.elements.new(); e.type = t; e.co = p; e.radius = r
        if t in ("ELLIPSOID", "CAPSULE", "CUBE"): e.size_x, e.size_y, e.size_z = s
    o = bpy.data.objects.new(name, mb); col.objects.link(o); mb.materials.append(m); return o
def parent(objs, root):
    for o in objs: o.parent = root
def empty(name, loc, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); o.location = loc; o.rotation_euler = rot; col.objects.link(o); return o

# ---------------- cores ----------------
SKIN = mat("pele", hexc("#f6c6a0"), 0.45, sss=0.25)
SKIN_G = mat("pele_vo", hexc("#f2c3a6"), 0.5, sss=0.25)
WHITE_E = mat("olho_branco", hexc("#fbfbfb"), 0.08, coat=0.6)
BLACK = mat("pupila", (0.003, 0.003, 0.004), 0.05, coat=1.0)
SHINE = mat("brilho", (1, 1, 1), 0.1, emit=((1, 1, 1), 6))
MOUTH = mat("boca", hexc("#7a1f2a"), 0.5)
TONGUE = mat("lingua", hexc("#e8707a"), 0.4, sss=0.2)
TEETH = mat("dentes", hexc("#fbf8f2"), 0.25)
BLUSH = mat("bochecha", hexc("#f59a8f"), 0.5, sss=0.2)

def eye(prefix, c, r, look, iris_col, root_objs, lid=0.0):
    """olho grande de animação: esclera, íris colorida, pupila, dois brilhos"""
    c = Vector(c); f = Vector((look[0], -1, look[1])).normalized()
    root_objs.append(sphere(prefix + "esc", c, r, WHITE_E, scale=(1, 0.8, 1.06)))
    ic = mat("iris_" + prefix, iris_col, 0.15, coat=1.0)
    root_objs.append(sphere(prefix + "iris", c + f * r * 0.62, r * 0.62, ic, scale=(1, 0.42, 1.08)))
    root_objs.append(sphere(prefix + "pup", c + f * r * 0.79, r * 0.33, BLACK, scale=(1, 0.35, 1.08)))
    root_objs.append(sphere(prefix + "b1", c + f * r * 0.85 + Vector((-r * 0.2, 0, r * 0.25)), r * 0.13, SHINE))
    root_objs.append(sphere(prefix + "b2", c + f * r * 0.85 + Vector((r * 0.2, 0, -r * 0.2)), r * 0.06, SHINE))

def mouth_cut(head, prefix, c, w, h, objs, skin, tongue=True):
    """boca aberta sorrindo: recorte booleano + lábio de cima cobrindo o topo (forma de D)"""
    c = Vector(c)
    cutter = sphere(prefix + "corte", c, 1, MOUTH, scale=(w, h * 0.9, h)); cutter.hide_render = True; cutter.display_type = "WIRE"
    md = head.modifiers.new("boca", "BOOLEAN"); md.object = cutter; md.operation = "DIFFERENCE"; md.solver = "EXACT"
    inner = sphere(prefix + "dentro", c + Vector((0, h * 1.1, 0)), 1, MOUTH, scale=(w * 0.95, h * 0.9, h * 0.95)); objs.append(inner)
    if tongue: objs.append(sphere(prefix + "lingua", c + Vector((0, h * 0.7, -h * 0.5)), 1, TONGUE, scale=(w * 0.6, h * 0.55, h * 0.4)))
    objs.append(box(prefix + "dentes", c + Vector((0, h * 0.45, h * 0.55)), (w * 1.3, h * 0.9, h * 0.3), TEETH, bevel=0.004))
    objs.append(sphere(prefix + "labio", c + Vector((0, -h * 0.25, h * 0.95)), 1, skin, scale=(w * 1.15, h * 0.75, h * 0.42)))
    return cutter

def curls(prefix, center, rx, ry, rz, n, r0, r1, keep, m, seed, extra=()):
    """cabelo cacheado: dezenas de bolhas espalhadas numa casca em volta da cabeça"""
    rnd = random.Random(seed); el = []
    for i in range(n * 6):
        if len(el) >= n: break
        th = rnd.uniform(0, 2 * math.pi); ph = math.acos(rnd.uniform(-1, 1))
        d = Vector((math.sin(ph) * math.cos(th), math.sin(ph) * math.sin(th), math.cos(ph)))
        if not keep(d): continue
        p = Vector(center) + Vector((d.x * rx, d.y * ry, d.z * rz)) * rnd.uniform(0.98, 1.12)
        el.append(("BALL", p, rnd.uniform(r0, r1), None))
    el += list(extra)
    return metaball(prefix + "cabelo", el, m, res=0.008)

# ---------------- personagens ----------------
def kid(prefix, loc, rot_z, o):
    """criança de animação (~1 m): cabeça grande, olhos enormes, corpo macio"""
    objs = []; H = o.get("hz", 0.80); R = 0.165
    skin = SKIN
    head = sphere(prefix + "cabeca", (0, 0, H), R, skin, scale=(1.0, 0.94, 1.0), seg=96); objs.append(head)
    # bochechas fofas, queixo, orelhas, nariz
    for s in (-1, 1):
        objs.append(sphere(prefix + "boch%d" % s, (s * 0.08, -0.085, H - 0.06), 0.06, skin, scale=(1, 0.8, 0.8)))
        objs.append(sphere(prefix + "rosa%d" % s, (s * 0.092, -0.128, H - 0.05), 0.024, BLUSH, scale=(1, 0.3, 0.6)))
        objs.append(sphere(prefix + "orelha%d" % s, (s * 0.163, 0.0, H - 0.01), 0.04, skin, scale=(0.5, 0.8, 1.0)))
    objs.append(sphere(prefix + "nariz", (0, -0.152, H - 0.035), 0.019, skin, scale=(1.2, 0.8, 0.85)))
    er = o.get("eye_r", 0.05)
    for s in (-1, 1): eye(prefix + "o%d" % s, (s * 0.068, -0.122, H + 0.025), er, o["look"], o["iris"], objs)
    # sobrancelhas
    bc = mat("sobr_" + prefix, o["hair_col"], 0.6)
    for s in (-1, 1):
        x = s * 0.07; objs.append(tube(prefix + "sob%d" % s, [(x - s * 0.03, -0.14, H + 0.095), (x, -0.148, H + 0.108 + o.get("brow", 0.0)), (x + s * 0.032, -0.138, H + 0.098)], 0.008, bc))
    cut = mouth_cut(head, prefix, (0, -0.152, H - 0.085), o.get("mw", 0.05), o.get("mh", 0.03), objs, skin)
    objs.append(cut)
    hair = mat("cabelo_" + prefix, o["hair_col"], 0.45, sheen=0.4, bump=(80, 0.25))
    if o["hair"] == "menino":
        objs.append(curls(prefix, (0, 0.01, H + 0.02), R * 1.02, R * 1.0, R * 1.05, 95, 0.045, 0.07,
                          lambda d: d.z > 0.15 or (d.y > 0.25 and d.z > -0.55) or (abs(d.x) > 0.75 and d.z > -0.05 and d.y > -0.35), hair, 11,
                          extra=[("BALL", Vector((x, -0.13, H + 0.14 + 0.02 * math.sin(x * 40))), 0.05, None) for x in (-0.09, -0.04, 0.02, 0.07, 0.11)]))
    else:  # menina: cachos loiros até os ombros + laço azul
        ex = []
        rnd = random.Random(5)
        for k in range(16):  # cachos em espiral caindo
            a = (k / 16) * 2 * math.pi; sx, sy = math.cos(a), math.sin(a)
            if sy < -0.45: continue
            for j in range(7):
                z = H + 0.02 - j * 0.04; rr = R * (1.05 + 0.03 * j)
                ex.append(("BALL", Vector((sx * rr + 0.018 * math.cos(j * 2.4 + k), sy * rr + 0.018 * math.sin(j * 2.4 + k), z)), 0.042 - j * 0.002, None))
        objs.append(curls(prefix, (0, 0.01, H + 0.02), R * 1.02, R * 1.0, R * 1.04, 160, 0.045, 0.065,
                          lambda d: d.z > 0.2 or (d.y > 0.1 and d.z > -0.6) or (abs(d.x) > 0.7 and d.z > -0.2 and d.y > -0.4), hair, 21, extra=ex))
        bow = mat("laco", hexc("#1f5fd0"), 0.35, sheen=0.5)
        for s in (-1, 1): objs.append(sphere(prefix + "laco%d" % s, (0.1 + s * 0.055, -0.03, H + 0.16 - s * 0.01), 0.05, bow, scale=(1.0, 0.45, 0.75), rot=(0, s * 0.5, 0)))
        objs.append(sphere(prefix + "laco_n", (0.1, -0.045, H + 0.155), 0.025, bow))
    for s_ in (-1, 1):  # pálpebras (aparecem só na piscada)
        lid_ = sphere(prefix + "palp%d" % s_, (s_ * 0.068, -0.122, H + 0.025), er * 1.1, skin, scale=(1, 0.8, 1.06)); lid_.hide_render = True; objs.append(lid_)
    n_head = len(objs)
    # pescoço + corpo
    objs.append(cyl(prefix + "pescoco", (0, 0.005, H - 0.17), 0.045, 0.06, skin))
    shirt = o["shirt"]
    objs.append(metaball(prefix + "camisa", [("ELLIPSOID", Vector((0, 0.01, H - 0.31)), 0.24, (0.66, 0.52, 0.72)),
                                             ("ELLIPSOID", Vector((0, 0.02, H - 0.44)), 0.22, (0.66, 0.5, 0.55))]
                         + [("ELLIPSOID", Vector((s * 0.1, 0.01, H - 0.21)), 0.11, (0.85, 0.8, 0.6)) for s in (-1, 1)], shirt))
    if o.get("star"):
        st = mat("estampa_" + prefix, hexc("#ffd23a"), 0.4)
        for (x, z) in [(-0.06, H - 0.28), (0.07, H - 0.36), (-0.02, H - 0.44)]: objs.append(sphere(prefix + "est%.2f" % x, (x, -0.118, z), 0.014, st, scale=(1, 0.3, 1)))
        rk = mat("foguete", hexc("#e2453c"), 0.4); objs.append(sphere(prefix + "fog", (0.02, -0.118, H - 0.36), 0.03, rk, scale=(0.55, 0.3, 1.2), rot=(0, 0.6, 0)))
    pants = o["pants"]
    objs.append(metaball(prefix + "calca", [("ELLIPSOID", Vector((s * 0.055, 0.02, H - 0.55)), 0.1, (0.75, 0.75, 1.1)) for s in (-1, 1)]
                         + [("ELLIPSOID", Vector((0, 0.02, H - 0.5)), 0.12, (1, 0.75, 0.6))], pants))
    # pernas e tênis (ou sentada)
    shoe = o["shoe"]; sole = mat("sola", hexc("#f4f1ea"), 0.6); sock = mat("meia", hexc("#f7f6f2"), 0.8)
    if o.get("sit"):
        for s in (-1, 1):
            objs.append(tube(prefix + "perna%d" % s, [(s * 0.055, 0.0, H - 0.6), (s * 0.06, -0.17, H - 0.61), (s * 0.06, -0.2, H - 0.8)], 0.036, skin))
    else:
        for s, (fx, fy) in zip((-1, 1), o["feet"]):
            objs.append(tube(prefix + "perna%d" % s, [(s * 0.055, 0.02, H - 0.6), (fx * 0.6 + s * 0.02, fy * 0.5, 0.2), (fx, fy, 0.085)], 0.037, skin))
            objs.append(cyl(prefix + "meia%d" % s, (fx, fy, 0.085), 0.039, 0.05, sock))
            objs.append(box(prefix + "tenis%d" % s, (fx, fy - 0.045, 0.045), (0.1, 0.2, 0.07), shoe, bevel=0.03))
            objs.append(box(prefix + "sola%d" % s, (fx, fy - 0.045, 0.012), (0.106, 0.21, 0.025), sole, bevel=0.01))
            objs.append(sphere(prefix + "bico%d" % s, (fx, fy - 0.135, 0.03), 0.045, sole, scale=(1.1, 0.8, 0.6)))
            for k in range(3): objs.append(box(prefix + "cad%d%d" % (s, k), (fx, fy - 0.02 - k * 0.03, 0.085), (0.06, 0.008, 0.008), sole, bevel=0.003))
    # braços: mangas curtas + braço de pele + mão
    for s, arm in zip((-1, 1), o["arms"]):
        sh = Vector((s * 0.14, 0.01, H - 0.23)); el, wr = Vector(arm[0]), Vector(arm[1])
        objs.append(sphere(prefix + "manga%d" % s, sh + (el - sh) * 0.2, 0.06, shirt, scale=(1, 1, 1)))
        objs.append(tube(prefix + "braco%d" % s, [tuple(sh), tuple(el), tuple(wr)], 0.032, skin))
        objs.append(sphere(prefix + "mao%d" % s, wr + Vector(arm[2]) * 0.03, 0.042, skin, scale=(0.9, 0.75, 1.0)))
        objs.append(sphere(prefix + "pol%d" % s, wr + Vector(arm[2]) * 0.03 + Vector((-s * 0.03, -0.02, 0.025)), 0.017, skin, scale=(1, 1, 1.5)))
    root = empty(prefix + "raiz", loc, (0, 0, rot_z)); parent(objs, root)
    piv = empty(prefix + "pivo", (0, 0, H - 0.17)); piv.parent = root
    for ob in objs[:n_head]: ob.parent = piv; ob.location = ob.location - piv.location
    return root

def vovo(loc, rot_z):
    """vó Tereza: de costas no fogão, coque grisalho, óculos, casaco de tricô rosa, saia florida"""
    objs = []; H = 1.42
    head = sphere("vo_cabeca", (0, 0, H), 0.12, SKIN_G, scale=(0.95, 0.95, 1.0)); objs.append(head)
    hair = mat("cabelo_vo", hexc("#bdbdc4"), 0.45, sheen=0.5, bump=(120, 0.3))
    el = [("BALL", Vector((0.128 * math.sin(a) * math.cos(b), 0.128 * math.cos(a) * math.cos(b) + 0.01, H + 0.02 + 0.128 * math.sin(b))), 0.06, None)
          for a in [i * 0.5 for i in range(13)] for b in (-0.25, 0.1, 0.5, 0.95) if math.cos(a) > -0.35 or b > 0.8]
    el += [("BALL", Vector((0, 0.06, H + 0.15)), 0.08, None), ("BALL", Vector((0.03, 0.08, H + 0.19)), 0.05, None)]
    objs.append(metaball("vo_cabelo", el, hair, res=0.01))
    n_head = None
    for s_ in (-1, 1): objs.append(sphere("vo_orelha%d" % s_, (s_ * 0.12, 0, H - 0.01), 0.03, SKIN_G, scale=(0.5, 0.8, 1)))
    objs.append(sphere("vo_nariz", (0, -0.12, H - 0.02), 0.024, SKIN_G))
    gold = mat("ouro", hexc("#e8c45a"), 0.2, metal=1.0); eyeL = mat("olho_vo", hexc("#3a2a26"), 0.4)
    for s_ in (-1, 1):
        torus("vo_oculos%d" % s_, (s_ * 0.045, -0.118, H + 0.015), 0.03, 0.004, gold, rot=(math.pi / 2, 0, 0)); objs.append(bpy.context.object)
        objs.append(tube("vo_olho%d" % s_, [(s_ * 0.045 - 0.018, -0.112, H + 0.012), (s_ * 0.045, -0.118, H + 0.024), (s_ * 0.045 + 0.018, -0.112, H + 0.012)], 0.0045, eyeL))
        objs.append(sphere("vo_boch%d" % s_, (s_ * 0.06, -0.1, H - 0.04), 0.025, BLUSH, scale=(1, 0.4, 0.7)))
    objs.append(tube("vo_sorriso", [(-0.035, -0.112, H - 0.055), (0, -0.122, H - 0.072), (0.035, -0.112, H - 0.055)], 0.006, MOUTH))
    objs.append(tube("vo_ponte", [(-0.015, -0.12, H + 0.02), (0.015, -0.12, H + 0.02)], 0.003, gold))
    objs.append(sphere("vo_brinco", (-0.12, -0.01, H - 0.06), 0.012, mat("perola", hexc("#f4efe6"), 0.15, coat=1)))
    n_head = len(objs)
    knit = node_mat("trico", lambda nt, b: knit_nodes(nt, b, hexc("#c8606a")))
    objs.append(metaball("vo_casaco", [("ELLIPSOID", Vector((0, 0.02, H - 0.36)), 0.3, (0.85, 0.65, 1.0)), ("ELLIPSOID", Vector((0, 0.03, H - 0.6)), 0.3, (0.95, 0.7, 0.6))]
                         + [("ELLIPSOID", Vector((s * 0.15, 0.02, H - 0.2)), 0.13, (0.9, 0.8, 0.75)) for s in (-1, 1)]
                         + [("ELLIPSOID", Vector((0, 0.02, H - 0.2)), 0.16, (0.9, 0.7, 0.6))], knit))
    objs.append(cyl("vo_pescoco", (0, 0.0, H - 0.13), 0.055, 0.16, SKIN_G))
    skirt = node_mat("saia", lambda nt, b: floral_nodes(nt, b))
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.27, radius2=0.2, depth=0.72, location=(0, 0.03, H - 1.04)); sk = bpy.context.object; sk.name = "vo_saia"; smooth(sk); sk.data.materials.append(skirt)
    objs.append(sk)
    for s in (-1, 1):
        objs.append(tube("vo_perna%d" % s, [(s * 0.09, 0.03, 0.4), (s * 0.09, 0.03, 0.06)], 0.04, mat("meia_vo", hexc("#d9b8a0"), 0.6)))
        objs.append(box("vo_sapato%d" % s, (s * 0.09, -0.02, 0.035), (0.09, 0.2, 0.07), mat("sapato_vo", hexc("#5a3a2a"), 0.4), bevel=0.03))
    # braços indo para a frigideira (frente = -y local)
    for s, (e, w) in zip((-1, 1), [((-0.24, -0.1, H - 0.5), (-0.1, -0.32, H - 0.55)), ((0.25, -0.1, H - 0.5), (0.12, -0.34, H - 0.52))]):
        objs.append(tube("vo_braco%d" % s, [(s * 0.2, 0.01, H - 0.24), e, w], 0.055, knit))
        objs.append(sphere("vo_mao%d" % s, Vector(w) + Vector((0, -0.04, 0)), 0.045, SKIN_G))
    root = empty("vo_raiz", loc, (0, 0, rot_z)); parent(objs, root)
    piv = empty("vo_pivo", (0, 0, H - 0.12)); piv.parent = root
    for ob in objs[:n_head]: ob.parent = piv; ob.location = ob.location - piv.location
    return root

def knit_nodes(nt, b, c):
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.9; b.inputs["Sheen Weight"].default_value = 0.6
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "RINGS" if False else "BANDS"; w.inputs["Scale"].default_value = 60; w.inputs["Distortion"].default_value = 2
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5
    nt.links.new(w.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])

def floral_nodes(nt, b):
    v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 18
    ramp = nt.nodes.new("ShaderNodeValToRGB"); r = ramp.color_ramp
    r.elements[0].position = 0.0; r.elements[0].color = (*hexc("#e2738a"), 1)
    r.elements[1].position = 0.45; r.elements[1].color = (*hexc("#f2e8d6"), 1)
    e = r.elements.new(0.25); e.color = (*hexc("#f4a8b8"), 1); e2 = r.elements.new(0.32); e2.color = (*hexc("#8ab070"), 1)
    nt.links.new(v.outputs["Distance"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8

def bezerro(loc, rot_z):
    """Bolota: bezerrinho preto de topete azul, chupeta e lenço, apoiado na janela"""
    objs = []; fur = mat("pelo_preto", hexc("#24222a"), 0.55, sheen=0.6, bump=(200, 0.2))
    objs.append(sphere("bz_cabeca", (0, 0, 0.16), 0.17, fur, scale=(1.1, 0.95, 0.95)))
    objs.append(sphere("bz_focinho", (0, -0.14, 0.09), 0.1, mat("focinho", hexc("#3a3440"), 0.4), scale=(1.15, 0.8, 0.75)))
    for s in (-1, 1):
        objs.append(sphere("bz_orelha%d" % s, (s * 0.22, 0.0, 0.2), 0.08, fur, scale=(1.4, 0.4, 0.75), rot=(0, s * 0.35, 0)))
        objs.append(sphere("bz_orelhad%d" % s, (s * 0.225, -0.03, 0.2), 0.06, mat("orelha_rosa", hexc("#f0a0ac"), 0.5, sss=0.2), scale=(1.3, 0.3, 0.65), rot=(0, s * 0.35, 0)))
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.022, radius2=0.004, depth=0.07, location=(s * 0.1, 0.02, 0.32), rotation=(0, s * 0.5, 0))
        hn = bpy.context.object; hn.name = "bz_chifre%d" % s; hn.data.materials.append(mat("chifre", hexc("#efe3c8"), 0.4)); smooth(hn); objs.append(hn)
        eye("bz_o%d" % s, (s * 0.075, -0.12, 0.2), 0.045, (-0.35, 0.0), hexc("#5a3a22"), objs)
    tuft = mat("topete", hexc("#2f6fe8"), 0.4, sheen=0.5)
    objs.append(metaball("bz_topete", [("BALL", Vector((x, -0.02 + 0.02 * k, 0.3 + 0.03 * k + 0.02 * math.cos(x * 30))), 0.045, None) for x in (-0.05, -0.02, 0.01, 0.04, 0.06) for k in range(3)], tuft, res=0.008))
    pac = mat("chupeta", hexc("#4a8cf0"), 0.25, coat=1.0)
    objs.append(sphere("bz_chup", (0, -0.21, 0.07), 0.055, pac, scale=(1, 0.35, 0.8)))
    torus("bz_argola", (0, -0.235, 0.07), 0.032, 0.008, mat("argola", hexc("#e8f2ff"), 0.2, coat=1)); objs.append(bpy.context.object)
    objs[-1].rotation_euler = (math.pi / 2, 0, 0)
    sc = mat("lenco", hexc("#3a74d8"), 0.7)
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.15, depth=0.02, location=(0.0, -0.1, -0.05), rotation=(math.pi / 2, 0, math.pi)); lc = bpy.context.object; lc.data.materials.append(sc); objs.append(lc)
    for s in (-1, 1): objs.append(sphere("bz_pata%d" % s, (s * 0.13, -0.14, -0.06), 0.06, fur, scale=(1, 1.2, 0.6)))
    tg = sphere("bz_lingua", (0, -0.2, 0.02), 0.05, TONGUE, scale=(0.8, 1.4, 0.4)); tg.hide_render = True; objs.append(tg)
    for s in (-1, 1):
        ld = sphere("bz_palp%d" % s, (s * 0.075, -0.12, 0.2), 0.05, fur, scale=(1, 0.8, 1.06)); ld.hide_render = True; objs.append(ld)
    body = [sphere("bz_corpo", (0, 0.3, -0.12), 0.26, fur, scale=(0.85, 1.25, 0.8))]
    spot = mat("mancha", hexc("#f4f1ea"), 0.6)
    body.append(sphere("bz_mancha", (0.12, 0.35, -0.02), 0.09, spot, scale=(1, 1.3, 0.6)))
    for (x, y) in [(-0.13, 0.08), (0.13, 0.08), (-0.13, 0.5), (0.13, 0.5)]:
        body.append(cyl("bz_perna%.2f%.2f" % (x, y), (x, y, -0.33), 0.045, 0.3, fur)); body.append(cyl("bz_casco%.2f%.2f" % (x, y), (x, y, -0.47), 0.05, 0.04, mat("casco", hexc("#3a3030"), 0.4)))
    body.append(tube("bz_rabo", [(0, 0.6, -0.05), (0.03, 0.72, -0.15), (0.02, 0.74, -0.3)], 0.012, fur))
    for b in body: b.hide_render = True
    root = empty("bz_raiz", loc, (0, 0, rot_z)); parent(objs + body, root)
    piv = empty("bz_pivo", (0, 0, 0)); piv.parent = root
    for ob in objs: ob.parent = piv
    return root

# ---------------- cozinha ----------------
def plaster(name, c):
    return mat(name, c, 0.85, bump=(25, 0.08))
WALL = plaster("parede", hexc("#f1dfc4"))
def tiles_mat():
    def b(nt, bs):
        br = nt.nodes.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 3.0; br.inputs["Mortar Size"].default_value = 0.01; br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
        br.inputs["Color1"].default_value = (*hexc("#c8693e"), 1); br.inputs["Color2"].default_value = (*hexc("#b65a34"), 1); br.inputs["Mortar"].default_value = (*hexc("#e3c7a6"), 1)
        br.offset = 0.0; br.squash = 1.0
        tc = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping")
        nt.links.new(tc.outputs["Position"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.45
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.4; bp.invert = True
        nt.links.new(br.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    return node_mat("piso", b)
def azulejo_mat():
    def b(nt, bs):
        tc = nt.nodes.new("ShaderNodeNewGeometry")
        ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 7
        ck.inputs["Color1"].default_value = (*hexc("#f4f2ec"), 1); ck.inputs["Color2"].default_value = (*hexc("#e9eef6"), 1)
        v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 14; v.feature = "F1"
        nt.links.new(tc.outputs["Position"], ck.inputs["Vector"]); nt.links.new(tc.outputs["Position"], v.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMath"); mr.operation = "LESS_THAN"; mr.inputs[1].default_value = 0.3
        nt.links.new(v.outputs["Distance"], mr.inputs[0])
        mx = nt.nodes.new("ShaderNodeMixRGB"); mx.inputs["Color2"].default_value = (*hexc("#2f5fb0"), 1)
        nt.links.new(mr.outputs[0], mx.inputs["Fac"]); nt.links.new(ck.outputs["Color"], mx.inputs["Color1"]); nt.links.new(mx.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.15; bs.inputs["Coat Weight"].default_value = 0.5
    return node_mat("azulejo", b)
def gingham_mat():
    def b(nt, bs):
        tc = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Position"], sep.inputs["Vector"])
        def stripe(out):
            m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; m1.inputs[1].default_value = 48.0
            m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "SINE"; m3 = nt.nodes.new("ShaderNodeMath"); m3.operation = "GREATER_THAN"; m3.inputs[1].default_value = 0.0
            nt.links.new(out, m1.inputs[0]); nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(m2.outputs[0], m3.inputs[0]); return m3.outputs[0]
        sx = stripe(sep.outputs["X"]); sy = stripe(sep.outputs["Y"]); sz = stripe(sep.outputs["Z"])
        a = nt.nodes.new("ShaderNodeMath"); a.operation = "ADD"; nt.links.new(sx, a.inputs[0])
        mxy = nt.nodes.new("ShaderNodeMath"); mxy.operation = "MAXIMUM"; nt.links.new(sy, mxy.inputs[0]); nt.links.new(sz, mxy.inputs[1]); nt.links.new(mxy.outputs[0], a.inputs[1])
        ramp = nt.nodes.new("ShaderNodeValToRGB"); r = ramp.color_ramp; r.interpolation = "CONSTANT"
        r.elements[0].position = 0.0; r.elements[0].color = (*hexc("#fbf3ec"), 1); r.elements[1].position = 0.9; r.elements[1].color = (*hexc("#c8202c"), 1)
        e = r.elements.new(0.4); e.color = (*hexc("#ea8a90"), 1)
        mt = nt.nodes.new("ShaderNodeMath"); mt.operation = "MULTIPLY"; mt.inputs[1].default_value = 0.5
        nt.links.new(a.outputs[0], mt.inputs[0]); nt.links.new(mt.outputs[0], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.8; bs.inputs["Sheen Weight"].default_value = 0.5
    return node_mat("xadrez", b)
WOOD = mat("madeira", hexc("#8a5530"), 0.6, bump=(8, 0.2))
WOOD_D = mat("madeira_esc", hexc("#5e3a22"), 0.6, bump=(8, 0.2))
BLUE_FR = mat("moldura_azul", hexc("#3a6fb0"), 0.5)
COPPER = mat("cobre", hexc("#c46a3a"), 0.28, metal=1.0)
CREAM = mat("creme", hexc("#efe6cf"), 0.35, coat=0.3)
CERAMIC = mat("louca", hexc("#fbf8f2"), 0.2, coat=0.6)
BLUE_C = mat("azul_louca", hexc("#2f5fb0"), 0.2, coat=0.6)
GLASS = mat("vidro", (0.95, 0.97, 1.0), 0.02, transmission=1.0)
MILK = mat("leite", hexc("#fbfbf6"), 0.3, sss=0.6)
PANC = mat("panqueca", hexc("#d9933e"), 0.55, bump=(30, 0.35))
PANC_E = mat("panqueca_borda", hexc("#f2c070"), 0.6)
STRAW = mat("morango", hexc("#d81e2c"), 0.25, sss=0.3, coat=0.5)
LEAF = mat("folha", hexc("#4f9a3a"), 0.5)
PINK_F = mat("flor_rosa", hexc("#f05aa0"), 0.6, sss=0.2)
PINK_F2 = mat("flor_rosa2", hexc("#ff8ac4"), 0.6, sss=0.2)
HYD = mat("hortensia", hexc("#7a8ef0"), 0.6, sss=0.2)
HYD2 = mat("hortensia2", hexc("#b47ae8"), 0.6, sss=0.2)
GRASS = mat("grama", hexc("#7ec24a"), 0.8, bump=(60, 0.3))
TREE = mat("copa", hexc("#5aa03a"), 0.8, bump=(15, 0.4))
TERRA = mat("vaso", hexc("#c86a3c"), 0.6)

# chão + paredes (sala: x -3.2..3.4, y -2..4.2)
box("piso", (0, 1.0, -0.05), (7, 7, 0.1), tiles_mat())
box("tapete", (-0.4, 0.9, 0.005), (1.3, 0.75, 0.01), mat("tapete", hexc("#c9a46a"), 0.9, bump=(90, 0.4)))
box("parede_fundo", (0.2, 4.25, 1.6), (6.8, 0.1, 3.2), WALL)
box("parede_esq", (-3.25, 1.2, 1.6), (0.1, 6.2, 3.2), WALL)
box("teto", (0, 1.0, 3.2), (7, 7, 0.1), WALL)
for x in (-2.6, -1.0, 0.6, 2.2): box("viga%.1f" % x, (x, 1.0, 3.08), (0.18, 7, 0.2), WOOD_D, bevel=0.02)
box("parede_dir", (3.55, 1.2, 1.6), (0.1, 6.2, 3.2), WALL)

# porta aberta para o jardim na parede esquerda (recorte: duas partes de parede + vão)
door = box("vao_porta", (-1.75, 4.25, 1.1), (1.2, 0.3, 2.2), WALL); door.hide_render = True
md = bpy.data.objects["parede_fundo"].modifiers.new("porta", "BOOLEAN"); md.object = door; md.operation = "DIFFERENCE"; md.solver = "EXACT"
for x in (-2.38, -1.12): box("batente%.2f" % x, (x, 4.2, 1.1), (0.1, 0.18, 2.24), WOOD, bevel=0.01)
box("batente_top", (-1.75, 4.2, 2.24), (1.4, 0.18, 0.1), WOOD, bevel=0.01)
box("porta_folha", (-2.75, 3.75, 1.08), (0.06, 0.9, 2.1), WOOD, bevel=0.01, rot=(0, 0, 0.35))
# janela no fundo à direita (vão + moldura azul + venezianas abertas)
win = box("vao_janela", (2.25, 4.25, 1.55), (1.2, 0.3, 1.1), WALL); win.hide_render = True
md = bpy.data.objects["parede_fundo"].modifiers.new("janela", "BOOLEAN"); md.object = win; md.operation = "DIFFERENCE"; md.solver = "EXACT"
for x in (1.62, 2.88): box("jan_lado%.2f" % x, (x, 4.2, 1.55), (0.08, 0.14, 1.2), BLUE_FR, bevel=0.01)
box("jan_top", (2.25, 4.2, 2.13), (1.34, 0.14, 0.08), BLUE_FR, bevel=0.01)
box("peitoril", (2.25, 4.1, 0.98), (1.45, 0.4, 0.06), WOOD, bevel=0.01)
for s, x in ((-1, 1.2), (1, 3.3)):
    box("venez%d" % s, (x, 4.08, 1.55), (0.5, 0.04, 1.1), BLUE_FR, bevel=0.005, rot=(0, 0, s * -0.5))
    for k in range(8): box("ripa%d%d" % (s, k), (x - s * 0.01, 4.05 - 0.01, 1.08 + k * 0.13), (0.46, 0.02, 0.05), mat("ripa", hexc("#2f5f9e"), 0.5), rot=(0.3, 0, s * -0.5))
# flores em volta da janela (buganvília)
rnd = random.Random(4)
for i in range(260):
    a = rnd.uniform(0, math.pi); x = 2.25 + math.cos(a) * rnd.uniform(0.7, 1.05); z = 1.75 + math.sin(a) * rnd.uniform(0.45, 0.75)
    sphere("flor%d" % i, (x, 4.12 + rnd.uniform(-0.05, 0.1), z), rnd.uniform(0.025, 0.05), PINK_F if i % 3 else PINK_F2, seg=12)
    if i % 4 == 0: sphere("folh%d" % i, (x + 0.04, 4.16, z - 0.03), 0.04, LEAF, scale=(1.4, 0.4, 0.8), seg=10)
# azulejos atrás do fogão + fogão creme + panelas de cobre penduradas + prateleira com potes
box("azulejos", (0.15, 4.19, 1.35), (1.7, 0.02, 0.9), azulejo_mat())
box("fogao", (0.15, 3.85, 0.45), (1.1, 0.65, 0.9), CREAM, bevel=0.03)
box("fogao_top", (0.15, 3.85, 0.92), (1.12, 0.67, 0.04), mat("ferro", hexc("#1e1c22"), 0.4, metal=0.5), bevel=0.01)
box("forno_porta", (0.15, 3.52, 0.42), (0.8, 0.03, 0.45), CREAM, bevel=0.02)
box("forno_vidro", (0.15, 3.5, 0.45), (0.5, 0.01, 0.22), mat("vidro_esc", hexc("#2a2228"), 0.1, coat=1))
cyl("puxador", (0.15, 3.47, 0.7), 0.012, 0.7, mat("metal", hexc("#d8d8d8"), 0.15, metal=1), rot=(0, math.pi / 2, 0))
for k in range(4): cyl("botao%d" % k, (-0.2 + k * 0.23, 3.5, 0.83), 0.025, 0.03, mat("preto", hexc("#222222"), 0.3), rot=(math.pi / 2, 0, 0))
box("pano", (-0.1, 3.49, 0.58), (0.22, 0.02, 0.3), mat("pano", hexc("#f6f0e4"), 0.9, bump=(80, 0.2)), bevel=0.005)
cyl("frigideira", (0.0, 3.62, 0.97), 0.16, 0.05, mat("ferro2", hexc("#2a2830"), 0.35, metal=0.6), bevel=0.01)
tube("frig_cabo", [(0.0, 3.46, 0.98), (0.0, 3.2, 1.02)], 0.014, mat("ferro2", hexc("#2a2830"), 0.35, metal=0.6))
box("barra_panelas", (0.7, 4.12, 2.25), (0.9, 0.03, 0.03), WOOD_D)
for k in range(3):
    x = 0.42 + k * 0.28; tube("gancho%d" % k, [(x, 4.12, 2.24), (x, 4.08, 2.16)], 0.006, COPPER)
    cyl("panela%d" % k, (x, 4.06, 1.78 - k * 0.03), 0.11 + k * 0.01, 0.06, COPPER, rot=(math.pi / 2, 0, 0), bevel=0.01)
    tube("cabo%d" % k, [(x, 4.06, 2.14), (x, 4.06, 1.9)], 0.012, COPPER)
box("prateleira", (-0.4, 4.1, 2.35), (1.0, 0.3, 0.04), WOOD, bevel=0.01)
for k in range(4): cyl("pote%d" % k, (-0.8 + k * 0.24, 4.1, 2.47), 0.07, 0.2, GLASS, bevel=0.01); cyl("cont%d" % k, (-0.8 + k * 0.24, 4.1, 2.44), 0.062, 0.13, [mat("farinha", hexc("#f2eee6"), 0.9), mat("feijao", hexc("#8a3a22"), 0.6), MILK, mat("cafe", hexc("#5a3820"), 0.7)][k])
for k in range(5): sphere("vaso_pl%d" % k, (-0.65 + k * 0.08, 4.1, 2.62), 0.09, LEAF, scale=(1, 0.7, 0.8), seg=12)
# armário à direita com pães
box("armario", (3.05, 3.3, 0.45), (0.7, 1.6, 0.9), WOOD, bevel=0.02)
for k in range(2): sphere("pao%d" % k, (3.0, 3.0 + k * 0.35, 0.95), 0.12, PANC, scale=(1.2, 0.9, 0.5))
cyl("pote_mel", (3.0, 3.6, 1.05), 0.07, 0.22, mat("mel", hexc("#d99a2a"), 0.1, transmission=0.6))

# lá fora: grama, cerca, árvores, céu (vistos pela porta e pela janela)
box("grama", (0, 12, -0.02), (30, 16, 0.04), GRASS)
# (grama_j removida: ficava coplanar com a grama e deixava o chão preto)
for k in range(12):
    x = -5 + k * 0.7; box("cerca%d" % k, (x, 10.5, 0.45), (0.08, 0.08, 0.9), WOOD, bevel=0.01)
box("cerca_t1", (-1.2, 10.5, 0.75), (9, 0.05, 0.08), WOOD); box("cerca_t2", (-1.2, 10.5, 0.45), (9, 0.05, 0.08), WOOD)
box("caminho", (-1.75, 6.0, 0.005), (1.0, 3.5, 0.02), mat("caminho", hexc("#d9b58a"), 0.9))
for (x, y, s) in [(-3.5, 11, 1.3), (-0.5, 13, 1.1), (4, 13, 1.6), (0.5, 14, 1.2), (6.5, 12, 1.0)]:
    cyl("tronco%.0f%.0f" % (x, y), (x, y, s), 0.12 * s, 2 * s, WOOD_D)
    for j in range(4): sphere("copa%.0f%.0f%d" % (x, y, j), (x + 0.4 * s * math.cos(j * 1.7), y + 0.3 * s * math.sin(j * 2.1), 2.4 * s + 0.3 * s * (j % 2)), 0.9 * s, TREE, seg=24)
for (x, y) in [(-2.7, 4.9), (-0.8, 5.0), (-2.9, 6.2)]:
    cyl("vaso%.1f" % y, (x, y, 0.2), 0.2, 0.4, TERRA, bevel=0.02)
    for i in range(30): sphere("hort%.1f%d" % (y, i), (x + rnd.uniform(-0.25, 0.25), y + rnd.uniform(-0.25, 0.25), 0.5 + rnd.uniform(0, 0.25)), 0.06, HYD if i % 2 else HYD2, seg=10)
box("casinha", (7, 16, 1.2), (3, 2, 2.4), WALL); bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=2.4, depth=1.2, location=(7, 16, 3.0), rotation=(0, 0, math.pi / 4)); bpy.context.object.data.materials.append(TERRA)
# vasos de flores amarelas no canto da frente
cyl("vaso_frente", (-2.7, -1.0, 0.25), 0.18, 0.5, TERRA, bevel=0.02)
for i in range(18): sphere("amarela%d" % i, (-2.7 + rnd.uniform(-0.25, 0.25), -1.0 + rnd.uniform(-0.2, 0.2), 0.6 + rnd.uniform(0, 0.3)), 0.05, mat("amarela", hexc("#f7c832"), 0.6), seg=10)

# mesa com toalha xadrez, panquecas, morangos, jarra
TX, TY = 1.75, 1.2
for (dx, dy) in [(-0.85, -0.45), (0.85, -0.45), (-0.85, 0.45), (0.85, 0.45)]: box("mesa_pe%.2f%.2f" % (dx, dy), (TX + dx, TY + dy, 0.3), (0.07, 0.07, 0.6), WOOD_D, bevel=0.01)
cloth = box("toalha", (TX, TY, 0.56), (2.0, 1.2, 0.36), gingham_mat(), bevel=0.04)
box("toalha_top", (TX, TY, 0.745), (2.02, 1.22, 0.01), cloth.data.materials[0])
def plate(name, x, y):
    cyl(name, (x, y, 0.76), 0.2, 0.02, CERAMIC, bevel=0.008); torus(name + "aro", (x, y, 0.772), 0.185, 0.008, BLUE_C)
def pancakes(name, x, y, n):
    for k in range(n):
        cyl(name + "%d" % k, (x + 0.004 * math.sin(k * 3), y, 0.785 + k * 0.026), 0.14 - 0.002 * k, 0.024, PANC_E if k % 2 else PANC, bevel=0.01)
    cyl(name + "top", (x, y, 0.785 + n * 0.026), 0.12, 0.01, PANC, bevel=0.004)
plate("prato1", 1.4, 0.95); pancakes("pq1_", 1.4, 0.95, 6)
plate("prato2", 2.55, 0.85); pancakes("pq2_", 2.55, 0.85, 8)
cyl("tigela", (2.05, 0.75, 0.81), 0.14, 0.12, CERAMIC, bevel=0.02); torus("tig_aro", (2.05, 0.75, 0.87), 0.135, 0.012, BLUE_C)
for k in range(7):
    a = k * 0.9; sphere("morango%d" % k, (2.05 + 0.07 * math.cos(a), 0.75 + 0.07 * math.sin(a), 0.9 + 0.02 * (k % 2)), 0.04, STRAW, scale=(1, 1, 1.25), seg=16)
    sphere("cabo_m%d" % k, (2.05 + 0.07 * math.cos(a), 0.75 + 0.07 * math.sin(a), 0.945 + 0.02 * (k % 2)), 0.025, LEAF, scale=(1, 1, 0.3), seg=10)
# jarra: torno (screw) do perfil
pts = [(0.0, 0), (0.1, 0), (0.12, 0.08), (0.11, 0.2), (0.075, 0.28), (0.085, 0.32)]
me = bpy.data.meshes.new("jarra"); bm = bmesh.new()
vs = [bm.verts.new((r, 0, z)) for r, z in pts]
for i in range(len(vs) - 1): bm.edges.new((vs[i], vs[i + 1]))
bm.to_mesh(me); jar = bpy.data.objects.new("jarra", me); col.objects.link(jar); jar.location = (2.65, 1.45, 0.75)
md = jar.modifiers.new("torno", "SCREW"); md.steps = md.render_steps = 48; md.use_smooth_shade = True
md2 = jar.modifiers.new("esp", "SOLIDIFY"); md2.thickness = 0.008; jar.data.materials.append(node_mat("jarra_mat", lambda nt, b: None))
def floral_jar(nt, b): pass
v = jar.data.materials[0].node_tree; bb = v.nodes["Principled BSDF"]
vo = v.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 25; mr = v.nodes.new("ShaderNodeMath"); mr.operation = "LESS_THAN"; mr.inputs[1].default_value = 0.2
mx = v.nodes.new("ShaderNodeMixRGB"); mx.inputs["Color1"].default_value = (*hexc("#fbf8f2"), 1); mx.inputs["Color2"].default_value = (*hexc("#2f5fb0"), 1)
v.links.new(vo.outputs["Distance"], mr.inputs[0]); v.links.new(mr.outputs[0], mx.inputs["Fac"]); v.links.new(mx.outputs["Color"], bb.inputs["Base Color"]); bb.inputs["Coat Weight"].default_value = 0.8; bb.inputs["Roughness"].default_value = 0.2
tube("jarra_alca", [(2.77, 1.45, 1.02), (2.85, 1.45, 0.95), (2.84, 1.45, 0.85)], 0.014, CERAMIC)
# cadeira da menina
CX, CY = 1.05, 1.65
box("cad_assento", (CX, CY, 0.45), (0.45, 0.45, 0.05), WOOD, bevel=0.01)
for (dx, dy) in [(-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19)]: box("cad_pe%.2f%.2f" % (dx, dy), (CX + dx, CY + dy, 0.22), (0.05, 0.05, 0.45), WOOD)
for dx in (-0.19, 0.19): box("cad_enc%.2f" % dx, (CX + dx, CY + 0.2, 0.75), (0.05, 0.05, 0.6), WOOD)
box("cad_tr", (CX, CY + 0.2, 1.0), (0.45, 0.05, 0.1), WOOD, bevel=0.01)

# ---------------- elenco ----------------
# Pedro: em pé à esquerda, mostrando o desenho para a irmã (frente para a câmera, virado para a direita)
kid("pd_", (-0.5, 0.45, 0), 0.45, dict(look=(0.2, 0.05), iris=hexc("#5a3418"), hair="menino", hair_col=hexc("#4a2a16"), shirt=mat("camiseta", hexc("#22a6a8"), 0.75, sheen=0.3, bump=(120, 0.1)),
     pants=mat("jeans", hexc("#4a6ea8"), 0.8, bump=(150, 0.3)), shoe=mat("tenis_laranja", hexc("#f07a2a"), 0.5), star=True, mw=0.058, mh=0.036, brow=0.01,
     feet=[(-0.08, 0.02), (0.11, -0.06)],
     arms=[((-0.17, -0.12, 0.47), (-0.1, -0.26, 0.47), (0.4, -1, 0)), ((0.17, -0.12, 0.47), (0.11, -0.26, 0.5), (-0.4, -1, 0))]))
# o desenho na mão do Pedro
img = bpy.data.images.load(os.path.join(HERE, "desenho.png"))
paper = node_mat("papel", lambda nt, b: None); pt = paper.node_tree; tx = pt.nodes.new("ShaderNodeTexImage"); tx.image = img
pt.links.new(tx.outputs["Color"], pt.nodes["Principled BSDF"].inputs["Base Color"]); pt.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.85
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); pp = bpy.context.object; pp.name = "desenho"; pp.scale = (0.3, 0.4, 1); pp.data.materials.append(paper)
bpy.ops.object.transform_apply(scale=True)
md = pp.modifiers.new("dobra", "SIMPLE_DEFORM"); md.deform_method = "BEND"; md.angle = 0.35; md.deform_axis = "Y"
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=12); bpy.ops.object.mode_set(mode="OBJECT")
pp.parent = bpy.data.objects["pd_raiz"]; pp.location = (0.04, -0.27, 0.5); pp.rotation_euler = (math.radians(82), 0, math.radians(180 - 25))
# Lulu: sentada na cadeira olhando para o irmão, segurando um copo de leite
kid("ll_", (CX, CY - 0.06, 0.45 - 0.2), -0.75, dict(look=(-0.25, 0.08), iris=hexc("#3a78c8"), hair="menina", hair_col=hexc("#e8b860"),
     shirt=node_mat("vestido", lambda nt, b: dress_nodes(nt, b)) if False else mat("vestido", hexc("#ef6fa0"), 0.7, sheen=0.4),
     pants=mat("vestido2", hexc("#ef6fa0"), 0.7, sheen=0.4), shoe=mat("sap_menina", hexc("#f7f7f7"), 0.4), sit=True, hz=0.78, eye_r=0.053, mw=0.04, mh=0.028, brow=0.015,
     feet=[(0, 0), (0, 0)],
     arms=[((-0.15, -0.1, 0.48), (-0.04, -0.2, 0.5), (0.5, -1, 0)), ((0.15, -0.1, 0.48), (0.05, -0.2, 0.5), (-0.5, -1, 0))]))
ll = bpy.data.objects["ll_raiz"]
cup = cyl("copo", (0, -0.24, 0.52), 0.045, 0.13, GLASS, bevel=0.003); cup.parent = ll
lq = cyl("leite_copo", (0, -0.24, 0.505), 0.04, 0.09, MILK); lq.parent = ll
# estrelinhas no vestido
for k in range(9):
    s = sphere("estrela_v%d" % k, (rnd.uniform(-0.1, 0.1), -0.115, 0.78 - 0.25 - rnd.uniform(0, 0.2)), 0.012, mat("est_amarela", hexc("#ffd23a"), 0.4), scale=(1, 0.3, 1), seg=10); s.parent = ll
kid("ls_", (60, 0, 0), 0, dict(look=(0, 0.05), iris=hexc("#3a78c8"), hair="menina", hair_col=hexc("#e8b860"), shirt=MATS["vestido"], pants=MATS["vestido2"],
     shoe=MATS["sap_menina"], hz=0.74, eye_r=0.053, mw=0.04, mh=0.028, brow=0.015, feet=[(-0.07, 0.0), (0.07, 0.0)],
     arms=[((-0.2, -0.02, 0.37), (-0.2, -0.05, 0.22), (0, -1, -1)), ((0.2, -0.02, 0.37), (0.2, -0.05, 0.22), (0, -1, -1))]))
vovo((0.15, 3.3, 0), math.radians(160))
bezerro((2.55, 4.3, 1.12), math.radians(-18))

# ---------------- luz, câmera ----------------
world = bpy.data.worlds.new("ceu"); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (*hexc("#a9d4ff"), 1); bg.inputs["Strength"].default_value = 1.0
sun = bpy.data.lights.new("sol", "SUN"); sun.energy = 5.5; sun.angle = math.radians(1.5); sun.color = (1.0, 0.86, 0.68)
so = bpy.data.objects.new("sol", sun); col.objects.link(so); so.rotation_euler = Vector((0.75, 0.55, -0.55)).to_track_quat("-Z", "Y").to_euler()
fill = bpy.data.lights.new("preenchimento", "AREA"); fill.energy = 140; fill.size = 3.0; fill.color = (1.0, 0.92, 0.82)
fo = bpy.data.objects.new("preench", fill); col.objects.link(fo); fo.location = (0.4, -2.6, 2.2); fo.rotation_euler = (math.radians(60), 0, 0)
rim = bpy.data.lights.new("contorno", "AREA"); rim.energy = 140; rim.size = 1.5; rim.color = (1.0, 0.85, 0.65)
ro = bpy.data.objects.new("contorno", rim); col.objects.link(ro); ro.location = (-2.6, 2.6, 2.4); ro.rotation_euler = (math.radians(55), 0, math.radians(-135))
ins = bpy.data.lights.new("janela", "AREA"); ins.energy = 120; ins.size = 1.2; ins.color = (1.0, 0.95, 0.85)
io = bpy.data.objects.new("luz_janela", ins); col.objects.link(io); io.location = (2.25, 3.9, 1.6); io.rotation_euler = (math.radians(-90), 0, 0)

dl = bpy.data.lights.new("porta_luz", "AREA"); dl.energy = 300; dl.size = 1.2; dl.color = (1.0, 0.85, 0.6)
do_ = bpy.data.objects.new("porta_luz", dl); col.objects.link(do_); do_.location = (-1.75, 4.6, 1.4); do_.rotation_euler = (math.radians(-80), 0, 0)
cam = bpy.data.cameras.new("cam"); cam.lens = 26; cam.dof.use_dof = True; cam.dof.aperture_fstop = 4.0
co = bpy.data.objects.new("cam", cam); col.objects.link(co); scn.camera = co
CAMS = {"main": ((0.3, -1.85, 1.05), (0.4, 1.6, 0.86)), "boy": ((-0.55, -0.6, 0.85), (-0.75, 0.55, 0.8)), "girl": ((0.95, 0.4, 0.95), (1.05, 1.6, 0.85))}
co.location, target = Vector(CAMS[os.environ.get("CAM", "main")][0]), Vector(CAMS[os.environ.get("CAM", "main")][1]); d = target - co.location; co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cam.dof.focus_distance = (Vector((-0.4, 0.4, 0.8)) - co.location).length if os.environ.get("CAM", "main") == "main" else (target - co.location).length * 0.9

r = scn.render; r.engine = "CYCLES"; r.resolution_x = RW; r.resolution_y = RH; r.film_transparent = False
scn.cycles.device = "CPU"; scn.cycles.samples = SPP; scn.cycles.use_denoising = True
scn.cycles.max_bounces = 6; scn.cycles.diffuse_bounces = 3; scn.cycles.glossy_bounces = 3; scn.cycles.transmission_bounces = 6
scn.cycles.blur_glossy = 1.0; scn.cycles.sample_clamp_indirect = 8.0
scn.view_settings.view_transform = "AgX"; scn.view_settings.look = "AgX - Punchy"; scn.view_settings.exposure = -0.1
r.image_settings.file_format = "PNG"; r.filepath = OUT
if not os.environ.get("NORENDER"):
    bpy.ops.render.render(write_still=True)
    print("ok", OUT)
