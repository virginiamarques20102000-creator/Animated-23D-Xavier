// Objetos do vídeo do COCÔ: vombate low poly, cubinhos de cocô, beterraba, bactérias com olhinhos,
// e os desenhos do quadro-negro (bumbum com seta e a tabela dos 7 tipos de cocô).
import * as THREE from "three";
import { mat, tex, noise, esfera, cyl, box, rng } from "../../ps1b/src/motor.js";

export const marrom = () => mat(tex(16, 16, (g) => noise(g, 16, 16, [104, 66, 36], 22, 1201, 2)), 0xffffff);

export function criaVombate() {
  const g = new THREE.Group(); const pelo = mat(tex(16, 16, (k) => noise(k, 16, 16, [128, 100, 72], 26, 1202, 2)), 0xffffff);
  const escuro = mat(null, 0x1a1210), rosa = mat(null, 0x6a4a44);
  esfera(0.34, 10, 8, pelo, 0, 0.3, 0, g, [1, 0.78, 1.3]);                 // corpo (gordinho)
  const corpo = g.children[0];
  const cabG = new THREE.Group(); cabG.position.set(0, 0.33, 0.4); g.add(cabG);
  esfera(0.19, 12, 9, pelo, 0, 0, 0, cabG, [1.15, 0.9, 1]);                 // cabeça larga
  const focinho = esfera(0.09, 9, 7, escuro, 0, -0.03, 0.17, cabG, [1.3, 0.8, 0.6]);   // focinho preto
  const orelhas = [], olhosV = [], pernas = [];
  for (const s of [-1, 1]) {
    orelhas.push(esfera(0.05, 6, 4, pelo, s * 0.13, 0.17, -0.04, cabG, [0.8, 1.1, 0.5]));
    const o = esfera(0.03, 7, 5, mat(null, 0xffffff, { emissive: 0x404040 }), s * 0.09, 0.07, 0.15, cabG); esfera(0.018, 5, 4, escuro, 0, 0, 0.02, o); olhosV.push(o);
    for (const z of [-0.25, 0.25]) { const p = new THREE.Group(); p.position.set(s * 0.2, 0.16, z); g.add(p); cyl(0.07, 0.06, 0.16, 8, pelo, 0, -0.08, 0, p); pernas.push(p); }
  }
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  // anda (perninhas alternadas), fareja (focinho mexe), pisca, mexe a orelha, respira
  g.userData.anima = (t, anda = 0) => {
    pernas.forEach((p, i) => (p.rotation.x = anda ? Math.sin(t * 14 + (i % 2 ? Math.PI : 0) + (i > 1 ? Math.PI : 0)) * 0.5 : 0));
    cabG.rotation.set(Math.sin(t * 2.1) * 0.08 + (anda ? Math.sin(t * 14) * 0.05 : 0), Math.sin(t * 0.9) * 0.25, 0);
    focinho.scale.set(1.3 + Math.max(0, Math.sin(t * 11)) * 0.12, 0.8, 0.6);
    const pisca = (t % 3.1) < 0.12 ? 0.1 : 1; olhosV.forEach((o) => (o.scale.y = pisca));
    orelhas.forEach((o, i) => (o.rotation.z = Math.max(0, Math.sin(t * 1.7 + i * 3)) ** 8 * 0.6 * (i ? 1 : -1)));
    corpo.scale.set(1, 0.78 * (1 + Math.sin(t * 2.4) * 0.025), 1.3);
  };
  return g;
}

export function criaCubos(n) {
  const m = marrom(); const out = [];
  for (let i = 0; i < n; i++) { const c = box(0.085, 0.085, 0.085, m, 0, -10, 0); c.castShadow = true; out.push(c); }
  return out;
}

