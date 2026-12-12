# Personagens novos do elevador (mesma estrutura de peças do pessoas.py):
#   juve = Seu Juvenal (técnico do prédio, velho, bigode grisalho, óculos, camisa azul de serviço, calça)
#   mrb  = maromba (cabeça raspada, braços enormes, regata verde-limão, short preto, tênis)
#   bomb = bombeiro (capacete vermelho, farda caqui com faixas refletivas, botas)
import numpy as np, sys
from sdf import *
from pessoas import cabeca_partes, braco_campo, antebraco_campo, coxa_campo, canela_campo, compor, S

def tronco(P, larg=1.0, barriga=0.5, peito=1.0):
    d = elipsoide(P, (0, 0.02, 0.0), (0.155 * larg, 0.13, 0.12))
    d = smin(d, elipsoide(P, (0, 0.2, 0.01 + 0.03 * barriga), (0.15 * larg, 0.14, 0.12 + 0.05 * barriga)), 0.06)
    d = smin(d, elipsoide(P, (0, 0.38, 0.0), (0.185 * larg * peito, 0.13 * peito, 0.11 * peito)), 0.06)
    for s in (1, -1):
        if peito > 1.05: d = smin(d, elipsoide(P, (0.075 * s, 0.37, 0.07), (0.085, 0.065, 0.05)), 0.03)   # peitoral
        d = smin(d, esfera(P, (0.178 * s, 0.47, 0.0), 0.06 * peito), 0.05)
        d = smin(d, esfera(P, (0.09 * s, -0.04, 0.0), 0.08), 0.04)
    d = smin(d, capsula(P, (0, 0.5, 0), (0, 0.56, 0), 0.055 * (1.25 if peito > 1.05 else 1)), 0.03)
    return d

def ruido_cor(c, v, a=0.1): return c * (0.93 + a * fbm3(v, 120, 2, 4)[:, None])

def corpo(nome, pele, camisa, calca, sapato, larg=1.0, barriga=0.5, peito=1.0, braco=(0.052, 0.045), manga=None, calca_longa=True, faixa=None, regata=False):
    tr = lambda P: tronco(P, larg, barriga, peito)
    if regata: cam = lambda P: smax(tr(P) - 0.006, smax(-(P[:, 1] + 0.02), (P[:, 1] - 0.5 + 0.06 * (np.abs(P[:, 0]) > 0.12)), 0.01), 0.01)
    else: cam = lambda P: smax(tr(P) - 0.007, -(P[:, 1] + 0.02), 0.01)
    cal = lambda P: smax(tr(P) - 0.01, (P[:, 1] - 0.03), 0.01)
    def cor_cam(v, n):
        c = np.tile(camisa, (len(v), 1))
        if faixa is not None: c[np.abs(v[:, 1] - 0.16) < 0.022] = faixa
        if not regata and faixa is None:   # botões e bolso
            c[(np.abs(v[:, 0]) < 0.006) & (v[:, 2] > 0.05) & ((v[:, 1] * 30) % 1 < 0.25)] = camisa * 0.5
            c[(np.abs(v[:, 0] - 0.07) < 0.04) & (np.abs(v[:, 1] - 0.36) < 0.035) & (v[:, 2] > 0.05)] = camisa * 0.82
        return ruido_cor(c, v)
    partes = [(tr, pele), (cam, cor_cam), (cal, calca)]
    c, k = compor(partes, 0.004); malha(c, (-0.34, -0.18, -0.26), (0.34, 0.66, 0.3), 0.004, k, S + f"{nome}_tronco.bin")
    bc = lambda P: braco_campo(P, *braco)
    if manga is not None:
        cb, kb = compor([(bc, pele), (lambda P: smax(bc(P) - 0.008, -(P[:, 1] + manga), 0.01), camisa)], 0.003)
    else: cb, kb = compor([(bc, pele)], 0.003)
    malha(cb, (-0.11, -0.38, -0.11), (0.11, 0.1, 0.11), 0.003, kb, S + f"{nome}_braco.bin")
    ab = (lambda P: antebraco_campo(P) - 0.006) if braco[0] > 0.06 else antebraco_campo
    if faixa is not None:   # farda: manga comprida com faixa refletiva no punho
        ca, ka = compor([(ab, pele), (lambda P: smax(ab(P) - 0.007, P[:, 1] + 0.2, 0.01), lambda v, n: np.where((np.abs(v[:, 1] + 0.16) < 0.018)[:, None], faixa, camisa))], 0.003)
    else: ca, ka = compor([(ab, lambda v, n: ruido_cor(np.tile(pele, (len(v), 1)), v))], 0.003)
    malha(ca, (-0.09, -0.46, -0.07), (0.08, 0.07, 0.09), 0.0022, ka, S + f"{nome}_antebraco.bin")
    cx = lambda P: coxa_campo(P, 0.09 if braco[0] > 0.06 else 0.085, 0.064)
    if calca_longa: cc, kc = compor([(cx, calca)], 0.003)
    else: cc, kc = compor([(cx, pele), (lambda P: smax(cx(P) - 0.012, -(P[:, 1] + 0.22), 0.01), calca)], 0.003)
    malha(cc, (-0.12, -0.5, -0.12), (0.12, 0.12, 0.12), 0.0035, kc, S + f"{nome}_coxa.bin")
    sap = lambda P: smin(elipsoide(P, (0, -0.415, 0.06), (0.05, 0.035, 0.11)), caixa_arred(P, (0, -0.44, 0.06), (0.052, 0.01, 0.115), 0.008), 0.01)
    if calca_longa:
        def cor_can(v, n): c = np.tile(calca, (len(v), 1)); 
        cn, kn = compor([(lambda P: canela_campo(P) - 0.006, lambda v, n: np.where((np.abs(v[:, 1] + 0.3) < 0.02)[:, None] & (faixa is not None), faixa if faixa is not None else calca, calca)), (sap, sapato)], 0.003)
    else: cn, kn = compor([(canela_campo, pele), (sap, sapato)], 0.003)
    malha(cn, (-0.08, -0.47, -0.1), (0.08, 0.06, 0.2), 0.0025, kn, S + f"{nome}_canela.bin")

