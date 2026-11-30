// ---------------- elenco: os personagens históricos caracterizados como nas fontes, figurantes únicos ----------------
const lid = (t: number, i: number) => { const per = 2.4 + 1.6 * hash(i), k = Math.floor(((t + hash(i + 3) * per) % per) * 30); return k < 4 ? [0.5, 1, 1, 0.5][k] : 0; };
const O = (o: Partial<Outfit>): Outfit => ({ jacket: "#5a4a3a", pants: "#3a3028", boots: "#2a2018", ...o } as Outfit);
// --- Jerusalém ---
/** Balduíno menino: cabelo claro (Guilherme de Tiro o descreve louro), túnica azul real com borda dourada, sem máscara */
const BAL_MENINO = O({ cara: { olho: 1.18, vao: 1.0, sob: 0.75, nariz: 0, rugas: 0, cicatriz: 0, sardas: false, pupila: 1, olheira: false, tapaolho: false, unida: false }, jacket: "#2a4a8a", pants: "#e8dcc0", boots: "#6a4426", hat: "hair", hair: "#d8b060", build: "kid", belt: "#c9a24a", sash: "#c9a24a" });
/** Balduíno IV rei: a máscara de prata, capuz de linho claro e coroa, sobreveste branca com a cruz de Jerusalém em ouro, luvas, manto azul */
const MASC = { mascara: "#e2e6ea" } as any;
const BAL_REI = O({ cara: MASC, jacket: "#f2ede2", dress: "#f2ede2", pants: "#e8dcc0", boots: "#5a4a3a", hat: "maskcrown", cap: "#ece4d0", luva: "#f2ede2", cruz: "#d8a83a", cruzJ: true, cloak: "#22346a", belt: "#c9a24a" });
/** Balduíno em campanha: cota de malha, coifa com o aro de ouro, sobreveste com a cruz de Jerusalém, escudo normando branco com cruz dourada */
const BAL_GUERRA = O({ cara: MASC, jacket: "#f2ede2", pants: "#6a6e74", boots: "#4a4038", hat: "coifcrown", cap: "#8a9098", luva: "#d8d0c0", cruz: "#d8a83a", cruzJ: true, malha: true, cloak: "#22346a", shield: "#f2ede2", shieldB: "#d8a83a", shieldP: 5, kite: true, belt: "#6a4a2a" });
/** Balduíno doente (fim da vida): mesma máscara, túnica simples, sem coroa de guerra */
const BAL_DOENTE = O({ cara: MASC, jacket: "#e6dfd0", dress: "#e6dfd0", pants: "#e6dfd0", boots: "#8a7a6a", hat: "maskcrown", cap: "#e4dccb", luva: "#e6dfd0", cloak: "#3a2a4a" });
/** Amalrico I: robusto (Guilherme diz que era gordo), barba cheia castanho-arruivada, coroa, manto púrpura com arminho */
const AMALRICO = O({ cara: { olho: 0.88, vao: 1.05, sob: 1.25, sobI: 1, nariz: 3, rugas: 1, olheira: true, cicatriz: 0, sardas: false, pupila: 0 }, jacket: "#7a1a2a", dress: "#7a1a2a", pants: "#3a1a1a", boots: "#2a1414", hat: "crown", hair: "#a86a3a", beard: "#a86a3a", build: "stout", cloak: "#3a1a4a", fur: "#efe8dc", belt: "#c9a24a", cruz: "#d8a83a" });
/** Guilherme de Tiro: clérigo, tonsura, sem barba, batina preta, cruz de peito */
const GUILHERME = O({ cara: { olho: 0.92, vao: 0.95, sob: 1.05, sobI: -1, nariz: 4, rugas: 1, olheira: false, cicatriz: 0, sardas: false, pupila: 1 }, jacket: "#22201e", dress: "#22201e", pants: "#22201e", boots: "#1a1410", hat: "tonsure", hair: "#5a4632", cross: true, belt: "#6a1a1a" });
const GUILHERME_ARCE = O({ ...GUILHERME, hat: "mitre", cap: "#f2ede0", jacket: "#e8dcc0", dress: "#f2ecdc", scarf: "#c9a24a" });
/** Abu Sulayman Dawud, o médico cristão-árabe da corte: turbante, túnica violeta, barba */
const MEDICO = O({ cara: { olho: 0.95, sob: 1.2, nariz: 4, rugas: 2, olheira: false, cicatriz: 0, sardas: false }, jacket: "#4a3a6a", dress: "#4a3a6a", pants: "#3a2a4a", boots: "#2a1a14", hat: "turban", cap: "#ece4d0", beard: "#4a3a2a", skin: "#d9a880", belt: "#c9a24a" });
/** Odo de Saint-Amand, mestre do Templo: manto branco com a cruz vermelha, malha, elmo nasal sobre a coifa, barba grisalha */
const ODO = O({ cara: { olho: 0.82, vao: 1.0, sob: 1.5, sobI: 2, nariz: 4, cicatriz: 1, rugas: 2, olheira: false, sardas: false }, jacket: "#f4efe2", pants: "#6a6e74", boots: "#3a3028", hat: "coifnasal", cap: "#8a9098", band: "#9aa2ac", beard: "#9a9590", cruz: "#b01e1e", malha: true, cloak: "#f4efe2", shield: "#f4efe2", shieldB: "#141414", shieldP: 6, kite: true, belt: "#3a2a1a" });
/** Alberto, bispo de Belém, que levou a Vera Cruz em Montgisard */
const BISPO = O({ cara: { olho: 0.9, sob: 1.0, nariz: 2, rugas: 2, cicatriz: 0 }, jacket: "#e8dcc0", dress: "#f2ecdc", pants: "#e8dcc0", hat: "mitre", cap: "#f2ede0", beard: "#b8b4ae", scarf: "#c9a24a", cross: true });
/** Inês (Agnes) de Courtenay, mãe de Balduíno: véu, vestido azul */
const AGNES = O({ cara: { olho: 1.05, sob: 0.8, nariz: 1, rugas: 0, cicatriz: 0, pupila: 1 }, jacket: "#2a3a6a", dress: "#2a3a6a", pants: "#2a3a6a", hat: "veil", cap: "#f2ece0", belt: "#c9a24a", necklace: true });
/** Balduíno V: menino de 5 anos, louro, coroado */
const BAL_V = O({ cara: { olho: 1.2, vao: 1.0, sob: 0.7, nariz: 0, rugas: 0, cicatriz: 0, pupila: 1 }, jacket: "#f2ede2", pants: "#e8dcc0", boots: "#c9a24a", hat: "crown", hair: "#e8c870", build: "kid", cruz: "#d8a83a", cloak: "#7a1a2a" });
/** Sibila, irmã do rei e mãe de Balduíno V: véu, vestido vinho */
const SIBILA = O({ cara: { olho: 1.1, vao: 1.0, sob: 0.8, nariz: 1, rugas: 0, cicatriz: 0, pupila: 1 }, jacket: "#6a1a3a", dress: "#6a1a3a", pants: "#6a1a3a", hat: "veil", cap: "#f2ece0", belt: "#c9a24a", necklace: true });
/** Balduíno aos 13 anos, de luto pelo pai (ainda sem máscara) */
const BAL_JOVEM = O({ ...BAL_MENINO, build: undefined, jacket: "#22202a", sash: undefined, hair: "#d0a858" });
// --- os aiúbidas ---
/** Saladino: barba preta curta, turbante branco com fita dourada, túnica verde, faixa dourada (fontes e iconografia do séc. XII-XIII) */
const SALADINO = O({ cara: { olho: 0.92, vao: 1.05, sob: 1.3, sobI: 1, nariz: 4, rugas: 1, olheira: false, cicatriz: 0, sardas: false, pupila: 1 }, jacket: "#2e5e44", dress: "#2e5e44", pants: "#e8dcc0", boots: "#6a3a1a", hat: "turban", cap: "#f4efe2", faixa: "#c9a24a", hair: "#141010", beard: "#141010", skin: "#d8a878", sash: "#c9a24a", cloak: "#c8a03a", belt: "#c9a24a" });
const SALADINO_GUERRA = O({ ...SALADINO, hat: "turbanhelm", cap: "#f4efe2", band: "#b0b6bc", malha: true, dress: undefined, jacket: "#2e5e44", shield: "#e8c040", shieldB: "#6a1a10", shieldP: 2 });
/** Taqi al-Din, sobrinho de Saladino e comandante em Montgisard */
const TAQI = O({ cara: { olho: 1.0, sob: 1.1, nariz: 3, cicatriz: 2, rugas: 0 }, jacket: "#8a5a1a", pants: "#3a2a1a", boots: "#2a1a10", hat: "turbanhelm", cap: "#e8c040", band: "#9aa2ac", beard: "#2a1a12", skin: "#d0a070", malha: true, shield: "#b8282a", shieldB: "#e8c040", shieldP: 2 });
// --- figurantes: cada id gera um visual próprio ---
const PELE = ["#ffe2c2", "#f5c9a0", "#ecd0b6", "#f2d2b0", "#e8bf98", "#fbe0c8", "#d9a880", "#f0c8a8"], PELE_L = ["#d9a880", "#c8946a", "#e0b088", "#b88058", "#d4a070", "#e8bf98", "#a87048", "#cf9a6a"];
const CABELO = ["#d8b060", "#a86a3a", "#2a1a12", "#8a5a2a", "#d8d0b8", "#6a3a1a", "#a07030", "#141010", "#5a4a3a", "#b88a4a", "#7a2a10", "#9a9a9a"], CABELO_L = ["#141010", "#2a1a12", "#3a2a1a", "#1a1410", "#5a4a3a", "#9a9a9a"];
const pega = <T,>(a: T[], id: number, k: number) => a[Math.floor(hash(id * 3.17 + k * 11.3) * a.length)];
/** cavaleiro/sargento cruzado: malha, coifa ou elmo nasal, sobreveste colorida com cruz ou brasão, escudo normando */
const cruzGen = (id: number): Outfit => { const r = (k: number) => hash(id * 7.31 + k * 1.93), cab = pega(CABELO, id, 1), sv = pega(["#f2ede2", "#2a4a8a", "#8a1a1a", "#e8c040", "#2a5a3a", "#6a3a1a", "#e8dcc0", "#3a3a5a", "#7a5a2a"], id, 2);
  const esc: [string, string, number] = pega([["#f2ede2", "#b01e1e", 5], ["#2a4a8a", "#e8c040", 7], ["#8a1a1a", "#f2ede2", 5], ["#e8c040", "#8a1a1a", 6], ["#2a5a3a", "#f2ede2", 7], ["#f2ede2", "#2a4a8a", 6], ["#141414", "#e8c040", 5], ["#6a3a1a", "#e8dcc0", 7]] as [string, string, number][], id, 3);
  return O({ jacket: sv, pants: "#6a6e74", boots: "#3a3028", malha: r(4) < 0.85, hat: pega(["coifnasal", "coif", "coifnasal", "nasal", "coif", "hair"], id, 5), cap: "#8a9098", band: pega(["#9aa2ac", "#8a929c", "#a8b0b8"], id, 6), hair: cab,
    beard: r(7) < 0.55 ? cab : undefined, moustache: r(7) >= 0.55 && r(8) < 0.4 ? cab : undefined, cruz: r(9) < 0.55 ? (sv === "#f2ede2" || sv === "#e8dcc0" || sv === "#e8c040" ? "#b01e1e" : "#f2ede2") : undefined, shield: esc[0], shieldB: esc[1], shieldP: esc[2], kite: true,
    skin: pega(PELE, id, 10), build: r(11) < 0.12 ? "stout" : undefined, belt: "#3a2a1a", cloak: r(12) < 0.25 ? pega(["#2a3a6a", "#5a1a1a", "#3a4a2a", "#4a3a2a"], id, 13) : undefined }); };
