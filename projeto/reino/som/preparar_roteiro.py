# Converte roteiro_original.md (texto do usuário) em roteiro_pt.txt: um parágrafo por linha, números por extenso
# ("DIA 1" -> "Dia um.", "30 dias" -> "trinta dias") para a voz ler direito.
import re
U = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove".split()
D = {20: "vinte", 30: "trinta"}
def ext(n):
    n = int(n)
    if n < 20: return U[n]
    d, u = divmod(n, 10); return D[d * 10] + ("" if u == 0 else " e " + U[u])
out = []
for p in [p.strip() for p in open("roteiro_original.md").read().split("\n\n") if p.strip()]:
    m = re.fullmatch(r"DIA (\d+)(?: — (.+))?", p)
    if m:
        out.append(f"Dia {ext(m.group(1))}.")
        if m.group(2): tt = m.group(2).lower(); tt = tt[0].upper() + tt[1:]; out.append(tt if tt[-1] in "?!." else tt + ".")
        continue
    p = re.sub(r"DIA (\d+)", lambda m: "dia " + ext(m.group(1)), p)
    p = re.sub(r"\b(\d+)\b", lambda m: ext(m.group(1)), p)
    out.append(p)
open("roteiro_pt.txt", "w").write("\n".join(out) + "\n"); print(len(out), "parágrafos,", sum(len(p.split()) for p in out), "palavras")
