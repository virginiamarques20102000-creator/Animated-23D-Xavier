
// ---------------- elenco: cada personagem com um visual só dele ----------------
const lid = (t: number, i: number) => { const per = 2.4 + 1.6 * hash(i), k = Math.floor(((t + hash(i + 3) * per) % per) * 30); return k < 4 ? [0.5, 1, 1, 0.5][k] : 0; };
const O = (o: Partial<Outfit>): Outfit => ({ jacket: "#5a4a3a", pants: "#3a3028", boots: "#2a2018", ...o } as Outfit);
// --- os protagonistas ingleses ---
/** você: o aldeão da janela (o espectador dentro da história): ruivo, capuz verde-musgo, gibão mostarda */
const EDRIC = O({ cara: { olho: 1.1, vao: 1.0, sob: 1.1, nariz: 2, sardas: true, cicatriz: 0, rugas: 0, unida: false }, jacket: "#b08a2a", pants: "#4a3a2a", hat: "hair", hair: "#b0481e", moustache: "#a8441c", belt: "#5a3a20" });
/** Osberht, rei da Nortúmbria: barba grisalha, manto roxo, aro de ouro */
const OSBERHT = O({ cara: { olho: 0.85, sob: 1.5, sobI: 2, nariz: 4, rugas: 2, olheira: true, cicatriz: 0 }, jacket: "#5a2a6a", pants: "#3a2a3a", boots: "#1e1418", dress: "#5a2a6a", hat: "fillet", hair: "#a8a8a8", beard: "#c8c8c8", beardLong: true, scarf: "#e8c040", fur: "#d8d0c0" });
/** Aella, o outro rei da Nortúmbria: moreno, bigode, túnica vermelha, coroa */
const AELLA = O({ cara: { olho: 1.0, vao: 1.12, sob: 1.2, sobI: -2, nariz: 1, cicatriz: 2, rugas: 0 }, jacket: "#a8282a", pants: "#3a2a24", boots: "#1e1418", hat: "crown", hair: "#2a1a12", moustache: "#2a1a12", belt: "#e8c040", sword: true });
/** Burgred, rei da Mércia: robusto, barba preta cheia, túnica verde-escura */
const BURGRED = O({ cara: { olho: 0.8, sob: 1.6, unida: true, nariz: 3, rugas: 1, cicatriz: 0 }, jacket: "#2a5a3a", pants: "#2a3a2a", boots: "#1a1410", hat: "crown", hair: "#141010", beard: "#141010", build: "stout", fur: "#6a4a2a", belt: "#c9a24a" });
/** Æthelred de Wessex: barba castanha, túnica azul real, aro de ouro, homem de oração */
const ETHELRED = O({ cara: { olho: 0.95, sob: 0.9, sobI: -1, nariz: 1, rugas: 1, olheira: true, cicatriz: 0 }, jacket: "#1e3a7a", pants: "#2a2a3a", boots: "#1a1418", dress: "#1e3a7a", hat: "fillet", hair: "#5a3a22", beard: "#5a3a22", cross: true, scarf: "#e8c040" });
/** Alfred jovem: sem barba, cabelo castanho-claro, túnica verde-azulada, espada */
const ALFRED = O({ cara: { olho: 1.18, vao: 0.95, sob: 0.85, nariz: 0, rugas: 0, cicatriz: 0, sardas: false, pupila: 1 }, jacket: "#1e6a6a", pants: "#3a3024", boots: "#2a1a10", hat: "hair", hair: "#8a5a2a", belt: "#c9a24a", sword: true });
/** Alfred rei: o mesmo rosto, agora com barba curta, coroa e manto de pele */
const ALFRED_REI = O({ ...ALFRED, hat: "crown", beard: "#8a5a2a", fur: "#e8e0d0", jacket: "#1e5a6a" });
/** Edmund da Ânglia Oriental: loiro, túnica branca e dourada, coroa */
const EDMUND = O({ cara: { olho: 1.05, vao: 1.05, sob: 0.8, nariz: 1, rugas: 0, cicatriz: 0, pupila: 1 }, jacket: "#efe6d0", pants: "#6a5a3a", boots: "#3a2a1a", hat: "crown", hair: "#d8b050", beard: "#d8b050", sash: "#c9a24a" });
/** Asser, o monge galês biógrafo de Alfred: capuz cinza, barba branca, pergaminho */
const ASSER = O({ cara: { olho: 0.75, sob: 1.3, sobI: 2, nariz: 4, rugas: 2, olheira: true, cicatriz: 0 }, jacket: "#6a6a6a", pants: "#5a5a5a", dress: "#6a6a6a", hat: "hood", cap: "#5a5a5a", beard: "#e8e8e0", belt: "#3a2a1a" });
/** bispo do batismo: mitra branca, casula dourada */
const BISPO = O({ cara: { olho: 0.9, sob: 1.0, nariz: 2, rugas: 1, cicatriz: 0 }, jacket: "#e8dcc0", pants: "#e8dcc0", dress: "#f2ecdc", hat: "mitre", cap: "#f2ede0", beard: "#9a9a9a", scarf: "#c9a24a", cross: true });
Object.assign(OSBERHT, { cloak: "#3a1a4a" }); Object.assign(AELLA, { cloak: "#4a1010" }); Object.assign(BURGRED, { cloak: "#1a3a22" }); Object.assign(ETHELRED, { cloak: "#14244a" }); Object.assign(ALFRED_REI, { cloak: "#7a1a1a" }); Object.assign(EDMUND, { cloak: "#c8b070" });
// --- os vikings ---
/** Guthrum: trança loira na barba, sem elmo, manto verde, colar; depois batizado de branco */
const GUTHRUM = O({ cara: { olho: 0.9, vao: 1.1, sob: 1.3, sobI: 1, nariz: 4, cicatriz: 1, rugas: 0 }, jacket: "#3a5a2a", pants: "#3a3024", boots: "#2a1a10", hat: "hair", hair: "#e0c070", mane: "#e0c070", beard: "#e0c070", braid: true, necklace: true, fur: "#5a4030", shield: "#2a5a2a", shieldB: "#e8c040", shieldP: 4 });
const GUTHRUM_BATIZADO = O({ cara: { olho: 0.9, vao: 1.1, sob: 1.3, sobI: 1, nariz: 4, cicatriz: 1, rugas: 0 }, jacket: "#f4f0e6", pants: "#e8e0d0", boots: "#c8c0b0", dress: "#f4f0e6", hat: "hair", hair: "#e0c070", mane: "#e0c070", beard: "#e0c070", braid: true, cross: true });
/** o chefe do grande exército: elmo com óculos de ferro, juba preta, barba trançada, pele cinza, machado dinamarquês */
const CHEFE = O({ cara: { olho: 0.8, sob: 1.7, sobI: 3, nariz: 4, cicatriz: 2, pintura: "rgba(30,40,80,0.6)", rugas: 1 }, jacket: "#5a1a1a", pants: "#2a2020", boots: "#1a1210", hat: "gjermundbu", cap: "#7a828c", mane: "#141010", beard: "#141010", braid: true, fur: "#8a8a8a", shield: "#141414", shieldB: "#e8c040", shieldP: 4 });
/** o segundo chefe: ruivo, barba longa, elmo de bandas, túnica azul */
const RUIVO = O({ cara: { olho: 1.0, sob: 1.2, nariz: 3, sardas: true, cicatriz: 1, rugas: 0 }, jacket: "#2a3a6a", pants: "#2a2a2a", boots: "#1a1410", hat: "spangen", cap: "#8a929c", mane: "#c0501e", beard: "#c0501e", beardLong: true, fur: "#6a4a2a", shield: "#e8dcc0", shieldB: "#8a1a1a", shieldP: 1 });
/** viking número i: combinação única de elmo, cabelo, barba, túnica e escudo */
// --- figurantes: cada id gera um visual próprio (nada de cópias) ---
const PELE = ["#ffe2c2", "#f5c9a0", "#ecd0b6", "#f2d2b0", "#e8bf98", "#fbe0c8", "#d9a880", "#f0c8a8"];
const CABELO = ["#e0c070", "#c0501e", "#2a1a12", "#8a5a2a", "#d8d0b8", "#6a3a1a", "#a07030", "#141010", "#5a4a3a", "#b88a4a", "#7a2a10", "#9a9a9a"];
const pega = <T,>(a: T[], id: number, k: number) => a[Math.floor(hash(id * 3.17 + k * 11.3) * a.length)];
const VK_ESC: [string, string, number][] = [["#b8282a", "#f0e6d0", 1], ["#e8c040", "#1e2a4a", 4], ["#1e3a6a", "#e8dcc0", 2], ["#2a5a2a", "#e8c040", 3], ["#f0e6d0", "#8a1a1a", 0], ["#3a2a1a", "#c8a040", 4], ["#8a1a1a", "#141414", 1], ["#e8dcc0", "#1e3a6a", 3], ["#6a3a1a", "#e8c040", 2], ["#141414", "#c0c0c0", 0], ["#4a6a8a", "#f0e6d0", 1]];
const vkGen = (id: number): Outfit => { const r = (k: number) => hash(id * 7.31 + k * 1.93), cab = pega(CABELO, id, 1), e = pega(VK_ESC, id, 2), h = pega(["nasal", "spangen", "gjermundbu", "hair", "spangen", "nasal", "hood", "hair"], id, 3);
  return O({ jacket: pega(["#6a3a2a", "#3a4a3a", "#5a4a6a", "#7a5a2a", "#2a3a4a", "#6a2a2a", "#4a4a2a", "#3a2a2a", "#5a5a5a", "#2a4a4a", "#7a3a4a", "#4a3a1a", "#6a5a3a", "#3a3a5a"], id, 4), pants: pega(["#3a3028", "#2a2a2a", "#4a3a2a", "#3a3a4a", "#5a4a30"], id, 5), boots: "#2a1a10",
    hat: h, cap: pega(["#7a828c", "#9aa2ac", "#6a6a70", "#8a8a7a", "#5a5a50"], id, 6), hair: cab, mane: r(7) < 0.65 ? cab : undefined, beard: r(8) < 0.82 ? cab : undefined, moustache: r(8) >= 0.82 ? cab : undefined, braid: r(9) < 0.3, beardLong: r(10) < 0.35,
    fur: r(11) < 0.4 ? pega(["#8a7a6a", "#5a4a3a", "#d8d0c0", "#3a3028"], id, 12) : undefined, cloak: r(13) < 0.3 ? pega(["#4a2a1a", "#2a2a3a", "#5a1a1a", "#3a4a2a"], id, 14) : undefined, shield: e[0], shieldB: e[1], shieldP: e[2], belt: r(15) < 0.6 ? "#3a2a1a" : undefined,
    skin: pega(PELE, id, 16), build: r(17) < 0.15 ? "stout" : undefined, cara: { pintura: r(18) < 0.1 ? "rgba(30,40,80,0.55)" : null, tapaolho: r(19) < 0.04 } }); };
