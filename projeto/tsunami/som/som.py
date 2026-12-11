# Som do "Tsunami — POV": praia, mar recuando, ronco da onda crescendo, corrida na areia, escada do posto,
# coração, pancada da onda, debaixo d'água, enchente; trilha cômica feita por código e as vozes (secas).
# Saída: som/mix_bruto.wav (48 kHz, estéreo). Uso: python3 som/som.py
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, lfilter

SR = 48000; T = json.load(open("cena/tempo.json")); DUR = T["dur"]; N = int(DUR * SR)
rng = np.random.default_rng(23)
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output="sos"), x)
def db(x): return 10 ** (x / 20)
def put(buf, tm, x, g=1.0, pan=0.0):
    i = int(tm * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[: max(0, N - i)]
    if len(x) == 0: return
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    buf[i:i + len(x), 0] += x * g * l * 1.414; buf[i:i + len(x), 1] += x * g * r * 1.414
def tt_(s): return np.arange(int(s * SR)) / SR
t = np.arange(N) / SR
def curva(pts): xs, ys = zip(*pts); return np.interp(t, xs, ys)
def sm(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def ruidoN(fc_lo, fc_hi=None, o=2):
    x = rng.standard_normal(N); x = filt(x, "bandpass", [fc_lo, fc_hi], o) if fc_hi else filt(x, "lowpass", fc_lo, o); return x / (np.abs(x).max() + 1e-9)
def chiado(d, lo, hi): return filt(rng.standard_normal(int(d * SR)), "bandpass", [lo, hi])
def env(d, a=0.01, r=0.1):
    tq = tt_(d); return np.minimum(1, tq / a) * np.minimum(1, np.maximum(0, d - tq) / r)
amb = np.zeros((N, 2)); sfx = np.zeros((N, 2)); voz = np.zeros((N, 2)); tr = np.zeros((N, 2))
IMP = 39.55; FUNDO = sm(IMP + 0.05, IMP + 0.15, t) * (1 - sm(41.95, 42.1, t)); DEPOIS = sm(IMP, IMP + 0.1, t)
ANTES = 1 - DEPOIS

# ======================= AMBIENTE =======================
# arrebentação na beira (até o mar recuar): quebra a cada ~5 s + espuma chiando
surf = np.zeros(N)
for tm in [0.2, 3.3, 6.6, 9.4, 10.6]:
    d = 4.2; tq = tt_(d); x = rng.standard_normal(len(tq))
    lo = filt(x, "lowpass", 500) * np.exp(-tq * 1.6) * np.minimum(1, tq / 0.25) * 1.4
    hi = filt(x, "bandpass", [1200, 7000]) * np.minimum(1, tq / 0.5) * np.exp(-tq * 0.9) * 0.6
    i = int(tm * SR); n = min(len(tq), N - i); surf[i:i + n] += (lo + hi)[:n] * (0.35 if tm > 10 else 1.0)
surf += ruidoN(900, 6000) * 0.12 * (0.7 + 0.3 * np.sin(2 * np.pi * t / 5.0))
surf *= 1 - sm(10.2, 12.6, t)
amb[:, 0] += surf * db(-13); amb[:, 1] += np.roll(surf, 211) * db(-13)
# mar sendo sugado (água escorrendo para trás, gorgolejo) 9.7–13.5
drena = ruidoN(150, 1400) * (np.abs(np.sin(2 * np.pi * 3.1 * t + 2 * np.sin(2 * np.pi * 0.7 * t))) ** 3 * 0.7 + 0.3)
drena *= sm(9.7, 10.4, t) * (1 - sm(12.6, 13.8, t))
amb += np.stack([drena, np.roll(drena, 97)], 1) * db(-20)
# vento: brisa leve, rajadas antes da onda; depois da enchente fica calmo
vento = ruidoN(250, 1800) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.11 * t) * np.sin(2 * np.pi * 0.047 * t + 1))
vento *= curva([(0, 0.35), (16, 0.35), (30, 0.6), (38, 1.3), (IMP, 1.4), (IMP + 0.1, 0.25), (60, 0.25)])
amb += np.stack([vento, np.roll(vento, 4800)], 1) * db(-30)
# gente na praia conversando (murmúrio) e, depois, correria
mur = ruidoN(300, 2400) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 4.3 * t + 3 * np.sin(2 * np.pi * 0.9 * t))))
mur *= curva([(0, 0.5), (9.5, 0.5), (12, 0.35), (19.5, 0.35), (21, 1.2), (31, 1.0), (36, 0.5), (IMP, 0.3), (IMP + 0.05, 0), (60, 0)])
amb += np.stack([mur, np.roll(mur, 7000)], 1) * db(-36)
def grito(f0, d=1.1, vogal=(800, 1250)):     # grito distante (serra com formantes "aaa")
    tq = tt_(d); f = f0 * (1 + 0.25 * np.sin(np.pi * tq / d) + 0.02 * np.sin(2 * np.pi * 6 * tq)); x = 2 * ((np.cumsum(f) / SR) % 1) - 1
    y = sum(filt(x, "bandpass", [v * 0.85, v * 1.15]) * g for v, g in zip(vogal, (1, 0.6))); return y * np.sin(np.pi * tq / d) ** 0.7
