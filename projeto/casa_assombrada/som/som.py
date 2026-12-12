# Som da "Casa assombrada — POV": vento, grilos, casa rangendo, porta que abre e bate, relógio que volta a andar,
# celular vibrando lá em cima, sussurros em volta, panela caindo, porão (goteira, cano, lâmpada zumbindo),
# passos sincronizados com a câmera, respiração ofegante e coração; trilha nova (baixinha e assustadora) e as vozes.
# Saída: som/mix_bruto.wav (48 kHz, estéreo). Uso: python3 som/som.py
exec(open("som/_helpers.py").read())
import re
from scipy.signal import fftconvolve
def soma(*xs):
    n = max(len(x) for x in xs); y = np.zeros(n)
    for x in xs: y[:len(x)] += x
    return y
def clamp(x, a=0.0, b=1.0): return np.minimum(b, np.maximum(a, x))
T_ABRE, T_BATE, T_CIDA, T_PANELA, T_JUVE, T_PORAO, T_MRB, T_VEND = 5.6, 8.0, 20.6, 42.4, 44.5, 56.3, 63.5, 77.4
T_FIM = 93.35
SUSTOS = [T_BATE, T_CIDA, T_PANELA, T_JUVE, T_VEND, T_FIM]
PULOS = [(8.18, 0.45), (20.56, 1.0), (44.42, 0.9), (63.03, 0.5), (77.37, 1.0), (T_FIM, 1.25)]   # aparições de susto (instante, força)
FORA = 1 - sm(6.9, 7.6, t) + sm(77.0, 77.5, t)                 # a câmera está do lado de fora
PORAO = sm(61.0, 63.0, t) * (1 - sm(77.0, 77.5, t))
DENTRO = 1 - FORA

# ---------- trajeto da câmera (o mesmo do c_camera.js) para sincronizar os passos ----------
js = open("cena/js/src/c_camera.js").read()
CAMK = np.array([[float(v) for v in k.split(",")] for k in re.findall(r"\[([-\d.]+, [-\d.]+, [-\d.]+, [-\d.]+)\]", js[js.index("const CAMK"):js.index("// interpolação")])])
def trajeto(tq):
    from scipy.interpolate import PchipInterpolator
    return np.stack([PchipInterpolator(CAMK[:, 0], CAMK[:, c])(np.clip(tq, 0, CAMK[-1, 0])) for c in (1, 2, 3)], 1)
tf = np.arange(0, DUR, 1 / 240); P = trajeto(tf)
vel = np.hypot(np.gradient(P[:, 0], tf), np.gradient(P[:, 2], tf))
def ofego(x):
    o = 0.25 + sum(1.1 * np.exp(-(x - s) / 4.5) * (x > s) for s in SUSTOS)
    o += 0.5 * sm(60.3, 61, x) * (1 - sm(63, 64, x)) + 1.0 * sm(83.8, 85, x) * (1 - 0.3 * sm(90, 94, x)); return np.minimum(1.6, o)

# ======================= AMBIENTE =======================
# vento lá fora: rajadas; dentro da casa ele chega abafado e uivando pelas frestas
raj = 0.55 + 0.45 * np.sin(2 * np.pi * 0.07 * t + 1.3) * np.sin(2 * np.pi * 0.031 * t)
vento = ruidoN(250, 1800) * raj
uivo = filt(rng.standard_normal(N), "bandpass", [380, 520], 2); uivo = uivo / np.abs(uivo).max() * (0.4 + 0.6 * np.clip(np.sin(2 * np.pi * 0.045 * t) * 1.5, 0, 1))
v_fora = vento * FORA * db(-25) + filt(vento, "lowpass", 500) * DENTRO * db(-29) + uivo * DENTRO * (1 - PORAO * 0.6) * db(-31)
amb += np.stack([v_fora, np.roll(v_fora, 2200)], 1)
# grilos e uma coruja (só fora)
for k in range(140):
    tm = rng.uniform(0, DUR); g = FORA[min(N - 1, int(tm * SR))]
    if g < 0.1: continue
    d = rng.uniform(0.15, 0.4); tq = tt_(d); x = np.sin(2 * np.pi * rng.uniform(4300, 5200) * tq) * (np.sin(2 * np.pi * 45 * tq) > 0.2) * np.sin(np.pi * tq / d)
    put(amb, tm, x, db(-41) * g, rng.uniform(-0.9, 0.9))
