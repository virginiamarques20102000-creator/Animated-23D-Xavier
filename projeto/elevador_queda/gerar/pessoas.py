# Dona Cida e o vendedor (SDF -> malhas com cor por vértice). Unidade: metro. Rosto olha para +z.
# Peças articuladas: cabeca (origem na base do pescoço; boca separada em "queixo" que gira na dobradiça),
# tronco (origem no centro do quadril), braco (ombro na origem, cotovelo em y=-0.28),
# antebraco (cotovelo na origem, mão até y=-0.43), coxa (quadril na origem, joelho em y=-0.42),
# canela (joelho na origem, tornozelo em y=-0.41, pé para +z).
import numpy as np, sys
from sdf import *
from sdf import _hash
S = "../cena/assets/malhas/"
BOCA_Y, BOCA_Z = 0.098, 0.086          # linha da boca (referencial da cabeça)
HINGE = (0.0, 0.122, 0.005)            # dobradiça do queixo

def compor(partes, k=0.01):
    def campo(P):
        d = None
        for f, _ in partes:
            x = f(P); d = x if d is None else smin(d, x, k)
        return d
    def cor(v, n):
        ds = np.stack([np.abs(f(v)) for f, _ in partes], 1); i = np.argmin(ds, 1)
        out = np.zeros((len(v), 3), np.float32)
        for j, (_, c) in enumerate(partes):
            m = i == j
            if m.any(): out[m] = c(v[m], n[m]) if callable(c) else c
        return out * (0.93 + 0.1 * fbm3(v, 120, 2, 4)[:, None])
    return campo, cor

# ---------------------------------------------------------------- cabeça
def cabeca_campo(P, mulher):
    gordo = 1.06 if mulher else 1.0
    d = capsula(P, (0, -0.03, -0.005), (0, 0.09, 0.0), 0.05 if mulher else 0.056)              # pescoço
    d = smin(d, elipsoide(P, (0, 0.19, -0.008), (0.074, 0.092, 0.097)), 0.02)                   # crânio
    d = smin(d, elipsoide(P, (0, 0.122, 0.026), (0.062 * gordo, 0.07, 0.068)), 0.02)            # maxilar
    d = smin(d, esfera(P, (0, 0.064, 0.057), 0.024 if mulher else 0.027), 0.02)                 # queixo
    if mulher: d = smin(d, elipsoide(P, (0, 0.074, 0.03), (0.052, 0.03, 0.042)), 0.02)          # papada
    for s in (1, -1):
        d = smin(d, esfera(P, (0.039 * s, 0.127, 0.062), 0.027 if mulher else 0.024), 0.015)    # bochechas
        d = smin(d, elipsoide(P, (0.075 * s, 0.155, 0.0), (0.011, 0.03, 0.019)), 0.008)         # orelhas
        d = smax(d, -esfera(P, (0.031 * s, 0.164, 0.088), 0.0165), 0.006)                      # órbitas
    d = smin(d, capsula(P, (-0.036, 0.18, 0.079), (0.036, 0.18, 0.079), 0.012), 0.012)          # arco das sobrancelhas
    nz = 1.0 if mulher else 1.18
    d = smin(d, capsula(P, (0, 0.166, 0.088), (0, 0.13, 0.104 + 0.006 * (nz - 1) * 5), 0.01, 0.014 * nz), 0.01)  # nariz
    d = smin(d, esfera(P, (0, 0.128, 0.104 + 0.004 * (nz > 1)), 0.0145 * nz), 0.006)
    for s in (1, -1): d = smin(d, esfera(P, (0.0125 * s * nz, 0.124, 0.096), 0.0105), 0.005)
    for s in (1, -1): d = smax(d, -elipsoide(P, (0.0085 * s, 0.119, 0.103), (0.0045, 0.003, 0.004)), 0.002)  # narinas
    d = smin(d, elipsoide(P, (0, 0.104, 0.084), (0.022, 0.0065, 0.009)), 0.005)                # lábio de cima
    d = smin(d, elipsoide(P, (0, 0.091, 0.083), (0.02, 0.0072, 0.0095)), 0.005)                # lábio de baixo
    # cavidade da boca (escura, aparece quando o queixo abre)
    d = smax(d, -elipsoide(P, (0, 0.097, 0.05), (0.03, 0.017, 0.04)), 0.004)
    return d

