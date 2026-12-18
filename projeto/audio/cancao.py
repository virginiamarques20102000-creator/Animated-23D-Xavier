"""Estúdio das músicas da Turma do Quintal: instrumental feito por código (ukulele, baixo, xilofone, bateria, palmas)
+ os personagens cantando de verdade: cada pedacinho da letra é falado pela voz do personagem (Fish Audio) e depois
afinado sílaba por sílaba na nota da melodia e encaixado no tempo (vocoder WORLD).
Uso: python cancao.py <ida|volta|fim> <pasta_saida>  →  <nome>.wav + <nome>.json (tempo, refrão, boca de cada um)"""
import sys, os, json, subprocess, numpy as np, pyworld as pw
from scipy.signal import lfilter, butter
sys.path.insert(0, os.path.dirname(__file__))
from quintal_vozes_fish import tts, VOZ

SR = 48000; BPM = 120; SPB = 60 / BPM; BAR = 4 * SPB
TRANSP = {"pingo": -5, "zuzu": -5, "tata": -17, "boi": -17}      # melodias escritas "em Dó"; tocadas em Sol
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def midi(n):
    s = 1 if "#" in n else 0; return 12 * (int(n[-1]) + 1) + NOTE[n[0]] + s
CH = {"C": [0, 4, 7], "G": [7, 11, 14], "Am": [9, 12, 16], "F": [5, 9, 12], "Dm": [2, 5, 9], "Em": [4, 7, 11]}

