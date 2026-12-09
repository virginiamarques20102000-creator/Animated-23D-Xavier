# Som do "Formiga — POV": jardim visto de 3 mm de altura. Câmara abafada, gota de orvalho, passinhos,
# trilha, trombada, biscoito, risada da criança, pisão do tênis, refrigerante, onda/surfe, festa e desmaio,
# com trilha cômica feita por código e as vozes — nos tempos de cena/tempo.json.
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
amb = np.zeros((N, 2)); sfx = np.zeros((N, 2)); mus = np.zeros((N, 2)); voz = np.zeros((N, 2))
SAI = T["sai"]                        # sai do formigueiro (antes disso: câmara subterrânea)
DENTRO = 1 - sm(SAI - 0.4, SAI + 0.1, t)

# ---------- ambiente ----------
for c in range(2):
    # câmara: ronco grave de terra, gotejar distante
    terra = filt(rng.standard_normal(N), "lowpass", 160, 2) * 0.5 + filt(rng.standard_normal(N), "bandpass", [200, 700], 2) * 0.08
    # jardim: brisa macia, folhas, grama roçando (perto do chão, o vento é "grande")
    brisa = filt(rng.standard_normal(N), "bandpass", [120, 900], 2) * np.clip(0.55 + 0.45 * lento(0.25), 0.1, 1.2) * 0.5
    folhas = filt(rng.standard_normal(N), "bandpass", [2500, 7000], 2) * np.clip(0.3 + 0.7 * lento(0.6), 0, 1) * 0.12
    amb[:, c] += terra * DENTRO * db(-22) + (brisa + folhas) * (1 - DENTRO) * db(-21)
# pingos na câmara
for tm in np.arange(1.2, SAI, 1.7):
    tm += rng.uniform(0, 0.8); tq = tt_(0.25)
    put(amb, tm, np.sin(2 * np.pi * np.cumsum(1400 + 900 * np.exp(-tq * 40)) / SR) * np.exp(-tq * 22) * 0.5, db(-36), rng.uniform(-0.8, 0.8))
# passarinhos e insetos lá fora (grilo leve, zumbido de abelha passando)
def piu(f0, d=0.11):
    tq = tt_(d); f = f0 * (1 + 0.3 * np.sin(np.pi * tq / d))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tq / d)
for tm in np.arange(SAI + 0.4, DUR - 0.5, 1.9):
    tm += rng.uniform(0, 1.2); f0 = rng.uniform(2600, 4300)
    for k in range(rng.integers(2, 5)): put(amb, tm + k * 0.14, piu(f0 * (1 + 0.08 * k)), db(-37), rng.uniform(-0.8, 0.8))
for tm in [24.0, 48.5]:
    tq = tt_(3.2); f = 220 + 12 * np.sin(2 * np.pi * 7 * tq)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.sin(np.pi * tq / 3.2) ** 2
    put(amb, tm, filt(x, "bandpass", [180, 1600]) * 0.3, db(-30), np.linspace(-0.9, 0.9, len(tq)))

# ---------- passinhos (seis patas: tique-tique leve, mais rápido correndo) ----------
def passo(dur=0.03, br=1.0):
    tq = tt_(dur); return filt(rng.standard_normal(len(tq)), "bandpass", [1800, 7000]) * np.exp(-tq * 260) * br
def anda(a, b, hz, g, chao_duro=False):
    tm = a
    while tm < b:
        k = int(tm * 997) % 3
        put(sfx, tm, passo(br=0.8 + 0.4 * rng.random()), db(g), [-0.4, 0.0, 0.4][k])
        tm += 1 / hz * rng.uniform(0.85, 1.15)
anda(T["rola"][0], T["rola"][1], 9, -31)                # se debatendo de costas
anda(T["chefe_entra"][0], T["chefe_entra"][1], 11, -32)  # chefe chegando
anda(T["corre_tunel"][0], T["corre_tunel"][1], 16, -27)
anda(T["anda1"][0], T["anda1"][1] + 0.0, 11, -29)
anda(T["anda2"][0], T["anda2"][1], 11, -29)
anda(T["foge"][0], T["foge"][1], 18, -25)
anda(T["chega"], T["chega"] + 0.8, 11, -29)

