# Dona Neide (SDF): senhora de roupão rosa, cabelo grisalho armado. Peças: cabeça (origem na base do pescoço),
# corpo em pé (origem nos pés), corpo sentado (origem no assento), braço (ombro na origem), antebraço+mão (cotovelo na origem).
import numpy as np
from sdf import *

PELE, PELE2, LABIO = srgb("#d9a88e"), srgb("#c98d76"), srgb("#a85a5a")
CABELO, ROUPAO, ROUPAO2, MEIA, CHINELO, SOBR = srgb("#c9c4bd"), srgb("#c97f98"), srgb("#e9b8c6"), srgb("#c9a690"), srgb("#e7a3b8"), srgb("#8a8580")

def pecas_compor(partes, k=0.01):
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

def cabeca():
    Y = 0.0  # base do pescoço
    def pele(P):
        d = capsula(P, (0, Y - 0.02, -0.005), (0, Y + 0.09, 0.0), 0.048)
        d = smin(d, elipsoide(P, (0, Y + 0.19, -0.005), (0.073, 0.09, 0.095)), 0.02)       # crânio
        d = smin(d, elipsoide(P, (0, Y + 0.12, 0.025), (0.062, 0.07, 0.068)), 0.02)       # rosto/maxilar
        d = smin(d, esfera(P, (0, Y + 0.065, 0.058), 0.024), 0.02)                         # queixo
        d = smin(d, elipsoide(P, (0, Y + 0.075, 0.03), (0.05, 0.03, 0.04)), 0.02)          # papada
        for s in (1, -1):
            d = smin(d, esfera(P, (0.038 * s, Y + 0.125, 0.062), 0.026), 0.015)            # bochechas
            d = smin(d, elipsoide(P, (0.074 * s, Y + 0.155, 0.0), (0.011, 0.03, 0.019)), 0.008)  # orelhas
            d = smax(d, -esfera(P, (0.031 * s, Y + 0.163, 0.088), 0.016), 0.006)           # órbitas
        d = smin(d, capsula(P, (-0.035, Y + 0.178, 0.078), (0.035, Y + 0.178, 0.078), 0.012), 0.012)  # sobrancelhas (osso)
        d = smin(d, capsula(P, (0, Y + 0.165, 0.088), (0, Y + 0.13, 0.105), 0.01, 0.014), 0.01)       # nariz
        d = smin(d, esfera(P, (0, Y + 0.128, 0.104), 0.014), 0.006)
        for s in (1, -1): d = smin(d, esfera(P, (0.012 * s, Y + 0.124, 0.096), 0.01), 0.005)        # asas do nariz
        d = smin(d, elipsoide(P, (0, Y + 0.098, 0.083), (0.02, 0.006, 0.009)), 0.006)                 # lábios
        return d
    def cor_pele(v, n):
        c = np.tile(PELE, (len(v), 1))
        lab = np.clip(1 - np.linalg.norm((v - np.array([0, 0.098, 0.088])) / np.array([0.024, 0.009, 0.012]), axis=1), 0, 1)[:, None] ** 0.5
        boch = np.clip(1 - np.linalg.norm((v - np.array([0, 0.125, 0.07]) - np.array([1, 0, 0]) * np.sign(v[:, :1]) * 0.04) / 0.03, axis=1), 0, 1)[:, None]
        sob = np.clip(1 - np.abs(v[:, 1:2] - 0.184) / 0.005, 0, 1) * (np.abs(v[:, 0:1]) > 0.012) * (np.abs(v[:, 0:1]) < 0.05) * (v[:, 2:3] > 0.07)
        c = c * (1 - 0.35 * boch) + PELE2 * 0.35 * boch
        c = c * (1 - 0.85 * lab) + LABIO * 0.85 * lab
        return c * (1 - sob * 0.8) + SOBR * sob * 0.8
    def cabelo(P):
        q = P - np.array([0, 0.205, -0.018], np.float32)
        d = elipsoide(q, (0, 0, 0), (0.09, 0.085, 0.107)) - 0.006 * (fbm3(P, 120, 2, 7) - 0.5) * 2
        d = smax(d, -(P[:, 1] - (0.15 + 0.07 * np.clip(P[:, 2] / 0.1, 0, 1) + 0.02 * (np.abs(P[:, 0]) > 0.06))), 0.01)
        return d
    return pecas_compor([(pele, cor_pele), (cabelo, CABELO)], 0.006)

def tronco(P, oy):  # oy: deslocamento vertical (em pé = 0, sentada = -0.78)
    Q = P - np.array([0, oy, 0], np.float32)
    d = elipsoide(Q, (0, 1.15, 0), (0.165, 0.18, 0.115))
    d = smin(d, elipsoide(Q, (0, 0.99, 0.025), (0.18, 0.15, 0.14)), 0.05)
    d = smin(d, elipsoide(Q, (0, 0.88, -0.01), (0.2, 0.13, 0.14)), 0.05)
    for s in (1, -1):
        d = smin(d, elipsoide(Q, (0.065 * s, 1.11, 0.075), (0.07, 0.07, 0.06)), 0.03)
        d = smin(d, esfera(Q, (0.17 * s, 1.24, 0), 0.062), 0.05)
    d = smin(d, capsula(Q, (0, 1.26, 0), (0, 1.33, 0), 0.05), 0.03)  # pescoço até a base da cabeça
    # gola xale do roupão
    for s in (1, -1): d = smin(d, capsula(Q, (0.07 * s, 1.3, -0.02), (0.02 * s, 1.0, 0.14), 0.025), 0.02)
    return d
