"""'O macaco, ele entrou na floresta... e nasceu novaMEEEENTE' (mesmo método aprovado do bom DIAAAA).

Fala normal até "floresta"; depois "e nasceeeu novameeeente" cantado com autotune
(ressíntese WORLD: troca a nota da voz por notas fixas e estica as vogais).
"""
import subprocess, wave, numpy as np, pyworld as pw

FP = 5.0
fr = lambda s: int(round(s * 1000 / FP))

w = wave.open("orig.wav"); sr = w.getframerate()
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
f0, t = pw.harvest(x, sr, frame_period=FP, f0_floor=70, f0_ceil=500)
sp = pw.cheaptrick(x, f0, t, sr)
ap = pw.d4c(x, f0, t, sr)
N = len(f0)

E3, G3, A3, C4 = 164.81, 196.0, 220.0, 261.63

# (início, fim, nota) em segundos do original; estica = repete o miolo da vogal até "dur"
partes = [
    # trecho falado, sem mexer
    dict(a=0.0, b=2.84, nota=None),
    dict(a=2.84, b=3.10, nota=E3),                       # "e na"
    dict(a=3.10, b=3.29, nota=G3),                       # "s" + entrada do "ceu"
    dict(a=3.29, b=3.43, nota=G3, miolo=(3.32, 3.39), dur=0.55),   # "ceeeeu"
    dict(a=3.43, b=3.58, nota=G3),                       # "no"
    dict(a=3.58, b=3.67, nota=A3),                       # "va"
    dict(a=3.67, b=3.78, nota=C4, miolo=(3.69, 3.76), dur=1.35),   # "MEEEEEN"
    dict(a=3.78, b=3.95, nota=A3),                       # "n" final
    dict(a=3.95, b=t[-1], nota=A3),                      # "te"
]

idx, nota = [], []
for p in partes:
    if "miolo" in p:
        i = list(range(fr(p["a"]), fr(p["miolo"][0])))
        i += list(np.linspace(fr(p["miolo"][0]), fr(p["miolo"][1]), fr(p["dur"])).round().astype(int))
        i += list(range(fr(p["miolo"][1]), fr(p["b"])))
    else:
        i = list(range(fr(p["a"]), min(fr(p["b"]), N)))
    idx += i
    nota += [p["nota"]] * len(i)

idx = np.clip(np.array(idx), 0, N - 1)
f02 = f0[idx].copy()
for k, n in enumerate(nota):
    if n is not None:
        f02[k] = n if f0[idx[k]] > 0 else 0

y = pw.synthesize(f02, np.ascontiguousarray(sp[idx]), np.ascontiguousarray(ap[idx]), sr, FP)
y = y / (np.abs(y).max() + 1e-9) * 0.9
with wave.open("/tmp/_mac.wav", "wb") as o:
    o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes((y * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/_mac.wav", "-af", "loudnorm=I=-14:TP=-1",
                "-ar", "44100", "-b:a", "192k", "macaco_nasceu_novameeeente.mp3"], check=True)
print("ok", len(y) / sr)
