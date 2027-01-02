"""Cenário: cozinha gigante de um casarão, vista de lado. Chão em z=0, anda-se em +x, câmera em -y."""
from base import *

JAN = [2.5, 12.0, 21.5, 29.0]; PY = 3.6

def tabua(x, w):
    y = -4.6
    while y < PY:
        l = R.uniform(2.6, 5.2); l = min(l, PY - y + .05)
        caixa((x, y + l / 2, -.06 + R.uniform(-.012, .012)), (w - .025, l - .02, .12), "piso", .014, (R.uniform(-.004, .004), R.uniform(-.012, .012), R.uniform(-.004, .004)), .012, 4); y += l

def morto(x, y, h, s=1.0, tomb=0):
    """Outro como ele: derretido, sem chama."""
    k = R.random() * 9; P = [((0, 0, .02), (.34, .30, .05)), ((.1, -.2, .015), (.2, .22, .035)), ((-.2, .05, .015), (.22, .2, .03)), ((0, 0, h * .45), (.155, .15, h * .55))]
    for i in range(8):
        a = i * .8 + k; P.append(((.14 * math.cos(a), .14 * math.sin(a), h * R.uniform(.55, .9)), (.17 * math.cos(a), .17 * math.sin(a), R.uniform(.02, h * .4)), .03, .042))
    o = massa(P, "cera_fria", .016, 3, .006, 9); o.location = (x, y, 0); o.scale = (s,) * 3; o.rotation_euler = (0, tomb, k * 0 + R.uniform(-.4, .4))
    w = massa([((0, 0, h * .98), (.02, 0, h + .07), .012, .009)], "preto", .006, 1); w.parent = o
    for sx in (-1, 1):
        e = massa([((sx * .055, -.14, h * .62), (.022, .014, .006))], "preto", .004, 1); e.parent = o  # olhos fechados
    b = massa([((-.11, -.06, h * .22), (.13, -.10, h * .2), .10, .11)], "pano", .016, 3, .01, 14); b.parent = o
    return o

def cadeia(x, y, z0, z1):
    for i in range(int((z1 - z0) / .13)):
        bpy.ops.mesh.primitive_torus_add(major_radius=.06, minor_radius=.014, major_segments=14, minor_segments=6, location=(x, y, z1 - i * .13), rotation=(math.pi / 2, 0, (i % 2) * math.pi / 2))
        o = C.object; o.data.materials.append(M["ferro"]); o.scale = (.75, 1.35, 1)

def panela(x, y, z, r):
    torno([(0, -.0), (r * .9, 0), (r, r * .1), (r, r * .95), (r * 1.06, r), (r * .95, r), (r * .93, r * .15), (0, r * .1)], "latao", loc=(x, y, z - r * 1.0))
    caixa((x, y, z + r * .45), (.05, .03, r * 1.0), "ferro", .01)

def pote(x, y, z, r, h, m="esmalte"):
    torno([(0, 0), (r * .92, 0), (r, .06 * h), (r, .7 * h), (r * .72, .84 * h), (r * .7, .93 * h), (r * .8, .95 * h), (r * .8, h), (0, h)], m, loc=(x, y, z))

