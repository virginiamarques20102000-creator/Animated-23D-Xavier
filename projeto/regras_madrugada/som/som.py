# Som do "Regras do turno da madrugada — POV": loja de conveniência de posto às 3h.
# Zumbido de lâmpada fluorescente, geladeiras, relógio digital, luzes da cobertura apagando uma a uma,
# batidas no vidro, pisca-pisca elétrico, goteira da mulher molhada, monitor de segurança (chiado, troca de câmera),
# sininho do balcão, caneta escrevendo sozinha, apagão, o bote, o Zé chegando (clarão, brasa do charuto, assobio).
# Trilha nova: pulso grave tipo relógio, pad analógico desafinado, cordas em harmônico, pancadas nos sustos.
# Saída: som/mix_bruto.wav (48 kHz, estéreo). Uso: python3 som/som.py
exec(open("som/_helpers.py").read())
from scipy.signal import fftconvolve
def soma(*xs):
    n = max(len(x) for x in xs); y = np.zeros(n)
    for x in xs: y[:len(x)] += x
    return y
def jan(a, b, c, d, x): return sm(a, b, x) * (1 - sm(c, d, x))

T_3H, T_BATE, T_PISCA, T_PISCA_FIM, T_MULHER, T_CAM4, T_VIRA = 0.6, 8.0, 16.4, 21.0, 22.9, 31.6, 36.0
T_333, T_SINO, T_REGRA7, T_ESCURO, T_BOTE, T_ZE, T_LUZ_VOLTA, T_FIM = 39.0, 40.6, 48.2, 50.6, 52.3, 52.72, 55.8, 58.5
T_APAGA = [0.95, 1.17, 1.39, 1.61, 1.83, 2.1]
PISCA = [(16.4, 16.62), (16.95, 17.15), (17.55, 17.72), (18.2, 18.34), (18.9, 19.05), (19.55, 20.3)]
SUSTOS = [2.1, 8.0, 18.9, 22.9, 36.0, 40.6, 52.3]
PULOS = [(2.1, 0.5), (8.0, 0.8), (18.9, 1.0), (22.9, 0.6), (36.0, 0.7), (40.6, 0.75), (52.3, 1.3)]

# estado da luz da loja (mesma lógica do d_quadro.js, sem o tremido por quadro)
LUZ = np.ones(N)
LUZ[(t >= T_PISCA) & (t < T_PISCA_FIM)] = 0
for a, b in PISCA: LUZ[(t >= a) & (t < b)] = 1
LUZ[(t >= T_ESCURO) & (t < T_LUZ_VOLTA)] = 0
LUZ[(t >= T_BOTE) & (t < T_ZE)] = 0.8
LUZ_S = np.convolve(LUZ, np.ones(240) / 240, "same")

# fôlego e susto (mesma ideia do c_camera.js)
prende = jan(16.3, 16.5, 20.9, 21.3, t)
OF = 0.3 + sum(1.0 * np.exp(-(t - s) / 4.0) * (t > s) for s in SUSTOS) + 0.4 * jan(31.6, 33, 38.5, 40, t) + 0.5 * jan(48, 50, 55.8, 57.5, t)
OF = np.minimum(1.6, OF) * (1 - 0.8 * prende)

# ======================= AMBIENTE =======================
# zumbido da lâmpada fluorescente (120 Hz + harmônicos + chiadinho), segue a luz
hum = sum(np.sin(2 * np.pi * 120 * k * t + k) / k ** 1.2 for k in range(1, 9)) + 0.3 * ruidoN(3000, 7000) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.37 * t))
hum = filt(hum, "highpass", 90) * LUZ_S
amb += np.stack([hum, np.roll(hum, 900)], 1) * db(-37)
# compressor das geladeiras (grave rouco contínuo; para no apagão)
gel = filt(rng.standard_normal(N), "bandpass", [45, 160]) * 3 + 0.4 * np.sin(2 * np.pi * 50 * t)
gel *= (1 - jan(50.5, 50.7, 55.7, 56.3, t)); amb += np.stack([gel * 0.7, gel], 1) * db(-36)
# vento lá fora e estrada vazia, abafados pelo vidro; um caminhão passa ao longe
vento = filt(ruidoN(120, 900), "lowpass", 600) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t))
amb += np.stack([vento, np.roll(vento, 3000)], 1) * db(-33)
def caminhao(d=7.0):
    tq = tt_(d); e = np.sin(np.pi * tq / d) ** 3; f = 48 * (1 + 0.08 * (0.5 - tq / d))
    x = filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "lowpass", 400) + 0.6 * filt(rng.standard_normal(len(tq)), "bandpass", [200, 1200])
    return x * e
