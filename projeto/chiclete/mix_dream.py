"""Versão DREAMCORE (1 min, emo Kevin, 3 partes em coral). Baseado na mixagem da versão 2 (mais memes): monta a linha do tempo em sequência, mixa narração +
falas de meme + trilha lo-fi + efeitos sonoros feitos por código (pancada grave de meme, arranhão de disco,
"dun dun duuun", grilos, puns, apito de escorregar, "plim", trombone triste...).
Gera audio_final.wav e cena/dados.js (ENV da voz, tempos T usados pelas cenas).
  BPM=88 SEED=7 python3 ../ps1b/musica.py trilha_lofi.wav 40 8.2 && python3 mix.py
"""
import json, wave, numpy as np

SR = 44100
rng = np.random.default_rng(3)


def le(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    return x.reshape(-1, w.getnchannels()).mean(1) if w.getnchannels() > 1 else x


def le_mp3(p, tempo=1.0):
    import subprocess
    af = ["-af", f"atempo={tempo}"] if tempo != 1 else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, *af, "-ac", "1", "-ar", str(SR), "/tmp/_m.wav"], check=True)
    return le("/tmp/_m.wav")


def fftconv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h)))); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]


def lp(x, fc):
    k = int(SR / fc * 5) + 1; a = np.exp(-2 * np.pi * fc / SR); return fftconv(x, (1 - a) * a ** np.arange(k))


def hp(x, fc): return x - lp(x, fc)


def apara(x):
    e = np.array([np.sqrt((x[j:j + 441] ** 2).mean()) for j in range(0, len(x), 441)])
    on = np.where(e > e.max() * 0.06)[0]; on2 = np.where(e > e.max() * 0.15)[0]
    return x[on[0] * 441:], (on2[-1] - on[0]) / 100   # áudio sem silêncio inicial, duração da fala sem a cauda


def reverb(x, seg=1.0, mix=0.25):
    k = int(seg * SR); ir = rng.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir = lp(ir, 3000); ir[:200] = 0
    y = np.concatenate([x, np.zeros(k)]); w = fftconv(y, ir); w *= np.abs(x).max() / (np.abs(w).max() + 1e-9)
    return y * (1 - mix) + w * mix


# ---------------- efeitos sonoros (todos originais, sintetizados) ----------------
def tom(f0, f1, d, onda="sin"):
    n = int(d * SR); f = np.geomspace(f0, f1, n); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if onda == "sin" else (2 * ((ph / (2 * np.pi)) % 1) - 1)


def env_ad(n, a=0.005, r=0.1):
    x = np.arange(n) / SR; return np.clip(x / a, 0, 1) * np.exp(-x / r)


def boom():  # pancada grave de meme (zoom na cara)
    d = 1.6; n = int(d * SR)
    x = tom(110, 38, d) * env_ad(n, 0.003, 0.45) + lp(rng.standard_normal(n), 300) * env_ad(n, 0.001, 0.05) * 0.8
    return reverb(np.tanh(x * 3) * 0.9, 1.2, 0.3)


def arranhao():  # arranhão de disco
    d = 0.42; n = int(d * SR); t = np.arange(n) / SR
    f = 900 + 700 * np.sin(2 * np.pi * 7 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    return (hp(rng.standard_normal(n), 1200) * 0.6 + np.sin(ph) * 0.3) * np.hanning(n) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 14 * t)))


def metais(f, d):  # nota de metal (dramático)
    n = int(d * SR); x = sum(tom(f * k, f * k, d, "saw") / k for k in (1, 1.003, 2.001)); x = lp(x, 1800)
    return x * np.minimum(env_ad(n, 0.03, d * 2), np.linspace(1, 0, n) ** 0.3)


def dun_dun_duun():
    a = metais(196, 0.22); b = metais(196, 0.22); c = metais(155.6, 0.9); c = c * (1 + 0.05 * np.sin(2 * np.pi * 6 * np.arange(len(c)) / SR) * (np.arange(len(c)) > 0.2 * SR))
    out = np.zeros(int(1.6 * SR)); out[:len(a)] += a; out[int(0.28 * SR):int(0.28 * SR) + len(b)] += b; out[int(0.56 * SR):int(0.56 * SR) + len(c)] += c
    return reverb(out * 0.6, 1.5, 0.3)


