"""Mixagem do vídeo MANGA COM LEITE MATA? (Ciência Emo): vozes Fish (sem ElevenLabs), partes cantadas com autotune+coral
(canto.py) e batidinha que COMEÇA JUNTO com a voz e para quando a frase acaba, megafone 1x e telefone 1x (efeitos_extra.py),
efeitos de meme feitos por código, trilha nostálgica.
  python3 canto.py && python3 mix.py            -> audio.wav + cena/dados.js (tempos T + envelopes ENV/ENVQ da boca)
  python3 mix.py --previa                        -> só até o fim do n5 (carimbo MITO)
A linha do tempo para sozinha na primeira fala que ainda não tem arquivo em voz/ (dá pra mixar a prévia antes de gerar tudo).
"""
import json, wave, sys, os, numpy as np
TMP = "/tmp/claude-0/s/130717451166/scratchpad/vomito_"
os.makedirs(os.path.dirname(TMP), exist_ok=True)


SR = 44100
rng = np.random.default_rng(3)


def le(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    return x.reshape(-1, w.getnchannels()).mean(1) if w.getnchannels() > 1 else x


def le_mp3(p, tempo=1.0):
    import subprocess
    af = ["-af", f"atempo={tempo}"] if tempo != 1 else []
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, *af, "-ac", "1", "-ar", str(SR), TMP + "_m.wav"], check=True)
    return le(TMP + "_m.wav")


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





# ---------------- sons novos do vídeo da MANGA (todos sintetizados aqui) ----------------
def microfonia(d=0.45):   # apito de microfonia do megafone de quermesse
    n = int(d * SR); t = np.arange(n) / SR; f = 2650 + 40 * np.sin(2 * np.pi * 5 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return x * np.clip(t / d, 0, 1) ** 2 * np.clip((d - t) / 0.03, 0, 1) * 0.22
def cacarejo(n_=2):       # "cocó!" da galinha: pulsos nasais com o tom caindo
    out = []
    for i in range(n_):
        d = 0.13 if i < n_ - 1 else 0.3; n = int(d * SR); t = np.arange(n) / SR
        f = np.geomspace(780 if i < n_ - 1 else 980, 520, n); ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sign(np.sin(ph)) * 0.4 + np.sin(2 * ph) * 0.3 + hp(rng.standard_normal(n), 2000) * 0.15
        out.append(lp(x, 3500) * np.sin(np.pi * t / d) ** 0.6 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * t)))); out.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(out) * 0.5
def tututu(k=3):          # sinal de chamada do telefone fixo (425 Hz)
    b = np.sin(2 * np.pi * 425 * np.arange(int(0.22 * SR)) / SR) * 0.25; b *= np.clip(np.arange(len(b)) / 400, 0, 1) * np.clip((len(b) - np.arange(len(b))) / 400, 0, 1)
    return np.concatenate([np.concatenate([b, np.zeros(int(0.16 * SR))]) for _ in range(k)])
def violino_drama(d=1.3):  # cordas em trêmolo subindo (dramalhão de novela)
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f in (392, 466.2, 587.3):
        ff = f * (1 + 0.008 * np.sin(2 * np.pi * 6 * t)) * np.geomspace(1, 1.06, n); x += tom(1, 1, d, "saw") * 0 + (2 * ((np.cumsum(ff) / SR) % 1) - 1)
    x = lp(x, 2600) * (0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 9 * t)))
    return reverb(x * np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.3, 0, 1) * 0.22, 1.2, 0.3)
def acorde_epico(d=1.6):   # metais + bumbo: "+1000 de aura"
    x = metais(130.8, d) + metais(164.8, d) * 0.8 + metais(196, d) * 0.8 + metais(261.6, d) * 0.6
    n = len(x); k = kick(); x[:len(k)] += k * 1.5
    return reverb(x * 0.45, 1.6, 0.35)
def whoom(d=1.2):          # "NESTE VERÃO..." — varredura grave de trailer
    n = int(d * SR); t = np.arange(n) / SR
    x = tom(55, 38, d) * 0.9 + lp(rng.standard_normal(n), 220) * 0.6
    return reverb(np.tanh(x * 2) * env_ad(n, 0.25, 0.6) * 0.8, 1.8, 0.35)
def coracao(k=4, bpm=70):  # tum-tum
    b = 60 / bpm; out = np.zeros(int((k * b + 0.4) * SR))
    for i in range(k):
        for dt, g in ((0, 1.0), (0.18, 0.7)):
            j = int((i * b + dt) * SR); c = tom(70, 40, 0.18) * env_ad(int(0.18 * SR), 0.004, 0.05) * g; out[j:j + len(c)] += c
    return lp(out, 300) * 1.4
