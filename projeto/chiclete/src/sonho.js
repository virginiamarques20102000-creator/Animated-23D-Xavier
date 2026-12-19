// Mundo DREAMCORE low poly (nostálgico, tipo CG dos anos 90): noite roxa com raios e estrelas, sol gigante
// com rosto dormindo, caminho que brilha em ciano (cáusticas), cogumelos pintados, flores azuis que brilham,
// casinhas tortas com janelas acesas, pedras flutuando, espetos de bala, gnomo no cogumelo, e no fim do
// caminho um trono-privada em cima de uma escadaria, com velas e um monstro azul de coroa.
import * as THREE from "three";
import { mat, tex, noise, stains, box, boxM, plane, cyl, esfera, rng, lerp, clamp } from "../../ps1b/src/motor.js";
import { criaBoneco } from "../../ps1b/src/boneco.js";
import { criaEmo } from "./emo.js";

const cs = (r, g, b, a = 1) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;

function ceuTex(espiral = false) {
  const c = document.createElement("canvas"); c.width = 1024; c.height = 512; const g = c.getContext("2d");
  const gr = g.createLinearGradient(0, 0, 0, 512); gr.addColorStop(0, "#0a0420"); gr.addColorStop(0.3, "#2a0e6a"); gr.addColorStop(0.48, "#6a2ad0"); gr.addColorStop(0.52, "#3a1a7a"); gr.addColorStop(1, "#100820");
  g.fillStyle = gr; g.fillRect(0, 0, 1024, 512);
  const R = rng(espiral ? 77 : 33);
  // nebulosa: manchas roxas/rosas
  for (let i = 0; i < 260; i++) { const x = R() * 1024, y = 60 + R() * 220, r = 20 + R() * 70; const q = g.createRadialGradient(x, y, 0, x, y, r); const col = R() < 0.5 ? [150, 60, 255] : [255, 90, 220]; q.addColorStop(0, cs(...col, 0.16)); q.addColorStop(1, cs(...col, 0)); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); }
  // estrelas
  for (let i = 0; i < 1400; i++) { g.fillStyle = cs(255, 240, 255, 0.4 + R() * 0.6); const s = R() < 0.06 ? 2 : 1; g.fillRect(R() * 1024 | 0, R() * 260 | 0, s, s); }
  if (espiral) {
    // galáxia em espiral gigante
    for (let i = 0; i < 9000; i++) { const t = R() * 7.5, br = R() < 0.5 ? 0 : Math.PI; const rr = 8 + t * 26 + R() * 14; const a = t * 1.3 + br + R() * 0.5;
      const x = 512 + Math.cos(a) * rr * 1.6, y = 150 + Math.sin(a) * rr * 0.75; g.fillStyle = cs(255, 180 + R() * 75, 255, 0.25 + R() * 0.5); g.fillRect(x, y, 2, 2); }
    const q = g.createRadialGradient(512, 150, 0, 512, 150, 60); q.addColorStop(0, "rgba(255,250,220,0.95)"); q.addColorStop(1, "rgba(255,200,255,0)"); g.fillStyle = q; g.fillRect(440, 90, 150, 120);
  } else {
    // raios roxos
    g.strokeStyle = "rgba(230,200,255,0.85)"; g.lineWidth = 2;
    for (let k = 0; k < 6; k++) { let x = 80 + R() * 860, y = 40; g.beginPath(); g.moveTo(x, y); while (y < 230) { x += (R() - 0.5) * 30; y += 8 + R() * 14; g.lineTo(x, y); } g.stroke(); }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearFilter;
  return t;
}