def grilos(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR; x = np.sin(2 * np.pi * 4600 * t)
    g = ((t * 3.3) % 1 < 0.22) * (np.sin(2 * np.pi * 45 * t) > 0)
    return x * g * 0.25 * np.hanning(n)


def pum(d=0.6, f=95, forte=1.0):  # pum cartunesco: pulso grave irregular + ruído molhado
    n = int(d * SR); t = np.arange(n) / SR
    ff = f * (1 + 0.25 * np.sin(2 * np.pi * 3.1 * t) + 0.15 * rng.standard_normal(n).cumsum() / np.sqrt(n) * 3)
    ph = 2 * np.pi * np.cumsum(ff) / SR; x = (np.sin(ph) > 0.2).astype(float) - 0.5
    x = lp(x, 900) * 1.5 + lp(rng.standard_normal(n), 500) * 0.25
    am = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * (5 + 4 * rng.random()) * t))
    e = np.clip(t / 0.02, 0, 1) * np.clip((d - t) / 0.08, 0, 1)
    return np.tanh(x * am * e * 2 * forte) * 0.8


def apito(sobe=True, d=0.8):
    return tom(500, 1800, d) * np.hanning(int(d * SR)) * 0.4 if sobe else tom(1800, 400, d) * np.hanning(int(d * SR)) * 0.4


def plim():
    d = 1.2; n = int(d * SR); return sum(tom(f, f, d) * env_ad(n, 0.002, 0.35) / (i + 1) for i, f in enumerate([1568, 2349, 3136])) * 0.5


def trombone_triste():
    out = []
    for f, d in [(233, 0.45), (220, 0.45), (207.6, 0.45), (196, 1.2)]:
        n = int(d * SR); t = np.arange(n) / SR
        x = tom(f, f * (0.97 if d > 1 else 1), d, "saw") * (1 + 0.04 * np.sin(2 * np.pi * 5.5 * t))
        wah = lp(x, 600) * (0.6 + 0.4 * np.sin(np.pi * t / d)) + lp(x, 1600) * 0.4 * np.sin(np.pi * t / d)
        out.append(wah * env_ad(n, 0.04, d * 3) * np.clip((d - t) / 0.05, 0, 1))
    return reverb(np.concatenate(out) * 0.6, 1.0, 0.2)


def ruido(d, fc_lo, fc_hi, a=0.01, r=0.05):
    n = int(d * SR); return hp(lp(rng.standard_normal(n), fc_hi), fc_lo) * env_ad(n, a, r)


# ---------------- linha do tempo (sequencial) ----------------
FX = {f"f{i}": le(f"voz/f{i}_fx.wav") for i in range(1, 10)}
for k in ("n1", "n2", "n3"): FX[k] = le(f"voz/{k}_fx.wav")
FX["f5"] = le_mp3("voz/f5.mp3", 1.1)           # explicação um pouco mais rápida
FX["m1"] = le_mp3("voz/m1.mp3"); FX["m2"] = le_mp3("voz/m2.mp3")
VOZ = {}
for k, x in FX.items():
    VOZ[k] = apara(x)

T = {}; eventos = []  # (tempo, sinal, ganho, pista)
cur = 4.2
def fala(k, gap_depois=0.15, g=0.9):
    global cur
    x, d = VOZ[k]; T[k] = [round(cur, 2), round(cur + d, 2)]; eventos.append((cur, x, g, "voz")); cur += d + gap_depois
def fx(nome, x, t, g=1.0): T.setdefault(nome, round(t, 2)); eventos.append((t, x, g, "sfx"))

