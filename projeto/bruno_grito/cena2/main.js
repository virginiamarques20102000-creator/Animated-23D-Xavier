// "O bode comeu minha lição" (v2) — bonecos de brinquedo com proporção quase humana e rosto 2D desenhado, sombreado suave,
// contorno fino, mundo pintado sem borda (morros, névoa, fundo desfocado), lente grande-angular, câmera na mão, legenda por palavra.
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { ctex, cobbleHD, grassHD, roofHD, cloudHD, stoneHD } from "./paint.js";

const W = 1080, H = 1920;
const TAU = Math.PI * 2;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = (k) => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
const V = (x, y, z) => new THREE.Vector3(x, y, z);
// ruído suave determinístico
function hash(n) { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); }
function noise1(t) { const i = Math.floor(t), f = t - i; const u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; }

// ------------------------------------------------------------------ chão (ladeira)
const SLOPE_A = 16, SLOPE_B = 46, DROP = 8.5;
export function h(x) {
  if (x <= SLOPE_A) return 0;
  if (x >= SLOPE_B) return -DROP;
  const k = (x - SLOPE_A) / (SLOPE_B - SLOPE_A);
  // começa e termina suave
  return -DROP * (k < 0.08 ? (k * k) / (2 * 0.08) / (1 - 0.08) : k > 0.92 ? 1 - ((1 - k) * (1 - k)) / (2 * 0.08) / (1 - 0.08) : (k - 0.04) / (1 - 0.08));
}
const slopeAng = (x) => Math.atan2(h(x + 0.05) - h(x - 0.05), 0.1);