# ---------------- as três músicas ----------------
# cada linha: (compasso de início, quem canta, [(texto, "nota:tempos nota:tempos ..."), ...])  (tempos em batidas; "_" = pausa)
SONGS = {
 "ida": dict(bars=15, refrao=7, chords="C C F G C F G C G Am F C G F G C".split(),
   lines=[
    (1, "pingo", [("Feche os olhos", "C5:.5 C5:.5 D5:.5 E5:.5 C5:1"), ("conta", "D5:.5 D5:.5"), ("até", "E5:.5 F5:.5"), ("três", "G5:1.5")]),
    (3, "zuzu", [("um", "G4:1"), ("dois", "A4:1"), ("três", "B4:1.5")]),
    (4, "tata", [("O quintal", "C5:.5 E5:.5 G5:1"), ("vai mudar", "G5:.5 A5:.5 G5:1"), ("outra vez", "E5:.5 D5:.5 C5:2")]),
    (7, "todos", [("Imagina", "E5:.5 E5:.5 D5:.5 C5:.5"), ("imagina", "E5:.5 E5:.5 D5:.5 C5:.5"), ("ê ô", "D5:1 B4:1.5")]),
    (9, "todos", [("Pra onde", "C5:.5 C5:.5 C5:.5"), ("a gente vai", "B4:.5 A4:.5 B4:.5 C5:1"), ("ê ô", "A4:1 C5:1.5")]),
    (11, "todos", [("Imagina", "E5:.5 E5:.5 D5:.5 C5:.5"), ("imagina", "E5:.5 E5:.5 D5:.5 C5:.5"), ("ê ô", "D5:1 B4:1.5")]),
    (13, "todos", [("A aventura", "C5:.5 C5:.5 D5:.5 E5:.5 F5:.5"), ("começou", "E5:.5 D5:.5 C5:3")]),
   ]),
 "volta": dict(bars=14, refrao=6, chords="C C F G C G C F G C C F G C C".split(),
   lines=[
    (1, "zuzu", [("O sol", "C5:.5 E5:1"), ("já vai", "E5:.5 F5:.5"), ("dormir", "E5:.5 C5:1.5")]),
    (3, "tata", [("A aventura", "C5:.5 D5:.5 E5:.5 F5:.5 G5:.5"), ("vai sumir", "A5:.5 G5:.5 D5:1.5")]),
    (5, "pingo", [("Vamos voltar", "G4:.5 A4:.5 B4:.5 C5:1.5")]),
    (6, "todos", [("volta", "C5:.5 A4:.5"), ("volta", "C5:.5 A4:.5"), ("volta", "C5:.5 A4:.5"), ("pro quintal", "G4:.5 A4:.5 G4:2")]),
    (8, "todos", [("pula", "D5:.5 B4:.5"), ("pula", "D5:.5 B4:.5"), ("pula", "D5:.5 B4:.5"), ("que legal", "C5:.5 D5:.5 C5:2")]),
    (10, "todos", [("volta", "C5:.5 A4:.5"), ("volta", "C5:.5 A4:.5"), ("volta", "C5:.5 A4:.5"), ("pro quintal", "G4:.5 A4:.5 G4:2")]),
    (12, "todos", [("A turminha", "C5:.5 C5:.5 D5:.5 E5:.5"), ("vai voltar", "D5:.5 D5:.5 C5:3")]),
   ]),
 "boi": dict(bars=4, refrao=1, chords="C C G F C C".split(), hook="G5 E5 G5 G5 A5 G5 F5 E5".split(),
   lines=[
    (1, "todos", [("Boi boi boi", "G5:1 E5:1 G5:1"), ("boi da cara preta", "G5:.5 A5:.5 G5:.5 F5:.5 E5:.5 D5:1.5")]),
    (3, "todos", [("é nosso amigo", "E5:.5 F5:.5 G5:.5 A5:.5 G5:.5 F5:.5"), ("não precisa ter careta", "F5:.5 E5:.5 D5:.5 E5:.5 F5:.5 E5:.5 D5:.5 C5:1.5")]),
   ]),
 "boi_ep": dict(bars=10, refrao=1, chords="C C G F C C G F G F C C".split(), hook="G5 E5 G5 G5 A5 G5 F5 E5".split(),
   lines=[
    (1, "todos", [("Boi boi boi", "G5:1 E5:1 G5:1"), ("boi da cara preta", "G5:.5 A5:.5 G5:.5 F5:.5 E5:.5 D5:1.5")]),
    (3, "todos", [("é nosso amigo", "E5:.5 F5:.5 G5:.5 A5:.5 G5:.5 F5:.5"), ("não precisa ter careta", "F5:.5 E5:.5 D5:.5 E5:.5 F5:.5 E5:.5 D5:.5 C5:1.5")]),
    (5, "boi", [("Eu sou o boi", "E5:.5 F5:.5 G5:.5 G5:1.5"), ("boi da cara preta", "G5:.5 A5:.5 G5:.5 F5:.5 E5:.5 D5:1.5")]),
    (7, "todos", [("vem brincar com a gente", "E5:.5 F5:.5 G5:.5 A5:.5 G5:.5 F5:.5 E5:.5"), ("boi da cara preta", "F5:.5 E5:.5 D5:.5 E5:.5 D5:.5 C5:1.5")]),
    (9, "todos", [("é nosso amigo", "E5:.5 F5:.5 G5:.5 A5:.5 G5:.5 F5:.5"), ("não precisa ter careta", "F5:.5 E5:.5 D5:.5 E5:.5 F5:.5 E5:.5 D5:.5 C5:2.5")]),
   ]),
 "fim": dict(bars=11, refrao=1, chords="C C G C F G C G C F G C".split(),
   lines=[
    (1, "todos", [("tchau", "G4:.5"), ("tchau", "C5:.5"), ("tchau", "G4:.5"), ("tchau", "C5:.5"), ("até amanhã", "D5:.5 E5:.5 D5:.5 C5:2")]),
    (3, "pingo", [("A turma", "C5:.5 C5:.5 D5:.5"), ("do quintal", "E5:.5 D5:.5 C5:1")]),
    (4, "zuzu", [("vai brincar", "E5:.5 F5:.5 G5:.5"), ("de novo", "G5:.5 E5:.5 C5:1")]),
    (5, "todos", [("tchau", "G4:.5"), ("tchau", "C5:.5"), ("tchau", "G4:.5"), ("tchau", "C5:.5"), ("até amanhã", "D5:.5 E5:.5 D5:.5 C5:2")]),
    (7, "tata", [("bate palma", "G4:.5 G4:.5 E4:.5 E4:1")]),
    (8, "todos", [("um", "C5:1"), ("dois", "D5:1"), ("três", "E5:1.5")]),
    (9, "todos", [("tchau", "G4:.5"), ("tchau", "C5:.5"), ("tchau", "G4:.5"), ("tchau", "C5:.5"), ("até amanhã", "D5:.5 E5:.5 D5:.5 C5:3")]),
   ]),
}

