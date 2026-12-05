"""Gera src/planos_gerados.ts: um plano (ou dois, nas frases longas) por frase do roteiro, a partir da frase 6.
Lugar = por parágrafo (LOC); ação = por palavras da frase (REGRAS) com correções à mão (OV); enquadramento e movimento
em rodízio para não repetir; o personagem fica nos terços (câmera deslocada no sentido em que ele anda).
Uso: python3 gerar_planos.py  (lê roteiro_pt.txt e som/palavras.json)"""
import json, re, unicodedata
norm = lambda w: re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", w.lower()))
P = json.load(open("som/palavras.json"))
FR, cur = [], []
for p in P:
    cur.append(p)
    if re.search(r"[.?!]$", p["w"]): FR.append(cur); cur = []
# parágrafo de cada frase
pars = [l.strip() for l in open("roteiro_pt.txt") if l.strip()]
PAR = []
for k, par in enumerate(pars, 1):
    for w in par.split():
        if re.search(r"[.?!]$", w): PAR.append(k)
assert len(PAR) == len(FR), (len(PAR), len(FR))
LOC = [(5, "fundo"), (6, "bosque"), (8, "abrigo"), (9, "dentro1"), (11, "base1"), (12, "dentro1"), (14, "base1"), (16, "caverna"), (18, "base1"), (20, "borda"), (21, "dentro1"), (23, "borda"),
  (24, "ponte"), (26, "bosque"), (28, "ponte"), (29, "borda"), (31, "ponte"), (36, "base2"), (37, "dentro2"), (38, "borda"), (39, "base2"), (40, "caverna"), (44, "camara"), (47, "caverna"), (48, "dentro2"),
  (49, "caverna"), (51, "dentro2"), (53, "base2"), (54, "camara"), (55, "caverna"), (56, "minas"), (57, "caverna"), (61, "borda"), (62, "base2"), (63, "dentro2"), (66, "dentro3"), (71, "base3"), (72, "dentro3"),
  (74, "tunel"), (76, "subida"), (78, "tunel"), (79, "subida"), (81, "plantacao"), (82, "bosque"), (84, "plantacao"), (91, "cratera"), (93, "dentro3"), (94, "base3"), (95, "dentro3"), (97, "caverna"),
  (98, "minas"), (105, "caverna"), (108, "camara"), (110, "ponte"), (112, "camara"), (114, "base3"), (115, "dentro3"), (119, "plantaseca"), (123, "plantasub"), (131, "base3"), (134, "fundo"), (135, "lagoa"),
  (138, "borda"), (142, "base3"), (144, "cratera"), (145, "base3"), (148, "subida"), (150, "alto"), (155, "caverna"), (156, "minas"), (162, "camara"), (164, "caverna"), (166, "base4"), (168, "dentro4"),
  (171, "dentro3"), (176, "camara"), (182, "fundo"), (185, "subida"), (188, "corredor"), (196, "subida"), (198, "corredor"), (199, "cratera"), (201, "base3"), (202, "dentro3"), (205, "tunel"), (207, "base3"),
  (211, "plantaseca"), (217, "alto"), (220, "base4"), (227, "tunel"), (230, "alto"), (235, "alto2"), (239, "subida"), (245, "dentro3"), (248, "base5"), (249, "dentro4"), (253, "base5"), (259, "corredor"),
  (264, "alto2"), (274, "subida"), (278, "borda"), (279, "camara"), (284, "borda"), (289, "alto2"), (293, "subida"), (295, "alto2"), (296, "corredor"), (303, "cratera"), (304, "corredor"), (307, "alto2"),
  (309, "corredor"), (315, "subida"), (320, "externo")]
def loc(par):
    l = None
    for k, v in LOC:
        if par >= k: l = v
    return l
