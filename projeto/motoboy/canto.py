"""Canto do vídeo MANGA COM LEITE (cópia do canto aprovado do xixi/ceia): o MESMO efeito aprovado (teste D) — autotune WORLD + coral —, mas sem tempos por
letra (Fish não dá): cada trecho com voz (núcleo de sílaba) recebe uma nota; o trecho marcado é esticado.
  python3 canto.py            -> voz/<id>_fx.wav para s1..s5
  python3 canto.py --mostra   -> lista os trechos com voz de cada fala cantada
"""
import sys, json, subprocess, wave, numpy as np, pyworld as pw
sys.path.insert(0, "../chiclete")
from efeitos_canto import aplica_efeito, sint
SR = 44100; FP = 5.0
G2, A2, B2, C3, D3, E3, F3, G3, A3, B3, C4 = 98.0, 110.0, 123.47, 130.81, 146.83, 164.81, 174.61, 196.0, 220.0, 246.94, 261.63


def le(p):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ac", "1", "-ar", str(SR), "/tmp/claude-0/s/130717451166/scratchpad/_c.wav"], check=True)
    w = wave.open("/tmp/claude-0/s/130717451166/scratchpad/_c.wav"); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768


def trechos(f0, x):
    """sílabas: dentro das partes com voz, corta nos vales de volume (entre picos a >=110 ms)"""
    hop = int(SR * FP / 1000); n = len(f0)
    e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(x) else 0 for i in range(n)])
    e = np.convolve(e, np.ones(5) / 5, "same"); v = f0 > 0
    # partes com voz (buracos curtos juntados)
    segs = []; i = 0
    while i < n:
        if v[i]:
            j = i
            while j < n and v[j]: j += 1
            segs.append([i, j]); i = j
        else: i += 1
    m = []
    for sg in segs:
        if m and sg[0] - m[-1][1] < 7: m[-1][1] = sg[1]
        else: m.append(sg)
    out = []
    for a, b in m:
        if b - a < 8: continue
        pk = [i for i in range(a + 1, b - 1) if e[i] >= e[i - 1] and e[i] >= e[i + 1] and e[i] > 0.35 * e[a:b].max()]
        sel = []
        for p in sorted(pk, key=lambda p: -e[p]):
            if all(abs(p - q) >= 22 for q in sel): sel.append(p)
        sel.sort(); cortes = [a]
        for p, q in zip(sel, sel[1:]): cortes.append(p + int(np.argmin(e[p:q])))
        cortes.append(b)
        out += [[c0, c1] for c0, c1 in zip(cortes, cortes[1:]) if c1 - c0 >= 8]
    return out


# notas por trecho com voz; ("*", nota, segundos, nota_final) estica aquele trecho
MELODIA = {   # lá menor (sem si, pra quinta do coral não desafinar)
    "s1": [E3, G3, A3, C4, A3, G3, E3, G3, ("*", A3, 1.1, G3), E3],   # Cin|quen|ta|graus|no|Rio|de|Ja|NEI|ro
    "s2": [E3, A3, A3, C4, A3, G3, E3, G3, A3, G3, E3, ("*", A3, 1.0, G3), E3],   # Ca|de|o|co|di|go|pa|ssao|co|di|go|DO|na
    "s3": [A3, C4, C4, C4, A3, G3, G3, A3, C4, A3, G3, ("*", C4, 1.1, A3), A3],
}
SILABAS = {"s1": [(.20,.56),(.66,.91),(.97,1.08),(1.12,1.55),(1.58,1.72),(1.74,2.13),(2.16,2.30),(2.30,2.45),(2.46,2.71),(2.71,2.94)],
           "s2": [(.23,.38),(.40,.57),(.57,.69),(.78,1.01),(1.02,1.17),(1.18,1.39),(1.73,1.90),(1.90,2.16),(2.24,2.49),(2.49,2.60),(2.60,2.82),(3.04,3.32),(3.33,3.66)]}
SILABAS["s3"] = SILABAS["s2"]


def coral_menor(f, sp, ap):
    """mesmo coral aprovado, mas com a terça DENTRO de lá menor (dó, fá e sol pedem terça maior; o resto, menor)"""
    pc = np.round(12 * np.log2(np.where(f > 0, f, 440) / 440) + 69).astype(int) % 12; ter = np.where(np.isin(pc, (7, 0, 5)), 4, 3)
    vozes = [sint(f, sp, ap, SR, FP)]
    for semi, det, atraso, g in [(ter, 1.004, .012, .55), (7, .996, .02, .55), (-12, 1.0, 0, .35)]:
        y = sint(np.ascontiguousarray(f * 2 ** (semi / 12) * det), sp, ap, SR, FP); vozes.append(np.concatenate([np.zeros(int(atraso * SR)), y])[:len(vozes[0])] * g)
    return sum(vozes)


