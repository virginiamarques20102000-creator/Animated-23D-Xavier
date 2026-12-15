// Camadas da história de Dom Sebastião (cenários e poses) desenhadas por código para a IA repintar.
import { canvas, rng, ink, shape, lerp, clipTo, dabs } from "./util.js";
import { raios } from "./cenarios.js";
import { bustoR, nobre, soldado, estandarte, cavaleiro, canhao, galeao, coroa } from "./rei.js";

const W = 1080, H = 1920, PW = 1200, PH = 2134;
function ceu(x, w, h, cores, y1 = h) {
  const g = x.createLinearGradient(0, 0, 0, y1);
  cores.forEach((c, i) => g.addColorStop(i / (cores.length - 1), c));
  x.fillStyle = g; x.fillRect(0, 0, w, h);
}
function sol(x, cx, cy, r, cor = "255,246,214") {
  const s = x.createRadialGradient(cx, cy, 10, cx, cy, r);
  s.addColorStop(0, `rgba(${cor},1)`); s.addColorStop(0.12, `rgba(${cor},0.9)`); s.addColorStop(1, `rgba(${cor},0)`);
  x.fillStyle = s; x.fillRect(cx - r, cy - r, r * 2, r * 2);
}
// uma faixa de dunas: crista ondulada, lado iluminado e lado na sombra
function duna(x, w, y0, amp, claro, escuro, seed, n = 5, h = 2400) {
  const r = rng(seed), pts = [[-60, h], [-60, y0]];
  const picos = [];
  for (let i = 0; i <= n; i++) { const px = (i / n) * (w + 120) - 60, py = y0 - amp * (0.4 + r() * 0.6) * (i % 2 ? 1 : 0.35); pts.push([px, py]); picos.push([px, py]); }
  pts.push([w + 60, y0], [w + 60, h]);
  shape(x, pts, claro, 2.8, { seed });
  // sombra: do pico para baixo, à esquerda de cada crista
  x.save(); clipTo(x, pts); x.fillStyle = escuro;
  for (let i = 1; i < picos.length; i++) {
    const [px, py] = picos[i]; if (i % 2 === 0) continue;
    x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px - 60, py + amp * 0.6, px - 220 - r() * 120, y0 + amp * 0.9); x.lineTo(picos[i - 1][0], y0 + amp); x.lineTo(picos[i - 1][0], picos[i - 1][1]); x.closePath(); x.fill();
    ink(x, [[px, py], [px - 50, py + amp * 0.45], [px - 200, y0 + amp * 0.85]], 2.2, { seed: seed + i });
  }
  // ondulações do vento na areia
  for (let i = 0; i < 40; i++) { const px = r() * w, py = y0 + r() * (h - y0) * 0.6; ink(x, [[px, py], [px + 40, py - 6], [px + 90, py]], 1.6, { seed: i, alpha: 0.35 }); }
  x.restore();
}
function dunasPadrao(x, w, h, y, pal) {
  duna(x, w, y, 140, pal[0], pal[1], 11, 6, h);
  duna(x, w, y + 190, 220, pal[2], pal[3], 12, 5, h);
  duna(x, w, y + 470, 300, pal[4], pal[5], 13, 4, h);
}
const AREIA = ["#e9c48f", "#d4a271", "#e7b67a", "#c98c5c", "#e2a86c", "#b87748"];
const AREIA_PDS = ["#e7a585", "#b9787a", "#df9670", "#a66468", "#d48760", "#8f5258"];
const AREIA_NOITE = ["#5a6a9c", "#3e4b7a", "#4f5d90", "#343f6c", "#465284", "#2c355e"];


