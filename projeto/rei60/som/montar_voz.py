# Junta as frases com pausas, acelera 7% e gera voz.wav + tempos das frases.
import json, subprocess, numpy as np, wave
PAUSA = [0.6, 0.6, 0.15, 0.8, 0.5, 0.6, 0.7, 0.35, 0.6, 1.3, 0.6, 0.7, 0.7, 0.3]
SR = 44100; t = 1.8; partes = []; tempos = []
for i, p in enumerate(PAUSA):
    w = subprocess.check_output(["ffmpeg", "-v", "error", "-i", f"frases/{i:02d}.wav", "-af", "atempo=1.06", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"])
    a = np.frombuffer(w, np.float32)
    tempos.append([round(t, 3), round(t + len(a) / SR, 3)])
    partes.append((t, a)); t += len(a) / SR + p
DUR = round(t + 3.2 - PAUSA[-1], 2)
out = np.zeros(int(DUR * SR), np.float32)
for s, a in partes: out[int(s * SR):int(s * SR) + len(a)] += a
wv = wave.open("voz.wav", "wb"); wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes()); wv.close()
json.dump({"dur": DUR, "frases": tempos}, open("tempos.json", "w"))
print(DUR); print(tempos)