for k, tm in enumerate([20.9, 21.6, 22.4, 23.3, 24.6, 25.8, 27.4, 29.0, 31.2, 33.0]):
    put(amb, tm, grito(rng.uniform(380, 700), rng.uniform(0.7, 1.3)), db(-37 + rng.uniform(-3, 2)), rng.uniform(-0.9, 0.9))
# gaivotas
def gaivota(d=0.45):
    tq = tt_(d); f = 1500 + 900 * np.sin(np.pi * tq / d) ** 2 - 500 * tq / d; x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return filt(x * (1 + 0.5 * np.sin(2 * np.pi * 28 * tq)), "bandpass", [900, 5000]) * np.sin(np.pi * tq / d)
for tm in [1.2, 3.9, 7.1, 8.0, 10.4, 10.7, 11.0, 11.35, 11.8, 50.5, 54.0, 57.6]:
    for k in range(rng.integers(1, 3)): put(amb, tm + k * 0.5, gaivota(rng.uniform(0.35, 0.55)), db(-29), rng.uniform(-0.9, 0.9))
# o ronco da onda chegando: grave crescendo + estrondo médio
ronco = ruidoN(28, 140, 2) * 1.0 + ruidoN(180, 1400, 2) * 0.55 * sm(26, 38, t) + ruidoN(1500, 6000, 2) * 0.25 * sm(33, 39, t)
ronco *= curva([(16.6, 0.0), (18.5, 0.25), (19.3, 0.45), (25, 0.55), (32, 0.75), (36, 1.0), (38.5, 1.6), (IMP, 2.0), (IMP + 0.01, 0), (60, 0)])
amb += np.stack([ronco, np.roll(ronco, 300)], 1) * db(-11)
# enchente: marolas batendo, destroços se chocando
lap = np.zeros(N)
for tm in np.arange(42.1, 60, 0.37):
    tm += rng.uniform(-0.12, 0.12); d = rng.uniform(0.15, 0.4); tq = tt_(d)
    x = filt(rng.standard_normal(len(tq)), "bandpass", [300, 2500]) * np.exp(-tq * 14) * np.minimum(1, tq / 0.01)
    i = int(tm * SR); n = min(len(x), N - i); lap[i:i + n] += x[:n] * rng.uniform(0.4, 1)
lap += ruidoN(200, 1500) * 0.15 * sm(42.05, 42.4, t)
amb += np.stack([lap, np.roll(lap, 1500)], 1) * db(-23)
def toc(f0=180, d=0.25):   # madeira/plástico batendo
    tq = tt_(d); return (np.sin(2 * np.pi * f0 * tq) + 0.5 * np.sin(2 * np.pi * f0 * 2.7 * tq)) * np.exp(-tq * 22) + filt(rng.standard_normal(len(tq)), "bandpass", [800, 4000]) * np.exp(-tq * 60) * 0.4