x = caminhao(); n = len(x); pan = np.linspace(-0.9, 0.9, n); i0 = int(24.5 * SR)
amb[i0:i0 + n, 0] += x * np.cos((pan + 1) * np.pi / 4) * 1.4 * db(-31); amb[i0:i0 + n, 1] += x * np.sin((pan + 1) * np.pi / 4) * 1.4 * db(-31)
# goteira: a mulher pingando no chão (ela entra molhada); depois some
def pingo(f0):
    tq = tt_(0.12); return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.6 * np.exp(-tq * 60))) / SR) * np.exp(-tq * 40)
tm = 22.6
while tm < 35.8:
    if tm < 31.0 or tm > 32.6: put(amb, tm, pingo(rng.uniform(900, 1500)), db(-27 if tm < 31 else -31), rng.uniform(-0.3, 0.3))
    tm += rng.uniform(0.28, 0.55)

# ======================= EFEITOS =======================
def clunk(br=1.0, f0=95):     # relé / contator grande desligando (cobertura do posto)
    tq = tt_(0.9); x = np.sin(2 * np.pi * f0 * tq) * np.exp(-tq * 9) + 0.5 * np.sin(2 * np.pi * f0 * 2.7 * tq) * np.exp(-tq * 14)
    x += filt(rng.standard_normal(len(tq)), "bandpass", [600, 4000]) * np.exp(-tq * 45) * br
    return x * np.minimum(1, tq / 0.002)
def zap(d=0.25):   # estalo elétrico
    tq = tt_(d); x = filt(rng.standard_normal(len(tq)), "highpass", 2000) * (rng.random(len(tq)) < 0.3) * np.exp(-tq * 18); return x + 0.3 * np.sin(2 * np.pi * 120 * tq) * np.exp(-tq * 10)
def bip(f=2800, d=0.09):
    tq = tt_(d); return np.sign(np.sin(2 * np.pi * f * tq)) * 0.5 * np.minimum(1, tq / 0.002) * np.minimum(1, (d - tq) / 0.004)
def nok(br=1.0):   # nó de dedo batendo no vidro
    tq = tt_(0.35); x = np.sin(2 * np.pi * 210 * tq) * np.exp(-tq * 30) + 0.5 * np.sin(2 * np.pi * 1350 * tq) * np.exp(-tq * 45) + 0.35 * np.sin(2 * np.pi * 2870 * tq) * np.exp(-tq * 30)
    return (x + filt(rng.standard_normal(len(tq)), "bandpass", [1500, 6000]) * np.exp(-tq * 120) * 0.6) * br
def chiadoTV(d): x = chiado(d, 1200, 9000); return x * (0.7 + 0.3 * (rng.random(len(x)) < 0.5))
def whoosh(d, lo=200, hi=3000, forma=2.0):
    x = chiado(d, lo, hi); k = np.linspace(0, 1, len(x)); return x * np.sin(np.pi * k) ** forma
def caneta(d):   # caneta riscando papel sozinha (traços curtos)
    tq = tt_(d); g = (np.sin(2 * np.pi * 5.3 * tq + 2 * np.sin(2 * np.pi * 1.1 * tq)) > -0.2) * 1.0
    g = np.convolve(g, np.ones(200) / 200, "same"); return filt(rng.standard_normal(len(tq)), "bandpass", [2500, 7500]) * g * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tq))
