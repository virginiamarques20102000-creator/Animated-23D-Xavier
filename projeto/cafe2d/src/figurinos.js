// Figurinos do vídeo do café (1727): sargento português, soldado francês, esposa do governador.
// Rosto normal e sério (sem bochecha rosada), contornos e olhos como nas referências.
import { estrela } from "./boneco.js";
const TINTA = "#121118";
function tricornio(g, cx, cy, R, P, cor, borda) {
  g.save(); g.translate(cx, cy - R * 0.72 + P.chapeuY); g.rotate(P.chapeuRot);
  const w = R * 1.18, h = R * 0.62;
  g.fillStyle = cor; g.beginPath();
  g.moveTo(-w, R * 0.12); g.quadraticCurveTo(-w * 0.75, -h * 0.55, -w * 0.32, -h * 0.85); g.quadraticCurveTo(0, -h * 1.05, w * 0.32, -h * 0.85);
  g.quadraticCurveTo(w * 0.75, -h * 0.55, w, R * 0.12); g.quadraticCurveTo(0, R * 0.32, -w, R * 0.12); g.closePath(); g.fill();
  g.lineWidth = 9.5; g.strokeStyle = TINTA; g.stroke();
  g.strokeStyle = borda; g.lineWidth = 6; g.beginPath(); g.moveTo(-w * 0.9, R * 0.08); g.quadraticCurveTo(0, R * 0.25, w * 0.9, R * 0.08); g.stroke();
  // laço (cocarde)
  g.fillStyle = borda; g.beginPath(); g.arc(-w * 0.45, -h * 0.15, R * 0.11, 0, Math.PI * 2); g.fill(); g.lineWidth = 3; g.strokeStyle = TINTA; g.stroke();
  g.restore();
}
function casaco(cor, punho, botao) {
  return (g, cx, topo, base, w) => {
    g.fillStyle = punho; g.fillRect(cx - 18, topo - 20, 36, base - topo + 40);           // frente (colete)
    g.fillStyle = botao; for (let y = topo + 30; y < base - 20; y += 32) { g.beginPath(); g.arc(cx + 26, y, 6, 0, Math.PI * 2); g.fill(); g.beginPath(); g.arc(cx - 26, y, 6, 0, Math.PI * 2); g.fill(); }
    g.strokeStyle = "rgba(0,0,0,0.25)"; g.lineWidth = 3; g.beginPath(); g.moveTo(cx - 20, topo); g.lineTo(cx - 20, base + 10); g.moveTo(cx + 20, topo); g.lineTo(cx + 20, base + 10); g.stroke();
    g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(cx - w, base - 46, w * 2, 16);
  };
}
const gravata = (g, cx, y) => { g.fillStyle = "#f4f1ea"; g.beginPath(); g.moveTo(cx - 26, y - 6); g.lineTo(cx + 26, y - 6); g.lineTo(cx + 8, y + 34); g.lineTo(cx - 8, y + 34); g.closePath(); g.fill(); g.lineWidth = 7; g.strokeStyle = TINTA; g.stroke(); };
const bigode = (g, fx, fy, R) => { g.fillStyle = "#2a1d14"; g.beginPath(); g.ellipse(fx - R * 0.12, fy + R * 0.25, R * 0.14, R * 0.05, -0.25, 0, Math.PI * 2); g.ellipse(fx + R * 0.12, fy + R * 0.25, R * 0.14, R * 0.05, 0.25, 0, Math.PI * 2); g.fill(); };

