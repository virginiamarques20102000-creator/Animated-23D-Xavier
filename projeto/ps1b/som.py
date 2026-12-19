# Trilha e efeitos da prévia de 39 s, tudo por código.
# Trilha: caixinha de música desafinada em lá menor, com "fita gasta" (wow/flutter), reverb longo,
# zumbido grave dissonante, chiado de vinil. No ônibus, quando todos encaram a câmera, a música
# se desfaz num acorde dissonante e sobe um zumbido; a frase final cai com um baque grave.
#   python3 som.py saida.wav
import sys, wave
import numpy as np

SR = 44100; DUR = 39.0; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(11)

def fftconv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]
def lp(x, fc):
    k = int(SR / fc * 5) + 1; a = np.exp(-2 * np.pi * fc / SR); h = (1 - a) * a ** np.arange(k); return fftconv(x, h)
def hp(x, fc): return x - lp(x, fc)
def env(a, b, at=0.01, rel=0.05):
    e = np.zeros(N); i0, i1 = max(0, int(a * SR)), min(N, int(b * SR))
    if i1 <= i0: return e
    x = np.arange(i1 - i0) / SR; d = (i1 - i0) / SR
    e[i0:i1] = np.clip(np.minimum(x / at, (d - x) / rel), 0, 1); return e
def reverb(x, seg=3.0, seed=3):
    r = np.random.default_rng(seed); k = int(seg * SR)
    ir = r.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir = lp(np.pad(ir, (0, 0)), 3500)[:k]
    ir[0] = 0; return fftconv(x, ir / np.abs(ir).sum() * 18)
def nota(m): return 440 * 2 ** ((m - 69) / 12)

L = np.zeros(N); R = np.zeros(N)
def add(s, pan=0.0, g=1.0):
    global L, R
    L += s * g * np.sqrt(0.5 * (1 - pan)); R += s * g * np.sqrt(0.5 * (1 + pan))

# ================= TRILHA =================
CAOS = 35.4; FIM = 37.6
# caixinha de música: melodia lenta em lá menor, com notas "erradas" de vez em quando
mel = [(0, 69), (0.75, 72), (1.5, 76), (2.25, 75), (3.0, 74), (4.5, 72), (5.25, 71), (6.0, 69),
       (7.5, 64), (8.25, 65), (9.0, 69), (9.75, 68), (10.5, 71), (12.0, 69)]
caixa = np.zeros(N)
def sino(t0, m, g=1.0, desafina=0.0):
    i0 = int(t0 * SR)
    if i0 >= N: return
    k = min(N - i0, int(3.2 * SR)); x = np.arange(k) / SR; f = nota(m) * (1 + desafina)
    s = (np.sin(2 * np.pi * f * x) + 0.45 * np.sin(2 * np.pi * f * 2.76 * x) * np.exp(-x * 9) + 0.2 * np.sin(2 * np.pi * f * 5.4 * x) * np.exp(-x * 16))
    caixa[i0:i0 + k] += s * np.exp(-x * 2.2) * g
ciclo = 13.5
for rep in range(4):
    base = 0.6 + rep * ciclo
    for (dt, m) in mel:
        tt = base + dt * 1.12
        if tt > CAOS + 0.3: continue
        des = (rng.random() - 0.5) * 0.012 * (1 + rep)  # vai desafinando a cada volta
        sino(tt, m, 0.55, des)
        if rep >= 1 and rng.random() < 0.35: sino(tt + 0.02, m - 12 + (1 if rng.random() < 0.3 else 0), 0.25, des)
# frase final quebrada (depois do texto)
for i, m in enumerate([76, 75, 74, 73]): sino(FIM + 0.3 + i * 0.42, m, 0.4, -0.02 * i)
# fita gasta: wow (0,5 Hz) + flutter (6 Hz) por atraso variável
d = 0.004 * np.sin(2 * np.pi * 0.45 * t) + 0.0006 * np.sin(2 * np.pi * 6.3 * t) + 0.006
idx = np.clip(np.arange(N) - d * SR, 0, N - 1)
caixa = np.interp(idx, np.arange(N), caixa)
caixa = lp(caixa, 5200)
add(caixa + reverb(caixa, 3.5, 1) * 0.6, 0, 0.5)

