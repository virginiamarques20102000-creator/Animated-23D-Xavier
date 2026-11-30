
// ---------------- elenco: cada personagem com um visual só dele ----------------
const lid = (t: number, i: number) => { const per = 2.4 + 1.6 * hash(i), k = Math.floor(((t + hash(i + 3) * per) % per) * 30); return k < 4 ? [0.5, 1, 1, 0.5][k] : 0; };
const O = (o: Partial<Outfit>): Outfit => ({ jacket: "#5a4a3a", pants: "#3a3028", boots: "#2a2018", ...o } as Outfit);
// --- os protagonistas ingleses ---
/** você: o aldeão da janela (o espectador dentro da história): ruivo, capuz verde-musgo, gibão mostarda */
const EDRIC = O({ jacket: "#b08a2a", pants: "#4a3a2a", hat: "hair", hair: "#b0481e", moustache: "#a8441c", belt: "#5a3a20" });
/** Osberht, rei da Nortúmbria: barba grisalha, manto roxo, aro de ouro */
const OSBERHT = O({ jacket: "#5a2a6a", pants: "#3a2a3a", boots: "#1e1418", dress: "#5a2a6a", hat: "fillet", hair: "#a8a8a8", beard: "#c8c8c8", beardLong: true, scarf: "#e8c040", fur: "#d8d0c0" });
/** Aella, o outro rei da Nortúmbria: moreno, bigode, túnica vermelha, coroa */
const AELLA = O({ jacket: "#a8282a", pants: "#3a2a24", boots: "#1e1418", hat: "crown", hair: "#2a1a12", moustache: "#2a1a12", belt: "#e8c040", sword: true });
/** Burgred, rei da Mércia: robusto, barba preta cheia, túnica verde-escura */
const BURGRED = O({ jacket: "#2a5a3a", pants: "#2a3a2a", boots: "#1a1410", hat: "crown", hair: "#141010", beard: "#141010", build: "stout", fur: "#6a4a2a", belt: "#c9a24a" });
/** Æthelred de Wessex: barba castanha, túnica azul real, aro de ouro, homem de oração */
const ETHELRED = O({ jacket: "#1e3a7a", pants: "#2a2a3a", boots: "#1a1418", dress: "#1e3a7a", hat: "fillet", hair: "#5a3a22", beard: "#5a3a22", cross: true, scarf: "#e8c040" });
/** Alfred jovem: sem barba, cabelo castanho-claro, túnica verde-azulada, espada */
const ALFRED = O({ jacket: "#1e6a6a", pants: "#3a3024", boots: "#2a1a10", hat: "hair", hair: "#8a5a2a", belt: "#c9a24a", sword: true });
/** Alfred rei: o mesmo rosto, agora com barba curta, coroa e manto de pele */
const ALFRED_REI = O({ ...ALFRED, hat: "crown", beard: "#8a5a2a", fur: "#e8e0d0", jacket: "#1e5a6a" });
/** Edmund da Ânglia Oriental: loiro, túnica branca e dourada, coroa */
const EDMUND = O({ jacket: "#efe6d0", pants: "#6a5a3a", boots: "#3a2a1a", hat: "crown", hair: "#d8b050", beard: "#d8b050", sash: "#c9a24a" });
/** Asser, o monge galês biógrafo de Alfred: capuz cinza, barba branca, pergaminho */
const ASSER = O({ jacket: "#6a6a6a", pants: "#5a5a5a", dress: "#6a6a6a", hat: "hood", cap: "#5a5a5a", beard: "#e8e8e0", belt: "#3a2a1a" });
/** bispo do batismo: mitra branca, casula dourada */
const BISPO = O({ jacket: "#e8dcc0", pants: "#e8dcc0", dress: "#f2ecdc", hat: "mitre", cap: "#f2ede0", beard: "#9a9a9a", scarf: "#c9a24a", cross: true });
// --- os vikings ---
/** Guthrum: trança loira na barba, sem elmo, manto verde, colar; depois batizado de branco */
const GUTHRUM = O({ jacket: "#3a5a2a", pants: "#3a3024", boots: "#2a1a10", hat: "hair", hair: "#e0c070", mane: "#e0c070", beard: "#e0c070", braid: true, necklace: true, fur: "#5a4030", shield: "#2a5a2a", shieldB: "#e8c040", shieldP: 4 });
const GUTHRUM_BATIZADO = O({ jacket: "#f4f0e6", pants: "#e8e0d0", boots: "#c8c0b0", dress: "#f4f0e6", hat: "hair", hair: "#e0c070", mane: "#e0c070", beard: "#e0c070", braid: true, cross: true });
/** o chefe do grande exército: elmo com óculos de ferro, juba preta, barba trançada, pele cinza, machado dinamarquês */
const CHEFE = O({ jacket: "#5a1a1a", pants: "#2a2020", boots: "#1a1210", hat: "gjermundbu", cap: "#7a828c", mane: "#141010", beard: "#141010", braid: true, fur: "#8a8a8a", shield: "#141414", shieldB: "#e8c040", shieldP: 4 });
/** o segundo chefe: ruivo, barba longa, elmo de bandas, túnica azul */
const RUIVO = O({ jacket: "#2a3a6a", pants: "#2a2a2a", boots: "#1a1410", hat: "spangen", cap: "#8a929c", mane: "#c0501e", beard: "#c0501e", beardLong: true, fur: "#6a4a2a", shield: "#e8dcc0", shieldB: "#8a1a1a", shieldP: 1 });
/** viking número i: combinação única de elmo, cabelo, barba, túnica e escudo */
const VK_JAQ = ["#6a3a2a", "#3a4a3a", "#5a4a6a", "#7a5a2a", "#2a3a4a", "#6a2a2a", "#4a4a2a", "#3a2a2a", "#5a5a5a", "#2a4a4a", "#7a3a4a", "#4a3a1a"];
const VK_CAB = ["#e0c070", "#c0501e", "#2a1a12", "#8a5a2a", "#d8d0b8", "#6a3a1a", "#a07030", "#141010"];
const VK_ESC: [string, string, number][] = [["#b8282a", "#f0e6d0", 1], ["#e8c040", "#1e2a4a", 4], ["#1e3a6a", "#e8dcc0", 2], ["#2a5a2a", "#e8c040", 3], ["#f0e6d0", "#8a1a1a", 0], ["#3a2a1a", "#c8a040", 4], ["#8a1a1a", "#141414", 1], ["#e8dcc0", "#1e3a6a", 3], ["#6a3a1a", "#e8c040", 2]];
const VIK: Outfit[] = Array.from({ length: 24 }, (_, i) => { const cab = VK_CAB[(i * 5) % VK_CAB.length], e = VK_ESC[(i * 7) % VK_ESC.length], h = ["nasal", "spangen", "gjermundbu", "hair", "spangen", "nasal"][i % 6];
  return O({ jacket: VK_JAQ[i % VK_JAQ.length], pants: ["#3a3028", "#2a2a2a", "#4a3a2a", "#3a3a4a"][i % 4], boots: "#2a1a10", hat: h, cap: ["#7a828c", "#9aa2ac", "#6a6a70", "#8a8a7a"][i % 4], hair: cab, mane: i % 3 === 2 ? undefined : cab,
    beard: i % 5 === 3 ? undefined : cab, moustache: i % 5 === 3 ? cab : undefined, braid: i % 4 === 1, beardLong: i % 4 === 2, fur: i % 3 === 0 ? ["#8a7a6a", "#5a4a3a", "#d8d0c0"][i % 3] : undefined, shield: e[0], shieldB: e[1], shieldP: e[2], belt: i % 2 ? "#3a2a1a" : undefined, build: i % 7 === 3 ? "stout" : undefined }); });