def sino(d=3.0):   # sininho de balcão
    tq = tt_(d); return sum(a * np.sin(2 * np.pi * f * tq) * np.exp(-tq * k) for f, a, k in [(2349, 1, 1.4), (2349 * 2.76, 0.5, 2.5), (2349 * 5.4, 0.25, 4), (2361, 0.6, 1.5)]) * np.minimum(1, tq / 0.001)

# 0.6 s: o relógio digital vira 03:00 (bip duplo) — e o gancho: as luzes lá fora apagam uma a uma
put(sfx, T_3H, bip(), db(-22), 0.15); put(sfx, T_3H + 0.14, bip(), db(-22), 0.15)
for k, ta in enumerate(T_APAGA):
    put(sfx, ta, clunk(1.0, 90 - 6 * k), db(-15 + 0.8 * k), -0.4 + 0.12 * k)
    put(sfx, ta + 0.01, zap(0.15), db(-28), -0.4 + 0.12 * k)
put(sfx, 1.75, zap(0.35), db(-26), 0.2)   # a última lâmpada falhando antes de morrer
# 2.85: lê o bilhete (papel)
put(sfx, 2.9, chiado(0.35, 2000, 7000) * np.sin(np.pi * np.linspace(0, 1, int(0.35 * SR))), db(-30), -0.2)
# 8.0: batidas no vidro da porta + vidro chacoalhando
for k in range(6): put(sfx, T_BATE + k / 4.2, nok(1.0 - 0.06 * k), db(-9 if k == 0 else -12), 0.25)
put(sfx, 9.3, chiado(0.5, 2500, 6000) * np.exp(-np.linspace(0, 6, int(0.5 * SR))), db(-30), 0.25)   # mão espalmada no vidro
for k, tk in enumerate([12.0, 12.24, 15.2]): put(sfx, tk, nok(0.6), db(-19), 0.25)
# 16.4–21: pisca-pisca — cada acender é um estalo + zumbido forte; no escuro, só o coração
for a, b in PISCA:
    put(sfx, a, clunk(0.6, 140), db(-17), 0); put(sfx, a, zap(0.2), db(-20), 0.1)
    d = b - a; tq = tt_(d); bz = (np.sign(np.sin(2 * np.pi * 120 * tq)) * 0.6 + filt(rng.standard_normal(len(tq)), "highpass", 3000) * 0.5) * (rng.random(len(tq)) < 0.85)
    put(sfx, a, filt(bz, "lowpass", 5000), db(-26), 0)
    put(sfx, b, zap(0.12), db(-25), -0.1)