def regiao_queixo(P):  # < 0: pertence ao queixo (queixo + lábio de baixo)
    e = elipsoide(P, (0, 0.074, 0.07), (0.047, 0.034, 0.05))
    return np.maximum(e, P[:, 1] - BOCA_Y)

def cor_cabeca(pele, pele2, labio, mulher, cabelo_cor, extra=None):
    def f(v, n):
        x, y, z = v[:, 0], v[:, 1], v[:, 2]
        c = np.tile(pele, (len(v), 1))
        boch = np.clip(1 - np.hypot(np.abs(x) - 0.04, (y - 0.125) * 1.2) / 0.032, 0, 1)[:, None] * (z > 0.04)[:, None]
        c = c * (1 - 0.4 * boch) + pele2 * 0.4 * boch
        lab = (np.abs(x) < 0.023) & (np.abs(y - 0.0975) < 0.0145) & (z > 0.072)
        c[lab] = labio
        # dentro da boca e dentes
        dentro = (np.abs(x) < 0.021) & (np.abs(y - 0.097) < 0.014) & (z > 0.02) & (z < 0.078) & ~lab
        c[dentro] = srgb("#5a1c22")
        den = dentro & (z > 0.066) & (np.abs(x) < 0.02) & (np.abs(y - BOCA_Y) < 0.007)
        c[den] = srgb("#efe8d8")
        # sobrancelhas
        sob = (np.abs(y - (0.186 - 0.03 * (np.abs(x) - 0.03) ** 2 * 40)) < 0.0055) & (np.abs(x) > 0.01) & (np.abs(x) < 0.052) & (z > 0.068)
        c[sob] = cabelo_cor * 0.7
        if extra is not None: c = extra(v, n, c)
        return c
    return f

def cabeca_partes(nome, mulher, pele, pele2, labio, cabelo_cor, cabelo_fn, cor_extra=None, acessorio=None):
    corC = cor_cabeca(pele, pele2, labio, mulher, cabelo_cor, cor_extra)
    base = lambda P: cabeca_campo(P, mulher)
    partes_sup = [(lambda P: np.maximum(base(P), -regiao_queixo(P)), corC), (cabelo_fn, lambda v, n: cabelo_cor * (0.8 + 0.4 * fbm3(v, 160, 3, 7))[:, None])]
    if acessorio: partes_sup += acessorio
    c, k = compor(partes_sup, 0.006)
    malha(c, (-0.2, -0.05, -0.2), (0.2, 0.34, 0.2), 0.0015, k, S + f"{nome}_cabeca.bin")
    cq = lambda P: np.maximum(base(P), regiao_queixo(P))
    malha(cq, (-0.09, 0.02, -0.02), (0.09, 0.12, 0.12), 0.0012, lambda v, n: corC(v, n) * (0.93 + 0.1 * fbm3(v, 120, 2, 4)[:, None]), S + f"{nome}_queixo.bin")

# ---------------------------------------------------------------- corpo
def tronco_campo(P, mulher, barriga):
    d = elipsoide(P, (0, 0.02, 0.0), (0.17 if mulher else 0.155, 0.13, 0.12))                   # quadril
    d = smin(d, elipsoide(P, (0, 0.2, 0.01 + 0.03 * barriga), (0.155, 0.14, 0.12 + 0.05 * barriga)), 0.06)  # barriga
    d = smin(d, elipsoide(P, (0, 0.38, 0.0), (0.17 if mulher else 0.185, 0.13, 0.11)), 0.06)    # peito
    for s in (1, -1):
        if mulher: d = smin(d, elipsoide(P, (0.065 * s, 0.35, 0.07), (0.07, 0.07, 0.06)), 0.03)
        d = smin(d, esfera(P, (0.175 * s, 0.47, 0.0), 0.06), 0.05)                              # ombros
        d = smin(d, esfera(P, (0.09 * s, -0.04, 0.0), 0.08), 0.04)                              # quadris
    d = smin(d, capsula(P, (0, 0.5, 0), (0, 0.56, 0), 0.055), 0.03)
    return d

def braco_campo(P, r1=0.052, r2=0.045): return capsula(P, (0, 0, 0), (0, -0.28, 0), r1, r2)
def antebraco_campo(P):
    d = capsula(P, (0, 0, 0), (0, -0.235, 0), 0.042, 0.03)
    d = smin(d, elipsoide(P, (0, -0.285, 0.005), (0.037, 0.05, 0.018)), 0.012)                 # palma
    for i, x in enumerate((-0.022, -0.007, 0.008, 0.022)):
        L = (0.075, 0.082, 0.078, 0.065)[i]
        d = smin(d, capsula(P, (x, -0.325, 0.008), (x * 1.1, -0.325 - L * 0.8, 0.03), 0.0088, 0.0072), 0.004)
    d = smin(d, capsula(P, (-0.032, -0.27, 0.014), (-0.05, -0.33, 0.04), 0.0115, 0.0095), 0.006)  # polegar
    return d
