// Salão do castelo pintado por código (em metros): parede de pedra com janelas em arco, estandartes, tochas,
// trono, mesa do banquete, colunas e chão de lajotas. Luz quente das tochas, sombras frias. Tudo com hash.
import { grad, hashP as h } from "./pintura.js";
const TINTA = "#121118";

export function parede() {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, 0, a, [[0, "#4a4250"], [0.5, "#7a6e6a"], [1, "#8e7f72"]]); g.fillRect(0, 0, w, a);
    // blocos de pedra
    const bh = 0.42;
    for (let r = 0; r * bh < a; r++) {
      const off = (r % 2) * 0.45;
      for (let x = -off; x < w; x += 0.9) {
        const k = r * 97 + Math.floor(x * 10);
        const l = 0.82 + h(k) * 0.3;
        g.fillStyle = `rgba(${Math.round(150 * l)},${Math.round(136 * l)},${Math.round(126 * l)},0.55)`;
        g.fillRect(x + 0.03, r * bh + 0.03, 0.84, bh - 0.06);
        g.fillStyle = "rgba(255,240,220,0.08)"; g.fillRect(x + 0.03, r * bh + 0.03, 0.84, 0.05);
      }
    }
    g.strokeStyle = "rgba(30,24,34,0.45)"; g.lineWidth = 0.025;
    for (let r = 0; r * bh < a; r++) { g.beginPath(); g.moveTo(0, r * bh); g.lineTo(w, r * bh); g.stroke(); }
    g.save(); g.translate(0, a - 7); // detalhes medidos a partir de 7 m do chão
    // janelas em arco com céu
    for (const cx of [w * 0.3, w * 0.7]) {
      const y0 = 1.6, jw = 1.4, jh = 3.0;
      g.fillStyle = "#2a2430"; g.beginPath(); g.moveTo(cx - jw / 2 - 0.15, y0 + jh); g.lineTo(cx - jw / 2 - 0.15, y0 + 0.85); g.arc(cx, y0 + 0.85, jw / 2 + 0.15, Math.PI, 0); g.lineTo(cx + jw / 2 + 0.15, y0 + jh); g.closePath(); g.fill();
      g.fillStyle = grad(g, 0, y0, 0, y0 + jh, [[0, "#5e8fd8"], [0.7, "#a8c8ee"], [1, "#f0d8b0"]]);
      g.beginPath(); g.moveTo(cx - jw / 2, y0 + jh); g.lineTo(cx - jw / 2, y0 + 0.85); g.arc(cx, y0 + 0.85, jw / 2, Math.PI, 0); g.lineTo(cx + jw / 2, y0 + jh); g.closePath(); g.fill();
      g.fillStyle = "rgba(255,255,255,0.8)"; g.beginPath(); g.ellipse(cx - 0.2, y0 + 1.5, 0.35, 0.12, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = "#2a2430"; g.lineWidth = 0.06; g.beginPath(); g.moveTo(cx, y0 + 0.2); g.lineTo(cx, y0 + jh); g.moveTo(cx - jw / 2, y0 + 1.7); g.lineTo(cx + jw / 2, y0 + 1.7); g.stroke();
      g.fillStyle = "#9a8c80"; g.fillRect(cx - jw / 2 - 0.3, y0 + jh, jw + 0.6, 0.18);
    }
    // estandartes vermelhos com coroa dourada
    for (const cx of [w * 0.12, w * 0.5, w * 0.88]) {
      const y0 = 0.9, bw = 1.2, bh2 = 3.4;
      g.fillStyle = "#3a2a1a"; g.fillRect(cx - bw / 2 - 0.15, y0 - 0.1, bw + 0.3, 0.1);
      g.fillStyle = grad(g, cx - bw / 2, 0, cx + bw / 2, 0, [[0, "#7a1622"], [0.5, "#b8283a"], [1, "#6a121c"]]);
      g.beginPath(); g.moveTo(cx - bw / 2, y0); g.lineTo(cx + bw / 2, y0); g.lineTo(cx + bw / 2, y0 + bh2); g.lineTo(cx, y0 + bh2 - 0.45); g.lineTo(cx - bw / 2, y0 + bh2); g.closePath(); g.fill();
      g.strokeStyle = "#e0b23e"; g.lineWidth = 0.06; g.stroke();
      g.fillStyle = "#e0b23e"; g.beginPath(); const cy = y0 + 1.3;
      g.moveTo(cx - 0.35, cy + 0.25); g.lineTo(cx - 0.35, cy - 0.15); g.lineTo(cx - 0.18, cy + 0.05); g.lineTo(cx, cy - 0.3); g.lineTo(cx + 0.18, cy + 0.05); g.lineTo(cx + 0.35, cy - 0.15); g.lineTo(cx + 0.35, cy + 0.25); g.closePath(); g.fill();
    }
    // suportes das tochas (a chama é desenhada a cada quadro)
    for (const cx of [w * 0.4 - 0.5, w * 0.6 + 0.5, w * 0.08 + 1.6, w * 0.92 - 1.6]) {
      g.fillStyle = "#2a2028"; g.fillRect(cx - 0.05, 2.6, 0.1, 0.5);
      g.fillStyle = "#5a3a22"; g.beginPath(); g.moveTo(cx - 0.12, 2.4); g.lineTo(cx + 0.12, 2.4); g.lineTo(cx + 0.06, 2.75); g.lineTo(cx - 0.06, 2.75); g.closePath(); g.fill();
      const gl = g.createRadialGradient(cx, 2.2, 0, cx, 2.2, 1.6); gl.addColorStop(0, "rgba(255,190,100,0.35)"); gl.addColorStop(1, "rgba(255,170,80,0)");
      g.fillStyle = gl; g.fillRect(cx - 1.6, 0.6, 3.2, 3.2);
    }
    g.restore();
    // sombra no pé da parede
    g.fillStyle = grad(g, 0, a - 0.8, 0, a, [[0, "rgba(20,14,24,0)"], [1, "rgba(20,14,24,0.5)"]]); g.fillRect(0, a - 0.8, w, 0.8);
  };
}
// a parede é ancorada pela base (y = 0): as alturas acima são medidas do TOPO do plano. Posições das tochas
// no mundo (x relativo ao centro da parede, y do chão) para as chamas:
export const TOCHAS = (w) => [w * 0.4 - 0.5, w * 0.6 + 0.5, w * 0.08 + 1.6, w * 0.92 - 1.6].map((cx) => [cx - w / 2, 7 - 2.4]);

