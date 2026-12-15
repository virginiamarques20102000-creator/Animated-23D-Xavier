// Boneco low poly orgânico (nada de caixas): cabeça esculpida a partir de uma esfera facetada
// (mandíbula, nariz, sobrancelha, órbitas fundas), membros em cápsulas, tronco em torno (lathe).
// O rosto é pintado numa textura 256x128 sem suavização: pixelado como nos jogos antigos.
import * as THREE from "three";
import { mat, tex, noise, rng, lerp } from "./motor.js";

const s = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };

function cabecaGeo(o) {
  const g = new THREE.SphereGeometry(1, 26, 18);
  const p = g.attributes.position, v = new THREE.Vector3();
  const nar = o.nariz ?? 1, mand = o.mandibula ?? 1;
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    let { x, y, z } = v;
    if (z < 0) z *= 0.92;                                          // nuca
    if (y < -0.05) { const k = Math.min(1, (-y - 0.05) / 0.9); x *= 1 - 0.32 * k * (2 - mand); z = z > 0 ? z * (1 - 0.1 * k) + 0.06 * k * mand : z * (1 - 0.35 * k); } // mandíbula/queixo
    if (z > 0) z *= 0.93;                                          // rosto achatado
    const front = Math.max(0, z);
    // nariz
    const wn = Math.exp(-((x / 0.14) ** 2 + ((y + 0.06) / 0.2) ** 2)) * (front > 0.6 ? 1 : 0);
    z += 0.22 * nar * wn * (0.6 + 0.4 * Math.max(0, -y * 3));
    // sobrancelha
    const wb = Math.exp(-(((y - 0.24) / 0.07) ** 2)) * Math.max(0, 1 - Math.abs(x) * 1.6) * (front > 0.55 ? 1 : 0);
    z += 0.07 * wb;
    // órbitas fundas
    for (const sx of [-0.33, 0.33]) z -= 0.09 * Math.exp(-(((x - sx) / 0.15) ** 2 + ((y - 0.13) / 0.09) ** 2)) * (front > 0.4 ? 1 : 0);
    // maçãs do rosto
    x *= 1 + 0.06 * Math.exp(-(((y + 0.02) / 0.15) ** 2)) * (front > 0.3 ? 1 : 0);
    // boca levemente para dentro
    z -= 0.03 * Math.exp(-((x / 0.25) ** 2 + ((y + 0.42) / 0.06) ** 2)) * (front > 0.5 ? 1 : 0);
    p.setXYZ(i, x * 0.86, y * 1.18, z * 0.98);
  }
  g.computeVertexNormals();
  return g;
}

