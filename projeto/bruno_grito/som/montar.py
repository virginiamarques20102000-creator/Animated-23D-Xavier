# Monta o áudio do "O bode comeu minha lição": linha do tempo das falas, efeitos e música feitos por código,
# mixagem e timeline.json (tempos, palavras e abertura da boca por quadro) para a cena 3D.
import sys, json, os, subprocess
import numpy as np
import parselmouth
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../templates/audio"))
from dsp import SR, TAU, ns, tt, dbg, rng, lp, hp, bp, peq, fades, smooth_noise, place, st, integrated, true_peak, write_wav, make_ir, convolve_st
from instruments import brass, pluck, brush, snare, m2f, glock

AQUI = os.path.dirname(os.path.abspath(__file__))
FPS = 30
L = json.load(open(f"{AQUI}/falas.json"))
# pausa ANTES de cada fala (s): espaço para a ação acontecer
GAP = {0: 0.35, 2: 0.3, 5: 0.15, 7: 0.9, 10: 1.6, 14: 0.7, 16: 0.4, 19: 0.7, 20: 0.55, 21: 0.4, 22: 0.4, 23: 0.35, 24: 0.45, 27: 0.25}
TAIL = 1.4


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def trim(x, thr_db=-42):
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))
    on = np.where(e > dbg(thr_db) * e.max())[0]
    a, b = max(0, on[0] - ns(0.03)), min(len(x), on[-1] + ns(0.06))
    return fades(x[a:b], 0.004, 0.03), a / SR


# ------------------------------------------------------------ efeitos do bode
def bleat(dur=1.05, f0=330, seed=1):
    r = rng(seed); n = ns(dur); t = np.arange(n) / SR
    f = f0 * (1 + 0.10 * np.exp(-t / 0.08)) * (1 - 0.12 * t / dur) * (1 + 0.012 * smooth_noise(n, r, 6))
    trem = 0.55 + 0.45 * np.sin(TAU * 17 * t) ** 2          # o "bé-é-é" vem desse tremor de ~17 Hz
    ph = np.cumsum(TAU * f / SR)
    y = sum((k ** -0.9) * np.sin(k * ph) for k in range(1, 22))
    y = bp(y, 250, 4200, 1)
    y = peq(y, 850, 9, 2.5); y = peq(y, 2100, 7, 3.0); y = peq(y, 3100, 4, 4.0)
    y += bp(r.standard_normal(n), 1500, 5000, 1) * 0.06      # ar/rouquidão
    env = np.clip(t / 0.04, 0, 1) * np.clip((dur - t) / 0.18, 0, 1)
    return fades(y * trem * env / np.abs(y).max() * 0.9)


def burp(dur=0.75, seed=3):
    r = rng(seed); n = ns(dur); t = np.arange(n) / SR
    f = 78 * (1 + 0.25 * np.sin(TAU * 2.1 * t)) * (1 + 0.15 * smooth_noise(n, r, 30))
    ph = np.cumsum(TAU * f / SR)
    pulses = np.maximum(0, np.sin(ph)) ** 8
    y = lp(pulses, 1100) + 0.3 * lp(r.standard_normal(n), 600)
    y = peq(y, 380, 10, 2.0); y = peq(y, 700, 6, 3.0)
    env = np.clip(t / 0.02, 0, 1) * (1 - t / dur) ** 0.6 * (0.6 + 0.4 * smooth_noise(n, r, 12))
    return fades(y * env / np.abs(y).max() * 0.9)


def chew(dur=1.6, seed=5):          # mastigando a mochila: estalos secos
    r = rng(seed); y = np.zeros((2, ns(dur)))
    for k in np.arange(0.0, dur - 0.1, 0.16):
        c = bp(r.standard_normal(ns(0.07)), 600, 3500, 1) * np.exp(-np.arange(ns(0.07)) / SR / 0.012)
        place(y, c * r.uniform(0.5, 1), k + r.uniform(0, 0.03))
    return y[0]


def whoosh(dur=0.45, seed=7, lo=300, hi=2500):
    r = rng(seed); n = ns(dur); t = np.arange(n) / SR
    return bp(r.standard_normal(n), lo, hi, 2) * np.sin(np.pi * t / dur) ** 2 * 0.8


def hooves(dur=1.2, rate=9.0, seed=9):
    r = rng(seed); y = np.zeros((2, ns(dur)))
    for k in np.arange(0, dur - 0.05, 1 / rate):
        c = bp(r.standard_normal(ns(0.04)), 900, 4000, 1) * np.exp(-np.arange(ns(0.04)) / SR / 0.006)
        place(y, c * r.uniform(0.6, 1), k + r.uniform(0, 0.015))
    return y[0]


