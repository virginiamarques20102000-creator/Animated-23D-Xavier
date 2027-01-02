"""Pavio — filme. uso: python cena.py PASTA RES AMOSTRAS quadro[,quadro|a-b:passo]..."""
import sys, time; from base import *; import gente, mundo
FPS = 24
# (nome, início em s) — casado com as falas em som.py
CORTES = [("perto", 0), ("larga", 4.6), ("outros", 11.0), ("ela", 14.4), ("esconde", 19.2), ("corre", 24.0), ("porta", 28.2), ("escuro", 33.6), ("verdade", 38.8), ("olhos", 44.3)]; FIM = 49.2
P2 = math.pi / 2
def lim(x, a=0., b=1.): return max(a, min(b, x))
def su(x, a=0., b=1.): x = lim((x - a) / (b - a)); return x * x * (3 - 2 * x)
def mix(a, b, k): return a + (b - a) * k
def nz(t, k): return noise.noise(Vector((t, k * 7.3, 1.7)))

def monta():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    materiais(); G = {}; G["geral"] = mundo.mundo(); G["p"] = gente.Pavio(); G["b"] = gente.Bruxa()
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); C.collection.objects.link(cam); C.scene.camera = cam; G["cam"] = cam
    # os que esperam no escuro (só no fim)
    q = random.Random(3); G["vivos"] = []; G["abre"] = []
    for i, (x, y, z, h) in enumerate([(30.35, 2.75, 0, .62), (32.05, 2.2, 0, .55), (30.5, 1.25, 0, .42), (29.75, 2.3, 0, .8), (31.95, .8, 0, .5), (32.35, 2.75, 3.06, .5), (33.0, 2.75, 3.06, .62), (29.3, 3.0, 0, .6), (29.75, .5, 0, .6), (29.2, 1.5, 0, .5), (29.45, 3.4, 4.29, .4), (32.75, 1.5, 0, .7), (31.2, -.1, 0, .34), (28.7, 3.4, 4.29, .5)]):
        o = mundo.morto(x, y, h, 1); o.rotation_euler = (0, 0, (31.2 - x) * .16); o.location.z = z; G["vivos"].append(o); G["vivos"] += list(o.children)
        for sx in (-1, 1):
            e = massa([((0, 0, 0), (.026, .012, .032))], "olhinhos", .004, 1); e.parent = o; e.location = (sx * .06, -.165, h * .66); G["vivos"].append(e); G["abre"].append((e, 1.0 + i * .13 + q.uniform(0, .1)))
    C.view_layer.update()
    G["fixo"] = [(o, sum(((o.matrix_world @ Vector(c)) for c in o.bound_box), Vector()) / 8) for o in bpy.data.objects if o.type in ("MESH", "LIGHT") and not o.parent and o.dimensions.x < 12 and o.name.split(".")[0] in ("cx", "torno", "massa", "raio", "ceu", "lua", "Torus", "Sphere") and o not in (G["p"].fogo, G["p"].pav, *G["p"].boca[:1], *[x for e in G["p"].olhos for x in e[:2]]) and o not in G["vivos"]]
    return G

def camera(G, loc, alvo, lente, foco=None, f=2.8, tr=.012, t=0, giro=0):
    c = G["cam"]; loc = Vector(loc) + tr * Vector((nz(t * .7, 1), nz(t * .7, 2), nz(t * .7, 3))) * 3; alvo = Vector(alvo)
    c.location = loc; c.rotation_euler = ((alvo - loc).to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), giro)).to_euler(); d = c.data; d.lens = lente; d.sensor_fit = "VERTICAL"; d.sensor_height = 36
    d.dof.use_dof = foco is not None
    if foco is not None: d.dof.focus_distance = (Vector(foco) - loc).length; d.dof.aperture_fstop = f

def bruxa(G, t, loc, rot, dobra, cabeca=0., vira=0., clip="Idle_Loop", fase=None, resp=1.0):
    b = G["b"]; b.r.pose((clip, t * .22 if fase is None else fase, 1)); r = b.r; k = .03 * resp * math.sin(t * 2.6)
    for n, w in (("DEF-spine.001", .28), ("DEF-spine.002", .36), ("DEF-spine.003", .36)): r.gira(n, (1, 0, 0), dobra * w + k)
    r.gira("DEF-neck", (1, 0, 0), -.25); r.gira("DEF-neck", (0, 0, 1), vira * .3); r.o.location = (0, 0, 0); r.o.rotation_euler = (0, 0, rot); r.cabeca(cabeca - k * 2, vira, 1, .05 * nz(t, 8))
    # loc = onde fica a CABEÇA no mundo; o corpo vem junto (a saia some no chão quando ela se abaixa)
    r.o.location = Vector(loc) - r.o.matrix_world @ r.pb["DEF-head"].matrix.translation; C.view_layer.update(); return b

