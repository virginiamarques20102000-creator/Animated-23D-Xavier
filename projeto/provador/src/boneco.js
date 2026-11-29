// Bonecos 2D chapados (cabeça redonda branca, contorno escuro fino, corpo de feijão com textura, braços e
// pernas de palito), desenhados num canvas a cada quadro e colocados no mundo 3D como um cartão que
// sempre olha para a câmera, com sombra de verdade no chão.
import * as THREE from "three";
import { clamp, lerp, hash } from "./util.js";

const PX = 512; // pixels por metro no cartão
const CW = 900, CH = 1100; // canvas: 1,76 m x 2,15 m
const OX = CW / 2, OY = CH - 40; // pés
const TINTA = "#121118";

export const POSE_PADRAO = () => ({
  dir: 0,            // -1 olha para a esquerda, +1 para a direita (rosto vira de lado)
  incl: 0,           // inclinação do tronco (rad), positivo = para a direita
  agacha: 0,         // 0..1 dobra os joelhos
  quadril: 0,        // deslocamento do quadril em x (px)
  respira: 0,
  bE: [-0.24, 0.14], bD: [0.24, -0.14],   // braços: ângulo do ombro e do cotovelo (rad, 0 = para baixo, + = para a direita)
  pE: [0.06, 0], pD: [-0.06, 0],        // pernas: ângulo do quadril e do joelho
  sentado: false,
  olhos: "ponto", sobr: 0.15, boca: "reta", fala: 0, piscar: 0, suor: 0, estrelas: 0, rubor: 0,
  chapeuY: 0, chapeuRot: 0, semChapeu: false, caneca: false, pedra: false,
  cab: 0,            // giro da cabeça sobre o pescoço (atraso/acompanhamento, rad)
  gestoD: null, gD: 0, gestoE: null, gE: 0, // gestos com a mão: "boca", "queixo", "cabeca" (0..1 = quanto)
  membroCor: "#3b3742",
});

// braço/perna: traço grosso com CONTORNO preto e miolo cinza-escuro (como nas referências)
let COR_MEMBRO = "#3b3742";
function membro(g, x, y, a1, a2, l1, l2, w) {
  const kx = x + Math.sin(a1) * l1, ky = y + Math.cos(a1) * l1;
  const ex = kx + Math.sin(a1 + a2) * l2, ey = ky + Math.cos(a1 + a2) * l2;
  // uma curva só (estilo "mangueira", como desenhado à mão): passa pelo cotovelo/joelho sem fazer quina
  const cx = 2 * kx - (x + ex) / 2, cy = 2 * ky - (y + ey) / 2;
  g.lineCap = "round"; g.lineJoin = "round";
  g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(cx, cy, ex, ey);
  g.lineWidth = w + 13; g.strokeStyle = TINTA; g.stroke();
  g.lineWidth = w; g.strokeStyle = COR_MEMBRO; g.stroke();
  return [ex, ey, a1 + a2];
}
// cinemática inversa de 2 segmentos: ângulos para a mão chegar em (tx, ty)
function ik(x, y, tx, ty, l1, l2, dobra) {
  const dx = tx - x, dy = ty - y, d = Math.min(Math.hypot(dx, dy), l1 + l2 - 1);
  const base = Math.atan2(dx, dy);
  const c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1);
  const a1 = base + dobra * Math.acos(c);
  const c2 = clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1);
  const a2 = -dobra * (Math.PI - Math.acos(c2));
  return [a1, a2];
}
const mixA = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)];
function mao(g, x, y, r) { g.fillStyle = COR_MEMBRO; g.beginPath(); g.arc(x, y, r + 1, 0, Math.PI * 2); g.fill(); g.lineWidth = 8; g.strokeStyle = TINTA; g.stroke(); }
function pe(g, x, y, lado) { g.fillStyle = COR_MEMBRO; g.beginPath(); g.ellipse(x + lado * 12, y + 2, 25, 13, 0, 0, Math.PI * 2); g.fill(); g.lineWidth = 8; g.strokeStyle = TINTA; g.stroke(); }

