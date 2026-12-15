// Camadas da história do Mauro Prosperi (cenários e poses) desenhadas por código para a IA repintar.
import { canvas, rng, ink, shape, lerp, clipTo } from "./util.js";
import { raios } from "./cenarios.js";
import { busto, figura, menina, cabra } from "./mauro.js";

const W = 1080, H = 1920, PW = 1200, PH = 2134;

// ---------- peças de cenário ----------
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

function pegadas(x, pts, s = 1) { for (let i = 0; i < pts.length; i++) { const [px, py] = pts[i]; x.fillStyle = "rgba(150,96,60,0.55)"; x.beginPath(); x.ellipse(px + (i % 2 ? 6 : -6) * s, py, 5 * s, 9 * s, 0.2, 0, 7); x.fill(); } }

// ---------- cenários ----------
function largada() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(101);
  ceu(x, PW, PH, ["#7fb2e0", "#bfdcec", "#f6e6c4"], 1200);
  sol(x, 900, 520, 420);
  // mesas rochosas ao longe
  shape(x, [[-40, 1210], [-40, 1080], [120, 1060], [180, 1000], [380, 1000], [430, 1070], [700, 1080], [760, 1030], [980, 1020], [1040, 1080], [1240, 1090], [1240, 1210]], "#c99a86", 2.4, { seed: 102 });
  x.fillStyle = "rgba(240,220,200,0.45)"; x.fillRect(0, 980, PW, 240);
  x.fillStyle = "#e8c895"; x.fillRect(0, 1200, PW, PH);
  // tendas pretas dos berberes
  for (let i = 0; i < 7; i++) { const px = 40 + i * 170 + r() * 30, py = 1215; shape(x, [[px, py], [px + 20, py - 70], [px + 80, py - 90], [px + 140, py - 70], [px + 160, py]], "#2e2526", 2.4, { seed: 110 + i }); }
  // pórtico de largada com faixa
  shape(x, [[120, 1500], [150, 1500], [150, 860], [120, 860]], "#d8d0c0", 3, { seed: 120 });
  shape(x, [[1050, 1500], [1080, 1500], [1080, 860], [1050, 860]], "#d8d0c0", 3, { seed: 121 });
  shape(x, [[100, 860], [1100, 860], [1100, 960], [100, 960]], "#c8392e", 3.5, { seed: 122 });
  x.fillStyle = "#f3e9d4"; for (let i = 0; i < 9; i++) x.fillRect(170 + i * 100, 895, 60, 30);
  // bandeirinhas
  for (let i = 0; i < 14; i++) { const px = 150 + i * 66, py = 980 + Math.sin(i) * 10; shape(x, [[px, py], [px + 40, py], [px + 20, py + 40]], ["#e7b23a", "#3a7ac0", "#c8392e"][i % 3], 1.8, { seed: 130 + i }); }
  // multidão de corredores (bonés claros, regatas coloridas)
  const cores = ["#2f64a8", "#c8392e", "#e1b33f", "#3f8a5a", "#e8e0d0", "#7a4aa0", "#e07a3a"];
  for (let fila = 0; fila < 4; fila++) for (let i = 0; i < 11; i++) {
    const px = 60 + i * 102 + (fila % 2) * 50 + r() * 20, py = 1330 + fila * 120, s = 0.55 + fila * 0.18;
    figura(x, px, py, s, { fase: r() * 6, cor: cores[(r() * cores.length) | 0], costas: true });
  }
  x.fillStyle = "rgba(255,236,200,0.18)"; x.fillRect(0, 0, PW, PH);
  return c;
}

function dunas(w = 2160, h = 1920, pal = AREIA, ceuCores = ["#4f8fd6", "#9cc8ea", "#f2e2c0"], y = 820) {
  const c = canvas(w, h), x = c.getContext("2d");
  ceu(x, w, h, ceuCores, y + 100);
  sol(x, w * 0.72, 300, 380);
  dunasPadrao(x, w, h, y, pal);
  return c;
}

