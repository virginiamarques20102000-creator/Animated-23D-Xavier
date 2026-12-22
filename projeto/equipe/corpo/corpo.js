// CORPO LOW POLY "PS1/PS2" — agente CORPO do canal Ciência Emo.
// Estilo da referência (equipe/referencias/corpo_ref1.jpg): membros RETOS, prismas de poucas faces que afinam do ombro
// ao pulso e da coxa ao tornozelo, emendados por SKINNING (nada de bolinha/cápsula nas juntas), cotovelo e joelho
// discretos, tronco com peito/cintura/quadril, mão "luva" com polegar, pés pequenos. Tudo é UMA SkinnedMesh (tronco,
// pescoço, braços, pernas, saia) com UMA textura pintada por código (dobras de roupa, costuras, regata, bermuda,
// vestido florido), filtro Nearest. Mãos e pés são peças rígidas presas no pulso/tornozelo.
//
// API (igual ao criaBoneco do ps1b/src/boneco.js — anima.js, rostolowpoly.js, fecharMao, segura, aplica funcionam):
//   const bon = criaCorpo({ pele, camisa, camisaTex, calca, sapato, largura, seed, ... })
//   bon.userData.J = { raiz, quadril, coluna, pescoco, cab, ombroe/d, cote/d, pulsoe/d, maoe/d, palmae/d, dedose/d,
//                      coxae/d, joelhoe/d, tornozeloe/d, pee/d, matRosto, rostos, pescocoMalha, malha, esqueleto }
//   Juntas são THREE.Bone (giram como antes: quaternion/rotation). Comprimentos iguais ao boneco antigo
//   (coxa 0,45, canela 0,445, quadril a 0,95 do chão) — os pés continuam no chão com aplicaPose().
// Opções novas:
//   altura (1 = 1,89 m; escala o boneco todo, use 0,9 pra baixinho), magro (0..1), barriga (0..1, tiozão),
//   feminino (cintura/quadril/busto), regata, mangaLonga, bermuda, calca:null (perna de fora), saia / vestido
//   (true ou cor), estampa ("florida" | "listrada" | null), corEstampa, chinelo (true ou cor da sola),
//   tenis, corRegata, rosto: {opções do criaRostoLowPoly} (já coloca o rosto low poly), facetado (sombra chapada).
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";
import { criaRostoLowPoly } from "../rosto/rostolowpoly.js";
export { fecharMao, segura, aplica, pose, mistura, andar, parado, SENTADO, POSE0 } from "../../ps1b/src/boneco.js";

