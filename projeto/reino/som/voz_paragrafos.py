# Narra o roteiro parágrafo a parágrafo (Kokoro pm_santa, voz brasileira escolhida pelo usuário) com pausa entre parágrafos.
# Uso: python3 som/voz_paragrafos.py roteiro_pt.txt som/voz_bruta.wav bm_george 0.9 [n_paragrafos]
import sys, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
txt, out, voz, vel = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); lim = int(sys.argv[5]) if len(sys.argv) > 5 else 10**9
D = "/tmp/kokoro"; vp = os.path.join(D, "voices.npz")
if not os.path.exists(vp):
    np.savez(vp, **{f[:-4]: np.fromfile(os.path.join(D, f), dtype=np.float32).reshape(-1, 1, 256) for f in os.listdir(D) if f.endswith(".bin")})
k = Kokoro(os.path.join(D, "model.onnx"), vp); partes = []; sr = 24000
pars = [p.strip() for p in open(txt).read().split("\n") if p.strip()][:lim]
for i, par in enumerate(pars):
    dia = par.startswith("Dia ") and len(par.split()) <= 4
    a, sr = k.create(par, voice=voz, speed=vel * (0.92 if dia else 1), lang="pt-br")
    partes += [a, np.zeros(int(sr * (0.9 if dia else 0.55)), np.float32)]; print(i, round(len(a) / sr, 1), flush=True)
sf.write(out, np.concatenate([np.zeros(int(sr * 0.3), np.float32)] + partes), sr); print("fim", out)