function causticaTex() {
  const c = document.createElement("canvas"); c.width = 128; c.height = 128; const g = c.getContext("2d");
  g.fillStyle = "#10a8c8"; g.fillRect(0, 0, 128, 128);
  const R = rng(91); const pts = []; for (let i = 0; i < 26; i++) pts.push([R() * 128, R() * 128]);
  const img = g.getImageData(0, 0, 128, 128);
  for (let y = 0; y < 128; y++) for (let x = 0; x < 128; x++) {
    let d1 = 1e9, d2 = 1e9;
    for (const [px, py] of pts) for (const ox of [-128, 0, 128]) for (const oy of [-128, 0, 128]) { const d = Math.hypot(x - px - ox, y - py - oy); if (d < d1) { d2 = d1; d1 = d; } else if (d < d2) d2 = d; }
    const e = Math.max(0, 1 - (d2 - d1) / 7); // brilho nas bordas das células
    const i = (y * 128 + x) * 4; img.data[i] = 10 + e * 160; img.data[i + 1] = 30 + e * 225; img.data[i + 2] = 60 + e * 195; img.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter;
  return t;
}

// rosto do sol (dormindo / olhando / sorrindo)
function rostoSol(estado) {
  return tex(128, 128, (g) => {
    noise(g, 128, 128, [220, 90, 30], 40, 120, 2); stains(g, 128, 128, "rgb(140,40,10)", 60, 121, 0.4); stains(g, 128, 128, "rgb(255,170,60)", 40, 122, 0.35);
    for (const s of [-1, 1]) {
      const ex = 64 + s * 24, ey = 56;
      g.fillStyle = "rgba(90,20,10,0.6)"; g.beginPath(); g.ellipse(ex, ey, 18, 11, 0, 0, Math.PI * 2); g.fill();
      if (estado === "dorme") { g.strokeStyle = "#3a0a04"; g.lineWidth = 3; g.beginPath(); g.moveTo(ex - 14, ey); g.quadraticCurveTo(ex, ey + 6, ex + 14, ey); g.stroke(); }
      else {
        g.fillStyle = "#f4ecd8"; g.beginPath(); g.ellipse(ex, ey + 1, 14, estado === "olha" ? 6 : 8, 0, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#1a1008"; g.beginPath(); g.arc(ex + (estado === "olha" ? -s * 0 - 6 : 0), ey + 1, 4.5, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#c86a30"; g.fillRect(ex - 15, ey - 7, 30, estado === "olha" ? 4 : 2); // pálpebra pesada
      }
    }
    g.fillStyle = "rgba(120,30,10,0.7)"; g.beginPath(); g.ellipse(64, 80, 7, 12, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#8a1010";
    if (estado === "sorri") { g.beginPath(); g.moveTo(34, 96); g.quadraticCurveTo(64, 126, 94, 96); g.quadraticCurveTo(64, 108, 34, 96); g.fill(); g.fillStyle = "#f4ecd8"; for (let x = 42; x < 88; x += 7) g.fillRect(x, 100 + Math.abs(x - 64) * -0.15, 5, 5); }
    else { g.beginPath(); g.ellipse(64, 100, 18, 6, 0, 0, Math.PI * 2); g.fill(); g.fillStyle = "#b02a1a"; g.fillRect(48, 98, 32, 3); }
  });
}

function rostoMonstro(olho) {
  return tex(128, 128, (g) => {
    noise(g, 128, 128, [40, 70, 200], 36, 130, 2); stains(g, 128, 128, "rgb(20,30,120)", 50, 131, 0.5);
    for (const s of [-1, 1]) {
      g.fillStyle = "#101040"; g.beginPath(); g.ellipse(64 + s * 26, 48, 20, 13, s * 0.3, 0, Math.PI * 2); g.fill();
      if (olho === "fechado") { g.fillStyle = "#2a3aa0"; g.fillRect(64 + s * 26 - 16, 46, 32, 4); continue; }
      g.fillStyle = "#ffd820"; g.beginPath(); g.ellipse(64 + s * 26, 48, 15, olho === "arregalado" ? 11 : 8, s * 0.3, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#101010"; g.fillRect(64 + s * 26 - 2, 40, 4, 16);
    }
    g.fillStyle = "#200820"; g.beginPath(); g.ellipse(64, 98, 40, 16, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#f8f0e0"; for (let x = 28; x < 100; x += 8) { g.beginPath(); g.moveTo(x, 86); g.lineTo(x + 4, 98); g.lineTo(x + 8, 86); g.fill(); g.beginPath(); g.moveTo(x, 112); g.lineTo(x + 4, 102); g.lineTo(x + 8, 112); g.fill(); }
  });
}

function cogumelo(R, x, z, h, rc, cor, parent) {
  const g = new THREE.Group(); g.position.set(x, 0, z); parent.add(g);
  cyl(rc * 0.28, rc * 0.36, h, 7, mat(tex(8, 16, (k) => noise(k, 8, 16, [220, 210, 190], 20, 140, 1)), 0xffffff), 0, h / 2, 0, g);
  const capT = tex(32, 16, (k) => { noise(k, 32, 16, cor, 20, 141, 1); const RR = rng(142); for (let i = 0; i < 14; i++) { k.fillStyle = "#e8e0ff"; const xx = RR() * 32, yy = RR() * 12; k.fillRect(xx, yy, 2 + (RR() * 2 | 0), 2); } });
  const cap = new THREE.Mesh(new THREE.SphereGeometry(rc, 10, 6, 0, Math.PI * 2, 0, Math.PI * 0.5), mat(capT, 0xffffff, { emissive: 0x100818 }));
  cap.position.y = h; cap.scale.y = 0.6; cap.castShadow = true; g.add(cap);
  const base = new THREE.Mesh(new THREE.CircleGeometry(rc, 10), mat(null, 0xd8c8b0)); base.rotation.x = Math.PI / 2; base.position.y = h; g.add(base);
  return g;
}

function casinha(x, z, ry, s, parent) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; g.scale.setScalar(s); parent.add(g);
  const madeira = mat(tex(16, 16, (k) => { noise(k, 16, 16, [120, 80, 60], 26, 150, 1); k.fillStyle = "rgba(30,15,10,0.5)"; for (let y = 0; y < 16; y += 4) k.fillRect(0, y, 16, 1); }), 0xffffff);
  const corpo = boxM(2, 2.4, 1.8, madeira, 0, 1.2, 0, g, 1); corpo.rotation.z = 0.06;
  const telhado = new THREE.Mesh(new THREE.ConeGeometry(1.7, 1.8, 4), mat(tex(16, 16, (k) => noise(k, 16, 16, [60, 40, 90], 30, 151, 2)), 0xffffff)); telhado.position.set(0.1, 3.2, 0); telhado.rotation.set(0, Math.PI / 4, 0.12); telhado.castShadow = true; g.add(telhado);
  const luz = mat(null, 0x000000, { emissive: 0xffc040, ei: 2.2, solo: 1 });
  for (const [wx, wy] of [[-0.5, 1.5], [0.5, 1.5], [0.4, 2.3]]) box(0.36, 0.42, 0.05, luz, wx, wy, 0.92, g, false);
  box(0.5, 0.9, 0.05, mat(null, 0x3a2010), -0.2, 0.45, 0.92, g);
  return g;
}

// esfera com o rosto projetado de frente (sem esticar em volta) + material de trás
function esferaRosto(r, matFrente, matTras) {
  let g = new THREE.SphereGeometry(r, 22, 16).toNonIndexed();
  const p = g.attributes.position, uv = g.attributes.uv; g.clearGroups();
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / (2 * r) * 1.08 + 0.5, p.getY(i) / (2 * r) * 1.08 + 0.5);
  let atual = -1, ini = 0;
  for (let tri = 0; tri < p.count / 3; tri++) {
    const zc = (p.getZ(tri * 3) + p.getZ(tri * 3 + 1) + p.getZ(tri * 3 + 2)) / 3; const m = zc > r * 0.15 ? 0 : 1;
    if (m !== atual) { if (atual >= 0) g.addGroup(ini, tri * 3 - ini, atual); atual = m; ini = tri * 3; }
  }
  g.addGroup(ini, p.count - ini, atual); g.computeVertexNormals();
  return new THREE.Mesh(g, [matFrente, matTras]);
}

export function criaSonho(op = {}) {
  const cena = new THREE.Scene();
  cena.background = new THREE.Color(0x0c0624);
  cena.fog = new THREE.FogExp2(0x160a3a, 0.013);
  const R = rng(400);
  const ceuN = ceuTex(false), ceuE = ceuTex(true);
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(220, 32, 16), new THREE.MeshBasicMaterial({ map: ceuN, side: THREE.BackSide, fog: false })); cena.add(ceu);

  // chão de grama escura com flores
  const grama = mat(tex(64, 64, (g) => { noise(g, 64, 64, [30, 70, 40], 30, 401, 2); stains(g, 64, 64, "rgb(10,30,20)", 40, 402, 0.5); stains(g, 64, 64, "rgb(60,120,60)", 30, 403, 0.3); }, [40, 40]), 0xffffff);
  const chao = plane(200, 200, grama); chao.rotation.x = -Math.PI / 2; cena.add(chao);
  // caminho brilhante (cáusticas ciano animadas)
  const ct = causticaTex(); ct.repeat.set(1.6, 30);
  const caminho = plane(2.6, 70, mat(ct, 0xffffff, { basic: true, solo: 1 })); caminho.rotation.x = -Math.PI / 2; caminho.position.set(0, 0.012, -25); cena.add(caminho);
  const bordas = mat(tex(16, 16, (g) => noise(g, 16, 16, [70, 60, 90], 30, 404, 2)), 0xffffff);
  for (const sx of [-1.4, 1.4]) boxM(0.25, 0.12, 70, bordas, sx, 0.06, -25, cena, 1);
  // pedrinhas laranjas acesas na beira do caminho
  const brasa = mat(null, 0x000000, { emissive: 0xff7a18, ei: 2.5, solo: 1 });
  for (let z = 8; z > -58; z -= 1.3) for (const sx of [-1, 1]) { const b = box(0.16, 0.05, 0.12, brasa, sx * (1.7 + R() * 0.8), 0.03, z + R(), cena, false); b.rotation.y = R() * 3; }
  // flores azuis que brilham
  const flor = mat(null, 0x6080ff, { emissive: 0x3050ff, ei: 1.4, solo: 1 });
  for (let i = 0; i < 260; i++) { const x = (R() < 0.5 ? -1 : 1) * (1.9 + R() * 7), z = 8 - R() * 64; const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.06 + R() * 0.05, 0), flor); f.position.set(x, 0.12 + R() * 0.15, z); cena.add(f); }
  // cogumelos
  const corCog = [[70, 40, 120], [40, 40, 60], [140, 30, 60], [30, 60, 130]];
  for (let i = 0; i < 26; i++) { const x = (R() < 0.5 ? -1 : 1) * (2.6 + R() * 9), z = 6 - R() * 56; cogumelo(R, x, z, 0.6 + R() * 2.4, 0.5 + R() * 1.4, corCog[i % 4], cena); }
  // casinhas tortas
  for (const [x, z, ry, s] of [[-5, -3, 0.5, 1], [5.5, -8, -0.6, 1.1], [-6, -15, 0.3, 1.2], [6, -19, -0.4, 0.9], [-4.5, -28, 0.6, 1]]) casinha(x, z, ry, s, cena);
  // árvores tortas escuras
  const tronco = mat(tex(16, 32, (g) => noise(g, 16, 32, [40, 30, 40], 20, 405, 2)), 0xffffff);
  for (let i = 0; i < 14; i++) { const x = (R() < 0.5 ? -1 : 1) * (8 + R() * 10), z = -R() * 50; const t = new THREE.Group(); t.position.set(x, 0, z); cena.add(t); let y = 0, px = 0; for (let k = 0; k < 5; k++) { const c = cyl(0.25 - k * 0.04, 0.3 - k * 0.04, 1.6, 6, tronco, px, y + 0.8, 0, t); c.rotation.z = (R() - 0.5) * 0.7; px += Math.sin(c.rotation.z) * -0.8; y += 1.45; } }
  // pedras flutuando
  const pedra = mat(tex(16, 16, (g) => noise(g, 16, 16, [80, 70, 100], 40, 406, 2)), 0xffffff);
  const pedras = []; for (let i = 0; i < 12; i++) { const p = new THREE.Mesh(new THREE.DodecahedronGeometry(0.5 + R() * 1.2, 0), pedra); p.position.set((R() - 0.5) * 30, 6 + R() * 10, -10 - R() * 40); p.castShadow = true; cena.add(p); pedras.push({ p, f: R() * 6, y0: p.position.y }); }
  // espetos de bala (milho doce)
  const bala = mat(tex(8, 16, (g) => { g.fillStyle = "#f0f0f0"; g.fillRect(0, 0, 8, 5); g.fillStyle = "#ff8a10"; g.fillRect(0, 5, 8, 5); g.fillStyle = "#e02020"; g.fillRect(0, 10, 8, 6); }), 0xffffff, { emissive: 0x200800 });
  for (let i = 0; i < 16; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.4, 1.6 + R(), 6), bala); c.position.set((R() < 0.5 ? -1 : 1) * (3 + R() * 6), 0.8, -32 - R() * 16); c.rotation.z = (R() - 0.5) * 0.4; c.castShadow = true; cena.add(c); }

  // sol gigante com rosto + raios de fogo
  const sol = new THREE.Group(); sol.position.set(4, 26, -75); cena.add(sol);
  const rostos = { dorme: rostoSol("dorme"), olha: rostoSol("olha"), sorri: rostoSol("sorri") };
  const solM = new THREE.MeshBasicMaterial({ map: rostos.dorme, fog: false });
  const solTras = new THREE.MeshBasicMaterial({ color: 0xc04010, fog: false });
  const solRosto = esferaRosto(9, solM, solTras); sol.add(solRosto);
  const fogo = new THREE.MeshBasicMaterial({ map: tex(16, 32, (g) => { noise(g, 16, 32, [255, 150, 30], 60, 407, 2); g.fillStyle = "rgba(255,240,120,0.6)"; g.fillRect(5, 0, 6, 32); }), fog: false });
  for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2; const c = new THREE.Mesh(new THREE.ConeGeometry(1.5, 6, 5), fogo); c.position.set(Math.cos(a) * 11.5, Math.sin(a) * 11.5, -1); c.rotation.z = a - Math.PI / 2; sol.add(c); }
  const solLuz = new THREE.PointLight(0xff8040, 400, 120, 1.6); solLuz.position.set(4, 20, -60); cena.add(solLuz);

  // luzes
  cena.add(new THREE.HemisphereLight(0x9070ff, 0x102028, 1.25));
  const lua = new THREE.DirectionalLight(0xb0a0ff, 1.4); lua.position.set(-6, 12, 8); lua.castShadow = true; lua.shadow.mapSize.set(2048, 2048);
  const sc = lua.shadow.camera; sc.left = -10; sc.right = 10; sc.top = 10; sc.bottom = -10; sc.near = 1; sc.far = 50; lua.shadow.bias = -0.0006; cena.add(lua, lua.target);
  const caminhoLuz = new THREE.PointLight(0x40e0ff, 6, 8, 1.5); caminhoLuz.position.set(0, 0.6, 1); cena.add(caminhoLuz);

  // banco-cogumelo do Kevin e o rádio num cogumelinho
  const assento = cogumelo(R, 1.9, 1.5, 0.15, 0.55, [120, 30, 70], cena);
  const radioBase = cogumelo(R, 2.75, 1.3, 0.55, 0.3, [40, 40, 90], cena);
  const radio = new THREE.Group(); radio.position.set(2.75, 0.72, 1.3); radio.rotation.y = -0.5; cena.add(radio);
  const ferro = mat(null, 0x2a2e2a);
  const cxRadio = mat(tex(32, 16, (g) => { g.fillStyle = "#3a8a7a"; g.fillRect(0, 0, 32, 16); noise(g, 32, 16, [58, 138, 122], 18, 408, 1); g.fillStyle = "#e0d8c0"; g.fillRect(2, 2, 15, 12); g.fillStyle = "#3a3028"; for (let y = 3; y < 14; y += 2) for (let x = 3; x < 17; x += 2) g.fillRect(x, y, 1, 1); g.fillStyle = "#ffe890"; g.fillRect(19, 3, 11, 4); g.fillStyle = "#a01010"; g.fillRect(23, 3, 1, 4); g.fillStyle = "#d8d0c0"; g.fillRect(20, 9, 4, 4); g.fillRect(26, 9, 4, 4); }), 0xffffff, { emissive: 0x081810 });
  const corpo = new THREE.Mesh(new THREE.BoxGeometry(0.34, 0.2, 0.12), [mat(null, 0x2a6a5a), mat(null, 0x2a6a5a), mat(null, 0x2a6a5a), mat(null, 0x2a6a5a), cxRadio, mat(null, 0x2a6a5a)]);
  corpo.position.y = 0.1; corpo.castShadow = true; radio.add(corpo);
  const alca = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.012, 4, 10, Math.PI), ferro); alca.position.y = 0.2; radio.add(alca);
  const antena = cyl(0.004, 0.006, 0.5, 4, mat(null, 0xd0d0d0), 0.13, 0.42, 0, radio); antena.rotation.z = -0.5;

  // gnomo num cogumelo do outro lado do caminho
  cogumelo(R, -2.2, -1.2, 0.5, 0.6, [60, 40, 80], cena);
  const gnomo = criaBoneco({ camisa: 0x8a2030, calca: 0x3a2a60, sapato: 0x2a1a10, pele: [230, 170, 150], cabelo: [235, 235, 235], seed: 31, barba: false, bigode: false, idade: 1, barriga: 1.3, largura: 1.2, mancha: false });
  gnomo.scale.setScalar(0.62); gnomo.position.set(-2.2, 0.32, -1.2); gnomo.rotation.y = 0.5; cena.add(gnomo);
  { const JJ = gnomo.userData.J; const branco = mat(null, 0xf0f0f0); const barba = new THREE.Mesh(new THREE.ConeGeometry(0.11, 0.3, 7), branco); barba.position.set(0, 0.0, 0.085); barba.rotation.x = Math.PI + 0.2; JJ.pescoco.add(barba);
    const chapeu = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.5, 7), mat(null, 0x2030a0)); chapeu.position.set(0, 0.48, -0.03); chapeu.rotation.x = -0.25; JJ.pescoco.add(chapeu);
    esfera(0.045, 8, 6, mat(null, 0xff7090), 0, 0.2, 0.12, JJ.pescoco); }

  // trono-privada no fim do caminho: escadaria, privada com coroa, velas, monstro azul atrás
  const trono = new THREE.Group(); trono.position.set(0, 0, -20); cena.add(trono);
  const pedraRoxa = mat(tex(16, 16, (g) => { noise(g, 16, 16, [90, 70, 160], 30, 409, 2); g.fillStyle = "rgba(20,10,40,0.6)"; g.fillRect(0, 15, 16, 1); g.fillRect(8, 0, 1, 16); }), 0xffffff);
  for (let i = 0; i < 5; i++) boxM(3.6 - i * 0.4, 0.22, 0.6, pedraRoxa, 0, 0.11 + i * 0.22, 1.5 - i * 0.5, trono, 1);
  boxM(2.2, 1.1, 1.6, pedraRoxa, 0, 0.55, -0.6, trono, 1);
  const branco = mat(null, 0xf0f2f8, { emissive: 0x101018 }), ouro = mat(null, 0xe0b030, { emissive: 0x403008 });
  cyl(0.2, 0.24, 0.42, 10, branco, 0, 1.31, -0.45, trono);
  const tampo = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.045, 5, 12), branco); tampo.rotation.x = Math.PI / 2; tampo.position.set(0, 1.53, -0.45); trono.add(tampo);
  box(0.5, 0.6, 0.2, branco, 0, 1.6, -0.78, trono);
  for (let i = 0; i < 5; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.05, 0.3, 5), ouro); c.position.set(-0.2 + i * 0.1, 2.05, -0.78); trono.add(c); }
  const chama = mat(null, 0x000000, { emissive: 0xffa020, ei: 1.6, solo: 1 }), cera = mat(null, 0xf0e8d0);
  const velas = [];
  for (const [x, z, h] of [[-1.5, 1.2, 0.5], [1.5, 1.2, 0.6], [-1.2, -0.3, 0.8], [1.2, -0.3, 0.7], [-0.9, 0.3, 0.4], [0.95, 0.4, 0.45]]) { cyl(0.06, 0.07, h, 6, cera, x, 1.1 + h / 2, z, trono); const ch = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.12, 5), chama); ch.position.set(x, 1.1 + h + 0.07, z); trono.add(ch); velas.push(ch); }
  const velaLuz = new THREE.PointLight(0xffa040, 2.5, 6, 1.5); velaLuz.position.set(0, 2.2, 0.6); trono.add(velaLuz);
  const rostosM = { aberto: rostoMonstro("aberto"), arregalado: rostoMonstro("arregalado"), fechado: rostoMonstro("fechado") };
  const monstro = esferaRosto(2.4, new THREE.MeshLambertMaterial({ map: rostosM.aberto, emissive: 0x202060, flatShading: true }), mat(null, 0x2a40b0));
  monstro.position.set(0, 3.6, -2.4); monstro.scale.set(1, 0.9, 0.8); trono.add(monstro);
  for (let i = 0; i < 5; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.25, 1.4, 5), ouro); c.position.set(-1.0 + i * 0.5, 6.0 + (i % 2) * 0.3, -2.4); trono.add(c); }
  for (const s of [-1, 1]) { const ch = new THREE.Mesh(new THREE.ConeGeometry(0.5, 1.8, 5), mat(null, 0x3050c0)); ch.position.set(s * 2.3, 4.6, -2.4); ch.rotation.z = -s * 0.8; trono.add(ch); }

  // a mãe: só a cabeça, gigante, no céu (lembrança)
  const vestido = tex(64, 64, (g) => noise(g, 64, 64, [196, 90, 120], 10, 410, 2));
  const mae = criaBoneco({ camisaTex: vestido, calca: 0xc45a78, pele: [176, 124, 92], cabelo: [40, 26, 20], seed: 9, barba: false, bigode: false, idade: 1, mancha: false });
  { const cab = mat(tex(16, 16, (g) => noise(g, 16, 16, [40, 26, 20], 22, 411, 1)), 0xffffff); const nuca = new THREE.Mesh(new THREE.CapsuleGeometry(0.1, 0.22, 3, 8), cab); nuca.position.set(0, 0.12, -0.06); nuca.scale.set(1.1, 1, 0.6); mae.userData.J.pescoco.add(nuca); }
  mae.traverse((o) => { if (o.isMesh) { let p = o, dentro = false; while (p) { if (p === mae.userData.J.pescoco) dentro = true; p = p.parent; } o.visible = dentro; } });
  const basico = (m) => new THREE.MeshBasicMaterial({ map: m.map, color: 0xd8c8c0, fog: false });
  mae.traverse((o) => { if (o.isMesh) { o.material = Array.isArray(o.material) ? o.material.map(basico) : basico(o.material); o.castShadow = false; } });
  mae.userData.J.matRosto = mae.userData.J.cab.material[0];
  mae.scale.setScalar(55); cena.add(mae); mae.updateMatrixWorld(true);
  { const h = mae.userData.J.cab.getWorldPosition(new THREE.Vector3()); mae.position.add(new THREE.Vector3(-1, 20, -50).sub(h)); }
  mae.visible = false;
  const maeLuz = new THREE.PointLight(0xffd0a0, 0, 80, 1.0); maeLuz.position.set(-1, 22, -25); cena.add(maeLuz);

  // Kevin
  const kevin = criaEmo({ jaleco: op.jaleco ?? true }); kevin.position.set(1.9, 0, 1.5); cena.add(kevin);

  // objetos de cena: bola de chiclete, caixa, pedacinhos, pum, suor, máscara
  const rosa = mat(null, 0xff6fae, { emissive: 0x501830, transp: true, opacity: 0.93, solo: 1 });
  const bola = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), rosa); bola.visible = false; cena.add(bola);
  const caixa = new THREE.Group(); cena.add(caixa); caixa.visible = false;
  const rotulo = mat(tex(32, 16, (g) => { g.fillStyle = "#ff5aa0"; g.fillRect(0, 0, 32, 16); g.fillStyle = "#ffffff"; g.font = "bold 7px monospace"; g.fillText("CHICLE", 3, 7); g.fillStyle = "#ffe040"; g.fillText("TUTTI", 5, 14); }), 0xffffff);
  caixa.add(new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.09, 0.06), [mat(null, 0xff5aa0), mat(null, 0xff5aa0), mat(null, 0xff8ac0), mat(null, 0xff5aa0), rotulo, rotulo]));
  const pedacos = []; for (let i = 0; i < 9; i++) pedacos.push(box(0.03, 0.012, 0.02, mat(null, 0xffc0dc, { emissive: 0x301020 }), 0, -10, 0, cena));
  const pum = []; for (let i = 0; i < 44; i++) { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), mat(null, 0x9ad040, { emissive: 0x3a6a08, transp: true, opacity: 0.6, solo: 1 })); m.visible = false; cena.add(m); pum.push(m); }
  const suor = []; for (let i = 0; i < 6; i++) suor.push(esfera(0.012, 6, 4, mat(null, 0xa0d8ff, { emissive: 0x204060, transp: true, opacity: 0.85, solo: 1 }), 0, -10, 0, cena, [1, 1.5, 1]));
  const mascara = new THREE.Mesh(new THREE.SphereGeometry(0.15, 12, 9, 0, Math.PI * 2, 0, Math.PI * 0.62), mat(null, 0xff6fae, { emissive: 0x401020, solo: 1 })); mascara.visible = false; cena.add(mascara);

  return { cena, maeLuz, solM, ceu, ceuN, ceuE, ct, sol, solRosto, rostos, pedras, velas, monstro, rostosM, trono, mae, kevin, gnomo, radio, bola, caixa, pedacos, pum, suor, mascara, lua };
}

export function quadroSonho(S, t) {
  S.ct.offset.set(Math.sin(t * 0.3) * 0.1, -t * 0.08);
  S.pedras.forEach((o, i) => { o.p.position.y = o.y0 + Math.sin(t * 0.8 + o.f) * 0.4; o.p.rotation.set(t * 0.1 + i, t * 0.13, 0); });
  S.sol.rotation.z = Math.sin(t * 0.4) * 0.05;
  S.velas.forEach((v, i) => v.scale.set(1, 1 + Math.sin(t * 13 + i * 2) * 0.2, 1));
}
