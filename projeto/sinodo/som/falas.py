# Diálogos curtos dos personagens: gera cada fala (Kokoro), encaixa na narração entre as frases e refaz os tempos das palavras.
# Entrada: som/voz_bruta.wav (narração, 24 kHz) + som/palavras_narr.json. Saída: som/voz_dialogos.wav, som/palavras.json, som/falas.json
import json, re, os, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D = "/tmp/kokoro"; vp = os.path.join(D, "voices.npz")
if not os.path.exists(vp): np.savez(vp, **{f[:-4]: np.fromfile(os.path.join(D, f), dtype=np.float32).reshape(-1, 1, 256) for f in os.listdir(D) if f.endswith(".bin")})
K = Kokoro(os.path.join(D, "model.onnx"), vp); SR = 24000; OFF = 0.5
# (depois da frase, quem (id no filme), voz, velocidade, semitons, eco, texto)
FALAS = [
  (10, 2, "bm_lewis", 0.84, -3.5, 1, "Bring him to me."),
  (36, 7, "am_michael", 0.88, -2.5, 0, "Stay with us, Formosus. Be our archbishop."),
  (45, 8, "bm_daniel", 0.84, -2, 1, "You are cut off from the Church."),
  (70, 1, "bm_fable", 0.82, -1.5, 1, "Rise, Lambert. Emperor of the Romans."),
  (85, 1, "bm_fable", 0.8, -1.5, 2, "Come to Rome. Free us from Spoleto."),
  (98, 5, "bf_emma", 0.92, -1.5, 0, "Close the gates! Not one Frank enters this city!"),
  (147, 23, "am_michael", 0.84, -4, 0, "God forgive us..."),
  (162, 2, "bm_lewis", 0.84, -3.5, 1, "Formosus. Stand before this council."),
  (194, 16, "bm_fable", 0.98, 1.5, 1, "My client... remains silent, Holiness."),
  (198, 2, "bm_lewis", 0.84, -3.5, 1, "When you were bishop of Porto, why did you seize the throne of Rome?"),
  (201, 2, "bm_lewis", 0.8, -3.5, 1, "Guilty."),
  (214, 2, "bm_lewis", 0.82, -3.5, 1, "Strip him. Cut off the fingers that blessed."),
  (243, 0, "multi", 0.95, 0, 1, "Down with Stephen!"),
  (261, 17, "bm_daniel", 0.84, -1, 2, "I saw him... the dead pope. He was not angry."),
  (268, 14, "am_michael", 0.86, -0.5, 1, "Never again shall the dead be judged."),
]
def gera(txt, voz, vel, st, eco, n):
    if voz == "multi":  # várias vozes juntas (multidão)
        vs = [("bm_daniel", -1), ("bm_lewis", 0), ("bf_emma", 1), ("am_michael", -2), ("bf_alice", 2)]; partes = []
        for k, (vz, s0) in enumerate(vs):
            a, sr = K.create(txt, voice=vz, speed=vel * (0.95 + 0.04 * k), lang="en-gb" if vz[1] in "fm" and vz[0] == "b" else "en-us"); partes.append(np.concatenate([np.zeros(int(sr * 0.06 * k), np.float32), a]))
        L = max(len(p) for p in partes); a = sum(np.pad(p, (0, L - len(p))) for p in partes) / 3.0; voz = "x"
    else:
        a, sr = K.create(txt, voice=voz, speed=vel, lang="en-gb" if voz.startswith("b") else "en-us")
    f = f"/tmp/fala_{n}.wav"; sf.write(f, a, sr)
    k = 2 ** (st / 12); af = f"asetrate={int(sr * k)},aresample={sr},atempo={1 / k:.4f},highpass=f=90" + (",aecho=0.8:0.5:35|70:0.25|0.15" if eco == 1 else ",lowpass=f=2600,aecho=0.7:0.35:12:0.3" if eco == 2 else "")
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
def silencio(a, b):  # ponto mais silencioso (janelas de 20 ms) entre a e b segundos
    j = int(0.02 * SR); best, bt = 1e9, a
    for k in range(int(a * SR), int(b * SR) - j, j // 2):
        e = float(np.mean(v[k:k + j] ** 2))
        if e < best: best, bt = e, k / SR
    return bt + 0.01
for i in sorted(cortes):
    c = silencio(FR[i][-1]["e"] - 0.08, max(FR[i][-1]["e"], FR[i + 1][0]["s"]) + 0.45); ci = int(c * SR); partes.append(v[pos:ci]); pos = ci; t = c + ins_total
    bloco = [np.zeros(int(0.3 * SR), np.float32)]; t += 0.3
    for quem, txt, x in cortes[i]:
        bloco.append(x); saida_falas.append({"t0": round(t + OFF, 3), "t1": round(t + len(x) / SR + OFF, 3), "quem": quem, "texto": txt}); t += len(x) / SR
        bloco.append(np.zeros(int(0.35 * SR), np.float32)); t += 0.35
    dur = sum(len(b) for b in bloco) / SR; partes += bloco; desloc.append((c, dur)); ins_total += dur
partes.append(v[pos:]); sf.write("som/voz_dialogos.wav", np.concatenate(partes), SR)
IDX = []; k = 0
for fi, f in enumerate(FR):
    for _ in f: IDX.append(fi)
ORD = sorted(cortes)
def novo(t, fi): return t + sum(d for (c, d), ii in zip(desloc, ORD) if fi > ii)
json.dump([{"w": p["w"], "s": round(novo(p["s"], IDX[n]), 3), "e": round(novo(p["e"], IDX[n]), 3)} for n, p in enumerate(P)], open("som/palavras.json", "w"), ensure_ascii=False, indent=0)
json.dump(saida_falas, open("som/falas.json", "w"), indent=1); print("inserido", round(ins_total, 2), "s em", len(desloc), "pontos")
