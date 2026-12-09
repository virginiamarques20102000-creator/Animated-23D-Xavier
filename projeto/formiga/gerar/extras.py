# Tênis de criança e joaninha em SDF (unidade = mm). Frente = -z, cima = +y, origem no chão.
import numpy as np
from sdf import *
OUT = "../cena/assets/malhas/"

# ---------- tênis ----------
def pegada(x, z, enc=0.0):
    a = np.sqrt((x / (36 - enc)) ** 2 + ((z + 40) / (54 - enc)) ** 2) - 1
    b = np.sqrt((x / (32 - enc)) ** 2 + ((z - 46) / (46 - enc)) ** 2) - 1
    k = 0.9; h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1); d = b * (1 - h) + a * h - k * h * (1 - h)
    return d * 30
def altura(z): return 30 + 55 * np.clip((z + 40) / 90, 0, 1) ** 0.9          # cano sobe do bico ao calcanhar
LZ = [-22 + 8 * i for i in range(5)]
def cadarcos(P):
    cad = [capsula(P, (-18, altura(z) + 1.5, z), (18, altura(z) + 1.5, z), 2.2) for z in LZ]
    zt = LZ[-1]; yt = altura(zt) + 2.5
    cad.append(capsula(P, (0, yt, zt), (-13, yt + 7, zt + 10), 2.1)); cad.append(capsula(P, (0, yt, zt), (14, yt + 5, zt + 12), 2.1))
    cad.append(capsula(P, (-13, yt + 7, zt + 10), (-6, yt + 2, zt + 14), 2.0)); cad.append(capsula(P, (14, yt + 5, zt + 12), (6, yt + 1, zt + 15), 2.0))
    return np.min(np.stack(cad), 0)
def tenis(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    sola = np.maximum(pegada(x, z), np.maximum(-y, y - 15)) - 1.5
    sulco = (np.abs(np.sin(z * 0.42 + 2.2 * np.sin(x * 0.12))) < 0.33) & (y < 3.0)          # sulcos em onda
    sola = sola + 2.2 * sulco
    cab = np.maximum(pegada(x, z, 2.5), np.maximum(12 - y, y - altura(z)))
    cab = smax(cab, elipsoide(P, (0, 6, 4), (36, 90, 118)), 8) - 4
    cab = smax(cab, -elipsoide(P, (0, 94, 44), (20, 16, 26)), 3)           # boca do tênis
    lingua = np.maximum(capsula(P, (0, altura(-14) + 2, -14), (0, altura(40) + 6, 40), 5), np.abs(x) - 15)
    d = smin(sola, cab, 2.0); d = smin(d, lingua, 3); d = np.minimum(d, cadarcos(P))
    return d

def cor_tenis(v, n):
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    rosa, branco, azul, amarelo, roxo = srgb("#ff4f9a"), srgb("#f4f1ec"), srgb("#3ea8ff"), srgb("#ffd23a"), srgb("#8a52ff")
    c = np.tile(azul, (len(v), 1))
    faixa = (np.abs(y - (24 + 0.25 * (z + 40))) < 5) & (np.abs(x) > 18)
    c[faixa] = amarelo
    c[(y > altura(z) - 8) & (z > 30)] = roxo                                # gola acolchoada
    c[(y < 17)] = branco
    c[(y < 7)] = rosa
    c[cadarcos(v) < 0.4] = srgb("#fff3c4")
    return c * (0.92 + 0.08 * fbm3(v, 0.3, 2, 9))[:, None]
malha(tenis, (-42, -3, -100), (42, 100, 98), 0.55, cor_tenis, OUT + "tenis.bin")

# ---------- joaninha ----------
def joaninha(P):
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    cas = elipsoide(P, (0, 1.2, 0.4), (2.6, 2.4, 3.2)); cas = np.maximum(cas, 1.1 - y)
    cab = elipsoide(P, (0, 1.6, -2.7), (1.3, 0.95, 0.9))
    return smin(cas, cab, 0.3) + 0.03 * (np.abs(x) < 0.05) * (z > -2) * (y > 2)
def cor_joaninha(v, n):
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    c = np.tile(srgb("#e3241a"), (len(v), 1))
    pts = [(1.2, 3.0, -0.6), (-1.2, 3.0, -0.6), (1.6, 2.2, 1.6), (-1.6, 2.2, 1.6), (0.8, 2.6, 2.6), (-0.8, 2.6, 2.6), (0, 3.4, -1.6)]
    for p in pts:
        c[np.linalg.norm(v - np.array(p), axis=1) < 0.62] = srgb("#120f10")
    c[np.abs(x) < 0.06] = srgb("#120f10")
    cab = z < -1.9; c[cab] = srgb("#141214")
    c[cab & (np.abs(np.abs(x) - 0.75) < 0.3) & (y > 1.6) & (z > -2.6)] = srgb("#f2efe8")
    c[y < 1.15] = srgb("#141214")
    return c
malha(joaninha, (-2.8, 0.9, -3.8), (2.8, 3.8, 3.8), 0.03, cor_joaninha, OUT + "joaninha.bin")
