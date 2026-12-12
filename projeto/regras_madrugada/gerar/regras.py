# Personagens novos de "Regras do turno da madrugada" (mesma estrutura de peças do pessoas.py):
#   cam = caminhoneiro (alto, barrigudo, barba por fazer, boné, camisa xadrez, calça jeans, botina)
#   mol = mulher do banheiro (magra, cabelo preto comprido e molhado cobrindo o rosto, camisola branca suja até o pé)
#   fre = frentista antigo (uniforme do posto, boné, rosto queimado de um lado)
#   nov = o novato (o protagonista, mesmo uniforme; só aparece no monitor da câmera de segurança)
import numpy as np, sys
from sdf import *
from pessoas import cabeca_partes, braco_campo, antebraco_campo, coxa_campo, canela_campo, compor, S
from novos import corpo, tronco, ruido_cor

UNIF, UNIF2, FAIXA = srgb("#1f5a63"), srgb("#173f46"), srgb("#e8b72a")

def bone_fn(cor_copa, cor_aba, y0=0.205):
    def bone(P):
        q = P - np.array([0, y0, -0.01], np.float32)
        copa = smax(elipsoide(q, (0, 0.0, 0), (0.09, 0.078, 0.104)), -(q[:, 1] + 0.005), 0.005)
        aba = caixa_arred(q, (0, -0.002, 0.13), (0.077, 0.0075, 0.062), 0.005)
        return np.minimum(copa, aba)
    def cor(v, n):
        c = np.tile(cor_copa, (len(v), 1)); c[v[:, 2] > 0.1] = cor_aba
        return c * (0.85 + 0.25 * fbm3(v, 90, 3, 5))[:, None]
    return bone, cor

def cabelo_curto(y=0.13):
    def f(P):
        q = P - np.array([0, 0.19, -0.02], np.float32)
        d = elipsoide(q, (0, 0, 0), (0.08, 0.08, 0.1)) - 0.004
        return smax(d, -(P[:, 1] - (y + 0.06 * np.clip(P[:, 2] / 0.1, 0, 1))), 0.01)
    return f

def cam():
    pele, pele2, labio = srgb("#b99a86"), srgb("#a7826e"), srgb("#7c5a56"); cab = srgb("#1a1512")
    def barba(P):   # barba rala cobrindo queixo e bochechas
        d = smax(elipsoide(P, (0, 0.1, 0.035), (0.07, 0.07, 0.078)) - 0.003, P[:, 1] - 0.125, 0.01)
        return smax(d, -elipsoide(P, (0, 0.097, 0.09), (0.03, 0.02, 0.03)), 0.004)
    bone, cor_b = bone_fn(srgb("#3b4a2e"), srgb("#2a3320"))
    cabeca_partes("cam", False, pele, pele2, labio, cab, cabelo_curto(),
                  acessorio=[(barba, lambda v, n: cab * (0.7 + 0.5 * fbm3(v, 300, 2, 4))[:, None]), (bone, cor_b)])
    xadrez = srgb("#7a1c1c")
    corpo("cam", pele, xadrez, srgb("#2c3a52"), srgb("#3a2618"), larg=1.12, barriga=1.3, peito=1.05, braco=(0.06, 0.052), manga=0.2)
    # recolore a camisa xadrez (por cima do tronco gerado): xadrez vermelho e preto
    def cor_tronco(v, n):
        c = np.tile(xadrez, (len(v), 1))
        a = (np.floor(v[:, 0] * 22) % 2 == 0); b = (np.floor(v[:, 1] * 22) % 2 == 0)
        c[a & b] = srgb("#1a1010"); c[a ^ b] = xadrez * 0.55
        c[v[:, 1] < 0.03] = srgb("#2c3a52")
        return ruido_cor(c, v, 0.15)
    tr = lambda P: tronco(P, 1.12, 1.3, 1.05)
    malha(tr, (-0.34, -0.18, -0.26), (0.34, 0.66, 0.34), 0.004, cor_tronco, S + "cam_tronco.bin")

