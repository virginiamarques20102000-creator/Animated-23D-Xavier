// Desenha cada camada (cenário ou pose do personagem) para depois ser repintada pela IA.
import { canvas, rng, ink, shape, dabs, lerp, clipTo } from "./util.js";
import { cabeca, corpoPreso, corredor, pernasLado, comLanca } from "./personagem.js";
import { porDoSol, floresta, chaoEspinhos, rioNoite, troncos, raios } from "./cenarios.js";

const W = 1080, H = 1920, PW = 1200, PH = 2134;

// ---------- cenários novos ----------
function planicie() {
  const c = canvas(1800, PH), x = c.getContext("2d"), r = rng(606);
  const g = x.createLinearGradient(0, 0, 0, 1250);
  g.addColorStop(0, "#7d8fc8"); g.addColorStop(0.5, "#f0a98e"); g.addColorStop(1, "#ffe0b0");
  x.fillStyle = g; x.fillRect(0, 0, 1800, PH);
  const s = x.createRadialGradient(1100, 1180, 10, 1100, 1180, 600);
  s.addColorStop(0, "rgba(255,248,220,1)"); s.addColorStop(0.1, "rgba(255,236,190,0.9)"); s.addColorStop(1, "rgba(255,200,150,0)");
  x.fillStyle = s; x.fillRect(0, 500, 1800, 1300);
  const morro = (y0, amp, cor, seed) => { const rr = rng(seed); const pts = [[-50, PH], [-50, y0]]; for (let i = 0; i <= 14; i++) pts.push([i * 135, y0 - Math.sin(i * 0.7 + seed) * amp - rr() * 40]); pts.push([1850, y0], [1850, PH]); shape(x, pts, cor, 2.5, { seed }); };
  morro(1150, 160, "#9d8fb6", 1); morro(1220, 90, "#8b86a8", 2);
  x.fillStyle = "rgba(255,215,185,0.4)"; x.fillRect(0, 1080, 1800, 220);
  // forte de madeira ao longe
  x.fillStyle = "#5b4a52";
  for (let i = 0; i < 30; i++) { const px = 1180 + i * 9; x.fillRect(px, 1222 - (i % 3) * 3, 7, 30); }
  x.fillRect(1176, 1206, 14, 46); x.fillRect(1440, 1206, 14, 46);
  // fumaça da chaminé
  for (let i = 0; i < 8; i++) { x.fillStyle = `rgba(240,230,230,${0.35 - i * 0.04})`; x.beginPath(); x.ellipse(1300 + i * 12, 1190 - i * 40, 14 + i * 5, 18 + i * 4, 0, 0, 7); x.fill(); }
  const gc = x.createLinearGradient(0, 1250, 0, PH);
  gc.addColorStop(0, "#d3b06a"); gc.addColorStop(0.5, "#a99550"); gc.addColorStop(1, "#6d6a38");
  x.fillStyle = gc; x.fillRect(0, 1252, 1800, PH);
  ink(x, [[0, 1254], [1800, 1250]], 3, { seed: 3, taper: false });
  for (let i = 0; i < 7000; i++) { const px = r() * 1800, py = 1254 + Math.pow(r(), 0.7) * 880, k = (py - 1254) / 880, h = 10 + k * 60 * (0.5 + r()); x.strokeStyle = ["#8f8c44", "#e8c27a", "#b59a50", "#6a6a30"][(r() * 4) | 0]; x.lineWidth = 1 + k * 2.5; x.beginPath(); x.moveTo(px, py); x.lineTo(px + (r() - 0.5) * h * 0.4, py - h); x.stroke(); }
  // trilha
  x.fillStyle = "rgba(150,110,70,0.5)"; x.beginPath(); x.moveTo(820, PH); x.lineTo(1080, PH); x.lineTo(1310, 1262); x.lineTo(1290, 1262); x.fill();
  return c;
}

