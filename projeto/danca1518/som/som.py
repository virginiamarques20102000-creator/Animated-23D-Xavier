"""Trilha e efeitos de "The Dancing Plague of 1518" (~182 s), sintetizados por código nos tempos das frases.
Saída: som/mix.wav (estéreo 48 kHz); o volume final (-14 LUFS) é feito no ffmpeg."""
import json, wave, numpy as np
SR = 48000; OFF = 0.5
P = json.load(open("som/palavras.json"))
FR = []; cur = []
for p in P:
    cur.append(p)
    if p["w"][-1] in ".?!": FR.append(cur); cur = []
if cur: FR.append(cur)
F = lambda i: FR[i][0]["s"] + OFF
def W(i, k):
    for p in FR[i]:
        if "".join(c for c in p["w"].lower() if c.isalpha()) == k: return p["s"] + OFF
    raise KeyError(k)
FIM = FR[-1][-1]["e"] + OFF; D = float(int(FIM + 4.2) + 1); N = int(D * SR)
rng = np.random.default_rng(15)
L = np.zeros(N); R = np.zeros(N)
def put(x, t0, g=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i >= N or j <= i or i < 0: return
    a = np.cos((pan + 1) * np.pi / 4); b = np.sin((pan + 1) * np.pi / 4)
    L[i:j] += x[: j - i] * g * a * 1.41; R[i:j] += x[: j - i] * g * b * 1.41
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def lp(x, k): return np.convolve(x, np.ones(k) / k, "same")
def ruido(d): return rng.normal(0, 1, int(d * SR))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
mus = np.zeros(N)
def soma(x, t0, g):
    i = int(t0 * SR); j = min(N, i + len(x))
    if 0 <= i < N: mus[i:j] += x[: j - i] * g
def alaude(f, d=0.8):
    n = int(d * SR); x = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * k * x + k) * np.exp(-x * (4 + k * 3)) / k ** 0.8 for k in (1, 2, 3, 4, 5)) * np.minimum(1, x / 0.002)
def flauta(f, d):
    n = int(d * SR); x = np.arange(n) / SR; vib = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * x)
    return (np.sin(2 * np.pi * f * vib * x) + 0.25 * np.sin(4 * np.pi * f * vib * x) + 0.02 * rng.normal(0, 1, n)) * np.minimum(1, x / 0.04) * np.minimum(1, (d - x) / 0.06)
def bordao(f, d):
    n = int(d * SR); x = np.arange(n) / SR
    return lp(sum(np.sign(np.sin(2 * np.pi * f * k * x)) * 0.3 / k for k in (1, 1.5, 2)), 18) * np.minimum(1, x / 0.8) * np.minimum(1, (d - x) / 0.8)
def tambor(g=1.0):
    n = int(0.25 * SR); x = np.arange(n) / SR
    return (np.sin(2 * np.pi * (110 + 60 * np.exp(-x * 30)) * x) * np.exp(-x * 14) + lp(rng.normal(0, 1, n), 3) * np.exp(-x * 40) * 0.3) * g
def coro(f, d):
    n = int(d * SR); x = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * r * (1 + 0.003 * np.sin(2 * np.pi * (4 + k) * x)) * x) / (k + 1) for k, r in enumerate((1, 1.5, 2, 3))) * np.minimum(1, x / 1.0) * np.minimum(1, (d - x) / 1.0)
def sino(f):
    n = int(3.5 * SR); x = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * r * x) * np.exp(-x * a) for r, a in [(1, 0.9), (2.0, 1.3), (2.4, 1.8), (3.0, 2.4), (4.2, 3.0)]) * np.minimum(1, x / 0.003) * 0.4
