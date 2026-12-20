// Vídeo da CEIA DE NATAL (Ciência Emo): cenário e personagens NOVOS.
//  - criaSalaCeia(): sala de jantar de Natal DREAMCORE dos anos 90: papel de parede florido rosa desbotado, carpete
//    xadrez, mesa comprida com toalha branca e a ceia (peru, farofa, arroz com passas, feijão, pavê, panetone),
//    relógio de pêndulo antigo, lareira com meias, janela com neve caindo e lua rosa gigante, NEVE CAINDO DENTRO
//    da sala, bolas de Natal gigantes flutuando, varal de luzinhas, TV de tubo chiando, porta solta brilhando.
//  - criaNeide(): a TIA NEIDE (protagonista): permanente enorme cor de vinho, óculos fundo de garrafa redondos,
//    tiara de chifre de rena, brincos de bola de Natal, suéter de Natal cafona, bochecha rosada, barrigona.
//  - criaArvore(): a ÁRVORE DE NATAL com cara (olhos esbugalhados e boca) que dá os memes e desmaia.
//  - criaParente(): parentes dormindo na mesa com gorro de Papai Noel.
//  - criaOvo(): ovo podre gigante verde com mosquinhas.
import * as THREE from "three";
import { mat, tex, noise, stains, rng, box, cyl, esfera } from "../../ps1b/src/motor.js";
import { criaBoneco } from "../../ps1b/src/boneco.js";
import { aplicaRostoFoto } from "./rostofoto.js";

const pix = (t) => { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; };

function sueter(base = [30, 120, 60], seed = 3001) {
  return tex(64, 64, (g) => {
    noise(g, 64, 64, base, 10, seed, 2);
    for (const y of [6, 52]) { for (let x = 0; x < 64; x += 4) { g.fillStyle = "#e8e4dc"; g.fillRect(x, y + ((x / 4) % 2) * 2, 2, 2); g.fillStyle = "#c01830"; g.fillRect(x + 2, y + 2 - ((x / 4) % 2) * 2, 2, 2); } }
    g.fillStyle = "#c01830"; g.fillRect(0, 12, 64, 3); g.fillRect(0, 46, 64, 3);
    // renas de pixel
    for (const x0 of [10, 38]) { g.fillStyle = "#e8e4dc"; g.fillRect(x0, 28, 10, 5); g.fillRect(x0 + 8, 23, 4, 6); g.fillRect(x0 + 1, 33, 2, 5); g.fillRect(x0 + 7, 33, 2, 5); g.fillRect(x0 + 9, 20, 1, 3); g.fillRect(x0 + 12, 20, 1, 3); g.fillStyle = "#ff2030"; g.fillRect(x0 + 12, 25, 2, 2); }
    g.fillStyle = "#f4d040"; for (let i = 0; i < 10; i++) { const R = rng(seed + i); g.fillRect(R() * 62 | 0, 17 + R() * 26 | 0, 1, 1); }
  });
}

function rostoNeide(texRosto, olhos) {
  const g = texRosto.image.getContext("2d");
  for (const [x, y] of [[34, 96], [94, 96]]) { const gr = g.createRadialGradient(x, y, 0, x, y, 13); gr.addColorStop(0, "rgba(255,80,120,0.6)"); gr.addColorStop(1, "rgba(255,80,120,0)"); g.fillStyle = gr; g.beginPath(); g.arc(x, y, 13, 0, 7); g.fill(); }
  if (olhos !== "fechado") {   // sombra azul de 1994 nas pálpebras + cílios
    for (const s of [-1, 1]) { const ex = 64 + s * 23; g.fillStyle = "rgba(60,140,255,0.55)"; g.beginPath(); g.ellipse(ex, 64, 13, 5, 0, 0, 7); g.fill();
      g.fillStyle = "#140a10"; for (let k = -2; k <= 2; k++) g.fillRect(ex + k * 4, 62 - Math.abs(k), 1, 4); }
  } else { g.fillStyle = "rgba(60,140,255,0.55)"; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(64 + s * 23, 70, 12, 5, 0, 0, 7); g.fill(); } }
  g.fillStyle = "#5a1a20"; g.fillRect(78, 104, 2, 2);   // pinta
  texRosto.needsUpdate = true;
}

