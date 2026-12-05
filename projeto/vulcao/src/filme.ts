// "30 dias dentro de um vulcão" — narração em português (Kokoro bm_george). Cenários 3D do vulcão (placas pré-renderizadas por plano, lava animada por máscara) + sobrevivente 2.5D com captura de movimento.
import { Cam, VW, VH, P, Act, drawAct, drawLayer, drawSprite, Sprite, Layer, glow, caption, bigText, stamp, post, tint, weather, fire, clamp, lerp, smooth, easeIn, easeOut, hash, puff, beam, smokeCol, boom, mixc, rng } from "../../medieval2d/src/engine";
import type { Outfit, FrontOpts } from "../../medieval2d/src/toon";
import { INK } from "../../medieval2d/src/toon";
import FALAS_J from "../som/falas.json";
import { dinT, soco } from "../../src/videos/dinamica";
import { extensao, CamM } from "./placa";
import { ehNoite } from "./vulcao";
import { carregarMocap, carregarBichos, desenhaBoneco, desenhaAnimais, comContorno, ehLoop, LOCO, velPasso, duracao } from "./mocap";
import type { Boneco, Arma, Animal } from "./mocap";
import PAL from "../som/palavras.json";

export const OFF = 0.5;
type Pw = { w: string; s: number; e: number };
const FR: Pw[][] = []; { let cur: Pw[] = []; for (const p of PAL as Pw[]) { cur.push(p); if (/[.?!]$/.test(p.w)) { FR.push(cur); cur = []; } } if (cur.length) FR.push(cur); }
export const F = (i: number) => FR[i][0].s + OFF;
const norm = (s: string) => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z]/g, "");
export const W = (i: number, k: string, n = 0) => { const lst = FR[i].filter((p) => norm(p.w) === k); if (!lst.length) throw new Error(`palavra "${k}" não está na frase ${i}`); return lst[Math.min(n, lst.length - 1)].s + OFF; };
export const FIMF = (i: number) => FR[i][FR[i].length - 1].e + OFF;
export const NFR = FR.length;
export const PALS = (i: number) => FR[i].map((p) => ({ w: norm(p.w), s: p.s + OFF }));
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
  /** animal 3D parado ou andando (vaca, porco, ovelha) */
  bicho(tipo: Animal["tipo"], id: number, x: number, z: number, giro: number, clip = "Idle", t?: number) { this.bichos.push({ tipo, id, x, z, giro, clip, t: t ?? this.t + hash(id) * 5 }); }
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
type Plano = { f: number; w?: string; set: string | null; x: number; z: number; e: Enq; m: Mov; k?: string; a: (A: Sc, t: number, lt: number) => void; hum?: [string, number]; wx?: ["rain" | "snow" | "ash" | "dust", number, number]; fade?: number; d?: number; cy?: number; fov?: number; zs?: number; sub?: number; hits?: number[]; ox?: number;
  mapa?: (t: number, lt: number) => EstadoMapa; faixa?: number; tr?: "corte" | "fade" | "flash" | "whip" | "passado" | "escuro"; flash?: boolean; sepia?: boolean; t0?: number; t1?: number; cam?: (u: number, lt: number) => Cam; placa?: CamM; at?: number };
const P_ = (f: number, set: string | null, x: number, z: number, e: Enq, m: Mov, a: Plano["a"], o: Partial<Plano> = {}): Plano => ({ f, set, x, z, e, m, a, ...o });
/** mapa: plano sem cenário 3D */
const M_ = (f: number, mapa: Plano["mapa"], a: Plano["a"] = () => {}, o: Partial<Plano> = {}): Plano => ({ f, set: null, x: 0, z: 10, e: "medio", m: "fixo", a, mapa, fade: 0.3, ...o });
/** id único de cenário: tipo + semente nova a cada chamada + luz */
const SEM: Record<string, number> = {}; const USADOS = new Set<string>();
const S = (tipo: string, luz: string) => { SEM[tipo] = (SEM[tipo] ?? 0) + 1; const id = `${tipo}.${SEM[tipo] * 3 + tipo.length}@${luz}`; if (USADOS.has(id)) throw new Error("cenário repetido " + id); USADOS.add(id); return id; };
const camDe = (p: Plano, t0: number, t1: number): ((u: number, lt: number) => Cam) => {
  const [d0, y0, fov0, sh0] = ENQ[p.e], d = p.d ?? d0, y = (p.cy ?? y0) + (p.sub ?? 0), fov = p.fov ?? fov0, ox = p.ox ?? 0;
  const V = (dd: number, dx = 0, dy = 0, df = 0) => [p.x + ox + dx, y + dy, p.z - dd, fov + df, sh0];
  // o movimento atravessa o plano inteiro (nunca para): travelling lateral, aproximação, afastamento, grua
  const [a, b] = p.m === "in" ? [V(d * 1.3, -0.06 * d), V(d * 0.82, 0.06 * d, -0.05, -2)] : p.m === "out" ? [V(d * 0.82, 0, 0, -2), V(d * 1.28, 0, 0.12)] : p.m === "esq" ? [V(d * 1.05, 0.3 * d), V(d * 0.92, -0.28 * d)] : p.m === "dir" ? [V(d * 1.05, -0.3 * d), V(d * 0.92, 0.28 * d)]
    : p.m === "sobe" ? [V(d, 0, -0.4), V(d * 1.08, 0, 0.8)] : p.m === "desce" ? [V(d * 1.08, 0, 0.8), V(d * 0.92, 0, -0.25)] : p.m === "voa" ? [V(d * 1.25, -0.2 * d, 0.06 * d), V(d * 0.85, 0.16 * d, -0.02 * d)] : [V(d * 1.1, -0.08 * d), V(d * 0.9, 0.08 * d, 0.1)];
  const kk = (p.k ? W(p.f, p.k) : t0 + (t1 - t0) * 0.3) - t0, fase = p.z * 1.7 + p.x;
  const c = (u: number, lt: number): Cam => { const e = 0.65 * u + 0.35 * (0.5 - 0.5 * Math.cos(Math.PI * u)), v = a.map((x, i) => x + (b[i] - x) * e);
    const pk = lt > kk ? 1 - Math.pow(1 - Math.min(1, (lt - kk) / 0.45), 3) : 0; v[2] += d * 0.07 * pk;
    v[0] += d * 0.02 * (Math.sin(lt * 0.71 + fase) + 0.5 * Math.sin(lt * 1.63 + fase * 2)); v[1] += d * 0.01 * (Math.sin(lt * 0.93 + 1.1 + fase) + 0.4 * Math.sin(lt * 2.1));
    return { x: v[0], y: v[1], z: v[2], fov: v[3], shift: v[4] }; };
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
// ---------------- efeitos do vulcão ----------------
/** pedra 2D: basalto escuro com contorno de tinta, lado de baixo aceso pela lava */
const pedra2d = (g: Ctx2, sx: number, sy: number, r: number, rot: number, seed: number, quente = 0.3) => { g.save(); g.translate(sx, sy); g.rotate(rot); g.beginPath();
  for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2, rr = r * (0.7 + hash(seed * 3.1 + i) * 0.45); i ? g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr * 0.8) : g.moveTo(Math.cos(a) * rr, Math.sin(a) * rr * 0.8); } g.closePath();
  const gr = g.createLinearGradient(0, -r, 0, r); gr.addColorStop(0, "#5e5650"); gr.addColorStop(0.55, "#2e2826"); gr.addColorStop(1, `rgb(${60 + 140 * quente | 0},${40 + 50 * quente | 0},30)`); g.fillStyle = gr; g.fill();
  g.strokeStyle = INK; g.lineWidth = Math.max(1.5, r * 0.09); g.stroke(); g.strokeStyle = "rgba(255,255,255,0.12)"; g.lineWidth = Math.max(1, r * 0.05); g.beginPath(); g.moveTo(-r * 0.4, -r * 0.45); g.lineTo(r * 0.2, -r * 0.55); g.stroke(); g.restore(); };
/** pedras caindo do alto (desabamento): batem no chão, levantam poeira e ficam como entulho */
const pedrasCaem = (A: Sc, x0: number, x1: number, z0: number, z1: number, t0: number, n = 10, y0 = 8, tam: [number, number] = [0.25, 0.8], yChao = 0, espalha = 0.8) => {
  for (let i = 0; i < n; i++) { const d = hash(i * 7.7 + t0) * espalha, k = A.t - t0 - d; if (k < 0) continue; const x = lerp(x0, x1, hash(i * 3.3 + t0)), z = lerp(z0, z1, hash(i * 5.1 + t0)), r = lerp(tam[0], tam[1], hash(i * 1.9 + t0));
    const tq = Math.sqrt(2 * (y0 - yChao) / 9.8), caiu = k > tq, y = caiu ? yChao + r * 0.6 + Math.max(0, Math.sin((k - tq) * 9) * 0.25 * Math.exp(-(k - tq) * 5)) : y0 - 4.9 * k * k + r * 0.6, rot = caiu ? tq * (2 + hash(i) * 3) : k * (2 + hash(i) * 3);
    A.fx(z - 0.01, (g, c) => { const [sx, sy, s] = P(c, x + (caiu ? 0 : 0), y, z); pedra2d(g, sx, sy, r * s, rot, i + 13, 0.25);
      if (caiu && k - tq < 1.2) { const u = (k - tq) / 1.2, [px, py, ps] = P(c, x, yChao + 0.1, z); for (let j = 0; j < 4; j++) puff(g, px + (j - 1.5) * r * ps * (0.6 + u), py - u * 0.6 * ps, (r + u * 0.9) * ps, [120, 104, 92], 0.55 * (1 - u)); } }); } };
/** bolhas de lava estourando (x0..x1, z0..z1, na altura y) */
const bolhas = (A: Sc, x0: number, x1: number, z0: number, z1: number, y: number, n = 8) => A.fx(z0 - 0.02, (g, c) => { for (let i = 0; i < n; i++) { const per = 1.6 + hash(i) * 1.8, ph = ((A.t + hash(i * 7) * per) % per) / per, ciclo = Math.floor((A.t + hash(i * 7) * per) / per);
  const x = lerp(x0, x1, hash(i * 3 + ciclo * 1.3)), z = lerp(z0, z1, hash(i * 5 + ciclo * 2.1)), [sx, sy, s] = P(c, x, y, z), R = (0.18 + hash(i + ciclo) * 0.3) * s;
  g.save(); g.globalCompositeOperation = "lighter"; if (ph < 0.75) { const k = ph / 0.75; g.fillStyle = `rgba(255,${60 + 60 * k | 0},25,${0.5 + 0.4 * k})`; g.beginPath(); g.ellipse(sx, sy, R * k, R * k * 0.55, 0, Math.PI, 0); g.fill(); glow(g, sx, sy, R * 2 * k, "rgba(255,60,20,0.8)", 0.4 * k); }
  else { const k = (ph - 0.75) / 0.25; for (let j = 0; j < 7; j++) { const a = Math.PI * (0.1 + 0.8 * hash(j + i * 9)), v = R * 3 * (0.5 + hash(j)), px = sx + Math.cos(a) * v * k * (j % 2 ? 1 : -1), py = sy - Math.sin(a) * v * k * 1.3 + 2 * R * k * k;
    g.fillStyle = `rgba(255,${100 - 50 * k | 0},30,${1 - k})`; g.beginPath(); g.arc(px, py, Math.max(1.2, R * 0.16 * (1 - k * 0.5)), 0, 7); g.fill(); } } g.restore(); } });
/** bombas de lava: bolas incandescentes em arco, com rastro de fumaça, que caem e respingam */
const bombas = (A: Sc, x: number, y: number, z: number, t0: number, n = 8, forca = 1, seed = 1) => { const k0 = A.t - t0; if (k0 < 0 || k0 > 3.2) return;
  A.fx(z - 0.15, (g, c) => { for (let i = 0; i < n; i++) { const k = k0 - hash(i + seed) * 0.25; if (k < 0) continue; const vx = (hash(i * 3 + seed) - 0.5) * 12 * forca, vy = (6 + hash(i * 5 + seed) * 8) * forca, vz = (hash(i * 7 + seed) - 0.5) * 6;
    const pos = (u: number): [number, number, number] => [x + vx * u, y + vy * u - 4.9 * u * u, z + vz * u]; const p = pos(k); if (p[1] < y - 6) continue;
    for (let j = 1; j < 9; j++) { const q = pos(Math.max(0, k - j * 0.05)), [qx, qy, qs] = P(c, ...q); puff(g, qx, qy, (0.12 + j * 0.03) * qs, [60, 48, 44], 0.35 * (1 - j / 9)); }
    const [sx, sy, s] = P(c, ...p), r = (0.07 + hash(i) * 0.08) * s; g.save(); g.fillStyle = "#e8401a"; g.beginPath(); g.arc(sx, sy, r, 0, 7); g.fill(); g.fillStyle = "#ffa070"; g.beginPath(); g.arc(sx, sy, r * 0.5, 0, 7); g.fill(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy, r * 3, "rgba(255,50,15,0.8)", 0.3); g.restore(); } }); };
/** clarão de tela (explosão) */
const clarao = (A: Sc, t0: number, a = 0.85, cor0 = "255,190,110", dur = 0.6) => A.frente((g) => { const k = (A.t - t0) / dur; if (k < 0 || k > 1) return; g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = `rgba(${cor0},${a * (1 - k) * (1 - k)})`; g.fillRect(0, 0, VW, VH); g.restore(); });
/** explosão de lava: jato de lava que sobe da superfície, bola de fogo em camadas (núcleo branco, laranja, vermelho), fumaça escura que sobe, bombas e clarão */
const explosaoLava = (A: Sc, x: number, y: number, z: number, t0: number, tam = 3, seed = 1) => { const k = A.t - t0; if (k < 0 || k > 6) return;
  A.fx(z + 0.05, (g, c) => { const [sx, sy, s] = P(c, x, y, z), R = tam * s; for (let i = 0; i < 16; i++) { const u = clamp((k - hash(i + seed) * 0.4) / 5); if (u <= 0) continue; const a = (hash(i * 3 + seed) - 0.5) * 1.2;
    puff(g, sx + Math.sin(a) * R * (0.4 + u * 1.2), sy - R * (0.8 + u * 3.2) * (0.6 + 0.4 * hash(i * 7)), R * (0.35 + u * 0.9), [36 + 20 * hash(i) | 0, 28, 26], 0.85 * Math.min(1, u * 6) * (1 - u)); } });
  A.fx(z - 0.05, (g, c) => { const [sx, sy, s] = P(c, x, y, z), R = tam * s, u = clamp(k / 2.2); g.save(); g.globalCompositeOperation = "lighter";
    // jato: gotas grandes subindo e caindo
    if (k < 2.4) for (let i = 0; i < 14; i++) { const v = 9 + hash(i * 5 + seed) * 7, kk = k - hash(i + seed) * 0.15, vx = (hash(i * 3 + seed) - 0.5) * 3; if (kk < 0) continue; const h = (v * kk - 4.9 * kk * kk) * tam / 3; if (h < -0.2) continue;
      const px = sx + vx * kk * s * tam / 3, py = sy - h * s, r = (0.06 + hash(i) * 0.08) * s * tam / 3; g.globalCompositeOperation = "source-over"; g.fillStyle = `rgb(${235 + hash(i) * 20 | 0},${50 + hash(i) * 50 | 0},${15 + hash(i * 2) * 15 | 0})`; g.beginPath(); g.arc(px, py, r, 0, 7); g.fill();
      g.fillStyle = "rgba(255,150,90,0.9)"; g.beginPath(); g.arc(px - r * 0.25, py - r * 0.25, r * 0.4, 0, 7); g.fill(); g.globalCompositeOperation = "lighter"; }
    // bola de fogo
    if (k < 1.6) { const e = easeOut(clamp(k / 0.5)), f = 1 - clamp((k - 0.3) / 1.3); for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2 + seed, d = R * 0.7 * e * (0.5 + hash(i + seed) * 0.6), px = sx + Math.cos(a) * d, py = sy - R * 0.9 * e - Math.abs(Math.sin(a)) * d * 0.7 - k * R * 0.4;
      g.globalCompositeOperation = "source-over"; puff(g, px, py, R * (0.26 + 0.2 * e), [52, 34, 28], 0.85 * f); if (i % 3 === 0) puff(g, px, py + R * 0.1, R * (0.1 + 0.08 * e), [215, 45, 14], 0.8 * f); }
      puff(g, sx, sy - R * 0.9 * e, R * 0.25 * (1 - clamp(k / 0.9)), [255, 120, 60], 0.9 * (1 - clamp(k / 0.9))); g.globalCompositeOperation = "lighter"; glow(g, sx, sy - R * 0.8, R * 1.6, "rgba(255,60,20,0.8)", 0.25 * f); }
    // brilho na lava em volta
    glow(g, sx, sy, R * 1.4, "rgba(255,60,20,0.8)", 0.25 * (1 - u)); g.restore(); });
  bombas(A, x, y + 0.5, z, t0 + 0.1, 12, tam / 2.5, seed); clarao(A, t0, 0.6, "255,170,90", 0.5); };