const vk = (i: number) => VIK[((i % VIK.length) + VIK.length) % VIK.length];
const ARMA_VK = (i: number): Prop => (["axe", "sword", "spear", "daneaxe", "axe", "sword"] as const).map((k) => [k, 0] as [string, number])[((i % 6) + 6) % 6] as Prop;
// --- soldados ingleses (o fyrd): elmos simples, escudos com cruz ou dragão de Wessex ---
const ING: Outfit[] = Array.from({ length: 16 }, (_, i) => O({ jacket: ["#6a5a3a", "#4a5a6a", "#7a6a4a", "#5a3a3a", "#3e5a44", "#8a6a4a", "#5a4a6a", "#4a4a3a"][i % 8], pants: "#3a3028", boots: "#2a2018",
  hat: ["nasal", "hair", "spangen", "hood"][i % 4], cap: ["#8a929c", "#5a4a30", "#9aa2ac", "#5a6a3a"][i % 4], hair: ["#3a2a1e", "#6a4a2a", "#2a2420", "#9a6a3a"][i % 4], beard: i % 3 === 0 ? ["#3a2a1e", "#6a4a2a"][i % 2] : undefined, moustache: i % 3 === 1 ? "#4a3020" : undefined,
  shield: ["#e8dcc0", "#2a3a7a", "#8a1a1a", "#e8c040"][i % 4], shieldB: ["#8a1a1a", "#e8c040", "#e8dcc0", "#2a3a7a"][i % 4], shieldP: [3, 0, 2, 1][i % 4], belt: "#4a3020" }));