put(sfx, 21.0, clunk(0.5, 120), db(-18)); put(sfx, 21.0, zap(0.3), db(-24))   # a luz volta
# 23.3: "a chave do banheiro" — chaveiro nenhum, só o pingo; 26.4: ele sacode a chave
put(sfx, 26.5, chiado(0.3, 3000, 9000) * (rng.random(int(0.3 * SR)) < 0.08), db(-22), -0.2)
# monitor: troca de câmera (clique + chiado curto) a cada 2,6 s quando aparece; CAM4 com chiado constante
for tc in np.arange(2.6, 31.6, 2.6): put(sfx, tc, bip(1200, 0.03), db(-38), -0.5); put(sfx, tc, chiadoTV(0.12) * np.exp(-np.linspace(0, 5, int(0.12 * SR))), db(-38), -0.5)
for tg in [31.45, 36.95, 38.65, 50.85, 57.95]: put(sfx, tg, chiadoTV(0.3) * np.sin(np.pi * np.linspace(0, 1, int(0.3 * SR))), db(-22), -0.1)
cctv = filt(rng.standard_normal(N), "bandpass", [1500, 8000]) * 0.5 + 0.3 * np.sin(2 * np.pi * 15734 / 2 * t)
cctv *= jan(31.5, 32.0, 38.7, 38.85, t) * (0.4 + 0.6 * jan(32.9, 33.4, 35.9, 36.0, t) + 0.6 * jan(36.75, 37.1, 38.6, 38.8, t)) + jan(50.85, 51.1, 52.2, 52.3, t) * 0.9 + sm(56.2, 56.6, t) * 0.7 * (1 - sm(58.1, 58.15, t))
sfx += np.stack([cctv, cctv * 0.8], 1) * db(-36)
put(sfx, 38.85, zap(0.4), db(-19), -0.2); put(sfx, 38.85, bip(160, 0.25) * np.exp(-np.linspace(0, 4, int(0.25 * SR))), db(-20), -0.2)   # monitor desliga sozinho
# 36.0: ele vira pra trás de uma vez (roupa + ar)
put(sfx, T_VIRA - 0.05, whoosh(0.4, 300, 3000, 1.2), db(-16), 0)
# 39.0: 03:33 — bip triplo
for k in range(3): put(sfx, T_333 + 0.15 * k, bip(3100), db(-20), 0.15)
# 40.6: sininho do balcão (alguém tocou)
put(sfx, T_SINO, sino(), db(-13), -0.15)
x = sino(); put(sfx, T_SINO + 0.02, fftconvolve(x, np.exp(-tt_(1.5) * 3) * rng.standard_normal(int(1.5 * SR)))[: 3 * SR] * 0.015, db(-13), 0.2)
# 48.2: a regra 7 escrevendo sozinha
put(sfx, T_REGRA7, caneta(2.3), db(-22), -0.1)
# 50.1–50.6: a luz da loja fraqueja e cai (apagão): estalos, clunk grande, tudo para
for tz in [50.1, 50.24, 50.43]: put(sfx, tz, zap(0.18), db(-22), rng.uniform(-0.5, 0.5))
put(sfx, T_ESCURO, clunk(1.0, 70), db(-9)); put(sfx, T_ESCURO, bip(90, 0.5) * np.exp(-np.linspace(0, 6, int(0.5 * SR))), db(-15))
# 52.3: o bote (lâmpadas estourando, chão batendo)
for k, tz in enumerate([52.3, 52.38, 52.5, 52.6]):
    tq = tt_(0.4); est = filt(rng.standard_normal(len(tq)), "highpass", 1500) * np.exp(-tq * 12) + np.sin(2 * np.pi * 3200 * tq) * np.exp(-tq * 30) * 0.4
    put(sfx, tz, est, db(-14), [-0.6, 0.5, -0.2, 0.7][k])
# 55.8: a luz volta (tubos acendendo: tinc-tinc)
for k, tl in enumerate([55.8, 55.95, 56.05, 56.25]): put(sfx, tl, clunk(0.4, 150 + 20 * k), db(-21), -0.3 + 0.2 * k); put(sfx, tl, zap(0.1), db(-26))
# fim: o monitor dá pau e a imagem corta
put(sfx, 58.0, chiadoTV(0.5), db(-17), 0); put(sfx, 58.15, bip(110, 0.3) * np.exp(-np.linspace(0, 5, int(0.3 * SR))), db(-15))

# respiração do novato: some quando ele fala e quando prende o ar
eu = np.zeros(N)
for f in T["falas"]:
    if f["quem"] == "EU": eu[int((f["ini"] - 0.15) * SR):int((f["ini"] + f["dur"] + 0.1) * SR)] = 1
eu = np.convolve(eu, np.ones(int(0.2 * SR)) / int(0.2 * SR), "same")
fr = 0.28 + 0.75 * np.clip(OF - 0.3, 0, 1); ciclo = (np.cumsum(fr) / SR) % 1
insp = np.sin(np.pi * np.clip(ciclo / 0.42, 0, 1)) ** 1.5 * (ciclo < 0.42)
expi = np.sin(np.pi * np.clip((ciclo - 0.45) / 0.5, 0, 1)) ** 1.2 * (ciclo >= 0.45) * (ciclo < 0.95)
ar = rng.standard_normal(N)
resp = (filt(ar, "bandpass", [900, 4200]) * insp * 0.7 + (filt(ar, "bandpass", [500, 1700]) + 0.5 * filt(ar, "bandpass", [2200, 3200])) * expi) * (0.25 + 0.75 * np.clip(OF / 1.2, 0, 1)) * (1 - eu)
sfx += np.stack([resp, resp], 1) * db(-27)
# soltou o ar depois do pisca (alívio curto)
put(sfx, 21.15, chiado(0.9, 500, 2500) * np.sin(np.pi * np.linspace(0, 1, int(0.9 * SR))) ** 0.7, db(-22))
# coração
def batida():
    tq = tt_(0.18); return np.sin(2 * np.pi * 52 * tq * (1 - 0.3 * tq / 0.18)) * np.exp(-tq * 22)
