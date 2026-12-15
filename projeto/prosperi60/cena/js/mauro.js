// Mauro Prosperi no mesmo estilo: rosto da caricatura, boné de legionário (aba na nuca), regata azul com número,
// alças de mochila. Coordenadas iguais às da cabeça: centro do rosto (0,0), ombros em y≈420, cintura y≈1070.
import { ink, shape, clipTo, tube, rng, lerp, INK } from "./util.js";
import { cabeca, punho, PELE, PELE_SOMBRA } from "./personagem.js";

const BONE = "#e9dfc6", BONE_S = "#c4b48f", REGATA = "#2f64a8", REGATA_S = "#244c84", ALCA = "#2c2a2e", CABELO = "#1b1412";

// aba do boné que cai atrás da cabeça (desenhada antes do rosto)
function abaNuca(ctx) {
  const pts = [[-150, -170], [-178, -40], [-188, 120], [-150, 150], [-120, 60], [120, 60], [150, 150], [188, 120], [178, -40], [150, -170]];
  shape(ctx, pts, BONE, 4, { seed: 501 });
  ctx.save(); clipTo(ctx, pts); ctx.filter = "blur(10px)"; ctx.fillStyle = BONE_S; ctx.fillRect(-200, -60, 70, 260); ctx.restore();
  ink(ctx, [[-160, -20], [-168, 100]], 2, { seed: 502 }); ink(ctx, [[160, -20], [168, 100]], 2, { seed: 503 });
}
// copa e pala do boné (por cima da testa)
function copaBone(ctx, p) {
  const ab = p.bone ?? 0; // inclina a pala (0 normal, 1 puxado para baixo)
  shape(ctx, [[-136, -150], [-130, -230], [-70, -286], [0, -298], [70, -286], [130, -230], [136, -150], [0, -140]], BONE, 4.5, { seed: 504 });
  ctx.save(); clipTo(ctx, [[-136, -150], [-130, -230], [-70, -286], [0, -298], [70, -286], [130, -230], [136, -150], [0, -140]]);
  ctx.filter = "blur(12px)"; ctx.fillStyle = BONE_S; ctx.beginPath(); ctx.ellipse(-110, -200, 60, 120, 0, 0, 7); ctx.fill(); ctx.restore();
  ink(ctx, [[0, -296], [0, -150]], 2, { seed: 505 }); ink(ctx, [[-70, -284], [-80, -150]], 1.8, { seed: 506 }); ink(ctx, [[70, -284], [80, -150]], 1.8, { seed: 507 });
  // pala vista de frente: meia-lua clara com a sombra embaixo
  const y = -150 + ab * 28;
  shape(ctx, [[-150, y], [-60, y - 14], [60, y - 14], [150, y], [120, y + 38], [0, y + 56], [-120, y + 38]], BONE, 4.5, { seed: 508 });
  ctx.save(); ctx.globalAlpha = 0.55; ctx.filter = "blur(10px)"; ctx.fillStyle = "#8a4a40";
  ctx.beginPath(); ctx.ellipse(0, y + 70, 120, 22, 0, 0, 7); ctx.fill(); ctx.restore();
  for (let i = 0; i < 5; i++) ink(ctx, [[-110 + i * 55, y + 4], [-100 + i * 50, y + 30]], 1.4, { seed: 510 + i, alpha: 0.5 });
}
// costeletas curtas (cabelo escuro aparecendo embaixo do boné)
function costeletas(ctx) {
  for (const s of [-1, 1]) shape(ctx, [[s * 112, -150], [s * 128, -150], [s * 126, -70], [s * 116, -40], [s * 108, -90]], CABELO, 2.4, { seed: 520 + s });
}