const ing = (i: number) => ING[((i % ING.length) + ING.length) % ING.length];
// --- aldeões, monges, crianças ---
const ALD: Outfit[] = Array.from({ length: 14 }, (_, i) => { const j = ["#6a5040", "#4a5a6a", "#7a6a3a", "#5a3a3a", "#3e5a44", "#8a6a4a", "#5a4a6a", "#7a4a2a", "#4a4a3a", "#6a3a2a", "#8a7a5a", "#3a4a5a", "#7a5a5a", "#5a6a4a"][i];
  if (i % 3 === 1) return O({ jacket: j, pants: j, dress: j, hat: "hood", cap: ["#efe8da", "#d8cfbe", "#e8e0cc", "#c8b898"][i % 4] });
  if (i === 5 || i === 11) return O({ jacket: j, dress: j, hat: "hood", cap: "#e8e0cc", build: "kid" });
  if (i === 8 || i === 13) return O({ jacket: j, hat: "hair", hair: ["#6a4a2a", "#d8b050"][i % 2], build: "kid" });
  return O({ jacket: j, hat: i % 2 ? "hair" : "hood", hair: ["#3a2a1e", "#6a4a2a", "#2a2420", "#a07030"][i % 4], cap: ["#5a6a3a", "#7a3a2a", "#4a4a6a"][i % 3], beard: i % 4 === 0 ? "#3a2a1e" : undefined, moustache: i === 7 ? "#3a2a1e" : undefined, build: i === 10 ? "stout" : undefined }); });
const ald = (i: number) => ALD[((i % ALD.length) + ALD.length) % ALD.length];
const MONGE = (i: number) => O({ jacket: ["#2a2420", "#5a4030", "#6a6a6a", "#1a1a22"][i % 4], pants: "#2a2420", dress: ["#2a2420", "#5a4030", "#6a6a6a", "#1a1a22"][i % 4], hat: "hood", cap: ["#2a2420", "#5a4030", "#5a5a5a", "#1a1a22"][i % 4], belt: "#e8dcc0", beard: i % 2 ? "#8a8a8a" : undefined });
type Prop = FrontOpts["prop"];

// ---------------- objetos 2D (cartões) ----------------
const SP = (key: string, w: number, h: number, ppm: number, paint: Sprite["paint"]): Sprite => ({ key, w, h, ppm, paint });
const cavaloSP = (cor0: string, crina: string, sela: string, k: string) => SP("cavalo" + k, 2.6, 2.1, 180, (W) => {
  for (const [x, d] of [[-0.6, 0.1], [0.5, 0.1]] as [number, number][]) W.line([[x + d, 0.95], [x + d + 0.05, 0.05]], 7, shade2(cor0, 0.7));
  W.ell(0, 1.15, 0.78, 0.36, cor0, 3); W.poly([[0.55, 1.25], [0.95, 1.85], [1.15, 1.8], [0.85, 1.15]], cor0, 3); W.ell(1.12, 1.78, 0.22, 0.13, cor0, 3);
  W.poly([[0.62, 1.42], [0.92, 1.96], [0.78, 1.5]], crina, 2); W.line([[-0.78, 1.25], [-1.05, 0.7]], 5, crina);
  for (const x of [-0.5, 0.42]) W.line([[x, 0.95], [x, 0.05]], 7, cor0); W.rect(-0.3, 1.38, 0.6, 0.16, sela, 2); W.ell(1.2, 1.82, 0.03, 0.03, "#121118", 0); });
