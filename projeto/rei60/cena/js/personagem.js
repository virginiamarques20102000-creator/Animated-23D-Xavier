// John Colter no estilo da referência: rosto comprido, nariz enorme e pontudo, olhos pequenos de pálpebra pesada,
// pele salmão chapada com rubor, cabelo preto em massa com pontas recortadas, traço fino de nanquim com rugas.
// Coordenadas da cabeça: centro do rosto em (0,0); queixo em y≈205; topo do cabelo y≈-260.
import { ink, shape, clipTo, spline, trace, rng, tube, lerp, lp, INK } from "./util.js";

export let PELE = "#ee8a7d", PELE_SOMBRA = "#cf6458", RUBOR = "#df4c4a";
let CABELO = "#131012", BRILHO = "#3e4556";
export function corCabelo(c, b) { CABELO = c; BRILHO = b; }
const BRANCO_OLHO = "#f3ece0", IRIS = "#9cb2c9";

const ROSTO = [[-110, -180], [-118, -100], [-114, -30], [-122, 22], [-110, 62], [-90, 100], [-80, 145], [-58, 190], [-28, 218], [0, 226], [28, 218], [58, 190], [80, 145], [90, 100], [110, 62], [122, 22], [114, -30], [118, -100], [110, -180], [0, -200]];

function mecha(ctx, x0, y0, x1, y1, w, b, seed) {
  const dx = x1 - x0, dy = y1 - y0, d = Math.hypot(dx, dy) || 1, nx = -dy / d, ny = dx / d;
  const mx = (x0 + x1) / 2 + b, my = (y0 + y1) / 2;
  shape(ctx, [[x0 + nx * w, y0 + ny * w], [mx + nx * w * 0.75, my + ny * w * 0.75], [x1, y1], [mx - nx * w * 0.75, my - ny * w * 0.75], [x0 - nx * w, y0 - ny * w]], CABELO, 2.5, { seed });
}

function cabeloAtras(ctx, p) {
  const r = rng(11);
  const pts = [[-140, -150], [-112, -232], [-40, -270], [40, -270], [112, -232], [140, -150], [160, -40], [170, 60]];
  const molhado = p.wet ? -130 : 0;
  for (let i = 0; i <= 12; i++) {
    const x = lerp(172, -172, i / 12) + (r() - 0.5) * 14;
    const y = (i % 2 ? 150 + r() * 30 : 215 + r() * 50) + molhado;
    pts.push([x, y]);
  }
  pts.push([-170, 60], [-160, -40]);
  shape(ctx, pts, CABELO, 4, { seed: 2 });
}

function franja(ctx, p) {
  const r = rng(29);
  const molhado = p.wet ? 22 : 0;
  // mechas da testa repartidas no meio, pontas finas para baixo e para fora
  const raizes = [-104, -84, -62, -40, -20, 22, 44, 66, 88, 108];
  raizes.forEach((x, k) => {
    const s = x < 0 ? -1 : 1;
    const len = 30 + r() * 38 + molhado;
    mecha(ctx, x * 0.9, -228, x + s * (10 + r() * 22), -228 + len + 40, 15 + r() * 7, s * (6 + r() * 8), 300 + k);
  });
  // mechas laterais compridas emoldurando o rosto
  for (const s of [-1, 1]) {
    for (let k = 0; k < 4; k++) {
      const x0 = s * (96 + k * 12), x1 = s * (108 + k * 14 + r() * 10);
      mecha(ctx, x0, -150, x1, -20 + k * 40 + r() * 40, 20, -s * (10 + k * 3), 320 + k + s);
    }
  }
  // poucos fios azulados (brilho do cabelo)
  for (let i = 0; i < 12; i++) {
    const x = -140 + r() * 280, y = -255 + r() * 40;
    ink(ctx, [[x, y], [x + (r() - 0.5) * 26, y + 45 + r() * 30], [x + (r() - 0.5) * 40, y + 85 + r() * 30]], 2.6, { color: BRILHO, seed: i });
  }
}

function orelha(ctx, s) {
  ctx.save();
  ctx.scale(s, 1);
  shape(ctx, [[122, -55], [146, -62], [158, -30], [152, 12], [138, 38], [118, 30]], PELE, 3.5, { seed: 9 });
  ink(ctx, [[134, -40], [146, -20], [140, 10], [128, 18]], 2.2, { seed: 4 });
  ctx.restore();
}

