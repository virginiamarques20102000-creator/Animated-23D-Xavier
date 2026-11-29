"""Divide o roteiro em pedaços para a voz (XTTS aceita ~200 caracteres em pt).
Saída: som/partes.json = [{id, par, falado, legenda, pausa}] (pausa = silêncio depois, em s)."""
import re, json
NUM = {"1893": "mil oitocentos e noventa e três", "1896": "mil oitocentos e noventa e seis",
       "1897": "mil oitocentos e noventa e sete", "XIX": "dezenove"}
def falar(t):
    for k, v in NUM.items(): t = t.replace(k, v)
    return t
pars = [p.strip() for p in open("roteiro.txt", encoding="utf-8").read().split("\n\n") if p.strip()]
out = []
def corta(s, lim=170):
    if len(falar(s)) <= lim: return [s]
    # corta na vírgula/dois-pontos mais perto do meio
    cands = [m.end() for m in re.finditer(r"[,:;] ", s)]
    if not cands: return [s]
    meio = len(s) / 2; c = min(cands, key=lambda x: abs(x - meio))
    return corta(s[:c].strip(), lim) + corta(s[c:].strip(), lim)
for pi, p in enumerate(pars):
    frases = re.split(r"(?<=[.?!])\s+", p)
    for fi, f in enumerate(frases):
        pedacos = corta(f)
        for k, s in enumerate(pedacos):
            ultimo_frase = k == len(pedacos) - 1
            ultimo_par = ultimo_frase and fi == len(frases) - 1
            pausa = 0.2 if not ultimo_frase else (0.85 if ultimo_par else 0.45)
            if ultimo_frase and f.endswith("?"): pausa += 0.15
            out.append({"id": len(out), "par": pi, "falado": falar(s), "legenda": s, "pausa": pausa})
json.dump(out, open("som/partes.json", "w"), ensure_ascii=False, indent=1)
print(len(out), "partes; maior", max(len(o["falado"]) for o in out))
