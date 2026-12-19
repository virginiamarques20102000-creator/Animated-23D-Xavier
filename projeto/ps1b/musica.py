# Trilha original no estilo "Flawed Mangoes": lo-fi sonhador e nostálgico, acordes com sétima e nona,
# sintetizador desafinado com fita gasta (wow/flutter), arpejo de piano elétrico com eco,
# melodia de onda suave com vibrato, bateria abafada em 12 bits com swing, baixo grave com
# "pumping" do bumbo, chiado de fita. Composição própria (não copia nenhuma música).
#   python3 musica.py saida.wav [duracao] [entra_bateria]
import sys, wave, os
import numpy as np

SR = 44100
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 40.0
BAT = float(sys.argv[3]) if len(sys.argv) > 3 else 6.4
N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(int(os.environ.get('SEED', 42)))
BPM = float(os.environ.get('BPM', 78)); TRANSP = float(os.environ.get('TRANSP', 0)); BEAT = 60 / BPM; BAR = 4 * BEAT

def fftconv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h)))); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]
def lp(x, fc):
    k = int(SR / fc * 5) + 1; a = np.exp(-2 * np.pi * fc / SR); return fftconv(x, (1 - a) * a ** np.arange(k))
def hp(x, fc): return x - lp(x, fc)
def reverb(x, seg=2.5, seed=1, brilho=4000):
    r = np.random.default_rng(seed); k = int(seg * SR)
    ir = r.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir = lp(ir, brilho); ir[:200] = 0
    return fftconv(x, ir / np.sqrt(np.sum(ir ** 2)) * 0.5)
def nota(m): return 440 * 2 ** ((m + TRANSP - 69) / 12)
def adsr(n, a, d, s, r_, total):
    e = np.ones(n) * s; ia, idd, ir = int(a * SR), int(d * SR), int(r_ * SR)
    ia = min(ia, n); e[:ia] = np.linspace(0, 1, ia, endpoint=False)
    j = min(n, ia + idd); e[ia:j] = np.linspace(1, s, j - ia)
    ton = min(n, int(total * SR)); e[ton:] = s * np.exp(-np.arange(n - ton) / SR / max(r_, 1e-3) * 4)
    return e

# progressão (2 compassos cada? não: 1 compasso cada), voicings abertos
ACORDES = [  # Fmaj9, Em7, Dm9, Cmaj7/G -> volta
    [41, 53, 57, 60, 64, 67],
    [40, 52, 55, 59, 62, 67],
    [38, 50, 53, 57, 60, 64],
    [43, 48, 52, 55, 59, 62],
]
nbar = int(np.ceil(DUR / BAR)) + 1

wow = 0.0035 * np.sin(2 * np.pi * 0.55 * t) + 0.0008 * np.sin(2 * np.pi * 5.7 * t) + 0.0012 * np.sin(2 * np.pi * 0.13 * t + 1)
def fita(x):  # desafina de leve como fita velha (atraso variável)
    idx = np.clip(np.arange(len(x)) - (wow + 0.006) * SR, 0, len(x) - 1)
    return np.interp(idx, np.arange(len(x)), x)

# ---------- bumbo (para o pumping) ----------
kick_t = []
for b in range(nbar):
    for pos in [0, 1.5, 2.5] if b % 2 else [0, 2.5]:
        tt = b * BAR + pos * BEAT
        if BAT <= tt < DUR - BAR * 0.5: kick_t.append(tt)
pump = np.ones(N)
for tt in kick_t:
    i = int(tt * SR); k = min(N - i, int(0.45 * SR)); x = np.arange(k) / SR
    pump[i:i + k] = np.minimum(pump[i:i + k], 1 - 0.55 * np.exp(-x * 9))

# ---------- pad desafinado ----------
pad = np.zeros(N)
for b in range(nbar):
    a = b * BAR; ac = ACORDES[b % 4]; i0 = int(a * SR)
    if i0 >= N: break
    n = min(N - i0, int((BAR + 1.2) * SR)); x = np.arange(n) / SR; env = adsr(n, 0.5, 0.5, 0.85, 0.9, BAR)
    for m in ac[1:]:
        f = nota(m)
        for dtn in (-0.11, -0.04, 0.04, 0.11):
            ph = (f * (1 + dtn / 100 * 12 / 12) * x + rng.random()) % 1
            pad[i0:i0 + n] += (2 * ph - 1) * env * 0.05
pad = fita(lp(pad, 1700))
pad = pad + 0.35 * reverb(pad, 3.0, 2, 2500)
pad *= pump

# ---------- arpejo de piano elétrico (FM) com eco ----------
ep = np.zeros(N)
padrao = [1, 3, 2, 4, 5, 3, 4, 2]
for b in range(nbar):
    ac = ACORDES[b % 4]
    for s, gi in enumerate(padrao):
        tt = b * BAR + s * BEAT / 2 + (0.03 if s % 2 else 0)  # swing
        i0 = int(tt * SR)
        if i0 >= N: break
        m = ac[gi] + 12; f = nota(m); n = min(N - i0, int(1.6 * SR)); x = np.arange(n) / SR
        e = np.exp(-x * 3.2); mod = 1.8 * np.exp(-x * 7) * np.sin(2 * np.pi * f * x)
        ep[i0:i0 + n] += np.sin(2 * np.pi * f * x + mod) * e * (0.16 + 0.05 * rng.random())
ep = lp(ep, 4200)
eco = np.zeros(N); d = int(BEAT * 0.75 * SR)
for k, g in enumerate([0.45, 0.25, 0.12]): eco[d * (k + 1):] += ep[:N - d * (k + 1)] * g
ep = fita(ep + eco); ep = ep + 0.3 * reverb(ep, 2.2, 3)
ep *= 0.6 + 0.4 * pump