export function criaNeide() {
  const bon = criaBoneco({ pele: [244, 204, 178], cabelo: [120, 20, 50], camisaTex: sueter(), calca: 0xa01828, sapato: 0x1a1a1a,
    seed: 61, barba: false, bigode: false, idade: 1, largura: 1.15, barriga: 1.45, olheira: 0.25, iris: [40, 110, 200], mangaLonga: true, mancha: false, topete: 1.2 });
  const J = bon.userData.J;
  // rosto estilo FOTO de PS2 com CARETA hilária (sobrancelha torta, vesga, dentuça, batom borrado, sombra azul)
  aplicaRostoFoto(bon, { pele: [222, 172, 142], cabelo: [120, 30, 50], seed: 61, idade: 1, blush: true, cilios: true, pinta: true, batom: "rgba(200,20,50,1)", sombra: "rgba(60,140,255,0.55)", expr: "careta", iris: [40, 110, 200], olheira: 0.4 });
  // permanente gigante (cacho por cacho)
  const cab = mat(tex(8, 8, (g) => noise(g, 8, 8, [130, 22, 56], 26, 3002, 1)), 0xffffff); const R = rng(3003);
  for (let i = 0; i < 46; i++) { const a = R() * Math.PI * 2, b = R() * Math.PI * 0.62; const r = 0.17 + R() * 0.03;
    const x = Math.cos(a) * Math.sin(b) * r, y = 0.25 + Math.cos(b) * r * 0.95, z = Math.sin(a) * Math.sin(b) * r - 0.02;
    if (z > 0.06 && y < 0.3 && Math.abs(x) < 0.09) continue;    // deixa a cara livre
    esfera(0.05 + R() * 0.02, 7, 5, cab, x, y, z, J.pescoco); }
  // (sem óculos: a careta de "foto" fica à mostra)
  // tiara de chifre de rena
  const chifre = mat(null, 0x8a5a2a);
  for (const s of [-1, 1]) { const c = cyl(0.008, 0.012, 0.12, 5, chifre, s * 0.09, 0.43, 0.0, J.pescoco); c.rotation.z = -s * 0.35; const r2 = cyl(0.006, 0.008, 0.06, 5, chifre, s * 0.12, 0.45, 0.0, J.pescoco); r2.rotation.z = -s * 1.1; }
  // brincos de bola de Natal
  for (const s of [-1, 1]) esfera(0.022, 8, 6, mat(null, s > 0 ? 0xe02030 : 0xf0c020, { emissive: 0x200000 }), s * 0.115, 0.12, 0.0, J.pescoco);
  bon.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return bon;
}

export function criaParente(seed, cor) {
  const bon = criaBoneco({ pele: [220, 176, 150], cabelo: [60, 40, 30], camisaTex: sueter(cor, seed), calca: 0x30304a, sapato: 0x2a2020, seed, largura: 1.0, barriga: 1.1, mangaLonga: true, olheira: 0.5 });
  const J = bon.userData.J;
  aplicaRostoFoto(bon, { pele: [210, 158, 128], cabelo: [50, 34, 26], seed, barba: true, cabeloCurto: true, iris: [70, 50, 30], olheira: 0.7 });
  // gorro de Papai Noel
  const gorro = new THREE.Group(); gorro.position.set(0, 0.32, -0.02); gorro.rotation.set(-0.3, 0, 0.25); J.pescoco.add(gorro);
  cyl(0.135, 0.135, 0.05, 14, mat(null, 0xf4f4f0), 0, 0, 0, gorro); const cone = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.26, 12), mat(null, 0xd01828)); cone.position.y = 0.14; gorro.add(cone);
  esfera(0.03, 6, 5, mat(null, 0xf4f4f0), 0, 0.27, 0, gorro);
  bon.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return bon;
}