melodia = [62, 65, 67, 69, 67, 65, 64, 62, 69, 72, 71, 69, 67, 65, 67, 69]
def trecho(t0, t1, g=1.0, oit=0, bpm=104, tamb=True, flt=False):
    bt = 60 / bpm; t = t0; k = 0
    while t < t1:
        soma(alaude(hz(melodia[k % 16] + oit)), t, 0.15 * g)
        if k % 2 == 0: soma(alaude(hz([50, 57][(k // 2) % 2]), 0.6), t, 0.1 * g)
        if tamb and k % 4 == 0: soma(tambor(), t, 0.25 * g)
        if tamb and k % 4 == 3: soma(tambor(0.5), t + bt / 4, 0.18 * g)
        if flt and k % 4 == 0: soma(flauta(hz(melodia[(k + 3) % 16] + 12), bt * 1.8), t, 0.07 * g)
        t += bt / 2; k += 1
def drone(t0, t1, g=0.09, notas=(38, 45)):
    for m in notas: soma(bordao(hz(m), t1 - t0), t0, g)
# --- mapa da música ---
drone(0, F(13) - 0.3, 0.1, (38, 39))                       # gancho: drone dissonante
trecho(F(13) - 0.2, F(20) - 0.2, 0.8, 0, 96, False)         # Estrasburgo: alaúde sem tambor
drone(F(20), F(30), 0.06, (38, 45))                         # Troffea dançando sozinha: só o bordão
for i, t in enumerate(np.arange(F(20) + 1, F(30), 2.2)): soma(flauta(hz([74, 72, 69, 70][i % 4]), 1.8), t, 0.05)
drone(F(30), F(37), 0.1, (38, 39, 44))                      # contágio: tensão
for t in np.arange(F(30), F(37), 60 / 70): soma(tambor(0.8), t, 0.3)
trecho(F(37), F(41), 0.6, 0, 100, False)                    # médicos
trecho(F(41), F(46) - 0.1, 1.1, 0, 132, True, True)         # a "cura": festa rápida
drone(F(46), F(50), 0.08, (38, 39))                         # desastre: silêncio tenso
for m, t0 in [(50, F(50)), (57, F(52)), (53, F(55))]: soma(coro(hz(m), 7), t0, 0.07); soma(coro(hz(m + 7), 7), t0, 0.04)
trecho(F(55), F(58), 0.7, -12, 88, False)                   # estrada e capela
drone(F(58), F(66), 0.09, (38, 45, 51))                     # mistério
trecho(F(66) - 0.2, D - 0.5, 0.9, 12, 104, True, True)      # fim
put(mus, 0, 0.55); put(np.roll(mus, 600), 0, 0.15, 0.6)
# --- efeitos ---
def whoosh(d=0.45):
    n = int(d * SR); xx = ruido(d); u = np.arange(n) / n; y = np.zeros(n)
    for s in range(0, n, 2400): k = int(np.interp(s / n, [0, 0.5, 1], [60, 6, 60])) or 1; y[s:s + 2400] = lp(xx[s:s + 2400], k)
    return y * np.sin(np.pi * u) ** 2 / (np.abs(y).max() + 1e-9)
def baque(f=70, d=0.5):
    n = int(d * SR); x = np.arange(n) / SR
    return np.sin(2 * np.pi * (f + 80 * np.exp(-x * 25)) * x) * env(n, 0.002, d * 0.35) + lp(rng.normal(0, 1, n), 6) * env(n, 0.001, 0.03) * 0.8
def coracao(t0, t1, bpm=72):
    for t in np.arange(t0, t1, 60 / bpm): put(baque(50, 0.25), t, 0.45); put(baque(45, 0.2), t + 0.18, 0.3)
def passos(t0, t1, ritmo=0.31, g=0.12):
    for t in np.arange(t0, t1, ritmo): n = int(0.08 * SR); put(lp(rng.normal(0, 1, n), 4) * env(n, 0.002, 0.02), t + rng.uniform(-0.03, 0.03), g, rng.uniform(-0.3, 0.3))
def multidao(t0, t1, g=0.12):
    n = int((t1 - t0) * SR); x = lp(rng.normal(0, 1, n), 30); x *= 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 2.3 * np.arange(n) / SR)); x /= np.abs(x).max() + 1e-9
    put(x * np.minimum(1, np.arange(n) / SR / 0.4) * np.minimum(1, (n / SR - np.arange(n) / SR) / 0.4), t0, g)
def trovao():
    n = int(2.5 * SR); x = np.arange(n) / SR; return lp(rng.normal(0, 1, n), 40) * np.exp(-x * 1.4) * (1 + 2 * np.exp(-x * 8)) * 3
def chuva(t0, t1): n = int((t1 - t0) * SR); put(rng.normal(0, 1, n) - lp(rng.normal(0, 1, n), 3), t0, 0.03)
def martelo(t): n = int(0.12 * SR); x = np.arange(n) / SR; put((np.sin(2 * np.pi * 1200 * x) + lp(rng.normal(0, 1, n), 2)) * env(n, 0.001, 0.02), t, 0.25, 0.2)
def rangido(t): n = int(0.9 * SR); x = np.arange(n) / SR; put(np.sin(2 * np.pi * np.cumsum(300 + 120 * np.sin(2 * np.pi * 3 * x)) / SR) * np.sin(np.pi * x / x[-1]) * 0.4, t, 0.25)
def vento(t0, t1, g=0.05): n = int((t1 - t0) * SR); x = lp(rng.normal(0, 1, n), 80); x /= np.abs(x).max(); put(x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * np.arange(n) / SR)), t0, g)
CORTES = [0, 1, 4, 5, 7, 8, 9, 10, 11, 12, 13, 15, 17, 18, 19, 20, 21, 23, 24, 25, 27, 28, 30, 31, 34, 35, 36, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 66]
for f in CORTES[1:]: put(whoosh(), F(f) - 0.25, 0.2, rng.uniform(-0.4, 0.4))
coracao(0.3, F(7)); passos(0.2, F(7), 0.3, 0.14)
multidao(F(7), F(8), 0.18); passos(F(7), F(8), 0.08, 0.06)
put(trovao(), F(8) + 0.1, 0.35); put(trovao(), F(9) + 0.5, 0.3); chuva(F(9), F(10))
for f, k in [(8, None), (11, None), (21, None), (39, "hot"), (46, None), (49, "historians"), (53, "banned"), (54, "forbidden"), (62, "panic")]:
    put(baque(60, 0.5), (W(f, k) if k else F(f)) + 0.15, 0.55)
vento(F(13), F(15), 0.06); multidao(F(17), F(18), 0.1); rangido(W(20, "walks") - 0.4)
passos(W(20, "begins"), F(30), 0.34, 0.1); put(baque(55, 0.6), W(28, "collapses") + 0.1, 0.4)
passos(F(31), F(37), 0.12, 0.08); multidao(F(33), F(37), 0.16)
multidao(F(42), F(48), 0.14)
for t in np.arange(F(43), F(44), 0.27): martelo(t)
put(baque(60, 0.6), W(48, "fainted") + 0.4, 0.5)
for t0 in [F(51), F(56)]: put(sino(hz(57)), t0, 0.25); put(sino(hz(64)), t0 + 1.4, 0.15)
vento(F(55), F(56), 0.07); passos(F(55), F(56), 0.25, 0.1)
put(baque(45, 1.2), FIM - 0.3, 0.6)
# --- voz ---
w = wave.open("som/voz.wav"); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
i0 = int(OFF * SR); vv = np.zeros(N); m = min(N - i0, len(v)); vv[i0:i0 + m] = v[:m]
e = np.convolve(np.abs(vv), np.ones(4800) / 4800, "same"); duck = 1 - 0.45 * np.clip(e / (e.max() + 1e-9) * 3, 0, 1)
L *= duck; R *= duck; L += vv * 1.7; R += vv * 1.7
pk = max(np.abs(L).max(), np.abs(R).max()); L /= pk / 0.9; R /= pk / 0.9
o = wave.open("som/mix.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.stack([L, R], 1) * 32767).astype(np.int16).tobytes()); o.close()
print("ok", D)