function olho(ctx, cx, cy, p, lado) {
  const o = p.blink > 0.5 ? 0.04 : p.eye; // abertura
  const hw = 27 + (o > 0.9 ? 6 : 0), hh = 3 + 17 * o;
  const top = [[cx - hw, cy + 2], [cx - hw * 0.4, cy - hh - 2], [cx + hw * 0.4, cy - hh - 1], [cx + hw, cy + 1]];
  const bot = [[cx + hw, cy + 1], [cx + hw * 0.4, cy + hh * 0.75], [cx - hw * 0.4, cy + hh * 0.8], [cx - hw, cy + 2]];
  const all = top.concat(bot.slice(1, 3));
  ctx.save();
  clipTo(ctx, all);
  ctx.fillStyle = BRANCO_OLHO;
  ctx.fillRect(cx - 50, cy - 40, 100, 80);
  if (o > 0.08) {
    const ix = cx + p.lookX * 13, iy = cy + 4 + p.lookY * 5;
    const ir = o > 0.9 ? 8 : 11;
    ctx.fillStyle = IRIS;
    ctx.beginPath(); ctx.arc(ix, iy, ir, 0, 7); ctx.fill();
    ctx.strokeStyle = "#3b4a5c"; ctx.lineWidth = 1.6; ctx.stroke();
    ctx.fillStyle = INK;
    ctx.beginPath(); ctx.arc(ix, iy, o > 0.9 ? 2.6 : 4, 0, 7); ctx.fill();
    ctx.fillStyle = "#fff";
    ctx.beginPath(); ctx.arc(ix + 3, iy - 3, 1.6, 0, 7); ctx.fill();
    // sombra da pálpebra pesada sobre o olho
    ctx.fillStyle = "rgba(120,60,60,0.35)";
    ctx.fillRect(cx - 50, cy - hh - 6, 100, hh * 0.55);
  }
  ctx.restore();
  ink(ctx, top.concat([[cx + Math.sign(cx || 1) * (hw + 8), cy + 6]]), 7, { seed: lado * 3 + 1 }); // pálpebra de cima grossa
  ink(ctx, bot.slice(0, 3), 1.8, { seed: lado * 5 + 2 });
  // dobra da pálpebra pesada e olheira
  ink(ctx, [[cx - hw * 0.9, cy - hh - 6], [cx, cy - hh - 13 - (o > 0.9 ? 6 : 0)], [cx + hw * 0.95, cy - hh - 5]], 2.2, { seed: lado + 8 });
  ink(ctx, [[cx - hw * 0.7, cy + hh + 9], [cx, cy + hh + 15], [cx + hw * 0.6, cy + hh + 10]], 1.6, { seed: lado + 12 });
  // pés de galinha
  const sx = Math.sign(cx);
  ink(ctx, [[cx + sx * (hw + 4), cy - 4], [cx + sx * (hw + 20), cy - 10]], 1.4, { seed: 31 });
  ink(ctx, [[cx + sx * (hw + 4), cy + 4], [cx + sx * (hw + 19), cy + 8]], 1.4, { seed: 32 });
}

function sobrancelha(ctx, s, p) {
  // s = -1 esquerda, 1 direita. brow: -1 bravo (ponta de dentro desce), 1 assustado (sobe)
  const yin = -70 + p.brow * -16 + (p.brow < 0 ? 12 : 0);
  const yout = -76 + p.brow * -6;
  ink(ctx, [[s * 20, yin], [s * 52, yout - 6], [s * 92, yout + 6]], 15, { seed: s + 20 });
}

function nariz(ctx) {
  const fill = [[-8, -62], [-18, 24], [-42, 112], [-36, 136], [-12, 142], [4, 168], [24, 140], [40, 116], [20, 24], [8, -62]];
  shape(ctx, fill, "#ea7f70", 0);
  // brilho no lado iluminado e rubor na ponta
  ctx.save();
  const g = ctx.createRadialGradient(4, 142, 2, 4, 142, 38);
  g.addColorStop(0, "rgba(214,70,66,0.55)"); g.addColorStop(1, "rgba(214,70,66,0)");
  ctx.fillStyle = g; ctx.fillRect(-44, 90, 88, 90);
  ctx.restore();
  ink(ctx, [[-9, -58], [-19, 24], [-42, 112], [-36, 136]], 5, { seed: 41 });
  ink(ctx, [[-36, 136], [-12, 143], [4, 168], [24, 142], [36, 128]], 5, { seed: 42 });
  ink(ctx, [[-28, 132], [-16, 138]], 3, { seed: 43 });
  ink(ctx, [[18, 136], [28, 130]], 3, { seed: 44 });
  ink(ctx, [[12, -40], [22, 20], [30, 72]], 1.5, { seed: 45, alpha: 0.6 });
}

function boca(ctx, p) {
  const m = p.mouth;
  if (p.smile > 0 && m < 0.08) {
    const k = p.smile * 14;
    ink(ctx, [[-50, 184 - k], [-24, 186], [0, 187], [24, 186], [50, 184 - k]], 4.4, { seed: 51 });
    ink(ctx, [[-56, 178 - k], [-50, 188 - k]], 2.2, { seed: 54 }); ink(ctx, [[56, 178 - k], [50, 188 - k]], 2.2, { seed: 55 });
    ink(ctx, [[-16, 204], [0, 206], [16, 204]], 2, { seed: 52 });
  } else if (m < 0.08) {
    ink(ctx, [[-46, 188], [-20, 184], [0, 183], [22, 184], [46, 190]], 4.2, { seed: 51 });
    ink(ctx, [[-16, 204], [0, 206], [16, 204]], 2, { seed: 52 });
  } else {
    const h = 8 + 36 * m, w = 40 + 8 * m;
    const pts = [[-w, 184], [0, 178], [w, 184], [w * 0.6, 184 + h * 0.8], [0, 184 + h], [-w * 0.6, 184 + h * 0.8]];
    shape(ctx, pts, "#3a1418", 4, { seed: 53 });
    ctx.save();
    clipTo(ctx, pts);
    ctx.fillStyle = "#e9d47c"; // dentes amarelos
    ctx.fillRect(-w, 176, w * 2, 13);
    ctx.strokeStyle = INK; ctx.lineWidth = 1.6;
    for (let x = -w + 14; x < w; x += 14) { ctx.beginPath(); ctx.moveTo(x, 176); ctx.lineTo(x, 189); ctx.stroke(); }
    ctx.fillStyle = "#3a1418"; ctx.fillRect(4, 178, 9, 11); // dente faltando
    ctx.restore();
  }
}