def coruja(tm, g, pan):
    for i, (dt, d) in enumerate([(0, 0.32), (0.55, 0.18), (0.8, 0.5)]):
        tq = tt_(d); f = 410 * (1 - 0.06 * tq / d); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tq / d) ** 1.5; put(amb, tm + dt, filt(x, "lowpass", 900), g, pan)
coruja(3.6, db(-31), -0.6); coruja(90.2, db(-32), 0.5)
# balanço rangendo no ritmo em que balança (pontos de virada da corda)
for k in range(12):
    tm = (np.pi / 2 + k * np.pi) / 1.35
    if tm < 7.5: put(amb, tm, rangido(0.4, 260 + 30 * (k % 2)), db(-33), -0.55)
# casa por dentro: tom de sala grave, estalos de madeira, goteira na cozinha
sala = ruidoN(40, 160) * 0.8 + np.sin(2 * np.pi * 47 * t) * 0.05
amb += np.stack([sala, np.roll(sala, 900)], 1) * (DENTRO * db(-31))[:, None]
for tm in [9.1, 13.7, 17.2, 19.9, 23.0, 27.8, 33.1, 38.6, 41.1, 47.9, 52.3, 55.2, 66.8, 70.4, 73.1]:
    put(amb, tm, rangido(rng.uniform(0.25, 0.7), rng.uniform(160, 380)), db(-30 + rng.uniform(-3, 2)), rng.uniform(-0.8, 0.8))
    put(amb, tm + rng.uniform(0.3, 1.0), toc(rng.uniform(140, 260), 0.15), db(-36), rng.uniform(-0.8, 0.8))
def gota(f0):
    tq = tt_(0.12); f = f0 * (1 + 1.5 * np.exp(-tq * 60)); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tq * 40)
for tm in np.arange(42.6, 61.0, 1.37): put(amb, tm + rng.uniform(-0.1, 0.1), gota(rng.uniform(900, 1300)), db(-35), 0.4)
for tm in np.arange(61.2, 77.0, 1.9): put(amb, tm + rng.uniform(-0.2, 0.2), gota(rng.uniform(700, 1000)), db(-33), -0.5)
# porão: zumbido de cano e gemido metálico
cano = np.sin(2 * np.pi * 61 * t + 2 * np.sin(2 * np.pi * 0.2 * t)) * 0.4 + ruidoN(80, 300) * 0.5
amb += np.stack([cano, cano], 1) * (PORAO * db(-31))[:, None]
for tm in [65.6, 71.2]:
    d = 2.2; tq = tt_(d); f = 95 * (1 + 0.25 * np.sin(np.pi * tq / d)); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.6 + 0.4 * (rng.random(len(tq)) < 0.3))
    put(amb, tm, filt(x, "bandpass", [120, 700]) * np.sin(np.pi * tq / d), db(-31), 0.5)
# lâmpada do porão: zumbido que falha (mesmo padrão de liga/desliga da imagem)
def n1(x):
    i = np.floor(x); f = x - i; h = lambda k: (np.sin(k * 127.1 + 311.7) * 43758.5453) % 1; u = f * f * (3 - 2 * f); return (h(i) + (h(i + 1) - h(i)) * u) * 2 - 1
on = ((t > 63.3) & (t < 77)) * np.where(n1(t * 17) > np.where(t < 64.2, 0.2, -0.75), 1.0, 0.1)
zum = (np.sin(2 * np.pi * 120 * t) + 0.5 * np.sin(2 * np.pi * 240 * t) + 0.3 * filt(rng.standard_normal(N), "bandpass", [2000, 6000])) * on
estalo = filt(rng.standard_normal(N), "highpass", 2500) * np.abs(np.diff(on, prepend=0)) * 6
amb += np.stack([zum, zum], 1) * db(-37) + np.stack([estalo, estalo], 1) * db(-30)

# ======================= EFEITOS =======================
def piso_madeira(br=1.0):
    d = 0.22; tq = tt_(d); x = filt(rng.standard_normal(len(tq)), "bandpass", [90, 900]) * np.exp(-tq * 28) + 0.4 * np.sin(2 * np.pi * rng.uniform(85, 120) * tq) * np.exp(-tq * 30)
    if rng.random() < 0.35: x = soma(x, 0.5 * rangido(0.2, rng.uniform(250, 420)))
    return x * br