# ---------------- canto: fala → sílabas → notas ----------------
CACHE = "out/quintal/canto_cache"
import unicodedata, difflib, urllib.request, uuid
def _norm(x):
    x = unicodedata.normalize("NFD", x.lower()); return "".join(c for c in x if c.isalpha())
def confere(path, texto):
    b = uuid.uuid4().hex; data = open(path, "rb").read()
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"model_id\"\r\n\r\nscribe_v1\r\n--{b}\r\nContent-Disposition: form-data; name=\"language_code\"\r\n\r\npor\r\n"
            f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n").encode() + data + f"\r\n--{b}--\r\n".encode()
    try:
        r = urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}", "xi-api-key": "proxy-injected"}), timeout=60)
        got = json.load(r).get("text", "")
    except Exception as e:
        print("  stt falhou", e); return 0.5
    a, c = _norm(texto), _norm(got)
    if a == "eo": return 1.0 if c in ("eo", "eoo", "eho", "eou", "ehoh", "ohoh", "eoh") else 0.3
    return difflib.SequenceMatcher(None, a, c).ratio()
def falado(voz, texto):
    os.makedirs(CACHE, exist_ok=True); p = f"{CACHE}/{voz}_{texto.replace(' ', '_')}.mp3"
    if not os.path.exists(p + ".ok"):  # grava, confere com transcrição e regrava até sair a palavra certa
        best = (-1, None)
        for k in range(6):
            q = p + f".{k}.mp3"; tts(texto[0].upper() + texto[1:] + "!", voz, q); sc = confere(q, texto)
            if sc > best[0]: best = (sc, q)
            if sc >= 0.85: break
        os.replace(best[1], p); open(p + ".ok", "w").write(str(best[0]))
        for k in range(6):
            if os.path.exists(p + f".{k}.mp3"): os.remove(p + f".{k}.mp3")
        print(f"  {voz:5s} {texto!r}: nota {best[0]:.2f}", flush=True)
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-af", "silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(np.float64) / 32768
    return a / (np.abs(a).max() + 1e-9) * 0.5

