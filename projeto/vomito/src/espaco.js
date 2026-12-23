// Cenários NOVOS do refazer do vômito:
//  criaEspaco(): só a TERRA (grande, Atlântico virado pra câmera) no espaço dreamcore — sem Lua, sem estação.
//                Jato de vômito contínuo com respingos, mancha orgânica, nuvens indo do Atlântico pro Brasil.
//  criaRecife(): recife de coral COLORIDO embaixo d'água (leques, galhos, cérebros, tubos, anêmonas, peixes, raios de luz),
//                gosma verde que chia em bolhas e some (op.gosma/op.chia) e desbotamento pelo CO2 (op.desbota).
import * as THREE from "three";
import { tex, noise, rng } from "../../ps1b/src/motor.js";
import { criaTerra } from "../../equipe/cenario/atlantico.js";

const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const PI = Math.PI;
const lamb = (cor, o = {}) => new THREE.MeshLambertMaterial({ color: cor, flatShading: true, ...o });
const pix = (t) => { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; };
export const LL = (lon, lat) => { const p = (lon + 180) * PI / 180, l = lat * PI / 180; return V3(-Math.cos(p) * Math.cos(l), Math.sin(l), Math.sin(p) * Math.cos(l)); };
const VOMT = pix(tex(16, 16, (c) => { noise(c, 16, 16, [140, 190, 40], 40, 9901, 2); const R = rng(9902); for (let i = 0; i < 14; i++) { c.fillStyle = R() < 0.5 ? "#e0c830" : "#a8d830"; c.fillRect(R() * 16 | 0, R() * 16 | 0, 2, 2); } }));
export const VOM = new THREE.MeshLambertMaterial({ map: VOMT, emissive: 0x2a4008, flatShading: true });

function brilho(cor, op, add = true) {
  const t = tex(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 1, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,0.9)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
  return new THREE.SpriteMaterial({ map: t, color: cor, transparent: true, opacity: op, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, fog: false });
}

