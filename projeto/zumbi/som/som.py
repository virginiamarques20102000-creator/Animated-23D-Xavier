# Som do "Apocalipse zumbi": ambiente, gemidos, passos, baguetada, porta, cachorro, trilha cômica e vozes,
# tudo nos tempos de cena/tempo.json. Saída: som/mix_bruto.wav (48 kHz, estéreo). Uso: python3 som/som.py
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000; T = json.load(open("cena/tempo.json")); DUR = T["dur"]; N = int(DUR * SR)
rng = np.random.default_rng(11)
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
DENTRO = (43.3, 56.3)

# ---------- ambiente ----------
vento = filt(np.cumsum(ruido(DUR)) * 0.02, "lowpass", 600); vento -= filt(vento, "lowpass", 20)
vento *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + 1) * np.sin(2 * np.pi * 0.05 * t)
sirene = np.zeros(N)
for f0, ph in [(620, 0), (700, 2.1)]:
    f = f0 + 150 * np.sin(2 * np.pi * 0.16 * t + ph); sirene += np.sin(2 * np.pi * np.cumsum(f) / SR)
sirene = filt(sirene, "lowpass", 1400) * 0.05
fogo = filt(ruido(DUR), "bandpass", [300, 1500]) * 0.05
rua = np.stack([vento + sirene + fogo, vento * 0.9 + sirene * 1.1 + fogo], 1)
dentro = curva([(0, 0), (DENTRO[0], 0), (DENTRO[0] + 0.8, 1), (DENTRO[1] - 0.1, 1), (DENTRO[1] + 0.15, 0), (DUR, 0)])
abaf = np.stack([filt(rua[:, c], "lowpass", 400) for c in (0, 1)], 1)
amb += (rua * (1 - dentro)[:, None] + abaf * dentro[:, None] * 0.6) * db(-17)
zumbido = (np.sin(2 * np.pi * 120 * t) * 0.5 + np.sin(2 * np.pi * 240 * t) * 0.2) * dentro  # lâmpada do pet shop
pisca = np.where((t > 49.6) & (t < 55.3), (np.sin(t * 31) + np.sin(t * 13.7) > -1.0) * 1.0, 1.0)
amb += np.stack([zumbido, zumbido], 1)[:] * pisca[:, None] * db(-44)
# corvos de vez em quando
def corvo():
    n = int(0.28 * SR); tt = np.arange(n) / SR; f = 520 + 180 * np.sin(np.pi * tt / 0.28)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.5 + filt(rng.standard_normal(n), "bandpass", [800, 3000]) * 0.6
    return filt(x, "bandpass", [500, 3500]) * np.sin(np.pi * tt / 0.28) ** 0.5
for tm in (2.2, 15.5, 26.0, 37.2):
    for k in range(2): put(amb, tm + k * 0.36, corvo(), db(-31), pan=0.6)

