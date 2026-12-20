"""AMOSTRA de "sambinha" v3. A voz NÃO é picotada: cada frase falada inteira (Fish) ganha melodia de samba do mesmo
jeito do canto aprovado (cada trecho com voz recebe uma nota; a última vogal estica), só que voz única e natural
(sem coral), com deslize entre notas e vibrato leve. A MÚSICA se encaixa na voz: cada frase começa num tempo forte,
o andamento é calculado pelo tamanho das frases e a batida COMEÇA JUNTO com a primeira palavra.
  python3 samba.py  -> amostra_samba.mp3
"""
import sys, subprocess, wave, numpy as np, pyworld as pw
sys.path.insert(0, "../ceia"); sys.argv = sys.argv[:1]
from canto import trechos
SR = 44100; FP = 5.0
rng = np.random.default_rng(7)
N = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
TRANSP = -4
def nota(s): return N[s[:-1]] * 2 ** (int(s[-1]) - 4 + TRANSP / 12)

# melodia por frase (as notas vão para os trechos com voz, em ordem; a última estica)
LETRA = [
    ("f1", ["E3", "E3", "G3", "E3", "D3", "C3", "D3", "E3"], 0.55),     # Tia Neide comeu feijão
    ("f2", ["E3", "F3", "G3", "A3", "G3", "F3", "E3", "D3"], 0.55),     # farofa, passa e pavê
    ("f3", ["D3", "F3", "F3", "A3", "G3", "F3", "E3", "G3"], 0.55),     # deu meia-noite, foi abraçar
    ("f4", ["G3", "A3", "G3", "E3", "D3", "E3", "D3", "C3"], 0.8),      # e o peido não quis esperar!
]
ACORDES = [["C3", "E3", "G3", "C4"], ["A2", "E3", "G3", "C#4"], ["D3", "F3", "A3", "C4"], ["G2", "F3", "B3", "D4"]]


def le(p):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ac", "1", "-ar", str(SR), "/tmp/_s.wav"], check=True)
    w = wave.open("/tmp/_s.wav"); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768


def canta(fid, mel, segura):
    x = le(f"voz/{fid}.mp3")
    # corta o silêncio do começo: a frase começa exatamente no tempo forte
    a = int(np.argmax(np.abs(x) > 0.02 * np.abs(x).max())); x = x[max(0, a - int(0.01 * SR)):]
    f0, t = pw.harvest(x, SR, frame_period=FP, f0_floor=60, f0_ceil=400)
    sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    seg = trechos(f0, x); hop = int(SR * FP / 1000)
    forte = lambda sg: np.sqrt(np.mean(x[sg[0] * hop:sg[1] * hop] ** 2)); ref = np.median([forte(sg) for sg in seg])
    while len(seg) > 1 and ((seg[-1][1] - seg[-1][0]) < 20 or forte(seg[-1]) < 0.5 * ref): seg = seg[:-1]
    k = len(seg); notas = [nota(mel[min(len(mel) - 2, int(i * (len(mel) - 1) / max(k - 1, 1)))]) for i in range(k - 1)] + [nota(mel[-1])]
    idx = []; alvo = []; estic = []; ant = 0
    for j, ((s0, s1), nt) in enumerate(zip(seg, notas)):
        idx += list(range(ant, s0)); alvo += [nt] * (s0 - ant); estic += [0] * (s0 - ant)
        if j == k - 1:   # última vogal: estica segurando a nota
            v = [i for i in range(s0, s1) if f0[i] > 0] or list(range(s0, s1)); m0 = v[len(v) // 4]; m1 = max(m0 + 3, v[-1 - len(v) // 4])
            n = int(segura * 1000 / FP); parte = list(range(s0, m0)) + list(np.linspace(m0, m1, n).round().astype(int)) + list(range(m1, s1))
            idx += parte; alvo += [nt] * len(parte); estic += [0] * (m0 - s0) + [1] * n + [0] * (s1 - m1)
        else:
            idx += list(range(s0, s1)); alvo += [nt] * (s1 - s0); estic += [0] * (s1 - s0)
        ant = s1
    idx += list(range(ant, len(f0))); alvo += [notas[-1]] * (len(f0) - ant); estic += [0] * (len(f0) - ant)
    idx = np.array(idx); alvo = np.array(alvo); estic = np.array(estic); fr = np.arange(len(idx)) * FP / 1000
    # deslize suave entre notas (média móvel em escala log) + 20% da entonação original + vibrato na nota segurada
    la = np.log2(alvo); la = np.convolve(np.r_[[la[0]] * 6, la, [la[-1]] * 6], np.ones(13) / 13, "valid")
    orig = f0[idx]; med = np.median(f0[f0 > 0]); dev = np.where(orig > 0, np.clip(np.log2(np.maximum(orig, 1) / med), -0.3, 0.3), 0)
    cnt = np.cumsum(estic) * FP / 1000; vib = 0.025 * np.sin(2 * np.pi * 5.5 * fr) * np.clip((cnt - 0.12) / 0.2, 0, 1) * estic
    f = 2 ** (la + dev * 0.2 + vib); f = np.where((orig > 0) | (estic == 1), f, 0.0)
    apx = ap[idx].copy(); apx[estic == 1] = np.minimum(apx[estic == 1], np.median(ap[f0 > 0], axis=0))
    y = pw.synthesize(np.ascontiguousarray(f), np.ascontiguousarray(sp[idx]), np.ascontiguousarray(apx), SR, FP)
    return y / (np.abs(y).max() + 1e-9)


def reverb(x, seg=0.9, mix=0.08):
    k = int(seg * SR); ir = rng.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir[:400] = 0
    n = 1 << int(np.ceil(np.log2(len(x) + k))); w = np.fft.irfft(np.fft.rfft(np.r_[x, np.zeros(k)], n) * np.fft.rfft(ir, n), n)[:len(x)]
    return x * (1 - mix) + w / (np.abs(w).max() + 1e-9) * np.abs(x).max() * mix


# ---------- instrumentos ----------
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def surdo(forte): n = int(0.6 * SR); t = np.arange(n) / SR; f = 62 + 40 * np.exp(-t / 0.03); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.22 if forte else 0.06) * (1 if forte else 0.45)
def tamborim(): n = int(0.09 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 820 * t) * 0.6 + rng.standard_normal(n) * 0.35) * env(n, 0.0005, 0.018) * 0.5
def ganza(ac): n = int(0.07 * SR); x = rng.standard_normal(n); x = np.diff(np.r_[0, x]); return x * env(n, 0.004, 0.02) * (0.22 if ac else 0.1)
def pluck(f, d=0.9, brilho=0.5):  # Karplus-Strong
    n = int(d * SR); p = int(SR / f); buf = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n): j = i % p; y[i] = buf[j]; buf[j] = 0.997 * (brilho * buf[j] + (1 - brilho) * buf[(j + 1) % p])
    return y * env(n, 0.002, d * 0.5)
