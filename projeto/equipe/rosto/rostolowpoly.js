// ROSTO LOW POLY EXPRESSIVO — agente "LOW POLY" do canal Ciência Emo.
// Estilo das referências (cabeça de jogo de PS1/PS2): poucas faces bem marcadas, testa larga e reta, mandíbula reta
// e queixo cortado, nariz em CUNHA saindo do rosto, orelhas low poly, cabelo como CASCA facetada, e uma textura
// "foto pixelada" gerada por código (poros, sombras, barba por fazer, sobrancelhas de fio). Rostos ORIGINAIS.
//
// Como funciona:
//  - Cabeça + nariz + orelhas = UMA malha low poly (mapeamento cilíndrico) com textura de canvas.
//  - A textura tem duas camadas: BASE estática (pele, sombras, poros, barba, cabelo pintado) pintada uma vez, e a
//    camada VIVA (olhos com pálpebras e íris/pupila móveis, sobrancelhas de fio, boca, lágrimas, suor, rubor...)
//    redesenhada a cada quadro só quando o estado muda (antes de desenhar a malha).
//  - A malha também se deforma: queixo desce quando a boca abre, maçãs sobem no sorriso, testa sobe com a sobrancelha,
//    narinas INFLAM e o nariz FUNGA, beiço faz bico.
//  - Extras 3D: casca de cabelo (vários penteados), boné, óculos, bigodão 3D, língua 3D, lágrimas e suor caindo,
//    corações voando, e nuvemNoNariz() (fiozinho de pum verde entrando na narina).
//
// API:
//   criaRostoLowPoly(bon, opcoes)            troca a cabeça de um boneco de criaBoneco() (ps1b/src/boneco.js)
//   expressao(bon, nome, t, intensidade=1)   aplica uma expressão (lista em EXPRESSOES) no tempo t (s)
//   transicao(bon, nomeA, nomeB, t, k)       mistura duas expressões (k 0..1) — para trocar sem "pulo"
//   olhar(bon, x, y)                         pupilas: x -1 (esq. da tela) .. 1 (dir.), y -1 (baixo) .. 1 (cima)
//   piscar(bon, t, forca=1)                  piscada automática (já é chamada por expressao())
//   falar(bon, env, vogal)                   boca pela fala: env 0..1 (volume), vogal "A","E","I","O","U","M"
//   nuvemNoNariz(cena, bon, t, k=1)          pum verde low poly entrando na narina (k=0 esconde)
//   atualizaRosto(bon)                       força o redesenho da textura (normalmente automático)
// Ordem por quadro: expressao(...) -> (opcional) olhar/falar -> render. olhar/falar sobrescrevem a expressão.
import * as THREE from "three";

// ------------------------------------------------------------------ utilidades
function rng(seed) { let s = (seed >>> 0) || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const PI = Math.PI;
const tab = (T, y) => { if (y <= T[0][0]) return T[0][1]; for (let i = 1; i < T.length; i++) if (y <= T[i][0]) return lerp(T[i - 1][1], T[i][1], (y - T[i - 1][0]) / (T[i][0] - T[i - 1][0])); return T[T.length - 1][1]; };
const novoCanvas = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };

// ------------------------------------------------------------------ textura (cilíndrica em volta da cabeça)
const TW = 384, TH = 208, ES = 2, HW = TW * ES, HH = TH * ES;       // saída pixelada / camada de pintura 2x
const X = (th) => HW * (th / (2 * PI) + 0.5);                        // ângulo em volta da cabeça -> px
const Y = (y) => HH * (1 - (y + 1.1) / 2.2);                          // altura da cabeça -> px
const KX = HW / (2 * PI), KY = HH / 2.2;
const CX = X(0);
const OLHO_TH = 0.39, OLHO_Y = 0.1, BOCA_Y = -0.62;
const uvDe = (th, y) => [th / (2 * PI) + 0.5, (y + 1.1) / 2.2];

// ------------------------------------------------------------------ geometria da cabeça
// anéis (altura) x colunas (ângulo). Seção = superelipse (quadradona), meia-largura A, profundidade frente F / trás B.
const ANEIS = [-1.0, -0.86, -0.7, -0.55, -0.4, -0.24, -0.08, 0.1, 0.28, 0.46, 0.64, 0.8, 0.92];
const NT = 16;
const TA = [[-1, 0.3], [-0.86, 0.5], [-0.7, 0.62], [-0.55, 0.7], [-0.4, 0.76], [-0.24, 0.8], [-0.08, 0.82], [0.1, 0.83], [0.28, 0.85], [0.46, 0.84], [0.64, 0.8], [0.8, 0.68], [0.92, 0.46]];
const TF = [[-1, 0.52], [-0.86, 0.64], [-0.7, 0.7], [-0.55, 0.74], [-0.4, 0.76], [-0.24, 0.78], [-0.08, 0.77], [0.1, 0.72], [0.28, 0.82], [0.46, 0.8], [0.64, 0.74], [0.8, 0.6], [0.92, 0.42]];
const TB = [[-1, 0.12], [-0.86, 0.3], [-0.7, 0.5], [-0.55, 0.68], [-0.4, 0.8], [-0.24, 0.88], [-0.08, 0.92], [0.1, 0.94], [0.28, 0.94], [0.46, 0.9], [0.64, 0.82], [0.8, 0.66], [0.92, 0.44]];

function pontoCabeca(th, y, o) {
  const s = Math.sin(th), c = Math.cos(th), n = 2.7;
  const A = tab(TA, y) * o.largura, D = c > 0 ? tab(TF, y) : tab(TB, y);
  let x = A * Math.sign(s) * Math.abs(s) ** (2 / n), z = D * Math.sign(c) * Math.abs(c) ** (2 / n);
  let yy = y;
  const lado = clamp((Math.abs(th) - 0.75) / 1.1);
  if (y < -0.55) yy = y + (-0.55 - y) * lado * 0.72;                  // mandíbula sobe em diagonal até a orelha
  const f = c > 0 ? 1 : 0;
  const g = (a, b, sa, sb) => Math.exp(-(((th - a) / sa) ** 2 + ((y - b) / sb) ** 2));
  for (const e of [-OLHO_TH, OLHO_TH]) z -= 0.075 * f * g(e, 0.1, 0.2, 0.1);                       // órbitas fundas
  for (const e of [-0.79, 0.79]) { const k = g(e, -0.24, 0.25, 0.12); x *= 1 + 0.06 * k * o.macas; z += 0.035 * k * f * o.macas; } // maçãs
  z += f * (0.03 * g(0, -0.7, 0.25, 0.12) + 0.05 * o.queixo * g(0, -0.95, 0.4, 0.14));          // lábios e queixo
  if (y <= -0.99) z -= 0.04 * f;                                          // queixo cortado reto embaixo
  return new THREE.Vector3(x, yy, z);
}

// monta uma "lista de vértices + triângulos" com uv por vértice; orienta os triângulos pra fora de um centro
function novoMolde() { return { P: [], UV: [], tipo: [], tri: [] }; }
function vtx(M, p, uv, tipo) { M.P.push(p); M.UV.push(uv); M.tipo.push(tipo); return M.P.length - 1; }
function triFora(M, a, b, c, centro) {
  const A = M.P[a], B = M.P[b], C = M.P[c];
  const n = new THREE.Vector3().subVectors(B, A).cross(new THREE.Vector3().subVectors(C, A));
  const m = new THREE.Vector3().add(A).add(B).add(C).multiplyScalar(1 / 3).sub(centro);
  if (n.dot(m) < 0) M.tri.push([a, c, b]); else M.tri.push([a, b, c]);
}

function moldeCabeca(o) {
  const M = novoMolde(); const G = [];
  const centro = new THREE.Vector3(0, -0.05, 0);
  for (let i = 0; i < ANEIS.length; i++) {
    G.push([]);
    for (let j = 0; j <= NT; j++) { const th = -PI + (j * 2 * PI) / NT; G[i].push(vtx(M, pontoCabeca(th, ANEIS[i], o), uvDe(th, ANEIS[i]), 0)); }
  }
  for (let i = 0; i < ANEIS.length - 1; i++) for (let j = 0; j < NT; j++) {
    const a = G[i][j], b = G[i][j + 1], c = G[i + 1][j + 1], d = G[i + 1][j];
    triFora(M, a, b, c, centro); triFora(M, a, c, d, centro);
  }
  const ult = ANEIS.length - 1;
  for (let j = 0; j < NT; j++) {   // tampa de cima e de baixo (um vértice por coluna pra uv não esticar)
    const thm = -PI + ((j + 0.5) * 2 * PI) / NT;
    const top = vtx(M, new THREE.Vector3(0, 0.99, -0.06), uvDe(thm, 0.99), 0);
    triFora(M, G[ult][j], G[ult][j + 1], top, centro);
    const bai = vtx(M, new THREE.Vector3(0, -0.8, -0.05), uvDe(thm, -1.08), 0);
    triFora(M, G[0][j], G[0][j + 1], bai, new THREE.Vector3(0, 0.2, 0));
  }
  M.grade = G;
  // NARIZ EM CUNHA (sai do rosto). tipos: 1 ponte, 2 ponta, 3 asa esq, 4 asa dir, 5 base
  const ns = o.nariz, zb = 0.74;
  const nP = {
    topo: [0, 0.12, zb - 0.02], ladoE: [-0.1, -0.06, zb - 0.01], ladoD: [0.1, -0.06, zb - 0.01],
    ponta: [0, -0.27 - 0.03 * (ns - 1), zb + 0.26 * ns], asaE: [-0.15 * (0.7 + 0.3 * ns) * o.narizLarg, -0.35, zb + 0.03], asaD: [0.15 * (0.7 + 0.3 * ns) * o.narizLarg, -0.35, zb + 0.03],
    base: [0, -0.39, zb + 0.1 * ns],
  };
  const tipoN = { topo: 1, ladoE: 1, ladoD: 1, ponta: 2, asaE: 3, asaD: 4, base: 5 };
  const N = {};
  for (const k in nP) { const p = new THREE.Vector3(...nP[k]); N[k] = vtx(M, p, uvDe(Math.atan2(p.x, p.z), p.y), tipoN[k]); }
  const cn = new THREE.Vector3(0, -0.15, 0.55);
  for (const [a, b, c] of [["topo", "ladoE", "ponta"], ["topo", "ponta", "ladoD"], ["ladoE", "asaE", "ponta"], ["ponta", "asaD", "ladoD"], ["asaE", "base", "ponta"], ["ponta", "base", "asaD"]]) triFora(M, N[a], N[b], N[c], cn);
  M.nariz = N;
  // ORELHAS low poly (prato com borda, de lado)
  const contorno = [[0.1, 0.17], [-0.02, 0.24], [-0.13, 0.15], [-0.15, -0.04], [-0.06, -0.2], [0.06, -0.13]];
  for (const s of [-1, 1]) {
    const ox = s * (tab(TA, 0.0) * o.largura - 0.05), oy = 0.0, oz = -0.06, sz = o.orelha;
    const cen = vtx(M, new THREE.Vector3(ox + s * 0.07 * sz, oy, oz), uvDe(s * PI / 2, 0.0), 6);
    const fora = [], dentro = [];
    for (const [z, y] of contorno) {
      const pf = new THREE.Vector3(ox + s * (0.1 + 0.07 * (o.orelhudo ? 1 : 0)) * sz, oy + y * 0.9 * sz, oz + z * sz - (o.orelhudo ? 0.04 : 0));
      fora.push(vtx(M, pf, uvDe(s * (PI / 2) + Math.atan(-z * 1.2) * s * 0.6, oy + y * 0.9), 6));
      const pd = new THREE.Vector3(ox - s * 0.06, oy + y * 0.7 * sz, oz + z * 0.6 * sz);
      dentro.push(vtx(M, pd, uvDe(s * (PI / 2) + Math.atan(-z) * s * 0.5, oy + y * 0.7), 6));
    }
    const co = new THREE.Vector3(ox - s * 0.2, oy, oz);
    for (let i = 0; i < contorno.length; i++) {
      const i2 = (i + 1) % contorno.length;
      triFora(M, cen, fora[i], fora[i2], co);
      triFora(M, fora[i], dentro[i], dentro[i2], new THREE.Vector3(ox - s * 0.02, oy, oz - 0.02));
      triFora(M, fora[i], dentro[i2], fora[i2], new THREE.Vector3(ox - s * 0.02, oy, oz - 0.02));
    }
  }
  return M;
}