# dia de cada frase
DIA = []; d = 1
for i, fr in enumerate(FR):
    t = norm(fr[0]["w"])
    if t == "dia" and len(fr) <= 5: d = {"um": 1, "dois": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11, "doze": 12, "treze": 13, "catorze": 14, "quinze": 15,
        "dezesseis": 16, "dezessete": 17, "dezoito": 18, "dezenove": 19, "vinte": 20, "trinta": 30}[norm(fr[1]["w"])] + (0 if len(fr) == 2 else {"um": 1, "dois": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9}[norm(fr[-1]["w"])])
    DIA.append(d)
# ação pela frase (primeira regra que casa); k = palavra-chave para sincronizar
REGRAS = [
  (r"^dia (um|dois|tres|quatro|cinco|seis|sete|oito|nove|dez|onze|doze|treze|catorze|quinze|dezesseis|dezessete|dezoito|dezenove|vinte|trinta)( e \w+)?$", "dia"),
  (r"\b(dez|vinte) dias$", "vista"),
  (r"\berupcao\b", "erupcao"), (r"\blancado\b", "lancado"), (r"\bexplos", "explosao"),
  (r"\bmonstros\b", "monstros"), (r"\blutar\b", "luta"), (r"\bescapar por pouco\b", "foge"),
  (r"\bcorr(i|endo|er)\b|\bfugir\b", "corre"),
  (r"\bescada\b", "escala"),
  (r"\bdesab|\bdesmoron|\bcair(am)? do teto|\bcairam\b|\bbloco enorme\b|\bescombros\b|\bblocos cairem\b", "desaba"),
  (r"\btrem(or|eu|ia|er)\b|\bestrondo\b|\brugido\b|\bbarulho (gigantesco|estranho)\b|\bsacudiu\b|\bsom muito alto\b", "tremor"),
  (r"\brachadura|\brachou\b|\brachando\b", "racha"),
  (r"\blava (comecou|continuava|estava (logo|comecando)|aparecendo)|\binvadir\b|\bnivel estava subindo\b|\bcobertas por lava\b|\bavancando\b", "lava"),
  (r"\bdiamantes?\b.*\b(encontrei|pegar|mais)\b|\bencontrei diamantes\b", "diamante"),
  (r"\bminer(ar|ando)|\bminerio|\bcarvao\b|\bferro\b|\bescav|\bquebr(ar|ando|ei)\b.*\bblocos?\b|\bcamadas de pedra\b|\bparede de rocha\b", "minera"),
  (r"\bfabric|\barmadura\b|\bequipamento|\bfornalha\b", "fabrica"),
  (r"\bcolocando cada bloco\b|\bpequena ponte\b|\bpontes?\b.*\b(improvis|constru)", "coloca"),
  (r"\bconstru|\breforc|\bbarreira\b|\bparedes\b|\bexpandindo\b|\bcamada de protecao\b|\bremover\b", "constroi"),
  (r"\bplant|\bsemente|\bpreparei a terra\b", "planta"), (r"\bagua\b|\breservatorio\b", "rega"),
  (r"\banimais\b", "animais"), (r"\bcomida suficiente\b|\bfome\b|\bcom o pouco\b", "come"),
  (r"\bbaus?\b|\bguardar\b|\borganiz|\bseparei\b|\brecolher\b|\bsalvar\b|\besconder\b", "bau"),
  (r"\bmadeira\b|\barvores\b", "corta"),
  (r"\btransport|\blevei\b|\bcarregando\b|\bviagens\b|\blevar\b|\bmochila\b", "carrega"),
  (r"\bacordei\b", "acorda"), (r"\bcansado\b", "cansado"),
  (r"\bvitoria\b|\bnao tinha sido em vao\b|\bfinalmente consegui escapar\b|\bestava vivo\b|\bainda estava vivo\b", "vitoria"),
  (r"\btochas?\b|\bcaverna\b|\bexplor|\bdesci\b|\binvestigar\b|\bsegui\b|\bcaminhar\b|\batravess|\bprocur|\bcontornar\b|\bpassagem\b", "explora"),
  (r"\bolhei\b|\benxergar\b|\bvi uma\b|\bvi a\b|\bencontrei\b|\bpercebi\b", "olha"),
]
OV = {15: 'olha', 18: 'acorda', 21: 'lava', 22: 'pensa', 31: 'explora', 42: 'coloca', 46: 'olha', 61: 'fabrica', 65: 'minera', 66: 'susto', 70: 'pensa', 73: 'constroi', 95: 'rega', 97: 'olha', 102: 'bau', 105: 'carrega', 110: 'olha', 111: 'cansado', 122: 'pensa', 128: 'olha', 129: 'pensa', 137: 'rega', 138: 'planta', 139: 'come', 149: 'olha', 155: 'pensa', 156: 'olha', 160: 'bau', 165: 'explora', 166: 'minera', 177: 'olha', 188: 'explora', 192: 'olha', 199: 'bau', 202: 'olha', 204: 'cansado', 210: 'pensa', 211: 'vista', 213: 'bau', 218: 'olha', 219: 'pensa', 221: 'olha', 222: 'olha', 223: 'pensa', 224: 'pensa', 226: 'pensa', 228: 'olha', 234: 'olha', 236: 'pensa', 243: 'bau', 246: 'constroi', 252: 'olha', 253: 'constroi', 254: 'bau', 256: 'pensa', 258: 'olha', 263: 'bau', 264: 'pensa', 265: 'olha', 270: 'carrega', 273: 'bau', 274: 'pensa', 279: 'olha', 285: 'pensa', 291: 'olha', 297: 'vista', 299: 'pensa', 300: 'bau', 304: 'cansado', 305: 'olha', 308: 'fumaca', 310: 'pensa', 317: 'bau', 319: 'olha', 321: 'olha', 322: 'olha', 324: 'quebra', 325: 'anda', 330: 'erupcao', 332: 'pensa', 335: 'vista'}  # correções à mão: frase -> ação
def acao(i):
    if i in OV: return OV[i]
    t = " ".join(norm(w["w"]) for w in FR[i])
    for rx, a in REGRAS:
        if re.search(rx, t): return a
    return "pensa" if re.search(r"\b(sabia|sensacao|precisava|pensar|aceitar|ideia|decidi|queria|parecia|nao)\b", t) else "anda"