export function cabecaM(ctx, p0 = {}) {
  const p = { hair: false, ...p0 };
  if (p.cap !== false) abaNuca(ctx);
  cabeca(ctx, p);
  if (p.cap !== false) { costeletas(ctx); copaBone(ctx, p); }
  else {
    // sem boné: cabelo curto, escuro e encaracolado
    const r = rng(530);
    shape(ctx, [[-122, -120], [-128, -210], [-70, -262], [0, -272], [70, -262], [128, -210], [122, -120], [90, -170], [0, -186], [-90, -170]], CABELO, 4, { seed: 531 });
    for (let i = 0; i < 26; i++) { const x = -110 + r() * 220, y = -250 + r() * 80; ink(ctx, [[x, y], [x + 10, y - 8], [x + 18, y + 2]], 2.2, { color: "#3a3440", seed: i }); }
    costeletas(ctx);
  }
  if (p.sand) { // areia grudada no rosto
    const r = rng(540);
    ctx.save(); ctx.fillStyle = "rgba(214,170,110,0.85)";
    for (let i = 0; i < 160; i++) { ctx.beginPath(); ctx.arc(-120 + r() * 240, -140 + r() * 360, 1.5 + r() * 2.5, 0, 7); ctx.fill(); }
    ctx.restore();
  }
  if (p.chinBlood) {
    shape(ctx, [[-30, 200], [30, 200], [26, 236], [8, 270], [-4, 236], [-20, 250], [-28, 226]], "#8e1016", 2.2, { seed: 545 });
  }
}

// mão aberta (palma para a câmera), dedos para cima; ang em radianos
export function maoAberta(ctx, x, y, s = 1, ang = 0, seed = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s);
  const dedos = [[-36, 74, -0.18], [-12, 88, -0.05], [12, 84, 0.05], [34, 68, 0.17]];
  dedos.forEach(([dx, len, a], k) => {
    ctx.save(); ctx.translate(dx, -40); ctx.rotate(a);
    shape(ctx, [[-11, 0], [-11, -len + 10], [-6, -len], [6, -len], [11, -len + 10], [11, 0]], PELE, 3, { seed: seed + k });
    ink(ctx, [[-7, -len * 0.45], [7, -len * 0.45]], 1.6, { seed: seed + 10 + k }); ink(ctx, [[-6, -len + 14], [6, -len + 14]], 1.3, { seed: seed + 20 + k, alpha: 0.7 });
    ctx.restore();
  });
  shape(ctx, [[-50, -44], [50, -44], [56, 10], [40, 56], [-40, 56], [-56, 10]], PELE, 4, { seed: seed + 30 });
  // polegar
  shape(ctx, [[-50, 10], [-86, -18], [-98, -40], [-84, -48], [-62, -24], [-44, -14]], PELE, 3.2, { seed: seed + 31 });
  ink(ctx, [[-30, 0], [-6, 26], [24, 30]], 1.8, { seed: seed + 32, alpha: 0.7 }); // linhas da palma
  ink(ctx, [[-36, -20], [4, -12], [40, -22]], 1.6, { seed: seed + 33, alpha: 0.6 });
  ctx.restore();
}

function morcego(ctx, x, y, s, ang, abertas = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s);
  const asa = (k) => [[0, -10], [k * 40, -40], [k * 90, -60 * abertas], [k * 140, -30 * abertas], [k * 120, -6], [k * 100, 6], [k * 76, -2], [k * 56, 16], [k * 30, 6]];
  for (const k of [-1, 1]) { shape(ctx, asa(k), "#3b2a33", 3, { seed: 560 + k }); for (const f of [50, 90, 120]) ink(ctx, [[k * 10, -12], [k * f, -40 * abertas - (f - 50) * 0.2]], 1.6, { color: "#6a5560", seed: f + k }); }
  shape(ctx, [[-22, -30], [22, -30], [26, 20], [0, 44], [-26, 20]], "#4a3640", 3.2, { seed: 565 });
  shape(ctx, [[-20, -28], [-30, -60], [-8, -34]], "#4a3640", 2.4, { seed: 566 }); shape(ctx, [[20, -28], [30, -60], [8, -34]], "#4a3640", 2.4, { seed: 567 });
  ctx.fillStyle = "#f2e6c8"; ctx.beginPath(); ctx.arc(-9, -16, 3.2, 0, 7); ctx.arc(9, -16, 3.2, 0, 7); ctx.fill();
  ctx.restore();
}

