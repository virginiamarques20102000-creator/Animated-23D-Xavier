# Som do "Tornado — POV": vento e ronco do tornado, caneca, varal, vaca, telefone, entulho, porta,
# teto arrancado, Dona Neide passando, calmaria, vaca caindo, trilha cômica e vozes — nos tempos de cena/tempo.json.
# Saída: som/mix_bruto.wav (48 kHz, estéreo). Uso: python3 som/som.py
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000; T = json.load(open("cena/tempo.json")); DUR = T["dur"]; N = int(DUR * SR)
rng = np.random.default_rng(23)
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def env(n, a, d): e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e *= np.exp(-np.arange(n) / SR / max(d, 1e-3)); return e
def db(x): return 10 ** (x / 20)
def put(buf, tm, x, g=1.0, pan=0.0):
    i = int(tm * SR); x = x[: max(0, N - i)]
    if i < 0 or len(x) == 0: return
    if np.ndim(pan) == 0: pan = np.full(len(x), pan)
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * g * l * 1.414; buf[i:i + len(x), 1] += x * g * r * 1.414
def ruido(s): return rng.standard_normal(int(s * SR))
t = np.arange(N) / SR
def curva(pts): xs, ys = zip(*pts); return np.interp(t, xs, ys)
def sm(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
amb = np.zeros((N, 2)); sfx = np.zeros((N, 2)); mus = np.zeros((N, 2)); voz = np.zeros((N, 2))

# ---------- tornado realista: ronco de "trem de carga", uivo do vento, rajadas, chuva, granizo e trovões ----------
forca = np.clip(0.25 + 0.75 * sm(2, 30, t), 0, 1) * (1 - sm(52.6, 54.2, t))
perto = sm(30, 41.6, t) * (1 - sm(52.6, 54.2, t))           # tornado colado na casa
DENTRO = sm(34.5, 35.3, t) * (1 - sm(41.55, 41.75, t))       # dentro de casa, com teto
chuvaK = sm(6, 14, t) * (1 - sm(52.5, 54.5, t)) * (0.45 + 0.55 * forca)
def lento(fc):
    x = filt(rng.standard_normal(N), "lowpass", fc, 2); return x / (np.abs(x).max() + 1e-9)
def estalos(taxa, banda, dec):  # impulsos aleatórios (gotas, granizo)
    x = np.zeros(N); k = rng.random(N) < taxa / SR; x[k] = rng.uniform(-1, 1, k.sum())
    x = filt(x, "bandpass", banda, 2); ir = np.exp(-np.arange(int(dec * SR)) / SR / (dec / 4))
    return np.convolve(x, ir)[:N]
for c in range(2):
    rajada = np.clip(0.6 + 0.5 * lento(0.35), 0.15, 1.3)
    marrom = filt(np.cumsum(rng.standard_normal(N)), "highpass", 18); marrom /= np.abs(marrom).max()
    ronco = filt(marrom, "lowpass", 150, 4) * 3.0
    trep = 1 + 0.3 * lento(11)
    medio = filt(rng.standard_normal(N), "bandpass", [170, 650], 2) * trep
    uivo = sum(filt(rng.standard_normal(N), "bandpass", [f * 0.94, f * 1.06], 2) * np.clip(lento(0.5) + 0.2, 0, 1) for f in (330, 470, 640, 880)) * 2.2
    chiado = filt(rng.standard_normal(N), "bandpass", [1500, 6500], 2) * 0.22
    vento = (medio * 0.55 + uivo * forca + chiado) * (0.12 + 0.88 * forca) * rajada
    trem = (ronco + medio * 0.45) * (0.2 * forca + 1.15 * perto)
    chuva = (filt(rng.standard_normal(N), "highpass", 1100) * 0.22 + estalos(2500, [1800, 8000], 0.004) * 1.6) * chuvaK
    granizo = estalos(55, [1500, 5000], 0.03) * 3.5 * (sm(23, 25, t) * (1 - sm(33.5, 34.5, t)) + sm(42, 43, t) * (1 - sm(50, 52, t)))
    fora = vento + trem + chuva + granizo
    telhado_chuva = filt(estalos(1800, [150, 900], 0.01) * 2.0 * chuvaK + estalos(45, [100, 600], 0.05) * 3 * sm(23, 25, t), "lowpass", 900)
    abaf = filt(fora, "lowpass", 380, 2) * 0.8 + filt(trem, "lowpass", 120) * 0.6
    amb[:, c] += (fora * (1 - DENTRO) + (abaf + telhado_chuva) * DENTRO) * db(-13.5)
# trovões: estalo + ribombo longo
def trovao(dur, estalo):
    n = int(dur * SR); tt = np.arange(n) / SR
    rib = filt(rng.standard_normal(n), "lowpass", 140, 2) * 5 * np.exp(-tt / (dur * 0.35)) * (0.6 + 0.4 * np.abs(filt(rng.standard_normal(n), "lowpass", 3) * 30).clip(0, 1.5))
    rib *= np.minimum(1, tt / (0.02 if estalo else 0.5))
    cr = filt(rng.standard_normal(n), "highpass", 900) * np.exp(-tt / 0.08) * 1.5 * estalo
    return np.tanh(rib + cr)
for tm, d, g, e, pn in [(3.3, 5, -14, 0, -0.5), (13.4, 4.5, -12, 0, 0.4), (26.6, 5, -11, 0.3, -0.3), (40.8, 5.5, -6, 1, 0.1), (50.6, 4, -13, 0.2, 0.5)]:
    x = trovao(d, e)
    if 34.6 < tm < 41.6: x = filt(x, "lowpass", 600)
    put(amb, tm, x, db(g), pan=pn)
# destroços batendo ao longe (madeira, chapas)
for tm in np.arange(9, 52, 1.3):
    tm += rng.uniform(0, 0.9); n = int(0.25 * SR); tt = np.arange(n) / SR
    if rng.random() < 0.5: x = filt(ruido(0.25), "bandpass", [300, 2500]) * np.exp(-tt * 30)
    else: x = sum(np.sin(2 * np.pi * f * tt) for f in rng.uniform(300, 2600, 5)) * np.exp(-tt * 9) * 0.3 + filt(ruido(0.25), "highpass", 2000) * np.exp(-tt * 40)
    if 34.6 < tm < 41.6: x = filt(x, "lowpass", 500)
    put(amb, tm, x, db(-26) * (0.4 + forca[int(tm * SR)]), pan=rng.uniform(-0.9, 0.9))

# lâmpada do banheiro zumbindo/piscando
pisca = np.where((t > 38) & (t < 41.6), (np.sin(t * 29) + np.sin(t * 11.3) > -0.9) * 1.0, 1.0)
zumb = (np.sin(2 * np.pi * 120 * t) * 0.5 + np.sin(2 * np.pi * 240 * t) * 0.25) * DENTRO * pisca
amb += zumb[:, None] * db(-42)
# calmaria: passarinhos
def piu(f0=3200):
    n = int(0.12 * SR); tt = np.arange(n) / SR; f = f0 * (1 + 0.25 * np.sin(np.pi * tt / 0.12))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.12)
