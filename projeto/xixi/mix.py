"""Mixagem do vídeo do XIXI (Ciência Emo): narração Fish (sem ElevenLabs), 4 partes cantadas com autotune+coral\ne batidinha que para no fim de cada frase, efeitos de meme feitos por código, trilha dreamcore.\n  python3 canto.py && python3 mix.py   -> audio.wav + cena/dados.js\n"""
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



# ---------------- sons novos do vídeo do XIXI ----------------
def radio_leve(x):
    """rádio AM LEVE (dá pra entender tudo): faixa 300–3600 Hz, saturação suave, chiadinho, sintonia no começo"""
    y = hp(lp(x, 3600), 300); y = y / (np.abs(y).max() + 1e-9)
    y = np.tanh(y * 1.8) / np.tanh(1.8)
    y = 0.8 * y + 0.2 * x / (np.abs(x).max() + 1e-9)
    n = len(y); r = np.random.default_rng(11)
    y = y + hp(r.standard_normal(n), 3000) * 0.018 + 0.012 * np.sin(2 * np.pi * 60 * np.arange(n) / SR)
    k = int(0.3 * SR); est = hp(r.standard_normal(k), 900) * 0.3 * np.linspace(1, 0.1, k)
    return np.concatenate([est, y]) * 0.9
def xixi(d=1.5):   # jato de xixi no mictório: ruído "molhado" com borbulhas
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    agua = hp(lp(x, 4200), 700) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t + np.sin(2 * np.pi * 2.3 * t)))
    bolha = np.zeros(n)
    for i in range(int(d * 14)):
        j = int(rng.random() * (n - 3000)); f = 500 + rng.random() * 700; bb = tom(f, f * 1.6, 0.05) * env_ad(int(0.05 * SR), 0.002, 0.015); bolha[j:j + len(bb)] += bb * 0.35
    e = np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.25, 0, 1)
    return (agua * 0.45 + bolha) * e
def brrr(d=0.9):   # arrepio: "brrrr" grave tremido
    n = int(d * SR); t = np.arange(n) / SR
    x = (tom(150, 120, d, "saw") * 0.5 + lp(rng.standard_normal(n), 900) * 0.6) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t)))
    return lp(x, 1500) * np.sin(np.pi * t / d) ** 0.5 * 0.7
def ziper(): d = 0.35; n = int(d * SR); t = np.arange(n) / SR; return hp(rng.standard_normal(n), 2500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 70 * t))) * np.hanning(n) * 0.5
def buzina():
    d = 0.9; n = int(d * SR); x = (tom(233, 233, d, "saw") + tom(294, 294, d, "saw")) * 0.5; x = lp(x, 2200)
    return reverb(x * np.clip(np.arange(n) / SR / 0.02, 0, 1) * np.clip((d - np.arange(n) / SR) / 0.1, 0, 1) * 0.5, 1.2, 0.3)
def porta(): d = 0.5; n = int(d * SR); return (tom(90, 50, d) * env_ad(n, 0.002, 0.12) + ruido(d, 200, 3000, 0.001, 0.06) * 0.8) * 0.9
def choque(d=1.0):   # curto-circuito: zap elétrico com estalos
    n = int(d * SR); t = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * (120 + 40 * np.sin(2 * np.pi * 7 * t)) * t)) * 0.3
    est = np.zeros(n); p = rng.integers(0, n, int(d * 60)); est[p] = rng.standard_normal(len(p)); est = hp(est, 1500) * 2
    return np.tanh((hp(x, 200) + est + hp(rng.standard_normal(n), 3000) * 0.3 * (np.sin(2 * np.pi * 13 * t) > 0)) * 1.5) * env_ad(n, 0.002, d * 0.6) * 0.7
def respingo(): d = 0.4; n = int(d * SR); return hp(lp(rng.standard_normal(n), 5000), 900) * env_ad(n, 0.002, 0.08) * 0.8
def tlec(): d = 0.08; n = int(d * SR); return hp(rng.standard_normal(n), 2000) * env_ad(n, 0.001, 0.01) * 0.5
def tremor(d=1.2):   # dentes batendo
    n = int(d * SR); out = np.zeros(n)
    for i in range(int(d * 16)):
        j = int(i / 16 * SR); c = hp(rng.standard_normal(400), 3000) * np.exp(-np.arange(400) / 50) * 0.5; out[j:j + 400] += c[:max(0, min(400, n - j))]
    return out