# ---------- efeitos ----------
def ploc(f0=900, d=0.35):  # gota
    tq = tt_(d); f = f0 * (1 + 1.6 * np.exp(-tq * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tq * 14) + filt(rng.standard_normal(len(tq)), "highpass", 3000) * np.exp(-tq * 80) * 0.4
def baque(f0=70, d=0.5, br=0.5):
    tq = tt_(d); return np.sin(2 * np.pi * np.cumsum(f0 + 90 * np.exp(-tq * 25)) / SR) * np.exp(-tq * 8) + filt(rng.standard_normal(len(tq)), "lowpass", 1200) * np.exp(-tq * 30) * br
def chiado(d, lo, hi):
    return filt(rng.standard_normal(int(d * SR)), "bandpass", [lo, hi])
# 1) gota de orvalho na cara (splash molhado, perto)
put(sfx, T["gota"], ploc(700, 0.45), db(-10))
put(sfx, T["gota"] + 0.01, chiado(0.25, 1500, 6000) * np.exp(-tt_(0.25) * 18), db(-20))
# esfregando os olhos (atrito quitinoso)
for tm in np.arange(1.3, 3.1, 0.22): put(sfx, tm, chiado(0.16, 2500, 8000) * np.sin(np.pi * tt_(0.16) / 0.16), db(-33), 0.2)
# 2) chefe batendo a prancheta
put(sfx, 7.95, baque(160, 0.25, 1.0), db(-18), 0.1)
# 3) flash da saída do túnel: whoosh
x = chiado(1.0, 300, 5000) * np.sin(np.pi * np.clip(tt_(1.0) / 1.0, 0, 1)) ** 2
put(sfx, SAI - 0.7, x, db(-19))
# farejando (sniff curtinho)
for tm in [17.75, 18.05, 18.35, 19.0, 19.25]: put(sfx, tm, chiado(0.12, 3000, 9000) * np.sin(np.pi * tt_(0.12) / 0.12), db(-30), 0.0)
# 4) trombada no colega (casco contra casco)
tq = tt_(0.18); put(sfx, T["bate"], (np.sin(2 * np.pi * 1900 * tq) * 0.6 + chiado(0.18, 1500, 6000)) * np.exp(-tq * 45) + baque(120, 0.18, 0.3) * 0.6, db(-14))
# 5) biscoito: "aaah" é da trilha; puxando = rangido; escorrega; migalha estala
for tm in np.arange(T["puxa"][0], T["puxa"][1] - 0.6, 0.55):
    tq = tt_(0.4); f = 140 + 60 * np.sin(np.pi * tq / 0.4)
    put(sfx, tm, filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * rng.random(len(tq))), "bandpass", [300, 2500]) * np.sin(np.pi * tq / 0.4) * 0.25, db(-24), 0.15)