/** templário: cavaleiros de branco, sargentos de preto/marrom, sempre a cruz vermelha; barba (a Regra mandava) */
const templarioGen = (id: number): Outfit => { const r = (k: number) => hash(id * 5.11 + k * 2.71), cav = r(1) < 0.7, cab = pega(CABELO, id, 2);
  return O({ jacket: cav ? "#f4efe2" : pega(["#2a2420", "#4a3420"], id, 3), pants: "#6a6e74", boots: "#3a3028", malha: true, hat: pega(["coifnasal", "coif", "coifnasal"], id, 4), cap: "#8a9098", band: "#9aa2ac", hair: cab, beard: cab, beardLong: r(5) < 0.3,
    cruz: "#b01e1e", cloak: cav ? "#f4efe2" : "#2a2420", shield: "#f4efe2", shieldB: r(6) < 0.5 ? "#141414" : "#b01e1e", shieldP: r(6) < 0.5 ? 6 : 5, kite: true, skin: pega(PELE, id, 7), belt: "#3a2a1a" }); };
/** soldado aiúbida (curdo, turco, árabe): elmo pontudo com turbante ou turbante, lamelar colorido, escudo redondo; alguns de malha */
const muGen = (id: number): Outfit => { const r = (k: number) => hash(id * 6.37 + k * 2.13), cab = pega(CABELO_L, id, 1), tur = pega(["#f4efe2", "#e8c040", "#b8282a", "#2a6a4a", "#e8dcc0", "#3a5a8a", "#c88a2a"], id, 2);
  return O({ jacket: pega(["#8a5a1a", "#6a1a1a", "#2a4a3a", "#c8a040", "#3a3a5a", "#7a3a1a", "#5a4a2a", "#e8dcc0", "#9a2a2a", "#2a3a5a"], id, 3), pants: pega(["#e8dcc0", "#3a2a1a", "#5a3a2a", "#c8b898"], id, 4), boots: pega(["#6a3a1a", "#3a2a1a", "#8a5a2a"], id, 5),
    hat: r(6) < 0.6 ? "turbanhelm" : r(6) < 0.85 ? "turban" : "kufiya", cap: tur, band: pega(["#9aa2ac", "#a8b0b8", "#8a8a8a"], id, 7), kulah: r(8) < 0.3 ? pega(["#b8282a", "#2a6a4a"], id, 9) : undefined, faixa: r(10) < 0.4 ? "#c9a24a" : undefined,
    hair: cab, beard: r(11) < 0.8 ? cab : undefined, moustache: r(11) >= 0.8 ? cab : undefined, malha: r(12) < 0.35, shield: pega(["#e8c040", "#b8282a", "#2a6a4a", "#f4efe2", "#3a5a8a", "#8a5a1a"], id, 13), shieldB: pega(["#6a1a10", "#f4efe2", "#e8c040", "#141414"], id, 14), shieldP: pega([0, 1, 2, 4], id, 15),
    skin: pega(PELE_L, id, 16), build: r(17) < 0.12 ? "stout" : undefined, sash: r(18) < 0.3 ? pega(["#c9a24a", "#b8282a", "#2a6a4a"], id, 19) : undefined, belt: "#3a2a1a" }); };
