// ROSTO "FOTO" estilo jogo de PS2 antigo (a referência que o usuário mandou): cabeça low poly QUADRADA, topo achatado,
// facetada, com uma textura pintada que imita FOTO (pele com poros e sombras suaves, olhos de verdade, lábios, barba
// por fazer). Não copia o rosto de ninguém: é o ESTILO. A tia Neide ganha uma CARETA hilária fixa (sobrancelha torta,
// um olho maior que o outro, vesga, dentuça, batom borrado).
import * as THREE from "three";
import { rng } from "../../ps1b/src/motor.js";

const TAM = 256;
// coordenadas da textura (u,v da cabeça -> pixel). Cabeça local: x [-1,1], y [-1.05,1].
const px = (x) => (x * 0.5 + 0.5) * TAM, py = (y) => (1 - (y * 0.47 + 0.5)) * TAM;

export function cabecaFoto() {
  let g = new THREE.SphereGeometry(1, 9, 8);
  const p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    // "quadratiza" (superelipse) -> bloco
    const n = 3.2, s = Math.pow(Math.abs(v.x) ** n + Math.abs(v.y) ** n + Math.abs(v.z) ** n, 1 / n) || 1;
    let x = v.x / s, y = v.y / s, z = v.z / s;
    if (y > 0.78) y = 0.78 + (y - 0.78) * 0.25;                       // topo achatado (testa larga e reta: o "quadrado")
    // o "triângulo": do meio do rosto pra baixo as bochechas descem RETAS e afinam até um queixo estreito e achatado
    if (y < 0.25) { const k = Math.min(1, (0.25 - y) / 1.25); x *= 1 - 0.55 * k; z *= 1 - 0.22 * k; }
    if (y < -0.9) y = -0.9 + (y + 0.9) * 0.3;                          // queixo cortado reto
    if (y > 0.25) x *= 1.06;                                           // testa/têmporas um pouco mais largas
    if (z > 0.5) z += 0.22 * Math.exp(-((x / 0.2) ** 2 + ((y + 0.3) / 0.25) ** 2)); // nariz (facetado)
    p.setXYZ(i, x * 0.9, y, z * 0.92);
  }
  g = g.toNonIndexed(); g.computeVertexNormals();
  const pp = g.attributes.position, uv = g.attributes.uv; g.clearGroups();
  for (let i = 0; i < pp.count; i++) uv.setXY(i, pp.getX(i) / 0.9 * 0.5 + 0.5, pp.getY(i) * 0.47 + 0.5);
  let atual = -1, ini = 0;
  for (let tri = 0; tri < pp.count / 3; tri++) {
    const zc = (pp.getZ(tri * 3) + pp.getZ(tri * 3 + 1) + pp.getZ(tri * 3 + 2)) / 3;
    const m = zc > -0.05 ? 0 : 1;
    if (m !== atual) { if (atual >= 0) g.addGroup(ini, tri * 3 - ini, atual); atual = m; ini = tri * 3; }
  }
  g.addGroup(ini, pp.count - ini, atual);
  return g;
}

