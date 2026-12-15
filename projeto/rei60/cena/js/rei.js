// Dom Sebastião no estilo da referência: rosto da caricatura, cabelo ruivo-dourado, coroa, armadura de aço com
// filetes dourados, faixa vermelha e a cruz da Ordem de Cristo. Coordenadas da cabeça: rosto em (0,0), ombros y≈420.
import { ink, shape, clipTo, tube, rng, lerp, INK } from "./util.js";
import { cabeca, punho, corCabelo, PELE, PELE_SOMBRA } from "./personagem.js";

const ACO = "#9aa3b4", ACO_S = "#5f6779", ACO_C = "#dfe4ee", OURO = "#e2b43c", OURO_S = "#a8761c", VERMELHO = "#b52a2a", VERMELHO_S = "#7e1a1e";

export function coroa(ctx, y = -262, s = 1) {
  ctx.save(); ctx.translate(0, y); ctx.scale(s, s);
  const pts = [[-130, 40], [-138, -40], [-104, -10], [-70, -70], [-36, -14], [0, -96], [36, -14], [70, -70], [104, -10], [138, -40], [130, 40]];
  shape(ctx, pts, OURO, 4.5, { seed: 1001 });
  ctx.save(); clipTo(ctx, pts); ctx.filter = "blur(8px)"; ctx.fillStyle = OURO_S; ctx.fillRect(-140, 10, 280, 40); ctx.fillRect(-140, -100, 50, 150); ctx.restore();
  shape(ctx, [[-132, 6], [132, 6], [132, 40], [-132, 40]], OURO, 3.5, { seed: 1002 });
  for (const [x, c] of [[-80, "#c8263a"], [0, "#2a5bc0"], [80, "#2a9a5a"]]) shape(ctx, [[x - 12, 12], [x + 12, 12], [x + 14, 34], [x - 14, 34]], c, 2.4, { seed: 1003 + x });
  for (const [x, y] of [[-70, -70], [0, -96], [70, -70], [-138, -40], [138, -40]]) { ctx.fillStyle = "#f4eed8"; ctx.beginPath(); ctx.arc(x, y, 9, 0, 7); ctx.fill(); ink(ctx, [[x - 9, y], [x, y - 9], [x + 9, y], [x, y + 9]], 1.6, { closed: true, seed: x }); }
  ink(ctx, [[-110, -4], [-60, -30]], 2, { color: "#fff3c4", seed: 1010 }); ink(ctx, [[20, -60], [30, -24]], 2, { color: "#fff3c4", seed: 1011 });
  ctx.restore();
}

export function cabecaR(ctx, p0 = {}) {
  corCabelo(p0.cabeloCor || "#b2562a", "#f0b060");
  const p = { barba: false, dirt: 3, ...p0 };
  cabeca(ctx, p);
  if (p.crown) coroa(ctx);
  if (p.ferido) {
    shape(ctx, [[60, -150], [80, -150], [76, -90], [70, -40], [62, -90]], "#9e1219", 2.2, { seed: 1020 });
    shape(ctx, [[-90, 40], [-70, 30], [-60, 60], [-80, 70]], "#8a1418", 2, { seed: 1021 });
    ctx.save(); ctx.globalAlpha = 0.5; ctx.filter = "blur(10px)"; ctx.fillStyle = "#3a2a30";
    ctx.beginPath(); ctx.ellipse(-80, -60, 50, 30, 0, 0, 7); ctx.ellipse(70, 120, 40, 30, 0, 0, 7); ctx.fill(); ctx.restore();
  }
  if (p.sweat) { for (const [x, y] of [[100, -120], [-104, -60], [90, 40]]) shape(ctx, [[x, y], [x + 10, y + 22], [x + 4, y + 34], [x - 8, y + 26], [x - 6, y + 10]], "#d8f0ff", 2.2, { seed: x }); }
}