# ---------------- linha do tempo do vídeo do XIXI (sequencial) ----------------
NARR = ["n1", "n2", "n3", "n4", "n5", "n6", "n7", "n8", "n9"]
VOZ = {}
for k in NARR: VOZ[k] = apara(le_mp3(f"voz/{k}.mp3", 1.35))       # narrador rápido (vídeo dinâmico)
for k in ("r1", "r2"):
    x, d = apara(le_mp3(f"voz/{k}.mp3", 1.3)); VOZ[k] = (radio_leve(x), d + 0.3)   # rádio LEVE do posto
VOZ["k1"] = apara(le_mp3("voz/k1.mp3", 1.1)); VOZ["m2"] = apara(le_mp3("voz/m2.mp3", 1.05))
for k in ("s1", "s2", "s3", "s4"): VOZ[k] = apara(le(f"voz/{k}_fx.wav"))
import subprocess as _sp
_sp.run(["ffmpeg", "-v", "error", "-y", "-i", "../chiclete/voz/m1.mp3", "-af", "asetrate=44100*1.45,aresample=44100,atempo=0.78", "-ac", "1", "-ar", str(SR), "/tmp/_m1.wav"], check=True)
VOZ["m1"] = apara(le("/tmp/_m1.wav"))  # o mictório: "É o quê?!" FININHO

T = {}; eventos = []
def fala(k, gap=0.15, g=0.9):
    global cur
    x, d = VOZ[k]; T[k] = [round(cur, 2), round(cur + d, 2)]; eventos.append((cur, x, g, "voz")); cur += d + gap
def fx(nome, x, t, g=1.0): T.setdefault(nome, round(t, 2)); eventos.append((t, x, g, "sfx"))
def trovao(d=2.2):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    estalo = hp(x, 1500) * np.exp(-t / 0.05) * 0.5
    ronco = lp(x, 160) * (np.exp(-t / 0.7) * (1 + 0.6 * np.sin(2 * np.pi * 3 * t) * np.exp(-t / 0.5))) * 3
    return reverb(np.tanh((estalo + ronco) * 1.5) * 0.8, 1.5, 0.35)
def fiu(): d = 0.35; return tom(900, 2600, d) * np.hanning(int(d * SR)) * 0.35
def nhac(): return ruido(0.08, 800, 6000, 0.002, 0.03) * 0.6

# GANCHO: banheiro do posto, luz piscando, xixi... BRRRR!
fx("tlec0", tlec(), 0.05, 0.8); fx("xixi0", xixi(1.3), 0.1, 0.8); fx("brrr0", brrr(0.8), 0.45, 1.0); fx("dente0", tremor(0.7), 0.5, 0.6)
cur = 0.85
fala("s1", 0.2)                                   # "Você já tremeu... fazendo xixiii?" (coral)
fx("dun0", boom(), cur - 0.1, 0.5)
fala("n1", 0.15)                                  # "Não mente..."
fx("boom", trovao(), cur, 0.38); fx("fiu", fiu(), cur + 0.05, 0.5); cur += 0.15
fala("m1", 0.25, 1.0)                             # mictório: "É o quê?!"  (antes dos 10 s)
fala("r1", 0.1, 0.95)                             # rádio do posto: plantão!
fx("buzina", buzina(), cur, 0.7); cur += 0.25
fala("n2", 0.15)                                  # Seu Valdomiro, estrada, café, bexiga
fala("n3", 0.1)                                   # correu pro banheiro... o alívio
fx("porta", porta(), T["n3"][0] + 0.45 * (T["n3"][1] - T["n3"][0]), 0.8)
fx("ziper", ziper(), T["n3"][0] + 0.62 * (T["n3"][1] - T["n3"][0]), 0.7)
fx("xixi1", xixi(3.2), T["n3"][1] - 0.6, 0.85)
cur += 0.2
fala("k1", 0.2, 1.0)                              # Valdomiro: "Aaai, que alívio... brrrr!"
fx("brrr1", brrr(1.0), T["k1"][1] - 0.7, 1.0); fx("dente1", tremor(1.0), T["k1"][1] - 0.6, 0.6)
fala("n4", 0.25)                                  # nome científico
fala("s2", 0.25)                                  # "Arrepio do xixiii!" (coral)
fala("n5", 0.25)                                  # a ciência não tem certeza
_n5a = T["n5"][0] + 0.55 * (T["n5"][1] - T["n5"][0])   # o doutor toma a pílula e ENCOLHE
fx("glup", nhac(), _n5a, 0.7); fx("encolhe", tom(2400, 300, 0.45) * np.hanning(int(0.45 * SR)) * 0.4, _n5a + 0.35, 0.8); fx("plimE", plim(), _n5a + 0.75, 0.6)
cur = max(cur, _n5a + 1.1)
fala("n6", 0.1)                                   # modo relaxado / bexiga esvazia / modo alerta
fx("alerta", apito(True, 0.5), T["n6"][1] - 0.9, 0.5)
fala("n7", 0.2)                                   # sinais se trombam nos nervos
fx("zap", choque(1.4), cur - 0.05, 0.75)
fala("s3", 0.3)                                   # "Curto-circuitooo!" (coral)
fala("n8", 0.2)                                   # 37 graus, calor fora
fala("r2", 0.15, 0.95)                            # rádio: previsão do tempo, bunda congelada
fx("dente2", tremor(1.4), T["r2"][1] - 1.8, 0.55)
fala("n9", 0.1)                                   # moral... lado errado
fx("respingo", respingo(), cur - 0.25, 0.9); cur += 0.3
fala("m2", 0.25, 1.0)                             # mictório: "Ô, lava a mão, porco!"
fala("s4", 0.3)                                   # "Treme, treme, Valdomirooo!" (coral)
fx("plim", plim(), cur - 0.2, 0.6)
DUR = round(cur + 1.3, 2); T["fim"] = DUR
N = int(DUR * SR)
voz = np.zeros(N); sfx = np.zeros(N)
for t0, x, g, pista in eventos:
    i = int(t0 * SR); m = min(len(x), N - i); (voz if pista == "voz" else sfx)[i:i + m] += x[:m] * g