# ---------- gemido de zumbi (serra + formantes) ----------
def gemido(dur=1.2, f0=95, abre=0.5, raiva=0.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f0 * (1 + 0.08 * np.sin(2 * np.pi * 5.5 * tt) + 0.06 * filt(rng.standard_normal(n), "lowpass", 8) * 8) * (1 - 0.15 * tt / dur)
    x = 2 * ((np.cumsum(f) / SR) % 1) - 1
    x += filt(rng.standard_normal(n), "bandpass", [300, 3000]) * (0.25 + 0.6 * raiva)
    y = filt(x, "bandpass", [400 + 300 * abre, 800 + 500 * abre]) * 1.2 + filt(x, "bandpass", [1100, 2400]) * (0.35 + 0.5 * raiva) + filt(x, "lowpass", 300) * 0.6
    e = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 0.6 * (0.75 + 0.25 * np.sin(2 * np.pi * 7 * tt))
    return np.tanh(y * e * (1.5 + 2 * raiva)) * 0.6
# padeiro
for tm, d, g, r in [(1.4, 1.4, -18, 0), (3.6, 1.6, -16, 0.1), (5.6, 1.0, -15, 0.2), (6.95, 0.9, -9, 0.9), (8.9, 1.2, -16, 0.4)]:
    put(sfx, tm, gemido(d, 90 + rng.uniform(-10, 10), 0.6, r), db(g), pan=0.35 if tm < 8.7 else 0.2)
# rua: gemidos espalhados
for tm in np.arange(9.4, 30, 1.15):
    put(sfx, tm + rng.uniform(0, 0.6), gemido(rng.uniform(0.8, 1.6), rng.uniform(75, 130), rng.uniform(0.2, 0.9), rng.uniform(0, 0.4)), db(rng.uniform(-27, -20)), pan=rng.uniform(-0.8, 0.8))
put(sfx, 12.95, gemido(1.4, 100, 0.8, 0.6), db(-15), pan=0.1)     # olhando para trás
put(sfx, 17.55, gemido(1.6, 150, 1.0, 1.0), db(-13), pan=-0.2)     # o atleta
put(sfx, 25.7, gemido(1.3, 170, 0.4, 0.2), db(-19), pan=0.1)       # a senhora
put(sfx, 29.5, gemido(1.6, 70, 0.9, 1.0), db(-11))                 # o grandão
put(sfx, 31.2, gemido(0.5, 60, 0.3, 0.3), db(-17))                  # "ugh"
for k in range(14):  # a horda
    put(sfx, 35.9 + k * 0.16 + rng.uniform(0, 0.2), gemido(rng.uniform(1.0, 2.0), rng.uniform(70, 140), rng.uniform(0.3, 1.0), rng.uniform(0.3, 0.9)), db(-17), pan=rng.uniform(-0.7, 0.7))
for tm in np.arange(38, 43, 0.7): put(sfx, tm + rng.uniform(0, 0.3), gemido(1.2, rng.uniform(80, 130), 0.6, 0.6), db(-21), pan=rng.uniform(-0.5, 0.8))
# lá fora, abafados, batendo na porta
fora = np.zeros((N, 2))
for tm in np.arange(44.5, 55.0, 1.3): put(fora, tm + rng.uniform(0, 0.5), gemido(1.3, rng.uniform(80, 120), 0.5, 0.3), db(-20), pan=0.5)
for tm in np.arange(45.0, 54.0, 0.9):
    n = int(0.1 * SR); put(fora, tm + rng.uniform(0, 0.4), filt(rng.standard_normal(n), "lowpass", 300) * env(n, 0.002, 0.03) * 2, db(-18), pan=0.6)
sfx += np.stack([filt(fora[:, c], "lowpass", 600) for c in (0, 1)], 1)
for k in range(12): put(sfx, 56.45 + k * 0.08 + rng.uniform(0, 0.1), gemido(rng.uniform(1.0, 1.8), rng.uniform(70, 140), 0.9, 1.0), db(-14), pan=rng.uniform(-0.6, 0.6))

# ---------- passos, chicotes ----------
def passo():
    n = int(0.08 * SR); x = filt(rng.standard_normal(n), "lowpass", 1200) * env(n, 0.002, 0.02)
    x += np.sin(2 * np.pi * 85 * np.arange(n) / SR) * env(n, 0.002, 0.025) * 0.7
    return x + filt(rng.standard_normal(n), "highpass", 3500) * env(n, 0.001, 0.008) * 0.3
for p in T["passos"]: put(sfx, p, passo(), db(-17 + rng.uniform(-2, 1)), pan=rng.uniform(-0.2, 0.2))
def whoosh(dur=0.32):
    n = int(dur * SR); return filt(rng.standard_normal(n), "bandpass", [300, 2600]) * np.sin(np.linspace(0, np.pi, n)) ** 2
for c in T["chicotes"]: put(sfx, c - 0.1, whoosh(), db(-23), pan=0.2)
# bote do padeiro: susto
n = int(0.5 * SR); put(sfx, 7.02, filt(rng.standard_normal(n), "bandpass", [200, 1800]) * env(n, 0.005, 0.12), db(-16))

# ---------- a baguetada ----------
g = T["golpe"]
put(sfx, g - 0.25, whoosh(0.3), db(-14), pan=-0.3)
n = int(0.45 * SR); tt = np.arange(n) / SR
bonk = np.sin(2 * np.pi * np.cumsum(820 * np.exp(-tt * 9) + 180) / SR) * np.exp(-tt * 9) + filt(rng.standard_normal(n), "bandpass", [1500, 6000]) * np.exp(-tt * 40) * 0.6
put(sfx, g, bonk, db(-8))
put(sfx, g + 0.01, filt(rng.standard_normal(int(0.35 * SR)), "bandpass", [2000, 8000]) * env(int(0.35 * SR), 0.001, 0.07), db(-17))  # crocância do pão
n = int(1.2 * SR); tt = np.arange(n) / SR  # "piu-piu" de desenho
put(sfx, g + 0.15, (np.sin(2 * np.pi * (1800 + 400 * np.sin(2 * np.pi * 6 * tt)) * tt) * np.exp(-tt * 2.5)) * 0.4, db(-24), pan=0.3)
def baque(dur=0.6, f=55):
    n = int(dur * SR); tt = np.arange(n) / SR
    return np.tanh((np.sin(2 * np.pi * f * tt * (1 + np.exp(-tt * 10))) * np.exp(-tt * 9) * 1.4 + filt(rng.standard_normal(n), "lowpass", 600) * np.exp(-tt * 14)) * 1.3)
put(sfx, T["cai_zumbi"], baque(0.7, 50), db(-10))

# ---------- porta do pet shop ----------
for k, tm in enumerate(np.arange(41.05, 42.45, 0.22)): put(sfx, tm, baque(0.25, 110) * 0.6 + filt(rng.standard_normal(int(0.25 * SR)), "bandpass", [800, 3000]) * env(int(0.25 * SR), 0.001, 0.02), db(-15), pan=0.1)
def sininho():
    n = int(1.6 * SR); tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in [(1568, 3), (2093, 3.5), (3136, 5), (1568 * 2.76, 7)]) * 0.3