def carimbo():             # "TUM!" do carimbo MITO
    d = 0.5; n = int(d * SR); x = tom(120, 50, d) * env_ad(n, 0.001, 0.09) + lp(rng.standard_normal(n), 1200) * env_ad(n, 0.001, 0.03) * 0.8
    return reverb(np.tanh(x * 2.5) * 0.9, 0.6, 0.2)
def gole(): d = 0.25; n = int(d * SR); return tom(300, 120, d) * env_ad(n, 0.01, 0.06) * 0.5
def trovao(d=2.2):
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    estalo = hp(x, 1500) * np.exp(-t / 0.05) * 0.5
    ronco = lp(x, 160) * (np.exp(-t / 0.7) * (1 + 0.6 * np.sin(2 * np.pi * 3 * t) * np.exp(-t / 0.5))) * 3
    return reverb(np.tanh((estalo + ronco) * 1.5) * 0.8, 1.5, 0.35)
def fiu(): d = 0.35; return tom(900, 2600, d) * np.hanning(int(d * SR)) * 0.35
def passarinhos(d):        # bem-te-vi / sanhaço de fim de tarde (piados curtos)
    n = int(d * SR); out = np.zeros(n); r = np.random.default_rng(21)
    for i in range(int(d * 0.7)):
        j = int(r.random() * max(1, n - SR)); f = 2600 + r.random() * 1500
        for q in range(r.integers(2, 4)):
            c = tom(f, f * (1.3 if q % 2 else 0.8), 0.09) * np.hanning(int(0.09 * SR)) * 0.08; k = j + int(q * 0.12 * SR); out[k:k + len(c)] += c[:max(0, n - k)]
    return out
def whoosh():
    d = 0.32; n = int(d * SR); x = rng.standard_normal(n); t = np.arange(n) / SR
    y = np.zeros(n); fc = np.geomspace(500, 3500, n)
    for j in range(0, n, 441): y[j:j + 441] = hp(lp(x[j:j + 441], fc[j]), fc[j] * 0.4)
    return y * np.sin(np.pi * t / d) ** 2 * 0.6

def bip_perde():          # bip de jogo perdendo vida (descendo)
    out = []
    for f in (880, 660, 440):
        n = int(0.07 * SR); out.append(np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR)) * 0.18 * env_ad(n, 0.002, 0.05)); out.append(np.zeros(int(0.02 * SR)))
    return np.concatenate(out)
def level_up():            # "level up" 8-bit (arpejo subindo)
    out = []
    for f in (523, 659, 784, 1047, 1319):
        n = int(0.075 * SR); t = np.arange(n) / SR; out.append(((2 * ((f * t) % 1) - 1) * 0.5 + np.sign(np.sin(2 * np.pi * f * t)) * 0.5) * 0.17 * np.clip((n - np.arange(n)) / 300, 0, 1))
    n = int(0.3 * SR); f = 1568; out.append(np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR)) * 0.15 * env_ad(n, 0.002, 0.15))
    return np.concatenate(out)
def plaft():               # chinelo batendo no copo: estalo + tilintar de vidro
    d = 0.6; n = int(d * SR); t = np.arange(n) / SR
    est = hp(rng.standard_normal(n), 1500) * np.exp(-t / 0.02) * 0.9
    vidro = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.25) / (i + 1) for i, f in enumerate([2900, 4350, 5800])) * 0.25
    return (est + vidro) * 0.8
def fuuu(d=0.9):           # chinelo girando no ar em câmera lenta ("fuuu fuuu")
    n = int(d * SR); t = np.arange(n) / SR; x = rng.standard_normal(n)
    y = hp(lp(x, 1400), 300) * (0.3 + 0.7 * np.abs(np.sin(2 * np.pi * 3.2 * t))) 
    return y * np.hanning(n) * 0.5

# ---------------- vozes ----------------
sys.path.insert(0, "../equipe/vozes")
from efeitos_extra import EFEITOS
FALAS = {f["id"]: f for f in json.load(open("falas.json"))}
ALVO = 0.12                                     # todas as falas com o mesmo volume médio (a vó veio bem mais baixa)
def nivela(x, alvo=ALVO):
    fr = np.array([np.sqrt((x[j:j + 1323] ** 2).mean()) for j in range(0, len(x) - 1323, 1323)])   # RMS só das partes COM voz (pausas não contam)
    r = np.sqrt((fr[fr > fr.max() * 0.2] ** 2).mean()) + 1e-9; y = x * alvo / r; p = np.abs(y).max()
    return y * (0.95 / p) if p > 0.95 else y
