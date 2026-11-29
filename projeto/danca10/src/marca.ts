// Foto de perfil (#perfil, 1600x1600) e capa do canal (#capa / #capa_sem, 2560x1440). Estilo medieval da thumbnail.
import { glow, puff, hash, drawAct, Cam } from "../../medieval2d/src/engine";
import type { Outfit } from "../../medieval2d/src/toon";
const modo = location.hash.slice(1) || "perfil";
const W = modo.startsWith("perfil") ? 1600 : 2560, H = modo.startsWith("perfil") ? 1600 : 1440;
for (const el of [document.documentElement, document.body]) { el.style.width = W + "px"; el.style.height = H + "px"; } const raiz = document.getElementById("raiz")!; raiz.style.width = W + "px"; raiz.style.height = H + "px"; raiz.dataset.duration = "1";
const cv = document.createElement("canvas"); cv.width = W; cv.height = H; raiz.appendChild(cv); const g = cv.getContext("2d")!;
const TINTA = "#140a0a", FONTE = '"DejaVu Serif", serif';
const img = (s: string) => new Promise<HTMLImageElement>((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = s; });
const brasas = (n: number, y0 = 0, y1 = 1) => { for (let i = 0; i < n; i++) { const x = hash(i * 1.3) * W, y = H * (y0 + hash(i * 2.7) * (y1 - y0)), r = 2 + hash(i * 4.1) * 6; glow(g, x, y, r * 5, "rgba(255,190,80,1)", 0.8); g.fillStyle = "#fff0c0"; g.beginPath(); g.arc(x, y, r * 0.6, 0, 7); g.fill(); } };
/** coroa torta dourada com pedras, contorno preto grosso, inclinada */
const coroa = (cx: number, cy: number, s: number, ang = -0.22) => {
  g.save(); g.translate(cx, cy); g.rotate(ang); g.lineJoin = "round";
  const ouro = g.createLinearGradient(-s, -s, s, s * 0.4); ouro.addColorStop(0, "#fff0a0"); ouro.addColorStop(0.35, "#f6c440"); ouro.addColorStop(0.7, "#c88a18"); ouro.addColorStop(1, "#8a5a10");
  const pts: [number, number][] = [[-s, s * 0.35], [-s, -s * 0.35], [-s * 0.62, -s * 0.05], [-s * 0.45, -s * 0.72], [-s * 0.15, -s * 0.12], [s * 0.05, -s * 0.95], [s * 0.25, -s * 0.12], [s * 0.55, -s * 0.66], [s * 0.7, -s * 0.02], [s * 1.02, -s * 0.42], [s * 1.0, s * 0.35]];
  g.beginPath(); pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath();
  g.shadowColor = "rgba(0,0,0,0.55)"; g.shadowBlur = s * 0.12; g.shadowOffsetY = s * 0.06; g.fillStyle = ouro; g.fill(); g.shadowColor = "transparent";
  g.lineWidth = s * 0.075; g.strokeStyle = TINTA; g.stroke();
  // faixa da base com pedras
  g.beginPath(); g.moveTo(-s, s * 0.08); g.lineTo(s, s * 0.08); g.lineTo(s, s * 0.35); g.lineTo(-s, s * 0.35); g.closePath(); g.fillStyle = "#d89a28"; g.fill(); g.lineWidth = s * 0.05; g.stroke();
  for (const [x, c] of [[-0.62, "#c0182a"], [0, "#1a5ad0"], [0.62, "#18904a"]] as [number, string][]) { const gr = g.createRadialGradient(x * s - s * 0.04, s * 0.18, 0, x * s, s * 0.215, s * 0.13); gr.addColorStop(0, "#ffffff"); gr.addColorStop(0.3, c); gr.addColorStop(1, "#000000"); g.fillStyle = gr; g.beginPath(); g.ellipse(x * s, s * 0.215, s * 0.12, s * 0.1, 0, 0, 7); g.fill(); g.lineWidth = s * 0.035; g.stroke(); }
  for (const [x, y] of [[-0.45, -0.72], [0.05, -0.95], [0.55, -0.66], [1.02, -0.42], [-1, -0.35]]) { g.fillStyle = "#ffe680"; g.beginPath(); g.arc(x * s, y * s, s * 0.085, 0, 7); g.fill(); g.lineWidth = s * 0.035; g.stroke(); }
  // brilhos
  g.strokeStyle = "rgba(255,255,230,0.75)"; g.lineWidth = s * 0.03; g.beginPath(); g.moveTo(-s * 0.85, -s * 0.2); g.lineTo(-s * 0.7, s * 0.0); g.moveTo(-s * 0.3, -s * 0.4); g.lineTo(-s * 0.2, -s * 0.2); g.stroke();
  g.restore();
};
const escudo = (cx: number, cy: number, s: number) => {
  g.save(); g.translate(cx, cy); g.beginPath(); g.moveTo(-s, -s); g.lineTo(s, -s); g.lineTo(s, s * 0.15); g.quadraticCurveTo(s * 0.9, s * 0.85, 0, s * 1.25); g.quadraticCurveTo(-s * 0.9, s * 0.85, -s, s * 0.15); g.closePath();
  const gr = g.createLinearGradient(0, -s, 0, s * 1.2); gr.addColorStop(0, "#9a1a24"); gr.addColorStop(1, "#4a0a12"); g.fillStyle = gr; g.fill(); g.lineWidth = s * 0.07; g.strokeStyle = "#e0b040"; g.stroke(); g.lineWidth = s * 0.03; g.strokeStyle = TINTA; g.stroke();
  g.restore();
};

