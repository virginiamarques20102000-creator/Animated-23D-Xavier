"""Mixagem final (30 s): narração com efeitos + trilha lo-fi (ps1b/musica.py, BPM 88) + efeitos sonoros por código.
Gera audio_final.wav e cena/dados.js (tempos das falas e envelope da voz para mexer a boca).
  BPM=88 SEED=7 python3 ../ps1b/musica.py trilha_lofi.wav 31 8.2 && python3 mix.py
"""
import json, wave, numpy as np

SR = 44100; DUR = 30.0; N = int(SR * DUR)
rng = np.random.default_rng(3)
T = json.load(open("tempos.json"))


def le(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    return x.reshape(-1, w.getnchannels()).mean(1) if w.getnchannels() > 1 else x


def fftconv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h)))); return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]


def lp(x, fc):
    k = int(SR / fc * 5) + 1; a = np.exp(-2 * np.pi * fc / SR); return fftconv(x, (1 - a) * a ** np.arange(k))


def hp(x, fc): return x - lp(x, fc)


def put(dst, x, t, g=1.0):
    i = int(t * SR); n = min(len(x), len(dst) - i)
    if n > 0: dst[i:i + n] += x[:n] * g


# ---------- voz ----------
voz = np.zeros(N)
for f in T:
    x = le(f"voz/{f['id']}_fx.wav")
    put(voz, x[int(f["arquivo_ini"] * SR):], f["ini"], 0.9 if f["id"] != "f1" else 0.75)

# ---------- trilha: abafada no rádio/estômago, aberta no resto, abaixando sob a voz ----------
m = le("trilha_lofi.wav")[:N]; m = np.pad(m, (0, N - len(m)))
abafada = lp(lp(m, 700), 700)
tt = np.arange(N) / SR
def janela(a, b, r=0.25): return np.clip(np.minimum((tt - a) / r, (b - tt) / r), 0, 1)
k_abaf = np.maximum(janela(-1, 8.3), janela(14.2, 19.8))
musica = m * (1 - k_abaf) + abafada * 1.6 * k_abaf
env = np.sqrt(np.convolve(voz ** 2, np.ones(2205) / 2205, "same"))
duck = 1 - 0.5 * np.clip(env / 0.05, 0, 1)
duck = np.convolve(duck, np.ones(4410) / 4410, "same")
musica *= duck * 0.32

# ---------- efeitos sonoros ----------
sfx = np.zeros(N)
def tom(f0, f1, d, forma=np.sin):
    n = int(d * SR); f = np.linspace(f0, f1, n); return forma(2 * np.pi * np.cumsum(f) / SR)
def env_ad(n, a=0.005, r=0.1):
    x = np.arange(n) / SR; return np.clip(x / a, 0, 1) * np.exp(-x / r)
# mascando (estalinhos molhados) durante o rádio
for t0 in np.arange(2.2, 5.6, 0.36):
    n = int(0.05 * SR); put(sfx, hp(rng.standard_normal(n), 1500) * env_ad(n, 0.002, 0.012), t0, 0.12)
# bola enchendo (assobio subindo) e "plop" + GLUP
put(sfx, tom(300, 900, 2.1) * np.linspace(0, 0.05, int(2.1 * SR)), 3.75)
n = int(0.08 * SR); put(sfx, hp(rng.standard_normal(n), 600) * env_ad(n, 0.001, 0.02), 5.88, 0.5)
n = int(0.32 * SR); put(sfx, tom(220, 70, 0.32) * env_ad(n, 0.01, 0.12) + lp(rng.standard_normal(n), 400) * env_ad(n, 0.01, 0.06) * 0.6, 6.02, 0.75)
# carimbo "MITO!" (pancada grave)
n = int(0.4 * SR); put(sfx, tom(90, 40, 0.4) * env_ad(n, 0.002, 0.12) + lp(rng.standard_normal(n), 900) * env_ad(n, 0.001, 0.04), 13.42, 0.8)
# entrada no estômago: "slurp" + gorgolejos
n = int(0.6 * SR); put(sfx, lp(rng.standard_normal(n), 500) * np.hanning(n) * 0.6 + tom(500, 120, 0.6) * np.hanning(n) * 0.2, 14.1, 0.7)
for t0 in np.arange(14.6, 19.6, 0.23):
    d = 0.12 + rng.random() * 0.1; n = int(d * SR); f = 90 + rng.random() * 160
    put(sfx, tom(f, f * 1.9, d) * np.hanning(n), t0 + rng.random() * 0.1, 0.18)
# passagem de tempo (vento/whoosh)
n = int(1.0 * SR); put(sfx, hp(lp(rng.standard_normal(n), 3000), 300) * np.hanning(n), 19.8, 0.35)
# correndo até o banheiro, porta batendo, banheiro tremendo, descarga, porta rangendo
for t0 in np.arange(20.9, 22.3, 0.19):
    n = int(0.06 * SR); put(sfx, lp(rng.standard_normal(n), 1200) * env_ad(n, 0.002, 0.02), t0, 0.35)
n = int(0.35 * SR); put(sfx, lp(rng.standard_normal(n), 600) * env_ad(n, 0.001, 0.08) + tom(110, 60, 0.35) * env_ad(n, 0.001, 0.1), 22.35, 0.9)
for t0 in np.arange(22.6, 23.5, 0.11):
    n = int(0.07 * SR); put(sfx, lp(rng.standard_normal(n), 300) * env_ad(n, 0.003, 0.03), t0, 0.35)
n = int(1.3 * SR); fl = hp(lp(rng.standard_normal(n), 2500), 200) * np.concatenate([np.linspace(0, 1, n // 4), np.exp(-np.arange(n - n // 4) / SR * 2.5)])
put(sfx, fl, 23.55, 0.45)
n = int(0.5 * SR); put(sfx, np.sin(2 * np.pi * np.cumsum(420 + 80 * np.sin(np.arange(n) / SR * 40)) / SR) * np.hanning(n) * 0.12, 24.0, 0.6)
# caixa de chiclete chacoalhando
for t0 in np.arange(26.3, 27.6, 0.09):
    n = int(0.03 * SR); put(sfx, hp(rng.standard_normal(n), 2500) * env_ad(n, 0.001, 0.01), t0, 0.25)
# bola gigante enchendo e POW no fim
put(sfx, tom(200, 700, 1.6) * np.linspace(0, 0.07, int(1.6 * SR)), 27.7)
n = int(0.6 * SR); put(sfx, (lp(rng.standard_normal(n), 2500) + tom(160, 50, 0.6) * 0.8) * env_ad(n, 0.001, 0.1), 29.32, 1.0)

mix = voz + musica + sfx
fo = int(0.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix / np.abs(mix).max() * 0.95
with wave.open("audio_final.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())

# envelope da voz a 30 fps (boca) -> dados.js
fps = 30; e = np.array([np.sqrt((voz[int(i * SR / fps):int((i + 1) * SR / fps)] ** 2).mean()) for i in range(int(DUR * fps))])
e = np.clip(e / (np.percentile(e[e > 0.01], 90) + 1e-9), 0, 1)
falas = {f["id"]: [f["ini"], f["fim"]] for f in T}
open("cena/dados.js", "w").write(f"export const ENV = {json.dumps([round(v, 2) for v in e])};\nexport const FALAS = {json.dumps(falas)};\n")
print("ok")