/** textura de rocha fotografada (Poly Haven) para objetos 2D de pedra */
const TEX_ROCHA = new Image(); TEX_ROCHA.src = "assets/ph/rock_face_01/1k/textures/rock_face_01_diff_2k.jpg"; const TEX_OK = TEX_ROCHA.decode().catch(() => {});
let PAD_ROCHA: CanvasPattern | null = null;
const padRocha = (g: Ctx2) => { if (!PAD_ROCHA && TEX_ROCHA.complete && TEX_ROCHA.naturalWidth) { const c = document.createElement("canvas"); c.width = c.height = 512; const q = c.getContext("2d")!; q.drawImage(TEX_ROCHA, 0, 0, 512, 512); q.globalCompositeOperation = "multiply"; q.fillStyle = "#6a5850"; q.fillRect(0, 0, 512, 512); PAD_ROCHA = g.createPattern(c, "repeat"); } return PAD_ROCHA; };
/** um vão de ponte natural (laje de rocha com textura) que racha no meio e cai em pedaços na lava */
const ponteVao = (A: Sc, x0: number, x1: number, z: number, y: number, esp: number, t0: number, yLava: number) => { const n = 7, k = A.t - t0;
  A.fx(z, (g, c) => { const pad = padRocha(g); for (let i = 0; i < n; i++) { const a = lerp(x0, x1, i / n), b = lerp(x0, x1, (i + 1) / n), mid = Math.abs(i - (n - 1) / 2), fica = mid >= 3, d = mid * 0.16, u = fica ? 0 : Math.max(0, k - d), dy = 4.9 * u * u, yy = y - dy;
    if (yy < yLava - 1) continue; const rot = u * (hash(i) - 0.5) * 1.4, tr = u > 0 ? (hash(i * 3) - 0.5) * u * 0.8 : 0, [ax, ay, s] = P(c, a + tr, yy, z), [bx] = P(c, b + tr, yy, z), hh = esp * s, topo = 0.18 * s;
    g.save(); g.translate((ax + bx) / 2, ay + hh / 2); g.rotate(rot); const w = (bx - ax) / 2 + 1.5, e0 = (hash(i * 5) - 0.5) * 0.08 * s, e1 = (hash(i * 5 + 1) - 0.5) * 0.08 * s;
    g.beginPath(); g.moveTo(-w, -hh / 2 + e0); g.lineTo(w, -hh / 2 + e1); g.lineTo(w * 0.92, hh / 2 * (0.7 + 0.5 * hash(i + 3))); g.quadraticCurveTo(0, hh * (0.75 + 0.3 * hash(i + 9)), -w * 0.95, hh / 2 * (0.7 + 0.5 * hash(i + 4))); g.closePath();
    g.fillStyle = pad ?? "#3a3330"; g.fill(); const gr = g.createLinearGradient(0, -hh / 2, 0, hh); gr.addColorStop(0, "rgba(255,210,170,0.10)"); gr.addColorStop(0.4, "rgba(0,0,0,0.35)"); gr.addColorStop(1, "rgba(230,90,20,0.55)"); g.fillStyle = gr; g.fill();
    g.fillStyle = "rgba(140,120,108,0.55)"; g.fillRect(-w, -hh / 2 - topo + Math.min(e0, e1), w * 2, topo); g.strokeStyle = "rgba(10,6,4,0.7)"; g.lineWidth = 1.5; g.stroke();
    if (!fica && k > -0.5 && k < 0.1) { g.strokeStyle = "rgba(14,8,6,0.95)"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(w, -hh / 2); g.lineTo(w - 6, 0); g.lineTo(w + 4, hh / 3); g.stroke(); } g.restore();
    if (u > 0 && yy < yLava + 1.2) { const [px, py, ps] = P(c, (a + b) / 2, yLava, z), q = clamp((yLava + 1.2 - yy) / 2); g.save(); g.globalCompositeOperation = "lighter"; glow(g, px, py, 2.0 * ps, "rgba(255,60,25,0.9)", 0.6 * q); g.restore(); } }
    if (k > 0 && k < 1.5) for (let j = 0; j < 16; j++) { const [px, py, ps] = P(c, lerp(x0 * 0.5, x1 * 0.5, hash(j * 3)), y - esp - 4.9 * Math.pow(Math.max(0, k - hash(j) * 0.3), 2), z - 0.05); pedra2d(g, px, py, (0.04 + hash(j * 7) * 0.09) * ps, k * 5 + j, j, 0.2); } }); };
/** batidas de câmera seguidas (tremor) de t0 a t0+dur */
const tremor = (t0: number, dur: number, passo = 0.13) => Array.from({ length: Math.max(1, Math.floor(dur / passo)) }, (_, i) => t0 + i * passo + hash(i + t0) * 0.04);
/** ondulação de calor na parte de baixo da tela */
const calor = (A: Sc, a = 1, y0 = 0.45) => A.frente((g) => { const c = g.canvas; for (let y = Math.floor(VH * y0); y < VH; y += 6) { const dx = Math.sin(y * 0.045 + A.t * 7) * 2.2 * a * ((y / VH - y0) / (1 - y0)); if (Math.abs(dx) < 0.3) continue; g.drawImage(c, 0, y, VW, 6, dx, y, VW, 6); } });
/** poeira e cascalho caindo do teto/parede */
const poeiraCai = (A: Sc, x0: number, x1: number, z: number, y0: number, t0: number, n = 6) => A.fx(z - 0.02, (g, c) => { const k = A.t - t0; if (k < 0 || k > 3) return; const fade = 1 - clamp((k - 1.8) / 1.2);
  for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(i * 2.3 + t0)); for (let j = 0; j < 14; j++) { const kk = k - j * 0.07 - hash(i + j) * 0.1; if (kk < 0) continue; const y = y0 - 4.9 * kk * kk; if (y < 0) continue; const [sx, sy, s] = P(c, x + (hash(i * 9 + j) - 0.5) * 0.25, y, z);
    g.fillStyle = `rgba(160,140,120,${0.55 * fade})`; g.fillRect(sx, sy, Math.max(1.2, 0.025 * s), Math.max(1.2, 0.025 * s)); } const [px, py, ps] = P(c, x, 0.2, z); if (k > 0.9) puff(g, px, py, 0.4 * ps * (1 + k * 0.3), [150, 130, 112], 0.25 * fade); } });
/** suor escorrendo do rosto (gota) */
const suor = (A: Sc, x: number, y: number, z: number, t0: number) => A.fx(z - 0.06, (g, c) => { const k = ((A.t - t0) % 1.8) / 1.8; if (A.t < t0) return; const [sx, sy, s] = P(c, x, y - k * 0.12, z); g.fillStyle = `rgba(190,225,255,${0.85 * (1 - k)})`; g.strokeStyle = INK; g.lineWidth = 1; g.beginPath(); g.ellipse(sx, sy, 0.012 * s, 0.02 * s, 0, 0, 7); g.fill(); g.stroke(); });
// ---------------- ações do sobrevivente: cada frase vira uma ação mostrada na tela ----------------
/** contexto de um plano: frase, tempos (absolutos), palavra-chave, onde ele está, dia, direção do movimento da câmera */
type Cx = { f: number; t0: number; t1: number; tk: number; x: number; z: number; dia: number; dir: number; set: string; seed: number; noite: boolean };
/** o sobrevivente ao longo dos dias: armadura de ferro (dia 6) e de diamante (dia 12); no fim, sujo de fuligem */
const HEROI = (dia: number): Outfit => {
  if (dia >= 26) return { ...SOBREVIVENTE, jacket: dia >= 12 ? "#2e6e76" : "#56583a", pants: "#24484e", boots: "#1a1410", skin: "#c89a78" } as Outfit;
  if (dia >= 12) return { ...SOBREVIVENTE, jacket: "#3a96a2", pants: "#2a6a72", boots: "#1e3a40", belt: "#1e4a52" } as Outfit;
  if (dia >= 6) return { ...SOBREVIVENTE, jacket: "#7a7e86", pants: "#4c4e54", boots: "#2a2a2e", belt: "#3a3a40" } as Outfit;
  return SOBREVIVENTE; };
const ZUMBI = (i: number) => O({ cara: { olho: 0.7, vao: 1.1, sob: 1.6, sobI: 3, nariz: 1, boca: 1.1, rugas: 2, cicatriz: 1, olheira: true, sardas: false, pupila: 0, morto: true } as any, skin: ["#7a9a72", "#6a8a70", "#8a9a6a"][i % 3], jacket: ["#3a3a34", "#2e3436", "#463a2e"][i % 3], pants: "#26262a", boots: "#1a1a1a", hat: "hair", hair: "#22221e" });
const ATRITO = (A: Sc, c: Cx, ex: Partial<B2>) => A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: "Idle_Loop", expr: "stern", ...ex });
/** expressão que muda na palavra-chave */
const ex2 = (A: Sc, c: Cx, a: FrontOpts["expr"], b: FrontOpts["expr"]) => (A.t >= c.tk ? b : a);
/** olhar que procura (micro-movimento da cabeça) */
const procura = (A: Sc, k = 0.6) => Math.sin(A.t * 1.3) * k * (0.6 + 0.4 * Math.sin(A.t * 0.37));
/** anda atravessando o quadro no sentido da câmera; para perto do fim */
const atravessa = (A: Sc, c: Cx, ex: Partial<B2> & { corre?: boolean; dist?: number; t?: number } = {}) => { const L = ex.dist ?? (ex.corre ? 7 : 3.2), x0 = c.x - c.dir * L * 0.55, x1 = c.x + c.dir * L * 0.45;
  A.andar(HEROI(c.dia), EU, x0, c.z + 0.3, x1, c.z, ex.t ?? c.t0 - 0.2, { expr: "stern", lookFim: c.dir * 0.4, ...ex }); };

// ---------------- objetos 2D animados ----------------
/** bloco de pedra (cubo com textura de rocha), caindo de cima até o lugar no instante t0 */
const bloco2d = (A: Sc, x: number, y: number, z: number, tam: number, t0: number, seed = 1) => A.fx(z - 0.01, (g, c) => { const k = A.t - t0; if (k < 0) return; const e = clamp(k / 0.28), yy = y + (1 - e * e) * 0.9 + (e >= 1 ? 0 : 0);
  const [ax, ay, s] = P(c, x - tam / 2, yy + tam, z), [bx, by] = P(c, x + tam / 2, yy, z), w = bx - ax, h = by - ay, tp = h * 0.22, pad = padRocha(g);
  g.save(); g.globalAlpha = clamp(k / 0.08); g.fillStyle = pad ?? "#4a4440"; g.fillRect(ax, ay, w, h); g.fillStyle = "rgba(0,0,0,0.28)"; g.fillRect(ax, ay, w, h);
  g.fillStyle = "rgba(150,140,130,0.55)"; g.beginPath(); g.moveTo(ax, ay); g.lineTo(ax + tp * 0.6, ay - tp); g.lineTo(bx + tp * 0.6, ay - tp); g.lineTo(bx, ay); g.closePath(); g.fill();
  g.fillStyle = "rgba(20,16,14,0.5)"; g.beginPath(); g.moveTo(bx, ay); g.lineTo(bx + tp * 0.6, ay - tp); g.lineTo(bx + tp * 0.6, by - tp); g.lineTo(bx, by); g.closePath(); g.fill();
  g.strokeStyle = INK; g.lineWidth = Math.max(1.5, s * 0.025); g.strokeRect(ax, ay, w, h); g.restore();
  if (k > 0.28 && k < 0.9) { const u = (k - 0.28) / 0.62; for (let i = 0; i < 6; i++) { const [px, py, ps] = P(c, x + (hash(i + seed) - 0.5) * tam * 1.6 * (0.4 + u), yy + 0.05 + u * 0.3 * hash(i * 3), z - 0.05); puff(g, px, py, ps * (0.12 + u * 0.25), [120, 110, 100], 0.35 * (1 - u)); } } });
/** faíscas e lascas de pedra no golpe da picareta */
const faiscas = (A: Sc, x: number, y: number, z: number, t0: number, cor0 = "255,200,120", n = 10) => A.fx(z - 0.04, (g, c) => { const k = A.t - t0; if (k < 0 || k > 0.5) return; const [sx, sy, s] = P(c, x, y, z); g.save(); g.globalCompositeOperation = "lighter";
  for (let i = 0; i < n; i++) { const a = -Math.PI * (0.1 + 0.8 * hash(i + t0)), v = s * (0.6 + hash(i * 3 + t0) * 1.4), px = sx + Math.cos(a) * v * k * 2, py = sy + Math.sin(a) * v * k * 2 + 4 * s * k * k; g.strokeStyle = `rgba(${cor0},${1 - k * 2})`; g.lineWidth = 2; g.beginPath(); g.moveTo(px, py); g.lineTo(px - Math.cos(a) * 6, py - Math.sin(a) * 6); g.stroke(); }
  g.restore(); for (let i = 0; i < 4; i++) { const a = -Math.PI * hash(i * 5 + t0), px = sx + Math.cos(a) * s * k * 1.2, py = sy + Math.sin(a) * s * k * 0.8 + 5 * s * k * k; pedra2d(g, px, py, s * 0.035, k * 9 + i, i, 0); } });
/** brilho do minério (ferro, carvão, diamante) na parede */
const minerio2d = (A: Sc, x: number, y: number, z: number, tipo: "ferro" | "carvao" | "diamante", n = 7, seed = 1) => A.fx(z + 0.02, (g, c) => { for (let i = 0; i < n; i++) { const [px, py, s] = P(c, x + (hash(i + seed) - 0.5) * 1.1, y + (hash(i * 3 + seed) - 0.5) * 0.9, z), r = s * (0.035 + hash(i * 7) * 0.035);
  g.fillStyle = tipo === "ferro" ? "#c8946a" : tipo === "carvao" ? "#151212" : "#6af0f8"; g.strokeStyle = INK; g.lineWidth = 1.2; g.beginPath(); g.moveTo(px, py - r); g.lineTo(px + r, py); g.lineTo(px, py + r); g.lineTo(px - r, py); g.closePath(); g.fill(); g.stroke();
  if (tipo === "diamante" && Math.sin(A.t * 4 + i * 2) > 0.6) { g.save(); g.globalCompositeOperation = "lighter"; glow(g, px, py, r * 4, "rgba(120,240,255,0.9)", 0.5); g.restore(); } } });
/** baú 2D que abre (k = 0 fechado, 1 aberto) */
const bau2d = (A: Sc, x: number, z: number, tAbre: number) => A.fx(z + 0.01, (g, c) => { const k = clamp((A.t - tAbre) / 0.4), [ax, ay, s] = P(c, x - 0.45, 0.55, z), [bx, by] = P(c, x + 0.45, 0, z);
  g.save(); g.fillStyle = "#6a4424"; g.fillRect(ax, ay, bx - ax, by - ay); g.fillStyle = "#4a2e16"; for (let i = 1; i < 4; i++) g.fillRect(ax, ay + (by - ay) * i / 4, bx - ax, 2); g.strokeStyle = INK; g.lineWidth = 2.5; g.strokeRect(ax, ay, bx - ax, by - ay);
  const th = (by - ay) * 0.35; g.translate(ax, ay); g.scale(1, 1 - 1.6 * k); g.fillStyle = "#5a3a1e"; g.fillRect(0, -th, bx - ax, th); g.strokeRect(0, -th, bx - ax, th); g.fillStyle = "#c8b070"; g.fillRect((bx - ax) / 2 - 4, -th * 0.4, 8, th * 0.6); g.restore();
  if (k > 0.5) { g.save(); g.globalCompositeOperation = "lighter"; glow(g, (ax + bx) / 2, ay, s * 0.4, "rgba(255,210,120,0.7)", 0.3 * k); g.restore(); } });
/** rachadura no chão que corre e brilha de lava */
const rachadura = (A: Sc, x0: number, x1: number, z: number, t0: number, seed = 1, dur = 1.2) => A.fx(z + 0.3, (g, c) => { const k = clamp((A.t - t0) / dur); if (k <= 0) return; const n = 14, pts: [number, number][] = [];
  for (let i = 0; i <= n * k; i++) { const u = i / n, [px, py] = P(c, lerp(x0, x1, u), 0.01, z + Math.sin(u * 9 + seed) * 0.6 + (hash(i + seed) - 0.5) * 0.5); pts.push([px, py]); }
  if (pts.length < 2) return; g.save(); g.lineCap = "round"; g.lineJoin = "round"; g.globalCompositeOperation = "lighter"; g.strokeStyle = "rgba(255,70,20,0.5)"; g.lineWidth = 16; g.beginPath(); pts.forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b))); g.stroke();
  g.globalCompositeOperation = "source-over"; g.strokeStyle = "#140806"; g.lineWidth = 6; g.stroke(); g.strokeStyle = `rgba(255,${90 + 40 * Math.sin(A.t * 5)},30,0.95)`; g.lineWidth = 2.5; g.stroke(); g.restore(); });
