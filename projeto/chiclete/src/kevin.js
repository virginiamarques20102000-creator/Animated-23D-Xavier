// Kevin (o protagonista das histórias, NÃO o apresentador): adolescente emo esquisito, pele amarelada e oleosa,
// cheio de ESPINHAS, MELECA verde escorrendo do nariz (anima), cabelo seboso espetado com pontas verdes,
// olheira, lápis borrado fraco, camiseta de caveira e munhequeiras.
import * as THREE from "three";
import { mat, tex, noise, rng, esfera, cyl } from "../../ps1b/src/motor.js";
import { criaBoneco } from "../../ps1b/src/boneco.js";
import { camisaCaveira } from "./emo.js";

function rostoKevin(texRosto, olhos, boca) {
  const g = texRosto.image.getContext("2d"); const R = rng(77);
  // brilho de pele oleosa na testa e no nariz
  g.fillStyle = "rgba(255,255,230,0.18)"; g.beginPath(); g.ellipse(64, 40, 26, 8, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(64, 92, 4, 10, 0, 0, 7); g.fill();
  // espinhas: vermelhas inchadas, algumas com pontinha branca
  const lugares = [[40, 34], [52, 28], [80, 36], [92, 44], [30, 92], [36, 100], [96, 96], [100, 108], [88, 116], [44, 120], [64, 140], [58, 148], [74, 136], [26, 80], [106, 84], [70, 22], [48, 46], [86, 24]];
  for (const [x, y] of lugares) {
    const r = 2.2 + R() * 2.2;
    const gr = g.createRadialGradient(x, y, 0, x, y, r * 2.2); gr.addColorStop(0, "rgba(215,40,40,0.95)"); gr.addColorStop(0.5, "rgba(200,60,60,0.55)"); gr.addColorStop(1, "rgba(200,60,60,0)");
    g.fillStyle = gr; g.beginPath(); g.arc(x, y, r * 2.2, 0, 7); g.fill();
    if (R() < 0.6) { g.fillStyle = "rgba(255,250,215,0.95)"; g.beginPath(); g.arc(x - 0.4, y - 0.4, r * 0.45, 0, 7); g.fill(); }
  }
  // lápis borrado fraquinho + olho vermelho de sono
  for (const s of [-1, 1]) {
    const ex = 64 + s * 23, ey = 72;
    g.strokeStyle = "rgba(20,14,20,0.55)"; g.lineWidth = 2; g.beginPath(); g.ellipse(ex, ey + 1, 12, olhos === "arregalado" ? 8 : olhos === "fechado" ? 1.5 : 5.5, 0, 0, 7); g.stroke();
    g.fillStyle = "rgba(20,14,20,0.35)"; g.fillRect(ex - s * 2, ey + 6, 2, 7);
  }
  // monocelha grossa
  g.fillStyle = "rgba(40,28,18,0.9)"; for (let x = 34; x < 94; x += 2) g.fillRect(x, 57 + Math.sin((x - 34) / 60 * Math.PI) * -3 + (x % 6 === 0 ? 1 : 0), 2, 5);
  // meleca pintada saindo da narina esquerda
  g.fillStyle = "rgba(150,200,40,0.95)"; g.beginPath(); g.ellipse(57, 109, 3, 5, 0, 0, 7); g.fill();
  g.fillStyle = "rgba(220,255,140,0.8)"; g.fillRect(56, 106, 1, 3);
  // aparelho nos dentes quando abre a boca
  if (boca !== "fechada") { g.fillStyle = "#c8ccd4"; g.fillRect(52, 124, 24, 2); for (let x = 54; x < 76; x += 5) g.fillRect(x, 123, 2, 4); }
  texRosto.needsUpdate = true;
}

export function criaKevin() {
  const cabelo = [58, 44, 30];
  const bon = criaBoneco({ pele: [222, 204, 170], cabelo, camisaTex: camisaCaveira(), calca: 0x1c2a44, sapato: 0x0c0c0e,
    seed: 33, barba: false, bigode: false, idade: 0, largura: 0.8, olheira: 0.9, iris: [70, 90, 40], mancha: false, topete: 1.15 });
  const J = bon.userData.J;
  for (const k in J.rostos) { const [ol, bo] = k.split("_"); rostoKevin(J.rostos[k], ol, bo); }
  J.pescoco.scale.setScalar(1.08);
  // orelhas de abano
  J.pescoco.children.forEach((o) => { if (o.geometry && o.geometry.parameters && o.geometry.parameters.radius === 0.03) { o.scale.set(0.5, 1.9, 1.6); o.rotation.y = Math.sign(o.position.x) * 0.9; o.position.x *= 1.08; } });
  // cabelo seboso espetado, pontas verdes
  const seb = mat(tex(16, 16, (g) => noise(g, 16, 16, cabelo, 20, 801, 1)), 0xffffff);
  const verde = mat(null, 0x6ad020, { emissive: 0x1a3a00 });
  const R = rng(5);
  for (let i = 0; i < 13; i++) {
    const a = (i / 13) * Math.PI * 2, inc = 0.5 + R() * 0.4;
    const c = new THREE.Mesh(new THREE.ConeGeometry(0.026, 0.11 + R() * 0.05, 5), seb);
    c.position.set(Math.sin(a) * 0.075, 0.3 + Math.cos(a) * 0.01, Math.cos(a) * 0.06 - 0.01);
    c.rotation.set(Math.cos(a) * inc, 0, -Math.sin(a) * inc); c.castShadow = true; J.pescoco.add(c);
    const p = new THREE.Mesh(new THREE.ConeGeometry(0.011, 0.04, 4), verde); p.position.y = 0.06; c.add(p);
  }
  // meleca 3D pendurada no nariz (escala y anima: escorre e volta quando ele funga)
  const mel = new THREE.Group(); mel.position.set(-0.02, 0.185, 0.128); J.pescoco.add(mel);
  const gosma = mat(null, 0x9ad030, { emissive: 0x203a00 }); gosma.transparent = true; gosma.opacity = 0.9;
  const fio = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.009, 1, 6), gosma); fio.position.y = -0.5;
  const haste = new THREE.Group(); haste.add(fio); mel.add(haste);
  const pinga = new THREE.Mesh(new THREE.SphereGeometry(0.013, 7, 5), gosma); pinga.scale.set(1, 1.3, 1); mel.add(pinga);
  bon.userData.meleca = (comp) => { haste.scale.y = Math.max(comp, 0.001); pinga.position.y = -comp; };
  bon.userData.meleca(0.05);
  // munhequeiras listradas
  const lista = mat(tex(8, 8, (g) => { for (let y = 0; y < 8; y += 2) { g.fillStyle = "#c01830"; g.fillRect(0, y, 8, 1); g.fillStyle = "#101010"; g.fillRect(0, y + 1, 8, 1); } }), 0xffffff);
  for (const l of ["e", "d"]) cyl(0.05, 0.05, 0.08, 8, lista, 0, 0.02, 0, J["pulso" + l]);
  return bon;
}