const fundoPerfil = (c1: string, c2: string, c3: string) => { const gr = g.createRadialGradient(W / 2, H * 0.42, 50, W / 2, H / 2, W * 0.75); gr.addColorStop(0, c1); gr.addColorStop(0.5, c2); gr.addColorStop(1, c3); g.fillStyle = gr; g.fillRect(0, 0, W, H); };
const vinheta = () => { const vg = g.createRadialGradient(W / 2, H / 2, W * 0.3, W / 2, H / 2, W * 0.72); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.65)"); g.fillStyle = vg; g.fillRect(0, 0, W, H); };
const boneco = (o: Outfit, z: number, y: number, f: any) => { g.save(); g.translate(W / 2 - 960, H / 2 - 540); drawAct(g, { x: 0, y: 1.3, z: 0, fov: 40 } as Cam, { o, id: 7, x: 0, y, z, f: { mode: "stand", ...f }, shadow: 0 }); g.restore(); };
async function perfilExtra() {
  if (modo === "perfil_rei") {
    fundoPerfil("#e8a030", "#8a1a20", "#1a0608"); for (let i = 0; i < 12; i++) puff(g, hash(i) * W, H * (0.75 + hash(i * 3) * 0.3), 220, [40, 10, 14], 0.5);
    glow(g, W / 2, H * 0.4, W * 0.45, "rgba(255,220,140,1)", 0.55);
    boneco({ jacket: "#9a2230", pants: "#7a1a28", boots: "#3a2220", hat: "crown", hair: "#5a3a22", beard: "#6a4026", moustache: "#5a3620", dress: "#8a1a28", buttons: "#e0b23e", scarf: "#f6f2ea", belt: "#e0b23e" }, 1.55, -0.35, { expr: "grin", look: 0.35, headTilt: 12, facing: 1, wave: undefined });
    brasas(60, 0, 0.9); vinheta();
  } else if (modo === "perfil_monge") {
    fundoPerfil("#c88a40", "#4a2a1a", "#0e0806"); glow(g, W * 0.68, H * 0.62, W * 0.4, "rgba(255,190,100,1)", 0.7);
    boneco({ jacket: "#5a4030", pants: "#5a4030", boots: "#2a1e16", dress: "#5a4030", hat: "hood", cap: "#4a3424", beard: "#8a7a6a", moustache: "#8a7a6a", belt: "#e8dcc0" }, 1.6, -0.4, { expr: "smile", look: 0.4, headTilt: 6, prop: ["book", 0] });
    g.fillStyle = "#f6efdc"; g.fillRect(W * 0.66, H * 0.66, 34, 120); g.fillStyle = "#ffd25a"; g.beginPath(); g.ellipse(W * 0.66 + 17, H * 0.66 - 22, 16, 30, 0, 0, 7); g.fill(); glow(g, W * 0.66 + 17, H * 0.66 - 22, 160, "rgba(255,200,100,1)", 0.8);
    brasas(30, 0, 0.8); vinheta();
  } else if (modo === "perfil_elmo") {
    fundoPerfil("#c02a1a", "#5a0a10", "#0a0406"); for (let i = 0; i < 14; i++) puff(g, hash(i) * W, H * (0.7 + hash(i * 3) * 0.35), 240, [20, 6, 8], 0.55);
    g.save(); g.translate(W / 2, H * 0.5); const s = W * 0.3; g.lineJoin = "round";
    const aco = g.createLinearGradient(-s, 0, s, 0); aco.addColorStop(0, "#3a4048"); aco.addColorStop(0.3, "#c8d0d8"); aco.addColorStop(0.5, "#f4f8fa"); aco.addColorStop(0.75, "#8a929c"); aco.addColorStop(1, "#2a3038");
    g.beginPath(); g.moveTo(-s * 0.85, -s * 1.0); g.quadraticCurveTo(0, -s * 1.2, s * 0.85, -s * 1.0); g.lineTo(s * 0.95, s * 0.75); g.quadraticCurveTo(0, s * 1.05, -s * 0.95, s * 0.75); g.closePath();
    g.shadowColor = "rgba(0,0,0,0.6)"; g.shadowBlur = 60; g.fillStyle = aco; g.fill(); g.shadowColor = "transparent"; g.lineWidth = s * 0.06; g.strokeStyle = TINTA; g.stroke();
    g.fillStyle = "#14080a"; g.fillRect(-s * 0.8, -s * 0.22, s * 1.6, s * 0.16); g.fillRect(-s * 0.06, -s * 0.22, s * 0.12, s * 0.9); g.strokeRect(-s * 0.8, -s * 0.22, s * 1.6, s * 0.16);
    for (const x of [-0.42, 0.42]) { glow(g, x * s, -s * 0.14, s * 0.35, "rgba(255,40,20,1)", 0.95); g.fillStyle = "#ffd0a0"; g.beginPath(); g.ellipse(x * s, -s * 0.14, s * 0.09, s * 0.035, 0, 0, 7); g.fill(); }
    g.fillStyle = "#e0b040"; g.strokeStyle = TINTA; g.lineWidth = s * 0.03; g.beginPath(); g.rect(-s * 0.9, -s * 0.48, s * 1.8, s * 0.09); g.fill(); g.stroke();
    for (let i = 0; i < 5; i++) for (const k of [-1, 1]) { g.fillStyle = "#14080a"; g.beginPath(); g.arc(k * s * (0.2 + i * 0.13), s * 0.35 + i * s * 0.04, s * 0.025, 0, 7); g.fill(); }
    g.strokeStyle = "rgba(255,255,255,0.7)"; g.lineWidth = s * 0.04; g.beginPath(); g.moveTo(-s * 0.5, -s * 0.9); g.quadraticCurveTo(-s * 0.62, -s * 0.2, -s * 0.55, s * 0.5); g.stroke();
    g.restore(); brasas(70, 0, 0.95); vinheta();
  }
}
async function montar() {
  if (modo.startsWith("perfil_")) { await document.fonts.ready; await perfilExtra(); return; }
  await document.fonts.ready;
  if (modo === "perfil") {
    const gr = g.createRadialGradient(W / 2, H * 0.45, 50, W / 2, H / 2, W * 0.75); gr.addColorStop(0, "#d8481a"); gr.addColorStop(0.45, "#6a1014"); gr.addColorStop(1, "#14060a"); g.fillStyle = gr; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 16; i++) puff(g, hash(i) * W, H * (0.65 + hash(i * 3) * 0.4), 200 + hash(i * 5) * 200, [30, 10, 12], 0.5);
    // silhueta do castelo embaixo
    g.fillStyle = "#14060a"; g.beginPath(); g.moveTo(0, H); g.lineTo(0, H * 0.84); for (let x = 0; x <= W; x += 80) { const t = (x / 80) % 2 ? 0 : 30; g.lineTo(x, H * 0.84 - t); g.lineTo(x + 40, H * 0.84 - t); } g.lineTo(W, H); g.fill();
    for (const [x, h] of [[0.18, 0.3], [0.82, 0.3], [0.5, 0.22]]) { g.fillRect(W * x - 70, H * (0.84 - h), 140, H * h); g.beginPath(); g.moveTo(W * x - 95, H * (0.84 - h)); g.lineTo(W * x, H * (0.84 - h - 0.13)); g.lineTo(W * x + 95, H * (0.84 - h)); g.fill(); }
    escudo(W / 2, H * 0.42, W * 0.27); glow(g, W / 2, H * 0.4, W * 0.42, "rgba(255,200,110,1)", 0.45); coroa(W / 2, H * 0.43, W * 0.24); brasas(70, 0, 0.9);
    const vg = g.createRadialGradient(W / 2, H / 2, W * 0.3, W / 2, H / 2, W * 0.72); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.6)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
  } else {
    const fundo = await img("placas/022_b.jpg"); const k = (W / fundo.width) * 1.06, w = fundo.width * k, h = fundo.height * k; g.drawImage(fundo, (W - w) / 2, H * 0.5 - h * 0.52, w, h);
    let gr = g.createLinearGradient(0, 0, 0, H * 0.62); gr.addColorStop(0, "#4a0a1a"); gr.addColorStop(0.4, "#c0281a"); gr.addColorStop(0.8, "#ff8a2a"); gr.addColorStop(1, "#ffd080");
    g.globalCompositeOperation = "multiply"; g.fillStyle = gr; g.fillRect(0, 0, W, H * 0.62); gr = g.createLinearGradient(0, H * 0.5, 0, H); gr.addColorStop(0, "rgba(200,70,30,0.75)"); gr.addColorStop(1, "rgba(30,6,8,0.95)"); g.fillStyle = gr; g.fillRect(0, H * 0.5, W, H * 0.5); g.globalCompositeOperation = "source-over";
    glow(g, W / 2, H * 0.48, W * 0.35, "rgba(255,220,140,1)", 0.5);
    for (let i = 0; i < 30; i++) puff(g, hash(i) * W, H * (0.08 + hash(i * 3) * 0.25), 150 + hash(i * 5) * 200, [70, 20, 24], 0.35);
    brasas(120, 0, 0.95);
    // faixa escura central para o texto (área segura 1546x423)
    gr = g.createLinearGradient(0, H / 2 - 260, 0, H / 2 + 260); gr.addColorStop(0, "rgba(10,4,6,0)"); gr.addColorStop(0.3, "rgba(10,4,6,0.6)"); gr.addColorStop(0.7, "rgba(10,4,6,0.6)"); gr.addColorStop(1, "rgba(10,4,6,0)"); g.fillStyle = gr; g.fillRect(0, H / 2 - 260, W, 520);
    if (modo === "capa") {
      coroa(W / 2, H / 2 - 135, 72, -0.18);
      g.textAlign = "center"; g.textBaseline = "middle"; g.lineJoin = "round";
      g.font = `bold 140px ${FONTE}`; g.lineWidth = 18; g.strokeStyle = TINTA; g.strokeText("THE CROOKED CROWN", W / 2, H / 2 + 10);
      const og = g.createLinearGradient(0, H / 2 - 120, 0, H / 2 + 30); og.addColorStop(0, "#fff0a0"); og.addColorStop(0.5, "#f6c440"); og.addColorStop(1, "#c88a18"); g.fillStyle = og; g.fillText("THE CROOKED CROWN", W / 2, H / 2 + 10);
      g.font = `italic bold 58px ${FONTE}`; g.lineWidth = 10; g.strokeText("Dark & strange stories from the Middle Ages", W / 2, H / 2 + 130); g.fillStyle = "#f4ead6"; g.fillText("Dark & strange stories from the Middle Ages", W / 2, H / 2 + 130);
    }
  }
}
(window as any).__hf = { buildReady: { cena: montar() } };