export function coluna() {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w, 0, [[0, "#4a4048"], [0.35, "#a8988a"], [0.6, "#8a7c70"], [1, "#3a3238"]]); g.fillRect(w * 0.15, 0, w * 0.7, a);
    g.strokeStyle = "rgba(20,15,25,0.4)"; g.lineWidth = 0.03; for (let y = 0.5; y < a; y += 0.5) { g.beginPath(); g.moveTo(w * 0.15, y); g.lineTo(w * 0.85, y); g.stroke(); }
    g.fillStyle = grad(g, 0, 0, w, 0, [[0, "#3a3238"], [0.4, "#b0a092"], [1, "#2e282e"]]); g.fillRect(0, a - 0.5, w, 0.5); g.fillRect(0, 0, w, 0.45);
  };
}

export function trono() {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w, 0, [[0, "#8a5a1e"], [0.5, "#e0b23e"], [1, "#7a4a16"]]);
    g.beginPath(); g.moveTo(0.05, a); g.lineTo(0.05, 0.5); g.quadraticCurveTo(w / 2, -0.15, w - 0.05, 0.5); g.lineTo(w - 0.05, a); g.closePath(); g.fill(); g.lineWidth = 0.04; g.strokeStyle = TINTA; g.stroke();
    g.fillStyle = grad(g, 0, 0.4, 0, a, [[0, "#8e1a2a"], [1, "#5a0e18"]]);
    g.beginPath(); g.moveTo(0.22, a); g.lineTo(0.22, 0.6); g.quadraticCurveTo(w / 2, 0.12, w - 0.22, 0.6); g.lineTo(w - 0.22, a); g.closePath(); g.fill();
    g.fillStyle = "#ffe07a"; g.beginPath(); g.arc(w / 2, 0.2, 0.09, 0, Math.PI * 2); g.fill(); g.stroke();
  };
}

// frente da mesa: toalha branca caindo com barrado vermelho, pernas escuras atrás
export function mesaFrente() {
  return (g, ppm, p) => {
    const w = p.larguraM, a = p.alturaM;
    g.fillStyle = grad(g, 0, 0, w, 0, [[0, "#d8cfc0"], [0.6, "#f6efe2"], [1, "#e8dccb"]]);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(w, 0); g.lineTo(w, a * 0.62);
    for (let x = w; x >= 0; x -= w / 14) g.quadraticCurveTo(x - w / 28, a * 0.66, x - w / 14, a * 0.62);
    g.closePath(); g.fill(); g.lineWidth = 0.025; g.strokeStyle = TINTA; g.stroke();
    g.fillStyle = "#a8283a"; g.fillRect(0, a * 0.5, w, 0.07);
    g.strokeStyle = "rgba(120,100,80,0.25)"; g.lineWidth = 0.02; for (let x = w / 14; x < w; x += w / 14) { g.beginPath(); g.moveTo(x, 0.05); g.lineTo(x, a * 0.6); g.stroke(); }
    g.fillStyle = "#3a2618"; for (const x of [0.2, w - 0.32]) g.fillRect(x, a * 0.62, 0.12, a * 0.38);
  };
}

