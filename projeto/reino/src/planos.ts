// ---------------- o sobrevivente ----------------
const LEGENDA_FALAS = false;
/** o sobrevivente: jaqueta verde-oliva gasta, calça de lona, botas, bandana vermelha, barba por fazer, mochila e alças */
const SOBREVIVENTE = { ...O({ cara: { olho: 0.92, vao: 1.0, sob: 1.35, sobI: 1.2, nariz: 3, boca: 0.95, rugas: 0, cicatriz: 0, olheira: true, sardas: false, pupila: 1 },
  jacket: "#56583a", pants: "#3e3a32", boots: "#2a2018", hat: "lenco", cap: "#8a2a1c", hair: "#3a2618", beard: "#3a2618", belt: "#4a3020", skin: "#e4b892" }), mochila: "#6a5636", alca: "#3a2e1e" } as Outfit;
const EU = 1;
/** contador de dias: "DIA N" de osso e sangue, com "/ 30" */
const contador = (A: Sc, n: number, t0: number, dur = 2.6, x = VW * 0.5, y = VH * 0.42) => A.frente((g) => { const k = A.t - t0; if (k < 0 || k > dur) return; const a = clamp(k / 0.25) * clamp((dur - k) / 0.5), z = 1 + 0.12 * Math.max(0, 1 - k / 0.4), tr = (hash(Math.floor(A.t * 24)) - 0.5) * 3 * Math.max(0, 1 - k / 0.5);
  g.save(); g.globalAlpha = a; g.translate(x + tr, y); g.scale(z, z); g.font = 'bold 150px "DejaVu Serif", serif'; g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = 16; g.strokeStyle = "rgba(6,4,4,0.9)"; g.strokeText(`DIA ${n}`, 0, 0);
  const gr = g.createLinearGradient(0, -70, 0, 70); gr.addColorStop(0, "#efe6d4"); gr.addColorStop(0.6, "#c8bca4"); gr.addColorStop(1, "#7a1a12"); g.fillStyle = gr; g.fillText(`DIA ${n}`, 0, 0);
  g.fillStyle = "rgba(120,8,8,0.85)"; for (let i = 0; i < 5; i++) { const xx = -200 + hash(n * 7 + i) * 400, hh = 20 + hash(n + i * 3) * 60 * clamp(k / 1.2); g.fillRect(xx, 50, 7, hh); g.beginPath(); g.arc(xx + 3.5, 50 + hh, 6, 0, 7); g.fill(); }
  g.font = 'bold 50px "DejaVu Serif", serif'; g.lineWidth = 8; g.strokeText("/ 30", 0, 106); g.fillStyle = "#b8ac98"; g.fillText("/ 30", 0, 106); g.restore(); });
const fumacaLonge = (A: Sc, xs: number[], z: number, y = -4, tam = 1.6) => xs.forEach((x, i) => fumaca(A, x, y, z + i * 3, tam, 11 + i, [54, 50, 50]));
const SH: Plano[] = [];

// ---------------- os planos gerados (gerar_planos.py): um por frase ----------------
let SEMQ = 0;
/** ambiente vivo de cada lugar: névoa, corvos, fumaça ao longe, tochas tremendo nos interiores */
const ambiente = (A: Sc, lugar: string, c: Cx) => {
  if (/cabana|refugio|esconderijo|corredor|comodo|despensa|arsenal|salaoF/.test(lugar)) { tremeLuz(A, 0.06, "255,150,70"); poeira(A, c.z - 0.5, c.x - 3, c.x + 3, 0.22); return; }
  nevoeiro(A, c.noite ? 0.28 : 0.34, c.noite ? "40,48,66" : "150,154,160");
  if (/aldeia|praca|ruinasZ|cidadeM|cidadePano|estradaZ/.test(lugar)) fumacaLonge(A, [-24, 18], 70, 0, 2.2);
  if (!c.noite && hash(c.seed * 1.3) < 0.5) corvos(A, A.t); };
const Q = (f: number, lugar: string, luz: string, enq: Enq, mov: Mov, ac: string, x: number, z: number, o: { dia: number; ox: number; w?: string; ate?: string; k?: string; tr?: string; d?: number; cy?: number; txt?: string }): Plano => {
  const seed = ++SEMQ, t0 = o.w ? W(f, o.w) : F(f), t1 = o.ate ? W(f, o.ate) : FIMF(f), tk = o.k ? W(f, o.k) : t0 + (t1 - t0) * 0.4, dir = mov === "esq" ? -1 : mov === "dir" ? 1 : o.ox >= 0 ? 1 : -1;
  const forte = ["cede", "porta", "alerta", "ataca"].includes(ac), hits = forte ? tremor(tk - 0.05, 0.6, 0.15) : undefined;
  const wx: Plano["wx"] = luz === "tempestade" ? ["rain", 220, 0.4] : o.dia >= 25 ? ["ash", 70, 0.3] : undefined;
  if (!ACOES[ac]) throw new Error("ação " + ac);
  return P_(f, S(lugar, luz), x, z, enq, mov, (A) => { const c: Cx = { enq, f, t0, t1, tk, x, z, dia: o.dia, dir, set: lugar, seed, noite: luz === "noite" || luz === "lua" }; ACOES[ac](A, c); ambiente(A, lugar, c);
    if (o.txt) cartela(A, o.txt, "", t0 + 0.05, Math.max(2.2, t1 - t0 + 0.6)); }, { w: o.w, k: o.k, ox: o.ox, tr: o.tr as any, d: o.d, cy: o.cy, hits, wx }); };