TEMPO = {"PT": 1.28, "CLIENTE": 1.06, "CARIOCA": 1.04, "VALDO": 1.15, "NEIDE": 1.12, "CRIA": 1.27, "KEVIN": 1.24}
TEMPO_ID = {}
def golfada(d=0.9, forte=1.0):   # "BLURP" de vômito: gorgolejo grave (ruído com AM irregular) + tom caindo
    n = int(d * SR); t = np.arange(n) / SR
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (14 + 6 * np.sin(2 * np.pi * 3 * t)) * t))
    g = lp(hp(rng.standard_normal(n), 120), 900) * am * 0.6 + tom(220, 70, d, "saw") * 0.35
    return g * env_ad(n, 0.02, d * 0.5) * forte
def toque_flip(k=2):             # toque polifônico de celular de flip (2016)
    notas = [76, 79, 84, 79, 81, 77, 72, 74]; out = []
    for _ in range(k):
        for m in notas:
            d = 0.11; n = int(d * SR); f = 440 * 2 ** ((m - 69) / 12)
            out.append(np.sign(np.sin(2 * np.pi * f * np.arange(n) / SR)) * env_ad(n, 0.004, 0.05) * 0.18)
    return np.concatenate(out)
def efervescente(d=1.6):         # chiado de bicarbonato (estalinhos)
    n = int(d * SR); x = hp(rng.standard_normal(n), 3000) * 0.05
    for _ in range(int(d * 60)):
        i = rng.integers(0, n - 300); x[i:i + 300] += rng.standard_normal(300) * np.exp(-np.arange(300) / 40) * 0.4
    return x * np.hanning(n)
def relogio(d=2.0):              # tique-taque acelerando (time-lapse)
    x = np.zeros(int(d * SR)); t = 0.0; p = 0.35
    while t < d - 0.05:
        i = int(t * SR); c = rng.standard_normal(400) * np.exp(-np.arange(400) / 50) * 0.5; m = min(400, len(x) - i); x[i:i + m] += c[:m]; t += p; p = max(0.05, p * 0.85)
    return x
def ondas(d):                    # mar
    n = int(d * SR); t = np.arange(n) / SR
    return lp(rng.standard_normal(n), 700) * (0.4 + 0.6 * np.clip(np.sin(2 * np.pi * t / 4.2), 0, 1) ** 2) * 0.05
def drone_espaco(d):             # zumbido do espaço
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t + np.sin(t))) * 0.012
def grito_nojo(x, dur=0.98):     # [Thiago] no lugar do "É o quê?!": "uuuuAAAAi" grave que sobe, desafina e quebra em bode (nojo/dor de barriga)
    import pyworld as pw
    x = np.ascontiguousarray(x[int(0.05 * SR):int(0.62 * SR)]); f0, t = pw.harvest(x, SR, frame_period=5.0); sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    n = int(dur / 0.005); u = np.arange(n) / n; tt_ = u * dur
    src = np.interp(u, [0, 0.22, 0.86, 1], [2, 30, 84, len(f0) - 3]); i = src.astype(int)
    alvo = np.interp(u, [0, 0.18, 0.42, 0.56, 0.58, 0.80, 0.82, 1.0], [112, 135, 255, 330, 505, 560, 390, 210])
    trem = np.clip((u - 0.5) / 0.12, 0, 1); alvo = alvo * (1 + 0.055 * trem * np.sin(2 * np.pi * 9.5 * tt_)) * (1 + 0.012 * np.sin(2 * np.pi * 23 * tt_))
    k = 1.06; S = sp[i]; j = np.arange(S.shape[1]); S = np.array([np.interp(j / k, j, r) for r in S]); A = np.clip(ap[i] + 0.10 * trem[:, None], 0, 1)
    y = pw.synthesize(np.ascontiguousarray(alvo), np.ascontiguousarray(S), np.ascontiguousarray(A), SR, 5.0); m = len(y); v = np.arange(m) / m
    e = np.sqrt(np.convolve(y ** 2, np.ones(2646) / 2646, "same")) + 1e-3; y = y / e                       # volume parelho
    y *= np.interp(v, [0, 0.05, 0.3, 0.6, 0.88, 1], [0, 0.45, 0.8, 1, 0.9, 0]) * (1 - 0.35 * np.interp(v, u, trem) * (0.5 + 0.5 * np.sin(2 * np.pi * 9.5 * v * dur)))
    return np.tanh(y / np.abs(y).max() * 1.6) * 0.8