export function texturaLajotas() {
  const c = document.createElement("canvas"); c.width = 512; c.height = 512; const g = c.getContext("2d");
  g.fillStyle = "#6e6058"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
    const l = 0.85 + h(i * 7 + j) * 0.3;
    g.fillStyle = `rgb(${Math.round(128 * l)},${Math.round(112 * l)},${Math.round(100 * l)})`; g.fillRect(i * 128 + 3, j * 128 + 3, 122, 122);
  }
  for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${h(i) > 0.5 ? "255,240,220" : "30,20,20"},0.06)`; g.beginPath(); g.ellipse(h(i * 3) * 512, h(i * 5) * 512, 2 + h(i) * 6, 1 + h(i * 2) * 3, h(i * 9) * 3, 0, Math.PI * 2); g.fill(); }
  // tapete vermelho no meio? (fica para a cena)
  return c;
}

// ---------- objetos da mesa e das mãos (desenhados em pixels, escala s = px por metro) ----------
function contorno(g, s, k = 0.012) { g.lineWidth = Math.max(2, s * k); g.strokeStyle = TINTA; g.lineJoin = "round"; g.stroke(); }

export function coxa(g, x, y, s, ang = 0, mordida = 0) { // coxa de frango assada (x,y = onde a mão segura)
  g.save(); g.translate(x, y); g.rotate(ang);
  g.fillStyle = "#f2ead8"; g.beginPath(); g.roundRect(-0.015 * s, -0.02 * s, 0.09 * s, 0.04 * s, 0.02 * s); g.fill(); contorno(g, s, 0.008);
  for (const dy of [-0.025, 0.025]) { g.beginPath(); g.arc(-0.02 * s, dy * s, 0.022 * s, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.008); }
  const gr = g.createRadialGradient(0.15 * s, -0.02 * s, 0, 0.15 * s, 0, 0.11 * s); gr.addColorStop(0, "#e0904a"); gr.addColorStop(1, "#9a4a1e");
  g.fillStyle = gr; g.beginPath(); g.ellipse(0.15 * s, 0, 0.1 * s, 0.07 * s, 0, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.01);
  if (mordida > 0) { g.fillStyle = "#f6e2c8"; g.beginPath(); g.ellipse(0.24 * s, -0.01 * s, 0.035 * s * mordida, 0.05 * s * mordida, 0, 0, Math.PI * 2); g.fill(); }
  g.restore();
}
export function taca(g, x, y, s, cheia = "#6a0e2a", brilho = 0) { // taça (x,y = base da taça)
  g.save(); g.translate(x, y);
  const ouro = g.createLinearGradient(-0.06 * s, 0, 0.06 * s, 0); ouro.addColorStop(0, "#a87a20"); ouro.addColorStop(0.45, "#ffe07a"); ouro.addColorStop(1, "#946616");
  g.fillStyle = ouro;
  g.beginPath(); g.ellipse(0, 0, 0.06 * s, 0.015 * s, 0, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.008);
  g.fillRect(-0.012 * s, -0.11 * s, 0.024 * s, 0.11 * s);
  g.beginPath(); g.moveTo(-0.075 * s, -0.22 * s); g.quadraticCurveTo(-0.07 * s, -0.1 * s, 0, -0.1 * s); g.quadraticCurveTo(0.07 * s, -0.1 * s, 0.075 * s, -0.22 * s); g.closePath(); g.fill(); contorno(g, s, 0.01);
  g.fillStyle = cheia; g.beginPath(); g.ellipse(0, -0.22 * s, 0.072 * s, 0.018 * s, 0, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.006);
  if (brilho > 0) { const gl = g.createRadialGradient(0, -0.24 * s, 0, 0, -0.24 * s, 0.3 * s); gl.addColorStop(0, `rgba(120,255,120,${0.6 * brilho})`); gl.addColorStop(1, "rgba(120,255,120,0)"); g.fillStyle = gl; g.fillRect(-0.3 * s, -0.54 * s, 0.6 * s, 0.6 * s); }
  g.restore();
}
export function pao(g, x, y, s) {
  g.save(); g.translate(x, y);
  const gr = g.createLinearGradient(0, -0.08 * s, 0, 0.02 * s); gr.addColorStop(0, "#e0a050"); gr.addColorStop(1, "#9a5a22");
  g.fillStyle = gr; g.beginPath(); g.ellipse(0, -0.04 * s, 0.11 * s, 0.06 * s, 0, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.01);
  g.strokeStyle = "#f2d8a0"; g.lineWidth = s * 0.008; for (const dx of [-0.04, 0, 0.04]) { g.beginPath(); g.moveTo((dx - 0.015) * s, -0.08 * s); g.lineTo((dx + 0.015) * s, -0.03 * s); g.stroke(); }
  g.restore();
}
export function saleiro(g, x, y, s) {
  g.save(); g.translate(x, y);
  g.fillStyle = "#b9c0c6"; g.beginPath(); g.moveTo(-0.04 * s, 0); g.lineTo(-0.03 * s, -0.08 * s); g.lineTo(0.03 * s, -0.08 * s); g.lineTo(0.04 * s, 0); g.closePath(); g.fill(); contorno(g, s, 0.008);
  g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(0, -0.08 * s, 0.03 * s, 0.01 * s, 0, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.005);
  g.restore();
}
export function travessa(g, x, y, s, nCoxas = 3) { // travessa com frango
  g.save(); g.translate(x, y);
  g.fillStyle = "#c8ccd2"; g.beginPath(); g.ellipse(0, 0, 0.26 * s, 0.06 * s, 0, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.01);
  const gr = g.createRadialGradient(-0.05 * s, -0.1 * s, 0, 0, -0.06 * s, 0.18 * s); gr.addColorStop(0, "#e8a050"); gr.addColorStop(1, "#8a3e16");
  g.fillStyle = gr; g.beginPath(); g.ellipse(0, -0.06 * s, 0.16 * s, 0.09 * s, 0, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.01);
  for (let i = 0; i < nCoxas; i++) coxa(g, (-0.18 + i * 0.16) * s, -0.02 * s, s * 0.8, -0.4 + i * 0.4);
  g.restore();
}
export function uvas(g, x, y, s) {
  for (let i = 0; i < 9; i++) { const px = x + (h(i) - 0.5) * 0.1 * s, py = y - (0.02 + h(i * 3) * 0.07) * s; g.fillStyle = i % 2 ? "#6a2a7a" : "#8a3a9a"; g.beginPath(); g.arc(px, py, 0.025 * s, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.005); }
}
export function chifre(g, x0, y0, x1, y1, s) { // "chifre de unicórnio" (dente de narval): espiral branca
  const L = Math.hypot(x1 - x0, y1 - y0), a = Math.atan2(y1 - y0, x1 - x0);
  g.save(); g.translate(x0, y0); g.rotate(a);
  const gr = g.createLinearGradient(0, -0.03 * s, 0, 0.03 * s); gr.addColorStop(0, "#fffdf4"); gr.addColorStop(1, "#d8cfb8");
  g.fillStyle = gr; g.beginPath(); g.moveTo(0, -0.028 * s); g.lineTo(L, -0.003 * s); g.lineTo(L, 0.003 * s); g.lineTo(0, 0.028 * s); g.closePath(); g.fill(); contorno(g, s, 0.008);
  g.strokeStyle = "rgba(120,100,70,0.6)"; g.lineWidth = s * 0.005; for (let u = 0.04; u < 0.95; u += 0.07) { const w = 0.028 * (1 - u) * s; g.beginPath(); g.moveTo(u * L, -w); g.lineTo(u * L + 0.04 * s, w); g.stroke(); }
  g.restore();
}
export function sacoMoedas(g, x, y, s) {
  g.save(); g.translate(x, y);
  g.fillStyle = "#a8844a"; g.beginPath(); g.moveTo(-0.03 * s, -0.04 * s); g.quadraticCurveTo(-0.14 * s, 0.02 * s, -0.09 * s, 0.13 * s); g.quadraticCurveTo(0, 0.17 * s, 0.09 * s, 0.13 * s); g.quadraticCurveTo(0.14 * s, 0.02 * s, 0.03 * s, -0.04 * s); g.closePath(); g.fill(); contorno(g, s, 0.01);
  g.fillStyle = "#6a4a22"; g.fillRect(-0.04 * s, -0.05 * s, 0.08 * s, 0.02 * s);
  g.fillStyle = "#ffe07a"; g.beginPath(); g.arc(0, 0.07 * s, 0.035 * s, 0, Math.PI * 2); g.fill(); contorno(g, s, 0.006);
  g.fillStyle = "#b07a18"; g.font = `800 ${Math.round(0.045 * s)}px Montserrat`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("$", 0, 0.072 * s);
  g.restore();
}