// corpo de feijão: mais largo embaixo, ombros arredondados
function feijao(g, cx, topo, base, wTop, wBot, cor, listras, detalhes) {
  g.save();
  const p = new Path2D();
  p.moveTo(cx - wTop * 0.55, topo + 10);
  p.bezierCurveTo(cx - wTop * 0.6, topo - 18, cx + wTop * 0.6, topo - 18, cx + wTop * 0.55, topo + 10);
  p.bezierCurveTo(cx + wBot * 0.62, topo + (base - topo) * 0.45, cx + wBot * 0.62, base + 6, cx, base + 8);
  p.bezierCurveTo(cx - wBot * 0.62, base + 6, cx - wBot * 0.62, topo + (base - topo) * 0.45, cx - wTop * 0.55, topo + 10);
  g.fillStyle = cor; g.fill(p);
  g.clip(p);
  // textura de listras finas (tecido)
  if (listras) { g.strokeStyle = listras; g.lineWidth = 3; for (let x = cx - wBot; x < cx + wBot; x += 11) { g.beginPath(); g.moveTo(x, topo - 20); g.lineTo(x + 6, base + 20); g.stroke(); } }
  // sombreado: lado da sombra mais escuro, brilho no ombro
  const gr = g.createLinearGradient(cx - wBot * 0.6, 0, cx + wBot * 0.6, 0);
  gr.addColorStop(0, "rgba(255,255,255,0.10)"); gr.addColorStop(0.6, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,0.22)");
  g.fillStyle = gr; g.fillRect(cx - wBot, topo - 30, wBot * 2, base - topo + 60);
  if (detalhes) detalhes(g);
  g.restore();
  g.lineWidth = 10.5; g.strokeStyle = TINTA; g.stroke(p);
}

