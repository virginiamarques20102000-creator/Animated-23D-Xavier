"""Trilha e efeitos do vídeo do café (20,6 s), sintetizados por código e colocados nos tempos da cena.
Saída: som/mix.wav (voz intocada + música + efeitos, estéreo 48 kHz). O volume final (-14 LUFS) é feito no ffmpeg."""
import wave, numpy as np
SR = 48000; D = 20.6; N = int(D * SR)
rng = np.random.default_rng(11)
L = np.zeros(N); R = np.zeros(N)

def put(x, t0, g=1.0, pan=0.0):
    i = int(t0 * SR); j = min(N, i + len(x))
    if i >= N or j <= i: return
    a = np.cos((pan + 1) * np.pi / 4); b = np.sin((pan + 1) * np.pi / 4)
    L[i:j] += x[: j - i] * g * a * 1.41; R[i:j] += x[: j - i] * g * b * 1.41

def env(n, a, d):
    x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def lp(x, k):  # passa-baixa simples (média móvel k amostras)
    return np.convolve(x, np.ones(k) / k, "same")
def ruido(d): return rng.normal(0, 1, int(d * SR))

# ---------- música: violão dedilhado + baixo (leve, brasileiro), corta na revelação e cresce no final ----------
mus = np.zeros(N); bpm = 104; bt = 60 / bpm
def nota(f, d, tipo):
    n = int(d * SR); x = np.arange(n) / SR
    if tipo == "violao": return sum(np.sin(2*np.pi*f*k*x) * np.exp(-x*(3+k*2)) / k for k in (1, 2, 3, 4)) * np.minimum(1, x/0.003)
    if tipo == "baixo": return np.sin(2*np.pi*f*x) * np.exp(-x*3) * np.minimum(1, x/0.005)
    if tipo == "pad": return sum(np.sin(2*np.pi*f*k*x + k) / k for k in (1, 2, 3)) * np.minimum(1, x/0.8) * np.minimum(1, (d-x)/0.8)
    if tipo == "sino": return (np.sin(2*np.pi*f*x) + 0.4*np.sin(2*np.pi*f*2.76*x)) * np.exp(-x*4)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def soma(buf, x, t0, g):
    i = int(t0*SR); j = min(len(buf), i+len(x));
    if i < len(buf): buf[i:j] += x[:j-i] * g