def passo_grama(br=1.0):
    d = 0.2; tq = tt_(d); return filt(rng.standard_normal(len(tq)), "bandpass", [600, 5000]) * np.exp(-tq * 20) * br * (rng.random(len(tq)) < 0.6) + filt(rng.standard_normal(len(tq)), "lowpass", 300) * np.exp(-tq * 35) * br
def passo_concreto(br=1.0):
    d = 0.16; tq = tt_(d); return filt(rng.standard_normal(len(tq)), "bandpass", [900, 6000]) * np.exp(-tq * 45) * br + filt(rng.standard_normal(len(tq)), "lowpass", 220) * np.exp(-tq * 40) * br
# passos onde a câmera pisa (mesma fórmula do balanço da imagem: pisada em cada cruzamento por zero)
F = 1.6 + 1.0 * np.clip(vel / 3 - 0.3, 0, 1); anda = np.clip(vel / 1.1, 0, 1); ph = np.sin(np.pi * 2 * F * tf)
cr = np.where((np.sign(ph[1:]) != np.sign(ph[:-1])) & (anda[1:] > 0.25))[0]
ult = -1
for i in cr:
    tm = tf[i]
    if tm - ult < 0.18: continue
    ult = tm; x, y, z = P[i]; br = 0.5 + 0.5 * anda[i]; pan = 0.15 * (-1) ** len(str(i))
    if 60.4 < tm < 63.3: put(sfx, tm, soma(piso_madeira(1.4), rangido(0.3, rng.uniform(180, 300))), db(-17) * br, pan)
    elif y < 0.3 and x > 3: put(sfx, tm, passo_concreto(), db(-20) * br, pan)
    elif z > 2.7 or x > 8: put(sfx, tm, passo_grama(), db(-21 + 3 * (tm > 83)) * br, pan)
    else: put(sfx, tm, piso_madeira(), db(-18) * br, pan)
put(sfx, 0.45, tapa(0.05), db(-19), 0.3)   # clique da lanterna
put(sfx, 4.95, piso_madeira(1.5), db(-15)); put(sfx, 5.3, piso_madeira(1.5), db(-15))
# porta da frente: rangido longo abrindo sozinha, depois a batida
d = 1.4; tq = tt_(d); f = 210 * (1 + 0.5 * np.sin(np.pi * tq / d * 1.3) + 0.15 * np.sin(2 * np.pi * 3.1 * tq))
x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * (rng.random(len(tq)) < 0.35))
put(sfx, T_ABRE, filt(x, "bandpass", [300, 2400]) * np.sin(np.pi * tq / d) ** 0.7, db(-19), -0.1)
tq = tt_(2.0); bate = filt(rng.standard_normal(len(tq)), "lowpass", 260) * np.exp(-tq * 6) * 1.5 + np.sin(2 * np.pi * 48 * tq) * np.exp(-tq * 4) + filt(rng.standard_normal(len(tq)), "bandpass", [1500, 6000]) * np.exp(-tq * 30) * 0.6
put(sfx, T_BATE + 0.1, bate, db(-6), 0.0)
for k, dt in enumerate([0.25, 0.4, 0.62]): put(sfx, T_BATE + 0.1 + dt, toc(rng.uniform(300, 600), 0.2), db(-22 - 3 * k), rng.uniform(-0.5, 0.5))   # quadros e vidros tremendo
put(sfx, T_BATE + 0.1, whoosh(0.5, 200, 1500), db(-18))
# maçaneta: chacoalha e ele bate na porta
for tm in np.arange(9.75, 11.9, 0.13):
    tq = tt_(0.08); put(sfx, tm + rng.uniform(0, 0.03), filt(rng.standard_normal(len(tq)), "bandpass", [1800, 7000]) * np.exp(-tq * 50), db(-24), 0.1)
