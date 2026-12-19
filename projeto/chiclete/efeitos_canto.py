"""Efeitos de canto engraçados, todos pelo mesmo método (WORLD: nota, timbre e ar separados).
Entram as notas já afinadas (f0), o timbre (sp), o ar (ap) e quais frames são vogal esticada (forca).

  robo      autotune duro, nota reta (o aprovado do "bom DIAAAA")
  vibrato   ópera dramática: a vogal esticada treme cada vez mais
  esquilo   voz fininha de desenho (nota e timbre pra cima)
  monstro   voz grossa de monstro (nota e timbre pra baixo)
  coral     ele canta com ele mesmo: 3 vozes em acorde (terça e quinta por cima)
  sirene    cada nota entra "puxando" de baixo e a vogal longa sobe como sirene
  bebado    desafinado, a nota bambeia
  iodelei   a vogal longa pula de oitava várias vezes (tirolês)
  vocoder   robô de vocoder: sem ar na voz, nota fixa e zumbido
  rock      voz de roqueiro: rasgada (ar e saturação), dobrada em 2 takes, vibrato largo na vogal longa
  rock_grito  roqueiro gritando: rosnado (voz tremendo rápido) + oitava de baixo, bem distorcido
  rock80    rock farofa anos 80: harmonia de quinta, chorus e eco grande
"""
import numpy as np, pyworld as pw


def formante(sp, k):
    """estica o timbre: k>1 deixa a 'boca' menor (fina), k<1 maior (grossa)"""
    n = sp.shape[1]; x = np.arange(n); src = np.clip(x / k, 0, n - 1)
    return np.ascontiguousarray(np.array([np.interp(src, x, row) for row in sp]))


def sint(f0, sp, ap, SR, FP):
    return pw.synthesize(np.ascontiguousarray(f0), sp, ap, SR, FP)


