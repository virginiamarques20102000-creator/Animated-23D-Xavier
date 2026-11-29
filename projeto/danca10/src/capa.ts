// Capa (thumbnail) no estilo ilustração dramática: personagem grande no centro, multidões dos lados,
// céu vermelho, fumaça, brasas, estandartes. Fundo = placa 3D da praça ao entardecer.
import { Cam, VW, VH, P, drawAct, glow, puff, post, hash } from "../../medieval2d/src/engine";
import type { Outfit } from "../../medieval2d/src/toon";
const raiz = document.getElementById("raiz")!; raiz.dataset.duration = "1";
const cv = document.createElement("canvas"); cv.width = VW; cv.height = VH; raiz.appendChild(cv); const g = cv.getContext("2d")!;
const TROF: Outfit = { jacket: "#9a2a3e", pants: "#9a2a3e", boots: "#c0202a", hat: "lenco", cap: "#f4eee2", hair: "#6a3a1e", dress: "#9a2a3e", belt: "#e0b870" };
const ROUPAS = ["#6a5040", "#4a5a7a", "#8a6a2a", "#6a2a2a", "#2e5a3a", "#8a5a3a", "#5a3a6a", "#9a4a1a", "#3a4a3a", "#7a2a2a"];
const pessoa = (i: number): Outfit => { const j = ROUPAS[i % 10]; return i % 3 === 1 ? { jacket: j, pants: j, boots: "#2a2018", hat: "hood", cap: ["#efe8da", "#d8cfbe"][i % 2], dress: j } : { jacket: j, pants: "#3a3028", boots: "#2a2018", hat: i % 2 ? "hair" : "hood", hair: ["#3a2a1e", "#6a4a2a", "#2a2420"][i % 3], cap: ["#5a6a3a", "#7a3a2a", "#4a4a6a"][i % 3], beard: i % 4 === 0 ? "#3a2a1e" : undefined, moustache: i % 5 === 2 ? "#3a2a1e" : undefined }; };
const img = (s: string) => new Promise<HTMLImageElement>((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = s; });
const estandarte = (x: number, y: number, h: number, w: number, ang: number, cor: string) => { g.save(); g.translate(x, y); g.rotate(ang); g.strokeStyle = "#2a1a10"; g.lineWidth = 10; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -h); g.stroke();
  g.fillStyle = cor; g.strokeStyle = "#1a0e0a"; g.lineWidth = 7; g.beginPath(); g.moveTo(4, -h); g.bezierCurveTo(w * 0.4, -h - 20, w * 0.7, -h + 20, w, -h + 6); g.lineTo(w * 0.85, -h + w * 0.55); g.lineTo(w, -h + w * 1.1); g.bezierCurveTo(w * 0.6, -h + w * 1.05, w * 0.3, -h + w * 1.2, 4, -h + w * 1.1); g.closePath(); g.fill(); g.stroke();
  g.fillStyle = "#f0c040"; const cx = w * 0.5, cy = -h + w * 0.55, s = w * 0.2; g.beginPath(); g.moveTo(cx - s, cy + s * 0.5); g.lineTo(cx - s, cy - s * 0.3); g.lineTo(cx - s * 0.5, cy); g.lineTo(cx, cy - s * 0.6); g.lineTo(cx + s * 0.5, cy); g.lineTo(cx + s, cy - s * 0.3); g.lineTo(cx + s, cy + s * 0.5); g.closePath(); g.fill(); g.restore(); };