def mundo():
    x = -3.0
    while x < 35:
        w = R.uniform(.42, .62); tabua(x + w / 2, w); x += w
    for c, d in (((16, -.5, -.3), (44, 12, .2)), ((16, PY + .2, 2.08), (44, .1, 4.2)), ((16, PY + .2, 8.4), (44, .1, 3.0))): caixa(c, d, "preto", 0).name = "fundo"
    for a, b_ in zip([-4] + [J + 1.0 for J in JAN], [J - 1.0 for J in JAN] + [37]): caixa(((a + b_) / 2, PY + .2, 5.5), (b_ - a, .1, 3.4), "preto", 0).name = "fundo"
    # parede com janelas
    x = -3.0
    while x < 35:
        w = R.uniform(.5, .8); cx = x + w / 2; j = [J for J in JAN if abs(cx - J) < .95]; pr = R.uniform(-.02, .02)
        if 32.0 < 0: pass
        if j: caixa((cx, PY + pr, 2.1), (w - .012, .12, 4.2), "parede", .012, torto=.01, cuts=4); caixa((cx, PY + pr, 8.0), (w - .012, .12, 2.6), "parede", .012)
        else: caixa((cx, PY + pr, 4.6), (w - .012, .12, 9.3), "parede", .012, torto=.012, cuts=8)
        x += w
    caixa((16, PY - .1, .22), (38, .12, .44), "madeira_x", .03, torto=.02, cuts=40); caixa((16, PY - .1, 3.72), (38, .14, .16), "madeira_x", .03, torto=.02, cuts=40)
    for J in JAN:
        for sx in (-1, 1): caixa((J + sx * 1.0, PY - .08, 5.5), (.16, .3, 2.9), "madeira", .03)
        for z in (4.2, 6.8): caixa((J, PY - .08, z), (2.2, .34, .16), "madeira_x", .03)
        caixa((J, PY, 5.5), (.09, .1, 2.6), "madeira", .02); caixa((J, PY, 5.1), (2, .1, .08), "madeira_x", .02); caixa((J, PY, 6.0), (2, .1, .08), "madeira_x", .02)
        bm = bmesh.new(); bmesh.ops.create_grid(bm, size=1.6); o = obj("ceu", bm, "ceu", loc=(J, PY + 1.2, 5.5)); o.rotation_euler = (math.pi / 2, 0, 0); o.visible_shadow = False; o.visible_diffuse = False
        # luar: atravessa a janela e cai no chão com a sombra da grade
        l = bpy.data.lights.new("lua", "SPOT"); l.energy = 5200; l.color = (.50, .62, 1.0); l.spot_size = .55; l.spot_blend = .3; l.shadow_soft_size = .12
        lo = bpy.data.objects.new("lua", l); lo.location = (J - 1.2, PY + 6.0, 11.5); C.collection.objects.link(lo); lo.rotation_euler = (Vector((J + .1, .4, .2)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        for k, dx in enumerate((-.45, .45)):  # facho visível
            me = bpy.data.meshes.new("raio"); a, b = Vector((J + dx, PY - .1, 6.4)), Vector((J + dx + .75, -.6 + k * .5, .02)); me.from_pydata([b + Vector((-.75, 0, 0)), b + Vector((.75, 0, 0)), a + Vector((.42, 0, 0)), a + Vector((-.42, 0, 0))], [], [(0, 1, 2, 3)])
            u = me.uv_layers.new(); [setattr(u.data[i], "uv", c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]
            me.materials.append(M["raio"]); o = bpy.data.objects.new("raio", me); C.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    for x in (0.2, 9.2, 18.3, 26.2):  # colunas tortas
        caixa((x, PY - .45, 4.5), (.5, .5, 9.2), "madeira", .04, (0, R.uniform(-.02, .02), .05), .05, 10); caixa((x, PY - .45, .2), (.74, .74, .4), "madeira", .04); caixa((x, PY - .45, 3.0), (.56, .56, .1), "ferro", .01)
    for z in (7.4,):  # vigas
        for x in np.arange(-1, 35, 4.2): caixa((x, 0, z + .5), (.42, 8, .5), "madeira", .04, torto=.03, cuts=5)
    # mesa gigante
    def mesa(x, w, h, y=2.3, d=1.5):
        for i in range(4): caixa((x, y - d / 2 + d * (i + .5) / 4, h), (w, d / 4 - .015, .15), "madeira_x", .02, torto=.03, cuts=8)
        for sx in (-1, 1):
            for sy in (-1, 1): caixa((x + sx * (w / 2 - .2), y + sy * (d / 2 - .16), h / 2 - .05), (.2, .2, h - .1), "madeira", .03, (0, sx * .03, 0), .02, 5)
        caixa((x, y - d / 2 + .08, h - .22), (w - .3, .06, .26), "madeira_x", .02)
    mesa(5.4, 3.6, 2.7); mesa(23.6, 3.2, 2.5)
    for x, r, h in ((4.2, .32, .8), (5.0, .24, .55), (6.3, .36, .95), (22.6, .3, .75), (24.4, .34, .9)): pote(x, 2.3, 2.6 + (0 if x < 10 else -.18), r, h, R.choice(["esmalte", "latao"]))
    massa([((5.3, 2.0, 2.85), (.45, .3, .18)), ((5.7, 2.1, 2.82), (.4, .3, .14))], "pano", .03, 4, .03, 6)
    # armário
    for (x, w) in ((15.2, 2.6), (32.8, 1.8)):
        caixa((x, 3.0, 1.55), (w, 1.0, 3.0), "madeira", .04, torto=.02, cuts=4)
        for i in range(2): caixa((x + (i - .5) * w * .48, 2.47, 1.55), (w * .44, .06, 2.6), "madeira", .03); bpy.ops.mesh.primitive_uv_sphere_add(radius=.07, location=(x + (i - .5) * .3, 2.4, 1.6)); C.object.data.materials.append(M["latao"])
    # prateleiras com potes
    for x in (8.0, 17.4, 26.9):
        pass
    for x, w in ((7.4, 2.2), (17.2, 2.4), (25.4, 2.4)):
        caixa((x, 3.25, 4.6), (w, .6, .09), "madeira_x", .02, torto=.02, cuts=5)
        for i in range(4): pote(x - w / 2 + .3 + i * w / 4.2, 3.25, 4.64, R.uniform(.14, .23), R.uniform(.35, .7), R.choice(["esmalte", "latao", "ferro"]))
    # panelas e ganchos pendurados
    caixa((10.6, 2.2, 6.0), (3, .07, .07), "ferro", .02)
    for x, z, r in ((9.6, 5.3, .33), (10.4, 5.1, .42), (11.4, 5.35, .28)): panela(x, 2.2, z, r); cadeia(x, 2.2, z + r, 7.6)
    for x in (1.6, 14.3, 19.7, 27.9): cadeia(x, 1.7, R.uniform(4.2, 5.2), 7.8)
    # sacos, caixotes
    for x, y, s in ((1.2, 2.5, .6), (2.0, 2.7, .5), (19.4, 2.6, .62), (20.2, 2.8, .5), (11.0, 2.8, .55)):
        massa([((0, 0, s * .8), (s * .7, s * .6, s * .85)), ((0, 0, s * 1.55), (s * .2, s * .2, s * .28)), ((0, 0, s * 1.85), (s * .3, s * .28, s * .1))], "pano", .035, 4, .05, 3).location = (x, y, 0)
    # cera derretida dos outros
    for x, y, h, t in ((8.5, .75, .75, 0), (9.45, 1.3, .55, .1), (10.15, .55, .42, 0), (10.9, 1.05, .85, -.14), (11.6, .6, .30, 0), (9.0, -1.15, .5, 0)): morto(x, y, h, 1, t)
    # banquinho (esconderijo)
    bx = 16.6
    torno([(0, 1.42), (.80, 1.42), (.86, 1.47), (.86, 1.56), (.80, 1.62), (0, 1.62)], "madeira_x", loc=(bx, .25, 0))
    for a in (.7, 2.3, 3.9, 5.5):
        c, s = math.cos(a), math.sin(a); massa([((bx + c * .55, .25 + s * .55, 1.45), (bx + c * .82, .25 + s * .72, 0), .075, .06)], "madeira", .022, 2)
    # porta enorme (fim do caminho)
    dx = 31.2
    for i in range(6): caixa((dx - 1.25 + i * .5, PY - .16, 3.0), (.485, .14, 6), "madeira", .02, torto=.015, cuts=6)
    for z in (1.0, 4.6): caixa((dx, PY - .27, z), (3, .06, .28), "ferro", .02)
    for sx in (-1, 1): caixa((dx + sx * 1.65, PY - .15, 3.1), (.3, .34, 6.3), "madeira", .04, torto=.02, cuts=5)
    caixa((dx, PY - .15, 6.2), (3.7, .36, .34), "madeira_x", .04)
    torno([(0, 0), (.14, 0), (.16, .04), (.07, .1), (.07, .2), (.15, .26), (.15, .36), (0, .42)], "latao", loc=(dx - 1.0, PY - .24, 2.7)).rotation_euler = (math.pi / 2, 0, 0)
    # primeiro plano escuro: paralaxe
    for x in (2.35, 24.9): caixa((x, -4.1, 4), (.34, .3, 9), "silhueta", .03, (0, .03, 0), .03, 6)
    for x in (7.0, 19.0):
        for i in range(8): caixa((x - .8 + i * .22, -3.7, .55), (.035, .035, 1.15), "silhueta", .005)
        for z in (.02, .6, 1.12): caixa((x, -3.7, z), (1.8, .05, .06), "silhueta", .01)
    # luz geral: noite azul bem fraca
    w = bpy.data.worlds.new("w"); C.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (.23, .27, .52, 1); b.inputs[1].default_value = .055
    a = bpy.data.lights.new("geral", "AREA"); a.energy = 170; a.size = 9; a.color = (.52, .56, .95); ao = bpy.data.objects.new("geral", a); C.collection.objects.link(ao); return ao