put(sfx, T["escorrega"], chiado(0.35, 1200, 7000) * np.exp(-tt_(0.35) * 9), db(-17))
put(sfx, T["escorrega"] + 0.32, baque(110, 0.35, 0.8), db(-15))
tq = tt_(0.12); put(sfx, T["escorrega"] + 0.2, chiado(0.12, 2000, 9000) * (np.random.default_rng(3).random(len(tq)) < 0.02) * 30 * np.exp(-tq * 25), db(-24), -0.2)
# 6) tênis: sombra cobrindo -> deslocamento de ar crescendo -> PISÃO gigante + tremor + biscoito esmagado
TP = T["pisao"]
x = chiado(TP - T["sombra"], 60, 900) * np.linspace(0, 1, int((TP - T["sombra"]) * SR)) ** 2.5
put(sfx, T["sombra"], x, db(-13))
tq = tt_(3.0)
boom = np.sin(2 * np.pi * np.cumsum(32 + 70 * np.exp(-tq * 6)) / SR) * np.exp(-tq * 1.6) * 1.6
boom += filt(rng.standard_normal(len(tq)), "lowpass", 300) * np.exp(-tq * 2.2) * 1.0 + filt(rng.standard_normal(len(tq)), "bandpass", [600, 4000]) * np.exp(-tq * 14) * 0.6
put(sfx, TP, np.tanh(boom * 1.4), db(-3))
# crocante do biscoito esmagado
x = np.zeros(int(0.6 * SR)); k = rng.random(len(x)) < 0.004; x[k] = rng.uniform(-1, 1, k.sum()); x = filt(x, "bandpass", [800, 6000]) * 6 * np.exp(-tt_(0.6) * 5)
put(sfx, TP + 0.03, x, db(-14), 0.3)
# borracha da sola subindo depois
put(sfx, 44.6, filt(np.sign(np.sin(2 * np.pi * np.cumsum(90 + 50 * tt_(0.5)) / SR)), "bandpass", [200, 1500]) * np.sin(np.pi * tt_(0.5) / 0.5) * 0.3, db(-26))
# 7) gota de refrigerante: whoosh caindo, SPLASH grosso, fizz contínuo
tg = T["gota_refri"]
put(sfx, tg - 0.45, chiado(0.45, 800, 4000) * np.linspace(0, 1, int(0.45 * SR)) ** 2, db(-22))
tq = tt_(1.2); spl = np.sin(2 * np.pi * np.cumsum(180 + 400 * np.exp(-tq * 20)) / SR) * np.exp(-tq * 6) + filt(rng.standard_normal(len(tq)), "bandpass", [400, 5000]) * np.exp(-tq * 7)
put(sfx, tg, spl, db(-8))
fz = np.zeros(N); k = (rng.random(N) < 1500 / SR); fz[k] = rng.uniform(-1, 1, k.sum()); fz = filt(fz, "highpass", 3500) * 3
fz *= sm(tg, tg + 0.3, t) * (1 - sm(46.4, 47.5, t)) + 0.35 * sm(46.4, 47.5, t) * (1 - sm(50.2, 50.8, t))
amb += np.stack([fz, np.roll(fz, 97)], 1) * db(-27)
# grudado: plec plec
for tm in [42.8, 43.3, 43.85, 44.3, 44.9]:
    tq = tt_(0.16); put(sfx, tm, filt(rng.standard_normal(len(tq)), "bandpass", [500, 2500]) * np.exp(-tq * 30) * np.sin(2 * np.pi * 300 * tq) * 2, db(-24), rng.uniform(-0.4, 0.4))
# 8) onda chegando e o surfe na folha
TO = T["onda"]
x = (filt(rng.standard_normal(int(1.2 * SR)), "lowpass", 900) + chiado(1.2, 1000, 6000) * 0.4) * np.linspace(0, 1, int(1.2 * SR)) ** 2
put(sfx, TO - 1.1, x, db(-14))
put(sfx, T["pula_folha"], baque(140, 0.25, 0.4), db(-20))
a, b = T["surfa"]; L = int((b - a) * SR); tq = np.arange(L) / SR
corr = filt(rng.standard_normal(L), "lowpass", 1100) * 0.8 + filt(rng.standard_normal(L), "bandpass", [1500, 6000]) * 0.3
corr *= (0.7 + 0.3 * np.sin(2 * np.pi * 0.9 * tq)) * np.minimum(1, tq / 0.2) * np.minimum(1, (b - a - tq) / 0.5)
put(sfx, a, corr, db(-17))
put(sfx, b - 0.05, baque(90, 0.4, 0.5), db(-17))   # folha encalha
# 9) desmaio: tombo de costas + patinhas tremendo
put(sfx, T["desmaia"] + 0.45, baque(85, 0.5, 0.4), db(-16))
for tm in np.arange(T["desmaia"] + 0.6, T["desmaia"] + 1.2, 0.05): put(sfx, tm, passo(br=0.6), db(-33), rng.uniform(-0.3, 0.3))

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
tr = np.zeros((N, 2))
def tp(tm, x, g, pan=0.0): put(tr, tm, x, db(g), pan)
# a) acordar: fagote sonolento (Fá maior, lento)
for k, (m, d) in enumerate([(53, 0.6), (57, 0.6), (60, 0.9), (58, 0.6), (57, 0.6), (55, 1.2)]):
    tp(0.6 + sum(dd for _, dd in [(53, 0.6), (57, 0.6), (60, 0.9), (58, 0.6), (57, 0.6), (55, 1.2)][:k]), fagote(nota(m), d), -12, -0.2)