def juve():
    pele, pele2, labio = srgb("#d9a582"), srgb("#d08a70"), srgb("#a8645a"); cab = srgb("#c9c6c0")
    def cabelo(P):   # careca em cima, cabelo grisalho dos lados
        q = P - np.array([0, 0.19, -0.02], np.float32)
        d = elipsoide(q, (0, 0, 0), (0.081, 0.081, 0.101)) - 0.004
        d = smax(d, -(P[:, 1] - (0.13 + 0.06 * np.clip(P[:, 2] / 0.1, 0, 1))), 0.01)
        d = smax(d, P[:, 1] - 0.215 + 0.06 * np.clip(-P[:, 2] / 0.1, 0, 1), 0.01)
        return d
    def bigode(P): return capsula(P, (-0.03, 0.111, 0.093), (0.03, 0.111, 0.093), 0.009, 0.009) - 0.003 * fbm3(P, 300, 2, 9)
    def oculos(P):
        d = 1e9
        for s in (1, -1):
            q = P - np.array([0.034 * s, 0.166, 0.104], np.float32)
            aro = np.maximum(np.abs(np.hypot(q[:, 0], q[:, 1] * 1.2) - 0.022) - 0.0028, np.abs(q[:, 2]) - 0.003)
            d = np.minimum(d, aro); d = np.minimum(d, capsula(P, (0.056 * s, 0.168, 0.1), (0.074 * s, 0.168, 0.0), 0.0025))
        return np.minimum(d, capsula(P, (-0.012, 0.168, 0.105), (0.012, 0.168, 0.105), 0.0025))
    cabeca_partes("juve", False, pele, pele2, labio, cab, cabelo, acessorio=[(bigode, cab * 0.95), (oculos, srgb("#1a1412"))])
    corpo("juve", pele, srgb("#3d6fb0"), srgb("#2a3346"), srgb("#4a2e1e"), larg=1.0, barriga=1.1, manga=0.12)

def mrb():
    pele, pele2, labio = srgb("#c08458"), srgb("#b06a48"), srgb("#8e5040"); cab = srgb("#141010")
    def cabelo(P):   # máquina zero: casca fina
        q = P - np.array([0, 0.19, -0.015], np.float32)
        d = elipsoide(q, (0, 0, 0), (0.077, 0.077, 0.098)) - 0.002
        return smax(d, -(P[:, 1] - (0.15 + 0.06 * np.clip(P[:, 2] / 0.1, 0, 1))), 0.008)
    cabeca_partes("mrb", False, pele, pele2, labio, cab, cabelo)
    corpo("mrb", pele, srgb("#b8f03a"), srgb("#161616"), srgb("#f4f4f4"), larg=1.15, barriga=0.0, peito=1.22, braco=(0.078, 0.066), calca_longa=False, regata=True)

def bomb():
    pele, pele2, labio = srgb("#a86a46"), srgb("#985a3e"), srgb("#7e4a40"); cab = srgb("#241a14")
    def cabelo(P):
        q = P - np.array([0, 0.19, -0.02], np.float32)
        d = elipsoide(q, (0, 0, 0), (0.08, 0.08, 0.1)) - 0.004
        return smax(d, -(P[:, 1] - (0.13 + 0.06 * np.clip(P[:, 2] / 0.1, 0, 1))), 0.01)
    def capacete(P):
        q = P - np.array([0, 0.215, -0.01], np.float32)
        copa = smax(elipsoide(q, (0, 0.0, 0), (0.1, 0.085, 0.112)), -(q[:, 1] + 0.01), 0.005)
        aba = np.maximum(elipsoide(q, (0, -0.012, -0.02), (0.13, 0.03, 0.16)), np.abs(q[:, 1] + 0.012) - 0.007)
        crista = caixa_arred(q, (0, 0.085, 0), (0.012, 0.012, 0.09), 0.006)
        return np.minimum(np.minimum(copa, aba), crista)
    def cor_cap(v, n):
        c = np.tile(srgb("#d42420"), (len(v), 1)); c[(v[:, 2] > 0.09) & (np.abs(v[:, 1] - 0.245) < 0.025) & (np.abs(v[:, 0]) < 0.03)] = srgb("#ffd23a"); return c
    cabeca_partes("bomb", False, pele, pele2, labio, cab, cabelo, acessorio=[(capacete, cor_cap)])
    corpo("bomb", pele, srgb("#7a6a4a"), srgb("#6e5f42"), srgb("#141210"), larg=1.05, barriga=0.3, peito=1.05, manga=0.0, faixa=srgb("#e8ff4a"))

if __name__ == "__main__":
    q = sys.argv[1:] or ["juve", "mrb", "bomb"]
    for n in q: globals()[n]()
    print("ok")