// armadura (peitoral com placas), ombreiras, faixa vermelha e cruz de Cristo
function armadura(ctx, r, p) {
  const torso = [[-80, 320], [-260, 380], [-280, 560], [-215, 850], [-196, 1120], [-206, 1460], [206, 1460], [196, 1120], [215, 850], [280, 560], [260, 380], [80, 320]];
  // gola de malha
  shape(ctx, [[-110, 300], [110, 300], [130, 400], [-130, 400]], "#6a7080", 3.5, { seed: 1100 });
  ctx.save(); clipTo(ctx, [[-110, 300], [110, 300], [130, 400], [-130, 400]]);
  for (let y = 300; y < 410; y += 12) for (let x = -130; x < 130; x += 12) { ctx.strokeStyle = "rgba(20,20,30,0.6)"; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(x + (y % 24 ? 6 : 0), y, 5, 0, 7); ctx.stroke(); }
  ctx.restore();
  shape(ctx, torso, ACO, 5, { seed: 1101 });
  ctx.save(); clipTo(ctx, torso);
  ctx.filter = "blur(22px)"; ctx.fillStyle = ACO_S; ctx.beginPath(); ctx.moveTo(-300, 300); ctx.lineTo(-150, 300); ctx.lineTo(-110, 1500); ctx.lineTo(-300, 1500); ctx.fill();
  ctx.fillStyle = ACO_C; ctx.beginPath(); ctx.ellipse(110, 620, 50, 190, -0.15, 0, 7); ctx.fill();
  ctx.filter = "none";
  ink(ctx, [[0, 380], [0, 1100]], 3, { seed: 1102 }); // aresta central do peitoral
  for (const y of [1120, 1220, 1320]) { ink(ctx, [[-206, y], [0, y + 30], [206, y]], 3.4, { seed: y }); ink(ctx, [[-200, y + 12], [0, y + 42], [200, y + 12]], 2.2, { color: OURO, seed: y + 1, taper: false }); }
  for (let i = 0; i < 18; i++) { const x = -200 + r() * 400, y = 420 + r() * 900; ink(ctx, [[x, y], [x + 14, y + 4]], 1.6, { seed: i, alpha: 0.5 }); } // arranhões
  if (p.sujo) { ctx.filter = "blur(12px)"; for (let i = 0; i < 12; i++) { ctx.fillStyle = "rgba(120,90,70,0.45)"; ctx.beginPath(); ctx.ellipse(-200 + r() * 400, 450 + r() * 800, 50, 30, 0, 0, 7); ctx.fill(); } }
  ctx.restore();
  ink(ctx, [[-230, 420], [-60, 380], [0, 480], [60, 380], [230, 420]], 4, { color: OURO, seed: 1103, taper: false }); // filete dourado do decote
  // cruz da Ordem de Cristo
  ctx.save(); ctx.translate(-90, 640); ctx.scale(0.9, 0.9);
  const cruz = [[-14, -70], [14, -70], [30, -96], [40, -26], [14, -14], [26, -14], [96, -30], [70, 0], [96, 30], [26, 14], [14, 14], [30, 96], [0, 70], [-30, 96], [-14, 14], [-26, 14], [-96, 30], [-70, 0], [-96, -30], [-26, -14], [-14, -14], [-40, -26], [-30, -96]];
  shape(ctx, cruz, "#c42026", 3, { seed: 1104, smoothen: false });
  shape(ctx, [[-6, -50], [6, -50], [6, 50], [-6, 50]], "#f4ecd8", 0); shape(ctx, [[-50, -6], [50, -6], [50, 6], [-50, 6]], "#f4ecd8", 0);
  ctx.restore();
  // faixa vermelha atravessada
  const fx = [[150, 360], [230, 420], [-120, 1150], [-210, 1130], [-190, 1050]];
  shape(ctx, fx, VERMELHO, 4, { seed: 1105 });
  ctx.save(); clipTo(ctx, fx); ctx.filter = "blur(10px)"; ctx.fillStyle = VERMELHO_S; ctx.fillRect(-250, 900, 500, 300); ctx.restore();
  for (let i = 0; i < 5; i++) ink(ctx, [[180 - i * 70, 420 + i * 150], [140 - i * 70, 440 + i * 150]], 2, { color: VERMELHO_S, seed: 1106 + i });
  // ombreiras em lâminas
  for (const s of [-1, 1]) {
    for (let k = 0; k < 3; k++) {
      const y = 360 + k * 58;
      const pts = [[s * 150, y], [s * 250, y - 30], [s * 330, y + 40], [s * 320, y + 90], [s * 170, y + 60]];
      shape(ctx, pts, ACO, 4, { seed: 1110 + k + s * 5 });
      ink(ctx, [[s * 175, y + 52], [s * 315, y + 82]], 2.4, { color: OURO, seed: 1120 + k + s, taper: false });
    }
  }
}

