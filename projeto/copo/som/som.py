# Som do "Copo — POV": formiga que cai no copo de guaraná e é bebida pelo Tio. Cozinha, fizz, gelo, mergulho,
# nado, mão gigante, gole, dentro da boca, tosse, pouso; trilha cômica feita por código e as vozes (secas, sem eco).
# Saída: som/mix_bruto.wav (48 kHz, estéreo). Uso: python3 som/som.py
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, resample

SR = 48000; T = json.load(open("cena/tempo.json")); DUR = T["dur"]; N = int(DUR * SR)
rng = np.random.default_rng(41)
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def db(x): return 10 ** (x / 20)
def put(buf, tm, x, g=1.0, pan=0.0):
    i = int(tm * SR); x = x[: max(0, N - i)]
    if i < 0 or len(x) == 0: return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * g * l * 1.414; buf[i:i + len(x), 1] += x * g * r * 1.414
def ruido(s): return rng.standard_normal(int(s * SR))
def tt_(s): return np.arange(int(s * SR)) / SR
t = np.arange(N) / SR
def curva(pts): xs, ys = zip(*pts); return np.interp(t, xs, ys)
def sm(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def lento(fc):
    x = filt(rng.standard_normal(N), "lowpass", fc, 2); return x / (np.abs(x).max() + 1e-9)

# ---------- trilha cômica (por código) ----------
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def pizz(f, d=0.3):
    tq = tt_(d); return sum(a * np.sin(2 * np.pi * f * k * tq) * np.exp(-tq * (11 + 6 * k)) for k, a in [(1, 1), (2, 0.5), (3, 0.25)]) * np.minimum(1, tq / 0.002)
def fagote(f, d=0.25):
    tq = tt_(d); x = 2 * ((tq * f) % 1) - 1; return filt(x, "lowpass", 700) * np.minimum(1, tq / 0.01) * np.exp(-tq * 6)
def xilo(f, d=0.3):
    tq = tt_(d); return (np.sin(2 * np.pi * f * tq) + 0.4 * np.sin(2 * np.pi * f * 3.9 * tq) * np.exp(-tq * 30)) * np.exp(-tq * 14)
def flauta(f, d):
    tq = tt_(d); return np.sin(2 * np.pi * f * tq + 0.25 * np.sin(2 * np.pi * 5.5 * tq)) * np.minimum(1, tq / 0.03) * np.minimum(1, (d - tq) / 0.08)
def caixa():
    tq = tt_(0.12); return (filt(rng.standard_normal(len(tq)), "bandpass", [1500, 6000]) * 0.8 + np.sin(2 * np.pi * 200 * tq) * 0.5) * np.exp(-tq * 30)
def bumbo():
    tq = tt_(0.3); return np.sin(2 * np.pi * np.cumsum(50 + 80 * np.exp(-tq * 30)) / SR) * np.exp(-tq * 10)
def metais(ms, d=0.5):
    tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.2, 0.2): x = x + 2 * ((tq * nota(m) * (1 + dd / 100)) % 1) - 1
    return filt(x / len(ms), "lowpass", 2400) * np.minimum(1, tq / 0.01) * np.exp(-tq * 4)
def slide(f0, f1, d):
    tq = tt_(d); f = np.geomspace(f0, f1, len(tq)); return filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "lowpass", 1000) * np.minimum(1, tq / 0.02) * np.minimum(1, (d - tq) / 0.05)
amb = np.zeros((N, 2)); sfx = np.zeros((N, 2)); voz = np.zeros((N, 2)); tr = np.zeros((N, 2))
def tp(tm, x, g, pan=0.0): put(tr, tm, x, db(g), pan)
def chiado(d, lo, hi): return filt(rng.standard_normal(int(d * SR)), "bandpass", [lo, hi])
def baque(f0=70, d=0.5, br=0.5):
    tq = tt_(d); return np.sin(2 * np.pi * np.cumsum(f0 + 90 * np.exp(-tq * 25)) / SR) * np.exp(-tq * 8) + filt(rng.standard_normal(len(tq)), "lowpass", 1200) * np.exp(-tq * 30) * br
def tim(f0=2600, d=0.6, br=1.0):     # vidro / gelo tilintando
    tq = tt_(d); return sum(a * np.sin(2 * np.pi * f0 * k * tq) * np.exp(-tq * (6 + 5 * k)) for k, a in [(1, 1), (1.51, 0.5), (2.73, 0.35), (4.2, 0.2)]) * br * np.minimum(1, tq / 0.001)