function tempestade() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(201);
  ceu(x, PW, PH, ["#8c6b5a", "#c08a5e", "#e8b37a"], 1200);
  // paredão de areia vindo da esquerda
  for (let i = 0; i < 26; i++) {
    const cx = -100 + r() * 800, cy = 300 + r() * 900, rr = 200 + r() * 320;
    const g = x.createRadialGradient(cx, cy, 10, cx, cy, rr);
    g.addColorStop(0, `rgba(${150 + r() * 40},${90 + r() * 30},${50},0.85)`); g.addColorStop(1, "rgba(160,100,60,0)");
    x.fillStyle = g; x.fillRect(cx - rr, cy - rr, rr * 2, rr * 2);
  }
  shape(x, [[-40, 1300], [-40, 200], [120, 120], [300, 180], [420, 120], [560, 260], [640, 420], [700, 640], [760, 900], [820, 1300]], "rgba(150,92,56,0.9)", 4, { seed: 202 });
  for (let i = 0; i < 30; i++) { const px = r() * 700, py = 200 + r() * 1000; ink(x, [[px, py], [px + 60, py - 30], [px + 140, py - 10]], 3, { color: "rgba(90,50,30,0.6)", seed: i }); }
  duna(x, PW, 1250, 140, "#d9a06a", "#a86c46", 21, 5, PH);
  duna(x, PW, 1500, 220, "#cf925e", "#985c3c", 22, 4, PH);
  figura(x, 860, 1540, 0.5, { fase: 1, costas: false });
  return c;
}

function vazio() {
  const c = canvas(PW, PH), x = c.getContext("2d");
  ceu(x, PW, PH, ["#cfe0ea", "#f2eedf", "#fff7e2"], 1100);
  sol(x, 600, 260, 520, "255,255,240");
  duna(x, PW, 1000, 80, "#f0d3a3", "#ddb486", 31, 7, PH);
  duna(x, PW, 1150, 160, "#eecb94", "#d6a676", 32, 5, PH);
  duna(x, PW, 1380, 200, "#ebc187", "#cc9666", 33, 4, PH);
  const pts = []; for (let i = 0; i < 40; i++) pts.push([600 + Math.sin(i * 0.3) * 40 - i * 4, 1500 + i * 16]);
  pegadas(x, pts, 1.2);
  figura(x, 600, 1480, 0.55, { fase: 0.3 });
  return c;
}

function santuario() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(301);
  ceu(x, PW, PH, ["#4a3f78", "#c56f86", "#f3a36f", "#ffd59a"], 1250);
  sol(x, 300, 1150, 400, "255,214,150");
  duna(x, PW, 1150, 120, AREIA_PDS[0], AREIA_PDS[1], 41, 5, PH);
  // santuário (marabuto): cubo branco com cúpula
  const bx = 640, by = 1240;
  shape(x, [[bx - 170, by], [bx - 170, by - 220], [bx + 170, by - 220], [bx + 170, by]], "#efe0d2", 4, { seed: 302 });
  x.fillStyle = "rgba(170,110,130,0.45)"; x.fillRect(bx + 40, by - 220, 130, 220);
  shape(x, [[bx - 140, by - 220], [bx - 120, by - 320], [bx - 50, by - 380], [bx, by - 392], [bx + 50, by - 380], [bx + 120, by - 320], [bx + 140, by - 220]], "#f2e4d6", 4, { seed: 303 });
  shape(x, [[bx - 46, by], [bx - 46, by - 120], [bx, by - 160], [bx + 46, by - 120], [bx + 46, by]], "#2a1f2c", 3.5, { seed: 304 });
  for (let i = 0; i < 14; i++) ink(x, [[bx - 150 + r() * 300, by - 200 + r() * 180], [bx - 140 + r() * 300, by - 200 + r() * 180]], 1.6, { seed: i, alpha: 0.5 });
  duna(x, PW, 1350, 200, AREIA_PDS[2], AREIA_PDS[3], 42, 4, PH);
  const pts = []; for (let i = 0; i < 30; i++) pts.push([320 + i * 9, 2000 - i * 22]);
  pegadas(x, pts, 1.4);
  figura(x, 600, 1360, 0.55, { fase: 1.2, costas: true });
  return c;
}