med = np.clip(OF - 0.3, 0, 1) * 0.6 + 0.9 * jan(16.3, 16.6, 20.8, 21.6, t) + 0.5 * jan(31.6, 33, 38.6, 39.5, t) + 0.7 * jan(48.5, 50.5, 52.25, 52.3, t)
tm = 0.4
while tm < T_FIM - 0.5:
    m = med[int(tm * SR)]; bpm = 72 + 80 * min(1, m)
    if m > 0.12: put(sfx, tm, batida(), db(-19) * min(1, m)); put(sfx, tm + 0.22 * 72 / bpm, batida() * 0.7, db(-19) * min(1, m))
    tm += 60 / bpm

# ======================= TRILHA NOVA =======================
# pulso grave tipo relógio (tic do relógio virando batida): marca o turno, acelera na tensão
def pulso_b(f=41.2, d=0.5):
    tq = tt_(d); return (np.sin(2 * np.pi * f * tq) + 0.4 * np.sin(2 * np.pi * 2 * f * tq)) * np.exp(-tq * 7) * np.minimum(1, tq / 0.004)
def tic(d=0.05):
    tq = tt_(d); return filt(rng.standard_normal(len(tq)), "bandpass", [3000, 8000]) * np.exp(-tq * 120)
PUL = [(0.6, 2.05, 0.5, -17), (4.0, 7.9, 0.58, -22), (9.4, 16.3, 0.5, -20), (31.6, 35.95, 0.42, -20), (41.0, 47.9, 0.55, -24), (48.2, 52.25, 0.36, -18)]
for a, b, per, g in PUL:
    tm = a; k = 0
    while tm < b:
        prog = (tm - a) / (b - a); put(tr, tm, pulso_b(41.2 if k % 4 else 36.7), db(g + 4 * prog)); put(tr, tm + per / 2, tic(), db(g - 8 + 3 * prog), 0.3)
        tm += per * (1 - 0.35 * prog); k += 1
# pad analógico desafinado (ré menor com 2ª menor por cima), troca de cor por seção
def pad(ms, d, corte=900):
    tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.35, 0.0, 0.35): f = nota(m) * (1 + dd / 100); x = x + 2 * ((np.cumsum(f * (1 + 0.003 * np.sin(2 * np.pi * 0.2 * tq + m))) / SR + rng.random()) % 1) - 1
    x = filt(x / len(ms), "lowpass", corte) * np.minimum(1, tq / 0.8) * np.minimum(1, (d - tq) / 0.8)
    return x
for a, b, ms, g, c in [(0.0, 8.0, [38, 45, 50, 51], -21, 700), (8.0, 16.4, [37, 44, 49, 50], -22, 800), (21.0, 31.6, [36, 43, 48, 49, 55], -23, 650),
                       (31.6, 40.6, [38, 44, 50, 51], -21, 900), (40.6, 50.6, [35, 42, 47, 48], -22, 700)]:
    x = pad(ms, b - a + 0.6, c); tp(a, x, g, -0.25); tp(a + 0.015, x, g, 0.25)
# cordas em harmônico, agudas e trêmulas (a mulher; CAM4; regra 7)
def harm(ms, d, trem=7):
    tq = tt_(d); x = sum(np.sin(2 * np.pi * nota(m) * tq * (1 + 0.003 * np.sin(2 * np.pi * 5.5 * tq + m))) for m in ms) / len(ms)
    k = np.linspace(0, 1, len(tq)); return x * (0.65 + 0.35 * np.sin(2 * np.pi * trem * tq)) * k ** 1.5 * np.minimum(1, (d - tq) / 0.1)