export function criaArvore() {
  const g = new THREE.Group(); const verde = mat(null, 0x1e7a40, { emissive: 0x05200c }), verde2 = mat(null, 0x2a9a50);
  cyl(0.22, 0.18, 0.3, 10, mat(null, 0xb02030), 0, 0.15, 0, g); cyl(0.06, 0.06, 0.3, 6, mat(null, 0x6a4020), 0, 0.4, 0, g);
  const corpo = new THREE.Group(); g.add(corpo);
  [[0.75, 0.8, 0.85], [0.6, 0.7, 1.35], [0.44, 0.6, 1.78], [0.28, 0.5, 2.15]].forEach(([r, h, y], i) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 10), i % 2 ? verde2 : verde); c.position.y = y; c.castShadow = true; corpo.add(c); });
  const estrela = new THREE.Mesh(new THREE.OctahedronGeometry(0.11, 0), new THREE.MeshBasicMaterial({ color: 0xffe040 })); estrela.position.y = 2.48; corpo.add(estrela);
  // cara: olhos esbugalhados e boca
  const olhos = []; for (const s of [-1, 1]) { const o = esfera(0.12, 12, 10, mat(null, 0xffffff, { emissive: 0x404040 }), s * 0.16, 1.5, 0.5, corpo); const p = esfera(0.055, 10, 8, mat(null, 0x080808), 0, 0, 0.09, o); olhos.push({ o, p }); }
  const palp = olhos.map(({ o }) => { const m = esfera(0.125, 12, 8, verde2, 0, 0, 0, o); m.scale.set(1.02, 0.05, 1.02); return m; });
  const boca = new THREE.Mesh(new THREE.SphereGeometry(0.13, 12, 8), mat(null, 0x400810)); boca.position.set(0, 1.18, 0.62); boca.scale.set(1, 0.15, 0.4); corpo.add(boca);
  // luzinhas e bolas
  const luzes = []; const R = rng(3100);
  for (let i = 0; i < 40; i++) { const y = 0.6 + R() * 1.7; const r = (2.45 - y) * 0.33 + 0.03; const a = R() * Math.PI * 2; if (Math.abs(Math.sin(a) - 1) < 0.25 && y > 1.05 && y < 1.7) continue;
    const m = esfera(0.03, 6, 4, new THREE.MeshBasicMaterial({ color: [0xff3050, 0x40ff80, 0x40a0ff, 0xffe040, 0xff60e0][i % 5] }), Math.cos(a) * r, y, Math.sin(a) * r, corpo); luzes.push(m); }
  for (let i = 0; i < 12; i++) { const y = 0.6 + R() * 1.5; const r = (2.45 - y) * 0.34 + 0.02; const a = R() * Math.PI * 2; esfera(0.06, 8, 6, mat(null, [0xd01830, 0xf0c020, 0x8030e0][i % 3], { emissive: 0x200810 }), Math.cos(a) * r, y, Math.sin(a) * r, corpo); }
  g.userData = {
    corpo, estrela, luzes,
    fala(v) { boca.scale.set(1, 0.12 + v * 0.75, 0.4 + v * 0.2); },
    olhos(tipo, t = 0) { const a = tipo === "fechado" ? 1 : tipo === "meio" ? 0.55 : 0.05; palp.forEach((p) => (p.scale.y = a)); const k = tipo === "arregalado" ? 1.35 : 1; olhos.forEach(({ o, p }, i) => { o.scale.setScalar(k); p.position.set(Math.sin(t * 2 + i) * 0.02, Math.cos(t * 1.7) * 0.015, 0.09); }); },
    piscaLuz(t, liga = 1) { luzes.forEach((l, i) => { const on = liga && Math.sin(t * 6 + i * 1.7) > -0.3; l.visible = !!on; }); estrela.rotation.y = t * 1.5; estrela.material.color.setHex(liga ? 0xffe040 : 0x605020); },
  };
  return g;
}

