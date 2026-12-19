"""Mixagem do vídeo do COCÔ (Ciência Emo): narração Fish (sem ElevenLabs), 5 partes cantadas com autotune+coral\ne batidinha que para no fim de cada frase, efeitos de meme feitos por código, trilha dreamcore.\n  python3 canto.py && python3 mix.py   -> audio.wav + cena/dados.js\n"""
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



# ---------------- linha do tempo do vídeo do COCÔ (sequencial) ----------------
NARR = ["n1", "n2", "n3", "n4", "n4b", "n5", "n6", "n7", "n8", "n9", "n10", "n11"]
VOZ = {}
for k in NARR: VOZ[k] = apara(le_mp3(f"voz/{k}.mp3", 1.28))       # narrador mais rápido (vídeo dinâmico)
for k in ("en", "k1"): VOZ[k] = apara(le_mp3(f"voz/{k}.mp3"))
for k in ("s1", "s2", "s3", "s4", "s5"): VOZ[k] = apara(le(f"voz/{k}_fx.wav"))
import subprocess as _sp
_sp.run(["ffmpeg", "-v", "error", "-y", "-i", "../chiclete/voz/m1.mp3", "-af", "asetrate=44100*1.45,aresample=44100,atempo=0.78", "-ac", "1", "-ar", str(SR), "/tmp/_m1.wav"], check=True)
VOZ["m1"] = apara(le("/tmp/_m1.wav"))  # "É o quê?!" FININHO e engraçado
VOZ["m2"] = apara(le_mp3("../chiclete/voz/m2.mp3"))

T = {}; eventos = []
cur = 0.35
def fala(k, gap=0.15, g=0.9):
    global cur
    x, d = VOZ[k]; T[k] = [round(cur, 2), round(cur + d, 2)]; eventos.append((cur, x, g, "voz")); cur += d + gap
def fx(nome, x, t, g=1.0): T.setdefault(nome, round(t, 2)); eventos.append((t, x, g, "sfx"))
def ploc(): return tom(420, 160, 0.12) * env_ad(int(0.12 * SR), 0.002, 0.04) + ruido(0.12, 300, 3000, 0.001, 0.02) * 0.4

fx("tum0", tom(160, 50, 0.3) * env_ad(int(0.3 * SR), 0.002, 0.09) * 1.3 + ruido(0.3, 100, 2000, 0.002, 0.06) * 0.5, 0.95, 0.9)
fala("s1", 0.2)                                   # "Você já cagou... quadradooo?" (coral)
fx("dun0", boom(), cur - 0.1, 0.5)
fala("n1", 0.1)                                   # "...o vombate."
T["cubos"] = round(cur, 2)
for i in range(3): fx(f"ploc{i}", ploc(), cur + i * 0.22, 0.8)
cur += 0.75
def trovao(d=2.2):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    estalo = hp(x, 1500) * np.exp(-t / 0.05) * 0.5
    ronco = lp(x, 160) * (np.exp(-t / 0.7) * (1 + 0.6 * np.sin(2 * np.pi * 3 * t) * np.exp(-t / 0.5))) * 3
    return reverb(np.tanh((estalo + ronco) * 1.5) * 0.8, 1.5, 0.35)
def fiu():   # apitinho engraçado subindo
    d = 0.35; return tom(900, 2600, d) * np.hanning(int(d * SR)) * 0.35