function bigode(ctx) {
  shape(ctx, [[-8, 158], [-34, 160], [-54, 176], [-60, 202], [-48, 192], [-30, 180], [0, 174], [30, 180], [48, 192], [60, 202], [54, 176], [34, 160], [8, 158], [0, 164]], CABELO, 3, { seed: 61 });
}

function barbaRala(ctx, r) {
  ctx.save();
  clipTo(ctx, ROSTO);
  ctx.fillStyle = "rgba(40,22,24,0.55)";
  for (let i = 0; i < 420; i++) {
    const x = -110 + r() * 220, y = 100 + r() * 110;
    if (Math.abs(x) < 58 && y < 212 && y > 150) continue;
    ctx.fillRect(x, y + 10, 2 + r() * 1.5, 2 + r() * 1.5);
  }
  ctx.restore();
}

function sujeira(ctx, r, n) {
  ctx.save();
  clipTo(ctx, ROSTO);
  ctx.filter = "blur(9px)";
  for (let i = 0; i < n; i++) {
    ctx.fillStyle = `rgba(96,72,104,${0.18 + r() * 0.2})`;
    ctx.beginPath();
    ctx.ellipse(-110 + r() * 220, -120 + r() * 300, 18 + r() * 30, 10 + r() * 20, r() * 3, 0, 7);
    ctx.fill();
  }
  ctx.restore();
}

