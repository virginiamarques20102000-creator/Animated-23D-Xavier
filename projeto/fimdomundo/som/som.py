# Som do "O fim do mundo": ambiente, passos, explosões, trilha e vozes, tudo nos tempos de cena/tempo.json.
# Saída: som/mix.wav (48 kHz, estéreo). Uso: python3 som/som.py
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000; T = json.load(open("cena/tempo.json")); DUR = T["dur"]; N = int(DUR * SR)
rng = np.random.default_rng(7)
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def env(n, a, d): e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e *= np.exp(-np.arange(n) / SR / max(d, 1e-3)); return e
def db(x): return 10 ** (x / 20)
def put(buf, t, x, g=1.0, pan=0.0):
    i = int(t * SR); x = x[: max(0, N - i)]
    if i < 0 or len(x) == 0: return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * g * l * 1.414; buf[i:i + len(x), 1] += x * g * r * 1.414
def ruido(s): return rng.standard_normal(int(s * SR))
t = np.arange(N) / SR
def curva(pts): xs, ys = zip(*pts); return np.interp(t, xs, ys)

amb = np.zeros((N, 2)); sfx = np.zeros((N, 2)); mus = np.zeros((N, 2)); voz = np.zeros((N, 2))

# ---------- ambiente da cidade (de 3,6 s até a descida, abafado dentro do abrigo) ----------
vento = filt(np.cumsum(ruido(DUR)) * 0.02, "lowpass", 500); vento -= filt(vento, "lowpass", 20)
vento *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t + 1) * np.sin(2 * np.pi * 0.07 * t)
fogo = np.zeros(N)
for _ in range(int(DUR * 35)):
    i = rng.integers(0, N - 800); fogo[i:i + 400] += rng.standard_normal(400) * np.exp(-np.arange(400) / 60) * rng.uniform(0.2, 1)
fogo = filt(fogo, "highpass", 1200) + filt(ruido(DUR) * 0.15, "bandpass", [200, 900])
sirene = np.zeros(N)  # sirenes distantes, sobe e desce
for f0, ph, g in [(640, 0, 1), (720, 2.1, 0.7)]:
    f = f0 + 160 * np.sin(2 * np.pi * 0.18 * t + ph); sirene += g * np.sin(2 * np.pi * np.cumsum(f) / SR)
sirene = filt(sirene, "lowpass", 1500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t))
ronco = filt(ruido(DUR), "lowpass", 70, 4) * 6  # o asteroide: ronco grave que cresce
ronco *= curva([(0, 0.25), (40, 0.5), (46, 0.8), (52.4, 1.6), (52.41, 0), (DUR, 0)])
cidade = np.stack([vento * 1.0 + fogo * 0.35 + sirene * 0.05, vento * 0.9 + fogo * 0.3 + sirene * 0.06], 1)
# abafado (dentro do metrô) a partir da descida
dentro = curva([(0, 0), (45.0, 0), (46.0, 1), (DUR, 1)])
abaf = np.stack([filt(cidade[:, c], "lowpass", 500) for c in (0, 1)], 1)
cidade = cidade * (1 - dentro)[:, None] + abaf * dentro[:, None] * 0.7
nivel = curva([(0, 0), (3.55, 0), (3.65, 1), (12.95, 1), (13.0, 0.15), (14.35, 0.15), (14.45, 1), (26.95, 1), (27.0, 0.15), (28.55, 0.15), (28.65, 1), (52.4, 1), (52.41, 0), (DUR, 0)])
amb += cidade * nivel[:, None] * db(-19)
amb += np.stack([ronco, ronco], 1) * db(-14)
# sirene do abrigo (dois tons), mais alta perto do metrô
alarme = np.where(np.sin(2 * np.pi * 0.9 * t) > 0, np.sin(2 * np.pi * 880 * t), np.sin(2 * np.pi * 660 * t))
alarme = filt(np.sign(alarme) * 0.3 + alarme * 0.7, "bandpass", [400, 2500])
alarme *= curva([(0, 0), (28.6, 0), (29.0, 0.35), (33.3, 0.8), (36, 0.55), (41, 0.6), (45, 1.0), (46, 0.35), (52.4, 0.35), (52.41, 0), (DUR, 0)])
amb += np.stack([alarme, alarme * 0.8], 1) * db(-30)
# rádio: chiado sob as falas do rádio
for f in T["falas"]:
    if f["quem"] == "RADIO":
        x = filt(ruido(f["dur"] + 0.6), "bandpass", [800, 5000]) * env(int((f["dur"] + 0.6) * SR), 0.05, 99) * db(-36)
        put(amb, f["ini"] - 0.3, x)