for tm in [10.6, 10.95, 11.35]: put(sfx, tm, baque(70, 0.4, 0.6), db(-12), 0.0)
# celular vibrando lá em cima da escada (abafado, longe)
vib = (np.sin(2 * np.pi * 175 * t) * 0.6 + filt(rng.standard_normal(N), "bandpass", [150, 400]) * 0.4) * ((t > 12.1) & (t < 15.2)) * ((t * 2.5) % 1 < 0.55)
amb += np.stack([vib * 0.7, vib], 1) * db(-33)
# lustre rangendo depois da batida
for k in range(7): put(sfx, T_BATE + 0.5 + k * 1.31, rangido(0.5, 520 + 40 * (k % 2)), db(-28 - 2 * k), 0.1)
# relógio volta a andar sozinho (tic... tac), até ele sair do hall
for k in range(30):
    tm = 16.1 + 0.2 + k * np.pi / 3.6
    if tm > 42: break
    put(sfx, tm, soma(toc(1500 if k % 2 else 1150, 0.06) * 0.8, 0.3 * toc(400, 0.1)), db(-27 - 8 * sm(38, 42, tm)), 0.55)
# panela despencando: pancadas metálicas, quiques, tampa rodando cada vez mais rápido até parar
def metal(f0, d=1.2, br=1.0):
    tq = tt_(d); x = sum(np.sin(2 * np.pi * f0 * r * tq + rng.random() * 6) * np.exp(-tq * (3 + 2 * r)) / r for r in (1, 2.76, 5.4, 8.9))
    return x * br + filt(rng.standard_normal(len(tq)), "bandpass", [2000, 9000]) * np.exp(-tq * 40) * 0.5 * br
put(sfx, T_PANELA + 0.38, metal(310, 1.5), db(-9), -0.4)
for k, dt in enumerate([0.62, 0.8, 0.93]): put(sfx, T_PANELA + dt, metal(330, 0.6, 0.6), db(-15 - 3 * k), -0.35)
put(sfx, T_PANELA + 0.3, metal(620, 0.8), db(-13), -0.2)
tm = T_PANELA + 0.35; k = 0
while tm < T_PANELA + 2.3:
    bt = tm - T_PANELA - 0.3; per = 0.18 / (1 + bt * 1.8); put(sfx, tm, metal(640 + 30 * (k % 2), 0.15, 0.6), db(-19 - 4 * bt), -0.2); tm += per; k += 1
# porta do porão abrindo sozinha
d = 1.8; tq = tt_(d); f = 150 * (1 + 0.6 * np.sin(np.pi * tq / d) + 0.2 * np.sin(2 * np.pi * 2.3 * tq)); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (0.5 + 0.5 * (rng.random(len(tq)) < 0.3))
put(sfx, T_PORAO, filt(x, "bandpass", [220, 1800]) * np.sin(np.pi * tq / d), db(-19), 0.5)
# barra de supino batendo no suporte quando o maromba aparece
put(sfx, T_MRB + 0.15, metal(180, 0.9, 0.7), db(-22), -0.2)
# subindo na janela: madeira e terra raspando; queda de costas no poço
put(sfx, 75.4, chiado(0.5, 300, 3000) * np.sin(np.pi * np.linspace(0, 1, int(0.5 * SR))), db(-24))
put(sfx, 76.5, chiado(0.8, 400, 4000) * np.sin(np.pi * np.linspace(0, 1, int(0.8 * SR))), db(-22))
put(sfx, 77.95, baque(60, 0.6, 1.0), db(-9)); put(sfx, 78.0, passo_grama(1.6), db(-14))
put(sfx, 80.2, chiado(1.0, 500, 4000) * np.sin(np.pi * np.linspace(0, 1, SR)), db(-27))

# respiração dele: inspira e expira ofegando (ritmo do fôlego da câmera), some quando ele fala
eu = np.zeros(N)
for f in T["falas"]:
    if f["quem"] == "EU": eu[int((f["ini"] - 0.15) * SR):int((f["ini"] + f["dur"] + 0.1) * SR)] = 1
