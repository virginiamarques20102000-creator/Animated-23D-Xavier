# Som do "Tsunami — POV": praia, mar recuando, ronco da onda crescendo, corrida na areia, escada do posto,
# coração, pancada da onda, debaixo d'água, enchente; trilha cômica feita por código e as vozes (secas).
# Saída: som/mix_bruto.wav (48 kHz, estéreo). Uso: python3 som/som.py
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, lfilter

SR = 48000; T = json.load(open("cena/tempo.json")); DUR = T["dur"]; N = int(DUR * SR)
rng = np.random.default_rng(23)
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def db(x): return 10 ** (x / 20)
def put(buf, tm, x, g=1.0, pan=0.0):
    i = int(tm * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[: max(0, N - i)]
    if len(x) == 0: return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * g * l * 1.414; buf[i:i + len(x), 1] += x * g * r * 1.414
def tt_(s): return np.arange(int(s * SR)) / SR
t = np.arange(N) / SR
def curva(pts): xs, ys = zip(*pts); return np.interp(t, xs, ys)
def sm(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def ruidoN(fc_lo, fc_hi=None, o=2):
    x = rng.standard_normal(N); x = filt(x, "bandpass", [fc_lo, fc_hi], o) if fc_hi else filt(x, "lowpass", fc_lo, o); return x / (np.abs(x).max() + 1e-9)
def chiado(d, lo, hi): return filt(rng.standard_normal(int(d * SR)), "bandpass", [lo, hi])
def env(d, a=0.01, r=0.1):
    tq = tt_(d); return np.minimum(1, tq / a) * np.minimum(1, np.maximum(0, d - tq) / r)
amb = np.zeros((N, 2)); sfx = np.zeros((N, 2)); voz = np.zeros((N, 2)); tr = np.zeros((N, 2))
# ---- instrumentos e efeitos (copiados do tsunami) ----
def grito(f0, d=1.1, vogal=(800, 1250)):     # grito distante (serra com formantes "aaa")
    tq = tt_(d); f = f0 * (1 + 0.25 * np.sin(np.pi * tq / d) + 0.02 * np.sin(2 * np.pi * 6 * tq)); x = 2 * ((np.cumsum(f) / SR) % 1) - 1
    y = sum(filt(x, "bandpass", [v * 0.85, v * 1.15]) * g for v, g in zip(vogal, (1, 0.6))); return y * np.sin(np.pi * tq / d) ** 0.7
def gaivota(d=0.45):
    tq = tt_(d); f = 1500 + 900 * np.sin(np.pi * tq / d) ** 2 - 500 * tq / d; x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return filt(x * (1 + 0.5 * np.sin(2 * np.pi * 28 * tq)), "bandpass", [900, 5000]) * np.sin(np.pi * tq / d)
def toc(f0=180, d=0.25):   # madeira/plástico batendo
    tq = tt_(d); return (np.sin(2 * np.pi * f0 * tq) + 0.5 * np.sin(2 * np.pi * f0 * 2.7 * tq)) * np.exp(-tq * 22) + filt(rng.standard_normal(len(tq)), "bandpass", [800, 4000]) * np.exp(-tq * 60) * 0.4
def bemtevi():
    out = []
    for f0, d in [(2900, 0.09), (3400, 0.08), (2600, 0.22)]:
        tq = tt_(d); f = f0 * (1 + 0.12 * np.sin(np.pi * tq / d)); out.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tq / d) ** 0.6); out.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(out)
def trinado(d=0.7):
    tq = tt_(d); f = 3800 + 900 * np.sin(2 * np.pi * 14 * tq) - 1200 * tq / d; return np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * tq)) * np.sin(np.pi * tq / d)
def piu(): tq = tt_(0.07); return np.sin(2 * np.pi * np.cumsum(5200 - 22000 * tq) / SR) * np.sin(np.pi * tq / 0.07)
def passo_areia(d=0.16, br=1.0):
    tq = tt_(d); x = filt(rng.standard_normal(len(tq)), "bandpass", [600, 5000]) * np.exp(-tq * 26) + filt(rng.standard_normal(len(tq)), "lowpass", 300) * np.exp(-tq * 30) * 0.8
    return x * br * np.minimum(1, tq / 0.006)
def baque(f0=70, d=0.5, br=0.5):
    tq = tt_(d); return np.sin(2 * np.pi * np.cumsum(f0 + 90 * np.exp(-tq * 25)) / SR) * np.exp(-tq * 8) + filt(rng.standard_normal(len(tq)), "lowpass", 1200) * np.exp(-tq * 30) * br
def respingo(d=0.9, br=1.0):
    tq = tt_(d); return (np.sin(2 * np.pi * np.cumsum(160 + 420 * np.exp(-tq * 18)) / SR) * np.exp(-tq * 7) * 0.6 + filt(rng.standard_normal(len(tq)), "bandpass", [500, 7000]) * np.exp(-tq * 6) * br)
def whoosh(d, lo=200, hi=3000, forma=2.0):
    x = chiado(d, lo, hi); k = np.linspace(0, 1, len(x)); return x * np.sin(np.pi * k) ** forma
