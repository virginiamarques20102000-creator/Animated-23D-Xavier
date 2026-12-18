"""Monta a linha do tempo da história completa de "A Turma do Quintal" (piratas) a partir da duração real
de cada fala e de cada música. Gera o JSON que o desenho (historia.js) e a mixagem (historia_mix.py) usam.
Uso: python3 historia_plan.py <pasta_vozes> <ida.wav> <volta.wav> <fim.wav> <saida.json> [dur_ida dur_volta dur_fim]"""
import sys, json, subprocess, numpy as np
voz, ida, volta, fim, out = sys.argv[1:6]
durs = [float(x) for x in sys.argv[6:9]] if len(sys.argv) > 8 else [24.0, 22.0, 26.0]
falas = json.load(open(f"{voz}/falas.json"))["falas"]

def env(path):  # energia da voz a cada 10 ms (para a boca)
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", "22050", "-"]), np.int16).astype(float) / 32768
    n = len(a) // 220; e = np.sqrt((a[: n * 220].reshape(n, 220) ** 2).mean(1))
    return [round(float(x), 2) for x in np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1)]

def song(path, dur):
    j = path.replace(".wav", "_dados.json")
    subprocess.run(["python3", "audio/estrela_dados.py", path, j, str(dur)], check=True, capture_output=True)
    d = json.load(open(j)); d["arquivo"] = path; d["dur"] = dur; return d

# roteiro: ("f", índice da fala, pausa antes) | ("p", rótulo, duração) | ("m", nome da música)
ABERTURA = [2.7, 5.4, 8.0, 11.6, 14.4, 16.4, 18.2, 21.8]  # igual ao teste aprovado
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
musicas = {"ida": song(ida, durs[0]), "volta": song(volta, durs[1]), "fim": song(fim, durs[2])}
T = {}; t0s = {}
for i, t in enumerate(ABERTURA): t0s[i] = t
t = ABERTURA[7] + falas[7]["dur"] + 0.15
for it in ROTEIRO:
    if it[0] == "f":
        t += it[2]; t0s[it[1]] = round(t, 2); T[f"f{it[1]}"] = round(t, 2); t += falas[it[1]]["dur"]
    elif it[0] == "p":
        T[it[1]] = round(t, 2); t += it[2]
    else:
        T[it[1]] = round(t, 2); musicas[it[1]]["t0"] = round(t, 2); t += musicas[it[1]]["dur"]
T["fimVideo"] = round(t, 2)
for i, f in enumerate(falas): f["t0"] = t0s[i]; f["env"] = env(f"{voz}/{i:02d}.wav"); T.setdefault(f"f{i}", t0s[i])
for k in ["dur"]: pass
json.dump({"dur": round(t, 2), "T": T, "falas": falas, "musicas": musicas}, open(out, "w"))
print(f"duração total {t:.1f}s")
for k, v in T.items(): print(f"  {k:10s} {v:7.2f}")