def coxa_campo(P, r1=0.085, r2=0.06): return capsula(P, (0, 0, 0), (0, -0.42, 0.0), r1, r2)
def canela_campo(P):
    d = capsula(P, (0, 0, 0), (0, -0.39, -0.005), 0.055, 0.036)
    d = smin(d, elipsoide(P, (0, -0.395, 0.015), (0.038, 0.03, 0.05)), 0.02)
    d = smin(d, elipsoide(P, (0, -0.415, 0.07), (0.043, 0.022, 0.095)), 0.025)                 # pé
    return d
def chinelo_campo(P): return caixa_arred(P, (0, -0.437, 0.068), (0.05, 0.007, 0.13), 0.006)

def flores(v, base, cores, escala=34):
    # estampa floral: manchas redondas coloridas em grade torta
    q = v * escala; q[:, 1] += 0.5 * np.sin(q[:, 0] * 1.3)
    cel = np.floor(q); fr = q - cel - 0.5
    h = _hash(cel[:, 0].astype(np.int64), cel[:, 1].astype(np.int64), cel[:, 2].astype(np.int64), 3)
    r = np.linalg.norm(fr, axis=1)
    petala = r < 0.28 + 0.1 * np.cos(np.arctan2(fr[:, 1], fr[:, 0]) * 5)
    miolo = r < 0.09
    c = np.tile(base, (len(v), 1))
    for j, cc in enumerate(cores):
        m = petala & ((h * len(cores)).astype(int) == j)
        c[m] = cc
    c[miolo & petala] = srgb("#ffd23a")
    folha = (np.abs(fr[:, 0] + fr[:, 1] * 0.4) < 0.05) & (r > 0.3) & (r < 0.48)
    c[folha] = srgb("#2f8a4a")
    return c

def personagem(nome, mulher):
    if mulher:
        pele, pele2, labio = srgb("#c98a63"), srgb("#c0705a"), srgb("#b24a5a")
        cab_cor = srgb("#7a3b2a")
        def cabelo(P):  # cabelo curto e cacheado, avermelhado, sob o chapéu
            q = P - np.array([0, 0.2, -0.02], np.float32)
            d = elipsoide(q, (0, 0, 0), (0.091, 0.096, 0.11)) - 0.008 * (fbm3(P, 90, 3, 7) - 0.5) * 2
            d = smax(d, -(P[:, 1] - (0.142 + 0.075 * np.clip(P[:, 2] / 0.1, 0, 1) + 0.03 * np.clip((np.abs(P[:, 0]) - 0.055) / 0.02, 0, 1))), 0.01)
            return d
        chapeu_cor = srgb("#e3c78a")
        def chapeu(P):
            q = P - np.array([0, 0.262, -0.01], np.float32)
            aba = np.maximum(np.hypot(q[:, 0], q[:, 2]) - 0.19, np.abs(q[:, 1] + 0.012 * np.hypot(q[:, 0], q[:, 2]) / 0.19) - 0.0075)
            copa = elipsoide(q, (0, 0.035, 0), (0.093, 0.06, 0.105))
            return np.minimum(aba, copa)
        def cor_chapeu(v, n):
            c = np.tile(chapeu_cor, (len(v), 1)) * (0.85 + 0.25 * (np.sin(np.arctan2(v[:, 0], v[:, 2]) * 90 + np.hypot(v[:, 0], v[:, 2]) * 300) > 0))[:, None]
            fita = (np.abs(v[:, 1] - 0.274) < 0.011) & (np.hypot(v[:, 0], v[:, 2] + 0.01) < 0.1)
            c[fita] = srgb("#e8417a"); return c
        cabeca_partes(nome, True, pele, pele2, labio, cab_cor, cabelo, acessorio=[(chapeu, cor_chapeu)])
        roupa = lambda v, n: flores(v, srgb("#ff5f8a"), [srgb("#ffffff"), srgb("#ffb03a"), srgb("#7a3fd6")])
        corpo_partes(nome, True, pele, roupa, barriga=0.8, short=None, regata=None)
    else:
        pele, pele2, labio = srgb("#9a6242"), srgb("#8a4f38"), srgb("#7a4038")
        cab_cor = srgb("#1d1612")
        def cabelo(P):
            q = P - np.array([0, 0.19, -0.02], np.float32)
            d = elipsoide(q, (0, 0, 0), (0.08, 0.08, 0.1)) - 0.004
            d = smax(d, -(P[:, 1] - (0.13 + 0.06 * np.clip(P[:, 2] / 0.1, 0, 1))), 0.01)
            return d
        def bigode(P): return capsula(P, (-0.026, 0.113, 0.092), (0.026, 0.113, 0.092), 0.0075) - 0.002 * fbm3(P, 300, 2, 9)
        def bone(P):
            q = P - np.array([0, 0.205, -0.01], np.float32)
            copa = smax(elipsoide(q, (0, 0.0, 0), (0.088, 0.075, 0.1)), -(q[:, 1] + 0.005), 0.005)
            aba = caixa_arred(q, (0, -0.002, 0.13), (0.075, 0.0075, 0.06), 0.005)
            return np.minimum(copa, aba)
        def cor_bone(v, n):
            c = np.tile(srgb("#d8262a"), (len(v), 1)); c[v[:, 2] > 0.1] = srgb("#f2f0ea"); return c
        cabeca_partes(nome, False, pele, pele2, labio, cab_cor, cabelo, acessorio=[(bigode, cab_cor), (bone, cor_bone)])
        corpo_partes(nome, False, pele, None, barriga=1.0, short=srgb("#f08a1e"), regata=srgb("#f4f1e8"))

