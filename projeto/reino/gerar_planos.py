"""Gera src/planos_gerados.ts para "30 dias num reino medieval de zumbis": um plano por frase (dois nas longas).
Cada parágrafo tem lugar, luz e ação(ões) escolhidos à mão na TABELA ("-" = igual ao anterior); a ação "a|b" vale
para a 1.ª e a 2.ª frase/parte do parágrafo. Enquadramento e movimento de câmera em rodízio; nenhum cenário se repete
(cada plano monta uma variação nova do lugar). Uso: python3 gerar_planos.py (lê roteiro_pt.txt e som/palavras.json)"""
import json, re, unicodedata
norm = lambda w: re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", w.lower()))
P = json.load(open("som/palavras.json"))
FR, cur = [], []
for p in P:
    cur.append(p)
    if re.search(r"[.?!]$", p["w"]): FR.append(cur); cur = []
if cur: FR.append(cur)
pars = [l.strip() for l in open("roteiro_pt.txt") if l.strip()]
PAR = []
for k, par in enumerate(pars, 1):
    for w in par.split():
        if re.search(r"[.?!]$", w): PAR.append(k)
assert len(PAR) == len(FR), (len(PAR), len(FR))
TABELA = """
1 aldeia nevoa acorda|levanta
2 cidadePano t vista|horda
3 cidadeM n ataca
4 estradaZ d pensa|anda
5 colina t vista
6 floresta n espreita
7 - n horda
8 aldeia d dia
9 - - titulo
10 - - anda
11 praca - explora
12 - - olha
13 - - pensa
14 - - recolhe|anda
15 casebre - recolhe|explora
16 estradaZ t susto
17 - t zumbiVem
18 - t rostoZ
19 - t horda
20 campos d dia
21 - - horda
22 - - pensa
23 estradaZ - espreita
24 ruinasZ - recolhe
25 - - luta
26 casebre - anda
27 - - olha
28 cabana - olha
29 - - pensa
30 aldeia d dia
31 - - titulo
32 - - anda
33 refugio - olha
34 - - constroi
35 - - descansa
36 - - pensa
37 - - sangue
38 - - sangue
39 refugio d dia
40 - - titulo
41 - - pensa
42 - - barricada
43 - n gemidos
44 - n gemidos
45 - n porta
46 - n porta
47 - n porta
48 - n pensa
49 aldeia n vista
50 acampamento2 d dia
51 - - titulo
52 - - pensa
53 - - anda
54 - - explora
55 - - recolhe
56 - - horda
57 - - pensa
58 - - luta
59 ruinasZ d dia
60 - - titulo
61 - - explora
62 esconderijo - olha
63 - - corpos
64 - - pensa
65 - - explora
66 - - sangue
67 - - recolhe
68 ruinasZ - anda
69 cabana d dia
70 - - titulo
71 - - pensa
72 - - descansa
73 - - come
74 - - pensa
75 - - olha
76 colina t vista
77 - t vista
78 - t anda
79 fortExt d dia
80 - - titulo
81 - - anda
82 - - vista
83 - - explora
84 patio - recolhe
85 - - olha
86 - - horda
87 - - zumbiVem
88 corredor d dia
89 - - titulo
90 - - pensa
91 - - luta
92 - - emboscada
93 comodo - emboscada
94 corredor - luta
95 patio - corpos
96 - - vitoria
97 patio d dia
98 - - titulo
99 adarve - vista
100 patio - pensa
101 - - constroi
102 despensa - bau
103 adarve - vigia
104 - - hordaLonge
105 - - pensa
106 fortExt d dia
107 - - titulo
108 - - pensa
109 estradaZ - anda
110 - - anda
111 aldeia - horda
112 - - espreita
113 floresta t explora
114 - t olha
115 floresta n dia
116 - n titulo
117 aldeia n horda
118 - n cercado
119 - n luta
120 floresta n foge
121 - n corre
122 portaoInt n cansado
123 - n pensa
124 - n pensa
125 acampamento2 d dia
126 - - titulo
127 - - explora
128 - - rastro
129 - - pensa
130 - - olha
131 floresta - explora
132 - - olha
133 floresta d dia
134 - - titulo
135 - - encontro
136 - - anda
137 - - pensa
138 - - olha
139 - - pensa
140 patio - grupo
141 - - constroi
142 salaoF - come
143 patio d dia
144 - - titulo
145 - - pensa
146 - - pensa
147 - - susto
148 adarve - hordaLonge
149 - - hordaLonge
150 - - vista
151 patio - carrega
152 portaoInt - barricada
153 adarve t vigia
154 - n hordaLonge
155 adarve n dia
156 - n titulo
157 - n defesa
158 portaoInt n cerco
159 - n cerco
160 patio n luta
161 - n luta
162 - n silencio
163 portaoInt d olha
164 - d pensa
165 despensa d dia
166 - - titulo
167 - - pensa
168 salaoF - come
169 despensa - bau
170 salaoF - grupo
171 portaoInt - olha
172 estradaZ - espreita
173 - - anda
174 - - pensa
175 campos d dia
176 - - titulo
177 - - explora
178 - - horda
179 - - espreita
180 - - recolhe
181 - - corre
182 salaoF t pensa
183 - - pensa
184 ruinasZ d dia
185 - - titulo
186 - - luta
187 - - mutante
188 - - mutante
189 - - pensa
190 - - luta
191 arsenal - forja
192 - - pensa
193 patio d dia
194 - - titulo
195 adarve - vista
196 - - pensa
197 patio - grupo
198 - - pensa
199 - - olha
200 - - constroi
201 adarve - olha
202 - - hordaLonge
203 - - pensa
204 salaoF d dia
205 - - titulo
206 - - grupo
207 cidadePano - vista
208 salaoF - pensa
209 - - grupo
210 portaoInt - anda
211 estradaZ t anda
212 - t pensa
213 cidadePano d dia
214 - - titulo
215 - - vista
216 cidadeM - olha
217 - - cidade
218 - - cidade
219 - - espreita
220 - - recolhe
221 - - pensa
222 - - alerta
223 - - horda
224 cidadeM d dia
225 - - titulo
226 - - horda
227 - - foge
228 - - corre
229 - - cercado
230 estradaZ - corre
231 fortExt t anda
232 - t pensa
233 arsenal d dia
234 - - titulo
235 - - pensa
236 adarve - olha
237 - - hordaLonge
238 patio - pensa
239 - - constroi
240 arsenal - forja
241 adarve - vigia
242 - - pensa
243 adarve s dia
244 - - titulo
245 - - hordaLonge
246 - - hordaLonge
247 - - vista
248 - - defesa
249 - - defesa
250 portaoInt s cede
251 patio s luta
252 - s pensa
253 patio d dia
254 - - titulo
255 - - silencio
256 - - olha
257 - - constroi
258 salaoF - pensa
259 - - grupo
260 - - pensa
261 estradaZ d dia
262 - - titulo
263 - - pensa
264 portaoInt - anda
265 - - pensa
266 aldeia - luta
267 - - luta
268 - - recolhe
269 estradaZ t carrega
270 adarve d dia
271 - - titulo
272 - - vigia
273 - - hordaLonge
274 colina - vista
275 - - hordaLonge
276 patio - carrega
277 arsenal - bau
278 adarve t vigia
279 - t pensa
280 adarve n dia
281 - n titulo
282 - n pensa
283 - n pensa
284 patio n pensa
285 - n olha
286 adarve n hordaLonge
287 - n vigia
288 patio n olha
289 - n pensa
290 - n pensa
291 salaoF n descansa
292 adarve s dia
293 - s titulo
294 - s pensa
295 colina s vista
296 - s vista
297 adarve s pensa
298 - s pensa
299 - s hordaLonge
300 - s defesa
301 portaoInt s cerco
302 adarve s hordaLonge
303 patio s luta
304 portaoInt s cede
305 patio s pensa
306 - s pensa
307 - s olha
308 - s pensa
309 - s carga
310 - s luta
311 - s luta
312 - alvorada silencio
313 colina alvorada vista
314 adarve t pensa
315 patio t olha
316 fortExt t vitoria
317 adarve n vigia
318 - n rostoZ
"""
LUZES = {"d": ["nublado", "cinza", "tempestade", "nevoa", "misto", "lama", "kl6", "kl7", "tumulos", "kl3"], "t": ["crepusculo", "dusk1", "belfast", "por", "entardecer", "rosendal"],
  "n": ["noite", "lua"], "s": ["sangue", "sangue2", "crepusculo", "dusk1"]}
