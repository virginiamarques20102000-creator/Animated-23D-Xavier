# Narração com Kokoro (pesos Apache 2.0, uso comercial livre), offline na CPU.
# Uso: python3 som/kokoro_voz.py roteiro.txt saida.wav bm_george [velocidade] [lang]
import sys, os, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
txt, out, voz = sys.argv[1], sys.argv[2], sys.argv[3]
vel = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
lang = sys.argv[5] if len(sys.argv) > 5 else ("en-gb" if voz.startswith("b") else "en-us")
D = "/tmp/kokoro"
vp = os.path.join(D, "voices.npz")
if not os.path.exists(vp):  # junta os .bin (float32 510x1x256) num npz, que é o que o kokoro-onnx lê
    np.savez(vp, **{f[:-4]: np.fromfile(os.path.join(D, f), dtype=np.float32).reshape(-1, 1, 256) for f in os.listdir(D) if f.endswith(".bin")})
k = Kokoro(os.path.join(D, "model.onnx"), vp)
audio, sr = k.create(open(txt).read().strip(), voice=voz, speed=vel, lang=lang)
sf.write(out, audio, sr); print(out, sr, round(len(audio) / sr, 2), "s")
