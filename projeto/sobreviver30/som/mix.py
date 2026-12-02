# Trilha CC0 por "dia" (OpenGameArt, domínio público) + efeitos de jogo PS1 + narração com ducking
import json, re, numpy as np, soundfile as sf
SR = 48000; OFF = 0.5; P = json.load(open("som/palavras.json")); FR = []; c = []
for p in P:
    c.append(p)
    if re.search(r"[.?!]$", p["w"]): FR.append(c); c = []
F = lambda i: FR[i][0]["s"] + OFF; FIM = FR[-1][-1]["e"] + OFF; D = float(int(FIM + 4)); N = int(D * SR); rng = np.random.default_rng(1)
L = np.zeros(N); Rr = np.zeros(N)
def put(x, t0, g=1.0):
    i = int(t0 * SR); j = min(N, i + len(x));
    if j <= i: return
    L[i:j] += x[: j - i] * g; Rr[i:j] += x[: j - i] * g
def faixa(n):
    x, sr = sf.read(f"som/musica/{n}.wav"); x = x if x.ndim == 2 else np.stack([x, x], 1); rms = np.sqrt(np.mean(x[: SR * 60] ** 2)) + 1e-9; return x * (0.1 / rms)
def musica(n, t0, t1, g=1.0):
    x = faixa(n); m = int((t1 - t0) * SR); seg = np.concatenate([x] * (m // len(x) + 1))[:m]; tt = np.arange(m) / SR; k = np.minimum(1, tt / 2) * np.minimum(1, (m / SR - tt) / 3)
    i = int(t0 * SR); j = min(N, i + m); L[i:j] += seg[: j - i, 0] * k[: j - i] * g; Rr[i:j] += seg[: j - i, 1] * k[: j - i] * g
CAP = [("m_night_of_the_streets_horrorsuspense", 0, F(22)), ("m_medieval_theme", F(22), F(59)), ("m_medieval_exploration", F(59), F(91)), ("m_historic_renaissance_music_from_1597_if_", F(91), F(108)),
  ("m_creepy", F(108), F(124)), ("m_medieval_minstrel_dance", F(124), F(136)), ("m_medieval_kings_feast", F(136), F(169)), ("m_at_the_end_of_hope", F(169), F(187)), ("m_dark_forest_theme", F(187), F(197)),
  ("m_forgoten_tomb_ambience", F(197), F(210)), ("m_horror_atmosphere", F(210), F(224)), ("m_dungeon_ambience", F(224), F(235)), ("m_haunting_piano", F(235), F(246)), ("m_fantasy_lament_for_a_warriors_soul", F(246), F(264)), ("m_medieval_standoff", F(264), D)]
for n, a, b in CAP: musica(n, max(0, a - 1.5), b + 1.5, 0.9)
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def blip(f=880, d=0.12): n = int(d * SR); x = np.arange(n) / SR; return np.sign(np.sin(2 * np.pi * f * x)) * env(n, 0.002, d / 3) * 0.5
def baque(f=60, d=0.6): n = int(d * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * f * x * (1 + np.exp(-x * 20))) * env(n, 0.002, d / 3)
# carimbo "DAY X": baque + blip de menu
for i in [22, 41, 59, 75, 91, 108, 124, 136, 153, 169, 187, 197, 210, 224, 235, 246]: put(baque(55, 0.9), F(i) - 0.05, 0.35); put(blip(660), F(i) + 0.1, 0.12); put(blip(990), F(i) + 0.22, 0.12)
for i in [109, 119, 163, 209, 210]: put(baque(45, 1.2), F(i), 0.3)
for t in np.arange(0.5, F(4), 1.6): put(np.convolve(rng.normal(0, 1, int(0.9 * SR)), np.ones(200) / 200, "same") * 10 * np.sin(np.linspace(0, np.pi, int(0.9 * SR))), t, 0.25)  # vaca respirando
v, sr = sf.read("som/voz.wav"); vv = np.zeros(N); i0 = int(OFF * SR); m = min(N - i0, len(v)); vv[i0:i0 + m] = v[:m]
e = np.convolve(np.abs(vv), np.ones(4800) / 4800, "same"); duck = 1 - 0.6 * np.clip(e / (e.max() + 1e-9) * 3, 0, 1)
L = L * duck + vv * 1.6; Rr = Rr * duck + vv * 1.6; pk = max(np.abs(L).max(), np.abs(Rr).max()); L /= pk / 0.9; Rr /= pk / 0.9
sf.write("som/mix.wav", np.stack([L, Rr], 1), SR); print("ok", D)
