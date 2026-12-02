"""Trilha e efeitos de "Why Medieval People Were Terrified of Werewolves".
Música: faixas CC0 (domínio público) do OpenGameArt (lista em som/musica/creditos_cc0.txt), uma por capítulo, com transições cruzadas e abaixando sob a voz.
Efeitos sintetizados por código nos cortes e nos tipos de cenário de cada plano, sempre mais baixos que a narração.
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
FIM = FR[-1][-1]["e"] + OFF; INFO = [s for s in INFO if s["t0"] < FIM]; D = float(int(FIM + 5) + 1); N = int(D * SR)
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
    if len(seg) < n:
        reps = [seg]; tot = len(seg)
        while tot < n: reps.append(x[: n - tot]); tot += len(reps[-1])
        seg = np.concatenate(reps)
    k = np.ones(len(seg)); tt = np.arange(len(seg)) / SR; k *= np.minimum(1, tt / fi) * np.minimum(1, (len(seg) / SR - tt) / fo)
    i = int(t0 * SR); j = min(N, i + len(seg)); ML[i:j] += seg[: j - i, 0] * k[: j - i] * g; MR[i:j] += seg[: j - i, 1] * k[: j - i] * g
CAP = [("m_night_of_the_streets_horrorsuspense", 0, F(12), 0, 0.9), ("m_echoes_of_the_past", F(12) - 1.0, F(16), 0, 0.95), ("m_dark_forest_theme", F(16) - 1.0, F(35), 0, 0.9), ("m_haunting_piano", F(35) - 1.0, F(47), 0, 0.85),
       ("m_forgoten_tomb_ambience", F(47) - 1.5, F(71), 0, 1.0), ("m_fantasy_lament_for_a_warriors_soul", F(71) - 1.5, F(98), 0, 0.85), ("m_medieval_minstrel_dance", F(98) - 1.5, F(120), 0, 0.75), ("m_creepy", F(120) - 1.0, F(127), 0, 0.9),
       ("m_medieval_defeat_theme", F(127) - 1.0, F(135), 0, 0.85), ("m_ambient_horror_track_01", F(135) - 1.5, F(141), 0, 1.0), ("m_medieval_exploration", F(141) - 1.5, F(159), 0, 0.8), ("m_horror_atmosphere", F(159) - 1.5, F(168), 0, 1.0),
       ("m_dungeon_ambience", F(168) - 1.5, F(191), 0, 1.0), ("m_at_the_end_of_hope", F(191) - 1.5, F(212), 0, 0.85), ("m_historic_renaissance_music_from_1597_if_", F(212) - 1.5, F(223), 0, 0.85), ("m_medieval_theme", F(223) - 1.5, F(238), 0, 0.8),
       ("m_haunting_piano", F(238) - 1.5, F(247), 20, 0.85), ("m_echoes_of_the_past", F(247) - 1.5, F(257), 0, 0.95), ("m_celtic_loop", F(257) - 1.5, F(262), 0, 0.85), ("m_medieval_standoff", F(262) - 1.0, D, 0, 0.9)]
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

def coracao(t0, t1, bpm=58, g=0.22):
    for t in np.arange(t0, t1, 60 / bpm): put(baque(52, 0.35), t, g); put(baque(48, 0.3), t + 0.28, g * 0.7)
def corvo(t0, g=0.06):
    n = int(0.45 * SR); x = np.arange(n) / SR; f = 520 + 180 * np.sin(2 * np.pi * 7 * x); s0 = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.3 + lp(rng.normal(0, 1, n), 3) * 0.5
    put(s0 * np.minimum(1, x / 0.02) * np.exp(-x * 5), t0, g, rng.uniform(-0.7, 0.7))
def pa(t0, g=0.07):  # pá entrando na terra
    n = int(0.35 * SR); x = np.arange(n) / SR; put(lp(rng.normal(0, 1, n), 8) * np.exp(-x * 14) + lp(rng.normal(0, 1, n), 40) * np.exp(-x * 6) * 0.6, t0, g, rng.uniform(-0.3, 0.3))
def raspar(t0, d=1.6, g=0.09):  # tampa de pedra arrastada
    n = int(d * SR); x = np.arange(n) / SR; put(lp(rng.normal(0, 1, n), 14) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * x)) * np.minimum(1, x / 0.1) * np.minimum(1, (d - x) / 0.2), t0, g)
def gota(t0, g=0.05):
    n = int(0.25 * SR); x = np.arange(n) / SR; put(np.sin(2 * np.pi * (900 + 1400 * np.exp(-x * 30)) * x) * np.exp(-x * 22), t0, g, rng.uniform(-0.6, 0.6))
def splash(t0, g=0.25): n = int(1.4 * SR); x = np.arange(n) / SR; put(lp(rng.normal(0, 1, n), 4) * np.exp(-x * 3.5) * np.minimum(1, x / 0.01), t0, g)
def agua(t0, t1, g=0.04):
    n = int((t1 - t0) * SR); x = lp(rng.normal(0, 1, n), 9) - lp(rng.normal(0, 1, n), 120) * 0.6; tt = np.arange(n) / SR; x *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.31 * tt + rng.uniform(0, 6)); put(fades(x / (np.abs(x).max() + 1e-9), 0.4, 0.4), t0, g)
def drone(t0, t1, f=55, g=0.05):  # zumbido grave da cripta / do horror
    n = int((t1 - t0) * SR); x = np.arange(n) / SR; s0 = sum(np.sin(2 * np.pi * f * k * x + k) / k for k in (1, 1.5, 2.01, 3)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.1 * x)); put(fades(s0 / 3, 1.0, 1.0), t0, g)
# cortes: whoosh suave; transições especiais
for k, s in enumerate(INFO[1:], 1):
    put(whoosh(0.4), s["t0"] - 0.22, 0.07 if not s["mapa"] else 0.05, rng.uniform(-0.4, 0.4))
    if s["mapa"]: papel(s["t0"] + 0.05)
    if s["flash"]: put(boom(), s["t0"], 0.28); put(trovao(), s["t0"] + 0.05, 0.12)
    if s["faixa"] and not s["flash"]: put(baque(48, 1.2), s["t0"] + 0.1, 0.25)
    if s.get("tr") == "passado": w = whoosh(1.0)[::-1]; put(w, s["t0"] - 0.6, 0.1); put(sino(440) * 0.5, s["t0"] + 0.1, 0.07); put(sino(660) * 0.5, s["t0"] + 0.45, 0.05)
    if s.get("tr") == "escuro": put(baque(42, 1.6), s["t0"] - 0.1, 0.22)
    if s.get("tr") == "whip": put(whoosh(0.35), s["t0"] - 0.1, 0.16, rng.uniform(-0.6, 0.6))
def uivo(t0, g=0.09):  # uivo de lobo: glissando com vibrato e sopro
    d = 2.8; n = int(d * SR); x = np.arange(n) / SR; f = 330 + 180 * np.sin(np.pi * np.minimum(1, x / d)) ** 0.7 + 6 * np.sin(2 * np.pi * 5.5 * x); ph = 2 * np.pi * np.cumsum(f) / SR
    y = (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.08 * lp(rng.normal(0, 1, n), 6)) * np.minimum(1, x / 0.4) * np.minimum(1, (d - x) / 0.9); put(y, t0, g, rng.uniform(-0.5, 0.5))
def rosnado(t0, d=1.6, g=0.12):
    n = int(d * SR); x = np.arange(n) / SR; y = lp(rng.normal(0, 1, n), 30) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * x)) * np.minimum(1, x / 0.15) * np.minimum(1, (d - x) / 0.4); put(y / (np.abs(y).max() + 1e-9), t0, g)
# ambiente por cenário
for k, s in enumerate(INFO):
    t0 = s["t0"]; t1 = INFO[k + 1]["t0"] if k + 1 < len(INFO) else FIM; st = s["set"] or ""; tipo = st.split(".")[0]; luz = st.split("@")[-1] if st else ""
    if tipo in ("florestaIrl",): fogo_som(t0, t1 + 0.2, 0.025); vento(t0, t1 + 0.3, 0.012)
    if tipo in ("salaoSaxao", "camara", "estudo", "corteRei", "corteImp", "medico"): fogo_som(t0, t1 + 0.2, 0.014)
    if tipo in ("masmorra", "tribunal", "celaMosteiro"): drone(t0, t1 + 0.3, 47, 0.03); [gota(t) for t in np.arange(t0 + 0.5, t1, rng.uniform(1.3, 2.2))]
    if tipo in ("tumulos2", "colinaLua", "vale", "execucao"): vento(t0, t1 + 0.3, 0.03); [corvo(t) for t in np.arange(t0 + 1.2, t1, 3.7)]
    if tipo in ("vilaNeve", "auvergne", "montanhaB", "campoIngles", "costaIrl", "castelo", "cacaReal", "clareira", "gasconha"): vento(t0, t1 + 0.3, 0.026)
    if tipo in ("bordeaux", "costaIrl", "dole"): agua(t0, t1 + 0.3, 0.03)
    if tipo in ("ruaTudor", "parisPorta", "praca", "parlamento"): multidao(t0, t1, 0.012)
    if tipo == "praca": fogo_som(t0, t1 + 0.2, 0.05)
    if luz == "tempestade" or s["wx"] == "rain": chuva(t0, t1 + 0.2, 0.03); put(trovao(), t0 + 0.5, 0.12)
# momentos
for f in [12, 45, 95, 135, 253, 261]: uivo(F(f) + 0.8)
for f in [4, 24, 59, 70, 136, 170, 177, 189]: rosnado(F(f) + 0.3)
for f in [0, 33, 122, 199, 240]: coracao(F(f), F(f + 1) - 0.2, 54, 0.12)
for f in [44, 179, 185, 190]: fogo_som(F(f), F(f + 1) + 0.5, 0.06)
for f in [0, 208]: multidao(F(f), F(f + 1), 0.05, False)
for f in [181]: multidao(F(f), F(f + 1), 0.06, True)
for f in [43, 112]: cascos(F(f), F(f + 1) - 0.2, 0.06)
for f in [7, 70, 122, 211]: put(baque(46, 1.4), F(f) + 0.3, 0.18)
for t in [F(12) + 0.3, F(98) + 0.4, F(223) + 0.3]: put(sino(196), t, 0.08); put(sino(294), t + 1.4, 0.05)
put(baque(45, 1.4), FIM - 0.4, 0.3)

# música entra na mixagem
L += ML * 0.85; R += MR * 0.85

# ---------------- voz, compressão leve e ducking ----------------
w = wave.open("som/voz.wav"); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
i0 = int(OFF * SR); vv = np.zeros(N); m = min(N - i0, len(v)); vv[i0:i0 + m] = v[:m]
e = np.convolve(np.abs(vv), np.ones(4800) / 4800, "same"); duck = 1 - 0.62 * np.clip(e / (e.max() + 1e-9) * 3, 0, 1)
L *= duck; R *= duck; L += vv * 1.6; R += vv * 1.6
pk = max(np.abs(L).max(), np.abs(R).max()); L /= pk / 0.9; R /= pk / 0.9
o = wave.open("som/mix.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.stack([L, R], 1) * 32767).astype(np.int16).tobytes()); o.close()
print("ok", D)
