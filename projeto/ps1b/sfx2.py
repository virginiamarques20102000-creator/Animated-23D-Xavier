# "O Holerite": efeitos sonoros sintetizados + mixagem (narração entra em 1.5 s, trilha abaixa sob a voz).
#   python3 sfx2.py narracao.wav trilha.wav saida.wav
import sys, wave
import numpy as np

SR = 44100; DUR = 40.0; N = int(SR * DUR); VOZ0 = 1.5
rng = np.random.default_rng(11)
t = np.arange(N) / SR

def le(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch).mean(1) if ch > 1 else x
    y = np.zeros(N); y[:min(N, len(x))] = x[:N]; return y
def fftconv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h)))); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]
def lp(x, fc):
    k = int(SR / fc * 5) + 1; a = np.exp(-2 * np.pi * fc / SR); return fftconv(x, (1 - a) * a ** np.arange(k))
def hp(x, fc): return x - lp(x, fc)
def bp(x, lo, hi): return hp(lp(x, hi), lo)
def reverb(x, seg=1.5, seed=3, brilho=3500):
    r = np.random.default_rng(seed); k = int(seg * SR)
    ir = r.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir = lp(ir, brilho); ir[:150] = 0
    return fftconv(x, ir / np.sqrt(np.sum(ir ** 2)) * 0.5)
def jan(a, b, fi=0.05, fo=0.1): return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1)
def poe(dst, sig, t0, g=1.0):
    i = int(t0 * SR); k = min(len(sig), N - i)
    if k > 0: dst[i:i + k] += sig[:k] * g
def ruido(d): return rng.standard_normal(int(d * SR))
def xs(d): return np.arange(int(d * SR)) / SR

fx = np.zeros(N); verb = np.zeros(N)  # verb: vai para o reverb grande do vazio

# ------------------------------------------------ vestiário (0–9.5)
V = jan(0, 9.5, 0.3, 0.05)
fx += V * (np.sin(2 * np.pi * 100 * t) * 0.01 + np.sin(2 * np.pi * 200 * t) * 0.004 + lp(rng.standard_normal(N), 300) * 0.05)
for k in np.arange(0.3, 9.5, 1.25):  # máquina da fábrica ao fundo
    x = xs(0.4); poe(fx, lp(ruido(0.4), 120) * np.exp(-x * 9) * 0.5 + np.sin(2 * np.pi * 55 * x) * np.exp(-x * 12) * 0.1, k)
for k in np.arange(0.2, 9.5, 3.3):  # fio da lâmpada rangendo
    x = xs(0.5); f = 900 + 300 * np.sin(np.pi * x / 0.5); poe(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / 0.5) ** 2 * (np.sin(2 * np.pi * 37 * x) > 0) * 0.012, k)
x = xs(0.7); poe(fx, bp(ruido(0.7), 1500, 6000) * (lp(np.abs(ruido(0.7)), 30) * 3) * 0.12, 1.9)  # rasga o envelope
x = xs(0.5); poe(fx, bp(ruido(0.5), 800, 4000) * np.sin(np.pi * x / 0.5) * 0.12, 2.7)  # papel abrindo

# ------------------------------------------------ vazio (9.5–28)
x = xs(1.2); queda = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-x * 3) + 28) / SR) * np.exp(-x * 2.2) * 0.6 + bp(ruido(1.2), 200, 2000) * np.exp(-x * 5) * 0.2
poe(fx, queda, 9.45)
Z = jan(9.5, 28.0, 0.2, 0.05)
fx += Z * (np.sin(2 * np.pi * 41 * t) * 0.07 + np.sin(2 * np.pi * 61.5 * t + np.sin(t * 0.7)) * 0.04 + lp(rng.standard_normal(N), 250) * 0.06)
def mordida(t0, g=1.0, grave=1.0):
    x = xs(0.5)
    s = bp(ruido(0.5), 600, 5000) * (lp(np.abs(ruido(0.5)), 60) * 4) * np.exp(-x * 7) * 0.5 + np.sin(2 * np.pi * 60 * grave * x) * np.exp(-x * 10) * 0.8
    poe(fx, s * g, t0); poe(verb, s * g * 0.6, t0)
def notas_voando(t0, d, g=1.0):
    x = xs(d); poe(fx, bp(ruido(d), 1500, 7000) * (np.sin(2 * np.pi * 14 * x) > 0.3) * np.sin(np.pi * x / d) * 0.12 * g, t0)
def rosnado(t0, d, f0, g=1.0):
    x = xs(d); f = f0 * (1 + 0.1 * np.sin(2 * np.pi * 6 * x)); s = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * lp(np.abs(ruido(d)), 20) * 3)
    s = lp(s, 900) * np.sin(np.pi * x / d) * 0.25 * g; poe(fx, s, t0); poe(verb, s * 0.5, t0)
# INSS: arquivo de aço pulando (clangs), gaveta abrindo
for k in np.arange(9.7, 11.0, 0.45):
    x = xs(0.35); poe(fx, sum(np.sin(2 * np.pi * f * x) for f in (420, 1130, 1870)) * np.exp(-x * 14) * 0.08, k); poe(verb, np.sin(2 * np.pi * 420 * x) * np.exp(-x * 14) * 0.1, k)
