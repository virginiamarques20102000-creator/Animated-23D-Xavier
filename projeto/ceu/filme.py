"""filme.py PASTA LARG ALT AMOSTRAS quadros... — 'Não olhe para o céu', 24 quadros/s reais (o resto vem de fluido.py)."""
import sys, time; from cidade import *; from zumbi import *; import atuacao
from atuacao import sv
FPS = 24; OUT0 = os.environ["OUT0"]
# (início, fim) de cada plano em segundos
CENAS = [("poca", 0, 5.0), ("costas", 5.0, 10.2), ("rosto", 10.2, 14.3), ("botas", 14.3, 18.6), ("zumbi", 18.6, 20.8), ("mira", 20.8, 23.75), ("tiros", 23.75, 26.4), ("horda", 26.4, 29.2), ("corre", 29.2, 33.3), ("fim", 33.3, 39.4)]
DUR = CENAS[-1][2]
def tremor(t, s, k=1.0): return Vector([k * (.6 * math.sin(t * 1.9 * (1 + .13 * i) + s + i * 2.1) + .3 * math.sin(t * 4.7 + s * 1.7 + i * 4) + .1 * math.sin(t * 11.3 + i + s)) for i in range(3)])

class Filme:
    def __init__(f):
        bpy.ops.wm.open_mainfile(filepath=OUT0 + "/cidade.blend"); f.S = S = bpy.context.scene; carr = time.time()
        f.s = s = Sobrevivente(sim=False); s.calca_pernas(); s.veste().materiais(); s.r.o.animation_data_clear(); s.corpo.hide_render = True
        s.jaq.modifiers.remove(s.jaq.modifiers["arm"])   # a jaqueta vem da simulação; a calça segue o esqueleto
        f.pano = {n: np.load(OUT0 + f"/pano_{n}.npz") for n in ("anda", "corre", "mira", "fim")}; f.pano = {n: {k: d[k] for k in ("jaq",)} for n, d in f.pano.items()}
        f.passo = {c: s.r.passo(c) for c in ("Walk_Loop", "Sprint_Loop")}
        # pistola na mão direita: encaixa na pose de mira e fica presa ao osso
        s.r.o.location = (0, 0, 0); s.r.o.rotation_euler = (0, 0, 0); atuacao.mira(s, 0); bpy.context.view_layer.update(); f.gun = bpy.data.objects.new("arma", None); S.collection.objects.link(f.gun)
        for o in importa("service_pistol"):
            if o.type == "MESH" and any(k in o.name for k in ("pistol_a", "slide_a", "hammer_a", "trigger_a")):
                o.parent = None; o.data.transform(o.matrix_world); o.matrix_world = Matrix(); o.parent = f.gun
                if "slide" in o.name: f.slide = o
            else: o.hide_render = True
        b = s.r.pb["DEF-hand.R"]; m0 = b.matrix.copy(); dedo = s.r.pb["DEF-f_middle.01.R"].head; pal = (b.head + dedo) / 2 + Vector((0, 0, 0)); print("mao", b.head, dedo, s.r.pb["DEF-f_index.03.R"].tail, s.r.pb["DEF-hand.L"].head)
        d = Vector((0, -1, 0)); up = Vector((0, 0, 1)); R_ = Matrix((d, up.cross(d), up)).transposed(); G_ = Matrix.Translation(pal + Vector(eval(os.environ.get("GUN", "(.028,-.045,.005)")))) @ R_.to_4x4() @ Matrix.Translation((.02, 0, 0)); f.gun_rel = m0.inverted() @ G_
        # clarão, luz e fumaça do tiro
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8); f.fl = o = bpy.context.object; vs = o.data; bm = bmesh.new()
        for (sx, sy, sz, ox, ry, rx) in ((.16, .016, .016, .13, 0, 0), (.09, .028, .028, .05, 0, 0), (.055, .010, .010, .03, .9, 0), (.055, .010, .010, .03, -.9, 0), (.05, .010, .010, .03, .9, 1.57), (.05, .010, .010, .03, .9, -1.57)):
            b2_ = bmesh.new(); bmesh.ops.create_uvsphere(b2_, u_segments=12, v_segments=8, radius=1); M4 = Matrix.Rotation(rx, 4, "X") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Translation((ox, 0, 0)) @ Matrix.Diagonal((sx, sy, sz, 1)); bmesh.ops.transform(b2_, matrix=M4, verts=b2_.verts); tm = bpy.data.meshes.new("t"); b2_.to_mesh(tm); b2_.free(); bm.from_mesh(tm)
        bm.to_mesh(vs); bm.free(); mt = bpy.data.materials.new("luzfogo"); mt.use_nodes = True; nt = mt.node_tree; em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (1, .50, .12, 1); em.inputs[1].default_value = 16; tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); lw = nt.nodes.new("ShaderNodeLayerWeight"); p_ = nt.nodes.new("ShaderNodeMath"); p_.operation = "SUBTRACT"; p_.inputs[0].default_value = 1; nt.links.new(lw.outputs["Facing"], p_.inputs[1]); nt.links.new(p_.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0]); o.data.materials.append(mt); liso(o); o.visible_shadow = False
        l = bpy.data.lights.new("fogo", "POINT"); l.color = (1, .55, .2); l.shadow_soft_size = .08; f.fogo = bpy.data.objects.new("fogo", l); S.collection.objects.link(f.fogo)
        # sangue: gotas
        mg = bpy.data.materials.new("gota"); mg.use_nodes = True; p = mg.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (.10, .004, .006, 1); p.inputs["Roughness"].default_value = .1; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2); g0 = bpy.context.object; g0.data.materials.append(mg); liso(g0); g0.hide_render = True; f.gotas = []
        for i in range(90): o = bpy.data.objects.new("gota", g0.data); S.collection.objects.link(o); f.gotas.append(o)
        # elenco
        f.elenco()
        with bpy.data.libraries.load(OUT0 + "/flut.blend") as (a, b2): b2.objects = list(a.objects)
        f.flut = []; G = random.Random(3)
        for d, el, az in ((13, 37, -.17), (19, 33, -.10), (26, 41, -.20), (34, 36, -.05), (44, 31, -.16), (52, 43, -.10), (60, 38, -.24), (30, 28.5, -.215)):
            o = bpy.data.objects.new("fl", b2.objects[0].data); e_ = math.radians(el); o.location = (-.35 + az * d / math.cos(e_), -4.35 + d, d * math.tan(e_) - 2.6); o.rotation_euler = (G.uniform(-.6, .4), G.uniform(-.35, .35), G.uniform(0, 6)); S.collection.objects.link(o); f.flut.append((o, o.location.copy(), o.rotation_euler.copy(), G.uniform(.2, .5)))
        poe_nevoa()
        c = f.cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(c); S.camera = c; c.data.sensor_fit = "HORIZONTAL"; c.data.sensor_width = 24; c.data.dof.use_dof = True; c.data.clip_end = 800; c.data.clip_start = .03
        al = f.reb = bpy.data.objects.new("rebate", bpy.data.lights.new("rebate", "AREA")); al.data.size = 3.5; al.data.color = (1, .80, .88); al.visible_glossy = False; S.collection.objects.link(al)
        chao_ = bpy.data.materials["asfalto"].node_tree.nodes; f.onda = chao_["onda"]; f.agua = next(l.from_node for l in bpy.data.materials["asfalto"].node_tree.links if l.to_socket.name == "IOR").inputs[3]; f.pis = (chao_["pisada"], chao_["pisada_t"], chao_["pisada_f"])
        S.render.engine = "CYCLES"; y = S.cycles; y.use_adaptive_sampling = False; y.use_denoising = True; y.denoising_prefilter = "NONE"; y.max_bounces = 5; y.diffuse_bounces = 2; y.glossy_bounces = 3; y.transparent_max_bounces = 10; y.sample_clamp_indirect = 5; y.caustics_reflective = False; y.use_light_tree = False
        S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .8; S.render.threads_mode = "FIXED"; S.render.threads = int(os.environ.get("NT", 4)); S.render.use_persistent_data = True; print("T monta", time.time() - carr, flush=True)
    def elenco(f): f.Z = [Zumbi(**e) for e in ELENCO]; carrega_ual2(); f.X = [f.Z[i % 4].copia() for i in range(10)]; f.passo_z = f.Z[0].r.passo("Zombie_Walk_Fwd_Loop"); print("passos", f.passo, f.passo_z)
    # --- ferramentas de cena
    def tecido(f, n, x):
        for k, o in (("jaq", f.s.jaq),):
            A = f.pano[n][k]; N_ = len(A)
            if n in ("anda", "corre"): q = (x % 1) * N_; i = int(q) % N_; j = (i + 1) % N_; w = q - int(q)
            else: q = min(max(x * 24, 0), N_ - 1.001); i = int(q); j = i + 1; w = q - i
            o.data.vertices.foreach_set("co", (A[i] * (1 - w) + A[j] * w).ravel()); o.data.update()
    def ator(f, n, x, pos, rz=0.0):
        s = f.s; {"anda": atuacao.anda, "corre": atuacao.corre, "mira": atuacao.mira, "fim": atuacao.fim}[n](s, x); f.tecido(n, x); s.r.o.location = pos; s.r.o.rotation_euler.z = rz
    def zumbi(f, z, pos, rz, clip, x, cab=(0, 0, 0), extra=()):
        z.r.pose((clip, x, 1), *extra); (z.r.gira("DEF-neck", (1, 0, 0), -.38), z.r.gira("DEF-spine.003", (1, 0, 0), -.16), z.r.gira("DEF-head", (1, 0, 0), -.42)) if clip.startswith("Zombie_Walk") else None; z.r.gira("DEF-head", (1, 0, 0), cab[0]); z.r.gira("DEF-head", (0, 0, 1), cab[1]); z.r.gira("DEF-head", (0, 1, 0), cab[2]); z.r.o.location = pos; z.r.o.rotation_euler.z = rz; f.usa.add(id(z)); return z
    def anda_z(f, z, x0, y0, v, t, fs=0.0, cab=(-.1, 0, 0), rz=0.0, k=1.0):
        d = v * t; return f.zumbi(z, (x0 + math.sin(rz) * d, y0 - math.cos(rz) * d, 0), rz, "Zombie_Walk_Fwd_Loop", fs + d / f.passo_z, cab)
    def camera(f, p, a, lente, foco, fst=2.8, tr=.012, t=0, sem=0, rol=0):
        p, a = Vector(p) + tremor(t, sem, tr), Vector(a) + tremor(t * .9, sem + 5, tr * 1.4); c = f.cam; c.location = p; c.data.lens = lente; c.rotation_euler = ((a - p).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), rol + .3 * tr * math.sin(t * 1.3 + sem))).to_euler(); c.data.dof.focus_distance = (Vector(foco) - p).length if hasattr(foco, "__len__") else foco; c.data.dof.aperture_fstop = fst
    def luz(f, p, a, e): f.reb.location = p; f.reb.data.energy = e; f.reb.rotation_euler = (Vector(a) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    def disparo(f, dt):
        """dt = segundos depois do tiro (negativo = sem tiro)."""
        on = 0 <= dt < .085; k = 1 - dt / .085 if on else 0; B_ = f.gun.matrix_world @ Vector((.20, 0, .062)); D_ = (f.gun.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized(); f.fl.hide_render = not on; f.fogo.data.energy = 260 * k; f.fogo.location = B_ + D_ * .12
        f.fl.location = B_; f.fl.scale = (.6 + .5 * k,) * 3; f.fl.rotation_euler = (D_.to_track_quat("X", "Z") @ Quaternion((1, 0, 0), f.disp * 40)).to_euler(); f.slide.location = (-.035 * max(0, 1 - abs(dt - .04) / .04) if on else 0, 0, 0)
    def jorro(f, i0, n, dt, p, d, sem):
        G = random.Random(sem)
        for o in f.gotas[i0:i0 + n]:
            v = Vector(d) * G.uniform(.8, 3.6) + Vector((G.gauss(0, .7), G.gauss(0, .5), G.uniform(.2, 2.2))); q = Vector(p) + v * dt + Vector((0, 0, -4.9 * dt * dt)); r = G.choice((.004, .006, .009, .013)); vis = dt >= 0 and q.z > 0; o.hide_render = not vis; o.location = q; o.scale = (r, r, r * 1.8) if vis else (0, 0, 0)
    def pisada(f, p, t, k): f.pis[0].inputs[0].default_value, f.pis[0].inputs[1].default_value = p[0], p[1]; f.pis[1].outputs[0].default_value = t; f.pis[2].outputs[0].default_value = k if t >= 0 else 0
    # --- planos
    def poe(f, T):
        nome, t0, t1 = next(c for c in CENAS if c[1] <= T < c[2] or c is CENAS[-1]); t = T - t0; D = t1 - t0; f.nome = getattr(f, "nome2", None); f.nome2 = nome; f.usa = set(); f.agua.default_value = 1.62; f.onda.inputs["W"].default_value = T * .55
        for o in f.gotas if f.nome in ("tiros", None) else (): o.hide_render = True
        f.pisada((0, 0), -1, 0); f.disp = -1; vw = f.passo["Walk_Loop"] / (32 / 24)
        for o, p, r, v in f.flut: o.location = p + Vector((0, 0, v * T)); o.rotation_euler = (r[0] + .25 * math.sin(T * .5 + v * 9), r[1], r[2] + T * .12)
        getattr(f, "c_" + nome)(t, D, T, vw)
        for z in f.Z + f.X:
            h = id(z) not in f.usa
            if getattr(z, "h", None) != h:
                z.h = h
                for o in z.obs: o.hide_render = h; o.hide_viewport = h
        bpy.context.view_layer.update(); f.gun.matrix_world = f.s.r.o.matrix_world @ f.s.r.pb["DEF-hand.R"].matrix @ f.gun_rel; bpy.context.view_layer.update(); f.disparo(f.disp)
    def c_poca(f, t, D, T, vw):
        y = .72 + vw * (D - t) * .97; f.ator("anda", (5 - y) / f.passo["Walk_Loop"], (.50, y, 0), .06); e = sv(0, D, t)
        f.camera((-.35, -4.15 - .25 * e, 1.62 + .15 * e), (.16, -.9 + 1.1 * e, .02 + .50 * e), 27, (.45, y * .5 + .2, .7), 5.6, .012, t, 1); f.luz((-2.6, -4.2, 3.6), (.5, 1.1, 1), 260)
    def c_costas(f, t, D, T, vw):
        y = -1.0 + vw * t; f.ator("anda", y / f.passo["Walk_Loop"], (.15, y, 0), math.pi)
        # quem saiu na rua para olhar: parados, cabeça para cima; alguns já subindo
        for i, (x, yy, sobe) in enumerate(((-1.5, 9.0, 0), (1.35, 11.0, 0), (-.5, 14, .9), (2.4, 16.5, 0), (-2.6, 13.4, 0), (.7, 18.5, 1.6), (-1.7, 20, 2.6), (3.0, 12.4, .5))):
            z = 0 if not sobe else max(0, sobe * 1.1 + .42 * t); q = f.X[i]; f.zumbi(q, (x, yy, z), math.pi + (-.4 + .25 * i) % .7 - .35, "Zombie_Idle_Loop" if not sobe else "Swim_Idle_Loop", t * .5 + i * .23, (-.62, .1 * (i % 3 - 1), 0))
        e = t / D; f.camera((1.05 - .9 * e, y - 3.1, 1.95 - .35 * e), (.10, y + 3.5, 1.30 + .35 * e), 27, (.15, y, 1.2), 4, .018, t, 2); f.luz((2.4, y - 3.5, 3.4), (0, y, 1), 190)
    def c_rosto(f, t, D, T, vw):
        y = 15.6 - vw * t; f.ator("anda", -y / f.passo["Walk_Loop"], (.2, y, 0), .05); e = sv(0, D, t); f.camera((-.62 + .5 * e, y - 1.72, 1.36), (.20, y - .1, 1.44), 38, (.18, y - .17, 1.55), 2.4, .016, t, 3); f.luz((-1.9, y - 2.4, 2.7), (.2, y, 1.4), 120)
    def c_botas(f, t, D, T, vw):
        # anda dentro da poça e para; atrás, olhos cor-de-rosa
        tp = 1.55; P_ = f.passo["Walk_Loop"]; d = vw * min(t, tp) if t < tp else vw * tp; y = 11.0 - d; x = -.75
        f.ator("anda", (vw * min(t, tp)) / P_ + .02, (x, y, 0), .04)
        for i, (xx, yy, v) in enumerate(((-2.0, 16.6, .75), (.25, 18.2, .85), (-.95, 20.5, .8), (1.4, 21.5, .7))): f.anda_z(f.X[i + 4], xx, yy, v, t, i * .31, (-.05, .1 * (i - 1), .15 * (i % 2)), .04 * (i - 1))
        st = P_ / 2 / vw; q = (t % st); f.pisada((x + (.1 if int(t / st) % 2 else -.1), y - .25), q if t < tp + .3 else t - tp, .8 * (1 if t < tp + .3 else math.exp(-(t - tp) * 1.2)))
        e = sv(1.4, 3.2, t); f.camera((-1.25, 6.95, .30), (-.75, 11, .62 + .25 * e), 34, (x, y, .3) if e == 0 else 1.0 * ((1 - e) * abs(y - 6.95) + e * 8.6), 2.2, .008, t, 4); f.luz((-2.8, 7.4, 2.6), (-.7, 9, .5), 130)
    def c_zumbi(f, t, D, T, vw):
        z = f.Z[0]; y = 12 - .95 * t; f.zumbi(z, (.15, y, 0), .03, "Zombie_Walk_Fwd_Loop", .95 * t / f.passo_z + .2, (-.10 + .16 * math.sin(t * 3), .12 * math.sin(t * 2.2), .22 + .1 * math.sin(t * 4)))
        for i, (xx, yy, k) in enumerate(((-1.25, 13.8, 1), (1.45, 14.6, 2), (-.35, 16.5, 3), (2.4, 17.5, 1))): f.anda_z(f.X[k] if i < 3 else f.X[5], xx, yy, .85, t, i * .27, (-.05, 0, .12 * (-1) ** i))
        f.ator("fim", 0, (6.5, -8, 0)); e = t / D; bpy.context.view_layer.update(); H = z.r.o.matrix_world @ z.r.pb["DEF-head"].head; f.hz = H if t < .02 or not hasattr(f, "hz") else H; f.camera((H.x * .8 - .34, H.y - 1.42 + .45 * e, 1.34), (H.x * .8 + .02, H.y, H.z * .7 + .45), 40, (H.x, H.y - .12, H.z + .06), 2.4, .03, t * 1.6, 5); f.luz((-1.6, y - 2.0, 2.5), (.15, y, 1.5), 85)
    def c_mira(f, t, D, T, vw):
        f.ator("mira", t, (-.1, 1.0, 0), math.pi); tq = max([q for q in atuacao.TIROS if q <= t] or [-9]); f.disp = t - tq; k = max(0, 1 - f.disp / .18) if f.disp >= 0 else 0
        e = t / D; f.camera((1.62 - .22 * e, 2.75 - .2 * e, 1.38), (-.10, 1.27, 1.57), 55 + 4 * e, (-.1, 1.05, 1.5), 3.2, .016 + .07 * k, t * (1 + k), 6); f.luz((2.6, 2.6, 3.0), (-.1, 1, 1.3), 150)
    def c_tiros(f, t, D, T, vw):
        t2 = t + 2.95; f.ator("mira", t2, (-.1, 1.0, 0), math.pi); tq = max([q for q in atuacao.TIROS if q <= t2] or [-9]); f.disp = t2 - tq if t2 - tq < 5 and tq >= 2.95 else -1; k = max(0, 1 - f.disp / .18) if f.disp >= 0 else 0
        for i, (z, x, y0, v, q) in enumerate(((f.Z[3], .55, 5.4, 1.0, atuacao.TIROS[2]), (f.Z[2], -.95, 6.9, 1.05, atuacao.TIROS[3]))):
            dt = t2 - q; ta = min(t, q - 2.95); d = v * ta; y = y0 - d
            if dt < 0: f.zumbi(z, (x, y, 0), .02, "Zombie_Walk_Fwd_Loop", d / f.passo_z + i * .4, (-.1, 0, .15))
            else: w = sv(0, .16, dt); f.zumbi(z, (x, y + .35 * sv(0, .5, dt), 0), .02, "Death01", min(.999, dt * 24 / 50 + .02), (-.25 * w, 0, .1)); f.jorro(i * 45, 45, dt, (x, y + .05, 1.34), (0, .75, .1), 9 + i)
        for i, (xx, yy) in enumerate(((1.9, 11.5), (-2.1, 12.8), (.4, 14.0), (-.7, 17.5), (2.7, 17.0))): f.anda_z(f.X[i], xx, yy, .9, t, i * .37, (-.05, 0, .1 * (-1) ** i))
        f.camera((.62, -1.0, 1.72), (.05, 4.2, 1.18), 30, (.2, 4.6, 1.3), 4, .016 + .06 * k, t * (1 + k), 7); f.luz((-2.4, -.8, 3.2), (.2, 4, 1), 260)
    def c_horda(f, t, D, T, vw):
        G = random.Random(5); L = f.Z + f.X
        for i, z in enumerate(L): x = (-2.7, 2.2, -.9, .9, -1.8, 1.6, .1, -2.4, 2.8, -.4, 1.1, -1.4, .5, 2.1)[i]; yy = (9.8, 10.4, 9.2, 11.4, 12.8, 13.3, 12.4, 15, 15.2, 15.8, 16.6, 17.8, 19, 19.6)[i]; f.anda_z(z, x, yy, 1.05 + .3 * G.random(), t, G.random(), (-.08 + .12 * math.sin(t * 3 + i), .2 * math.sin(i), .18 * (-1) ** i), .08 * math.sin(i * 2.1))
        f.ator("fim", 0, (6.5, -8, 0)); e = t / D; f.camera((-.55 + .3 * e, 5.5 - .2 * e, .62), (.0, 11, 1.32), 32, 4.0, 4, .022, t * 1.3, 8); f.luz((-2.4, 5.2, 3.6), (0, 10, 1), 340)
    def c_corre(f, t, D, T, vw):
        v = f.passo["Sprint_Loop"] / (16 / 24) * .82; v = min(v, 4.6); y = 18.5 - v * t; f.ator("corre", (v * t) / f.passo["Sprint_Loop"], (-.35 + .25 * math.sin(t * .9), y, 0), .03); L = f.Z + f.X; G = random.Random(8)
        for i, z in enumerate(L[:11]):
            x = (-1.7, 1.2, -.4, 2.0, -2.4, .6, -1.2, 1.6, 0, 2.6, -2)[i]; yz = 22.4 + (0, .5, 1.6, 2, 2.4, 3.2, 3.6, 4.4, 5, 5.6, 6)[i] - v * .93 * t; ph = v * .93 * t / f.passo["Sprint_Loop"] + G.random(); f.zumbi(z, (x, yz, 0), .05 * math.sin(i), "Sprint_Loop", ph, (-.25, .1 * math.sin(i), .25 * (-1) ** i), (("Zombie_Walk_Fwd_Loop", ph, .55),))
        f.camera((.35, y - 3.0, 1.05), (-.25, y + 1.2, 1.12), 27, (-.35, y, 1.2), 4, .045, t * 2.2, 9); f.luz((-2.2, y - 3.4, 3.2), (-.3, y, 1.1), 230)
    def c_fim(f, t, D, T, vw):
        f.ator("fim", t, (.42, .45, 0), .03); tz = t - 1.2; z = f.Z[0]; an = max(0, min(tz, 3.2)); y = 4.2 - .98 * an - .42 * sv(5.2, 5.6, t); f.zumbi(z, (-.33, y, 0), .10, "Zombie_Walk_Fwd_Loop", .98 * an / f.passo_z + .3 + .02 * math.sin(t), (.05 + .42 * sv(3.9, 4.6, t), .10 * sv(3.9, 4.6, t), .34 * sv(3.9, 4.5, t)), (("Zombie_Idle_Loop", t * .5, 2.2 * sv(3.0, 3.4, tz) * (1 - .8 * sv(5.1, 5.4, t))),))
        e = sv(0, 2.4, t); f.pisada((-.33, .2), t - 3.35, .55 * math.exp(-max(0, t - 3.35) * .7)); e2 = sv(2.0, 4.9, t); f.agua.default_value = 2.05; f.camera((-.10, -3.95 + .40 * e, 1.62), (.12 - .07 * e2, -1.30 - .62 * e + .26 * e2, .02), 25 + 5 * e + 17 * e2, 5.6, 5.6, .012, t, 10, math.pi * sv(2.2, 4.5, t)); f.luz((-2.6, -3.8, 3.4), (.0, .8, 1.2), 620)

if __name__ == "__main__":
    pasta, W, H, SP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); qs = [int(a) for a in sys.argv[5:]] if ":" not in sys.argv[5] else list(range(*[int(a) for a in sys.argv[5].split(":")]))[::-1 if "volta" in sys.argv else 1]; os.makedirs(pasta, exist_ok=True)
    F = Filme(); S = F.S; S.render.resolution_x, S.render.resolution_y = W, H; S.cycles.samples = SP; S.render.image_settings.file_format = "PNG"; S.render.image_settings.compression = 15
    for q in qs:
        p = f"{pasta}/{q:05d}.png"
        if os.path.exists(p): continue
        t = time.time(); F.poe(q / FPS); S.cycles.seed = q; S.cycles.samples = SP + (2 if 447 <= q < 800 else 0);   # ação: vizinhos ajudam menos no acúmulo
        S.render.filepath = p[:-4] + f"_t{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(S.render.filepath, p); print("Q", q, round(time.time() - t, 1), flush=True)