TAB = {}; lug = luz = None
for ln in TABELA.strip().splitlines():
    k, l, z, a = ln.split(); lug = lug if l == "-" else l; luz = luz if z == "-" else z; TAB[int(k)] = (lug, luz, a.split("|"))
assert len(TAB) == len(pars), (len(TAB), len(pars))
NUM = {"um": 1, "dois": 2, "tres": 3, "quatro": 4, "cinco": 5, "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11, "doze": 12, "treze": 13, "catorze": 14, "quinze": 15,
  "dezesseis": 16, "dezessete": 17, "dezoito": 18, "dezenove": 19, "vinte": 20, "trinta": 30}
DIA = []; d = 1
for fr in FR:
    ws = [norm(w["w"]) for w in fr]
    if ws[0] == "dia" and len(ws) <= 5 and ws[1] in NUM: d = NUM[ws[1]] + (NUM.get(ws[-1], 0) if len(ws) > 2 else 0)
    DIA.append(d)
# palavra-chave (sincroniza o susto/golpe com a narração)
CHAVE = {"susto": r"barulho|ouvi|vir", "zumbiVem": r"criatura|caminhando|zumbi", "horda": r"sozinho|toda|zumbis|multidao|muitos|criaturas|quantidade|cidade|mortos|pessoas", "sangue": r"sangue|recentes",
  "porta": r"batidas|porta|entrar|arma|aguentassem", "levanta": r"mortos|permanecem", "ataca": r"voce", "alerta": r"percebeu|presenca", "cede": r"ceder|cederam", "carga": r"espada|fui", "vitoria": r"resistir|consegui|fortaleza|lutei",
  "encontro": r"sobrevivente|encontrei", "emboscada": r"surpresa|escondidos|apareceram", "mutante": r"diferentes|agressiva|resistentes", "rostoZ": r"zumbi|seguros|realmente", "acorda": r"reino|mortos"}