function garrafa(ctx, x, y, s, ang) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s);
  shape(ctx, [[-34, 0], [-34, -150], [-18, -176], [-14, -206], [14, -206], [18, -176], [34, -150], [34, 0]], "rgba(225,235,220,0.92)", 3.6, { seed: 570 });
  ctx.save(); clipTo(ctx, [[-34, 0], [-34, -150], [34, -150], [34, 0]]); ctx.fillStyle = "rgba(226,196,80,0.75)"; ctx.fillRect(-40, -60, 80, 70); ctx.restore();
  shape(ctx, [[-16, -206], [16, -206], [16, -226], [-16, -226]], "#c23a2e", 2.6, { seed: 571 });
  ink(ctx, [[-20, -140], [-20, -20]], 3, { color: "rgba(255,255,255,0.8)", seed: 572 });
  ctx.restore();
}

// regata, alças da mochila e número de peito; ou camisola de hospital
function tronco(ctx, p, r) {
  const torso = [[-80, 320], [-260, 380], [-280, 560], [-215, 850], [-190, 1120], [-200, 1450], [200, 1450], [190, 1120], [215, 850], [280, 560], [260, 380], [80, 320]];
  shape(ctx, torso, PELE, 4.8, { seed: 270 });
  if (p.roupa === "hosp") {
    const g = [[-90, 330], [-268, 384], [-290, 560], [-225, 860], [-200, 1120], [-210, 1460], [210, 1460], [200, 1120], [225, 860], [290, 560], [268, 384], [90, 330], [0, 420]];
    shape(ctx, g, "#a9c9cf", 4.5, { seed: 600 });
    ctx.save(); clipTo(ctx, g);
    for (let i = 0; i < 90; i++) { const x = -280 + r() * 560, y = 340 + r() * 740; ctx.fillStyle = "#6e97a6"; ctx.beginPath(); ctx.arc(x, y, 5, 0, 7); ctx.fill(); }
    ctx.filter = "blur(20px)"; ctx.fillStyle = "rgba(60,90,110,0.35)"; ctx.fillRect(-300, 300, 110, 800); ctx.restore();
    ink(ctx, [[-60, 400], [0, 520], [60, 400]], 3, { seed: 601 });
    // clavículas marcadas (magro)
    ink(ctx, [[-200, 400], [-120, 380], [-40, 392]], 3, { seed: 602 }); ink(ctx, [[200, 400], [120, 380], [40, 392]], 3, { seed: 603 });
    return;
  }
  const reg = [[-150, 338], [-210, 420], [-226, 560], [-205, 850], [-196, 1120], [-206, 1460], [206, 1460], [196, 1120], [205, 850], [226, 560], [210, 420], [150, 338], [70, 360], [0, 470], [-70, 360]];
  shape(ctx, reg, REGATA, 4.5, { seed: 610 });
  ctx.save(); clipTo(ctx, reg); ctx.filter = "blur(18px)"; ctx.fillStyle = REGATA_S;
  ctx.beginPath(); ctx.moveTo(-260, 300); ctx.lineTo(-150, 300); ctx.lineTo(-110, 1100); ctx.lineTo(-260, 1100); ctx.fill();
  ctx.filter = "none";
  for (let i = 0; i < 16; i++) { const x = -190 + r() * 380, y = 560 + r() * 480; ink(ctx, [[x, y], [x + 30, y + 40 + r() * 30]], 1.8, { color: "#1c3d6a", seed: i, alpha: 0.6 }); } // dobras
  if (p.sujo) { ctx.filter = "blur(10px)"; for (let i = 0; i < 12; i++) { ctx.fillStyle = "rgba(168,128,80,0.4)"; ctx.beginPath(); ctx.ellipse(-200 + r() * 400, 450 + r() * 600, 40, 24, 0, 0, 7); ctx.fill(); } }
  ctx.restore();
  // número de peito
  shape(ctx, [[-118, 640], [118, 636], [122, 800], [-122, 806]], "#f4efe2", 3.4, { seed: 620 });
  ctx.fillStyle = "#c2302a"; ctx.fillRect(-110, 646, 222, 26);
  ctx.font = "bold 96px Arial"; ctx.fillStyle = INK; ctx.textAlign = "center"; ctx.fillText(p.num || "1994", 0, 785);
  for (const [x, y] of [[-104, 690], [104, 688], [-106, 790], [106, 788]]) { ctx.fillStyle = "#9a9a9a"; ctx.beginPath(); ctx.arc(x, y, 5, 0, 7); ctx.fill(); }
  // alças da mochila
  for (const s of [-1, 1]) {
    shape(ctx, [[s * 120, 340], [s * 170, 346], [s * 196, 620], [s * 186, 860], [s * 150, 860], [s * 160, 620], [s * 140, 380]], ALCA, 3.4, { seed: 630 + s });
    ink(ctx, [[s * 176, 500], [s * 154, 506]], 2, { color: "#77737c", seed: 640 + s });
  }
  shape(ctx, [[-176, 560], [176, 560], [176, 590], [-176, 590]], ALCA, 3, { seed: 645 }); // tira do peito
  shape(ctx, [[-24, 552], [24, 552], [24, 598], [-24, 598]], "#b8b2a2", 2.4, { seed: 646 });
  // short preto na cintura
  shape(ctx, [[-204, 1240], [204, 1240], [210, 1460], [-210, 1460]], "#26262c", 4, { seed: 647 });
  shape(ctx, [[-204, 1230], [204, 1230], [204, 1262], [-204, 1262]], "#3a3a44", 3, { seed: 648 });
}