function interior() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(401);
  x.fillStyle = "#2b2230"; x.fillRect(0, 0, PW, PH);
  // paredes de pedra rebocada e cúpula
  shape(x, [[-40, 900], [100, 500], [300, 260], [600, 180], [900, 260], [1100, 500], [1240, 900], [1240, -40], [-40, -40]], "#3c3040", 3, { seed: 402 });
  for (let i = 0; i < 60; i++) { const px = r() * PW, py = 300 + r() * 1500; ink(x, [[px, py], [px + 40 + r() * 60, py + (r() - 0.5) * 20]], 2, { color: "#211a24", seed: i, alpha: 0.6 }); }
  // porta iluminada no fundo
  const g = x.createLinearGradient(0, 900, 0, 1700); g.addColorStop(0, "#ffd9a0"); g.addColorStop(1, "#e89a5e");
  x.fillStyle = g; x.beginPath(); x.moveTo(470, 1700); x.lineTo(470, 1130); x.quadraticCurveTo(600, 980, 730, 1130); x.lineTo(730, 1700); x.fill();
  ink(x, [[470, 1700], [470, 1130], [600, 1010], [730, 1130], [730, 1700]], 4, { seed: 403 });
  raios(x, 600, 1150, Math.PI * 0.5, 4, 1200, "rgba(255,214,160,A)", 0.3, rng(404), 140);
  x.fillStyle = "#5a4248"; x.fillRect(0, 1700, PW, PH); ink(x, [[0, 1700], [PW, 1702]], 3, { seed: 405 });
  x.fillStyle = "rgba(255,200,140,0.25)"; x.beginPath(); x.moveTo(470, 1700); x.lineTo(730, 1700); x.lineTo(900, PH); x.lineTo(300, PH); x.fill();
  // morcegos pendurados no teto
  for (let i = 0; i < 26; i++) {
    const px = 120 + r() * 960, py = 200 + Math.abs(px - 600) * 0.55 + r() * 60, s = 0.6 + r() * 0.5;
    x.save(); x.translate(px, py); x.scale(s, s);
    ink(x, [[0, -30], [0, -6]], 2, { seed: i }); shape(x, [[-14, -6], [14, -6], [18, 40], [0, 66], [-18, 40]], "#1c141c", 2.4, { seed: 410 + i });
    x.fillStyle = "#f2d6a0"; x.beginPath(); x.arc(-5, 50, 2.4, 0, 7); x.arc(5, 50, 2.4, 0, 7); x.fill();
    x.restore();
  }
  return c;
}

function ceuAzul() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(501);
  ceu(x, PW, PH, ["#2f6fc0", "#5d9be0", "#b8daf0"], PH);
  sol(x, 1000, 300, 360);
  for (let i = 0; i < 5; i++) { const cx = r() * PW, cy = 500 + r() * 900; for (let k = 0; k < 6; k++) { x.fillStyle = "rgba(255,255,255,0.75)"; x.beginPath(); x.ellipse(cx + k * 40 - 100, cy + Math.sin(k) * 14, 70, 26, 0, 0, 7); x.fill(); } }
  duna(x, PW, 1850, 120, "#e5b27a", "#c28656", 51, 4, PH);
  return c;
}

function aviao() {
  const c = canvas(700, 300), x = c.getContext("2d");
  x.translate(350, 150);
  shape(x, [[-260, -10], [-200, -36], [180, -30], [250, -14], [264, 4], [240, 18], [-210, 22], [-260, 10]], "#e9eef2", 4, { seed: 520 });
  shape(x, [[-230, -24], [-280, -110], [-240, -112], [-180, -30]], "#c8392e", 3.5, { seed: 521 });
  shape(x, [[-60, 0], [40, 0], [-20, 110], [-80, 110]], "#d8dee4", 3.5, { seed: 522 });
  shape(x, [[-40, -20], [40, -20], [-10, -90], [-60, -90]], "#c8ced6", 3.5, { seed: 523 });
  for (let i = 0; i < 7; i++) { x.fillStyle = "#2a3a52"; x.fillRect(120 - i * 44, -22, 24, 16); }
  shape(x, [[200, -24], [246, -14], [236, -2], [196, -6]], "#2a3a52", 2.4, { seed: 524 });
  ink(x, [[-200, 4], [230, 4]], 4, { color: "#c8392e", seed: 525, taper: false });
  return c;
}

function porDoSolDunas() {
  const c = canvas(PW, PH), x = c.getContext("2d");
  ceu(x, PW, PH, ["#3c2f62", "#a45a7c", "#ef8e62", "#ffc98a"], 1250);
  sol(x, 820, 1180, 360, "255,200,140");
  duna(x, PW, 1150, 120, AREIA_PDS[0], AREIA_PDS[1], 61, 5, PH);
  duna(x, PW, 1360, 220, AREIA_PDS[2], AREIA_PDS[3], 62, 4, PH);
  duna(x, PW, 1640, 280, AREIA_PDS[4], AREIA_PDS[5], 63, 3, PH);
  return c;
}