for a, b, ms, g in [(22.9, 31.0, [86, 87], -32), (32.6, 35.98, [88, 89, 94], -29), (37.0, 38.85, [91, 92], -29), (48.2, 52.25, [84, 85, 90, 91], -27)]: tp(a, harm(ms, b - a), g, 0.3)
# crescendo de cordas graves subindo até o bote
def cordas_sobe(d, m0):
    tq = tt_(d); x = 0
    for m in (m0, m0 + 1, m0 + 6):
        for dd in (-0.3, 0.3): f = nota(m) * (1 + dd / 100) * (1 + 0.06 * tq / d); x = x + 2 * ((np.cumsum(f) / SR) % 1) - 1
    k = np.linspace(0, 1, len(tq)); x = x / 3; return (filt(x, "lowpass", 1400) * (1 - k) + filt(x, "lowpass", 3400) * k) * k ** 2.2
tp(5.0, cordas_sobe(3.0, 45), -22); tp(14.4, cordas_sobe(2.0, 48), -21); tp(33.0, cordas_sobe(3.0, 46), -21); tp(49.0, cordas_sobe(3.3, 43), -17)
# pancadas dos sustos: grave caindo + cluster cortado + guincho
def pancada(forca=1.0):
    d = 2.4; tq = tt_(d); x = cordas([60, 61, 66, 67, 72, 73], d, 0) * np.exp(-tq * 1.6) * 1.5
    gr = np.sin(2 * np.pi * np.cumsum(58 * (1 - 0.45 * tq / d)) / SR) * np.exp(-tq * 2.0) * 1.6
    gu = 2 * ((np.cumsum(nota(92) * (1 + 0.05 * np.sin(2 * np.pi * 8 * tq))) / SR) % 1) - 1; gu = filt(gu, "bandpass", [2500, 6500]) * np.exp(-tq * 3) * 0.45
    return np.tanh((x + gr + gu) * 1.2) * forca
def reverso(d):
    x = chiado(d, 1200, 9000); k = np.linspace(0, 1, len(x)); return x * k ** 4
for ts, fo in PULOS:
    tp(ts, pancada(), -4 + 7 * np.log10(fo)); tp(ts - 0.9, reverso(0.9), -22 + 6 * np.log10(fo))
# o bote: três gritos sintetizados (serra com formantes, saturada) + estrondo
def grito_f(d=1.3, f0=560, sem=0):
    r = np.random.default_rng(sem); tq = tt_(d)
    f = f0 * (1 + 0.6 * np.exp(-tq * 4)) * (1 + 0.035 * np.sin(2 * np.pi * (6 + 3 * r.random()) * tq)) * (1 - 0.3 * tq / d)
    ph = np.cumsum(f) / SR; x = sum(2 * ((ph * (1 + dt)) % 1) - 1 for dt in (0.0, 0.011, -0.013))
    x = filt(x, "bandpass", [850, 1350], 2) + 0.9 * filt(x, "bandpass", [2300, 3300], 2) + 0.5 * filt(x, "bandpass", [4000, 5600], 2) + 0.35 * chiado(d, 1800, 8000)
    return np.tanh(x * 2.5) * np.minimum(1, tq / 0.008) * np.exp(-tq * 1.2)
for k, (f0, pan) in enumerate([(520, -0.5), (610, 0.0), (700, 0.5)]):
    g = grito_f(0.45 + 0.02 * k, f0, k); g[-int(0.04 * SR):] *= np.linspace(1, 0, int(0.04 * SR)); tp(T_BOTE + 0.03 * k, g, -6, pan)   # cortados pelo Zé