def pisca(t): return 0.05 if any(abs((t * 1.0) % 3.7 - k) < .06 for k in (1.3, 3.0)) else 1

def quadro(G, T):
    nome, t0 = [c for c in CORTES if c[1] <= T + 1e-6][-1]; t = T - t0; p, b = G["p"], G["b"]; der = lim(.04 + T / 33 * .86); ESC = 0; b_on = False; geral = 1.0; lua = 1.0
    cr = p.passos["Crouch_Fwd_Loop"] * p.E; jg = p.passos["Jog_Fwd_Loop"] * p.E
    if nome == "perto":  # rosto dele; algo enorme passa lá atrás
        p.r.pose(("Crouch_Idle_Loop", t * .3, .45), ("Idle_Loop", t * .4, .55)); p.r.cabeca(-.02 + .03 * math.sin(t * 3.3), .16 * nz(t * .5, 5) - .5 * su(t, 2.4, 3.0) + .35 * su(t, 4.0, 4.5), .92, .06 * nz(t, 6))
        top = p.poe(T, (2.75, -.2, 0), -.12, der, 1, pisca(t), 0, .15 + .5 * su(t, 2.4, 3))
        bx = mix(.5, 6.9, t / 4.6); bruxa(G, T, (bx, 1.9, 2.15), P2, .75, .25, -.45, "Walk_Formal_Loop", t * .55); b_on = True
        b.ik("L", (bx + 1.1, 1.0, 1.05 + .15 * math.sin(t * 3)), (0, -1, .6), (.7, 0, -.5), (0, 0, -1), .5); b.ik("R", (bx + .9, 2.6, 1.3), (0, 1, .6), (.5, 0, -.8), (0, 0, -1), .5)
        z = mix(3.05, 2.45, su(t, 0, 4.6)); camera(G, (2.55 - .15 * t / 4.6, -.2 - z, .78), (2.78, -.2, .92), 50, top - Vector((0, .1, .25)), 1.6, t=T)
    elif nome == "larga":
        d = .50 * t; x = 3.1 + d; p.r.pose(("Crouch_Fwd_Loop", d / cr, 1)); p.r.cabeca(.02 + .05 * math.sin(d / cr * 12.57), -.35 + .6 * nz(t * .6, 9), .9)
        p.poe(T, (x, -.1 + .1 * math.sin(t * .6), 0), P2, der, 1, pisca(t), .5, .1)
        camera(G, (x + .9 - .25 * t * .2, -mix(8.8, 6.6, su(t, 0, 6.4)), mix(2.3, 1.6, su(t, 0, 6.4))), (x + .45, .6, mix(2.4, 1.6, su(t, 0, 6.4))), 38, (x, 0, 1), 4, t=T)
    elif nome == "outros":
        d = .62 * t - .28 * max(0, t - 1.4); x = 8.35 + d; p.r.pose(("Crouch_Fwd_Loop", d / cr, .75), ("Walk_Loop", d / cr, .25)); p.r.cabeca(.10, -.35 + .85 * su(t, .3, .9) - 1.35 * su(t, 1.7, 2.3), .9)
        p.poe(T, (x, -.25, 0), P2, der, 1, pisca(t + 1), .4, .5)
        camera(G, (x + .35 + .1 * t, -5.2, .95), (x + .40, .5, .82), 46, (x, -.2, .7), 2.4, t=T)
    elif nome == "ela":
        a = su(t, 1.7, 2.6); d = .55 * min(t, 1.2) + 1.9 * max(0, t - 3.7); x = 12.9 + d; and_ = 1 - su(t, 1.0, 1.4); foge = su(t, 3.5, 3.9)
        p.r.pose(("Crouch_Fwd_Loop", d / cr, and_ * (1 - foge)), ("Crouch_Idle_Loop", t * .5, (1 - and_) * (1 - foge)), ("Jog_Fwd_Loop", d / jg, foge)); p.r.cabeca(-.35 * a * (1 - foge), mix(-.4, -2.0, a) * (1 - foge) - .2, .9)
        p.poe(T, (x, -.35, 0), P2, der, 1, 1, .4 + 1.6 * foge, a)
        s = su(t, .5, 3.2); bx = mix(9.6, 10.9, s); bruxa(G, T, (mix(10.9, 12.35, s), mix(1.8, 1.0, s), mix(4.0, 2.75, s)), 1.35, mix(.45, .95, s), mix(.2, .5, s), -.55 + .3 * math.sin(t * 1.4)); b_on = True
        g = su(t, 2.3, 3.7); b.ik("L", (mix(12.4, 13.35, g), mix(.7, .05, g), mix(2.7, .62, g) + .1 * math.sin(t * 5)), (0, -.3, 1), (.55, -.35, -.55), (0, 0, -1), .25 + .25 * math.sin(t * 4)); b.ik("R", (bx + 1.9, 2.4, 1.3), (0, .6, 1), (.6, 0, -.6), (0, 0, -1), .4)
        camera(G, (mix(13.1, 13.3, s) + .5 * foge, -8.4, 1.7), (12.75 + .5 * foge, .6, mix(1.6, 2.35, s)), 41, (13.2, .3, 1.2), 3.2, t=T)
    elif nome == "esconde":
        p.r.pose(("Crouch_Idle_Loop", t * .7, 1)); p.r.cabeca(-.12, mix(-1.35, .25, su(t, 1.7, 2.3)) + .02 * math.sin(t * 40), .9)
        p.poe(T, (16.62, .30, 0), .5, der, .8, pisca(t + .4) if t < 3 else 1, 0, .6 + .4 * su(t, 3, 3.6)); ESC = 1
        s = su(t, .2, 2.6); acha = su(t, 3.7, 3.95); bruxa(G, T, (15.25 + .12 * s + .15 * acha, mix(1.6, .95, s), mix(3.3, 1.95, s) - .15 * acha), 1.4, mix(.8, 1.12, s), mix(.5, .42, s) + .2 * acha, mix(-.55 + .4 * math.sin(t * 1.3), -.35, acha), resp=1.6); b_on = True
        q = su(t, .5, 1.6); w = su(t, 1.8, 3.2); bate = su(t, 4.15, 4.32); er = su(t, 3.7, 4.1) * (1 - bate)
        b.ik("L", (mix(15.0, 17.35, q) + .35 * w * math.sin(t * 2.2) * (1 - acha), mix(-.6, -1.15, q), .20 + .30 * abs(math.sin(t * 2.6)) * (1 - acha) * (1 - su(t, 3.3, 3.6)) + 1.25 * er), (-.35, -1, .7), (.95, .05, -.22 - .3 * er), (0, 0, -1), .15 + .35 * abs(math.sin(t * 5.2)) * (1 - acha))
        b.ik("R", (16.3, 1.0, 1.72), (0, .8, 1), (.8, -.3, -.3), (0, 0, -1), .35)
        ch = .10 * math.exp(-max(0, t - 4.3) * 9) * (t >= 4.3) * math.sin(t * 70); camera(G, (16.75, mix(-6.4, -5.6, su(t, 0, 4.2)), 1.05 + ch), (16.45, .3, 1.28 + ch), 42, (16.6, .1, .7), 2.8, t=T)
    elif nome == "corre":
        v = 2.75; x = 17.9 + v * t; p.r.pose(("Sprint_Loop", v * t / jg, .6), ("Jog_Fwd_Loop", v * t / jg, .4)); olh = su(t, 1.2, 1.6) * (1 - su(t, 2.2, 2.6)); p.r.cabeca(-.05 + .06 * math.sin(v * t / jg * 12.57), -.45 - 1.35 * olh, .85)
        p.poe(T, (x, -.3 + .25 * math.sin(t * 1.7), 0), P2, der, .85, 1, v, 1)
        bx = x - 4.7 + .7 * su(t, .5, 3.6); bruxa(G, T, (x - 1.95 + .35 * su(t, .5, 3.6), .75, 1.95 + .14 * math.sin(t * 5.9)), P2 + .10 * math.sin(t * 5.9), 1.12, .22, -.42 + .1 * math.sin(t * 5), resp=2); b_on = True
        per = 1.066; pas = v * per
        for k, of, y in (("L", 0, -.75), ("R", .5, 1.9)):
            ph = t / per + of; n = math.floor(ph); f = ph - n; h0 = 17.9 - 4.7 + 2.55 + (n - of) * pas + .6 * su(t, .5, 3.6); sw = su(f, .58, 1.0); b.ik(k, (h0 + pas * sw, y, .20 + 1.25 * math.sin(math.pi * sw)), (0, -.35 if k == "L" else .35, 1), (.9, 0, -.2 - .5 * math.sin(math.pi * sw)), (0, 0, -1), .2 + .6 * math.sin(math.pi * sw))
        imp = sum(.07 * math.exp(-8 * (((t / per + of) % 1) * per)) for of in (0, .5)) * math.sin(t * 60)
        camera(G, (x - .55 + .2 * math.sin(t), -7.4, 1.2 + imp), (x - .85, .4, 1.6 + imp), 40, (x, 0, .7), 3.5, tr=.03, t=T * 2, giro=.03 * math.sin(t * 2.9))
    elif nome == "porta":
        d = min(t, 1.05) * 2.7; par = su(t, .95, 1.2); vir = su(t, 1.75, 2.25); m = su(t, 2.9, 3.9); x = 28.5 + d * .95; y = .7 + 1.75 * su(t, 0, 1.05)
        p.r.pose(("Jog_Fwd_Loop", d / jg, 1 - par), ("Push_Loop", t * .5, par * (1 - vir)), ("Crouch_Idle_Loop", t * .8, vir)); p.r.cabeca(-.45 * par * (1 - vir) - .18 * vir * (1 - su(t, 3.9, 4.4)), -.25 * (1 - par) - .75 * vir * (1 - su(t, 3.7, 4.2)) + .03 * math.sin(t * 34) * vir, .9)
        ap = 1 - su(t, 4.95, 5.06); rr = mix(mix(P2 + .35, math.pi, par), 2 * math.pi - .75, vir); fecha = 1 - .95 * su(t, 4.2, 4.5)
        p.poe(T, (x, y, 0), rr, der, .8 * ap * (1 - .35 * su(t, 4.6, 4.9)), fecha, 2.5 * (1 - par) - (2.4 * su(t, 4.7, 4.95)), 1)
        s = su(t, 1.6, 4.9); bruxa(G, T, (mix(26.6, 29.95, s), 1.95, mix(3.4, 1.10, s)), P2 - .05, mix(.7, 1.12, s), mix(.3, .08, s), -.38 + .10 * math.sin(t * 1.7), resp=2); b_on = True
        b.ik("L", (mix(27.6, 30.2, su(t, 1.8, 3.0)), .55, .20 + .8 * math.sin(math.pi * su(t, 1.8, 3.0))), (0, -.4, 1), (.9, .1, -.2), (0, 0, -1), .25); b.ik("R", (mix(27.4, 30.3, su(t, 2.8, 4.0)), 3.0, .9 + .9 * math.sin(math.pi * su(t, 2.8, 4.0))), (0, .4, 1), (.9, 0, .15), (0, 0, -1), .3)
        lua = mix(1, .8, 1 - ap); k = su(t, 1.4, 4.9); camera(G, (mix(30.9, 31.0, k), mix(-6.8, -3.6, k), mix(1.9, 1.05, k)), (mix(30.6, 30.75, k), 2.0, mix(1.9, 1.05, k)), 42, (31.1, 2.2, .8), 2.8, t=T)
    elif nome == "escuro":
        p.r.pose(("Crouch_Idle_Loop", t * .25, 1)); p.r.cabeca(.08 * (1 - su(t, 2.6, 3)), -.15 - .5 * su(t, 2.7, 3.2), .92); p.poe(T, (31.19, 2.45, 0), -.75, der, 0, .06 if t < 2.9 else (1 if (t < 4.0 or t > 4.15) else .05), 0, .5 * su(t, 2.9, 3.2))
        s = su(t, 0, 1.3); v = su(t, 2.7, 5.1); ch = .05 * abs(math.sin(t * 6.5)) * (1 - v)
        bruxa(G, T, (mix(29.95, 30.22, s) - 3.8 * v, 1.95, 1.02 + ch + 1.6 * v), P2 - .05, 1.12 - .3 * v, .05 - ch * 2, -.35 + .12 * math.sin(t * 2.2), resp=2.4); b_on = True
        b.ik("L", (30.4 - 4 * v, .75, .20 + 1.0 * math.sin(math.pi * su(t, 2.8, 3.9))), (0, -.4, 1), (.9, .1, -.2), (0, 0, -1), .25); b.ik("R", (30.3 - 4 * v, 3.0, 1.1), (0, .4, 1), (.9, 0, .15), (0, 0, -1), .3)
        lua = 1.25; geral = 1.5; camera(G, (30.85, mix(-2.9, -1.6, su(t, 2.6, 5.2)), mix(1.0, .8, su(t, 2.6, 5.2))), (mix(30.62, 31.05, su(t, 2.6, 5.2)), 2.0, mix(1.12, .75, su(t, 2.6, 5.2))), 44, (31.0, 2.1, .9), 2.4, t=T)
    elif nome in ("verdade", "olhos"):
        tt = T - 38.8; k = su(tt, .2, 1.6); p.r.pose(("Crouch_Idle_Loop", tt * .3, 1 - k), ("Idle_Loop", tt * .3, k)); of = nome == "olhos"; w = su(t, 1.6, 2.3) if of else 0
        p.r.cabeca(-.03, .12 * nz(tt * .6, 4) - .6 * w, .92)
        p.poe(T, (31.19, 2.45 - .35 * k, 0), mix(-.75, -.05, k), der, 0, pisca(tt + .6), 0, .3 * w); lua = 1.25; geral = 1.6
        if not of: camera(G, (31.0, mix(-.75, -.35, su(t, 0, 5.5)), .72), (31.19, 2.1, .72), mix(60, 68, su(t, 0, 5.5)), (31.19, 1.95, .7), 1.8, t=T)
        else: e = su(t, .5, 3.9); camera(G, (31.0, mix(-.35, -6.3, e), mix(.72, 1.9, e)), (mix(31.19, 31.0, e), 2.1, mix(.72, 1.6, e)), mix(68, 40, e), (31.1, 2.0, .7), 4, t=T); geral = 1.6 + .5 * e
        for e_, q in G["abre"]: e_.scale = (1, 1, max(.02, su(t, q, q + .12) * (0.05 if 0 < (t - q - 1.3) < .1 else 1)) if of else .02); e_.hide_render = not of or t < q
    # visibilidade
    b.r.o.location.z -= 0 if b_on else 50
    for o in G["vivos"]:
        if o not in [e for e, _ in G["abre"]]: o.hide_render = nome != "olhos"
        elif nome != "olhos": o.hide_render = True
    cx = G["cam"].location.x; alc = 9 if nome in ("larga", "corre", "ela") else 7
    for o, c in G["fixo"]:
        lz = o.type == "LIGHT"; o.hide_render = abs(c.x - cx) > (6.5 if lz else alc)
        if lz: o.data.energy = 5200 * lua
        elif c.y < -3.3 and nome in ("escuro", "porta", "verdade", "olhos", "esconde", "ela"): o.hide_render = True
    a = G["geral"]; a.location = (cx - 3.5, -7, 8.5); a.rotation_euler = (Vector((cx, 1, .5)) - a.location).to_track_quat("-Z", "Y").to_euler(); a.data.energy = 520 * geral
    C.scene.world.node_tree.nodes["Background"].inputs[1].default_value = .16 * geral