// ---------- peças ----------
function arcos(x, w, h, cor, escuro, r) {
  // salão de pedra: colunas e arcos góticos
  x.fillStyle = cor; x.fillRect(0, 0, w, h);
  for (let i = 0; i < 4; i++) {
    const cx = (i + 0.5) * w / 4;
    shape(x, [[cx - 90, 1500], [cx - 90, 600], [cx - 60, 420], [cx, 340], [cx + 60, 420], [cx + 90, 600], [cx + 90, 1500]], escuro, 3, { seed: 50 + i });
  }
  for (let i = 0; i < 80; i++) { const px = r() * w, py = r() * 1400; ink(x, [[px, py], [px + 60, py]], 1.6, { seed: i, alpha: 0.3 }); }
}
function janelaLuz(x, cx, cy, w, h, cor = "255,226,170") {
  shape(x, [[cx - w / 2, cy + h / 2], [cx - w / 2, cy - h / 2 + w / 2], [cx, cy - h / 2], [cx + w / 2, cy - h / 2 + w / 2], [cx + w / 2, cy + h / 2]], `rgb(${cor})`, 4, { seed: cx });
  ink(x, [[cx, cy - h / 2], [cx, cy + h / 2]], 3, { seed: cx + 1 }); ink(x, [[cx - w / 2, cy], [cx + w / 2, cy]], 3, { seed: cx + 2 });
}
function trono(x, cx, cy, s) {
  x.save(); x.translate(cx, cy); x.scale(s, s);
  shape(x, [[-160, 0], [-160, -520], [-120, -600], [0, -660], [120, -600], [160, -520], [160, 0]], "#b8862c", 4.5, { seed: 60 });
  shape(x, [[-110, -80], [-110, -500], [0, -560], [110, -500], [110, -80]], "#8e1c24", 4, { seed: 61 });
  shape(x, [[-180, -60], [180, -60], [180, 0], [-180, 0]], "#9a6a22", 4, { seed: 62 });
  x.restore();
}
function tapete(x, cx, y0, y1, w0, w1) { x.fillStyle = "#8e1c24"; x.beginPath(); x.moveTo(cx - w0, y0); x.lineTo(cx + w0, y0); x.lineTo(cx + w1, y1); x.lineTo(cx - w1, y1); x.fill(); ink(x, [[cx - w0, y0], [cx - w1, y1]], 3, { color: "#e2b43c", seed: 70, taper: false }); ink(x, [[cx + w0, y0], [cx + w1, y1]], 3, { color: "#e2b43c", seed: 71, taper: false }); }
function fumaca(x, r, n, x0, x1, y0, y1, cor = "60,50,55", a = 0.35) { for (let i = 0; i < n; i++) { const cx = lerp(x0, x1, r()), cy = lerp(y0, y1, r()), rr = 80 + r() * 220; const g = x.createRadialGradient(cx, cy, 5, cx, cy, rr); g.addColorStop(0, `rgba(${cor},${a})`); g.addColorStop(1, `rgba(${cor},0)`); x.fillStyle = g; x.fillRect(cx - rr, cy - rr, rr * 2, rr * 2); } }
function mar(x, w, y0, h, c1, c2, r) { const g = x.createLinearGradient(0, y0, 0, h); g.addColorStop(0, c1); g.addColorStop(1, c2); x.fillStyle = g; x.fillRect(0, y0, w, h - y0); for (let i = 0; i < 160; i++) { const px = r() * w, py = y0 + Math.pow(r(), 1.5) * (h - y0), k = (py - y0) / (h - y0); ink(x, [[px, py], [px + 20 + k * 80, py - 4 - k * 8], [px + 40 + k * 160, py]], 1.4 + k * 2.4, { color: "rgba(255,255,255,0.55)", seed: i }); } }

