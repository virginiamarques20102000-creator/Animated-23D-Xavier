"""Mixa a história completa: falas, as três músicas, trilhas do navio e da ilha, efeitos sonoros.
Uso: python3 historia_mix.py <dados_historia.json> <vozes> <trilha_navio.wav> <trilha_ilha.wav> <saida.wav>"""
import sys, json, subprocess, wave, numpy as np
SR = 48000
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(float) / 32768
d = json.load(open(sys.argv[1])); voz = sys.argv[2]; T = d["T"]; Dur = d["dur"]; N = int(Dur * SR) + SR
vo = np.zeros(N); fx = np.zeros(N); mus = np.zeros(N); rng = np.random.default_rng(3)
def put(buf, sig, t0, amp=1.0):
    i = int(t0 * SR); e = min(N, i + len(sig))
    if e > i: buf[i:e] += amp * sig[: e - i]
tt = lambda x: np.arange(int(x * SR)) / SR
def fade(sig, a, b):
    n = len(sig); e = np.ones(n); ia, ib = int(a * SR), int(b * SR)
    if ia: e[:ia] = np.linspace(0, 1, ia)
    if ib: e[-ib:] *= np.linspace(1, 0, ib)
    return sig * e
for i, f in enumerate(d["falas"]): put(vo, load(f"{voz}/{i:02d}.wav"), f["t0"])
# músicas cantadas
for k, m in d["musicas"].items():
    s = load(m["arquivo"])[: int(m["dur"] * SR)]
    put(mus, fade(s, 0.02, 1.6 if k != "fim" else 2.5), m["t0"], 0.9)
# trilhas instrumentais por baixo das cenas (bem baixinho para as falas aparecerem)
def bed(path, a, b, amp):
    s = load(path); n = int((b - a) * SR)
    while len(s) < n: s = np.concatenate([s, s])
    put(mus, fade(s[:n], 1.2, 1.5), a, amp)
SWAP = T["viagem"] + 1.15
bed(sys.argv[3], T["navio0"] - 0.6, SWAP, 0.32)
bed(sys.argv[4], SWAP, T["volta"] + 0.5, 0.3)
bed(sys.argv[4], T["casa0"] - 0.3, T["fim"] + 0.5, 0.16)
# ---- efeitos ----
def noise(x): return rng.standard_normal(len(x))
def lp(sig, k): return np.convolve(sig, np.ones(k) / k, "same")
def creak(t0):
    x = tt(0.45); f = 300 + 120 * np.sin(x * 18); put(fx, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.04 * np.sin(np.pi * x / 0.45) * (0.6 + 0.4 * rng.random(len(x))), t0)
def squeak(t0, f0=1400):
    x = tt(0.12); put(fx, np.sin(2 * np.pi * (f0 + 900 * x / 0.12) * x) * np.sin(np.pi * x / 0.12) * 0.08, t0)
def step(t0, a=0.08):
    x = tt(0.07); put(fx, noise(x) * np.exp(-x * 60) * a, t0)
def boing(t0, a=0.22):
    x = tt(0.5); f = 180 + 220 * np.exp(-x * 6) * np.abs(np.sin(x * 40)); put(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 5) * a, t0)
def chime(t0, a=0.07):
    for k, fr in enumerate([1047, 1319, 1568, 2093, 2637]): x = tt(1.2); put(fx, np.sin(2 * np.pi * fr * x) * np.exp(-x * 3.5) * a, t0 + k * 0.06)
def whoosh(t0, dur=1.0, a=0.3):
    x = tt(dur); put(fx, lp(noise(x), 30) * 4 * np.sin(np.pi * x / dur) ** 2, t0, a)
def magia(t0, dur):  # brilho mágico longo da transformação
    for k in range(int(dur * 8)):
        fr = [1568, 2093, 2349, 2637, 3136][k % 5]; x = tt(0.5); put(fx, np.sin(2 * np.pi * fr * x) * np.exp(-x * 6) * 0.05, t0 + k / 8)
    whoosh(t0, dur, 0.15)
def dig(a, b):  # cavando areia
    t = a
    while t < b: x = tt(0.09); put(fx, lp(noise(x), 3) * np.exp(-x * 40) * 0.18, t); t += 0.11 + rng.uniform(0, 0.03)
def flap(a, b):
    t = a
    while t < b: x = tt(0.08); put(fx, lp(noise(x), 12) * np.sin(np.pi * x / 0.08) * 0.5, t, 0.4); t += 0.12
def pop(t0, f0=500, a=0.25):
    x = tt(0.25); put(fx, np.sin(2 * np.pi * (f0 - 1400 * x) * x) * np.exp(-x * 12) * a, t0)
def snap(t0):  # beliscão do caranguejo
    for k in range(2): x = tt(0.04); put(fx, noise(x) * np.exp(-x * 150) * 0.5, t0 + k * 0.07)
def knock(t0):  # toc-toc na madeira
    x = tt(0.12); put(fx, np.sin(2 * np.pi * 220 * x) * np.exp(-x * 40) * 0.5, t0)
def mar(t0, dur, a=0.6):  # onda / mar
    x = tt(dur); put(fx, lp(noise(x), 60) * 6 * np.sin(np.pi * x / dur) ** 1.5, t0, a)
def splash(t0):
    x = tt(1.2); put(fx, lp(noise(x), 4) * np.exp(-x * 3.5) * 0.5, t0); mar(t0, 1.6, 0.5)