def mol():
    pele, pele2, labio = srgb("#c9c3bb"), srgb("#b8aca2"), srgb("#6e5a62"); cab = srgb("#0b0a0c")
    def calota(P):   # cabelo grudado no crânio
        q = P - np.array([0, 0.19, -0.02], np.float32)
        return smax(elipsoide(q, (0, 0, 0), (0.081, 0.084, 0.1)) - 0.003, -(P[:, 1] - (0.17 + 0.05 * np.clip(P[:, 2] / 0.1, 0, 1))), 0.01)
    cabeca_partes("mol", True, pele, pele2, labio, cab, calota)
    # cabelo comprido e molhado (peça separada, pendurada na cabeça): cortina na frente do rosto com uma fresta no olho esquerdo
    def cabelo(P):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        fio = 0.004 * np.sin(x * 380 + 4 * np.sin(y * 30)) + 0.003 * (fbm3(P, 160, 2, 3) - 0.5)
        afina = np.clip((0.06 - y) / 0.35, 0, 1)                       # abaixo do queixo os fios se juntam
        R = 0.1 - 0.02 * np.clip((y - 0.2) / 0.1, 0, 1)
        r = np.hypot(x / (1.05 - 0.3 * afina), (z + 0.01) / (1.32 - 0.25 * afina))
        casca = np.maximum(np.abs(r - R) - 0.006 - fio, np.maximum(y - 0.29, -0.34 - y + 0.04 * np.sin(x * 45) + 0.03 * np.sin(x * 97)))
        casca = smax(casca, -elipsoide(P, (0, 0.25, -0.01), (0.075, 0.06, 0.09)), 0.005)
        fresta = elipsoide(P, (0.036, 0.168, 0.13), (0.011, 0.026, 0.05))
        return smax(casca, -fresta, 0.003)
    malha(cabelo, (-0.15, -0.38, -0.15), (0.15, 0.33, 0.16), 0.0018, lambda v, n: cab * (0.6 + 0.9 * (fbm3(v, 260, 2, 6) > 0.55)[:, None] * (n[:, 1] > 0.2)[:, None] + 0.2 * fbm3(v, 90, 2, 2)[:, None]), S + "mol_cabelo.bin")
    # corpo magro com camisola longa (saia em cone até o tornozelo)
    branco = srgb("#d9d6cc")
    def suja(v, n):
        c = np.tile(branco, (len(v), 1)) * (0.82 + 0.2 * fbm3(v, 24, 4, 8))[:, None]
        suj = np.clip((fbm3(v, 7, 4, 31) - 0.45) / 0.3, 0, 1) * 0.35 + 0.3 * np.clip((-v[:, 1] - 0.5) / 0.35, 0, 1)   # barra encardida e molhada
        c = c * (1 - suj[:, None] * np.array([0.45, 0.48, 0.52], np.float32))
        return c
    tr = lambda P: tronco(P, 0.88, 0.0, 0.92)
    saia = lambda P: np.maximum(np.hypot(P[:, 0] / (0.17 + 0.09 * np.clip(-P[:, 1] / 0.85, 0, 1)), P[:, 2] / (0.13 + 0.07 * np.clip(-P[:, 1] / 0.85, 0, 1))) - 1, np.maximum(P[:, 1] - 0.1, -0.86 - P[:, 1] + 0.02 * np.sin(P[:, 0] * 60)))
    cam_ = lambda P: smax(tr(P) - 0.006, smax(-(P[:, 1] + 0.02), P[:, 1] - 0.5 + 0.05 * (np.abs(P[:, 0]) > 0.11), 0.01), 0.01)
    c, k = compor([(tr, pele), (cam_, suja), (saia, suja)], 0.01)
    malha(c, (-0.36, -0.9, -0.3), (0.36, 0.64, 0.3), 0.004, k, S + "mol_tronco.bin")
    cb, kb = compor([(lambda P: braco_campo(P, 0.042, 0.036), pele)], 0.003)
    malha(cb, (-0.1, -0.36, -0.1), (0.1, 0.08, 0.1), 0.003, lambda v, n: ruido_cor(np.tile(pele, (len(v), 1)), v), S + "mol_braco.bin")
    def mao_longa(P):   # dedos compridos demais
        d = capsula(P, (0, 0, 0), (0, -0.235, 0), 0.034, 0.025)
        d = smin(d, elipsoide(P, (0, -0.285, 0.005), (0.033, 0.05, 0.016)), 0.012)
        for i, x in enumerate((-0.02, -0.006, 0.008, 0.021)):
            L = (0.11, 0.12, 0.115, 0.095)[i]
            d = smin(d, capsula(P, (x, -0.325, 0.008), (x * 1.2, -0.325 - L, 0.03), 0.0072, 0.005), 0.004)
        return smin(d, capsula(P, (-0.03, -0.27, 0.014), (-0.05, -0.35, 0.04), 0.009, 0.007), 0.006)
    malha(mao_longa, (-0.08, -0.5, -0.06), (0.07, 0.06, 0.09), 0.002, lambda v, n: ruido_cor(np.tile(pele, (len(v), 1)), v) * np.where((v[:, 1] < -0.4)[:, None], 0.75, 1.0), S + "mol_antebraco.bin")
    malha(lambda P: coxa_campo(P, 0.07, 0.05), (-0.1, -0.5, -0.1), (0.1, 0.1, 0.1), 0.0035, lambda v, n: np.tile(pele, (len(v), 1)), S + "mol_coxa.bin")
    malha(lambda P: canela_campo(P) + 0.006, (-0.08, -0.47, -0.1), (0.08, 0.06, 0.2), 0.0025, lambda v, n: ruido_cor(np.tile(pele * 0.85, (len(v), 1)), v, 0.3), S + "mol_canela.bin")