fx("boom", trovao(), cur, 0.38); fx("fiu", fiu(), cur + 0.05, 0.5); cur += 0.15
fala("m1", 0.3, 1.0)                              # "É o quê?!"
fala("n2", 0.25)
fala("n3", 0.3)
fala("en", 0.45, 1.0)                             # "Anus."
fala("n4", 0.05)
n = int(0.9 * SR); prato = hp(rng.standard_normal(n), 4000) * np.linspace(0, 1, n) ** 3 * 0.25
fx("sobe", prato, cur - 0.9, 1.0)
fala("s2", 0.25)                                  # "ÂNUUUS!" (coral)
fala("n4b", 0.15)                                 # intestino faz as quinas
fala("n5", 0.1)                                   # Jurandir + beterraba
for i in range(5): fx(f"nhac{i}", ruido(0.07, 800, 6000, 0.002, 0.03) * 0.6, T["n5"][1] - 1.6 + i * 0.3, 0.5)
fala("n6", 0.3)                                   # "Hoje de manhã..."
fx("porta", tom(120, 60, 0.25) * env_ad(int(0.25 * SR), 0.001, 0.07) * 1.2 + ruido(0.25, 200, 5000, 0.001, 0.05) * 0.7, cur - 0.25, 0.9)
T["trono"] = round(cur - 0.25, 2)
fx("pum0", pum(0.4, 110, 0.8), cur, 0.8); cur += 0.45
fx("splash", tom(600, 150, 0.25) * env_ad(int(0.25 * SR), 0.002, 0.06) + ruido(0.25, 300, 4000, 0.002, 0.07) * 0.5, cur, 0.8); cur += 0.5
fx("olha", apito(False, 0.5), cur, 0.4); cur += 0.45
fx("boom2", boom(), cur - 0.05, 0.9)
fala("k1", 0.1, 1.0)                              # "Socorro! Tá vermelho!"
fx("dun", dun_dun_duun(), cur, 0.8); cur += 1.15
fala("s3", 0.25)                                  # "Calma, é só a beterraaaba!" (coral)
fala("n7", 0.2)                                   # bile
fala("n8", 0.2)                                   # água, fibra, bactérias
fala("n9", 0.1)                                   # cheiro
fx("pum1", pum(0.9, 85, 1.2), cur, 1.0); cur += 0.85
fala("m2", 0.25, 1.0)                             # gnomo: "Eita, que fedô!"
fala("n10", 0.2)                                  # tabela de 7 tipos
fala("s4", 0.25)                                  # "Do tipo pedrinha... ao tipo sopinhaaa!" (coral)
fala("n11", 0.25)                                 # moral
fala("s5", 0.3)                                   # "Vombaaate!" (coral)
fx("plim", plim(), cur - 0.2, 0.6)
DUR = round(cur + 1.3, 2); T["fim"] = DUR
N = int(DUR * SR)
voz = np.zeros(N); sfx = np.zeros(N)
for t0, x, g, pista in eventos:
    i = int(t0 * SR); m = min(len(x), N - i); (voz if pista == "voz" else sfx)[i:i + m] += x[:m] * g


for nome in ("s1", "s2", "s3", "s4", "s5"):
    a0, b2 = T[nome]; pre = 0.35
    x = batida(b2 - a0 + pre)
    i = int((a0 - pre) * SR); i0 = max(0, i); x = x[i0 - i:]; m = min(len(x), N - i0); sfx[i0:i0 + m] += x[:m] * 0.42