def cantar(voz, texto, notas):
    """devolve o áudio do pedacinho cantado (começa na 1ª nota) e a lista de notas [(midi, dur_s)]"""
    x = falado(voz, texto); FP = 5.0
    f0, t = pw.harvest(x, SR, f0_floor=90, f0_ceil=800, frame_period=FP)
    sp = pw.cheaptrick(x, f0, t, SR); ap = pw.d4c(x, f0, t, SR)
    n = len(f0); e = np.array([np.sqrt((x[int(i * FP * SR / 1000): int((i + 2) * FP * SR / 1000)] ** 2).mean() + 1e-12) for i in range(n)])
    es = np.convolve(e, np.ones(7) / 7, "same")
    ns = [(midi(a.split(":")[0]) + TRANSP[voz], float(a.split(":")[1]) * SPB) for a in notas.split()]
    k = len(ns)
    # fronteiras das sílabas = vales mais fundos da energia
    cand = [i for i in range(4, n - 4) if es[i] <= es[i - 1] and es[i] <= es[i + 1] and es[i] < 0.6 * es[max(0, i - 25): i + 25].max()]
    cand.sort(key=lambda i: es[i]); B = []
    for c in cand:
        if len(B) == k - 1: break
        if all(abs(c - b) > 14 for b in B) and 8 < c < n - 8: B.append(c)
    while len(B) < k - 1:  # faltou vale: divide o maior pedaço ao meio
        pts = sorted([0] + B + [n]); g = max(range(len(pts) - 1), key=lambda j: pts[j + 1] - pts[j]); B.append((pts[g] + pts[g + 1]) // 2)
    bounds = sorted([0] + B + [n])
    # mapa de tempo: cada sílaba vai para a sua nota; a consoante do começo fica no tempo natural
    src_t, dst_t = [0.0], [0.0]; T0 = 0.0
    for j, (m, d) in enumerate(ns):
        a, b = bounds[j], bounds[j + 1]; sd = (b - a) * FP / 1000
        dd = d * (0.92 if j == k - 1 else 1.0)
        v = next((i for i in range(a, b) if f0[i] > 0), b); pre = min((v - a) * FP / 1000, 0.4 * dd, sd)
        if pre > 0.005: src_t.append(a * FP / 1000 + pre); dst_t.append(T0 + pre)
        src_t.append(b * FP / 1000); dst_t.append(T0 + dd); T0 += d
    total = T0; tout = np.arange(0, dst_t[-1], FP / 1000)
    srcf = np.clip(np.interp(tout, dst_t, src_t) * 1000 / FP, 0, n - 1)
    idx = np.round(srcf).astype(int)
    sp2, ap2 = sp[idx], ap[idx]; vo = f0[idx] > 0
    # altura: nota da sílaba, com deslizada curta entre notas e vibrato nas notas longas
    on = np.cumsum([0] + [d for _, d in ns]); f2 = np.zeros(len(tout))
    for i, tt in enumerate(tout):
        j = min(k - 1, np.searchsorted(on, tt, side="right") - 1); m = ns[j][0]; u = tt - on[j]
        if j > 0 and u < 0.05: m = ns[j - 1][0] + (m - ns[j - 1][0]) * (0.5 - 0.5 * np.cos(np.pi * u / 0.05))
        if u > 0.22 and ns[j][1] > 0.4: m += 0.28 * np.sin(2 * np.pi * 5.6 * (u - 0.22)) * min(1, (u - 0.22) / 0.2)
        f2[i] = 440 * 2 ** ((m - 69) / 12) if vo[i] else 0
    y = pw.synthesize(np.ascontiguousarray(f2), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), SR, FP)
    nf = int(0.02 * SR); y[-nf:] *= np.linspace(1, 0, nf)
    return y / (np.sqrt((y[y != 0] ** 2).mean()) + 1e-9) * 0.12, ns


# ---------------- canto natural: a frase inteira cantada pela voz do personagem ----------------
import re
SIL = re.compile(r"[aeiouáéíóúâêôãõàü]+")
def silabas(w): return max(1, len(SIL.findall(w.lower())))
def stt_words(path):
    b = uuid.uuid4().hex; data = open(path, "rb").read()
    flds = {"model_id": "scribe_v1", "language_code": "por", "timestamps_granularity": "word", "tag_audio_events": "false"}
    body = b"".join(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode() for k, v in flds.items())
    body += f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.mp3\"\r\nContent-Type: audio/mpeg\r\n\r\n".encode() + data + f"\r\n--{b}--\r\n".encode()
    for k in range(4):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request("https://api.elevenlabs.io/v1/speech-to-text", data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}", "xi-api-key": "proxy-injected"}), timeout=90))
            return r.get("text", ""), [w for w in r.get("words", []) if w.get("type") == "word"]
        except Exception as e:
            print("  stt de novo", e)
    return "", []
def _n2(x):
    x = _norm(x); return {"eu": "eo", "e": "e", "o": "o"}.get(x, x)
