// ROSTO "FOTO" estilo jogo de engine antiga (referência estudada quadro a quadro): cabeça de poucos polígonos mas
// com sombreado SUAVE, maxilar anguloso, e uma textura pintada que imita FOTO de rosto real (pele com poros, manchas,
// brilho de oleosidade na testa e no nariz, olhos de verdade, lábios, rugas). As EXPRESSÕES trocam a textura inteira,
// como na referência: nojo (olhos espremidos, nariz franzido, boca de bico), desconfiada (uma sobrancelha baixa, olhar
// de lado), choque (olhos arregalados, sobrancelhas lá em cima), risada (bochechas sobem, olhos fecham, dentes),
// culpada (sobrancelha de preocupação, sorriso amarelo de dentes), esforço, alívio, careta.
// Não copia o rosto de ninguém: é o ESTILO. Uso: aplicaRostoFoto(bon, opções) e depois expressao(bon, "nojo").
import * as THREE from "three";
import { rng } from "../../ps1b/src/motor.js";

const TAM = 256;
const py = (y) => (1 - (y * 0.47 + 0.5)) * TAM;
const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));

export const EXPR = {
  neutra: {},
  nojo: { franze: 1.2, lidE: 0.62, lidD: 0.72, sorri: -0.9, nariz: 1.2, bico: 0.45, brE: -0.5, brD: -0.5 },
  desconfiada: { brE: -0.8, brD: 0.9, lidE: 0.6, lidD: 0.1, olhaX: 0.9, sorri: -0.4, torto: 9 },
  choque: { brE: 1.3, brD: 1.3, lidE: -0.9, lidD: -0.9, sorri: -0.2 },
  risada: { brE: 0.4, brD: 0.4, lidE: 0.85, lidD: 0.85, boch: 1.2, sorri: 1.25 },
  culpada: { preoc: 1.3, olhaX: -0.9, sorri: 0.8, dentes: 1, lidE: 0.25, lidD: 0.25, torto: -7 },
  esforco: { franze: 0.9, lidE: 0.9, lidD: 0.9, nariz: 0.7, sorri: -0.35, dentes: 1, boch: 0.5 },
  alivio: { brE: 0.6, brD: 0.6, lidE: 0.55, lidD: 0.55, sorri: 0.75, boch: 0.6, olhaY: -0.6 },
  careta: { brE: 1, brD: -0.6, lidE: -0.5, lidD: 0.55, vesgo: 1, sorri: 0.45, torto: 10, dentuca: 1 },
  sono: { lidE: 0.8, lidD: 0.85, brE: -0.1, brD: -0.1, sorri: -0.1 },
};

export function cabecaFoto() {
  let g = new THREE.SphereGeometry(1, 18, 14);
  const p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const n = 2.6, s = Math.pow(Math.abs(v.x) ** n + Math.abs(v.y) ** n + Math.abs(v.z) ** n, 1 / n) || 1;
    let x = v.x / s, y = v.y / s, z = v.z / s;
    if (y > 0.8) y = 0.8 + (y - 0.8) * 0.35;                                               // topo achatado
    if (y < 0) { const k = Math.min(1, -y); x *= 1 - 0.36 * k * k; z *= 1 - 0.12 * k; }        // maxilar anguloso
    if (y < -0.75 && z > 0.3) z += 0.06;                                                    // queixo pra frente
    if (z > 0.5) z += 0.24 * Math.exp(-((x / 0.17) ** 2 + ((y + 0.28) / 0.24) ** 2));       // nariz
    if (z > 0.4) for (const sx of [-0.38, 0.38]) z -= 0.07 * Math.exp(-(((x - sx) / 0.16) ** 2 + ((y - 0.02) / 0.1) ** 2)); // órbitas
    if (z > 0.3) x *= 1 + 0.06 * Math.exp(-(((y + 0.15) / 0.18) ** 2));                     // maçãs do rosto
    p.setXYZ(i, x * 0.9, y, z * 0.94);
  }
  g.computeVertexNormals(); g = g.toNonIndexed();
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