ENQS = {"dia": ["drone", "alto", "geral"], "titulo": ["geral", "alto", "medio"], "pensa": ["rosto", "close", "medio"], "olha": ["geral", "medio", "rosto"], "vista": ["drone", "alto", "geral"],
  "constroi": ["medio", "geral"], "barricada": ["medio", "geral"], "bau": ["medio", "geral"], "come": ["medio", "close"], "descansa": ["medio", "geral"], "recolhe": ["medio", "geral", "close"],
  "luta": ["medio", "geral"], "horda": ["geral", "medio", "alto"], "hordaLonge": ["geral", "alto"], "foge": ["geral"], "corre": ["geral"], "explora": ["geral", "medio"], "anda": ["geral", "medio", "alto"],
  "carrega": ["geral", "medio"], "espreita": ["geral", "medio"], "susto": ["medio", "close"], "zumbiVem": ["medio", "geral"], "rostoZ": ["rosto"], "cansado": ["medio", "close"], "vitoria": ["medio", "geral"],
  "vigia": ["medio", "close", "geral"], "porta": ["medio", "geral"], "gemidos": ["medio", "close"], "sangue": ["close", "medio"], "corpos": ["geral", "medio"], "forja": ["medio", "close"],
  "mutante": ["geral", "medio"], "defesa": ["geral", "medio"], "cerco": ["medio", "geral"], "cede": ["geral"], "silencio": ["geral", "alto"], "grupo": ["medio", "geral"], "encontro": ["medio", "geral"],
  "rastro": ["medio", "geral"], "cidade": ["geral", "alto"], "alerta": ["medio", "geral"], "carga": ["geral", "medio"], "acorda": ["medio"], "levanta": ["medio", "geral"], "ataca": ["medio"],
  "cercado": ["geral", "alto"], "emboscada": ["medio", "geral"], "mata": ["medio"]}
MOVS = {"geral": ["dir", "esq", "in", "voa", "out"], "medio": ["in", "dir", "esq", "out"], "close": ["in", "esq", "dir"], "rosto": ["in", "out"], "alto": ["dir", "esq", "desce"], "drone": ["voa", "in"]}
OXS = {"muralha": 2.0, "geral": 1.8, "medio": 0.95, "close": 0.6, "rosto": 0.5, "alto": 2.4, "drone": 3.0}
PALCO = {"aldeia": (0, 9), "praca": (0, 9), "estradaZ": (0, 9), "campos": (0, 8), "floresta": (0, 9), "casebre": (0, 8), "acampamento2": (0, 8), "colina": (0, 9.5), "fortExt": (0, 12),
  "patio": (0, 9), "adarve": (0, 9.4), "portaoInt": (0, 16.2), "cidadeM": (0, 8), "cidadePano": (0, 10), "ruinasZ": (0, 9), "cabana": (0, 4.2), "refugio": (0, 5.4), "esconderijo": (0, 6),
  "corredor": (0, 8), "comodo": (0, 5.2), "salaoF": (0, 8), "arsenal": (0, 6), "despensa": (0, 4.4)}
INTERIOR = {"cabana", "refugio", "esconderijo", "corredor", "comodo", "salaoF", "arsenal", "despensa"}
ESTREITO = {"cabana", "despensa", "corredor", "refugio", "comodo"}
out = []; rod = {}; n = 0; ipar = {}
def proximo(lst, k):
    rod[k] = rod.get(k, -1) + 1; return lst[rod[k] % len(lst)]
