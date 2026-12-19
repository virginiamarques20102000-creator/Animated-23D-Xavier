// Boneco low poly ORGÂNICO (arredondado e facetado) com rosto realista pintado: cabeça esculpida,
// rosto projetado de frente (laterais esticadas como nos jogos antigos), cabelo em calota, tronco em
// torno (lathe), braços e pernas em cápsulas, mão arredondada com dedos em cápsulas. Expressões por troca de textura.
import * as THREE from "three";
import { mat, tex, noise, rng, lerp, ehLiso } from "./motor.js";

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
    if (boca === "o") {
      g.fillStyle = cs(45, 12, 12); g.beginPath(); g.ellipse(64, 125, 7, 8, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = cs(r * 0.75, gg * 0.45, b * 0.42); g.lineWidth = 3; g.beginPath(); g.ellipse(64, 125, 8.5, 9.5, 0, 0, Math.PI * 2); g.stroke();
    } else if (boca === "meia" || boca === "aberta" || boca === "grito") {
      const h = boca === "grito" ? 12 : boca === "aberta" ? 7 : 3.2;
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

// ---------- cabeça orgânica: esfera esculpida (queixo, maçãs, nariz, órbitas), rosto projetado de frente ----------
function cabecaGeo() {
  let g = new THREE.SphereGeometry(1, ehLiso() ? 30 : 22, ehLiso() ? 22 : 16);
  const p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i); let { x, y, z } = v;
    if (y < 0) { const k = Math.min(1, -y / 0.95); x *= 1 - 0.3 * k * k; z = z > 0 ? z * (1 - 0.12 * k) : z * (1 - 0.3 * k); } // queixo e maxilar
    if (z < 0) z *= 0.9;
    const f = z > 0.45 ? 1 : 0;
    z += 0.2 * f * Math.exp(-((x / 0.15) ** 2 + ((y + 0.17) / 0.17) ** 2)); // nariz
    z += 0.06 * f * Math.exp(-(((y - 0.26) / 0.07) ** 2)) * Math.max(0, 1 - Math.abs(x) * 1.5); // sobrancelha
    for (const sx of [-0.36, 0.36]) z -= 0.08 * f * Math.exp(-(((x - sx) / 0.16) ** 2 + ((y - 0.1) / 0.09) ** 2)); // órbitas
    x *= 1 + 0.05 * Math.exp(-(((y + 0.05) / 0.15) ** 2)) * f; // maçãs
    z -= 0.03 * f * Math.exp(-((x / 0.3) ** 2 + ((y + 0.55) / 0.07) ** 2)); // boca
    p.setXYZ(i, x * 0.84, y * 1.12, z * 0.96);
  }
  if (ehLiso()) { g.computeVertexNormals(); g = g.toNonIndexed(); } else { g = g.toNonIndexed(); g.computeVertexNormals(); }
  const pp = g.attributes.position, uv = g.attributes.uv; g.clearGroups();
  for (let i = 0; i < pp.count; i++) uv.setXY(i, pp.getX(i) / 1.72 + 0.5, pp.getY(i) / 2.24 + 0.5);
  // frente (rosto) e trás (cabelo/pele) em materiais separados
  let atual = -1, ini = 0;
  for (let tri = 0; tri < pp.count / 3; tri++) {
    const zc = (pp.getZ(tri * 3) + pp.getZ(tri * 3 + 1) + pp.getZ(tri * 3 + 2)) / 3;
    const m = zc > -0.05 ? 0 : 1;
    if (m !== atual) { if (atual >= 0) g.addGroup(ini, tri * 3 - ini, atual); atual = m; ini = tri * 3; }
  }
  g.addGroup(ini, pp.count - ini, atual);
  return g;
}

function capsula(r, l, m, desloc, esc = [1, 1, 1], radial = 8) {
  const g = new THREE.CapsuleGeometry(r, l, ehLiso() ? 4 : 2, ehLiso() ? Math.max(12, radial * 2) : radial); g.translate(0, desloc, 0); g.scale(...esc);
  return sh(new THREE.Mesh(g, m));
}