def ploc(f0=600, d=0.3):
    tq = tt_(d); f = f0 * (1 + 1.8 * np.exp(-tq * 35)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tq * 16)
def respingo(d=0.9, br=1.0):
    tq = tt_(d); return (np.sin(2 * np.pi * np.cumsum(160 + 420 * np.exp(-tq * 18)) / SR) * np.exp(-tq * 7) + filt(rng.standard_normal(len(tq)), "bandpass", [500, 6000]) * np.exp(-tq * 6) * br)
def whoosh(d, lo=200, hi=3000, forma=2.0):
    x = chiado(d, lo, hi); k = np.linspace(0, 1, len(x)); return x * np.sin(np.pi * k) ** forma
DENTRO_COPO = sm(8.3, 8.6, t) * (1 - sm(39.2, 39.6, t))
SUB = sm(8.98, 9.05, t) * (1 - sm(10.0, 10.15, t))
BOCA = sm(39.2, 39.6, t) * (1 - sm(47.15, 47.3, t))

# ---------- ambiente da cozinha ----------
for c in range(2):
    sala = filt(rng.standard_normal(N), "lowpass", 220, 2) * 0.4 + filt(rng.standard_normal(N), "bandpass", [300, 2000], 2) * 0.05
    gel = np.sin(2 * np.pi * 59.7 * t + c) * 0.25 + np.sin(2 * np.pi * 119.4 * t) * 0.08      # geladeira zumbindo
    amb[:, c] += (sala + gel * 0.6) * db(-25) * (1 - 0.7 * BOCA)
def piu(f0, d=0.11):
    tq = tt_(d); f = f0 * (1 + 0.3 * np.sin(np.pi * tq / d)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tq / d)
for tm in np.arange(0.8, 59, 2.3):                                 # passarinhos lá fora, pela janela
    tm += rng.uniform(0, 1.2)
    if 39.0 < tm < 47.4: continue
    f0 = rng.uniform(2800, 4200)
    for k in range(rng.integers(2, 4)): put(amb, tm + k * 0.13, piu(f0 * (1 + 0.07 * k)), db(-42), rng.uniform(-0.9, -0.2))
for tm in np.arange(0.5, 59.5, 1.0):                                # relógio de parede (bem baixinho)
    if 39.0 < tm < 47.4: continue
    tq = tt_(0.03); put(amb, tm, filt(rng.standard_normal(len(tq)), "bandpass", [2500, 6000]) * np.exp(-tq * 200), db(-44), 0.7)
# fizz do guaraná: longe no começo, perto dentro do copo, abafado no fundo
fz = np.zeros(N); k = rng.random(N) < 2200 / SR; fz[k] = rng.uniform(-1, 1, k.sum()); fz = filt(fz, "highpass", 3200) * 3
perto = 0.15 + 0.85 * DENTRO_COPO; perto *= 1 - 0.3 * sm(30, 37, t)
fz2 = filt(fz, "lowpass", 900) * 2.5
amb += np.stack([fz * perto * (1 - SUB) + fz2 * SUB, np.roll(fz, 131) * perto * (1 - SUB) + np.roll(fz2, 77) * SUB], 1) * db(-27)
fz_mesa = fz * (sm(48.6, 49.2, t)) * 0.25                          # guaraná grudado nela no fim
amb += np.stack([fz_mesa, np.roll(fz_mesa, 51)], 1) * db(-30)
# no fundo do copo: ronco abafado + bolhas
L = int(1.2 * SR); x = filt(rng.standard_normal(L), "lowpass", 300) * 0.8
put(amb, 9.0, x * np.sin(np.pi * np.linspace(0, 1, L)), db(-16))
for tm in np.arange(9.05, 10.05, 0.07): put(sfx, tm + rng.uniform(0, 0.05), ploc(rng.uniform(300, 900), 0.15), db(-24), rng.uniform(-0.5, 0.5))
# dentro da boca: respiração enorme do Tio (vento entrando/saindo), coração, saliva
L = int(8.0 * SR); tq = np.arange(L) / SR
resp = filt(rng.standard_normal(L), "bandpass", [80, 1200]) * (0.25 + 0.75 * np.clip(np.sin(2 * np.pi * tq / 2.6), 0, 1) ** 1.5)
put(amb, 39.3, resp * np.minimum(1, tq / 0.4) * np.minimum(1, (8.0 - tq) / 0.2), db(-17))
for tm in np.arange(39.6, 47.1, 0.92):
    put(amb, tm, baque(48, 0.25, 0.1), db(-20)); put(amb, tm + 0.18, baque(42, 0.25, 0.1), db(-24))
