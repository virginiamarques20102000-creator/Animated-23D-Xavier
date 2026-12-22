// "E SE O KEVIN VOMITASSE NO OCEANO ATLÂNTICO?" — Ciência Emo. Cenários do agente LOW POLY 2 GRÁFICO.
// Paleta ÚNICA deste vídeo: VERDE-VÔMITO (#8db82a), AMARELO-BILE (#e0c830), AZUL-PETRÓLEO (#0f4a5a) + toque dreamcore
// roxo (#6a3a9a); turquesa só em Noronha e laranja de entardecer só em Campos/Sargaços.
// Mesmo padrão do quintal.js: criaX() + quadroX(C, t, op), C.P (posições), C.CAMS ([pos, alvo, fov]), corAtl(pos, modo).
//  1 criaLua         Lua-sofá + Terra-bacia + jato de vômito (op.vomito, op.mancha, op.de)
//  2 criaEstacao     Estação Espacial, Terra grande embaixo, contador (op.contador)
//  3 criaJangada     Ceará: jangada, falésias, dunas, coqueiros, onda verde (op.onda), nuvem de cheiro (op.cheiro), macarronada (op.macarrao)
//  4 criaSargacos    algas douradas, enguias de terno (uma com buquê, fala), gosma (op.gosma)
//  5 criaNoronha     piscina natural, Morro do Pico, golfinhos-rotadores (op.golfinhos), tartaruga de óculos (joinha/fala), gota + bolhas (op.gota, op.neutraliza)
//  6 criaPlataforma  plataforma genérica ao entardecer, fumaça, CO2 afundando, corais/concha embaixo d'água (op.dissolve, op.submerso)
//  7 criaLajeSP      laje paulistana, caixa d'água, varal, antena, fios, chuva (op.chuva), diagrama da evaporação (op.evapora)
import * as THREE from "three";
import { mat, tex, noise, stains, rng, box, boxM, cyl, esfera } from "../../ps1b/src/motor.js";

const pix = (t) => { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; };
const T = (w, h, draw, rep = [1, 1]) => { const t = pix(tex(w, h, draw)); t.repeat.set(rep[0], rep[1]); return t; };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const sombraTudo = (g) => { g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };
const basico = (cor, op = 1, o = {}) => new THREE.MeshBasicMaterial({ color: cor, transparent: op < 1, opacity: op, fog: o.fog ?? true, depthWrite: op >= 1, side: o.double ? THREE.DoubleSide : THREE.FrontSide, blending: o.add ? THREE.AdditiveBlending : THREE.NormalBlending });
export const PALETA = { vomito: 0x8db82a, bile: 0xe0c830, petroleo: 0x0f4a5a, roxo: 0x6a3a9a, turquesa: 0x30d8c8, entardecer: 0xff8a3a };
const VOM = mat(T(16, 16, (c) => { noise(c, 16, 16, [140, 184, 42], 40, 9901, 2); const R = rng(9902); for (let i = 0; i < 14; i++) { c.fillStyle = R() < 0.5 ? "#e0c830" : "#c87a2a"; c.fillRect(R() * 16 | 0, R() * 16 | 0, 2, 2); } }), 0xffffff, { emissive: 0x1a2a04 });

// ---------- peças comuns ----------
function ceuGrad(cores, estrelas = 0, seed = 9001) {
  const t = pix(tex(128, 64, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); cores.forEach(([p, c]) => gr.addColorStop(p, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const R = rng(seed); g.fillStyle = "#ffffff"; for (let i = 0; i < estrelas; i++) { g.globalAlpha = 0.4 + R() * 0.6; g.fillRect(R() * w | 0, R() * h | 0, 1, 1); } g.globalAlpha = 1; }));
  return new THREE.Mesh(new THREE.SphereGeometry(350, 24, 12), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false }));
}
function nuvens(cena, n, cor, alt, raio, seed, esc = 1) {
  const R = rng(seed); const m = mat(null, cor, { emissive: 0x303030, flat: true }); const g = new THREE.Group(); cena.add(g);
  for (let i = 0; i < n; i++) { const a = R() * Math.PI * 2, d = raio * (0.6 + R() * 0.4); const nu = new THREE.Group(); nu.position.set(Math.cos(a) * d, alt + R() * 6, Math.sin(a) * d); g.add(nu);
    for (let k = 0; k < 4; k++) { const s = (3 + R() * 3) * esc; const b = new THREE.Mesh(new THREE.IcosahedronGeometry(s, 0), m); b.position.set((k - 1.5) * s * 0.9, R() * s * 0.3, R() * s * 0.4); b.scale.y = 0.55; nu.add(b); } }
  return g;
}
// mar com ondas (vértices) — devolve {m, base}
function mar(cena, cor, tam = 200, seg = 48, o = {}) {
  const geo = new THREE.PlaneGeometry(tam, tam, seg, seg); geo.rotateX(-Math.PI / 2);
  const t = o.tex || T(16, 16, (c) => { const k = new THREE.Color(cor); noise(c, 16, 16, [k.r * 255, k.g * 255, k.b * 255], 18, 9003, 2); c.fillStyle = "rgba(255,255,255,0.45)"; const R = rng(9004); for (let i = 0; i < 8; i++) c.fillRect(R() * 16 | 0, R() * 16 | 0, 3, 1); }, [tam / 4, tam / 4]);
  const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ map: t, color: 0xffffff, transparent: !!o.transp, opacity: o.opacity ?? 1, side: THREE.DoubleSide, emissive: o.emissive ?? 0x000000 }));
  m.receiveShadow = true; cena.add(m); return { m, base: geo.attributes.position.array.slice(), amp: o.amp ?? 0.18 };
}
function ondas(M, t, k = 1) { const p = M.m.geometry.attributes.position.array, b = M.base; for (let i = 0; i < p.length; i += 3) p[i + 1] = b[i + 1] + (Math.sin(b[i] * 0.35 + t * 1.6) + Math.sin(b[i + 2] * 0.5 - t * 1.2) * 0.7) * M.amp * k; M.m.geometry.attributes.position.needsUpdate = true; M.m.geometry.computeVertexNormals(); }
function coqueiro(pai, x, z, h = 6, seed = 1) {
  const R = rng(seed); const g = new THREE.Group(); g.position.set(x, 0, z); pai.add(g); const inc = (R() - 0.5) * 0.4;
  const tr = cyl(0.13, 0.2, h, 5, mat(null, 0x8a6a40), 0, h / 2, 0, g); tr.rotation.z = inc; const topo = V3(-Math.sin(inc) * h, h, 0);
  for (let k = 0; k < 7; k++) { const f = new THREE.Mesh(new THREE.ConeGeometry(0.35, 2.6, 3), mat(null, k % 2 ? 0x3a8a2a : 0x2a6a20, { flat: true })); f.position.copy(topo); f.rotation.set(1.15, k / 7 * Math.PI * 2, 0); f.translateY(1.1); g.add(f); }
  for (let k = 0; k < 3; k++) esfera(0.14, 5, 4, mat(null, 0x5a4a20), topo.x + Math.cos(k * 2) * 0.2, h - 0.2, Math.sin(k * 2) * 0.2, g);
  return sombraTudo(g);
}
const LL = (lon, lat) => { const p = (lon + 180) * Math.PI / 180, l = lat * Math.PI / 180; return V3(-Math.cos(p) * Math.cos(l), Math.sin(l), Math.sin(p) * Math.cos(l)); };
// TERRA low poly com o Atlântico identificável (América do Sul + África) e a MANCHA de vômito (capa esférica)
export function criaTerra(r = 1) {
  const g = new THREE.Group();
  const C = (lon, lat) => [(lon + 180) / 360 * 256, (90 - lat) / 180 * 128];
  const cont = [
    [[-80, 10], [-75, 11], [-62, 10], [-50, 0], [-35, -6], [-39, -15], [-48, -25], [-58, -35], [-65, -42], [-70, -54], [-74, -45], [-72, -30], [-70, -18], [-76, -12], [-81, -5]],
    [[-17, 21], [-10, 30], [-5, 35], [10, 37], [32, 31], [35, 28], [43, 12], [51, 12], [40, -5], [40, -15], [35, -25], [20, -35], [17, -28], [12, -15], [9, -2], [5, 5], [-8, 5], [-15, 10]],
    [[-165, 65], [-140, 70], [-95, 72], [-80, 62], [-62, 50], [-70, 43], [-80, 30], [-82, 25], [-97, 18], [-83, 9], [-80, 10], [-105, 22], [-118, 33], [-125, 45], [-135, 57], [-160, 58]],
    [[-10, 36], [-9, 43], [-2, 48], [-5, 58], [5, 62], [15, 70], [30, 70], [40, 65], [40, 45], [28, 41], [20, 40], [12, 44], [5, 43]],
    [[-55, 60], [-45, 60], [-20, 70], [-25, 82], [-60, 82], [-70, 76]],
    [[40, 45], [60, 70], [140, 72], [180, 68], [180, 60], [140, 40], [120, 22], [105, 10], [80, 8], [60, 25], [45, 30]],
    [[115, -20], [130, -12], [145, -15], [153, -28], [145, -38], [115, -34]],
  ];
  const t = pix(tex(256, 128, (c) => {
    const gr = c.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, "#2a6ab8"); gr.addColorStop(0.5, "#1a58b0"); gr.addColorStop(1, "#2a6ab8"); c.fillStyle = gr; c.fillRect(0, 0, 256, 128);
    const R = rng(9010); for (let i = 0; i < 300; i++) { c.fillStyle = "rgba(120,200,255,0.18)"; c.fillRect(R() * 256 | 0, R() * 128 | 0, 3, 1); }
    cont.forEach((pol, i) => { c.fillStyle = i === 1 ? "#c8a050" : "#3a9a3a"; c.beginPath(); pol.forEach(([lo, la]) => c.lineTo(...C(lo, la))); c.fill(); });
    c.fillStyle = "#2f8a2a"; c.beginPath(); [[-75, 5], [-50, 2], [-40, -10], [-55, -15], [-70, -10]].forEach(([lo, la]) => c.lineTo(...C(lo, la))); c.fill();   // Amazônia
    c.fillStyle = "#4aa040"; c.beginPath(); [[-15, 10], [10, 5], [30, 0], [30, -15], [12, -15], [5, 4]].forEach(([lo, la]) => c.lineTo(...C(lo, la))); c.fill();     // África verde
    c.fillStyle = "#f4f8ff"; c.fillRect(0, 0, 256, 6); c.fillRect(0, 118, 256, 10);
  }));
  const terra = new THREE.Mesh(new THREE.IcosahedronGeometry(r, 4), null);
  { const s = new THREE.SphereGeometry(r, 32, 20); terra.geometry = s; }
  terra.material = new THREE.MeshLambertMaterial({ map: t, flatShading: true, emissive: 0x0a1a30 }); g.add(terra);
  const nuv = new THREE.Mesh(new THREE.SphereGeometry(r * 1.03, 24, 14), new THREE.MeshLambertMaterial({ transparent: true, opacity: 0.55, depthWrite: false, map: pix(tex(128, 64, (c) => { c.clearRect(0, 0, 128, 64); const R = rng(9011); c.fillStyle = "#ffffff"; for (let i = 0; i < 40; i++) c.fillRect(R() * 128 | 0, 8 + R() * 48 | 0, 2 + R() * 6 | 0, 1); })) })); g.add(nuv);
  const atm = new THREE.Mesh(new THREE.SphereGeometry(r * 1.12, 24, 14), basico(0x60b0ff, 0.18, { add: true })); atm.material.side = THREE.BackSide; g.add(atm);
  const dirAtl = LL(-28, 2);
  const capa = new THREE.Group(); capa.quaternion.setFromUnitVectors(V3(0, 1, 0), dirAtl); g.add(capa);
  const mancha = new THREE.Mesh(new THREE.SphereGeometry(r * 1.012, 20, 6, 0, Math.PI * 2, 0, 0.01), new THREE.MeshLambertMaterial({ map: VOM.map, emissive: 0x2a4008, transparent: true, opacity: 0.92 })); capa.add(mancha);
  g.userData = { terra, nuv, dirAtl, mancha, r,
    setMancha(k) { mancha.visible = k > 0.001; if (!mancha.visible) return; mancha.geometry.dispose(); mancha.geometry = new THREE.SphereGeometry(r * 1.012, 20, 6, 0, Math.PI * 2, 0, 0.02 + k * 0.62); },
    pontoAtl() { g.updateMatrixWorld(true); return g.localToWorld(dirAtl.clone().multiplyScalar(r)); } };
  g.userData.setMancha(0);
  return g;
}
// JATO de vômito: blocos ao longo de uma curva de "de" até "ate" (k = 0..1 quanto já saiu)
function criaJato(cena, n = 46) {
  const B = Array.from({ length: n }, (_, i) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), VOM); m.castShadow = true; cena.add(m); return m; });
  return { B, quadro(t, de, ate, k, grossura = 0.12) {
    const mid = de.clone().lerp(ate, 0.5); mid.y = Math.max(de.y, ate.y) + de.distanceTo(ate) * 0.12; mid.add(V3(0, 0, 0)); const c = new THREE.QuadraticBezierCurve3(de, de.clone().lerp(mid, 0.6).add(V3(0, 0.15, 0.3)), ate);
    B.forEach((m, i) => { const u = i / n; const f = (u + t * 0.8) % 1; if (k <= 0 || f > k) { m.visible = false; return; } m.visible = true; const p = c.getPoint(f); const w = grossura * (1 - f * 0.35) * (0.7 + Math.sin(i * 7.1) * 0.3);
      m.position.copy(p).add(V3(Math.sin(i * 3 + t * 9) * w * 0.5, Math.cos(i * 5 + t * 7) * w * 0.5, Math.sin(i * 2 + t * 11) * w * 0.5)); m.scale.setScalar(w); m.rotation.set(t * 3 + i, i, t * 2); }); } };
}
function estrelas(cena, n, r, seed) { const R = rng(seed); const p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const v = V3(R() - 0.5, R() - 0.5, R() - 0.5).normalize().multiplyScalar(r); p.set([v.x, v.y, v.z], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); const pts = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 1.6, sizeAttenuation: false, fog: false })); cena.add(pts); return pts; }
function nebulosa(cena, seed) { const R = rng(seed); const tx = tex(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 1, 32, 32, 32); gr.addColorStop(0, "rgba(255,255,255,0.8)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
  const S = []; for (let i = 0; i < 9; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, color: [PALETA.roxo, 0x2a8a7a, PALETA.vomito, 0xc04aa0][i % 4], transparent: true, opacity: 0.35, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }));
    s.position.copy(V3(R() - 0.5, (R() - 0.3) * 0.6, -0.4 - R() * 0.6).normalize().multiplyScalar(200)); s.scale.setScalar(80 + R() * 90); cena.add(s); S.push(s); } return S; }