def ronco_barriga(d=1.5):        # barriga de gigante: graves borbulhando
    n = int(d * SR); t = np.arange(n) / SR; f = 46 + 16 * np.sin(2 * np.pi * 1.7 * t) + 9 * np.sin(2 * np.pi * 5.3 * t + 1); x = np.tanh(np.sin(2 * np.pi * np.cumsum(f) / SR) * 2.2)
    x = x * (0.45 + 0.55 * np.abs(np.sin(2 * np.pi * (3.1 + 1.4 * np.sin(2 * np.pi * 0.8 * t)) * t))) + lp(rng.standard_normal(n), 260) * 0.7
    return reverb(x * np.clip(t / 0.03, 0, 1) * np.clip((d - t) / 0.4, 0, 1) * 0.7, 1.4, 0.35)
def estrondo(d=1.6):             # coluna de vômito batendo no mar
    n = int(d * SR); t = np.arange(n) / SR; x = tom(95, 30, d) * env_ad(n, 0.004, 0.5) * 1.2 + lp(rng.standard_normal(n), 900) * env_ad(n, 0.02, 0.55) * 0.9 + hp(lp(rng.standard_normal(n), 5000), 1200) * env_ad(n, 0.08, 0.5) * 0.25
    return reverb(np.tanh(x * 1.8) * 0.9, 1.4, 0.3)
def jorro(d=2.8):                # vômito contínuo (um só), sem pulsos separados
    n = int(d * SR); t = np.arange(n) / SR; g = lp(hp(rng.standard_normal(n), 150), 1100) * (0.65 + 0.35 * np.sin(2 * np.pi * 11 * t + 3 * np.sin(2 * np.pi * 2.3 * t)))
    return g * np.clip(t / 0.08, 0, 1) * np.clip((d - t) / 0.3, 0, 1) * 0.6
def agudo(k):   # a cliente: mesma voz da vó, mais aguda e rápida
    _s0.run(["ffmpeg", "-v", "error", "-y", "-i", f"voz/{k}.mp3", "-af", f"aresample={SR},asetrate={int(SR * 1.13)},aresample={SR},atempo=1.12", "-ac", "1", "-ar", str(SR), TMP + "_c.wav"], check=True); return le(TMP + "_c.wav")
import subprocess as _s0
def voz(k):
    if k == "g1":
        y = nivela(grito_nojo(le_mp3("voz/g1.mp3")), ALVO * 1.15); return y, len(y) / SR
    f = FALAS.get(k)
    if f["tipo"] == "cantado":
        if not os.path.exists(f"voz/{k}_fx.wav"): return None
        x, d = apara(le(f"voz/{k}_fx.wav")); return nivela(x, 0.105), d
    if not os.path.exists(f"voz/{k}.mp3"): return None
    x, d = apara(le_mp3(f"voz/{k}.mp3", TEMPO_ID.get(k, TEMPO[f["voz"]]))); x = nivela(x)
    if k[0] == "j": y = nivela(EFEITOS["desenho"](x), ALVO * 1.1); return y, len(y) / SR
    if f["tipo"] == "telefone":
        y = EFEITOS["telefone"](x); y = nivela(y, ALVO * 1.1); return y, d + 0.1
    return x, d
import subprocess as _sp

T = {}; eventos = []; PARA = False; CLIPES = {}
def fala(k, gap=0.15, g=0.9):
    global cur, PARA
    if PARA: return False
    v = voz(k)
    if v is None: PARA = True; print("parou antes de", k, "(sem voz/" + k + ")"); return False
    x, d = v; T[k] = [round(cur, 2), round(cur + d, 2)]; eventos.append((cur, x, g, "voz")); CLIPES[k] = (cur, x); cur += d + gap; return True
def pal(k, w):   # instante aproximado da palavra w na fala k (sílabas ponderadas, descontando as pausas)
    import re as _r
    a, b = T[k]; x = CLIPES[k][1][:int((b - a) * SR)]; ws = FALAS[k]["texto"].split(); fr = np.array([np.sqrt((x[j:j + 441] ** 2).mean()) for j in range(0, len(x) - 441, 441)])
    on = fr > fr.max() * .08; ac = np.cumsum(on) / on.sum(); p = np.array([max(1, len(_r.findall(r"[aeiouáéíóúâêôãõy]+", q.lower()))) for q in ws], float)
    i = next(i for i, q in enumerate(ws) if q.startswith(w)); return a + np.searchsorted(ac, p[:i].sum() / p.sum()) * .01
