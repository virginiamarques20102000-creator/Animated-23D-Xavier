// HUD de jogo (coração + barra de energia em blocos) e legenda no estilo da referência
// (azul, itálico, negrito, contorno branco e brilho).
export function coracao(g, x, y, s, cor = "#ff4a3a") {
  const m = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"];
  g.fillStyle = "rgba(0,0,0,0.35)"; m.forEach((l, j) => [...l].forEach((c, i) => c === "1" && g.fillRect(x + i * s + 3, y + j * s + 3, s, s)));
  g.fillStyle = cor; m.forEach((l, j) => [...l].forEach((c, i) => c === "1" && g.fillRect(x + i * s, y + j * s, s, s)));
  g.fillStyle = "rgba(255,255,255,0.6)"; g.fillRect(x + s, y + s, s, s);
}
export function barra(g, x, y, w, h, n, cheios, piscaUltimo = 0, cor = "#33d04a") {
  g.fillStyle = "#101418"; g.fillRect(x - 8, y - 8, w + 16, h + 16);
  g.fillStyle = "#f0f0f0"; g.fillRect(x - 5, y - 5, w + 10, h + 10);
  g.fillStyle = "#101418"; g.fillRect(x - 2, y - 2, w + 4, h + 4);
  const bw = (w - (n - 1) * 6) / n;
  for (let i = 0; i < n; i++) {
    let c = i < Math.floor(cheios) ? cor : "#3a2a2a";
    if (i === Math.floor(cheios) && piscaUltimo > 0) c = piscaUltimo > 0.5 ? "#ffffff" : cor;
    g.fillStyle = c; g.fillRect(x + i * (bw + 6), y, bw, h);
    if (c === cor) { g.fillStyle = "rgba(255,255,255,0.3)"; g.fillRect(x + i * (bw + 6), y, bw, h * 0.25); }
  }
}
export function legenda(g, txt, cx, y, tam = 64) {
  g.save();
  g.font = `italic 900 ${tam}px "DejaVu Sans", sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  g.lineJoin = "round";
  g.shadowColor = "rgba(120,190,255,0.9)"; g.shadowBlur = 18;
  g.strokeStyle = "#ffffff"; g.lineWidth = tam * 0.2; g.strokeText(txt, cx, y);
  g.shadowBlur = 0;
  const gr = g.createLinearGradient(0, y - tam / 2, 0, y + tam / 2); gr.addColorStop(0, "#7cc4ff"); gr.addColorStop(1, "#2a6cff");
  g.fillStyle = gr; g.fillText(txt, cx, y);
  g.restore();
}