export function cabeca(ctx, p0 = {}) {
  const p = { smile: 0, blood: 0, eye: 0.3, brow: 0, mouth: 0, lookX: 0, lookY: 0, blink: 0, wet: false, sweat: 0, shock: 0, neck: true, ...p0 };
  const r = rng(77);
  if (p.hair !== false) cabeloAtras(ctx, p);
  if (p.neck) {
    shape(ctx, [[-50, 150], [-46, 250], [-54, 340], [54, 340], [46, 250], [50, 150]], PELE, 4, { seed: 71 });
    ctx.save(); clipTo(ctx, [[-50, 150], [-46, 250], [-54, 340], [54, 340], [46, 250], [50, 150]]);
    ctx.filter = "blur(8px)"; ctx.fillStyle = PELE_SOMBRA;
    ctx.beginPath(); ctx.ellipse(0, 200, 90, 50, 0, 0, 7); ctx.fill(); ctx.restore();
    ink(ctx, [[-30, 215], [-38, 280], [-30, 330]], 2, { seed: 72 }); // tendões
    ink(ctx, [[30, 215], [38, 280], [30, 330]], 2, { seed: 73 });
    ink(ctx, [[-8, 250], [0, 262], [8, 250]], 2, { seed: 74 });
  }
  orelha(ctx, -1); orelha(ctx, 1);
  shape(ctx, ROSTO, PELE, 0);
  // sombreado suave (luz vindo da direita)
  ctx.save();
  clipTo(ctx, ROSTO);
  ctx.filter = "blur(14px)";
  ctx.fillStyle = PELE_SOMBRA;
  ctx.beginPath(); ctx.moveTo(-140, -200); ctx.lineTo(-92, -200); ctx.lineTo(-70, 0); ctx.lineTo(-78, 120); ctx.lineTo(-20, 220); ctx.lineTo(-140, 220); ctx.fill();
  ctx.beginPath(); ctx.ellipse(-40, 60, 22, 50, 0.2, 0, 7); ctx.fill(); // sombra do nariz
  ctx.beginPath(); ctx.ellipse(0, -110, 130, 30, 0, 0, 7); ctx.fill(); // sombra da franja
  // rubor
  ctx.filter = "blur(16px)";
  ctx.fillStyle = "rgba(223,76,74,0.55)";
  ctx.beginPath(); ctx.ellipse(-80, 40, 36, 26, 0, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.ellipse(80, 40, 36, 26, 0, 0, 7); ctx.fill();
  ctx.restore();
  sujeira(ctx, r, p.dirt ?? 7);
  if (p.thin) { ink(ctx, [[-96, 30], [-84, 90], [-70, 130]], 3.4, { seed: 61 }); ink(ctx, [[96, 30], [84, 90], [70, 130]], 3.4, { seed: 62 }); ink(ctx, [[-70, -6], [-50, 4], [-30, -2]], 2.2, { seed: 63 }); ink(ctx, [[70, -6], [50, 4], [30, -2]], 2.2, { seed: 64 }); }
  if (p.barba !== false) barbaRala(ctx, r);
  ink(ctx, ROSTO.slice(0, 19), 6.5, { seed: 81, taper: true });
  // rugas e maçãs do rosto
  ink(ctx, [[-114, 10], [-100, 50], [-86, 84]], 3, { seed: 82 });
  ink(ctx, [[114, 10], [100, 50], [86, 84]], 3, { seed: 83 });
  ink(ctx, [[-40, 122], [-56, 150], [-66, 182]], 2.4, { seed: 84 });
  ink(ctx, [[40, 122], [56, 150], [66, 182]], 2.4, { seed: 85 });
  ink(ctx, [[-12, 214], [0, 206], [12, 214]], 1.8, { seed: 86 });
  nariz(ctx);
  olho(ctx, -52, -30, p, 1);
  olho(ctx, 52, -30, p, 2);
  sobrancelha(ctx, -1, p);
  sobrancelha(ctx, 1, p);
  ink(ctx, [[-14, -66], [-8, -40]], 2, { seed: 87 }); // vinco entre as sobrancelhas
  ink(ctx, [[14, -66], [8, -40]], 2, { seed: 88 });
  boca(ctx, p);
  bigode(ctx);
  if (p.blood) {
    shape(ctx, [[-22, 138], [-12, 140], [-14, 160], [-20, 196], [-26, 214], [-32, 196], [-28, 160]], "#a3141a", 2.4, { seed: 95 });
    shape(ctx, [[-30, 222], [-24, 232], [-30, 240], [-36, 232]], "#a3141a", 2, { seed: 96 });
  }
  if (p.hair !== false) franja(ctx, p);
  if (p.sweat > 0) {
    ctx.save(); ctx.globalAlpha = p.sweat;
    shape(ctx, [[112, -120], [124, -96], [118, -80], [104, -86], [104, -102]], "#bfe3ff", 2.4, { seed: 91 });
    ctx.restore();
  }
  if (p.shock > 0) {
    // risquinhos de susto em volta da cabeça (recurso de quadrinho)
    ctx.save(); ctx.globalAlpha = p.shock;
    const ang = [-2.6, -2.1, -1.6, -1.05, -0.55];
    for (const a of ang) {
      const r1 = 300, r2 = 300 + 55 * p.shock;
      ink(ctx, [[Math.cos(a) * r1, -60 + Math.sin(a) * r1], [Math.cos(a) * r2, -60 + Math.sin(a) * r2]], 6, { seed: a * 10 });
    }
    ctx.restore();
  }
}

// ---------- corpo ----------
const COURO = "#c99d5f", COURO_S = "#9c7442", CALCA = "#5b4330";

function hachuraCouro(ctx, r, area, n) {
  ctx.save(); clipTo(ctx, area);
  for (let i = 0; i < n; i++) {
    const x = -300 + r() * 600, y = 330 + r() * 1400;
    ink(ctx, [[x, y], [x + 4 + r() * 6, y + 14 + r() * 12]], 2, { seed: i, alpha: 0.55 });
  }
  ctx.restore();
}

export function punho(ctx, x, y, s = 1, seed = 1, ang = 0) {
  // punho fechado visto de frente: 4 dedos dobrados com nós, unhas e polegar por cima
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s);
  shape(ctx, [[-50, -30], [-10, -52], [44, -44], [62, -6], [56, 34], [20, 52], [-36, 50], [-60, 14]], PELE, 4, { seed });
  const larg = [26, 28, 27, 23];
  let x0 = -52;
  for (let k = 0; k < 4; k++) {
    const w = larg[k], y0 = -30 + Math.abs(k - 1.5) * 5;
    shape(ctx, [[x0 + 2, y0], [x0 + w - 2, y0], [x0 + w + 1, y0 + 26], [x0 + w - 3, y0 + 48], [x0 + 3, y0 + 48], [x0, y0 + 26]], PELE, 3, { seed: seed + k });
    ink(ctx, [[x0 + 6, y0 + 22], [x0 + w / 2, y0 + 18], [x0 + w - 6, y0 + 22]], 2, { seed: seed + 10 + k }); // dobra
    ink(ctx, [[x0 + 7, y0 + 40], [x0 + w - 7, y0 + 40]], 1.6, { seed: seed + 20 + k, alpha: 0.7 }); // unha
    x0 += w;
  }
  shape(ctx, [[-56, 6], [-20, 8], [22, 14], [30, 30], [10, 36], [-30, 30], [-60, 24]], PELE, 3.5, { seed: seed + 30 }); // polegar
  ink(ctx, [[6, 18], [16, 30]], 1.6, { seed: seed + 31 });
  for (let k = 0; k < 5; k++) ink(ctx, [[-40 + k * 18, -44], [-36 + k * 18, -34]], 1.3, { seed: seed + 40 + k, alpha: 0.6 }); // pelos
  ctx.restore();
}

