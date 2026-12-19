// Kevin, o emo esquisito: magrelo, corcunda, pele pálida acinzentada, franja preta lambida tapando um olho
// (com mecha roxa), lápis preto borrado, olhos vermelhos e caídos de quem não dorme há dias, olheiras roxas,
// boca roxa com piercing, camiseta preta de caveira, munhequeiras listradas, cinto de tachinhas.
import * as THREE from "three";
import { mat, tex, noise, rng, esfera, cyl } from "../../ps1b/src/motor.js";
import { criaBoneco } from "../../ps1b/src/boneco.js";

function camisaCaveira() {
  return tex(64, 64, (g) => {
    noise(g, 64, 64, [22, 20, 26], 10, 601, 2);
    // caveira branca no peito
    g.fillStyle = "#e8e4dc"; g.fillRect(24, 22, 16, 13); g.fillRect(27, 35, 10, 5);
    g.fillStyle = "#16141a"; g.fillRect(27, 26, 4, 4); g.fillRect(33, 26, 4, 4); g.fillRect(31, 31, 2, 2);
    for (let x = 28; x < 37; x += 2) g.fillRect(x, 36, 1, 4);
    g.fillStyle = "#c02040"; g.fillRect(22, 44, 20, 2); // "faixa" vermelha
    g.fillStyle = "rgba(255,255,255,0.06)"; for (let i = 0; i < 30; i++) g.fillRect((i * 37) % 64, (i * 23) % 64, 1, 6);
  });
}

// pinta por cima de cada textura de rosto: lápis, sombra, olho vermelho, olheira, boca roxa, piercings
function maquiagem(texRosto, olhos, boca) {
  const c = texRosto.image, g = c.getContext("2d");
  const cs = (r, gg, b, a) => `rgba(${r},${gg},${b},${a})`;
  for (const s of [-1, 1]) {
    const ex = 64 + s * 23, ey = 72;
    // sombra roxa-preta borrada em volta do olho
    const gr = g.createRadialGradient(ex, ey, 4, ex, ey + 2, 20); gr.addColorStop(0, cs(40, 10, 50, 0.0)); gr.addColorStop(0.45, cs(30, 8, 40, 0.55)); gr.addColorStop(1, cs(30, 8, 40, 0));
    g.fillStyle = gr; g.fillRect(ex - 22, ey - 18, 44, 40);
    // olheira funda
    g.fillStyle = cs(70, 30, 80, 0.45); g.beginPath(); g.ellipse(ex, ey + 9, 11, 4, 0, 0, Math.PI * 2); g.fill();
    if (olhos !== "fechado") {
      const ab = olhos === "meio" ? 2.6 : olhos === "arregalado" ? 7 : 4.8;
      // olho vermelho (vasinhos)
      g.save(); g.beginPath(); g.ellipse(ex, ey + 1, 10, ab, 0, 0, Math.PI * 2); g.clip();
      g.fillStyle = cs(220, 60, 60, 0.35); g.fillRect(ex - 11, ey - 8, 22, 16);
      g.strokeStyle = cs(200, 20, 30, 0.8); g.lineWidth = 0.6;
      const R = rng(ex + ab); for (let i = 0; i < 6; i++) { g.beginPath(); const x0 = ex + s * 10, y0 = ey + (R() - 0.5) * ab * 2; g.moveTo(x0, y0); g.lineTo(ex + s * (3 + R() * 3), y0 + (R() - 0.5) * 3); g.stroke(); }
      g.restore();
    }
    // lápis preto grosso com "asinha" e borrado escorrendo
    g.strokeStyle = cs(8, 6, 10, 0.95); g.lineWidth = 3; g.beginPath(); g.ellipse(ex, ey + 1, 12, olhos === "arregalado" ? 8 : olhos === "fechado" ? 1.5 : 5.5, 0, 0, Math.PI * 2); g.stroke();
    g.beginPath(); g.moveTo(ex + s * 11, ey); g.lineTo(ex + s * 17, ey - 4); g.stroke();
    g.fillStyle = cs(10, 8, 14, 0.5); g.fillRect(ex + s * 2, ey + 6, 2, 9); g.fillRect(ex - s * 4, ey + 6, 1, 6);
  }
  // boca roxa escura + piercing na boca e na sobrancelha
  g.fillStyle = cs(60, 20, 60, boca === "fechada" ? 0.75 : 0.45);
  g.beginPath(); g.ellipse(64, 126, 14, boca === "grito" ? 9 : boca === "aberta" ? 6 : 3, 0, 0, Math.PI * 2); g.fill();
  if (boca === "fechada") { g.strokeStyle = cs(20, 5, 20, 0.95); g.lineWidth = 1.5; g.beginPath(); g.moveTo(50, 126); g.quadraticCurveTo(64, 129, 78, 126); g.stroke(); }
  g.strokeStyle = "#c8ccd4"; g.lineWidth = 1.6; g.beginPath(); g.arc(73, 130, 2.6, 0, Math.PI * 2); g.stroke();
  g.fillStyle = "#d8dce4"; g.fillRect(92, 56, 2, 2); g.fillRect(96, 53, 2, 2);
  texRosto.needsUpdate = true;
}