// ======================= ESPAÇO: só a Terra =======================
export function criaEspaco() {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x06030f);
  { const R = rng(7101); const n = 1600, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const v = V3(R() - 0.5, R() - 0.5, R() - 0.5).normalize().multiplyScalar(300); p.set([v.x, v.y, v.z], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); cena.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 1.5, sizeAttenuation: false, fog: false }))); }
  { const R = rng(7102); for (let i = 0; i < 8; i++) { const s = new THREE.Sprite(brilho([0x6a3a9a, 0x1f6a6a, 0x3a2a7a, 0x8a3a8a][i % 4], 0.35)); s.position.copy(V3(R() - 0.5, (R() - 0.4) * 0.8, -0.6 - R() * 0.4).normalize().multiplyScalar(220)); s.scale.setScalar(90 + R() * 80); cena.add(s); } }
  const terra = criaTerra(1); cena.add(terra);
  terra.quaternion.setFromUnitVectors(terra.userData.dirAtl, V3(0, 0.22, 1).normalize());   // Atlântico de frente pra câmera
  terra.userData.terra.material.map.magFilter = THREE.LinearFilter;
  // luz: sol da frente-esquerda (Atlântico iluminado), contraluz roxo atrás (recorte do Kevin)
  cena.add(new THREE.HemisphereLight(0xc8c0ff, 0x101830, 0.7));
  const sol = new THREE.DirectionalLight(0xfff2dc, 2.6); sol.position.set(-4, 3, 6); cena.add(sol);
  const contra = new THREE.DirectionalLight(0xb080ff, 1.6); contra.position.set(3, 4, -6); cena.add(contra);
  const verde = new THREE.PointLight(0xa0e040, 0, 3, 1.5); cena.add(verde);
  // JATO contínuo (blocos fluindo numa curva) + respingos no impacto
  const B = Array.from({ length: 70 }, () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), VOM); cena.add(m); return m; });
  const GOT = Array.from({ length: 16 }, () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), VOM); cena.add(m); return m; });
  // NUVENS que saem do Atlântico e vão pro Brasil (op.nuvens)
  const nuvM = lamb(0xffffff, { emissive: 0x505060, transparent: true, opacity: 0.95 });
  const NUV = Array.from({ length: 34 }, (_, i) => { const g = new THREE.Group(); terra.add(g); const R = rng(7200 + i);
    for (let k = 0; k < 3; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.035 + R() * 0.03, 0), nuvM); b.position.set((k - 1) * 0.04, R() * 0.015, R() * 0.02); b.scale.y = 0.6; g.add(b); }
    return { g, lat0: -4 + R() * 10, lon0: -22 - R() * 8, lat1: -8 - R() * 14, lon1: -48 - R() * 12, f: R() }; });
  return { cena, terra, B, GOT, NUV, verde, sol };
}
// op: { jato 0..1 (quanto do jato existe), de (boca), mancha 0..1, nuvens 0..1, grossura }
export function quadroEspaco(C, t, op = {}) {
  const U = C.terra.userData; U.nuv.rotation.y = t * 0.02; U.setMancha(op.mancha ?? 0);
  const k = op.jato ?? 0, ate = U.pontoAtl(), de = op.de || ate.clone().add(V3(0, 1, 0));
  const nA = ate.clone().normalize();
  const ctrl = de.clone().lerp(ate, 0.35).add(nA.clone().multiplyScalar(0.35)).add(V3(0, 0.12, 0.15));
  const curva = new THREE.QuadraticBezierCurve3(de, ctrl, ate.clone().add(nA.clone().multiplyScalar(0.01)));
  const N = C.B.length, gr = op.grossura ?? 0.07;
  C.B.forEach((m, i) => { const f = ((i / N) + t * 1.6) % 1; if (k <= 0 || f > k) { m.visible = false; return; } m.visible = true;
    const p = curva.getPoint(f); const w = gr * (0.75 + Math.sin(i * 7.1) * 0.25) * (1 - 0.3 * f);
    m.position.copy(p).add(V3(Math.sin(i * 3 + t * 9), Math.cos(i * 5 + t * 7), Math.sin(i * 2 + t * 11)).multiplyScalar(w * 0.35)); m.scale.setScalar(w); m.rotation.set(t * 3 + i, i, t * 2); });
  const tg = V3(0, 1, 0).cross(nA).normalize(), bt = nA.clone().cross(tg);
  C.GOT.forEach((m, i) => { const u = ((t * 1.3 + i / C.GOT.length) % 1); m.visible = k >= 1; if (!m.visible) return; const a = i * 2.4;
    const dir = tg.clone().multiplyScalar(Math.cos(a)).add(bt.clone().multiplyScalar(Math.sin(a)));
    m.position.copy(ate).addScaledVector(dir, u * 0.22).addScaledVector(nA, Math.sin(u * PI) * 0.12); m.scale.setScalar(0.022 * (1 - u)); });
  C.verde.intensity = k * 2; C.verde.position.copy(de);
  const nv = op.nuvens ?? 0;
  C.NUV.forEach((n, i) => { n.g.visible = nv > 0; if (!nv) return; const u = (t * 0.12 + n.f) % 1; const lat = n.lat0 + (n.lat1 - n.lat0) * u, lon = n.lon0 + (n.lon1 - n.lon0) * u;
    n.g.position.copy(LL(lon, lat).multiplyScalar(1.045)); n.g.lookAt(LL(lon, lat).multiplyScalar(3)); n.g.scale.setScalar(Math.sin(u * PI) * nv * 1.3); });
}