def principal():
    pasta, res, am, quais = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; q = []
    for s in quais.split(","):
        if "-" in s: a, r = s.split("-"); z, st = (r.split(":") + ["1"])[:2]; q += list(range(int(a), int(z), int(st)))
        else: q.append(int(s))
    t0 = time.time(); G = monta(); print("montou", round(time.time() - t0, 1), "s", flush=True)
    S = C.scene; S.render.engine = "CYCLES"; y = S.cycles; y.samples = am; y.use_adaptive_sampling = True; y.adaptive_threshold = .06; y.use_denoising = True; y.denoiser = "OPENIMAGEDENOISE"; y.denoising_input_passes = "RGB_ALBEDO_NORMAL"; y.denoising_prefilter = "FAST"; y.denoising_quality = os.environ.get("DQ", "BALANCED")
    y.use_light_tree = False; y.max_bounces = 3; y.diffuse_bounces = 1; y.glossy_bounces = 2; y.transparent_max_bounces = 8; y.sample_clamp_indirect = 2; y.sample_clamp_direct = 8; y.caustics_reflective = False; y.caustics_refractive = False; y.seed = 5
    S.render.use_persistent_data = True; S.render.resolution_x = res; S.render.resolution_y = res * 16 // 9; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = .35; S.render.image_settings.file_format = "PNG"; S.render.image_settings.compression = 20
    n = int(os.environ.get("NT", 0));
    if n: S.render.threads_mode = "FIXED"; S.render.threads = n
    for i in q:
        f = f"{pasta}/{i:05d}.png"
        if os.path.exists(f): continue
        t0 = time.time(); 
        if quadro(G, i / FPS) is False: continue
        C.view_layer.update(); a = time.time(); S.render.filepath = f; bpy.ops.render.render(write_still=True); print("q", i, round(a - t0, 2), round(time.time() - a, 2), flush=True)
if __name__ == "__main__": principal()