def cavaco(acorde): return sum(pluck(nota(nt) * 2, 0.35, 0.6) * 0.18 for nt in acorde[1:])


def batida(n_semi, SEMI, n_frase):
    L = int((n_semi * SEMI + 2) * SR); m = np.zeros(L)
    def pos(s, x, g=1.0):
        i = int(s * SEMI * SR); j = min(L, i + len(x)); m[i:j] += x[:j - i] * g
    TAMB = [1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1]
    CAV = [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0]
    pc = {}
    for s in range(n_semi):
        if s % 8 == 0: pos(s, surdo(False))
        if s % 8 == 4: pos(s, surdo(True))
        if TAMB[s % 16]: pos(s, tamborim(), 0.8 if s % 4 else 1)
        pos(s, ganza(s % 4 == 3))
        ac = ACORDES[min(s // n_frase, 3)]
        if CAV[s % 16]:
            if tuple(ac) not in pc: pc[tuple(ac)] = cavaco(ac)
            pos(s, pc[tuple(ac)], 0.9)
        if s % 8 in (0, 4, 6): pos(s, pluck(nota(ac[0]) / 2, 0.7, 0.3) * (0.55 if s % 8 != 6 else 0.35))
    return m


if __name__ == "__main__":
    vozes = [canta(f, m, h) for f, m, h in LETRA]
    # andamento: cada frase ocupa 2 compassos de 2/4 (16 semicolcheias); a maior frase cabe com folga
    slot = max(len(v) for v in vozes) / SR + 0.15; SEMI = slot / 16; print("BPM", round(60 / SEMI / 4, 1))
    n_semi = 16 * len(vozes) + 8
    bat = batida(n_semi, SEMI, 16)
    voz = np.zeros(len(bat))
    for k, y in enumerate(vozes):
        i = int(k * slot * SR); voz[i:i + len(y)] += y[:len(voz) - i]
    voz = reverb(voz / np.abs(voz).max())
    mix = voz * 1.0 + bat / np.abs(bat).max() * 0.35
    fim = int((n_semi * SEMI + 0.3) * SR); mix = mix[:fim]; mix[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))
    mix = mix / np.abs(mix).max() * 0.9
    with wave.open("/tmp/_samba.wav", "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_samba.wav", "-af", "loudnorm=I=-14:TP=-1", "-b:a", "192k", "amostra_samba.mp3"], check=True)
    print("ok", round(len(mix) / SR, 2), "s")
