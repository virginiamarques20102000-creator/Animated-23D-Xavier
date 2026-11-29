// Pinturas do sertão baiano (1890s) para o motor 2D em camadas: céu quente, serras, caatinga seca, mandacaru,
// xique-xique, pedras, casas de taipa, a igreja de Canudos, a cidade (governo), barracas, canhão, fumaça e fogo.
// Tudo em metros, determinístico (hash), luz quente vindo da direita e sombras frias.
import { grad } from "./pintura.js";
const h = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const TINTA = "#121118";

// ---------- céus ----------
export const PALETAS = {
  dia: { ceu: [[0, "#3f7fd0"], [0.5, "#8fbde8"], [0.85, "#e9dcc0"], [1, "#f3d9a8"]], sol: [0.78, 0.2], luz: "#fff1dc", nevoa: "rgba(240,215,170,0.55)", nuvem: ["rgba(255,252,245,0.95)", "rgba(232,226,214,0.8)"] },
  tarde: { ceu: [[0, "#3c5a9e"], [0.45, "#a39ac8"], [0.75, "#f0a868"], [1, "#ffcf8a"]], sol: [0.72, 0.8], luz: "#ffe2c0", nevoa: "rgba(250,180,120,0.55)", nuvem: ["rgba(255,226,196,0.95)", "rgba(226,150,140,0.75)"] },
  tempestade: { ceu: [[0, "#2c3142"], [0.5, "#5b5f70"], [0.85, "#9c8a76"], [1, "#b89a78"]], sol: [0.8, 0.4], luz: "#e8e0d6", nevoa: "rgba(150,130,115,0.6)", nuvem: ["rgba(90,92,108,0.95)", "rgba(50,52,66,0.9)"] },
  noite: { ceu: [[0, "#0b1430"], [0.6, "#1e2c5a"], [1, "#3a3a62"]], sol: [0.25, 0.18], luz: "#9fb0e0", nevoa: "rgba(40,50,90,0.6)", nuvem: ["rgba(60,70,110,0.7)", "rgba(30,36,70,0.6)"] },
  fogo: { ceu: [[0, "#1a0f1e"], [0.45, "#5a2a2a"], [0.8, "#c2552a"], [1, "#f08a3a"]], sol: [0.5, 0.95], luz: "#ffb27a", nevoa: "rgba(200,90,40,0.55)", nuvem: ["rgba(70,40,40,0.9)", "rgba(30,20,24,0.9)"] },
  cidade: { ceu: [[0, "#3b78c9"], [0.6, "#93c1ea"], [1, "#e6eef2"]], sol: [0.8, 0.22], luz: "#fffaf0", nevoa: "rgba(220,230,240,0.5)", nuvem: ["rgba(255,255,255,0.95)", "rgba(220,230,245,0.8)"] },
};
export function ceuSertao(modo) {
  const P = PALETAS[modo];
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, 0, a, P.ceu); g.fillRect(0, 0, w, a);
    const sx = w * P.sol[0], sy = a * P.sol[1];
    if (modo === "noite") {
      for (let i = 0; i < 500; i++) { g.fillStyle = `rgba(255,255,240,${0.3 + h(i) * 0.7})`; g.beginPath(); g.arc(h(i * 3) * w, h(i * 7) * a * 0.7, 0.4 + h(i * 5) * 0.9, 0, 7); g.fill(); }
      const gl = g.createRadialGradient(sx, sy, 0, sx, sy, a * 0.25); gl.addColorStop(0, "rgba(220,230,255,0.5)"); gl.addColorStop(1, "rgba(220,230,255,0)"); g.fillStyle = gl; g.fillRect(0, 0, w, a);
      g.fillStyle = "#f4f2e6"; g.beginPath(); g.arc(sx, sy, a * 0.03, 0, 7); g.fill();
    } else if (modo !== "tempestade") {
      const gl = g.createRadialGradient(sx, sy, 0, sx, sy, a * 0.6); gl.addColorStop(0, modo === "fogo" ? "rgba(255,150,60,0.7)" : "rgba(255,240,200,0.75)"); gl.addColorStop(1, "rgba(255,220,160,0)");
      g.fillStyle = gl; g.fillRect(0, 0, w, a);
      if (modo !== "fogo") { g.fillStyle = "#fffbea"; g.beginPath(); g.arc(sx, sy, a * 0.04, 0, 7); g.fill(); }
    }
    const nN = modo === "tempestade" ? 26 : modo === "dia" || modo === "cidade" ? 9 : 12;
    for (let i = 0; i < nN; i++) {
      const cx = h(i + 3) * w, cy = a * (modo === "tempestade" ? 0.05 + h(i * 3) * 0.55 : 0.1 + h(i * 3) * 0.4), r = a * (modo === "tempestade" ? 0.06 + h(i * 5) * 0.07 : 0.03 + h(i * 5) * 0.04);
      const nk = modo === "tempestade" ? 16 : 8;
      for (let k = 0; k < nk; k++) {
        const u = k / (nk - 1), j = modo === "tempestade" ? h(i * 31 + k) : 0.5;
        const x = cx + (u - 0.5) * r * 5.2 + (j - 0.5) * r * 0.8, y = cy - Math.sin(u * Math.PI) * r * 0.6 + (h(i * 17 + k) - 0.5) * r * (modo === "tempestade" ? 0.9 : 0), rr = r * (0.5 + Math.sin(u * Math.PI) * 0.55) * (0.7 + j * 0.6);
        const gc = g.createRadialGradient(x - rr * 0.3, y - rr * 0.4, rr * 0.1, x, y, rr);
        gc.addColorStop(0, P.nuvem[0]); gc.addColorStop(0.7, P.nuvem[1]); gc.addColorStop(1, "rgba(255,255,255,0)");
        g.fillStyle = gc; g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill();
      }
    }
  };
}

