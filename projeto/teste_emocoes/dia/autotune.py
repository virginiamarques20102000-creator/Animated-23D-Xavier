"""Autotune no áudio "Oi, bom dia" (análise e ressíntese com WORLD/pyworld).

Gera:
  bom_dia_autotune.mp3     -> autotune forte (estilo robô/T-Pain), mesmo tempo da fala
  bom_diaaaa_autotune.mp3  -> autotune + "DIAAAA" esticado e cantado numa nota alta
"""
import subprocess, wave, numpy as np, pyworld as pw

SRC = "bom_dia_original.mp3"
TMP = "/tmp/_bd.wav"
FP = 5.0  # ms por frame

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-ac", "1", "-ar", "44100", TMP], check=True)
w = wave.open(TMP); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768

f0, t = pw.harvest(x, sr, frame_period=FP, f0_floor=70, f0_ceil=500)
sp = pw.cheaptrick(x, f0, t, sr)
ap = pw.d4c(x, f0, t, sr)
voz = f0 > 0


def nota(hz):
    return 440 * 2 ** (np.round(12 * np.log2(hz / 440)) / 12)


def salvar(y, nome):
    y = y / (np.abs(y).max() + 1e-9) * 0.9
    tmp = "/tmp/_out.wav"
    with wave.open(tmp, "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
        o.writeframes((y * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp,
                    "-af", "loudnorm=I=-14:TP=-1", "-ar", "44100", "-b:a", "192k", nome], check=True)


# ---------- 1) autotune forte, sem mudar o tempo ----------
alvo = np.zeros_like(f0)
alvo[voz] = nota(f0[voz])
# segura a nota (evita trocar de nota a cada frame) -> filtro de mediana
k = 9
pad = np.pad(alvo, k // 2, mode="edge")
med = np.array([np.median(pad[i:i + k]) for i in range(len(alvo))])
alvo = np.where(voz, np.where(med > 0, med, alvo), 0)
salvar(pw.synthesize(alvo, sp, ap, sr, FP), "bom_dia_autotune.mp3")

# ---------- 2) "Oi, bom DIAAAA" esticado e cantado ----------
# trechos (s): Oi 0-0.30 | bom 0.36-0.60 | di 0.60-0.78 | a 0.78-0.92
fr = lambda s: int(round(s * 1000 / FP))
idx = list(range(0, fr(0.78)))                       # tudo até o "a", no tempo normal
a0, a1 = fr(0.79), fr(0.86)                          # miolo estável da vogal "a"
segurar = fr(1.25)                                   # quanto tempo o "aaaa" dura
idx += list(np.linspace(a0, a1, segurar).round().astype(int))
idx += list(range(a1, len(f0)))                      # final natural
idx = np.array(idx)

sp2, ap2, v2 = sp[idx], ap[idx], voz[idx]
melodia = np.zeros(len(idx))
G3, A3, D4 = 196.0, 220.0, 293.66
melodia[:fr(0.33)] = A3                              # "Oi"
melodia[fr(0.33):fr(0.60)] = G3                      # "bom"
melodia[fr(0.60):] = D4                              # "DIAAAA" lá em cima
# vogal "a" inteira com voz (o trecho esticado pode ter frames sem f0)
ini_a = fr(0.78); fim_a = ini_a + segurar
v2[ini_a:fim_a] = True
f02 = np.where(v2, melodia, 0.0)
# pequeno "degrau" de autotune no fim: cai um tom
f02[fim_a - fr(0.25):fim_a] = np.where(v2[fim_a - fr(0.25):fim_a], 261.63, 0)
salvar(pw.synthesize(f02, np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), sr, FP),
       "bom_diaaaa_autotune.mp3")
print("ok")