eu = np.convolve(eu, np.ones(int(0.2 * SR)) / int(0.2 * SR), "same")
OF = np.interp(t, tf, ofego(tf)); fr = 0.28 + 0.75 * np.clip(OF - 0.25, 0, 1)
fase = np.cumsum(fr) / SR
ciclo = fase % 1
insp = np.sin(np.pi * np.clip(ciclo / 0.42, 0, 1)) ** 1.5 * (ciclo < 0.42)
expi = np.sin(np.pi * np.clip((ciclo - 0.45) / 0.5, 0, 1)) ** 1.2 * (ciclo >= 0.45) * (ciclo < 0.95)
ar = rng.standard_normal(N)
r_in = filt(ar, "bandpass", [900, 4200]) * insp * 0.7
r_ex = (filt(ar, "bandpass", [500, 1700]) + 0.5 * filt(ar, "bandpass", [2200, 3200])) * expi
resp = (r_in + r_ex) * (0.25 + 0.75 * np.clip(OF / 1.2, 0, 1)) * (1 - eu)
sfx += np.stack([resp, resp], 1) * db(-25)
# coração: mais forte e rápido nos momentos de medo
def batida():
    tq = tt_(0.18); return np.sin(2 * np.pi * 52 * tq * (1 - 0.3 * tq / 0.18)) * np.exp(-tq * 22)
med = np.clip(OF - 0.3, 0, 1) * 0.6 + 0.6 * (sm(15.8, 20.4, t) * (1 - sm(20.6, 24, t)) + sm(40, 44.4, t) * (1 - sm(44.5, 47, t)) + sm(59, 63.4, t) * (1 - sm(63.6, 64.5, t)) + sm(73.6, 77.3, t) * (1 - sm(80, 82, t)))
tm = 2.0
while tm < DUR - 1:
    m = med[int(tm * SR)]; bpm = 70 + 75 * min(1, m)
    if m > 0.12: put(sfx, tm, batida(), db(-21) * min(1, m), 0); put(sfx, tm + 0.22 * 70 / bpm, batida() * 0.7, db(-21) * min(1, m), 0)
    tm += 60 / bpm

# ======================= TRILHA (nova, baixinha, assustadora) =======================
# zumbido grave contínuo: cluster lá-sib-mi bem embaixo, respirando devagar
def drone(ms, g):
    x = 0
    for m in ms:
        for dd in (-0.25, 0.25): f = nota(m) * (1 + dd / 100) * (1 + 0.002 * np.sin(2 * np.pi * 0.1 * t + m)); x = x + np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * (2 * ((np.cumsum(f * 2) / SR) % 1) - 1)
    return filt(x / len(ms), "lowpass", 380) * g
resp_m = 0.65 + 0.35 * np.sin(2 * np.pi * t / 11)
dro = drone([33, 34, 40], 1.0) * resp_m * (0.7 + 0.5 * sm(15, 20, t)) * (1 - 0.4 * sm(86, 92, t))
tr += np.stack([dro, np.roll(dro, 1200)], 1) * db(-14)
# cordas em segunda menor subindo devagar nas partes de tensão
def tensao(a, b, ms, g, trem=0.0):
    x = cordas(ms, b - a, trem); k = np.linspace(0, 1, len(x)); tp(a, x * (0.2 + 0.8 * k ** 2), g)
tensao(1.0, 8.0, [57, 58], -26); tensao(13.0, 20.5, [62, 63, 68], -22, 6); tensao(38.5, 44.4, [60, 61, 66], -22, 7)
tensao(57.0, 63.4, [58, 59, 64], -22, 5); tensao(72.5, 77.35, [63, 64, 69, 70], -20, 9)
# caixinha de música desafinada, bem longe (começo e fim)
def caixinha(f, d=1.6):
    tq = tt_(d); f2 = f * (1 + 0.014 * np.sin(2 * np.pi * 0.9 * tq)); return (np.sin(2 * np.pi * np.cumsum(f2) / SR) + 0.35 * np.sin(2 * np.pi * np.cumsum(f2 * 3.98) / SR) * np.exp(-tq * 6)) * np.exp(-tq * 2.6) * np.minimum(1, tq / 0.004)
MEL = [76, 79, 83, 82, 79, 76, 75, 76, 79, 83, 88, 87, 83, 79, 78, 79]
for i, m in enumerate(MEL): tp(0.6 + i * 0.42 * (1 + 0.04 * i), caixinha(nota(m) * (1 - 0.003 * i)), -30 + 0.4 * i, -0.4)
for i, m in enumerate(MEL[:12]): tp(88.6 + i * 0.47 * (1 + 0.05 * i), caixinha(nota(m) * (1 - 0.005 * i)), -28, 0.4)
# piano grave e solto no hall (uma nota a cada tanto, com cauda longa)
def piano(f, d=4.0):
    tq = tt_(d); x = sum(np.sin(2 * np.pi * f * h * tq * (1 + 0.0004 * h * h)) * np.exp(-tq * (0.9 + 0.6 * h)) / h for h in range(1, 7)); return x * np.minimum(1, tq / 0.005)
