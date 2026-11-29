// Figurinos de Canudos (1893–1897). Mesmo boneco aprovado (cabeça branca, rosto normal e sério, contorno grosso).
import { desenharQuepe } from "./boneco.js";
const TINTA = "#121118";
const h = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const nada = () => {};
const cinto = (cor = "#4a3320", fivela = "#c9a43a") => (g, cx, topo, base, w) => { g.fillStyle = cor; g.fillRect(cx - w, base - 50, w * 2, 18); g.fillStyle = fivela; g.fillRect(cx - 10, base - 50, 20, 18); };
const botoes = (g, cx, topo, base, cor = "#c9b14a") => { g.fillStyle = cor; for (let y = topo + 40; y < base - 50; y += 38) { g.beginPath(); g.arc(cx, y, 6.5, 0, 7); g.fill(); } };
const golaV = (g, cx, y, cor = "#e8dcc4") => { g.fillStyle = cor; g.beginPath(); g.moveTo(cx - 30, y - 6); g.lineTo(cx + 30, y - 6); g.lineTo(cx, y + 36); g.closePath(); g.fill(); g.lineWidth = 5; g.strokeStyle = TINTA; g.stroke(); };

function bigode(cor, tam = 1) { return (g, fx, fy, R) => { g.fillStyle = cor; g.beginPath(); g.ellipse(fx - R * 0.12 * tam, fy + R * 0.25, R * 0.15 * tam, R * 0.055 * tam, -0.22, 0, 7); g.ellipse(fx + R * 0.12 * tam, fy + R * 0.25, R * 0.15 * tam, R * 0.055 * tam, 0.22, 0, 7); g.fill(); }; }
// barba só no terço de baixo (elipse em 0,86·R), bigode separado: olhos e bochechas à mostra
function barba(cor, comprida = 0) {
  return (g, fx, fy, R) => {
    g.fillStyle = cor; g.beginPath();
    g.moveTo(fx - R * 0.62, fy + R * 0.12); g.quadraticCurveTo(fx - R * 0.6, fy + R * (0.75 + comprida), fx, fy + R * (0.95 + comprida * 1.6));
    g.quadraticCurveTo(fx + R * 0.6, fy + R * (0.75 + comprida), fx + R * 0.62, fy + R * 0.12);
    g.quadraticCurveTo(fx + R * 0.35, fy + R * 0.52, fx, fy + R * 0.56); g.quadraticCurveTo(fx - R * 0.35, fy + R * 0.52, fx - R * 0.62, fy + R * 0.12); g.closePath(); g.fill();
    g.lineWidth = 6; g.strokeStyle = TINTA; g.stroke();
    g.strokeStyle = "rgba(255,255,255,0.18)"; g.lineWidth = 3; for (let k = -2; k <= 2; k++) { g.beginPath(); g.moveTo(fx + k * R * 0.14, fy + R * 0.6); g.lineTo(fx + k * R * 0.12, fy + R * (0.8 + comprida)); g.stroke(); }
    bigode(cor, 1.05)(g, fx, fy, R);
    // boca por cima da barba (fica visível)
    g.strokeStyle = TINTA; g.lineWidth = 5; g.beginPath(); g.moveTo(fx - R * 0.08, fy + R * 0.4); g.lineTo(fx + R * 0.08, fy + R * 0.4); g.stroke();
  };
}
// chapéu de couro do vaqueiro (meia-lua simples, sem enfeite de cangaceiro)
function chapeuCouro(cor = "#7a4a22", aba = "#5a3418") {
  return (g, cx, cy, R, P) => {
    if (P.semChapeu) return;
    g.save(); g.translate(cx, cy - R * 0.62 + P.chapeuY); g.rotate(P.chapeuRot);
    const w = R * 1.18, hh = R * 0.6;
    g.fillStyle = aba; g.beginPath(); g.ellipse(0, R * 0.12, w, R * 0.16, 0, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = TINTA; g.stroke();
    const gr = g.createLinearGradient(0, -hh, 0, R * 0.1); gr.addColorStop(0, cor); gr.addColorStop(1, aba);
    g.fillStyle = gr; g.beginPath(); g.moveTo(-w * 0.72, R * 0.1); g.quadraticCurveTo(-w * 0.62, -hh, 0, -hh * 1.05); g.quadraticCurveTo(w * 0.62, -hh, w * 0.72, R * 0.1); g.closePath(); g.fill(); g.stroke();
    g.strokeStyle = "rgba(255,220,170,0.4)"; g.lineWidth = 3; g.beginPath(); g.moveTo(-w * 0.6, -R * 0.02); g.quadraticCurveTo(0, -R * 0.12, w * 0.6, -R * 0.02); g.stroke();
    g.restore();
  };
}
function chapeuPalha(cor = "#d8bf7a") {
  return (g, cx, cy, R, P) => {
    if (P.semChapeu) return;
    g.save(); g.translate(cx, cy - R * 0.66 + P.chapeuY); g.rotate(P.chapeuRot);
    g.fillStyle = cor; g.beginPath(); g.ellipse(0, R * 0.12, R * 1.25, R * 0.17, 0, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = TINTA; g.stroke();
    g.beginPath(); g.moveTo(-R * 0.62, R * 0.1); g.lineTo(-R * 0.55, -R * 0.42); g.quadraticCurveTo(0, -R * 0.55, R * 0.55, -R * 0.42); g.lineTo(R * 0.62, R * 0.1); g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#6a3a22"; g.fillRect(-R * 0.6, -R * 0.06, R * 1.2, R * 0.12);
    g.restore();
  };
}
function cartola(cor = "#1d1b22") {
  return (g, cx, cy, R, P) => {
    if (P.semChapeu) return;
    g.save(); g.translate(cx, cy - R * 0.72 + P.chapeuY); g.rotate(P.chapeuRot);
    g.fillStyle = cor; g.beginPath(); g.ellipse(0, R * 0.12, R * 0.95, R * 0.13, 0, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = TINTA; g.stroke();
    g.fillRect(-R * 0.55, -R * 0.85, R * 1.1, R * 0.98); g.strokeRect(-R * 0.55, -R * 0.85, R * 1.1, R * 0.98);
    g.fillStyle = "#5a2a2a"; g.fillRect(-R * 0.55, -R * 0.05, R * 1.1, R * 0.12);
    g.restore();
  };
}
function cocoBowler(cor = "#2a2522") {
  return (g, cx, cy, R, P) => {
    if (P.semChapeu) return;
    g.save(); g.translate(cx, cy - R * 0.68 + P.chapeuY); g.rotate(P.chapeuRot);
    g.fillStyle = cor; g.beginPath(); g.ellipse(0, R * 0.12, R * 1.0, R * 0.14, 0, 0, 7); g.fill(); g.lineWidth = 6; g.strokeStyle = TINTA; g.stroke();
    g.beginPath(); g.arc(0, R * 0.1, R * 0.62, Math.PI, 0); g.closePath(); g.fill(); g.stroke();
    g.restore();
  };
}
// cabelo comprido caindo dos lados da cabeça (Conselheiro)
function cabeloLongo(cor) {
  return (g, cx, cy, R, P) => {
    g.fillStyle = cor;
    g.beginPath(); g.arc(cx, cy, R * 1.03, Math.PI * 1.02, Math.PI * 1.98); g.quadraticCurveTo(cx + R * 0.4, cy - R * 0.7, cx, cy - R * 0.72); g.quadraticCurveTo(cx - R * 0.4, cy - R * 0.7, cx - R * 1.03, cy - R * 0.03); g.closePath(); g.fill();
    g.lineWidth = 9; g.strokeStyle = TINTA; g.stroke();
    for (const s of [-1, 1]) { g.fillStyle = cor; g.beginPath(); g.moveTo(cx + s * R * 0.98, cy - R * 0.3); g.quadraticCurveTo(cx + s * R * 1.18, cy + R * 0.4, cx + s * R * 0.92, cy + R * 1.05); g.lineTo(cx + s * R * 0.72, cy + R * 0.5); g.closePath(); g.fill(); g.lineWidth = 8; g.stroke(); }
  };
}
function lenco(cor) {
  return (g, cx, cy, R, P) => {
    g.fillStyle = cor; g.beginPath(); g.arc(cx, cy - R * 0.05, R * 1.06, Math.PI * 1.05, Math.PI * 1.95); g.quadraticCurveTo(cx, cy - R * 0.5, cx - R * 1.03, cy - R * 0.25); g.closePath(); g.fill();
    g.lineWidth = 9; g.strokeStyle = TINTA; g.stroke();
    g.strokeStyle = "rgba(255,255,255,0.3)"; g.lineWidth = 4; for (let k = 0; k < 4; k++) { g.beginPath(); g.arc(cx, cy - R * 0.05, R * (0.75 + k * 0.08), Math.PI * 1.2, Math.PI * 1.8); g.stroke(); }
    g.fillStyle = cor; g.beginPath(); g.moveTo(cx + R * 0.9, cy - R * 0.2); g.lineTo(cx + R * 1.25, cy + R * 0.25); g.lineTo(cx + R * 0.95, cy + R * 0.25); g.closePath(); g.fill(); g.lineWidth = 6; g.strokeStyle = TINTA; g.stroke();
  };
}
function saiaLonga(c1, c2, comp = 250) {
  return (g, cx, hipY) => {
    const gr = g.createLinearGradient(cx - 150, 0, cx + 150, 0); gr.addColorStop(0, c1); gr.addColorStop(1, c2);
    g.fillStyle = gr; g.beginPath(); g.moveTo(cx - 62, hipY - 30); g.quadraticCurveTo(cx - 120, hipY + 120, cx - 128, hipY + comp);
    g.quadraticCurveTo(cx, hipY + comp + 25, cx + 128, hipY + comp); g.quadraticCurveTo(cx + 120, hipY + 120, cx + 62, hipY - 30); g.closePath(); g.fill();
    g.lineWidth = 10.5; g.strokeStyle = TINTA; g.stroke();
    g.strokeStyle = "rgba(0,0,0,0.15)"; g.lineWidth = 4; for (const k of [-0.5, 0, 0.5]) { g.beginPath(); g.moveTo(cx + k * 50, hipY); g.quadraticCurveTo(cx + k * 90, hipY + 140, cx + k * 115, hipY + comp + 5); g.stroke(); }
  };
}
const dragonas = (g, cx, topo, w) => { g.fillStyle = "#d9b44a"; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(cx + s * w * 0.42, topo + 8, 30, 12, 0, 0, 7); g.fill(); g.lineWidth = 4; g.strokeStyle = TINTA; g.stroke(); } };

export const CONSELHEIRO = {
  corpo: "#2e4f86", listras: "rgba(0,0,30,0.12)", membro: "#4a3a30",
  detalhes: (g, cx, topo, base, w) => { g.fillStyle = "#3a2a1e"; g.fillRect(cx - w, base - 70, w * 2, 10); },
  pescoco: nada, rosto: barba("#3a332e", 0.35), chapeu: cabeloLongo("#3a332e"),
  saia: saiaLonga("#36588f", "#24406e", 285),
};
export const SERTANEJO = (n = 0) => ({
  corpo: ["#d8c8a2", "#c9b28a", "#e2d6bc", "#b89a72"][n % 4], listras: "rgba(90,70,40,0.12)", membro: ["#5a4a3a", "#4a4440", "#6a5640"][n % 3],
  detalhes: cinto("#4e3420", "#8a6a3a"), pescoco: (g, cx, y) => golaV(g, cx, y, "#efe6d2"),
  rosto: n % 3 === 0 ? bigode("#2a1d14") : n % 3 === 1 ? barba("#3a2a20") : null,
  chapeu: n % 2 ? chapeuCouro() : chapeuPalha(),
});
export const SERTANEJA = (n = 0) => ({
  corpo: ["#c46a4a", "#d8b85a", "#7a9a6a", "#b85a6a"][n % 4], listras: "rgba(255,255,255,0.08)", membro: "#4a3a32",
  detalhes: (g, cx, topo) => { g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(cx - 40, topo - 6, 80, 22); },
  pescoco: nada, rosto: null, chapeu: lenco(["#e8e0cc", "#c8463a", "#3e6a9a", "#e8c25a"][n % 4]),
  saia: saiaLonga(["#7a5a42", "#5a6a8a", "#8a4a3a", "#6a5a4a"][n % 4], ["#5a3e2c", "#3e4a66", "#6a3426", "#4a3e32"][n % 4], 240),
});
export const CRIANCA = (n = 0) => ({ ...SERTANEJO(n + 2), chapeu: n % 2 ? chapeuPalha("#e0c88a") : nada, rosto: null, escala: 0.62 });
export const IDOSO = { ...SERTANEJO(2), corpo: "#cfc6b4", rosto: barba("#e8e4dc", 0.15), chapeu: chapeuPalha("#c8b070") };
export const SOLDADO = (n = 0) => ({
  corpo: "#2c4672", listras: "rgba(0,0,30,0.12)", membro: "#2a2c38",
  detalhes: (g, cx, topo, base, w) => { cinto("#e8e2d0", "#c9a43a")(g, cx, topo, base, w); botoes(g, cx, topo, base); g.save(); g.translate(cx, (topo + base) / 2); g.rotate(-0.6); g.fillStyle = "#e8e2d0"; g.fillRect(-w, -7, w * 2, 14); g.restore(); },
  pescoco: (g, cx, y) => { g.fillStyle = "#b8322b"; g.fillRect(cx - 34, y - 8, 68, 16); g.lineWidth = 4; g.strokeStyle = TINTA; g.strokeRect(cx - 34, y - 8, 68, 16); },
  rosto: n % 3 === 0 ? bigode("#2a1d14") : null,
  chapeu: (g, cx, cy, R, P) => { if (!P.semChapeu) desenharQuepe(g, cx, cy - R * 0.7 + P.chapeuY, R, P.chapeuRot, "#2c4672"); },
});
const oficial = (rosto, faixa) => ({
  ...SOLDADO(1), corpo: "#22385e",
  detalhes: (g, cx, topo, base, w) => { cinto("#2a2420", "#d9b44a")(g, cx, topo, base, w); botoes(g, cx, topo, base, "#e8c25a"); dragonas(g, cx, topo, w); if (faixa) { g.save(); g.translate(cx, (topo + base) / 2 + 10); g.rotate(0.55); g.fillStyle = faixa; g.fillRect(-w, -12, w * 2, 24); g.restore(); } },
  rosto, chapeu: (g, cx, cy, R, P) => { if (!P.semChapeu) { desenharQuepe(g, cx, cy - R * 0.7 + P.chapeuY, R, P.chapeuRot, "#22385e"); g.strokeStyle = "#e8c25a"; g.lineWidth = 5; g.beginPath(); g.moveTo(cx - R * 0.66, cy - R * 0.58 + P.chapeuY); g.lineTo(cx + R * 0.66, cy - R * 0.58 + P.chapeuY); g.stroke(); } },
});
export const FEBRONIO = oficial(bigode("#2a1d14", 1.2), null);
export const MOREIRA = oficial((g, fx, fy, R) => { bigode("#1e1610", 1.35)(g, fx, fy, R); g.fillStyle = "#1e1610"; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(fx + s * R * 0.8, fy + R * 0.12, R * 0.05, R * 0.16, 0, 0, 7); g.fill(); } }, "#b8322b");
export const ARTUR = oficial(barba("#9a958c", 0.05), "#e8c25a");
export const POLITICO = (n = 0) => ({
  corpo: n % 2 ? "#2a2830" : "#3a3a44", listras: "rgba(255,255,255,0.04)", membro: "#22222a",
  detalhes: (g, cx, topo, base, w) => { g.fillStyle = "#f2eee4"; g.beginPath(); g.moveTo(cx - 26, topo - 10); g.lineTo(cx + 26, topo - 10); g.lineTo(cx, topo + 90); g.closePath(); g.fill(); g.fillStyle = "#7a1e2a"; g.fillRect(cx - 7, topo + 6, 14, 60); if (n % 2 === 0) { g.strokeStyle = "#d9b44a"; g.lineWidth = 3; g.beginPath(); g.moveTo(cx + 20, topo + 110); g.quadraticCurveTo(cx + 40, topo + 140, cx + 60, topo + 115); g.stroke(); } },
  pescoco: nada, rosto: n % 3 === 2 ? barba("#4a3a30", 0.1) : bigode(n % 2 ? "#2a1d14" : "#6a6058", 1.15),
  chapeu: n % 3 === 1 ? cartola() : n % 3 === 2 ? cocoBowler() : nada,
});
export const CORONEL = { corpo: "#efe8d8", listras: "rgba(0,0,0,0.05)", membro: "#d8d0bc", detalhes: (g, cx, topo, base, w) => { botoes(g, cx, topo, base, "#7a6a4a"); cinto("#3a2a1e", "#d9b44a")(g, cx, topo, base, w); }, pescoco: (g, cx, y) => { g.fillStyle = "#2a2430"; g.beginPath(); g.moveTo(cx - 20, y); g.lineTo(cx + 20, y); g.lineTo(cx, y + 26); g.closePath(); g.fill(); }, rosto: bigode("#4a3a2a", 1.3), chapeu: chapeuPalha("#e8dcb4") };
export const AUTORIDADE = { ...POLITICO(1), corpo: "#5a5652", chapeu: cocoBowler("#3a3430"), rosto: bigode("#3a2a20", 1.1) };
export const EUCLIDES = { ...POLITICO(0), corpo: "#5a4636", rosto: bigode("#1e1610", 1.25), chapeu: (g, cx, cy, R) => { g.fillStyle = "#1e1610"; g.beginPath(); g.arc(cx, cy, R * 1.02, Math.PI * 1.08, Math.PI * 1.92); g.quadraticCurveTo(cx, cy - R * 0.7, cx - R * 0.98, cy - R * 0.3); g.closePath(); g.fill(); g.lineWidth = 8; g.strokeStyle = TINTA; g.stroke(); } };
export const VARIANTES = { SERTANEJO, SERTANEJA, CRIANCA, SOLDADO, POLITICO };