function geoDeMolde(M) {
  const n = M.tri.length * 3, pos = new Float32Array(n * 3), uv = new Float32Array(n * 2);
  let k = 0;
  for (const t of M.tri) for (const id of t) { uv[k * 2] = M.UV[id][0]; uv[k * 2 + 1] = M.UV[id][1]; k++; }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  return g;
}
// normais: mistura de "liso" (média por vértice da grade) com "facetado" (normal da face) -> low poly sem listras
function escreveGeo(g, M, P, suave = 0.72) {
  const a = g.attributes.position.array;
  if (!g.attributes.normal) g.setAttribute("normal", new THREE.BufferAttribute(new Float32Array(a.length), 3));
  const nr = g.attributes.normal.array;
  if (!M._acc) { M._acc = M.P.map(() => new THREE.Vector3()); M._fn = M.tri.map(() => new THREE.Vector3()); }
  const acc = M._acc, fn = M._fn, e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), n = new THREE.Vector3();
  for (const v of acc) v.set(0, 0, 0);
  M.tri.forEach(([i0, i1, i2], f) => { e1.subVectors(P[i1], P[i0]); e2.subVectors(P[i2], P[i0]); fn[f].crossVectors(e1, e2); acc[i0].add(fn[f]); acc[i1].add(fn[f]); acc[i2].add(fn[f]); fn[f].normalize(); });
  let k = 0;
  M.tri.forEach((t, f) => { for (const id of t) { const p = P[id]; a[k] = p.x; a[k + 1] = p.y; a[k + 2] = p.z;
    if (M.tipo[id] === 0) n.copy(acc[id]).normalize().multiplyScalar(suave).addScaledVector(fn[f], 1 - suave).normalize(); else n.copy(fn[f]);
    nr[k] = n.x; nr[k + 1] = n.y; nr[k + 2] = n.z; k += 3; } });
  g.attributes.position.needsUpdate = true; g.attributes.normal.needsUpdate = true; g.computeBoundingSphere();
}

// ------------------------------------------------------------------ cabelo (casca low poly)
function linhaCabelo(th, est) {
  const a = Math.abs(th);
  if (est === "cuia") return a < 1.3 ? 0.4 : a < 1.9 ? lerp(0.4, 0.1, (a - 1.3) / 0.6) : lerp(0.1, -0.45, clamp((a - 1.9) / 0.5));
  let y = a < 0.9 ? 0.6 : a < 1.35 ? lerp(0.6, 0.3, (a - 0.9) / 0.45) : a < 1.85 ? 0.3 : lerp(0.3, -0.55, clamp((a - 1.85) / 0.55));
  return y;
}
function temCabelo(th, y, est) {
  const hl = linhaCabelo(th, est);
  if (y < hl) return false;
  if (est === "calvo") return Math.abs(th) > 1.15 && y < 0.56;
  if (est === "moicano") return Math.abs(Math.sin(th)) < 0.3 && y > 0.35 || (Math.abs(th) > 2.6 && y > -0.2);
  return true;
}
function texCabelo(cor, seed, est) {
  const c = novoCanvas(64, 64), g = c.getContext("2d"), R = rng(seed);
  const [r, gg, b] = cor;
  g.fillStyle = `rgb(${r},${gg},${b})`; g.fillRect(0, 0, 64, 64);
  for (let i = 0; i < 700; i++) {
    const f = 0.55 + R() * 0.8, x = R() * 64, y = R() * 64, l = est === "black" ? 2 + R() * 3 : 4 + R() * 10;
    g.fillStyle = `rgba(${Math.min(255, r * f + 8) | 0},${Math.min(255, gg * f + 6) | 0},${Math.min(255, b * f + 5) | 0},${0.5 + R() * 0.5})`;
    g.fillRect(x, y, 1, l);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.NearestFilter; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 3);
  return t;
}
function cascaCabelo(o, est) {
  const M = novoMolde(); const G = [];
  const c0 = new THREE.Vector3(0, 0.05, 0);
  const grossura = o.bone ? 0.03 : est === "black" ? 0.36 : est === "cuia" ? 0.1 : est === "moicano" ? 0.3 : 0.06;
  for (let i = 0; i < ANEIS.length; i++) {
    G.push([]);
    for (let j = 0; j <= NT; j++) {
      const th = -PI + (j * 2 * PI) / NT, y = ANEIS[i];
      const p = pontoCabeca(th, y, o);
      const acima = clamp((y - linhaCabelo(th, est)) / 0.18);
      let f = 1 + 0.012 + grossura * acima;
      if (est === "black") f = 1 + 0.012 + grossura * acima * (0.6 + 0.4 * clamp((y + 0.3) / 1.2));
      const v = p.clone().sub(c0).multiplyScalar(f).add(c0);
      if (est === "topete" && Math.cos(th) > 0.2 && y > 0.55) { const k = Math.cos(th) * clamp((y - 0.55) / 0.3); v.y += 0.22 * k; v.z += 0.16 * k; }
      if (est === "moicano" && Math.abs(Math.sin(th)) < 0.3) v.y += 0.25 * clamp((y - 0.3) / 0.6);
      if (est === "cuia" && i <= ANEIS.indexOf(0.46) && Math.cos(th) > -0.3) v.multiplyScalar(1.02);
      G[i].push(vtx(M, v, [(j / NT), (y + 1.1) / 2.2], 0));
    }
  }
  for (let i = 0; i < ANEIS.length - 1; i++) for (let j = 0; j < NT; j++) {
    const thc = -PI + ((j + 0.5) * 2 * PI) / NT, yc = (ANEIS[i] + ANEIS[i + 1]) / 2;
    if (!temCabelo(thc, yc, est)) continue;
    triFora(M, G[i][j], G[i][j + 1], G[i + 1][j + 1], c0); triFora(M, G[i][j], G[i + 1][j + 1], G[i + 1][j], c0);
  }
  if (est !== "calvo" && est !== "moicano") {
    const ult = ANEIS.length - 1, ytop = est === "black" ? 1.32 : est === "topete" ? 1.08 : 1.06;
    const top = vtx(M, new THREE.Vector3(0, ytop, est === "black" ? -0.1 : -0.06), [0.5, 1], 0);
    for (let j = 0; j < NT; j++) triFora(M, G[ult][j], G[ult][j + 1], top, c0);
  }
  if (!M.tri.length) return null;
  const g = geoDeMolde(M); escreveGeo(g, M, M.P, 0.5);
  return g;
}

// ------------------------------------------------------------------ pintura da BASE (estática)
function pele(o) {
  const [r, g, b] = o.pele;
  return (f, a = 1) => { const sh = f < 1 ? f : 1, hi = f > 1 ? f - 1 : 0;
    return `rgba(${Math.min(255, r * sh * (1 + hi) + hi * 30) | 0},${Math.min(255, g * Math.pow(sh, 1.12) * (1 + hi) + hi * 28) | 0},${Math.min(255, b * Math.pow(sh, 1.25) * (1 + hi) + hi * 26) | 0},${a})`; };
}
function blob(g, x, y, rx, ry, cor, a = 1, rot = 0) {
  g.save(); g.translate(x, y); g.rotate(rot); g.scale(1, ry / rx);
  const gr = g.createRadialGradient(0, 0, 0, 0, 0, rx); gr.addColorStop(0, cor); gr.addColorStop(1, cor.replace(/[\d.]+\)$/, "0)"));
  g.globalAlpha = a; g.fillStyle = gr; g.beginPath(); g.arc(0, 0, rx, 0, 2 * PI); g.fill(); g.restore();
}
function linha(g, pts, cor, w) { g.strokeStyle = cor; g.lineWidth = w; g.lineCap = "round"; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); if (pts.length === 3) g.quadraticCurveTo(pts[1][0], pts[1][1], pts[2][0], pts[2][1]); else for (const p of pts.slice(1)) g.lineTo(p[0], p[1]); g.stroke(); }

