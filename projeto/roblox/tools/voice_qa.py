"""Check every narration sentence with whisper (pt): flags sentences whose transcript differs a lot from the
script (stutter, cut word, garbage).   python tools/voice_qa.py <slug> -> videos/<slug>/audio/voice_qa.json"""
import difflib, json, os, re, sys, unicodedata
from faster_whisper import WhisperModel
import soundfile as sf
slug = sys.argv[1]
adir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "videos", slug, "audio")
S = json.load(open(os.path.join(adir, "sentences.json")))
m = WhisperModel("small", device="cpu", compute_type="int8")
def norm(s):
    s = unicodedata.normalize("NFKD", s.lower()); s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]", " ", s).split()
out = []
for s in S:
    a, sr = sf.read(os.path.join(adir, "sent", s.get("file", f"{s['i']:04d}.wav")), dtype="float32")
    import numpy as np
    a16 = np.interp(np.arange(int(len(a) * 16000 / sr)) * sr / 16000, np.arange(len(a)), a).astype(np.float32)
    segs, _ = m.transcribe(a16, language="pt", beam_size=1)
    txt = " ".join(x.text for x in segs)
    r = difflib.SequenceMatcher(None, norm(s["text"]), norm(txt)).ratio()
    out.append(dict(i=s["i"], ratio=round(r, 2), text=s["text"], heard=txt.strip()))
    if r < 0.75:
        print(f"{s['i']:4d} {r:.2f} | {s['text']} | {txt.strip()}", flush=True)
json.dump(out, open(os.path.join(adir, "voice_qa.json"), "w"), ensure_ascii=False, indent=0)
print("qa done", sum(o["ratio"] < 0.75 for o in out), "flagged of", len(out))
