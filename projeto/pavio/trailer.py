"""PAVIO — trailer em terceira pessoa. uso igual ao cena.py. Boneco anda em +x; câmera atrás dele."""
import cena; from cena import *
CORTES = [("frio", 0), ("preto", 1.375), ("mem1", 1.625), ("mem2", 6.125), ("sombra", 9.0), ("preto", 12.375), ("sozinho", 12.625), ("corredor", 16.625), ("ela", 20.25), ("esconde", 23.75), ("corre1", 27.25), ("corre2", 29.25), ("f_mem", 31.0), ("f_mao", 31.25), ("f_rosto", 31.625), ("f_sopro", 32.0), ("f_chama", 32.625), ("preto", 33.375), ("fim", 36.25), ("preto", 40.25)]; FIM = 40.75
MEM = ("mem1", "mem2", "sombra", "f_mem"); XM = 20.2

def corte(T): return [c for c in CORTES if c[1] <= T + 1e-6][-1]

def irmaos(G):
    """Congela o Pavio em 3 poses e espalha cópias acesas (lembrança)."""
    p = G["p"]; p.feliz(True); partes = [o for o in p.r.o.children if o.type == "MESH" and o is not p.cabs[0]] + [x for e in p.olhos for x in e[:2]] + [p.boca[0], p.pav]; mods = []; q = random.Random(11)
    for clip, f, d in (("Idle_Loop", .1, .0), ("Idle_Talking_Loop", .35, .25), ("Idle_Loop", .6, .5)):
        p.r.pose((clip, f, 1)); p.r.cabeca(-.05, 0, .92); p.poe(1.0, (0, 0, 0), 0, d, 1); topo = p.topo.copy(); dg = C.evaluated_depsgraph_get(); bm = bmesh.new(); mats = []
        for o in partes:
            ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev); me.transform(o.matrix_world); m = o.data.materials[0]
            if m not in mats: mats.append(m)
            for pl in me.polygons: pl.material_index = mats.index(m)
            me.polygons.foreach_set("material_index", [mats.index(m)] * len(me.polygons)); bm.from_mesh(me); bpy.data.meshes.remove(me)
        a = bpy.data.meshes.new("irmao"); bm.to_mesh(a); bm.free(); a.polygons.foreach_set("use_smooth", [True] * len(a.polygons)); b = a.copy()
        for m in mats: a.materials.append(M["cera_viva"] if m.name.startswith("cera") else m); b.materials.append(M["cera_fria"] if m.name.startswith("cera") else m)
        mods.append((a, b, topo))
    G["irm"] = []
    L_ = [(21.5, -1.15, 0), (21.7, .95, 0), (22.5, -.35, 0), (22.7, -1.9, 0), (23.0, .75, 0), (23.6, -1.0, 0), (24.0, .1, 0), (24.6, -1.9, 0), (24.9, .9, 0), (25.6, -.6, 0), (26.3, .6, 0), (26.6, -1.7, 0), (22.6, 2.0, 2.53), (23.5, 2.2, 2.53), (24.4, 2.0, 2.53), (20.9, 1.9, 0), (20.7, -2.3, 0)]
    for i, (x, y, z) in enumerate(L_):
        a, b, topo = mods[i % 3]; e = q.uniform(.82, 1.12); o = bpy.data.objects.new("irmao", a); C.collection.objects.link(o); o.location = (x, y, z); o.scale = (e,) * 3
        r = math.atan2(-(y - q.uniform(-.8, .8)), 23.0 - x) + P2 if abs(23 - x) > .8 else q.uniform(0, 6)
        if i in (0, 1, 2, 4, 15): r = -P2 + q.uniform(-.5, .5)
        f = bpy.data.objects.new("fogo_i", p.fogo.data); C.collection.objects.link(f); f.visible_shadow = False
        l = None
        if i in (0, 1, 3, 5, 8, 10, 13): l = bpy.data.lights.new("li", "POINT"); l.color = (1, .55, .22); l.shadow_soft_size = .15; l = bpy.data.objects.new("li", l); C.collection.objects.link(l)
        G["irm"].append((o, f, l, r, topo * e, a, b, i))

