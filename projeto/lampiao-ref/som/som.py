"""Trilha e efeitos do teste do Lampião (12,1 s), sintetizados por código e colocados nos tempos da cena.
Saída: som/mix.wav (voz intocada + música + efeitos, estéreo 48 kHz). O volume final (-14 LUFS) é feito no ffmpeg."""
import wave, numpy as np
SR = 48000; D = 12.1; N = int(D * SR)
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

# ---------- música: marimba + pizzicato saltitante (dia), pad quente (amanhecer) ----------
mus = np.zeros(N)
bpm = 118; bt = 60 / bpm
def nota(f, d, tipo):
    n = int(d * SR); x = np.arange(n) / SR
    if tipo == "marimba": return (np.sin(2*np.pi*f*x) + 0.25*np.sin(2*np.pi*f*4*x)*np.exp(-x*30)) * env(n, 0.002, 0.22)
    if tipo == "pizz": return (np.sin(2*np.pi*f*x) + 0.4*np.sin(2*np.pi*2*f*x) + 0.2*np.sin(2*np.pi*3*f*x)) * env(n, 0.003, 0.12)
    if tipo == "baixo": return np.sin(2*np.pi*f*x) * env(n, 0.005, 0.3)
    if tipo == "pad": return sum(np.sin(2*np.pi*f*k*x + k) / k for k in (1, 2, 3)) * np.minimum(1, x / 0.6) * np.minimum(1, (d - x) / 0.6)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
# progressão em ré menor (sertão, um pouco de mistério): Dm - C - Bb - A
acordes = [[62, 65, 69], [60, 64, 67], [58, 62, 65], [57, 61, 64]]
padrao = [0, 2, 1, 2, 0, 1, 2, 1]
k = 0; t = 0.0
while t < 7.0:
    ac = acordes[(k // 8) % 4]
    m = ac[padrao[k % 8]] + 12
    x = nota(hz(m), 0.5, "marimba"); mus[int(t*SR):int(t*SR)+len(x)] += x[: max(0, N - int(t*SR))] * 0.22
    if k % 2 == 0:
        b = nota(hz(ac[0] - 24), 0.6, "baixo"); i = int(t*SR); mus[i:i+len(b)] += b[: max(0, N-i)] * 0.3
    if k % 4 == 2:
        p = nota(hz(ac[2]), 0.3, "pizz"); i = int(t*SR); mus[i:i+len(p)] += p[: max(0, N-i)] * 0.18
    t += bt / 2; k += 1
mus[int(6.95*SR):int(7.25*SR)] *= np.linspace(1, 0, int(7.25*SR) - int(6.95*SR))
mus[int(7.25*SR):] = 0
# amanhecer: pad em ré maior suave, corta seco no "tudo"
for f, g in [(hz(50), 0.12), (hz(57), 0.1), (hz(62), 0.08), (hz(66), 0.06)]:
    x = nota(f, 4.0, "pad"); i = int(7.1*SR); mus[i:i+len(x)] += x[: N - i] * g
mus[int(11.0*SR):] *= np.exp(-np.arange(N - int(11.0*SR)) / (0.03*SR))
put(mus, 0, 0.55); put(np.roll(mus, 300), 0, 0.12, 0.6)

# ---------- ambiente ----------
vento = lp(ruido(D), 60); vento = vento / np.abs(vento).max()
mod = 0.6 + 0.4 * np.sin(2*np.pi*0.23*np.arange(N)/SR)
amb = vento * mod; amb[int(7.1*SR):] *= 0.3
put(amb, 0, 0.05, -0.3)
# grilos e fogueira no amanhecer
cr = np.zeros(int(4.0*SR))
for c in range(16):
    t0 = 0.2 + c * 0.24 + rng.uniform(0, 0.05); n = int(0.06*SR); x = np.arange(n)/SR
    s = np.sin(2*np.pi*4300*x) * (0.5+0.5*np.sign(np.sin(2*np.pi*55*x))) * env(n, 0.003, 0.03)
    cr[int(t0*SR):int(t0*SR)+n] += s
put(cr, 7.15, 0.035, 0.5)
fogo = np.zeros(int(4.0*SR))
for c in range(70):
    t0 = rng.uniform(0, 3.9); n = int(0.02*SR); fogo[int(t0*SR):int(t0*SR)+n] += rng.normal(0, 1, n) * env(n, 0.0005, 0.004) * rng.uniform(0.3, 1)
fogo += lp(rng.normal(0, 1, len(fogo)), 200) * 0.4
put(fogo, 7.1, 0.07, -0.4)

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

# câmera: um whoosh em cada golpe grande
for t0, d, g, pan in [(1.5, 0.55, 0.35, 0.3), (2.35, 0.9, 0.3, -0.2), (3.15, 0.8, 0.25, 0.2), (4.48, 0.4, 0.35, 0), (6.2, 0.7, 0.3, -0.3), (6.95, 0.45, 0.3, 0), (8.0, 0.6, 0.22, 0.2)]:
    put(whoosh(d), t0, g, pan)
put(whoosh(0.3, 3, 40, True), W_TUDO := 10.73, 0.5)
# cartaz voando e batendo no poste
put(whoosh(0.55, 10, 80) * 0.6, 1.38, 0.25, 0.5); put(tapa(), 1.95, 0.55, -0.3); put(toc(420), 1.97, 0.25, -0.3)
# passos andando (drone) e correndo (soldados)
for i in range(9): put(passo(), 2.9 + i * 0.42, 0.12, -0.2)
for i in range(11): put(passo(1.3), 4.62 + i * 0.13 + (i % 2) * 0.02, 0.2, 0.4)
# arremesso: corte do ar + pedra assobiando
put(whoosh(0.18, 2, 20), 5.28, 0.5, -0.2); put(assobio(0.6), 5.36, 0.22, 0.2)
# pedrada no quepe (5,96) + boing cartunesco, câmera lenta
put(toc(700), 5.96, 0.9); put(baque(110, 0.4), 5.96, 0.6); put(boing(), 6.0, 0.35, 0.1)
# soldado 2 freia derrapando
put(lp(ruido(0.4), 8) * env(int(0.4*SR), 0.02, 0.15), 6.08, 0.35, 0.5)
# soldado 1 cai de costas
put(baque(60, 0.6), 6.67, 0.9, 0.2); put(lp(ruido(0.3), 5) * env(int(0.3*SR), 0.003, 0.08), 6.67, 0.3)
# Lampião foge correndo
for i in range(6): put(passo(1.2), 6.3 + i * 0.12, 0.15, -0.4)
# pedra e quepe quicando
for t0, g in [(7.04, 0.4), (7.30, 0.25), (7.45, 0.15)]: put(toc(1300), t0, g * 0.6, 0.3)
put(passo(0.8), 7.33, 0.2, -0.2)
# o susto: boom, chapéu pulando, caneca caindo
put(boom(), 11.0, 1.0); put(baque(90, 0.3), 11.0, 0.6)
put(whoosh(0.25, 4, 50), 11.02, 0.25, 0.3); put(clank(), 11.76, 0.35, 0.4); put(toc(1800), 11.9, 0.15, 0.4)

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