export function criaEmo() {
  const preto = [12, 10, 16];
  const bon = criaBoneco({ pele: [214, 204, 210], cabelo: preto, camisaTex: camisaCaveira(), calca: 0x141218, sapato: 0x0c0c0e,
    seed: 21, barba: false, bigode: false, idade: 0, largura: 0.82, olheira: 0.95, iris: [60, 40, 30], mancha: false });
  const J = bon.userData.J;
  for (const k in J.rostos) { const [ol, bo] = k.split("_"); maquiagem(J.rostos[k], ol, bo); }

  // cabeça um pouco maior e pescoço comprido (esquisito)
  J.pescoco.scale.setScalar(1.12); J.pescoco.position.y += 0.03;
  // franja emo: mechas lambidas atravessando a testa e tapando um olho, mecha roxa, espetos atrás
  const cab = mat(tex(16, 16, (g) => noise(g, 16, 16, preto, 18, 602, 1)), 0xffffff);
  const roxo = mat(null, 0x7a20c0, { emissive: 0x2a0848 });
  const mecha = (m, sx, sy, sz, x, y, z, rz, rx = 0) => { const e = esfera(1, 8, 6, m, x, y, z, J.pescoco, [sx, sy, sz]); e.rotation.set(rx, 0, rz); return e; };
  mecha(cab, 0.05, 0.1, 0.022, -0.032, 0.245, 0.098, 0.55, -0.15);     // tapa o olho
  mecha(cab, 0.075, 0.035, 0.03, 0.0, 0.3, 0.085, -0.35, -0.3);        // varre a testa
  mecha(cab, 0.03, 0.075, 0.018, -0.07, 0.235, 0.075, 0.3);
  mecha(roxo, 0.016, 0.07, 0.012, 0.012, 0.29, 0.094, -0.6, -0.25);    // mecha roxa
  for (let i = 0; i < 6; i++) { const a = -1.2 + i * 0.48; const c = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.12, 5), cab); c.position.set(Math.sin(a) * 0.07, 0.29 - Math.abs(a) * 0.03, -0.06 + Math.cos(a) * 0.0); c.rotation.set(-1.0 - Math.cos(a) * 0.3, 0, -Math.sin(a) * 0.8); c.castShadow = true; J.pescoco.add(c); }
  // munhequeiras listradas
  const lista = mat(tex(8, 8, (g) => { for (let y = 0; y < 8; y += 2) { g.fillStyle = "#c01830"; g.fillRect(0, y, 8, 1); g.fillStyle = "#101010"; g.fillRect(0, y + 1, 8, 1); } }), 0xffffff);
  for (const l of ["e", "d"]) { const w = cyl(0.05, 0.05, 0.08, 8, lista, 0, 0.02, 0, J["pulso" + l]); }
  // cinto de tachinhas
  const cinto = new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.022, 4, 16), mat(null, 0x101010)); cinto.rotation.x = Math.PI / 2; cinto.scale.set(1.05 * 0.82, 0.72, 1); cinto.position.y = 0.02; J.quadril.add(cinto);
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2; esfera(0.009, 4, 3, mat(null, 0xd0d4dc), Math.cos(a) * 0.15 * 0.86, 0.02, Math.sin(a) * 0.105, J.quadril); }
  return bon;
}