for tm in np.arange(53.8, 59.5, 0.55):
    f0 = rng.uniform(2800, 4200)
    for k in range(rng.integers(2, 4)): put(amb, tm + k * 0.13 + rng.uniform(0, 0.2), piu(f0), db(-34), pan=rng.uniform(-0.7, 0.7))
# um galo de longe, porque já é dia de novo
n = int(1.1 * SR); tt = np.arange(n) / SR; f = 520 + 260 * np.interp(tt, [0, 0.15, 0.3, 0.8, 1.1], [0, 1, 0.8, 0.9, 0])
x = filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "bandpass", [700, 2500]) * np.interp(tt, [0, 0.05, 1.0, 1.1], [0, 1, 0.7, 0])
put(amb, 54.6, x, db(-34), pan=-0.6)

# ---------- objetos ----------
def baque(dur=0.6, f=55):
    n = int(dur * SR); tt = np.arange(n) / SR
    return np.tanh((np.sin(2 * np.pi * f * tt * (1 + np.exp(-tt * 10))) * np.exp(-tt * 9) * 1.4 + filt(rng.standard_normal(n), "lowpass", 600) * np.exp(-tt * 14)) * 1.3)
def vidro(dur=0.7):
    n = int(dur * SR); tt = np.arange(n) / SR; x = filt(rng.standard_normal(n), "highpass", 2500) * np.exp(-tt * 9)
    for _ in range(14):
        i = int(rng.uniform(0, 0.4) * SR); m = int(0.12 * SR); f = rng.uniform(2500, 7000)
        x[i:i + m] += np.sin(2 * np.pi * f * np.arange(m) / SR)[: n - i] * np.exp(-np.arange(m) / SR * 40)[: n - i] * 0.5
    return x * 0.6
