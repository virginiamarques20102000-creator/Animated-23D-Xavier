// Boneco no estilo da referência (jogo de PS1/PS2): cabeça em bloco arredondado com ROSTO REALISTA
// pintado numa textura pequena (projetada de frente, laterais esticadas como nos jogos antigos),
// cabelo em calota facetada, tronco em prisma com camiseta texturizada, braços e pernas em prismas
// de 6 lados, mão com dedos separados.
import * as THREE from "three";
import { mat, tex, noise, rng, lerp } from "./motor.js";

export const rgb = (h) => [(h >> 16) & 255, (h >> 8) & 255, h & 255];
const sh = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
const cs = (r, g, b, a = 1) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;

// ---------- rosto pintado (128x160), com sombreado tipo foto ----------
function pintaRosto(o, olhos = "aberto", boca = "fechada") {
  return tex(128, 160, (g) => {
    const [r, gg, b] = o.pele; const R = rng(o.seed);
    const k = (f, a = 1) => cs(r * f, gg * f * 0.97, b * f * 0.95, a);
    const blob = (x, y, rx, ry, cor, rot = 0) => {
      g.save(); g.translate(x, y); g.rotate(rot); g.scale(1, ry / rx);
      const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx); gr.addColorStop(0, cor); gr.addColorStop(1, cor.replace(/[\d.]+\)$/, "0)"));
      g.fillStyle = gr; g.beginPath(); g.arc(0, 0, rx, 0, Math.PI * 2); g.fill(); g.restore();
    };
    g.fillStyle = k(1); g.fillRect(0, 0, 128, 160);
    // volume: centro claro, bordas escuras (dá forma ao bloco)
    const gv = g.createRadialGradient(64, 80, 10, 64, 84, 78); gv.addColorStop(0, k(1.12, 1)); gv.addColorStop(0.6, k(0.98, 1)); gv.addColorStop(1, k(0.62, 1));
    g.fillStyle = gv; g.fillRect(0, 0, 128, 160);
    // testa clara, têmporas escuras, bochechas fundas, maxilar
    blob(64, 42, 34, 16, k(1.15, 0.5)); blob(22, 70, 14, 30, k(0.6, 0.6)); blob(106, 70, 14, 30, k(0.6, 0.6));
    blob(40, 104, 14, 16, k(0.78, 0.55)); blob(88, 104, 14, 16, k(0.78, 0.55));
    blob(64, 150, 40, 14, k(0.55, 0.7));
    if (o.idade) { g.strokeStyle = k(0.75, 0.6); g.lineWidth = 1; for (const y of [34, 39, 44]) { g.beginPath(); g.moveTo(44, y); g.quadraticCurveTo(64, y - 3, 84, y); g.stroke(); } }
    // órbitas
    for (const sx of [41, 87]) { blob(sx, 71, 19, 12, k(0.55, o.olheira ?? 0.65)); blob(sx, 82, 12, 5, cs(90, 50, 60, 0.35 * (o.olheira ?? 0.65))); }
    // nariz: ponte clara, laterais escuras, ponta, narinas
    blob(64, 82, 5, 20, k(1.22, 0.55)); blob(54, 92, 6, 14, k(0.62, 0.65)); blob(74, 92, 6, 14, k(0.66, 0.55));
    blob(64, 100, 10, 7, k(1.15, 0.6)); blob(64, 107, 15, 3.5, k(0.45, 0.65));
    g.fillStyle = cs(40, 20, 18, 0.9); g.fillRect(55, 104, 5, 3); g.fillRect(68, 104, 5, 3);
    // sulcos nasolabiais
    g.strokeStyle = k(0.62, 0.55); g.lineWidth = 2;
    for (const s of [-1, 1]) { g.beginPath(); g.moveTo(64 + s * 10, 100); g.quadraticCurveTo(64 + s * 18, 112, 64 + s * 15, 124); g.stroke(); }
    // sobrancelhas (fios)
    const [hr, hg, hb] = o.cabelo;
    for (const s of [-1, 1]) for (let i = 0; i < 70; i++) {
      const tt = R(); const x = 64 + s * (9 + tt * 27); const y = 60 - Math.sin(tt * Math.PI) * 4 + (o.bravo ? s * 0 + (1 - tt) * 4 : 0) + R() * 3;
      g.fillStyle = cs(hr * 0.8, hg * 0.8, hb * 0.8, 0.7); g.fillRect(x, y, 2, 2);
    }
    // olhos
    for (const s of [-1, 1]) {
      const ex = 64 + s * 23, ey = 72;
      if (olhos === "fechado") { g.strokeStyle = cs(50, 30, 28, 0.9); g.lineWidth = 2; g.beginPath(); g.moveTo(ex - 9, ey); g.quadraticCurveTo(ex, ey + 3, ex + 9, ey); g.stroke(); continue; }
      const ab = olhos === "meio" ? 2.6 : olhos === "arregalado" ? 7 : 4.8;
      g.save(); g.beginPath(); g.ellipse(ex, ey + 1, 11, ab, 0, 0, Math.PI * 2); g.clip();
      g.fillStyle = cs(222, 210, 200); g.fillRect(ex - 10, ey - 7, 20, 14);
      g.fillStyle = cs(200, 140, 130, 0.5); g.fillRect(ex - 10, ey + 1, 20, 6);
      const ix = ex + (o.olharX || 0) * 3;
      g.fillStyle = cs(o.iris?.[0] ?? 70, o.iris?.[1] ?? 42, o.iris?.[2] ?? 24); g.beginPath(); g.arc(ix, ey + 1, olhos === "arregalado" ? 3.5 : 4.6, 0, Math.PI * 2); g.fill();
      g.fillStyle = cs(10, 6, 5); g.beginPath(); g.arc(ix, ey + 1, 1.7, 0, Math.PI * 2); g.fill();
      g.fillStyle = cs(255, 255, 250); g.fillRect(ix + 1, ey - 1, 1, 1);
      g.restore();
      g.strokeStyle = cs(30, 18, 15); g.lineWidth = 2; g.beginPath(); g.ellipse(ex, ey + 1, 11, ab, 0, Math.PI, Math.PI * 2); g.stroke();
      if (olhos !== "arregalado") blob(ex, ey - 5, 12, 3.5, k(0.66, 0.75)); // pálpebra pesada
    }
    // boca
    if (boca === "aberta" || boca === "grito") {
      const h = boca === "grito" ? 12 : 6;
      g.fillStyle = cs(45, 12, 12); g.beginPath(); g.ellipse(64, 125, 13, h, 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = cs(225, 215, 190); g.fillRect(54, 125 - h + 1, 20, 3);
      g.fillStyle = cs(150, 60, 60); g.beginPath(); g.ellipse(64, 125 + h - 3, 7, 3, 0, 0, Math.PI * 2); g.fill();
    } else {
      g.fillStyle = cs(r * 0.72, gg * 0.48, b * 0.45); g.beginPath(); g.ellipse(64, 121, 16, 3.5, 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = cs(r * 0.85, gg * 0.58, b * 0.52); g.beginPath(); g.ellipse(64, 127, 14, 4, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = cs(50, 22, 20, 0.95); g.lineWidth = 1.5; g.beginPath(); g.moveTo(48, 125); g.quadraticCurveTo(64, 123, 80, 125); g.stroke();
      blob(64, 128, 6, 1.5, k(1.25, 0.5));
    }
    // bigode / barba por fazer
    if (o.bigode) { for (let i = 0; i < 420; i++) { const x = 46 + R() * 36, y = 109 + R() * 10 - Math.abs(R() * 36 - 18) * 0.12; g.fillStyle = cs(hr * 0.9, hg * 0.9, hb * 0.9, 0.7); g.fillRect(x, y, 1, 2); } }
    if (o.barba) { for (let i = 0; i < 900; i++) { const a = R() * Math.PI, rr = 26 + R() * 30; const x = 64 + Math.cos(a) * rr * 1.05, y = 112 + Math.sin(a) * rr * 0.75; if (y < 158) { g.fillStyle = cs(hr, hg, hb, 0.4); g.fillRect(x, y, 1, 1); } } }
    // poros/variação
    for (let i = 0; i < 1400; i++) { const v = (R() - 0.5) * 0.12; g.fillStyle = k(1 + v, 0.35); g.fillRect(R() * 128, R() * 160, 1, 1); }
    // cabelo no topo (linha do cabelo)
    g.fillStyle = cs(hr, hg, hb); g.fillRect(0, 0, 128, o.careca ? 0 : 18);
    for (let x = 0; x < 128; x += 2) { const d = (o.careca ? 0 : 18) + R() * 5 + (Math.abs(x - 64) > 40 ? 10 : 0); g.fillRect(x, 0, 2, d); }
  });
}

// cabeça: caixa arredondada (blocos com chanfro), UV projetado de frente
function cabecaGeo() {
  const g = new THREE.BoxGeometry(1, 1, 1, 3, 4, 3); const p = g.attributes.position, uv = g.attributes.uv, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const n = v.clone().normalize().multiplyScalar(0.62); v.lerp(n, 0.5);
    if (v.y < -0.15) { const k = Math.min(1, (-v.y - 0.15) / 0.4); v.x *= 1 - 0.22 * k; v.z *= 1 - 0.12 * k; } // queixo
    if (v.z > 0.2 && Math.abs(v.x) < 0.12 && v.y > -0.22 && v.y < 0.12) v.z += 0.05; // nariz
    p.setXYZ(i, v.x * 0.2, v.y * 0.27, v.z * 0.235);
    uv.setXY(i, v.x / 1.0 + 0.5, v.y / 1.0 + 0.5);
  }
  g.computeVertexNormals(); return g;
}

