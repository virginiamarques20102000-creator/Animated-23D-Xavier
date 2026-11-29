// src/motor2d.js
var W = 1920;
var H = 1080;
var Plano = class {
  // pintar(g, pxPorMetro) desenha numa tela de larguraM x alturaM metros; âncora = pé no centro embaixo
  constructor({ x = 0, y = 0, z = 10, larguraM, alturaM, pintar, ppm = 120, ancora = "base" }) {
    Object.assign(this, { x, y, z, larguraM, alturaM, ancora });
    this.c = document.createElement("canvas");
    this.c.width = Math.ceil(larguraM * ppm);
    this.c.height = Math.ceil(alturaM * ppm);
    const g = this.c.getContext("2d");
    g.scale(ppm, ppm);
    pintar(g, ppm, this);
    this.ppm = ppm;
    this.blur = /* @__PURE__ */ new Map();
  }
  versao(b) {
    const k = b < 1 ? 0 : b < 3 ? 2 : b < 6 ? 4 : b < 12 ? 8 : 16;
    if (!k) return this.c;
    if (!this.blur.has(k)) {
      const c = document.createElement("canvas");
      c.width = this.c.width;
      c.height = this.c.height;
      const g = c.getContext("2d");
      g.filter = `blur(${k}px)`;
      g.drawImage(this.c, 0, 0);
      this.blur.set(k, c);
    }
    return this.blur.get(k);
  }
};
var Camera = class {
  constructor() {
    this.x = 0;
    this.y = 1.6;
    this.z = -6;
    this.fov = 40;
    this.roll = 0;
    this.alvoY = 1.2;
    this.ox = 0;
    this.oy = 0;
  }
  get f() {
    return H / 2 / Math.tan(this.fov * Math.PI / 360);
  }
  // inclinação simples: o horizonte desloca conforme o alvo (olhar para baixo/cima)
  get hz() {
    return H / 2 + (this.y - this.alvoY) * this.f / 8 + this.oy;
  }
  proj(x, y, z) {
    const d = z - this.z;
    if (d <= 0.05) return null;
    const s = this.f / d;
    return { x: W / 2 + (x - this.x) * s + this.ox, y: this.hz - (y - this.y) * s, s, d };
  }
};
function desenharPlano(g, cam, p, foco, abertura) {
  const pr = cam.proj(p.x, p.y, p.z);
  if (!pr) return;
  const w2 = p.larguraM * pr.s, h2 = p.alturaM * pr.s;
  if (pr.x + w2 / 2 < -200 || pr.x - w2 / 2 > W + 200) return;
  const desf = abertura * Math.abs(1 / pr.d - 1 / foco) * 900;
  const img = p.versao(desf * p.c.width / Math.max(w2, 1));
  const top = p.ancora === "base" ? pr.y - h2 : pr.y - h2 / 2;
  g.drawImage(img, pr.x - w2 / 2, top, w2, h2);
}
function desenharChao(g, cam, tex, corNevoa, zMax = 200, texM = 2.5) {
  const hz = cam.hz;
  for (let sy = Math.max(0, Math.floor(hz)); sy < H; sy += 3) {
    const dy = sy - hz;
    if (dy <= 0) continue;
    const d = cam.y * cam.f / dy;
    if (d > zMax) continue;
    const z = cam.z + d, larguraM = W / cam.f * d;
    const u0 = (cam.x - larguraM / 2 - cam.ox * d / cam.f) / texM * tex.width, du = larguraM / texM * tex.width;
    const v = (z / texM % 1 + 1) % 1 * (tex.height - 3);
    drawFaixa(g, tex, u0, v, du, sy);
  }
  const gr = g.createLinearGradient(0, hz - 10, 0, hz + 260);
  gr.addColorStop(0, corNevoa);
  gr.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = gr;
  g.fillRect(0, hz - 10, W, 270);
}
function drawFaixa(g, tex, u0, v, du, sy) {
  const tw = tex.width;
  let u = (u0 % tw + tw) % tw, x = 0;
  const k = W / du;
  while (x < W) {
    const seg = Math.min(tw - u, (W - x) / k);
    g.drawImage(tex, u, v, Math.max(1, seg), 3, x, sy, seg * k + 1, 3);
    x += seg * k;
    u = 0;
  }
}
var expoOut = (u) => u <= 0 ? 0 : u >= 1 ? 1 : (1 - Math.pow(2, -10 * u)) / (1 - Math.pow(2, -10));
function chaves(ini, ks) {
  return (t) => {
    const c = { ...ini };
    for (let i = 0; i < ks.length; i++) {
      const k = ks[i];
      if (t < k.t) break;
      const d = k.d ?? 0.55, nx = ks[i + 1] ? ks[i + 1].t : k.t + d * 3;
      const e = k.lin ? Math.min(1, (t - k.t) / d) : 0.88 * expoOut((t - k.t) / d) + 0.12 * Math.min(1, (t - k.t) / Math.max(nx - k.t, d));
      for (const n of ["x", "y", "z", "fov", "alvoY"]) if (k[n] !== void 0) c[n] = c[n] + (k[n] - c[n]) * e;
    }
    return c;
  };
}

// src/pintura.js
var h = (n) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
var hashP = h;
function grad(g, x0, y0, x1, y1, stops) {
  const gr = g.createLinearGradient(x0, y0, x1, y1);
  stops.forEach(([o, c]) => gr.addColorStop(o, c));
  return gr;
}