// ---------- cenários ----------
function lisboa() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(2001);
  ceu(x, PW, PH, ["#3d4f8a", "#d98a7a", "#ffd39a"], 1150);
  sol(x, 300, 1050, 450, "255,226,170");
  // colina com casario e o castelo no alto
  shape(x, [[-40, 1300], [-40, 980], [200, 900], [420, 760], [640, 700], [860, 760], [1100, 880], [1240, 960], [1240, 1300]], "#b98a74", 3, { seed: 2002 });
  for (let i = 0; i < 70; i++) { const px = r() * PW, top = 760 + Math.abs(px - 640) * 0.35 + r() * 260; shape(x, [[px, top + 60], [px, top], [px + 30, top - 24], [px + 60, top], [px + 60, top + 60]], ["#f2e2d0", "#e8cdb8", "#f6ead8"][i % 3], 1.8, { seed: 2010 + i }); x.fillStyle = "#c2563a"; x.fillRect(px - 2, top - 6, 64, 8); }
  shape(x, [[460, 720], [460, 520], [500, 520], [500, 480], [540, 480], [540, 520], [740, 520], [740, 480], [780, 480], [780, 520], [820, 520], [820, 720]], "#d8c0a8", 4, { seed: 2003, smoothen: false });
  for (const tx of [470, 600, 790]) { shape(x, [[tx - 30, 560], [tx - 30, 380], [tx - 40, 380], [tx - 40, 340], [tx + 40, 340], [tx + 40, 380], [tx + 30, 380], [tx + 30, 560]], "#e4ceb6", 3.5, { seed: tx }); ink(x, [[tx, 340], [tx, 240]], 4, { seed: tx + 1 }); shape(x, [[tx, 240], [tx + 70, 256], [tx, 280]], "#f2ece0", 2, { seed: tx + 2 }); }
  mar(x, PW, 1300, PH, "#e8a07a", "#3e4f7e", r);
  galeao(x, 260, 1560, 0.45); galeao(x, 820, 1700, 0.62); galeao(x, 1060, 1480, 0.3);
  return c;
}
function salao(vazio = false, crianca = false) {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(2101);
  arcos(x, PW, PH, "#6a4a48", "#4a3236", r);
  janelaLuz(x, 300, 600, 160, 420); janelaLuz(x, 900, 600, 160, 420);
  raios(x, 300, 600, Math.PI * 0.62, 5, 1800, "rgba(255,226,170,A)", 0.35, rng(2102), 110);
  raios(x, 900, 600, Math.PI * 0.4, 5, 1800, "rgba(255,226,170,A)", 0.3, rng(2103), 110);
  x.fillStyle = "#3a2a2c"; x.fillRect(0, 1500, PW, PH);
  tapete(x, 600, 1360, PH, 120, 420);
  shape(x, [[300, 1360], [900, 1360], [940, 1500], [260, 1500]], "#5a3a34", 3, { seed: 2104 }); // estrado
  trono(x, 600, 1380, 1.0);
  for (const bx of [160, 1040]) { shape(x, [[bx - 70, 200], [bx + 70, 200], [bx + 70, 760], [bx, 820], [bx - 70, 760]], "#8e1c24", 3.5, { seed: bx }); shape(x, [[bx - 30, 400], [bx + 30, 400], [bx + 30, 480], [bx, 510], [bx - 30, 480]], "#2a4fa8", 2.4, { seed: bx + 1 }); }
  if (crianca) {
    // o rei menino no trono, coroa grande demais, nobres se curvando
    x.save(); x.translate(600, 1240); x.scale(0.45, 0.45);
    shape(x, [[-110, 280], [-90, -40], [90, -40], [110, 280]], "#e8dcc4", 4, { seed: 2110 });
    shape(x, [[-60, -40], [60, -40], [56, -150], [0, -170], [-56, -150]], "#f0a898", 4, { seed: 2111 });
    x.fillStyle = "#1a1416"; x.beginPath(); x.arc(-22, -110, 7, 0, 7); x.arc(22, -110, 7, 0, 7); x.fill();
    shape(x, [[-64, -150], [-50, -200], [50, -200], [64, -150]], "#c46a2a", 3, { seed: 2112 });
    x.restore();
    coroaSolta(x, 600, 1150, 0.62);
    for (let i = 0; i < 6; i++) { const lado = i < 3 ? -1 : 1, k = i % 3; nobre(x, 600 + lado * (260 + k * 150), 1700 + k * 150, 0.6 + k * 0.12, { cor: ["#3c2a50", "#2a3a50", "#503a2a"][k], curvado: lado * 0.7, flip: -lado }); }
  }
  if (vazio) { x.fillStyle = "rgba(40,40,60,0.35)"; x.fillRect(0, 0, PW, PH); }
  return c;
}
function coroaSolta(x, cx, cy, s) { x.save(); x.translate(cx, cy); coroa(x, 0, s); x.restore(); }
function conselho() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(2201);
  arcos(x, PW, PH, "#4a3a42", "#33262e", r);
  janelaLuz(x, 600, 520, 200, 480, "255,210,150");
  raios(x, 600, 520, Math.PI * 0.5, 6, 1800, "rgba(255,214,160,A)", 0.3, rng(2202), 120);
  // mesa com mapa e velas
  shape(x, [[120, 1400], [1080, 1400], [1160, 1600], [40, 1600]], "#6a4024", 4, { seed: 2203 });
  shape(x, [[380, 1420], [820, 1410], [860, 1560], [340, 1570]], "#e6d0a2", 3, { seed: 2204 });
  ink(x, [[420, 1500], [560, 1460], [700, 1520], [800, 1480]], 3, { color: "#7a3a2a", seed: 2205 });
  for (const vx of [220, 980]) { shape(x, [[vx - 14, 1400], [vx + 14, 1400], [vx + 12, 1320], [vx - 12, 1320]], "#f2ecd8", 2.4, { seed: vx }); const g = x.createRadialGradient(vx, 1300, 2, vx, 1300, 120); g.addColorStop(0, "rgba(255,220,140,0.9)"); g.addColorStop(1, "rgba(255,200,120,0)"); x.fillStyle = g; x.fillRect(vx - 120, 1180, 240, 240); }
  x.fillStyle = "#2a1e22"; x.fillRect(0, 1600, PW, PH);
  for (let i = 0; i < 5; i++) nobre(x, 160 + i * 220, 1420 - (i % 2) * 20, 0.75, { cor: ["#3c2a50", "#2a3a50", "#503a2a", "#2a4a3a", "#4a2a3a"][i], implora: i % 2 === 0, flip: i < 2 ? 1 : -1 });
  return c;
}
function exercito() {
  const c = canvas(2160, H), x = c.getContext("2d"), r = rng(2301);
  ceu(x, 2160, H, ["#5a7ab8", "#e8b08a", "#ffe0b0"], 1000);
  sol(x, 1500, 760, 380, "255,236,190");
  x.fillStyle = "#c8a070"; x.fillRect(0, 1000, 2160, H);
  shape(x, [[-40, 1040], [-40, 960], [400, 900], [900, 940], [1400, 880], [2200, 960], [2200, 1040]], "#a88a74", 2.4, { seed: 2302 });
  for (let fila = 0; fila < 7; fila++) for (let i = 0; i < 28; i++) {
    const s = 0.12 + fila * 0.07, px = i * (2160 / 27) + (fila % 2) * 30 + r() * 10, py = 1040 + fila * fila * 22 + fila * 40;
    soldado(x, px, py, s, { fase: r() * 6, cor: ["#7a7f8c", "#8e1c24", "#2a4fa8"][(r() * 3) | 0] });
  }
  for (let i = 0; i < 9; i++) estandarte(x, 120 + i * 240, 1300 + (i % 2) * 60, 0.5, i);
  fumaca(x, r, 12, 0, 2160, 900, 1100, "255,230,200", 0.25);
  return c;
}
function frota() {
  const c = canvas(2160, H), x = c.getContext("2d"), r = rng(2401);
  ceu(x, 2160, H, ["#2a2f5a", "#b86a6a", "#ffc890"], 1050);
  sol(x, 1600, 980, 420, "255,214,150");
  for (let i = 0; i < 7; i++) { const cx = r() * 2160, cy = 300 + r() * 500; for (let k = 0; k < 6; k++) { x.fillStyle = "rgba(255,190,170,0.35)"; x.beginPath(); x.ellipse(cx + k * 60, cy + Math.sin(k) * 20, 140, 40, 0, 0, 7); x.fill(); } }
  mar(x, 2160, 1050, H, "#d88a6a", "#24305a", r);
  for (let i = 0; i < 14; i++) galeao(x, 80 + i * 160 + r() * 40, 1090 + (i % 3) * 8, 0.12 + r() * 0.05);
  galeao(x, 500, 1500, 0.8); galeao(x, 1400, 1420, 0.55); galeao(x, 1900, 1650, 0.9);
  return c;
}
function campo() {
  const c = canvas(2160, H), x = c.getContext("2d"), r = rng(2501);
  ceu(x, 2160, H, ["#e8d8b0", "#fff4d8", "#ffe8b8"], 900);
  sol(x, 1080, 200, 600, "255,255,235");
  duna(x, 2160, 880, 80, "#e8c48a", "#c99a68", 2502, 8, H);
  // os dois exércitos: portugueses à esquerda, mouros (bem mais) à direita
  for (let i = 0; i < 40; i++) soldado(x, 80 + i * 20, 960 + (i % 3) * 8, 0.12, { cor: "#7a7f8c" });
  for (let i = 0; i < 8; i++) estandarte(x, 100 + i * 100, 980, 0.2, i);
  for (let i = 0; i < 90; i++) soldado(x, 1100 + i * 11 + r() * 8, 950 + (i % 4) * 10, 0.11, { mouro: true });
  for (let i = 0; i < 6; i++) estandarte(x, 1150 + i * 160, 970, 0.2, i, "#2a8a4a");
  duna(x, 2160, 1150, 140, "#e2b47a", "#c08a58", 2503, 5, H);
  fumaca(x, r, 10, 0, 2160, 880, 1000, "255,240,210", 0.3);
  return c;
}
function canhoes() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(2601);
  ceu(x, PW, PH, ["#d8c0a0", "#f4dcb0", "#f0c890"], 1000);
  sol(x, 900, 300, 400, "255,250,220");
  duna(x, PW, 1000, 60, "#e2b47a", "#c08a58", 2602, 6, PH);
  for (let i = 0; i < 30; i++) soldado(x, 700 + i * 18, 1050, 0.14, { mouro: true });
  canhao(x, 260, 1600, 1.2); canhao(x, 700, 1500, 0.9); canhao(x, 1080, 1440, 0.7);
  for (let i = 0; i < 5; i++) soldado(x, 120 + i * 220, 1780 + (i % 2) * 60, 0.75, { cor: "#8e1c24", lanca: i % 2 === 0 });
  fumaca(x, r, 18, 300, 1200, 1100, 1500, "230,220,210", 0.35);
  return c;
}
function ruina() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(2701);
  ceu(x, PW, PH, ["#2a1a24", "#8a2a22", "#e06a30"], 1200);
  sol(x, 600, 1050, 500, "255,140,60");
  fumaca(x, r, 24, 0, PW, 300, 1200, "30,20,24", 0.55);
  duna(x, PW, 1150, 80, "#8a5a44", "#5a3a30", 2702, 6, PH);
  // lanças quebradas, bandeiras caídas, fogo
  for (let i = 0; i < 26; i++) { const px = r() * PW, py = 1250 + r() * 800, a = -0.4 + r() * 0.8, l = 120 + r() * 300; ink(x, [[px, py], [px + Math.sin(a) * l, py - Math.cos(a) * l]], 6, { color: "#2a1a14", seed: i, taper: false }); }
  estandarte(x, 300, 1900, 0.9, 0); x.save(); x.translate(800, 1800); x.rotate(0.9); estandarte(x, 0, 0, 0.7, 2); x.restore();
  for (let i = 0; i < 8; i++) { const fx = 80 + r() * 1040, fy = 1300 + r() * 700, h = 80 + r() * 160; shape(x, [[fx - 40, fy], [fx - 10, fy - h * 0.6], [fx, fy - h], [fx + 14, fy - h * 0.5], [fx + 40, fy]], i % 2 ? "#f28c28" : "#ffd04a", 2, { seed: 2710 + i }); fumaca(x, r, 3, fx - 50, fx + 50, fy - h - 300, fy - h, "40,30,30", 0.45); }
  return c;
}
function coroaAreia() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(2801);
  ceu(x, PW, PH, ["#141a3a", "#4a3a6a", "#b86a5a"], 1100);
  for (let i = 0; i < 160; i++) { x.fillStyle = `rgba(255,255,240,${0.3 + r() * 0.6})`; x.beginPath(); x.arc(r() * PW, r() * 800, 0.8 + r() * 2, 0, 7); x.fill(); }
  fumaca(x, r, 10, 0, PW, 700, 1100, "40,30,50", 0.5);
  duna(x, PW, 1100, 90, "#6a5070", "#4a3656", 2802, 5, PH);
  duna(x, PW, 1350, 140, "#8a6a70", "#5a4256", 2803, 4, PH);
  // elmo caído e a coroa meio enterrada na areia
  x.save(); x.translate(420, 1560); x.rotate(-0.4); shape(x, [[-130, 60], [-120, -60], [-60, -120], [60, -120], [120, -60], [130, 60]], "#8a92a4", 4.5, { seed: 2804 }); ink(x, [[-100, 0], [100, 0]], 6, { seed: 2805 }); x.restore();
  x.save(); x.translate(700, 1700); x.rotate(0.18); coroa(x, 0, 1.25); x.restore();
  x.fillStyle = "#8a6a70"; x.beginPath(); x.ellipse(700, 1760, 230, 50, 0.18, 0, 7); x.fill();
  ink(x, [[480, 1760], [920, 1790]], 3, { seed: 2806 });
  return c;
}
function praiaPovo(nevoa = false) {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(2901);
  ceu(x, PW, PH, nevoa ? ["#c8ccd4", "#e8e4dc", "#f4ecdc"] : ["#5a6478", "#9aa0aa", "#c8c0b0"], 1150);
  if (nevoa) sol(x, 600, 900, 500, "255,246,225");
  mar(x, PW, 1150, 1500, nevoa ? "#d8d8d4" : "#8a92a0", nevoa ? "#a8b0b8" : "#4a5468", r);
  x.fillStyle = nevoa ? "#d8c8b0" : "#a89a88"; x.fillRect(0, 1500, PW, PH);
  for (let i = 0; i < 40; i++) ink(x, [[r() * PW, 1500 + r() * 600], [r() * PW, 1500 + r() * 600]], 1.4, { seed: i, alpha: 0.25 });
  if (!nevoa) for (let i = 0; i < 16; i++) nobre(x, 60 + i * 72 + r() * 20, 1640 + (i % 3) * 70, 0.32 + (i % 3) * 0.06, { cor: ["#3a3040", "#4a3a2a", "#2a3040", "#5a4a40"][i % 4], barba: i % 2 ? "#f0a898" : "#d8d4cc", flip: -1 });
  if (nevoa) for (let i = 0; i < 8; i++) { x.fillStyle = "rgba(245,242,235,0.35)"; x.fillRect(0, 900 + i * 120, PW, 90); }
  return c;
}