def fx(nome, x, t, g=1.0):
    if PARA: return
    T.setdefault(nome, round(float(t), 2)); eventos.append((t, x, g, "sfx"))
PREVIA = "--previa" in sys.argv

cur = 0.0
def multidao(d, f0=170):         # coro de "eeei" de estadio
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for _ in range(26):
        f = f0 * rng.uniform(.8, 1.7) * (1 + .02 * np.sin(2 * np.pi * rng.uniform(3, 7) * t + rng.uniform(0, 6))); x += np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR + rng.uniform(0, 6)))
    x = lp(hp(x, 350), 1500) + lp(rng.standard_normal(n), 1200) * 2; return x / np.abs(x).max() * np.hanning(n) ** .5 * .5
def respira(d=1.6): n = int(d * SR); return hp(lp(rng.standard_normal(n), 2600), 500) * np.linspace(0, 1, n) ** 2 * np.clip((n - np.arange(n)) / 2000, 0, 1) * .6
def abre(): d = .28; n = int(d * SR); return (hp(lp(rng.standard_normal(n), 3500), 300) * np.exp(-np.arange(n) / SR * 16) + tom(130, 420, d) * .5 * np.exp(-np.arange(n) / SR * 12)) * .7
def moto(d=1.9):
    n = int(d * SR); t = np.arange(n) / SR; f = np.interp(t, [0, .5, .62, 1.1, 1.22, d], [70, 210, 130, 260, 170, 90]); ph = np.cumsum(f) / SR
    x = np.tanh(3 * (2 * (ph % 1) - 1)) + .6 * np.sign(np.sin(2 * np.pi * ph * .5)); return lp(x + .3 * rng.standard_normal(n), 1800) * np.clip(np.minimum(t / .15, (d - t) / .4), 0, 1) * .45
def maquina(d=1.4): n = int(d * SR); t = np.arange(n) / SR; return lp(np.sign(np.sin(2 * np.pi * 118 * t)) + .3 * rng.standard_normal(n), 2600) * np.clip(np.minimum(t / .05, (d - t) / .2), 0, 1) * .3
def chuva(d): n = int(d * SR); return hp(lp(rng.standard_normal(n), 6000), 900) * np.clip(np.minimum(np.arange(n) / SR / .3, (n - np.arange(n)) / SR / .5), 0, 1) * .3
BT_ = 60 / 130
def buz(f=415, d=.3): n = int(d * SR); t = np.arange(n) / SR; return lp(np.sign(np.sin(2 * np.pi * f * t)) + .8 * np.sign(np.sin(2 * np.pi * f * 1.26 * t)), 2800) * np.clip(np.minimum(t / .01, (d - t) / .03), 0, 1) * .3
def buzinas(d, k=14):
    y = np.zeros(int((d + .5) * SR))
    for _ in range(k):
        f = rng.choice([349, 392, 415, 440, 494, 523]); i = int(rng.random() * d * SR)
        for q in range(int(rng.integers(1, 4))): b = buz(f, .11); p = i + int(q * .15 * SR); y[p:p + len(b)] += b[:max(0, len(y) - p)] * rng.uniform(.3, .8)
    return y