function pintaBase(o) {
  const c = novoCanvas(HW, HH), g = c.getContext("2d"), R = rng(o.seed * 7 + 1), k = pele(o);
  const [hr, hg, hb] = o.cabelo;
  g.fillStyle = k(0.9); g.fillRect(0, 0, HW, HH);
  // volume: rosto claro no meio, escurece pros lados e atrás
  const gv = g.createRadialGradient(CX, Y(-0.05), 10, CX, Y(-0.05), KX * 2.0);
  gv.addColorStop(0, k(1.06)); gv.addColorStop(0.42, k(0.98)); gv.addColorStop(0.7, k(0.8)); gv.addColorStop(1, k(0.62));
  g.fillStyle = gv; g.fillRect(0, 0, HW, HH);
  for (const xx of [X(-PI), X(PI)]) blob(g, xx, Y(0), KX * 1.2, KY * 1.2, k(0.62), 0.8);
  // luz de flash: testa, ponte do nariz, maçãs, queixo
  blob(g, CX, Y(0.52), KX * 0.62, KY * 0.2, k(1.16), 0.6);
  for (const s of [-1, 1]) blob(g, X(s * 0.4), Y(0.34), KX * 0.18, KY * 0.05, k(1.12), 0.6);
  blob(g, CX, Y(-0.08), KX * 0.05, KY * 0.2, k(1.22), 0.55);
  blob(g, CX, Y(-0.27), KX * 0.08, KY * 0.06, k(1.22), 0.7);
  for (const s of [-1, 1]) blob(g, X(s * 0.62), Y(-0.17), KX * 0.2, KY * 0.1, k(1.12), 0.45);
  blob(g, CX, Y(-0.87), KX * 0.18, KY * 0.06, k(1.1), 0.5);
  // sombras: órbitas, canto do nariz, debaixo do nariz, sob o lábio, mandíbula, têmporas
  for (const s of [-1, 1]) {
    blob(g, X(s * OLHO_TH), Y(0.12), KX * 0.25, KY * 0.12, k(0.6), 0.7 + 0.25 * o.olheira);
    blob(g, X(s * 0.17), Y(0.06), KX * 0.07, KY * 0.12, k(0.62), 0.6);
    blob(g, X(s * OLHO_TH), Y(-0.02), KX * 0.16, KY * 0.035, `rgba(110,60,80,1)`, 0.25 * o.olheira);
    blob(g, X(s * 0.11), Y(-0.2), KX * 0.05, KY * 0.14, k(0.7), 0.55);
    blob(g, X(s * 0.66), Y(-0.48), KX * 0.18, KY * 0.12, k(0.78), 0.45);
    blob(g, X(s * 1.05), Y(0.32), KX * 0.22, KY * 0.2, k(0.72), 0.55);
    blob(g, X(s * 0.95), Y(-0.75), KX * 0.35, KY * 0.12, k(0.62), 0.55);
    // sulco nasolabial
    linha(g, [[X(s * 0.15), Y(-0.33)], [X(s * 0.3), Y(-0.46)], [X(s * 0.3), Y(-0.68)]], k(0.66, 0.5 + 0.3 * o.idade), 3 + 2 * o.idade);
    linha(g, [[X(s * 0.17), Y(-0.33)], [X(s * 0.32), Y(-0.46)], [X(s * 0.32), Y(-0.66)]], k(1.1, 0.35), 2);
  }
  blob(g, CX, Y(-0.41), KX * 0.15, KY * 0.035, k(0.5), 0.8);
  blob(g, CX, Y(-0.76), KX * 0.17, KY * 0.035, k(0.68), 0.7);
  blob(g, CX, Y(-1.04), KX * 0.6, KY * 0.08, k(0.5), 0.85);
  // filtro (bigodinho do lábio) e narinas embaixo da cunha
  blob(g, CX, Y(-0.5), KX * 0.03, KY * 0.06, k(0.82), 0.5);
  for (const s of [-1, 1]) {
    g.fillStyle = "rgba(45,18,16,0.9)"; g.beginPath(); g.ellipse(X(s * 0.06), Y(-0.37), KX * 0.035, KY * 0.018, s * 0.4, 0, 2 * PI); g.fill();
  }
  // orelhas pintadas (concha)
  for (const s of [-1, 1]) {
    const ox = X(s * PI / 2), oy = Y(0.0);
    blob(g, ox, oy, KX * 0.2, KY * 0.2, k(1.0), 0.9);
    g.strokeStyle = k(0.55, 0.8); g.lineWidth = 5; g.beginPath(); g.ellipse(ox, oy, KX * 0.07, KY * 0.1, 0, 0.3, 5.2); g.stroke();
    blob(g, ox, oy + 4, KX * 0.04, KY * 0.05, k(0.45), 0.8);
  }
  // rugas de idade (fixas)
  if (o.idade > 0) {
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) linha(g, [[X(s * 0.6), Y(0.1 + (i - 1) * 0.05)], [X(s * 0.72), Y(0.1 + (i - 1) * 0.08)]], k(0.62, 0.45 * o.idade), 2);
    for (const s of [-1, 1]) linha(g, [[X(s * 0.36), Y(-0.66)], [X(s * 0.4), Y(-0.8)], [X(s * 0.3), Y(-0.9)]], k(0.65, 0.4 * o.idade), 3);
    for (let i = 0; i < 2; i++) linha(g, [[X(-0.4), Y(0.5 + i * 0.07)], [CX, Y(0.53 + i * 0.07)], [X(0.4), Y(0.5 + i * 0.07)]], k(0.7, 0.35 * o.idade), 2);
  }
  // barba por fazer / barba cheia (pontinhos e fios)
  const zonaBarba = (th, y) => Math.abs(th) < 1.45 && y < -0.32 - 0.25 * clamp((0.9 - Math.abs(th)) / 0.9) * 0 && !(Math.abs(th) < 0.12 && y > -0.48 && y < -0.38) && y > -1.06 && (Math.abs(th) > 0.95 ? y < -0.1 : true);
  const nb = o.barba === "cheia" ? 9000 : (o.barba ? 2600 * o.barba : 0);
  for (let i = 0; i < nb; i++) {
    const th = (R() - 0.5) * 2.9, y = -1.06 + R() * 0.9;
    if (!zonaBarba(th, y) || (y > -0.36 && Math.abs(th) < 0.95)) continue;
    if (Math.abs(th) < 0.28 && y > -0.58 && y < -0.48 && !o.bigode) { if (R() < 0.5) continue; }
    const a = o.barba === "cheia" ? 0.55 + R() * 0.4 : 0.14 + R() * 0.26;
    g.fillStyle = `rgba(${hr * 0.6 | 0},${hg * 0.6 | 0},${hb * 0.6 | 0},${a})`;
    g.fillRect(X(th), Y(y), 2, o.barba === "cheia" ? 4 : 2);
  }
  // costeletas
  if (o.penteado !== "careca") for (const s of [-1, 1]) for (let i = 0; i < 260; i++) {
    const th = s * (1.18 + R() * 0.22), y = -0.25 + R() * 0.6;
    g.fillStyle = `rgba(${hr},${hg},${hb},${0.5 + R() * 0.4})`; g.fillRect(X(th), Y(y), 2, 5);
  }
  // cabelo pintado (embaixo da casca, faz a transição)
  if (o.penteado !== "careca") {
    const est = o.penteado;
    for (let px = 0; px < HW; px += 2) {
      const th = (px / HW - 0.5) * 2 * PI;
      const hl = linhaCabelo(th, est) - 0.03 + (R() - 0.5) * 0.04;
      for (let py = 0; py < Y(hl); py += 3) {
        const y = 1.1 - (py / HH) * 2.2;
        if (!temCabelo(th, Math.max(y, hl + 0.001), est)) continue;
        const f = 0.6 + R() * 0.7; g.fillStyle = `rgba(${Math.min(255, hr * f + 6) | 0},${Math.min(255, hg * f + 5) | 0},${Math.min(255, hb * f + 4) | 0},${py > Y(hl) - 8 ? 0.5 : 0.95})`; g.fillRect(px, py, 2, 5);
      }
    }
  }
  if (o.penteado === "careca" || o.penteado === "calvo") { blob(g, CX, Y(0.86), KX * 0.5, KY * 0.08, k(1.3), 0.7); blob(g, X(-0.2), Y(0.9), KX * 0.12, KY * 0.03, "rgba(255,250,240,1)", 0.5); }
  // sardas, pinta
  if (o.sardas) for (let i = 0; i < 120; i++) { const th = (R() - 0.5) * 1.2, y = -0.35 + R() * 0.3; g.fillStyle = `rgba(120,60,30,${0.25 + R() * 0.3})`; g.fillRect(X(th), Y(y), 3, 3); }
  if (o.pinta) { g.fillStyle = "rgba(50,22,14,0.95)"; g.beginPath(); g.arc(X(0.32), Y(-0.48), 4, 0, 2 * PI); g.fill(); }
  // poros e manchinhas de foto
  for (let i = 0; i < 9000; i++) { const f = 0.84 + R() * 0.3; g.fillStyle = k(f, 0.22); g.fillRect(R() * HW, R() * HH, 2, 2); }
  for (let i = 0; i < 40; i++) blob(g, R() * HW, Y(-0.9 + R() * 1.4), 6 + R() * 14, 4 + R() * 10, k(R() < 0.5 ? 0.85 : 1.1), 0.25);
  return c;
}

function granulado(seed) {
  const c = novoCanvas(TW, TH), g = c.getContext("2d"), img = g.createImageData(TW, TH), R = rng(seed);
  for (let i = 0; i < img.data.length; i += 4) { const v = R() < 0.5 ? 0 : 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = (R() * 22) | 0; }
  g.putImageData(img, 0, 0); return c;
}

// ------------------------------------------------------------------ estado das expressões
const NEUTRO = () => ({
  ab: [1, 1], inf: [0.1, 0.1], olhoEsc: [1, 1], px: 0, py: 0, vesgo: 0, pup: 1, coracao: 0, espiral: 0, esprem: 0,
  sAlt: [0, 0], sAng: [0, 0], franze: 0,
  abre: 0, larg: 1, sorriso: 0, torto: 0, bico: 0, dentes: 0.7, dentesInf: 0.35, cerra: 0, lingua: 0, linguaLado: 0, labSup: 0, tremeLabio: 0,
  infla: 0, funga: 0, enruga: 0, ranho: 0, boch: 0,
  blush: 0, verde: 0, palido: 0, azul: 0, vermelho: 0, suor: 0, lagrima: 0, rugaTesta: 0, coracoes: 0,
  rx: 0, ry: 0, rz: 0, dy: 0, esc: 1, escX: 1,
});
const h1 = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const sacada = (t, s = 0) => { const k = Math.floor(t * 1.4 + s); return [(h1(k) - 0.5) * 0.5, (h1(k + 9) - 0.5) * 0.3]; };
const vozFake = (t) => clamp(0.55 + 0.45 * Math.sin(t * 13.1) * Math.sin(t * 4.3 + 1) + 0.2 * Math.sin(t * 29));
const VOGAIS = ["A", "E", "O", "A", "I", "U", "E", "A", "O", "M"];