// ================= 1. LUA-SOFÁ + TERRA-BACIA =================
export function criaLua() {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x0a0618);
  estrelas(cena, 700, 300, 9101); nebulosa(cena, 9102);
  // Lua: cinza com "costuras" de sofá, crateras = almofadas furadas com espuma amarela saindo
  const luaT = T(64, 32, (c) => { noise(c, 64, 32, [150, 146, 150], 22, 9103, 2); c.fillStyle = "rgba(60,56,70,0.5)"; for (let x = 0; x < 64; x += 16) for (let y = 0; y < 32; y += 2) c.fillRect(x, y, 1, 1); for (let y = 0; y < 32; y += 16) for (let x = 0; x < 64; x += 2) c.fillRect(x, y, 1, 1); });
  const lua = new THREE.Group(); lua.position.set(0, -1.45, -0.2); cena.add(lua);
  const R0 = 1.85; const lg = new THREE.IcosahedronGeometry(R0, 2); { const p = lg.attributes.position; for (let i = 0; i < p.count; i++) { const v = V3(p.getX(i), p.getY(i), p.getZ(i)); const k = 1 + Math.sin(v.x * 5) * Math.cos(v.z * 4) * 0.03; p.setXYZ(i, v.x * k, v.y * k, v.z * k); } lg.computeVertexNormals(); }
  lua.add(sombraTudo(new THREE.Mesh(lg, mat(luaT, 0xffffff, { flat: true, emissive: 0x141420 }))));
  const R = rng(9104); const ESPUMA = [];
  for (let i = 0; i < 9; i++) { const d = V3(R() - 0.5, R() * 0.9 - 0.1, R() - 0.5).normalize(); if (d.z > 0.6 && d.y > 0.5) continue; const cr = new THREE.Group(); cr.position.copy(d.clone().multiplyScalar(R0 * 0.98)); cr.quaternion.setFromUnitVectors(V3(0, 1, 0), d); lua.add(cr);
    const s = 0.22 + R() * 0.25; const aro = new THREE.Mesh(new THREE.TorusGeometry(s, s * 0.3, 4, 8), mat(null, 0x8a8690, { flat: true })); aro.rotation.x = Math.PI / 2; cr.add(aro);
    const fundo = new THREE.Mesh(new THREE.CircleGeometry(s, 8), mat(null, 0x4a4652)); fundo.rotation.x = -Math.PI / 2; fundo.position.y = -0.02; cr.add(fundo);
    for (let k = 0; k < 3; k++) { const e = esfera(s * 0.35, 5, 4, mat(null, 0xf0d860, { emissive: 0x302800, flat: true }), (R() - 0.5) * s, s * 0.1, (R() - 0.5) * s, cr); ESPUMA.push(e); } }   // espuma do "sofá"
  // "braço do sofá": duas almofadas-pedra dos lados do assento
  for (const s of [-1, 1]) { const b = esfera(0.42, 7, 5, mat(luaT, 0xd8d8e0, { flat: true }), s * 0.75, 0.42, 0.55, cena, [1, 0.8, 1.4]); b.rotation.z = s * 0.3; }
  // Terra-bacia embaixo, Atlântico virado pro Kevin
  const terra = criaTerra(0.9); terra.position.set(0, -2.7, 3.3); cena.add(terra);
  terra.quaternion.setFromUnitVectors(terra.userData.dirAtl, V3(0.15, 0.8, 0.58).normalize());   // Atlântico pra cima/frente: o Kevin acerta e a câmera vê
  const jato = criaJato(cena);
  // pastel de rodoviária no saquinho engordurado, flutuando
  const pastel = new THREE.Group(); cena.add(pastel);
  box(0.22, 0.28, 0.08, mat(T(16, 16, (c) => { c.fillStyle = "#e8dcc0"; c.fillRect(0, 0, 16, 16); stains(c, 16, 16, "rgb(200,160,80)", 6, 9105, 0.7); c.fillStyle = "#c02020"; c.font = "5px monospace"; c.fillText("PASTEL", 0, 10); })), 0, 0, 0, pastel);
  const pst = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, 0.04, 10, 1, false, 0, Math.PI), mat(null, 0xe0b050, { emissive: 0x2a1800 })); pst.rotation.x = Math.PI / 2; pst.position.set(0.02, 0.17, 0); pastel.add(pst);
  // mosca espacial com capacetinho
  const mosca = new THREE.Group(); cena.add(mosca); esfera(0.03, 6, 4, mat(null, 0x1a1a1a), 0, 0, 0, mosca); esfera(0.045, 8, 6, basico(0xc8f0ff, 0.4), 0, 0.01, 0, mosca);
  const asasM = []; for (const s of [-1, 1]) { const a = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.03), basico(0xffffff, 0.6, { double: true })); a.position.set(s * 0.035, 0.02, 0); mosca.add(a); asasM.push(a); }
  // espuma de escova de dentes (op.espuma)
  const BOLHAS = Array.from({ length: 14 }, () => esfera(0.025, 6, 4, mat(null, 0xffffff, { emissive: 0x505050 }), 0, -50, 0, cena));
  cena.add(new THREE.HemisphereLight(0xc8b8ff, 0x203040, 0.9));
  const sol = new THREE.DirectionalLight(0xfff0d8, 2.6); sol.position.set(4, 5, 6); sol.target.position.set(0, -0.5, 1); cena.add(sol, sol.target); sol.castShadow = true; sol.shadow.mapSize.set(1024, 1024); Object.assign(sol.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5 });
  const verde = new THREE.PointLight(0xa0e040, 0, 4, 1.5); cena.add(verde);
  const rostoL = new THREE.PointLight(0xfff0e0, 0.8, 5, 1.5); cena.add(rostoL);
  const P = { sentado: { pos: V3(0, 0.37, 0.45), rot: 0 },        // Kevin esparramado: quadril aqui, de frente (+z) pra Terra; pernas pra frente/baixo
    boca: V3(0, 1.15, 0.9),                                       // boca aproximada quando debruçado (o filme pode passar op.de com a boca real)
    terra: terra.position.clone(), pastel: V3(-0.7, 1.4, 1.1) };
  const CAMS = { geral: [V3(5.6, 0.4, 5.6), V3(0, -0.9, 1.5), 52], rosto: [V3(0.25, 1.3, 2.0), V3(0, 1.25, 0.6), 38], perfil: [V3(3.2, 1.0, 0.8), V3(0, 0.8, 0.6), 42],
    terra: [V3(1.0, -0.6, 6.2), V3(0, -2.5, 3.3), 42], jato: [V3(-3.4, 0.6, 4.4), V3(0, -1.0, 1.9), 52], dolly: [V3(0.15, 1.3, 2.6), V3(0, 1.25, 0.6), 34] };
  return { cena, lua, terra, jato, pastel, mosca, asasM, BOLHAS, ESPUMA, verde, rostoL, sol, P, CAMS };
}
// op: { vomito 0..1, mancha 0..1, de: Vector3 (boca), espuma 0..1 }
export function quadroLua(C, t, op = {}) {
  const de = op.de || C.P.boca, ate = C.terra.userData.pontoAtl();
  C.terra.rotation.y += 0; C.terra.userData.nuv.rotation.y = t * 0.05;
  C.jato.quadro(t, de, ate, op.vomito ?? 0, 0.13);
  C.terra.userData.setMancha(op.mancha ?? 0);
  C.verde.intensity = (op.vomito ?? 0) * 2.5; C.verde.position.copy(de);
  C.pastel.position.copy(C.P.pastel).add(V3(Math.sin(t * 0.5) * 0.2, Math.sin(t * 0.8) * 0.12, 0)); C.pastel.rotation.set(Math.sin(t * 0.4) * 0.4, t * 0.3, Math.sin(t * 0.6) * 0.3);
  C.mosca.position.set(Math.cos(t * 2.3) * 0.6, 1.3 + Math.sin(t * 3.1) * 0.15, 0.8 + Math.sin(t * 2.3) * 0.5); C.asasM.forEach((a, i) => (a.rotation.y = Math.sin(t * 90 + i * 3) * 0.8));
  C.ESPUMA.forEach((e, i) => e.scale.setScalar(1 + Math.sin(t * 2 + i) * 0.12));
  const es = op.espuma ?? 0; C.BOLHAS.forEach((b, i) => { if (es <= 0) { b.position.y = -50; return; } const k = (t * 0.3 + i / 14) % 1; b.position.copy(de).add(V3(Math.sin(i * 2.3) * 0.25 * k, k * 0.7, Math.cos(i * 1.7) * 0.25 * k)); b.scale.setScalar((0.6 + k) * es); });
}