def canta(fid, x):
    f0, t = pw.harvest(x, SR, frame_period=FP, f0_floor=60, f0_ceil=400)
    sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    seg = trechos(f0, x); mel = MELODIA[fid]
    if fid in SILABAS: seg = [[int(a * 1000 / FP), int(b * 1000 / FP)] for a, b in SILABAS[fid]]
    hop = int(SR * FP / 1000); forca_seg = lambda sg: np.sqrt(np.mean(x[sg[0] * hop:sg[1] * hop] ** 2))
    ref = np.median([forca_seg(sg) for sg in seg])
    # tira do fim restos curtos ou fracos (o 's', respiração) para esticar a última sílaba DE VERDADE
    while fid not in SILABAS and len(seg) > 1 and ((seg[-1][1] - seg[-1][0]) < 20 or forca_seg(seg[-1]) < 0.5 * ref): seg = seg[:-1]
    # se o número de trechos não bater, distribui as notas proporcionalmente (a última sempre no último trecho)
    if len(seg) != len(mel):
        base = mel[:-1]; k = len(seg) - 1
        mel = [base[min(len(base) - 1, int(i * len(base) / max(k, 1)))] for i in range(k)] + [mel[-1]]
    idx = []; notas = []; forca = []; ant = 0
    for (a, b), nt in zip(seg, mel):
        idx += list(range(ant, a)); notas += [0.0] * (a - ant); forca += [0] * (a - ant)
        if isinstance(nt, tuple):
            _, nota, dur, nf = nt
            vv = [i for i in range(a, b) if f0[i] > 0]
            if len(vv) < 12:  # sílaba sussurrada (o Fish solta o "co" final sem voz): usa o núcleo de energia da PRÓPRIA sílaba e força voz nela
                ee0 = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(a, b)]); vv = [a + i for i in range(b - a) if ee0[i] > 0.4 * ee0.max()]
            # estica só o MIOLO forte da vogal (o rabo que já está sumindo soa como frase cortada)
            ee = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in vv]); fortes = [i for i, e in zip(vv, ee) if e > 0.6 * ee.max()]
            if len(fortes) >= 6: vv = fortes
            m0 = vv[len(vv) // 5]; m1 = max(m0 + 3, vv[-1 - len(vv) // 5])
            n = int(dur * 1000 / FP)
            parte = list(range(a, m0)) + list(np.linspace(m0, m1, n).round().astype(int)) + list(range(m1, b))
            k_fim = int(0.25 * 1000 / FP); nts = [nota] * (len(parte) - k_fim) + [nf] * k_fim
            idx += parte; notas += nts; forca += [0] * (m0 - a) + [1] * n + [0] * (b - m1)
        else:
            idx += list(range(a, b)); notas += [nt] * (b - a); forca += [0] * (b - a)
        ant = b
    idx += list(range(ant, len(f0))); notas += [0.0] * (len(f0) - ant); forca += [0] * (len(f0) - ant)
    idx = np.array(idx); notas = np.array(notas); forca = np.array(forca)
    f = np.where((f0[idx] > 0) | (forca == 1), notas, 0.0); f = np.where(notas > 0, f, 0.0)
    # portamento: troca de nota suave (35 ms) dentro de cada trecho com voz — sem degrau/estalo entre notas
    v = f > 0; lf = np.log(np.where(v, f, 1.0)); w = 7; out = lf.copy()
    for i in np.where(v)[0]:
        a0, b0 = max(0, i - w), min(len(f), i + w + 1); m = v[a0:b0]; out[i] = lf[a0:b0][m].mean()
    f = np.where(v, np.exp(out), 0.0)
    ap2 = ap[idx].copy(); ap2[forca == 1] = np.minimum(ap2[forca == 1], np.median(ap[f0 > 0], axis=0) * 0.6)   # vogal esticada sempre "cantada"
    y = coral_menor(f, np.ascontiguousarray(sp[idx]), np.ascontiguousarray(ap2))
    # volume CONSTANTE na vogal esticada (sem tremer/sumir): ganho suave puxando o envelope pra mediana
    h = np.where(forca == 1)[0]
    if len(h):
        a0, b0 = int(h[0] * FP / 1000 * SR), min(len(y), int((h[-1] + 1) * FP / 1000 * SR))
        from scipy.ndimage import uniform_filter1d
        env = np.sqrt(uniform_filter1d(y ** 2, int(0.05 * SR)) + 1e-9); alvo = np.median(env[a0:b0])
        g = np.ones(len(y)); g[a0:b0] = np.clip(alvo / env[a0:b0], 0.6, 2.5); g = uniform_filter1d(g, int(0.06 * SR)); y = y * g
    return y, len(seg)


def reverb(x, seg=1.4, mix=0.15):
    r = np.random.default_rng(1); k = int(seg * SR); ir = r.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir[:300] = 0
    n = 1 << int(np.ceil(np.log2(len(x) + k))); w = np.fft.irfft(np.fft.rfft(np.r_[x, np.zeros(k)], n) * np.fft.rfft(ir, n), n)[:len(x) + k]
    w = w / (np.abs(w).max() + 1e-9) * np.abs(x).max(); return np.r_[x, np.zeros(k)] * (1 - mix) + w * mix


if __name__ == "__main__":
    import os
    for fid in MELODIA:
        if not os.path.exists(f"voz/{fid}.mp3"): continue
        x = le(f"voz/{fid}.mp3")
        if "--mostra" in sys.argv:
            f0, t = pw.harvest(x, SR, frame_period=FP, f0_floor=60, f0_ceil=400); s = trechos(f0, x)
            s = [q for q in s]; print(fid, len(s), "sílabas:", [(round(a * FP / 1000, 2), round(b * FP / 1000, 2)) for a, b in s], "nota média", int(np.median(f0[f0 > 0]))); continue
        y, n = canta(fid, x); y = reverb(y); y = y / (np.abs(y).max() + 1e-9) * 0.89
        with wave.open(f"voz/{fid}_fx.wav", "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype(np.int16).tobytes())
        print(fid, n, "trechos", round(len(y) / SR, 2), "s")
