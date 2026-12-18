"""Trilha infantil + efeitos (POFs, vento, passarinhos) feitos por código, mixados com as vozes."""
import numpy as np, wave, sys
SR = 48000
def readwav(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
    a = np.frombuffer(w.readframes(n), np.int16).astype(np.float32) / 32768
    if ch == 2: a = a.reshape(-1, 2).mean(1)
    if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
    return a
voice = readwav("out/bolota/voice.wav")
D = max(len(voice) / SR + 2.0, 54.5); N = int(D * SR); t = np.arange(N) / SR
mus = np.zeros(N); sfx = np.zeros(N)
def note(f, t0, d, amp, kind="pluck"):
    i0 = int(t0 * SR); n = int(d * SR); tt = np.arange(n) / SR
    if kind == "pluck": env = np.exp(-tt * 5) * np.minimum(1, tt * 200)
    else: env = np.minimum(1, tt * 6) * np.minimum(1, (d - tt) * 4)
    s = np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) + 0.1 * np.sin(6 * np.pi * f * tt)
    e = min(N, i0 + n); mus[i0:e] += (amp * env * s)[: e - i0]
m = lambda k: 440 * 2 ** ((k - 69) / 12)
# progressão I-vi-IV-V em Dó, tempo 100 bpm, glockenspiel + pad + baixo
B = 60 / 100; chords = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]
mel = [72, 76, 79, 76, 74, 72, 74, 76, 77, 76, 74, 72, 71, 72, 74, 79]
beat = 0; tt0 = 0.0
while tt0 < D - 1:
    c = chords[(beat // 4) % 4]
    if beat % 4 == 0:
        for k in c: note(m(k), tt0, 4 * B, 0.035, "pad")
        note(m(c[0] - 24), tt0, 2 * B, 0.08)
    if beat % 4 == 2: note(m(c[0] - 24 + 7), tt0, 2 * B, 0.06)
    calm = 27.7 < tt0 < 33.4
    if not calm:
        note(m(mel[beat % 16]), tt0, B, 0.05)
        if beat % 2: note(m(mel[(beat * 3) % 16] + 12), tt0 + B / 2, B / 2, 0.025)
    beat += 1; tt0 += B
# ducking sob a voz
envv = np.convolve(np.abs(voice), np.ones(4800) / 4800, "same"); envv = np.pad(envv, (0, max(0, N - len(envv))))[:N]
mus *= 1 - 0.55 * np.clip(envv * 12, 0, 1)
# fade in/out
mus *= np.minimum(1, t / 1.5) * np.clip((D - t) / 3.0, 0, 1)
rng = np.random.default_rng(3)
# POF x3
for p in [28.55, 28.95, 29.35]:
    i0 = int(p * SR); n = int(0.25 * SR); tt = np.arange(n) / SR
    s = rng.standard_normal(n) * np.exp(-tt * 40) * 0.6 + np.sin(2 * np.pi * 90 * tt) * np.exp(-tt * 25) * 0.5
    sfx[i0:i0 + n] += s
# desinflando (assobio descendo) depois dos POFs
i0 = int(29.6 * SR); n = int(1.2 * SR); tt = np.arange(n) / SR
f = 900 * np.exp(-tt * 1.5); ph = 2 * np.pi * np.cumsum(f) / SR
sfx[i0:i0 + n] += 0.07 * np.sin(ph) * np.minimum(1, tt * 10) * (1 - tt / 1.2)
# rangido do cesto subindo
for k in range(4):
    i0 = int((24.6 + k * 0.7) * SR); n = int(0.18 * SR); tt = np.arange(n) / SR
    sfx[i0:i0 + n] += 0.05 * np.sign(np.sin(2 * np.pi * (180 + 40 * k) * tt)) * np.sin(np.pi * tt / 0.18)
# passarinhos no quintal e brisa no morro
for k in range(10):
    tb = 17.5 + k * 1.1 + rng.uniform(0, 0.4)
    if 27.5 < tb < 30: continue
    i0 = int(tb * SR); n = int(0.12 * SR); tt = np.arange(n) / SR
    sfx[i0:i0 + n] += 0.03 * np.sin(2 * np.pi * (3000 + 1500 * np.sin(tt * 60)) * tt) * np.sin(np.pi * tt / 0.12)
wind = np.convolve(rng.standard_normal(N), np.ones(200) / 200, "same") * 0.25
sfx += wind * np.clip((t - 35.7) / 2, 0, 1) * 0.5
v = np.pad(voice, (0, N - len(voice)))[:N]
mix = v * 1.0 + mus + sfx * 0.8
mix /= max(1.0, np.abs(mix).max() / 0.95)
out = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
w = wave.open("out/bolota/mix.wav", "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes()); w.close()
print("mix", D)
