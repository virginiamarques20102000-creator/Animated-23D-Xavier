// "Why Medieval People Were Terrified of Werewolves" — ~20 min. Cenários 3D (placas pré-renderizadas) + personagens 2D com captura de movimento + lobos/lobisomem 3D com contorno.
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
// ---------------- "Werewolves": o elenco (ninguém repete os vídeos anteriores) ----------------
const C_ = (o: number, v: number, s: number, si: number, n: number, b: number, ru: number, ex: any = {}) => ({ olhudo: true, olho: Math.min(1.5, o * 1.2), vao: v, sob: s, sobI: si, nariz: n, boca: b, rugas: ru, cicatriz: 0, sardas: false, olheira: false, pupila: 1, unida: false, ...ex });
// Irlanda, 1182
const PADRE = O({ cara: C_(0.92, 1.02, 1.1, -1, 3, 0.9, 2, { olheira: true }), jacket: "#6a5236", dress: "#6a5236", pants: "#6a5236", boots: "#2a1e14", hat: "tonsure", hair: "#8a8274", beard: "#8a8274", belt: "#d8ccb0", cross: true, skin: "#f0caa4" });
const MENINO = O({ cara: C_(1.2, 1.0, 0.8, 1, 1, 0.8, 0, { sardas: true }), jacket: "#3a5a3a", pants: "#4a3a2a", boots: "#2a1e14", hat: "hood", cap: "#2e4a2e", hair: "#a8642a", build: "kid", skin: "#ffe0c4", belt: "#5a3a20" });
const VELHA = O({ cara: C_(0.8, 0.95, 1.0, -2, 3, 0.85, 3, { olheira: true, pupila: 0 }), jacket: "#6a6a6e", dress: "#6a6a6e", pants: "#6a6a6e", boots: "#2a2420", hat: "veil", cap: "#8a8a88", hair: "#d8d4cc", fur: "#7a7470", cloak: "#5a5652", skin: "#e8c8a8" });
const GERALDO = O({ cara: C_(0.88, 1.0, 1.35, 2, 4, 0.9, 1, { pupila: 0 }), jacket: "#141418", dress: "#141418", pants: "#141418", boots: "#0e0e10", hat: "tonsure", hair: "#5a3a22", cloak: "#5a1414", cross: true, belt: "#c9a24a", skin: "#f2cca8" });
// Inglaterra
const CNUT = O({ cara: C_(0.95, 1.05, 1.2, 0, 3, 1.0, 1), jacket: "#1e3a6a", pants: "#4a4a52", boots: "#2a1e14", hat: "crown", hair: "#d8b060", beard: "#d8b060", braid: true, cloak: "#7a1a1a", fur: "#d8d0c0", belt: "#c9a24a", skin: "#f4d4b4" });
const EDUARDO = O({ cara: C_(0.9, 0.98, 1.25, 1, 3, 0.95, 1, { unida: false, pupila: 0 }), jacket: "#a81e22", pants: "#3a2a20", boots: "#2a1a10", hat: "crown", hair: "#3a2414", beard: "#3a2414", cloak: "#2a1a3a", sash: "#e8c040", belt: "#c9a24a", skin: "#f0caa0" });
const CORBET = O({ cara: C_(0.86, 1.08, 1.4, 2.5, 4, 0.95, 1, { cicatriz: 1, pupila: 0 }), jacket: "#3a4a2a", pants: "#4a3a28", boots: "#3a2414", hat: "hood", cap: "#2e3a22", hair: "#6a3a1a", beard: "#6a3a1a", belt: "#5a3a20", skin: "#e8bf98" });
const DIARISTA = O({ cara: C_(0.98, 1.0, 1.0, 0, 2, 0.9, 1), jacket: "#2a3a5a", pants: "#3a3028", boots: "#2a2018", hat: "cap", cap: "#5a1a1a", hair: "#4a3a2a", belt: "#3a2a1a", skin: "#f2d2b0" });
// Bretanha (Marie de France)
const MARIE = O({ cara: C_(1.08, 1.0, 0.9, -1, 1, 0.85, 0), jacket: "#2a3e7a", dress: "#2a3e7a", pants: "#2a3e7a", boots: "#1a1a2a", hat: "veil", cap: "#f4efe4", hair: "#b88a4a", belt: "#c9a24a", necklace: true, skin: "#fbe0c8" });
const HENRIQUE = O({ cara: C_(0.92, 1.0, 1.3, 1.5, 3, 1.0, 1, { sardas: true }), jacket: "#7a1a1a", pants: "#3a2a20", boots: "#2a1a10", hat: "crown", hair: "#b8501e", beard: "#b8501e", cloak: "#1a2a4a", belt: "#c9a24a", skin: "#f8d8b8" });
const BISCLAV = O({ cara: C_(1.0, 1.02, 1.05, -0.5, 2, 0.95, 0), jacket: "#e8e4dc", pants: "#2a2a34", boots: "#2a1a10", hat: "hair", hair: "#2a1a12", beard: "#2a1a12", sash: "#1a1a1a", cloak: "#1e3a6a", belt: "#6a4a2a", skin: "#f2d0ac" });
const ESPOSA = O({ cara: C_(1.05, 0.96, 1.15, 2, 1, 0.8, 0, { pupila: 0 }), jacket: "#2e5a3a", dress: "#2e5a3a", pants: "#2e5a3a", boots: "#1a1a14", hat: "veil", cap: "#e8c040", hair: "#e0b870", belt: "#c9a24a", necklace: true, skin: "#fde4cc" });
const AMANTE = O({ cara: C_(0.95, 1.0, 1.5, 3, 2, 1.05, 0, { pupila: 0 }), jacket: "#7a1a2a", pants: "#1a1a1a", boots: "#1a1010", hat: "hair", hair: "#141010", moustache: "#141010", cloak: "#2a0e14", belt: "#c9a24a", skin: "#ecc8a0" });
const REIBRET = O({ cara: C_(0.9, 1.0, 1.1, -1, 3, 1.0, 2), jacket: "#f4efe4", pants: "#2a2a3a", boots: "#2a1a10", hat: "crown", hair: "#d8d0c0", beard: "#d8d0c0", beardLong: true, cloak: "#1e2a6a", fur: "#f4f0e8", belt: "#c9a24a", skin: "#f2d2b0" });
// Gervásio, Oto IV, Auvergne
const GERVASIO = O({ cara: C_(1.0, 1.05, 1.0, 0, 2, 0.9, 1, { olheira: true }), jacket: "#3a2a1a", dress: "#3a2a1a", pants: "#3a2a1a", boots: "#1e140c", hat: "cap", cap: "#1a1a1a", hair: "#6a5a4a", belt: "#a88a4a", skin: "#f0d0b0" });
const OTO = O({ cara: C_(0.85, 1.0, 1.4, 2, 4, 1.0, 1, { pupila: 0 }), jacket: "#141414", pants: "#4a4a4a", boots: "#2a1a10", hat: "crown", hair: "#c8a050", beard: "#c8a050", cloak: "#c9a24a", fur: "#f0e8d8", sash: "#e8c040", belt: "#c9a24a", skin: "#f2d2b0" });
const RAIMBAUD = O({ cara: C_(0.8, 1.1, 1.6, 3.5, 3, 1.1, 2, { olheira: true, cicatriz: 2, pupila: 0 }), jacket: "#5a4a3a", pants: "#4a3a2a", boots: "#2a2018", hat: "longhair", hair: "#3a2a1e", beard: "#3a2a1e", beardLong: true, fur: "#5a4e44", skin: "#d8b08a" });
const LENHADOR = O({ cara: C_(0.95, 1.0, 1.2, 0, 4, 1.0, 1), jacket: "#7a4a24", pants: "#4a3a2a", boots: "#2a1e14", hat: "hood", cap: "#5a3a1e", hair: "#8a5a2a", beard: "#8a5a2a", build: "stout", belt: "#3a2414", skin: "#e8b890" });
// médico grego e o doente
const PAULO = O({ cara: C_(0.95, 1.0, 1.0, 0, 3, 0.9, 2), jacket: "#e8e0cc", dress: "#e8e0cc", pants: "#e8e0cc", boots: "#6a4a2a", hat: "fillet", hair: "#2a2420", beard: "#2a2420", beardLong: true, cloak: "#2a4a6a", skin: "#e0b48a" });
const DOENTE = O({ cara: C_(0.7, 1.1, 1.8, 4, 3, 1.1, 2, { olheira: true, pupila: 0 }), jacket: "#8a8478", pants: "#6a6458", boots: "#3a342c", hat: "longhair", hair: "#3a342c", beard: "#3a342c", skin: "#d8ccb8" });
// Poligny, Dole
const BURGOT = O({ cara: C_(0.88, 1.05, 1.3, 2, 3, 1.0, 1, { olheira: true }), jacket: "#6a5a3a", pants: "#4a4030", boots: "#2a2018", hat: "hood", cap: "#4a3a24", hair: "#5a4a30", beard: "#5a4a30", skin: "#e8c098", belt: "#3a2a1a" });
const VERDUN = O({ cara: C_(1.05, 0.95, 1.1, 1, 2, 0.95, 0, { sardas: true }), jacket: "#4a5a4a", pants: "#3a3028", boots: "#2a2018", hat: "cap", cap: "#7a2a1a", hair: "#a86a3a", skin: "#f2cca8", belt: "#3a2a1a" });
const ESTRANHO = O({ cara: C_(0.75, 1.0, 1.7, 4, 2, 0.8, 0, { pupila: 0, olheira: true }), jacket: "#0e0e10", dress: "#0e0e10", pants: "#0e0e10", boots: "#08080a", hat: "hood", cap: "#0a0a0c", hair: "#0a0a0c", cloak: "#08080a", skin: "#d8d4cc" });
const INQUISIDOR = O({ cara: C_(0.82, 0.95, 1.5, 3, 4, 0.85, 2, { pupila: 0 }), jacket: "#f0ece4", dress: "#f0ece4", pants: "#f0ece4", boots: "#1a1414", hat: "tonsure", hair: "#5a5048", cloak: "#141414", cross: true, belt: "#141414", skin: "#ecc8a4" });
const GARNIER = O({ cara: C_(0.7, 1.15, 1.6, 4, 4, 1.1, 3, { olheira: true, cicatriz: 1, pupila: 0 }), jacket: "#5a5448", dress: "#5a5448", pants: "#4a4438", boots: "#2a2620", hat: "longhair", hair: "#6a6458", beard: "#6a6458", beardLong: true, skin: "#d4b08c" });
// Bedburg, Londres
const STUMPP = O({ cara: C_(0.85, 1.0, 1.4, 2.5, 4, 1.05, 2, { olheira: true, pupila: 0 }), jacket: "#5a3a24", pants: "#3a3028", boots: "#2a1e14", hat: "cap", cap: "#3a3a30", hair: "#3a2a1a", beard: "#3a2a1a", build: "stout", belt: "#2a1a10", skin: "#e4b890" });
const STUMPP_PRESO = O({ ...STUMPP, hat: "hair", jacket: "#6a6050", belt: undefined });
const JUIZ_BED = O({ cara: C_(0.9, 1.0, 1.3, 1, 3, 0.9, 2), jacket: "#1a1a1a", dress: "#1a1a1a", pants: "#1a1a1a", boots: "#0e0e0e", hat: "cap", cap: "#0e0e0e", hair: "#d8d0c0", beard: "#d8d0c0", scarf: "#f4f0e8", skin: "#f0caa4" });
const IMPRESSOR = O({ cara: C_(1.0, 1.0, 1.0, 0, 2, 1.0, 1, { sardas: true }), jacket: "#4a3a2a", pants: "#3a3028", boots: "#2a2018", hat: "cap", cap: "#2a2a2a", hair: "#a87a4a", moustache: "#a87a4a", belt: "#e8e0d0", skin: "#f8dcc0" });
// Angers, Paris, Gasconha, Bordeaux
const ROULET = O({ cara: C_(1.15, 1.1, 0.9, -2, 2, 1.1, 1, { olheira: true }), jacket: "#7a6a52", pants: "#5a5040", boots: "#3a3028", hat: "hair", hair: "#7a5a32", skin: "#e8c8a0" });
const JEAN = O({ cara: C_(1.12, 1.05, 1.0, 1.5, 1, 1.05, 0, { sardas: true, olheira: true }), jacket: "#6a5a3a", pants: "#5a4a32", boots: "#3a2e20", hat: "hair", hair: "#5a3a1a", fur: "#6e6660", cloak: "#5a5450", build: "kid", skin: "#e8c094" });
const JEAN_ADULTO = O({ ...JEAN, build: undefined, cara: C_(0.78, 1.1, 1.6, 3.5, 2, 1.1, 1, { olheira: true, pupila: 0 }), hair: "#3a2a1a", hat: "longhair", skin: "#d8c0a0" });
const MENINA = O({ cara: C_(1.2, 1.0, 0.85, -1, 1, 0.8, 0), jacket: "#b86a3a", dress: "#b86a3a", pants: "#b86a3a", boots: "#3a2a1a", hat: "veil", cap: "#efe8da", hair: "#d8b060", build: "kid", skin: "#fde4cc" });
const PROMOTOR = O({ cara: C_(0.8, 0.95, 1.6, 3.5, 4, 0.85, 1, { pupila: 0 }), jacket: "#141418", dress: "#141418", pants: "#141418", boots: "#0e0e10", hat: "cap", cap: "#141418", hair: "#2a2420", scarf: "#f4f0e8", skin: "#ecc8a4" });
const JUIZ = O({ cara: C_(0.92, 1.0, 1.15, -1, 3, 0.95, 3, { olheira: true }), jacket: "#9a1418", dress: "#9a1418", pants: "#9a1418", boots: "#1a0e0e", hat: "cap", cap: "#141010", hair: "#e8e4dc", beard: "#e8e4dc", fur: "#f4f0e8", skin: "#f0caa4" });
const LANCRE = O({ cara: C_(0.9, 1.0, 1.3, 2, 3, 0.9, 1), jacket: "#1a1a20", pants: "#1a1a20", boots: "#0e0e10", hat: "cap", cap: "#1a1a20", hair: "#3a2a1a", beard: "#3a2a1a", moustache: "#3a2a1a", scarf: "#f8f4ec", cloak: "#0e0e14", skin: "#f2d0ac" });
const FREIRA = (id: number) => O({ jacket: "#1a1a1a", dress: "#1a1a1a", pants: "#1a1a1a", boots: "#0e0e0e", hat: "veil", cap: id % 2 ? "#f4f0e8" : "#1a1a1a", skin: pega(PELE, id, 3) });
// figurantes
const aldeaoGen = (id: number): Outfit => { const r = (k: number) => hash(id * 5.77 + k * 2.31), j = pega(["#8a7a5a", "#5a6a4a", "#7a5a3a", "#a88a5a", "#6a4a3a", "#4a5a6a", "#9a6a3a", "#5a5a4a", "#b89868"], id, 11), cab = pega(CABELO, id, 12), pele = pega(PELE, id, 13), mulher = r(14) < 0.4, crianca = r(15) < 0.1;
  if (mulher) return O({ jacket: j, pants: j, dress: j, hat: r(16) < 0.6 ? "veil" : "bonnet", cap: pega(["#f4efe4", "#e0d8c8", "#c8b898", "#8a3a2a"], id, 17), hair: cab, skin: pele, build: crianca ? "kid" : undefined, belt: r(18) < 0.6 ? "#e8e0d0" : undefined });
  return O({ jacket: j, pants: pega(["#4a4030", "#5a4a3a", "#3a3a32", "#6a5a44"], id, 19), hat: crianca ? "hair" : pega(["cap", "hood", "hair", "cap"], id, 20), cap: pega(["#4a3a2a", "#7a2a1a", "#2a3a2a", "#5a5a5a", "#a88a5a"], id, 21), hair: cab, beard: !crianca && r(22) < 0.5 ? cab : undefined, moustache: !crianca && r(23) < 0.25 ? cab : undefined, skin: pele, build: crianca ? "kid" : r(24) < 0.18 ? "stout" : undefined, belt: r(25) < 0.6 ? "#3a2a1a" : undefined }); };
const cacadorGen = (id: number): Outfit => { const r = (k: number) => hash(id * 3.91 + k * 1.13), cab = pega(CABELO, id, 31); return O({ jacket: pega(["#3a4a2a", "#4a3a24", "#2e3a2a", "#5a4a2a"], id, 32), pants: "#3a3024", boots: "#3a2414", hat: r(33) < 0.6 ? "hood" : "cap", cap: pega(["#2e3a22", "#4a3a24", "#5a2a1a"], id, 34), hair: cab, beard: r(35) < 0.6 ? cab : undefined, skin: pega(PELE, id, 36), belt: "#5a3a20" }); };
const saxaoGen = (id: number): Outfit => { const r = (k: number) => hash(id * 2.63 + k * 4.07), cab = pega(["#d8b060", "#a86a3a", "#8a5a2a", "#d8d0b8", "#6a3a1a"], id, 41); return O({ jacket: pega(["#1e3a6a", "#7a1a1a", "#3a5a3a", "#8a6a2a", "#5a3a5a"], id, 42), pants: "#4a4038", boots: "#2a1e14", hat: "hair", hair: cab, beard: r(43) < 0.7 ? cab : undefined, moustache: r(44) < 0.3 ? cab : undefined, cloak: pega(["#3a2a1a", "#2a3a4a", "#4a1a1a"], id, 45), fur: r(46) < 0.4 ? "#6a5a48" : undefined, belt: "#c9a24a", skin: pega(PELE, id, 47) }); };
const cortesaoGen = (id: number): Outfit => { const r = (k: number) => hash(id * 6.37 + k * 2.9), cab = pega(CABELO, id, 51), mulher = r(52) < 0.35, j = pega(["#1e3a6a", "#6a1a2a", "#2a5a3a", "#5a2a6a", "#8a6a2a", "#e8e0d0", "#1a4a5a"], id, 53);
  if (mulher) return O({ jacket: j, pants: j, dress: j, hat: "veil", cap: pega(["#f4efe4", "#e8c040", "#c8b898"], id, 54), hair: cab, skin: pega(PELE, id, 55), belt: "#c9a24a", necklace: r(56) < 0.6 });
  return O({ jacket: j, dress: r(57) < 0.4 ? j : undefined, pants: pega(["#2a2a3a", "#3a2a20", "#4a4a4a"], id, 58), hat: r(59) < 0.3 ? "fillet" : "hair", hair: cab, beard: r(60) < 0.5 ? cab : undefined, cloak: pega(["#1a2a4a", "#4a1a1a", "#2a3a1a", "#e8e0d0"], id, 61), fur: r(62) < 0.3 ? "#f4f0e8" : undefined, belt: "#c9a24a", skin: pega(PELE, id, 63) }); };