fx("abre", tom(60, 30, 3.0) * np.hanning(int(3.0 * SR)) * 0.5, 0.2, 0.6)
fala("n1", 0.1)
fx("sol_olha", boom(), cur - 0.9, 0.55); cur += 0.5
fala("f1", 0.05, 0.75)
T["gulp"] = round(cur, 2)
fx("pop", ruido(0.08, 600, 8000, 0.001, 0.02), cur - 0.03, 0.5)
fx("glup", tom(220, 70, 0.32) * env_ad(int(0.32 * SR), 0.01, 0.12), cur + 0.02, 0.75)
cur += 0.3; fx("boom", boom(), cur, 0.9); cur += 0.2
fala("m1", 0.35, 1.0)
fala("f2", 0.1)
fala("f3", 0.0)
fx("dun", dun_dun_duun(), cur, 0.8); cur += 1.15
fx("scratch", arranhao(), cur, 0.7); cur += 0.38
fala("f4", 0.15)
fala("f5", 0.25)
fala("n2", 0.3)
fala("f6", 0.05)
fx("grilos", grilos(1.1), cur, 0.6); cur += 0.6
fx("pum1", pum(0.45, 120, 0.7), cur, 0.8); cur += 0.6
fala("m2", 0.05, 1.0)
fx("pum2", pum(1.25, 75, 1.4), cur, 1.0); cur += 1.1
T["corre"] = round(cur, 2)
fx("apito", apito(True, 0.7), cur, 0.5)
for k in range(5): fx(f"passo{k}", ruido(0.06, 200, 1200, 0.002, 0.02), cur + 0.15 + k * 0.2, 0.4)
fx("pum3", pum(0.35, 140, 0.8), cur + 0.5, 0.7)
fala("f7", 0.1)
T["porta"] = round(T["corre"] + 1.35, 2)
fx("porta_bate", ruido(0.35, 60, 600, 0.001, 0.08) + tom(110, 60, 0.35) * env_ad(int(0.35 * SR), 0.001, 0.1), T["porta"], 0.9)
T["treme"] = round(cur, 2)
for k in range(4): fx(f"pumwc{k}", pum(0.3 + 0.15 * (k % 2), 70 + 25 * k, 1.2), cur + k * 0.33, 0.9)
cur += 1.35
fx("descarga", ruido(1.3, 200, 2500, 0.3, 0.7), cur, 0.5); cur += 0.9
fx("plim", plim(), cur, 0.6); cur += 0.35
fala("f8", 0.15)
fala("f9", 0.05)
T["pow"] = round(cur + 0.35, 2)
fx("enche", tom(200, 750, 1.6) * np.linspace(0, 0.07, int(1.6 * SR)), T["pow"] - 1.6)
fx("pow", (lp(rng.standard_normal(int(0.6 * SR)), 2500) + tom(160, 50, 0.6) * 0.8) * env_ad(int(0.6 * SR), 0.001, 0.1), T["pow"], 1.0)
fx("trombone", trombone_triste(), T["pow"] + 0.45, 0.7)
cur = T["pow"] + 2.4
fala("n3", 0.0)
T["sol_ri"] = T["n3"][0] + 2.0
fx("risada", dun_dun_duun() * 0.0, cur, 0)
DUR = round(cur + 2.2, 2); T["fim"] = DUR
N = int(DUR * SR)

voz = np.zeros(N); sfx = np.zeros(N)
for t0, x, g, pista in eventos:
    i = int(t0 * SR); n = min(len(x), N - i); (voz if pista == "voz" else sfx)[i:i + n] += x[:n] * g

# mastigação durante o rádio e efeitos ligados às cenas
for t0 in np.arange(2.2, T["gulp"] - 0.3, 0.36): sfx[int(t0 * SR):int(t0 * SR) + int(0.05 * SR)] += ruido(0.05, 1500, 9000, 0.002, 0.012) * 0.12
i = int((T["gulp"] - 2.2) * SR); s = tom(300, 900, 2.1) * np.linspace(0, 0.05, int(2.1 * SR)); sfx[i:i + len(s)] += s
for t0 in np.arange(T["f5"][0], T["f5"][1], 0.27):  # gorgolejo no estômago
    d = 0.12 + rng.random() * 0.1; f = 90 + rng.random() * 160; s = tom(f, f * 1.9, d) * np.hanning(int(d * SR)); i = int((t0 + rng.random() * 0.1) * SR); sfx[i:i + len(s)] += s * 0.18
s = ruido(0.6, 80, 600, 0.05, 0.2) + tom(500, 120, 0.6) * np.hanning(int(0.6 * SR)) * 0.2; i = int((T["f5"][0] - 0.15) * SR); sfx[i:i + len(s)] += s * 0.6


# batidinha lo-fi (boom-bap) por baixo das 3 partes cantadas em coral
def kick():
    n = int(0.35 * SR); return tom(140, 42, 0.35) * env_ad(n, 0.002, 0.11) * 1.2
def caixa():
    n = int(0.25 * SR); return (hp(lp(rng.standard_normal(n), 6000), 900) * env_ad(n, 0.001, 0.06) * 0.6 + tom(220, 170, 0.25) * env_ad(n, 0.001, 0.05) * 0.5)
def chimbal(aberto=False):
    n = int((0.18 if aberto else 0.05) * SR); return hp(rng.standard_normal(n), 7000) * env_ad(n, 0.001, 0.06 if aberto else 0.015) * 0.35
def baixo(f, d):
    n = int(d * SR); x = np.sin(2 * np.pi * f * np.arange(n) / SR); x = np.tanh(x * 1.6); return lp(x, 400) * env_ad(n, 0.01, d * 0.6) * 0.5
