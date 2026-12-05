"""Trilha completa do vídeo do vulcão (24 min): narração (Piper pt_BR jeff), música baixa abaixando sob a voz,
ambiente do vulcão e efeitos sincronizados às ações de cada plano (som/eventos.json, gerado por gerar_planos.py).
Música: Kevin MacLeod (incompetech.com), CC BY 4.0 — créditos na descrição.
Saída: som/mix.wav (estéreo 48 kHz). O volume final (-14 LUFS) é feito no ffmpeg."""
import json, wave, re, unicodedata, numpy as np
SR = 48000; OFF = 0.5
P = json.load(open("som/palavras.json")); EV = json.load(open("som/eventos.json"))
norm = lambda w: re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", w.lower()))
FR, cur = [], []
for p in P:
    cur.append(p)
    if re.search(r"[.?!]$", p["w"]): FR.append(cur); cur = []
def T(i, k=None):
    if k is None: return FR[i][0]["s"] + OFF
    return [p for p in FR[i] if norm(p["w"]) == k][0]["s"] + OFF
FIM = FR[-1][-1]["e"] + OFF; D = float(int(np.ceil(FIM + 5))); N = int(D * SR)
rng = np.random.default_rng(2077)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
def put(x, t0, g=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i < 0 or i >= N or j <= i: return
    a = np.cos((pan + 1) * np.pi / 4) * 1.41; b = np.sin((pan + 1) * np.pi / 4) * 1.41
    L[i:j] += (x[: j - i] * g * a).astype(np.float32); R[i:j] += (x[: j - i] * g * b).astype(np.float32)
def ruido(d): return rng.normal(0, 1, int(round(d * SR)))
def banda(x, lo=0, hi=20000):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def nrm(x): return x / (np.max(np.abs(x)) + 1e-9)
def fades(x, a, b): n = len(x); t = np.arange(n) / SR; return x * np.minimum(1, t / max(a, 1e-3)) * np.minimum(1, (n / SR - t) / max(b, 1e-3))

# ---------------- sons sintetizados ----------------
def boom(d=3.0, grave=38):
    n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(banda(ruido(d), 20, 600) * env(n, 0.01, 0.55) + 0.35 * banda(ruido(d), 800, 6000) * env(n, 0.002, 0.08) + 1.2 * np.sin(2 * np.pi * (grave + 30 * np.exp(-t * 6)) * t) * env(n, 0.005, 0.7) + 0.5 * banda(ruido(d), 30, 250) * env(n, 0.3, 1.2))
def desmorona(d=2.5, k=40):
    x = banda(ruido(d), 40, 400) * env(int(round(d * SR)), 0.05, 0.9) * 0.6
    for _ in range(k):
        t0 = rng.uniform(0, d * 0.7); g = banda(ruido(rng.uniform(0.03, 0.12)), rng.uniform(150, 600), rng.uniform(1500, 4000)); g = g * env(len(g), 0.001, rng.uniform(0.01, 0.04))
        i = int(t0 * SR); m = min(len(g), len(x) - i); x[i:i + m] += g[:m] * rng.uniform(0.3, 1)
    return nrm(x)
def chiado(d=1.5): return nrm(banda(ruido(d), 2500, 12000) * env(int(round(d * SR)), 0.01, 0.4))
def plop(f0=180):
    n = int(0.25 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.5 * np.exp(-t * 30))) / SR) * env(n, 0.002, 0.05)
def baque(f=55, d=0.35):
    n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(np.sin(2 * np.pi * f * t) * env(n, 0.002, 0.08) + banda(ruido(d), 60, 900) * env(n, 0.001, 0.03) * 0.6)
def passo(duro=False):
    d = 0.18; n = int(round(d * SR))
    return nrm(banda(ruido(d), 120 if duro else 150, 2500) * env(n, 0.002, 0.025) + banda(ruido(d), 1500, 6000) * env(n, 0.01, 0.04) * 0.4)
def picareta():  # metal na pedra
    d = 0.5; n = int(round(d * SR)); t = np.arange(n) / SR
    tom = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(2150, 14), (3420, 18), (5100, 25)])
    return nrm(0.7 * tom + banda(ruido(d), 400, 5000) * env(n, 0.001, 0.02) * 1.5)