// ---------- luz aplicada no personagem ----------
function iluminar(cc, luz) {
  const tmp = canvas(W, H), tx = tmp.getContext("2d"), cx = cc.getContext("2d");
  tx.drawImage(cc, 0, 0);
  tx.globalCompositeOperation = "multiply";
  tx.fillStyle = luz.mult; tx.fillRect(0, 0, W, H);
  if (luz.grad) { tx.fillStyle = luz.grad(tx); tx.fillRect(0, 0, W, H); }
  tx.globalCompositeOperation = "destination-in"; tx.drawImage(cc, 0, 0);
  cx.clearRect(0, 0, W, H); cx.drawImage(tmp, 0, 0);
  tx.globalCompositeOperation = "source-over"; tx.clearRect(0, 0, W, H); tx.drawImage(cc, 0, 0);
  tx.globalCompositeOperation = "source-in"; tx.fillStyle = luz.borda; tx.fillRect(0, 0, W, H);
  tx.globalCompositeOperation = "destination-out"; tx.drawImage(cc, luz.dx, luz.dy);
  cx.save(); cx.globalCompositeOperation = "source-atop"; cx.filter = "blur(2.5px)"; cx.globalAlpha = 0.8; cx.drawImage(tmp, 0, 0); cx.restore();
}
const grad = (a, b) => (c) => { const g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, a); g.addColorStop(1, b); return g; };
export const LUZ = {
  salao: { mult: "#ffe8d8", borda: "rgba(255,220,160,0.8)", dx: -6, dy: 3, grad: grad("#ffffff", "#c8b0c8") },
  ouro: { mult: "#ffe6c0", borda: "rgba(255,226,140,0.9)", dx: 0, dy: -6, grad: grad("#e8c8b0", "#ffffff") },
  tarde: { mult: "#ffe0c8", borda: "rgba(255,210,150,0.8)", dx: 6, dy: 3, grad: grad("#b8a0c0", "#ffffff") },
  sol: { mult: "#fff6e6", borda: "rgba(255,250,230,0.85)", dx: 0, dy: -6, grad: grad("#ffffff", "#eadfe8") },
  fogo: { mult: "#e8b098", borda: "rgba(255,150,80,0.9)", dx: 7, dy: 2, grad: grad("#7a6080", "#ffffff") },
}