tq = tt_(0.5); tp(T_BOTE, np.tanh((np.sin(2 * np.pi * np.cumsum(45 * (1 - 0.4 * tq / 0.5)) / SR) + filt(rng.standard_normal(len(tq)), "lowpass", 160) * 2) * 1.5) * np.exp(-tq * 3), -4)
# 52.72: o Zé chega — clarão (whoosh invertido que corta tudo), depois um acorde quente e grave, calmo
x = reverso(0.42); tp(T_ZE - 0.42, x, -10)
tq = tt_(1.4); tp(T_ZE, filt(rng.standard_normal(len(tq)), "bandpass", [300, 6000]) * np.exp(-tq * 3.5), -14)
def quente(ms, d):
    tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.2, 0.2): x = x + np.sin(2 * np.pi * nota(m) * (1 + dd / 100) * tq) + 0.25 * np.sin(4 * np.pi * nota(m) * (1 + dd / 100) * tq)
    return x / len(ms) * np.minimum(1, tq / 0.35) * np.minimum(1, (d - tq) / 1.0)
tp(T_ZE + 0.05, quente([38, 45, 50, 54, 57], 4.6), -18)          # ré maior aberto, grave e quente
tp(T_LUZ_VOLTA - 0.3, quente([40, 47, 52, 55, 59], 3.2), -21)    # mi menor: segue o mistério
# o assobio do Zé (de longe, na estrada, e no fim, tirando o chapéu): frase curta de malandro
def assobio(notas):
    out = []
    for m, d in notas:
        tq = tt_(d); f = nota(m) * (1 + 0.012 * np.sin(2 * np.pi * 5.8 * tq)) * (1 + 0.03 * np.exp(-tq * 25))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.15 * filt(rng.standard_normal(len(tq)), "bandpass", [nota(m) * 0.9, nota(m) * 1.1])
        out.append(x * np.minimum(1, tq / 0.03) * np.minimum(1, (d - tq) / 0.05))
    return filt(np.concatenate(out), "bandpass", [900, 4000])
FRASE = [(79, 0.16), (83, 0.16), (86, 0.3), (84, 0.14), (83, 0.14), (81, 0.5)]
a = assobio(FRASE); tp(6.45, filt(a, "lowpass", 2200), -30, 0.55); tp(6.5, fftconvolve(a, np.exp(-tt_(1.2) * 4) * rng.standard_normal(int(1.2 * SR)))[: 3 * SR] * 0.02, -30, 0.7)
tp(56.75, assobio(FRASE[:3] + [(88, 0.6)]), -27, 0.1)
# brasa do charuto estalando perto (enquanto ele está ali)
for tm in np.arange(T_ZE + 0.3, T_LUZ_VOLTA, 0.07):
    if rng.random() < 0.35: put(sfx, tm, filt(rng.standard_normal(int(0.012 * SR)), "highpass", 3000), db(-36) * rng.uniform(0.4, 1), -0.15)
put(sfx, 53.0, chiado(1.4, 300, 2500) * np.sin(np.pi * np.linspace(0, 1, int(1.4 * SR))) ** 2, db(-27), -0.15)   # tragada / fumaça
# grave subterrâneo (sentido), mais forte quando a coisa está perto
sub = np.sin(2 * np.pi * 32 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.21 * t)) + 0.4 * np.sin(2 * np.pi * 38 * t)
sub *= 0.35 + 0.65 * (jan(1.0, 2.0, 7.5, 9, t) + jan(15, 16.4, 21, 22, t) + jan(31, 32.6, 38.8, 40, t) + jan(48, 50.6, 52.7, 52.75, t)).clip(0, 1)
tr += np.stack([sub, sub], 1) * db(-19)
mus = tr * db(-5)

# ======================= VOZES =======================
def resposta(dur, dec, lp, sem):
    r = np.random.default_rng(sem); n = int(dur * SR); x = r.standard_normal(n) * np.exp(-np.arange(n) / SR * dec); x = filt(x, "lowpass", lp); return x / np.sqrt((x ** 2).sum())