// serra/morro com textura de caatinga (pontinhos de arbusto) e luz de um lado
export function serra(cor1, cor2, seed, altura = 0.6, pontos = 0, corPonto = "rgba(70,60,50,0.5)") {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    const perfil = (x) => a * (1 - altura * (0.5 + 0.3 * Math.sin(x / w * 6 + seed) * Math.sin(x / w * 2.3 + seed * 2) + 0.15 * Math.sin(x / w * 19 + seed) + 0.05 * Math.sin(x / w * 61 + seed * 3)));
    g.fillStyle = grad(g, 0, a * (1 - altura), 0, a, [[0, cor1], [1, cor2]]);
    g.beginPath(); g.moveTo(0, a); for (let x = 0; x <= w; x += w / 200) g.lineTo(x, perfil(x)); g.lineTo(w, a); g.closePath(); g.fill();
    if (pontos) { g.save(); g.clip(); for (let i = 0; i < pontos; i++) { const x = h(seed * 9 + i) * w, y = perfil(x) + h(seed * 7 + i * 3) * (a - perfil(x)); const r = (0.15 + h(i * 5) * 0.4) * a / 30; g.fillStyle = corPonto; g.beginPath(); g.ellipse(x, y, r * 1.4, r, 0, 0, 7); g.fill(); } g.restore(); }
  };
}

// árvore seca da caatinga: tronco torto, galhos finos cinzentos, poucas folhas
export function arvoreSeca(seed, folhas = 0.25) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.lineCap = "round";
    const galho = (x, y, ang, L, esp, n) => {
      const ex = x + Math.sin(ang) * L, ey = y - Math.cos(ang) * L;
      g.strokeStyle = n > 3 ? "#5c5148" : "#8a7f74"; g.lineWidth = esp;
      g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.sin(ang + 0.4) * L * 0.5, y - Math.cos(ang + 0.4) * L * 0.5, ex, ey); g.stroke();
      if (n > 0) for (let k = 0; k < 2 + (n > 2 ? 1 : 0); k++) galho(ex, ey, ang + (h(seed + n * 13 + k * 7 + x) - 0.5) * 1.4, L * (0.62 + h(seed + k + n) * 0.15), esp * 0.62, n - 1);
      else if (h(seed + x * 3 + y) < folhas) { g.fillStyle = h(x + y) < 0.5 ? "#8a9a4a" : "#6f7d3a"; g.beginPath(); g.ellipse(ex, ey, w * 0.035, w * 0.022, ang, 0, 7); g.fill(); }
    };
    galho(w * 0.5, a, (h(seed) - 0.5) * 0.3, a * 0.32, w * 0.06, 5);
  };
}