// manto de pele escura nos ombros: base chapada + centenas de tracinhos, borda recortada
export function pelagem(ctx, pts, base, claro, seed, n = 500) {
  const r = rng(seed);
  shape(ctx, pts, base, 4, { seed });
  ctx.save(); clipTo(ctx, pts);
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (const [x, y] of pts) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  for (let i = 0; i < n; i++) {
    const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0), a = (r() - 0.5) * 0.8;
    const L = 14 + r() * 18;
    ink(ctx, [[x, y], [x + Math.sin(a) * L, y + Math.cos(a) * L]], 2.6, { color: r() < 0.55 ? "#0e0a09" : claro, seed: i });
  }
  ctx.restore();
}

function mantoPele(ctx, resp) {
  const pts = [[-110, 318], [-200, 340], [-300, 420], [-320, 560]];
  for (let i = 0; i <= 10; i++) pts.push([lerp(-320, -150, i / 10), 560 + (i % 2 ? 50 : 0) + i * 6]);
  pts.push([-120, 470], [-80, 360]);
  pelagem(ctx, pts.map(([x, y]) => [x, y + resp * 0.5]), "#3b2a20", "#7b5b40", 401, 260);
  pelagem(ctx, pts.map(([x, y]) => [-x, y + resp * 0.5]), "#3b2a20", "#7b5b40", 402, 260);
}

// Plano médio: camisa de couro com franjas, mãos amarradas na frente
export function corpoPreso(ctx, t) {
  const r = rng(5);
  const resp = Math.sin(t * 2.4) * 6;
  const torso = [[-90, 320], [-250, 380 + resp], [-290, 520], [-270, 900], [-250, 1700], [250, 1700], [270, 900], [290, 520], [250, 380 + resp], [90, 320]];
  shape(ctx, torso, COURO, 4.5, { seed: 101 });
  ctx.save(); clipTo(ctx, torso);
  ctx.filter = "blur(22px)"; ctx.fillStyle = COURO_S;
  ctx.beginPath(); ctx.moveTo(-320, 300); ctx.lineTo(-150, 300); ctx.lineTo(-120, 1800); ctx.lineTo(-320, 1800); ctx.fill();
  ctx.restore();
  hachuraCouro(ctx, r, torso, 140);
  // gola em V com a pele do peito
  shape(ctx, [[-70, 330], [0, 520], [70, 330]], PELE, 3.5, { seed: 102 });
  shape(ctx, [[-262, 1150], [262, 1150], [266, 1215], [-266, 1215]], "#4a3220", 4, { seed: 105 }); // cinto
  shape(ctx, [[-40, 1140], [40, 1140], [44, 1225], [-44, 1225]], "#b89a5a", 3.5, { seed: 106 });
  for (const [x0, y0, x1, y1] of [[-200, 600], [-150, 760], [160, 640], [210, 780], [-120, 1300], [140, 1350]].map(([x, y]) => [x, y, x + 30, y + 120])) ink(ctx, [[x0, y0], [x1, y1]], 3, { seed: x0 });
  ink(ctx, [[-30, 380], [30, 400]], 2.2, { seed: 103 }); ink(ctx, [[-24, 430], [24, 450]], 2.2, { seed: 104 });
  // franjas nas costuras dos ombros
  for (let i = 0; i < 12; i++) {
    const u = i / 11;
    for (const s of [-1, 1]) {
      const x = s * lerp(110, 270, u), y = lerp(345, 420, u) + resp * u;
      ink(ctx, [[x, y], [x + s * 6, y + 46]], 4, { color: COURO_S, seed: i });
      ink(ctx, [[x, y], [x + s * 6, y + 46]], 1.2, { seed: i + 50 });
    }
  }
  // braços dobrados para a frente
  for (const s of [-1, 1]) {
    tube(ctx, [s * 255, 430 + resp], [s * 290, 820], 72, 60, COURO, 4.5, 110 + s);
    tube(ctx, [s * 290, 820], [s * 70, 1010], 60, 50, COURO, 4.5, 120 + s);
    for (let i = 0; i < 6; i++) ink(ctx, [[s * (300 - i * 8), 700 + i * 22], [s * (330 - i * 8), 730 + i * 22]], 3, { color: COURO_S, seed: i + 7 });
    ctx.save(); ctx.globalAlpha = 0.45; ctx.filter = "blur(10px)"; ctx.fillStyle = "#6e4f2c";
    ctx.beginPath(); ctx.ellipse(s * 250, 840, 60, 120, s * 0.6, 0, 7); ctx.fill(); ctx.restore();
    ink(ctx, [[s * 240, 760], [s * 200, 830], [s * 230, 870]], 3, { seed: 160 + s }); // dobras do cotovelo
    ink(ctx, [[s * 180, 880], [s * 150, 930]], 2.6, { seed: 170 + s });
  }
  mantoPele(ctx, resp);
  punho(ctx, -60, 1030, 1.05, 130);
  punho(ctx, 60, 1040, 1.05, 131);
  // corda amarrando os pulsos
  for (let i = 0; i < 4; i++) {
    const y = 985 + i * 18;
    shape(ctx, [[-120, y], [0, y - 8], [120, y], [120, y + 12], [0, y + 6], [-120, y + 12]], "#d8c08a", 2.6, { seed: 140 + i });
  }
  ink(ctx, [[20, 1060], [40, 1130], [26, 1210]], 7, { color: "#d8c08a", seed: 150 });
  ink(ctx, [[20, 1060], [40, 1130], [26, 1210]], 1.8, { seed: 151 });
}

