"""Escolhe a melhor tomada de cada parte (texto exato + entonação mais viva), junta a narração com as pausas e
tira o tempo de cada palavra. Rodar com o Python do venv do XTTS (tem faster-whisper e librosa).
uso: montar_voz.py pasta_tomadas            -> som/voz.wav, som/escolhas.json, src/tempos.js
Para trocar uma tomada à mão: som/escolhas_manual.json = {"12": 1, ...}"""
import sys, os, json, re, unicodedata, difflib, subprocess
import numpy as np, soundfile as sf, librosa
from faster_whisper import WhisperModel

PASTA = sys.argv[1]; SR = 24000
P = json.load(open("som/partes.json", encoding="utf-8"))
manual = json.load(open("som/escolhas_manual.json")) if os.path.exists("som/escolhas_manual.json") else {}
def norm(t):
    t = unicodedata.normalize("NFD", t.lower()); t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-z0-9]+", t)
m = WhisperModel("small", device="cpu", compute_type="int8")
cache_f = "som/analise.json"; cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}

def apara(w):  # tira silêncio do começo/fim (limiar -45 dB), deixa 40 ms
    e = np.abs(w); thr = 10 ** (-45 / 20) * max(1e-6, e.max())
    idx = np.where(e > thr)[0]
    if not len(idx): return w, 0
    a = max(0, idx[0] - int(0.04 * SR)); b = min(len(w), idx[-1] + int(0.06 * SR))
    return w[a:b], a

def analisa(f, texto):
    if f in cache: return cache[f]
    w, _ = sf.read(f); w = w.astype(np.float32); w, _ = apara(w)
    a16 = librosa.resample(w, orig_sr=SR, target_sr=16000)
    segs, _ = m.transcribe(a16, language="pt", word_timestamps=True)
    pal = [(x.word.strip(), x.start, x.end) for s in segs for x in s.words]
    txt = " ".join(p[0] for p in pal)
    sim = difflib.SequenceMatcher(None, norm(txt), norm(texto)).ratio()
    f0, _, _ = librosa.pyin(a16, fmin=60, fmax=300, sr=16000); f0 = f0[~np.isnan(f0)]
    tom = float(np.std(12 * np.log2(f0 / np.median(f0)))) if len(f0) > 10 else 0
    dur = len(w) / SR; sobra = dur - (pal[-1][2] if pal else 0)
    r = {"sim": sim, "tom": tom, "dur": dur, "sobra": sobra, "palavras": pal, "txt": txt}
    cache[f] = r; json.dump(cache, open(cache_f, "w"), ensure_ascii=False); return r

ANOS = {"1893": "mil oitocentos e noventa e tres", "1896": "mil oitocentos e noventa e seis", "1897": "mil oitocentos e noventa e sete", "19": "dezenove", "4ª": "quarta", "4a": "quarta"}
def falados(wd):
    for k, v in ANOS.items(): wd = re.sub(r"\b" + re.escape(k) + r"\b", v, wd) if not k.startswith("4") else wd.replace(k, v)
    return norm(wd.replace("XIX", "dezenove"))
def alinhar(p, a):
    leg = p["legenda"].split(); fal = [max(1, len(falados(wd))) for wd in leg]
    alvoN = []
    for wd in leg: alvoN += falados(wd) or [""]
    wh = []; idx = []
    for i, x in enumerate(a["palavras"]):
        for tok in (falados(x[0]) or [""]): wh.append(tok); idx.append(i)
    sm = difflib.SequenceMatcher(None, alvoN, wh, autojunk=False)
    tempo = [None] * len(alvoN); ok = 0; ultB = -1
    for blk in sm.get_matching_blocks():
        for j in range(blk.size): x = a["palavras"][idx[blk.b + j]]; tempo[blk.a + j] = (x[1], x[2]); ok += 1; ultB = max(ultB, idx[blk.b + j])
    ult = max([j for j in range(len(tempo)) if tempo[j]], default=-1)
    fim_fala = tempo[ult][1] if ult >= 0 else a["dur"]
    if ult < len(alvoN) - 1:  # última palavra do roteiro não reconhecida (ex.: "Sertões" ouvido como "Certões"): fica com as palavras faladas que faltam
        falta = len(alvoN) - 1 - ult
        if ultB + 1 < len(a["palavras"]): fim_fala = a["palavras"][min(len(a["palavras"]) - 1, ultB + falta)][2]
        else: fim_fala = a["dur"]
    return ok / max(1, len(alvoN)), tempo, leg, fal, fim_fala, ult == len(alvoN) - 1, len(a["palavras"]) - 1 - ultB

