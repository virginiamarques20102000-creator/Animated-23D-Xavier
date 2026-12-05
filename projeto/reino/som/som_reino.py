"""Trilha completa de "30 dias num reino medieval de zumbis" (22 min): narração (Kokoro pm_santa), música baixa abaixando
sob a voz, vento/ambiente e efeitos sincronizados às ações de cada plano (som/eventos.json, gerado por gerar_planos.py).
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


# ---------------- sons do reino dos mortos ----------------
def formantes(x, fs=((520, 1.0), (880, 0.7), (2450, 0.25)), larg=0.18):
    return sum(g * banda(x, f * (1 - larg), f * (1 + larg)) for f, g in fs)
def gemido(d=1.8, f0=None, raspa=0.6):
    """gemido de zumbi: voz grave e irregular passando por formantes de vogal aberta, com gorgolejo"""
    n = int(round(d * SR)); t = np.arange(n) / SR; f0 = f0 or rng.uniform(62, 120)
    f = f0 * (1 + 0.18 * np.sin(2 * np.pi * rng.uniform(0.3, 0.9) * t + rng.uniform(0, 6)) - 0.15 * t / d) * (1 + 0.04 * banda(ruido(d), 0, 12) / 0.05)
    ph = np.cumsum(f) / SR; fonte = ((ph % 1) * 2 - 1) ** 3 + 0.35 * banda(ruido(d), 100, 3000) * raspa
    gorg = 1 + raspa * np.clip(banda(ruido(d), 8, 40) * 6, -0.8, 0.8)
    vog = [((520, 1.0), (880, 0.7), (2450, 0.25)), ((430, 1.0), (760, 0.6), (2400, 0.2)), ((640, 1.0), (1100, 0.6), (2600, 0.2))][rng.integers(3)]
    x = formantes(fonte * gorg, vog) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
    return nrm(fades(x, 0.08, 0.2))
def grito(d=0.9):
    n = int(round(d * SR)); t = np.arange(n) / SR; f = 340 + 220 * np.sin(np.pi * t / d) + 30 * np.sin(2 * np.pi * 17 * t); ph = np.cumsum(f) / SR
    x = formantes(np.sign(np.sin(2 * np.pi * ph)) * 0.6 + banda(ruido(d), 800, 6000) * 0.8, ((900, 1), (1500, 0.8), (3000, 0.5)), 0.25)
    return nrm(fades(x * env(n, 0.03, d * 0.6), 0.02, 0.2))
def coro(d=6.0, n=14, longe=0.0):
    """muitos mortos gemendo juntos (a horda); longe = abafa os agudos"""
    x = np.zeros(int(round(d * SR)))
    for _ in range(n):
        g = gemido(rng.uniform(1.2, 2.6)); i = int(rng.uniform(0, max(0.01, d - len(g) / SR)) * SR); x[i:i + len(g)] += g[: len(x) - i] * rng.uniform(0.3, 1)
    x += banda(ruido(d), 40, 300) * 0.25
    if longe: x = banda(x, 30, 2400 - 1800 * longe)
    return nrm(fades(x, 0.6, 1.0))
def golpeCarne():
    d = 0.35; n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(np.sin(2 * np.pi * 85 * t) * env(n, 0.001, 0.06) + banda(ruido(d), 200, 2500) * env(n, 0.001, 0.05) * 1.2 + banda(ruido(d), 1500, 5000) * env(n, 0.02, 0.08) * 0.4)
def lamina():
    d = 0.5; n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(whoosh(0.28) [: n] if False else np.concatenate([whoosh(0.28), np.zeros(n - int(round(0.28 * SR)))]) * 0.7 + 0.25 * sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in [(3200, 30), (4700, 40)]))
def queda():
    d = 0.6; n = int(round(d * SR)); return nrm(baque(50, d) + banda(ruido(d), 100, 1200) * env(n, 0.005, 0.12) * 0.6)
def pancadaPorta():
    d = 0.6; n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(np.sin(2 * np.pi * 62 * t) * env(n, 0.001, 0.12) + banda(ruido(d), 80, 900) * env(n, 0.001, 0.05) + 0.3 * banda(ruido(d), 900, 4000) * env(n, 0.001, 0.02) + rangido(0.3)[:n] * 0.1 if False else
               np.sin(2 * np.pi * 62 * t) * env(n, 0.001, 0.12) + banda(ruido(d), 80, 900) * env(n, 0.001, 0.05) + 0.3 * banda(ruido(d), 900, 4000) * env(n, 0.001, 0.02))
def martelo():
    d = 0.3; n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(np.sin(2 * np.pi * 180 * t) * env(n, 0.001, 0.03) + banda(ruido(d), 300, 3000) * env(n, 0.001, 0.015) + 0.3 * np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 40))
def flechaS():
    d = 0.45; n = int(round(d * SR)); t = np.arange(n) / SR
    return nrm(0.6 * np.sin(2 * np.pi * (180 - 60 * t) * t) * env(n, 0.001, 0.05) + whoosh(d) * 0.7)
def coracao(d=4.0, bpm=78):
    x = np.zeros(int(round(d * SR))); per = 60 / bpm; t = 0.1
    while t < d - 0.4:
        for dt, g in [(0, 1.0), (0.17, 0.7)]: b = baque(48, 0.3); i = int((t + dt) * SR); x[i:i + len(b)] += b[: len(x) - i] * g
        t += per
    return nrm(banda(x, 20, 200))
def moscasS(d=4.0):
    n = int(round(d * SR)); t = np.arange(n) / SR; x = np.zeros(n)
    for k in range(4): f = 190 + 40 * k + 25 * np.sin(2 * np.pi * rng.uniform(1, 3) * t + k); x += np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * rng.uniform(0.2, 0.7) * t + k)) ** 2
    return nrm(fades(x, 0.4, 0.6))
def crepita(d=4.0, dens=40):
    n = int(round(d * SR)); x = banda(ruido(d), 100, 800) * 0.15
    for _ in range(int(d * dens)): i = int(rng.uniform(0, d - 0.02) * SR); m = int(rng.uniform(0.002, 0.01) * SR); x[i:i + m] += rng.normal(0, 1, m) * rng.uniform(0.2, 1)
    return nrm(fades(banda(x, 200, 8000), 0.3, 0.5))
def corvo():
    d = 0.35; n = int(round(d * SR)); t = np.arange(n) / SR; ph = np.cumsum(700 - 300 * t / d) / SR
    return nrm(formantes(np.sign(np.sin(2 * np.pi * ph)) + banda(ruido(d), 500, 3000), ((1100, 1), (1800, 0.6)), 0.3) * env(n, 0.01, 0.12))
def rangeMadeira(d=1.2):
    n = int(round(d * SR)); t = np.arange(n) / SR; f = 90 + 40 * np.sin(2 * np.pi * 0.8 * t); ph = np.cumsum(f) / SR
    return nrm(fades(banda(np.sign(np.sin(2 * np.pi * ph)) * (0.5 + 0.5 * rng.normal(0, 1, n)), 300, 2500) * np.sin(np.pi * t / d), 0.05, 0.1))
def gota():
    return plop(rng.uniform(900, 1600))

# ---------------- ambiente: vento contínuo (mais frio à noite), corvos de dia, tom de sala nos interiores, gemidos ao longe ----------------
INTER = {"cabana", "refugio", "esconderijo", "corredor", "comodo", "salaoF", "arsenal", "despensa"}
dias = [(e["t0"], e["dia"]) for e in EV if e["tag"] == "dia"]
B = 30.0; vento0 = banda(ruido(B), 60, 700); vento1 = banda(ruido(B), 700, 3000)
mod = 0.55 + 0.45 * np.sin(2 * np.pi * np.arange(len(vento0)) / SR / 7.3) * np.sin(2 * np.pi * np.arange(len(vento0)) / SR / 2.9 + 1)
vento = nrm(vento0 * mod + 0.25 * vento1 * mod ** 3).astype(np.float32)
for e in EV:
    a0, a1 = e["t0"] - 0.3, (EV[EV.index(e) + 1]["t0"] if EV.index(e) + 1 < len(EV) else D) + 0.3
    i = int(max(0, a0) * SR); j = min(N, int(a1 * SR)); off = int(rng.uniform(0, B - 1) * SR); n = j - i
    seg = np.resize(np.roll(vento, off), n) * fades(np.ones(n), 0.25, 0.25)
    if e["lugar"] in INTER: g = 0.012; seg = banda(seg, 40, 300)
    else: g = 0.05 if e["noite"] else 0.035
    L[i:j] += seg * g; R[i:j] += np.roll(seg, 900) * g
    if e["lugar"] in INTER and e["lugar"] in ("salaoF", "arsenal"): put(crepita(min(8, a1 - a0)), a0, 0.025, 0.4)
    elif e["lugar"] in INTER and rng.random() < 0.5: put(gota(), rng.uniform(a0, a1), 0.03, rng.uniform(-0.6, 0.6))
    if e["lugar"] not in INTER and not e["noite"] and rng.random() < 0.45: put(corvo(), rng.uniform(a0, a1 - 0.5), 0.025, rng.uniform(-0.9, 0.9)); put(corvo(), rng.uniform(a0, a1 - 0.5), 0.02, rng.uniform(-0.9, 0.9))
    if e["noite"] or e["dia"] >= 15:  # os mortos ao longe, sempre um pouco presentes
        if rng.random() < 0.5: put(banda(gemido(rng.uniform(1.5, 2.5)), 40, 900), rng.uniform(a0, a1), 0.03, rng.uniform(-0.9, 0.9))

# ---------------- efeitos de cada plano ----------------
GOLPE, LAM, QUEDA, PORTA, MART = golpeCarne(), lamina(), queda(), pancadaPorta(), martelo()
def passos(t0, t1, per, g=0.06, duro=False):
    t = t0 + 0.15; k = 0
    while t < t1: put(passo(duro), t, g * rng.uniform(0.8, 1.1), -0.2 if k % 2 else 0.2); t += per; k += 1
def luta_s(ini, n, passo_=1.25, lado=0.4):
    for i in range(n):
        th = ini + i * passo_; put(gemido(1.0), th - 1.2, 0.06, lado); put(LAM, th - 0.3, 0.09, lado * 0.5); put(GOLPE, th, 0.13, lado); put(QUEDA, th + 1.6, 0.07, lado)
for e in EV:
    a, t0, t1, tk, lug, dia = e["tag"], e["t0"], e["t1"], e["tk"], e["lugar"], e["dia"]
    if a == "dia": put(sino(146.8 if dia < 15 else 130.8 if dia < 25 else 110.0, 5.0), t0 - 0.05, 0.11); put(baque(40, 1.4), t0 + 0.05, 0.14)
    elif a == "titulo": put(whoosh(1.2), t0 - 0.9, 0.04); put(baque(36, 1.6), t0 + 0.05, 0.08)
    elif a in ("anda", "explora"): passos(t0 + 0.1, min(t1, t0 + 3.2 / 1.4), 0.62, 0.05)
    elif a == "espreita": passos(t0, t1, 0.95, 0.03); put(coracao(min(4, t1 - t0), 70), t0, 0.06)
    elif a == "carrega": passos(t0, min(t1, t0 + 4.0), 0.95, 0.06); put(ofego(), t0 + 1.2, 0.03)
    elif a in ("corre", "foge"):
        passos(t0, t1 + 0.5, 0.32, 0.08); put(ofego(1.0), t0 + 0.8, 0.035); put(coro(max(2.5, t1 - t0 + 1), 6 if a == "corre" else 12), t0, 0.1, -0.3)
    elif a in ("horda", "cidade"): put(coro(max(3, t1 - t0 + 1.5), 14), t0 - 0.5, 0.14, 0.2); put(coracao(min(5, t1 - t0 + 1), 84), tk, 0.05)
    elif a == "hordaLonge": put(coro(max(3, t1 - t0 + 1.5), 22, 0.7), t0 - 0.5, 0.16, 0)
    elif a == "zumbiVem": put(gemido(2.4), t0 - 0.3, 0.12, 0.4); put(gemido(1.6), tk + 0.3, 0.1, 0.3); put(coracao(min(4, t1 - t0 + 1), 90), t0, 0.06)
    elif a == "rostoZ": put(gemido(2.2, raspa=0.9), t0, 0.13); put(grito(0.8), tk, 0.08)
    elif a == "ataca": put(gemido(1.4), t0, 0.12); put(grito(0.9), tk - 0.2, 0.14); put(baque(40, 0.8), tk, 0.12)
    elif a == "levanta": put(rangeMadeira(0.8) * 0.3, tk - 0.6, 0.05, 0.4); put(gemido(2.0, 70), tk, 0.12, 0.4)
    elif a == "acorda": put(ofego(0.8), t0 + 0.4, 0.05); put(corvo(), t0 + 1.0, 0.04, -0.6)
    elif a == "alerta": put(grito(1.1), tk, 0.18, 0.4); put(coro(4, 16), tk + 0.5, 0.15); put(coracao(4, 110), tk, 0.08)
    elif a == "cercado": put(coro(max(3, t1 - t0 + 1), 12), t0 - 1, 0.14); put(coracao(min(5, t1 - t0), 120), t0, 0.07)
    elif a == "luta": nl = max(2, min(5, round((t1 - t0) / 1.3))); luta_s(t0 + 0.9, nl); (luta_s(t0 + 1.4, 2, 1.6, -0.5) if dia >= 14 else None)
    elif a == "mata": luta_s(tk, 1)
    elif a == "emboscada": put(grito(0.7), tk - 0.3, 0.12, 0.4); put(LAM, tk, 0.08); put(baque(80, 0.3), tk + 0.05, 0.1); put(GOLPE, tk + 1.2, 0.13, 0.4); put(QUEDA, tk + 2.6, 0.07)
    elif a == "carga": put(grito(0.6) * 0.0, tk, 0); put(whoosh(1.5), tk - 0.5, 0.08); passos(tk, tk + 2.4, 0.3, 0.09); put(coro(4, 16), t0, 0.14); put(LAM, tk + 2.4, 0.1); put(GOLPE, tk + 2.7, 0.14)
    elif a == "mutante": put(gemido(2.0, 52, 1.0), t0, 0.16, 0.4); put(grito(1.0), tk - 0.4, 0.14, 0.5); passos(tk - 0.6, tk + 0.6, 0.18, 0.06); put(baque(90, 0.4), tk + 0.6, 0.12)
    elif a == "porta":
        tt = t0 + 0.4
        for i in range(14): put(PORTA, tt, 0.16 * rng.uniform(0.8, 1.1), 0.4); put(desmorona(0.3, 4), tt + 0.02, 0.02, 0.4); tt += 0.55 + 0.5 * ((i * 7) % 5) / 4
        put(banda(gemido(2.0), 40, 700), t0 + 0.6, 0.06, 0.4)
    elif a == "gemidos":
        for k in range(3): put(banda(gemido(rng.uniform(1.6, 2.4)), 40, 650), t0 + k * 1.3 + rng.uniform(0, 0.4), 0.09, rng.uniform(0.2, 0.8))
        put(coracao(min(5, t1 - t0 + 1), 76), t0, 0.06)
    elif a == "sangue": put(coracao(min(4, t1 - t0 + 1), 72), t0, 0.08); put(gota(), tk, 0.06); put(gota(), tk + 0.9, 0.05)
    elif a in ("corpos", "silencio"): put(moscasS(min(5, t1 - t0 + 1)), t0, 0.035, 0.3); put(whoosh(2.5, False), t0, 0.03)
    elif a == "constroi":
        n = min(6, max(2, round((t1 - t0) / 0.8)))
        for i in range(n): put(MART, t0 + 0.7 + i * ((t1 - t0) / n) + 0.05, 0.1, 0.3); put(MART, t0 + 0.7 + i * ((t1 - t0) / n) + 0.3, 0.07, 0.3)
    elif a == "barricada":
        put(rangeMadeira(1.4), t0 + 0.3, 0.06)
        for i in range(4): put(baque(70, 0.3), t0 + 0.6 + i * 0.6, 0.1)
    elif a == "cerco":
        tt = t0 + 0.2
        while tt < t1 + 0.5: put(PORTA, tt, 0.13 * rng.uniform(0.7, 1.1), rng.uniform(-0.5, 0.5)); tt += rng.uniform(0.35, 0.8)
        put(coro(max(3, t1 - t0 + 1), 14), t0 - 0.3, 0.13); put(rangeMadeira(1.6), t0 + 1, 0.06)
    elif a == "cede": put(desmorona(2.6, 60), tk - 0.1, 0.22); put(baque(34, 1.4), tk, 0.24); put(coro(4, 18), tk + 0.3, 0.17); put(tremor(1.0), tk, 0.12)
    elif a == "defesa":
        for k in range(3): tl = t0 + 0.5 + k * 1.95; put(flechaS(), tl, 0.09, 0.2); put(GOLPE, tl + 0.6, 0.06, 0.3)
        put(coro(max(3, t1 - t0 + 1), 22, 0.5), t0 - 0.5, 0.15)
        if dia >= 14:
            tt = t0 + 0.7
            while tt < t1: put(flechaS(), tt, 0.06, -0.5); tt += 2.0
    elif a == "forja":
        for k in range(6): put(bigorna(), t0 + 0.45 + k * 0.75, 0.07, 0.2)
        put(crepita(min(6, t1 - t0 + 1)), t0, 0.05, 0.4)
    elif a == "bau": put(bau(), t0 + 0.9, 0.09)
    elif a == "recolhe":
        for k in range(3): put(terra(), t0 + 0.9 + k * 1.3, 0.05)
    elif a == "come": put(mastigar(), t0 + 2.0, 0.05); put(crepita(min(6, t1 - t0 + 1)), t0, 0.05, 0.5)
    elif a == "descansa": put(crepita(min(6, t1 - t0 + 1)), t0, 0.06, 0.5)
    elif a == "cansado": put(ofego(1.2), t0 + 0.8, 0.045); put(ofego(1.2), t0 + 2.2, 0.035)
    elif a == "vigia": put(whoosh(3.0, False), t0, 0.04)
    elif a == "vista": put(whoosh(3.0, False), t0, 0.035); put(banda(coro(4, 8, 0.8), 30, 700), t0 + 0.5, 0.06)
    elif a == "susto": put(whoosh(0.4), tk - 0.35, 0.05); put(baque(55, 0.6), tk, 0.12); put(coracao(3, 100), tk + 0.2, 0.07)
    elif a == "encontro": put(rangeMadeira(0.7), tk - 0.2, 0.06, 0.5); put(coracao(2.5, 90), tk, 0.05)
    elif a == "rastro": put(crepita(min(5, t1 - t0 + 1), 12), t0, 0.04, 0.4)
    elif a == "vitoria": put(sino(220, 4.0), tk, 0.04)

# ---------------- voz ----------------
w = wave.open("som/voz_bruta.wav"); sr = w.getframerate()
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
FIMP = [e["t0"] for e in EV if e["f"] >= len(FR) - 2][0]  # a última pergunta: volta o medo
TR = [("Dark_Fog", 0, DT[1] + 1.5, 0.9, 0), ("Ossuary_6_Air", DT[1] - 1.5, DT[4] + 1.5, 0.9, 0), ("Unseen_Horrors", DT[4] - 1.5, DT[5] + 1.5, 0.9, 0),
  ("Anguish", DT[5] - 1.5, DT[7] + 1.5, 0.85, 0), ("Echoes_of_Time_v2", DT[7] - 1.5, DT[9] + 1.5, 0.8, 0), ("Some_Amount_of_Evil", DT[9] - 1.5, DT[10] + 1.5, 0.85, 0),
  ("Lightless_Dawn", DT[10] - 1.5, DT[12] + 1.5, 0.85, 0), ("Darkness_is_Coming", DT[12] - 1.5, DT[13] + 1.5, 0.85, 0), ("Hush", DT[13] - 1.5, DT[14] + 1.5, 0.85, 0),
  ("Heartbreaking", DT[14] - 1.5, DT[15] + 1.5, 0.8, 0), ("Gathering_Darkness", DT[15] - 1.5, DT[17] + 1.5, 0.85, 0), ("Ossuary_5_Rest", DT[17] - 1.5, DT[19] + 1.5, 0.85, 0),
  ("Dark_Times", DT[19] - 1.5, DT[21] + 1.5, 0.8, 0), ("Long_Road_Ahead_B", DT[21] - 1.5, DT[22] + 1.5, 0.8, 0), ("The_Descent", DT[22] - 1.5, DT[24] + 1.5, 0.85, 0),
  ("Comfortable_Mystery_4", DT[24] - 1.5, DT[25] + 1.5, 0.8, 0), ("Unseen_Horrors", DT[25] - 1.5, DT[27] + 1.5, 0.85, 120), ("Ossuary_1_A_Beginning", DT[27] - 1.5, DT[29] + 1.5, 0.85, 0),
  ("Lightless_Dawn", DT[29] - 1.5, DT[30] + 1.5, 0.85, 200), ("Despair_and_Triumph", DT[30] - 1.5, FIMP + 1.0, 0.9, 0), ("Dark_Fog", FIMP - 1.0, D, 0.9, 120)]
for nome, a, b, g, ini in TR: musica(nome, a, b, g, ini=ini, fo=4.0 if b >= D - 1 else 3.0)
L += VZ; R += VZ
pk = max(np.max(np.abs(L)), np.max(np.abs(R))); L /= pk / 0.95; R /= pk / 0.95
out = (np.stack([L, R], 1) * 32767).astype(np.int16)
w = wave.open("som/mix.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print("mix", D, "s")