function noite() {
  const c = canvas(2160, H), x = c.getContext("2d"), r = rng(701);
  ceu(x, 2160, H, ["#0b1030", "#1f2a5c", "#3b4b84"], 1100);
  for (let i = 0; i < 500; i++) { x.fillStyle = `rgba(255,255,240,${0.3 + r() * 0.7})`; x.beginPath(); x.arc(r() * 2160, r() * 1000, 0.8 + r() * 2.2, 0, 7); x.fill(); }
  sol(x, 1650, 300, 160, "240,240,255"); x.fillStyle = "#f1f0e2"; x.beginPath(); x.arc(1650, 300, 46, 0, 7); x.fill();
  // nuvens iluminadas no horizonte (o que ele seguia)
  for (let i = 0; i < 9; i++) { const cx = 300 + i * 200 + r() * 80, cy = 950 + r() * 40; for (let k = 0; k < 5; k++) { x.fillStyle = "rgba(170,180,220,0.55)"; x.beginPath(); x.ellipse(cx + k * 30, cy - k * 8, 90, 34, 0, 0, 7); x.fill(); } }
  dunasPadrao(x, 2160, H, 1050, AREIA_NOITE);
  return c;
}

function pegadasLonge() {
  const c = canvas(PW, PH), x = c.getContext("2d");
  ceu(x, PW, PH, ["#5b9ad8", "#a8d0ec", "#f4e6c8"], 900);
  sol(x, 300, 260, 360);
  duna(x, PW, 820, 60, "#efcf9a", "#d9ae7e", 81, 8, PH);
  duna(x, PW, 960, 120, "#eac38c", "#cf9e6e", 82, 6, PH);
  duna(x, PW, 1200, 180, "#e5b67c", "#c58a5a", 83, 4, PH);
  const pts = []; for (let i = 0; i < 70; i++) { const k = i / 69; pts.push([lerp(500, 640, k) + Math.sin(k * 9) * lerp(150, 10, k), lerp(2100, 900, Math.pow(k, 0.6))]); }
  for (let i = 0; i < pts.length; i++) pegadas(x, [pts[i]], lerp(2.4, 0.4, i / 69));
  figura(x, 640, 905, 0.12, { fase: 0 });
  return c;
}

function oasis() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(901);
  ceu(x, PW, PH, ["#6fa8dc", "#b5d8ee", "#f6e8c8"], 1150);
  sol(x, 950, 400, 420);
  duna(x, PW, 1120, 100, "#ecc996", "#d3a578", 91, 5, PH);
  // poço d'água e palmeiras
  shape(x, [[200, 1330], [500, 1300], [900, 1320], [1000, 1380], [700, 1420], [260, 1410]], "#5aa0b8", 3, { seed: 902 });
  const palma = (px, py, h, s) => {
    ink(x, [[px, py], [px + 20 * s, py - h * 0.5], [px + 40 * s, py - h]], 18, { color: "#8a6440", seed: px, taper: false });
    ink(x, [[px, py], [px + 20 * s, py - h * 0.5], [px + 40 * s, py - h]], 2.4, { seed: px + 1 });
    for (let k = 0; k < 8; k++) { const a = -Math.PI / 2 + (k - 3.5) * 0.42; const ex = px + 40 * s + Math.cos(a) * 200, ey = py - h + Math.sin(a) * 90 + 60; shape(x, [[px + 40 * s, py - h], [(px + 40 * s + ex) / 2, (py - h + ey) / 2 - 40], [ex, ey], [(px + 40 * s + ex) / 2, (py - h + ey) / 2 - 10]], k % 2 ? "#4f8a48" : "#3d7240", 2.4, { seed: 903 + k + px }); }
  };
  palma(160, 1360, 520, 1); palma(980, 1340, 600, -1); palma(1100, 1300, 420, -1); palma(60, 1290, 380, 1);
  // tenda
  shape(x, [[560, 1300], [610, 1180], [760, 1160], [840, 1300]], "#7a4a3a", 3, { seed: 910 });
  duna(x, PW, 1460, 150, "#e8bd85", "#c9925f", 92, 4, PH);
  // menina e cabras
  cabra(x, 380, 1760, 1.2, 1); cabra(x, 860, 1730, 1.0, -1, "#d8cfc0"); cabra(x, 230, 1640, 0.8, 1, "#8a6a4a"); cabra(x, 990, 1640, 0.85, -1);
  menina(x, 640, 1820, 1.05);
  return c;
}