const juizGen = (id: number): Outfit => { const cab = pega(["#e8e4dc", "#9a9a9a", "#2a1a12", "#5a4a3a", "#d8d0b8"], id, 71); return O({ jacket: "#9a1418", dress: "#9a1418", pants: "#9a1418", boots: "#1a0e0e", hat: "cap", cap: "#141010", hair: cab, beard: hash(id * 1.7) < 0.6 ? cab : undefined, fur: hash(id * 2.3) < 0.5 ? "#f4f0e8" : undefined, skin: pega(PELE, id, 72) }); };
const fradeGen = (id: number): Outfit => { const c0 = pega(["#5a4a36", "#4a3a2a", "#6a5a42"], id, 81); return O({ jacket: c0, dress: c0, pants: c0, boots: "#2a1e14", hat: "tonsure", hair: pega(CABELO, id, 82), belt: "#e8e0d0", cross: hash(id * 3.3) < 0.5, skin: pega(PELE, id, 83) }); };
const soldadoGen = (id: number): Outfit => { const r = (k: number) => hash(id * 4.41 + k * 3.3), cab = pega(CABELO, id, 91); return O({ jacket: pega(["#5a1a1a", "#3a3a3a", "#e8dcc0", "#2a3a5a"], id, 92), pants: "#4a4038", boots: "#2a2018", malha: r(93) < 0.5, hat: pega(["cap", "nasal", "hair"], id, 94), cap: "#6a6a6a", hair: cab, beard: r(95) < 0.5 ? cab : undefined, skin: pega(PELE, id, 96), belt: "#3a2a1a" }); };
const ID = { LOBO: 1, PADRE: 2, CAV: 3, REI: 4, GERV: 5, RAIM: 6, STU: 7, JEAN: 8, JUIZ: 9, MENINO: 10, VELHA: 11, GER: 12, CNUT: 13, EDW: 14, COR: 15, MAR: 16, HEN: 17, ESP: 18, AMA: 19, OTO: 20, LEN: 21, PAU: 22, BUR: 23, VER: 24, NEG: 25, INQ: 26, GAR: 27, ROU: 28, LAN: 29, PROM: 30, IMP: 31, MENINA: 32, DIAR: 33, DOE: 34, LOBA: 35, POVO: 40 };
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

// ---------------- objetos novos (Werewolves) ----------------
Object.assign(SPR, {
  pele: SP("pele", 2.1, 0.7, 260, (W) => { W.poly([[-0.95, 0.04], [0.55, 0.02], [0.95, 0.14], [0.78, 0.32], [0.3, 0.36], [-0.4, 0.34], [-0.95, 0.22]], "#6e6a66", 2.5); W.poly([[0.62, 0.3], [0.78, 0.5], [0.84, 0.3]], "#5a5450", 2); W.poly([[0.82, 0.24], [1.0, 0.16], [0.86, 0.1]], "#4a4642", 2);
    W.line([[-0.95, 0.14], [-1.05, 0.3]], 6, "#5a5450"); for (let k = 0; k < 12; k++) W.line([[-0.8 + k * 0.13, 0.12], [-0.76 + k * 0.13, 0.3]], 1.2, "#4a4642"); }),
  roupas: SP("roupas", 1.1, 0.45, 400, (W) => { W.poly([[-0.45, 0.02], [0.45, 0.02], [0.42, 0.14], [-0.42, 0.14]], "#e8e4dc", 2); W.poly([[-0.4, 0.14], [0.4, 0.14], [0.36, 0.26], [-0.36, 0.26]], "#1e3a6a", 2); W.poly([[-0.3, 0.26], [0.3, 0.26], [0.26, 0.36], [-0.26, 0.36]], "#2a2a34", 2); W.line([[-0.45, 0.2], [0.5, 0.18]], 3, "#6a4a2a"); }),
  cinto: SP("cinto", 1.0, 0.3, 500, (W) => { W.line([[-0.45, 0.08], [-0.2, 0.14], [0.1, 0.1], [0.4, 0.15]], 9, "#5a5450"); for (let k = 0; k < 9; k++) W.line([[-0.42 + k * 0.1, 0.1], [-0.4 + k * 0.1, 0.18]], 1, "#3a3632"); W.rect(0.36, 0.08, 0.1, 0.12, "#c9a24a", 1.5); }),
  panfleto: SP("panfleto", 1.3, 1.7, 300, (W) => { W.rect(-0.6, 0.02, 1.2, 1.6, "#e8dcc0", 2.5); W.rect(-0.5, 1.2, 1.0, 0.3, "#e8dcc0", 1); for (let k = 0; k < 3; k++) W.line([[-0.45, 1.44 - k * 0.09], [0.45, 1.44 - k * 0.09]], 4, "#1a1410");
    W.rect(-0.48, 0.42, 0.96, 0.7, "#e8dcc0", 2); W.poly([[-0.38, 0.6], [-0.2, 0.86], [0.05, 0.84], [0.2, 0.98], [0.26, 0.86], [0.4, 0.8], [0.3, 0.6], [0.2, 0.52], [-0.3, 0.52]], "#1a1410", 1); for (let k = 0; k < 5; k++) W.line([[-0.45, 0.32 - k * 0.06], [0.45, 0.32 - k * 0.06]], 2, "#3a3028"); }),
  catre: SP("catre", 2.4, 0.7, 220, (W) => { W.rect(-1.1, 0.0, 2.2, 0.35, "#8a7a40", 2); for (let k = 0; k < 18; k++) W.line([[-1.05 + k * 0.12, 0.32], [-1.0 + k * 0.12, 0.42]], 1.2, "#a8904a"); }),
  pote: SP("pote", 0.5, 0.5, 600, (W) => { W.poly([[-0.16, 0.02], [0.16, 0.02], [0.2, 0.2], [0.12, 0.34], [-0.12, 0.34], [-0.2, 0.2]], "#5a6a4a", 2); W.rect(-0.13, 0.34, 0.26, 0.06, "#3a2a1a", 1.5); }),
  tora: SP("tora", 1.8, 0.6, 300, (W) => { W.rect(-0.8, 0.02, 1.6, 0.4, "#6a4a2a", 2.5); W.ell(0.8, 0.22, 0.08, 0.2, "#c8a070", 2); W.line([[0.1, 0.42], [0.25, 0.9]], 4, "#7a5530"); W.poly([[0.18, 0.84], [0.4, 0.92], [0.36, 0.76]], "#9aa2ac", 1.5); }),
});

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
const OLHUDOS = new Map<string, Outfit>();
/** todo figurante ganha olhos esbugalhados (cada um de um tamanho, sobrancelha e nariz próprios) */
const olhudo = (o: Outfit, id: number) => { const k = id + "|" + o.jacket + (o.hat ?? ""); let r = OLHUDOS.get(k); if (!r) { r = { ...o, cara: { ...(o.cara ?? {}), olhudo: true, olho: 1.0 + hash(id * 5.31) * 0.4, sob: 0.8 + hash(id * 2.7) * 1.0, sobI: (hash(id * 3.9) - 0.5) * 6 } }; OLHUDOS.set(k, r); } return r; };
class Sc {
  A: Item[] = []; fr: ((g: Ctx2, c: Cam) => void)[] = []; bichos: Animal[] = [];
  constructor(public t: number, public lt = 0, public base = 0) {}
  /** tempo (s, dentro do plano) do instante absoluto t do filme */
  em(tAbs: number) { return tAbs - (this.t - this.lt); }
  /** id único de figurante neste plano (ninguém se repete entre planos) */
  fig(k: number) { return 100000 + this.base * 1000 + k; }
  /** boneco animado. Animações de uma vez só tocam a partir de `atraso` (s no plano) e depois passam suavemente para `depois`;
   *  animações de andar só valem com deslocamento real (anda: true) — nada de andar parado no lugar */
  b(bn: B2) { if (bn.o.cara?.olho === undefined) bn = { ...bn, o: olhudo(bn.o, bn.id) }; const t = this.t, fal = falando(bn.id, t);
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
    const clip = ex.clip ?? (ex.corre ? "Jog_Fwd_Loop" : "Walk_Loop"), v = velPasso(clip) * escDe(o, ex.esc), L = Math.hypot(x1 - x0, z1 - z0), dur = L / v, u = this.lt - t0, k = clamp(u / dur);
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
  /** lobo 3D (Quaternius, CC0): parado, andando de (x,z) até (x1,z1), correndo, uivando (cabeça para cima), saltando, deitado */
  lobo(id: number, x: number, z: number, ex: { giro?: number; x1?: number; z1?: number; t0?: number; corre?: boolean; uiva?: number; salto?: number; deita?: number; cor?: string; esc?: number; tipo?: "Wolf" | "Dog"; y?: number } = {}) {
    const t = this.t, tipo = ex.tipo ?? "Wolf", cor = ex.cor ?? (tipo === "Wolf" ? ["#3e3a36", "#2e2a28", "#4a4440", "#26221e", "#463e36"][id % 5] : ["#6a4426", "#c8b8a0", "#2a1e18", "#8a6a4a"][id % 4]);
    if (ex.x1 !== undefined && ex.z1 !== undefined) { const v = ex.corre ? 4.2 : 1.1, L = Math.hypot(ex.x1 - x, ex.z1 - z), u = this.lt - (ex.t0 ?? 0), k = clamp(u * v / Math.max(L, 0.01)), dir = Math.atan2(ex.x1 - x, -(ex.z1 - z));
      const anda = k > 0 && k < 1; this.bichos.push({ tipo, id, x: lerp(x, ex.x1, k), z: lerp(z, ex.z1, k), giro: ex.giro ?? dir, clip: anda ? "Walking" : "Idle", t: anda ? u * (ex.corre ? 2.6 : 1) : t + hash(id) * 3, cor, esc: ex.esc, y: ex.y, salto: ex.corre && anda ? Math.abs(Math.sin(u * 7)) * 0.25 : 0 }); return; }
    this.bichos.push({ tipo, id, x, z, giro: ex.giro ?? 0, clip: ex.deita ? "Idle" : "Idle", t: t + hash(id) * 3, cor, esc: ex.esc, uiva: ex.uiva, salto: ex.salto, deita: ex.deita, y: ex.y }); }
  /** o lobisomem 3D (CC0): andar, correr, atacar, farejar, mostrar os dentes, morrer */
  lobisomem(id: number, x: number, z: number, ex: { clip?: string; giro?: number; x1?: number; z1?: number; t0?: number; corre?: boolean; atraso?: number; esc?: number } = {}) {
    if (ex.x1 !== undefined && ex.z1 !== undefined) { const v = ex.corre ? 4.6 : 1.3, L = Math.hypot(ex.x1 - x, ex.z1 - z), u = this.lt - (ex.t0 ?? 0), k = clamp(u * v / Math.max(L, 0.01)), dir = Math.atan2(ex.x1 - x, -(ex.z1 - z)), anda = k > 0 && k < 1;
      this.bichos.push({ tipo: "Lobisomem", id, x: lerp(x, ex.x1, k), z: lerp(z, ex.z1, k), giro: ex.giro ?? dir, clip: anda ? (ex.corre ? "run-loop" : "walk-loop") : "idle_sniff", t: anda ? u : this.t + hash(id) * 3, esc: ex.esc }); return; }
    const clip = ex.clip ?? "idle-loop", loop = clip.endsWith("loop") || clip === "idle_sniff" || clip === "idle_bare_teeth"; const u = this.lt - (ex.atraso ?? 0);
    this.bichos.push({ tipo: "Lobisomem", id, x, z, giro: ex.giro ?? 0, clip, t: loop ? this.t + hash(id) * 3 : Math.max(0, Math.min(u, 0.66)), esc: ex.esc }); }
  /** matilha: n lobos espalhados (alguns andando, um uivando) */
  matilha(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, ex: { anda?: number; giro?: number; uiva?: boolean; cor?: string } = {}) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 7.3)), z = lerp(z0, z1, hash(seed + i * 3.9)), id = 300 + seed + i; const gi = ex.giro ?? (hash(id * 1.9) - 0.5) * 2.4;
      if (ex.anda && hash(id * 2.7) < 0.7) this.lobo(id, x, z, { x1: x + Math.sin(gi) * ex.anda, z1: z - Math.cos(gi) * ex.anda, t0: hash(id) * 1.5, cor: ex.cor }); else this.lobo(id, x, z, { giro: gi, uiva: ex.uiva && i === 0 ? 1 : undefined, cor: ex.cor }); } }
  povo(gen: (id: number) => Outfit, n: number, x0: number, x1: number, z0: number, z1: number, seed: number, f: (i: number) => Partial<B2> = () => ({})) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 7.1)), z = lerp(z0, z1, hash(seed + i * 3.7)), id = this.fig(seed + i), ff = f(i);
      const clips = ["Idle_Loop", "Idle_Talking_Loop", "Idle_FoldArms_Loop", "Idle_Loop", "Idle_Talking_Loop"]; this.b({ o: gen(id), id, x, z, clip: clips[Math.floor(hash(id * 1.3) * clips.length)], giro: (hash(id * 4.1) - 0.5) * 0.9, ...ff }); } }
}
// ---------------- o mapa: Europa ocidental como uma XILOGRAVURA impressa (estilo novo do canal para "Werewolves") ----------------
// papel creme com fibras e manchas, mar em hachuras de buril, costa em tinta preta grossa com linhas d'água,
// florestas e montes em glifos de gravura, rastro de PEGADAS DE LOBO entre os lugares, cidades como castelinhos com carimbo vermelho,
// lua gravada no canto, título numa fita, leve desregistro do vermelho (como impressão de 1590)
type LL = [number, number];
const CONT: LL[] = [[-9.3, 43.2], [-8.0, 43.7], [-5.8, 43.6], [-4.0, 43.4], [-1.8, 43.4], [-1.3, 44.5], [-1.2, 45.8], [-2.2, 47.1], [-3.2, 47.6], [-4.4, 47.9], [-4.7, 48.4], [-3.5, 48.8], [-2.5, 48.6], [-1.6, 48.7], [-1.4, 49.1], [-1.9, 49.7],
  [-1.2, 49.65], [0.1, 49.4], [1.0, 49.9], [1.6, 50.2], [1.8, 50.9], [2.5, 51.1], [3.4, 51.4], [4.2, 52.0], [4.7, 52.9], [5.4, 53.3], [6.9, 53.5], [8.0, 53.6], [8.7, 53.9], [8.6, 55.3], [8.1, 56.6], [9.6, 57.5], [10.5, 57.6], [10.2, 56.6], [10.6, 56.1],
  [9.8, 55.0], [10.2, 54.4], [11.0, 54.0], [12.4, 54.4], [13.8, 54.1], [14.5, 53.9], [24, 54.5], [24, 46], [19.4, 42.0], [15.5, 44], [13.6, 45.6], [12.3, 45.3], [12.4, 44.2], [13.6, 43.5], [14.7, 42.1], [16.2, 41.9], [18.5, 40.1], [17, 39], [16.6, 38.4],
  [15.6, 38.2], [15.8, 39.8], [14.0, 40.8], [12.2, 41.8], [10.5, 42.9], [10.2, 43.9], [8.9, 44.4], [7.5, 43.8], [6.0, 43.1], [4.7, 43.4], [3.1, 43.0], [3.2, 41.9], [0.9, 41.0], [-0.3, 39.5], [0.2, 38.7], [-2.0, 36.7], [-5.6, 36.0], [-6.4, 36.9], [-8.9, 37.0], [-8.8, 40.1], [-8.9, 42.0]];
const ILHAS: LL[][] = [
  [[-5.7, 50.0], [-3.5, 50.3], [-1.0, 50.7], [1.4, 51.1], [1.7, 52.6], [0.3, 53.0], [0.2, 53.5], [-0.3, 54.0], [-1.3, 54.7], [-1.6, 55.6], [-2.6, 56.0], [-1.8, 57.5], [-3.4, 58.6], [-5.0, 58.6], [-5.7, 57.0], [-5.6, 55.7], [-4.9, 55.0], [-3.3, 54.9], [-3.4, 54.2], [-3.0, 53.4], [-4.6, 53.3], [-4.2, 52.3], [-5.2, 51.8], [-4.0, 51.6], [-3.0, 51.5], [-4.2, 51.2]],
  [[-6.0, 52.2], [-6.2, 53.3], [-6.0, 54.0], [-5.5, 54.6], [-6.2, 55.2], [-7.3, 55.4], [-8.3, 55.2], [-8.6, 54.3], [-10.0, 54.2], [-9.9, 53.4], [-9.5, 52.6], [-10.4, 52.1], [-9.8, 51.5], [-8.3, 51.7], [-7.0, 52.1]],
  [[8.4, 39.0], [9.6, 39.1], [9.8, 40.9], [9.2, 41.3], [8.2, 40.9], [8.4, 39.9]], [[8.6, 41.4], [9.4, 41.4], [9.5, 42.9], [9.3, 43.0], [8.6, 42.3]], [[12.4, 37.8], [13.3, 38.2], [15.6, 38.3], [15.1, 37.0], [14.3, 37.0], [12.6, 37.6]]];
const REGIOES: Record<string, { nome: string; rot: LL; r: number }> = {
  irlanda: { nome: "HIBERNIA", rot: [-8.0, 53.2], r: 1.9 }, inglaterra: { nome: "ANGLIA", rot: [-1.6, 52.4], r: 2.2 }, bretanha: { nome: "BRITANNIA MINOR", rot: [-3.0, 48.0], r: 1.3 },
  franca: { nome: "FRANCIA", rot: [1.6, 47.2], r: 2.8 }, auvergne: { nome: "ARVERNIA", rot: [3.0, 45.4], r: 1.1 }, borgonha: { nome: "BURGUNDIA", rot: [5.6, 46.9], r: 1.1 },
  imperio: { nome: "IMPERIUM", rot: [10.5, 50.6], r: 3.0 }, gasconha: { nome: "VASCONIA", rot: [-0.6, 44.0], r: 1.1 }, renania: { nome: "RHENUS", rot: [6.9, 50.6], r: 0.9 },
};
const CIDADES: Record<string, LL> = { meath: [-6.7, 53.6], ossory: [-7.25, 52.65], london: [-0.12, 51.5], gloucester: [-2.24, 51.86], tilbury: [0.36, 51.46], brittany: [-2.8, 48.1], paris: [2.35, 48.85], clermont: [3.08, 45.78],
  poligny: [5.7, 46.84], dole: [5.49, 47.09], bedburg: [6.57, 51.0], cologne: [6.96, 50.94], angers: [-0.55, 47.47], bordeaux: [-0.58, 44.84], landes: [-0.9, 44.2], brunswick: [10.52, 52.27], winchester: [-1.31, 51.06] };
type EstadoMapa = { cx: number; cy: number; zoom: number; rotulos?: number; regioes?: Record<string, number>; titulo?: string; tt?: number; lua?: number;
  cidades?: { n: string; t0: number; rotulo?: string; fogo?: number }[]; rastros?: { de: LL; para: LL; t0: number; dur: number; curva?: number }[]; lobos?: { p: LL; t0: number }[] };