def bigorna():
    d = 0.9; n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(1250, 5), (2710, 7), (4180, 10)]) + banda(ruido(d), 1000, 7000) * env(n, 0.001, 0.01))
def machado():
    d = 0.3; n = int(round(d * SR)); return nrm(banda(ruido(d), 150, 1800) * env(n, 0.001, 0.03) + 0.5 * np.sin(2 * np.pi * 140 * np.arange(n) / SR) * env(n, 0.001, 0.05))
def whoosh(d=1.0, sobe=True):
    n = int(round(d * SR)); t = np.arange(n) / SR; x = ruido(d); k = t / d if sobe else 1 - t / d
    return nrm(fades((banda(x, 300, 1200) * k + banda(x, 1200, 5000) * k ** 3) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2, 0.05, 0.1))
def tremor(d=1.5):
    n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(fades(banda(ruido(d), 20, 120) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)), 0.2, 0.6))
def rangido(d=0.9):  # rachadura: estalo seco que corre
    n = int(round(d * SR)); x = np.zeros(n)
    for _ in range(60):
        i = int(rng.uniform(0, 0.8) * n); m = int(0.006 * SR); x[i:i + m] += rng.normal(0, 1, min(m, n - i)) * rng.uniform(0.3, 1)
    return nrm(banda(x, 300, 6000) + banda(ruido(d), 40, 160) * env(n, 0.05, 0.4) * 0.6)
def sino(f=196.0, d=4.0):  # sino grave e suave (início de cada dia)
    n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * k) for m, a, k in [(1, 1, 0.9), (2.01, 0.5, 1.4), (2.99, 0.25, 2.0), (4.2, 0.12, 3)]) * np.minimum(1, t / 0.01))
def rosnado(d=1.2):
    n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(fades(banda(ruido(d), 70, 700) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * t))) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * t)), 0.1, 0.3))
def espada():
    d = 0.35; return nrm(whoosh(d) * 0.8)
def bau():
    d = 0.7; n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(banda(ruido(d), 300, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * 31 * t)) * env(n, 0.05, 0.25) + baque(90, d) * 0.4)
def agua(d=2.0):
    n = int(round(d * SR)); x = banda(ruido(d), 500, 4000) * 0.3
    for _ in range(int(d * 25)): i = int(rng.uniform(0, d - 0.1) * SR); p = plop(rng.uniform(600, 1400)); x[i:i + len(p)] += p[: n - i] * 0.4
    return nrm(fades(x, 0.2, 0.3))
def terra():
    d = 0.4; n = int(round(d * SR)); return nrm(banda(ruido(d), 200, 3000) * env(n, 0.02, 0.1))
def mastigar():
    d = 1.6; x = np.zeros(int(d * SR))
    for k in range(6): i = int((0.15 + k * 0.25) * SR); g = banda(ruido(0.08), 800, 5000) * env(int(round(0.08 * SR)), 0.001, 0.02); x[i:i + len(g)] += g
    return nrm(x)
def ofego(d=0.9):
    n = int(round(d * SR)); t = np.arange(n) / SR; return nrm(banda(ruido(d), 500, 3000) * np.sin(np.pi * t / d) ** 2)
def brilho():
    d = 1.6; n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 3) * (t > dt) for f, dt in [(1568, 0), (2093, 0.08), (2637, 0.16)]))

# ---------------- ambiente: ronco do vulcão crescendo com os dias, borbulhar, crepitar ----------------
dias = [(e["t0"], e["dia"]) for e in EV if e["tag"] == "dia"]
def dia_em(t):
    d = 1
    for t0, n in dias:
        if t >= t0: d = n
    return d
B = 40.0; base = nrm(banda(ruido(B), 18, 90)).astype(np.float32); ar = nrm(banda(ruido(B), 400, 2500)).astype(np.float32)
k = 0
while k * B < D:
    i = int(k * B * SR); j = min(N, i + len(base)); w = fades(np.ones(j - i), 1.0, 1.0)
    ganho = 0.07 + 0.006 * dia_em(k * B); off = int(rng.uniform(0, 5) * SR); seg = np.roll(base, off)[: j - i] * w
    L[i:j] += seg * ganho; R[i:j] += np.roll(seg, 300) * ganho; L[i:j] += ar[: j - i] * w * 0.01; R[i:j] += ar[::-1][: j - i] * w * 0.01; k += 1
