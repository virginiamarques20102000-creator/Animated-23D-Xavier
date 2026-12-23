from base import *
LR = "LR"
DED = ["f_index", "f_middle", "f_ring", "f_pinky", "thumb"]

def maos(r, P, esc, k=1.0):
    out = []
    for s in LR:
        a, b = P["DEF-hand." + s]; pts = []
        for d in DED:
            h = P[f"DEF-{d}.01.{s}"][0]; pts.append((a, h, .021 * k, .017 * k))
            for i in (1, 2, 3): p, q = P[f"DEF-{d}.0{i}.{s}"]; g = (.0145 - .002 * i) * k; pts.append((p, q, g + .001 * k, g - (.004 if i == 3 else 0) * k))
            if esc: pts += [((P[f"DEF-{d}.0{i}.{s}"][0]), (.0165 * k,) * 3) for i in (2, 3)]  # nós dos dedos
        out.append(pts)
    return out

def fmao(n): return any(d in n for d in DED)

class Pavio:
    def __init__(s):
        def f(n):
            if "thigh" in n or "shin" in n: return .60
            if "foot" in n or "toe" in n: return .72
            if "arm" in n: return .74
            if "shoulder" in n: return .62
            if fmao(n) or "hand" in n: return .85
            return .72 if "spine" in n or "hips" in n else .8
        s.r = r = Rig("pavio", f); P = r.P; H = P["DEF-head"][0]; s.H = H
        for k in LR:
            a, b = P["DEF-thigh." + k]; c, d = P["DEF-shin." + k]; e, g = P["DEF-foot." + k]; t = P["DEF-toe." + k][1]
            o = massa([(a, b, .046, .034), (c, d, .036, .025), (d, g, .028, .026), (g, g.lerp(t, .55), .028, .02), ((e.x, e.y + .02, .028), (.028, .03, .028))], "pele_p", .009, 3)
            r.pele(o, [f"DEF-{b}.{k}" for b in ("thigh", "shin", "foot", "toe")])
            a, b = P["DEF-upper_arm." + k]; c, d = P["DEF-forearm." + k]
            r.pele(massa([(a, b, .058, .05), (c, c.lerp(d, .72), .052, .066)], "pano", .011, 4, .008, 22), [f"DEF-{b}.{k}" for b in ("shoulder", "upper_arm", "forearm")])
            r.pele(massa([(c.lerp(d, .5), d, .026, .02)], "pele_p", .008, 2), ["DEF-forearm." + k])
        for k, pts in zip(LR, maos(r, P, 0, 1.0)): r.pele(massa(pts, "pele_p", .0065, 2), ["DEF-hand." + k] + [f"DEF-{d}.0{i}.{k}" for d in DED for i in (1, 2, 3)])
        # camisola velha
        top = P["DEF-neck"][0].z; hip = P["DEF-hips"][0].z; bot = hip - .27
        def rasga(v): 
            if v.z < bot + .05: v.z += .035 * math.sin(9 * math.atan2(v.y, v.x)) * noise.noise(v * 7)
            return v
        y0 = P["DEF-spine.002"][0].y
        o = massa([((0, y0, top - .02), (0, y0, (top + hip) / 2), .085, .125), ((0, y0, (top + hip) / 2), (0, y0, bot + .08), .125, .185), ((.07, y0, top - .06), (.07, .07, .06)), ((-.07, y0, top - .06), (.07, .07, .06))], "pano", .014, 5, .02, 9, post=rasga)
        r.pele(o, ["DEF-hips", "DEF-spine.001", "DEF-spine.002", "DEF-spine.003", "DEF-thigh.L", "DEF-thigh.R"], 3)
        # cabeça de vela
        q = random.Random(4); s.h = .50; P2 = [((0, 0, .02), (0, 0, s.h - .1), .165, .135), ((0, 0, -.015), (.18, .175, .05)), ((0, -.02, .12), (.175, .165, .12))]
        for i in range(15):
            a = i * 2 * math.pi / 15 + q.uniform(-.12, .12); fr = abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2)))
            zb = q.uniform(-.10, .10) if fr > .75 else q.uniform(.27, .32); R1 = .142; R2 = .17 if zb < .2 else .148
            P2.append(((R1 * math.cos(a), R1 * math.sin(a), s.h - .03 - q.uniform(0, .04)), (R2 * math.cos(a), R2 * math.sin(a), zb), .020, .029))
        for i in range(12): a = i * math.pi / 6; P2.append(((.112 * math.cos(a), .112 * math.sin(a), s.h + .012 * math.sin(3 * a)), (.034, .034, .036)))
        # bochechas e nariz: rosto de criança moldado na cera
        P2 += [((.088, -.118, .105), (.042, .036, .042)), ((-.088, -.118, .105), (.042, .036, .042)), ((0, -.180, .128), (.014, .015, .013)), ((.036, -.158, .238), (.100, -.140, .212), .013, .010), ((-.036, -.158, .238), (-.100, -.140, .212), .013, .010)]
        FEL = P2[:-2] + [((.036, -.160, .236), (.068, -.156, .250), .012, .011), ((.068, -.156, .250), (.100, -.140, .234), .011, .009), ((-.036, -.160, .236), (-.068, -.156, .250), .012, .011), ((-.068, -.156, .250), (-.100, -.140, .234), .011, .009)]
        s.cabs = []
        for P3 in (P2, FEL):
            o = massa(P3, "cera", .0085, 3, .004, 12); o.location = H; s.cabs.append(o)
            o.data.transform(Matrix.Translation(H)); o.location = (0, 0, 0)
            o.shape_key_add(name="base"); k = o.shape_key_add(name="derrete")
            for i, v in enumerate(o.data.vertices):
                z = v.co.z - H.z
                if z > .24: k.data[i].co.z = H.z + .24 + (z - .24) * .30
                c = v.co - H; g = 1 + .10 * max(0, 1 - abs(z - .02) / .12); k.data[i].co.x = H.x + c.x * g; k.data[i].co.y = H.y + c.y * g
            r.gruda(o, "DEF-head")
        s.feliz(False); s.olhos = []
        for sx in (-1, 1):
            e = massa([((0, 0, 0), (.030, .017, .037))], "olho", .004, 2); g = massa([((0, 0, 0), (.0068,) * 3)], "brilho", .0025, 1); s.olhos.append((e, g, Vector((sx * .066, -.166, .168)) + H))
        b = massa([((-.020, 0, 0), (.020, 0, -.002), .0055, .0055)], "olho", .003, 1); s.boca = (b, Vector((0, -.178, .078)) + H)
        b2 = massa([((-.040, .006, .014), (-.018, 0, -.002), .0055, .006), ((-.018, 0, -.002), (.018, 0, -.002), .006, .006), ((.018, 0, -.002), (.040, .006, .014), .006, .0055)], "olho", .003, 1)
        s.bocas = [s.boca, (b2, Vector((0, -.189, .082)) + H)]; s.feliz(False)
        s.pav = massa([((0, 0, -.03), (.004, 0, .035), .009, .008), ((.004, 0, .035), (.016, 0, .062), .008, .006)], "preto", .004, 1)
        s.fogo = torno([(0, 0), (.020, .012), (.032, .035), (.035, .058), (.029, .092), (.018, .128), (.008, .160), (0, .185)], "chama", 24); s.fogo.visible_shadow = False
        l = bpy.data.lights.new("chama", "POINT"); l.color = (1, .50, .17); l.shadow_soft_size = .07; s.luz = bpy.data.objects.new("chama", l); C.collection.objects.link(s.luz)
        l = bpy.data.lights.new("enche", "SPOT"); l.shadow_soft_size = .5; l.spot_size = .75; l.spot_blend = 1; s.enche = bpy.data.objects.new("enche", l); C.collection.objects.link(s.enche)
        s.E = .74; s.r.o.scale = (s.E,) * 3; s.passos = {c: s.r.passo(c) * 1 for c in ("Crouch_Fwd_Loop", "Jog_Fwd_Loop", "Sprint_Loop", "Walk_Loop")}; print("passos", s.passos)
        s.ult = None
    def feliz(s, sim):
        s.cab = s.cabs[1 if sim else 0]; s.cabs[0].hide_render = bool(sim); s.cabs[1].hide_render = not sim
        if hasattr(s, "bocas"): s.boca = s.bocas[1 if sim else 0]; s.bocas[0][0].hide_render = bool(sim); s.bocas[1][0].hide_render = not sim
    def poe(s, t, loc, rot, derrete, vida, pisca=1.0, vel=0.0, medo=0.0, brasa=0.0):
        """Depois da pose: chama, olhos, boca. vida 0..1 = força da chama; vel = m/s (a chama deita)."""
        s.r.o.location = loc; s.r.o.rotation_euler = (0, 0, rot); C.view_layer.update()
        f = Vector(loc) + Vector((.5, -2.2, 1.0)); s.enche.location = f; s.enche.rotation_euler = (Vector(loc) + Vector((0, 0, .45)) - f).to_track_quat("-Z", "Y").to_euler(); s.enche.data.energy = 9 * vida + 13 * (1 - vida) + 4; s.enche.data.color = (1, .62, .36) if vida > .3 else (.55, .66, 1)
        s.cab.data.shape_keys.key_blocks["derrete"].value = derrete
        B = s.r.o.matrix_world @ s.r.pb["DEF-head"].matrix @ s.r.pb["DEF-head"].bone.matrix_local.inverted()
        top = .24 + (s.h - .24) * (1 - derrete * .70)
        def put(o, p, sc=(1, 1, 1)): o.matrix_world = B @ Matrix.Translation(p) @ Matrix.Diagonal((*sc, 1))
        for e, g, p in s.olhos: put(e, p, (1 + .12 * medo, 1, max(.10, pisca) * (1 + .18 * medo))); put(g, p + Vector((.010, -.0155, .015)), (1,) * 3 if pisca > .5 else (.001,) * 3)
        put(s.boca[0], s.boca[1], (1 - .25 * medo, 1, 1 + 2.4 * medo)); put(s.pav, s.H + Vector((0, 0, top - .005)))
        T = B @ (s.H + Vector((0, 0, top + .035)))
        n = lambda k, f: noise.noise(Vector((t * f, k, 0)))
        fl = 1 + .20 * n(1, 7) + .10 * n(2, 17); lado = .22 * n(3, 3.1) + .08 * n(4, 9) - max(-1.0, min(1.0, vel * .33)); v = max(vida, 1e-4)
        S = Matrix(((v ** .5, 0, lado * v, 0), (0, v ** .5, .12 * n(5, 4), 0), (0, 0, v * fl * (1 - .22 * min(1, abs(vel) * .3)), 0), (0, 0, 0, 1)))
        s.fogo.matrix_world = Matrix.Translation(T) @ S @ Matrix.Scale(s.E * 1.12, 4)
        s.luz.location = T + Vector((lado * .08, 0, .09 + .015 * n(6, 6))); s.luz.data.energy = 62 * vida * (fl ** 1.5)
        c = M["cera"].node_tree.nodes["CERA"]; c.inputs["Emission Strength"].default_value = .60 * vida * fl
        s.fogo.hide_render = vida < .01; s.topo = T; return T