export function criaOvo() {
  const g = new THREE.Group();
  const casca = new THREE.Mesh(new THREE.SphereGeometry(0.4, 16, 12), mat(tex(16, 16, (gg) => { noise(gg, 16, 16, [170, 200, 120], 30, 3200, 1); stains(gg, 16, 16, "rgb(90,110,40)", 8, 3201, 0.6); }), 0xffffff));
  casca.scale.set(1, 1.3, 1); casca.castShadow = true; g.add(casca);
  const racha = new THREE.Mesh(new THREE.TorusGeometry(0.4, 0.015, 4, 12, Math.PI * 0.8), mat(null, 0x203010)); racha.rotation.set(0.2, 0, 0.3); racha.position.y = 0.1; g.add(racha);
  const moscas = []; for (let i = 0; i < 7; i++) moscas.push(esfera(0.02, 4, 3, mat(null, 0x101010), 0, 0, 0, g));
  g.userData.anima = (t) => moscas.forEach((m, i) => m.position.set(Math.sin(t * (4 + i) + i) * 0.6, 0.3 + Math.sin(t * (6 + i * 0.7)) * 0.4, Math.cos(t * (5 + i) + i * 2) * 0.6));
  return g;
}

export function criaSalaCeia() {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x0c1a10); cena.fog = new THREE.Fog(0x3a3820, 3.5, 13);
  const R = rng(3300);
  // papel de parede florido anos 90, desbotado
  const pap = pix(tex(32, 32, (g) => { noise(g, 32, 32, [40, 92, 62], 8, 3301, 2); for (let y = 2; y < 32; y += 10) for (let x = 2 + (y % 20 ? 5 : 0); x < 32; x += 10) { g.fillStyle = "#d8b050"; g.fillRect(x, y, 3, 3); g.fillStyle = "#a02030"; g.fillRect(x + 1, y + 1, 1, 1); g.fillStyle = "#c8a048"; g.fillRect(x + 1, y + 3, 1, 3); } g.fillStyle = "rgba(240,210,140,0.22)"; g.fillRect(0, 0, 2, 32); }));
  pap.wrapS = pap.wrapT = THREE.RepeatWrapping; pap.repeat.set(5, 2);
  const parede = mat(pap, 0xffffff);
  const carp = pix(tex(16, 16, (g) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? "#5a1018" : "#e8dcc0"; g.fillRect(x * 4, y * 4, 4, 4); } })); carp.wrapS = carp.wrapT = THREE.RepeatWrapping; carp.repeat.set(8, 8);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), mat(carp)); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(14, 5), parede); fundo.position.set(0, 2.5, -2.5); fundo.receiveShadow = true; cena.add(fundo);
  for (const sx of [-1, 1]) { const l = new THREE.Mesh(new THREE.PlaneGeometry(9, 5), parede); l.position.set(sx * 3.3, 2.5, 1.5); l.rotation.y = -sx * Math.PI / 2; l.receiveShadow = true; cena.add(l); }
  box(14, 0.12, 0.05, mat(null, 0x5a3418), 0, 0.06, -2.47, cena, false);
  // janela com neve e lua rosa
  const jan = new THREE.Group(); jan.position.set(0.4, 1.75, -2.46); cena.add(jan);
  const ceuJ = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.1), new THREE.MeshBasicMaterial({ map: pix(tex(32, 28, (g) => { const gr = g.createLinearGradient(0, 0, 0, 28); gr.addColorStop(0, "#04102a"); gr.addColorStop(1, "#2a6a8a"); g.fillStyle = gr; g.fillRect(0, 0, 32, 28); g.fillStyle = "#fff0c0"; g.beginPath(); g.arc(22, 9, 6, 0, 7); g.fill(); g.fillStyle = "#f8f8ff"; g.fillRect(0, 24, 32, 4); })), fog: false }));
  jan.add(ceuJ); const mold = mat(null, 0xf8f0f4); box(1.4, 0.06, 0.06, mold, 0, 0, 0.02, jan); box(0.06, 1.2, 0.06, mold, 0, 0, 0.02, jan); box(1.45, 0.08, 0.1, mold, 0, -0.58, 0.04, jan); box(1.45, 0.08, 0.1, mold, 0, 0.58, 0.04, jan); box(0.08, 1.2, 0.1, mold, -0.69, 0, 0.04, jan); box(0.08, 1.2, 0.1, mold, 0.69, 0, 0.04, jan);
  // mesa da ceia
  const mesa = new THREE.Group(); cena.add(mesa);
  const toalha = mat(pix(tex(16, 16, (g) => { g.fillStyle = "#f6f0ea"; g.fillRect(0, 0, 16, 16); g.fillStyle = "#d02838"; g.fillRect(0, 14, 16, 2); })));
  box(2.6, 0.06, 1.1, toalha, 0, 0.78, -0.3, mesa); box(2.62, 0.3, 1.12, toalha, 0, 0.62, -0.3, mesa);
  for (const [x, z] of [[-1.2, -0.75], [1.2, -0.75], [-1.2, 0.15], [1.2, 0.15]]) cyl(0.035, 0.035, 0.5, 6, mat(null, 0x5a3420), x, 0.25, z, mesa);
  const prato = (x, z, cor = 0xf8f8f8) => { const p = cyl(0.13, 0.1, 0.02, 14, mat(null, cor), x, 0.82, z, mesa); return p; };
  for (const x of [-0.9, -0.3, 0.3, 0.9]) { prato(x, -0.62); prato(x, 0.02); }
  const comida = {};
  // peru
  const peru = new THREE.Group(); peru.position.set(0, 0.84, -0.3); mesa.add(peru); cyl(0.3, 0.26, 0.03, 16, mat(null, 0xd0c8b0), 0, 0, 0, peru);
  esfera(0.2, 12, 9, mat(null, 0xb0602a, { emissive: 0x200800 }), 0, 0.13, 0, peru, [1.2, 0.8, 1]); for (const s of [-1, 1]) { const c = cyl(0.035, 0.05, 0.18, 6, mat(null, 0xa05020), s * 0.12, 0.2, 0.15, peru); c.rotation.x = -0.8; esfera(0.03, 6, 5, mat(null, 0xf8f8f0), s * 0.12, 0.27, 0.23, peru); }
  comida.peru = peru;
  // farofa
  const farofa = new THREE.Group(); farofa.position.set(-0.65, 0.84, -0.3); mesa.add(farofa); cyl(0.16, 0.11, 0.09, 14, mat(null, 0x4a70c0), 0, 0.04, 0, farofa);
  esfera(0.15, 12, 6, mat(pix(tex(16, 16, (g) => { noise(g, 16, 16, [226, 190, 110], 34, 3302, 1); g.fillStyle = "#7a4a20"; for (let i = 0; i < 12; i++) g.fillRect(R() * 16 | 0, R() * 16 | 0, 1, 1); })), 0xffffff), 0, 0.08, 0, farofa, [1, 0.35, 1]); comida.farofa = farofa;
  // arroz com passas
  const arroz = new THREE.Group(); arroz.position.set(0.65, 0.84, -0.3); mesa.add(arroz); cyl(0.16, 0.11, 0.09, 14, mat(null, 0xe8e0d0), 0, 0.04, 0, arroz);
  esfera(0.15, 12, 6, mat(pix(tex(16, 16, (g) => { noise(g, 16, 16, [246, 240, 228], 10, 3303, 1); g.fillStyle = "#3a1428"; for (let i = 0; i < 14; i++) g.fillRect(R() * 16 | 0, R() * 16 | 0, 1, 1); })), 0xffffff), 0, 0.08, 0, arroz, [1, 0.4, 1]); comida.arroz = arroz;
  // panela de feijão
  const feijao = new THREE.Group(); feijao.position.set(-1.05, 0.82, -0.45); mesa.add(feijao); cyl(0.15, 0.13, 0.16, 14, mat(null, 0x8a8a90), 0, 0.08, 0, feijao);
  const fj = new THREE.Mesh(new THREE.CircleGeometry(0.14, 14), mat(null, 0x3a1a10)); fj.rotation.x = -Math.PI / 2; fj.position.y = 0.15; feijao.add(fj); comida.feijao = feijao;
  // pavê (camadas) e panetone
  const pave = new THREE.Group(); pave.position.set(1.05, 0.82, -0.45); mesa.add(pave);
  [[0xf0e0b0, 0.03], [0x6a3a1a, 0.07], [0xf6eed8, 0.11], [0x6a3a1a, 0.15]].forEach(([c, y]) => box(0.3, 0.04, 0.2, mat(null, c), 0, y, 0, pave)); comida.pave = pave;
  const pan = cyl(0.12, 0.12, 0.2, 12, mat(null, 0xd8a050), 0.3, 0.92, -0.75, mesa); esfera(0.12, 12, 6, mat(null, 0x9a5a20), 0.3, 1.02, -0.75, mesa, [1, 0.5, 1]);
  const vinho = cyl(0.04, 0.04, 0.28, 8, mat(null, 0x30081a), -0.3, 0.95, -0.72, mesa); cyl(0.015, 0.015, 0.08, 6, mat(null, 0x30081a), -0.3, 1.13, -0.72, mesa);
  const chamas = []; for (const x of [-0.45, 0.45]) { cyl(0.018, 0.018, 0.22, 6, mat(null, 0xf8f0e0), x, 0.92, -0.3, mesa); chamas.push(esfera(0.016, 5, 4, new THREE.MeshBasicMaterial({ color: 0xffb040 }), x, 1.05, -0.3, mesa, [1, 1.8, 1])); }
  // cadeiras
  const cad = (x, z, ry) => { const c = new THREE.Group(); c.position.set(x, 0, z); c.rotation.y = ry; cena.add(c); const m = mat(null, 0x6a3a24);
    box(0.45, 0.05, 0.45, m, 0, 0.45, 0, c); box(0.45, 0.6, 0.05, m, 0, 0.75, -0.2, c); for (const [a, b] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) cyl(0.02, 0.02, 0.45, 5, m, a, 0.22, b, c); return c; };
  const cadeiras = [cad(-0.9, -1.15, 0), cad(0.3, -1.15, 0), cad(0.95, -1.15, 0)];
  // relógio de pêndulo
  const rel = new THREE.Group(); rel.position.set(-2.3, 0, -2.2); cena.add(rel); const mad = mat(null, 0x5a2a18);
  box(0.6, 2.1, 0.4, mad, 0, 1.05, 0, rel); const mostr = new THREE.Mesh(new THREE.CircleGeometry(0.22, 20), mat(pix(tex(32, 32, (g) => { g.fillStyle = "#f4ead0"; g.beginPath(); g.arc(16, 16, 15, 0, 7); g.fill(); g.fillStyle = "#2a1a10"; for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; g.fillRect(16 + Math.sin(a) * 12, 16 - Math.cos(a) * 12, 2, 2); } }))));
  mostr.position.set(0, 1.75, 0.205); rel.add(mostr);
  const ponteiro = (c) => { const p = new THREE.Group(); p.position.set(0, 1.75, 0.212); rel.add(p); const b = box(0.015, c, 0.005, mat(null, 0x101010), 0, c / 2, 0, p, false); return p; };
  const hora = ponteiro(0.12), minuto = ponteiro(0.18);
  const pend = new THREE.Group(); pend.position.set(0, 1.45, 0.21); rel.add(pend); cyl(0.008, 0.008, 0.6, 4, mat(null, 0xd0a040), 0, -0.3, 0, pend); cyl(0.07, 0.07, 0.02, 12, mat(null, 0xe0b040), 0, -0.62, 0, pend).rotation.x = Math.PI / 2;
  // lareira com meias
  const lar = new THREE.Group(); lar.position.set(3.25, 0, -0.4); lar.rotation.y = -Math.PI / 2; cena.add(lar); const tij = mat(pix(tex(16, 16, (g) => { g.fillStyle = "#a04030"; g.fillRect(0, 0, 16, 16); g.fillStyle = "#e0c0b0"; for (let y = 0; y < 16; y += 4) { g.fillRect(0, y, 16, 1); for (let x = (y % 8 ? 2 : 6); x < 16; x += 8) g.fillRect(x, y, 1, 4); } })));
  box(1.4, 1.1, 0.3, tij, 0, 0.55, 0, lar); box(1.6, 0.08, 0.4, mat(null, 0xf0e8e0), 0, 1.12, 0.05, lar);
  const boca = new THREE.Mesh(new THREE.PlaneGeometry(0.7, 0.55), new THREE.MeshBasicMaterial({ color: 0x100404 })); boca.position.set(0, 0.35, 0.16); lar.add(boca);
  const fogo = []; for (let i = 0; i < 5; i++) fogo.push(esfera(0.07, 5, 4, new THREE.MeshBasicMaterial({ color: i % 2 ? 0xffa020 : 0xff5010 }), -0.2 + i * 0.1, 0.2, 0.18, lar, [1, 2, 1]));
  const luzFogo = new THREE.PointLight(0xff8030, 1.6, 4, 1.5); luzFogo.position.set(3.0, 0.5, -0.4); cena.add(luzFogo);
  [0xd01828, 0x1e8a40, 0xd01828].forEach((c, i) => { const m = new THREE.Group(); m.position.set(-0.45 + i * 0.45, 1.0, 0.2); lar.add(m); box(0.12, 0.25, 0.05, mat(null, c), 0, -0.12, 0, m); box(0.18, 0.08, 0.05, mat(null, c), 0.04, -0.26, 0, m); box(0.13, 0.05, 0.06, mat(null, 0xf8f8f0), 0, 0, 0, m); });
  // TV de tubo chiando
  const tv = new THREE.Group(); tv.position.set(-2.6, 0, 0.4); tv.rotation.y = Math.PI / 2 - 0.3; cena.add(tv); box(0.5, 0.5, 0.5, mat(null, 0x3a3634), 0, 0.25, 0, tv); box(0.7, 0.55, 0.6, mat(null, 0xd8d0c0), 0, 0.78, 0, tv);
  const chiado = [0, 1, 2].map((s) => pix(tex(32, 24, (g) => { const r = rng(3400 + s); for (let y = 0; y < 24; y++) for (let x = 0; x < 32; x++) { const v = r() * 255 | 0; g.fillStyle = `rgb(${v},${v},${v + 30})`; g.fillRect(x, y, 1, 1); } g.fillStyle = "#ff60b0"; g.font = "bold 6px monospace"; g.fillText("NATAL", 7, 14); })));
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.54, 0.42), new THREE.MeshBasicMaterial({ map: chiado[0] })); tela.position.set(0, 0.79, 0.305); tv.add(tela);
  // porta solta brilhando (dreamcore)
  const porta = new THREE.Group(); porta.position.set(-1.6, 0, -2.44); cena.add(porta);
  const luzP = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 2.0), new THREE.MeshBasicMaterial({ color: 0xfff2d8, fog: false })); luzP.position.set(0, 1.0, 0.01); porta.add(luzP);
  const folha = new THREE.Group(); folha.position.set(-0.45, 0, 0.03); porta.add(folha); box(0.9, 2.0, 0.04, mat(null, 0xa01828), 0.45, 1.0, 0, folha); folha.rotation.y = -0.9;
  box(0.08, 2.1, 0.08, mold, -0.49, 1.05, 0.02, porta); box(0.08, 2.1, 0.08, mold, 0.49, 1.05, 0.02, porta); box(1.06, 0.08, 0.08, mold, 0, 2.08, 0.02, porta);
  // bolas de Natal gigantes flutuando, neve dentro da sala, varal de luzinhas
  const bolas = []; for (let i = 0; i < 9; i++) { const b = esfera(0.14 + R() * 0.12, 14, 10, new THREE.MeshPhongMaterial({ color: [0xd01820, 0xffc030, 0x188040, 0xe8e8f0][i % 4], shininess: 90, emissive: 0x180804 }), 0, 0, 0, cena);
    b.userData = { x: -2.6 + R() * 5.2, y: 2.4 + R() * 1.0, z: -2.2 + R() * 1.4, f: R() * 6 }; bolas.push(b); }
  const nG = new THREE.BufferGeometry(); const NN = 500; const np = new Float32Array(NN * 3); for (let i = 0; i < NN; i++) { np[i * 3] = (R() - 0.5) * 7; np[i * 3 + 1] = R() * 4; np[i * 3 + 2] = -2.4 + R() * 5; }
  nG.setAttribute("position", new THREE.BufferAttribute(np, 3)); const neveBase = np.slice();
  const neve = new THREE.Points(nG, new THREE.PointsMaterial({ color: 0xffffff, size: 0.035, transparent: true, opacity: 0.85 })); cena.add(neve);
  const luzinhas = []; for (let i = 0; i < 30; i++) { const x = -3 + i * 0.2; luzinhas.push(esfera(0.03, 6, 4, new THREE.MeshBasicMaterial({ color: 0xffffff }), x, 3.1 - Math.sin((i / 29) * Math.PI) * 0.4, -2.4, cena)); }
  // luzes
  cena.add(new THREE.HemisphereLight(0xffe0b0, 0x203a20, 0.9));
  const lustre = new THREE.PointLight(0xffd8b0, 2.2, 7, 1.3); lustre.position.set(0, 2.6, 0); lustre.castShadow = true; lustre.shadow.mapSize.set(1024, 1024); cena.add(lustre);
  const rostoL = new THREE.PointLight(0xffe8d0, 0.3, 4, 1.5); cena.add(rostoL);
  const verde = new THREE.PointLight(0x80ff40, 0, 5, 1.2); verde.position.set(0.3, 1.2, -0.6); cena.add(verde);
  return { cena, mesa, comida, cadeiras, rel, hora, minuto, pend, fogo, luzFogo, tela, chiado, porta, bolas, neve, neveBase, luzinhas, lustre, rostoL, verde, chamas };
}