export function criaBeterraba() {
  const g = new THREE.Group();
  esfera(0.055, 9, 7, mat(null, 0x8a1040, { emissive: 0x200410 }), 0, 0, 0, g, [1, 0.95, 1]);
  const rabo = new THREE.Mesh(new THREE.ConeGeometry(0.012, 0.05, 5), mat(null, 0x6a1030)); rabo.position.y = -0.06; rabo.rotation.x = Math.PI; g.add(rabo);
  for (let i = 0; i < 3; i++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.09, 4), mat(null, 0x3a9a30)); f.position.set((i - 1) * 0.015, 0.08, 0); f.rotation.z = (i - 1) * 0.4; g.add(f); }
  return g;
}

export function criaBacterias(cena, n = 16) {
  const R = rng(1300); const out = [];
  for (let i = 0; i < n; i++) {
    const cor = [0x60e060, 0xc0f040, 0x40d0a0, 0xf0a0ff][i % 4];
    const b = new THREE.Group(); const corpo = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.07, 3, 8), mat(null, cor, { emissive: cor, ei: 0.35 })); corpo.rotation.z = Math.PI / 2; b.add(corpo);
    for (const s of [-1, 1]) { const o = esfera(0.016, 6, 4, mat(null, 0xffffff, { emissive: 0x505050 }), s * 0.02, 0.025, 0.03, b); esfera(0.008, 5, 3, mat(null, 0x101010), 0, 0, 0.01, o); }
    b.userData = { r: 0.25 + R() * 0.35, f: R() * 6, h: (R() - 0.5) * 0.3, v: 0.8 + R() * 1.2 };
    b.position.y = -10; cena.add(b); out.push(b);
  }
  return out;
}

export function quadroBumbum() {
  return tex(176, 120, (g) => {
    g.fillStyle = "#1c2420"; g.fillRect(0, 0, 176, 120); g.strokeStyle = "#e8e8d8"; g.lineWidth = 2;
    g.beginPath(); g.arc(62, 62, 26, Math.PI * 0.5, Math.PI * 1.5, true); g.stroke();   // bumbum ( | )
    g.beginPath(); g.arc(98, 62, 26, Math.PI * 1.5, Math.PI * 0.5, true); g.stroke();
    g.beginPath(); g.moveTo(80, 44); g.lineTo(80, 82); g.stroke();
    g.strokeStyle = "#ff7ab8"; g.lineWidth = 3; g.beginPath(); g.moveTo(140, 100); g.lineTo(88, 72); g.stroke(); g.beginPath(); g.moveTo(88, 72); g.lineTo(100, 72); g.moveTo(88, 72); g.lineTo(94, 82); g.stroke();
    g.fillStyle = "#e8e8d8"; g.font = "bold 13px monospace"; g.fillText("ANUS?", 120, 26);
    g.strokeStyle = "#8a6a4a"; g.lineWidth = 6; g.strokeRect(0, 0, 176, 120);
  });
}

// os 7 tipos (desenho simples de cada um), usado no quadro e na tela grande
export function desenhaTipo(g, i, x, y, s) {
  g.fillStyle = "#7a4a24"; const c = (a, b, r) => { g.beginPath(); g.arc(x + a * s, y + b * s, r * s, 0, 7); g.fill(); };
  if (i === 0) { c(0, 0, 3); c(8, 1, 2.6); c(15, -1, 3); c(22, 1, 2.4); }
  else if (i === 1) { for (let k = 0; k < 6; k++) c(k * 4.5, Math.sin(k * 2) * 1.2, 3.4); }
  else if (i === 2) { g.fillRect(x - 2 * s, y - 3 * s, 26 * s, 6 * s); g.strokeStyle = "#3a2010"; g.lineWidth = s; for (let k = 2; k < 24; k += 5) { g.beginPath(); g.moveTo(x + k * s, y - 3 * s); g.lineTo(x + (k + 1) * s, y); g.stroke(); } }
  else if (i === 3) { g.beginPath(); g.moveTo(x - 2 * s, y); g.bezierCurveTo(x + 6 * s, y - 8 * s, x + 16 * s, y + 8 * s, x + 26 * s, y); g.lineWidth = 6 * s; g.strokeStyle = "#7a4a24"; g.stroke(); }
  else if (i === 4) { c(0, 0, 3.5); c(9, -1, 4); c(18, 1, 3.6); }
  else if (i === 5) { for (let k = 0; k < 9; k++) c(k * 3 + Math.sin(k * 3) * 1.5, Math.cos(k * 2.3) * 2, 2.2 + (k % 3) * 0.6); }
  else { g.fillStyle = "#9a6a3a"; g.beginPath(); g.ellipse(x + 12 * s, y + 1 * s, 15 * s, 4 * s, 0, 0, 7); g.fill(); }
}