def linha_cantada(voz, texto):
    """grava a frase cantada (Fish, marcação [cantando]) até a transcrição bater; devolve caminho + palavras com tempo"""
    os.makedirs(CACHE, exist_ok=True); p = f"{CACHE}/L_{voz}_{_norm(texto)[:60]}.mp3"
    if os.path.exists(p + ".json"): return p, json.load(open(p + ".json"))
    best = (-1, None, None)
    for k in range(7):
        q = p + f".{k}.mp3"; tts("[cantando] " + texto, voz, q); txt, ws = stt_words(q)
        a = "".join(_n2(w) for w in texto.split()); c = "".join(_n2(w["text"]) for w in ws)
        sc = difflib.SequenceMatcher(None, a, c).ratio()
        if sc > best[0]: best = (sc, q, ws)
        print(f"    {voz} tentativa {k}: {sc:.2f} '{txt}'", flush=True)
        if sc >= 0.9: break
    os.replace(best[1], p); json.dump(best[2], open(p + ".json", "w"))
    for k in range(7):
        if os.path.exists(p + f".{k}.mp3"): os.remove(p + f".{k}.mp3")
    return p, best[2]

def plano_linha(frases, voz):
    """palavras da letra com o tempo (s, a partir do início da frase) e a nota de cada uma"""
    out = []; t = 0.0
    for texto, notas in frases:
        ns = [(midi(a.split(":")[0]) + TRANSP[voz], float(a.split(":")[1]) * SPB) for a in notas.split()]
        ws = texto.split(); sy = [silabas(w) for w in ws]; tot = sum(sy)
        # distribui as notas entre as palavras pelas sílabas
        k = 0; acc = 0
        for w, n in zip(ws, sy):
            nn = max(1, round(n * len(ns) / tot)) if w != ws[-1] else len(ns) - k
            nn = max(1, min(nn, len(ns) - k - (len(ws) - 1 - ws.index(w)))) if w != ws[-1] else max(1, nn)
            seg = ns[k:k + nn] or ns[-1:]; d = sum(x[1] for x in seg)
            out.append({"w": w, "t": round(t + acc, 3), "slot": d, "nota": seg[0][0]}); acc += d; k += nn
        t += sum(x[1] for x in ns)
    return out, t