function cabeca(g, cx, cy, R, P, extra) {
  // cabeça branca com sombreado suave
  const gr = g.createRadialGradient(cx - R * 0.35, cy - R * 0.4, R * 0.1, cx, cy, R * 1.05);
  gr.addColorStop(0, "#fbfaf6"); gr.addColorStop(0.7, "#f1eee6"); gr.addColorStop(1, "#d9d4c9");
  g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, R, 0, Math.PI * 2); g.fill();
  g.lineWidth = 11; g.strokeStyle = TINTA; g.stroke();
  const fx = cx + P.dir * R * 0.32, fy = cy + R * 0.05;
  const ex = R * 0.34 * (1 - Math.abs(P.dir) * 0.25);
  // rubor
  if (P.rubor) { g.fillStyle = `rgba(240,120,120,${0.35 * P.rubor})`; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(fx + s * ex * 1.25, fy + R * 0.28, R * 0.16, R * 0.09, 0, 0, Math.PI * 2); g.fill(); } }
  // olhos
  g.fillStyle = TINTA; g.strokeStyle = TINTA;
  const pisc = P.piscar;
  for (const s of [-1, 1]) {
    const x = fx + s * ex, y = fy - R * 0.06;
    if (P.olhos === "choque") {
      g.fillStyle = "#fff"; g.lineWidth = 9; g.beginPath(); g.arc(x, y, R * 0.21, 0, Math.PI * 2); g.fill(); g.stroke();
      g.fillStyle = TINTA; g.beginPath(); g.arc(x + P.dir * 3, y, R * 0.06, 0, Math.PI * 2); g.fill();
    } else if (P.olhos === "espiral") {
      g.lineWidth = 3.5; g.beginPath(); for (let a = 0; a < 12; a += 0.3) { const r = a * R * 0.016; g.lineTo(x + Math.cos(a + s) * r, y + Math.sin(a + s) * r); } g.stroke();
    } else if (P.olhos === "feliz") {
      g.lineWidth = 5; g.beginPath(); g.arc(x, y + R * 0.05, R * 0.1, Math.PI * 1.1, Math.PI * 1.9); g.stroke();
    } else if (pisc > 0.5 || P.olhos === "fechado" || (s < 0 && P.piscadela > 0.5)) {
      g.lineWidth = 6; g.beginPath(); g.arc(x, y - R * 0.04, R * 0.12, Math.PI * 0.15, Math.PI * 0.85); g.stroke();
    } else {
      // olho: bolinha branca com anel preto e pupila (dá destaque); "meio" = pálpebra caída
      const r = R * 0.135;
      g.fillStyle = "#fff"; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
      g.fillStyle = TINTA; g.beginPath(); g.arc(x + P.dir * r * 0.35, y + r * 0.1, r * 0.5, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#fff"; g.beginPath(); g.arc(x + P.dir * r * 0.35 - r * 0.18, y - r * 0.12, r * 0.15, 0, Math.PI * 2); g.fill();
      if (P.olhos === "meio") { g.fillStyle = "#ece8de"; g.beginPath(); g.arc(x, y, r + 1, Math.PI, Math.PI * 2); g.fill(); g.lineWidth = 7; g.strokeStyle = TINTA; g.beginPath(); g.moveTo(x - r * 1.15, y); g.lineTo(x + r * 1.15, y); g.stroke(); }
      g.lineWidth = 7; g.strokeStyle = TINTA; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.stroke();
    }
  }
  // sobrancelhas (fazem metade da emoção): sobr > 0 bravo, < 0 preocupado
  g.lineWidth = R * 0.12; g.lineCap = "round";
  for (const s of [-1, 1]) {
    const x = fx + s * ex, y = fy - R * 0.32 - (P.olhos === "choque" ? R * 0.08 : 0);
    const inc = P.sobr * 0.45 * s;
    g.beginPath(); g.moveTo(x - R * 0.13, y - Math.tan(-inc) * R * 0.13 * -1); g.lineTo(x + R * 0.13, y + Math.tan(-inc) * R * 0.13 * -1); g.stroke();
  }
  extra && extra.rostoAntesBoca && extra.rostoAntesBoca(g, fx, fy, R, ex);
  // boca
  const by = fy + R * 0.38, bx = fx + P.dir * R * 0.04;
  g.lineWidth = 5; g.strokeStyle = TINTA;
  const ab = P.fala > 0 ? P.fala : 0;
  if (P.boca === "aberta" || P.boca === "grito" || ab > 0.15) {
    const h = R * (P.boca === "grito" ? 0.24 : 0.08 + ab * 0.12), w = R * (P.boca === "grito" ? 0.16 : 0.13);
    g.fillStyle = "#5a1a1a"; g.beginPath(); g.ellipse(bx, by + h * 0.2, w, h, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    g.fillStyle = "#e46a6a"; g.beginPath(); g.ellipse(bx, by + h * 0.75, w * 0.6, h * 0.3, 0, 0, Math.PI); g.fill();
  } else if (P.boca === "riso") {
    g.fillStyle = "#5a1a1a"; g.beginPath(); g.moveTo(bx - R * 0.2, by - R * 0.04); g.quadraticCurveTo(bx, by + R * 0.34, bx + R * 0.2, by - R * 0.04); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#fff"; g.fillRect(bx - R * 0.15, by - R * 0.03, R * 0.3, R * 0.06);
  } else if (P.boca === "dentes") {
    g.fillStyle = "#fff"; g.beginPath(); g.roundRect(bx - R * 0.17, by - R * 0.06, R * 0.34, R * 0.13, 5); g.fill(); g.stroke();
    g.lineWidth = 2.5; for (let k = -1; k <= 1; k++) { g.beginPath(); g.moveTo(bx + k * R * 0.085, by - R * 0.06); g.lineTo(bx + k * R * 0.085, by + R * 0.07); g.stroke(); }
    g.beginPath(); g.moveTo(bx - R * 0.17, by + R * 0.005); g.lineTo(bx + R * 0.17, by + R * 0.005); g.stroke();
  } else if (P.boca === "triste") {
    g.beginPath(); g.arc(bx, by + R * 0.12, R * 0.12, Math.PI * 1.15, Math.PI * 1.85); g.stroke();
  } else if (P.boca === "reta") {
    g.beginPath(); g.moveTo(bx - R * 0.1, by); g.lineTo(bx + R * 0.1, by); g.stroke();
  } else { // sorriso de canto
    g.beginPath(); g.moveTo(bx - R * 0.12, by - R * 0.01); g.quadraticCurveTo(bx + R * 0.02, by + R * 0.1, bx + R * 0.14, by - R * 0.06); g.stroke();
  }
  extra && extra.rosto && extra.rosto(g, fx, fy, R, ex);
  // gota de suor
  if (P.suor > 0) {
    g.globalAlpha = P.suor; g.fillStyle = "#8fd0ff"; g.lineWidth = 3;
    const x = cx + R * 0.78 * (P.dir >= 0 ? -1 : 1), y = cy - R * 0.45;
    g.beginPath(); g.moveTo(x, y - R * 0.18); g.quadraticCurveTo(x + R * 0.13, y + R * 0.05, x, y + R * 0.08); g.quadraticCurveTo(x - R * 0.13, y + R * 0.05, x, y - R * 0.18); g.fill(); g.stroke();
    g.globalAlpha = 1;
  }
  // estrelinhas girando (tontura)
  if (P.estrelas > 0) {
    for (let k = 0; k < 4; k++) {
      const a = P.estrelas * 5 + k * Math.PI / 2, x = cx + Math.cos(a) * R * 1.1, y = cy - R * 1.05 + Math.sin(a) * R * 0.25;
      estrela(g, x, y, R * 0.14, "#ffd93b");
    }
  }
}

export function estrela(g, x, y, r, cor, pontas = 5) {
  g.beginPath();
  for (let i = 0; i < pontas * 2; i++) { const a = (i / (pontas * 2)) * Math.PI * 2 - Math.PI / 2, rr = i % 2 ? r * 0.45 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); }
  g.closePath(); g.fillStyle = cor; g.fill(); g.lineWidth = 3; g.strokeStyle = TINTA; g.stroke();
}

