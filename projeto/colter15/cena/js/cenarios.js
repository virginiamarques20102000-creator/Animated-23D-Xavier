// Cenários pintados (pré-desenhados uma vez em telas grandes): pôr do sol, floresta com raios de luz, rio à noite.
import { canvas, rng, ink, shape, dabs, lerp, clipTo, trace, spline } from "./util.js";

function arvore(ctx, r, x, base, h, w, cor) {
  // tronco rosado/avermelhado iluminado de um lado, copa de manchinhas com contorno
  const tronco = [[x - w, base], [x - w * 0.7, base - h * 0.6], [x - w * 0.5, base - h], [x + w * 0.5, base - h], [x + w * 0.7, base - h * 0.6], [x + w, base]];
  shape(ctx, tronco, cor.tronco, 3, { seed: x | 0 });
  ctx.save(); clipTo(ctx, tronco); ctx.fillStyle = cor.troncoS; ctx.fillRect(x - w * 1.2, base - h, w * 0.9, h); ctx.restore();
  for (let i = 0; i < 5; i++) { const y = base - r() * h; ink(ctx, [[x - w * 0.5, y], [x - w * 0.1, y - 8]], 1.6, { seed: i, alpha: 0.6 }); }
  const cy = base - h, rx = w * 6 + r() * 60, ry = h * 0.28 + r() * 40;
  // contorno recortado da copa
  const pts = [];
  for (let i = 0; i < 18; i++) { const a = (i / 18) * Math.PI * 2, k = 0.82 + r() * 0.3; pts.push([x + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k]); }
  shape(ctx, pts, cor.copaS, 3, { seed: (x * 7) | 0 });
  dabs(ctx, r, 260, x + rx * 0.12, cy - ry * 0.15, rx * 0.85, ry * 0.8, cor.copa, 11);
  dabs(ctx, r, 70, x + rx * 0.3, cy - ry * 0.4, rx * 0.5, ry * 0.4, cor.luz, 9);
}

function grama(ctx, r, x0, y0, x1, y1, n, cols, alt) {
  for (let i = 0; i < n; i++) {
    const x = lerp(x0, x1, r()), y = lerp(y0, y1, Math.pow(r(), 0.8));
    const k = (y - y0) / (y1 - y0 + 1);
    const h = alt * (0.4 + k) * (0.6 + r() * 0.6);
    ctx.strokeStyle = cols[(r() * cols.length) | 0];
    ctx.lineWidth = 1.2 + k * 2.4;
    ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + (r() - 0.5) * h * 0.4, y - h * 0.6, x + (r() - 0.5) * h * 0.6, y - h); ctx.stroke();
  }
}

export function raios(ctx, x, y, ang, n, len, cor, alpha, r, larg = 90) {
  ctx.save();
  ctx.globalCompositeOperation = "screen";
  ctx.filter = "blur(18px)";
  for (let i = 0; i < n; i++) {
    const a = ang + (r() - 0.5) * 0.25, w = larg * (0.5 + r());
    const ox = x + (r() - 0.5) * 500;
    const g = ctx.createLinearGradient(ox, y, ox + Math.cos(a) * len, y + Math.sin(a) * len);
    g.addColorStop(0, cor.replace("A", (alpha * (0.5 + r() * 0.5)).toFixed(3))); g.addColorStop(1, cor.replace("A", "0"));
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(ox - w * 0.3, y); ctx.lineTo(ox + w * 0.3, y);
    ctx.lineTo(ox + Math.cos(a) * len + w, y + Math.sin(a) * len); ctx.lineTo(ox + Math.cos(a) * len - w, y + Math.sin(a) * len);
    ctx.fill();
  }
  ctx.restore();
}