// ======================= RECIFE DE CORAL colorido =======================
function leque(cor, seed) {   // gorgônia: galhos em leque desenhados numa textura recortada
  const t = tex(64, 64, (g) => { g.clearRect(0, 0, 64, 64); const R = rng(seed); g.strokeStyle = "#fff"; g.lineCap = "round";
    const galho = (x, y, a, l, w) => { if (l < 3) return; const x2 = x + Math.cos(a) * l, y2 = y - Math.sin(a) * l; g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(x2, y2); g.stroke();
      galho(x2, y2, a + 0.35 + R() * 0.2, l * 0.72, w * 0.75); galho(x2, y2, a - 0.35 - R() * 0.2, l * 0.72, w * 0.75); };
    galho(32, 64, PI / 2, 18, 4); });
  const m = new THREE.MeshLambertMaterial({ map: t, color: cor, transparent: true, alphaTest: 0.4, side: THREE.DoubleSide });
  return new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.4), m);
}
function galhos(pai, cor, seed, esc = 1) {   // coral-galho (cilindros ramificando)
  const R = rng(seed); const m = lamb(cor); const g = new THREE.Group(); pai.add(g);
  const ramo = (p, dir, l, r, n) => { if (n === 0) return; const c = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.7, r, l, 5), m); const fim = p.clone().addScaledVector(dir, l);
    c.position.copy(p).lerp(fim, 0.5); c.quaternion.setFromUnitVectors(V3(0, 1, 0), dir); g.add(c);
    const bola = new THREE.Mesh(new THREE.IcosahedronGeometry(r * 0.9, 0), m); bola.position.copy(fim); g.add(bola);
    for (let k = 0; k < 2 + (R() < 0.4 ? 1 : 0); k++) { const d2 = dir.clone().add(V3(R() - 0.5, 0.3, R() - 0.5).multiplyScalar(1.3)).normalize(); ramo(fim, d2, l * 0.75, r * 0.72, n - 1); } };
  ramo(V3(0, 0, 0), V3(0, 1, 0), 0.4 * esc, 0.07 * esc, 4); return { g, m };
}
export function criaRecife() {
  const cena = new THREE.Scene(); const AGUA = 0x1f7fae; cena.background = new THREE.Color(AGUA); cena.fog = new THREE.Fog(AGUA, 3, 24);
  cena.add(new THREE.HemisphereLight(0xc8f4ff, 0x8a7a50, 1.15));
  const sol = new THREE.DirectionalLight(0xfff8e0, 1.6); sol.position.set(2, 10, 3); cena.add(sol);
  // fundo de areia ondulado
  const geo = new THREE.PlaneGeometry(60, 60, 40, 40); geo.rotateX(-PI / 2); { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, Math.sin(p.getX(i) * 0.6) * 0.12 + Math.cos(p.getZ(i) * 0.4) * 0.18 - Math.max(0, -p.getZ(i) - 6) * 0.05); geo.computeVertexNormals(); }
  const areia = pix(tex(32, 32, (c) => noise(c, 32, 32, [226, 206, 150], 22, 7301, 2))); areia.wrapS = areia.wrapT = THREE.RepeatWrapping; areia.repeat.set(14, 14);
  cena.add(new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: areia })));
  // raios de luz
  const RAIOS = []; for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.25, 1.1, 12, 6, 1, true), new THREE.MeshBasicMaterial({ color: 0xcff8ff, transparent: true, opacity: 0.07, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, fog: false }));
    c.position.set(-5 + i * 2.2, 6, -2 - (i % 3) * 2); c.rotation.z = 0.25; cena.add(c); RAIOS.push(c); }
  const CORES = [0xff5a8a, 0xff9a2a, 0xffd23a, 0x9a4aff, 0x3ad0c0, 0xff4a4a, 0x5ae05a, 0xff70d0];
  const MATS = []; const R = rng(7401);
  const reg = (m) => { MATS.push({ m, base: m.color.clone() }); return m; };
  const lugar = (i, n, raio) => { const a = (i / n) * PI * 2 + R() * 0.5, d = raio * (0.35 + R() * 0.65); return [Math.cos(a) * d, Math.sin(a) * d - 1.0]; };
  for (let i = 0; i < 14; i++) { const [x, z] = lugar(i, 14, 6); const l = leque(CORES[i % CORES.length], 7500 + i); l.position.set(x, 0.62, z); l.rotation.y = R() * PI; l.scale.setScalar(0.8 + R() * 0.7); l.position.y = 0.6 * l.scale.x; cena.add(l); reg(l.material); }
  for (let i = 0; i < 16; i++) { const [x, z] = lugar(i, 16, 5.5); const { g, m } = galhos(cena, CORES[(i + 3) % CORES.length], 7600 + i, 0.8 + R() * 0.6); g.position.set(x, 0, z); g.rotation.y = R() * PI; reg(m); }
  for (let i = 0; i < 10; i++) { const [x, z] = lugar(i, 10, 5); const m = reg(lamb([0x8ad040, 0xe0b040, 0xd06a3a][i % 3])); const b = new THREE.Mesh(new THREE.IcosahedronGeometry(0.35 + R() * 0.3, 1), m); b.scale.y = 0.6; b.position.set(x, 0.12, z); cena.add(b); }
  for (let i = 0; i < 8; i++) { const [x, z] = lugar(i, 8, 4.5); const m = reg(lamb(CORES[(i + 5) % CORES.length])); const g = new THREE.Group(); g.position.set(x, 0, z); cena.add(g);
    for (let k = 0; k < 5; k++) { const h = 0.3 + R() * 0.5; const c = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.08, h, 6, 1, true), m); m.side = THREE.DoubleSide; c.position.set((R() - 0.5) * 0.35, h / 2, (R() - 0.5) * 0.35); g.add(c); } }
  const ANEM = []; for (let i = 0; i < 8; i++) { const [x, z] = lugar(i, 8, 4); const m = reg(lamb([0xff80c0, 0xffb060][i % 2])); const g = new THREE.Group(); g.position.set(x, 0.05, z); cena.add(g);
    for (let k = 0; k < 9; k++) { const c = new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.3, 4), m); c.position.y = 0.15; const a = k / 9 * PI * 2; c.rotation.set(Math.cos(a) * 0.5, 0, Math.sin(a) * 0.5); g.add(c); } ANEM.push(g); }
  // peixes coloridos
  const PEIXES = []; for (let i = 0; i < 34; i++) { const cor = [0xffd23a, 0x2a8aff, 0xff7a1a, 0xff4ab0, 0x3ae0d0][i % 5]; const g = new THREE.Group(); cena.add(g); const m = lamb(cor);
    const corpo = new THREE.Mesh(new THREE.IcosahedronGeometry(0.1, 0), m); corpo.scale.set(0.5, 0.9, 1.4); g.add(corpo);
    const cauda = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.12, 3), m); cauda.rotation.x = -PI / 2; cauda.position.z = -0.17; g.add(cauda);
    if (i % 5 === 2) { const lis = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.15, 0.03), lamb(0xffffff)); lis.position.z = 0.02; g.add(lis); }
    for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.IcosahedronGeometry(0.018, 0), lamb(0x101010)); o.position.set(s * 0.045, 0.02, 0.09); g.add(o); }
    PEIXES.push({ g, cauda, r: 1.5 + R() * 4, h: 0.4 + R() * 2.2, v: (0.25 + R() * 0.35) * (R() < 0.5 ? 1 : -1), f: R() * 6.28, cx: (R() - 0.5) * 3, cz: -1 + (R() - 0.5) * 3 }); }
  // GOSMA verde que chia em bolhas e some
  const gosma = new THREE.Mesh(new THREE.IcosahedronGeometry(0.45, 1), VOM); cena.add(gosma);
  const BOL = Array.from({ length: 40 }, () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.03, 0), new THREE.MeshLambertMaterial({ color: 0xe8fbff, emissive: 0x406070, transparent: true, opacity: 0.85 })); cena.add(m); return m; });
  const P = { gosma: V3(0.2, 1.6, 0.6), centro: V3(0, 0.6, -1) };
  return { cena, MATS, RAIOS, PEIXES, ANEM, gosma, BOL, P, AGUA, fog: cena.fog, sol };
}
// op: { gosma 0..1 (tamanho), chia 0..1, desbota 0..1 }
export function quadroRecife(C, t, op = {}) {
  const d = op.desbota ?? 0; const branco = new THREE.Color(0xeeece2);
  C.MATS.forEach(({ m, base }) => m.color.copy(base).lerp(branco, d * 0.92));
  C.cena.background.setHex(C.AGUA).lerp(new THREE.Color(0x4a6a72), d * 0.6); C.fog.color.copy(C.cena.background);
  C.RAIOS.forEach((r, i) => (r.material.opacity = (0.06 + Math.sin(t * 0.8 + i) * 0.025) * (1 - d * 0.6)));
  C.sol.intensity = 1.6 + Math.sin(t * 2.1) * 0.15;
  C.PEIXES.forEach((p, i) => { const vivo = i < C.PEIXES.length * (1 - d * 0.8); p.g.visible = vivo; if (!vivo) return; const a = p.f + t * p.v;
    p.g.position.set(p.cx + Math.cos(a) * p.r, p.h + Math.sin(t * 0.7 + i) * 0.1, p.cz + Math.sin(a) * p.r);
    p.g.rotation.y = -a + (p.v > 0 ? 0 : PI); p.cauda.rotation.y = Math.sin(t * 12 + i) * 0.5; });
  C.ANEM.forEach((g, i) => (g.rotation.y = Math.sin(t + i) * 0.2));
  const gs = op.gosma ?? 0, ch = op.chia ?? 0; C.gosma.visible = gs > 0.01; C.gosma.position.copy(C.P.gosma).add(V3(Math.sin(t * 0.7) * 0.05, Math.sin(t * 1.3) * 0.05, 0));
  C.gosma.scale.set(gs * (1 + Math.sin(t * 9) * 0.04 * ch), gs * 0.8, gs); C.gosma.rotation.y = t * 0.4;
  C.BOL.forEach((b, i) => { if (ch <= 0) { b.visible = false; return; } b.visible = true; const k = (t * 0.9 + i / C.BOL.length) % 1, a = i * 2.4 + t * 3, r = 0.45 * gs + 0.05;
    b.position.copy(C.gosma.position).add(V3(Math.cos(a) * r * (1 - k * 0.3), k * 1.4, Math.sin(a) * r * (1 - k * 0.3))); b.scale.setScalar((0.6 + (1 - k)) * Math.min(1, ch * 1.5)); });
}
