# Narra o roteiro parágrafo a parágrafo (Kokoro bm_george) com pausa entre parágrafos.
import sys, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
txt, out, voz, vel = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
D = "/tmp/kokoro"; vp = os.path.join(D, "voices.npz")
if not os.path.exists(vp):
    np.savez(vp, **{f[:-4]: np.fromfile(os.path.join(D, f), dtype=np.float32).reshape(-1, 1, 256) for f in os.listdir(D) if f.endswith(".bin")})
k = Kokoro(os.path.join(D, "model.onnx"), vp); partes = []; sr = 24000
for i, par in enumerate([p.strip() for p in open(txt).read().split("\n") if p.strip()]):
    a, sr = k.create(par, voice=voz, speed=vel, lang="en-gb"); partes += [a, np.zeros(int(sr * float(os.environ.get("PAUSA", "0.6"))), np.float32)]; print(i, round(len(a) / sr, 1), flush=True)
sf.write(out, np.concatenate([np.zeros(int(sr * 0.3), np.float32)] + partes), sr); print("fim", out)
