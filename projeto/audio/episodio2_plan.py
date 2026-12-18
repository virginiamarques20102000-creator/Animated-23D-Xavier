"""Monta a linha do tempo do episódio "O Boi da Cara Preta" de "A Turma do Quintal" a partir da duração real
de cada fala e de cada música. Gera o JSON que o desenho (episodio2.js) e a mixagem (episodio_boi_mix.py) usam.
Uso: python3 episodio_boi_plan.py <pasta_vozes> <pasta_musicas> <saida.json>"""
import sys, json, subprocess, numpy as np
voz, mus, out = sys.argv[1:4]
falas = json.load(open(f"{voz}/falas.json"))["falas"]

def env(path):  # energia da voz a cada 10 ms (para a boca)
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "22050", "-"]), np.int16).astype(float) / 32768
    n = len(a) // 220; e = np.sqrt((a[: n * 220].reshape(n, 220) ** 2).mean(1))
    return [round(float(x), 2) for x in np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1)]

musicas = {k: json.load(open(f"{mus}/{f}.json")) for k, f in [("ida", "ida"), ("boi", "boi_ep"), ("volta", "volta"), ("fim", "fim")]}

t = 0.0; t0s = {}
# roteiro: ("f", índice da fala, pausa antes) | ("p", rótulo, duração) | ("m", nome da música)
ROTEIRO = [
    # abertura: cada um surge de um jeito
    ("p", "abre", 1.4), ("p", "pulo", 1.5), ("p", "sacode", 1.1), ("f", 0, 0), ("p", "folhas", 0.9), ("f", 1, 0), ("p", "desliza", 1.6),
    ("p", "andaP", 0.6), ("p", "tremor", 2.4), ("p", "brota", 0.9), ("f", 2, 0), ("f", 3, 0.4), ("p", "muuLonge", 1.8),
    ("f", 4, 0), ("f", 5, 0.25), ("f", 6, 0.35), ("f", 7, 0.3), ("p", "x0i", 0.5),
    ("m", "ida"),
    # fazenda
    ("p", "faz0", 0.8), ("f", 8, 0), ("f", 9, 0.3), ("f", 10, 0.3), ("p", "ninho", 2.0), ("p", "pega", 1.2), ("p", "racha", 1.0),
    ("f", 11, 0), ("p", "piu", 1.1), ("f", 12, 0), ("p", "segue", 2.0),
    ("f", 13, 0.2), ("p", "bomba", 1.8), ("p", "jato", 1.5), ("f", 14, 0.2), ("p", "risada", 1.6),
    ("p", "muu", 1.0), ("f", 15, 0), ("p", "escondido", 0.3), ("p", "boiEntra", 1.6), ("p", "funga", 0.4),
    ("f", 16, 0), ("f", 17, 0.4), ("f", 18, 0.3), ("p", "sai", 0.3), ("f", 19, 0), ("p", "x0", -1.85),
    ("m", "boi"),
    ("f", 20, 0.2), ("p", "sobe", 1.9), ("p", "viagem1", 3.4),
    # milharal: esconde-esconde
    ("f", 21, 0.1), ("p", "desce1", 1.4), ("f", 22, 0.1), ("f", 23, 0.2), ("p", "escondem", 1.2), ("p", "procura", 3.2),
    ("f", 24, 0), ("f", 25, 0.3), ("p", "saem", 1.6), ("p", "sobe2", 1.9), ("p", "viagem2", 3.4),
    # rio: a ponte quebra
    ("f", 26, 0.1), ("f", 27, 0.3), ("p", "ponte", 2.6), ("p", "quebra", 0.6), ("f", 28, 0), ("p", "tchibum", 1.3),
    ("f", 29, 0.1), ("p", "nada", 2.8), ("p", "saiRio", 2.6), ("p", "viagem3", 3.4),
    # pomar: chuva de maçãs
    ("f", 30, 0.1), ("p", "desce3", 1.4), ("f", 31, 0.1), ("f", 32, 0.2), ("p", "cabecada", 1.4), ("p", "chuva", 1.9),
    ("f", 33, 0), ("p", "pegam", 0.6), ("f", 34, 0.2), ("p", "come", 2.4), ("p", "sobe4", 1.9), ("p", "viagem4", 3.4),
    # alto do morro, pôr do sol
    ("f", 35, 0.1), ("p", "desce4", 1.4), ("f", 36, 0.1), ("f", 37, 0.4), ("f", 38, 0.4), ("f", 39, 0.4), ("f", 40, 0.3), ("p", "x4", 0.4),
    ("m", "volta"),
    ("p", "casa0", 0.4), ("f", 41, 0), ("p", "piuCabeca", 0.9), ("f", 42, 0), ("f", 43, 0.35), ("f", 44, 0.3), ("p", "x5", 0.5),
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
json.dump({"dur": round(t, 2), "T": T, "falas": falas, "musicas": musicas}, open(out, "w"))
print(f"duração total {t:.1f}s  (ida {T['ida']:.1f}, volta {T['volta']:.1f}, fim {T['fim']:.1f})")