// ------------------------------------------------------------------ materiais: sombreado suave (como nas referências), contorno fininho só nos bonecos
const matCache = new Map();
function toon(color, extra = {}) {
  const k = String(color) + JSON.stringify(extra);
  if (!matCache.has(k)) matCache.set(k, new THREE.MeshStandardMaterial({ color, roughness: 0.72, metalness: 0, ...extra }));
  return matCache.get(k);
}
const lam = (o) => new THREE.MeshLambertMaterial(o);
const inkMat = (thick) => new THREE.ShaderMaterial({
  uniforms: { thick: { value: thick } },
  vertexShader: `uniform float thick; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vec3 n = normalize(normalMatrix * normal); mv.xyz += n * thick * (1.0 + 0.35 * -mv.z); gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `void main(){ gl_FragColor = vec4(0.16,0.09,0.07,1.0); }`,
  side: THREE.BackSide,
});
const INK_CHAR = inkMat(0.0022), INK_PROP = inkMat(0.002), INK_WORLD = false;
let NO_SHADOW = false;
function mesh(geo, color, { ink = INK_CHAR, shadow = true, recv = true, extra } = {}) {
  if (NO_SHADOW) shadow = false;
  const m = new THREE.Mesh(geo, typeof color === "number" || typeof color === "string" ? toon(color, extra) : color);
  m.castShadow = shadow; m.receiveShadow = recv;
  if (ink) { const o = new THREE.Mesh(geo, ink); o.castShadow = false; o.receiveShadow = false; m.add(o); }
  return m;
}
const cap = (r, len) => new THREE.CapsuleGeometry(r, len, 6, 16);
const sph = (r, w = 24, hh = 18) => new THREE.SphereGeometry(r, w, hh);
const rbox = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2 - 1e-3, h / 2 - 1e-3, d / 2 - 1e-3));

// ------------------------------------------------------------------ rostos 2D (canvas)
function faceCanvas() { const c = document.createElement("canvas"); c.width = c.height = 512; return c; }
function drawEye(g, x, y, s, st) {
  const rx = 50 * s * (st.wide ? 1.28 : 1), ry = 62 * s * (st.wide ? 1.3 : 1);
  g.save();
  g.lineWidth = 9; g.strokeStyle = "#1a0f0a"; g.fillStyle = "#fff";
  g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, TAU); g.fill(); g.stroke();
  if (st.eyes === "x") { g.lineWidth = 12; g.beginPath(); g.moveTo(x - rx * .6, y - ry * .5); g.lineTo(x + rx * .6, y + ry * .5); g.moveTo(x + rx * .6, y - ry * .5); g.lineTo(x - rx * .6, y + ry * .5); g.stroke(); g.restore(); return; }
  const ir = (st.wide ? 26 : 31) * s * (st.iris || 1);
  const ix = x + (st.lookX || 0) * rx * 0.35, iy = y + (st.lookY || 0) * ry * 0.3 + 6 * s;
  g.save(); g.beginPath(); g.ellipse(x, y, rx - 4, ry - 4, 0, 0, TAU); g.clip();
  g.fillStyle = st.irisColor || "#4a2a16"; g.beginPath(); g.arc(ix, iy, ir, 0, TAU); g.fill();
  if (st.goat) { g.fillStyle = "#120a06"; g.fillRect(ix - ir * 0.9, iy - ir * 0.22, ir * 1.8, ir * 0.44); }
  else { g.fillStyle = "#120a06"; g.beginPath(); g.arc(ix, iy, ir * 0.5, 0, TAU); g.fill(); }
  g.fillStyle = "#fff"; g.beginPath(); g.arc(ix - ir * 0.35, iy - ir * 0.4, ir * 0.3, 0, TAU); g.fill();
  g.beginPath(); g.arc(ix + ir * 0.35, iy + ir * 0.3, ir * 0.14, 0, TAU); g.fill();
  // pálpebra (meio fechado / piscando)
  const lid = st.blink ? 1 : st.lid || 0;
  if (lid > 0) { g.fillStyle = st.skin; g.fillRect(x - rx - 5, y - ry - 5, rx * 2 + 10, (ry * 2 + 10) * lid); g.lineWidth = 9; g.beginPath(); g.moveTo(x - rx, y - ry + ry * 2 * lid); g.lineTo(x + rx, y - ry + ry * 2 * lid); g.stroke(); }
  g.restore(); g.restore();
}
function drawBrow(g, x, y, side, st) {
  if (st.noBrow) return;
  const a = (st.brow || 0) * side; // + = bravo (ponta interna para baixo)
  g.save(); g.translate(x, y - (st.wide ? 22 : 0)); g.rotate(a);
  g.strokeStyle = st.browColor || "#1a0f0a"; g.lineWidth = st.browW || 15; g.lineCap = "round";
  g.beginPath(); g.moveTo(-38, 4); g.quadraticCurveTo(0, -10, 38, 2); g.stroke(); g.restore();
}
function drawMouth(g, x, y, lvl, st) {
  g.save(); g.lineWidth = 9; g.strokeStyle = "#1a0f0a"; g.lineJoin = "round"; g.lineCap = "round";
  const big = st.bigMouth || 1;
  if (lvl === 0) {
    const sm = st.smile ?? 0.4;
    g.beginPath(); g.moveTo(x - 42, y - 6 * sm); g.quadraticCurveTo(x, y + 22 * sm, x + 42, y - 6 * sm); g.stroke();
    if (st.lip) { g.strokeStyle = st.lip; g.lineWidth = 6; g.stroke(); }
  } else {
    const w = (lvl === 1 ? 62 : 118) * big, d = (lvl === 1 ? 46 : 120) * big, top = lvl === 1 ? 14 : 18;
    g.beginPath(); g.moveTo(x - w, y - top); g.quadraticCurveTo(x, y - top - 12, x + w, y - top);
    g.bezierCurveTo(x + w * 0.95, y + d * 0.75, x + w * 0.45, y + d, x, y + d); g.bezierCurveTo(x - w * 0.45, y + d, x - w * 0.95, y + d * 0.75, x - w, y - top); g.closePath();
    g.fillStyle = "#5c1018"; g.fill();
    g.save(); g.clip();
    if (!st.noTeeth) { g.fillStyle = "#fff"; g.fillRect(x - w, y - top - 14, w * 2, lvl === 1 ? 16 : 30); g.strokeStyle = "#d9d2c8"; g.lineWidth = 3; for (let k = -3; k <= 3; k++) { if (lvl === 1 && Math.abs(k) > 1) continue; g.beginPath(); g.moveTo(x + k * w / 4, y - top - 10); g.lineTo(x + k * w / 4, y - top + (lvl === 1 ? 2 : 14)); g.stroke(); } }
    g.fillStyle = "#ff7d94"; g.beginPath(); g.ellipse(x, y + d * 0.95, w * 0.62, d * 0.5, 0, 0, TAU); g.fill();
    g.strokeStyle = "#c94a62"; g.lineWidth = 4; g.beginPath(); g.moveTo(x, y + d * 0.6); g.lineTo(x, y + d * 0.85); g.stroke();
    if (lvl === 2) { g.fillStyle = "#ff7d94"; g.beginPath(); g.ellipse(x, y - top + 30, 10, 14, 0, 0, TAU); g.fill(); }
    g.restore();
    g.lineWidth = 9; g.strokeStyle = "#1a0f0a"; g.stroke();
    if (st.lip) { g.strokeStyle = st.lip; g.lineWidth = 7; g.stroke(); }
  }
  g.restore();
}
function drawFace(g, st) {
  g.clearRect(0, 0, 512, 512);
  const ey = 236, ex = 80, my = st.goat ? 380 : 398;
  if (st.goat) {
    drawEye(g, 256 - 92, ey - 10, 0.78, st); drawEye(g, 256 + 92, ey - 10, 0.78, st);
    // narinas
    g.fillStyle = "#3b2520"; g.beginPath(); g.ellipse(226, 330, 10, 7, 0.3, 0, TAU); g.ellipse(286, 330, 10, 7, -0.3, 0, TAU); g.fill();
    drawMouth(g, 256, my, st.mouth, { ...st, bigMouth: 0.62, smile: 0.15 });
    return;
  }
  drawEye(g, 256 - ex, ey, 1, st); drawEye(g, 256 + ex, ey, 1, st);
  if (st.lash) { g.strokeStyle = "#1a0f0a"; g.lineWidth = 7; for (const s of [-1, 1]) { const x0 = 256 + s * ex + s * 44; g.beginPath(); g.moveTo(x0, ey - 40); g.lineTo(x0 + s * 22, ey - 56); g.moveTo(x0 - s * 6, ey - 52); g.lineTo(x0 + s * 8, ey - 72); g.stroke(); } }
  drawBrow(g, 256 - ex, ey - 82, -1, st); drawBrow(g, 256 + ex, ey - 82, 1, st);
  if (st.glasses) { g.strokeStyle = "#7a2fa0"; g.lineWidth = 10; g.beginPath(); g.arc(256 - ex, ey + 4, 70, 0, TAU); g.moveTo(256 + ex + 70, ey + 4); g.arc(256 + ex, ey + 4, 70, 0, TAU); g.moveTo(256 - 8, ey); g.lineTo(256 + 8, ey); g.stroke(); }
  if (st.cheeks) { g.fillStyle = st.cheeks; g.beginPath(); g.ellipse(256 - 150, 330, 34, 20, 0, 0, TAU); g.ellipse(256 + 150, 330, 34, 20, 0, 0, TAU); g.fill(); }
  drawMouth(g, 256, my, st.mouth, st);
  if (st.mustache) {
    g.fillStyle = "#f4f1ea"; g.strokeStyle = "#1a0f0a"; g.lineWidth = 7;
    g.beginPath(); g.moveTo(256, my - 40);
    g.bezierCurveTo(226, my - 66, 160, my - 60, 140, my - 20); g.bezierCurveTo(170, my - 10, 220, my - 10, 256, my - 28);
    g.bezierCurveTo(292, my - 10, 342, my - 10, 372, my - 20); g.bezierCurveTo(352, my - 60, 286, my - 66, 256, my - 40);
    g.closePath(); g.fill(); g.stroke();
  }
}

// ------------------------------------------------------------------ bonecos
const POSES = {
  stand: { aLx: 0.05, aLz: 0.14, eL: -0.18, aRx: 0.05, aRz: -0.14, eR: -0.18 },
  chest: { aLx: 0.05, aLz: 0.14, eL: -0.2, aRx: -0.55, aRz: 0.55, eR: -2.05, sp: 0.05 },
  point: { aLx: 0.1, aLz: 0.2, eL: -0.3, aRx: -1.55, aRz: -0.05, eR: -0.05, sp: 0.08 },
  up: { aLx: -0.2, aLz: 2.55, eL: -0.35, aRx: -0.2, aRz: -2.55, eR: -0.35, sp: -0.06 },
  head: { aLx: -0.35, aLz: 2.15, eL: -2.35, aRx: -0.35, aRz: -2.15, eR: -2.35 },
  reach: { aLx: -1.45, aLz: 0.12, eL: -0.15, aRx: -1.45, aRz: -0.12, eR: -0.15, sp: 0.25 },
  crossed: { aLx: -0.55, aLz: -0.45, eL: -1.95, aRx: -0.6, aRz: 0.45, eR: -1.9 },
  hips: { aLx: 0.35, aLz: 0.75, eL: -1.5, aRx: 0.35, aRz: -0.75, eR: -1.5 },
  sit: { aLx: -0.45, aLz: 0.25, eL: -0.9, aRx: -0.45, aRz: -0.25, eR: -0.9, lLx: -1.5, kL: 1.45, lRx: -1.5, kR: 1.45 },
  cart: { aLx: -1.0, aLz: 0.35, eL: -0.6, aRx: -1.0, aRz: -0.35, eR: -0.6, lLx: -1.45, kL: 0.15, lRx: -1.45, kR: 0.15, sp: 0.1 },
  kneel: { aLx: -1.2, aLz: 0.2, eL: -0.3, aRx: -1.2, aRz: -0.2, eR: -0.3, lLx: -0.6, kL: 1.6, lRx: 0.2, kR: 1.9, sp: 0.35 },
  push: { aLx: -1.35, aLz: 0.18, eL: -0.25, aRx: -1.35, aRz: -0.18, eR: -0.25, sp: 0.45 },
  grab: { aLx: 0.1, aLz: 0.5, eL: -0.6, aRx: -2.9, aRz: -0.25, eR: -0.1 },
  paper: { aLx: 0.05, aLz: 0.2, eL: -0.3, aRx: -1.25, aRz: -0.1, eR: -0.75 },
  stern: { aLx: 0.35, aLz: 0.75, eL: -1.5, aRx: -1.6, aRz: 0.05, eR: -0.05, sp: 0.06 },
  shrug: { aLx: -0.3, aLz: 0.8, eL: -1.3, aRx: -0.3, aRz: -0.8, eR: -1.3 },
  rock: { aLx: -1.15, aLz: 0.75, eL: -0.45, aRx: -0.55, aRz: 0.45, eR: -1.55, lLx: -0.35, kL: 0.55, lRx: 0.25, kR: 0.35, sp: 0.12 },
};
const JOINTS = ["aLx", "aLz", "eL", "aRx", "aRz", "eR", "lLx", "kL", "lRx", "kR", "sp"];
function poseVals(name, ph, t) {
  if (name === "run" || name === "pushrun") {
    const s = Math.sin(ph), c = Math.cos(ph);
    const base = name === "run"
      ? { aLx: 0.95 * s, aLz: 0.18, eL: -1.3, aRx: -0.95 * s, aRz: -0.18, eR: -1.3, sp: 0.22 }
      : { ...POSES.push };
    return { ...base, lLx: -0.85 * s - 0.1, kL: 0.6 + 0.6 * Math.max(0, c), lRx: 0.85 * s - 0.1, kR: 0.6 + 0.6 * Math.max(0, -c) };
  }
  if (name === "walk") {
    const s = Math.sin(ph);
    return { aLx: 0.45 * s, aLz: 0.12, eL: -0.4, aRx: -0.45 * s, aRz: -0.12, eR: -0.4, lLx: -0.45 * s, kL: 0.25 + 0.25 * Math.max(0, Math.cos(ph)), lRx: 0.45 * s, kR: 0.25 + 0.25 * Math.max(0, -Math.cos(ph)) };
  }
  const p = { ...(POSES[name] || POSES.stand) };
  if (name === "rock") { p.aRx += 0.4 * Math.sin(t * 24); p.eR += 0.15 * Math.sin(t * 24 + 0.5); p.sp += 0.08 * Math.abs(Math.sin(t * 9)); }
  if (name === "up" || name === "head") { p.aLz += 0.12 * Math.sin(t * 19); p.aRz -= 0.12 * Math.sin(t * 19 + 1); }
  return p;
}

// Boneco de brinquedo com proporção quase humana (cabeça ~1/4 a 1/6 da altura), juntas esféricas para não abrir buraco
// quando dobra, mão com palma, quatro dedos e polegar, sapato arredondado. Cada osso é uma cápsula que vai de uma
// junta até a próxima, então as pontas arredondadas ficam sempre centradas na junta.
function makePerson(o) {
  const root = new THREE.Group();
  const shoeH = o.legR * 1.55;
  const hipY = o.thigh + o.shin + o.legR * 0.3 + shoeH * 0.5;
  const hips = new THREE.Group(); hips.position.y = hipY; root.add(hips);
  const torso = new THREE.Group(); hips.add(torso);
  const bw = o.bodyW, bh = o.body, zs = o.bodyD / o.bodyW;
  const lower = o.dress || o.pants;
  // pelve
  const pel = mesh(new THREE.SphereGeometry(bw * 0.47, 28, 16, 0, TAU, Math.PI * 0.32, Math.PI * 0.68), lower); pel.scale.set(1, 0.55, zs); pel.position.y = -0.01; hips.add(pel);
  // tronco (perfil girado: cintura, barriga, peito, ombros)
  const prof = [[0.001, -0.02], [bw * 0.45, -0.02], [bw * 0.47, bh * 0.25], [bw * 0.5, bh * 0.62], [bw * 0.49, bh * 0.8], [bw * 0.42, bh * 0.92], [bw * 0.26, bh * 0.985], [0.001, bh]];
  const tg = new THREE.LatheGeometry(prof.map(([x, y]) => new THREE.Vector2(x, y)), 32);
  const tor = mesh(tg, o.shirt); tor.scale.z = zs; torso.add(tor);
  if (!o.dress) { const belt = mesh(new THREE.CylinderGeometry(bw * 0.475, bw * 0.48, 0.09, 28), o.pants, { ink: false }); belt.scale.z = zs; belt.position.y = 0.01; torso.add(belt); }
  else {
    // saia rodada
    const sk = [[bw * 0.46, 0.04], [bw * 0.55, -o.thigh * 0.3], [bw * 0.78, -o.thigh * 0.85], [bw * 0.8, -o.thigh * 0.9]];
    const sg = new THREE.LatheGeometry(sk.map(([x, y]) => new THREE.Vector2(x, y)), 32); sg.computeVertexNormals();
    const skirt = mesh(sg, o.dress, { extra: { side: THREE.DoubleSide } }); skirt.scale.z = zs * 1.05; hips.add(skirt);
  }
  if (o.collar) { const c = mesh(new THREE.TorusGeometry(bw * 0.24, 0.025, 8, 24), o.collar, { ink: false }); c.rotation.x = Math.PI / 2; c.scale.y = zs; c.position.y = bh * 0.97; torso.add(c); }
  // pescoço + cabeça
  const neck = new THREE.Group(); neck.position.y = bh * 0.95; torso.add(neck);
  const headR = o.headR;
  const nk = mesh(new THREE.CylinderGeometry(headR * 0.3, headR * 0.34, headR * 0.7, 16), o.skin, { ink: false }); nk.position.y = headR * 0.25; neck.add(nk);
  const head = mesh(sph(headR, 40, 30), o.skin); head.scale.set(o.headSX || 0.94, 1.08, 0.92); head.position.y = headR * 1.2; neck.add(head);
  const fc = faceCanvas(), fg = fc.getContext("2d"); const ftex = new THREE.CanvasTexture(fc); ftex.colorSpace = THREE.SRGBColorSpace; ftex.anisotropy = 8;
  const faceGeo = new THREE.SphereGeometry(headR * 1.004, 48, 32, Math.PI / 2 - 0.95, 1.9, 0.62, 1.42);
  const face = new THREE.Mesh(faceGeo, new THREE.MeshBasicMaterial({ map: ftex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }));
  face.renderOrder = 2; head.add(face);
  for (const s of [-1, 1]) { const ear = mesh(sph(headR * 0.2, 14, 10), o.skin, { ink: false }); ear.position.set(s * headR * 0.96, -headR * 0.05, -headR * 0.05); ear.scale.set(0.45, 1, 0.75); head.add(ear); }
  const HAIR = 0x1d1512;
  if (o.hair === "afro") {
    const base = mesh(new THREE.SphereGeometry(headR * 1.06, 28, 16, 0, TAU, 0, 1.75), HAIR, { ink: false }); base.rotation.x = -0.55; base.position.set(0, headR * 0.06, -headR * 0.05); head.add(base);
    for (let k = 0; k < 60; k++) {
      const a = (k / 60) * TAU * 4.0, el = 0.2 + 1.2 * ((k * 0.618) % 1);
      const r = headR * 1.02;
      const p = V(Math.cos(a) * Math.cos(el) * r, Math.sin(el) * r + headR * 0.2, Math.sin(a) * Math.cos(el) * r);
      if (p.z > headR * 0.35 && p.y < headR * 0.85) continue;
      const b = mesh(sph(headR * (0.22 + 0.06 * hash(k)), 14, 10), HAIR, { ink: false }); b.position.copy(p); b.position.z -= headR * 0.1; head.add(b);
    }
  } else if (o.hair === "bun") {
    const cap1 = mesh(new THREE.SphereGeometry(headR * 1.05, 28, 16, 0, TAU, 0, 1.5), HAIR, { ink: false }); cap1.position.z = -headR * 0.05; cap1.rotation.x = -0.5; head.add(cap1);
    const bun = mesh(sph(headR * 0.45), HAIR, { ink: false }); bun.position.set(0, headR * 1.0, -headR * 0.6); head.add(bun);
  } else if (o.hair === "scarf") {
    const sc = mesh(new THREE.SphereGeometry(headR * 1.08, 28, 16, 0, TAU, 0, 1.45), o.scarf, { ink: false }); sc.rotation.x = -0.45; sc.position.z = -headR * 0.05; head.add(sc);
    const knot = mesh(sph(headR * 0.24), o.scarf, { ink: false }); knot.position.set(0, headR * 0.5, -headR * 1.05); head.add(knot);
    for (const s of [-1, 1]) { const curl = mesh(sph(headR * 0.18), 0x8a8682, { ink: false }); curl.position.set(s * headR * 0.86, -headR * 0.12, headR * 0.12); head.add(curl); }
  } else if (o.hair === "white") {
    for (const s of [-1, 1]) { const w = mesh(sph(headR * 0.32), 0xf2f0ea, { ink: false }); w.position.set(s * headR * 0.84, -headR * 0.02, -headR * 0.28); w.scale.set(0.55, 0.9, 1.2); head.add(w); }
    const back = mesh(sph(headR * 0.5), 0xf2f0ea, { ink: false }); back.position.set(0, -headR * 0.1, -headR * 0.78); back.scale.set(1.4, 0.7, 0.5); head.add(back);
  }
  let hat = null;
  if (o.hat) {
    hat = new THREE.Group();
    const straw = 0xe8c872;
    const brim = mesh(new THREE.CylinderGeometry(headR * 1.55, headR * 1.6, 0.025, 32), straw, { ink: INK_PROP }); hat.add(brim);
    const crown = mesh(new THREE.CylinderGeometry(headR * 0.86, headR * 0.98, headR * 0.62, 28), straw, { ink: INK_PROP }); crown.position.y = headR * 0.31; hat.add(crown);
    const band = mesh(new THREE.CylinderGeometry(headR * 0.99, headR * 0.995, headR * 0.17, 28), 0x8b2a1e, { ink: false }); band.position.y = headR * 0.1; hat.add(band);
    hat.position.set(0, headR * 0.92, -headR * 0.1); hat.rotation.x = -0.2; head.add(hat);
  }
  // braços: ombro (bola) -> braço -> cotovelo (bola) -> antebraço -> punho -> mão
  const arms = {};
  const skinArm = o.longSleeve ? o.shirt : o.skin;
  for (const [s, k] of [[1, "L"], [-1, "R"]]) {
    const r = o.armR;
    const sh = new THREE.Group(); sh.position.set(s * (bw * 0.5 - r * 0.35), bh * 0.84, 0); torso.add(sh);
    const ball = mesh(sph(r * 1.55, 18, 14), o.shirt, { ink: false }); ball.scale.set(1, 0.9, zs * 1.6 > 1 ? 1 : 1); sh.add(ball);
    const up = mesh(cap(r, o.ua), skinArm); up.position.y = -o.ua / 2; sh.add(up);
    const sleeve = mesh(new THREE.CylinderGeometry(r * 1.45, r * 1.6, o.ua * 0.5, 18), o.shirt); sleeve.position.y = -o.ua * 0.2; sh.add(sleeve);
    const el = new THREE.Group(); el.position.y = -o.ua; sh.add(el);
    const elb = mesh(sph(r * 1.0, 14, 10), skinArm, { ink: false }); el.add(elb);
    const lo = mesh(cap(r * 0.92, o.fa), skinArm); lo.position.y = -o.fa / 2; el.add(lo);
    if (o.longSleeve) { const cuff = mesh(new THREE.CylinderGeometry(r * 1.05, r * 1.05, 0.03, 14), o.shirt, { ink: false }); cuff.position.y = -o.fa + 0.01; el.add(cuff); }
    const wr = new THREE.Group(); wr.position.y = -o.fa; el.add(wr);
    // mão: palma achatada virada para o corpo, dedos para baixo, polegar para a frente
    const palm = mesh(sph(r * 1.45, 16, 12), o.skin); palm.scale.set(0.62, 1.0, 1.05); palm.position.y = -r * 1.25; wr.add(palm);
    for (let f = 0; f < 4; f++) {
      const fz = (f - 1.5) * r * 0.62;
      const fl = r * (f === 0 || f === 3 ? 0.95 : 1.15);
      const fg2 = new THREE.Group(); fg2.position.set(0, -r * 2.25, fz); fg2.rotation.x = (f - 1.5) * -0.08; fg2.rotation.z = s * 0.35; wr.add(fg2);
      const fm = mesh(cap(r * 0.3, fl), o.skin, { ink: false }); fm.position.y = -fl / 2; fg2.add(fm);
    }
    const th = new THREE.Group(); th.position.set(-s * r * 0.15, -r * 0.9, r * 1.05); th.rotation.set(0.9, 0, s * 0.3); wr.add(th);
    const thm = mesh(cap(r * 0.33, r * 0.8), o.skin, { ink: false }); thm.position.y = -r * 0.45; th.add(thm);
    arms[k] = { sh, el, hand: wr };
  }
  // pernas: quadril -> coxa -> joelho (bola) -> canela -> sapato
  const legs = {};
  for (const [s, k] of [[1, "L"], [-1, "R"]]) {
    const r = o.legR;
    const hp = new THREE.Group(); hp.position.set(s * bw * 0.23, 0.0, 0); hips.add(hp);
    const hb = mesh(sph(r * 1.12, 16, 12), lower, { ink: false }); hp.add(hb);
    const th = mesh(cap(r * 1.08, o.thigh), o.dress ? o.skin : o.pants); th.position.y = -o.thigh / 2; hp.add(th);
    const kn = new THREE.Group(); kn.position.y = -o.thigh; hp.add(kn);
    const shinCol = o.dress || o.shorts ? o.skin : o.pants;
    const kb = mesh(sph(r * 1.0, 14, 10), shinCol, { ink: false }); kn.add(kb);
    const sn = mesh(cap(r * 0.95, o.shin), shinCol); sn.position.y = -o.shin / 2; kn.add(sn);
    if (o.socks) { const sk = mesh(new THREE.CylinderGeometry(r * 1.0, r * 0.98, o.shin * 0.3, 14), o.socks, { ink: false }); sk.position.y = -o.shin * 0.85; kn.add(sk); }
    const shoe = new THREE.Group(); shoe.position.y = -o.shin; kn.add(shoe);
    const sb = mesh(rbox(r * 2.4, shoeH, r * 4.0, shoeH * 0.48), o.shoes); sb.position.set(0, -r * 0.3, r * 0.85); shoe.add(sb);
    const sole = mesh(rbox(r * 2.5, shoeH * 0.28, r * 4.1, shoeH * 0.12), o.sole || 0xf4f1ea, { ink: false }); sole.position.set(0, -r * 0.3 - shoeH * 0.38, r * 0.85); shoe.add(sole);
    legs[k] = { hp, kn };
  }
  return { root, hips, torso, neck, head, face, fg, ftex, arms, legs, hat, o, hipY, lastFace: "" };
}

function applyPose(P, vals) {
  const g = (k) => vals[k] || 0;
  P.arms.L.sh.rotation.set(g("aLx"), 0, g("aLz")); P.arms.L.el.rotation.x = g("eL");
  P.arms.R.sh.rotation.set(g("aRx"), 0, g("aRz")); P.arms.R.el.rotation.x = g("eR");
  P.legs.L.hp.rotation.x = g("lLx"); P.legs.L.kn.rotation.x = g("kL");
  P.legs.R.hp.rotation.x = g("lRx"); P.legs.R.kn.rotation.x = g("kR");
  P.torso.rotation.x = g("sp");
}
function blendPose(a, b, k) { const r = {}; for (const j of JOINTS) r[j] = lerp(a[j] || 0, b[j] || 0, k); return r; }

function makeGoat() {
  const root = new THREE.Group();
  const body = new THREE.Group(); body.position.y = 0.62; root.add(body);
  const W1 = 0xf3efe6, G = 0x9e9488;
  const torso = mesh(cap(0.27, 0.55), W1); torso.rotation.x = Math.PI / 2; torso.scale.set(1, 1, 0.95); body.add(torso);
  const tail = mesh(new THREE.ConeGeometry(0.06, 0.2, 10), W1); tail.position.set(0, 0.17, -0.55); tail.rotation.x = -0.9; body.add(tail);
  const legs = [];
  for (const [x, z] of [[0.15, 0.32], [-0.15, 0.32], [0.15, -0.32], [-0.15, -0.32]]) {
    const hp = new THREE.Group(); hp.position.set(x, -0.08, z); body.add(hp);
    const l = mesh(cap(0.055, 0.4), W1); l.position.y = -0.26; hp.add(l);
    const hoof = mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.07, 10), 0x3b2a22); hoof.position.y = -0.5; hp.add(hoof);
    legs.push(hp);
  }
  const neck = new THREE.Group(); neck.position.set(0, 0.16, 0.42); body.add(neck);
  const nk = mesh(cap(0.11, 0.2), W1); nk.position.set(0, 0.12, 0.02); nk.rotation.x = 0.5; neck.add(nk);
  const head = new THREE.Group(); head.position.set(0, 0.3, 0.12); neck.add(head);
  const skull = mesh(sph(0.2, 30, 22), W1); skull.scale.set(0.95, 1, 1.15); head.add(skull);
  const snout = mesh(sph(0.13, 20, 14), 0xf8ded3); snout.position.set(0, -0.07, 0.17); snout.scale.set(1.05, 0.85, 0.9); head.add(snout);
  const fc = faceCanvas(), fg = fc.getContext("2d"); const ftex = new THREE.CanvasTexture(fc); ftex.colorSpace = THREE.SRGBColorSpace;
  const face = new THREE.Mesh(new THREE.SphereGeometry(0.2 * 1.01, 40, 28, Math.PI / 2 - 0.95, 1.9, 0.62, 1.42), new THREE.MeshBasicMaterial({ map: ftex, transparent: true, depthWrite: false }));
  face.scale.set(0.95, 1, 1.15); face.renderOrder = 2; head.add(face);
  for (const s of [-1, 1]) {
    const horn = mesh(new THREE.ConeGeometry(0.045, 0.26, 10), 0xc9b48e, { ink: INK_PROP }); horn.position.set(s * 0.09, 0.2, -0.06); horn.rotation.set(-0.7, 0, s * -0.25); head.add(horn);
    const ear = mesh(sph(0.08, 12, 8), G); ear.position.set(s * 0.21, 0.05, -0.04); ear.scale.set(1.5, 0.4, 0.7); ear.rotation.z = s * -0.4; head.add(ear);
  }
  const beard = mesh(new THREE.ConeGeometry(0.05, 0.18, 10), 0xd8d2c6); beard.position.set(0, -0.22, 0.12); beard.rotation.x = Math.PI + 0.25; head.add(beard);
  const mouthSock = new THREE.Group(); mouthSock.position.set(0, -0.14, 0.28); head.add(mouthSock);
  return { root, body, head, neck, legs, face, fg, ftex, mouthSock, lastFace: "", goat: true };
}

// ------------------------------------------------------------------ objetos
function makeBackpack() {
  const g = new THREE.Group();
  const b = mesh(new THREE.BoxGeometry(0.42, 0.5, 0.22, 2, 2, 2), 0x3fbf3a, { ink: INK_PROP }); g.add(b);
  const top = mesh(new THREE.CylinderGeometry(0.11, 0.11, 0.42, 14, 1, false, 0, Math.PI), 0x37a833, { ink: INK_PROP }); top.rotation.z = Math.PI / 2; top.position.y = 0.25; g.add(top);
  const pocket = mesh(new THREE.BoxGeometry(0.3, 0.2, 0.08), 0x2f9a2c, { ink: INK_PROP }); pocket.position.set(0, -0.08, 0.14); g.add(pocket);
  const zip = mesh(new THREE.BoxGeometry(0.32, 0.025, 0.02), 0xffd23a, { ink: false }); zip.position.set(0, 0.02, 0.185); g.add(zip);
  return g;
}
function makeCart() {
  const g = new THREE.Group();
  const plank = mesh(new THREE.BoxGeometry(0.62, 0.07, 1.65), 0xc98a4b, { ink: INK_PROP }); plank.position.y = 0.2; g.add(plank);
  const front = mesh(new THREE.BoxGeometry(0.9, 0.08, 0.12), 0xa86c36, { ink: INK_PROP }); front.position.set(0, 0.17, 0.72); g.add(front);
  const seat = mesh(new THREE.BoxGeometry(0.62, 0.28, 0.1), 0xa86c36, { ink: INK_PROP }); seat.position.set(0, 0.36, -0.15); g.add(seat);
  const wheels = [];
  for (const [x, z] of [[0.4, 0.72], [-0.4, 0.72], [0.28, -0.7], [-0.28, -0.7]]) {
    const w = mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.07, 16), 0x5b5f66, { ink: INK_PROP }); w.rotation.z = Math.PI / 2; w.position.set(x, 0.1, z); g.add(w); wheels.push(w);
  }
  const rope = mesh(new THREE.TorusGeometry(0.22, 0.018, 6, 20, Math.PI), 0xe6d49a, { ink: false }); rope.position.set(0, 0.2, 0.78); rope.rotation.x = -Math.PI / 2; g.add(rope);
  return { g, wheels };
}
function makePaper() {
  const g = new THREE.Group();
  const p = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.48, 6, 6), toon(0xfbfbf4, { side: THREE.DoubleSide }));
  const pos = p.geometry.attributes.position; for (let i = 0; i < pos.count; i++) pos.setZ(i, 0.03 * Math.sin(pos.getX(i) * 9) + 0.02 * Math.sin(pos.getY(i) * 7)); p.geometry.computeVertexNormals();
  g.add(p);
  // linhas azuis do caderno e margem vermelha (caderno em branco)
  for (let k = 0; k < 7; k++) { const l = new THREE.Mesh(new THREE.PlaneGeometry(0.33, 0.006), new THREE.MeshBasicMaterial({ color: 0x8fb8f0 })); l.position.set(0, 0.17 - k * 0.055, 0.035); g.add(l); }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.006, 0.46), new THREE.MeshBasicMaterial({ color: 0xf08f8f })); m.position.set(-0.12, 0, 0.036); g.add(m);
  return g;
}

// ------------------------------------------------------------------ mundo: rua de paralelepípedo numa ladeira, casas com textura pintada,
// campo ondulado que sobe em morros até a neblina do horizonte (não tem borda), árvores, moitas, tufos de grama, pedras, bandeirinhas.
const STREET_Z0 = -0.9, STREET_Z1 = 7.0, WALK0 = -2.6, WALK1 = 8.6;
function hill(x, z) {
  return 2.6 * Math.sin(x * 0.041 + 1.3) * Math.sin(z * 0.047 + 0.4) + 1.3 * Math.sin(x * 0.097 + z * 0.071) + 0.55 * Math.sin(x * 0.23 - z * 0.19 + 2.0) + 0.25 * Math.sin(x * 0.61 + z * 0.43);
}
// faixa plana da cidade (rua + casas) e, fora dela, campo que ondula e sobe devagar
const BAND0 = -9.5, BAND1 = 17.5;
function groundY(x, z) {
  const d = z < BAND0 ? BAND0 - z : z > BAND1 ? z - BAND1 : 0;
  if (d <= 0) return h(x);
  const k = ease(d / 14);
  return h(x) + k * (hill(x, z) + 1.0) + 0.0016 * d * d + 0.05 * d;
}
function stucco(hex) {
  return ctex("stucco" + hex, 256, 256, (g, r) => {
    g.fillStyle = hex; g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 26; i++) { const x = r() * 256, y = r() * 256, rad = 20 + r() * 70; const gr = g.createRadialGradient(x, y, 0, x, y, rad); const d = r() < 0.5; gr.addColorStop(0, d ? "rgba(90,60,40,0.07)" : "rgba(255,250,235,0.08)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2); }
    // barrado sujo embaixo
    const gb = g.createLinearGradient(0, 200, 0, 256); gb.addColorStop(0, "rgba(90,60,40,0)"); gb.addColorStop(1, "rgba(90,60,40,0.12)"); g.fillStyle = gb; g.fillRect(0, 200, 256, 56);
  });
}
function glassTex() {
  return ctex("glass", 128, 128, (g) => {
    const gr = g.createLinearGradient(0, 0, 128, 128); gr.addColorStop(0, "#9fd3f0"); gr.addColorStop(0.45, "#4f86b8"); gr.addColorStop(1, "#2c4f78"); g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
    g.fillStyle = "rgba(255,255,255,0.45)"; g.beginPath(); g.moveTo(18, 0); g.lineTo(46, 0); g.lineTo(0, 46); g.lineTo(0, 18); g.fill();
    g.fillStyle = "rgba(255,255,255,0.25)"; g.beginPath(); g.moveTo(64, 0); g.lineTo(74, 0); g.lineTo(0, 74); g.lineTo(0, 64); g.fill();
  });
}
const wallMats = new Map();
function wallMat(hex, w, hh) {
  const key = hex + w + "x" + hh;
  if (!wallMats.has(key)) { const t = stucco("#" + new THREE.Color(hex).lerp(new THREE.Color(0xfff8ee), 0.22).getHexString()).clone(); t.needsUpdate = true; t.repeat.set(w / 1.2, hh / 1.2); wallMats.set(key, lam({ map: t })); }
  return wallMats.get(key);
}
const roofMats = new Map();
function roofMat(hex) {
  if (!roofMats.has(hex)) { const t = roofHD(hex).clone(); t.needsUpdate = true; t.repeat.set(0.45, 0.45); roofMats.set(hex, lam({ map: t })); }
  return roofMats.get(hex);
}
const css = (n) => "#" + new THREE.Color(n).getHexString();
function windowAt(g, x, y, z, ww, wh, frame, shutter) {
  const glass = new THREE.Mesh(new THREE.PlaneGeometry(ww, wh), lam({ map: glassTex() })); glass.position.set(x, y, z + 0.005); g.add(glass);
  const fm = toon(frame);
  for (const [sx, sy, w, hh] of [[x, y + wh / 2 + 0.04, ww + 0.16, 0.08], [x, y - wh / 2 - 0.05, ww + 0.26, 0.1], [x - ww / 2 - 0.04, y, 0.08, wh], [x + ww / 2 + 0.04, y, 0.08, wh], [x, y, 0.05, wh], [x, y + wh * 0.1, ww, 0.05]]) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, hh, 0.08), fm); m.position.set(sx, sy, z + 0.04); m.castShadow = true; g.add(m);
  }
  if (shutter) for (const s of [-1, 1]) {
    const sh = new THREE.Mesh(new THREE.BoxGeometry(ww * 0.5, wh + 0.1, 0.05), toon(shutter)); sh.position.set(x + s * (ww * 0.5 + 0.2), y, z + 0.04); sh.castShadow = true; g.add(sh);
    for (let k = 0; k < 5; k++) { const sl = new THREE.Mesh(new THREE.BoxGeometry(ww * 0.42, 0.025, 0.02), toon(new THREE.Color(shutter).multiplyScalar(0.8).getHex())); sl.position.set(x + s * (ww * 0.5 + 0.2), y - wh * 0.38 + k * wh * 0.19, z + 0.075); g.add(sl); }
  }
}
function house(scene, x, z, w, d, hh, wall, roof, opts = {}) {
  const y = opts.y ?? h(x);
  const g = new THREE.Group(); g.position.set(x, y, z); if (opts.ry) g.rotation.y = opts.ry; scene.add(g);
  const wm = wallMat(css(wall), w, hh);
  const shadowOn = !NO_SHADOW;
  const box = (bw, bh, bd, mat) => { const m = new THREE.Mesh(new THREE.BoxGeometry(bw, bh, bd), mat); m.castShadow = shadowOn; m.receiveShadow = true; return m; };
  // embasamento (absorve o desnível da ladeira) com barrado mais escuro
  const base = box(w + 0.06, 2.2, d + 0.06, toon(new THREE.Color(wall).multiplyScalar(0.72).getHex())); base.position.y = -1.0; g.add(base);
  if (opts.window) {
    const [wx, wy, ww, wh] = opts.window;
    const parts = [[-w / 2, wx - ww / 2, 0, hh], [wx + ww / 2, w / 2, 0, hh], [wx - ww / 2, wx + ww / 2, 0, wy - wh / 2], [wx - ww / 2, wx + ww / 2, wy + wh / 2, hh]];
    for (const [x0, x1, y0, y1] of parts) { const m = box(x1 - x0, y1 - y0, 0.25, wm); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, d / 2 - 0.125); g.add(m); }
    const room = 1.4, bd = d - 0.25 - room;
    const back = box(w, hh, bd, wm); back.position.set(0, hh / 2, -d / 2 + bd / 2); g.add(back);
    const inside = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.1, hh - 0.05), toon(0xe8c9a0)); inside.position.set(0, hh / 2, -d / 2 + bd + 0.01); g.add(inside);
    // quadro e prateleira dentro do quarto (para a janela não parecer um buraco)
    const pic = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.38), toon(0x3f8fd8)); pic.position.set(wx + 0.25, wy + 0.15, -d / 2 + bd + 0.02); g.add(pic);
    const ceil = box(w, 0.1, room, toon(0xf4ead8)); ceil.position.set(0, hh - 0.05, d / 2 - 0.25 - room / 2); g.add(ceil);
    const floor = box(w, 0.05, room, toon(0xb7834f)); floor.position.set(0, 0.0, d / 2 - 0.25 - room / 2); g.add(floor);
    for (const sx of [-1, 1]) { const sw = box(0.1, hh, room, toon(0xe8c9a0)); sw.position.set(sx * (w / 2 - 0.05), hh / 2, d / 2 - 0.25 - room / 2); g.add(sw); }
    const fr = opts.frame || 0xffffff;
    for (const [sx, sy, sw, sh] of [[wx, wy + wh / 2 + 0.06, ww + 0.3, 0.12], [wx, wy - wh / 2 - 0.07, ww + 0.42, 0.14], [wx - ww / 2 - 0.06, wy, 0.12, wh], [wx + ww / 2 + 0.06, wy, 0.12, wh]]) {
      const m = box(sw, sh, 0.14, toon(fr)); m.position.set(sx, sy, d / 2 + 0.03); g.add(m);
    }
    for (const s of [-1, 1]) { const sh = box(ww * 0.5, wh + 0.1, 0.06, toon(opts.shutter || 0x2f7fd9)); sh.position.set(wx + s * (ww * 0.78), wy, d / 2 + 0.05); g.add(sh); }
    // floreira
    const box2 = box(ww + 0.3, 0.2, 0.25, toon(0x9b5a2e)); box2.position.set(wx, wy - wh / 2 - 0.24, d / 2 + 0.14); g.add(box2);
    for (let k = 0; k < 7; k++) { const f = new THREE.Mesh(sph(0.07, 8, 6), toon([0xff4f7a, 0xffd23f, 0xffffff][k % 3])); f.position.set(wx - ww / 2 + k * ww / 6, wy - wh / 2 - 0.1, d / 2 + 0.16); g.add(f); }
  } else {
    const b = box(w, hh, d, wm); b.position.y = hh / 2; g.add(b);
    const nWin = Math.max(1, Math.floor(w / 2.3));
    for (let k = 0; k < nWin; k++) {
      const wx = -w / 2 + (k + 0.5) * (w / nWin);
      if (Math.abs(wx - (opts.door ?? w * 0.3)) < 0.9) continue;
      windowAt(g, wx, hh * 0.56, d / 2, 0.8, 0.95, opts.frame || 0xffffff, opts.shutter);
    }
  }
  if (opts.door !== false) {
    const dx = opts.door ?? w * 0.3;
    const dr = box(0.9, 1.85, 0.08, toon(opts.doorColor || 0x8a4b2a)); dr.position.set(dx, 0.925, d / 2 + 0.03); g.add(dr);
    for (let k = 0; k < 2; k++) { const p = box(0.32, 0.7, 0.03, toon(new THREE.Color(opts.doorColor || 0x8a4b2a).multiplyScalar(0.82).getHex())); p.position.set(dx + (k - 0.5) * 0.4, 1.25, d / 2 + 0.08); g.add(p); }
    const knob = new THREE.Mesh(sph(0.04, 10, 8), toon(0xffd23f, { metalness: 0.3, roughness: 0.4 })); knob.position.set(dx + 0.32, 0.95, d / 2 + 0.1); g.add(knob);
    const step = box(1.2, 0.16, 0.45, toon(0xcfc4b4)); step.position.set(dx, 0.02, d / 2 + 0.22); g.add(step);
    const lintel = box(1.1, 0.1, 0.12, toon(opts.frame || 0xffffff)); lintel.position.set(dx, 1.9, d / 2 + 0.05); g.add(lintel);
  }
  // telhado de duas águas com beiral e textura de telha
  const rh = opts.roofH || 1.15, ov = 0.35;
  const shape = new THREE.Shape(); shape.moveTo(-w / 2 - ov, -0.12); shape.lineTo(w / 2 + ov, -0.12); shape.lineTo(0, rh); shape.closePath();
  const rg = new THREE.ExtrudeGeometry(shape, { depth: d + 0.6, bevelEnabled: false });
  const r = new THREE.Mesh(rg, [wm, roofMat(css(roof))]); r.castShadow = shadowOn; r.receiveShadow = true; r.position.set(0, hh, -d / 2 - 0.3); g.add(r);
  const ridge = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, d + 0.65, 10), toon(new THREE.Color(roof).multiplyScalar(0.75).getHex())); ridge.rotation.x = Math.PI / 2; ridge.position.set(0, hh + rh - 0.02, 0); g.add(ridge);
  // calha/faixa sob o beiral
  const fascia = box(w + 0.1, 0.12, d + 0.1, toon(opts.frame || 0xffffff)); fascia.position.y = hh - 0.02; g.add(fascia);
  if (opts.chimney) { const c = box(0.4, 0.9, 0.4, toon(0xb0563a)); c.position.set(w * 0.25, hh + rh * 0.6, -d * 0.15); g.add(c); }
  return g;
}

// ---- vegetação e enfeites instanciados
function instanced(scene, geo, mat, list, { shadow = true, recv = true } = {}) {
  const im = new THREE.InstancedMesh(geo, mat, list.length);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  list.forEach((it, i) => {
    e.set(it.rx || 0, it.ry || 0, it.rz || 0); q.setFromEuler(e);
    m.compose(V(it.x, it.y, it.z), q, it.s instanceof THREE.Vector3 ? it.s : V(it.s, it.s, it.s)); im.setMatrixAt(i, m);
    if (it.c !== undefined) im.setColorAt(i, new THREE.Color(it.c));
  });
  im.castShadow = shadow; im.receiveShadow = recv; scene.add(im); return im;
}
function inHouse(x, z) { return (z < -2.75 && z > -7.2 && x > -20 && x < 98) || (z > 10.2 && z < 15.2 && x > -18 && x < 98); }
function inStreet(z) { return z > WALK0 - 0.15 && z < WALK1 + 0.15; }

function buildWorld(scene) {
  const R = (() => { let s = 7; return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; })();
  // céu com degradê + brilho do sol
  const sky = new THREE.Mesh(new THREE.SphereGeometry(500, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    vertexShader: `varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `varying vec3 vp; void main(){ float k = clamp(vp.y*1.9+0.02,0.0,1.0); vec3 c = mix(vec3(0.80,0.92,0.98), vec3(0.24,0.56,0.94), pow(k,0.8)); float s = pow(max(0.0, dot(vp, normalize(vec3(-0.4,0.45,-0.8)))), 12.0); c += vec3(1.0,0.92,0.75)*s*0.25; gl_FragColor = vec4(c,1.0); }` }));
  sky.renderOrder = -2; scene.add(sky);
  // nuvens pintadas (cartões virados para a câmera)
  for (let i = 0; i < 16; i++) {
    const a = (i / 16) * TAU + R() * 0.3, dist = 220 + R() * 120;
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: cloudHD(i + 1), fog: false, depthWrite: false, transparent: true }));
    const s = 70 + R() * 70; sp.scale.set(s, s / 2, 1); sp.position.set(40 + Math.cos(a) * dist, 45 + R() * 50, Math.sin(a) * dist); sp.renderOrder = -1; scene.add(sp);
  }
  // serras ao longe (já com a cor da névoa)
  for (let i = 0; i < 26; i++) {
    const a = (i / 26) * TAU, dist = 330 + R() * 60, r = 60 + R() * 60;
    const m = new THREE.Mesh(sph(r, 24, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color().lerpColors(new THREE.Color(0x6fa874), new THREE.Color(0xb7d6e6), 0.45 + R() * 0.25), fog: false }));
    m.position.set(40 + Math.cos(a) * dist, -r * 0.55 + 10, 4 + Math.sin(a) * dist); m.scale.y = 0.45 + R() * 0.25; m.renderOrder = -1; scene.add(m);
  }
  // terreno grande (sem borda à vista)
  const SX = 640, SZ = 560, NX = 320, NZ = 220;
  const geo = new THREE.PlaneGeometry(SX, SZ, NX, NZ); geo.rotateX(-Math.PI / 2);
  const pos = geo.attributes.position, uv = geo.attributes.uv, col = [];
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i) + 40, z = pos.getZ(i) + 4;
    pos.setX(i, x); pos.setZ(i, z); pos.setY(i, groundY(x, z) - (inStreet(z) ? 0.05 : 0));
    uv.setXY(i, x / 5, z / 5);
    const n = 0.5 + 0.5 * Math.sin(x * 0.13 + Math.sin(z * 0.11) * 2) * Math.sin(z * 0.09 + 1);
    const far = clamp((Math.abs(z - 4) - 20) / 120, 0, 1);
    const c = new THREE.Color().setRGB(0.92 + 0.12 * n, 1.0 + 0.06 * n - 0.04 * far, 0.88 + 0.1 * n - 0.1 * far);
    col.push(c.r, c.g, c.b);
  }
  geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
  const gtex = grassHD(); gtex.repeat.set(1, 1);
  const ground = new THREE.Mesh(geo, lam({ map: gtex, vertexColors: true })); ground.receiveShadow = true; scene.add(ground);
  // tiras que seguem a ladeira (rua, calçadas, meio-fio)
  function strip(z0, z1, y0, mat, x0 = -90, x1 = 170, dx = 0.5, uvs = 0.25, curb = 0) {
    const nx = Math.round((x1 - x0) / dx), P = [], U = [], I = [];
    for (let i = 0; i <= nx; i++) {
      const x = x0 + i * dx;
      for (const [z, yy] of [[z0, y0], [z1, y0]]) { P.push(x, h(x) + yy, z); U.push(x * uvs, z * uvs); }
    }
    for (let i = 0; i < nx; i++) { const a = i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); g.computeVertexNormals();
    const m = new THREE.Mesh(g, mat); m.receiveShadow = true; scene.add(m); return m;
  }
  const ctx = cobbleHD(); ctx.repeat.set(1, 1);
  strip(STREET_Z0, STREET_Z1, 0.0, lam({ map: ctx }), -90, 170, 0.5, 0.33);
  const side = stoneHD("calcada", ["#e9e2d4", "#e2dacb", "#efe8db", "#ddd4c3"], "#bdb2a0"); side.repeat.set(1, 1);
  const sideM = lam({ map: side });
  strip(WALK0, STREET_Z0, 0.14, sideM, -90, 170, 0.5, 0.5); strip(STREET_Z1, WALK1, 0.14, sideM, -90, 170, 0.5, 0.5);
  // faces do meio-fio (vertical)
  for (const z of [STREET_Z0, STREET_Z1]) {
    const nx = 520, P = [], I = [];
    for (let i = 0; i <= nx; i++) { const x = -90 + i * 0.5; P.push(x, h(x) + 0.14, z, x, h(x) - 0.02, z); }
    for (let i = 0; i < nx; i++) { const a = i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals();
    scene.add(new THREE.Mesh(g, lam({ color: 0xd9d1c2, side: THREE.DoubleSide })));
  }
  // casas dos dois lados
  const colors = [[0xffd23f, 0xc8552a], [0xff9fc0, 0xa8403f], [0x86d3f5, 0x9a4a32], [0xb8e27a, 0xb5532f], [0xffb35a, 0x8f3b2a], [0xc9b0ff, 0xa04a3a], [0xff8f7a, 0x8a3a2a], [0x9fe0c9, 0xb85a35], [0xfff0c8, 0xb8452a]];
  const shut = [0x2f7fd9, 0x3fa34a, 0x8f4fd6, 0xe0533a, 0x2fa8a0];
  NO_SHADOW = true; house(scene, -1.2, -4.6, 6.2, 3.6, 3.3, 0xffd23f, 0xc8552a, { window: [-0.6, 1.85, 1.3, 1.1], door: 1.8, doorColor: 0x2f7fd9 }); NO_SHADOW = false;
  house(scene, 12.6, -4.8, 6.0, 3.6, 3.2, 0xff9fc0, 0xa8403f, { door: -1.6, doorColor: 0x6b3fa0, shutter: 0x6b3fa0 });
  for (const [x0, x1] of [[9.6, 11.9], [13.3, 15.6]]) { const m = mesh(rbox(x1 - x0, 0.95, 0.22, 0.05), 0xffb0cf, { ink: false }); m.position.set((x0 + x1) / 2, 0.47, -2.75); scene.add(m); }
  const gate = mesh(new THREE.BoxGeometry(1.35, 0.9, 0.06), 0x6b3fa0, { ink: false }); gate.position.set(12.6, 0.45, -2.75); scene.add(gate);
  let k = 0;
  for (const x of [-27, -20.5, -14, -8, 5.2, 20, 26.5, 33, 39.5, 46, 52.5, 59, 65.5, 72, 78.5, 85, 91.5]) { const [wc, rc] = colors[k % colors.length]; house(scene, x, -4.8 - (k % 2) * 0.4, 5.6, 3.6, 2.9 + (k % 3) * 0.35, wc, rc, { shutter: k % 3 === 0 ? shut[k % shut.length] : null, door: (k % 2 ? -1 : 1) * 1.5, doorColor: shut[(k + 2) % shut.length], chimney: k % 4 === 1 }); k++; }
  k = 3;
  for (const x of [-25, -18.5, -12, -5.5, 1, 7.5, 14, 20.5, 27, 33.5, 40, 46.5, 53, 59.5, 66, 72.5, 79, 85.5, 92]) { const [wc, rc] = colors[k % colors.length]; house(scene, x, 12.4 + (k % 2) * 0.5, 5.6, 3.6, 2.9 + (k % 3) * 0.4, wc, rc, { ry: Math.PI, shutter: k % 2 ? shut[k % shut.length] : null, door: (k % 2 ? 1 : -1) * 1.4, doorColor: shut[(k + 1) % shut.length], chimney: k % 5 === 2 }); k++; }
  // varanda do vô
  const deck = mesh(rbox(3.4, 0.18, 2.0, 0.03), 0xc98a4b, { ink: false }); deck.position.set(5.0, 0.09, -1.8); scene.add(deck);
  for (let i = 0; i < 9; i++) { const pl = new THREE.Mesh(new THREE.BoxGeometry(0.02, 0.005, 1.98), toon(0x8a5a2e)); pl.position.set(3.4 + i * 0.4, 0.183, -1.8); scene.add(pl); }
  for (const s of [-1, 1]) { const p = mesh(new THREE.CylinderGeometry(0.07, 0.08, 2.4, 12), 0xffffff, { ink: false }); p.position.set(5.0 + s * 1.5, 1.2, -0.95); scene.add(p); }
  const aw = mesh(rbox(3.7, 0.1, 2.2, 0.03), 0xc8552a, { ink: false }); aw.position.set(5.0, 2.45, -1.8); aw.rotation.x = 0.12; aw.castShadow = false; scene.add(aw);
  // vasos de planta na varanda
  for (const [x, z] of [[3.6, -1.1], [6.5, -2.4]]) { const v = mesh(new THREE.CylinderGeometry(0.16, 0.12, 0.3, 14), 0xc0583a, { ink: false }); v.position.set(x, 0.33, z); scene.add(v); const p = mesh(sph(0.26, 12, 10), 0x3f9c35, { ink: false }); p.position.set(x, 0.62, z); p.scale.y = 1.2; scene.add(p); }
  // cadeira de balanço do vô
  const chair = new THREE.Group(); chair.position.set(5.4, 0.18, -1.55); scene.add(chair);
  const seat = mesh(rbox(0.7, 0.07, 0.6, 0.02), 0x9b5a2e, { ink: false }); seat.position.y = 0.42; chair.add(seat);
  const back = mesh(rbox(0.7, 0.85, 0.06, 0.02), 0x9b5a2e, { ink: false }); back.position.set(0, 0.86, -0.3); back.rotation.x = -0.18; chair.add(back);
  for (const s of [-1, 1]) {
    const rk = mesh(new THREE.TorusGeometry(0.9, 0.03, 6, 24, 1.3), 0x7a4521, { ink: false }); rk.rotation.y = Math.PI / 2; rk.rotation.z = -Math.PI / 2 - 0.65; rk.position.set(s * 0.31, 0.88, 0); chair.add(rk);
    for (const zz of [-0.24, 0.24]) { const lg = mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.4, 8), 0x7a4521, { ink: false }); lg.position.set(s * 0.31, 0.22, zz); chair.add(lg); }
    const arm = mesh(rbox(0.06, 0.05, 0.6, 0.02), 0x7a4521, { ink: false }); arm.position.set(s * 0.36, 0.66, -0.02); chair.add(arm);
  }
  // postes e fios
  for (const x of [-12, 4, 20, 36, 52, 68, 84]) {
    const p = mesh(new THREE.CylinderGeometry(0.08, 0.11, 6.2, 10), 0x9a9aa2, { ink: false }); p.position.set(x, h(x) + 3.1, 8.2); scene.add(p);
    const arm = mesh(new THREE.BoxGeometry(0.08, 0.08, 1.3), 0x9a9aa2, { ink: false }); arm.position.set(x, h(x) + 5.8, 7.6); scene.add(arm);
    const lamp = mesh(sph(0.17, 12, 8), 0xfff6c8, { ink: false }); lamp.position.set(x, h(x) + 5.65, 7.0); lamp.scale.y = 0.6; scene.add(lamp);
    const cross = mesh(new THREE.BoxGeometry(0.08, 0.08, 1.1), 0x7a5a3a, { ink: false }); cross.position.set(x, h(x) + 6.0, 8.2); scene.add(cross);
  }
  for (const dz of [-0.45, 0.45]) {
    const pts = []; for (let x = -12; x <= 84; x += 1) { const kk = ((x + 12) % 16) / 16; pts.push(V(x, h(x) + 6.05 - Math.sin(Math.PI * kk) * 0.45, 8.2 + dz)); }
    const c = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 400, 0.012, 4), lam({ color: 0x2a2a2e })); scene.add(c);
  }
  // bandeirinhas atravessando a rua
  const flags = [];
  const FC = [0xff4f5a, 0xffd23f, 0x3fa9f5, 0x5fd35a, 0xff8a1f, 0xc38bff, 0xffffff];
  for (const fx of [-6, 3, 9.5, 17, 26, 35, 44, 53]) {
    const n = 18, y0 = h(fx) + 4.3;
    for (let i = 0; i < n; i++) {
      const kk = (i + 0.5) / n, z = -2.2 + kk * 10.4, sag = Math.sin(Math.PI * kk) * 0.75;
      flags.push({ x: fx, y: y0 - sag, z, s: 1, ry: Math.PI / 2, rz: 0, c: FC[(i + fx) % FC.length & 7 % 7] ?? FC[i % 7] });
    }
    const pts = []; for (let i = 0; i <= 20; i++) { const kk = i / 20; pts.push(V(fx, y0 - Math.sin(Math.PI * kk) * 0.75 + 0.01, -2.3 + kk * 10.6)); }
    scene.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.008, 4), lam({ color: 0xf6f0e0 })));
  }
  const tri = new THREE.BufferGeometry(); tri.setAttribute("position", new THREE.Float32BufferAttribute([-0.16, 0, 0, 0.16, 0, 0, 0, -0.36, 0], 3)); tri.computeVertexNormals();
  flags.forEach((f, i) => { f.c = FC[i % FC.length]; });
  instanced(scene, tri, lam({ side: THREE.DoubleSide }), flags, { shadow: true, recv: false });

  // árvores (copas redondas de 2 tons, como nas referências)
  const trunks = [], crowns = [];
  const GREENS = [0x4caf3a, 0x5dbb46, 0x3f9c35, 0x6cc04e, 0x7bc24a, 0x55a83c];
  function addTree(x, z, s) {
    const y = groundY(x, z);
    trunks.push({ x, y: y + 0.9 * s, z, s: V(s, s, s) });
    const c = GREENS[Math.floor(R() * GREENS.length)];
    const nC = 3 + Math.floor(R() * 3);
    crowns.push({ x, y: y + 2.4 * s, z, s: V(1.15 * s, 1.0 * s, 1.15 * s), c });
    for (let i = 0; i < nC; i++) { const a = R() * TAU, rr = 0.55 + R() * 0.35; crowns.push({ x: x + Math.cos(a) * rr * s, y: y + (1.9 + R() * 0.9) * s, z: z + Math.sin(a) * rr * s, s: (0.6 + R() * 0.35) * s, c: new THREE.Color(c).multiplyScalar(0.85 + R() * 0.3).getHex() }); }
  }
  // fileira atrás das casas e no campo
  for (let x = -40; x < 120; x += 3.2 + R() * 3) { addTree(x + R(), -10.5 - R() * 4, 1.0 + R() * 0.6); addTree(x + R() * 2, 18.5 + R() * 4, 1.0 + R() * 0.6); }
  for (let i = 0; i < 520; i++) {
    const x = -120 + R() * 320, z = 4 + (R() < 0.5 ? -1 : 1) * (16 + Math.pow(R(), 0.8) * 150);
    if (inHouse(x, z) || (z > BAND0 - 1 && z < BAND1 + 1)) continue;
    addTree(x, z, 1.1 + R() * 1.1);
  }
  // árvores de calçada
  for (const [x, z] of [[-17, -2.0], [9, -2.05], [17.6, -2.1], [30, 8.0], [43, -2.1], [61, 8.1], [-9, 8.05], [70, -2.05], [78, 8.0]]) addTree(x, z, 0.85);
  instanced(scene, new THREE.CylinderGeometry(0.11, 0.17, 1.8, 8), lam({ color: 0x7a4b2a }), trunks);
  instanced(scene, new THREE.IcosahedronGeometry(1, 3), lam({ color: 0xffffff }), crowns);
  // moitas na frente das casas e ao longo do campo
  const bushes = [];
  for (let x = -30; x < 98; x += 0.9 + R() * 1.6) {
    for (const zb of [-2.95, 10.0]) { if (R() < 0.35) continue; const s = 0.3 + R() * 0.3; bushes.push({ x, y: h(x) + s * 0.5, z: zb + (R() - 0.5) * 0.3, s: V(s * 1.3, s, s), c: GREENS[Math.floor(R() * GREENS.length)] }); }
  }
  for (let i = 0; i < 700; i++) { const x = -60 + R() * 200, z = 4 + (R() < 0.5 ? -1 : 1) * (10 + R() * 60); if (inHouse(x, z) || inStreet(z)) continue; const s = 0.3 + R() * 0.6; bushes.push({ x, y: groundY(x, z) + s * 0.35, z, s: V(s * 1.4, s, s * 1.2), c: GREENS[Math.floor(R() * GREENS.length)] }); }
  instanced(scene, new THREE.IcosahedronGeometry(1, 2), lam({ color: 0xffffff }), bushes);
  // tufos de grama (folhas finas em leque)
  const blades = [];
  for (let b = 0; b < 7; b++) { const g = new THREE.ConeGeometry(0.025, 0.32 + 0.12 * Math.sin(b * 2.3), 3, 1); g.translate(0, 0.16, 0); g.rotateZ((b - 3) * 0.2); g.rotateY(b * 0.9); blades.push(g); }
  const tuftGeo = mergeGeometries(blades);
  const tufts = [];
  for (let i = 0; i < 9000; i++) {
    const x = -30 + R() * 130, z = 4 + (R() < 0.5 ? -1 : 1) * (4.7 + Math.pow(R(), 1.6) * 40);
    if (inStreet(z) || inHouse(x, z)) continue;
    tufts.push({ x, y: groundY(x, z) - 0.02, z, s: 0.6 + R() * 0.9, ry: R() * TAU, c: new THREE.Color(GREENS[Math.floor(R() * GREENS.length)]).multiplyScalar(0.95 + R() * 0.3).getHex() });
  }
  // grama crescendo nas frestas da calçada/meio-fio
  for (let i = 0; i < 500; i++) { const x = -30 + R() * 120, z = R() < 0.5 ? WALK0 - 0.05 - R() * 0.1 : WALK1 + 0.05 + R() * 0.1; tufts.push({ x, y: h(x), z, s: 0.5 + R() * 0.5, ry: R() * TAU, c: GREENS[i % 6] }); }
  instanced(scene, tuftGeo, lam({ color: 0xffffff }), tufts, { shadow: false });
  // flores e pedras
  const flowers = [];
  for (let i = 0; i < 1500; i++) { const x = -30 + R() * 130, z = 4 + (R() < 0.5 ? -1 : 1) * (4.8 + Math.pow(R(), 1.4) * 35); if (inStreet(z) || inHouse(x, z)) continue; flowers.push({ x, y: groundY(x, z) + 0.12 + R() * 0.12, z, s: 0.045 + R() * 0.03, c: [0xffffff, 0xffe14d, 0xff8fb8, 0xffffff, 0xc38bff][i % 5] }); }
  instanced(scene, new THREE.IcosahedronGeometry(1, 1), lam({ color: 0xffffff }), flowers, { shadow: false });
  const rocks = [];
  for (let i = 0; i < 260; i++) { const x = -40 + R() * 160, z = 4 + (R() < 0.5 ? -1 : 1) * (5 + R() * 60); if (inStreet(z) || inHouse(x, z)) continue; const s = 0.12 + Math.pow(R(), 3) * 0.6; rocks.push({ x, y: groundY(x, z) + s * 0.25, z, s: V(s * 1.3, s * 0.8, s), ry: R() * 6, rx: R(), c: new THREE.Color(0xb8b0a2).multiplyScalar(0.85 + R() * 0.25).getHex() }); }
  instanced(scene, new THREE.DodecahedronGeometry(1, 1), lam({ color: 0xffffff }), rocks);

  // varal no fim da ladeira (atravessando a rua)
  const varal = new THREE.Group(); varal.position.set(50.5, h(50.5), 0); scene.add(varal);
  const poles = []; for (const z of [-1.6, 7.6]) { const pg = new THREE.Group(); pg.position.set(0, 0, z); varal.add(pg); const p = mesh(new THREE.CylinderGeometry(0.06, 0.07, 2.3, 10), 0xc98a4b, { ink: false }); p.position.set(0, 1.15, 0); pg.add(p); poles.push(pg); }
  const rope = mesh(new THREE.CylinderGeometry(0.01, 0.01, 9.2, 6), 0xffffff, { ink: false }); rope.rotation.x = Math.PI / 2; rope.position.set(0, 2.15, 3.0); varal.add(rope);
  const clothes = [];
  const cc = [0xff5fa2, 0x3fa9f5, 0xffd23f, 0xffffff, 0x8be04f, 0xff8a1f, 0xc38bff];
  for (let i = 0; i < 7; i++) {
    const z = -0.8 + i * 1.25; const w = 0.55 + (i % 3) * 0.12, hh = 0.6 + (i % 2) * 0.2;
    const c = new THREE.Group(); c.position.set(0, 2.13, z); varal.add(c);
    const sh = new THREE.Shape(); sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.lineTo(w / 2 + 0.12, -0.25); sh.lineTo(w / 2, -0.2); sh.lineTo(w / 2, -hh); sh.lineTo(-w / 2, -hh); sh.lineTo(-w / 2, -0.2); sh.lineTo(-w / 2 - 0.12, -0.25); sh.closePath();
    const sg = new THREE.ShapeGeometry(sh, 4); const sp = sg.attributes.position; for (let j = 0; j < sp.count; j++) sp.setZ(j, 0.03 * Math.sin(sp.getX(j) * 8) * (-sp.getY(j))); sg.computeVertexNormals();
    const m = mesh(sg, new THREE.MeshStandardMaterial({ color: cc[i], roughness: 0.9, side: THREE.DoubleSide }), { ink: false }); m.rotation.y = Math.PI / 2; c.add(m);
    for (const s of [-1, 1]) { const pin = mesh(new THREE.BoxGeometry(0.025, 0.08, 0.03), 0xd9b27a, { ink: false }); pin.position.set(0, 0, s * w * 0.35); c.add(pin); }
    clothes.push({ g: c, z, i });
  }
  return { varal, clothes, chair, rope, poles };
}

