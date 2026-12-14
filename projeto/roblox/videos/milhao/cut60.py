"""Make the 1-minute cut of milhao: remove time ranges from the rendered frames, voice,
music, words and cues -> videos/milhao60/, then run finish.py there and speed the result
to fit TARGET seconds.   python3 videos/milhao/cut60.py"""
import json, os, shutil, subprocess, sys
import numpy as np, soundfile as sf

FPS = 24
TARGET = 60.0
# colour grade: livelier colours, deeper shadows, crisper edges
GRADE = ("eq=saturation=1.3:contrast=1.12:gamma=0.97,vibrance=intensity=0.22,colorbalance=rm=-0.04:rh=-0.05:bh=0.04,"
         "curves=all='0/0 0.22/0.16 0.75/0.8 1/1',unsharp=5:5:0.55")
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SRC = os.path.join(ROOT, "videos", "milhao")
DST = os.path.join(ROOT, "videos", "milhao60")
END = 80.4
CUTS = [
    (11.95, 12.55),   # gap before Bia's "Metade?"
    (15.26, 17.36),   # "Ja se passaram seis horas..." (shot 11)
    (26.65, 27.15),   # trim the first suspense hold a little
    (35.04, 41.25),   # Duda / Kenji slipping (shots 23-26)
    (48.70, 49.20),   # trim the finalists suspense hold
    (57.22, 59.10),   # Nina's first "eu tenho medo de altura..." (shot 36)
    (64.24, 66.20),   # Bia: "Voce ja me ofereceu isso, Leo."
    (73.10, 74.10),   # trim the winner suspense hold
]
fr = lambda t: int(t * FPS)   # floor: words start right on the cut points
CUTS = [(fr(a) / FPS, fr(b) / FPS) for a, b in CUTS]


def keep(t):
    return t < END and not any(a <= t < b for a, b in CUTS)


def shift(t):
    return t - sum(min(b, t) - a for a, b in CUTS if t > a)


if os.path.exists(DST):
    shutil.rmtree(DST)
os.makedirs(os.path.join(DST, "audio"))
os.makedirs(os.path.join(DST, "frames"))

# frames (hard links, no copies)
n = 0
nsrc = len(os.listdir(os.path.join(SRC, "frames")))
for i in range(1, nsrc + 1):
    t = (i - 1) / FPS
    if keep(t):
        n += 1
        os.link(os.path.join(SRC, "frames", f"{i:04d}.png"), os.path.join(DST, "frames", f"{n:04d}.png"))
length = n / FPS


def cut_audio(src, dst):
    x, sr = sf.read(src, always_2d=True)
    parts, t0 = [], 0.0
    for a, b in CUTS + [(END, 1e9)]:
        parts.append(x[int(t0 * sr):int(a * sr)].copy())
        t0 = b
    f = int(0.012 * sr)
    for p in parts:   # tiny fades so the joins don't click
        if len(p) > 2 * f:
            p[:f] *= np.linspace(0, 1, f)[:, None]
            p[-f:] *= np.linspace(1, 0, f)[:, None]
    sf.write(dst, np.concatenate(parts), sr)


cut_audio(os.path.join(SRC, "audio", "voice.wav"), os.path.join(DST, "audio", "voice.wav"))
cut_audio(os.path.join(SRC, "trilha.wav"), os.path.join(DST, "trilha.wav"))

words = json.load(open(os.path.join(SRC, "audio", "words.json"), encoding="utf-8"))
nw = []
for w in words:
    if keep(w["start"]):
        nw.append(dict(w, start=round(shift(w["start"]), 3), end=round(shift(min(w["end"], END)), 3)))
json.dump(nw, open(os.path.join(DST, "audio", "words.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)

cues = json.load(open(os.path.join(SRC, "audio", "cues.json")))
nc = [dict(c, t=round(shift(c["t"]), 3)) for c in cues if keep(c["t"])]
json.dump(nc, open(os.path.join(DST, "audio", "cues.json"), "w"), indent=0)

vj = json.load(open(os.path.join(SRC, "video.json")))
vj["length"] = round(length, 3)
json.dump(vj, open(os.path.join(DST, "video.json"), "w"), indent=1)
print(f"{n} frames, {length:.2f}s, {len(nw)} words, {len(nc)} cues")

subprocess.run([sys.executable, os.path.join(ROOT, "tools", "finish.py"), "milhao60",
                "--music", os.path.join(DST, "trilha.wav"), "--music-speed", "1.0", "--music-db", "-9"], check=True, cwd=ROOT)

sp = max(1.0, length / TARGET)
out = os.path.join(DST, "out")
src = os.path.join(out, "final.mp4")
fast = os.path.join(out, "final_1min.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-filter_complex",
                f"[0:v]setpts=PTS/{sp:.4f},fps=30,{GRADE}[v];[0:a]atempo={sp:.4f}[a]", "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", fast], check=True)
print(f"speed x{sp:.3f} -> {fast}")
