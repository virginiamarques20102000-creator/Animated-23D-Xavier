"""Trilha e efeitos do vulcão (prévia). Voz: narração Piper pt_BR cadu (som/voz_dialogos.wav = narração, sem falas).
Música: Kevin MacLeod, "Dark Fog" e "Lasting Hope" (incompetech.com, CC BY 4.0), baixa e abaixando sob a voz.
Efeitos sintetizados por código, sincronizados às palavras (som/palavras.json), sempre abaixo da narração.
Saída: som/mix.wav (estéreo 48 kHz); o volume final (-14 LUFS) é feito no ffmpeg."""
import json, wave, re, unicodedata, numpy as np
SR = 48000; OFF = 0.5
P = json.load(open("som/palavras.json"))
norm = lambda w: re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", w.lower()))
FR, cur = [], []
for p in P:
    cur.append(p)
    if re.search(r"[.?!]$", p["w"]): FR.append(cur); cur = []
def T(i, k=None, n=0):
    if k is None: return FR[i][0]["s"] + OFF
    l = [p for p in FR[i] if norm(p["w"]) == k]; return l[min(n, len(l) - 1)]["s"] + OFF
FIM = FR[-1][-1]["e"] + OFF; D = float(int(np.ceil(FIM + 5))); N = int(D * SR)
rng = np.random.default_rng(31)
L = np.zeros(N); R = np.zeros(N)

def put(x, t0, g=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i < 0 or i >= N or j <= i: return
    a = np.cos((pan + 1) * np.pi / 4) * 1.41; b = np.sin((pan + 1) * np.pi / 4) * 1.41
    L[i:j] += x[: j - i] * g * a; R[i:j] += x[: j - i] * g * b
def ruido(d): return rng.normal(0, 1, int(round(d * SR)))
def banda(x, lo=0, hi=20000):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def nrm(x): return x / (np.max(np.abs(x)) + 1e-9)
def fades(x, a, b): n = len(x); t = np.arange(n) / SR; return x * np.minimum(1, t / max(a, 1e-3)) * np.minimum(1, (n / SR - t) / max(b, 1e-3))

# ---------- sons ----------
def boom(d=3.0, grave=38):
    n = int(d * SR); t = np.arange(n) / SR
    corpo = banda(ruido(d), 20, 600) * env(n, 0.01, 0.55)
    estalo = banda(ruido(d), 800, 6000) * env(n, 0.002, 0.08)
    sub = np.sin(2 * np.pi * (grave + 30 * np.exp(-t * 6)) * t) * env(n, 0.005, 0.7)
    cauda = banda(ruido(d), 30, 250) * env(n, 0.3, 1.2) * 0.5
    return nrm(corpo + 0.35 * estalo + 1.2 * sub + cauda)
def desmorona(d=2.5, k=40):
    x = banda(ruido(d), 40, 400) * env(int(d * SR), 0.05, 0.9) * 0.6
    for _ in range(k):
        t0 = rng.uniform(0, d * 0.7); m = int(rng.uniform(0.03, 0.12) * SR); pass
        g = banda(ruido(m / SR), rng.uniform(150, 600), rng.uniform(1500, 4000)) * env(m, 0.001, rng.uniform(0.01, 0.04))
        i = int(t0 * SR); x[i:i + m] += g[: len(x) - i] * rng.uniform(0.3, 1)
    return nrm(x)
def chiado(d=1.5): return nrm(banda(ruido(d), 2500, 12000) * env(int(d * SR), 0.01, 0.4))
def plop(f0=180):
    d = 0.25; n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.5 * np.exp(-t * 30))) / SR) * env(n, 0.002, 0.05)
def baque(f=55, d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    return nrm(np.sin(2 * np.pi * f * t) * env(n, 0.002, 0.08) + banda(ruido(d), 60, 900) * env(n, 0.001, 0.03) * 0.6)
def passo():
    d = 0.18; n = int(d * SR)
    return nrm(banda(ruido(d), 150, 2500) * env(n, 0.002, 0.025) + banda(ruido(d), 1500, 6000) * env(n, 0.01, 0.04) * 0.4)
def whoosh(d=1.0, sobe=True):
    n = int(d * SR); t = np.arange(n) / SR; x = ruido(d); k = t / d if sobe else 1 - t / d
    a = banda(x, 300, 1200) * k + banda(x, 1200, 5000) * k ** 3
    return nrm(fades(a * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2, 0.05, 0.1))
def tremor(d=1.5):
    n = int(d * SR); t = np.arange(n) / SR
    return nrm(fades(banda(ruido(d), 20, 120) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)), 0.2, 0.6))

# ---------- ambiente: ronco do vulcão + borbulhar de lava (em todo o vídeo) ----------
amb = banda(ruido(D), 18, 90); amb = nrm(amb) * (0.75 + 0.25 * np.sin(2 * np.pi * np.arange(N) / SR / 7.3))
put(fades(amb, 2, 3), 0, 0.10)
ar = nrm(banda(ruido(D), 400, 2500)); put(fades(ar, 2, 3), 0, 0.012)
t = 0.4
while t < D - 1:
    put(plop(rng.uniform(90, 260)), t, rng.uniform(0.02, 0.05), rng.uniform(-0.7, 0.7)); t += rng.exponential(0.45)