def frita(d=1.4): n = int(d * SR); return (hp(rng.standard_normal(n), 3500) * (.35 + .65 * (rng.random(n // 200 + 1) > .5).repeat(200)[:n])) * np.clip(np.minimum(np.arange(n) / 800, (n - np.arange(n)) / SR / .5), 0, 1) * .3
def vidro(d=.9): n = int(d * SR); t = np.arange(n) / SR; return hp(rng.standard_normal(n), 3000) * np.exp(-t / .05) * .8 + sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t / r) for f, r in ((3100, .2), (4270, .15), (5210, .25), (6100, .12))) * .18
def pedra(): d = .3; n = int(d * SR); return tom(260, 110, d) * env_ad(n, .001, .04) + lp(rng.standard_normal(n), 2500) * env_ad(n, .001, .03) * .8
def capi(): d = .5; n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(1500 + 700 * np.sin(np.pi * t / d)) / SR) * np.hanning(n) * .35
def batida_(): return np.concatenate([tom(300, 60, .3) * env_ad(int(.3 * SR), .002, .1)]) * 1.2
def canta_(k, g=.12):
    global cur
    cur = np.ceil(cur / BT_) * BT_; fala(k, g); fx("b_" + k, boom(), T[k][0], .3)
def motor(d, ini=95, fim=95, sobe=None):   # motor contínuo de moto pequena, com marcha lenta tremida
    n = int(d * SR); t = np.arange(n) / SR; f = np.geomspace(ini, fim, n) if sobe is None else np.interp(t, *sobe); f = f * (1 + .02 * np.sin(2 * np.pi * 3.3 * t) + .015 * np.sin(2 * np.pi * 7.1 * t)); ph = np.cumsum(f) / SR
    x = np.tanh(3 * (2 * (ph % 1) - 1)) + .7 * np.sign(np.sin(np.pi * ph)) + .35 * rng.standard_normal(n); return lp(x, 1100) * np.clip(np.minimum(t / .12, (d - t) / .2), 0, 1) * .32
def marca(k): T[k] = round(cur, 2)
# diário em POV: ele vive e reage; entre uma fala e outra a cena respira (motor, rua, mar)
fx("buz0", buzinas(3.6, 20), 0, .5); [fx("pi%d" % q, pedra(), .25 + q * .42, .6) for q in range(8)]; fx("vi0", vidro(), 2.9, .5); cur = .55; fala("n1", 1.15, 1.0); marca("manha")
fx("m1", motor(3.9, sobe=([0, .5, 1.6, 1.75, 3.9], [70, 120, 210, 150, 190])), cur - .1, .8); cur += .75; fala("n2", .2); fx("estoura", vidro(), cur - .05, .7); cur += .75
marca("senta"); cur += .5; fx("frita", frita(1.8), cur - .1, .8); fala("n3", .15); marca("ovo"); cur += .35; canta_("s1"); cur += .15
marca("gel"); fx("m2", motor(9.5, sobe=([0, 1, 3, 3.2, 9.5], [90, 150, 200, 150, 175])), cur - .1, .7); cur += .45; fala("n4", .3); marca("abre"); cur += .3; fala("x1", .1, 1.0); fx("porta", batida_(), cur - .1, .8); cur += .35; fala("n5", .4)
marca("capiv"); cur += .75; fala("n6", .15); fx("capi", capi(), cur, .7); cur += 1.0; fx("capi2", capi(), cur - .15, .6); fala("n7", .4)
marca("sobe"); cur += .4; fala("n8", .75); fala("p1", .2, 1.0); fala("n9", .1); marca("acel"); fx("m3", motor(1.75, sobe=([0, .4, .5, 1.0, 1.1, 1.75], [90, 230, 150, 270, 190, 330])), cur - .1, 1.0); cur += .95; fala("n10", .0)
fx("lomba", batida_(), T["n10"][0] + .75, 1.0); cur = max(cur, T["lomba"] + .55); fx("pum", pum(1.25, 80, 1.2), cur, 1.0); cur += 1.65; fala("p2", .35, 1.0); marca("coco"); cur += .45; fala("n11", .5)
marca("entrega"); cur += .35; fala("n12", .1); fala("c1", .1, 1.0); fala("n13", .0); fx("bate", carimbo(), cur - .16, 1.0); cur += 1.05; fala("n14", .5)
marca("audio"); cur += .2; fala("n15", .1); fx("buz1", buzinas(4.6, 30), cur, .45); canta_("s2")
marca("pedras"); [fx("ped%d" % q, pedra(), cur + .1 + q * .33, .7) for q in range(15)]; cur += .35; fala("n16", .3); fx("vid", vidro(), pal("n16", "janela") - .25, .8); T["caixa"] = round(pal("n16", "caixa") - .15, 2); fx("vid2", vidro(), T["caixa"] + .5, .4)
marca("paz"); cur += .15; fala("c2", .35, 1.0); marca("fone2"); fala("n17", .15); fx("para", arranhao(), pal("n17", "deu") + .35, .45); marca("vizinha"); cur += .2; fala("n18", .1); fx("gri", grilos(1.3), cur, .9); cur += 1.35
marca("volta_p"); fala("p3", .15, 1.0); fala("n19", .0, 1.0); fx("moto3", motor(3.4, sobe=([0, .5, .6, 1.3, 1.4, 3.4], [90, 260, 170, 280, 200, 240])), cur - .05, .9); cur += 1.0; fala("n20", .75)
DUR = round(cur + 0.12, 2); T["fim"] = DUR       # termina seco no fim do refrão (emenda no começo: loop)
N = int(DUR * SR)
vozp = np.zeros(N); sfx = np.zeros(N)
for t0, x, g, pista in eventos:
    i = int(t0 * SR); m = max(0, min(len(x), N - i)); (vozp if pista == "voz" else sfx)[i:i + m] += x[:m] * g
CANTOS = [k for k in ("s1", "s2", "s3", "s4") if k in T]

_sp.run(["python3", "musica_mar.py", TMP + "mus.wav", str(DUR + 1)], check=True)
m = le(TMP + "mus.wav")[:N]; m = np.concatenate([m, np.zeros(N - len(m))]) * 2.2
tt = np.arange(N) / SR
def janela(a, b, r=0.25): return np.clip(np.minimum((tt - a) / r, (b - tt) / r), 0, 1)
musica = m.copy()
for nome in CANTOS: musica *= 1 - 0.5 * janela(T[nome][0] - 0.05, T[nome][1] + 0.3, 0.06)   # no canto a trilha baixa (batidinha + coral na frente)
for k in ("g1", "x4"):
    if k in T: musica *= 1 - 0.6 * janela(T[k][0] - 0.1, T[k][1] + 0.1, 0.05)
if "n9" in T: musica *= 1 - 0.7 * janela(T["n9"][0] + 0.2, T["n9"][1] + 0.1, 0.4)   # "música para; só bolhas"
CORTES = [T[k] for k in ('manha','gel','capiv','sobe','entrega','volta_p')]
T["cortes"] = sorted(round(c, 2) for c in CORTES)
for c in T["cortes"]:
    i = int(max(0, c - 0.16) * SR); w = whoosh(); sfx[i:i + len(w)] += w[:max(0, N - i)] * 0.45
env = np.sqrt(np.convolve(vozp ** 2, np.ones(2205) / 2205, "same"))
duck = np.convolve(1 - 0.55 * np.clip(env / 0.05, 0, 1), np.ones(4410) / 4410, "same")
musica *= 0.0 / (np.sqrt((m ** 2).mean()) + 1e-9)   # [Thiago] trilha AUDÍVEL o vídeo todo; debaixo da fala o sidechain abaixo segura ≥14 dB
# ambiente: zumbido do espaço nos planos da Lua/estação, mar nos planos de mar
ESP = []
mar = ondas(DUR)[:N]; esp = drone_espaco(DUR)[:N]
we = np.zeros(N)
for a, b in ESP:
    if a in T: we = np.maximum(we, janela(T[a][0] - 0.2, T[b][0] if b in T else DUR + 1, 0.1))
amb = esp * we * 1.5 + mar * (1 - we)
# [Thiago] "o barulho do efeito é tão grande que não dá pra escutar": tudo que não é voz fica >= 14 dB abaixo dela
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
def rms(x, w=0.03): return np.sqrt(uniform_filter1d(x ** 2, int(w * SR)) + 1e-12)
resto = musica + sfx + amb
ev = maximum_filter1d(rms(vozp), int(0.25 * SR))          # voz "segura" 250 ms (sem bombear entre sílabas)
er = maximum_filter1d(rms(resto), int(0.08 * SR))
ga = np.where(ev > 0.012, np.minimum(1.0, ev * 10 ** (-14 / 20) / er), 1.0)
ga = uniform_filter1d(minimum_filter1d(ga, int(0.1 * SR)), int(0.04 * SR))   # ataque rápido, solta suave
resto = resto * ga
MED = {}
for k in T:
    if isinstance(T[k], list) and len(T[k]) == 2 and k in CLIPES:
        a, b = int(T[k][0] * SR), int(T[k][1] * SR)
        MED[k] = round(10 * np.log10((vozp[a:b] ** 2).sum() / ((resto[a:b] ** 2).sum() + 1e-12)), 1)
print("voz acima do resto (dB):", MED)
mix = vozp + resto
fo = int(0.08 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix = mix / np.abs(mix).max() * 0.95
with wave.open("audio.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
fps = 30
def envelope(x):
    e = np.array([np.sqrt((x[int(i * SR / fps):int((i + 1) * SR / fps)] ** 2).mean()) for i in range(int(DUR * fps))])
    return np.clip(e / (np.percentile(e[e > 0.01], 90) + 1e-9), 0, 1)
e = envelope(vozp)
QUEM = {k: FALAS[k]["voz"] for k in T if isinstance(T[k], list) and k in FALAS}
RHUBARB = "/tmp/claude-0/s/130717451166/scratchpad/dl_rhubarb/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb"
LIPS = {}
for k, (t0, x) in CLIPES.items():
    f = TMP + "lip_" + k + ".wav"; y = np.clip(x / (np.abs(x).max() + 1e-9) * 0.9, -1, 1)
    with wave.open(f, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
    r = _sp.run([RHUBARB, "-r", "phonetic", "-f", "json", "--extendedShapes", "GHX", f], capture_output=True, text=True)
    if r.returncode: print("rhubarb falhou em", k, r.stderr[-300:]); continue
    LIPS[k] = [[round(t0 + c["start"], 3), c["value"]] for c in json.loads(r.stdout)["mouthCues"]]
# falas CANTADAS: o Rhubarb se perde no coral/autotune → bocas pelas sílabas marcadas no canto.py (vogal esticada = boca aberta)
from canto import SILABAS
BOCA_SIL = {k: [("B", v) for v in q] for k, q in {"s1": "CCDDEFBDCF", "s2": "DCFEBFDDEBFED", "s3": "DCFEBFDDEBFED"}.items()}
if "g1" in T:   # o Rhubarb não entende grito: biquinho no "uuu", escancarada no "aaa"
    a, b = T["g1"]; LIPS["g1"] = [[a, "F"], [round(a + 0.2, 2), "E"], [round(a + 0.3, 2), "D"], [round(b - 0.06, 2), "B"], [b, "X"]]
for k in BOCA_SIL:
    if k not in CLIPES or k not in SILABAS: continue
    t0, x = CLIPES[k]; y = le(f"voz/{k}_fx.wav"); ee = np.array([np.sqrt((y[j:j + 441] ** 2).mean()) for j in range(0, len(y), 441)])
    corte = np.where(ee > ee.max() * 0.06)[0][0] * 441 / SR          # o mesmo corte do apara()
    cues = []
    for i, ((a, b), (cons, vog)) in enumerate(zip(SILABAS[k], BOCA_SIL[k])):
        a -= corte; b -= corte; a, b = (T[k][1] - t0 - (b - a), T[k][1] - t0) if i == len(SILABAS[k]) - 1 else (a, b); cues += [[a, cons], [a + 0.06, vog]]
        prox = SILABAS[k][i + 1][0] - corte if i + 1 < len(SILABAS[k]) else None
        if prox is not None and i < len(SILABAS[k]) - 2 and prox - b > 0.15: cues.append([b, "X"])     # pausa ("leite... mata")
    cues.append([T[k][1] - t0, "X"])
    LIPS[k] = [[round(t0 + max(0, c), 3), v] for c, v in cues]
print("lip sync (Rhubarb):", {k: len(v) for k, v in LIPS.items()})
import re
def silabas(w): return max(1, len(re.findall(r"[aeiouáéíóúâêôãõy]+", w.lower())))
PAL = {}   # karaokê: [tempo, palavra] por fala
for k in CLIPES:
    if k not in FALAS: continue
    ws = FALAS[k]["texto"].split(); a, b = T[k]
    if k in SILABAS:     # cantadas: palavra começa na sílaba marcada
        ts = [s_[0] for s_ in SILABAS[k]]; y0 = ts[0]; i = 0; out = []
        for w in ws: out.append([round(a + max(0, ts[min(i, len(ts) - 1)] - y0), 2), w]); i += silabas(w)
        PAL[k] = out; continue
    seg = vozp[int(a * SR):int(b * SR)]; fr = np.array([np.sqrt((seg[j:j + 441] ** 2).mean()) for j in range(0, max(1, len(seg) - 441), 441)])
    ativo = fr > fr.max() * 0.08; acum = np.cumsum(ativo) / max(1, ativo.sum())
    pes = np.array([silabas(w) + (0.6 if re.search(r"[,.:?!]$", w) else 0) for w in ws], float); ini = np.concatenate([[0], np.cumsum(pes)[:-1]]) / pes.sum()
    PAL[k] = [[round(a + np.searchsorted(acum, q) * 0.01, 2), w] for q, w in zip(ini, ws)]
os.makedirs("cena", exist_ok=True)
open("cena/dados.js", "w").write(f"export const ENV = {json.dumps([round(float(v), 2) for v in e])};\nexport const T = {json.dumps(T)};\nexport const QUEM = {json.dumps(QUEM)};\nexport const LIPS = {json.dumps(LIPS)};\nexport const PAL = {json.dumps(PAL, ensure_ascii=False)};\n")
print(json.dumps(T)); print("duração", DUR)