const tr = (t, f, a) => a * Math.sin(t * f);                       // tremidinha
export const EXPRESSOES = {
  neutro: (t) => { const [x, y] = sacada(t); return { px: x, py: y, rx: 0.02 * Math.sin(t * 1.3), ry: 0.04 * Math.sin(t * 0.7), sorriso: 0.05 }; },
  fala: (t) => { const e = vozFake(t); const [x, y] = sacada(t, 3);
    return { px: x * 0.6, py: y * 0.5, sAlt: [0.6 * e, 0.45 * e], ...bocaVogal(VOGAIS[Math.floor(t * 7) % VOGAIS.length], e), rx: 0.08 * Math.sin(t * 5.5), ry: 0.08 * Math.sin(t * 1.7), rz: 0.05 * Math.sin(t * 2.3), esc: 1 + 0.03 * e }; },
  // NOJO: um olho quase fechado tremendo, nariz todo enrugado, narina aberta, beiço de cima lá em cima, língua pra fora, verde
  nojo: (t) => ({ ab: [0.12 + tr(t, 43, 0.05), 0.55 + tr(t, 37, 0.06)], inf: [0.9, 0.55], px: -0.6, py: -0.3, sAlt: [-0.9, 0.35], sAng: [-0.9, -0.3], franze: 1,
    labSup: 1.6, torto: 0.8, sorriso: -1, abre: 0.35, larg: 1.15, dentes: 1, dentesInf: 0.3, lingua: 0.9, linguaLado: 0.5, enruga: 1.4, infla: 0.9, funga: 0.4,
    verde: 1, rx: -0.2, ry: 0.42 + tr(t, 9, 0.04), rz: 0.16, esc: 0.95, escX: 1.04 }),
  // CHEIRANDO: fungadas fortes (nariz infla e sobe), olhos quase fechados tremendo, cabeça vai pra trás a cada fungada
  cheirando: (t) => { const f = Math.max(0, Math.sin(t * 13)) ** 2;
    return { ab: [0.14 + tr(t, 41, 0.05), 0.16 + tr(t, 47, 0.05)], inf: [0.7, 0.7], py: 0.8, sAlt: [0.7, 0.55], sAng: [0.4, 0.3], infla: 0.8 + 0.7 * f, funga: 1.3 * f, enruga: 0.6 + 0.8 * f,
      abre: 0.1, bico: 0.2, sorriso: 0.1, labSup: 0.9 * f, lingua: 0.2 * f, rx: -0.36 - 0.12 * f, rz: 0.06 * Math.sin(t * 2), dy: 0.012 * f, esc: 1 + 0.05 * f }; },
  // CHOQUE: olho SALTANDO, pupila mínima, sobrancelha no teto, queixo no chão, cabeça esticada e tremendo
  choque: (t) => ({ ab: [1.8, 1.8], olhoEsc: [1.5, 1.5], inf: [0, 0], pup: 0.22, sAlt: [1.6, 1.6], sAng: [0.35, 0.35], abre: 1.15, larg: 0.85, bico: 0.4, dentes: 0.5, dentesInf: 0.3,
    palido: 1, rugaTesta: 1.3, rx: -0.15, rz: tr(t, 61, 0.03), ry: tr(t, 53, 0.025), esc: 1.16, escX: 0.9 }),
  // RISO: olhos ^ ^ espremidos, boca escancarada com ha-ha-ha, cabeça achatando e jogando pra trás
  riso: (t) => { const ha = Math.abs(Math.sin(t * 9));
    return { ab: [0, 0], inf: [1, 1], esprem: 0, sAlt: [0.9, 0.9], sAng: [0.5, 0.5], abre: 0.8 + 0.55 * ha, sorriso: 1.4, larg: 1.45, dentes: 1, dentesInf: 0.8, lingua: 0.25,
      blush: 1, lagrima: 0.6, boch: 0.4, rx: -0.2 - 0.16 * ha, rz: 0.1 * Math.sin(t * 4.5), dy: 0.012 * ha, esc: 0.9 - 0.05 * ha, escX: 1.07 + 0.04 * ha }; },
  culpado: (t) => ({ px: 1 * (Math.sin(t * 1.3) > -0.6 ? 1 : -1), py: -0.2, ab: [0.75, 0.75], inf: [0.3, 0.3], sAlt: [0.8, 0.8], sAng: [1.2, 1.2],
    cerra: 1, abre: 0.05, larg: 1.5, sorriso: -0.25, torto: 0.5, suor: 1.2, blush: 0.6, rx: 0.14, ry: -0.25, rz: -0.08, esc: 0.96 }),
  dor_de_barriga: (t) => ({ ab: [0.05, 0.05], inf: [0.9, 0.9], esprem: 1, sAlt: [0.6, 0.4], sAng: [1.4, 1.4], franze: 1.2, cerra: 1, abre: 0.12 + 0.1 * Math.sin(t * 6), larg: 1.45,
    sorriso: -1.1, torto: -0.4, verde: 0.8, palido: 0.4, suor: 1.3, enruga: 0.8, rugaTesta: 1, rx: 0.2, rz: tr(t, 33, 0.06), ry: tr(t, 27, 0.04), esc: 0.94, escX: 1.03 }),
  alivio: (t) => ({ ab: [0, 0], inf: [0.3, 0.3], sAlt: [1.0, 1.0], sAng: [0.5, 0.5], abre: 0.6, larg: 0.95, sorriso: 0.7, bico: 0.25, blush: 0.8,
    rx: -0.36 - 0.05 * Math.sin(t * 1.8), rz: 0.12, esc: 1.04 }),
  frio_tremendo: (t) => ({ azul: 1.1, palido: 0.5, ab: [0.9, 0.9], inf: [0.2, 0.2], sAlt: [0.9, 0.9], sAng: [1.0, 1.0], cerra: 1,
    abre: 0.14 * (Math.sin(t * 60) > 0 ? 1 : 0), larg: 1.45, sorriso: -0.7, ranho: 1, vermelho: 0.4,
    rz: tr(t, 47, 0.07), ry: tr(t, 53, 0.06), dy: tr(t, 71, 0.01), rx: 0.08, esc: 0.95 + tr(t, 57, 0.02), escX: 0.96 }),
  desconfiado: (t) => { const v = Math.sin(t * 2.2);
    return { ab: [0.2, 1.0], inf: [0.75, 0.1], px: v > 0 ? 1 : -1, sAlt: [-1.0, 1.4], sAng: [-0.9, 0.2], torto: 1, sorriso: -0.4, larg: 0.85, bico: 0.2,
      rz: 0.16, ry: 0.3 * v, rx: 0.08, escX: 1.02 }; },
  apaixonado: (t) => ({ coracao: 1, coracoes: 1, ab: [1.2, 1.2], olhoEsc: [1.2 + tr(t, 12, 0.12), 1.2 + tr(t, 12, 0.12)], sAlt: [1.0, 1.0], sAng: [0.7, 0.7], sorriso: 1.1, abre: 0.2, blush: 1.3, lingua: 0.15,
    rz: 0.22 * Math.sin(t * 2.5), rx: -0.08, ry: 0.08 * Math.sin(t * 1.2), esc: 1 + 0.03 * Math.sin(t * 5) }),
  chorando: (t) => { const s = Math.abs(Math.sin(t * 8.5));
    return { ab: [0.06, 0.06], inf: [0.8, 0.8], esprem: 0, sAlt: [0.8, 0.8], sAng: [1.5, 1.5], franze: 0.8, abre: 0.75 + 0.45 * s, larg: 1.4, sorriso: -1.5, dentes: 0.4, dentesInf: 0.8,
      tremeLabio: 1.5, lagrima: 1.3, blush: 0.8, vermelho: 0.6, ranho: 0.8, rugaTesta: 1, rx: 0.1 + 0.1 * s, rz: tr(t, 17, 0.05), esc: 0.95 + 0.04 * s }; },
  careta_meme: (t) => ({ ab: [2.0, 0.12], olhoEsc: [1.6, 0.9], inf: [0, 0.8], vesgo: 1.2, pup: 0.6, sAlt: [1.8, -1.0], sAng: [0.3, -1.0], abre: 0.6, torto: 1.4, sorriso: 0.5,
    larg: 1.3, lingua: 1.3, linguaLado: 1.1, dentes: 1, boch: 0.3, rz: -0.3 + 0.06 * Math.sin(t * 6), ry: 0.2, esc: 1.06, escX: 0.95 }),
  bravo: (t) => ({ ab: [0.6, 0.6], inf: [0.5, 0.5], pup: 0.55, sAlt: [-1.1, -1.1], sAng: [-1.7, -1.7], franze: 1.4, cerra: 1, abre: 0.15, larg: 1.35, sorriso: -0.8, labSup: 0.8,
    enruga: 0.9, infla: 1.1, vermelho: 1.4, rx: 0.16, rz: tr(t, 30, 0.04), esc: 0.95, escX: 1.05 }),
  piscadinha: (t) => ({ ab: [1.1, 0], inf: [0.1, 1], esprem: 0, sAlt: [0.9, -0.5], sAng: [0, -0.4], sorriso: 1.1, torto: 0.6, cerra: 0.7, larg: 1.3, boch: 0.25, rz: 0.18, ry: -0.12, blush: 0.4 }),
  sono: (t) => { const b = 0.5 + 0.5 * Math.sin(t * 1.2);
    return { ab: [0.18 * b + 0.04, 0.1 * b + 0.04], inf: [0.2, 0.2], sAlt: [0.4, 0.1], abre: 1.2 * clamp(Math.sin(t * 1.2 + 2) * 1.5 - 0.5), bico: 0.3, rx: 0.2 + 0.12 * b, rz: 0.18 * b, esc: 0.97 + 0.06 * clamp(Math.sin(t * 1.2 + 2)) }; },
  // FAZENDO FORÇA (segurando/soltando o pum): olhos espremidos ><, bochechas infladas, rosto VERMELHO tremendo, cabeça afundando
  fazendo_forca: (t) => ({ ab: [0, 0], inf: [1, 1], esprem: 1, sAlt: [-0.5, -0.4], sAng: [-0.4, -0.5], franze: 1.4, abre: 0, bico: 0.35, larg: 0.85, boch: 1 + tr(t, 23, 0.12),
    vermelho: 1.6 + tr(t, 19, 0.2), suor: 1, enruga: 1, rugaTesta: 0.5, infla: 0.8, rx: 0.18, dy: -0.012, rz: tr(t, 39, 0.05), ry: tr(t, 31, 0.04), esc: 0.9 + tr(t, 27, 0.02), escX: 1.08 }),
  // ALÍVIO PÓS-PUM: olhos revirados de prazer (só o branco), boca aberta "aaahhh", língua de lado, cabeça mole pra trás
  alivio_pos_pum: (t) => ({ ab: [0.55, 0.5], inf: [0.15, 0.15], py: 2.0, px: 0.1, sAlt: [1.2, 1.0], sAng: [0.7, 0.7], abre: 0.75 + 0.1 * Math.sin(t * 2), larg: 1.0, sorriso: 0.6, bico: 0.1,
    lingua: 0.6, linguaLado: -0.6, blush: 1, suor: 0.4, rx: -0.4 - 0.06 * Math.sin(t * 1.6), rz: -0.18 + 0.05 * Math.sin(t * 1.3), esc: 1.05, escX: 0.97 }),
};

function bocaVogal(v, e) {
  e = clamp(e);
  switch ((v || "A").toUpperCase()) {
    case "A": return { abre: 0.95 * e, larg: 1.05, bico: 0, dentes: 0.8, dentesInf: 0.4 };
    case "E": return { abre: 0.5 * e, larg: 1.2, bico: 0, dentes: 1, dentesInf: 0.6, sorriso: 0.2 };
    case "I": return { abre: 0.28 * e, larg: 1.3, bico: 0, dentes: 1, dentesInf: 1, sorriso: 0.35 };
    case "O": return { abre: 0.75 * e, larg: 0.75, bico: 0.55, dentes: 0.3, dentesInf: 0.2 };
    case "U": return { abre: 0.35 * e, larg: 0.55, bico: 1, dentes: 0, dentesInf: 0 };
    default: return { abre: 0.03 * e, larg: 1, bico: 0 };
  }
}

function completo(parcial) { const S = NEUTRO(); for (const k in parcial) S[k] = Array.isArray(parcial[k]) ? parcial[k].slice() : parcial[k]; return S; }
function mistura(A, B, k) {
  const S = {};
  for (const n in A) S[n] = Array.isArray(A[n]) ? A[n].map((v, i) => lerp(v, B[n][i], k)) : lerp(A[n], B[n], k);
  return S;
}
function estadoDe(nome, t) { const f = EXPRESSOES[nome] || EXPRESSOES.neutro; return completo(f(t)); }

