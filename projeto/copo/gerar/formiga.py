# Formiga em SDF (unidade = milímetro). Frente = -z, cima = +y.
# corpo.bin: cabeça + tórax + pecíolo + gáster (cor em tons de cinza: o JS tinge com a cor de cada formiga)
# peças unitárias (eixo +y de 0 a 1, escaladas no JS): coxa, femur, tibia, tarso, escapo, funiculo, mandibula
import numpy as np, sys
from sdf import *
OUT = "../cena/assets/malhas/"

def cinza(v): return np.repeat(v[:, None], 3, 1)

# ---------- corpo ----------
def corpo(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    # cabeça em forma de coração (dois lóbulos atrás em cima)
    cab = elipsoide(P, (0, 1.62, -2.55), (0.82, 0.74, 0.78))
    lob = np.minimum(esfera(P, (0.36, 1.86, -2.25), 0.48), esfera(P, (-0.36, 1.86, -2.25), 0.48))
    cab = smin(cab, lob, 0.25)
    cab = smax(cab, -esfera(P, (0, 2.42, -2.0), 0.22), 0.12)          # sulco entre os lóbulos
    clip = elipsoide(P, (0, 1.32, -3.22), (0.42, 0.22, 0.25))           # clípeo (na frente, embaixo)
    cab = smin(cab, clip, 0.18)
    # pescoço + tórax (mesossoma) com pronoto alto
    pesc = capsula(P, (0, 1.52, -1.95), (0, 1.5, -1.5), 0.26)
    pron = elipsoide(P, (0, 1.64, -1.25), (0.56, 0.52, 0.6))
    meso = capsula(P, (0, 1.55, -0.95), (0, 1.38, 0.05), 0.44, 0.36)
    prop = elipsoide(P, (0, 1.48, 0.12), (0.36, 0.38, 0.36))
    tor = smin(smin(pron, meso, 0.22), prop, 0.18)
    tor = smax(tor, -esfera(P, (0, 2.25, -0.55), 0.3), 0.15)            # sela entre pronoto e propódeo
    # pecíolo (nó)
    pec = smin(capsula(P, (0, 1.32, 0.35), (0, 1.3, 0.75), 0.11), elipsoide(P, (0, 1.52, 0.55), (0.16, 0.26, 0.1)), 0.1)
    # gáster com segmentos
    gz = z - 1.75
    gas = elipsoide(P, (0, 1.52, 1.75), (0.86, 0.78, 1.12))
    seg = 0.025 * np.cos(np.clip(gz, -1.2, 1.2) * 9.0) * (gz > -0.9)
    gas = gas + seg
    d = smin(cab, pesc, 0.12); d = smin(d, tor, 0.12); d = smin(d, pec, 0.08); d = smin(d, gas, 0.1)
    # micro-relevo (pontuação da cutícula)
    return d + 0.006 * (ruido3(P, 22.0, 3) - 0.5)

def cor_corpo(v, n):
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    b = 0.78 + 0.12 * fbm3(v, 1.5, 3, 7)
    b = b * (0.82 + 0.18 * np.clip(n[:, 1] * 0.5 + 0.5, 0, 1))          # barriga um pouco mais escura
    gz = z - 1.75
    faixa = (np.cos(np.clip(gz, -1.2, 1.2) * 9.0) > 0.9) & (gz > -0.9)  # bordas claras dos segmentos
    b = np.where(faixa, b * 1.1, b)
    b = np.where(z > 0.95, b * 0.85, b)                                 # gáster um tom mais escuro
    return cinza(np.clip(b, 0, 1))

malha(corpo, (-1.05, 0.65, -3.6), (1.05, 2.5, 3.05), 0.028, cor_corpo, OUT + "corpo.bin")

# ---------- peças unitárias ----------
def peca(nome, campo, raio, voxel=0.012, cor=0.8):
    lo, hi = (-raio - 0.05, -0.08, -raio - 0.05), (raio + 0.05, 1.08, raio + 0.05)
    malha(campo, lo, hi, voxel, lambda v, n: cinza(cor * (0.9 + 0.1 * fbm3(v, 6, 2, 3))), OUT + nome + ".bin")

def eixoY(P, a, b, r1, r2): return capsula(P, (0, a, 0), (0, b, 0), r1, r2)
# coxa: curta e grossa
peca("coxa", lambda P: smin(eixoY(P, 0.12, 0.88, 0.22, 0.17), esfera(P, (0, 0.15, 0), 0.24), 0.08), 0.27)
# fêmur: achatado, engrossa no meio, joelho no fim
def femur(P):
    q = P * np.array([1.0, 1.0, 1.35], np.float32)
    d = eixoY(q, 0.04, 0.96, 0.075, 0.06)
    d = smin(d, elipsoide(P, (0, 0.42, 0), (0.095, 0.36, 0.075)), 0.05)
    d = smin(d, esfera(P, (0, 0.97, 0), 0.07), 0.03)
    return d
peca("femur", femur, 0.12, 0.008)
# tíbia: fina, alarga até o fim, com espora
def tibia(P):
    d = eixoY(P, 0.03, 0.96, 0.042, 0.06)
    d = smin(d, capsula(P, (0.0, 0.9, 0.0), (0.03, 1.02, 0.03), 0.018, 0.006), 0.02)
    return d
peca("tibia", tibia, 0.09, 0.007)
# tarso: 5 contas + 2 garras
def tarso(P):
    d = 1e9; y0 = 0.0
    for i, L in enumerate([0.36, 0.17, 0.14, 0.12, 0.16]):
        r = 0.04 - i * 0.004
        d = smin(d, capsula(P, (0, y0 + 0.01, 0), (0, y0 + L - 0.01, 0), r * 0.8, r), 0.012); y0 += L
    for s in (-1, 1):
        d = smin(d, capsula(P, (0, 0.95, 0), (0.035 * s, 1.03, -0.03), 0.012, 0.004), 0.01)
    return d
peca("tarso", tarso, 0.08, 0.0055)
# escapo da antena: fino e reto, engrossa na ponta
peca("escapo", lambda P: smin(eixoY(P, 0.03, 0.97, 0.035, 0.05), esfera(P, (0, 0.03, 0), 0.06), 0.02), 0.08, 0.006)
# funículo: 9 contas, as 3 últimas formam a clava
def funiculo(P):
    d = 1e9; y0 = 0.0; Ls = [0.12, 0.08, 0.08, 0.08, 0.08, 0.09, 0.13, 0.14, 0.2]
    for i, L in enumerate(Ls):
        r = 0.035 if i < 6 else 0.035 + 0.018 * (i - 5)
        d = smin(d, elipsoide(P, (0, y0 + L / 2, 0), (r, L / 2 + 0.008, r)), 0.012); y0 += L
    return d
peca("funiculo", funiculo, 0.1, 0.006)
# mandíbula direita (plana, curva para dentro, com dentes). y = comprimento; dentes para -x.
def mandibula(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    curva = 0.28 * y * y                                  # arco para dentro (-x)
    q = np.stack([x + curva, y, z * 2.6], -1).astype(np.float32)
    d = capsula(q, (0, 0.05, 0), (0, 0.92, 0), 0.11, 0.035)
    serra = 0.025 * np.maximum(0, np.sin(y * 34)) * (y > 0.25)          # dentes na borda interna
    dentro = np.clip((-(x + curva) - 0.02) * 30, 0, 1)
    return d - serra * dentro
malha(mandibula, (-0.45, -0.1, -0.1), (0.2, 1.05, 0.1), 0.007, lambda v, n: cinza(0.62 + 0.1 * fbm3(v, 8, 2, 4)), OUT + "mandibula.bin")