def monta():
    G = cena.monta(); antes = set(bpy.data.objects)
    M["cera_viva"] = mat("cera_viva", surf((.50, .37, .24), (.68, .55, .39), (.78, .67, .50), nscale=3, rough=.42, bump=.10, glow=.55, coords="Object"))
    # parede da frente e parede do fim, com a porta e a luz do outro lado
    R.seed(77); x = -3.0
    while x < 35: w = R.uniform(.55, .85); caixa((x + w / 2, -4.55, 4.6), (w - .012, .12, 9.3), "parede", .012, torto=.012, cuts=6); x += w
    y = -4.6
    while y < 3.7:
        w = R.uniform(.5, .8); c = y + w / 2
        if abs(c + .1) < 1.75: caixa((34.7, c, 7.4), (.12, w - .012, 3.9), "parede", .012)
        else: caixa((34.7, c, 4.6), (.12, w - .012, 9.3), "parede", .012, torto=.01, cuts=4)
        y += w
    for i in range(6): caixa((34.72, -1.35 + i * .5, 2.60), (.14, .494, 5.14), "madeira", .015, torto=.01, cuts=5)
    for z in (.9, 4.2): caixa((34.6, -.1, z), (.06, 2.9, .26), "ferro", .02)
    for s in (-1, 1): caixa((34.6, -.1 + s * 1.78, 2.8), (.34, .3, 5.6), "madeira", .04, torto=.02, cuts=5)
    caixa((34.6, -.1, 5.55), (.36, 3.9, .34), "madeira", .04)
    o = caixa((34.95, -.1, 2.7), (.05, 3.4, 5.4), M["luz_porta"], 0); o.name = "luzp"
    a = bpy.data.lights.new("porta", "AREA"); a.shape = "RECTANGLE"; a.size = 3.2; a.size_y = .5; a.color = (1, .80, .55); ao = bpy.data.objects.new("porta", a); C.collection.objects.link(ao); ao.location = (34.4, -.1, .35); ao.rotation_euler = (0, math.radians(82), 0); G["porta"] = ao
    G["fixo"] += [(o, Vector((34.6, o.location.y, 3)) if o.location.x > 34 else o.location.copy()) for o in set(bpy.data.objects) - antes if o.type == "MESH"]
    # os do escuro: agora na frente dele, olhando para ele (-x)
    q = random.Random(5); G["vivos"] = []; G["abre"] = []
    for o in [o for o in bpy.data.objects if o.name.startswith("massa") and any(c.active_material and c.active_material.name == "olhinhos" for c in o.children if c.type == "MESH")]:
        for c in list(o.children): bpy.data.objects.remove(c)
        bpy.data.objects.remove(o)
    pos = [(28.3, -.75, 0, .5), (28.8, .8, 0, .62), (29.6, -1.6, 0, .75), (30.0, .1, 0, .55), (30.6, 1.5, 0, .8), (31.0, -.8, 0, .7), (31.6, .6, 0, .6), (31.9, -2.2, 0, .85), (32.6, -.2, 0, .8), (32.4, 1.9, 0, .7), (33.2, .9, 0, .9), (33.4, -1.3, 0, .8), (32.4, 2.75, 3.06, .6), (33.0, 2.75, 3.06, .5), (28.75, 3.4, 4.29, .45), (29.4, 3.4, 4.29, .5), (27.7, 1.7, 0, .5), (27.6, -1.9, 0, .55)]
    for i, (x, y, z, h) in enumerate(pos):
        o = mundo.morto(x, y, h, 1.15); o.location.z = z; o.rotation_euler = (0, 0, -P2 - (y + .3) * .16); G["vivos"] += [o] + list(o.children)
        for sx in (-1, 1):
            e = massa([((0, 0, 0), (.026, .012, .032))], "olhinhos", .004, 1); e.parent = o; e.location = (sx * .06, -.165, h * .66); G["vivos"].append(e); G["abre"].append((e, 1.75 + max(0, x - 27.6) * .26 * (1 if i % 2 else .82) + q.uniform(0, .1)))
    G["fixo"] = [(o, c) for o, c in G["fixo"] if o.name in bpy.data.objects and o not in G["vivos"] and o not in [x[0] for x in G["p"].bocas]]
    # a câmera vê escuridão, não a luz do mundo
    nt = C.scene.world.node_tree; N = nt.nodes.new; L = nt.links.new; bg = nt.nodes["Background"]; b2 = N("ShaderNodeBackground"); lp = N("ShaderNodeLightPath"); mx = N("ShaderNodeMixShader")
    L(lp.outputs["Is Camera Ray"], mx.inputs[0]); L(bg.outputs[0], mx.inputs[1]); L(b2.outputs[0], mx.inputs[2]); L(mx.outputs[0], nt.nodes["World Output"].inputs[0]); G["ceu_cam"] = b2
    irmaos(G); return G

