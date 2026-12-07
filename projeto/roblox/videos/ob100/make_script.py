"""roteiro.md -> script.txt (one sentence per line, @tags) for tools/voice_sentences.py"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
U = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove".split()
T = {2: "vinte", 3: "trinta", 4: "quarenta", 5: "cinquenta", 6: "sessenta", 7: "setenta", 8: "oitenta", 9: "noventa"}
def num(n):
    if n == 100: return "cem"
    if n < 20: return U[n]
    t, u = divmod(n, 10)
    return T[t] + (" e " + U[u] if u else "")
out = []
src = open(os.path.join(HERE, "roteiro.md"), encoding="utf-8").read().split("### Notas")[0]
skip = True
for line in src.splitlines():
    s = line.strip()
    if s.startswith("## ABERTURA"):
        out.append("@intro"); skip = False; continue
    if skip or not s or s == "---" or s.startswith("###"):
        continue
    m = re.match(r"## FASE (\d+) — (.+?) \(", s)
    if m:
        out.append(f"@phase {m.group(1)} {m.group(2)}"); continue
    if s.startswith("## FECHAMENTO"):
        out.append("@outro"); continue
    m = re.match(r"\*\*DIA (\d+)\*\*", s)
    if m:
        n = int(m.group(1)); out.append(f"@day {n}"); out.append(f"Dia {num(n)}."); continue
    s = s.replace("**", "").replace("…", "...")
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ\"“])", s) if x.strip()]
    # Kokoro garbles sentences of 1-3 words when read alone: glue them to a neighbour of the same paragraph
    merged = []
    carry = ""
    for i, x in enumerate(sents):
        if len(x.split()) <= 3:
            if merged:
                merged[-1] += " " + x
            else:
                carry += x + " "
            continue
        merged.append(carry + x); carry = ""
    if carry:
        merged.append(carry.strip())
    out.extend(merged)
open(os.path.join(HERE, "script.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(len([l for l in out if not l.startswith("@")]), "sentences")