function mapa() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(1001);
  x.fillStyle = "#e6d0a2"; x.fillRect(0, 0, PW, PH);
  for (let i = 0; i < 40; i++) { const gx = r() * PW, gy = r() * PH, gr = 200 + r() * 200; const g = x.createRadialGradient(gx, gy, 10, gx, gy, gr); g.addColorStop(0, "rgba(160,120,70,0.18)"); g.addColorStop(1, "rgba(160,120,70,0)"); x.fillStyle = g; x.fillRect(gx - gr, gy - gr, gr * 2, gr * 2); }
  // fronteira Marrocos | Argélia (linha tracejada) e dunas desenhadas
  x.setLineDash([22, 16]); ink(x, [[720, 200], [640, 600], [560, 900], [500, 1200], [420, 1500], [360, 1900]], 5, { color: "#7a3a2a", seed: 1002, taper: false }); x.setLineDash([]);
  for (let i = 0; i < 30; i++) { const px = r() * PW, py = 300 + r() * 1600; ink(x, [[px, py], [px + 30, py - 18], [px + 60, py]], 2.4, { color: "#8a6a40", seed: i }); }
  // rosa dos ventos
  x.save(); x.translate(960, 1800); for (let k = 0; k < 4; k++) { x.rotate(Math.PI / 2); shape(x, [[0, 0], [24, -24], [0, -130], [-24, -24]], k % 2 ? "#7a3a2a" : "#e6d0a2", 2.6, { seed: 1010 + k }); } x.restore();
  ink(x, [[0, 8], [PW, 8]], 6, { color: "#6a4a2a", seed: 1020, taper: false });
  return c;
}

function hospital() {
  const c = canvas(PW, PH), x = c.getContext("2d"), r = rng(1101);
  x.fillStyle = "#cfe0d6"; x.fillRect(0, 0, PW, PH);
  x.fillStyle = "#b8cfc4"; x.fillRect(0, 1300, PW, PH);
  // janela com luz
  shape(x, [[700, 300], [1100, 300], [1100, 900], [700, 900]], "#fff4d8", 4, { seed: 1102 });
  ink(x, [[900, 300], [900, 900]], 4, { seed: 1103 }); ink(x, [[700, 600], [1100, 600]], 4, { seed: 1104 });
  raios(x, 900, 600, Math.PI * 0.75, 4, 1400, "rgba(255,246,220,A)", 0.3, rng(1105), 120);
  // suporte de soro
  ink(x, [[240, 200], [240, 1500]], 6, { color: "#8a9aa0", seed: 1106, taper: false });
  shape(x, [[190, 260], [290, 260], [280, 420], [200, 420]], "rgba(230,240,250,0.9)", 3, { seed: 1107 });
  ink(x, [[240, 420], [260, 900], [380, 1300]], 2.4, { color: "#7a8a90", seed: 1108 });
  // cabeceira da cama
  shape(x, [[60, 1300], [1140, 1300], [1140, 1360], [60, 1360]], "#e8eef0", 3.5, { seed: 1109 });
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
  dia: { mult: "#fff6ea", borda: "rgba(255,240,205,0.75)", dx: 5, dy: 5, grad: grad("#ffffff", "#d8cce0") },
  tempestade: { mult: "#f4c69a", borda: "rgba(255,190,120,0.6)", dx: -5, dy: 4, grad: grad("#c89a80", "#ffffff") },
  sol: { mult: "#fff8ee", borda: "rgba(255,250,230,0.85)", dx: 0, dy: -6, grad: grad("#ffffff", "#eadfe8") },
  caverna: { mult: "#c8a090", borda: "rgba(255,200,140,0.8)", dx: 6, dy: 2, grad: grad("#8a7090", "#ffffff") },
  tarde: { mult: "#ffd8c4", borda: "rgba(255,200,150,0.8)", dx: 6, dy: 3, grad: grad("#a888b8", "#ffffff") },
  noite: { mult: "#8a96d8", borda: "rgba(190,210,255,0.8)", dx: 5, dy: 6, grad: grad("#ffffff", "#c8d0ff") },
  hosp: { mult: "#f8fbf6", borda: "rgba(255,250,230,0.7)", dx: 6, dy: 4, grad: grad("#dfe6ea", "#ffffff") },
  aurora: { mult: "#ffe6d2", borda: "rgba(255,226,180,0.85)", dx: -7, dy: 4, grad: grad("#dcc4d4", "#ffffff") },
};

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

