"""AMOSTRA de "sambinha" (teste para o usuário ouvir): a narração Fish vira canto NATURAL de samba — cada sílaba
cai no tempo de uma grade de semicolcheias sincopada, com a nota da melodia, deslizando entre notas (portamento),
vibrato leve nas notas longas e um pouco da entonação original mantida (não é autotune duro, nem coral).
Batida de samba feita por código: surdo, tamborim (telecoteco), pandeiro/ganzá, cavaquinho e violão de 7 cordas.
  python3 samba.py  -> amostra_samba.wav / .mp3
"""
import subprocess, wave, numpy as np, pyworld as pw
SR = 44100; FP = 5.0; BPM = 98; SEMI = 60 / BPM / 4          # semicolcheia (compasso 2/4 = 8 semicolcheias)
rng = np.random.default_rng(7)
N = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
TRANSP = -4   # tom mais baixo, perto da voz falada: menos distorção, palavra mais clara
def nota(s): return N[s[:-1]] * 2 ** (int(s[-1]) - 4 + TRANSP / 12)

# letra: (frase, [(início em semicolcheias, duração, nota)] por sílaba)
LETRA = [
    ("f1", [("Tia", 2), ("Neide", 2), ("comeu", 2), ("feijão", 2)],
     [(0, 1, "E3"), (1, 1, "E3"), (2, 2, "G3"), (4, 2, "E3"), (6, 1, "D3"), (7, 2, "C3"), (9, 2, "D3"), (11, 5, "E3")]),            # Ti-a Nei-de co-meu fei-JÃO
    ("f2", [("farofa", 3), ("passa", 2), ("e", 1), ("pavê", 2)],
     [(0, 1, "E3"), (1, 1, "F3"), (2, 2, "G3"), (4, 1, "A3"), (5, 2, "G3"), (7, 2, "F3"), (9, 2, "E3"), (11, 5, "D3")]),            # fa-ro-fa, pas-sa e pa-VÊ
    ("f3", [("deu", 1), ("meia", 2), ("noite", 2), ("foi", 1), ("abraçar", 3)],
     [(0, 1, "D3"), (1, 1, "F3"), (2, 1, "F3"), (3, 2, "A3"), (5, 2, "G3"), (7, 1, "F3"), (8, 1, "E3"), (9, 2, "F3"), (11, 5, "G3")]), # deu mei-a noi-te, foi a-bra-ÇAR
    ("f4", [("e o", 1), ("peido", 2), ("não", 1), ("quis", 1), ("esperar", 3)],
     [(0, 1, "G3"), (1, 1, "A3"), (2, 2, "G3"), (4, 1, "E3"), (5, 2, "D3"), (7, 1, "E3"), (8, 2, "D3"), (10, 6, "C3")]),            # eo pei-do não quis es-pe-RAR
]
ACORDES = [["C3", "E3", "G3", "C4"], ["A2", "E3", "G3", "C#4"], ["D3", "F3", "A3", "C4"], ["G2", "F3", "B3", "D4"]]   # C  A7  Dm  G7 (2 compassos cada)
INTRO = 16   # 2 compassos de batida antes da voz


def le(p):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ac", "1", "-ar", str(SR), "/tmp/_s.wav"], check=True)
    w = wave.open("/tmp/_s.wav"); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768


def silabas(x, f0, k):
    """sílabas de UMA palavra: acha os k NÚCLEOS de vogal (picos de volume com voz) e corta nos vales entre eles.
    Devolve, por sílaba: (início, começo da vogal, fim da vogal, fim) em quadros de 5 ms."""
    hop = int(SR * FP / 1000); n = min(len(f0), len(x) // hop)
    e = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2)) for i in range(n)]); e = np.convolve(e, np.ones(5) / 5, "same")
    ativo = np.where(e > 0.05 * e.max())[0]; a, b = int(ativo[0]), int(ativo[-1]) + 1; L = b - a
    pk = [i for i in range(a + 1, b - 1) if f0[i] > 0 and e[i] >= e[i - 1] and e[i] >= e[i + 1]]
    pk.sort(key=lambda i: -e[i]); nuc = []
    for p in pk:
        if all(abs(p - q) >= max(10, 0.16 * L) for q in nuc): nuc.append(p)
        if len(nuc) == k: break
    if len(nuc) < k: nuc = [a + int(L * (j + 0.5) / k) for j in range(k)]
    nuc.sort(); bordas = [a] + [p + int(np.argmin(e[p:q])) for p, q in zip(nuc, nuc[1:])] + [b]
    out = []
    for j, p in enumerate(nuc):
        s0, s1 = bordas[j], bordas[j + 1]; lim = 0.45 * e[p]
        c0 = p
        while c0 > s0 and f0[c0 - 1] > 0 and e[c0 - 1] > lim: c0 -= 1
        c1 = p + 1
        while c1 < s1 and f0[c1] > 0 and e[c1] > lim: c1 += 1
        out.append((s0, c0, max(c1, c0 + 2), s1))
    return out