// ================= 2. ESTAÇÃO ESPACIAL =================
export function criaEstacao() {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x05040e);
  estrelas(cena, 600, 300, 9201); nebulosa(cena, 9202);
  const terra = criaTerra(40); terra.position.set(0, -46, -10); terra.quaternion.setFromUnitVectors(terra.userData.dirAtl, V3(0, 1, 0.25).normalize()); cena.add(terra);
  const iss = new THREE.Group(); cena.add(iss); const branco = mat(T(16, 16, (c) => { noise(c, 16, 16, [222, 222, 214], 10, 9203, 2); c.fillStyle = "rgba(0,0,0,0.15)"; for (let x = 0; x < 16; x += 4) c.fillRect(x, 0, 1, 16); }), 0xffffff), metal = mat(null, 0x9a9aa0, { emissive: 0x101010 });
  box(14, 0.35, 0.35, metal, 0, 0, -1.2, iss);                                                    // treliça
  for (let x = -6.5; x <= 6.5; x += 0.7) { const d = box(0.04, 0.5, 0.04, metal, x, 0, -1.2, iss); d.rotation.z = 0.6; }
  const painel = mat(T(16, 32, (c) => { c.fillStyle = "#1a2a6a"; c.fillRect(0, 0, 16, 32); c.fillStyle = "#3a5ab8"; for (let y = 1; y < 32; y += 3) for (let x = 1; x < 16; x += 3) c.fillRect(x, y, 2, 2); c.fillStyle = "#c8a040"; c.fillRect(7, 0, 2, 32); }), 0xffffff, { emissive: 0x081030 });
  for (const x of [-6, -4.2, 4.2, 6]) for (const s of [-1, 1]) { box(1.4, 0.03, 4.2, painel, x, 0, -1.2 + s * 2.4, iss); }
  const mod = (x, y, z, r, l, rx = 0, rz = Math.PI / 2) => { const m = cyl(r, r, l, 12, branco, x, y, z, iss); m.rotation.set(rx, 0, rz); return m; };
  mod(0, 0, 0.6, 0.55, 4.2, Math.PI / 2, 0); mod(0, 0, 3.0, 0.5, 2.0, Math.PI / 2, 0); mod(-1.4, 0, 1.4, 0.45, 2.2); mod(1.4, 0, 1.4, 0.45, 2.2);
  for (const s of [-1, 1]) box(0.05, 1.6, 0.9, mat(null, 0xf0f0f0), s * 2.6, 0.3, 1.4, iss);       // radiadores
  const janela = new THREE.Mesh(new THREE.CircleGeometry(0.18, 10), basico(0xffe8a0)); janela.position.set(0, 0.2, 4.01); iss.add(janela);
  const corrimao = cyl(0.025, 0.025, 1.4, 6, mat(null, 0xe8c020), 0, -0.58, 2.6, iss); corrimao.rotation.x = Math.PI / 2;   // Kevin pendura aqui de ponta-cabeça
  // CONTADOR (placa digital na estação)
  const cv = document.createElement("canvas"); cv.width = 96; cv.height = 40; const ct = pix(new THREE.CanvasTexture(cv)); ct.colorSpace = THREE.SRGBColorSpace;
  const placa = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.62), new THREE.MeshBasicMaterial({ map: ct })); placa.position.set(0.95, 0.15, 2.4); placa.rotation.y = Math.PI / 2; iss.add(placa); box(0.06, 0.7, 1.6, metal, 0.92, 0.15, 2.4, iss);
  let ultimo = null; const contador = (v, rot = "DIAS SEM VOMITAR") => { const s = String(v); if (s + rot === ultimo) return; ultimo = s + rot; const g = cv.getContext("2d"); g.fillStyle = "#081008"; g.fillRect(0, 0, 96, 40); g.fillStyle = "#e0c830"; g.font = "bold 7px monospace"; g.textAlign = "center"; g.fillText(rot, 48, 10); g.fillStyle = "#8df02a"; g.font = "bold 24px monospace"; g.fillText(s, 48, 35); ct.needsUpdate = true; };
  contador(0);
  sombraTudo(iss); terra.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; } });
  cena.add(new THREE.HemisphereLight(0xc0d8ff, 0x204060, 0.8));
  const sol = new THREE.DirectionalLight(0xfff4e0, 3.0); sol.position.set(-6, 8, 5); cena.add(sol); sol.castShadow = true; sol.shadow.mapSize.set(1024, 1024); Object.assign(sol.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8 });
  const rostoL = new THREE.PointLight(0xfff0e0, 0.8, 5, 1.5); cena.add(rostoL);
  const P = { pendurado: { pos: V3(0, -0.62, 2.6), rotZ: Math.PI, rotY: 0, maos: V3(0, -0.58, 2.6) },   // pés/mãos no corrimão, corpo pendendo pra baixo (rotation.z = π, posição = os pés)
    placa: V3(0.95, 0.15, 2.4) };
  const CAMS = { geral: [V3(5.5, 1.2, 7.5), V3(0, -1.2, 1.5), 48], kevin: [V3(1.6, -1.4, 4.6), V3(0, -1.5, 2.6), 42], placa: [V3(2.6, 0.2, 2.6), V3(0.95, 0.15, 2.4), 40], terra: [V3(0.5, -0.6, 4.6), V3(0, -12, -8), 55] };
  return { cena, iss, terra, contador, rostoL, sol, P, CAMS };
}
export function quadroEstacao(C, t, op = {}) { C.iss.rotation.y = Math.sin(t * 0.1) * 0.05; C.terra.rotation.y = t * 0.01; C.terra.userData.nuv.rotation.y = t * 0.02; C.terra.userData.setMancha(op.mancha ?? 0); if (op.contador !== undefined) C.contador(op.contador, op.rotulo); }

