"""Trilha e efeitos de "The Great Heathen Army".
Música: faixas medievais de Kevin MacLeod (incompetech.com, CC BY 4.0), uma por capítulo, com transições cruzadas e
abaixando sob a voz. Efeitos sintetizados por código nos cortes e nos tipos de cenário de cada plano.
Saída: som/mix.wav (estéreo 48 kHz); o volume final (-14 LUFS) é feito no ffmpeg."""
import json, wave, numpy as np, re
SR = 48000; OFF = 0.5
P = json.load(open("som/palavras.json")); INFO = json.load(open("som/info.json"))
FR = []; cur = []
for p in P:
    cur.append(p)
    if re.search(r"[.?!]$", p["w"]): FR.append(cur); cur = []
F = lambda i: FR[i][0]["s"] + OFF
def W(i, k, n=0):
    l = [p for p in FR[i] if re.sub(r"[^a-z]", "", p["w"].lower()) == k]; return l[min(n, len(l) - 1)]["s"] + OFF
FIM = FR[-1][-1]["e"] + OFF; D = float(int(FIM + 5) + 1); N = int(D * SR)
rng = np.random.default_rng(865)
L = np.zeros(N); R = np.zeros(N)
def put(x, t0, g=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i >= N or j <= i or i < 0: return
    a = np.cos((pan + 1) * np.pi / 4); b = np.sin((pan + 1) * np.pi / 4)
    L[i:j] += x[: j - i] * g * a * 1.41; R[i:j] += x[: j - i] * g * b * 1.41
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def lp(x, k): return np.convolve(x, np.ones(k) / k, "same")
def ruido(d): return rng.normal(0, 1, int(d * SR))
def fades(x, a=0.4, b=0.4): n = len(x); t = np.arange(n) / SR; return x * np.minimum(1, t / max(a, 1e-3)) * np.minimum(1, (n / SR - t) / max(b, 1e-3))

# ---------------- música ----------------
def faixa(nome):
    w = wave.open(f"som/musica/{nome}.wav"); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64).reshape(-1, 2) / 32768
    rms = np.sqrt(np.mean(x[: SR * 60] ** 2)) + 1e-9; return x * (0.12 / rms)
ML = np.zeros(N); MR = np.zeros(N)
def musica(nome, t0, t1, inicio=0.0, fi=2.0, fo=3.0, g=1.0):
    x = faixa(nome); n = int((t1 - t0) * SR); a = int(inicio * SR); seg = x[a:a + n]
    if len(seg) < n:  # repete a faixa se o capítulo for maior que ela
        reps = [seg]; tot = len(seg)
        while tot < n: reps.append(x[: n - tot]); tot += len(reps[-1])
        seg = np.concatenate(reps)
    k = np.ones(len(seg)); tt = np.arange(len(seg)) / SR; k *= np.minimum(1, tt / fi) * np.minimum(1, (len(seg) / SR - tt) / fo)
    i = int(t0 * SR); j = min(N, i + len(seg)); ML[i:j] += seg[: j - i, 0] * k[: j - i] * g; MR[i:j] += seg[: j - i, 1] * k[: j - i] * g
CAP = [("Lord_of_the_Land", 0, F(9), 0, 0.5), ("Teller_of_the_Tales", F(9) - 1.5, F(15), 0, 1.0), ("Black_Vortex", F(15) - 1.0, F(21), 0, 0.9), ("Crossing_the_Chasm", F(21) - 0.8, F(35), 0, 0.95),
       ("The_Pyre", F(35) - 1.0, F(54), 0, 1.0), ("Achaidh_Cheide", F(54) - 1.5, F(70), 0, 0.85), ("Dark_Times", F(70) - 1.5, F(86), 0, 1.0), ("Celtic_Impulse", F(86) - 1.0, F(103), 0, 0.85),
       ("Moonlight_Hall", F(103) - 1.5, F(114), 0, 1.0), ("Village_Consort", F(114) - 1.5, F(118), 0, 0.9), ("Lord_of_the_Land", F(118) - 1.5, F(125), 55, 0.85), ("Thatched_Villagers", F(125) - 2.0, D, 0, 1.0)]
