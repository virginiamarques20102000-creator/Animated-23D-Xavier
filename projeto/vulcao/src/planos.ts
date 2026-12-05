// ---------------- o sobrevivente ----------------
const LEGENDA_FALAS = false;
/** o sobrevivente: jaqueta verde-oliva gasta, calça de lona, botas, bandana vermelha, barba por fazer, mochila e alças */
const SOBREVIVENTE = { ...O({ cara: { olho: 0.92, vao: 1.0, sob: 1.35, sobI: 1.2, nariz: 3, boca: 0.95, rugas: 0, cicatriz: 0, olheira: true, sardas: false, pupila: 1 },
  jacket: "#56583a", pants: "#3e3a32", boots: "#2a2018", hat: "lenco", cap: "#8a2a1c", hair: "#3a2618", beard: "#3a2618", belt: "#4a3020", skin: "#e4b892" }), mochila: "#6a5636", alca: "#3a2e1e" } as Outfit;
const EU = 1;
/** micro-expressões: troca de expressão em instantes do filme ([tAbs, expr], ...) */
const micro = (A: Sc, base: FrontOpts["expr"], lista: [number, FrontOpts["expr"]][]) => { let e = base; for (const [t0, ex] of lista) if (A.t >= t0) e = ex; return e; };
const eu = (A: Sc, x: number, z: number, ex: Partial<B2> = {}) => A.b({ o: SOBREVIVENTE, id: EU, x, z, clip: "Idle_Loop", expr: "stern", ...ex });
/** contador de dias: "DIA N" carimbado com subtítulo "/ 30" */
const contador = (A: Sc, n: number, t0: number, dur = 2.6, x = VW * 0.5, y = VH * 0.44, cor0 = "#e8a23a") => A.frente((g) => { const k = A.t - t0; if (k < 0 || k > dur) return; const a = clamp(k / 0.15) * clamp((dur - k) / 0.4), z = 1 + 0.35 * Math.max(0, 1 - k / 0.18);
  g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(z, z); g.font = 'bold 150px "DejaVu Serif", serif'; g.textAlign = "center"; g.textBaseline = "middle"; g.lineWidth = 14; g.strokeStyle = "rgba(14,6,4,0.85)"; g.strokeText(`DIA ${n}`, 0, 0);
  const gr = g.createLinearGradient(0, -70, 0, 70); gr.addColorStop(0, "#ffe6a8"); gr.addColorStop(0.55, cor0); gr.addColorStop(1, "#a83a12"); g.fillStyle = gr; g.fillText(`DIA ${n}`, 0, 0);
  g.font = 'bold 54px "DejaVu Serif", serif'; g.lineWidth = 8; g.strokeText("/ 30", 0, 104); g.fillStyle = "#f4e6c8"; g.fillText("/ 30", 0, 104); g.restore();
  glow(g, x, y, 420, "rgba(255,140,50,0.8)", 0.18 * a); });
/** o "futuro" (dia 30, flash-forward): tela avermelhada, bordas pulsando */
const futuro = (A: Sc) => A.frente((g) => { tint(g, "#ff5a2a", 0.16, "soft-light"); const v = 0.35 + 0.15 * Math.sin(A.t * 6); const gr = g.createRadialGradient(VW / 2, VH / 2, VH * 0.35, VW / 2, VH / 2, VW * 0.7); gr.addColorStop(0, "rgba(120,10,0,0)"); gr.addColorStop(1, `rgba(120,10,0,${v})`); g.fillStyle = gr; g.fillRect(0, 0, VW, VH); });
const fumacaLonge = (A: Sc, xs: number[], z: number, y = -4, tam = 1.6) => xs.forEach((x, i) => fumaca(A, x, y, z + i * 3, tam, 11 + i, [64, 52, 48]));

