// Cenários pintados por código (canvas, em metros), no visual dos MP4: luz quente de um lado, sombras frias,
// volumes com degradê, texturas suaves. Tudo determinístico (hash), sem imagens externas.
const h = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const hashP = h;

export function grad(g, x0, y0, x1, y1, stops) { const gr = g.createLinearGradient(x0, y0, x1, y1); stops.forEach(([o, c]) => gr.addColorStop(o, c)); return gr; }

// céu do fim de tarde (ou dia), com sol e nuvens macias
export function ceu(modo) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM, dia = modo === "dia";
    g.fillStyle = grad(g, 0, 0, 0, a, dia ? [[0, "#2f6fd6"], [0.55, "#6fb0ef"], [1, "#cfe8f7"]] : [[0, "#3e63a8"], [0.45, "#8fa6d8"], [0.75, "#f2c08a"], [1, "#ffd9a0"]]);
    g.fillRect(0, 0, w, a);
    const sx = w * 0.72, sy = a * (dia ? 0.25 : 0.82);
    const gl = g.createRadialGradient(sx, sy, 0, sx, sy, a * 0.55); gl.addColorStop(0, dia ? "rgba(255,255,240,0.55)" : "rgba(255,226,170,0.9)"); gl.addColorStop(1, "rgba(255,220,160,0)");
    g.fillStyle = gl; g.fillRect(0, 0, w, a);
    g.fillStyle = dia ? "#fffdf6" : "#fff1d2"; g.beginPath(); g.arc(sx, sy, a * 0.035, 0, Math.PI * 2); g.fill();
    for (let i = 0; i < 14; i++) {
      const cx = h(i) * w, cy = a * (0.12 + h(i * 3) * 0.45), r = a * (0.04 + h(i * 5) * 0.05);
      for (let k = 0; k < 7; k++) {
        const x = cx + (k - 3) * r * 0.7, y = cy - Math.sin((k / 6) * Math.PI) * r * 0.6, rr = r * (0.6 + Math.sin((k / 6) * Math.PI) * 0.5);
        const gc = g.createRadialGradient(x - rr * 0.3, y - rr * 0.4, rr * 0.1, x, y, rr);
        gc.addColorStop(0, dia ? "rgba(255,255,255,0.95)" : "rgba(255,236,210,0.95)"); gc.addColorStop(0.7, dia ? "rgba(225,235,250,0.85)" : "rgba(240,190,170,0.8)"); gc.addColorStop(1, "rgba(255,255,255,0)");
        g.fillStyle = gc; g.beginPath(); g.arc(x, y, rr, 0, Math.PI * 2); g.fill();
      }
    }
  };
}

// morros distantes com névoa
export function morros(cor1, cor2, seed, altura = 0.6) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, a * (1 - altura), 0, a, [[0, cor1], [1, cor2]]);
    g.beginPath(); g.moveTo(0, a);
    for (let x = 0; x <= w; x += w / 120) { const y = a * (1 - altura * (0.45 + 0.35 * Math.sin(x / w * 7 + seed) * Math.sin(x / w * 3.1 + seed * 2) + 0.2 * Math.sin(x / w * 23 + seed))); g.lineTo(x, y); }
    g.lineTo(w, a); g.closePath(); g.fill();
  };
}

// copa de árvore pintada: muitas manchas de folhas com luz de um lado
export function arvore(cores, seed, luzDir = 1) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    // tronco
    g.fillStyle = grad(g, w * 0.45, 0, w * 0.55, 0, [[0, "#3e2c20"], [0.5, "#6a4a32"], [1, "#2e2118"]]);
    g.beginPath(); g.moveTo(w * 0.44, a); g.quadraticCurveTo(w * 0.47, a * 0.6, w * 0.42, a * 0.35); g.lineTo(w * 0.56, a * 0.35); g.quadraticCurveTo(w * 0.53, a * 0.6, w * 0.56, a); g.fill();
    for (let i = 0; i < 260; i++) {
      const ang = h(seed + i) * Math.PI * 2, rr = Math.sqrt(h(seed * 2 + i)) * 0.45;
      const x = w / 2 + Math.cos(ang) * rr * w, y = a * 0.33 + Math.sin(ang) * rr * a * 0.55, r = w * (0.05 + h(seed * 3 + i) * 0.06);
      const luz = 0.5 + 0.5 * (Math.cos(ang) * luzDir * 0.7 - Math.sin(ang) * 0.7);
      g.fillStyle = cores[Math.min(cores.length - 1, Math.floor(luz * cores.length))];
      g.beginPath(); g.ellipse(x, y, r, r * 0.8, h(i) * 3, 0, Math.PI * 2); g.fill();
    }
  };
}