/** frente de lava avançando na direção da câmera (de zA até zB entre t0 e t0+dur) */
const lavaAvanca = (A: Sc, x0: number, x1: number, zA: number, zB: number, t0: number, dur = 5, y = 0.02) => A.fx(zA + 0.5, (g, c) => { const k = clamp((A.t - t0) / dur), zf = lerp(zA, zB, k); if (k <= 0) return;
  const pts: [number, number][] = []; for (let i = 0; i <= 24; i++) { const u = i / 24, xx = lerp(x0, x1, u), zz = zf + Math.sin(u * 11 + A.t * 0.8) * 0.35 + Math.sin(u * 5.3) * 0.5; pts.push(P(c, xx, y, zz).slice(0, 2) as [number, number]); }
  const [, yfundo] = P(c, 0, y, zA); g.save(); g.beginPath(); g.moveTo(pts[0][0], yfundo); pts.forEach(([a, b]) => g.lineTo(a, b)); g.lineTo(pts[pts.length - 1][0], yfundo); g.closePath();
  const gr = g.createLinearGradient(0, yfundo, 0, pts[12][1]); gr.addColorStop(0, "#5a0e06"); gr.addColorStop(0.7, "#c82a0c"); gr.addColorStop(1, "#ff6a1a"); g.fillStyle = gr; g.fill(); g.clip();
  g.globalCompositeOperation = "lighter"; const pl = padraoLava(); g.globalAlpha = 0.55; for (let yy = yfundo - 600; yy < pts[12][1] + 50; yy += 256) for (let xx = -256 + ((A.t * 30) % 256); xx < VW; xx += 256) g.drawImage(pl, xx, yy, 256, 256); g.restore();
  g.save(); g.strokeStyle = "rgba(255,200,90,0.9)"; g.lineWidth = 3; g.beginPath(); pts.forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b))); g.stroke(); g.globalCompositeOperation = "lighter"; for (const [a, b] of pts.filter((_, i) => i % 4 === 0)) glow(g, a, b, 60, "rgba(255,80,20,0.8)", 0.25); g.restore(); });
/** fumaça tomando o ambiente (camada da frente) */
const fumacaDensa = (A: Sc, t0: number, a = 0.55) => A.frente((g) => { const k = clamp((A.t - t0) / 2.5); if (k <= 0) return; for (let i = 0; i < 9; i++) { const x = ((hash(i) * VW + A.t * (20 + 30 * hash(i * 3))) % (VW + 600)) - 300, y = VH * (0.25 + 0.6 * hash(i * 7)); puff(g, x, y, 260 + 200 * hash(i * 5), [46, 38, 36], a * k * 0.6); } });
/** monstros (zumbis das cavernas) vindo na direção dele */
const monstros = (A: Sc, n: number, xs: number, zs: number, xAlvo: number, zAlvo: number, t0: number, seed: number) => { for (let i = 0; i < n; i++) { const id = A.fig(seed + i), u = A.t - t0 - i * 0.35, v = 1.1, L = Math.hypot(xAlvo - xs, zAlvo - zs) - 1.1 - i * 0.6, d = clamp(u * v, 0, Math.max(0, L)),
  ang = Math.atan2(xAlvo - xs, -(zAlvo - zs)), x = xs + Math.sin(ang) * d + (i - (n - 1) / 2) * 0.9, z = zs - Math.cos(ang) * d + i * 0.4;
  if (d < L && u > 0) A.b({ o: ZUMBI(i + seed), id, x, z, clip: "Zombie_Walk_Fwd_Loop", t: u + hash(id) * 3, loop: true, anda: true, giro: ang, expr: "shout" }); else A.b({ o: ZUMBI(i + seed), id, x, z, clip: u > 0 ? "Zombie_Scratch" : "Zombie_Idle_Loop", giro: ang, expr: "shout" }); }
  A.fx(zs, (g, c) => { for (let i = 0; i < n; i++) { const [px, py, s] = P(c, xs + (i - (n - 1) / 2) * 0.9, 1.62, zs + i * 0.4); if (A.t < t0) { g.save(); g.globalCompositeOperation = "lighter"; glow(g, px - s * 0.05, py, s * 0.05, "rgba(255,60,30,1)", 0.9); glow(g, px + s * 0.05, py, s * 0.05, "rgba(255,60,30,1)", 0.9); g.restore(); } } }); };
/** ziguezague de "zzz" e lua: dormir */
const zzz = (A: Sc, x: number, y: number, z: number) => A.fx(z - 0.1, (g, c) => { const [sx, sy, s] = P(c, x, y, z); g.save(); g.font = `bold ${Math.round(s * 0.18)}px "DejaVu Serif", serif`; g.fillStyle = "rgba(240,230,210,0.8)"; g.strokeStyle = INK; g.lineWidth = 3;
  for (let i = 0; i < 3; i++) { const k = ((A.t * 0.5 + i / 3) % 1); g.globalAlpha = Math.sin(Math.PI * k); g.strokeText("z", sx + k * s * 0.5 + i * 6, sy - k * s * 0.6); g.fillText("z", sx + k * s * 0.5 + i * 6, sy - k * s * 0.6); } g.restore(); });
/** fogueira/fornalha acesa no chão */
const fogueira = (A: Sc, x: number, z: number, tam = 0.5) => { fogo(A, x, 0.05, z, tam, 3); A.fx(z + 0.02, (g, c) => { const [sx, sy, s] = P(c, x, 0, z); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy - s * 0.2, s * 1.6, "rgba(255,120,40,0.8)", 0.35 + 0.08 * Math.sin(A.t * 9)); g.restore(); }); };