function camisetaTex(o) {
  return tex(64, 64, (g) => {
    noise(g, 64, 64, rgb(o.camisa), 14, o.seed + 2, 2);
    const R = rng(o.seed + 5);
    for (let i = 0; i < 26; i++) { g.fillStyle = `rgba(0,0,0,${0.08 + R() * 0.12})`; g.fillRect(R() * 64, R() * 64, 1 + R() * 2, 6 + R() * 16); }
    for (let i = 0; i < 12; i++) { g.fillStyle = `rgba(255,255,255,${0.06 + R() * 0.08})`; g.fillRect(R() * 64, R() * 64, 1, 5 + R() * 10); }
    if (o.mancha !== false) { g.fillStyle = "rgba(90,50,20,0.55)"; g.fillRect(36, 24, 3, 4); g.fillRect(38, 29, 2, 3); g.fillRect(24, 40, 2, 2); }
    if (o.gravata) { g.fillStyle = o.gravata; g.fillRect(29, 0, 6, 46); g.fillRect(28, 40, 8, 8); }
  });
}

export function criaBoneco(o) {
  o = { pele: [164, 112, 80], cabelo: [32, 24, 20], camisa: 0x34508a, calca: 0x5a5e66, sapato: 0x2a2420, barba: true, bigode: false, largura: 1, seed: 3, ...o };
  o.seed = Math.floor(o.seed);
  const pele = mat(tex(16, 16, (g) => noise(g, 16, 16, o.pele, 8, o.seed + 1, 2)), 0xffffff);
  const camisa = mat(o.camisaTex || camisetaTex(o), 0xffffff);
  const calca = mat(tex(16, 32, (g) => { noise(g, 16, 32, rgb(o.calca), 14, o.seed + 3, 2); g.fillStyle = "rgba(0,0,0,0.2)"; g.fillRect(7, 0, 1, 32); }), 0xffffff);
  const sapato = mat(null, o.sapato);
  const cabelo = mat(tex(16, 16, (g) => noise(g, 16, 16, o.cabelo, 22, o.seed + 4, 1)), 0xffffff);
  const L = o.largura;

  const raiz = new THREE.Group();
  const quadril = new THREE.Group(); quadril.position.y = 0.95; raiz.add(quadril);
  const pelve = new THREE.Mesh(new THREE.SphereGeometry(0.17, 10, 7), calca); pelve.scale.set(1.05 * L, 0.65, 0.72); quadril.add(sh(pelve));
  const coluna = new THREE.Group(); coluna.position.y = 0.04; quadril.add(coluna);
  const perfil = [[0, -0.02], [0.155, -0.02], [0.168, 0.1], [0.16, 0.24], [0.178, 0.38], [0.2, 0.47], [0.195, 0.53], [0.15, 0.575], [0.065, 0.6], [0, 0.6]].map(([r, y]) => new THREE.Vector2(r * L, y));
  const tg = new THREE.LatheGeometry(perfil, ehLiso() ? 24 : 12); tg.scale(1.1, 1, 0.66);
  coluna.add(sh(new THREE.Mesh(tg, camisa)));
  if (o.barriga) { const bb = new THREE.Mesh(new THREE.SphereGeometry(0.15, 9, 6), camisa); bb.position.set(0, 0.14, 0.05); bb.scale.set(1.1 * L, 1, 0.8 * o.barriga); coluna.add(sh(bb)); }
  const gola = new THREE.Mesh(new THREE.TorusGeometry(0.068, 0.016, 5, 12), camisa); gola.rotation.x = Math.PI / 2; gola.position.y = 0.59; coluna.add(gola);
  const pescoco = new THREE.Group(); pescoco.position.y = 0.57; coluna.add(pescoco);
  const pesc = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.14, 9), pele); pesc.position.y = 0.06; pescoco.add(sh(pesc));
  const rostos = {};
  for (const ol of ["aberto", "meio", "fechado", "arregalado"]) for (const bo of ["fechada", "meia", "aberta", "grito", "o"]) { const t = pintaRosto(o, ol, bo); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; rostos[ol + "_" + bo] = t; }
  const matRosto = mat(rostos.aberto_fechada, 0xffffff, { solo: Math.random() });
  const traseira = o.careca ? pele : cabelo;
  const cab = new THREE.Mesh(cabecaGeo(), [matRosto, traseira]); cab.scale.setScalar(0.118); cab.position.set(0, 0.215, 0.01); pescoco.add(sh(cab));
  if (!o.careca) {
    const cg = new THREE.SphereGeometry(1, 16, 7, 0, Math.PI * 2, 0, Math.PI * 0.43);
    const ca = new THREE.Mesh(cg, cabelo); ca.scale.set(0.106, 0.15 * (o.topete ?? 1), 0.12); ca.position.set(0, 0.235, -0.006); ca.rotation.x = -0.28; pescoco.add(sh(ca));
  }
  if (o.bone) { const bm = mat(null, o.bone); const b = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 6, 0, Math.PI * 2, 0, Math.PI * 0.45), bm); b.scale.set(0.112, 0.13, 0.125); b.position.set(0, 0.25, 0); b.rotation.x = -0.12; pescoco.add(sh(b)); const aba = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.012, 12, 1, false, -Math.PI / 2, Math.PI), bm); aba.position.set(0, 0.285, 0.1); aba.rotation.x = 0.12; pescoco.add(sh(aba)); }
  for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.03, 7, 5), pele); e.scale.set(0.45, 1, 0.8); e.position.set(sx * 0.1, 0.215, -0.005); pescoco.add(sh(e)); }
  if (o.fone) { // headset de telemarketing
    const fm = mat(null, 0x1a1a1a);
    const arco = new THREE.Mesh(new THREE.TorusGeometry(0.115, 0.008, 4, 14, Math.PI), fm); arco.position.set(0, 0.24, 0); arco.rotation.y = Math.PI / 2; arco.rotation.x = 0; pescoco.add(arco);
    for (const sx of [-1, 1]) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.025, 10), fm); c.rotation.z = Math.PI / 2; c.position.set(sx * 0.112, 0.215, 0); pescoco.add(sh(c)); }
    const mic = new THREE.Mesh(new THREE.CapsuleGeometry(0.005, 0.11, 2, 4), fm); mic.position.set(0.09, 0.16, 0.06); mic.rotation.set(1.1, 0, 0.6); pescoco.add(mic);
    const pon = new THREE.Mesh(new THREE.SphereGeometry(0.012, 6, 4), fm); pon.position.set(0.05, 0.13, 0.1); pescoco.add(pon);
  }

  const J = { raiz, quadril, coluna, pescoco, cab, matRosto, rostos, olhar: "aberto", boca: "fechada" };
  for (const [lado, sx] of [["e", 1], ["d", -1]]) {
    const ombro = new THREE.Group(); ombro.position.set(0.195 * sx * L, 0.49, 0); coluna.add(ombro);
    const capO = new THREE.Mesh(new THREE.SphereGeometry(0.072, 9, 7), camisa); capO.scale.set(1, 0.9, 0.9); ombro.add(sh(capO));
    ombro.add(capsula(0.066, 0.08, camisa, -0.07));
    ombro.add(capsula(0.055, 0.2, o.mangaLonga ? camisa : pele, -0.14));
    const cot = new THREE.Group(); cot.position.y = -0.285; ombro.add(cot);
    cot.add(capsula(0.046, 0.19, o.mangaLonga ? camisa : pele, -0.12, [1, 1, 0.92]));
    const pulso = new THREE.Group(); pulso.position.y = -0.255; cot.add(pulso);
    const mao = new THREE.Group(); pulso.add(mao);
    const palma = new THREE.Mesh(new THREE.SphereGeometry(0.045, 8, 6), pele); palma.scale.set(0.85, 1.05, 0.48); palma.position.y = -0.04; mao.add(sh(palma));
    const dedos = [];
    for (let i = 0; i < 4; i++) {
      const d = new THREE.Group(); d.position.set((i - 1.5) * 0.017, -0.078, 0.002); mao.add(d);
      d.add(capsula(0.0085, 0.022, pele, -0.016, [1, 1, 1], 6));
      const d2 = new THREE.Group(); d2.position.y = -0.034; d.add(d2);
      d2.add(capsula(0.0078, 0.016, pele, -0.012, [1, 1, 1], 6));
      dedos.push([d, d2]);
    }
    const pol = new THREE.Group(); pol.position.set(0.032 * sx, -0.03, 0.012); pol.rotation.set(-0.3, 0, 0.7 * sx); mao.add(pol);
    pol.add(capsula(0.01, 0.026, pele, -0.02, [1, 1, 1], 6));
    const coxa = new THREE.Group(); coxa.position.set(0.095 * sx * L, -0.03, 0); quadril.add(coxa);
    coxa.add(capsula(0.078, 0.32, calca, -0.22, [L, 1, 1]));
    const joelho = new THREE.Group(); joelho.position.y = -0.45; coxa.add(joelho);
    joelho.add(capsula(0.062, 0.32, calca, -0.21));
    const pe = new THREE.Mesh(new THREE.SphereGeometry(0.06, 9, 6), sapato); pe.scale.set(1, 0.7, 2.0); pe.position.set(0, -0.445, 0.055); joelho.add(sh(pe));
    J["ombro" + lado] = ombro; J["cot" + lado] = cot; J["coxa" + lado] = coxa; J["joelho" + lado] = joelho; J["mao" + lado] = mao; J["pulso" + lado] = pulso; J["pe" + lado] = pe; J["dedos" + lado] = dedos; J["palma" + lado] = palma;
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
  for (const l of lado ? [lado] : ["e", "d"]) for (const [d, d2] of J["dedos" + l]) { d.rotation.x = -k * 1.3; d2.rotation.x = -k * 1.5; }
}
// segura um objeto do lado de dentro da palma (sem atravessar a mão): posição = centro da palma
// + normal da palma * dist; o objeto fica em pé (com inclinação opcional ao beber).
const _v = new THREE.Vector3(), _n = new THREE.Vector3(), _q = new THREE.Quaternion();
export function segura(bon, lado, obj, dist = 0.06, inclina = 0, alturaY = -0.05) {
  const J = bon.userData.J; bon.updateMatrixWorld(true);
  const palma = J["palma" + lado];
  _v.set(0, 0, 0); palma.localToWorld(_v);
  palma.getWorldQuaternion(_q); _n.set(0, 0, 1).applyQuaternion(_q).normalize();
  obj.position.copy(_v).addScaledVector(_n, dist); obj.position.y += alturaY;
  obj.rotation.set(0, 0, 0);
  if (inclina) { const dir = _n.clone(); dir.y = 0; dir.normalize(); const eixo = new THREE.Vector3(dir.z, 0, -dir.x); obj.quaternion.setFromAxisAngle(eixo, -inclina); }
}