// ================= 3. JANGADA · CEARÁ =================
export function criaJangada() {
  const cena = new THREE.Scene(); cena.fog = new THREE.Fog(0xbfe8e0, 40, 160); cena.add(ceuGrad([[0, "#3a9ad8"], [0.45, "#9ad8e8"], [0.5, "#e8f4d0"], [1, "#2a8a80"]]));
  nuvens(cena, 10, 0xffffff, 28, 120, 9301);
  const M = mar(cena, 0x1aa890, 220, 50, { amp: 0.22, emissive: 0x041a14 });
  // falésias coloridas + dunas + coqueiros (costa ao fundo, à esquerda)
  const fal = mat(T(16, 32, (c) => { const cs = ["#c84a2a", "#e88a3a", "#f0c050", "#b83a2a", "#e8d8a0", "#a84a6a", "#d86a3a"]; for (let y = 0; y < 32; y += 3) { c.fillStyle = cs[(y / 3 | 0) % cs.length]; c.fillRect(0, y, 16, 3); } stains(c, 16, 32, "rgb(120,40,20)", 8, 9302, 0.3); }), 0xffffff, { flat: true });
  const costa = new THREE.Group(); costa.position.set(-28, 0, -45); costa.rotation.y = 0.45; cena.add(costa); const R = rng(9303);
  for (let i = 0; i < 9; i++) { const h = 5 + R() * 5; const f = new THREE.Mesh(new THREE.CylinderGeometry(3 + R() * 2, 4 + R() * 2, h, 6), fal); f.position.set(-20 + i * 6, h / 2 - 0.5, R() * 3); f.rotation.y = R(); costa.add(f); }
  for (let i = 0; i < 6; i++) { const d = new THREE.Mesh(new THREE.ConeGeometry(8 + R() * 5, 4 + R() * 3, 6), mat(null, 0xf4e4b0, { flat: true })); d.position.set(-30 + i * 14, 1, -10 - R() * 6); d.scale.z = 0.6; costa.add(d); }
  const areia = new THREE.Mesh(new THREE.PlaneGeometry(80, 10), mat(null, 0xf0dca0)); areia.rotation.x = -Math.PI / 2; areia.position.set(0, 0.15, 6); costa.add(areia);
  for (let i = 0; i < 10; i++) coqueiro(costa, -24 + i * 5 + R() * 2, 3 + R() * 5, 6 + R() * 3, 9310 + i);
  // JANGADA: troncos, banco, mastro e vela triangular com remendo
  const jang = new THREE.Group(); cena.add(jang); const tronco = mat(T(8, 16, (c) => { noise(c, 8, 16, [176, 140, 96], 24, 9304, 1); }), 0xffffff);
  for (let i = 0; i < 6; i++) { const tr = cyl(0.14, 0.13, 4.2, 7, tronco, -0.7 + i * 0.28, 0.1, 0, jang); tr.rotation.x = Math.PI / 2; }
  box(1.7, 0.06, 0.4, mat(null, 0x8a6a40), 0, 0.3, -1.4, jang); for (const z of [-1.6, 1.6]) box(1.8, 0.08, 0.1, mat(null, 0x6a4a2a), 0, 0.25, z, jang);
  cyl(0.05, 0.06, 5.2, 6, mat(null, 0x7a5a3a), 0, 2.7, -0.5, jang);
  const vg = new THREE.BufferGeometry(); vg.setAttribute("position", new THREE.Float32BufferAttribute([0, 5.1, -0.5, 0, 0.6, -0.5, 0, 0.6, 1.9], 3)); vg.setAttribute("uv", new THREE.Float32BufferAttribute([0, 1, 0, 0, 1, 0], 2)); vg.computeVertexNormals();
  const vela = new THREE.Mesh(vg, new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, map: T(16, 16, (c) => { c.fillStyle = "#f8f4e8"; c.fillRect(0, 0, 16, 16); c.fillStyle = "#e8dcc0"; c.fillRect(3, 6, 4, 4); c.fillStyle = "rgba(0,0,0,0.12)"; for (let y = 0; y < 16; y += 4) c.fillRect(0, y, 16, 1); }) })); vela.castShadow = true; jang.add(vela);
  const balde = cyl(0.14, 0.11, 0.26, 10, mat(null, 0x2a6ad8), 0.5, 0.38, 1.2, jang);
  sombraTudo(jang);
  // ONDA VERDE (vômito) chegando: faixa ondulada que avança (op.onda 0..1)
  const og = new THREE.PlaneGeometry(30, 3, 30, 3); og.rotateX(-Math.PI / 2); const ob = og.attributes.position.array.slice();
  const onda = new THREE.Mesh(og, new THREE.MeshLambertMaterial({ map: VOM.map, emissive: 0x1a3004, transparent: true, opacity: 0.95, side: THREE.DoubleSide })); cena.add(onda);
  // NUVEM DE CHEIRO amarela (op.cheiro 0..1, op.nariz: Vector3 pra onde ela vai)
  const nuvem = new THREE.Group(); cena.add(nuvem); const cm = basico(0xe0e040, 0.45);
  const PUFF = Array.from({ length: 12 }, (_, i) => esfera(0.25, 6, 4, cm, 0, 0, 0, nuvem));
  // MACARRONADA do delírio (op.macarrao 0..1): prato + garfo
  const macarrao = new THREE.Group(); macarrao.visible = false; cena.add(macarrao);
  cyl(0.16, 0.12, 0.03, 12, mat(null, 0xf6f6f0), 0, 0, 0, macarrao); const fios = mat(T(8, 8, (c) => { c.fillStyle = "#f0d060"; c.fillRect(0, 0, 8, 8); c.fillStyle = "#c8a030"; for (let i = 0; i < 8; i += 2) c.fillRect(i, 0, 1, 8); }), 0xffffff, { emissive: 0x3a2a00 });
  esfera(0.12, 8, 5, fios, 0, 0.05, 0, macarrao, [1, 0.45, 1]); esfera(0.06, 6, 4, mat(null, 0xc82a1a, { emissive: 0x300000 }), 0, 0.1, 0, macarrao, [1, 0.5, 1]);
  const garfo = new THREE.Group(); garfo.position.set(0.25, 0.15, 0); macarrao.add(garfo); box(0.02, 0.22, 0.008, mat(null, 0xc8ccd0, { emissive: 0x202020 }), 0, 0, 0, garfo); for (let k = -1; k <= 1; k++) box(0.004, 0.06, 0.006, mat(null, 0xc8ccd0), k * 0.007, 0.14, 0, garfo);
  cena.add(new THREE.HemisphereLight(0xd8f4ff, 0x2a8a70, 1.1));
  const sol = new THREE.DirectionalLight(0xfff4d8, 2.8); sol.position.set(8, 14, 6); cena.add(sol); sol.castShadow = true; sol.shadow.mapSize.set(1024, 1024); Object.assign(sol.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6 });
  const rostoL = new THREE.PointLight(0xfff0e0, 0.8, 5, 1.5); cena.add(rostoL);
  const P = { pescador: { pos: V3(0, 0.25, 0.5), rot: -0.4 }, sentado: { pos: V3(0, 0.3, -1.4), rot: 0 }, macarrao: V3(0.3, 1.0, 0.8) };
  const CAMS = { geral: [V3(5.5, 2.2, 7.5), V3(-1, 1.2, -2), 50], rosto: [V3(0.9, 1.6, 2.0), V3(0, 1.55, 0.5), 38], plongee: [V3(0.4, 6.2, 1.0), V3(0, 0.3, 0.3), 55], onda: [V3(1.5, 1.0, 4.5), V3(-2, 0.4, -6), 50], costa: [V3(2, 2, 6), V3(-25, 4, -40), 45] };
  return { cena, M, jang, onda, ob, nuvem, PUFF, macarrao, garfo, rostoL, sol, P, CAMS };
}
export function quadroJangada(C, t, op = {}) {
  ondas(C.M, t); const y0 = Math.sin(t * 1.6) * 0.12;
  C.jang.position.y = y0; C.jang.rotation.set(Math.sin(t * 1.2) * 0.04 + (op.balanco ?? 0) * Math.sin(t * 8) * 0.08, 0.6, Math.sin(t * 1.5) * 0.05);
  const k = op.onda ?? 0; C.onda.visible = k > 0; C.onda.position.set(0, 0.25, lerp(-30, 8, k)); C.onda.rotation.y = 0.2;
  { const p = C.onda.geometry.attributes.position.array, b = C.ob; for (let i = 0; i < p.length; i += 3) p[i + 1] = b[i + 1] + Math.max(0, 1 - Math.abs(b[i + 2]) / 1.5) * (1.3 + Math.sin(b[i] * 0.6 + t * 3) * 0.4); C.onda.geometry.attributes.position.needsUpdate = true; C.onda.geometry.computeVertexNormals(); }
  const ch = op.cheiro ?? 0; C.nuvem.visible = ch > 0; const alvo = op.nariz || V3(0.1, 1.65, 0.6);
  C.PUFF.forEach((p, i) => { const u = (i / 12 + t * 0.25) % 1; const o = V3(Math.sin(i * 2.4 + t) * 0.6 * (1 - ch), Math.cos(i * 1.7 + t * 1.3) * 0.3, Math.sin(i * 3.1 + t * 0.7) * 0.6 * (1 - ch)); p.position.copy(V3(-1.5, 1.6, -1.5).lerp(alvo, ch * (0.4 + 0.6 * u))).add(o); p.scale.setScalar((1 - u * 0.5) * (0.6 + ch)); });
  const mc = op.macarrao ?? 0; C.macarrao.visible = mc > 0; C.macarrao.position.copy(op.maoMacarrao || C.P.macarrao); C.macarrao.scale.setScalar(mc); C.garfo.rotation.z = Math.sin(t * 6) * 0.3;
}
const lerp = (a, b, k) => a + (b - a) * k;

