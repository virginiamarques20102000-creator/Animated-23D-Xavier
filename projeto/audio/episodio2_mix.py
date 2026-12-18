"""Mixa o episódio do Boi da Cara Preta: falas (Fish Audio), as três músicas feitas no estúdio (cancao.py), instrumental baixinho
por baixo das cenas e efeitos sonoros reais (ElevenLabs). Regra: as vozes sempre na frente; ambiente e música
abaixam sozinhos quando alguém fala.
Uso: python3 episodio_boi_mix.py <dados_historia.json> <vozes> <pasta_sfx> <pasta_musicas> <saida.wav>"""
import sys, json, subprocess, wave, numpy as np
SR = 48000
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(float) / 32768
def rms_db(x): return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
def at_db(x, db):  # deixa o som num volume (RMS) definido
    return x * 10 ** ((db - rms_db(x)) / 20)
d = json.load(open(sys.argv[1])); voz, SFX, MUS = sys.argv[2], sys.argv[3], sys.argv[4]
T = d["T"]; Dur = d["dur"]; N = int(Dur * SR) + SR
vo = np.zeros(N); fx = np.zeros(N); amb = np.zeros(N); mus = np.zeros(N); cant = np.zeros(N)
def put(buf, sig, t0, amp=1.0):
    i = int(t0 * SR); e = min(N, i + len(sig))
    if e > i: buf[i:e] += amp * sig[: e - i]
def fade(sig, a, b):
    n = len(sig); e = np.ones(n); ia, ib = min(n, int(a * SR)), min(n, int(b * SR))
    if ia: e[:ia] = np.linspace(0, 1, ia)
    if ib: e[-ib:] *= np.linspace(1, 0, ib)
    return sig * e
def loop(sig, n):
    out = np.zeros(n); i = 0; xf = int(0.5 * SR)
    while i < n:
        s = sig.copy(); s[:xf] *= np.linspace(0, 1, xf); s[-xf:] *= np.linspace(1, 0, xf)
        e = min(n, i + len(s)); out[i:e] += s[: e - i]; i += len(s) - xf
    return out

# ---- falas: todas no mesmo volume, bem na frente ----
for i, f in enumerate(d["falas"]): put(vo, at_db(load(f"{voz}/{i:02d}.wav"), -19), f["t0"])
# ---- músicas cantadas ----
for k, m in d["musicas"].items(): put(cant, at_db(load(f"{MUS}/{ {'boi': 'boi_ep'}.get(k, k)}.wav"), -18), m["t0"])
# ---- instrumental baixinho por baixo das cenas da fazenda ----
def bed(src, a, b, db):
    s = loop(load(src), int((b - a) * SR)); put(mus, fade(at_db(s, db), 1.5, 2.0), a)
bed(f"{MUS}/ida_inst.wav", T["faz0"] - 0.5, T["muu"] - 0.2, -34)
bed(f"{MUS}/boi_ep_inst.wav", T["f20"] - 0.3, T["volta"] + 0.3, -35)
bed(f"{MUS}/fim_inst.wav", T["casa0"] - 0.3, T["fim"] + 0.3, -35)
# ---- ambiente (sempre baixinho), um para cada lugar ----
def ambi(nome, a, b, db):
    s = loop(load(f"{SFX}/{nome}.mp3"), int((b - a) * SR)); put(amb, fade(at_db(s, db), 1.0, 1.0), a)
SW = [T[f"viagem{k}"] + 1.4 for k in (1, 2, 3, 4)]
TR1 = T["ida"] + d["musicas"]["ida"]["refrao"] - 0.8; TR2 = T["volta"] + d["musicas"]["volta"]["refrao"] - 0.8
ambi("passaros_manha", 0, TR1 + 1.5, -36)
ambi("fazenda", TR1 + 1.0, SW[0] + 0.3, -36)
ambi("passaros_manha", SW[0] - 0.3, SW[1] + 0.3, -37); ambi("milho", T["desce1"], T["f22"], -40)
ambi("rio", SW[1] - 0.3, SW[2] + 0.3, -35)
ambi("passaros_manha", SW[2] - 0.3, SW[3] + 0.3, -36)
ambi("vento_morro", SW[3] - 0.3, TR2 + 1.5, -37)
ambi("passaros_tarde", TR2 + 1.0, Dur, -38)
# ---- efeitos pontuais ----
def sfx(nome, t0, db=-26):
    put(fx, at_db(fade(load(f"{SFX}/{nome}.mp3"), 0.005, 0.08), db), t0)