def arquivo(w):
    import unicodedata
    return "voz/w_" + unicodedata.normalize("NFKD", w).encode("ascii", "ignore").decode().replace(" ", "_") + ".mp3"


def canta_palavra(w, k, notas, t0, nota_ant):
    """a palavra INTEIRA é sintetizada de uma vez (som natural, consoantes intactas); só a vogal de cada sílaba
    estica/encolhe para a vogal cair em cima da batida e durar até a próxima nota"""
    x = le(arquivo(w))
    f0, t = pw.harvest(x, SR, frame_period=FP, f0_floor=60, f0_ceil=400)
    sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    sil = silabas(x, f0, k); med = np.median(f0[f0 > 0]) if (f0 > 0).any() else 120
    fq = FP / 1000; T = [t0 + ini * SEMI for ini, _, _ in notas]
    idx = []; alvo = []; nucleo = []; longo = []
    inicio = T[0] - (sil[0][1] - sil[0][0]) * fq          # a consoante inicial entra antes do tempo
    for j, ((s0, c0, c1, s1), (ini, dur, nt)) in enumerate(zip(sil, notas)):
        pre = list(range(s0, c0)); pos_ = list(range(c1, s1))
        if j + 1 < len(sil): fim_slot = T[j + 1] - (sil[j + 1][1] - sil[j + 1][0]) * fq
        else: fim_slot = T[j] + dur * SEMI * (0.95 if dur < 4 else 1.0)
        agora = inicio + len(idx) * fq
        n_core = max(3, int(round((fim_slot - agora) / fq)) - len(pre) - len(pos_))
        core = list(np.linspace(c0, c1 - 1, n_core).round().astype(int))
        for q, parte in ((0, pre), (1, core), (0, pos_)):
            idx += parte; alvo += [nota(nt)] * len(parte); nucleo += [q] * len(parte); longo += [n_core * fq > 0.33] * len(parte)
    idx = np.array(idx); alvo = np.array(alvo, float); nucleo = np.array(nucleo); fr = np.arange(len(idx)) * fq
    f = alvo.copy()
    # portamento: em cada troca de nota, desliza ~50 ms a partir da nota anterior
    ant = nota_ant or alvo[0]; ult = 0
    for i in range(len(f)):
        if i == 0 or alvo[i] != alvo[i - 1]: ant = alvo[i - 1] if i else (nota_ant or alvo[0]); ult = i
        f[i] *= (ant / alvo[i]) ** np.exp(-(i - ult) * fq / 0.05)
    orig = f0[idx]; dev = np.where(orig > 0, np.log2(np.maximum(orig, 1) / med), 0)
    f *= 2 ** (np.clip(dev, -0.3, 0.3) * 0.15)
    # vibrato só no meio das vogais longas
    viv = np.zeros(len(f)); cnt = 0
    for i in range(len(f)): cnt = cnt + 1 if (nucleo[i] and longo[i]) else 0; viv[i] = np.clip((cnt * fq - 0.2) / 0.2, 0, 1)
    f *= 2 ** (0.02 * np.sin(2 * np.pi * 5.5 * fr) * viv)
    f = np.where((orig > 0) | (nucleo == 1), f, 0.0)          # consoantes surdas continuam surdas (s, f, ch, p...)
    y = pw.synthesize(np.ascontiguousarray(f), np.ascontiguousarray(sp[idx]), np.ascontiguousarray(ap[idx]), SR, FP)
    fade = int(0.008 * SR); y[:fade] *= np.linspace(0, 1, fade); y[-fade:] *= np.linspace(1, 0, fade)
    return (inicio, y), alvo[-1]


def canta_frase(palavras, notas, t0, nota_ant=None):
    out = []; ni = 0
    for w, k in palavras:
        ped, nota_ant = canta_palavra(w, k, notas[ni:ni + k], t0, nota_ant); ni += k; out.append(ped)
    return out, nota_ant


