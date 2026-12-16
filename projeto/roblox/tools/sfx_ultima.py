"""Horror sound effects + dark music bed for "A Ultima Mulher", all synthesized with numpy (no licence needed).
    python tools/sfx_ultima.py                 -> sfx/<name>.wav (+ pack.json gains)
    python tools/sfx_ultima.py music OUT SECS  -> dark ambient bed (drone, music box in A minor, pulse)"""
import json, os, sys
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX = os.path.join(ROOT, "sfx")
SR = 48000
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.2, shape=3.0):
    e = np.ones(n)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    tt = np.arange(n) / SR
    return e * np.exp(-tt / max(r, 1e-3) * 1.0) ** (shape / 3)


def lp(x, cut):
    """One-pole low-pass (cut in Hz), applied twice."""
    a = np.exp(-2 * np.pi * cut / SR)
    for _ in range(2):
        y = np.zeros_like(x); acc = 0.0
        for i in range(len(x)):
            acc = (1 - a) * x[i] + a * acc; y[i] = acc
        x = y
    return x


def lp_fast(x, cut):
    # FFT brick-ish low-pass, fine for effects
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cut) ** 4)
    return np.fft.irfft(X, len(x))


def hp_fast(x, cut):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (cut / np.maximum(f, 1)) ** 4)
    return np.fft.irfft(X, len(x))


def bp_fast(x, f0, q=4.0):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (q * (f / f0 - f0 / np.maximum(f, 1))) ** 2)
    return np.fft.irfft(X, len(x))


def reverb(x, secs=1.8, mix=0.35, damp=3000):
    n = int(secs * SR)
    ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / SR * (6.9 / secs))
    ir = lp_fast(ir, damp); ir /= np.abs(ir).sum() ** 0.5 * 8
    wet = np.convolve(x, ir)[:len(x) + n]
    out = np.zeros(len(wet)); out[:len(x)] = x * (1 - mix)
    return out + wet * mix


def norm(x, peak=0.9):
    m = np.abs(x).max()
    return x / m * peak if m > 0 else x


def save(name, x, gain=None, stereo=True):
    x = norm(np.asarray(x, np.float64))
    if stereo:
        x = np.stack([x, x], 1)
    sf.write(os.path.join(SFX, name + ".wav"), x.astype(np.float32), SR)
    pj = os.path.join(SFX, "pack.json")
    pack = json.load(open(pj))
    if gain is not None:
        pack[name] = {"gain": gain}
    json.dump(pack, open(pj, "w"), indent=2)


