"""Cantoria CALMA de verdade (diferente do coral): melodia nova e tranquila, VÁRIAS vogais esticadas,
autotune SUAVE (a nota puxa a voz, mas guarda parte da entonação natural), escorrega entre as notas,
voz soprada, vibrato lento, uma voz só. Gera efeitos_canto/calmo_*.mp3
  python3 canto_calmo.py
"""
import json, subprocess, numpy as np, pyworld as pw
from voz_efeitos import le, grava, reverb, lp, SR, FP, VOGAIS

E3, G3, A3, B3, C4, D4, E4, F4, G4 = 164.81, 196.0, 220.0, 246.94, 261.63, 293.66, 329.63, 349.23, 392.0
# (pedaço do texto, nota) ou (pedaço, (nota, segundos esticando a vogal, nota final))
MELODIAS = {
    "ninar": [("Vai ", E4), ("fi", D4), ("car ", (C4, 0.55, C4)), ("gru", D4), ("da", C4), ("do ", A3), ("na ", A3),
              ("bar", C4), ("ri", (D4, 0.6, C4)), ("ga ", A3), ("por ", G3), ("se", A3), ("te ", C4), ("a", (A3, 1.2, G3)), ("nos!", A3)],
    "balada": [("Vai ", C4), ("fi", E4), ("car ", (G4, 0.5, E4)), ("gru", E4), ("da", D4), ("do ", C4), ("na ", C4),
               ("bar", D4), ("ri", (E4, 0.55, D4)), ("ga ", C4), ("por ", A3), ("se", C4), ("te ", D4), ("a", (C4, 1.4, C4)), ("nos!", C4)],
    "bossa": [("Vai ", A3), ("fi", A3), ("car ", B3), ("gru", C4), ("da", B3), ("do ", (A3, 0.35, G3)), ("na ", G3),
              ("bar", A3), ("ri", B3), ("ga ", (A3, 0.4, G3)), ("por ", E3), ("se", G3), ("te ", A3), ("a", (B3, 0.9, A3)), ("nos!", A3)],
    "triste": [("Vai ", A3), ("fi", C4), ("car ", (B3, 0.5, A3)), ("gru", A3), ("da", G3), ("do ", E3), ("na ", E3),
               ("bar", G3), ("ri", (A3, 0.6, G3)), ("ga ", E3), ("por ", E3), ("se", G3), ("te ", A3), ("a", (C4, 0.5, B3)), ("nos!", (A3, 0.7, A3))],
}
# estilo: (andamento, quanto guarda da entonação natural, ms de escorregada, ar extra, vibrato Hz, vibrato semitons, abafa Hz)
ESTILO = {"ninar": (1.12, 0.35, 90, 0.15, 4.6, 0.3, 3800), "balada": (1.08, 0.3, 70, 0.08, 5.2, 0.4, 6000),
          "bossa": (1.05, 0.45, 50, 0.12, 5.0, 0.15, 4500), "triste": (1.15, 0.35, 110, 0.2, 4.3, 0.35, 3500)}


def canta(x, al, nome):
    mel = MELODIAS[nome]; k_and, natural, leg, ar, vhz, vst, fc = ESTILO[nome]
    f0, t = pw.harvest(x, SR, frame_period=FP, f0_floor=70, f0_ceil=500)
    sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    N = len(f0); fr = lambda s: int(round(s * 1000 / FP))
    chars, ini, fim = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    assert "".join(p for p, _ in mel) == "".join(chars)
    med = np.median(f0[f0 > 0])
    pos = 0; idx = []; notas = []; esticado = []
    for k, (pd, nt) in enumerate(mel):
        a = ini[pos]; b = fim[pos + len(pd) - 1] if k < len(mel) - 1 else t[-1]
        a0 = fr(a) if k else 0
        if isinstance(nt, tuple):
            nota, dur, nota_fim = nt
            vi = max(i for i in range(pos, pos + len(pd)) if chars[i] in VOGAIS)
            va, vb = fr(ini[vi]), fr(fim[vi]); m0 = va + (vb - va) // 4; m1 = max(m0 + 3, vb - (vb - va) // 4)
            while m0 < m1 and f0[m0] == 0: m0 += 1
            while m1 > m0 and f0[m1] == 0: m1 -= 1
            parte = list(range(a0, m0)) + list(np.linspace(m0, m1, fr(dur)).round().astype(int)) + list(range(m1, fr(b)))
            nf = fr(0.3); nts = [nota] * (len(parte) - nf) + [nota_fim] * nf
            est = [0] * (m0 - a0) + [1] * fr(dur) + [0] * (len(parte) - (m0 - a0) - fr(dur))
        else:
            parte = list(range(a0, min(fr(b), N))); nts = [nt] * len(parte); est = [0] * len(parte)
        idx += parte; notas += nts; esticado += est; pos += len(pd)
    idx = np.clip(np.array(idx), 0, N - 1); notas = np.array(notas); esticado = np.array(esticado)
    # andamento mais lento
    j = np.clip(np.round(np.linspace(0, len(idx) - 1, int(len(idx) * k_and))).astype(int), 0, len(idx) - 1)
    idx, notas, esticado = idx[j], notas[j], esticado[j]
    orig = f0[idx]; voz = (orig > 0) | (esticado == 1)
    # autotune SUAVE: a nota manda, mas guarda 'natural' da entonação da fala
    rel = np.where(orig > 0, orig / med, 1.0)
    f = np.where(voz, notas * rel ** natural, 0.0)
    # escorrega entre as notas (legato)
    w = max(1, int(leg / FP)); lf = np.log(np.where(voz, f, 1.0)); ult = lf[np.argmax(voz)]
    for i in range(len(lf)):
        if voz[i]: ult = lf[i]
        else: lf[i] = ult
    lf = np.convolve(np.pad(lf, (w, w), mode="edge"), np.ones(2 * w + 1) / (2 * w + 1), "same")[w:-w]
    f = np.where(voz, np.exp(lf), 0.0)
    # vibrato lento que cresce nas vogais esticadas
    c = np.zeros(len(f)); n = 0
    for i in range(len(f)): n = n + 1 if esticado[i] else 0; c[i] = n * FP / 1000
    tt = np.arange(len(f)) * FP / 1000
    f = np.where(voz, f * 2 ** (vst * np.clip((c - 0.2) / 0.4, 0, 1) * np.sin(2 * np.pi * vhz * tt) / 12), 0.0)
    a = np.ascontiguousarray(np.clip(ap[idx] + ar, 0, 0.999))
    y = pw.synthesize(np.ascontiguousarray(f), np.ascontiguousarray(sp[idx]), a, SR, FP)
    Y = np.fft.rfft(y); fq = np.fft.rfftfreq(len(y), 1 / SR); y = np.fft.irfft(Y / (1 + (fq / fc) ** 4), len(y))
    return reverb(y, seg=1.8, mix=0.22)


if __name__ == "__main__":
    x = le("voz/f3.mp3"); al = json.load(open("voz/f3.json"))
    for i, nome in enumerate(["ninar", "balada", "bossa", "triste"], 1):
        grava(canta(x, al, nome), "/tmp/_c.wav")
        arq = f"efeitos_canto/calmo_{i}_{nome}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_c.wav", "-af", "loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-b:a", "192k", arq], check=True)
        print(arq)