// ------------------------------------------------------------------ desenho da camada VIVA
function desenhaSobrancelha(g, RL, s, i, S) {
  const o = RL.o, ex = X(s * OLHO_TH), ey = Y(OLHO_Y), ew = 22 * o.olhos;
  const alt = S.sAlt[i], ang = S.sAng[i];
  const inX = ex - s * ew * 0.95 - s * (-S.franze * 4), outX = ex + s * ew * 1.3;
  const base = ey - 13 - 15 * o.olhos;
  const inY = base - alt * 24 - ang * 19 + S.franze * 6, outY = base - alt * 19 + ang * 10 + 2;
  const mX = (inX + outX) / 2 + s * 4, mY = Math.min(inY, outY) - 5 - alt * 2;
  const [hr, hg, hb] = o.corSobrancelha;
  const gross = 7 * o.sobrancelha;
  for (const fio of RL.fiosSob) {
    const u = fio[0], v = fio[1];
    const bx = (1 - u) * (1 - u) * inX + 2 * u * (1 - u) * mX + u * u * outX;
    const by = (1 - u) * (1 - u) * inY + 2 * u * (1 - u) * mY + u * u * outY;
    const th = gross * (1 - 0.55 * u);
    const x = bx, y = by + v * th;
    const dx = s * (3 + fio[2] * 3), dy = -2 + u * 3 + fio[3] * 2;
    g.strokeStyle = `rgba(${hr * fio[4] | 0},${hg * fio[4] | 0},${hb * fio[4] | 0},${0.55 + 0.4 * fio[2]})`; g.lineWidth = 2;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + dx, y + dy); g.stroke();
  }
  if (o.monocelha) { g.strokeStyle = `rgba(${hr},${hg},${hb},0.6)`; g.lineWidth = 4; g.beginPath(); g.moveTo(X(-0.12), Y(OLHO_Y) - 28); g.lineTo(X(0.12), Y(OLHO_Y) - 28); g.stroke(); }
}

function coracaoPath(g, x, y, r) {
  g.beginPath(); g.moveTo(x, y + r * 0.9);
  g.bezierCurveTo(x - r * 1.6, y - r * 0.1, x - r * 0.7, y - r * 1.3, x, y - r * 0.45);
  g.bezierCurveTo(x + r * 0.7, y - r * 1.3, x + r * 1.6, y - r * 0.1, x, y + r * 0.9); g.closePath();
}

function desenhaOlho(g, RL, s, i, S) {
  const o = RL.o, k = RL.k, ex = X(s * OLHO_TH), ey = Y(OLHO_Y), oe = S.olhoEsc[i], ew = 22 * o.olhos * (0.75 + 0.25 * oe), eh = 9 * o.olhos * oe;
  const ab = S.ab[i], inf = S.inf[i], ang = S.sAng[i];
  const inX = ex - s * ew, outX = ex + s * ew, inY = ey + 1, outY = ey - 1;
  const hu = eh * ab, hl = eh * 0.8 * (1 - 0.8 * inf);
  const pico = clamp(0.1 - ang * 0.4, -0.45, 0.5);
  const upC = [ex + s * ew * pico, ey - 2 * hu], loC = [ex + s * ew * 0.1, ey + 2 * hl];
  // ruga/dobra da pálpebra
  if (ab > 0.2) linha(g, [[inX + s * 3, inY - 3], [upC[0], ey - 2 * hu - 9 - 4 * clamp(ab - 1)], [outX + s * 2, outY - 4]], k(0.58, 0.55), 2.5);
  if (ab < 0.14 && S.esprem > 0.5) {   // olho ESPREMIDO ><
    const px = ex - s * ew * 0.75, w = ew * 1.1;
    g.lineCap = "round"; linha(g, [[px + s * w * 1.6, ey - 14], [px, ey], [px + s * w * 1.6, ey + 12]], "rgba(30,10,10,1)", 6);
    for (let c = 0; c < 3; c++) linha(g, [[ex + s * (ew + 4), ey - 8 + c * 8], [ex + s * (ew + 14), ey - 12 + c * 12]], k(0.5, 0.75), 2.2);
    linha(g, [[ex - ew, ey + 14], [ex, ey + 19], [ex + ew, ey + 14]], k(0.55, 0.7), 2.5);
    return;
  }
  if (ab < 0.14) {   // olho fechado: arco feliz (^) ou pálpebra fechada (u)
    const feliz = inf > 0.5;
    linha(g, [[inX, inY], [ex, ey + (feliz ? -12 : 6)], [outX, outY]], "rgba(40,18,18,0.95)", 3.5);
    for (let c = 0; c < 4; c++) { const u = 0.3 + c * 0.17, x = lerp(inX, outX, u), y = ey + (feliz ? -6 : 4) * 1; linha(g, [[x, y], [x + s * 3, y + (feliz ? 5 : 6)]], "rgba(30,12,12,0.7)", 1.5); }
    if (S.lagrima > 0.3) linha(g, [[inX, inY + 3], [ex, ey + 9], [outX, outY + 3]], `rgba(190,225,255,${0.6 * S.lagrima})`, 3);
    return;
  }
  g.save(); g.beginPath(); g.moveTo(inX, inY); g.quadraticCurveTo(upC[0], upC[1], outX, outY); g.quadraticCurveTo(loC[0], loC[1], inX, inY); g.closePath(); g.clip();
  const gs = g.createLinearGradient(0, ey - hu, 0, ey + hl); gs.addColorStop(0, "#b8aaa4"); gs.addColorStop(0.45, "#efe8e0"); gs.addColorStop(1, "#d6c2ba");
  g.fillStyle = gs; g.fillRect(ex - ew - 4, ey - 30, ew * 2 + 8, 60);
  blob(g, inX + s * 4, ey + 1, 6, 5, "rgba(220,110,110,1)", 0.6);
  blob(g, ex, ey + hl * 0.6, ew * 0.8, 4, "rgba(200,140,130,1)", 0.35);
  let irX = ex + S.px * ew * 0.6 - s * S.vesgo * ew * 0.5, irY = ey - S.py * eh * 0.75 + 1 - Math.max(0, S.py - 1) * eh * 0.6;
  const ir = 8.5 * o.olhos;
  if (S.coracao <= 0.5) {
    const [ia, ib, ic] = o.iris;
    const gi = g.createRadialGradient(irX, irY, 1, irX, irY, ir);
    gi.addColorStop(0, `rgb(${ia * 0.55 | 0},${ib * 0.55 | 0},${ic * 0.55 | 0})`); gi.addColorStop(0.65, `rgb(${ia},${ib},${ic})`); gi.addColorStop(1, "#1a120c");
    g.fillStyle = gi; g.beginPath(); g.arc(irX, irY, ir, 0, 2 * PI); g.fill();
    g.fillStyle = "#070505"; g.beginPath(); g.arc(irX, irY, 3.6 * S.pup * o.olhos, 0, 2 * PI); g.fill();
    if (S.espiral > 0.5) { g.strokeStyle = "#fff"; g.lineWidth = 1.5; g.beginPath(); for (let a = 0; a < 12; a += 0.3) g.lineTo(irX + Math.cos(a + RL.t * 8) * a * 0.7, irY + Math.sin(a + RL.t * 8) * a * 0.7); g.stroke(); }
    g.fillStyle = "rgba(255,255,255,0.95)"; g.fillRect(irX + 2, irY - 5, 3, 3);
  }
  // sombra da pálpebra de cima no globo
  const gl = g.createLinearGradient(0, ey - hu - 2, 0, ey - hu + 7); gl.addColorStop(0, "rgba(50,25,25,0.7)"); gl.addColorStop(1, "rgba(50,25,25,0)");
  g.fillStyle = gl; g.fillRect(ex - ew - 4, ey - 30, ew * 2 + 8, 40);
  if (S.lagrima > 0.2) { g.fillStyle = `rgba(170,215,255,${0.45 * S.lagrima})`; g.fillRect(ex - ew, ey + hl - 4, ew * 2, 6); }
  g.restore();
  // contorno: linha dos cílios em cima (grossa), pálpebra de baixo (fina)
  g.strokeStyle = "rgba(34,16,16,0.95)"; g.lineWidth = 3.2; g.beginPath(); g.moveTo(inX, inY); g.quadraticCurveTo(upC[0], upC[1], outX, outY); g.stroke();
  g.strokeStyle = k(0.55, 0.7); g.lineWidth = 1.6; g.beginPath(); g.moveTo(inX, inY); g.quadraticCurveTo(loC[0], loC[1], outX, outY); g.stroke();
  if (S.coracao > 0.5) { const pul = 1 + 0.12 * Math.sin(RL.t * 12); coracaoPath(g, ex, ey - 2, ew * 0.72 * pul); g.fillStyle = "#e8102e"; g.fill(); g.strokeStyle = "#600010"; g.lineWidth = 2; g.stroke(); g.fillStyle = "rgba(255,210,220,0.95)"; g.fillRect(ex - ew * 0.35, ey - ew * 0.4, 4, 4); }
  if (o.cilios) { g.strokeStyle = "#140a0c"; g.lineWidth = 1.8; for (let c = 0; c < 5; c++) { const u = 0.35 + c * 0.15; const x = (1 - u) * (1 - u) * inX + 2 * u * (1 - u) * upC[0] + u * u * outX, y = (1 - u) * (1 - u) * inY + 2 * u * (1 - u) * upC[1] + u * u * outY; g.beginPath(); g.moveTo(x, y); g.lineTo(x + s * 3, y - 5); g.stroke(); } }
  // bolsa embaixo do olho
  linha(g, [[ex - ew * 0.7, ey + hl + 8], [ex, ey + hl + 12 + 2 * o.idade], [ex + ew * 0.7, ey + hl + 8]], k(0.66, 0.4 + 0.3 * o.idade), 2);
}