def rolling(dur, seed=11):            # rolimã na ladeira: ronco que acelera
    r = rng(seed); n = ns(dur); t = np.arange(n) / SR
    rumble = lp(r.standard_normal(n), 220) * 2.0
    f = 18 + 30 * t / dur
    clacks = np.maximum(0, np.sin(np.cumsum(TAU * f / SR))) ** 30
    y = rumble + bp(clacks, 400, 3000, 1) * 0.7
    return y * np.clip(t / 0.3, 0, 1) * (0.6 + 0.4 * t / dur)


def crash(seed=13):
    r = rng(seed); n = ns(1.6); t = np.arange(n) / SR
    thud = np.sin(TAU * 62 * t * (1 - 0.3 * t)) * np.exp(-t / 0.12) * 1.2
    wood = bp(r.standard_normal(n), 300, 2500, 2) * np.exp(-t / 0.06)
    cloth = bp(r.standard_normal(n), 1500, 7000, 1) * np.exp(-t / 0.5) * 0.25
    y = st(thud + wood + cloth)
    for k in range(5):  # tralhas caindo
        c = bp(r.standard_normal(ns(0.08)), 800, 5000, 1) * np.exp(-np.arange(ns(0.08)) / SR / 0.015)
        place(y, c * 0.5, 0.15 + k * r.uniform(0.08, 0.2))
    return y[0]


def paper(dur=1.0, seed=15):
    r = rng(seed); n = ns(dur); t = np.arange(n) / SR
    return bp(r.standard_normal(n), 2000, 8000, 1) * (0.4 + 0.6 * np.abs(np.sin(TAU * 5 * t))) * np.sin(np.pi * t / dur) * 0.35


def boing(seed=17):
    t = tt(0.5); f = 220 * (1 + 0.5 * np.exp(-t / 0.05)) * (1 + 0.08 * np.sin(TAU * 14 * t) * np.exp(-t / 0.25))
    return np.sin(np.cumsum(TAU * f / SR)) * np.exp(-t / 0.18) * 0.6



# ------------------------------------------------------------ canto do Bruno (base de rock em canto.py)
import canto
from canto import BEAT, BAR, KEY, stretch, tune, band
AFINAR = False          # True = puxa a voz para as notas da escala (versão B do teste)
SUNG = {i for i, (w, _) in enumerate(L) if w == "bruno"}
BIG = {9, 13, 18, 25}   # refrões com luz de show
GRID = 2 * BEAT          # o canto entra sempre no tempo 1 ou 3 do compasso

# ------------------------------------------------------------ linha do tempo
t = 0.0; falas = []; sfx = []
for i, (who, text) in enumerate(L):
    t += GAP.get(i, 0.18)
    if who == "bode":
        x = bleat(seed=i) if text == "BÉÉÉ" else burp()
        words = [{"w": "BÉÉÉ!" if text == "BÉÉÉ" else "*ARROTO*", "t0": 0.0, "t1": len(x) / SR}]
        raw0 = 0.0
    else:
        x, raw0 = trim(load(f"{AQUI}/falas/{i:02d}_{who}.mp3"))
        al = json.load(open(f"{AQUI}/falas/{i:02d}_{who}.json"))
        ch, s0, s1 = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
        words, cur, inbr = [], None, False
        for c, a, b in zip(ch, s0, s1):
            if c == "[": inbr = True
            if inbr:
                if c == "]": inbr = False
                continue
            if c.isspace():
                if cur: words.append(cur); cur = None
                continue
            if cur is None: cur = {"w": "", "t0": a - raw0}
            cur["w"] += c; cur["t1"] = b - raw0
        if cur: words.append(cur)
        for w in words: w["t0"] = max(0.0, w["t0"]); w["t1"] = min(len(x) / SR, max(w["t1"], w["t0"] + 0.08))
    if i in SUNG:
        t = np.ceil((t - 0.12) / GRID) * GRID          # entra no tempo
        beats = max(4, 2 * round(len(x) / SR / BEAT / 2))
        d0 = len(x) / SR; x = stretch(x, beats * BEAT / d0); k = (len(x) / SR) / d0
        if AFINAR: x = tune(x, KEY, 0.85)
        for w in words: w["t0"] *= k; w["t1"] *= k
    d = len(x) / SR
    # abertura da boca por quadro (RMS normalizado)
    nf = int(np.ceil(d * FPS)); hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2) + 1e-12) for k in range(nf)])
    ref = np.percentile(rms, 90) + 1e-9
    mouth = np.clip((20 * np.log10(rms / ref) + 24) / 22, 0, 1)
    rock = None
    if i in BIG: rock = [round(t, 3), round(t + d, 3)]
    falas.append({"i": i, "who": who, "sung": i in SUNG, "text": text, "t0": round(t, 3), "t1": round(t + d, 3), "x": x, "rock": rock,
                  "words": [{"w": w["w"], "t0": round(t + w["t0"], 3), "t1": round(t + w["t1"], 3)} for w in words],
                  "mouth": [round(float(v), 2) for v in mouth]})
    t += d