for tm, m in [(22.0, 33), (26.5, 34), (31.0, 28), (35.4, 33), (46.0, 29), (51.5, 30), (66.0, 28), (70.6, 29), (82.0, 33)]: tp(tm, piano(nota(m)), -23, -0.2)
# pancadas de susto: corte seco de cordas dissonantes + grave + guincho agudo
def susto_hit(forca=1.0):
    d = 2.6; tq = tt_(d); x = cordas([60, 61, 66, 67, 72, 73], d, 0) * np.exp(-tq * 1.4) * 1.6
    gr = np.sin(2 * np.pi * np.cumsum(55 * (1 - 0.4 * tq / d)) / SR) * np.exp(-tq * 2.2) * 1.5
    gu = 2 * ((np.cumsum(nota(91) * (1 + 0.04 * np.sin(2 * np.pi * 7 * tq))) / SR) % 1) - 1; gu = filt(gu, "bandpass", [2500, 6000]) * np.exp(-tq * 2.5) * 0.5
    return (x + gr + gu) * forca
def reverso(d):   # chiado que cresce até o susto
    x = chiado(d, 1500, 9000); k = np.linspace(0, 1, len(x)); return x * k ** 4
tp(T_BATE + 0.08, susto_hit(), -14); tp(T_BATE - 1.2, reverso(1.2), -22); tp(T_PANELA + 0.38, susto_hit(), -17); tp(T_PANELA - 1.2, reverso(1.2), -25)
# grito de fantasma sintetizado (serra com formantes de voz, vibrato nervoso, saturado) + estrondo grave
def grito_f(d=1.3, f0=560, sem=0):
    r = np.random.default_rng(sem); tq = tt_(d)
    f = f0 * (1 + 0.6 * np.exp(-tq * 4)) * (1 + 0.035 * np.sin(2 * np.pi * (6 + 3 * r.random()) * tq)) * (1 - 0.3 * tq / d)
    ph = np.cumsum(f) / SR; x = 0
    for k, dt in enumerate((0.0, 0.011, -0.013)): saw = 2 * ((ph * (1 + dt)) % 1) - 1; x = x + saw
    x = filt(x, "bandpass", [850, 1350], 2) + 0.9 * filt(x, "bandpass", [2300, 3300], 2) + 0.5 * filt(x, "bandpass", [4000, 5600], 2) + 0.35 * chiado(d, 1800, 8000)
    x = np.tanh(x * 2.5) * np.minimum(1, tq / 0.008) * np.exp(-tq * 1.6)
    return x
def estrondo(d=2.2):
    tq = tt_(d); x = np.sin(2 * np.pi * np.cumsum(48 * (1 - 0.45 * tq / d)) / SR) * np.exp(-tq * 1.8) + filt(rng.standard_normal(len(tq)), "lowpass", 160) * np.exp(-tq * 5) * 2
    return np.tanh(x * 1.5)
for k, (ts, fo) in enumerate(PULOS):
    longo = fo >= 0.9
    tp(ts, grito_f(1.3 if longo else 0.45, 560 + 90 * k, k) * (1 if longo else 0.8), -2 + 6 * np.log10(fo), 0.15 * np.sin(k * 2.1))
    tp(ts, estrondo(2.4 if longo else 0.8), -3 + 6 * np.log10(fo))
    if longo: tp(ts, susto_hit(), -6 + 6 * np.log10(fo))
# coro dissonante (vogais "ooo/aaa" em cluster) entrando devagar quando um fantasma vai se formar
def coro(ms, d, sem):
    r = np.random.default_rng(sem); tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.12, 0.0, 0.13):
            f = nota(m) * (1 + dd / 100) * (1 + 0.004 * np.sin(2 * np.pi * (4.5 + r.random()) * tq + r.random() * 6)); x = x + 2 * ((np.cumsum(f) / SR) % 1) - 1
    v = filt(x, "bandpass", [380, 900], 2) + 0.6 * filt(x, "bandpass", [1000, 1500], 2)
    k = np.linspace(0, 1, len(tq)); return v * k ** 1.6 * np.minimum(1, (d - tq) / 0.2) / len(ms)
