# Junta as frases com pausas, acelera 7% e gera voz.wav + tempos das frases.
import json, subprocess, numpy as np, wave
PAUSA = [0.3, 0.5, 0.45, 0.3, 0.45, 0.4, 0.4, 0.45, 0.55, 0.35, 0.4, 0.35, 0.4, 0.3, 0.35]
SR = 44100; t = 0.25; partes = []; tempos = []
for i, p in enumerate(PAUSA):
    w = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f"frases/{i:02d}.wav", "-af", "atempo=1.07", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
    a = np.frombuffer(w, np.float32)
    tempos.append([round(t, 3), round(t + len(a) / SR, 3)])
    partes.append((t, a)); t += len(a) / SR + p
DUR = round(t + 1.2, 2)
out = np.zeros(int(DUR * SR), np.float32)
for s, a in partes: out[int(s * SR):int(s * SR) + len(a)] += a
wv = wave.open("voz.wav", "wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); wv.close()
json.dump({"dur": DUR, "frases": tempos}, open("tempos.json", "w"))
print(DUR); print(tempos)