for nome, t0, t1, ini, g in CAP: musica(nome, max(0, t0), t1 + 1.5, ini, 0.3 if t0 <= 0 else 2.0, 3.5, g)

# ---------------- efeitos ----------------
def whoosh(d=0.45):
    n = int(d * SR); xx = ruido(d); u = np.arange(n) / n; y = np.zeros(n)
    for s in range(0, n, 2400): k = int(np.interp(s / n, [0, 0.5, 1], [60, 6, 60])) or 1; y[s:s + 2400] = lp(xx[s:s + 2400], k)
    return y * np.sin(np.pi * u) ** 2 / (np.abs(y).max() + 1e-9)
def baque(f=70, d=0.5):
    n = int(d * SR); x = np.arange(n) / SR
    return np.sin(2 * np.pi * (f + 80 * np.exp(-x * 25)) * x) * env(n, 0.002, d * 0.35) + lp(rng.normal(0, 1, n), 6) * env(n, 0.001, 0.03) * 0.8
def boom(d=2.2):
    n = int(d * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * (38 + 60 * np.exp(-x * 6)) * x) * np.exp(-x * 2.2) + lp(rng.normal(0, 1, n), 30) * np.exp(-x * 3) * 1.5)
def metal(f=2400):
    n = int(0.9 * SR); x = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * r * x + r) * np.exp(-x * a) for r, a in [(1, 6), (1.37, 8), (2.71, 11), (3.9, 15)]) * 0.3 + rng.normal(0, 1, n) * np.exp(-x * 60) * 0.6
def trompa(t0, d=2.8, f=98, g=0.5):  # trompa de guerra viking: metal grave com vibrato e sopro
    n = int(d * SR); x = np.arange(n) / SR; vib = 1 + 0.008 * np.sin(2 * np.pi * 4.5 * x) + 0.02 * np.minimum(1, x / 0.3) - 0.02
    s = sum(np.sin(2 * np.pi * f * k * np.cumsum(vib) / SR) / k ** 1.1 for k in range(1, 9)); s = lp(s, 4) + lp(rng.normal(0, 1, n), 20) * 0.08
    put(fades(s, 0.25, 0.9) * 0.35, t0, g); put(fades(s, 0.25, 0.9) * 0.12, t0 + 0.09, g, 0.7); put(fades(s, 0.25, 0.9) * 0.12, t0 + 0.13, g, -0.7)
def ondas(t0, t1, g=0.06):
    n = int((t1 - t0) * SR); x = lp(rng.normal(0, 1, n), 14) - lp(rng.normal(0, 1, n), 200) * 0.5; tt = np.arange(n) / SR
    swell = 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * tt / 6.5 + rng.uniform(0, 6)), 0, 1) ** 2; put(fades(x * swell / (np.abs(x).max() + 1e-9), 0.4, 0.4), t0, g, rng.uniform(-0.3, 0.3))
def fogo_som(t0, t1, g=0.05):
    n = int((t1 - t0) * SR); x = lp(rng.normal(0, 1, n), 40) * 0.5; idx = rng.integers(0, n - 400, int((t1 - t0) * 30))
    for i in idx: x[i:i + 300] += rng.normal(0, 1, 300) * np.exp(-np.arange(300) / 40) * rng.uniform(0.5, 2)
    put(fades(x / (np.abs(x).max() + 1e-9), 0.3, 0.3), t0, g)
