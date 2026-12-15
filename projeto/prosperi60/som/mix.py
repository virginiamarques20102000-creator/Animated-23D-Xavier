# Trilha e efeitos feitos por código + mixagem com a narração do ElevenLabs (~65 s)
import json, numpy as np, wave, subprocess
SR = 44100; DUR = json.load(open("tempos.json"))["dur"]; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(11)
def env(a, b, fa=0.3, fb=0.3): return np.clip((t - a) / fa, 0, 1) * np.clip((b - t) / fb, 0, 1)
def lpf(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def hpf(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fc / np.maximum(f, 1)) ** 4); return np.fft.irfft(X, len(x))
def saw(f): return 2 * ((t * f) % 1) - 1
mus = np.zeros(N); fx = np.zeros(N)
def por(dest, s0, y, amp=1.0):
    s = int(s0 * SR); e = min(N, s + len(y))
    if e > s: dest[s:e] += y[:e - s] * amp

# --- pads (frígio em ré: D, Eb, F, G, A, Bb, C) ---
acordes = [(0, 10.4, [73.4, 110, 146.8, 155.6]), (10.4, 14.6, [61.7, 92.5, 123.5, 155.6]), (14.6, 21.95, [146.8, 220, 293.7]),
           (21.95, 32.7, [65.4, 98, 116.5, 155.6]), (32.7, 39.55, [73.4, 110, 146.8, 185]), (39.55, 41.8, [58.3, 87.3, 116.5, 146.8]),
           (41.8, 49.95, [73.4, 110, 146.8, 174.6]), (49.95, 57.75, [73.4, 110, 146.8, 185, 220]), (57.75, DUR, [73.4, 110, 146.8, 185, 220, 293.7])]
for a, b, fs in acordes:
    x = sum(saw(f * (1 + 0.002 * k)) + saw(f * (1 - 0.002 * k)) for k, f in enumerate(fs))
    fc = 700 if a < 49 else 1400
    if a == 14.6: fc = 2200
    mus += lpf(x, fc) * env(a - 0.15, b + 0.25, 0.5, 0.4) * (0.03 if a == 14.6 else 0.045)

# --- percussão (dum / tek de um tambor de mão) ---
def dum(t0, amp=0.5, f0=68, dec=0.22):
    L = int(0.7 * SR); tt = np.arange(L) / SR
    por(mus, t0, np.sin(2 * np.pi * f0 * tt * (1 + 0.5 * np.exp(-tt * 30))) * np.exp(-tt / dec) * amp)
def tek(t0, amp=0.25):
    L = int(0.08 * SR); por(mus, t0, hpf(rng.standard_normal(L), 1800) * np.exp(-np.arange(L) / (SR * 0.012)) * amp)
def ritmo(a, b, bpm=104, amp=1.0):
    p = 60 / bpm
    for k in np.arange(a, b, p * 4):
        dum(k, 0.45 * amp); tek(k + p, 0.2 * amp); tek(k + p * 1.5, 0.14 * amp); dum(k + p * 2, 0.35 * amp); tek(k + p * 3, 0.2 * amp); tek(k + p * 3.5, 0.12 * amp)
ritmo(0.3, 10.2); ritmo(10.4, 14.4, 132, 1.2); ritmo(41.9, 47.0, 96, 0.8); ritmo(49.95, 57.6, 100, 0.7); ritmo(59.65, DUR - 0.8, 112, 1.1)
for k in [10.4, 14.55, 32.7, 39.55, 59.65]: dum(k, 0.9, 40, 0.9)

# --- corda dedilhada (Karplus-Strong) com melodia frígia ---
def corda(t0, f, dur=0.9, amp=0.18):
    L = int(dur * SR); P = int(SR / f); buf = rng.uniform(-1, 1, P); y = np.zeros(L)
    for i in range(L): y[i] = buf[i % P]; buf[i % P] = 0.5 * (buf[i % P] + buf[(i + 1) % P]) * 0.996
    por(mus, t0, y * amp)
ESC = [293.7, 311.1, 349.2, 392, 440, 466.2, 523.3, 587.3]
mel = [0, 1, 3, 2, 1, 0, 4, 3, 1, 0, 1, 3, 4, 5, 4, 3]
for i, k in enumerate(np.arange(0.6, 10.2, 0.577)): corda(k, ESC[mel[i % len(mel)]])
mel2 = [4, 3, 1, 0, 1, 3, 4, 6, 7, 6, 4, 3]
for i, k in enumerate(np.arange(59.9, DUR - 1.0, 0.536)): corda(k, ESC[mel2[i % len(mel2)]] * (1 if i % 8 < 6 else 0.5), amp=0.16)
for i, k in enumerate(np.arange(50.2, 57.4, 1.2)): corda(k, ESC[[4, 2, 0, 4, 6, 4][i % 6]], 1.4, 0.12)