def gull(t0):
    x = tt(0.35); f = 1500 + 600 * np.sin(np.pi * x / 0.35); put(fx, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / 0.35) * 0.03 * (1 + np.sign(np.sin(x * 60))) / 2, t0)
def creakShip(t0):
    x = tt(0.8); f = 140 + 40 * np.sin(x * 7); put(fx, np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.015 * np.sin(np.pi * x / 0.8), t0)
def roll(t0, dur):
    x = tt(dur); put(fx, lp(noise(x), 400) * 3 * np.sin(np.pi * x / dur), t0, 0.4)
def gulp(t0):
    x = tt(0.18); put(fx, np.sin(2 * np.pi * (300 + 500 * x / 0.18) * x) * np.sin(np.pi * x / 0.18) * 0.15, t0)

# abertura (igual ao teste)
creak(0.9); creak(3.9)
for k in range(10): squeak(9.0 + k * 0.24, 1300 + (k % 2) * 300)
squeak(5.1, 1100); squeak(5.2, 1500)
for k in range(10): step(8.6 + k * 0.24)
x = tt(0.9); put(fx, lp(noise(x), 300) * 6 * np.sin(np.pi * x / 0.9), 6.9, 0.25)
pop(7.3); roll(10.2, 1.1); boing(11.3); chime(21.8)
for k in range(9):
    tb = 0.3 + k * 2.3 + rng.uniform(0, 0.8)
    if tb > 21: break
    x = tt(0.14); put(fx, 0.025 * np.sin(2 * np.pi * (3200 + 1500 * np.sin(x * 70)) * x) * np.sin(np.pi * x / 0.14), tb)
# transformações
TR1 = T["ida"] + 11.2; TR2 = T["volta"] + 13.4
magia(TR1 - 0.2, 3.4); chime(TR1 + 1.4, 0.09)
magia(TR2 - 0.2, 3.4); chime(TR2 + 1.4, 0.09)
# navio: mar, rangidos, gaivotas
for t in np.arange(T["navio0"], SWAP, 3.1): mar(t, 3.0, 0.12); creakShip(t + 1.2)
for t in [T["navio0"] + 2, T["f11"] + 1, T["x1"]]: gull(t); gull(t + 0.4)
x = tt(0.4); put(fx, lp(noise(x), 8) * np.sin(np.pi * x / 0.4) * 0.12, T["mapa"])  # papel do mapa
flap(T["sobe"] + 1.1, T["sobe"] + 2.4); flap(T["f16"] + 0.6, T["f16"] + 2.2)
mar(T["onda"], T["ondaBate"] - T["onda"] + 0.3, 0.7); splash(T["ondaBate"]); roll(T["ondaBate"] + 0.3, 2.3)
whoosh(T["viagem"], 1.0, 0.3); whoosh(T["viagem"] + 1.3, 1.0, 0.3)
# ilha
for t in np.arange(SWAP, T["volta"], 4.3): mar(t, 4.0, 0.08)
for t in [SWAP + 1.5, T["f18"] + 2, T["f23"], T["x3"] + 2, T["f32"]]: gull(t); gull(t + 0.45)
for k in range(12): step(SWAP + 0.3 + k * 0.24, 0.05)
dig(T["cava1"], T["f20"]); pop(T["f20"], 700, 0.3); boing(T["f20"] + 0.1, 0.15)
pop(T["f21"] + 0.15, 900, 0.2); gulp(T["f21"] + 0.6)
dig(T["cava2"], T["belisca"]); snap(T["belisca"]); snap(T["belisca"] + 0.9)
for k in range(10): boing(T["belisca"] + 0.15 + k * 0.35, 0.06)
x = tt(0.5); put(fx, lp(noise(x), 8) * np.sin(np.pi * x / 0.5) * 0.12, T["vira"])
for k in range(14): step(T["corre"] + k * 0.16, 0.06)
dig(T["cava3"], T["f28"] + 0.9); knock(T["f28"] + 1.8); knock(T["f28"] + 2.1)
x = tt(1.0); put(fx, lp(noise(x), 600) * 4 * np.sin(np.pi * x), T["bau"], 0.4)
creak(T["abre"]); chime(T["abre"] + 0.3, 0.1); chime(T["f31"] + 0.2, 0.08)
for k in range(3): whoosh(T["f31"] + k * 0.1, 0.8, 0.12)
# quintal no final: passarinhos de fim de tarde, mordidinha no biscoito
for k in range(5): x = tt(0.14); put(fx, 0.02 * np.sin(2 * np.pi * (2900 + 1200 * np.sin(x * 70)) * x) * np.sin(np.pi * x / 0.14), T["casa0"] + k * 1.7)
for k in range(3): x = tt(0.06); put(fx, lp(noise(x), 2) * np.exp(-x * 60) * 0.3, T["f35"] - 0.25 + k * 0.08)

mix = vo * 1.05 + mus + fx * 0.9
# abaixa um pouco a música quando alguém fala por cima
env = lp(np.abs(vo), 4800); duck = 1 - 0.45 * np.clip(env / 0.05, 0, 1)
mix = vo * 1.05 + mus * duck + fx * 0.9
mix = mix[: int(Dur * SR)]; n = len(mix)
mix *= np.clip((Dur - np.arange(n) / SR) / 1.0, 0, 1)
mix /= max(1.0, np.abs(mix).max() / 0.95)
w = wave.open(sys.argv[5], "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close(); print("ok", Dur)