// src/castelo.js
var TINTA = "#121118";
function parede() {
  return (g, ppm, p) => {
    const w2 = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, 0, a, [[0, "#4a4250"], [0.5, "#7a6e6a"], [1, "#8e7f72"]]);
    g.fillRect(0, 0, w2, a);
    const bh = 0.42;
    for (let r = 0; r * bh < a; r++) {
      const off = r % 2 * 0.45;
      for (let x = -off; x < w2; x += 0.9) {
        const k = r * 97 + Math.floor(x * 10);
        const l = 0.82 + hashP(k) * 0.3;
        g.fillStyle = `rgba(${Math.round(150 * l)},${Math.round(136 * l)},${Math.round(126 * l)},0.55)`;
        g.fillRect(x + 0.03, r * bh + 0.03, 0.84, bh - 0.06);
        g.fillStyle = "rgba(255,240,220,0.08)";
        g.fillRect(x + 0.03, r * bh + 0.03, 0.84, 0.05);
      }
    }
    g.strokeStyle = "rgba(30,24,34,0.45)";
    g.lineWidth = 0.025;
    for (let r = 0; r * bh < a; r++) {
      g.beginPath();
      g.moveTo(0, r * bh);
      g.lineTo(w2, r * bh);
      g.stroke();
    }
    g.save();
    g.translate(0, a - 7);
    for (const cx of [w2 * 0.3, w2 * 0.7]) {
      const y0 = 1.6, jw = 1.4, jh = 3;
      g.fillStyle = "#2a2430";
      g.beginPath();
      g.moveTo(cx - jw / 2 - 0.15, y0 + jh);
      g.lineTo(cx - jw / 2 - 0.15, y0 + 0.85);
      g.arc(cx, y0 + 0.85, jw / 2 + 0.15, Math.PI, 0);
      g.lineTo(cx + jw / 2 + 0.15, y0 + jh);
      g.closePath();
      g.fill();
      g.fillStyle = grad(g, 0, y0, 0, y0 + jh, [[0, "#5e8fd8"], [0.7, "#a8c8ee"], [1, "#f0d8b0"]]);
      g.beginPath();
      g.moveTo(cx - jw / 2, y0 + jh);
      g.lineTo(cx - jw / 2, y0 + 0.85);
      g.arc(cx, y0 + 0.85, jw / 2, Math.PI, 0);
      g.lineTo(cx + jw / 2, y0 + jh);
      g.closePath();
      g.fill();
      g.fillStyle = "rgba(255,255,255,0.8)";
      g.beginPath();
      g.ellipse(cx - 0.2, y0 + 1.5, 0.35, 0.12, 0, 0, Math.PI * 2);
      g.fill();
      g.strokeStyle = "#2a2430";
      g.lineWidth = 0.06;
      g.beginPath();
      g.moveTo(cx, y0 + 0.2);
      g.lineTo(cx, y0 + jh);
      g.moveTo(cx - jw / 2, y0 + 1.7);
      g.lineTo(cx + jw / 2, y0 + 1.7);
      g.stroke();
      g.fillStyle = "#9a8c80";
      g.fillRect(cx - jw / 2 - 0.3, y0 + jh, jw + 0.6, 0.18);
    }
    for (const cx of [w2 * 0.12, w2 * 0.5, w2 * 0.88]) {
      const y0 = 0.9, bw = 1.2, bh2 = 3.4;
      g.fillStyle = "#3a2a1a";
      g.fillRect(cx - bw / 2 - 0.15, y0 - 0.1, bw + 0.3, 0.1);
      g.fillStyle = grad(g, cx - bw / 2, 0, cx + bw / 2, 0, [[0, "#7a1622"], [0.5, "#b8283a"], [1, "#6a121c"]]);
      g.beginPath();
      g.moveTo(cx - bw / 2, y0);
      g.lineTo(cx + bw / 2, y0);
      g.lineTo(cx + bw / 2, y0 + bh2);
      g.lineTo(cx, y0 + bh2 - 0.45);
      g.lineTo(cx - bw / 2, y0 + bh2);
      g.closePath();
      g.fill();
      g.strokeStyle = "#e0b23e";
      g.lineWidth = 0.06;
      g.stroke();
      g.fillStyle = "#e0b23e";
      g.beginPath();
      const cy = y0 + 1.3;
      g.moveTo(cx - 0.35, cy + 0.25);
      g.lineTo(cx - 0.35, cy - 0.15);
      g.lineTo(cx - 0.18, cy + 0.05);
      g.lineTo(cx, cy - 0.3);
      g.lineTo(cx + 0.18, cy + 0.05);
      g.lineTo(cx + 0.35, cy - 0.15);
      g.lineTo(cx + 0.35, cy + 0.25);
      g.closePath();
      g.fill();
    }
    for (const cx of [w2 * 0.4 - 0.5, w2 * 0.6 + 0.5, w2 * 0.08 + 1.6, w2 * 0.92 - 1.6]) {
      g.fillStyle = "#2a2028";
      g.fillRect(cx - 0.05, 2.6, 0.1, 0.5);
      g.fillStyle = "#5a3a22";
      g.beginPath();
      g.moveTo(cx - 0.12, 2.4);
      g.lineTo(cx + 0.12, 2.4);
      g.lineTo(cx + 0.06, 2.75);
      g.lineTo(cx - 0.06, 2.75);
      g.closePath();
      g.fill();
      const gl = g.createRadialGradient(cx, 2.2, 0, cx, 2.2, 1.6);
      gl.addColorStop(0, "rgba(255,190,100,0.35)");
      gl.addColorStop(1, "rgba(255,170,80,0)");
      g.fillStyle = gl;
      g.fillRect(cx - 1.6, 0.6, 3.2, 3.2);
    }
    g.restore();
    g.fillStyle = grad(g, 0, a - 0.8, 0, a, [[0, "rgba(20,14,24,0)"], [1, "rgba(20,14,24,0.5)"]]);
    g.fillRect(0, a - 0.8, w2, 0.8);
  };
}
var TOCHAS = (w2) => [w2 * 0.4 - 0.5, w2 * 0.6 + 0.5, w2 * 0.08 + 1.6, w2 * 0.92 - 1.6].map((cx) => [cx - w2 / 2, 7 - 2.4]);
function coluna() {
  return (g, ppm, p) => {
    const w2 = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w2, 0, [[0, "#4a4048"], [0.35, "#a8988a"], [0.6, "#8a7c70"], [1, "#3a3238"]]);
    g.fillRect(w2 * 0.15, 0, w2 * 0.7, a);
    g.strokeStyle = "rgba(20,15,25,0.4)";
    g.lineWidth = 0.03;
    for (let y = 0.5; y < a; y += 0.5) {
      g.beginPath();
      g.moveTo(w2 * 0.15, y);
      g.lineTo(w2 * 0.85, y);
      g.stroke();
    }
    g.fillStyle = grad(g, 0, 0, w2, 0, [[0, "#3a3238"], [0.4, "#b0a092"], [1, "#2e282e"]]);
    g.fillRect(0, a - 0.5, w2, 0.5);
    g.fillRect(0, 0, w2, 0.45);
  };
}
function trono() {
  return (g, ppm, p) => {
    const w2 = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w2, 0, [[0, "#8a5a1e"], [0.5, "#e0b23e"], [1, "#7a4a16"]]);
    g.beginPath();
    g.moveTo(0.05, a);
    g.lineTo(0.05, 0.5);
    g.quadraticCurveTo(w2 / 2, -0.15, w2 - 0.05, 0.5);
    g.lineTo(w2 - 0.05, a);
    g.closePath();
    g.fill();
    g.lineWidth = 0.04;
    g.strokeStyle = TINTA;
    g.stroke();
    g.fillStyle = grad(g, 0, 0.4, 0, a, [[0, "#8e1a2a"], [1, "#5a0e18"]]);
    g.beginPath();
    g.moveTo(0.22, a);
    g.lineTo(0.22, 0.6);
    g.quadraticCurveTo(w2 / 2, 0.12, w2 - 0.22, 0.6);
    g.lineTo(w2 - 0.22, a);
    g.closePath();
    g.fill();
    g.fillStyle = "#ffe07a";
    g.beginPath();
    g.arc(w2 / 2, 0.2, 0.09, 0, Math.PI * 2);
    g.fill();
    g.stroke();
  };
}
function mesaFrente() {
  return (g, ppm, p) => {
    const w2 = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w2, 0, [[0, "#d8cfc0"], [0.6, "#f6efe2"], [1, "#e8dccb"]]);
    g.beginPath();
    g.moveTo(0, 0);
    g.lineTo(w2, 0);
    g.lineTo(w2, a * 0.62);
    for (let x = w2; x >= 0; x -= w2 / 14) g.quadraticCurveTo(x - w2 / 28, a * 0.66, x - w2 / 14, a * 0.62);
    g.closePath();
    g.fill();
    g.lineWidth = 0.025;
    g.strokeStyle = TINTA;
    g.stroke();
    g.fillStyle = "#a8283a";
    g.fillRect(0, a * 0.5, w2, 0.07);
    g.strokeStyle = "rgba(120,100,80,0.25)";
    g.lineWidth = 0.02;
    for (let x = w2 / 14; x < w2; x += w2 / 14) {
      g.beginPath();
      g.moveTo(x, 0.05);
      g.lineTo(x, a * 0.6);
      g.stroke();
    }
    g.fillStyle = "#3a2618";
    for (const x of [0.2, w2 - 0.32]) g.fillRect(x, a * 0.62, 0.12, a * 0.38);
  };
}
function texturaLajotas() {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 512;
  const g = c.getContext("2d");
  g.fillStyle = "#6e6058";
  g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
    const l = 0.85 + hashP(i * 7 + j) * 0.3;
    g.fillStyle = `rgb(${Math.round(128 * l)},${Math.round(112 * l)},${Math.round(100 * l)})`;
    g.fillRect(i * 128 + 3, j * 128 + 3, 122, 122);
  }
  for (let i = 0; i < 2500; i++) {
    g.fillStyle = `rgba(${hashP(i) > 0.5 ? "255,240,220" : "30,20,20"},0.06)`;
    g.beginPath();
    g.ellipse(hashP(i * 3) * 512, hashP(i * 5) * 512, 2 + hashP(i) * 6, 1 + hashP(i * 2) * 3, hashP(i * 9) * 3, 0, Math.PI * 2);
    g.fill();
  }
  return c;
}
function contorno(g, s, k = 0.012) {
  g.lineWidth = Math.max(2, s * k);
  g.strokeStyle = TINTA;
  g.lineJoin = "round";
  g.stroke();
}
function coxa(g, x, y, s, ang = 0, mordida = 0) {
  g.save();
  g.translate(x, y);
  g.rotate(ang);
  g.fillStyle = "#f2ead8";
  g.beginPath();
  g.roundRect(-0.015 * s, -0.02 * s, 0.09 * s, 0.04 * s, 0.02 * s);
  g.fill();
  contorno(g, s, 8e-3);
  for (const dy of [-0.025, 0.025]) {
    g.beginPath();
    g.arc(-0.02 * s, dy * s, 0.022 * s, 0, Math.PI * 2);
    g.fill();
    contorno(g, s, 8e-3);
  }
  const gr = g.createRadialGradient(0.15 * s, -0.02 * s, 0, 0.15 * s, 0, 0.11 * s);
  gr.addColorStop(0, "#e0904a");
  gr.addColorStop(1, "#9a4a1e");
  g.fillStyle = gr;
  g.beginPath();
  g.ellipse(0.15 * s, 0, 0.1 * s, 0.07 * s, 0, 0, Math.PI * 2);
  g.fill();
  contorno(g, s, 0.01);
  if (mordida > 0) {
    g.fillStyle = "#f6e2c8";
    g.beginPath();
    g.ellipse(0.24 * s, -0.01 * s, 0.035 * s * mordida, 0.05 * s * mordida, 0, 0, Math.PI * 2);
    g.fill();
  }
  g.restore();
}
function taca(g, x, y, s, cheia = "#6a0e2a", brilho = 0) {
  g.save();
  g.translate(x, y);
  const ouro = g.createLinearGradient(-0.06 * s, 0, 0.06 * s, 0);
  ouro.addColorStop(0, "#a87a20");
  ouro.addColorStop(0.45, "#ffe07a");
  ouro.addColorStop(1, "#946616");
  g.fillStyle = ouro;
  g.beginPath();
  g.ellipse(0, 0, 0.06 * s, 0.015 * s, 0, 0, Math.PI * 2);
  g.fill();
  contorno(g, s, 8e-3);
  g.fillRect(-0.012 * s, -0.11 * s, 0.024 * s, 0.11 * s);
  g.beginPath();
  g.moveTo(-0.075 * s, -0.22 * s);
  g.quadraticCurveTo(-0.07 * s, -0.1 * s, 0, -0.1 * s);
  g.quadraticCurveTo(0.07 * s, -0.1 * s, 0.075 * s, -0.22 * s);
  g.closePath();
  g.fill();
  contorno(g, s, 0.01);
  g.fillStyle = cheia;
  g.beginPath();
  g.ellipse(0, -0.22 * s, 0.072 * s, 0.018 * s, 0, 0, Math.PI * 2);
  g.fill();
  contorno(g, s, 6e-3);
  if (brilho > 0) {
    const gl = g.createRadialGradient(0, -0.24 * s, 0, 0, -0.24 * s, 0.3 * s);
    gl.addColorStop(0, `rgba(120,255,120,${0.6 * brilho})`);
    gl.addColorStop(1, "rgba(120,255,120,0)");
    g.fillStyle = gl;
    g.fillRect(-0.3 * s, -0.54 * s, 0.6 * s, 0.6 * s);
  }
  g.restore();
}
function pao(g, x, y, s) {
  g.save();
  g.translate(x, y);
  const gr = g.createLinearGradient(0, -0.08 * s, 0, 0.02 * s);
  gr.addColorStop(0, "#e0a050");
  gr.addColorStop(1, "#9a5a22");
  g.fillStyle = gr;
  g.beginPath();
  g.ellipse(0, -0.04 * s, 0.11 * s, 0.06 * s, 0, 0, Math.PI * 2);
  g.fill();
  contorno(g, s, 0.01);
  g.strokeStyle = "#f2d8a0";
  g.lineWidth = s * 8e-3;
  for (const dx of [-0.04, 0, 0.04]) {
    g.beginPath();
    g.moveTo((dx - 0.015) * s, -0.08 * s);
    g.lineTo((dx + 0.015) * s, -0.03 * s);
    g.stroke();
  }
  g.restore();
}
function saleiro(g, x, y, s) {
  g.save();
  g.translate(x, y);
  g.fillStyle = "#b9c0c6";
  g.beginPath();
  g.moveTo(-0.04 * s, 0);
  g.lineTo(-0.03 * s, -0.08 * s);
  g.lineTo(0.03 * s, -0.08 * s);
  g.lineTo(0.04 * s, 0);
  g.closePath();
  g.fill();
  contorno(g, s, 8e-3);
  g.fillStyle = "#ffffff";
  g.beginPath();
  g.ellipse(0, -0.08 * s, 0.03 * s, 0.01 * s, 0, 0, Math.PI * 2);
  g.fill();
  contorno(g, s, 5e-3);
  g.restore();
}
function travessa(g, x, y, s, nCoxas = 3) {
  g.save();
  g.translate(x, y);
  g.fillStyle = "#c8ccd2";
  g.beginPath();
  g.ellipse(0, 0, 0.26 * s, 0.06 * s, 0, 0, Math.PI * 2);
  g.fill();
  contorno(g, s, 0.01);
  const gr = g.createRadialGradient(-0.05 * s, -0.1 * s, 0, 0, -0.06 * s, 0.18 * s);
  gr.addColorStop(0, "#e8a050");
  gr.addColorStop(1, "#8a3e16");
  g.fillStyle = gr;
  g.beginPath();
  g.ellipse(0, -0.06 * s, 0.16 * s, 0.09 * s, 0, 0, Math.PI * 2);
  g.fill();
  contorno(g, s, 0.01);
  for (let i = 0; i < nCoxas; i++) coxa(g, (-0.18 + i * 0.16) * s, -0.02 * s, s * 0.8, -0.4 + i * 0.4);
  g.restore();
}
function uvas(g, x, y, s) {
  for (let i = 0; i < 9; i++) {
    const px = x + (hashP(i) - 0.5) * 0.1 * s, py = y - (0.02 + hashP(i * 3) * 0.07) * s;
    g.fillStyle = i % 2 ? "#6a2a7a" : "#8a3a9a";
    g.beginPath();
    g.arc(px, py, 0.025 * s, 0, Math.PI * 2);
    g.fill();
    contorno(g, s, 5e-3);
  }
}
function chifre(g, x0, y0, x1, y1, s) {
  const L = Math.hypot(x1 - x0, y1 - y0), a = Math.atan2(y1 - y0, x1 - x0);
  g.save();
  g.translate(x0, y0);
  g.rotate(a);
  const gr = g.createLinearGradient(0, -0.03 * s, 0, 0.03 * s);
  gr.addColorStop(0, "#fffdf4");
  gr.addColorStop(1, "#d8cfb8");
  g.fillStyle = gr;
  g.beginPath();
  g.moveTo(0, -0.028 * s);
  g.lineTo(L, -3e-3 * s);
  g.lineTo(L, 3e-3 * s);
  g.lineTo(0, 0.028 * s);
  g.closePath();
  g.fill();
  contorno(g, s, 8e-3);
  g.strokeStyle = "rgba(120,100,70,0.6)";
  g.lineWidth = s * 5e-3;
  for (let u = 0.04; u < 0.95; u += 0.07) {
    const w2 = 0.028 * (1 - u) * s;
    g.beginPath();
    g.moveTo(u * L, -w2);
    g.lineTo(u * L + 0.04 * s, w2);
    g.stroke();
  }
  g.restore();
}
function sacoMoedas(g, x, y, s) {
  g.save();
  g.translate(x, y);
  g.fillStyle = "#a8844a";
  g.beginPath();
  g.moveTo(-0.03 * s, -0.04 * s);
  g.quadraticCurveTo(-0.14 * s, 0.02 * s, -0.09 * s, 0.13 * s);
  g.quadraticCurveTo(0, 0.17 * s, 0.09 * s, 0.13 * s);
  g.quadraticCurveTo(0.14 * s, 0.02 * s, 0.03 * s, -0.04 * s);
  g.closePath();
  g.fill();
  contorno(g, s, 0.01);
  g.fillStyle = "#6a4a22";
  g.fillRect(-0.04 * s, -0.05 * s, 0.08 * s, 0.02 * s);
  g.fillStyle = "#ffe07a";
  g.beginPath();
  g.arc(0, 0.07 * s, 0.035 * s, 0, Math.PI * 2);
  g.fill();
  contorno(g, s, 6e-3);
  g.fillStyle = "#b07a18";
  g.font = `800 ${Math.round(0.045 * s)}px Montserrat`;
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText("$", 0, 0.072 * s);
  g.restore();
}

