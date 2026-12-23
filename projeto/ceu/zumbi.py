"""Zumbis realistas: corpo/rosto/roupa do MakeHuman (malha, peles e roupas), encaixados no esqueleto das capturas (Quaternius UAL)."""
import json
from pessoa import *
import base; from base import Rig
MHD = os.environ["MH"] + "/md/package/public/data/"; _T = None
def alvo(V, nome, k):
    global _T
    if _T is None: _T = np.load(os.environ["MH"] + "/x/makehuman/data/targets.npz")
    V[_T[f"targets/{nome}.index"]] += _T[f"targets/{nome}.vector"].astype(float) * .001 * k
def faces(d):
    F = d["faces"]; i = 0; out = []
    while i < len(F):
        t = F[i]; i += 1; n = 4 if t & 1 else 3; v = F[i:i + n]; i += n; m = 0
        if t & 2: m = F[i]; i += 1
        if t & 4: i += 1
        uv = None
        if t & 8: uv = F[i:i + n]; i += n
        if t & 16: i += 1
        if t & 32: i += n
        if t & 64: i += 1
        if t & 128: i += n
        out.append((v, uv, m))
    return out
_c = {}
def J(p):
    if p not in _c: _c[p] = json.load(open(MHD + p))
    return _c[p]
def osso(n):
    """Nome do osso do MakeHuman -> osso da captura."""
    n = n.replace("____head", ""); l = n[-2:] if n[-2:] in (".L", ".R") else ""; b = n[:-2] if l else n
    for k, v in (("spine05", "hips"), ("root", "hips"), ("pelvis", "hips"), ("spine04", "spine.001"), ("spine03", "spine.002"), ("spine02", "spine.002"), ("breast", "spine.003"), ("spine01", "spine.003"), ("neck", "neck")):
        if b.startswith(k): return "DEF-" + v
    for k, v in (("clavicle", "shoulder"), ("shoulder", "shoulder"), ("upperarm", "upper_arm"), ("lowerarm", "forearm"), ("wrist", "hand"), ("metacarpal", "hand"), ("upperleg", "thigh"), ("lowerleg", "shin"), ("foot", "foot"), ("toe", "toe")):
        if b.startswith(k): return f"DEF-{v}{l}"
    if b.startswith("finger"): a, s = b[6:].split("-"); return "DEF-" + {"1": "thumb", "2": "f_index", "3": "f_middle", "4": "f_ring", "5": "f_pinky"}[a] + f".0{s}{l}"
    return "DEF-head"
SEG = {"hips": ("spine05____head", "spine05____tail"), "spine.001": ("spine04____head", "spine04____tail"), "spine.002": ("spine03____head", "spine02____tail"), "spine.003": ("spine01____head", "spine01____tail"), "neck": ("neck01____head", "neck03____tail"), "head": ("head____head", "head____tail")}
for l in "LR":
    SEG.update({f"shoulder.{l}": (f"clavicle.{l}____head", f"shoulder01.{l}____tail"), f"upper_arm.{l}": (f"upperarm01.{l}____head", f"upperarm02.{l}____tail"), f"forearm.{l}": (f"lowerarm01.{l}____head", f"lowerarm02.{l}____tail"), f"hand.{l}": (f"wrist.{l}____head", f"finger3-1.{l}____head"), f"thigh.{l}": (f"upperleg01.{l}____head", f"upperleg02.{l}____tail"), f"shin.{l}": (f"lowerleg01.{l}____head", f"lowerleg02.{l}____tail"), f"foot.{l}": (f"foot.{l}____head", f"foot.{l}____tail"), f"toe.{l}": (f"toe2-1.{l}____head", f"toe2-3.{l}____tail")})
    for a, n in (("1", "thumb"), ("2", "f_index"), ("3", "f_middle"), ("4", "f_ring"), ("5", "f_pinky")):
        for s in "123": SEG[f"{n}.0{s}.{l}"] = (f"finger{a}-{s}.{l}____head", f"finger{a}-{s}.{l}____tail")