export function quadroCeia(S, t) {
  S.bolas.forEach((b, i) => { const u = b.userData; b.position.set(u.x + Math.sin(t * 0.3 + u.f) * 0.25, u.y + Math.sin(t * 0.8 + u.f) * 0.15, u.z); b.rotation.y = t * 0.5 + i; });
  const p = S.neve.geometry.attributes.position.array; for (let i = 0; i < p.length; i += 3) { p[i + 1] = ((S.neveBase[i + 1] - t * 0.25) % 4 + 4) % 4; p[i] = S.neveBase[i] + Math.sin(t * 0.7 + i) * 0.1; } S.neve.geometry.attributes.position.needsUpdate = true;
  S.luzinhas.forEach((l, i) => l.material.color.setHex([0xff3020, 0x30ff60, 0xffd040][(i + Math.floor(t * 2.5)) % 3]).multiplyScalar(0.6 + 0.4 * Math.max(0, Math.sin(t * 4 + i))));
  S.fogo.forEach((f, i) => { f.scale.y = 1.6 + Math.sin(t * 13 + i * 2) * 0.5; });
  S.luzFogo.intensity = 1.4 + Math.sin(t * 17) * 0.2;
  S.chamas.forEach((c, i) => (c.scale.y = 1.6 + Math.sin(t * 11 + i) * 0.3));
  S.pend.rotation.z = Math.sin(t * Math.PI) * 0.25;
  S.tela.material.map = S.chiado[Math.floor(t * 15) % 3];
}