const ingGen = (id: number): Outfit => { const r = (k: number) => hash(id * 5.71 + k * 2.37), cab = pega(CABELO, id, 21);
  return O({ jacket: pega(["#6a5a3a", "#4a5a6a", "#7a6a4a", "#5a3a3a", "#3e5a44", "#8a6a4a", "#5a4a6a", "#4a4a3a", "#6a6a5a", "#3a4a5a", "#7a4a3a"], id, 22), pants: pega(["#3a3028", "#4a4038", "#2a2a2a", "#5a4a3a"], id, 23), boots: "#2a2018",
    hat: pega(["nasal", "hair", "spangen", "hood", "hair", "nasal"], id, 24), cap: pega(["#8a929c", "#5a4a30", "#9aa2ac", "#5a6a3a", "#6a3a2a"], id, 25), hair: cab, beard: r(26) < 0.4 ? cab : undefined, moustache: r(26) >= 0.4 && r(27) < 0.5 ? cab : undefined,
    shield: pega(["#e8dcc0", "#2a3a7a", "#8a1a1a", "#e8c040", "#3a5a3a", "#6a4a2a"], id, 28), shieldB: pega(["#8a1a1a", "#e8c040", "#e8dcc0", "#2a3a7a"], id, 29), shieldP: Math.floor(r(30) * 4), belt: "#4a3020", skin: pega(PELE, id, 31), build: r(32) < 0.15 ? "stout" : undefined }); };
