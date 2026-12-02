// "The Cadaver Synod" (Roma, 897) — ~29 min. Cenários 3D de Roma no século IX (placas pré-renderizadas por plano) + personagens 2.5D com captura de movimento.
import { Cam, VW, VH, P, Act, drawAct, drawLayer, drawSprite, Sprite, Layer, glow, caption, bigText, stamp, post, tint, weather, fire, clamp, lerp, smooth, easeIn, easeOut, hash, puff, beam, smokeCol, boom, mixc, rng } from "../../medieval2d/src/engine";
import type { Outfit, FrontOpts } from "../../medieval2d/src/toon";
import { INK } from "../../medieval2d/src/toon";
import FALAS_J from "../som/falas.json";
import { dinT, soco } from "../../src/videos/dinamica";
import { extensao, CamM } from "./placa";
import { ehNoite } from "./roma";
import { carregarMocap, carregarBichos, desenhaBoneco, desenhaAnimais, comContorno, ehLoop, LOCO, velPasso, duracao } from "./mocap";
import type { Boneco, Arma, Animal } from "./mocap";
import PAL from "../som/palavras.json";

export const OFF = 0.5;
type Pw = { w: string; s: number; e: number };
const FR: Pw[][] = []; { let cur: Pw[] = []; for (const p of PAL as Pw[]) { cur.push(p); if (/[.?!]$/.test(p.w)) { FR.push(cur); cur = []; } } if (cur.length) FR.push(cur); }
export const F = (i: number) => FR[i][0].s + OFF;
const norm = (s: string) => s.toLowerCase().replace(/[^a-z]/g, "");
export const W = (i: number, k: string, n = 0) => { const lst = FR[i].filter((p) => norm(p.w) === k); if (!lst.length) throw new Error(`palavra "${k}" não está na frase ${i}`); return lst[Math.min(n, lst.length - 1)].s + OFF; };
export const FIM_VOZ = FR[FR.length - 1].slice(-1)[0].e + OFF, DUR = Math.ceil(FIM_VOZ + 5);
// ---------------- elenco: os personagens históricos caracterizados como nas fontes, figurantes únicos ----------------
const lid = (t: number, i: number) => { const per = 2.4 + 1.6 * hash(i), k = Math.floor(((t + hash(i + 3) * per) % per) * 30); return k < 4 ? [0.5, 1, 1, 0.5][k] : 0; };
const O = (o: Partial<Outfit>): Outfit => ({ jacket: "#5a4a3a", pants: "#3a3028", boots: "#2a2018", ...o } as Outfit);
// --- os papas: batina branca, casula de cor própria, pálio (faixa branca), mitra branca; cada um com rosto e barba seus ---
const papa = (cara: any, casula: string, barba: string | undefined, cabelo: string, ex: Partial<Outfit> = {}) => O({ cara, jacket: casula, dress: "#f2ede2", pants: "#f2ede2", boots: "#8a1a1a", hat: "mitre", cap: "#f4efe2", hair: cabelo, beard: barba, scarf: "#f4efe2", cross: true, belt: "#c9a24a", ...ex });
const CARA_FOR = { olho: 0.86, vao: 1.0, sob: 1.15, sobI: -1.5, nariz: 3, boca: 0.9, rugas: 2, olheira: true, cicatriz: 0, sardas: false, pupila: 1, unida: false };
/** Formoso papa (891–896): velho de uns 75–80 anos, barba branca curta, casula dourada, manto vermelho */
const FORMOSO = papa(CARA_FOR, "#c9a24a", "#e4e0d8", "#e4e0d8", { cloak: "#8a1a1a" });
/** Formoso bispo de Porto (864–876): meia-idade, tonsura, barba grisalha, roxo de bispo, cruz de peito */
const FORMOSO_BISPO = O({ cara: { ...CARA_FOR, rugas: 1, olheira: false }, jacket: "#4a2a5a", dress: "#4a2a5a", pants: "#4a2a5a", boots: "#2a1a14", hat: "tonsure", hair: "#7a6a5a", beard: "#8a7a6a", cross: true, belt: "#c9a24a", cloak: "#2a1a3a" });
/** Formoso exilado e excomungado (876–883): capuz, manto marrom gasto */
const FORMOSO_EXILIO = O({ cara: { ...CARA_FOR, rugas: 2 }, jacket: "#5a4a3a", dress: "#5a4a3a", pants: "#4a3a2a", boots: "#2a2018", hat: "hood", cap: "#4a3a2a", hair: "#a09888", beard: "#a09888", belt: "#3a2a1a" });
/** o cadáver de Formoso: nove meses na cova, pele cinza-esverdeada, órbitas fundas; vestido de novo com as vestes papais */
const CADAVER = O({ ...FORMOSO, cara: { ...CARA_FOR, morto: true }, skin: "#a3a58e", beard: "#bcb8aa", hair: "#bcb8aa", cloak: "#5a1414", jacket: "#a88a3a", dress: "#d8d0bc", pants: "#d8d0bc" });
/** o cadáver depois do veredito: vestes arrancadas, só uma túnica de saco */
const CADAVER_NU = O({ cara: { ...CARA_FOR, morto: true }, skin: "#9a9c86", jacket: "#7a7262", dress: "#7a7262", pants: "#7a7262", boots: "#5a5246", hat: "hair", hair: "#bcb8aa", beard: "#bcb8aa" });
/** Estêvão VI (896–897): o juiz. Barba preta cerrada, sobrancelha unida e inclinada, casula vermelho-sangue, manto preto */
const ESTEVAO = papa({ olho: 0.78, vao: 0.92, sob: 1.7, sobI: 3, nariz: 4, boca: 1.0, rugas: 1, olheira: true, cicatriz: 0, sardas: false, pupila: 0, unida: true }, "#7a1014", "#1a1410", "#1a1410", { cloak: "#1e0c0c", cap: "#efe6d4" });
/** Estêvão preso: sem mitra, túnica rasgada */
const ESTEVAO_PRESO = O({ ...ESTEVAO, hat: "hair", jacket: "#6a5a4a", dress: "#6a5a4a", pants: "#5a4a3a", cloak: undefined, scarf: undefined, cross: false, belt: undefined });
/** os outros papas da história */
const NICOLAU = papa({ olho: 0.95, sob: 1.2, nariz: 2, rugas: 1, cicatriz: 0, pupila: 1 }, "#4a2a6a", "#3a2a1a", "#3a2a1a");
const JOAO8 = papa({ olho: 0.82, sob: 1.4, sobI: 1.5, nariz: 4, rugas: 2, olheira: false, cicatriz: 0, pupila: 0 }, "#1e4a3a", "#ece8e0", "#ece8e0", { beardLong: true, cloak: "#2a1a14" });
const MARINO = papa({ olho: 1.0, sob: 1.0, nariz: 1, rugas: 1, cicatriz: 0, pupila: 1 }, "#2a3a6a", "#8a8a8a", "#8a8a8a");
const ESTEVAO5 = papa({ olho: 0.9, sob: 0.9, nariz: 3, rugas: 2, olheira: true, cicatriz: 0 }, "#6a4a1a", "#b8b0a0", "#b8b0a0");
const BONIFACIO = papa({ olho: 0.9, sob: 0.8, nariz: 2, rugas: 2, olheira: true, cicatriz: 0, pupila: 1 }, "#3a5a3a", "#c8c0b0", "#c8c0b0");
const TEODORO = papa({ olho: 1.1, vao: 1.05, sob: 0.8, sobI: -2, nariz: 1, rugas: 1, cicatriz: 0, pupila: 1 }, "#e8dcc0", "#d8c8a8", "#d8c8a8", { cloak: "#c9a24a" });
const JOAO9 = papa({ olho: 1.0, sob: 1.0, nariz: 2, rugas: 0, cicatriz: 0, pupila: 1 }, "#1e3a7a", "#b88a4a", "#b88a4a");
const SERGIO = papa({ olho: 0.8, vao: 0.95, sob: 1.5, sobI: 2.5, nariz: 4, rugas: 1, cicatriz: 2, pupila: 0 }, "#4a0e1a", "#2a1a12", "#2a1a12", { cloak: "#141010" });
// --- Spoleto: vermelho e ouro ---
/** Guido III de Spoleto, imperador em 891: forte, barba castanha, coroa, cota de malha, sobreveste vermelha, manto dourado */
const GUIDO = O({ cara: { olho: 0.85, vao: 1.05, sob: 1.45, sobI: 2, nariz: 4, rugas: 1, cicatriz: 1, olheira: false, sardas: false, pupila: 0 }, jacket: "#a81e22", pants: "#6a6e74", boots: "#3a2018", hat: "crown", hair: "#6a3a1a", beard: "#6a3a1a", build: "stout", malha: true, cloak: "#c9a24a", fur: "#e8e0d0", belt: "#c9a24a" });
/** Lamberto, filho de Guido, coimperador ainda adolescente: sem barba, cabelo claro, coroa */
const LAMBERTO = O({ cara: { olho: 1.12, vao: 1.0, sob: 0.85, sobI: 1, nariz: 1, rugas: 0, cicatriz: 0, olheira: false, sardas: true, pupila: 1 }, jacket: "#e8c040", pants: "#7a1a1a", boots: "#4a2a1a", hat: "crown", hair: "#b88a4a", cloak: "#a81e22", belt: "#c9a24a" });
const LAMBERTO_GUERRA = O({ ...LAMBERTO, malha: true, hat: "coifcrown", cap: "#8a9098", shield: "#a81e22", shieldB: "#e8c040", shieldP: 2 });
/** Ageltrude, mãe de Lamberto: véu escuro de viúva, vestido vinho, colar, olhar frio */
const AGELTRUDE = O({ cara: { olho: 0.86, vao: 0.95, sob: 1.25, sobI: 2.5, nariz: 2, rugas: 1, cicatriz: 0, olheira: true, pupila: 0 }, jacket: "#3a0e1a", dress: "#3a0e1a", pants: "#3a0e1a", boots: "#1a0a0a", hat: "veil", cap: "#1a1418", belt: "#c9a24a", necklace: true, cloak: "#141014" });
// --- os francos ---
/** Arnulfo da Caríntia: rei franco, bigode e barba ruiva, coroa, manto vermelho com pele, malha, sobreveste azul */
const ARNULFO = O({ cara: { olho: 0.9, vao: 1.0, sob: 1.3, sobI: 1, nariz: 3, rugas: 1, cicatriz: 0, olheira: false, sardas: false, pupila: 1 }, jacket: "#1e3a7a", pants: "#6a6e74", boots: "#3a2a1a", hat: "crown", hair: "#a8642a", beard: "#a8642a", moustache: "#a8642a", malha: true, cloak: "#7a1a1a", fur: "#e8e0d0", belt: "#c9a24a", build: "stout" });
const ARNULFO_DOENTE = O({ ...ARNULFO, malha: false, jacket: "#e8dcc8", dress: "#e8dcc8", cara: { olho: 0.9, sob: 1.0, nariz: 3, rugas: 2, olheira: true, cicatriz: 0 } });
/** Carlos Magno (na lembrança): barba branca longa, coroa, manto vermelho e branco */
const CARLOS = O({ cara: { olho: 0.9, sob: 1.2, nariz: 3, rugas: 2, cicatriz: 0, pupila: 1 }, jacket: "#f2ede2", dress: "#f2ede2", pants: "#7a1a1a", boots: "#3a1a1a", hat: "crown", hair: "#ece8e0", beard: "#ece8e0", beardLong: true, cloak: "#8a1a1a", fur: "#efe8dc", belt: "#c9a24a", cross: true });
/** Bóris I da Bulgária: barba longa escura, coroa, verde e vermelho, gola de pele */
const BORIS = O({ cara: { olho: 0.88, vao: 1.08, sob: 1.35, sobI: 0.5, nariz: 4, rugas: 1, cicatriz: 0, olheira: false, pupila: 0 }, jacket: "#2a6a3a", dress: "#2a6a3a", pants: "#3a2a1a", boots: "#6a3a1a", hat: "crown", hair: "#2a1a12", beard: "#2a1a12", beardLong: true, cloak: "#b01e1e", fur: "#4a3a2a", belt: "#c9a24a", skin: "#e8bf98" });
/** o diácono nomeado para defender o morto: jovem, tonsura, dalmática clara, apavorado */
const DIACONO = O({ cara: { olho: 1.15, vao: 1.0, sob: 0.75, sobI: -3, nariz: 1, rugas: 0, cicatriz: 0, olheira: true, sardas: true, pupila: 1 }, jacket: "#e8dcc0", dress: "#e8dcc0", pants: "#e8dcc0", boots: "#3a2a1a", hat: "tonsure", hair: "#5a3a1a", sash: "#8a1a1a", belt: "#8a1a1a" });
/** o monge da visão (e cronista): capuz preto */
const MONGE = O({ cara: { olho: 1.0, sob: 1.0, nariz: 2, rugas: 1, cicatriz: 0, pupila: 1 }, jacket: "#1e1a18", dress: "#1e1a18", pants: "#1e1a18", boots: "#141010", hat: "tonsure", hair: "#4a3a2a", cross: true, belt: "#6a5a4a" });
// --- figurantes: cada id gera um visual próprio ---
const PELE = ["#ffe2c2", "#f5c9a0", "#ecd0b6", "#f2d2b0", "#e8bf98", "#fbe0c8", "#d9a880", "#f0c8a8"];
const CABELO = ["#d8b060", "#a86a3a", "#2a1a12", "#8a5a2a", "#d8d0b8", "#6a3a1a", "#a07030", "#141010", "#5a4a3a", "#b88a4a", "#7a2a10", "#9a9a9a"];
const pega = <T,>(a: T[], id: number, k: number) => a[Math.floor(hash(id * 3.17 + k * 11.3) * a.length)];
/** cardeais, bispos e padres do sínodo: tonsura ou mitra, vermelho/roxo/preto/branco, barbas variadas */
const cleroGen = (id: number): Outfit => { const r = (k: number) => hash(id * 2.91 + k * 4.4), c0 = pega(["#22201e", "#4a1a1a", "#e8dcc0", "#3a2a4a", "#6a1a2a", "#2a2a3a", "#5a4a3a", "#7a1a1a"], id, 81), mitra = r(88) < 0.35, cab = pega(CABELO, id, 83);
  return O({ jacket: c0, dress: c0, pants: c0, boots: "#1a1410", hat: mitra ? "mitre" : r(82) < 0.75 ? "tonsure" : "hood", cap: mitra ? pega(["#f4efe2", "#e8dcc0"], id, 89) : c0, hair: cab, beard: r(84) < 0.55 ? cab : undefined, cross: r(86) < 0.6, skin: pega(PELE, id, 87), belt: pega(["#e8dcc0", "#c9a24a", "#8a1a1a"], id, 90), cloak: r(91) < 0.3 ? pega(["#7a1a1a", "#1a1414", "#4a2a5a"], id, 92) : undefined, build: r(93) < 0.18 ? "stout" : undefined }); };
const mongeGen = (id: number): Outfit => { const r = (k: number) => hash(id * 1.71 + k * 3.3), c0 = pega(["#1e1a18", "#4a3a2a", "#3a3028", "#5a4a3a"], id, 31); return O({ jacket: c0, dress: c0, pants: c0, boots: "#1a1410", hat: r(32) < 0.6 ? "hood" : "tonsure", cap: c0, hair: pega(CABELO, id, 33), beard: r(34) < 0.4 ? pega(CABELO, id, 35) : undefined, skin: pega(PELE, id, 36), belt: "#8a7a5a" }); };
/** povo de Roma no século IX: túnicas simples, capuzes, véus, crianças */
const povoGen = (id: number): Outfit => { const r = (k: number) => hash(id * 4.13 + k * 3.07), j = pega(["#8a6a4a", "#4a5a6a", "#7a6a3a", "#5a3a3a", "#3e5a44", "#a88a5a", "#5a4a6a", "#7a4a2a", "#c8b898", "#6a3a2a", "#3a4a5a", "#7a5a5a", "#9a8a6a", "#4a4a3a"], id, 41), cab = pega(CABELO, id, 42);
  const mulher = r(43) < 0.42, crianca = r(44) < 0.14, pele = pega(PELE, id, 47);
  if (mulher) return O({ jacket: j, pants: j, dress: j, hat: r(45) < 0.75 ? "veil" : "hood", cap: pega(["#efe8da", "#d8cfbe", "#c8b898", "#7a2a2a", "#2a3a5a", "#4a3a2a"], id, 46), hair: cab, skin: pele, build: crianca ? "kid" : undefined, belt: r(48) < 0.5 ? "#5a3a20" : undefined });
  return O({ jacket: j, pants: pega(["#3a3028", "#4a4038", "#5a4a3a", "#6a5a48"], id, 49), dress: r(58) < 0.35 ? j : undefined, hat: crianca ? "hair" : pega(["hood", "hair", "cap", "hood", "hair"], id, 50), hair: cab, cap: pega(["#5a4a3a", "#7a3a2a", "#c8b898", "#4a4a3a", "#3a3a4a"], id, 51),
    beard: !crianca && r(52) < 0.6 ? cab : undefined, moustache: !crianca && r(53) < 0.2 ? cab : undefined, skin: pele, build: crianca ? "kid" : r(55) < 0.15 ? "stout" : undefined, belt: r(56) < 0.5 ? "#5a3a20" : undefined }); };
/** coveiros: capuz, roupa suja de terra */
const coveiroGen = (id: number): Outfit => { const r = (k: number) => hash(id * 6.1 + k * 2.2), j = pega(["#4a3a2a", "#3a3028", "#5a4a36", "#2e2a24"], id, 61), cab = pega(CABELO, id, 62);
  return O({ jacket: j, pants: "#2e2620", boots: "#1e1812", hat: r(63) < 0.7 ? "hood" : "hair", cap: pega(["#3a2e22", "#2a2420", "#4a3a2a"], id, 64), hair: cab, beard: r(65) < 0.7 ? cab : undefined, skin: pega(PELE, id, 66), belt: "#2a1a10", build: r(67) < 0.2 ? "stout" : undefined }); };
/** soldados de Spoleto: elmo de placas ou nasal, malha, escudo redondo vermelho e ouro */
const spoletoGen = (id: number): Outfit => { const r = (k: number) => hash(id * 7.31 + k * 1.93), cab = pega(CABELO, id, 1);
  return O({ jacket: pega(["#a81e22", "#e8c040", "#7a1a1a", "#c89a2a"], id, 2), pants: "#5a5048", boots: "#3a2a1a", malha: r(4) < 0.7, hat: pega(["spangen", "nasal", "coifnasal", "spangen", "hair"], id, 5), cap: "#8a9098", band: "#9aa2ac", hair: cab,
    beard: r(7) < 0.6 ? cab : undefined, shield: pega(["#a81e22", "#e8c040"], id, 3), shieldB: pega(["#e8c040", "#a81e22", "#141414"], id, 8), shieldP: pega([0, 1, 2, 4], id, 9), skin: pega(PELE, id, 10), belt: "#3a2a1a", build: r(11) < 0.15 ? "stout" : undefined }); };
/** guerreiros francos de Arnulfo: azul e branco, elmo nasal, escudo redondo com umbo */
const francoGen = (id: number): Outfit => { const r = (k: number) => hash(id * 5.11 + k * 2.71), cab = pega(CABELO, id, 2);
  return O({ jacket: pega(["#1e3a7a", "#e8dcc0", "#2a4a8a", "#5a6a7a", "#3a2a1a"], id, 3), pants: "#6a6e74", boots: "#3a3028", malha: r(1) < 0.75, hat: pega(["nasal", "coifnasal", "spangen", "nasal"], id, 4), cap: "#8a9098", band: "#9aa2ac", hair: cab, beard: r(5) < 0.5 ? cab : undefined, moustache: r(5) >= 0.5 ? cab : undefined,
    shield: pega(["#1e3a7a", "#e8dcc0", "#b01e1e", "#2a2a2a"], id, 6), shieldB: pega(["#e8c040", "#f4efe2", "#1e3a7a"], id, 7), shieldP: pega([0, 1, 2, 4], id, 8), skin: pega(PELE, id, 9), belt: "#3a2a1a", cloak: r(10) < 0.2 ? "#2a2a3a" : undefined }); };
/** guardas papais / milícia romana */
const guardaGen = (id: number): Outfit => { const r = (k: number) => hash(id * 3.33 + k * 1.7), cab = pega(CABELO, id, 1);
  return O({ jacket: pega(["#7a1a1a", "#e8dcc0", "#5a1a1a"], id, 2), pants: "#4a4038", boots: "#2a2018", malha: true, hat: pega(["nasal", "coifnasal", "spangen"], id, 3), cap: "#8a9098", band: "#9aa2ac", hair: cab, beard: r(4) < 0.5 ? cab : undefined, shield: "#7a1a1a", shieldB: "#e8c040", shieldP: 2, skin: pega(PELE, id, 5), belt: "#3a2a1a" }); };
/** búlgaros da corte de Bóris: cabelos longos, barbas, verde, vermelho, peles */
const bulgaroGen = (id: number): Outfit => { const r = (k: number) => hash(id * 2.2 + k * 5.1), cab = pega(["#2a1a12", "#141010", "#3a2a1a", "#5a4a3a"], id, 1);
  return O({ jacket: pega(["#2a6a3a", "#b01e1e", "#e8dcc0", "#5a3a1a", "#3a4a2a"], id, 2), pants: "#3a2a1a", boots: "#5a3a1a", hat: r(3) < 0.5 ? "longhair" : "hair", hair: cab, beard: cab, beardLong: r(4) < 0.5, fur: r(5) < 0.6 ? "#5a4a3a" : undefined, skin: pega(PELE, id, 6), belt: "#c9a24a" }); };
/** nobres romanos (as famílias que disputam o papado) */
const nobreGen = (id: number): Outfit => { const r = (k: number) => hash(id * 8.21 + k * 1.37), cab = pega(CABELO, id, 61), mulher = r(62) < 0.25, j = pega(["#2a3a7a", "#7a1a2a", "#2a5a3a", "#6a3a7a", "#8a6a2a", "#1e4a5a", "#5a1a1a"], id, 63);
  if (mulher) return O({ jacket: j, pants: j, dress: j, hat: "veil", cap: pega(["#f2ece0", "#e8dcc0", "#c8b898"], id, 64), hair: cab, skin: pega(PELE, id, 65), belt: "#c9a24a", necklace: r(66) < 0.5 });
  return O({ jacket: j, dress: r(67) < 0.5 ? j : undefined, pants: pega(["#3a3028", "#2a2a3a", "#4a3a2a"], id, 68), hat: r(69) < 0.25 ? "fillet" : "hair", hair: cab, beard: r(70) < 0.6 ? cab : undefined, cloak: pega(["#3a1a1a", "#1a2a4a", "#2a3a1a", "#4a2a4a", "#6a4a1a"], id, 71), fur: r(72) < 0.3 ? "#e8e0d0" : undefined, belt: "#c9a24a", skin: pega(PELE, id, 73), build: r(74) < 0.2 ? "stout" : undefined }); };
type Prop = FrontOpts["prop"];
const ID = { FOR: 1, EST: 2, GUI: 3, LAM: 4, AGE: 5, ARN: 6, BOR: 7, JO8: 8, NIC: 9, MAR: 10, ST5: 11, BON: 12, TEO: 13, JO9: 14, SER: 15, DIA: 16, MON: 17, CAR: 18, GUARDA: 21, CARD: 22, COV: 23, POVO: 24, CAR2: 25, NOB: 26 };
const T = (f: number, w?: string, n = 0) => (w ? W(f, w, n) : F(f));

// ---------------- objetos 2D (cartões) ----------------
const SP = (key: string, w: number, h: number, ppm: number, paint: Sprite["paint"]): Sprite => ({ key, w, h, ppm, paint });
const SPR = {
  ouro: SP("ouro", 1.4, 0.9, 300, (W) => { W.rect(-0.55, 0, 1.1, 0.5, "#6a4426", 2.5); W.rect(-0.55, 0.42, 1.1, 0.1, "#c9a24a", 2); for (let i = 0; i < 14; i++) W.ell(-0.42 + hash(i) * 0.84, 0.55 + hash(i * 3) * 0.2, 0.08, 0.05, "#ffd24a", 1.2); }),
  livro: SP("livroAberto", 1.8, 1.0, 400, (W) => { W.poly([[-0.8, 0.05], [0, 0.0], [0.8, 0.05], [0.8, 0.9], [0, 0.85], [-0.8, 0.9]], "#efe4c4", 2.5); W.line([[0, 0], [0, 0.85]], 2.5, "#8a7a5a");
    for (let k = 0; k < 10; k++) { W.line([[-0.7, 0.74 - k * 0.065], [-0.08, 0.74 - k * 0.065]], 1.2, "#5a4a3a"); W.line([[0.08, 0.74 - k * 0.065], [k === 4 ? 0.4 : 0.7, 0.74 - k * 0.065]], 1.2, "#5a4a3a"); } W.rect(-0.7, 0.62, 0.18, 0.2, "#8a2a22", 1); }),
  mapaMesa: SP("mapaMesa", 2.4, 0.4, 260, (W) => { W.poly([[-1.1, 0.05], [1.1, 0.05], [1.0, 0.32], [-1.0, 0.32]], "#e8d8a8", 2); W.line([[-0.6, 0.1], [-0.2, 0.28]], 2, "#3a6a8a"); W.ell(0.3, 0.2, 0.08, 0.04, "#b01e1e", 1); W.ell(-0.5, 0.15, 0.06, 0.03, "#2a4a8a", 1); }),
  coroa: SP("coroa", 0.6, 0.4, 500, (W) => { W.poly([[-0.22, 0.02], [0.22, 0.02], [0.24, 0.22], [0.12, 0.12], [0, 0.3], [-0.12, 0.12], [-0.24, 0.22]], "#e8b632", 2); W.ell(0, 0.08, 0.035, 0.035, "#c0283a", 1); }),
  almofadaCoroa: SP("almCoroa", 0.9, 0.6, 400, (W) => { W.ell(0, 0.12, 0.38, 0.12, "#8a1a2a", 2); W.poly([[-0.2, 0.2], [0.2, 0.2], [0.22, 0.42], [0.11, 0.32], [0, 0.5], [-0.11, 0.32], [-0.22, 0.42]], "#e8b632", 2); }),
  trono: SP("trono", 1.6, 2.4, 220, (W) => { W.rect(-0.6, 0, 1.2, 0.55, "#5a3a22", 2.5); W.rect(-0.62, 0.5, 1.24, 1.7, "#2a3a7a", 2.5); W.rect(-0.08, 0.9, 0.16, 0.9, "#d8a83a", 0); W.rect(-0.35, 1.45, 0.7, 0.14, "#d8a83a", 0); W.ell(-0.62, 2.2, 0.12, 0.12, "#e8c040", 2); W.ell(0.62, 2.2, 0.12, 0.12, "#e8c040", 2); }),
  mesa: SP("mesa", 3.6, 1.0, 200, (W) => { W.rect(-1.7, 0.72, 3.4, 0.1, "#6e4a2c", 2.5); W.rect(-1.6, 0, 3.2, 0.74, "#4a3020", 2.5); W.poly([[-0.5, 0.82], [0.4, 0.82], [0.5, 0.86], [-0.4, 0.86]], "#f3eee0", 1.5); }),
  frasco: SP("frasco", 0.4, 0.5, 600, (W) => { W.poly([[-0.06, 0.4], [0.06, 0.4], [0.06, 0.3], [0.14, 0.18], [0.12, 0.02], [-0.12, 0.02], [-0.14, 0.18], [-0.06, 0.3]], "#9ac8b8", 1.8); W.rect(-0.07, 0.4, 0.14, 0.06, "#8a5a2a", 1); }),
  bacia: SP("bacia", 0.9, 0.4, 400, (W) => { W.poly([[-0.4, 0.3], [0.4, 0.3], [0.3, 0.04], [-0.3, 0.04]], "#b8a27a", 2); W.ell(0, 0.3, 0.4, 0.05, "#6a8a9a", 1.5); }),
  cesto: SP("cesto", 0.8, 0.6, 400, (W) => { W.poly([[-0.3, 0.45], [0.3, 0.45], [0.24, 0.02], [-0.24, 0.02]], "#b8904a", 2); for (let k = 0; k < 4; k++) W.line([[-0.28, 0.1 + k * 0.1], [0.28, 0.1 + k * 0.1]], 1, "#7a5a2a"); W.ell(-0.1, 0.5, 0.08, 0.06, "#c84a2a", 1); W.ell(0.08, 0.52, 0.08, 0.06, "#e8b030", 1); }),
  cabra: SP("cabra", 1.1, 0.9, 260, (W) => { for (const x of [-0.25, 0.2]) W.line([[x, 0.35], [x, 0.02]], 4, "#3a2a20"); W.ell(0, 0.5, 0.38, 0.2, "#6a5040", 2.5); W.ell(0.4, 0.62, 0.12, 0.1, "#5a4030", 2); W.line([[0.42, 0.7], [0.36, 0.86]], 2, "#2a2020"); }),
  tumba: SP("tumba", 2.4, 1.2, 220, (W) => { W.rect(-1.1, 0, 2.2, 0.8, "#d8ccb4", 2.5); W.poly([[-1.15, 0.8], [1.15, 0.8], [0.9, 1.05], [-0.9, 1.05]], "#e8dcc4", 2.5); W.rect(-0.05, 0.25, 0.1, 0.45, "#a89878", 0); W.rect(-0.22, 0.5, 0.44, 0.08, "#a89878", 0); }),
  saco: SP("saco", 0.8, 0.8, 400, (W) => { W.poly([[-0.3, 0.02], [0.3, 0.02], [0.34, 0.4], [0.12, 0.62], [-0.12, 0.62], [-0.34, 0.4]], "#a8844a", 2); W.line([[-0.12, 0.56], [0.12, 0.56]], 2, "#5a3a1a"); }),
  elmoCaido: SP("elmoCaido", 0.6, 0.4, 500, (W) => { W.poly([[-0.2, 0.02], [0.2, 0.02], [0.18, 0.18], [0, 0.34], [-0.18, 0.18]], "#9aa2ac", 2); W.poly([[-0.24, 0.04], [0.24, 0.04], [0.22, 0.12], [-0.22, 0.12]], "#e8c040", 1.5); }),
  escudoCaido: SP("escudoCaido", 0.9, 0.3, 400, (W) => { W.ell(0, 0.08, 0.4, 0.08, "#e8c040", 2); W.ell(0, 0.1, 0.1, 0.03, "#9aa2ac", 1); }),
  lancaCaida: SP("lancaCaida", 2.6, 0.2, 260, (W) => { W.line([[-1.2, 0.05], [1.1, 0.1]], 3, "#7a5a3a"); W.poly([[1.1, 0.06], [1.25, 0.1], [1.1, 0.14]], "#9aa2ac", 1); }),
  cama: SP("cama", 2.8, 1.4, 200, (W) => { W.rect(-1.3, 0, 0.14, 1.3, "#3a2414", 2.5); W.rect(1.16, 0, 0.14, 0.9, "#3a2414", 2.5); W.rect(-1.25, 0.3, 2.5, 0.28, "#4a2e1a", 2.5); W.poly([[-1.2, 0.58], [1.2, 0.58], [1.2, 0.72], [-1.2, 0.76]], "#e8dcc8", 2); W.ell(-0.95, 0.78, 0.26, 0.1, "#f4efe2", 2); W.poly([[-0.5, 0.6], [1.22, 0.6], [1.22, 0.5], [-0.5, 0.52]], "#6a1a1a", 1.5); }),
  tronoMorto: SP("tronoMorto", 1.6, 2.6, 220, (W) => { W.rect(-0.62, 0, 1.24, 0.6, "#3a2414", 2.5); W.rect(-0.66, 0.55, 1.32, 1.95, "#4a2a18", 2.5); W.rect(-0.5, 0.7, 1.0, 1.6, "#6a1418", 0); for (const x of [-0.66, 0.66]) { W.rect(x - 0.08, 0, 0.16, 1.2, "#2a1a10", 2); W.ell(x, 2.5, 0.11, 0.11, "#c9a24a", 2); } W.poly([[-0.4, 2.5], [0, 2.75], [0.4, 2.5]], "#4a2a18", 2); }),
  catedra: SP("catedra", 2.2, 2.9, 200, (W) => { for (let k = 0; k < 3; k++) W.rect(-1.0 + k * 0.12, k * 0.18, 2.0 - k * 0.24, 0.18, "#d8ccb4", 2); W.rect(-0.66, 0.54, 1.32, 0.5, "#e8dcc4", 2.5); W.rect(-0.7, 1.0, 1.4, 1.5, "#d8ccb4", 2.5); W.ell(0, 2.45, 0.7, 0.42, "#d8ccb4", 2.5); W.rect(-0.45, 1.1, 0.9, 1.25, "#7a1014", 0); W.ell(0, 2.42, 0.22, 0.22, "#c9a24a", 1.5); }),
  esquife: SP("esquife", 2.6, 0.7, 220, (W) => { W.rect(-1.2, 0.25, 2.4, 0.12, "#5a3a22", 2); for (const x of [-1.25, 1.25]) W.line([[x - 0.25 * Math.sign(x), 0.3], [x + 0.2 * Math.sign(x), 0.3]], 4, "#4a2a16"); W.poly([[-1.05, 0.37], [1.0, 0.37], [1.08, 0.52], [-1.1, 0.55]], "#d8ccb0", 2); W.ell(-0.95, 0.52, 0.16, 0.12, "#a3a58e", 2); }),
  vestes: SP("vestes", 1.4, 0.5, 300, (W) => { W.poly([[-0.6, 0.02], [0.55, 0.02], [0.6, 0.2], [0.2, 0.32], [-0.3, 0.28], [-0.62, 0.15]], "#a88a3a", 2); W.poly([[-0.3, 0.2], [0.4, 0.18], [0.3, 0.4], [-0.2, 0.42]], "#f2ede2", 2); W.poly([[0.1, 0.3], [0.5, 0.3], [0.55, 0.42], [0.15, 0.46]], "#5a1414", 1.5); }),
  dedos: SP("dedos", 0.5, 0.2, 700, (W) => { for (let k = 0; k < 3; k++) { W.ell(-0.12 + k * 0.12, 0.05, 0.05, 0.022, "#a3a58e", 1.5); W.ell(-0.12 + k * 0.12 - 0.04, 0.05, 0.014, 0.016, "#6a1a1a", 0); } }),
  mesaEscriba: SP("mesaEscriba", 3.0, 1.1, 220, (W) => { W.rect(-1.4, 0.72, 2.8, 0.09, "#5a3a22", 2.5); W.rect(-1.3, 0, 0.12, 0.74, "#3a2414", 2); W.rect(1.18, 0, 0.12, 0.74, "#3a2414", 2); W.poly([[-0.9, 0.81], [-0.2, 0.81], [-0.15, 0.85], [-0.85, 0.86]], "#efe2bc", 1.5); W.ell(0.6, 0.86, 0.12, 0.06, "#1a1410", 1.5); W.line([[0.62, 0.86], [0.75, 1.05]], 1.5, "#e8dcc0"); }),
  banco: SP("banco", 3.2, 0.6, 220, (W) => { W.rect(-1.5, 0.42, 3.0, 0.1, "#5a3a22", 2); for (const x of [-1.35, 0, 1.35]) W.rect(x - 0.06, 0, 0.12, 0.44, "#3a2414", 1.5); }),
  lanternaChao: SP("lanternaChao", 0.4, 0.5, 600, (W) => { W.rect(-0.1, 0.02, 0.2, 0.28, "#2a2420", 2); W.rect(-0.07, 0.06, 0.14, 0.2, "#ffd070", 0); W.poly([[-0.12, 0.3], [0.12, 0.3], [0, 0.4]], "#2a2420", 1.5); }),
  pa: SP("pa", 0.6, 1.5, 300, (W) => { W.line([[0, 0.3], [0.05, 1.4]], 3, "#7a5530"); W.poly([[-0.14, 0.32], [0.14, 0.32], [0.1, 0.0], [-0.1, 0.0]], "#6a6258", 2); }),
  pergaminho: SP("pergaminho", 1.0, 1.2, 400, (W) => { W.rect(-0.35, 0.05, 0.7, 0.95, "#efe2bc", 2); W.ell(0, 1.0, 0.4, 0.06, "#d8c898", 1.5); W.ell(0, 0.05, 0.4, 0.06, "#d8c898", 1.5); for (let k = 0; k < 7; k++) W.line([[-0.25, 0.85 - k * 0.1], [0.25, 0.85 - k * 0.1]], 1, "#5a4a3a"); }),
};