class Bruxa:
    """A Sopradora: velha gigante, sem olhos, chapéu de apagador de velas, braços longos demais."""
    def __init__(s):
        def f(n):
            if "arm" in n: return 2.05
            if "hand" in n: return 1.5
            if fmao(n): return 2.1
            if "neck" in n: return 1.9
            if "shoulder" in n: return 1.05
            return 1.0
        s.r = r = Rig("bruxa", f); P = r.P; H = P["DEF-head"][0]; s.H = H; s.E = 2.75; r.o.scale = (s.E,) * 3
        for k, pts in zip(LR, maos(r, P, 1, 1.9)): r.pele(massa(pts, "pele", .0095, 2, .004, 40), ["DEF-hand." + k] + [f"DEF-{d}.0{i}.{k}" for d in DED for i in (1, 2, 3)])
        for k in LR:
            a, b = P["DEF-upper_arm." + k]; c, d = P["DEF-forearm." + k]; sh = P["DEF-shoulder." + k][0]
            dobra = lambda v: v + Vector((0, 0, .007 * math.sin(v.x * 75 + 3 * noise.noise(v * 9))))
            r.pele(massa([(sh, a, .07, .095), (a, b, .088, .062), (c, c.lerp(d, .72), .064, .078)], "vestido", .013, 4, .012, 14, post=dobra), [f"DEF-{b}.{k}" for b in ("shoulder", "upper_arm", "forearm")])
            r.pele(massa([(c.lerp(d, .6), d, .040, .034), (d, P["DEF-hand." + k][0].lerp(P[f"DEF-f_middle.01.{k}"][0], .4), .034, .038)], "pele", .010, 3, .004, 30), ["DEF-forearm." + k, "DEF-hand." + k])
        N = P["DEF-neck"][0]
        r.pele(massa([(N + Vector((0, .02, -.08)), H, .068, .054), (N + Vector((.03, -.03, -.05)), H + Vector((.02, -.04, 0)), .016, .013), (N + Vector((-.03, -.03, -.05)), H + Vector((-.02, -.04, 0)), .016, .013)], "pele", .010, 2, .008, 26), ["DEF-spine.003", "DEF-neck", "DEF-head"])
        z = N.z
        saia = torno([(.075, z + .035), (.15, z - .02), (.205, z - .10), (.215, z - .22), (.19, z - .34), (.18, z - .46), (.23, z - .60), (.30, z - .80), (.37, z - 1.05), (.43, z - 1.3), (.46, .03), (.44, .0)], "vestido", 96, ondas=11, amp=.10)
        for v in saia.data.vertices: v.co.y = v.co.y * .82 + .02; v.co += .012 * noise.noise_vector(v.co * 8)
        r.pele(saia, ["DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-hips"], 3)
        corc = massa([((0, .13, z - .05), (.19, .13, .17)), ((0, .08, z - .2), (.2, .13, .2))], "vestido", .014, 5, .02, 7); r.pele(corc, ["DEF-spine.003", "DEF-spine.002"])
        av = torno([(.20, z - .16), (.20, z - .3), (.20, z - .46), (.25, z - .6), (.32, z - .8), (.39, z - 1.05), (.44, z - 1.25)], "avental", 96, ondas=11, amp=.10)
        bm = bmesh.new(); bm.from_mesh(av.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -abs(v.co.x) * .9 - .02], context="VERTS"); bm.to_mesh(av.data); bm.free()
        for v in av.data.vertices: v.co.y = v.co.y * .82 + .005; v.co += .012 * noise.noise_vector(v.co * 8)
        av.modifiers.new("g", "SOLIDIFY").thickness = .012; r.pele(av, ["DEF-spine.003", "DEF-spine.002", "DEF-spine.001", "DEF-hips"], 3)
        # cabeça
        def rugas(v):
            y = v.y; 
            if y < -.02:
                v = v + Vector((0, -.0045 * math.sin(v.z * 150 + 2.5 * noise.noise(v * 11) + abs(v.x) * 30) * (1 if v.z > .19 or v.z < .07 else .55), 0))
            return v
        K = [((0, .03, .20), (.150, .165, .165)), ((0, -.02, .09), (.118, .125, .11)), ((0, -.075, .00), (.066, .06, .055)),
             ((.075, -.10, .075), (.052, .045, .065)), ((-.075, -.10, .075), (.052, .045, .065)), ((.098, -.055, .01), (.036, .055, .065)), ((-.098, -.055, .01), (.036, .055, .065)),
             ((-.10, -.118, .215), (.10, -.118, .215), .030, .030), ((0, -.13, .19), (0, -.235, .115), .024, .031), ((0, -.225, .108), (0, -.215, .078), .030, .015),
             ((.024, -.19, .10), (.018, .02, .015)), ((-.024, -.19, .10), (.018, .02, .015)),
             ((.058, -.122, .165), (.038, .022, .028)), ((-.058, -.122, .165), (.038, .022, .028)),
             ((.155, .03, .14), (.02, .035, .055)), ((-.155, .03, .14), (.02, .035, .055)), ((.158, .02, .085), (.013, .02, .03)), ((-.158, .02, .085), (.013, .02, .03)),
             ((0, -.13, -.028), (.026, .026, .022)), ((0, -.13, -.045), (0, -.13, -.075), .010, .006)]
        for i in range(12): a = i * math.pi / 6; K.append(((.030 * math.cos(a), -.158 - .008 * abs(math.sin(a)), .040 + .022 * math.sin(a)), (.0125, .018, .0125)))  # beiços de sopro
        S = 1.55
        def poe(o): o.data.transform(Matrix.Translation(H + Vector((0, -.02, .02))) @ Matrix.Scale(S, 4)); r.gruda(o, "DEF-head"); return o
        poe(massa(K, "pele", .0058, 2, .0045, 32, post=rugas)); poe(massa([((0, -.158, .040), (.021, .012, .014))], "preto", .004, 1))
        for sx in (-1, 1): poe(massa([((sx * .030, -.143, .160), (sx * .058, -.150, .155), .0035, .004), ((sx * .058, -.150, .155), (sx * .088, -.135, .160), .004, .003)], "preto", .0026, 1))  # pálpebras costuradas
        for sx in (-1, 1):
            for i in range(5): x = sx * (.036 + i * .012); poe(massa([((x, -.150, .170), (x + .003, -.151, .145), .002, .002)], "preto", .0016, 0))
        poe(massa([((0, .055, .215), (.160, .160, .162)), ((0, .20, .17), (.075, .07, .075)), ((.13, -.02, .19), (.03, .06, .09)), ((-.13, -.02, .19), (.03, .06, .09))], "cabelo", .009, 3, .012, 16))
        ch = torno([(.185, .30), (.192, .305), (.180, .325), (.150, .40), (.105, .50), (.060, .58), (.035, .615), (.030, .64), (.045, .655), (.045, .675), (.022, .69), (0, .695)], "latao", 48)
        for v in ch.data.vertices: v.co = Matrix.Rotation(-.13, 3, "X") @ v.co; v.co += Vector((0, .045, .012))
        poe(ch); bpy.ops.mesh.primitive_torus_add(major_radius=.05, minor_radius=.010, location=(0, .155, .715), rotation=(0, math.pi / 2, 0)); o = C.object; o.data.materials.append(M["latao"])
        o.data.transform(o.matrix_world); o.matrix_world = Matrix(); poe(o)
        s.alvo = {}
    def ik(s, k, alvo, cotov, mao, palma=(0, 0, -1), garra=0.0):
        """Leva a mão (mundo) até o alvo; cotov = para que lado o cotovelo aponta; mao = direção dos dedos."""
        pb = s.r.pb; I = s.r.o.matrix_world.inverted(); I3 = I.to_3x3(); T = I @ Vector(alvo); up = pb["DEF-upper_arm." + k]; fo = pb["DEF-forearm." + k]; ha = pb["DEF-hand." + k]
        l1 = (up.bone.head_local - fo.bone.head_local).length; l2 = (fo.bone.head_local - ha.bone.head_local).length
        C.view_layer.update(); S = up.matrix.translation.copy(); d = T - S; D = min(d.length, (l1 + l2) * .995); d.normalize()
        ca = max(-1, min(1, (l1 * l1 + D * D - l2 * l2) / (2 * l1 * D))); p = I3 @ Vector(cotov); p = (p - d * p.dot(d)).normalized(); E = S + d * l1 * ca + p * l1 * math.sqrt(1 - ca * ca); T = S + d * D
        def aponta(b, dr, pos, palm=None):
            m = b.matrix.to_3x3().normalized(); q = m.col[1].rotation_difference(dr); m = q.to_matrix() @ m
            if palm is not None:
                loc = b.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, -1)); cur = m @ loc; ax = dr.normalized(); u = (cur - ax * cur.dot(ax)).normalized(); w = (palm - ax * palm.dot(ax)).normalized()
                m = Quaternion(ax, math.atan2(u.cross(w).dot(ax), u.dot(w))).to_matrix() @ m
            b.matrix = Matrix.Translation(pos) @ m.to_4x4(); C.view_layer.update()
        aponta(up, (E - S).normalized(), S); aponta(fo, (T - E).normalized(), E); aponta(ha, (I3 @ Vector(mao)).normalized(), T, (I3 @ Vector(palma)).normalized())
        for d_ in DED:
            for i in (1, 2, 3):
                b = pb[f"DEF-{d_}.0{i}.{k}"]
                if d_ == "thumb": b.rotation_quaternion = Quaternion(); continue
                ax = b.bone.matrix_local.to_3x3().inverted() @ Vector((0, 1, 0)); sg = 1 if k == "L" else -1
                b.rotation_quaternion = Quaternion(ax, sg * garra * (.35 if i == 1 else .8))
