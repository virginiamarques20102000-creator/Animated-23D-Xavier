"""Mixa a história completa: falas (Fish Audio), as três músicas feitas no estúdio (cancao.py), instrumental baixinho
por baixo das cenas e efeitos sonoros reais (ElevenLabs). Regra: as vozes sempre na frente; ambiente e música
abaixam sozinhos quando alguém fala.
Uso: python3 historia_mix.py <dados_historia.json> <vozes> <pasta_sfx> <pasta_musicas> <saida.wav>"""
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
for k, m in d["musicas"].items(): put(cant, at_db(load(f"{MUS}/{k}.wav"), -18), m["t0"])
# ---- instrumental baixinho por baixo das aventuras ----
SWAP = T["viagem"] + 1.15
def bed(src, a, b, db):
    s = loop(load(src), int((b - a) * SR)); put(mus, fade(at_db(s, db), 1.5, 2.0), a)
bed(f"{MUS}/ida_inst.wav", T["navio0"] - 0.5, SWAP, -33)
bed(f"{MUS}/volta_inst.wav", SWAP, T["volta"] + 0.3, -33)
bed(f"{MUS}/fim_inst.wav", T["casa0"] - 0.3, T["fim"] + 0.3, -35)
# ---- ambiente (sempre baixinho) ----
def ambi(nome, a, b, db):
    s = loop(load(f"{SFX}/{nome}.mp3"), int((b - a) * SR)); put(amb, fade(at_db(s, db), 1.5, 1.5), a)
ambi("passaros_manha", 0, T["ida"] + 14, -36)
ambi("mar_navio", T["ida"] + 12, SWAP, -37)
ambi("madeira_range", T["navio0"], SWAP, -42)
ambi("praia", SWAP - 0.3, T["volta"] + 13, -37)
ambi("passaros_tarde", T["volta"] + 11, Dur, -38)
# ---- efeitos pontuais ----
def sfx(nome, t0, db=-26):
    put(fx, at_db(fade(load(f"{SFX}/{nome}.mp3"), 0.005, 0.08), db), t0)
A = {o: n for n, o in d["abertura"]}  # tempo antigo da animação → tempo novo
def W(old):  # converte um horário da animação antiga da abertura para o tempo do vídeo
    an = d["abertura"]
    for i in range(len(an) - 1):
        if old <= an[i + 1][1]: return an[i][0] + (old - an[i][1]) / max(1e-3, an[i + 1][1] - an[i][1]) * (an[i + 1][0] - an[i][0])
    return old
sfx("porta", W(0.9), -30); sfx("passos_grama", W(1.2), -34); sfx("porta", W(3.9), -30); sfx("galocha", W(4.4), -32)
sfx("terra_sai", W(7.2), -27); sfx("rolando", W(10.2), -30); sfx("boing", W(11.3), -30)
sfx("galocha", W(9.0), -34); sfx("passos_grama", W(8.6), -36)
sfx("brilho", W(21.8), -28)
TR1 = T["ida"] + d["musicas"]["ida"]["refrao"] - 0.8; TR2 = T["volta"] + d["musicas"]["volta"]["refrao"] - 0.8
sfx("magia", TR1 - 0.2, -29); sfx("magia", TR2 - 0.2, -29)
sfx("gaivotas", T["navio0"] + 1.5, -36); sfx("mapa", T["mapa"], -30)
sfx("asas", T["sobe"] + 1.1, -31); sfx("asas", T["f16"] + 0.6, -32)
sfx("gaivotas", T["x1"] - 0.5, -36)
sfx("onda_vem", T["onda"], -29); sfx("onda_bate", T["ondaBate"] - 0.1, -24); sfx("rolando", T["ondaBate"] + 0.3, -31); sfx("rolando", T["ondaBate"] + 1.4, -31)
sfx("iris", T["viagem"], -31); sfx("iris", T["viagem"] + 1.3, -33)
sfx("passos_areia", SWAP + 0.3, -33); sfx("gaivotas", SWAP + 2.5, -37)
sfx("passos_areia", T["procura"], -35)
sfx("cavando", T["cava1"] - 0.1, -29); sfx("pop_areia", T["f20"], -29); sfx("peixe", T["f21"] + 0.1, -30)
sfx("passos_areia", T["anda2"], -35)
sfx("cavando", T["cava2"] - 0.1, -29); sfx("belisco", T["belisca"], -27); sfx("pulinhos", T["belisca"] + 0.3, -32)
sfx("mapa", T["vira"], -31); sfx("corrida_areia", T["corre"], -31)
sfx("cavando", T["cava3"] - 0.1, -29); sfx("batida_bau", T["f28"] + 1.6, -28)
sfx("bau_sobe", T["bau"], -29); sfx("bau_abre", T["abre"], -28); sfx("brilho", T["f31"] + 0.2, -30)
sfx("gaivotas", T["f32"] + 2, -38)
sfx("mordida", T["f35"] - 0.4, -30)
sfx("palmas", T["fim"] + 8 * 2.0, -32)  # "bate palma, um, dois, três"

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