# abertura
sfx("agua_grande", T["pulo"], -26); sfx("galocha", T["pulo"] + 1.2, -32); sfx("sacode", T["sacode"], -28)
sfx("feno", T["folhas"], -31); sfx("escorrega", T["desliza"] + 0.2, -28); sfx("boing", T["desliza"] + 1.3, -31); sfx("passos_grama", T["desliza"] + 1.7, -34)
sfx("terra_tremor", T["tremor"], -28); sfx("terra_sai", T["brota"], -26); sfx("boing", T["brota"] + 0.5, -31)
sfx("mugido_longe", T["muuLonge"], -27); sfx("brilho", T["f7"], -28)
sfx("magia", TR1 - 0.2, -29); sfx("magia", TR2 - 0.2, -29)
# fazenda
sfx("galinhas", T["faz0"] + 0.5, -33); sfx("cacarejo", T["f9"] + 1.4, -31)
sfx("passos_grama", T["ninho"], -34); sfx("passos_grama", T["ninho"] + 0.9, -34)
sfx("ovo", T["racha"], -27); sfx("ovo", T["racha"] + 0.5, -29); sfx("piu", T["piu"], -27); sfx("piu", T["f12"] + 1.0, -30)
sfx("passos_grama", T["bomba"], -34); sfx("passos_grama", T["bomba"] + 0.9, -34)
sfx("bomba", T["jato"], -27); sfx("risadas", T["risada"], -30); sfx("galinhas", T["risada"] + 0.5, -35)
sfx("mugido", T["muu"], -19); sfx("susto", T["muu"] + 0.25, -30); sfx("cacarejo", T["muu"] + 0.3, -31)
ES = T["f15"] + d["falas"][15]["dur"] - 0.35
sfx("rolando", ES, -29); sfx("feno", ES + 0.15, -28); sfx("piu", T["boiEntra"] + 0.3, -31)
sfx("passos_grama", T["boiEntra"], -30); sfx("passos_grama", T["boiEntra"] + 0.8, -30); sfx("fungada", T["funga"], -27)
sfx("boing", T["sai"] + 0.45, -29)
sfx("mugido_feliz", T["f20"] - 0.1, -24)
# subir / descer do boi e viagens
for a in (T["sobe"], T["sobe2"], T["sobe4"], T["saiRio"] + 0.2): sfx("boing", a + 0.3, -31); sfx("boing", a + 0.8, -32)
for b in (T["desce1"], T["desce3"], T["desce4"], T["f29"] + 0.3): sfx("boing", b + 0.5, -32)
for v in (T["viagem1"], T["viagem2"], T["viagem3"], T["viagem4"]):
    sfx("trote", v, -28); sfx("brilho", v + 1.2, -33); sfx("trote", v + 1.5, -29); sfx("risadas", v + 0.3, -33)
# milharal
sfx("milho", T["f23"] + 1.1, -29); sfx("rolando", T["f23"] + 0.5, -31); sfx("milho", T["f23"] + 1.4, -31)
sfx("fungada", T["procura"] + 1.3, -29); sfx("trote", T["procura"] + 1.9, -33); sfx("piu", T["f24"] + 0.3, -29)
sfx("boing", T["f25"] + 0.2, -30); sfx("milho", T["saem"], -30); sfx("risadas", T["saem"] + 0.2, -29)
# rio
sfx("madeira_range", T["ponte"] + 0.3, -29); sfx("madeira_range", T["ponte"] + 1.8, -28); sfx("madeira_quebra", T["quebra"], -25)
sfx("splash", T["tchibum"], -22); sfx("risadas", T["tchibum"] + 1.0, -31); sfx("agua_grande", T["f29"] + 1.15, -29)
sfx("nado", T["nada"], -31); sfx("nado", T["nada"] + 1.5, -32); sfx("agua_grande", T["saiRio"] + 0.5, -32); sfx("sacode", T["saiRio"] + 2.2, -28)
# pomar
sfx("passos_grama", T["cabecada"], -32); sfx("trote", T["cabecada"] + 0.6, -30); sfx("cabecada", T["cabecada"] + 1.0, -23)
sfx("macas", T["cabecada"] + 1.3, -27); sfx("bonk", T["cabecada"] + 1.82, -24); sfx("macas", T["cabecada"] + 1.9, -30)
sfx("passos_grama", T["f33"] + 0.2, -34); sfx("mordida", T["come"] + 0.1, -28); sfx("mordida", T["come"] + 1.1, -29); sfx("risadas", T["come"] + 1.2, -34)
sfx("mugido_feliz", T["f35"] - 0.3, -30)
# volta e final
sfx("piu", T["piuCabeca"], -26); sfx("risadas", T["f42"] + 1.5, -32)
sfx("palmas", T["fim"] + 8 * 2.0, -32)

# ---- abaixa ambiente/música/efeitos de fundo quando alguém fala ----
def envelope(x, win=0.25):
    k = int(win * SR); return np.convolve(np.abs(x), np.ones(k) / k, "same")
fala = np.clip(envelope(vo) / 0.03, 0, 1)
duck = 1 - 0.55 * fala
mix = vo + cant + mus * duck + amb * duck + fx * (1 - 0.3 * fala)
mix = mix[: int(Dur * SR)]; n = len(mix)
mix *= np.clip((Dur - np.arange(n) / SR) / 1.0, 0, 1)
# limitador suave: nada estoura
pk = np.abs(mix).max(); mix = mix / max(1.0, pk / 0.95) if pk < 1.3 else np.tanh(mix / pk * 1.6) / np.tanh(1.6) * 0.95
w = wave.open(sys.argv[5], "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
print("ok", Dur, "pico", round(float(pk), 2))
for nome, x in [("falas", vo), ("canto", cant), ("música fundo", mus), ("ambiente", amb), ("efeitos", fx)]:
    nz = x[np.abs(x) > 1e-4]; print(f"  {nome:13s} {rms_db(nz) if len(nz) else -99:6.1f} dB")