def cantar_linha(voz, frases):
    texto = " ".join(f for f, _ in frases)
    plano, total = plano_linha(frases, voz)
    path, ws = linha_cantada(voz, texto)
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]), np.int16).astype(np.float64) / 32768
    # casa as palavras da letra com as palavras ouvidas
    A = [_n2(p["w"]) for p in plano]; B = [_n2(w["text"]) for w in ws]
    tm = [None] * len(A)
    for blk in difflib.SequenceMatcher(None, A, B).get_matching_blocks():
        for j in range(blk.size): tm[blk.a + j] = (ws[blk.b + j]["start"], ws[blk.b + j]["end"])
    if all(v is None for v in tm): tm[0] = (0.0, len(x) / SR * 0.2)
    # palavras não reconhecidas: tempo interpolado entre as vizinhas
    for i in range(len(tm)):
        if tm[i] is None:
            a = next((tm[j][1] for j in range(i - 1, -1, -1) if tm[j]), 0.0)
            b = next((tm[j][0] for j in range(i + 1, len(tm)) if tm[j]), len(x) / SR)
            run = [j for j in range(i, len(tm)) if tm[j] is None]; run = run[: next((q for q, j in enumerate(run) if j != i + q), len(run))]
            step = (b - a) / len(run)
            for q, j in enumerate(run): tm[j] = (a + q * step, a + (q + 1) * step)
    FP = 5.0
    f0, tt = pw.harvest(x, SR, f0_floor=100, f0_ceil=900, frame_period=FP)
    sp = pw.cheaptrick(x, f0, tt, SR); ap = pw.d4c(x, f0, tt, SR); n = len(f0)
    mid = np.where(f0 > 0, 69 + 12 * np.log2(np.maximum(f0, 1) / 440), np.nan)
    # oitava da frase: a mais perto do jeito que ele cantou
    dif = []
    for p, (s0, e0) in zip(plano, tm):
        seg = mid[int(s0 * 200): max(int(s0 * 200) + 1, int(e0 * 200))]
        if np.isfinite(seg).any(): dif.append(p["nota"] - np.nanmedian(seg))
    oit = -12 * round(np.median(dif) / 12) if dif else 0
    # mapa de tempo palavra por palavra (cada palavra começa na sua batida)
    src, dst, words = [], [], []
    for i, (p, (s, e)) in enumerate(zip(plano, tm)):
        s = max(0.0, s - 0.03); e = min(len(x) / SR, e + 0.03)
        if i + 1 < len(tm): e = min(e, max(s + 0.05, tm[i + 1][0] - 0.02))
        L = max(0.05, e - s); want = p["slot"] * 0.93; r = np.clip(want / L, 0.6, 1.8); Ld = min(L * r, p["slot"] * 0.97)
        src += [s, e]; dst += [p["t"], p["t"] + Ld]; words.append((p, s, e, p["t"], p["t"] + Ld))
    tout = np.arange(0, total + 0.3, FP / 1000)
    inword = np.zeros(len(tout), bool); srcf = np.zeros(len(tout)); f2 = np.zeros(len(tout))
    for (p, s, e, d0, d1) in words:
        sel = (tout >= d0) & (tout < d1); inword |= sel
        srcf[sel] = s + (tout[sel] - d0) / max(1e-3, d1 - d0) * (e - s)
        seg = mid[int(s * 200): max(int(s * 200) + 1, int(e * 200))]; med = np.nanmedian(seg) if np.isfinite(seg).any() else p["nota"]
        idx = np.clip(np.round(srcf[sel] * 200).astype(int), 0, n - 1); m = mid[idx]
        tgt = p["nota"] + oit + 0.45 * (m - med)        # vai para a nota da melodia, mantendo um pouco do jeito natural
        f2[sel] = np.where(np.isfinite(m), 440 * 2 ** ((tgt - 69) / 12), 0)
    idx = np.clip(np.round(srcf * 200).astype(int), 0, n - 1)
    sp2 = sp[idx].copy(); ap2 = ap[idx].copy(); f2[~inword] = 0; sp2[~inword] *= 1e-6
    # tira estalos: buracos curtos sem voz no meio de vogal viram voz, pedacinhos isolados de voz somem
    v = f2 > 0
    for i in range(1, len(v) - 6):
        if v[i - 1] and not v[i] and v[i:i + 6].any() and inword[i]:
            j = i + np.argmax(v[i:i + 6]); f2[i:j] = np.linspace(f2[i - 1], f2[j], j - i + 2)[1:-1]
    y = pw.synthesize(np.ascontiguousarray(f2), np.ascontiguousarray(sp2), np.ascontiguousarray(ap2), SR, FP)
    # fade curto em cada palavra
    env = np.zeros(len(y))
    for (p, s, e, d0, d1) in words:
        a, b = int(d0 * SR), min(len(y), int(d1 * SR)); m = b - a
        if m > 0: w = np.ones(m); k = min(m // 3, int(0.012 * SR)); w[:k] = np.linspace(0, 1, k); k2 = min(m // 3, int(0.04 * SR)); w[-k2:] = np.linspace(1, 0, k2); env[a:b] = w
    y = y * env
    nz = y[np.abs(y) > 1e-4]
    return y / (np.sqrt((nz ** 2).mean()) + 1e-9) * 0.12, [(p["w"], d0, d1, p["nota"] + oit) for (p, s, e, d0, d1) in words]

# ---------------- instrumentos ----------------
rng = np.random.default_rng(7)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def ks(f, dur, bright=0.5, amp=1.0):  # corda dedilhada (Karplus-Strong) → ukulele
    N = int(SR / f); buf = rng.uniform(-1, 1, N) * amp; out = np.zeros(int(dur * SR)); i = 0
    for t in range(len(out)):
        out[t] = buf[i]; nxt = buf[(i + 1) % N]; buf[i] = 0.996 * (bright * buf[i] + (1 - bright) * nxt) if True else 0; i = (i + 1) % N
    return out
_ks = {}
def uke(m, dur, amp):
    key = (m, round(dur, 2))
    if key not in _ks: _ks[key] = ks(hz(m), dur, 0.5)
    return _ks[key] * amp
def glock(m, dur=1.2):
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 9) + 0.15 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 20)) * np.exp(-t * 3.2) * np.minimum(1, t / 0.002)
def bass(m, dur):
    t = np.arange(int(dur * SR)) / SR; f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3) * np.minimum(1, t / 0.005) * np.minimum(1, (dur - t) / 0.02)