// ---------------- os planos: um por frase ou palavra-chave; cada um com cenário único ----------------
const SH: Plano[] = [
  // ===================== DIA 1 — o gancho =====================
  // "Dia um." — a cratera vista do alto; ele é um ponto na beira do abismo
  P_(0, S("cratera", "belfast"), 0, 20, "drone", "in", (A) => { A.andar(SOBREVIVENTE, EU, -4.4, 20.5, -2.6, 20, T(0) - 0.6, { expr: "stern", lookFim: Math.PI * 0.9 }); fumacaLonge(A, [-40, 10, 45], 110, 0, 5); brasas(A, 40, 0.6); contador(A, 1, T(0) + 0.15, 2.4); },
    { d: 14, cy: 4.5, ox: -1.0, wx: ["ash", 90, 0.35] }),
  // "Eu tinha apenas trinta dias para sobreviver..." — de costas, na beira, olhando o lago de lava
  P_(1, S("borda", "brasa"), 0.4, 9, "geral", "dir", (A) => { A.andar(SOBREVIVENTE, EU, -1.6, 8.6, 2.6, 9, F(1) - 0.3, { expr: "stern", lookFim: Math.PI * 0.85 }); bolhas(A, -14, 16, 18, 40, -5.5, 10); fumacaLonge(A, [-30, 24], 80, -5, 2.4); brasas(A, 50, 0.7); calor(A, 1, 0.5);
    carimbo(A, "30 DIAS", T(1, "trinta"), VW * 0.74, VH * 0.24, -0.1, 92, "#d8501e"); }, { k: "trinta", cy: 2.6, ox: -0.4 }),
  // "...dentro de um vulcão." — rosto: engole em seco, suor, olhos que procuram uma saída
  P_(1, S("borda", "brasa2"), 0.2, 8.6, "rosto", "in", (A) => { const e = micro(A, "stern", [[T(1, "vulcao") - 0.2, "nervous"], [T(1, "vulcao") + 0.7, "fear"]]);
    eu(A, 0.2, 8.6, { giro: -0.35 + 0.25 * Math.sin(A.lt * 1.6), look: Math.sin(A.lt * 2.2) * 0.6, expr: e }); suor(A, 0.38, 1.82, 8.5, T(1, "dentro")); brasas(A, 30, 0.5); calor(A, 0.8, 0.3); }, { w: "dentro", cy: 1.55, ox: -0.55 }),
  // "E, se você acha que o maior perigo seria cair na lava," — beira da lava, uma pedra cai e some; ele recua
  P_(2, S("lagoa", "poente"), -0.8, 6.6, "medio", "dir", (A) => { const tq = T(2, "cair"); bolhas(A, -8, 10, 9.5, 22, -0.9, 12);
    if (A.t < tq - 0.5) A.andar(SOBREVIVENTE, EU, -3.2, 5.6, -0.9, 6.6, tq - 2.5, { expr: "stern", lookFim: Math.PI * 0.85 }); else A.seq({ o: SOBREVIVENTE, id: EU, x: -0.9, z: 6.6, giro: Math.PI * 0.85, expr: micro(A, "stern", [[tq + 0.15, "shock"]]) }, [["Crouch_Idle_Loop", A.em(tq) + 0.05 - A.em(tq - 0.5)], ["Hit_Chest", 0.9], ["Idle_No_Loop", 3]], A.em(tq - 0.5));
    pedrasCaem(A, 1.6, 2.2, 9.6, 10.2, tq - 0.55, 1, 5, [0.35, 0.35], -0.9, 0); A.fx(9.5, (g, c) => { const k = A.t - tq; if (k < 0 || k > 1.2) return; const [sx, sy, s] = P(c, 1.9, -0.9, 9.9); glow(g, sx, sy, (0.8 + k * 2) * s, "rgba(255,60,20,0.9)", 0.9 * (1 - k / 1.2)); });
    bombas(A, 1.9, -0.8, 9.9, tq + 0.05, 6, 0.35, 5); calor(A, 1.2, 0.35); brasas(A, 40, 0.6); }, { k: "cair", cy: 1.4, ox: 0.4 }),
  // "...está muito enganado." — o chão treme; poeira cai; ele olha para cima
  P_(2, S("fundo", "crepusculo"), 0.3, 8.4, "medio", "in", (A) => { const te = T(2, "enganado"); if (A.t < te) A.andar(SOBREVIVENTE, EU, -1.9, 8.0, 0.9, 8.4, te - 2.1, { expr: "stern", lookFim: -0.3 }); else A.seq({ o: SOBREVIVENTE, id: EU, x: 0.9, z: 8.4, giro: -0.3, look: -0.4, expr: "fear" }, [["Hit_Head", 0.8], ["Crouch_Idle_Loop", 4]], A.em(te));
    poeiraCai(A, -2.5, 3.5, 9.6, 6, te - 0.1, 7); pedrasCaem(A, -3, 4, 9, 12, te + 0.1, 5, 7, [0.1, 0.3]); brasas(A, 30, 0.5); }, { w: "esta", hits: tremor(T(2, "enganado") - 0.1, 1.0), cy: 1.6, ox: 0.3 }),
  // ===================== O FUTURO: DIA 30 =====================
  // "No meu trigésimo dia, o vulcão inteiro começaria a explodir ao meu redor." — o lago explode atrás dele
  P_(3, S("borda", "poente"), -2.2, 8.4, "geral", "out", (A) => { const tx = T(3, "explodir"); futuro(A); contador(A, 30, T(3, "trigesimo") - 0.1, 1.8, VW * 0.5, VH * 0.3, "#ff6a2a");
    A.seq({ o: SOBREVIVENTE, id: EU, x: -2.2, z: 8.4, giro: 0.9, expr: micro(A, "fear", [[tx + 0.1, "shock"]]) }, [["Idle_Loop", A.em(tx) + 0.08], ["Hit_Chest", 0.7], ["Crouch_Idle_Loop", 4]]);
    explosaoLava(A, 3, -5.5, 22, tx, 4, 3); explosaoLava(A, -10, -5.5, 32, tx + 0.5, 4, 7); explosaoLava(A, 13, -5.5, 38, tx + 0.9, 3.6, 9);
    bolhas(A, -14, 16, 18, 40, -5.5, 14); brasas(A, 90, 0.9); calor(A, 1.4, 0.4); }, { tr: "flash", k: "explodir", hits: tremor(T(3, "explodir"), 2.2, 0.11), wx: ["ash", 160, 0.5], cy: 2.6, d: 11, ox: 1.2 }),
  // "Meu abrigo seria destruído," — a parede desaba sobre a entrada do abrigo
  P_(4, S("abrigo", "brasa"), 1.2, 11, "geral", "esq", (A) => { const td = T(4, "destruido"); futuro(A);
    const ta = T(4, "abrigo") - 0.6; if (A.t < td + 0.15) A.andar(SOBREVIVENTE, EU, 0.2, 14.3, 1.4, 11.6, ta, { expr: "stern", lookFim: 0.2 }); else A.seq({ o: SOBREVIVENTE, id: EU, x: 1.4, z: 11.6, giro: Math.PI * 0.8, expr: "shock" }, [["Hit_Chest", 0.6], ["Crouch_Idle_Loop", 4]], A.em(td + 0.15));
    pedrasCaem(A, -1.4, 1.8, 13.6, 14.1, td - 0.45, 10, 8, [0.2, 0.6], 0, 0.5); desaba(A, 0.2, 0, 14.2, td + 0.05, 2.4); clarao(A, td, 0.35, "200,170,140", 0.4); }, { w: "abrigo", k: "destruido", hits: tremor(T(4, "destruido") - 0.05, 1.3), cy: 2.1, d: 11, ox: -1.6 }),
  // "...meus caminhos desapareceriam" — a ponte natural se parte e cai na lava
  P_(4, S("ponte", "fumaca"), 0, 16.5, "alto", "dir", (A) => { const tp = T(4, "desapareceriam"); futuro(A); ponteVao(A, -7.2, 7.2, 16.5, 0, 1.3, tp, -8.2);
    if (A.t < tp + 0.1) A.andar(SOBREVIVENTE, EU, 6.9, 16.6, 5.0, 16.3, tp - 1.4, { expr: "fear", lookFim: -Math.PI / 2 - 0.3 }); else A.seq({ o: SOBREVIVENTE, id: EU, x: 5.0, z: 16.3, giro: -Math.PI / 2 - 0.3, expr: "shock" }, [["Hit_Chest", 0.7], ["Crouch_Idle_Loop", 4]], A.em(tp + 0.1)); bolhas(A, -6, 6, 18, 60, -8.2, 10); brasas(A, 60, 0.7);
    A.fx(16.3, (g, c) => { const k = A.t - tp - 0.9; if (k < 0 || k > 2) return; for (let i = 0; i < 6; i++) { const [sx, sy, s] = P(c, -5 + i * 2, -8.2, 16.5); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy, (1 + k) * s, "rgba(255,60,20,0.9)", 0.7 * (1 - k / 2)); g.restore(); } }); bombas(A, 0, -8, 16.5, tp + 1.0, 10, 0.6, 21); },
    { w: "caminhos", k: "desapareceriam", hits: tremor(T(4, "desapareceriam") + 0.9, 0.8), d: 22, cy: 3 }),
  // "...e eu teria que correr por um lugar que estava literalmente desmoronando." — a fuga
  P_(4, S("corredor", "brasa2"), 0, 9, "geral", "in", (A) => { const t0 = T(4, "correr") - 0.3, tdm = T(4, "desmoronando"); futuro(A);
    const v = velPasso("Sprint_Loop"), u = A.t - t0, z = Math.max(5.2, 30 - v * Math.max(0, u)), x = Math.sin(u * 1.3) * 0.8;
    if (z > 5.2) A.b({ o: SOBREVIVENTE, id: EU, x, z, clip: "Sprint_Loop", t: u, loop: true, anda: true, giro: Math.cos(u * 1.3) * -0.25, expr: micro(A, "fear", [[tdm, "shock"]]) });
    else A.seq({ o: SOBREVIVENTE, id: EU, x, z, giro: 0.4, expr: "fear" }, [["Idle_Loop", 0.1], ["Crouch_Idle_Loop", 9]], A.em(t0 + 25 / v));
    pedrasCaem(A, -5, 5, z + 1, z + 6, tdm - 0.5, 16, 10, [0.3, 1.2], 0, 1.4); pedrasCaem(A, -4, 4, 14, 26, t0 + 0.4, 10, 12, [0.2, 0.8], 0, 1.5); desaba(A, -2, 0, z + 6, tdm, 3.5); desaba(A, 3, 0, 24, tdm + 0.5, 4);
    explosaoLava(A, 5.5, 0, 20, tdm + 0.2, 2.5, 4); brasas(A, 80, 0.8); calor(A, 1, 0.5); }, { w: "correr", hits: [...tremor(T(4, "correr"), 1.5, 0.3), ...tremor(T(4, "desmoronando"), 2.8, 0.1)], cy: 1.9, wx: ["ash", 140, 0.5] }),
  // ===================== DE VOLTA AO DIA 1 =====================
  // "Mas, para chegar até esse pesadelo, eu precisava começar do zero." — ele acorda no chão, sem nada
  P_(5, S("fundo", "noite"), 0.2, 8.2, "medio", "in", (A) => { const tz = T(5, "comecar");
    const tw = T(5, "pesadelo") - 0.2, u = A.t - tw, D = duracao("LayToIdle"), bs = { o: SOBREVIVENTE, id: EU, x: 0.2, z: 8.2, giro: 0.5, expr: micro(A, "dazed", [[tz, "stern"]]) };
    if (u < D) A.b({ ...bs, clip: "LayToIdle", t: clamp(u, 0, D - 0.001), loop: false }); else A.b({ ...bs, clip: "Idle_Loop", clip2: "LayToIdle", t2: D - 0.001, k2: 1 - clamp((u - D) / 0.4), look: Math.sin(A.t * 1.5) * 0.5 });
    A.fx(8.0, (g, c) => { const [sx, sy, s] = P(c, 0.2, 0.02, 8.2); g.fillStyle = "rgba(0,0,0,0.25)"; g.beginPath(); g.ellipse(sx, sy, 0.9 * s, 0.15 * s, 0, 0, 7); g.fill(); }); brasas(A, 18, 0.35); },
    { tr: "escuro", k: "zero", cy: 1.0, d: 6, ox: -1.0 }),
];