def vento(t0, t1, g=0.05): n = int((t1 - t0) * SR); x = lp(rng.normal(0, 1, n), 90); x /= np.abs(x).max() + 1e-9; put(fades(x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.17 * np.arange(n) / SR)), 0.6, 0.6), t0, g)
def chuva(t0, t1, g=0.035): n = int((t1 - t0) * SR); put(fades(rng.normal(0, 1, n) - lp(rng.normal(0, 1, n), 3), 0.3, 0.3), t0, g)
def trovao(): n = int(2.5 * SR); x = np.arange(n) / SR; return lp(rng.normal(0, 1, n), 40) * np.exp(-x * 1.4) * (1 + 2 * np.exp(-x * 8)) * 3
def multidao(t0, t1, g=0.1, grito=False):
    n = int((t1 - t0) * SR); x = lp(rng.normal(0, 1, n), 22 if grito else 30); tt = np.arange(n) / SR; x *= 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * (3.1 if grito else 2.3) * tt)); x /= np.abs(x).max() + 1e-9
    if grito: x += sum(np.sin(2 * np.pi * f * (1 + 0.02 * np.sin(2 * np.pi * 5 * tt)) * tt) * 0.05 for f in (180, 230, 290, 340))
    put(fades(x, 0.4, 0.5), t0, g, rng.uniform(-0.2, 0.2))
def cascos(t0, t1, g=0.12, bpm=330):
    for k, t in enumerate(np.arange(t0, t1, 60 / bpm)): n = int(0.07 * SR); put(lp(rng.normal(0, 1, n), 5) * env(n, 0.001, 0.015) + np.sin(2 * np.pi * 180 * np.arange(n) / SR) * env(n, 0.001, 0.02) * 0.5, t + (0.06 if k % 4 == 1 else 0), g * (0.7 + 0.3 * (k % 2)))
def passos(t0, t1, ritmo=0.31, g=0.1):
    for t in np.arange(t0, t1, ritmo): n = int(0.08 * SR); put(lp(rng.normal(0, 1, n), 4) * env(n, 0.002, 0.02), t + rng.uniform(-0.03, 0.03), g, rng.uniform(-0.3, 0.3))
def sino(f=220):
    n = int(4 * SR); x = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * r * x) * np.exp(-x * a) for r, a in [(1, 0.8), (2.0, 1.2), (2.4, 1.7), (3.0, 2.3), (4.2, 3.0)]) * np.minimum(1, x / 0.003) * 0.4
def papel(t0): n = int(0.6 * SR); x = rng.normal(0, 1, n) - lp(rng.normal(0, 1, n), 4); put(x * env(n, 0.05, 0.2) * (0.5 + 0.5 * np.abs(np.sin(np.arange(n) / SR * 40))), t0, 0.06)
def tambor(t0, g=0.5): put(baque(55, 0.9), t0, g); put(baque(60, 0.6), t0 + 0.32, g * 0.6)
def flecha(t0): n = int(0.35 * SR); x = rng.normal(0, 1, n); tt = np.arange(n) / SR; put(lp(x, 3) * np.exp(-((tt - 0.2) / 0.08) ** 2), t0, 0.2, rng.uniform(-0.6, 0.6))

# cortes: whoosh suave; trocas de capítulo: tambor
for k, s in enumerate(INFO[1:], 1):
    put(whoosh(0.4), s["t0"] - 0.22, 0.13 if not s["mapa"] else 0.08, rng.uniform(-0.4, 0.4))
    if s["mapa"]: papel(s["t0"] + 0.05)
    if s["flash"]: put(boom(), s["t0"], 0.5); [put(metal(rng.uniform(1800, 3200)), s["t0"] + 0.1 + j * 0.37, 0.18, rng.uniform(-0.6, 0.6)) for j in range(4)]
    if s["faixa"] and not s["flash"]: put(baque(48, 1.2), s["t0"] + 0.1, 0.45)
    if s.get("tr") == "passado":  # volta ao passado: sopro invertido + sino suave
        w = whoosh(1.0)[::-1]; put(w, s["t0"] - 0.6, 0.18); put(sino(440) * 0.5, s["t0"] + 0.1, 0.12); put(sino(660) * 0.5, s["t0"] + 0.45, 0.08)
    if s.get("tr") == "escuro": put(baque(42, 1.6), s["t0"] - 0.1, 0.4)
    if s.get("tr") == "whip": put(whoosh(0.35), s["t0"] - 0.1, 0.3, rng.uniform(-0.6, 0.6))
