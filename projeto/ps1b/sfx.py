# Efeitos sonoros do corte de 40 s, todos sintetizados (numpy), e mixagem final:
#   narração (entra em 1.2 s) + trilha lo-fi (abaixa sob a voz) + efeitos.
#   python3 sfx.py narracao.wav trilha.wav saida.wav
import sys, wave
import numpy as np

SR = 44100; DUR = 40.0; N = int(SR * DUR)
rng = np.random.default_rng(7)

def le(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch).mean(1) if ch > 1 else x
    y = np.zeros(N); y[:min(N, len(x))] = x[:N]; return y
def fftconv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h)))); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]
def lp(x, fc):
    k = int(SR / fc * 5) + 1; a = np.exp(-2 * np.pi * fc / SR); return fftconv(x, (1 - a) * a ** np.arange(k))
def hp(x, fc): return x - lp(x, fc)
def bp(x, lo, hi): return hp(lp(x, hi), lo)
def reverb(x, seg=1.5, seed=3):
    r = np.random.default_rng(seed); k = int(seg * SR)
    ir = r.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir = lp(ir, 3500); ir[:150] = 0
    return fftconv(x, ir / np.sqrt(np.sum(ir ** 2)) * 0.5)
def janela(a, b, fi=0.05, fo=0.1):
    t = np.arange(N) / SR
    return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1)
def poe(dst, sig, t0, g=1.0):
    i = int(t0 * SR); k = min(len(sig), N - i)
    if k > 0: dst[i:i + k] += sig[:k] * g

t = np.arange(N) / SR
fx = np.zeros(N)

# despertador de celular: bipes duplos em 2.6–4.8, 33.4–40 (mais baixo no fim)
def alarme(a, b, g):
    s = np.zeros(N)
    for k in np.arange(a, b, 0.5):
        for d in (0, 0.13):
            n = int(0.09 * SR); x = np.arange(n) / SR
            bip = (np.sign(np.sin(2 * np.pi * 2093 * x)) * 0.5 + np.sin(2 * np.pi * 1046 * x) * 0.5) * np.minimum(1, (0.09 - x) * 80) * np.minimum(1, x * 400)
            poe(s, bip, k + d, g)
    return s
al = alarme(2.6, 4.75, 0.22) + alarme(33.4, 36.4, 0.26) + alarme(36.4, 39.6, 0.12)
fx += lp(al, 6000) + reverb(al, 0.6) * 0.5

# ventilador / ar do quarto
quarto = (janela(0, 6.8) + janela(29.5, 40)) * lp(rng.standard_normal(N), 500) * 0.06
fx += quarto

# cozinha: fluorescente zumbindo, colherinha no copo, gole
coz = janela(6.8, 12.4) + janela(28.0, 29.5)
fx += coz * (np.sin(2 * np.pi * 120 * t) * 0.012 + np.sin(2 * np.pi * 240 * t) * 0.006)
for k, f in ((9.95, 3100), (10.15, 3350), (10.3, 2950)):
    n = int(0.25 * SR); x = np.arange(n) / SR
    poe(fx, (np.sin(2 * np.pi * f * x) + 0.5 * np.sin(2 * np.pi * f * 2.7 * x)) * np.exp(-x * 25) * 0.12, k)
n = int(0.35 * SR); x = np.arange(n) / SR
poe(fx, bp(rng.standard_normal(n), 300, 1500) * np.sin(np.pi * x / 0.35) ** 2 * 0.25, 11.45)
# janta: colher no prato
for k in (28.3, 28.95):
    poe(fx, np.sin(2 * np.pi * 2600 * x) * np.exp(-x * 30) * 0.08, k)

# ônibus chegando: motor diesel subindo, freio a ar no fim
mot = np.zeros(N)
f0 = 38 + 10 * np.clip((t - 12.4) / 2, 0, 1)
fase = np.cumsum(f0) / SR
diesel = (np.sign(np.sin(2 * np.pi * fase)) * 0.5 + lp(rng.standard_normal(N), 200) * 2)
fx += lp(diesel, 400) * janela(12.4, 14.6, 0.1, 0.05) * np.clip((t - 12.0) / 2.0, 0, 1) * 0.22
n = int(0.9 * SR); x = np.arange(n) / SR
poe(fx, hp(rng.standard_normal(n), 2500) * np.exp(-x * 4) * 0.18, 13.9)
# dentro do ônibus: ronco, chacoalhar
dentro = janela(14.6, 17.6) + janela(23.4, 28.0) * 0.8
ron = lp(rng.standard_normal(N), 140) * 3 + np.sin(2 * np.pi * 46 * t) * 0.3
fx += dentro * (ron * 0.13 + bp(rng.standard_normal(N), 2000, 5000) * (np.sin(2 * np.pi * 3.1 * t) > 0.6) * 0.02)