T = t + TAIL
F = {f["i"]: f for f in falas}

# efeitos amarrados às falas
sfx += [(chew(1.8), F[2]["t0"] - 0.3, -10)]
sfx += [(whoosh(), F[6]["t1"] + 0.05, -12), (hooves(1.2), F[6]["t1"] + 0.15, -14)]
sfx += [(whoosh(0.3, 3, 800, 4000), F[14]["t0"] - 0.55, -10), (boing(), F[14]["t0"] - 0.4, -14), (chew(0.8, 6), F[15]["t0"], -14)]
sfx += [(whoosh(0.35, 4), F[18]["t1"] - 0.2, -12)]
roll_a, roll_b = F[18]["t1"] + 0.05, F[20]["t0"] - 0.45
sfx += [(rolling(roll_b - roll_a), roll_a, -14)]
sfx += [(crash(), F[20]["t0"] - 0.45, -6)]
sfx += [(paper(1.1), F[23]["t1"] - 0.1, -12)]
sfx += [(whoosh(0.25, 8, 600, 3000), F[3]["t0"] - 0.2, -18), (whoosh(0.25, 9, 600, 3000), F[10]["t0"] - 0.3, -16)]

# ------------------------------------------------------------ música: marchinha de desenho (tuba + pizzicato + escovinha)
r = rng(21)
silence = (F[24]["t0"] - 0.3, F[26]["t0"] - 0.1)      # silêncio cômico na revelação
secs = [(0.0, silence[0], 0.45), (silence[1], T, 0.45)]
for f in falas:
    if f["sung"]: secs.append((f["t0"] - BAR, f["t1"] + BEAT, 1.0))
secs.append((roll_a, roll_b + 0.3, 1.0))
mus = band(T, secs)
# glock de "pensei bem" nos finais de frase do bode
for i in (5, 27):
    for k, m in enumerate([84, 88, 91]): place(mus, glock(m2f(m), 0.5, r, 1.2), F[i]["t1"] + 0.05 + k * 0.09, 0.25)

# ducking da música sob as falas
duck = np.ones(mus.shape[1])
for f in falas:
    if f["sung"]: continue
    a, b = ns(f["t0"] - 0.08), ns(f["t1"] + 0.15)
    duck[max(0, a):b] = dbg(-7)
duck = np.convolve(duck, np.ones(ns(0.08)) / ns(0.08), "same")
mus *= duck

# ------------------------------------------------------------ mix
N = ns(T)
voz = np.zeros((2, N)); ef = np.zeros((2, N))
for f in falas:
    g = 1.0 if f["who"] != "bode" else 0.8
    place(voz, f["x"] / (np.abs(f["x"]).max() + 1e-9) * 0.8 * g, f["t0"])
for x, at, db in sfx: place(ef, x / (np.abs(x).max() + 1e-9), at, dbg(db))
mix = voz + ef * 0.9 + mus[:, :N] / (np.abs(mus).max() + 1e-9) * dbg(-9)
lufs = integrated(mix); mix *= dbg(-14.5 - lufs)
pk = np.abs(mix).max()
if pk > dbg(-1.2): mix = np.tanh(mix / dbg(-1.2)) * dbg(-1.2)
write_wav(f"{AQUI}/mix.wav", mix)
print(f"duração {T:.2f}s  LUFS {integrated(mix):.1f}  pico {20*np.log10(np.abs(mix).max()):.1f} dB")

json.dump({"fps": FPS, "bpm": canto.BPM, "dur": round(T, 3), "roll": [round(roll_a, 3), round(roll_b, 3)],
           "falas": [{k: v for k, v in f.items() if k != "x"} for f in falas]},
          open(f"{AQUI}/timeline.json", "w"), ensure_ascii=False, indent=0)
for f in falas: print(f'{f["i"]:2d} {f["who"]:5s} {f["t0"]:6.2f}-{f["t1"]:6.2f} {" ".join(w["w"] for w in f["words"])}')