// COCÔ do intestino (espiral marrom com olhinhos) — o doutor em miniatura vai em cima dele dançando
export function criaCocoE() {
  const g = new THREE.Group(); const m = mat(tex(16, 16, (c) => noise(c, 16, 16, [104, 62, 30], 20, 3501, 2)), 0xffffff);
  [[0.26, 0.1, 0], [0.2, 0.09, 0.16], [0.13, 0.075, 0.3]].forEach(([r, t, y]) => { const tr = new THREE.Mesh(new THREE.TorusGeometry(r, t, 8, 16), m); tr.rotation.x = Math.PI / 2; tr.position.y = y; tr.castShadow = true; g.add(tr); });
  const ponta = new THREE.Mesh(new THREE.ConeGeometry(0.09, 0.16, 10), m); ponta.position.set(0, 0.42, 0); ponta.rotation.z = 0.4; g.add(ponta);
  const pupilas = [];
  for (const s of [-1, 1]) { const o = esfera(0.06, 10, 8, mat(null, 0xffffff, { emissive: 0x303030 }), s * 0.08, 0.2, 0.2, g); pupilas.push(esfera(0.028, 8, 6, mat(null, 0x101010), 0, 0, 0.045, o)); }
  const boca = esfera(0.05, 8, 6, mat(null, 0x3a0a0a), 0, 0.07, 0.25, g, [1.4, 0.6, 0.5]);
  g.userData = { pupilas, boca };
  return g;
}
