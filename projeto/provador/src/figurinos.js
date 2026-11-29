// Figurinos do "Provador de veneno": o rei (manto vermelho com arminho, coroa, barba) e o provador (túnica, gorro).
// Rosto normal e sério, contorno preto grosso (como nos bonecos aprovados do café).
import { estrela } from "./boneco.js";
const TINTA = "#121118";

export const REI = {
  corpo: "#9a2230", listras: "rgba(255,255,255,0.05)", membro: "#4a2a30",
  detalhes: (g, cx, topo, base, w) => {
    // faixa de arminho no meio e cinto de ouro
    g.fillStyle = "#f4f0e6"; g.fillRect(cx - 22, topo - 20, 44, base - topo + 40);
    g.fillStyle = TINTA; for (let y = topo + 20; y < base; y += 34) { g.beginPath(); g.ellipse(cx + ((y / 34) % 2 ? -7 : 7), y, 4, 7, 0, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = "#e0b23e"; g.fillRect(cx - w, base - 70, w * 2, 18);
    g.fillStyle = "#b8322b"; g.beginPath(); g.arc(cx, base - 61, 10, 0, Math.PI * 2); g.fill();
  },
  pescoco: (g, cx, y) => { // gola de arminho
    g.fillStyle = "#f4f0e6"; g.beginPath(); g.ellipse(cx, y + 10, 86, 30, 0, 0, Math.PI * 2); g.fill(); g.lineWidth = 8; g.strokeStyle = TINTA; g.stroke();
    g.fillStyle = TINTA; for (const dx of [-50, -18, 18, 50]) { g.beginPath(); g.ellipse(cx + dx, y + 14, 4, 7, 0, 0, Math.PI * 2); g.fill(); }
  },
  rosto: (g, fx, fy, R) => { // bigode e barba castanha
    g.fillStyle = "#5a3a22"; g.strokeStyle = TINTA; g.lineWidth = 6;
    g.beginPath(); g.moveTo(fx - R * 0.52, fy + R * 0.32); g.quadraticCurveTo(fx - R * 0.5, fy + R * 0.95, fx, fy + R * 1.02);
    g.quadraticCurveTo(fx + R * 0.5, fy + R * 0.95, fx + R * 0.52, fy + R * 0.32); g.quadraticCurveTo(fx + R * 0.3, fy + R * 0.62, fx, fy + R * 0.62);
    g.quadraticCurveTo(fx - R * 0.3, fy + R * 0.62, fx - R * 0.52, fy + R * 0.32); g.closePath(); g.fill(); g.stroke();
    g.beginPath(); g.ellipse(fx - R * 0.13, fy + R * 0.26, R * 0.16, R * 0.06, -0.25, 0, Math.PI * 2); g.ellipse(fx + R * 0.13, fy + R * 0.26, R * 0.16, R * 0.06, 0.25, 0, Math.PI * 2); g.fill();
  },
  chapeu: (g, cx, cy, R, P) => { // coroa de ouro com pedras
    g.save(); g.translate(cx, cy - R * 0.78 + P.chapeuY); g.rotate(P.chapeuRot);
    const w = R * 0.72, h = R * 0.55;
    const gr = g.createLinearGradient(-w, 0, w, 0); gr.addColorStop(0, "#c8901e"); gr.addColorStop(0.45, "#ffe07a"); gr.addColorStop(1, "#b07a18");
    g.fillStyle = gr; g.beginPath(); g.moveTo(-w, R * 0.12);
    for (let k = 0; k <= 4; k++) { const x = -w + (k / 4) * 2 * w; g.lineTo(x, -h + (k % 2 ? h * 0.35 : 0)); if (k < 4) g.lineTo(x + w / 4, -h * 0.25); }
    g.lineTo(w, R * 0.12); g.closePath(); g.fill(); g.lineWidth = 8; g.strokeStyle = TINTA; g.stroke();
    for (let k = 0; k <= 4; k += 2) { const x = -w + (k / 4) * 2 * w; g.fillStyle = "#ffe07a"; g.beginPath(); g.arc(x, -h, R * 0.08, 0, Math.PI * 2); g.fill(); g.lineWidth = 4; g.stroke(); }
    for (const [x, c] of [[-w * 0.5, "#c0283a"], [0, "#2a6fd0"], [w * 0.5, "#2a9a4a"]]) { g.fillStyle = c; g.beginPath(); g.arc(x, -R * 0.02, R * 0.08, 0, Math.PI * 2); g.fill(); g.lineWidth = 3.5; g.stroke(); }
    g.restore();
  },
  saia: (g, cx, hipY) => { // manto longo até o chão
    const gr = g.createLinearGradient(cx - 150, 0, cx + 150, 0); gr.addColorStop(0, "#b02a3a"); gr.addColorStop(1, "#6e1620");
    g.fillStyle = gr; g.beginPath(); g.moveTo(cx - 64, hipY - 40); g.quadraticCurveTo(cx - 120, hipY + 140, cx - 140, hipY + 318);
    g.lineTo(cx + 140, hipY + 318); g.quadraticCurveTo(cx + 120, hipY + 140, cx + 64, hipY - 40); g.closePath(); g.fill();
    g.lineWidth = 10.5; g.strokeStyle = TINTA; g.stroke();
    g.fillStyle = "#f4f0e6"; g.fillRect(cx - 140, hipY + 290, 280, 28); g.strokeRect(cx - 140, hipY + 290, 280, 28);
  },
};

export const PROVADOR = {
  corpo: "#8a6440", listras: "rgba(60,35,15,0.16)", membro: "#3f3a33",
  detalhes: (g, cx, topo, base, w) => {
    g.fillStyle = "#c9b48a"; g.fillRect(cx - w, base - 62, w * 2, 14);                  // cinto de corda
    g.fillStyle = "#6a4a2a"; g.beginPath(); g.moveTo(cx - 34, topo - 10); g.lineTo(cx, topo + 50); g.lineTo(cx + 34, topo - 10); g.closePath(); g.fill(); // decote
    g.strokeStyle = "#c9b48a"; g.lineWidth = 4; g.beginPath(); g.moveTo(cx - 14, topo + 14); g.lineTo(cx + 14, topo + 28); g.moveTo(cx + 14, topo + 14); g.lineTo(cx - 14, topo + 28); g.stroke();
  },
  pescoco: () => {},
  rosto: null,
  chapeu: (g, cx, cy, R, P) => { // gorro mole verde caído para trás
    if (P.semChapeu) return;
    g.save(); g.translate(cx, cy - R * 0.55 + P.chapeuY); g.rotate(P.chapeuRot);
    g.fillStyle = "#4f6b3a"; g.beginPath(); g.moveTo(-R * 1.02, R * 0.12); g.quadraticCurveTo(-R * 0.9, -R * 0.8, R * 0.1, -R * 0.7);
    g.quadraticCurveTo(R * 0.9, -R * 0.62, R * 1.35, -R * 0.05); g.quadraticCurveTo(R * 1.2, R * 0.1, R * 1.0, R * 0.02); g.quadraticCurveTo(R * 0.6, R * 0.06, R * 1.02, R * 0.12);
    g.quadraticCurveTo(0, R * 0.32, -R * 1.02, R * 0.12); g.closePath(); g.fill(); g.lineWidth = 9.5; g.strokeStyle = TINTA; g.stroke();
    g.fillStyle = "#6f8a4a"; g.fillRect(-R * 1.0, -R * 0.02, R * 2.0, R * 0.16); g.lineWidth = 5; g.strokeRect(-R * 1.0, -R * 0.02, R * 2.0, R * 0.16);
    g.restore();
  },
};
export { estrela };