CHAVE = {"tremor": r"trem|estrondo|rugido|barulho|sacudiu|som", "desaba": r"desab|desmoron|cair|cairam|caiu|bloco|escombros", "explosao": r"explos", "lancado": r"lancado", "erupcao": r"erupcao", "racha": r"rach",
  "lava": r"lava|invadir|avancando|subindo", "susto": r"barulho|estrondo", "monstros": r"monstros|escuridao", "diamante": r"diamante", "vitoria": r"vitoria|vao|consegui|vivo", "ponteCai": r"desmoronar"}
# enquadramento por ação, em rodízio
ENQS = {"dia": ["drone", "alto", "geral"], "pensa": ["rosto", "close", "medio"], "olha": ["geral", "medio", "rosto"], "vista": ["drone", "alto"], "minera": ["medio", "geral", "close"], "diamante": ["medio", "close"],
  "constroi": ["geral", "medio"], "coloca": ["geral", "alto"], "planta": ["medio", "geral"], "rega": ["medio"], "fabrica": ["medio", "close"], "bau": ["medio", "geral"], "come": ["medio", "close"],
  "luta": ["medio", "geral"], "monstros": ["geral", "medio"], "foge": ["geral"], "corre": ["geral"], "explora": ["geral", "medio"], "anda": ["geral", "medio", "alto"], "carrega": ["geral", "medio"],
  "tremor": ["geral", "medio"], "desaba": ["geral"], "racha": ["geral", "medio"], "lava": ["geral"], "explosao": ["geral"], "lancado": ["geral"], "erupcao": ["geral", "alto"], "escala": ["geral", "medio"],
  "acorda": ["medio"], "cansado": ["medio", "close"], "vitoria": ["medio", "close"], "animais": ["geral"], "corta": ["medio", "geral"], "atravessa": ["alto"], "ponteCai": ["alto"], "susto": ["medio"], "quebra": ["medio"]}