function prisma(rt, rb, h, m, desloc = -0.5, lados = 6, prof = 0.85) {
  const g = new THREE.CylinderGeometry(rt, rb, h, lados, 1); g.rotateY(Math.PI / lados); g.scale(1, 1, prof); g.translate(0, desloc * h, 0);
  return sh(new THREE.Mesh(g, m));
}

function camisetaTex(o) {
  return tex(64, 64, (g) => {
    noise(g, 64, 64, rgb(o.camisa), 14, o.seed + 2, 2);
    const R = rng(o.seed + 5);
    for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(0,0,0,${0.08 + R() * 0.12})`; g.fillRect(R() * 64, R() * 64, 1 + R() * 2, 6 + R() * 16); } // dobras
    for (let i = 0; i < 12; i++) { g.fillStyle = `rgba(255,255,255,${0.06 + R() * 0.08})`; g.fillRect(R() * 64, R() * 64, 1, 5 + R() * 10); }
    if (o.mancha !== false) { g.fillStyle = "rgba(90,50,20,0.55)"; g.fillRect(36, 24, 3, 4); g.fillRect(38, 29, 2, 3); g.fillRect(24, 40, 2, 2); }
    g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, 60, 64, 4);
  });
}

export function criaBoneco(o) {
  o = { pele: [164, 112, 80], cabelo: [32, 24, 20], camisa: 0x34508a, calca: 0x5a5e66, sapato: 0x2a2420, barba: true, bigode: false, largura: 1, seed: 3, ...o };
  o.seed = Math.floor(o.seed);
  const peleT = tex(16, 32, (g) => { noise(g, 16, 32, o.pele, 10, o.seed + 1, 2); g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, 0, 3, 32); g.fillRect(13, 0, 3, 32); g.fillStyle = "rgba(255,230,210,0.12)"; g.fillRect(6, 0, 3, 32); });
  const pele = mat(peleT, 0xffffff);
  const camisa = mat(o.camisaTex || camisetaTex(o), 0xffffff);
  const calca = mat(tex(16, 32, (g) => { noise(g, 16, 32, rgb(o.calca), 14, o.seed + 3, 2); g.fillStyle = "rgba(0,0,0,0.2)"; g.fillRect(7, 0, 1, 32); g.fillRect(0, 0, 16, 2); }), 0xffffff);
  const sapato = mat(null, o.sapato);
  const cabelo = mat(tex(16, 16, (g) => noise(g, 16, 16, o.cabelo, 22, o.seed + 4, 1)), 0xffffff);
  const L = o.largura;

  const raiz = new THREE.Group();
  const quadril = new THREE.Group(); quadril.position.y = 0.95; raiz.add(quadril);
  const pelve = prisma(0.17 * L, 0.16 * L, 0.2, calca, 0, 6, 0.7); quadril.add(pelve);
  const cint = prisma(0.172 * L, 0.172 * L, 0.04, mat(null, 0x2a1e16), 0, 6, 0.72); cint.position.y = 0.09; quadril.add(cint);
  const coluna = new THREE.Group(); coluna.position.y = 0.08; quadril.add(coluna);
  const tronco = prisma(0.235 * L, 0.175 * L, 0.52, camisa, 0.5, 6, 0.62); coluna.add(tronco);
  if (o.barriga) { const bb = new THREE.Mesh(new THREE.SphereGeometry(0.15, 7, 5), camisa); bb.position.set(0, 0.13, 0.05); bb.scale.set(1.1 * L, 0.9, 0.75 * o.barriga); coluna.add(sh(bb)); }
  const ombros = prisma(0.1, 0.235 * L, 0.07, camisa, 0.5, 6, 0.62); ombros.position.y = 0.52; coluna.add(ombros);
  const pescoco = new THREE.Group(); pescoco.position.y = 0.56; coluna.add(pescoco);
  pescoco.add(prisma(0.055, 0.062, 0.13, pele, 0.5, 6, 0.95));
  const rostos = {};
  for (const ol of ["aberto", "meio", "fechado", "arregalado"]) for (const bo of ["fechada", "aberta", "grito"]) rostos[ol + "_" + bo] = pintaRosto(o, ol, bo);
  const matRosto = mat(rostos.aberto_fechada, 0xffffff, { solo: Math.random() });
  const cab = new THREE.Mesh(cabecaGeo(), matRosto); cab.position.set(0, 0.235, 0.01); pescoco.add(sh(cab));
  if (!o.careca) {
    const cg = new THREE.BoxGeometry(1, 1, 1, 2, 1, 2); const cp = cg.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < cp.count; i++) { v.fromBufferAttribute(cp, i); const n = v.clone().normalize().multiplyScalar(0.62); v.lerp(n, 0.3); cp.setXYZ(i, v.x, v.y, v.z); }
    cg.computeVertexNormals();
    const ca = new THREE.Mesh(cg, cabelo); ca.scale.set(0.215, 0.1 * (o.topete ?? 1), 0.245); ca.position.set(0, 0.36, -0.01); pescoco.add(sh(ca));
    const nu = new THREE.Mesh(new THREE.BoxGeometry(0.21, 0.16, 0.05), cabelo); nu.position.set(0, 0.3, -0.105); pescoco.add(sh(nu));
  }
  if (o.bone) { const bm = mat(null, o.bone); const b = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.12, 0.09, 8), bm); b.position.set(0, 0.37, 0); pescoco.add(sh(b)); const aba = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.015, 0.11), bm); aba.position.set(0, 0.335, 0.15); aba.rotation.x = 0.15; pescoco.add(sh(aba)); }
  for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.BoxGeometry(0.025, 0.06, 0.045), pele); e.position.set(sx * 0.1, 0.24, -0.01); pescoco.add(sh(e)); }

  const J = { raiz, quadril, coluna, pescoco, cab, matRosto, rostos, olhar: "aberto", boca: "fechada" };
  for (const [lado, sx] of [["e", 1], ["d", -1]]) {
    const ombro = new THREE.Group(); ombro.position.set(0.215 * sx * L, 0.5, 0); coluna.add(ombro);
    ombro.add(prisma(0.075, 0.068, 0.15, o.mangaLonga ? camisa : camisa, -0.35, 6, 0.9)); // manga
    ombro.add(prisma(0.058, 0.05, 0.29, o.mangaLonga ? camisa : pele, -0.5, 6, 0.9));
    const cot = new THREE.Group(); cot.position.y = -0.285; ombro.add(cot);
    cot.add(prisma(0.05, 0.04, 0.26, o.mangaLonga ? camisa : pele, -0.5, 6, 0.85));
    const mao = new THREE.Group(); mao.position.y = -0.26; cot.add(mao);
    const palma = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.085, 0.028), pele); palma.position.y = -0.04; mao.add(sh(palma));
    const dedos = [];
    for (let i = 0; i < 4; i++) {
      const d = new THREE.Group(); d.position.set((i - 1.5) * 0.019, -0.083, 0); mao.add(d);
      const f1 = new THREE.Mesh(new THREE.BoxGeometry(0.016, 0.04, 0.018), pele); f1.position.y = -0.02; d.add(sh(f1));
      const d2 = new THREE.Group(); d2.position.y = -0.04; d.add(d2);
      const f2 = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.032, 0.016), pele); f2.position.y = -0.016; d2.add(sh(f2));
      dedos.push([d, d2]);
    }
    const pol = new THREE.Group(); pol.position.set(0.035 * sx, -0.03, 0.01); pol.rotation.z = 0.6 * sx; mao.add(pol);
    const pf = new THREE.Mesh(new THREE.BoxGeometry(0.017, 0.045, 0.018), pele); pf.position.y = -0.022; pol.add(sh(pf));
    const coxa = new THREE.Group(); coxa.position.set(0.095 * sx * L, -0.03, 0); quadril.add(coxa);
    coxa.add(prisma(0.085 * L, 0.068, 0.45, calca, -0.5, 6, 0.95));
    const joelho = new THREE.Group(); joelho.position.y = -0.45; coxa.add(joelho);
    joelho.add(prisma(0.066, 0.05, 0.43, o.bermuda ? pele : calca, -0.5, 6, 0.95));
    const pe = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.075, 0.25), sapato); pe.position.set(0, -0.445, 0.05); joelho.add(sh(pe));
    J["ombro" + lado] = ombro; J["cot" + lado] = cot; J["coxa" + lado] = coxa; J["joelho" + lado] = joelho; J["mao" + lado] = mao; J["pe" + lado] = pe; J["dedos" + lado] = dedos;
  }
  raiz.userData.J = J;
  fecharMao(raiz, 0.25);
  return raiz;
}

function troca(bon) { const J = bon.userData.J; J.matRosto.map = J.rostos[J.olhar + "_" + J.boca]; }
export function olhos(bon, tipo) { if (tipo === "vidrado") tipo = "arregalado"; bon.userData.J.olhar = tipo; troca(bon); }
export function boca(bon, tipo) { bon.userData.J.boca = tipo; troca(bon); }
export function fecharMao(bon, k, lado = null) {
  const J = bon.userData.J;
  for (const l of lado ? [lado] : ["e", "d"]) for (const [d, d2] of J["dedos" + l]) { d.rotation.x = -k * 1.2; d2.rotation.x = -k * 1.4; }
}

export const POSE0 = { y: 0, qx: 0, cx: 0, cy: 0, cz: 0, px: 0, py: 0, pz: 0,
  beX: 0, beY: 0, beZ: 0.1, ceX: -0.1, bdX: 0, bdY: 0, bdZ: -0.1, cdX: -0.1,
  peX: 0, peZ: 0, jeX: 0, pdX: 0, pdZ: 0, jdX: 0 };
export const pose = (p) => ({ ...POSE0, ...p });
export function mistura(a, b, t) { const r = {}; for (const k in POSE0) r[k] = lerp(a[k] ?? 0, b[k] ?? 0, t); return r; }
export function aplica(bon, p) {
  const J = bon.userData.J;
  J.quadril.position.y = 0.95 + p.y; J.quadril.rotation.x = p.qx;
  J.coluna.rotation.set(p.cx, p.cy, p.cz); J.pescoco.rotation.set(p.px, p.py, p.pz);
  J.ombroe.rotation.set(p.beX, p.beY, p.beZ); J.cote.rotation.x = p.ceX;
  J.ombrod.rotation.set(p.bdX, p.bdY, p.bdZ); J.cotd.rotation.x = p.cdX;
  J.coxae.rotation.set(p.peX, 0, p.peZ); J.joelhoe.rotation.x = p.jeX;
  J.coxad.rotation.set(p.pdX, 0, p.pdZ); J.joelhod.rotation.x = p.jdX;
}
export function andar(fase, f = 1) {
  const sn = Math.sin(fase * Math.PI * 2), c = Math.cos(fase * Math.PI * 2);
  return pose({ y: -0.03 * Math.abs(c) * f, cy: 0.07 * sn * f, cx: 0.07, px: 0.05,
    peX: -0.45 * sn * f, pdX: 0.45 * sn * f, jeX: (Math.max(0, c) * 0.75 + 0.06) * f, jdX: (Math.max(0, -c) * 0.75 + 0.06) * f,
    beX: 0.35 * sn * f, bdX: -0.35 * sn * f, ceX: -0.3, cdX: -0.3 });
}
export function parado(t, cansado = 0, fase = 0) {
  const r = Math.sin(t * 1.6 + fase);
  return pose({ cx: 0.02 * r + cansado * 0.1, px: 0.05 + cansado * 0.22, y: -0.004 * r, beZ: 0.1, bdZ: -0.1 });
}
export const SENTADO = { y: -0.45, peX: -1.5, pdX: -1.5, jeX: 1.5, jdX: 1.5 };
