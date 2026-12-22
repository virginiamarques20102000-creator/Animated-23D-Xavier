"""Trilha "dreamcore" original (por código): lenta e sonhadora, como no vídeo de referência.
Pad desafinado com fita gasta, "coral" de vogal com vibrato e notas que escorregam (glides), caixinha de
música com eco longo, grave suave, chiado de fita. Sem bateria. Dó maior (combina com as notas do canto).
  python3 musica_dream.py saida.wav [duracao]
"""
import sys, wave, numpy as np

SR = 44100; DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 64.0
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(21)
BEAT = 60 / 62; ACORDE_S = 8 * BEAT


def fftconv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h)))); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]


def lp(x, fc):
    k = int(SR / fc * 5) + 1; a = np.exp(-2 * np.pi * fc / SR); return fftconv(x, (1 - a) * a ** np.arange(k))


def reverb(x, seg=4.0, brilho=3500, seed=1):
    r = np.random.default_rng(seed); k = int(seg * SR)
    ir = r.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir = lp(ir, brilho); ir[:500] = 0
    return fftconv(x, ir / np.sqrt(np.sum(ir ** 2)) * 0.35)


def hz(m): return 440 * 2 ** ((m - 69) / 12)


wow = 0.006 * np.sin(2 * np.pi * 0.31 * t) + 0.002 * np.sin(2 * np.pi * 4.1 * t)
ACORDES = [[50, 57, 60, 64, 65], [46, 57, 62, 65, 72], [41, 57, 60, 64, 67], [48, 55, 62, 64, 67]]  # Dm9 Bbmaj9 Fmaj9 Cadd9 — mar aberto / espaço nostálgico

pad = np.zeros(N); grave = np.zeros(N)
for b in range(int(DUR / ACORDE_S) + 1):
    a = int(b * ACORDE_S * SR); n = min(N - a, int((ACORDE_S + 1.5) * SR))
    if n <= 0: break
    tt = np.arange(n) / SR; env = np.minimum(tt / 1.8, 1) * np.minimum(1, (ACORDE_S + 1.5 - tt) / 1.5)
    for m in ACORDES[b % 4][1:]:
        for det in (-0.12, 0.1):
            f = hz(m + det) * (1 + wow[a:a + n]); ph = 2 * np.pi * np.cumsum(f) / SR
            pad[a:a + n] += (2 * ((ph / (2 * np.pi)) % 1) - 1) * env * 0.05
    f = hz(ACORDES[b % 4][0] - 12) * (1 + wow[a:a + n]); grave[a:a + n] += np.sin(2 * np.pi * np.cumsum(f) / SR) * env * 0.3
pad = lp(pad, 1400)

# "coral" sonhador: notas longas com vibrato e escorregadas entre elas (como na referência)
MEL = [74, 77, 81, 79, 77, 74, 72, 74, 76, 77, 79, 77, 76, 72, 74, 69]
pos_n = (t / (2 * BEAT)).astype(int) % len(MEL)
alvo = hz(np.array(MEL)[pos_n] + 0.0)
alvo = np.convolve(alvo, np.ones(int(0.18 * SR)) / int(0.18 * SR), "same")  # escorrega entre notas
vib = 1 + 0.012 * np.sin(2 * np.pi * 5.2 * t) * np.clip(((t % (2 * BEAT)) - 0.3) / 0.5, 0, 1)
ph = 2 * np.pi * np.cumsum(alvo * vib * (1 + wow)) / SR
voz = sum(np.sin(ph * k) * a for k, a in [(1, 1), (2, 0.5), (3, 0.35), (4, 0.2), (5, 0.12)])
# formante de vogal "ooo" (dois picos) por filtragem simples
voz = lp(voz, 1100) * 0.6 + (voz - lp(voz, 600)) * 0.15
ataque = np.clip((t % (2 * BEAT)) / 0.25, 0, 1) * 0.7 + 0.3
voz *= ataque * 0.08 * np.clip((t - 1.0) / 2, 0, 1)

# caixinha de música
cx = np.zeros(N)
ARP = [0, 4, 7, 11, 12, 7, 4, 2]
for j, tt0 in enumerate(np.arange(0, DUR, BEAT / 2)):
    b = int(tt0 / ACORDE_S) % 4; m = ACORDES[b][1] + 24 + ARP[j % 8] - (ACORDES[b][1] % 12 - 5 if False else 0)
    i = int(tt0 * SR); n = min(N - i, int(1.6 * SR)); x = np.arange(n) / SR
    s = (np.sin(2 * np.pi * hz(m) * x) + 0.3 * np.sin(2 * np.pi * hz(m) * 3.01 * x)) * np.exp(-x * 3.2)
    cx[i:i + n] += s * (0.035 if j % 2 == 0 else 0.022)

# guizos de trenó (sininhos) bem baixinhos, no tempo — clima de Natal antigo
gz = np.zeros(N)
for j, tt0 in enumerate(np.arange(0, DUR, BEAT / 2)):
    i = int(tt0 * SR); n = min(N - i, int(0.35 * SR)); x = np.arange(n) / SR
    s_ = sum(np.sin(2 * np.pi * f * x + k) for k, f in enumerate([5400, 6720, 7900, 9300])) * np.exp(-x * 14) * (rng.random() * 0.4 + 0.6)
    gz[i:i + n] += s_ * (0.006 if j % 2 else 0.01)
onda_mar = lp(rng.standard_normal(N), 900) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 7.5)) ** 2 * 0.06   # ondas do mar respirando
mix = pad + grave + voz + cx * 1.2 + onda_mar
mix = mix + reverb(mix, 4.5, 3200) * 0.9
mix += lp(rng.standard_normal(N), 7000) * 0.004
mix = np.tanh(mix * 1.6) / 1.6
mix /= np.abs(mix).max() + 1e-9; mix *= 0.85
fi, fo = int(0.25 * SR), int(2.5 * SR); mix[:fi] *= np.linspace(0, 1, fi); mix[-fo:] *= np.linspace(1, 0, fo)
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
print("ok", DUR)