for tm in [40.2, 41.1, 42.4, 43.7, 44.9, 46.2]:
    tq = tt_(0.25); put(sfx, tm, filt(rng.standard_normal(len(tq)), "bandpass", [300, 2200]) * np.exp(-tq * 14) * np.sin(2 * np.pi * 9 * tq) ** 2, db(-23), rng.uniform(-0.4, 0.4))

# ---------- passinhos ----------
def passo(dur=0.03, br=1.0, lo=1800, hi=7000):
    tq = tt_(dur); return filt(rng.standard_normal(len(tq)), "bandpass", [lo, hi]) * np.exp(-tq * 260) * br
def anda(a, b, hz, g, lo=1800, hi=7000):
    tm = a
    while tm < b:
        put(sfx, tm, passo(br=0.8 + 0.4 * rng.random(), lo=lo, hi=hi), db(g), rng.uniform(-0.4, 0.4)); tm += 1 / hz * rng.uniform(0.85, 1.15)
anda(0.45, 5.2, 11, -30)                       # na toalha de plástico
anda(5.6, 7.45, 17, -27, 3500, 9000)           # escalando o vidro (tique de vidro)
for tm in np.arange(5.7, 7.4, 0.33): put(sfx, tm, tim(rng.uniform(5200, 7000), 0.12, 0.3), db(-34), rng.uniform(-0.3, 0.3))
anda(7.45, 8.0, 9, -30, 3500, 9000)
anda(13.5, 14.6, 12, -29, 2500, 8000)          # subindo no gelo
anda(48.9, 49.5, 6, -32)
# ---------- efeitos ----------
put(sfx, 8.33, filt(np.sin(2 * np.pi * np.cumsum(np.geomspace(2200, 900, int(0.22 * SR))) / SR), "bandpass", [600, 5000]) * np.sin(np.pi * np.linspace(0, 1, int(0.22 * SR))), db(-20))   # escorregão (rangido)
put(sfx, 8.36, whoosh(0.62, 400, 5000), db(-20))
put(sfx, 9.0, respingo(1.0), db(-7))                                      # TCHIBUM
put(sfx, 10.1, respingo(0.45, 0.6), db(-15))                              # volta à tona
for tm in np.arange(10.25, 13.4, 0.19):                                   # nadando desesperada
    tq = tt_(0.12); put(sfx, tm, filt(rng.standard_normal(len(tq)), "bandpass", [700, 5000]) * np.exp(-tq * 35) * (0.6 + 0.4 * rng.random()), db(-25), rng.uniform(-0.5, 0.5))
for tm, f0 in [(11.9, 2400), (16.2, 2900), (18.9, 2600), (22.4, 3100), (25.6, 2700), (31.2, 2500), (33.4, 2900), (35.1, 2300)]:
    put(sfx, tm, tim(f0, 0.7), db(-22), rng.uniform(-0.6, 0.6))            # gelo batendo no copo