# b) chefe: marchinha de escritório (pizz em Ré menor, 120 BPM)
B = 0.5
for k, tm in enumerate(np.arange(6.1, 14.8, B / 2)):
    tp(tm, pizz(nota([50, 57, 53, 57][k % 4] - (0 if k % 16 < 8 else 2))), -13, 0.2)
    if k % 2 == 0: tp(tm, bumbo(), -20)
tp(14.85, metais([62, 65, 69, 72], 0.7), -8)        # "Pra trilha!"
# c) corrida pelo túnel + trilha: galope cômico (Sol maior 150 BPM)
B2 = 0.4
def galope(a, b, pede=0, g=0):
    for k, tm in enumerate(np.arange(a, b, B2)):
        tp(tm, fagote(nota([43, 50, 47, 50][k % 4] + pede), 0.2), -9 + g)
        tp(tm, caixa() if k % 2 else bumbo(), (-17 if k % 2 else -14) + g)
        if k % 2 == 1: tp(tm + B2 / 2, xilo(nota([79, 83, 86, 83, 81, 78, 79, 74][(k // 2) % 8] + pede)), -20 + g, 0.35)
galope(15.3, 17.3)
# passeio na trilha: assobio leve com pizz
for k, tm in enumerate(np.arange(17.6, 26.9, 0.3)):
    if k % 2 == 0: tp(tm, pizz(nota([55, 59, 62, 59][(k // 2) % 4]), 0.25), -16, -0.2)
tp(T["bate"], slide(nota(67), nota(55), 0.35), -12)    # trombada: "uóóó"
# d) biscoito: coro celestial (acorde aberto, brilho)
tq = tt_(5.8); coro = sum(np.sin(2 * np.pi * nota(m) * tq + 0.003 * np.sin(2 * np.pi * 5 * tq) * nota(m)) for m in [60, 64, 67, 72, 76]) / 5
coro *= np.minimum(1, tq / 0.6) * np.minimum(1, (5.8 - tq) / 0.8)
tp(27.05, coro, -14)
for k in range(8): tp(27.1 + k * 0.18, xilo(nota([84, 88, 91, 96][k % 4]), 0.4), -22, 0.3 * (-1) ** k)
# esforço: tremolo tenso subindo; escorregão: tombo
for k, tm in enumerate(np.arange(33.6, 36.0, 0.12)): tp(tm, pizz(nota(45 + k // 5), 0.15), -16)
tp(T["escorrega"] + 0.05, slide(nota(72), nota(48), 0.45), -12)
# e) criança: caixinha de música inocente -> suspense crescente -> stinger no pisão
for k, m in enumerate([76, 79, 84, 79, 76, 72, 74, 79]): tp(37.0 + k * 0.32, xilo(nota(m), 0.5) * 0.7, -18, 0.25)
for k, tm in enumerate(np.arange(39.6, 41.45, 0.1)): tp(tm, fagote(nota(40 + (k % 2) * 1 + k // 4), 0.11), -11)
tp(TP + 0.4, metais([47, 50, 53, 56], 0.9), -11)
# f) refrigerante: grudado (pizz desafinado) -> surfe (galope animado com metais) -> chegada
for k, tm in enumerate(np.arange(42.5, 45.3, 0.35)): tp(tm, pizz(nota([52, 51, 52, 51][k % 4]), 0.3), -15, -0.2)
tp(T["pula_folha"], metais([67, 71, 74, 79], 0.6), -9)
galope(46.2, 50.3, pede=5, g=-1)
tp(50.35, metais([72, 76, 79, 84], 0.8), -10)
# g) "Só isso?": silêncio + cri-cri (grilo)
for k in range(3): tp(51.2 + k * 0.33, np.sin(2 * np.pi * 4500 * tt_(0.12)) * (np.sin(2 * np.pi * 60 * tt_(0.12)) > 0) * 0.4, -26, 0.4)
# picanha: festa! (fanfarra)
for k, tm in enumerate(np.arange(55.35, 57.9, 0.3)):
    tp(tm, bumbo(), -12); tp(tm + 0.15, caixa(), -16)
    if k % 2 == 0: tp(tm, metais([[60, 64, 67], [65, 69, 72], [67, 71, 74], [60, 64, 67, 72]][(k // 2) % 4], 0.45), -11)
# desmaio: trombone triste descendo
for k, m in enumerate([55, 54, 53, 52]):
    d = 0.3 if k < 3 else 1.0; tq = tt_(d); f = nota(m) * (1 + (0.03 * np.sin(2 * np.pi * 5 * tq) if k == 3 else 0))
    tp(58.3 + k * 0.3, 0.45 * filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "lowpass", 900) * np.minimum(1, tq / 0.03) * np.exp(-tq * 1.4), -12)
mus += tr * db(-13)

# ---------- vozes ----------
COL = {"COLONIA1": -0.5, "COLONIA2": 0.45, "COLONIA3": -0.15}
for i, f in enumerate(T["falas"]):
    x, sr = sf.read(f"som/falas/{i:02d}.wav"); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    q = f["quem"]; pan = 0.0; g = 1.0
    if q == "CRIANCA":     # criança gigante lá em cima: voz mais aguda, distante e ampla
        x = resample(x, int(len(x) / 1.12)); x = x * 0.8 + filt(x, "lowpass", 3000) * 0.2; pan = 0.15
    elif q in COL:
        pan = COL[q]; g = 0.75; tq = f["ini"] + np.arange(len(x)) / SR; x = x * (1 - 0.8 * sm(57.6, 57.95, tq))
    elif q == "CHEFE": pan = 0.12
    elif q == "COLEGA": pan = -0.15
    if f["ini"] < SAI:     # câmara de terra: reverberação curta e abafada
        ir = rng.standard_normal(int(0.35 * SR)) * np.exp(-np.arange(int(0.35 * SR)) / SR / 0.08) * 0.05
        x = x + filt(np.convolve(x, ir)[:len(x)], "lowpass", 2500)
    put(voz, f["ini"], x, g, pan)
# multidão ao fundo na festa (murmúrio + gritinhos)
a = T["festa"]; L = int(2.6 * SR); tq = np.arange(L) / SR
mur = filt(rng.standard_normal(L), "bandpass", [300, 2200]) * (0.6 + 0.4 * np.abs(filt(rng.standard_normal(L), "lowpass", 6) * 20).clip(0, 1)) * np.minimum(1, tq / 0.2) * np.minimum(1, (2.6 - tq) / 0.6)
put(sfx, a, mur * (1 - 0.8 * sm(57.6 - a, 57.95 - a, tq)), db(-27))

# ---------- mixagem ----------
fala = np.zeros(N)
for f in T["falas"]:
    i, j = int((f["ini"] - 0.1) * SR), int((f["ini"] + f["dur"] + 0.15) * SR); fala[i:j] = 1
fala = np.convolve(fala, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = voz + (amb + mus) * (1 - 0.5 * fala)[:, None] + sfx * (1 - 0.25 * fala)[:, None]
mix[int((DUR - 0.4) * SR):] *= np.linspace(1, 0, N - int((DUR - 0.4) * SR))[:, None]
mix /= np.abs(mix).max() / 0.89
sf.write("som/mix_bruto.wav", mix.astype(np.float32), SR)
print("ok", mix.shape)