def reverb(x, seg=1.2, mix=0.14):
    k = int(seg * SR); ir = rng.standard_normal(k) * np.exp(-np.arange(k) / SR * 6.9 / seg); ir[:400] = 0
    n = 1 << int(np.ceil(np.log2(len(x) + k))); w = np.fft.irfft(np.fft.rfft(np.r_[x, np.zeros(k)], n) * np.fft.rfft(ir, n), n)[:len(x)]
    return x * (1 - mix) + w / (np.abs(w).max() + 1e-9) * np.abs(x).max() * mix


# ---------- instrumentos ----------
def env(n, a, d): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def surdo(forte): n = int(0.6 * SR); t = np.arange(n) / SR; f = 62 + 40 * np.exp(-t / 0.03); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.22 if forte else 0.06) * (1 if forte else 0.45)
def tamborim(): n = int(0.09 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * 820 * t) * 0.6 + rng.standard_normal(n) * 0.35) * env(n, 0.0005, 0.018) * 0.5
def ganza(ac): n = int(0.07 * SR); x = rng.standard_normal(n); x = np.diff(np.r_[0, x]); return x * env(n, 0.004, 0.02) * (0.22 if ac else 0.1)
def pluck(f, d=0.9, brilho=0.5):  # Karplus-Strong
    n = int(d * SR); p = int(SR / f); buf = rng.uniform(-1, 1, p); y = np.zeros(n)
    for i in range(n): j = i % p; y[i] = buf[j]; buf[j] = 0.997 * (brilho * buf[j] + (1 - brilho) * buf[(j + 1) % p])
    return y * env(n, 0.002, d * 0.5)
def cavaco(acorde): return sum(pluck(nota(nt) * 2, 0.35, 0.6) * 0.18 for nt in acorde[1:])


def batida(n_semi):
    L = int((n_semi * SEMI + 2) * SR); m = np.zeros(L)
    def pos(s, x, g=1.0):
        i = int(s * SEMI * SR); j = min(L, i + len(x)); m[i:j] += x[:j - i] * g
    TAMB = [1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 0, 1, 0, 1]          # telecoteco (2 compassos)
    CAV = [1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 1, 0, 0]
    pc = {}
    for s in range(n_semi):
        c = (s // 8) % 2 == 1
        if s % 8 == 0: pos(s, surdo(False))
        if s % 8 == 4: pos(s, surdo(True))
        if TAMB[s % 16]: pos(s, tamborim(), 0.8 if s % 4 else 1)
        pos(s, ganza(s % 4 == 3))
        ac = ACORDES[(max(0, s - INTRO) // 16) % 4] if s >= INTRO else ACORDES[(s // 8) % 2 * 3]
        if CAV[s % 16]:
            k = tuple(ac)
            if k not in pc: pc[k] = cavaco(ac)
            pos(s, pc[k], 0.9)
        if s % 8 in (0, 4, 6): pos(s, pluck(nota(ac[0]) / 2, 0.7, 0.3) * (0.55 if s % 8 != 6 else 0.35))   # violão de 7 (baixaria)
    return m


if __name__ == "__main__":
    n_semi = INTRO + 16 * len(LETRA) + 10
    bat = batida(n_semi)
    voz = np.zeros(len(bat))
    ant = None
    for k, (fid, palavras, notas) in enumerate(LETRA):
        pedacos, ant = canta_frase(palavras, notas, (INTRO + 16 * k) * SEMI, ant)
        for st, y in pedacos:
            i = max(0, int(st * SR)); j = min(len(voz), i + len(y)); voz[i:j] += y[:j - i]
    voz = reverb(voz / (np.abs(voz).max() + 1e-9), 0.9, 0.08)
    mix = voz * 1.0 + bat / (np.abs(bat).max() + 1e-9) * 0.38
    fim = int((n_semi * SEMI + 1.2) * SR); mix = mix[:fim]; mix[-int(1.0 * SR):] *= np.linspace(1, 0, int(1.0 * SR))
    mix = mix / np.abs(mix).max() * 0.9
    with wave.open("amostra_samba.wav", "wb") as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "amostra_samba.wav", "-af", "loudnorm=I=-14:TP=-1", "-b:a", "192k", "amostra_samba.mp3"], check=True)
    print("ok", round(len(mix) / SR, 2), "s")