// ---------------- o catálogo de ações (uma por frase) ----------------
const ACOES: Record<string, (A: Sc, c: Cx) => void> = {
  // "Dia N." — contador grande e o lugar do dia, ele parado olhando ao redor
  dia: (A, c) => { contador(A, c.dia, c.t0 + 0.1, Math.min(2.8, c.t1 - c.t0 + 1.2), VW * 0.5, VH * 0.4, c.dia >= 25 ? "#ff5a2a" : c.dia >= 15 ? "#f08a3a" : "#e8a23a"); ATRITO(A, c, { giro: Math.PI * 0.85 + procura(A, 0.4), look: procura(A, 0.6), expr: c.dia >= 25 ? "nervous" : "stern" }); brasas(A, 40, 0.6); },
  anda: (A, c) => { atravessa(A, c, { arma: c.set.match(/caverna|minas|tunel|camara/) ? "torch" : null }); brasas(A, 30, 0.5); },
  explora: (A, c) => { atravessa(A, c, { arma: "torch", look: procura(A, 0.7), expr: "nervous" }); A.fx(c.z, (g, cc) => { const [sx, sy, s] = P(cc, c.x, 1.6, c.z); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy, s * 2.2, "rgba(255,170,80,0.7)", 0.25 + 0.05 * Math.sin(A.t * 13)); g.restore(); }); },
  corre: (A, c) => { atravessa(A, c, { clip: "Sprint_Loop", corre: true, dist: 9, expr: "fear" }); pedrasCaem(A, c.x - 4, c.x + 4, c.z + 1, c.z + 5, c.tk, 6, 8, [0.2, 0.6], 0, 1.2); },
  minera: (A, c) => { const lado = c.dir, D = duracao("TreeChopping_Loop"), u = A.t - c.t0; A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: "TreeChopping_Loop", t: u, loop: true, giro: lado * Math.PI / 2, arma: "pickaxe", expr: "stern" });
    const tipo = c.set === "minas" ? "diamante" : c.dia >= 5 && hash(c.seed) > 0.4 ? "ferro" : "carvao"; minerio2d(A, c.x + lado * 1.05, 1.2, c.z + 0.2, tipo, 8, c.seed);
    for (let k = 0; k < 12; k++) { const th = c.t0 + D * (k + 0.55); if (th > c.t1 + 2) break; faiscas(A, c.x + lado * 0.95, 1.1, c.z, th, tipo === "diamante" ? "140,240,255" : "255,200,120"); } },
  corta: (A, c) => { const D = duracao("TreeChopping_Loop"); A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: "TreeChopping_Loop", t: A.t - c.t0, loop: true, giro: c.dir * Math.PI / 2, arma: "axe", expr: "stern" });
    for (let k = 0; k < 10; k++) { const th = c.t0 + D * (k + 0.55); A.fx(c.z - 0.05, (g, cc) => { const q = A.t - th; if (q < 0 || q > 0.6) return; for (let i = 0; i < 5; i++) { const [px, py, s] = P(cc, c.x + c.dir * (0.9 + q * hash(i) * 1.2), 1.0 + q * 1.5 * hash(i * 3) - 3 * q * q, c.z - 0.05); g.fillStyle = "#c89a60"; g.fillRect(px, py, s * 0.05, s * 0.025); } }); } },
  constroi: (A, c) => { const lado = c.dir; A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: lado * 0.9, expr: "stern", arma: "hammer" }, [["PickUp_Table", 1.0], ["Fixing_Kneeling", 2.2], ["Interact", 1.0], ["Fixing_Kneeling", 6]], A.em(c.t0));
    const n = Math.min(9, Math.max(3, Math.round((c.t1 - c.t0) / 0.5))); for (let i = 0; i < n; i++) bloco2d(A, c.x + lado * (1.0 + (i % 3) * 0.62), (Math.floor(i / 3)) * 0.62, c.z + 0.6, 0.6, c.t0 + 0.6 + i * ((c.t1 - c.t0) / n), c.seed + i); },
  coloca: (A, c) => { const n = 7, dt = Math.max(0.35, (c.t1 - c.t0 - 0.6) / n); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 2.4, z: c.z, giro: c.dir * Math.PI / 2, expr: "nervous" }, [["Interact", 1.1], ["Crouch_Idle_Loop", 2], ["Interact", 1.1], ["Crouch_Idle_Loop", 8]], A.em(c.t0));
    for (let i = 0; i < n; i++) bloco2d(A, c.x - c.dir * 1.6 + c.dir * i * 0.7, -0.7, c.z, 0.7, c.t0 + 0.4 + i * dt, c.seed + i); },
  planta: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z - 0.6, giro: Math.PI * 0.85, expr: "relief" }, [["Farm_PlantSeed", duracao("Farm_PlantSeed")], ["Farm_Watering", duracao("Farm_Watering")], ["Farm_PlantSeed", duracao("Farm_PlantSeed")], ["Farm_Harvest", 9]], A.em(c.t0)); },
  rega: (A, c) => { A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z - 0.5, clip: "Farm_Watering", t: (A.t - c.t0) % duracao("Farm_Watering"), loop: false, giro: Math.PI * 0.8, expr: "neutral" });
    A.fx(c.z - 0.2, (g, cc) => { for (let i = 0; i < 12; i++) { const k = ((A.t * 1.6 + i / 12) % 1), [px, py, s] = P(cc, c.x + c.dir * (0.5 + k * 0.3), 0.9 - k * 0.85, c.z + 0.1); g.fillStyle = "rgba(140,200,255,0.8)"; g.fillRect(px, py, 2, s * 0.04); } }); },
  come: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.3, expr: "relief" }, [["Sitting_Enter", duracao("Sitting_Enter")], ["Consume", duracao("Consume")], ["Sitting_Idle_Loop", 9]], A.em(c.t0)); fogueira(A, c.x + c.dir * 1.2, c.z - 0.4, 0.45); },
  bau: (A, c) => { const xb = c.x + c.dir * 0.9; bau2d(A, xb, c.z + 0.5, c.t0 + 0.9); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: Math.PI * 0.75 * c.dir, expr: "stern" }, [["Idle_Loop", 0.4], ["Chest_Open", duracao("Chest_Open")], ["PickUp_Table", 1.3], ["Idle_Loop", 9]], A.em(c.t0)); },
  fabrica: (A, c) => { fogueira(A, c.x + c.dir * 1.3, c.z + 0.6, 0.5); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 1.2, expr: "stern", arma: "hammer" }, [["Sword_Regular_A", duracao("Sword_Regular_A")], ["Sword_Regular_B", duracao("Sword_Regular_B")], ["Sword_Regular_A", duracao("Sword_Regular_A")], ["Idle_Loop", 9]], A.em(c.t0));
    for (let k = 0; k < 6; k++) faiscas(A, c.x + c.dir * 0.8, 0.95, c.z, c.t0 + 0.45 + k * 0.75, "255,220,140", 8); },
  carrega: (A, c) => { atravessa(A, c, { clip: "Walk_Carry_Loop", dist: 4, expr: "pained" }); },
  dorme: (A, c) => { A.pose({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.6, expr: "dazed" } as any, "LayToIdle", 0.05); zzz(A, c.x + 0.3, 0.7, c.z); fogueira(A, c.x + 1.4, c.z - 0.3, 0.35); },
  acorda: (A, c) => { const u = A.t - c.t0 - 0.3, D = duracao("LayToIdle"); if (u < D) A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.4, clip: "LayToIdle", t: clamp(u, 0, D - 0.001), loop: false, expr: "dazed" }); else ATRITO(A, c, { giro: 0.3, look: procura(A), expr: "nervous" }); },
  pensa: (A, c) => { ATRITO(A, c, { clip: "Idle_FoldArms_Loop", giro: -0.25 * c.dir + 0.1 * Math.sin(A.t * 0.7), look: procura(A, 0.5), expr: ex2(A, c, "stern", "sad") }); brasas(A, 20, 0.4); },
  olha: (A, c) => { ATRITO(A, c, { giro: Math.PI * 0.9 + procura(A, 0.3), look: procura(A, 0.8), expr: ex2(A, c, "stern", "nervous") }); calor(A, 0.8, 0.4); brasas(A, 30, 0.6); },
  vitoria: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.2, expr: "grin" }, [["Idle_Loop", 0.3], ["Yes", duracao("Yes")], ["Idle_Loop", 9]], A.em(c.tk - 0.3)); minerio2d(A, c.x + 0.35, 1.15, c.z - 0.2, c.dia >= 10 ? "diamante" : "ferro", 3, c.seed); },
  cansado: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.35, expr: "sad" }, [["Sitting_Enter", duracao("Sitting_Enter")], ["Sitting_Idle_Loop", 12]], A.em(c.t0)); suor(A, c.x + 0.15, 1.05, c.z - 0.1, c.t0 + 1); },
  susto: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: Math.PI * 0.85, expr: ex2(A, c, "stern", "shock") }, [["Idle_Loop", A.em(c.tk) + 0.05 - A.em(c.t0)], ["Hit_Chest", 0.8], ["Idle_Loop", 9]], A.em(c.t0)); clarao(A, c.tk, 0.25, "255,150,80", 0.4); },
  tremor: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.4 * c.dir, look: -0.5, expr: ex2(A, c, "nervous", "fear") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) - A.em(c.t0))], ["Hit_Head", 0.8], ["Crouch_Idle_Loop", 9]], A.em(c.t0));
    poeiraCai(A, c.x - 3, c.x + 3, c.z + 1.2, 6, c.tk - 0.1, 7); pedrasCaem(A, c.x - 3, c.x + 3, c.z + 1, c.z + 4, c.tk + 0.1, 6, 7, [0.1, 0.35]); },
  desaba: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 1.2, z: c.z - 0.5, giro: Math.PI * 0.8, expr: ex2(A, c, "nervous", "shock") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) + 0.1 - A.em(c.t0))], ["Hit_Chest", 0.6], ["Crouch_Idle_Loop", 9]], A.em(c.t0));
    pedrasCaem(A, c.x + c.dir * 0.8 - 1.5, c.x + c.dir * 0.8 + 1.5, c.z + 1.5, c.z + 2.5, c.tk - 0.45, 12, 8, [0.25, 0.8], 0, 0.6); desaba(A, c.x + c.dir * 0.8, 0, c.z + 2.2, c.tk + 0.05, 1.5); clarao(A, c.tk, 0.35, "200,170,140", 0.3); },
  racha: (A, c) => { rachadura(A, c.x - 6 * c.dir, c.x + 5 * c.dir, c.z + 1.6, c.tk - 0.3, c.seed); ATRITO(A, c, { x: c.x - c.dir * 0.8, giro: Math.PI * 0.9, look: 0.6, expr: ex2(A, c, "stern", "fear") }); fumaca(A, c.x + 2, 0, c.z + 3, 0.5, c.seed, [70, 60, 56]); },
  lava: (A, c) => { lavaAvanca(A, c.x - 9, c.x + 9, c.z + 9, c.z + 2.2, c.t0 - 0.5, (c.t1 - c.t0) + 1.5); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.6, z: c.z - 0.3, giro: Math.PI * 0.9, expr: ex2(A, c, "nervous", "fear") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) - A.em(c.t0))], ["Hit_Chest", 0.6], ["Crouch_Idle_Loop", 9]], A.em(c.t0)); calor(A, 1.3, 0.35); brasas(A, 70, 0.8); },
  explosao: (A, c) => { explosaoLava(A, c.x + c.dir * 3.5, 0, c.z + 7, c.tk, 2.6, c.seed); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.8, z: c.z, giro: -c.dir * 0.6, expr: ex2(A, c, "nervous", "shock") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) + 0.08 - A.em(c.t0))], ["Hit_Chest", 0.7], ["Crouch_Idle_Loop", 9]], A.em(c.t0)); brasas(A, 90, 0.9); },
  lancado: (A, c) => { explosaoLava(A, c.x + c.dir * 2.4, 0, c.z + 4, c.tk - 0.2, 2.4, c.seed); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.2, z: c.z, giro: c.dir * Math.PI / 2, expr: ex2(A, c, "nervous", "pained") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) - A.em(c.t0))], ["Hit_Knockback", duracao("Hit_Knockback")], ["LayToIdle", 9]], A.em(c.t0)); pulsoVermelho(A, c.tk + 0.2, 1.4, 0.5); },
  luta: (A, c) => { monstros(A, 3, c.x + c.dir * 5, c.z + 4, c.x, c.z, c.t0 - 1.5, c.seed); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 1.1, arma: "sword", expr: "shout" }, [["Sword_Regular_A", duracao("Sword_Regular_A")], ["Sword_Regular_B", duracao("Sword_Regular_B")], ["Sword_Block", duracao("Sword_Block")], ["Sword_Regular_C", duracao("Sword_Regular_C")], ["Sword_Idle", 9]], A.em(c.t0)); },
  monstros: (A, c) => { monstros(A, 4, c.x + c.dir * 6, c.z + 6, c.x, c.z, c.tk, c.seed); ATRITO(A, c, { giro: c.dir * 1.2, arma: c.dia >= 6 ? "sword" : "pickaxe", clip: "Sword_Idle", expr: ex2(A, c, "nervous", "fear") }); },
  foge: (A, c) => { atravessa(A, { ...c, dir: -c.dir }, { clip: "Sprint_Loop", corre: true, dist: 10, expr: "fear" }); monstros(A, 3, c.x + c.dir * 4, c.z + 1, c.x - c.dir * 6, c.z, c.t0 - 0.2, c.seed); },
  escala: (A, c) => { const D = duracao("ClimbUp_1m_RM"), u = A.t - c.t0, n = Math.floor(u / (D + 0.3)), y = Math.min(4, n) * 1.0; for (let i = 0; i < 5; i++) bloco2d(A, c.x + 0.6, i * 1.0 - 1, c.z + 0.6, 1.0, c.t0 - 2 + i * 0.01, c.seed + i);
    A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, y, clip: "ClimbUp_1m_RM", t: clamp(u - n * (D + 0.3), 0, D - 0.001), loop: false, giro: Math.PI, expr: "pained" } as any); },
  ponteCai: (A, c) => { ponteVao(A, -7.2, 7.2, c.z + 0.2, 0, 1.3, c.tk, -8.2); ATRITO(A, c, { x: 5.0, giro: -Math.PI / 2 - 0.3, expr: ex2(A, c, "fear", "shock") }); bombas(A, 0, -8, c.z, c.tk + 1.0, 10, 0.6, c.seed); },
  atravessa: (A, c) => { const L = 8, u = A.t - c.t0, v = velPasso("Crouch_Fwd_Loop"), x = -L / 2 + Math.min(L, u * v); A.b({ o: HEROI(c.dia), id: EU, x, z: c.z, y: 0, clip: "Crouch_Fwd_Loop", t: u, loop: true, anda: true, giro: Math.PI / 2, expr: "nervous" }); ponteVao(A, -7.2, 7.2, c.z + 0.2, 0, 1.3, 1e9, -8.2); },
  animais: (A, c) => { for (let i = 0; i < 4; i++) A.bicho(i % 2 ? "Pig" : "Cow", A.fig(c.seed + i), c.x + c.dir * (2 + i * 1.6), c.z + 2 + (i % 2) * 1.5, -c.dir * 1.2 + hash(i) * 1.5); atravessa(A, c, { dist: 2.4, expr: "relief" }); },
  diamante: (A, c) => { minerio2d(A, c.x + c.dir * 1.0, 1.25, c.z + 0.2, "diamante", 10, c.seed); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * Math.PI / 2, expr: ex2(A, c, "stern", "grin"), arma: "pickaxe" }, [["TreeChopping_Loop", Math.max(0.3, A.em(c.tk) - A.em(c.t0))], ["Yes", duracao("Yes")], ["Idle_Loop", 9]], A.em(c.t0));
    A.fx(c.z - 0.1, (g, cc) => { const k = A.t - c.tk; if (k < 0) return; const [sx, sy, s] = P(cc, c.x + c.dir * 0.3, 1.9 + Math.min(0.2, k * 0.3), c.z - 0.1); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy, s * 0.4, "rgba(120,240,255,0.9)", 0.7); g.restore(); g.fillStyle = "#7af4ff"; g.strokeStyle = INK; g.lineWidth = 2; g.beginPath(); g.moveTo(sx, sy - s * 0.08); g.lineTo(sx + s * 0.06, sy); g.lineTo(sx, sy + s * 0.08); g.lineTo(sx - s * 0.06, sy); g.closePath(); g.fill(); g.stroke(); }); },
  // a erupção (dia 30)
  erupcao: (A, c) => { for (let i = 0; i < 3; i++) explosaoLava(A, c.x + (i - 1) * 7, -2, c.z + 18 + i * 6, c.tk + i * 0.45, 4, c.seed + i); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 1.5, z: c.z, giro: Math.PI * 0.9, expr: "shock" }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) - A.em(c.t0))], ["Hit_Chest", 0.7], ["Crouch_Idle_Loop", 9]], A.em(c.t0));
    pedrasCaem(A, c.x - 6, c.x + 6, c.z + 2, c.z + 10, c.tk + 0.4, 14, 12, [0.3, 1.0], 0, 1.5); fumacaDensa(A, c.tk, 0.5); brasas(A, 110, 1); },
  quebra: (A, c) => { for (let i = 0; i < 4; i++) bloco2d(A, c.x + c.dir * 1.1, i * 0.62, c.z + 0.3, 0.62, -1e9, c.seed + i); ACOES.minera(A, c); fumacaDensa(A, c.t0, 0.35); },
  fumaca: (A, c) => { ACOES.olha(A, c); fumacaDensa(A, c.t0 + 0.3, 0.6); },
  vista: (A, c) => { ATRITO(A, c, { giro: Math.PI, look: procura(A, 0.4), expr: ex2(A, c, "stern", "sad") }); brasas(A, 50, 0.6); calor(A, 1, 0.45); },
};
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
// gerado por gerar_planos.py — um plano por frase (dois nas longas), do dia 1 ao dia 30
const GERADOS: Plano[] = [
  // E o meu primeiro problema era simples: eu estava preso dentro de um vulcão,
  Q(6, "fundo", "brasa", "geral", "dir", "anda", 0.2, 8.4, {"dia": 1, "ox": 1.8, "ate": "sem"}),
  // sem abrigo, sem comida e cercado por lava.
  Q(6, "fundo", "brasa2", "medio", "dir", "anda", 0.2, 8.4, {"dia": 1, "ox": 0.95, "w": "sem"}),
  // A primeira coisa que fiz foi procurar madeira e pedra.
  Q(7, "bosque", "poente", "medio", "dir", "corta", 0, 9.0, {"dia": 1, "ox": 0.95}),
  // Eu precisava fabricar ferramentas antes que a temperatura e os perigos daquele lugar acabassem comigo.
  Q(8, "bosque", "belfast", "medio", "esq", "fabrica", 0, 9.0, {"dia": 1, "ox": -0.95}),
  // Encontrei algumas árvores crescendo em uma pequena área de terra entre as rochas.
  Q(9, "bosque", "crepusculo", "geral", "esq", "corta", 0, 9.0, {"dia": 1, "ox": -1.8}),
  // Parecia pouco, mas era o suficiente para começar.
  Q(10, "bosque", "cinza", "rosto", "in", "pensa", 0, 9.0, {"dia": 1, "ox": -0.5}),
  // Consegui fazer minhas primeiras ferramentas e encontrei uma pequena abertura na parede do vulcão.
  Q(11, "abrigo", "fumaca", "geral", "in", "olha", 1.2, 11.4, {"dia": 1, "ox": 1.8}),
  // Decidi transformar aquele buraco no meu primeiro abrigo.
  Q(12, "abrigo", "rocha", "close", "in", "pensa", 1.2, 11.4, {"dia": 1, "ox": -0.6}),
  // Não era bonito.
  Q(13, "dentro1", "tumulos", "medio", "out", "pensa", 0, 9.2, {"dia": 1, "ox": 0.95}),
  // Não era confortável.
  Q(14, "dentro1", "estrada", "rosto", "out", "pensa", 0, 9.2, {"dia": 1, "ox": -0.5}),
  // Mas, pelo menos, tinha paredes entre mim e a lava.
  Q(15, "dentro1", "kl2", "medio", "in", "olha", 0, 9.2, {"dia": 1, "ox": 0.95}),
  // E eu ainda nem sabia o que estava vivendo ali dentro.
  Q(16, "dentro1", "kl6", "close", "esq", "pensa", 0, 9.2, {"dia": 1, "ox": -0.6}),
  // Dia dois.
  Q(17, "base1", "madrugada", "alto", "dir", "dia", 0.5, 10, {"dia": 2, "ox": 2.4, "tr": "escuro"}),
  // Acordei com um barulho estranho.
  Q(18, "dentro1", "nublado", "medio", "dir", "acorda", 0, 9.2, {"dia": 2, "ox": 0.95}),
  // Parecia que alguma coisa estava se quebrando do outro lado da parede.
  Q(19, "dentro1", "brasa", "medio", "esq", "pensa", 0, 9.2, {"dia": 2, "ox": -0.95}),
  // Quando saí do abrigo, percebi que uma pequena parte do terreno havia desabado durante a noite.
  Q(20, "base1", "noite", "geral", "voa", "desaba", 0.5, 10, {"dia": 2, "ox": -1.8, "k": "desabado"}),
  // A lava estava muito mais próxima do que antes.
  Q(21, "base1", "brasa2", "geral", "out", "lava", 0.5, 10, {"dia": 2, "ox": 1.8, "k": "lava"}),
  // Eu precisava de recursos para construir uma proteção melhor.
  Q(22, "base1", "poente", "rosto", "in", "pensa", 0.5, 10, {"dia": 2, "ox": -0.5}),
  // Passei o dia minerando pedra e procurando ferro.
  Q(23, "caverna", "belfast", "medio", "out", "minera", 0, 8, {"dia": 2, "ox": 0.95}),
  // Depois de muito procurar, finalmente encontrei algumas unidades do minério.
  Q(24, "caverna", "crepusculo", "geral", "dir", "minera", 0, 8, {"dia": 2, "ox": 1.8}),
  // Era uma pequena vitória,
  Q(25, "caverna", "cinza", "medio", "in", "vitoria", 0, 8, {"dia": 2, "ox": 0.95, "ate": "mas", "k": "vitoria"}),
  // mas naquele lugar qualquer recurso poderia fazer a diferença entre continuar vivo ou virar churrasco.
  Q(25, "caverna", "fumaca", "close", "dir", "vitoria", 0, 8, {"dia": 2, "ox": 0.6, "w": "mas", "k": "vivo"}),
  // Antes de anoitecer, construí uma barreira de pedra na entrada do abrigo.
  Q(26, "base1", "noite", "geral", "esq", "constroi", 0.5, 10, {"dia": 2, "ox": -1.8}),
  // Pela primeira vez, comecei a sentir que talvez fosse possível sobreviver ali.
  Q(27, "base1", "rocha", "alto", "esq", "anda", 0.5, 10, {"dia": 2, "ox": -2.4}),
  // Dia três.
  Q(28, "borda", "tumulos", "alto", "desce", "dia", 0.4, 9, {"dia": 3, "ox": 2.4, "tr": "escuro"}),
  // Eu precisava de comida.
  Q(29, "dentro1", "estrada", "close", "in", "pensa", 0, 9.2, {"dia": 3, "ox": -0.6}),
  // Até aquele momento, estava vivendo com o pouco que havia encontrado, e isso não duraria muito.
  Q(30, "dentro1", "kl2", "medio", "dir", "come", 0, 9.2, {"dia": 3, "ox": 0.95}),
  // Decidi explorar uma região mais baixa do vulcão, onde havia pequenas áreas de terra e alguns animais.
  Q(31, "borda", "kl6", "geral", "esq", "explora", 0.4, 9, {"dia": 3, "ox": -1.8}),
  // O problema era que o caminho até lá passava por uma ponte natural de pedra, suspensa sobre um rio de lava.
  Q(32, "ponte", "madrugada", "alto", "dir", "atravessa", 5.0, 16.3, {"dia": 3, "ox": 0, "d": 22, "cy": 3}),
  // Atravessei com muito cuidado.
  Q(33, "ponte", "nublado", "alto", "esq", "atravessa", 5.0, 16.3, {"dia": 3, "ox": 0, "d": 22, "cy": 3}),
  // Encontrei alguns animais e consegui comida suficiente para não morrer de fome nos próximos dias.
  Q(34, "bosque", "brasa", "geral", "dir", "animais", 0, 9.0, {"dia": 3, "ox": 1.8}),
  // Mas, quando estava voltando, ouvi um estrondo.
  Q(35, "bosque", "brasa2", "geral", "out", "tremor", 0, 9.0, {"dia": 3, "ox": -1.8, "k": "estrondo"}),
  // Olhei para trás e vi uma parte da ponte desmoronar.
  Q(36, "ponte", "poente", "alto", "desce", "ponteCai", 5.0, 16.3, {"dia": 3, "ox": -5.0, "k": "desmoronar", "d": 22, "cy": 3}),
  // Eu tinha acabado de perder o caminho mais fácil para chegar até aquela região.
  Q(37, "borda", "belfast", "geral", "dir", "anda", 0.4, 9, {"dia": 3, "ox": 1.8}),
  // E agora precisava encontrar outra rota.
  Q(38, "borda", "crepusculo", "medio", "esq", "pensa", 0.4, 9, {"dia": 3, "ox": -0.95}),
  // Dia quatro.
  Q(39, "ponte", "cinza", "alto", "dir", "dia", 5.0, 16.3, {"dia": 4, "ox": -5.0, "tr": "escuro", "d": 22, "cy": 3}),
  // Passei boa parte do dia tentando construir uma nova passagem.
  Q(40, "ponte", "fumaca", "alto", "esq", "constroi", 5.0, 16.3, {"dia": 4, "ox": -5.0, "d": 22, "cy": 3}),
  // Usei blocos de pedra para criar uma pequena ponte, colocando cada bloco com cuidado.
  Q(41, "ponte", "rocha", "alto", "desce", "coloca", 5.0, 16.3, {"dia": 4, "ox": -5.0, "d": 22, "cy": 3}),
  // Um erro e eu cairia diretamente na lava.
  Q(42, "ponte", "tumulos", "alto", "dir", "coloca", 5.0, 16.3, {"dia": 4, "ox": -5.0, "d": 22, "cy": 3}),
  // Quando terminei, percebi que a ponte estava longe de ser perfeita, mas pelo menos funcionava.
  Q(43, "ponte", "estrada", "alto", "esq", "atravessa", 5.0, 16.3, {"dia": 4, "ox": 0, "d": 22, "cy": 3}),
  // Aproveitei para reforçar a entrada do meu abrigo e construir um pequeno espaço para guardar meus recursos.
  Q(44, "base2", "kl2", "geral", "esq", "constroi", 0.5, 10, {"dia": 4, "ox": -1.8}),
  // Eu estava começando a organizar minha sobrevivência.
  Q(45, "dentro2", "kl6", "medio", "out", "bau", 0, 9.2, {"dia": 4, "ox": -0.95}),
  // Mas ainda faltava uma coisa muito importante: descobrir o que existia nas profundezas daquele vulcão.
  Q(46, "borda", "madrugada", "rosto", "out", "olha", 0.4, 9, {"dia": 4, "ox": 0.5}),
  // Dia cinco.
  Q(47, "base2", "nublado", "alto", "desce", "dia", 0.5, 10, {"dia": 5, "ox": -2.4, "tr": "escuro"}),
  // Hoje decidi explorar uma caverna que havia encontrado perto da minha base.
  Q(48, "caverna", "brasa", "medio", "esq", "explora", 0, 8, {"dia": 5, "ox": -0.95}),
  // A entrada era estreita, escura e parecia não ter fim.
  Q(49, "caverna", "brasa2", "rosto", "in", "pensa", 0, 8, {"dia": 5, "ox": -0.5}),
  // Levei tochas, ferramentas e comida.
  Q(50, "caverna", "poente", "geral", "dir", "carrega", 0, 8, {"dia": 5, "ox": 1.8}),
  // No começo, encontrei apenas pedra e carvão.
  Q(51, "caverna", "belfast", "close", "esq", "minera", 0, 8, {"dia": 5, "ox": -0.6}),
  // Mas, quanto mais descia, mais quente o ambiente ficava.
  Q(52, "caverna", "crepusculo", "medio", "dir", "anda", 0, 8, {"dia": 5, "ox": 0.95}),
  // Até que encontrei uma enorme câmara subterrânea.
  Q(53, "camara", "cinza", "geral", "voa", "olha", 0, 8.5, {"dia": 5, "ox": -1.8}),
  // No meio dela havia uma quantidade absurda de lava, além de pequenas plataformas de pedra espalhadas pelo local
  Q(54, "camara", "fumaca", "geral", "esq", "anda", 0, 8.5, {"dia": 5, "ox": -1.8}),
  // E foi ali que encontrei uma coisa que poderia mudar completamente minha sobrevivência: ferro.
  Q(55, "camara", "rocha", "medio", "esq", "minera", 0, 8.5, {"dia": 5, "ox": -0.95}),
  // Consegui minerar bastante minério antes de decidir voltar.
  Q(56, "caverna", "tumulos", "geral", "dir", "minera", 0, 8, {"dia": 5, "ox": 1.8}),
  // Agora eu poderia fabricar equipamentos melhores e parar de depender apenas de ferramentas básicas.
  Q(57, "dentro2", "estrada", "close", "dir", "fabrica", 0, 9.2, {"dia": 5, "ox": 0.6}),
  // Mas aquela caverna tinha alguma coisa estranha.
  Q(58, "caverna", "kl2", "geral", "esq", "explora", 0, 8, {"dia": 5, "ox": -1.8}),
  // O chão tremia de vez em quando, como se o vulcão estivesse respirando.
  Q(59, "caverna", "kl6", "medio", "out", "tremor", 0, 8, {"dia": 5, "ox": -0.95, "k": "tremia"}),
  // Dia seis.
  Q(60, "dentro2", "madrugada", "geral", "in", "dia", 0, 9.2, {"dia": 6, "ox": 1.8, "tr": "escuro"}),
  // Com o ferro que consegui encontrar, fabriquei uma armadura e ferramentas melhores.
  Q(61, "dentro2", "nublado", "medio", "in", "fabrica", 0, 9.2, {"dia": 6, "ox": -0.95}),
  // Isso me deixou muito mais confiante para explorar.
  Q(62, "base2", "brasa", "medio", "dir", "explora", 0.5, 10, {"dia": 6, "ox": 0.95}),
  // Decidi voltar à caverna e procurar uma passagem que havia visto no fundo da câmara.
  Q(63, "camara", "brasa2", "geral", "dir", "explora", 0, 8.5, {"dia": 6, "ox": 1.8}),
  // Depois de quebrar alguns blocos, encontrei um corredor estreito que levava a uma área completamente diferente.
  Q(64, "caverna", "poente", "close", "in", "minera", 0, 8, {"dia": 6, "ox": 0.6}),
  // Havia minerais espalhados pelas paredes e uma grande quantidade de pedra.
  Q(65, "minas", "belfast", "medio", "esq", "minera", 0, 8, {"dia": 6, "ox": -0.95}),
  // Mas o verdadeiro problema apareceu quando ouvi um barulho atrás de mim.
  Q(66, "caverna", "crepusculo", "medio", "out", "susto", 0, 8, {"dia": 6, "ox": 0.95, "k": "barulho"}),
  // Um grupo de monstros havia surgido na escuridão.
  Q(67, "caverna", "cinza", "geral", "out", "monstros", 0, 8, {"dia": 6, "ox": -1.8, "k": "monstros"}),
  // Tentei lutar, mas o espaço era apertado e eu estava cercado.
  Q(68, "caverna", "fumaca", "medio", "in", "luta", 0, 8, {"dia": 6, "ox": 0.95}),
  // Consegui escapar por pouco, levando alguns recursos comigo.
  Q(69, "caverna", "rocha", "geral", "dir", "foge", 0, 8, {"dia": 6, "ox": 1.8}),
  // Aquela exploração me ensinou uma coisa: dentro daquele vulcão, nem sempre o perigo estava na lava.
  Q(70, "borda", "tumulos", "close", "esq", "pensa", 0.4, 9, {"dia": 6, "ox": -0.6}),
  // Dia sete.
  Q(71, "base2", "estrada", "geral", "esq", "dia", 0.5, 10, {"dia": 7, "ox": -1.8, "tr": "escuro"}),
  // Eu precisava transformar meu pequeno abrigo em uma base de verdade.
  Q(72, "dentro2", "kl2", "medio", "dir", "pensa", 0, 9.2, {"dia": 7, "ox": 0.95}),
  // Passei o dia expandindo o espaço,
  Q(73, "dentro2", "kl6", "medio", "esq", "constroi", 0, 9.2, {"dia": 7, "ox": -0.95, "ate": "construindo", "cy": 1.0}),
  // construindo paredes mais resistentes e criando uma área para guardar comida, minérios e ferramentas.
  Q(73, "dentro2", "madrugada", "geral", "in", "constroi", 0, 9.2, {"dia": 7, "ox": 1.8, "w": "construindo"}),
  // Também construí uma fornalha e organizei meus recursos.
  Q(74, "dentro2", "nublado", "close", "dir", "fabrica", 0, 9.2, {"dia": 7, "ox": 0.6}),
  // Pela primeira vez, minha base parecia um lugar onde eu poderia realmente viver.
  Q(75, "dentro3", "brasa", "rosto", "out", "pensa", 0, 9.2, {"dia": 7, "ox": 0.5}),
  // Mas, durante a construção, aconteceu algo assustador.
  Q(76, "dentro3", "brasa2", "medio", "out", "constroi", 0, 9.2, {"dia": 7, "ox": -0.95, "cy": 1.0}),
  // Um tremor fez vários blocos caírem do teto.
  Q(77, "dentro3", "poente", "geral", "voa", "desaba", 0, 9.2, {"dia": 7, "ox": 1.8, "k": "blocos"}),
  // Uma pequena rachadura apareceu perto da entrada.
  Q(78, "dentro3", "belfast", "geral", "out", "racha", 0, 9.2, {"dia": 7, "ox": -1.8, "k": "rachadura"}),
  // Não parecia grave, mas era a primeira vez que eu percebia que o próprio vulcão poderia destruir meu abrigo.
  Q(79, "dentro3", "crepusculo", "close", "in", "pensa", 0, 9.2, {"dia": 7, "ox": 0.6}),
  // Dia oito.
  Q(80, "base3", "cinza", "alto", "dir", "dia", 0.5, 10, {"dia": 8, "ox": 2.4, "tr": "escuro"}),
  // Decidi que precisava encontrar uma saída alternativa.
  Q(81, "dentro3", "fumaca", "medio", "in", "pensa", 0, 9.2, {"dia": 8, "ox": 0.95}),
  // Se a entrada principal fosse bloqueada por um deslizamento, eu poderia ficar preso ali dentro.
  Q(82, "dentro3", "rocha", "geral", "dir", "anda", 0, 9.2, {"dia": 8, "ox": 1.8}),
  // Comecei a escavar um túnel atrás da minha base.
  Q(83, "tunel", "tumulos", "geral", "esq", "minera", 0, 7.5, {"dia": 8, "ox": -0.3}),
  // O trabalho foi demorado,
  Q(84, "tunel", "estrada", "close", "esq", "minera", 0, 7.5, {"dia": 8, "ox": -0.3, "ate": "porque"}),
  // porque encontrei várias camadas de pedra e precisei tomar cuidado para não abrir caminho diretamente para a la
  Q(84, "tunel", "kl2", "medio", "dir", "minera", 0, 7.5, {"dia": 8, "ox": 0.3, "w": "porque"}),
  // Depois de algumas horas, consegui criar uma passagem que levava até uma pequena área externa.
  Q(85, "subida", "kl6", "medio", "esq", "explora", 0, 8.6, {"dia": 8, "ox": -0.95}),
  // Era perfeita como rota de emergência.
  Q(86, "subida", "madrugada", "medio", "esq", "anda", 0, 8.6, {"dia": 8, "ox": -0.95}),
  // Também aproveitei para esconder alguns recursos naquele caminho.
  Q(87, "tunel", "nublado", "geral", "in", "bau", 0, 7.5, {"dia": 8, "ox": -0.3}),
  // Agora eu tinha uma segunda saída.
  Q(88, "subida", "brasa", "alto", "esq", "anda", 0, 8.6, {"dia": 8, "ox": -2.4}),
  // E, pela primeira vez, comecei a pensar que talvez pudesse me preparar para qualquer coisa.
  Q(89, "subida", "brasa2", "rosto", "in", "pensa", 0, 8.6, {"dia": 8, "ox": -0.5}),
  // Dia nove.
  Q(90, "plantacao", "poente", "alto", "desce", "dia", 0, 8.4, {"dia": 9, "ox": 2.4, "tr": "escuro"}),
  // Hoje eu precisava conseguir mais comida.
  Q(91, "bosque", "belfast", "close", "dir", "pensa", 0, 9.0, {"dia": 9, "ox": 0.6}),
  // A região onde havia encontrado os animais estava ficando cada vez mais difícil de acessar.
  Q(92, "bosque", "crepusculo", "geral", "dir", "animais", 0, 9.0, {"dia": 9, "ox": 1.8}),
  // Então decidi montar uma pequena plantação perto da minha base.
  Q(93, "plantacao", "cinza", "medio", "in", "planta", 0, 8.4, {"dia": 9, "ox": -0.95, "cy": 1.0}),
  // Preparei a terra, plantei sementes e organizei um sistema simples para produzir alimentos.
  Q(94, "plantacao", "fumaca", "geral", "out", "planta", 0, 8.4, {"dia": 9, "ox": 1.8}),
  // Não era muita coisa, mas significava que eu não precisaria sair para procurar comida o tempo todo.
  Q(95, "plantacao", "rocha", "medio", "dir", "rega", 0, 8.4, {"dia": 9, "ox": 0.95}),
  // Enquanto trabalhava, percebi que a temperatura estava aumentando.
  Q(96, "plantacao", "tumulos", "medio", "esq", "olha", 0, 8.4, {"dia": 9, "ox": -0.95}),
  // Alguns blocos próximos à plantação pareciam estar muito mais quentes.
  Q(97, "plantacao", "estrada", "rosto", "out", "olha", 0, 8.4, {"dia": 9, "ox": -0.5}),
  // Eu não sabia se era impressão minha.
  Q(98, "plantacao", "kl2", "medio", "out", "pensa", 0, 8.4, {"dia": 9, "ox": 0.95}),
  // Mas alguma coisa estava mudando.
  Q(99, "plantacao", "kl6", "geral", "dir", "anda", 0, 8.4, {"dia": 9, "ox": 1.8}),
  // Dia dez.
  Q(100, "cratera", "madrugada", "drone", "voa", "dia", 0, 20, {"dia": 10, "ox": 3.0, "tr": "escuro", "d": 16, "cy": 5}),
  // Dez dias.
  Q(101, "cratera", "nublado", "drone", "in", "vista", 0, 20, {"dia": 10, "ox": -3.0, "d": 16, "cy": 5}),
  // Eu havia começado praticamente sem nada e agora tinha uma base,
  Q(102, "dentro3", "brasa", "medio", "in", "bau", 0, 9.2, {"dia": 10, "ox": 0.95, "ate": "armadura"}),
  // armadura, ferramentas de ferro, comida e até uma rota de emergência.
  Q(102, "dentro3", "brasa2", "geral", "esq", "bau", 0, 9.2, {"dia": 10, "ox": -1.8, "w": "armadura"}),
  // Mas ainda estava longe de estar seguro.
  Q(103, "base3", "poente", "medio", "dir", "anda", 0.5, 10, {"dia": 10, "ox": 0.95}),
  // Decidi fazer uma expedição maior para encontrar diamantes.
  Q(104, "dentro3", "belfast", "rosto", "in", "pensa", 0, 9.2, {"dia": 10, "ox": -0.5}),
  // Levei comida, tochas, equipamentos e vários blocos de construção.
  Q(105, "dentro3", "crepusculo", "medio", "esq", "carrega", 0, 9.2, {"dia": 10, "ox": -0.95}),
  // Desci por uma passagem que ainda não havia explorado.
  Q(106, "caverna", "cinza", "geral", "esq", "explora", 0, 8, {"dia": 10, "ox": -1.8}),
  // Depois de muito minerar, finalmente encontrei diamantes.
  Q(107, "minas", "fumaca", "medio", "out", "diamante", 0, 8, {"dia": 10, "ox": 0.95, "k": "diamantes"}),
  // Consegui pegar alguns antes de ouvir um barulho gigantesco.
  Q(108, "minas", "rocha", "geral", "voa", "tremor", 0, 8, {"dia": 10, "ox": -1.8, "k": "barulho"}),
  // O chão tremeu tão forte que várias pedras começaram a cair.
  Q(109, "minas", "tumulos", "medio", "in", "tremor", 0, 8, {"dia": 10, "ox": 0.95, "k": "tremeu"}),
  // Uma parte do caminho que eu havia usado para entrar ficou completamente bloqueada.
  Q(110, "minas", "estrada", "geral", "out", "olha", 0, 8, {"dia": 10, "ox": -1.8}),
  // Fiquei preso na caverna.
  Q(111, "minas", "kl2", "medio", "dir", "cansado", 0, 8, {"dia": 10, "ox": 0.95}),
  // E agora precisava encontrar outro caminho para voltar à superfície.
  Q(112, "minas", "kl6", "close", "in", "pensa", 0, 8, {"dia": 10, "ox": -0.6}),
  // Dia onze.
  Q(113, "minas", "madrugada", "geral", "dir", "dia", 0, 8, {"dia": 11, "ox": 1.8, "tr": "escuro"}),
  // Passei o dia tentando sair daquela caverna.
  Q(114, "caverna", "nublado", "medio", "esq", "explora", 0, 8, {"dia": 11, "ox": -0.95}),
  // Comecei a escavar uma passagem lateral, mas encontrei uma parede de rocha muito resistente.
  Q(115, "caverna", "brasa", "geral", "esq", "minera", 0, 8, {"dia": 11, "ox": -1.8}),
  // Continuei quebrando blocos até encontrar uma pequena abertura.
  Q(116, "caverna", "brasa2", "close", "esq", "minera", 0, 8, {"dia": 11, "ox": -0.6}),
  // Quando finalmente consegui sair, percebi que havia voltado para uma região que eu nunca tinha visto.
  Q(117, "camara", "poente", "medio", "out", "olha", 0, 8.5, {"dia": 11, "ox": 0.95}),
  // Era uma enorme área subterrânea, com várias colunas de pedra e rios de lava.
  Q(118, "camara", "belfast", "geral", "dir", "anda", 0, 8.5, {"dia": 11, "ox": 1.8}),
  // E, no meio daquele lugar, encontrei uma estrutura natural que parecia uma ponte.
  Q(119, "ponte", "crepusculo", "alto", "dir", "atravessa", 5.0, 16.3, {"dia": 11, "ox": 0, "d": 22, "cy": 3}),
  // Atravessei e encontrei mais diamantes.
  Q(120, "ponte", "cinza", "alto", "esq", "atravessa", 5.0, 16.3, {"dia": 11, "ox": 0, "d": 22, "cy": 3}),
  // A exploração havia sido perigosa, mas pelo menos não tinha sido em vão.
  Q(121, "camara", "fumaca", "medio", "in", "vitoria", 0, 8.5, {"dia": 11, "ox": 0.95, "k": "vao"}),
  // Agora eu tinha recursos suficientes para começar a fabricar equipamentos muito melhores.
  Q(122, "camara", "rocha", "medio", "dir", "pensa", 0, 8.5, {"dia": 11, "ox": 0.95}),
  // Dia doze.
  Q(123, "base3", "tumulos", "alto", "desce", "dia", 0.5, 10, {"dia": 12, "ox": 2.4, "tr": "escuro"}),
  // Voltei para a base e usei os diamantes para melhorar meu equipamento.
  Q(124, "dentro3", "estrada", "medio", "esq", "fabrica", 0, 9.2, {"dia": 12, "ox": -0.95}),
  // Também comecei a construir uma sala protegida para guardar os itens mais importantes.
  Q(125, "dentro3", "kl2", "geral", "voa", "constroi", 0, 9.2, {"dia": 12, "ox": 1.8}),
  // Não queria perder tudo caso alguma coisa acontecesse.
  Q(126, "dentro3", "kl6", "rosto", "out", "pensa", 0, 9.2, {"dia": 12, "ox": -0.5}),
  // Reforcei as paredes com pedra e criei uma entrada mais estreita, que seria mais fácil de defender.
  Q(127, "dentro3", "madrugada", "medio", "out", "constroi", 0, 9.2, {"dia": 12, "ox": 0.95, "cy": 1.0}),
  // Mas, quando terminei, percebi que a pequena plantação estava começando a morrer.
  Q(128, "plantaseca", "nublado", "rosto", "in", "olha", 0, 8.4, {"dia": 12, "ox": -0.5}),
  // Algumas partes da terra estavam secas e a temperatura parecia estar afetando o crescimento das plantas.
  Q(129, "plantaseca", "brasa", "close", "dir", "pensa", 0, 8.4, {"dia": 12, "ox": 0.6}),
  // Minha fonte de comida estava ameaçada.
  Q(130, "plantaseca", "brasa2", "geral", "esq", "anda", 0, 8.4, {"dia": 12, "ox": -1.8}),
  // Eu precisava encontrar uma maneira de produzir alimentos em outro lugar.
  Q(131, "plantaseca", "poente", "medio", "in", "pensa", 0, 8.4, {"dia": 12, "ox": 0.95}),
  // Dia treze.
  Q(132, "plantasub", "belfast", "geral", "dir", "dia", 0, 8.4, {"dia": 13, "ox": 1.8, "tr": "escuro"}),
  // Decidi construir uma plantação subterrânea.
  Q(133, "plantasub", "crepusculo", "geral", "esq", "constroi", 0, 8.4, {"dia": 13, "ox": -1.8}),
  // Escolhi uma área próxima à base, mas longe das regiões mais quentes.
  Q(134, "plantasub", "cinza", "medio", "dir", "anda", 0, 8.4, {"dia": 13, "ox": 0.95}),
  // Iluminei o espaço, preparei a terra e comecei a plantar novamente.
  Q(135, "plantasub", "fumaca", "medio", "esq", "planta", 0, 8.4, {"dia": 13, "ox": -0.95, "cy": 1.0}),
  // Também construí um pequeno reservatório de água.
  Q(136, "plantasub", "rocha", "medio", "out", "constroi", 0, 8.4, {"dia": 13, "ox": -0.95, "cy": 1.0}),
  // Depois de algumas tentativas, consegui deixar tudo funcionando.
  Q(137, "plantasub", "tumulos", "medio", "in", "rega", 0, 8.4, {"dia": 13, "ox": 0.95}),
  // Era uma solução simples, mas muito importante.
  Q(138, "plantasub", "estrada", "geral", "in", "planta", 0, 8.4, {"dia": 13, "ox": -1.8}),
  // Agora eu tinha uma fonte de comida protegida dentro da própria base.
  Q(139, "plantasub", "kl2", "close", "in", "come", 0, 8.4, {"dia": 13, "ox": 0.6}),
  // Só que, enquanto trabalhava, ouvi um estrondo vindo do lado de fora.
  Q(140, "base3", "kl6", "geral", "voa", "tremor", 0.5, 10, {"dia": 13, "ox": -1.8, "k": "estrondo"}),
  // Quando fui olhar, encontrei uma nova rachadura atravessando o terreno.
  Q(141, "base3", "madrugada", "medio", "dir", "racha", 0.5, 10, {"dia": 13, "ox": 0.95, "k": "rachadura"}),
  // E havia lava aparecendo entre as pedras.
  Q(142, "base3", "nublado", "geral", "out", "lava", 0.5, 10, {"dia": 13, "ox": -1.8, "k": "lava"}),
  // Dia catorze.
  Q(143, "fundo", "brasa", "alto", "dir", "dia", 0.2, 8.4, {"dia": 14, "ox": 2.4, "tr": "escuro"}),
  // A lava estava começando a alcançar regiões que antes eram seguras.
  Q(144, "lagoa", "brasa2", "geral", "dir", "lava", -0.8, 6.6, {"dia": 14, "ox": 1.8, "k": "lava"}),
  // Precisava descobrir de onde ela estava vindo.
  Q(145, "lagoa", "poente", "rosto", "out", "pensa", -0.8, 6.6, {"dia": 14, "ox": 0.5}),
  // Segui a rachadura pelo terreno até encontrar uma abertura no chão.
  Q(146, "lagoa", "belfast", "geral", "esq", "racha", -0.8, 6.6, {"dia": 14, "ox": -1.8, "k": "rachadura"}),
  // Era uma passagem que levava a uma área muito mais profunda do vulcão.
  Q(147, "borda", "crepusculo", "geral", "dir", "explora", 0.4, 9, {"dia": 14, "ox": 1.8}),
  // De lá, consegui enxergar um enorme lago de lava.
  Q(148, "borda", "cinza", "geral", "voa", "olha", 0.4, 9, {"dia": 14, "ox": -1.8}),
  // A quantidade era assustadora.
  Q(149, "borda", "fumaca", "medio", "esq", "olha", 0.4, 9, {"dia": 14, "ox": -0.95}),
  // E o pior: parecia que o nível estava subindo.
  Q(150, "borda", "rocha", "geral", "out", "lava", 0.4, 9, {"dia": 14, "ox": -1.8, "k": "subindo"}),
  // Voltei para a base e comecei a construir uma barreira ao redor da região mais vulnerável.
  Q(151, "base3", "tumulos", "geral", "dir", "constroi", 0.5, 10, {"dia": 14, "ox": 1.8}),
  // Mas eu sabia que não conseguiria impedir o avanço da lava para sempre.
  Q(152, "base3", "estrada", "close", "esq", "pensa", 0.5, 10, {"dia": 14, "ox": -0.6}),
  // Dia quinze.
  Q(153, "cratera", "kl2", "drone", "voa", "dia", 0, 20, {"dia": 15, "ox": 3.0, "tr": "escuro", "d": 16, "cy": 5}),
  // Metade do desafio havia passado.
  Q(154, "base3", "kl6", "alto", "esq", "anda", 0.5, 10, {"dia": 15, "ox": -2.4}),
  // Eu tinha uma base razoavelmente protegida, comida, equipamentos e recursos.
  Q(155, "base3", "madrugada", "medio", "out", "pensa", 0.5, 10, {"dia": 15, "ox": 0.95}),
  // Mas o vulcão estava ficando cada vez mais instável.
  Q(156, "base3", "nublado", "rosto", "in", "olha", 0.5, 10, {"dia": 15, "ox": -0.5}),
  // Decidi que precisava construir um abrigo de emergência em uma região mais alta.
  Q(157, "subida", "brasa", "medio", "in", "constroi", 0, 8.6, {"dia": 15, "ox": 0.95, "cy": 1.0}),
  // Comecei a procurar um local seguro e encontrei uma plataforma de pedra distante da área principal de lava.
  Q(158, "subida", "brasa2", "medio", "dir", "explora", 0, 8.6, {"dia": 15, "ox": 0.95}),
  // Passei o dia construindo uma pequena estrutura reforçada.
  Q(159, "alto", "poente", "geral", "esq", "constroi", 0, 10.4, {"dia": 15, "ox": -1.8}),
  // Coloquei baús, uma fornalha, camas e alguns recursos básicos.
  Q(160, "alto", "belfast", "medio", "esq", "bau", 0, 10.4, {"dia": 15, "ox": -0.95}),
  // Não seria minha casa principal.
  Q(161, "alto", "crepusculo", "rosto", "out", "pensa", 0, 10.4, {"dia": 15, "ox": 0.5}),
  // Seria meu último refúgio caso tudo desse errado.
  Q(162, "alto", "cinza", "geral", "esq", "anda", 0, 10.4, {"dia": 15, "ox": -1.8}),
  // E eu tinha a sensação de que precisaria dele.
  Q(163, "alto", "fumaca", "close", "dir", "pensa", 0, 10.4, {"dia": 15, "ox": 0.6}),
  // Dia dezesseis.
  Q(164, "caverna", "rocha", "geral", "voa", "dia", 0, 8, {"dia": 16, "ox": -1.8, "tr": "escuro"}),
  // Hoje voltei à caverna dos diamantes para procurar mais recursos.
  Q(165, "minas", "tumulos", "geral", "dir", "explora", 0, 8, {"dia": 16, "ox": 1.8}),
  // Eu queria fabricar equipamentos melhores antes que fosse tarde demais.
  Q(166, "minas", "estrada", "medio", "out", "minera", 0, 8, {"dia": 16, "ox": -0.95}),
  // A exploração começou bem, mas logo encontrei uma passagem que estava completamente diferente.
  Q(167, "minas", "kl2", "medio", "esq", "explora", 0, 8, {"dia": 16, "ox": -0.95}),
  // Vários blocos haviam desabado.
  Q(168, "minas", "kl6", "geral", "dir", "desaba", 0, 8, {"dia": 16, "ox": 1.8, "k": "blocos"}),
  // O caminho estava bloqueado e o chão tinha novas rachaduras.
  Q(169, "minas", "madrugada", "medio", "dir", "racha", 0, 8, {"dia": 16, "ox": 0.95, "k": "rachaduras"}),
  // Tentei contornar o desabamento e encontrei uma pequena sala natural cheia de minério.
  Q(170, "minas", "nublado", "geral", "esq", "desaba", 0, 8, {"dia": 16, "ox": -1.8, "k": "desabamento"}),
  // Consegui pegar alguns recursos, mas ouvi um som muito alto vindo de baixo.
  Q(171, "camara", "brasa", "medio", "esq", "tremor", 0, 8.5, {"dia": 16, "ox": -0.95, "k": "som"}),
  // Uma explosão de lava lançou partículas pelo corredor.
  Q(172, "camara", "brasa2", "geral", "in", "explosao", 0, 8.5, {"dia": 16, "ox": -1.8, "k": "explosao"}),
  // Saí correndo.
  Q(173, "caverna", "poente", "geral", "dir", "corre", 0, 8, {"dia": 16, "ox": 1.8}),
  // Não queria descobrir o que aconteceria se aquela passagem inteira desabasse.
  Q(174, "caverna", "belfast", "geral", "out", "desaba", 0, 8, {"dia": 16, "ox": -1.8, "k": "desabasse"}),
  // Dia dezessete.
  Q(175, "base4", "crepusculo", "alto", "desce", "dia", 0.5, 9.6, {"dia": 17, "ox": 2.4, "tr": "escuro"}),
  // Quando voltei para a base, encontrei uma surpresa terrível.
  Q(176, "base4", "cinza", "geral", "dir", "olha", 0.5, 9.6, {"dia": 17, "ox": 1.8}),
  // Parte da minha parede havia sido destruída.
  Q(177, "dentro4", "fumaca", "medio", "out", "olha", 0, 9.0, {"dia": 17, "ox": 0.95}),
  // Alguns blocos estavam espalhados pelo chão e um dos baús havia sido atingido.
  Q(178, "dentro4", "rocha", "geral", "esq", "bau", 0, 9.0, {"dia": 17, "ox": -1.8}),
  // Felizmente, consegui salvar meus itens mais importantes.
  Q(179, "dentro4", "tumulos", "medio", "in", "bau", 0, 9.0, {"dia": 17, "ox": 0.95}),
  // Mas aquilo significava que minha base não era tão segura quanto eu imaginava.
  Q(180, "dentro3", "estrada", "medio", "dir", "pensa", 0, 9.2, {"dia": 17, "ox": 0.95}),
  // Passei o dia reconstruindo a área danificada e reforçando o teto.
  Q(181, "dentro3", "kl2", "medio", "esq", "constroi", 0, 9.2, {"dia": 17, "ox": -0.95, "cy": 1.0}),
  // Também criei uma segunda camada de proteção.
  Q(182, "dentro3", "kl6", "geral", "in", "constroi", 0, 9.2, {"dia": 17, "ox": -1.8}),
  // Agora minha base estava muito mais resistente.
  Q(183, "dentro3", "madrugada", "medio", "esq", "anda", 0, 9.2, {"dia": 17, "ox": -0.95}),
  // Mas eu precisava aceitar uma realidade: o vulcão estava ficando cada vez mais perigoso.
  Q(184, "dentro3", "nublado", "rosto", "in", "pensa", 0, 9.2, {"dia": 17, "ox": -0.5}),
  // Dia dezoito.
  Q(185, "camara", "brasa", "geral", "voa", "dia", 0, 8.5, {"dia": 18, "ox": 1.8, "tr": "escuro"}),
  // Hoje decidi investigar uma região que ficava atrás da grande câmara de lava.
  Q(186, "camara", "brasa2", "geral", "dir", "explora", 0, 8.5, {"dia": 18, "ox": 1.8}),
  // Eu ainda não sabia até onde aquele lugar se estendia.
  Q(187, "camara", "poente", "close", "in", "pensa", 0, 8.5, {"dia": 18, "ox": 0.6}),
  // Preparei equipamentos e comecei a atravessar uma série de plataformas naturais.
  Q(188, "camara", "belfast", "medio", "esq", "explora", 0, 8.5, {"dia": 18, "ox": -0.95}),
  // Depois de muito caminhar, encontrei uma passagem enorme.
  Q(189, "camara", "crepusculo", "geral", "dir", "explora", 0, 8.5, {"dia": 18, "ox": 1.8}),
  // Ela levava a uma caverna com várias formações de pedra e uma quantidade impressionante de lava.
  Q(190, "camara", "cinza", "medio", "dir", "explora", 0, 8.5, {"dia": 18, "ox": 0.95}),
  // Mas havia algo ainda mais estranho.
  Q(191, "fundo", "fumaca", "alto", "dir", "anda", 0.2, 8.4, {"dia": 18, "ox": 2.4}),
  // O chão estava coberto por blocos diferentes,
  Q(192, "fundo", "rocha", "rosto", "out", "olha", 0.2, 8.4, {"dia": 18, "ox": -0.5, "ate": "como"}),
  // como se aquela região tivesse sido completamente modificada por uma erupção antiga.
  Q(192, "fundo", "tumulos", "geral", "esq", "olha", 0.2, 8.4, {"dia": 18, "ox": -1.8, "w": "como"}),
  // Talvez aquele lugar já tivesse passado por algo parecido antes.
  Q(193, "fundo", "estrada", "geral", "dir", "anda", 0.2, 8.4, {"dia": 18, "ox": 1.8}),
  // Continuei explorando e encontrei uma saída que levava para uma parte mais alta do vulcão.
  Q(194, "subida", "kl2", "geral", "esq", "explora", 0, 8.6, {"dia": 18, "ox": -1.8}),
  // Era uma descoberta importante.
  Q(195, "subida", "kl6", "medio", "esq", "anda", 0, 8.6, {"dia": 18, "ox": -0.95}),
  // Eu finalmente tinha encontrado um caminho alternativo para atravessar aquela região.
  Q(196, "subida", "madrugada", "medio", "dir", "explora", 0, 8.6, {"dia": 18, "ox": 0.95}),
  // Dia dezenove.
  Q(197, "corredor", "nublado", "geral", "out", "dia", 0, 9, {"dia": 19, "ox": -1.8, "tr": "escuro"}),
  // Decidi usar a nova passagem para transportar alguns recursos até meu abrigo de emergência.
  Q(198, "corredor", "brasa", "geral", "dir", "carrega", 0, 9, {"dia": 19, "ox": 1.8}),
  // A ideia era deixar comida, ferramentas e materiais de construção nos dois lugares.
  Q(199, "corredor", "brasa2", "geral", "esq", "bau", 0, 9, {"dia": 19, "ox": -1.8}),
  // Assim, se minha base principal fosse destruída, eu não perderia tudo.
  Q(200, "corredor", "poente", "medio", "in", "pensa", 0, 9, {"dia": 19, "ox": 0.95}),
  // Passei boa parte do dia fazendo viagens entre os abrigos.
  Q(201, "corredor", "belfast", "medio", "dir", "carrega", 0, 9, {"dia": 19, "ox": 0.95}),
  // Mas, durante uma delas, aconteceu algo que me deixou desesperado.
  Q(202, "corredor", "crepusculo", "medio", "esq", "olha", 0, 9, {"dia": 19, "ox": -0.95}),
  // Uma parte da passagem desabou bem na minha frente.
  Q(203, "corredor", "cinza", "geral", "in", "desaba", 0, 9, {"dia": 19, "ox": -1.8, "k": "desabou"}),
  // Fiquei preso do outro lado com poucos blocos e quase nenhuma comida.
  Q(204, "corredor", "fumaca", "close", "esq", "cansado", 0, 9, {"dia": 19, "ox": -0.6}),
  // Tive que improvisar uma escada de pedra para conseguir subir por uma abertura.
  Q(205, "subida", "rocha", "geral", "voa", "escala", 0, 8.6, {"dia": 19, "ox": -1.8}),
  // Demorei muito, mas consegui voltar.
  Q(206, "subida", "tumulos", "alto", "esq", "anda", 0, 8.6, {"dia": 19, "ox": -2.4}),
  // Aquela rota já não era tão confiável quanto parecia.
  Q(207, "corredor", "estrada", "rosto", "in", "pensa", 0, 9, {"dia": 19, "ox": -0.5}),
  // Dia vinte.
  Q(208, "cratera", "kl2", "drone", "in", "dia", 0, 20, {"dia": 20, "ox": 3.0, "tr": "escuro", "d": 16, "cy": 5}),
  // Vinte dias.
  Q(209, "cratera", "kl6", "drone", "voa", "vista", 0, 20, {"dia": 20, "ox": -3.0, "d": 16, "cy": 5}),
  // Faltavam apenas dez dias para terminar o desafio.
  Q(210, "base3", "madrugada", "close", "dir", "pensa", 0.5, 10, {"dia": 20, "ox": 0.6}),
  // Eu estava muito mais preparado do que no começo,
  Q(211, "dentro3", "nublado", "geral", "out", "vista", 0, 9.2, {"dia": 20, "ox": -1.8, "ate": "mas"}),
  // mas também estava cercado por sinais de que o vulcão poderia entrar em erupção.
  Q(211, "dentro3", "brasa", "geral", "dir", "vista", 0, 9.2, {"dia": 20, "ox": 1.8, "w": "mas"}),
  // Hoje decidi fazer uma última grande preparação.
  Q(212, "dentro3", "brasa2", "medio", "out", "pensa", 0, 9.2, {"dia": 20, "ox": -0.95}),
  // Reforcei a base principal, organizei os baús e separei os equipamentos que levaria caso precisasse fugir.
  Q(213, "dentro3", "poente", "medio", "in", "bau", 0, 9.2, {"dia": 20, "ox": 0.95}),
  // Também construí uma passagem mais larga entre o abrigo e a saída de emergência.
  Q(214, "tunel", "belfast", "medio", "dir", "constroi", 0, 7.5, {"dia": 20, "ox": 0.3, "cy": 1.0}),
  // Queria conseguir atravessá-la rapidamente, mesmo carregando meus itens.
  Q(215, "tunel", "crepusculo", "geral", "esq", "carrega", 0, 7.5, {"dia": 20, "ox": -0.3}),
  // Quando terminei, ouvi um rugido vindo das profundezas.
  Q(216, "base3", "cinza", "geral", "in", "tremor", 0.5, 10, {"dia": 20, "ox": -1.8, "k": "rugido"}),
  // Não parecia um simples tremor.
  Q(217, "base3", "fumaca", "medio", "esq", "tremor", 0.5, 10, {"dia": 20, "ox": -0.95, "k": "tremor"}),
  // Era um som contínuo, como se alguma coisa gigantesca estivesse se movendo lá embaixo.
  Q(218, "base3", "rocha", "rosto", "out", "olha", 0.5, 10, {"dia": 20, "ox": -0.5}),
  // E eu estava começando a ficar sem tempo.
  Q(219, "base3", "tumulos", "rosto", "in", "pensa", 0.5, 10, {"dia": 20, "ox": 0.5}),
  // Dia vinte e um.
  Q(220, "plantaseca", "estrada", "alto", "desce", "dia", 0, 8.4, {"dia": 21, "ox": -2.4, "tr": "escuro"}),
  // Acordei e encontrei uma parte da minha plantação destruída.
  Q(221, "plantaseca", "kl2", "geral", "voa", "olha", 0, 8.4, {"dia": 21, "ox": 1.8}),
  // Alguns blocos haviam sido quebrados e a água tinha desaparecido.
  Q(222, "plantaseca", "kl6", "medio", "out", "olha", 0, 8.4, {"dia": 21, "ox": -0.95}),
  // A temperatura estava tão alta que manter aquela área funcionando estava se tornando impossível.
  Q(223, "plantaseca", "madrugada", "close", "in", "pensa", 0, 8.4, {"dia": 21, "ox": 0.6}),
  // Tentei reconstruir tudo, mas percebi que não valia mais a pena.
  Q(224, "plantaseca", "nublado", "medio", "in", "pensa", 0, 8.4, {"dia": 21, "ox": -0.95}),
  // Decidi recolher o que ainda restava e guardar toda a comida nos baús.
  Q(225, "plantaseca", "brasa", "geral", "out", "bau", 0, 8.4, {"dia": 21, "ox": 1.8}),
  // A partir daquele momento, minha prioridade seria economizar recursos.
  Q(226, "alto", "brasa2", "rosto", "out", "pensa", 0, 10.4, {"dia": 21, "ox": -0.5}),
  // Também comecei a transportar materiais para o abrigo de emergência.
  Q(227, "alto", "poente", "medio", "dir", "carrega", 0, 10.4, {"dia": 21, "ox": 0.95}),
  // Eu não queria esperar o vulcão destruir minha casa para começar a fugir.
  Q(228, "alto", "belfast", "rosto", "in", "olha", 0, 10.4, {"dia": 21, "ox": -0.5}),
  // Dia vinte e dois.
  Q(229, "base4", "crepusculo", "geral", "dir", "dia", 0.5, 9.6, {"dia": 22, "ox": 1.8, "tr": "escuro"}),
  // Hoje aconteceu algo que eu não esperava.
  Q(230, "base4", "cinza", "close", "esq", "pensa", 0.5, 9.6, {"dia": 22, "ox": -0.6}),
  // Uma grande parte do terreno perto da entrada principal simplesmente desabou.
  Q(231, "base4", "fumaca", "geral", "esq", "desaba", 0.5, 9.6, {"dia": 22, "ox": -1.8, "k": "desabou"}),
  // Quando a poeira baixou, encontrei uma enorme abertura no chão.
  Q(232, "base4", "rocha", "geral", "in", "olha", 0.5, 9.6, {"dia": 22, "ox": -1.8}),
  // Era possível enxergar a lava muito mais perto da superfície.
  Q(233, "base4", "tumulos", "medio", "esq", "olha", 0.5, 9.6, {"dia": 22, "ox": -0.95}),
  // A passagem que eu usava para sair da base estava quase destruída.
  Q(234, "base4", "estrada", "rosto", "out", "olha", 0.5, 9.6, {"dia": 22, "ox": -0.5}),
  // Tentei construir uma ponte improvisada, mas o terreno continuava desmoronando.
  Q(235, "base4", "kl2", "geral", "voa", "desaba", 0.5, 9.6, {"dia": 22, "ox": 1.8, "k": "desmoronando"}),
  // Então tomei uma decisão: abandonaria aquela saída.
  Q(236, "tunel", "kl6", "medio", "out", "pensa", 0, 7.5, {"dia": 22, "ox": -0.3}),
  // Passei o resto do dia reforçando o túnel de emergência.
  Q(237, "tunel", "madrugada", "geral", "out", "constroi", 0, 7.5, {"dia": 22, "ox": 0.3}),
  // A partir de agora, ele seria minha principal rota de fuga.
  Q(238, "tunel", "nublado", "geral", "dir", "anda", 0, 7.5, {"dia": 22, "ox": 0.3}),
  // Dia vinte e três.
  Q(239, "alto", "brasa", "alto", "dir", "dia", 0, 10.4, {"dia": 23, "ox": 2.4, "tr": "escuro"}),
  // Eu precisava descobrir se o abrigo de emergência realmente conseguiria me proteger.
  Q(240, "alto", "brasa2", "rosto", "in", "pensa", 0, 10.4, {"dia": 23, "ox": -0.5}),
  // Levei alguns recursos até lá e comecei a reforçar a estrutura.
  Q(241, "alto", "poente", "medio", "in", "constroi", 0, 10.4, {"dia": 23, "ox": 0.95, "cy": 1.0}),
  // Construí paredes mais grossas, protegi a entrada e criei um pequeno espaço para guardar comida.
  Q(242, "alto", "belfast", "geral", "esq", "constroi", 0, 10.4, {"dia": 23, "ox": -1.8}),
  // Também deixei uma cama e uma fornalha.
  Q(243, "alto", "crepusculo", "medio", "dir", "bau", 0, 10.4, {"dia": 23, "ox": 0.95}),
  // Mas, enquanto terminava a construção, um tremor fez parte do teto cair.
  Q(244, "alto2", "cinza", "geral", "in", "tremor", 0, 10.4, {"dia": 23, "ox": -1.8, "k": "tremor"}),
  // Um bloco enorme atingiu a entrada e quase me deixou preso.
  Q(245, "alto2", "fumaca", "geral", "voa", "desaba", 0, 10.4, {"dia": 23, "ox": 1.8, "k": "bloco"}),
  // Consegui remover os escombros, mas percebi que até aquele lugar poderia ser destruído.
  Q(246, "alto2", "rocha", "medio", "esq", "constroi", 0, 10.4, {"dia": 23, "ox": -0.95, "cy": 1.0}),
  // Eu precisava de um plano ainda melhor.
  Q(247, "alto2", "tumulos", "close", "dir", "pensa", 0, 10.4, {"dia": 23, "ox": 0.6}),
  // Dia vinte e quatro.
  Q(248, "subida", "estrada", "alto", "esq", "dia", 0, 8.6, {"dia": 24, "ox": -2.4, "tr": "escuro"}),
  // Passei o dia procurando uma rota que levasse para fora da região mais perigosa do vulcão.
  Q(249, "subida", "kl2", "geral", "esq", "explora", 0, 8.6, {"dia": 24, "ox": -1.8}),
  // Voltei à passagem que havia descoberto no dia dezoito e comecei a explorar o caminho além dela.
  Q(250, "subida", "kl6", "medio", "dir", "explora", 0, 8.6, {"dia": 24, "ox": 0.95}),
  // Encontrei uma subida estreita que levava até uma área externa.
  Q(251, "subida", "madrugada", "geral", "dir", "olha", 0, 8.6, {"dia": 24, "ox": 1.8}),
  // Era difícil de atravessar, mas parecia ser a melhor chance de escapar caso o vulcão entrasse em erupção.
  Q(252, "subida", "nublado", "medio", "in", "olha", 0, 8.6, {"dia": 24, "ox": -0.95}),
  // Marquei o caminho com tochas e coloquei blocos para facilitar a subida.
  Q(253, "subida", "brasa", "geral", "esq", "constroi", 0, 8.6, {"dia": 24, "ox": -1.8}),
  // Depois voltei para a base e comecei a separar meus equipamentos.
  Q(254, "dentro3", "brasa2", "geral", "in", "bau", 0, 9.2, {"dia": 24, "ox": -1.8}),
  // Eu já não estava construindo para viver confortavelmente.
  Q(255, "dentro3", "poente", "medio", "dir", "constroi", 0, 9.2, {"dia": 24, "ox": 0.95, "cy": 1.0}),
  // Estava construindo para conseguir fugir.
  Q(256, "dentro3", "belfast", "medio", "esq", "pensa", 0, 9.2, {"dia": 24, "ox": -0.95}),
  // Dia vinte e cinco.
  Q(257, "base5", "crepusculo", "geral", "voa", "dia", 0.5, 9.4, {"dia": 25, "ox": 1.8, "tr": "escuro"}),
  // Hoje o vulcão finalmente mostrou que alguma coisa muito séria estava acontecendo.
  Q(258, "dentro4", "cinza", "rosto", "out", "olha", 0, 9.0, {"dia": 25, "ox": -0.5}),
  // Um tremor gigantesco sacudiu toda a região.
  Q(259, "dentro4", "fumaca", "medio", "out", "tremor", 0, 9.0, {"dia": 25, "ox": 0.95, "k": "tremor"}),
  // O teto da base rachou e vários blocos caíram.
  Q(260, "dentro4", "rocha", "geral", "out", "desaba", 0, 9.0, {"dia": 25, "ox": -1.8, "k": "blocos"}),
  // A lava começou a invadir uma das passagens que levavam até minha casa.
  Q(261, "dentro4", "tumulos", "geral", "dir", "lava", 0, 9.0, {"dia": 25, "ox": 1.8, "k": "lava"}),
  // Corri para retirar os recursos mais importantes.
  Q(262, "base5", "estrada", "geral", "esq", "corre", 0.5, 9.4, {"dia": 25, "ox": -1.8}),
  // Consegui salvar comida, ferramentas, armadura e os diamantes.
  Q(263, "base5", "kl2", "medio", "in", "bau", 0.5, 9.4, {"dia": 25, "ox": 0.95}),
  // Mas perdi boa parte dos materiais que havia armazenado.
  Q(264, "base5", "kl6", "rosto", "in", "pensa", 0.5, 9.4, {"dia": 25, "ox": -0.5}),
  // Minha base estava praticamente condenada.
  Q(265, "base5", "madrugada", "geral", "in", "olha", 0.5, 9.4, {"dia": 25, "ox": 1.8}),
  // Não havia mais sentido em tentar reconstruí-la.
  Q(266, "base5", "nublado", "close", "in", "pensa", 0.5, 9.4, {"dia": 25, "ox": -0.6}),
  // Eu precisava aceitar que aquele lugar deixaria de ser minha casa.
  Q(267, "base5", "brasa", "medio", "dir", "pensa", 0.5, 9.4, {"dia": 25, "ox": 0.95}),
  // Dia vinte e seis.
  Q(268, "corredor", "brasa2", "alto", "desce", "dia", 0, 9, {"dia": 26, "ox": -2.4, "tr": "escuro"}),
  // Abandonei a base principal.
  Q(269, "corredor", "poente", "medio", "esq", "anda", 0, 9, {"dia": 26, "ox": -0.95}),
  // Levei tudo o que consegui salvar até o abrigo de emergência.
  Q(270, "corredor", "belfast", "geral", "esq", "carrega", 0, 9, {"dia": 26, "ox": -1.8}),
  // Foi uma viagem complicada, porque algumas partes do caminho já estavam cobertas por lava.
  Q(271, "corredor", "crepusculo", "geral", "out", "lava", 0, 9, {"dia": 26, "ox": 1.8, "k": "lava"}),
  // Tive que construir pequenas pontes e improvisar passagens para conseguir atravessar.
  Q(272, "corredor", "cinza", "geral", "dir", "coloca", 0, 9, {"dia": 26, "ox": 1.8}),
  // Quando finalmente cheguei, organizei meus recursos e preparei os equipamentos.
  Q(273, "alto2", "fumaca", "geral", "esq", "bau", 0, 10.4, {"dia": 26, "ox": -1.8}),
  // Ainda faltavam quatro dias.
  Q(274, "alto2", "rocha", "rosto", "out", "pensa", 0, 10.4, {"dia": 26, "ox": -0.5}),
  // Eu estava cansado, com poucos recursos e sem uma casa de verdade.
  Q(275, "alto2", "tumulos", "medio", "out", "cansado", 0, 10.4, {"dia": 26, "ox": 0.95}),
  // Mas pelo menos ainda estava vivo.
  Q(276, "alto2", "estrada", "close", "esq", "vitoria", 0, 10.4, {"dia": 26, "ox": -0.6, "k": "vivo"}),
  // E agora só precisava resistir até o final.
  Q(277, "alto2", "kl2", "close", "dir", "pensa", 0, 10.4, {"dia": 26, "ox": 0.6}),
  // Dia vinte e sete.
  Q(278, "alto2", "kl6", "alto", "dir", "dia", 0, 10.4, {"dia": 27, "ox": 2.4, "tr": "escuro"}),
  // A situação ficou ainda pior.
  Q(279, "alto2", "madrugada", "medio", "in", "olha", 0, 10.4, {"dia": 27, "ox": 0.95}),
  // Durante a noite, um tremor abriu uma rachadura perto do abrigo de emergência.
  Q(280, "alto2", "noite", "geral", "in", "tremor", 0, 10.4, {"dia": 27, "ox": -1.8, "k": "tremor"}),
  // A entrada ficou parcialmente bloqueada e algumas pedras começaram a cair do teto.
  Q(281, "alto2", "nublado", "geral", "voa", "desaba", 0, 10.4, {"dia": 27, "ox": 1.8, "k": "cair"}),
  // Tentei reforçar a estrutura, mas percebi que não seria seguro permanecer ali por muito tempo.
  Q(282, "alto2", "brasa", "geral", "out", "constroi", 0, 10.4, {"dia": 27, "ox": -1.8}),
  // Então decidi levar parte dos meus recursos até a saída externa.
  Q(283, "subida", "brasa2", "medio", "dir", "carrega", 0, 8.6, {"dia": 27, "ox": 0.95}),
  // Construí um pequeno esconderijo perto da subida e deixei comida, ferramentas e blocos de construção.
  Q(284, "subida", "poente", "medio", "esq", "constroi", 0, 8.6, {"dia": 27, "ox": -0.95, "cy": 1.0}),
  // Se precisasse fugir, não teria que carregar tudo de uma vez.
  Q(285, "subida", "belfast", "medio", "out", "pensa", 0, 8.6, {"dia": 27, "ox": 0.95}),
  // Eu estava praticamente vivendo com uma mochila pronta para escapar.
  Q(286, "subida", "crepusculo", "geral", "dir", "carrega", 0, 8.6, {"dia": 27, "ox": 1.8}),
  // Dia vinte e oito.
  Q(287, "borda", "cinza", "geral", "esq", "dia", 0.4, 9, {"dia": 28, "ox": -1.8, "tr": "escuro"}),
  // Hoje decidi fazer uma última exploração antes do final.
  Q(288, "camara", "fumaca", "geral", "dir", "explora", 0, 8.5, {"dia": 28, "ox": 1.8}),
  // Queria encontrar mais recursos e verificar se a rota de fuga ainda estava aberta.
  Q(289, "camara", "rocha", "rosto", "in", "pensa", 0, 8.5, {"dia": 28, "ox": 0.5}),
  // Atravessei a passagem externa e cheguei a uma região com várias plataformas de pedra.
  Q(290, "camara", "tumulos", "medio", "esq", "explora", 0, 8.5, {"dia": 28, "ox": -0.95}),
  // O cenário estava completamente diferente.
  Q(291, "camara", "estrada", "rosto", "out", "olha", 0, 8.5, {"dia": 28, "ox": 0.5}),
  // Havia fumaça, rachaduras e lava escorrendo por lugares onde antes existia apenas pedra.
  Q(292, "camara", "kl2", "geral", "voa", "racha", 0, 8.5, {"dia": 28, "ox": -1.8, "k": "rachaduras"}),
  // Encontrei alguns minérios e consegui recolher materiais suficientes para construir uma última ponte.
  Q(293, "borda", "kl6", "geral", "out", "minera", 0.4, 9, {"dia": 28, "ox": 1.8}),
  // Mas, quando estava voltando, uma explosão aconteceu perto de mim.
  Q(294, "borda", "madrugada", "geral", "dir", "explosao", 0.4, 9, {"dia": 28, "ox": 1.8, "k": "explosao"}),
  // Fui lançado contra a parede e perdi parte da minha vida.
  Q(295, "borda", "nublado", "geral", "esq", "lancado", 0.4, 9, {"dia": 28, "ox": -1.8, "k": "lancado"}),
  // Consegui escapar, mas não havia mais dúvidas.
  Q(296, "borda", "brasa", "close", "in", "pensa", 0.4, 9, {"dia": 28, "ox": -0.6}),
  // O vulcão estava prestes a entrar em erupção.
  Q(297, "borda", "brasa2", "alto", "esq", "vista", 0.4, 9, {"dia": 28, "ox": -2.4}),
  // Dia vinte e nove.
  Q(298, "alto2", "poente", "alto", "desce", "dia", 0, 10.4, {"dia": 29, "ox": -2.4, "tr": "escuro"}),
  // Esse era o último dia antes de completar o desafio.
  Q(299, "alto2", "belfast", "medio", "dir", "pensa", 0, 10.4, {"dia": 29, "ox": 0.95}),
  // Passei o dia inteiro preparando minha fuga.
  Q(300, "alto2", "crepusculo", "medio", "esq", "bau", 0, 10.4, {"dia": 29, "ox": -0.95}),
  // Organizei a comida, coloquei minha melhor armadura e separei as ferramentas mais importantes.
  Q(301, "alto2", "cinza", "close", "esq", "fabrica", 0, 10.4, {"dia": 29, "ox": -0.6}),
  // Também fui até a entrada da rota externa para verificar se ainda conseguia atravessar.
  Q(302, "subida", "fumaca", "geral", "dir", "explora", 0, 8.6, {"dia": 29, "ox": 1.8}),
  // A passagem estava parcialmente destruída, mas ainda era possível passar.
  Q(303, "subida", "rocha", "medio", "esq", "explora", 0, 8.6, {"dia": 29, "ox": -0.95}),
  // Voltei ao abrigo e esperei.
  Q(304, "alto2", "tumulos", "close", "dir", "cansado", 0, 10.4, {"dia": 29, "ox": 0.6}),
  // Então aconteceu.
  Q(305, "corredor", "estrada", "geral", "voa", "olha", 0, 9, {"dia": 29, "ox": 1.8}),
  // Um estrondo gigantesco fez tudo tremer.
  Q(306, "corredor", "kl2", "medio", "in", "tremor", 0, 9, {"dia": 29, "ox": -0.95, "k": "estrondo"}),
  // Olhei para a entrada e vi uma enorme quantidade de lava avançando pelo corredor.
  Q(307, "corredor", "kl6", "geral", "out", "lava", 0, 9, {"dia": 29, "ox": 1.8, "k": "lava"}),
  // A fumaça começou a tomar conta do ambiente.
  Q(308, "corredor", "madrugada", "geral", "dir", "fumaca", 0, 9, {"dia": 29, "ox": 1.8}),
  // O teto estava rachando.
  Q(309, "corredor", "nublado", "medio", "dir", "racha", 0, 9, {"dia": 29, "ox": 0.95, "k": "rachando"}),
  // Eu tinha passado vinte e nove dias tentando sobreviver naquele vulcão.
  Q(310, "corredor", "brasa", "rosto", "in", "pensa", 0, 9, {"dia": 29, "ox": -0.5}),
  // E agora precisava enfrentar o pior momento de todos.
  Q(311, "corredor", "brasa2", "close", "in", "pensa", 0, 9, {"dia": 29, "ox": 0.6}),
  // Dia trinta.
  Q(312, "cratera", "poente", "drone", "in", "dia", 0, 20, {"dia": 30, "ox": -3.0, "tr": "escuro", "d": 16, "cy": 5}),
  // O vulcão entrou em erupção.
  Q(313, "corredor", "belfast", "geral", "esq", "erupcao", 0, 9, {"dia": 30, "ox": -1.8, "k": "erupcao"}),
  // Não era mais um tremor isolado ou uma pequena rachadura.
  Q(314, "corredor", "crepusculo", "geral", "in", "tremor", 0, 9, {"dia": 30, "ox": -1.8, "k": "tremor"}),
  // O chão inteiro estava desabando.
  Q(315, "corredor", "cinza", "geral", "voa", "desaba", 0, 9, {"dia": 30, "ox": 1.8, "k": "desabando"}),
  // A lava começou a invadir o abrigo e eu tive que abandonar tudo.
  Q(316, "alto2", "fumaca", "geral", "out", "lava", 0, 10.4, {"dia": 30, "ox": -1.8, "k": "lava"}),
  // Peguei apenas meus equipamentos, comida e alguns recursos.
  Q(317, "alto2", "rocha", "geral", "dir", "bau", 0, 10.4, {"dia": 30, "ox": 1.8}),
  // Corri em direção à passagem de emergência.
  Q(318, "corredor", "tumulos", "geral", "esq", "corre", 0, 9, {"dia": 30, "ox": -1.8}),
  // Mas o caminho que eu havia preparado estava parcialmente destruído.
  Q(319, "corredor", "estrada", "medio", "esq", "olha", 0, 9, {"dia": 30, "ox": -0.95}),
  // Tentei atravessar os escombros enquanto pedras caíam ao meu redor.
  Q(320, "corredor", "kl2", "geral", "in", "desaba", 0, 9, {"dia": 30, "ox": -1.8, "k": "escombros"}),
  // Em determinado momento, a passagem ficou completamente bloqueada.
  Q(321, "corredor", "kl6", "rosto", "out", "olha", 0, 9, {"dia": 30, "ox": 0.5}),
  // Eu estava preso.
  Q(322, "corredor", "madrugada", "geral", "voa", "olha", 0, 9, {"dia": 30, "ox": -1.8}),
  // A lava continuava avançando e não havia tempo para voltar.
  Q(323, "corredor", "nublado", "geral", "out", "lava", 0, 9, {"dia": 30, "ox": 1.8, "k": "lava"}),
  // Comecei a quebrar os blocos que estavam na minha frente, abrindo uma pequena passagem entre as rochas.
  Q(324, "subida", "brasa", "medio", "out", "quebra", 0, 8.6, {"dia": 30, "ox": -0.95}),
  // Consegui atravessar, mas havia outro problema.
  Q(325, "subida", "brasa2", "alto", "dir", "anda", 0, 8.6, {"dia": 30, "ox": 2.4}),
  // A subida até a saída estava desmoronando.
  Q(326, "subida", "poente", "geral", "dir", "desaba", 0, 8.6, {"dia": 30, "ox": 1.8, "k": "desmoronando"}),
  // Coloquei blocos rapidamente para criar uma escada improvisada e comecei a subir.
  Q(327, "subida", "belfast", "medio", "in", "escala", 0, 8.6, {"dia": 30, "ox": 0.95}),
  // A lava estava logo atrás de mim.
  Q(328, "subida", "crepusculo", "geral", "esq", "lava", 0, 8.6, {"dia": 30, "ox": -1.8, "k": "lava"}),
  // Quando finalmente alcancei a parte externa, uma explosão gigantesca aconteceu dentro do vulcão.
  Q(329, "externo", "cinza", "geral", "in", "explosao", 0, 10, {"dia": 30, "ox": 1.8, "k": "explosao"}),
  // Olhei para trás e vi a região onde eu havia construído minha primeira base desaparecer em meio à fumaça e à la
  Q(330, "externo", "fumaca", "alto", "esq", "vista", 0, 10, {"dia": 30, "ox": -2.4}),
  // Eu tinha perdido praticamente tudo.
  Q(331, "externo", "rocha", "geral", "dir", "anda", 0, 10, {"dia": 30, "ox": 1.8}),
  // Minha casa, meus baús, minhas construções e todos aqueles dias de trabalho.
  Q(332, "externo", "tumulos", "medio", "dir", "pensa", 0, 10, {"dia": 30, "ox": 0.95}),
  // Mas eu estava vivo.
  Q(333, "externo", "estrada", "medio", "esq", "vitoria", 0, 10, {"dia": 30, "ox": -0.95, "k": "vivo"}),
  // Depois de trinta dias sobrevivendo dentro de um vulcão, finalmente consegui escapar.
  Q(334, "externo", "kl2", "close", "esq", "vitoria", 0, 10, {"dia": 30, "ox": -0.6, "k": "consegui"}),
  // E, sinceramente, nunca mais quero chegar perto de um lugar desses.
  Q(335, "externo", "kl6", "alto", "desce", "vista", 0, 10, {"dia": 30, "ox": 2.4}),
];
SH.push(...GERADOS);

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
const PRONTA = new Map<number, { b: HTMLImageElement; f: HTMLImageElement; l: HTMLImageElement | null }>();
// ---------------- lava viva: um padrão de veias incandescentes corre devagar dentro da máscara da lava de cada placa ----------------
let PADRAO: HTMLCanvasElement | null = null, MASC: HTMLCanvasElement | null = null;
const padraoLava = () => { if (PADRAO) return PADRAO; const N = 512, G = 6, cel = N / G, c = document.createElement("canvas"); c.width = c.height = N; const g = c.getContext("2d")!, img = g.createImageData(N, N), d = img.data;
  const pts: [number, number][] = []; for (let i = 0; i < G * G; i++) pts.push([((i % G) + hash(i * 1.3)) * cel, (Math.floor(i / G) + hash(i * 2.7)) * cel]);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const cx = Math.floor(x / cel), cy = Math.floor(y / cel); let f1 = 1e9, f2 = 1e9;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const gx = (cx + dx + G) % G, gy = (cy + dy + G) % G, ox = cx + dx < 0 ? -N : cx + dx >= G ? N : 0, oy = cy + dy < 0 ? -N : cy + dy >= G ? N : 0, [px, py] = pts[gy * G + gx], dd = Math.hypot(px + ox - x, py + oy - y); if (dd < f1) { f2 = f1; f1 = dd; } else if (dd < f2) f2 = dd; }
    const v = Math.pow(Math.max(0, 1 - (f2 - f1) / (cel * 0.22)), 2.2), i = (y * N + x) * 4; d[i] = 255 * v; d[i + 1] = 70 * v * v * v + 18 * v; d[i + 2] = 12 * v * v * v; d[i + 3] = 255; }
  g.putImageData(img, 0, 0); PADRAO = c; return c; };
