"""Efeitos da narração (o mesmo autotune aprovado no "bom DIAAAA" / "novaMEEEENTE").

  radio   -> filtro de rádio AM (só a faixa do meio), saturação e chiado
  abafado -> passa-baixa forte (voz "dentro da cabeça"), um pouco de eco
  cantado -> ressíntese WORLD: cada sílaba vira uma nota fixa e a vogal marcada é esticada
  normal  -> sem efeito

Saída: voz/<id>_fx.wav (mono 44,1 kHz)
"""
import json, subprocess, wave, numpy as np, pyworld as pw

SR = 44100
FP = 5.0
G3, A3, B3, C4, D4, E4 = 196.0, 220.0, 246.94, 261.63, 293.66, 329.63

# melodia: pedaços do texto (juntos formam o texto inteiro) com a nota; "*" = vogal a esticar (seg)
MELODIA = {
    "f3": [("Vai ", G3), ("fi", A3), ("car ", C4), ("gru", C4), ("da", A3), ("do ", G3), ("na ", G3),
           ("bar", A3), ("ri", C4), ("ga ", A3), ("por ", G3), ("se", D4), ("te ", C4),
           ("a", (E4, 1.25, D4)), ("nos!", D4)],
    "f7": [("E", A3), ("le... ", G3), ("sai ", D4), ("no ", C4), ("ba", D4), ("nhe", (E4, 1.2, D4)),
           ("iro!", C4)],
    "f9": [("Só ", E4), ("não ", D4), ("en", A3), ("go", G3), ("le ", A3), ("a ", C4), ("cai", D4),
           ("xa ", C4), ("in", C4), ("tei", (E4, 1.45, G3 * 2)), ("ra!", E4)],
}
VOGAIS = "aeiouáéíóúâêôãõAEIOU"


def le(path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(SR), "/tmp/_v.wav"], check=True)
    w = wave.open("/tmp/_v.wav")
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768


def grava(y, path):
    y = y / (np.abs(y).max() + 1e-9) * 0.89
    with wave.open(path, "wb") as o:
        o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR)
        o.writeframes((y * 32767).astype(np.int16).tobytes())


def fftconv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]


def lp(x, fc):
    k = int(SR / fc * 5) + 1; a = np.exp(-2 * np.pi * fc / SR)
    y = fftconv(x, (1 - a) * a ** np.arange(k))
    return fftconv(y, (1 - a) * a ** np.arange(k))  # 2 polos


def hp(x, fc): return x - lp(x, fc)


def reverb(x, seg=1.2, mix=0.18, seed=1):
    r = np.random.default_rng(seed); k = int(seg * SR)
    ir = r.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir = lp(ir, 3000); ir[:300] = 0
    w = fftconv(np.concatenate([x, np.zeros(k)]), ir / np.sqrt(np.sum(ir ** 2)))
    w = w / (np.abs(w).max() + 1e-9) * np.abs(x).max()
    return np.concatenate([x, np.zeros(k)]) * (1 - mix) + w * mix


def radio(x):
    y = hp(lp(x, 3000), 450)
    y = np.tanh(y / (np.abs(y).max() + 1e-9) * 3.0)           # saturação de alto-falante pequeno
    r = np.random.default_rng(7)
    chiado = hp(r.standard_normal(len(y)), 2500) * 0.035
    estalos = np.zeros(len(y)); p = r.integers(0, len(y), int(len(y) / SR * 14)); estalos[p] = r.standard_normal(len(p)) * 0.5
    zumbido = 0.02 * np.sin(2 * np.pi * 60 * np.arange(len(y)) / SR)
    y = y + chiado + hp(estalos, 1500) + zumbido
    # "sintonizando" no começo: 0,35 s de estática que abre
    n = int(0.35 * SR); est = hp(r.standard_normal(n), 800) * 0.4 * np.linspace(1, 0.2, n)
    return np.concatenate([est, y])


def abafado(x):
    return reverb(lp(x, 750) * 1.6, seg=1.0, mix=0.28)


def cantado(x, fid, al, efeito="robo"):
    f0, t = pw.harvest(x, SR, frame_period=FP, f0_floor=70, f0_ceil=500)
    sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    N = len(f0); fr = lambda s: int(round(s * 1000 / FP))
    chars, ini, fim = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    texto = "".join(chars)
    pos = 0; idx = []; notas = []; forca = []
    pedacos = MELODIA[fid]
    assert "".join(p for p, _ in pedacos) == texto, (texto, "".join(p for p, _ in pedacos))
    for k, (pd, nt) in enumerate(pedacos):
        a = ini[pos]; b = fim[pos + len(pd) - 1] if k < len(pedacos) - 1 else t[-1]
        a0 = fr(a) if k else 0
        if isinstance(nt, tuple):  # esticar a vogal deste pedaço
            nota, dur, nota_fim = nt
            vi = max(i for i in range(pos, pos + len(pd)) if chars[i] in VOGAIS)
            va, vb = fr(ini[vi]), fr(fim[vi])
            m0 = va + (vb - va) // 4; m1 = max(m0 + 3, vb - (vb - va) // 4)
            # miolo só com frames de voz
            while m0 < m1 and f0[m0] == 0: m0 += 1
            while m1 > m0 and f0[m1] == 0: m1 -= 1
            parte = list(range(a0, m0)) + list(np.linspace(m0, m1, fr(dur)).round().astype(int)) + list(range(m1, fr(b)))
            n_fim = fr(0.28)
            nts = [nota] * (len(parte) - n_fim) + [nota_fim] * n_fim
            frc = [0] * (m0 - a0) + [1] * fr(dur) + [0] * (len(parte) - (m0 - a0) - fr(dur))
        else:
            parte = list(range(a0, min(fr(b), N))); nts = [nt] * len(parte); frc = [0] * len(parte)
        idx += parte; notas += nts; forca += frc
        pos += len(pd)
    idx = np.clip(np.array(idx), 0, N - 1)
    f02 = np.where(f0[idx] > 0, np.array(notas), 0.0)
    f02 = np.where(np.array(forca) == 1, np.array(notas), f02)  # vogal esticada sempre com voz
    from efeitos_canto import aplica_efeito
    y = aplica_efeito(efeito, f02, np.ascontiguousarray(sp[idx]), np.ascontiguousarray(ap[idx]), np.array(forca), SR, FP)
    return reverb(y, seg=1.4, mix=0.15)


if __name__ == "__main__":
    for f in json.load(open("falas.json")):
        x = le(f"voz/{f['id']}.mp3")
        al = json.load(open(f"voz/{f['id']}.json"))
        y = {"radio": radio, "abafado": abafado, "normal": lambda v: v}.get(f["tipo"])
        y = cantado(x, f["id"], al, f.get("efeito", "robo")) if f["tipo"] == "cantado" else y(x)
        grava(y, f"voz/{f['id']}_fx.wav")
        print(f["id"], f["tipo"], round(len(y) / SR, 2))
