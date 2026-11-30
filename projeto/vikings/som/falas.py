# Diálogos curtos dos personagens: gera cada fala (Kokoro), encaixa na narração entre as frases e refaz os tempos das palavras.
# Entrada: som/voz_bruta.wav (narração, 24 kHz) + som/palavras_narr.json. Saída: som/voz_dialogos.wav, som/palavras.json, som/falas.json
import json, re, os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = "/tmp/kokoro"; vp = os.path.join(D, "voices.npz")
if not os.path.exists(vp): np.savez(vp, **{f[:-4]: np.fromfile(os.path.join(D, f), dtype=np.float32).reshape(-1, 1, 256) for f in os.listdir(D) if f.endswith(".bin")})
K = Kokoro(os.path.join(D, "model.onnx"), vp); SR = 24000; OFF = 0.5
# (depois da frase, quem (id no filme), voz, velocidade, semitons, eco, texto)
FALAS = [
  (4, 11, "bm_lewis", 0.82, -3.5, 0, "This land is ours now."),
  (20, 1, "bm_daniel", 0.95, 0, 0, "They just... sailed right past us."),
  (25, 12, "bm_lewis", 0.9, -2, 0, "Drag the ships ashore. We stay."),
  (27, 3101, "bf_emma", 0.92, 0, 0, "Take them. Just leave us in peace."),
  (40, 3, "bm_daniel", 0.9, 1, 1, "Whose army... is that?"),
  (42, 2, "bm_lewis", 0.95, 0.5, 0, "For Northumbria! Drive them out!"),
  (60, 6, "bm_fable", 0.95, 1.5, 0, "I won't run. Not from them."),
  (96, 6, "bm_fable", 1.05, 1.5, 0, "Brother! They're already here!"),
  (96, 5, "bm_lewis", 0.85, 0.5, 1, "After the prayers, Alfred."),
  (105, 6, "bm_fable", 0.9, 1, 1, "Then Wessex will stand. With me."),
  (119, 6, "bm_fable", 0.85, 1, 0, "Wessex is not finished."),
  (122, 9, "bm_daniel", 0.82, -1.5, 0, "Rise... Athelstan."),
]
def gera(txt, voz, vel, st, eco, n):
    a, sr = K.create(txt, voice=voz, speed=vel, lang="en-gb"); f = f"/tmp/fala_{n}.wav"; sf.write(f, a, sr)
    k = 2 ** (st / 12); af = f"asetrate={int(sr * k)},aresample={sr},atempo={1 / k:.4f},highpass=f=90" + (",aecho=0.8:0.5:35|70:0.25|0.15" if eco else "")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", af, "-ar", str(SR), "-ac", "1", f + ".p.wav"], check=True)
    x, _ = sf.read(f + ".p.wav"); return x.astype(np.float32)
v, sr = sf.read("som/voz_bruta.wav"); assert sr == SR
P = json.load(open("som/palavras_narr.json")); FR = []; cur = []
for p in P:
    cur.append(p)
    if re.search(r"[.?!]$", p["w"]): FR.append(cur); cur = []
cortes = {}  # frase -> lista de clipes
for n, (i, quem, voz, vel, st, eco, txt) in enumerate(FALAS): cortes.setdefault(i, []).append((quem, txt, gera(txt, voz, vel, st, eco, n)))
partes, pos, desloc, saida_falas = [], 0, [], []
ins_total = 0.0
for i in sorted(cortes):
    c = (FR[i][-1]["e"] + FR[i + 1][0]["s"]) / 2; ci = int(c * SR); partes.append(v[pos:ci]); pos = ci; t = c + ins_total
    bloco = [np.zeros(int(0.3 * SR), np.float32)]; t += 0.3
    for quem, txt, x in cortes[i]:
        bloco.append(x); saida_falas.append({"t0": round(t + OFF, 3), "t1": round(t + len(x) / SR + OFF, 3), "quem": quem, "texto": txt}); t += len(x) / SR
        bloco.append(np.zeros(int(0.35 * SR), np.float32)); t += 0.35
    dur = sum(len(b) for b in bloco) / SR; partes += bloco; desloc.append((c, dur)); ins_total += dur
partes.append(v[pos:]); sf.write("som/voz_dialogos.wav", np.concatenate(partes), SR)
def novo(t): return t + sum(d for c, d in desloc if t > c)
json.dump([{"w": p["w"], "s": round(novo(p["s"]), 3), "e": round(novo(p["e"]), 3)} for p in P], open("som/palavras.json", "w"), ensure_ascii=False, indent=0)
json.dump(saida_falas, open("som/falas.json", "w"), indent=1); print("inserido", round(ins_total, 2), "s em", len(desloc), "pontos")
