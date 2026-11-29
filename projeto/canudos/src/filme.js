// Canudos (vertical 9:16, estilo Larissa). Cada plano começa no início de uma parte da narração (ou numa palavra dela).
import { W, H, FUSAO } from "./base.js";
import { Camera } from "./motor2d.js";
import { TIPOS, F } from "./planos.js";
import { TEMPOS } from "./tempos.js";

// [parte, tipo, opções, palavra de corte (opcional)]
const R = (Fi, extra = {}) => ({ F: Fi, ...extra });
const ROTEIRO = [
  [0, "vila", { modo: "dia", gente: 9 }],
  [1, "familia", { acao: "resistir", golpe: "soldados", soldados: 0 }],
  [1, "marcha", { n: 10, canhoes: 2 }, "canhões"],
  [2, "marcha", { n: 30, milhares: true, canhoes: 3, bandeira: true }],
  [3, "marcha", { n: 30, milhares: true, multiplicar: true }],
  [4, "vila", { modo: "tarde", subir: "Canudos", gente: 10 }],
  [5, "batalha", { vila: true, golpe: "guerras" }],
  [6, "ceu", { modo: "tarde", figura: F.CONSELHEIRO, anda: true, longe: true }],
  [7, "retrato", R(F.CONSELHEIRO, { modo: "tarde", cajado: true, golpe: "Conselheiro", sobr: 0.2 })],
  [8, "governo", { n: 3, emo: "nod" }],
  [9, "simbolos", { qual: "monarquia" }],
  [10, "familia", { acao: "fome", seca: true, golpe: "milhões" }],
  [11, "familia", { acao: "seca", seca: true, golpe: "seca" }],
  [12, "familia", { acao: "pobreza", seca: true, bolsos: "dinheiro" }],
  [13, "pregacao", { chegada: true, n: 10, fala: false }],
  [14, "procissao", { n: 0, modo: "dia" }],
  [14, "pregacao", { n: 12 }, "pregava"],
  [14, "construcao", { modo: "dia" }, "reconstruir"],
  [14, "familia", { acao: "conversa", conselheiro: true }, "conversava"],
  [15, "retrato", R(F.CONSELHEIRO, { modo: "tarde", cajado: true, figurantes: 5, fala: true })],
  [16, "pregacao", { esperanca: true, raios: true, golpe: "esperança", n: 15 }],
  [17, "procissao", { n: 24 }],
  [18, "procissao", { n: 18, fazenda: true }],
  [19, "vila", { modo: "tarde", crescer: [4, 30], subir: "Canudos" }],
  [20, "vila", { modo: "dia", crescer: [10, 70], gente: 12 }],
  [21, "familia", { acao: "migracao" }],
  [22, "construcao", { modo: "dia", golpe: "cultivavam" }],
  [23, "vila", { modo: "dia", gente: 14, subir: true }],
  [24, "ceu", { modo: "tempestade", vila: true }],
  [25, "governo", { n: 3, emo: "bravo", Fs: [F.CORONEL, F.POLITICO(1), F.AUTORIDADE] }],
  [26, "retrato", R(F.CORONEL, { modo: "dia", set: "fazenda", sobr: 0.6, figurantes: 4, figAndam: 1, golpe: "perder" })],
  [27, "retrato", R(F.AUTORIDADE, { modo: "dia", set: "cidadezinha", olhos: "meio", sobr: 0.5, gesto: "queixo", gestoEm: "desconfiavam" })],
  [28, "governo", { n: 3, emo: "bravo", aponta: true, golpe: "ameaça" }],
  [29, "pregacao", { reza: true, modo: "tarde", n: 14 }],
  [30, "governo", { n: 3, emo: "nod", golpe: "sim" }],
  [31, "simbolos", { qual: "madeira", chega: true }],
  [32, "simbolos", { qual: "madeira", vazio: true }],
  [33, "familia", { acao: "resistir", membros: [F.SERTANEJO(0), F.SERTANEJO(3), F.AUTORIDADE], golpe: "disputa" }],
  [34, "marcha", { n: 8, bandeira: true }],
  [35, "marcha", { n: 8, oficial: F.SOLDADO(0) }],
  [36, "retrato", R(F.AUTORIDADE, { set: "cidadezinha", boca: "sorriso", sobr: -0.1, olhos: "meio" })],
  [37, "marcha", { n: 8, golpe: "prender" }],
  [38, "emboscada", { escondidos: true, olhos: true, soldados: 4 }],
  [39, "emboscada", { tiros: "resistência", soldados: 5 }],
  [40, "emboscada", { escondidos: true, soldados: 0, sertanejos: 5, golpe: "terreno" }],
  [41, "emboscada", { escondidos: true, soldados: 5, sertanejos: 3, golpe: "defensores" }],
  [42, "retrato", R(F.SOLDADO(1), { olhos: "choque", boca: "aberta", sobr: -0.6, golpe: "surpreendente" })],
  [43, "marcha", { n: 8, recuo: true }],
  [44, "governo", { n: 3, emo: "bravo", soco: "derrota" }],
  [45, "marcha", { n: 16, multiplicar: true }],
  [46, "retrato", R(F.FEBRONIO, { figurantes: 5, figFn: (i) => F.SOLDADO(i), figPassos: "soldados", golpe: "Febrônio", sobr: 0.45 })],
  [47, "marcha", { n: 14, canhoes: 2, oficial: F.FEBRONIO }],
  [48, "retrato", R(F.FEBRONIO, { riso: true, golpe: "subestimando" })],
  [49, "batalha", { canhoes: 2 }],
  [50, "retrato", R(F.SOLDADO(2), { suor: true, olhos: "meio", sobr: -0.5, boca: "triste" })],
  [50, "emboscada", { tiros: "sertanejos", soldados: 4 }, "sertanejos"],
  [51, "marcha", { n: 10, recuo: true }],
  [52, "governo", { n: 3, emo: "pensando" }],
  [53, "ceu", { modo: "tempestade" }],
  [54, "marcha", { n: 30, milhares: true, canhoes: 2 }],
  [55, "retrato", R(F.MOREIRA, { golpe: "Moreira", sobr: 0.6, figurantes: 5, figFn: (i) => F.SOLDADO(i) })],
  [56, "marcha", { n: 34, milhares: true, canhoes: 4, oficial: F.MOREIRA, bandeira: true }],
  [57, "marcha", { n: 20, canhoes: 2, bandeira: true }],
  [58, "ceu", { modo: "tempestade", vila: true }],
  [59, "marcha", { n: 30, milhares: true, canhoes: 2 }],
  [60, "retrato", R(F.MOREIRA, { boca: "sorriso", sobr: 0.3, rifle: false, gesto: "aponta" })],
  [61, "emboscada", { tiros: "resistência", soldados: 6 }],
  [62, "batalha", { canhoes: 3, periodo: 1.2, golpe: "intensos" }],
  [63, "queda", { em: "atingido" }],
  [64, "marcha", { n: 12, recuo: true }],
  [65, "marcha", { n: 10, recuo: true, armasChao: true }],
  [66, "vila", { festa: true, gente: 12, perto: true }],
  [67, "governo", { n: 3, emo: "bravo", golpe: "ignorar" }],
  [68, "retrato", R(F.POLITICO(0), { set: "cidade", olhos: "meio", gesto: "queixo", sobr: -0.3 })],
  [69, "retrato", R(F.POLITICO(1), { set: "cidade", sobr: -0.5, olhos: "choque", boca: "aberta" })],
  [70, "papel", { qual: "jornal", manchete: ["DERROTA EM", "CANUDOS"] }],
  [71, "papel", { qual: "jornal", nome: "GAZETA DA TARDE", manchete: ["CANUDOS", "AMEAÇA A", "REPÚBLICA"] }],
  [72, "governo", { n: 3, emo: "bravo", soco: "qualquer" }],
  [73, "marcha", { n: 30, milhares: true, canhoes: 3 }],
  [74, "marcha", { n: 34, milhares: true, canhoes: 4, bandeira: true, golpe: "milhares" }],
  [75, "marcha", { n: 16, carroca: true, canhoes: 2 }],
  [76, "retrato", R(F.ARTUR, { golpe: "Artur", sobr: 0.55, bandeira: true })],
  [77, "retrato", R(F.ARTUR, { sobr: 0.7, figurantes: 5, figFn: (i) => F.SOLDADO(i) })],
  [78, "batalha", { vila: true, canhoes: 3, golpe: "destruir" }],
  [79, "cerco", {}],
  [80, "vila", { modo: "tarde", gente: 12, perto: true }],
  [81, "familia", { acao: "resistir", vila: true, modo: "tarde" }],
  [82, "familia", { acao: "medo", vila: true, modo: "tarde", membros: [F.SERTANEJA(0), F.CRIANCA(0), F.IDOSO, F.CRIANCA(1), F.SERTANEJA(2)] }],
  [83, "familia", { acao: "encurralados", vila: true, modo: "tarde", soldados: 6 }],
  [84, "familia", { acao: "fome", vila: true, modo: "tarde", explosoes: 3 }],
  [85, "batalha", { canhoes: 2, defensores: 5, vila: true }],
  [86, "marcha", { n: 34, milhares: true, canhoes: 4 }],
  [87, "batalha", { canhoes: 4, periodo: 1.0, vila: true, estado: "fogo", golpe: "superiores" }],
  [88, "ceu", { modo: "noite", vila: true }],
  [89, "familia", { acao: "luto", vila: true, modo: "noite", velas: true }],
  [90, "familia", { acao: "luto", vila: true, modo: "noite", velas: true, membros: [F.SERTANEJA(1), F.SERTANEJO(2), F.IDOSO, F.CRIANCA(0)] }],
  [91, "simbolos", { qual: "cajado" }],
  [92, "batalha", { defensores: 6, canhoes: 2, vila: true }],
  [93, "batalha", { canhoes: 4, periodo: 1.0, vila: true, estado: "fogo" }],
  [94, "vila", { modo: "fogo", estado: "fogo", gente: 0, explosoes: 3, subir: "caiu" }],
  [95, "vila", { modo: "tempestade", estado: "ruina", gente: 0 }],
  [96, "vila", { modo: "tempestade", estado: "ruina", gente: 0, perto: true }],
  [97, "vila", { modo: "tarde", estado: "ruina", gente: 0, soldados: 12 }],
  [98, "ceu", { modo: "tarde", vila: true, estado: "ruina" }],
  [99, "marcha", { n: 30, milhares: true, canhoes: 3 }],
  [100, "vila", { modo: "dia", gente: 14, subir: true }],
  [101, "pregacao", { n: 15, modo: "dia" }],
  [102, "governo", { n: 3, emo: "pensando", coroaPensamento: "monarquia" }],
  [103, "contraste", {}],
  [104, "retrato", R(F.EUCLIDES, { set: "cidade", gesto: "queixo", sobr: 0.1 })],
  [104, "papel", { qual: "livro" }, "Sertões"],
  [106, "familia", { acao: "luto", vila: true, estado: "ruina", modo: "tarde" }],
  [107, "familia", { acao: "medo", vila: true, estado: "ruina", modo: "tarde", membros: [F.SERTANEJA(0), F.SERTANEJO(1), F.CRIANCA(0)] }],
  [108, "ceu", { modo: "tarde", vila: true, estado: "ruina", cruz: true }],
  [109, "ceu", { modo: "tarde", figura: F.SERTANEJO(1), longe: false }],
  [110, "retrato", R(F.SERTANEJO(1), { modo: "tarde", sobr: 0.4, olhos: "ponto", golpe: "inteiro" })],
];

