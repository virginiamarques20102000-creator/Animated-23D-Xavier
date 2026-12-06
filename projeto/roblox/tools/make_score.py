"""Original score made by code (no samples, no licence needed), in sections with different moods.
    python tools/make_score.py <out.wav> <score.json>
score.json: {"length": 168.4, "sections": [[0, 23.2, "tense"], [23.2, 26.6, "hit"], [26.6, 37, "calm"], ...]}
moods: tense (minor synth pulse), calm (soft major plucks), adventure (brighter, light beat), night (eerie drone),
       village (warm plucks, a bit faster), danger (low pulse + heartbeat), hit (cut to a deep boom tail), silence.
Sections cross-fade over 0.8 s. Everything is synthesised here from sine/saw waves."""
import json, sys
import numpy as np
import soundfile as sf

SR = 44100


def lowpass(x, cutoff):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x))


def saw(f, t, det=0.0):
    ph = (f * (1 + det)) * t
    return 2 * (ph - np.floor(ph + 0.5))


def tri(f, t):
    ph = f * t
    return 2 * np.abs(2 * (ph - np.floor(ph + 0.5))) - 1


def note(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def pluck(t, f, t0, dur, amp=0.2, decay=3.5):
    m = (t >= t0) & (t < t0 + dur)
    tt = t[m] - t0
    out = np.zeros_like(t)
    out[m] = (np.sin(2 * np.pi * f * t[m]) + 0.35 * np.sin(4 * np.pi * f * t[m]) + 0.12 * tri(3 * f, t[m])) \
        * np.exp(-tt * decay) * np.minimum(1, tt / 0.005) * amp
    return out


def kick(t, t0, amp=0.5):
    m = (t >= t0) & (t < t0 + 0.35)
    tk = t[m] - t0
    f = 110 * np.exp(-tk * 18) + 45
    out = np.zeros_like(t)
    out[m] = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tk * 9) * amp
    return out


def hat(t, t0, amp=0.05, rng=np.random.default_rng(3)):
    m = (t >= t0) & (t < t0 + 0.06)
    out = np.zeros_like(t)
    out[m] = rng.uniform(-1, 1, m.sum()) * np.exp(-(t[m] - t0) * 60) * amp
    return out


def pad(t, chord, t0, t1, amp=0.07, octave=12, det=(-0.004, 0.0, 0.005)):
    m = (t >= t0) & (t < t1)
    tt = t[m] - t0
    env = np.minimum(1, tt / 0.8) * np.minimum(1, (t1 - t0 - tt) / 0.5)
    out = np.zeros_like(t)
    for n in chord:
        for d in det:
            out[m] += saw(note(n + octave), t[m], d) * env * amp
    return out


PROG = {
    "tense": ([(50, 53, 57), (46, 50, 53), (43, 46, 50), (45, 49, 52)], 100),    # Dm Bb Gm A
    "calm": ([(48, 52, 55), (43, 47, 50), (45, 48, 52), (41, 45, 48)], 76),      # C G Am F
    "adventure": ([(43, 47, 50), (50, 54, 57), (40, 43, 47), (48, 52, 55)], 112),  # G D Em C
    "village": ([(41, 45, 48), (48, 52, 55), (50, 53, 57), (46, 50, 53)], 96),    # F C Dm Bb
    "night": ([(45, 48, 52), (41, 45, 48), (40, 43, 47), (45, 48, 52)], 64),      # Am F Em Am
    "danger": ([(40, 43, 47), (41, 44, 48), (40, 43, 47), (39, 43, 46)], 120),    # Em F Em Eb
}