export const PALHETA = {
  corpo: "#24406e", listras: "rgba(0,0,30,0.12)", membro: "#3a3540",
  detalhes: casaco("#b8322b", "#b8322b", "#e2b84a"), pescoco: gravata, rosto: bigode,
  chapeu: (g, cx, cy, R, P) => { if (!P.semChapeu) tricornio(g, cx, cy, R, P, "#1f1d24", "#d7b04a"); },
};
export const FRANCES = {
  corpo: "#e6e2d6", listras: "rgba(0,0,0,0.06)", membro: "#3a3540",
  detalhes: casaco("#2c4f9a", "#2c4f9a", "#d9c26a"), pescoco: gravata, rosto: null,
  chapeu: (g, cx, cy, R, P) => tricornio(g, cx, cy, R, P, "#1f1d24", "#f2efe6"),
};
export const ESPOSA = {
  corpo: "#c45a6e", listras: "rgba(255,255,255,0.1)", membro: "#3a3540",
  detalhes: (g, cx, topo, base, w) => { g.fillStyle = "#f2e6d8"; g.fillRect(cx - 30, topo - 10, 60, 40); g.fillStyle = "#8e2f45"; g.beginPath(); g.arc(cx, topo + 60, 9, 0, Math.PI * 2); g.fill(); },
  pescoco: (g, cx, y) => { g.fillStyle = "#f6f1e6"; for (let i = -2; i <= 2; i++) { g.beginPath(); g.arc(cx + i * 14, y + 12 + Math.abs(i) * -3, 6, 0, Math.PI * 2); g.fill(); g.lineWidth = 2; g.strokeStyle = TINTA; g.stroke(); } },
  rosto: (g, fx, fy, R, ex) => { // cílios
    g.strokeStyle = TINTA; g.lineWidth = 3.5; for (const s of [-1, 1]) for (let k = 0; k < 3; k++) { const x = fx + s * ex + s * (R * 0.06 + k * R * 0.05), y = fy - R * 0.2; g.beginPath(); g.moveTo(x, y + 4); g.lineTo(x + s * 8, y - 6); g.stroke(); }
    g.fillStyle = "#a23a4c"; g.beginPath(); g.ellipse(fx, fy + R * 0.4, R * 0.07, R * 0.035, 0, 0, Math.PI * 2); g.fill();
  },
  chapeu: (g, cx, cy, R, P) => { // penteado alto empoado da época
    g.fillStyle = "#e9e4da"; g.lineWidth = 9.5; g.strokeStyle = TINTA;
    g.beginPath(); g.ellipse(cx, cy - R * 0.95, R * 0.62, R * 0.55, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    g.beginPath(); g.arc(cx, cy - R * 0.1, R * 1.02, Math.PI * 1.08, Math.PI * 1.92); g.lineTo(cx + R * 0.6, cy - R * 0.55); g.quadraticCurveTo(cx, cy - R * 0.8, cx - R * 0.6, cy - R * 0.55); g.closePath(); g.fill(); g.stroke();
    for (const s of [-1, 1]) { g.beginPath(); g.arc(cx + s * R * 0.98, cy - R * 0.05, R * 0.17, 0, Math.PI * 2); g.fill(); g.stroke(); }
    g.fillStyle = "#4a6fb0"; g.beginPath(); g.ellipse(cx + R * 0.45, cy - R * 1.3, R * 0.16, R * 0.09, 0.5, 0, Math.PI * 2); g.fill(); g.lineWidth = 3; g.stroke();
  },
  saia: (g, cx, hipY) => { // saia rodada até a canela
    const gr = g.createLinearGradient(cx - 150, 0, cx + 150, 0); gr.addColorStop(0, "#d46c80"); gr.addColorStop(1, "#a9485c");
    g.fillStyle = gr; g.beginPath(); g.moveTo(cx - 62, hipY - 30); g.quadraticCurveTo(cx - 150, hipY + 120, cx - 165, hipY + 250);
    g.quadraticCurveTo(cx, hipY + 285, cx + 165, hipY + 250); g.quadraticCurveTo(cx + 150, hipY + 120, cx + 62, hipY - 30); g.closePath(); g.fill();
    g.lineWidth = 10.5; g.strokeStyle = TINTA; g.stroke();
    g.strokeStyle = "rgba(255,255,255,0.35)"; g.lineWidth = 4; for (const k of [-0.5, 0, 0.5]) { g.beginPath(); g.moveTo(cx + k * 60, hipY); g.quadraticCurveTo(cx + k * 110, hipY + 140, cx + k * 150, hipY + 255); g.stroke(); }
  },
};