# bolhas de lava: mais nos lugares com lava à vista
lavas = {"lagoa", "borda", "camara", "base5", "dentro4", "ponte", "corredor", "externo", "base4", "alto", "alto2"}
for e in EV:
    t = e["t0"]; dens = 0.25 if e["lugar"] in lavas else 0.9
    while t < e["t1"] + 0.6:
        put(plop(rng.uniform(80, 240)), t, rng.uniform(0.02, 0.045), rng.uniform(-0.7, 0.7)); t += rng.exponential(dens)
    if e["lugar"] in ("caverna", "minas", "tunel"):  # gotas na caverna
        for _ in range(3): put(plop(rng.uniform(900, 1500)), rng.uniform(e["t0"], e["t1"]), 0.03, rng.uniform(-0.8, 0.8))
for _ in range(int(D * 5)):
    m = int(0.004 * SR); put(rng.normal(0, 1, m) * env(m, 0.0005, 0.001), rng.uniform(0, D - 0.1), rng.uniform(0.004, 0.015), rng.uniform(-1, 1))

# ---------------- abertura (prévia já aprovada) ----------------
put(baque(48, 1.2), T(0) - 0.05, 0.22); put(baque(42, 0.8), T(1, "trinta"), 0.26)
tq = T(2, "cair"); put(whoosh(0.55), tq - 0.55, 0.06, 0.3); put(plop(70) * 3, tq, 0.18, 0.3); put(chiado(1.4), tq + 0.02, 0.07, 0.3)
te = T(2, "enganado"); put(tremor(1.6), te - 0.1, 0.28); put(desmorona(1.2, 12), te + 0.1, 0.07)
put(whoosh(0.7), T(3) - 0.7, 0.10); put(baque(40, 0.9), T(3, "trigesimo") - 0.1, 0.18)
tx = T(3, "explodir")
for dt, g, pan in [(0, 0.40, 0.2), (0.5, 0.30, -0.5), (0.9, 0.26, 0.7)]: put(boom(3.0, 36 + 6 * dt), tx + dt, g, pan)
put(tremor(2.4), tx, 0.25); put(desmorona(2.5, 30), tx + 0.3, 0.06)
td = T(4, "destruido"); put(desmorona(2.4, 50), td - 0.45, 0.20); put(baque(36, 1.0), td + 0.05, 0.25); put(tremor(1.3), td, 0.18)
tp = T(4, "desapareceriam"); put(desmorona(0.6, 20), tp - 0.4, 0.14, 0.1); put(baque(50, 0.6), tp, 0.18); put(whoosh(0.9, False), tp + 0.1, 0.05); put(boom(2.0, 45), tp + 0.95, 0.18); put(chiado(2.0), tp + 1.0, 0.09)
t0 = T(4, "correr") - 0.3; tdm = T(4, "desmoronando"); k = 0
while t0 + k * 0.29 < tdm + 1.5: put(passo(), t0 + k * 0.29, 0.10, -0.15 if k % 2 else 0.15); k += 1
put(tremor(1.5), T(4, "correr"), 0.15); put(desmorona(3.0, 70), tdm - 0.5, 0.24); put(boom(2.5, 40), tdm + 0.2, 0.26, 0.5); put(tremor(2.8), tdm, 0.25)
tw = T(5, "pesadelo") - 0.2; put(whoosh(1.0), T(5) - 1.0, 0.07); put(ofego(0.8), tw + 0.1, 0.05)

# ---------------- efeitos de cada plano gerado ----------------
PIC, MAD, BIG, SOM = picareta(), machado(), bigorna(), {}
def passos(t0, t1, per, g=0.07, duro=False):
    t = t0 + 0.15; k = 0
    while t < t1: put(passo(duro), t, g * rng.uniform(0.8, 1.1), -0.2 if k % 2 else 0.2); t += per; k += 1