const aldGen = (id: number): Outfit => { const r = (k: number) => hash(id * 4.13 + k * 3.07), j = pega(["#6a5040", "#4a5a6a", "#7a6a3a", "#5a3a3a", "#3e5a44", "#8a6a4a", "#5a4a6a", "#7a4a2a", "#4a4a3a", "#6a3a2a", "#8a7a5a", "#3a4a5a", "#7a5a5a", "#5a6a4a", "#9a8a6a"], id, 41), cab = pega(CABELO, id, 42);
  const mulher = r(43) < 0.45, crianca = r(44) < 0.16;
  if (mulher) return O({ jacket: j, pants: j, dress: j, hat: r(45) < 0.6 ? "hood" : "longhair", cap: pega(["#efe8da", "#d8cfbe", "#e8e0cc", "#c8b898", "#a8b8c8"], id, 46), hair: cab, skin: pega(PELE, id, 47), build: crianca ? "kid" : undefined, belt: r(48) < 0.5 ? "#5a3a20" : undefined });
  return O({ jacket: j, pants: pega(["#3a3028", "#4a4038", "#5a4a3a"], id, 49), hat: pega(["hair", "hood", "hair", "cap"], id, 50), hair: cab, cap: pega(["#5a6a3a", "#7a3a2a", "#4a4a6a", "#6a5a3a"], id, 51), beard: !crianca && r(52) < 0.45 ? cab : undefined, moustache: !crianca && r(53) < 0.25 ? cab : undefined,
    skin: pega(PELE, id, 54), build: crianca ? "kid" : r(55) < 0.15 ? "stout" : undefined, belt: r(56) < 0.5 ? "#5a3a20" : undefined }); };
