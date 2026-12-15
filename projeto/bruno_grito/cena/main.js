// "O bode comeu minha lição" — bonecos 3D de brinquedo com rosto 2D desenhado, cel shading em 3 tons, contorno preto,
// lente grande-angular com leve olho de peixe, câmera na mão, legenda palavra por palavra com cor por personagem.
import * as THREE from "three";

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

// ------------------------------------------------------------------ materiais
const grad = (() => { const d = new Uint8Array([150, 150, 150, 255, 210, 210, 210, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 3, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const matCache = new Map();
function toon(color, extra = {}) {
  const k = color + JSON.stringify(extra);
  if (!matCache.has(k)) matCache.set(k, new THREE.MeshToonMaterial({ color, gradientMap: grad, ...extra }));
  return matCache.get(k);
}
const inkMat = (thick) => new THREE.ShaderMaterial({
  uniforms: { thick: { value: thick } },
  vertexShader: `uniform float thick; void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vec3 n = normalize(normalMatrix * normal); mv.xyz += n * thick * (1.0 + 0.012 * -mv.z); gl_Position = projectionMatrix * mv; }`,
  fragmentShader: `void main(){ gl_FragColor = vec4(0.07,0.045,0.035,1.0); }`,
  side: THREE.BackSide,
});
const INK_CHAR = inkMat(0.014), INK_PROP = inkMat(0.012), INK_WORLD = inkMat(0.03);
let NO_SHADOW = false;
function mesh(geo, color, { ink = INK_CHAR, shadow = true, recv = true, extra } = {}) {
  if (NO_SHADOW) shadow = false;
  const m = new THREE.Mesh(geo, typeof color === "number" || typeof color === "string" ? toon(color, extra) : color);
  m.castShadow = shadow; m.receiveShadow = recv;
  if (ink) { const o = new THREE.Mesh(geo, ink); o.castShadow = false; o.receiveShadow = false; m.add(o); }
  return m;
}
const cap = (r, len) => new THREE.CapsuleGeometry(r, len, 6, 14);
const sph = (r, w = 22, hh = 16) => new THREE.SphereGeometry(r, w, hh);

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

function makePerson(o) {
  const root = new THREE.Group();
  const hips = new THREE.Group(); hips.position.y = o.leg + 0.08; root.add(hips);
  const torso = new THREE.Group(); hips.add(torso);
  // tronco
  if (o.dress) {
    const d = mesh(new THREE.CylinderGeometry(o.bodyR * 0.85, o.bodyR * 1.55, o.body + 0.25, 20), o.dress); d.position.y = (o.body + 0.25) / 2 - 0.22; torso.add(d);
    const top = mesh(cap(o.bodyR * 0.9, o.body * 0.35), o.shirt); top.position.y = o.body * 0.75; torso.add(top);
  } else {
    const t = mesh(cap(o.bodyR, o.body - o.bodyR * 2 + 0.1), o.shirt); t.position.y = o.body / 2; t.scale.z = 0.8; torso.add(t);
    const belt = mesh(new THREE.CylinderGeometry(o.bodyR * 0.98, o.bodyR * 0.98, 0.14, 20), o.pants); belt.position.y = 0.02; belt.scale.z = 0.8; torso.add(belt);
    if (o.number) { /* camiseta lisa */ }
  }
  // cabeça
  const neck = new THREE.Group(); neck.position.y = o.body + 0.02; torso.add(neck);
  const headR = o.headR;
  const head = mesh(sph(headR, 32, 24), o.skin); head.scale.set(o.headSX || 0.92, 1.1, 0.9); head.position.y = headR * 1.05; neck.add(head);
  const fc = faceCanvas(), fg = fc.getContext("2d"); const ftex = new THREE.CanvasTexture(fc); ftex.colorSpace = THREE.SRGBColorSpace; ftex.anisotropy = 4;
  const faceGeo = new THREE.SphereGeometry(headR * 1.006, 48, 32, Math.PI / 2 - 0.95, 1.9, 0.62, 1.42);
  const face = new THREE.Mesh(faceGeo, new THREE.MeshBasicMaterial({ map: ftex, transparent: true, depthWrite: false }));
  face.renderOrder = 2; head.add(face);
  const nose = mesh(sph(headR * 0.13), o.skin); nose.position.set(0, headR * 0.08, headR * 0.99); nose.scale.set(1, 0.9, 0.8); head.add(nose);
  // cabelo
  if (o.hair === "afro") {
    for (let k = 0; k < 26; k++) {
      const a = (k / 26) * TAU * 2.1, el = 0.25 + 0.65 * ((k * 0.618) % 1);
      const r = headR * (1.0 + 0.06 * Math.sin(k));
      const p = V(Math.cos(a) * Math.cos(el) * r, Math.sin(el) * r + headR * 0.15, Math.sin(a) * Math.cos(el) * r);
      if (p.z > headR * 0.55 && p.y < headR * 0.75) continue;
      const b = mesh(sph(headR * 0.36, 14, 10), 0x1b1412, { ink: INK_PROP }); b.position.copy(p); b.position.z -= headR * 0.12; head.add(b);
    }
  } else if (o.hair === "bun") {
    const cap1 = mesh(new THREE.SphereGeometry(headR * 1.04, 28, 16, 0, TAU, 0, 1.25), 0x1b1412); cap1.position.z = -headR * 0.06; cap1.rotation.x = -0.35; head.add(cap1);
    const bun = mesh(sph(headR * 0.42), 0x1b1412); bun.position.set(0, headR * 1.05, -headR * 0.45); head.add(bun);
  } else if (o.hair === "scarf") {
    const sc = mesh(new THREE.SphereGeometry(headR * 1.07, 28, 16, 0, TAU, 0, 1.35), o.scarf); sc.rotation.x = -0.4; sc.position.z = -headR * 0.05; head.add(sc);
    const knot = mesh(sph(headR * 0.22), o.scarf); knot.position.set(0, headR * 0.55, -headR * 1.05); head.add(knot);
  } else if (o.hair === "white") {
    for (const s of [-1, 1]) { const w = mesh(sph(headR * 0.3), 0xf2f0ea); w.position.set(s * headR * 0.82, -headR * 0.05, -headR * 0.2); w.scale.set(0.6, 1, 1); head.add(w); }
  }
  let hat = null;
  if (o.hat) {
    hat = new THREE.Group();
    const brim = mesh(new THREE.CylinderGeometry(headR * 1.45, headR * 1.45, 0.035, 28), 0xe8c872, { ink: INK_PROP }); hat.add(brim);
    const crown = mesh(new THREE.CylinderGeometry(headR * 0.85, headR * 0.95, headR * 0.6, 24), 0xe8c872, { ink: INK_PROP }); crown.position.y = headR * 0.3; hat.add(crown);
    const band = mesh(new THREE.CylinderGeometry(headR * 0.955, headR * 0.96, headR * 0.16, 24), 0x8b2a1e, { ink: false }); band.position.y = headR * 0.1; hat.add(band);
    hat.position.set(0, headR * 0.98, -headR * 0.12); hat.rotation.x = -0.22; head.add(hat);
  }
  // braços
  const arms = {};
  for (const [s, k] of [[1, "L"], [-1, "R"]]) {
    const sh = new THREE.Group(); sh.position.set(s * (o.bodyR + 0.06), o.body - 0.1, 0); torso.add(sh);
    const up = mesh(cap(o.armR, o.arm * 0.5), o.sleeve || o.shirt); up.position.y = -o.arm * 0.27; sh.add(up);
    const el = new THREE.Group(); el.position.y = -o.arm * 0.54; sh.add(el);
    const lo = mesh(cap(o.armR * 0.92, o.arm * 0.45), o.skin); lo.position.y = -o.arm * 0.24; el.add(lo);
    const hand = mesh(sph(o.armR * 1.45, 16, 12), o.skin); hand.position.y = -o.arm * 0.52; hand.scale.set(1, 1.1, 0.75); el.add(hand);
    const thumb = mesh(sph(o.armR * 0.6, 10, 8), o.skin); thumb.position.set(-s * o.armR * 1.2, 0.02, o.armR * 0.6); hand.add(thumb);
    arms[k] = { sh, el, hand };
  }
  // pernas
  const legs = {};
  for (const [s, k] of [[1, "L"], [-1, "R"]]) {
    const hp = new THREE.Group(); hp.position.set(s * o.bodyR * 0.45, 0, 0); hips.add(hp);
    const th = mesh(cap(o.legR, o.leg * 0.45), o.pants); th.position.y = -o.leg * 0.25; hp.add(th);
    const kn = new THREE.Group(); kn.position.y = -o.leg * 0.5; hp.add(kn);
    const sn = mesh(cap(o.legR * 0.92, o.leg * 0.42), o.socks ? o.socks : o.pants); sn.position.y = -o.leg * 0.24; kn.add(sn);
    const ft = mesh(new THREE.CapsuleGeometry(o.legR * 1.05, o.legR * 1.6, 4, 10), o.shoes); ft.rotation.x = Math.PI / 2; ft.position.set(0, -o.leg * 0.5 + 0.02, o.legR * 0.9); kn.add(ft);
    legs[k] = { hp, kn };
  }
  return { root, hips, torso, neck, head, face, fg, ftex, arms, legs, hat, o, lastFace: "" };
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

// ------------------------------------------------------------------ mundo
function house(scene, x, z, w, d, hh, wall, roof, opts = {}) {
  const y = opts.y ?? h(x);
  const g = new THREE.Group(); g.position.set(x, y, z); if (opts.ry) g.rotation.y = opts.ry; scene.add(g);
  const base = mesh(new THREE.BoxGeometry(w, 2.0, d), wall, { ink: INK_WORLD }); base.position.y = -1.0 + 0.001; g.add(base); // fundação no declive
  if (opts.window) {
    // parede com buraco para a janela da mãe
    const [wx, wy, ww, wh] = opts.window;
    const parts = [[-w / 2, wx - ww / 2, 0, hh], [wx + ww / 2, w / 2, 0, hh], [wx - ww / 2, wx + ww / 2, 0, wy - wh / 2], [wx - ww / 2, wx + ww / 2, wy + wh / 2, hh]];
    for (const [x0, x1, y0, y1] of parts) { const m = mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, 0.25), wall, { ink: INK_WORLD }); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, d / 2 - 0.125); g.add(m); }
    const room = 1.2, bd = d - 0.25 - room;
    const back = mesh(new THREE.BoxGeometry(w, hh, bd), wall, { ink: INK_WORLD }); back.position.set(0, hh / 2, -d / 2 + bd / 2); g.add(back);
    const inside = mesh(new THREE.BoxGeometry(w - 0.1, hh - 0.05, 0.05), 0x7a4a36, { ink: false, shadow: false }); inside.position.set(0, hh / 2, -d / 2 + bd + 0.03); g.add(inside);
    const ceil = mesh(new THREE.BoxGeometry(w, 0.1, room), wall, { ink: false, shadow: false }); ceil.position.set(0, hh - 0.05, d / 2 - 0.25 - room / 2); g.add(ceil);
    for (const sx of [-1, 1]) { const sw = mesh(new THREE.BoxGeometry(0.1, hh, room), wall, { ink: false, shadow: false }); sw.position.set(sx * (w / 2 - 0.05), hh / 2, d / 2 - 0.25 - room / 2); g.add(sw); }
    // moldura e floreira
    const fr = 0x2f7fd9;
    for (const [sx, sy, sw, sh] of [[wx, wy + wh / 2 + 0.06, ww + 0.3, 0.12], [wx, wy - wh / 2 - 0.06, ww + 0.3, 0.12], [wx - ww / 2 - 0.06, wy, 0.12, wh], [wx + ww / 2 + 0.06, wy, 0.12, wh]]) {
      const m = mesh(new THREE.BoxGeometry(sw, sh, 0.12), fr, { ink: INK_PROP }); m.position.set(sx, sy, d / 2 + 0.03); g.add(m);
    }
    for (const s of [-1, 1]) { const sh = mesh(new THREE.BoxGeometry(ww * 0.5, wh + 0.1, 0.06), fr, { ink: INK_PROP }); sh.position.set(wx + s * (ww * 0.78), wy, d / 2 + 0.05); g.add(sh); }
  } else {
    const b = mesh(new THREE.BoxGeometry(w, hh, d), wall, { ink: INK_WORLD }); b.position.y = hh / 2; g.add(b);
    const nWin = Math.max(1, Math.floor(w / 2.2));
    for (let k = 0; k < nWin; k++) {
      const wx = -w / 2 + (k + 0.5) * (w / nWin);
      const win = mesh(new THREE.BoxGeometry(0.75, 0.9, 0.06), 0x3b4f6b, { ink: INK_PROP }); win.position.set(wx, hh * 0.58, d / 2 + 0.02); g.add(win);
      const fr = mesh(new THREE.BoxGeometry(0.95, 0.12, 0.1), 0xffffff, { ink: INK_PROP }); fr.position.set(wx, hh * 0.58 - 0.5, d / 2 + 0.04); g.add(fr);
    }
  }
  if (opts.door !== false) { const dr = mesh(new THREE.BoxGeometry(0.85, 1.75, 0.08), opts.doorColor || 0x8a4b2a, { ink: INK_PROP }); dr.position.set(opts.door ?? w * 0.3, 0.875, d / 2 + 0.03); g.add(dr); }
  // telhado de duas águas
  const shape = new THREE.Shape(); shape.moveTo(-w / 2 - 0.3, 0); shape.lineTo(w / 2 + 0.3, 0); shape.lineTo(0, opts.roofH || 1.1); shape.closePath();
  const rg = new THREE.ExtrudeGeometry(shape, { depth: d + 0.5, bevelEnabled: false });
  const r = mesh(rg, roof, { ink: INK_WORLD }); r.position.set(0, hh, -d / 2 - 0.25); g.add(r);
  return g;
}
function tree(scene, x, z, s = 1, c = 0x4fb33b) {
  const g = new THREE.Group(); g.position.set(x, h(x), z); g.scale.setScalar(s); scene.add(g);
  const tr = mesh(new THREE.CylinderGeometry(0.12, 0.18, 1.6, 10), 0x7a4b2a, { ink: INK_WORLD }); tr.position.y = 0.8; g.add(tr);
  for (const [px, py, pz, r] of [[0, 2.0, 0, 0.9], [0.55, 1.75, 0.1, 0.62], [-0.5, 1.8, -0.1, 0.66], [0.1, 2.5, 0.05, 0.62]]) { const f = mesh(sph(r, 18, 12), c, { ink: INK_WORLD }); f.position.set(px, py, pz); g.add(f); }
  return g;
}
function buildWorld(scene) {
  // céu
  const sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false,
    vertexShader: `varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
    fragmentShader: `varying vec3 vp; void main(){ float k = clamp(vp.y*1.6+0.1,0.0,1.0); vec3 c = mix(vec3(0.74,0.9,1.0), vec3(0.2,0.52,0.95), k); gl_FragColor = vec4(c,1.0); }` }));
  sky.renderOrder = -1; scene.add(sky);
  // nuvens
  for (const [x, y, z, s] of [[-30, 28, -90, 6], [20, 34, -110, 8], [70, 26, -80, 5], [110, 22, 40, 7], [-60, 30, 60, 6], [40, 25, 90, 6]]) {
    const g = new THREE.Group(); g.position.set(x, y, z); g.scale.setScalar(s); scene.add(g);
    for (const [a, b, c, r] of [[0, 0, 0, 1], [1.1, -0.2, 0, 0.75], [-1.1, -0.25, 0.1, 0.7], [0.4, 0.5, 0, 0.7]]) { const m = new THREE.Mesh(sph(r, 16, 10), new THREE.MeshBasicMaterial({ color: 0xffffff })); m.position.set(a, b, c); g.add(m); }
  }
  // chão em ladeira: rua, calçadas, grama
  const geo = new THREE.PlaneGeometry(260, 160, 260, 40); geo.rotateX(-Math.PI / 2);
  const pos = geo.attributes.position, col = [];
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i) + 40, z = pos.getZ(i);
    pos.setY(i, h(x) - (Math.abs(z) > 14 ? (Math.abs(z) - 14) * 0.02 : 0));
    let c = new THREE.Color(0x67c247);
    if (z > -0.9 && z < 7.0) c = new THREE.Color(0xb9b0a3);          // rua
    if ((z > -2.6 && z <= -0.9) || (z >= 7.0 && z < 8.6)) c = new THREE.Color(0xe6dccb); // calçadas
    col.push(c.r, c.g, c.b);
  }
  geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
  const ground = new THREE.Mesh(geo, new THREE.MeshToonMaterial({ vertexColors: true, gradientMap: grad })); ground.receiveShadow = true; ground.position.x = 40; scene.add(ground);
  // meio-fio e faixas da rua (linhas brancas desenhadas)
  for (let x = -30; x < 90; x += 2.4) {
    const m = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.03, 0.14), toon(0xf6f2e8)); m.position.set(x, h(x) + 0.02, 3.05); m.rotation.z = slopeAng(x); m.receiveShadow = true; scene.add(m);
  }
  // casas do lado de cá (fundo, z<0)
  const colors = [[0xffd23f, 0xd8572a], [0xff8fb8, 0xb23a48], [0x7fd6ff, 0x2f5f9f], [0xb8f27a, 0x9b4a2a], [0xffb35a, 0x8f3b2a], [0xc9a6ff, 0x6b3fa0], [0xff6f61, 0x7a2f2a], [0x8be0c5, 0x2f6f5f]];
  // casa do Bruno (amarela, com janela da mãe) e varanda
  NO_SHADOW = true; house(scene, -1.2, -4.6, 6.2, 3.6, 3.3, 0xffd23f, 0xd8572a, { window: [-0.6, 1.85, 1.3, 1.1], door: 1.8, doorColor: 0x2f7fd9 }); NO_SHADOW = false;
  // casa da Dona Cida (rosa) com muro e portão
  house(scene, 12.6, -4.8, 6.0, 3.6, 3.2, 0xff8fb8, 0xb23a48, { door: -1.6, doorColor: 0x6b3fa0 });
  for (const [x0, x1] of [[9.6, 11.9], [13.3, 15.6]]) { const m = mesh(new THREE.BoxGeometry(x1 - x0, 0.95, 0.2), 0xffb0cf, { ink: INK_WORLD }); m.position.set((x0 + x1) / 2, 0.47, -2.7); scene.add(m); }
  const gate = mesh(new THREE.BoxGeometry(1.35, 0.9, 0.08), 0x6b3fa0, { ink: INK_PROP }); gate.position.set(12.6, 0.45, -2.7); scene.add(gate);
  let k = 0;
  for (const x of [-14, -8, 5.2, 20, 26.5, 33, 39.5, 46, 52.5, 59, 66]) { const [wc, rc] = colors[k++ % colors.length]; house(scene, x, -4.8 - (k % 2) * 0.4, 5.6, 3.6, 2.9 + (k % 3) * 0.35, wc, rc); }
  k = 3;
  for (const x of [-12, -5.5, 1, 7.5, 14, 20.5, 27, 33.5, 40, 46.5, 53, 59.5, 66]) { const [wc, rc] = colors[k++ % colors.length]; house(scene, x, 12.4 + (k % 2) * 0.5, 5.6, 3.6, 2.9 + (k % 3) * 0.4, wc, rc, { ry: Math.PI }); }
  // varanda do vô (piso + colunas + telhadinho) em frente à casa amarela
  const vy = 0; const deck = mesh(new THREE.BoxGeometry(3.4, 0.18, 2.0), 0xc98a4b, { ink: INK_WORLD }); deck.position.set(5.0, vy + 0.09, -1.8); scene.add(deck);
  for (const s of [-1, 1]) { const p = mesh(new THREE.CylinderGeometry(0.08, 0.08, 2.4, 10), 0xffffff, { ink: INK_PROP }); p.position.set(5.0 + s * 1.5, 1.2, -0.95); scene.add(p); }
  const aw = mesh(new THREE.BoxGeometry(3.7, 0.1, 2.2), 0xd8572a, { ink: INK_WORLD }); aw.position.set(5.0, 2.45, -1.8); aw.rotation.x = 0.12; aw.castShadow = false; scene.add(aw);
  // árvores, postes, morros
  for (const [x, z, s] of [[-17, -1.8, 1.1], [9, -2.0, 0.8], [17.5, -2.2, 1.0], [30, 9.2, 1.1], [43, -2.3, 0.9], [57, 9.4, 1.0], [-9, 9.0, 1.2], [70, -2.0, 1.2]]) tree(scene, x, z, s);
  for (const x of [-6, 10.5, 24, 38, 52]) {
    const p = mesh(new THREE.CylinderGeometry(0.09, 0.12, 5.2, 10), 0x8f8f96, { ink: INK_PROP }); p.position.set(x, h(x) + 2.6, 8.0); scene.add(p);
    const arm = mesh(new THREE.BoxGeometry(0.1, 0.1, 1.2), 0x8f8f96, { ink: INK_PROP }); arm.position.set(x, h(x) + 5.0, 7.5); scene.add(arm);
    const lamp = mesh(sph(0.18), 0xfff3b0, { ink: INK_PROP }); lamp.position.set(x, h(x) + 4.85, 7.0); scene.add(lamp);
  }
  for (const [x, z, r, c] of [[-40, -70, 30, 0x5cb84a], [10, -85, 38, 0x4faa45], [70, -75, 32, 0x63c04f], [130, -60, 40, 0x5cb84a], [110, 70, 35, 0x4faa45], [-50, 80, 34, 0x63c04f]]) {
    const m = new THREE.Mesh(sph(r, 32, 16), toon(c)); m.position.set(x, -r * 0.55 - 6, z); m.scale.y = 0.6; scene.add(m);
  }
  // cadeira de balanço do vô
  const chair = new THREE.Group(); chair.position.set(5.4, 0.18, -1.55); scene.add(chair);
  const seat = mesh(new THREE.BoxGeometry(0.75, 0.08, 0.65), 0x9b5a2e, { ink: INK_PROP }); seat.position.y = 0.48; chair.add(seat);
  const back = mesh(new THREE.BoxGeometry(0.75, 0.9, 0.08), 0x9b5a2e, { ink: INK_PROP }); back.position.set(0, 0.95, -0.32); back.rotation.x = -0.18; chair.add(back);
  for (const s of [-1, 1]) {
    const rk = mesh(new THREE.TorusGeometry(0.9, 0.035, 6, 24, 1.3), 0x7a4521, { ink: INK_PROP }); rk.rotation.y = Math.PI / 2; rk.rotation.z = -Math.PI / 2 - 0.65; rk.position.set(s * 0.33, 0.9, 0); chair.add(rk);
    for (const zz of [-0.25, 0.25]) { const lg = mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.45, 8), 0x7a4521, { ink: false }); lg.position.set(s * 0.33, 0.25, zz); chair.add(lg); }
  }
  // varal no fim da ladeira (atravessando a rua)
  const varal = new THREE.Group(); varal.position.set(50.5, h(50.5), 0); scene.add(varal);
  const poles = []; for (const z of [-1.6, 7.6]) { const pg = new THREE.Group(); pg.position.set(0, 0, z); varal.add(pg); const p = mesh(new THREE.CylinderGeometry(0.07, 0.07, 2.2, 8), 0xc98a4b, { ink: INK_PROP }); p.position.set(0, 1.1, 0); pg.add(p); poles.push(pg); }
  const rope = mesh(new THREE.CylinderGeometry(0.012, 0.012, 9.2, 6), 0xffffff, { ink: false }); rope.rotation.x = Math.PI / 2; rope.position.set(0, 2.05, 3.0); varal.add(rope);
  const clothes = [];
  const cc = [0xff5fa2, 0x3fa9f5, 0xffd23f, 0xffffff, 0x8be04f, 0xff8a1f, 0xc38bff];
  for (let i = 0; i < 7; i++) {
    const z = -0.8 + i * 1.25; const w = 0.55 + (i % 3) * 0.12, hh = 0.6 + (i % 2) * 0.2;
    const c = new THREE.Group(); c.position.set(0, 2.03, z); varal.add(c);
    const sh = new THREE.Shape(); sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.lineTo(w / 2 + 0.12, -0.25); sh.lineTo(w / 2, -0.2); sh.lineTo(w / 2, -hh); sh.lineTo(-w / 2, -hh); sh.lineTo(-w / 2, -0.2); sh.lineTo(-w / 2 - 0.12, -0.25); sh.closePath();
    const m = mesh(new THREE.ShapeGeometry(sh), new THREE.MeshToonMaterial({ color: cc[i], gradientMap: grad, side: THREE.DoubleSide }), { ink: false }); m.rotation.y = Math.PI / 2; c.add(m);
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
  scene.fog = new THREE.Fog(0xcfe9ff, 60, 170);
  const hemi = new THREE.HemisphereLight(0xdff1ff, 0x8a9a5a, 1.35); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff1d6, 2.6); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
  const sc = sun.shadow.camera; sc.left = -9; sc.right = 9; sc.top = 9; sc.bottom = -9; sc.near = 1; sc.far = 60; sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.02;
  scene.add(sun); scene.add(sun.target);
  const world = buildWorld(scene);

  const cast = {
    bruno: makePerson({ leg: 0.62, legR: 0.075, body: 0.62, bodyR: 0.2, arm: 0.6, armR: 0.065, headR: 0.36, skin: 0xd27a3e, shirt: 0xe2342b, pants: 0x2a55c8, shoes: 0xffffff, hair: "afro" }),
    mae: makePerson({ leg: 0.82, legR: 0.08, body: 0.72, bodyR: 0.22, arm: 0.7, armR: 0.068, headR: 0.34, skin: 0xa8623a, shirt: 0xff4f9a, pants: 0x2b3f8f, shoes: 0x2a1a14, hair: "bun" }),
    vo: makePerson({ leg: 0.78, legR: 0.085, body: 0.74, bodyR: 0.25, arm: 0.7, armR: 0.072, headR: 0.36, skin: 0xd99b6a, shirt: 0xf1e6cf, pants: 0xc9b48e, shoes: 0x5a3420, hair: "white", hat: true }),
    cida: makePerson({ leg: 0.72, legR: 0.08, body: 0.72, bodyR: 0.24, arm: 0.68, armR: 0.07, headR: 0.35, skin: 0xe0a27a, shirt: 0x8f4fd6, dress: 0x8f4fd6, pants: 0xe0a27a, shoes: 0xff5fa2, hair: "scarf", scarf: 0xffd23f }),
  };
  const goat = makeGoat();
  for (const c of Object.values(cast)) scene.add(c.root);
  scene.add(goat.root);
  const FACE = {
    bruno: { skin: "#d27a3e" }, mae: { skin: "#a8623a", lash: true, lip: "#d0346e" }, vo: { skin: "#d99b6a", mustache: true, noTeeth: true, browColor: "#f0ede6", browW: 18, lid: 0.3 },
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
    [0, 1.2, 2.6, 180, "stand"], [2.5, 1.2, 2.6, 160, "chest"], [6.35, 1.2, 2.6, -110, "up"], [T(4) - 0.1, 1.2, 2.6, -95, "point"],
    [T(6), 1.2, 2.6, -95, "reach"], [T(6) + 1.6, -0.5, 2.55, -95, "reach"], [T(6, "t1") + 0.15, -0.5, 2.55, 85, "run"], [T(7) + 2.4, 4.5, 1.7, 80, "stand", "lin"],
    [T(7) + 2.5, 4.5, 1.7, 165, "point"], [T(9) + 0.1, 4.5, 1.7, 165, "up"], [F[9].rock[1] + 0.05, 4.5, 1.7, 80, "run"], [T(10) - 0.1, 9.3, 2.1, 60, "stand", "lin"],
    [T(10) + 0.2, 9.3, 2.1, 50, "stand"], [T(11), 9.3, 2.1, 50, "point"], [T(12), 9.3, 2.1, 40, "stand"], [T(13), 9.3, 2.1, 60, "head"],
    [T(14) - 0.6, 9.3, 2.1, -90, "head"], [T(15), 9.3, 2.1, -60, "up"], [T(16) - 0.2, 9.3, 2.1, 80, "run"], [T(16) + 0.3, 11.8, 2.4, 90, "point", "lin"],
    [T(17), 11.8, 2.4, 60, "stand"], [T(18), 11.4, CZ, 90, "pushrun"],
  ]);
  const trVo = track([[0, 5.4, -1.55, 0, "sit"], [T(16, "t1"), 5.4, -1.55, 0, "sit"]]);
  const trMae = track([[0, -1.8, -3.55, 0, "crossed"], [T(1, "t1") + 0.5, -1.8, -6.5, 0, "crossed"], [T(22) - 0.5, 50.5, 0.9, 160, "crossed"], [T(24) - 0.25, 50.5, 0.9, 160, "paper"], [T(26), 50.5, 0.9, 150, "stern"]]);
  const trCida = track([[0, 12.6, -6.4, 0, "stand"], [T(10) - 0.35, 12.6, -2.2, 0, "head"], [T(10, "t1"), 12.6, -2.2, -20, "stand"], [T(12), 12.6, -2.2, -25, "hips"], [T(13, "t1"), 12.6, -2.2, -60, "hips"],
    [T(16) + 1.0, 54.6, -1.4, -90, "stand"], [T(20) - 0.1, 54.6, -1.4, -100, "head"], [T(21), 54.6, -1.4, -100, "hips"]]);
  const trGoat = track([
    [0, -6.5, 4.5, 90, "walk"], [4.6, -2.6, 2.5, 90, "chew"], [T(5) - 0.1, -2.6, 2.5, 60, "chew"], [T(6, "t1") - 0.2, -2.6, 2.5, 90, "run"], [T(6, "t1") + 2.2, 10.6, 2.6, 100, "chew", "lin"],
    [T(14) - 0.75, 10.6, 2.6, -110, "run"], [T(14) - 0.15, 5.9, -0.45, -150, "chew", "lin"], [T(14) + 0.25, 5.9, -0.45, 90, "run"], [T(15) + 1.4, 17.2, 2.6, -90, "chew", "lin"],
    [ROLL0 + 0.1, 17.2, 2.6, 90, "run"], [CRASH - 0.35, 49.6, 2.6, 90, "run", "lin"], [CRASH - 0.05, 52.6, 4.6, 140, "run"], [CRASH + 0.5, 53.3, 1.0, -150, "chew"],
  ]);

  // ---------------- câmeras
  const headPos = (P) => { const v = new THREE.Vector3(); P.head.getWorldPosition(v); return v; };
  const goatHead = () => { const v = new THREE.Vector3(); goat.head.getWorldPosition(v); return v; };
  const fwdOf = (P) => { const y = P.root.userData.yaw ?? P.root.rotation.y; return V(Math.sin(y), 0, Math.cos(y)); };
  const front = (P, dist, up, side = 0, lookUp = 0) => () => {
    const hp = P.goat ? goatHead() : headPos(P), f = fwdOf(P), s = V(f.z, 0, -f.x);
    return { pos: hp.clone().addScaledVector(f, dist).addScaledVector(s, side).add(V(0, up, 0)), look: hp.clone().add(V(0, lookUp, 0)) };
  };
  const B = cast.bruno, M = cast.mae, VO = cast.vo, C = cast.cida, G = { goat: true, root: goat.root };
  const SHOTS = [
    { t: 0, fov: 44, f: (k) => ({ pos: V(lerp(1.0, 0.7, k), 1.05, lerp(4.4, 3.8, k)), look: V(-1.5, 1.95, -3.0) }) },
    { t: 2.55, fov: 46, f: front(B, 1.55, -0.1, 0.25), push: 0.25 },
    { t: 6.45, fov: 50, f: front(G, 1.15, 0.05, 0.35, -0.05), push: 0.2 },
    { t: 7.55, fov: 50, f: front(B, 1.4, -0.35, -0.3, 0.05), push: 0.3 },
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
  for (const i of [9, 13, 18]) {
    const [a, b] = F[i].rock;
    SHOTS.push({ t: a - 0.32, fov: 60, rock: true, f: (k, t) => { const c = i === 18 ? (() => { const hp = headPos(B); return { pos: hp.clone().add(V(1.35, -0.5, 1.25)), look: hp.clone().add(V(0, 0.1, 0)) }; })() : front(B, 1.75, -0.75, 0.25, 0.15)(); const z = ease(k); c.pos.lerp(c.look, 0.3 * z); return c; } });
  }
  // depois do trecho cantado, volta para o plano que estava valendo
  SHOTS.sort((p, q) => p.t - q.t);
  for (const i of [9, 13, 18]) {
    const b = F[i].rock[1] + 0.35; const prev = SHOTS.filter((x) => x.t < F[i].rock[0] - 0.32 && !x.rock).pop();
    if (!SHOTS.some((x) => x.t > F[i].rock[0] && x.t < b + 0.2 && !x.rock)) SHOTS.push({ ...prev, t: b });
  }
  SHOTS.sort((p, q) => p.t - q.t);
  // corte com "chicote": 4 quadros de borrão entre planos
  const cam = new THREE.PerspectiveCamera(50, W / H, 0.05, 600);

  // ---------------- olho de peixe + grão de cor (pós)
  const rt = new THREE.WebGLRenderTarget(W, H, { samples: 4, colorSpace: THREE.SRGBColorSpace });
  const post = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({
    uniforms: { tex: { value: rt.texture }, k: { value: 0.14 }, blur: { value: 0 }, dir: { value: new THREE.Vector2(1, 0) }, rock: { value: 0 }, beat: { value: 0 } },
    vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position,1.0); }`,
    fragmentShader: `uniform sampler2D tex; uniform float k; uniform float blur; uniform vec2 dir; uniform float rock; uniform float beat; varying vec2 vUv;
      vec2 barrel(vec2 uv){ vec2 c = uv - 0.5; c.x *= ${(W / H).toFixed(4)}; float r2 = dot(c,c); c *= 1.0 - k * r2 * 1.2; c.x /= ${(W / H).toFixed(4)}; return c * (1.0 - k*0.18) + 0.5; }
      void main(){ vec2 uv = barrel(vUv); vec4 col = vec4(0.0);
        for (int i = -6; i <= 6; i++) { col += texture2D(tex, uv + dir * float(i) * blur / 13.0); }
        col /= 13.0;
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
      B.root.position.set(cx - lerp(1.25, 0.62, j), h(cx) + p.y + 0.12 * j, CZ); B.root.rotation.set(0, Math.PI / 2, 0); B.root.rotateX(-slopeAng(cx) * j);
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
    if (sb.pose === "run" && t < T(18)) B.hips.position.y = B.o.leg + 0.08 + Math.abs(Math.sin(ph)) * 0.06; else B.hips.position.y = B.o.leg + 0.08;
    // cabeça acompanha a fala (balanço ao gritar)
    const ob = speaking(t, "bruno");
    B.neck.rotation.x = ob > 0 ? -0.12 - 0.08 * ob : 0; B.neck.rotation.z = ob > 0 ? 0.06 * Math.sin(t * 7) : 0;
    if (rk > 0) { B.neck.rotation.x = lerp(B.neck.rotation.x, -0.25 + 0.3 * Math.abs(Math.sin(t * 9)), rk); B.neck.rotation.z = 0.12 * Math.sin(t * 4.5) * rk; }
    updFace(B, "bruno", t, rk > 0.5 ? { wide: false, lid: 0.35, brow: 0.35 } : t >= CRASH && t < T(21) ? { wide: true, mouth: 2 } : t > T(13) - 0.1 && t < T(14) + 0.5 ? { wide: true, brow: -0.3 } : {});
    // roupa na cabeça depois da batida
    if (t >= CRASH + 0.3) { if (shirtOnHead.parent !== B.head) { B.head.add(shirtOnHead); shirtOnHead.position.set(0.02, 0.4, -0.04); shirtOnHead.rotation.set(-0.25, 0, 0.3); shirtOnHead.scale.setScalar(1.25); } }
    else if (shirtOnHead.parent) shirtOnHead.parent.remove(shirtOnHead);

    // --- Vô
    if (t < T(17) - 0.15) {
      place(VO, trVo, t); VO.root.position.y = 0.2; VO.root.position.z = -1.45; VO.root.rotation.x = 0.07 * Math.sin(t * 2.2);
      world.chair.rotation.x = 0.07 * Math.sin(t * 2.2);
      applyPose(VO, poseVals(t > T(14) - 0.1 && t < T(15) ? "head" : "sit", 0, t));
    } else {
      VO.root.rotation.set(0, Math.PI / 2, 0); VO.root.userData.yaw = Math.PI / 2; VO.root.position.set(cx + 0.15, h(cx) + 0.04, CZ); VO.root.rotateX(-slopeAng(cx));
      if (t >= CRASH) VO.root.rotation.z = 0.35 * Math.exp(-(t - CRASH) * 3) * Math.sin((t - CRASH) * 18);
      applyPose(VO, { ...POSES.cart, ...(t > T(17) && t < CRASH ? { aLz: 2.3, aRz: -2.3, aLx: -0.3, aRx: -0.3 } : {}) });
      world.chair.rotation.x = 0;
    }
    VO.neck.rotation.x = 0;
    updFace(VO, "vo", t, t > T(14) - 0.6 && t < T(15) + 0.4 ? { wide: true, lid: 0, brow: -0.2 } : t > T(17) - 0.2 && t < CRASH ? { wide: true, lid: 0 } : t >= CRASH ? { eyes: "x", lid: 0 } : {});
    if (VO.hat) VO.hat.visible = t < T(14) - 0.2;
    if (t >= CRASH + 0.3) { if (sockOnVo.parent !== VO.head) { VO.head.add(sockOnVo); sockOnVo.position.set(0.1, 0.42, 0); } } else if (sockOnVo.parent) sockOnVo.parent.remove(sockOnVo);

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
    const tGrab = 6.35, tBack = T(21) - 0.05;
    if (t < tGrab) { if (backpack.parent !== scene) scene.add(backpack); backpack.position.set(-2.0, 0.24, 2.5); backpack.rotation.set(0, 0.4, 0); backpack.scale.setScalar(1); }
    else if (t < tBack) { if (backpack.parent !== goat.mouthSock) goat.mouthSock.add(backpack); backpack.position.set(0.24, -0.3, -0.1); backpack.rotation.set(0.2, 0.3, 0.5 + 0.12 * Math.sin(t * 9)); backpack.scale.setScalar(0.72); }
    else { if (backpack.parent !== B.arms.R.hand) B.arms.R.hand.add(backpack); backpack.position.set(0, -0.18, 0.05); backpack.rotation.set(0, 0, Math.PI); backpack.scale.setScalar(0.85 + 0.15 * Math.exp(-(t - tBack) * 6)); }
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
      paper.position.copy(p); paper.rotation.set(t * 7, t * 5, t * 3); paper.scale.setScalar(1);
    } else { paper.visible = true; if (paper.parent !== M.arms.R.hand) M.arms.R.hand.add(paper); paper.position.set(0.05, -0.15, 0.12); paper.rotation.set(-Math.PI / 2, Math.PI, 0.3); paper.scale.setScalar(1.15); }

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

    legenda(t);
    scene.updateMatrixWorld(true);
    renderer.setRenderTarget(rt); renderer.render(scene, cam);
    renderer.setRenderTarget(null); renderer.render(postScene, postCam);
  }
  return { quadro };
}