let PAPEL: HTMLCanvasElement | null = null;
const papel = () => { if (PAPEL) return PAPEL; const c = document.createElement("canvas"); c.width = VW; c.height = VH; const g = c.getContext("2d")!; g.fillStyle = "#e6d8b8"; g.fillRect(0, 0, VW, VH); const r = rng(1589);
  for (let i = 0; i < 9000; i++) { g.strokeStyle = `rgba(${120 + r() * 60},${100 + r() * 40},${60 + r() * 30},${r() * 0.12})`; g.lineWidth = 0.6 + r(); g.beginPath(); const x = r() * VW, y = r() * VH; g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 16, y + (r() - 0.5) * 6); g.stroke(); }
  for (let i = 0; i < 40; i++) { const x = r() * VW, y = r() * VH, rr = 20 + r() * 120; const s = g.createRadialGradient(x, y, 0, x, y, rr); s.addColorStop(0, `rgba(150,110,50,${0.05 + r() * 0.08})`); s.addColorStop(0.8, "rgba(150,110,50,0.03)"); s.addColorStop(1, "rgba(150,110,50,0)"); g.fillStyle = s; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(110,70,30,${0.15 + r() * 0.25})`; g.beginPath(); g.arc(r() * VW, r() * VH, 0.8 + r() * 2.4, 0, 7); g.fill(); }
  const vg = g.createRadialGradient(VW / 2, VH / 2, VH * 0.4, VW / 2, VH / 2, VW * 0.7); vg.addColorStop(0, "rgba(90,60,20,0)"); vg.addColorStop(1, "rgba(90,60,20,0.45)"); g.fillStyle = vg; g.fillRect(0, 0, VW, VH);
  g.strokeStyle = "#1a1410"; g.lineWidth = 6; g.strokeRect(30, 30, VW - 60, VH - 60); g.lineWidth = 1.5; g.strokeRect(44, 44, VW - 88, VH - 88);
  for (let x = 44; x < VW - 44; x += 24) { g.fillStyle = ((x / 24) | 0) % 2 ? "#1a1410" : "#e6d8b8"; g.fillRect(x, 36, 24, 6); g.fillRect(x, VH - 42, 24, 6); } PAPEL = c; return c; };
const projM = (e: EstadoMapa) => { const k = 92 * e.zoom, cl = Math.cos((50 * Math.PI) / 180); return (p: LL): [number, number] => [VW / 2 + (p[0] - e.cx) * cl * k, VH / 2 - (p[1] - e.cy) * k]; };
const contorno = (g: Ctx2, pts: [number, number][], novo = true) => { if (novo) g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); };
const letra = (g: Ctx2, txt: string, x: number, y: number, tam: number, cor0 = "#1a1410", a = 1, it = false) => { g.save(); g.globalAlpha = a; g.font = `${it ? "italic " : ""}bold ${tam}px "DejaVu Serif", serif`; g.textAlign = "center"; g.textBaseline = "middle"; (g as any).letterSpacing = `${tam * 0.22}px`;
  g.lineWidth = tam * 0.28; g.strokeStyle = "rgba(230,216,184,0.9)"; g.strokeText(txt, x, y); g.fillStyle = cor0; g.fillText(txt, x, y); g.restore(); };
const pegada = (g: Ctx2, x: number, y: number, an: number, s: number, a: number) => { g.save(); g.translate(x, y); g.rotate(an + Math.PI / 2); g.globalAlpha = a; g.fillStyle = "#7a1410"; g.beginPath(); g.ellipse(0, 2 * s, 3.2 * s, 2.8 * s, 0, 0, 7); g.fill();
  for (const [dx, dy] of [[-3.4, -2.2], [-1.2, -4.4], [1.2, -4.4], [3.4, -2.2]]) { g.beginPath(); g.ellipse(dx * s, dy * s, 1.1 * s, 1.5 * s, 0, 0, 7); g.fill(); } g.restore(); };
const castelinho = (g: Ctx2, x: number, y: number, s: number) => { g.save(); g.translate(x, y); g.fillStyle = "#e6d8b8"; g.strokeStyle = "#1a1410"; g.lineWidth = 1.8; g.beginPath(); g.rect(-9 * s, -10 * s, 18 * s, 10 * s); g.fill(); g.stroke();
  for (const dx of [-9, 4]) { g.beginPath(); g.rect(dx * s, -18 * s, 5 * s, 8 * s); g.fill(); g.stroke(); } g.beginPath(); g.moveTo(-2 * s, -10 * s); g.lineTo(0, -22 * s); g.lineTo(2 * s, -10 * s); g.stroke(); g.fillStyle = "#1a1410"; g.fillRect(-2 * s, -6 * s, 4 * s, 6 * s); g.restore(); };
const loboGravura = (g: Ctx2, x: number, y: number, s: number, a: number) => { g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha = a; g.fillStyle = "#1a1410"; g.beginPath();
  g.moveTo(-30, 0); g.lineTo(-22, -14); g.lineTo(-6, -16); g.lineTo(10, -18); g.lineTo(18, -30); g.lineTo(20, -22); g.lineTo(26, -26); g.lineTo(24, -16); g.lineTo(34, -12); g.lineTo(26, -8); g.lineTo(18, -8); g.lineTo(16, 0); g.lineTo(18, 14); g.lineTo(13, 14); g.lineTo(10, 2); g.lineTo(-14, 2); g.lineTo(-18, 14); g.lineTo(-23, 14); g.lineTo(-22, 0); g.lineTo(-36, 8); g.lineTo(-40, 4); g.closePath(); g.fill();
  g.strokeStyle = "#e6d8b8"; g.lineWidth = 1; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-18 + i * 6, -12); g.lineTo(-22 + i * 6, -2); g.stroke(); } g.restore(); };
const drawMapa = (g: Ctx2, t: number, e: EstadoMapa) => {
  const pr = projM(e), C0 = CONT.map(pr), IL = ILHAS.map((p) => p.map(pr)), s = Math.sqrt(e.zoom);
  g.drawImage(papel(), 0, 0);
  const terra = (novo = true) => { contorno(g, C0, novo); IL.forEach((p) => { p.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); }); };
  // mar: hachura horizontal de buril, mais densa longe da costa
  g.save(); g.beginPath(); g.rect(0, 0, VW, VH); terra(false); g.clip("evenodd"); g.strokeStyle = "rgba(26,20,16,0.55)"; g.lineWidth = 1.1; for (let y = 48; y < VH - 44; y += 7) { g.beginPath(); for (let x = 48; x <= VW - 44; x += 16) { const yy = y + Math.sin(x * 0.02 + y * 0.11) * 1.4; x > 48 ? g.lineTo(x, yy) : g.moveTo(x, yy); } g.stroke(); } g.restore();
  // linhas d'água acompanhando a costa (papel aparece perto da terra)
  g.save(); terra(); for (const [w, a] of [[34, 0.9], [22, 0.0], [14, 0.0]] as [number, number][]) { g.lineWidth = w; g.strokeStyle = `rgba(230,216,184,${a})`; g.stroke(); } g.lineWidth = 16; g.strokeStyle = "rgba(26,20,16,0.5)"; g.setLineDash([2, 5]); g.stroke(); g.setLineDash([]); g.restore();
  // terra: papel com pontilhado, florestas e montes em glifos
  g.save(); terra(); g.fillStyle = "#e9dcbc"; g.fill("evenodd"); g.clip("evenodd"); const r = rng(77); g.fillStyle = "rgba(26,20,16,0.18)"; for (let i = 0; i < 2600; i++) g.fillRect(r() * VW, r() * VH, 1.4, 1.4);
    const r2 = rng(13); for (let i = 0; i < 260; i++) { const p = pr([-10 + r2() * 26, 43 + r2() * 15]); if (r2() < 0.7) { const h = 9 * s; g.fillStyle = "#1a1410"; g.beginPath(); g.moveTo(p[0], p[1] - h); g.lineTo(p[0] - h * 0.45, p[1]); g.lineTo(p[0] + h * 0.45, p[1]); g.closePath(); g.fill(); g.fillRect(p[0] - 0.8, p[1], 1.6, 3 * s); }
      else { const h = 12 * s; g.strokeStyle = "#1a1410"; g.lineWidth = 1.4; g.beginPath(); g.moveTo(p[0] - h, p[1]); g.quadraticCurveTo(p[0] - h * 0.3, p[1] - h * 1.2, p[0], p[1] - h * 0.9); g.quadraticCurveTo(p[0] + h * 0.4, p[1] - h * 1.1, p[0] + h, p[1]); g.stroke(); for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(p[0] + k * 3, p[1] - h * 0.7 + k * 2); g.lineTo(p[0] + k * 3 + 4, p[1] - 1); g.stroke(); } } }
  g.restore();
  g.save(); terra(); g.strokeStyle = "#1a1410"; g.lineWidth = 3.2; g.lineJoin = "round"; g.stroke(); g.restore();
  // regiões: rótulos em latim; destaque = hachura vermelha em volta
  for (const [k, R] of Object.entries(REGIOES)) { const [x, y] = pr(R.rot); if (x < 70 || x > VW - 70 || y < 70 || y > VH - 70) continue; const d = e.regioes?.[k] ?? 0;
    if (d > 0) { const rr = R.r * 92 * e.zoom * 0.55; g.save(); g.beginPath(); g.ellipse(x, y, rr * 1.2, rr * 0.8, 0, 0, 7); g.clip(); g.strokeStyle = `rgba(160,24,16,${0.4 * d})`; g.lineWidth = 2; for (let q = -rr * 3; q < rr * 3; q += 7) { g.beginPath(); g.moveTo(x + q, y - rr); g.lineTo(x + q + rr, y + rr); g.stroke(); } g.restore();
      g.save(); g.strokeStyle = `rgba(160,24,16,${0.9 * d})`; g.lineWidth = 3; g.setLineDash([10, 6]); g.beginPath(); g.ellipse(x, y, rr * 1.2, rr * 0.8, 0, 0, 7); g.stroke(); g.restore(); }
    letra(g, R.nome, x, y, Math.max(16, 22 * s), d > 0 ? "#8a1410" : "#1a1410", (e.rotulos ?? 1) * (0.7 + 0.3 * d), true); }
  // rastro de pegadas de lobo (vai aparecendo pegada por pegada)
  for (const q of e.rastros ?? []) { const a = pr(q.de), b = pr(q.para), cv = q.curva ?? 0.15, mx = (a[0] + b[0]) / 2 - (b[1] - a[1]) * cv, my = (a[1] + b[1]) / 2 + (b[0] - a[0]) * cv; const P2 = (u: number): [number, number] => [(1 - u) * (1 - u) * a[0] + 2 * (1 - u) * u * mx + u * u * b[0], (1 - u) * (1 - u) * a[1] + 2 * (1 - u) * u * my + u * u * b[1]];
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]) * 1.1, n = Math.max(4, Math.floor(L / 26)); for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, tu = q.t0 + q.dur * u; if (t < tu) break; const p = P2(u), p2 = P2(Math.min(1, u + 0.01)), an = Math.atan2(p2[1] - p[1], p2[0] - p[0]), side = i % 2 ? 1 : -1;
      pegada(g, p[0] - Math.sin(an) * 6 * side, p[1] + Math.cos(an) * 6 * side, an, 1.5 * s, clamp((t - tu) / 0.15) * 0.9); } }
  // lobos de gravura
  for (const w of e.lobos ?? []) { const k = clamp((t - w.t0) / 0.6); if (k <= 0) continue; const [x, y] = pr(w.p); loboGravura(g, x, y, 1.0 * s, k); }
  // cidades: castelinho + carimbo vermelho (com leve desregistro)
  for (const c of e.cidades ?? []) { const k = clamp((t - c.t0) / 0.35); if (k <= 0) continue; const [x, y] = pr(CIDADES[c.n]); const bump = 1 + 0.4 * Math.sin(Math.min(1, k) * Math.PI);
    castelinho(g, x, y, 1.1 * s); g.save(); g.globalAlpha = 0.85 * k; g.strokeStyle = "#a01810"; g.lineWidth = 3; g.beginPath(); g.arc(x + 1.5, y - 7 + 1, 22 * bump, 0, 7); g.stroke(); g.lineWidth = 1.2; g.beginPath(); g.arc(x + 1.5, y - 7 + 1, 17 * bump, 0, 7); g.stroke(); g.restore();
    if (c.fogo !== undefined && t > c.fogo) { g.save(); g.globalCompositeOperation = "multiply"; for (let i = 0; i < 7; i++) { const ph = (t * 1.1 + i / 7) % 1; g.fillStyle = `rgba(170,30,10,${0.7 * (1 - ph)})`; g.beginPath(); g.moveTo(x - 6 + Math.sin(i * 3) * 6, y - 20 - ph * 30); g.lineTo(x + Math.sin(i * 2 + t * 5) * 5, y - 36 - ph * 40); g.lineTo(x + 6 + Math.sin(i * 3) * 6, y - 20 - ph * 30); g.fill(); } g.restore(); }
    letra(g, (c.rotulo ?? c.n).toUpperCase(), x, y + 26, 20, "#1a1410", k); }
  // lua gravada (fase muda com o vídeo) e rosa dos ventos
  { const x = VW - 150, y = 150, R = 54, f = e.lua ?? 0.7; g.save(); g.fillStyle = "#e6d8b8"; g.strokeStyle = "#1a1410"; g.lineWidth = 2.4; g.beginPath(); g.arc(x, y, R, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.arc(x, y, R, 0, 7); g.clip();
    g.fillStyle = "rgba(26,20,16,0.85)"; g.beginPath(); g.arc(x + R * 2 * f, y, R * 1.05, 0, 7); g.fill(); for (let i = 0; i < 6; i++) { g.strokeStyle = "rgba(26,20,16,0.4)"; g.beginPath(); g.arc(x - 18 + i * 6, y - 10 + (i % 3) * 12, 4 + (i % 2) * 3, 0, 7); g.stroke(); } g.restore();
    letra(g, "LUNA", x, y + R + 20, 15, "#1a1410", 0.9, true); }
  { const x = 150, y = VH - 150, R = 60; g.save(); g.translate(x, y); g.rotate(Math.sin(t * 0.2) * 0.05); g.strokeStyle = "#1a1410"; g.fillStyle = "#1a1410"; g.lineWidth = 1.5; g.beginPath(); g.arc(0, 0, R * 0.8, 0, 7); g.stroke();
    for (let i = 0; i < 8; i++) { const an = (i / 8) * 6.283, L = i % 2 ? R * 0.6 : R; g.beginPath(); g.moveTo(Math.cos(an) * L, Math.sin(an) * L); g.lineTo(Math.cos(an + 0.2) * 10, Math.sin(an + 0.2) * 10); g.lineTo(Math.cos(an - 0.2) * 10, Math.sin(an - 0.2) * 10); g.closePath(); i % 2 ? g.stroke() : g.fill(); } g.restore(); letra(g, "N", x, y - R - 16, 18); }
  // título numa fita
  if (e.titulo) { const k = clamp(((e.tt !== undefined ? t - e.tt : 9)) / 0.6), w = 520 + e.titulo.length * 10; g.save(); g.globalAlpha = k; g.fillStyle = "#e6d8b8"; g.strokeStyle = "#1a1410"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(VW / 2 - w / 2, 80); g.lineTo(VW / 2 + w / 2, 80); g.lineTo(VW / 2 + w / 2 + 30, 112); g.lineTo(VW / 2 + w / 2, 144); g.lineTo(VW / 2 - w / 2, 144); g.lineTo(VW / 2 - w / 2 - 30, 112); g.closePath(); g.fill(); g.stroke(); g.restore(); letra(g, e.titulo, VW / 2, 113, 30, "#1a1410", k); }
  // impressão: leve tremor de luz e grão
  const vg = g.createRadialGradient(VW / 2, VH / 2, VH * 0.45, VW / 2, VH / 2, VW * 0.7); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(30,18,8,0.35)"); g.fillStyle = vg; g.fillRect(0, 0, VW, VH);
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
// ---------------- os planos de "Why Medieval People Were Terrified of Werewolves": um por frase (às vezes por palavra), cenário único em cada um ----------------
const FL = (quem: number, n = 0) => FALAS.filter((f) => f.quem === quem)[n].t0 - 0.3;
const pp = (A: Sc, o: Outfit, id: number, x: number, z: number, ex: Partial<B2> = {}) => A.b({ o, id, x, z, clip: "Idle_Loop", expr: "neutral", ...ex });
const trono = (A: Sc, o: Outfit, id: number, x: number, z: number, ex: Partial<B2> = {}) => { A.s(SPR.trono, x, 0, z + 0.25); A.b({ o, id, x, z, y: 0.5, clip: "Sitting_Idle_Loop", sentado: true, expr: "stern", ...ex }); };
const deitar = (A: Sc, o: Outfit, id: number, x: number, z: number, ex: Partial<B2> = {}) => A.b({ o, id, x, z, clip: "Death01", t: 2.36, loop: false, deitado: 1, expr: "dazed", giro: Math.PI / 2, ...ex });
/** juízes sentados atrás da mesa */
const juizes = (A: Sc, n: number, x0: number, x1: number, z: number, seed: number, gen = juizGen, f: (i: number) => Partial<B2> = () => ({})) => { for (let i = 0; i < n; i++) { const id = A.fig(seed + i), x = lerp(x0, x1, n > 1 ? i / (n - 1) : 0.5);
  A.b({ o: gen(id), id, x, z, y: 0.46, clip: hash(id) < 0.5 ? "Sitting_Talking_Loop" : "Sitting_Idle_Loop", sentado: true, giro: (hash(id * 3) - 0.5) * 0.5, expr: "stern", ...f(i) }); } A.s(SPR.mesa, (x0 + x1) / 2, 0, z - 0.55); };
/** multidão de aldeões com tochas e forcados */
const turba = (A: Sc, n: number, x0: number, x1: number, z0: number, z1: number, seed: number, grito = false) => A.povo(aldeaoGen, n, x0, x1, z0, z1, seed, (i) => ({ arma: i % 3 === 0 ? "torch" : i % 3 === 1 ? "staff" : null, clip: grito && i % 4 === 0 ? "Spell_Simple_Shoot" : i % 2 ? "Idle_Torch_Loop" : "Idle_Loop", expr: grito ? "shout" : "fear" }));
const fogoIrl = (A: Sc) => { fogo(A, 0, 0.25, 10, 0.55, 3); fumaca(A, 0, 1.6, 10.2, 0.6, 5); };
const padreFogo = (A: Sc, ex: Partial<B2> = {}) => { A.b({ o: PADRE, id: ID.PADRE, x: -1.4, z: 10.4, clip: "Crouch_Idle_Loop", giro: 0.9, expr: "fear", ...ex }); A.b({ o: MENINO, id: ID.MENINO, x: 1.3, z: 10.7, clip: "Crouch_Idle_Loop", giro: -0.9, expr: "fear" }); };
const IRL: EstadoMapa = { cx: -7.4, cy: 53.1, zoom: 2.6 }, EUR: EstadoMapa = { cx: 2.5, cy: 49.6, zoom: 1.05 };
const pele = (A: Sc, x: number, z: number, k: number) => A.s(SPR.pele, x + 0.9 * k, 0.05 + 0.1 * Math.sin(k * Math.PI), z - 0.1);

const SH: Plano[] = [
  // ===================== ABERTURA: Bedburg, 1589 =====================
  P_(0, S("execucao", "luarF"), 0, 14, "geral", "in", (A) => { turba(A, 12, -5, 5, 9.5, 12.5, 10); chuvaForte(A, 220, 0.4); corvos(A, A.t); titulo(A, "GERMANY · 1589", T(0) + 0.6, 3.2, VH * 0.18, 92); }, { d: 9, cy: 2.2, tr: "escuro", hum: ["#2a3a6a", 0.25] }),
  P_(1, S("tribunal", "cinza"), 0, 9, "medio", "in", (A) => { juizes(A, 3, -1.6, 1.6, 9.6, 20, juizGen); tremeLuz(A, 0.1); }, { cy: 1.5 }),
  P_(2, S("masmorra", "noite"), 0, 7, "close", "dir", (A) => { A.b({ o: STUMPP_PRESO, id: ID.STU, x: 0, z: 7, clip: "Idle_No_Loop", expr: "fear", arma: "chain" }); tremeLuz(A, 0.16); }, { cy: 1.5 }),
  P_(3, S("bedburg", "tempestade"), 0, 12, "geral", "esq", (A) => { corvos(A, A.t); relampago(A, [T(3) + 0.4]); chuvaForte(A, 200, 0.35); }, { cy: 2.4 }),
  P_(4, S("grafica", "nublado"), 0, 7.5, "medio", "in", (A) => { A.s(SPR.panfleto, 0.9, 0.9, 7.3); A.b({ o: IMPRESSOR, id: ID.IMP, x: -0.9, z: 7.6, clip: "Push_Loop", giro: 0.7, expr: "grin" }); }, { cy: 1.5 }),
  P_(4, S("vale", "luarB"), 0, 10, "medio", "in", (A) => { A.lobisomem(ID.LOBO + 900, 0, 10, { clip: "idle_bare_teeth", giro: 0.25 }); pulsoVermelho(A, W(4, "wolf"), 1.4, 0.5); nevoeiro(A, 0.3, "90,100,140"); }, { w: "wolf", cy: 1.6, d: 6, tr: "flash" }),
  P_(5, S("masmorra", "lua"), 0, 7, "rosto", "in", (A) => { A.b({ o: STUMPP_PRESO, id: ID.STU, x: 0, z: 7, clip: "Idle_Talking_Loop", expr: "grin" }); sombraParede(A, 0, 7, 9.5, 4.2, 1.2, 0.4); }, { cy: 1.55 }),
  P_(6, S("tribunal", "kl5"), 0, 9, "medio", "dir", (A) => { juizes(A, 3, -1.6, 1.6, 10, 30); A.b({ o: STUMPP_PRESO, id: ID.STU, x: 0.2, z: 7.4, clip: "Idle_Talking_Loop", giro: Math.PI, expr: "grin", arma: "chain" }); }, { cy: 1.6, d: 6.2 }),
  P_(7, S("masmorra", "noite"), 0, 6.5, "close", "in", (A) => { A.s(SPR.cinto, 0, 1.0, 6.9); vela(A, 0.7, 0.02, 6.2); vela(A, -0.8, 0.02, 6.6); luzRaios(A, 0, 3, 6.6, Math.PI / 2 + 0.2, 0.4); poeiraLuz(A, 0, 2, 6.6, 1.5, 3, 30); relampago(A, [W(7, "devil")]); }, { cy: 0.7, d: 2.6, fov: 30 }),
  P_(8, S("vale", "luarC"), 0, 10, "geral", "dir", (A) => { A.lobisomem(ID.LOBO + 901, -8, 12, { x1: 8, z1: 10.5, t0: 0.2, corre: true }); nevoeiro(A, 0.35, "80,90,130"); }, { cy: 2, d: 9 }),
  P_(9, S("ruaTudor", "luarD"), 0, 10, "medio", "out", (A) => { A.b({ o: STUMPP, id: ID.STU, x: 0, z: 10, clip: "Idle_Loop", expr: "grin" }); sombraParede(A, 0, 10, 13, 5, 1.4, 0.45); nevoeiro(A, 0.3, "80,90,130"); }, { cy: 1.6 }),
  P_(10, S("vale", "noite"), 0, 11, "geral", "esq", (A) => { for (let i = 0; i < 4; i++) { const id = A.fig(i); A.andar(soldadoGen(id), id, -6 + i * 1.5, 14 + (i % 2), -2 + i * 1.5, 11 + (i % 2), 0.2, { arma: "torch", expr: "fear" }); } nevoeiro(A, 0.3); }, { cy: 2 }),
  P_(11, S("bedburg", "cinza"), 0, 12, "drone", "voa", (A) => { corvos(A, A.t); fumaca(A, 8, 2, 16, 1.4, 3); }, { d: 24, cy: 12 }),
  P_(12, S("colinaLua", "lua"), 0, 20, "geral", "in", (A) => { nevoeiro(A, 0.25, "90,100,150"); }, { cy: 3, d: 14, tr: "passado" }),
  P_(13, S("florestaIrl", "luarA"), 0, 12, "drone", "voa", (A) => { fogoIrl(A); nevoeiro(A, 0.3, "70,80,120"); }, { d: 22, cy: 11 }),
  P_(14, S("florestaIrl", "luarB"), 0, 10.2, "medio", "in", (A) => { fogoIrl(A); padreFogo(A); brasas(A, 30, 0.6); }, { cy: 1.0 }),
  P_(15, S("florestaIrl", "luarC"), 0, 13, "medio", "in", (A) => { A.lobo(ID.LOBO, 0.4, 16, { x1: 0.2, z1: 13, t0: 0.4 }); nevoeiro(A, 0.35, "60,70,110"); cartela(A, "WHY MEDIEVAL PEOPLE", "WERE TERRIFIED OF WEREWOLVES", T(15) + 2.2, 3.6); }, { cy: 0.9, d: 5 }),
  // ===================== 1. O LOBO QUE PEDIU UM PADRE =====================
  M_(16, (t) => ({ ...IRL, titulo: "HIBERNIA · c. 1182", tt: T(16) + 0.2, regioes: { irlanda: 1 }, cidades: [{ n: "meath", t0: T(16) + 1 }, { n: "ossory", t0: T(16) + 1.6 }], lobos: [{ p: [-8.4, 52.6], t0: T(16) + 2 }], lua: 0.85 }), () => {}, { tr: "fade" }),
  P_(17, S("florestaIrl", "crepusculo"), -1.4, 10.4, "rosto", "in", (A) => { fogoIrl(A); padreFogo(A, { expr: "neutral", look: 0.3 }); }, { cy: 0.95 }),
  P_(18, S("florestaIrl", "dusk1"), 0, 11, "geral", "dir", (A) => { A.andar(PADRE, ID.PADRE, -6, 13, 2, 10.6, 0, { arma: "crucifix" }); A.andar(MENINO, ID.MENINO, -7.3, 13.4, 0.8, 11, 0, { arma: "bag" }); }, { cy: 2 }),
  P_(19, S("florestaIrl", "entardecer"), 0, 12, "geral", "esq", (A) => { A.andar(PADRE, ID.PADRE, 1, 13, 3, 16, 0); A.andar(MENINO, ID.MENINO, 0, 13.4, 2, 16.4, 0); nevoeiro(A, 0.3, "120,110,120"); }, { cy: 2.2 }),
  P_(20, S("florestaIrl", "luarD"), 0, 11, "medio", "out", (A) => { pp(A, PADRE, ID.PADRE, -0.5, 11, { expr: "fear", look: -0.5 }); pp(A, MENINO, ID.MENINO, 0.6, 11.2, { expr: "fear" }); escurece(A, clamp((A.t - T(20)) / 3) * 0.35); }, { cy: 1.5 }),
  P_(22, S("florestaIrl", "luarE"), 0, 10.2, "medio", "in", (A) => { const u = A.t - T(22); if (u > 1.2) fogoIrl(A); A.b({ o: PADRE, id: ID.PADRE, x: -0.8, z: 10.5, clip: "Fixing_Kneeling", giro: 0.6, expr: "neutral" }); A.b({ o: MENINO, id: ID.MENINO, x: 1.3, z: 10.7, clip: "Crouch_Idle_Loop", giro: -0.9, expr: "nervous" }); }, { cy: 1.0 }),
  P_(23, S("florestaIrl", "luarF"), -1.4, 10.4, "close", "esq", (A) => { fogoIrl(A); padreFogo(A, { look: 0.6, expr: "fear" }); nevoeiro(A, 0.2); }, { cy: 0.95 }),
  P_(24, S("florestaIrl", "noite"), 0, 11, "medio", "in", (A) => { fogoIrl(A); padreFogo(A, { expr: "shock" }); A.lobo(ID.LOBO, 0.4, 16, { x1: 0.3, z1: 12.2, t0: 0.1 }); }, { cy: 1.0, d: 6 }),
  P_(25, S("florestaIrl", "lua"), 0.3, 12.2, "close", "in", (A) => { fogoIrl(A); A.lobo(ID.LOBO, 0.3, 12.2, { giro: Math.PI }); brasas(A, 20, 0.5); }, { cy: 0.6, d: 3.2 }),
  P_(26, S("florestaIrl", "luarA"), 0, 11, "medio", "dir", (A) => { fogoIrl(A); padreFogo(A, { expr: "shock", look: 0.4 }); A.lobo(ID.LOBO, 0.3, 12.2, { giro: Math.PI + 0.2 }); }, { at: FL(1, 0), cy: 1.0, d: 5.6 }),
  P_(26, S("florestaIrl", "luarB"), 0.3, 12.2, "rosto", "in", (A) => { fogoIrl(A); A.lobo(ID.LOBO, 0.3, 12.2, { giro: Math.PI - 0.3 }); }, { cy: 0.55, d: 3.0 }),
  P_(27, S("florestaIrl", "luarC"), -1.4, 10.4, "close", "in", (A) => { fogoIrl(A); padreFogo(A, { expr: "nervous" }); A.lobo(ID.LOBO, 0.3, 12.2, { giro: Math.PI + 0.6 }); }, { cy: 0.95 }),
  P_(28, S("florestaIrl", "luarD"), 0, 12, "geral", "esq", (A) => { A.lobo(ID.LOBO, -1, 11, { x1: 3, z1: 15, t0: FL(1, 1) + 1 - T(28) > 0 ? 0 : 0 }); A.andar(PADRE, ID.PADRE, -3, 10.5, 1.4, 14, 0.5, { arma: "crucifix", expr: "fear" }); nevoeiro(A, 0.35); }, { at: FL(1, 1) + 3.4, cy: 1.8 }),
  P_(29, S("florestaIrl", "luarE"), 0, 12, "medio", "in", (A) => { A.lobo(ID.LOBA, 0, 12, { deita: 1, giro: 1.4, cor: "#8a8278" }); pp(A, PADRE, ID.PADRE, -1.6, 11, { giro: 0.8, expr: "fear" }); nevoeiro(A, 0.25); }, { cy: 0.9, d: 4.6 }),
  P_(30, S("florestaIrl", "luarF"), -1.6, 11, "rosto", "in", (A) => { A.b({ o: PADRE, id: ID.PADRE, x: -1.6, z: 11, clip: "Idle_No_Loop", giro: 0.5, expr: "nervous", arma: "crucifix" }); }, { cy: 1.55 }),
  P_(32, S("florestaIrl", "noite"), 0, 12, "medio", "dir", (A) => { A.lobo(ID.LOBA, 0, 12, { deita: 1, giro: 1.4, cor: "#8a8278" }); A.lobo(ID.LOBO, 2.6, 12.6, { x1: 0.9, z1: 12.2, t0: 0 }); }, { cy: 0.8, d: 4.4 }),
  P_(33, S("florestaIrl", "lua"), 0, 12, "close", "in", (A) => { const k = clamp((A.t - W(33, "pulls")) / 2.6); if (k < 0.55) A.lobo(ID.LOBA, 0, 12, { deita: 1, giro: 1.4, cor: "#8a8278" }); else deitar(A, VELHA, ID.VELHA, 0, 12.05); pele(A, -0.1, 11.95, k); A.lobo(ID.LOBO, 1.0, 12.3, { giro: -1.2 }); if (k > 0.5 && k < 0.6) pulsoVermelho(A, A.t, 0.8, 0.3); }, { cy: 0.9, d: 4.8 }),
  P_(34, S("florestaIrl", "luarA"), 0, 12.05, "rosto", "in", (A) => { deitar(A, VELHA, ID.VELHA, 0, 12.05, { expr: "sad" }); pele(A, -0.1, 11.95, 1); tremeLuz(A, 0.14); }, { cy: 0.85, d: 4.4, tr: "flash" }),
  P_(35, S("florestaIrl", "luarB"), 0, 10, "medio", "in", (A) => { fogoIrl(A); brasas(A, 60, 0.8); padreFogo(A, { expr: "fear" }); }, { cy: 1.0, d: 5 }),
  P_(36, S("salaoSaxao", "nublado"), 0, 9, "medio", "out", (A) => { A.b({ o: VELHA, id: ID.VELHA + 100, x: -1.2, z: 9.6, clip: "Idle_Talking_Loop", giro: 0.7, expr: "grin" }); for (let i = 0; i < 3; i++) { const id = A.fig(i); A.b({ o: { ...aldeaoGen(id), build: "kid" }, id, x: 0.4 + i * 0.8, z: 9 + (i % 2) * 0.4, clip: "Crouch_Idle_Loop", giro: -0.8, expr: "fear" }); } }, { cy: 1.2 }),
  P_(37, S("estudo", "kl3"), 0, 7, "medio", "in", (A) => { A.b({ o: GERALDO, id: ID.GER, x: 0, z: 6.6, clip: "PickUp_Table", giro: 0, expr: "stern", arma: "book" }); titulo(A, "GERALD OF WALES", W(37, "gerald"), 3, VH * 0.82, 70, "c. 1146 – 1223"); }, { cy: 1.5 }),
  P_(38, S("costaIrl", "naufragio"), 0, 11, "geral", "dir", (A) => { A.andar(GERALDO, ID.GER, -3, 12, 2, 11, 0); A.andar(cortesaoGen(A.fig(1)), A.fig(1), -4.4, 12.6, 0.6, 11.6, 0); A.andar(HENRIQUE, ID.HEN, -5.6, 12.2, -0.6, 11.2, 0); }, { cy: 2 }),
  P_(39, S("corteRei", "kl5"), 0, 12, "medio", "in", (A) => { trono(A, HENRIQUE, ID.HEN, 0, 16); A.b({ o: GERALDO, id: ID.GER, x: 0.6, z: 13.4, clip: "Interact", giro: Math.PI, expr: "grin", arma: "book" }); }, { cy: 1.8, d: 6 }),
  P_(40, S("estudo", "luarC"), 0, 6.6, "close", "esq", (A) => { A.b({ o: GERALDO, id: ID.GER, x: 0, z: 6.6, clip: "Idle_Talking_Loop", giro: 0.2, expr: "grin" }); vela(A, 0.5, 0.82, 6.4); }, { cy: 1.5 }),
  M_(41, (t) => ({ ...EUR, regioes: { irlanda: t > T(41) ? 0.6 : 0, franca: t > T(41) + 1 ? 0.6 : 0, imperio: t > T(41) + 2 ? 0.6 : 0 }, lobos: [{ p: [-8, 53], t0: T(41) + 0.3 }, { p: [1, 47.5], t0: T(41) + 1.1 }, { p: [9, 51], t0: T(41) + 1.9 }, { p: [3.5, 45], t0: T(41) + 2.6 }, { p: [-1.5, 52.5], t0: T(41) + 3.2 }], lua: 0.6 })),
  P_(42, S("vilaNeve", "neve"), 0, 10, "medio", "in", (A) => { A.lobo(ID.LOBO + 20, 0.8, 10, { giro: -1.2, cor: "#7a7064" }); A.b({ o: aldeaoGen(A.fig(3)), id: A.fig(3), x: -0.8, z: 10, clip: "Interact", giro: 1.2, expr: "sad", arma: "bag" }); }, { cy: 1.2, wx: ["snow", 60, 0.6] }),
  P_(43, S("cacaReal", "outono"), 0, 12, "geral", "esq", (A) => { for (let i = 0; i < 3; i++) A.lobo(400 + i, -4 + i * 1.2, 13 + i * 0.7, { tipo: "Dog", x1: 6 + i, z1: 12, t0: 0.1 * i, corre: true }); for (let i = 0; i < 3; i++) { const id = A.fig(i + 5); A.andar(cacadorGen(id), id, -8 + i, 13.5, 2 + i, 12.5, 0.3, { corre: true, arma: "spear", expr: "shout" }); } }, { cy: 1.8 }),
  P_(44, S("praca", "sangue"), 0, 13, "medio", "in", (A) => { fogo(A, 0, 0.4, 13, 1.6, 7); fumaca(A, 0, 3, 13.4, 1.8, 2); brasas(A, 80, 0.9); turba(A, 6, -4, 4, 9, 10.5, 50); }, { cy: 2.4, d: 7 }),
  P_(45, S("colinaLua", "luarD"), 0, 20, "geral", "in", (A) => { A.lobisomem(ID.LOBO + 902, 0.5, 20, { clip: "idle_sniff", giro: 0.4 }); nevoeiro(A, 0.3, "80,90,140"); }, { cy: 2.2, d: 9 }),
  P_(46, S("praca", "noite"), 0, 12, "geral", "out", (A) => { fogo(A, 0, 0.4, 13, 1.4, 9); turba(A, 14, -6, 6, 8, 11, 60, true); brasas(A, 60, 0.8); }, { cy: 2.4 }),
  // ===================== 2. O VIZINHO NA BEIRA DA FLORESTA =====================
  P_(47, S("vilaNeve", "neve2"), 0, 12, "geral", "in", (A) => { cartela(A, "I. THE NEIGHBOUR", "AT THE EDGE OF THE FOREST", T(47) + 0.2, 3.6); }, { cy: 2.4, wx: ["snow", 80, 0.6], tr: "escuro" }),
  P_(48, S("vilaNeve", "nublado"), 0, 18, "geral", "dir", (A) => { A.lobo(ID.LOBO + 21, -3, 22, { giro: 0.6 }); A.lobo(ID.LOBO + 22, -1.6, 23, { giro: 0.3 }); for (let i = 0; i < 2; i++) { const id = A.fig(i); pp(A, aldeaoGen(id), id, 2 + i, 11, { giro: -0.4, expr: "fear", arma: i ? "staff" : null }); } }, { cy: 2, d: 12, wx: ["snow", 50, 0.5] }),
  P_(49, S("vilaNeve", "noite"), 0, 11, "medio", "in", (A) => { for (let i = 0; i < 3; i++) A.bichos.push({ tipo: "Sheep", id: 500 + i, x: -1 + i * 1.1, z: 11 + (i % 2) * 0.8, giro: 0.4 * i, clip: "Idle", t: A.t, cor: "#e8e0d4" }); A.lobo(ID.LOBO + 23, 3.4, 12, { x1: 1.6, z1: 11.6, t0: 0.3 }); }, { cy: 1.6, d: 7.5, wx: ["snow", 50, 0.5] }),
  P_(50, S("tumulos2", "luarC"), 0, 10, "medio", "dir", (A) => { A.lobo(ID.LOBO + 24, 0.4, 10, { giro: 1.1 }); nevoeiro(A, 0.3, "70,80,120"); corvos(A, A.t); }, { cy: 1, d: 5 }),
  P_(51, S("vilaNeve", "luarE"), 0, 12, "geral", "esq", (A) => { A.matilha(4, -5, 3, 14, 18, 30, { anda: 4 }); const id = A.fig(4); A.andar({ ...aldeaoGen(id), build: "kid" }, id, 2, 10, 6, 10, W(51, "people") - T(51), { corre: true, expr: "fear" }); }, { cy: 2, wx: ["snow", 90, 0.7] }),
  M_(52, (t) => ({ ...EUR, cx: 2.2, cy: 48.8, zoom: 2.6, titulo: "PARIS · 1439", tt: T(52) + 0.2, cidades: [{ n: "paris", t0: T(52) + 0.5 }], lobos: [{ p: [1.4, 49.4], t0: T(52) + 1.5 }, { p: [3.1, 48.3], t0: T(52) + 2.1 }], rastros: [{ de: [0.6, 49.9], para: [2.3, 48.9], t0: T(52) + 1.2, dur: 3 }], lua: 0.4 })),
  P_(53, S("parisPorta", "neve2"), 0, 14, "geral", "in", (A) => { A.matilha(3, -3, 3, 16, 20, 40, { anda: 3, giro: Math.PI }); for (let i = 0; i < 2; i++) { const id = A.fig(i); pp(A, soldadoGen(id), id, (i ? 1 : -1) * 2.6, 26, { arma: "torch", expr: "fear", giro: Math.PI }); } carimbo(A, "14 DEAD", W(53, "fourteen"), VW * 0.72, VH * 0.24, -0.12, 90); }, { cy: 2.2, wx: ["snow", 70, 0.6] }),
  P_(54, S("parisPorta", "crepusculo"), 0, 12, "medio", "dir", (A) => { const id = A.fig(1); A.b({ o: soldadoGen(id), id, x: 0, z: 12, clip: "Idle_Torch_Loop", arma: "torch", expr: "fear" }); A.lobo(ID.LOBO + 25, 3, 14, { giro: -1.6 }); }, { cy: 1.5 }),
  P_(56, S("campoIngles", "kf43"), 0, 11, "medio", "in", (A) => { pp(A, EDUARDO, ID.EDW, -1, 11, { clip: "Spell_Simple_Shoot", t: 0.6, loop: false, giro: 0.6, expr: "stern" }); pp(A, CORBET, ID.COR, 1, 11.2, { giro: -0.6, arma: "spear", expr: "grin" }); for (let i = 0; i < 2; i++) A.lobo(410 + i, 2.4 + i * 0.8, 12 + i * 0.5, { tipo: "Dog", giro: -0.5 }); titulo(A, "ENGLAND · 1281", T(56) + 0.3, 2.6, VH * 0.18, 80); }, { cy: 1.5 }),
  P_(56, S("campoIngles", "qmanha"), 0, 12, "geral", "esq", (A) => { for (let i = 0; i < 4; i++) A.lobo(420 + i, -3 + i * 0.9, 12 + (i % 2), { tipo: "Dog", x1: 5 + i, z1: 14, t0: 0, corre: true }); A.andar(CORBET, ID.COR, -6, 12.5, 4, 13.5, 0.2, { corre: true, arma: "spear", expr: "shout" }); }, { w: "find", cy: 1.8 }),
  P_(57, S("ruaTudor", "luarA"), 0, 10, "medio", "in", (A) => { for (let i = 0; i < 3; i++) { const id = A.fig(i); pp(A, aldeaoGen(id), id, -1.2 + i * 1.2, 10 + (i % 2) * 0.4, { arma: i === 1 ? "lantern" : null, clip: i === 1 ? "Idle_Lantern_Loop" : "Idle_Talking_Loop", expr: "fear", giro: (i - 1) * -0.4 }); } nevoeiro(A, 0.3); }, { cy: 1.5 }),
  P_(58, S("clareira", "luarF"), 0, 14, "medio", "in", (A) => { A.lobo(ID.LOBO + 26, 0, 14, { giro: Math.PI }); nevoeiro(A, 0.5, "70,80,120"); }, { cy: 0.8, d: 5 }),
  P_(59, S("ruaTudor", "luarB"), 0, 12, "medio", "in", (A) => { A.lobisomem(ID.LOBO + 903, 0, 13, { x1: 0, z1: 10.5, t0: 0.2 }); nevoeiro(A, 0.4, "70,80,120"); pulsoVermelho(A, W(59, "wearing"), 1.2, 0.35); }, { cy: 1.8, d: 6 }),
  P_(60, S("salaoSaxao", "kl6"), 0, 10, "geral", "dir", (A) => { A.povo(saxaoGen, 6, -4, 4, 10, 13, 70, (i) => ({ clip: i % 2 ? "Sitting_Talking_Loop" : "Idle_Talking_Loop", sentado: i % 2 === 1, y: i % 2 ? 0.46 : 0 })); }, { cy: 1.8 }),
  P_(61, S("salaoSaxao", "kl7"), 0, 9, "medio", "in", (A) => { A.b({ o: fradeGen(A.fig(1)), id: A.fig(1), x: 0, z: 9, clip: "PickUp_Table", expr: "neutral", arma: "book" }); titulo(A, "WER = MAN", W(61, "meant") - 0.2, 3, VH * 0.2, 90); }, { cy: 1.5 }),
  P_(62, S("salaoSaxao", "crepusculo"), 0, 9.5, "medio", "esq", (A) => { const id = A.fig(2); A.b({ o: saxaoGen(id), id, x: -0.7, z: 9.5, clip: "Interact", giro: 0.7, expr: "sad", arma: "bag" }); A.s(SPR.ouro, 0.6, 0.8, 9.3); deitar(A, saxaoGen(A.fig(3)), A.fig(3), 0.9, 10.6, { giro: 1.6 }); }, { cy: 1.2 }),
  P_(63, S("salaoSaxao", "noite"), 0, 9, "close", "in", (A) => { fogo(A, 0, 0.2, 10, 0.8, 4); titulo(A, "WER", T(63), 1.2, VH * 0.45, 140); titulo(A, "WULF", T(64), 1.2, VH * 0.45, 140); titulo(A, "WEREWOLF", T(65), 2.4, VH * 0.45, 130, "THE MAN-WOLF"); }, { cy: 1.0, tr: "flash" }),
  P_(66, S("salaoSaxao", "entardecer"), 0, 12, "medio", "in", (A) => { trono(A, CNUT, ID.CNUT, 0, 14); for (let i = 0; i < 2; i++) { const id = A.fig(i); pp(A, fradeGen(id), id, (i ? 1 : -1) * 1.8, 12.4, { arma: "pastoral", giro: (i ? -1 : 1) * 0.7 }); } titulo(A, "KING CNUT · c. 1020", W(66, "canute"), 2.8, VH * 0.82, 70); }, { cy: 1.8, d: 6 }),
  P_(67, S("vilaNeve", "kl1"), 0, 11, "medio", "dir", (A) => { const id = A.fig(1); pp(A, fradeGen(id), id, -0.8, 11, { arma: "pastoral", expr: "grin" }); for (let i = 0; i < 4; i++) A.bichos.push({ tipo: "Sheep", id: 510 + i, x: 0.4 + (i % 2) * 1.2, z: 11 + Math.floor(i / 2), giro: 0.6, clip: "Idle", t: A.t, cor: "#e8e0d4" }); }, { cy: 1.2, wx: ["snow", 40, 0.4] }),
  P_(68, S("vilaNeve", "luarC"), 0, 11, "medio", "in", (A) => { for (let i = 0; i < 3; i++) A.bichos.push({ tipo: "Sheep", id: 520 + i, x: -1 + i * 1.1, z: 11 + (i % 2) * 0.6, giro: -0.8, clip: "Idle", t: A.lt, cor: "#e8e0d4" }); A.lobo(ID.LOBO + 27, 3, 12, { salto: 0.6, giro: -1.6 }); pulsoVermelho(A, W(68, "tear"), 1, 0.4); }, { cy: 1.6, d: 7.5, wx: ["snow", 60, 0.6] }),
  P_(69, S("vilaNeve", "noite"), 0, 10, "close", "in", (A) => { A.lobo(ID.LOBO + 28, 0.4, 11.5, { giro: Math.PI / 2 }); }, { cy: 0.8, d: 3.6 }),
  P_(70, S("vale", "luarD"), 0, 9, "rosto", "in", (A) => { A.lobisomem(ID.LOBO + 904, 0, 9, { clip: "idle_bare_teeth" }); relampago(A, [T(70) + 0.1]); }, { cy: 1.6, d: 3.2, tr: "flash" }),
  // ===================== 3. A PELE E A MALDIÇÃO =====================
  P_(71, S("florestaIrl", "luarD"), 0, 10.5, "geral", "in", (A) => { fogoIrl(A); padreFogo(A); A.lobo(ID.LOBO, 2.4, 11, { giro: -1.4 }); cartela(A, "II. THE SKIN", "AND THE CURSE", T(71) + 0.2, 3.4); }, { cy: 1.8, tr: "passado" }),
  P_(72, S("florestaIrl", "luarE"), 2.4, 11, "close", "dir", (A) => { fogoIrl(A); A.lobo(ID.LOBO, 2.4, 11, { giro: -1.2 }); }, { cy: 0.55, d: 3 }),
  P_(73, S("florestaIrl", "luarF"), 0, 10.6, "medio", "in", (A) => { fogoIrl(A); padreFogo(A, { expr: "shock" }); A.lobo(ID.LOBO, 2.4, 11, { giro: -1.6 }); }, { cy: 1 }),
  M_(74, (t) => ({ ...IRL, zoom: 3.2, cy: 52.9, cidades: [{ n: "ossory", t0: T(74) + 0.2, rotulo: "OSSORY" }], regioes: { irlanda: 0.4 }, lobos: [{ p: [-7.6, 52.2], t0: T(74) + 0.8 }], lua: 0.85 })),
  P_(75, S("costaIrl", "luarB"), 0, 12, "medio", "in", (A) => { A.b({ o: { ...fradeGen(A.fig(9)), beardLong: true, beard: "#e8e4dc", hair: "#e8e4dc" }, id: A.fig(9), x: -1, z: 12, clip: "Spell_Simple_Shoot", t: 0.5, loop: false, giro: 0.8, expr: "shout", arma: "crucifix" }); for (let i = 0; i < 3; i++) { const id = A.fig(i); pp(A, aldeaoGen(id), id, 1 + i * 0.8, 12.4 + (i % 2) * 0.4, { giro: -1, expr: "fear", clip: "Hit_Chest" }); } relampago(A, [W(75, "cursed")]); titulo(A, "ST. NATALIS", T(75) + 0.4, 2.4, VH * 0.82, 66); }, { cy: 1.6 }),
  P_(76, S("clareira", "dusk1"), 0, 14, "geral", "in", (A) => { const u = A.lt; for (let i = 0; i < 2; i++) { const id = A.fig(i); if (u < 3.2) A.andar(aldeaoGen(id), id, -1 + i * 1.4, 10, -0.5 + i * 1.4, 17, 0, { expr: "sad" }); else A.lobo(600 + i, -0.5 + i * 1.4, 17, { x1: -0.5 + i * 1.6, z1: 22, t0: 3.2 }); } nevoeiro(A, 0.35); }, { cy: 1.6 }),
  P_(77, S("vilaNeve", "manha"), 0, 12, "medio", "esq", (A) => { for (let i = 0; i < 2; i++) { const id = A.fig(i); A.andar(aldeaoGen(id), id, -4 + i, 14, -0.6 + i * 1.2, 11, 0, { expr: "smile" }); } }, { cy: 1.5, wx: ["snow", 30, 0.4] }),
  P_(78, S("clareira", "kl2"), 0, 13, "geral", "dir", (A) => { for (let i = 0; i < 2; i++) { const id = A.fig(i + 10); A.andar(aldeaoGen(id), id, 2 + i, 10, 1 + i, 17, 0, { expr: "sad" }); } }, { cy: 1.8 }),
  P_(79, S("florestaIrl", "luarA"), 0, 12, "medio", "in", (A) => { deitar(A, VELHA, ID.VELHA, 0.3, 12.05); pele(A, 0.2, 11.95, 1); A.pose({ o: PADRE, id: ID.PADRE, x: -0.9, z: 11.9, giro: 1.0, expr: "sad" }, "Fixing_Kneeling", 1.2); luzRaios(A, 0, 6, 12, Math.PI / 2 + 0.1, 0.25); }, { cy: 1.1, d: 6 }),
  P_(80, S("florestaIrl", "luarB"), 0.3, 12.05, "close", "in", (A) => { const k = 1 - clamp((A.t - T(80) - 0.4) / 3); if (k > 0.45) deitar(A, VELHA, ID.VELHA, 0.3, 12.05); else A.lobo(ID.LOBA, 0.3, 12, { deita: 1, giro: 1.4, cor: "#8a8278" }); pele(A, 0.2, 11.95, k); A.lobo(ID.LOBO, 1.4, 12.4, { giro: -1.4 }); }, { cy: 0.9, d: 4.8 }),
  P_(81, S("florestaIrl", "lua"), 0.3, 12, "rosto", "in", (A) => { fogoIrl(A); A.lobo(ID.LOBO, 0.3, 12, { giro: Math.PI }); }, { cy: 0.55, d: 2.6 }),
  P_(82, S("florestaIrl", "luarC"), 0, 10.6, "geral", "out", (A) => { fogoIrl(A); deitar(A, PADRE, ID.PADRE, -1.4, 10.4, { giro: 1.5, expr: "neutral" }); deitar(A, MENINO, ID.MENINO, 1.2, 10.8, { giro: -1.5, expr: "neutral" }); A.lobo(ID.LOBO, 2.6, 11.2, { giro: -1.6 }); brasas(A, 40, 0.6); }, { cy: 1.6 }),
  P_(83, S("florestaIrl", "luarD"), 2.6, 11.2, "close", "esq", (A) => { fogoIrl(A); A.lobo(ID.LOBO, 2.6, 11.2, { giro: -2.2 }); nevoeiro(A, 0.3); }, { cy: 0.5, d: 3 }),
  P_(84, S("florestaIrl", "aurora"), 0, 12, "geral", "dir", (A) => { A.lobo(ID.LOBO, -1, 12, { x1: 4, z1: 13, t0: 0.2 }); A.andar(PADRE, ID.PADRE, -4, 11.5, 2, 12.3, 0.6, { arma: "crucifix", expr: "smile" }); A.andar(MENINO, ID.MENINO, -5, 11.8, 1, 12.7, 0.6, { expr: "smile" }); luzRaios(A, 2, 8, 14, Math.PI / 2 + 0.3, 0.35); }, { cy: 1.6 }),
  P_(85, S("estudo", "kl6"), 0, 7, "medio", "in", (A) => { A.b({ o: GERALDO, id: ID.GER, x: -0.6, z: 7, clip: "Idle_Talking_Loop", giro: 0.5, expr: "stern" }); for (let i = 0; i < 2; i++) { const id = A.fig(i); pp(A, fradeGen(id), id, 0.6 + i * 0.9, 7.4, { giro: -0.6, clip: "Idle_FoldArms_Loop", expr: "nervous" }); } }, { cy: 1.5 }),
  P_(86, S("estudo", "nublado"), 0.6, 7.4, "rosto", "in", (A) => { const id = A.fig(0); pp(A, fradeGen(id), id, 0.6, 7.4, { giro: -0.3, expr: "shock" }); }, { cy: 1.55 }),
  P_(87, S("estudo", "kl7"), -0.6, 7, "rosto", "esq", (A) => { A.b({ o: GERALDO, id: ID.GER, x: -0.6, z: 7, clip: "Idle_Loop", giro: 0.3, expr: "nervous" }); }, { cy: 1.55 }),
  P_(88, S("tribunal", "kl1"), 0, 9.5, "medio", "dir", (A) => { juizes(A, 3, -1.6, 1.6, 10, 80, fradeGen); }, { cy: 1.6 }),
  P_(89, S("estudo", "luarA"), 0, 7, "medio", "in", (A) => { A.b({ o: { ...fradeGen(A.fig(5)), beard: "#e8e4dc", beardLong: true, cloak: "#2a3a6a" }, id: A.fig(5), x: 0, z: 7, clip: "Sitting_Talking_Loop", sentado: true, y: 0.46, expr: "stern" }); A.s(SPR.livro, 1.3, 0.5, 6.6); titulo(A, "ST. AUGUSTINE", W(89, "augustine"), 2.4, VH * 0.82, 66); }, { cy: 1.3 }),
  P_(90, S("vale", "luarB"), 0, 11, "medio", "in", (A) => { const a = 0.5 + 0.5 * Math.sin(A.t * 3); if (a > 0.3) A.lobisomem(ID.LOBO + 905, 0, 11, { clip: "idle-loop" }); nevoeiro(A, 0.55, "90,100,150"); }, { cy: 1.6, d: 6 }),
  P_(91, S("florestaIrl", "luarE"), 0, 12, "medio", "dir", (A) => { A.lobo(ID.LOBO, 0, 12, { giro: Math.PI - 0.4 }); fogoIrl(A); }, { cy: 0.8, d: 4.2 }),
  P_(92, S("florestaIrl", "luarF"), 0, 12, "close", "in", (A) => { A.lobo(ID.LOBO, 0, 12, { giro: Math.PI + 0.3, uiva: -0.3 }); }, { cy: 0.5, d: 3 }),
  P_(93, S("costaIrl", "lua"), 0, 12, "medio", "in", (A) => { A.lobo(ID.LOBO, 0.6, 12, { giro: -0.4 }); }, { cy: 1.4, d: 6 }),
  P_(94, S("florestaIrl", "noite"), 0, 13, "geral", "esq", (A) => { A.lobo(ID.LOBO, -5, 14, { x1: 4, z1: 12, t0: 0 }); nevoeiro(A, 0.4); }, { cy: 1.4, d: 8 }),
  P_(95, S("colinaLua", "luarA"), 0, 20, "geral", "in", (A) => { A.lobo(ID.LOBO, 0.4, 20, { uiva: 1, giro: 0.3 }); }, { cy: 2.4, d: 12 }),
  P_(96, S("florestaIrl", "lua"), 0, 12, "rosto", "in", (A) => { A.lobo(ID.LOBO, 0, 12, { giro: Math.PI }); }, { cy: 0.55, d: 2.6 }),
  P_(97, S("castelo", "luarA"), 0, 14, "geral", "in", (A) => { corvos(A, A.t); nevoeiro(A, 0.3); }, { cy: 2.6, d: 14, tr: "escuro" }),
  // ===================== 4. O CAVALEIRO QUE ESCONDIA AS ROUPAS =====================
  P_(98, S("corteRei", "kl1"), 0, 12, "geral", "in", (A) => { trono(A, HENRIQUE, ID.HEN, 0, 17); A.b({ o: MARIE, id: ID.MAR, x: -1.2, z: 13, clip: "Idle_Talking_Loop", giro: 0.6, expr: "smile", arma: "book" }); A.povo(cortesaoGen, 5, -4, 4, 13.5, 15, 90); cartela(A, "III. THE KNIGHT", "WHO HID HIS CLOTHES", T(98) + 0.1, 3.4); titulo(A, "MARIE DE FRANCE", W(98, "marie"), 2.6, VH * 0.82, 66); }, { cy: 1.8, tr: "fade" }),
  P_(99, S("castelo", "pomar"), 0, 11, "medio", "dir", (A) => { A.cavaleiro(BISCLAV, ID.CAV, 0, 11, 0, 2, { giro: 0.5 }); }, { cy: 1.8, d: 7 }),
  P_(100, S("corteRei", "kl5"), 0, 12, "medio", "in", (A) => { trono(A, REIBRET, ID.REI, 0, 15); A.b({ o: BISCLAV, id: ID.CAV, x: -0.8, z: 12.6, clip: "Fixing_Kneeling", t: 1.1, loop: false, giro: Math.PI, expr: "smile" }); pp(A, ESPOSA, ID.ESP, 1.2, 12.4, { giro: Math.PI, expr: "smile" }); }, { cy: 1.6, d: 6 }),
  P_(101, S("castelo", "crepusculo"), 0, 12, "geral", "esq", (A) => { A.andar(BISCLAV, ID.CAV, 0, 10, 6, 16, 0.2, { expr: "sad" }); }, { cy: 1.8 }),
  P_(102, S("camara", "luarB"), 0, 7, "medio", "in", (A) => { pp(A, ESPOSA, ID.ESP, 0.6, 7, { clip: "Idle_FoldArms_Loop", giro: 0.4, expr: "nervous" }); vela(A, -0.8, 0.9, 6.8); }, { cy: 1.5 }),
  P_(103, S("camara", "noite"), 0, 7, "medio", "dir", (A) => { pp(A, ESPOSA, ID.ESP, -0.7, 7, { clip: "Idle_Talking_Loop", giro: 0.8, expr: "sad" }); pp(A, BISCLAV, ID.CAV, 0.8, 7.2, { giro: -0.8, expr: "nervous", clip: "Idle_No_Loop" }); vela(A, 0, 0.9, 6.6); tremeLuz(A, 0.12); }, { cy: 1.5 }),
  P_(104, S("camara", "lua"), 0.8, 7.2, "rosto", "in", (A) => { pp(A, BISCLAV, ID.CAV, 0.8, 7.2, { giro: -0.5, expr: "fear" }); sombraParede(A, 0.8, 7.2, 9.5, 4, 1.3, 0.4); }, { cy: 1.55 }),
  P_(105, S("castelo", "luarC"), 0, 10.5, "medio", "in", (A) => { const u = A.t - T(105); A.b({ o: BISCLAV, id: ID.CAV, x: 0.2, z: 10.6, clip: "PickUp_Table", giro: 0.4, expr: "nervous" }); if (u > 1.6) A.s(SPR.roupas, -0.6, 0, 10.4); }, { cy: 1.1 }),
  P_(106, S("castelo", "luarD"), -0.6, 10.4, "close", "in", (A) => { A.s(SPR.roupas, -0.6, 0, 10.4); A.lobo(ID.CAV + 700, 1.6, 11.6, { x1: 4, z1: 15, t0: 1.0 }); nevoeiro(A, 0.25); }, { cy: 0.5, d: 2.6 }),
  P_(107, S("camara", "luarE"), 0.6, 7, "rosto", "in", (A) => { pp(A, ESPOSA, ID.ESP, 0.6, 7, { expr: "fear" }); tremeLuz(A, 0.14); }, { cy: 1.55 }),
  P_(108, S("castelo", "dusk1"), 0, 11, "medio", "dir", (A) => { pp(A, ESPOSA, ID.ESP, -0.6, 11, { clip: "Spell_Simple_Shoot", t: 0.5, loop: false, giro: 0.8, expr: "grin" }); pp(A, AMANTE, ID.AMA, 0.7, 11.2, { giro: -0.8, expr: "grin" }); }, { cy: 1.5 }),
  P_(109, S("castelo", "luarE"), 0, 10.4, "medio", "in", (A) => { const u = A.t - T(109); A.b({ o: AMANTE, id: ID.AMA, x: 0, z: 10.6, clip: "PickUp_Table", giro: -0.4, expr: "grin" }); if (u < 1.8) A.s(SPR.roupas, -0.6, 0, 10.4); }, { cy: 1.1 }),
  P_(110, S("camara", "alvorada"), 0, 7, "medio", "out", (A) => { pp(A, ESPOSA, ID.ESP, 0.6, 7.4, { giro: 2.6, expr: "neutral" }); }, { cy: 1.5 }),
  P_(111, S("corteRei", "kl6"), 0, 12, "medio", "in", (A) => { pp(A, ESPOSA, ID.ESP, -0.5, 12, { giro: 0.3, expr: "smile" }); pp(A, AMANTE, ID.AMA, 0.5, 12, { giro: -0.3, expr: "grin" }); A.povo(cortesaoGen, 4, -3.5, 3.5, 13.5, 15, 95); }, { cy: 1.6 }),
  P_(112, S("cacaReal", "tardeLonga"), 0, 12, "geral", "dir", (A) => { A.lobo(ID.CAV + 700, -2, 13, { x1: 3, z1: 12, t0: 0, corre: true }); for (let i = 0; i < 3; i++) A.lobo(430 + i, -6 + i, 13.5 + (i % 2), { tipo: "Dog", x1: 1 + i, z1: 12.4, t0: 0.3, corre: true }); A.cavaleiro(REIBRET, ID.REI, -6, 14, 2.2, 1); }, { cy: 1.8 }),
  P_(113, S("cacaReal", "outono"), 0, 11, "medio", "in", (A) => { pp(A, REIBRET, ID.REI, 0.6, 11, { giro: -0.6, expr: "shock" }); A.lobo(ID.CAV + 700, -0.4, 11.4, { giro: 1.2 }); }, { cy: 1.3 }),
  P_(114, S("cacaReal", "rosendal"), -0.4, 11.4, "close", "in", (A) => { pp(A, REIBRET, ID.REI, 0.6, 11, { giro: -0.6, expr: "sad" }); A.lobo(ID.CAV + 700, -0.2, 11.2, { giro: 1.5 }); }, { cy: 0.9, d: 3.4 }),
  P_(114, S("cacaReal", "kl3"), 0.6, 11, "rosto", "in", (A) => { pp(A, REIBRET, ID.REI, 0.6, 11, { giro: -0.4, expr: "stern" }); }, { at: FL(4), cy: 1.55 }),
  P_(115, S("corteRei", "kl7"), 0, 12, "geral", "esq", (A) => { A.andar(REIBRET, ID.REI, -3, 11, 2, 12, 0); A.lobo(ID.CAV + 700, -3.6, 11.6, { x1: 1.4, z1: 12.6, t0: 0 }); }, { cy: 1.8 }),
  P_(116, S("camara", "noite"), 0, 8, "medio", "in", (A) => { A.lobo(ID.CAV + 700, -1, 7.6, { deita: 1, giro: 1.4 }); vela(A, 1, 0.9, 7.2); }, { cy: 1.2 }),
  P_(117, S("corteRei", "pernice"), 0, 12, "medio", "dir", (A) => { A.lobo(ID.CAV + 700, -1, 12, { giro: 0.4 }); A.povo(cortesaoGen, 4, -3, 3, 12.6, 14, 100, () => ({ expr: "smile" })); }, { cy: 1.4 }),
  P_(118, S("corteRei", "drakens"), 0.6, 12, "rosto", "in", (A) => { pp(A, AMANTE, ID.AMA, 0.6, 12, { expr: "nervous", giro: -0.4 }); }, { cy: 1.55 }),
  P_(119, S("corteRei", "colinas"), 0, 12, "medio", "in", (A) => { const u = A.t - T(119); A.lobo(ID.CAV + 700, -1.4, 12, { salto: u > 0.6 && u < 1.4 ? 1 : 0, giro: 1.6 }); A.b({ o: AMANTE, id: ID.AMA, x: 0.8, z: 12, clip: "Hit_Knockback", atraso: 0.8, giro: -1.2, expr: "fear" }); }, { cy: 1.2, hits: [T(119) + 1.0] }),
  P_(120, S("castelo", "kl2"), 0, 12, "medio", "esq", (A) => { A.andar(ESPOSA, ID.ESP, 3, 12, 0.6, 11.4, 0, { arma: "bag", expr: "smile" }); pp(A, REIBRET, ID.REI, -1, 11.6, { giro: 0.8 }); A.lobo(ID.CAV + 700, -2, 11.8, { giro: 1.2 }); }, { cy: 1.5 }),
  P_(121, S("castelo", "kl3"), -2, 11.8, "rosto", "in", (A) => { A.lobo(ID.CAV + 700, -2, 11.8, { giro: 1.5 }); pulsoVermelho(A, T(121) + 0.3, 1.2, 0.35); }, { cy: 0.5, d: 2.4 }),
  P_(122, S("castelo", "sangue"), 0, 11.6, "medio", "in", (A) => { const u = A.t - W(122, "tore"); A.lobo(ID.CAV + 700, -1.2, 11.6, { salto: u > -0.3 && u < 0.5 ? 1 : 0, giro: 1.6 }); A.b({ o: ESPOSA, id: ID.ESP, x: 0.4, z: 11.6, clip: "Hit_Head", atraso: W(122, "tore") - T(122), giro: -1.2, expr: "fear" }); if (u > 0) { pulsoVermelho(A, W(122, "tore"), 1.4, 0.6); } }, { cy: 1.2, tr: "whip" }),
  P_(123, S("corteRei", "sangue2"), 0, 13, "medio", "in", (A) => { trono(A, REIBRET, ID.REI, 0, 15); A.pose({ o: ESPOSA, id: ID.ESP, x: 0, z: 12.6, giro: Math.PI, expr: "sad" }, "Fixing_Kneeling", 1.2); }, { cy: 1.6, d: 6 }),
  P_(124, S("corteRei", "kf48"), 0, 12, "medio", "dir", (A) => { const id = A.fig(1); A.andar(cortesaoGen(id), id, -3, 12, 0, 12, 0, { arma: "bag" }); A.s(SPR.roupas, 0.6, 0, 11.8); }, { cy: 1.4 }),
  P_(125, S("camara", "luarF"), 0, 8, "medio", "out", (A) => { A.lobo(ID.CAV + 700, 0, 8, { giro: 0.3 }); A.s(SPR.roupas, 1, 0, 7.8); vela(A, -1.2, 0.9, 7.6); }, { cy: 1.2 }),
  P_(126, S("camara", "alvorada"), 0, 8, "medio", "in", (A) => { deitar(A, BISCLAV, ID.CAV, 2.2, 8.6, { y: 0.55, expr: "neutral" }); A.andar(REIBRET, ID.REI, -3, 7, -0.6, 7.6, 0.2, { expr: "shock" }); luzRaios(A, 1, 5, 8.6, Math.PI / 2 + 0.3, 0.3); }, { cy: 1.3 }),
  P_(127, S("castelo", "nublado"), 0, 12, "geral", "dir", (A) => { A.andar(ESPOSA, ID.ESP, 0, 11, 6, 13, 0, { expr: "sad" }); A.andar(AMANTE, ID.AMA, -1, 11.4, 5, 13.4, 0, { expr: "sad" }); for (let i = 0; i < 2; i++) { const id = A.fig(i); pp(A, soldadoGen(id), id, -3 + i, 11, { arma: "spear", giro: 0.8 }); } }, { cy: 1.8 }),
  P_(128, S("camara", "cinza"), 0, 7.5, "medio", "in", (A) => { for (let i = 0; i < 3; i++) { const id = A.fig(i); pp(A, { ...cortesaoGen(id), dress: "#4a3a5a", jacket: "#4a3a5a", hat: "veil", cap: "#f4efe4" }, id, -1.2 + i * 1.2, 7.5, { clip: "Idle_No_Loop", expr: "sad" }); } }, { cy: 1.4 }),
  P_(129, S("castelo", "luarF"), 0, 10.4, "medio", "in", (A) => { A.s(SPR.roupas, -0.6, 0, 10.4); nevoeiro(A, 0.3); }, { cy: 0.8, d: 3.4 }),
  P_(130, S("corteRei", "kl2"), -1, 12, "close", "in", (A) => { A.lobo(ID.CAV + 700, -1, 12, { giro: Math.PI }); }, { cy: 0.55, d: 2.8 }),
  P_(132, S("camara", "lua"), 0, 8, "close", "dir", (A) => { A.lobo(ID.CAV + 700, 0, 8, { giro: 0.4, uiva: 0.5 }); }, { cy: 0.6, d: 3 }),
  P_(134, S("castelo", "sangue2"), 0.4, 11, "rosto", "in", (A) => { pp(A, AMANTE, ID.AMA, 0.4, 11, { expr: "grin", arma: "bag" }); sombraParede(A, 0.4, 11, 14, 4.4, 1.2, 0.4); }, { cy: 1.55 }),
  // ===================== 5. A LUA =====================
  P_(135, S("colinaLua", "lua"), 0, 20, "geral", "in", (A) => { cartela(A, "IV. THE MOON", "", T(135) + 0.1, 3); }, { cy: 3, d: 14, tr: "escuro" }),
  P_(136, S("colinaLua", "luarC"), 0, 18, "medio", "in", (A) => { A.lobisomem(ID.LOBO + 906, 0, 18, { clip: "idle_bare_teeth", giro: 0.2 }); nevoeiro(A, 0.3, "80,90,140"); }, { cy: 1.8, d: 6 }),
  P_(137, S("corteImp", "kl2"), 0, 13, "medio", "in", (A) => { trono(A, OTO, ID.OTO, 0, 18); A.b({ o: GERVASIO, id: ID.GERV, x: 0.4, z: 14, clip: "Interact", giro: Math.PI, expr: "smile", arma: "book" }); titulo(A, "GERVASE OF TILBURY", W(137, "jervase"), 2.8, VH * 0.82, 66, "c. 1210"); }, { cy: 1.8, d: 7 }),
  P_(138, S("corteImp", "kl6"), 0.4, 14, "close", "in", (A) => { A.b({ o: GERVASIO, id: ID.GERV, x: 0.4, z: 14, clip: "Idle_Talking_Loop", giro: Math.PI - 0.3, expr: "grin", arma: "book" }); }, { cy: 1.5 }),
  P_(138, S("corteImp", "crepusculo"), 0, 15, "medio", "dir", (A) => { trono(A, OTO, ID.OTO, 0, 18, { expr: "shock" }); A.b({ o: GERVASIO, id: ID.GERV, x: 0.4, z: 14, clip: "Idle_Talking_Loop", giro: Math.PI, expr: "stern" }); }, { at: FL(5), cy: 1.8, d: 6 }),
  M_(139, (t) => ({ ...EUR, cx: 0.5, cy: 50.5, zoom: 1.6, regioes: { franca: t > T(139) ? 1 : 0, inglaterra: t > T(140) ? 1 : 0 }, lua: 0.1 + 0.8 * clamp((t - T(139)) / 4), lobos: [{ p: [2, 47], t0: T(139) + 0.5 }, { p: [-1.5, 52], t0: T(140) + 0.2 }] })),
  P_(141, S("auvergne", "luarD"), 0, 14, "geral", "in", (A) => { A.andar(RAIMBAUD, ID.RAIM, -2, 16, 1, 13, 0, { expr: "sad" }); nevoeiro(A, 0.3); }, { cy: 2.2 }),
  P_(142, S("auvergne", "neve"), 0, 12, "medio", "dir", (A) => { pp(A, { ...RAIMBAUD, hat: "hair", jacket: "#1e3a6a", fur: undefined, beardLong: false }, ID.RAIM, 0, 12, { expr: "stern" }); titulo(A, "RAIMBAUD OF POUGET", W(142, "rahmboh"), 2.8, VH * 0.82, 66, "AUVERGNE"); }, { cy: 1.5, wx: ["snow", 50, 0.5] }),
  P_(143, S("auvergne", "neve2"), 0, 12, "geral", "esq", (A) => { A.andar(RAIMBAUD, ID.RAIM, 2, 11, -4, 16, 0, { expr: "sad" }); }, { cy: 1.8, wx: ["snow", 70, 0.6] }),
  P_(146, S("auvergne", "luarE"), 0, 13, "geral", "in", (A) => { A.b({ o: RAIMBAUD, id: ID.RAIM, x: 0, z: 13, clip: "Zombie_Walk_Fwd_Loop", anda: true, t: A.lt, giro: 0.3, expr: "dazed" }); }, { cy: 1.6 }),
  P_(147, S("auvergne", "luarF"), 0, 12, "rosto", "in", (A) => { A.b({ o: RAIMBAUD, id: ID.RAIM, x: 0, z: 12, clip: "Zombie_Idle_Loop", expr: "dazed" }); tremeLuz(A, 0.1, "120,140,220"); }, { cy: 1.5 }),
  P_(149, S("auvergne", "noite"), 0, 12, "medio", "in", (A) => { const u = A.t - W(149, "animal", 1); if (u < 0) A.b({ o: RAIMBAUD, id: ID.RAIM, x: 0, z: 12, clip: "Crouch_Fwd_Loop", anda: true, t: A.lt, giro: 0.6, expr: "dazed" }); else A.lobo(ID.RAIM + 700, 0, 12, { giro: 0.6, cor: "#4a4642" }); if (u > 0 && u < 0.3) pulsoVermelho(A, A.t, 0.5, 0.4); }, { cy: 1.0, d: 4.6 }),
  P_(150, S("auvergne", "luarA"), 0, 12, "geral", "dir", (A) => { A.lobo(ID.RAIM + 700, -4, 13, { x1: 1, z1: 12, t0: 0, corre: true, cor: "#4a4642" }); const id = A.fig(1); A.andar(aldeaoGen(id), id, 1, 12, 6, 12.5, 0.2, { corre: true, expr: "fear" }); }, { cy: 1.6 }),
  P_(151, S("clareira", "neve"), 0, 12, "medio", "in", (A) => { const u = A.t - W(151, "cut"); A.b({ o: LENHADOR, id: ID.LEN, x: 0.8, z: 12, clip: u < 0 ? "TreeChopping_Loop" : "Sword_Attack", t: u < 0 ? A.lt : Math.min(u + 0.2, 0.9), loop: u < 0, arma: "axe", giro: -1.2, expr: "shout" }); A.lobo(ID.RAIM + 700, -0.6, 12, { salto: u > -0.5 && u < 0.2 ? 1 : 0, giro: 1.4, cor: "#4a4642" }); }, { cy: 1.1, wx: ["snow", 50, 0.5], hits: [W(151, "cut")] }),
  P_(152, S("clareira", "luarA"), 0, 12, "medio", "out", (A) => { escurece(A, 0.2); pp(A, LENHADOR, ID.LEN, 0.8, 12, { arma: "axe", giro: -1.2, expr: "shock" }); fumaca(A, -0.6, 0.5, 12, 0.8, 5); }, { cy: 1.2, tr: "flash" }),
  P_(153, S("clareira", "luarB"), 0, 12, "medio", "in", (A) => { deitar(A, RAIMBAUD, ID.RAIM, -0.6, 12.1, { expr: "pained" }); A.pose({ o: LENHADOR, id: ID.LEN, x: 0.8, z: 12, giro: -1.2, expr: "sad", arma: "axe" }, "Fixing_Kneeling", 1.2); }, { cy: 0.9 }),
  P_(153, S("clareira", "kl5"), -0.6, 12.1, "close", "in", (A) => { deitar(A, RAIMBAUD, ID.RAIM, -0.6, 12.1, { expr: "smile" }); }, { at: FL(6), cy: 0.5, d: 2.6 }),
  P_(154, S("auvergne", "verao"), 0, 14, "geral", "out", (A) => { A.andar(RAIMBAUD, ID.RAIM, 0, 12, 0.4, 18, 0, { expr: "sad", clip: "Walk_Loop" }); }, { cy: 2.4 }),
  P_(156, S("ruaTudor", "kl1"), 0, 10, "medio", "dir", (A) => { const id = A.fig(1); pp(A, aldeaoGen(id), id, 0.8, 10.4, { clip: "Push_Loop", giro: -1, expr: "stern" }); A.b({ o: RAIMBAUD, id: ID.RAIM, x: -0.6, z: 10, clip: "Hit_Knockback", giro: 1, expr: "fear" }); }, { cy: 1.4 }),
  P_(157, S("florestaIrl", "dusk1"), 0, 14, "geral", "in", (A) => { A.andar(RAIMBAUD, ID.RAIM, 0, 10, 0.5, 18, 0, { clip: "Zombie_Walk_Fwd_Loop", expr: "dazed" }); nevoeiro(A, 0.4, "130,110,110"); }, { cy: 1.6 }),
  P_(158, S("colinaLua", "luarE"), 0, 20, "geral", "esq", (A) => { nevoeiro(A, 0.3); }, { cy: 3, d: 14 }),
  P_(159, S("medico", "qmeio"), 0, 7, "medio", "in", (A) => { A.b({ o: PAULO, id: ID.PAU, x: 0, z: 6.6, clip: "Idle_Talking_Loop", expr: "stern", arma: "scroll" }); }, { cy: 1.5, tr: "fade" }),
  P_(160, S("medico", "qmanha"), 0, 6.6, "close", "dir", (A) => { A.b({ o: PAULO, id: ID.PAU, x: 0, z: 6.6, clip: "PickUp_Table", expr: "neutral", arma: "scroll" }); titulo(A, "PAUL OF AEGINA", W(160, "paul"), 2.6, VH * 0.82, 64, "7th CENTURY"); titulo(A, "LYCANTHROPY", W(160, "lycanthropy"), 2.4, VH * 0.2, 96); }, { cy: 1.5 }),
  P_(161, S("tumulos2", "luarD"), 0, 12, "geral", "in", (A) => { A.b({ o: DOENTE, id: ID.DOE, x: 0, z: 12, clip: "Zombie_Walk_Fwd_Loop", anda: true, t: A.lt, giro: 0.4, expr: "dazed" }); const id = A.fig(2); A.b({ o: { ...DOENTE, hair: "#6a5a4a" }, id, x: 2.4, z: 14, clip: "Zombie_Scratch", expr: "dazed" }); nevoeiro(A, 0.4, "70,80,120"); }, { cy: 1.6 }),
  P_(162, S("medico", "verao2"), 0, 7, "geral", "in", (A) => { pp(A, PAULO, ID.PAU, -1.2, 7, { giro: 0.5 }); const id = A.fig(1); pp(A, fradeGen(id), id, 0, 7.3); pp(A, aldeaoGen(A.fig(2)), A.fig(2), 1.2, 7, { giro: -0.5, arma: "lantern", clip: "Idle_Lantern_Loop", expr: "fear" }); }, { cy: 1.6 }),
  P_(163, S("medico", "qtarde"), -1.2, 7, "rosto", "in", (A) => { pp(A, PAULO, ID.PAU, -1.2, 7, { expr: "stern" }); }, { cy: 1.55 }),
  P_(164, S("tribunal", "kl2"), 0, 9, "rosto", "in", (A) => { const id = A.fig(1); pp(A, INQUISIDOR, ID.INQ + 50, 0, 9, { arma: "crucifix", expr: "stern" }); void id; }, { cy: 1.55 }),
  P_(165, S("vilaNeve", "luarF"), 0, 11, "medio", "in", (A) => { const id = A.fig(1); A.b({ o: aldeaoGen(id), id, x: -0.8, z: 10.6, clip: "Idle_Lantern_Loop", arma: "lantern", giro: 0.6, expr: "fear" }); A.lobisomem(ID.LOBO + 907, 2, 14, { clip: "idle_sniff", giro: -2.6 }); nevoeiro(A, 0.35); }, { cy: 1.4, wx: ["snow", 50, 0.5] }),
  P_(166, S("praca", "crepusculo"), 0, 13, "medio", "in", (A) => { fumaca(A, 0, 2, 13, 0.8, 3); }, { cy: 2, d: 6 }),
  P_(167, S("praca", "sangue2"), 0, 13, "medio", "in", (A) => { fogo(A, 0, 0.4, 13, 1.6, 2); brasas(A, 60, 0.8); }, { cy: 2.2, d: 7, tr: "flash" }),
  // ===================== 6. O HOMEM DE PRETO =====================
  P_(168, S("montanhaB", "tempestade"), 0, 14, "geral", "in", (A) => { cartela(A, "V. THE MAN IN BLACK", "", T(168) + 0.1, 3); chuvaForte(A, 200, 0.4); relampago(A, [T(168) + 1.4]); }, { cy: 2.6, sepia: true, tr: "escuro" }),
  P_(169, S("tribunal", "nublado"), 0, 9, "medio", "in", (A) => { pp(A, INQUISIDOR, ID.INQ, 0, 9.4, { clip: "Idle_Talking_Loop", arma: "crucifix", expr: "stern" }); }, { cy: 1.5, sepia: true }),
  P_(170, S("vale", "luarA"), 0, 11, "medio", "in", (A) => { A.lobisomem(ID.LOBO + 908, 0, 11, { clip: "idle_bare_teeth", giro: 0.2 }); A.b({ o: ESTRANHO, id: ID.NEG, x: -1.4, z: 11.6, clip: "Idle_Loop", giro: 0.6, expr: "grin" }); nevoeiro(A, 0.4, "60,60,80"); }, { cy: 1.6, d: 6 }),
  P_(171, S("tribunal", "kl6"), 0, 9.5, "medio", "dir", (A) => { juizes(A, 3, -1.5, 1.5, 10, 120, (id) => (hash(id) < 0.3 ? INQUISIDOR : fradeGen(id))); A.b({ o: aldeaoGen(A.fig(9)), id: A.fig(9), x: 0, z: 7.6, clip: "Idle_No_Loop", giro: Math.PI, arma: "chain", expr: "fear" }); }, { cy: 1.6, sepia: true }),
  M_(172, (t) => ({ ...EUR, cx: 5.4, cy: 47, zoom: 3.2, titulo: "POLIGNY · 1521", tt: T(172) + 0.2, cidades: [{ n: "poligny", t0: T(172) + 0.6 }], regioes: { borgonha: 1 }, lua: 0.2 }), () => {}, { tr: "fade" }),
  P_(172, S("tribunal", "cinza"), 0, 9, "medio", "in", (A) => { pp(A, INQUISIDOR, ID.INQ, 0, 10, { clip: "Spell_Simple_Shoot", t: 0.5, loop: false, giro: Math.PI, expr: "stern", arma: "crucifix" }); pp(A, BURGOT, ID.BUR, -0.7, 8, { giro: 0, expr: "fear", arma: "chain" }); pp(A, VERDUN, ID.VER, 0.7, 8, { giro: 0, expr: "fear", arma: "chain" }); titulo(A, "PIERRE BURGOT · MICHEL VERDUN", W(172, "pierre"), 3, VH * 0.82, 56); }, { w: "two", cy: 1.5, sepia: true }),
  P_(173, S("montanhaB", "luarE"), 0, 12, "geral", "esq", (A) => { A.andar(BURGOT, ID.BUR, -4, 12, 1, 11.4, 0, { arma: "staff", expr: "fear" }); for (let i = 0; i < 2; i++) A.bichos.push({ tipo: "Sheep", id: 530 + i, x: 3 + i, z: 14 + i, giro: 1, clip: "Idle", t: A.lt, cor: "#d8d0c0" }); chuvaForte(A, 220, 0.4); relampago(A, [W(173, "stranger")]); if (A.t > W(173, "stranger")) pp(A, ESTRANHO, ID.NEG, 2.4, 11.6, { giro: -1.2, expr: "grin" }); }, { cy: 1.6, sepia: true }),
  P_(174, S("montanhaB", "tempestade"), 2.4, 11.6, "rosto", "in", (A) => { pp(A, ESTRANHO, ID.NEG, 2.4, 11.6, { giro: -0.5, expr: "grin" }); chuvaForte(A, 160, 0.3); }, { cy: 1.55, sepia: true }),
  P_(175, S("montanhaB", "luarF"), 0, 11.6, "medio", "in", (A) => { A.pose({ o: BURGOT, id: ID.BUR, x: -0.4, z: 11.4, giro: 1.2, expr: "fear" }, "Fixing_Kneeling", 1.2); pp(A, ESTRANHO, ID.NEG, 1, 11.6, { giro: -1.2, expr: "grin", clip: "Spell_Simple_Idle_Loop" }); relampago(A, [W(175, "god")]); }, { cy: 1.3, sepia: true }),
  P_(176, S("montanhaB", "noite"), 0.4, 11.6, "medio", "in", (A) => { A.s(SPR.pote, 0.4, 0.95, 11.5); pp(A, ESTRANHO, ID.NEG, 1, 11.6, { giro: -1.2, clip: "Interact", expr: "grin" }); pp(A, VERDUN, ID.VER, -0.4, 11.4, { giro: 1.2, expr: "nervous" }); }, { cy: 1.2, sepia: true }),
  P_(177, S("montanhaB", "lua"), 0, 12, "medio", "in", (A) => { const u = A.t - W(177, "wolves"); if (u < 0) A.b({ o: BURGOT, id: ID.BUR, x: 0, z: 12, clip: "Interact", expr: "dazed" }); else A.lobisomem(ID.BUR + 700, 0, 12, { clip: "idle_bare_teeth" }); if (u > 0 && u < 0.3) pulsoVermelho(A, A.t, 0.6, 0.5); nevoeiro(A, 0.3); }, { cy: 1.5, d: 5.6 }),
  P_(178, S("tribunal", "kl3"), 0, 8, "medio", "dir", (A) => { pp(A, BURGOT, ID.BUR, -0.5, 8, { clip: "Idle_Talking_Loop", giro: Math.PI, expr: "fear", arma: "chain" }); pp(A, VERDUN, ID.VER, 0.6, 8.2, { clip: "Idle_No_Loop", giro: Math.PI, expr: "fear", arma: "chain" }); }, { cy: 1.5, sepia: true }),
  P_(179, S("praca", "sangue"), 0, 13, "geral", "in", (A) => { fogo(A, 0, 0.4, 13, 1.8, 4); fumaca(A, 0, 3, 13.4, 2, 6); brasas(A, 80, 0.9); turba(A, 8, -5, 5, 9, 10.5, 140); carimbo(A, "BURNED", T(179) + 0.3, VW * 0.72, VH * 0.25, -0.12, 100); }, { cy: 2.2 }),
  M_(180, (t) => ({ ...EUR, cx: 5.4, cy: 47, zoom: 3.2, titulo: "DOLE · 1573", tt: T(180) + 0.2, cidades: [{ n: "poligny", t0: T(180) - 9 }, { n: "dole", t0: T(180) + 0.6 }], rastros: [{ de: [5.7, 46.84], para: [5.49, 47.09], t0: T(180) + 0.8, dur: 2 }], regioes: { borgonha: 1 }, lua: 0.3 })),
  P_(181, S("dole", "kl6"), 0, 12, "geral", "dir", (A) => { turba(A, 10, -5, 5, 11, 14, 150, true); pp(A, JUIZ_BED, ID.JUIZ + 60, -1.5, 10.5, { arma: "scroll", clip: "Idle_Talking_Loop", giro: 0.4 }); }, { cy: 1.8 }),
  P_(182, S("dole", "crepusculo"), 0, 11, "medio", "in", (A) => { for (let i = 0; i < 2; i++) { const id = A.fig(i + 20); pp(A, { ...aldeaoGen(id), dress: "#5a4a3a", jacket: "#5a4a3a", hat: "veil", cap: "#e0d8c8" }, id, -0.6 + i * 1.2, 11, { clip: "Idle_No_Loop", expr: "sad", giro: (i ? -1 : 1) * 0.4 }); } }, { cy: 1.4 }),
  P_(183, S("clareira", "luarD"), 0, 12, "medio", "dir", (A) => { pp(A, GARNIER, ID.GAR, 0, 12, { clip: "Hit_Knockback", expr: "fear" }); for (let i = 0; i < 2; i++) { const id = A.fig(i); pp(A, soldadoGen(id), id, (i ? 1 : -1) * 1.2, 12.3, { arma: i ? "torch" : "spear", giro: (i ? -1 : 1) * 1.2, expr: "shout" }); } titulo(A, "GILLES GARNIER", W(183, "gilles"), 2.6, VH * 0.82, 64); }, { cy: 1.5 }),
  P_(184, S("tribunal", "luarB"), 0, 8.4, "rosto", "in", (A) => { pp(A, GARNIER, ID.GAR, 0, 8.4, { clip: "Idle_Talking_Loop", expr: "grin", arma: "chain" }); tremeLuz(A, 0.14); }, { cy: 1.55 }),
  P_(185, S("praca", "noite"), 0, 13, "medio", "in", (A) => { fogo(A, 0, 0.4, 13, 2, 5); brasas(A, 90, 1); turba(A, 6, -4, 4, 9.6, 10.6, 160); }, { cy: 2.2, d: 7 }),
  P_(186, S("florestaIrl", "luarC"), 0, 10.4, "geral", "in", (A) => { fogoIrl(A); padreFogo(A, { expr: "neutral" }); A.lobo(ID.LOBO, 2.4, 11, { giro: -1.4 }); }, { cy: 1.6, tr: "passado" }),
  P_(187, S("costaIrl", "luarD"), 0, 12, "medio", "esq", (A) => { nevoeiro(A, 0.3); }, { cy: 1.6, d: 6 }),
  P_(188, S("florestaIrl", "luarE"), 2.4, 11, "close", "out", (A) => { fogoIrl(A); A.lobo(ID.LOBO, 2.4, 11, { giro: -1.6 }); }, { cy: 0.55, d: 3 }),
  P_(189, S("tribunal", "sangue"), 0, 9, "medio", "in", (A) => { pp(A, ESTRANHO, ID.NEG, -0.6, 9, { clip: "Spell_Simple_Idle_Loop", giro: 0.8, expr: "grin" }); A.lobisomem(ID.LOBO + 909, 1, 9.4, { clip: "idle_sniff", giro: -1.2 }); pulsoVermelho(A, T(189) + 0.5, 1.4, 0.45); }, { cy: 1.6, d: 6 }),
  P_(190, S("praca", "sangue2"), 0, 13, "geral", "out", (A) => { fogo(A, 0, 0.4, 13, 2.2, 8); fumaca(A, 0, 3.5, 13.5, 2.4, 9); brasas(A, 100, 1); }, { cy: 2.4 }),
  // ===================== 7. O CINTO DO DIABO =====================
  P_(191, S("execucao", "luarA"), 0, 18, "geral", "in", (A) => { cartela(A, "VI. THE DEVIL'S BELT", "", T(191) + 0.1, 3); corvos(A, A.t); }, { cy: 3, tr: "passado" }),
  M_(192, (t) => ({ ...EUR, cx: 6.7, cy: 51, zoom: 3.4, titulo: "BEDBURG · 1589", tt: T(192) + 0.2, cidades: [{ n: "cologne", t0: T(192) + 0.4 }, { n: "bedburg", t0: T(192) + 0.9, fogo: T(192) + 1.5 }], regioes: { renania: 1 }, lua: 1 })),
  P_(194, S("bedburg", "cinza"), 0, 12, "geral", "dir", (A) => { for (let i = 0; i < 4; i++) { const id = A.fig(i); A.andar(soldadoGen(id), id, -6 + i * 1.3, 12 + (i % 2), 6 + i, 12.6, 0, { arma: i % 2 ? "spear" : "torch", expr: "stern" }); } fumaca(A, -6, 2, 18, 1.6, 7); }, { cy: 1.8 }),
  P_(195, S("bedburg", "tempestade"), 0, 14, "drone", "voa", (A) => { fumaca(A, 6, 2, 18, 2, 8); fumaca(A, -8, 2, 22, 2, 9); corvos(A, A.t); }, { d: 22, cy: 11 }),
  P_(197, S("bedburg", "noite"), 0, 12, "geral", "in", (A) => { A.matilha(5, -5, 4, 11, 16, 50, { anda: 3 }); nevoeiro(A, 0.35); }, { cy: 1.6 }),
  P_(198, S("ruaTudor", "nublado"), 0, 10, "medio", "dir", (A) => { pp(A, STUMPP, ID.STU, 0, 10, { clip: "Hit_Knockback", expr: "fear" }); for (let i = 0; i < 2; i++) { const id = A.fig(i + 30); pp(A, soldadoGen(id), id, (i ? 1 : -1) * 1.2, 10.3, { arma: "spear", giro: (i ? -1 : 1) * 1.2, expr: "shout" }); } titulo(A, "PETER STUMPP", W(198, "peter"), 2.6, VH * 0.82, 66); }, { cy: 1.5 }),
  P_(199, S("masmorra", "lua"), 0, 7, "medio", "in", (A) => { pp(A, STUMPP_PRESO, ID.STU, 0, 7, { clip: "Hit_Chest", arma: "chain", expr: "pained" }); pp(A, JUIZ_BED, ID.JUIZ + 61, -1.4, 6.6, { arma: "scroll", giro: 0.8, expr: "stern" }); tremeLuz(A, 0.16); }, { cy: 1.5 }),
  P_(200, S("masmorra", "noite"), 0, 7, "rosto", "in", (A) => { pp(A, STUMPP_PRESO, ID.STU, 0, 7, { clip: "Idle_Talking_Loop", expr: "grin", arma: "chain" }); sombraParede(A, 0, 7, 9.4, 4.2, 1.3, 0.45); }, { cy: 1.55 }),
  P_(200, S("masmorra", "luarB"), 0, 6.5, "close", "in", (A) => { A.s(SPR.cinto, 0, 1.0, 6.9); vela(A, 0.7, 0.02, 6.2); relampago(A, [FL(7) + 1.6]); }, { at: FL(7) + 1.2, cy: 0.45, d: 2.4, fov: 34 }),
  P_(201, S("masmorra", "luarC"), 0, 7, "medio", "dir", (A) => { pp(A, STUMPP_PRESO, ID.STU, 0.4, 7, { clip: "Spell_Simple_Shoot", t: 0.5, loop: false, giro: -0.6, expr: "grin", arma: "chain" }); pp(A, JUIZ_BED, ID.JUIZ + 61, -1, 7.2, { arma: "scroll", giro: 0.8, expr: "nervous" }); }, { cy: 1.5 }),
  P_(202, S("vale", "nublado"), 0, 14, "geral", "in", (A) => { nevoeiro(A, 0.3); }, { cy: 2.2 }),
  P_(203, S("vale", "luarE"), 0, 12, "geral", "esq", (A) => { for (let i = 0; i < 5; i++) { const id = A.fig(i + 40); A.andar(soldadoGen(id), id, -6 + i * 1.2, 13 + (i % 2), -1 + i * 1.2, 11 + (i % 2), 0, { arma: "torch", expr: "nervous" }); } nevoeiro(A, 0.35); }, { cy: 1.6 }),
  P_(204, S("vale", "luarF"), 0, 11.5, "medio", "in", (A) => { for (let i = 0; i < 3; i++) { const id = A.fig(i + 40); A.b({ o: soldadoGen(id), id, x: -1.2 + i * 1.2, z: 11.5 + (i % 2) * 0.5, clip: i === 1 ? "Idle_Torch_Loop" : "Fixing_Kneeling", arma: i === 1 ? "torch" : null, giro: (i - 1) * 0.6, expr: "nervous" }); } }, { cy: 1.2 }),
  P_(205, S("vale", "noite"), 0, 11, "close", "out", (A) => { nevoeiro(A, 0.5); }, { cy: 0.6, d: 3 }),
  P_(206, S("masmorra", "luarD"), 0, 6.5, "close", "in", (A) => { const k = clamp((A.t - T(206) - 0.4) / 2); if (k < 1) A.fx(6.4, (g, c) => { g.save(); g.globalAlpha = 1 - k; drawSprite(g, c, SPR.cinto, 0, 1.0, 6.9); g.restore(); }); poeiraLuz(A, 0, 2, 6.6, 1.5, 3, 40); vela(A, 0.7, 0.02, 6.2); }, { cy: 1.05, d: 2.8, fov: 34 }),
  P_(207, S("tribunal", "luarC"), 0, 9.6, "medio", "in", (A) => { juizes(A, 3, -1.6, 1.6, 10, 170, juizGen, (i) => ({ expr: i === 1 ? "grin" : "stern" })); }, { cy: 1.6 }),
  P_(208, S("execucao", "sangue2"), 0, 16, "geral", "in", (A) => { turba(A, 16, -7, 7, 10, 14, 180); corvos(A, A.t); carimbo(A, "31 OCT 1589", T(208) + 0.5, VW * 0.72, VH * 0.22, -0.12, 76); }, { cy: 3, d: 12 }),
  P_(209, S("execucao", "luarB"), 0, 18, "medio", "sobe", (A) => { corvos(A, A.t); nevoeiro(A, 0.25); }, { cy: 5, d: 8 }),
  P_(210, S("execucao", "tempestade"), 0, 18, "close", "in", (A) => { relampago(A, [T(210) + 0.6]); }, { cy: 7.4, d: 5 }),
  P_(211, S("execucao", "luarC"), 0, 18, "geral", "out", (A) => { relampago(A, [T(211) + 0.4]); corvos(A, A.t); chuvaForte(A, 160, 0.3); }, { cy: 4, d: 12 }),
  P_(212, S("grafica", "kl1"), 0, 7.5, "medio", "in", (A) => { A.b({ o: IMPRESSOR, id: ID.IMP, x: -1.4, z: 7.6, clip: "Push_Loop", giro: 0.7, expr: "grin" }); }, { cy: 1.5, tr: "whip" }),
  P_(213, S("grafica", "kl2"), 0, 7.4, "close", "in", (A) => { A.s(SPR.panfleto, 0, 0.9, 7.3); titulo(A, "LONDON · 1590", T(213) + 0.4, 2.6, VH * 0.18, 80); }, { cy: 1.6, d: 3.4 }),
  P_(214, S("estudo", "cinza"), 0, 7, "medio", "out", (A) => { poeiraLuz(A, 0, 2.2, 7, 2, 3, 40); }, { cy: 1.5 }),
  P_(215, S("grafica", "luarA"), 0, 7.4, "medio", "dir", (A) => { A.s(SPR.panfleto, 0.8, 0.9, 7.3); vela(A, -0.6, 0.9, 7); }, { cy: 1.5 }),
  P_(216, S("masmorra", "luarE"), 0, 7, "rosto", "in", (A) => { pp(A, STUMPP_PRESO, ID.STU, 0, 7, { expr: "grin", arma: "chain" }); }, { cy: 1.55 }),
  P_(217, S("ruaTudor", "kl2"), 0, 10, "medio", "in", (A) => { A.povo(aldeaoGen, 5, -3, 3, 10, 12, 190, (i) => ({ clip: "Spell_Simple_Shoot", t: 0.5, loop: false, expr: "shout", giro: (i - 2) * 0.3 })); }, { cy: 1.6 }),
  P_(218, S("masmorra", "noite"), 0, 7, "medio", "in", (A) => { pp(A, STUMPP_PRESO, ID.STU, 0, 7, { clip: "Hit_Chest", expr: "pained", arma: "chain" }); tremeLuz(A, 0.2); }, { cy: 1.5 }),
  P_(219, S("colinaLua", "luarB"), 0, 20, "geral", "in", (A) => { nevoeiro(A, 0.35); }, { cy: 3, d: 14 }),
  P_(220, S("grafica", "kl3"), 0, 7.5, "medio", "esq", (A) => { A.b({ o: IMPRESSOR, id: ID.IMP, x: 1, z: 7.6, clip: "Walk_Carry_Loop", giro: -0.8, expr: "grin" }); }, { cy: 1.5 }),
  P_(221, S("bordeaux", "kl5"), 0, 10, "geral", "dir", (A) => { const id = A.fig(1); A.andar(IMPRESSOR, ID.IMP, -4, 10, 1, 10.5, 0, { clip: "Walk_Carry_Loop" }); pp(A, aldeaoGen(id), id, 2, 10.4, { arma: "scroll", expr: "shock", giro: -0.6 }); }, { cy: 1.8 }),
  P_(222, S("ruaTudor", "kl3"), 0, 10, "medio", "in", (A) => { A.povo(aldeaoGen, 6, -3, 3, 10, 12, 200, (i) => ({ arma: "scroll", clip: i % 2 ? "Idle_Talking_Loop" : "Idle_Loop", expr: i % 2 ? "grin" : "shock" })); }, { cy: 1.6 }),
  // ===================== 8. O MENINO QUE OS JUÍZES NÃO QUEIMARAM =====================
  P_(223, S("praca", "noite"), 0, 13, "geral", "in", (A) => { fogo(A, 0, 0.4, 13, 2, 7); brasas(A, 80, 0.9); cartela(A, "VII. THE BOY THE JUDGES", "REFUSED TO BURN", T(223) + 0.2, 3.6); }, { cy: 2.4, tr: "escuro" }),
  P_(224, S("tribunal", "kl7"), 0, 9, "medio", "in", (A) => { pp(A, ROULET, ID.ROU, 0, 8.4, { clip: "Idle_No_Loop", giro: Math.PI, expr: "dazed", arma: "chain" }); juizes(A, 2, -1, 1, 10.4, 210); titulo(A, "ANGERS · 1598", T(224) + 0.4, 2.4, VH * 0.18, 80); }, { cy: 1.5 }),
  P_(225, S("parlamento", "qw"), 0, 12, "geral", "in", (A) => { juizes(A, 5, -3.2, 3.2, 14, 220); titulo(A, "PARLEMENT OF PARIS", T(225) + 0.4, 2.4, VH * 0.18, 76); }, { cy: 2, d: 9 }),
  P_(226, S("parlamento", "qmanha"), 0, 14, "close", "in", (A) => { const id = A.fig(222); A.b({ o: juizGen(id), id, x: 0, z: 14, y: 0.46, clip: "Sitting_Talking_Loop", sentado: true, expr: "neutral" }); }, { cy: 2.3, d: 5 }),
  P_(227, S("parlamento", "qmeio"), 0, 9, "rosto", "in", (A) => { pp(A, ROULET, ID.ROU, 0, 9, { clip: "Idle_No_Loop", expr: "dazed" }); }, { cy: 1.55 }),
  P_(228, S("hospital", "nublado"), 0, 9, "medio", "dir", (A) => { deitar(A, ROULET, ID.ROU, -1.6, 9, { y: 0.55, expr: "smile" }); pp(A, FREIRA(A.fig(1)), A.fig(1), -0.4, 9.4, { giro: -1.2, expr: "smile", arma: "cup" }); }, { cy: 1.4 }),
  P_(229, S("gasconha", "verao2"), 0, 12, "geral", "in", (A) => { A.b({ o: JEAN, id: ID.JEAN, x: -0.6, z: 12, clip: "Idle_Talking_Loop", giro: 0.7, expr: "grin", arma: "staff" }); for (let i = 0; i < 2; i++) pp(A, MENINA, ID.MENINA + i * 100, 0.6 + i * 0.8, 12.2, { giro: -0.8, expr: "fear" }); for (let i = 0; i < 3; i++) A.bichos.push({ tipo: "Sheep", id: 540 + i, x: 3 + i, z: 14 + i * 0.6, giro: 0.6, clip: "Idle", t: A.t, cor: "#e8e0d4" }); titulo(A, "GASCONY · 1603", T(229) + 0.3, 2.4, VH * 0.18, 76); }, { cy: 1.4 }),
  P_(229, S("gasconha", "limpo6"), -0.6, 12, "close", "in", (A) => { A.b({ o: JEAN, id: ID.JEAN, x: -0.6, z: 12, clip: "Idle_Talking_Loop", giro: 0.4, expr: "grin", arma: "staff" }); }, { at: FL(8), cy: 1.2 }),
  P_(230, S("bordeaux", "girassol"), 0, 10, "medio", "dir", (A) => { A.andar(JEAN, ID.JEAN, -3, 10, 1, 10, 0, { expr: "fear", arma: "chain" }); for (let i = 0; i < 2; i++) { const id = A.fig(i + 50); A.andar(soldadoGen(id), id, -4.2 + i * 2.4, 10.4, -0.2 + i * 2.4, 10.4, 0, { arma: "spear" }); } titulo(A, "BORDEAUX", W(230, "bordeaux"), 2.2, VH * 0.18, 80); }, { cy: 1.5 }),
  P_(231, S("parlamento", "kl1"), 0, 10, "medio", "in", (A) => { pp(A, PROMOTOR, ID.PROM, 0, 10, { clip: "Spell_Simple_Shoot", t: 0.5, loop: false, expr: "shout" }); }, { cy: 1.5 }),
  P_(232, S("parlamento", "kl5"), 0, 11, "geral", "out", (A) => { juizes(A, 5, -3.2, 3.2, 14, 230); A.b({ o: JEAN, id: ID.JEAN, x: 0, z: 9, clip: "Idle_No_Loop", giro: Math.PI, expr: "dazed", arma: "chain" }); }, { cy: 2.2, d: 11 }),
  P_(233, S("parlamento", "kl6"), 0, 9, "rosto", "in", (A) => { pp(A, JEAN, ID.JEAN, 0, 9, { expr: "sad" }); }, { cy: 1.25 }),
  P_(235, S("parlamento", "kl7"), 0, 9, "close", "out", (A) => { pp(A, JEAN, ID.JEAN, 0, 9, { clip: "Idle_No_Loop", expr: "dazed" }); }, { cy: 1.2 }),
  P_(235, S("parlamento", "qtarde"), 0, 14, "close", "in", (A) => { A.b({ o: JUIZ, id: ID.JUIZ, x: 0, z: 14, y: 0.46, clip: "Sitting_Talking_Loop", sentado: true, expr: "sad" }); }, { at: FL(9), cy: 2.3, d: 5 }),
  P_(236, S("parlamento", "pomar"), 0, 12, "geral", "in", (A) => { juizes(A, 5, -3.2, 3.2, 14, 240, juizGen, (i) => ({ clip: i === 2 ? "Sitting_Talking_Loop" : "Sitting_Idle_Loop" })); titulo(A, "LYCANTHROPY = ILLNESS", W(236, "illusion"), 2.6, VH * 0.18, 76); }, { cy: 2, d: 9 }),
  P_(237, S("parlamento", "qmanha"), 0, 9, "rosto", "in", (A) => { pp(A, JEAN, ID.JEAN, 0, 9, { expr: "smile" }); }, { cy: 1.25 }),
  P_(238, S("celaMosteiro", "nublado"), 0, 6, "medio", "in", (A) => { A.andar(JEAN, ID.JEAN, -2, 5.6, 0, 5.8, 0, { expr: "sad" }); pp(A, fradeGen(A.fig(1)), A.fig(1), 1.2, 6, { giro: -1, expr: "smile", arma: "crucifix" }); }, { cy: 1.3 }),
  P_(239, S("celaMosteiro", "luarB"), 0, 6, "medio", "dir", (A) => { A.andar(LANCRE, ID.LAN, -2.4, 5.4, -0.8, 5.6, 0, { expr: "stern" }); titulo(A, "PIERRE DE LANCRE · 1610", W(239, "pierre"), 2.8, VH * 0.82, 60); }, { cy: 1.5 }),
  P_(240, S("celaMosteiro", "luarC"), 0, 5.8, "medio", "in", (A) => { A.b({ o: JEAN_ADULTO, id: ID.JEAN + 1, x: 0.6, z: 5.8, clip: "Crouch_Fwd_Loop", anda: true, t: A.lt * 0.5, giro: -0.8, expr: "dazed" }); pp(A, LANCRE, ID.LAN, -1.2, 5.6, { giro: 0.6, expr: "shock" }); }, { cy: 1.0 }),
  P_(241, S("celaMosteiro", "luarD"), 0.6, 5.8, "rosto", "in", (A) => { A.b({ o: JEAN_ADULTO, id: ID.JEAN + 1, x: 0.6, z: 5.8, clip: "Crouch_Idle_Loop", giro: -0.3, expr: "grin" }); tremeLuz(A, 0.1, "120,140,220"); }, { cy: 0.95 }),
  P_(242, S("celaMosteiro", "luarE"), 0, 6, "medio", "out", (A) => { A.s(SPR.catre, -2.4, 0, 6.2); luzRaios(A, 1, 3, 6.6, Math.PI / 2 + 0.4, 0.3); poeiraLuz(A, 1, 1.8, 6.4, 1.5, 3, 30); }, { cy: 1.3 }),
  P_(243, S("celaMosteiro", "luarF"), 1, 6.6, "close", "in", (A) => { luzRaios(A, 1, 3, 6.6, Math.PI / 2 + 0.4, 0.35); }, { cy: 2.6, d: 2.4 }),
  P_(244, S("medico", "kl3"), 0, 6.6, "medio", "in", (A) => { pp(A, PAULO, ID.PAU + 1, 0, 6.6, { arma: "scroll", clip: "Idle_Talking_Loop", expr: "sad" }); }, { cy: 1.5 }),
  P_(245, S("vale", "kl5"), 0, 11, "medio", "out", (A) => { const a = 1 - clamp((A.t - T(245) - 0.6) / 2); if (a > 0.05) A.lobisomem(ID.LOBO + 910, 0, 11, { clip: "idle-loop" }); nevoeiro(A, 0.5 * (1 - a) + 0.2, "200,200,210"); }, { cy: 1.6, d: 6 }),
  P_(246, S("ruaTudor", "alvorada"), 0, 10, "medio", "in", (A) => { A.b({ o: ROULET, id: ID.ROU + 1, x: 0.8, z: 10, clip: "Sitting_Idle_Loop", sentado: true, y: 0, expr: "sad" }); for (let i = 0; i < 2; i++) { const id = A.fig(i); A.andar(aldeaoGen(id), id, -4 + i, 11 + i * 0.4, 4 + i, 11 + i * 0.4, 0.3 * i); } }, { cy: 1.2 }),
  // ===================== 9. DO QUE ELES TINHAM MEDO DE VERDADE =====================
  P_(247, S("colinaLua", "luarF"), 0, 20, "geral", "in", (A) => { A.lobisomem(ID.LOBO + 911, 0, 20, { clip: "idle_sniff" }); cartela(A, "VIII. WHAT THEY WERE", "REALLY AFRAID OF", T(247) + 0.4, 3.4); }, { cy: 2.8, d: 12, tr: "escuro" }),
  P_(248, S("vilaNeve", "kl3"), 0, 14, "medio", "in", (A) => { A.lobo(ID.LOBO + 29, 0, 14, { giro: Math.PI }); }, { cy: 1, d: 5, wx: ["snow", 40, 0.4] }),
  P_(249, S("ruaTudor", "luarC"), 0, 11, "geral", "in", (A) => { nevoeiro(A, 0.35); }, { cy: 2 }),
  P_(250, S("ruaTudor", "luarE"), 0, 10, "medio", "in", (A) => { const id = A.fig(1); pp(A, aldeaoGen(id), id, 0.5, 10, { expr: "grin", giro: 0.4 }); sombraParede(A, 0.5, 10, 13, 5.4, 2.2, 0.5); }, { cy: 1.5 }),
  P_(251, S("camara", "kl6"), 0, 7.5, "medio", "dir", (A) => { const u = A.t - W(251, "woods"); if (u < 0) pp(A, BISCLAV, ID.CAV + 5, 0, 7.5, { expr: "smile" }); else A.lobisomem(ID.LOBO + 912, 0, 7.5, { clip: "idle_bare_teeth" }); if (u > 0 && u < 0.3) pulsoVermelho(A, A.t, 0.5, 0.4); }, { cy: 1.5 }),
  P_(252, S("auvergne", "luarB"), 0, 14, "geral", "esq", (A) => { A.andar(RAIMBAUD, ID.RAIM + 2, 2, 12, -3, 17, 0, { clip: "Zombie_Walk_Fwd_Loop", expr: "dazed" }); nevoeiro(A, 0.3); }, { cy: 2 }),
  P_(253, S("colinaLua", "lua"), 0, 20, "geral", "in", (A) => { A.lobo(ID.LOBO + 30, 0, 20, { uiva: 1 }); }, { cy: 2.8, d: 12 }),
  P_(254, S("vale", "luarA"), 0, 11, "medio", "esq", (A) => { A.lobisomem(ID.LOBO + 913, 0, 11, { clip: "idle-loop", giro: 0.5 }); }, { cy: 1.6, d: 6 }),
  P_(255, S("colinaLua", "luarC"), 0, 20, "drone", "voa", () => {}, { d: 24, cy: 14 }),
  P_(256, S("corteImp", "kl7"), 0.4, 14, "close", "in", (A) => { A.b({ o: GERVASIO, id: ID.GERV, x: 0.4, z: 14, clip: "PickUp_Table", expr: "smile", arma: "book" }); }, { cy: 1.5, tr: "passado" }),
  P_(257, S("florestaIrl", "luarD"), 0, 13, "geral", "in", (A) => { A.lobo(ID.LOBO, 0.4, 17, { x1: 0.2, z1: 12.4, t0: 0.2 }); fogoIrl(A); nevoeiro(A, 0.4, "70,80,120"); }, { cy: 1.2, d: 7 }),
  P_(258, S("florestaIrl", "luarE"), 0.2, 12.4, "rosto", "in", (A) => { A.lobo(ID.LOBO, 0.2, 12.4, { giro: Math.PI }); }, { cy: 0.55, d: 2.6 }),
  P_(259, S("florestaIrl", "aurora"), 0, 12, "medio", "in", (A) => { deitar(A, VELHA, ID.VELHA, 0.3, 12.05); pele(A, 0.2, 11.95, 1); A.pose({ o: PADRE, id: ID.PADRE, x: -0.9, z: 11.9, giro: 1.0, expr: "sad" }, "Fixing_Kneeling", 1.2); A.lobo(ID.LOBO, 1.6, 12.4, { giro: -1.4 }); luzRaios(A, 0, 6, 12, Math.PI / 2 + 0.2, 0.35); }, { cy: 1.1, d: 6 }),
  P_(260, S("florestaIrl", "alvorada"), 0, 13, "geral", "out", (A) => { A.lobo(ID.LOBO, 0, 12, { x1: 1, z1: 20, t0: 0.4 }); luzRaios(A, 2, 8, 16, Math.PI / 2 + 0.3, 0.4); }, { cy: 1.4, d: 8 }),
  P_(261, S("colinaLua", "noite"), 0, 20, "geral", "in", (A) => { A.lobo(ID.LOBO, 0.4, 20, { uiva: 1, giro: 0.3 }); escurece(A, clamp((A.t - T(261)) / 3) * 0.6); }, { cy: 2.4, d: 12 }),
  P_(262, S("tumulos2", "luarF"), 0, 11, "geral", "in", (A) => { for (let i = 0; i < 2; i++) { const id = A.fig(i); A.b({ o: aldeaoGen(id), id, x: -0.8 + i * 1.6, z: 11, clip: i ? "TreeChopping_Loop" : "Idle_Lantern_Loop", arma: i ? "shovel" : "lantern", giro: (i ? -1 : 1) * 0.7, expr: "fear" }); } nevoeiro(A, 0.4); }, { cy: 1.6, tr: "escuro" }),
  P_(263, S("tumulos2", "noite"), 0, 11, "medio", "in", (A) => { titulo(A, "THE CADAVER SYNOD", T(263) + 1.2, 4, VH * 0.45, 96, "ROME · 897"); relampago(A, [T(263) + 1]); }, { cy: 1.4 }),
  // ===================== THUMBNAIL (fora do vídeo) =====================
  P_(263, S("ruaTudor", "lua"), 0, 10.6, "medio", "fixo", (A) => { A.lobisomem(ID.LOBO + 999, 0.6, 10.6, { clip: "idle_bare_teeth", giro: -0.4 }); const id = A.fig(1); A.b({ o: aldeaoGen(id), id, x: -1.5, z: 10, clip: "Idle_Lantern_Loop", arma: "lantern", giro: 0.8, expr: "fear" }); nevoeiro(A, 0.3, "80,90,140"); }, { at: DUR + 4, cy: 1.6, d: 5.4, fov: 40 }),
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
  if (sh.set && ehNoite(sh.set)) { tint(g, "#3a4a80", 0.42, "multiply"); tint(g, "#141c40", 0.22, "lighten"); }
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
    const txt = "“" + fl.texto + "”", pal = txt.split(" "), lin: string[] = []; let cur = ""; for (const w0 of pal) { const tt = cur ? cur + " " + w0 : w0; if (g.measureText(tt).width > VW * 0.72 && cur) { lin.push(cur); cur = w0; } else cur = tt; } lin.push(cur);
    const w = Math.max(...lin.map((l) => g.measureText(l).width)), h = 58 * lin.length + 18, y0 = VH - 120 - h; g.fillStyle = "rgba(12,8,6,0.62)"; g.fillRect(VW / 2 - w / 2 - 34, y0, w + 68, h); g.fillStyle = "#f4e6c4"; lin.forEach((l, i) => g.fillText(l, VW / 2, y0 + 38 + i * 58)); g.restore(); }
  if (t < 0.5) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.5})`; g.fillRect(0, 0, VW, VH); }
  if (t > FIM_VOZ + 1.2 && t < DUR) { g.fillStyle = `rgba(0,0,0,${clamp((t - FIM_VOZ - 1.2) / 2.5)})`; g.fillRect(0, 0, VW, VH); }
};
/** antes de desenhar o quadro t, garante as placas do plano (e já pede as do próximo) */
export const preparar = async (t: number) => { await carregarMocap(); await carregarBichos(); let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1; await carregar(i); if (i > 0 && t - SH[i].t0! < 0.2) await carregar(i - 1); carregar(i + 1); };
(globalThis as any).VP = velPasso; (globalThis as any).DUR_CLIP = duracao;