def corpo_partes(nome, mulher, pele, roupa, barriga, short, regata):
    if mulher:
        maio = lambda P: smax(tronco_campo(P, True, barriga) - 0.004, P[:, 1] - 0.45, 0.01)
        alca = lambda P: np.minimum(*[capsula(P, (0.085 * s, 0.38, 0.1), (0.13 * s, 0.53, 0.0), 0.012) for s in (1, -1)])
        partes = [(lambda P: tronco_campo(P, True, barriga), pele), (maio, roupa), (alca, roupa)]
    else:
        reg = lambda P: smax(tronco_campo(P, False, barriga) - 0.006, smax(-(P[:, 1] + 0.02), (P[:, 1] - 0.5 + 0.06 * (np.abs(P[:, 0]) > 0.12)) , 0.01), 0.01)
        sh = lambda P: smax(tronco_campo(P, False, barriga) - 0.009, (P[:, 1] - 0.03), 0.01)
        manchas = lambda v, n: regata * (1 - 0.18 * (fbm3(v, 18, 3, 21) > 0.62)[:, None])
        partes = [(lambda P: tronco_campo(P, False, barriga), pele), (reg, manchas), (sh, short)]
    c, k = compor(partes, 0.004); malha(c, (-0.3, -0.18, -0.24), (0.3, 0.62, 0.26), 0.004, k, S + f"{nome}_tronco.bin")
    malha(lambda P: braco_campo(P), (-0.08, -0.36, -0.08), (0.08, 0.08, 0.08), 0.003, lambda v, n: np.tile(pele, (len(v), 1)) * (0.93 + 0.1 * fbm3(v, 120, 2, 4)[:, None]), S + f"{nome}_braco.bin")
    malha(antebraco_campo, (-0.08, -0.45, -0.06), (0.07, 0.06, 0.08), 0.0022, lambda v, n: np.tile(pele, (len(v), 1)) * (0.93 + 0.1 * fbm3(v, 120, 2, 4)[:, None]), S + f"{nome}_antebraco.bin")
    if short is not None:
        cx, kx = compor([(lambda P: coxa_campo(P), pele), (lambda P: smax(coxa_campo(P) - 0.012, -(P[:, 1] + 0.24), 0.01), short)], 0.003)
    else:
        cx, kx = compor([(lambda P: coxa_campo(P, 0.095, 0.065), pele)], 0.003)
    malha(cx, (-0.12, -0.5, -0.12), (0.12, 0.12, 0.12), 0.0035, kx, S + f"{nome}_coxa.bin")
    cc, kc = compor([(canela_campo, pele), (chinelo_campo, srgb("#2a7ad6") if not mulher else srgb("#ffd23a"))], 0.003)
    malha(cc, (-0.08, -0.47, -0.09), (0.08, 0.06, 0.23), 0.0025, kc, S + f"{nome}_canela.bin")

