// Ferramentas de desenho: traço de nanquim afinando nas pontas, curvas suaves, números aleatórios fixos.
export function rng(seed) {
  let s = seed | 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const lerp = (a, b, t) => a + (b - a) * t;
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const easeIO = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
export const lp = (A, B, t) => [lerp(A[0], B[0], t), lerp(A[1], B[1], t)];

// Catmull-Rom: pontos de controle -> pontos densos
export function spline(pts, closed = false, seg = 7) {
  const n = pts.length;
  if (n < 3) return pts.map((p) => [p[0], p[1]]);
  const g = (i) => (closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))]);
  const out = [];
  const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = g(i - 1), p1 = g(i), p2 = g(i + 1), p3 = g(i + 2);
    for (let s = 0; s < seg; s++) {
      const t = s / seg, t2 = t * t, t3 = t2 * t;
      out.push([0, 1].map((k) => 0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)));
    }
  }
  out.push(closed ? out[0] : [pts[n - 1][0], pts[n - 1][1]]);
  return out;
}

export function trace(ctx, P) {
  ctx.beginPath();
  P.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])));
}

export const INK = "#17110f";

// Traço de pincel: largura varia ao longo da linha e afina nas pontas.
export function ink(ctx, pts, w, o = {}) {
  const { color = INK, closed = false, taper = true, seed = 3, smoothen = true, alpha = 1 } = o;
  const P = smoothen ? spline(pts, closed, 6) : pts;
  const n = P.length;
  if (n < 2) return;
  const L = [], R = [];
  for (let i = 0; i < n; i++) {
    const a = P[Math.max(0, i - 1)], b = P[Math.min(n - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
    const u = i / (n - 1);
    let k = taper && !closed ? Math.pow(Math.max(0, Math.sin(Math.PI * u)), 0.55) : 1;
    k *= 1 + 0.22 * Math.sin(u * 6.3 + seed * 1.7) + 0.12 * Math.sin(u * 17 + seed * 3.1);
    const hw = w * 0.5 * Math.max(k, 0.12);
    L.push([P[i][0] - dy * hw, P[i][1] + dx * hw]);
    R.push([P[i][0] + dy * hw, P[i][1] - dx * hw]);
  }
  ctx.save();
  ctx.globalAlpha *= alpha;
  ctx.beginPath();
  L.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1])));
  for (let i = R.length - 1; i >= 0; i--) ctx.lineTo(R[i][0], R[i][1]);
  ctx.closePath();
  ctx.fillStyle = color;
  ctx.fill();
  ctx.restore();
}

// Forma fechada: preenche e contorna com nanquim
export function shape(ctx, pts, fill, lw = 4, o = {}) {
  const P = spline(pts, true, 7);
  trace(ctx, P);
  ctx.closePath();
  if (fill) { ctx.fillStyle = fill; ctx.fill(); }
  if (lw > 0) ink(ctx, pts, lw, { closed: true, ...o });
  return P;
}

export function clipTo(ctx, pts) {
  trace(ctx, spline(pts, true, 7));
  ctx.closePath();
  ctx.clip();
}

export function canvas(w, h) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  return c;
}

// Membro (braço/perna) como tubo afinando
export function tube(ctx, A, B, wa, wb, fill, lw = 4, seed = 1) {
  const dx = B[0] - A[0], dy = B[1] - A[1], d = Math.hypot(dx, dy) || 1;
  const nx = -dy / d, ny = dx / d;
  const mid = [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], wm = (wa + wb) / 2 * 1.06;
  const pts = [
    [A[0] + nx * wa, A[1] + ny * wa], [mid[0] + nx * wm, mid[1] + ny * wm], [B[0] + nx * wb, B[1] + ny * wb],
    [B[0] + dx / d * wb * 0.6, B[1] + dy / d * wb * 0.6],
    [B[0] - nx * wb, B[1] - ny * wb], [mid[0] - nx * wm, mid[1] - ny * wm], [A[0] - nx * wa, A[1] - ny * wa],
    [A[0] - dx / d * wa * 0.6, A[1] - dy / d * wa * 0.6],
  ];
  return shape(ctx, pts, fill, lw, { seed });
}

// manchas de tinta (folhagem, sujeira)
export function dabs(ctx, r, n, cx, cy, rx, ry, cols, size, alpha = 1) {
  ctx.save();
  ctx.globalAlpha = alpha;
  for (let i = 0; i < n; i++) {
    const a = r() * Math.PI * 2, d = Math.sqrt(r());
    const x = cx + Math.cos(a) * rx * d, y = cy + Math.sin(a) * ry * d;
    ctx.fillStyle = cols[(r() * cols.length) | 0];
    ctx.beginPath();
    ctx.ellipse(x, y, size * (0.6 + r() * 0.8), size * (0.35 + r() * 0.4), r() * 3.14, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}