for tm in [43.2, 45.1, 47.9, 50.2, 52.7, 55.1, 57.3, 58.8]: put(amb, tm, toc(rng.uniform(120, 260)), db(-30), rng.uniform(-0.8, 0.8))
# passarinhos (bem-te-vi e sabiá): cantam na praia calma, somem com a onda, voltam no fim
def bemtevi():
    out = []
    for f0, d in [(2900, 0.09), (3400, 0.08), (2600, 0.22)]:
        tq = tt_(d); f = f0 * (1 + 0.12 * np.sin(np.pi * tq / d)); out.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tq / d) ** 0.6); out.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(out)
def trinado(d=0.7):
    tq = tt_(d); f = 3800 + 900 * np.sin(2 * np.pi * 14 * tq) - 1200 * tq / d; return np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * tq)) * np.sin(np.pi * tq / d)
def piu(): tq = tt_(0.07); return np.sin(2 * np.pi * np.cumsum(5200 - 22000 * tq) / SR) * np.sin(np.pi * tq / 0.07)
for tm in np.arange(0.5, 17, 1.3):
    tm += rng.uniform(-0.4, 0.4); k = rng.integers(0, 3); x = bemtevi() if k == 0 else trinado(rng.uniform(0.4, 0.9)) if k == 1 else np.concatenate([piu(), np.zeros(1500), piu()])
    put(amb, tm, x, db(-33 + rng.uniform(-4, 2)), rng.uniform(-0.9, 0.9))
for tm in np.arange(46, 59.5, 1.7):
    put(amb, tm + rng.uniform(-0.4, 0.4), trinado(rng.uniform(0.4, 0.8)) if rng.random() < 0.5 else bemtevi(), db(-36 + rng.uniform(-3, 2)), rng.uniform(-0.9, 0.9))
# revoada fugindo da onda (asas batendo) e a crista arrebentando (chiado forte crescendo)
for tm in [17.2, 18.1, 19.6]:
    d = 1.6; tq = tt_(d); x = filt(rng.standard_normal(len(tq)), "bandpass", [300, 3000]) * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * tq)) * np.sin(np.pi * tq / d)
    put(amb, tm, x, db(-30), rng.uniform(-0.7, 0.7))
crista = ruidoN(2000, 9000, 2) * curva([(18, 0), (22, 0.3), (32, 0.6), (38.5, 1.3), (IMP, 1.6), (IMP + 0.01, 0), (60, 0)])
amb += np.stack([crista, np.roll(crista, 700)], 1) * db(-24)
# alarme de carro lá longe na orla (depois da onda)
alarme = np.sin(2 * np.pi * np.cumsum(900 + 350 * np.sign(np.sin(2 * np.pi * 1.6 * t))) / SR)
alarme = filt(alarme, "bandpass", [600, 2500]) * sm(44, 45, t) * (1 - sm(58.6, 59.6, t))
amb += np.stack([alarme * 0.6, alarme], 1) * db(-46)

# ======================= EFEITOS =======================
def passo_areia(d=0.16, br=1.0):
    tq = tt_(d); x = filt(rng.standard_normal(len(tq)), "bandpass", [600, 5000]) * np.exp(-tq * 26) + filt(rng.standard_normal(len(tq)), "lowpass", 300) * np.exp(-tq * 30) * 0.8
    return x * br * np.minimum(1, tq / 0.006)
def baque(f0=70, d=0.5, br=0.5):
    tq = tt_(d); return np.sin(2 * np.pi * np.cumsum(f0 + 90 * np.exp(-tq * 25)) / SR) * np.exp(-tq * 8) + filt(rng.standard_normal(len(tq)), "lowpass", 1200) * np.exp(-tq * 30) * br
def respingo(d=0.9, br=1.0):
    tq = tt_(d); return (np.sin(2 * np.pi * np.cumsum(160 + 420 * np.exp(-tq * 18)) / SR) * np.exp(-tq * 7) * 0.6 + filt(rng.standard_normal(len(tq)), "bandpass", [500, 7000]) * np.exp(-tq * 6) * br)
