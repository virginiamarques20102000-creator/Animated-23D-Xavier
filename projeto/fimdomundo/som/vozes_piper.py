# Voz única (POV) com a Piper pt_BR "cadu" (offline, grátis). Uma fala por arquivo, sem mudar tom nem velocidade.
import json, sys, subprocess, numpy as np, soundfile as sf, os
from piper import PiperVoice, SynthesisConfig
voz = PiperVoice.load("/tmp/piper/pt_BR-cadu-medium.onnx")
cfg = SynthesisConfig(length_scale=1.06, noise_scale=0.6, noise_w_scale=0.75)
falas = json.load(open(sys.argv[1])); os.makedirs("som/falas", exist_ok=True)
for f in os.listdir("som/falas"): os.remove("som/falas/" + f)
for i, f in enumerate(falas):
    partes = [c.audio_float_array for c in voz.synthesize(f["texto"], syn_config=cfg)]; sr = voz.config.sample_rate
    a = np.concatenate(partes).astype(np.float32); idx = np.where(np.abs(a) > 0.008)[0]; a = a[max(0, idx[0] - 200): idx[-1] + int(0.08 * sr)]
    raw = f"som/falas/{i:02d}_raw.wav"; sf.write(raw, a, sr)
    af = "highpass=f=70,equalizer=f=200:t=q:w=1:g=1.5,equalizer=f=3000:t=q:w=1.2:g=1.5,afade=t=in:d=0.01,afade=t=out:st=%.3f:d=0.06" % (len(a) / sr - 0.06)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", af, "-ar", "48000", f"som/falas/{i:02d}.wav"])
    f["dur"] = round(len(a) / sr, 2); print("%5.1f +%.2f %s" % (f["ini"], f["dur"], f["texto"]))
json.dump(falas, open("som/falas.json", "w"), ensure_ascii=False, indent=1)