export function palmeira(seed) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM, tx = w * 0.5 + (h(seed) - 0.5) * w * 0.2;
    g.strokeStyle = "#7a6248"; g.lineWidth = w * 0.045; g.lineCap = "round";
    g.beginPath(); g.moveTo(w * 0.5, a); g.quadraticCurveTo(w * 0.42, a * 0.55, tx, a * 0.22); g.stroke();
    g.strokeStyle = "rgba(50,35,20,0.35)"; g.lineWidth = w * 0.01; for (let k = 0; k < 14; k++) { const u = k / 14, y = a - u * a * 0.78; g.beginPath(); g.moveTo(w * 0.47, y); g.lineTo(w * 0.53, y - a * 0.01); g.stroke(); }
    for (let f = 0; f < 10; f++) {
      const ang = -Math.PI / 2 + (f / 9 - 0.5) * 3.4, L = w * (0.42 + h(seed + f) * 0.12);
      const ex = tx + Math.cos(ang) * L, ey = a * 0.22 + Math.sin(ang) * L * 0.5 + L * 0.45;
      const cx = tx + Math.cos(ang) * L * 0.5, cy = a * 0.22 + Math.sin(ang) * L * 0.5 - L * 0.1;
      for (let s = 0; s < 22; s++) {
        const u = s / 22, x = (1 - u) * (1 - u) * tx + 2 * (1 - u) * u * cx + u * u * ex, y = (1 - u) * (1 - u) * a * 0.22 + 2 * (1 - u) * u * cy + u * u * ey;
        const lf = w * 0.08 * Math.sin(Math.PI * (0.15 + u * 0.85));
        g.strokeStyle = f % 3 === 0 ? "#4f8f2e" : f % 3 === 1 ? "#6aa83a" : "#3d7524"; g.lineWidth = w * 0.008;
        g.beginPath(); g.moveTo(x, y); g.lineTo(x + lf * 0.6, y + lf); g.moveTo(x, y); g.lineTo(x - lf * 0.6, y + lf); g.stroke();
      }
    }
  };
}

// capim em primeiro plano (tufos), luz de trás nas pontas
export function capim(cores, seed, densidade = 140) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    for (let i = 0; i < densidade; i++) {
      const x = h(seed + i) * w, hh = a * (0.35 + h(seed * 2 + i) * 0.65), inc = (h(seed * 3 + i) - 0.5) * 0.5;
      g.strokeStyle = cores[i % cores.length]; g.lineWidth = w * 0.004 + h(i) * w * 0.003; g.lineCap = "round";
      g.beginPath(); g.moveTo(x, a); g.quadraticCurveTo(x + inc * hh * 0.3, a - hh * 0.6, x + inc * hh, a - hh); g.stroke();
    }
  };
}