put(sfx, T["porta_abre"] + 0.05, sininho(), db(-14), pan=0.2)
n = int(0.6 * SR); tt = np.arange(n) / SR
put(sfx, T["porta_abre"], filt(np.sin(2 * np.pi * np.cumsum(300 + 200 * tt) / SR) * filt(rng.standard_normal(n), "lowpass", 50) * 5, "bandpass", [300, 1500]) * np.exp(-tt * 3), db(-20))
put(sfx, T["porta_bate"], baque(0.6, 70), db(-8))
put(sfx, T["porta_bate"] + 0.02, sininho() * 0.8, db(-16), pan=0.2)
put(sfx, T["porta_bate"] + 0.05, filt(rng.standard_normal(int(0.2 * SR)), "highpass", 2500) * env(int(0.2 * SR), 0.001, 0.05), db(-22))  # tranca
n = int(1.1 * SR); put(sfx, T["senta"], filt(rng.standard_normal(n), "bandpass", [400, 2500]) * np.sin(np.linspace(0, np.pi, n)) * 0.6, db(-24))  # escorrega na porta
put(sfx, T["baguete_cai"], baque(0.25, 160) * 0.5, db(-20), pan=-0.3)
put(sfx, T["porta_sai"], sininho(), db(-13), pan=0.2)