def cor_roupao(v, n):
    c = np.tile(ROUPAO, (len(v), 1))
    gola = np.zeros(len(v), bool)
    yy = v[:, 1] - (v[:, 1] > 0.6) * 0  # mesma regra nos dois corpos (usa distância da linha da gola no plano xz)
    faixa = (np.abs(v[:, 1] - 0.98) < 0.025)[:, None] * (v[:, 2:3] > -0.3)
    c = c * (1 - 0.25 * faixa)
    return c * (0.9 + 0.12 * fbm3(v, 220, 2, 33)[:, None])  # felpa
def corpo_pe():
    def roupa(P):
        d = tronco(P, 0)
        q = P.copy(); q[:, 0] /= 1.15
        d = smin(d, capsula(q, (0, 0.92, -0.005), (0, 0.33, 0.0), 0.16, 0.205), 0.06)   # saia do roupão
        return d
    def pernas(P):
        d = None
        for s in (1, -1):
            x = capsula(P, (0.08 * s, 0.36, 0.0), (0.08 * s, 0.08, 0.0), 0.05, 0.038); d = x if d is None else np.minimum(d, x)
        return d
    def chinelos(P):
        d = None
        for s in (1, -1):
            x = elipsoide(P, (0.085 * s, 0.04, 0.04), (0.055, 0.042, 0.12)) - 0.004 * fbm3(P, 150, 2, 9); d = x if d is None else np.minimum(d, x)
        return d
    return pecas_compor([(roupa, cor_roupao), (pernas, MEIA), (chinelos, CHINELO)], 0.012)
def corpo_sentada():
    def roupa(P):
        d = tronco(P, -0.78)
        d = smin(d, elipsoide(P, (0, 0.11, 0.18), (0.22, 0.115, 0.3)), 0.06)   # colo coberto pelo roupão
        d = smin(d, elipsoide(P, (0, 0.0, 0.43), (0.2, 0.17, 0.09)), 0.04)     # barra caindo nos joelhos
        return d
    def pernas(P):
        d = None
        for s in (1, -1):
            x = capsula(P, (0.085 * s, 0.02, 0.44), (0.09 * s, -0.34, 0.46), 0.048, 0.037); d = x if d is None else np.minimum(d, x)
        return d
    def chinelos(P):
        d = None
        for s in (1, -1):
            x = elipsoide(P, (0.09 * s, -0.37, 0.52), (0.055, 0.042, 0.12)) - 0.004 * fbm3(P, 150, 2, 9); d = x if d is None else np.minimum(d, x)
        return d
    return pecas_compor([(roupa, cor_roupao), (pernas, MEIA), (chinelos, CHINELO)], 0.012)
def braco():
    return (lambda P: capsula(P, (0, 0, 0), (0, -0.27, 0), 0.058, 0.052)), (lambda v, n: cor_roupao(v, n))
def antebraco():
    def manga(P):
        q = P.copy(); return capsula(q, (0, 0.0, 0), (0, -0.13, 0.0), 0.052, 0.064) if True else 0
    def pele(P):
        d = capsula(P, (0, -0.08, 0), (0, -0.235, 0), 0.034, 0.027)
        d = smin(d, elipsoide(P, (0, -0.285, 0.005), (0.036, 0.05, 0.017)), 0.012)
        for i, x in enumerate((-0.022, -0.007, 0.008, 0.022)):
            L = (0.075, 0.082, 0.078, 0.065)[i]
            d = smin(d, capsula(P, (x, -0.325, 0.008), (x * 1.1, -0.325 - L * 0.8, 0.03), 0.0085, 0.007), 0.004)
        d = smin(d, capsula(P, (-0.032, -0.27, 0.012), (-0.05, -0.33, 0.035), 0.011, 0.009), 0.006)
        return d
    return pecas_compor([(manga, cor_roupao), (pele, PELE)], 0.01)

if __name__ == "__main__":
    S = "../cena/assets/malhas/"
    c, k = cabeca(); malha(c, (-0.11, -0.04, -0.13), (0.11, 0.31, 0.13), 0.0016, k, S + "neide_cabeca.bin")
    c, k = corpo_pe(); malha(c, (-0.27, -0.01, -0.22), (0.27, 1.36, 0.25), 0.006, k, S + "neide_pe.bin")
    c, k = corpo_sentada(); malha(c, (-0.27, -0.43, -0.22), (0.27, 0.58, 0.66), 0.006, k, S + "neide_sentada.bin")
    c, k = braco(); malha(c, (-0.08, -0.35, -0.08), (0.08, 0.08, 0.08), 0.004, k, S + "neide_braco.bin")
    c, k = antebraco(); malha(c, (-0.09, -0.45, -0.08), (0.09, 0.08, 0.1), 0.0025, k, S + "neide_antebraco.bin")