def section(t, mood, t0, t1, seed=1):
    out = np.zeros_like(t)
    if mood in ("silence",):
        return out
    if mood == "hit":
        m = t >= t0
        out[m] = np.sin(2 * np.pi * 36.7 * t[m]) * 0.35 * np.exp(-(t[m] - t0) * 0.9)
        return lowpass(out, 200)
    chords, bpm = PROG[mood]
    beat = 60 / bpm
    bar = beat * 4
    rng = np.random.default_rng(seed)
    k = 0
    s = t0
    while s < t1:
        c = chords[k % 4]
        e = min(t1, s + bar * 2)
        if mood == "tense":
            out += pad(t, c, s, e, 0.07)
            for j in range(16):
                b0 = s + j * beat / 2
                if b0 < e:
                    out += pluck(t, note(c[0] - 12), b0, beat / 2, 0.35, 7)
                    out += pluck(t, note(c[j % 3] + 24), b0, beat / 2, 0.06, 9)
            for j in range(8):
                if s + j * beat < e:
                    out += kick(t, s + j * beat, 0.45 if j % 2 == 0 else 0.25)
        elif mood == "calm":
            out += pad(t, c, s, e, 0.03, octave=0, det=(-0.002, 0.003))
            pat = [0, 1, 2, 1, 0, 2, 1, 2]
            for j in range(8):
                b0 = s + j * beat
                if b0 < e:
                    out += pluck(t, note(c[pat[j]] + 24), b0, beat * 1.5, 0.16, 2.6)
                    if j % 4 == 0:
                        out += pluck(t, note(c[0]), b0, beat * 3, 0.18, 1.2)
            if rng.random() < 0.7:                        # little melody on top
                for j in (1, 3, 6):
                    b0 = s + j * beat + beat / 2
                    if b0 < e:
                        out += pluck(t, note(c[rng.integers(0, 3)] + 36), b0, beat, 0.07, 3.5)
        elif mood in ("adventure", "village"):
            out += pad(t, c, s, e, 0.035, octave=0)
            for j in range(16):
                b0 = s + j * beat / 2
                if b0 < e:
                    out += pluck(t, note(c[(0, 1, 2, 1)[j % 4]] + 24), b0, beat, 0.12, 4.0)
                    if mood == "adventure" and j % 2 == 0:
                        out += hat(t, b0 + beat / 4, 0.04)
            for j in range(8):
                b0 = s + j * beat
                if b0 < e:
                    out += pluck(t, note(c[0] - 12 + (7 if j % 4 == 2 else 0)), b0, beat, 0.28, 3)
                    if mood == "adventure" and j % 2 == 0:
                        out += kick(t, b0, 0.3)
        elif mood == "night":
            out += pad(t, c, s, e, 0.05, octave=-12, det=(-0.006, 0.006))
            for j in range(0, 8, 3):
                b0 = s + j * beat
                if b0 < e:
                    out += pluck(t, note(c[rng.integers(0, 3)] + 36), b0, beat * 2, 0.06, 1.6)
        elif mood == "danger":
            out += pad(t, c, s, e, 0.05, octave=0)
            for j in range(16):
                b0 = s + j * beat / 2
                if b0 < e:
                    out += pluck(t, note(c[0] - 12), b0, beat / 2, 0.38, 8)
            for j in range(8):
                b0 = s + j * beat
                if b0 < e:
                    out += kick(t, b0, 0.5); out += kick(t, b0 + 0.18, 0.3)
        s = e
        k += 1
    return out


def main():
    out_path, spec = sys.argv[1], json.load(open(sys.argv[2]))
    L = float(spec["length"])
    t = np.arange(int(SR * L)) / SR
    mix = np.zeros_like(t)
    X = 0.8
    for i, (a, b, mood) in enumerate(spec["sections"]):
        s = section(t, mood, a, b + X, seed=i)
        g = np.clip((t - a + X / 2) / X, 0, 1) * np.clip((b + X / 2 - t) / X, 0, 1)
        if mood == "hit":
            g = (t >= a).astype(float) * np.clip((b + X / 2 - t) / X, 0, 1)
        mix += s * g
    mix = lowpass(mix, 6000)
    mix *= 0.85 / max(1e-6, np.abs(mix).max())
    fade = np.minimum(1, t / 0.4) * np.minimum(1, (L - t) / 1.0)
    st = np.stack([mix * fade, np.roll(mix, 220) * fade], 1)
    sf.write(out_path, st, SR)
    print(out_path, f"{L:.1f}s, {len(spec['sections'])} sections")


if __name__ == "__main__":
    main()
