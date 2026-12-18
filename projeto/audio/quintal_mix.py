"""Mixa o teste da abertura: falas nos seus horários, música a partir do "Imagina!", efeitos e passarinhos.
Uso: python3 quintal_mix.py <dados.json> <musica.wav> <saida.wav>"""
import sys, json, subprocess, wave, numpy as np
SR = 48000
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(float) / 32768
d = json.load(open(sys.argv[1])); D = d["dur"]; N = int(D * SR); t = np.arange(N) / SR
FALA_T = [2.7, 5.4, 8.0, 11.6, 14.4, 16.4, 18.2, 21.8]; SONG0 = 22.6
vo = np.zeros(N); fx = np.zeros(N); rng = np.random.default_rng(2)
def put(buf, sig, t0, amp=1.0):
    i = int(t0 * SR); e = min(N, i + len(sig))
    if e > i: buf[i:e] += amp * sig[: e - i]
tt = lambda d: np.arange(int(d * SR)) / SR
for i, t0 in enumerate(FALA_T): put(vo, load(f"out/quintal/vozes/{i:02d}.wav"), t0, 1.0)
song = load(sys.argv[2]); song = song[: int((D - SONG0) * SR)]
song *= np.clip((len(song) / SR - np.arange(len(song)) / SR) / 1.5, 0, 1)
mus = np.zeros(N); put(mus, song, SONG0, 0.85)
def creak(t0):  # rangido de portinha
    x = tt(0.45); f = 300 + 120 * np.sin(x * 18); put(fx, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.04 * np.sin(np.pi * x / 0.45) * (0.6 + 0.4 * rng.random(len(x))), t0)
creak(0.9); creak(3.9)
def squeak(t0, f0=1400):  # galocha chiando
    x = tt(0.12); put(fx, np.sin(2 * np.pi * (f0 + 900 * x / 0.12) * x) * np.sin(np.pi * x / 0.12) * 0.08, t0)
for k in range(10): squeak(9.0 + k * 0.24, 1300 + (k % 2) * 300)
squeak(5.1, 1100); squeak(5.2, 1500)
def step(t0):  # passinho
    x = tt(0.07); put(fx, rng.standard_normal(len(x)) * np.exp(-x * 60) * 0.08, t0)
for k in range(10): step(8.6 + k * 0.24)
x = tt(0.9); put(fx, np.convolve(rng.standard_normal(len(x)), np.ones(300) / 300, "same") * 6 * np.sin(np.pi * x / 0.9), 6.9, 0.25)  # chão tremendo
x = tt(0.25); put(fx, np.sin(2 * np.pi * (500 - 1400 * x) * x) * np.exp(-x * 12) * 0.25, 7.3)  # pof da terra
x = tt(1.1); put(fx, np.convolve(rng.standard_normal(len(x)), np.ones(400) / 400, "same") * 3 * np.sin(np.pi * x / 1.1), 10.2, 0.4)  # rolando
x = tt(0.5); f = 180 + 220 * np.exp(-x * 6) * np.abs(np.sin(x * 40)); put(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 5) * 0.22, 11.3)  # boing
for k, fr in enumerate([1047, 1319, 1568, 2093, 2637]): x = tt(1.2); put(fx, np.sin(2 * np.pi * fr * x) * np.exp(-x * 3.5) * 0.07, 21.8 + k * 0.06)  # brilho mágico
for k in range(9):  # passarinhos de manhã
    tb = 0.3 + k * 2.3 + rng.uniform(0, 0.8)
    if tb > 21: break
    x = tt(0.14); put(fx, 0.025 * np.sin(2 * np.pi * (3200 + 1500 * np.sin(x * 70)) * x) * np.sin(np.pi * x / 0.14), tb)
mix = vo * 1.0 + mus + fx * 0.9
mix *= np.clip((D - t) / 1.0, 0, 1)
mix /= max(1.0, np.abs(mix).max() / 0.95)
w = wave.open(sys.argv[3], "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close(); print("ok")
