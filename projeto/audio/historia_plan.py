"""Monta a linha do tempo da história completa de "A Turma do Quintal" (piratas) a partir da duração real
de cada fala e de cada música. Gera o JSON que o desenho (historia.js) e a mixagem (historia_mix.py) usam.
Uso: python3 historia_plan.py <pasta_vozes> <pasta_musicas> <saida.json>"""
import sys, json, subprocess, numpy as np
voz, mus, out = sys.argv[1:4]
falas = json.load(open(f"{voz}/falas.json"))["falas"]

def env(path):  # energia da voz a cada 10 ms (para a boca)
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "22050", "-"]), np.int16).astype(float) / 32768
    n = len(a) // 220; e = np.sqrt((a[: n * 220].reshape(n, 220) ** 2).mean(1))
    return [round(float(x), 2) for x in np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1)]

musicas = {k: json.load(open(f"{mus}/{k}.json")) for k in ["ida", "volta", "fim"]}

# abertura: as ações do teste aprovado foram feitas para falas mais curtas; esticamos o tempo da animação
# entre as falas (mesmos intervalos de ação, falas com a duração nova) → âncoras [tempo novo, tempo antigo]
VELHO_T = [2.7, 5.4, 8.0, 11.6, 14.4, 16.4, 18.2, 21.8]
VELHO_D = [1.08, 1.68, 2.57, 2.54, 1.81, 1.47, 3.4, 0.61]
anc = [[0.0, 0.0]]; t = VELHO_T[0]; t0s = {}
for i in range(8):
    if i: t += max(0.25, VELHO_T[i] - (VELHO_T[i - 1] + VELHO_D[i - 1]))
    anc.append([round(t, 2), VELHO_T[i]]); t0s[i] = round(t, 2); t += falas[i]["dur"]
    anc.append([round(t, 2), VELHO_T[i] + VELHO_D[i]])
t += 0.2; anc.append([round(t, 2), 22.6])

# roteiro: ("f", índice da fala, pausa antes) | ("p", rótulo, duração) | ("m", nome da música)
ROTEIRO = [
    ("m", "ida"),
    ("p", "navio0", 1.0), ("f", 8, 0), ("f", 9, 0.35), ("f", 10, 0.35), ("p", "mapa", 0.7), ("f", 11, 0),
    ("f", 12, 0.4), ("p", "sobe", 2.4), ("f", 13, 0), ("p", "x1", 0.6), ("p", "onda", 0), ("f", 14, 0),
    ("f", 15, 0.3), ("p", "ondaBate", 2.8), ("f", 16, 0), ("p", "x2", 0.6), ("p", "viagem", 2.4),
    ("p", "ilha0", 0), ("p", "chega", 2.3), ("f", 17, 0), ("p", "procura", 1.2), ("f", 18, 0), ("f", 19, 0.3),
    ("p", "cava1", 2.6), ("f", 20, 0), ("f", 21, 0.3), ("f", 22, 0.4), ("p", "anda2", 2.0), ("f", 23, 0),
    ("p", "cava2", 1.8), ("p", "belisca", 0.2), ("f", 24, 0), ("p", "x3", 0.4), ("f", 25, 0), ("p", "vira", 0.9),
    ("f", 26, 0), ("f", 27, 0.2), ("p", "corre", 2.4), ("p", "cava3", 1.6), ("f", 28, 0), ("p", "bau", 1.4), ("f", 29, 0),
    ("f", 30, 0.2), ("p", "abre", 1.3), ("f", 31, 0), ("p", "divide", 1.0), ("f", 32, 0), ("p", "tarde", 0.6),
    ("f", 33, 0), ("p", "x4", 0.4),
    ("m", "volta"),
    ("p", "casa0", 0.4), ("f", 34, 0), ("f", 35, 0.3), ("f", 36, 0.35), ("f", 37, 0.3), ("p", "x5", 0.5),
    ("m", "fim"),
]
T = {}
for it in ROTEIRO:
    if it[0] == "f":
        t += it[2]; t0s[it[1]] = round(t, 2); T[f"f{it[1]}"] = round(t, 2); t += falas[it[1]]["dur"]
    elif it[0] == "p":
        T[it[1]] = round(t, 2); t += it[2]
    else:
        T[it[1]] = round(t, 2); musicas[it[1]]["t0"] = round(t, 2); t += musicas[it[1]]["dur"]
T["fimVideo"] = round(t, 2)
for i, f in enumerate(falas): f["t0"] = t0s[i]; f["env"] = env(f"{voz}/{i:02d}.wav"); T.setdefault(f"f{i}", t0s[i])
json.dump({"dur": round(t, 2), "T": T, "abertura": anc, "falas": falas, "musicas": musicas}, open(out, "w"))
print(f"duração total {t:.1f}s  (ida {T['ida']:.1f}, volta {T['volta']:.1f}, fim {T['fim']:.1f})")