def rangido(d=0.35, f0=320):   # madeira rangendo
    tq = tt_(d); f = f0 * (1 + 0.3 * np.sin(np.pi * tq / d)); x = 2 * ((np.cumsum(f) / SR) % 1) - 1
    x *= (rng.random(len(tq)) < 0.25) * 1.0 + 0.3; return filt(x, "bandpass", [400, 2200]) * np.sin(np.pi * tq / d)
def tapa(d=0.08):
    tq = tt_(d); return filt(rng.standard_normal(len(tq)), "bandpass", [700, 5000]) * np.exp(-tq * 70)
def borracha(d=0.3, f0=420):
    tq = tt_(d); f = f0 * (1 + 0.4 * np.sin(np.pi * tq / d)); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); return filt(x, "bandpass", [300, 1600]) * np.sin(np.pi * tq / d) * (0.6 + 0.4 * (rng.random(len(tq)) < 0.5))
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def pluck(f, d=1.2, brilho=0.5):   # violão: Karplus-Strong por filtro recursivo
    L = max(2, int(SR / f)); n = int(d * SR); x = np.zeros(n); x[:L] = filt(rng.uniform(-1, 1, L), "lowpass", 1500 + 4000 * brilho) if L > 20 else rng.uniform(-1, 1, L)
    a = np.zeros(L + 2); a[0] = 1; a[L] = -0.497; a[L + 1] = -0.497
    y = lfilter([1], a, x); return y / (np.abs(y).max() + 1e-9) * np.minimum(1, np.arange(n) / 30)
def acorde(ms, d=1.4, arp=0.012, g=1.0):
    y = np.zeros(int((d + arp * len(ms)) * SR))
    for k, m in enumerate(ms): p = pluck(nota(m), d); i = int(k * arp * SR); y[i:i + len(p)] += p * g
    return y / len(ms) * 2
def baixo(m, d=0.5):
    tq = tt_(d); f = nota(m); return (np.sin(2 * np.pi * f * tq) + 0.3 * np.sin(4 * np.pi * f * tq)) * np.minimum(1, tq / 0.01) * np.exp(-tq * 3)
def shaker(d=0.07):
    tq = tt_(d); return filt(rng.standard_normal(len(tq)), "highpass", 5000) * np.sin(np.pi * tq / d)
def pizz(f, d=0.3):
    tq = tt_(d); return sum(a * np.sin(2 * np.pi * f * k * tq) * np.exp(-tq * (11 + 6 * k)) for k, a in [(1, 1), (2, 0.5), (3, 0.25)]) * np.minimum(1, tq / 0.002)
def xilo(f, d=0.3):
    tq = tt_(d); return (np.sin(2 * np.pi * f * tq) + 0.4 * np.sin(2 * np.pi * f * 3.9 * tq) * np.exp(-tq * 30)) * np.exp(-tq * 14)
def caixa():
    tq = tt_(0.14); return (filt(rng.standard_normal(len(tq)), "bandpass", [1500, 6000]) * 0.8 + np.sin(2 * np.pi * 190 * tq) * 0.5) * np.exp(-tq * 28)
def bumbo():
    tq = tt_(0.3); return np.sin(2 * np.pi * np.cumsum(48 + 85 * np.exp(-tq * 30)) / SR) * np.exp(-tq * 10)
def metais(ms, d=0.5, dec=4):
    tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.25, 0.25): x = x + 2 * ((tq * nota(m) * (1 + dd / 100)) % 1) - 1
    return filt(x / len(ms), "lowpass", 2600) * np.minimum(1, tq / 0.012) * np.exp(-tq * dec)
def cordas(ms, d, trem=0.0):
    tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.3, 0, 0.3): x = x + 2 * ((tq * nota(m) * (1 + dd / 100) + rng.random()) % 1) - 1
    x = filt(x / len(ms), "lowpass", 2200) * np.minimum(1, tq / 0.3) * np.minimum(1, (d - tq) / 0.3)
    if trem: x *= 0.6 + 0.4 * np.sin(2 * np.pi * trem * tq)
    return x
def coro(ms, d):   # "aaah" celestial: serras com formantes de A
    tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.4, 0.4): f = nota(m) * (1 + dd / 100) * (1 + 0.004 * np.sin(2 * np.pi * 5 * tq)); x = x + 2 * ((np.cumsum(f) / SR) % 1) - 1
    y = filt(x, "bandpass", [650, 950]) + 0.6 * filt(x, "bandpass", [1050, 1400]) + 0.25 * filt(x, "bandpass", [2500, 3000])
    return y / len(ms) * np.minimum(1, tq / 0.6) * np.minimum(1, (d - tq) / 0.2)
def steel(f, d=0.8):  # tambor de aço (pan)
    tq = tt_(d); return sum(a * np.sin(2 * np.pi * f * k * tq) * np.exp(-tq * (3 + 2.5 * k)) for k, a in [(1, 1), (2, 0.45), (3.02, 0.2), (4.1, 0.1)]) * np.minimum(1, tq / 0.003)
def tp(tm, x, g, pan=0.0): put(tr, tm, x, db(g), pan)