// textura do rosto: equiretangular 256x128, frente (+z) em u = 0.25 → x = 64
export function rostoTex(o, olhos = "aberto") {
  return tex(256, 128, (g) => {
    const [r, gg, b] = o.pele, R = rng(o.seed || 3);
    noise(g, 256, 128, [r, gg, b], 14, o.seed || 3, 2);
    const cx = 64;
    const ell = (x, y, rx, ry, col, a = 1) => { g.globalAlpha = a; g.fillStyle = col; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill(); g.globalAlpha = 1; };
    const esc = (k) => `rgb(${r * k},${gg * k * 0.95},${b * k * 0.95})`;
    // sombras do rosto: têmporas, bochechas fundas, pescoço
    ell(cx - 22, 52, 7, 14, esc(0.72), 0.5); ell(cx + 22, 52, 7, 14, esc(0.72), 0.5);
    ell(cx, 96, 30, 14, esc(0.7), 0.5);
    // órbitas escuras (olheiras fortes)
    const ol = o.olheira ?? 0.7;
    for (const sx of [-11, 11]) { ell(cx + sx, 44, 9, 7, esc(0.45), ol); ell(cx + sx, 49, 7, 3, "rgb(70,35,50)", ol * 0.5); }
    // sobrancelhas
    g.fillStyle = "rgb(30,22,18)";
    for (const sx of [-1, 1]) for (let i = 0; i < 9; i++) g.fillRect(cx + sx * (5 + i), 37 - (i < 4 ? 1 : 0) + (o.tristeza ? (sx * i) * 0 + (i > 5 ? 1 : 0) : 0), 1, 2);
    // olhos
    for (const sx of [-11, 11]) {
      if (olhos === "fechado") { g.fillStyle = "rgb(40,25,25)"; g.fillRect(cx + sx - 4, 45, 9, 1); continue; }
      const alt = olhos === "meio" ? 3 : olhos === "vidrado" ? 6 : 5;
      g.fillStyle = "rgb(215,195,185)"; g.fillRect(cx + sx - 5, 46 - alt / 2, 11, alt);
      g.fillStyle = "rgb(190,90,90)"; g.fillRect(cx + sx - 5, 46 - alt / 2 + alt - 1, 9, 1); // vermelho embaixo
      g.fillStyle = olhos === "vidrado" ? "rgb(20,10,10)" : "rgb(50,30,20)";
      const pw = olhos === "vidrado" ? 2 : 4; g.fillStyle = olhos === "vidrado" ? "rgb(20,10,10)" : "rgb(70,42,25)"; g.fillRect(cx + sx - (pw >> 1), 46 - alt / 2, pw, alt); if (olhos !== "vidrado") { g.fillStyle = "rgb(15,8,6)"; g.fillRect(cx + sx - 1, 46 - alt / 2 + 1, 2, alt - 2); }
      if (olhos !== "meio") { g.fillStyle = "rgb(250,250,245)"; g.fillRect(cx + sx + 1, 45 - alt / 2 + 1, 1, 1); }
      g.fillStyle = "rgb(25,15,12)"; g.fillRect(cx + sx - 5, 46 - alt / 2 - 1, 11, 1); // pálpebra/cílio
    }
    // nariz: sombra lateral e narinas
    g.fillStyle = esc(0.6); g.fillRect(cx - 4, 50, 2, 9); g.fillRect(cx - 4, 58, 9, 2);
    g.fillStyle = "rgb(40,20,18)"; g.fillRect(cx - 3, 60, 2, 1); g.fillRect(cx + 2, 60, 2, 1);
    // bigode/barba por fazer
    if (o.barba) { g.globalAlpha = 0.45; noise(g, 0, 0, [0, 0, 0], 0); g.fillStyle = "rgb(35,25,22)"; for (let i = 0; i < 520; i++) { const a = R() * Math.PI * 2, rr = 12 + R() * 16; const x = cx + Math.cos(a) * rr * 1.1, y = 74 + Math.sin(a) * rr * 0.75; if (y > 60) g.fillRect(x | 0, y | 0, 1, 1); } g.globalAlpha = 1; }
    // boca
    if (o.boca === "sorriso") {
      g.fillStyle = "rgb(40,10,10)"; g.fillRect(cx - 10, 66, 21, 6);
      g.fillStyle = "rgb(200,185,120)"; for (let x = -9; x < 10; x += 2) g.fillRect(cx + x, 66, 1, 2), g.fillRect(cx + x, 70, 1, 2);
      g.fillStyle = esc(0.55); g.fillRect(cx - 13, 63, 3, 2); g.fillRect(cx + 11, 63, 3, 2);
    } else {
      g.fillStyle = esc(0.62); g.fillRect(cx - 9, 62, 1, 7); g.fillRect(cx + 9, 62, 1, 7); g.fillStyle = "rgb(120,62,55)"; g.fillRect(cx - 7, 66, 15, 2); g.fillStyle = "rgb(60,25,22)"; g.fillRect(cx - 7, 68, 15, 1); g.fillStyle = "rgb(135,75,65)"; g.fillRect(cx - 6, 69, 13, 2); g.fillStyle = esc(0.6); g.fillRect(cx - 5, 74, 11, 1);
      g.fillStyle = esc(0.7); g.fillRect(cx - 6, 69, 13, 1); g.fillRect(cx - 9, 69, 2, 2); g.fillRect(cx + 8, 69, 2, 2); // cantos caídos
    }
    // rugas na testa
    g.fillStyle = esc(0.78); g.fillRect(cx - 10, 30, 21, 1); g.fillRect(cx - 7, 33, 15, 1);
    // cabelo (parte de cima da textura)
    const [hr, hg, hb] = o.cabelo; noise(g, 256, 22, [hr, hg, hb], 20, 9, 2);
    for (let x = 0; x < 256; x += 2) { const d = 22 + ((R() * 4) | 0) + (Math.abs(x - 64) > 30 ? 8 : 0) + (Math.abs(x - 192) < 50 ? 18 : 0); g.fillStyle = cc(hr, hg, hb); g.fillRect(x, 20, 2, d - 20); }
  });
}
export const rgb = (h) => [(h >> 16) & 255, (h >> 8) & 255, h & 255];
const cc = (r, g, b) => `rgb(${r | 0},${g | 0},${b | 0})`;