acordes = [[60, 64, 67, 71], [57, 60, 64, 67], [62, 65, 69, 72], [55, 59, 62, 65]]  # Cmaj7 Am7 Dm7 G7
t = 0.0; k = 0
while t < 15.5:
    ac = acordes[(k // 8) % 4]
    padr = [0, 2, 1, 3, 2, 1, 3, 2]
    soma(mus, nota(hz(ac[padr[k % 8]]), 0.9, "violao"), t, 0.16)
    if k % 4 == 0: soma(mus, nota(hz(ac[0] - 24), 0.8, "baixo"), t, 0.32)
    if k % 4 == 2: soma(mus, nota(hz(ac[0] - 17), 0.6, "baixo"), t, 0.2)
    t += bt / 2; k += 1
mus[int(15.3*SR):int(15.6*SR)] *= np.linspace(1, 0, int(15.6*SR) - int(15.3*SR)); mus[int(15.6*SR):] = 0
for f, g in [(hz(48), 0.1), (hz(55), 0.09), (hz(64), 0.07), (hz(67), 0.06), (hz(72), 0.05)]: soma(mus, nota(f, 4.2, "pad"), 16.6, g)
for i2, m in enumerate([72, 76, 79, 84]): soma(mus, nota(hz(m), 1.5, "sino"), 15.58 + i2 * 0.09, 0.08)
t = 17.3; k = 0
while t < 20.4:
    ac = acordes[[0, 3][(k // 8) % 2]]
    soma(mus, nota(hz(ac[[0, 2, 1, 3][k % 4]] + 12), 0.9, "violao"), t, 0.13); t += bt / 2; k += 1
put(mus, 0, 0.6); put(np.roll(mus, 400), 0, 0.15, 0.5)

# ---------- ambiente: vento, passarinhos (dia), grilos (fim de tarde) ----------
vento = lp(ruido(D), 60); vento /= np.abs(vento).max(); put(vento * (0.6 + 0.4*np.sin(2*np.pi*0.2*np.arange(N)/SR)), 0, 0.035, -0.3)
for c in range(26):
    t0 = rng.uniform(0.2, 10.4); n = int(0.18*SR); x = np.arange(n)/SR
    f0 = rng.uniform(2800, 4200); put(np.sin(2*np.pi*(f0 + 900*np.sin(2*np.pi*rng.uniform(14, 22)*x))*x) * env(n, 0.005, 0.05), t0, 0.025, rng.uniform(-0.8, 0.8))
cr = np.zeros(int(6.5*SR))
for c in range(28):
    t0 = 0.1 + c*0.22; n = int(0.06*SR); x = np.arange(n)/SR
    cr[int(t0*SR):int(t0*SR)+n] += np.sin(2*np.pi*4400*x) * (0.5+0.5*np.sign(np.sin(2*np.pi*55*x))) * env(n, 0.003, 0.03)
put(cr, 10.7, 0.025, 0.5)
# ---------- efeitos ----------
def whoosh(d=0.5, f0=6, f1=60, sobe=False):
    n = int(d*SR); x = ruido(d); u = np.arange(n)/n
    y = np.zeros(n); k0 = f0
    for s in range(0, n, 2400):  # filtro que varia (abre e fecha)
        k = int(np.interp(s/n, [0, 0.5, 1], [f1, f0, f1])) or 1
        seg = x[s:s+2400]; y[s:s+2400] = lp(seg, k)
    e = np.sin(np.pi * (u**2 if sobe else u)) ** 2
    return y * e / (np.abs(y).max() + 1e-9)
def baque(f=70, d=0.5, g=1.0):
    n = int(d*SR); x = np.arange(n)/SR
    return (np.sin(2*np.pi*(f + 80*np.exp(-x*25))*x) * env(n, 0.002, d*0.35) + lp(rng.normal(0,1,n), 6) * env(n, 0.001, 0.03) * 0.8) * g
def tapa():
    n = int(0.18*SR); x = rng.normal(0,1,n)
    return (lp(x, 3) * env(n, 0.0005, 0.02) + np.pad(baque(160, 0.15), (0, n - int(0.15*SR))) * 0.4)
def toc(f=900):
    n = int(0.12*SR); x = np.arange(n)/SR
    return (np.sin(2*np.pi*f*x) * env(n, 0.001, 0.025) + rng.normal(0,1,n) * env(n, 0.0005, 0.006) * 0.5)
def boing():
    n = int(0.6*SR); x = np.arange(n)/SR; f = 320 + 140*np.sin(2*np.pi*9*x)*np.exp(-x*4)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * env(n, 0.003, 0.25)
def passo(g=1.0):
    n = int(0.09*SR); return lp(rng.normal(0,1,n), 4) * env(n, 0.002, 0.025) * g
def assobio(d):
    n = int(d*SR); x = np.arange(n)/SR; f = 1800 - 900*x/d
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.sin(np.pi*x/d)**2 * 0.5 + whoosh(d, 3, 30) * 0.5
def clank():
    n = int(0.7*SR); x = np.arange(n)/SR
    return sum(np.sin(2*np.pi*f*x) * np.exp(-x*a) for f, a in [(1250, 9), (1910, 12), (2760, 16), (3400, 20)]) * env(n, 0.001, 0.3) * 0.5
def boom():
    n = int(2.2*SR); x = np.arange(n)/SR
    sub = np.sin(2*np.pi*(42 + 60*np.exp(-x*12))*x) * np.exp(-x*1.6)
    corpo = lp(rng.normal(0,1,n), 20) * np.exp(-x*3) * 0.6
    prato = rng.normal(0,1,n) * np.exp(-x*2.2) * 0.12 * np.minimum(1, x/0.01)
    return (sub + corpo + prato)

def clink(f=2400, g=1.0):
    n = int(0.35*SR); x = np.arange(n)/SR
    return sum(np.sin(2*np.pi*f*r*x) * np.exp(-x*a) for r, a in [(1, 14), (1.52, 18), (2.31, 24), (3.1, 30)]) * env(n, 0.0005, 0.2) * 0.4 * g
def farfalha(d):
    n = int(d*SR); x = rng.normal(0, 1, n); y = x - np.convolve(x, np.ones(6)/6, "same")
    return y * (0.4 + 0.6*np.abs(np.sin(2*np.pi*7*np.arange(n)/SR))) * np.sin(np.pi*np.arange(n)/n) * 0.5
# whooshes nas transições e nos golpes de câmera
for t0, d, g in [(1.7, 0.9, 0.3), (2.45, 0.5, 0.3), (3.0, 0.45, 0.25), (3.92, 0.35, 0.35), (4.2, 0.5, 0.25), (5.3, 0.45, 0.25), (6.55, 0.7, 0.3), (7.4, 0.35, 0.35), (8.3, 0.45, 0.2), (9.45, 0.7, 0.25), (10.55, 0.35, 0.35), (11.55, 0.45, 0.25), (12.4, 0.4, 0.2), (12.98, 0.45, 0.25), (14.35, 0.35, 0.35), (14.5, 0.6, 0.3), (15.95, 0.45, 0.25), (17.15, 0.35, 0.35), (17.8, 0.9, 0.3), (18.4, 1.2, 0.3)]:
    put(whoosh(d), t0, g, rng.uniform(-0.4, 0.4))
# a gota pinga no chão
put(toc(1500) * 0.6, 3.67, 0.5); put(toc(2200) * 0.4, 3.7, 0.2)
# sete cadeados: tlec metálico um atrás do outro + balanço
for k in range(7): put(clink(2000 + k * 150), 5.80 + k * 0.075, 0.55, -0.4 + k * 0.12); put(baque(180, 0.15) * 0.3, 5.80 + k * 0.075, 0.4)
# passos na trilha
for i2 in range(10): put(passo(0.9), 7.6 + i2 * 0.322, 0.16, 0.2)
# o buquê farfalha na entrega e na revelação; piscadela; revelação brilhante
put(farfalha(0.45), 12.45, 0.35, 0.2); put(clink(4200, 0.5), 13.46, 0.25, -0.3)
put(farfalha(0.6), 15.2, 0.4); put(whoosh(0.35, 3, 30, True), 15.4, 0.3)
# espia pros lados (pizzicato na ponta dos pés)
for i2, m in enumerate([67, 64, 67, 64]):
    n = int(0.15*SR); x = np.arange(n)/SR; put(np.sin(2*np.pi*hz(m)*x) * np.exp(-x*25), 16.85 + i2 * 0.14, 0.12, (-1)**i2 * 0.5)
# gole de café
put(lp(ruido(0.35), 12) * env(int(0.35*SR), 0.05, 0.12), 17.95, 0.2)

# ---------- voz por cima ----------
w = wave.open("som/voz.wav"); v = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
if w.getnchannels() == 2: v = v[::2]
# abaixa a trilha onde há voz (sidechain suave)
envv = np.convolve(np.abs(np.pad(v, (0, max(0, N - len(v))))[:N]), np.ones(4800) / 4800, "same")
duck = 1 - 0.35 * np.clip(envv / (envv.max() + 1e-9) * 3, 0, 1)
L *= duck; R *= duck
vv = np.zeros(N); vv[: min(N, len(v))] = v[:N]
L += vv; R += vv
pk = max(np.abs(L).max(), np.abs(R).max()); L /= pk / 0.9; R /= pk / 0.9
out = (np.stack([L, R], 1) * 32767).astype(np.int16)
o = wave.open("som/mix.wav", "wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes(out.tobytes()); o.close()
print("ok", D)