// ------------------------------------------------------------------ roteiro de movimento
// trilhas: [t, x, z, yaw (graus, 0 = olhando +Z), pose]; x/z/yaw interpolados com suavização, pose troca com mistura
function track(keys) {
  return (t) => {
    let i = 0; while (i < keys.length - 1 && keys[i + 1][0] <= t) i++;
    const a = keys[i], b = keys[Math.min(i + 1, keys.length - 1)];
    const span = b[0] - a[0], k = span > 0 ? clamp((t - a[0]) / span, 0, 1) : 0;
    const mv = a[5] === "lin" ? k : ease(k);
    let dy = b[3] - a[3]; while (dy > 180) dy -= 360; while (dy < -180) dy += 360;
    const moving = Math.hypot(b[1] - a[1], b[2] - a[2]) > 0.01;
    const ky = moving ? ease(k) : ease((t - (b[0] - 0.3)) / 0.3);
    return { x: lerp(a[1], b[1], mv), z: lerp(a[2], b[2], mv), yaw: (a[3] + dy * ky) * Math.PI / 180, pose: a[4], poseT: t - a[0], moving: Math.hypot(b[1] - a[1], b[2] - a[2]) > 0.01 && t < b[0] };
  };
}

export function criar(canvas, legEl, TL) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xcde6f2, 30, 240);
  const hemi = new THREE.HemisphereLight(0xeaf6ff, 0xb0b48a, 1.9); scene.add(hemi);
  const fill = new THREE.DirectionalLight(0xfff2e6, 0.9); scene.add(fill); scene.add(fill.target);
  const sun = new THREE.DirectionalLight(0xfff0d6, 2.5); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera; sc.left = -11; sc.right = 11; sc.top = 11; sc.bottom = -11; sun.shadow.radius = 3; sc.near = 1; sc.far = 60; sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.02;
  scene.add(sun); scene.add(sun.target);
  const world = buildWorld(scene);

  const cast = {
    bruno: makePerson({ thigh: 0.3, shin: 0.29, legR: 0.058, body: 0.43, bodyW: 0.34, bodyD: 0.22, ua: 0.24, fa: 0.22, armR: 0.043, headR: 0.17, skin: 0xc8743c, shirt: 0xe2342b, pants: 0x2a55c8, shoes: 0xffffff, sole: 0xe2342b, socks: 0xe2342b, hair: "afro" }),
    mae: makePerson({ thigh: 0.42, shin: 0.4, legR: 0.06, body: 0.56, bodyW: 0.37, bodyD: 0.24, ua: 0.3, fa: 0.27, armR: 0.043, headR: 0.148, skin: 0x9a5a34, shirt: 0xff4f9a, pants: 0x2b3f8f, shoes: 0x2a1a14, hair: "bun" }),
    vo: makePerson({ thigh: 0.4, shin: 0.38, legR: 0.066, body: 0.58, bodyW: 0.44, bodyD: 0.31, ua: 0.3, fa: 0.27, armR: 0.048, headR: 0.152, skin: 0xd99b6a, shirt: 0xf1e6cf, pants: 0x9b8a6a, shoes: 0x5a3420, hair: "white", hat: true, longSleeve: true }),
    cida: makePerson({ thigh: 0.38, shin: 0.36, legR: 0.062, body: 0.54, bodyW: 0.44, bodyD: 0.3, ua: 0.28, fa: 0.26, armR: 0.048, headR: 0.15, skin: 0xe0a27a, shirt: 0x8f4fd6, dress: 0x8f4fd6, pants: 0xe0a27a, shoes: 0xff5fa2, hair: "scarf", scarf: 0xffd23f }),
  };
  const goat = makeGoat();
  for (const c of Object.values(cast)) scene.add(c.root);
  scene.add(goat.root);
  const FACE = {
    bruno: { skin: "#c8743c" }, mae: { skin: "#9a5a34", lash: true, lip: "#d0346e" }, vo: { skin: "#d99b6a", mustache: true, noTeeth: true, browColor: "#f0ede6", browW: 18, lid: 0.3 },
    cida: { skin: "#e0a27a", glasses: true, lip: "#c2185b", cheeks: "rgba(255,110,140,0.35)" }, bode: { skin: "#f3efe6", goat: true, irisColor: "#e8b420", noBrow: true },
  };
  const backpack = makeBackpack(); scene.add(backpack);
  const cart = makeCart(); scene.add(cart.g);
  const paper = makePaper(); scene.add(paper);
  const shirtOnHead = (() => { const g = new THREE.Group(); const m = mesh(new THREE.SphereGeometry(0.42, 20, 12, 0, TAU, 0, 1.3), 0xff5fa2, { ink: INK_PROP }); m.scale.set(1, 0.7, 1); g.add(m); const sl = mesh(cap(0.08, 0.35), 0xff5fa2, { ink: INK_PROP }); sl.position.set(0.42, -0.05, 0); sl.rotation.z = 1.2; g.add(sl); return g; })();
  const sockOnVo = (() => { const m = mesh(cap(0.07, 0.3), 0x3fa9f5, { ink: INK_PROP }); m.rotation.z = 1.3; return m; })();

  // ---------------- tempos-chave a partir da timeline
  const F = {}; for (const f of TL.falas) F[f.i] = f;
  const T = (i, e = "t0") => F[i][e];
  const ROLL0 = TL.roll[0], CRASH = T(20) - 0.45;
  const cartX = (t) => { if (t < T(18)) return 12.4; if (t < ROLL0) return lerp(12.4, 15.6, ease((t - T(18)) / (ROLL0 - T(18)))); if (t < CRASH) { const k = (t - ROLL0) / (CRASH - ROLL0); return lerp(15.6, 50.0, k * k * 0.55 + k * 0.45); } return 50.0 + 0.35 * ease((t - CRASH) / 0.25); };
  const CZ = 3.2;

  const trBruno = track([
    [0, 1.2, 2.6, 180, "stand"], [T(1) - 0.2, 1.2, 2.6, 160, "chest"], [T(2) - 0.3, 1.2, 2.6, -110, "up"], [T(4) - 0.1, 1.2, 2.6, -95, "point"],
    [T(6), 1.2, 2.6, -95, "reach"], [T(6) + 1.6, -0.5, 2.55, -95, "reach"], [T(6, "t1") + 0.15, -0.5, 2.55, 85, "run"], [T(7) + 2.4, 4.5, 1.7, 80, "stand", "lin"],
    [T(7) + 2.5, 4.5, 1.7, 165, "point"], [T(9) + 0.1, 4.5, 1.7, 165, "up"], [T(9, "t1") + 0.05, 4.5, 1.7, 80, "run"], [T(10) - 0.1, 9.3, 2.1, 60, "stand", "lin"],
    [T(10) + 0.2, 9.3, 2.1, 50, "stand"], [T(11), 9.3, 2.1, 50, "point"], [T(12), 9.3, 2.1, 40, "stand"], [T(13), 9.3, 2.1, 60, "head"],
    [T(14) - 0.6, 9.3, 2.1, -90, "head"], [T(15), 9.3, 2.1, -60, "up"], [T(16) - 0.2, 9.3, 2.1, 80, "run"], [T(16) + 0.3, 11.8, 2.4, 90, "point", "lin"],
    [T(17), 11.8, 2.4, 60, "stand"], [T(18), 11.4, CZ, 90, "pushrun"],
  ]);
  const trVo = track([[0, 5.4, -1.55, 0, "sit"], [T(16, "t1"), 5.4, -1.55, 0, "sit"]]);
  const trMae = track([[0, -1.8, -3.55, 0, "crossed"], [T(1, "t1") + 0.5, -1.8, -6.5, 0, "crossed"], [T(22) - 0.5, 50.5, 0.9, 160, "crossed"], [T(24) - 0.25, 50.5, 0.9, 160, "paper"], [T(26), 50.5, 0.9, 150, "stern"]]);
  const trCida = track([[0, 12.6, -6.4, 0, "stand"], [T(10) - 0.35, 12.6, -2.2, 0, "head"], [T(10, "t1"), 12.6, -2.2, -20, "stand"], [T(12), 12.6, -2.2, -25, "hips"], [T(13, "t1"), 12.6, -2.2, -60, "hips"],
    [T(16) + 1.0, 54.6, -1.4, -90, "stand"], [T(20) - 0.1, 54.6, -1.4, -100, "head"], [T(21), 54.6, -1.4, -100, "hips"]]);
  const trGoat = track([
    [0, -6.5, 4.5, 90, "walk"], [T(2) - 1.6, -2.6, 2.5, 90, "chew"], [T(5) - 0.1, -2.6, 2.5, 60, "chew"], [T(6, "t1") - 0.2, -2.6, 2.5, 90, "run"], [T(6, "t1") + 2.2, 10.6, 2.6, 100, "chew", "lin"],
    [T(14) - 0.75, 10.6, 2.6, -110, "run"], [T(14) - 0.15, 5.9, -0.45, -150, "chew", "lin"], [T(14) + 0.25, 5.9, -0.45, 90, "run"], [T(15) + 1.4, 17.2, 2.6, -90, "chew", "lin"],
    [ROLL0 + 0.1, 17.2, 2.6, 90, "run"], [CRASH - 0.35, 49.6, 2.6, 90, "run", "lin"], [CRASH - 0.05, 52.6, 4.6, 140, "run"], [CRASH + 0.5, 53.3, 1.0, -150, "chew"],
  ]);

  // ---------------- câmeras
  const headPos = (P) => { const v = new THREE.Vector3(); P.head.getWorldPosition(v); return v; };
  const goatHead = () => { const v = new THREE.Vector3(); goat.head.getWorldPosition(v); return v; };
  const fwdOf = (P) => { const y = P.root.userData.yaw ?? P.root.rotation.y; return V(Math.sin(y), 0, Math.cos(y)); };
  const front = (P, dist, up, side = 0, lookUp = 0) => () => {
    const hp = P.goat ? goatHead() : headPos(P), f = fwdOf(P), s = V(f.z, 0, -f.x);
    const q = P.goat ? 1.0 : 1.12;
    return { pos: hp.clone().addScaledVector(f, dist * q).addScaledVector(s, side * q).add(V(0, up * 0.7, 0)), look: hp.clone().add(V(0, lookUp * 0.7 - (P.goat ? 0 : 0.08), 0)) };
  };
  const B = cast.bruno, M = cast.mae, VO = cast.vo, C = cast.cida, G = { goat: true, root: goat.root };
  const SHOTS = [
    { t: 0, fov: 44, f: (k) => ({ pos: V(lerp(1.0, 0.7, k), 1.05, lerp(4.4, 3.8, k)), look: V(-1.5, 1.95, -3.0) }) },
    { t: T(1) - 0.1, fov: 46, f: front(B, 1.55, -0.1, 0.25), push: 0.25 },
    { t: T(2) - 0.2, fov: 50, f: front(G, 1.15, 0.05, 0.35, -0.05), push: 0.2 },
    { t: T(2) + 1.0, fov: 50, f: front(B, 1.4, -0.35, -0.3, 0.05), push: 0.3 },
    { t: T(3) - 0.15, fov: 52, f: front(VO, 2.4, -0.4, 0.35, -0.05), push: 0.2 },
    { t: T(4) - 0.12, fov: 55, f: () => { const hp = headPos(B), g = goatHead(); return { pos: hp.clone().add(V(1.5, 0.2, 0.75)), look: g.clone().lerp(hp, 0.2) }; } },
    { t: T(5) - 0.1, fov: 56, f: front(G, 1.3, 0.42, -0.45, 0.0), push: 0.3 },
    { t: T(6) - 0.1, fov: 48, f: (k, t) => { const g = goatHead(), b = headPos(B); const look = b.clone().lerp(g, 0.5); look.y = 0.9; if (t > T(6, "t1") - 0.2) look.x = lerp(look.x, g.x, ease((t - T(6, "t1") + 0.2) / 0.8)); return { pos: V(look.x + 0.6, 2.4, 8.6), look }; } },
    { t: T(7) - 0.12, fov: 52, f: front(B, 2.1, -0.15, 0.5) },
    { t: T(8) - 0.12, fov: 52, f: front(VO, 2.3, -0.45, -0.3, -0.05), push: 0.2 },
    { t: T(9) - 0.1, fov: 50, f: front(B, 1.8, -0.1, 0.35) },
    { t: T(10) - 0.35, fov: 52, f: front(C, 1.8, -0.55, 0.2, 0.05), push: 0.25 },
    { t: T(11) - 0.1, fov: 48, f: front(B, 1.45, -0.15, -0.35), push: 0.25 },
    { t: T(12) - 0.1, fov: 54, f: (k) => { const hp = headPos(C); return { pos: hp.clone().add(V(-2.1, -0.6, 2.6)), look: hp.clone().add(V(-0.5, -0.4, 0.5)) }; } },
    { t: T(13) - 0.1, fov: 44, f: front(B, 1.45, -0.05, 0.1), push: 0.25 },
    { t: T(14) - 0.75, fov: 54, f: (k, t) => { const g = goatHead(); return { pos: V(8.6, 1.7, 6.6), look: V(lerp(9.5, 5.8, ease((t - T(14) + 0.75) / 0.6)), 0.9, 0.0) }; } },
    { t: T(14) - 0.05, fov: 50, f: front(VO, 1.45, -0.35, 0.2, 0.05), push: 0.25 },
    { t: T(15) - 0.1, fov: 52, f: (k) => { const hp = headPos(B); return { pos: hp.clone().add(V(-1.9, 0.15, 1.1)), look: hp.clone().add(V(0.6, 0, 0.1)) }; } },
    { t: T(16) - 0.15, fov: 52, f: (k, t) => { const hp = headPos(B); return { pos: V(10.4, 1.4, 6.2), look: V(lerp(hp.x, 12.0, 0.4), 0.7, 2.8) }; } },
    { t: T(17) - 0.12, fov: 50, f: front(VO, 2.1, 0.0, -0.3, -0.1), push: 0.2 },
    { t: T(18) - 0.12, fov: 50, f: (k) => { const x = cartX(T(18) + k * (ROLL0 - T(18))); return { pos: V(x + 0.4, 1.7, CZ + 5.0), look: V(x - 0.3, 0.8, CZ) }; } },
    { t: ROLL0 - 0.05, fov: 60, f: (k, t) => { const x = cartX(t) + 2.8, hp = headPos(B); return { pos: V(x, h(cartX(t)) + 2.1, CZ + 2.3), look: hp.clone().add(V(0.3, -0.25, 0)) }; } },
    { t: T(19) + 1.5, fov: 62, f: (k, t) => { const hp = headPos(B); const g = goatHead(); return { pos: hp.clone().add(V(-1.6, 0.85, -0.5)), look: g.clone().add(V(1, -0.3, 0)) }; } },
    { t: CRASH - 0.15, fov: 54, f: (k) => ({ pos: V(45.8, h(45.8) + 1.9, 8.6), look: V(51.2, -DROP + 1.0, 2.0) }) },
    { t: T(20) - 0.05, fov: 50, f: front(C, 1.5, -0.4, 0.15, 0.05), push: 0.3 },
    { t: T(21) - 0.15, fov: 50, f: front(B, 1.5, -0.45, 0.2, 0.15), push: 0.2 },
    { t: T(22) - 0.25, fov: 64, f: (k) => { const b = headPos(B), m = headPos(M); const mid = b.clone().lerp(m, 0.5); return { pos: V(mid.x + 0.3, mid.y - 0.15, -2.4), look: mid.clone().add(V(0, -0.3, 0)) }; } },
    { t: T(23) - 0.1, fov: 56, f: (k, t) => { const g = goatHead(), m = headPos(M); const base = front(G, 1.8, 0.35, -1.0)(); return { pos: base.pos, look: g.clone().lerp(m, ease((t - T(23) - 0.45) / 0.8) * 0.35) }; } },
    { t: T(24) - 0.2, fov: 48, f: front(M, 2.2, -0.15, 0.3, -0.25), push: 0.15 },
    { t: T(25) - 0.1, fov: 44, f: front(B, 1.45, -0.1, 0.05), push: 0.25 },
    { t: T(26) - 0.1, fov: 52, f: front(M, 2.0, -0.7, 0.3, 0.05), push: 0.2 },
    { t: T(27) - 0.15, fov: 56, f: front(G, 1.7, 0.2, 0.0, 0.02), push: 0.45 },
  ];
  for (const i of [9, 13, 18].filter((i) => F[i].rock)) {
    const [a, b] = F[i].rock;
    SHOTS.push({ t: a - 0.32, fov: 60, rock: true, f: (k, t) => { const c = i === 18 ? (() => { const hp = headPos(B); return { pos: hp.clone().add(V(1.35, -0.5, 1.25)), look: hp.clone().add(V(0, 0.1, 0)) }; })() : front(B, 1.75, -0.75, 0.25, 0.15)(); const z = ease(k); c.pos.lerp(c.look, 0.3 * z); return c; } });
  }
  // depois do trecho cantado, volta para o plano que estava valendo
  SHOTS.sort((p, q) => p.t - q.t);
  for (const i of [9, 13, 18].filter((i) => F[i].rock)) {
    const b = F[i].rock[1] + 0.35; const prev = SHOTS.filter((x) => x.t < F[i].rock[0] - 0.32 && !x.rock).pop();
    if (!SHOTS.some((x) => x.t > F[i].rock[0] && x.t < b + 0.2 && !x.rock)) SHOTS.push({ ...prev, t: b });
  }
  SHOTS.sort((p, q) => p.t - q.t);
  // corte com "chicote": 4 quadros de borrão entre planos
  const cam = new THREE.PerspectiveCamera(50, W / H, 0.05, 600);

  // ---------------- olho de peixe + grão de cor (pós)
  const rt = new THREE.WebGLRenderTarget(W, H, { samples: 4, colorSpace: THREE.SRGBColorSpace, depthTexture: new THREE.DepthTexture(W, H) });
  const post = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: { tex: { value: rt.texture }, dep: { value: rt.depthTexture }, focus: { value: 2 }, near: { value: 0.05 }, far: { value: 600 }, k: { value: 0.14 }, blur: { value: 0 }, dir: { value: new THREE.Vector2(1, 0) }, rock: { value: 0 }, beat: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position,1.0); }`,
    fragmentShader: `uniform sampler2D tex; uniform sampler2D dep; uniform float focus; uniform float near; uniform float far; uniform float k; uniform float blur; uniform vec2 dir; uniform float rock; uniform float beat; varying vec2 vUv;
      vec2 barrel(vec2 uv){ vec2 c = uv - 0.5; c.x *= ${(W / H).toFixed(4)}; float r2 = dot(c,c); c *= 1.0 - k * r2 * 1.2; c.x /= ${(W / H).toFixed(4)}; return c * (1.0 - k*0.18) + 0.5; }
      float lin(vec2 u){ float z = texture2D(dep, u).x * 2.0 - 1.0; return 2.0 * near * far / (far + near - z * (far - near)); }
      float coc(vec2 u){ float d = lin(u); return d > focus ? clamp((d - focus) / d * 1.25, 0.0, 1.0) : clamp((focus - d) / focus * 0.8, 0.0, 1.0); }
      void main(){ vec2 uv = barrel(vUv); vec4 col = vec4(0.0);
        if (blur > 0.0) { for (int i = -6; i <= 6; i++) { col += texture2D(tex, uv + dir * float(i) * blur / 13.0); } col /= 13.0; }
        else {
          float c0 = coc(uv); vec2 rad = vec2(0.0095, 0.0095 * ${(W / H).toFixed(4)}) * c0;
          col = texture2D(tex, uv); float wsum = 1.0;
          for (int i = 0; i < 16; i++) { float a = float(i) * 2.39996; float r = sqrt((float(i) + 0.5) / 16.0);
            vec2 o = vec2(cos(a), sin(a)) * r * rad; float cs = coc(uv + o); float w = cs >= c0 * 0.6 ? 1.0 : 0.2;
            col += texture2D(tex, uv + o) * w; wsum += w; }
          col /= wsum;
        }
        vec2 q = vUv - 0.5; float vig = 1.0 - dot(q,q) * 0.45;
        col.rgb = pow(col.rgb, vec3(0.97)) * vig; col.rgb = mix(vec3(dot(col.rgb, vec3(0.299,0.587,0.114))), col.rgb, 1.12);
        if (rock > 0.0) {
          vec2 p = vUv - vec2(0.5, 0.62); float d = length(p * vec2(1.0, 1.6));
          vec3 stage = mix(vec3(1.25, 0.55, 1.15), vec3(1.2, 0.85, 0.45), vUv.y);
          float beams = pow(max(0.0, sin(atan(vUv.x - 0.5, 1.15 - vUv.y) * 9.0 + beat * 2.0)), 6.0) * smoothstep(0.2, 1.0, vUv.y) * 0.35;
          vec3 r = col.rgb * stage * (1.15 - d * 0.9) + beams * vec3(1.0, 0.8, 0.5) + beat * 0.08;
          col.rgb = mix(col.rgb, r, rock);
        }
        gl_FragColor = vec4(col.rgb, 1.0); }`,
    depthTest: false, depthWrite: false,
  }));
  const postScene = new THREE.Scene(); postScene.add(post); const postCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

  // ---------------- legenda (uma palavra por vez, cor por personagem)
  const COR = { bruno: "#ff8a1f", mae: "#ff5fa2", vo: "#a6f23a", cida: "#c99bff", bode: "#ffffff" };
  let lastLeg = "";
  function legenda(t) {
    let w = null, who = null;
    for (const f of TL.falas) { if (t < f.t0 - 0.02 || t > f.t1 + 0.25) continue; for (const x of f.words) if (t >= x.t0 - 0.03) { w = x; who = f.who; } }
    const txt = w ? w.w.replace(/[.,]$/, "").toUpperCase() : "";
    const key = txt + who;
    if (key !== lastLeg) { legEl.textContent = txt; legEl.style.color = COR[who] || "#fff"; lastLeg = key; }
    const age = w ? t - w.t0 : 1; const s = 1 + 0.22 * Math.exp(-age * 18) * Math.cos(age * 30);
    const rr = rockAt(t);
    if (rr > 0.3 && who === "bruno") { legEl.style.color = "#ffe14d"; legEl.style.webkitTextStroke = "16px #7a0d0d"; legEl.style.transform = `scale(${(s * 1.18).toFixed(3)}) rotate(${(-4 + 3 * Math.sin(t * 31)).toFixed(2)}deg) translate(${(6 * Math.sin(t * 47)).toFixed(1)}px, 0)`; }
    else { legEl.style.webkitTextStroke = "14px #2b160b"; legEl.style.transform = `scale(${s.toFixed(3)}) rotate(-2deg)`; }
  }

  // ---------------- boca (falas)
  function speaking(t, who) {
    for (const f of TL.falas) if (f.who === who && t >= f.t0 && t < f.t1) {
      const fr = Math.floor((t - f.t0) * 30 / 2) * 2; // troca de boca a cada 2 quadros, como no desenho de referência
      return f.mouth[Math.min(fr, f.mouth.length - 1)] ?? 0;
    }
    return -1;
  }
  function updFace(P, who, t, extra = {}) {
    const st = { ...FACE[who], ...extra };
    const o = speaking(t, who);
    const shout = who === "bruno";
    st.mouth = o < 0 ? (extra.mouth ?? 0) : o > (shout ? 0.5 : 0.62) ? 2 : o > 0.2 ? 1 : 0;
    if (shout && o >= 0) { st.wide = true; st.brow = st.brow ?? -0.15; if (st.mouth === 0 && o > 0.08) st.mouth = 1; }
    if (who !== "bruno" && who !== "bode" && st.mouth === 2 && !extra.bigOK) st.bigMouth = 0.75;
    const seed = who.length * 1.7; const bl = (t + seed) % 3.7; st.blink = !st.wide && bl < 0.12;
    const key = JSON.stringify(st);
    if (key !== P.lastFace) { drawFace(P.fg, st); P.ftex.needsUpdate = true; P.lastFace = key; }
  }

  const ROCKS = TL.falas.filter((f) => f.rock).map((f) => [f.rock[0] - 0.32, f.rock[1] + 0.25]);
  const rockAt = (t) => { for (const [a, b] of ROCKS) if (t >= a && t < b) return Math.min(1, (t - a) / 0.12, (b - t) / 0.2); return 0; };
  // ---------------- quadro
  let prevShot = -1;
  function place(P, tr, t) {
    const s = tr(t); P.root.position.set(s.x, h(s.x), s.z); P.root.rotation.set(0, s.yaw, 0); P.root.userData.yaw = s.yaw; return s;
  }
  function quadro(t) {
    // --- Bruno
    let sb = place(B, trBruno, t);
    let ph = t * 11;
    let pv = poseVals(sb.pose, ph, t);
    const prevPose = poseVals(trBruno(Math.max(0, t - sb.poseT - 0.01)).pose, ph, t);
    pv = blendPose(prevPose, pv, ease(sb.poseT / 0.18));
    // Bruno no carrinho
    const cx = cartX(t);
    cart.g.position.set(cx, h(cx), CZ); cart.g.rotation.set(0, Math.PI / 2, 0); cart.g.rotateX(-slopeAng(cx));
    if (t >= CRASH) cart.g.rotation.z = 0.25 * Math.exp(-(t - CRASH) * 4) * Math.sin((t - CRASH) * 25);
    for (const w of cart.wheels) w.rotation.x = cx * 3;
    if (t >= T(18)) B.root.userData.yaw = Math.PI / 2;
    if (t >= T(18) && t < ROLL0 - 0.25) { B.root.position.set(cx - 1.25, h(cx - 1.25), CZ); B.root.rotation.y = Math.PI / 2; pv = poseVals("pushrun", t * 9, t); }
    else if (t >= ROLL0 - 0.25 && t < CRASH) { // pula no carrinho e desce ajoelhado
      const j = ease((t - ROLL0 + 0.25) / 0.25);
      const p = V(-0.62, 0.1 + 0.4 * Math.sin(Math.PI * j) * (j < 1 ? 1 : 0), 0).applyEuler(cart.g.rotation);
      B.root.position.set(cx - lerp(1.25, 0.62, j), h(cx) + p.y + (0.39 - B.hipY) * j, CZ); B.root.rotation.set(0, Math.PI / 2, 0); B.root.rotateX(-slopeAng(cx) * j);
      pv = blendPose(poseVals("pushrun", t * 9, t), { ...POSES.kneel, ...(t > T(19) ? { aLz: 2.2, aRz: -2.2, aLx: -0.4, aRx: -0.4 } : {}) }, j);
    } else if (t >= CRASH && t < T(21) - 0.1) { // voa do carrinho
      const k = clamp((t - CRASH) / 0.65, 0, 1); const x = lerp(cx - 0.4, 51.9, ease(k));
      B.root.position.set(x, h(x) + Math.sin(Math.PI * k) * 1.3, lerp(CZ, 0.9, k)); B.root.rotation.set(-TAU * ease(k), Math.PI / 2 - 0.4 * k, 0, "YXZ");
      pv = k < 1 ? POSES.up : poseVals("head", 0, t);
    } else if (t >= T(21) - 0.1) {
      B.root.position.set(51.9, h(51.9), 0.9); B.root.userData.yaw = (t < T(22) - 0.3 ? 175 : t < T(25) ? -150 : 180) * Math.PI / 180; B.root.rotation.set(0, B.root.userData.yaw, 0);
      pv = t < T(22) - 0.3 ? POSES.grab : t < T(25) ? POSES.shrug : poseVals("head", 0, t);
    } else { B.root.rotation.x = 0; B.root.rotation.z = 0; }
    const rk = rockAt(t);
    if (rk > 0) pv = blendPose(pv, poseVals("rock", 0, t), rk);
    applyPose(B, pv);
    if (sb.pose === "run" && t < T(18)) B.hips.position.y = B.hipY + Math.abs(Math.sin(ph)) * 0.05; else B.hips.position.y = B.hipY;
    // cabeça acompanha a fala (balanço ao gritar)
    const ob = speaking(t, "bruno");
    B.neck.rotation.x = ob > 0 ? -0.12 - 0.08 * ob : 0; B.neck.rotation.z = ob > 0 ? 0.06 * Math.sin(t * 7) : 0;
    if (rk > 0) { B.neck.rotation.x = lerp(B.neck.rotation.x, -0.25 + 0.3 * Math.abs(Math.sin(t * 9)), rk); B.neck.rotation.z = 0.12 * Math.sin(t * 4.5) * rk; }
    updFace(B, "bruno", t, rk > 0.5 ? { wide: false, lid: 0.35, brow: 0.35 } : t >= CRASH && t < T(21) ? { wide: true, mouth: 2 } : t > T(13) - 0.1 && t < T(14) + 0.5 ? { wide: true, brow: -0.3 } : {});
    // roupa na cabeça depois da batida
    if (t >= CRASH + 0.3) { if (shirtOnHead.parent !== B.head) { B.head.add(shirtOnHead); shirtOnHead.position.set(0.0, B.o.headR * 0.75, -0.02); shirtOnHead.rotation.set(-0.25, 0, 0.3); shirtOnHead.scale.setScalar(0.48); } }
    else if (shirtOnHead.parent) shirtOnHead.parent.remove(shirtOnHead);

    // --- Vô
    if (t < T(17) - 0.15) {
      place(VO, trVo, t); VO.root.position.y = 0.18 + 0.45 + 0.1 - VO.hipY; VO.root.position.z = -1.5; VO.root.rotation.x = 0.07 * Math.sin(t * 2.2);
      world.chair.rotation.x = 0.07 * Math.sin(t * 2.2);
      applyPose(VO, poseVals(t > T(14) - 0.1 && t < T(15) ? "head" : "sit", 0, t));
    } else {
      VO.root.rotation.set(0, Math.PI / 2, 0); VO.root.userData.yaw = Math.PI / 2; VO.root.position.set(cx + 0.15, h(cx) + 0.31 - VO.hipY, CZ); VO.root.rotateX(-slopeAng(cx));
      if (t >= CRASH) VO.root.rotation.z = 0.35 * Math.exp(-(t - CRASH) * 3) * Math.sin((t - CRASH) * 18);
      applyPose(VO, { ...POSES.cart, ...(t > T(17) && t < CRASH ? { aLz: 2.3, aRz: -2.3, aLx: -0.3, aRx: -0.3 } : {}) });
      world.chair.rotation.x = 0;
    }
    VO.neck.rotation.x = 0;
    updFace(VO, "vo", t, t > T(14) - 0.6 && t < T(15) + 0.4 ? { wide: true, lid: 0, brow: -0.2 } : t > T(17) - 0.2 && t < CRASH ? { wide: true, lid: 0 } : t >= CRASH ? { eyes: "x", lid: 0 } : {});
    if (VO.hat) VO.hat.visible = t < T(14) - 0.2;
    if (t >= CRASH + 0.3) { if (sockOnVo.parent !== VO.head) { VO.head.add(sockOnVo); sockOnVo.position.set(0.05, VO.o.headR * 1.05, 0); sockOnVo.scale.setScalar(0.5); } } else if (sockOnVo.parent) sockOnVo.parent.remove(sockOnVo);

    // --- Mãe
    const sm = place(M, trMae, t);
    const mWin = t < T(1, "t1") + 0.5; if (mWin) { M.root.position.y = 0.0; }
    applyPose(M, blendPose(poseVals(trMae(Math.max(0, t - sm.poseT - 0.01)).pose, 0, t), poseVals(sm.pose, 0, t), ease(sm.poseT / 0.2)));
    M.root.visible = mWin || t > T(22) - 0.5;
    updFace(M, "mae", t, { lid: speaking(t, "mae") >= 0 ? 0.28 : 0.15, brow: 0.22, smile: t > T(24) ? -0.4 : 0.05 });

    // --- Dona Cida
    const sc2 = place(C, trCida, t); C.root.visible = t > T(10) - 0.6 && t < T(22) - 0.4;
    applyPose(C, blendPose(poseVals(trCida(Math.max(0, t - sc2.poseT - 0.01)).pose, 0, t), poseVals(sc2.pose, 0, t), ease(sc2.poseT / 0.2)));
    updFace(C, "cida", t, t > T(20) - 0.3 && t < T(21) ? { wide: true, bigOK: true } : { brow: -0.1 });

    // --- Bode
    const sg = trGoat(t); goat.root.position.set(sg.x, h(sg.x), sg.z); goat.root.rotation.set(0, sg.yaw, 0); goat.root.userData.yaw = sg.yaw; goat.root.rotateX(-slopeAng(sg.x) * (Math.cos(sg.yaw) < 0 ? -1 : 1) * Math.abs(Math.sin(sg.yaw)));
    const gal = sg.pose === "run" && sg.moving, gp = t * 16;
    goat.legs.forEach((l, i) => { l.rotation.x = gal ? 0.75 * Math.sin(gp + (i < 2 ? 0 : 1.6) + (i % 2) * 0.4) : sg.pose === "walk" ? 0.35 * Math.sin(t * 8 + i * 1.6) : 0; });
    goat.body.position.y = 0.62 + (gal ? Math.abs(Math.sin(gp)) * 0.12 : 0);
    goat.body.rotation.x = gal ? 0.1 * Math.sin(gp) : 0;
    const chewing = sg.pose === "chew";
    goat.head.rotation.x = chewing ? 0.25 + 0.08 * Math.sin(t * 14) : 0.05;
    goat.head.rotation.z = chewing ? 0.06 * Math.sin(t * 7) : 0;
    const bleat = speaking(t, "bode");
    if (bleat >= 0) { goat.head.rotation.x = -0.35; goat.head.rotation.z = 0.15 * Math.sin(t * 34); }
    updFace(goat, "bode", t, { mouth: chewing ? (Math.sin(t * 14) > 0 ? 1 : 0) : 0, wide: bleat >= 0, lookX: 0.2 });

    // --- mochila: chão -> boca do bode -> mão do Bruno
    const tGrab = T(2) - 0.3, tBack = T(21) - 0.05;
    if (t < tGrab) { if (backpack.parent !== scene) scene.add(backpack); backpack.position.set(-2.0, 0.17, 2.5); backpack.rotation.set(0, 0.4, 0); backpack.scale.setScalar(0.7); }
    else if (t < tBack) { if (backpack.parent !== goat.mouthSock) goat.mouthSock.add(backpack); backpack.position.set(0.24, -0.3, -0.1); backpack.rotation.set(0.2, 0.3, 0.5 + 0.12 * Math.sin(t * 9)); backpack.scale.setScalar(0.6); }
    else { if (backpack.parent !== B.arms.R.hand) B.arms.R.hand.add(backpack); backpack.position.set(0, -0.14, 0.05); backpack.rotation.set(0, 0, Math.PI); backpack.scale.setScalar(0.5 + 0.1 * Math.exp(-(t - tBack) * 6)); }
    // chapéu do vô na boca do bode
    if (t >= T(14) - 0.2) {
      if (!goat.hatCopy) { goat.hatCopy = VO.hat.clone(true); goat.mouthSock.add(goat.hatCopy); goat.hatCopy.position.set(0.18, 0.02, -0.02); goat.hatCopy.rotation.set(0.6, 0.2, 1.1); }
      goat.hatCopy.visible = t < CRASH;
    } else if (goat.hatCopy) goat.hatCopy.visible = false;
    // folha do arroto
    const tp0 = T(23) + 0.15, tp1 = T(24) - 0.15;
    if (t < tp0) paper.visible = false;
    else if (t < tp1) {
      paper.visible = true; if (paper.parent !== scene) scene.add(paper);
      const g = goatHead(), mh = new THREE.Vector3(); M.arms.R.hand.getWorldPosition(mh);
      const k = ease((t - tp0) / (tp1 - tp0)); const p = g.clone().lerp(mh, k); p.y += Math.sin(Math.PI * k) * 0.9 + 0.1 * Math.sin(t * 13);
      paper.position.copy(p); paper.rotation.set(t * 7, t * 5, t * 3); paper.scale.setScalar(0.6);
    } else { paper.visible = true; if (paper.parent !== M.arms.R.hand) M.arms.R.hand.add(paper); paper.position.set(0.03, -0.1, 0.08); paper.rotation.set(-Math.PI / 2, Math.PI, 0.3); paper.scale.setScalar(0.62); }

    // --- varal: roupa voando na batida
    world.rope.visible = t < CRASH; world.poles.forEach((p, i) => { p.rotation.x = t < CRASH ? 0 : (i ? 1 : -1) * Math.min(1.5, (t - CRASH) * 5); });
    for (const c of world.clothes) {
      if (t < CRASH) { c.g.position.set(0, 2.03, c.z); c.g.rotation.set(0.08 * Math.sin(t * 2 + c.i), 0, 0); }
      else { const k = t - CRASH, r = hash(c.i + 3); const vx = 2.5 + r * 3, vy = 3 + r * 2.5; const y = 2.03 + vy * k - 4.9 * k * k; c.g.position.set(vx * k * (r > 0.5 ? 1 : -0.4), Math.max(0.05, y), c.z + (r - 0.5) * 2 * k); c.g.rotation.set(k * (3 + r * 5), k * 4 * r, k * 2); }
    }

    // --- câmera
    let si = 0; while (si < SHOTS.length - 1 && SHOTS[si + 1].t <= t) si++;
    const S = SHOTS[si], S1 = SHOTS[si + 1];
    const dur = (S1 ? S1.t : TL.dur) - S.t, k = clamp((t - S.t) / dur, 0, 1);
    const c = S.f(k, t);
    if (S.push) c.pos.lerp(c.look, S.push * ease(k));
    const sh = 0.018 + 0.03 * rockAt(t), ft = t * (1.3 + 3 * rockAt(t));
    c.pos.add(V(noise1(ft) * sh, noise1(ft + 17) * sh, noise1(ft + 33) * sh));
    c.look.add(V(noise1(ft * 0.9 + 5) * sh * 1.6, noise1(ft * 0.9 + 9) * sh * 1.6, 0));
    cam.position.copy(c.pos); cam.fov = S.fov; cam.updateProjectionMatrix(); cam.lookAt(c.look);
    cam.rotateZ(noise1(ft * 0.7 + 50) * 0.012);
    // chicote nos primeiros quadros de cada plano
    const since = t - S.t; const u = post.material.uniforms;
    u.blur.value = since < 0.1 ? 0.035 * (1 - since / 0.1) : 0; u.dir.value.set(1, 0.15);
    u.rock.value = rk; u.beat.value = rk > 0 ? Math.exp(-((t * 2.2) % 1) * 5) : 0;
    // sol e sombra acompanham o olhar
    const tgt = c.look.clone(); const cd = cam.position.clone().sub(tgt).setY(0).normalize(); const sd = V(cd.z, 0, -cd.x);
    sun.target.position.copy(tgt); sun.position.copy(tgt).addScaledVector(cd, 6).addScaledVector(sd, 4).add(V(0, 10, 0)); sun.target.updateMatrixWorld();
    fill.position.copy(cam.position).add(V(0, 1.5, 0)); fill.target.position.copy(tgt); fill.target.updateMatrixWorld();
    post.material.uniforms.focus.value = cam.position.distanceTo(c.look);

    legenda(t);
    scene.updateMatrixWorld(true);
    renderer.setRenderTarget(rt); renderer.render(scene, cam);
    renderer.setRenderTarget(null); renderer.render(postScene, postCam);
  }
  return { quadro };
}