# crepitar das brasas
for _ in range(int(D * 6)):
    m = int(0.004 * SR); put(rng.normal(0, 1, m) * env(m, 0.0005, 0.001), rng.uniform(0, D - 0.1), rng.uniform(0.005, 0.02), rng.uniform(-1, 1))

# ---------- eventos sincronizados ----------
put(baque(48, 1.2), T(0) - 0.05, 0.22)                        # "Dia um" — contador
put(baque(42, 0.8), T(1, "trinta"), 0.26)                     # carimbo "30 DIAS"
tq = T(2, "cair")                                             # pedra cai na lava
put(whoosh(0.55), tq - 0.55, 0.06, 0.3); put(plop(70) * 3, tq, 0.18, 0.3); put(chiado(1.4), tq + 0.02, 0.07, 0.3)
te = T(2, "enganado"); put(tremor(1.6), te - 0.1, 0.28); put(desmorona(1.2, 12), te + 0.1, 0.07)
put(whoosh(0.7), T(3) - 0.7, 0.10)                            # flash para o futuro (dia 30)
put(baque(40, 0.9), T(3, "trigesimo") - 0.1, 0.18)
tx = T(3, "explodir")                                         # três explosões
for dt, g, pan in [(0, 0.40, 0.2), (0.5, 0.30, -0.5), (0.9, 0.26, 0.7)]: put(boom(3.0, 36 + 6 * dt), tx + dt, g, pan)
put(tremor(2.4), tx, 0.25); put(desmorona(2.5, 30), tx + 0.3, 0.06)
td = T(4, "destruido"); put(desmorona(2.4, 50), td - 0.45, 0.20); put(baque(36, 1.0), td + 0.05, 0.25); put(tremor(1.3), td, 0.18)
tp = T(4, "desapareceriam")                                   # ponte racha e cai
put(desmorona(0.6, 20), tp - 0.4, 0.14, 0.1); put(baque(50, 0.6), tp, 0.18); put(whoosh(0.9, False), tp + 0.1, 0.05)
put(boom(2.0, 45), tp + 0.95, 0.18); put(chiado(2.0), tp + 1.0, 0.09)
t0 = T(4, "correr") - 0.3; tdm = T(4, "desmoronando")         # a fuga
k = 0
while t0 + k * 0.29 < tdm + 1.5:
    put(passo(), t0 + k * 0.29, 0.10, -0.15 if k % 2 else 0.15); k += 1
put(tremor(1.5), T(4, "correr"), 0.15); put(desmorona(3.0, 70), tdm - 0.5, 0.24); put(boom(2.5, 40), tdm + 0.2, 0.26, 0.5); put(tremor(2.8), tdm, 0.25)
tw = T(5, "pesadelo") - 0.2; put(whoosh(1.0), T(5) - 1.0, 0.07)  # volta ao dia 1: silêncio e respiração
inspira = banda(ruido(0.8), 500, 3000) * np.sin(np.pi * np.linspace(0, 1, int(0.8 * SR))) ** 2
put(nrm(inspira), tw + 0.1, 0.05)

# ---------- voz (narração + fala do personagem) ----------
w = wave.open("som/voz_dialogos.wav"); sr = w.getframerate()
v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
if w.getnchannels() == 2: v = v.reshape(-1, 2).mean(1)
v = np.interp(np.arange(int(len(v) * SR / sr)) / SR, np.arange(len(v)) / sr, v)
v = v * (0.5 / (np.max(np.abs(v)) + 1e-9))
VZ = np.zeros(N); i = int(OFF * SR); VZ[i:i + len(v)] = v[: N - i]

# ---------- música: baixa, abaixando quando há voz ----------
def faixa(nome):
    w = wave.open(f"som/musica/{nome}.wav"); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64).reshape(-1, 2) / 32768
    return x * (0.1 / (np.sqrt(np.mean(x[: SR * 60] ** 2)) + 1e-9))
M = np.zeros((N, 2))
a = faixa("dark_fog")[: int(T(3) * SR) + SR]; n = len(a); kk = np.ones(n); tt = np.arange(n) / SR
kk *= np.minimum(1, tt / 3) * np.minimum(1, (n / SR - tt) / 1.0); M[:n] += a * kk[:, None]
b = faixa("lasting_hope"); i0 = int((T(5) - 0.5) * SR); n = N - i0; b = b[: n]; tt = np.arange(len(b)) / SR
M[i0:i0 + len(b)] += b * (np.minimum(1, tt / 2.5) * np.minimum(1, (len(b) / SR - tt) / 2.5))[:, None] * 0.9
# no futuro (dia 30) a música some; fica só o caos
lvl = np.convolve(np.abs(VZ), np.ones(SR // 5) / (SR // 5), "same"); duck = 1 - 0.55 * np.clip(lvl / 0.04, 0, 1)
duck = np.convolve(duck, np.ones(SR // 4) / (SR // 4), "same")
L += M[:, 0] * duck * 0.55; R += M[:, 1] * duck * 0.55
L += VZ; R += VZ
pk = max(np.max(np.abs(L)), np.max(np.abs(R))); L /= pk / 0.95; R /= pk / 0.95
out = (np.stack([L, R], 1) * 32767).astype(np.int16)
w = wave.open("som/mix.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print("mix", D, "s")