# ambiente por cenário
for k, s in enumerate(INFO):
    t0 = s["t0"]; t1 = INFO[k + 1]["t0"] if k + 1 < len(INFO) else FIM; st = s["set"] or ""; tipo = st.split(".")[0]; luz = st.split("@")[-1] if st else ""
    if tipo in ("costa", "mar", "deque", "vau", "mercado"): ondas(t0, t1 + 0.3, 0.07 if tipo in ("mar", "deque") else 0.05)
    if tipo in ("salao", "salaoR", "acampamento") or luz == "fogo": fogo_som(t0, t1 + 0.2, 0.045)
    if luz in ("neve", "nevoa", "neblina") or tipo in ("colina", "pantano"): vento(t0, t1 + 0.3, 0.045)
    if s["wx"] == "rain": chuva(t0, t1 + 0.2)
    if luz == "tempestade": put(trovao(), t0 + 0.4, 0.3)
    if tipo == "batalha" and (s["flash"] or s["hits"]): multidao(t0, t1, 0.11, True)
    if tipo in ("aldeia", "mercado", "ruas") : multidao(t0, t1, 0.035)
# momentos
for t in [W(0, "hundreds"), F(22) + 0.3, W(23, "great") - 0.1, F(32) + 0.2, F(93) + 0.3, F(121) + 0.3]: trompa(t, 3.0, 98, 0.55)
trompa(W(35, "captured"), 2.2, 87, 0.45)
cascos(W(2, "horses"), W(2, "absolutely"), 0.12); cascos(F(28), F(29) - 0.3, 0.1, 240); cascos(F(30), W(30, "covering"), 0.13); cascos(F(56), F(57) - 0.2, 0.12)
for t in [F(3) + 0.8, W(16, "monasteries") + 0.2, F(23) + 0.2, F(77) + 0.3, W(105, "king"), W(122, "baptism")]: put(sino(220), t, 0.22); put(sino(330), t + 1.3, 0.12)
for i in [35, 42, 76, 90]: [flecha(F(i) + 0.4 + j * 0.37) for j in range(12)]
# duelos: choque de espadas no ritmo das lutas
for i in [9, 35, 42, 43, 44, 90, 96, 97, 98, 121]: [put(metal(rng.uniform(1700, 3300)), F(i) + 0.3 + j * 0.8 + rng.uniform(-0.1, 0.1), 0.16, rng.uniform(-0.7, 0.7)) for j in range(int((F(i + 1) - F(i)) / 0.8))]
# machado na porta, madeira rachando
for j in range(6): put(baque(140, 0.25), W(2, 'absolutely') + 0.1 + j * 0.48, 0.3, 0.3)
for j in range(8): put(baque(160, 0.22), F(114) + 0.3 + j * 0.97, 0.18, -0.3)
for f in [46, 104]: put(baque(40, 1.6), F(f) + 0.3, 0.5)
for t in np.arange(F(62), F(63), 0.42): passos(t, t + 0.1, 1, 0.12)
passos(F(53), F(54), 0.36, 0.1); passos(W(111, "forcing"), F(112), 0.5, 0.08)
multidao(F(91), F(92), 0.12, True); multidao(W(98, "managed"), F(99), 0.12, True); multidao(F(43), F(44), 0.1, True)
put(baque(45, 1.4), FIM - 0.4, 0.55)
# música entra na mixagem
L += ML * 1.0; R += MR * 1.0

# ---------------- voz, compressão leve e ducking ----------------
w = wave.open("som/voz.wav"); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
i0 = int(OFF * SR); vv = np.zeros(N); m = min(N - i0, len(v)); vv[i0:i0 + m] = v[:m]
e = np.convolve(np.abs(vv), np.ones(4800) / 4800, "same"); duck = 1 - 0.55 * np.clip(e / (e.max() + 1e-9) * 3, 0, 1)
L *= duck; R *= duck; L += vv * 1.6; R += vv * 1.6
pk = max(np.abs(L).max(), np.abs(R).max()); L /= pk / 0.9; R /= pk / 0.9
o = wave.open("som/mix.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.stack([L, R], 1) * 32767).astype(np.int16).tobytes()); o.close()
print("ok", D)