// Corrida de frente (câmera recuando na frente dele). fase em radianos.
export function corredor(ctx, fase, p) {
  const r = rng(9);
  const a = Math.sin(fase);
  const bob = -Math.abs(Math.cos(fase)) * 40;
  ctx.save(); ctx.translate(0, bob);
  const sujo = (pts) => { ctx.save(); clipTo(ctx, pts); ctx.filter = "blur(10px)"; for (let i = 0; i < 8; i++) { ctx.fillStyle = "rgba(100,74,96,0.25)"; ctx.beginPath(); ctx.ellipse(-250 + r() * 500, 400 + r() * 1700, 30, 20, 0, 0, 7); ctx.fill(); } ctx.restore(); };
  // pernas: uma sobe (vem para a câmera) e a outra estica
  const perna = (s, lift) => {
    const hip = [s * 105, 1290];
    const knee = [s * lerp(125, 95, lift), lerp(1950, 1700, lift)];
    const ank = [s * lerp(112, 90, lift), lerp(2560, 2200, lift)];
    const wk = lerp(68, 86, lift), wa = lerp(42, 54, lift);
    tube(ctx, knee, ank, wk * 0.9, wa, PELE, 4.5, 200 + s);
    ctx.save(); clipTo(ctx, [[knee[0] - 90, knee[1]], [ank[0] - 60, ank[1]], [ank[0] + 60, ank[1]], [knee[0] + 90, knee[1]]]);
    ctx.filter = "blur(10px)"; ctx.fillStyle = PELE_SOMBRA; ctx.fillRect(knee[0] - 120, knee[1], 70, 900); ctx.restore();
    // pé descalço visto de frente
    const fs = lerp(1, 1.35, lift);
    ctx.save(); ctx.translate(ank[0], ank[1] + 40 * fs); ctx.scale(fs, fs);
    shape(ctx, [[-52, -40], [52, -40], [70, 30], [52, 62], [-52, 62], [-70, 30]], PELE, 4, { seed: 210 + s });
    for (let i = 0; i < 5; i++) ink(ctx, [[-44 + i * 22, 44], [-44 + i * 22, 62]], 2.2, { seed: i + 220 });
    ink(ctx, [[-30, 0], [-10, 14]], 1.8, { color: "#9e1b1b", seed: 230 }); // corte do espinho
    ctx.restore();
    // coxa com a calça rasgada
    tube(ctx, hip, knee, 118, wk, "#cdb184", 4.5, 240 + s);
    const jag = [];
    for (let i = 0; i <= 6; i++) jag.push([knee[0] + lerp(-wk - 8, wk + 8, i / 6), knee[1] - 30 + (i % 2 ? 34 : 0)]);
    ink(ctx, jag, 3.2, { seed: 250 + s, smoothen: false });
    for (let i = 0; i < 10; i++) { const y = lerp(hip[1] + 60, knee[1] - 60, r()); const x = lerp(hip[0], knee[0], (y - hip[1]) / (knee[1] - hip[1])) + (r() - 0.5) * 120; ink(ctx, [[x, y], [x + 5, y + 18]], 2, { seed: i, alpha: 0.5 }); }
  };
  const lifted = (a + 1) / 2;
  if (lifted > 0.5) { perna(-1, 1 - lifted); perna(1, lifted); } else { perna(1, lifted); perna(-1, 1 - lifted); }
  // cintura
  shape(ctx, [[-180, 1060], [180, 1060], [200, 1330], [-200, 1330]], "#cdb184", 4.5, { seed: 260 });
  shape(ctx, [[-185, 1060], [185, 1060], [188, 1110], [-188, 1110]], "#6b4a30", 3.5, { seed: 261 });
  // tronco nu
  const torso = [[-80, 320], [-260, 380], [-280, 560], [-215, 850], [-180, 1070], [180, 1070], [215, 850], [280, 560], [260, 380], [80, 320]];
  shape(ctx, torso, PELE, 4.8, { seed: 270 });
  ctx.save(); clipTo(ctx, torso); ctx.filter = "blur(20px)"; ctx.fillStyle = PELE_SOMBRA;
  ctx.beginPath(); ctx.moveTo(-300, 300); ctx.lineTo(-170, 300); ctx.lineTo(-120, 1100); ctx.lineTo(-300, 1100); ctx.fill();
  ctx.beginPath(); ctx.ellipse(-110, 600, 120, 30, 0.1, 0, 7); ctx.fill(); ctx.beginPath(); ctx.ellipse(110, 600, 120, 30, -0.1, 0, 7); ctx.fill();
  ctx.restore();
  sujo(torso);
  ink(ctx, [[-220, 470], [-120, 600], [-10, 590]], 3, { seed: 271 }); // peitorais
  ink(ctx, [[220, 470], [120, 600], [10, 590]], 3, { seed: 272 });
  ink(ctx, [[0, 420], [0, 560]], 2, { seed: 273 });
  for (let i = 0; i < 3; i++) { ink(ctx, [[-70, 720 + i * 95], [-10, 730 + i * 95]], 2.2, { seed: 280 + i }); ink(ctx, [[70, 720 + i * 95], [10, 730 + i * 95]], 2.2, { seed: 290 + i }); }
  ink(ctx, [[0, 690], [0, 1000]], 2, { seed: 274 });
  ink(ctx, [[-6, 960], [0, 975], [6, 960]], 2.4, { seed: 275 });
  for (let i = 0; i < 40; i++) { const x = -120 + r() * 240, y = 450 + r() * 200; ink(ctx, [[x, y], [x + 4, y + 12]], 1.4, { seed: i, alpha: 0.7 }); }
  // arranhões dos espinhos
  for (const [x, y, dx, dy] of [[-160, 700, 90, 60], [90, 480, 70, 90], [40, 860, 110, 30], [-200, 920, 60, 70]]) {
    ink(ctx, [[x, y], [x + dx, y + dy]], 4, { color: "#a3171b", seed: x });
    ink(ctx, [[x + 10, y + 14], [x + dx - 10, y + dy + 10]], 2.2, { color: "#a3171b", seed: y });
  }
  // braços bombando
  const braco = (s, fwd) => {
    const sh = [s * 245, 420];
    const el = [s * lerp(300, 240, fwd), lerp(780, 740, fwd)];
    const wr = [s * lerp(330, 120, fwd), lerp(1010, 600, fwd)];
    tube(ctx, sh, el, 74, 58, PELE, 4.5, 300 + s);
    tube(ctx, el, wr, 58, 46, PELE, 4.5, 310 + s);
    ink(ctx, [[sh[0] + s * 10, sh[1] + 90], [el[0], el[1] - 60]], 2, { seed: 320 + s }); // músculo
    punho(ctx, wr[0], wr[1], lerp(1, 1.25, fwd), 330 + s);
  };
  braco(-1, (1 - a) / 2);
  braco(1, (1 + a) / 2);
  ctx.save(); ctx.translate(0, 0); cabeca(ctx, p); ctx.restore();
  ctx.restore();
}

