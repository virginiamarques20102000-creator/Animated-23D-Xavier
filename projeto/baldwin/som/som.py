"""Trilha e efeitos de "Baldwin IV, the Leper King".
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
rng = np.random.default_rng(1177)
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
CAP = [("Crusade", 0, F(10), 0, 0.9), ("Mystery_Bazaar", F(10) - 1.5, F(19), 0, 0.9), ("Hidden_Wonders", F(19) - 1.0, F(30), 0, 0.85), ("Gregorian_Chant", F(30) - 1.5, F(42), 0, 0.95),
       ("Death_of_Kings", F(42) - 1.0, F(56), 0, 1.0), ("Return_of_the_Mummy", F(56) - 1.5, F(65), 0, 0.9), ("Curse_of_the_Scarab", F(65) - 1.0, F(75), 0, 0.85), ("Tempting_Secrets", F(75) - 1.5, F(91), 0, 0.95),
       ("Noble_Race", F(91) - 1.5, F(104), 0, 0.85), ("Stormfront", F(104) - 1.0, F(109), 0, 0.9), ("Five_Armies", F(109) - 0.6, F(123), 0, 0.95), ("Hero_Down", F(123) - 1.5, F(139), 0, 0.95),
       ("Oppressive_Gloom", F(139) - 1.5, F(160), 0, 0.95), ("Killers", F(160) - 0.8, F(164), 0, 0.85), ("Crusade", F(164) - 1.5, D, 60, 0.95)]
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
    if tipo in ("costa", "ascalon"): ondas(t0, t1 + 0.3, 0.05)
    if tipo in ("salao", "tenda", "acampamento", "capela", "sepulcro", "quarto", "estudo") or luz in ("fogo", "fogo2"): fogo_som(t0, t1 + 0.2, 0.035)
    if tipo in ("deserto", "estrada", "montgisard", "campo", "hattin", "muralhaTopo", "jerusalem", "vale"): vento(t0, t1 + 0.3, 0.04)
    if s["wx"] == "rain": chuva(t0, t1 + 0.2)
    if luz == "tempestade": put(trovao(), t0 + 0.4, 0.3)
    if tipo in ("rua", "aldeia", "ramla", "acampamento"): multidao(t0, t1, 0.03)
# momentos
for t in [F(0) + 0.3, F(109) + 0.2, F(113), W(179, "afternoon")]: trompa(t, 3.0, 110, 0.5)
for f in [0, 37, 39, 55, 61, 69, 74, 75, 90, 91, 92, 95, 98, 101, 109, 112, 113, 116, 120, 121, 124, 126, 156, 165, 179]:
    cascos(F(f) + 0.1, F(f + 1) - 0.2, 0.11, 330 if f in (0, 69, 74, 109, 112, 113, 116, 120, 126, 156, 165, 179) else 200)
for t in [F(10) + 0.5, F(42) + 0.4, F(49) + 0.3, F(153) + 0.3, W(162, "jerusalem")]: put(sino(220), t, 0.22); put(sino(330), t + 1.3, 0.12)
for i in [36, 41, 94, 113, 114, 117, 118, 119, 142, 161]: [put(metal(rng.uniform(1700, 3300)), F(i) + 0.3 + j * 0.75 + rng.uniform(-0.1, 0.1), 0.15, rng.uniform(-0.7, 0.7)) for j in range(max(1, int((F(i + 1) - F(i)) / 0.75)))]
for j in range(10): flecha(F(120) + 0.3 + j * 0.3)
multidao(F(44) + 2.0, F(45), 0.14, True); multidao(F(72), F(73), 0.1, True); multidao(F(122), F(123), 0.13, True); multidao(F(70), F(71), 0.08, True); multidao(F(113), F(122), 0.07, True)
for f in [7, 57, 104, 122, 182]: put(baque(46, 1.4), F(f) + 0.4, 0.45)
for f in [20, 21, 22]: put(baque(300, 0.12), F(f) + 1.0, 0.12)
passos(F(14), F(15), 0.42, 0.06); passos(F(18), F(19), 0.45, 0.06); passos(F(151), F(152), 0.62, 0.06); passos(F(72), F(73), 0.24, 0.09)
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