// ---------- pôr do sol (planos 1 e 2) ----------
export function porDoSol() {
  const c = canvas(1300, 2100), x = c.getContext("2d"), r = rng(101);
  const g = x.createLinearGradient(0, 0, 0, 1150);
  g.addColorStop(0, "#d98aa0"); g.addColorStop(0.45, "#f3a487"); g.addColorStop(1, "#ffd9a6");
  x.fillStyle = g; x.fillRect(0, 0, 1300, 2100);
  // sol baixo e brilho
  const s = x.createRadialGradient(900, 1060, 10, 900, 1060, 520);
  s.addColorStop(0, "rgba(255,246,215,1)"); s.addColorStop(0.12, "rgba(255,236,190,0.95)"); s.addColorStop(0.4, "rgba(255,200,150,0.35)"); s.addColorStop(1, "rgba(255,190,150,0)");
  x.fillStyle = s; x.fillRect(0, 400, 1300, 1300);
  // nuvens finas
  for (let i = 0; i < 6; i++) { x.fillStyle = `rgba(255,${200 + i * 6},${190 + i * 5},0.5)`; x.beginPath(); x.ellipse(r() * 1300, 300 + r() * 600, 260 + r() * 200, 18 + r() * 14, 0, 0, 7); x.fill(); }
  // morros distantes com névoa
  const morro = (y0, amp, cor, seed) => { const rr = rng(seed); const pts = [[-50, 2100], [-50, y0]]; for (let i = 0; i <= 10; i++) pts.push([i * 140, y0 - Math.sin(i * 0.9 + seed) * amp - rr() * 30]); pts.push([1350, y0], [1350, 2100]); shape(x, pts, cor, 2.5, { seed }); };
  morro(1080, 70, "#a888a8", 3);
  morro(1130, 50, "#8a7896", 5);
  x.fillStyle = "rgba(255,210,180,0.35)"; x.fillRect(0, 1000, 1300, 200);
  // fileira de árvores escuras
  for (let i = 0; i < 9; i++) arvore(x, r, 60 + i * 150 + r() * 60, 1215, 120 + r() * 60, 9, { tronco: "#5b3e44", troncoS: "#3c2a32", copa: ["#4f5a4a", "#5a6650", "#465243"], copaS: "#394236", luz: ["#c99a6a", "#d9a46e"] });
  // campo
  const gc = x.createLinearGradient(0, 1200, 0, 2100);
  gc.addColorStop(0, "#c8ad5e"); gc.addColorStop(0.5, "#9a9a4a"); gc.addColorStop(1, "#5e6a34");
  x.fillStyle = gc; x.fillRect(0, 1205, 1300, 900);
  ink(x, [[0, 1206], [650, 1200], [1300, 1208]], 3, { seed: 9 });
  grama(x, r, 0, 1210, 1300, 2100, 5000, ["#6f7a36", "#8a8c40", "#e6b56a", "#b99a4a", "#4f5c2a"], 60);
  return c;
}

// silhueta escura de um captor (primeiro plano desfocado)
export function captor(lado) {
  const c = canvas(700, 1400), x = c.getContext("2d");
  x.translate(lado < 0 ? 0 : 700, 0); x.scale(lado < 0 ? 1 : -1, 1);
  shape(x, [[-60, 1400], [-40, 760], [60, 600], [200, 560], [240, 420], [230, 300], [300, 220], [380, 260], [400, 400], [380, 520], [470, 600], [560, 760], [600, 1400]], "#1d1416", 0);
  shape(x, [[300, 240], [330, 90], [350, 80], [336, 250]], "#2a1d1e", 0); // pena
  x.fillStyle = "#3a2622"; x.fillRect(560, 0, 22, 1400); // lança
  x.fillStyle = "#c9b48a"; x.beginPath(); x.moveTo(548, 60); x.lineTo(571, -60); x.lineTo(594, 60); x.fill();
  return c;
}

// ---------- floresta de dia (planos 3 e 4) ----------
export function floresta() {
  const W = 3600, c = canvas(W, 1920), x = c.getContext("2d"), r = rng(202);
  const g = x.createLinearGradient(0, 0, 0, 1300);
  g.addColorStop(0, "#6f9fd6"); g.addColorStop(0.6, "#a9c7e0"); g.addColorStop(1, "#e8d9c4");
  x.fillStyle = g; x.fillRect(0, 0, W, 1920);
  // fundo nebuloso com troncos claros
  for (let i = 0; i < 40; i++) { const tx = r() * W; x.fillStyle = `rgba(190,170,190,${0.35 + r() * 0.3})`; x.fillRect(tx, 300, 16 + r() * 14, 1000); }
  x.fillStyle = "rgba(240,225,215,0.45)"; x.fillRect(0, 700, W, 600);
  const cor = { tronco: "#c98a7c", troncoS: "#7d4f52", copa: ["#5f8a4a", "#77a257", "#4b7440", "#8fb865"], copaS: "#3f6338", luz: ["#d7e38a", "#f0e7a0"] };
  for (let i = 0; i < 16; i++) arvore(x, r, 100 + i * 225 + r() * 80, 1320, 820 + r() * 300, 22 + r() * 14, cor);
  // arbustos arroxeados
  for (let i = 0; i < 26; i++) { const bx = r() * W; const pts = []; for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; pts.push([bx + Math.cos(a) * 150 * (0.8 + r() * 0.3), 1290 + Math.sin(a) * 80 * (0.8 + r() * 0.3)]); } shape(x, pts, "#5b5a92", 3, { seed: i }); dabs(x, r, 120, bx, 1270, 140, 60, ["#6f6ca8", "#4e4c82", "#8783bd"], 9); }
  // chão de terra e grama
  const gc = x.createLinearGradient(0, 1320, 0, 1920);
  gc.addColorStop(0, "#a6a65a"); gc.addColorStop(1, "#6d6a3a");
  x.fillStyle = gc; x.fillRect(0, 1320, W, 600);
  grama(x, r, 0, 1320, W, 1920, 9000, ["#83933f", "#b0b45a", "#5d6c2c", "#d8c976"], 50);
  return c;
}