// mandacaru: cacto candelabro, verde-azulado com gomos, contorno escuro
export function mandacaru(seed) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM, cw = w * 0.13;
    const braco = (x, y0, y1, gw) => {
      g.fillStyle = grad(g, x - gw, 0, x + gw, 0, [[0, "#3d6a52"], [0.45, "#6fa27a"], [0.7, "#8cbc8a"], [1, "#2f5442"]]);
      g.beginPath(); g.moveTo(x - gw, y0); g.lineTo(x - gw, y1 + gw); g.arc(x, y1 + gw, gw, Math.PI, 0); g.lineTo(x + gw, y0); g.closePath(); g.fill();
      g.lineWidth = w * 0.012; g.strokeStyle = TINTA; g.stroke();
      g.strokeStyle = "rgba(20,50,35,0.45)"; g.lineWidth = w * 0.006; for (const k of [-0.5, 0, 0.5]) { g.beginPath(); g.moveTo(x + k * gw, y0); g.lineTo(x + k * gw, y1 + gw * 0.6); g.stroke(); }
    };
    braco(w * 0.5, a, a * 0.05, cw);
    const nb = 2 + Math.floor(h(seed) * 3);
    for (let i = 0; i < nb; i++) {
      const s = i % 2 ? 1 : -1, y = a * (0.35 + h(seed + i) * 0.3), dx = w * (0.18 + h(seed * 3 + i) * 0.14) * s, top = a * (0.1 + h(seed * 5 + i) * 0.25), gw = cw * 0.8;
      g.strokeStyle = TINTA; g.lineWidth = gw * 2 + w * 0.024; g.lineCap = "round"; g.beginPath(); g.moveTo(w * 0.5, y); g.quadraticCurveTo(w * 0.5 + dx, y, w * 0.5 + dx, y - gw * 1.5); g.stroke();
      g.strokeStyle = "#5e9270"; g.lineWidth = gw * 2; g.beginPath(); g.moveTo(w * 0.5, y); g.quadraticCurveTo(w * 0.5 + dx, y, w * 0.5 + dx, y - gw * 1.5); g.stroke();
      braco(w * 0.5 + dx, y - gw, top, gw);
    }
  };
}

// xique-xique / arbusto baixo espinhento e touceira seca
export function arbusto(seed, cor = ["#7a7a52", "#9a9060", "#5e5e40", "#b2a26a"]) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    for (let i = 0; i < 90; i++) {
      const ang = -Math.PI / 2 + (h(seed + i) - 0.5) * 2.6, L = a * (0.4 + h(seed * 2 + i) * 0.6), x0 = w * (0.3 + h(seed * 3 + i) * 0.4);
      g.strokeStyle = cor[i % cor.length]; g.lineWidth = w * 0.012; g.lineCap = "round";
      g.beginPath(); g.moveTo(x0, a); g.quadraticCurveTo(x0 + Math.cos(ang) * L * 0.3, a + Math.sin(ang) * L * 0.6, x0 + Math.cos(ang) * L * 0.6, a + Math.sin(ang) * L); g.stroke();
    }
  };
}

export function pedra(seed, cor = "#9a8a7a") {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w, a, [[0, "#c8b8a2"], [0.5, cor], [1, "#5a4e46"]]);
    g.beginPath(); g.moveTo(w * 0.02, a);
    for (let k = 0; k <= 10; k++) { const u = k / 10, x = w * (0.02 + u * 0.96), y = a * (1 - Math.sin(Math.PI * u) * (0.75 + 0.25 * h(seed + k))); g.lineTo(x, y); }
    g.closePath(); g.fill(); g.lineWidth = Math.max(w, a) * 0.025; g.strokeStyle = TINTA; g.stroke();
    g.strokeStyle = "rgba(40,30,30,0.35)"; g.lineWidth = w * 0.01; g.beginPath(); g.moveTo(w * 0.4, a * 0.3); g.lineTo(w * 0.5, a * 0.7); g.stroke();
  };
}