def whoosh(dur=0.45, f1=400, f2=2500):
    n = int(dur * SR); tt = np.arange(n) / SR; x = rng.standard_normal(n); y = np.zeros(n)
    for a in range(0, n, 2400): b = min(n, a + 2400); fc = f1 + (f2 - f1) * np.sin(np.pi * a / n); y[a:b] = filt(x[a:b], "bandpass", [fc * 0.7, fc * 1.3])
    return y * np.sin(np.pi * tt / dur) ** 1.5
# café: um gole tranquilo
n = int(0.5 * SR); put(sfx, 2.0, filt(ruido(0.5), "bandpass", [300, 1200]) * np.sin(np.linspace(0, np.pi, n)) ** 2 * 0.5, db(-30))
put(sfx, 2.55, filt(ruido(0.12), "lowpass", 500) * env(int(0.12 * SR), 0.005, 0.03), db(-26))  # "gulp"
# a caneca cai e quebra
put(sfx, T["caneca"], whoosh(0.35, 600, 1500), db(-28))
put(sfx, T["caneca_quebra"], np.pad(baque(0.25, 220) * 0.5, (0, int(0.55 * SR))) + vidro(0.8), db(-14), pan=0.1)
# chicotes de câmera
for tm in T["chicotes"]: put(sfx, tm - 0.05, whoosh(0.4), db(-25), pan=rng.uniform(-0.3, 0.3))
# varal: roupa batendo e voando
a = T["varal"]; n = int(3.2 * SR); tt = np.arange(n) / SR
flap = filt(rng.standard_normal(n), "bandpass", [300, 2200]) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 9 * tt + 2 * np.sin(2 * np.pi * 1.3 * tt)))) * np.exp(-tt * 0.7)
put(sfx, a - 0.2, flap, db(-20), pan=np.linspace(0.6, -0.4, n))
# vaca: muuu
def muu(dur=1.4, f0=118, medo=0.0):
    n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
    f = f0 * (1 + 0.25 * np.interp(u, [0, 0.15, 0.6, 1], [0, 1, 0.8, -0.2]) + medo * 0.4 * np.sin(np.pi * u)) * (1 + 0.012 * np.sin(2 * np.pi * 6 * tt))
    x = 2 * ((np.cumsum(f) / SR) % 1) - 1 + 0.1 * rng.standard_normal(n)
    abre = np.interp(u, [0, 0.2, 1], [0, 1, 0.6])  # "mmm" -> "uuu"
    y = filt(x, "lowpass", 250) * (1 - abre * 0.4) + filt(x, "bandpass", [280, 520]) * abre * 1.4 + filt(x, "bandpass", [700, 1000]) * abre * 0.3
    return np.tanh(y * 2) * np.interp(u, [0, 0.08, 0.85, 1], [0, 1, 0.9, 0]) * 0.7
