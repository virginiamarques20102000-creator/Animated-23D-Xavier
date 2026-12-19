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
  gospel    coral de igreja: 6 vozes (acorde cheio + oitavas), bem abertas
  quarteto  4 "cantores" diferentes (baixo, tenor, contralto, soprano), cada um com timbre próprio
  abre      começa todo mundo na mesma nota e na vogal longa o acorde "abre" (escorrega pra terça/quinta)
  melisma   arrocha/gospel: a vogal longa faz enfeite (vai e volta de nota: "aaai-ai-ai") + coral leve
  falsete   canta uma oitava acima, voz de cabeça soprada, com coral por baixo
  fantasma  coral sussurrado (só ar) + voz real fraquinha, ecos de assombração
  dueto     esquilo e monstro cantando juntos em terça (fino em cima, grosso embaixo)
  daft      coral de robô brilhante: sem ar, nota reta e timbre "de plástico"
  --- CALMOS (mais devagar, voz escorregando entre as notas, mais ar, vibrato leve) ---
  ninar     canção de ninar: devagar, tom mais baixo, voz soprada e macia, vibrato lento
  sussurro  cantando sussurrado, bem de pertinho, quase só ar
  bossa     bossa nova: relaxado, notas caindo de leve no fim, timbre quente
  romantico seresta: escorrega bastante entre as notas, vibrato bonito no fim de cada nota, terça bem suave
  sonho     sonhador: bem devagar, uma voz fininha bem baixinha por cima, ecos longos
  lofi      lo-fi sonolento: mais grave, fita gasta (nota oscilando devagar), som abafado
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


def _estica(f0, sp, ap, forca, k):
    """canta mais devagar (k>1) sem mudar a nota: repete frames"""
    n = len(f0); idx = np.clip(np.round(np.linspace(0, n - 1, int(n * k))).astype(int), 0, n - 1)
    return f0[idx], np.ascontiguousarray(sp[idx]), np.ascontiguousarray(ap[idx]), forca[idx]


def _legato(f0, ms, FP):
    """a voz escorrega de uma nota pra outra (suaviza a nota em escala log, só onde tem voz)"""
    w = max(1, int(ms / FP)); voz = f0 > 0
    lf = np.log(np.where(voz, f0, 1.0))
    # preenche os buracos sem voz com a nota vizinha para não puxar pra zero
    ult = lf[np.argmax(voz)] if voz.any() else 0.0
    for i in range(len(lf)):
        if voz[i]: ult = lf[i]
        else: lf[i] = ult
    lf = np.convolve(np.pad(lf, (w, w), mode="edge"), np.ones(2 * w + 1) / (2 * w + 1), "same")[w:-w]
    return np.where(voz, np.exp(lf), 0.0)


def _vib_atrasado(f0, FP, hz, semis, atraso):
    """vibrato que só aparece depois de 'atraso' segundos dentro de cada nota"""
    out = f0.copy(); ini = 0; t = np.arange(len(f0)) * FP / 1000
    for i in range(len(f0)):
        if f0[i] > 0 and (i == 0 or f0[i - 1] == 0 or abs(np.log(f0[i] / max(f0[i - 1], 1))) > 0.03): ini = i
        d = (i - ini) * FP / 1000
        if f0[i] > 0: out[i] = f0[i] * 2 ** (semis * np.clip((d - atraso) / 0.25, 0, 1) * np.sin(2 * np.pi * hz * t[i]) / 12)
    return out


def _abafa(y, SR, fc):
    Y = np.fft.rfft(y); f = np.fft.rfftfreq(len(y), 1 / SR); Y *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(Y, len(y))