async function montar() {
  await document.fonts.ready;
  const fundo = await img("placas/022_b.jpg");
  const k = (VW / fundo.width) * 1.15, w = fundo.width * k, h = fundo.height * k; g.drawImage(fundo, (VW - w) / 2, VH * 0.5 - h * 0.55, w, h);
  // céu de pôr do sol: multiplica o céu claro da placa por vermelho e laranja
  let gr = g.createLinearGradient(0, 0, 0, VH * 0.6); gr.addColorStop(0, "#5a0a1a"); gr.addColorStop(0.4, "#c8281a"); gr.addColorStop(0.8, "#ff8a2a"); gr.addColorStop(1, "#ffd080");
  g.globalCompositeOperation = "multiply"; g.fillStyle = gr; g.fillRect(0, 0, VW, VH * 0.62); g.globalCompositeOperation = "source-over";
  glow(g, VW * 0.5, VH * 0.5, VW * 0.4, "rgba(255,220,140,1)", 0.55);
  for (let i = 0; i < 22; i++) puff(g, hash(i) * VW, VH * (0.06 + hash(i * 3) * 0.28), 110 + hash(i * 5) * 150, [70, 20, 24], 0.42);
  for (let i = 0; i < 26; i++) puff(g, (i / 26) * VW, VH * (0.5 + hash(i * 3) * 0.06), 70 + hash(i * 5) * 90, [60, 28, 28], 0.5);
  // chão da praça (pedra) com perspectiva
  gr = g.createLinearGradient(0, VH * 0.56, 0, VH); gr.addColorStop(0, "#5a3a2a"); gr.addColorStop(1, "#2a1410"); g.fillStyle = gr; g.fillRect(0, VH * 0.56, VW, VH * 0.44);
  g.strokeStyle = "rgba(20,8,6,0.35)"; g.lineWidth = 2; for (let j = 0; j < 14; j++) { const y = VH * 0.56 + Math.pow(j / 14, 1.8) * VH * 0.44; g.beginPath(); g.moveTo(0, y); g.lineTo(VW, y); g.stroke(); } for (let i = -20; i <= 20; i++) { g.beginPath(); g.moveTo(VW / 2 + i * 30, VH * 0.56); g.lineTo(VW / 2 + i * 260, VH); g.stroke(); }
  glow(g, VW / 2, VH * 0.75, VW * 0.5, "rgba(255,140,60,1)", 0.25);
  // estandartes medievais
  estandarte(170, 560, 420, 190, -0.12, "#b8202a"); estandarte(420, 600, 380, 150, 0.08, "#2a4a8a"); estandarte(1500, 600, 380, 150, -0.08, "#b8202a"); estandarte(1720, 560, 430, 190, 0.12, "#e0a020");
  const cam: Cam = { x: 0, y: 1.45, z: 0, fov: 44 };
  // multidão dos dois lados (fundo menor, frente maior), todos dançando e gritando
  const exps = ["shout", "shock", "fear", "shout", "shock", "pained"] as any[];
  const lista: [number, number, number][] = [];
  for (let i = 0; i < 44; i++) { const lado = i % 2 ? 1 : -1, z = 8 + hash(i * 7) * 8, x = lado * (1.8 + hash(i * 3) * 5.2); lista.push([x, z, i]); }
  for (let i = 0; i < 10; i++) { const lado = i % 2 ? 1 : -1; lista.push([lado * (1.6 + (i >> 1) * 0.62), 4.0 + (i >> 1) * 0.7, 60 + i]); }
  for (let i = 0; i < 4; i++) { const lado = i % 2 ? 1 : -1; lista.push([lado * (1.45 + (i >> 1) * 0.9), 2.7 + (i >> 1) * 0.5, 80 + i]); }
  lista.sort((a, b) => b[1] - a[1]);
  for (const [x, z, i] of lista) drawAct(g, cam, { o: pessoa(i), id: 300 + i, x, z, f: { mode: "stroll", phase: hash(i), expr: exps[i % 6], wave: hash(i + 1) < 0.6 ? 0.6 + 0.4 * hash(i + 2) : undefined, armB: (hash(i + 3) - 0.5) * 1.6, tilt: (hash(i + 4) - 0.5) * 16, headTilt: (hash(i + 5) - 0.5) * 18, look: -Math.sign(x) * 0.5, prop: i % 7 === 3 ? ["torch", 1] as any : undefined }, shadow: 0 });
  for (let i = 0; i < 6; i++) { const [sx, sy, s] = P(cam, (i % 2 ? 1 : -1) * (2.6 + i * 0.6), 2.2, 8 + i); glow(g, sx, sy, 0.9 * s, "rgba(255,170,60,1)", 0.5); }
  // a protagonista, grande, braços para cima, luz de fogo por trás
  glow(g, VW / 2, VH * 0.4, 640, "rgba(255,210,130,1)", 0.75);
  drawAct(g, cam, { o: TROF, id: 1, x: 0, y: 0.22, z: 2.5, f: { mode: "stroll", phase: 0.25, expr: "shock", wave: 1, armB: -1, tilt: -5, headTilt: 8, look: 0 }, shadow: 0 });
  // brasas
  for (let i = 0; i < 90; i++) { const x = hash(i * 1.3) * VW, y = hash(i * 2.7) * VH * 0.8, r = 2 + hash(i * 4.1) * 5; glow(g, x, y, r * 4, "rgba(255,190,80,1)", 0.8); g.fillStyle = "#fff0c0"; g.beginPath(); g.arc(x, y, r * 0.6, 0, 7); g.fill(); }
  // acabamento: contraste, vinheta quente
  g.globalCompositeOperation = "soft-light"; g.fillStyle = "rgba(255,140,60,0.35)"; g.fillRect(0, 0, VW, VH); g.globalCompositeOperation = "source-over";
  post(g, 0, 0.55);
}
(window as any).__hf = { buildReady: { cena: montar() } };