a, b = T["vaca"]; put(sfx, a + 0.4, muu(1.8, 125, 1.0), db(-15), pan=-0.4)
put(sfx, a + 2.4, muu(1.3, 135, 1.2), db(-17), pan=0.3)
# telefone: bipes de discagem e linha
for k, (f1, f2) in enumerate([(697, 1209), (852, 1477), (852, 1477)]):
    n = int(0.09 * SR); tt = np.arange(n) / SR; put(sfx, T["telefone"] + k * 0.13, (np.sin(2 * np.pi * f1 * tt) + np.sin(2 * np.pi * f2 * tt)) * 0.3, db(-26), pan=-0.3)
# lixeira e cadeira de plástico voando perto
n = int(0.9 * SR); tt = np.arange(n) / SR
lata = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in [(140, 14), (310, 18), (690, 26), (1350, 34)]) * 0.45
for k in range(4): put(sfx, T["lixeira"] + k * 0.21 + rng.uniform(0, 0.05), lata * (1 - k * 0.2) + filt(ruido(0.9), "bandpass", [800, 4000]) * env(n, 0.001, 0.03), db(-15 - k * 2), pan=0.5 - k * 0.25)
put(sfx, T["lixeira"] - 0.25, whoosh(0.6, 300, 1500), db(-18), pan=0.5)
put(sfx, 27.7, whoosh(0.8, 250, 1200), db(-19), pan=-0.5)
n = int(0.15 * SR); put(sfx, 28.6, filt(ruido(0.15), "bandpass", [500, 2500]) * env(n, 0.001, 0.04), db(-20), pan=0.2)  # cadeira bate
# passos correndo e porta do banheiro
for tm in T["passos"]: n = int(0.12 * SR); put(sfx, tm, filt(ruido(0.12), "lowpass", 900) * env(n, 0.002, 0.03) + baque(0.12, 80) * 0.3, db(-18))
put(sfx, T["porta_banheiro"], baque(0.6, 75), db(-8))
put(sfx, T["porta_banheiro"] + 0.06, filt(ruido(0.15), "highpass", 2500) * env(int(0.15 * SR), 0.001, 0.04), db(-22))  # trinco
put(sfx, T["senta"], baque(0.3, 140) * 0.5 + filt(ruido(0.3), "bandpass", [300, 1500]) * env(int(0.3 * SR), 0.002, 0.05), db(-18))  # tampa do vaso
# teto arrancado: estalos de madeira e a rajada
tm = T["teto"]
for k in range(7):
    n = int(0.18 * SR); put(sfx, tm - 0.35 + k * 0.07 + rng.uniform(0, 0.04), filt(ruido(0.18), "bandpass", [250, 2500]) * env(n, 0.001, 0.03) * 1.3, db(-12), pan=rng.uniform(-0.4, 0.4))
put(sfx, tm, baque(1.0, 45), db(-7))
n = int(2.5 * SR); tt = np.arange(n) / SR
put(sfx, tm, (filt(rng.standard_normal(n), "bandpass", [100, 3000]) * 0.8 + filt(rng.standard_normal(n), "lowpass", 120) * 2) * np.exp(-tt * 1.4) * np.minimum(1, tt / 0.04), db(-9))
# Dona Neide passando voando, da esquerda para a direita, cadeira rangendo
a, b = T["neide_voa"]; n = int((b - a) * SR); tt = np.arange(n) / SR; u = tt / (b - a)
put(sfx, a, whoosh(b - a, 300, 1400) * 1.4, db(-17), pan=np.linspace(-0.9, 0.9, n))
for k in range(6):
    m = int(0.35 * SR); tm2 = np.arange(m) / SR
    rang = filt(2 * ((np.cumsum(380 + 160 * np.sin(np.pi * tm2 / 0.35)) / SR) % 1) - 1, "bandpass", [600, 2400]) * np.sin(np.pi * tm2 / 0.35) * (0.7 + 0.3 * np.sign(np.sin(2 * np.pi * 40 * tm2)))
    pk = 0.3 + k * 0.7; put(sfx, a + pk, rang * 0.5, db(-22), pan=-0.9 + 1.8 * pk / (b - a))