MOVS = {"geral": ["dir", "esq", "in", "voa", "out"], "medio": ["in", "dir", "esq", "out"], "close": ["in", "esq", "dir"], "rosto": ["in", "out"], "alto": ["dir", "esq", "desce"], "drone": ["voa", "in"]}
OXS = {"geral": 1.8, "medio": 0.95, "close": 0.6, "rosto": 0.5, "alto": 2.4, "drone": 3.0}
PALCO = {"fundo": (0.2, 8.4), "bosque": (0, 9.0), "abrigo": (1.2, 11.4), "dentro1": (0, 9.2), "dentro2": (0, 9.2), "dentro3": (0, 9.2), "dentro4": (0, 9.0), "base1": (0.5, 10), "base2": (0.5, 10),
  "base3": (0.5, 10), "base4": (0.5, 9.6), "base5": (0.5, 9.4), "caverna": (0, 8), "minas": (0, 8), "camara": (0, 8.5), "borda": (0.4, 9), "lagoa": (-0.8, 6.6), "ponte": (5.0, 16.3), "tunel": (0, 7.5),
  "subida": (0, 8.6), "plantacao": (0, 8.4), "plantasub": (0, 8.4), "plantaseca": (0, 8.4), "cratera": (0, 20), "alto": (0, 10.4), "alto2": (0, 10.4), "corredor": (0, 9), "externo": (0, 10)}
INTERIOR = {"plantaseca_", "caverna", "minas", "camara", "dentro1", "dentro2", "dentro3", "dentro4", "tunel", "plantasub"}
LUZ_DIA = ["brasa", "brasa2", "poente", "belfast", "crepusculo", "cinza", "fumaca", "rocha", "tumulos", "estrada", "kl2", "kl6", "madrugada", "nublado"]
out = []; rod = {}; n = 0
def proximo(lst, k):
    rod[k] = rod.get(k, -1) + 1; return lst[rod[k] % len(lst)]
