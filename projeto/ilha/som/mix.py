# trilha de desafio feita por código (batida 128 bpm, baixo, sintetizador que sobe) + efeitos; narração por cima com ducking
import json, numpy as np, soundfile as sf
SR = 48000; D = 20.0; N = int(D * SR); rng = np.random.default_rng(3); t = np.arange(N) / SR
L = np.zeros(N); 
def put(x, t0, g=1.0):
    i = int(t0 * SR); j = min(N, i + len(x)); L[i:j] += x[: j - i] * g
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
bpm = 128; b = 60 / bpm
kick = lambda: np.sin(2 * np.pi * (50 + 120 * np.exp(-np.arange(int(0.35 * SR)) / SR * 30)) * np.arange(int(0.35 * SR)) / SR) * env(int(0.35 * SR), 0.002, 0.12)
clap = lambda: rng.normal(0, 1, int(0.2 * SR)) * env(int(0.2 * SR), 0.001, 0.05)
hat = lambda: rng.normal(0, 1, int(0.05 * SR)) * env(int(0.05 * SR), 0.001, 0.012)
notas = [55, 55, 65.4, 49]  # lá, lá, dó, sol (baixo)
for k in range(int(D / b)):
    tt = k * b
    if 2.7 <= tt < 19.3 and not (8.2 <= tt < 10.2): put(kick(), tt, 0.55)
    if tt >= 2.7 and k % 2 == 1 and not (8.2 <= tt < 10.2): put(clap(), tt, 0.12)
    put(hat(), tt + b / 2, 0.06)
    f = notas[(k // 4) % 4]; n = int(b * SR * 0.9); x = np.arange(n) / SR; put(np.sign(np.sin(2 * np.pi * f * x)) * 0.5 * env(n, 0.005, 0.25), tt, 0.12 if tt >= 2.7 else 0.05)
# sintetizador que sobe (tensão) até cada corte
for c in [2.7, 6.3, 10.2, 15.7]:
    d = 1.6; n = int(d * SR); x = np.arange(n) / SR; f = 300 + 700 * (x / d) ** 2; put(np.sin(2 * np.pi * np.cumsum(f) / SR) * (x / d) * 0.25, c - d)
# efeitos
def whoosh(d=0.45): n = int(d * SR); x = np.arange(n) / SR; y = np.convolve(rng.normal(0, 1, n), np.ones(12) / 12, "same"); return y * np.sin(np.pi * x / d) ** 2
def boom(d=1.6): n = int(d * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * 45 * x) + 0.5 * np.convolve(rng.normal(0, 1, n), np.ones(60) / 60, "same") * 8) * np.exp(-x * 2.5)
def pop(): n = int(0.12 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * (600 + 900 * x / 0.12) * x) * env(n, 0.002, 0.04)
for c in [2.7, 3.8, 6.3, 8.2, 10.2, 13.3, 15.7]: put(whoosh(), c - 0.25, 0.35)
for c in [2.75, 6.35, 8.25, 10.25, 13.35]: put(boom(), c, 0.5)
for c in [3.9, 4.7, 5.25, 5.8, 15.75]: put(pop(), c, 0.3)
n = int(3.1 * SR); x = np.arange(n) / SR; put(np.convolve(rng.normal(0, 1, n), np.ones(3) / 3, "same") * 0.08, 10.2)  # chuva
for c in [11.0, 12.1]: put(boom(2.2), c, 0.45)  # trovões
n = int(2 * SR); put(np.convolve(rng.normal(0, 1, n), np.ones(40) / 40, "same") * (0.6 + 0.4 * np.sin(np.arange(n) / SR * 30)) * 2, 8.2, 0.12)  # fogueira
n = int(2.7 * SR); put(np.convolve(rng.normal(0, 1, n), np.ones(200) / 200, "same") * 20 * (0.6 + 0.4 * np.sin(np.arange(n) / SR * 1.2)), 0, 0.3)  # mar
# narração + ducking
v, sr = sf.read("som/narra48.wav"); vv = np.zeros(N); m = min(N, len(v)); vv[:m] = v[:m]
e = np.convolve(np.abs(vv), np.ones(4800) / 4800, "same"); duck = 1 - 0.55 * np.clip(e / (e.max() + 1e-9) * 3, 0, 1)
L = L / (np.abs(L).max() + 1e-9) * 0.5 * duck + vv * 1.5; L[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR)); L /= np.abs(L).max() / 0.92
sf.write("som/mix.wav", np.stack([L, L], 1), SR); print("ok")