// Pernas de lado (câmera baixa acompanhando): chão em y=0, correndo para a direita.
export function pernasLado(ctx, fase) {
  const r = rng(21);
  const pern = (off, atras) => {
    const u = ((fase / (Math.PI * 2) + off) % 1 + 1) % 1;
    let fx, fy, rot;
    if (u < 0.5) { const v = u / 0.5; fx = lerp(230, -260, v); fy = 0; rot = lerp(0.05, -0.35, Math.max(0, v - 0.6) / 0.4); }
    else { const v = (u - 0.5) / 0.5; fx = lerp(-260, 230, v); fy = -170 * Math.sin(Math.PI * v); rot = lerp(-0.6, 0.15, v); }
    const ank = [fx, fy - 70];
    const hip = [0, -1250];
    // joelho: dobra para a frente (direita)
    const mid = [(hip[0] + ank[0]) / 2, (hip[1] + ank[1]) / 2];
    const d = Math.hypot(ank[0] - hip[0], ank[1] - hip[1]);
    const bend = Math.sqrt(Math.max(0, 640 * 640 - (d / 2) ** 2));
    const knee = [mid[0] + bend * 0.9, mid[1] - 20];
    ctx.save();
    if (atras) ctx.filter = "brightness(0.78)";
    tube(ctx, knee, ank, 60, 38, PELE, 5, 500 + off * 10);
    ctx.save(); clipTo(ctx, [[knee[0] - 80, knee[1]], [ank[0] - 50, ank[1]], [ank[0] + 50, ank[1]], [knee[0] + 80, knee[1]]]);
    ctx.filter = (atras ? "brightness(0.78) " : "") + "blur(10px)"; ctx.fillStyle = PELE_SOMBRA; ctx.fillRect(Math.min(knee[0], ank[0]) - 120, knee[1], 90, 900); ctx.restore();
    for (let i = 0; i < 14; i++) { const t = 0.15 + r() * 0.7; const x = lerp(knee[0], ank[0], t) + (r() - 0.5) * 40, y = lerp(knee[1], ank[1], t); ink(ctx, [[x, y], [x + 8, y + 16]], 2, { seed: i, alpha: 0.7 }); }
    ink(ctx, [lp(knee, ank, 0.35).map((v, k) => v + (k ? 0 : -20)), lp(knee, ank, 0.55).map((v, k) => v + (k ? 0 : 25))], 4, { color: "#a3171b", seed: 9 + off });
    // pé de lado
    ctx.save(); ctx.translate(ank[0], ank[1]); ctx.rotate(rot);
    shape(ctx, [[-40, -50], [12, -46], [60, -18], [120, 2], [168, 12], [198, 28], [202, 48], [184, 60], [70, 58], [36, 48], [4, 60], [-40, 62], [-60, 40], [-58, 0]], PELE, 5, { seed: 520 });
    ink(ctx, [[-20, -20], [10, 10]], 2.4, { seed: 521 }); // tornozelo
    for (let i = 0; i < 4; i++) ink(ctx, [[160 + i * 10, 22 + i * 3], [162 + i * 10, 40 + i * 3]], 2.2, { seed: 530 + i });
    shape(ctx, [[-36, 56], [10, 58], [60, 54], [40, 62], [-20, 62]], "#9e1b1b", 0); // sola machucada
    ctx.restore();
    // coxa com a calça rasgada
    const hd = [hip[0] - knee[0], hip[1] - knee[1]], hl = Math.hypot(...hd);
    const hip2 = [knee[0] + hd[0] / hl * 1400, knee[1] + hd[1] / hl * 1400];
    tube(ctx, hip2, knee, 100, 72, "#cdb184", 5, 540 + off * 10);
    ctx.save(); clipTo(ctx, [hip2, [knee[0] - 90, knee[1]], [knee[0] + 90, knee[1]]]); ctx.restore();
    const jag = []; const dir = [ank[0] - knee[0], ank[1] - knee[1]]; const dl = Math.hypot(...dir);
    const nx = -dir[1] / dl, ny = dir[0] / dl;
    for (let i = 0; i <= 6; i++) { const s = lerp(-78, 78, i / 6), dd = i % 2 ? 46 : 0; jag.push([knee[0] + nx * s + dir[0] / dl * dd, knee[1] + ny * s + dir[1] / dl * dd]); }
    shape(ctx, [lp(knee, hip, 0.25).map((v, k) => v + (k ? ny : nx) * -82), ...jag, lp(knee, hip, 0.25).map((v, k) => v + (k ? ny : nx) * 82)], "#cdb184", 0);
    ink(ctx, jag, 3.4, { seed: 550, smoothen: false });
    ctx.restore();
  };
  pern(0.5, true);
  pern(0, false);
}