def uniforme(nome, pele, pele2, labio, cab, queimado):
    bone, cor_b = bone_fn(UNIF, UNIF2)
    extra = None
    if queimado:
        def extra(v, n, c):   # metade do rosto queimada: manchas escuras e avermelhadas
            k = np.clip((v[:, 0] + 0.01) / 0.04, 0, 1) * (fbm3(v, 70, 3, 11) > 0.42)
            return c * (1 - 0.55 * k[:, None]) + srgb("#5a1a14") * 0.55 * k[:, None]
    cabeca_partes(nome, False, pele, pele2, labio, cab, cabelo_curto(), cor_extra=extra, acessorio=[(bone, cor_b)])
    corpo(nome, pele, UNIF, srgb("#22252a"), srgb("#141210"), larg=1.0, barriga=0.4 if queimado else 0.2, manga=0.12, faixa=FAIXA)

def fre(): uniforme("fre", srgb("#a9928a"), srgb("#9a7a70"), srgb("#6e4a46"), srgb("#2a2420"), True)
def nov(): uniforme("nov", srgb("#c08a68"), srgb("#b07458"), srgb("#8e5a50"), srgb("#1a1410"), False)

def ze():
    # Zé Pilintra (protetor): terno branco, chapéu panamá branco com faixa vermelha, gravata vermelha, bigode fino, sapato bicolor
    pele, pele2, labio = srgb("#7a4a32"), srgb("#6a3e2a"), srgb("#5a3028"); cab = srgb("#0e0b0a")
    def bigode(P): return capsula(P, (-0.024, 0.112, 0.094), (0.024, 0.112, 0.094), 0.0045) - 0.001 * fbm3(P, 300, 2, 9)
    def chapeu(P):
        q = P - np.array([0, 0.235, -0.01], np.float32)
        r = np.hypot(q[:, 0] / 1.0, q[:, 2] / 1.12)
        aba = np.maximum(r - 0.155, np.abs(q[:, 1] + 0.006 - 0.025 * np.clip((np.abs(q[:, 0]) - 0.09) / 0.06, 0, 1) + 0.01 * np.clip(q[:, 2] / 0.15, 0, 1)) - 0.005)
        copa = smax(elipsoide(q, (0, 0.045, 0), (0.088, 0.065, 0.1)), -(q[:, 1] + 0.004), 0.004)
        copa = smax(copa, -elipsoide(q, (0, 0.115, 0), (0.03, 0.03, 0.08)), 0.01)   # vinco no alto
        return np.minimum(aba, copa)
    def cor_chapeu(v, n):
        c = np.tile(srgb("#f2efe6"), (len(v), 1)) * (0.92 + 0.1 * fbm3(v, 120, 2, 3))[:, None]
        c[(v[:, 1] > 0.238) & (v[:, 1] < 0.262) & (np.hypot(v[:, 0], v[:, 2] + 0.01) < 0.098)] = srgb("#c8141e")
        return c
    cabeca_partes("ze", False, pele, pele2, labio, cab, cabelo_curto(0.15), acessorio=[(bigode, cab), (chapeu, cor_chapeu)])
    branco = srgb("#eeebe2")
    tr = lambda P: tronco(P, 1.0, 0.25, 1.0)
    pal = lambda P: smax(tr(P) - 0.012, -(P[:, 1] + 0.08), 0.01)       # paletó cobrindo o quadril
    def cor_pal(v, n):
        x, y, z = v[:, 0], v[:, 1], v[:, 2]
        c = np.tile(branco, (len(v), 1)) * (0.9 + 0.12 * fbm3(v, 60, 2, 3))[:, None]
        decote = (z > 0.05) & (np.abs(x) < 0.02 + 0.1 * np.clip((y - 0.2) / 0.3, 0, 1)) & (y > 0.18)
        c[decote] = srgb("#f7f5f0")                                   # camisa por baixo
        gravata = (z > 0.05) & (np.abs(x) < 0.012 + 0.006 * np.clip((0.4 - y) / 0.2, 0, 1)) & (y > 0.2) & (y < 0.5)
        c[gravata] = srgb("#c8141e")
        lapela = (z > 0.05) & (np.abs(np.abs(x) - (0.02 + 0.1 * np.clip((y - 0.2) / 0.3, 0, 1))) < 0.008) & (y > 0.18)
        c[lapela] = branco * 0.78
        lenco = (z > 0.05) & (np.abs(x + 0.085) < 0.02) & (np.abs(y - 0.39) < 0.014)
        c[lenco] = srgb("#c8141e")
        botao = (z > 0.05) & (np.abs(x) < 0.006) & (np.abs(y - 0.14) < 0.006); c[botao] = srgb("#c8141e")
        return c
    c, k = compor([(tr, pele), (pal, cor_pal)], 0.004)
    malha(c, (-0.34, -0.2, -0.26), (0.34, 0.66, 0.3), 0.004, k, S + "ze_tronco.bin")
    cb, kb = compor([(lambda P: braco_campo(P) - 0.01, lambda v, n: np.tile(branco, (len(v), 1)) * (0.9 + 0.1 * fbm3(v, 60, 2, 4))[:, None])], 0.003)
    malha(cb, (-0.11, -0.38, -0.11), (0.11, 0.1, 0.11), 0.003, kb, S + "ze_braco.bin")
    ca, ka = compor([(antebraco_campo, pele), (lambda P: smax(antebraco_campo(P) - 0.009, P[:, 1] + 0.21, 0.01), lambda v, n: np.where((v[:, 1] < -0.195)[:, None], srgb("#f7f5f0"), branco))], 0.003)
    malha(ca, (-0.09, -0.46, -0.07), (0.08, 0.07, 0.09), 0.0022, ka, S + "ze_antebraco.bin")
    malha(lambda P: coxa_campo(P, 0.088, 0.066), (-0.12, -0.5, -0.12), (0.12, 0.12, 0.12), 0.0035, lambda v, n: np.tile(branco, (len(v), 1)) * (0.9 + 0.1 * fbm3(v, 50, 2, 5))[:, None], S + "ze_coxa.bin")
    sap = lambda P: smin(elipsoide(P, (0, -0.415, 0.06), (0.048, 0.032, 0.115)), caixa_arred(P, (0, -0.44, 0.065), (0.05, 0.008, 0.12), 0.008), 0.01)
    cn, kn = compor([(lambda P: canela_campo(P) - 0.008, lambda v, n: np.tile(branco, (len(v), 1))), (sap, lambda v, n: np.where((v[:, 2] > 0.1)[:, None], srgb("#c8141e"), srgb("#f4f2ec")))], 0.003)
    malha(cn, (-0.08, -0.47, -0.1), (0.08, 0.06, 0.2), 0.0025, kn, S + "ze_canela.bin")

if __name__ == "__main__":
    q = sys.argv[1:] or ["cam", "mol", "fre", "nov"]
    for n in q: globals()[n]()
    print("ok")