saida = []; escolhas = {}; partes = []; palavras = []; t = 0.35
for p in P:
    cands = []
    for k in range(6):
        f = f"{PASTA}/p{p['id']:03d}_t{k}.wav"
        if os.path.exists(f): a = analisa(f, p["falado"]); cands.append((k, f, a, alinhar(p, a)))
    if str(p["id"]) in manual: k, f, a, al = next(c for c in cands if c[0] == manual[str(p["id"])])
    else: k, f, a, al = max(cands, key=lambda c: (round(c[3][0], 2), c[3][5], c[3][6] == 0, c[2]["tom"]))
    cov, tempo, leg, fal, fim_fala, fecha, extra = al
    escolhas[p["id"]] = {"tomada": k, "cobertura": round(cov, 3), "tom": round(a["tom"], 2), "txt": a["txt"]}
    w, _ = sf.read(f); w = w.astype(np.float32); w, _ = apara(w)
    corte = int(min(len(w) / SR, fim_fala + 0.14) * SR)   # corta "ponto" e murmúrio depois da última palavra
    w = w[:corte]; fade = min(len(w), int(0.06 * SR)); w[-fade:] *= np.linspace(1, 0, fade)
    ini = t; saida.append((int(t * SR), w)); fim = t + len(w) / SR
    partes.append({"id": p["id"], "t0": round(ini, 3), "t1": round(fim, 3)})
    dd = fim - ini
    for j in range(len(tempo)):
        if tempo[j] is None:
            prev = next((tempo[q] for q in range(j - 1, -1, -1) if tempo[q]), (0, 0)); nxt = next((tempo[q] for q in range(j + 1, len(tempo)) if tempo[q]), (dd, dd))
            tempo[j] = (prev[1], max(prev[1] + 0.05, nxt[0]))
    q = 0
    for wd, n in zip(leg, fal):
        a0 = tempo[q][0]; b0 = tempo[min(len(tempo) - 1, q + n - 1)][1]; q += n
        palavras.append({"w": wd, "t0": round(ini + a0, 3), "t1": round(ini + min(b0, dd), 3), "p": p["id"]})
    t = fim + p["pausa"]
    print(p["id"], k, round(cov, 3), fecha, round(a["tom"], 2), flush=True)

N = int((t + 2.0) * SR); voz = np.zeros(N, np.float32)
for i, w in saida: voz[i:i + len(w)] += w
sf.write("som/voz_bruta.wav", voz, SR)
# tratamento aprovado na prévia v2 (corpo, compressão leve, ambiente sutil) e 48 kHz
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "som/voz_bruta.wav", "-af",
    "highpass=f=75,equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.5:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,aecho=0.8:0.85:28|47:0.12|0.08,loudnorm=I=-16:TP=-1.5:LRA=9",
    "-ar", "48000", "-ac", "1", "som/voz.wav"], check=True)
json.dump(escolhas, open("som/escolhas.json", "w"), ensure_ascii=False, indent=1)
open("src/tempos.js", "w").write("export const TEMPOS = " + json.dumps({"dur": round(t + 1.6, 2), "partes": partes, "palavras": palavras}, ensure_ascii=False) + ";\n")
print("duração", round(t, 1), "s")