function personagem(desenho, luz) {
  const cc = canvas(W, H), cx = cc.getContext("2d");
  cx.save(); desenho(cx); cx.restore();
  iluminar(cc, luz);
  return cc;
}

// ---------- lista ----------
export const CAMADAS = {};
const bg = (nome, fn) => (CAMADAS[nome] = fn);
const ch = (nome, luz, fn) => (CAMADAS[nome] = () => personagem(fn, LUZ[luz]));

bg("bg_lisboa", lisboa);
bg("bg_trono", () => salao());
bg("bg_coroacao", () => salao(false, true));
bg("bg_conselho", conselho);
bg("bg_exercito", exercito);
bg("bg_frota", frota);
bg("bg_campo", campo);
bg("bg_canhoes", canhoes);
bg("bg_ruina", ruina);
bg("bg_coroa", coroaAreia);
bg("bg_povo", () => praiaPovo(false));
bg("bg_nevoa", () => praiaPovo(true));

const close = (modo, p, y = 860, s = 2.3) => (c) => { c.translate(540, y); c.scale(s, s); bustoR(c, modo, p); };
const meio = (modo, p) => (c) => { c.translate(540, 760); c.scale(1.0, 1.0); bustoR(c, modo, p); };
ch("r1_a", "salao", close("baixo", { crown: true, eye: 0.38, brow: -0.2 }));
ch("r1_b", "salao", close("baixo", { crown: true, eye: 0.38, brow: -0.2, blink: 1 }));
ch("r2_a", "ouro", close("baixo", { crown: true, eye: 0.55, brow: -0.8, lookY: -0.6, lookX: 0.4 }));
ch("r3_a", "tarde", meio("espada", { eye: 0.7, brow: -1, mouth: 0.85, lookY: -0.4 }));
ch("r4_a", "sol", close("baixo", { eye: 0.15, brow: -0.9, sweat: 1, lookX: 0.6, sujo: 1, mouth: 0.1 }));
ch("r5_a", "fogo", close("baixo", { eye: 0.9, brow: 0.9, mouth: 0.35, ferido: 1, sujo: 1, dirt: 12, lookX: -0.8 }));
ch("r6_a", "fogo", close("baixo", { eye: 0.4, brow: -1, mouth: 0.25, ferido: 1, sujo: 1, dirt: 12 }));
ch("r6_b", "fogo", close("baixo", { eye: 0.4, brow: -1, mouth: 0, ferido: 1, sujo: 1, dirt: 12 }));
