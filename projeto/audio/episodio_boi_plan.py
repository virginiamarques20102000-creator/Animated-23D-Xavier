"""Monta a linha do tempo do episódio "O Boi da Cara Preta" de "A Turma do Quintal" a partir da duração real
de cada fala e de cada música. Gera o JSON que o desenho (historia.js) e a mixagem (historia_mix.py) usam.
Uso: python3 episodio_boi_plan.py <pasta_vozes> <pasta_musicas> <saida.json>"""
import sys, json, subprocess, numpy as np
voz, mus, out = sys.argv[1:4]
falas = json.load(open(f"{voz}/falas.json"))["falas"]

def env(path):  # energia da voz a cada 10 ms (para a boca)
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "22050", "-"]), np.int16).astype(float) / 32768
    n = len(a) // 220; e = np.sqrt((a[: n * 220].reshape(n, 220) ** 2).mean(1))
    return [round(float(x), 2) for x in np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1)]

musicas = {k: json.load(open(f"{mus}/{f}.json")) for k, f in [("ida", "ida"), ("boi", "boi_ep"), ("volta", "volta"), ("fim", "fim")]}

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
    ("p", "faz0", 0.8), ("f", 8, 0), ("f", 9, 0.3), ("f", 10, 0.3), ("p", "ninho", 2.0), ("p", "pega", 1.2), ("p", "racha", 1.0),
    ("f", 11, 0), ("p", "piu", 1.1), ("f", 12, 0), ("p", "segue", 2.0),
    ("f", 13, 0.2), ("p", "bomba", 1.8), ("p", "jato", 1.5), ("f", 14, 0.2), ("p", "risada", 1.6),
    ("p", "muu", 1.0), ("f", 15, 0), ("p", "escondido", 0.3), ("p", "boiEntra", 1.6), ("p", "funga", 0.4),
    ("f", 16, 0), ("f", 17, 0.4), ("f", 18, 0.3), ("p", "sai", 0.3), ("f", 19, 0), ("p", "x0", -1.85),
    ("m", "boi"),
    ("f", 20, 0.2), ("p", "sobe", 1.8), ("p", "passeio", 1.0), ("f", 21, 0), ("p", "passeio2", 3.0), ("p", "desce", 1.4),
    ("f", 22, 0.2), ("f", 23, 0.3), ("p", "tarde", 0.6), ("f", 24, 0), ("f", 25, 0.3), ("p", "x4", 0.4),
    ("m", "volta"),
    ("p", "casa0", 0.4), ("f", 26, 0), ("p", "piuCabeca", 0.9), ("f", 27, 0), ("f", 28, 0.35), ("f", 29, 0.3), ("p", "x5", 0.5),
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