// ---------------- cena: todo mundo se move com captura de movimento ----------------
type Item = { z: number; d: (g: CanvasRenderingContext2D, c: Cam) => void };
type Ctx2 = CanvasRenderingContext2D;
const FALAS: { t0: number; t1: number; quem: number; texto: string }[] = FALAS_J as any;
const falando = (id: number, t: number) => FALAS.some((f) => f.quem === id && t >= f.t0 && t <= f.t1);
const ARMAS: Record<string, Arma> = { sword: "sword", axe: "axe", spear: "spear", torch: "torch", scroll: "scroll", bag: "bag", crucifix: "crucifix", bow: "bow", lance: "lance", banner: "banner", mace: "mace", staff: "staff", relic: "relic", book: "book", cup: "cup" };
type B2 = Partial<Boneco> & { o: Outfit; id: number; x: number; z: number; clip: string; atraso?: number; depois?: string; antes?: string; anda?: boolean };
/** passos de uma coreografia: [animação, duração] — cada passo emenda no próximo com mistura suave */
type Passo = [string, number];
const escDe = (o: Outfit, esc?: number) => esc ?? (o.build === "kid" ? 0.78 : o.build === "stout" ? 1.02 : 1);
class Sc {
  A: Item[] = []; fr: ((g: Ctx2, c: Cam) => void)[] = []; bichos: Animal[] = [];
  constructor(public t: number, public lt = 0, public base = 0) {}
  /** tempo (s, dentro do plano) do instante absoluto t do filme */
  em(tAbs: number) { return tAbs - (this.t - this.lt); }
  /** id único de figurante neste plano (ninguém se repete entre planos) */
  fig(k: number) { return 100000 + this.base * 1000 + k; }
  /** boneco animado. Animações de uma vez só tocam a partir de `atraso` (s no plano) e depois passam suavemente para `depois`;
   *  animações de andar só valem com deslocamento real (anda: true) — nada de andar parado no lugar */
  b(bn: B2) { const t = this.t, fal = falando(bn.id, t);
    let clip = bn.clip, tt = bn.t, loop = bn.loop ?? ehLoop(clip), clip2 = bn.clip2, t2 = bn.t2, k2 = bn.k2;
    if (LOCO.has(clip) && !bn.anda) { clip = bn.o.shield ? "Idle_Shield_Loop" : "Idle_Loop"; loop = true; tt = undefined; }
    const idle = bn.depois ?? (bn.antes ?? (bn.o.shield && bn.escudo ? "Idle_Shield_Loop" : "Idle_Loop"));
    if (!loop && tt === undefined) { const u = this.lt - (bn.atraso ?? 0), D = duracao(clip);
      if (u < 0) { clip = bn.antes ?? idle; tt = t + hash(bn.id) * 7; loop = true; }
      else { tt = Math.min(u, D - 0.001); if (u < 0.25 && (bn.atraso ?? 0) > 0) { clip2 = bn.antes ?? "Idle_Loop"; t2 = t + hash(bn.id) * 7; k2 = 1 - u / 0.25; } else if (u > D) { clip2 = idle; t2 = ehLoop(idle) ? t + hash(bn.id) * 7 : Math.min(u - D, duracao(idle) - 0.001); k2 = clamp((u - D) / 0.45); } } }
    if (fal && clip.startsWith("Idle_Loop")) clip = "Idle_Talking_Loop";
    const full: Boneco = { blink: lid(t, bn.id), ...bn, clip, loop, t: tt ?? t + hash(bn.id) * 7, clip2, t2, k2,
      expr: fal ? (Math.floor(t * 8 + bn.id) % 2 ? "shout" : (bn.expr === "shout" ? "stern" : bn.expr ?? "neutral")) : bn.expr } as Boneco;
    this.A.push({ z: bn.z, d: (g, c) => desenhaBoneco(g, c, full) }); }
  /** coreografia: sequência de animações com emenda suave (sem repetir o mesmo movimento) */
  seq(bn: Omit<B2, "clip">, passos: Passo[], t0 = 0) { let u = this.lt - t0, i = 0; while (i < passos.length - 1 && u > passos[i][1]) { u -= passos[i][1]; i++; }
    const [c, d] = passos[i], loop = ehLoop(c), D = duracao(c), tt = loop ? this.t + hash(bn.id) * 5 : Math.min(u, D - 0.001);
    let clip2: string | undefined, t2: number | undefined, k2 = 0; if (i > 0 && u < 0.3) { const [cp, dp] = passos[i - 1]; clip2 = cp; t2 = ehLoop(cp) ? this.t + hash(bn.id) * 5 : Math.min(dp, duracao(cp) - 0.001); k2 = 1 - u / 0.3; }
    else if (!loop && u > D) { clip2 = passos[Math.min(i + 1, passos.length - 1)][0]; t2 = this.t + hash(bn.id) * 5; k2 = clamp((u - D) / 0.35) * (i === passos.length - 1 ? 0 : 1); }
    this.b({ ...bn, clip: c, t: tt, loop, clip2, t2, k2 }); void d; }
  /** pose parada de um quadro de uma animação (ajoelhado, deitado...) com respiração leve */
  pose(bn: Omit<B2, "clip">, clip: string, quadro: number) { this.b({ ...bn, clip, t: quadro + Math.sin(this.t * 1.6 + bn.id) * 0.02, loop: false }); }
  /** caminhada de (x0,z0) a (x1,z1) começando em t0 (tempo do filme). A velocidade é a do passo da animação: o pé não patina */
  andar(o: Outfit, id: number, x0: number, z0: number, x1: number, z1: number, t0: number, ex: Partial<B2> & { corre?: boolean; lookFim?: number } = {}) {
    const clip = ex.clip ?? (ex.corre ? "Jog_Fwd_Loop" : "Walk_Loop"), v = velPasso(clip) * escDe(o, ex.esc), L = Math.hypot(x1 - x0, z1 - z0), dur = L / v, u = this.t - t0, k = clamp(u / dur);
    const x = lerp(x0, x1, k), z = lerp(z0, z1, k), dir = Math.atan2(x1 - x0, -(z1 - z0)), fim = ex.lookFim ?? 0;
    if (u <= 0) { this.b({ ...ex, o, id, x, z, clip: o.shield ? "Idle_Shield_Loop" : "Idle_Loop", giro: ex.giro ?? dir * 0.5 }); return; }
    if (u < dur) { const ini = clamp(u / 0.3); this.b({ ...ex, o, id, x, z, clip, t: u, loop: true, anda: true, giro: dir, clip2: ini < 1 ? "Idle_Loop" : undefined, t2: this.t, k2: 1 - ini }); return; }
    const p = clamp((u - dur) / 0.5); this.b({ ...ex, o, id, x, z, clip: "Idle_Loop", giro: lerp(dir, fim, smooth(clamp((u - dur) / 0.8))), clip2: p < 1 ? clip : undefined, t2: dur, k2: 1 - p }); }
  /** fila andando de lado com velocidade v (m/s): a animação escolhida e a sua cadência acompanham a velocidade */
  fila(gen: (id: number) => Outfit, n: number, x0: number, z0: number, v: number, t0: number, seed: number, esp = 1.7, f: (i: number) => Partial<B2> = () => ({})) {
    const av = Math.abs(v), clip = av < 1.5 ? "Walk_Loop" : av < 3.0 ? "Jog_Fwd_Loop" : "Sprint_Loop";
    for (let i = 0; i < n; i++) { const id = this.fig(seed + i), o = gen(id), x = x0 - Math.sign(v) * i * esp + v * (this.t - t0), rate = av / (velPasso(clip) * escDe(o));
      this.b({ o, id, x, z: z0 + (i % 2) * 0.7 + hash(id) * 0.3, clip, t: (this.t - t0) * rate + hash(id) * 3, loop: true, anda: true, giro: v > 0 ? Math.PI / 2 : -Math.PI / 2, arma: (["spear", "sword", "spear", "mace"] as Arma[])[i % 4], escudo: !!o.shield, ...f(i) }); } }
  s(sp: Sprite, x: number, y: number, z: number, o: Parameters<typeof drawSprite>[6] = {}) { this.A.push({ z, d: (g, c) => drawSprite(g, c, sp, x, y, z, o) }); }
  fx(z: number, d: (g: Ctx2, c: Cam) => void) { this.A.push({ z, d }); }
  frente(d: (g: Ctx2, c: Cam) => void) { this.fr.push(d); }
  /** cavalo 3D com o cavaleiro montado. v = velocidade em x (m/s); a passada do cavalo acompanha a velocidade */
  cavaleiro(o: Outfit, id: number, x: number, z: number, v = 0, cav = 0, ex: Partial<B2> & { vz?: number } = {}) { const t = this.t, sp = Math.hypot(v, ex.vz ?? 0), giro = sp < 0.05 ? (ex.giro ?? 0.35) : Math.atan2(v, -(ex.vz ?? 0)) ;
    const clip = sp > 2.2 ? "Run" : sp > 0.05 ? "Walk" : "Idle", passo = clip === "Run" ? 3.2 : clip === "Walk" ? 0.42 : 1, ta = clip === "Idle" ? t + hash(id) * 5 : (t * sp) / passo + hash(id) * 3;
    this.bichos.push({ tipo: "Horse", id, x, z, giro, clip, t: ta, cor: ["#6a4426", "#2a1e18", "#c8b8a0", "#8a5a30", "#4a4a4a", "#e8e0d4", "#3a2a1a"][((cav % 7) + 7) % 7] });
    const ph = clip === "Run" ? (ta / 0.83) % 1 : 0, bob = clip === "Run" ? Math.abs(Math.sin(ph * Math.PI * 2)) * 0.07 : clip === "Walk" ? Math.abs(Math.sin((ta / 2.67) * Math.PI * 4)) * 0.025 : 0;
    this.b({ ...ex, o, id, x: x - Math.sin(giro) * 0.15, z: z - 0.02 + Math.cos(giro) * 0.1, y: 1.12 + bob, clip: "Driving_Loop", t: t + hash(id) * 4, loop: true, giro, sentado: true, escudo: !!o.shield } as any); }
  /** carga de cavalaria: n cavaleiros vindo em formação a velocidade v */
  carga(gen: (id: number) => Outfit, n: number, x0: number, z0: number, v: number, t0: number, seed: number, esp = 2.4, f: (i: number) => Partial<B2> = () => ({})) {
    for (let i = 0; i < n; i++) { const id = this.fig(seed + i), lin = Math.floor(i / 5), col = i % 5, x = x0 - Math.sign(v) * lin * 3.2 + v * (this.t - t0) + (hash(id) - 0.5) * 0.6;
      this.cavaleiro(gen(id), id, x, z0 + col * esp * 0.55 + lin * 0.3, v, Math.floor(hash(id + 1) * 7), { arma: (["lance", "lance", "sword", "lance", "mace"] as Arma[])[i % 5], expr: "shout", ...f(i) }); } }
  /** guardas/soldados parados: variedade de posturas (cada um a sua), sem gestos repetidos */
  tropa(gen: (id: number) => Outfit, n: number, x0: number, x1: number, z0: number, z1: number, seed: number, f: (i: number) => Partial<B2> = () => ({})) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, (i + 0.5) / n + (hash(seed + i * 7.1) - 0.5) * 0.6 / n), z = lerp(z0, z1, hash(seed + i * 3.7)), id = this.fig(seed + i), o = gen(id), ff = f(i);
      const arma: Arma = (ff.arma as Arma) ?? (["spear", "sword", "spear", "mace", "lance", "sword"] as Arma[])[i % 6], clips = o.shield ? ["Idle_Shield_Loop", "Sword_Idle", "Idle_Loop", "Idle_Shield_Loop"] : ["Idle_Loop", "Idle_FoldArms_Loop", "Sword_Idle", "Idle_Loop"];
      this.b({ o, id, x, z, clip: clips[Math.floor(hash(id * 1.7) * clips.length)], giro: (hash(id * 2.3) - 0.5) * 0.7, expr: "stern", arma: arma === "lance" ? "spear" : arma, escudo: !!o.shield, ...ff }); } }
  /** duelo coreografado: ataques diferentes em sequência, bloqueios, golpes recebidos; no fim um pode cair */
  duelo(a: Outfit, ida: number, b: Outfit, idb: number, x: number, z: number, t0: number, cai: "a" | "b" | null = null, tcai = 99, armaA: Arma = "sword", armaB: Arma = "sword") {
    const ATQ: [string, string | null][] = [["Sword_Regular_A", "Sword_Regular_A_Rec"], ["Sword_Regular_B", "Sword_Regular_B_Rec"], ["Sword_Attack", null], ["Melee_Hook", "Melee_Hook_Rec"], ["Sword_Regular_C", null], ["Shield_OneShot", null]];
    const DEF = ["Sword_Block", "Hit_Chest", "Sword_Block", "Idle_Shield_Break", "Hit_Head", "Sword_Block"];
    const u = this.t - t0, passo = 1.5, k = Math.max(0, Math.floor(u / passo)), lu = u - k * passo, quem = hash(ida * 3 + k * 1.7) < 0.5 ? "a" : "b", atq = ATQ[Math.floor(hash(ida + k * 5.3) * ATQ.length)], df = DEF[Math.floor(hash(idb + k * 2.9) * DEF.length)];
    const estado = (eu: "a" | "b"): Partial<B2> => { const morre = cai === eu && this.t > tcai; if (morre) { const m = this.t - tcai; return { clip: m < 0.8 ? "Hit_Knockback" : "Death01", t: m < 0.8 ? m : Math.min(2.37, m - 0.8), loop: false, deitado: m > 2.0 ? 1 : 0, expr: "pained" }; }
      if (u < 0) return { clip: "Sword_Idle", expr: "stern" };
      if (quem === eu) { const d1 = duracao(atq[0]); if (lu < d1) return { clip: atq[0], t: lu, loop: false, expr: "shout", clip2: "Sword_Idle", t2: this.t, k2: clamp(1 - lu / 0.15) };
        if (atq[1] && lu < d1 + duracao(atq[1])) return { clip: atq[1], t: lu - d1, loop: false, expr: "stern" }; return { clip: "Sword_Idle", expr: "stern", clip2: atq[1] ?? atq[0], t2: 99, k2: clamp(1 - (lu - d1 - (atq[1] ? duracao(atq[1]) : 0)) / 0.3) }; }
      const atr = 0.18, dd = duracao(df); if (lu < atr) return { clip: "Sword_Idle", expr: "stern" }; if (lu - atr < dd) return { clip: df, t: lu - atr, loop: false, expr: df.startsWith("Hit") ? "pained" : "stern", clip2: "Sword_Idle", t2: this.t, k2: clamp(1 - (lu - atr) / 0.15) };
      return { clip: "Sword_Idle", expr: "stern", clip2: df, t2: 99, k2: clamp(1 - (lu - atr - dd) / 0.3) }; };
    this.b({ o: a, id: ida, x: x - 0.78, z, giro: Math.PI / 2, arma: armaA, escudo: !!a.shield, clip: "Sword_Idle", ...estado("a") } as B2);
    this.b({ o: b, id: idb, x: x + 0.78, z: z + 0.05, giro: -Math.PI / 2, arma: armaB, escudo: !!b.shield, clip: "Sword_Idle", ...estado("b") } as B2); }
  /** batalha: vários duelos (cruzados x aiúbidas) espalhados */
  batalha(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, t0 = 0, kCai = 0.3, ganha: "a" | "b" | null = null) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, (i + 0.5) / n) + (hash(seed + i) - 0.5) * 1.2, z = lerp(z0, z1, hash(seed + i * 5.3)), a = this.fig(seed + i * 2), tpl = hash(a + 9) < 0.35;
      const cai = hash(a + 3) < kCai ? (ganha === "a" ? "b" : ganha === "b" ? "a" : hash(a + 4) < 0.5 ? "a" : "b") : null;
      this.duelo(tpl ? francoGen(a) : francoGen(a + 7), a, spoletoGen(a + 1), a + 1, x, z, t0 + hash(a) * 1.5, cai, t0 + 1.5 + hash(a + 5) * 3, (["sword", "mace", "sword"] as Arma[])[i % 3], (["sword", "spear", "mace"] as Arma[])[i % 3]); } }
  /** arqueiros: puxam e soltam; a flecha voa em arco com rastro até o alvo */
  arqueiros(gen: (id: number) => Outfit, n: number, x0: number, x1: number, z: number, alvo: [number, number], seed: number, dir = 1) {
    for (let i = 0; i < n; i++) { const id = this.fig(seed + i), o = gen(id), x = lerp(x0, x1, (i + 0.5) / n), per = 2.2 + hash(id) * 0.6, ph = ((this.t + hash(id) * per) % per) / per;
      const arco = ph < 0.7 ? smooth(ph / 0.7) : 0; this.b({ o: { ...o, shield: undefined }, id, x, z: z + (i % 2) * 0.6, clip: "Pistol_Aim_Neutral", giro: dir * Math.PI / 2 - dir * 0.25, armaE: "bow", arco, expr: "stern" });
      const solta = this.t - (ph - 0.7) * per; if (ph >= 0.7) this.flechaVoo(x + dir * 0.6, 1.45, z + (i % 2) * 0.6, alvo[0] + (hash(id + 2) - 0.5) * 3, alvo[1] + (hash(id + 3) - 0.5) * 2, solta, 1.1); } }
  flechaVoo(x0: number, y0: number, z0: number, x1: number, z1: number, tSolta: number, dur = 1.0) { const k = (this.t - tSolta) / dur; if (k < 0 || k > 1.05) return; const h = 3.2;
    const pos = (u: number): [number, number, number] => [lerp(x0, x1, u), lerp(y0, 0.2, u) + h * 4 * u * (1 - u), lerp(z0, z1, u)];
    this.fx(lerp(z0, z1, clamp(k)), (g, c) => { const pts = Array.from({ length: 10 }, (_, i) => P(c, ...pos(clamp(k - 0.12 + (i / 9) * 0.12))));
      g.strokeStyle = "rgba(240,232,210,0.5)"; g.lineWidth = 2; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke();
      const [a, b2] = [pts[8], pts[9]], an = Math.atan2(b2[1] - a[1], b2[0] - a[0]), s = b2[2]; g.save(); g.translate(b2[0], b2[1]); g.rotate(an); g.strokeStyle = "#3a2414"; g.lineWidth = Math.max(1.5, 0.025 * s); g.beginPath(); g.moveTo(-0.7 * s, 0); g.lineTo(0, 0); g.stroke();
      g.fillStyle = "#9aa2ac"; g.beginPath(); g.moveTo(0.07 * s, 0); g.lineTo(-0.03 * s, -0.035 * s); g.lineTo(-0.03 * s, 0.035 * s); g.fill(); g.restore(); }); }
  /** captura: o saqueador anda puxando o prisioneiro amarrado por uma corda */
  captura(v: Outfit, idv: number, p: Outfit, idp: number, x0: number, x1: number, z: number, t0: number) { const clip = "Walk_Loop", vel = velPasso(clip) * escDe(v), L = Math.abs(x1 - x0), u = this.t - t0, k = clamp(u / (L / vel)), x = lerp(x0, x1, k), d = Math.sign(x1 - x0), gi = d * Math.PI / 2, anda = k > 0 && k < 1;
    this.b({ o: p, id: idp, x: x - d * 1.6, z: z + 0.15, clip: anda ? "Walk_Formal_Loop" : "Idle_No_Loop", t: anda ? u * (vel / velPasso("Walk_Formal_Loop")) : undefined, anda, giro: gi, expr: "fear" });
    this.b({ o: v, id: idv, x, z, clip: anda ? clip : "Idle_Loop", t: anda ? u : undefined, anda, giro: gi, expr: "grin", arma: "rope", corda: [x - d * 1.45, 1.2, z + 0.15] }); }
  /** multidão parada com reações variadas (cada um a sua) */
  povo(gen: (id: number) => Outfit, n: number, x0: number, x1: number, z0: number, z1: number, seed: number, f: (i: number) => Partial<B2> = () => ({})) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 7.1)), z = lerp(z0, z1, hash(seed + i * 3.7)), id = this.fig(seed + i), ff = f(i);
      const clips = ["Idle_Loop", "Idle_Talking_Loop", "Idle_FoldArms_Loop", "Idle_Loop", "Idle_Talking_Loop"]; this.b({ o: gen(id), id, x, z, clip: clips[Math.floor(hash(id * 1.3) * clips.length)], giro: (hash(id * 4.1) - 0.5) * 0.9, ...ff }); } }
}
// ---------------- o mapa: a Europa e a Itália de 880–904 num velino escuro, tinta dourada e tinta de sangue ----------------
// (estilo novo do canal para este vídeo: fundo quase negro, regiões em tons de vinho e ocre, rotas em tinta vermelha que escorre,
//  cidades como selos de cera com chama de vela, montanhas desenhadas a pena, luz de vela tremendo por cima)
type LL = [number, number];
const TERRA: LL[] = [[-7, 56], [-7, 43.6], [-1.8, 43.4], [-1.2, 46.2], [-2.2, 47.2], [-4.7, 48.4], [-1.6, 48.7], [-1.6, 49.6], [1.5, 50.1], [2.5, 51.1], [4.0, 51.9], [5.0, 53.2], [7.0, 53.5], [8.6, 53.9], [8.9, 56], [34, 56], [34, 46.6],
  [30.7, 46.5], [29.6, 45.2], [28.6, 44.2], [27.9, 43.2], [28.0, 42.0], [29.0, 41.1], [27.5, 40.9], [26.5, 40.4], [26.0, 40.8], [24.4, 40.9], [23.8, 40.4], [22.9, 40.6], [22.7, 40.0], [23.0, 39.0], [24.0, 38.2], [23.4, 38.0], [22.8, 37.6], [23.2, 36.5], [22.4, 36.5], [21.6, 37.4],
  [21.1, 38.3], [20.7, 38.8], [20.2, 39.6], [19.4, 40.4], [19.5, 41.0], [19.4, 41.8], [18.6, 42.4], [17.6, 43.0], [16.4, 43.5], [15.2, 44.3], [14.4, 45.3], [13.6, 45.1], [13.7, 45.7], [12.5, 45.4], [12.3, 44.8], [12.6, 44.0], [13.6, 43.5], [13.9, 42.8], [14.7, 42.1],
  [16.2, 41.9], [15.9, 41.5], [17.0, 41.1], [18.0, 40.6], [18.5, 40.1], [18.0, 39.9], [17.2, 40.4], [16.6, 39.7], [17.1, 39.0], [16.6, 38.4], [16.1, 38.0], [15.6, 38.2], [15.8, 39.0], [15.6, 40.0], [14.9, 40.2], [14.0, 40.8], [13.0, 41.25], [12.2, 41.8], [11.1, 42.4],
  [10.5, 42.9], [10.2, 43.9], [8.9, 44.4], [7.5, 43.8], [6.0, 43.1], [4.7, 43.4], [3.1, 43.0], [3.2, 41.9], [0.9, 41.0], [-0.3, 39.5], [0.2, 38.7], [-2.0, 36.7], [-5.6, 36.0], [-7, 36.5]];
const ILHAS: LL[][] = [[[12.4, 37.8], [13.3, 38.2], [15.6, 38.3], [15.1, 37.0], [14.3, 37.0], [12.6, 37.6]], [[8.4, 39.0], [9.6, 39.1], [9.8, 40.9], [9.2, 41.3], [8.2, 40.9], [8.4, 39.9]], [[8.6, 41.4], [9.4, 41.4], [9.5, 42.9], [9.3, 43.0], [8.6, 42.3]],
  [[-5.7, 50.0], [1.4, 51.1], [1.8, 52.6], [0.3, 53.6], [-3, 53.6], [-5.3, 51.7]], [[23.5, 35.3], [26.3, 35.1], [25.8, 35.4], [24.0, 35.6]]];
const REINOS: Record<string, { pol: LL[]; cor: string; nome: string; rot: LL }> = {
  papal: { pol: [[10.9, 42.4], [11.8, 43.1], [12.3, 44.3], [12.6, 44.6], [13.6, 43.6], [13.2, 42.9], [12.4, 42.6], [12.8, 42.2], [13.4, 41.4], [12.2, 41.7]], cor: "#c9a24a", nome: "PAPAL LANDS", rot: [11.95, 42.35] },
  spoleto: { pol: [[12.4, 42.6], [13.2, 42.9], [13.6, 43.6], [14.4, 42.3], [14.0, 41.6], [13.4, 41.4], [12.8, 42.2]], cor: "#a81e22", nome: "SPOLETO", rot: [13.55, 42.5] },
  italia: { pol: [[7.0, 43.7], [6.9, 46.5], [10.5, 46.8], [13.7, 46.5], [13.6, 45.7], [12.4, 45.3], [12.3, 44.3], [11.8, 43.1], [10.9, 42.4], [10.4, 43.4], [8.9, 44.4], [7.6, 43.8]], cor: "#7a6a9a", nome: "KINGDOM OF ITALY", rot: [9.9, 45.3] },
  benevento: { pol: [[14.0, 41.6], [14.4, 42.3], [16.2, 41.9], [17.0, 41.1], [16.2, 40.4], [15.6, 40.0], [14.9, 40.2], [14.0, 40.8], [13.4, 41.4]], cor: "#6a8a5a", nome: "BENEVENTO", rot: [15.1, 41.1] },
  bizancio: { pol: [[15.6, 40.0], [16.2, 40.4], [17.0, 41.1], [18.5, 40.1], [17.1, 39.0], [16.6, 38.4], [15.6, 38.2], [12.4, 37.8], [12.6, 37.6], [14.3, 37.0], [15.1, 37.0], [15.6, 38.3]], cor: "#5a7a8a", nome: "BYZANTINES", rot: [16.6, 39.4] },
  bizancio2: { pol: [[19.5, 41.0], [21, 41.0], [23.5, 41.2], [26.0, 41.5], [28, 42], [29, 41.1], [26, 40.8], [24.4, 40.9], [22.9, 40.6], [22.7, 40.0], [23.0, 39.0], [24.0, 38.2], [23.4, 38.0], [22.8, 37.6], [23.2, 36.5], [22.4, 36.5], [21.6, 37.4], [21.1, 38.3], [20.7, 38.8], [20.2, 39.6], [19.4, 40.4]], cor: "#5a7a8a", nome: "BYZANTIUM", rot: [22.0, 39.2] },
  leste: { pol: [[6, 47.3], [6, 54], [16.5, 54], [17, 48.2], [16.2, 46.4], [13.7, 46.5], [10.5, 46.8], [6.9, 46.5]], cor: "#3a5a8a", nome: "EAST FRANCIA", rot: [11.0, 50.2] },
  oeste: { pol: [[-4.7, 48.4], [-2.2, 47.2], [-1.2, 46.2], [-1.8, 43.4], [3.1, 43.0], [4.7, 43.4], [6.0, 43.1], [7.5, 43.8], [7.0, 43.7], [6.9, 46.5], [6, 47.3], [6, 51.5], [2.5, 51.1], [1.5, 50.1], [-1.6, 49.6], [-1.6, 48.7]], cor: "#8a6a3a", nome: "WEST FRANCIA", rot: [2.2, 47.0] },
  bulgaria: { pol: [[19.6, 42.6], [21, 45.6], [23, 46.8], [29.6, 45.2], [28.6, 44.2], [27.9, 43.2], [28, 42], [26.0, 41.5], [23.5, 41.2], [21, 41.0], [20.2, 41.7]], cor: "#4a7a4a", nome: "BULGARIA", rot: [24.6, 43.6] },
};
const CIDADES: Record<string, LL> = { rome: [12.48, 41.9], porto: [12.25, 41.78], spoleto: [12.73, 42.73], pliska: [26.9, 43.38], regensburg: [12.1, 49.0], carinthia: [14.3, 46.6], pavia: [9.16, 45.19], constantinople: [28.97, 41.0], aachen: [6.08, 50.78], ravenna: [12.2, 44.4], benevento: [14.78, 41.13], camerino: [13.07, 43.14] };
const MONTES: LL[][] = [[[6.9, 45.2], [7.6, 45.9], [8.8, 46.3], [10.2, 46.4], [11.8, 46.6], [13.2, 46.6], [14.6, 46.7], [16, 47.2]], [[8.6, 44.5], [10.0, 44.2], [11.4, 43.8], [12.4, 43.4], [13.1, 42.7], [13.9, 42.0], [14.8, 41.3], [15.6, 40.6], [16.0, 39.8], [16.2, 39.1]], [[19.0, 44.0], [20.5, 43.0], [22.5, 42.6], [24.5, 42.7], [26.0, 42.8]]];
type EstadoMapa = { cx: number; cy: number; zoom: number; reinos?: Record<string, { cor?: string; a?: number; brilho?: number; vk?: number }>; rotulos?: number; setas?: { de: LL; para: LL; t0: number; dur: number; cor?: string; curva?: number }[];
  cidades?: { n: string; t0: number; fogo?: number; rotulo?: string; sangue?: number }[]; titulo?: string; tt?: number; danelaw?: number; barcos?: { de: LL; para: LL; t0: number; dur: number; cor?: string; n?: number }[] };
let VEL: HTMLCanvasElement | null = null;
const velino = () => { if (VEL) return VEL; const c = document.createElement("canvas"); c.width = VW; c.height = VH; const g = c.getContext("2d")!; const gr = g.createRadialGradient(VW / 2, VH / 2, 80, VW / 2, VH / 2, VW * 0.72);
  gr.addColorStop(0, "#3a2c1e"); gr.addColorStop(0.65, "#261a10"); gr.addColorStop(1, "#0e0806"); g.fillStyle = gr; g.fillRect(0, 0, VW, VH); const r = rng(897);
  for (let i = 0; i < 12000; i++) { g.fillStyle = `rgba(${120 + r() * 80},${90 + r() * 50},${50 + r() * 30},${r() * 0.05})`; g.fillRect(r() * VW, r() * VH, 1 + r() * 5, 1 + r() * 5); }
  for (let i = 0; i < 30; i++) { const x = r() * VW, y = r() * VH, rr = 40 + r() * 160; const s = g.createRadialGradient(x, y, 0, x, y, rr); s.addColorStop(0, "rgba(10,4,2,0.22)"); s.addColorStop(1, "rgba(10,4,2,0)"); g.fillStyle = s; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  g.strokeStyle = "rgba(201,162,74,0.35)"; g.lineWidth = 3; g.strokeRect(34, 34, VW - 68, VH - 68); g.lineWidth = 1; g.strokeRect(46, 46, VW - 92, VH - 92); VEL = c; return c; };
const proj = (e: EstadoMapa) => { const k = 118 * e.zoom, cl = Math.cos((43 * Math.PI) / 180); return (p: LL): [number, number] => [VW / 2 + (p[0] - e.cx) * cl * k, VH / 2 - (p[1] - e.cy) * k]; };
const caminho = (g: Ctx2, pts: [number, number][]) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); };
const rotulo = (g: Ctx2, txt: string, x: number, y: number, tam: number, cor0 = "#ead6a0", a = 1) => { g.save(); g.globalAlpha = a; g.font = `bold ${tam}px "DejaVu Serif", serif`; g.textAlign = "center"; g.textBaseline = "middle"; (g as any).letterSpacing = `${tam * 0.18}px`;
  g.lineWidth = tam * 0.22; g.strokeStyle = "rgba(14,8,4,0.85)"; g.strokeText(txt, x, y); g.fillStyle = cor0; g.fillText(txt, x, y); g.restore(); };
