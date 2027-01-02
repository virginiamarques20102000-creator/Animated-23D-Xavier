"""regra1.py PASTA LARG ALT AMOSTRAS quadros... — "Regra 1: não olhe para o céu". Cada cena dura o que a frase dura; os gestos caem nas palavras."""
from filme import *
from zumbi import VIVOS, veste_capa, em_pe
#        nome      início  fim   | a fala começa em (dentro da cena)
CENAS1 = [("irma", 0, 5.6, .5), ("casa", 5.6, 12.2, .6), ("luz", 12.2, 17.6, .6), ("rua", 17.6, 24.0, .6), ("reflexo", 24.0, 31.2, .5), ("gritei", 31.2, 36.0, .5), ("sorriso", 36.0, 45.2, .6), ("pes", 45.2, 50.2, .6), ("hoje", 50.2, 56.2, .7), ("chama", 56.2, 64.2, .5), ("perto", 64.2, 70.6, .6)]
FIM1 = 70.0
VERDE = ("grass", "weed", "fern", "peri", "gaz", "shrub", "bark", "dry", "hera")
class Regra1(Filme):
    def elenco(f):
        f.V = [Zumbi(**e) for e in VIVOS]; f.irma, f.ele = f.V[:2]
        for z in (f.irma, f.ele): veste_capa(z, f.s.jaq)
        f.irma.r.o.scale = (.94,) * 3; carrega_ual2(); f.Z = f.V; f.X = [f.V[2 + i % 5].copia() for i in range(10)]; f.passo_z = 1
        for z in f.X: z.vivo = True
        f.brilho = {z.nome: bpy.data.materials["olho_" + z.nome].node_tree.nodes["acende"].outputs[0] for z in f.V}
    def prepara(f):
        """Dia comum x céu errado: um botão (0 a 1) para céu, névoa e sol; o mato e as barreiras só existem depois."""
        nt = f.S.world.node_tree; N = nt.nodes.new; L = nt.links.new; bg = nt.nodes["Background"]; velho = bg.inputs[0].links[0].from_socket; tc = next(n for n in nt.nodes if n.type == "TEX_COORD"); env = next(n for n in nt.nodes if n.type == "TEX_ENVIRONMENT")
        s = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], s.inputs[0]); r = N("ShaderNodeValToRGB"); cr = r.color_ramp; cr.elements[0].color = (.72, .80, .90, 1); cr.elements[1].color = (.05, .16, .42, 1); x = cr.elements.new(.25); x.color = (.22, .42, .72, 1); L(s.outputs[2], r.inputs[0])
        no = N("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 3.2; no.inputs["Detail"].default_value = 9; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 2.6); L(tc.outputs["Generated"], mp.inputs[0]); L(mp.outputs[0], no.inputs[0]); mr = N("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .50; mr.inputs[2].default_value = .70; mr.inputs[4].default_value = .85; L(no.outputs[0], mr.inputs[0])
        nu = N("ShaderNodeMix"); nu.data_type = "RGBA"; L(mr.outputs[0], nu.inputs[0]); L(r.outputs[0], nu.inputs[6]); nu.inputs[7].default_value = (.95, .95, .98, 1); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(nu.outputs[2], mx.inputs[6]); L(velho, mx.inputs[7]); L(mx.outputs[2], bg.inputs[0]); f.k_ceu = mx.inputs[0]
        g = bpy.data.node_groups["NEVOA"]; em = next(n for n in g.nodes if n.type == "EMISSION"); de = em.inputs[0].links[0].from_socket; m2 = g.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.inputs[6].default_value = (.55, .66, .82, 1); g.links.new(de, m2.inputs[7]); g.links.new(m2.outputs[2], em.inputs[0]); f.k_nev = m2.inputs[0]
        f.sol = bpy.data.objects["sol"]; f.verde = [o for o in bpy.data.objects if o.type == "MESH" and any(o.name.startswith(k) or k in o.name[:14] for k in VERDE)]; f.velharia = [o for o in bpy.data.objects if any(k in o.name for k in ("barrier", "trash", "tyre", "suitcase", "cardboard"))]; f.lampadas = [o for o in bpy.data.objects if o.name.startswith("luzceu")]; print("mato", len(f.verde), "velharia", len(f.velharia), "luzes", len(f.lampadas)); f.antigo = None
        mg = bpy.data.materials["gota"]; f.mgota = mg.node_tree.nodes["Principled BSDF"]; f.mgota.inputs["Base Color"].default_value = (.75, .8, .9, 1); f.mgota.inputs["Transmission Weight"].default_value = .8; f.mgota.inputs["Roughness"].default_value = .02
    def dia(f, k, abandono):
        f.k_ceu.default_value = f.k_nev.default_value = k; f.sol.data.color = [a + (b - a) * k for a, b in zip((1, .90, .76), (1, .52, .34))]; f.sol.data.energy = 4.2 + .8 * k; f.reb.data.color = [a + (b - a) * k for a, b in zip((1, .96, .9), (1, .80, .88))]
        for o in f.lampadas: o.hide_render = k < .5
        if f.antigo != abandono:
            f.antigo = abandono; G = random.Random(2)
            for o in f.verde: o.hide_render = not abandono and G.random() > .10
            for o in f.velharia: o.hide_render = not abandono
    def sobrevivente(f, on):
        for o in [f.s.jaq, f.s.calca] + f.s.pecas: o.hide_render = not on
        for o in f.gun.children: o.hide_render = not on
    def pessoa(f, z, pos, rz=0.0, x=0.0, cab=0.0, vira=0.0, andar=None, solta=0.0):
        """Uma pessoa viva: parada (x = tempo) ou andando (andar = fase); cab < 0 levanta a cabeça; solta = corpo mole, flutuando."""
        r = z.r
        if andar is not None: r.pose(("Walk_Loop", andar, 1))
        else: em_pe(z, x)
        if solta:
            for k, q in (("L", 1), ("R", -1)): r.gira("DEF-upper_arm." + k, (0, 1, 0), -.62 * solta * q); r.gira("DEF-thigh." + k, (1, 0, 0), (.10 + .22 * (q > 0)) * solta); r.gira("DEF-shin." + k, (1, 0, 0), .30 * solta); r.gira("DEF-foot." + k, (1, 0, 0), .55 * solta)
        r.gira("DEF-spine.003", (1, 0, 0), cab * .22); r.gira("DEF-neck", (1, 0, 0), cab * .38); r.gira("DEF-head", (1, 0, 0), cab * .55)
        if vira: r.gira("DEF-neck", (0, 0, 1), vira * .4); r.gira("DEF-head", (0, 0, 1), vira * .6)
        r.o.location = pos; r.o.rotation_euler.z = rz; f.usa.add(id(z)); return z
    def multidao(f, t, quando, sobe=None, fora=()):
        """A rua: cada um levanta a cabeça no seu instante."""
        for i, (x, y, rz) in enumerate(((-1.9, 3.6, .5), (1.7, 5.2, -.4), (-.5, 7.4, .2), (2.7, 8.6, -.7), (-2.8, 9.4, .9), (.9, 10.8, .1), (-1.5, 12.6, 2.9), (2.0, 14.0, 3.3), (.0, 16.0, 3.0), (-2.6, 17.5, .3))):
            if i in fora: continue
            w = sv(quando[i], quando[i] + .8, t); al = 0; so = 0
            if sobe: q = max(0, t - sobe[i]); al = .16 * q * q if q < 2 else .64 + .64 * (q - 2); so = sv(0, 1.4, q)
            f.pessoa(f.X[i], (x, y, al), rz + .15 * al, t * .35 + i * .17, -1.15 * w + .12 * (1 - w), .2 * math.sin(i * 2) * (1 - w), None, so)
    def poe(f, T):
        nome, t0, t1, fala = next((c for c in CENAS1 if c[1] <= T < c[2]), CENAS1[-1]); t = T - t0; f.usa = set(); f.agua.default_value = 1.62; f.onda.inputs["W"].default_value = T * .55; f.pisada((0, 0), -1, 0); f.disp = -1
        for o in f.gotas: o.hide_render = True
        for o, p, r, v in f.flut: o.location = p + Vector((0, 0, v * T * .5)); o.rotation_euler = (r[0] + .25 * math.sin(T * .5 + v * 9), r[1], r[2] + T * .12); o.hide_render = True
        for k in f.brilho.values(): k.default_value = 0
        f.irma.cara(sorriso=0, espanto=0, pisca=0); f.vw = 1.25; f.sobrevivente(False); getattr(f, "r_" + nome)(t, t1 - t0, t - fala, T)
        for z in f.V + f.X:
            h = id(z) not in f.usa
            for o in z.obs: o.hide_render = h
        bpy.context.view_layer.update(); f.gun.matrix_world = f.s.r.o.matrix_world @ f.s.r.pb["DEF-hand.R"].matrix @ f.gun_rel; bpy.context.view_layer.update(); f.disparo(-1)
    def flutua(f, on=True, k=1.0):
        for o, *_ in f.flut: o.hide_render = not on
    # --- cenas (t = tempo da cena, u = tempo da fala)
    def r_irma(f, t, D, u, T):
        f.dia(1, False); w = sv(.35, 1.5, u); f.pessoa(f.irma, (.15, 6.2, 0), math.pi + .22, t * .4, .28 - 1.45 * w); e = sv(0, D, t)
        for i, (x, y, rz) in enumerate(((-2.2, 12, 3), (1.9, 14, 3.3), (-.8, 17, 3.1), (2.9, 19, 2.9))): f.pessoa(f.X[i], (x, y, 0), rz, t * .3 + i * .2, -1.1)
        f.camera((-.75 + .45 * e, 3.9 + .75 * e, 1.05 + .12 * e), (.15, 6.2, 1.38 + .16 * e), 36, (.15, 6.1, 1.5), 2.6, .010, t, 21); f.luz((-1.8, 4.2, 2.8), (.1, 6.2, 1.3), 120)
    def r_casa(f, t, D, u, T):
        f.dia(0, False); y = 1.2 + f.vw * t; P_ = f.passo["Walk_Loop"]; f.pessoa(f.ele, (.42, y, 0), math.pi, cab=.18, andar=y / P_); f.pessoa(f.irma, (-.42, y + .10, 0), math.pi, cab=.02, vira=-.75 * sv(2.4, 3.2, t) * (1 - sv(5.0, 5.8, t)), andar=y / P_ + .37)
        for i, (x, y0, d, v) in enumerate(((-2.7, 15, -1, 1.15), (2.6, 19, -1, 1.25), (3.0, 6.5, 1, 1.1), (-3.0, 24, -1, 1.2), (1.6, 26, -1, 1.3))): yy = y0 + d * v * t; f.pessoa(f.X[i], (x, yy, 0), 0 if d < 0 else math.pi, cab=.06, andar=yy * d / P_ + i * .3)
        e = sv(0, D, t); f.camera((-1.55 + 1.75 * e, y - 3.0 + .25 * e, .38 + 1.15 * e), (0, y + 1.4, 1.02 + .12 * e), 27, (0, y, 1.1), 4, .016, t, 22); f.luz((2.2, y - 3.2, 3.4), (0, y, 1), 110)
    def r_luz(f, t, D, u, T):
        k = sv(.35, 1.5, u); f.dia(k, False); f.pessoa(f.ele, (.55, 1.0, 0), math.pi * 0 + .1, t * .3, .75); f.pessoa(f.irma, (-.30, 1.15, 0), -.1, t * .3 + .4, .25); e = sv(0, 4.6, t); f.agua.default_value = 1.62 + .35 * k; f.pisada((.2, -.9), t - .2, .5 * math.exp(-t * .7))
        f.camera((-.25 + .15 * e, -4.1 + .75 * e, 1.75 - .55 * e), (.10, -.55 - .95 * e, .35 - .33 * e), 27 + 5 * e, 4.4, 5.6, .010, t, 23); f.luz((-2.4, -3.6, 3.2), (.1, 1, 1), 210)
    def r_rua(f, t, D, u, T):
        f.dia(1, False); f.multidao(t, (2.0, 2.5, 1.7, 3.0, 2.8, 3.4, 3.2, 3.7, 3.9, 4.1)); e = sv(0, D, t); y = .6 + 4.6 * e; f.camera((.10 - .55 * math.sin(e * math.pi), y, 1.42 - .30 * e), (.15 + .8 * math.sin(e * 5), y + 4.2, 1.30 + .30 * e), 27, 3.2, 3.2, .016, t, 24); f.luz((-1.5, y + .4, 3.0), (0, y + 4, 1.3), 210)
    def r_reflexo(f, t, D, u, T):
        f.dia(1, False); f.flutua(); w = sv(3.6, 4.8, u); f.agua.default_value = 2.05; f.pessoa(f.ele, (.42, .45, 0), .03, t * .3, .80); f.pessoa(f.irma, (-.36, .62, 0), -.05, t * .3 + .3, .12)
        for i, (x, y, q) in enumerate(((-1.7, 2.6, 0), (1.9, 3.4, .6), (-.2, 5.2, 1.1), (2.7, 6, 1.7))): h = max(0, t - .4 + q); f.pessoa(f.X[i], (x, y, .5 * h), .3 * i + .1 * h, t * .2 + i, -1.0, solta=1)
        e = sv(0, 3.4, t); e2 = sv(1.2, 4.6, t); f.camera((-.10, -3.75 + .30 * e, 1.62 - .1 * e2), (.02, -1.5 - .55 * e + .22 * e2, .02), 27 + 4 * e + 9 * e2, 5.6, 5.6, .010, t, 25, math.pi * sv(.6, 3.0, t)); f.luz((-2.6, -3.8, 3.4), (.0, .8, 1.2), 520)
    def r_gritei(f, t, D, u, T):
        # "Ela olhou" = 2.02 s da fala
        f.dia(1, False); w = sv(1.95, 2.75, u); f.pessoa(f.irma, (0, 6.0, 0), .10, t * .35, .22 - 1.25 * w, .38 * (1 - w)); f.irma.cara(espanto=.25 + .75 * w); f.multidao(9, (0,) * 10, fora=(0, 1, 2)); H = Vector((0, 5.86, 1.53)); e = sv(0, D, t); f.camera((-.62 + .25 * e, 4.55 + .10 * e, 1.50 - .22 * w), H + Vector((0, 0, .0 + .05 * w)), 50, H, 2.4, .020, t * 1.5, 26); f.luz((-.9, 4.7, 2.5 + .5 * w), H, 30 + 45 * w)
    def r_sorriso(f, t, D, u, T):
        # baixou 2.0–2.9 · sorriu 3.48 · não era dela 5.96
        f.dia(1, False); b = sv(1.9, 3.0, u); so = sv(3.35, 4.3, u); ac = sv(5.8, 6.9, u); f.pessoa(f.irma, (0, 6.0, 0), .10, t * .12, -1.03 + 1.13 * b, .10 * so + .0 * ac); f.irma.cara(espanto=1 - b, sorriso=1.0 * so, pisca=.9 * max(0, 1 - abs(u - 2.9) / .10)); f.brilho["irma"].default_value = 7 * ac; f.multidao(9, (0,) * 10, fora=(0, 1, 2)); e = sv(0, D, t); H = Vector((0, 5.84, 1.53)); f.camera((-.30 + .27 * e, 4.72 + .42 * e, 1.36 + .14 * e), H + Vector((0, 0, .04 - .02 * e)), 50, H, 2.4, .010, t, 27); f.luz((-.9, 4.7, 2.7), H, 60 - 22 * ac)
    def r_pes(f, t, D, u, T):
        # "saíram do chão" = .96
        f.dia(1, False); q = max(0, u - .85); al = .11 * q * q if q < 1.8 else .356 + .396 * (q - 1.8); so = sv(0, 1.6, q); f.pessoa(f.irma, (0, 6.0, al), .10 + .10 * q, t * .1, -.2, solta=so); f.irma.cara(sorriso=1); f.brilho["irma"].default_value = 7
        f.multidao(q, (-1,) * 10, [(.9, 1.3, .6, 1.5, 1.1, 1.7, 1.9, 1.4, 2.1, 2.0)[i] for i in range(10)], fora=(0, 1)); G = random.Random(3)
        for i, o in enumerate(f.gotas[:46]):
            n = G.uniform(.25, 3.4); dt = q - n; h0 = .11 * n * n + .02; z = h0 - 4.9 * dt * dt; o.hide_render = not (dt > 0 and z > 0); r = G.uniform(.004, .009); o.scale = (r, r, r * 2.2); o.location = (G.choice((-.10, .11)) + G.uniform(-.05, .05), 5.95 + G.uniform(-.13, .06), max(z, 0))
        f.pisada((0, 5.9), q - .1, .8 * math.exp(-q * .45) if q > .1 else 0); e = sv(0, D, t); f.agua.default_value = 1.9; f.camera((-.50 + .25 * e, 4.35, .20 + .12 * e), (.02, 6.0, .26 + .62 * sv(2.0, 4.6, t)), 40 - 6 * e, (0, 5.95, .2 + al), 3.2, .010, t, 28); f.luz((-1.4, 4.4, 1.9), (0, 6, .5), 80)
    def r_hoje(f, t, D, u, T):
        f.dia(1, True); f.sobrevivente(True); vw = f.passo["Walk_Loop"] / (32 / 24); y = 13.5 - vw * t; f.ator("anda", -y / f.passo["Walk_Loop"], (.2, y, 0), .05); e = sv(0, D, t); f.camera((-1.5 + 1.0 * e, y - 3.6 + 1.75 * e, .75 + .62 * e), (.18, y - .05, 1.12 + .28 * e), 32 + 4 * e, (.18, y - .15, 1.5), 2.8, .016, t, 29); f.luz((-1.9, y - 2.4, 2.7), (.2, y, 1.3), 130)
    def r_chama(f, t, D, u, T):
        # do ponto de vista dela, lá de cima, descendo; ele para em "ela me chama"
        f.dia(1, True); f.sobrevivente(True); P_ = f.passo["Walk_Loop"]; vw = P_ / (32 / 24); tp = 3.05; y0 = 9.0; ta = min(t, tp); y = y0 - vw * ta
        if t < tp: f.ator("anda", (vw * ta) / P_, (0, y, 0), 0)
        else: f.ator("fim", min(t - tp, 3.8), (0, y, 0), 0)
        e = sv(0, D, t); f.camera((.9 - .5 * e, 6.8 - 2.6 * e, 9.8 - 5.1 * e), (0, 5.9 - .6 * e, .6), 30 + 6 * e, (0, y, 1.3), 4, .020, t * .8, 30, .22 * (1 - e)); f.luz((-2, 5, 4.4), (0, y, 1), 330)
        z = f.irma; f.pessoa(z, (1.1 - 1.6 * e, 6.8 + 1.2 * e, 14.5 - 5 * e), 0, t * .1, .5, solta=1)
        for o in z.obs: o.visible_camera = False
        f.sombra = True
    def r_perto(f, t, D, u, T):
        # na poça: ele de cabeça baixa e, atrás, os pés dela descendo
        f.dia(1, True); f.sobrevivente(True); f.flutua(); f.agua.default_value = 2.05; f.ator("fim", min(t * .8, 4.2), (.42, .45, 0), .03); d = sv(1.5, 5.0, t); al = 2.55 - 2.30 * d; f.pessoa(f.irma, (-.42, .95, al), .10 + .05 * t, t * .08, .55 * sv(3.6, 4.8, t), solta=1 - .35 * d); f.irma.cara(sorriso=1); f.brilho["irma"].default_value = 9
        for o in f.irma.obs: o.visible_camera = True
        e = sv(0, 5.5, t); f.pisada((-.35, .1), t - 5.1, .7); f.camera((-.10, -3.55 + .18 * e, 1.60), (.02, -1.88 + .10 * e, .02), 34 + 9 * e, 5.4, 5.6, .010, t, 31, math.pi); f.luz((-2.6, -3.8, 3.4), (.0, .8, 1.2), 620)

if __name__ == "__main__":
    pasta, W, H, SP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); qs = [int(a) for a in (open(sys.argv[5][1:]).read().split() if sys.argv[5][0] == "@" else sys.argv[5:])]; os.makedirs(pasta, exist_ok=True)
    F = Regra1(); F.prepara(); S = F.S; S.render.resolution_x, S.render.resolution_y = W, H; S.cycles.samples = SP; S.cycles.denoising_prefilter = "ACCURATE"; S.render.image_settings.file_format = "PNG"; S.render.image_settings.compression = 15
    for q in qs:
        p = f"{pasta}/{q:05d}.png"
        if os.path.exists(p): continue
        t = time.time()
        for o in F.irma.obs: o.visible_camera = True
        F.poe(q / FPS); S.cycles.seed = q; S.render.filepath = p[:-4] + f"_t{os.getpid()}.png"; bpy.ops.render.render(write_still=True); os.replace(S.render.filepath, p); print("Q", q, round(time.time() - t, 1), flush=True)