bg("bg_largada", largada);
bg("bg_dunas", () => dunas());
bg("bg_temp", tempestade);
bg("bg_vazio", vazio);
bg("bg_sant", santuario);
bg("bg_int", interior);
bg("bg_ceu", ceuAzul);
bg("aviao", aviao);
bg("bg_por", porDoSolDunas);
bg("bg_noite", noite);
bg("bg_pegadas", pegadasLonge);
bg("bg_oasis", oasis);
bg("bg_mapa", mapa);
bg("bg_hosp", hospital);

// close (cabeça grande) e meio-corpo
const close = (modo, p, y = 860, s = 2.3, f = 0) => (c) => { c.translate(540, y); c.scale(s, s); busto(c, modo, f, p); };
const meio = (modo, p, f = 0) => (c) => { c.translate(540, 640); c.scale(1.12, 1.12); busto(c, modo, f, p); };
ch("m1_a", "dia", close("baixo", { eye: 0.4, brow: -0.3, smile: 0.6 }));
ch("m1_b", "dia", close("baixo", { eye: 0.4, brow: -0.3, smile: 0.6, blink: 1 }));
for (let k = 0; k < 24; k++) { const f = (k / 12) * Math.PI * 2 * 1.5; ch(`m2_${k}`, "dia", meio("corre", { brow: -0.5, eye: 0.45, mouth: 0.3 + 0.12 * Math.sin(f * 2) }, f)); }
ch("m3_a", "tempestade", close("baixo", { eye: 0.08, brow: -1, mouth: 0.15, sand: 1, bone: 1, sujo: 1 }));
ch("m3_b", "tempestade", close("baixo", { eye: 0.02, brow: -1, mouth: 0.4, sand: 1, bone: 1, sujo: 1 }));
ch("m4_a", "sol", close("baixo", { eye: 0.7, brow: 0.8, mouth: 0.1, lookX: -1, sand: 1, sujo: 1, sweat: 1 }));
ch("m4_b", "sol", close("baixo", { eye: 0.7, brow: 0.8, mouth: 0.1, lookX: 1, sand: 1, sujo: 1, sweat: 1 }));
ch("m5_a", "sol", meio("garrafa", { eye: 0.25, brow: 0.3, sand: 1, sujo: 1, lookY: -0.4 }));
ch("m5_b", "sol", meio("garrafaBaixa", { eye: 0.1, brow: -1, mouth: 0.25, sand: 1, sujo: 1 }));
ch("m6_a", "caverna", close("morcego", { eye: 0.55, brow: 0.2, lookY: 0.5, sand: 1, sujo: 1, thin: 1 }, 900, 2.0));
ch("m6_b", "caverna", close("morde", { eye: 0.2, brow: -0.8, mouth: 0.6, sand: 1, sujo: 1, thin: 1, chinBlood: 1 }, 900, 2.0));
for (let k = 0; k < 2; k++) ch(`m7_${k}`, "sol", meio("acena", { eye: 0.8, brow: 1, mouth: 0.9, lookY: -1, sand: 1, sujo: 1, thin: 1 }, k * Math.PI));
ch("m8_a", "tarde", close("baixo", { eye: 0, blink: 1, brow: 0.6, tilt: 0.25, lookY: 1, sand: 1, sujo: 1, thin: 1 }));
ch("m9_a", "noite", close("baixo", { eye: 0.4, brow: -0.9, sand: 1, sujo: 1, thin: 1, lookX: 0.3 }));
ch("m9_b", "noite", close("baixo", { eye: 0.4, brow: -0.9, sand: 1, sujo: 1, thin: 1, lookX: 0.3, blink: 1 }));
ch("m10_a", "dia", close("baixo", { eye: 0.5, brow: 0.9, sand: 1, sujo: 1, thin: 1, smile: 0.6, sweat: 0.6 }));
ch("m11_a", "hosp", close("baixo", { eye: 0.3, brow: 0.3, thin: 1, cap: false, roupa: "hosp", smile: 0.3 }));
ch("m12_a", "aurora", close("baixo", { eye: 0.4, brow: -0.2, smile: 1, num: "1998" }));
ch("m12_b", "aurora", close("baixo", { eye: 0.4, brow: -0.2, smile: 1, num: "1998", blink: 1 }));