def kick():
    t = np.arange(int(0.25 * SR)) / SR; return np.sin(2 * np.pi * (50 + 90 * np.exp(-t * 30)) * t) * np.exp(-t * 14)
def snare():
    t = np.arange(int(0.2 * SR)) / SR; n = rng.standard_normal(len(t)); b, a = butter(2, 1500 / (SR / 2), "high")
    return lfilter(b, a, n) * np.exp(-t * 22) * 0.6 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30) * 0.4
def hat():
    t = np.arange(int(0.05 * SR)) / SR; b, a = butter(2, 7000 / (SR / 2), "high"); return lfilter(b, a, rng.standard_normal(len(t))) * np.exp(-t * 90)
def clap():
    t = np.arange(int(0.18 * SR)) / SR; b, a = butter(2, [900 / (SR / 2), 4000 / (SR / 2)], "band"); n = lfilter(b, a, rng.standard_normal(len(t)))
    env = sum(np.exp(-np.maximum(0, t - d) * 60) * (t >= d) for d in [0, 0.008, 0.017]) ; return n * env * 0.5
def reverb(x, sec=1.2, mix=0.18):
    n = int(sec * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 5); b, a = butter(1, 5000 / (SR / 2)); ir = lfilter(b, a, ir); ir /= np.sqrt((ir ** 2).sum())
    from scipy.signal import fftconvolve
    return x + mix * fftconvolve(x, ir)[: len(x)]