def whoosh(d, lo=200, hi=3000, forma=2.0):
    x = chiado(d, lo, hi); k = np.linspace(0, 1, len(x)); return x * np.sin(np.pi * k) ** forma
def rangido(d=0.35, f0=320):   # madeira rangendo
    tq = tt_(d); f = f0 * (1 + 0.3 * np.sin(np.pi * tq / d)); x = 2 * ((np.cumsum(f) / SR) % 1) - 1
    x *= (rng.random(len(tq)) < 0.25) * 1.0 + 0.3; return filt(x, "bandpass", [400, 2200]) * np.sin(np.pi * tq / d)
# gole de canudo (slurp) 2.2–3.6
tq = tt_(1.3); slurp = filt(rng.standard_normal(len(tq)), "bandpass", [700, 3500]) * (0.4 + 0.6 * (np.sin(2 * np.pi * 9 * tq) > 0.2)) * env(1.3, 0.08, 0.2)
put(sfx, 2.3, slurp, db(-22)); put(sfx, 3.55, baque(240, 0.15, 0.2) * 0.4, db(-28))
tq = tt_(0.3); put(sfx, 3.75, np.sin(2 * np.pi * np.cumsum(140 + 60 * np.sin(np.pi * tq / 0.3)) / SR) * np.sin(np.pi * tq / 0.3), db(-30))   # "ahh" de satisfação (grave)
# vendedor passando: chinelo na areia
for tm in np.arange(5.0, 14.2, 0.42): put(sfx, tm, passo_areia(0.12, 0.6), db(-36), np.clip((tm - 8.3) / -4, -0.8, 0.8))
# peixes se debatendo (tapas molhados)
def tapa(d=0.08):
    tq = tt_(d); return filt(rng.standard_normal(len(tq)), "bandpass", [700, 5000]) * np.exp(-tq * 70)
for tm in np.arange(11.5, 21, 0.23): put(sfx, tm + rng.uniform(0, 0.15), tapa(), db(-37 + rng.uniform(-5, 3)), rng.uniform(-0.7, 0.3))
# levantando da cadeira de praia (alumínio + lona)
put(sfx, 15.55, rangido(0.45, 520) * 0.7 + whoosh(0.45, 300, 4000) * 0.3, db(-26), 0.2)
tq = tt_(0.12); put(sfx, 16.05, (np.sin(2 * np.pi * 1900 * tq) + 0.6 * np.sin(2 * np.pi * 3100 * tq)) * np.exp(-tq * 40), db(-36), 0.3)
for k in range(4): put(sfx, 16.3 + k / 2.0 + 0.25, passo_areia(0.16), db(-27), 0.15 * (-1) ** k)
# coco caindo na areia
put(sfx, 20.05, baque(110, 0.35, 0.6), db(-22), 0.2)
# corrida: passos na areia, respiração ofegante
for k in range(int((32.1 - 23.0) * 3.3)):
    tm = 23.0 + (k + 0.5) / 3.3; put(sfx, tm, passo_areia(0.15, 1.2), db(-21), 0.12 * (-1) ** k)
for k in range(int((34.5 - 23.2) / 0.62)):
    tm = 23.2 + k * 0.62; d = 0.32; tq = tt_(d); x = filt(rng.standard_normal(len(tq)), "bandpass", [500, 2600]) * np.sin(np.pi * tq / d) ** 2
    put(sfx, tm, x * (1.0 if k % 2 else 0.7), db(-31))
# isopor do vendedor sacudindo (rangido de isopor + gelo)
for tm in np.arange(23.4, 30.8, 0.3):
    tq = tt_(0.12); x = filt(rng.standard_normal(len(tq)), "bandpass", [1800, 6000]) * np.exp(-tq * 35) * (1 + np.sin(2 * np.pi * 70 * tq))
    put(sfx, tm, x, db(-34), -0.5)
    if rng.random() < 0.6:
        tq = tt_(0.15); put(sfx, tm + 0.05, sum(np.sin(2 * np.pi * f * tq) for f in (2400, 3700)) * np.exp(-tq * 30), db(-42), -0.5)