def batida(dur, bpm=92):
    """boom-bap lo-fi; termina EXATAMENTE em dur com uma batida final (bumbo + caixa + chimbal aberto)"""
    b = 60 / bpm; n = int((dur + 0.6) * SR); y = np.zeros(n)
    def poe(x, t, g=1.0):
        i = int(t * SR); m = min(len(x), n - i)
        if m > 0: y[i:i + m] += x[:m] * g
    raizes = [65.41, 55.0, 43.65, 49.0]
    k = 0; t0 = 0.0
    while t0 < dur - b * 0.4:
        c = k % 4
        if c in (0, 2): poe(kick(), t0, 1.0 if c == 0 else 0.8)
        if c in (1, 3): poe(caixa(), t0 + 0.012, 0.85)
        poe(chimbal(), t0, 0.7); poe(chimbal(), t0 + b / 2 + 0.018, 0.45)
        if c == 0: poe(baixo(raizes[(k // 4) % 4], min(b * 3.5, dur - t0)), t0, 1.0)
        k += 1; t0 += b
    corta = np.clip((dur - np.arange(n) / SR) / 0.04 + 1, 0, 1); y *= corta     # tudo para no fim da frase
    poe(kick(), dur, 1.1); poe(caixa(), dur, 1.0); poe(chimbal(True), dur, 0.9); poe(baixo(65.41, 0.35), dur, 1.0)
    return y


def banda_rock(dur, bpm=132):
    """guitarra distorcida abafada em colcheias + bateria de rock; para EXATAMENTE em dur com um acorde curto + prato"""
    from rock_demo import guitarra, prato
    b = 60 / bpm; n = int((dur + 0.8) * SR); y = np.zeros(n)
    def poe(x, t, g=1.0):
        i = int(t * SR); m = min(len(x), n - i)
        if m > 0: y[i:i + m] += x[:m] * g
    C, A, F, G = 65.41, 55.0, 87.31, 98.0
    k = 0; t0 = 0.0
    while t0 < dur - b * 0.3:
        poe(guitarra([C, A, F, G][(k // 8) % 4], b * 0.55, mudo=True) * 0.55, t0, 0.8 if k % 2 else 1.0)
        if k % 4 == 0: poe(kick(), t0, 1.0)
        if k % 4 == 2: poe(caixa(), t0, 0.9)
        if k % 8 == 7: poe(kick(), t0, 0.7)
        poe(chimbal(), t0, 0.6)
        k += 1; t0 += b / 2
    corta = np.clip((dur - np.arange(n) / SR) / 0.03 + 1, 0, 1); y *= corta
    ac = guitarra(C, 0.6) * 0.6; ac *= np.clip((0.6 - np.arange(len(ac)) / SR) / 0.15, 0, 1)
    poe(ac, dur, 1.0); poe(kick(), dur, 1.2); poe(caixa(), dur, 0.9); pr = prato(0.6); pr *= np.linspace(1, 0, len(pr)) ** 2; poe(pr, dur, 0.8)
    return y


for nome, fn in (("f3", batida), ("f7", batida), ("f9", batida)):
    a0, b2 = T[nome]; pre = 0.35
    x = fn(b2 - a0 + pre)
    i = int((a0 - pre) * SR); m = min(len(x), N - i); sfx[i:i + m] += x[:m] * (0.42 if fn is batida else 0.5)

# trilha: abafada no rádio e no estômago, para de vez no arranhão do disco, volta em "Calma"
m = le("trilha_dream.wav"); m = np.pad(m, (0, max(0, N - len(m))))[:N]
tt = np.arange(N) / SR
def janela(a, b, r=0.25): return np.clip(np.minimum((tt - a) / r, (b - tt) / r), 0, 1)
k_abaf = np.maximum(janela(T["f1"][0] - 0.2, T["f2"][1] + 0.2), janela(T["f5"][0] - 0.2, T["n2"][1] + 0.2))
musica = m * (1 - k_abaf) + lp(lp(m, 700), 700) * 1.6 * k_abaf
musica *= 1 - janela(T["scratch"] - 0.02, T["f4"][0] + 0.15, 0.03)          # silêncio depois do arranhão
musica *= 1 - 0.75 * janela(T["grilos"], T["pum2"] + 0.3, 0.1)            # quase silêncio nos grilos/puns
musica *= 1 - janela(T["pow"], T["n3"][0] - 0.3, 0.02)                    # corta no POW (fica o trombone), volta no fim
env = np.sqrt(np.convolve(voz ** 2, np.ones(2205) / 2205, "same"))
duck = np.convolve(1 - 0.5 * np.clip(env / 0.05, 0, 1), np.ones(4410) / 4410, "same")
musica *= duck * 0.42

mix = voz + musica + sfx
fo = int(0.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix = mix / np.abs(mix).max() * 0.95
with wave.open("audio_dream.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())

fps = 30; e = np.array([np.sqrt((voz[int(i * SR / fps):int((i + 1) * SR / fps)] ** 2).mean()) for i in range(int(DUR * fps))])
e = np.clip(e / (np.percentile(e[e > 0.01], 90) + 1e-9), 0, 1)
open("cena_dream/dados.js", "w").write(f"export const ENV = {json.dumps([round(float(v), 2) for v in e])};\nexport const T = {json.dumps(T)};\n")
print(json.dumps(T, indent=0)); print("duração", DUR)
