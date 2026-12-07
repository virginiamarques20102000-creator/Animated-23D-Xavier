"""Glitch-free narration: Kokoro reads ONE SENTENCE AT A TIME (long inputs get split by the model at random
token counts, which is what made words stutter, clip or run together), every sentence is trimmed, faded,
loudness-matched and checked (too long / too short for its word count -> read again at another speed),
then the sentences are joined with fixed pauses. Timing comes straight from the cut points, no whisper.

    python tools/voice_sentences.py <slug> [voice] [speed]

reads  videos/<slug>/script.txt   one sentence or tag per line:  @day 12 | @phase 3 O REINO DE GELO | @intro |
                                  @outro | @pause 0.8   (other lines are spoken; # = comment)
       videos/<slug>/pron.json    {"Warden": "Uórdem"}  how to SAY a word (case-insensitive, whole word)
writes videos/<slug>/audio/voice.wav (48 kHz mono) + voice.m4a
       videos/<slug>/audio/sentences.json  [{i, text, start, end, day, phase, tag}]
       videos/<slug>/audio/sent/NNNN.wav   cache (a sentence is only read again if its text changed)"""
import json, os, re, subprocess, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit  # noqa: E402

SR_OUT = 48000
GAP = 0.30          # pause between sentences
GAP_DAY = 0.55      # pause before a new day
GAP_PHASE = 1.8     # pause before a new phase
TARGET_RMS = 0.085


def load_kokoro(voice):
    cache = os.path.join(os.path.expanduser("~"), ".cache", "kokoro")
    vp = os.path.join(cache, f"voices_{voice}.npz")
    if not os.path.exists(vp):
        np.savez(vp, **{voice: np.fromfile(os.path.join(cache, voice + ".bin"), dtype=np.float32).reshape(-1, 1, 256)})
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(cache, "model.onnx"), vp)


def trim(a, sr):
    """Cut leading/trailing silence and breath noise; soft edges so nothing clicks."""
    win = int(sr * 0.01)
    n = len(a) // win
    if n < 3:
        return a
    rms = np.sqrt((a[:n * win].reshape(n, win) ** 2).mean(1) + 1e-12)
    thr = max(rms.max() * 0.06, 0.004)
    on = np.where(rms > thr)[0]
    if not len(on):
        return a
    s = max(0, (on[0] - 2) * win)
    e = min(len(a), (on[-1] + 4) * win)
    a = a[s:e].copy()
    fi, fo = int(sr * 0.012), int(sr * 0.04)
    a[:fi] *= np.linspace(0, 1, fi)
    a[-fo:] *= np.linspace(1, 0, fo)
    return a


def level(a):
    r = np.sqrt((a ** 2).mean() + 1e-12)
    a = a * (TARGET_RMS / r)
    pk = np.abs(a).max()
    return a * (0.95 / pk) if pk > 0.95 else a


def say(k, text, voice, speed, pron):
    spoken = text
    for a, b in pron.items():
        spoken = re.sub(r"(?<!\w)" + re.escape(a) + r"(?!\w)", b, spoken, flags=re.I)
    words = max(1, len(text.split()))
    best = None
    for sp in (speed, speed * 0.97, speed * 1.03):
        audio, sr = k.create(spoken, voice=voice, speed=sp, lang="pt-br")
        a = trim(np.asarray(audio, np.float32), sr)
        dur = len(a) / sr
        per = dur / words
        ok = 0.17 < per < 0.75 or words <= 2
        score = abs(per - 0.38)
        if best is None or score < best[0]:
            best = (score, a, sr)
        if ok:
            return a, sr
    return best[1], best[2]


def resample(a, sr):
    if sr == SR_OUT:
        return a
    x = np.arange(int(len(a) * SR_OUT / sr)) * sr / SR_OUT
    return np.interp(x, np.arange(len(a)), a).astype(np.float32)


def main():
    slug = sys.argv[1]
    voice = sys.argv[2] if len(sys.argv) > 2 else "pm_santa"
    speed = float(sys.argv[3]) if len(sys.argv) > 3 else 0.9
    vdir = os.path.join(kit.STUDIO, "videos", slug)
    adir = os.path.join(vdir, "audio"); cdir = os.path.join(adir, "sent")
    os.makedirs(cdir, exist_ok=True)
    pp = os.path.join(vdir, "pron.json")
    pron = json.load(open(pp, encoding="utf-8")) if os.path.exists(pp) else {}
    pron = dict(sorted(pron.items(), key=lambda kv: -len(kv[0])))
    import soundfile as sf
    k = None
    day, phase, tag = 0, "", "intro"
    pending_gap = 0.0
    out, sents, t = [], [], 0.0
    idx = 0
    for raw in open(os.path.join(vdir, "script.txt"), encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("@"):
            parts = line[1:].split(None, 1)
            if parts[0] == "day":
                day, tag = int(parts[1]), "day"; pending_gap = max(pending_gap, GAP_DAY)
            elif parts[0] == "phase":
                phase = parts[1]; pending_gap = max(pending_gap, GAP_PHASE)
            elif parts[0] in ("intro", "outro"):
                tag = parts[0]; pending_gap = max(pending_gap, GAP_PHASE)
            elif parts[0] == "pause":
                pending_gap = max(pending_gap, float(parts[1]))
            continue
        key = f"{voice}|{speed}|{json.dumps(pron, ensure_ascii=False)}|{line}"
        import hashlib
        cp = os.path.join(cdir, hashlib.md5(key.encode("utf-8")).hexdigest()[:16] + ".wav")
        tp = cp + ".txt"
        if os.path.exists(cp) and os.path.exists(tp) and open(tp, encoding="utf-8").read() == key:
            a, sr = sf.read(cp, dtype="float32")
        else:
            k = k or load_kokoro(voice)
            a, sr = say(k, line, voice, speed, pron)
            a = resample(level(a), sr); sr = SR_OUT
            sf.write(cp, a, sr); open(tp, "w", encoding="utf-8").write(key)
            print(f"{idx:4d} {len(a) / sr:5.2f}s  {line[:70]}", flush=True)
        gap = pending_gap if sents else 0.15
        gap = gap or GAP
        out.append(np.zeros(int(gap * SR_OUT), np.float32)); t += gap
        out.append(a)
        sents.append(dict(i=idx, text=line, start=round(t, 3), end=round(t + len(a) / SR_OUT, 3), day=day,
                          phase=phase, tag=tag, file=os.path.basename(cp)))
        t += len(a) / SR_OUT
        pending_gap = 0.0
        idx += 1
    out.append(np.zeros(int(0.6 * SR_OUT), np.float32))
    v = np.concatenate(out)
    wav = os.path.join(adir, "voice.wav")
    sf.write(wav, v, SR_OUT)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-c:a", "aac", "-b:a", "160k",
                    os.path.join(adir, "voice.m4a")], check=True)
    json.dump(sents, open(os.path.join(adir, "sentences.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"voice: {len(sents)} sentences, {len(v) / SR_OUT:.1f}s -> {wav}")


if __name__ == "__main__":
    main()