def fazer(nome, outdir):
    S = SONGS[nome]; nb = S["bars"] + 1; N = int((nb * BAR + 2.5) * SR)
    trilha = {k: np.zeros(N) for k in ["uke", "bass", "glock", "drum", "clap"]}
    vozes = {k: np.zeros(N) for k in ["pingo", "zuzu", "tata", "boi"]}
    def put(buf, sig, t0, amp=1.0):
        i = int(t0 * SR); e = min(N, i + len(sig))
        if e > i and i >= 0: buf[i:e] += amp * sig[: e - i]
    TR = -5
    chords = S["chords"]
    for b in range(nb):
        c = chords[min(b, len(chords) - 1)]; root = 55 + TR + CH[c][0] if CH[c][0] < 9 else 43 + TR + CH[c][0]
        t0 = b * BAR; last = b == nb - 1
        # ukulele: batida "baixo, baixo-cima, cima-baixo-cima"
        pat = [(0, 1), (1, .8), (1.5, .55), (2.5, .55), (3, .8), (3.5, .55)] if not last else [(0, 1)]
        for bt, a in pat:
            for s, iv in enumerate(CH[c] + [CH[c][0] + 12]):
                put(trilha["uke"], uke(60 + TR + iv, 0.9 if not last else 2.5, a * 0.22), t0 + bt * SPB + s * 0.012 * (1 if bt % 1 == 0 else -1) + 0.02)
        # baixo
        for bt, iv in ([(0, 0), (1.5, 7), (2, 7), (3, 0)] if not last else [(0, 0)]):
            put(trilha["bass"], bass(root - 12 + iv, 0.45 if not last else 2.0), t0 + bt * SPB, 0.5)
        # bateria (entra depois do 1º compasso)
        if b >= 1 and not last:
            for bt in [0, 2]: put(trilha["drum"], kick(), t0 + bt * SPB, 0.8)
            for bt in [1, 3]: put(trilha["drum"], snare(), t0 + bt * SPB, 0.45)
            for k in range(8): put(trilha["drum"], hat(), t0 + k * SPB / 2, 0.18 if k % 2 else 0.25)
            if b >= S["refrao"]:
                for bt in [1, 3]: put(trilha["clap"], clap(), t0 + bt * SPB, 0.6)
        if last: put(trilha["drum"], kick(), t0, 0.9); put(trilha["drum"], snare(), t0, 0.5)
    # vozes
    falas = []
    for bar, quem, frases in S["lines"]:
        t = bar * BAR; quemv = ["pingo", "zuzu", "tata"] if quem == "todos" else [quem]
        pal = None
        for k, v in enumerate(quemv):
            print(f"  {nome}: {v} canta '{' '.join(f for f, _ in frases)}'", flush=True)
            y, ws = cantar_linha(v, frases)
            put(vozes[v], y, t + 0.01 * k, 0.72 if quem == "todos" else 1.0)
            if pal is None or v == "pingo": pal = ws
        for w, d0, d1, m in pal:  # xilofone acompanha cada palavra, baixinho
            put(trilha["glock"], glock(m + 12 if m > 60 else m + 24, 0.7), t + d0, 0.04)
            falas.append({"t": round(t + d0, 2), "fim": round(t + d1, 2), "quem": quem, "palavra": w, "linha": bar})
    # introdução: o xilofone toca o gancho do refrão
    for k, nn in enumerate(S.get("hook", ["E5", "E5", "D5", "C5", "E5", "E5", "D5", "C5"])):
        put(trilha["glock"], glock(midi(nn) + 12 + TR, 0.8), k * SPB / 2, 0.09)
    voz = sum(vozes.values()); voz = reverb(voz, 1.0, 0.12)
    inst = trilha["uke"] * 0.9 + trilha["bass"] * 0.9 + reverb(trilha["glock"], 1.4, 0.3) + trilha["drum"] * 0.6 + reverb(trilha["clap"], 0.6, 0.2) * 0.5
    # a música abaixa um pouquinho quando eles cantam
    env = np.convolve(np.abs(voz), np.ones(2400) / 2400, "same"); duck = 1 - 0.25 * np.clip(env / (env.max() * 0.3 + 1e-9), 0, 1)
    mix = inst * 0.55 * duck + voz * 1.25
    mix /= np.abs(mix).max() / 0.9
    dur = (nb - 1) * BAR + 1.3; mix = mix[: int(dur * SR)]; mix[-int(0.9 * SR):] *= np.linspace(1, 0, int(0.9 * SR)) ** 1.5
    os.makedirs(outdir, exist_ok=True); out = f"{outdir}/{nome}.wav"
    inst2 = inst[: int(dur * SR)] / (np.abs(inst).max() + 1e-9) * 0.8
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", f"{outdir}/{nome}_inst.wav"], input=(inst2 * 32767).astype(np.int16).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", out], input=(mix * 32767).astype(np.int16).tobytes(), check=True)
    boca = {}
    for k, v in vozes.items():
        n = len(v) // 480; e = np.sqrt((v[: n * 480].reshape(n, 480) ** 2).mean(1)); boca[k] = [round(float(x), 2) for x in np.clip(e / (np.percentile(e[e > 1e-4], 90) + 1e-9), 0, 1)] if (e > 1e-4).any() else [0] * n
    json.dump({"arquivo": out, "dur": round(dur, 2), "bpm": BPM, "beat0": 0.0, "refrao": S["refrao"] * BAR, "falas": falas, "boca": boca}, open(f"{outdir}/{nome}.json", "w"))
    print(nome, "pronta:", round(dur, 1), "s, refrão em", S["refrao"] * BAR, "s")

if __name__ == "__main__":
    fazer(sys.argv[1], sys.argv[2])