/** guarda pessoal de Saladino (halqa): amarelo, malha, elmos com turbante */
const guardaGen = (id: number): Outfit => ({ ...muGen(id), jacket: pega(["#e8c040", "#d8b030", "#e0b838"], id, 31), malha: true, hat: "turbanhelm", cap: "#f4efe2", shield: "#e8c040", shieldB: "#6a1a10", shieldP: 2 });
/** povo de Jerusalém e das aldeias (francos, sírios cristãos, muçulmanos, judeus): homens, mulheres de véu, crianças */
const povoGen = (id: number): Outfit => { const r = (k: number) => hash(id * 4.13 + k * 3.07), j = pega(["#8a6a4a", "#4a5a6a", "#7a6a3a", "#5a3a3a", "#3e5a44", "#a88a5a", "#5a4a6a", "#7a4a2a", "#e8dcc0", "#6a3a2a", "#c8b898", "#3a4a5a", "#7a5a5a", "#9a8a6a"], id, 41), lev = r(57) < 0.5, cab = pega(lev ? CABELO_L : CABELO, id, 42);
  const mulher = r(43) < 0.45, crianca = r(44) < 0.16, pele = pega(lev ? PELE_L : PELE, id, 47);
  if (mulher) return O({ jacket: j, pants: j, dress: j, hat: r(45) < 0.75 ? "veil" : "hood", cap: pega(["#efe8da", "#d8cfbe", "#e8e0cc", "#c8b898", "#a8b8c8", "#7a2a2a", "#2a3a5a"], id, 46), hair: cab, skin: pele, build: crianca ? "kid" : undefined, belt: r(48) < 0.5 ? "#5a3a20" : undefined });
  return O({ jacket: j, pants: pega(["#3a3028", "#4a4038", "#5a4a3a", "#e8dcc0"], id, 49), dress: r(58) < 0.4 ? j : undefined, hat: crianca ? "hair" : pega(["turban", "hair", "kufiya", "hood", "turban", "hair", "cap"], id, 50), hair: cab, cap: pega(["#efe8da", "#e8dcc0", "#5a6a3a", "#7a3a2a", "#c8b898", "#4a4a6a"], id, 51),
    beard: !crianca && r(52) < 0.6 ? cab : undefined, moustache: !crianca && r(53) < 0.25 ? cab : undefined, skin: pele, build: crianca ? "kid" : r(55) < 0.15 ? "stout" : undefined, belt: r(56) < 0.5 ? "#5a3a20" : undefined }); };
