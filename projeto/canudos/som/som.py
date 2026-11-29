"""Trilha e efeitos de Canudos, sintetizados por código e colocados nos tempos das cenas (lidos de src/filme.js e
src/tempos.js). Saída: som/mix.wav (voz intocada por cima + música abaixando sob a voz + efeitos), 44,1 kHz estéreo."""
import json, re, wave, numpy as np
SR = 44100
src = open("src/tempos.js").read(); T = json.loads(src[src.index("{"):src.rindex("}") + 1])
D = T["dur"]; N = int(D * SR)
rng = np.random.default_rng(7)
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
MUS = np.zeros(N, np.float32)

def put(x, t0, g=1.0, pan=0.0, buf=None):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i >= N or j <= i or i < 0: return
    if buf is not None: buf[i:j] += x[: j - i] * g; return
    a = np.cos((pan + 1) * np.pi / 4); b = np.sin((pan + 1) * np.pi / 4)
    L[i:j] += x[: j - i] * g * a * 1.41; R[i:j] += x[: j - i] * g * b * 1.41
def env(n, a, d): x = np.arange(n) / SR; return (np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)).astype(np.float32)
def lp(x, k): return np.convolve(x, np.ones(k) / k, "same").astype(np.float32)
def ruido(d): return rng.normal(0, 1, int(d * SR)).astype(np.float32)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------- planos (mesma regra do filme.js) ----------
norm = lambda s: re.sub(r"[^a-z0-9]", "", __import__("unicodedata").normalize("NFD", s.lower()).encode("ascii", "ignore").decode())
PAL = T["palavras"]; PART = T["partes"]
planos = []
for mm in re.finditer(r'^\s*\[(\d+), "(\w+)", (\{.*\}|R\(.*\))(?:, "([^"]+)")?\],?\s*$', open("src/filme.js").read(), re.M):
    p, tipo, o, w = int(mm.group(1)), mm.group(2), mm.group(3), mm.group(4)
    t0 = 0 if p == 0 else PART[p]["t0"] - 0.12
    if w:
        x = next((q for q in PAL if q["p"] == p and norm(q["w"]).startswith(norm(w))), None)
        if x: t0 = x["t0"] - 0.07
    planos.append({"p": p, "tipo": tipo, "o": o, "t0": t0})
for i, s in enumerate(planos): s["t1"] = planos[i + 1]["t0"] if i + 1 < len(planos) else D; s["T"] = s["t1"] - s["t0"]
def opt(s, k, d=None):
    m2 = re.search(k + r': ("[^"]*"|[\d.]+|true|false)', s["o"])
    if not m2: return d
    v = m2.group(1); return v.strip('"') if v.startswith('"') else (v == "true" if v in ("true", "false") else float(v))
def palavra(s, w, d):
    x = next((q for q in PAL if q["t0"] >= s["t0"] - 0.05 and q["t0"] < s["t1"] and norm(q["w"]).startswith(norm(w))), None)
    return x["t0"] - s["t0"] if x else d

# ---------- sons ----------
def whoosh(d=0.45):
    n = int(d * SR); x = ruido(d); f = np.linspace(0, 1, n)
    y = lp(x, 9) * np.sin(np.pi * f) ** 2; return y / (np.abs(y).max() + 1e-6)
def canhao():
    d = 2.4; n = int(d * SR); t = np.arange(n) / SR
    y = np.sin(2 * np.pi * (55 * np.exp(-t * 3) + 30) * t) * np.exp(-t * 2.5) * 1.2 + lp(ruido(d), 25) * np.exp(-t * 3) * 1.4 + ruido(d) * np.exp(-t * 40) * 0.6
    return (y / np.abs(y).max()).astype(np.float32)