// textura de chão (grama ou terra), repetível, para as faixas de perspectiva
export function texturaChao(tipo) {
  const c = document.createElement("canvas"); c.width = 512; c.height = 512; const g = c.getContext("2d");
  const base = tipo === "grama" ? ["#5f9a32", "#6fae3c", "#4f8a2a", "#7fb848"] : tipo === "terra" ? ["#9a6a46", "#8a5c3c", "#a87a52", "#7a5034"] : ["#b89a74", "#a8896a", "#c8ab86", "#9a7c5e"];
  g.fillStyle = base[0]; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 5000; i++) { const x = h(i) * 512, y = h(i * 7) * 512, r = 2 + h(i * 3) * 9; g.fillStyle = base[i % 4]; g.globalAlpha = 0.5; g.beginPath(); g.ellipse(x, y, r, r * 0.5, h(i * 9) * 3, 0, Math.PI * 2); g.fill(); }
  g.globalAlpha = 1;
  if (tipo === "grama") for (let i = 0; i < 2500; i++) { const x = h(i * 1.3) * 512, y = h(i * 2.7) * 512; g.strokeStyle = i % 2 ? "#8cc456" : "#3f7422"; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (h(i) - 0.5) * 4, y - 6 - h(i * 5) * 6); g.stroke(); }
  return c;
}