// ================= 4. MAR DOS SARGAÇOS =================
export function criaSargacos() {
  const cena = new THREE.Scene(); cena.fog = new THREE.Fog(0xe8a060, 30, 140); cena.add(ceuGrad([[0, "#3a3a8a"], [0.3, "#c86aa0"], [0.47, "#ffb060"], [0.5, "#ffd890"], [0.52, "#0a3a5a"], [1, "#031a2a"]]));
  const sol = esfera(10, 16, 10, basico(0xffd080, 1, { fog: false }), -60, 8, -200, cena);
  const M = mar(cena, 0x0f3a6a, 200, 50, { amp: 0.12, transp: true, opacity: 0.82, emissive: 0x041428 });
  // tapete de SARGAÇO dourado (instanciado)
  const n = 420, g = new THREE.IcosahedronGeometry(0.35, 0); const im = new THREE.InstancedMesh(g, new THREE.MeshLambertMaterial({ color: 0xffffff, flatShading: true, emissive: 0x2a1800 }), n); const R = rng(9401); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  const cores = [0xc89a2a, 0xe0b040, 0xa8781a, 0xd8a838, 0x8a6a1a].map((c) => new THREE.Color(c)); const ALG = [];
  for (let i = 0; i < n; i++) { const a = R() * Math.PI * 2, d = Math.sqrt(R()) * 28; const x = Math.cos(a) * d, z = Math.sin(a) * d - 4; ALG.push({ x, z, s: 0.6 + R() * 1.6, r: R() * 6 }); im.setColorAt(i, cores[i % 5]); }
  cena.add(im);
  // ENGUIAS de terno (correntes de segmentos); a [0] carrega o buquê e fala
  const ENG = []; const pele = mat(null, 0x6a6a5a, { emissive: 0x101008 }), terno = mat(null, 0x1a1a2a), gola = mat(null, 0xf6f6f0);
  for (let k = 0; k < 4; k++) { const g2 = new THREE.Group(); cena.add(g2); const seg = []; for (let i = 0; i < 14; i++) { const s = 0.13 * (1 - i / 18); const m = esfera(s, 8, 6, i > 0 && i < 4 ? terno : pele, 0, 0, 0, g2, [1, 0.9, 1.4]); seg.push(m); }
    box(0.08, 0.08, 0.04, gola, 0, -0.02, 0.06, seg[1]); box(0.03, 0.09, 0.03, mat(null, 0xc82020), 0, -0.04, 0.14, seg[1]);
    const cab = seg[0]; for (const s of [-1, 1]) { const o = esfera(0.04, 6, 5, mat(null, 0xffffff, { emissive: 0x404040 }), s * 0.07, 0.05, 0.08, cab); esfera(0.022, 5, 4, mat(null, 0x101010), 0, 0, 0.025, o); }
    const mand = esfera(0.08, 6, 4, pele, 0, -0.06, 0.1, cab, [1, 0.35, 1.2]);
    ENG.push({ g: g2, seg, mand, f: k * 1.7, y: -1.2 - k * 0.6, x: -3 + k * 2.2 }); sombraTudo(g2); }
  const buque = new THREE.Group(); ENG[0].seg[0].add(buque); buque.position.set(0, -0.05, 0.25); for (let i = 0; i < 6; i++) { const f = cyl(0.008, 0.008, 0.25, 3, mat(null, 0x3a6a1a), Math.sin(i) * 0.04, 0.1, Math.cos(i) * 0.04, buque); f.rotation.z = (i - 2.5) * 0.15; esfera(0.04, 5, 4, mat(null, [0xe0b040, 0xff70a0, 0xffffff][i % 3]), Math.sin(i) * 0.06, 0.24, Math.cos(i) * 0.05, buque); }
  ENG[0].fala = (v) => (ENG[0].mand.position.y = -0.06 - v * 0.06);
  // GOSMA verde boiando entre as algas (op.gosma)
  const GOSMA = Array.from({ length: 8 }, (_, i) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(0.4 + (i % 3) * 0.2, 0), VOM); m.scale.y = 0.3; cena.add(m); return { m, x: (R() - 0.5) * 6, z: 1 + (R() - 0.5) * 5 }; });
  cena.add(new THREE.HemisphereLight(0xffd0a0, 0x0a3050, 1.0));
  const luz = new THREE.DirectionalLight(0xffb060, 2.6); luz.position.set(-10, 6, -12); cena.add(luz);
  const rostoL = new THREE.PointLight(0xfff0e0, 0.8, 5, 1.5); cena.add(rostoL);
  const P = { buque: V3(0, -0.6, 2.6), gosma: V3(0, 0, 1) };
  const CAMS = { travelling: [V3(0, 0.08, 6.0), V3(0, -0.2, -2), 60], enguia: [V3(0.9, -0.45, 4.6), V3(0, -0.65, 2.4), 40], superficie: [V3(4, 2.4, 8), V3(0, 0, 0), 50], baixo: [V3(1.5, -2.2, 5), V3(0, -1.2, 0), 55] };
  return { cena, M, im, ALG, ENG, buque, GOSMA, rostoL, P, CAMS };
}
export function quadroSargacos(C, t, op = {}) {
  ondas(C.M, t, 0.7); const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
  C.ALG.forEach((a, i) => { const y = (Math.sin(a.x * 0.35 + t * 1.6) + Math.sin(a.z * 0.5 - t * 1.2) * 0.7) * 0.12 * 0.7; e.set(0, a.r + Math.sin(t * 0.5 + i) * 0.1, 0); q.setFromEuler(e); m4.compose(V3(a.x, y + 0.02, a.z), q, V3(a.s, a.s * 0.25, a.s * 0.8)); C.im.setMatrixAt(i, m4); });
  C.im.instanceMatrix.needsUpdate = true;
  C.ENG.forEach((E, k) => { const vel = 0.8; E.seg.forEach((s, i) => { const u = t * vel - i * 0.18 + E.f; const z = k === 0 && op.buqueParado ? C.P.buque.z - i * 0.18 : ((u * 1.2) % 14) - 9; const x = (k === 0 && op.buqueParado ? C.P.buque.x : E.x) + Math.sin(u * 3) * 0.25 * (i / 14 + 0.3); s.position.set(x, (k === 0 && op.buqueParado ? C.P.buque.y : E.y) + Math.sin(u * 2) * 0.05, z); });
    E.seg.forEach((s, i) => { if (i > 0) s.lookAt(E.seg[i - 1].position); else s.lookAt(s.position.clone().add(s.position.clone().sub(E.seg[1].position))); }); });
  if (op.fala !== undefined) C.ENG[0].fala(op.fala);
  C.buque.visible = !(op.buqueCai > 0);
  const gs = op.gosma ?? 0; C.GOSMA.forEach((g, i) => { g.m.visible = gs > 0; g.m.position.set(g.x + Math.sin(t * 0.3 + i) * 0.2, 0.05 + Math.sin(g.x * 0.35 + t * 1.6) * 0.08, g.z); g.m.scale.set(gs, gs * 0.3, gs); g.m.rotation.y = t * 0.2 + i; });
}

