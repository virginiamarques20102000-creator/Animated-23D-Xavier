"""Original background music made by code (no samples, no licence needed): tense minor-key synth bed.
    python tools/make_music.py <out.wav> <seconds> [bpm] [stop_at]
stop_at: the music cuts (with a short tail) at this time, e.g. an explosion."""
import sys
import numpy as np
import soundfile as sf

SR = 44100


def lowpass(x, cutoff):
    a = np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):              # one-pole; fine for a short bed
        acc = (1 - a) * x[i] + a * acc; y[i] = acc
    return y


def saw(f, t, det=0.0):
    ph = (f * (1 + det)) * t
    return 2 * (ph - np.floor(ph + 0.5))


def note(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def main():
    out, dur = sys.argv[1], float(sys.argv[2])
    bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 100
    stop = float(sys.argv[4]) if len(sys.argv) > 4 else None
    t = np.arange(int(SR * dur)) / SR
    beat = 60 / bpm
    bar = beat * 4
    chords = [(50, 53, 57), (46, 50, 53), (43, 46, 50), (45, 49, 52)]   # Dm Bb Gm A
    pad = np.zeros_like(t); bass = np.zeros_like(t); arp = np.zeros_like(t)
    for k in range(int(dur / (bar * 2)) + 1):
        c = chords[k % 4]
        s0, s1 = k * bar * 2, (k + 1) * bar * 2
        m = (t >= s0) & (t < s1)
        tt = t[m] - s0
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (bar * 2 - tt) / 0.3)
        for n in c:
            for det in (-0.004, 0.0, 0.005):
                pad[m] += saw(note(n + 12), t[m], det) * env * 0.08
        for j in range(16):              # eighth-note bass pulse
            b0 = s0 + j * beat / 2
            mb = (t >= b0) & (t < b0 + beat / 2)
            tb = t[mb] - b0
            bass[mb] += saw(note(c[0] - 12), t[mb]) * np.exp(-tb * 7) * 0.5
        for j in range(16):              # sixteenth arpeggio, quiet
            a0 = s0 + j * beat / 2
            ma = (t >= a0) & (t < a0 + beat / 2)
            ta = t[ma] - a0
            arp[ma] += np.sin(2 * np.pi * note(c[j % 3] + 24) * t[ma]) * np.exp(-ta * 9) * 0.12
    pad = lowpass(pad, 900); bass = lowpass(bass, 300)
    kick = np.zeros_like(t)
    for j in range(int(dur / beat) + 1):
        k0 = j * beat
        mk = (t >= k0) & (t < k0 + 0.35)
        tk = t[mk] - k0
        f = 110 * np.exp(-tk * 18) + 45
        kick[mk] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tk * 9) * (0.55 if j % 2 == 0 else 0.3)
    rise = np.clip((t - (dur - 6)) / 6, 0, 1)
    mix = pad * (0.8 + 0.4 * rise) + bass + arp * (0.6 + 0.8 * rise) + kick * (0.6 + 0.6 * rise)
    if stop:
        g = np.where(t < stop, 1.0, np.exp(-(t - stop) * 14))
        mix = mix * g
        drone = np.sin(2 * np.pi * 36.7 * t) * 0.25 * np.clip((t - stop - 0.4) / 0.8, 0, 1)
        mix += lowpass(drone, 200)
    mix *= 0.85 / np.abs(mix).max()
    fade = np.minimum(1, t / 0.4)
    st = np.stack([mix * fade, np.roll(mix, 220) * fade], 1)
    sf.write(out, st, SR)
    print(out, f"{dur:.1f}s")


if __name__ == "__main__":
    main()