for e in EV:
    a, t0, t1, tk, lug = e["tag"], e["t0"], e["t1"], e["tk"], e["lugar"]
    if a == "dia": put(sino(196 if e["dia"] < 15 else 174.6 if e["dia"] < 25 else 155.6), t0 - 0.05, 0.10); put(baque(44, 1.0), t0 + 0.05, 0.12)
    elif a in ("anda", "explora", "animais"): passos(t0 - 0.2 + 0.3, min(t1, t0 + 3.2 / 1.4), 0.667)
    elif a == "carrega": passos(t0, min(t1, t0 + 4 / 1.0), 1.0, 0.08); put(ofego(), t0 + 1.2, 0.03)
    elif a in ("corre", "foge"): passos(t0, t1 + 0.5, 0.333, 0.09)
    elif a == "atravessa": passos(t0, t1, 0.6, 0.05)
    elif a in ("minera", "quebra", "diamante"):
        for k in range(14):
            th = t0 + 0.967 * (k + 0.55)
            if th > (tk if a == "diamante" else t1 + 1.0): break
            put(PIC, th, 0.09 * rng.uniform(0.8, 1.1), 0.3); put(desmorona(0.3, 4), th + 0.02, 0.03)
        if a == "diamante": put(brilho(), tk, 0.06)
    elif a == "corta":
        for k in range(10):
            th = t0 + 0.967 * (k + 0.55)
            if th > t1 + 1: break
            put(MAD, th, 0.11, 0.3)
    elif a == "constroi":
        n = min(9, max(3, round((t1 - t0) / 0.5)))
        for i in range(n): put(baque(70 + 10 * (i % 3), 0.3), t0 + 0.6 + i * ((t1 - t0) / n) + 0.28, 0.12, 0.3)
    elif a == "coloca":
        n = 7; dt = max(0.35, (t1 - t0 - 0.6) / n)
        for i in range(n): put(baque(65, 0.3), t0 + 0.4 + i * dt + 0.28, 0.12)
    elif a == "escala":
        for k in range(6): put(passo(True), t0 + k * 0.97, 0.08); put(ofego(0.5), t0 + k * 0.97 + 0.2, 0.025)
    elif a == "fabrica":
        for k in range(6): put(BIG, t0 + 0.45 + k * 0.75, 0.07, 0.2)
        put(chiado(1.0) * 0.3, t0, 0.04)
    elif a == "planta":
        for k in range(4): put(terra(), t0 + 0.8 + k * 1.4, 0.06)
    elif a == "rega": put(agua(min(3.5, t1 - t0)), t0 + 0.3, 0.06)
    elif a == "come": put(mastigar(), t0 + 1.4, 0.05)
    elif a == "bau": put(bau(), t0 + 0.9, 0.09)
    elif a == "acorda": put(ofego(0.8), t0 + 0.3, 0.05)
    elif a == "cansado": put(ofego(1.2), t0 + 0.8, 0.04)
    elif a == "vitoria": put(brilho(), tk, 0.05)
    elif a == "susto": put(whoosh(0.4), tk - 0.35, 0.05); put(baque(60, 0.5), tk, 0.1)
    elif a == "tremor": put(tremor(1.6), tk - 0.1, 0.26); put(desmorona(1.0, 10), tk + 0.1, 0.06)
    elif a == "desaba": put(desmorona(2.4, 50), tk - 0.45, 0.2); put(baque(36, 1.0), tk + 0.05, 0.22); put(tremor(1.3), tk, 0.16)
    elif a == "racha": put(rangido(1.2), tk - 0.3, 0.14); put(chiado(1.4), tk + 0.4, 0.05); put(tremor(1.0), tk - 0.2, 0.12)
    elif a == "lava": put(chiado(min(4, t1 - t0 + 1)), t0, 0.05); put(tremor(1.2), tk, 0.12)
    elif a in ("explosao", "lancado"): put(boom(3.0, 38), tk + (0 if a == "explosao" else -0.2), 0.36, 0.3); put(tremor(2.0), tk, 0.2); put(desmorona(1.5, 20), tk + 0.3, 0.07)
    elif a == "erupcao":
        for dt, g, pan in [(0, 0.38, 0.2), (0.45, 0.30, -0.5), (0.9, 0.26, 0.6)]: put(boom(3.0, 34 + 6 * dt), tk + dt, g, pan)
        put(tremor(3.0), tk, 0.28); put(desmorona(3.0, 60), tk + 0.4, 0.1)
    elif a == "luta":
        for k, d in enumerate([0.433, 0.533, 0.6, 0.6]): put(espada(), t0 + sum([0.433, 0.533, 0.6, 0.6][:k]) + d * 0.4, 0.07)
        put(rosnado(1.4), t0 + 0.2, 0.08, 0.5)
    elif a == "monstros": put(rosnado(1.6), tk, 0.1, 0.5); put(rosnado(1.2), tk + 0.9, 0.07, 0.7)
    elif a == "ponteCai": put(rangido(0.6), tk - 0.4, 0.14); put(baque(50, 0.6), tk, 0.18); put(boom(2.0, 45), tk + 0.95, 0.18); put(chiado(2.0), tk + 1.0, 0.09)
    elif a == "fumaca": put(whoosh(2.0), t0 + 0.3, 0.05)