// ---------------- os planos gerados (gerar_planos.py): um por frase, do dia 1 ao 30 ----------------
let SEMQ = 0;
/** ambiente vivo de cada lugar (bolhas na lava, fumaça, tremor de luz) */
const ambiente = (A: Sc, lugar: string, c: Cx) => {
  if (lugar === "lagoa") bolhas(A, -8, 10, 9.5, 22, -0.9, 10); else if (lugar === "borda") bolhas(A, -14, 16, 18, 40, -5.5, 10); else if (lugar === "camara") bolhas(A, -12, 12, 12, 40, -2.5, 12);
  if (/caverna|minas|tunel|dentro|plantasub/.test(lugar)) { tremeLuz(A, 0.07, "255,150,70"); poeira(A, c.z - 0.5, c.x - 4, c.x + 4, 0.25); }
  if (/corredor|externo|base5|dentro4/.test(lugar) || c.dia >= 28) { fumacaLonge(A, [-18, 14], 60, 0, 2.2); calor(A, 0.9, 0.4); }
  if (lugar === "externo") fumaca(A, 0, 30, 240, 9, 7, [60, 50, 48]); };
const Q = (f: number, lugar: string, luz: string, enq: Enq, mov: Mov, ac: string, x: number, z: number, o: { dia: number; ox: number; w?: string; ate?: string; k?: string; tr?: string; d?: number; cy?: number }): Plano => {
  const seed = ++SEMQ, t0 = o.w ? W(f, o.w) : F(f), t1 = o.ate ? W(f, o.ate) : FIMF(f), tk = o.k ? W(f, o.k) : t0 + (t1 - t0) * 0.4, dir = mov === "esq" ? -1 : mov === "dir" ? 1 : o.ox >= 0 ? 1 : -1;
  const forte = ["tremor", "desaba", "explosao", "erupcao", "lancado", "racha"].includes(ac), hits = forte ? tremor(tk - 0.05, ac === "erupcao" ? 2.6 : 1.2, ac === "erupcao" ? 0.1 : 0.13) : undefined;
  const wx: Plano["wx"] = o.dia >= 22 || ["erupcao", "explosao", "lancado"].includes(ac) ? ["ash", 120, 0.45] : o.dia >= 14 ? ["ash", 60, 0.3] : undefined;
  if (!ACOES[ac]) throw new Error("ação " + ac);
  return P_(f, S(lugar, luz), x, z, enq, mov, (A) => { const c: Cx = { f, t0, t1, tk, x, z, dia: o.dia, dir, set: lugar, seed, noite: luz === "noite" }; ACOES[ac](A, c); ambiente(A, lugar, c); },
    { w: o.w, k: o.k, ox: o.ox, tr: o.tr as any, d: o.d, cy: o.cy, hits, wx }); };