/** crianças da corte (companheiros de brincadeira) */
const criancaGen = (id: number): Outfit => { const r = (k: number) => hash(id * 9.7 + k * 1.1), cab = pega(CABELO, id, 91);
  return O({ jacket: pega(["#7a1a2a", "#2a5a3a", "#8a6a2a", "#5a3a6a", "#2a4a6a", "#a85a2a"], id, 92), pants: pega(["#e8dcc0", "#3a3028", "#5a4a3a"], id, 93), boots: "#5a3a20", hat: "hair", hair: cab, build: "kid", skin: pega(PELE, id, 94), belt: r(95) < 0.5 ? "#5a3a20" : undefined }); };
/** nobres e cortesãos francos: cores ricas, mantos, alguns com aro de ouro */
const nobreGen = (id: number): Outfit => { const r = (k: number) => hash(id * 8.21 + k * 1.37), cab = pega(CABELO, id, 61), mulher = r(62) < 0.3, j = pega(["#2a3a7a", "#7a1a2a", "#2a5a3a", "#6a3a7a", "#8a6a2a", "#1e4a5a", "#5a1a1a"], id, 63);
  if (mulher) return O({ jacket: j, pants: j, dress: j, hat: "veil", cap: pega(["#f2ece0", "#e8dcc0", "#c8b898"], id, 64), hair: cab, skin: pega(PELE, id, 65), belt: "#c9a24a", necklace: r(66) < 0.5 });
  return O({ jacket: j, dress: r(67) < 0.5 ? j : undefined, pants: pega(["#3a3028", "#2a2a3a", "#4a3a2a"], id, 68), hat: r(69) < 0.25 ? "fillet" : "hair", hair: cab, beard: r(70) < 0.6 ? cab : undefined, cloak: pega(["#3a1a1a", "#1a2a4a", "#2a3a1a", "#4a2a4a", "#6a4a1a"], id, 71), fur: r(72) < 0.3 ? "#e8e0d0" : undefined, belt: "#c9a24a", skin: pega(PELE, id, 73), build: r(74) < 0.2 ? "stout" : undefined }); };