// ------------------------------------------------------------------ utilidades
function rng(seed) { let s = (seed >>> 0) || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const rgbHex = (h) => [(h >> 16) & 255, (h >> 8) & 255, h & 255];
const cor = (c) => (Array.isArray(c) ? c : rgbHex(c));
const css = ([r, g, b], f = 1, a = 1) => `rgba(${clamp(r * f, 0, 255) | 0},${clamp(g * f, 0, 255) | 0},${clamp(b * f, 0, 255) | 0},${a})`;
const PI = Math.PI;
const interp = (T, x) => { if (x <= T[0][0]) return T[0][1]; for (let i = 1; i < T.length; i++) if (x <= T[i][0]) return lerp(T[i - 1][1], T[i][1], (x - T[i - 1][0]) / (T[i][0] - T[i - 1][0])); return T[T.length - 1][1]; };

// ------------------------------------------------------------------ atlas (256x256): onde cada parte fica
const AT = 256;
const REG = {
  tronco: { x: 0, y: 0, w: 128, h: 128, y0: 1.60, y1: 0.76 },      // altura do corpo -> linha
  braco: { x: 128, y: 0, w: 64, h: 128, d0: -0.07, d1: 0.62 },     // distância do ombro
  perna: { x: 192, y: 0, w: 64, h: 128, d0: -0.09, d1: 0.88 },     // distância do quadril
  pescoco: { x: 128, y: 128, w: 64, h: 32, y0: 1.72, y1: 1.48 },
  saia: { x: 0, y: 128, w: 128, h: 128, y0: 1.10, y1: 0.40 },
};
const cyT = (y) => REG.tronco.y + (REG.tronco.y0 - y) / (REG.tronco.y0 - REG.tronco.y1) * REG.tronco.h;
const cyB = (d) => REG.braco.y + (d - REG.braco.d0) / (REG.braco.d1 - REG.braco.d0) * REG.braco.h;
const cyP = (d) => REG.perna.y + (d - REG.perna.d0) / (REG.perna.d1 - REG.perna.d0) * REG.perna.h;
const cyN = (y) => REG.pescoco.y + (REG.pescoco.y0 - y) / (REG.pescoco.y0 - REG.pescoco.y1) * REG.pescoco.h;
const cyS = (y) => REG.saia.y + (REG.saia.y0 - y) / (REG.saia.y0 - REG.saia.y1) * REG.saia.h;

// ------------------------------------------------------------------ tubo (anéis horizontais na pose de amarração)
// aneis: [{ y, cx, cz, w (meia largura), f (fundo na frente), b (fundo atrás), cy (linha no atlas), p: [[osso, peso]...] | fn(x,z) }]
// n lados, e = expoente da superelipse (2 = elipse, maior = mais quadradão)
function tubo(aneis, n, reg, { e = 2.2, tampaCima = false, tampaBaixo = false, arco = null } = {}) {
  aneis = [...aneis].sort((a, b) => a.y - b.y);
  const pos = [], uv = [], si = [], sw = [], idx = [];
  const pesos = (A, x, z) => { const p = typeof A.p === "function" ? A.p(x, z) : A.p; const r = [0, 0, 0, 0], q = [0, 0, 0, 0]; let s = 0;
    p.slice(0, 4).forEach(([o, w], k) => { r[k] = o; q[k] = w; s += w; }); for (let k = 0; k < 4; k++) q[k] /= s || 1; si.push(...r); sw.push(...q); };
  const sp = (v) => Math.sign(v) * Math.abs(v) ** (2 / e);
  for (const A of aneis) for (let j = 0; j <= n; j++) {
    const th = arco ? lerp(arco[0], arco[1], j / n) : -PI + 2 * PI * j / n, s = Math.sin(th), c = Math.cos(th);
    const x = A.cx + A.w * sp(s), z = A.cz + (c > 0 ? A.f : A.b) * sp(c);
    pos.push(x, A.y, z); uv.push((reg.x + reg.w * j / n) / AT, 1 - A.cy / AT); pesos(A, x, z);
  }
  const N = n + 1;
  for (let i = 0; i < aneis.length - 1; i++) for (let j = 0; j < n; j++) {
    const a = i * N + j, b = a + 1, c = a + N, d = c + 1; idx.push(a, b, c, b, d, c);
  }
  const tampa = (A, i0, cima) => {
    const k = pos.length / 3; pos.push(A.cx, A.y + (cima ? A.tampa ?? 0.01 : -(A.tampa ?? 0.01)), A.cz); uv.push((reg.x + reg.w / 2) / AT, 1 - A.cy / AT); pesos(A, A.cx, A.cz);
    for (let j = 0; j < n; j++) cima ? idx.push(i0 + j, i0 + j + 1, k) : idx.push(i0 + j + 1, i0 + j, k);
  };
  if (tampaCima) tampa(aneis[aneis.length - 1], (aneis.length - 1) * N, true);
  if (tampaBaixo) tampa(aneis[0], 0, false);
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute("skinIndex", new THREE.Uint16BufferAttribute(si, 4));
  g.setAttribute("skinWeight", new THREE.Float32BufferAttribute(sw, 4));
  g.setIndex(idx); g.computeVertexNormals();
  const nr = g.attributes.normal;   // costura de UV: junta a normal da 1ª e da última coluna
  if (!arco) for (let i = 0; i < aneis.length; i++) { const a = i * N, b = a + n; const v = new THREE.Vector3().fromBufferAttribute(nr, a).add(new THREE.Vector3().fromBufferAttribute(nr, b)).normalize(); nr.setXYZ(a, v.x, v.y, v.z); nr.setXYZ(b, v.x, v.y, v.z); }
  return g;
}

// bola low poly presa num osso (preenche a dobra do cotovelo/joelho: com o membro reto fica escondida dentro)
function bola(c, rx, ry, rz, osso, u, cy) {
  const g = new THREE.SphereGeometry(1, 8, 5); g.scale(rx, ry, rz); g.translate(c.x, c.y, c.z);
  const n = g.attributes.position.count, uv = g.attributes.uv;
  for (let i = 0; i < n; i++) uv.setXY(i, u / AT, 1 - cy / AT);
  g.setAttribute("skinIndex", new THREE.Uint16BufferAttribute(new Array(n * 4).fill(0).map((_, k) => (k % 4 ? 0 : osso)), 4));
  g.setAttribute("skinWeight", new THREE.Float32BufferAttribute(new Array(n * 4).fill(0).map((_, k) => (k % 4 ? 0 : 1)), 4));
  return g;
}

// ------------------------------------------------------------------ pintura do atlas
function pintaAtlas(o, F) {
  const c = document.createElement("canvas"); c.width = c.height = AT; const g = c.getContext("2d");
  const R = rng(o.seed * 7 + 1);
  const pele = o.pele, sk = (f, a = 1) => css(pele, f, a);
  const ret = (x, y, w, h, s) => { g.fillStyle = s; g.fillRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h)); };
  // pele lisa com leve variação (sem xadrez: manchas grandes e suaves)
  const pinta = (x, y, w, h, base, amp, sd) => {
    ret(x, y, w, h, css(base)); const Rr = rng(sd);
    for (let i = 0; i < (w * h) / 40; i++) { const rr = 3 + Rr() * 8; const gr = g.createRadialGradient(0, 0, 0, 0, 0, rr); const k = 1 + (Rr() - 0.5) * amp; gr.addColorStop(0, css(base, k, 0.35)); gr.addColorStop(1, css(base, k, 0));
      g.save(); g.translate(x + Rr() * w, y + Rr() * h); g.fillStyle = gr; g.fillRect(-rr, -rr, 2 * rr, 2 * rr); g.restore(); }
  };
  const gradV = (x, y, w, h, c0, c1) => { const gr = g.createLinearGradient(0, y, 0, y + h); gr.addColorStop(0, c0); gr.addColorStop(1, c1); g.fillStyle = gr; g.fillRect(x, y, w, h); };
  const gradH = (x, y, w, h, stops) => { const gr = g.createLinearGradient(x, 0, x + w, 0); stops.forEach(([k, s]) => gr.addColorStop(k, s)); g.fillStyle = gr; g.fillRect(x, y, w, h); };
  // tecido: cor base + dobras (traços escuros diagonais com luz do lado)
  const tecido = (x, y, w, h, base, sd, dobras = 10, ang = 0.5) => {
    pinta(x, y, w, h, base, 0.08, sd); const Rr = rng(sd + 9);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    for (let i = 0; i < dobras; i++) {
      const px = x + Rr() * w, py = y + Rr() * h, L = 8 + Rr() * 18, a = ang + (Rr() - 0.5) * 0.9, dx = Math.cos(a) * L, dy = Math.sin(a) * L;
      g.lineCap = "round"; g.lineWidth = 2 + Rr() * 2; g.strokeStyle = css(base, 0.72, 0.45); g.beginPath(); g.moveTo(px, py); g.quadraticCurveTo(px + dx / 2 + 2, py + dy / 2, px + dx, py + dy); g.stroke();
      g.lineWidth = 1.2; g.strokeStyle = css(base, 1.18, 0.4); g.beginPath(); g.moveTo(px + 2, py - 1); g.quadraticCurveTo(px + dx / 2 + 4, py + dy / 2 - 1, px + dx + 2, py + dy - 1); g.stroke();
    }
    g.restore();
  };
  const estampa = (x, y, w, h, tipo, base, sd) => {
    if (!tipo) return; const Rr = rng(sd); const ce = cor(o.corEstampa ?? 0xf0e0a0);
    g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip();
    if (tipo === "florida") {
      const cores = [ce, [235, 235, 225], [230, 120, 150], [250, 200, 60]];
      for (let i = 0; i < (w * h) / 70; i++) {
        const fx = x + Rr() * w, fy = y + Rr() * h, r = 2 + Rr() * 1.6, cc = cores[(Rr() * cores.length) | 0];
        g.fillStyle = css([40, 110, 50], 1, 0.8); g.fillRect(fx + r, fy + 1, 3, 1.5);
        g.fillStyle = css(cc); for (let p = 0; p < 5; p++) { const a = p * 2 * PI / 5; g.beginPath(); g.arc(fx + Math.cos(a) * r * 0.75, fy + Math.sin(a) * r * 0.75, r * 0.55, 0, 2 * PI); g.fill(); }
        g.fillStyle = css([240, 200, 50]); g.fillRect(fx - 0.8, fy - 0.8, 1.6, 1.6);
      }
    } else if (tipo === "listrada") { for (let yy = y; yy < y + h; yy += 7) ret(x, yy, w, 3, css(ce, 1, 0.9)); }
    g.restore();
  };
  const costura = (x0, y0, x1, y1, base, tracejado = true) => { g.strokeStyle = css(base, 0.6, 0.9); g.lineWidth = 1; g.setLineDash(tracejado ? [2, 2] : []); g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); g.setLineDash([]); };
  const sombra = (x, y, w, h, a) => { gradV(x, y, w, h, `rgba(0,0,0,${a})`, "rgba(0,0,0,0)"); };

  const camisa = cor(o.vestido ? (o.vestido === true ? o.camisa : o.vestido) : o.regata ? (o.corRegata ?? o.camisa) : o.camisa);
  const calca = o.calca == null ? null : cor(o.calca);
  const T = REG.tronco, B = REG.braco, P = REG.perna;
  const cintura = F.cintura;                 // altura onde a camisa acaba (cós da calça)
  const xu = (u) => T.x + u * T.w;           // u: 0 costas, 0,25 lado direito, 0,5 frente, 0,75 lado esquerdo

  // ===== TRONCO
  pinta(T.x, T.y, T.w, T.h, pele, 0.07, o.seed + 1);
  // parte de baixo (calça/bermuda/short) ou pele (vestido cobre tudo)
  const corBaixo = calca ?? pele;
  if (calca) { tecido(T.x, cyT(cintura), T.w, T.y + T.h - cyT(cintura), calca, o.seed + 2, 8, 1.3); }
  // camisa / regata / vestido
  const yTopo = cyT(1.62), yBaixo = o.vestido ? T.y + T.h : cyT(cintura - 0.02);
  if (o.camisaTex?.image) g.drawImage(o.camisaTex.image, T.x, yTopo, T.w, yBaixo - yTopo);
  else { tecido(T.x, yTopo, T.w, yBaixo - yTopo, camisa, o.seed + 3, o.regata ? 6 : 12, 0.35); estampa(T.x, yTopo, T.w, yBaixo - yTopo, o.estampa, camisa, o.seed + 4); }
  // volume pintado: lados e costas mais escuros, sombra embaixo do peito/barriga, luz no peito
  gradH(T.x, T.y, T.w, T.h, [[0, "rgba(0,0,0,0.22)"], [0.2, "rgba(0,0,0,0.12)"], [0.27, "rgba(0,0,0,0.2)"], [0.4, "rgba(0,0,0,0)"], [0.6, "rgba(0,0,0,0)"], [0.73, "rgba(0,0,0,0.2)"], [0.8, "rgba(0,0,0,0.12)"], [1, "rgba(0,0,0,0.22)"]]);
  { const gr = g.createRadialGradient(xu(0.5), cyT(1.38), 2, xu(0.5), cyT(1.38), 26); gr.addColorStop(0, "rgba(255,255,255,0.12)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(T.x, T.y, T.w, T.h); }
  if (F.busto > 0) sombra(xu(0.36), cyT(1.29), T.w * 0.28, 5, 0.25 * F.busto);
  else sombra(xu(0.4), cyT(1.30), T.w * 0.2, 4, 0.12);
  if (F.barriga > 0.05) { // barrigão: luz em cima, sombra forte embaixo
    const gr = g.createRadialGradient(xu(0.5), cyT(1.2), 2, xu(0.5), cyT(1.16), 30); gr.addColorStop(0, "rgba(255,255,255,0.14)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(T.x, T.y, T.w, T.h);
  }
  // gola / decote
  if (o.regata) {
    // cavas da regata (pele nos lados de cima) e decote fundo
    for (const u of [0.25, 0.75]) { g.fillStyle = sk(1); g.beginPath(); g.ellipse(xu(u), cyT(1.56), T.w * 0.085, cyT(1.30) - cyT(1.56), 0, 0, 2 * PI); g.fill();
      g.strokeStyle = css(camisa, 0.75); g.lineWidth = 1.5; g.beginPath(); g.ellipse(xu(u), cyT(1.56), T.w * 0.085, cyT(1.30) - cyT(1.56), 0, 0, 2 * PI); g.stroke(); }
    g.fillStyle = sk(1); g.beginPath(); g.ellipse(xu(0.5), cyT(1.6), T.w * 0.12, cyT(1.42) - cyT(1.6), 0, 0, 2 * PI); g.fill();
    g.strokeStyle = css(camisa, 0.75); g.lineWidth = 1.5; g.beginPath(); g.ellipse(xu(0.5), cyT(1.6), T.w * 0.12, cyT(1.42) - cyT(1.6), 0, 0, 2 * PI); g.stroke();
    g.fillStyle = sk(1); g.beginPath(); g.ellipse(xu(0), cyT(1.6), T.w * 0.1, cyT(1.5) - cyT(1.6), 0, 0, 2 * PI); g.fill(); g.beginPath(); g.ellipse(xu(1), cyT(1.6), T.w * 0.1, cyT(1.5) - cyT(1.6), 0, 0, 2 * PI); g.fill();
    // pelo no peito do tiozão
    if (o.peludo !== false && !F.busto) { const Rr = rng(o.seed + 31); for (let i = 0; i < 60; i++) { g.fillStyle = css(o.corPelo ?? [40, 30, 25], 1, 0.55); g.fillRect(xu(0.5) + (Rr() - 0.5) * 22, cyT(1.55) + Rr() * (cyT(1.44) - cyT(1.55)), 1, 1); } }
    // barriga escapando pra fora da regata (tiozão)
    if (F.barriga > 0.45) {
      const yb = cyT(cintura + 0.07);
      g.fillStyle = sk(1); g.beginPath(); g.ellipse(xu(0.5), cyT(cintura - 0.01), T.w * 0.17, cyT(cintura - 0.01) - yb + 2, 0, PI, 2 * PI); g.fill();
      g.fillRect(xu(0.33), cyT(cintura + 0.002), T.w * 0.34, cyT(cintura - 0.03) - cyT(cintura + 0.002));
      g.strokeStyle = css(camisa, 0.78); g.lineWidth = 2; g.beginPath(); g.ellipse(xu(0.5), cyT(cintura - 0.01), T.w * 0.17, cyT(cintura - 0.01) - yb + 2, 0, PI, 2 * PI); g.stroke();
      g.fillStyle = sk(0.55); g.fillRect(xu(0.5) - 1, cyT(cintura + 0.015), 2, 3);        // umbigo
      sombra(xu(0.33), cyT(cintura - 0.01), T.w * 0.34, 4, 0.35);
    }
    // sujeira de molho na regata
    if (o.mancha !== false) { g.fillStyle = "rgba(150,90,30,0.45)"; g.fillRect(xu(0.56), cyT(1.3), 3, 4); g.fillRect(xu(0.44), cyT(1.22), 4, 3); g.fillRect(xu(0.47), cyT(1.18), 2, 2); }
  } else if (o.jaleco) {
    // JALECO aberto na frente: camisa escura por dentro + gravata, lapelas, gola, bolso do peito
    const dentro = cor(o.corCamisaDentro ?? 0x16141a), grav = cor(o.gravata ?? 0x5a1890), cx0 = xu(0.5);
    const larg = (y) => y > 1.45 ? 6 : y > 1.3 ? lerp(9, 6, (y - 1.3) / 0.15) : lerp(10, 9, (1.3 - y) / 0.3);
    g.fillStyle = css(dentro); g.beginPath(); g.moveTo(cx0 - larg(1.62), cyT(1.62));
    for (const y of [1.45, 1.3, cintura - 0.02]) g.lineTo(cx0 - larg(y), cyT(y));
    for (const y of [cintura - 0.02, 1.3, 1.45, 1.62]) g.lineTo(cx0 + larg(y), cyT(y)); g.fill();
    const Rr = rng(o.seed + 51); for (let i = 0; i < 30; i++) { g.fillStyle = css(dentro, 1.6, 0.25); g.fillRect(cx0 + (Rr() - 0.5) * 16, cyT(1.6) + Rr() * (cyT(cintura) - cyT(1.6)), 1, 3); }
    g.fillStyle = css(grav); g.beginPath(); g.moveTo(cx0 - 2.5, cyT(1.585)); g.lineTo(cx0 + 2.5, cyT(1.585)); g.lineTo(cx0 + 1.5, cyT(1.56)); g.lineTo(cx0 + 3, cyT(1.2)); g.lineTo(cx0, cyT(1.16)); g.lineTo(cx0 - 3, cyT(1.2)); g.lineTo(cx0 - 1.5, cyT(1.56)); g.fill();
    g.fillStyle = css(grav, 0.6); g.fillRect(cx0 - 2, cyT(1.585), 4, 2); g.fillRect(cx0 - 0.5, cyT(1.55), 1, cyT(1.2) - cyT(1.55));
    if (o.caveira !== false) { g.fillStyle = css([230, 226, 220]); g.fillRect(cx0 - 2, cyT(1.4), 4, 3); g.fillRect(cx0 - 1, cyT(1.4) + 3, 2, 1); g.fillStyle = css(grav); g.fillRect(cx0 - 1, cyT(1.4) + 1, 1, 1); g.fillRect(cx0 + 1, cyT(1.4) + 1, 1, 1); }
    for (const sx of [-1, 1]) {
      g.fillStyle = css(camisa, 0.86); g.beginPath(); g.moveTo(cx0 + sx * 6, cyT(1.6)); g.lineTo(cx0 + sx * 17, cyT(1.43)); g.lineTo(cx0 + sx * 9, cyT(1.29)); g.lineTo(cx0 + sx * 6, cyT(1.45)); g.fill();
      g.strokeStyle = css(camisa, 0.62); g.lineWidth = 1; g.beginPath(); g.moveTo(cx0 + sx * 6, cyT(1.6)); g.lineTo(cx0 + sx * 17, cyT(1.43)); g.lineTo(cx0 + sx * 9, cyT(1.29)); g.stroke();
      g.beginPath(); g.moveTo(cx0 + sx * 9.5, cyT(1.29)); g.lineTo(cx0 + sx * 10.5, cyT(cintura - 0.02)); g.stroke();
    }
    ret(T.x, cyT(1.62), xu(0.42) - T.x, 3, css(camisa, 0.8)); ret(xu(0.58), cyT(1.62), T.x + T.w - xu(0.58), 3, css(camisa, 0.8));
    g.strokeStyle = css(camisa, 0.6); g.strokeRect(xu(0.62), cyT(1.37), 10, 8);
    costura(xu(0.25), yTopo, xu(0.25), yBaixo, camisa); costura(xu(0.75), yTopo, xu(0.75), yBaixo, camisa); costura(xu(0), yTopo, xu(0), yBaixo, camisa, false);
  } else if (o.vestido) {
    g.fillStyle = sk(1); g.beginPath(); g.ellipse(xu(0.5), cyT(1.62), T.w * 0.1, cyT(1.47) - cyT(1.62), 0, 0, 2 * PI); g.fill();
    g.strokeStyle = css(camisa, 0.6); g.lineWidth = 2; g.beginPath(); g.ellipse(xu(0.5), cyT(1.62), T.w * 0.1, cyT(1.47) - cyT(1.62), 0, 0, 2 * PI); g.stroke();
    // faixa / cinto na cintura
    ret(T.x, cyT(1.08), T.w, 3, css(cor(o.corCinto ?? 0x6a2a20)));
  } else {
    // camiseta: gola redonda com ribana
    g.strokeStyle = css(camisa, 0.7); g.lineWidth = 2; g.beginPath(); g.ellipse(xu(0.5), cyT(1.62), T.w * 0.075, cyT(1.53) - cyT(1.62), 0, 0, 2 * PI); g.stroke();
    // costuras laterais e barra
    costura(xu(0.25), yTopo, xu(0.25), yBaixo, camisa); costura(xu(0.75), yTopo, xu(0.75), yBaixo, camisa);
    if (o.mancha) { g.fillStyle = "rgba(90,50,20,0.5)"; g.fillRect(xu(0.56), cyT(1.3), 3, 4); }
  }
  // cós da calça/bermuda: cinto, passadores, braguilha, bolsos
  if (calca && !o.vestido && !o.jaleco) {
    const yc = cyT(cintura);
    ret(T.x, yc, T.w, 3, css(calca, 0.7)); costura(T.x, yc + 4, T.x + T.w, yc + 4, calca);
    if (o.cinto !== false && !o.bermuda) ret(T.x, yc, T.w, 3, css([50, 35, 25]));
    costura(xu(0.5) + 3, yc + 4, xu(0.5) + 3, cyT(0.83), calca, false);          // braguilha
    for (const u of [0.36, 0.64]) { g.strokeStyle = css(calca, 0.6); g.lineWidth = 1; g.beginPath(); g.moveTo(xu(u) + (u < 0.5 ? -4 : 4), yc + 3); g.quadraticCurveTo(xu(u), yc + 8, xu(u) + (u < 0.5 ? 6 : -6), yc + 13); g.stroke(); }
    for (const u of [0.1, 0.9]) { g.strokeStyle = css(calca, 0.6); g.strokeRect(xu(u) - 5, yc + 6, 10, 10); }   // bolsos de trás
    sombra(T.x, yc, T.w, 5, 0.25);
  }
  // ===== BRAÇO (mesmo pedaço serve pros dois lados)
  pinta(B.x, B.y, B.w, B.h, pele, 0.07, o.seed + 5);
  gradH(B.x, B.y, B.w, B.h, [[0, "rgba(0,0,0,0.2)"], [0.5, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0.2)"]]);
  g.fillStyle = "rgba(0,0,0,0.13)"; g.fillRect(B.x + B.w * 0.35, cyB(0.27), B.w * 0.3, 3);   // dobra do cotovelo
  const manga = F.manga;
  if (manga > 0) {
    const ym = cyB(manga);
    if (o.camisaTex?.image) g.drawImage(o.camisaTex.image, 0, 0, 16, 16, B.x, B.y, B.w, ym - B.y);
    else { tecido(B.x, B.y, B.w, ym - B.y, camisa, o.seed + 6, 4, 1.2); estampa(B.x, B.y, B.w, ym - B.y, o.estampa, camisa, o.seed + 7); }
    gradH(B.x, B.y, B.w, ym - B.y, [[0, "rgba(0,0,0,0.18)"], [0.5, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0.18)"]]);
    ret(B.x, ym - 3, B.w, 1, css(camisa, 0.65)); costura(B.x, ym - 5, B.x + B.w, ym - 5, camisa);
  }
  // ===== PERNA
  pinta(P.x, P.y, P.w, P.h, pele, 0.07, o.seed + 8);
  if (o.pelos !== false && !F.feminino) { const Rr = rng(o.seed + 41); for (let i = 0; i < 160; i++) { g.fillStyle = css(o.corPelo ?? [50, 36, 28], 1, 0.35); g.fillRect(P.x + Rr() * P.w, cyP(0.5) + Rr() * (cyP(0.86) - cyP(0.5)), 1, 1); } }
  gradH(P.x, P.y, P.w, P.h, [[0, "rgba(0,0,0,0.22)"], [0.5, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0.22)"]]);
  g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(P.x, cyP(0.47), P.w * 0.3, 3); g.fillRect(P.x + P.w * 0.7, cyP(0.47), P.w * 0.3, 3);   // dobra atrás do joelho
  if (calca && !o.vestido) {
    const barra = o.bermuda ? F.barraBermuda : 0.86, yb = cyP(barra);
    tecido(P.x, P.y, P.w, yb - P.y, calca, o.seed + 9, o.bermuda ? 6 : 12, 1.4);
    gradH(P.x, P.y, P.w, yb - P.y, [[0, "rgba(0,0,0,0.22)"], [0.5, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0.22)"]]);
    costura(P.x + P.w * 0.25, P.y, P.x + P.w * 0.25, yb, calca); costura(P.x + P.w * 0.75, P.y, P.x + P.w * 0.75, yb, calca);   // costuras laterais
    ret(P.x, yb - 3, P.w, 3, css(calca, 0.8)); costura(P.x, yb - 5, P.x + P.w, yb - 5, calca);
    if (!o.bermuda) { g.fillStyle = "rgba(0,0,0,0.15)"; for (const d of [0.44, 0.5]) g.fillRect(P.x + P.w * 0.3, cyP(d), P.w * 0.4, 2); }    // vincos no joelho
    else { g.strokeStyle = css(calca, 0.6); g.strokeRect(P.x + P.w * 0.78, cyP(0.14), 9, 11); }                                              // bolso lateral
  }
  // ===== PESCOÇO
  const N = REG.pescoco; pinta(N.x, N.y, N.w, N.h, pele, 0.05, o.seed + 10);
  gradV(N.x, N.y, N.w, N.h, "rgba(0,0,0,0.35)", "rgba(0,0,0,0.05)");                  // sombra do queixo
  // ===== SAIA / VESTIDO
  const S = REG.saia;
  if (F.saia) { const cs = cor(F.saia); tecido(S.x, S.y, S.w, S.h, cs, o.seed + 11, 10, 1.45); if (o.vestido) estampa(S.x, S.y, S.w, S.h, o.estampa, cs, o.seed + 12);
    gradH(S.x, S.y, S.w, S.h, [[0, "rgba(0,0,0,0.2)"], [0.25, "rgba(0,0,0,0.1)"], [0.5, "rgba(0,0,0,0)"], [0.75, "rgba(0,0,0,0.1)"], [1, "rgba(0,0,0,0.2)"]]);
    for (let i = 0; i < 12; i++) { const x = S.x + (i + 0.5) * S.w / 12; const gr = g.createLinearGradient(x - 5, 0, x + 5, 0); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(0.5, "rgba(0,0,0,0.16)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(x - 5, cyS(0.95), 10, S.y + S.h - cyS(0.95)); }   // pregas
    ret(S.x, cyS(F.barraSaia) - 3, S.w, 2, css(cs, 0.85)); }
  if (F.jaleco) { const cj = camisa; tecido(S.x, S.y, S.w, S.h, cj, o.seed + 13, 10, 1.5);
    gradH(S.x, S.y, S.w, S.h, [[0, "rgba(0,0,0,0.05)"], [0.5, "rgba(0,0,0,0.2)"], [1, "rgba(0,0,0,0.05)"]]);
    for (const u of [0.1, 0.9]) { g.strokeStyle = css(cj, 0.6); g.lineWidth = 1; g.strokeRect(S.x + S.w * u - 7, cyS(0.93), 14, 11); }
    costura(S.x + S.w / 2, cyS(0.8), S.x + S.w / 2, S.y + S.h, cj, false);
    ret(S.x, cyS(F.barraJaleco) - 3, S.w, 2, css(cj, 0.78)); ret(S.x, S.y, 2, S.h, css(cj, 0.7)); ret(S.x + S.w - 2, S.y, 2, S.h, css(cj, 0.7)); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true;
  return t;
}

function texPequena(w, h, f) {
  const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearFilter; return t;
}

// ------------------------------------------------------------------ peças rígidas
// caixa deformável (pra mão e pé): BoxGeometry com segmentos + função que mexe em cada vértice
function caixa(w, h, d, sx, sy, sz, f) {
  let g = new THREE.BoxGeometry(w, h, d, sx, sy, sz); const p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); f(v); p.setXYZ(i, v.x, v.y, v.z); }
  g.computeVertexNormals(); return g;
}

// ------------------------------------------------------------------ o corpo
export function criaCorpo(op = {}) {
  const o = { pele: [196, 140, 104], cabelo: [32, 24, 20], camisa: 0x34508a, calca: 0x5a5e66, sapato: 0x2a2420, largura: 1, seed: 3,
    barriga: 0, altura: 1, magro: 0, feminino: false, regata: false, mangaLonga: false, bermuda: false, saia: false, vestido: false,
    estampa: null, chinelo: false, tenis: false, facetado: false, ...op };
  o.seed = Math.floor(o.seed); o.pele = cor(o.pele);
  if (o.vestido && o.calca === 0x5a5e66 && !("calca" in op)) o.calca = null;
  const L = o.largura, BR = clamp(o.barriga), MG = clamp(o.magro), FEM = o.feminino ? 1 : 0;
  const M = 1 - 0.22 * MG + 0.12 * BR;                   // grossura dos membros
  const F = { cintura: o.cintura ?? (BR > 0.4 ? 1.02 : 1.0), barriga: BR, busto: FEM * (o.busto ?? 1), feminino: FEM,
    barraBermuda: o.barraBermuda ?? 0.4, saia: o.vestido ? (o.vestido === true ? o.camisa : o.vestido) : o.saia ? (o.saia === true ? o.calca ?? 0x803040 : o.saia) : null, barraSaia: o.barraSaia ?? 0.5,
    barraJaleco: o.barraJaleco ?? 0.62, manga: 0, folgaManga: o.jaleco ? 0.016 : 0.008, jaleco: !!o.jaleco };
  { const W = 0.585 * (o.braco ?? 1) * (FEM ? 0.95 : 1); F.manga = o.regata ? 0 : o.mangaLonga || o.jaleco ? W + 0.01 : o.vestido ? (o.mangaVestido ?? 0.1) : 0.16; F.W = W; }

  // ---- ossos (mesmas posições do boneco antigo)
  const raiz = new THREE.Group();
  const osso = (nome, pai, x, y, z) => { const b = new THREE.Bone(); b.name = nome; b.position.set(x, y, z); pai.add(b); return b; };
  const quadril = osso("quadril", raiz, 0, 0.95, 0);
  const coluna = osso("coluna", quadril, 0, 0.04, 0);
  const pescoco = osso("pescoco", coluna, 0, 0.57, 0);
  const XO = (0.2 - 0.014 * FEM + 0.01 * BR) * L, XC = (0.095 + 0.012 * FEM) * L;
  // braço comprido (a ponta dos dedos chega no meio da coxa), como na referência
  const CB = 0.31 * (o.braco ?? 1) * (FEM ? 0.95 : 1), CA = 0.275 * (o.braco ?? 1) * (FEM ? 0.95 : 1);
  const J = { raiz, quadril, coluna, pescoco, olhar: "aberto", boca: "fechada", rostos: {}, matRosto: new THREE.MeshBasicMaterial() };
  for (const [l, sx] of [["e", 1], ["d", -1]]) {
    J["ombro" + l] = osso("ombro" + l, coluna, XO * sx, 0.49, 0);
    J["cot" + l] = osso("cot" + l, J["ombro" + l], 0, -CB, 0);
    J["pulso" + l] = osso("pulso" + l, J["cot" + l], 0, -CA, 0);
    J["coxa" + l] = osso("coxa" + l, quadril, XC * sx, -0.03, 0);
    J["joelho" + l] = osso("joelho" + l, J["coxa" + l], 0, -0.45, 0);
  }
  const OSSOS = [quadril, coluna, pescoco, J.ombroe, J.cote, J.pulsoe, J.ombrod, J.cotd, J.pulsod, J.coxae, J.joelhoe, J.coxad, J.joelhod];
  const I = Object.fromEntries(OSSOS.map((b, i) => [b.name, i]));

  // ---- TRONCO (anéis do quadril até a base do pescoço)
  const bz = (y, c, s) => s * Math.exp(-(((y - c) / 0.09) ** 2));
  const bar = (y) => BR * (0.16 * Math.exp(-(((y - 1.15) / 0.12) ** 2)));                         // barrigão pra frente
  const busto = (y) => F.busto * 0.055 * Math.exp(-(((y - 1.34) / 0.06) ** 2));
  const PT = [ // y, meia largura, frente, trás
    [0.80, 0.085, 0.055, 0.06], [0.84, 0.15, 0.085, 0.10], [0.89, 0.175, 0.098, 0.12], [0.96, 0.172, 0.096, 0.112],
    [1.03, 0.155, 0.088, 0.09], [1.10, 0.148, 0.088, 0.085], [1.18, 0.152, 0.092, 0.085], [1.26, 0.162, 0.1, 0.088],
    [1.34, 0.174, 0.105, 0.09], [1.41, 0.184, 0.1, 0.088], [1.47, 0.19, 0.088, 0.082], [1.525, 0.166, 0.072, 0.072],
    [1.575, 0.08, 0.055, 0.055],
  ];
  const tronco = PT.map(([y, w, f, b]) => {
    const fem = FEM ? (y < 1.0 ? 1.08 : y < 1.15 ? 0.9 : y > 1.38 ? 0.92 : 1) : 1;            // quadril largo, cintura fina, ombro estreito
    const larg = (w * fem + BR * 0.05 * Math.exp(-(((y - 1.12) / 0.2) ** 2)) - MG * 0.012) * L;
    return { y, cx: 0, cz: -bar(y) * 0.12, w: larg, f: f + bar(y) + busto(y) - MG * 0.008 + (y < 0.92 && y > 0.82 ? -0.005 : 0), b: b + BR * 0.02 + (FEM && y < 1.0 && y > 0.82 ? 0.012 : 0), cy: cyT(y),
      p: y <= 0.97 ? [[I.quadril, 1]] : y < 1.07 ? [[I.quadril, 0.5], [I.coluna, 0.5]] : y < 1.12 ? [[I.quadril, 0.2], [I.coluna, 0.8]] : [[I.coluna, 1]] };
  });
  tronco[tronco.length - 1].tampa = 0.005;
  const geos = [tubo(tronco, 12, REG.tronco, { e: 2.3, tampaCima: true, tampaBaixo: true })];

  // ---- PESCOÇO
  const yP = 0.95 + 0.04 + 0.57;
  const RN = (0.062 - MG * 0.005 + BR * 0.01) * (FEM ? 0.86 : 1);
  geos.push(tubo([[1.50, 1.0], [1.56, 1.0], [1.62, 0.95], [1.69, 0.9]].map(([y, k]) => ({ y, cx: 0, cz: 0.004 + (y - 1.5) * 0.06, w: RN * k * 1.05, f: RN * k, b: RN * k * 1.05, cy: cyN(y),
    p: y < 1.53 ? [[I.coluna, 1]] : y < 1.6 ? [[I.coluna, 0.45], [I.pescoco, 0.55]] : [[I.pescoco, 1]] })), 8, REG.pescoco, { e: 2.1, tampaCima: true }));

  // ---- BRAÇOS (prisma de 8 lados afinando; cotovelo com peso suave)
  const manga = F.manga, E = CB, W = CB + CA;
  const PB = [ // d (do ombro pra baixo), raio, achatamento x — grosso (quase a canela), ombro marcado, antebraço com músculo
    [-0.06, 0.042, 1], [-0.025, 0.062, 1], [0.04, 0.066, 1.02], [E * 0.4, 0.06, 1], [E * 0.7, 0.055, 0.98], [E - 0.035, 0.052, 1],
    [E, 0.051, 1.02], [E + 0.035, 0.051, 1.06], [E + CA * 0.32, 0.049, 1.12], [E + CA * 0.66, 0.041, 1.14], [W - 0.025, 0.035, 1.18], [W, 0.034, 1.2],
  ];
  for (const [l, sx] of [["e", 1], ["d", -1]]) {
    const ob = I["ombro" + l], cb = I["cot" + l], pb = I["pulso" + l];
    const an = PB.map(([d, r, ax]) => {
      const folga = manga > 0 && d < manga ? (d > manga - 0.012 ? F.folgaManga * 1.5 : F.folgaManga) : 0;            // manga um tiquinho mais larga, com barra
      const rr = r * M * (FEM ? 0.9 : 1) + folga;
      const p = d < -0.04 ? [[I.coluna, 0.5], [ob, 0.5]] : d < 0.01 ? [[I.coluna, 0.2], [ob, 0.8]] : d < E - 0.045 ? [[ob, 1]] : d < E - 0.01 ? [[ob, 0.82], [cb, 0.18]] : d < E + 0.01 ? [[ob, 0.5], [cb, 0.5]] : d < E + 0.045 ? [[ob, 0.18], [cb, 0.82]] : d > W - 0.03 ? [[cb, 0.7], [pb, 0.3]] : [[cb, 1]];
      return { y: 1.48 - d, cx: XO * sx, cz: d > E ? 0.004 : 0, w: rr * ax, f: rr * (d > E ? 0.9 : 1), b: rr * (d > E ? 0.9 : 1.03), cy: cyB(d), p };
    });
    // manga: anel extra bem na barra (dá a "beirada" do tecido)
    if (manga > 0 && manga < W - 0.01) { const d = manga + 0.004, r = interp(PB, d) * M; an.push({ y: 1.48 - d, cx: XO * sx, cz: 0, w: r * (FEM ? 0.9 : 1), f: r, b: r, cy: cyB(d), p: d < E - 0.045 ? [[ob, 1]] : [[cb, 1]] }); }
    geos.push(tubo(an, 8, REG.braco, { e: 2.1, tampaCima: true, tampaBaixo: true }));
    // cotovelo: bola presa no antebraço — com o braço dobrado tapa a "quebra" do skinning (dobra limpa, sem palito)
    const rc = 0.047 * M * (FEM ? 0.9 : 1) + (manga > E ? F.folgaManga : 0);
    geos.push(bola(new THREE.Vector3(XO * sx, 1.48 - E, -0.004), rc, rc, rc * 0.95, cb, REG.braco.x + REG.braco.w / 2, cyB(E)));
    // ombro: bola presa no braço (deltoide) — braço erguido não afina nem abre
    const ro = 0.058 * M * (FEM ? 0.9 : 1) + (manga > 0 ? F.folgaManga * 0.7 : 0);
    geos.push(bola(new THREE.Vector3(XO * sx * 0.97, 1.48 - 0.005, 0), ro, ro, ro, ob, REG.braco.x + REG.braco.w / 2, cyB(0.02)));
  }

  // ---- PERNAS (coxa grossa afinando até o tornozelo; panturrilha atrás; joelho discreto)
  const barra = o.bermuda ? F.barraBermuda : 0.86;
  const comPano = o.calca != null && !o.vestido;
  const PP = [ // d (do quadril), raio, frente, trás, x
    [-0.09, 0.06, 1, 1, 1], [-0.03, 0.08, 1, 1, 1.02], [0.02, 0.088, 1, 1, 1.04], [0.12, 0.084, 1, 1, 1], [0.24, 0.074, 1, 1, 0.97], [0.36, 0.063, 1, 1, 0.95],
    [0.43, 0.056, 1.06, 0.98, 0.95], [0.47, 0.055, 1.06, 1, 0.94], [0.52, 0.054, 0.95, 1.12, 0.94], [0.6, 0.054, 0.9, 1.22, 0.95], [0.7, 0.045, 0.92, 1.1, 0.95],
    [0.8, 0.034, 0.95, 1, 0.95], [0.87, 0.031, 1, 1, 0.95],
  ];
  for (const [l, sx] of [["e", 1], ["d", -1]]) {
    const cxb = I["coxa" + l], jb = I["joelho" + l];
    const an = PP.map(([d, r, kf, kb, kx]) => {
      const pano = comPano && d < barra ? (o.bermuda ? 0.014 : 0.008) * (d > barra - 0.015 ? 1.4 : 1) : 0;
      const rr = r * M * (FEM ? 0.94 : 1) + BR * 0.01 + pano;
      const p = d < -0.05 ? [[I.quadril, 0.5], [cxb, 0.5]] : d < 0 ? [[I.quadril, 0.15], [cxb, 0.85]] : d < 0.4 ? [[cxb, 1]] : d < 0.44 ? [[cxb, 0.8], [jb, 0.2]] : d < 0.48 ? [[cxb, 0.5], [jb, 0.5]] : d < 0.53 ? [[cxb, 0.15], [jb, 0.85]] : [[jb, 1]];
      return { y: 0.92 - d, cx: XC * sx * (d < 0.4 ? 1 : 1 - 0.04 * FEM), cz: d > 0.5 ? -0.006 : 0, w: rr * kx, f: rr * kf, b: rr * kb, cy: cyP(d), p };
    });
    if (comPano && o.bermuda) { const d = barra + 0.004, r = 0.06 * M + BR * 0.01; an.push({ y: 0.92 - d, cx: XC * sx, cz: 0, w: r * 0.95, f: r * 1.02, b: r, cy: cyP(d), p: d < 0.4 ? [[cxb, 1]] : d < 0.44 ? [[cxb, 0.8], [jb, 0.2]] : [[cxb, 0.5], [jb, 0.5]] }); }
    geos.push(tubo(an, 8, REG.perna, { e: 2.1, tampaCima: true, tampaBaixo: true }));
    const rj = 0.05 * M * (FEM ? 0.94 : 1) + BR * 0.008 + (comPano && barra > 0.45 ? 0.008 : 0);
    geos.push(bola(new THREE.Vector3(XC * sx, 0.92 - 0.45, 0.002), rj * 0.92, rj, rj, jb, REG.perna.x + REG.perna.w / 2, cyP(0.45)));
  }

  // ---- SAIA / VESTIDO (cone que segue as coxas: barra puxada por cada perna)
  if (F.saia) {
    const yb = F.barraSaia, PS = [[1.1, 0.15, 0.094, 0.09], [1.0, 0.182, 0.104, 0.118], [0.9, 0.2, 0.112, 0.13], [0.76, 0.215, 0.13, 0.14], [0.62, 0.228, 0.15, 0.15], [yb, 0.238, 0.16, 0.16]];
    const an = PS.filter(([y]) => y >= yb - 1e-6).map(([y, w, f, b]) => {
      const k = clamp((1.0 - y) / (1.0 - yb)) ** 0.8;
      return { y, cx: 0, cz: -bar(y) * 0.1, w: (w * (FEM ? 1.05 : 1) + BR * 0.04) * L, f: f + bar(y) * 0.9 + BR * 0.02, b: b + BR * 0.02, cy: cyS(y),
        p: (x, z) => { if (k <= 0) return [[I.quadril, 1]]; const s = clamp(0.5 + x / (0.09 * L)), kk = k * (z < 0 ? lerp(1, 0.55, clamp(-z / 0.12)) : 1); return [[I.quadril, 1 - kk], [I.coxae, kk * s], [I.coxad, kk * (1 - s)]]; } };
    });
    geos.push(tubo(an, 14, REG.saia, { e: 2.1 }));
  }

  // ---- ABAS DO JALECO (aberto na frente; desce até o meio da coxa; acompanha um pouco as pernas)
  if (F.jaleco) {
    const yb = F.barraJaleco, PJ = [[1.12, 0.166, 0.106, 0.098], [1.04, 0.184, 0.118, 0.11], [0.95, 0.212, 0.142, 0.135], [0.85, 0.226, 0.152, 0.145], [0.74, 0.232, 0.158, 0.15], [yb, 0.236, 0.162, 0.154]];
    const an = PJ.filter(([y]) => y >= yb - 1e-6).map(([y, w, f, b]) => {
      const k = clamp((1.0 - y) / (1.0 - yb)) * 0.6;
      return { y, cx: 0, cz: -bar(y) * 0.1, w: (w + BR * 0.04 - MG * 0.01) * L, f: f + bar(y) * 0.95 + BR * 0.02, b: b + BR * 0.02, cy: cyS(y),
        p: y > 1.08 ? [[I.coluna, 0.8], [I.quadril, 0.2]] : y > 1.0 ? [[I.coluna, 0.45], [I.quadril, 0.55]] : (x) => { const s = clamp(0.5 + x / (0.09 * L)); return [[I.quadril, 1 - k], [I.coxae, k * s], [I.coxad, k * (1 - s)]]; } };
    });
    geos.push(tubo(an, 16, REG.saia, { e: 2.2, arco: [0.2, 2 * PI - 0.2] }));
  }

  const geo = mergeGeometries(geos);
  const atlas = pintaAtlas(o, F);
  const matCorpo = new THREE.MeshLambertMaterial({ map: atlas, flatShading: !!o.facetado, side: F.saia || F.jaleco ? THREE.DoubleSide : THREE.FrontSide });
  const malha = new THREE.SkinnedMesh(geo, matCorpo); malha.castShadow = true; malha.receiveShadow = true; malha.frustumCulled = false;
  raiz.add(malha);
  raiz.updateMatrixWorld(true);
  const esqueleto = new THREE.Skeleton(OSSOS);
  malha.bind(esqueleto);
  J.malha = malha; J.esqueleto = esqueleto; J.atlas = atlas;
  // superfície do tronco (pose de amarração): z da frente/trás no ponto (x, y do chão) — pra prender crachá, estetoscópio etc.
  J.superficie = (y, x = 0, frente = true) => {
    const A = tronco; let i = 0; while (i < A.length - 2 && A[i + 1].y < y) i++;
    const a = A[i], b = A[i + 1], k = clamp((y - a.y) / (b.y - a.y)), w = lerp(a.w, b.w, k), d = frente ? lerp(a.f, b.f, k) : lerp(a.b, b.b, k), cz = lerp(a.cz, b.cz, k);
    const s = Math.min(1, Math.abs(x) / w) ** (2.3 / 2), c = Math.sqrt(Math.max(0, 1 - s * s));
    return cz + (frente ? 1 : -1) * d * c ** (2 / 2.3);
  };

  // ---- pescoço "falso" (children[0] do pescoço — o rostolowpoly mexe nele; fica escondido) + cabeça simples
  const pescFalso = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.1, 6), new THREE.MeshBasicMaterial()); pescFalso.visible = false; pescFalso.position.y = 0.05;
  pescoco.add(pescFalso); J.pescocoMalha = pescFalso;
  const matPele = new THREE.MeshLambertMaterial({ map: texPequena(8, 8, (g) => { g.fillStyle = css(o.pele); g.fillRect(0, 0, 8, 8); g.fillStyle = css(o.pele, 0.93); g.fillRect(0, 5, 8, 3); }), flatShading: !!o.facetado });
  const cab = new THREE.Mesh(new THREE.IcosahedronGeometry(0.115, 1), matPele); cab.scale.set(0.85, 1.1, 0.95); cab.position.set(0, 0.215, 0.012); cab.castShadow = true; pescoco.add(cab); J.cab = cab;

  // ---- MÃOS: palma em bloco afinando + "luva" de dedos (2 gomos) + polegar. Palma na frente (+z), como o boneco antigo.
  const rm = (FEM ? 0.9 : 1) * (1 + BR * 0.08 - MG * 0.06);
  const gPalma = caixa(0.084 * rm, 0.1, 0.034 * rm, 1, 2, 1, (v) => { const t = (v.y + 0.05) / 0.1; v.x *= lerp(1.04, 0.8, t); v.z *= lerp(0.9, 1, t); v.y -= 0.048; });
  const gDedo1 = caixa(0.08 * rm, 0.05, 0.026 * rm, 1, 1, 1, (v) => { v.y -= 0.025; v.x *= v.y < -0.02 ? 0.97 : 1; });
  const gDedo2 = caixa(0.075 * rm, 0.044, 0.021 * rm, 1, 1, 1, (v) => { v.y -= 0.022; if (v.y < -0.035) { v.x *= 0.86; v.z *= 0.75; } });
  const gPol = caixa(0.026 * rm, 0.062, 0.025 * rm, 1, 1, 1, (v) => { v.y -= 0.031; if (v.y < -0.05) { v.x *= 0.8; v.z *= 0.8; } });
  const sh = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
  for (const [l, sx] of [["e", 1], ["d", -1]]) {
    const mao = new THREE.Group(); J["pulso" + l].add(mao); J["mao" + l] = mao;
    const palma = sh(new THREE.Mesh(gPalma, matPele)); palma.position.y = 0.004; mao.add(palma); J["palma" + l] = palma;
    const d = new THREE.Group(); d.position.set(0, -0.094 , 0.002); mao.add(d); d.add(sh(new THREE.Mesh(gDedo1, matPele)));
    const d2 = new THREE.Group(); d2.position.y = -0.048; d.add(d2); d2.add(sh(new THREE.Mesh(gDedo2, matPele)));
    const pol = new THREE.Group(); pol.position.set(0.036 * sx * rm, -0.024, 0.012); pol.rotation.set(-0.35, 0, 0.55 * sx); mao.add(pol); pol.add(sh(new THREE.Mesh(gPol, matPele)));
    J["dedos" + l] = [[d, d2], [d, d2], [d, d2], [d, d2]];   // "luva" (os 4 dedos juntos, estilo PS1); fecharMao() continua valendo
    J["polegar" + l] = pol;
  }

  // ---- PÉS: sapato/tênis em cunha, ou chinelo de dedo com o pé de fora. Sola no chão (joelho -0,47).
  const corSap = cor(o.sapato);
  const tSap = texPequena(16, 16, (g) => { g.fillStyle = css(corSap); g.fillRect(0, 0, 16, 16); g.fillStyle = css(corSap, 0.7); g.fillRect(0, 13, 16, 3);
    if (o.tenis) { g.fillStyle = css([240, 240, 235]); g.fillRect(0, 12, 16, 4); g.fillStyle = css(corSap, 0.6); for (let i = 2; i < 14; i += 3) g.fillRect(7, i - 2, 3, 1); } });
  const matSap = new THREE.MeshLambertMaterial({ map: tSap, flatShading: true });
  const comp = 0.235 * (FEM ? 0.9 : 1), larg = 0.085 * (FEM ? 0.88 : 1);
  const pe = (alto, folga = 0) => caixa(larg + folga, alto, comp + folga, 1, 1, 3, (v) => {
    const t = (v.z + (comp + folga) / 2) / (comp + folga);          // 0 calcanhar .. 1 ponta
    if (v.y > 0) v.y -= alto * Math.max(0, t - 0.35) * 0.95;         // peito do pé descendo até a ponta
    if (t > 0.9) v.x *= 0.8;
    v.y += alto / 2; v.z += (comp + folga) / 2 - 0.06;                // origem no calcanhar/chão
  });
  for (const [l, sx] of [["e", 1], ["d", -1]]) {
    const tor = new THREE.Group(); tor.position.set(0, -0.47, 0); J["joelho" + l].add(tor); J["tornozelo" + l] = tor;   // fica no chão (ponto da sola)
    const g = new THREE.Group(); g.rotation.y = 0.08 * sx; tor.add(g); J["pe" + l] = g;
    if (o.chinelo) {
      const corSola = cor(o.chinelo === true ? 0x2a6ad0 : o.chinelo), corTira = cor(o.corTira ?? 0xf0f0f0);
      const pez = sh(new THREE.Mesh(pe(0.06, -0.012), matPele)); pez.position.y = 0.012; g.add(pez);
      const sola = sh(new THREE.Mesh(caixa(larg + 0.018, 0.014, comp + 0.03, 1, 1, 2, (v) => { v.y += 0.007; v.z += (comp + 0.03) / 2 - 0.075; if (v.z > comp - 0.1) v.x *= 0.92; }), new THREE.MeshLambertMaterial({ color: new THREE.Color(...corSola.map((c) => c / 255)).convertSRGBToLinear(), flatShading: true })));
      g.add(sola);
      const mt = new THREE.MeshLambertMaterial({ color: new THREE.Color(...corTira.map((c) => c / 255)).convertSRGBToLinear(), flatShading: true });
      for (const s of [-1, 1]) { const tira = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.012, 0.085), mt); tira.position.set(s * 0.024, 0.03, 0.075); tira.rotation.set(0.25, -s * 0.5, 0); g.add(tira); }
      // dedões e unhas pintados de leve (sem textura xadrez): dedão um pouco à frente
      const dedao = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.016, 0.025), matPele); dedao.position.set(-0.022 * sx, 0.022, comp - 0.075); g.add(dedao);
    } else {
      g.add(sh(new THREE.Mesh(pe(0.075), matSap)));
    }
  }

  raiz.scale.setScalar(o.altura);
  raiz.userData.J = J;
  raiz.userData.corpo = o;
  // dedos meio fechados (mão relaxada)
  for (const l of ["e", "d"]) for (const [d, d2] of J["dedos" + l]) { d.rotation.x = -0.3; d2.rotation.x = -0.35; }
  if (o.rosto) {
    // cabeça na proporção do corpo (~1/6,8 da altura; corpo largo pede cabeça um tiquinho maior)
    const esc = 0.148 * (o.cabeca ?? 1) * (1 + (L - 1) * 0.45);
    const RL = criaRostoLowPoly(raiz, { pele: o.pele, escala: esc, ...o.rosto });
    RL.y0 += (RL.o.escala - 0.135) * 0.9 + (o.pescocoExtra ?? 0); RL.grupo.position.y = RL.y0;
  }
  return raiz;
}

// T-pose (pra conferir o modelo, igual à referência)
export function tpose(bon) {
  const J = bon.userData.J;
  for (const k of ["quadril", "coluna", "pescoco", "cote", "cotd", "coxae", "coxad", "joelhoe", "joelhod", "pulsoe", "pulsod"]) J[k].quaternion.identity();
  J.quadril.position.y = 0.95;
  J.ombroe.rotation.set(0, 0, PI / 2); J.ombrod.rotation.set(0, 0, -PI / 2);
}
