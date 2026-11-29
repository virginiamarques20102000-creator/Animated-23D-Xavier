"""Trilha e efeitos do teste "The Poison Taster" (30 s, 16:9), sintetizados por código nos tempos das palavras.
Música medieval leve (alaúde dedilhado + bordão de quinta + tamborzinho), efeitos em cada ação.
Saída: som/mix.wav (estéreo 48 kHz). O volume final (-14 LUFS) é feito no ffmpeg."""
import json, re, sys, wave, numpy as np
SEM_VOZ = "--sem-voz" in sys.argv
SR = 48000; D = 30.0; OFF = 0.6; N = int(D * SR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)
P = json.load(open("som/palavras.json"))
_c = {}
T = {}
for p in P:
    k = re.sub(r"[^a-z]", "", p["w"].lower()); n = _c.get(k, 0); _c[k] = n + 1; T[(k, n)] = p["s"] + OFF
w = lambda k, n=0: T[(k, n)]

def put(x, t0, g=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i >= N or j <= i: return
    a = np.cos((pan + 1) * np.pi / 4); b = np.sin((pan + 1) * np.pi / 4)
    L[i:j] += x[: j - i] * g * a * 1.41; R[i:j] += x[: j - i] * g * b * 1.41
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def lp(x, k): return np.convolve(x, np.ones(k) / k, "same")
def ruido(d): return rng.normal(0, 1, int(d * SR))
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------- música: alaúde em ré dórico + bordão + tamborzinho; para na queda, volta, tensão no fim ----------
mus = np.zeros(N)
def soma(buf, x, t0, g):
    i = int(t0 * SR); j = min(len(buf), i + len(x))
    if i < len(buf): buf[i:j] += x[: j - i] * g
def alaude(f, d=0.8):
    n = int(d * SR); x = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * k * x + k) * np.exp(-x * (4 + k * 3)) / k ** 0.8 for k in (1, 2, 3, 4, 5)) * np.minimum(1, x / 0.002)
def bordao(f, d):
    n = int(d * SR); x = np.arange(n) / SR
    s = sum(np.sign(np.sin(2 * np.pi * f * k * x)) * 0.3 / k for k in (1, 1.5, 2))
    return lp(s, 18) * np.minimum(1, x / 0.6) * np.minimum(1, (d - x) / 0.6)
def tambor(g=1.0):
    n = int(0.25 * SR); x = np.arange(n) / SR
    return (np.sin(2 * np.pi * (110 + 60 * np.exp(-x * 30)) * x) * np.exp(-x * 14) + lp(rng.normal(0, 1, n), 3) * np.exp(-x * 40) * 0.3) * g
