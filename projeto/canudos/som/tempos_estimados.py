"""Tempos provisórios (antes da voz pronta), só para testar as cenas."""
import json
P = json.load(open("som/partes.json", encoding="utf-8"))
t = 0.3; partes = []; pal = []
for p in P:
    d = len(p["falado"]) * 0.072; partes.append({"id": p["id"], "t0": round(t, 3), "t1": round(t + d, 3)})
    ws = p["legenda"].split(); tot = sum(len(w) + 1 for w in ws); a = t
    for w in ws: b = a + d * (len(w) + 1) / tot; pal.append({"w": w, "t0": round(a, 3), "t1": round(b, 3), "p": p["id"]}); a = b
    t += d + p["pausa"]
open("src/tempos.js", "w").write("export const TEMPOS = " + json.dumps({"dur": round(t + 1.5, 2), "partes": partes, "palavras": pal}, ensure_ascii=False) + ";\n")
print("dur", round(t, 1))