# ---------- o cachorro ----------
a, b = T["rosnado"]; n = int((b - a) * SR); tt = np.arange(n) / SR
ros = filt(rng.standard_normal(n), "bandpass", [70, 420], 3) * (0.55 + 0.45 * np.sin(2 * np.pi * 27 * tt)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * tt))
ros *= np.clip(tt / 1.5, 0, 1) * (0.6 + 0.4 * tt / (b - a))
put(sfx, a, np.tanh(ros * 3) * 0.5, db(-12), pan=-0.35)
n = int(0.7 * SR); tt = np.arange(n) / SR  # o bote: latido rasgado
lat = np.tanh((2 * ((np.cumsum(420 * np.exp(-tt * 3) + 160) / SR) % 1) - 1) * 2 + filt(rng.standard_normal(n), "bandpass", [600, 3500]) * 1.2) * np.exp(-tt * 4)
put(sfx, T["pulo"], filt(lat, "bandpass", [250, 4000]), db(-4), pan=-0.1)
put(sfx, T["pulo"] + 0.25, lat * 0.6, db(-14))

# ---------- trilha cômica feita por código ----------
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def pizz(f, dur=0.25):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (12 + 6 * k)) for k, a in [(1, 1), (2, 0.5), (3, 0.25)])
    return x * np.minimum(1, tt / 0.002)
def tuba(f, dur=0.3):
    n = int(dur * SR); tt = np.arange(n) / SR; x = 2 * ((tt * f) % 1) - 1
    return filt(x, "lowpass", 500) * np.minimum(1, tt / 0.015) * np.exp(-tt * 5)
def metal(fs, dur=0.25):  # stab de metais
    n = int(dur * SR); tt = np.arange(n) / SR; x = 0
    for f in fs:
        for d in (-0.15, 0.15): x = x + 2 * ((tt * f * (1 + d / 100)) % 1) - 1
    return filt(x / len(fs), "lowpass", 2200) * np.minimum(1, tt / 0.01) * np.exp(-tt * 7)
def caixa():
    n = int(0.15 * SR); tt = np.arange(n) / SR
    return (filt(rng.standard_normal(n), "bandpass", [1500, 6000]) * 0.8 + np.sin(2 * np.pi * 190 * tt) * 0.6) * np.exp(-tt * 28)
def bumbo():
    n = int(0.3 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(50 + 80 * np.exp(-tt * 30)) / SR) * np.exp(-tt * 10)
def xilo(f, dur=0.3):
    n = int(dur * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 3.9 * tt) * np.exp(-tt * 30)) * np.exp(-tt * 14)
