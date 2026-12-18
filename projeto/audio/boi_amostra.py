"""Amostra de ~20 s do episódio "Boi da Cara Preta": monta os tempos (dados.json para a animação) e mixa o áudio.
Uso: python3 boi_amostra.py <vozes> <pasta_sfx> <pasta_musicas> <dados.json> <saida.wav>"""
import sys, json, subprocess, wave, numpy as np
SR = 48000
VOZ, SFX, MUS, OUTJ, OUTW = sys.argv[1:6]
def load(p): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(float) / 32768
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
def at_db(x, db): return x * 10 ** ((db - rms_db(x[np.abs(x) > 1e-4])) / 20)
def env(path):
    a = load(path); n = len(a) // 480; e = np.sqrt((a[: n * 480].reshape(n, 480) ** 2).mean(1))
    return [round(float(x), 2) for x in np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1)]
R = json.load(open(f"{VOZ}/falas.json"))["falas"]
# roteiro: fala 1 (Pingo "tem galinha") fica de fora da amostra
T = {"f0": 0.5, "muu": 2.2, "f2": 3.2}
T["esconde"] = T["f2"] + R[2]["dur"] - 0.35
T["boiEntra"] = T["f2"] + R[2]["dur"] + 0.3; T["funga"] = T["boiEntra"] + 1.6
T["f3"] = T["funga"] + 0.4; T["sai"] = T["f3"] + R[3]["dur"] + 0.05; T["f4"] = T["sai"] + 0.3
m = json.load(open(f"{MUS}/boi.json")); T["musica"] = round(T["f4"] + R[4]["dur"] - 1.85, 2); m["t0"] = T["musica"]
dur = round(T["musica"] + m["dur"] + 0.3, 2)
falas = [dict(R[i], t0=T[f"f{i}"], env=env(f"{VOZ}/{i:02d}.wav")) for i in (0, 2, 3, 4)]
json.dump({"dur": dur, "T": T, "falas": falas, "musicas": {"boi": m}}, open(OUTJ, "w"))
print("duração", dur, T)
N = int(dur * SR) + SR; vo, fx, amb, cant = (np.zeros(N) for _ in range(4))
def put(buf, sig, t0, amp=1.0):
    i = int(t0 * SR); e = min(N, i + len(sig))
    if e > i: buf[i:e] += amp * sig[: e - i]
def fade(sig, a, b):
    n = len(sig); e = np.ones(n); ia, ib = min(n, int(a * SR)), min(n, int(b * SR))
    if ia: e[:ia] = np.linspace(0, 1, ia)
    if ib: e[-ib:] *= np.linspace(1, 0, ib)
    return sig * e
for f in falas: put(vo, at_db(load(f"{VOZ}/{R.index(next(r for r in R if r['texto'] == f['texto'])):02d}.wav"), -19), f["t0"])
put(cant, at_db(load(f"{MUS}/boi.wav"), -18), T["musica"])
a = load(f"{SFX}/fazenda.mp3"); a = np.tile(a, 3)[: N]; put(amb, fade(at_db(a, -35), 0.8, 1.5), 0)
def sfx(nome, t0, db=-26): put(fx, at_db(fade(load(f"{SFX}/{nome}.mp3"), 0.005, 0.08), db), t0)
sfx("galinhas", 0.1, -33); sfx("mugido", T["muu"], -19); sfx("susto", T["muu"] + 0.25, -30)
sfx("rolando", T["esconde"], -29); sfx("feno", T["esconde"] + 0.15, -28)
sfx("passos_grama", T["boiEntra"], -30); sfx("passos_grama", T["boiEntra"] + 0.8, -30)
sfx("fungada", T["funga"], -27); sfx("boing", T["sai"] + 0.45, -29)
def envl(x, w=0.25): k = int(w * SR); return np.convolve(np.abs(x), np.ones(k) / k, "same")
fala = np.clip(envl(vo) / 0.03, 0, 1); duck = 1 - 0.55 * fala
musk = np.clip(envl(cant) / 0.03, 0, 1)
mix = vo + cant + amb * duck * (1 - 0.5 * musk) + fx * (1 - 0.3 * fala)
mix = mix[: int(dur * SR)]; mix *= np.clip((dur - np.arange(len(mix)) / SR) / 0.6, 0, 1)
pk = np.abs(mix).max(); mix = mix / max(1.0, pk / 0.95)
w = wave.open(OUTW, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print("ok pico", round(float(pk), 2))