def seg(G, T, k, tras=2.35, alto=1.28, lado=-.38, frente=3.2, mira=1.05, lente=30, foco=None, f=4, tr=.02, giro=0):
    """Câmera de terceira pessoa, na mão, atrás do ombro."""
    k = Vector(k); camera(G, (k.x - tras, k.y + lado, alto), (k.x + frente, k.y + lado * .25, mira), lente, foco or (k.x, k.y, .7), f, tr, T, giro)

def quadro(G, T):
    nome, t0 = corte(T); mem = nome in MEM
    if mem:  # lembrança em 12 qps, como filme antigo (montar repete os quadros)
        if round(T * 24) % 2: return False
    G["p"].feliz(nome in ("mem1", "mem2", "f_mem"))
    t = max(0, T - t0); p, b = G["p"], G["b"]; cr = p.passos["Crouch_Fwd_Loop"] * p.E; jg = p.passos["Jog_Fwd_Loop"] * p.E; wk = p.passos["Walk_Loop"] * p.E
    der = 0 if mem else lim(.25 + (T - 12.5) / 21 * .6, .25, .85); on = False; geral = 1.0; lua = 1.0; porta = 1.0; olha = 1; quente = 1 if mem else 0; vivo = 1.0; sorri = 0; apaga = None; CX = None
    if nome == "frio":
        k = (26.0, 0, 0); p.r.pose(("Crouch_Idle_Loop", t * .7, 1)); p.r.cabeca(-.45, .03 * math.sin(t * 40), .92); p.poe(T, k, P2, .6, .9, 1, .3 * math.sin(t * 9), 1)
        s = su(t, 0, 1.5); bruxa(G, T, (mix(29.1, 28.15, s), .1, mix(2.6, 2.05, s)), -P2, 1.1, mix(.35, .12, s), .10 * math.sin(t * 3), resp=2.5); on = True
        b.ik("L", (27.5, -1.35, .2), (.2, -.6, 1), (-.9, .25, -.2), (0, 0, -1), .3); b.ik("R", (27.2, 1.4, .2), (.2, .6, 1), (-.9, -.2, -.2), (0, 0, -1), .25)
        seg(G, T, k, 2.2 - .25 * s, 1.0, -.42, 3, 1.35, 30, f=5); porta = .3; geral = 1.15
    elif nome in ("mem1", "f_mem"):
        if nome == "f_mem": t += 1.5
        d = .55 * t; k = (XM - 1.0 + d * .8, -.15, 0); p.r.pose(("Walk_Loop", d * .8 / wk, 1)); p.r.cabeca(-.08 + .04 * math.sin(t * 5), .35 * math.sin(t * 1.1), .92); p.poe(T, k, P2, der, 1, 1, .4)
        seg(G, T, k, 2.3, 1.45, -.45, 3.4, 1.0, 28, f=5, tr=.03)
    elif nome == "mem2":
        k = (XM + .6, -.1, 0); p.r.pose(("Idle_Talking_Loop", t * .3, 1)); p.r.cabeca(-.06 + .05 * math.sin(t * 4), .30 * math.sin(t * 1.7), .92, .10 * math.sin(t * 2.3)); p.poe(T, k, -P2 + .25, der, 1, pisca(t + .6), .2 * math.sin(t * 2)); sorri = 1
        camera(G, (k[0] - 1.9 + .12 * t, -.62, 1.02), (k[0] + .2, .02, .80), 40, (k[0] - .1, -.1, .9), 1.8, .03, T); CX = 1
    elif nome == "sombra":
        k = (XM + .2, -.15, 0); m = su(t, 1.3, 1.7); p.r.pose(("Idle_Loop", t * .3, 1 - m), ("Crouch_Idle_Loop", t * .5, m)); p.r.cabeca(-.30 * m, .05 * math.sin(t * 30) * m, .92); p.poe(T, k, P2, der, 1, 1, .5 * m)
        s = su(t, 0, 3.4); bruxa(G, T, (mix(30.2, 26.9, s), .2, mix(4.1, 3.4, s)), -P2, mix(.45, .85, s), .35, .15 * math.sin(t * 1.5), "Walk_Formal_Loop", t * .5); on = True
        b.ik("L", (mix(28.4, 24.6, s), -1.3, 1.7 + .3 * math.sin(t * 4)), (.2, -.7, .7), (-.7, 0, -.6), (0, 0, -1), .4); b.ik("R", (mix(28.6, 24.9, s), 1.5, 1.8 + .3 * math.cos(t * 4)), (.2, .7, .7), (-.7, 0, -.6), (0, 0, -1), .4)
        apaga = lambda x: .4 + (26.8 - x) * .43; seg(G, T, k, 2.3 - .3 * su(t, 1, 4), 1.35, -.42, 3.4, mix(1.1, 1.45, s), 28, f=5, tr=.03); quente = 1 - su(t, 1.0, 3.6)
    elif nome == "sozinho":
        d = .50 * t; k = (6.9 + d, -.15 + .08 * math.sin(t), 0); p.r.pose(("Crouch_Fwd_Loop", d / cr, .6), ("Walk_Loop", d / cr, .4)); p.r.cabeca(.05, mix(.5, -.5, su(t, 1.6, 3.0)) * su(t, .3, 1), .92); p.poe(T, k, P2, der, 1, pisca(t), .4, .2)
        seg(G, T, k, 2.15, 1.15, -.40, 3, .85, 29, f=4)
    elif nome == "corredor":
        d = .46 * t; k = (24.3 + d, .05 * math.sin(t), 0); p.r.pose(("Crouch_Fwd_Loop", d / cr, 1)); p.r.cabeca(-.05 + .04 * math.sin(d / cr * 12.57), .35 * nz(t * .7, 4), .92); p.poe(T, k, P2, der, 1, 1, .4, .1)
        seg(G, T, k, mix(3.2, 2.4, su(t, 0, 3.6)), mix(1.8, 1.3, su(t, 0, 3.6)), -.35, 4, 1.25, 30, f=6); porta = 1.5
    elif nome == "ela":
        d = .5 * min(t, .8); m = su(t, .7, 1.0); k = (10.7 + d - .35 * su(t, 2.7, 3.3), -.35, 0); p.r.pose(("Crouch_Fwd_Loop", d / cr, 1 - m), ("Crouch_Idle_Loop", t * .6, m)); p.r.cabeca(-.55 * su(t, 1.2, 2.2), .02 * math.sin(t * 38) * m, .92); p.poe(T, k, P2, der, 1, 1, .4 * (1 - m), m)
        s = su(t, .6, 3.0); bruxa(G, T, (mix(14.7, 13.7, s), mix(.5, .0, s), mix(3.95, 2.35, s)), -P2, mix(.5, 1.12, s), mix(.6, .15, s), .22 * math.sin(t * 1.9), resp=2); on = True
        h = su(t, .1, .55); b.ik("R", (12.75, .95, mix(3.2, .2, h)), (.2, .6, 1), (-.9, -.1, -.25), (0, 0, -1), .25 + .3 * math.sin(t * 5) ** 2); h = su(t, 1.7, 2.5); b.ik("L", (mix(13.6, 12.35, h), -1.35, mix(2.8, .2, h) + .5 * math.sin(math.pi * h)), (.2, -.6, 1), (-.9, .15, -.25), (0, 0, -1), .25)
        ch = .06 * sum(math.exp(-(t - q) * 9) * math.sin(t * 65) for q in (.55, 2.5) if t >= q); seg(G, T, k, 2.3, 1.1 + ch, -.42, 3, mix(1.0, 1.55, s) + ch, 29, f=5)
    elif nome == "esconde":
        k = (16.45, .22, 0); p.r.pose(("Crouch_Idle_Loop", t * .8, 1)); p.r.cabeca(.02, mix(.1, -.35, su(t, 1.5, 2)) + .025 * math.sin(t * 42), .92); p.poe(T, k, P2, der, .8, 1, 0, .8)
        s = su(t, .1, 1.7); ac = su(t, 2.75, 2.95); bruxa(G, T, (mix(19.2, 18.55, s) - .25 * ac, .35, mix(2.6, 1.12, s)), -P2, 1.15, .05, mix(.35 * math.sin(t * 1.5), 0, ac), resp=2.4); on = True
        bt = su(t, 3.15, 3.30); er = su(t, 2.8, 3.1) * (1 - bt); w = su(t, .5, 1.3); b.ik("L", (mix(18.4, 17.55, w) - .35 * bt, -.75 + .5 * math.sin(t * 1.9) * (1 - ac), .20 + .22 * abs(math.sin(t * 3)) * (1 - ac) + 1.0 * er), (.2, -.7, 1), (-.9, .2, -.25), (0, 0, -1), .2 + .35 * abs(math.sin(t * 5.2)) * (1 - ac)); b.ik("R", (17.9, 1.6, .2), (.2, .6, 1), (-.9, -.1, -.2), (0, 0, -1), .3)
        ch = .08 * (t >= 3.28) * math.exp(-max(0, t - 3.28) * 7) * math.sin(t * 70); seg(G, T, k, 1.95, .78 + ch, -.30, 2.5, .92 + ch, 27, f=5, tr=.012)
    elif nome in ("corre1", "corre2"):
        v = 3.0; um = nome == "corre1"; x = (5.0 if um else 21.0) + v * t; k = (x, -.55 + .2 * math.sin(t * 2.3), 0); p.r.pose(("Sprint_Loop", v * t / jg, .6), ("Jog_Fwd_Loop", v * t / jg, .4)); p.r.cabeca(-.04 + .06 * math.sin(v * t / jg * 12.57), (.9 * su(t, .9, 1.1) * (1 - su(t, 1.5, 1.8)) if um else .15 * math.sin(t * 7)), .88); p.poe(T, k, P2, der, .9, 1, v, 1)
        hx, hz, vx = (x - 3.0, 2.7, -.2) if um else (x - mix(2.7, 2.0, su(t, 0, 2.6)), 2.0, 0); bruxa(G, T, (hx, k[1] + .1 * math.sin(t * 5.9), hz + .12 * math.sin(t * 11.8)), P2 + .1 * math.sin(t * 5.9), 1.1, .18, .1 * math.sin(t * 5), resp=2); on = True
        per = .84; pas = v * per; imp = 0
        for q, of, y in (("L", 0, 1.15), ("R", .5, -1.15)):
            ph = t / per + of; n = math.floor(ph); f = ph - n; sw = su(f, .50, 1.0); h0 = x - v * t + (.55 if um else -.05) + (n - of) * pas; b.ik(q, (h0 + pas * sw, k[1] + y, .2 + 1.3 * math.sin(math.pi * sw)), (0, .5 if q == "L" else -.5, 1), (.9, 0, -.2 - .5 * math.sin(math.pi * sw)), (0, 0, -1), .2 + .6 * math.sin(math.pi * sw)); imp += .05 * math.exp(-8 * f * per)
        imp *= math.sin(t * 60)
        if um: seg(G, T * 2, k, 2.25, 1.15 + imp, -.30 + .15 * math.sin(t * 2), 3.5, .95 + imp, 26, f=6, tr=.035, giro=.04 * math.sin(t * 3))
        else: camera(G, (x + 2.15, k[1] - .55, .50 + imp), (x - 1.5, k[1] + .1, 1.22 + imp), 27, (x, k[1], .7), 4, .035, T * 2, .04 * math.sin(t * 3)); olha = -1
    elif nome == "f_mao":
        k = (26.0, 0, 0); p.r.pose(("Crouch_Idle_Loop", t, 1)); p.r.cabeca(-.5, 0, .92); p.poe(T, k, P2, der, .9, 1, 0, 1); bruxa(G, T, (28.4, .1, 2.9), -P2, 1.0, .3, 0); on = True; h = su(t, 0, .5)
        b.ik("L", (mix(27.6, 26.75, h), -.15, mix(1.9, 1.15, h)), (.2, -.7, .7), (-.95, .1, -.15), (0, 0, -1), mix(.0, .7, h)); b.ik("R", (27.2, 1.4, .2), (.2, .6, 1), (-.9, -.2, -.2), (0, 0, -1), .3); seg(G, T, k, 2.1, 1.0, -.4, 3, 1.35, 30, f=5)
    elif nome == "f_rosto":
        k = (26.0, 0, 0); p.r.pose(("Crouch_Idle_Loop", t, 1)); p.r.cabeca(-.12, .03 * math.sin(t * 45), .95); p.poe(T, k, P2, der, 1, 1, .8 * math.sin(t * 9), 1); camera(G, (27.45 - .2 * t, -.15, .80), (26.0, .02, .80), 46, (26.15, 0, .8), 2, .02, T); olha = -1
    elif nome == "f_sopro":
        k = (26.0, 0, 0); p.r.pose(("Crouch_Idle_Loop", t, 1)); p.poe(T, k, P2, der, .9, 1, -1.5 * su(t, .3, .6), 1); s = su(t, 0, .6); bruxa(G, T, (27.45 - .12 * s, .05, 1.10), -P2, 1.15, -.02, 0, resp=.5); on = True
        b.ik("L", (26.6, -1.4, .2), (.2, -.6, 1), (-.9, .2, -.2), (0, 0, -1), .3); b.ik("R", (26.6, 1.4, .2), (.2, .6, 1), (-.9, -.2, -.2), (0, 0, -1), .3); camera(G, (25.55, -.75, 1.20), (26.78, .02, 1.24), 34 + 5 * s, (26.9, 0, 1.2), 3, .02, T)
    elif nome == "f_chama":
        k = (26.0, 0, 0); p.r.pose(("Crouch_Idle_Loop", .2, 1)); p.r.cabeca(.05, 0, .95); vivo = 1 - su(t, .30, .42); p.poe(T, k, P2, der, vivo * (1 - .4 * su(t, .1, .3)), .1, -2.8 * su(t, .02, .18), 1); camera(G, (25.2, -1.05, 1.0), (26.05, 0, .88), 58, (26, 0, .9), 2, .015, T); geral = .8
    elif nome == "fim":
        k = (25.9, -.1, 0); m = su(t, .3, 1.6); p.r.pose(("Crouch_Idle_Loop", t * .3, 1 - m), ("Idle_Loop", t * .3, m)); p.r.cabeca(.15 * (1 - m) - .03, .45 * math.sin(su(t, 1.7, 4.2) * 6.28), .92); p.poe(T, k, P2, .85, 0, 1, 0, 0); e = su(t, .8, 4.0)
        seg(G, T, k, mix(1.75, 3.1, e), mix(1.0, 1.65, e), -.42, 3.6, mix(.95, 1.1, e), 30, f=7); geral = 1.0; porta = .35; vivo = 0
    if nome == "preto": return False
    if not on: b.r.o.location.z -= 50
    # irmãos acesos só na lembrança
    for o, f, l, r, topo, viva, fria, i in G["irm"]:
        vis = mem; o.hide_render = not vis; f.hide_render = True
        if l: l.data.energy = 0; l.hide_render = True
        if not vis: continue
        ac = 1 if apaga is None or t < apaga(o.location.x) + (.12 * (i % 3)) else 0; o.data = viva if ac else fria; o.rotation_euler = (.03 * math.sin(T * 2 + i), .04 * math.sin(T * 1.6 + i * 2), r + .15 * math.sin(T * .9 + i)); o.hide_render = nome == "mem2" and o.location.x < XM + .9
        if ac and not o.hide_render:
            q = o.matrix_basis.copy() if False else Matrix.LocRotScale(o.location, o.rotation_euler, None); fl = 1 + .25 * nz(T * 7, i); f.hide_render = False
            f.matrix_world = Matrix.Translation(q @ topo) @ Matrix(((1, 0, .25 * nz(T * 3, i + 40), 0), (0, 1, 0, 0), (0, 0, fl, 0), (0, 0, 0, 1))) @ Matrix.Scale(.8, 4)
            if l: l.location = q @ topo + Vector((0, 0, .1)); l.data.energy = 48 * fl; l.hide_render = False
    for o in G["vivos"]: o.hide_render = nome != "fim"
    if nome == "fim":
        for e_, q in G["abre"]: e_.scale = (1, 1, max(.02, su(t, q, q + .12))); e_.hide_render = t < q
    cam = G["cam"].location; cx = cam.x
    for o, c in G["fixo"]:
        dx = (c.x - cx) * olha; lz = o.type == "LIGHT"; o.hide_render = dx < (-4 if lz else -2.2) or dx > (11 if lz else 22)
        if lz: o.data.energy = 5200 * lua * (1 - .75 * quente)
        if o.active_material and o.active_material.name == "silhueta": o.hide_render = True
        if o.name.startswith("raio") and quente > .5: o.hide_render = True
    # luzes de apoio: contorno que separa ele do fundo; mundo azul no presente, âmbar na lembrança
    K = p.r.o.location; e = p.enche; e.location = Vector((cx, cam.y, 0)).lerp(K, .35) + Vector((0, -.9, 1.9)); e.rotation_euler = (K + Vector((0, 0, .5)) - e.location).to_track_quat("-Z", "Y").to_euler(); e.data.energy = (7 if vivo > .3 else 16) * (1.4 if mem else 1)
    a = G["geral"]; a.location = (cx + 1.0 * olha, -3.2, 8.2); a.rotation_euler = (Vector((cx + 6 * olha, .5, .5)) - a.location).to_track_quat("-Z", "Y").to_euler(); a.data.energy = 430 * geral * (1 - .3 * quente); f_ = quente
    a.data.color = [mix(u, v, f_) for u, v in zip((.52, .56, .95), (1, .66, .34))]; bg = C.scene.world.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*[mix(u, v, f_) for u, v in zip((.23, .27, .52), (.62, .38, .19))], 1); bg.inputs[1].default_value = .16 * geral
    G["porta"].data.energy = 130 * porta * (1 - .7 * quente); M["luz_porta"].node_tree.nodes["E"].inputs[1].default_value = 2.2 * porta
    G["ceu_cam"].inputs[0].default_value = (*[mix(u, v, f_) for u, v in zip((.0075, .008, .0165), (.030, .015, .0065))], 1)
    for m in FOGS: m.inputs[0].default_value = (*[mix(u, v, f_) for u, v in zip(FOG, (.060, .030, .013))], 1)
    M["cera_viva"].node_tree.nodes["CERA"].inputs["Emission Strength"].default_value = .55
    return True
FOGS = []
_mt = cena.materiais
def materiais():
    _mt(); M["luz_porta"] = mat("luz_porta", emis((1, .82, .58), 5), fog=0); FOGS[:] = [n for m in M.values() for n in m.node_tree.nodes if n.name.startswith("FOG")]
cena.materiais = materiais
if __name__ == "__main__":
    _m = monta
    cena_monta = cena.monta
    import types
    # reaproveita o laço de render do cena.py
    src = cena.principal; g = src.__globals__; g["quadro"] = quadro
    orig = cena.monta; feito = []
    def m2():
        g["monta"] = orig; G = _m(); FOGS[:] = [n for m in M.values() for n in m.node_tree.nodes if n.name.startswith("FOG")]; return G
    g["monta"] = m2; src()