def _ecos(y, SR, lista):
    n = len(y); out = np.zeros(n + int(max(j for j, _ in lista) * SR) + 1); out[:n] += y
    for j, g in lista: i = int(j * SR); out[i:i + n] += y * g
    return out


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
    def desloca(y, atraso, n):
        return np.concatenate([np.zeros(int(atraso * SR)), y])[:n]
    if nome == "gospel":
        base = sint(f0, sp, ap, SR, FP); n = len(base); y = base.copy()
        for semi, det, atr, g, fk in [(4, 1.005, 0.015, 0.5, 1.03), (7, 0.995, 0.024, 0.5, 1.05), (12, 1.003, 0.03, 0.35, 1.1),
                                      (-5, 0.997, 0.02, 0.4, 0.95), (-12, 1.0, 0.0, 0.4, 0.9), (16, 0.996, 0.035, 0.22, 1.12)]:
            y += desloca(sint(f0 * 2 ** (semi / 12) * det, formante(sp, fk), ap, SR, FP), atr, n) * g
        return y
    if nome == "quarteto":
        n = None; y = None
        for semi, fk, g, atr in [(-12, 0.84, 0.6, 0.0), (0, 1.0, 0.8, 0.01), (4, 1.12, 0.6, 0.018), (12, 1.25, 0.5, 0.026)]:
            v = sint(f0 * 2 ** (semi / 12), formante(sp, fk), ap, SR, FP)
            if y is None: y = v * g; n = len(v)
            else: y += desloca(v, atr, n) * g
        return y
    if nome == "abre":
        k = np.zeros(len(f0)); c = 0
        for i in range(len(f0)): c = c + 1 if forca[i] else 0; k[i] = c * FP / 1000
        abre = np.clip(k / 0.7, 0, 1)
        base = sint(f0, sp, ap, SR, FP); n = len(base); y = base.copy()
        for alvo, g in [(4, 0.55), (7, 0.55), (-12, 0.35), (12, 0.3)]:
            y += desloca(sint(f0 * 2 ** (alvo * abre / 12) * (1 + 0.003 * np.sign(alvo)), sp, ap, SR, FP), 0.012, n) * g
        return y
    if nome == "melisma":
        k = np.zeros(len(f0)); c = 0
        for i in range(len(f0)): c = c + 1 if forca[i] else 0; k[i] = c * FP / 1000
        # enfeite: 0, +2, 0, -1, 0, +2, +4 semitons (passos de 0,13 s, escorregando)
        passos = np.array([0, 2, 0, -1, 0, 2, 4, 2]); idx = np.clip((k / 0.13).astype(int), 0, len(passos) - 1)
        alvo = np.where(forca == 1, passos[idx], 0).astype(float)
        alvo = np.convolve(alvo, np.ones(6) / 6, "same")
        f = np.where(voz, f0 * 2 ** (alvo / 12), 0)
        base = sint(f, sp, ap, SR, FP); n = len(base)
        return base + desloca(sint(f * 2 ** (4 / 12), sp, ap, SR, FP), 0.015, n) * 0.35 + desloca(sint(f * 0.5, sp, ap, SR, FP), 0.0, n) * 0.3
    if nome == "falsete":
        a = np.ascontiguousarray(np.clip(ap + 0.25, 0, 1))
        cima = sint(f0 * 2, formante(sp, 1.08), a, SR, FP); n = len(cima)
        return cima + desloca(sint(f0, sp, ap, SR, FP), 0.01, n) * 0.35 + desloca(sint(f0 * 2 ** (7 / 12), sp, ap, SR, FP), 0.02, n) * 0.25
    if nome == "fantasma":
        ar = np.ascontiguousarray(np.ones_like(ap) * 0.999)
        y = sint(f0, sp, ar, SR, FP); n = len(y)
        for semi in (4, 7, -12): y += desloca(sint(f0 * 2 ** (semi / 12), sp, ar, SR, FP), 0.02, n) * 0.6
        y += sint(f0, sp, ap, SR, FP) * 0.25
        pre = 0; out = np.zeros(n + int(0.6 * SR)); out[:n] += y
        for j, g in [(0.18, 0.4), (0.36, 0.25), (0.54, 0.15)]: i = int(j * SR); m = min(n, len(out) - i); out[i:i + m] += y[:m] * g
        return out
    if nome == "dueto":
        fino = sint(f0 * 1.9 * 2 ** (4 / 12) / 1.0, formante(sp, 1.4), ap, SR, FP); n = len(fino)
        grosso = sint(f0 * 0.5, formante(sp, 0.72), ap, SR, FP)
        return fino * 0.6 + desloca(grosso, 0.01, n) * 0.8
    if nome == "daft":
        a = np.where(voz[:, None], 1e-3, ap); a = np.ascontiguousarray(a)
        spb = formante(sp, 1.1)
        y = sint(f0, spb, a, SR, FP); n = len(y)
        for semi, g in [(4, 0.5), (7, 0.5), (-12, 0.4)]: y += sint(f0 * 2 ** (semi / 12), spb, a, SR, FP)[:n] * g
        return np.tanh(y / (np.abs(y).max() + 1e-9) * 1.6)
    if nome in ("ninar", "sussurro", "bossa", "romantico", "sonho", "lofi"):
        P = {"ninar": (1.3, 90, -2, 0.18, 4.5, 0.25, 0.25, 3200), "sussurro": (1.15, 60, 0, 0.5, 0, 0, 0, 6000),
             "bossa": (1.12, 45, -1, 0.1, 5.0, 0.18, 0.3, 4200), "romantico": (1.2, 130, 0, 0.06, 5.3, 0.45, 0.22, 6500),
             "sonho": (1.38, 100, 0, 0.15, 4.2, 0.2, 0.3, 5000), "lofi": (1.25, 70, -3, 0.2, 0, 0, 0, 2600)}[nome]
        k, leg, semi, ar, vhz, vst, vatr, fc = P
        f, s2, a, fo = _estica(f0, sp, ap, np.asarray(forca), k)
        f = _legato(f * 2 ** (semi / 12), leg, FP)
        if nome == "bossa":   # final de cada trecho com voz cai um pouquinho
            v = f > 0; fim = np.zeros(len(f))
            for i in range(len(f) - 1, -1, -1): fim[i] = 0 if not v[i] else (fim[i + 1] + 1 if i + 1 < len(f) else 1)
            f = np.where(v, f * 2 ** (-0.8 * np.clip(1 - fim / 12, 0, 1) / 12), 0)
        if vst: f = _vib_atrasado(f, FP, vhz, vst, vatr)
        if nome == "lofi": tt = np.arange(len(f)) * FP / 1000; f = np.where(f > 0, f * 2 ** (0.18 * np.sin(2 * np.pi * 0.6 * tt) / 12), 0)
        a = np.ascontiguousarray(np.clip(a + ar, 0, 0.999)); sp3 = formante(s2, 1.03) if nome in ("ninar", "sussurro") else s2
        y = sint(f, sp3, a, SR, FP)
        if nome == "romantico": y = y + sint(f * 2 ** (4 / 12), s2, a, SR, FP)[:len(y)] * 0.18
        if nome == "sonho":
            alto = sint(f * 2, formante(s2, 1.1), np.ascontiguousarray(np.clip(a + 0.3, 0, 0.999)), SR, FP)[:len(y)]
            y = _ecos(y + alto * 0.2, SR, [(0.35, 0.35), (0.7, 0.2), (1.05, 0.1)])
        if nome == "bossa": y = _ecos(y, SR, [(0.22, 0.15)])
        return _abafa(y, SR, fc) * 0.8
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