for a, b, ms, g in [(14.0, 20.5, [57, 58, 63], -20), (41.0, 44.4, [55, 56, 61], -20), (59.5, 63.0, [52, 53, 58], -21), (73.5, 77.3, [59, 60, 65], -19), (88.5, 93.3, [57, 58, 64], -21)]:
    x = coro(ms, b - a, int(a)); tp(a, x, g, -0.3); tp(a + 0.02, x, g, 0.3)
# metal raspado / arco em prato: parciais inarmônicas que crescem e somem, de longe, de vez em quando
def metal_arco(f0, d, sem):
    r = np.random.default_rng(sem); tq = tt_(d); env = np.sin(np.pi * tq / d) ** 2
    x = sum(np.sin(2 * np.pi * f0 * h * tq * (1 + 0.002 * np.sin(2 * np.pi * 0.3 * tq + i))) / (i + 1) for i, h in enumerate((1, 2.76, 5.40, 8.93)))
    return x * env * (0.7 + 0.3 * np.sin(2 * np.pi * (5 + r.random() * 3) * tq))
for k, tm in enumerate([3.0, 11.5, 24.0, 33.0, 48.5, 55.0, 67.5, 82.5, 86.0]): tp(tm, metal_arco(180 + 70 * (k % 4), 4.5, k), -29, 0.7 * np.sin(k * 1.9))
# grave subterrâneo (quase só sentido), pulsando lento
sub = np.sin(2 * np.pi * 31 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.23 * t)) + 0.5 * np.sin(2 * np.pi * 36.7 * t)
tr += np.stack([sub, sub], 1) * (db(-17) * (0.4 + 0.6 * DENTRO) * (1 - sm(T_FIM + 0.35, T_FIM + 0.4, t)))[:, None]
# depois que ele sai: o grave some aos poucos, só fica a caixinha lá dentro
mus = tr * db(-6)

# ======================= VOZES =======================
def resposta(dur, dec, lp, sem):
    r = np.random.default_rng(sem); n = int(dur * SR); x = r.standard_normal(n) * np.exp(-np.arange(n) / SR * dec); x = filt(x, "lowpass", lp); return x / np.sqrt((x ** 2).sum())
IR_SALA = resposta(0.9, 7, 4500, 1)        # casa vazia por dentro
IR_PORAO = resposta(0.7, 9, 3500, 2)
IR_FANT = resposta(2.6, 2.4, 6000, 3)      # eco de fantasma (longo)
PAN = {"EU": 0.0, "CIDA": -0.25, "VENDEDOR": 0.2, "JUVENAL": 0.25, "MAROMBA": -0.2}
GAN = {"EU": 1.0, "CIDA": 1.0, "VENDEDOR": 0.95, "JUVENAL": 1.0, "MAROMBA": 0.95}
def coro_fant(x):   # duas cópias com atraso variando: voz meio "dobrada", sem mudar o tom
    n = len(x); i = np.arange(n); y = x.copy()
    for base, prof, fq in [(0.017, 0.003, 0.31), (0.026, 0.004, 0.23)]:
        dl = (base + prof * np.sin(2 * np.pi * fq * i / SR)) * SR; j = np.clip(i - dl, 0, n - 1); y += 0.45 * np.interp(j, i, x)
    return y / 1.6