# call center: falatório abafado, telefones, teclado
esc = janela(17.6, 23.4)
fala = np.zeros(N)
for v in range(6):
    f = 110 + v * 23; env = (lp(np.abs(rng.standard_normal(N)), 4) > 0.75).astype(float); env = lp(env, 8)
    fala += bp(np.sign(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 5 * t + v))), 300, 1800) * env
fx += esc * fala * 0.025
for k in np.arange(17.8, 23.3, 1.3):
    n = int(0.6 * SR); x = np.arange(n) / SR
    poe(fx, np.sin(2 * np.pi * 1400 * x) * np.sin(2 * np.pi * 20 * x) ** 2 * (x < 0.4) * 0.03, k + rng.random() * 0.4)
for k in np.arange(17.6, 22.0, 0.11):
    if rng.random() < 0.6:
        n = int(0.03 * SR); poe(fx, hp(rng.standard_normal(n), 3000) * np.exp(-np.arange(n) / SR * 200) * 0.05, k)
# grito do chefe: voz sintética distorcida (vogal "ê" estridente com vibrato raivoso)
g0 = 22.25; n = int(1.1 * SR); x = np.arange(n) / SR
f = 210 + 40 * np.sin(2 * np.pi * 7 * x) + 30 * (x < 0.15)
src = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) + 0.3 * rng.standard_normal(n)
gr = bp(src, 450, 650) * 1.6 + bp(src, 1900, 2500) * 1.0 + bp(src, 2800, 3400) * 0.6
gr = np.tanh(gr * 3) * np.minimum(1, x * 30) * np.minimum(1, (1.1 - x) * 6)
poe(fx, gr * 0.16, g0); poe(fx, reverb(np.concatenate([gr, np.zeros(SR)]), 0.8) * 0.12, g0)

# todo mundo encara: drone grave subindo + música some
enc = janela(26.2, 28.0, 0.8, 0.05)
fx += enc * (np.sin(2 * np.pi * (55 + 8 * (t - 26.2)) * t) * 0.18 + bp(rng.standard_normal(N), 900, 1200) * 0.05)

# cai na cama: baque no colchão + molas
n = int(0.5 * SR); x = np.arange(n) / SR
poe(fx, (lp(rng.standard_normal(n), 180) * 4 + np.sin(2 * np.pi * 60 * x)) * np.exp(-x * 9) * 0.3, 30.25)
poe(fx, np.sin(2 * np.pi * 520 * x) * np.sin(2 * np.pi * 9 * x) * np.exp(-x * 5) * 0.03, 30.3)

# olhos abrem: impacto grave
n = int(1.5 * SR); x = np.arange(n) / SR
poe(fx, (np.sin(2 * np.pi * (80 * np.exp(-x * 2) + 35) * x) * np.exp(-x * 2.5) + lp(rng.standard_normal(n), 300) * np.exp(-x * 12)) * 0.45, 35.35)

# ----------------------------------------------------------------- mix
voz = le(sys.argv[1]); mus = le(sys.argv[2])
VOZ0 = 1.2
v = np.zeros(N); i = int(VOZ0 * SR); v[i:] = voz[:N - i]
v = hp(v, 90)
# ducking: envelope da voz suavizado
envv = lp(np.abs(v), 6); envv = envv / (envv.max() + 1e-9)
duck = 1 - 0.55 * np.clip(envv * 4, 0, 1)
# música some nos momentos de tensão (encara / adormece) e volta no fim
mgain = np.ones(N) * duck
mgain *= 1 - 0.75 * janela(26.4, 28.0, 0.6, 0.1)
mgain *= 1 - 0.8 * janela(32.6, 35.3, 0.5, 0.05)
mgain *= np.clip(t / 1.0, 0, 1) * np.clip((DUR - t) / 0.6, 0, 1)
mix = v * 1.0 + mus * 0.55 * mgain + fx * 0.9
mix = np.tanh(mix * 1.1) / 1.1
mix /= np.abs(mix).max() / 0.95
st = np.stack([mix, mix], 1)
w = wave.open(sys.argv[3], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
print("ok", sys.argv[3])