# escada de madeira
for k in range(4): put(sfx, 32.3 + k * 0.58, baque(150, 0.3, 0.7) * 0.7 + rangido(0.3, 280 + 40 * k) * 0.5, db(-24), 0.1 * (-1) ** k)
put(sfx, 34.4, baque(120, 0.25, 0.8), db(-23))
for k in range(4): put(sfx, 34.0 + k * 0.6, rangido(0.35, 240), db(-31), -0.1)
# coração acelerando antes da pancada
tm = 36.2
while tm < IMP - 0.1:
    for o, g in ((0, 1.0), (0.13, 0.6)): put(sfx, tm + o, baque(52, 0.22, 0.05), db(-20) * g)
    tm += lerp(0.72, 0.38, (tm - 36.2) / 3.3) if (lerp := (lambda a, b, k: a + (b - a) * k)) else 0
# A PANCADA
tq = tt_(2.6); x = rng.standard_normal(len(tq))
estr = filt(x, "lowpass", 900) * np.exp(-tq * 1.3) * 2.2 + filt(x, "bandpass", [900, 8000]) * np.exp(-tq * 2.5) * 0.8 + np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-tq * 6)) / SR) * np.exp(-tq * 1.8) * 1.4
put(sfx, IMP - 0.03, estr, db(-6))
# debaixo d'água: turbulência abafada, bolhas, pancadas surdas
tur = filt(rng.standard_normal(N), "lowpass", 400) * 1.2 * FUNDO
bol = np.zeros(N)
for tm in np.arange(IMP + 0.1, 42.0, 0.03):
    d = 0.06; tq = tt_(d); f = rng.uniform(300, 1400) * (1 + 1.5 * tq / d); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tq / d)
    i = int(tm * SR); bol[i:i + len(x)] += x * rng.uniform(0.2, 1)
sfx += np.stack([tur + bol * 0.5, np.roll(tur, 400) + np.roll(bol, 900) * 0.5], 1) * db(-14)
for tm in [40.2, 40.9, 41.5]: put(sfx, tm, filt(baque(60, 0.4, 0.6), "lowpass", 600), db(-16), rng.uniform(-0.5, 0.5))
# volta à superfície
put(sfx, 42.0, respingo(1.2, 1.3), db(-15)); put(sfx, 42.05, whoosh(0.5, 400, 6000), db(-24))
# siri: estalos da pinça; arremesso e "ploft"
for tm in np.arange(42.6, 45.7, 0.31):
    tq = tt_(0.05); put(sfx, tm + rng.uniform(0, 0.08), filt(rng.standard_normal(len(tq)), "highpass", 2500) * np.exp(-tq * 120), db(-29), 0.25)
put(sfx, 45.8, whoosh(0.35, 600, 5000), db(-26), 0.4); put(sfx, 46.35, respingo(0.4, 0.6) * 0.6, db(-27), 0.6)
# boia de flamingo: rangido de borracha
def borracha(d=0.3, f0=420):
    tq = tt_(d); f = f0 * (1 + 0.4 * np.sin(np.pi * tq / d)); x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)); return filt(x, "bandpass", [300, 1600]) * np.sin(np.pi * tq / d) * (0.6 + 0.4 * (rng.random(len(tq)) < 0.5))
for tm in [46.7, 47.9, 56.6, 57.9]: put(sfx, tm, borracha(rng.uniform(0.2, 0.35), rng.uniform(380, 520)), db(-34), -0.5)
# procurando a sunga na água / alcançando
put(sfx, 53.3, whoosh(0.8, 300, 2500) * 0.8, db(-27)); put(sfx, 53.3, respingo(0.6, 0.4) * 0.3, db(-27)); put(sfx, 55.0, whoosh(0.6, 400, 3000), db(-28), 0.2)
# remadinhas
for tm in np.arange(46.2, 53, 1.75): put(sfx, tm, respingo(0.35, 0.3) * 0.35, db(-34), 0.3 * np.sin(tm))