x = xs(0.4); poe(fx, bp(ruido(0.4), 2000, 6000) * np.exp(-x * 6) * 0.15, 11.4)
rosnado(11.2, 0.8, 70); mordida(11.95); notas_voando(11.5, 0.7)
# VT: motor diesel, buzina, porta pneumática
mot = lp(np.sign(np.sin(2 * np.pi * np.cumsum(38 + 8 * np.clip((t - 12.7) / 1.3, 0, 1)) / SR)), 300) * jan(12.7, 15.9, 0.6, 0.5)
fx += mot * 0.12
x = xs(0.9); poe(fx, np.tanh(2 * (np.sin(2 * np.pi * 311 * x) + np.sin(2 * np.pi * 370 * x))) * np.minimum(1, (0.9 - x) * 8) * 0.12, 13.1)
x = xs(0.5); poe(fx, hp(ruido(0.5), 3000) * np.exp(-x * 5) * 0.2, 14.3)
mordida(14.8); notas_voando(14.4, 0.5)
# Plano: cápsula escorregando (squish), tampa abre
for k in (16.6, 17.1, 17.6):
    x = xs(0.3); poe(fx, lp(ruido(0.3), 500) * np.sin(np.pi * x / 0.3) * 0.25 + np.sin(2 * np.pi * (200 - 400 * x) * x) * np.exp(-x * 9) * 0.1, k)
rosnado(18.1, 0.6, 140, 0.7); mordida(18.5, 0.9, 1.4); notas_voando(18.1, 0.4)
# Sombra: sobe do chão (trovão grave contínuo), respira, mordida enorme
x = xs(2.0); poe(fx, (lp(ruido(2.0), 90) * 6 + np.sin(2 * np.pi * (30 + 15 * x) * x)) * np.sin(np.pi * x / 2.0) * 0.35, 20.0)
x = xs(1.6); poe(verb, (np.sin(2 * np.pi * 220 * x) + np.sin(2 * np.pi * 233 * x)) * np.sin(np.pi * x / 1.6) * 0.06, 21.8)  # coro dissonante
rosnado(22.6, 1.6, 48, 1.6); mordida(23.9, 1.6, 0.7); notas_voando(23.4, 1.3, 1.5)
# Casa: madeira rangendo, porta caindo, engole tudo (gole grave)
for k in (25.7, 26.2):
    x = xs(0.6); f = 180 + 120 * np.sin(np.pi * x / 0.6); poe(fx, lp(np.tanh(4 * np.sin(2 * np.pi * np.cumsum(f) / SR)), 1500) * (lp(np.abs(ruido(0.6)), 40) * 3) * 0.08, k)
x = xs(0.3); poe(fx, lp(ruido(0.3), 400) * np.exp(-x * 12) * 0.5, 26.4)
x = xs(1.0); poe(fx, np.sin(2 * np.pi * np.cumsum(120 * np.exp(-x * 2.5) + 25) / SR) * np.exp(-x * 2.5) * 0.7, 26.95)
notas_voando(26.5, 0.9, 1.4)
x = xs(0.5); s = lp(ruido(0.5), 250) * np.exp(-x * 10) * 1.0 + np.sin(2 * np.pi * 50 * x) * np.exp(-x * 8) * 0.6
poe(fx, s, 27.65); poe(verb, s * 0.8, 27.65)  # porta bate

# ------------------------------------------------ rua na chuva (28–40)
RU = jan(28.0, 40, 0.02, 0.4)
chuva = hp(rng.standard_normal(N), 1200) * 0.03 + bp(rng.standard_normal(N), 300, 1200) * 0.025
gotas = np.zeros(N)
for k in rng.uniform(28, 40, 260):
    x = xs(0.05); poe(gotas, np.sin(2 * np.pi * rng.uniform(1500, 4000) * x) * np.exp(-x * 120) * 0.04, k)
fx += RU * (chuva + gotas + np.sin(2 * np.pi * 120 * t) * 0.006)
for k, f in ((29.9, 3900), (30.05, 4400), (30.18, 3500), (30.3, 4100)):  # moedas
    x = xs(0.3); poe(fx, (np.sin(2 * np.pi * f * x) + 0.6 * np.sin(2 * np.pi * f * 2.4 * x)) * np.exp(-x * 18) * 0.06, k)
x = xs(3.0)  # trovão no relâmpago
tro = lp(ruido(3.0), 1800) * np.exp(-x * 6) * 0.9 + lp(ruido(3.0), 120) * 3 * np.exp(-x * 1.2) * 0.6
poe(fx, tro, 33.05); poe(verb, tro * 0.3, 33.05)
for k in np.arange(35.0, 37.6, 0.85):  # coração
    for d in (0, 0.16):
        x = xs(0.25); poe(fx, np.sin(2 * np.pi * 48 * x) * np.exp(-x * 18) * 0.5, k + d)
x = xs(2.6); poe(fx, (np.sin(2 * np.pi * 110 * x) + np.sin(2 * np.pi * 116.5 * x) + 0.5 * np.sin(2 * np.pi * 164 * x)) * (x / 2.6) ** 2 * 0.05, 35.0)

fx += reverb(verb, 3.0, 5, 2500) * 1.4

# ------------------------------------------------ mix
voz = le(sys.argv[1]); mus = le(sys.argv[2])
v = np.zeros(N); i = int(VOZ0 * SR); v[i:] = voz[:N - i]; v = hp(v, 90)
envv = lp(np.abs(v), 6); envv /= envv.max() + 1e-9
duck = 1 - 0.55 * np.clip(envv * 4, 0, 1)
mg = duck * (1 - 0.45 * jan(9.5, 28.0, 0.2, 0.3)) * (1 - 0.9 * jan(32.9, 37.6, 0.15, 0.6))
mg *= np.clip(t / 1.0, 0, 1) * np.clip((DUR - t) / 0.8, 0, 1)
mix = v + mus * 0.55 * mg + fx * 0.9
mix = np.tanh(mix * 1.1) / 1.1; mix /= np.abs(mix).max() / 0.95
st = np.stack([mix, mix], 1)
w = wave.open(sys.argv[3], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close(); print("ok", sys.argv[3])