# zumbido grave: lá + si bemol (batimento), serra filtrada, respira devagar
dr = np.zeros(N)
for f, g in [(55, 1), (58.27, 0.7), (110.3, 0.35), (164.8, 0.2)]:
    ph = 2 * np.pi * f * t
    dr += g * (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph))
dr = lp(dr, 400) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.07 * t - 1.5))
dr *= np.clip(t / 3, 0, 1) * (1 + 1.6 * np.clip((t - CAOS) / 2.0, 0, 1)) * (t < FIM)
add(dr, 0, 0.22)
# pad nostálgico (acordes Am - F - Dm - E) bem baixo, com fita
acordes = [[57, 60, 64], [53, 57, 60], [50, 53, 57], [52, 56, 59]]
pad = np.zeros(N)
for i in range(int(CAOS // 4.5) + 1):
    a = i * 4.5; e = env(a, min(a + 5.2, CAOS + 0.5), 1.2, 1.5)
    for m in acordes[i % 4]:
        f = nota(m); pad += e * (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.004 * t) + 0.25 * np.sin(2 * np.pi * f * 2 * t))
pad = np.interp(idx, np.arange(N), lp(pad, 1500))
add(pad + reverb(pad, 2.5, 2) * 0.4, 0, 0.06)
# caos: acorde dissonante que sobe + coro de "vozes" (ruído formante)
cl = np.zeros(N)
for m in [57, 58, 63, 64, 70]:
    f0 = nota(m); f = f0 * (1 + 0.04 * np.clip(t - CAOS, 0, 3)); cl += np.sin(2 * np.pi * np.cumsum(f) / SR)
cl *= env(CAOS - 0.3, FIM, 1.2, 0.02)
add(cl + reverb(cl, 2, 4) * 0.5, 0, 0.09)
voz = hp(lp(rng.standard_normal(N), 900), 300) * env(CAOS, FIM, 1.5, 0.02) * (0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * t))
add(voz, 0, 0.25)
# baque grave na frase final
k = env(FIM, FIM + 2.5, 0.003, 2.4); bq = np.sin(2 * np.pi * (38 + 30 * np.exp(-(t - FIM) * 8)) * t) * k
add(bq + reverb(bq, 3, 5) * 0.4, 0, 0.9)
# swells de fita ao contrário antes de cada corte
for c in [8, 16, 26]:
    e = np.clip((t - (c - 1.4)) / 1.4, 0, 1) ** 3 * (t < c)
    add(reverb(hp(rng.standard_normal(N), 2000) * env(c - 1.5, c, 0.01, 0.01), 1.5, 9)[::1] * e, 0, 0.12)
# chiado de vinil (estalos + ruído)
crk = np.zeros(N); pos = rng.integers(0, N, 260); crk[pos] = rng.standard_normal(260) * 0.8
add(hp(crk, 1500) + hp(rng.standard_normal(N), 4000) * 0.012, 0, 0.6)

# ================= EFEITOS =================
ruido = rng.standard_normal(N)
def burst(a, d, fc, g, pan=0.0, hpf=0):
    s = lp(rng.standard_normal(N), fc) * env(a, a + d, 0.005, d * 0.7)
    if hpf: s = hp(s, hpf)
    add(s, pan, g)
# --- quarto (0–8) ---
q = env(0, 8, 0.3, 0.35)
add(lp(ruido, 450) * (1 + 0.3 * np.sin(2 * np.pi * 3.5 * t)) * q, -0.3, 0.25)  # ventilador
toca = ((np.floor(t * 4) % 2) == 1) & (t > 0.6) & (t < 3.0)
bip = (np.sign(np.sin(2 * np.pi * 1320 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 1760 * t)) * 0.3) * toca
add(lp(bip, 4500), 0.25, 0.09)
add(np.sin(2 * np.pi * 170 * t) * toca * lp(ruido, 250), 0.25, 0.5)  # vibração na madeira
burst(2.98, 0.04, 3000, 0.4, 0.25)
burst(3.8, 1.4, 1400, 0.22); burst(5.3, 0.6, 1100, 0.15)
add(lp(rng.standard_normal(N), 800) * env(6.0, 6.9, 0.2, 0.6), 0, 0.5)  # suspiro
for a in [1.4, 1.75]: burst(a, 0.2, 900, 0.07, 0.7)  # cachorro longe
# --- cozinha (8–16) ---
k = env(8, 16, 0.3, 0.35)
add((np.sin(2 * np.pi * 120 * t) + 0.5 * np.sign(np.sin(2 * np.pi * 240 * t))) * k, 0, 0.012)  # zumbido da fluorescente
for a in [8.4, 8.5, 13.6, 13.65, 15.1, 15.2, 15.35]: burst(a, 0.03, 4000, 0.25, 0, 800)  # estalos da lâmpada
add(hp(lp(ruido, 3000), 400) * k, 0.4, 0.04)  # chama do fogão
for s0 in np.arange(8.5, 16, 1.0):  # relógio
    burst(s0, 0.012, 6000, 0.12, -0.5, 1500)
