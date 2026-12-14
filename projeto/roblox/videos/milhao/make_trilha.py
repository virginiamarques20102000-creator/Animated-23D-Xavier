"""Suspense score for milhao, made by code (no licence needed), on the ORIGINAL 82 s timeline
(cut60.py cuts it together with the picture).   python3 videos/milhao/make_trilha.py
Dark D-minor drone + trailer string ostinato + ticking clock + heartbeat sub; in the three
"who is out / who wins" holds it drops to drone + clock + a rising tone, then an impact hit on
the reveal. After the winner it turns to D major."""
import json, os
import numpy as np, soundfile as sf

SR = 44100
LEN = 82.0
HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "audio", "words.json"), encoding="utf-8"))
w = lambda i: W[i]["start"]
SUS = [(w(57), w(60)), (w(99), w(104)), (w(153), w(159))]   # hold -> reveal
WIN = w(159)
N = int(LEN * SR)
t = np.arange(N) / SR
out = np.zeros((N, 2))
rng = np.random.default_rng(7)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def saw(f, tt, harm=12, detune=0.0):
    y = np.zeros_like(tt)
    for k in range(1, harm + 1):
        y += np.sin(2 * np.pi * f * (1 + detune) * k * tt) / k * (0.85 ** k)
    return y


def env_ad(n, a, d):
    e = np.ones(n)
    na, nd = int(a * SR), int(d * SR)
    e[:na] = np.linspace(0, 1, na) if na else 1
    tail = np.exp(-np.arange(n - na) / max(1, nd))
    e[na:] = tail
    return e


def add(start, y, gain=1.0, pan=0.0):
    i = int(start * SR)
    if i >= N:
        return
    y = y[: N - i]
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    out[i:i + len(y), 0] += y * gain * l
    out[i:i + len(y), 1] += y * gain * r


def in_sus(tt):
    m = np.zeros_like(tt, dtype=bool)
    for a, b in SUS:
        m |= (tt >= a) & (tt < b)
    return m


def bandnoise(n, lo, hi):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)


major = t >= WIN

# 1. drone: D1/D2 + A2, slow swell; brighter (F# third) after the win
lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)
drone = 0.5 * saw(hz(38), t, 8) + 0.35 * saw(hz(45), t, 6, 0.003) + 0.25 * np.sin(2 * np.pi * hz(26) * t)
out[:, 0] += drone * lfo * 0.16
out[:, 1] += drone * lfo * 0.16

# 2. string ostinato (16ths at 120 bpm), D minor; muted in the holds
BPM = 120.0
step = 60 / BPM / 4
pat_min = [62, 62, 65, 62, 69, 62, 65, 70, 62, 62, 65, 62, 69, 67, 65, 64]
pat_maj = [62, 66, 69, 74, 62, 66, 69, 74, 64, 67, 71, 76, 66, 69, 74, 78]
n_note = int(step * SR)
tt = np.arange(n_note) / SR
k = 0
s = 0.0
while s < LEN:
    if not any(a - 0.05 <= s < b for a, b in SUS):
        maj = s >= WIN
        m = (pat_maj if maj else pat_min)[k % 16]
        y = saw(hz(m - 12), tt, 10, 0.002) * env_ad(n_note, 0.004, 0.06)
        ramp = min(1.0, 0.55 + s / 60)               # builds over the video
        add(s, y, 0.11 * ramp, pan=-0.3 if k % 2 else 0.3)
    s += step
    k += 1

# 3. ticking clock (8ths), louder in the holds
click = bandnoise(int(0.02 * SR), 2500, 9000) * env_ad(int(0.02 * SR), 0.0005, 0.004)
s = 0.0
k = 0
while s < LEN:
    g = 0.22 if any(a <= s < b for a, b in SUS) else 0.07
    if s < WIN:
        add(s, click, g * (1.0 if k % 2 == 0 else 0.6), pan=0.4 if k % 2 else -0.4)
    s += 60 / BPM / 2
    k += 1

# 4. heartbeat sub (lub-dub), every beat in the holds, every 2 beats elsewhere (before the win)
def thump(f0=55, dur=0.22):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    f = f0 * (1 + 1.5 * np.exp(-tt * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.002, 0.07)


hb = thump()
s = 0.0
while s < WIN:
    hold = any(a <= s < b for a, b in SUS)
    add(s, hb, 0.55 if hold else 0.3)
    add(s + 0.18, hb, 0.4 if hold else 0.2)
    s += (60 / BPM) * (1 if hold else 2)

# 5. rising tension tone + noise riser in each hold, impact on the reveal
def impact():
    n = int(2.5 * SR)
    tt = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(40 * (1 + 2 * np.exp(-tt * 12))) / SR) * np.exp(-tt * 2.2)
    crash = bandnoise(n, 200, 8000) * np.exp(-tt * 3.5) * 0.5
    return boom + crash


for a, b in SUS:
    n = int((b - a) * SR)
    tt = np.arange(n) / SR
    f = hz(74) * 2 ** (tt / (b - a) * 0.75)            # climbs most of a fifth
    tone = (np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.006) / SR))
    tone *= np.linspace(0.1, 1.0, n) ** 1.5 * (0.8 + 0.2 * np.sin(2 * np.pi * 7 * tt))
    add(a, tone, 0.07)
    rs = bandnoise(n, 800, 7000) * np.linspace(0, 1, n) ** 3
    add(a, rs, 0.12)
    add(b - 0.01, impact(), 0.6)

# 6. after the win: bright pad chords + kick on every beat
pad_n = int((LEN - WIN) * SR)
tt = np.arange(pad_n) / SR
pad = sum(saw(hz(m), tt, 6, d) for m, d in ((62, 0), (66, 0.004), (69, -0.003), (74, 0.002)))
pad *= np.minimum(1, tt / 0.3)
add(WIN, pad, 0.05)
s = WIN
while s < LEN:
    add(s, thump(60, 0.25), 0.45)
    s += 60 / BPM

# master: gentle fade in/out, normalise
fi = np.minimum(1, t / 0.4)
fo = np.clip((LEN - t) / 1.5, 0, 1)
out *= (fi * fo)[:, None]
out /= np.abs(out).max() / 0.7
sf.write(os.path.join(HERE, "trilha.wav"), out.astype(np.float32), SR)
print("wrote trilha.wav", LEN, "s")
