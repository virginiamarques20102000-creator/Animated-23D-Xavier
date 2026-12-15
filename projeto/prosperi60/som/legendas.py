# Legendas: palavras do roteiro com os tempos da transcrição (1 para 1), em blocos curtos.
import json, re
pal = open("roteiro.txt", encoding="utf-8").read().replace("...", "…").split()
tr = [w for w in json.load(open("transcricao.json"))["words"] if w["type"] == "word"]
assert len(pal) == len(tr), (len(pal), len(tr))
blocos, cur = [], []
for i, (p, w) in enumerate(zip(pal, tr)):
    cur.append((p, w["start"], w["end"]))
    txt = " ".join(c[0] for c in cur)
    fim_frase = re.search(r"[.,:…!?]$", p)
    prox = pal[i + 1] if i + 1 < len(pal) else ""
    fraca = p.lower() in {"do", "da", "das", "dos", "de", "na", "no", "a", "o", "e", "uma", "um", "que", "para", "em", "nem", "bem", "as", "os"}
    if fim_frase or (not fraca and (len(cur) >= 3 or len(txt) + len(prox) + 1 > 20)) or len(txt) + len(prox) + 1 > 26:
        blocos.append([cur[0][1], cur[-1][2], txt]); cur = []
if cur: blocos.append([cur[0][1], cur[-1][2], " ".join(c[0] for c in cur)])
# junta "Em 1994," e segura cada bloco até o próximo (máx +0.6 s)
for k, b in enumerate(blocos):
    nxt = blocos[k + 1][0] if k + 1 < len(blocos) else b[1] + 0.8
    b[1] = round(min(nxt - 0.02, b[1] + 0.6), 3); b[0] = round(b[0] - 0.05, 3)
json.dump(blocos, open("legendas.json", "w"), ensure_ascii=False)
open("../cena/js/legendas.js", "w").write("export default " + json.dumps(blocos, ensure_ascii=False) + ";\n")
print(len(blocos)); [print(b) for b in blocos[:12]]