burst(8 + 1.62, 0.05, 2500, 0.2)  # copo levantando
add(hp(lp(rng.standard_normal(N), 1800), 300) * env(8 + 2.6, 8 + 3.3, 0.1, 0.3) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t)), 0, 0.35)  # gole
add(np.sin(2 * np.pi * 2300 * t) * np.exp(-np.clip(t - (8 + 4.3), 0, None) * 30) * (t > 8 + 4.3), 0, 0.08)  # copo na mesa (tim)
burst(8 + 4.3, 0.03, 3000, 0.3)
# --- ponto (16–26) ---
p = env(16, 26, 0.3, 0.35); u = t - 16
add(lp(ruido, 260) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t)) * p, 0, 0.7)
for a in [16.8, 17.1, 19.9, 22.4]:
    e = env(a, a + 0.12, 0.005, 0.08); f = 3000 + 800 * np.sin(2 * np.pi * 13 * (t - a)); add(np.sin(2 * np.pi * np.cumsum(f) / SR) * e, -0.5, 0.04)
parar = 5.2; kk = np.clip(u / parar, 0, 1)
dist = np.where(u < parar, 150 * (1 - kk) ** 1.6 + 5, 5)
vol = np.clip(6 / dist, 0, 1) * p
rpm = np.where(u < parar, 40 - 12 * kk, 22); fase = np.cumsum(rpm) / SR
mot = np.sign(np.sin(2 * np.pi * fase)) * 0.6 + np.sin(2 * np.pi * 2 * fase) * 0.4 + 0.5 * lp(ruido, 200)
add(lp(mot, 600) * vol, 0.4, 0.5)
add(hp(rng.standard_normal(N), 2500) * env(16 + parar - 0.1, 16 + parar + 1.0, 0.02, 0.7), 0.3, 0.12)  # freio a ar
add(hp(rng.standard_normal(N), 2000) * env(16 + 5.8, 16 + 6.5, 0.01, 0.5), 0.3, 0.1)  # porta
for a in np.arange(6.45, 8.6, 1 / 3.0): burst(16 + a, 0.06, 700, 0.5, -0.1)  # passos
# --- ônibus (26–37,6) ---
o = env(26, FIM, 0.3, 0.05)
add(lp(np.sign(np.sin(2 * np.pi * np.cumsum(30 + 3 * np.sin(2 * np.pi * 0.3 * t)) / SR)) + lp(ruido, 150), 300) * o, 0, 0.2)
add(hp(lp(ruido, 2500), 800) * o * (0.5 + 0.5 * np.sin(2 * np.pi * 0.5 * t)) * (t < CAOS), 0.5, 0.04)  # chocalho
for a in [27.6, 30.2, 33.1]: burst(a, 0.25, 200, 0.6)  # buracos
for a in np.arange(34.6, 36.2, 0.09):
    if rng.random() < 0.5: burst(a, 0.02, 5000, 0.15, 0, 1200)  # lâmpadas falhando

# ================= MASTER =================
st = np.stack([L, R], 1); st = st / (np.abs(st).max() + 1e-9) * 0.9
st = np.round(st * 4096) / 4096  # leve granulação "12 bits"
fade = np.ones(N); fade[:int(0.4 * SR)] = np.linspace(0, 1, int(0.4 * SR)); fade[-int(0.8 * SR):] = np.linspace(1, 0, int(0.8 * SR)); st *= fade[:, None]
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
print("ok")