trilha = np.zeros((N, 2))
def tp(tm, x, gdb, pan=0.0): put(trilha, tm, x, db(gdb), pan)
# 1) começo: pizzicato "na ponta dos pés" (lá menor, 110 BPM)
B = 60 / 110
for k, tm in enumerate(np.arange(0.2, 8.7, B / 2)):
    linha = [45, 52, 48, 52, 45, 51, 48, 51][k % 8]
    tp(tm, pizz(nota(linha)), -6 if k % 2 == 0 else -11, pan=-0.2)
    if k % 4 == 3: tp(tm, xilo(nota(81 + (k // 4) % 3)), -20, pan=0.4)
tp(6.95, metal([nota(57), nota(60), nota(63), nota(66)], 0.6), -4)  # susto: acorde diminuto
# 2) a perseguição (lá menor, 152 BPM): tuba no tempo, caixa no contratempo, metais
B2 = 60 / 152
BAIXO = [45, 52, 45, 52, 43, 50, 44, 52]
def persegue(a, b, pede=0):
    for k, tm in enumerate(np.arange(a, b, B2)):
        compasso = (k // 2) % 8; tp(tm, tuba(nota(BAIXO[compasso] - 12 + pede)), -4)
        if k % 2: tp(tm, caixa(), -12)
        else: tp(tm, bumbo(), -8)
        if k % 8 == 0: tp(tm, metal([nota(57 + pede), nota(60 + pede), nota(64 + pede)]), -9)
        if k % 8 == 6: tp(tm, metal([nota(56 + pede), nota(59 + pede), nota(62 + pede)], 0.2), -11)
        if k % 4 == 1: tp(tm, xilo(nota([76, 79, 81, 79, 76, 72, 74, 71][(k // 4) % 8] + pede)), -16, pan=0.35)
persegue(11.7, 30.3)
# para seco antes da baguetada; fanfarra da vitória
n = int(0.35 * SR); tt = np.arange(n) / SR
tp(30.3, filt(rng.standard_normal(n), "bandpass", [800, 4000]) * np.exp(-tt * 10) * np.sin(2 * np.pi * np.cumsum(2000 * np.exp(-tt * 8)) / SR), -14)  # arranhão de disco
for k, (m, d) in enumerate([(60, 0), (64, 0.12), (67, 0.24), (72, 0.4)]): tp(T["vitoria"] + d, metal([nota(m), nota(m - 12)], 0.6 if k == 3 else 0.2), -5)
tp(T["vitoria"] + 0.4, metal([nota(60), nota(64), nota(67)], 1.2), -8)
# "não funcionou": trombone triste
for k, m in enumerate([55, 54, 53, 52]):
    n = int((0.35 if k < 3 else 1.0) * SR); tt = np.arange(n) / SR
    f = nota(m) * (1 + (0.02 * np.sin(2 * np.pi * 5 * tt) if k == 3 else 0))
    tp(36.65 + k * 0.38, filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "lowpass", 900) * np.minimum(1, tt / 0.03) * np.exp(-tt * 1.5), -7)
persegue(38.0, 44.15, pede=1)
# alívio e depois tensão (dentro do pet shop)
for k, m in enumerate([69, 72, 76, 74, 72]): tp(45.6 + k * 0.6, xilo(nota(m), 0.8), -16, pan=0.2)
n = int(5.2 * SR); tt = np.arange(n) / SR
tp(49.6, filt(sum(2 * ((tt * nota(m) * (1 + d / 100)) % 1) - 1 for m in (33, 40) for d in (-0.1, 0.1)), "lowpass", 400) * np.clip(tt / 2, 0, 1) * 0.4, -6)
tp(T["pulo"], metal([nota(57), nota(60), nota(63), nota(66), nota(69)], 0.9), -3)
persegue(55.4, 57.9, pede=2)
trilha *= curva([(0, 1), (30.3, 1), (30.31, 0.0), (33.5, 0.0), (33.55, 1), (DUR, 1)])[:, None]
trilha *= curva([(0, 1), (57.88, 1), (57.9, 0), (DUR, 0)])[:, None]
mus += trilha * db(-9)

# ---------- vozes: um pouco de presença (grito) e sala dentro do pet shop ----------
for i, f in enumerate(T["falas"]):
    x, sr = sf.read(f"som/falas/{i:02d}.wav"); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    x = x + filt(x, "bandpass", [1800, 4200]) * 0.6
    x = np.tanh(x * 1.6) / np.tanh(1.6)
    if DENTRO[0] < f["ini"] < DENTRO[1]:
        ir = rng.standard_normal(int(0.35 * SR)) * np.exp(-np.arange(int(0.35 * SR)) / SR / 0.08) * 0.05
        x = x + np.convolve(x, ir)[:len(x)]
    put(voz, f["ini"], x, 1.0)
voz *= db(-1)
# fim: depois do preto, uma mordida
n = int(0.25 * SR); put(sfx, 58.15, filt(rng.standard_normal(n), "bandpass", [300, 3000]) * env(n, 0.002, 0.05), db(-12))

# ---------- mixagem ----------
fala = np.zeros(N)
for f in T["falas"]:
    i, j = int((f["ini"] - 0.1) * SR), int((f["ini"] + f["dur"] + 0.15) * SR); fala[i:j] = 1
fala = np.convolve(fala, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = voz + (amb + mus) * (1 - 0.5 * fala)[:, None] + sfx * (1 - 0.3 * fala)[:, None]
mix[int((DUR - 0.6) * SR):] *= np.linspace(1, 0, N - int((DUR - 0.6) * SR))[:, None]
mix /= np.abs(mix).max() / 0.89
sf.write("som/mix_bruto.wav", mix.astype(np.float32), SR)
print("ok", mix.shape)