put(sfx, 13.6, ploc(350, 0.25), db(-22))
# mão chegando, pegando e levantando o copo
put(sfx, 19.4, whoosh(1.0, 90, 900, 1.5), db(-16))
put(sfx, 20.32, baque(130, 0.3, 0.6), db(-14)); put(sfx, 20.32, tim(1500, 0.5, 0.5) * 0.6, db(-14))
put(sfx, 20.4, whoosh(1.3, 120, 1500, 1.2), db(-14))
for tm in [20.6, 21.1, 21.5]: put(sfx, tm, respingo(0.5, 0.4) * 0.5, db(-22), rng.uniform(-0.4, 0.4))
# inclinando para beber: o líquido escorrendo, a respiração do Tio chegando perto
L = int(7.6 * SR); tq = np.arange(L) / SR
corr = filt(rng.standard_normal(L), "lowpass", 900) * 0.7 + filt(rng.standard_normal(L), "bandpass", [1200, 5000]) * 0.25
corr *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.8 * tq)) * np.minimum(1, tq / 1.0) * np.minimum(1, (7.6 - tq) / 0.3) * np.linspace(0.3, 1.0, L)
put(sfx, 30.0, corr, db(-19))
for tm in [32.0, 34.6, 36.6]: put(sfx, tm, filt(rng.standard_normal(int(1.1 * SR)), "bandpass", [100, 900]) * np.sin(np.pi * np.linspace(0, 1, int(1.1 * SR))) ** 2, db(-17), 0.1)
# o gole: gelo nos dentes, GLUP gigante
put(sfx, 37.6, tim(3300, 0.5, 1.0), db(-14))
tq = tt_(0.9); glup = np.sin(2 * np.pi * np.cumsum(90 + 260 * np.exp(-tq * 6) * np.abs(np.sin(2 * np.pi * 2.2 * tq))) / SR) * np.exp(-tq * 2.5)
glup += filt(rng.standard_normal(len(tq)), "lowpass", 700) * np.exp(-tq * 4) * 0.6
put(sfx, 38.1, np.tanh(glup * 1.5), db(-8))
put(sfx, 38.0, whoosh(1.5, 150, 2500, 1.5), db(-17))
# tosse: rajada de vento, voo e pouso molhado
for tm in [47.05, 47.85, 48.65]: put(sfx, tm, np.tanh(baque(60, 0.5, 1.2) * 1.3), db(-12))
put(sfx, 47.2, whoosh(1.45, 300, 6000, 1.3), db(-12))
tq = tt_(0.5); spl = filt(rng.standard_normal(len(tq)), "bandpass", [300, 4000]) * np.exp(-tq * 18) + np.sin(2 * np.pi * np.cumsum(220 + 300 * np.exp(-tq * 30)) / SR) * np.exp(-tq * 12) * 0.6
put(sfx, T_POUSA := 48.65, spl, db(-9))
put(sfx, 48.85, ploc(500, 0.2), db(-20))

# ---------- trilha cômica ----------
# a) "piscina": bossinha alegre (violão + baixo) em Lá maior
def violao(ms, d=0.5):
    x = 0
    for k, m in enumerate(ms):
        tq = tt_(d); f = nota(m); x = x + np.concatenate([np.zeros(int(k * 0.012 * SR)), (np.sin(2 * np.pi * f * tq) + 0.4 * np.sin(4 * np.pi * f * tq) * np.exp(-tq * 8)) * np.exp(-tq * 5)])[:len(tq)]
    return x / len(ms)