const ALFA = new WeakMap<HTMLImageElement, HTMLCanvasElement>();
/** a máscara vem em JPEG (sem alfa): o brilho vira transparência, em meia resolução */
const alfaDe = (m: HTMLImageElement) => { let c = ALFA.get(m); if (c) return c; c = document.createElement("canvas"); c.width = Math.round(m.width / 2); c.height = Math.round(m.height / 2); const q = c.getContext("2d")!; q.drawImage(m, 0, 0, c.width, c.height);
  const im = q.getImageData(0, 0, c.width, c.height), d = im.data; for (let k = 0; k < d.length; k += 4) { d[k + 3] = d[k]; d[k] = d[k + 1] = d[k + 2] = 255; } q.putImageData(im, 0, 0); ALFA.set(m, c); return c; };
const lavaViva = (g: Ctx2, cam: Cam, i: number, m0: HTMLImageElement, t: number) => { const m = alfaDe(m0); const L = camada(i, "b", m0), c0 = padraoLava();
  if (!MASC) { MASC = document.createElement("canvas"); MASC.width = m.width; MASC.height = m.height; } const W2 = MASC.width, H2 = MASC.height, q = MASC.getContext("2d")!;
  q.globalCompositeOperation = "source-over"; q.clearRect(0, 0, W2, H2); const tile = (sc: number, ox: number, oy: number, a: number) => { q.globalAlpha = a; const T = 512 * sc, x0 = ((ox % T) + T) % T - T, y0 = ((oy % T) + T) % T - T; for (let y = y0; y < H2; y += T) for (let x = x0; x < W2; x += T) q.drawImage(c0, x, y, T, T); };
  q.globalCompositeOperation = "lighter"; tile(0.55, t * 9, t * 4, 0.55 + 0.15 * Math.sin(t * 1.7)); tile(0.9, -t * 6, t * 7 + 130, 0.45 + 0.15 * Math.sin(t * 1.3 + 2)); q.globalAlpha = 1;
  q.globalCompositeOperation = "destination-in"; q.drawImage(m, 0, 0, W2, H2); q.globalCompositeOperation = "source-over";
  const [sx0, sy0, s] = P(cam, L.x0, L.y1, L.z), w = (L.x1 - L.x0) * s, h = (L.y1 - L.y0) * s; g.save(); g.globalCompositeOperation = "lighter"; g.globalAlpha = 0.8; g.drawImage(MASC, sx0, sy0, w, h); g.restore(); };