def _nome2(b):
    l = "." + b[-1].upper() if b[-2:] in ("_l", "_r") else ""; q = b[:-2] if l else b
    m = {"pelvis": "hips", "spine_01": "spine.001", "spine_02": "spine.002", "spine_03": "spine.003", "neck_01": "neck", "Head": "head", "clavicle": "shoulder", "upperarm": "upper_arm", "lowerarm": "forearm", "calf": "shin", "ball": "toe", "thigh": "thigh", "foot": "foot", "hand": "hand"}
    if q in m: return "DEF-" + m[q] + l
    p = q.split("_")
    if p[0] in ("index", "middle", "ring", "pinky"): return f"DEF-f_{p[0]}.{p[1]}{l}"
    return f"DEF-thumb.{p[1]}{l}" if p[0] == "thumb" else b
def carrega_ual2():
    b = set(bpy.data.objects); velhas = set(Rig.clips); bpy.ops.import_scene.gltf(filepath=os.environ["UAL2"]); Rig._clips()
    for o in set(bpy.data.objects) - b: bpy.data.objects.remove(o)
    for k in set(Rig.clips) - velhas: n, T = Rig.clips[k]; Rig.clips[k] = (n, {(_nome2(b), q): v for (b, q), v in T.items()})

def mat_img(nome, dif, nor=None, tipo="roupa", sangue=.6, tom=(1, 1, 1), brilho=.8):
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; N = nt.nodes.new; L = nt.links.new; p = nt.nodes["Principled BSDF"]
    t = N("ShaderNodeTexImage"); t.image = img(dif); c = t.outputs[0]; a = N("ShaderNodeAttribute"); a.attribute_name = "rest"; R0 = a.outputs["Vector"]
    def no(esc, det=7, ro=.65, off=0): mp = N("ShaderNodeMapping"); mp.inputs["Location"].default_value = (off,) * 3; L(R0, mp.inputs[0]); n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = esc; n.inputs["Detail"].default_value = det; n.inputs["Roughness"].default_value = ro; L(mp.outputs[0], n.inputs[0]); return n.outputs[0]
    def R(x, u, v, lo=0, hi=1): n = N("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"; L(x, n.inputs[0]); [setattr(n.inputs[k + 1], "default_value", w) for k, w in enumerate((u, v, lo, hi))]; return n.outputs[0]
    def X(f, a_, b_, bt="MIX"):
        n = N("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = bt
        for k, w in ((0, f), (6, a_), (7, b_)):
            if isinstance(w, tuple): n.inputs[k].default_value = (*w, 1)
            elif isinstance(w, (int, float)): n.inputs[k].default_value = w
            else: L(w, n.inputs[k])
        return n.outputs[2]
    def MU(a_, b_): n = N("ShaderNodeMath"); n.operation = "MULTIPLY"; [L(w, n.inputs[k]) if not isinstance(w, (int, float)) else setattr(n.inputs[k], "default_value", w) for k, w in enumerate((a_, b_))]; return n.outputs[0]
    ro = brilho; h = None
    if tipo == "pele":
        hs = N("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .38; hs.inputs["Value"].default_value = .72; L(c, hs.inputs["Color"]); c = X(1.0, hs.outputs[0], tom, "MULTIPLY")
        # manchas roxas, veias e feridas
        c = X(R(no(9), .48, .72, 0, .62), c, (.10, .045, .085)); c = X(R(no(26, 9, .75, 3), .56, .70, 0, .75), c, (.16, .035, .025)); v = N("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 17; mp = N("ShaderNodeMix"); mp.data_type = "VECTOR"; mp.inputs[0].default_value = .12; L(R0, mp.inputs[4]); q = N("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = 8; L(R0, q.inputs[0]); L(q.outputs[1], mp.inputs[5]); L(mp.outputs[1], v.inputs["Vector"]); c = X(MU(R(v.outputs[0], .035, .0, 0, .6), R(no(4, 3, .5, 9), .42, .6)), c, (.045, .03, .10))
        g = N("ShaderNodeAttribute"); g.attribute_name = "boca"; c = X(MU(g.outputs["Fac"], R(no(30, 6, .7, 5), .30, .55)), c, (.055, .004, .004)); g2 = N("ShaderNodeAttribute"); g2.attribute_name = "olho"; c = X(MU(g2.outputs["Fac"], .85), c, (.035, .015, .03)); h = no(60, 8, .7)
        ro = R(no(14, 4, .5, 2), .35, .7, .28, .6)
    elif tipo == "roupa":
        c = X(1.0, c, tom, "MULTIPLY"); c = X(R(no(5), .42, .72, 0, .85), c, (.035, .028, .022)); c = X(R(no(3.4, 9, .72, 7), .62 - .1 * sangue, .74 - .1 * sangue, 0, .93), c, (.075, .006, .006)); ro = .72
    if tipo == "cabelo": c = X(1.0, c, tom, "MULTIPLY"); ro = .42
    L(c, p.inputs["Base Color"]); (L(ro, p.inputs["Roughness"]) if not isinstance(ro, (int, float)) else setattr(p.inputs["Roughness"], "default_value", ro))
    if tipo in ("roupa", "cabelo"): al = N("ShaderNodeMath"); al.operation = "GREATER_THAN"; al.inputs[1].default_value = .4; L(t.outputs[1], al.inputs[0]); L((al if tipo == "roupa" else t).outputs[0 if tipo == "roupa" else 1], p.inputs["Alpha"])
    if nor: tn = N("ShaderNodeTexImage"); tn.image = img(nor, True); nm = N("ShaderNodeNormalMap"); nm.inputs[0].default_value = 1.6; L(tn.outputs[0], nm.inputs[1]); L(nm.outputs[0], p.inputs["Normal"])
    if h is not None: b = N("ShaderNodeBump"); b.inputs["Strength"].default_value = .35; b.inputs["Distance"].default_value = .004; L(h, b.inputs["Height"]); L(b.outputs[0], p.inputs["Normal"])
    return m

class Zumbi:
    def __init__(s, nome, genero="male", idade="young", etnia="caucasian", pele=None, roupas=(), cabelo=None, tom=(.80, .88, .74), tomr=(1, 1, 1), magro=.7, altura=1.0, sangue=.6, boca=.75):
        s.r = Rig(nome, lambda n: altura if n != "DEF-head" else 1.0); s.nome = nome; s.obs = []; P = s.r.P
        B = J("models/human_full_size.json"); V = np.array(B["vertices"], float).reshape(-1, 3); j = B["metadata"]["joint_pos_idxs"]
        alvo(V, f"macrodetails/{etnia}-{genero}-{idade}", 1); u = f"macrodetails/universal-{genero}-{idade}-averagemuscle-"; alvo(V, u + "averageweight", 1 - magro); alvo(V, u + "minweight", magro)
        ex = f"expression/units/{etnia}/"
        for n, k in (("cheek/l-cheek-volume-decr", .9), ("cheek/r-cheek-volume-decr", .9), ("cheek/l-cheek-bones-incr", .6), ("cheek/r-cheek-bones-incr", .6), (ex + "mouth-open", boca), (ex + "eyebrows-left-down", .7), (ex + "eyebrows-right-down", .6), (ex + "eye-left-opened-up", .5), (ex + "eye-right-opened-up", .3), (ex + "nose-left-elevation", .6), (ex + "mouth-retraction", .5)):
            try: alvo(V, n, k)
            except KeyError: print("sem alvo", n)
        PT = {k: V[i].mean(0) for k, i in j.items()}; bn = [osso(b["name"]) for b in B["bones"]]
        # transforma cada osso: junta de lá -> junta de cá
        G = lambda q: np.array((q[0], -q[2], q[1])) * .1; X = {}
        for b, (a, c) in SEG.items():
            n = "DEF-" + b
            if n not in P: continue
            a, c = Vector(G(PT[a])), Vector(G(PT[c])); h, t = P[n]
            if b in ("head", "toe.L", "toe.R"): R_ = Matrix.Identity(3); k = 1.0
            elif b in ("hips", "spine.001", "spine.002", "spine.003", "neck"): R_ = Matrix.Identity(3); k = 1.0
            elif b.startswith("foot"): R_ = Matrix.Identity(3); k = 1.0
            else: R_ = (c - a).rotation_difference(t - h).to_matrix(); k = (t - h).length / max(1e-4, (c - a).length)
            k = max(.75, min(1.35, k)); d = (t - h).normalized(); S_ = Matrix.Identity(3)
            if k != 1: S_ = Matrix([[(1.0 if i_ == j_ else 0) + (k - 1) * d[i_] * d[j_] for j_ in range(3)] for i_ in range(3)])
            M_ = S_ @ R_; X[n] = (np.array(M_), np.array(a), np.array(h))
        # tronco: distribui a altura por igual, para não quebrar a cintura
        W = np.zeros((len(V), len(B["bones"]))); si = np.array(B["skinIndices"]).reshape(-1, 4); sw = np.array(B["skinWeights"], float).reshape(-1, 4)
        for q in range(4): np.add.at(W, (np.arange(len(V)), si[:, q]), sw[:, q])
        nomes = sorted({b for b in bn if b in X}); s.nomes = nomes; U = np.zeros((len(V), len(nomes)))
        for q, b in enumerate(bn): U[:, nomes.index(b if b in X else "DEF-head")] += W[:, q]
        U /= np.maximum(U.sum(1, keepdims=True), 1e-6); s.X = X; s.U = U; s.V = V
        Q = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1) * .1; O = np.zeros_like(Q)
        for q, b in enumerate(nomes): M_, a, h = X[b]; O += U[:, q:q + 1] * ((Q - a) @ M_.T + h)
        s.O = O; F = faces(B); some = np.zeros(len(V), bool); vest = []
        for r_ in roupas:
            D = J(f"proxies/clothes/{r_}/{r_}.json"); vest.append((r_, D)); dv = np.array(D["metadata"]["deleteVerts"], bool); some[:len(dv)] |= dv
        corpo = [f for f in F if f[2] == 0 and not all(some[v] for v in f[0])]; uv = np.array(B["uvs"][0]).reshape(-1, 2)
        o = s.malha("corpo", O, U, corpo, uv); hd = Vector(P["DEF-head"][0])
        bo = PT["oris05____head"] if "oris05____head" in PT else PT["jaw____tail"]; Mb = X["DEF-head"]; bo = (G(bo) - Mb[1]) @ Mb[0].T + Mb[2]; ol = [(G(PT[f"eye.{l}____head"]) - Mb[1]) @ Mb[0].T + Mb[2] for l in "LR"]; co = s.co
        s.boca = bo; s.olhos = ol
        for n, w in (("boca", np.clip(1.25 - np.linalg.norm((co - bo) * (1, .8, .62), axis=1) / .048, 0, 1)), ("olho", np.clip(1.2 - np.minimum(*[np.linalg.norm(co - e, axis=1) for e in ol]) / .030, 0, 1))): o.data.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", w.astype(np.float32))
        pele = pele or f"{'young' if idade == 'young' else 'old'}_{etnia}_{genero}"; import glob; dif = [f for f in sorted(glob.glob(MHD + f"skins/{pele}/textures/*diffuse*.png"))][0]
        o.data.materials.append(mat_img("pele_" + nome, dif, tipo="pele", tom=tom)); m = o.modifiers.new("sub", "SUBSURF"); m.levels = m.render_levels = 1
        for r_, D in vest:
            d = MHD + f"proxies/clothes/{r_}/"; mt = D["materials"][0]; s.prox(r_, D, mat_img(r_ + "_" + nome, d + mt["mapDiffuse"], d + mt["mapNormal"] if mt.get("mapNormal") else None, tom=tomr if "suit" in r_ else (.6, .6, .6), sangue=sangue))
        if cabelo: D = J(f"proxies/hair/{cabelo}/{cabelo}.json"); s.prox("cabelo", D, mat_img("cab_" + nome, MHD + f"proxies/hair/{cabelo}/" + D["materials"][0]["mapDiffuse"], tipo="cabelo", tom=(.55, .5, .45)))
        me = bpy.data.materials.get("olho_z")
        if not me:  # olhos com a luz do céu dentro
            me = bpy.data.materials.new("olho_z"); me.use_nodes = True; p = me.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (.35, .10, .25, 1); p.inputs["Roughness"].default_value = .12; p.inputs["Emission Color"].default_value = (1, .16, .62, 1); p.inputs["Emission Strength"].default_value = 7
        s.prox("olhos", J("proxies/eyes/HighPolyEyes/HighPolyEyes.json"), me)
        md = bpy.data.materials.get("dente_z")
        if not md: md = bpy.data.materials.new("dente_z"); md.use_nodes = True; p = md.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (.42, .30, .16, 1); p.inputs["Roughness"].default_value = .25
        try: s.prox("dentes", J("proxies/teeth/Teeth_Base/Teeth_Base.json"), md)
        except FileNotFoundError as e: print("sem dentes", e)
    def malha(s, n, O, U, F, uv):
        us = sorted({v for f in F for v in f[0]}); mp = {v: i for i, v in enumerate(us)}; me = bpy.data.meshes.new(n); s.co = co = O[us]; me.from_pydata(co.tolist(), [], [[mp[v] for v in f[0]] for f in F]); l = me.uv_layers.new(name="uv"); l.data.foreach_set("uv", np.array([uv[i] for f in F for i in f[1]], np.float32).ravel()); o = bpy.data.objects.new(f"{s.nome}_{n}", me); C.collection.objects.link(o); liso(o); repouso(o); W = U[us]
        for q, b in enumerate(s.nomes):
            g = o.vertex_groups.new(name=b)
            for i in np.nonzero(W[:, q] > .01)[0]: g.add([int(i)], float(W[i, q]), "REPLACE")
        o.parent = s.r.o; m = o.modifiers.new("arm", "ARMATURE"); m.object = s.r.o; s.obs.append(o); return o
    def prox(s, n, D, mat):
        r_ = np.array(D["ref_vIdxs"]); w = np.array(D["weights"], float); of = np.array(D["offsets"], float)
        if n in ("olhos", "dentes"): R_ = np.zeros((len(r_), len(s.nomes))); R_[:, s.nomes.index("DEF-head")] = 1
        else: R_ = (s.U[r_] * w[..., None]).sum(1); R_ = np.clip(R_, 0, None); R_ /= R_.sum(1, keepdims=True)
        p = (s.V[r_] * w[..., None]).sum(1) + of; Q = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1) * .1; O = np.zeros_like(Q)
        for q, b in enumerate(s.nomes): M_, a, h = s.X[b]; O += R_[:, q:q + 1] * ((Q - a) @ M_.T + h)
        o = s.malha(n, O, R_, faces(D), np.array(D["uvs"][0]).reshape(-1, 2)); o.data.materials.append(mat); return o

def _copia(z, sub=False):
    """Outro zumbi igual, com esqueleto próprio."""
    n = object.__new__(Zumbi); n.r = object.__new__(Rig); n.r.o = z.r.o.copy(); C.collection.objects.link(n.r.o); n.r.P = z.r.P; n.r.perna = z.r.perna; n.r.pb = n.r.o.pose.bones; n.obs = []; n.nome = z.nome + "c"
    for o in z.obs:
        d = o.copy(); C.collection.objects.link(d); d.parent = n.r.o; n.obs.append(d)
        for m in list(d.modifiers):
            if m.type == "ARMATURE": m.object = n.r.o
            elif not sub: d.modifiers.remove(m)
    return n
Zumbi.copia = _copia

ELENCO = [dict(nome="z1", genero="male", idade="old", roupas=("male_elegantsuit01", "shoes03"), cabelo="short04", tomr=(.75, .72, .85), tom=(.80, .90, .72), magro=.8, sangue=.8),
          dict(nome="z2", genero="female", idade="young", roupas=("female_casualsuit02", "shoes02"), cabelo="bob02", tomr=(.95, .55, .25), tom=(.86, .84, .86), magro=.6, sangue=.7),
          dict(nome="z3", genero="male", idade="young", etnia="african", roupas=("male_casualsuit05", "shoes04"), cabelo="short01", tomr=(.9, .85, .55), tom=(.95, 1.0, .90), magro=.5),
          dict(nome="z4", genero="male", idade="young", etnia="asian", roupas=("male_casualsuit06", "shoes06"), cabelo="short03", tomr=(.75, .72, .62), tom=(.80, .92, .85), magro=.8, sangue=1.0)]