// src/util.js
var clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
var lerp = (a, b, u) => a + (b - a) * u;
var smooth = (u) => {
  u = clamp(u);
  return u * u * (3 - 2 * u);
};
var easeIn = (u) => clamp(u) * clamp(u);
function hash(n) {
  let x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return x - Math.floor(x);
}
function tremida(t, hits) {
  let x = 0, y = 0;
  for (const [th, amp] of hits) {
    const dt = t - th;
    if (dt < 0 || dt > 0.3) continue;
    const q = Math.floor(dt * 30);
    const a = amp * Math.exp(-q / 2.4);
    x += (q % 2 ? -1 : 1) * a;
    y += (q % 3 === 1 ? 1 : -0.6) * a * 0.6;
  }
  return [x, y];
}

// src/boneco.js
var PX = 512;
var CW = 900;
var CH = 1100;
var OX = CW / 2;
var OY = CH - 40;
var TINTA2 = "#121118";
var POSE_PADRAO = () => ({
  dir: 0,
  // -1 olha para a esquerda, +1 para a direita (rosto vira de lado)
  incl: 0,
  // inclinação do tronco (rad), positivo = para a direita
  agacha: 0,
  // 0..1 dobra os joelhos
  quadril: 0,
  // deslocamento do quadril em x (px)
  respira: 0,
  bE: [-0.24, 0.14],
  bD: [0.24, -0.14],
  // braços: ângulo do ombro e do cotovelo (rad, 0 = para baixo, + = para a direita)
  pE: [0.06, 0],
  pD: [-0.06, 0],
  // pernas: ângulo do quadril e do joelho
  sentado: false,
  olhos: "ponto",
  sobr: 0.15,
  boca: "reta",
  fala: 0,
  piscar: 0,
  suor: 0,
  estrelas: 0,
  rubor: 0,
  chapeuY: 0,
  chapeuRot: 0,
  semChapeu: false,
  caneca: false,
  pedra: false,
  cab: 0,
  // giro da cabeça sobre o pescoço (atraso/acompanhamento, rad)
  gestoD: null,
  gD: 0,
  gestoE: null,
  gE: 0,
  // gestos com a mão: "boca", "queixo", "cabeca" (0..1 = quanto)
  membroCor: "#3b3742"
});
var COR_MEMBRO = "#3b3742";
function membro(g, x, y, a1, a2, l1, l2, w2) {
  const kx = x + Math.sin(a1) * l1, ky = y + Math.cos(a1) * l1;
  const ex = kx + Math.sin(a1 + a2) * l2, ey = ky + Math.cos(a1 + a2) * l2;
  const cx = 2 * kx - (x + ex) / 2, cy = 2 * ky - (y + ey) / 2;
  g.lineCap = "round";
  g.lineJoin = "round";
  g.beginPath();
  g.moveTo(x, y);
  g.quadraticCurveTo(cx, cy, ex, ey);
  g.lineWidth = w2 + 13;
  g.strokeStyle = TINTA2;
  g.stroke();
  g.lineWidth = w2;
  g.strokeStyle = COR_MEMBRO;
  g.stroke();
  return [ex, ey, a1 + a2];
}
function ik(x, y, tx, ty, l1, l2, dobra) {
  const dx = tx - x, dy = ty - y, d = Math.min(Math.hypot(dx, dy), l1 + l2 - 1);
  const base = Math.atan2(dx, dy);
  const c = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1);
  const a1 = base + dobra * Math.acos(c);
  const c2 = clamp((l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2), -1, 1);
  const a2 = -dobra * (Math.PI - Math.acos(c2));
  return [a1, a2];
}
var mixA = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u)];
function mao(g, x, y, r) {
  g.fillStyle = COR_MEMBRO;
  g.beginPath();
  g.arc(x, y, r + 1, 0, Math.PI * 2);
  g.fill();
  g.lineWidth = 8;
  g.strokeStyle = TINTA2;
  g.stroke();
}
function pe(g, x, y, lado) {
  g.fillStyle = COR_MEMBRO;
  g.beginPath();
  g.ellipse(x + lado * 12, y + 2, 25, 13, 0, 0, Math.PI * 2);
  g.fill();
  g.lineWidth = 8;
  g.strokeStyle = TINTA2;
  g.stroke();
}
function feijao(g, cx, topo, base, wTop, wBot, cor, listras, detalhes) {
  g.save();
  const p = new Path2D();
  p.moveTo(cx - wTop * 0.55, topo + 10);
  p.bezierCurveTo(cx - wTop * 0.6, topo - 18, cx + wTop * 0.6, topo - 18, cx + wTop * 0.55, topo + 10);
  p.bezierCurveTo(cx + wBot * 0.62, topo + (base - topo) * 0.45, cx + wBot * 0.62, base + 6, cx, base + 8);
  p.bezierCurveTo(cx - wBot * 0.62, base + 6, cx - wBot * 0.62, topo + (base - topo) * 0.45, cx - wTop * 0.55, topo + 10);
  g.fillStyle = cor;
  g.fill(p);
  g.clip(p);
  if (listras) {
    g.strokeStyle = listras;
    g.lineWidth = 3;
    for (let x = cx - wBot; x < cx + wBot; x += 11) {
      g.beginPath();
      g.moveTo(x, topo - 20);
      g.lineTo(x + 6, base + 20);
      g.stroke();
    }
  }
  const gr = g.createLinearGradient(cx - wBot * 0.6, 0, cx + wBot * 0.6, 0);
  gr.addColorStop(0, "rgba(255,255,255,0.10)");
  gr.addColorStop(0.6, "rgba(0,0,0,0)");
  gr.addColorStop(1, "rgba(0,0,0,0.22)");
  g.fillStyle = gr;
  g.fillRect(cx - wBot, topo - 30, wBot * 2, base - topo + 60);
  if (detalhes) detalhes(g);
  g.restore();
  g.lineWidth = 10.5;
  g.strokeStyle = TINTA2;
  g.stroke(p);
}
function cabeca(g, cx, cy, R, P, extra) {
  const gr = g.createRadialGradient(cx - R * 0.35, cy - R * 0.4, R * 0.1, cx, cy, R * 1.05);
  gr.addColorStop(0, "#fbfaf6");
  gr.addColorStop(0.7, "#f1eee6");
  gr.addColorStop(1, "#d9d4c9");
  g.fillStyle = gr;
  g.beginPath();
  g.arc(cx, cy, R, 0, Math.PI * 2);
  g.fill();
  g.lineWidth = 11;
  g.strokeStyle = TINTA2;
  g.stroke();
  const fx = cx + P.dir * R * 0.32, fy = cy + R * 0.05;
  const ex = R * 0.34 * (1 - Math.abs(P.dir) * 0.25);
  if (P.rubor) {
    g.fillStyle = `rgba(240,120,120,${0.35 * P.rubor})`;
    for (const s of [-1, 1]) {
      g.beginPath();
      g.ellipse(fx + s * ex * 1.25, fy + R * 0.28, R * 0.16, R * 0.09, 0, 0, Math.PI * 2);
      g.fill();
    }
  }
  g.fillStyle = TINTA2;
  g.strokeStyle = TINTA2;
  const pisc = P.piscar;
  for (const s of [-1, 1]) {
    const x = fx + s * ex, y = fy - R * 0.06;
    if (P.olhos === "choque") {
      g.fillStyle = "#fff";
      g.lineWidth = 9;
      g.beginPath();
      g.arc(x, y, R * 0.21, 0, Math.PI * 2);
      g.fill();
      g.stroke();
      g.fillStyle = TINTA2;
      g.beginPath();
      g.arc(x + P.dir * 3, y, R * 0.06, 0, Math.PI * 2);
      g.fill();
    } else if (P.olhos === "espiral") {
      g.lineWidth = 3.5;
      g.beginPath();
      for (let a = 0; a < 12; a += 0.3) {
        const r = a * R * 0.016;
        g.lineTo(x + Math.cos(a + s) * r, y + Math.sin(a + s) * r);
      }
      g.stroke();
    } else if (P.olhos === "feliz") {
      g.lineWidth = 5;
      g.beginPath();
      g.arc(x, y + R * 0.05, R * 0.1, Math.PI * 1.1, Math.PI * 1.9);
      g.stroke();
    } else if (pisc > 0.5 || P.olhos === "fechado" || s < 0 && P.piscadela > 0.5) {
      g.lineWidth = 6;
      g.beginPath();
      g.arc(x, y - R * 0.04, R * 0.12, Math.PI * 0.15, Math.PI * 0.85);
      g.stroke();
    } else {
      const r = R * 0.135;
      g.fillStyle = "#fff";
      g.beginPath();
      g.arc(x, y, r, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = TINTA2;
      g.beginPath();
      g.arc(x + P.dir * r * 0.35, y + r * 0.1, r * 0.5, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = "#fff";
      g.beginPath();
      g.arc(x + P.dir * r * 0.35 - r * 0.18, y - r * 0.12, r * 0.15, 0, Math.PI * 2);
      g.fill();
      if (P.olhos === "meio") {
        g.fillStyle = "#ece8de";
        g.beginPath();
        g.arc(x, y, r + 1, Math.PI, Math.PI * 2);
        g.fill();
        g.lineWidth = 7;
        g.strokeStyle = TINTA2;
        g.beginPath();
        g.moveTo(x - r * 1.15, y);
        g.lineTo(x + r * 1.15, y);
        g.stroke();
      }
      g.lineWidth = 7;
      g.strokeStyle = TINTA2;
      g.beginPath();
      g.arc(x, y, r, 0, Math.PI * 2);
      g.stroke();
    }
  }
  g.lineWidth = R * 0.12;
  g.lineCap = "round";
  for (const s of [-1, 1]) {
    const x = fx + s * ex, y = fy - R * 0.32 - (P.olhos === "choque" ? R * 0.08 : 0);
    const inc = P.sobr * 0.45 * s;
    g.beginPath();
    g.moveTo(x - R * 0.13, y - Math.tan(-inc) * R * 0.13 * -1);
    g.lineTo(x + R * 0.13, y + Math.tan(-inc) * R * 0.13 * -1);
    g.stroke();
  }
  extra && extra.rostoAntesBoca && extra.rostoAntesBoca(g, fx, fy, R, ex);
  const by = fy + R * 0.38, bx = fx + P.dir * R * 0.04;
  g.lineWidth = 5;
  g.strokeStyle = TINTA2;
  const ab = P.fala > 0 ? P.fala : 0;
  if (P.boca === "aberta" || P.boca === "grito" || ab > 0.15) {
    const h2 = R * (P.boca === "grito" ? 0.24 : 0.08 + ab * 0.12), w2 = R * (P.boca === "grito" ? 0.16 : 0.13);
    g.fillStyle = "#5a1a1a";
    g.beginPath();
    g.ellipse(bx, by + h2 * 0.2, w2, h2, 0, 0, Math.PI * 2);
    g.fill();
    g.stroke();
    g.fillStyle = "#e46a6a";
    g.beginPath();
    g.ellipse(bx, by + h2 * 0.75, w2 * 0.6, h2 * 0.3, 0, 0, Math.PI);
    g.fill();
  } else if (P.boca === "riso") {
    g.fillStyle = "#5a1a1a";
    g.beginPath();
    g.moveTo(bx - R * 0.2, by - R * 0.04);
    g.quadraticCurveTo(bx, by + R * 0.34, bx + R * 0.2, by - R * 0.04);
    g.closePath();
    g.fill();
    g.stroke();
    g.fillStyle = "#fff";
    g.fillRect(bx - R * 0.15, by - R * 0.03, R * 0.3, R * 0.06);
  } else if (P.boca === "dentes") {
    g.fillStyle = "#fff";
    g.beginPath();
    g.roundRect(bx - R * 0.17, by - R * 0.06, R * 0.34, R * 0.13, 5);
    g.fill();
    g.stroke();
    g.lineWidth = 2.5;
    for (let k = -1; k <= 1; k++) {
      g.beginPath();
      g.moveTo(bx + k * R * 0.085, by - R * 0.06);
      g.lineTo(bx + k * R * 0.085, by + R * 0.07);
      g.stroke();
    }
    g.beginPath();
    g.moveTo(bx - R * 0.17, by + R * 5e-3);
    g.lineTo(bx + R * 0.17, by + R * 5e-3);
    g.stroke();
  } else if (P.boca === "triste") {
    g.beginPath();
    g.arc(bx, by + R * 0.12, R * 0.12, Math.PI * 1.15, Math.PI * 1.85);
    g.stroke();
  } else if (P.boca === "reta") {
    g.beginPath();
    g.moveTo(bx - R * 0.1, by);
    g.lineTo(bx + R * 0.1, by);
    g.stroke();
  } else {
    g.beginPath();
    g.moveTo(bx - R * 0.12, by - R * 0.01);
    g.quadraticCurveTo(bx + R * 0.02, by + R * 0.1, bx + R * 0.14, by - R * 0.06);
    g.stroke();
  }
  extra && extra.rosto && extra.rosto(g, fx, fy, R, ex);
  if (P.suor > 0) {
    g.globalAlpha = P.suor;
    g.fillStyle = "#8fd0ff";
    g.lineWidth = 3;
    const x = cx + R * 0.78 * (P.dir >= 0 ? -1 : 1), y = cy - R * 0.45;
    g.beginPath();
    g.moveTo(x, y - R * 0.18);
    g.quadraticCurveTo(x + R * 0.13, y + R * 0.05, x, y + R * 0.08);
    g.quadraticCurveTo(x - R * 0.13, y + R * 0.05, x, y - R * 0.18);
    g.fill();
    g.stroke();
    g.globalAlpha = 1;
  }
  if (P.estrelas > 0) {
    for (let k = 0; k < 4; k++) {
      const a = P.estrelas * 5 + k * Math.PI / 2, x = cx + Math.cos(a) * R * 1.1, y = cy - R * 1.05 + Math.sin(a) * R * 0.25;
      estrela(g, x, y, R * 0.14, "#ffd93b");
    }
  }
}
function estrela(g, x, y, r, cor, pontas = 5) {
  g.beginPath();
  for (let i = 0; i < pontas * 2; i++) {
    const a = i / (pontas * 2) * Math.PI * 2 - Math.PI / 2, rr = i % 2 ? r * 0.45 : r;
    g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
  }
  g.closePath();
  g.fillStyle = cor;
  g.fill();
  g.lineWidth = 3;
  g.strokeStyle = TINTA2;
  g.stroke();
}
var CARTAO = { CW, CH, OX, OY, PX };
function desenharBoneco(g, F, P) {
  g.clearRect(0, 0, CW, CH);
  COR_MEMBRO = F.membro || P.membroCor;
  const R = 118;
  const hipY = (P.sentado ? OY - 205 : OY - 322 + P.agacha * 75) + (P.quadrilY || 0);
  const hipX = OX + P.quadril;
  for (const [s, pr] of [[-1, P.pE], [1, P.pD]]) {
    let a1, a2, l1 = 168, l2 = 162;
    if (P.sentado) {
      a1 = s * 0.95;
      a2 = -s * 0.95;
      l1 = 80;
      l2 = 160;
    } else if (P.pesAlvo) {
      const [tx, ty] = P.pesAlvo[s < 0 ? 0 : 1];
      [a1, a2] = ik(hipX + s * (P.joelho ? 5 : 22), hipY, OX + tx, OY + ty, l1, l2, P.joelho || s);
    } else {
      const ag = P.agacha * 0.9;
      a1 = pr[0] + s * ag * 0.25;
      a2 = pr[1] - s * ag * 0.4;
    }
    const [ex, ey] = membro(g, hipX + s * 34, hipY, a1, a2, l1, l2, 12);
    pe(g, ex, ey, P.dir > 0.2 ? 1 : P.dir < -0.2 ? -1 : s);
  }
  if (F.saia) F.saia(g, hipX, hipY, P);
  g.save();
  g.translate(hipX, hipY);
  g.rotate(P.incl);
  g.translate(-hipX, -hipY);
  const topo = hipY - 238 - P.respira * 5, base = hipY + 14, w2 = 128;
  const ombroY = topo + 40;
  const cy = topo - R + 22;
  const fx = hipX + P.dir * R * 0.32;
  const alvo = (gesto, s) => gesto === "boca" ? [fx + s * R * 0.16, cy + R * 0.5] : gesto === "queixo" ? [hipX + s * R * 0.42, cy + R * 0.86] : gesto === "cabeca" ? [hipX + s * R * 1, cy - R * 0.18] : gesto === "chapeu" ? [hipX + s * R * 0.62, cy - R * 0.62] : null;
  const angBraco = (b, s, gesto, k) => {
    const a = alvo(gesto, s);
    if (!a || k <= 0) return [b, 118, 108];
    const baixo = gesto === "queixo" || gesto === "boca";
    const L1 = baixo ? 78 : 118, L2 = baixo ? 168 : 108, u = smoothK(k);
    const d = baixo ? cotoveloBaixo(hipX + s * 46, ombroY, a, s, L1, L2) : -s;
    return [mixA(b, ik(hipX + s * 46, ombroY, a[0], a[1], L1, L2, d), u), lerp(118, L1, u), lerp(108, L2, u)];
  };
  const [bE, lE1, lE2] = angBraco(P.bE, -1, P.gestoE, P.gE), [bD, lD1, lD2] = angBraco(P.bD, 1, P.gestoD, P.gD);
  const braco = (b, s) => {
    const [l1, l2] = s < 0 ? [lE1, lE2] : [lD1, lD2];
    const [hx, hy] = membro(g, hipX + s * 46, ombroY, b[0], b[1], l1, l2, 11);
    return [hx, hy];
  };
  const frenteE = P.gestoE && P.gE > 0.3, atrasD = P.bracoDAtras;
  let maoE = null;
  if (!frenteE) {
    maoE = braco(bE, -1);
    mao(g, maoE[0], maoE[1], 14);
  }
  let maoD = null;
  if (atrasD) {
    maoD = braco(bD, 1);
    if (P.pedra) pedraNaMao(g, maoD);
    mao(g, maoD[0], maoD[1], 14);
  }
  feijao(g, hipX, topo, base, w2 * 0.88, w2, F.corpo, F.listras, (gg) => F.detalhes(gg, hipX, topo, base, w2));
  F.pescoco(g, hipX, topo + 4);
  g.save();
  g.translate(hipX, topo);
  g.rotate(P.cab);
  g.translate(-hipX, -topo);
  cabeca(g, hipX, cy, R, P, F);
  F.chapeu(g, hipX, cy, R, P);
  g.restore();
  if (frenteE) {
    maoE = braco(bE, -1);
    mao(g, maoE[0], maoE[1], 14);
  }
  if (!atrasD) {
    maoD = braco(bD, 1);
    if (P.pedra) pedraNaMao(g, maoD);
  }
  if (P.caneca) {
    g.fillStyle = "#b9c0c6";
    g.fillRect(maoD[0] - 20, maoD[1] - 44, 40, 46);
    g.lineWidth = 4;
    g.strokeStyle = TINTA2;
    g.strokeRect(maoD[0] - 20, maoD[1] - 44, 40, 46);
    g.fillStyle = "#4b2e1a";
    g.fillRect(maoD[0] - 17, maoD[1] - 41, 34, 8);
  }
  if (!atrasD) mao(g, maoD[0], maoD[1], 14);
  g.restore();
  const rot = (x, y) => {
    const dx = x - hipX, dy = y - hipY, c = Math.cos(P.incl), s = Math.sin(P.incl);
    return [hipX + dx * c - dy * s, hipY + dx * s + dy * c];
  };
  const m = rot(maoD[0], maoD[1]);
  const me = maoE ? rot(maoE[0], maoE[1]) : m;
  return { maoD: [(m[0] - OX) / PX, (OY - m[1]) / PX], maoE: [(me[0] - OX) / PX, (OY - me[1]) / PX] };
}
function pedraNaMao(g, m) {
  g.fillStyle = "#77706a";
  g.beginPath();
  g.ellipse(m[0], m[1] - 4, 22, 18, 0.3, 0, Math.PI * 2);
  g.fill();
  g.lineWidth = 4;
  g.strokeStyle = TINTA2;
  g.stroke();
}
function cotoveloBaixo(x, y, a, s, l1, l2) {
  const k = (d) => {
    const [a1] = ik(x, y, a[0], a[1], l1, l2, d);
    return y + Math.cos(a1) * l1;
  };
  return k(s) > k(-s) ? s : -s;
}
var smoothK = (u) => {
  u = clamp(u);
  return u * u * (3 - 2 * u);
};

// src/figurinos.js
var TINTA3 = "#121118";
var REI = {
  corpo: "#9a2230",
  listras: "rgba(255,255,255,0.05)",
  membro: "#4a2a30",
  detalhes: (g, cx, topo, base, w2) => {
    g.fillStyle = "#f4f0e6";
    g.fillRect(cx - 22, topo - 20, 44, base - topo + 40);
    g.fillStyle = TINTA3;
    for (let y = topo + 20; y < base; y += 34) {
      g.beginPath();
      g.ellipse(cx + (y / 34 % 2 ? -7 : 7), y, 4, 7, 0, 0, Math.PI * 2);
      g.fill();
    }
    g.fillStyle = "#e0b23e";
    g.fillRect(cx - w2, base - 70, w2 * 2, 18);
    g.fillStyle = "#b8322b";
    g.beginPath();
    g.arc(cx, base - 61, 10, 0, Math.PI * 2);
    g.fill();
  },
  pescoco: (g, cx, y) => {
    g.fillStyle = "#f4f0e6";
    g.beginPath();
    g.ellipse(cx, y + 10, 86, 30, 0, 0, Math.PI * 2);
    g.fill();
    g.lineWidth = 8;
    g.strokeStyle = TINTA3;
    g.stroke();
    g.fillStyle = TINTA3;
    for (const dx of [-50, -18, 18, 50]) {
      g.beginPath();
      g.ellipse(cx + dx, y + 14, 4, 7, 0, 0, Math.PI * 2);
      g.fill();
    }
  },
  rosto: (g, fx, fy, R) => {
    g.fillStyle = "#5a3a22";
    g.strokeStyle = TINTA3;
    g.lineWidth = 6;
    g.beginPath();
    g.moveTo(fx - R * 0.52, fy + R * 0.32);
    g.quadraticCurveTo(fx - R * 0.5, fy + R * 0.95, fx, fy + R * 1.02);
    g.quadraticCurveTo(fx + R * 0.5, fy + R * 0.95, fx + R * 0.52, fy + R * 0.32);
    g.quadraticCurveTo(fx + R * 0.3, fy + R * 0.62, fx, fy + R * 0.62);
    g.quadraticCurveTo(fx - R * 0.3, fy + R * 0.62, fx - R * 0.52, fy + R * 0.32);
    g.closePath();
    g.fill();
    g.stroke();
    g.beginPath();
    g.ellipse(fx - R * 0.13, fy + R * 0.26, R * 0.16, R * 0.06, -0.25, 0, Math.PI * 2);
    g.ellipse(fx + R * 0.13, fy + R * 0.26, R * 0.16, R * 0.06, 0.25, 0, Math.PI * 2);
    g.fill();
  },
  chapeu: (g, cx, cy, R, P) => {
    g.save();
    g.translate(cx, cy - R * 0.78 + P.chapeuY);
    g.rotate(P.chapeuRot);
    const w2 = R * 0.72, h2 = R * 0.55;
    const gr = g.createLinearGradient(-w2, 0, w2, 0);
    gr.addColorStop(0, "#c8901e");
    gr.addColorStop(0.45, "#ffe07a");
    gr.addColorStop(1, "#b07a18");
    g.fillStyle = gr;
    g.beginPath();
    g.moveTo(-w2, R * 0.12);
    for (let k = 0; k <= 4; k++) {
      const x = -w2 + k / 4 * 2 * w2;
      g.lineTo(x, -h2 + (k % 2 ? h2 * 0.35 : 0));
      if (k < 4) g.lineTo(x + w2 / 4, -h2 * 0.25);
    }
    g.lineTo(w2, R * 0.12);
    g.closePath();
    g.fill();
    g.lineWidth = 8;
    g.strokeStyle = TINTA3;
    g.stroke();
    for (let k = 0; k <= 4; k += 2) {
      const x = -w2 + k / 4 * 2 * w2;
      g.fillStyle = "#ffe07a";
      g.beginPath();
      g.arc(x, -h2, R * 0.08, 0, Math.PI * 2);
      g.fill();
      g.lineWidth = 4;
      g.stroke();
    }
    for (const [x, c] of [[-w2 * 0.5, "#c0283a"], [0, "#2a6fd0"], [w2 * 0.5, "#2a9a4a"]]) {
      g.fillStyle = c;
      g.beginPath();
      g.arc(x, -R * 0.02, R * 0.08, 0, Math.PI * 2);
      g.fill();
      g.lineWidth = 3.5;
      g.stroke();
    }
    g.restore();
  },
  saia: (g, cx, hipY) => {
    const gr = g.createLinearGradient(cx - 150, 0, cx + 150, 0);
    gr.addColorStop(0, "#b02a3a");
    gr.addColorStop(1, "#6e1620");
    g.fillStyle = gr;
    g.beginPath();
    g.moveTo(cx - 64, hipY - 40);
    g.quadraticCurveTo(cx - 120, hipY + 140, cx - 140, hipY + 318);
    g.lineTo(cx + 140, hipY + 318);
    g.quadraticCurveTo(cx + 120, hipY + 140, cx + 64, hipY - 40);
    g.closePath();
    g.fill();
    g.lineWidth = 10.5;
    g.strokeStyle = TINTA3;
    g.stroke();
    g.fillStyle = "#f4f0e6";
    g.fillRect(cx - 140, hipY + 290, 280, 28);
    g.strokeRect(cx - 140, hipY + 290, 280, 28);
  }
};
var PROVADOR = {
  corpo: "#8a6440",
  listras: "rgba(60,35,15,0.16)",
  membro: "#3f3a33",
  detalhes: (g, cx, topo, base, w2) => {
    g.fillStyle = "#c9b48a";
    g.fillRect(cx - w2, base - 62, w2 * 2, 14);
    g.fillStyle = "#6a4a2a";
    g.beginPath();
    g.moveTo(cx - 34, topo - 10);
    g.lineTo(cx, topo + 50);
    g.lineTo(cx + 34, topo - 10);
    g.closePath();
    g.fill();
    g.strokeStyle = "#c9b48a";
    g.lineWidth = 4;
    g.beginPath();
    g.moveTo(cx - 14, topo + 14);
    g.lineTo(cx + 14, topo + 28);
    g.moveTo(cx + 14, topo + 14);
    g.lineTo(cx - 14, topo + 28);
    g.stroke();
  },
  pescoco: () => {
  },
  rosto: null,
  chapeu: (g, cx, cy, R, P) => {
    if (P.semChapeu) return;
    g.save();
    g.translate(cx, cy - R * 0.55 + P.chapeuY);
    g.rotate(P.chapeuRot);
    g.fillStyle = "#4f6b3a";
    g.beginPath();
    g.moveTo(-R * 1.02, R * 0.12);
    g.quadraticCurveTo(-R * 0.9, -R * 0.8, R * 0.1, -R * 0.7);
    g.quadraticCurveTo(R * 0.9, -R * 0.62, R * 1.35, -R * 0.05);
    g.quadraticCurveTo(R * 1.2, R * 0.1, R * 1, R * 0.02);
    g.quadraticCurveTo(R * 0.6, R * 0.06, R * 1.02, R * 0.12);
    g.quadraticCurveTo(0, R * 0.32, -R * 1.02, R * 0.12);
    g.closePath();
    g.fill();
    g.lineWidth = 9.5;
    g.strokeStyle = TINTA3;
    g.stroke();
    g.fillStyle = "#6f8a4a";
    g.fillRect(-R * 1, -R * 0.02, R * 2, R * 0.16);
    g.lineWidth = 5;
    g.strokeRect(-R * 1, -R * 0.02, R * 2, R * 0.16);
    g.restore();
  }
};

// som/palavras.json
var palavras_default = [
  {
    w: "Na",
    s: 0,
    e: 0.3
  },
  {
    w: "Idade",
    s: 0.3,
    e: 0.56
  },
  {
    w: "M\xE9dia,",
    s: 0.56,
    e: 0.86
  },
  {
    w: "existia",
    s: 1.14,
    e: 1.38
  },
  {
    w: "um",
    s: 1.38,
    e: 1.48
  },
  {
    w: "emprego",
    s: 1.48,
    e: 1.8
  },
  {
    w: "que",
    s: 1.8,
    e: 1.94
  },
  {
    w: "quase",
    s: 1.94,
    e: 2.22
  },
  {
    w: "ningu\xE9m",
    s: 2.22,
    e: 2.42
  },
  {
    w: "queria:",
    s: 2.42,
    e: 2.82
  },
  {
    w: "provador",
    s: 3.08,
    e: 3.38
  },
  {
    w: "de",
    s: 3.38,
    e: 3.54
  },
  {
    w: "veneno.",
    s: 3.54,
    e: 3.9
  },
  {
    w: "Antes",
    s: 4.42,
    e: 4.74
  },
  {
    w: "do",
    s: 4.74,
    e: 4.94
  },
  {
    w: "rei",
    s: 4.94,
    e: 5.14
  },
  {
    w: "comer",
    s: 5.14,
    e: 5.3
  },
  {
    w: "qualquer",
    s: 5.3,
    e: 5.58
  },
  {
    w: "coisa,",
    s: 5.58,
    e: 6.08
  },
  {
    w: "esse",
    s: 6.08,
    e: 6.38
  },
  {
    w: "homem",
    s: 6.38,
    e: 6.48
  },
  {
    w: "dava",
    s: 6.48,
    e: 6.84
  },
  {
    w: "a",
    s: 6.84,
    e: 6.92
  },
  {
    w: "primeira",
    s: 6.92,
    e: 7.16
  },
  {
    w: "mordida.",
    s: 7.16,
    e: 7.66
  },
  {
    w: "Se",
    s: 8.24,
    e: 8.5
  },
  {
    w: "nada",
    s: 8.5,
    e: 8.68
  },
  {
    w: "acontecesse,",
    s: 8.68,
    e: 9.3
  },
  {
    w: "o",
    s: 9.48,
    e: 9.58
  },
  {
    w: "rei",
    s: 9.58,
    e: 9.78
  },
  {
    w: "comia",
    s: 9.78,
    e: 9.98
  },
  {
    w: "tranquilo.",
    s: 9.98,
    e: 10.46
  },
  {
    w: "Se",
    s: 11.1,
    e: 11.34
  },
  {
    w: "ele",
    s: 11.34,
    e: 11.44
  },
  {
    w: "passasse",
    s: 11.44,
    e: 11.92
  },
  {
    w: "mal,",
    s: 11.92,
    e: 12.16
  },
  {
    w: "o",
    s: 12.38,
    e: 12.38
  },
  {
    w: "rei",
    s: 12.38,
    e: 12.58
  },
  {
    w: "tinha",
    s: 12.58,
    e: 12.66
  },
  {
    w: "acabado",
    s: 12.66,
    e: 13.1
  },
  {
    w: "de",
    s: 13.1,
    e: 13.26
  },
  {
    w: "escapar",
    s: 13.26,
    e: 13.6
  },
  {
    w: "da",
    s: 13.6,
    e: 13.7
  },
  {
    w: "morte.",
    s: 13.7,
    e: 14.04
  },
  {
    w: "E",
    s: 14.58,
    e: 14.78
  },
  {
    w: "n\xE3o",
    s: 14.78,
    e: 14.88
  },
  {
    w: "era",
    s: 14.88,
    e: 15
  },
  {
    w: "s\xF3",
    s: 15,
    e: 15.18
  },
  {
    w: "a",
    s: 15.18,
    e: 15.26
  },
  {
    w: "comida:",
    s: 15.26,
    e: 15.52
  },
  {
    w: "ele",
    s: 15.86,
    e: 15.96
  },
  {
    w: "provava",
    s: 15.96,
    e: 16.26
  },
  {
    w: "o",
    s: 16.26,
    e: 16.4
  },
  {
    w: "vinho,",
    s: 16.4,
    e: 16.62
  },
  {
    w: "o",
    s: 16.84,
    e: 16.94
  },
  {
    w: "p\xE3o,",
    s: 16.94,
    e: 17.1
  },
  {
    w: "at\xE9",
    s: 17.32,
    e: 17.52
  },
  {
    w: "o",
    s: 17.52,
    e: 17.64
  },
  {
    w: "sal.",
    s: 17.64,
    e: 17.82
  },
  {
    w: "Alguns",
    s: 18.38,
    e: 18.8
  },
  {
    w: "reis",
    s: 18.8,
    e: 18.98
  },
  {
    w: "ainda",
    s: 18.98,
    e: 19.12
  },
  {
    w: "mergulhavam",
    s: 19.12,
    e: 19.64
  },
  {
    w: "um",
    s: 19.64,
    e: 19.86
  },
  {
    w: "chifre",
    s: 19.86,
    e: 20.08
  },
  {
    w: "de",
    s: 20.08,
    e: 20.22
  },
  {
    w: "unic\xF3rnio",
    s: 20.22,
    e: 20.64
  },
  {
    w: "no",
    s: 20.64,
    e: 20.78
  },
  {
    w: "copo,",
    s: 20.78,
    e: 21.18
  },
  {
    w: "achando",
    s: 21.18,
    e: 21.52
  },
  {
    w: "que",
    s: 21.52,
    e: 21.68
  },
  {
    w: "ele",
    s: 21.68,
    e: 21.76
  },
  {
    w: "denunciava",
    s: 21.76,
    e: 22.28
  },
  {
    w: "o",
    s: 22.28,
    e: 22.42
  },
  {
    w: "veneno.",
    s: 22.42,
    e: 22.86
  },
  {
    w: "Era",
    s: 23.4,
    e: 23.56
  },
  {
    w: "s\xF3",
    s: 23.56,
    e: 23.72
  },
  {
    w: "dente",
    s: 23.72,
    e: 23.88
  },
  {
    w: "de",
    s: 23.88,
    e: 24.04
  },
  {
    w: "narval.",
    s: 24.04,
    e: 24.26
  },
  {
    w: "O",
    s: 25.02,
    e: 25.14
  },
  {
    w: "sal\xE1rio",
    s: 25.14,
    e: 25.44
  },
  {
    w: "era",
    s: 25.44,
    e: 25.62
  },
  {
    w: "bom.",
    s: 25.62,
    e: 25.82
  },
  {
    w: "O",
    s: 26.46,
    e: 26.58
  },
  {
    w: "dif\xEDcil",
    s: 26.58,
    e: 26.72
  },
  {
    w: "era",
    s: 26.72,
    e: 27.02
  },
  {
    w: "viver",
    s: 27.02,
    e: 27.24
  },
  {
    w: "pra",
    s: 27.24,
    e: 27.42
  },
  {
    w: "receber.",
    s: 27.42,
    e: 27.72
  }
];

// src/cena.js
var DURACAO = 29.5;
var T = {};
palavras_default.forEach((p, i) => {
  const k = p.w.toLowerCase().replace(/[^\wáéíóúâêôãõç]/g, "");
  T[k + "#" + Object.keys(T).filter((x) => x.startsWith(k + "#")).length] = p.s;
});
var w = (k, n = 0) => T[k + "#" + n];
var LEG = [];
for (let i = 0; i < palavras_default.length; i++) {
  const a = palavras_default[i], b = palavras_default[i + 1], limpa = (s) => s.replace(/[:,]/g, "");
  if (b && (a.w.replace(/\W/g, "").length <= 3 || b.w.replace(/\W/g, "").length <= 2) && !/[.:,]$/.test(a.w)) {
    LEG.push([limpa(a.w + " " + b.w), a.s]);
    i++;
  } else LEG.push([limpa(a.w), a.s]);
}
var t_provador = w("provador");
var t_esse = w("esse");
var t_mordida = w("mordida");
var t_comia = w("comia");
var t_se2 = w("se", 1);
var t_mal = w("mal");
var t_orei2 = w("rei", 2);
var t_vinho = w("vinho");
var t_pao = w("p\xE3o");
var t_sal = w("sal");
var t_alguns = w("alguns");
var t_mergulhavam = w("mergulhavam");
var t_copo = w("copo");
var t_denunciava = w("denunciava");
var t_veneno2 = w("veneno", 1);
var t_era = w("era", 1);
var t_narval = w("narval");
var t_salario = w("sal\xE1rio");
var t_bom = w("bom");
var t_dificil = w("dif\xEDcil");
var t_viver = w("viver");
var CORTE_B = 14.45;
var CORTE_MAR = t_era - 0.12;
var CORTE_C = t_salario - 0.14;
var REI_P = [0.4, 0, 10];
var PROV_P = [-1.95, 0, 8.7];
var MESA = { x0: -1.7, x1: 2.9, z0: 9, z1: 9.6, y: 0.72 };
var TRAVESSA = [-1.3, MESA.y, 9.2];
var PAO = [-0.05, MESA.y, 9.3];
var SAL = [-0.55, MESA.y, 9.12];
var TACA_REI = [1, MESA.y, 9.42];
var UVAS = [1.9, MESA.y, 9.3];
var TACA_PROV = [-1.05, MESA.y, 9.08];
async function criarCena(canvas, raiz) {
  const g = canvas.getContext("2d");
  const cam = new Camera();
  const P = [];
  const PAR = { x: 0, y: 0, z: 14, larguraM: 22, alturaM: 11 };
  P.push(new Plano({ ...PAR, ppm: 60, pintar: parede() }));
  for (const x of [-7.2, 7.6]) P.push(new Plano({ x, y: 0, z: 12.6, larguraM: 1.5, alturaM: 7, ppm: 70, pintar: coluna() }));
  P.push(new Plano({ x: REI_P[0], y: 0, z: 10.7, larguraM: 1.5, alturaM: 2.4, ppm: 120, pintar: trono() }));
  const frente = new Plano({ x: (MESA.x0 + MESA.x1) / 2, y: 0, z: MESA.z0, larguraM: MESA.x1 - MESA.x0, alturaM: MESA.y, ppm: 180, pintar: mesaFrente() });
  const colunaFrente = new Plano({ x: -4.6, y: 0, z: 4.2, larguraM: 1.3, alturaM: 7, ppm: 60, pintar: coluna() });
  const tochas = TOCHAS(PAR.larguraM);
  const texChao = texturaLajotas();
  const bon = { c: document.createElement("canvas") };
  bon.c.width = CARTAO.CW;
  bon.c.height = CARTAO.CH;
  bon.g = bon.c.getContext("2d");
  const tint = document.createElement("canvas");
  tint.width = CARTAO.CW;
  tint.height = CARTAO.CH;
  const tg = tint.getContext("2d");
  function boneco(F, Pz, pos, luz, rot = 0) {
    const r = desenharBoneco(bon.g, F, Pz);
    tg.clearRect(0, 0, tint.width, tint.height);
    tg.globalCompositeOperation = "source-over";
    tg.drawImage(bon.c, 0, 0);
    tg.globalCompositeOperation = "multiply";
    tg.fillStyle = luz;
    tg.fillRect(0, 0, tint.width, tint.height);
    tg.globalCompositeOperation = "destination-in";
    tg.drawImage(bon.c, 0, 0);
    tg.globalCompositeOperation = "source-over";
    const pr = cam.proj(pos[0], pos[1], pos[2]);
    if (!pr) return r;
    const s = pr.s / CARTAO.PX;
    g.save();
    g.fillStyle = "rgba(20,12,24,0.42)";
    g.filter = "blur(6px)";
    g.beginPath();
    g.ellipse(pr.x + (rot ? -0.6 * pr.s : 0.15 * pr.s), pr.y, (0.42 + Math.abs(rot) * 0.5) * pr.s, 0.08 * pr.s, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
    g.save();
    g.translate(pr.x, pr.y);
    g.rotate(rot);
    g.drawImage(tint, -CARTAO.OX * s, -CARTAO.OY * s, CARTAO.CW * s, CARTAO.CH * s);
    g.restore();
    return { ...r, s, pr };
  }
  const maoTela = (r, k) => ({ x: r.pr.x + r[k][0] * r.pr.s, y: r.pr.y - r[k][1] * r.pr.s, s: r.pr.s });
  const proj = (p) => cam.proj(p[0], p[1], p[2]);
  const camA = chaves({ x: 0.3, y: 2.3, z: -1.5, fov: 40, alvoY: 1.7 }, [
    { t: 0.05, d: 2.4, x: 0.1, y: 2.1, z: 0.8, fov: 39, alvoY: 1.6 },
    { t: t_provador - 0.06, d: 0.5, x: -1.85, y: 1.4, z: 6, fov: 30, alvoY: 1.2 },
    { t: w("antes") - 0.05, d: 0.55, x: -0.55, y: 1.55, z: 4.4, fov: 34, alvoY: 1.15 },
    { t: t_esse - 0.05, d: 0.5, x: -1.45, y: 1.35, z: 6.1, fov: 31, alvoY: 1.1 },
    { t: t_mordida - 0.1, d: 0.45, x: -1.7, y: 1.35, z: 6.9, fov: 27, alvoY: 1.22 },
    { t: w("se") - 0.05, d: 0.55, x: -0.6, y: 1.55, z: 4.6, fov: 34, alvoY: 1.15 },
    { t: t_comia - 0.08, d: 0.5, x: 0.4, y: 1.4, z: 7.3, fov: 29, alvoY: 1.25 },
    { t: t_se2 - 0.05, d: 0.5, x: -1.6, y: 1.35, z: 6.5, fov: 31, alvoY: 1.12 },
    { t: t_mal - 0.05, d: 0.45, x: -1.2, y: 1.6, z: 4, fov: 38, alvoY: 0.85 },
    { t: t_orei2 - 0.04, d: 0.45, x: 0.4, y: 1.4, z: 7.2, fov: 29, alvoY: 1.25 },
    { t: w("morte") - 0.05, d: 0.6, x: 0.45, y: 1.4, z: 7.7, fov: 27, alvoY: 1.27 }
  ]);
  const camB = chaves({ x: -1.6, y: 1.4, z: 5.6, fov: 33, alvoY: 1.18 }, [
    { t: CORTE_B, d: 1, x: -1.7, y: 1.38, z: 6, fov: 31 },
    { t: w("comida") - 0.05, d: 0.5, x: -1.75, y: 1.38, z: 6.6, fov: 29, alvoY: 1.2 },
    { t: t_vinho - 0.12, d: 0.4, x: -1.55, y: 1.38, z: 7, fov: 27, alvoY: 1.27 },
    { t: t_pao - 0.1, d: 0.4, x: -1.8, y: 1.38, z: 7.1, fov: 27, alvoY: 1.27 },
    { t: t_sal - 0.1, d: 0.4, x: -1.62, y: 1.38, z: 7.35, fov: 25, alvoY: 1.3 },
    { t: t_alguns - 0.08, d: 0.55, x: 0.65, y: 1.45, z: 6.4, fov: 32, alvoY: 1.1 },
    { t: w("chifre") - 0.08, d: 0.5, x: 0.8, y: 1.25, z: 7.4, fov: 28, alvoY: 1 },
    { t: w("achando") - 0.06, d: 0.5, x: 0.55, y: 1.38, z: 7.1, fov: 30, alvoY: 1.15 },
    { t: t_veneno2 - 0.08, d: 0.45, x: 0.95, y: 1.15, z: 7.95, fov: 25, alvoY: 0.95 }
  ]);
  const camC = chaves({ x: -0.7, y: 1.7, z: 3.4, fov: 37, alvoY: 1.15 }, [
    { t: CORTE_C, d: 0.9, x: -0.65, y: 1.65, z: 3.8, fov: 37 },
    { t: t_bom - 0.06, d: 0.45, x: -1.6, y: 1.38, z: 6.3, fov: 30, alvoY: 1.18 },
    { t: t_dificil - 0.08, d: 0.5, x: -1.25, y: 1.45, z: 5.6, fov: 32, alvoY: 1.05 },
    { t: t_viver - 0.08, d: 0.45, x: -1.88, y: 1.38, z: 7.05, fov: 25, alvoY: 1.27 },
    { t: t_viver + 1.2, d: 2.5, x: -1.9, y: 1.38, z: 7.35, fov: 24, alvoY: 1.28, lin: true }
  ]);
  const IMPACTOS = [[t_mal + 0.42, 16], [t_copo + 0.1, 5], [t_veneno2, 7], [CORTE_C + 0.55, 6]];
  const leg = document.createElement("div");
  leg.id = "legenda";
  raiz.appendChild(leg);
  const piscar = (t, s) => (t + s * 0.7) % (2.6 + hash(s) * 1.2) < 0.1 ? 1 : 0;
  const sobe = (t, t0, d = 0.25) => smooth((t - t0) / d);
  const janela = (t, a, b, d = 0.22) => Math.min(sobe(t, a, d), 1 - sobe(t, b - d, d));
  function salao(t, bloco) {
    desenharChao(g, cam, texChao, "rgba(40,30,45,0.0)", 14.2, 1.6);
    const tp = [[-0.45, 2], [1.25, 2], [1.25, 10.6], [-0.45, 10.6]].map(([x, z]) => cam.proj(x, 4e-3, z));
    if (tp.every(Boolean)) {
      g.fillStyle = "#7e1a26";
      g.beginPath();
      tp.forEach((v, i) => i ? g.lineTo(v.x, v.y) : g.moveTo(v.x, v.y));
      g.closePath();
      g.fill();
      g.strokeStyle = "#d9a83a";
      g.lineWidth = 4;
      g.stroke();
    }
    const foco = bloco === "B" && t > t_alguns - 0.1 || bloco === "A" && t > t_comia - 0.1 && t < t_se2 || bloco === "A" && t > t_orei2 ? REI_P[2] - cam.z : PROV_P[2] - cam.z;
    for (const p of P) {
      desenharPlano(g, cam, p, foco, 0.09);
      if (p === P[0]) chamas(t);
    }
    const K = POSE_PADRAO();
    K.dir = -0.25;
    K.olhos = "ponto";
    K.sobr = 0.25;
    K.boca = "reta";
    K.piscar = piscar(t, 3);
    K.respira = 0.5 + 0.5 * Math.sin(t * 1.8);
    K.bD = [0.35, -0.3];
    K.bE = [-0.35, 0.3];
    K.cab = Math.sin(t * 0.9) * 0.02;
    let reiCoxa = 0, reiChifre = false;
    if (bloco === "A") {
      if (t > w("antes") && t < t_esse + 0.3) {
        const u = janela(t, w("antes"), t_esse + 0.3, 0.3);
        K.bD = [lerp(0.35, 1.25, u), lerp(-0.3, 0.25, u)];
        K.dir = 0.1;
      }
      if (t > t_esse - 0.1 && t < t_comia) {
        K.dir = -0.5;
        K.sobr = 0.45;
      }
      if (t > t_comia - 0.3 && t < t_se2) {
        reiCoxa = 1;
        K.gestoD = "boca";
        K.gD = janela(t, t_comia - 0.3, t_se2 - 0.05, 0.25) * (0.75 + 0.25 * Math.sin((t - t_comia) * 9));
        K.olhos = "feliz";
        K.boca = "sorriso";
        K.dir = 0.05;
        K.fala = t > t_comia ? 0.3 + 0.3 * Math.sin(t * 16) : 0;
      }
      if (t > t_orei2 - 0.05) {
        const u = sobe(t, t_orei2 - 0.05, 0.12);
        K.olhos = "choque";
        K.sobr = -0.5;
        K.boca = "aberta";
        K.gestoE = "boca";
        K.gE = u;
        K.dir = -0.55;
        K.incl = 0.12 * u;
        K.cab = -0.06 * u;
      }
    }
    if (bloco === "B") {
      K.dir = -0.45;
      K.sobr = 0.4;
      if (t > t_alguns - 0.1) {
        reiChifre = true;
        K.dir = 0.35;
        K.sobr = 0.5;
        K.bD = [1.75, 0.55];
        K.bE = [-0.3, 0.2];
      }
      if (t > t_denunciava) {
        K.olhos = "meio";
        K.sobr = 0.7;
      }
    }
    if (bloco === "C") {
      K.dir = -0.5;
      K.sobr = 0.1;
      K.boca = "sorriso";
      const u = janela(t, CORTE_C, CORTE_C + 0.8, 0.22);
      K.bE = [lerp(-0.35, -2.2, u), lerp(0.3, -0.2, u)];
      if (t > t_dificil) {
        K.sobr = 0.55;
        K.boca = "reta";
        K.olhos = "meio";
      }
    }
    const rK = boneco(REI, K, REI_P, "#fff0dc");
    if (reiCoxa) {
      const m = maoTela(rK, "maoD");
      coxa(g, m.x, m.y, m.s, -2.3);
    }
    if (reiChifre) {
      const m = maoTela(rK, "maoD"), cp = proj([TACA_REI[0], TACA_REI[1] + 0.2, TACA_REI[2]]);
      const cima = { x: m.x + 0.06 * m.s, y: m.y - 0.55 * m.s };
      const u = smooth((t - t_mergulhavam) / 0.9), dip = sobe(t, t_copo - 0.15, 0.3) * 0.08 * cp.s;
      const ponta = { x: lerp(cima.x, cp.x, u), y: lerp(cima.y, cp.y + dip, u) };
      chifre(g, m.x, m.y + 0.03 * m.s, ponta.x, ponta.y, m.s);
      if (t > t_denunciava - 0.2) for (let k = 0; k < 6; k++) {
        const a2 = t * 3 + k, r = (0.08 + 0.05 * Math.sin(t * 5 + k)) * cp.s;
        estrelinha(cp.x + Math.cos(a2) * r, cp.y - 0.05 * cp.s + Math.sin(a2) * r * 0.5, 0.018 * cp.s * (0.6 + 0.4 * Math.sin(t * 9 + k)));
      }
    }
    const q = [[MESA.x0, MESA.z0], [MESA.x1, MESA.z0], [MESA.x1, MESA.z1], [MESA.x0, MESA.z1]].map(([x, z]) => cam.proj(x, MESA.y, z));
    if (q.every(Boolean)) {
      const gp = g.createLinearGradient(0, q[2].y, 0, q[0].y);
      gp.addColorStop(0, "#d8cebe");
      gp.addColorStop(1, "#f4ecdf");
      g.fillStyle = gp;
      g.beginPath();
      q.forEach((v, i) => i ? g.lineTo(v.x, v.y) : g.moveTo(v.x, v.y));
      g.closePath();
      g.fill();
    }
    const it = (p) => proj(p);
    let a;
    const pegou = bloco === "A" && t > t_esse + 0.42 && t < t_mal;
    if (a = it(TRAVESSA)) travessa(g, a.x, a.y, a.s, bloco === "A" && t > t_esse + 0.42 ? 2 : bloco === "C" ? 2 : 3);
    if ((a = it(PAO)) && !(bloco === "B" && t > t_pao - 0.3 && t < t_alguns)) pao(g, a.x, a.y, a.s);
    if ((a = it(SAL)) && !(bloco === "B" && t > t_sal - 0.3 && t < t_alguns)) saleiro(g, a.x, a.y, a.s);
    if (a = it(UVAS)) uvas(g, a.x, a.y, a.s);
    const verde = bloco === "B" ? sobe(t, t_veneno2 - 0.1, 0.35) : 0;
    if (a = it(TACA_REI)) taca(g, a.x, a.y, a.s, verde > 0.5 ? "#4ab83a" : "#6a0e2a", verde);
    if (verde > 0) {
      a = it(TACA_REI);
      for (let k = 0; k < 7; k++) {
        const ph = (t * 0.9 + hash(k)) % 1, bx = a.x + (hash(k * 3) - 0.5) * 0.1 * a.s, by = a.y - (0.23 + ph * 0.25) * a.s;
        g.globalAlpha = verde * (1 - ph);
        g.fillStyle = "#8af07a";
        g.beginPath();
        g.arc(bx, by, 0.012 * a.s, 0, Math.PI * 2);
        g.fill();
        g.strokeStyle = "#121118";
        g.lineWidth = 2;
        g.stroke();
        g.globalAlpha = 1;
      }
    }
    if ((a = it(TACA_PROV)) && !(bloco === "B" && t > t_vinho - 0.35 && t < t_alguns)) taca(g, a.x, a.y, a.s * 0.85, "#6a0e2a");
    desenharPlano(g, cam, frente, foco, 0.09);
    const V = POSE_PADRAO();
    V.dir = 0.45;
    V.olhos = "ponto";
    V.sobr = -0.25;
    V.boca = "reta";
    V.piscar = piscar(t, 8);
    V.respira = 0.5 + 0.5 * Math.sin(t * 2.4);
    V.bD = [0.3, -0.2];
    V.bE = [-0.25, 0.2];
    V.cab = Math.sin(t * 1.3) * 0.02;
    let rot = 0, naMao = null, mordida = 0;
    if (bloco === "A") {
      if (t < t_provador + 0.2) {
        V.dir = 0.2;
      }
      if (t > t_provador - 0.05 && t < w("antes")) {
        V.dir = 0;
        V.sobr = -0.55;
        V.suor = sobe(t, t_provador + 0.1, 0.3);
        V.olhos = "ponto";
        V.gestoE = "queixo";
        V.gE = janela(t, t_provador + 0.2, w("antes"), 0.25) * 0.6;
      }
      if (t > t_esse - 0.05 && t < t_mal) {
        const reach = janela(t, t_esse - 0.05, t_esse + 0.62, 0.3);
        V.bD = [lerp(0.3, 1.5, reach), lerp(-0.2, 0.1, reach)];
        if (t > t_esse + 0.42) {
          naMao = "coxa";
          V.gestoD = "boca";
          V.gD = sobe(t, t_esse + 0.55, 0.4) * (t > t_mordida + 0.2 ? 0.75 + 0.25 * Math.sin((t - t_mordida) * 11) : 1);
        }
        mordida = sobe(t, t_mordida, 0.08);
        if (t > t_mordida) {
          V.fala = 0.25 + 0.25 * Math.sin(t * 15);
          V.olhos = "meio";
          V.sobr = 0.1;
        }
        if (t > w("tranquilo") - 0.2) {
          V.olhos = "ponto";
          V.sobr = 0;
          V.boca = "sorriso";
          V.fala = 0;
        }
      }
      if (t > t_se2 - 0.05) {
        naMao = t < t_se2 + 0.3 ? "coxa" : null;
        mordida = 1;
        const u = sobe(t, t_se2 + 0.25, 0.25);
        V.gestoD = "queixo";
        V.gD = u;
        V.gestoE = "queixo";
        V.gE = u;
        V.olhos = t > t_se2 + 0.3 ? "espiral" : "choque";
        V.sobr = -0.6;
        V.boca = "aberta";
        V.suor = 1;
        V.dir = 0.1;
        V.quadril = Math.sin(t * 40) * 4 * u;
        if (t > t_mal) {
          const f = clamp((t - t_mal) / 0.42);
          rot = -1.52 * easeIn(f) + (f >= 1 ? Math.sin((t - t_mal - 0.42) * 20) * 0.05 * Math.exp(-(t - t_mal - 0.42) * 6) : 0);
          V.boca = "grito";
        }
      }
    }
    if (bloco === "B") {
      V.dir = 0.15;
      V.sobr = -0.2;
      if (t < t_vinho - 0.35) {
        V.bE = [lerp(-0.25, -1.1, janela(t, CORTE_B + 0.1, t_vinho - 0.3, 0.2)), 0.5];
        V.olhos = t > w("comida") ? "meio" : "ponto";
        V.boca = "reta";
        V.dir = 0.05;
      }
      const itens = [["taca", t_vinho - 0.35, t_pao - 0.28], ["pao", t_pao - 0.28, t_sal - 0.3], ["sal", t_sal - 0.3, t_alguns - 0.1]];
      for (const [nome, a0, a1] of itens) if (t > a0 && t < a1) {
        naMao = nome;
        V.gestoD = "boca";
        V.gD = janela(t, a0, a1, 0.2) * (t > a0 + 0.3 ? 0.85 + 0.15 * Math.sin((t - a0) * 14) : 1);
        V.olhos = "meio";
        V.fala = t > a0 + 0.25 ? 0.2 + 0.2 * Math.sin(t * 15) : 0;
      }
      if (t > t_alguns - 0.1) {
        V.dir = 0.6;
        V.sobr = -0.4;
        V.suor = 0.8;
      }
    }
    if (bloco === "C") {
      V.dir = 0.5;
      V.sobr = 0;
      const pega = t > CORTE_C + 0.62;
      if (pega) {
        naMao = "saco";
        V.bD = [lerp(1.4, 0.9, sobe(t, CORTE_C + 0.7, 0.4)), -0.6];
      } else V.bD = [lerp(0.3, 1.4, sobe(t, CORTE_C + 0.25, 0.2)), 0];
      if (t > t_bom - 0.1) {
        V.olhos = "feliz";
        V.boca = "riso";
        V.dir = 0.1;
        V.sobr = -0.1;
      }
      if (t > t_dificil - 0.05) {
        V.olhos = "ponto";
        V.boca = "triste";
        V.sobr = -0.6;
        V.dir = 0.55;
        V.suor = sobe(t, t_dificil, 0.3);
      }
      if (t > t_viver - 0.05) {
        V.olhos = "choque";
        V.dir = 0;
        V.boca = "reta";
        V.quadril = Math.sin(t * 34) * 2;
        V.suor = 1;
        V.sobr = -0.7;
        V.cab = Math.sin(t * 30) * 0.015;
      }
    }
    const rV = boneco(PROVADOR, V, PROV_P, "#fff3e4", rot);
    if (rV.pr && rot === 0) {
      const m = maoTela(rV, "maoD");
      if (naMao === "coxa") coxa(g, m.x, m.y, m.s, -2.6 + V.gD * 0.6, mordida);
      if (naMao === "taca") taca(g, m.x, m.y + 0.09 * m.s, m.s * 0.85, "#6a0e2a");
      if (naMao === "pao") pao(g, m.x + 0.02 * m.s, m.y + 0.03 * m.s, m.s * 0.85);
      if (naMao === "sal") saleiro(g, m.x, m.y + 0.04 * m.s, m.s);
      if (naMao === "saco") sacoMoedas(g, m.x, m.y + 0.03 * m.s, m.s);
    }
    if (bloco === "A" && t > t_se2 + 0.3 && t < CORTE_B) {
      const u = clamp((t - t_se2 - 0.3) / 0.4), p0 = cam.proj(PROV_P[0] + 0.45, 1.05 - 1 * u * u, PROV_P[2] - 0.15);
      if (p0) coxa(g, p0.x, p0.y, p0.s, -2.6 + u * 4, 1);
    }
    if (bloco === "C" && t > CORTE_C + 0.25 && t < CORTE_C + 0.65) {
      const u = (t - CORTE_C - 0.25) / 0.4, x = lerp(REI_P[0] - 0.5, PROV_P[0] + 0.55, u), y = lerp(1, 0.75, u) + Math.sin(Math.PI * u) * 0.55, z = lerp(REI_P[2] - 0.2, PROV_P[2] + 0.1, u);
      const p0 = cam.proj(x, y, z);
      if (p0) sacoMoedas(g, p0.x, p0.y, p0.s);
    }
    desenharPlano(g, cam, colunaFrente, foco, 0.09);
    acabamento(t);
  }
  function chamas(t) {
    for (const [x, y] of tochas) {
      const p = cam.proj(x, y, PAR.z - 0.05);
      if (!p) continue;
      const fl = 0.85 + 0.15 * Math.sin(t * 17 + x) * Math.sin(t * 11 + x * 3), s = p.s;
      const gl = g.createRadialGradient(p.x, p.y - 0.15 * s, 0, p.x, p.y - 0.15 * s, 0.9 * s * fl);
      gl.addColorStop(0, "rgba(255,200,110,0.45)");
      gl.addColorStop(1, "rgba(255,160,80,0)");
      g.fillStyle = gl;
      g.fillRect(p.x - s, p.y - 1.1 * s, 2 * s, 2 * s);
      for (const [c, k] of [["#ff8a2a", 1], ["#ffd25a", 0.62], ["#fff4c0", 0.3]]) {
        const hh = 0.32 * s * fl * k, ww = 0.1 * s * k;
        g.fillStyle = c;
        g.beginPath();
        g.moveTo(p.x - ww, p.y);
        g.quadraticCurveTo(p.x - ww, p.y - hh * 0.6, p.x + Math.sin(t * 9 + x) * ww * 0.5, p.y - hh);
        g.quadraticCurveTo(p.x + ww, p.y - hh * 0.6, p.x + ww, p.y);
        g.closePath();
        g.fill();
      }
    }
  }
  function estrelinha(x, y, r) {
    g.fillStyle = "#fff6c0";
    g.beginPath();
    for (let i = 0; i < 8; i++) {
      const a = i / 8 * Math.PI * 2, rr = i % 2 ? r * 0.35 : r;
      g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
    }
    g.closePath();
    g.fill();
  }
  function acabamento(t) {
    g.save();
    g.globalCompositeOperation = "screen";
    const rg = g.createLinearGradient(W * 0.1, 0, W * 0.6, H);
    rg.addColorStop(0, "rgba(255,230,180,0.16)");
    rg.addColorStop(1, "rgba(255,230,180,0)");
    g.fillStyle = rg;
    g.beginPath();
    g.moveTo(W * 0.12, 0);
    g.lineTo(W * 0.34, 0);
    g.lineTo(W * 0.72, H);
    g.lineTo(W * 0.36, H);
    g.closePath();
    g.fill();
    for (let i = 0; i < 26; i++) {
      const x = (hash(i) * W * 0.5 + W * 0.15 + t * 8 * (hash(i * 3) - 0.5)) % W, y = (hash(i * 7) * H + t * 12 * hash(i * 5)) % H;
      g.fillStyle = `rgba(255,240,210,${0.25 * hash(i * 9)})`;
      g.beginPath();
      g.arc(x, y, 1.5 + hash(i) * 2, 0, Math.PI * 2);
      g.fill();
    }
    g.restore();
    const gl = g.createRadialGradient(W * 0.15, H * 0.2, 0, W * 0.15, H * 0.2, W * 0.8);
    gl.addColorStop(0, "rgba(255,200,130,0.22)");
    gl.addColorStop(1, "rgba(255,200,130,0)");
    g.globalCompositeOperation = "soft-light";
    g.fillStyle = gl;
    g.fillRect(0, 0, W, H);
    g.globalCompositeOperation = "source-over";
    const vg = g.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, W * 0.62);
    vg.addColorStop(0, "rgba(0,0,0,0)");
    vg.addColorStop(1, "rgba(16,8,24,0.55)");
    g.fillStyle = vg;
    g.fillRect(0, 0, W, H);
  }
  function mar(t) {
    const u = (t - CORTE_MAR) / (CORTE_C - CORTE_MAR), z = 1 + 0.08 * u + (t > t_narval - 0.05 ? 0.12 * smooth((t - t_narval + 0.05) / 0.35) : 0);
    g.save();
    g.translate(W / 2, H / 2);
    g.scale(z, z);
    g.translate(-W / 2 - u * 40, -H / 2);
    const ceu = g.createLinearGradient(0, 0, 0, H * 0.45);
    ceu.addColorStop(0, "#5a8ad0");
    ceu.addColorStop(1, "#dcecf6");
    g.fillStyle = ceu;
    g.fillRect(-100, -100, W + 200, H * 0.45 + 100);
    g.fillStyle = "#f4f8fb";
    for (let i = 0; i < 5; i++) {
      const x = -60 + i * 470 + hash(i) * 120;
      g.beginPath();
      g.moveTo(x, H * 0.45);
      g.lineTo(x + 60, H * 0.45 - 40 - hash(i * 3) * 50);
      g.lineTo(x + 260, H * 0.45 - 30 - hash(i * 5) * 40);
      g.lineTo(x + 330, H * 0.45);
      g.closePath();
      g.fill();
      g.strokeStyle = "#121118";
      g.lineWidth = 4;
      g.stroke();
    }
    const agua = g.createLinearGradient(0, H * 0.45, 0, H);
    agua.addColorStop(0, "#2e6aa6");
    agua.addColorStop(1, "#0e2a52");
    g.fillStyle = agua;
    g.fillRect(-100, H * 0.45, W + 200, H * 0.6);
    for (let k = 0; k < 9; k++) {
      const y = H * 0.48 + k * k * 9 + k * 12;
      g.strokeStyle = `rgba(200,230,255,${0.12 + k * 0.03})`;
      g.lineWidth = 2 + k;
      g.beginPath();
      for (let x = -100; x < W + 100; x += 20) g.lineTo(x, y + Math.sin(x * 0.01 + t * 2 + k) * (3 + k));
      g.stroke();
    }
    const nx = lerp(W * 0.22, W * 0.62, smooth(u * 1.1)), ny = H * 0.68 + Math.sin(t * 3) * 12, ang = Math.sin(t * 3 + 1) * 0.05;
    g.save();
    g.translate(nx, ny);
    g.rotate(ang);
    g.fillStyle = "rgba(0,0,0,0.25)";
    g.beginPath();
    g.ellipse(0, 70, 280, 30, 0, 0, Math.PI * 2);
    g.fill();
    const cg = g.createLinearGradient(0, -90, 0, 90);
    cg.addColorStop(0, "#8a96a4");
    cg.addColorStop(0.6, "#c8d0d8");
    cg.addColorStop(1, "#eef2f5");
    g.fillStyle = cg;
    g.beginPath();
    g.moveTo(170, 0);
    g.bezierCurveTo(170, -90, -120, -95, -230, -20);
    g.quadraticCurveTo(-300, -70, -330, -60);
    g.quadraticCurveTo(-300, 0, -330, 60);
    g.quadraticCurveTo(-300, 70, -230, 20);
    g.bezierCurveTo(-120, 90, 170, 85, 170, 0);
    g.closePath();
    g.fill();
    g.lineWidth = 10;
    g.strokeStyle = "#121118";
    g.stroke();
    g.fillStyle = "rgba(60,70,90,0.45)";
    for (let i = 0; i < 40; i++) {
      g.beginPath();
      g.ellipse(-200 + hash(i) * 340, -60 + hash(i * 3) * 70, 8 + hash(i * 5) * 9, 5 + hash(i * 7) * 5, 0, 0, Math.PI * 2);
      g.fill();
    }
    g.fillStyle = "#121118";
    g.beginPath();
    g.arc(110, -8, 11, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#fff";
    g.beginPath();
    g.arc(106, -12, 4, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = "#121118";
    g.lineWidth = 6;
    g.beginPath();
    g.arc(150, 20, 18, 0.2, 1.2);
    g.stroke();
    g.fillStyle = "#9aa6b4";
    g.beginPath();
    g.ellipse(20, 55, 60, 22, 0.5, 0, Math.PI * 2);
    g.fill();
    g.lineWidth = 7;
    g.stroke();
    chifre(g, 165, -15, 620, -110, 780);
    g.restore();
    g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, W * 0.62);
    vg.addColorStop(0, "rgba(0,0,0,0)");
    vg.addColorStop(1, "rgba(8,16,30,0.5)");
    g.fillStyle = vg;
    g.fillRect(0, 0, W, H);
  }
  function quadro(t) {
    g.clearRect(0, 0, W, H);
    if (t >= CORTE_MAR && t < CORTE_C) mar(t);
    else {
      const bloco = t < CORTE_B ? "A" : t < CORTE_MAR ? "B" : "C";
      Object.assign(cam, (bloco === "A" ? camA : bloco === "B" ? camB : camC)(t));
      cam.x += Math.sin(t * 0.7) * 0.015;
      cam.y += Math.sin(t * 0.9 + 1) * 0.01;
      const [sx, sy] = tremida(t, IMPACTOS);
      cam.ox = sx;
      cam.oy = sy;
      salao(t, bloco);
    }
    let txt = "";
    for (const [p, s] of LEG) if (t >= s - 0.02) txt = p;
    leg.textContent = t > palavras_default[palavras_default.length - 1].e + 0.6 ? "" : txt;
  }
  return { quadro };
}
export {
  DURACAO,
  criarCena
};