export function quadroTabela() {
  return tex(176, 120, (g) => {
    g.fillStyle = "#1c2420"; g.fillRect(0, 0, 176, 120); g.fillStyle = "#e8e8d8"; g.font = "bold 10px monospace"; g.fillText("7 TIPOS DE COCÔ", 40, 14);
    for (let i = 0; i < 7; i++) { g.fillStyle = "#e8e8d8"; g.font = "9px monospace"; g.fillText(String(i + 1), 18, 30 + i * 13); desenhaTipo(g, i, 40, 27 + i * 13, 1.2); }
    g.strokeStyle = "#8a6a4a"; g.lineWidth = 6; g.strokeRect(0, 0, 176, 120);
  });
}

// coala vizinho (fica abraçado no galho; fala os memes "É o quê?!" e "Eita, que fedô!" e desmaia)
export function criaCoala() {
  const g = new THREE.Group(); const corpo = new THREE.Group(); g.add(corpo);
  const pelo = mat(tex(16, 16, (k) => noise(k, 16, 16, [150, 150, 158], 22, 1701, 2)), 0xffffff), claro = mat(null, 0xe8e4e0), escuro = mat(null, 0x1a1618);
  esfera(0.2, 9, 7, pelo, 0, 0, 0, corpo, [1, 1.15, 0.95]);                         // corpo
  esfera(0.13, 8, 6, claro, 0, -0.02, 0.12, corpo, [1, 1.2, 0.6]);                   // barriga
  const cab = new THREE.Group(); cab.position.set(0, 0.27, 0.04); corpo.add(cab);
  esfera(0.17, 10, 8, pelo, 0, 0, 0, cab, [1.15, 1, 1]);
  for (const s of [-1, 1]) { esfera(0.1, 8, 6, pelo, s * 0.18, 0.08, -0.02, cab, [1, 1, 0.45]); esfera(0.065, 7, 5, claro, s * 0.18, 0.08, 0.02, cab, [1, 1, 0.3]); }
  esfera(0.055, 7, 5, escuro, 0, -0.02, 0.165, cab, [0.85, 1.25, 0.8]);             // narigão preto
  const olhosC = []; for (const s of [-1, 1]) { const o = esfera(0.03, 7, 5, mat(null, 0xffffff, { emissive: 0x303030 }), s * 0.075, 0.04, 0.14, cab); esfera(0.017, 5, 4, escuro, 0, 0, 0.022, o); olhosC.push(o); }
  const boca = esfera(0.03, 6, 4, mat(null, 0x501018), 0, -0.1, 0.14, cab, [1.2, 0.2, 0.5]);
  const bracos = []; for (const s of [-1, 1]) { const b = new THREE.Group(); b.position.set(s * 0.15, 0.12, 0.08); corpo.add(b); const c = new THREE.Mesh(new THREE.CapsuleGeometry(0.05, 0.16, 2, 6), pelo); c.position.y = -0.1; b.add(c); b.rotation.set(-1.2, 0, s * 0.5); bracos.push(b); }
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.CapsuleGeometry(0.055, 0.1, 2, 6), pelo); p.position.set(s * 0.12, -0.2, 0.08); p.rotation.x = -1.2; corpo.add(p); }
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  g.userData = { corpo, cab, boca, olhosC, bracos,
    respira: (t) => { corpo.scale.y = 1 + Math.sin(t * 2) * 0.02; cab.rotation.set(Math.sin(t * 1.3) * 0.08, Math.sin(t * 0.7) * 0.3, Math.sin(t * 0.9) * 0.08); },
    fala: (v) => { boca.scale.set(1.2, 0.2 + v * 1.6, 0.5); },
    olhos: (tipo) => olhosC.forEach((o) => o.scale.set(1, tipo === "fechado" ? 0.12 : tipo === "arregalado" ? 1.5 : 1, 1)) };
  return g;
}