// textura de chão seco: terra avermelhada com rachaduras e cascalho
export function texturaSertao(tipo = "seco") {
  const c = document.createElement("canvas"); c.width = 512; c.height = 512; const g = c.getContext("2d");
  const base = tipo === "rachado" ? ["#c49a6a", "#b48a5c", "#d2aa7a", "#a67c50"] : tipo === "rua" ? ["#a89a88", "#988a78", "#b8aa96", "#8a7c6c"] : tipo === "noite" ? ["#4a4050", "#3e3646", "#56495a", "#352e3c"] : tipo === "cinza" ? ["#6a5a52", "#5a4c46", "#7a6a5e", "#4a3e3a"] : ["#c08a5a", "#b07a4c", "#cf9c68", "#9e6c42"];
  g.fillStyle = base[0]; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5000; i++) { const x = h(i) * 512, y = h(i * 7) * 512, r = 2 + h(i * 3) * 9; g.fillStyle = base[i % 4]; g.globalAlpha = 0.5; g.beginPath(); g.ellipse(x, y, r, r * 0.5, h(i * 9) * 3, 0, 7); g.fill(); }
  g.globalAlpha = 1;
  if (tipo === "rachado") { g.strokeStyle = "rgba(70,40,20,0.55)"; g.lineWidth = 2; for (let i = 0; i < 60; i++) { let x = h(i * 11) * 512, y = h(i * 13) * 512; g.beginPath(); g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (h(i * 17 + k) - 0.5) * 60; y += (h(i * 19 + k) - 0.5) * 60; g.lineTo(x, y); } g.stroke(); } }
  if (tipo !== "rua") for (let i = 0; i < 900; i++) { g.fillStyle = i % 3 ? "rgba(80,60,40,0.4)" : "rgba(240,220,190,0.5)"; g.beginPath(); g.arc(h(i * 2.3) * 512, h(i * 3.1) * 512, 1 + h(i) * 2, 0, 7); g.fill(); }
  if (tipo === "seco") for (let i = 0; i < 700; i++) { const x = h(i * 1.3) * 512, y = h(i * 2.7) * 512; g.strokeStyle = i % 2 ? "#a89a5a" : "#7a6a3a"; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (h(i) - 0.5) * 5, y - 4 - h(i * 5) * 5); g.stroke(); }
  if (tipo === "rua") { g.strokeStyle = "rgba(60,50,40,0.35)"; g.lineWidth = 2; for (let y = 0; y < 512; y += 32) for (let x = (y / 32) % 2 * 24; x < 512; x += 48) g.strokeRect(x, y, 48, 32); }
  return c;
}

// capim seco em primeiro plano
export function capimSeco(seed, dens = 200, cores = ["#c8b070", "#a8904e", "#e0c88a", "#8a7440"]) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    for (let i = 0; i < dens; i++) {
      const x = h(seed + i) * w, hh = a * (0.3 + h(seed * 2 + i) * 0.7), inc = (h(seed * 3 + i) - 0.5) * 0.7;
      g.strokeStyle = cores[i % cores.length]; g.lineWidth = w * 0.003 + h(i) * w * 0.002; g.lineCap = "round";
      g.beginPath(); g.moveTo(x, a); g.quadraticCurveTo(x + inc * hh * 0.2, a - hh * 0.6, x + inc * hh, a - hh); g.stroke();
    }
  };
}