bpm = 112; bt = 60 / bpm
melodia = [62, 65, 67, 69, 67, 65, 64, 62, 69, 72, 71, 69, 67, 65, 67, 69]   # ré dórico
def trecho(t0, t1, g=1.0, oit=0):
    t = t0; k = 0
    while t < t1:
        soma(mus, alaude(hz(melodia[k % 16] + oit)), t, 0.16 * g)
        if k % 2 == 0: soma(mus, alaude(hz([50, 57][(k // 2) % 2]), 0.6), t, 0.1 * g)
        if k % 4 == 0: soma(mus, tambor(), t, 0.25 * g)
        if k % 4 == 3: soma(mus, tambor(0.5), t + bt / 4, 0.18 * g)
        t += bt / 2; k += 1
queda = w("collapsed") + 0.82
trecho(0.0, queda, 1.0); soma(mus, bordao(hz(38), queda), 0, 0.09)
trecho(w("some") - 0.1, w("good") + 0.6, 0.85, 0); soma(mus, bordao(hz(38), w("good") - w("some") + 0.6), w("some") - 0.1, 0.07)
n = int((D - w("surviving")) * SR); x = np.arange(n) / SR
for f, g in [(hz(38), 0.12), (hz(39), 0.08), (hz(50), 0.05)]: soma(mus, np.sin(2 * np.pi * f * x) * np.minimum(1, x / 0.4) * np.minimum(1, (n / SR - x) / 0.6) * (1 + 0.3 * np.sin(2 * np.pi * 6 * x)), w("surviving"), g)
trecho(26.9, 29.6, 0.9, 12)
put(mus, 0, 0.55); put(np.roll(mus, 500), 0, 0.15, 0.6)

# ---------- ambiente: salão (tochas crepitando), mar no narval ----------
crep = np.zeros(N)
for i in range(260): t0 = rng.uniform(0, D); m = int(0.01 * SR); i0 = int(t0 * SR); crep[i0:i0 + m] += rng.normal(0, 1, m)[: len(crep[i0:i0 + m])] * env(m, 0.0005, 0.002)[: len(crep[i0:i0 + m])]
put(lp(crep, 2), 0, 0.05, -0.3)
mar0, mar1 = w("it", 1) - 0.07, w("the", 6) - 0.07
ondas = lp(ruido(mar1 - mar0), 40); x = np.arange(len(ondas)) / SR; ondas *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.6 * x)) * np.minimum(1, x / 0.08) * np.minimum(1, (x[-1] - x) / 0.1); ondas /= np.abs(ondas).max()
put(ondas, mar0, 0.25)

# ---------- efeitos ----------
def whoosh(d=0.45):
    n = int(d * SR); xx = ruido(d); u = np.arange(n) / n; y = np.zeros(n)
    for s in range(0, n, 2400): k = int(np.interp(s / n, [0, 0.5, 1], [60, 6, 60])) or 1; y[s:s + 2400] = lp(xx[s:s + 2400], k)
    return y * np.sin(np.pi * u) ** 2 / (np.abs(y).max() + 1e-9)
def baque(f=70, d=0.5):
    n = int(d * SR); x = np.arange(n) / SR
    return np.sin(2 * np.pi * (f + 80 * np.exp(-x * 25)) * x) * env(n, 0.002, d * 0.35) + lp(rng.normal(0, 1, n), 6) * env(n, 0.001, 0.03) * 0.8
def mordida():
    n = int(0.16 * SR); return (rng.normal(0, 1, n) - lp(rng.normal(0, 1, n), 4)) * env(n, 0.001, 0.03) * 1.2
def mastigar(d):
    out = np.zeros(int(d * SR))
    for k in range(int(d / 0.2)):
        m = int(0.08 * SR); s = lp(rng.normal(0, 1, m), 3) * env(m, 0.005, 0.02); i = int(k * 0.2 * SR); out[i:i + m] += s[: len(out[i:i + m])]
    return out
def gole():
    n = int(0.25 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(180 + 500 * x / 0.25) / SR) * env(n, 0.01, 0.06)
def clink(f=2600, g=1.0):
    n = int(0.4 * SR); x = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * r * x) * np.exp(-x * a) for r, a in [(1, 14), (1.52, 18), (2.31, 24)]) * env(n, 0.0005, 0.2) * 0.4 * g
def plop():
    n = int(0.3 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(300 + 900 * np.exp(-x * 30)) / SR) * env(n, 0.002, 0.05)
def borbulha(d):
    out = np.zeros(int(d * SR))
    for k in range(int(d * 14)):
        m = int(0.06 * SR); x = np.arange(m) / SR; f = rng.uniform(500, 1100); s = np.sin(2 * np.pi * np.cumsum(f + 1500 * x) / SR) * env(m, 0.002, 0.015); i = int(rng.uniform(0, d - 0.07) * SR); out[i:i + m] += s
    return out
def brilho():
    out = np.zeros(int(0.9 * SR))
    for k, m in enumerate([84, 88, 91, 96, 100]): n = int(0.4 * SR); x = np.arange(n) / SR; s = np.sin(2 * np.pi * hz(m) * x) * np.exp(-x * 7); i = int(k * 0.07 * SR); out[i:i + n] += s
    return out
def moedas():
    out = np.zeros(int(0.5 * SR))
    for k in range(9): s = clink(rng.uniform(3000, 5200), 0.6); i = int(rng.uniform(0, 0.2) * SR); out[i:i + len(s)] += s[: len(out) - i]
    return out
def engasgo():
    n = int(0.5 * SR); x = np.arange(n) / SR; v = lp(rng.normal(0, 1, n), 5) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * x))) * np.sin(np.pi * x / x[-1])
    return v + np.sin(2 * np.pi * (220 - 80 * x) * x) * 0.3 * np.sin(np.pi * x / x[-1])