def explos():
    d = 2.8; t = np.arange(int(d * SR)) / SR
    y = lp(ruido(d), 40) * np.exp(-t * 1.6) * 1.5 + np.sin(2 * np.pi * 40 * t) * np.exp(-t * 3) + ruido(d) * np.exp(-t * 25) * 0.5
    for k in range(25): i = rng.uniform(0.3, 2.2); y += np.roll(ruido(d) * np.exp(-t * 60) * 0.15, int(i * SR))
    return (y / np.abs(y).max()).astype(np.float32)
def rifle():
    d = 0.9; t = np.arange(int(d * SR)) / SR
    y = ruido(d) * np.exp(-t * 55) * 1.0 + lp(ruido(d), 8) * np.exp(-t * 9) * 0.6 + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 30) * 0.5
    eco = np.roll(y, int(0.18 * SR)) * 0.25; y = y + eco
    return (y / np.abs(y).max()).astype(np.float32)
def baque(f=70):
    d = 0.6; t = np.arange(int(d * SR)) / SR
    y = np.sin(2 * np.pi * f * t * np.exp(-t * 4)) * np.exp(-t * 9) + lp(ruido(d), 12) * np.exp(-t * 25) * 0.6
    return (y / np.abs(y).max()).astype(np.float32)
def metal():
    d = 1.0; t = np.arange(int(d * SR)) / SR
    y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, k in ((1800, 6), (2650, 8), (3900, 11), (950, 5)))
    return (y / np.abs(y).max() * env(len(t), 0.001, 0.4)).astype(np.float32)
def trovao():
    d = 4.5; t = np.arange(int(d * SR)) / SR
    y = lp(ruido(d), 120) * (np.exp(-t * 0.9) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.3 * t) ** 2)) + lp(ruido(d), 20) * np.exp(-t * 6) * 0.6
    return (y / np.abs(y).max()).astype(np.float32)
def papel():
    d = 0.6; t = np.arange(int(d * SR)) / SR; y = (ruido(d) - lp(ruido(d), 3)) * np.sin(np.pi * t / d) * (0.5 + 0.5 * np.abs(np.sin(t * 40)))
    return (y / np.abs(y).max()).astype(np.float32)
def passo_seco():
    d = 0.12; t = np.arange(int(d * SR)) / SR; y = lp(ruido(d), 6) * np.exp(-t * 45); return (y / np.abs(y).max()).astype(np.float32)
def caixa():  # tambor de marcha
    d = 0.3; t = np.arange(int(d * SR)) / SR; y = ruido(d) * np.exp(-t * 22) * 0.8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.6
    return (y / np.abs(y).max()).astype(np.float32)
SND = {"whoosh": whoosh(), "canhao": canhao(), "explos": explos(), "rifle": rifle(), "baque": baque(), "metal": metal(), "trovao": trovao(), "papel": papel(), "passo": passo_seco(), "caixa": caixa()}

