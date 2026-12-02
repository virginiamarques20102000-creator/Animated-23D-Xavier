import os, sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = "/tmp/kokoro"; vp = os.path.join(D, "voices.npz")
if not os.path.exists(vp): np.savez(vp, **{f[:-4]: np.fromfile(os.path.join(D, f), dtype=np.float32).reshape(-1, 1, 256) for f in os.listdir(D) if f.endswith(".bin")})
K = Kokoro(os.path.join(D, "model.onnx"), vp); voz = sys.argv[1]; vel = float(sys.argv[2])
FR = ["Quatro caras.", "Uma ilha deserta.", "Trinta dias!", "Relâmpago, Mano Zé, Brutão e o Professor.", "Dia um: construir tudo do zero.", "Dia sete: a comida acabou.", "Dia quinze: uma tempestade destrói o acampamento!", "E no dia trinta, só um sai com o prêmio.", "Quem você acha que ganha? Comenta aí!"]
SR = 24000; partes = []; t = 0.25; tempos = []
partes.append(np.zeros(int(SR * 0.25), np.float32))
for f in FR:
    a, sr = K.create(f, voice=voz, speed=vel, lang="pt-br"); a = a.astype(np.float32); tempos.append([round(t, 2), round(t + len(a) / SR, 2), f]); t += len(a) / SR + 0.18
    partes += [a, np.zeros(int(SR * 0.18), np.float32)]
x = np.concatenate(partes); sf.write("som/narra.wav", x, SR); json.dump(tempos, open("som/tempos.json", "w"), ensure_ascii=False, indent=0); print(round(len(x) / SR, 2))