const shade2 = (c: string, k: number) => { const n = parseInt(c.slice(1), 16), r = Math.round(((n >> 16) & 255) * k), g = Math.round(((n >> 8) & 255) * k), b = Math.round((n & 255) * k); return `rgb(${r},${g},${b})`; };
const CAVALOS = [cavaloSP("#7a5034", "#2a1a10", "#8a1a1a", "a"), cavaloSP("#3a2a22", "#141010", "#2a3a6a", "b"), cavaloSP("#c8b8a0", "#e8e0d0", "#6a3a1a", "c"), cavaloSP("#9a6a3a", "#e8d8b0", "#2a5a2a", "d"), cavaloSP("#5a5a5a", "#2a2a2a", "#c9a24a", "e")];
const SPR = {
  ouro: SP("ouro", 1.4, 0.9, 300, (W) => { W.rect(-0.55, 0, 1.1, 0.5, "#6a4426", 2.5); W.rect(-0.55, 0.42, 1.1, 0.1, "#c9a24a", 2); for (let i = 0; i < 14; i++) W.ell(-0.42 + hash(i) * 0.84, 0.55 + hash(i * 3) * 0.2, 0.08, 0.05, "#ffd24a", 1.2); W.ell(-0.1, 0.72, 0.1, 0.1, "#e8c040", 1.5); }),
  calice: SP("calice", 0.5, 0.6, 500, (W) => { W.poly([[-0.14, 0.52], [0.14, 0.52], [0.1, 0.34], [0.03, 0.3], [0.03, 0.08], [0.12, 0.02], [-0.12, 0.02], [-0.03, 0.08], [-0.03, 0.3], [-0.1, 0.34]], "#e8c040", 2); W.ell(0, 0.43, 0.03, 0.03, "#c0283a", 1); }),
  cruzOuro: SP("cruzOuro", 0.6, 0.9, 400, (W) => { W.rect(-0.05, 0, 0.1, 0.8, "#e8c040", 2); W.rect(-0.25, 0.52, 0.5, 0.1, "#e8c040", 2); W.ell(0, 0.57, 0.05, 0.05, "#c0283a", 1); }),
  livro: SP("cronica", 1.8, 1.0, 400, (W) => { W.poly([[-0.8, 0.05], [0, 0.0], [0.8, 0.05], [0.8, 0.9], [0, 0.85], [-0.8, 0.9]], "#efe4c4", 2.5); W.line([[0, 0], [0, 0.85]], 2.5, "#8a7a5a");
    for (let k = 0; k < 10; k++) { W.line([[-0.7, 0.74 - k * 0.065], [-0.08, 0.74 - k * 0.065]], 1.2, "#5a4a3a"); W.line([[0.08, 0.74 - k * 0.065], [k === 4 ? 0.4 : 0.7, 0.74 - k * 0.065]], 1.2, "#5a4a3a"); }
    W.rect(-0.7, 0.62, 0.18, 0.2, "#8a2a22", 1); W.text("DCCCLXV", 0.4, 0.42, 0.09, "#8a2a22"); }),
  estandarteCorvo: SP("estCorvo", 1.4, 3.6, 220, (W) => { W.line([[-0.55, 0], [-0.55, 3.5]], 6, "#5a3a22"); W.poly([[-0.55, 3.4], [0.6, 3.4], [0.45, 2.9], [0.6, 2.4], [-0.55, 2.4]], "#e8dcc0", 2.5);
    W.poly([[-0.4, 2.9], [-0.1, 3.15], [0.15, 3.05], [0.35, 3.2], [0.25, 2.95], [0.05, 2.75], [-0.25, 2.7]], "#141010", 1.5); }),
  estandarteDragao: SP("estDragao", 1.6, 3.8, 220, (W) => { W.line([[-0.6, 0], [-0.6, 3.7]], 6, "#5a3a22"); W.poly([[-0.6, 3.6], [0.7, 3.6], [0.7, 2.5], [0.05, 2.2], [-0.6, 2.5]], "#a8282a", 2.5);
    W.poly([[-0.35, 2.75], [-0.1, 3.3], [0.15, 3.05], [0.45, 3.35], [0.35, 2.85], [0.05, 2.65]], "#e8c040", 1.5); }),
  cruzMadeira: SP("cruzMad", 1.2, 2.6, 220, (W) => { W.rect(-0.08, 0, 0.16, 2.5, "#5a3a24", 2.5); W.rect(-0.5, 1.7, 1.0, 0.16, "#5a3a24", 2.5); }),
  flecha: SP("flecha", 1.2, 0.2, 400, (W) => { W.line([[-0.5, 0.1], [0.45, 0.1]], 2.5, "#6a4a2a"); W.poly([[0.45, 0.05], [0.58, 0.1], [0.45, 0.15]], "#9aa2ac", 1); W.poly([[-0.5, 0.1], [-0.6, 0.18], [-0.42, 0.1], [-0.6, 0.02]], "#e8e0d0", 1); }),
  mesa: SP("mesa", 3.6, 1.0, 200, (W) => { W.rect(-1.7, 0.72, 3.4, 0.1, "#6e4a2c", 2.5); W.rect(-1.6, 0, 3.2, 0.74, "#4a3020", 2.5); W.poly([[-0.5, 0.82], [0.4, 0.82], [0.5, 0.86], [-0.4, 0.86]], "#f3eee0", 1.5); W.ell(0.9, 0.86, 0.12, 0.05, "#e8c040", 1.5); }),
  trono: SP("trono", 1.6, 2.4, 220, (W) => { W.rect(-0.6, 0, 1.2, 0.55, "#5a3a22", 2.5); W.rect(-0.62, 0.5, 1.24, 1.7, "#6a2a1a", 2.5); W.ell(-0.62, 2.2, 0.12, 0.12, "#e8c040", 2); W.ell(0.62, 2.2, 0.12, 0.12, "#e8c040", 2); }),
  arado: SP("arado", 2.4, 1.0, 220, (W) => { W.line([[-1.0, 0.9], [0.4, 0.2], [1.0, 0.05]], 5, "#6a4a2a"); W.poly([[0.7, 0.0], [1.1, 0.0], [1.0, 0.22]], "#7a828c", 2); W.line([[-1.0, 0.9], [-1.1, 0.55]], 4, "#6a4a2a"); }),
  ovelha: SP("ovelha", 1.2, 0.9, 260, (W) => { for (const x of [-0.25, 0.2]) W.line([[x, 0.35], [x, 0.02]], 4, "#2a2420"); W.ell(0, 0.5, 0.42, 0.26, "#efe8da", 2.5); W.ell(0.42, 0.58, 0.14, 0.11, "#2a2420", 2); }),
  peixe: SP("peixe", 0.8, 0.3, 400, (W) => { W.ell(0, 0.15, 0.28, 0.09, "#9aaab8", 1.5); W.poly([[-0.28, 0.15], [-0.4, 0.25], [-0.4, 0.05]], "#9aaab8", 1.5); }),
  janela: null as any,
};