for i, f in enumerate(T["falas"]):
    x, sr = sf.read(f"som/falas/{i:02d}.wav"); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    q = f["quem"]; ti = f["ini"]; fora = FORA[min(N - 1, int(ti * SR))] > 0.5; porao = PORAO[min(N - 1, int(ti * SR))] > 0.5
    if q == "EU":
        ir = IR_PORAO if porao else IR_SALA; mol = 0.0 if fora else 0.22
        y = soma(x, fftconvolve(x, ir) * mol)
        put(voz, ti, y, GAN[q], PAN[q])
    else:
        sec = coro_fant(x); sec = sec + 0.3 * filt(x * np.sin(2 * np.pi * 47 * np.arange(len(x)) / SR), "lowpass", 1800); eco = fftconvolve(filt(sec, "highpass", 250), IR_FANT) * (0.42 if not fora else 0.26)
        pre = fftconvolve(x[::-1], IR_FANT[: int(0.9 * SR)])[::-1] * 0.3   # o eco chega antes da voz (reverso)
        y = soma(np.zeros(len(pre) - len(x)), soma(sec, eco)); y = soma(y, pre)
        off = len(pre) - len(x)
        if i == 2:   # primeira fala da Dona Cida: invisível, o sussurro passa de um lado para o outro
            n = len(y); pan = np.sin(np.linspace(-1.2, 1.6, n)); l = np.cos((pan + 1) * np.pi / 4) * 1.414; r = np.sin((pan + 1) * np.pi / 4) * 1.414
            a = int((ti - off / SR) * SR); b = min(N, a + n); voz[a:b, 0] += (y * l)[: b - a] * GAN[q]; voz[a:b, 1] += (y * r)[: b - a] * GAN[q]
        else: put(voz, ti - off / SR, y, GAN[q] * (1.2 if i == 17 else 1.0), PAN[q])
# sussurros sem palavra em volta antes dela falar (e no porão), entrando e saindo dos lados
def sussurro(d, sem):
    r = np.random.default_rng(sem); n = int(d * SR); tq = np.arange(n) / SR
    sil = np.clip(np.sin(2 * np.pi * (3.2 + r.random()) * tq + 3 * np.sin(2 * np.pi * 0.7 * tq)), 0, 1) ** 2 * np.sin(np.pi * tq / d)
    x = r.standard_normal(n); f1 = filt(x, "bandpass", [700 + 300 * r.random(), 1300], 2); f2 = filt(x, "bandpass", [2200, 3400], 2); sh = filt(x, "bandpass", [4500, 8000], 2) * (np.sin(2 * np.pi * 1.3 * tq) > 0.7)
    return (f1 + 0.6 * f2 + 0.8 * sh) * sil
for k, (tm, d, pan) in enumerate([(14.8, 1.6, -0.9), (16.0, 1.2, 0.85), (17.6, 2.0, -0.6), (19.1, 1.4, 0.9), (40.8, 1.5, 0.7), (59.4, 1.8, -0.8), (61.6, 1.5, 0.8), (74.0, 1.6, -0.9)]):
    s = sussurro(d, 40 + k); put(voz, tm, soma(s, fftconvolve(s, IR_FANT) * 0.5), db(-17), pan)

# ======================= MIXAGEM =======================
fala = np.zeros(N)
for f in T["falas"]:
    i, j = int((f["ini"] - 0.1) * SR), int((f["ini"] + f["dur"] + 0.15) * SR); fala[i:j] = 1
fala = np.convolve(fala, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
sil = np.ones(N)
for ts, fo in PULOS:
    if fo >= 0.9: sil *= 1 - 0.88 * sm(ts - 0.9, ts - 0.25, t) * (1 - sm(ts - 0.005, ts, t))
mix = voz + (amb + mus) * ((1 - 0.4 * fala) * sil)[:, None] + sfx * ((1 - 0.25 * fala) * (0.35 + 0.65 * sil))[:, None]
mix[: int(0.45 * SR)] *= np.linspace(0, 1, int(0.45 * SR))[:, None] ** 0.5
c0 = int((T_FIM + 0.4) * SR); mix[c0:c0 + int(0.03 * SR)] *= np.linspace(1, 0, int(0.03 * SR))[:, None]; mix[c0 + int(0.03 * SR):] = 0
fora_pulo = np.ones(N, bool)
for ts, fo in PULOS + [(T_BATE, 1), (T_PANELA, 1)]: fora_pulo &= ~((t > ts - 0.05) & (t < ts + 2.0))
fora_pulo &= t < T_FIM
ref = np.percentile(np.abs(mix[fora_pulo]), 99.98)
mix /= ref / 0.8
a = np.abs(mix); mix = np.where(a < 0.8, mix, np.sign(mix) * (0.8 + 0.17 * np.tanh((a - 0.8) / 0.17)))
sf.write("som/mix_bruto.wav", mix.astype(np.float32), SR)
print("ok", mix.shape)