function capa(ctx) {
  shape(ctx, [[-250, 380], [-360, 600], [-400, 1500], [400, 1500], [360, 600], [250, 380]], VERMELHO, 4.5, { seed: 1130 });
  ctx.save(); clipTo(ctx, [[-250, 380], [-360, 600], [-400, 1500], [400, 1500], [360, 600], [250, 380]]);
  ctx.filter = "blur(14px)"; ctx.fillStyle = VERMELHO_S; for (const x of [-330, -270, 280, 340]) ctx.fillRect(x, 500, 26, 1000);
  ctx.restore();
}

function espada(ctx, x, y, ang, s = 1) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s);
  shape(ctx, [[-16, -60], [16, -60], [12, -700], [0, -760], [-12, -700]], ACO_C, 3.6, { seed: 1140 });
  ink(ctx, [[0, -80], [0, -700]], 2, { color: ACO_S, seed: 1141 });
  shape(ctx, [[-110, -60], [110, -60], [100, -38], [-100, -38]], OURO, 3.2, { seed: 1142 });
  shape(ctx, [[-14, -38], [14, -38], [14, 70], [-14, 70]], "#5a3420", 3, { seed: 1143 });
  ctx.fillStyle = OURO; ctx.beginPath(); ctx.arc(0, 84, 20, 0, 7); ctx.fill(); ink(ctx, [[-20, 84], [0, 64], [20, 84], [0, 104]], 2, { closed: true, seed: 1144 });
  ctx.restore();
}

// busto do rei: modo "baixo" (braços caídos) ou "espada" (ergue a espada com a direita da imagem)
export function bustoR(ctx, modo, p = {}) {
  const r = rng(13);
  if (p.capa !== false) capa(ctx);
  const braco = (s, el, wr, mao = "punho") => {
    tube(ctx, [s * 260, 440], el, 76, 60, ACO, 4.5, 1150 + s);
    tube(ctx, el, wr, 60, 50, ACO, 4.5, 1160 + s);
    ink(ctx, [[el[0] - 50, el[1] - 10], [el[0] + 50, el[1] + 10]], 3, { color: OURO, seed: 1170 + s });
    if (mao === "punho") punho(ctx, wr[0], wr[1], 1.15, 1180 + s);
  };
  if (modo === "espada") {
    armadura(ctx, r, p);
    braco(-1, [-300, 760], [-300, 1080]);
    braco(1, [400, 200], [380, -160], null);
    espada(ctx, 380, -160, 0.12, 1.1);
    punho(ctx, 380, -160, 1.2, 1190, 1.5);
  } else {
    armadura(ctx, r, p);
    braco(-1, [-300, 760], [-300, 1080]);
    braco(1, [300, 760], [300, 1080]);
  }
  ctx.save();
  if (p.tilt) { ctx.translate(0, 200); ctx.rotate(p.tilt); ctx.translate(0, -200); }
  cabecaR(ctx, p);
  ctx.restore();
}