// casa de taipa (barro) com telhado de palha/barro, porta e janelinha; sol da direita
export function casaTaipa(seed, estado = "inteira") {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM, ruina = estado === "ruina", queima = estado === "fogo";
    const telhaY = a * 0.38, x0 = w * 0.08, x1 = w * 0.92;
    const parede = h(seed) < 0.5 ? ["#b88a5e", "#d8aa78", "#e6bf8c"] : ["#c49a72", "#e2bc90", "#efd0a4"];
    g.fillStyle = grad(g, x0, 0, x1, 0, [[0, parede[0]], [0.6, parede[1]], [1, parede[2]]]);
    if (ruina) { g.beginPath(); g.moveTo(x0, a); g.lineTo(x0, a * 0.55); g.lineTo(w * 0.25, a * 0.45); g.lineTo(w * 0.38, a * 0.62); g.lineTo(w * 0.55, a * 0.5); g.lineTo(w * 0.7, a * 0.7); g.lineTo(x1, a * 0.6); g.lineTo(x1, a); g.closePath(); g.fill(); g.lineWidth = w * 0.02; g.strokeStyle = TINTA; g.stroke(); g.fillStyle = "rgba(30,20,20,0.5)"; g.fillRect(x0, a * 0.62, x1 - x0, a * 0.38); return; }
    g.fillRect(x0, telhaY, x1 - x0, a - telhaY);
    for (let i = 0; i < 80; i++) { g.fillStyle = `rgba(110,70,40,${0.05 + h(seed + i) * 0.08})`; g.beginPath(); g.ellipse(x0 + h(seed * 3 + i) * (x1 - x0), telhaY + h(seed * 5 + i) * (a - telhaY), 0.15 + h(i) * 0.3, 0.06 + h(i * 2) * 0.1, 0, 0, 7); g.fill(); }
    // varas da taipa aparecendo
    g.strokeStyle = "rgba(90,60,35,0.35)"; g.lineWidth = 0.04; for (let x = x0 + 0.3; x < x1; x += 0.45) { if (h(seed + x) < 0.4) { g.beginPath(); g.moveTo(x, a * 0.6); g.lineTo(x, a * 0.8); g.stroke(); } }
    // telhado (palha/barro escuro)
    g.fillStyle = grad(g, 0, 0, 0, telhaY + 0.3, [[0, "#7a5a3a"], [1, "#a8784a"]]);
    g.beginPath(); g.moveTo(0, telhaY + 0.25); g.lineTo(w * 0.16, 0.05); g.lineTo(w * 0.84, 0.05); g.lineTo(w, telhaY + 0.25); g.closePath(); g.fill();
    g.lineWidth = w * 0.018; g.strokeStyle = TINTA; g.stroke();
    g.strokeStyle = "rgba(50,30,15,0.4)"; g.lineWidth = 0.03; for (let x = 0.2; x < w; x += 0.15) { g.beginPath(); g.moveTo(x, telhaY + 0.25); g.lineTo(w * 0.5 + (x - w * 0.5) * 0.7, 0.05); g.stroke(); }
    // sombra do beiral
    g.fillStyle = grad(g, 0, telhaY + 0.2, 0, telhaY + 0.8, [[0, "rgba(40,30,50,0.5)"], [1, "rgba(40,30,50,0)"]]); g.fillRect(x0, telhaY + 0.2, x1 - x0, 0.6);
    // porta e janela
    const px = w * (0.3 + h(seed * 7) * 0.15);
    g.fillStyle = queima ? "#ff9a3a" : "#4a301e"; g.fillRect(px - 0.4, a - 1.75, 0.8, 1.75); g.lineWidth = 0.05; g.strokeStyle = TINTA; g.strokeRect(px - 0.4, a - 1.75, 0.8, 1.75);
    const jx = w * 0.72; g.fillStyle = queima ? "#ffb04a" : "#3a2a20"; g.fillRect(jx - 0.32, a - 1.55, 0.64, 0.55); g.strokeRect(jx - 0.32, a - 1.55, 0.64, 0.55);
    g.lineWidth = w * 0.02; g.strokeStyle = TINTA; g.strokeRect(x0, telhaY + 0.2, x1 - x0, a - telhaY - 0.2);
    if (queima) { g.fillStyle = "rgba(40,20,20,0.35)"; g.fillRect(x0, telhaY, x1 - x0, a - telhaY); }
  };
}