# vaca caindo do céu: assobio de queda, pancada, muuu
a, b = T["vaca_cai"], T["vaca_bate"]; n = int((b - a + 0.05) * SR); tt = np.arange(n) / SR
put(sfx, a, filt(rng.standard_normal(n), "bandpass", [300, 2500]) * (tt / (b - a)) ** 2 * 0.9, db(-14))
put(sfx, b, baque(0.9, 40), db(-4))
put(sfx, b + 0.02, filt(ruido(0.5), "bandpass", [200, 3000]) * env(int(0.5 * SR), 0.001, 0.08), db(-14))
put(sfx, b + 0.05, vidro(0.6) * 0.6, db(-20), pan=-0.3)  # azulejos
put(sfx, T["muu"], muu(1.5, 112, 0.0), db(-11))

# ---------- trilha cômica feita por código ----------
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def pluck(f, dur=0.35):  # cavaquinho
    n = int(dur * SR); tt = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (9 + 5 * k)) for k, a in [(1, 1), (2, 0.6), (3, 0.35), (4, 0.2)]) * np.minimum(1, tt / 0.002)
def tuba(f, dur=0.3):
    n = int(dur * SR); tt = np.arange(n) / SR; x = 2 * ((tt * f) % 1) - 1
    return filt(x, "lowpass", 500) * np.minimum(1, tt / 0.015) * np.exp(-tt * 5)
def metal(fs, dur=0.25):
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
def orgao(fs, dur):  # órgão de "música de elevador"
    n = int(dur * SR); tt = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt) for f in fs) / len(fs)
    return x * (1 + 0.15 * np.sin(2 * np.pi * 6 * tt)) * np.minimum(1, tt / 0.05) * np.minimum(1, (dur - tt) / 0.08)