for i in range(6, len(FR)):
    fr = FR[i]; par = PAR[i]; lugar = loc(par); a = acao(i); dia = DIA[i]
    if lugar == "ponte" and a not in ("dia",): a = "atravessa" if a in ("explora", "anda", "olha") else "ponteCai" if a == "desaba" else a
    if lugar == "cratera": a = "dia" if a == "dia" else "vista"
    if a in ("planta", "rega") and lugar not in ("plantacao", "plantasub"): a = "constroi"
    dur = fr[-1]["e"] - fr[0]["s"]
    partes = [0]
    if dur > 6.8 and a not in ("dia",):  # frase longa: dois planos (corte numa vírgula perto do meio)
        meio = fr[0]["s"] + dur / 2; cands = [j for j in range(3, len(fr) - 3) if fr[j - 1]["w"].endswith(",")] or list(range(3, len(fr) - 3))
        j = min(cands, key=lambda j: abs(fr[j]["s"] - meio)); partes = [0, j]
    for pi, j0 in enumerate(partes):
        n += 1; aa = a
        if pi == 1 and a in ("tremor", "desaba", "explosao", "lancado", "racha", "lava", "erupcao", "susto", "ponteCai", "vitoria", "diamante"):
            # o evento fica na parte da palavra-chave; a outra vira reação
            pass
        palavras = fr[j0:(partes[pi + 1] if pi + 1 < len(partes) else len(fr))]
        rx = CHAVE.get(aa); kw = None
        if rx:
            for w in palavras:
                if re.match(rx, norm(w["w"])): kw = norm(w["w"]); break
            if kw is None:
                aa = {"tremor": "olha", "desaba": "olha", "explosao": "olha", "lancado": "olha", "erupcao": "vista", "racha": "olha", "lava": "olha", "vitoria": "pensa", "diamante": "minera", "ponteCai": "atravessa", "monstros": "olha", "susto": "olha", "fumaca": "fumaca"}.get(aa, aa)
        if pi == 1 and aa == a and a in ("minera", "constroi", "planta", "fabrica", "bau", "coloca"): pass
        enq = proximo(ENQS.get(aa, ["geral", "medio"]), "e" + aa)
        if lugar == "cratera": enq = "drone"
        elif enq == "drone": enq = "alto"
        if lugar == "ponte": enq = "alto"
        if lugar in INTERIOR and enq in ("drone", "alto"): enq = "geral"
        mov = proximo(MOVS[enq], "m" + enq)
        if aa in ("anda", "explora", "carrega", "corre", "foge", "animais") and mov not in ("dir", "esq"): mov = proximo(["dir", "esq"], "lado")
        dirn = -1 if mov == "esq" else 1 if mov == "dir" else (1 if n % 2 else -1)
        x, z = PALCO[lugar]; ox = OXS[enq] * dirn
        if lugar == "ponte": ox = -5.0 if aa != "atravessa" else 0
        luz = "noite" if re.search(r"\bnoite\b|\banoitecer\b", " ".join(norm(w["w"]) for w in fr)) and lugar not in INTERIOR else proximo(LUZ_DIA, "luz")
        o = {"dia": dia, "ox": round(ox, 2)}
        if j0: o["w"] = norm(fr[j0]["w"])
        if pi + 1 < len(partes): o["ate"] = norm(fr[partes[pi + 1]]["w"])
        if kw: o["k"] = kw
        if aa == "dia": o["tr"] = "escuro"
        if lugar == "ponte": o["d"] = 22; o["cy"] = 3
        if lugar == "cratera": o["d"] = 16; o["cy"] = 5
        if lugar == "tunel": o["ox"] = max(-0.3, min(0.3, o["ox"]))  # túnel estreito: câmera no eixo, sem parede na frente
        if aa in ("constroi", "planta") and enq in ("medio", "close", "rosto"): o["cy"] = 1.0  # ajoelhado: mira mais baixo
        out.append((i, lugar, luz, enq, mov, aa, x, z, o, " ".join(w["w"] for w in palavras)))
with open("src/planos_gerados.ts", "w") as f:
    f.write("// gerado por gerar_planos.py — um plano por frase (dois nas longas), do dia 1 ao dia 30\nconst GERADOS: Plano[] = [\n")
    for (i, lugar, luz, enq, mov, aa, x, z, o, txt) in out:
        f.write(f"  // {txt[:110]}\n  Q({i}, {json.dumps(lugar)}, {json.dumps(luz)}, {json.dumps(enq)}, {json.dumps(mov)}, {json.dumps(aa)}, {x}, {z}, {json.dumps(o)}),\n")
    f.write("];\nSH.push(...GERADOS);\n")
print(len(out), "planos gerados")
for r in out: print(r[0], r[1], r[3], r[4], r[5], r[8].get("k", ""), "|", r[9][:80])
# eventos para o som (tempos absolutos do filme, com o atraso de 0,5 s da voz)
OFF = 0.5; ev = []
def tw(i, k):
    for w in FR[i]:
        if norm(w["w"]) == k: return w["s"] + OFF
for (i, lugar, luz, enq, mov, aa, x, z, o, txt) in out:
    t0 = tw(i, o["w"]) if "w" in o else FR[i][0]["s"] + OFF; t1 = tw(i, o["ate"]) if "ate" in o else FR[i][-1]["e"] + OFF
    tk = tw(i, o["k"]) if "k" in o else t0 + (t1 - t0) * 0.4
    ev.append({"f": i, "tag": aa, "lugar": lugar, "dia": o["dia"], "t0": round(t0, 3), "t1": round(t1, 3), "tk": round(tk, 3)})
json.dump(ev, open("som/eventos.json", "w"), ensure_ascii=False)