# --- efeitos ---
def ruido(a, b, fc, amp, forma=None, alto=None):
    s, e = int(a * SR), int(b * SR); n = lpf(rng.standard_normal(e - s), fc)
    if alto: n = hpf(n, alto)
    u = np.linspace(0, 1, e - s); w = np.sin(np.pi * u) ** 2 if forma is None else forma(u)
    fx[s:e] += n * w * amp
# vento leve de fundo e a tempestade (rugido crescente que corta seco)
ruido(0, DUR, 600, 0.04, lambda u: np.ones_like(u), 120)
ruido(10.4, 14.62, 1800, 0.55, lambda u: np.clip(u * 1.6, 0, 1) ** 2 * np.clip((1 - u) * 60, 0, 1), 150)
ruido(10.4, 14.62, 220, 0.5, lambda u: np.clip(u * 1.4, 0, 1) * np.clip((1 - u) * 60, 0, 1))
ruido(14.6, 21.9, 3000, 0.03, lambda u: np.ones_like(u), 1500)  # silêncio do deserto
# passos na areia (corrida, caminhada da noite)
def passos(a, b, p, amp):
    for k in np.arange(a, b, p):
        L = int(0.12 * SR); por(fx, k, lpf(rng.standard_normal(L), 1400) * np.exp(-np.arange(L) / (SR * 0.035)) * amp)
passos(5.9, 8.0, 0.33, 0.35); passos(43.4, 47.0, 0.55, 0.3); passos(24.95, 27.4, 0.6, 0.2)
# gole e engasgo
ruido(22.3, 23.6, 500, 0.15); ruido(23.95, 24.25, 1500, 0.25)
# morcegos: guinchos agudos e bater de asas
for k in np.arange(27.5, 30.5, 0.21):
    L = int(0.05 * SR); f = 5200 + rng.random() * 2500; por(fx, k + rng.random() * 0.1, np.sin(2 * np.pi * f * np.arange(L) / SR * (1 + np.arange(L) / L * 0.3)) * np.hanning(L) * 0.04)
for k in np.arange(27.5, 28.85, 0.07): ruido(k, k + 0.05, 900, 0.1)
# mordida
ruido(30.95, 31.1, 2500, 0.4)
# avião: motor com doppler passando por cima e indo embora
def motor(a, b, f0, f1, amp, forma):
    s, e = int(a * SR), int(b * SR); u = np.linspace(0, 1, e - s); f = f0 + (f1 - f0) * u
    fase = 2 * np.pi * np.cumsum(f) / SR; y = np.sign(np.sin(fase)) * 0.5 + np.sin(fase * 2) * 0.5
    y = lpf(y, 1200) + lpf(rng.standard_normal(e - s), 800) * 0.6
    fx[s:e] += y * forma(u) * amp
motor(32.5, 35.2, 118, 92, 0.32, lambda u: np.exp(-((u - 0.45) / 0.22) ** 2))
motor(37.8, 39.6, 88, 84, 0.08, lambda u: (1 - u) ** 2)
# fogueira estalando e grito abafado do vento
for k in np.arange(34.6, 37.9, 0.05):
    if rng.random() < 0.5: L = int(0.012 * SR); por(fx, k, hpf(rng.standard_normal(L), 2000) * np.hanning(L) * 0.25 * rng.random())
ruido(34.6, 37.9, 300, 0.12, lambda u: np.ones_like(u))
# passagens de tempo (nove dias)
for k in np.arange(47.0, 49.9, 0.62): ruido(k, k + 0.5, 2500, 0.18, None, 300)
# cabras
for k in [50.5, 51.6]:
    L = int(0.45 * SR); tt = np.arange(L) / SR; f = 520 * (1 + 0.04 * np.sin(2 * np.pi * 22 * tt))
    y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.hanning(L); por(fx, k, lpf(y, 1600) * 0.06)
# respiração cansada
for k in np.arange(17.9, 20.5, 0.8): ruido(k, k + 0.45, 1400, 0.06, None, 300)
# acorde final que abre
for f in [146.8, 220, 293.7, 370, 440]: mus += np.sin(2 * np.pi * f * t) * env(59.65, DUR, 1.2, 0.8) * 0.03

voz = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", "voz.wav", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout, np.float32).astype(float)
voz = np.pad(voz, (0, max(0, N - len(voz))))[:N]
ve = np.convolve(np.abs(voz), np.ones(2205) / 2205, "same"); duck = 1 - 0.45 * np.clip(ve / 0.05, 0, 1); duck = np.convolve(duck, np.ones(4410) / 4410, "same")
mix = voz * 1.0 + mus * duck * 0.9 + fx * duck * 0.8
mix *= np.clip((DUR - t) / 0.6, 0, 1)
mix /= np.max(np.abs(mix)) * 1.12
w = wave.open("mix.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "mix.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "mix_norm.wav"], check=True)
print("ok", DUR)