// figurantes do deserto: canguru (pula), pássaro (bate asa), rolo de capim seco
export function criaCanguru() {
  const g = new THREE.Group(); const pelo = mat(null, 0xb86a3a), claro = mat(null, 0xe0b080), esc = mat(null, 0x201010);
  const corpo = esfera(0.3, 10, 8, pelo, 0, 0.75, 0, g, [0.8, 1.2, 0.9]); corpo.rotation.x = 0.5;
  esfera(0.18, 8, 6, claro, 0, 0.7, 0.18, g, [0.8, 1.1, 0.5]);
  const cab = new THREE.Group(); cab.position.set(0, 1.15, 0.2); g.add(cab);
  esfera(0.12, 9, 7, pelo, 0, 0, 0, cab, [0.9, 1, 1.3]); esfera(0.05, 6, 4, esc, 0, -0.02, 0.17, cab);
  for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.16, 5), pelo); o.position.set(s * 0.06, 0.14, -0.02); o.rotation.z = -s * 0.25; cab.add(o); esfera(0.02, 5, 4, esc, s * 0.05, 0.03, 0.1, cab); }
  const rabo = new THREE.Mesh(new THREE.ConeGeometry(0.08, 0.8, 6), pelo); rabo.position.set(0, 0.35, -0.42); rabo.rotation.x = -1.1; g.add(rabo);
  const pes = []; for (const s of [-1, 1]) { const p = new THREE.Group(); p.position.set(s * 0.15, 0.45, -0.05); g.add(p); const c = esfera(0.1, 7, 5, pelo, 0, -0.18, 0.05, p, [0.8, 1.8, 0.9]); const pe = esfera(0.05, 6, 4, pelo, 0, -0.4, 0.15, p, [1, 0.6, 3]); pes.push(p); }
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.03, 0.18, 2, 6), pelo); b.position.set(s * 0.12, 0.85, 0.22); b.rotation.x = -0.8; g.add(b); }
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  g.userData.pula = (fase) => { const f = fase % 1; const h = Math.sin(f * Math.PI); g.children.forEach(() => 0); pes.forEach((p) => (p.rotation.x = h * 0.8 - 0.3)); return Math.max(0, h) * 0.45; };
  return g;
}
export function criaPassaro(cor = 0xf0f0f0) {
  const g = new THREE.Group(); const m = mat(null, cor);
  esfera(0.07, 6, 4, m, 0, 0, 0, g, [0.8, 0.8, 1.6]); esfera(0.05, 6, 4, m, 0, 0.04, 0.1, g); const bico = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.06, 4), mat(null, 0x303030)); bico.rotation.x = Math.PI / 2; bico.position.set(0, 0.03, 0.17); g.add(bico);
  const crista = new THREE.Mesh(new THREE.ConeGeometry(0.02, 0.08, 4), mat(null, 0xf0d020)); crista.position.set(0, 0.1, 0.07); crista.rotation.x = -0.6; g.add(crista);
  const asas = []; for (const s of [-1, 1]) { const a = new THREE.Group(); g.add(a); const p = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.01, 0.1), m); p.position.x = s * 0.11; a.add(p); asas.push([a, s]); }
  g.userData.bate = (t) => asas.forEach(([a, s]) => (a.rotation.z = Math.sin(t * 18) * 0.7 * s));
  return g;
}
export function criaRolo() {
  const m = mat(null, 0xb89a60); const g = new THREE.Group();
  const R = rng(1900); for (let i = 0; i < 26; i++) { const c = new THREE.Mesh(new THREE.TorusGeometry(0.22 + R() * 0.06, 0.008, 3, 10), m); c.rotation.set(R() * 6, R() * 6, R() * 6); g.add(c); }
  return g;
}
