"""Film-trailer score in the spirit of a block-world game soundtrack, made entirely by code (no samples, no
licence needed): soft felt piano + warm strings for the calm parts, a dark drone for nights, and an epic layer
(string ostinato, taiko drums, brass) for danger - all in the same key and tempo, so moods blend instead of cutting.
    python tools/make_score2.py <out.wav> <score.json> [seed]
score.json: same as tools/make_score.py ({"length": s, "sections": [[t0, t1, mood], ...]}).
moods: calm village adventure night tense danger hit silence."""
import json, sys
import numpy as np
import soundfile as sf

SR = 44100
BPM = 72.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def lowpass(x, cutoff, order=4):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** order)
    return np.fft.irfft(X, len(x))


def highpass(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (cutoff / np.maximum(f, 1e-3)) ** 4)
    return np.fft.irfft(X, len(x))


def reverb(x, secs=3.2, seed=1, damp=3500):
    """Convolution with a decaying noise tail (stereo-ish via two seeds)."""
    rng = np.random.default_rng(seed)
    n = int(secs * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t * 6.9 / secs)
    ir = lowpass(ir, damp, 2)
    ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))
    ir /= np.sqrt(np.sum(ir ** 2))
    L = len(x) + n
    N = 1 << (L - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:len(x)]
    return y


def add(buf, i0, sig):
    if i0 >= len(buf):
        return
    if i0 < 0:
        sig = sig[-i0:]; i0 = 0
    n = min(len(sig), len(buf) - i0)
    buf[i0:i0 + n] += sig[:n]


# ----------------------------------------------------------------------------------------------- voices
def piano(f, dur, vel=0.5):
    n = int((dur + 2.5) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    B = 0.00035
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 9000:
            break
        a = (1.0 / k ** 1.35) * (0.6 + 0.4 * vel) ** (k * 0.4)
        dec = 0.55 + 0.45 * k + f / 900
        out += a * np.sin(2 * np.pi * fk * t + k * 0.7) * np.exp(-t * dec)
    att = np.minimum(1, t / 0.004)
    rel = np.where(t > dur, np.exp(-(t - dur) * 7), 1.0)
    ham = np.exp(-t * 60) * np.random.default_rng(int(f)).standard_normal(n) * 0.02
    return (out * att * rel + ham * att) * vel * 0.16


def strings(f, dur, amp=0.05, att=1.2, bright=1400):
    n = int((dur + 1.5) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for d in (-0.006, -0.002, 0.003, 0.007):
        ph = f * (1 + d) * t + np.random.default_rng(int(f * 7 + d * 1e4)).random()
        out += 2 * (ph - np.floor(ph + 0.5))
    vib = 1 + 0.003 * np.sin(2 * np.pi * 5.2 * t)
    out = lowpass(out * vib, bright, 2)
    env = np.minimum(1, t / att) * np.where(t > dur, np.exp(-(t - dur) * 2.2), 1.0)
    return out * env * amp / 4


def bell(f, amp=0.05):
    n = int(3.0 * SR)
    t = np.arange(n) / SR
    out = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d)
              for r, a, d in ((1, 1, 1.6), (2.76, 0.35, 3.5), (5.4, 0.18, 6), (8.93, 0.08, 9)))
    return out * np.minimum(1, t / 0.002) * amp


def taiko(amp=0.6, f0=62):
    n = int(1.4 * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.6 * np.exp(-t * 25))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    slap = lowpass(np.random.default_rng(5).standard_normal(n), 900, 2) * np.exp(-t * 40) * 0.5
    return (body + slap) * amp