const carregar = async (i: number): Promise<void> => { try { await carregar0(i); } catch {} };
const carregar0 = async (i: number) => { if (PRONTA.has(i) || !SH[i] || !SH[i].set) return; const n = String(i).padStart(3, "0"); const [b, f, l] = await Promise.all([img(`placas/${n}_b.jpg`), img(`placas/${n}_f.png`), img(`placas/${n}_l.jpg`).catch(() => null)]); PRONTA.set(i, { b, f, l });
  for (const k of [...PRONTA.keys()]) if (k < i - 2) { PRONTA.delete(k); IMG.delete(`placas/${String(k).padStart(3, "0")}_b.jpg`); IMG.delete(`placas/${String(k).padStart(3, "0")}_f.png`); IMG.delete(`placas/${String(k).padStart(3, "0")}_l.jpg`); } };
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
  if (pl) { const B = camada(i, "b", pl.b), Fr = camada(i, "f", pl.f); A.A.push({ z: 1e6, d: (gg, cc) => { drawLayer(gg, cc, B); if (pl.l) lavaViva(gg, cc, i, pl.l, t); } }); A.A.push({ z: Fr.z, d: (gg, cc) => drawLayer(gg, cc, Fr) }); }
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
  const fl = LEGENDA_FALAS ? FALAS.find((x) => t >= x.t0 - 0.05 && t <= x.t1 + 0.35) : null; if (fl) { const a = clamp((t - fl.t0 + 0.05) / 0.2) * clamp((fl.t1 + 0.35 - t) / 0.25); g.save(); g.globalAlpha = a; g.font = 'italic bold 46px "DejaVu Serif", serif'; g.textAlign = "center"; g.textBaseline = "middle";
    const w = g.measureText(fl.texto).width; g.fillStyle = "rgba(12,8,6,0.62)"; g.fillRect(VW / 2 - w / 2 - 34, VH - 196, w + 68, 76); g.fillStyle = "#f4e6c4"; g.fillText("“" + fl.texto + "”", VW / 2, VH - 158); g.restore(); }
  if (t < 0.5) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.5})`; g.fillRect(0, 0, VW, VH); }
  if (t > FIM_VOZ + 1.2 && t < DUR) { g.fillStyle = `rgba(0,0,0,${clamp((t - FIM_VOZ - 1.2) / 2.5)})`; g.fillRect(0, 0, VW, VH); }
};
/** antes de desenhar o quadro t, garante as placas do plano (e já pede as do próximo) */
export const preparar = async (t: number) => { await TEX_OK; await carregarMocap(); await carregarBichos(); let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1; await carregar(i); if (i > 0 && t - SH[i].t0! < 0.2) await carregar(i - 1); carregar(i + 1); };
(globalThis as any).VP = velPasso; (globalThis as any).DUR_CLIP = duracao;