// igreja de Canudos (a "igreja nova" com as duas torres altas, branca de cal)
export function igreja(estado = "inteira") {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM, ruina = estado === "ruina";
    const cor = (x0, x1) => grad(g, x0, 0, x1, 0, [[0, "#cfc4b2"], [0.6, "#f4ecdc"], [1, "#fff6e6"]]);
    const contorno = () => { g.lineWidth = w * 0.008; g.strokeStyle = TINTA; g.stroke(); };
    // nave
    g.fillStyle = cor(w * 0.25, w * 0.75); g.beginPath(); g.moveTo(w * 0.25, a); g.lineTo(w * 0.25, a * 0.45); g.lineTo(w * 0.5, a * 0.3); g.lineTo(w * 0.75, a * 0.45); g.lineTo(w * 0.75, a); g.closePath(); g.fill(); contorno();
    // torres
    for (const tx of [0.15, 0.85]) {
      const x0 = w * (tx - 0.1), x1 = w * (tx + 0.1), topo = ruina ? (tx < 0.5 ? a * 0.42 : a * 0.6) : a * 0.12;
      g.fillStyle = cor(x0, x1); g.beginPath(); g.moveTo(x0, a); if (ruina) { g.lineTo(x0, topo + a * 0.05); g.lineTo(w * tx, topo); g.lineTo(x1, topo + a * 0.08); } else { g.lineTo(x0, topo + a * 0.08); g.lineTo(w * tx, topo - a * 0.06); g.lineTo(x1, topo + a * 0.08); } g.lineTo(x1, a); g.closePath(); g.fill(); contorno();
      if (!ruina) { g.fillStyle = "#3a2a22"; g.beginPath(); g.arc(w * tx, topo + a * 0.2, w * 0.04, Math.PI, 0); g.lineTo(w * tx + w * 0.04, topo + a * 0.28); g.lineTo(w * tx - w * 0.04, topo + a * 0.28); g.fill(); contorno();
        g.strokeStyle = TINTA; g.lineWidth = w * 0.01; g.beginPath(); g.moveTo(w * tx, topo - a * 0.06); g.lineTo(w * tx, topo - a * 0.11); g.moveTo(w * tx - w * 0.02, topo - a * 0.09); g.lineTo(w * tx + w * 0.02, topo - a * 0.09); g.stroke(); }
    }
    // porta em arco e janela redonda
    g.fillStyle = "#4a2e1c"; g.beginPath(); g.moveTo(w * 0.44, a); g.lineTo(w * 0.44, a * 0.78); g.arc(w * 0.5, a * 0.78, w * 0.06, Math.PI, 0); g.lineTo(w * 0.56, a); g.closePath(); g.fill(); contorno();
    if (!ruina) { g.fillStyle = "#6a8ab0"; g.beginPath(); g.arc(w * 0.5, a * 0.5, w * 0.04, 0, 7); g.fill(); contorno();
      g.strokeStyle = TINTA; g.lineWidth = w * 0.012; g.beginPath(); g.moveTo(w * 0.5, a * 0.3); g.lineTo(w * 0.5, a * 0.22); g.moveTo(w * 0.475, a * 0.25); g.lineTo(w * 0.525, a * 0.25); g.stroke(); }
    g.fillStyle = "rgba(40,30,50,0.18)"; g.fillRect(w * 0.05, a * 0.9, w * 0.9, a * 0.1);
    if (ruina) { g.fillStyle = "rgba(30,20,20,0.45)"; g.fillRect(w * 0.05, a * 0.55, w * 0.9, a * 0.45); }
  };
}

// fachada de palácio do governo (Rio de Janeiro, República), com bandeira
export function palacio() {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w, 0, [[0, "#d8cdb8"], [0.6, "#f2e8d4"], [1, "#fff4e0"]]); g.fillRect(0, a * 0.18, w, a * 0.82);
    g.fillStyle = "#e6dcc8"; g.beginPath(); g.moveTo(w * 0.3, a * 0.18); g.lineTo(w * 0.5, a * 0.02); g.lineTo(w * 0.7, a * 0.18); g.closePath(); g.fill(); g.lineWidth = w * 0.004; g.strokeStyle = TINTA; g.stroke();
    g.fillStyle = "#c9bca4"; g.fillRect(0, a * 0.16, w, a * 0.04);
    for (let i = 0; i < 9; i++) { const x = w * (0.08 + i * 0.105); g.fillStyle = grad(g, x - w * 0.015, 0, x + w * 0.015, 0, [[0, "#c8bca6"], [0.6, "#fff8ea"], [1, "#b8ac96"]]); g.fillRect(x - w * 0.015, a * 0.22, w * 0.03, a * 0.7); }
    for (let i = 0; i < 8; i++) { const x = w * (0.13 + i * 0.105); g.fillStyle = "#2c3442"; g.fillRect(x - w * 0.025, a * 0.3, w * 0.05, a * 0.18); g.fillRect(x - w * 0.025, a * 0.58, w * 0.05, a * 0.22); g.fillStyle = "rgba(255,220,150,0.25)"; g.fillRect(x - w * 0.022, a * 0.31, w * 0.044, a * 0.16); }
    g.fillStyle = "#b8ab94"; g.fillRect(0, a * 0.92, w, a * 0.08);
    g.lineWidth = w * 0.004; g.strokeStyle = TINTA; g.strokeRect(0, a * 0.18, w, a * 0.82);
  };
}