const norm = (s) => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]/g, "");
const PARTES = TEMPOS.partes, PAL = TEMPOS.palavras;
// início absoluto de cada plano
const PLANOS = ROTEIRO.map(([p, tipo, o, w]) => {
  let t0 = p === 0 ? 0 : PARTES[p].t0 - 0.12;
  if (w) { const x = PAL.find((q) => q.p === p && norm(q.w).startsWith(norm(w))); if (x) t0 = x.t0 - 0.07; }
  return { p, tipo, o, t0 };
});
PLANOS.forEach((s, i) => { s.t1 = i + 1 < PLANOS.length ? PLANOS[i + 1].t0 : TEMPOS.dur; s.T = s.t1 - s.t0; });
// legendas: 1–2 palavras por vez
const LEG = []; for (let i = 0; i < PAL.length; i++) { let txt = PAL[i].w; const t = PAL[i].t0; if (txt.replace(/[^\p{L}\d]/gu, "").length <= 3 && i + 1 < PAL.length && PAL[i + 1].p === PAL[i].p) { txt += " " + PAL[i + 1].w; i++; } LEG.push([txt, t, PAL[i].t1]); }

export async function criarCena(canvas, raiz) {
  const g = canvas.getContext("2d");
  const buf = document.createElement("canvas"); buf.width = W; buf.height = H; const bg = buf.getContext("2d");
  const cam = new Camera();
  const leg = document.createElement("div"); leg.id = "legenda"; raiz.appendChild(leg);
  raiz.dataset.duration = TEMPOS.dur.toFixed(2);
  function desenharPlano(gg, s, t) {
    const lt = t - s.t0;
    const ctx = { T: s.T, w: (pal) => { const x = PAL.find((q) => q.t0 >= s.t0 - 0.05 && q.t0 < s.t1 && norm(q.w).startsWith(norm(pal))); return x ? x.t0 - s.t0 : null; } };
    gg.save(); TIPOS[s.tipo](gg, cam, lt, ctx, s.o); gg.restore();
  }
  function quadro(t) {
    let i = PLANOS.findIndex((s) => t < s.t1); if (i < 0) i = PLANOS.length - 1;
    const s = PLANOS[i];
    g.clearRect(0, 0, W, H);
    desenharPlano(g, s, t);
    if (i > 0 && t - s.t0 < FUSAO) { bg.clearRect(0, 0, W, H); desenharPlano(bg, PLANOS[i - 1], t); g.save(); g.globalAlpha = 1 - (t - s.t0) / FUSAO; g.drawImage(buf, 0, 0); g.restore(); }
    // fade final
    if (t > TEMPOS.dur - 1.2) { g.fillStyle = `rgba(0,0,0,${Math.min(1, (t - (TEMPOS.dur - 1.2)) / 1.2)})`; g.fillRect(0, 0, W, H); }
    let txt = ""; for (const [w, a, b] of LEG) { if (t >= a - 0.02) txt = t < b + 0.35 ? w : ""; else break; } leg.textContent = txt;
  }
  return { quadro };
}