# ======================= TRILHA (por código) =======================
def nota(m): return 440 * 2 ** ((m - 69) / 12)
def pluck(f, d=1.2, brilho=0.5):   # violão: Karplus-Strong por filtro recursivo
    L = max(2, int(SR / f)); n = int(d * SR); x = np.zeros(n); x[:L] = filt(rng.uniform(-1, 1, L), "lowpass", 1500 + 4000 * brilho) if L > 20 else rng.uniform(-1, 1, L)
    a = np.zeros(L + 2); a[0] = 1; a[L] = -0.497; a[L + 1] = -0.497
    y = lfilter([1], a, x); return y / (np.abs(y).max() + 1e-9) * np.minimum(1, np.arange(n) / 30)
def acorde(ms, d=1.4, arp=0.012, g=1.0):
    y = np.zeros(int((d + arp * len(ms)) * SR))
    for k, m in enumerate(ms): p = pluck(nota(m), d); i = int(k * arp * SR); y[i:i + len(p)] += p * g
    return y / len(ms) * 2
def baixo(m, d=0.5):
    tq = tt_(d); f = nota(m); return (np.sin(2 * np.pi * f * tq) + 0.3 * np.sin(4 * np.pi * f * tq)) * np.minimum(1, tq / 0.01) * np.exp(-tq * 3)
def shaker(d=0.07):
    tq = tt_(d); return filt(rng.standard_normal(len(tq)), "highpass", 5000) * np.sin(np.pi * tq / d)
def pizz(f, d=0.3):
    tq = tt_(d); return sum(a * np.sin(2 * np.pi * f * k * tq) * np.exp(-tq * (11 + 6 * k)) for k, a in [(1, 1), (2, 0.5), (3, 0.25)]) * np.minimum(1, tq / 0.002)
def xilo(f, d=0.3):
    tq = tt_(d); return (np.sin(2 * np.pi * f * tq) + 0.4 * np.sin(2 * np.pi * f * 3.9 * tq) * np.exp(-tq * 30)) * np.exp(-tq * 14)
def caixa():
    tq = tt_(0.14); return (filt(rng.standard_normal(len(tq)), "bandpass", [1500, 6000]) * 0.8 + np.sin(2 * np.pi * 190 * tq) * 0.5) * np.exp(-tq * 28)
def bumbo():
    tq = tt_(0.3); return np.sin(2 * np.pi * np.cumsum(48 + 85 * np.exp(-tq * 30)) / SR) * np.exp(-tq * 10)
def metais(ms, d=0.5, dec=4):
    tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.25, 0.25): x = x + 2 * ((tq * nota(m) * (1 + dd / 100)) % 1) - 1
    return filt(x / len(ms), "lowpass", 2600) * np.minimum(1, tq / 0.012) * np.exp(-tq * dec)
def cordas(ms, d, trem=0.0):
    tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.3, 0, 0.3): x = x + 2 * ((tq * nota(m) * (1 + dd / 100) + rng.random()) % 1) - 1
    x = filt(x / len(ms), "lowpass", 2200) * np.minimum(1, tq / 0.3) * np.minimum(1, (d - tq) / 0.3)
    if trem: x *= 0.6 + 0.4 * np.sin(2 * np.pi * trem * tq)
    return x
def coro(ms, d):   # "aaah" celestial: serras com formantes de A
    tq = tt_(d); x = 0
    for m in ms:
        for dd in (-0.4, 0.4): f = nota(m) * (1 + dd / 100) * (1 + 0.004 * np.sin(2 * np.pi * 5 * tq)); x = x + 2 * ((np.cumsum(f) / SR) % 1) - 1
    y = filt(x, "bandpass", [650, 950]) + 0.6 * filt(x, "bandpass", [1050, 1400]) + 0.25 * filt(x, "bandpass", [2500, 3000])
    return y / len(ms) * np.minimum(1, tq / 0.6) * np.minimum(1, (d - tq) / 0.2)
def steel(f, d=0.8):  # tambor de aço (pan)
    tq = tt_(d); return sum(a * np.sin(2 * np.pi * f * k * tq) * np.exp(-tq * (3 + 2.5 * k)) for k, a in [(1, 1), (2, 0.45), (3.02, 0.2), (4.1, 0.1)]) * np.minimum(1, tq / 0.003)
