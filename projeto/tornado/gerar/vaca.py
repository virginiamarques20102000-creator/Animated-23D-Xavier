# Vaca holandesa (SDF). x = frente, y = cima. Peças: corpo (com cabeça), 4 pernas (pivô no topo), rabo.
import numpy as np
from sdf import *

def corpo(P):
    d = elipsoide(P, (0.0, 1.17, 0), (0.95, 0.42, 0.37))                       # barril
    d = smin(d, elipsoide(P, (0.55, 1.2, 0), (0.48, 0.47, 0.33)), 0.15)        # peito/paleta
    d = smin(d, elipsoide(P, (-0.62, 1.28, 0), (0.42, 0.38, 0.33)), 0.15)      # garupa
    d = smin(d, esfera(P, (-0.72, 1.5, 0.22), 0.09), 0.1); d = smin(d, esfera(P, (-0.72, 1.5, -0.22), 0.09), 0.1)  # ossos do quadril
    d = smin(d, capsula(P, (-0.85, 1.52, 0), (0.55, 1.5, 0), 0.08), 0.18)       # espinha
    d = smin(d, capsula(P, (0.75, 1.32, 0), (1.12, 1.42, 0), 0.26, 0.2), 0.12)  # pescoço
    d = smin(d, elipsoide(P, (0.88, 1.0, 0), (0.28, 0.22, 0.11)), 0.1)         # barbela
    # cabeça
    d = smin(d, elipsoide(P, (1.27, 1.46, 0), (0.22, 0.22, 0.19)), 0.08)
    d = smin(d, capsula(P, (1.3, 1.42, 0), (1.6, 1.2, 0), 0.155, 0.125), 0.08)
    d = smin(d, elipsoide(P, (1.62, 1.17, 0), (0.09, 0.1, 0.125)), 0.04)       # focinho
    for s in (1, -1):
        d = smin(d, elipsoide(P, (1.33, 1.5, 0.12 * s), (0.06, 0.05, 0.05)), 0.03)  # arcos dos olhos
        q = (P - np.array([1.2, 1.58, 0.22 * s], np.float32)) @ rotx(-0.5 * s) @ rotz(0.25)
        d = smin(d, elipsoide(q, (0, 0, 0.06 * s), (0.05, 0.022, 0.1)), 0.02)    # orelhas
        d = smin(d, capsula(P, (1.2, 1.63, 0.1 * s), (1.18, 1.7, 0.2 * s), 0.025, 0.012), 0.02)  # chifrinhos
        d = smax(d, -esfera(P, (1.69, 1.19, 0.045 * s), 0.022), 0.01)                # narinas
    # úbere e tetas
    d = smin(d, elipsoide(P, (-0.42, 0.78, 0), (0.24, 0.16, 0.19)), 0.08)
    for x in (-0.5, -0.34):
        for z in (-0.07, 0.07): d = smin(d, capsula(P, (x, 0.68, z), (x, 0.6, z), 0.018, 0.014), 0.02)
    return d

def perna(P, tras):
    # topo em (0,0,0), casco no chão em y = -1.02
    jo = (0.02 if tras else 0.0, -0.55, 0.0) if not tras else (-0.06, -0.5, 0.0)
    d = capsula(P, (0, 0.05, 0), jo, 0.16 if tras else 0.15, 0.085)
    if tras: d = smin(d, elipsoide(P, (-0.02, -0.08, 0), (0.2, 0.28, 0.12)), 0.06)    # coxa
    d = smin(d, esfera(P, jo, 0.085), 0.04)
    d = smin(d, capsula(P, jo, (0.02, -0.9, 0), 0.068, 0.058), 0.04)
    d = smin(d, esfera(P, (0.02, -0.9, 0), 0.06), 0.02)
    d = smin(d, elipsoide(P, (0.045, -0.975, 0), (0.085, 0.055, 0.075)), 0.03)  # casco
    return d

def rabo(P):
    d = capsula(P, (0, 0, 0), (-0.04, -0.75, 0), 0.035, 0.018)
    return smin(d, elipsoide(P, (-0.04, -0.85, 0), (0.05, 0.14, 0.05)), 0.03)

BR, PR, ROSA, CASCO = srgb("#ebe7df"), srgb("#1c1a19"), srgb("#d8a3a0"), srgb("#2e2925")
def manchas(v, sem=3):
    m = fbm3(v + np.array([0, 0, 0.0], np.float32), 2.2, 4, sem) + 0.25 * fbm3(v, 9, 2, sem + 9) - 0.12
    return np.clip((m - 0.5) * 18, 0, 1)
def cor_corpo(v, n):
    pr = manchas(v)
    cab = np.clip((v[:, 0] - 1.0) * 6, 0, 1); faixa = np.exp(-(v[:, 2] / 0.045) ** 2) * (v[:, 1] > 1.25)   # cabeça preta com mancha branca no meio
    pr = np.maximum(pr * (1 - cab), cab * (1 - faixa))
    c = BR * (1 - pr[:, None]) + PR * pr[:, None]
    foc = np.clip((v[:, 0] - 1.52) * 14, 0, 1)[:, None]; c = c * (1 - foc) + ROSA * 0.8 * foc
    ub = np.clip(1 - np.linalg.norm((v - np.array([-0.42, 0.74, 0])) / np.array([0.3, 0.2, 0.24]), axis=1), 0, 1)[:, None] ** 0.3 * (v[:, 1:2] < 0.9)
    c = c * (1 - ub) + ROSA * ub
    chif = ((v[:, 1] > 1.64) & (v[:, 0] > 1.1) & (v[:, 0] < 1.3))[:, None]; c = np.where(chif, srgb("#d8cdb0"), c)
    pelo = fbm3(v, 60, 2, 21)[:, None]; return c * (0.9 + 0.15 * pelo)
def cor_perna(sem):
    def f(v, n):
        pr = manchas(v + np.array([sem * 3.1, 0, 0], np.float32), 3 + sem) * np.clip((v[:, 1] + 0.45) * 8, 0, 1)
        c = BR * (1 - pr[:, None]) + PR * pr[:, None]
        cas = (v[:, 1] < -0.935)[:, None]; c = np.where(cas, CASCO, c)
        return c * (0.9 + 0.15 * fbm3(v, 60, 2, 22)[:, None])
    return f
def cor_rabo(v, n):
    c = np.tile(BR, (len(v), 1)); return np.where((v[:, 1] < -0.7)[:, None], PR * 1.2, c)

if __name__ == "__main__":
    S = "../cena/assets/malhas/"
    malha(corpo, (-1.05, 0.5, -0.5), (1.78, 1.82, 0.5), 0.011, cor_corpo, S + "vaca_corpo.bin")
    malha(lambda P: perna(P, False), (-0.2, -1.1, -0.2), (0.25, 0.25, 0.2), 0.007, cor_perna(0), S + "vaca_perna_f.bin")
    malha(lambda P: perna(P, True), (-0.3, -1.1, -0.2), (0.25, 0.3, 0.2), 0.007, cor_perna(1), S + "vaca_perna_t.bin")
    malha(rabo, (-0.15, -1.05, -0.1), (0.1, 0.06, 0.1), 0.006, cor_rabo, S + "vaca_rabo.bin")
