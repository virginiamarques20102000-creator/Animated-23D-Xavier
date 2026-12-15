# Canto do Bruno no ritmo: base de rock feita por código (bateria, baixo, guitarra), falas do Bruno começando no
# tempo forte e esticadas/encolhidas (rubberband, sem mudar o tom) para durar um número inteiro de tempos.
# Afinação opcional: puxa a altura da voz para as notas da escala da música (Praat PSOLA), segurando cada nota.
import os, sys, json, subprocess
import numpy as np
import parselmouth
from parselmouth.praat import call
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../templates/audio"))
from dsp import SR, TAU, ns, tt, dbg, rng, lp, hp, bp, peq, fades, place, st, smooth_noise
from instruments import snare, m2f

AQUI = os.path.dirname(os.path.abspath(__file__))
SCR = "/tmp/claude-0/s/298211597201/scratchpad"
BPM = 126; BEAT = 60 / BPM; BAR = 4 * BEAT
KEY = 52  # Mi (E3) — tônica da música
SCALE = [0, 2, 4, 5, 7, 9, 11]  # maior: soa alegre / rock de desenho
PROG = [0, 0, 5, 7]  # I I IV V (graus em semitons), um acorde por compasso


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def trim(x, thr_db=-42):
    e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))
    on = np.where(e > dbg(thr_db) * e.max())[0]
    a, b = max(0, on[0] - ns(0.02)), min(len(x), on[-1] + ns(0.05))
    return fades(x[a:b], 0.004, 0.03), a / SR


def stretch(x, ratio):
    """ratio > 1 = mais longo. rubberband mantém o tom e as formantes."""
    p_in, p_out = f"{SCR}/st_in.wav", f"{SCR}/st_out.wav"
    import wave
    with wave.open(p_in, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p_in, "-af", f"rubberband=tempo={1 / ratio:.5f}:formant=preserved:pitchq=quality", p_out])
    return load(p_out)


def tune(x, root_midi, strength=0.8):
    """puxa cada trecho vozeado para a nota da escala mais próxima e achata a oscilação dentro da nota."""
    snd = parselmouth.Sound(x, SR)
    man = call(snd, "To Manipulation", 0.01, 75, 700)
    pt = call(man, "Extract pitch tier")
    n = call(pt, "Get number of points")
    if n < 2: return x
    ts = np.array([call(pt, "Get time from index", i + 1) for i in range(n)])
    fs = np.array([call(pt, "Get value at index", i + 1) for i in range(n)])
    midi = 69 + 12 * np.log2(fs / 440)
    allowed = np.array([root_midi + o * 12 + s for o in range(-2, 4) for s in SCALE])
    target = allowed[np.argmin(np.abs(midi[:, None] - allowed[None, :]), axis=1)].astype(float)
    # segura a nota: mediana móvel do alvo evita pular de nota a cada 10 ms
    k = 7; tgt = np.array([np.median(target[max(0, i - k):i + k + 1]) for i in range(n)])
    new = midi + strength * (tgt - midi)
    call(pt, "Remove points between", 0, snd.duration)
    for t, m in zip(ts, new): call(pt, "Add point", float(t), float(440 * 2 ** ((m - 69) / 12)))
    call([man, pt], "Replace pitch tier")
    out = call(man, "Get resynthesis (overlap-add)")
    return out.values[0].astype(np.float64)


# ------------------------------------------------------------ base de rock
def kick(vel=1.0):
    t = tt(0.35); return np.sin(TAU * np.cumsum(50 + 110 * np.exp(-t / 0.025)) / SR) * np.exp(-t / 0.12) * vel
def hat(vel=0.5, r=None, open_=False):
    r = r or rng(1); t = tt(0.25 if open_ else 0.06); return hp(r.standard_normal(len(t)), 7000) * np.exp(-t / (0.08 if open_ else 0.015)) * vel
def ks(f, dur, seed, bright=0.7, damp=0.998):
    r = rng(seed); n = ns(dur); N = max(2, int(SR / f)); buf = r.uniform(-1, 1, N)
    out = np.empty(n); idx = 0
    for k in range(n):
        v = buf[idx]; buf[idx] = damp * 0.5 * (v + buf[(idx + 1) % N]); out[k] = v; idx = (idx + 1) % N
    return lp(out, 1500 + 6000 * bright)
_pc = {}
def power(root_midi, dur, mute, seed):
    key = (root_midi, round(dur, 3), mute)
    if key not in _pc:
        f = m2f(root_midi); n = ns(dur); t = np.arange(n) / SR
        y = sum(ks(f * m, dur, seed + j, 0.35 if mute else 0.8, 0.97 if mute else 0.9985) for j, m in enumerate([1, 1.4983, 2]))
        y = np.tanh(7 * y / (np.abs(y).max() + 1e-9)); y = hp(y, 90); y = peq(y, 1500, 5, 1.2); y = lp(y, 4600, 4)
        env = np.clip(t / 0.004, 0, 1) * (np.exp(-t / 0.06) if mute else np.clip((dur - t) / 0.08, 0, 1))
        _pc[key] = y * env
    return _pc[key]
def bass(root_midi, dur, seed):
    f = m2f(root_midi - 12); t = tt(dur)
    y = ks(f, dur, seed, 0.3, 0.999) * 0.7 + np.sin(TAU * f * t) * 0.6
    return np.tanh(1.8 * y) * np.clip(t / 0.003, 0, 1) * np.clip((dur - t) / 0.03, 0, 1)


def band(T, sections):
    """sections: lista de (t0, t1, nivel) — a banda toca nesses trechos (nível 1 = cheia, 0.4 = só bateria e baixo)."""
    drums = np.zeros((2, ns(T + 2))); gtr = np.zeros((2, ns(T + 2))); bs = np.zeros((2, ns(T + 2)))
    r = rng(5)
    nb = int(T / BEAT) + 1
    for b in range(nb):
        tb = b * BEAT
        lvl = max([l for a, c, l in sections if a - 1e-6 <= tb < c] + [0])
        if lvl <= 0: continue
        bar = b // 4; root = KEY + PROG[bar % 4]
        place(drums, kick(0.9) if b % 2 == 0 else snare(0.7, r, 0.25), tb, 1.0 if b % 2 == 0 else 0.55)
        if b % 4 == 3 and r.uniform() < 0.5: place(drums, kick(0.6), tb + BEAT / 2, 0.8)
        for e in range(2): place(drums, hat(0.35 if e else 0.5, r, open_=(b % 8 == 7 and e == 1)), tb + e * BEAT / 2, 0.5)
        for e in range(2): place(bs, bass(root, BEAT / 2 * 0.95, 30 + root), tb + e * BEAT / 2, 0.5)
        if lvl >= 0.9:
            for e in range(2): place(gtr, power(root, BEAT / 2 * 0.95, True, 7 + root), tb + e * BEAT / 2, 0.45)
            if b % 4 == 0: place(gtr, power(root, BAR * 0.98, False, 9 + root), tb, 0.35)
    gl = np.zeros(ns(T + 2))
    for a, c, l in sections: gl[ns(a):ns(c)] = l
    gl = np.convolve(gl, np.ones(ns(0.05)) / ns(0.05), "same")
    return (drums + bs + gtr * 0.9) * gl
