"""Efeitos da amostra (estrela caindo, plim, bolinha rolando, boing) + mixagem com a música.
Uso: python3 estrela_sfx.py <musica.wav> <dados.json> <saida.wav>"""
import sys, json, subprocess, numpy as np
SR = 48000
song = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(float) / 32768
d = json.load(open(sys.argv[2])); D = d["dur"]; N = int(D * SR); t = np.arange(N) / SR
fx = np.zeros(N); rng = np.random.default_rng(1)
def put(sig, t0, amp=1.0):
    i = int(t0 * SR); e = min(N, i + len(sig)); fx[i:e] += amp * sig[: e - i]
def tt(d): return np.arange(int(d * SR)) / SR
# assobio descendo da estrela (0.5–2.1 s)
x = tt(1.6); f = 2400 * np.exp(-x * 0.9); put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x * 4) * (1 - x / 1.6) * 0.12, 0.5)
# plim! (sininho) no pouso
for k, fr in enumerate([1568, 2093, 2637]): x = tt(1.4); put(np.sin(2 * np.pi * fr * x) * np.exp(-x * 4) * 0.12, 2.1 + k * 0.07)
# bolinha rolando (ronco grave) e boing ao desenrolar
x = tt(1.8); put(np.convolve(rng.standard_normal(len(x)), np.ones(400) / 400, "same") * 3 * np.sin(np.pi * x / 1.8), 0.9, 0.5)
x = tt(0.5); f = 180 + 220 * np.exp(-x * 6) * np.abs(np.sin(x * 40)); put(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 5) * 0.25, 2.9)
s = np.pad(song, (0, max(0, N - len(song))))[:N]
s *= np.clip((D - t) / 1.2, 0, 1)  # fade no fim
mix = s + fx; mix /= max(1, np.abs(mix).max() / 0.95)
import wave; w = wave.open(sys.argv[3], "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close(); print("ok")