function forte() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(707);
  const g = x.createLinearGradient(0, 0, 0, 1400);
  g.addColorStop(0, "#f1a38a"); g.addColorStop(1, "#ffe1b4");
  x.fillStyle = g; x.fillRect(0, 0, PW, PH);
  const s = x.createRadialGradient(900, 700, 10, 900, 700, 600);
  s.addColorStop(0, "rgba(255,250,225,1)"); s.addColorStop(0.15, "rgba(255,236,190,0.8)"); s.addColorStop(1, "rgba(255,200,150,0)");
  x.fillStyle = s; x.fillRect(0, 0, PW, 1500);
  // paliçada de troncos pontudos
  for (let i = 0; i < 16; i++) {
    const px = i * 80 - 20, top = 600 + r() * 60;
    shape(x, [[px, PH], [px, top + 40], [px + 36, top], [px + 72, top + 40], [px + 72, PH]], i % 2 ? "#8a5f4a" : "#7a5242", 4, { seed: i });
    x.fillStyle = "rgba(255,190,140,0.35)"; x.fillRect(px + 46, top + 40, 22, PH);
    for (let k = 0; k < 10; k++) { const yy = top + 80 + r() * 1300; ink(x, [[px + 10, yy], [px + 30, yy + 6]], 2, { seed: k, alpha: 0.6 }); }
  }
  x.fillStyle = "rgba(255,220,190,0.25)"; x.fillRect(0, 0, PW, PH);
  return c;
}

// ---------- luz aplicada no personagem (igual ao teste anterior) ----------
function iluminar(cc, luz) {
  const tmp = canvas(W, H), tx = tmp.getContext("2d");
  const cx = cc.getContext("2d");
  if (luz.mult || luz.grad) {
    tx.drawImage(cc, 0, 0);
    tx.globalCompositeOperation = "multiply";
    if (luz.mult) { tx.fillStyle = luz.mult; tx.fillRect(0, 0, W, H); }
    if (luz.grad) { tx.fillStyle = luz.grad(tx); tx.fillRect(0, 0, W, H); }
    tx.globalCompositeOperation = "destination-in"; tx.drawImage(cc, 0, 0);
    cx.clearRect(0, 0, W, H); cx.drawImage(tmp, 0, 0);
  }
  if (luz.borda) {
    tx.globalCompositeOperation = "source-over"; tx.clearRect(0, 0, W, H); tx.drawImage(cc, 0, 0);
    tx.globalCompositeOperation = "source-in"; tx.fillStyle = luz.borda; tx.fillRect(0, 0, W, H);
    tx.globalCompositeOperation = "destination-out"; tx.drawImage(cc, luz.dx, luz.dy);
    cx.save(); cx.globalCompositeOperation = "source-atop"; cx.filter = "blur(2.5px)"; cx.globalAlpha = 0.8; cx.drawImage(tmp, 0, 0); cx.restore();
  }
}
const grad = (a, b, x0 = 0, x1 = W) => (c) => { const g = c.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, a); g.addColorStop(1, b); return g; };
export const LUZ = {
  sol: { mult: "#ffe2d2", borda: "rgba(255,220,160,0.75)", dx: -5, dy: 3, grad: grad("#d9b6c8", "#ffffff", 200, 1000) },
  solClose: { mult: "#fff0e6", borda: "rgba(255,220,160,0.7)", dx: -8, dy: 3, grad: grad("#ecd6df", "#ffffff") },
  dia: { mult: "#fff3e4", borda: "rgba(255,236,200,0.7)", dx: 5, dy: 5, grad: grad("#ffffff", "#c8c0e0") },
  noite: { mult: "#8494d6", borda: "rgba(190,210,255,0.8)", dx: 5, dy: 6, grad: (c) => { const g = c.createLinearGradient(200, 0, 800, 0); g.addColorStop(0, "#ffffff"); g.addColorStop(0.55, "#ffffff"); g.addColorStop(1, "#ffc8a0"); return g; } },
  aurora: { mult: "#ffe8d6", borda: "rgba(255,230,180,0.8)", dx: -7, dy: 4, grad: grad("#dcc4d4", "#ffffff") },
};

function personagem(desenho, luz) {
  const cc = canvas(W, H), cx = cc.getContext("2d");
  cx.save(); desenho(cx); cx.restore();
  iluminar(cc, luz);
  return cc;
}

// ---------- lista de camadas ----------
export const CAMADAS = {};
const bg = (nome, fn) => (CAMADAS[nome] = fn);
const ch = (nome, luz, fn) => (CAMADAS[nome] = () => personagem(fn, LUZ[luz]));