for nome in ("s1", "s2", "s3", "s4"):
    a0, b2 = T[nome]; pre = 0.35
    x = batida(b2 - a0 + pre)
    i = int((a0 - pre) * SR); i0 = max(0, i); x = x[i0 - i:]; m = min(len(x), N - i0); sfx[i0:i0 + m] += x[:m] * 0.42

import subprocess as _sp2
_sp2.run(["python3", "musica_nost.py", "/tmp/_mus.wav", str(DUR + 1)], check=True)
m = le("/tmp/_mus.wav")[:N]; m = np.concatenate([m, np.zeros(N - len(m))]) * 2.2   # trilha NOSTÁLGICA (pad de fita, coral, caixinha de música)
tt = np.arange(N) / SR
def janela(a, b, r=0.25): return np.clip(np.minimum((tt - a) / r, (b - tt) / r), 0, 1)
musica = m * (1 - 0.8 * janela(T["xixi1"], T["k1"][1], 0.1))        # silêncio no alívio (só o xixi)
for nome in ("s1", "s2", "s3", "s4"): musica *= 1 - 0.85 * janela(T[nome][0] - 0.35, T[nome][1] + 0.4, 0.08)   # no canto só a batidinha
# whoosh nos cortes rápidos (o vídeo também borra a imagem nesses instantes)
def whoosh():
    d = 0.32; n = int(d * SR); x = rng.standard_normal(n); t = np.arange(n) / SR
    y = np.zeros(n); fc = np.geomspace(500, 3500, n)
    for j in range(0, n, 441): y[j:j + 441] = hp(lp(x[j:j + 441], fc[j]), fc[j] * 0.4)
    return y * np.sin(np.pi * t / d) ** 2 * 0.6
CORTES = [T[k][0] for k in ("n1", "r1", "n2", "n3", "n4", "n5", "n6", "n7", "n8", "r2", "n9", "m1", "m2", "k1")]
T["cortes"] = sorted(round(c, 2) for c in CORTES)
for c in T["cortes"]:
    i = int(max(0, c - 0.16) * SR); w = whoosh(); sfx[i:i + len(w)] += w[:max(0, N - i)] * 0.5
env = np.sqrt(np.convolve(voz ** 2, np.ones(2205) / 2205, "same"))
duck = np.convolve(1 - 0.5 * np.clip(env / 0.05, 0, 1), np.ones(4410) / 4410, "same")
musica *= duck * 0.4
# banheiro de posto: zumbido de lâmpada fluorescente + estrada lá fora
amb = (np.sin(2 * np.pi * 120 * tt) * 0.012 + np.sin(2 * np.pi * 240 * tt) * 0.006 + hp(rng.standard_normal(N), 4000) * 0.006)
amb += lp(rng.standard_normal(N), 250) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * tt)) * 0.03
for k in range(int(DUR * 0.4)):   # lâmpada dando "tlec"
    i = int(rng.random() * (N - 5000)); c = tlec(); amb[i:i + len(c)] += c * 0.3
for k in range(int(DUR * 2)):     # pinga-pinga da torneira
    i = int((k * 0.5 + 0.13) * SR); c = tom(1400, 700, 0.06) * env_ad(int(0.06 * SR), 0.002, 0.02) * 0.05; amb[i:i + len(c)] += c[:max(0, N - i)]
amb *= 1 - janela(T["n6"][0] - 0.2, T["s3"][1] + 0.3, 0.2)   # dentro da bexiga: só os sons de dentro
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