export function chaoEspinhos() {
  const W = 4000, c = canvas(W, 700), x = c.getContext("2d"), r = rng(303);
  const g = x.createLinearGradient(0, 0, 0, 700);
  g.addColorStop(0, "#8a6d45"); g.addColorStop(1, "#4f3a26");
  x.fillStyle = g; x.fillRect(0, 60, W, 640);
  { const gg = x.createLinearGradient(0, 40, 0, 130); gg.addColorStop(0, "rgba(140,150,70,0)"); gg.addColorStop(1, "rgba(140,150,70,0.9)"); x.fillStyle = gg; x.fillRect(0, 40, W, 90); }
  grama(x, r, 0, 60, W, 700, 4000, ["#6d7a35", "#9aa24c", "#4c5426", "#c4b064"], 70);
  // pedrinhas e terra
  for (let i = 0; i < 400; i++) { x.fillStyle = r() < 0.5 ? "#5a4330" : "#9c8058"; x.beginPath(); x.ellipse(r() * W, 80 + r() * 600, 3 + r() * 6, 2 + r() * 3, 0, 0, 7); x.fill(); }
  // galhos com espinhos
  for (let i = 0; i < 28; i++) {
    const bx = r() * W, by = 70 + r() * 200, L = 180 + r() * 200, a = (r() - 0.5) * 0.5;
    const ex = bx + Math.cos(a) * L, ey = by + Math.sin(a) * L * 0.3;
    ink(x, [[bx, by], [(bx + ex) / 2, (by + ey) / 2 - 12], [ex, ey]], 9, { color: "#3b2a1e", seed: i });
    for (let k = 0; k < 9; k++) { const t = r(), px = lerp(bx, ex, t), py = lerp(by, ey, t) - 6; const s = r() < 0.5 ? -1 : 1; ink(x, [[px, py], [px + 8, py + s * 26]], 4, { color: "#2a1d14", seed: k }); }
  }
  // gotas de sangue deixadas no caminho
  for (let i = 0; i < 26; i++) { const bx = r() * W, by = 140 + r() * 120; x.fillStyle = "#8e1418"; x.beginPath(); x.ellipse(bx, by, 9 + r() * 10, 4 + r() * 4, 0, 0, 7); x.fill(); x.beginPath(); x.arc(bx + 22, by + 3, 3, 0, 7); x.fill(); }
  grama(x, r, 0, 40, W, 120, 2500, ["#83933f", "#b0b45a", "#5d6c2c", "#d8c976"], 60);
  return c;
}

export function arbusto(seed, cor = ["#5a5893", "#46447a", "#7d79b4"]) {
  const c = canvas(700, 600), x = c.getContext("2d"), r = rng(seed);
  const pts = []; for (let k = 0; k < 14; k++) { const a = (k / 14) * Math.PI * 2; pts.push([350 + Math.cos(a) * 300 * (0.8 + r() * 0.3), 320 + Math.sin(a) * 240 * (0.8 + r() * 0.3)]); }
  shape(x, pts, cor[1], 4, { seed });
  dabs(x, r, 500, 350, 300, 290, 230, cor, 16);
  // espinhos
  for (let i = 0; i < 10; i++) { const bx = 60 + r() * 580, by = 100 + r() * 400; ink(x, [[bx, by], [bx + 120, by - 40]], 7, { color: "#2a1d14", seed: i }); }
  return c;
}