# ---------------------------------------------------------------- objetos
def objetos():
    # coco verde com canudo (topo cortado), centro na origem, ~0.2 m
    def coco(P):
        d = elipsoide(P, (0, 0, 0), (0.1, 0.115, 0.1))
        d = smax(d, P[:, 1] - 0.085, 0.01)
        d = smin(d, capsula(P, (0.01, 0.06, 0.0), (0.03, 0.2, 0.02), 0.0045), 0.002)
        return d
    def cor_coco(v, n):
        c = np.tile(srgb("#5f9a2e"), (len(v), 1)) * (0.85 + 0.25 * fbm3(v, 30, 3, 2))[:, None]
        c[v[:, 1] > 0.078] = srgb("#efe6c8"); c[(v[:, 1] > 0.09)] = srgb("#ff4a7a")  # polpa e canudo
        return c
    malha(coco, (-0.12, -0.13, -0.12), (0.12, 0.22, 0.12), 0.0028, cor_coco, S + "coco.bin")
    # siri: carapaça larga, patas e duas garras (frente = +z)
    def siri(P):
        d = elipsoide(P, (0, 0, 0), (0.06, 0.022, 0.04))
        for s in (1, -1):
            d = smin(d, capsula(P, (0.05 * s, 0, 0.0), (0.075 * s, 0.005, 0.0), 0.006), 0.004)
            for k in range(3):
                a = -0.5 + k * 0.45
                p1 = (0.055 * s, -0.005, 0.02 * np.sin(a) - 0.01 * k)
                p2 = (0.095 * s, -0.025, 0.03 * np.sin(a) - 0.02 * k)
                d = np.minimum(d, capsula(P, p1, p2, 0.005, 0.003))
            d = smin(d, capsula(P, (0.035 * s, 0.0, 0.03), (0.06 * s, 0.01, 0.07), 0.009, 0.008), 0.005)   # braço da garra
            d = smin(d, elipsoide(P, (0.065 * s, 0.012, 0.09), (0.016, 0.012, 0.026)), 0.004)            # garra
            d = smax(d, -elipsoide(P, (0.065 * s, 0.012, 0.11), (0.005, 0.02, 0.012)), 0.002)           # pinça aberta
            d = np.minimum(d, capsula(P, (0.012 * s, 0.015, 0.035), (0.016 * s, 0.03, 0.04), 0.0025))     # olhos
        return d
    def cor_siri(v, n):
        c = np.tile(srgb("#d8582a"), (len(v), 1)) * (0.85 + 0.3 * fbm3(v, 60, 3, 4))[:, None]
        c[n[:, 1] < -0.3] = srgb("#f2d2a8"); c[(v[:, 1] > 0.026) & (np.abs(v[:, 0]) < 0.02)] = srgb("#141010")
        return c
    malha(siri, (-0.12, -0.04, -0.07), (0.12, 0.05, 0.13), 0.0012, cor_siri, S + "siri.bin")
    # peixe (frente = +z), ~0.3 m
    def peixe(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        d = elipsoide(P, (0, 0, 0), (0.022, 0.05, 0.13))
        cauda = smax(np.abs(x) - 0.003, np.abs(y) - (0.01 + 0.5 * np.maximum(0, -z - 0.11)), 0.002)
        cauda = smax(cauda, np.maximum(-(z + 0.11), z + 0.18), 0.003)
        d = smin(d, cauda, 0.01)
        d = smin(d, smax(np.abs(x) - 0.002, smax(y - 0.05 - 0.04 * np.exp(-((z + 0.01) / 0.05) ** 2), -(y - 0.03), 0.002), 0.003), 0.005)  # barbatana
        return d
    def cor_peixe(v, n):
        c = np.tile(srgb("#b7c3cc"), (len(v), 1)); c[v[:, 1] > 0.01] = srgb("#4f6a82")
        c[(np.hypot(v[:, 1] - 0.012, v[:, 2] - 0.095) < 0.008)] = srgb("#101418")
        return c * (0.85 + 0.3 * fbm3(v, 80, 2, 3))[:, None]
    malha(peixe, (-0.04, -0.08, -0.2), (0.04, 0.11, 0.15), 0.0026, cor_peixe, S + "peixe.bin")

if __name__ == "__main__":
    q = sys.argv[1:] or ["cida", "vend", "obj"]
    if "cida" in q: personagem("cida", True)
    if "vend" in q: personagem("vend", False)
    if "obj" in q: objetos()