// bandeira da República (verde, losango amarelo, círculo azul com faixa) num mastro
export function bandeira(g, x, y, w, onda = 0) {
  const a = w * 0.7;
  g.save(); g.translate(x, y);
  const pts = (u, v) => [u * w, v * a + Math.sin(u * 6 + onda) * w * 0.04 * u];
  const quad = (u0, v0, u1, v1, cor) => { g.fillStyle = cor; g.beginPath(); const s = 12; for (let i = 0; i <= s; i++) { const [px, py] = pts(u0 + (u1 - u0) * i / s, v0); i ? g.lineTo(px, py) : g.moveTo(px, py); } for (let i = s; i >= 0; i--) { const [px, py] = pts(u0 + (u1 - u0) * i / s, v1); g.lineTo(px, py); } g.closePath(); g.fill(); };
  quad(0, 0, 1, 1, "#1f8a3c");
  const L = [[0.5, 0.08], [0.92, 0.5], [0.5, 0.92], [0.08, 0.5]].map(([u, v]) => pts(u, v));
  g.fillStyle = "#f2cc2a"; g.beginPath(); L.forEach(([px, py], i) => (i ? g.lineTo(px, py) : g.moveTo(px, py))); g.closePath(); g.fill();
  const [cx, cy] = pts(0.5, 0.5); g.fillStyle = "#23408e"; g.beginPath(); g.arc(cx, cy, a * 0.26, 0, 7); g.fill();
  g.strokeStyle = "#fff"; g.lineWidth = a * 0.05; g.beginPath(); g.arc(cx + a * 0.1, cy + a * 0.55, a * 0.62, -2.05, -1.2); g.stroke();
  g.fillStyle = "#fff"; for (let i = 0; i < 9; i++) { g.beginPath(); g.arc(cx + (h(i) - 0.5) * a * 0.36, cy + (h(i * 3) - 0.2) * a * 0.3, a * 0.012, 0, 7); g.fill(); }
  g.lineWidth = w * 0.02; g.strokeStyle = TINTA; g.beginPath(); for (let i = 0; i <= 12; i++) { const [px, py] = pts(i / 12, 0); i ? g.lineTo(px, py) : g.moveTo(px, py); } for (let i = 0; i <= 12; i++) { const [px, py] = pts(1, i / 12); g.lineTo(px, py); } for (let i = 12; i >= 0; i--) { const [px, py] = pts(i / 12, 1); g.lineTo(px, py); } g.closePath(); g.stroke();
  g.restore();
}

