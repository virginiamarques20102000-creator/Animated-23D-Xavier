# Cabeça do Tio (com boca aberta e cavidade da boca por dentro) e mão segurando o copo. Unidade = mm.
# Cabeça: origem no centro da boca, +y para cima, o rosto olha para -z.
# Mão: no referencial do copo (eixo +y, base em y=0, raio externo 38), palma no lado +z.
import numpy as np, sys
from sdf import *
OUT = "../cena/assets/malhas/"

def cabeca(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    cr = elipsoide(P, (0, 88, 88), (78, 100, 100))
    face = elipsoide(P, (0, 22, 52), (60, 76, 68))
    d = smin(cr, face, 22)
    d = smin(d, elipsoide(P, (0, -36, 6), (27, 21, 22)), 14)                       # queixo
    for s in (-1, 1):
        d = smin(d, elipsoide(P, (42 * s, 36, 14), (24, 26, 22)), 14)              # bochechas
        d = smin(d, elipsoide(P, (77 * s, 70, 78), (11, 30, 19)), 6)               # orelhas
        d = smax(d, -esfera(P, (30 * s, 78, -6), 16.5), 7)                         # órbitas
    for s_ in (-1, 1): d = smin(d, capsula(P, (10 * s_, 95, -13), (46 * s_, 93, -3), 7), 10)   # arco das sobrancelhas
    nariz = capsula(P, (0, 80, -13), (0, 40, -34), 8, 13)
    for s in (-1, 1): nariz = smin(nariz, elipsoide(P, (13 * s, 37, -22), (9, 8, 9)), 5)
    d = smin(d, nariz, 8)
    for s in (-1, 1): d = smax(d, -elipsoide(P, (6.5 * s, 31, -27), (3.4, 2.4, 4)), 1.5)   # narinas
    # lábios
    W = P.copy(); W[:, 2] = z - 0.014 * x * x                                     # lábios acompanham a curva do rosto
    d = smin(d, elipsoide(W, (0, 7.0, -8), (29, 7.5, 9)) - 0.9 * np.exp(-(x / 6) ** 2) * (y > 6), 6)
    d = smin(d, elipsoide(W, (0, -8.5, -7), (26, 9, 10)), 6)
    # abertura entre os lábios + cavidade da boca + garganta
    abre = elipsoide(W, (0, -0.5, -10), (22, 4.0, 30))
    cav = elipsoide(P, (0, -2, 44), (38, 24, 52))
    gar = capsula(P, (0, -6, 78), (0, -95, 96), 17)
    oco = smin(smin(abre, cav, 8), gar, 12)
    d = smax(d, -oco, 3)
    # língua e dentes (sólidos dentro da boca)
    lingua = elipsoide(P, (0, -17, 42), (27, 11, 44)) + 0.6 * (np.cos(x * 0.5) > 0.95) * 0
    lingua = smax(lingua, -elipsoide(P, (0, -6, 40), (4, 3, 36)), 2)              # sulco do meio
    d = smin(d, lingua, 5)
    dentes = 1e9
    for i in range(-5, 6):
        a = i * 0.21; cx, cz = 25 * np.sin(a), 30 - 25 * np.cos(a)
        w = 4.2 if abs(i) < 2 else 3.6
        for (y0, y1) in ((3.5, 12), (-12, -3.5)):
            dentes = np.minimum(dentes, caixa_arred(P, (cx, (y0 + y1) / 2, cz), (w, (y1 - y0) / 2, 3.2), 1.6, roty(-a)))
    d = np.minimum(d, dentes)
    return d + 0.12 * (ruido3(P, 0.9, 3) - 0.5)

def cor_cabeca(v, n):
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    pele = srgb("#d9906a"); c = np.tile(pele, (len(v), 1))
    var = fbm3(v, 0.08, 4, 5); c *= (0.9 + 0.16 * var)[:, None]
    rosado = np.exp(-(((np.abs(x) - 40) / 22) ** 2 + ((y - 32) / 22) ** 2 + ((z - 10) / 25) ** 2))
    rosado += np.exp(-((x / 14) ** 2 + ((y - 42) / 16) ** 2 + ((z + 28) / 14) ** 2))
    c = c * (1 - 0.35 * rosado[:, None]) + srgb("#d0584a") * 0.35 * rosado[:, None]
    zl = z - 0.014 * x * x
    labio = (((x / 30) ** 2 + ((y + 0.5) / 16.5) ** 2) < 1) & (zl < 3) & (zl > -22)
    c[labio] = srgb("#b85a55") * (0.92 + 0.1 * var[labio])[:, None]
    dentro = (z > 2) & (np.abs(y) < 40) & (np.abs(x) < 42) & (n[:, 2] < 0.6) | (z > 60) & (y < -10)
    interno = (z > -2) & (np.abs(x) < 40) & (y < 26) & (y > -30) & (((x / 40) ** 2 + ((y + 2) / 26) ** 2 + ((z - 44) / 54) ** 2) < 1.15)
    garg = (z > 60) & (y < 5) & (np.abs(x) < 24)
    m = interno | garg
    c[m] = srgb("#9a3040") * (0.85 + 0.2 * fbm3(v[m], 0.3, 3, 8))[:, None]
    lin = (((x / 27) ** 2 + ((y + 17) / 11) ** 2 + ((z - 42) / 44) ** 2) < 1.12) & (z > 0)
    c[lin] = srgb("#e06a78") * (0.85 + 0.25 * fbm3(v[lin], 0.6, 3, 9))[:, None]
    den = np.zeros(len(v), bool)
    for i in range(-5, 6):
        a = i * 0.21; cx, cz = 25 * np.sin(a), 30 - 25 * np.cos(a)
        den |= (np.hypot(x - cx, z - cz) < 5.2) & (np.abs(y) > 3.2) & (np.abs(y) < 12.5)
    c[den] = srgb("#f1ead8")
    c[(z > 70) & (y < -20) & (np.abs(x) < 20)] *= 0.25                              # garganta escura
    cabelo = (y > 118 - 30 * np.clip((z - 30) / 80, 0, 1)) & (z > 25 + 0.3 * np.maximum(0, 150 - y)) | ((np.abs(x) > 62) & (y > 78) & (y < 118) & (z > 55))
    c[cabelo] = srgb("#3a2a22") * (0.8 + 0.4 * fbm3(v[cabelo], 0.5, 3, 12))[:, None]
    return c

def mao(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    R = 38.0
    def ang(phi, r, h): return (r * np.sin(phi), h, r * np.cos(phi))
    palma = elipsoide(P, ang(0.0, R + 13, 36), (36, 40, 14))
    d = palma
    for k, (h, comp) in enumerate([(60, 1.0), (44, 1.08), (28, 1.02), (13, 0.85)]):
        r0 = 8.6 - 0.5 * k
        pts = [ang(-0.25 - j * 0.45 * comp, R + r0 + 0.6, h - 1.5 * j) for j in range(5)]
        for j in range(4):
            d = smin(d, capsula(P, pts[j], pts[j + 1], r0 - 0.4 * j, r0 - 0.4 * (j + 1)), 3)
    pts = [ang(0.45, R + 22, 22), ang(0.75, R + 14, 32), ang(1.05, R + 9.5, 40), ang(1.3, R + 9, 44)]
    for j in range(3): d = smin(d, capsula(P, pts[j], pts[j + 1], 12 - 1.5 * j, 10.5 - 1.5 * j), 5)
    antebraco = capsula(P, ang(0.05, R + 22, 30), (8, 5, R + 190), 25, 31)
    d = smin(d, antebraco, 12)
    d = smax(d, -(np.hypot(x, z) - (R + 0.3)), 1.5)                                # não atravessa o vidro
    return d + 0.08 * (ruido3(P, 1.2, 4) - 0.5)

def cor_mao(v, n):
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    c = np.tile(srgb("#d48c66"), (len(v), 1)) * (0.9 + 0.15 * fbm3(v, 0.1, 4, 6))[:, None]
    r = np.hypot(x, z); phi = np.arctan2(x, z)
    junta = (np.cos(phi * 10) > 0.93) & (r < 52)
    c[junta] *= 0.9
    # unhas na ponta dos dedos
    for k, (h, comp) in enumerate([(60, 1.0), (44, 1.08), (28, 1.02), (13, 0.85)]):
        p_end = -0.25 - 4 * 0.45 * comp
        m = (np.abs(phi - p_end) < 0.2) & (np.abs(y - (h - 6)) < 6) & (r > 42)
        c[m] = srgb("#efc3b0")
    # manga da camisa no antebraço
    m = z > 150; c[m] = srgb("#2f6fd6") * (0.9 + 0.1 * (np.sin(x[m] * 0.4) > 0))[:, None]
    return c

if "cabeca" in sys.argv or len(sys.argv) == 1:
    malha(cabeca, (-92, -70, -48), (92, 192, 192), 0.8, cor_cabeca, OUT + "cabeca.bin")
if "mao" in sys.argv or len(sys.argv) == 1:
    malha(mao, (-70, -10, -50), (70, 110, 240), 0.8, cor_mao, OUT + "mao.bin")