// braços: retorna função que recebe (ctx) e desenha; modos: baixo, corre(fase), garrafa, garrafaBaixa, morcego, morde, acena, alivio
function bracos(ctx, modo, p, f) {
  const lado = (s, el, wr, mao) => {
    const sh = [s * 245, 420];
    tube(ctx, sh, el, 72, 56, PELE, 4.5, 300 + s);
    tube(ctx, el, wr, 56, 44, PELE, 4.5, 310 + s);
    ink(ctx, [[sh[0] + s * 10, sh[1] + 90], [el[0] - s * 6, el[1] - 60]], 2, { seed: 320 + s });
    if (mao === "punho") punho(ctx, wr[0], wr[1], 1.1, 330 + s);
    else if (mao) mao(wr);
  };
  if (modo === "corre") {
    const a = Math.sin(f);
    for (const [s, fwd] of [[-1, (1 - a) / 2], [1, (1 + a) / 2]]) lado(s, [s * lerp(300, 240, fwd), lerp(780, 740, fwd)], [s * lerp(330, 130, fwd), lerp(1010, 620, fwd)], (w) => punho(ctx, w[0], w[1], lerp(1, 1.25, fwd), 330 + s));
  } else if (modo === "baixo") {
    for (const s of [-1, 1]) lado(s, [s * 300, 760], [s * 300, 1080], "punho");
  } else if (modo === "acena") {
    const w = Math.sin(f) * 0.25;
    for (const s of [-1, 1]) lado(s, [s * 420, 150], [s * (470 + w * s * 60), -230], (wr) => maoAberta(ctx, wr[0], wr[1] - 40, 1.35, s * (0.25 + w), 700 + s));
  } else if (modo === "alivio") {
    for (const s of [-1, 1]) lado(s, [s * 300, 760], [s * 200, 1000], "punho");
  }
}
// braços que ficam na frente do rosto (garrafa, morcego) são desenhados depois da cabeça
function bracosFrente(ctx, modo) {
  const lado = (s, el, wr) => { tube(ctx, [s * 245, 420], el, 72, 56, PELE, 4.5, 300 + s); tube(ctx, el, wr, 56, 44, PELE, 4.5, 310 + s); };
  if (modo === "garrafa") {
    lado(-1, [-330, 640], [-120, 360]);
    garrafa(ctx, -150, 380, 0.95, 0.67);
    punho(ctx, -120, 330, 1.25, 340, 0.4);
  } else if (modo === "garrafaBaixa") {
    lado(-1, [-320, 720], [-170, 620]);
    garrafa(ctx, -150, 690, 1.2, 0.25);
    punho(ctx, -165, 600, 1.2, 340, 0.2);
  } else if (modo === "morcego") {
    lado(1, [300, 700], [90, 420]);
    morcego(ctx, 60, 340, 1.5, -0.15, 0.55);
    punho(ctx, 90, 430, 1.2, 350, -0.3);
  } else if (modo === "morde") {
    lado(1, [290, 640], [70, 300]);
    morcego(ctx, 20, 220, 1.45, 0.1, 0.4);
    punho(ctx, 80, 300, 1.2, 350, -0.4);
  }
}

