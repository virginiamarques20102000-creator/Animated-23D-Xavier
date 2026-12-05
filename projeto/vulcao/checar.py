import json, re
P = json.load(open("som/palavras.json")); FR = []; cur = []
for p in P:
    cur.append(p)
    if re.search(r"[.?!]$", p["w"]): FR.append(cur); cur = []
if cur: FR.append(cur)
norm = lambda s: re.sub(r"[^a-z]", "", s.lower())
src = open("src/planos.ts").read(); erros = []
for m in re.finditer(r"\b[PM]_\((\d+),", src):
    f = int(m.group(1)); fim = src.find("\n  P_(", m.end()); fim2 = src.find("\n  M_(", m.end()); fim = min(x for x in [fim, fim2, len(src)] if x > 0); bloco = src[m.start():fim]
    for k in re.findall(r'\b[wk]: "([a-z]+)"', bloco):
        if k not in [norm(p["w"]) for p in FR[f]]: erros.append((f, k, " ".join(norm(p["w"]) for p in FR[f])))
for m in re.finditer(r"\bT\((\d+), \"([a-z]+)\"", src):
    f, k = int(m.group(1)), m.group(2)
    if k not in [norm(p["w"]) for p in FR[f]]: erros.append((f, k, " ".join(norm(p["w"]) for p in FR[f])))
for e in sorted(set(erros)): print(e[0], e[1], "|", e[2][:160])
print(len(set(erros)), "erros")