// ================= 5. FERNANDO DE NORONHA =================
export function criaNoronha() {
  const cena = new THREE.Scene(); cena.fog = new THREE.Fog(0xc8f0f0, 50, 200); cena.add(ceuGrad([[0, "#2a8ae8"], [0.45, "#a8e8f8"], [0.5, "#e8fff8"], [1, "#1a9a9a"]]));
  nuvens(cena, 8, 0xffffff, 30, 130, 9501);
  const fundo = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), mat(T(32, 32, (c) => { noise(c, 32, 32, [196, 180, 140], 22, 9502, 2); const R = rng(9503); c.fillStyle = "rgba(255,255,255,0.4)"; for (let i = 0; i < 30; i++) c.fillRect(R() * 32 | 0, R() * 32 | 0, 4, 1); }, [8, 8]))); fundo.rotation.x = -Math.PI / 2; fundo.position.y = -1.2; fundo.receiveShadow = true; cena.add(fundo);
  const M = mar(cena, 0x10b8b8, 220, 60, { amp: 0.06, transp: true, opacity: 0.72, emissive: 0x021a18 });
  // rochas escuras da piscina natural (anel)
  const rocha = mat(T(16, 16, (c) => { noise(c, 16, 16, [52, 50, 48], 24, 9504, 2); stains(c, 16, 16, "rgb(30,60,40)", 6, 9505, 0.4); }), 0xffffff, { flat: true }); const R = rng(9506);
  for (let i = 0; i < 22; i++) { const a = i / 22 * Math.PI * 2 + R() * 0.2, d = 5.5 + R() * 1.2; if (Math.sin(a) > 0.55) continue; const r = new THREE.Mesh(new THREE.IcosahedronGeometry(0.8 + R() * 0.9, 0), rocha); r.position.set(Math.cos(a) * d, -0.5 + R() * 0.6, Math.sin(a) * d - 1); r.scale.y = 0.7; r.rotation.set(R(), R(), R()); r.castShadow = r.receiveShadow = true; cena.add(r); }
  // Morro do Pico (genérico) ao fundo + morros verdes
  const pico = new THREE.Group(); pico.position.set(-14, 0, -60); cena.add(pico);
  const pg = new THREE.CylinderGeometry(1.5, 6, 30, 7, 4); { const p = pg.attributes.position; for (let i = 0; i < p.count; i++) p.setX(i, p.getX(i) + Math.sin(p.getY(i) * 0.2) * 1.2); pg.computeVertexNormals(); }
  const pm = new THREE.Mesh(pg, mat(T(8, 16, (c) => { noise(c, 8, 16, [110, 96, 80], 30, 9507, 1); }), 0xffffff, { flat: true })); pm.position.y = 14; pico.add(pm);
  for (let i = 0; i < 6; i++) { const m = new THREE.Mesh(new THREE.ConeGeometry(10 + R() * 8, 8 + R() * 6, 7), mat(null, i % 2 ? 0x3a8a3a : 0x4a9a3a, { flat: true })); m.position.set(-30 + i * 12, 2, -50 - R() * 10); cena.add(m); }
  // GOLFINHOS-ROTADORES (saltam girando)
  const GOLF = []; const golfM = mat(null, 0x6a7a8a, { emissive: 0x0a1018 }), barriga = mat(null, 0xd8dce0);
  for (let k = 0; k < 3; k++) { const g = new THREE.Group(); cena.add(g); esfera(0.4, 10, 7, golfM, 0, 0, 0, g, [0.55, 0.5, 2.0]); esfera(0.3, 8, 6, barriga, 0, -0.08, 0.1, g, [0.5, 0.35, 1.6]); const bico = cyl(0.05, 0.09, 0.3, 6, golfM, 0, -0.02, 0.9, g); bico.rotation.x = Math.PI / 2;
    const dor = new THREE.Mesh(new THREE.ConeGeometry(0.12, 0.3, 4), golfM); dor.position.set(0, 0.28, -0.1); dor.rotation.x = -0.4; g.add(dor); const cauda = box(0.6, 0.04, 0.2, golfM, 0, 0, -0.85, g);
    for (const s of [-1, 1]) { const n2 = box(0.3, 0.03, 0.12, golfM, s * 0.25, -0.1, 0.3, g); n2.rotation.z = s * 0.4; esfera(0.03, 5, 4, mat(null, 0x101010), s * 0.14, 0.06, 0.62, g); }
    GOLF.push({ g, f: k * 1.3, x: -4 + k * 3.5, z: -14 - k * 3 }); sombraTudo(g); }
  // TARTARUGA-VERDE de óculos escuros (joinha, fala)
  const tart = new THREE.Group(); cena.add(tart); const casco = mat(T(16, 16, (c) => { c.fillStyle = "#4a6a2a"; c.fillRect(0, 0, 16, 16); c.strokeStyle = "#2a3a14"; for (let y = 0; y < 16; y += 5) for (let x = (y / 5 % 2) * 3; x < 16; x += 6) { c.beginPath(); for (let k = 0; k < 6; k++) c.lineTo(x + 3 + Math.cos(k * 1.05) * 3, y + 3 + Math.sin(k * 1.05) * 3); c.closePath(); c.stroke(); } }), 0xffffff, { flat: true });
  esfera(0.55, 10, 6, casco, 0, 0.1, 0, tart, [1, 0.42, 1.25]); esfera(0.5, 10, 4, mat(null, 0xd8c890), 0, 0.02, 0, tart, [0.95, 0.2, 1.15]);
  const pele = mat(null, 0x6a8a4a); const cab = new THREE.Group(); cab.position.set(0, 0.12, 0.72); tart.add(cab); esfera(0.18, 8, 6, pele, 0, 0, 0.05, cab, [1, 0.85, 1.2]);
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.CircleGeometry(0.06, 8), basico(0x101018)); l.position.set(s * 0.075, 0.06, 0.24); cab.add(l); } box(0.24, 0.02, 0.02, mat(null, 0x101010), 0, 0.08, 0.23, cab);
  const bocaT = box(0.1, 0.01, 0.02, mat(null, 0x2a1a10), 0, -0.05, 0.24, cab);
  const NAD = []; for (const [x, z, s] of [[0.55, 0.35, 1], [-0.55, 0.35, -1], [0.4, -0.5, 1], [-0.4, -0.5, -1]]) { const p = new THREE.Group(); p.position.set(x, 0.05, z); tart.add(p); esfera(0.22, 6, 4, pele, s * 0.15, 0, 0, p, [1.3, 0.15, 0.55]); NAD.push({ p, s }); }
  sombraTudo(tart);
  // GOTA verde + bolhas de "bicarbonato" (op.gota, op.neutraliza)
  const gota = new THREE.Group(); cena.add(gota); esfera(0.12, 8, 6, VOM, 0, 0, 0, gota); const pg2 = new THREE.Mesh(new THREE.ConeGeometry(0.085, 0.16, 8), VOM); pg2.position.y = 0.13; gota.add(pg2);
  const BOL = Array.from({ length: 24 }, () => { const b = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.04, 0.04), basico(0xffffff, 0.85)); cena.add(b); return b; });
  cena.add(new THREE.HemisphereLight(0xe0ffff, 0x30a090, 0.85));
  const sol = new THREE.DirectionalLight(0xfffae8, 2.8); sol.position.set(6, 14, 8); cena.add(sol); sol.castShadow = true; sol.shadow.mapSize.set(1024, 1024); Object.assign(sol.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8 });
  const rostoL = new THREE.PointLight(0xfff0e0, 0.6, 5, 1.5); cena.add(rostoL);
  const P = { gota: V3(0, -0.5, 0), tartaruga: V3(1.5, -0.12, 1.6) };
  const CAMS = { plongee: [V3(0.5, 7.5, 3.5), V3(0, -0.8, -0.5), 50], gota: [V3(0.3, 0.6, 1.0), V3(0, -0.45, 0), 40], golfinho: [V3(3, 1.0, -6), V3(-0.5, 1.8, -15), 50], linha: [V3(2.0, 0.05, 3.6), V3(1.5, -0.05, 1.6), 42], tartaruga: [V3(2.1, 0.4, 3.9), V3(1.5, 0.0, 1.6), 40], geral: [V3(6, 3, 8), V3(-2, 1, -10), 50] };
  return { cena, M, GOLF, tart, cab, NAD, bocaT, gota, BOL, rostoL, P, CAMS };
}
export function quadroNoronha(C, t, op = {}) {
  ondas(C.M, t, 1);
  const gk = op.golfinhos ?? 1; C.GOLF.forEach((G, k) => { const per = 2.4, u = ((t + G.f) % per) / per; const y = gk > 0 ? Math.sin(u * Math.PI) * 3.2 - 0.6 : -3; G.g.position.set(G.x + u * 5, y, G.z); G.g.rotation.set(-Math.cos(u * Math.PI) * 0.9, -Math.PI / 2, 0); G.g.rotateZ(u * Math.PI * 4); });
  const T0 = C.P.tartaruga; C.tart.position.set(T0.x + Math.sin(t * 0.4) * 0.1, T0.y + Math.sin(t * 1.4) * 0.03, T0.z); C.tart.rotation.set(Math.sin(t * 1.2) * 0.04, -0.4 + Math.sin(t * 0.3) * 0.1, 0);
  const jo = op.joinha ?? 0; C.NAD.forEach(({ p, s }, i) => { p.rotation.z = i === 0 ? -jo * 1.6 + Math.sin(t * 2) * 0.1 : s * Math.sin(t * 2 + i) * 0.2; p.rotation.y = i === 0 ? -jo * 0.5 : 0; });
  C.bocaT.scale.y = 1 + (op.fala ?? 0) * 6;
  const gt = op.gota ?? 0, nz = op.neutraliza ?? 0; C.gota.visible = gt > 0; C.gota.position.copy(C.P.gota).add(V3(0, Math.sin(t * 2) * 0.02, 0)); C.gota.scale.setScalar(gt * (1 - nz)); C.gota.rotation.y = t;
  C.BOL.forEach((b, i) => { if (gt <= 0 || nz <= 0) { b.visible = false; return; } b.visible = true; const k = (t * 0.6 + i / 24) % 1, a = i * 2.4 + t * 2, r = 0.25 * (1 - k * 0.5); b.position.copy(C.P.gota).add(V3(Math.cos(a) * r, k * 0.6 - 0.1, Math.sin(a) * r)); b.scale.setScalar((1 - k) * 1.3 * Math.min(1, nz * 2)); });
}