// busto do Mauro: modo dos braços, fase (corrida/aceno), parâmetros do rosto
export function busto(ctx, modo, f, p = {}) {
  const r = rng(9);
  const corre = modo === "corre";
  const bob = corre ? -Math.abs(Math.cos(f)) * 40 : 0;
  ctx.save(); ctx.translate(0, bob);
  if (["baixo", "corre", "acena", "alivio"].includes(modo)) {
    // braços que ficam atrás do tronco nas laterais
    tronco(ctx, p, r);
    bracos(ctx, modo, p, f);
  } else {
    tronco(ctx, p, r);
    const h = modo.startsWith("garrafa") ? 1 : -1; // braço que fica parado, caído do lado
    tube(ctx, [h * 245, 420], [h * 300, 760], 72, 56, PELE, 4.5, 301); tube(ctx, [h * 300, 760], [h * 300, 1080], 56, 44, PELE, 4.5, 311);
    punho(ctx, h * 300, 1080, 1.1, 333);
  }
  // pescoço/cabeça (com inclinação para "triste")
  ctx.save();
  if (p.tilt) { ctx.translate(0, 200); ctx.rotate(p.tilt); ctx.translate(0, -200 + Math.abs(p.tilt) * 120); }
  cabecaM(ctx, p);
  ctx.restore();
  bracosFrente(ctx, modo);
  ctx.restore();
}

// figurinha pequena (planos abertos): x,y = pés; s = escala (1 ≈ 300 px de altura)
export function figura(ctx, x, y, s, o = {}) {
  const { fase = 0, cor = REGATA, costas = false, bracosUp = 0 } = o;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const a = Math.sin(fase);
  const perna = (k) => { const ang = a * 0.35 * k; ctx.save(); ctx.translate(k * 12, -150); ctx.rotate(ang); shape(ctx, [[-14, 0], [14, 0], [12, 140], [24, 150], [-12, 152], [-12, 140]], PELE, 2.6, { seed: 700 + k }); shape(ctx, [[-16, 0], [16, 0], [16, 50], [-16, 50]], "#26262c", 2.2, { seed: 710 + k }); shape(ctx, [[-14, 136], [26, 140], [26, 154], [-14, 154]], "#e8e2d8", 2, { seed: 712 + k }); ctx.restore(); };
  perna(-1); perna(1);
  const braco = (k) => { ctx.save(); ctx.translate(k * 34, -262); ctx.rotate(bracosUp ? k * (2.6 + Math.sin(fase * 2) * 0.3) : -a * 0.4 * k); shape(ctx, [[-9, 0], [9, 0], [8, 100], [-8, 100]], PELE, 2.4, { seed: 720 + k }); ctx.restore(); };
  braco(-1); braco(1);
  shape(ctx, [[-34, -270], [34, -270], [30, -150], [-30, -150]], cor, 2.8, { seed: 730 });
  if (costas) shape(ctx, [[-26, -262], [26, -262], [24, -180], [-24, -180]], ALCA, 2.4, { seed: 731 });
  shape(ctx, [[-20, -330], [20, -330], [22, -282], [0, -270], [-22, -282]], PELE, 2.6, { seed: 732 });
  shape(ctx, [[-26, -320], [-22, -350], [0, -358], [22, -350], [26, -320], [32, -280], [-32, -280]], BONE, 2.6, { seed: 733 });
  ctx.restore();
}