def sting():
    n = int(1.2 * SR); x = np.arange(n) / SR; return sum(np.sin(2 * np.pi * hz(m) * x) for m in (50, 53, 56)) * env(n, 0.005, 0.5) * 0.4

for t0 in [w("castle") - 0.15, w("one") - 0.2, w("dangerous") - 0.15, w("royal") - 0.15, w("the", 2) - 0.2, w("taster") - 0.15, w("before") - 0.2, w("king") - 0.15, w("he") - 0.15,
           w("if") - 0.2, w("king", 1) - 0.15, w("feasted") - 0.15, w("if", 1) - 0.2, w("collapsed") + 0.2, w("king", 2) - 0.15, w("escaped") - 0.15, w("some") - 0.2, w("unicorn") - 0.15,
           w("believing") - 0.15, w("poison", 1) - 0.2, mar0 - 0.15, w("narwhal") - 0.15, w("tusk") - 0.15, mar1 - 0.15, w("good") - 0.15, w("surviving") - 0.2, w("spend") - 0.15, w("hard") - 0.15]:
    put(whoosh(), t0, 0.22, rng.uniform(-0.4, 0.4))
put(baque(55, 0.9), w("poison") - 0.05, 0.5)                                   # título
put(mordida(), w("bite") + 0.45, 0.55, -0.3); put(mastigar(1.0), w("ate") + 0.1, 0.25, -0.3)
put(mastigar(1.3), w("feasted") - 0.1, 0.22, 0.2)
put(engasgo(), w("collapsed") + 0.05, 0.32, -0.3)
put(baque(65, 0.6), w("collapsed") + 0.82, 0.9, -0.3); 
put(sting(), w("king", 2), 0.35)
put(brilho(), w("unicorn"), 0.12, 0.3); put(plop(), w("wine") - 0.05, 0.4, 0.3)
put(brilho(), w("detect") - 0.2, 0.15, 0.3); put(borbulha(1.2), w("poison", 1) - 0.05, 0.3, 0.3); put(sting(), w("poison", 1), 0.25)
for t0 in [w("narwhal") - 0.3, w("narwhal") + 0.95]: put(lp(ruido(0.8), 8) * env(int(0.8 * SR), 0.01, 0.25), t0, 0.5)
put(baque(70, 0.4), w("tusk") + 0.02, 0.35)                                     # carimbo
put(whoosh(0.45), w("pay") - 0.05, 0.25); put(moedas(), w("pay") + 0.4, 0.5, -0.3)
put(gole(), w("hard") + 0.3, 0.35)
put(baque(50, 1.2), 26.9, 0.6)                                                  # cartela final
# ---------- voz por cima ----------
wv = wave.open("som/voz.wav"); v = np.frombuffer(wv.readframes(wv.getnframes()), np.int16).astype(np.float64) / 32768
if wv.getnchannels() == 2: v = v[::2]
i0 = int(OFF * SR); vv = np.zeros(N); m = min(N - i0, len(v)); vv[i0:i0 + m] = v[:m]
envv = np.convolve(np.abs(vv), np.ones(4800) / 4800, "same"); duck = 1 - 0.4 * np.clip(envv / (envv.max() + 1e-9) * 3, 0, 1)
if SEM_VOZ: vv[:] = 0; duck = 1
L *= duck; R *= duck; L += vv * 1.6; R += vv * 1.6
pk = max(np.abs(L).max(), np.abs(R).max()); L /= pk / 0.9; R /= pk / 0.9
out = (np.stack([L, R], 1) * 32767).astype(np.int16)
o = wave.open("som/mix_sem_voz.wav" if SEM_VOZ else "som/mix.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes(out.tobytes()); o.close()
print("ok", D)