const vk = (i: number) => vkGen(i + 1000), ing = (i: number) => ingGen(i + 2000), ald = (i: number) => aldGen(i + 3000);
const ARMA_VK = (i: number): Prop => (["axe", "sword", "spear", "daneaxe", "axe", "sword"] as const).map((k) => [k, 0] as [string, number])[((i % 6) + 6) % 6] as Prop;
const MONGE = (i: number) => O({ jacket: ["#2a2420", "#5a4030", "#6a6a6a", "#1a1a22", "#4a3a2a"][i % 5], pants: "#2a2420", dress: ["#2a2420", "#5a4030", "#6a6a6a", "#1a1a22", "#4a3a2a"][i % 5], hat: "hood", cap: ["#2a2420", "#5a4030", "#5a5a5a", "#1a1a22", "#4a3a2a"][i % 5], belt: "#e8dcc0", beard: i % 2 ? pega(CABELO, i, 61) : undefined, skin: pega(PELE, i, 62) });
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

// ---------------- cena: todo mundo se move com captura de movimento ----------------
type Item = { z: number; d: (g: CanvasRenderingContext2D, c: Cam) => void };
type Ctx2 = CanvasRenderingContext2D;
/** fala: gestos de quem conversa */
const fala = (t: number, id: number, k = 1): FrontOpts => ({ fala: k } as any);
/** golpe (compatibilidade): ritmo de ataque */
const golpe = (t: number, id: number, vel = 1.6): number => { const s = hash(id + 9) * 6.28, v = Math.sin(t * vel * 3.2 + s); return v > 0.3 ? 0.05 : 0.2 + 0.8 * clamp(-v); };
const ARMAS: Record<string, Arma> = { sword: "sword", axe: "axe", daneaxe: "daneaxe", spear: "spear", torch: "torch", flag: "spear", scroll: "scroll", bag: "bag", saco: "bag", crucifix: "crucifix", bow: "bow" };
/** boca que mexe enquanto o personagem fala (falas gravadas) */
const FALAS: { t0: number; t1: number; quem: number; texto: string }[] = FALAS_J as any;
const falando = (id: number, t: number) => FALAS.some((f) => f.quem === id && t >= f.t0 && t <= f.t1);
class Sc {
  A: Item[] = []; fr: ((g: Ctx2, c: Cam) => void)[] = []; bichos: Animal[] = [];
  constructor(public t: number) {}
  /** boneco animado (direto) */
  b(bn: Partial<Boneco> & { o: Outfit; id: number; x: number; z: number; clip: string }) { const t = this.t, fal = falando(bn.id, t);
    const full: Boneco = { t: t + hash(bn.id) * 7, blink: lid(t, bn.id), ...bn, expr: fal ? (Math.floor(t * 8 + bn.id) % 2 ? "shout" : (bn.expr === "shout" ? "stern" : bn.expr ?? "neutral")) : bn.expr } as Boneco;
    if (fal && bn.clip.startsWith("Idle_Loop")) full.clip = "Idle_Talking_Loop";
    this.A.push({ z: bn.z, d: (g, c) => desenhaBoneco(g, c, full) }); }
  /** compatível com o desenho antigo: escolhe a animação pelas opções */
  p(o: Outfit, id: number, x: number, z: number, f: FrontOpts = {}, ex: Partial<Act> = {}) {
    const ff = f as any, prop = Array.isArray(f.prop) ? f.prop[0] : f.prop, arma = prop ? ARMAS[prop as string] ?? null : null, come = prop === "taca" || prop === "coxa" || prop === "chifre";
    let clip = "Idle_Loop", t: number | undefined, loop = true, deitado = 0;
    if (f.mode === "sit") clip = ff.fala ? "Sitting_Talking_Loop" : "Sitting_Idle_Loop";
    else if (f.mode === "fall") { clip = "Death01"; t = 2.37; loop = false; deitado = 1; }
    else if (ff.reza) clip = "Fixing_Kneeling";
    else if (f.crouch && f.crouch > 0.5) clip = "Crouch_Idle_Loop";
    else if (come) clip = "Consume";
    else if (ff.fala) clip = "Idle_Talking_Loop";
    else if (f.wave !== undefined && f.wave > 0.6 && !arma) clip = hash(id) < 0.5 ? "Yes" : "Idle_Rail_Call";
    else if (f.expr === "fear" || f.expr === "shock") clip = hash(id) < 0.5 ? "Idle_No_Loop" : "Idle_Loop";
    else if (arma === "sword" || arma === "axe" || arma === "daneaxe") clip = o.shield ? "Idle_Shield_Loop" : "Sword_Idle";
    else if (arma === "torch") clip = "Idle_Torch_Loop";
    else if (!arma && (f.expr === "stern" || f.expr === "neutral") && hash(id + 4) < 0.3) clip = "Idle_FoldArms_Loop";
    const giro = (f.look ?? 0) * 0.7 + (f.facing === -1 ? -0.9 : f.facing === 1 ? 0.9 : 0);
    this.b({ o, id, x, z, y: ex.y, clip, ...(t !== undefined ? { t, loop } : {}), deitado, giro, expr: f.expr, arma, escudo: !!o.shield && (arma === "sword" || arma === "axe" || arma === "spear"), esc: ex.sc });
  }
  /** caminhada contínua de (x0,z0) a (x1,z1) entre t0 e t0+dur (sem teleporte) */
  andar(o: Outfit, id: number, x0: number, z0: number, x1: number, z1: number, t0: number, dur: number, f: FrontOpts = {}, ex: Partial<Act> = {}) {
    const k = clamp((this.t - t0) / dur), x = lerp(x0, x1, k), z = lerp(z0, z1, k), anda = k > 0 && k < 1, giro = Math.atan2(x1 - x0, -(z1 - z0));
    const prop = Array.isArray(f.prop) ? f.prop[0] : null;
    this.b({ o, id, x, z, clip: anda ? (dur / Math.hypot(x1 - x0, z1 - z0) < 0.45 ? "Jog_Fwd_Loop" : "Walk_Loop") : "Idle_Loop", giro: anda ? giro : (f.look ?? 0) * 0.7, expr: f.expr, arma: prop ? ARMAS[prop as string] ?? null : null, esc: ex.sc });
  }
  /** fila andando de lado com velocidade v (m/s), sem saltos: cada um parte de x0 + i*esp */
  fila(lado: "vk" | "ing" | "ald", n: number, x0: number, z0: number, v: number, t0: number, seed: number, esp = 1.7, f: (i: number) => Partial<Boneco> = () => ({})) {
    for (let i = 0; i < n; i++) { const id = 600 + seed + i, o = lado === "vk" ? vkGen(id) : lado === "ing" ? ingGen(id) : aldGen(id), x = x0 - Math.sign(v) * i * esp + v * (this.t - t0);
      this.b({ o, id, x, z: z0 + (i % 2) * 0.7 + hash(id) * 0.3, clip: Math.abs(v) > 2 ? "Jog_Fwd_Loop" : "Walk_Loop", giro: v > 0 ? Math.PI / 2 : -Math.PI / 2, arma: lado === "ald" ? null : (["spear", "axe", "sword", "spear"] as Arma[])[i % 4], escudo: lado !== "ald", ...f(i) }); }
  }
  s(sp: Sprite, x: number, y: number, z: number, o: Parameters<typeof drawSprite>[6] = {}) { this.A.push({ z, d: (g, c) => drawSprite(g, c, sp, x, y, z, o) }); }
  fx(z: number, d: (g: Ctx2, c: Cam) => void) { this.A.push({ z, d }); }
  frente(d: (g: Ctx2, c: Cam) => void) { this.fr.push(d); }
  /** cavalo 3D (andando, galopando ou parado) com o cavaleiro montado */
  cavaleiro(o: Outfit, id: number, x: number, z: number, v = 0, cav = 0, f: FrontOpts = {}) { const t = this.t, giro = v > 0 ? Math.PI / 2 : v < 0 ? -Math.PI / 2 : 0.35, clip = Math.abs(v) > 3 ? "Run" : Math.abs(v) > 0.2 ? "Walk" : "Idle";
    this.bichos.push({ tipo: "Horse", id, x, z, giro, clip, t: t + hash(id) * 5, cor: ["#6a4426", "#2a1e18", "#c8b8a0", "#8a5a30", "#4a4a4a"][((cav % 5) + 5) % 5] });
    const bob = clip === "Run" ? Math.abs(Math.sin(t * 7.6 + id)) * 0.08 : 0, prop = Array.isArray(f.prop) ? f.prop[0] : null;
    this.b({ o, id: id + 5000, x: x + Math.sin(giro) * -0.15, z: z - 0.02 - Math.cos(giro) * 0.1, y: 1.12 + bob, clip: "Driving_Loop", giro, expr: f.expr, arma: prop ? ARMAS[prop as string] ?? null : null, sentado: true } as any); }
  ovelha(id: number, x: number, z: number, giro = 0) { this.bichos.push({ tipo: "Sheep", id, x, z, giro, clip: "Idle", t: this.t + hash(id) * 6 }); }
  /** grupo de guerreiros: k = 0 parados de guarda, k > 0 em combate (duelos com golpe, bloqueio, queda) */
  tropa(lado: "vk" | "ing", n: number, x0: number, x1: number, z0: number, z1: number, seed: number, k = 0, f: (i: number) => FrontOpts = () => ({}), ex: Partial<Act> = {}) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 7.1)), z = lerp(z0, z1, hash(seed + i * 3.7)), id = 600 + seed + i, o = lado === "vk" ? vkGen(id) : ingGen(id), ff = f(i) as any;
      const arma: Arma = ff.prop ? ARMAS[(Array.isArray(ff.prop) ? ff.prop[0] : ff.prop) as string] ?? null : lado === "vk" ? (["axe", "sword", "spear", "daneaxe", "axe", "sword"] as Arma[])[i % 6] : (i % 3 === 2 ? "sword" : "spear");
      const clips = k > 0.5 ? ["Sword_Regular_Combo", "Sword_Regular_C", "Melee_Hook", "Sword_Attack", "Shield_OneShot"] : ["Idle_Shield_Loop", "Sword_Idle", "Idle_Loop", "Idle_Shield_Loop"];
      const clip = ff.wave > 0.6 ? "Yes" : ff.expr === "fear" || ff.expr === "shock" ? "Idle_No_Loop" : clips[Math.floor(hash(id * 1.7) * clips.length)];
      this.b({ o, id, x, z, clip, giro: (ff.look ?? 0) * 0.7 + (ff.facing === -1 ? -1.2 : 0) + (k > 0.5 ? (lado === "vk" ? -1 : 1) * 0.9 : 0), expr: ff.expr ?? (k > 0.5 ? "shout" : "stern"), arma: arma === "daneaxe" && o.shield ? "axe" : arma, escudo: !!o.shield, esc: ex.sc }); }
  }
  /** duelo coreografado: atacante e defensor se alternam; no fim um cai */
  duelo(a: Outfit, ida: number, b: Outfit, idb: number, x: number, z: number, t0: number, cai: "a" | "b" | null = null, tcai = 99) {
    const t = this.t - t0, ciclo = 1.6, fase = Math.floor(t / ciclo) % 2, lt = t % ciclo, morreA = cai === "a" && this.t > tcai, morreB = cai === "b" && this.t > tcai;
    const ataque = ["Sword_Regular_A", "Sword_Regular_B", "Melee_Hook", "Sword_Attack"][Math.floor(t / ciclo / 2 + ida) % 4];
    const cena = (quem: "a" | "b") => { const morre = quem === "a" ? morreA : morreB, ataca = (fase === 0) === (quem === "a");
      if (morre) return { clip: "Death01", t: Math.min(2.37, this.t - tcai), loop: false, deitado: this.t - tcai > 1.2 ? 1 : 0, expr: "pained" as const };
      return ataca ? { clip: ataque, t: lt, loop: false, expr: "shout" as const } : { clip: lt < 0.9 ? "Sword_Block" : "Idle_Shield_Loop", t: lt, loop: false, expr: "stern" as const }; };
    this.b({ o: a, id: ida, x: x - 0.75, z, giro: Math.PI / 2, arma: "sword", escudo: !!a.shield, ...cena("a") });
    this.b({ o: b, id: idb, x: x + 0.75, z: z + 0.05, giro: -Math.PI / 2, arma: "axe", escudo: !!b.shield, ...cena("b") });
  }
  /** batalha: vários duelos espalhados + fileiras de escudos atrás */
  batalha(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, t0 = 0) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, (i + 0.5) / n) + (hash(seed + i) - 0.5) * 1.2, z = lerp(z0, z1, hash(seed + i * 5.3)); const a = 700 + seed + i * 2;
      this.duelo(ingGen(a), a, vkGen(a + 1), a + 1, x, z, t0 + hash(a) * 1.6, hash(a + 3) < 0.25 ? (hash(a + 4) < 0.5 ? "a" : "b") : null, t0 + 1.5 + hash(a + 5) * 3); }
  }
  /** arqueiros atirando: puxam, soltam; a flecha voa em arco com rastro até o alvo */
  arqueiros(lado: "vk" | "ing", n: number, x0: number, x1: number, z: number, alvo: [number, number], seed: number, dir = 1) {
    for (let i = 0; i < n; i++) { const id = 800 + seed + i, o = lado === "vk" ? vkGen(id) : ingGen(id), x = lerp(x0, x1, (i + 0.5) / n), per = 2.2 + hash(id) * 0.6, ph = ((this.t + hash(id) * per) % per) / per;
      const arco = ph < 0.7 ? smooth(ph / 0.7) : 0; this.b({ o: { ...o, shield: undefined }, id, x, z: z + (i % 2) * 0.6, clip: "Pistol_Aim_Neutral", giro: dir * Math.PI / 2 - dir * 0.25, armaE: "bow", arco, expr: "stern" });
      const solta = this.t - (ph - 0.7) * per; if (ph >= 0.7) this.flechaVoo(x + dir * 0.6, 1.45, z + (i % 2) * 0.6, alvo[0] + (hash(id + 2) - 0.5) * 3, alvo[1] + (hash(id + 3) - 0.5) * 2, solta, 1.1); }
  }
  /** flecha voando em parábola (com rastro) de (x0,y0,z0) até o chão em (x1,z1) */
  flechaVoo(x0: number, y0: number, z0: number, x1: number, z1: number, tSolta: number, dur = 1.0) { const k = (this.t - tSolta) / dur; if (k < 0 || k > 1.05) return; const h = 3.2;
    const pos = (u: number): [number, number, number] => [lerp(x0, x1, u), lerp(y0, 0.2, u) + h * 4 * u * (1 - u), lerp(z0, z1, u)];
    this.fx(lerp(z0, z1, clamp(k)), (g, c) => { const pts = Array.from({ length: 10 }, (_, i) => P(c, ...pos(clamp(k - 0.12 + (i / 9) * 0.12))));
      g.strokeStyle = "rgba(240,232,210,0.5)"; g.lineWidth = 2; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke();
      const [a, b2] = [pts[8], pts[9]], an = Math.atan2(b2[1] - a[1], b2[0] - a[0]), s = b2[2]; g.save(); g.translate(b2[0], b2[1]); g.rotate(an); g.strokeStyle = "#3a2414"; g.lineWidth = Math.max(1.5, 0.025 * s); g.beginPath(); g.moveTo(-0.7 * s, 0); g.lineTo(0, 0); g.stroke();
      g.fillStyle = "#9aa2ac"; g.beginPath(); g.moveTo(0.07 * s, 0); g.lineTo(-0.03 * s, -0.035 * s); g.lineTo(-0.03 * s, 0.035 * s); g.fill(); g.fillStyle = "#e8e0d0"; g.fillRect(-0.7 * s, -0.03 * s, 0.12 * s, 0.06 * s); g.restore(); }); }
  /** captura: o viking anda puxando o prisioneiro amarrado por uma corda */
  captura(v: Outfit, idv: number, p: Outfit, idp: number, x0: number, x1: number, z: number, t0: number, dur: number) { const k = clamp((this.t - t0) / dur), x = lerp(x0, x1, k), d = Math.sign(x1 - x0), gi = d * Math.PI / 2;
    this.b({ o: p, id: idp, x: x - d * 1.6, z: z + 0.15, clip: k > 0 && k < 1 ? "Walk_Formal_Loop" : "Idle_No_Loop", giro: gi, expr: "fear" });
    this.b({ o: v, id: idv, x, z, clip: k > 0 && k < 1 ? "Walk_Loop" : "Idle_Loop", giro: gi, expr: "grin", arma: "rope", corda: [x - d * 1.45, 1.2, z + 0.15] }); }
  multidão(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, f: (i: number) => FrontOpts = () => ({}), ex: Partial<Act> = {}) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 7.1)), z = lerp(z0, z1, hash(seed + i * 3.7)); this.p(aldGen(3000 + seed + i), 3000 + seed + i, x, z, { look: Math.sin(i) * 0.6, ...f(i) }, ex); }
  }
  monges(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, f: (i: number) => FrontOpts = () => ({})) { for (let i = 0; i < n; i++) this.p(MONGE(i + seed), 400 + seed + i, lerp(x0, x1, hash(seed + i * 7.1)), lerp(z0, z1, hash(seed + i * 3.7)), { ...f(i) }); }
  dança(o: Outfit, id: number, x: number, z: number) { this.b({ o, id, x, z, clip: "Dance_Loop" }); }
}