# ---------------- voz ----------------
w = wave.open("som/voz_dialogos.wav"); sr = w.getframerate()
v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if w.getnchannels() == 2: v = v.reshape(-1, 2).mean(1)
v = np.interp(np.arange(int(len(v) * SR / sr), dtype=np.float64) / SR, np.arange(len(v)) / sr, v).astype(np.float32)
v *= 0.5 / (np.max(np.abs(v)) + 1e-9); i = int(OFF * SR); VZ = np.zeros(N, np.float32); m = min(len(v), N - i); VZ[i:i + m] = v[:m]
# envelope da voz a 100 Hz para abaixar a música
H = SR // 100; nv = N // H; lvl = np.abs(VZ[: nv * H]).reshape(nv, H).mean(1); lvl = np.convolve(lvl, np.ones(20) / 20, "same"); duck = 1 - 0.55 * np.clip(lvl / 0.04, 0, 1); duck = np.convolve(duck, np.ones(25) / 25, "same")
duckF = np.interp(np.arange(N, dtype=np.float64) / H, np.arange(nv), duck).astype(np.float32)

# ---------------- música: uma faixa por trecho, cruzando ----------------
def faixa(nome):
    w = wave.open(f"som/musica/{nome}.wav"); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, 2) / 32768
    return x * (0.1 / (np.sqrt(np.mean(x[: SR * 60] ** 2)) + 1e-9))
def musica(nome, a, b, g=1.0, fi=3.0, fo=3.0, ini=0.0):
    x = faixa(nome); n = int((b - a) * SR); s0 = int(ini * SR); seg = x[s0:s0 + n]
    while len(seg) < n: seg = np.concatenate([seg, x[: n - len(seg)]])
    tt = np.arange(n, dtype=np.float32) / SR; k = np.minimum(1, tt / fi) * np.minimum(1, (n / SR - tt) / fo) * g
    i = int(a * SR); j = min(N, i + n); L[i:j] += seg[: j - i, 0] * k[: j - i] * duckF[i:j] * 0.55; R[i:j] += seg[: j - i, 1] * k[: j - i] * duckF[i:j] * 0.55
DT = {n: t for t, n in dias}
musica("Dark_Fog", 0, T(3) + 1)
musica("Lasting_Hope", T(5) - 0.5, DT[3] + 1.5, 0.9)
musica("Clean_Soul", DT[3] - 1.5, DT[5] + 1.5, 0.8)
musica("Ossuary_6__Air", DT[5] - 1.5, T([e["f"] for e in EV if e["tag"] == "monstros"][0]) - 2, 0.9)
musica("Dark_Times", T([e["f"] for e in EV if e["tag"] == "monstros"][0]) - 4, DT[7] + 1.5, 0.8)
musica("Echoes_of_Time_v2", DT[7] - 1.5, DT[10] + 1.5, 0.8)
musica("Lightless_Dawn", DT[10] - 1.5, DT[12] + 1.5, 0.9)
musica("Heartbreaking", DT[12] - 1.5, DT[14] + 1.5, 0.8)
musica("Long_Road_Ahead_B", DT[14] - 1.5, DT[16] + 1.5, 0.8)
musica("Unseen_Horrors", DT[16] - 1.5, DT[20] + 1.5, 0.8)
musica("Gathering_Darkness", DT[20] - 1.5, DT[25] + 1.5, 0.85)
musica("The_Descent", DT[25] - 1.5, DT[30] + 1.0, 0.85)
musica("Despair_and_Triumph", DT[30] - 1.0, D, 0.9, fo=5.0)
L += VZ; R += VZ
pk = max(np.max(np.abs(L)), np.max(np.abs(R))); L /= pk / 0.95; R /= pk / 0.95
out = (np.stack([L, R], 1) * 32767).astype(np.int16)
w = wave.open("som/mix.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print("mix", D, "s")
