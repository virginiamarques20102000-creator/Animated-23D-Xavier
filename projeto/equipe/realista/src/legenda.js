// Legenda estilo referência: UMA palavra por vez, pequena, itálico, azul-claro com contorno escuro, no meio-baixo da tela.
export function legenda(g, txt, o = {}) {
  if (!txt) return;
  const x = o.x ?? 540, y = o.y ?? 1440, tam = o.tam ?? 64;
  g.save(); g.font = `italic 800 ${tam}px "DejaVu Sans", Arial, sans-serif`; g.textAlign = "center"; g.textBaseline = "middle";
  g.lineJoin = "round"; g.lineWidth = tam * 0.16; g.strokeStyle = "rgba(10,30,70,0.95)"; g.strokeText(txt, x, y);
  g.shadowColor = "rgba(120,200,255,0.9)"; g.shadowBlur = tam * 0.25;
  const gr = g.createLinearGradient(0, y - tam / 2, 0, y + tam / 2); gr.addColorStop(0, "#f2fbff"); gr.addColorStop(1, "#9fd8ff");
  g.fillStyle = gr; g.fillText(txt, x, y); g.restore();
}