# ---------- efeitos ----------
def boom(dur, grave, corte, dec, crack=0.0):
    n = int(dur * SR); x = filt(rng.standard_normal(n), "lowpass", corte, 4) * env(n, 0.005, dec) * 4
    tt = np.arange(n) / SR; x += np.sin(2 * np.pi * grave * tt * (1 + 1.5 * np.exp(-tt * 6))) * env(n, 0.003, dec * 0.8) * 1.2
    if crack: x += filt(rng.standard_normal(n), "highpass", 1500) * env(n, 0.001, 0.05) * crack
    return np.tanh(x * 1.2)
def whoosh(dur=0.35):
    n = int(dur * SR); x = rng.standard_normal(n); e = np.sin(np.linspace(0, np.pi, n)) ** 2
    return filt(x, "bandpass", [300, 2500]) * e
def passo():
    n = int(0.09 * SR); x = filt(rng.standard_normal(n), "lowpass", 900) * env(n, 0.002, 0.025)
    x += np.sin(2 * np.pi * 70 * np.arange(n) / SR) * env(n, 0.002, 0.03) * 0.8
    return x + filt(rng.standard_normal(n), "highpass", 3000) * env(n, 0.001, 0.01) * 0.25
def detritos(dur, qtd, corte=4000):
    x = np.zeros(int(dur * SR))
    for _ in range(qtd):
        i = int(rng.uniform(0, 1) ** 1.6 * (len(x) - 3000)); m = 1500
        x[i:i + m] += filt(rng.standard_normal(m), "bandpass", [rng.uniform(300, 900), corte]) * np.exp(-np.arange(m) / rng.uniform(80, 300)) * rng.uniform(0.2, 1)
    return x * np.linspace(1, 0.3, len(x))
def braam(dur=2.8):
    n = int(dur * SR); tt = np.arange(n) / SR; x = 0
    for f in (55, 55 * 1.5, 110, 65.4): x = x + np.sign(np.sin(2 * np.pi * f * tt)) * 0.3 + np.sin(2 * np.pi * f * tt)
    x = filt(np.tanh(x * 0.8), "lowpass", 900, 4) * env(n, 0.01, 1.2)
    return x + boom(dur, 40, 200, 0.6) * 0.6
for p in T["passos"]: put(sfx, p, passo(), db(-17 + rng.uniform(-2, 1)), pan=rng.uniform(-0.2, 0.2))
for c in T["chicotes"] + [20.3]: put(sfx, c - 0.12, whoosh(), db(-24), pan=0.3)
# abertura (corte da tela preta para a cena)
put(sfx, 3.6, boom(2.5, 45, 300, 0.7), db(-20))
# explosão distante: clarão em 10,5 s, som chega 0,6 s depois (longe e grave)
put(sfx, 11.1, filt(boom(6, 32, 180, 1.8), "lowpass", 250), db(-18))
put(sfx, 11.1, filt(ruido(6) * env(int(6 * SR), 0.4, 2.2), "lowpass", 120, 4) * 3, db(-21))
# meteoro chegando (assobio que desce) e batida no prédio da esquerda
n = int(1.1 * SR); tt = np.arange(n) / SR; f = 2400 * np.exp(-tt * 1.2)
put(sfx, 19.2, filt(np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + filt(rng.standard_normal(n), "bandpass", [800, 4000]) * 0.6, "highpass", 300) * np.linspace(0, 1, n) ** 2, db(-22), pan=-0.4)
put(sfx, 20.3, boom(4.5, 38, 900, 1.0, crack=1.2), db(-13), pan=-0.35)
put(sfx, 20.55, detritos(2.4, 70), db(-19), pan=-0.2)
put(sfx, 20.7, detritos(1.5, 35, 8000), db(-24), pan=0.2)  # vidro
# a mão agarrando
put(sfx, T["agarra"], filt(ruido(0.12), "bandpass", [600, 3000]) * env(int(0.12 * SR), 0.005, 0.03), db(-18))
put(sfx, 39.6, filt(ruido(0.5), "bandpass", [300, 2000]) * np.sin(np.linspace(0, np.pi, int(0.5 * SR))), db(-24))
# porta de aço descendo (chacoalha) até fechar
a, b = T["portao"]; n = int((b + 0.6 - a) * SR); tt = np.arange(n) / SR
porta = filt(rng.standard_normal(n), "bandpass", [700, 3500]) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * tt)))
porta *= np.interp(tt + a, [a, a + 0.3, 45.0, 46.0, 52.5, 52.6], [0, 1, 1, 0.5, 0.5, 0]) * (1 - 0.6 * (tt + a > 46))
put(sfx, a, porta, db(-27), pan=0.1)
# batidas do coração e tique-taque a partir do "dez segundos"
for k in np.arange(46.8, 52.3, 0.75):
    for d, g in [(0, 1), (0.16, 0.7)]:
        nn = int(0.15 * SR); put(sfx, k + d, np.sin(2 * np.pi * 48 * np.arange(nn) / SR) * env(nn, 0.004, 0.05) * g, db(-14))