ACORDES = [[57, 61, 64, 68], [59, 62, 66, 69], [52, 56, 59, 62], [57, 61, 64, 67]]
def bossa(a, b, g=0, pede=0):
    for k, tm in enumerate(np.arange(a, b, 0.25)):
        ac = [m + pede for m in ACORDES[(k // 8) % 4]]
        if k % 8 in (0, 3, 4, 6): tp(tm, violao(ac, 0.45), -14 + g, 0.25)
        if k % 4 in (0, 3): tp(tm, pizz(nota(ac[0] - 12), 0.4), -12 + g, -0.15)
bossa(0.3, 8.1)
tp(8.33, slide(nota(72), nota(48), 0.6), -11)                              # escorregão
tp(9.0, metais([48, 51, 54], 0.5), -13)                                     # tchibum
for k, tm in enumerate(np.arange(10.2, 13.5, 0.11)): tp(tm, pizz(nota([69, 70, 69, 68][k % 4] + (k // 8)), 0.12), -17, 0.2 * (-1) ** k)   # pânico nadando
# b) "iate": lounge relaxado (acordes macios)
def macio(ms, d):
    tq = tt_(d); x = sum(np.sin(2 * np.pi * nota(m) * tq) * (1 + 0.2 * np.sin(2 * np.pi * 4.5 * tq)) for m in ms) / len(ms)
    return x * np.minimum(1, tq / 0.15) * np.minimum(1, (d - tq) / 0.4)
for k, ac in enumerate([[62, 66, 69, 73], [64, 67, 71, 74], [62, 66, 69, 73], [59, 62, 66, 69]]): tp(14.8 + k * 1.3, macio(ac, 1.45), -15)
tp(16.9, xilo(nota(86), 0.5) * 0.6, -21); tp(17.2, xilo(nota(90), 0.5) * 0.6, -22)
# c) mão gigante: nota grave de suspense; "Ué": fagote desconfiado
tq = tt_(1.6); tp(19.4, filt(2 * ((tq * nota(33)) % 1) - 1, "lowpass", 300) * np.minimum(1, tq / 0.3) * np.exp(-tq * 1.2), -11)
for k, (m, d) in enumerate([(46, 0.3), (49, 0.3), (46, 0.3), (45, 0.6)]): tp(21.4 + k * 0.34, fagote(nota(m), d), -14)
tp(24.3, pizz(nota(64), 0.3), -18); tp(24.6, pizz(nota(67), 0.3), -18)
tp(27.0, metais([50, 53, 56, 59], 0.6), -10)                                 # "FAZ BEM PRA VISTA?!"
# d) inclinando: tremolo tenso subindo; para no gole
for k, tm in enumerate(np.arange(30.2, 37.6, 0.1)): tp(tm, pizz(nota(45 + k // 9), 0.12), -16 + 4 * (tm - 30) / 7.4, 0.15 * (-1) ** k)
tp(37.62, slide(nota(60), nota(36), 0.9), -10)
# e) dentro da boca: drone grave cômico de terror; coro celestial no "C de Cristo"; a tosse corta
tq = tt_(6.2); dr = (np.sin(2 * np.pi * nota(31) * tq) + 0.5 * np.sin(2 * np.pi * nota(38) * tq + 0.3 * np.sin(2 * np.pi * 0.3 * tq))) * np.minimum(1, tq / 1.0) * np.minimum(1, (6.2 - tq) / 0.3)
tp(39.6, dr, -15)
fala7 = [f for f in T["falas"] if "Cristo" in f["texto"]][0]
tc = fala7["ini"] + fala7["dur"] * 0.62
tq = tt_(47.05 - tc); coro = sum(np.sin(2 * np.pi * nota(m) * tq + 0.004 * nota(m) * np.sin(2 * np.pi * 5 * tq)) for m in [64, 68, 71, 76, 80]) / 5
tp(tc, coro * np.minimum(1, tq / 0.5) * np.minimum(1, (47.05 - tc - tq) / 0.04), -13)
# f) voo e pouso
tp(47.25, slide(nota(55), nota(84), 0.7), -12); tp(47.95, slide(nota(84), nota(50), 0.7), -12)
tp(T_POUSA, metais([45, 48, 52], 0.4), -14)
for k in range(6): tp(49.0 + k * 0.22, xilo(nota([88, 91, 95][k % 3]), 0.25) * 0.5, -22, 0.5 * (-1) ** k)    # tontura (passarinhos)
# g) "tô enxergando até a conta de luz": brilho mágico
for k in range(7): tp(51.6 + k * 0.08, xilo(nota(84 + 3 * k), 0.4) * 0.6, -19, 0.3 * (-1) ** k)
# h) final: trombone triste baixinho
for k, m in enumerate([55, 54, 53, 52]):
    d = 0.35 if k < 3 else 1.2; tq = tt_(d); f = nota(m) * (1 + (0.03 * np.sin(2 * np.pi * 5 * tq) if k == 3 else 0))
    tp(57.7 + k * 0.35, 0.45 * filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "lowpass", 900) * np.minimum(1, tq / 0.03) * np.exp(-tq * 1.4), -14)
mus = tr * db(-13)
# debaixo d'água: tudo abafado
for buf in (amb, sfx, mus):
    for c in range(2): buf[:, c] = buf[:, c] * (1 - SUB) + filt(buf[:, c], "lowpass", 500) * SUB * 1.3

# ---------- vozes (secas, sem eco) ----------
for i, f in enumerate(T["falas"]):
    x, sr = sf.read(f"som/falas/{i:02d}.wav"); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    q = f["quem"]; pan = {"EU": 0.0, "TIO": 0.08, "TIA": -0.55}[q]; g = {"EU": 1.0, "TIO": 1.0, "TIA": 0.75}[q]
    if q == "TIA": x = x * 0.85 + filt(x, "lowpass", 3500) * 0.15
    put(voz, f["ini"], x, g, pan)

# ---------- mixagem ----------
fala = np.zeros(N)
for f in T["falas"]:
    i, j = int((f["ini"] - 0.1) * SR), int((f["ini"] + f["dur"] + 0.15) * SR); fala[i:j] = 1
fala = np.convolve(fala, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = voz + (amb + mus) * (1 - 0.5 * fala)[:, None] + sfx * (1 - 0.3 * fala)[:, None]
mix[int((DUR - 0.4) * SR):] *= np.linspace(1, 0, N - int((DUR - 0.4) * SR))[:, None]
mix /= np.abs(mix).max() / 0.89
sf.write("som/mix_bruto.wav", mix.astype(np.float32), SR)
print("ok", mix.shape)