// barraca de campanha (lona) e canhão de campanha
export function barraca(seed) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w, 0, [[0, "#b8ae96"], [0.5, "#efe6cf"], [1, "#d6ccb2"]]);
    g.beginPath(); g.moveTo(0, a); g.lineTo(w * 0.5, a * 0.08); g.lineTo(w, a); g.closePath(); g.fill(); g.lineWidth = w * 0.02; g.strokeStyle = TINTA; g.stroke();
    g.fillStyle = "#3a3030"; g.beginPath(); g.moveTo(w * 0.42, a); g.lineTo(w * 0.5, a * 0.45); g.lineTo(w * 0.58, a); g.closePath(); g.fill();
    g.strokeStyle = TINTA; g.lineWidth = w * 0.012; g.beginPath(); g.moveTo(w * 0.5, a * 0.08); g.lineTo(w * 0.5, 0); g.stroke();
  };
}
// canhão desenhado direto na tela (para poder recuar quando atira): base em (x,y), escala s px/m, recuo em m
export function desenharCanhao(g, x, y, s, recuo = 0, lado = 1) {
  g.save(); g.translate(x - recuo * s * lado, y); g.scale(lado, 1);
  g.lineWidth = Math.max(2, s * 0.05); g.strokeStyle = TINTA;
  // cano
  g.save(); g.translate(0, -s * 0.62); g.rotate(-0.12);
  g.fillStyle = grad(g, 0, -s * 0.14, 0, s * 0.14, [[0, "#6a6a70"], [0.4, "#3a3a42"], [1, "#1c1c22"]]);
  g.beginPath(); g.moveTo(-s * 0.5, -s * 0.16); g.lineTo(s * 1.25, -s * 0.1); g.lineTo(s * 1.25, s * 0.1); g.lineTo(-s * 0.5, s * 0.16); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = "#2a2a30"; g.fillRect(s * 1.2, -s * 0.13, s * 0.1, s * 0.26); g.strokeRect(s * 1.2, -s * 0.13, s * 0.1, s * 0.26);
  g.restore();
  // reparo (madeira) e roda
  g.fillStyle = "#6a4a2a"; g.beginPath(); g.moveTo(-s * 0.9, 0); g.lineTo(-s * 0.2, -s * 0.66); g.lineTo(s * 0.15, -s * 0.6); g.lineTo(-s * 0.6, 0); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = "#5a3c22"; g.beginPath(); g.arc(0, -s * 0.42, s * 0.42, 0, 7); g.fill(); g.stroke();
  g.strokeStyle = "#2a1a10"; g.lineWidth = Math.max(1.5, s * 0.03); for (let k = 0; k < 6; k++) { const an = k / 6 * Math.PI * 2; g.beginPath(); g.moveTo(0, -s * 0.42); g.lineTo(Math.cos(an) * s * 0.38, -s * 0.42 + Math.sin(an) * s * 0.38); g.stroke(); }
  g.fillStyle = "#c9a43a"; g.beginPath(); g.arc(0, -s * 0.42, s * 0.07, 0, 7); g.fill();
  g.restore();
}

// nuvem de fumaça (bolas macias), cor e opacidade; desenhada direto na tela
export function fumaca(g, x, y, r, cor = [70, 66, 70], alfa = 0.6, seed = 0) {
  for (let k = 0; k < 7; k++) {
    const dx = (h(seed + k) - 0.5) * r * 1.4, dy = -h(seed * 3 + k) * r * 0.9, rr = r * (0.45 + h(seed * 5 + k) * 0.5);
    const gc = g.createRadialGradient(x + dx - rr * 0.3, y + dy - rr * 0.3, rr * 0.1, x + dx, y + dy, rr);
    gc.addColorStop(0, `rgba(${cor.map((c) => Math.min(255, c + 50)).join(",")},${alfa})`); gc.addColorStop(0.7, `rgba(${cor.join(",")},${alfa * 0.75})`); gc.addColorStop(1, `rgba(${cor.join(",")},0)`);
    g.fillStyle = gc; g.beginPath(); g.arc(x + dx, y + dy, rr, 0, 7); g.fill();
  }
}
// chama (para casas queimando), animada pelo tempo
export function chama(g, x, y, s, t, seed = 0) {
  for (let k = 0; k < 9; k++) {
    const f = (t * 1.8 + h(seed + k)) % 1, xx = x + (h(seed * 3 + k) - 0.5) * s * 0.9 + Math.sin(t * 7 + k) * s * 0.06, yy = y - f * s * 1.4, r = s * 0.35 * (1 - f);
    const gc = g.createRadialGradient(xx, yy, 0, xx, yy, r); gc.addColorStop(0, "rgba(255,240,170,0.95)"); gc.addColorStop(0.45, "rgba(255,150,40,0.85)"); gc.addColorStop(1, "rgba(200,40,20,0)");
    g.fillStyle = gc; g.beginPath(); g.arc(xx, yy, r, 0, 7); g.fill();
  }
}