function pinta(o, olhar, boca) {
  const c = document.createElement("canvas"); c.width = c.height = TAM; const g = c.getContext("2d");
  const R = rng(o.seed); const [r0, g0, b0] = o.pele;
  const k = (f, a = 1) => `rgba(${Math.min(255, r0 * f) | 0},${Math.min(255, g0 * f * 0.97) | 0},${Math.min(255, b0 * f * 0.94) | 0},${a})`;
  const blob = (x, y, rx, ry, cor, a = 1, rot = 0) => { g.save(); g.translate(x, y); g.rotate(rot); g.scale(1, ry / rx); const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx); gr.addColorStop(0, cor); gr.addColorStop(1, cor.replace(/[\d.]+\)$/, "0)")); g.globalAlpha = a; g.fillStyle = gr; g.beginPath(); g.arc(0, 0, rx, 0, 7); g.fill(); g.restore(); };
  const C = (fx) => fx; // marcador
  const cx = TAM / 2, ey = py(0.02), nY = py(-0.34), mY = py(-0.56);
  const E = o.careta ? 1 : 0;
  // pele base com volume de foto
  const gv = g.createRadialGradient(cx, ey + 6, 8, cx, ey + 20, 150); gv.addColorStop(0, k(1.05)); gv.addColorStop(0.5, k(0.88)); gv.addColorStop(1, k(0.48));
  g.fillStyle = gv; g.fillRect(0, 0, TAM, TAM);
  // luz de flash na testa e no nariz, sombra no maxilar e têmporas
  blob(cx, py(0.45), 70, 30, k(1.2, 0.6)); blob(cx - 6, nY - 10, 10, 30, k(1.25, 0.6));
  blob(22, ey + 30, 24, 60, k(0.55, 0.7)); blob(TAM - 22, ey + 30, 24, 60, k(0.55, 0.7)); blob(cx, py(-1.0), 90, 20, k(0.5, 0.8));
  blob(cx - 52, mY - 22, 26, 22, k(0.82, 0.5)); blob(cx + 52, mY - 22, 26, 22, k(0.82, 0.5));
  if (o.blush) { blob(cx - 56, nY, 24, 16, "rgba(240,90,110,0.55)"); blob(cx + 56, nY, 24, 16, "rgba(240,90,110,0.55)"); }
  // rugas de testa (careta: sobrancelha levantada = testa enrugada)
  g.strokeStyle = k(0.72, 0.55); g.lineWidth = 1.5;
  for (let i = 0; i < (o.idade ? 4 : 2) + E * 2; i++) { const y = py(0.62) - i * 9 + (olhar === "arregalado" ? -4 : 0); g.beginPath(); g.moveTo(cx - 50, y + 3); g.quadraticCurveTo(cx, y - 5 - E * 4, cx + 50, y + 3 + E * 6); g.stroke(); }
  // órbitas fundas
  for (const s of [-1, 1]) blob(cx + s * 46, ey + 2, 34, 22, k(0.5, 0.6 + (o.olheira ?? 0.6) * 0.4));
  // sobrancelhas (fios). careta: a esquerda lá em cima, a direita franzida
  const [hr, hg, hb] = o.cabelo;
  for (const s of [-1, 1]) {
    const sobe = (olhar === "arregalado" ? 10 : 0) + (E ? (s < 0 ? 16 : -4) : 0);
    for (let i = 0; i < 140; i++) { const t = R(); const x = cx + s * (16 + t * 50); const y = ey - 26 - sobe - Math.sin(t * Math.PI) * (6 + E * (s < 0 ? 8 : 0)) + (E && s > 0 ? (1 - t) * 8 : 0) + R() * 5;
      g.fillStyle = `rgba(${hr * 0.7 | 0},${hg * 0.7 | 0},${hb * 0.7 | 0},0.75)`; g.fillRect(x, y, 2.4, 1.6); }
  }
  if (o.sombra) for (const s of [-1, 1]) blob(cx + s * 44, ey - 12, 28, 12, o.sombra);
  // olhos de verdade (careta: o esquerdo ARREGALADO e o direito meio fechado, pupilas vesgas)
  for (const s of [-1, 1]) {
    const ex = cx + s * 44; let ab = olhar === "meio" ? 6 : olhar === "arregalado" ? 16 : 10;
    if (E && olhar !== "fechado") ab *= s < 0 ? 1.45 : 0.6;
    if (olhar === "fechado") { g.strokeStyle = "rgba(60,30,30,0.9)"; g.lineWidth = 3; g.beginPath(); g.moveTo(ex - 18, ey); g.quadraticCurveTo(ex, ey + 6, ex + 18, ey); g.stroke();
      g.strokeStyle = k(0.6, 0.7); g.lineWidth = 1.5; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(ex + s * 20, ey + d * 2); g.lineTo(ex + s * 30, ey + d * 7); g.stroke(); } continue; }
    g.save(); g.beginPath(); g.ellipse(ex, ey, 24, ab * 1.15, 0, 0, 7); g.clip();
    const gs = g.createLinearGradient(0, ey - ab, 0, ey + ab); gs.addColorStop(0, "#b8a8a0"); gs.addColorStop(0.5, "#ece4dc"); gs.addColorStop(1, "#d8c4bc"); g.fillStyle = gs; g.fillRect(ex - 22, ey - 16, 44, 32);
    blob(ex - s * 16, ey, 6, 6, "rgba(220,110,110,0.5)");
    const vesgo = E ? -s * 8 : 0; const irX = ex + vesgo, ir = olhar === "arregalado" ? 7.5 : 9.5;
    const [ia, ib, ic] = o.iris || [80, 60, 40];
    const gi = g.createRadialGradient(irX, ey, 1, irX, ey, ir); gi.addColorStop(0, `rgb(${ia * 0.6 | 0},${ib * 0.6 | 0},${ic * 0.6 | 0})`); gi.addColorStop(0.7, `rgb(${ia},${ib},${ic})`); gi.addColorStop(1, "#201810");
    g.fillStyle = gi; g.beginPath(); g.arc(irX, ey, ir, 0, 7); g.fill();
    g.fillStyle = "#080606"; g.beginPath(); g.arc(irX, ey, olhar === "arregalado" ? 2 : 3.6, 0, 7); g.fill();
    g.fillStyle = "rgba(255,255,255,0.9)"; g.fillRect(irX + 2, ey - 4, 3, 3);
    g.fillStyle = "rgba(60,30,30,0.45)"; g.fillRect(ex - 22, ey - ab, 44, 4);  // sombra da pálpebra
    g.restore();
    g.strokeStyle = "rgba(50,25,25,0.9)"; g.lineWidth = 2.5; g.beginPath(); g.ellipse(ex, ey, 24, ab * 1.15, 0, Math.PI, 2 * Math.PI); g.stroke();
    g.strokeStyle = k(0.7, 0.6); g.lineWidth = 1.5; g.beginPath(); g.ellipse(ex, ey + 2, 20, ab + 4, 0, 0.2, Math.PI - 0.2); g.stroke();
    if (o.cilios) { g.fillStyle = "#140a0c"; for (let i = -3; i <= 3; i++) g.fillRect(ex + i * 5, ey - ab - 4 + Math.abs(i), 1.5, 5); }
    g.strokeStyle = k(0.66, 0.6); g.lineWidth = 1.2; g.beginPath(); g.moveTo(ex - 16, ey + ab + 8); g.quadraticCurveTo(ex, ey + ab + 13, ex + 16, ey + ab + 8); g.stroke(); // olheira
  }
  // nariz de foto: ponte clara, asas escuras, narinas
  blob(cx - 14, nY, 10, 18, k(0.6, 0.7)); blob(cx + 14, nY, 10, 18, k(0.66, 0.6));
  blob(cx, nY + 2, 16, 11, k(1.18, 0.7)); blob(cx, nY + 14, 24, 6, k(0.45, 0.7));
  g.fillStyle = "rgba(50,22,20,0.85)"; g.beginPath(); g.ellipse(cx - 10, nY + 12, 5 + E * 2, 3 + E, 0.3, 0, 7); g.fill(); g.beginPath(); g.ellipse(cx + 10, nY + 12, 5 + E * 2, 3 + E, -0.3, 0, 7); g.fill();
  // sulcos
  g.strokeStyle = k(0.6, 0.6); g.lineWidth = 2.5; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(cx + s * 22, nY + 4); g.quadraticCurveTo(cx + s * 40, mY - 8, cx + s * 36 + (E ? s * 6 : 0), mY + 14); g.stroke(); }
  // barba por fazer
  if (o.barba) for (let i = 0; i < 1300; i++) { const a = R() * Math.PI, rr = 55 + R() * 55; const x = cx + Math.cos(a) * rr * 0.95, y = mY - 26 + Math.sin(a) * rr * 0.55; if (y < nY + 16) continue; g.fillStyle = `rgba(40,30,26,${0.18 + R() * 0.25})`; g.fillRect(x, y, 1.5, 1.5); }
  // bigodão de caminhoneiro (fios grossos)
  if (o.bigode) { const [br, bg, bb] = o.cabelo; for (let i = 0; i < 900; i++) { const u = R() * 2 - 1; const x = cx + u * 46 + (E ? 8 : 0); const y = nY + 20 + Math.abs(u) * 14 + R() * 12;
    g.fillStyle = `rgba(${br * 0.6 | 0},${bg * 0.6 | 0},${bb * 0.6 | 0},${0.5 + R() * 0.4})`; g.fillRect(x, y, 1.6, 3.5); } }
  // BOCA (careta: torta pro lado, dentuça, batom borrado)
  const lab = o.batom || k(0.72, 1);
  const torto = E ? 10 : 0, inclina = E ? -0.12 : 0;
  g.save(); g.translate(cx + torto, mY); g.rotate(inclina);
  const abre = { fechada: 0, meia: 8, aberta: 18, grito: 28, o: 16 }[boca] ?? 0;
  const larg = boca === "o" ? 14 : E ? 40 : 30;
  if (abre > 0) {
    g.fillStyle = "#2a0a0c"; g.beginPath(); g.ellipse(0, 4, larg, abre, 0, 0, 7); g.fill();
    if (boca !== "o") { g.fillStyle = "#f0ead8"; g.fillRect(-larg * 0.7, 4 - abre, larg * 1.4, Math.min(9, abre * 0.6)); g.fillStyle = "rgba(120,100,80,0.6)"; for (let i = -3; i <= 3; i++) g.fillRect(i * larg * 0.2, 4 - abre, 1, 8); }
    g.fillStyle = "#b03848"; g.beginPath(); g.ellipse(0, 4 + abre * 0.55, larg * 0.5, abre * 0.35, 0, 0, 7); g.fill();
    g.strokeStyle = lab; g.lineWidth = 6; g.beginPath(); g.ellipse(0, 4, larg + 2, abre + 3, 0, 0, 7); g.stroke();
  } else {
    // lábios fechados: sorriso amarelo torto
    g.fillStyle = lab; g.beginPath(); g.moveTo(-larg, -2 - (E ? 6 : 0)); g.quadraticCurveTo(0, -10, larg, 2); g.quadraticCurveTo(0, 14, -larg, -2 - (E ? 6 : 0)); g.fill();
    g.strokeStyle = "rgba(60,20,20,0.9)"; g.lineWidth = 2; g.beginPath(); g.moveTo(-larg, -2 - (E ? 6 : 0)); g.quadraticCurveTo(0, 4, larg, 2); g.stroke();
    if (o.dentuca) { g.fillStyle = "#f4eedc"; g.fillRect(-9, 1, 8, 11); g.fillRect(1, 1, 8, 11); g.strokeStyle = "rgba(120,100,80,0.8)"; g.lineWidth = 1; g.strokeRect(-9, 1, 8, 11); g.strokeRect(1, 1, 8, 11); }
  }
  g.restore();
  if (o.batom) blob(cx + torto + 30, mY - 8, 10, 6, "rgba(200,30,60,0.45)"); // batom borrado
  if (o.pinta) { g.fillStyle = "#3a1a14"; g.beginPath(); g.arc(cx + 34, mY - 16, 3, 0, 7); g.fill(); }
  // grão de foto + leve borrão (cara de textura digitalizada)
  const img = g.getImageData(0, 0, TAM, TAM); const R2 = rng(o.seed + 9);
  for (let i = 0; i < img.data.length; i += 4) { const n = (R2() - 0.5) * 16; img.data[i] += n; img.data[i + 1] += n; img.data[i + 2] += n; }
  g.putImageData(img, 0, 0);
  const c2 = document.createElement("canvas"); c2.width = c2.height = TAM; const g2 = c2.getContext("2d"); g2.filter = "blur(0.8px)"; g2.drawImage(c, 0, 0);
  const t = new THREE.CanvasTexture(c2); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 1;
  return t;
}

// troca a cabeça e os rostos de um boneco (criaBoneco) pelo estilo FOTO
export function aplicaRostoFoto(bon, o) {
  const J = bon.userData.J;
  J.cab.geometry.dispose(); J.cab.geometry = cabecaFoto(); J.cab.scale.set(0.138, 0.136, 0.13); J.cab.position.y -= 0.018;
  for (const ol of ["aberto", "meio", "fechado", "arregalado"]) for (const bo of ["fechada", "meia", "aberta", "grito", "o"]) J.rostos[ol + "_" + bo] = pinta(o, ol, bo);
  J.matRosto.map = J.rostos[J.olhar + "_" + J.boca]; J.matRosto.needsUpdate = true;
}