def tp(tm, x, g, pan=0.0): put(tr, tm, x, db(g), pan)

# a) bossa na praia 0–9.65 (110 bpm): violão, baixo, shaker
BPM = 110; b = 60 / BPM
ACS = [[62, 66, 69, 73], [59, 62, 66, 69], [64, 67, 71, 74], [57, 61, 64, 67, 71]]   # Dmaj7 Bm7 Em7 A7(9)
BX = [38, 35, 40, 33]
for c in range(5):
    t0 = 0.25 + c * 4 * b
    if t0 > 9.6: break
    ac = [m - 12 for m in ACS[c % 4]]
    for pos in (0, 1.5, 3.0):
        tm = t0 + pos * b
        if tm < 9.62: tp(tm, acorde(ac, 0.9, 0.01, 1.0 if pos == 0 else 0.7), -15, 0.25)
    for pos, dm in ((0, 0), (1.5, 7), (2, 0), (3.5, 7)):
        tm = t0 + pos * b
        if tm < 9.62: tp(tm, baixo(BX[c % 4] + dm, 0.45), -14)
    for k in range(8):
        tm = t0 + k * b / 2
        if tm < 9.62: tp(tm, shaker(), -30 + (3 if k % 2 else 0), -0.3)
# o mar some: a música "derrete" (desce de tom e para)
tq = tt_(0.9); f = np.geomspace(nota(62), nota(50), len(tq)); tp(9.62, filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "lowpass", 900) * env(0.9, 0.02, 0.2), -20, 0.2)
# b) pizz "na ponta dos pés" (Cida catando peixe) 10.6–15.3
esc = [62, 65, 69, 65, 62, 64, 65, 64]
for k in range(19):
    tm = 10.6 + k * 0.25
    if tm > 15.3: break
    tp(tm, pizz(nota(esc[k % 8])), -22, -0.2 if k % 2 else 0.2)
    if k % 4 == 0: tp(tm, pizz(nota(esc[k % 8] - 24), 0.4), -21)
# c) tensão: trêmulo subindo 15.4–19.2
for k, m in enumerate([[50, 57], [51, 58], [52, 59], [53, 60]]):
    tp(15.4 + k * 0.95, cordas(m, 1.05, trem=11), -24)
# d) "PUTA QUE PARIU": golpe de metais
for k, (dt, ms) in enumerate([(0, [38, 50, 57]), (0.32, [39, 51, 58]), (0.78, [41, 53, 60, 65])]):
    tp(19.5 + dt, metais(ms, 0.55 if k < 2 else 1.6, 4 if k < 2 else 1.6), -10)
tp(19.3, bumbo(), -10); tp(20.08, bumbo(), -9)
# e) perseguição 21.2–36.1 (165 bpm): ostinato em ré menor, caixa, bumbo, metais no tempo forte
B2 = 60 / 165; ost = [62, 69, 65, 69, 62, 70, 65, 70, 61, 69, 64, 69, 61, 69, 64, 67]
k = 0; tm = 21.2
while tm < 36.05:
    m = ost[k % 16] + (2 if 28.0 < tm < 32.2 else 0) + (5 if tm > 32.2 else 0)
    tp(tm, pizz(nota(m), 0.18), -19, 0.25 * (-1) ** k)
    if k % 4 == 0: tp(tm, bumbo(), -17)
    if k % 4 == 2: tp(tm, caixa(), -23)
    if k % 16 == 0: tp(tm, metais([m - 24, m - 12], 0.4), -19)
    tm += B2 / 2; k += 1