# ---------- melodia (onda quase quadrada suave, vibrato, entra depois do intro) ----------
MEL = [  # (compasso, tempo, nota, duração em tempos)
    (0, 0, 76, 1.5), (0, 1.5, 74, 0.5), (0, 2, 72, 2),
    (1, 0, 71, 1), (1, 1, 72, 1), (1, 2, 74, 2),
    (2, 0, 77, 1.5), (2, 1.5, 76, 0.5), (2, 2, 74, 1), (2, 3, 72, 1),
    (3, 0, 71, 3), (3, 3, 67, 1),
    (4, 0, 76, 1.5), (4, 1.5, 77, 0.5), (4, 2, 79, 2),
    (5, 0, 76, 1), (5, 1, 74, 1), (5, 2, 72, 2),
    (6, 0, 74, 1.5), (6, 1.5, 72, 0.5), (6, 2, 69, 2),
    (7, 0, 71, 4),
]
lead = np.zeros(N)
inicio = 2  # compassos de introdução
for rep in range(8):
    for (cb, bt, m, du) in MEL:
        tt = (inicio + rep * 8 + cb) * BAR + bt * BEAT
        i0 = int(tt * SR)
        if i0 >= N: break
        n = min(N - i0, int((du * BEAT + 0.6) * SR)); x = np.arange(n) / SR
        f = nota(m) * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * x) * np.clip(x / 0.3, 0, 1))
        f *= 1 - 0.03 * np.exp(-x * 25)  # entrada "escorregando" de baixo
        ph = np.cumsum(f) / SR
        w = np.tanh(2.2 * np.sin(2 * np.pi * ph)) * 0.7 + 0.3 * np.sin(4 * np.pi * ph)
        lead[i0:i0 + n] += w * adsr(n, 0.02, 0.2, 0.7, 0.35, du * BEAT) * 0.13
lead = fita(lp(lead, 2600))
lead = np.round(lead * 512) / 512  # leve bitcrush
lead = lead + 0.4 * reverb(lead, 2.6, 4)

# ---------- baixo ----------
bx = np.zeros(N)
for b in range(nbar):
    tt = b * BAR; i0 = int(tt * SR)
    if i0 >= N or tt < BAT - BAR: continue
    for pos, oit in [(0, 0), (2.5, 0), (3.5, 12)] if b % 2 else [(0, 0), (2, 0)]:
        j0 = int((tt + pos * BEAT) * SR)
        if j0 >= N: break
        n = min(N - j0, int(1.4 * BEAT * SR)); x = np.arange(n) / SR; f = nota(ACORDES[b % 4][0] + oit)
        bx[j0:j0 + n] += (np.sin(2 * np.pi * f * x) + 0.25 * np.sin(4 * np.pi * f * x)) * adsr(n, 0.01, 0.15, 0.6, 0.15, BEAT * 1.1) * 0.35
bx = lp(bx, 500)

# ---------- bateria lo-fi ----------
dr = np.zeros(N)
def hit(tt, som):
    i0 = int(tt * SR)
    if i0 >= N: return
    n = min(N - i0, len(som)); dr[i0:i0 + n] += som[:n]
x = np.arange(int(0.5 * SR)) / SR
KICK = np.sin(2 * np.pi * (48 + 110 * np.exp(-x * 30)) * x) * np.exp(-x * 7) * 0.9
SN = (lp(rng.standard_normal(len(x)), 5000) * np.exp(-x * 16) * 0.5 + np.sin(2 * np.pi * 190 * x) * np.exp(-x * 25) * 0.4)
HH = hp(rng.standard_normal(int(0.08 * SR)), 6000) * np.exp(-np.arange(int(0.08 * SR)) / SR * 60) * 0.18
for tt in kick_t: hit(tt, KICK)
for b in range(nbar):
    for s in range(8):
        tt = b * BAR + s * BEAT / 2 + (0.045 if s % 2 else 0)
        if not (BAT <= tt < DUR - BAR * 0.5): continue
        if s in (2, 6): hit(tt, SN)
        hit(tt, HH * (0.6 if s % 2 else 1.0))
    if b % 4 == 3 and BAT <= b * BAR + 3.75 * BEAT < DUR - BAR: hit(b * BAR + 3.75 * BEAT, SN * 0.45)  # ghost
dr = dr + 0.22 * reverb(dr, 1.2, 5, 3000)
dr = np.round(np.tanh(dr * 1.4) * 2048) / 2048  # 12 bits + saturação
dr = lp(dr, 7000)

# ---------- mixagem ----------
L = pad * 0.9 + ep * 0.8 + lead * 0.95 + bx * 0.45 + dr * 0.6
Rr = pad * 0.9 + fita(ep) * 0.7 + lead * 0.9 + bx * 0.45 + dr * 0.6
hiss = lp(rng.standard_normal(N), 9000) * 0.006
crk = np.zeros(N); p = rng.integers(0, N, int(DUR * 4)); crk[p] = rng.standard_normal(len(p)) * 0.25; crk = hp(crk, 2000)
L += hiss + crk; Rr += hiss + crk
st = np.stack([L, Rr], 1)
st = np.tanh(st * 1.2) / np.tanh(1.2)  # saturação de fita
st = lp(st[:, 0], 9500)[:, None] * [1, 0] + lp(st[:, 1], 9500)[:, None] * [0, 1]
st /= np.abs(st).max() + 1e-9; st *= 0.89
fi = int(1.2 * SR); fo = int(2.0 * SR)
st[:fi] *= np.linspace(0, 1, fi)[:, None]; st[-fo:] *= np.linspace(1, 0, fo)[:, None]
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
print("ok", DUR, "s")