const cleroGen = (id: number): Outfit => { const r = (k: number) => hash(id * 2.91 + k * 4.4), c0 = pega(["#22201e", "#4a3420", "#e8dcc0", "#5a5a5a", "#2a2a3a"], id, 81);
  return O({ jacket: c0, dress: c0, pants: c0, boots: "#1a1410", hat: r(82) < 0.6 ? "tonsure" : "hood", cap: c0, hair: pega(CABELO, id, 83), beard: r(84) < 0.3 ? pega(CABELO, id, 85) : undefined, cross: r(86) < 0.6, skin: pega(PELE, id, 87), belt: "#e8dcc0" }); };
type Prop = FrontOpts["prop"];
const ID = { BAL: 1, AMA: 2, WIL: 3, SAL: 4, ODO: 5, MED: 6, BIS: 7, BV: 8, SIB: 9, TAQ: 10, K1: 11, K2: 12, K3: 13, CMD: 21, GUA: 22 };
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
      this.duelo(tpl ? templarioGen(a) : cruzGen(a), a, muGen(a + 1), a + 1, x, z, t0 + hash(a) * 1.5, cai, t0 + 1.5 + hash(a + 5) * 3, (["sword", "mace", "sword"] as Arma[])[i % 3], (["sword", "spear", "mace"] as Arma[])[i % 3]); } }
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