for i, fr in enumerate(FR):
    par = PAR[i]; lugar, lz, acs = TAB[par]; dia = DIA[i]
    dur = fr[-1]["e"] - fr[0]["s"]; partes = [0]
    if dur > 6.8 and acs[0] not in ("dia", "titulo"):  # frase longa: dois planos (corte numa vírgula perto do meio)
        meio = fr[0]["s"] + dur / 2; cands = [j for j in range(3, len(fr) - 3) if fr[j - 1]["w"].endswith(",")] or list(range(3, len(fr) - 3))
        j = min(cands, key=lambda j: abs(fr[j]["s"] - meio)); partes = [0, j]
    for pi, j0 in enumerate(partes):
        n += 1; ip = ipar.get(par, 0); ipar[par] = ip + 1; aa = acs[min(ip, len(acs) - 1)]
        palavras = fr[j0:(partes[pi + 1] if pi + 1 < len(partes) else len(fr))]
        rx = CHAVE.get(aa); kw = None
        if rx:
            for w in palavras:
                if re.match(rx, norm(w["w"])): kw = norm(w["w"]); break
        enq = proximo(ENQS.get(aa, ["geral", "medio"]), "e" + aa)
        if lugar in INTERIOR and enq in ("drone", "alto"): enq = "geral"
        cima = lugar in ("adarve", "colina") and aa in ("hordaLonge", "defesa", "vista")
        mov = proximo(MOVS[enq], "m" + enq)
        if cima: enq, mov = ("muralha" if lugar == "adarve" else "drone"), ("dir" if n % 2 else "esq")  # de cima, para ver o campo lá embaixo por cima do parapeito
        if aa in ("anda", "explora", "carrega", "corre", "foge", "titulo", "espreita") and mov not in ("dir", "esq"): mov = proximo(["dir", "esq"], "lado")
        dirn = -1 if mov == "esq" else 1 if mov == "dir" else (1 if n % 2 else -1)
        x, z = PALCO[lugar]; ox = OXS[enq] * dirn
        if lugar in ESTREITO: ox = max(-0.6, min(0.6, ox))
        luz = proximo(LUZES[lz], "luz" + lz) if lz in LUZES else lz
        o = {"dia": dia, "ox": round(ox, 2)}
        if j0: o["w"] = norm(fr[j0]["w"])
        if pi + 1 < len(partes): o["ate"] = norm(fr[partes[pi + 1]]["w"])
        if kw: o["k"] = kw
        if aa == "dia": o["tr"] = "escuro"
        if aa == "titulo": o["txt"] = " ".join(w["w"] for w in palavras).rstrip(".?!").upper()
        if lugar in ("colina", "cidadePano") and enq in ("drone", "alto"): o["d"] = 16; o["cy"] = 7
        if lugar == "adarve" and aa in ("hordaLonge", "defesa", "vista"): z = 10.3  # na beira do parapeito
        if aa in ("constroi", "come", "descansa", "cansado", "barricada", "rastro") and enq in ("medio", "close", "rosto"): o["cy"] = 1.0
        out.append((i, lugar, luz, enq, mov, aa, x, z, o, " ".join(w["w"] for w in palavras)))
with open("src/planos_gerados.ts", "w") as f:
    f.write("// gerado por gerar_planos.py — um plano por frase (dois nas longas), do gancho ao dia 30\nconst GERADOS: Plano[] = [\n")
    for (i, lugar, luz, enq, mov, aa, x, z, o, txt) in out:
        f.write(f"  // {txt[:110]}\n  Q({i}, {json.dumps(lugar)}, {json.dumps(luz)}, {json.dumps(enq)}, {json.dumps(mov)}, {json.dumps(aa)}, {x}, {z}, {json.dumps(o, ensure_ascii=False)}),\n")
    f.write("];\nSH.push(...GERADOS);\n")
print(len(out), "planos gerados")
from collections import Counter
print(Counter(r[5] for r in out).most_common())
OFF = 0.5; ev = []
def tw(i, k):
    for w in FR[i]:
        if norm(w["w"]) == k: return w["s"] + OFF
for (i, lugar, luz, enq, mov, aa, x, z, o, txt) in out:
    t0 = tw(i, o["w"]) if "w" in o else FR[i][0]["s"] + OFF; t1 = tw(i, o["ate"]) if "ate" in o else FR[i][-1]["e"] + OFF
    tk = tw(i, o["k"]) if "k" in o else t0 + (t1 - t0) * 0.4
    ev.append({"f": i, "tag": aa, "lugar": lugar, "dia": o["dia"], "noite": luz in ("noite", "lua"), "t0": round(t0, 3), "t1": round(t1, 3), "tk": round(tk, 3)})
json.dump(ev, open("som/eventos.json", "w"), ensure_ascii=False)