IR_LOJA = resposta(0.7, 9, 5000, 1)      # loja pequena, piso e vidro
IR_FORA = resposta(1.4, 4.5, 3000, 2)    # lá fora, pátio aberto
IR_ECO = resposta(2.2, 2.8, 5500, 3)     # eco estranho
def dobra(x):   # voz "dobrada" com atraso variando (sem mudar o tom)
    n = len(x); i = np.arange(n); y = x.copy()
    for base, prof, fq in [(0.016, 0.003, 0.31), (0.024, 0.004, 0.23)]:
        dl = (base + prof * np.sin(2 * np.pi * fq * i / SR)) * SR; y += 0.45 * np.interp(np.clip(i - dl, 0, n - 1), i, x)
    return y / 1.6
def vidro(x, lp=1900):   # pelo vidro da porta: abafado, sem graves, com a ressonância do vidro
    y = filt(filt(x, "lowpass", lp, 3), "highpass", 260); y += 0.35 * filt(y, "bandpass", [1150, 1450]); return y
PAN = {"EU": 0.0, "CAMINHONEIRO": 0.25, "MAE": 0.25, "MULHER": -0.05, "FRENTISTA": -0.1, "ZE": -0.12}
for i, f in enumerate(T["falas"]):
    x, sr = sf.read(f"som/falas/{i:02d}.wav"); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    q = f["quem"]; ti = f["ini"]
    if q == "EU": y = soma(x, fftconvolve(x, IR_LOJA) * 0.18); g = 1.0
    elif q == "CAMINHONEIRO": v = vidro(x); y = soma(v, fftconvolve(v, IR_FORA) * 0.35); g = 1.25
    elif q == "MAE":   # a voz da mãe saindo da boca dele: pelo vidro, dobrada, com eco que chega antes
        v = vidro(0.6 * x + 0.4 * dobra(x), 3200); eco = fftconvolve(v, IR_ECO) * 0.28; pre = fftconvolve(v[::-1], IR_ECO[: int(0.8 * SR)])[::-1] * 0.3
        off = len(pre) - len(v); y = soma(pre, soma(np.zeros(off), soma(v, eco))); ti -= off / SR; g = 1.6
    elif q == "MULHER": v = dobra(x); y = soma(v, fftconvolve(filt(v, "highpass", 300), IR_ECO) * 0.3); g = 1.15
    elif q == "FRENTISTA": v = dobra(x) * 0.6 + x * 0.4; y = soma(v, fftconvolve(v, IR_LOJA) * 0.25, fftconvolve(filt(v, "highpass", 300), IR_ECO) * 0.12); g = 1.05
    else: y = soma(x, fftconvolve(x, IR_LOJA) * 0.2); g = 1.1   # Zé: perto, calmo, natural
    put(voz, ti, y, g, PAN[q])

# ======================= MIXAGEM =======================
fala = np.zeros(N)
for f in T["falas"]:
    i, j = int((f["ini"] - 0.1) * SR), int((f["ini"] + f["dur"] + 0.15) * SR); fala[i:j] = 1
fala = np.convolve(fala, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
sil = np.ones(N)   # silêncio antes dos sustos grandes
for ts, fo in PULOS:
    if fo >= 0.7: sil *= 1 - 0.85 * sm(ts - 0.8, ts - 0.2, t) * (1 - sm(ts - 0.005, ts, t))
mix = voz + (amb + mus) * ((1 - 0.45 * fala) * sil)[:, None] + sfx * ((1 - 0.25 * fala) * (0.35 + 0.65 * sil))[:, None]
mix[: int(0.25 * SR)] *= np.linspace(0, 1, int(0.25 * SR))[:, None] ** 0.5
c0 = int((T_FIM - 0.3) * SR); mix[c0:] *= np.linspace(1, 0, N - c0)[:, None] ** 2
fora_pulo = np.ones(N, bool)
for ts, fo in PULOS: fora_pulo &= ~((t > ts - 0.05) & (t < ts + 2.0))
ref = np.percentile(np.abs(mix[fora_pulo]), 99.98)
mix /= ref / 0.8
a = np.abs(mix); mix = np.where(a < 0.8, mix, np.sign(mix) * (0.8 + 0.17 * np.tanh((a - 0.8) / 0.17)))
sf.write("som/mix_bruto.wav", mix.astype(np.float32), SR)
print("ok", mix.shape)
