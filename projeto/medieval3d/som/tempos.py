# Tempo de cada palavra do roteiro: faster-whisper (palavras com tempo) alinhado ao texto do roteiro com difflib.
import json, re, sys, difflib, wave, numpy as np
from faster_whisper import WhisperModel
aud, rot, out = sys.argv[1], sys.argv[2], sys.argv[3]
w = wave.open(aud); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
if sr != 16000:
    n = int(len(x) * 16000 / sr); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
m = WhisperModel("small", device="cpu", compute_type="int8")
segs, _ = m.transcribe(x, language=(sys.argv[4] if len(sys.argv) > 4 else "pt"), word_timestamps=True)
ws = [(p.word.strip(), p.start, p.end) for s in segs for p in s.words]
norm = lambda s: re.sub(r"[^\wáéíóúâêôãõç]", "", s.lower())
script = open(rot).read().split()
sm = difflib.SequenceMatcher(a=[norm(s) for s in script], b=[norm(a) for a, _, _ in ws], autojunk=False)
res = [None] * len(script)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
        for k in range(i2 - i1): res[i1 + k] = [ws[j1 + k][1], ws[j1 + k][2]]
    elif tag == "replace":
        s0, e0 = ws[j1][1], ws[j2 - 1][2]
        for k in range(i2 - i1): res[i1 + k] = [s0 + (e0 - s0) * k / (i2 - i1), s0 + (e0 - s0) * (k + 1) / (i2 - i1)]
for i in range(len(res)):  # buracos: entre vizinhos
    if res[i] is None:
        a = res[i - 1][1] if i and res[i - 1] else 0
        b = next((r[0] for r in res[i + 1:] if r), a + 0.3); res[i] = [a, b]
json.dump([{"w": s, "s": round(r[0], 3), "e": round(r[1], 3)} for s, r in zip(script, res)], open(out, "w"), ensure_ascii=False, indent=0)
print(" ".join(a for a, _, _ in ws))
