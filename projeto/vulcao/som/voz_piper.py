# Narração com voz brasileira nativa (Piper pt_BR jeff, escolhida pelo usuário). Uso: python3 som/voz_piper.py roteiro.txt saida.wav modelo.onnx 1.05 [n_paragrafos]
import sys, wave, numpy as np
from piper import PiperVoice
from piper.config import SynthesisConfig
txt, out, modelo, esc = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); lim = int(sys.argv[5]) if len(sys.argv) > 5 else 10**9
v = PiperVoice.load(modelo); sr = v.config.sample_rate; partes = [np.zeros(int(sr * 0.3), np.int16)]
pars = [p.strip() for p in open(txt).read().split("\n") if p.strip()][:lim]
for i, par in enumerate(pars):
    dia = par.startswith("Dia ") and len(par.split()) <= 4
    if dia: par = "Díia, " + par[4:]  # a voz engole o "a" de "Dia"; assim sai "Di-a"
    cfg = SynthesisConfig(length_scale=esc * (1.08 if dia else 1.0), noise_scale=0.6, noise_w_scale=0.8)
    a = np.concatenate([c.audio_int16_array for c in v.synthesize(par, syn_config=cfg)])
    partes += [a, np.zeros(int(sr * (0.9 if dia else 0.5)), np.int16)]; print(i, round(len(a) / sr, 1), flush=True)
w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.concatenate(partes).tobytes()); w.close(); print("fim", out)
