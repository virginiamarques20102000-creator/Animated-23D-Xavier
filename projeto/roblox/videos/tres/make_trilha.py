"""Score for tres, made by code (no licence): bouncy C-major marimba + pizzicato bass + tick-tock clock with an
accent every 3 s; at 'Mas hoje' it drops to a lone slowing clock + low drone that swells into a riser; after the
duck lands a happy fanfare.   python3 videos/tres/make_trilha.py"""
import json, os
import numpy as np, soundfile as sf
SR = 44100; LEN = 59.0
HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "audio", "words.json"), encoding="utf-8"))
w = lambda i: W[i]["start"]
QUIET, RISE, LAND, HAPPY = w(79) - 0.1, w(108), w(120) - 1.0, w(120) - 0.15
N = int(LEN * SR); t = np.arange(N) / SR
out = np.zeros((N, 2)); rng = np.random.default_rng(3)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)

def add(s, y, g=1.0, pan=0.0):
    i = int(s * SR)
    if i >= N or i < 0: return
    y = y[:N - i]
    out[i:i + len(y), 0] += y * g * np.sqrt(0.5 * (1 - pan)); out[i:i + len(y), 1] += y * g * np.sqrt(0.5 * (1 + pan))

def marimba(m, d=0.45):
    tt = np.arange(int(d * SR)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 40)) * np.exp(-tt * 9)

def pizz(m, d=0.3):
    tt = np.arange(int(d * SR)) / SR; f = hz(m)
    y = sum(np.sin(2 * np.pi * f * k * tt) / k for k in range(1, 6))
    return y * np.exp(-tt * 12) * np.minimum(1, tt * 400)

def tick(hi=True):
    tt = np.arange(int(0.05 * SR)) / SR
    return np.sin(2 * np.pi * (2400 if hi else 1700) * tt) * np.exp(-tt * 140)

def hit():
    n = int(0.6 * SR); x = rng.standard_normal(n); x = np.convolve(x, np.ones(6) / 6, "same")
    return x * np.exp(-np.arange(n) / SR * 7) * 0.5

BPM = 120.0; beat = 60 / BPM
mel = [72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84, 83, 79, 74, 71]
bass = [48, 55, 52, 55, 50, 57, 53, 57, 48, 55, 52, 55, 43, 50, 47, 50]
k = 0; s = 0.0
while s < QUIET:
    add(s, tick(k % 2 == 0), 0.35, -0.3)
    add(s, pizz(bass[(k) % 16] - 12), 0.45)
    if k % 2 == 0 or rng.random() < 0.4:
        add(s, marimba(mel[k % 16]), 0.32, 0.25)
    if k % 6 == 0:                      # every 3 s an accent
        add(s, hit(), 0.6, 0.0); add(s, marimba(mel[k % 16] + 12, 0.6), 0.2, -0.2)
    s += beat / 1 if s < 2 else beat / 2 * 1.0; k += 1
# the silence: lone clock that slows down, low drone
s = QUIET; gap = 0.5
while s < LAND - 0.2:
    add(s, tick(int(s * 2) % 2 == 0), 0.45); s += gap; gap = min(1.0, gap * 1.04)
m = (t >= QUIET) & (t < LAND)
drone = (np.sin(2 * np.pi * hz(36) * t) + 0.5 * np.sin(2 * np.pi * hz(43) * t * 1.002)) * 0.12
sw = np.clip((t - QUIET) / (LAND - QUIET), 0, 1) ** 1.5
out[:, 0] += drone * m * (0.4 + 1.2 * sw); out[:, 1] += drone * m * (0.4 + 1.2 * sw)
mr = (t >= RISE) & (t < LAND)
ph = 2 * np.pi * np.cumsum(hz(48) * 2 ** (3 * np.clip((t - RISE) / (LAND - RISE), 0, 1))) / SR
riser = np.sin(ph) * 0.12 * np.clip((t - RISE) / (LAND - RISE), 0, 1) ** 2
out[:, 0] += riser * mr; out[:, 1] += riser * mr
# fanfare
fan = [(0, 72), (0.18, 76), (0.36, 79), (0.54, 84), (1.0, 84), (1.2, 83), (1.4, 84), (1.8, 88)]
for dt, n in fan:
    add(HAPPY + dt, marimba(n, 0.7), 0.4); add(HAPPY + dt, marimba(n - 12, 0.7), 0.25)
s = HAPPY + 2.2; k = 0
while s < LEN - 0.5:
    add(s, pizz(bass[k % 16] - 12), 0.4); add(s, marimba(mel[k % 16], 0.5), 0.3, 0.2)
    if k % 2 == 0: add(s, tick(True), 0.2)
    s += beat / 2; k += 1
fade = np.clip((LEN - t) / 1.5, 0, 1); out *= fade[:, None]
out /= np.abs(out).max() + 1e-9; out *= 0.8
sf.write(os.path.join(HERE, "trilha.wav"), out, SR)
print("trilha", LEN, QUIET, LAND)