const drawMapa = (g: Ctx2, t: number, e: EstadoMapa) => {
  const pr = proj(e), T0 = TERRA.map(pr), IL = ILHAS.map((p) => p.map(pr));
  g.drawImage(velino(), 0, 0);
  // mar: escuro, quase negro-azulado, com hachuras de pena
  g.save(); g.fillStyle = "rgba(8,14,22,0.72)"; g.fillRect(0, 0, VW, VH); g.restore();
  g.save(); g.strokeStyle = "rgba(150,170,190,0.07)"; g.lineWidth = 1.2; for (let y = 10; y < VH; y += 18) { g.beginPath(); for (let x = 0; x <= VW; x += 14) { const yy = y + Math.sin(x * 0.025 + y * 0.3 + t * 0.4) * 3; x ? g.lineTo(x, yy) : g.moveTo(x, yy); } g.stroke(); } g.restore();
  // terra
  const terra = () => { caminho(g, T0); IL.forEach((p) => { p.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); }); };
  g.save(); terra(); g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 30; g.fillStyle = "#a08460"; g.fill("evenodd"); g.restore();
  g.save(); terra(); g.clip("evenodd"); const r = rng(43); for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${150 + r() * 60},${110 + r() * 40},${60 + r() * 30},${r() * 0.12})`; g.fillRect(r() * VW, r() * VH, 2 + r() * 5, 2 + r() * 5); }
    for (const [k, R] of Object.entries(REINOS)) { const st = e.reinos?.[k]; const a = st?.a ?? 0.22, br = st?.brilho ?? 0; caminho(g, R.pol.map(pr)); g.fillStyle = st?.cor ?? R.cor; g.globalAlpha = Math.min(0.85, a + br * 0.45 * (0.85 + 0.15 * Math.sin(t * 3))); g.fill(); g.globalAlpha = 1;
      if (st?.vk) { g.save(); caminho(g, R.pol.map(pr)); g.clip(); g.strokeStyle = `rgba(10,2,2,${0.55 * st.vk})`; g.lineWidth = 3; for (let x = -VH; x < VW; x += 12) { g.beginPath(); g.moveTo(x + (t * 20) % 12, 0); g.lineTo(x + VH + (t * 20) % 12, VH); g.stroke(); } g.restore(); }
      if (br > 0) { g.save(); caminho(g, R.pol.map(pr)); g.strokeStyle = `rgba(255,210,120,${0.7 * br})`; g.lineWidth = 4; g.shadowColor = "rgba(255,190,90,0.9)"; g.shadowBlur = 24; g.stroke(); g.restore(); } }
    // montanhas a pena
    g.strokeStyle = "rgba(30,18,10,0.7)"; g.fillStyle = "rgba(200,170,110,0.25)"; g.lineWidth = 1.6; for (const m of MONTES) for (let i = 0; i < m.length - 1; i++) for (let k = 0; k < 4; k++) { const u = k / 4, p = pr([m[i][0] + (m[i + 1][0] - m[i][0]) * u, m[i][1] + (m[i + 1][1] - m[i][1]) * u]), s = 9 * e.zoom;
      g.beginPath(); g.moveTo(p[0] - s, p[1] + s * 0.5); g.lineTo(p[0], p[1] - s * 0.8); g.lineTo(p[0] + s, p[1] + s * 0.5); g.fill(); g.stroke(); }
  g.restore();
  // costa em tinta dourada
  g.save(); terra(); g.strokeStyle = "rgba(201,162,74,0.85)"; g.lineWidth = 2.4; g.shadowColor = "rgba(255,200,100,0.5)"; g.shadowBlur = 8; g.stroke(); g.restore();
  g.save(); terra(); g.strokeStyle = "rgba(201,162,74,0.18)"; g.lineWidth = 12; g.stroke(); g.restore();
  // rótulos dos reinos
  if (e.rotulos ?? 1) for (const [k, R] of Object.entries(REINOS)) { const [x, y] = pr(R.rot); if (x < 60 || x > VW - 60 || y < 60 || y > VH - 60) continue; const br = e.reinos?.[k]?.brilho ?? 0; rotulo(g, R.nome, x, y, Math.max(15, 21 * Math.sqrt(e.zoom)), br > 0 ? "#fff0c8" : "#d8c090", (e.rotulos ?? 1) * (0.75 + br * 0.25)); }
  // rotas em tinta vermelha que escorre
  for (const s of e.setas ?? []) { const k = clamp((t - s.t0) / s.dur); if (k <= 0) continue; const a = pr(s.de), b = pr(s.para), cv = s.curva ?? 0.18, mx = (a[0] + b[0]) / 2 - (b[1] - a[1]) * cv, my = (a[1] + b[1]) / 2 + (b[0] - a[0]) * cv;
    const P2 = (u: number): [number, number] => [(1 - u) * (1 - u) * a[0] + 2 * (1 - u) * u * mx + u * u * b[0], (1 - u) * (1 - u) * a[1] + 2 * (1 - u) * u * my + u * u * b[1]], cor0 = s.cor ?? "#b01818";
    g.save(); g.strokeStyle = cor0; g.lineWidth = 7; g.lineCap = "round"; g.shadowColor = "rgba(0,0,0,0.7)"; g.shadowBlur = 6; g.beginPath(); for (let i = 0; i <= 60; i++) { const p = P2((i / 60) * k); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke();
    for (let i = 1; i < 8; i++) { const u = (i / 8) * k, p = P2(u), dr = 6 + 14 * hash(i + s.t0) * clamp((t - s.t0 - s.dur * u) / 2); g.fillStyle = cor0; g.beginPath(); g.ellipse(p[0] + 2, p[1] + dr / 2, 2.2, dr / 2 + 2, 0, 0, 7); g.fill(); }
    const p = P2(k), q = P2(Math.max(0, k - 0.03)), an = Math.atan2(p[1] - q[1], p[0] - q[0]); g.translate(p[0], p[1]); g.rotate(an); g.fillStyle = cor0; g.beginPath(); g.moveTo(16, 0); g.lineTo(-10, -12); g.lineTo(-10, 12); g.closePath(); g.fill(); g.restore(); }
  // cidades: selo de cera com uma chama
  for (const c of e.cidades ?? []) { const k = clamp((t - c.t0) / 0.5); if (k <= 0) continue; const [x, y] = pr(CIDADES[c.n]);
    if (c.sangue !== undefined && t > c.sangue) { const kk = clamp((t - c.sangue) / 2.5); g.save(); g.fillStyle = "rgba(120,8,8,0.55)"; for (let i = 0; i < 9; i++) { const an = hash(i * 7.7) * 6.28, d = (20 + 50 * hash(i * 3.1)) * kk; g.beginPath(); g.arc(x + Math.cos(an) * d * 0.6, y + Math.sin(an) * d * 0.6, (10 + 26 * hash(i)) * kk, 0, 7); g.fill(); } g.restore(); }
    glow(g, x, y - 4, 46 * k, "rgba(255,180,80,0.9)", 0.5 * k * (0.8 + 0.2 * Math.sin(t * 9 + x)));
    g.save(); g.fillStyle = "#7a1010"; g.strokeStyle = "#2a0606"; g.lineWidth = 2; g.beginPath(); for (let i = 0; i < 14; i++) { const an = (i / 14) * 6.28, rr = (i % 2 ? 11 : 13) * k; g.lineTo(x + Math.cos(an) * rr, y + Math.sin(an) * rr); } g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#c9a24a"; g.beginPath(); g.arc(x, y, 4.5 * k, 0, 7); g.fill(); g.restore();
    if (c.fogo !== undefined && t > c.fogo) { g.save(); g.globalCompositeOperation = "lighter"; for (let i = 0; i < 6; i++) { const ph = (t * 1.3 + i / 6) % 1; g.fillStyle = `rgba(255,${120 + i * 15},40,${0.6 * (1 - ph)})`; g.beginPath(); g.arc(x + Math.sin(i * 2 + t * 4) * 6, y - 10 - ph * 34, 7 * (1 - ph) + 2, 0, 7); g.fill(); } g.restore(); }
    rotulo(g, (c.rotulo ?? c.n).toUpperCase(), x, y + 30, 22, "#f4e6c4", k); }
  // título num cartucho
  if (e.titulo) { const k = clamp(((e.tt !== undefined ? t - e.tt : 9)) / 0.6); g.save(); g.globalAlpha = k; g.fillStyle = "rgba(14,8,4,0.78)"; g.fillRect(VW / 2 - 420, 70, 840, 92); g.strokeStyle = "#c9a24a"; g.lineWidth = 2; g.strokeRect(VW / 2 - 420, 70, 840, 92); g.strokeRect(VW / 2 - 410, 80, 820, 72); g.restore(); rotulo(g, e.titulo, VW / 2, 116, 40, "#f0d89a", k); }
  // luz de vela tremendo e vinheta
  const fl = 0.85 + 0.1 * Math.sin(t * 7.3) + 0.05 * Math.sin(t * 13.1); glow(g, VW * 0.32, VH * 0.3, VW * 0.6, "rgba(255,170,80,0.5)", 0.16 * fl);
  const vg = g.createRadialGradient(VW / 2, VH / 2, VH * 0.35, VW / 2, VH / 2, VW * 0.62); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.75)"); g.fillStyle = vg; g.fillRect(0, 0, VW, VH);
};

// ---------------- planos ----------------
type Enq = "geral" | "medio" | "close" | "rosto" | "alto" | "baixo" | "pes" | "multi" | "drone";
const ENQ: Record<Enq, [number, number, number, number]> = { geral: [10, 2.3, 46, -40], medio: [5.2, 1.55, 38, 0], close: [3.4, 1.5, 34, 0], rosto: [3.6, 1.5, 30, 0], alto: [15, 8, 48, -280], baixo: [4.6, 0.65, 44, 170], pes: [2.3, 0.4, 30, -280], multi: [12, 4.4, 48, -150], drone: [26, 14, 50, -330] };
type Mov = "in" | "out" | "esq" | "dir" | "sobe" | "desce" | "fixo" | "voa";
type Plano = { f: number; w?: string; set: string | null; x: number; z: number; e: Enq; m: Mov; k?: string; a: (A: Sc, t: number, lt: number) => void; hum?: [string, number]; wx?: ["rain" | "snow" | "ash" | "dust", number, number]; fade?: number; d?: number; cy?: number; fov?: number; zs?: number; sub?: number; hits?: number[];
  mapa?: (t: number, lt: number) => EstadoMapa; faixa?: number; tr?: "corte" | "fade" | "flash" | "whip" | "passado" | "escuro"; flash?: boolean; sepia?: boolean; t0?: number; t1?: number; cam?: (u: number, lt: number) => Cam; placa?: CamM; at?: number };
const P_ = (f: number, set: string | null, x: number, z: number, e: Enq, m: Mov, a: Plano["a"], o: Partial<Plano> = {}): Plano => ({ f, set, x, z, e, m, a, ...o });
/** mapa: plano sem cenário 3D */
const M_ = (f: number, mapa: Plano["mapa"], a: Plano["a"] = () => {}, o: Partial<Plano> = {}): Plano => ({ f, set: null, x: 0, z: 10, e: "medio", m: "fixo", a, mapa, fade: 0.3, ...o });
/** id único de cenário: tipo + semente nova a cada chamada + luz */
const SEM: Record<string, number> = {}; const USADOS = new Set<string>();
const S = (tipo: string, luz: string) => { SEM[tipo] = (SEM[tipo] ?? 0) + 1; const id = `${tipo}.${SEM[tipo] * 3 + tipo.length}@${luz}`; if (USADOS.has(id)) throw new Error("cenário repetido " + id); USADOS.add(id); return id; };
const camDe = (p: Plano, t0: number, t1: number): ((u: number, lt: number) => Cam) => {
  const [d0, y0, fov0, sh0] = ENQ[p.e], d = p.d ?? d0, y = (p.cy ?? y0) + (p.sub ?? 0), fov = p.fov ?? fov0;
  const V = (dd: number, dx = 0, dy = 0, df = 0) => [p.x + dx, y + dy, p.z - dd, fov + df, sh0];
  const [a, b] = p.m === "in" ? [V(d * 1.18), V(d * 0.88, 0, -0.04, -2)] : p.m === "out" ? [V(d * 0.86, 0, 0, -2), V(d * 1.16, 0, 0.1)] : p.m === "esq" ? [V(d, 0.16 * d), V(d * 0.97, -0.14 * d)] : p.m === "dir" ? [V(d, -0.16 * d), V(d * 0.97, 0.14 * d)]
    : p.m === "sobe" ? [V(d, 0, -0.35), V(d * 1.05, 0, 0.6)] : p.m === "desce" ? [V(d * 1.05, 0, 0.7), V(d * 0.95, 0, -0.2)] : p.m === "voa" ? [V(d * 1.2, -0.12 * d, 0.05 * d), V(d * 0.88, 0.1 * d, -0.02 * d)] : [V(d * 1.02), V(d * 0.98, 0.15)];
  const tk = p.k ? W(p.f, p.k) : t0 + (t1 - t0) * 0.3;
  const c = dinT(t0, a, [[Math.max(t0 + 0.1, tk), b]]);
  return p.hits?.length ? soco(c, p.hits.map((h) => [h - t0, 0.12] as [number, number])) : c;
};
// ---------------- textos e efeitos ----------------
const legenda = (A: Sc, txt: string, t0: number, dur = 3) => A.frente((g) => caption(g, txt, A.t - t0, dur));
const titulo = (A: Sc, txt: string, t0: number, dur = 2.2, y = VH * 0.2, size = 104, sub?: string) => A.frente((g) => bigText(g, txt, A.t - t0, dur, y, size, "#f4ead6", sub));
const carimbo = (A: Sc, txt: string, t0: number, x = VW * 0.7, y = VH * 0.25, rot = -0.12, size = 100, cor0 = "#c42a22") => A.frente((g) => stamp(g, txt, A.t - t0, x, y, rot, size, cor0));
const raio = (A: Sc, t: number, freq = 1.3) => A.frente((g) => { if ((t * freq) % 1 < 0.05) { g.fillStyle = "rgba(230,235,255,0.6)"; g.fillRect(0, 0, VW, VH); } });
const escurece = (A: Sc, k: number, c0 = "10,8,20") => A.frente((g) => { g.fillStyle = `rgba(${c0},${k})`; g.fillRect(0, 0, VW, VH); });
const sepia = (A: Sc) => A.frente((g) => { tint(g, "#c8a070", 0.38, "color"); g.fillStyle = "rgba(60,40,20,0.12)"; g.fillRect(0, 0, VW, VH); });
/** brasas subindo pela tela */
const brasas = (A: Sc, n = 60, a = 0.9) => A.frente((g) => { const t = A.t; g.save(); g.globalCompositeOperation = "lighter"; for (let i = 0; i < n; i++) { const ph = (t * (0.08 + hash(i) * 0.12) + hash(i + 7)) % 1, x = hash(i * 3) * VW + Math.sin(t * 1.3 + i) * 40, y = VH * (1.05 - ph * 1.2), r = 2 + hash(i * 5) * 4;
  g.fillStyle = `rgba(255,${140 + hash(i) * 90 | 0},60,${a * Math.sin(ph * Math.PI)})`; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } g.restore(); });
/** incêndio em (x, z): fogo + coluna de fumaça */
const incendio = (A: Sc, x: number, y: number, z: number, tam = 2, seed = 1) => { A.fx(z + 0.05, (g, c) => smokeCol(g, c, A.t, x, y + tam, z, { h: 14 * tam / 2, w: 1.6 * tam / 2, seed, col: [36, 30, 30], a: 0.75 })); A.fx(z, (g, c) => fire(g, c, A.t, x, y, z, tam, seed)); };
const fumaca = (A: Sc, x: number, y: number, z: number, tam = 1, seed = 1, cor0: [number, number, number] = [90, 86, 84]) => A.fx(z + 0.05, (g, c) => smokeCol(g, c, A.t, x, y, z, { h: 10 * tam, w: 1.4 * tam, seed, col: cor0, a: 0.5 }));
const fogo = (A: Sc, x: number, y: number, z: number, tam = 0.6, seed = 1) => A.fx(z, (g, c) => fire(g, c, A.t, x, y, z, tam, seed));
const luzRaios = (A: Sc, x: number, y: number, z: number, ang = Math.PI / 2 + 0.2, a = 0.3) => A.fx(z, (g, c) => { for (let i = 0; i < 4; i++) beam(g, c, x + i * 0.6 - 0.9, y, z, ang + (i - 1.5) * 0.06, 9, 0.9 + hash(i) * 0.6, a * (0.6 + 0.4 * Math.sin(A.t * 0.8 + i))); });
const neblinaBaixa = (A: Sc, a = 0.35, c0 = "220,224,230") => A.frente((g) => { const gr = g.createLinearGradient(0, VH * 0.45, 0, VH); gr.addColorStop(0, `rgba(${c0},0)`); gr.addColorStop(1, `rgba(${c0},${a})`); g.fillStyle = gr; g.fillRect(0, 0, VW, VH);
  g.save(); g.globalAlpha = a * 0.6; for (let i = 0; i < 6; i++) { const x = ((A.t * 18 * (0.5 + hash(i)) + hash(i) * VW) % (VW + 800)) - 400; glow(g, x, VH * (0.72 + hash(i + 3) * 0.2), 380, `rgba(${c0},0.8)`, 0.5, "source-over"); } g.restore(); });
const flecha = (A: Sc, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, t0: number, dur = 0.5) => { const k = clamp((A.t - t0) / dur); if (k <= 0) return; const x = lerp(x0, x1, k), y = lerp(y0, y1, k) + Math.sin(k * Math.PI) * 0.8, z = lerp(z0, z1, k);
  A.fx(z, (g, c) => { const [sx, sy, s] = P(c, x, y, z), [sx2, sy2] = P(c, x - (x1 - x0) * 0.04, y - 0.05, z - (z1 - z0) * 0.04); g.save(); g.translate(sx, sy); g.rotate(Math.atan2(sy - sy2, sx - sx2)); g.strokeStyle = "#5a3a1a"; g.lineWidth = Math.max(1.5, 0.03 * s); g.beginPath(); g.moveTo(-0.6 * s, 0); g.lineTo(0, 0); g.stroke();
    g.fillStyle = "#9aa2ac"; g.beginPath(); g.moveTo(0.08 * s, 0); g.lineTo(-0.04 * s, -0.04 * s); g.lineTo(-0.04 * s, 0.04 * s); g.fill(); g.restore(); }); };
/** chuva de flechas cruzando o céu */
const saraivada = (A: Sc, n: number, seed: number, dir = 1) => A.frente((g) => { const t = A.t; g.save(); g.strokeStyle = "rgba(30,20,14,0.85)"; g.lineWidth = 2.5; for (let i = 0; i < n; i++) { const ph = (t * 0.6 + hash(seed + i)) % 1, x = dir > 0 ? -200 + ph * (VW + 400) : VW + 200 - ph * (VW + 400), y = VH * (0.1 + hash(seed + i * 3) * 0.3) + Math.sin(ph * Math.PI) * -120 + ph * 160;
  g.beginPath(); g.moveTo(x, y); g.lineTo(x - dir * 46, y - 10 + ph * 18); g.stroke(); } g.restore(); });
const poeira = (A: Sc, z: number, x0: number, x1: number, a = 0.4) => A.fx(z, (g, c) => { for (let i = 0; i < 10; i++) { const ph = (A.t * 0.4 + hash(i)) % 1, x = lerp(x0, x1, hash(i * 3)), [sx, sy, s] = P(c, x, 0.2 + ph * 1.5, z); puff(g, sx, sy, (0.6 + ph * 1.4) * s, [170, 150, 120], a * (1 - ph)); } });
const cartela = (A: Sc, txt: string, sub: string, t0: number, dur = 3.4) => A.frente((g) => { const k = A.t - t0; if (k < 0 || k > dur) return; const a = clamp(k / 0.4) * clamp((dur - k) / 0.5); g.save(); g.globalAlpha = a * 0.55; g.fillStyle = "#120a06"; g.fillRect(0, VH * 0.36, VW, VH * 0.3); g.restore();
  bigText(g, txt, k, dur, VH * 0.47, 96, "#f4e0b0", sub); g.save(); g.globalAlpha = a; g.strokeStyle = "#c9a24a"; g.lineWidth = 3; const w = 520 * easeOut(k / 0.8); g.beginPath(); g.moveTo(VW / 2 - w, VH * 0.39); g.lineTo(VW / 2 + w, VH * 0.39); g.moveTo(VW / 2 - w, VH * 0.64); g.lineTo(VW / 2 + w, VH * 0.64); g.stroke(); g.restore(); });
/** janela de madeira em primeiro plano (o espectador olhando para fora) */
const janela = (A: Sc, abre = 1) => A.frente((g) => { const m = 230, mx = 300; g.fillStyle = "#2a1a10"; g.fillRect(0, 0, VW, m * 0.6); g.fillRect(0, VH - m, VW, m); g.fillRect(0, 0, mx, VH); g.fillRect(VW - mx, 0, mx, VH);
  g.strokeStyle = "#120a06"; g.lineWidth = 14; g.strokeRect(mx, m * 0.6, VW - 2 * mx, VH - m * 1.6); g.fillStyle = "#4a3020"; for (const s of [-1, 1]) { const w = (VW / 2 - mx) * (1 - abre); if (w > 2) g.fillRect(s < 0 ? mx : VW - mx - w, m * 0.6, w, VH - m * 1.6); }
  g.fillStyle = "#3a2618"; g.fillRect(mx - 40, VH - m - 30, VW - 2 * mx + 80, 46); g.strokeStyle = "rgba(0,0,0,0.5)"; g.lineWidth = 3; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(0, VH - m + 40 + i * 32); g.lineTo(VW, VH - m + 40 + i * 32); g.stroke(); } });
const vela = (A: Sc, x: number, y: number, z: number) => A.fx(z, (g, c) => { const [sx, sy, s] = P(c, x, y, z); g.fillStyle = "#f6efdc"; g.fillRect(sx - 0.025 * s, sy - 0.22 * s, 0.05 * s, 0.22 * s); g.fillStyle = "#ffd25a"; g.beginPath(); g.ellipse(sx, sy - 0.26 * s, 0.018 * s, 0.04 * s, 0, 0, 7); g.fill(); glow(g, sx, sy - 0.26 * s, 0.4 * s * (1 + 0.1 * Math.sin(A.t * 13 + x)), "rgba(255,190,100,0.9)", 0.6); });
// ---------------- efeitos extras ----------------
const destrocos = (A: Sc, x: number, y: number, z: number, t0: number, cor0 = "#6a4426", n = 14) => { const k = A.t - t0; if (k < 0 || k > 1.6) return; A.fx(z - 0.05, (g, c) => { for (let i = 0; i < n; i++) { const vx = (hash(i * 3 + t0) - 0.5) * 4, vy = 2 + hash(i * 5 + t0) * 4, px = x + vx * k, py = y + vy * k - 4.9 * k * k; if (py < 0) continue; const [sx, sy, s] = P(c, px, py, z + (hash(i) - 0.5)); g.save(); g.translate(sx, sy); g.rotate(k * 9 + i); g.fillStyle = cor0; g.strokeStyle = INK; g.lineWidth = 1.2; g.fillRect(-0.06 * s, -0.025 * s, 0.12 * s, 0.05 * s); g.strokeRect(-0.06 * s, -0.025 * s, 0.12 * s, 0.05 * s); g.restore(); } }); };
const corvos = (A: Sc, t: number) => A.frente((g) => { g.fillStyle = "#141010"; for (let i = 0; i < 6; i++) { const a = t * (0.5 + hash(i) * 0.4) + i, x = VW * (0.3 + 0.4 * hash(i * 3)) + Math.cos(a) * 160, y = VH * (0.15 + 0.15 * hash(i * 5)) + Math.sin(a) * 50, b = Math.sin(t * 9 + i) * 10; g.beginPath(); g.moveTo(x - 22, y + b); g.quadraticCurveTo(x - 8, y - 6, x, y); g.quadraticCurveTo(x + 8, y - 6, x + 22, y + b); g.quadraticCurveTo(x, y + 4, x - 22, y + b); g.fill(); } });
const halo = (A: Sc, x: number, y: number, z: number, a = 0.6) => A.fx(z - 0.01, (g, c) => { const [sx, sy, s] = P(c, x, y, z); glow(g, sx, sy, 0.9 * s, "rgba(255,230,150,0.9)", a * (0.8 + 0.2 * Math.sin(A.t * 2))); g.save(); g.strokeStyle = `rgba(255,215,110,${a})`; g.lineWidth = 0.04 * s; g.beginPath(); g.ellipse(sx, sy, 0.32 * s, 0.32 * s, 0, 0, 7); g.stroke(); g.restore(); });
/** brilho dourado sobre um objeto (relíquia, coroa) */
const brilho = (A: Sc, x: number, y: number, z: number, r = 1, a = 0.6) => A.fx(z - 0.02, (g, c) => { const [sx, sy, s] = P(c, x, y, z); glow(g, sx, sy, r * s, "rgba(255,220,140,0.9)", a * (0.75 + 0.25 * Math.sin(A.t * 3))); });
/** manchas da doença na mão/braço (close do braço do menino): pele que perde a cor */
const manchas = (A: Sc, x: number, y: number, z: number, k: number) => A.fx(z - 0.05, (g, c) => { const [sx, sy, s] = P(c, x, y, z); g.save(); g.globalAlpha = k; for (let i = 0; i < 5; i++) { g.fillStyle = "rgba(200,170,150,0.55)"; g.beginPath(); g.ellipse(sx + (hash(i) - 0.5) * 0.2 * s, sy + (hash(i * 3) - 0.5) * 0.2 * s, 0.03 * s + hash(i * 5) * 0.03 * s, 0.02 * s, i, 0, 7); g.fill(); } g.restore(); });
/** belisco: um pequeno "clarão" de dor (linhas de impacto) num ponto */
const dor = (A: Sc, x: number, y: number, z: number, t0: number, sente = true) => { const k = A.t - t0; if (k < 0 || k > 0.6) return; A.fx(z - 0.06, (g, c) => { const [sx, sy, s] = P(c, x, y, z); g.save(); g.strokeStyle = sente ? `rgba(255,80,60,${1 - k / 0.6})` : `rgba(200,210,230,${0.6 - k})`; g.lineWidth = 3; for (let i = 0; i < 6; i++) { const a = (i / 6) * 6.28; g.beginPath(); g.moveTo(sx + Math.cos(a) * 0.06 * s, sy + Math.sin(a) * 0.06 * s); g.lineTo(sx + Math.cos(a) * (0.1 + k * 0.3) * s, sy + Math.sin(a) * (0.1 + k * 0.3) * s); g.stroke(); } g.restore(); }); };
// ---------------- efeitos macabros (The Cadaver Synod) ----------------
/** moscas zumbindo em volta de um ponto (o cadáver) */
const moscas = (A: Sc, x: number, y: number, z: number, n = 9) => A.fx(z - 0.08, (g, c) => { const t = A.t; for (let i = 0; i < n; i++) { const a = t * (2.2 + hash(i) * 2.5) + i * 1.7, rx = 0.25 + hash(i * 3) * 0.35, ry = 0.12 + hash(i * 5) * 0.25;
  const [sx, sy, s] = P(c, x + Math.cos(a) * rx + Math.sin(t * 9 + i) * 0.03, y + Math.sin(a * 1.3) * ry, z + Math.sin(a) * 0.2); g.fillStyle = "#0a0808"; g.beginPath(); g.arc(sx, sy, Math.max(1.2, 0.012 * s), 0, 7); g.fill();
  g.fillStyle = "rgba(200,210,220,0.35)"; g.beginPath(); g.ellipse(sx, sy - 0.01 * s, 0.012 * s, 0.006 * s, Math.sin(t * 60 + i), 0, 7); g.fill(); } });
/** gotas de sangue caindo de (x,y,z) a partir de t0 e uma poça que cresce */
const sangue = (A: Sc, x: number, y: number, z: number, t0: number, n = 8) => { const k = A.t - t0; if (k < 0) return; A.fx(z - 0.06, (g, c) => { for (let i = 0; i < n; i++) { const ti = (k - i * 0.35) % 2.2; if (ti < 0 || k < i * 0.35) continue; const py = y - 4.9 * ti * ti; if (py < 0) continue; const [sx, sy, s] = P(c, x + (hash(i) - 0.5) * 0.06, py, z); g.fillStyle = "#6a0606"; g.beginPath(); g.ellipse(sx, sy, 0.012 * s, 0.022 * s, 0, 0, 7); g.fill(); }
  const [px, py, ps] = P(c, x, 0.01, z), r = Math.min(0.35, k * 0.06); g.fillStyle = "rgba(90,4,4,0.85)"; g.beginPath(); g.ellipse(px, py, r * ps, r * ps * 0.25, 0, 0, 7); g.fill(); }); };
/** poeira flutuando num feixe de luz */
const poeiraLuz = (A: Sc, x: number, y: number, z: number, w = 2, h = 4, n = 40) => A.fx(z - 0.02, (g, c) => { g.save(); g.globalCompositeOperation = "lighter"; for (let i = 0; i < n; i++) { const ph = (A.t * (0.03 + hash(i) * 0.05) + hash(i * 7)) % 1, [sx, sy, s] = P(c, x + (hash(i * 3) - 0.5) * w + Math.sin(A.t * 0.5 + i) * 0.1, y - h / 2 + ph * h, z + (hash(i * 9) - 0.5));
  g.fillStyle = `rgba(255,236,200,${0.5 * Math.sin(ph * Math.PI)})`; g.beginPath(); g.arc(sx, sy, Math.max(1, 0.008 * s), 0, 7); g.fill(); } g.restore(); });
/** relâmpago: clarão azulado + sombras duras (a tela pisca escura e clara) nos instantes ts */
const relampago = (A: Sc, ts: number[]) => A.frente((g) => { for (const t0 of ts) { const k = A.t - t0; if (k < 0 || k > 0.7) continue; const a = k < 0.08 ? 0.85 : k < 0.16 ? 0.1 : k < 0.24 ? 0.6 : 0.6 * (1 - (k - 0.24) / 0.46);
  g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = `rgba(190,210,255,${a})`; g.fillRect(0, 0, VW, VH); g.restore(); } });
/** pulso vermelho nas bordas (choque, horror) */
const pulsoVermelho = (A: Sc, t0: number, dur = 1.6, a = 0.55) => A.frente((g) => { const k = (A.t - t0) / dur; if (k < 0 || k > 1) return; const v = Math.sin(Math.PI * k) * a; const gr = g.createRadialGradient(VW / 2, VH / 2, VH * 0.3, VW / 2, VH / 2, VW * 0.65); gr.addColorStop(0, "rgba(120,0,0,0)"); gr.addColorStop(1, `rgba(120,0,0,${v})`); g.fillStyle = gr; g.fillRect(0, 0, VW, VH); });
/** desabamento: estalo, nuvem de poeira que explode do chão e pedaços caindo (a basílica de Latrão desabou em 897) */
const desaba = (A: Sc, x: number, y: number, z: number, t0: number, tam = 3) => { const k = A.t - t0; if (k < 0) return; A.fx(z - 0.1, (g, c) => boom(g, c, k, x, y, z, tam, 7)); destrocos(A, x, y + 2, z, t0, "#a89878", 22); destrocos(A, x + 1, y + 3, z, t0 + 0.2, "#8a5a3a", 14);
  A.fx(z - 0.2, (g, c) => { for (let i = 0; i < 14; i++) { const ph = clamp((k - hash(i) * 0.4) / 3), [sx, sy, s] = P(c, x + (hash(i * 3) - 0.5) * 6 * (0.4 + ph), 0.3 + ph * 3, z + (hash(i * 5) - 0.5) * 2); puff(g, sx, sy, (0.8 + ph * 2.4) * s, [150, 136, 118], 0.55 * (1 - ph)); } }); };
/** sombra longa de alguém na parede do fundo (luz de vela por trás da câmera) */
const sombraParede = (A: Sc, x: number, z: number, zp: number, alt = 4.4, larg = 1.1, a = 0.35) => A.fx(zp - 0.05, (g, c) => { const [sx, sy, s] = P(c, x * 1.25, 0, zp), [, ty] = P(c, x * 1.25, alt, zp), osc = Math.sin(A.t * 6) * 0.02 * s;
  const gr = g.createLinearGradient(sx, sy, sx, ty); gr.addColorStop(0, `rgba(10,4,4,${a})`); gr.addColorStop(1, `rgba(10,4,4,${a * 0.5})`); g.fillStyle = gr; g.beginPath(); g.ellipse(sx + osc, (sy + ty) / 2, larg * 0.5 * s, (sy - ty) / 2, 0, 0, 7); g.fill(); g.beginPath(); g.arc(sx + osc, ty + 0.18 * (sy - ty) / alt * 1.6, 0.32 * (sy - ty) / alt * 1.4, 0, 7); g.fill(); void z; });
/** respiração de vela: luz que tremula na tela inteira */
const tremeLuz = (A: Sc, a = 0.12, cor0 = "255,150,60") => A.frente((g) => { const f = 0.5 + 0.5 * Math.sin(A.t * 11) * Math.sin(A.t * 7.3); g.save(); g.globalCompositeOperation = "soft-light"; g.fillStyle = `rgba(${cor0},${a * (0.5 + f * 0.5)})`; g.fillRect(0, 0, VW, VH); g.restore(); });
/** neblina rasteira de cemitério que se move */
const nevoeiro = (A: Sc, a = 0.4, c0 = "170,176,190") => neblinaBaixa(A, a, c0);
/** chuva forte em primeiro plano (riscos) */
const chuvaForte = (A: Sc, n = 260, a = 0.5) => A.frente((g) => weather(g, A.t, "rain", n, a));
/** água correndo (Tibre): reflexos que se movem numa faixa da tela */
const reflexoAgua = (A: Sc, z: number, x0: number, x1: number, cor0 = "200,210,230") => A.fx(z, (g, c) => { for (let i = 0; i < 26; i++) { const x = lerp(x0, x1, hash(i * 3)) + ((A.t * 0.6 + hash(i)) % 1) * 2, zz = z + hash(i * 7) * 6, [sx, sy, s] = P(c, x, 0.02, zz);
  g.strokeStyle = `rgba(${cor0},${0.25 + 0.2 * Math.sin(A.t * 3 + i)})`; g.lineWidth = Math.max(1, 0.02 * s); g.beginPath(); g.moveTo(sx - 0.3 * s, sy); g.lineTo(sx + 0.3 * s, sy); g.stroke(); } });
// ---------------- os planos: um por frase ou palavra-chave; cada um com cenário único ----------------
const FL = (quem: number, n = 0) => FALAS.filter((f) => f.quem === quem)[n].t0 - 0.3;
/** alguém de pé */
const pp = (A: Sc, o: Outfit, id: number, x: number, z: number, ex: Partial<B2> = {}) => A.b({ o, id, x, z, clip: "Idle_Loop", expr: "stern", ...ex });
/** alguém sentado num trono (cartão 2D atrás) */
const trono = (A: Sc, o: Outfit, id: number, x: number, z: number, ex: Partial<B2> = {}) => { A.s(SPR.trono, x, 0, z + 0.25); A.b({ o, id, x, z, y: 0.5, clip: "Sitting_Idle_Loop", sentado: true, expr: "stern", ...ex }); };
/** o cadáver de Formoso no trono: parado (sem respirar), moscas em volta */
const cad = (A: Sc, x: number, z: number, ex: Partial<B2> & { nu?: boolean; mosca?: boolean; semTrono?: boolean } = {}) => { if (!ex.semTrono) A.s(SPR.tronoMorto, x, 0, z + 0.28);
  A.b({ o: ex.nu ? CADAVER_NU : CADAVER, id: ID.FOR, x, z, y: 0.5, clip: "Sitting_Idle_Loop", t: 1.3, loop: false, sentado: true, expr: "dazed", ...ex }); if (ex.mosca !== false) moscas(A, x, 1.75, z - 0.1); };
/** o cadáver deitado (cova, esquife, chão) */
const deitado = (A: Sc, o: Outfit, x: number, z: number, ex: Partial<B2> = {}) => A.b({ o, id: ID.FOR, x, z, clip: "Death01", t: 2.36, loop: false, deitado: 1, expr: "dazed", giro: Math.PI / 2, ...ex });
/** deitado numa cama (cartão 2D da cama atrás) */
const naCama = (A: Sc, o: Outfit, x: number, z: number, ex: Partial<B2> = {}) => { A.s(SPR.cama, x, 0, z + 0.3); deitado(A, o, x, z, { y: 0.62, ...ex }); };
/** Estêvão VI na cátedra (sentado) ou de pé nos degraus acusando */
const est = (A: Sc, x: number, z: number, ex: Partial<B2> & { pe?: boolean } = {}) => { A.s(SPR.catedra, x, 0, z + 0.32);
  A.b(ex.pe ? { o: ESTEVAO, id: ID.EST, x, z: z - 0.6, y: 0.54, clip: "Idle_Talking_Loop", expr: "shout", ...ex } : { o: ESTEVAO, id: ID.EST, x, z, y: 1.02, clip: "Sitting_Talking_Loop", sentado: true, expr: "stern", ...ex }); };
/** bancada de clérigos sentados */
const bancada = (A: Sc, x: number, z: number, n: number, seed: number, giro = 0, f: (i: number) => Partial<B2> = () => ({})) => { A.s(SPR.banco, x, 0, z + 0.25);
  for (let i = 0; i < n; i++) { const id = A.fig(seed + i); A.b({ o: cleroGen(id), id, x: x - 1.15 + i * (2.3 / Math.max(1, n - 1)), z, y: 0.46, clip: hash(id) < 0.55 ? "Sitting_Idle_Loop" : "Sitting_Talking_Loop", sentado: true, giro: giro + (hash(id * 3) - 0.5) * 0.4, expr: "stern", ...f(i) }); } };
const guardas = (A: Sc, xs: number[], z: number, seed: number, gen = guardaGen) => xs.forEach((x, i) => { const id = A.fig(seed + i); A.b({ o: gen(id), id, x, z: z + (i % 2) * 0.4, clip: "Idle_Shield_Loop", arma: "spear", escudo: true, giro: (hash(id) - 0.5) * 0.5, expr: "stern" }); });
type OpSin = { est?: Partial<B2> & { pe?: boolean }; dia?: Partial<B2> | false; nu?: boolean; clero?: (i: number) => Partial<B2>; semCad?: boolean; luz?: boolean };
/** o Sínodo do Cadáver montado: o morto no centro, Estêvão na cátedra à esquerda, o diácono ao lado do morto, bancadas de clérigos, guardas, velas */
const sinodo = (A: Sc, op: OpSin = {}) => { if (!op.semCad) cad(A, 0, 9, { nu: op.nu }); est(A, -3.0, 10.4, { giro: 1.05, ...op.est });
  if (op.dia !== false) A.b({ o: DIACONO, id: ID.DIA, x: 1.2, z: 8.8, clip: "Idle_Loop", giro: -0.55, expr: "nervous", ...(op.dia ?? {}) });
  bancada(A, 3.1, 10.8, 3, 10, -1.1, op.clero); bancada(A, 1.5, 13.0, 4, 20, -0.35, op.clero); bancada(A, -1.6, 13.4, 3, 30, 0.3, op.clero); guardas(A, [-3.9, 3.9], 14.6, 40);
  for (const [x, z] of [[-1.6, 8.0], [1.7, 8.4], [-2.2, 9.6], [2.4, 9.9]]) vela(A, x, 0.02, z); if (op.luz !== false) { luzRaios(A, 1.5, 9, 9.5, Math.PI / 2 + 0.35, 0.22); poeiraLuz(A, 1.0, 3, 9.5, 3, 5, 30); } };
/** coveiros cavando/forçando com pás e lanternas */
const coveiros = (A: Sc, n: number, x0: number, x1: number, z: number, seed: number, lanterna = true) => { for (let i = 0; i < n; i++) { const id = A.fig(seed + i), x = lerp(x0, x1, n > 1 ? i / (n - 1) : 0.5), lan = lanterna && i === n - 1;
  A.b({ o: coveiroGen(id), id, x, z: z + (i % 2) * 0.5, clip: lan ? "Idle_Lantern_Loop" : i % 2 ? "TreeChopping_Loop" : "Farm_Harvest", arma: lan ? "lantern" : "shovel", giro: (x < 0 ? 0.7 : -0.7) + (hash(id) - 0.5) * 0.3, expr: "fear", atraso: hash(id) * 0.6 }); } };
/** cortejo carregando o corpo no esquife (dois carregadores + tochas) de x0 a x1 */
const cortejo = (A: Sc, x0: number, x1: number, z: number, t0: number, seed: number, o: Outfit = CADAVER, gen = mongeGen) => { const v = velPasso("Walk_Carry_Loop"), u = A.t - t0, d = Math.sign(x1 - x0), k = clamp(u / (Math.abs(x1 - x0) / v)), x = lerp(x0, x1, k), anda = k > 0 && k < 1;
  for (const [s, j] of [[1, 0], [-1, 1]] as [number, number][]) { const id = A.fig(seed + j); A.b({ o: gen(id), id, x: x + s * 1.3 * d, z, clip: anda ? "Walk_Carry_Loop" : "Idle_Loop", t: anda ? u : undefined, loop: true, anda, giro: d * Math.PI / 2, expr: "sad" }); }
  A.s(SPR.esquife, x, 0.62, z - 0.05, { flip: d < 0 } as any); void o; for (let j = 2; j < 4; j++) { const id = A.fig(seed + j); A.andar(gen(id), id, x0 - d * (1.8 + j * 0.9), z + 0.8, x1 - d * (1.8 + j * 0.9), z + 0.8, t0, { arma: "torch", expr: "sad" }); } };
/** multidão com tochas, gritando */
const turba = (A: Sc, n: number, x0: number, x1: number, z0: number, z1: number, seed: number, grito = true) => A.povo(povoGen, n, x0, x1, z0, z1, seed, (i) => ({ arma: i % 3 === 0 ? "torch" : i % 3 === 1 ? "staff" : null, clip: grito ? (i % 4 === 0 ? "Punch_Jab" : i % 4 === 1 ? "Idle_Torch_Loop" : i % 4 === 2 ? "Yes" : "Idle_Talking_Loop") : "Idle_Loop", expr: grito ? (i % 2 ? "shout" : "stern") : "nervous", atraso: hash(i + seed) * 0.8 }));
/** Formoso em várias fases da vida */
const fo = (A: Sc, o: Outfit, x: number, z: number, ex: Partial<B2> = {}) => A.b({ o, id: ID.FOR, x, z, clip: "Idle_Loop", expr: "neutral", ...ex });
const MAPA0: EstadoMapa = { cx: 13.5, cy: 44.2, zoom: 1.0, rotulos: 1 };
const ITALIA: EstadoMapa = { cx: 12.6, cy: 42.6, zoom: 2.1, rotulos: 1 };

const SH: Plano[] = [
  // ===================== GANCHO =====================
  P_(0, S("cemiterio", "noite"), 0, 9, "medio", "in", (A) => { corvos(A, A.t); nevoeiro(A, 0.22, "120,130,170"); relampago(A, [T(0, "hated") + 0.1]); }, { k: "death", cy: 1.4, d: 6, hum: ["#3a4a7a", 0.2] }),
  P_(0, S("cemiterio", "lua"), 0, 12, "geral", "esq", (A, t) => { const t0 = T(0, "enemies") - 0.6; for (let i = 0; i < 4; i++) { const id = A.fig(i); A.andar(coveiroGen(id), id, -6 + i * 1.6, 24 + (i % 2), -4 + i * 1.6, 15 + (i % 2), t0, { arma: i % 2 ? "lantern" : "shovel", expr: "stern" }); } nevoeiro(A, 0.25, "110,120,160"); }, { w: "enemies", d: 11, cy: 2.2 }),
  P_(1, S("cova", "noite"), 0, 7.6, "medio", "dir", (A) => { coveiros(A, 3, -1.6, 1.8, 8.2, 10); A.s(SPR.lanternaChao, 0.9, 0, 7.0); nevoeiro(A, 0.22); }, { k: "grave", cy: 1.3, d: 6 }),
  P_(1, S("cova", "lua"), 0, 7.6, "close", "in", (A) => { coveiros(A, 2, -0.8, 0.8, 8.0, 20, false); A.s(SPR.lanternaChao, -1.0, 0, 7.2); }, { w: "dug", cy: 0.9, d: 4.4 }),
  P_(1, S("cripta", "nublado"), 0, 8, "medio", "in", (A) => { deitado(A, CADAVER, 0, 8.2); for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: mongeGen(id), id, x: i ? 1.1 : -1.1, z: 8.6, clip: "Interact", atraso: 0.2 + i * 0.5, giro: i ? -1.2 : 1.2, expr: "fear" }); } A.s(SPR.vestes, 0.6, 0, 7.6); }, { w: "dressed", cy: 1.4 }),
  P_(1, S("latrao", "noite"), 0, 9, "geral", "fixo", (A) => { cortejo(A, -6, 1, 9, T(1, "dragged") - 0.2, 10, CADAVER, guardaGen); bancada(A, 2.8, 12, 3, 30, -0.8, () => ({ expr: "fear" })); }, { w: "dragged", cy: 2.1 }),
  P_(2, S("latrao", "kl1"), 0, 11, "geral", "dir", (A) => { bancada(A, -2.2, 11, 4, 10, 0.4); bancada(A, 2.2, 11.4, 4, 20, -0.4); bancada(A, 0, 13.4, 4, 30, 0); guardas(A, [-3.8, 3.8], 14, 40); }, { k: "judging", cy: 2.0 }),
  P_(2, S("latrao", "kl2"), 2.2, 11.4, "close", "in", (A) => { bancada(A, 2.2, 11.4, 3, 20, -0.2, (i) => ({ expr: i === 1 ? "grin" : "stern" })); }, { w: "institution", cy: 1.4 }),
  P_(3, S("latrao", "crepusculo"), -3.0, 10.4, "baixo", "in", (A) => { est(A, -3.0, 10.4, { pe: true, clip: "Idle_Loop", giro: 0.5, expr: "stern" }); }, { k: "man", cy: 0.9, d: 4.4 }),
  P_(3, S("latrao", "sangue"), -3.0, 10.4, "rosto", "in", (A) => { est(A, -3.0, 10.4, { pe: true, clip: "Idle_Loop", giro: 0.3, expr: "grin" }); pulsoVermelho(A, T(3, "another"), 1.6); relampago(A, [T(3, "pope") + 0.1]); }, { w: "another", cy: 2.05, zs: 9.8, tr: "flash" }),
  P_(4, S("roma", "crepusculo"), 0, 14, "drone", "voa", (A) => { titulo(A, "ROME, 897", T(4, "rome") + 0.2, 3.6, VH * 0.2, 120); corvos(A, A.t); }, { d: 30, cy: 26, tr: "escuro" }),
  P_(4, S("rua", "noite"), 0, 9, "geral", "in", (A, t) => { const id = A.fig(1); A.andar(MONGE, id, 0.6, 18, 0.2, 10, T(4, "horror") - 0.4, { arma: "lantern", expr: "fear" }); nevoeiro(A, 0.5, "120,130,170"); }, { w: "horror", cy: 1.8 }),
  P_(5, S("quarto", "noite"), 0, 7.5, "medio", "in", (A) => { naCama(A, { ...FORMOSO, cara: { ...CARA_FOR, morto: true }, skin: "#d8d0c0" }, 0, 7.6); for (let i = 0; i < 2; i++) A.pose({ o: mongeGen(A.fig(i)), id: A.fig(i), x: i ? 1.4 : -1.4, z: 8.2, giro: i ? -0.5 : 0.5, expr: "sad" }, "Fixing_Kneeling", 1.2); vela(A, -0.6, 0.9, 7.0); vela(A, 0.7, 0.9, 7.1); tremeLuz(A); }, { cy: 1.5 }),
  P_(6, S("cripta", "cinza"), 0, 9, "medio", "out", (A) => { poeiraLuz(A, 0, 2.5, 9, 3, 4, 40); luzRaios(A, 0.8, 4.2, 9, Math.PI / 2 + 0.25, 0.25); }, { k: "months", cy: 1.4 }),
  P_(7, S("palacio", "noite"), 0, 8.2, "medio", "in", (A) => { A.s(SPR.mesaEscriba, 0, 0, 8.6); A.b({ o: ESTEVAO, id: ID.EST, x: -1.1, z: 8.2, clip: "Idle_Talking_Loop", giro: 0.6, expr: "grin" }); A.b({ o: AGELTRUDE, id: ID.AGE, x: 1.2, z: 8.4, clip: "Idle_FoldArms_Loop", giro: -0.6, expr: "stern" }); vela(A, 0.4, 0.82, 8.5); tremeLuz(A, 0.15); }, { k: "enemies", cy: 1.5 }),
  P_(8, S("palacio", "lua"), -1.1, 8.2, "rosto", "in", (A) => { A.b({ o: ESTEVAO, id: ID.EST, x: -1.1, z: 8.2, clip: "Idle_Loop", giro: 0.2, expr: "grin" }); pulsoVermelho(A, T(8), 1.4, 0.45); sombraParede(A, -1.1, 8.2, 12.5, 4.6, 1.3); }, { cy: 1.55 }),
  P_(9, S("palacio", "noite"), 1.2, 8.4, "close", "in", (A) => { A.b({ o: AGELTRUDE, id: ID.AGE, x: 1.2, z: 8.4, clip: "Idle_No_Loop", atraso: 0.3, giro: -0.3, expr: "stern" }); vela(A, 0.4, 0.82, 8.2); }, { cy: 1.45 }),
  P_(10, S("latrao", "nublado"), 0, 9, "medio", "in", (A) => { A.s(SPR.tronoMorto, 0, 0, 9.28); luzRaios(A, 0.4, 9, 9.3, Math.PI / 2 + 0.2, 0.35); poeiraLuz(A, 0, 2.5, 9.2, 2, 5, 40); }, { k: "trial", cy: 1.6 }),
  P_(10, S("latrao", "kl3"), -3.0, 10.4, "medio", "in", (A) => { est(A, -3.0, 10.4, { pe: true, giro: 0.6, clip: "Spell_Simple_Shoot", atraso: 0.6, expr: "shout" }); }, { at: FL(ID.EST, 0), cy: 1.9 }),
  P_(11, S("cova", "noite"), 0, 7.6, "geral", "dir", (A) => { coveiros(A, 4, -2.4, 2.4, 8.4, 30); nevoeiro(A, 0.24); }, { k: "corpse", cy: 2.0, d: 8 }),
  P_(11, S("latrao", "kl5"), 0, 9, "medio", "in", (A) => { cad(A, 0, 9); for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: guardaGen(id), id, x: i ? 1.1 : -1.1, z: 9.3, clip: "PickUp_Table", atraso: 0.1, giro: i ? -1.3 : 1.3, expr: "fear" }); } }, { w: "placed", cy: 1.5 }),
  P_(11, S("latrao", "kl6"), -1.5, 9.6, "medio", "dir", (A) => { cad(A, 0, 9); est(A, -3.0, 10.4, { pe: true, giro: 1.0, clip: "Spell_Simple_Shoot", atraso: 0.2 }); }, { w: "accused", cy: 1.7, d: 6.5 }),
  P_(11, S("latrao", "noite"), 0, 9, "close", "in", (A) => { cad(A, 0, 9); vela(A, -0.8, 0.02, 8.3); vela(A, 0.9, 0.02, 8.5); }, { w: "waited", cy: 1.5 }),
  P_(12, S("latrao", "crepusculo"), 0, 10, "multi", "out", (A) => { sinodo(A); cartela(A, "THE CADAVER SYNOD", "ROME · JANUARY 897", T(12, "cadaver") - 0.3, 4.4); }, { d: 13, cy: 3.6, faixa: 1, fov: 50 }),
  P_(13, S("palacio", "kl7"), 0, 8, "medio", "dir", (A, t) => { A.andar(ESTEVAO, ID.EST, -2.2, 8.4, 1.4, 7.9, T(13) + 0.3, { expr: "stern", lookFim: 0.2 }); }, { k: "strangest", cy: 1.55 }),
  P_(13, S("latrao", "lua"), -3.0, 10.4, "close", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.4, clip: "Sitting_Idle_Loop", expr: "grin" }); tremeLuz(A); }, { w: "lost", cy: 2.05, zs: 10.4 }),
  P_(14, S("salaoSpoleto", "kl1"), 0, 9.5, "medio", "in", (A) => { trono(A, LAMBERTO, ID.LAM, 0, 10); pp(A, AGELTRUDE, ID.AGE, -1.5, 9.6, { giro: 0.4 }); pp(A, GUIDO, ID.GUI, 1.6, 9.5, { giro: -0.4, clip: "Idle_FoldArms_Loop" }); }, { w: "powerful", cy: 1.6 }),
  P_(14, S("acampamento", "kl2"), 0, 8, "medio", "esq", (A) => { A.cavaleiro(ARNULFO, ID.ARN, 0, 8, 0, 3, { giro: 0.3, arma: "banner", bandeira: "franco" }); A.tropa(francoGen, 6, -5, 5, 10, 12, 50); }, { w: "rival", cy: 2.1 }),
  P_(14, S("palacio", "noite"), 0, 7.8, "close", "in", (A) => { A.s(SPR.mesaEscriba, 0, 0, 8.2); fo(A, FORMOSO, -0.4, 7.8, { clip: "Interact", atraso: 0.2, giro: 0.4, expr: "nervous" }); vela(A, 0.5, 0.82, 8.1); }, { w: "betrayals", cy: 1.4 }),
  P_(14, S("saopedro", "kl3"), 0, 23, "geral", "in", (A) => { luzRaios(A, 0, 9, 22, Math.PI / 2 + 0.15, 0.3); }, { w: "desperate", d: 12, cy: 3 }),
  P_(15, S("latrao", "kl5"), 0, 10, "geral", "out", (A) => { sinodo(A, { dia: false }); }, { k: "court", cy: 2.2 }),
  P_(15, S("roma", "manha"), 0, 14, "drone", "voa", () => {}, { w: "back", d: 30, cy: 24, tr: "passado", sepia: true }),
  P_(16, S("palacio", "kl6"), 0, 8, "medio", "in", (A) => { fo(A, FORMOSO, 0.4, 8.6, { giro: Math.PI * 0.85, expr: "stern" }); luzRaios(A, 1.5, 4, 11, Math.PI / 2 + 0.4, 0.3); sombraParede(A, 0.4, 8.6, 12.6, 4.2); }, { k: "nightmare", cy: 1.6 }),
  P_(17, S("palacio", "kl1"), 0, 8, "close", "in", (A) => { fo(A, FORMOSO, 0, 8, { expr: "stern" }); cartela(A, "FORMOSUS", "BISHOP · EXILE · POPE · CORPSE", T(17, "formosus") - 0.1, 4.2); }, { cy: 1.5 }),
  // ===================== A EUROPA PARTIDA =====================
  M_(18, (t) => ({ ...MAPA0, zoom: 0.85, titulo: "EUROPE, c. 880", tt: T(18) + 0.3, rotulos: 0.9 }), () => {}, { tr: "fade" }),
  P_(19, S("salaoSpoleto", "dusk1"), 0, 9.6, "medio", "in", (A) => { trono(A, CARLOS, ID.CAR, 0, 10); guardas(A, [-2.2, 2.2], 10.6, 10, francoGen); titulo(A, "CHARLEMAGNE", T(19, "charlemagne"), 2.6, VH * 0.18, 96); }, { k: "charlemagne", sepia: true, cy: 1.6 }),
  M_(19, (t) => ({ ...MAPA0, zoom: 0.95, reinos: { leste: { brilho: t > T(19, "fractured") ? 0.7 : 0 }, oeste: { brilho: t > T(19, "fractured") + 0.4 ? 0.7 : 0 }, italia: { brilho: t > T(19, "competing") ? 0.7 : 0 } } }), () => {}, { w: "fractured" }),
  P_(20, S("campanha", "kl3"), 0, 10, "geral", "dir", (A) => { A.batalha(5, -7, 7, 9, 12, 10, T(20)); poeira(A, 11, -8, 8, 0.4); }, { k: "territories", cy: 2.0 }),
  P_(20, S("palacio", "kl5"), 0, 8, "medio", "in", (A) => { A.s(SPR.ouro, 0, 0.72, 8.3); A.s(SPR.mesaEscriba, 0, 0, 8.5); for (let i = 0; i < 3; i++) { const id = A.fig(i); A.b({ o: nobreGen(id), id, x: -1.3 + i * 1.3, z: 9.0, clip: i === 1 ? "Idle_Talking_Loop" : "Idle_FoldArms_Loop", giro: (1 - i) * 0.4, expr: i === 1 ? "grin" : "stern" }); } }, { w: "wealth", cy: 1.5 }),
  M_(21, (t) => ({ ...ITALIA, zoom: 1.7, reinos: { italia: { brilho: 0.4 }, spoleto: { brilho: 0.6, vk: 0.3 }, papal: { brilho: 0.4 }, benevento: { brilho: 0.3 } } })),
  P_(22, S("spoleto", "kf38"), 0, 10, "geral", "in", () => {}, { k: "nobles", d: 44, cy: 19 }),
  P_(22, S("campanha", "kl7"), 0, 9, "geral", "esq", (A) => { A.fila(spoletoGen, 9, 8, 9, -1.2, T(22, "armies"), 10, 1.5, (i) => ({ arma: i % 3 ? "spear" : "banner", bandeira: "spoleto" })); poeira(A, 10, -10, 10, 0.3); }, { w: "armies", cy: 2.0 }),
  P_(22, S("palacio", "noite"), 0, 8, "medio", "fixo", (A) => { for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: nobreGen(id), id, x: i ? 0.9 : -0.9, z: 8, clip: i ? "Idle_No_Loop" : "Idle_Talking_Loop", atraso: 0.6, giro: i ? -1.0 : 1.0, expr: i ? "stern" : "grin" }); } tremeLuz(A); }, { w: "alliances", cy: 1.55 }),
  P_(23, S("latraoExt", "kl1"), 0, 12, "geral", "out", (A) => { A.povo(povoGen, 14, -8, 8, 13, 20, 10); }, { k: "papacy", cy: 2.4, d: 12 }),
  P_(24, S("capela", "kl2"), 0, 8.5, "medio", "in", (A) => { pp(A, ESTEVAO5, ID.ST5, 0, 9.2, { clip: "Spell_Simple_Idle_Loop", expr: "neutral" }); for (let i = 0; i < 4; i++) A.pose({ o: povoGen(A.fig(i)), id: A.fig(i), x: -1.8 + i * 1.2, z: 7.6 + (i % 2) * 0.3, giro: Math.PI, expr: "neutral" }, "Fixing_Kneeling", 1.2); }, { k: "religious", cy: 1.5 }),
  P_(25, S("palacio", "kl3"), 0, 8.4, "medio", "dir", (A) => { A.s(SPR.mapaMesa, 0, 0.72, 8.4); A.s(SPR.mesaEscriba, 0, 0, 8.6); pp(A, ESTEVAO5, ID.ST5, -1.2, 8.9, { clip: "Idle_Talking_Loop", giro: 0.5 }); for (let i = 0; i < 2; i++) pp(A, nobreGen(A.fig(i)), A.fig(i), 0.6 + i * 1.1, 9.1, { giro: -0.5, clip: "Idle_FoldArms_Loop" }); }, { k: "political", cy: 1.5 }),
  M_(26, (t) => ({ ...ITALIA, reinos: { papal: { brilho: t > T(26, "territories") ? 0.8 : 0 } }, cidades: [{ n: "rome", t0: T(26) }] }), () => {}, { k: "territories" }),
  P_(26, S("palacio", "kl6"), 0, 8.4, "medio", "in", (A) => { pp(A, ESTEVAO5, ID.ST5, -1.0, 8.4, { clip: "Idle_Talking_Loop", giro: 0.8 }); pp(A, GUIDO, ID.GUI, 1.1, 8.6, { giro: -0.8, clip: "Yes", atraso: 0.4 }); }, { w: "negotiated", cy: 1.55 }),
  P_(26, S("saopedro", "kl7"), 0, 9, "medio", "in", (A) => { pp(A, ESTEVAO5, ID.ST5, -0.6, 9.2, { clip: "Interact", atraso: 0.2, giro: 0.8 }); A.pose({ o: GUIDO, id: ID.GUI, x: 0.7, z: 9.0, giro: -1.1, expr: "neutral" }, "Fixing_Kneeling", 1.2); A.s(SPR.coroa, 0.25, 1.75, 8.95); }, { w: "crowned", cy: 1.5 }),
  M_(26, (t) => ({ ...MAPA0, zoom: 0.9, reinos: { leste: { brilho: 0.5 }, oeste: { brilho: 0.5 }, italia: { brilho: 0.5 }, bulgaria: { brilho: 0.3 } } }), () => {}, { w: "fate" }),
  P_(27, S("saopedro", "dusk1"), 0, 11, "geral", "in", (A) => { trono(A, ESTEVAO5, ID.ST5, 0, 12); for (let i = 0; i < 8; i++) A.pose({ o: povoGen(A.fig(i)), id: A.fig(i), x: -3 + (i % 4) * 2, z: 8.5 + Math.floor(i / 4) * 1.2, giro: Math.PI, expr: "neutral" }, "Fixing_Kneeling", 1.2); luzRaios(A, 0, 9, 12, Math.PI / 2 + 0.1, 0.35); }, { k: "authority", cy: 2.4 }),
  P_(28, S("rua", "noite"), 0, 9, "medio", "in", (A) => { for (let i = 0; i < 3; i++) { const id = A.fig(i); A.b({ o: { ...nobreGen(id), hat: "hood", cap: "#1a1414" }, id, x: -1.2 + i * 1.2, z: 9 + (i % 2) * 0.5, clip: i === 1 ? "Idle_Talking_Loop" : "Idle_Loop", arma: i === 2 ? "seax" : null, giro: (1 - i) * 0.5, expr: "grin" }); } nevoeiro(A, 0.35, "110,120,160"); }, { k: "target", cy: 1.55 }),
  P_(29, S("palacio", "lua"), 0, 8, "close", "in", (A) => { fo(A, FORMOSO, 0, 8, { expr: "nervous", giro: 0.2 }); vela(A, 0.6, 0.85, 7.6); tremeLuz(A, 0.2); }, { k: "dangerous", cy: 1.5 }),
  // ===================== A VIDA DE FORMOSO =====================
  P_(30, S("roma", "manha"), 0, 14, "alto", "in", (A) => { titulo(A, "ROME, c. 816", T(30) + 0.3, 3.4, VH * 0.2, 110); }, { d: 26, cy: 20, tr: "passado", sepia: true }),
  P_(31, S("capela", "kl5"), 0, 9, "medio", "in", (A) => { pp(A, NICOLAU, ID.NIC, 0.8, 9.4, { clip: "Spell_Simple_Idle_Loop", giro: -0.7, expr: "neutral", o: { ...cleroGen(A.fig(3)), hat: "mitre", cap: "#f4efe2" } }); A.pose({ o: { ...FORMOSO_BISPO, hair: "#4a3a2a", beard: undefined }, id: ID.FOR, x: -0.6, z: 9.0, giro: 1.0, expr: "neutral" }, "Fixing_Kneeling", 1.2); }, { k: "church", cy: 1.4, sepia: true }),
  P_(32, S("porto", "kl1"), 0, 8, "geral", "dir", (A) => { A.andar(FORMOSO_BISPO, ID.FOR, -3, 9, 1.0, 8.2, T(32) + 0.2, { arma: "pastoral", lookFim: 0.2 }); A.povo(povoGen, 5, 2, 6, 10, 12, 10); titulo(A, "PORTO, 864", T(32, "eight") + 0.2, 3.0, VH * 0.18, 96); }, { k: "bishop", cy: 1.9, sepia: true }),
  P_(33, S("palacio", "kl2"), 0, 9, "medio", "in", (A) => { fo(A, FORMOSO_BISPO, 1.4, 9.6, { giro: -0.3, clip: "Idle_Talking_Loop" }); for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: cleroGen(id), id, x: -1.6 + i * 0.8, z: 8.6, clip: "Idle_Talking_Loop", giro: 1.2 - i * 0.5, expr: "grin" }); } }, { k: "attention", cy: 1.5, sepia: true }),
  P_(34, S("palacio", "kl3"), 0, 8.5, "medio", "in", (A) => { trono(A, NICOLAU, ID.NIC, -1.0, 9.2, { giro: 0.4, clip: "Sitting_Talking_Loop" }); fo(A, FORMOSO_BISPO, 1.0, 8.6, { giro: -0.7, clip: "Yes", atraso: 1 }); titulo(A, "POPE NICHOLAS I", T(34, "pope"), 2.6, VH * 0.17, 84); }, { k: "nicholas", cy: 1.5, sepia: true }),
  M_(34, (t) => ({ ...MAPA0, cx: 19, cy: 42.5, zoom: 1.2, reinos: { bulgaria: { brilho: t > T(34, "bulgaria") ? 0.8 : 0 } }, cidades: [{ n: "rome", t0: T(34, "bulgaria") - 0.4 }, { n: "pliska", t0: T(34, "bulgaria") + 1.4 }], setas: [{ de: CIDADES.rome, para: CIDADES.pliska, t0: T(34, "bulgaria"), dur: 2.0, curva: 0.12, cor: "#c9a24a" }] }), () => {}, { w: "bulgaria" }),
  P_(35, S("pliska", "kl5"), 0, 10, "geral", "in", (A, t) => { A.andar(FORMOSO_BISPO, ID.FOR, -4, 9.6, -0.6, 9.0, T(35) - 0.4, { arma: "crucifix", lookFim: 0.6 }); for (let i = 0; i < 2; i++) { const id = A.fig(i); A.andar(mongeGen(id), id, -5.6 - i, 10.2, -2.0 - i, 9.8, T(35) - 0.4, { arma: i ? "book" : "banner", bandeira: "liso", corB: "#e8dcc0" }); } A.povo(bulgaroGen, 8, 1, 6, 9.5, 12, 30, (i) => ({ clip: i % 2 ? "Yes" : "Idle_Loop", giro: -1.0, expr: "smile" })); }, { cy: 1.9 }),
  P_(36, S("pliskaSalao", "kl6"), 0, 9, "medio", "in", (A) => { trono(A, BORIS, ID.BOR, -1.0, 9.6, { giro: 0.5, clip: "Sitting_Talking_Loop", expr: "smile" }); fo(A, FORMOSO_BISPO, 1.1, 9.0, { giro: -0.8 }); A.tropa(bulgaroGen, 3, -4, 4, 11, 12, 10); titulo(A, "BORIS I OF BULGARIA", T(36, "boris"), 2.8, VH * 0.17, 84); }, { k: "impressed", cy: 1.55 }),
  P_(36, S("pliskaSalao", "kl7"), -1.0, 9.6, "close", "in", (A) => { trono(A, BORIS, ID.BOR, -1.0, 9.6, { giro: 0.4, clip: "Sitting_Talking_Loop", expr: "smile" }); }, { at: FL(ID.BOR) , cy: 1.95 }),
  P_(37, S("pliskaSalao", "kl1"), 1.1, 9.0, "close", "in", (A) => { fo(A, FORMOSO_BISPO, 1.1, 9.0, { giro: -0.4, expr: "smile" }); }, { cy: 1.5 }),
  P_(38, S("pliskaSalao", "kl3"), 0, 9.2, "medio", "out", (A) => { trono(A, BORIS, ID.BOR, -1.0, 9.6, { giro: 0.5, expr: "laugh" }); fo(A, FORMOSO_BISPO, 1.1, 9.0, { giro: -0.8, clip: "Yes", atraso: 0.1, expr: "smile" }); }, { cy: 1.55 }),
  P_(39, S("palacio", "noite"), 0, 8.4, "medio", "in", (A) => { trono(A, NICOLAU, ID.NIC, 0, 8.8, { clip: "Sitting_Idle_Loop", expr: "stern" }); A.s(SPR.pergaminho, 0.45, 1.05, 8.6, { sc: 0.5 }); tremeLuz(A); }, { k: "problem", cy: 1.5, hum: ["#3a2a4a", 0.2] }),
  P_(40, S("scriptorium", "kl2"), 0, 8, "medio", "dir", (A) => { A.s(SPR.mesaEscriba, 0, 0, 8.3); A.b({ o: mongeGen(A.fig(1)), id: A.fig(1), x: -0.5, z: 8.7, y: 0.45, clip: "Sitting_Talking_Loop", sentado: true, expr: "stern" }); A.s(SPR.livro, 0.5, 0.82, 8.2, { sc: 0.6 }); }, { k: "rules", cy: 1.4 }),
  M_(41, (t) => ({ ...MAPA0, cx: 19, cy: 43, zoom: 1.15, reinos: { bulgaria: { brilho: 0.6 }, papal: { brilho: 0.4 } }, cidades: [{ n: "rome", t0: T(41) }, { n: "pliska", t0: T(41) + 0.3 }], setas: [{ de: CIDADES.pliska, para: CIDADES.rome, t0: T(41, "outside"), dur: 1.6, curva: -0.12, cor: "#c9a24a" }] })),
  P_(42, S("palacio", "kl5"), 0, 8.4, "medio", "in", (A) => { pp(A, JOAO8, ID.JO8, -1.0, 8.4, { clip: "Idle_Talking_Loop", giro: 0.9, expr: "shout" }); fo(A, FORMOSO_BISPO, 1.1, 8.6, { giro: -0.9, clip: "Idle_No_Loop", atraso: 0.8 }); }, { k: "deteriorated", cy: 1.55 }),
  P_(43, S("palacio", "crepusculo"), -1.0, 8.4, "close", "in", (A) => { pp(A, JOAO8, ID.JO8, -1.0, 8.4, { giro: 0.4, expr: "stern" }); titulo(A, "POPE JOHN VIII", T(43, "john"), 2.6, VH * 0.17, 84); }, { cy: 1.5 }),
  P_(44, S("latrao", "kl6"), 0, 9.6, "medio", "in", (A) => { trono(A, JOAO8, ID.JO8, -1.6, 10.4, { giro: 0.7, clip: "Sitting_Talking_Loop", expr: "shout" }); fo(A, FORMOSO_BISPO, 1.0, 9.2, { giro: -0.8, expr: "nervous" }); carimbo(A, "DISLOYALTY", T(44, "disloyalty"), VW * 0.68, VH * 0.24, -0.12, 70); carimbo(A, "AMBITION", T(44, "ambition"), VW * 0.3, VH * 0.3, 0.1, 70); }, { k: "accused", cy: 1.6 }),
  P_(45, S("latrao", "sangue"), 0, 9.6, "medio", "in", (A) => { trono(A, JOAO8, ID.JO8, -1.6, 10.4, { giro: 0.7, clip: "Sitting_Talking_Loop", expr: "shout" }); fo(A, FORMOSO_BISPO, 1.0, 9.2, { giro: -0.4, clip: "Idle_No_Loop", atraso: 2.0, expr: "sad" }); titulo(A, "876 · EXCOMMUNICATED", T(45, "excommunicated") - 0.2, 3, VH * 0.18, 84); }, { k: "excommunicated", cy: 1.6, tr: "flash" }),
  P_(46, S("estrada", "cinza"), 0, 8, "geral", "fixo", (A, t) => { A.andar(FORMOSO_EXILIO, ID.FOR, 0.3, 8, 0.2, 22, T(46) - 0.2, { expr: "sad" }); corvos(A, A.t); }, { cy: 1.7, wx: ["rain", 160, 0.35] }),
  P_(47, S("estrada", "tempestade"), 0, 8, "medio", "esq", (A, t) => { A.andar(FORMOSO_EXILIO, ID.FOR, 2.5, 8.2, -2.5, 7.8, T(47) - 0.2, { expr: "sad", clip: "Walk_Formal_Loop" }); relampago(A, [T(47, "thrown")]); }, { k: "thrown", cy: 1.6, wx: ["rain", 260, 0.5] }),
  P_(48, S("cela", "nublado"), 0, 5.2, "medio", "in", (A) => { A.b({ o: FORMOSO_EXILIO, id: ID.FOR, x: -0.5, z: 5.4, y: 0.45, clip: "Sitting_Idle_Loop", sentado: true, giro: 0.5, expr: "sad" }); titulo(A, "876 – 883", T(48) + 0.3, 2.8, VH * 0.18, 96); }, { cy: 1.3 }),
  P_(49, S("cela", "crepusculo"), -0.5, 5.4, "rosto", "in", (A) => { A.b({ o: FORMOSO_EXILIO, id: ID.FOR, x: -0.5, z: 5.4, y: 0.45, clip: "Sitting_Idle_Loop", sentado: true, giro: 0.1, expr: "stern" }); }, { cy: 1.42 }),
  P_(50, S("palacio", "kl7"), 0, 8.5, "medio", "in", (A) => { trono(A, MARINO, ID.MAR, -1.0, 9.0, { giro: 0.6, clip: "Sitting_Talking_Loop", expr: "smile" }); fo(A, FORMOSO_BISPO, 1.0, 8.6, { giro: -0.8, clip: "Yes", atraso: 0.8, arma: "pastoral" }); titulo(A, "883 · POPE MARINUS I", T(50) + 0.4, 3, VH * 0.17, 80); }, { k: "restored", cy: 1.5 }),
  P_(51, S("porto", "kl2"), 0, 9, "geral", "in", (A) => { A.andar(FORMOSO_BISPO, ID.FOR, 4, 9.6, 0.6, 9.0, T(51) - 0.5, { arma: "pastoral", lookFim: -0.2 }); A.povo(povoGen, 8, -5, -1, 9.5, 12, 30, () => ({ clip: "Yes", giro: 0.8, expr: "smile" })); }, { cy: 1.9 }),
  P_(52, S("latrao", "kl1"), 0, 18, "geral", "in", (A) => { luzRaios(A, 0, 9, 18, Math.PI / 2 + 0.05, 0.4); poeiraLuz(A, 0, 3, 18, 3, 6, 50); }, { k: "bigger", cy: 2.4, d: 9 }),
  P_(53, S("quarto", "lua"), 0, 7.5, "medio", "in", (A) => { naCama(A, ESTEVAO5, 0, 7.6, { id: ID.ST5 }); vela(A, -0.8, 0.9, 7.0); titulo(A, "891 · STEPHEN V DIES", T(53) + 0.4, 3, VH * 0.18, 80); tremeLuz(A); }, { cy: 1.4, tr: "escuro" }),
  P_(54, S("latrao", "kl3"), 0, 10, "geral", "dir", (A) => { for (let i = 0; i < 7; i++) { const id = A.fig(i); A.b({ o: cleroGen(id), id, x: -3 + i, z: 10 + (i % 2) * 0.8, clip: i % 3 ? "Idle_Talking_Loop" : "Idle_FoldArms_Loop", giro: (hash(id) - 0.5) * 1.6, expr: "stern" }); } }, { k: "cardinals", cy: 1.9 }),
  P_(55, S("latrao", "kl5"), 0, 9.6, "medio", "in", (A) => { fo(A, FORMOSO_BISPO, 0, 9.6, { expr: "neutral" }); for (let i = 0; i < 4; i++) A.pose({ o: cleroGen(A.fig(i)), id: A.fig(i), x: -2.2 + i * 1.45 + (i > 1 ? 0.6 : 0), z: 9.0, giro: i < 2 ? 0.9 : -0.9, expr: "neutral" }, "Fixing_Kneeling", 1.2); }, { k: "formosus", cy: 1.5, tr: "flash" }),
  P_(56, S("saopedro", "kl6"), 0, 10.5, "geral", "in", (A) => { trono(A, FORMOSO, ID.FOR, 0, 11.4, { expr: "neutral" }); A.tropa(cleroGen, 6, -4, 4, 9, 10, 10, () => ({ clip: "Yes", atraso: 0.5 })); luzRaios(A, 0, 9, 11.4, Math.PI / 2, 0.35); }, { k: "top", cy: 2.3 }),
  P_(57, S("saopedro", "dusk1"), 0, 11.4, "close", "in", (A) => { trono(A, FORMOSO, ID.FOR, 0, 11.4, { expr: "neutral" }); halo(A, 0, 2.05, 11.6, 0.35); cartela(A, "POPE FORMOSUS", "891 – 896", T(57) + 0.2, 3.4); }, { cy: 1.75 }),
  P_(58, S("latrao", "noite"), 0, 10, "medio", "dir", (A) => { for (let i = 0; i < 3; i++) { const id = A.fig(i); A.b({ o: cleroGen(id), id, x: -3.6 + i * 0.7, z: 10 + i * 0.5, clip: "Idle_Talking_Loop", giro: 1.2, expr: "grin" }); } fo(A, FORMOSO, 2.4, 13, { giro: -0.2 }); tremeLuz(A); }, { k: "enemies", cy: 1.6 }),
  P_(59, S("salaoSpoleto", "kl2"), 0, 9.5, "medio", "in", (A) => { trono(A, GUIDO, ID.GUI, 0, 10.2, { clip: "Sitting_Talking_Loop", expr: "grin" }); A.tropa(spoletoGen, 6, -3.5, 3.5, 11, 12.5, 10); }, { k: "powerful", cy: 1.6 }),
  M_(60, (t) => ({ ...ITALIA, zoom: 1.5, cy: 44, reinos: { spoleto: { brilho: t > T(60, "rivalry") ? 0.9 : 0.3 }, leste: { brilho: t > T(60, "rivalry") + 0.5 ? 0.9 : 0 }, papal: { brilho: 0.3 } } }), () => {}, { k: "rivalry" }),
  P_(61, S("palacio", "kl6"), 0, 8.2, "medio", "in", (A) => { fo(A, FORMOSO, 0, 8.6, { giro: Math.PI * 0.9 }); A.b({ o: spoletoGen(A.fig(1)), id: A.fig(1), x: -2.2, z: 9.6, clip: "Idle_Shield_Loop", arma: "banner", bandeira: "spoleto" }); A.b({ o: francoGen(A.fig(2)), id: A.fig(2), x: 2.2, z: 9.6, clip: "Idle_Shield_Loop", arma: "banner", bandeira: "franco" }); }, { k: "side", cy: 1.6 }),
  // ===================== SPOLETO =====================
  P_(62, S("spoleto", "kl5"), 0, 10, "geral", "in", (A) => { titulo(A, "SPOLETO", T(62, "spoleto") - 0.2, 3, VH * 0.2, 120); corvos(A, A.t); }, { d: 44, cy: 19 }),
  P_(63, S("salaoSpoleto", "kl3"), 0, 9.8, "medio", "in", (A) => { trono(A, GUIDO, ID.GUI, 0, 10.2, { expr: "stern" }); guardas(A, [-2.2, 2.2], 10.6, 10, spoletoGen); cartela(A, "GUY III OF SPOLETO", "GUIDO · DUKE, KING, EMPEROR", T(63, "guy") + 0.2, 3.8); }, { cy: 1.6 }),
  P_(64, S("salaoSpoleto", "kl5"), 0, 9, "medio", "dir", (A) => { pp(A, GUIDO, ID.GUI, -0.8, 9, { clip: "Idle_Talking_Loop", giro: 0.7, expr: "grin" }); for (let i = 0; i < 3; i++) pp(A, nobreGen(A.fig(i)), A.fig(i), 0.8 + i * 0.9, 9.4 + (i % 2) * 0.4, { giro: -0.8, clip: i === 1 ? "Yes" : "Idle_Loop", atraso: 0.5 }); }, { k: "ambitious", cy: 1.55 }),
  P_(65, S("salaoSpoleto", "dusk1"), 0, 8.8, "close", "in", (A) => { pp(A, GUIDO, ID.GUI, -0.4, 9, { giro: 0.6, expr: "grin" }); A.s(SPR.almofadaCoroa, 0.6, 1.0, 8.7); brilho(A, 0.6, 1.4, 8.7, 0.6); }, { k: "crown", cy: 1.45 }),
  P_(66, S("campanha", "kl6"), 0, 10, "geral", "dir", (A) => { A.fila(spoletoGen, 12, -8, 10, 1.3, T(66) - 1, 30, 1.5, (i) => ({ arma: i % 4 ? "spear" : "banner", bandeira: "spoleto" })); A.carga(spoletoGen, 5, -14, 13, 2.0, T(66), 60); poeira(A, 12, -12, 12, 0.35); }, { k: "military", cy: 2.1 }),
  P_(67, S("saopedro", "kl1"), 0, 9.4, "medio", "in", (A) => { pp(A, ESTEVAO5, ID.ST5, -0.6, 9.6, { clip: "Interact", atraso: 0.5, giro: 0.8 }); A.pose({ o: GUIDO, id: ID.GUI, x: 0.7, z: 9.3, giro: -1.1, expr: "neutral" }, "Fixing_Kneeling", 1.2); A.s(SPR.coroa, 0.3, 1.78, 9.25); titulo(A, "891 · EMPEROR GUY", T(67) + 0.3, 3, VH * 0.17, 84); }, { k: "emperor", cy: 1.5 }),
  P_(68, S("salaoSpoleto", "crepusculo"), 0, 9, "rosto", "in", (A) => { pp(A, GUIDO, ID.GUI, 0, 9, { expr: "grin", giro: 0.15 }); }, { cy: 1.6 }),
  P_(69, S("salaoSpoleto", "kl7"), 0, 9.2, "medio", "in", (A) => { pp(A, GUIDO, ID.GUI, -0.6, 9.2, { giro: 0.6, clip: "Idle_Talking_Loop", expr: "smile" }); pp(A, LAMBERTO, ID.LAM, 0.6, 9.0, { giro: -0.4, expr: "smile", esc: 0.9 }); titulo(A, "LAMBERT", T(69, "lambert"), 2.4, VH * 0.17, 96); }, { k: "lambert", cy: 1.45 }),
  P_(70, S("saopedro", "kl2"), 0, 9.4, "medio", "in", (A) => { fo(A, FORMOSO, -0.6, 9.6, { clip: "Interact", atraso: 0.4, giro: 0.8 }); A.pose({ o: LAMBERTO, id: ID.LAM, x: 0.6, z: 9.3, giro: -1.1, expr: "smile" }, "Fixing_Kneeling", 1.2); A.s(SPR.coroa, 0.25, 1.68, 9.25); titulo(A, "892 · CO-EMPEROR", T(70) + 0.3, 3, VH * 0.17, 84); }, { k: "crowned", cy: 1.45 }),
  P_(70, S("saopedro", "kl3"), -0.6, 9.6, "close", "in", (A) => { fo(A, FORMOSO, -0.6, 9.6, { clip: "Spell_Simple_Idle_Loop", giro: 0.5 }); }, { at: FL(ID.FOR, 0), cy: 1.55 }),
  P_(71, S("saopedro", "kl5"), 0, 10, "geral", "out", (A) => { fo(A, FORMOSO, -0.6, 10.4, { giro: 0.5 }); pp(A, LAMBERTO, ID.LAM, 0.6, 10.2, { esc: 0.9 }); A.povo(nobreGen, 10, -5, 5, 7.6, 9, 20, (i) => ({ clip: i % 2 ? "Yes" : "Idle_Loop", giro: Math.PI + (hash(i) - 0.5) * 0.6, atraso: hash(i) })); }, { k: "reasonable", cy: 2.0 }),
  P_(72, S("saopedro", "kl6"), 0, 9.6, "close", "in", (A) => { pp(A, GUIDO, ID.GUI, -0.5, 9.6, { giro: 0.4, expr: "laugh" }); pp(A, LAMBERTO, ID.LAM, 0.55, 9.5, { giro: -0.3, expr: "smile", esc: 0.9 }); }, { cy: 1.5 }),
  P_(73, S("saopedro", "dusk1"), 0, 9.6, "close", "in", (A) => { pp(A, AGELTRUDE, ID.AGE, 0, 9.6, { expr: "smile", giro: 0.2 }); titulo(A, "AGELTRUDE", T(73) + 0.4, 2.4, VH * 0.17, 90); }, { cy: 1.5 }),
  P_(74, S("saopedro", "kl7"), 0, 9.6, "medio", "dir", (A) => { fo(A, FORMOSO, -1.0, 9.8, { expr: "smile", giro: 0.3 }); pp(A, GUIDO, ID.GUI, 0.4, 9.6, { expr: "laugh" }); pp(A, AGELTRUDE, ID.AGE, 1.4, 9.9, { expr: "smile", giro: -0.3 }); }, { k: "smiles", cy: 1.55 }),
  P_(75, S("palacio", "noite"), 0, 8, "close", "in", (A) => { fo(A, FORMOSO, 0, 8, { expr: "nervous", giro: 0.3 }); tremeLuz(A, 0.2); vela(A, -0.7, 0.85, 7.6); }, { k: "uncomfortable", cy: 1.5, hum: ["#2a2a4a", 0.2] }),
  M_(76, (t) => ({ ...ITALIA, reinos: { spoleto: { brilho: 0.7, vk: clamp((t - T(76)) / 4) }, papal: { brilho: 0.3, vk: clamp((t - T(76, "influence")) / 3) * 0.7 } }, cidades: [{ n: "spoleto", t0: T(76) }, { n: "rome", t0: T(76) + 0.4 }] })),
  P_(77, S("latraoExt", "cinza"), 0, 11, "geral", "dir", (A, t) => { A.fila(spoletoGen, 6, -8, 11, 1.1, T(77) - 1, 10, 1.7, () => ({ arma: "spear" })); A.povo(povoGen, 6, 3, 8, 14, 17, 40, () => ({ expr: "fear", giro: -1.2 })); }, { k: "territory", cy: 2.0 }),
  P_(78, S("palacio", "lua"), 0, 8, "medio", "fixo", (A) => { A.andar(FORMOSO, ID.FOR, -1.8, 8.4, 1.8, 8.0, T(78) - 0.2, { clip: "Walk_Formal_Loop", expr: "nervous", lookFim: -0.8 }); sombraParede(A, 0, 8.2, 12.6, 4.6, 1.2, 0.3); tremeLuz(A); }, { cy: 1.55 }),
  P_(79, S("spoleto", "tempestade"), 0, 11, "geral", "in", (A) => { relampago(A, [T(79) + 0.8]); }, { d: 44, cy: 19 }),
  P_(80, S("alpes", "neve"), 0, 10, "geral", "dir", (A) => { A.fila(francoGen, 12, -10, 10, 1.1, T(80) - 2, 10, 1.6, (i) => ({ arma: i % 4 ? "spear" : "banner", bandeira: "franco" })); }, { cy: 2.2, wx: ["snow", 220, 0.5] }),
  M_(81, (t) => ({ ...MAPA0, cx: 12, cy: 45.6, zoom: 1.3, reinos: { leste: { brilho: 0.7 }, italia: { brilho: 0.2 }, spoleto: { brilho: 0.3 } }, cidades: [{ n: "regensburg", t0: T(81) }, { n: "rome", t0: T(81) + 0.3 }], setas: [{ de: CIDADES.regensburg, para: CIDADES.rome, t0: T(81, "march"), dur: 2.4, curva: 0.08, cor: "#2a4a9a" }] })),
  P_(82, S("acampamento", "kl6"), 0, 9, "medio", "in", (A) => { A.cavaleiro(ARNULFO, ID.ARN, 0, 9, 0, 3, { giro: 0.25, arma: "sword", expr: "stern" }); A.tropa(francoGen, 6, -5, 5, 11, 13, 20); cartela(A, "ARNULF OF CARINTHIA", "KING OF EAST FRANCIA", T(82, "arnulf") + 0.2, 3.8); }, { cy: 2.1 }),
  P_(83, S("acampamento", "kl7"), 0, 8.4, "close", "in", (A) => { pp(A, ARNULFO, ID.ARN, 0, 8.4, { giro: 0.2, expr: "stern" }); }, { k: "carolingian", cy: 1.55 }),
  P_(84, S("acampamento", "crepusculo"), 0, 9, "geral", "out", (A) => { pp(A, ARNULFO, ID.ARN, 0, 9, { clip: "Sword_Attack", atraso: 0.4, arma: "sword", expr: "shout" }); A.tropa(francoGen, 10, -6, 6, 10.5, 13, 30, (i) => ({ clip: "Sword_Attack", atraso: 0.6 + i * 0.07, arma: "sword", expr: "shout" })); }, { k: "imperial", cy: 1.9 }),
  P_(85, S("palacio", "noite"), 0, 7.8, "medio", "in", (A) => { A.s(SPR.mesaEscriba, 0, 0, 8.2); A.b({ o: FORMOSO, id: ID.FOR, x: -0.4, z: 8.6, y: 0.45, clip: "Sitting_Talking_Loop", sentado: true, expr: "stern" }); vela(A, 0.5, 0.82, 8.0); tremeLuz(A, 0.2); }, { k: "secretly", cy: 1.4 }),
  P_(85, S("palacio", "lua"), 0, 8, "close", "in", (A) => { fo(A, FORMOSO, 0.2, 8, { clip: "Idle_Talking_Loop", giro: 0.6, expr: "stern" }); const id = A.fig(1); A.b({ o: mongeGen(id), id, x: 1.4, z: 8.4, clip: "Yes", atraso: 2.0, giro: -1.0, arma: "scroll" }); vela(A, -0.6, 0.85, 7.7); }, { at: FL(ID.FOR, 1), cy: 1.5 }),
  P_(86, S("campanha", "noite"), 0, 9, "geral", "esq", (A, t) => { A.cavaleiro(mongeGen(A.fig(1)), A.fig(1), 7 - 5 * (t - T(86)), 9, -5, 2, { arma: "scroll" }); }, { cy: 2.0, hum: ["#2a3a6a", 0.2] }),
  M_(87, (t) => ({ ...MAPA0, cx: 12, cy: 45, zoom: 1.3, reinos: { leste: { brilho: 0.6 }, spoleto: { brilho: 0.5, vk: 0.3 }, papal: { brilho: 0.3 } }, setas: [{ de: CIDADES.regensburg, para: CIDADES.spoleto, t0: T(87, "foreign"), dur: 2.2, curva: -0.1, cor: "#2a4a9a" }] })),
  P_(88, S("palacio", "kl3"), 0, 8, "rosto", "in", (A) => { fo(A, FORMOSO, 0, 8, { expr: "sad", giro: 0.25 }); }, { cy: 1.52 }),
  P_(89, S("salaoSpoleto", "kl6"), 0, 9.2, "medio", "in", (A) => { trono(A, LAMBERTO, ID.LAM, 0.7, 9.8, { clip: "Sitting_Talking_Loop", expr: "laugh", giro: -0.3 }); pp(A, GUIDO, ID.GUI, -0.8, 9.2, { expr: "laugh", giro: 0.5 }); }, { k: "control", cy: 1.55 }),
  P_(90, S("palacio", "kf48"), 0, 8.4, "medio", "out", (A) => { fo(A, FORMOSO, 0, 8.6, { giro: Math.PI * 0.85, expr: "neutral" }); luzRaios(A, 0.8, 4, 11, Math.PI / 2 + 0.4, 0.4); poeiraLuz(A, 0.6, 2.5, 10, 2, 4, 30); }, { k: "free", cy: 1.6 }),
  // ===================== ARNULFO =====================
  P_(91, S("alpes", "neve2"), 0, 11, "geral", "dir", (A) => { A.fila(francoGen, 14, -11, 11, 1.2, T(91) - 2, 10, 1.6, (i) => ({ arma: i % 4 ? "spear" : "banner", bandeira: "franco" })); A.cavaleiro(ARNULFO, ID.ARN, -3 + 1.2 * (A.t - T(91)), 9.6, 1.2, 3, { arma: "banner", bandeira: "franco" }); titulo(A, "894", T(91) + 0.3, 2.6, VH * 0.18, 120); }, { cy: 2.3, wx: ["snow", 200, 0.45] }),
  P_(92, S("quarto", "cinza"), 0, 7.5, "medio", "in", (A) => { naCama(A, { ...GUIDO, cara: { morto: true } as any, skin: "#cfc4b0" }, 0, 7.6, { id: ID.GUI }); pp(A, AGELTRUDE, ID.AGE, -1.4, 8.2, { giro: 0.6, expr: "sad" }); pp(A, LAMBERTO, ID.LAM, 1.4, 8.2, { giro: -0.6, expr: "sad", esc: 0.92 }); vela(A, 0.9, 0.9, 7.0); }, { k: "died", cy: 1.5, tr: "escuro" }),
  P_(93, S("salaoSpoleto", "kl1"), 0, 9.8, "medio", "in", (A) => { trono(A, LAMBERTO, ID.LAM, 0, 10.2, { expr: "stern" }); guardas(A, [-2.0, 2.0], 10.6, 10, spoletoGen); }, { k: "imperial", cy: 1.55 }),
  P_(94, S("salaoSpoleto", "crepusculo"), 0, 9, "close", "in", (A) => { pp(A, AGELTRUDE, ID.AGE, 0, 9, { expr: "stern", giro: 0.15 }); cartela(A, "AGELTRUDE", "EMPRESS · MOTHER OF LAMBERT", T(94, "ageltrude") + 0.2, 3.6); }, { cy: 1.5 }),
  P_(95, S("campanha", "kl2"), 0, 10, "geral", "dir", (A) => { A.batalha(6, -8, 8, 9, 12, 40, T(95)); poeira(A, 11, -10, 10, 0.45); }, { cy: 2.0 }),
  P_(96, S("campanha", "outono"), 0, 9, "geral", "esq", (A, t) => { A.cavaleiro(ARNULFO, ID.ARN, 6 - 3 * (t - T(96)), 9, -3, 3, { arma: "banner", bandeira: "franco" }); A.carga(francoGen, 8, 10, 10.5, -3, T(96), 20); titulo(A, "895", T(96) + 0.3, 2.4, VH * 0.18, 120); }, { cy: 2.0 }),
  P_(97, S("muralha", "cinza"), 0, 12, "geral", "in", (A) => { A.tropa(francoGen, 14, -10, 10, 11, 15, 10, (i) => ({ giro: Math.PI + (hash(i) - 0.5) * 0.4 })); titulo(A, "ROME · FEBRUARY 896", T(97, "february"), 3.2, VH * 0.16, 90); }, { k: "rome", d: 14, cy: 3.6 }),
  P_(98, S("muralha", "tempestade"), 0, 16, "geral", "in", (A) => { A.arqueiros(spoletoGen, 5, -8, 8, 22, [0, 8], 10, 1); pp(A, AGELTRUDE, ID.AGE, 0, 20, { y: 10, clip: "Idle_Talking_Loop", expr: "shout" }); }, { k: "resist", d: 18, cy: 8, zs: 20 }),
  P_(98, S("muralha", "kl7"), 0, 12, "geral", "fixo", (A, t) => { for (let i = 0; i < 10; i++) { const id = A.fig(60 + i); A.andar(francoGen(id), id, -6 + i * 1.3, 8 + (i % 2), -2 + i * 0.4, 22, T(98, "managed") - 0.6, { corre: true, arma: "spear", expr: "shout" }); } }, { w: "managed", cy: 2.6, d: 12 }),
  P_(98, S("muralha", "kl5"), 0, 20, "medio", "in", (A) => { pp(A, AGELTRUDE, ID.AGE, 0, 20, { y: 12, clip: "Spell_Simple_Shoot", atraso: 0.3, expr: "shout", giro: 0.1 }); }, { at: FL(ID.AGE), cy: 13.5, d: 6, zs: 20 }),
  P_(99, S("saopedro", "kl5"), 0, 10.6, "geral", "in", (A) => { fo(A, FORMOSO, 0, 11.6, { arma: "pastoral" }); A.s(SPR.almofadaCoroa, -1.0, 1.0, 11.3); brilho(A, -1.0, 1.4, 11.3); A.povo(nobreGen, 10, -5, 5, 8, 9.5, 30, () => ({ giro: Math.PI })); }, { k: "moment", cy: 2.2 }),
  P_(100, S("saopedro", "kl1"), 0, 10, "medio", "in", (A) => { fo(A, FORMOSO, -0.6, 10.2, { clip: "Interact", atraso: 0.6, giro: 0.8 }); A.pose({ o: ARNULFO, id: ID.ARN, x: 0.7, z: 10.0, giro: -1.1, expr: "neutral" }, "Fixing_Kneeling", 1.2); A.s(SPR.coroa, 0.3, 1.78, 9.95); brilho(A, 0.3, 1.9, 9.95, 0.7); cartela(A, "EMPEROR ARNULF", "ST. PETER'S BASILICA · 896", T(100, "emperor") + 0.4, 3.4); }, { k: "crowned", cy: 1.5, tr: "flash" }),
  P_(101, S("saopedro", "kl6"), -0.6, 10.2, "close", "in", (A) => { fo(A, FORMOSO, -0.6, 10.2, { giro: 0.4, expr: "smile" }); }, { cy: 1.55 }),
  M_(102, (t) => ({ ...MAPA0, cx: 12.5, cy: 45, zoom: 1.25, reinos: { leste: { brilho: 0.7 }, spoleto: { brilho: t > T(102, "weakened") ? 0.4 : 0.6, vk: t > T(102, "weakened") ? 0.8 : 0 }, papal: { brilho: 0.5 } }, cidades: [{ n: "rome", t0: T(102, "emperor"), rotulo: "Rome · Emperor Arnulf" }], setas: [{ de: CIDADES.regensburg, para: CIDADES.rome, t0: T(102, "bring"), dur: 1.8, cor: "#2a4a9a" }] })),
  P_(103, S("latraoExt", "kf38"), 0, 12, "geral", "out", (A) => { A.povo(povoGen, 16, -7, 7, 12, 18, 30, (i) => ({ clip: i % 2 ? "Yes" : "Idle_Talking_Loop", expr: "smile" })); }, { k: "worked", cy: 2.4 }),
  P_(104, S("acampamento", "tempestade"), 0, 11, "geral", "in", (A) => { relampago(A, [T(104, "cruel"), T(104, "timing")]); }, { cy: 2.2, tr: "escuro", wx: ["rain", 240, 0.45] }),
  P_(105, S("acampamento", "noite"), 0, 8.6, "medio", "in", (A) => { pp(A, ARNULFO, ID.ARN, 0, 8.6, { clip: "Hit_Chest", atraso: 0.8, expr: "pained", clip2: undefined, depois: "Crouch_Idle_Loop" }); for (let i = 0; i < 2; i++) pp(A, francoGen(A.fig(i)), A.fig(i), i ? 1.4 : -1.4, 9, { giro: i ? -0.8 : 0.8, expr: "fear", clip: "Idle_Loop" }); tremeLuz(A); }, { k: "illness", cy: 1.5 }),
  P_(105, S("quarto", "noite"), 0, 7.5, "medio", "in", (A) => { naCama(A, ARNULFO_DOENTE, 0, 7.6, { id: ID.ARN, expr: "pained" }); pp(A, mongeGen(A.fig(1)), A.fig(1), 1.4, 8.2, { giro: -0.6, expr: "sad", clip: "Idle_No_Loop", atraso: 1 }); titulo(A, "PARALYSIS", T(105, "paralysis"), 2.4, VH * 0.17, 90); }, { w: "paralysis", cy: 1.4 }),
  P_(106, S("acampamento", "cinza"), 0, 9, "geral", "fixo", (A) => { A.tropa(francoGen, 9, -6, 6, 9, 12, 10, () => ({ expr: "sad", clip: "Idle_Loop" })); }, { cy: 1.9, wx: ["rain", 160, 0.35] }),
  P_(107, S("alpes", "neve"), 0, 10, "geral", "esq", (A) => { A.fila(francoGen, 10, 10, 10, -0.9, T(107) - 2, 10, 1.7, () => ({ expr: "sad" })); }, { cy: 2.2, wx: ["snow", 260, 0.5] }),
  P_(108, S("latrao", "cinza"), 0, 12, "geral", "out", (A) => { fo(A, FORMOSO, 0, 12, { expr: "nervous" }); }, { k: "exposed", cy: 2.4, d: 11 }),
  M_(109, (t) => ({ ...MAPA0, cx: 12, cy: 46, zoom: 1.2, reinos: { leste: { brilho: 0.3 }, spoleto: { brilho: 0.7, vk: 0.5 }, papal: { brilho: 0.2 } }, setas: [{ de: CIDADES.rome, para: CIDADES.regensburg, t0: T(109), dur: 2.0, cor: "#2a4a9a", curva: 0.1 }] })),
  P_(110, S("salaoSpoleto", "sangue"), 0, 9, "medio", "in", (A) => { pp(A, AGELTRUDE, ID.AGE, -0.6, 9, { expr: "grin", giro: 0.3 }); pp(A, LAMBERTO, ID.LAM, 0.7, 9.1, { expr: "stern", giro: -0.2, clip: "Idle_FoldArms_Loop" }); }, { k: "alive", cy: 1.5 }),
  P_(111, S("palacio", "cinza"), 0, 8.2, "medio", "in", (A) => { trono(A, FORMOSO, ID.FOR, 0, 8.6, { expr: "sad", giro: 0.2 }); tremeLuz(A); }, { k: "old", cy: 1.4 }),
  P_(112, S("quarto", "lua"), 0, 7.5, "medio", "in", (A) => { naCama(A, { ...FORMOSO, cara: { ...CARA_FOR, morto: true }, skin: "#d8d0c0" }, 0, 7.6); for (let i = 0; i < 3; i++) A.pose({ o: cleroGen(A.fig(i)), id: A.fig(i), x: -1.5 + i * 1.5, z: 8.4, giro: Math.PI, expr: "sad" }, "Fixing_Kneeling", 1.2); vela(A, -0.4, 0.9, 7.0); titulo(A, "APRIL 4, 896", T(112, "april") + 0.2, 3.4, VH * 0.18, 100); tremeLuz(A); }, { k: "died", cy: 1.45, tr: "escuro" }),
  P_(113, S("quarto", "noite"), 0, 7.6, "close", "in", (A) => { naCama(A, { ...FORMOSO, cara: { ...CARA_FOR, morto: true }, skin: "#d8d0c0" }, 0, 7.6); vela(A, -0.4, 0.9, 7.0); }, { cy: 1.0, d: 3.2 }),
  P_(114, S("saopedro", "cinza"), 0, 9.5, "geral", "esq", (A) => { cortejo(A, -5, 5, 9.5, T(114) - 0.5, 10, FORMOSO, mongeGen); A.povo(cleroGen, 6, -5, 5, 12, 13.5, 30, () => ({ expr: "sad", giro: Math.PI })); }, { cy: 2.0 }),
  P_(115, S("cripta", "nublado"), 0, 8.5, "medio", "in", (A) => { poeiraLuz(A, 0, 2.2, 8.5, 2.5, 4, 40); pulsoVermelho(A, T(115, "humiliating"), 2.4, 0.4); }, { k: "humiliating", cy: 1.4 }),
  P_(116, S("cemiterio", "nevoa"), 0, 10, "geral", "in", (A) => { corvos(A, A.t); nevoeiro(A, 0.28); }, { k: "end", cy: 2.0 }),
  P_(117, S("latrao", "noite"), 0, 9, "medio", "in", (A) => { A.s(SPR.tronoMorto, 0, 0, 9.28); cartela(A, "PART II", "THE TRIAL OF A CORPSE", T(117) + 0.2, 3.4); nevoeiro(A, 0.3, "90,90,110"); }, { cy: 1.6, tr: "escuro", faixa: 1 }),
  // ===================== OS SUCESSORES =====================
  P_(118, S("latrao", "kl2"), 0, 10, "medio", "dir", (A) => { for (let i = 0; i < 6; i++) { const id = A.fig(i); A.b({ o: cleroGen(id), id, x: -2.6 + i * 1.05, z: 10 + (i % 2) * 0.7, clip: i % 2 ? "Idle_Talking_Loop" : "Punch_Jab", atraso: hash(id) * 2, giro: (i % 2 ? -1 : 1) * 0.8, expr: i % 2 ? "shout" : "stern" }); } }, { k: "instability", cy: 1.7 }),
  P_(119, S("latrao", "kl6"), 0, 10.4, "medio", "in", (A) => { trono(A, BONIFACIO, ID.BON, 0, 10.6, { expr: "neutral" }); cartela(A, "BONIFACE VI", "896", T(119, "boniface") + 0.1, 3.0); }, { cy: 1.6 }),
  P_(120, S("quarto", "noite"), 0, 7.5, "medio", "in", (A) => { naCama(A, BONIFACIO, 0, 7.6, { id: ID.BON, expr: "pained" }); vela(A, 0.8, 0.9, 7.0); titulo(A, "15 DAYS", T(120, "fifteen"), 3.2, VH * 0.2, 130); }, { k: "fifteen", cy: 1.4 }),
  P_(121, S("quarto", "lua"), 0, 7.6, "close", "in", (A) => { naCama(A, { ...BONIFACIO, cara: { morto: true } as any, skin: "#d0c8b8" }, 0, 7.6, { id: ID.BON }); }, { cy: 1.0, d: 3.2 }),
  P_(122, S("palacio", "kl5"), 0, 8.4, "medio", "in", (A) => { A.s(SPR.mesa, 0, 0, 8.6); A.s(SPR.cesto, -0.4, 0.82, 8.5, { sc: 0.6 }); A.s(SPR.ouro, 0.7, 0.82, 8.5, { sc: 0.5 }); for (let i = 0; i < 3; i++) { const id = A.fig(i); A.b({ o: nobreGen(id), id, x: -1.2 + i * 1.2, z: 9.2, y: 0.48, clip: i === 1 ? "Sitting_Talking_Loop" : "Sitting_Idle_Loop", sentado: true, expr: i === 1 ? "nervous" : "grin" }); } }, { k: "dinner", cy: 1.5 }),
  P_(123, S("latrao", "sangue"), -3.0, 10.4, "medio", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.3, clip: "Sitting_Idle_Loop" }); cartela(A, "STEPHEN VI", "(STEPHEN VII IN OLDER ACCOUNTS)", T(123, "stephen") + 0.2, 4.0); }, { cy: 2.0 }),
  P_(124, S("latrao", "noite"), -3.0, 10.4, "rosto", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.2, clip: "Sitting_Idle_Loop", expr: "grin" }); pulsoVermelho(A, T(124, "interesting"), 1.6, 0.4); }, { cy: 2.08 }),
  P_(125, S("latrao", "kl3"), 0, 10, "medio", "dir", (A) => { A.andar(ESTEVAO, ID.EST, -3, 12, 0.3, 9.6, T(125) - 0.3, { expr: "stern", clip: "Walk_Formal_Loop" }); guardas(A, [-2.6, 2.6], 11.6, 10); }, { k: "random", cy: 1.6 }),
  P_(126, S("palacio", "noite"), 0, 8.4, "medio", "in", (A) => { pp(A, ESTEVAO, ID.EST, -1.1, 8.4, { clip: "Idle_Talking_Loop", giro: 0.8, expr: "grin" }); pp(A, AGELTRUDE, ID.AGE, 0.6, 8.6, { giro: -0.6 }); pp(A, LAMBERTO, ID.LAM, 1.6, 8.9, { giro: -0.6, clip: "Idle_FoldArms_Loop" }); tremeLuz(A); }, { k: "enemies", cy: 1.55 }),
  M_(127, (t) => ({ ...MAPA0, cx: 12.5, cy: 45, zoom: 1.2, reinos: { leste: { brilho: 0, a: 0.1 }, spoleto: { brilho: 0.8 }, papal: { brilho: 0.3, vk: 0.5 } } })),
  P_(128, S("alpes", "neve"), 0, 10, "geral", "in", () => {}, { cy: 2.4, wx: ["snow", 200, 0.5] }),
  P_(129, S("cripta", "cinza"), 0, 8.5, "medio", "in", (A) => { poeiraLuz(A, 0, 2, 8.5, 2.5, 4, 30); }, { cy: 1.4 }),
  P_(130, S("rua", "kl6"), 0, 9, "geral", "esq", (A) => { A.fila(spoletoGen, 7, 6, 9, -1.1, T(130) - 1, 10, 1.6, (i) => ({ arma: i % 3 ? "spear" : "banner", bandeira: "spoleto" })); }, { k: "spoleto", cy: 1.9 }),
  P_(131, S("latraoExt", "kl7"), 0, 11, "geral", "in", (A, t) => { A.cavaleiro(AGELTRUDE, ID.AGE, -1.0, 11, 0, 4, { giro: 0.2 }); A.cavaleiro(LAMBERTO_GUERRA, ID.LAM, 1.2, 11.4, 0, 1, { giro: -0.1, arma: "banner", bandeira: "spoleto" }); A.tropa(spoletoGen, 6, -5, 5, 12.6, 14, 10); }, { k: "influence", cy: 2.1 }),
  P_(132, S("palacio", "sangue"), 0, 8, "rosto", "in", (A) => { pp(A, AGELTRUDE, ID.AGE, 0, 8, { expr: "stern" }); }, { k: "crowned", cy: 1.5 }),
  P_(133, S("salaoSpoleto", "kl3"), 0, 8.6, "close", "in", (A) => { pp(A, LAMBERTO, ID.LAM, 0, 8.6, { expr: "shout", clip: "Punch_Jab", atraso: 0.8 }); }, { k: "arnulf", cy: 1.45 }),
  P_(134, S("palacio", "noite"), 0, 8.6, "medio", "in", (A) => { pp(A, AGELTRUDE, ID.AGE, -1.2, 8.6, { giro: 0.6, expr: "stern" }); pp(A, ESTEVAO, ID.EST, 0, 8.4, { expr: "grin" }); pp(A, LAMBERTO, ID.LAM, 1.2, 8.7, { giro: -0.6, expr: "stern" }); sombraParede(A, 0, 8.4, 12.6, 4.8, 3.2, 0.3); }, { k: "undermine", cy: 1.55 }),
  P_(135, S("palacio", "lua"), 0, 8.2, "close", "in", (A) => { pp(A, ESTEVAO, ID.EST, 0, 8.2, { expr: "stern", giro: 0.3 }); vela(A, 0.7, 0.85, 7.8); }, { cy: 1.55 }),
  P_(136, S("cripta", "noite"), 0, 8, "medio", "in", (A) => { luzRaios(A, 0.4, 3.6, 8.2, Math.PI / 2 + 0.2, 0.2); }, { k: "buried", cy: 1.3 }),
  P_(137, S("latrao", "cinza"), 0, 20, "medio", "in", () => {}, { cy: 2.4, d: 6, zs: 20 }),
  P_(138, S("palacio", "kl2"), 0, 8.6, "medio", "dir", (A) => { A.s(SPR.tronoMorto, 0, 0, 9.0); }, { k: "apologize", cy: 1.5 }),
  P_(139, S("salaoSpoleto", "kl7"), 0, 9.4, "medio", "in", (A) => { pp(A, AGELTRUDE, ID.AGE, -0.5, 9.4, { clip: "Idle_No_Loop", atraso: 0.5, giro: 0.3 }); pp(A, LAMBERTO, ID.LAM, 0.7, 9.5, { expr: "stern", giro: -0.3 }); }, { k: "punished", cy: 1.5 }),
  P_(140, S("latrao", "tempestade"), -3.0, 10.4, "rosto", "in", (A) => { est(A, -3.0, 10.4, { pe: true, clip: "Idle_Loop", giro: 0.2, expr: "grin" }); relampago(A, [T(140, "could") + 0.15]); }, { cy: 2.05, zs: 9.8, tr: "flash" }),
  P_(141, S("latrao", "noite"), 0, 9, "medio", "in", (A) => { A.s(SPR.tronoMorto, 0, 0, 9.28); nevoeiro(A, 0.35, "90,90,120"); moscas(A, 0, 1.4, 9.1, 6); }, { k: "disturbing", cy: 1.6 }),
  // ===================== A EXUMAÇÃO =====================
  P_(142, S("palacio", "kl1"), 0, 8.4, "medio", "in", (A) => { pp(A, ESTEVAO, ID.EST, -0.8, 8.4, { clip: "Spell_Simple_Shoot", atraso: 1.2, giro: 0.8, expr: "stern" }); for (let i = 0; i < 3; i++) pp(A, cleroGen(A.fig(i)), A.fig(i), 0.8 + i * 0.8, 8.9 + (i % 2) * 0.4, { giro: -1.0, clip: "Yes", atraso: 2 + i * 0.3 }); titulo(A, "JANUARY 897", T(142, "beginning") + 0.2, 3, VH * 0.18, 96); }, { k: "organize", cy: 1.55 }),
  P_(143, S("scriptorium", "kl3"), 0, 8, "medio", "in", (A) => { A.s(SPR.mesaEscriba, 0, 0, 8.3); for (let i = 0; i < 2; i++) A.b({ o: cleroGen(A.fig(i)), id: A.fig(i), x: -0.7 + i * 1.4, z: 8.8, y: 0.45, clip: "Sitting_Talking_Loop", sentado: true, expr: "stern" }); A.s(SPR.pergaminho, 0, 0.82, 8.2, { sc: 0.6 }); }, { k: "investigate", cy: 1.4 }),
  P_(144, S("palacio", "noite"), 0, 8.2, "rosto", "in", (A) => { pp(A, ESTEVAO, ID.EST, 0, 8.2, { expr: "grin", giro: -0.2 }); tremeLuz(A, 0.2); }, { cy: 1.55 }),
  P_(145, S("latrao", "kl5"), -2.0, 10.2, "medio", "in", (A) => { est(A, -3.0, 10.4, { pe: true, giro: 1.1, clip: "Spell_Simple_Shoot", atraso: 0.5 }); A.s(SPR.tronoMorto, 0, 0, 9.28); }, { k: "himself", cy: 1.8, d: 6 }),
  P_(146, S("cripta", "noite"), 0, 8.5, "medio", "in", (A) => { titulo(A, "DEAD FOR 9 MONTHS", T(146, "nine"), 3.0, VH * 0.18, 90); poeiraLuz(A, 0, 2, 8.4, 2, 3, 30); }, { k: "months", cy: 1.35 }),
  P_(147, S("cripta", "cinza"), 0, 8, "medio", "in", (A) => { const ids = [ID.COV, A.fig(1), A.fig(2)]; ids.forEach((id, i) => A.b({ o: coveiroGen(id + 3), id, x: -1.3 + i * 1.3, z: 8.2 + (i % 2) * 0.5, clip: i === 1 ? "Push_Loop" : i === 2 ? "Idle_Lantern_Loop" : "Idle_Loop", arma: i === 2 ? "lantern" : i === 0 ? "shovel" : null, giro: (1 - i) * 0.5, expr: "fear" })); }, { k: "grave", cy: 1.5 }),
  P_(147, S("cripta", "nublado"), -1.3, 8.2, "close", "in", (A) => { A.b({ o: coveiroGen(ID.COV + 3), id: ID.COV, x: -1.3, z: 8.2, clip: "Idle_Loop", arma: "shovel", giro: 0.3, expr: "fear" }); }, { at: FL(ID.COV), cy: 1.5 }),
  P_(148, S("palacio", "kl6"), 0, 8.2, "medio", "dir", (A) => { A.s(SPR.mesaEscriba, 0.6, 0, 8.4); A.b({ o: mongeGen(A.fig(1)), id: A.fig(1), x: 0.8, z: 8.9, y: 0.45, clip: "Sitting_Idle_Loop", sentado: true, expr: "fear" }); pp(A, ESTEVAO, ID.EST, -1.2, 8.2, { clip: "Idle_Talking_Loop", giro: 0.9, expr: "stern" }); }, { k: "instructions", cy: 1.5 }),
  P_(149, S("cripta", "noite"), 0, 8, "geral", "dir", (A) => { for (let i = 0; i < 3; i++) { const id = A.fig(i); A.andar(coveiroGen(id), id, -2 + i * 0.6, 4 + i, -0.6 + i * 0.9, 9 + i * 0.5, T(149) - 0.8, { arma: i === 1 ? "lantern" : "torch", clip: "Walk_Loop", expr: "fear" }); } }, { cy: 1.6 }),
  P_(150, S("cripta", "kl1"), 0, 8.2, "medio", "in", (A) => { deitado(A, CADAVER_NU, 0, 8.3); for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: coveiroGen(id), id, x: i ? 1.2 : -1.2, z: 8.6, clip: "PickUp_Table", atraso: 0.1, giro: i ? -1.2 : 1.2, expr: "fear" }); } moscas(A, 0, 0.6, 8.2, 7); }, { cy: 1.3 }),
  P_(151, S("capela", "nublado"), 0, 8.6, "medio", "in", (A) => { A.s(SPR.mesa, 0, 0, 8.8); deitado(A, CADAVER_NU, 0, 8.6, { y: 0.8 }); for (let i = 0; i < 2; i++) pp(A, mongeGen(A.fig(i)), A.fig(i), i ? 1.6 : -1.6, 9.2, { clip: "Interact", atraso: 0.3 + i * 0.4, giro: i ? -1.1 : 1.1, expr: "fear" }); vela(A, -1, 0.02, 8.0); }, { k: "proceeding", cy: 1.5 }),
  P_(152, S("capela", "kl2"), 0, 8.6, "medio", "in", (A) => { A.s(SPR.vestes, -0.2, 0, 8.4); deitado(A, CADAVER, 0, 8.6, { y: 0.8 }); A.s(SPR.mesa, 0, 0, 8.8); pp(A, mongeGen(A.fig(1)), A.fig(1), -1.5, 9.2, { clip: "Interact", atraso: 0.3, giro: 1.1, expr: "fear" }); }, { k: "dressed", cy: 1.5 }),
  P_(153, S("capela", "kl3"), 0, 9, "close", "in", (A) => { cad(A, 0, 9, { semTrono: false }); pp(A, mongeGen(A.fig(1)), A.fig(1), 1.1, 9.2, { clip: "Interact", atraso: 0.2, giro: -1.2, expr: "nervous" }); }, { k: "dress", cy: 1.5 }),
  P_(154, S("rua", "noite"), 0, 9, "geral", "esq", (A) => { cortejo(A, 6, -5, 9, T(154) - 0.4, 10, CADAVER, guardaGen); nevoeiro(A, 0.3, "100,110,140"); }, { k: "removed", cy: 1.9 }),
  P_(154, S("latraoExt", "noite"), 0, 14, "geral", "in", (A) => { cortejo(A, -4, 2, 14, T(154, "taken") - 0.4, 20, CADAVER, guardaGen); }, { w: "taken", cy: 2.4, d: 12 }),
  P_(155, S("latraoExt", "kl2"), 0, 14, "drone", "voa", () => {}, { d: 28, cy: 16 }),
  P_(156, S("latrao", "kl6"), 0, 12, "geral", "in", (A) => { luzRaios(A, 1.5, 9, 12, Math.PI / 2 + 0.3, 0.35); poeiraLuz(A, 1, 3, 12, 3, 6, 40); cartela(A, "ARCHBASILICA OF ST. JOHN LATERAN", "THE POPE'S OWN CATHEDRAL", T(156, "archbasilica") + 0.3, 4.2); }, { cy: 2.4 }),
  P_(157, S("latrao", "kl1"), 0, 19, "medio", "in", (A) => { luzRaios(A, 0, 6, 19, Math.PI / 2, 0.3); }, { k: "authority", cy: 2.4, d: 6.5, zs: 19 }),
  P_(158, S("latrao", "kl7"), 0, 10.5, "geral", "dir", (A) => { for (let i = 0; i < 4; i++) { const id = A.fig(i); A.b({ o: cleroGen(id), id, x: -3 + i * 2, z: 10.5 + (i % 2), clip: i % 2 ? "Walk_Carry_Loop" : "Interact", atraso: i * 0.3, giro: (i % 2 ? 1 : -1) * 1.2, expr: "nervous" }); } A.s(SPR.banco, 2.8, 0, 11.2); A.s(SPR.catedra, -3, 0, 10.7); }, { k: "unbelievable", cy: 1.9 }),
  P_(159, S("latrao", "kl2"), 0, 9, "close", "in", (A) => { cad(A, 0, 9); brilho(A, 0, 1.4, 8.9, 0.6, 0.35); }, { k: "vestments", cy: 1.45 }),
  P_(160, S("latrao", "kl3"), 0, 9, "medio", "out", (A) => { cad(A, 0, 9); for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: guardaGen(id), id, x: i ? 1.2 : -1.2, z: 9.3, clip: "Interact", atraso: 0.2, giro: i ? -1.2 : 1.2, expr: "fear" }); } }, { k: "throne", cy: 1.5 }),
  P_(161, S("latrao", "kl5"), 0, 11, "geral", "dir", (A, t) => { A.fila(cleroGen, 8, -9, 12.5, 0.9, T(161) - 3, 50, 1.4, () => ({ expr: "stern" })); bancada(A, 3, 11, 3, 10, -1.0); bancada(A, -1.5, 13.4, 3, 20, 0.2); cad(A, 0, 9); }, { k: "assembled", cy: 2.0 }),
  P_(162, S("latrao", "kl7"), -3.0, 10.4, "medio", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.8 }); guardas(A, [-4.4, -1.8], 11.6, 10); }, { k: "presided", cy: 1.9 }),
  P_(162, S("latrao", "sangue"), -1.6, 9.8, "medio", "dir", (A) => { sinodo(A, { est: { pe: true, clip: "Spell_Simple_Shoot", atraso: 0.4 } }); }, { at: FL(ID.EST, 1), cy: 1.8, d: 6.4 }),
  P_(163, S("latrao", "kl1"), 0, 10, "geral", "in", (A) => { sinodo(A); }, { k: "front", cy: 2.1 }),
  P_(164, S("latrao", "noite"), 0, 9, "close", "in", (A) => { cad(A, 0, 9); }, { cy: 1.5 }),
  P_(165, S("latrao", "crepusculo"), 0, 9, "rosto", "in", (A) => { cad(A, 0, 9); }, { cy: 1.6, d: 3 }),
  P_(166, S("latrao", "kl2"), 0.6, 9.1, "close", "esq", (A) => { cad(A, 0, 9); A.b({ o: DIACONO, id: ID.DIA, x: 1.2, z: 8.8, clip: "Idle_Loop", giro: -0.8, expr: "nervous" }); }, { k: "explain", cy: 1.5 }),
  P_(167, S("latrao", "kl6"), 0, 9, "close", "in", (A) => { cad(A, 0, 9); moscas(A, 0.1, 1.6, 8.9, 14); }, { k: "interested", cy: 1.55 }),
  P_(168, S("latrao", "tempestade"), 0, 10, "geral", "out", (A) => { sinodo(A, { luz: false }); relampago(A, [T(168, "corpse") - 0.05]); }, { k: "corpse", cy: 2.1, tr: "flash" }),
  P_(169, S("latrao", "sangue"), 0, 10, "multi", "in", (A) => { sinodo(A); cartela(A, "THE CADAVER SYNOD", "JANUARY 897", T(169) + 0.3, 3.6); }, { d: 13, cy: 3.6, fov: 50, faixa: 1 }),
  P_(170, S("latrao", "kl3"), 0, 9.6, "medio", "esq", (A) => { sinodo(A, { dia: false }); titulo(A, "DEAD: 9 MONTHS", T(170, "dead"), 2.6, VH * 0.17, 80); }, { cy: 1.7, d: 6 }),
  P_(171, S("latrao", "crepusculo"), -3.0, 10.4, "baixo", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.5 }); }, { cy: 0.95, d: 4.4 }),
  // ===================== AS ACUSAÇÕES =====================
  P_(172, S("latrao", "kl5"), -3.0, 10.4, "medio", "in", (A) => { est(A, -3.0, 10.4, { pe: true, clip: "Idle_Loop", arma: "scroll", giro: 0.6, expr: "stern" }); }, { k: "charges", cy: 1.9 }),
  P_(173, S("latrao", "kl6"), -1.5, 9.8, "medio", "dir", (A) => { sinodo(A, { est: { pe: true, clip: "Idle_Talking_Loop", arma: "scroll" } }); }, { cy: 1.8, d: 6.5 }),
  P_(174, S("porto", "kl3"), 0, 8, "medio", "in", (A) => { fo(A, FORMOSO_BISPO, 0, 8, { arma: "pastoral" }); }, { k: "career", cy: 1.55, sepia: true }),
  P_(175, S("porto", "nevoa"), 0, 9, "geral", "in", (A) => { A.andar(FORMOSO_BISPO, ID.FOR, -2, 10, 0.5, 9, T(175) - 0.3, { arma: "pastoral" }); titulo(A, "PORTO", T(175, "porto"), 2.4, VH * 0.18, 110); }, { cy: 1.9, sepia: true }),
  M_(176, (t) => ({ ...ITALIA, zoom: 2.6, cx: 12.4, cy: 42, cidades: [{ n: "porto", t0: T(176) }, { n: "rome", t0: T(176) + 0.3 }], setas: [{ de: CIDADES.porto, para: CIDADES.rome, t0: T(176, "leaving"), dur: 1.4, curva: 0.3 }] })),
  P_(177, S("latrao", "kl7"), 0, 9.6, "medio", "in", (A) => { trono(A, JOAO8, ID.JO8, -1.6, 10.4, { giro: 0.7, clip: "Sitting_Talking_Loop", expr: "shout" }); fo(A, FORMOSO_BISPO, 1.0, 9.2, { giro: -0.8, expr: "sad" }); }, { k: "john", cy: 1.6, sepia: true }),
  P_(178, S("latrao", "kl1"), -1.4, 9.6, "medio", "in", (A) => { sinodo(A, { est: { pe: true, clip: "Spell_Simple_Shoot", atraso: 0.2 } }); }, { k: "unworthy", cy: 1.8, d: 5.8 }),
  P_(179, S("latrao", "kl2"), 2.4, 11.6, "medio", "esq", (A) => { bancada(A, 3.1, 10.8, 3, 10, -0.6, (i) => ({ clip: "Sitting_Talking_Loop", giro: i === 1 ? 0.8 : -1.3, expr: "nervous" })); bancada(A, 1.5, 13.0, 4, 20, -0.35, () => ({ expr: "nervous" })); }, { k: "invalid", cy: 1.5 }),
  P_(180, S("latrao", "noite"), -3.0, 10.4, "close", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.4, expr: "grin" }); }, { cy: 2.05 }),
  P_(181, S("saopedro", "kl6"), 0, 10, "medio", "in", (A) => { fo(A, FORMOSO, -0.6, 10.2, { clip: "Interact", atraso: 0.3, giro: 0.8 }); A.pose({ o: ARNULFO, id: ID.ARN, x: 0.7, z: 10.0, giro: -1.1 }, "Fixing_Kneeling", 1.2); A.s(SPR.coroa, 0.3, 1.78, 9.95); }, { k: "emperors", cy: 1.5, sepia: true }),
  P_(181, S("capela", "kl5"), 0, 9, "medio", "in", (A) => { fo(A, FORMOSO, 0.8, 9.4, { clip: "Spell_Simple_Idle_Loop", giro: -0.7 }); A.pose({ o: cleroGen(A.fig(1)), id: A.fig(1), x: -0.6, z: 9.0, giro: 1.0 }, "Fixing_Kneeling", 1.2); }, { w: "appointed", cy: 1.4, sepia: true }),
  M_(182, (t) => ({ ...MAPA0, zoom: 0.9, reinos: { leste: { brilho: 0.6 }, italia: { brilho: 0.6 }, spoleto: { brilho: 0.6 }, papal: { brilho: 0.8 }, bulgaria: { brilho: 0.5 } } })),
  P_(183, S("latrao", "sangue"), -3.0, 10.4, "rosto", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.25, expr: "grin" }); pulsoVermelho(A, T(183, "everything"), 1.6, 0.4); }, { cy: 2.08 }),
  P_(184, S("latrao", "kl3"), 0, 10, "geral", "dir", (A) => { sinodo(A, { est: { clip: "Sitting_Talking_Loop" } }); carimbo(A, "A WEAPON DISGUISED AS A TRIAL", T(184, "weapon"), VW * 0.5, VH * 0.2, -0.05, 64); }, { cy: 2.0 }),
  P_(185, S("latrao", "noite"), 0, 9, "medio", "in", (A) => { cad(A, 0, 9); pp(A, AGELTRUDE, ID.AGE, 3.2, 12.6, { giro: -0.6, expr: "grin" }); }, { k: "symbol", cy: 1.55 }),
  P_(186, S("latrao", "kl5"), 0, 9.5, "medio", "dir", (A) => { sinodo(A, { dia: false }); }, { k: "detail", cy: 1.8, d: 6.4 }),
  P_(187, S("latrao", "kl6"), 1.5, 9.6, "medio", "in", (A) => { cad(A, 0, 9); const id = A.fig(1); A.b({ o: guardaGen(id), id, x: 2.6, z: 9.4, clip: "Push_Loop", giro: -1.3, expr: "stern" }); A.andar(DIACONO, ID.DIA, 2.2, 9.2, 1.2, 8.8, T(187) + 0.2, { expr: "fear", lookFim: -0.6 }); }, { k: "defender", cy: 1.55 }),
  P_(188, S("latrao", "kl7"), 0.6, 8.9, "medio", "in", (A) => { cad(A, 0, 9); A.b({ o: DIACONO, id: ID.DIA, x: 1.2, z: 8.8, clip: "Idle_Loop", giro: -0.7, expr: "fear" }); }, { k: "deacon", cy: 1.5 }),
  P_(189, S("latrao", "noite"), 1.2, 8.8, "rosto", "in", (A) => { A.b({ o: DIACONO, id: ID.DIA, x: 1.2, z: 8.8, clip: "Idle_Loop", giro: -0.3, expr: "nervous" }); }, { cy: 1.55 }),
  P_(190, S("latrao", "kl1"), 0.6, 8.9, "close", "esq", (A) => { cad(A, 0, 9); A.b({ o: DIACONO, id: ID.DIA, x: 1.2, z: 8.8, clip: "Idle_Loop", giro: -1.4, expr: "fear" }); }, { k: "defending", cy: 1.5 }),
  P_(191, S("latrao", "kl2"), 0, 9, "rosto", "in", (A) => { cad(A, 0, 9); }, { cy: 1.6, d: 3.2 }),
  P_(192, S("latrao", "kl3"), 0, 9, "close", "dir", (A) => { cad(A, 0, 9); }, { cy: 1.5 }),
  P_(193, S("latrao", "kl5"), 0.6, 8.9, "close", "in", (A) => { cad(A, 0, 9); A.b({ o: DIACONO, id: ID.DIA, x: 1.2, z: 8.8, clip: "Idle_No_Loop", atraso: 0.2, giro: -1.2, expr: "nervous" }); }, { cy: 1.5 }),
  P_(194, S("latrao", "kl6"), 0.6, 8.9, "medio", "in", (A) => { cad(A, 0, 9); A.b({ o: DIACONO, id: ID.DIA, x: 0.75, z: 8.85, clip: "Crouch_Idle_Loop", giro: -1.6, expr: "nervous" }); }, { k: "defense", cy: 1.3 }),
  P_(194, S("latrao", "crepusculo"), 1.2, 8.8, "close", "in", (A) => { A.b({ o: DIACONO, id: ID.DIA, x: 1.2, z: 8.8, clip: "Idle_Talking_Loop", giro: -0.5, expr: "nervous" }); cad(A, 0, 9.3, { mosca: false }); }, { at: FL(ID.DIA), cy: 1.55 }),
  P_(195, S("latrao", "kl7"), 1.2, 8.8, "medio", "out", (A) => { A.b({ o: DIACONO, id: ID.DIA, x: 1.2, z: 8.8, clip: "Idle_No_Loop", giro: 0.1, expr: "sad" }); cad(A, 0, 9); }, { k: "worst", cy: 1.55 }),
  P_(196, S("latrao", "sangue"), -3.0, 10.4, "baixo", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.7, clip: "Sitting_Talking_Loop", expr: "stern" }); }, { k: "condemned", cy: 1.0, d: 4.6 }),
  P_(197, S("latrao", "kl1"), -1.2, 9.6, "medio", "dir", (A) => { cad(A, 0, 9); A.b({ o: ESTEVAO, id: ID.EST, x: -1.3, z: 9.2, clip: "Spell_Simple_Shoot", atraso: 0.4, giro: 1.3, expr: "shout" }); }, { k: "questioning", cy: 1.6 }),
  P_(198, S("latrao", "kl2"), -1.3, 9.2, "close", "in", (A) => { A.b({ o: ESTEVAO, id: ID.EST, x: -1.3, z: 9.2, clip: "Idle_Talking_Loop", giro: 1.0, expr: "shout" }); }, { k: "porto", cy: 1.6 }),
  P_(198, S("latrao", "tempestade"), -0.6, 9.2, "medio", "in", (A) => { cad(A, 0, 9); A.b({ o: ESTEVAO, id: ID.EST, x: -1.2, z: 9.0, clip: "Spell_Simple_Shoot", atraso: 0.5, giro: 1.4, expr: "shout" }); relampago(A, [FL(ID.EST, 2) + 3.2]); }, { at: FL(ID.EST, 2), cy: 1.6 }),
  P_(199, S("scriptorium", "nublado"), 0, 8, "medio", "in", (A) => { A.s(SPR.mesaEscriba, 0, 0, 8.3); A.b({ o: MONGE, id: ID.MON, x: -0.4, z: 8.8, y: 0.45, clip: "Sitting_Talking_Loop", sentado: true, expr: "neutral" }); vela(A, 0.6, 0.82, 8.1); titulo(A, "LATER ACCOUNTS: AUXILIUS · LIUTPRAND", T(199, "dialogue"), 3.8, VH * 0.17, 60); }, { k: "cautiously", cy: 1.4, sepia: true }),
  P_(200, S("latrao", "kl3"), 0, 10, "geral", "in", (A) => { sinodo(A); }, { k: "outcome", cy: 2.1 }),
  P_(201, S("latrao", "sangue"), -1.6, 9.8, "medio", "in", (A) => { sinodo(A, { est: { pe: true, clip: "Spell_Simple_Shoot", atraso: 0.2 } }); }, { k: "guilty", cy: 1.8, d: 6 }),
  P_(201, S("latrao", "kl5"), 0, 9, "close", "in", (A) => { cad(A, 0, 9); carimbo(A, "GUILTY", FL(ID.EST, 3) + 0.5, VW * 0.5, VH * 0.42, -0.1, 150); pulsoVermelho(A, FL(ID.EST, 3) + 0.4, 1.8, 0.6); }, { at: FL(ID.EST, 3), cy: 1.5, tr: "flash" }),
  P_(202, S("latrao", "kl6"), 0, 9, "medio", "out", (A) => { cad(A, 0, 9); carimbo(A, "INVALID", T(202, "invalid"), VW * 0.68, VH * 0.3, 0.12, 120); }, { cy: 1.55 }),
  P_(203, S("palacio", "noite"), 0, 8, "medio", "in", (A) => { fogo(A, 0, 0.9, 8.4, 0.7, 3); for (let i = 0; i < 2; i++) pp(A, cleroGen(A.fig(i)), A.fig(i), i ? 1.2 : -1.2, 8.6, { clip: "OverhandThrow", atraso: 0.6 + i * 0.8, arma: "scroll", giro: i ? -1.1 : 1.1, expr: "grin" }); }, { k: "annulled", cy: 1.4 }),
  P_(204, S("latrao", "kl7"), 2.0, 11.8, "medio", "dir", (A) => { bancada(A, 3.1, 10.8, 3, 10, -1.1, () => ({ expr: "shock", clip: "Sitting_Idle_Loop" })); bancada(A, 1.5, 13.0, 4, 20, -0.35, () => ({ expr: "fear" })); }, { k: "orders", cy: 1.5 }),
  // ===================== AS CONSEQUÊNCIAS =====================
  P_(205, S("latraoExt", "cinza"), 0, 12, "geral", "out", (A) => { A.povo(povoGen, 14, -7, 7, 12, 18, 10, () => ({ expr: "fear" })); }, { cy: 2.3 }),
  P_(206, S("capela", "kl6"), 0, 9.4, "medio", "in", (A) => { pp(A, cleroGen(A.fig(1)), A.fig(1), 0, 9.6, { clip: "Spell_Simple_Idle_Loop", expr: "neutral" }); }, { k: "priest", cy: 1.5 }),
  P_(207, S("capela", "kl7"), 0, 9, "medio", "dir", (A) => { pp(A, cleroGen(A.fig(1)), A.fig(1), 0.8, 9.6, { clip: "Spell_Simple_Idle_Loop", giro: -0.7, expr: "smile" }); for (let i = 0; i < 3; i++) A.pose({ o: povoGen(A.fig(i + 3)), id: A.fig(i + 3), x: -1.6 + i * 0.9, z: 9.0, giro: 1.0, expr: "neutral" }, "Fixing_Kneeling", 1.2); }, { k: "serving", cy: 1.45 }),
  P_(208, S("capela", "kl1"), 0, 9.2, "medio", "in", (A) => { pp(A, cleroGen(A.fig(1)), A.fig(1), 0.6, 9.4, { clip: "Hit_Chest", atraso: 1.5, giro: -0.9, expr: "shock", depois: "Idle_No_Loop" }); const id = A.fig(2); A.andar(guardaGen(id), id, -3, 9.6, -0.8, 9.2, T(208) - 0.3, { arma: "scroll", expr: "stern", lookFim: 1.2 }); }, { k: "declaring", cy: 1.5 }),
  P_(209, S("capela", "kl2"), 0.6, 9.4, "rosto", "in", (A) => { pp(A, cleroGen(A.fig(1)), A.fig(1), 0.6, 9.4, { expr: "shock" }); }, { cy: 1.55 }),
  P_(210, S("capela", "kl3"), 0.6, 9.4, "close", "esq", (A) => { pp(A, cleroGen(A.fig(1)), A.fig(1), 0.6, 9.4, { expr: "fear", clip: "Idle_No_Loop" }); }, { cy: 1.5 }),
  P_(211, S("rua", "kl5"), 0, 9, "geral", "in", (A) => { A.povo(povoGen, 12, -4, 4, 9, 13, 30, (i) => ({ clip: i % 2 ? "Idle_Talking_Loop" : "Idle_No_Loop", expr: "fear", atraso: hash(i) })); }, { k: "ceremonies", cy: 1.8 }),
  M_(212, (t) => ({ ...MAPA0, zoom: 0.95, reinos: { papal: { brilho: 0.8, vk: clamp((t - T(212)) / 3) } }, cidades: [{ n: "rome", t0: T(212), sangue: T(212, "crisis") }] })),
  P_(213, S("latrao", "sangue"), -3.0, 10.4, "medio", "in", (A) => { est(A, -3.0, 10.4, { pe: true, clip: "Idle_Loop", giro: 0.9, expr: "stern" }); }, { k: "finished", cy: 1.9 }),
  P_(214, S("latrao", "noite"), -1.6, 9.8, "medio", "dir", (A) => { sinodo(A, { est: { pe: true, clip: "Spell_Simple_Shoot", atraso: 0.4 } }); }, { k: "punishment", cy: 1.8, d: 6 }),
  P_(214, S("latrao", "kl6"), -3.0, 10.4, "close", "in", (A) => { est(A, -3.0, 10.4, { pe: true, clip: "Idle_Talking_Loop", giro: 0.8, expr: "shout" }); pulsoVermelho(A, FL(ID.EST, 4) + 1.0, 2.0, 0.55); }, { at: FL(ID.EST, 4), cy: 2.05, zs: 9.8 }),
  P_(215, S("latrao", "kl7"), 0, 9, "medio", "in", (A) => { cad(A, 0, 9, { nu: A.t > T(215, "removed") + 0.6 }); for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: guardaGen(id), id, x: i ? 1.2 : -1.2, z: 9.2, clip: i ? "PickUp_Table" : "OverhandThrow", atraso: 0.2 + i * 0.5, giro: i ? -1.2 : 1.2, expr: "grin" }); } if (A.t > T(215, "removed") + 0.6) A.s(SPR.vestes, -1.6, 0, 8.6); }, { k: "removed", cy: 1.5 }),
  P_(216, S("latrao", "sangue"), 0, 9, "close", "in", (A) => { cad(A, 0, 9, { nu: true }); A.b({ o: guardaGen(A.fig(1)), id: A.fig(1), x: 1.0, z: 8.9, clip: "Idle_Loop", arma: "seax", giro: -1.2, expr: "grin" }); pulsoVermelho(A, T(216, "mutilation"), 2.0, 0.6); }, { k: "mutilation", cy: 1.45, tr: "escuro" }),
  P_(217, S("latrao", "noite"), 0.5, 8.9, "close", "in", (A) => { cad(A, 0, 9, { nu: true }); A.b({ o: guardaGen(A.fig(1)), id: A.fig(1), x: 1.0, z: 8.9, clip: "Sword_Attack", atraso: 1.2, arma: "seax", giro: -1.3, expr: "grin" }); sangue(A, 0.45, 0.9, 8.85, T(217) + 2.2, 6); if (A.t > T(217) + 2.2) A.s(SPR.dedos, 0.5, 0.01, 8.6); escurece(A, 0.15); }, { k: "fingers", cy: 1.2 }),
  P_(218, S("latrao", "kl1"), 0.5, 8.6, "close", "in", (A) => { A.s(SPR.dedos, 0.5, 0.01, 8.6, { sc: 2.2 }); vela(A, 1.0, 0.02, 8.9); }, { cy: 0.45, d: 2.4, zs: 8.6 }),
  P_(219, S("saopedro", "kl2"), 0, 10, "medio", "in", (A) => { fo(A, FORMOSO, 0, 10, { clip: "Spell_Simple_Idle_Loop", expr: "neutral" }); halo(A, 0.25, 1.4, 9.9, 0.3); }, { k: "fingers", cy: 1.55, sepia: true }),
  P_(220, S("latraoExt", "kl3"), 0, 11, "geral", "in", (A) => { fo(A, FORMOSO, 0, 11.6, { clip: "Spell_Simple_Idle_Loop" }); A.povo(povoGen, 12, -5, 5, 8, 10, 10, () => ({ clip: "Fixing_Kneeling", t: 1.2, loop: false, giro: Math.PI } as any)); }, { cy: 2.0, sepia: true }),
  P_(221, S("saopedro", "kl5"), 0, 10, "medio", "in", (A) => { fo(A, FORMOSO, -0.6, 10.2, { clip: "Interact", atraso: 0.2, giro: 0.8 }); A.pose({ o: LAMBERTO, id: ID.LAM, x: 0.7, z: 10.0, giro: -1.1 }, "Fixing_Kneeling", 1.2); A.s(SPR.coroa, 0.3, 1.68, 9.95); }, { cy: 1.5, sepia: true }),
  P_(222, S("saopedro", "kl6"), 0, 11.4, "medio", "in", (A) => { trono(A, FORMOSO, ID.FOR, 0, 11.4); halo(A, 0, 2.05, 11.6, 0.3); }, { k: "power", cy: 1.75, sepia: true }),
  P_(223, S("latrao", "sangue"), 0.5, 8.9, "close", "in", (A) => { cad(A, 0, 9, { nu: true }); A.b({ o: guardaGen(A.fig(1)), id: A.fig(1), x: 1.0, z: 8.9, clip: "Sword_Attack", atraso: 0.6, arma: "seax", giro: -1.3, expr: "grin" }); pulsoVermelho(A, T(223, "cut"), 1.6, 0.6); escurece(A, 0.2); }, { k: "cut", cy: 1.2, tr: "flash" }),
  P_(224, S("latrao", "kl2"), 0, 10, "geral", "dir", (A) => { sinodo(A, { nu: true, dia: false }); }, { cy: 2.1 }),
  P_(225, S("latraoExt", "kl5"), 0, 12, "geral", "in", (A) => { cortejo(A, -2, 4, 12, T(225) - 0.4, 10, CADAVER_NU, guardaGen); A.povo(povoGen, 12, -7, 7, 13.5, 17, 30, (i) => ({ clip: i % 3 ? "Idle_Talking_Loop" : "Punch_Jab", atraso: hash(i), expr: i % 2 ? "laugh" : "fear" })); }, { k: "humiliation", cy: 2.1 }),
  P_(226, S("latrao", "noite"), 0, 9, "rosto", "in", (A) => { cad(A, 0, 9, { nu: true }); }, { cy: 1.6, d: 3.2 }),
  P_(227, S("cemiterio", "cinza"), 0, 9, "medio", "in", (A) => { coveiros(A, 2, -1.4, 1.4, 9.4, 10, false); deitado(A, CADAVER_NU, 0, 8.6); nevoeiro(A, 0.22); }, { k: "ordinary", cy: 1.5 }),
  P_(227, S("cemiterio", "nevoa"), 0, 11, "geral", "out", (A) => { coveiros(A, 2, -1.2, 1.2, 11.4, 20, false); corvos(A, A.t); }, { w: "cemetery", cy: 2.0 }),
  P_(228, S("cemiterio", "noite"), 0, 10, "medio", "in", (A) => { nevoeiro(A, 0.45, "120,130,160"); }, { cy: 1.6 }),
  P_(229, S("tibre", "noite"), 0, 10.5, "medio", "in", (A) => { for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: guardaGen(id), id, x: i ? 0.7 : -0.7, z: 10.5, clip: "OverhandThrow", atraso: 0.8, giro: Math.PI, expr: "grin" }); } const k = clamp((A.t - T(229) - 1.4) / 0.9); if (k < 1) deitado(A, CADAVER_NU, 0, 10.6 + k * 3, { y: 1.0 + Math.sin(k * Math.PI) * 0.8 }); reflexoAgua(A, 12, -6, 6); }, { k: "tiber", cy: 1.4 }),
  P_(229, S("tibre", "lua"), 0, 13, "geral", "in", (A) => { reflexoAgua(A, 12, -8, 8); nevoeiro(A, 0.4, "120,130,170"); A.fx(13.5, (g, c) => { const k = clamp((A.t - T(229, "river")) / 0.8), [sx, sy, s] = P(c, 0, 0, 13.5); g.strokeStyle = `rgba(230,235,255,${0.7 * (1 - k)})`; g.lineWidth = 3; for (let r0 = 0; r0 < 3; r0++) { g.beginPath(); g.ellipse(sx, sy, (0.4 + k * 2 + r0 * 0.5) * s, (0.1 + k * 0.4 + r0 * 0.1) * s, 0, 0, 7); g.stroke(); } }); }, { w: "river", cy: 1.6 }),
  P_(230, S("scriptorium", "kl5"), 0, 8, "medio", "dir", (A) => { A.s(SPR.mesaEscriba, 0, 0, 8.3); A.b({ o: mongeGen(A.fig(1)), id: A.fig(1), x: 0.5, z: 8.8, y: 0.45, clip: "Sitting_Talking_Loop", sentado: true }); A.s(SPR.pergaminho, -0.6, 0.82, 8.2, { sc: 0.6 }); }, { k: "evidence", cy: 1.4 }),
  P_(231, S("tibre", "nevoa"), 0, 14, "geral", "in", (A) => { deitado(A, CADAVER_NU, 1.2 - (A.t - T(231)) * 0.25, 16, { y: -0.2 }); reflexoAgua(A, 13, -8, 8); nevoeiro(A, 0.28); }, { k: "image", cy: 1.5, d: 9 }),
  P_(232, S("cova", "noite"), 0, 7.6, "medio", "in", (A) => { coveiros(A, 3, -1.6, 1.6, 8.2, 40); }, { k: "dragged", cy: 1.4 }),
  P_(232, S("latrao", "kl3"), 0, 9, "close", "in", (A) => { cad(A, 0, 9); carimbo(A, "CONDEMNED", T(232, "condemned") + 0.1, VW * 0.65, VH * 0.25, -0.1, 90); }, { w: "condemned", cy: 1.5 }),
  P_(232, S("latrao", "sangue"), 0.5, 8.8, "close", "in", (A) => { A.s(SPR.dedos, 0.5, 0.01, 8.6, { sc: 2 }); sangue(A, 0.5, 0.8, 8.7, T(232, "mutilated"), 4); }, { w: "mutilated", cy: 0.5, d: 2.4, zs: 8.6 }),
  P_(232, S("tibre", "lua"), 0, 12, "geral", "in", (A) => { reflexoAgua(A, 12, -8, 8); deitado(A, CADAVER_NU, 0.6, 14, { y: -0.2 }); }, { w: "cast", cy: 1.6 }),
  P_(233, S("latrao", "noite"), -3.0, 10.4, "rosto", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.2, expr: "grin" }); pulsoVermelho(A, T(233, "another"), 1.6, 0.5); }, { k: "another", cy: 2.08 }),
  P_(234, S("latrao", "cinza"), 0, 10, "geral", "in", (A) => { A.s(SPR.tronoMorto, 0.4, 0, 9.4, { rot: 1.4 }); A.s(SPR.vestes, -0.8, 0, 9.0); nevoeiro(A, 0.3, "100,100,120"); }, { k: "lowest", cy: 2.0 }),
  P_(235, S("palacio", "noite"), 0, 8.2, "close", "in", (A) => { pp(A, ESTEVAO, ID.EST, 0, 8.2, { expr: "grin", giro: 0.2 }); sombraParede(A, 0, 8.2, 12.6, 5, 1.3, 0.35); tremeLuz(A, 0.2); }, { k: "dangerous", cy: 1.55 }),
  P_(236, S("rua", "noite"), 0, 9, "geral", "in", (A) => { turba(A, 12, -4, 4, 9, 13, 10, false); }, { k: "anger", cy: 1.9 }),
  P_(237, S("rua", "crepusculo"), 0, 9, "geral", "fixo", (A) => { for (let i = 0; i < 10; i++) { const id = A.fig(i); A.andar(povoGen(id), id, -3 + (i % 5) * 1.4, 20 + Math.floor(i / 5) * 1.5, -3 + (i % 5) * 1.4, 10 + Math.floor(i / 5) * 1.5, T(237) - 0.6, { arma: i % 2 ? "torch" : "staff", expr: "shout" }); } }, { k: "fight", cy: 1.8 }),
  // ===================== A QUEDA DE ESTÊVÃO =====================
  P_(238, S("latrao", "kl6"), 0, 10, "multi", "out", (A) => { sinodo(A, { nu: true }); }, { d: 13, cy: 3.6, fov: 50 }),
  P_(239, S("latrao", "tempestade"), 0, 12, "geral", "fixo", (A) => { desaba(A, -3.6, 3, 13, T(239, "unstable") - 0.2, 3.5); desaba(A, 3.2, 2, 15, T(239, "unstable") + 0.5, 2.8); A.povo(cleroGen, 6, -3, 3, 9, 11, 10, (i) => ({ clip: "Sprint_Loop", anda: true, giro: Math.PI, expr: "fear" } as any)); relampago(A, [T(239, "unstable") - 0.3]); titulo(A, "897 · THE LATERAN BASILICA COLLAPSES", T(239, "papacy"), 3.2, VH * 0.16, 64); }, { k: "unstable", cy: 2.2, hits: [] }),
  P_(240, S("capela", "kl5"), 0, 9.6, "medio", "in", (A) => { pp(A, cleroGen(A.fig(1)), A.fig(1), 0, 9.8, { clip: "Spell_Simple_Idle_Loop", expr: "neutral" }); luzRaios(A, 0, 6, 10, Math.PI / 2 + 0.1, 0.3); }, { k: "spiritual", cy: 1.5 }),
  P_(241, S("rua", "kl6"), 0, 9, "medio", "dir", (A) => { A.povo(povoGen, 6, -2.4, 2.4, 9, 10.5, 10, (i) => ({ clip: i % 2 ? "Idle_Talking_Loop" : "Idle_No_Loop", expr: i % 2 ? "shout" : "stern" })); }, { k: "witnessed", cy: 1.55 }),
  P_(242, S("roma", "tempestade"), 0, 14, "alto", "in", (A) => { relampago(A, [T(242, "consequences"), T(242, "coming")]); }, { d: 26, cy: 18, wx: ["rain", 240, 0.4] }),
  P_(243, S("rua", "noite"), 0, 9.5, "geral", "in", (A) => { turba(A, 16, -4.5, 4.5, 9, 14, 20); incendio(A, -4, 2, 15, 2, 3); }, { k: "opposition", cy: 1.9 }),
  P_(243, S("rua", "sangue"), 0, 9, "medio", "in", (A) => { turba(A, 9, -2.6, 2.6, 9, 11, 40); }, { at: FL(0, 0), cy: 1.6 }),
  P_(244, S("rua", "lua"), 0, 10, "geral", "esq", (A) => { turba(A, 14, -5, 5, 10, 14, 60); incendio(A, 3.5, 3, 13, 2.4, 5); fumaca(A, 0, 4, 16, 1.4, 2); }, { k: "uprising", cy: 1.9 }),
  P_(245, S("latrao", "noite"), 0, 10, "geral", "in", (A) => { est(A, -3.0, 10.4, { pe: true, clip: "Hit_Chest", atraso: 1.0, giro: 0.9, expr: "fear" }); for (let i = 0; i < 8; i++) { const id = A.fig(i); A.andar(povoGen(id), id, 2 + i * 0.5, 4 + (i % 3), -1.8 + (i % 4) * 0.5, 9.2 + (i % 3) * 0.6, T(245) - 0.4, { corre: true, arma: i % 2 ? "torch" : "staff", expr: "shout" }); } }, { k: "overthrown", cy: 1.9 }),
  P_(246, S("rua", "kl7"), 0, 9, "geral", "dir", (A) => { A.captura(guardaGen(A.fig(1)), A.fig(1), ESTEVAO_PRESO, ID.EST, -5, 4, 9, T(246) - 0.2); turba(A, 8, -4, 4, 11, 13, 30); }, { k: "arrested", cy: 1.8 }),
  P_(246, S("prisao", "lua"), 0, 4.6, "medio", "in", (A) => { A.pose({ o: ESTEVAO_PRESO, id: ID.EST, x: 0, z: 4.6, giro: 0.2, expr: "fear" }, "Crouch_Idle_Loop", 0.8); }, { w: "imprisoned", cy: 1.2, d: 4 }),
  P_(247, S("prisao", "noite"), 0, 4.6, "medio", "in", (A) => { const k = A.t - T(247, "strangled"); A.b({ o: ESTEVAO_PRESO, id: ID.EST, x: 0, z: 4.6, clip: k > 0.3 ? "Death01" : "Idle_Loop", t: k > 0.3 ? Math.min(2.36, k - 0.3) : undefined, loop: false, deitado: k > 2.2 ? 1 : 0, giro: 0.3, expr: k > 0 ? "pained" : "fear" }); sombraParede(A, 0.6, 4.6, 6.2, 3.8, 1.4, 0.5); if (k > 0) escurece(A, clamp(k / 1.5) * 0.5); }, { k: "prison", cy: 1.3, d: 4.2 }),
  P_(248, S("prisao", "lua"), 0, 4.8, "medio", "out", (A) => { luzRaios(A, 0.8, 3, 5.6, Math.PI / 2 + 0.5, 0.35); poeiraLuz(A, 0.6, 1.6, 5.5, 1.5, 3, 25); }, { k: "removed", cy: 1.3, d: 4.5, tr: "escuro" }),
  P_(249, S("latrao", "cinza"), -3.0, 10.4, "medio", "in", (A) => { A.s(SPR.catedra, -3.0, 0, 10.72); carimbo(A, "DEPOSED", T(249, "disgrace"), VW * 0.6, VH * 0.3, -0.12, 120); }, { cy: 1.9 }),
  P_(250, S("tibre", "nevoa"), 0, 12, "geral", "in", (A) => { reflexoAgua(A, 12, -8, 8); nevoeiro(A, 0.28); }, { k: "formosus", cy: 1.7 }),
  P_(251, S("tibre", "lua"), 0, 11, "medio", "in", (A) => { deitado(A, CADAVER_NU, 0.4, 12.2, { y: -0.25 }); reflexoAgua(A, 11.5, -6, 6); nevoeiro(A, 0.4, "120,130,170"); }, { k: "tiber", cy: 1.4 }),
  P_(252, S("latrao", "kl1"), 0, 18, "geral", "in", (A) => { luzRaios(A, 0, 9, 18, Math.PI / 2, 0.3); }, { k: "verdict", cy: 2.4, d: 9 }),
  P_(253, S("latrao", "kl2"), 0, 9.5, "medio", "in", (A) => { A.s(SPR.tronoMorto, 0, 0, 9.78); }, { cy: 1.6 }),
  // ===================== A RESTAURAÇÃO =====================
  P_(254, S("latrao", "kl3"), 0, 10.4, "medio", "dir", (A) => { const papas = [BONIFACIO, ESTEVAO, TEODORO], ids = [ID.BON, ID.EST, ID.TEO], k = Math.max(0, Math.min(2, Math.floor((A.t - T(254)) / 1.6))); trono(A, papas[k], ids[k], 0, 10.6, { expr: "neutral" }); }, { k: "rapid", cy: 1.6 }),
  P_(255, S("latrao", "kl5"), 0, 10.4, "medio", "in", (A) => { trono(A, TEODORO, ID.TEO, 0, 10.6, { expr: "neutral" }); cartela(A, "THEODORE II", "897", T(255, "theodore") + 0.1, 3.0); }, { cy: 1.6 }),
  P_(256, S("latrao", "kl6"), 0, 10.6, "close", "in", (A) => { trono(A, TEODORO, ID.TEO, 0, 10.6, { expr: "sad" }); titulo(A, "20 DAYS", T(256, "twenty"), 2.8, VH * 0.2, 130); }, { k: "twenty", cy: 1.75 }),
  P_(257, S("latrao", "kl7"), 0, 10.4, "medio", "in", (A) => { pp(A, TEODORO, ID.TEO, 0, 10.4, { clip: "Idle_Talking_Loop", expr: "neutral" }); }, { k: "step", cy: 1.6 }),
  P_(258, S("palacio", "kf48"), 0, 8.4, "medio", "in", (A) => { pp(A, TEODORO, ID.TEO, -0.4, 8.4, { arma: "scroll", clip: "Spell_Simple_Idle_Loop", giro: 0.3 }); luzRaios(A, 0.6, 4, 10, Math.PI / 2 + 0.3, 0.35); }, { k: "restored", cy: 1.55 }),
  P_(259, S("saopedro", "kl6"), 0, 10, "geral", "esq", (A) => { cortejo(A, 5, -5, 10, T(259) - 0.4, 10, CADAVER, mongeGen); A.povo(cleroGen, 6, -5, 5, 12.4, 14, 20, () => ({ clip: "Fixing_Kneeling", t: 1.2, loop: false, giro: Math.PI } as any)); }, { k: "dignified", cy: 2.0 }),
  P_(260, S("tibre", "alvorada"), 0, 10.5, "medio", "in", (A) => { deitado(A, CADAVER_NU, 0, 11.4, { y: -0.1 }); for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: povoGen(id), id, x: i ? 1.0 : -1.0, z: 10.9, clip: "PickUp_Table", atraso: 0.4 + i * 0.3, giro: i ? -1.3 : 1.3, expr: "fear" }); } A.b({ o: MONGE, id: ID.MON, x: -2.0, z: 10.4, clip: "Idle_Lantern_Loop", arma: "lantern", giro: 0.6, expr: "sad" }); reflexoAgua(A, 12, -7, 7, "255,220,200"); }, { k: "recovered", cy: 1.4 }),
  P_(261, S("cela", "tempestade"), 0, 5.2, "medio", "in", (A) => { A.b({ o: MONGE, id: ID.MON, x: -0.4, z: 5.4, y: 0.45, clip: "Sitting_Idle_Loop", sentado: true, giro: 0.5, expr: "fear" }); relampago(A, [T(261, "storm"), T(261, "storm") + 1.4, T(261, "vision")]); }, { k: "storm", cy: 1.3, wx: ["rain", 200, 0.35] }),
  P_(261, S("cela", "noite"), 0, 5.4, "medio", "in", (A) => { A.pose({ o: MONGE, id: ID.MON, x: -0.6, z: 5.2, giro: 0.6, expr: "shock" }, "Fixing_Kneeling", 1.2); A.b({ o: FORMOSO, id: ID.FOR, x: 0.8, z: 5.8, clip: "Spell_Simple_Idle_Loop", giro: -0.5, expr: "neutral", tremor: 0.2 } as any); halo(A, 0.8, 1.9, 5.9, 0.6); A.frente((g) => { g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = `rgba(160,190,255,${0.12 + 0.05 * Math.sin(A.t * 3)})`; g.fillRect(0, 0, VW, VH); g.restore(); }); }, { at: FL(ID.MON), cy: 1.3 }),
  P_(262, S("scriptorium", "kl6"), 0, 8, "medio", "in", (A) => { A.s(SPR.mesaEscriba, 0, 0, 8.3); A.b({ o: MONGE, id: ID.MON, x: -0.4, z: 8.8, y: 0.45, clip: "Sitting_Talking_Loop", sentado: true }); vela(A, 0.7, 0.82, 8.1); }, { k: "accurate", cy: 1.4 }),
  P_(263, S("saopedro", "kl7"), 0, 22, "geral", "in", (A) => { luzRaios(A, 0, 9, 22, Math.PI / 2, 0.4); poeiraLuz(A, 0, 3, 22, 3, 6, 40); }, { k: "honor", cy: 2.6, d: 10 }),
  P_(264, S("latrao", "kl1"), 0, 10.4, "medio", "in", (A) => { trono(A, TEODORO, ID.TEO, 0, 10.6, { clip: "Sitting_Talking_Loop" }); bancada(A, 2.8, 11.4, 3, 10, -0.9); }, { k: "undo", cy: 1.6 }),
  P_(265, S("latrao", "kl2"), 0, 10.6, "close", "in", (A) => { trono(A, TEODORO, ID.TEO, 0, 10.6, { expr: "nervous" }); }, { cy: 1.75 }),
  P_(266, S("capela", "kl3"), 0, 9.2, "medio", "dir", (A) => { for (let i = 0; i < 3; i++) pp(A, cleroGen(A.fig(i)), A.fig(i), -1.2 + i * 1.2, 9.2 + (i % 2) * 0.4, { clip: i === 1 ? "Idle_Talking_Loop" : "Idle_No_Loop", atraso: i * 0.5, expr: "nervous", giro: (1 - i) * 0.5 }); }, { k: "positions", cy: 1.5 }),
  P_(267, S("latrao", "noite"), 0, 9.5, "medio", "in", (A) => { A.s(SPR.tronoMorto, 0, 0, 9.78); nevoeiro(A, 0.3, "100,100,120"); }, { k: "prevent", cy: 1.6 }),
  P_(268, S("latrao", "kl5"), 0, 10.4, "medio", "in", (A) => { trono(A, JOAO9, ID.JO9, 0, 10.6, { clip: "Sitting_Talking_Loop" }); bancada(A, 2.8, 11.6, 3, 10, -0.9); bancada(A, -2.8, 11.6, 3, 20, 0.9); cartela(A, "JOHN IX", "898 · NEW SYNODS", T(268, "john") + 0.2, 3.2); }, { cy: 1.7 }),
  P_(268, S("latrao", "kl6"), 0, 10.6, "close", "in", (A) => { trono(A, JOAO9, ID.JO9, 0, 10.6, { clip: "Sitting_Talking_Loop" }); }, { at: FL(ID.JO9), cy: 1.75 }),
  P_(269, S("latrao", "kl7"), 0, 11, "geral", "out", (A) => { trono(A, JOAO9, ID.JO9, 0, 11.4); bancada(A, 2.6, 11.0, 3, 10, -0.9); bancada(A, -2.6, 11.0, 3, 20, 0.9); bancada(A, 0, 13.4, 4, 30, 0); carimbo(A, "NO TRIALS OF THE DEAD", T(269, "principle"), VW * 0.5, VH * 0.22, -0.06, 70, "#c9a24a"); }, { k: "condemned", cy: 2.0 }),
  P_(270, S("palacio", "kl1"), 0, 8, "medio", "in", (A) => { fogo(A, 0, 0.9, 8.4, 0.8, 4); A.s(SPR.pergaminho, 0, 1.1, 8.35, { sc: 0.4, rot: 0.4 }); carimbo(A, "STEPHEN VI · REJECTED", T(270, "rejected"), VW * 0.5, VH * 0.25, 0.08, 70); }, { k: "decisions", cy: 1.3 }),
  P_(271, S("latrao", "kl2"), 0, 11, "geral", "in", (A) => { trono(A, JOAO9, ID.JO9, 0, 11.4); A.tropa(cleroGen, 8, -4, 4, 9, 10.5, 30, () => ({ giro: Math.PI, clip: "Idle_Loop" })); }, { k: "order", cy: 2.1 }),
  // ===================== O LEGADO =====================
  P_(272, S("roma", "cinza"), 0, 14, "alto", "out", () => {}, { d: 24, cy: 18 }),
  P_(273, S("cripta", "kl3"), 0, 8.5, "medio", "in", (A) => { poeiraLuz(A, 0, 2.4, 8.5, 2, 4, 30); }, { k: "dead", cy: 1.4 }),
  P_(274, S("latrao", "kl3"), 0, 19, "medio", "in", (A) => { luzRaios(A, 0, 6, 19, Math.PI / 2, 0.35); }, { k: "authority", cy: 2.4, d: 6.5, zs: 19 }),
  P_(275, S("capela", "kl6"), 0, 9.2, "medio", "in", (A) => { pp(A, SERGIO, ID.SER, 0.8, 9.4, { clip: "Spell_Simple_Idle_Loop", giro: -0.7 }); A.pose({ o: cleroGen(A.fig(1)), id: A.fig(1), x: -0.6, z: 9.0, giro: 1.0 }, "Fixing_Kneeling", 1.2); }, { cy: 1.4 }),
  P_(276, S("saopedro", "kl1"), 0, 9.4, "close", "in", (A) => { A.s(SPR.almofadaCoroa, 0, 1.0, 9.4, { sc: 1.6 }); brilho(A, 0, 1.6, 9.4, 1.0, 0.7); }, { cy: 1.4 }),
  P_(277, S("palacio", "noite"), 0, 8, "close", "in", (A) => { fogo(A, 0, 0.9, 8.4, 0.9, 6); A.s(SPR.pergaminho, 0.1, 1.1, 8.35, { sc: 0.5, rot: -0.3 }); }, { cy: 1.2 }),
  P_(278, S("scriptorium", "kl7"), 0, 8, "medio", "in", (A) => { A.s(SPR.livro, 0, 0.82, 8.2); A.s(SPR.mesaEscriba, 0, 0, 8.3); A.b({ o: MONGE, id: ID.MON, x: 0.9, z: 8.7, y: 0.45, clip: "Sitting_Idle_Loop", sentado: true, giro: -0.4 }); vela(A, -0.8, 0.82, 8.1); }, { k: "history", cy: 1.4 }),
  P_(279, S("roma", "dusk1"), 0, 14, "drone", "voa", (A) => { titulo(A, "YEARS LATER", T(279) + 0.2, 2.6, VH * 0.2, 100); }, { d: 28, cy: 22 }),
  P_(280, S("latrao", "sangue"), 0, 10.4, "medio", "in", (A) => { trono(A, SERGIO, ID.SER, 0, 10.6, { expr: "stern" }); cartela(A, "SERGIUS III", "904", T(280, "sergius") + 0.2, 3.2); }, { cy: 1.6 }),
  P_(281, S("latrao", "noite"), 0, 10.6, "close", "in", (A) => { trono(A, SERGIO, ID.SER, 0, 10.6, { expr: "grin", clip: "Sitting_Talking_Loop" }); }, { k: "resurfaced", cy: 1.75 }),
  P_(282, S("latrao", "kl5"), 0, 10, "geral", "dir", (A) => { sinodo(A, { dia: false }); sepia(A); }, { k: "crazy", cy: 2.1, sepia: true }),
  M_(283, (t) => ({ ...ITALIA, zoom: 1.6, cy: 43, reinos: { papal: { brilho: 0.6, vk: 0.3 }, spoleto: { brilho: 0.5 }, italia: { brilho: 0.4 } }, cidades: [{ n: "rome", t0: T(283) }, { n: "spoleto", t0: T(283) + 0.3 }, { n: "pavia", t0: T(283) + 0.6 }] })),
  P_(284, S("latrao", "kl6"), 0, 10, "medio", "dir", (A) => { for (let i = 0; i < 6; i++) { const id = A.fig(i); A.b({ o: i < 3 ? cleroGen(id) : nobreGen(id), id, x: -2.6 + i * 1.05, z: 10 + (i % 2) * 0.6, clip: i % 2 ? "Idle_Talking_Loop" : "Punch_Jab", atraso: hash(id) * 2, giro: (i < 3 ? 1 : -1) * 0.9, expr: "shout" }); } }, { k: "factions", cy: 1.7 }),
  P_(285, S("latrao", "crepusculo"), 0, 9, "medio", "in", (A) => { cad(A, 0, 9, { mosca: false }); luzRaios(A, 0, 8, 9.3, Math.PI / 2, 0.5); escurece(A, 0.25); }, { k: "symbol", cy: 1.55 }),
  P_(286, S("cemiterio", "nevoa"), 0, 9, "medio", "in", (A) => { nevoeiro(A, 0.28); corvos(A, A.t); }, { k: "bury", cy: 1.4 }),
  P_(287, S("palacio", "kl2"), 0, 8.4, "medio", "in", (A) => { for (let i = 0; i < 3; i++) pp(A, nobreGen(A.fig(i)), A.fig(i), -1.2 + i * 1.2, 8.4 + (i % 2) * 0.4, { clip: i === 1 ? "Idle_No_Loop" : "Idle_Talking_Loop", atraso: 0.4, giro: (1 - i) * 0.8, expr: i === 1 ? "stern" : "shout" }); }, { k: "arguing", cy: 1.55 }),
  P_(288, S("palacio", "kl3"), 0, 8.2, "medio", "in", (A) => { fo(A, FORMOSO, 0, 8.4, { giro: Math.PI * 0.85 }); luzRaios(A, 1.2, 4, 11, Math.PI / 2 + 0.4, 0.3); }, { k: "actual", cy: 1.55, sepia: true }),
  P_(289, S("palacio", "kl5"), 0, 8, "rosto", "in", (A) => { fo(A, FORMOSO, 0, 8, { expr: "neutral" }); }, { cy: 1.52, sepia: true }),
  P_(290, S("capela", "kl7"), 0, 9.2, "medio", "in", (A) => { fo(A, FORMOSO, 0, 9.4, { clip: "Spell_Simple_Idle_Loop" }); for (let i = 0; i < 3; i++) A.pose({ o: povoGen(A.fig(i)), id: A.fig(i), x: -1.5 + i * 1.5, z: 8.6, giro: Math.PI, expr: "neutral" }, "Fixing_Kneeling", 1.2); }, { k: "good", cy: 1.45, sepia: true }),
  P_(291, S("palacio", "kl6"), 0, 8.4, "medio", "dir", (A) => { fo(A, FORMOSO, -0.8, 8.4, { clip: "Idle_Talking_Loop", giro: 0.7 }); pp(A, ARNULFO, ID.ARN, 0.9, 8.6, { giro: -0.7 }); }, { k: "politician", cy: 1.55, sepia: true }),
  P_(292, S("estrada", "tempestade"), 0, 9, "geral", "in", (A) => { A.andar(FORMOSO_EXILIO, ID.FOR, 0, 9, 0, 18, T(292) - 0.2, { expr: "sad" }); relampago(A, [T(292, "victim")]); }, { k: "victim", cy: 1.7, wx: ["rain", 220, 0.4] }),
  P_(293, S("scriptorium", "nublado"), 0, 8, "medio", "in", (A) => { A.s(SPR.livro, 0, 0.82, 8.2); A.s(SPR.mesaEscriba, 0, 0, 8.3); vela(A, 0.8, 0.82, 8.1); }, { k: "simple", cy: 1.3 }),
  P_(294, S("saopedro", "kl2"), 0, 11.4, "medio", "in", (A) => { trono(A, FORMOSO, ID.FOR, 0, 11.4); }, { k: "influential", cy: 1.75 }),
  P_(295, S("palacio", "kl7"), 0, 8.6, "medio", "dir", (A) => { fo(A, FORMOSO, -1.0, 8.6, { clip: "Idle_Talking_Loop", giro: 0.8 }); pp(A, BORIS, ID.BOR, 0.4, 8.8, { giro: -0.5 }); pp(A, ARNULFO, ID.ARN, 1.5, 9.0, { giro: -0.7 }); }, { k: "alliances", cy: 1.55, sepia: true }),
  P_(296, S("salaoSpoleto", "sangue"), 0, 9, "medio", "in", (A) => { pp(A, AGELTRUDE, ID.AGE, -0.6, 9, { expr: "stern" }); pp(A, LAMBERTO, ID.LAM, 0.6, 9.1, { expr: "stern" }); }, { k: "enemies", cy: 1.5 }),
  P_(297, S("latrao", "kl6"), 0, 9.6, "medio", "in", (A) => { trono(A, JOAO8, ID.JO8, -1.6, 10.4, { giro: 0.7, clip: "Sitting_Talking_Loop", expr: "stern" }); fo(A, FORMOSO_BISPO, 1.0, 9.2, { giro: -0.8, clip: "Idle_Talking_Loop" }); }, { k: "genuine", cy: 1.6, sepia: true }),
  P_(298, S("palacio", "noite"), 0, 8.4, "medio", "in", (A) => { pp(A, ESTEVAO, ID.EST, -0.6, 8.4, { expr: "grin", giro: 0.4 }); pp(A, AGELTRUDE, ID.AGE, 0.7, 8.6, { expr: "grin", giro: -0.4 }); tremeLuz(A); }, { k: "revived", cy: 1.55 }),
  P_(299, S("latrao", "kl7"), 0, 9, "close", "in", (A) => { cad(A, 0, 9); }, { cy: 1.5 }),
  P_(300, S("latrao", "kl1"), 0, 10, "geral", "out", (A) => { sinodo(A); }, { k: "ceremony", cy: 2.1 }),
  P_(301, S("cripta", "noite"), 0, 8.5, "medio", "in", (A) => { pulsoVermelho(A, T(301, "threat"), 1.8, 0.45); poeiraLuz(A, 0, 2.2, 8.5, 2, 4, 30); }, { k: "memory", cy: 1.4 }),
  P_(302, S("latrao", "kl2"), 0, 10, "multi", "in", (A) => { sinodo(A); }, { d: 13, cy: 3.6, fov: 50 }),
  P_(303, S("saopedro", "dusk1"), 0, 11.4, "geral", "in", (A) => { trono(A, FORMOSO, ID.FOR, 0, 11.4); A.tropa(cleroGen, 6, -4, 4, 9.4, 10.4, 10, () => ({ giro: Math.PI })); luzRaios(A, 0, 9, 11.4, Math.PI / 2, 0.35); }, { k: "powerful", cy: 2.2, sepia: true }),
  P_(304, S("saopedro", "kl3"), 0, 10, "medio", "in", (A) => { fo(A, FORMOSO, -0.6, 10.2, { clip: "Interact", atraso: 0.2, giro: 0.8 }); A.pose({ o: ARNULFO, id: ID.ARN, x: 0.7, z: 10.0, giro: -1.1 }, "Fixing_Kneeling", 1.2); A.s(SPR.coroa, 0.3, 1.78, 9.95); }, { cy: 1.5, sepia: true }),
  P_(305, S("pliskaSalao", "kl5"), 0, 9, "medio", "in", (A) => { trono(A, BORIS, ID.BOR, -1.0, 9.6, { giro: 0.5, clip: "Sitting_Talking_Loop", expr: "smile" }); fo(A, FORMOSO_BISPO, 1.1, 9.0, { giro: -0.8, clip: "Idle_Talking_Loop" }); }, { cy: 1.55, sepia: true }),
  P_(306, S("capela", "kl1"), 0, 9, "medio", "in", (A) => { fo(A, FORMOSO, 0.8, 9.4, { clip: "Spell_Simple_Idle_Loop", giro: -0.7 }); for (let i = 0; i < 2; i++) A.pose({ o: cleroGen(A.fig(i)), id: A.fig(i), x: -0.6 - i * 1.1, z: 9.0 + i * 0.3, giro: 1.0 }, "Fixing_Kneeling", 1.2); }, { cy: 1.45, sepia: true }),
  P_(307, S("palacio", "sangue"), 0, 8.4, "medio", "in", (A) => { pp(A, ESTEVAO, ID.EST, -0.4, 8.4, { arma: "scroll", clip: "Idle_Talking_Loop", giro: 0.5, expr: "grin" }); sombraParede(A, -0.4, 8.4, 12.6, 5, 1.3, 0.35); }, { k: "weapon", cy: 1.55 }),
  P_(308, S("latrao", "kl3"), -3.0, 10.4, "medio", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.6, expr: "grin" }); }, { k: "satisfy", cy: 1.95 }),
  P_(309, S("prisao", "lua"), 0, 4.8, "medio", "in", (A) => { A.s(SPR.lanternaChao, 0.8, 0, 4.6); luzRaios(A, 0.8, 3, 5.6, Math.PI / 2 + 0.5, 0.3); }, { k: "instability", cy: 1.3, d: 4.5 }),
  P_(310, S("spoleto", "tempestade"), 0, 12, "geral", "in", (A) => { corvos(A, A.t); relampago(A, [T(310, "lost")]); }, { d: 44, cy: 19, wx: ["rain", 200, 0.35] }),
  P_(311, S("latraoExt", "cinza"), 0, 12, "geral", "in", () => {}, { cy: 2.3 }),
  P_(312, S("latrao", "sangue"), 0, 10, "multi", "out", (A) => { sinodo(A); }, { k: "infamous", d: 13, cy: 3.6, fov: 50 }),
  P_(313, S("latrao", "kl5"), 0, 9, "close", "in", (A) => { cad(A, 0, 9); }, { k: "corpse", cy: 1.5 }),
  P_(313, S("latrao", "kl6"), 0, 10, "geral", "in", (A) => { sinodo(A); }, { w: "courtroom", cy: 2.1 }),
  P_(313, S("latrao", "noite"), 0.5, 8.6, "close", "in", (A) => { A.s(SPR.dedos, 0.5, 0.01, 8.6, { sc: 2 }); }, { w: "mutilation", cy: 0.5, d: 2.4, zs: 8.6 }),
  P_(314, S("latrao", "kl7"), -3.0, 10.4, "close", "in", (A) => { est(A, -3.0, 10.4, { giro: 0.3 }); }, { k: "reason", cy: 2.05 }),
  P_(315, S("salaoSpoleto", "kl2"), 0, 9.6, "medio", "in", (A) => { trono(A, LAMBERTO, ID.LAM, 0, 10.2); pp(A, AGELTRUDE, ID.AGE, -1.4, 9.6, { giro: 0.4 }); }, { cy: 1.55 }),
  M_(316, (t) => ({ ...MAPA0, zoom: 0.85, titulo: "THE FUTURE OF EUROPE", tt: T(316) + 0.2, reinos: { leste: { brilho: 0.6 }, oeste: { brilho: 0.6 }, italia: { brilho: 0.6 }, papal: { brilho: 0.9 }, spoleto: { brilho: 0.6 }, bulgaria: { brilho: 0.5 }, bizancio2: { brilho: 0.4 } } })),
  P_(317, S("latraoExt", "kl1"), 0, 12, "geral", "in", (A) => { A.povo(povoGen, 8, -6, 6, 13, 16, 10); }, { k: "walls", cy: 2.3 }),
  P_(318, S("palacio", "kl5"), 0, 8.4, "medio", "in", (A) => { trono(A, FORMOSO, ID.FOR, 0, 8.8, { clip: "Sitting_Talking_Loop" }); for (let i = 0; i < 2; i++) pp(A, nobreGen(A.fig(i)), A.fig(i), i ? 1.6 : -1.6, 8.4, { giro: i ? -1.0 : 1.0, clip: "Yes", atraso: 0.5 }); }, { k: "broker", cy: 1.5, sepia: true }),
  M_(319, (t) => ({ ...MAPA0, zoom: 1.0, reinos: { leste: { brilho: t > T(319, "emperor") ? 0.8 : 0 }, spoleto: { brilho: t > T(319, "dynasty") ? 0.8 : 0, vk: t > T(319, "dynasty") ? 0.6 : 0 }, oeste: { brilho: t > T(319, "balance") ? 0.6 : 0 }, italia: { brilho: t > T(319, "balance") ? 0.6 : 0 } } })),
  P_(320, S("salaoSpoleto", "cinza"), 0, 9.8, "medio", "in", (A) => { A.s(SPR.trono, 0, 0, 10.25); A.s(SPR.coroa, 0, 0.55, 10.0, { rot: 0.6 }); nevoeiro(A, 0.25, "100,100,110"); }, { k: "lose", cy: 1.5 }),
  P_(321, S("saopedro", "kl6"), 0, 23, "geral", "in", (A) => { luzRaios(A, 0, 9, 22, Math.PI / 2, 0.35); }, { cy: 3, d: 12 }),
  P_(322, S("latrao", "tempestade"), 0, 10, "geral", "in", (A) => { sinodo(A, { luz: false }); relampago(A, [T(322, "impossible")]); }, { k: "impossible", cy: 2.1 }),
  P_(323, S("latrao", "crepusculo"), 0, 10, "multi", "in", (A) => { sinodo(A); }, { d: 13, cy: 3.6, fov: 50 }),
  P_(324, S("cova", "noite"), 0, 7.6, "medio", "in", (A) => { coveiros(A, 3, -1.6, 1.6, 8.2, 50); }, { cy: 1.4, sepia: true }),
  P_(325, S("capela", "kl5"), 0, 8.6, "medio", "in", (A) => { A.s(SPR.mesa, 0, 0, 8.8); deitado(A, CADAVER, 0, 8.6, { y: 0.8 }); pp(A, mongeGen(A.fig(1)), A.fig(1), 1.5, 9.2, { clip: "Interact", atraso: 0.2, giro: -1.1 }); }, { cy: 1.5, sepia: true }),
  P_(326, S("latrao", "kl2"), 0, 10, "geral", "in", (A) => { sinodo(A, { dia: false }); }, { cy: 2.1, sepia: true }),
  P_(327, S("latrao", "kl3"), 0.6, 8.9, "close", "in", (A) => { cad(A, 0, 9); A.b({ o: DIACONO, id: ID.DIA, x: 1.2, z: 8.8, clip: "Idle_Talking_Loop", giro: -0.6, expr: "nervous" }); }, { cy: 1.5, sepia: true }),
  P_(328, S("latrao", "kl5"), 0, 9, "close", "in", (A) => { cad(A, 0, 9); carimbo(A, "INVALID", T(328, "invalid"), VW * 0.5, VH * 0.35, -0.1, 130); }, { cy: 1.5, sepia: true }),
  P_(329, S("latrao", "sangue"), 0.5, 8.6, "close", "in", (A) => { A.s(SPR.dedos, 0.5, 0.01, 8.6, { sc: 2 }); sangue(A, 0.5, 0.8, 8.7, T(329), 4); }, { cy: 0.5, d: 2.4, zs: 8.6 }),
  P_(330, S("tibre", "lua"), 0, 12, "geral", "in", (A) => { reflexoAgua(A, 12, -8, 8); deitado(A, CADAVER_NU, -0.4 + (A.t - T(330)) * 0.2, 14, { y: -0.2 }); nevoeiro(A, 0.4, "120,130,170"); }, { cy: 1.6 }),
  P_(331, S("latrao", "kl6"), 0, 9, "medio", "in", (A) => { cad(A, 0, 9); A.fx(9.5, (g, c) => { const [sx, sy, s] = P(c, 0, 2.8, 9.5), k = clamp((A.t - T(331, "name")) / 1.0); g.save(); g.globalAlpha = k * 0.9; g.font = `bold ${Math.round(0.42 * s)}px "DejaVu Serif", serif`; g.textAlign = "center"; g.fillStyle = "#e8c070"; g.shadowColor = "rgba(255,180,80,0.9)"; g.shadowBlur = 30; g.fillText("FORMOSUS", sx, sy); g.restore(); }); }, { k: "name", cy: 1.7 }),
  // ===================== A IRONIA =====================
  P_(332, S("latrao", "noite"), 0, 10, "geral", "dir", (A) => { sinodo(A); }, { k: "ironic", cy: 2.1 }),
  P_(333, S("palacio", "kl6"), 0, 8.2, "close", "in", (A) => { pp(A, ESTEVAO, ID.EST, 0, 8.2, { expr: "grin" }); fogo(A, 0.9, 0.9, 8.0, 0.6, 2); }, { k: "erase", cy: 1.55 }),
  P_(334, S("latrao", "sangue"), -1.6, 9.8, "medio", "in", (A) => { sinodo(A, { est: { pe: true, clip: "Spell_Simple_Shoot", atraso: 0.2 } }); }, { k: "humiliate", cy: 1.8, d: 6 }),
  P_(335, S("roma", "kl1"), 0, 14, "drone", "voa", (A) => { titulo(A, "1,129 YEARS LATER", T(335, "twelve"), 3, VH * 0.2, 100); }, { d: 30, cy: 24 }),
  P_(336, S("latrao", "tempestade"), -1.5, 9.6, "medio", "in", (A) => { cad(A, 0, 9); A.b({ o: ESTEVAO, id: ID.EST, x: -1.3, z: 9.2, clip: "Spell_Simple_Shoot", atraso: 0.2, giro: 1.3, expr: "shout" }); relampago(A, [T(336, "trial")]); carimbo(A, "THE POPE WHO PUT A DEAD POPE ON TRIAL", T(336, "trial"), VW * 0.5, VH * 0.18, -0.04, 56); }, { cy: 1.7, tr: "flash" }),
  P_(337, S("latrao", "crepusculo"), -3.0, 10.4, "close", "out", (A) => { est(A, -3.0, 10.4, { giro: 0.2, clip: "Sitting_Idle_Loop", expr: "sad" }); }, { k: "permanently", cy: 2.05 }),
  P_(338, S("saopedro", "kl7"), 0, 22, "geral", "in", (A) => { luzRaios(A, 0, 9, 22, Math.PI / 2, 0.45); }, { cy: 2.6, d: 10 }),
  P_(339, S("saopedro", "dusk1"), 0, 11.4, "close", "in", (A) => { trono(A, FORMOSO, ID.FOR, 0, 11.4, { expr: "neutral" }); halo(A, 0, 2.05, 11.6, 0.4); }, { k: "survived", cy: 1.75, sepia: true }),
  P_(340, S("cemiterio", "nevoa"), 0, 10, "geral", "in", (A) => { nevoeiro(A, 0.26); corvos(A, A.t); }, { cy: 1.8 }),
  P_(341, S("scriptorium", "kl2"), 0, 8, "medio", "in", (A) => { A.s(SPR.livro, 0, 0.82, 8.2); A.s(SPR.mesaEscriba, 0, 0, 8.3); A.b({ o: MONGE, id: ID.MON, x: 0.9, z: 8.7, y: 0.45, clip: "Sitting_Talking_Loop", sentado: true, giro: -0.4 }); vela(A, -0.8, 0.82, 8.1); }, { cy: 1.4 }),
  P_(342, S("roma", "crepusculo"), 0, 14, "alto", "in", (A) => { titulo(A, "ROME, 897", T(342, "rome"), 3.0, VH * 0.2, 110); }, { d: 24, cy: 18 }),
  P_(343, S("saopedro", "kl5"), 0, 9.4, "close", "in", (A) => { A.s(SPR.almofadaCoroa, 0, 1.0, 9.4, { sc: 1.6 }); brilho(A, 0, 1.6, 9.4, 1.0, 0.5); }, { k: "crown", cy: 1.4 }),
  P_(344, S("latrao", "noite"), 0, 9, "rosto", "in", (A) => { cad(A, 0, 9); }, { cy: 1.6, d: 3.2 }),
  P_(345, S("cripta", "kl5"), 0, 8.5, "medio", "out", (A) => { titulo(A, "DEAD FOR 9 MONTHS", T(345, "nine"), 3, VH * 0.18, 90); poeiraLuz(A, 0, 2.2, 8.5, 2.5, 4, 30); }, { k: "nine", cy: 1.4 }),
  P_(346, S("latrao", "sangue"), 0, 10, "multi", "in", (A) => { sinodo(A); cartela(A, "THE CADAVER SYNOD", "ROME · 897", T(346, "cadaver") - 0.2, 5.0); }, { d: 13, cy: 3.6, fov: 50, faixa: 1 }),
  P_(347, S("latrao", "tempestade"), 0, 10, "geral", "out", (A) => { sinodo(A, { luz: false }); relampago(A, [T(347, "speak"), T(347, "court") + 0.5]); }, { k: "judge", cy: 2.1, d: 11 }),
  // ===================== THUMBNAIL (fora do vídeo: começa depois do fim) =====================
  P_(347, S("latrao", "sangue2"), -0.2, 9, "close", "fixo", (A) => { cad(A, -0.75, 9, { giro: 0.25 }); moscas(A, -0.75, 1.8, 8.9, 12); A.b({ o: ESTEVAO, id: ID.EST, x: 1.25, z: 8.7, clip: "Spell_Simple_Shoot", t: 0.55, loop: false, giro: -1.25, expr: "shout" });
    for (const [x, z] of [[-1.9, 8.4], [-1.5, 8.2], [0.3, 8.1], [2.2, 8.5]]) vela(A, x, 0.02, z); luzRaios(A, -0.6, 7, 9.4, Math.PI / 2 + 0.15, 0.5); poeiraLuz(A, -0.6, 2.4, 9.2, 2.4, 4, 50); brasas(A, 40, 0.6); }, { at: DUR + 4, cy: 1.55, d: 4.6, fov: 36 }),
];

// ---------------- variedade: movimentos de câmera e transições (sem repetir em sequência) ----------------
{ const CICLO: Mov[] = ["in", "esq", "out", "dir", "fixo", "in", "dir", "out", "esq", "desce"];
  SH.forEach((s, i) => { if (s.mapa || s.e === "drone") return; if (s.m === "sobe") s.m = "in"; if (s.m === "desce" && s.e !== "alto" && s.e !== "multi") s.m = "out";
    const p1 = SH[i - 1], p2 = SH[i - 2]; if (p1 && !p1.mapa && p1.m === s.m) { s.m = CICLO.find((m, k) => m !== p1.m && m !== p2?.m && (k + i) % 3 !== 0 && (m !== "desce" || s.e === "geral" || s.e === "multi")) ?? "fixo"; } });
  const OPC: NonNullable<Plano["tr"]>[] = ["corte", "fade", "corte", "whip", "corte", "fade", "corte", "corte", "fade", "whip"];
  SH.forEach((s, i) => { if (i === 0 || s.tr) return; if (s.flash) s.tr = "flash"; else if (s.sepia) s.tr = "passado"; else if (s.mapa || SH[i - 1].mapa) s.tr = "fade"; else { let tr = OPC[i % OPC.length]; if (tr === SH[i - 1].tr && tr !== "corte") tr = "corte"; s.tr = tr; } }); }
// ---------------- tempos, câmeras e placas ----------------
SH.forEach((s, i) => { s.t0 = i === 0 ? 0 : s.at !== undefined ? s.at - 0.07 : (s.w ? W(s.f, s.w) : F(s.f)) - 0.07; });
for (let i = 1; i < SH.length; i++) if (SH[i].t0! <= SH[i - 1].t0! + 0.3) throw new Error(`plano ${i} (frase ${SH[i].f}) começa antes do anterior`);
SH.forEach((s, i) => { const capa = s.t0! > DUR; s.t1 = capa ? s.t0! + 6 : i + 1 < SH.length ? SH[i + 1].t0! : DUR + 1; s.cam = camDe(s, s.t0!, capa ? s.t1! : Math.min(s.t1!, DUR)); });
// câmera da placa: o ponto mais aberto do movimento, com o campo de visão aberto o bastante para cobrir TODO o caminho da
// câmera (golpes, tremidas e deslizes incluídos) nas duas profundidades das camadas — assim nunca aparece borda preta
SH.forEach((s) => { const T = (s.t0! > DUR ? s.t1! : Math.min(s.t1!, DUR)) - s.t0!, u = s.m === "in" || s.m === "desce" ? 0 : s.m === "out" || s.m === "sobe" ? 1 : 0.5, c = s.cam!(u, T * u), Pz = c.z, zs = s.zs ?? s.z, M = 1.3;
  const am: Cam[] = []; for (let i = 0; i <= 48; i++) { const uu = i / 48, k = s.cam!(uu, T * uu); am.push(k); }
  let tP = Math.tan((c.fov * Math.PI) / 360);
  for (let it = 0; it < 6; it++) { let need = Math.tan((c.fov * Math.PI) / 360);
    for (const zp of [zs, Pz + 0.5 * (zs - Pz)]) { const dP = zp - Pz; if (dP < 0.3) continue; const ycP = c.y + ((c.shift ?? 0) * dP * tP) / 960;
      for (const k of am) { const d = zp - k.z; if (d < 0.25) continue; const tc = Math.tan((k.fov * Math.PI) / 360), hw = d * tc + 0.04, hh = hw * (1080 / 1920), yc = k.y + ((k.shift ?? 0) * d * tc) / 960;
        const fr = zp === zs ? 1 : 0.8, nh = fr * (Math.abs(k.x - c.x) + hw) / (dP * M), nv = fr * (Math.abs(yc - ycP) + hh) / (dP * 1.75 * (1080 / 1920)); if (nh > need || nv > need) (s as any).dbg = [zp === zs ? 'b' : 'f', +nh.toFixed(2), +nv.toFixed(2), +k.z.toFixed(1), +Pz.toFixed(1)]; need = Math.max(need, nh, nv); } }
    tP = need * 1.03; }
  s.placa = { x: c.x, y: c.y, z: c.z, fov: (2 * Math.atan(tP) * 180) / Math.PI, shift: c.shift ?? 0 }; });
export const PLACAS = SH.map((s, i) => ({ i, set: s.set, cam: s.placa!, zs: s.zs ?? s.z, dbg: (s as any).dbg, m: s.m, e: s.e }));
export const INFO = SH.map((s) => ({ t0: +s.t0!.toFixed(3), set: s.set, e: s.e, tr: s.tr ?? "fade", flash: s.tr === "flash", wx: s.wx?.[0] ?? null, mapa: !!s.mapa, faixa: !!s.faixa, hits: (s.hits ?? []).length }));
export const MEIOS = SH.map((s) => +((s.t0! + Math.min(s.t1!, DUR)) / 2).toFixed(2));

const IMG = new Map<string, Promise<HTMLImageElement>>();
const img = (src: string) => { let p = IMG.get(src); if (!p) { p = new Promise((ok, erro) => { const im = new Image(); im.onload = () => ok(im); im.onerror = erro; im.src = src; }); IMG.set(src, p); } return p; };
const PRONTA = new Map<number, { b: HTMLImageElement; f: HTMLImageElement }>();
const carregar = async (i: number): Promise<void> => { try { await carregar0(i); } catch {} };
const carregar0 = async (i: number) => { if (PRONTA.has(i) || !SH[i] || !SH[i].set) return; const n = String(i).padStart(3, "0"); const [b, f] = await Promise.all([img(`placas/${n}_b.jpg`), img(`placas/${n}_f.png`)]); PRONTA.set(i, { b, f });
  for (const k of [...PRONTA.keys()]) if (k < i - 2) { PRONTA.delete(k); IMG.delete(`placas/${String(k).padStart(3, "0")}_b.jpg`); IMG.delete(`placas/${String(k).padStart(3, "0")}_f.png`); } };
const camada = (i: number, quem: "b" | "f", im: HTMLImageElement): Layer => {
  const s = SH[i], zs = s.zs ?? s.z, c = s.placa!, zp = quem === "b" ? zs : c.z + 0.5 * (zs - c.z), e = extensao(c, zp);
  return { key: `placa${i}${quem}`, z: zp, x0: e.x0, x1: e.x1, y0: e.y0, y1: e.y1, ppm: im.width / (e.x1 - e.x0), paint: (w) => { w.g.setTransform(1, 0, 0, 1, 0, 0); w.g.drawImage(im, 0, 0, w.g.canvas.width, w.g.canvas.height); } };
};
const desenha = (g: Ctx2, i: number, t: number) => {
  const sh = SH[i], lt = t - sh.t0!, u = clamp(lt / (sh.t1! - sh.t0!)), c = sh.cam!(u, lt);
  c.x += Math.sin(t * 0.7) * 0.012; c.y += Math.sin(t * 0.9 + 1) * 0.008;
  g.fillStyle = "#08060c"; g.fillRect(0, 0, VW, VH);
  const A = new Sc(t, lt, i);
  if (sh.mapa) { drawMapa(g, t, sh.mapa(t, lt)); sh.a(A, t, lt); A.A.sort((a, b) => b.z - a.z).forEach((it) => it.d(g, c)); A.fr.forEach((d) => d(g, c)); return; }
  const pl = PRONTA.get(i);
  if (pl) { const B = camada(i, "b", pl.b), Fr = camada(i, "f", pl.f); A.A.push({ z: 1e6, d: (gg, cc) => drawLayer(gg, cc, B) }); A.A.push({ z: Fr.z, d: (gg, cc) => drawLayer(gg, cc, Fr) }); }
  else A.fx(1e6, (gg) => { const gr = gg.createRadialGradient(VW / 2, VH * 0.55, 50, VW / 2, VH * 0.55, VW * 0.7); gr.addColorStop(0, "#2a2230"); gr.addColorStop(1, "#08060c"); gg.fillStyle = gr; gg.fillRect(0, 0, VW, VH); });
  sh.a(A, t, lt);
  if (A.bichos.length) { const zb = A.bichos.reduce((s, b) => s + b.z, 0) / A.bichos.length + 0.05; A.A.push({ z: zb, d: (gg, cc) => comContorno(gg, desenhaAnimais(A.bichos, cc), 3) }); }
  A.A.sort((a, b) => b.z - a.z).forEach((it) => it.d(g, c));
  if (sh.wx) weather(g, lt, sh.wx[0], sh.wx[1], sh.wx[2]);
  if (sh.set && ehNoite(sh.set)) { tint(g, "#1c2650", 0.62, "multiply"); tint(g, "#0a1030", 0.18, "lighten"); }
  else if (sh.set) { const lz = sh.set.split("@")[1]; if (lz === "tempestade" || lz === "cinza" || lz === "nublado" || lz === "nevoa" || lz === "misto") tint(g, "#5a6478", 0.28, "multiply"); if (lz === "sangue" || lz === "sangue2") tint(g, "#7a2a22", 0.22, "multiply"); }
  if (sh.hum) tint(g, sh.hum[0], sh.hum[1], "multiply");
  if (sh.sepia) { tint(g, "#c8a070", 0.42, "color"); tint(g, "#f0d8a8", 0.18, "multiply"); }
  A.fr.forEach((d) => d(g, c));
};
let BUF: HTMLCanvasElement | null = null, BUF2: HTMLCanvasElement | null = null, BLOOM: HTMLCanvasElement | null = null;
const tela = () => { const c = document.createElement("canvas"); c.width = VW; c.height = VH; return c; };
const DUR_TR: Record<string, number> = { corte: 0, fade: 0.35, flash: 0.14, whip: 0.3, passado: 1.1, escuro: 0.7 };
export const quadro = (g: Ctx2, t: number) => {
  let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1;
  desenha(g, i, t);
  const sh = SH[i], lt = t - sh.t0!, tr = sh.tr ?? "fade", dur = sh.fade ?? DUR_TR[tr] ?? 0.3, k = clamp(lt / Math.max(0.01, dur));
  const temAnterior = i > 0 && (PRONTA.has(i - 1) || SH[i - 1].mapa);
  if (k < 1 && temAnterior && tr !== "corte" && tr !== "escuro") {
    if (!BUF) BUF = tela(); const b = BUF.getContext("2d")!; b.setTransform(1, 0, 0, 1, 0, 0); desenha(b, i - 1, t);
    if (tr === "whip") { if (!BUF2) BUF2 = tela(); const n = BUF2.getContext("2d")!; n.drawImage(g.canvas, 0, 0); const e = smooth(k); g.fillStyle = "#000"; g.fillRect(0, 0, VW, VH);
      for (let j = 0; j < 4; j++) { const off = (j - 1.5) * 26 * Math.sin(Math.PI * k); g.globalAlpha = 0.28; g.drawImage(BUF, -e * VW + off, 0); g.drawImage(BUF2, (1 - e) * VW + off, 0); } g.globalAlpha = 1; }
    else if (tr === "passado") { if (!BUF2) BUF2 = tela(); const n = BUF2.getContext("2d")!; n.drawImage(g.canvas, 0, 0); const z = 1 + 0.14 * (1 - smooth(k));
      g.save(); g.translate(VW / 2, VH / 2); g.scale(z, z); g.drawImage(BUF2, -VW / 2, -VH / 2); g.restore();
      g.save(); g.globalAlpha = 1 - smooth(clamp(k * 1.6)); for (let y = 0; y < VH; y += 12) g.drawImage(BUF, 0, y, VW, 12, Math.sin(y * 0.03 + t * 9) * 30 * k, y, VW, 12); g.restore();
      tint(g, "#c8a070", 0.5 * (1 - k), "color"); glow(g, VW * (0.2 + 0.6 * k), VH * 0.5, VW * 0.6, "rgba(255,190,110,0.9)", 0.5 * Math.sin(Math.PI * k));
      g.fillStyle = `rgba(255,244,220,${0.45 * Math.max(0, 1 - k * 3)})`; g.fillRect(0, 0, VW, VH); }
    else { g.save(); g.globalAlpha = 1 - smooth(k); g.drawImage(BUF, 0, 0); g.restore(); }
  }
  if (tr === "flash" && lt < 0.35) { g.fillStyle = `rgba(255,246,228,${0.85 * (1 - lt / 0.35)})`; g.fillRect(0, 0, VW, VH); }
  if (tr === "escuro" && k < 1) { g.fillStyle = `rgba(0,0,0,${1 - smooth(k)})`; g.fillRect(0, 0, VW, VH); }
  const prox = SH[i + 1]; if (prox?.tr === "escuro" && prox.t0! - t < 0.35) { g.fillStyle = `rgba(0,0,0,${clamp(1 - (prox.t0! - t) / 0.35)})`; g.fillRect(0, 0, VW, VH); }
  // gradação nostálgica: brilho suave, tons quentes de filme antigo, pretos lavados, poeira e riscos, luz vazando
  if (!BLOOM) { BLOOM = document.createElement("canvas"); BLOOM.width = VW / 4; BLOOM.height = VH / 4; }
  const bl = BLOOM.getContext("2d")!; bl.filter = "blur(5px) brightness(1.25)"; bl.drawImage(g.canvas, 0, 0, VW / 4, VH / 4); bl.filter = "none";
  g.save(); g.globalCompositeOperation = "screen"; g.globalAlpha = 0.2; g.drawImage(BLOOM, 0, 0, VW, VH); g.restore();
  // gradação macabra: tons quentes de filme antigo, mas mais escuros e com contraste (sombras fundas)
  tint(g, "#ffcf8a", 0.12, "soft-light"); tint(g, "#b89060", 0.1, "color"); tint(g, "#6a5a5a", 0.2, "multiply"); tint(g, "#000000", 0.16, "soft-light"); tint(g, "#140c08", 0.06, "lighten");
  const vaz = 0.5 + 0.5 * Math.sin(t * 0.21 + 1.3); glow(g, VW * (0.05 + 0.9 * (0.5 + 0.5 * Math.sin(t * 0.07))), VH * 0.1, VW * 0.5, "rgba(255,170,90,0.6)", 0.09 * vaz);
  const fq = Math.floor(t * 24); g.save(); g.fillStyle = "rgba(30,20,12,0.55)"; for (let j = 0; j < 7; j++) { const h = hash(fq * 13 + j); if (h < 0.55) continue; g.beginPath(); g.arc(hash(fq + j * 7) * VW, hash(fq * 3 + j) * VH, 1 + hash(j + fq) * 2.5, 0, 7); g.fill(); }
  if (hash(fq * 0.37) > 0.82) { const x = hash(fq * 5.3) * VW; g.strokeStyle = "rgba(240,230,210,0.25)"; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 6, VH); g.stroke(); } g.restore();
  post(g, t, 0.95);
  if (sh.faixa) { const kk = sh.faixa * smooth(clamp(lt / 0.5)); g.fillStyle = "#000"; g.fillRect(0, 0, VW, 130 * kk); g.fillRect(0, VH - 130 * kk, VW, 130 * kk); }
  // legenda das falas dos personagens
  const fl = FALAS.find((x) => t >= x.t0 - 0.05 && t <= x.t1 + 0.35); if (fl) { const a = clamp((t - fl.t0 + 0.05) / 0.2) * clamp((fl.t1 + 0.35 - t) / 0.25); g.save(); g.globalAlpha = a; g.font = 'italic bold 46px "DejaVu Serif", serif'; g.textAlign = "center"; g.textBaseline = "middle";
    const w = g.measureText(fl.texto).width; g.fillStyle = "rgba(12,8,6,0.62)"; g.fillRect(VW / 2 - w / 2 - 34, VH - 196, w + 68, 76); g.fillStyle = "#f4e6c4"; g.fillText("“" + fl.texto + "”", VW / 2, VH - 158); g.restore(); }
  if (t < 0.5) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.5})`; g.fillRect(0, 0, VW, VH); }
  if (t > FIM_VOZ + 1.2 && t < DUR) { g.fillStyle = `rgba(0,0,0,${clamp((t - FIM_VOZ - 1.2) / 2.5)})`; g.fillRect(0, 0, VW, VH); }
};
/** antes de desenhar o quadro t, garante as placas do plano (e já pede as do próximo) */
export const preparar = async (t: number) => { await carregarMocap(); await carregarBichos(); let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1; await carregar(i); if (i > 0 && t - SH[i].t0! < 0.2) await carregar(i - 1); carregar(i + 1); };
(globalThis as any).VP = velPasso; (globalThis as any).DUR_CLIP = duracao;