for i, m in enumerate([84, 88, 91, 96]): tp(31.85 + i * 0.06, xilo(nota(m), 0.2), -20, 0.4)   # "pago no céu" (risadinha de xilofone)
# subindo a escada: pizz em escada
for i in range(8): tp(32.25 + i * 0.27, pizz(nota(62 + [0, 2, 4, 5, 7, 9, 11, 12][i]), 0.25), -18, 0.2)
# f) "C DE CRISTO": coro celestial subindo até a pancada
tp(36.1, coro([62, 66, 69, 74], 3.5), -15); tp(37.4, coro([64, 68, 71, 76], 2.2), -16)
tq = tt_(3.4); tp(36.15, np.sin(2 * np.pi * nota(98) * tq) * 0.15 * np.minimum(1, tq / 1.5) * np.minimum(1, (3.4 - tq) / 0.1), -24)   # brilho
# g) depois da onda: cutucada cômica do siri, depois steel drum resignado
tq = tt_(0.5); f = np.geomspace(nota(72), nota(96), len(tq)); tp(42.85, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.5, 0.01, 0.1) * 0.7, -21)   # apito subindo
tp(43.0, xilo(nota(91), 0.25), -19)
mel = [(0, 74), (0.5, 76), (1.0, 78), (1.5, 81), (2.25, 78), (2.75, 76), (3.5, 74), (4.0, 71), (4.5, 74)]
for rep in range(2):
    t0 = 44.4 + rep * 4.4
    for dt, m in mel: tp(t0 + dt, steel(nota(m), 0.7), -22, 0.15)
    for dt, m in ((0, 50), (1.1, 57), (2.2, 55), (3.3, 52)): tp(t0 + dt, baixo(m, 0.6), -20)
    for i in range(16): tp(t0 + i * 0.275, shaker(0.05), -32, -0.3)
# "cadê minha sunga?": para tudo; trombone triste
for k, m in enumerate([58, 57, 56, 55]):
    d = 0.3 if k < 3 else 1.0; tq = tt_(d); f = nota(m) * (1 + (0.03 * np.sin(2 * np.pi * 5 * tq) if k == 3 else 0))
    tp(55.2 + k * 0.3, 0.5 * filt(2 * ((np.cumsum(f) / SR) % 1) - 1, "lowpass", 900) * np.minimum(1, tq / 0.03) * np.exp(-tq * 1.4), -16)
# risada da Cida: floreio final de steel drum
for i, m in enumerate([74, 78, 81, 86, 81, 86, 90]): tp(57.75 + i * 0.12, steel(nota(m), 0.6), -21, 0.3 * (-1) ** i)
tp(58.65, steel(nota(74), 1.2) + steel(nota(78), 1.2) * 0.7 + steel(nota(81), 1.2) * 0.6, -19)
mus = tr * db(-11)
# debaixo d'água: tudo abafado
for buf in (amb, sfx, mus):
    for c in range(2): buf[:, c] = buf[:, c] * (1 - FUNDO) + filt(buf[:, c], "lowpass", 450) * FUNDO * 1.2

# ======================= VOZES (secas) =======================
for i, f in enumerate(T["falas"]):
    x, sr = sf.read(f"som/falas/{i:02d}.wav"); assert sr == SR
    if x.ndim > 1: x = x.mean(1)
    q = f["quem"]; pan = {"EU": 0.0, "VENDEDOR": 0.3, "CIDA": -0.3}[q]; g = {"EU": 1.0, "VENDEDOR": 0.85, "CIDA": 0.85}[q]
    if q != "EU": x = x * 0.88 + filt(x, "lowpass", 4500) * 0.12          # um pouco mais longe que o protagonista
    if f["ini"] < 10 and q == "VENDEDOR": g = 0.7
    put(voz, f["ini"], x, g, pan)

# ======================= MIXAGEM =======================
fala = np.zeros(N)
for f in T["falas"]:
    i, j = int((f["ini"] - 0.1) * SR), int((f["ini"] + f["dur"] + 0.15) * SR); fala[i:j] = 1
fala = np.convolve(fala, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = voz + (amb + mus) * (1 - 0.45 * fala)[:, None] + sfx * (1 - 0.25 * fala)[:, None]
mix[int((DUR - 0.45) * SR):] *= np.linspace(1, 0, N - int((DUR - 0.45) * SR))[:, None]
mix /= np.abs(mix).max() / 0.89
sf.write("som/mix_bruto.wav", mix.astype(np.float32), SR)
print("ok", mix.shape)