export const POSE0 = { y: 0, qx: 0, cx: 0, cy: 0, cz: 0, px: 0, py: 0, pz: 0,
  beX: 0, beY: 0, beZ: 0.1, ceX: -0.1, meY: 0, meZ: 0, bdX: 0, bdY: 0, bdZ: -0.1, cdX: -0.1, mdY: 0, mdZ: 0,
  peX: 0, peZ: 0, jeX: 0, pdX: 0, pdZ: 0, jdX: 0 };
export const pose = (p) => ({ ...POSE0, ...p });
export function mistura(a, b, t) { const r = {}; for (const k in POSE0) r[k] = lerp(a[k] ?? 0, b[k] ?? 0, t); return r; }
export function aplica(bon, p) {
  const J = bon.userData.J;
  J.quadril.position.y = 0.95 + p.y; J.quadril.rotation.x = p.qx;
  J.coluna.rotation.set(p.cx, p.cy, p.cz); J.pescoco.rotation.set(p.px, p.py, p.pz);
  J.ombroe.rotation.set(p.beX, p.beY, p.beZ); J.cote.rotation.x = p.ceX; J.pulsoe.rotation.set(0, p.meY ?? 0, p.meZ ?? 0);
  J.ombrod.rotation.set(p.bdX, p.bdY, p.bdZ); J.cotd.rotation.x = p.cdX; J.pulsod.rotation.set(0, p.mdY ?? 0, p.mdZ ?? 0);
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