function desenhaBoca(g, RL, S) {
  const o = RL.o, k = RL.k;
  const cx = CX + S.torto * 9, my = Y(BOCA_Y);
  const w = 30 * S.larg * (1 - 0.42 * S.bico) * o.boca;
  const treme = S.tremeLabio * Math.sin(RL.t * 40) * 2;
  const h = Math.min(34, S.abre * 36 * (1 - 0.2 * S.bico)) + S.cerra * 8;
  const sm = S.sorriso * 11, tl = S.torto * 9;
  const L = [cx - w, my - sm + tl], R = [cx + w, my - sm - tl];
  const topo = my - h * 0.65 - S.labSup * 8 - (S.sorriso < 0 ? -S.sorriso * 5 : 0) + treme;
  const fundo = my + h * 1.25 + Math.max(0, S.sorriso) * 7 + (S.sorriso < 0 ? S.sorriso * 3 : 0) - treme;
  const upC = [cx + S.labSup * S.torto * 8, 2 * topo - (L[1] + R[1]) / 2], loC = [cx, 2 * fundo - (L[1] + R[1]) / 2];
  const corLab = o.batom || k(0.74, 1), corLab2 = o.batom || k(0.86, 1);
  const azul = S.azul;
  if (h < 2.2) {
    // fechada: lábio de cima, de baixo e a linha
    const lin = my - sm * 0.1 + 1 + Math.max(0, -S.sorriso) * 3;
    g.fillStyle = corLab; g.beginPath(); g.moveTo(L[0], L[1]); g.quadraticCurveTo(cx - w * 0.5, my - 9 - S.bico * 4, cx, my - 6 - S.bico * 4); g.quadraticCurveTo(cx + w * 0.5, my - 9 - S.bico * 4, R[0], R[1]); g.quadraticCurveTo(cx, lin + 2, L[0], L[1]); g.fill();
    g.fillStyle = corLab2; g.beginPath(); g.moveTo(L[0], L[1]); g.quadraticCurveTo(cx, lin + 2, R[0], R[1]); g.quadraticCurveTo(cx, my + 15 + S.bico * 5, L[0], L[1]); g.fill();
    blob(g, cx, my + 7, 9, 2.5, k(1.3), 0.5);
    linha(g, [L, [cx, 2 * lin - (L[1] + R[1]) / 2], R], "rgba(55,20,20,0.95)", 2.2);
  } else {
    g.save(); g.beginPath(); g.moveTo(L[0], L[1]); g.quadraticCurveTo(upC[0], upC[1], R[0], R[1]); g.quadraticCurveTo(loC[0], loC[1], L[0], L[1]); g.closePath();
    g.fillStyle = "#2a0709"; g.fill(); g.clip();
    const yTop = Math.min(topo, (L[1] + R[1]) / 2), yBot = Math.max(fundo, (L[1] + R[1]) / 2);
    blob(g, cx, yBot - 2, w * 0.7, Math.max(3, h * 0.45), "rgba(170,50,60,1)", 0.9);   // língua dentro
    const dente = "#ece4d0";
    if (S.cerra > 0.4) {
      g.fillStyle = dente; g.fillRect(cx - w, yTop - 4, 2 * w, yBot - yTop + 8);
      g.strokeStyle = "rgba(90,70,60,0.8)"; g.lineWidth = 1.5; const mid = (yTop + yBot) / 2 + S.abre * 4;
      g.beginPath(); g.moveTo(cx - w, mid); g.lineTo(cx + w, mid); g.stroke();
      if (S.abre > 0.05) { g.fillStyle = "#2a0709"; g.fillRect(cx - w, mid - S.abre * 10, 2 * w, S.abre * 20); }
      for (let d = -3; d <= 3; d++) { g.beginPath(); g.moveTo(cx + d * w * 0.22, yTop); g.lineTo(cx + d * w * 0.22, yBot); g.stroke(); }
    } else {
      const th = Math.min(10, h * 0.7) * S.dentes;
      if (th > 0.5) { g.fillStyle = dente; g.fillRect(cx - w, yTop - 6, 2 * w, th + 6); g.fillStyle = "rgba(110,90,70,0.7)"; for (let d = -3; d <= 3; d++) g.fillRect(cx + d * w * 0.2, yTop - 6, 1.2, th + 6); }
      const tb = Math.min(8, h * 0.5) * S.dentesInf;
      if (tb > 0.5) { g.fillStyle = "#ddd4bf"; g.fillRect(cx - w * 0.8, yBot - tb, 1.6 * w, tb + 6); }
    }
    if (o.banguela && S.dentes > 0.3) { g.fillStyle = "#1a0405"; g.fillRect(cx + w * 0.22, yTop - 6, w * 0.2, 14); }
    if (o.dentuca && S.dentes > 0.3) { g.fillStyle = dente; g.fillRect(cx - 9, yTop - 6, 8, 16); g.fillRect(cx + 1, yTop - 6, 8, 16); }
    g.restore();
    // lábios em volta
    g.strokeStyle = corLab; g.lineWidth = 6 + S.bico * 4; g.beginPath(); g.moveTo(L[0], L[1]); g.quadraticCurveTo(upC[0], upC[1] - 3, R[0], R[1]); g.stroke();
    g.strokeStyle = corLab2; g.lineWidth = 8 + S.bico * 4; g.beginPath(); g.moveTo(L[0], L[1]); g.quadraticCurveTo(loC[0], loC[1] + 4, R[0], R[1]); g.stroke();
    blob(g, cx, fundo + 6, 8, 2.5, k(1.3), 0.45);
    if (o.dentuca && S.dentes > 0.3) { g.fillStyle = "#ece4d0"; g.fillRect(cx - 9, topo - 2, 8, 12); g.fillRect(cx + 1, topo - 2, 8, 12); }
  }
  // cantos da boca (covinhas)
  for (const P of [L, R]) blob(g, P[0], P[1], 5, 4, k(0.55), 0.6);
  if (S.sorriso > 0.3) for (const s of [-1, 1]) linha(g, [[cx + s * (w + 4), my - sm - 6], [cx + s * (w + 9), my - sm + 2], [cx + s * (w + 5), my - sm + 9]], k(0.6, 0.5 * S.sorriso), 2.5);
  if (azul > 0) { g.globalAlpha = 0.45 * azul; g.fillStyle = "#4060c0"; g.beginPath(); g.ellipse(cx, my + h * 0.3, w + 4, h * 0.9 + 9, 0, 0, 2 * PI); g.fill(); g.globalAlpha = 1; }
  // língua pra fora (pintada; a 3D aparece junto)
  if (S.lingua > 0.05) {
    const lx = cx + S.linguaLado * 10, ly = fundo - 2;
    g.fillStyle = "#d85a6a"; g.beginPath(); g.ellipse(lx, ly + 8 * S.lingua, 13, 6 + 15 * S.lingua, S.linguaLado * 0.4, 0, 2 * PI); g.fill();
    linha(g, [[lx, ly], [lx + S.linguaLado * 3, ly + 16 * S.lingua]], "rgba(150,40,55,0.8)", 2);
    blob(g, lx - 4, ly + 6 * S.lingua, 4, 3, "rgba(255,170,180,1)", 0.6);
  }
  // bigode pintado (por cima do lábio de cima)
  if (o.bigode) {
    const [hr, hg, hb] = o.cabelo; const larg = o.bigode === "fino" ? 0.85 : 1.25, gros = o.bigode === "fino" ? 6 : 13;
    for (const f of RL.fiosBig) {
      const u = f[0], x = CX + u * w * larg + S.torto * 5;
      const yb = my - 7 - h * 0.6 * (1 - u * u) - S.labSup * 6 + Math.abs(u) ** 2 * (o.bigode === "fino" ? -2 : 7) - sm * Math.abs(u) * 0.5;
      const y = yb - f[1] * gros;
      g.strokeStyle = `rgba(${hr * f[2] | 0},${hg * f[2] | 0},${hb * f[2] | 0},0.85)`; g.lineWidth = 1.7;
      g.beginPath(); g.moveTo(x, y); g.lineTo(x + u * 3, y + 6 + f[1] * 3); g.stroke();
    }
  }
}

function desenhaExtras(g, RL, S) {
  const k = RL.k, t = RL.t;
  // rugas da testa (sobrancelha lá em cima / susto)
  const rt = clamp((S.sAlt[0] + S.sAlt[1]) * 0.35 + S.rugaTesta * 0.6);
  if (rt > 0.05) for (let i = 0; i < 3; i++) { const y = Y(0.42 + i * 0.075); linha(g, [[X(-0.42), y + 3], [CX, y - 4], [X(0.42), y + 3]], k(0.6, 0.55 * rt), 2.5); linha(g, [[X(-0.38), y + 6], [CX, y - 1], [X(0.38), y + 6]], k(1.2, 0.4 * rt), 1.5); }
  // "11" entre as sobrancelhas
  if (S.franze > 0.05) for (const s of [-1, 1]) linha(g, [[X(s * 0.05), Y(0.32)], [X(s * 0.065), Y(0.2)]], k(0.55, 0.7 * S.franze), 2.5);
  // nariz franzido (linhas de coelho)
  if (S.enruga > 0.05) for (let i = 0; i < 3; i++) for (const s of [-1, 1]) linha(g, [[X(s * 0.04), Y(0.02 - i * 0.035)], [X(s * 0.12), Y(0.04 - i * 0.04)]], k(0.58, 0.6 * S.enruga), 2);
  // narinas abertas (escuras) quando infla
  if (S.infla > 0.05) for (const s of [-1, 1]) { g.fillStyle = `rgba(30,10,10,${0.8 * S.infla})`; g.beginPath(); g.ellipse(X(s * 0.065), Y(-0.37), KX * 0.05 * (1 + S.infla * 0.5), KY * 0.025 * (1 + S.infla), s * 0.4, 0, 2 * PI); g.fill(); }
  // nariz/bochecha vermelhos, rubor
  const nr = Math.max(S.vermelho, S.azul * 0.7);
  if (nr > 0) blob(g, CX, Y(-0.27), KX * 0.12, KY * 0.08, "rgba(230,60,60,1)", 0.55 * nr);
  if (S.blush > 0) for (const s of [-1, 1]) { blob(g, X(s * 0.58), Y(-0.2), KX * 0.18, KY * 0.08, "rgba(240,70,90,1)", 0.6 * S.blush); if (S.blush > 0.5) for (let c = 0; c < 3; c++) linha(g, [[X(s * (0.5 + c * 0.06)), Y(-0.17)], [X(s * (0.53 + c * 0.06)), Y(-0.23)]], `rgba(200,40,60,${0.6 * S.blush})`, 2); }
  if (S.vermelho > 0) blob(g, CX, Y(0.2), KX * 0.9, KY * 0.6, "rgba(230,40,40,1)", 0.25 * S.vermelho);
  // lágrimas escorrendo
  if (S.lagrima > 0.05) for (const s of [-1, 1]) {
    const x0 = X(s * (OLHO_TH + 0.1)), y0 = Y(OLHO_Y) + 10, comp = 40 + 50 * S.lagrima + 8 * Math.sin(t * 3 + s);
    g.strokeStyle = `rgba(170,215,255,${0.55 * S.lagrima})`; g.lineWidth = 5; g.beginPath(); g.moveTo(x0, y0); g.quadraticCurveTo(x0 + s * 8, y0 + comp * 0.5, x0 + s * 4, y0 + comp); g.stroke();
    g.strokeStyle = `rgba(255,255,255,${0.5 * S.lagrima})`; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x0 - 1, y0 + 4); g.quadraticCurveTo(x0 + s * 7 - 1, y0 + comp * 0.5, x0 + s * 3 - 1, y0 + comp - 6); g.stroke();
  }
  // suor (gotas pintadas + brilho de pele molhada)
  if (S.suor > 0.05) {
    blob(g, CX, Y(0.5), KX * 0.5, KY * 0.12, "rgba(255,255,255,1)", 0.18 * S.suor);
    for (const [th, y, r] of [[0.48, 0.55, 6], [-0.3, 0.62, 4.5], [0.62, 0.3, 4]]) {
      const yy = Y(y) + ((t * 30 * (1 + th)) % 40);
      g.fillStyle = `rgba(200,230,255,${0.85 * S.suor})`; g.beginPath(); g.moveTo(X(th), yy - r * 2.2); g.quadraticCurveTo(X(th) + r * 1.4, yy + r, X(th), yy + r); g.quadraticCurveTo(X(th) - r * 1.4, yy + r, X(th), yy - r * 2.2); g.fill();
      g.fillStyle = `rgba(255,255,255,${S.suor})`; g.fillRect(X(th) - 2, yy - 2, 2, 2);
    }
  }
  // ranho escorrendo
  if (S.ranho > 0.05) {
    const x = X(0.065), y = Y(-0.38), l = 6 + 20 * S.ranho + 4 * Math.sin(t * 2);
    g.fillStyle = "rgba(160,205,70,0.92)"; g.beginPath(); g.moveTo(x - 4, y); g.lineTo(x + 4, y); g.quadraticCurveTo(x + 5, y + l, x, y + l + 4); g.quadraticCurveTo(x - 5, y + l, x - 4, y); g.fill();
    g.fillStyle = "rgba(240,255,200,0.9)"; g.fillRect(x - 2, y + l * 0.5, 2, 3);
  }
}