// ---------- rio à noite (plano 5) ----------
export function rioNoite() {
  const c = canvas(1300, 2100), x = c.getContext("2d"), r = rng(404);
  const g = x.createLinearGradient(0, 0, 0, 1000);
  g.addColorStop(0, "#0b1530"); g.addColorStop(0.7, "#1f2f5c"); g.addColorStop(1, "#3c4a7e");
  x.fillStyle = g; x.fillRect(0, 0, 1300, 2100);
  // lua e brilho
  const m = x.createRadialGradient(300, 260, 10, 300, 260, 420);
  m.addColorStop(0, "rgba(235,240,255,1)"); m.addColorStop(0.1, "rgba(220,228,255,0.9)"); m.addColorStop(0.35, "rgba(150,170,230,0.25)"); m.addColorStop(1, "rgba(120,140,220,0)");
  x.fillStyle = m; x.fillRect(0, 0, 900, 800);
  for (let i = 0; i < 70; i++) { x.fillStyle = `rgba(230,235,255,${0.3 + r() * 0.6})`; x.fillRect(r() * 1300, r() * 800, 2, 2); }
  // margem do outro lado com pinheiros escuros
  const pts = [[-50, 1100], [-50, 980]];
  for (let i = 0; i <= 26; i++) { const xx = i * 52; pts.push([xx - 20, 960 - r() * 40], [xx, 760 - r() * 180], [xx + 20, 960 - r() * 40]); }
  pts.push([1350, 980], [1350, 1100]);
  shape(x, pts, "#141c36", 3, { seed: 4, smoothen: false });
  x.fillStyle = "rgba(90,110,180,0.25)"; x.fillRect(0, 900, 1300, 160);
  // água
  const ga = x.createLinearGradient(0, 1050, 0, 2100);
  ga.addColorStop(0, "#2c3d72"); ga.addColorStop(1, "#141f44");
  x.fillStyle = ga; x.fillRect(0, 1050, 1300, 1050);
  ink(x, [[0, 1052], [1300, 1050]], 3, { seed: 7, taper: false });
  return c;
}

export function troncos() {
  const c = canvas(1400, 900), x = c.getContext("2d"), r = rng(505);
  const tronco = (x0, y0, x1, y1, w, seed) => {
    const dx = x1 - x0, dy = y1 - y0, d = Math.hypot(dx, dy), ux = dx / d, uy = dy / d, nx = -uy * w, ny = ux * w;
    const pts = [[x0 + nx, y0 + ny], [(x0 + x1) / 2 + nx * 1.05, (y0 + y1) / 2 + ny * 1.05], [x1 + nx, y1 + ny], [x1 - nx, y1 - ny], [(x0 + x1) / 2 - nx * 0.95, (y0 + y1) / 2 - ny * 0.95], [x0 - nx, y0 - ny]];
    shape(x, pts, "#2d2533", 5, { seed });
    x.save(); trace(x, spline(pts, true, 7)); x.clip();
    x.filter = "blur(14px)"; x.fillStyle = "#16111c"; x.beginPath(); x.moveTo(x0 + nx * 1.2, y0 + ny * 1.2); x.lineTo(x1 + nx * 1.2, y1 + ny * 1.2); x.lineTo(x1, y1); x.lineTo(x0, y0); x.fill();
    x.restore();
    for (let i = 0; i < 30; i++) { const t = r(), s = (r() - 0.5) * 1.5; const px = lerp(x0, x1, t) + nx * s * 0.6, py = lerp(y0, y1, t) + ny * s * 0.6; ink(x, [[px, py], [px + ux * (40 + r() * 60), py + uy * (40 + r() * 60)]], 2.6, { seed: i, alpha: 0.8 }); }
    ink(x, [[x0 - nx * 0.85, y0 - ny * 0.85], [x1 - nx * 0.85, y1 - ny * 0.85]], 8, { color: "#8aa0e0", seed, alpha: 0.85 });
    // ponta cortada com anéis
    const ang = Math.atan2(uy, ux);
    x.save(); x.translate(x1, y1); x.rotate(ang);
    shape(x, [[-w * 0.35, -w], [w * 0.3, -w * 0.9], [w * 0.4, 0], [w * 0.3, w * 0.9], [-w * 0.35, w]], "#7c6a64", 4, { seed: seed + 5 });
    for (let k2 = 1; k2 < 4; k2++) { x.strokeStyle = "rgba(30,20,30,0.6)"; x.lineWidth = 2; x.beginPath(); x.ellipse(0, 0, w * 0.3 * k2 / 4, w * 0.85 * k2 / 4, 0, 0, 7); x.stroke(); }
    x.restore();
  };
  tronco(-150, 520, 900, 260, 78, 1);
  tronco(1500, 640, 760, 430, 66, 2);
  tronco(-150, 120, 620, 330, 58, 3);
  return c;
}