// ---------- figurinos ----------
export const LAMPIAO = {
  pele: "#f3efe6", corpo: "#a87a48", listras: "rgba(70,45,20,0.18)", altura: 1, membro: "#4a3d33",
  detalhes(g, cx, topo, base, w) {
    // cartucheiras cruzadas com balas de latão
    for (const s of [-1, 1]) {
      g.save(); g.translate(cx, (topo + base) / 2 - 10); g.rotate(s * 0.62);
      g.fillStyle = "#4e301a"; g.fillRect(-w * 0.9, -11, w * 1.8, 22);
      g.fillStyle = "#e0b04a"; for (let x = -w * 0.85; x < w * 0.85; x += 12) { g.fillRect(x, -7, 6, 14); }
      g.restore();
    }
    g.fillStyle = "#3b2616"; g.fillRect(cx - w, base - 52, w * 2, 20); // cinturão
    g.fillStyle = "#d9b35a"; g.fillRect(cx - 11, base - 52, 22, 20);
  },
  pescoco(g, cx, y) { // lenço vermelho
    g.fillStyle = "#c8302a"; g.beginPath(); g.moveTo(cx - 40, y - 8); g.lineTo(cx + 40, y - 8); g.lineTo(cx + 5, y + 38); g.closePath(); g.fill();
    g.lineWidth = 4.5; g.strokeStyle = TINTA; g.stroke();
  },
  rosto(g, fx, fy, R, ex) { // óculos redondos
    g.lineWidth = 4; g.strokeStyle = "#2b2a33";
    for (const s of [-1, 1]) { g.beginPath(); g.arc(fx + s * ex, fy - R * 0.06, R * 0.2, 0, Math.PI * 2); g.stroke(); g.fillStyle = "rgba(190,220,255,0.18)"; g.fill(); }
    g.beginPath(); g.moveTo(fx - ex + R * 0.2, fy - R * 0.08); g.quadraticCurveTo(fx, fy - R * 0.16, fx + ex - R * 0.2, fy - R * 0.08); g.stroke();
    g.strokeStyle = "rgba(255,255,255,0.9)"; g.lineWidth = 3;
    for (const s of [-1, 1]) { g.beginPath(); g.arc(fx + s * ex, fy - R * 0.06, R * 0.14, -2.4, -1.7); g.stroke(); }
  },
  chapeu(g, cx, cy, R, P) { // chapéu de couro de meia-lua com a estrela no meio
    g.save(); g.translate(cx, cy - R * 0.6 + P.chapeuY); g.rotate(P.chapeuRot);
    const w = R * 1.22, h = R * 0.78;
    g.fillStyle = "#5b3519"; g.beginPath(); g.ellipse(0, R * 0.12, w * 0.98, R * 0.17, 0, 0, Math.PI * 2); g.fill(); g.lineWidth = 5; g.strokeStyle = TINTA; g.stroke();
    const gr = g.createLinearGradient(0, -h, 0, R * 0.1); gr.addColorStop(0, "#a8682e"); gr.addColorStop(1, "#7a461f");
    g.fillStyle = gr; g.beginPath(); g.moveTo(-w, R * 0.1); g.quadraticCurveTo(-w * 0.85, -h * 0.9, 0, -h); g.quadraticCurveTo(w * 0.85, -h * 0.9, w, R * 0.1); g.quadraticCurveTo(0, -R * 0.12, -w, R * 0.1); g.fill(); g.stroke();
    g.strokeStyle = "rgba(255,220,160,0.55)"; g.lineWidth = 3; g.setLineDash([7, 7]);
    g.beginPath(); g.moveTo(-w * 0.86, R * 0.02); g.quadraticCurveTo(-w * 0.72, -h * 0.75, 0, -h * 0.86); g.quadraticCurveTo(w * 0.72, -h * 0.75, w * 0.86, R * 0.02); g.stroke(); g.setLineDash([]);
    estrela(g, 0, -h * 0.42, R * 0.26, "#e8c25a", 8);
    for (const s of [-1, 1]) { g.fillStyle = "#d8d8d8"; g.beginPath(); g.arc(s * w * 0.48, -h * 0.3, R * 0.07, 0, Math.PI * 2); g.fill(); g.lineWidth = 3; g.strokeStyle = TINTA; g.stroke(); }
    g.restore();
  },
};

