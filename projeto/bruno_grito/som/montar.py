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



# ------------------------------------------------------------ guitarra de rock (falas cantadas)
SUNG = set()   # Bruno fala gritando (sem trechos cantados)
def ks_string(f, dur, seed, bright=0.6, damp=0.996):
    r = rng(seed); n = ns(dur); N = max(2, int(SR / f))
    buf = r.uniform(-1, 1, N); buf = lp(np.concatenate([buf, buf]), 2000 + 6000 * bright)[:N]
    out = np.empty(n); idx = 0
    for k in range(n):
        v = buf[idx]; nxt = buf[(idx + 1) % N]
        buf[idx] = damp * 0.5 * (v + nxt); out[k] = v; idx = (idx + 1) % N
    return out
def power_chord(f0, dur, seed, mute=False, vib=False):
    n = ns(dur); t = np.arange(n) / SR
    y = np.zeros(n)
    for j, m in enumerate([1.0, 1.4983, 2.0]):          # tônica, quinta, oitava
        y += ks_string(f0 * m * (1 + 0.002 * j), dur, seed + j, bright=0.3 if mute else 0.8, damp=0.96 if mute else 0.9985)
    if vib:  # vibrato de alavanca no fim
        y = y * (1 + 0.0 * t)
    drive = 9.0 if not mute else 5.0
    y = np.tanh(drive * y / (np.abs(y).max() + 1e-9))                 # distorção
    y = hp(y, 90); y = peq(y, 120, 3, 1.0); y = peq(y, 1600, 5, 1.2); y = lp(y, 4800, 4)  # caixa do amplificador
    env = np.clip(t / 0.004, 0, 1) * (np.exp(-t / 0.07) if mute else np.clip((dur - t) / 0.25, 0, 1))
    return y * env
def kick():
    t = tt(0.4); return np.sin(TAU * np.cumsum(55 + 90 * np.exp(-t / 0.03)) / SR) * np.exp(-t / 0.15)
def crash_cym(seed=31):
    r = rng(seed); t = tt(2.2); return hp(r.standard_normal(len(t)), 4000) * np.exp(-t / 0.6) * 0.6
def guitar_sting(f_sung, dur, seed):
    f0 = f_sung
    while f0 > 165: f0 /= 2                                   # tônica na região grave da guitarra
    y = np.zeros((2, ns(dur + 1.6)))
    pre = 0.32
    for k, dt in enumerate([0.0, 0.16]):
        place(y, power_chord(f0, 0.18, seed + 10 * k, mute=True) * 0.8, dt)
    big = power_chord(f0, dur + 0.5, seed + 50)
    place(y, big, pre)
    place(y, kick() * 0.9, pre); place(y, crash_cym(seed) * 0.5, pre)
    return y, pre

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
    d = len(x) / SR
    # abertura da boca por quadro (RMS normalizado)
    nf = int(np.ceil(d * FPS)); hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2) + 1e-12) for k in range(nf)])
    ref = np.percentile(rms, 90) + 1e-9
    mouth = np.clip((20 * np.log10(rms / ref) + 24) / 22, 0, 1)
    rock = None
    if i in SUNG: rock = [round(t + words[-1]["t0"], 3), round(t + d, 3)]
    falas.append({"i": i, "who": who, "text": text, "t0": round(t, 3), "t1": round(t + d, 3), "x": x, "rock": rock,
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

rocks = []
for f in falas:
    if not f["rock"]: continue
    a, b = f["rock"]
    seg = f["x"][ns(a - f["t0"]):ns(b - f["t0"])]
    snd = parselmouth.Sound(seg, SR); fr = snd.to_pitch(pitch_floor=80, pitch_ceiling=900).selected_array["frequency"]; fs = float(np.median(fr[fr > 0]))
    g, pre = guitar_sting(fs, b - a, f["i"])
    rocks.append((g, a - pre, (a - pre - 0.15, b + 0.6)))
# ------------------------------------------------------------ música: marchinha de desenho (tuba + pizzicato + escovinha)
BPM = 128; beat = 60 / BPM
prog = [(53, [65, 69, 72]), (48, [64, 67, 70]), (53, [65, 69, 72]), (48, [64, 67, 72]),
        (58, [62, 65, 70]), (53, [65, 69, 72]), (48, [64, 67, 70]), (53, [65, 69, 72])]
mus = np.zeros((2, ns(T + 2))); r = rng(21)
silence = (F[24]["t0"] - 0.3, F[26]["t0"])          # silêncio cômico na revelação
fast = (roll_a, roll_b + 0.4)                          # descida: dobra a escovinha
nb = int(T / beat) + 1
for b in range(nb):
    tb = b * beat
    if silence[0] - beat < tb < silence[1]: continue
    if any(lo - beat < tb < hi for _, _, (lo, hi) in rocks): continue
    root, ch = prog[(b // 4) % len(prog)]
    if b % 2 == 0: place(mus, brass(m2f(root - 12 + (7 if b % 4 == 2 else 0)), beat * 0.8, 0.75, r, "tuba"), tb, 0.55)
    else:
        for m in ch: place(mus, pluck(m2f(m), 0.5, r, 0.4), tb + r.uniform(0, 0.008), 0.18)
    place(mus, brush(0.5 if b % 2 else 0.3, r), tb, 0.6)
    if fast[0] < tb < fast[1]:
        place(mus, brush(0.4, r), tb + beat / 2, 0.6)
        place(mus, snare(0.4, r, 0.2), tb + beat / 2, 0.15)
# glock de "pensei bem" nos finais de frase do bode
for i in (5, 27):
    for k, m in enumerate([84, 88, 91]): place(mus, glock(m2f(m), 0.5, r, 1.2), F[i]["t1"] + 0.05 + k * 0.09, 0.25)

# ducking da música sob as falas
duck = np.ones(mus.shape[1])
for f in falas:
    a, b = ns(f["t0"] - 0.08), ns(f["t1"] + 0.15)
    duck[max(0, a):b] = dbg(-9)
duck = np.convolve(duck, np.ones(ns(0.08)) / ns(0.08), "same")
mus *= duck

# ------------------------------------------------------------ mix
N = ns(T)
voz = np.zeros((2, N)); ef = np.zeros((2, N))
for f in falas:
    g = 1.0 if f["who"] != "bode" else 0.8
    place(voz, f["x"] / (np.abs(f["x"]).max() + 1e-9) * 0.8 * g, f["t0"])
for x, at, db in sfx: place(ef, x / (np.abs(x).max() + 1e-9), at, dbg(db))
for g, at, _ in rocks: place(ef, g / (np.abs(g).max() + 1e-9), at, dbg(-7))
mix = voz + ef * 0.9 + mus[:, :N] * dbg(-17)
lufs = integrated(mix); mix *= dbg(-14.5 - lufs)
pk = np.abs(mix).max()
if pk > dbg(-1.2): mix = np.tanh(mix / dbg(-1.2)) * dbg(-1.2)
write_wav(f"{AQUI}/mix.wav", mix)
print(f"duração {T:.2f}s  LUFS {integrated(mix):.1f}  pico {20*np.log10(np.abs(mix).max()):.1f} dB")

json.dump({"fps": FPS, "dur": round(T, 3), "roll": [round(roll_a, 3), round(roll_b, 3)],
           "falas": [{k: v for k, v in f.items() if k != "x"} for f in falas]},
          open(f"{AQUI}/timeline.json", "w"), ensure_ascii=False, indent=0)
for f in falas: print(f'{f["i"]:2d} {f["who"]:5s} {f["t0"]:6.2f}-{f["t1"]:6.2f} {" ".join(w["w"] for w in f["words"])}')