function redesenha(RL) {
  const S = RL.S, g = RL.hiG;
  g.drawImage(RL.base, 0, 0);
  desenhaExtras(g, RL, S);
  for (const [s, i] of [[-1, 0], [1, 1]]) { desenhaOlho(g, RL, s, i, S); desenhaSobrancelha(g, RL, s, i, S); }
  desenhaBoca(g, RL, S);
  const o = RL.outG; o.imageSmoothingEnabled = true; o.imageSmoothingQuality = "high";
  o.drawImage(RL.hi, 0, 0, TW, TH); o.drawImage(RL.grao, 0, 0);
  RL.tex.needsUpdate = true; RL.sujo = false;
}

// ------------------------------------------------------------------ deformação da malha + objetos 3D
const _c = new THREE.Color();
function aplica(RL) {
  const S = RL.S, M = RL.M;
  for (let id = 0; id < M.P.length; id++) {
    const r = M.P[id], p = RL.P[id].copy(r), tp = M.tipo[id];
    if (tp === 0) {
      const th = Math.atan2(r.x, r.z), fr = clamp((Math.cos(th) + 0.1) / 0.8);
      const yb = M.UV[id][1] * 2.2 - 1.1;      // altura "de descanso" (pela uv)
      // queixo/mandíbula desce com a boca
      const wj = sstep(-0.5, -0.8, yb) * (0.35 + 0.65 * fr);
      p.y -= S.abre * 0.3 * wj * (1 - 0.3 * S.bico); p.z -= S.abre * 0.05 * wj;
      // bico pra frente
      p.z += 0.06 * S.bico * Math.exp(-((th / 0.35) ** 2 + ((yb + 0.62) / 0.12) ** 2));
      // maçãs sobem no sorriso / descem na tristeza
      const wm = Math.exp(-(((Math.abs(th) - 0.7) / 0.3) ** 2 + ((yb + 0.2) / 0.18) ** 2)) * fr;
      p.y += 0.05 * S.sorriso * wm; p.z += 0.03 * Math.max(0, S.sorriso) * wm;
      // bochecha inflada (fazendo força / segurando o ar)
      const wb = Math.exp(-(((Math.abs(th) - 0.62) / 0.38) ** 2 + ((yb + 0.5) / 0.22) ** 2)) * fr;
      p.x += Math.sign(r.x) * 0.13 * S.boch * wb; p.z += 0.08 * S.boch * wb;
      // testa sobe junto com as sobrancelhas
      const ws = Math.exp(-(((yb - 0.28) / 0.1) ** 2)) * fr;
      const lado = r.x < 0 ? 0 : 1;
      p.y += 0.05 * (S.sAlt[lado] + 0.3 * S.sAng[lado]) * ws - 0.03 * S.franze * ws;
    } else if (tp === 3 || tp === 4) {
      const s = tp === 3 ? -1 : 1;
      p.x += s * 0.085 * S.infla; p.y -= 0.015 * S.infla - 0.035 * S.funga; p.z -= 0.015 * S.infla;
    } else if (tp === 2) { p.y += 0.05 * S.funga; p.z -= 0.035 * S.funga; }
    else if (tp === 5) { p.y += 0.02 * S.funga; }
  }
  escreveGeo(RL.geo, M, RL.P);
  // cor da pele (nojo verde, frio azul, pálido, vermelho)
  _c.setRGB(1, 1, 1);
  _c.lerp(new THREE.Color(0.72, 1.0, 0.55), S.verde * 0.75);
  _c.lerp(new THREE.Color(0.72, 0.86, 1.2), S.azul * 0.7);
  _c.lerp(new THREE.Color(1.12, 1.1, 1.12), S.palido * 0.6);
  _c.lerp(new THREE.Color(1.2, 0.72, 0.66), clamp(S.vermelho * 0.4, 0, 0.75));
  RL.mat.color.copy(_c);
  // pose da cabeça (somada à pose do pescoço do boneco)
  const H = RL.grupo; H.rotation.set(S.rx, S.ry, S.rz); H.position.y = RL.y0 + S.dy; H.scale.set(S.escX, S.esc, S.escX);
  // língua 3D
  const L = RL.lingua; L.visible = S.lingua > 0.35;
  if (L.visible) { const kk = S.lingua; L.position.set(S.linguaLado * 0.12 + S.torto * 0.07, -0.7 - S.abre * 0.13, 0.7 + 0.08 * kk); L.rotation.set(1.1 + 0.3 * kk, 0, -S.linguaLado * 0.5); L.scale.set(1, 0.4 + 0.9 * kk, 1); }
  // lágrimas e suor caindo (3D), corações voando
  const t = RL.t;
  RL.gotas.forEach((d, i) => {
    const ehSuor = i >= 4; const q = ehSuor ? S.suor : S.lagrima;
    d.visible = q > (ehSuor ? 0.3 : 0.7); if (!d.visible) return;
    const f = ((t * (ehSuor ? 0.7 : 1.3) + i * 0.37) % 1);
    if (ehSuor) d.position.set(0.55 + (i - 4) * -0.95, 0.55 - f * 0.8, 0.74 - f * 0.05);
    else { const s = i % 2 ? 1 : -1; d.position.set(s * (0.5 + f * 0.08), -0.02 - f * 0.75, 0.78 - f * 0.08); }
    d.scale.setScalar(0.7 + 0.5 * Math.sin(f * PI));
  });
  RL.coracoes.forEach((c, i) => {
    c.visible = S.coracoes > 0.5; if (!c.visible) return;
    const f = (t * 0.5 + i / 3) % 1, a = i * 2.1 + t * 1.5;
    c.position.set(Math.cos(a) * 0.95, 0.1 + f * 1.0, 0.45 + Math.sin(a) * 0.4); c.scale.setScalar(0.3 * Math.sin(f * PI) + 0.05); c.rotation.set(0, Math.sin(t * 3 + i) * 0.5, Math.sin(t * 2 + i) * 0.3);
  });
  RL.sujo = true;
}