def aplica_efeito(nome, f0, sp, ap, forca, SR, FP):
    t = np.arange(len(f0)) * FP / 1000
    voz = f0 > 0
    if nome == "robo":
        return sint(f0, sp, ap, SR, FP)
    if nome == "vibrato":
        # tempo desde o começo de cada trecho esticado -> vibrato cresce
        k = np.zeros(len(f0)); c = 0
        for i in range(len(f0)): c = c + 1 if forca[i] else 0; k[i] = c * FP / 1000
        prof = np.clip(k / 0.6, 0, 1) * 0.9 + 0.12           # semitons
        f = f0 * 2 ** (prof * np.sin(2 * np.pi * 6.2 * t) / 12)
        return sint(np.where(voz, f, 0), sp, ap, SR, FP)
    if nome == "esquilo":
        return sint(f0 * 1.9, formante(sp, 1.45), ap, SR, FP)
    if nome == "monstro":
        return sint(f0 * 0.5, formante(sp, 0.72), ap, SR, FP)
    if nome == "coral":
        vozes = [sint(f0, sp, ap, SR, FP)]
        for semi, det, atraso in [(4, 1.004, 0.012), (7, 0.996, 0.02), (-12, 1.0, 0.0)]:
            y = sint(f0 * 2 ** (semi / 12) * det, sp, ap, SR, FP)
            y = np.concatenate([np.zeros(int(atraso * SR)), y])[:len(vozes[0])]
            vozes.append(y * (0.55 if semi > 0 else 0.35))
        return sum(vozes)
    if nome == "sirene":
        f = f0.copy(); ult = 0; ini = 0
        for i in range(len(f)):
            if f0[i] > 0 and (i == 0 or abs(f0[i] - f0[i - 1]) > 1): ini = i
            if f0[i] > 0:
                d = (i - ini) * FP / 1000
                f[i] = f0[i] * 2 ** (-6 * np.exp(-d / 0.07) / 12)          # entra puxando de baixo
                if forca[i]: f[i] *= 2 ** (4 * np.clip(d / 1.2, 0, 1) / 12)  # vogal longa sobe
        return sint(f, sp, ap, SR, FP)
    if nome == "bebado":
        rnd = np.random.default_rng(5)
        w = np.cumsum(rnd.standard_normal(len(f0))); w = np.convolve(w, np.ones(60) / 60, "same"); w = (w - w.mean()) / (w.std() + 1e-9)
        return sint(np.where(voz, f0 * 2 ** ((1.1 * w + 0.6 * np.sin(2 * np.pi * 1.3 * t)) / 12), 0), sp, ap, SR, FP)
    if nome == "iodelei":
        sobe = (np.floor(t / 0.16) % 2 == 1) & (forca == 1)
        return sint(np.where(sobe, f0 * 2, f0), np.where(sobe[:, None], formante(sp, 1.15), sp), ap, SR, FP)
    if nome == "vocoder":
        a = np.where(voz[:, None], ap * 0.0 + 1e-3, ap)
        y = sint(f0, sp, np.ascontiguousarray(a), SR, FP)
        ff = np.repeat(np.where(voz, f0, 0), int(SR * FP / 1000)); ff = np.pad(ff, (0, max(0, len(y) - len(ff))))[:len(y)]
        zum = np.sign(np.sin(2 * np.pi * np.cumsum(ff) / SR)) * 0.04
        return np.tanh(y * 2) + zum * (np.abs(y) > 0.01)
    if nome in ("rock", "rock_grito", "rock80"):
        k = np.zeros(len(f0)); c = 0
        for i in range(len(f0)): c = c + 1 if forca[i] else 0; k[i] = c * FP / 1000
        vib = np.clip((k - 0.15) / 0.4, 0, 1) * 0.7 * np.sin(2 * np.pi * 5.6 * t)       # vibrato largo só no fim da vogal
        entra = np.zeros(len(f0)); ini = 0                                               # "escorrega" pra nota (blues)
        for i in range(len(f0)):
            if f0[i] > 0 and (i == 0 or abs(f0[i] - f0[i - 1]) > 1): ini = i
            entra[i] = -1.5 * np.exp(-(i - ini) * FP / 1000 / 0.05)
        f = np.where(voz, f0 * 2 ** ((vib + entra) / 12), 0)
        a = np.ascontiguousarray(np.clip(ap * 1.0 + 0.12, 0, 1))                         # mais ar = rouco
        if nome == "rock_grito":
            rosna = 1 + 0.06 * np.sign(np.sin(2 * np.pi * 34 * t))                        # rosnado
            f = f * rosna
            spg = formante(sp, 0.9)
            y = sint(f, spg, a, SR, FP) + 0.55 * sint(f * 0.5, formante(sp, 0.8), a, SR, FP)
            y = np.tanh(y / (np.abs(y).max() + 1e-9) * 6) * 0.6
        else:
            y1 = sint(f, sp, a, SR, FP)
            y2 = sint(f * 1.006, formante(sp, 1.02), a, SR, FP); y2 = np.concatenate([np.zeros(int(0.018 * SR)), y2])[:len(y1)]
            y = y1 + 0.75 * y2
            if nome == "rock80":
                y3 = sint(f * 2 ** (7 / 12), sp, a, SR, FP); y = y + 0.45 * y3
                n = np.arange(len(y)); d = (0.012 + 0.004 * np.sin(2 * np.pi * 0.8 * n / SR)) * SR   # chorus
                y = y + 0.6 * np.interp(n - d, n, y, left=0)
                eco = np.zeros(len(y) + int(0.75 * SR)); eco[:len(y)] += y
                for j, g in [(0.25, 0.35), (0.5, 0.2), (0.75, 0.1)]: eco[int(j * SR):int(j * SR) + len(y)] += y * g
                y = eco
            y = np.tanh(y / (np.abs(y).max() + 1e-9) * 3.2) * 0.7
        return y
    raise ValueError(nome)
