"""Long films: build the make_score2 score one section at a time (each a short score of its own mood) and join
them with crossfades. Memory and time stay small whatever the length.
    python tools/score_long.py <out.wav> <score.json> [seed]"""
import json, os, sys
import numpy as np
import soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_score2 as M

XF = 2.0
out, spec = sys.argv[1], sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
score = json.load(open(spec))
SR = M.SR
total = np.zeros((int((score["length"] + 4) * SR), 2))
for k, (a, b, mood) in enumerate(score["sections"]):
    ln = (b - a) + XF
    M.score = {"length": ln, "sections": [[0, ln, mood]]}
    st = M.build(M.score, seed + k)
    st *= 0.9 if mood in ("calm", "night") else 1.0
    i0 = int(max(0, a - XF / 2) * SR)
    n = min(len(st), len(total) - i0)
    total[i0:i0 + n] += st[:n]
    print(f"section {k} {mood} {ln:.0f}s", flush=True)
total = total[:int(score["length"] * SR)]
total *= 0.89 / (np.abs(total).max() + 1e-9)
sf.write(out, total, SR)
print(f"score: {out} {len(total) / SR:.1f}s")