export const SOLDADO = (cor, bigode) => ({
  pele: "#f3efe6", corpo: cor, listras: "rgba(40,40,10,0.14)", altura: 1, membro: "#46463a",
  detalhes(g, cx, topo, base, w) {
    g.fillStyle = "#4a3320"; g.fillRect(cx - w, base - 50, w * 2, 18);
    g.save(); g.translate(cx, (topo + base) / 2); g.rotate(0.6); g.fillStyle = "#4a3320"; g.fillRect(-w, -9, w * 2, 18); g.restore();
    g.fillStyle = "#c9b14a"; for (const y of [topo + 40, topo + 90, topo + 140]) { g.beginPath(); g.arc(cx, y, 7, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = "rgba(0,0,0,0.15)"; g.fillRect(cx - w * 0.62, topo + 45, 38, 28); g.fillRect(cx + w * 0.62 - 38, topo + 45, 38, 28);
  },
  pescoco() {},
  rosto: bigode ? (g, fx, fy, R) => {
    g.fillStyle = "#2a1d14"; g.beginPath(); g.ellipse(fx - R * 0.12, fy + R * 0.24, R * 0.15, R * 0.06, -0.2, 0, Math.PI * 2); g.ellipse(fx + R * 0.12, fy + R * 0.24, R * 0.15, R * 0.06, 0.2, 0, Math.PI * 2); g.fill();
  } : null,
  chapeu(g, cx, cy, R, P) { if (P.semChapeu) return; desenharQuepe(g, cx, cy - R * 0.7 + P.chapeuY, R, P.chapeuRot, cor); },
});

export function desenharQuepe(g, x, y, R, rot, cor) {
  g.save(); g.translate(x, y); g.rotate(rot);
  const gr = g.createLinearGradient(0, -R * 0.5, 0, R * 0.2); gr.addColorStop(0, shadeHex(cor, 0.12)); gr.addColorStop(1, shadeHex(cor, -0.15));
  g.fillStyle = gr; g.beginPath(); g.moveTo(-R * 0.78, R * 0.18); g.lineTo(-R * 0.66, -R * 0.42); g.quadraticCurveTo(0, -R * 0.55, R * 0.66, -R * 0.42); g.lineTo(R * 0.78, R * 0.18); g.closePath(); g.fill();
  g.lineWidth = 5; g.strokeStyle = TINTA; g.stroke();
  g.fillStyle = "#2a2420"; g.beginPath(); g.ellipse(0, R * 0.2, R * 0.95, R * 0.11, 0, 0, Math.PI * 2); g.fill(); g.stroke();
  g.fillStyle = "#c9a43a"; g.beginPath(); g.arc(0, -R * 0.12, R * 0.09, 0, Math.PI * 2); g.fill(); g.lineWidth = 3; g.stroke();
  g.restore();
}
function shadeHex(h, k) { const c = [1, 3, 5].map((i) => clamp(Math.round(parseInt(h.slice(i, i + 2), 16) * (1 + k)), 0, 255)); return `rgb(${c})`; }

export const CARTAO = { CW, CH, OX, OY, PX };
export function desenharBoneco(g, F, P) {
  g.clearRect(0, 0, CW, CH);
  COR_MEMBRO = F.membro || P.membroCor;
  const R = 118;
  const hipY = (P.sentado ? OY - 205 : OY - 322 + P.agacha * 75) + (P.quadrilY || 0);
  const hipX = OX + P.quadril;
  // pernas (contorno + miolo), pé = bolinha esticada para a frente
  for (const [s, pr] of [[-1, P.pE], [1, P.pD]]) {
    let a1, a2, l1 = 168, l2 = 162;
    if (P.sentado) { a1 = s * 0.95; a2 = -s * 0.95; l1 = 80; l2 = 160; }
    else if (P.pesAlvo) { const [tx, ty] = P.pesAlvo[s < 0 ? 0 : 1]; [a1, a2] = ik(hipX + s * (P.joelho ? 5 : 22), hipY, OX + tx, OY + ty, l1, l2, P.joelho || s); }
    else { const ag = P.agacha * 0.9; a1 = pr[0] + s * ag * 0.25; a2 = pr[1] - s * ag * 0.4; }
    const [ex, ey] = membro(g, hipX + s * 34, hipY, a1, a2, l1, l2, 12);
    pe(g, ex, ey, P.dir > 0.2 ? 1 : P.dir < -0.2 ? -1 : s);
  }
  if (F.saia) F.saia(g, hipX, hipY, P);
  // tronco + cabeça giram juntos pelo quadril
  g.save(); g.translate(hipX, hipY); g.rotate(P.incl); g.translate(-hipX, -hipY);
  const topo = hipY - 238 - P.respira * 5, base = hipY + 14, w = 128;
  const ombroY = topo + 40;
  const cy = topo - R + 22;
  // alvos dos gestos (no rosto/cabeça), em pixels do cartão
  const fx = hipX + P.dir * R * 0.32;
  const alvo = (gesto, s) => gesto === "boca" ? [fx + s * R * 0.16, cy + R * 0.5] : gesto === "queixo" ? [hipX + s * R * 0.42, cy + R * 0.86] : gesto === "cabeca" ? [hipX + s * R * 1.0, cy - R * 0.18] : gesto === "chapeu" ? [hipX + s * R * 0.62, cy - R * 0.62] : null;
  // braço "mangueira": nos gestos ao rosto o antebraço fica mais longo e o cotovelo desce (pose natural)
  const angBraco = (b, s, gesto, k) => {
    const a = alvo(gesto, s); if (!a || k <= 0) return [b, 118, 108];
    const baixo = gesto === "queixo" || gesto === "boca";
    const L1 = baixo ? 78 : 118, L2 = baixo ? 168 : 108, u = smoothK(k);
    const d = baixo ? cotoveloBaixo(hipX + s * 46, ombroY, a, s, L1, L2) : -s;
    return [mixA(b, ik(hipX + s * 46, ombroY, a[0], a[1], L1, L2, d), u), lerp(118, L1, u), lerp(108, L2, u)];
  };
  const [bE, lE1, lE2] = angBraco(P.bE, -1, P.gestoE, P.gE), [bD, lD1, lD2] = angBraco(P.bD, 1, P.gestoD, P.gD);
  const braco = (b, s) => { const [l1, l2] = s < 0 ? [lE1, lE2] : [lD1, lD2]; const [hx, hy] = membro(g, hipX + s * 46, ombroY, b[0], b[1], l1, l2, 11); return [hx, hy]; };
  const frenteE = P.gestoE && P.gE > 0.3, atrasD = P.bracoDAtras;
  let maoE = null;
  if (!frenteE) { maoE = braco(bE, -1); mao(g, maoE[0], maoE[1], 14); }
  let maoD = null;
  if (atrasD) { maoD = braco(bD, 1); if (P.pedra) pedraNaMao(g, maoD); mao(g, maoD[0], maoD[1], 14); }
  feijao(g, hipX, topo, base, w * 0.88, w, F.corpo, F.listras, (gg) => F.detalhes(gg, hipX, topo, base, w));
  F.pescoco(g, hipX, topo + 4);
  g.save(); g.translate(hipX, topo); g.rotate(P.cab); g.translate(-hipX, -topo);
  cabeca(g, hipX, cy, R, P, F);
  F.chapeu(g, hipX, cy, R, P);
  g.restore();
  if (frenteE) { maoE = braco(bE, -1); mao(g, maoE[0], maoE[1], 14); }
  if (!atrasD) { maoD = braco(bD, 1); if (P.pedra) pedraNaMao(g, maoD); }
  if (P.caneca) { g.fillStyle = "#b9c0c6"; g.fillRect(maoD[0] - 20, maoD[1] - 44, 40, 46); g.lineWidth = 4; g.strokeStyle = TINTA; g.strokeRect(maoD[0] - 20, maoD[1] - 44, 40, 46); g.fillStyle = "#4b2e1a"; g.fillRect(maoD[0] - 17, maoD[1] - 41, 34, 8); }
  if (!atrasD) mao(g, maoD[0], maoD[1], 14);
  g.restore();
  // posição das mãos em metros no cartão (para soltar objetos no mundo)
  const rot = (x, y) => { const dx = x - hipX, dy = y - hipY, c = Math.cos(P.incl), s = Math.sin(P.incl); return [hipX + dx * c - dy * s, hipY + dx * s + dy * c]; };
  const m = rot(maoD[0], maoD[1]);
  const me = maoE ? rot(maoE[0], maoE[1]) : m;
  return { maoD: [(m[0] - OX) / PX, (OY - m[1]) / PX], maoE: [(me[0] - OX) / PX, (OY - me[1]) / PX] };
}
function pedraNaMao(g, m) { g.fillStyle = "#77706a"; g.beginPath(); g.ellipse(m[0], m[1] - 4, 22, 18, 0.3, 0, Math.PI * 2); g.fill(); g.lineWidth = 4; g.strokeStyle = TINTA; g.stroke(); }
// escolhe o lado do cotovelo que fica MAIS BAIXO (pose natural de pensar / tapar a boca)
function cotoveloBaixo(x, y, a, s, l1, l2) {
  const k = (d) => { const [a1] = ik(x, y, a[0], a[1], l1, l2, d); return y + Math.cos(a1) * l1; };
  return k(s) > k(-s) ? s : -s;
}
const smoothK = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };

export class Boneco {
  constructor(F, scene) {
    this.F = F;
    this.c = document.createElement("canvas"); this.c.width = CW; this.c.height = CH;
    this.g = this.c.getContext("2d");
    this.tex = new THREE.CanvasTexture(this.c); this.tex.colorSpace = THREE.SRGBColorSpace; this.tex.anisotropy = 8;
    const geo = new THREE.PlaneGeometry(CW / PX, CH / PX); geo.translate(0, CH / PX / 2 - 40 / PX, 0);
    // o boneco recebe a luz da cena: de frente para o sol fica branco; contra a luz, azulado; na sombra da
    // árvore, escurece. A parte "emissiva" garante que nunca vire silhueta preta.
    this.mat = new THREE.MeshLambertMaterial({ map: this.tex, alphaTest: 0.5, side: THREE.DoubleSide, emissive: 0xffffff, emissiveMap: this.tex, emissiveIntensity: 0.85 });
    this.mesh = new THREE.Mesh(geo, this.mat);
    this.mesh.castShadow = true; this.mesh.receiveShadow = true;
    this.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.tex, alphaTest: 0.5 });
    this.mesh.renderOrder = 2;
    scene.add(this.mesh);
    this.mao = [0, 1];
  }
  pose(P, pos, cam, tinta, rotZ = 0) {
    const r = desenharBoneco(this.g, this.F, P);
    this.mao = r.maoD;
    this.tex.needsUpdate = true;
    this.mesh.position.set(pos[0], pos[1], pos[2]);
    this.mesh.rotation.set(0, Math.atan2(cam.x - pos[0], cam.z - pos[2]), rotZ);
    this.mat.color.setRGB(tinta[0], tinta[1], tinta[2]); this.mat.emissive.setRGB(tinta[0], tinta[1], tinta[2]);
    this.mesh.visible = true;
  }
  // mão direita em coordenadas do mundo
  maoMundo() { const v = new THREE.Vector3(this.mao[0], this.mao[1], 0.02); this.mesh.updateMatrixWorld(); return v.applyMatrix4(this.mesh.matrixWorld); }
}