def trilha(N, bpm=112):
    b = 60 / bpm; y = np.zeros(N + SR)
    def poe(x, t, g=1.0):
        i = int(t * SR); m = min(len(x), len(y) - i)
        if m > 0: y[i:i + m] += x[:m] * g
    def marimba(f, d=0.35):
        n = int(d * SR); t = np.arange(n) / SR
        return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 3.93 * t) * np.exp(-t * 30)) * np.exp(-t * 9)
    acordes = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]
    raiz = [65.4, 55.0, 43.65, 49.0]
    mel = [0, 2, 1, 2, 0, None, 2, 1]
    k = 0; t0 = 0.0
    while t0 < N / SR:
        c = (k // 8) % 4; a = acordes[c]; p = k % 8
        if p % 2 == 0: poe(kick() * 0.7, t0)
        if p in (2, 6): poe(chimbal(True), t0, 0.5)
        poe(chimbal(), t0 + b / 4, 0.25); poe(chimbal(), t0 + 3 * b / 4, 0.18)
        if p in (0, 3, 4, 6): poe(baixo(raiz[c] * (2 if p == 3 else 1), b * 0.7), t0, 0.8)
        nota = mel[(k + c) % 8]
        if nota is not None: poe(marimba(a[nota] * 2), t0, 0.32)
        if p in (1, 5): poe(marimba(a[(p // 2) % 3] * 2, 0.2), t0 + b / 2, 0.22)
        k += 1; t0 += b / 2
    return y[:N]
m = trilha(N)
tt = np.arange(N) / SR
def janela(a, b, r=0.25): return np.clip(np.minimum((tt - a) / r, (b - tt) / r), 0, 1)
musica = m * (1 - 0.85 * janela(T["dun"], T["s3"][0], 0.05))      # quase some no tun-tun-tuuun
for nome in ("s1", "s2", "s3", "s4", "s5"): musica *= 1 - 0.85 * janela(T[nome][0] - 0.35, T[nome][1] + 0.4, 0.08)   # no canto só a batidinha
# whoosh nos cortes rápidos (o vídeo também borra a imagem nesses instantes)
def whoosh():
    d = 0.32; n = int(d * SR); x = rng.standard_normal(n); t = np.arange(n) / SR
    y = np.zeros(n); fc = np.geomspace(500, 3500, n)
    for j in range(0, n, 441): y[j:j + 441] = hp(lp(x[j:j + 441], fc[j]), fc[j] * 0.4)
    return y * np.sin(np.pi * t / d) ** 2 * 0.6
CORTES = [T[k][0] for k in ("n1", "n2", "n3", "en", "n4b", "n5", "n7", "n8", "n9", "n10", "n11")] + [T["trono"], T["cubos"]]
T["cortes"] = sorted(round(c, 2) for c in CORTES)
for c in T["cortes"]:
    i = int(max(0, c - 0.16) * SR); w = whoosh(); sfx[i:i + len(w)] += w[:max(0, N - i)] * 0.5
env = np.sqrt(np.convolve(voz ** 2, np.ones(2205) / 2205, "same"))
duck = np.convolve(1 - 0.5 * np.clip(env / 0.05, 0, 1), np.ones(4410) / 4410, "same")
musica *= duck * 0.4
amb = lp(rng.standard_normal(N), 400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * tt)) * 0.05
for k in range(int(DUR / 1.7)):
    t0 = 1.0 + k * 1.7 + rng.random() * 0.8; i = int(t0 * SR)
    for j in range(rng.integers(2, 5)):
        d = 0.07; f0 = 2600 + rng.random() * 1500; ch = tom(f0, f0 * 1.4, d) * np.hanning(int(d * SR)) * 0.05
        a = i + int(j * 0.11 * SR); m = min(len(ch), N - a)
        if m > 0: amb[a:a + m] += ch[:m]
mosca = np.sin(2 * np.pi * (180 + 25 * np.sin(2 * np.pi * 3.3 * tt)) * tt) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.7 * tt)) * 0.02
amb += mosca * janela(T["trono"], T["s3"][0], 0.2)
amb *= 1 - janela(T["n4b"][0], T["n5"][0], 0.2) - janela(T["n7"][0], T["n9"][1], 0.2)   # dentro do intestino não tem passarinho
mix = voz + musica + sfx + amb
fo = int(0.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix = mix / np.abs(mix).max() * 0.95
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
fps = 30; e = np.array([np.sqrt((voz[int(i * SR / fps):int((i + 1) * SR / fps)] ** 2).mean()) for i in range(int(DUR * fps))])
e = np.clip(e / (np.percentile(e[e > 0.01], 90) + 1e-9), 0, 1)
import os; os.makedirs("cena", exist_ok=True)
open("cena/dados.js", "w").write(f"export const ENV = {json.dumps([round(float(v), 2) for v in e])};\nexport const T = {json.dumps(T)};\n")
print(json.dumps(T)); print("duração", DUR)