bg("bg_sol", () => { const c = canvas(PW, PH), x = c.getContext("2d"); x.drawImage(porDoSol(), -50, 0, 1300, PH); return c; });
bg("bg_flo", () => { const c = canvas(2160, 1920), x = c.getContext("2d"); x.drawImage(floresta(), 0, 0); raios(x, 1500, -200, Math.PI * 0.64, 7, 2100, "rgba(255,236,190,A)", 0.35, rng(5), 100); return c; });
bg("bg_chao", () => { const c = canvas(2400, 700), x = c.getContext("2d"); x.drawImage(chaoEspinhos(), 0, 0); return c; });
bg("bg_rio", () => { const c = canvas(PW, PH), x = c.getContext("2d"); x.drawImage(rioNoite(), -50, 0, 1300, PH); return c; });
bg("tr_rio", () => troncos());
bg("bg_plan", () => planicie());
bg("bg_forte", () => forte());

ch("c1_a", "sol", (c) => { c.translate(600, 660); c.scale(1.02, 1.02); corpoPreso(c, 0); cabeca(c, { lookX: -0.9, brow: -0.45, eye: 0.32 }); });
ch("c1_b", "sol", (c) => { c.translate(600, 660); c.scale(1.02, 1.02); corpoPreso(c, 0); cabeca(c, { lookX: -0.9, brow: -0.45, eye: 0.32, blink: 1 }); });
const close = (c, p, corpo = "preso", y = 860, s = 2.45) => { c.translate(540, y); c.scale(s, s); if (corpo === "preso") { corpoPreso(c, 0); cabeca(c, p); } else corredor(c, 0.0, p); };
ch("c2_a", "solClose", (c) => close(c, { eye: 0.32, lookY: 0.9, brow: 0.35, lookX: -0.15 }));
ch("c2_b", "solClose", (c) => close(c, { eye: 0.42, lookY: 0, brow: 0.35, mouth: 0.12, lookX: -0.15 }));
ch("c2_c", "solClose", (c) => close(c, { eye: 1.15, brow: 1, mouth: 0.55, sweat: 1, lookY: -0.2 }));
for (let k = 0; k < 28; k++) ch(`c3_${k}`, "dia", (c) => { c.translate(560, 1470); c.scale(0.95, 0.95); pernasLado(c, (k / 12) * Math.PI * 2 * 1.7); });
for (let k = 0; k < 30; k++) { const f = (k / 12) * Math.PI * 2 * 1.6; ch(`c4_${k}`, "dia", (c) => { c.translate(540, 640); c.scale(1.12, 1.12); corredor(c, f, { brow: -0.7, eye: 0.5, mouth: 0.35 + 0.15 * Math.sin(f * 2) }); }); }
ch("c5_a", "dia", (c) => close(c, { eye: 0.45, brow: -0.45, mouth: 0.5, blood: 1 }, "corre", 820, 2.3));
ch("c5_b", "dia", (c) => close(c, { eye: 0.45, brow: -0.45, mouth: 0.22, blood: 1 }, "corre", 820, 2.3));
ch("c6_a", "dia", (c) => close(c, { eye: 0.6, brow: 0.7, mouth: 0.25, blood: 1, lookX: -1 }, "corre", 820, 2.3));
ch("c6_b", "dia", (c) => close(c, { eye: 0.6, brow: 0.7, mouth: 0.25, blood: 1, lookX: -1, blink: 1 }, "corre", 820, 2.3));
ch("c7_a", "dia", (c) => { c.translate(560, 640); c.scale(1.0, 1.0); comLanca(c, { brow: -1, eye: 0.38, mouth: 0.3, blood: 1 }); });
ch("c7_b", "dia", (c) => { c.translate(560, 640); c.scale(1.0, 1.0); comLanca(c, { brow: -1, eye: 0.5, mouth: 0.8, blood: 1 }); });
const rio = (p) => (c) => { c.translate(470, 1170); c.scale(1.25, 1.25); cabeca(c, { wet: true, neck: false, brow: -0.35, eye: 0.42, ...p }); };
ch("c8_a", "noite", rio({ lookX: 0 }));
ch("c8_b", "noite", rio({ lookX: 0.95 }));
ch("c8_c", "noite", rio({ lookX: 0.95, blink: 1 }));
ch("c10_a", "aurora", (c) => close(c, { eye: 0.3, brow: 0.3, blood: 0 }, "corre", 860, 2.3));
ch("c10_b", "aurora", (c) => close(c, { eye: 0.34, brow: 0.45, smile: 1 }, "corre", 860, 2.3));