// fachada da casa colonial (reboco branco, venezianas azuis, porta, telhado de telha), sol vindo da direita
export function fachada(modo) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM, ouro = modo !== "dia";
    const telhaY = 1.6, paredeY = telhaY + 0.3;
    // telhado
    g.fillStyle = grad(g, 0, 0, 0, telhaY + 0.4, [[0, "#9c3f24"], [1, "#c8603a"]]);
    g.beginPath(); g.moveTo(w * 0.08, telhaY + 0.35); g.lineTo(w * 0.28, 0.1); g.lineTo(w * 0.72, 0.1); g.lineTo(w * 0.92, telhaY + 0.35); g.closePath(); g.fill();
    g.strokeStyle = "rgba(60,20,10,0.35)"; g.lineWidth = 0.04; for (let x = w * 0.1; x < w * 0.92; x += 0.22) { g.beginPath(); g.moveTo(x, telhaY + 0.35); g.lineTo(w / 2 + (x - w / 2) * 0.6, 0.1); g.stroke(); }
    // parede
    g.fillStyle = grad(g, 0, 0, w, 0, ouro ? [[0, "#d9cbb8"], [0.6, "#f3e2c8"], [1, "#ffe9c6"]] : [[0, "#dcd8d0"], [0.6, "#f0ede6"], [1, "#faf8f2"]]);
    g.fillRect(w * 0.1, paredeY, w * 0.8, a - paredeY);
    for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(120,100,80,${0.03 + h(i) * 0.04})`; g.beginPath(); g.ellipse(w * 0.1 + h(i * 3) * w * 0.8, paredeY + h(i * 5) * (a - paredeY), 0.1 + h(i) * 0.3, 0.05 + h(i * 2) * 0.1, 0, 0, Math.PI * 2); g.fill(); }
    // sombra do beiral
    g.fillStyle = grad(g, 0, paredeY, 0, paredeY + 0.9, [[0, "rgba(40,30,50,0.55)"], [1, "rgba(40,30,50,0)"]]); g.fillRect(w * 0.1, paredeY, w * 0.8, 0.9);
    // janelas com venezianas
    for (const cx of [w * 0.25, w * 0.75]) {
      const y0 = paredeY + 1.0;
      g.fillStyle = "#2c3440"; g.fillRect(cx - 0.6, y0, 1.2, 1.6);
      g.fillStyle = "rgba(255,210,140,0.35)"; g.fillRect(cx - 0.55, y0 + 0.05, 1.1, 1.5);
      for (const s of [-1, 1]) { g.fillStyle = "#3e6fa3"; g.fillRect(cx + s * 0.6 + (s < 0 ? -0.55 : 0), y0 - 0.05, 0.55, 1.7); g.strokeStyle = "rgba(10,30,60,0.5)"; g.lineWidth = 0.025; for (let y = y0 + 0.08; y < y0 + 1.6; y += 0.11) { g.beginPath(); g.moveTo(cx + s * 0.6 + (s < 0 ? -0.55 : 0), y); g.lineTo(cx + s * 0.6 + (s < 0 ? 0 : 0.55), y); g.stroke(); } }
      g.fillStyle = "#e8e2d6"; g.fillRect(cx - 0.7, y0 + 1.62, 1.4, 0.1);
    }
    // porta
    const px = w * 0.46; g.fillStyle = grad(g, px - 0.65, 0, px + 0.65, 0, [[0, "#4a2e1c"], [0.5, "#6b4428"], [1, "#3a2416"]]); g.fillRect(px - 0.65, a - 2.6, 1.3, 2.6);
    g.strokeStyle = "rgba(20,10,5,0.5)"; g.lineWidth = 0.03; g.strokeRect(px - 0.55, a - 2.5, 0.5, 1.1); g.strokeRect(px + 0.05, a - 2.5, 0.5, 1.1); g.strokeRect(px - 0.55, a - 1.3, 0.5, 1.1); g.strokeRect(px + 0.05, a - 1.3, 0.5, 1.1);
    g.fillStyle = "#d9b04a"; g.beginPath(); g.arc(px + 0.45, a - 1.3, 0.04, 0, Math.PI * 2); g.fill();
    // rodapé
    g.fillStyle = "rgba(90,70,50,0.25)"; g.fillRect(w * 0.1, a - 0.35, w * 0.8, 0.35);
  };
}

// frente da varanda: colunas, viga, beirada do telhado, piso de tábua
export function varanda(modo, larg) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM, ouro = modo !== "dia";
    g.fillStyle = grad(g, 0, 0, 0, 0.5, [[0, "#a44a2a"], [1, "#7e3420"]]); g.fillRect(0, 0, w, 0.35);         // beirada da telha
    g.fillStyle = "#e9e2d4"; g.fillRect(0, 0.35, w, 0.28);                                                         // viga
    g.fillStyle = "rgba(40,30,50,0.35)"; g.fillRect(0, 0.63, w, 0.08);
    for (let i = 0; i < 5; i++) {                                                                                  // colunas
      const cx = 0.3 + i * (w - 0.6) / 4;
      g.fillStyle = grad(g, cx - 0.13, 0, cx + 0.13, 0, ouro ? [[0, "#c9b9a2"], [0.55, "#fff0d6"], [1, "#b8a48a"]] : [[0, "#c9c4bb"], [0.55, "#ffffff"], [1, "#bdb7ad"]]);
      g.fillRect(cx - 0.13, 0.63, 0.26, a - 0.63 - 0.45);
      g.fillStyle = "#e3dccd"; g.fillRect(cx - 0.18, a - 0.6, 0.36, 0.15);
    }
    g.fillStyle = grad(g, 0, a - 0.45, 0, a, [[0, "#8a5a36"], [1, "#5a3a22"]]); g.fillRect(0, a - 0.45, w, 0.45);  // frente do piso
    g.strokeStyle = "rgba(30,15,5,0.4)"; g.lineWidth = 0.02; for (let y = a - 0.4; y < a; y += 0.11) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    // degraus no meio
    g.fillStyle = "#6d4a2e"; g.fillRect(w * 0.55 - 0.9, a - 0.3, 1.8, 0.15); g.fillRect(w * 0.55 - 0.9, a - 0.15, 1.8, 0.15);
  };
}

export function vaso(cor) {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w, 0, [[0, "#8a3f22"], [0.5, "#c0643a"], [1, "#7a361c"]]);
    g.beginPath(); g.moveTo(w * 0.2, a * 0.55); g.lineTo(w * 0.8, a * 0.55); g.lineTo(w * 0.7, a); g.lineTo(w * 0.3, a); g.closePath(); g.fill();
    for (let i = 0; i < 60; i++) { const ang = -Math.PI / 2 + (h(i) - 0.5) * 2.6, L = a * (0.25 + h(i * 3) * 0.35); g.strokeStyle = cor[i % cor.length]; g.lineWidth = w * 0.06; g.lineCap = "round"; g.beginPath(); g.moveTo(w / 2, a * 0.56); g.quadraticCurveTo(w / 2 + Math.cos(ang) * L * 0.5, a * 0.56 + Math.sin(ang) * L * 0.8, w / 2 + Math.cos(ang) * L, a * 0.56 + Math.sin(ang) * L); g.stroke(); }
  };
}