trilha = np.zeros((N, 2))
def tp(tm, x, gdb, pan=0.0): put(trilha, tm, x, db(gdb), pan)
# 1) manhã tranquila: cavaquinho alegre (Dó maior, 110 BPM) até o tornado aparecer
B = 60 / 110; ac = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
for k, tm in enumerate(np.arange(0.1, 4.35, B / 2)):
    c = ac[(k // 4) % 4]; tp(tm, pluck(nota(c[k % 3] + (12 if k % 2 else 0))), -10, pan=-0.2)
    if k % 4 == 0: tp(tm, pluck(nota(c[0] - 12), 0.5), -8)
tp(4.45, metal([nota(57), nota(60), nota(63), nota(66)], 0.7), -4)  # susto
# 2) correria cômica (Ré menor, 160 BPM): tuba, caixa, metais, xilofone
B2 = 60 / 160; BAIXO = [38, 45, 38, 45, 36, 43, 37, 45]
def corre(a, b, pede=0, g=0):
    for k, tm in enumerate(np.arange(a, b, B2)):
        tp(tm, tuba(nota(BAIXO[(k // 2) % 8] - 12 + pede)), -6 + g)
        tp(tm, caixa() if k % 2 else bumbo(), (-14 if k % 2 else -10) + g)
        if k % 8 == 0: tp(tm, metal([nota(62 + pede), nota(65 + pede), nota(69 + pede)]), -12 + g)
        if k % 4 == 1: tp(tm, xilo(nota([74, 77, 81, 77, 74, 69, 72, 69][(k // 4) % 8] + pede)), -17 + g, pan=0.35)
corre(5.0, 19.3)
# ligação: suspense bobo com pizzicato
for k, tm in enumerate(np.arange(19.4, 33.7, 60 / 120)):
    tp(tm, pluck(nota([50, 53, 50, 53, 48, 52, 49, 52][k % 8]), 0.3), -9, pan=0.15)
    if k % 2: tp(tm + 0.25, pluck(nota([62, 65, 62, 64][(k // 2) % 4]), 0.2), -16, pan=-0.3)
corre(33.75, 36.6, pede=2)
# banheiro: música de elevador, tranquila demais
for k, tm in enumerate(np.arange(36.9, 41.5, 1.1)):
    fs = [[60, 64, 67, 71], [57, 60, 64, 67], [62, 65, 69, 72], [55, 59, 62, 65]][k % 4]
    tp(tm, orgao([nota(m) for m in fs], min(1.1, 41.55 - tm)), -17)
    tp(tm + 0.55, xilo(nota(fs[-1] + 12), 0.5), -22, pan=0.3)
# teto foi embora: metais e correria de novo
tp(41.6, metal([nota(56), nota(59), nota(62), nota(65), nota(68)], 0.9), -3)
corre(42.2, 52.6, pede=3, g=-1)
# calmaria: flautinha
for k, (m, d) in enumerate([(72, 0.5), (76, 0.5), (79, 0.5), (84, 1.0)]):
    n = int(d * SR); tt = np.arange(n) / SR
    tp(53.3 + k * 0.5, np.sin(2 * np.pi * nota(m) * tt + 0.3 * np.sin(2 * np.pi * 5 * tt)) * np.minimum(1, tt / 0.03) * np.minimum(1, (d - tt) / 0.1), -19, pan=0.2)
# trombone triste no fim
for k, m in enumerate([55, 54, 53, 52]):
    n = int((0.33 if k < 3 else 0.9) * SR); tt = np.arange(n) / SR
    f = nota(m) * (1 + (0.025 * np.sin(2 * np.pi * 5 * tt) if k == 3 else 0))
    tp(58.0 + k * 0.33, filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "lowpass", 900) * np.minimum(1, tt / 0.03) * np.exp(-tt * 1.5), -13)
trilha *= curva([(0, 1), (55.3, 1), (55.4, 0), (DUR, 0)])[:, None] + curva([(0, 0), (57.99, 0), (58.0, 1), (DUR, 1)])[:, None]
mus += trilha * db(-14)

# ---------- vozes ----------
for i, f in enumerate(T["falas"]):
    x, sr = sf.read(f"som/falas/{i:02d}.wav"); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    if f["quem"] == "ATENDENTE":  # pelo telefone
        x = np.tanh(filt(x, "bandpass", [350, 3200], 4) * 2.2) * 0.55; pan = -0.25
    else:
        pan = 0.0
        if i != len(T["falas"]) - 1: x = np.tanh(x * 1.4) / np.tanh(1.4)
        if f["quem"] == "NEIDE": x = x * 0.75 + filt(x, "lowpass", 2500) * 0.2; pan = 0.45 if f["ini"] < 30 else 0.2
        if 36.6 < f["ini"] < 41.6:  # dentro do banheiro azulejado
            ir = rng.standard_normal(int(0.4 * SR)) * np.exp(-np.arange(int(0.4 * SR)) / SR / 0.11) * 0.06
            x = x + np.convolve(x, ir)[:len(x)]
    put(voz, f["ini"], x, 1.0, pan)
voz *= db(-1)

# ---------- mixagem ----------
fala = np.zeros(N)
for f in T["falas"]:
    i, j = int((f["ini"] - 0.1) * SR), int((f["ini"] + f["dur"] + 0.15) * SR); fala[i:j] = 1
fala = np.convolve(fala, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = voz + (amb + mus) * (1 - 0.55 * fala)[:, None] + sfx * (1 - 0.3 * fala)[:, None]
mix[int((DUR - 0.4) * SR):] *= np.linspace(1, 0, N - int((DUR - 0.4) * SR))[:, None]
mix /= np.abs(mix).max() / 0.89
sf.write("som/mix_bruto.wav", mix.astype(np.float32), SR)
print("ok", mix.shape)