function pinta(o, olhar, boca, nomeExpr) {
  const X = { ...EXPR[nomeExpr] || {} };
  const c = document.createElement("canvas"); c.width = c.height = TAM; const g = c.getContext("2d");
  const R = rng(o.seed); const [r0, g0, b0] = o.pele;
  const k = (f, a = 1) => `rgba(${cl(r0 * f, 0, 255) | 0},${cl(g0 * f * 0.96, 0, 255) | 0},${cl(b0 * f * 0.92, 0, 255) | 0},${a})`;
  const blob = (x, y, rx, ry, cor, a = 1, rot = 0) => { g.save(); g.translate(x, y); g.rotate(rot); g.scale(1, ry / rx); const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx); gr.addColorStop(0, cor); gr.addColorStop(1, cor.replace(/[\d.]+\)$/, "0)")); g.globalAlpha = a; g.fillStyle = gr; g.beginPath(); g.arc(0, 0, rx, 0, 7); g.fill(); g.restore(); };
  const linha = (pts, cor, w) => { g.strokeStyle = cor; g.lineWidth = w; g.lineCap = "round"; g.beginPath(); g.moveTo(pts[0], pts[1]); if (pts.length === 4) g.lineTo(pts[2], pts[3]); else g.quadraticCurveTo(pts[2], pts[3], pts[4], pts[5]); g.stroke(); };
  const cx = TAM / 2, ey = py(0.02), nY = py(-0.34), mY = py(-0.57);
  const sorri = X.sorri || 0, boch = X.boch || 0, nariz = X.nariz || 0, franze = X.franze || 0, preoc = X.preoc || 0, bico = (X.bico || 0) + (boca === "o" ? 0.8 : 0);

  // ---------- pele de foto ----------
  const gv = g.createRadialGradient(cx, ey + 10, 10, cx, ey + 24, 150); gv.addColorStop(0, k(1.04)); gv.addColorStop(0.5, k(0.92)); gv.addColorStop(1, k(0.66));
  g.fillStyle = gv; g.fillRect(0, 0, TAM, TAM);
  for (let i = 0; i < 260; i++) { const x = R() * TAM, y = R() * TAM, rr = 4 + R() * 14; blob(x, y, rr, rr * (0.6 + R() * 0.6), R() < 0.5 ? "rgba(200,90,80,0.07)" : "rgba(120,90,40,0.06)"); } // manchas e vermelhidão
  blob(cx, py(0.5), 74, 30, k(1.18, 0.55)); blob(cx - 4, nY - 12, 10, 34, k(1.22, 0.6));                     // testa e ponte do nariz claras
  blob(18, ey + 30, 26, 70, k(0.5, 0.75)); blob(TAM - 18, ey + 30, 26, 70, k(0.5, 0.75)); blob(cx, py(-1.02), 96, 22, k(0.45, 0.85));
  blob(cx - 54, mY - 26, 26, 24, k(0.8, 0.5)); blob(cx + 54, mY - 26, 26, 24, k(0.8, 0.5));                   // bochecha funda
  if (o.idade) { blob(cx - 62, mY + 12, 20, 26, k(0.7, 0.5)); blob(cx + 62, mY + 12, 20, 26, k(0.7, 0.5)); } // papada/bochechas caídas
  if (o.blush) { blob(cx - 58, nY - 2, 26, 16, "rgba(235,80,100,0.45)"); blob(cx + 58, nY - 2, 26, 16, "rgba(235,80,100,0.45)"); }
  if (boch > 0) for (const s of [-1, 1]) blob(cx + s * 52, nY - 14, 26, 16, k(1.15, 0.6 * boch));            // maçãs sobem no riso
  g.save(); g.translate(cx, ey + 28); g.scale(1.2, 1.2); g.translate(-cx, -(ey + 28));   // traços maiores
  // cabelo curto pintado (linha do cabelo serrilhada, costeletas)
  if (o.cabeloCurto) { const [hr, hg, hb] = o.cabelo; g.fillStyle = `rgb(${hr},${hg},${hb})`; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, ey - 10);
    for (let x = 0; x <= TAM; x += 8) { const y = (x < 34 || x > TAM - 34) ? ey - 6 : py(0.66) + Math.sin(x * 0.7) * 3 + (R() * 4); g.lineTo(x, y); } g.lineTo(TAM, 0); g.fill();
    for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${hr * 0.6 | 0},${hg * 0.6 | 0},${hb * 0.6 | 0},0.5)`; g.fillRect(R() * TAM, R() * py(0.66), 1, 3); } }

  // ---------- testa: rugas conforme a sobrancelha ----------
  const levanta = Math.max(X.brE || 0, X.brD || 0, preoc, 0) + (olhar === "arregalado" ? 0.5 : 0);
  for (let i = 0; i < 2 + Math.round(levanta * 3) + (o.idade ? 1 : 0); i++) { const y = ey - 46 - i * 8; linha([cx - 46, y + 3, cx, y - 4 - preoc * 5, cx + 46, y + 3], k(0.7, 0.18 + levanta * 0.3), 1.4); }
  if (franze > 0) for (const s of [-1, 1]) linha([cx + s * 5, ey - 40, cx + s * 3, ey - 30, cx + s * 6, ey - 20], k(0.55, 0.7 * franze), 2);

  // ---------- olhos ----------
  const [hr, hg, hb] = o.cabelo;
  const base = { aberto: 0, meio: 0.45, fechado: 1, arregalado: -0.6 }[olhar] ?? 0;
  for (const s of [-1, 1]) {
    const ex = cx + s * 44; const lado = s < 0 ? "E" : "D";
    const fecha = cl(base + (X["lid" + lado] || 0), -0.8, 1);
    const sobe = (X["br" + lado] || 0) + (olhar === "arregalado" ? 0.5 : 0);
    blob(ex, ey + 2, 34, 22, k(0.5, 0.55 + (o.olheira ?? 0.5) * 0.35));                                 // órbita
    // sobrancelha (fios) — interna desce com franze, sobe com preocupação
    const yIn = ey - 28 - sobe * 10 + franze * 9 - preoc * 10, yOut = ey - 30 - sobe * 12 + preoc * 4 - franze * 2, yMid = Math.min(yIn, yOut) - 6 - sobe * 3;
    for (let i = 0; i < 230; i++) { const t = R(); const x = cx + s * (14 + t * 52); const y = (1 - t) * (1 - t) * yIn + 2 * (1 - t) * t * yMid + t * t * yOut + (R() - 0.5) * (6 - t * 3);
      g.fillStyle = `rgba(${hr * 0.6 | 0},${hg * 0.6 | 0},${hb * 0.6 | 0},${0.55 + R() * 0.3})`; g.fillRect(x, y, 3, 2); }
    if (o.sombra) blob(ex, ey - 10, 26, 12, o.sombra);
    const hu = 12 * (1 - fecha), hl = 8 * (1 - Math.max(0, fecha) * 0.55 - boch * 0.35);
    if (fecha > 0.93) {   // fechado: risada = arco pra cima; esforço/nojo = espremido
      const arco = boch > 0.5 ? -6 : 3; linha([ex - 20, ey + 1, ex, ey + arco, ex + 20, ey + 1], "rgba(50,25,25,0.9)", 3);
      if (o.cilios) for (let i = -3; i <= 3; i++) linha([ex + i * 5, ey + 1 + arco * 0.5, ex + i * 6, ey + 5 + arco * 0.4], "#140a0c", 1.2);
    } else {
      g.save(); g.beginPath(); g.moveTo(ex - 22, ey); g.quadraticCurveTo(ex - 2, ey - hu * 2, ex + 22, ey - 1); g.quadraticCurveTo(ex + 2, ey + hl * 1.8, ex - 22, ey); g.clip();
      const gs = g.createLinearGradient(0, ey - hu, 0, ey + hl); gs.addColorStop(0, "#9e8e86"); gs.addColorStop(0.45, "#ebe2da"); gs.addColorStop(1, "#cdb8b0"); g.fillStyle = gs; g.fillRect(ex - 24, ey - 26, 48, 50);
      blob(ex - s * 18, ey, 6, 5, "rgba(220,110,110,0.55)");                                         // carúncula
      const irX = ex + (X.olhaX || 0) * 9 - (X.vesgo ? s * 8 : 0), irY = ey + (X.olhaY || 0) * 4, ir = 9.5;
      const [ia, ib, ic] = o.iris || [80, 60, 40];
      const gi = g.createRadialGradient(irX, irY, 1, irX, irY, ir); gi.addColorStop(0, `rgb(${ia * 0.55 | 0},${ib * 0.55 | 0},${ic * 0.55 | 0})`); gi.addColorStop(0.65, `rgb(${ia},${ib},${ic})`); gi.addColorStop(1, "#1a120c");
      g.fillStyle = gi; g.beginPath(); g.arc(irX, irY, ir, 0, 7); g.fill();
      g.fillStyle = "#070505"; g.beginPath(); g.arc(irX, irY, fecha < -0.3 ? 2.2 : 3.8, 0, 7); g.fill();
      g.fillStyle = "rgba(255,255,255,0.9)"; g.fillRect(irX + 2, irY - 5, 3, 3);
      g.fillStyle = "rgba(40,20,20,0.5)"; g.fillRect(ex - 24, ey - hu * 1.05 - 2, 48, 5);             // sombra da pálpebra
      g.restore();
      g.lineCap = "round"; linha([ex - 22, ey, ex - 2, ey - hu * 2, ex + 22, ey - 1], "rgba(70,36,32,0.85)", 2.2);
      linha([ex - 20, ey + 1, ex + 2, ey + hl * 1.8, ex + 21, ey], k(0.62, 0.7), 1.4);
      if (o.cilios) for (let i = -3; i <= 3; i++) { const yy = ey - hu * (1 - (i / 4) ** 2) - 1; linha([ex + i * 5, yy, ex + i * 5.6 + s, yy - 3], "rgba(20,10,12,0.6)", 1); }
    }
    linha([ex - 20, ey - hu - 7 - Math.max(0, sobe) * 4, ex, ey - hu - 12 - Math.max(0, sobe) * 5, ex + 20, ey - hu - 6], k(0.62, 0.55), 1.4);   // vinco da pálpebra
    linha([ex - 16, ey + hl + 9, ex, ey + hl + 14 - boch * 3, ex + 16, ey + hl + 8], k(0.64, 0.6), 1.4);                                  // bolsa/olheira
    if (fecha > 0.35 || boch > 0.4) for (let j = 0; j < 3; j++) linha([ex + s * 24, ey - 3 + j * 5, ex + s * 31, ey - 6 + j * 7, ex + s * 36, ey - 8 + j * 9], k(0.62, 0.5), 1.2); // pés de galinha
  }

  // ---------- nariz ----------
  blob(cx - 15, nY - 2, 10, 20, k(0.58, 0.7)); blob(cx + 15, nY - 2, 10, 20, k(0.64, 0.6));
  blob(cx, nY + 2, 17, 12, k(1.16, 0.7)); blob(cx, nY + 15, 26, 6, k(0.42, 0.7));
  const abreNar = nariz * 2 + (X.franze || 0);
  g.fillStyle = "rgba(55,24,20,0.6)"; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(cx + s * 10, nY + 13, 4 + abreNar, 2.4 + abreNar * 0.6, s * -0.3, 0, 7); g.fill(); }
  if (nariz > 0) for (let i = 0; i < 3; i++) { linha([cx - 12, ey + 8 + i * 6, cx, ey + 4 + i * 6, cx + 12, ey + 8 + i * 6], k(0.58, 0.55 * nariz), 1.4); }   // nariz franzido
  // sulcos nasolabiais (mais fundos no riso e no nojo)
  const fundo = 0.55 + Math.max(0, sorri) * 0.35 + nariz * 0.3;
  for (const s of [-1, 1]) linha([cx + s * 22, nY + 2, cx + s * (40 + Math.max(0, sorri) * 8), mY - 10, cx + s * (36 + sorri * 6), mY + 16], k(0.56, fundo), 2.6);

  // ---------- barba por fazer ----------
  if (o.barba) for (let i = 0; i < 1500; i++) { const a = R() * Math.PI, rr = 52 + R() * 60; const x = cx + Math.cos(a) * rr * 0.95, y = mY - 28 + Math.sin(a) * rr * 0.55; if (y < nY + 16) continue; g.fillStyle = `rgba(40,30,26,${0.15 + R() * 0.25})`; g.fillRect(x, y, 1.5, 1.5); }

  // ---------- boca ----------
  const abre = { fechada: 0, meia: 0.35, aberta: 0.7, grito: 1, o: 0.6 }[boca] ?? 0;
  const W = 33 * (1 - bico * 0.5) + Math.max(0, sorri) * 6 + abre * 3 + (X.dentuca ? 4 : 0);
  const cy0 = mY - sorri * 9;             // cantos (sobem no sorriso, descem no nojo)
  const lab = o.batom || k(0.74, 1);
  g.save(); g.translate(cx + (X.torto || 0), 0); g.rotate((X.torto || 0) * -0.008);
  const topo = mY - 3 - abre * 6, baixo = mY + 3 + abre * 24 + (bico > 0.5 ? 4 : 0);
  if (abre > 0.05) {
    g.fillStyle = "#24080a"; g.beginPath(); g.moveTo(-W, cy0); g.quadraticCurveTo(0, topo - 8, W, cy0); g.quadraticCurveTo(0, baixo + 6, -W, cy0); g.fill();
    if (bico < 0.6) { g.fillStyle = "#efe8d4"; g.beginPath(); g.moveTo(-W * 0.8, cy0 - 1); g.quadraticCurveTo(0, topo - 6, W * 0.8, cy0 - 1); g.lineTo(W * 0.7, cy0 + 4); g.quadraticCurveTo(0, topo + 6, -W * 0.7, cy0 + 4); g.fill();
      g.strokeStyle = "rgba(110,90,70,0.6)"; g.lineWidth = 1; for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(i * W * 0.2, topo - 3); g.lineTo(i * W * 0.2, topo + 6); g.stroke(); }
      if (abre > 0.8) { g.fillStyle = "#e4dcc8"; g.fillRect(-W * 0.5, baixo - 6, W, 6); } }
    g.fillStyle = "#a83848"; g.beginPath(); g.ellipse(0, baixo - abre * 6, W * 0.45, abre * 7, 0, 0, 7); g.fill();    // língua
    g.strokeStyle = lab; g.lineWidth = 6; g.beginPath(); g.moveTo(-W, cy0); g.quadraticCurveTo(0, topo - 10, W, cy0); g.stroke();
    g.lineWidth = 7; g.beginPath(); g.moveTo(-W, cy0); g.quadraticCurveTo(0, baixo + 9, W, cy0); g.stroke();
  } else {
    // fechada: lábio superior com arco do cupido, inferior mais cheio
    g.fillStyle = lab; g.beginPath(); g.moveTo(-W, cy0); g.quadraticCurveTo(-W * 0.4, mY - 9, -2, mY - 5); g.quadraticCurveTo(W * 0.4, mY - 9, W, cy0);
    g.quadraticCurveTo(0, mY + 17 + bico * 5, -W, cy0); g.fill();
    blob(0, mY + 8, W * 0.55, 4, "rgba(255,240,240,0.35)"); blob(-W * 0.8, cy0, 6, 4, "rgba(60,10,20,0.5)"); blob(W * 0.8, cy0, 6, 4, "rgba(60,10,20,0.5)");
    if (X.dentes || X.dentuca) { g.fillStyle = "#f0eadb"; const dw = X.dentuca ? 9 : W * 0.75; g.fillRect(-dw, mY - 2, dw * 2, X.dentuca ? 11 : 6); g.strokeStyle = "rgba(110,90,70,0.7)"; g.lineWidth = 1; for (let i = -3; i <= 3; i++) { g.beginPath(); g.moveTo(i * dw / 3.5, mY - 2); g.lineTo(i * dw / 3.5, mY + 4); g.stroke(); } }
    linha([-W, cy0, 0, mY + (sorri > 0 ? 3 : -1) + bico * 2, W, cy0], "rgba(55,18,18,0.9)", 2);
  }
  g.restore();
  if (bico > 0.3) for (const s of [-1, 1]) linha([cx + s * 8, mY + 22, cx + s * 4, mY + 28, cx + s * 9, mY + 34], k(0.6, 0.5), 1.2);  // queixo enrugado
  blob(cx, mY + 22, 24, 5, k(0.6, 0.5)); blob(cx, mY + 34, 16, 8, k(1.12, 0.45)); blob(cx, nY + 24, 6, 8, k(0.75, 0.4));
  if (o.batom) blob(cx + (X.torto || 0) + 30, mY - 6, 10, 6, "rgba(200,30,60,0.4)");
  if (o.pinta) { g.fillStyle = "#3a1a14"; g.beginPath(); g.arc(cx + 36, mY - 18, 3, 0, 7); g.fill(); }
  // brilho de oleosidade (flash de foto)
  blob(cx - 20, py(0.45), 22, 9, "rgba(255,250,240,0.25)"); blob(cx - 3, nY + 2, 6, 5, "rgba(255,250,240,0.45)");
  g.restore();
  // grão de foto + leve borrão
  const img = g.getImageData(0, 0, TAM, TAM); const R2 = rng(o.seed + 9);
  for (let i = 0; i < img.data.length; i += 4) { const n = (R2() - 0.5) * 14; img.data[i] += n; img.data[i + 1] += n * 0.9; img.data[i + 2] += n * 0.8; }
  g.putImageData(img, 0, 0);
  const c2 = document.createElement("canvas"); c2.width = c2.height = TAM; const g2 = c2.getContext("2d"); g2.filter = "blur(1px)"; g2.drawImage(c, 0, 0);
  const t = new THREE.CanvasTexture(c2); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  return t;
}

// troca a cabeça e os rostos de um boneco (criaBoneco) pelo estilo FOTO com expressões (texturas feitas sob demanda)
export function aplicaRostoFoto(bon, o) {
  const J = bon.userData.J; const cache = new Map(); J.expr = o.expr || "neutra";
  J.cab.geometry.dispose(); J.cab.geometry = cabecaFoto(); J.cab.scale.set(0.138, 0.136, 0.13); J.cab.position.y -= 0.018;
  J.matRosto.flatShading = false; J.matRosto.needsUpdate = true;
  J.rostos = new Proxy({}, { get(_, key) { if (typeof key !== "string") return undefined; const ch = J.expr + "|" + key; if (!cache.has(ch)) { const [ol, bo] = key.split("_"); cache.set(ch, pinta(o, ol, bo, J.expr)); } return cache.get(ch); } });
  J.matRosto.map = J.rostos[J.olhar + "_" + J.boca];
}
export function expressao(bon, nome) { const J = bon.userData.J; J.expr = nome; J.matRosto.map = J.rostos[J.olhar + "_" + J.boca]; }