// ciclos prontos
// ---------- andar e correr como um animador (pé de apoio PLANTADO no chão, sem deslizar) ----------
// t = tempo (s), v = velocidade no mundo (m/s), dir = -1/+1 de perfil, 0 = de frente/de costas.
// Ciclo: contato -> apoio (corpo passa por cima do pé, quadril mais alto no meio) -> impulso -> balanço
// (joelho dobra e o pé sobe em arco). Braços ao contrário das pernas, com atraso de ~0,08 do ciclo.
export function passo(P, t, v, dir, correndo = false) {
  const f = correndo ? 2.3 : 1.55;                 // passadas (ciclos) por segundo
  const apoio = correndo ? 0.38 : 0.62;            // fração do ciclo com o pé no chão
  const S = Math.min(correndo ? 250 : 215, (v * PX * apoio) / f); // tamanho da passada (px) = velocidade real
  const ph = (t * f) % 1;
  const h = correndo ? 70 : 34, perfil = Math.abs(dir) > 0.3 ? Math.sign(dir) : 0;
  const pe = (q) => {
    if (q < apoio) { const u = q / apoio; return [perfil * S * (0.5 - u), 0]; }
    const u = (q - apoio) / (1 - apoio), e = u * u * (3 - 2 * u);
    return [perfil * S * (-0.5 + e), -h * Math.sin(Math.PI * u) - (perfil ? 0 : 12 * Math.sin(Math.PI * u))];
  };
  const q1 = ph, q2 = (ph + 0.5) % 1;
  const [x1, y1] = pe(q1), [x2, y2] = pe(q2);
  const lado = perfil ? 0 : 16;                    // de frente: pés afastados, joelho sobe sem cruzar
  P.pesAlvo = [[x1 - lado - (perfil ? 4 : 0), y1], [x2 + lado + (perfil ? 4 : 0), y2]];
  P.joelho = perfil || null; // de frente o joelho abre só um pouco
  // quadril: mais alto na passagem (meio do apoio), mais baixo no contato; de frente balança de lado
  const passagem = Math.cos(4 * Math.PI * (ph - apoio / 2));
  // altura do quadril pela geometria da perna (perna quase reta no apoio, desce só no contato)
  P.quadrilY = perfil ? (correndo ? 14 : 6) - (correndo ? 12 : 6) * passagem : -8 - 3 * passagem;
  P.quadril = perfil ? 0 : 7 * Math.sin(2 * Math.PI * ph);
  P.incl = perfil * (correndo ? 0.2 : 0.05) + (perfil ? 0 : 0.03 * Math.sin(2 * Math.PI * ph));
  P.cab = (P.cab || 0) - perfil * 0.03 * passagem;
  const sw = Math.sin(2 * Math.PI * (ph - 0.08)), amp = correndo ? 1.0 : 0.42;
  if (perfil) {
    P.bE = [perfil * (correndo ? 0.15 : 0) + perfil * amp * 0.8 * sw, perfil * (correndo ? 1.5 : 0.3 + 0.25 * Math.max(0, sw))];
    P.bD = [perfil * (correndo ? 0.15 : 0) - perfil * amp * 0.8 * sw, perfil * (correndo ? 1.5 : 0.3 + 0.25 * Math.max(0, -sw))];
  } else {
    P.bE = [-0.22 - 0.12 * sw, 0.15 + 0.15 * Math.max(0, sw)]; P.bD = [0.22 - 0.12 * sw, -0.15 - 0.15 * Math.max(0, -sw)];
  }
  P.respira = 0;
  return 0;
}
export const andar = (P, fase) => passo(P, fase / 7.5, 1.35, 0);
export const correr = (P, fase, dir) => passo(P, fase / 13, 4.2, dir, true);