FX = 0.5  # efeitos ~-6 dB
for s in planos:
    a, T_ = s["t0"], s["T"]; tipo = s["tipo"]
    if a > 0.2: put(SND["whoosh"], a - 0.2, 0.18 * FX, rng.uniform(-0.4, 0.4))
    if tipo == "batalha":
        nC = int(opt(s, "canhoes", 2)); per = opt(s, "periodo", 1.6)
        for k in range(nC):
            for j in range(12):
                tt = 0.4 + k * per / nC + j * per
                if tt < T_: put(SND["canhao"], a + tt, 0.75 * FX, -0.5)
        for j in range(8):
            tt = 0.9 + j * per * 0.9
            if tt < T_: put(SND["explos"], a + tt, 0.6 * FX, rng.uniform(-0.2, 0.6))
        for i in range(4):
            tt = (1.1 - (i * 0.37) % 1.1)
            while tt < T_: put(SND["rifle"], a + tt, 0.22 * FX, -0.3); tt += 1.1
        for i in range(int(opt(s, "defensores", 4))):
            tt = (1.3 - (i * 0.53) % 1.3)
            while tt < T_: put(SND["rifle"], a + tt, 0.18 * FX, 0.5); tt += 1.3
    if tipo == "emboscada" and opt(s, "tiros"):
        at = palavra(s, opt(s, "tiros"), 0.5); put(SND["rifle"], a + at, 0.5 * FX)
        for i in range(4):
            tt = at + i * 0.21 + 0.25
            while tt < T_: put(SND["rifle"], a + tt, 0.25 * FX, 0.5); tt += 0.9
    if tipo == "queda":
        th = palavra(s, opt(s, "em", "atingido"), 1.0); put(SND["rifle"], a + th - 0.05, 0.6 * FX); put(SND["baque"], a + th + 0.7, 0.7 * FX)
    if tipo == "governo" and opt(s, "soco"): put(SND["baque"], a + palavra(s, opt(s, "soco"), T_ * 0.5), 0.8 * FX)
    if tipo == "marcha":
        recuo = opt(s, "recuo", False)
        bt = 0.32 if not recuo else 0.2; tt = 0.1
        while tt < T_:
            put(SND["passo"], a + tt, (0.12 if not recuo else 0.16) * FX, rng.uniform(-0.6, 0.6)); tt += bt / (1 if recuo else 2)
        if not recuo:
            tt = 0.2; k = 0
            while tt < T_: put(SND["caixa"], a + tt, (0.22 if k % 4 == 0 else 0.11) * FX, -0.2); tt += 0.161 if k % 4 in (1, 2) else 0.322; k += 1
    if tipo in ("vila", "batalha") and ("fogo" in s["o"]):
        x = lp(ruido(T_), 3) * (rng.random(int(T_ * SR)) > 0.9996).astype(np.float32) * 6; put(lp(ruido(T_), 30) * 0.4 + x, a, 0.1 * FX)
    if tipo in ("vila", "familia", "cerco") and (opt(s, "explosoes") or tipo == "cerco"):
        n = int(opt(s, "explosoes", 4));
        for i in range(n): put(SND["explos"], a + (0.3 if tipo == "vila" else 0.4 if tipo == "familia" else 0.8) + i * T_ / n, 0.45 * FX, rng.uniform(-0.5, 0.5))
    if tipo == "ceu" and '"tempestade"' in s["o"]:
        tt = 2.9
        while tt < T_: put(SND["trovao"], a + tt + 0.3, 0.45 * FX); tt += 3.2
        put(SND["trovao"], a + 0.1, 0.3 * FX)
    if tipo == "simbolos" and "monarquia" in s["o"]:
        put(SND["metal"], a + 0.86, 0.35 * FX); put(SND["metal"], a + 1.05, 0.15 * FX)
        put(SND["metal"], a + palavra(s, "escravidão", T_ * 0.7), 0.45 * FX)
    if tipo == "papel": put(SND["papel"], a + 0.02, 0.4 * FX)
    if tipo == "simbolos" and "madeira" in s["o"] and "chega" in s["o"]:
        tt = 0
        while tt < 1.5: put(SND["passo"], a + tt, 0.1 * FX); tt += 0.25

# vento do sertão o tempo todo
v = lp(ruido(D), 80); v /= np.abs(v).max() + 1e-6; put(v * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * np.arange(N) / SR)).astype(np.float32), 0, 0.05)

# ---------- música ----------
# seções pela parte da narração: (parte inicial, humor)
SEC = [(0, "tenso"), (6, "viola"), (24, "tenso"), (34, "marcha"), (67, "tenso"), (73, "guerra"), (88, "triste"), (99, "viola"), (108, "fim")]
def t_parte(p): return 0 if p == 0 else PART[p]["t0"] - 0.3
def nota(f, d, tipo):
    n = int(d * SR); x = np.arange(n) / SR
    if tipo == "viola":  # viola caipira: cordas duplas (oitava), ataque seco
        y = sum((np.sin(2 * np.pi * f * k * x) + 0.6 * np.sin(2 * np.pi * f * 2 * k * x * 1.002)) * np.exp(-x * (2.5 + k * 1.8)) / k for k in (1, 2, 3))
        return (y * np.minimum(1, x / 0.002)).astype(np.float32)
    if tipo == "cordas":
        vib = 1 + 0.003 * np.sin(2 * np.pi * 5 * x)
        y = sum(np.sin(2 * np.pi * f * k * x * vib + k) / k ** 1.3 for k in (1, 2, 3, 4))
        return (y * np.minimum(1, x / 0.9) * np.minimum(1, (d - x) / 1.0)).astype(np.float32)
    if tipo == "baixo": return (np.sin(2 * np.pi * f * x) * np.exp(-x * 1.8) * np.minimum(1, x / 0.01)).astype(np.float32)
    if tipo == "zabumba": return (np.sin(2 * np.pi * (f * np.exp(-x * 6) + 45) * x) * np.exp(-x * 7)).astype(np.float32)