# ---------------------------------------------------------------- effects
def make_all():
    # deep sub boom (rule title hits)
    t = t_(2.5)
    f = 55 * np.exp(-t * 1.2) + 28
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6)
    x += lp_fast(rng.normal(0, 1, len(t)), 200) * np.exp(-t * 6) * 0.6
    save("boom_low", reverb(x, 2.5, 0.3, 800), 2)

    # horror sting: dissonant cluster + scrape, fast attack
    t = t_(2.2)
    x = np.zeros(len(t))
    for fr in (233.1, 246.9, 349.2, 370.0, 466.2, 493.9):
        x += np.sin(2 * np.pi * fr * t * (1 + 0.003 * np.sin(2 * np.pi * 5 * t))) * np.exp(-t * 1.5)
    scrape = bp_fast(rng.normal(0, 1, len(t)), 2400, 3) * np.exp(-t * 3)
    x = x * 0.25 + scrape * 0.8
    x[:int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
    save("sting", reverb(x, 2.0, 0.35), 0)

    # hit (impact for crash zooms)
    t = t_(1.2)
    x = np.sin(2 * np.pi * (90 * np.exp(-t * 8) + 40) * t) * np.exp(-t * 5) + lp_fast(rng.normal(0, 1, len(t)), 1500) * np.exp(-t * 18)
    save("hit", reverb(x, 1.2, 0.25), 0)

    # low drone swell
    t = t_(5.0)
    x = sum(np.sin(2 * np.pi * fr * t + k) for k, fr in enumerate((55, 55.4, 82.4, 110.3)))
    x *= np.minimum(t / 1.8, 1) * np.minimum((5 - t) / 1.0, 1)
    x += lp_fast(rng.normal(0, 1, len(t)), 300) * 0.2 * np.minimum(t / 2, 1)
    save("drone", x, -3)

    # heartbeat x4 (lub-dub)
    t = t_(3.2); x = np.zeros(len(t))
    for k in range(4):
        for dt, amp in ((0.0, 1.0), (0.22, 0.7)):
            s0 = int((k * 0.78 + dt) * SR); tt = t_(0.25)
            beat = np.sin(2 * np.pi * (60 * np.exp(-tt * 10) + 35) * tt) * np.exp(-tt * 18) * amp
            x[s0:s0 + len(beat)] += beat[:len(x) - s0]
    save("heartbeat", lp_fast(x, 180), 2)

    # whistle: two-note lilting tune, breathy
    t = t_(1.6)
    f = np.where(t < 0.55, 1250 + 150 * np.sin(2 * np.pi * 3 * t), np.where(t < 0.8, 1450, 1150 - 120 * (t - 0.8)))
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.008 * np.sin(2 * np.pi * 6 * t))) / SR
    x = np.sin(ph) * (0.8 + 0.2 * np.sin(2 * np.pi * 4 * t))
    x += bp_fast(rng.normal(0, 1, len(t)), 1300, 6) * 0.25
    e = np.minimum(t / 0.06, 1) * np.minimum((1.6 - t) / 0.3, 1)
    e *= np.where((t > 0.52) & (t < 0.6), 0.25, 1)
    save("whistle", reverb(x * e, 1.6, 0.4, 5000), -1)

    # creak (wood / neck crack)
    t = t_(0.9)
    f = 140 + 60 * np.sin(2 * np.pi * 1.2 * t)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.97).astype(float)
    x = bp_fast(pulses + rng.normal(0, 0.05, len(t)), 900, 2) * np.minimum(t / 0.05, 1) * np.exp(-t * 2)
    save("creak", reverb(x, 0.8, 0.2), -4)

    # TV static + click on
    t = t_(1.2)
    save("static", hp_fast(rng.normal(0, 1, len(t)), 2000) * np.exp(-t * 1.0), -8)
    t = t_(0.5)
    news = np.zeros(len(t_(1.8)))
    for k, fr in enumerate((880, 1174.7, 1318.5)):          # news jingle stab
        tt = t_(0.5); s0 = int(k * 0.18 * SR)
        tone = (np.sin(2 * np.pi * fr * tt) + 0.4 * np.sin(4 * np.pi * fr * tt)) * np.exp(-tt * 5)
        news[s0:s0 + len(tone)] += tone
    save("news", reverb(news, 1.0, 0.3), -6)

    # stamp (red X)
    t = t_(0.6)
    x = lp_fast(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 25) + np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14)
    save("stamp", x, -2)

    # door slam + car door
    t = t_(1.0)
    x = lp_fast(rng.normal(0, 1, len(t)), 600) * np.exp(-t * 14) + np.sin(2 * np.pi * 55 * t) * np.exp(-t * 9)
    save("door_slam", reverb(x, 1.0, 0.3), 0)
    t = t_(0.8)
    x = lp_fast(rng.normal(0, 1, len(t)), 1800) * np.exp(-t * 22) + np.sin(2 * np.pi * 120 * t) * np.exp(-t * 16) * 0.6
    x[int(0.06 * SR):] += (lp_fast(rng.normal(0, 1, len(t)), 3000) * np.exp(-t * 40))[:len(x) - int(0.06 * SR)] * 0.5
    save("car_door", x, -2)

    # chain rattle
    t = t_(1.6); x = np.zeros(len(t))
    for k in range(26):
        s0 = int(rng.uniform(0, 1.3) * SR); tt = t_(0.12)
        fr = rng.uniform(2500, 5200)
        clk = (np.sin(2 * np.pi * fr * tt) + 0.5 * np.sin(2 * np.pi * fr * 1.47 * tt)) * np.exp(-tt * 60)
        x[s0:s0 + len(clk)] += clk * rng.uniform(0.3, 1)
    save("chain", reverb(x, 0.9, 0.25), -4)

    # drag (body pulled on gravel)
    t = t_(2.5)
    x = bp_fast(rng.normal(0, 1, len(t)), 700, 1.5) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.6 * t) ** 2)
    save("drag", x * np.minimum(t / 0.2, 1) * np.minimum((2.5 - t) / 0.4, 1), -8)

    # power off (electric hum dying)
    t = t_(1.4)
    f = 120 * np.exp(-t * 1.5)
    x = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 2.2) * 0.5
    x += lp_fast(rng.normal(0, 1, len(t)), 3000) * np.exp(-t * 30)
    save("power_off", lp_fast(x, 2500), -6)

    # breaths / voices (soft, non-verbal)
    t = t_(0.7)
    g = bp_fast(rng.normal(0, 1, len(t)), 1100, 2) + bp_fast(rng.normal(0, 1, len(t)), 2600, 3) * 0.6
    save("gasp_f", g * np.minimum(t / 0.03, 1) * np.exp(-t * 4.5), -4)
    t = t_(1.3)
    y = bp_fast(rng.normal(0, 1, len(t)), 700, 2.5) * np.sin(np.pi * t / 1.3) ** 2
    y += np.sin(2 * np.pi * (330 - 60 * t) * t) * 0.15 * np.sin(np.pi * t / 1.3)
    save("yawn_f", y, -8)
    t = t_(1.0)
    save("shh", hp_fast(rng.normal(0, 1, len(t)), 2800) * np.sin(np.pi * t / 1.0) ** 0.5, -6)
    t = t_(1.6)                     # distant scream: formant tone with vibrato, far away
    f0 = 520 + 80 * np.sin(2 * np.pi * 0.8 * t) + 12 * np.sin(2 * np.pi * 6.5 * t)
    src = np.sign(np.sin(2 * np.pi * np.cumsum(f0) / SR))
    v = bp_fast(src, 900, 3) + bp_fast(src, 2400, 4) * 0.5
    v *= np.minimum(t / 0.1, 1) * np.minimum((1.6 - t) / 0.5, 1)
    save("scream_far", reverb(lp_fast(v, 2500), 2.5, 0.6), -10)