// Peito para cima, segurando uma lança na diagonal com as duas mãos
export function comLanca(ctx, p) {
  const r = rng(13);
  const torso = [[-80, 320], [-270, 380], [-300, 560], [-240, 900], [-200, 1150], [200, 1150], [240, 900], [300, 560], [270, 380], [80, 320]];
  shape(ctx, torso, PELE, 4.8, { seed: 270 });
  ctx.save(); clipTo(ctx, torso); ctx.filter = "blur(20px)"; ctx.fillStyle = PELE_SOMBRA;
  ctx.beginPath(); ctx.moveTo(-320, 300); ctx.lineTo(-180, 300); ctx.lineTo(-130, 1200); ctx.lineTo(-320, 1200); ctx.fill(); ctx.restore();
  ink(ctx, [[-230, 470], [-120, 610], [-10, 600]], 3, { seed: 271 });
  ink(ctx, [[230, 470], [120, 610], [10, 600]], 3, { seed: 272 });
  for (let i = 0; i < 3; i++) { ink(ctx, [[-70, 730 + i * 95], [-10, 740 + i * 95]], 2.2, { seed: 280 + i }); ink(ctx, [[70, 730 + i * 95], [10, 740 + i * 95]], 2.2, { seed: 290 + i }); }
  for (let i = 0; i < 40; i++) { const x = -120 + r() * 240, y = 450 + r() * 200; ink(ctx, [[x, y], [x + 4, y + 12]], 1.4, { seed: i, alpha: 0.7 }); }
  for (const [x, y, dx, dy] of [[-160, 700, 90, 60], [90, 480, 70, 90], [40, 860, 110, 30]]) ink(ctx, [[x, y], [x + dx, y + dy]], 4, { color: "#a3171b", seed: x });
  // lança: da esquerda embaixo até a direita em cima
  const A = [-520, 1300], B = [560, -420];
  ink(ctx, [A, B], 26, { color: "#5a3d26", taper: false, seed: 600 });
  ink(ctx, [[A[0] + 10, A[1] - 8], [B[0] + 10, B[1] - 8]], 5, { color: "#8a6440", taper: false, seed: 601 });
  ctx.save(); ctx.translate(B[0], B[1]); ctx.rotate(Math.atan2(B[1] - A[1], B[0] - A[0]));
  shape(ctx, [[-10, -22], [120, 0], [-10, 22], [-30, 0]], "#c9c2b0", 4, { seed: 602 }); ctx.restore();
  // braços até as mãos na lança
  const m1 = [-250, 960], m2 = [230, 300];
  tube(ctx, [-250, 420], [-330, 760], 78, 62, PELE, 4.5, 610);
  tube(ctx, [-330, 760], m1, 62, 50, PELE, 4.5, 611);
  tube(ctx, [255, 420], [360, 560], 78, 62, PELE, 4.5, 612);
  tube(ctx, [360, 560], m2, 62, 50, PELE, 4.5, 613);
  const ang = Math.atan2(B[1] - A[1], B[0] - A[0]) + Math.PI / 2;
  punho(ctx, m1[0], m1[1], 1.25, 620, ang);
  punho(ctx, m2[0], m2[1], 1.25, 630, ang);
  cabeca(ctx, p);
}