def stab(fs, dur=0.18, amp=0.06, bright=2600):
    n = int((dur + 0.4) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in fs:
        for d in (-0.004, 0.004):
            ph = f * (1 + d) * t
            out += 2 * (ph - np.floor(ph + 0.5))
    out = lowpass(out, bright, 2)
    env = np.minimum(1, t / 0.006) * np.exp(-np.maximum(0, t - dur) * 14) * np.exp(-t * 3)
    return out * env * amp / (2 * len(fs))


def braam(amp=0.5, dur=4.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f in (hz(33), hz(45), hz(40), hz(52)):
        for d in (-0.005, 0.0, 0.006):
            ph = f * (1 + d) * t
            out += 2 * (ph - np.floor(ph + 0.5))
    out = np.tanh(out * 0.6)
    out = lowpass(out, 700, 2) * np.exp(-t * 0.9) * np.minimum(1, t / 0.03)
    sub = np.sin(2 * np.pi * np.cumsum(55 * np.exp(-t * 3) + 30) / SR) * np.exp(-t * 1.4)
    return (out * 0.5 + sub) * amp


def riser(dur=2.0, amp=0.12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    no = np.random.default_rng(9).standard_normal(n)
    out = np.zeros(n)
    seg = SR // 20
    for i in range(0, n, seg):                                  # sweeping band
        k = i / n
        out[i:i + seg] = lowpass(no[i:i + seg].copy(), 300 + 6000 * k ** 2, 2)
    return out * (t / dur) ** 2 * amp


# ----------------------------------------------------------------------------------------------- harmony
# One key for the whole film (C major / A minor), so every layer can sound together.
CALM = [(48, [60, 64, 67, 71]), (45, [57, 60, 64, 67]), (41, [57, 60, 65, 69]), (43, [55, 59, 62, 67])]   # Cmaj7 Am7 Fmaj7 G
WARM = [(41, [57, 60, 64, 65]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 66]), (45, [57, 60, 64, 69])]   # Fmaj7 C G Am
DARK = [(45, [57, 60, 64]), (41, [57, 60, 65]), (40, [56, 59, 64]), (45, [57, 60, 64])]                  # Am F E Am
SCALE = [0, 2, 4, 7, 9]                                                                                  # pentatonic


def section_layers(t_len, seed):
    """Every layer over the whole length; the mood envelopes decide what is heard when."""
    rng = np.random.default_rng(seed)
    N = int((t_len + 4) * SR)
    L = {k: np.zeros(N) for k in ("piano", "strings", "bells", "night", "epic", "drums")}
    nb = int(t_len / BAR) + 2
    for b in range(nb):
        t0 = b * BAR
        prog = CALM if (b // 8) % 2 == 0 else WARM
        root, ch = prog[b % 4]
        # piano: bass note, slow broken chord, a sparse melody
        add(L["piano"], int(t0 * SR), piano(hz(root), BAR * 0.9, 0.45))
        for i, n in enumerate(ch[:3] if b % 2 else ch[1:]):
            add(L["piano"], int((t0 + BEAT * (0.5 + i * 0.75 + rng.uniform(-0.03, 0.03))) * SR), piano(hz(n), BEAT * 1.5, 0.3))
        if rng.random() < 0.8:
            mel = 72 + 12 * (rng.random() < 0.25)
            for k in range(rng.integers(1, 4)):
                deg = SCALE[rng.integers(0, 5)]
                tt = t0 + BEAT * (2 + k * rng.choice([0.5, 1.0]))
                add(L["piano"], int(tt * SR), piano(hz(mel + deg), BEAT, 0.33 + 0.1 * rng.random()))
        # strings pad
        for n in ch:
            add(L["strings"], int(t0 * SR), strings(hz(n), BAR * 1.02, amp=0.035))
        add(L["strings"], int(t0 * SR), strings(hz(root), BAR * 1.02, amp=0.05, bright=600))
        # bells sparkle (adventure)
        for k in range(4):
            if rng.random() < 0.45:
                add(L["bells"], int((t0 + BEAT * (k + 0.5)) * SR), bell(hz(84 + SCALE[rng.integers(0, 5)]), 0.03))
        # night: low piano + dark strings drone
        droot, dch = DARK[b % 4]
        add(L["night"], int(t0 * SR), strings(hz(droot - 12), BAR * 1.05, amp=0.07, att=2.0, bright=380))
        add(L["night"], int(t0 * SR), strings(hz(dch[2] - 12), BAR * 1.05, amp=0.03, att=2.0, bright=500))
        if b % 2 == 0:
            add(L["night"], int((t0 + BEAT * 1.5) * SR), piano(hz(dch[rng.integers(0, 3)] + 12), BEAT * 2, 0.22))
        # epic: 8th-note string ostinato, brass stabs, taiko
        for k in range(8):
            n = droot - 12 + (12 if k % 4 == 3 else 0)
            add(L["epic"], int((t0 + k * BEAT / 2) * SR), stab([hz(n), hz(n + 12)], dur=BEAT * 0.3, amp=0.09, bright=1800))
        add(L["epic"], int(t0 * SR), stab([hz(x - 12) for x in dch], dur=BEAT * 1.6, amp=0.1, bright=1200))
        add(L["epic"], int(t0 * SR), strings(hz(droot - 24), BAR, amp=0.08, att=0.3, bright=300))
        for k, a in ((0, 0.55), (1.5, 0.35), (2, 0.5), (3, 0.3), (3.5, 0.4)):
            add(L["drums"], int((t0 + k * BEAT) * SR), taiko(a * 0.5, f0=58 if k in (0, 2) else 80))
    return L


GAINS = {   # mood: layer gains
    "calm":      dict(piano=1.0, strings=0.7),
    "village":   dict(piano=1.0, strings=0.9, bells=0.6),
    "adventure": dict(piano=0.9, strings=1.0, bells=1.0, drums=0.35),
    "night":     dict(night=1.0, piano=0.15),
    "tense":     dict(night=0.8, epic=0.55, drums=0.35),
    "danger":    dict(epic=1.0, drums=1.0, night=0.4),
    "hit":       dict(night=0.4),
    "silence":   dict(),
}
REVERB = dict(piano=0.45, strings=0.35, bells=0.6, night=0.5, epic=0.25, drums=0.2)


def build(score, seed=7):
    T = float(score["length"])
    secs = score["sections"]
    L = section_layers(T, seed)
    N = int(T * SR)
    t = np.arange(N) / SR
    mix = np.zeros(N)
    for name, sig in L.items():
        sig = sig[:N + int(3.5 * SR)]
        wet = reverb(sig, secs=3.4 if name != "drums" else 1.8, seed=hash(name) % 1000)
        sig = (sig * (1 - REVERB[name] * 0.5) + wet * REVERB[name] * 1.6)[:N]
        g = np.zeros(N)
        for a, b, mood in secs:
            gv = GAINS.get(mood, {}).get(name, 0.0)
            if gv:
                ia, ib = int(a * SR), int(b * SR)
                g[ia:ib] = gv
        k = int(1.6 * SR)                               # smooth mood changes
        for _ in range(2):                              # two box filters ~ a hann window, O(N)
            h = k // 2
            c = np.concatenate([[0.0], np.cumsum(np.pad(g, (h, h), mode="edge"))])
            g = (c[2 * h:2 * h + N] - c[:N]) / (2 * h)
        mix += sig * g
    # hits: braaam + riser into it
    for a, b, mood in secs:
        if mood == "hit":
            add(mix, int((a - 1.8) * SR), riser(1.8, 0.10))
            add(mix, int(a * SR), braam(0.38, min(5.0, (b - a) + 3.0)))
    # gentle start and end
    fi, fo = int(1.5 * SR), int(3.0 * SR)
    mix[:fi] *= np.linspace(0, 1, fi)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = highpass(mix, 30)
    mix = np.tanh(mix * 1.6) / 1.6
    peak = np.max(np.abs(mix)) + 1e-9
    mix *= 0.89 / peak
    st = np.stack([mix, np.roll(mix, int(0.011 * SR)) * 0.96 + mix * 0.04], axis=1)   # a little width
    return st


if __name__ == "__main__":
    out, spec = sys.argv[1], sys.argv[2]
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
    score = json.load(open(spec))
    st = build(score, seed)
    sf.write(out, st, SR)
    print(f"score2: {out} {len(st) / SR:.1f}s")