// menina nômade com véu colorido e vestido (planos médios): pés em (x,y), altura ≈ 620*s
export function menina(ctx, x, y, s) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  shape(ctx, [[-70, -440], [70, -440], [120, 0], [-120, 0]], "#c8422f", 3.5, { seed: 800 });
  ctx.save(); clipTo(ctx, [[-70, -440], [70, -440], [120, 0], [-120, 0]]);
  for (let i = 0; i < 6; i++) { ctx.fillStyle = i % 2 ? "#e8a43a" : "#7a2a3a"; ctx.fillRect(-130, -360 + i * 70, 260, 14); }
  ctx.restore();
  for (const k of [-1, 1]) { ctx.save(); ctx.translate(k * 60, -420); ctx.rotate(k * 0.25); shape(ctx, [[-16, 0], [16, 0], [14, 200], [-14, 200]], "#c8422f", 3, { seed: 801 + k }); shape(ctx, [[-14, 196], [14, 196], [12, 236], [-12, 236]], "#9a5a3c", 2.4, { seed: 803 + k }); ctx.restore(); }
  shape(ctx, [[-70, -520], [-60, -600], [0, -630], [60, -600], [70, -520], [90, -420], [-90, -420]], "#2d4f8a", 3.5, { seed: 810 }); // véu
  shape(ctx, [[-40, -580], [40, -580], [44, -510], [0, -486], [-44, -510]], "#9a5a3c", 3, { seed: 811 }); // rosto
  ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(-16, -546, 4, 0, 7); ctx.arc(16, -546, 4, 0, 7); ctx.fill();
  ink(ctx, [[0, -546], [-6, -524], [2, -520]], 2, { seed: 812 }); ink(ctx, [[-10, -506], [10, -506]], 2, { seed: 813 });
  // cajado
  ink(ctx, [[110, -520], [130, 0]], 7, { color: "#6b4a2a", seed: 814, taper: false }); ink(ctx, [[110, -520], [130, 0]], 1.6, { seed: 815 });
  ctx.restore();
}

export function cabra(ctx, x, y, s, flip = 1, cor = "#3a3034") {
  ctx.save(); ctx.translate(x, y); ctx.scale(s * flip, s);
  for (const px of [-60, -40, 40, 60]) shape(ctx, [[px - 7, -70], [px + 7, -70], [px + 6, 0], [px - 6, 0]], cor, 2.2, { seed: 900 + px });
  shape(ctx, [[-90, -130], [60, -140], [92, -100], [80, -60], [-80, -60], [-100, -90]], cor, 3, { seed: 910 });
  shape(ctx, [[70, -130], [100, -190], [130, -186], [140, -150], [112, -130]], cor, 3, { seed: 911 });
  ink(ctx, [[104, -186], [90, -230], [74, -240]], 5, { color: "#b9a888", seed: 912 }); ink(ctx, [[118, -188], [110, -232], [96, -246]], 5, { color: "#b9a888", seed: 913 });
  shape(ctx, [[120, -150], [126, -120], [116, -118]], "#d8cfc0", 1.6, { seed: 914 });
  ctx.fillStyle = "#e0c060"; ctx.beginPath(); ctx.arc(116, -170, 3.5, 0, 7); ctx.fill();
  ctx.restore();
}