// ================= 6. PLATAFORMA DE PETRÓLEO (genérica) =================
export function criaPlataforma() {
  const cena = new THREE.Scene(); const FOG_AR = 0xe89060, FOG_AGUA = 0x0a3a4a; cena.fog = new THREE.Fog(FOG_AR, 40, 220);
  cena.add(ceuGrad([[0, "#4a3a7a"], [0.3, "#e06a5a"], [0.46, "#ff9a3a"], [0.5, "#ffd080"], [0.52, "#0f4a5a"], [1, "#04202a"]]));
  esfera(12, 16, 10, basico(0xffc070, 1, { fog: false }), 40, 10, -220, cena);
  const M = mar(cena, 0x0f4a5a, 260, 50, { amp: 0.25, transp: true, opacity: 0.85, emissive: 0x061a20 });
  const plat = new THREE.Group(); plat.position.set(0, 0, -18); cena.add(plat);
  const aco = mat(null, 0x8a8a84, { emissive: 0x101010 }), amarelo = mat(null, 0xe0b020, { emissive: 0x201800 }), verm = mat(null, 0xc83a2a);
  for (const [x, z] of [[-5, -4], [5, -4], [-5, 4], [5, 4]]) { cyl(0.7, 0.9, 26, 8, amarelo, x, -6, z, plat); }
  box(13, 1.2, 11, aco, 0, 7.5, 0, plat); box(12, 0.8, 10, mat(null, 0x6a6a64), 0, 10.5, 0, plat);
  for (const [x, y, z, w, h, d, m] of [[-3, 12.5, -2, 5, 3, 4, mat(null, 0xe8e4dc)], [3.5, 12, 2.5, 4, 2.2, 4, verm], [-3.5, 15, -2, 3, 2, 3, mat(null, 0xe8e4dc)]]) box(w, h, d, m, x, y, z, plat);
  const torre = new THREE.Group(); torre.position.set(2.5, 11, -2); plat.add(torre);     // torre de perfuração treliçada
  for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + Math.PI / 4; const l = cyl(0.08, 0.08, 12, 4, aco, Math.cos(a) * 1.2, 6, Math.sin(a) * 1.2, torre); l.rotation.set(Math.sin(a) * 0.08, 0, -Math.cos(a) * 0.08); }
  for (let y = 1; y < 12; y += 1.5) { const s = 1.2 * (1 - y / 15); box(s * 1.6, 0.06, 0.06, aco, 0, y, s * 0.8, torre); box(s * 1.6, 0.06, 0.06, aco, 0, y, -s * 0.8, torre); box(0.06, 0.06, s * 1.6, aco, s * 0.8, y, 0, torre); box(0.06, 0.06, s * 1.6, aco, -s * 0.8, y, 0, torre); }
  const heli = new THREE.Group(); heli.position.set(-5, 13.8, 3.5); plat.add(heli); cyl(2.4, 2.4, 0.2, 10, mat(null, 0x2a6a3a), 0, 0, 0, heli);
  const H = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ transparent: true, map: T(16, 16, (c) => { c.clearRect(0, 0, 16, 16); c.fillStyle = "#ffffff"; c.fillRect(4, 3, 2, 10); c.fillRect(10, 3, 2, 10); c.fillRect(4, 7, 8, 2); }) })); H.rotation.x = -Math.PI / 2; H.position.y = 0.11; heli.add(H);
  const lanca = cyl(0.12, 0.12, 9, 4, amarelo, 7, 13, 0, plat); lanca.rotation.z = -1.0;       // guindaste
  const flare = cyl(0.25, 0.25, 9, 6, aco, -6.5, 14, -4, plat); flare.rotation.z = 0.5; const chama = new THREE.Mesh(new THREE.ConeGeometry(0.6, 2.2, 6), basico(0xffa020, 0.9, { add: true })); chama.position.set(-9, 18.2, -4); plat.add(chama);
  const luzes = []; for (let i = 0; i < 8; i++) luzes.push(esfera(0.12, 5, 4, basico(0xfff0a0), -6 + i * 1.7, 8.3, 5.6, plat));
  sombraTudo(plat); chama.castShadow = false;
  // fumaça cinza
  const FUM = Array.from({ length: 16 }, () => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), new THREE.MeshLambertMaterial({ color: 0x8a8a90, transparent: true, opacity: 0.6, flatShading: true, depthWrite: false })); cena.add(m); return m; });
  // CO2 afundando (bolinhas com rótulo)
  const co2T = T(32, 16, (c) => { c.fillStyle = "#c8d0d8"; c.fillRect(0, 0, 32, 16); c.fillStyle = "#1a2a3a"; c.font = "bold 10px monospace"; c.fillText("CO2", 6, 12); });
  const CO2 = Array.from({ length: 12 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: co2T })); s.scale.set(0.9, 0.45, 1); cena.add(s); return s; });
  // EMBAIXO D'ÁGUA: corais e concha se dissolvendo (op.dissolve)
  const fundoMar = new THREE.Group(); fundoMar.position.set(0, -9, 6); cena.add(fundoMar);
  const areia = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), mat(T(16, 16, (c) => noise(c, 16, 16, [150, 140, 110], 22, 9601, 2)), 0xffffff)); areia.rotation.x = -Math.PI / 2; fundoMar.add(areia);
  const R = rng(9602); const CORAIS = [];
  for (let i = 0; i < 9; i++) { const c = new THREE.Group(); c.position.set((R() - 0.5) * 6, 0, (R() - 0.5) * 4); fundoMar.add(c); const cm = mat(null, [0xff6a8a, 0xff9a3a, 0xc84ac8, 0xffd040][i % 4], { emissive: 0x200810, solo: 1 });
    for (let k = 0; k < 5; k++) { const g = cyl(0.05, 0.09, 0.6 + R() * 0.6, 5, cm, 0, 0.35, 0, c); g.rotation.set((R() - 0.5) * 1.2, 0, (R() - 0.5) * 1.2); g.position.set((R() - 0.5) * 0.3, 0.3, (R() - 0.5) * 0.3); esfera(0.08, 5, 4, cm, 0, 0.35, 0, g); }
    CORAIS.push({ c, cm, cor: cm.color.clone() }); }
  const concha = new THREE.Group(); concha.position.set(0.3, 0.15, 1.6); fundoMar.add(concha); const conM = mat(T(16, 16, (c) => { c.fillStyle = "#f0d8c0"; c.fillRect(0, 0, 16, 16); c.fillStyle = "#c88a6a"; for (let x = 0; x < 16; x += 3) c.fillRect(x, 0, 1, 16); }), 0xffffff, { solo: 1, transp: true });
  const cg = new THREE.SphereGeometry(0.35, 12, 6, 0, Math.PI * 2, 0, Math.PI / 2); const cMesh = new THREE.Mesh(cg, conM); cMesh.scale.set(1, 0.45, 1); concha.add(cMesh);
  const BOLHAS = Array.from({ length: 16 }, () => esfera(0.04, 5, 4, basico(0xd8f8ff, 0.7), 0, -50, 0, cena));
  cena.add(new THREE.HemisphereLight(0xffc8a0, 0x0a3040, 1.0));
  const sol = new THREE.DirectionalLight(0xffa860, 2.6); sol.position.set(20, 14, -30); cena.add(sol); sol.castShadow = true; sol.shadow.mapSize.set(1024, 1024); Object.assign(sol.shadow.camera, { left: -15, right: 15, top: 20, bottom: -15, far: 120 });
  const lanterna = new THREE.PointLight(0x80e0ff, 0, 10, 1.3); cena.add(lanterna);
  const P = { plataforma: plat.position.clone(), concha: V3(0.3, -8.85, 7.6) };
  const CAMS = { drone: [V3(22, 10, 8), V3(0, 7, -18), 45], mar: [V3(4, 0.6, 10), V3(0, 4, -18), 50], fundo: [V3(1.4, -8.2, 10.4), V3(0.2, -8.7, 7.2), 45], concha: [V3(0.8, -8.5, 8.6), V3(0.3, -8.85, 7.6), 38] };
  return { cena, M, plat, chama, luzes, FUM, CO2, CORAIS, concha, conM, BOLHAS, lanterna, FOG_AR, FOG_AGUA, P, CAMS, fundoMar };
}
// op: { dissolve 0..1, submerso: bool (câmera embaixo d'água: névoa azul), co2: 0..1, drone: ângulo extra }
export function quadroPlataforma(C, t, op = {}) {
  ondas(C.M, t, 1); C.chama.scale.set(1 + Math.sin(t * 20) * 0.15, 1 + Math.sin(t * 13) * 0.25, 1); C.luzes.forEach((l, i) => l.material.color.setHex(Math.sin(t * 3 + i) > 0 ? 0xfff0a0 : 0x806020));
  const sub = !!op.submerso; C.cena.fog.color.setHex(sub ? C.FOG_AGUA : C.FOG_AR); C.cena.fog.near = sub ? 1 : 40; C.cena.fog.far = sub ? 16 : 220; C.lanterna.intensity = sub ? 3 : 0; if (sub) C.lanterna.position.set(0.5, -7, 9);
  C.FUM.forEach((f, i) => { const k = (t * 0.12 + i / 16) % 1; f.position.set(C.plat.position.x - 3.5 + k * 6 + Math.sin(i) * 1.5, 17 + k * 18, C.plat.position.z - 2 + Math.cos(i * 2) * 1.5); f.scale.setScalar(1 + k * 4); f.material.opacity = 0.6 * (1 - k); });
  const co = op.co2 ?? 1; C.CO2.forEach((s, i) => { const k = (t * 0.15 + i / 12) % 1; s.visible = co > 0; s.position.set(-4 + (i % 6) * 1.6 + Math.sin(t + i) * 0.3, 1 - k * 9, 2 + Math.floor(i / 6) * 2.5); s.material.opacity = 1 - k * 0.5; });
  const d = op.dissolve ?? 0; C.CORAIS.forEach(({ c, cm, cor }, i) => { cm.color.copy(cor).lerp(new THREE.Color(0xf0f0e8), d); c.scale.setScalar(1 - d * 0.5 + Math.sin(t + i) * 0.01); });
  C.conM.opacity = 1 - d * 0.85; C.concha.scale.setScalar(1 - d * 0.4);
  C.BOLHAS.forEach((b, i) => { if (!sub || d <= 0) { b.position.y = -50; return; } const k = (t * 0.5 + i / 16) % 1; b.position.set(C.P.concha.x + Math.sin(i * 2.3) * 0.3, C.P.concha.y + k * 2, C.P.concha.z + Math.cos(i * 1.9) * 0.3); b.scale.setScalar(d); });
}

