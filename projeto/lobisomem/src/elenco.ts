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
    const t = this.t, tipo = ex.tipo ?? "Wolf", cor = ex.cor ?? (tipo === "Wolf" ? ["#6e6a66", "#5a5450", "#8a8278", "#4a4642", "#7a7064"][id % 5] : ["#6a4426", "#c8b8a0", "#2a1e18", "#8a6a4a"][id % 4]);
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
