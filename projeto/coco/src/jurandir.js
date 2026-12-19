// JURANDIR (protagonista do vídeo do cocô — NÃO é o apresentador): tiozão careca e queimado de sol que mora
// num trailer no deserto, vizinho dos vombates. Vesgo, narigão vermelho com MELECA escorrendo, dentões
// de coelho pra fora, bigodão, 3 fios de cabelo compridos no topo da careca, regata manchada, barrigudo.
import * as THREE from "three";
import { mat, tex, noise, rng, esfera, cyl, box } from "../../ps1b/src/motor.js";
import { criaBoneco } from "../../ps1b/src/boneco.js";

function regata() {
  return tex(64, 64, (g) => {
    noise(g, 64, 64, [236, 232, 214], 10, 1501, 2);
    const R = rng(1502);
    for (let i = 0; i < 9; i++) { g.fillStyle = `rgba(${150 + R() * 40},${100 + R() * 30},40,${0.35 + R() * 0.3})`; g.beginPath(); g.ellipse(R() * 64, 20 + R() * 40, 3 + R() * 5, 2 + R() * 4, R() * 3, 0, 7); g.fill(); }
    g.fillStyle = "rgba(140,20,60,0.7)"; g.beginPath(); g.ellipse(36, 30, 5, 3, 0.4, 0, 7); g.fill();   // mancha de beterraba
    g.fillStyle = "rgba(120,110,90,0.5)"; g.fillRect(0, 0, 64, 2);
  });
}

function rostoJura(texRosto, olhos, boca) {
  const g = texRosto.image.getContext("2d");
  // queimado de sol: bochechas e testa vermelhas
  for (const [x, y, rx, ry] of [[36, 96, 16, 11], [92, 96, 16, 11], [64, 36, 30, 10]]) {
    const gr = g.createRadialGradient(x, y, 0, x, y, rx); gr.addColorStop(0, "rgba(230,70,60,0.55)"); gr.addColorStop(1, "rgba(230,70,60,0)");
    g.save(); g.translate(x, y); g.scale(1, ry / rx); g.translate(-x, -y); g.fillStyle = gr; g.beginPath(); g.arc(x, y, rx, 0, 7); g.fill(); g.restore();
  }
  // pele descascando
  const R = rng(1503); for (let i = 0; i < 14; i++) { g.fillStyle = "rgba(255,240,225,0.8)"; g.fillRect(40 + R() * 48, 28 + R() * 14, 2, 1); }
  // VESGO: as íris apontam pro nariz
  if (olhos !== "fechado") {
    const ab = olhos === "meio" ? 2.6 : olhos === "arregalado" ? 7 : 4.8;
    for (const s of [-1, 1]) {
      const ex = 64 + s * 23, ey = 72;
      g.save(); g.beginPath(); g.ellipse(ex, ey + 1, 11, ab, 0, 0, 7); g.clip();
      g.fillStyle = "#e8e0d4"; g.fillRect(ex - 12, ey - 8, 24, 16); g.fillStyle = "rgba(220,90,90,0.5)"; g.fillRect(ex - 11, ey + 2, 22, 5);
      const ix = ex - s * 6, iy = ey + 1 + (s > 0 ? 1 : -1);
      g.fillStyle = "#5a8a3a"; g.beginPath(); g.arc(ix, iy, olhos === "arregalado" ? 3.6 : 4.4, 0, 7); g.fill();
      g.fillStyle = "#0a0605"; g.beginPath(); g.arc(ix, iy, 1.8, 0, 7); g.fill(); g.fillStyle = "#fff"; g.fillRect(ix + 1, iy - 1, 1, 1);
      g.restore();
      g.strokeStyle = "#1e120e"; g.lineWidth = 2; g.beginPath(); g.ellipse(ex, ey + 1, 11, ab, 0, Math.PI, Math.PI * 2); g.stroke();
    }
  }
  // sobrancelhas grossas e tortas (uma mais alta)
  g.fillStyle = "rgba(50,34,24,0.95)"; for (let x = 30; x < 56; x += 2) g.fillRect(x, 54 - (x - 30) * 0.15, 2, 5); for (let x = 72; x < 98; x += 2) g.fillRect(x, 60 - (x - 72) * 0.35, 2, 5);
  texRosto.needsUpdate = true;
}

export function criaJurandir() {
  const cabelo = [54, 38, 26];
  const bon = criaBoneco({ pele: [232, 186, 150], cabelo, camisaTex: regata(), calca: 0xd8a020, sapato: 0x6a4020,
    seed: 41, barba: false, bigode: true, idade: 1, largura: 1.12, barriga: 1.5, careca: true, olheira: 0.5, mancha: false });
  const J = bon.userData.J;
  for (const k in J.rostos) { const [ol, bo] = k.split("_"); rostoJura(J.rostos[k], ol, bo); }
  const pele = mat(tex(8, 8, (g) => noise(g, 8, 8, [236, 150, 120], 10, 1504, 1)), 0xffffff);
  // careca brilhando + 3 fios compridos que balançam
  const fios = []; const fm = mat(null, 0x3a2818);
  for (let i = 0; i < 3; i++) {
    const f = new THREE.Group(); f.position.set((i - 1) * 0.022, 0.335, 0.01); J.pescoco.add(f);
    const c = new THREE.Mesh(new THREE.CylinderGeometry(0.0025, 0.0025, 0.12, 4), fm); c.position.y = 0.06; f.add(c); fios.push(f);
  }
  bon.userData.fios = (t) => fios.forEach((f, i) => { f.rotation.z = Math.sin(t * 3 + i) * 0.5 + (i - 1) * 0.5; f.rotation.x = Math.sin(t * 2.3 + i * 2) * 0.3; });
  bon.userData.fios(0);
  // narigão vermelho
  esfera(0.034, 8, 6, pele, 0, 0.19, 0.128, J.pescoco, [1, 0.9, 1.1]);
  // dentões de coelho pra fora
  const dente = mat(null, 0xf4ecd0);
  for (const s of [-1, 1]) box(0.017, 0.026, 0.008, dente, s * 0.0095, 0.136, 0.119, J.pescoco);
  // orelhas grandes com pelo
  J.pescoco.children.forEach((o) => { if (o.geometry && o.geometry.parameters && o.geometry.parameters.radius === 0.03) { o.scale.set(0.55, 1.5, 1.3); o.rotation.y = Math.sign(o.position.x) * 0.7; } });
  // meleca verde pendurada no narigão
  const mel = new THREE.Group(); mel.position.set(0.012, 0.165, 0.145); J.pescoco.add(mel);
  const gosma = mat(null, 0x9ad030, { emissive: 0x203a00 }); gosma.transparent = true; gosma.opacity = 0.9;
  const fio = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.009, 1, 6), gosma); fio.position.y = -0.5;
  const haste = new THREE.Group(); haste.add(fio); mel.add(haste);
  const pinga = new THREE.Mesh(new THREE.SphereGeometry(0.013, 7, 5), gosma); pinga.scale.set(1, 1.3, 1); mel.add(pinga);
  bon.userData.meleca = (comp) => { haste.scale.y = Math.max(comp, 0.001); pinga.position.y = -comp; };
  bon.userData.meleca(0.05);
  // chinelo de dedo: sola fina
  for (const l of ["e", "d"]) { const s = box(0.11, 0.012, 0.2, mat(null, 0x2a6ad0), 0, -0.06, 0.0, J["pe" + l]); s.scale.set(1 / 1, 1 / 0.7, 1 / 2.0); }
  bon.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return bon;
}