// ================= 7. LAJE · SÃO PAULO =================
export function criaLajeSP() {
  const cena = new THREE.Scene(); cena.fog = new THREE.Fog(0x8a9a80, 25, 140); cena.add(ceuGrad([[0, "#4a5a4a"], [0.35, "#7a8a6a"], [0.5, "#aab898"], [1, "#4a5040"]]));
  const R = rng(9701);
  const nuvemMar = nuvens(cena, 14, 0x7a8a62, 14, 90, 9702, 1.6); nuvemMar.position.z = -30;   // nuvem cinza-esverdeada chegando
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(300, 300), mat(null, 0x5a5a50)); chao.rotation.x = -Math.PI / 2; chao.position.y = -8; cena.add(chao);
  const bloco = mat(T(16, 16, (c) => { c.fillStyle = "#8a8a84"; c.fillRect(0, 0, 16, 16); const R2 = rng(9703); for (let y = 0; y < 16; y += 4) for (let x = (y / 4 % 2) * 4; x < 16; x += 8) { const k = R2() * 30 - 15; c.fillStyle = `rgb(${150 + k},${150 + k},${144 + k})`; c.fillRect(x, y, 7, 3); } }), 0xffffff);
  const reboco = mat(T(16, 16, (c) => { noise(c, 16, 16, [190, 184, 170], 18, 9704, 2); stains(c, 16, 16, "rgb(90,100,80)", 6, 9705, 0.3); }), 0xffffff);
  // a laje: piso de concreto, mureta de bloco, caixa d'água azul, antena, varal
  const laje = new THREE.Group(); cena.add(laje);
  boxM(9, 0.25, 8, reboco, 0, -0.125, 0, laje, 2); boxM(9, 7.8, 8, mat(T(16, 16, (c) => { noise(c, 16, 16, [200, 150, 120], 16, 9706, 2); c.fillStyle = "rgba(0,0,0,0.2)"; c.fillRect(4, 4, 5, 6); }), 0xffffff), 0, -4.15, 0, laje, 3);
  for (const [x, z, w, d] of [[0, -4, 9, 0.2], [-4.5, 0, 0.2, 8], [4.5, 1.5, 0.2, 5]]) boxM(w, 0.9, d, bloco, x, 0.45, z, laje, 1);
  const caixa = new THREE.Group(); caixa.position.set(-2.8, 0, -2.6); laje.add(caixa); box(1.4, 0.4, 1.4, bloco, 0, 0.2, 0, caixa);
  cyl(0.8, 0.65, 1.0, 16, mat(null, 0x2a6ad8, { emissive: 0x081840 }), 0, 0.9, 0, caixa); cyl(0.85, 0.85, 0.1, 16, mat(null, 0x2a6ad8), 0, 1.45, 0, caixa);
  const ant = new THREE.Group(); ant.position.set(3.5, 0, -3.3); laje.add(ant); const al = mat(null, 0xb8bcc0, { emissive: 0x202020 }); cyl(0.025, 0.025, 3.2, 5, al, 0, 1.6, 0, ant);
  for (let i = 0; i < 6; i++) { const e = cyl(0.01, 0.01, 1.0 - i * 0.1, 4, al, 0, 3.0, -0.6 + i * 0.24, ant); e.rotation.z = Math.PI / 2; }
  const pV = [V3(-3.8, 1.9, 1.2), V3(3.8, 1.9, 1.6)]; for (const p of pV) cyl(0.04, 0.04, 1.9, 5, mat(null, 0x7a7a74), p.x, 0.95, p.z, laje);
  const fio = new THREE.QuadraticBezierCurve3(pV[0], V3(0, 1.65, 1.4), pV[1]); laje.add(new THREE.Mesh(new THREE.TubeGeometry(fio, 16, 0.008, 3), mat(null, 0xe0e0e0)));
  const ROUPAS = []; [0xd82a2a, 0x2a8ad8, 0xffc838, 0x3aa04a, 0xff70a0, 0xffffff].forEach((cor, i) => { const k = 0.1 + i * 0.15; const p = fio.getPoint(k); const geo = new THREE.PlaneGeometry(0.55, 0.7, 4, 4); geo.translate(0, -0.35, 0);
    const m = new THREE.Mesh(geo, new THREE.MeshLambertMaterial({ color: cor, side: THREE.DoubleSide, map: T(8, 8, (c) => { c.fillStyle = "#ffffff"; c.fillRect(0, 0, 8, 8); c.fillStyle = "rgba(0,0,0,0.15)"; c.fillRect(0, 0, 8, 1); if (i % 2) { c.fillStyle = "rgba(255,255,255,0.6)"; c.fillRect(0, 3, 8, 1); } }) })); m.position.copy(p); m.castShadow = true; laje.add(m); m.userData = { base: geo.attributes.position.array.slice(), f: i }; ROUPAS.push(m); });
  sombraTudo(laje);
  // vizinhança de lajes (cubos com caixas d'água e telhas de amianto) + fios
  const corC = [0xc8a890, 0xa8b0a0, 0xd8c8a8, 0xb89880, 0x9aa0a8, 0xc8b8c0];
  for (let i = 0; i < 70; i++) { const a = R() * Math.PI * 2, d = 9 + R() * 45; const x = Math.cos(a) * d, z = Math.sin(a) * d; if (z > 6 && Math.abs(x) < 10) continue; const h = 3 + R() * 9, w = 4 + R() * 4;
    const b = box(w, h, w, mat(null, corC[i % 6], { flat: true }), x, -8 + h / 2, z, cena, false); b.receiveShadow = true;
    if (R() < 0.5) cyl(0.5, 0.45, 0.7, 8, mat(null, 0x2a6ad8), x + w * 0.2, -8 + h + 0.35, z, cena); else box(w, 0.15, w, mat(null, 0x9a9a94), x, -8 + h + 0.3, z, cena).rotation.x = 0.12; }
  for (const [a, b] of [[V3(4.2, 3.5, 4.2), V3(30, 2, -20)], [V3(-4, 3.2, 4), V3(-35, 1, -15)], [V3(0, 4, 5), V3(10, 3, -40)]]) { const m = a.clone().lerp(b, 0.5); m.y -= 2; cena.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, m, b), 20, 0.015, 3), mat(null, 0x1a1a1a))); }
  // CHUVA (LineSegments) op.chuva
  const NC = 900; const cp = new Float32Array(NC * 6); const cb = new Float32Array(NC * 3); for (let i = 0; i < NC; i++) { cb[i * 3] = (R() - 0.5) * 24; cb[i * 3 + 1] = R() * 14; cb[i * 3 + 2] = (R() - 0.5) * 24; }
  const cg = new THREE.BufferGeometry(); cg.setAttribute("position", new THREE.BufferAttribute(cp, 3)); const chuva = new THREE.LineSegments(cg, new THREE.LineBasicMaterial({ color: 0xc8e0e8, transparent: true, opacity: 0.55 })); cena.add(chuva);
  // DIAGRAMA DA EVAPORAÇÃO (longe, x=60): mar com a gosma verde que fica, gotinhas limpas brilhando subindo até a nuvem
  const evap = new THREE.Group(); evap.position.set(60, 0, 0); cena.add(evap);
  const marE = new THREE.Mesh(new THREE.CylinderGeometry(4, 4, 0.6, 16), mat(null, 0x0f4a5a, { emissive: 0x041820 })); marE.position.y = -0.3; evap.add(marE);
  const gosma = new THREE.Mesh(new THREE.IcosahedronGeometry(0.9, 1), VOM); gosma.scale.y = 0.3; gosma.position.y = 0.05; evap.add(gosma);
  const nuvE = new THREE.Group(); nuvE.position.y = 9; evap.add(nuvE); for (let k = 0; k < 5; k++) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(1.4, 0), mat(null, 0xe8eef0, { flat: true, emissive: 0x404040 })); b.position.set((k - 2) * 1.3, Math.sin(k) * 0.3, 0); b.scale.y = 0.6; nuvE.add(b); }
  const GOT = Array.from({ length: 30 }, () => { const m = esfera(0.08, 6, 4, basico(0xa8f0ff), 0, 0, 0, evap); return m; });
  const CHUVAE = Array.from({ length: 20 }, () => esfera(0.05, 5, 4, basico(0xc8f8ff), 0, 0, 0, evap, [0.6, 1.8, 0.6]));
  cena.add(new THREE.HemisphereLight(0xc8d8c0, 0x4a4a40, 1.2));
  const luz = new THREE.DirectionalLight(0xe8f0e0, 1.6); luz.position.set(6, 12, 8); cena.add(luz); luz.castShadow = true; luz.shadow.mapSize.set(1024, 1024); Object.assign(luz.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7 });
  const rostoL = new THREE.PointLight(0xfff0e0, 0.8, 5, 1.5); cena.add(rostoL);
  const P = { rosilene: { pos: V3(0.6, 0, 2.4), rot: Math.PI * 0.05 }, varal: fio.getPoint(0.5), caixa: V3(-2.8, 0, -2.6) };
  const CAMS = { contra: [V3(1.5, 0.4, 5.2), V3(-0.5, 3.0, -2), 55], rosilene: [V3(0.9, 1.55, 4.0), V3(0.6, 1.5, 2.4), 40], geral: [V3(6, 4, 8), V3(-1, 0.6, -1), 50], horizonte: [V3(0, 2.2, 4), V3(0, 6, -40), 50],
    evapora0: [V3(64, 1.2, 8), V3(60, 0.5, 0), 50], evapora1: [V3(64, 9.5, 9), V3(60, 8.5, 0), 50] };
  return { cena, laje, ROUPAS, chuva, cb, nuvemMar, evap, gosma, GOT, CHUVAE, rostoL, P, CAMS };
}
// op: { chuva 0..1, vento 1, evapora 0..1 }
export function quadroLajeSP(C, t, op = {}) {
  const v = op.vento ?? 1; C.ROUPAS.forEach((m) => { const p = m.geometry.attributes.position.array, b = m.userData.base; for (let i = 0; i < p.length; i += 3) { const k = -b[i + 1] / 0.7; p[i + 2] = b[i + 2] + Math.sin(t * 3 + m.userData.f + b[i] * 4) * 0.12 * k * v; } m.geometry.attributes.position.needsUpdate = true; m.geometry.computeVertexNormals(); });
  C.nuvemMar.position.z = -30 + Math.sin(t * 0.1) * 2; C.nuvemMar.rotation.y = t * 0.01;
  const ch = op.chuva ?? 0; C.chuva.visible = ch > 0; if (ch > 0) { const p = C.chuva.geometry.attributes.position.array; const n = Math.floor(p.length / 6 * ch); for (let i = 0; i < p.length / 6; i++) { const y = i < n ? ((C.cb[i * 3 + 1] - t * 9) % 14 + 14) % 14 - 1 : -100; p.set([C.cb[i * 3], y, C.cb[i * 3 + 2], C.cb[i * 3] + 0.03, y + 0.35, C.cb[i * 3 + 2]], i * 6); } C.chuva.geometry.attributes.position.needsUpdate = true; }
  const ev = op.evapora ?? 1; C.GOT.forEach((g, i) => { const k = (t * 0.25 + i / 30) % 1; g.visible = ev > 0; g.position.set(Math.sin(i * 2.3) * 2.5 * (1 - k * 0.6), 0.2 + k * 8.5, Math.cos(i * 1.7) * 1.5 * (1 - k * 0.6)); g.scale.setScalar(1 + Math.sin(t * 6 + i) * 0.2); });
  C.CHUVAE.forEach((g, i) => { const k = (t * 0.6 + i / 20) % 1; g.position.set(-3 + (i % 5) * 1.5, 8 - k * 8, -1 + Math.floor(i / 5) * 0.7); });
  C.gosma.rotation.y = t * 0.3; C.gosma.scale.set(1 + Math.sin(t * 2) * 0.05, 0.3, 1);
}

// pós (pos.js do xixi) na paleta do vômito
export function corAtl(pos, modo = "espaco") {
  const u = pos.fin.uniforms;
  u.tom.value = 0.3; u.desbota.value = 0.18; u.sat.value = 1.2; u.quente.value = 0.0; u.vin.value = 0.42; u.sharp.value = 0.35; u.ca.value = 2.0; u.barril.value = 0.08; u.vhs.value = 0.45; u.niveis.value = 26;
  u.onda.value = 0; u.psico.value = 0; u.whip.value = 0; u.flash.value = 0;
  u.sombraCor.value.set(0.06, 0.26, 0.3);        // sombras azul-petróleo
  u.luzCor.value.set(0.95, 0.98, 0.6);            // luzes amarelo-bile esverdeado
  if (modo === "espaco") { u.sombraCor.value.set(0.22, 0.1, 0.32); u.luzCor.value.set(0.95, 1.0, 0.75); }
  if (modo === "noronha") { u.luzCor.value.set(0.95, 1.0, 0.95); u.tom.value = 0.2; }
  if (modo === "campos" || modo === "sargacos") u.luzCor.value.set(1.0, 0.85, 0.6);
  if (modo === "laje") { u.sombraCor.value.set(0.12, 0.2, 0.14); u.luzCor.value.set(0.9, 1.0, 0.8); }
  pos.bloom.strength = 0.4;
}