// ------------------------------------------------------------------ criação
export function criaRostoLowPoly(bon, op = {}) {
  const J = bon.userData.J;
  const o = {
    pele: [196, 140, 104], cabelo: [40, 30, 24], iris: [80, 56, 36], penteado: "curto", bigode: false, barba: 0.6, idade: 0, olheira: 0.6,
    largura: 1, queixo: 1, macas: 1, nariz: 1, narizLarg: 1, orelha: 1, orelhudo: false, olhos: 1.22, boca: 1.2, sobrancelha: 1.25, monocelha: false,
    oculos: false, bone: false, batom: null, cilios: false, sardas: false, pinta: false, dentuca: false, banguela: false, coque: false, seed: 7, escala: 0.135, ...op,
  };
  if (op.careca) o.penteado = "careca";
  if (o.barba === true) o.barba = 1;
  o.corSobrancelha = o.sobrancelhaCor || (o.penteado === "careca" ? [70, 52, 40] : o.cabelo);
  // some com a cabeça antiga (fica invisível; J.cab continua servindo de alvo de câmera)
  J.cab.visible = false;
  const pesc = J.pescocoMalha || J.pescoco.children.find((c) => c.isMesh && c !== J.cab);
  if (pesc) { pesc.scale.set(o.pescoco ?? 1.45, 1, o.pescoco ?? 1.35); pesc.material = new THREE.MeshLambertMaterial({ color: new THREE.Color(o.pele[0] / 255, o.pele[1] / 255, o.pele[2] / 255).convertSRGBToLinear().multiplyScalar(0.78) }); }
  J.pescoco.children.forEach((ch) => { if (ch !== J.cab && ch !== (J.pescocoMalha || J.pescoco.children.find((c) => c.isMesh && c !== J.cab))) ch.visible = false; });
  if (bon.userData.RL) bon.userData.RL.grupo.removeFromParent();
  const R = rng(o.seed * 13 + 5);
  const M = moldeCabeca(o);
  const P = M.P.map((p) => p.clone());
  const geo = geoDeMolde(M);
  const hi = novoCanvas(HW, HH), out = novoCanvas(TW, TH);
  const tex = new THREE.CanvasTexture(out); tex.colorSpace = THREE.SRGBColorSpace; tex.magFilter = THREE.NearestFilter; tex.minFilter = THREE.LinearFilter; tex.generateMipmaps = false;
  tex.wrapS = THREE.RepeatWrapping; tex.wrapT = THREE.ClampToEdgeWrapping;
  const mat = new THREE.MeshLambertMaterial({ map: tex });
  const cab = new THREE.Mesh(geo, mat); cab.castShadow = true; cab.receiveShadow = true;
  const grupo = new THREE.Group(); grupo.position.set(0, 0.11, 0); J.pescoco.add(grupo);
  const cabeca = new THREE.Group(); cabeca.position.set(0, 0.098, 0.012); cabeca.scale.setScalar(o.escala); grupo.add(cabeca);
  cabeca.add(cab);
  const RL = { o, M, P, geo, mat, tex, hi, hiG: hi.getContext("2d"), out, outG: out.getContext("2d"), base: null, grao: granulado(o.seed + 3), k: pele(o),
    grupo, cabeca, malha: cab, y0: 0.11, t: 0, S: NEUTRO(), sujo: true, nuvem: null };
  RL.base = pintaBase(o);
  RL.fiosSob = Array.from({ length: 150 }, () => [R(), R() - 0.5, R(), R() - 0.5, 0.45 + R() * 0.5]);
  RL.fiosBig = Array.from({ length: o.bigode === "fino" ? 160 : 420 }, () => [R() * 2 - 1, R(), 0.5 + R() * 0.6]);
  // cabelo
  const est = o.bone && o.penteado !== "careca" ? (o.penteado === "black" ? "black" : "curto") : o.penteado;
  if (est !== "careca") {
    const hg = cascaCabelo(o, est);
    if (hg) { const hm = new THREE.Mesh(hg, new THREE.MeshLambertMaterial({ map: texCabelo(o.cabelo, o.seed, est), side: THREE.DoubleSide })); hm.castShadow = true; cabeca.add(hm); RL.cabelo = hm; }
  }
  if (o.coque) { const c = new THREE.Mesh(new THREE.IcosahedronGeometry(0.34, 1), new THREE.MeshLambertMaterial({ map: texCabelo(o.cabelo, o.seed + 1, "curto"), flatShading: true })); c.position.set(0, 0.95, -0.55); cabeca.add(c); }
  // bigodão 3D
  if (o.bigode === "bigodao") {
    const pts = [[-0.42, -0.66, 0.66], [-0.26, -0.5, 0.78], [0, -0.45, 0.86], [0.26, -0.5, 0.78], [0.42, -0.66, 0.66]].map((p) => new THREE.Vector3(...p));
    const tg = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 8, 0.075, 4, false); tg.scale(1, 0.8, 1);
    const bm = new THREE.Mesh(tg, new THREE.MeshLambertMaterial({ map: texCabelo(o.cabelo, o.seed + 2, "curto"), flatShading: true })); cabeca.add(bm);
  }
  // boné
  if (o.bone) {
    const bm = new THREE.MeshLambertMaterial({ color: o.bone, flatShading: true });
    const copa = new THREE.Mesh(new THREE.SphereGeometry(1, 12, 5, 0, 2 * PI, 0, PI * 0.5), bm); copa.scale.set(0.91, 0.62, 0.96); copa.position.set(0, 0.38, -0.05); copa.rotation.x = -0.12; cabeca.add(copa);
    const aba = new THREE.Mesh(new THREE.CylinderGeometry(0.56, 0.56, 0.045, 10, 1, false, -PI / 2, PI), bm); aba.scale.set(1, 1, 0.85); aba.position.set(0, 0.46, 0.7); aba.rotation.x = o.abaReta ? 0.02 : 0.18; cabeca.add(aba);
    const bt = new THREE.Mesh(new THREE.SphereGeometry(0.07, 5, 3), bm); bt.position.set(0, 0.99, -0.08); cabeca.add(bt);
    if (o.boneLogo) { const lg = new THREE.Mesh(new THREE.CircleGeometry(0.1, 6), new THREE.MeshBasicMaterial({ color: o.boneLogo })); lg.position.set(0, 0.68, 0.79); lg.rotation.x = -0.5; cabeca.add(lg); }
  }
  // óculos
  if (o.oculos) {
    const fm = new THREE.MeshLambertMaterial({ color: o.oculosCor ?? 0x1a1410, flatShading: true });
    const lm = new THREE.MeshBasicMaterial({ color: o.oculos === "escuro" ? 0x101018 : 0xc8e0ff, transparent: true, opacity: o.oculos === "escuro" ? 0.88 : 0.18, depthWrite: false });
    const redondo = o.oculos === "redondo";
    for (const s of [-1, 1]) {
      const ar = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.018, 3, redondo ? 10 : 4), fm); ar.position.set(s * 0.37, 0.1, 0.82); if (!redondo) { ar.rotation.z = PI / 4; ar.scale.set(1.2, 0.8, 1); } cabeca.add(ar);
      const le = new THREE.Mesh(new THREE.CircleGeometry(0.17, redondo ? 10 : 4), lm); le.position.copy(ar.position); le.position.z -= 0.005; le.rotation.z = ar.rotation.z; le.scale.copy(ar.scale); cabeca.add(le);
      const haste = new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.022, 0.8), fm); haste.position.set(s * 0.8, 0.12, 0.4); haste.rotation.y = s * 0.12; cabeca.add(haste);
    }
    const ponte = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.022, 0.022), fm); ponte.position.set(0, 0.14, 0.84); cabeca.add(ponte);
  }
  // língua 3D, gotas, corações
  const lingua = new THREE.Mesh(new THREE.CapsuleGeometry(0.1, 0.16, 2, 6), new THREE.MeshLambertMaterial({ color: 0xd85566, flatShading: true }));
  lingua.geometry.translate(0, 0.12, 0); lingua.geometry.scale(1.15, 0.85, 0.7); lingua.visible = false; cabeca.add(lingua); RL.lingua = lingua;
  const gm = new THREE.MeshLambertMaterial({ color: 0xb8e0ff, emissive: 0x204060, flatShading: true, transparent: true, opacity: 0.85 });
  RL.gotas = Array.from({ length: 6 }, () => { const d = new THREE.Mesh(new THREE.OctahedronGeometry(0.05, 0), gm); d.scale.y = 1.4; d.visible = false; cabeca.add(d); return d; });
  const cs = new THREE.Shape(); cs.moveTo(0, -0.5); cs.bezierCurveTo(-0.9, 0.1, -0.4, 0.75, 0, 0.3); cs.bezierCurveTo(0.4, 0.75, 0.9, 0.1, 0, -0.5);
  const cg = new THREE.ShapeGeometry(cs, 3), cm = new THREE.MeshBasicMaterial({ color: 0xff2a50, side: THREE.DoubleSide });
  RL.coracoes = Array.from({ length: 3 }, () => { const c = new THREE.Mesh(cg, cm); c.visible = false; cabeca.add(c); return c; });
  // redesenha a textura logo antes de desenhar (uma vez por mudança de estado)
  const antes = () => { if (RL.sujo) redesenha(RL); };
  cab.onBeforeRender = antes;
  bon.userData.RL = RL;
  aplica(RL); redesenha(RL);
  return RL;
}

// ------------------------------------------------------------------ API de animação
export function expressao(bon, nome, t = 0, k = 1, op = {}) {
  const RL = bon.userData.RL; RL.t = t; RL.nome = nome;
  RL.S = mistura(estadoDe("neutro", t), estadoDe(nome, t), clamp(k, 0, 1.5));
  if (!op.semPiscar) piscar(bon, t, 1, true);
  aplica(RL); return RL.S;
}
export function transicao(bon, a, b, t, k, op = {}) {
  const RL = bon.userData.RL; RL.t = t; RL.nome = k < 0.5 ? a : b;
  RL.S = mistura(estadoDe(a, t), estadoDe(b, t), sstep(0, 1, k));
  if (!op.semPiscar) piscar(bon, t, 1, true);
  aplica(RL); return RL.S;
}
export function olhar(bon, x = 0, y = 0) { const RL = bon.userData.RL; RL.S.px = clamp(x, -1, 1); RL.S.py = clamp(y, -1, 2); RL.sujo = true; }
// piscada automática: a cada ~2,5–4 s, fecha em 0,07 s e abre em 0,1 s
export function piscar(bon, t, forca = 1, interno = false) {
  const RL = bon.userData.RL, sd = RL.o.seed;
  let b = 0;
  for (const kk of [Math.floor(t / 3.1), Math.floor(t / 3.1) - 1]) {
    const t0 = kk * 3.1 + 0.4 + h1(kk + sd) * 2.2, d = t - t0;
    if (d > 0 && d < 0.06) b = Math.max(b, d / 0.06); else if (d >= 0.06 && d < 0.14) b = 1; else if (d >= 0.14 && d < 0.24) b = Math.max(b, 1 - (d - 0.14) / 0.1);
  }
  b *= forca;
  if (b > 0) for (const i of [0, 1]) if (RL.S.ab[i] > 0.15) { RL.S.ab[i] *= 1 - b; RL.S.inf[i] = Math.max(RL.S.inf[i], 0.6 * b); RL.S.sAlt[i] -= 0.25 * b; }
  if (!interno) RL.sujo = true;
  return b;
}
export function falar(bon, env = 0, vogal) {
  const RL = bon.userData.RL; const v = vogal || VOGAIS[Math.floor(RL.t * 7) % VOGAIS.length];
  const B = bocaVogal(v, env);
  for (const n in B) RL.S[n] = B[n];
  RL.S.sorriso = Math.max(RL.S.sorriso, B.sorriso || 0);
  aplica(RL);
}
export function atualizaRosto(bon) { const RL = bon.userData.RL; if (RL) redesenha(RL); }

// ------------------------------------------------------------------ pum verde entrando no nariz
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _q = new THREE.Quaternion();
export function nuvemNoNariz(cena, bon, t, k = 1) {
  const RL = bon.userData.RL;
  if (!RL.nuvem) {
    const g = new THREE.Group(); const R = rng(RL.o.seed + 77);
    const mats = [0x8be04a, 0x6cc23a, 0xa8f060].map((c) => new THREE.MeshLambertMaterial({ color: c, emissive: 0x2a5a10, flatShading: true, transparent: true, opacity: 0.82, depthWrite: false }));
    g.userData.bolhas = Array.from({ length: 16 }, (_, i) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), mats[i % 3]); m.userData = { r: R(), r2: R() }; g.add(m); return m; });
    g.userData.nuvemMae = Array.from({ length: 5 }, (_, i) => { const m = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), mats[i % 3]); m.userData = { r: R(), r2: R() }; g.add(m); return m; });
    cena.add(g); RL.nuvem = g;
  }
  const g = RL.nuvem; g.visible = k > 0.01; if (!g.visible) return g;
  bon.updateMatrixWorld(true);
  // narina (vértice da base do nariz) e direções da cabeça no mundo
  const nar = RL.cabeca.localToWorld(_a.copy(RL.P[RL.M.nariz.base]).add(new THREE.Vector3(0.06, -0.02, 0)));
  RL.cabeca.getWorldQuaternion(_q);
  const fr = new THREE.Vector3(0, 0, 1).applyQuaternion(_q), up = new THREE.Vector3(0, 1, 0).applyQuaternion(_q), sd = new THREE.Vector3(1, 0, 0).applyQuaternion(_q);
  const e = RL.o.escala;
  const fonte = nar.clone().addScaledVector(fr, e * 1.25).addScaledVector(up, -e * 0.85).addScaledVector(sd, e * (0.75 + 0.15 * Math.sin(t * 1.3)));
  const ctrl = nar.clone().addScaledVector(fr, e * 0.75).addScaledVector(up, -e * 0.5).addScaledVector(sd, e * (0.3 + 0.2 * Math.sin(t * 2.1)));
  g.userData.bolhas.forEach((m, i) => {
    const s = (t * 0.85 + i / 16) % 1, u = 1 - s;
    _b.set(0, 0, 0).addScaledVector(fonte, u * u).addScaledVector(ctrl, 2 * u * s).addScaledVector(nar, s * s);
    _b.addScaledVector(up, Math.sin(t * 6 + i * 1.7) * e * 0.12 * u).addScaledVector(sd, Math.cos(t * 5 + i) * e * 0.12 * u);
    m.position.copy(_b);
    const tam = e * (0.07 + 0.1 * m.userData.r) * (1 - 0.6 * s) * Math.min(1, (1 - s) * 12) * k;
    m.scale.setScalar(Math.max(1e-4, tam)); m.rotation.set(t * 2 + i, t * 1.3 + m.userData.r2 * 6, 0);
  });
  g.userData.nuvemMae.forEach((m, i) => {
    const a = i * 1.26 + t * 0.6;
    m.position.copy(fonte).addScaledVector(sd, Math.cos(a) * e * 0.3).addScaledVector(up, Math.sin(a * 1.3) * e * 0.2 - e * 0.1).addScaledVector(fr, Math.sin(a) * e * 0.2);
    m.scale.setScalar(e * (0.15 + 0.07 * m.userData.r + 0.03 * Math.sin(t * 4 + i)) * k); m.rotation.set(t + i, t * 0.7, i);
  });
  return g;
}