# ---------------------------------------------------------------- music
def music(out, secs):
    n = int(secs * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    # drone: A1 + E2, slowly beating
    for fr, a in ((55.0, 0.5), (55.3, 0.4), (82.4, 0.25), (110.2, 0.12)):
        x += a * np.sin(2 * np.pi * fr * t + 0.3 * np.sin(2 * np.pi * 0.07 * t))
    x = lp_fast(x, 400)
    pad = lp_fast(rng.normal(0, 1, n), 250) * 0.08 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t))
    x += pad
    # music box melody in A minor, slightly out of tune, sparse
    mel = [("A5", 0), ("C6", 0.5), ("E6", 1.0), ("F6", 1.5), ("E6", 2.0), ("C6", 3.0), ("B5", 3.5), ("G#5", 4.0),
           ("A5", 6.0), ("E5", 6.5), ("F5", 7.0), ("E5", 7.5), ("D#5", 8.0)]
    freq = {"A5": 880, "C6": 1046.5, "E6": 1318.5, "F6": 1396.9, "B5": 987.8, "G#5": 830.6, "E5": 659.3,
            "F5": 698.5, "D#5": 622.3}
    box = np.zeros(n)
    loop = 9.6
    k = 0
    while k * loop < secs:
        for nm, at in mel:
            s0 = int((k * loop + at + 0.6) * SR)
            if s0 >= n:
                break
            tt = t_(2.0); fr = freq[nm] * (1 + rng.uniform(-0.004, 0.004))
            tone = (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(2 * np.pi * fr * 2.01 * tt) +
                    0.12 * np.sin(2 * np.pi * fr * 3.03 * tt)) * np.exp(-tt * 2.6)
            e = min(len(tone), n - s0); box[s0:s0 + e] += tone[:e] * 0.18
        k += 1
    box = reverb(box, 2.8, 0.5, 4000)[:n]
    # a slow pulse in the second half (tension)
    pulse = np.zeros(n)
    for b in np.arange(secs * 0.62, secs - 3, 0.85):
        s0 = int(b * SR); tt = t_(0.3)
        p = np.sin(2 * np.pi * (55 * np.exp(-tt * 9) + 32) * tt) * np.exp(-tt * 14)
        pulse[s0:s0 + len(p)] += p[:n - s0] * 0.6
    mixx = x * 0.7 + box + lp_fast(pulse, 160)
    mixx *= np.minimum(t / 1.5, 1) * np.minimum((secs - t) / 2.0, 1)
    mixx = norm(mixx, 0.85)
    sf.write(out, np.stack([mixx, mixx], 1).astype(np.float32), SR)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "music":
        music(sys.argv[2], float(sys.argv[3]))
    else:
        make_all()
    print("ok")