// ---------------- vida: ninguém fica parado ----------------
type Item = { z: number; d: (g: CanvasRenderingContext2D, c: Cam) => void };
type Ctx2 = CanvasRenderingContext2D;
const vida = (t: number, id: number, f: FrontOpts): FrontOpts => {
  if ((f as any).parado || f.mode === "fall" || f.mode === "sit") return f;
  const s = hash(id) * 6.28, r = 0.7 + hash(id + 2) * 0.6;
  return { tilt: Math.sin(t * 0.9 * r + s) * 2.2, headTilt: Math.sin(t * 0.7 * r + s * 2) * 5, hip: Math.sin(t * 0.5 * r + s) * 1.5,
    look: (f.look ?? 0) + Math.sin(t * 0.43 * r + s) * 0.25, armB: Math.sin(t * 0.8 * r + s) * 0.18, ...f,
    ...(f.tilt !== undefined ? { tilt: f.tilt + Math.sin(t * 0.9 * r + s) * 1.5 } : {}), ...(f.headTilt !== undefined ? { headTilt: f.headTilt + Math.sin(t * 0.7 * r + s * 2) * 3 } : {}) };
};
/** fala: gestos de quem conversa (mão sobe e desce, cabeça acompanha) */
const fala = (t: number, id: number, k = 1): FrontOpts => { const s = hash(id + 5) * 6.28; return { wave: Math.sin(t * 2.3 + s) > 0.2 ? 0.2 + 0.5 * k * Math.abs(Math.sin(t * 3.1 + s)) : undefined, armB: 0.3 * k * Math.sin(t * 1.9 + s), headTilt: 6 * Math.sin(t * 2.6 + s) }; };
/** golpe de arma: sobe e desce a arma no ritmo do id */
const golpe = (t: number, id: number, vel = 1.6): number => { const s = hash(id + 9) * 6.28, v = Math.sin(t * vel * 3.2 + s); return v > 0.3 ? 0.05 : 0.2 + 0.8 * clamp(-v); };
class Sc {
  A: Item[] = []; fr: ((g: Ctx2, c: Cam) => void)[] = [];
  constructor(public t: number) {}
  p(o: Outfit, id: number, x: number, z: number, f: FrontOpts = {}, ex: Partial<Act> = {}) { const t = this.t, ff = vida(t, id, f); this.A.push({ z, d: (g, c) => drawAct(g, c, { o, id, x, z, f: { mode: "stand", blink: lid(t, id), ...ff }, ...ex }) }); }
  andar(o: Outfit, id: number, x0: number, z0: number, x1: number, z1: number, t0: number, dur: number, f: FrontOpts = {}, ex: Partial<Act> = {}) {
    const k = clamp((this.t - t0) / dur), x = lerp(x0, x1, k), z = lerp(z0, z1, k), dd = Math.hypot(x1 - x0, z1 - z0) * k;
    if (Math.abs(x1 - x0) > Math.abs(z1 - z0) * 1.5 && k > 0 && k < 1) this.lado(o, id, x, z, (x1 - x0) / dur, ex);
    else this.p(o, id, x, z, { mode: k > 0 && k < 1 ? "stroll" : "stand", phase: ((dd / 1.4) % 1 + 1) % 1, ...f }, ex);
  }
  lado(o: Outfit, id: number, x: number, z: number, v: number, ex: Partial<Act> = {}) { const t = this.t, ph = Math.round((((Math.abs(v) * t) / 1.6 + hash(id)) % 1) * 24) / 24; this.A.push({ z, d: (g, c) => drawAct(g, c, { o, id, x, z, side: true, flip: v < 0, s: { mode: "march", phase: ph, stride: Math.min(1, Math.abs(v) / 1.5), blink: lid(t, id) }, ...ex }) }); }
  s(sp: Sprite, x: number, y: number, z: number, o: Parameters<typeof drawSprite>[6] = {}) { this.A.push({ z, d: (g, c) => drawSprite(g, c, sp, x, y, z, o) }); }
  fx(z: number, d: (g: Ctx2, c: Cam) => void) { this.A.push({ z, d }); }
  frente(d: (g: Ctx2, c: Cam) => void) { this.fr.push(d); }
  /** cavaleiro: cavalo de lado + o boneco montado (sentado) */
  cavaleiro(o: Outfit, id: number, x: number, z: number, v = 0, cav = 0, f: FrontOpts = {}) { const t = this.t, bob = v ? Math.abs(Math.sin(t * 7 + id)) * 0.08 : 0, flip = v < 0;
    this.s(CAVALOS[((cav % 5) + 5) % 5], x, bob * 0.5, z + 0.02, { flip }); this.p(o, id, x + (flip ? 0.05 : -0.05), z, { mode: "sit", ...f }, { y: 0.95 + bob, sc: 0.95 }); }
  /** grupo de guerreiros: vikings ou ingleses, com armas e escudos; k = fúria (0 parado, 1 atacando) */
  tropa(lado: "vk" | "ing", n: number, x0: number, x1: number, z0: number, z1: number, seed: number, k = 0, f: (i: number) => FrontOpts = () => ({}), ex: Partial<Act> = {}) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 7.1)), z = lerp(z0, z1, hash(seed + i * 3.7)), id = 600 + seed + i, o = lado === "vk" ? vk(i + seed) : ing(i + seed);
      const arma: Prop = lado === "vk" ? ARMA_VK(i + seed) : (i % 3 === 2 ? ["sword", 0] : ["spear", 0.2]) as Prop;
      const ar = Array.isArray(arma) ? [arma[0], k ? golpe(this.t, id) * k : (arma[0] === "spear" ? 0.15 : 0.55)] as Prop : arma;
      this.p(o, id, x, z, { prop: ar, expr: k > 0.5 ? "shout" : "stern", look: 0, ...f(i) }, ex); }
  }
  multidão(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, f: (i: number) => FrontOpts = () => ({}), ex: Partial<Act> = {}) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 7.1)), z = lerp(z0, z1, hash(seed + i * 3.7)); this.p(ald(i + seed), 200 + i + seed, x, z, { look: Math.sin(i) * 0.6, ...f(i) }, ex); }
  }
  monges(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, f: (i: number) => FrontOpts = () => ({})) { for (let i = 0; i < n; i++) this.p(MONGE(i + seed), 400 + seed + i, lerp(x0, x1, hash(seed + i * 7.1)), lerp(z0, z1, hash(seed + i * 3.7)), { ...f(i) }); }
}