# progressões em Ré menor
AC = {"Dm": [50, 57, 62, 65, 69], "Bb": [46, 53, 58, 62, 65], "C": [48, 55, 60, 64, 67], "A": [45, 52, 57, 61, 64], "Gm": [43, 50, 55, 58, 62], "F": [41, 48, 53, 57, 60]}
PROG = {"viola": ["Dm", "Bb", "F", "C"], "tenso": ["Dm", "Dm", "Bb", "A"], "marcha": ["Dm", "C", "Bb", "A"], "guerra": ["Dm", "Bb", "Gm", "A"], "triste": ["Dm", "Gm", "Bb", "A"], "fim": ["Dm", "Bb", "F", "A"]}
for si, (p0, humor) in enumerate(SEC):
    a = t_parte(p0); b = t_parte(SEC[si + 1][0]) if si + 1 < len(SEC) else D - 0.5
    bar = 2.4 if humor in ("viola", "triste", "fim") else 2.0
    t = a; k = 0
    while t < b - 0.2:
        ac = AC[PROG[humor][k % 4]]; dur = min(bar, b - t)
        for m in ac[:3]: put(nota(hz(m), dur + 0.6, "cordas"), t, 0.05 if humor != "guerra" else 0.065, buf=MUS)
        put(nota(hz(ac[0] - 12), dur, "baixo"), t, 0.16, buf=MUS)
        if humor in ("viola", "fim", "triste"):
            padr = [0, 2, 3, 1, 4, 2, 3, 1] if humor != "triste" else [0, 3, 4, 3]
            st = bar / len(padr)
            for j, q in enumerate(padr):
                if t + j * st < b: put(nota(hz(ac[q] + 12), 1.4, "viola"), t + j * st, 0.07, buf=MUS)
        if humor in ("tenso",):
            for j in range(2): put(nota(70, 0.8, "zabumba"), t + j * bar / 2, 0.25, buf=MUS)
        if humor in ("marcha", "guerra"):
            for j in range(4): put(nota(65, 0.6, "zabumba"), t + j * bar / 4, 0.3 if j % 2 == 0 else 0.18, buf=MUS)
            if humor == "guerra":
                for j in range(8): put(SND["caixa"], t + j * bar / 8, 0.05, buf=MUS)
        t += bar; k += 1
# abaixa a música onde há voz (sidechain suave) e normaliza o nível dela
import soundfile as sf
voz, sr = sf.read("som/voz.wav"); voz = voz.astype(np.float32)
if sr != SR:
    import librosa; voz = librosa.resample(voz, orig_sr=sr, target_sr=SR)
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
envv = lp(np.abs(voz), int(0.25 * SR)); envv /= envv.max() + 1e-6
duck = 1 - 0.55 * np.clip(envv * 4, 0, 1)
MUS *= duck * 1.4
L += MUS; R += np.roll(MUS, 300)
L += voz; R += voz
pk = max(np.abs(L).max(), np.abs(R).max()); L /= pk / 0.95; R /= pk / 0.95
sf.write("som/mix.wav", np.stack([L, R], 1), SR)
print("mix ok", round(D, 1), "s;", len(planos), "planos")