function capsula(r, l, m, desloc, esc = [1, 1, 1]) {
  const g = new THREE.CapsuleGeometry(r, l, 2, 8); g.translate(0, desloc, 0); g.scale(...esc);
  return s(new THREE.Mesh(g, m));
}

export function criaBoneco(o) {
  o = { pele: [150, 104, 78], cabelo: [24, 20, 18], camisa: 0x4a5a6a, calca: 0x2a2f3a, sapato: 0x1a1816, barba: true, largura: 1, altura: 1, seed: 3, ...o };
  const pele = mat(tex(16, 16, (g) => noise(g, 16, 16, o.pele, 12, o.seed + 1)), 0xffffff);
  const camTex = o.camisaTex || tex(32, 32, (g) => { noise(g, 32, 32, rgb(o.camisa), 18, o.seed + 2, 2); g.fillStyle = "rgba(0,0,0,0.18)"; const R = rng(o.seed); for (let i = 0; i < 14; i++) g.fillRect(R() * 32, R() * 32, 1, 4 + R() * 8); });
  const camisa = mat(camTex, 0xffffff);
  const calcaTex = tex(16, 32, (g) => { noise(g, 16, 32, rgb(o.calca), 16, o.seed + 3, 2); g.fillStyle = "rgba(0,0,0,0.2)"; g.fillRect(7, 0, 1, 32); });
  const calca = mat(calcaTex, 0xffffff);
  const sapato = mat(null, o.sapato);
  const L = o.largura;

  const raiz = new THREE.Group(); raiz.scale.setScalar(o.altura);
  const quadril = new THREE.Group(); quadril.position.y = 0.95; raiz.add(quadril);
  const pelve = new THREE.Mesh(new THREE.SphereGeometry(0.17, 9, 6), calca); pelve.scale.set(1.05 * L, 0.62, 0.72); s(pelve); quadril.add(pelve);
  const coluna = new THREE.Group(); coluna.position.y = 0.04; quadril.add(coluna);
  const perfil = [[0, -0.02], [0.155, -0.02], [0.17, 0.1], [0.16, 0.24], [0.18, 0.38], [0.205, 0.48], [0.2, 0.54], [0.15, 0.58], [0.065, 0.61], [0, 0.61]].map(([r, y]) => new THREE.Vector2(r * L, y));
  const tg = new THREE.LatheGeometry(perfil, 9); tg.scale(1.08, 1, 0.66);
  coluna.add(s(new THREE.Mesh(tg, camisa)));
  if (o.barriga) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.15, 8, 6), camisa); b.position.set(0, 0.14, 0.05); b.scale.set(1.1 * L, 1, 0.8 * o.barriga); coluna.add(s(b)); }
  // gola
  const gola = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.018, 4, 9), camisa); gola.rotation.x = Math.PI / 2; gola.position.y = 0.6; coluna.add(gola);
  const pescoco = new THREE.Group(); pescoco.position.y = 0.58; coluna.add(pescoco);
  const pesc = new THREE.Mesh(new THREE.CylinderGeometry(0.052, 0.062, 0.14, 8), pele); pesc.position.y = 0.06; pescoco.add(s(pesc));
  const rostos = { aberto: rostoTex(o, "aberto"), meio: rostoTex(o, "meio"), fechado: rostoTex(o, "fechado"), vidrado: rostoTex(o, "vidrado") };
  const matRosto = mat(rostos.aberto, 0xffffff, { solo: Math.random() });
  const cab = new THREE.Mesh(cabecaGeo(o), matRosto); cab.scale.setScalar(0.112); cab.position.set(0, 0.2, 0.01); pescoco.add(s(cab));
  // cabelo: calota facetada
  const cabeloMat = mat(tex(16, 16, (g) => noise(g, 16, 16, o.cabelo, 24, o.seed + 4)), 0xffffff);
  if (!o.careca) {
    const cg = new THREE.SphereGeometry(1, 14, 6, 0, Math.PI * 2, 0, Math.PI * 0.42);
    const ca = new THREE.Mesh(cg, cabeloMat); ca.scale.set(0.103, 0.14, 0.113); ca.position.set(0, 0.215, -0.008); ca.rotation.x = -0.32; pescoco.add(s(ca));
  }
  if (o.bone) {
    const bm = mat(null, o.bone);
    const b = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 5, 0, Math.PI * 2, 0, Math.PI * 0.45), bm); b.scale.set(0.108, 0.13, 0.12); b.position.set(0, 0.235, 0); b.rotation.x = -0.15; pescoco.add(s(b));
    const aba = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.012, 10, 1, false, -Math.PI / 2, Math.PI), bm); aba.position.set(0, 0.27, 0.1); aba.rotation.x = 0.12; pescoco.add(s(aba));
  }
  // orelhas
  for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.SphereGeometry(0.03, 6, 5), pele); e.scale.set(0.45, 1, 0.8); e.position.set(sx * 0.098, 0.2, -0.005); pescoco.add(s(e)); }

  const J = { raiz, quadril, coluna, pescoco, cab, matRosto, rostos };
  for (const [lado, sx] of [["e", 1], ["d", -1]]) {
    const ombro = new THREE.Group(); ombro.position.set(0.19 * sx * L, 0.5, 0); coluna.add(ombro);
    const capOmbro = new THREE.Mesh(new THREE.SphereGeometry(0.075, 8, 6), camisa); capOmbro.scale.set(1, 0.9, 0.9); ombro.add(s(capOmbro));
    ombro.add(capsula(0.058, 0.2, o.mangaLonga ? camisa : pele, -0.13));
    ombro.add(capsula(0.068, 0.07, camisa, -0.06));
    const cot = new THREE.Group(); cot.position.y = -0.285; ombro.add(cot);
    cot.add(capsula(0.047, 0.2, o.mangaLonga ? camisa : pele, -0.12, [1, 1, 0.92]));
    const mao = new THREE.Group(); mao.position.y = -0.27; cot.add(mao);
    const palma = new THREE.Mesh(new THREE.SphereGeometry(0.05, 7, 5), pele); palma.scale.set(0.72, 1.35, 0.5); palma.position.y = -0.045; mao.add(s(palma));
    const ded = capsula(0.016, 0.04, pele, -0.02); ded.position.set(0.03 * sx, -0.02, 0.025); ded.rotation.z = 0.5 * sx; mao.add(ded);
    const coxa = new THREE.Group(); coxa.position.set(0.095 * sx * L, -0.03, 0); quadril.add(coxa);
    coxa.add(capsula(0.078, 0.32, calca, -0.22, [L, 1, 1]));
    const joelho = new THREE.Group(); joelho.position.y = -0.45; coxa.add(joelho);
    joelho.add(capsula(0.062, 0.32, calca, -0.21));
    const pe = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 5), sapato); pe.scale.set(1, 0.72, 2.0); pe.position.set(0, -0.445, 0.055); joelho.add(s(pe));
    J["ombro" + lado] = ombro; J["cot" + lado] = cot; J["coxa" + lado] = coxa; J["joelho" + lado] = joelho; J["mao" + lado] = mao; J["pe" + lado] = pe;
  }
  raiz.userData.J = J;
  return raiz;
}

export function olhos(bon, tipo) { const J = bon.userData.J; J.matRosto.map = J.rostos[tipo]; }

// poses. Frente = +z. Braço para frente = bX negativo; abrir o braço esquerdo = beZ positivo.
export const POSE0 = { y: 0, qx: 0, cx: 0, cy: 0, cz: 0, px: 0, py: 0, pz: 0,
  beX: 0, beY: 0, beZ: 0.1, ceX: -0.1, bdX: 0, bdY: 0, bdZ: -0.1, cdX: -0.1,
  peX: 0, peZ: 0, jeX: 0, pdX: 0, pdZ: 0, jdX: 0 };
export const pose = (p) => ({ ...POSE0, ...p });
export function mistura(a, b, t) { const r = {}; for (const k in POSE0) r[k] = lerp(a[k] ?? 0, b[k] ?? 0, t); return r; }
export function soma(a, d) { const r = { ...a }; for (const k in d) r[k] = (r[k] ?? 0) + d[k]; return r; }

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