// ---------- figuras de cenário ----------
// nobre / conselheiro de manto comprido (pés em x,y; altura ~ 600*s)
export function nobre(ctx, x, y, s, o = {}) {
  const { cor = "#3c2a50", barba = "#d8d4cc", curvado = 0, flip = 1 } = o;
  ctx.save(); ctx.translate(x, y); ctx.scale(s * flip, s); ctx.rotate(curvado * 0.25);
  shape(ctx, [[-90, 0], [-70, -380], [-40, -440], [40, -440], [70, -380], [90, 0]], cor, 3.5, { seed: 1200 });
  ink(ctx, [[0, -430], [0, 0]], 2.4, { color: OURO, seed: 1201 });
  shape(ctx, [[-50, -440], [50, -440], [54, -400], [-54, -400]], "#e8e0d0", 2.6, { seed: 1202 }); // gola
  ctx.save(); ctx.translate(0, -470 + curvado * 20); ctx.rotate(curvado * 0.5);
  shape(ctx, [[-36, -40], [36, -40], [40, 20], [0, 40], [-40, 20]], PELE, 3, { seed: 1203 });
  shape(ctx, [[-30, 10], [30, 10], [24, 90], [0, 110], [-24, 90]], barba, 2.6, { seed: 1204 });
  shape(ctx, [[-42, -40], [-30, -80], [30, -80], [42, -40]], "#1e1a24", 2.6, { seed: 1205 }); // gorro
  ink(ctx, [[4, -16], [24, 16], [6, 20]], 2.6, { seed: 1206 }); // nariz
  ctx.restore();
  // braços erguidos implorando
  if (o.implora) for (const k of [-1, 1]) { ctx.save(); ctx.translate(k * 60, -390); ctx.rotate(k * -2.4); shape(ctx, [[-16, 0], [16, 0], [12, 190], [-12, 190]], cor, 3, { seed: 1207 + k }); ctx.restore(); }
  ctx.restore();
}
// soldado com lança (silhueta colorida, pés em x,y; altura ~ 520*s)
export function soldado(ctx, x, y, s, o = {}) {
  const { fase = 0, cor = "#7a7f8c", lanca = true, mouro = false } = o;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const a = Math.sin(fase) * 0.3;
  for (const k of [-1, 1]) { ctx.save(); ctx.translate(k * 18, -220); ctx.rotate(a * k); shape(ctx, [[-14, 0], [14, 0], [12, 220], [-14, 220]], "#4a3a34", 2.4, { seed: 1300 + k }); ctx.restore(); }
  shape(ctx, [[-50, -400], [50, -400], [44, -210], [-44, -210]], mouro ? "#e8dcc4" : cor, 3, { seed: 1302 });
  if (!mouro) shape(ctx, [[-50, -400], [50, -400], [44, -300], [-44, -300]], ACO, 2.6, { seed: 1303 });
  shape(ctx, [[-24, -470], [24, -470], [26, -410], [-26, -410]], PELE, 2.6, { seed: 1304 });
  if (mouro) shape(ctx, [[-36, -460], [-30, -500], [0, -514], [30, -500], [36, -460]], "#f2ece0", 2.6, { seed: 1305 });
  else shape(ctx, [[-50, -456], [-34, -496], [0, -520], [34, -496], [50, -456], [30, -460], [-30, -460]], ACO, 2.6, { seed: 1306 });
  if (lanca) { ink(ctx, [[50, -330], [70, -900]], 6, { color: "#6a4a2a", seed: 1307, taper: false }); shape(ctx, [[70, -900], [84, -960], [58, -960]], ACO_C, 2, { seed: 1308 }); }
  ctx.restore();
}
// estandarte (pau + bandeira) — branca com o escudo azul de Portugal
export function estandarte(ctx, x, y, s, t = 0, cor = "#f2ece0") {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ink(ctx, [[0, 0], [0, -700]], 8, { color: "#5a3a20", seed: 1400, taper: false });
  const ond = (k) => Math.sin(t * 4 + k * 2) * 18;
  const pts = [[0, -690], [120, -700 + ond(1)], [240, -690 + ond(2)], [240, -470 + ond(2)], [120, -480 + ond(1)], [0, -470]];
  shape(ctx, pts, cor, 3, { seed: 1401 });
  shape(ctx, [[90, -630], [150, -630], [150, -560], [120, -530], [90, -560]], "#2a4fa8", 2.4, { seed: 1402 });
  ctx.restore();
}
// cavaleiro de perfil (silhueta), indo para a direita; pés do cavalo em y
export function cavaleiro(ctx, x, y, s, fase = 0, cor = "#120e12", turbante = false) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = cor; ctx.strokeStyle = cor;
  const b = Math.sin(fase * 2) * 10;
  ctx.translate(0, b);
  ctx.beginPath(); ctx.ellipse(0, -300, 190, 80, 0, 0, 7); ctx.fill(); // corpo do cavalo
  ctx.beginPath(); ctx.moveTo(150, -340); ctx.quadraticCurveTo(230, -470, 300, -470); ctx.lineTo(330, -420); ctx.quadraticCurveTo(260, -400, 200, -260); ctx.fill(); // pescoço e cabeça
  ctx.beginPath(); ctx.moveTo(-180, -330); ctx.quadraticCurveTo(-280, -300, -300, -200); ctx.lineTo(-270, -230); ctx.quadraticCurveTo(-240, -300, -170, -300); ctx.fill(); // rabo
  ctx.lineCap = "round"; ctx.lineWidth = 26;
  const pata = (px, k) => { const a = Math.sin(fase + k) * 0.7; ctx.beginPath(); ctx.moveTo(px, -260); const jx = px + Math.sin(a) * 90, jy = -260 + Math.cos(a) * 130; ctx.lineTo(jx, jy); ctx.lineTo(jx + Math.sin(a * 1.5 - 0.4) * 110, jy + 120 - b); ctx.stroke(); };
  pata(-130, 0); pata(-100, 2.4); pata(110, 1.2); pata(140, 3.6);
  // cavaleiro
  ctx.beginPath(); ctx.ellipse(0, -430, 50, 90, 0.15, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.arc(10, -540, 40, 0, 7); ctx.fill();
  if (turbante) { ctx.beginPath(); ctx.ellipse(10, -570, 50, 34, 0, 0, 7); ctx.fill(); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(40, -460); ctx.lineTo(260, -760); ctx.stroke(); }
  else { ctx.beginPath(); ctx.moveTo(-30, -560); ctx.lineTo(60, -560); ctx.lineTo(20, -620); ctx.fill(); ctx.beginPath(); ctx.moveTo(-40, -420); ctx.quadraticCurveTo(-200, -380, -260, -300); ctx.lineTo(-200, -330); ctx.quadraticCurveTo(-120, -380, -10, -400); ctx.fill(); } // capa ao vento
  ctx.restore();
}
export function canhao(ctx, x, y, s, flip = 1) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s * flip, s);
  shape(ctx, [[-180, -90], [200, -150], [210, -100], [-170, -40]], "#3a3a40", 4, { seed: 1500 });
  ink(ctx, [[-150, -80], [190, -138]], 3, { color: "#7a7a88", seed: 1501 });
  shape(ctx, [[196, -156], [220, -160], [224, -94], [204, -96]], "#2a2a30", 3, { seed: 1502 });
  for (const wx of [-90, 60]) { ctx.fillStyle = "#6a4a2a"; ctx.beginPath(); ctx.arc(wx, -20, 70, 0, 7); ctx.fill(); ink(ctx, [[wx - 70, -20], [wx, -90], [wx + 70, -20], [wx, 50]], 4, { closed: true, seed: wx }); for (let k = 0; k < 6; k++) ink(ctx, [[wx, -20], [wx + Math.cos(k) * 66, -20 + Math.sin(k) * 66]], 3, { seed: wx + k }); }
  ctx.restore();
}
export function galeao(ctx, x, y, s, t = 0) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(Math.sin(t * 1.3) * 0.03);
  shape(ctx, [[-320, -60], [-280, 40], [260, 40], [330, -80], [200, -40], [-200, -40], [-260, -140], [-330, -140]], "#5a3a24", 4, { seed: 1600 });
  for (let i = 0; i < 6; i++) { ctx.fillStyle = "#2a1a10"; ctx.fillRect(-200 + i * 70, -20, 24, 16); }
  ink(ctx, [[-260, -10], [300, -30]], 3, { color: OURO, seed: 1601, taper: false });
  for (const [mx, h] of [[-120, 560], [60, 640], [220, 420]]) {
    ink(ctx, [[mx, -40], [mx, -40 - h]], 8, { color: "#4a2e1c", seed: mx, taper: false });
    for (const [sy, w] of [[-80 - h * 0.25, 130], [-80 - h * 0.62, 100]]) {
      const pts = [[mx - w, sy - 120], [mx + w, sy - 120], [mx + w * 1.1, sy + 40], [mx, sy + 70], [mx - w * 1.1, sy + 40]];
      shape(ctx, pts, "#f2e6cc", 3.2, { seed: 1610 + mx + sy });
      if (sy > -80 - h * 0.3) { ctx.save(); ctx.translate(mx, sy - 30); ctx.scale(0.75, 0.75); shape(ctx, [[-14, -60], [14, -60], [14, -14], [60, -14], [60, 14], [14, 14], [14, 60], [-14, 60], [-14, 14], [-60, 14], [-60, -14], [-14, -14]], "#c42026", 2.4, { seed: 1620 + mx, smoothen: false }); ctx.restore(); }
    }
  }
  ctx.restore();
}