for k in np.arange(41.6, 52.3, 0.5):
    nn = int(0.03 * SR); put(sfx, k, filt(rng.standard_normal(nn), "highpass", 3000) * env(nn, 0.001, 0.006), db(-30))
# o impacto: branco em 52,4 (silêncio + zumbido), estrondo em 53,0
nn = int(0.6 * SR); put(sfx, 52.4, np.sin(2 * np.pi * 3600 * np.arange(nn) / SR) * np.linspace(1, 0.4, nn), db(-38))
put(sfx, 53.0, boom(8, 30, 600, 2.2, crack=0.8), db(-13))
put(sfx, 53.0, filt(ruido(8), "lowpass", 90, 4) * env(int(8 * SR), 0.05, 2.5) * 4, db(-16))
put(sfx, 53.3, detritos(3.5, 90, 2500), db(-17))
# cartões de trailer
for a, b, *_ in T["cartoes"]:
    if a < 1: put(sfx, a, braam(2.6) * 0.5, db(-23))
    elif a < 50: put(sfx, a, braam(2.8), db(-19))
    else: put(sfx, a, braam(5.0), db(-18))

# ---------- trilha: pad grave que cresce até o impacto ----------
pad = np.zeros(N)
for f, g in [(55, 1), (82.41, 0.6), (130.81, 0.35), (110, 0.4), (164.81, 0.18)]:
    pad += g * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.003 * t))
pad = filt(pad, "lowpass", 700) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.25 * t))
pad *= curva([(0, 0.0), (1, 0.35), (3.6, 0.5), (13, 0.6), (27, 0.75), (46, 0.9), (52.39, 1.3), (52.4, 0), (55, 0), (55.5, 0.6), (DUR - 1.2, 0.5), (DUR, 0)])
mus += np.stack([pad, pad], 1) * db(-24)

# ---------- vozes ----------
for i, f in enumerate(T["falas"]):
    x, sr = sf.read(f"som/falas/{i:02d}.wav"); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    put(voz, f["ini"], x, 1.0, pan=0.0)
voz *= db(-1)

# ---------- mixagem: abaixa o fundo sob as falas ----------
fala = np.zeros(N)
for f in T["falas"]:
    i, j = int((f["ini"] - 0.1) * SR), int((f["ini"] + f["dur"] + 0.15) * SR); fala[i:j] = 1
fala = np.convolve(fala, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
duck = (1 - 0.45 * fala)[:, None]
mix = voz + (amb + mus) * duck + sfx * (1 - 0.2 * fala)[:, None]
mix[int(DUR * SR) - int(1.0 * SR):] *= np.linspace(1, 0, int(1.0 * SR))[:, None]
mix /= np.abs(mix).max() / 0.89
sf.write("som/mix_bruto.wav", mix.astype(np.float32), SR)
print("ok", mix.shape)
