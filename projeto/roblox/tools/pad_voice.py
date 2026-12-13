"""Insert silence around chapter headings ("Dia um.") so a title card has room, and shift the word timings.
    python tools/pad_voice.py <slug> [pre=0.5] [post=0.9] [pattern=^Dia ]
rewrites videos/<slug>/audio/voice.wav, words.json, sentences.json (originals kept as *_unpadded)."""
import json, os, re, shutil, sys
import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
slug = sys.argv[1]
pre = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
post = float(sys.argv[3]) if len(sys.argv) > 3 else 0.9
pat = re.compile(sys.argv[4] if len(sys.argv) > 4 else r"^Dia ")
ad = os.path.join(ROOT, "videos", slug, "audio")
for f in ("voice.wav", "words.json", "sentences.json"):
    b = os.path.join(ad, f.replace(".", "_unpadded."))
    if not os.path.exists(b):
        shutil.copyfile(os.path.join(ad, f), b)
a, sr = sf.read(os.path.join(ad, "voice_unpadded.wav"))
W = json.load(open(os.path.join(ad, "words_unpadded.json")))
S = json.load(open(os.path.join(ad, "sentences_unpadded.json")))
mono = a.mean(1) if a.ndim > 1 else a


def quiet(t, r=0.18):
    """Quietest 20 ms point near t (the aligner's word edges can be off by ~0.1 s)."""
    best, bt = 9, max(0.0, t)
    for k in np.arange(max(0.0, t - r), t + r, 0.01):
        i = int(k * sr); e = float(np.sqrt((mono[max(0, i - int(0.01 * sr)):i + int(0.01 * sr)] ** 2).mean()))
        if e < best - 1e-4:
            best, bt = e, k
    return bt


ins = []                                  # (time in original audio, seconds of silence)
for j, s in enumerate(S):
    if pat.search(s["text"]):
        c0 = max(0.0, quiet(s["start"] - 0.05)); c1 = quiet(s["end"] + 0.03)
        ins.append((c0, pre)); ins.append((c1, post))
        for w in W[s["words"][0]:s["words"][1] + 1]:
            w["start"] = max(w["start"], c0 + 0.01); w["end"] = min(w["end"], c1 - 0.01)
        if j + 1 < len(S):
            nxt = S[j + 1]; w = W[nxt["words"][0]]
            w["start"] = max(w["start"], c1 + 0.01); nxt["start"] = max(nxt["start"], c1 + 0.01)
        s["start"] = max(s["start"], c0 + 0.01); s["end"] = min(s["end"], c1 - 0.01)
ins.sort()


def shift(t):
    return t + sum(d for at, d in ins if at <= t)


pieces, last = [], 0
for at, d in ins:
    k = int(at * sr)
    pieces += [a[last:k], np.zeros((int(d * sr),) + a.shape[1:])]
    last = k
pieces.append(a[last:])
sf.write(os.path.join(ad, "voice.wav"), np.concatenate(pieces), sr)
FPS = 30
for w in W:
    w["start"], w["end"] = round(shift(w["start"]), 3), round(shift(w["end"]), 3)
for s in S:
    s["start"], s["end"] = round(shift(s["start"]), 3), round(shift(s["end"]), 3)
    s["startFrame"], s["endFrame"] = int(round(s["start"] * FPS)), int(round(s["end"] * FPS))
json.dump(W, open(os.path.join(ad, "words.json"), "w"), ensure_ascii=False, indent=1)
json.dump(S, open(os.path.join(ad, "sentences.json"), "w"), ensure_ascii=False, indent=1)
print(f"padded {len(ins) // 2} headings, voice now {len(np.concatenate(pieces)) / sr:.2f}s")
