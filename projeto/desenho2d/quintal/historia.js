// "A Turma do Quintal — O Tesouro da Ilha do Coqueiro" (~3 min).
// Quintal → música "Imagina" (o quintal vira navio pirata) → aventura no mar → Ilha do Coqueiro (tesouro errado,
// caranguejo, mapa de cabeça pra baixo, baú com biscoitos de estrela) → música "Volta pro quintal" → final + música "Tchau".
// Todos os horários vêm do JSON montado por audio/historia_plan.py (duração real de cada fala e música).
const D = Object.assign({ dur: 200, T: {}, falas: [], musicas: {} }, window.DATA || {});
const T = D.T, M = D.musicas;
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const blinkAt = (t, seed) => ((t * 0.29 + seed * 0.37) % 1) < 0.035;
const depth = (y) => 0.36 + (y - 800) * 0.0032;
const falas = D.falas;
const FD = (i) => falas[i].dur;
const inF = (t, i, a = 0, b = 0) => t >= falas[i].t0 + a && t <= falas[i].t0 + falas[i].dur + b;
const uF = (t, i) => clamp((t - falas[i].t0) / falas[i].dur);
const win = (t, a, b) => t >= a && t < b;

function voice(name, t) {
  for (const l of falas) {
    if (l.quem !== name && l.quem !== 'todos') continue;
    const i = Math.floor((t - l.t0) * 100);
    if (i >= 0 && i < l.env.length) { let s = 0, n = 0; for (let k = Math.max(0, i - 2); k <= Math.min(l.env.length - 1, i + 2); k++) { s += l.env[k]; n++; } return s / n; }
  }
  return 0;
}
function songAt(t) { for (const k of ['ida', 'volta', 'fim']) { const m = M[k]; if (m && t >= m.t0 && t < m.t0 + m.dur) return { k, m, u: t - m.t0 }; } return null; }
function songE(name, t) { const s = songAt(t); if (!s) return 0; const v = (s.m.boca || {})[name] || [], i = Math.floor(s.u * 100); if (i >= v.length) return 0; let a = 0; for (let k = -2; k <= 2; k++) a += v[Math.max(0, Math.min(v.length - 1, i + k))]; return a / 5; }
const beat = (t) => { const s = songAt(t); return s ? (s.u - s.m.beat0) * s.m.bpm / 60 : t * 2; };
// abertura: a animação do teste aprovado é esticada para caber as falas novas ([tempo real, tempo da animação])
let REAL = 0;
function warp(t) { const A = D.abertura; if (!A || t >= T.ida) return t; for (let i = 0; i + 1 < A.length; i++) if (t <= A[i + 1][0]) return lerp(A[i][1], A[i + 1][1], (t - A[i][0]) / Math.max(1e-3, A[i + 1][0] - A[i][0])); return Math.min(t, 22.59); }

// ---- mundos: quando cada um aparece ----
const TROCA1 = T.ida + (M.ida ? M.ida.refrao : 12) - 0.8, TROCA2 = T.volta + (M.volta ? M.volta.refrao : 12) - 0.8, TR = 3.2;   // a transformação (círculo mágico que cresce)
const IRIS = T.viagem;                                          // navio → ilha (íris que fecha e abre)
const SWAP = IRIS + 1.15;
const pirataK = (t) => sm((t - TROCA1 - 1.4) / 0.7) * (1 - sm((t - TROCA2 - 1.4) / 0.7));
function mundos(t) { // [mundo de baixo, mundo que está surgindo, raio do círculo]
  if (t < TROCA1) return ['quintal', null, 0];
  if (t < TROCA1 + TR) return ['quintal', 'navio', sm((t - TROCA1) / TR) * 1500];
  if (t < SWAP) return ['navio', null, 0];
  if (t < TROCA2) return ['ilha', null, 0];
  if (t < TROCA2 + TR) return ['ilha', 'quintal', sm((t - TROCA2) / TR) * 1500];
  return ['quintal', null, 0];
}

// ---- onde fica cada um: [t, x, y, escala opcional] ----
const P0 = { pingo: [760, 960], zuzu: [1150, 965], tata: [960, 985] };
const IL = { pingo: [720, 950], zuzu: [940, 975], tata: [500, 962] };
const X1 = [1000, 925], X2 = [1300, 948], X3 = [560, 948];
const ROLA = [[T.ondaBate + 0.3, 960], [T.ondaBate + 1.0, 380], [T.ondaBate + 1.9, 1450], [T.ondaBate + 2.6, 960]];
function circ(t0, t1, cx, cy, r, n) { const a = []; for (let k = 0; k <= n; k++) { const u = k / n, ang = Math.PI / 2 + u * Math.PI * 2 * 1.5; a.push([lerp(t0, t1, u), cx + Math.cos(ang) * r, cy + Math.sin(ang) * r * 0.25]); } return a; }
const PATH = {
  pingo: [[1.2, 270, 858], [2.2, 330, 880], [8.6, 330, 880], [11.0, 760, 960], [SWAP, 760, 960],
    [SWAP + 0.05, -260, 955], [SWAP + 0.2, -260, 955], [T.chega + 2.3, ...IL.pingo], [T.f18, ...IL.pingo], [T.f18 + 1.2, 780, 955],
    [T.anda2, 780, 955], [T.anda2 + 2.0, 1060, 965], [T.f27 + 0.7, 1060, 965], [T.corre + 2.2, 360, 990],
    [T.volta + 0.4, 360, 990], [T.volta + 3.0, ...P0.pingo]],
  zuzu: [[4.2, 1660, 798], [4.6, 1660, 810], [5.1, 1520, 875], [9.0, 1520, 875], [11.2, 1150, 965],
    [T.sobe, 1150, 965], [T.sobe + 1.0, 640, 940], [T.sobe + 1.15, 640, 940, 0.82], [T.sobe + 2.4, 560, 112, 0.55],
    [T.f16 + 0.6, 560, 112, 0.55], [T.f16 + 2.2, 1150, 965, depth(965)], [SWAP, 1150, 965],
    [SWAP + 0.05, -480, 975], [SWAP + 0.4, -480, 975], [T.chega + 2.3, ...IL.zuzu], [T.procura, ...IL.zuzu], [T.procura + 1.2, 1180, 945],
    [T.anda2, 1180, 945], [T.anda2 + 2.0, 1600, 985], [T.f25 - 0.3, 1600, 985], [T.f25 + 1.0, 1250, 975], [T.f27 + 0.7, 1250, 975], [T.corre + 2.3, 860, 985],
    [T.volta + 0.4, 860, 985], [T.volta + 3.0, ...P0.zuzu]],
  tata: [[7.3, 1180, 905], [10.2, 1180, 905], [11.3, 960, 985],
    ...ROLA.map(([t, x]) => [t, x, 985]), [SWAP, 960, 985],
    [SWAP + 0.05, -120, 962], [SWAP + 0.1, -120, 962], [T.chega + 2.3, ...IL.tata], [T.f19, ...IL.tata], [T.f19 + 2.6, X1[0], X1[1] - 18],
    [T.f22 + 1.6, X1[0], X1[1] - 18], [T.anda2 + 1.7, X2[0], X2[1] - 18], [T.belisca + 0.25, X2[0], X2[1] - 18],
    ...circ(T.belisca + 0.3, T.x3 - 0.1, X2[0], X2[1] + 5, 150, 8), [T.x3 + 0.3, X2[0] - 40, X2[1] + 10],
    [T.f27 + 0.7, X2[0] - 40, X2[1] + 10], [T.corre + 2.0, X3[0], X3[1] - 18], [T.bau, X3[0], X3[1] - 18], [T.bau + 0.5, 720, 958],
    [T.volta + 0.4, 720, 958], [T.volta + 3.0, ...P0.tata]],
};
function at(name, t) {
  const P = PATH[name]; const sc = (k) => k[3] !== undefined ? k[3] : depth(k[2]);
  if (t <= P[0][0]) return { x: P[0][1], y: P[0][2], s: sc(P[0]), moving: 0, dir: 0 };
  for (let i = 0; i + 1 < P.length; i++) {
    const a = P[i], b = P[i + 1];
    if (t <= b[0]) {
      const u = (t - a[0]) / Math.max(1e-3, b[0] - a[0]), d = Math.hypot(b[1] - a[1], b[2] - a[2]), mv = d > 1;
      return { x: lerp(a[1], b[1], mv ? u : 0), y: lerp(a[2], b[2], mv ? u : 0), s: lerp(sc(a), sc(b), mv ? u : 0), moving: mv ? 1 : 0, dir: Math.sign(b[1] - a[1]), speed: d / Math.max(0.05, b[0] - a[0]), u };
    }
  }
  const L = P[P.length - 1]; return { x: L[1], y: L[2], s: sc(L), moving: 0, dir: 0 };
}

// ---- poses ----
const UP2 = (p, w = 0) => { p.armL = [-80, -190, -92 + w, -250]; p.armR = [80, -190, 92 - w, -250]; };
function pose(name, t) {
  const A = at(name, t), v = voice(name, t < T.ida ? REAL : t), se = songE(name, t), S = songAt(t);
  const p = { t, blink: blinkAt(t, name.length), look: [0, 0], mouth: v, legs: [0, 0], tilt: 0, turn: 0, pirata: pirataK(t) };
  let dy = 0, lean = 0, sq = 1, rollBall = null, hold = null;
  const speaking = falas.find(l => t >= l.t0 && t <= l.t0 + l.dur + 0.1);
  if (speaking && speaking.quem !== name && speaking.quem !== 'todos' && t > 11) { const o = at(speaking.quem, t); p.turn = clamp((o.x - A.x) / 300, -0.8, 0.8); p.look = [p.turn, (o.y < A.y - 200) ? -0.8 : 0]; }
  const flying = name === 'zuzu' && A.moving && (A.s < 0.8 || (win(t, T.f16, T.f16 + 2.3)));
  if (A.moving && !flying) {
    const run = A.speed > 330 ? 1.6 : 1;
    const w = (t * 4.2 * run) * Math.PI; p.legs = [Math.max(0, Math.sin(w)), Math.max(0, -Math.sin(w))];
    dy = -Math.abs(Math.sin(w)) * 14 * run; lean = A.dir * 4 * run; p.turn = A.dir * 0.75; p.look = [A.dir * 0.8, 0]; p.tilt = A.dir * 3;
    const sw = Math.sin(w) * 22 * run;
    if (name === 'pingo') { p.armL = [-66, -112 + sw * 0.3, -60 + sw, -72]; p.armR = [66, -112 - sw * 0.3, 60 - sw, -72]; }
    if (name === 'zuzu') { p.armL = 10 + sw * 0.6; p.armR = 10 - sw * 0.6; }
    if (name === 'tata') { p.armL = [-74, -104, -72 + sw * 0.6, -76]; p.armR = [74, -104, 72 - sw * 0.6, -76]; }
  }
  if (flying) { const fl = Math.sin(t * 28); p.armL = p.armR = 40 + 50 * fl; p.tuft = 1; p.legs = [0.6, 0.6]; p.happy = 1; }

  // ===== abertura no quintal (igual ao teste aprovado) =====
  if (t < T.ida) {
    if (name === 'pingo') {
      if (t > 2.2 && t < 3.6) { const k = sm((t - 2.2) / 0.4) * (1 - sm((t - 3.3) / 0.3)); p.armL = [-80, lerp(-110, -200, k), lerp(-66, -100, k), lerp(-72, -262, k)]; p.armR = [80, lerp(-110, -200, k), lerp(66, 100, k), lerp(-72, -262, k)]; p.happy = k > 0.5 ? 1 : 0; }
      if (t > 11.6 && t < 14.2) p.armR = [76, -160, 104, -150];
      if (t > 18.2 && t < 21.6) { p.heart = sm((t - 18.6) / 0.4); const k = Math.sin((t - 18.2) * 3); p.armR = [80, -190, 96, -258]; p.armL = [-70, -130, -40 + k * 10, -110]; }
    }
    if (name === 'zuzu') {
      if (t > 4.6 && t < 5.1) { const u = (t - 4.6) / 0.5; dy = -Math.sin(u * Math.PI) * 70; p.armL = p.armR = 70; p.tuft = 1; }
      if (t > 14.4 && t < 16.3) { p.look = [0.3, -0.8]; p.tilt = -8; p.armL = 40 + 30 * Math.sin(t * 12); p.armR = 40 + 30 * Math.sin(t * 12 + 1); p.tuft = 0.8; p.happy = t > 15.4 ? 1 : 0; }
    }
    if (name === 'pingo' && t < 1.05) return { hidden: true };
    if (name === 'zuzu' && t < 3.95) return { hidden: true };
    if (name === 'tata') {
      if (t < 7.3) return { hidden: true };
      if (t < 7.9) { const u = sm((t - 7.3) / 0.45); dy = lerp(260, 0, u) - Math.sin(u * Math.PI) * 40; p.look = [0, -0.5]; p.mouth = 0.4; }
      if (t > 10.2 && t < 11.3) rollBall = (t - 10.2) / 1.1 * 720;
      if (t > 11.3 && t < 11.65) sq = 1 + 0.25 * Math.sin((t - 11.3) / 0.35 * Math.PI);
      if (t > 16.4 && t < 18) { const k = Math.sin(t * 16); p.armL = [-60, -130, -16 + k * 6, -126]; p.armR = [60, -130, 16 - k * 6, -126]; p.happy = 1; }
    }
    if (t > 21.8) { const u = (t - 21.8) / 0.8; dy = -Math.sin(u * Math.PI) * 60; p.happy = 1; if (name === 'zuzu') { p.armL = p.armR = 80; p.tuft = 1; } else UP2(p); }
  }

  // ===== no navio =====
  if (name === 'pingo') {
    if (inF(t, 8)) { const k = sm(uF(t, 8) * 5); p.armR = [76, lerp(-150, -230, k), lerp(70, 50, k), lerp(-90, -300, k)]; p.happy = uF(t, 8) > 0.6 ? 1 : 0; lean = -3; }
    if (win(t, T.mapa, T.f12)) { const up = inF(t, 11) ? Math.abs(Math.sin((t - T.f11) * 5)) * 14 : 0; p.armL = [-62, -140, -50, -158 - up]; p.armR = [62, -140, 50, -158 - up]; hold = { k: 'mapa', rot: 0 }; p.look = [0, 0.4]; if (inF(t, 11)) p.look = [0.2 * Math.sin(t * 3), -0.2]; }
  }
  if (name === 'zuzu') {
    if (inF(t, 9)) { const k = Math.sin(t * 14); p.armL = p.armR = 50 + 30 * k; p.tuft = 1; p.happy = uF(t, 9) > 0.55 ? 1 : 0; dy = -Math.abs(Math.sin((t - T.f9) * 6)) * 20; }
    if (inF(t, 12)) { p.armR = 110; p.look = [0, -1]; p.tilt = -6; }
    if (win(t, T.sobe + 2.4, T.f16 + 0.6)) { // lá em cima no cesto da gávea
      p.turn = 0.5; p.look = [0.8, 0]; p.armL = 10; p.armR = 70; hold = { k: 'luneta' };
      if (win(t, T.onda, T.f16 + 0.6)) { p.armR = 90; p.armL = 90; hold = null; p.look = [0.6, 0.3]; p.happy = 0; }
      if (inF(t, 13)) { p.tuft = 1; dy = -Math.abs(Math.sin((t - T.f13) * 7)) * 10; }
    }
  }
  if (name === 'tata') {
    if (inF(t, 10)) { const u = uF(t, 10); if (u < 0.55) { p.armL = [-96, -110, -62, -78]; p.armR = [96, -110, 62, -78]; lean = -2; } else { const k = Math.sin(t * 14); p.armL = [-60, -120, -18 + k * 8, -96]; p.armR = [60, -120, 18 - k * 8, -96]; p.look = [0, 0.7]; p.tilt = 8; } }
    if (inF(t, 14, 0, 0.6)) { p.armR = [96, -170, 150, -222]; p.turn = 0.6; p.look = [1, -0.4]; }
  }
  // a onda: todo mundo se segura; o Tatá vira bolinha e rola pelo convés
  if (inF(t, 15) || win(t, T.ondaBate, T.ondaBate + 2.8)) {
    if (name === 'pingo') { UP2(p, Math.sin(t * 20) * 10); lean = -8 * tiltAt(t) / 6; }
    if (name === 'tata' && t < T.ondaBate + 0.3) UP2(p);
  }
  if (name === 'tata' && win(t, T.ondaBate + 0.3, T.ondaBate + 2.6)) rollBall = (t - T.ondaBate - 0.3) * 900 * (A.dir || 1);
  if (name === 'tata' && inF(t, 16)) { const u = (t - T.f16) * 2.2; dy = -Math.abs(Math.sin(u * Math.PI)) * 60; UP2(p, Math.sin(t * 18) * 14); p.happy = 1; }

  // ===== na ilha =====
  if (name === 'pingo') {
    if (inF(t, 17) || win(t, T.f25 - 0.2, T.f26 + 1.0)) { p.armL = [-62, -140, -50, -158]; p.armR = [62, -140, 50, -158]; let rot = 0; if (t > T.vira) rot = sm((t - T.vira) / 0.8) * 180; hold = { k: 'mapa', rot: 180 - rot }; }
    if (inF(t, 17) && uF(t, 17) > 0.6) { p.armR = [90, -170, 150, -200]; p.look = [0.9, 0]; p.turn = 0.4; }
    if (inF(t, 22)) { p.armR = [96, -170, 160, -196]; p.turn = 0.7; p.look = [1, 0]; }
    if (inF(t, 26) && uF(t, 26) < 0.4) { p.armL = [-70, -230, -40, -300]; p.happy = 1; p.tilt = -8; hold = { k: 'mapa1', rot: 0 }; }
    if (inF(t, 26) && uF(t, 26) >= 0.4) { p.armL = [-96, -170, -160, -196]; p.turn = -0.7; p.look = [-1, 0]; }
    if (inF(t, 29)) { UP2(p); p.mouth = Math.max(p.mouth, 0.6); }
    if (inF(t, 32)) { p.heart = 1; p.happy = uF(t, 32) > 0.5 ? 1 : 0; }
  }
  if (name === 'zuzu') {
    if (inF(t, 18)) { p.armR = -30; p.armL = 60 + 20 * Math.sin(t * 14); p.look = [-0.5, 0.8]; p.tilt = 6; p.tuft = 1; }
    if (inF(t, 21)) { p.armL = p.armR = 80; lean = 6; p.tilt = 10; p.look = [-0.8, 0.3]; }
    if (inF(t, 25)) { p.armL = 60; p.tilt = -22 * sm(uF(t, 25) * 3); p.look = [-0.8, 0.3]; }
    if (inF(t, 30)) { const k = Math.sin(t * 16); p.armL = p.armR = 50 + 40 * k; p.tuft = 1; dy = -Math.abs(Math.sin((t - T.f30) * 8)) * 34; p.happy = 1; }
    if (inF(t, 33)) { p.armR = 100; p.turn = 0.6; p.look = [1, -0.9]; }
  }
  if (name === 'tata') {
    if (inF(t, 19)) { const k = Math.sin(t * 16); p.armL = [-60, -130, -16 + k * 6, -126]; p.armR = [60, -130, 16 - k * 6, -126]; p.happy = 1; }
    if (inF(t, 23)) { const k = Math.sin(t * 16); p.armL = [-60, -130, -16 + k * 6, -126]; p.armR = [60, -130, 16 - k * 6, -126]; p.happy = 1; }
    const dig = win(t, T.cava1, T.f20) || win(t, T.cava2, T.belisca) || win(t, T.cava3, T.f28 + 0.9);
    if (dig) { const k = Math.sin(t * 30); p.armL = [-60, -100, -40 + k * 20, -30 + k * 14]; p.armR = [60, -100, 40 - k * 20, -30 - k * 14]; lean = 0; p.look = [0, 1]; p.tilt = 6; dy = -Math.abs(k) * 6; }
    if (inF(t, 20)) { const u = t - T.f20; if (u < 2.6) { const k = sm(u / 0.3); p.armL = [-60, lerp(-110, -210, k), -36, lerp(-60, -290, k)]; p.armR = [60, lerp(-110, -210, k), 36, lerp(-60, -290, k)]; p.happy = 1; hold = { k: 'bota' }; } else { p.armL = [-60, -150, -36, -200]; p.armR = [60, -150, 36, -200]; p.look = [0, -0.6]; p.tilt = -10; hold = { k: 'bota' }; } }
    if (inF(t, 21, 0, 0.3) || win(t, T.f22, T.f22 + 0.4)) { p.armL = [-60, -150, -36, -200]; p.armR = [60, -150, 36, -200]; hold = { k: 'bota', peixe: 1 }; }
    if (win(t, T.belisca, T.x3)) { // beliscado! pula segurando o bumbum
      dy = -Math.abs(Math.sin((t - T.belisca) * 9)) * 70; p.armL = [-84, -70, -60, -40]; p.armR = [84, -70, 60, -40]; p.happy = 1; p.mouth = Math.max(p.mouth, 0.5); p.tilt = 10 * Math.sin(t * 9);
    }
    if (inF(t, 28)) { if (uF(t, 28) > 0.45) { const k = Math.abs(Math.sin(t * 14)); p.armL = [-60, -100, -30, -40 + k * 20]; p.armR = [60, -100, 30, -40 + k * 20]; p.look = [0, 1]; } }
    if (win(t, T.bau, T.bau + 0.5)) { dy = -Math.sin((t - T.bau) / 0.5 * Math.PI) * 60; UP2(p); }
  }
  if (inF(t, 27)) { dy = -Math.sin(uF(t, 27) * Math.PI) * 50; if (name === 'zuzu') p.armL = 100; else p.armL = [-96, -170, -160, -196]; p.turn = -0.6; p.look = [-1, 0]; }
  if (win(t, T.abre, T.f31)) { lean = (at('tata', t).x > A.x ? 1 : -1) * 0; p.look = [clamp((X3[0] - A.x) / 300, -1, 1), 0.4]; p.turn = clamp((X3[0] - A.x) / 400, -0.7, 0.7); }
  if (inF(t, 31)) { dy = -Math.sin(uF(t, 31) * Math.PI) * 60; p.happy = 1; if (name === 'zuzu') { p.armL = p.armR = 90; p.tuft = 1; } else UP2(p); }
  if (t > T.divide && t < D.dur) { // cada um com o seu biscoito de estrela
    hold = hold || { k: 'biscoito' };
    if (name === 'pingo' && !p.armR) p.armR = [70, -140, 80, -170];
    if (name === 'tata' && !p.armR) p.armR = [70, -130, 76, -160];
    if (name === 'zuzu' && p.armR === undefined) p.armR = 40;
  }

  // ===== de volta ao quintal =====
  if (name === 'tata' && inF(t, 34)) { const k = Math.sin(t * 10); p.armL = [-60, -110, -10 + k * 14, -96]; p.happy = 1; p.tilt = 6; }
  if (name === 'zuzu' && inF(t, 35)) { p.armR = 100; p.tuft = 1; p.look = [0.5, -0.6]; }
  if (name === 'pingo' && inF(t, 36)) { p.heart = 1; p.armL = [-80, -190, -92, -250]; p.happy = uF(t, 36) > 0.5 ? 1 : 0; dy = -Math.abs(Math.sin((t - T.f36) * 4)) * 20; }
  if (inF(t, 37)) { const w = Math.sin(t * 16) * 26; if (name === 'zuzu') p.armL = 80 + w; else p.armL = [-80, -200, -100 + w, -270]; p.happy = 1; }

  // ===== vida: respira, balança, gesticula ao falar e reage a quem fala =====
  let dx = 0;
  const seed = name.length * 1.7, parado = !A.moving && !flying && rollBall == null && !(name === 'zuzu' && A.s < 0.8);
  if (parado && !S && t > 1.2) {
    dy += -Math.abs(Math.sin(t * 2.2 + seed)) * 5;
    lean += 2.2 * Math.sin(t * 1.1 + seed);
    sq *= 1 + 0.025 * Math.sin(t * 2.6 + seed);
    dx += 10 * Math.sin(t * 0.55 + seed);                       // troca o peso de um pé pro outro
    p.tilt = (p.tilt || 0) + 4 * Math.sin(t * 1.4 + seed);
    if (v > 0.03) {                                              // falando: corpo e braços acompanham a voz
      const k = Math.min(1, v * 2.2), gi = Math.floor((t + seed) / 1.3) % 3, w = Math.sin(t * 7 + seed);
      dy -= Math.abs(Math.sin(t * 8.5)) * 12 * k; lean += 4 * k * Math.sin(t * 3.3);
      p.tilt += 6 * k * Math.sin(t * 5.2);
      if (p.armL === undefined && p.armR === undefined) {
        if (name === 'zuzu') { p.armL = gi === 1 ? 70 + 30 * w : 20 + 25 * w * k; p.armR = gi === 2 ? 80 - 30 * w : 25 - 20 * w * k; p.tuft = Math.max(p.tuft || 0, k); }
        else if (gi === 0) { p.armR = [80, -150, 120 + 14 * w, -190 - 18 * w]; }
        else if (gi === 1) { p.armL = [-70, -140, -40 + 12 * w, -140]; p.armR = [70, -140, 40 - 12 * w, -140]; }
        else { p.armL = [-80, -150, -120 - 14 * w, -200 + 16 * w]; p.armR = [80, -150, 120 + 14 * w, -200 + 16 * w]; }
      }
    } else if (speaking && speaking.quem !== name && t > 11) {   // ouvindo: concorda com a cabeça
      p.tilt += 5 * Math.sin(t * 6);
      if (Math.floor(t * 0.7 + seed) % 4 === 0) p.happy = 1;
    }
  }

  // ===== música: todo mundo dança no ritmo =====
  if (S && !(A.moving && !flying)) {
    const b = beat(t), ph = b * Math.PI, bar = Math.floor(b / 4);
    p.mouth = clamp(se * (name === 'tata' ? 0.95 : 1.1)); p.legs = [Math.max(0, Math.sin(ph)) * 0.7, Math.max(0, -Math.sin(ph)) * 0.7];
    dy = -Math.abs(Math.sin(ph)) * 18; lean = 5 * Math.sin(ph / 2); p.tilt = 7 * Math.sin(ph / 2 + 0.5); p.turn = 0.35 * Math.sin(ph / 4); p.look = [p.turn, 0];
    const tchau = S.k === 'fim' && S.u > S.m.dur - 7;
    if (name === 'pingo') { p.heart = 1; if (tchau) { const w = Math.sin(ph * 2) * 26; p.armR = [80, -200, 100 + w, -270]; p.armL = [-70, -130, -80, -170]; } else if (bar % 2 === 0) { const w = Math.sin(ph * 2) * 18; p.armL = [-80, -190, -92 + w, -250]; p.armR = [80, -190, 92 - w, -250]; } else { const c = Math.abs(Math.sin(ph)); p.armL = [-70, -120, -18 - 30 * c, -150]; p.armR = [70, -120, 18 + 30 * c, -150]; } }
    if (name === 'zuzu') { p.tuft = clamp(se * 1.3); const fl = 25 + 55 * Math.abs(Math.sin(ph)); p.armL = fl; p.armR = tchau ? 100 + 20 * Math.sin(ph * 2) : bar % 2 ? 90 - fl * 0.5 : fl; }
    if (name === 'tata') { const k = Math.sin(ph); p.armL = [-78, -150 - 20 * k, -84, -200 - 30 * k]; p.armR = tchau ? [80, -200, 100 + Math.sin(ph * 2) * 26, -270] : [78, -150 + 20 * k, 84, -200 + 30 * k]; }
    // coreografia: passinho pro lado, pulos no refrão, giradinha, e quem canta sozinho vem pra frente
    const fase = { pingo: 0, zuzu: Math.PI, tata: Math.PI / 2 }[name];
    dx = 46 * Math.sin(ph / 2 + fase);
    const ref = S.u >= S.m.refrao && S.u < S.m.dur - 1.5;
    if (ref && Math.floor(b) % 4 === 3) { const u = b % 1; dy = -Math.sin(u * Math.PI) * 70; sq = 1 + 0.12 * Math.sin(u * Math.PI); }
    if (bar % 4 === 3 && Math.floor(b) % 4 >= 2) { const u = ((b % 4) - 2) / 2; p.turn = Math.sin(u * Math.PI * 2) * 0.9; lean = 12 * Math.sin(u * Math.PI * 2); }
    if (se > 0.06 && ['pingo', 'zuzu', 'tata'].every(o => o === name || songE(o, t) < 0.03)) { dy -= 10 * sm(se * 4); p.happy = 1; }
    if (S.k === 'ida' && win(t, TROCA1, TROCA1 + TR)) { p.look = [0, -0.6]; p.happy = 0; }
    if (S.k !== 'ida' && hold && hold.k === 'biscoito') { /* continua segurando */ }
  }
  return { p, x: A.x + dx * A.s, y: A.y, dy, lean, sq, rollBall, s: A.s, hold };
}

// ---- objetos ----
function mapa(rot, w = 120) { // mapa do tesouro (desenhado de cabeça pra baixo: o "certo" é rot = 0)
  return `<g transform="rotate(${f(rot)})"><path d="M-${w / 2} -40 Q0 -50 ${w / 2} -40 L${w / 2 + 4} 40 Q0 32 -${w / 2 + 4} 42Z" fill="${G('#efdcae')}" stroke="${OL}" stroke-width="3.5"/>` +
    `<path d="M-30 -12 C -40 10, -10 24, 10 16 C 30 8, 34 -16, 14 -20 C -4 -24, -20 -24, -30 -12Z" fill="#b9cf8a" stroke="#6a4630" stroke-width="2"/>` +
    `<path d="M-46 28 q12 -8 20 0 q8 8 18 0" fill="none" stroke="#6a4630" stroke-width="2" stroke-dasharray="4 4"/><path d="M6 -4 l12 12 M18 -4 l-12 12" stroke="#c0392b" stroke-width="4" stroke-linecap="round"/>` +
    `<path d="M-40 -30 l0 10 M-44 -26 l8 0" stroke="#6a4630" stroke-width="2"/></g>`;
}
const biscoito = (r = 26, rot = 0) => `<g transform="rotate(${f(rot)})"><path d="${estrelaD(r)}" fill="${G('#e0a656')}" stroke="${OL}" stroke-width="3.5" stroke-linejoin="round"/><circle cx="${-r * 0.2}" cy="${-r * 0.15}" r="${r * 0.1}" fill="#fff1d0"/><circle cx="${r * 0.2}" cy="${r * 0.12}" r="${r * 0.1}" fill="#f7b6c8"/><circle cx="${r * 0.1}" cy="${-r * 0.4}" r="${r * 0.08}" fill="#bfe3f0"/></g>`;
function estrelaD(r) { let d = ''; for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? r * 0.5 : r; d += (k ? 'L' : 'M') + f(Math.cos(a) * rr) + ' ' + f(Math.sin(a) * rr); } return d + 'Z'; }
const bota = (peixe, t) => `<g><path d="M-26 -60 L18 -60 L22 -6 C 52 -6, 62 10, 56 20 L-30 20 C -34 -10, -30 -36, -26 -60Z" fill="${G('#7a5a3e')}" stroke="${OL}" stroke-width="3.5" stroke-linejoin="round"/><path d="M-28 -50 L20 -50" stroke="#5a3e28" stroke-width="5"/><path d="M-20 4 l6 6 M0 4 l6 6 M20 4 l6 6" stroke="#5a3e28" stroke-width="3"/>` +
  (peixe ? `<g transform="translate(-4 ${f(-60 - 22 * peixe)}) rotate(${f(Math.sin(t * 10) * 12)})"><ellipse rx="20" ry="13" fill="${G('#f08a3c')}" stroke="${OL}" stroke-width="3"/><path d="M14 0 l14 -10 l0 20Z" fill="#f08a3c" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/><circle cx="-9" cy="-3" r="3.5" fill="${OL}"/><path d="M-20 3 q4 3 6 0" stroke="${OL}" stroke-width="2.5" fill="none"/></g>` : '') + `</g>`;
function luneta() { return `<g transform="rotate(-8)"><rect x="0" y="-11" width="90" height="22" rx="5" fill="${G('#c99a3e')}" stroke="${OL}" stroke-width="3.5"/><rect x="62" y="-14" width="30" height="28" rx="5" fill="${G('#b0863a')}" stroke="${OL}" stroke-width="3.5"/><path d="M20 -11 l0 22 M44 -11 l0 22" stroke="#7a5a2a" stroke-width="3"/></g>`; }
function caranguejo(t, walk = 0) {
  const lg = Math.sin(t * 30) * 6 * walk;
  let s = `<g>`;
  for (const sx of [-1, 1]) for (const k of [0, 1, 2]) s += `<path d="M${sx * 18} ${-10 + k * 6} q${sx * 18} ${-8 + (k % 2 ? lg : -lg)} ${sx * 30} 8" fill="none" stroke="${OL}" stroke-width="7" stroke-linecap="round"/><path d="M${sx * 18} ${-10 + k * 6} q${sx * 18} ${-8 + (k % 2 ? lg : -lg)} ${sx * 30} 8" fill="none" stroke="#d9523a" stroke-width="3.5" stroke-linecap="round"/>`;
  s += `<ellipse cx="0" cy="-14" rx="32" ry="20" fill="${G('#d9523a')}" stroke="${OL}" stroke-width="3.5"/>`;
  for (const sx of [-1, 1]) { const op = Math.abs(Math.sin(t * 12)) * 10; s += `<path d="M${sx * 26} -22 q${sx * 12} -18 ${sx * 24} -24" fill="none" stroke="${OL}" stroke-width="8"/><path d="M${sx * 26} -22 q${sx * 12} -18 ${sx * 24} -24" fill="none" stroke="#d9523a" stroke-width="4"/><g transform="translate(${sx * 52} -48)"><path d="M0 0 C ${sx * 20} -6, ${sx * 22} -26, ${sx * 6} -30 L0 ${f(-14 + op * 0.4)} Z" fill="#e0603e" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/><path d="M0 0 C ${sx * -6} -10, ${sx * -4} -22, ${sx * 4} ${f(-22 + op)}" fill="#e0603e" stroke="${OL}" stroke-width="3"/></g>`; }
  s += `<path d="M-10 -32 l-2 -16 M10 -32 l2 -16" stroke="${OL}" stroke-width="3"/><circle cx="-12" cy="-50" r="6" fill="#fff" stroke="${OL}" stroke-width="2.5"/><circle cx="12" cy="-50" r="6" fill="#fff" stroke="${OL}" stroke-width="2.5"/><circle cx="-11" cy="-50" r="2.8" fill="${OL}"/><circle cx="13" cy="-50" r="2.8" fill="${OL}"/>`;
  s += `<path d="M-8 -8 q8 6 16 0" stroke="${OL}" stroke-width="2.5" fill="none"/></g>`;
  return s;
}
function bau(open, t) {
  let s = `<g><rect x="-80" y="-80" width="160" height="80" rx="8" fill="${G('#9a6236')}" stroke="${OL}" stroke-width="4"/><path d="M-50 -80 l0 80 M50 -80 l0 80" stroke="#e2bf5a" stroke-width="10"/><path d="M-50 -80 l0 80 M50 -80 l0 80" stroke="${OL}" stroke-width="2" opacity="0.5"/>`;
  s += `<path d="M-80 -50 L80 -50" stroke="#6a4024" stroke-width="3"/>`;
  if (open > 0.05) { s += `<ellipse cx="0" cy="-80" rx="76" ry="12" fill="#3a2414"/>`; s += `<circle cx="0" cy="-90" r="${f(140 * open * (1 + 0.06 * Math.sin(t * 8)))}" fill="url(#brilho)"/>`; for (let k = 0; k < 4; k++) s += `<g transform="translate(${-48 + k * 32} ${-86 - (k % 2) * 8})">${biscoito(18, k * 30)}</g>`; }
  const ang = -open * 110;
  s += `<g transform="rotate(${f(ang)} -80 -80)"><path d="M-82 -80 L-82 -110 Q0 -150 82 -110 L82 -80Z" fill="${G('#a86c3c')}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/><path d="M-50 -80 L-50 -128 M50 -80 L50 -128" stroke="#e2bf5a" stroke-width="10"/><rect x="-14" y="-92" width="28" height="26" rx="4" fill="#e2bf5a" stroke="${OL}" stroke-width="3"/><circle cx="0" cy="-82" r="4" fill="${OL}"/></g>`;
  return s + `</g>`;
}
function buraco(x, y, k, prof = 1) { // buraco na areia com monte de areia do lado
  if (k <= 0) return ''; const r = 72 * sm(k);
  return `<path d="M${f(x + 60)} ${f(y + 6)} C ${f(x + 70)} ${f(y - 40 * k)}, ${f(x + 160)} ${f(y - 40 * k)}, ${f(x + 170)} ${f(y + 6)}Z" fill="#d6b77c" stroke="${OL}" stroke-width="3"/>` +
    `<ellipse cx="${x}" cy="${y}" rx="${f(r)}" ry="${f(r * 0.3)}" fill="#c8a868" stroke="${OL}" stroke-width="3.5"/><ellipse cx="${x}" cy="${f(y + 3)}" rx="${f(r * 0.8)}" ry="${f(r * 0.2)}" fill="#5a4026"/>`;
}
function areiaVoando(t, x, y, a, b) {
  if (t < a || t > b + 0.8) return ''; let s = '';
  for (let k = 0; k < 18; k++) { const st = a + (k * 0.17) % Math.max(0.2, b - a), u = t - st; if (u < 0 || u > 0.8) continue; const sx = k % 2 ? 1 : -1, vx = sx * (120 + (k % 5) * 50), vy = -(380 + (k % 4) * 80); s += `<circle cx="${f(x + vx * u)}" cy="${f(y - 20 + vy * u + 900 * u * u)}" r="${6 + (k % 3) * 3}" fill="#d6b77c" stroke="${OL}" stroke-width="2"/>`; }
  return s;
}
function brilhos(t, t0, cx, cy, dur = 2.2, n = 26, spread = 300) {
  const u = t - t0; if (u < 0 || u > dur) return '';
  let s = ''; for (let k = 0; k < n; k++) { const a = k * 2.4, r = 60 + u * (spread + (k % 5) * 90); s += `<path transform="translate(${f(cx + Math.cos(a) * r)} ${f(cy + Math.sin(a) * r * 0.7)}) rotate(${f(u * 200 + k * 20)}) scale(${f((1 - u / dur) * (0.8 + (k % 3) * 0.3))})" d="M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4Z" fill="${['#fff3c0', '#ffd0e0', '#c8f0ff'][k % 3]}" stroke="#b7791c" stroke-width="2"/>`; }
  return s;
}
function anelMagico(t, t0, r) { // estrelinhas na borda do círculo da transformação
  if (r <= 0 || r > 1450) return ''; let s = '';
  for (let k = 0; k < 40; k++) { const a = k / 40 * Math.PI * 2 + t * 0.8; s += `<path transform="translate(${f(960 + Math.cos(a) * r)} ${f(760 + Math.sin(a) * r)}) rotate(${f(t * 160 + k * 30)}) scale(${f(1 + 0.4 * Math.sin(t * 9 + k))})" d="M0 -18 L5 -5 L18 0 L5 5 L0 18 L-5 5 L-18 0 L-5 -5Z" fill="${['#fff3c0', '#ffd0e0', '#c8f0ff'][k % 3]}" stroke="#b7791c" stroke-width="2.4"/>`; }
  return s;
}
function porta(x0, x1, yb, ytop, open) {
  const w = x1 - x0, k = 1 - open * 0.88;
  return `<g transform="translate(${x0} 0) scale(${f(k)} 1) translate(${-x0} 0)"><path d="M${x0} ${yb} L${x0} ${ytop + 40} Q${x0 + w / 2} ${ytop - 50} ${x1} ${ytop + 40} L${x1} ${yb}Z" fill="${G('#b07a46')}" stroke="${OL}" stroke-width="4"/>` +
    `<path d="M${x0 + w * 0.33} ${ytop + 10} L${x0 + w * 0.33} ${yb} M${x0 + w * 0.66} ${ytop + 10} L${x0 + w * 0.66} ${yb}" stroke="#7a5230" stroke-width="3"/><circle cx="${x1 - 16}" cy="${(yb + ytop) / 2 + 20}" r="7" fill="#e8c45a" stroke="${OL}" stroke-width="3"/></g>`;
}
function terra(t) {
  let s = ''; const u = t - 7.3; if (u < 0 || u > 1.2) return s;
  for (let k = 0; k < 14; k++) { const a = -Math.PI * (0.15 + 0.7 * (k / 13)), v = 260 + (k % 3) * 80; s += `<circle cx="${f(1180 + Math.cos(a) * v * u)}" cy="${f(890 + Math.sin(a) * v * u + 500 * u * u)}" r="${7 + (k % 3) * 3}" fill="#8a6440" stroke="${OL}" stroke-width="2"/>`; }
  return s;
}
// a onda gigante que vem do lado direito
function onda(t) {
  const a = T.onda, b = T.ondaBate; if (t < a || t > b + 0.6) return '';
  const k = t < b ? sm((t - a) / (b - a)) : 1 - sm((t - b) / 0.5);
  const top = lerp(760, 250, k), x0 = lerp(1500, 1050, k);
  const cur = `M${f(x0)} 760 C ${f(x0 + 40)} ${f(top + 160)}, ${f(x0 + 60)} ${f(top)}, ${f(x0 + 260)} ${f(top)} C ${f(x0 + 380)} ${f(top)}, ${f(x0 + 420)} ${f(top + 90)}, ${f(x0 + 350)} ${f(top + 120)} C ${f(x0 + 330)} ${f(top + 70)}, ${f(x0 + 280)} ${f(top + 60)}, ${f(x0 + 250)} ${f(top + 100)} C ${f(x0 + 400)} ${f(top + 160)}, 1960 ${f(top + 200)}, 1960 ${f(top + 260)} L1960 760Z`;
  return `<g clip-path="url(#cpAcimaAmurada)"><path d="${cur}" fill="${G('#4f95b4')}" stroke="${OL}" stroke-width="4"/><path d="M${f(x0 + 120)} ${f(top + 40)} q60 -30 140 -10" stroke="#e8f6f4" stroke-width="10" fill="none" stroke-linecap="round"/>` +
    `<path d="M${f(x0 + 60)} ${f(top + 200)} q80 -20 160 10 M${f(x0 + 300)} ${f(top + 260)} q80 -20 160 10" stroke="#cdeaec" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.8"/></g>`;
}
function respingo(t) { // a onda estoura no convés
  const u = t - T.ondaBate; if (u < 0 || u > 1.6) return '';
  let s = `<rect x="-200" y="-200" width="2400" height="1500" fill="#e8f6f4" opacity="${f(0.55 * (1 - sm(u / 0.7)))}"/>`;
  for (let k = 0; k < 40; k++) { const a = -Math.PI * (0.05 + 0.9 * ((k * 7) % 40) / 40), v = 500 + (k % 5) * 150; s += `<ellipse cx="${f(1300 + Math.cos(a) * v * u - 400 * u)}" cy="${f(640 + Math.sin(a) * v * u + 900 * u * u)}" rx="${10 + (k % 3) * 5}" ry="${14 + (k % 3) * 6}" fill="#bfe3f0" stroke="#2f6a85" stroke-width="2.5"/>`; }
  return s;
}
const tiltAt = (t) => { const u = t - T.ondaBate; return (u < 0 || u > 3.2) ? 0 : 7 * Math.sin(u * Math.PI * 2 * 0.6) * Math.exp(-u * 0.5); };
const cesto = () => `<path d="M458 40 L662 40 L640 124 L480 124Z" fill="${G('#8a6446')}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/><path d="M470 66 L650 66 M476 96 L644 96" stroke="#6a4630" stroke-width="4"/>`;

// props de cada mundo (ficam atrás dos personagens)
function propsMundo(nome, t) {
  if (nome === 'quintal') {
    let s = porta(195, 345, 860, 700, sm((t - 0.9) / 0.4)) + porta(1610, 1710, 800, 680, sm((t - 3.9) / 0.4));
    return s + terra(t);
  }
  if (nome === 'navio') return `<rect x="-1200" y="-900" width="4400" height="902" fill="#7fb2d0"/><rect x="540" y="-160" width="40" height="150" fill="#7a5236" stroke="${OL}" stroke-width="2.4"/><path d="M580 -150 q40 ${f(-10 + Math.sin(t * 6) * 8)} 90 0 q-6 22 0 44 q-50 ${f(-8 + Math.sin(t * 6 + 1) * 8)} -90 0Z" fill="#2a2226" stroke="${OL}" stroke-width="3"/><circle cx="622" cy="-128" r="9" fill="#f3e9d2"/>` + onda(t);
  if (nome === 'ilha') {
    let s = `<path d="M${X1[0] - 26} ${X1[1] - 12} l52 24 M${X1[0] + 26} ${X1[1] - 12} l-52 24" stroke="#b03a2a" stroke-width="9" stroke-linecap="round" opacity="${t < T.cava1 + 0.6 ? 1 : 0}"/>`;
    s += buraco(X1[0], X1[1], sm((t - T.cava1) / 2.2));
    s += buraco(X2[0], X2[1], sm((t - T.cava2) / 1.6));
    s += buraco(X3[0], X3[1], sm((t - T.cava3) / 1.4));
    if (t > T.f22 + 0.4) s += `<g transform="translate(${X1[0] - 120} ${X1[1] + 12}) rotate(-80) scale(0.62)">${bota(1, t)}</g>`;
    // baú subindo do buraco
    if (t > T.bau) { const k = sm((t - T.bau) / 1.0); s += `<g transform="translate(${X3[0]} ${f(X3[1] + 4 + (1 - k) * 70)}) scale(0.62)">${bau(sm((t - T.abre) / 0.8), t)}</g>`; }
    return s;
  }
  return '';
}
// coisas na frente dos personagens
function frente(t) {
  let s = '';
  const W = mundos(t);
  if (W[0] === 'quintal' && !W[1] && t < T.ida + 3) s += brilhos(t, 21.8, 940, 760);
  if (W[0] === 'navio' || W[1] === 'navio') {
    if (win(t, T.sobe + 1.3, T.f16 + 2.3)) s += cesto();
    s += respingo(t);
  }
  if (W[0] === 'ilha') {
    s += areiaVoando(t, X1[0], X1[1], T.cava1, T.f20 - 0.1) + areiaVoando(t, X2[0], X2[1], T.cava2, T.belisca) + areiaVoando(t, X3[0], X3[1], T.cava3, T.f28 + 0.9);
    // bota saindo do buraco até a mão do Tatá é desenhada junto com ele; o caranguejo:
    if (win(t, T.belisca - 0.2, T.x3)) { const A = at('tata', t), P = pose('tata', t), s0 = A.s; s += `<g transform="translate(${f(A.x + 30 * s0)} ${f(A.y + P.dy * s0 - 30 * s0)}) rotate(${f(30 + Math.sin(t * 14) * 25)}) scale(${f(s0 * 0.9)})">${caranguejo(t)}</g>`; }
    if (win(t, T.x3, T.x3 + 3)) { const u = t - T.x3, x = X2[0] + 40 + u * 420, y = X2[1] + 30 - Math.max(0, Math.sin(Math.min(u, 0.5) / 0.5 * Math.PI)) * 60 + Math.min(u, 0.5) * 20; s += `<g transform="translate(${f(x)} ${f(y)}) scale(${f(depth(y) * 0.9)})">${caranguejo(t, 1)}</g>`; }
    // biscoitos voando do baú para as mãos
    if (win(t, T.f31, T.divide + 0.1)) {
      const u = sm((t - T.f31) / (T.divide - T.f31));
      for (const n of ['pingo', 'zuzu', 'tata']) { const A = at(n, T.divide), h = maoMundo(n, T.divide), x = lerp(X3[0], h[0], u), y = lerp(X3[1] - 60, h[1], u) - Math.sin(u * Math.PI) * 260; s += `<g transform="translate(${f(x)} ${f(y)}) scale(${f(A.s)})">${biscoito(26, u * 540)}</g>`; }
    }
    if (win(t, T.abre, T.abre + 2.4)) s += brilhos(t, T.abre + 0.3, X3[0], X3[1] - 80, 2.2, 22, 220);
  }
  if (W[1]) s += anelMagico(t, 0, W[2]);
  if (win(t, TROCA1 - 0.2, TROCA1 + 2)) s += brilhos(t, TROCA1 - 0.2, 960, 760, 2.0, 30, 380);
  if (win(t, TROCA2 - 0.2, TROCA2 + 2)) s += brilhos(t, TROCA2 - 0.2, 960, 760, 2.0, 30, 380);
  return s;
}

// posição da mão direita (para segurar objetos)
function maoLocal(n, p) {
  if (n === 'zuzu') { const a = p.armR == null ? -10 : p.armR, ang = -a * Math.PI / 180, px = 112 - 62, py = -84 + 130; return [62 + px * Math.cos(ang) - py * Math.sin(ang), -130 + px * Math.sin(ang) + py * Math.cos(ang)]; }
  if (p.armR) return [p.armR[2], p.armR[3]];
  return n === 'pingo' ? [66, -70] : [70, -72];
}
function maoMundo(n, t) { const P = pose(n, t); const h = maoLocal(n, P.p); return [P.x + h[0] * P.s, P.y + (P.dy + h[1]) * P.s]; }

function drawChar(name, t) {
  const P = pose(name, t); if (P.hidden) return '';
  const { p, x, y, dy, lean, sq, s, hold } = P;
  if (P.rollBall !== null && P.rollBall !== undefined) return shadow(x, 70 * s, y) + `<g transform="translate(${f(x)} ${f(y - Math.abs(Math.sin(P.rollBall / 80)) * 20)}) scale(${f(s)})">${tata({ t, ball: true, ballR: 80, roll: P.rollBall })}</g>`;
  const fn = name === 'pingo' ? pingo : name === 'zuzu' ? zuzu : tata;
  let obj = '';
  if (hold) {
    if (hold.k === 'mapa' || hold.k === 'mapa1') { obj = `<g transform="translate(0 -168)">${mapa(hold.rot || 0)}</g>`; if (hold.k === 'mapa1') { const h = p.armR ? [p.armR[2], p.armR[3]] : [66, -70]; obj = `<g transform="translate(${h[0]} ${h[1]}) scale(0.7)">${mapa(180)}</g>`; } }
    else if (hold.k === 'luneta') obj = `<g transform="translate(${f(30 + (p.turn || 0) * 28)} -232)">${luneta()}</g>`;
    else if (hold.k === 'bota') { const u = clamp((t - T.f20) / 0.4); obj = `<g transform="translate(0 ${f(lerp(-40, -300, u))})">${bota(hold.peixe ? sm((t - T.f21) / 0.3) : 0, t)}</g>`; }
    else if (hold.k === 'biscoito') { const h = maoLocal(name, p); obj = `<g transform="translate(${f(h[0])} ${f(h[1] - 10)})">${biscoito(28, Math.sin(t * 2) * 10)}</g>`; }
  }
  const body = fn(p);
  const front = hold && hold.k === 'luneta' ? body + obj : hold && hold.k === 'mapa' ? body + obj : body + obj;
  let g = `<g transform="translate(${f(x)} ${f(y + dy * s)}) scale(${f(s)}) rotate(${f(lean)}) scale(${f(1 / Math.sqrt(sq))} ${f(sq)})">${front}</g>`;
  if (name === 'tata' && t > 7.2 && t < 8.0) g = `<g clip-path="url(#cpBuraco)">${g}</g>`;
  const noAr = name === 'zuzu' && s < 0.8 && t > T.sobe + 1; // voando/no cesto: sem sombra no chão
  return (noAr ? '' : shadow(x, (name === 'tata' ? 95 : 85) * s, y)) + g;
}
const shadow = (x, w, y) => `<ellipse cx="${f(x)}" cy="${f(y + 2)}" rx="${f(w)}" ry="${f(w * 0.16)}" fill="#3a3a18" opacity="0.33" filter="url(#sombraChao)"/>`;

// ---- câmera: [início, cx, cy, zoom inicial, zoom final] ----
const I = T.ida, V = T.volta, F = T.fim;
const SHOTS = [[0, 960, 560, 1.0, 1.0], [1.0, 360, 760, 2.1, 2.2], [3.9, 1600, 760, 2.0, 2.1], [7.0, 1180, 790, 2.0, 2.15], [8.4, 960, 700, 1.25, 1.3],
  [11.4, 900, 850, 1.85, 1.9], [14.3, 1150, 800, 2.6, 2.7], [16.3, 960, 820, 2.6, 2.7], [18.1, 760, 790, 2.5, 2.6], [21.7, 900, 820, 1.6, 1.7],
  // música "Imagina": dança e o quintal vira navio
  [I, 900, 760, 1.35, 1.45], [I + 4.5, 900, 820, 1.9, 2.0], [TROCA1 - 0.6, 960, 600, 1.0, 1.0], [TROCA1 + TR + 1, 900, 820, 1.7, 1.8], [I + 24, 960, 620, 1.08, 1.15],
  // navio
  [T.navio0, 960, 700, 1.2, 1.25], [T.f8, 760, 780, 2.4, 2.5], [T.f9, 1150, 790, 2.4, 2.5], [T.f10, 960, 810, 2.4, 2.5], [T.mapa, 760, 800, 2.2, 2.5],
  [T.f12, 1000, 700, 1.4, 1.4], [T.sobe, 820, 540, 1.1, 1.15], [T.f13, 590, 40, 2.2, 2.4], [T.x1, 1100, 560, 1.1, 1.1], [T.f15, 960, 680, 1.25, 1.3],
  [T.ondaBate, 960, 620, 1.1, 1.12], [T.f16, 960, 800, 1.9, 2.1], [T.f16 + 2.0, 960, 640, 1.15, 1.2],
  // ilha
  [SWAP, 960, 580, 1.0, 1.05], [T.f17, 720, 790, 2.2, 2.3], [T.procura, 1000, 740, 1.4, 1.45], [T.f18, 1100, 780, 2.0, 2.1], [T.f19, 860, 740, 1.5, 1.5],
  [T.cava1, 1000, 760, 2.2, 2.4], [T.f20, 1000, 700, 1.9, 2.0], [T.f21, 1080, 740, 1.8, 1.9], [T.f22, 860, 770, 1.6, 1.6], [T.anda2, 1200, 640, 1.1, 1.15],
  [T.f23, 1300, 760, 2.0, 2.1], [T.belisca, 1300, 700, 1.4, 1.45], [T.f25, 1150, 780, 1.8, 1.9], [T.vira, 1060, 760, 2.6, 2.7], [T.f26, 1060, 780, 2.2, 2.3],
  [T.f27, 1100, 700, 1.4, 1.4], [T.corre, 900, 620, 1.05, 1.1], [T.cava3, 560, 760, 2.0, 2.2], [T.bau, 560, 770, 1.6, 1.7], [T.f29, 420, 790, 2.2, 2.3],
  [T.f30, 820, 790, 2.2, 2.3], [T.abre, 560, 760, 1.9, 2.1], [T.f31, 600, 700, 1.4, 1.5], [T.f32, 400, 780, 2.0, 2.1], [T.tarde, 960, 600, 1.1, 1.15], [T.f33, 860, 780, 2.0, 2.1],
  // música "Volta pro quintal"
  [V, 960, 640, 1.15, 1.2], [V + 4, 960, 800, 1.8, 1.9], [TROCA2 - 0.6, 960, 600, 1.0, 1.0], [TROCA2 + TR + 1, 960, 800, 1.7, 1.8], [V + 18, 960, 660, 1.2, 1.25],
  // final no quintal + música "Tchau"
  [T.f34, 960, 810, 2.3, 2.4], [T.f35, 1150, 790, 2.3, 2.4], [T.f36, 760, 790, 2.3, 2.4], [T.f37, 960, 700, 1.3, 1.35],
  [F, 960, 760, 1.35, 1.45], [F + 7, 900, 820, 1.9, 2.0], [F + 13, 960, 640, 1.15, 1.2], [D.dur - 9, 960, 560, 1.0, 1.0]];
SHOTS.sort((a, b) => a[0] - b[0]);
function cam(t) {
  let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1][0] <= t) i++;
  const c = SHOTS[i], t1 = i + 1 < SHOTS.length ? SHOTS[i + 1][0] : D.dur, u = sm((t - c[0]) / Math.max(0.1, t1 - c[0]));
  let shake = 0; if (t > 7.0 && t < 7.6) shake = Math.sin(t * 90) * 6;
  if (t > T.ondaBate && t < T.ondaBate + 0.8) shake = Math.sin(t * 80) * 10 * (1 - (t - T.ondaBate) / 0.8);
  const naNavio = mundos(t)[0] === 'navio' || mundos(t)[1] === 'navio';
  let z = lerp(c[3], c[4], u); if (naNavio) z = Math.max(z, 1.12);
  const hw = 960 / z, hh = 540 / z, topo = naNavio && mundos(t)[1] !== 'navio' ? 260 : 0;
  return [clamp(c[1] + (u - 0.5) * 24 + shake, hw, 1920 - hw), clamp(c[2], hh - topo, 1080 - hh), z];
}

const IMG = { quintal: 'iq', navio: 'in', ilha: 'ii' };
function frame(t) {
  REAL = Math.floor(t * 12) / 12; t = warp(t);
  const tc = t < T.ida ? warp(REAL) : Math.floor(t * 12) / 12;
  const [cx, cy, z] = cam(t);
  const W = mundos(tc);
  // balanço do navio
  const naNavio = W[0] === 'navio' || W[1] === 'navio';
  const rock = naNavio ? Math.sin(t * 1.4) * 1.3 * (W[1] === 'navio' ? sm((t - TROCA1) / TR) : 1) + tiltAt(t) : 0;
  document.getElementById('mundo').setAttribute('transform', `translate(960 540) scale(${f(z * 1000) / 1000}) translate(${f(-cx)} ${f(-cy)}) rotate(${f(rock * 100) / 100} 960 900)`);
  for (const [n, id] of Object.entries(IMG)) {
    const g = document.getElementById('w_' + n);
    const vis = n === W[0] || n === W[1];
    g.setAttribute('display', vis ? 'inline' : 'none');
    if (n === W[1]) g.setAttribute('mask', 'url(#mRev)'); else g.removeAttribute('mask');
    if (vis) document.getElementById('p_' + n).innerHTML = propsMundo(n, tc);
    // o mundo que surge vai por cima
    if (n === W[1]) g.parentNode.appendChild(g);
  }
  document.getElementById('atores').parentNode.appendChild(document.getElementById('atores'));
  document.getElementById('frente').parentNode.appendChild(document.getElementById('frente'));
  document.getElementById('revC').setAttribute('r', f(W[2]));
  const order = ['pingo', 'zuzu', 'tata'].map(n => [n, at(n, tc).y - (n === 'zuzu' && at(n, tc).s < 0.8 ? 2000 : 0)]).sort((a, b) => a[1] - b[1]).map(a => a[0]);
  let s = `<g filter="url(#tinta)">`; for (const n of order) s += drawChar(n, tc); s += `</g>`;
  document.getElementById('atores').innerHTML = s;
  document.getElementById('frente').innerHTML = frente(tc);
  document.getElementById('gdefs').innerHTML = gradDefs();
  // íris (navio → ilha)
  let ir = 2400; if (t > IRIS && t < IRIS + 2.4) { const u = t - IRIS; ir = u < 1.0 ? lerp(1300, 0, sm(u / 1.0)) : u < 1.3 ? 0 : lerp(0, 1300, sm((u - 1.3) / 1.0)); }
  document.getElementById('iris').setAttribute('d', `M-10 -10 H1930 V1090 H-10Z M${960 - ir} 540 a${ir} ${ir} 0 1 0 ${2 * ir} 0 a${ir} ${ir} 0 1 0 ${-2 * ir} 0Z`);
  // fim de tarde
  let tarde = sm((t - T.tarde) / 4) * 0.8; if (t > TROCA2) tarde = lerp(0.8, 0.45, sm((t - TROCA2) / TR));
  document.getElementById('tarde').setAttribute('opacity', f(tarde * 100) / 100 * 0.42);
  // título no fim
  document.getElementById('titulo').setAttribute('opacity', sm((t - (D.dur - 8.5)) / 0.8));
  document.getElementById('preto').setAttribute('opacity', sm((t - (D.dur - 1.0)) / 0.9));
  legenda(t);
}
window.frame = frame;

// ---- legendas animadas (só durante as músicas), estilo karaokê, com o tema do cenário ----
const COR = { pingo: '#3d9bff', zuzu: '#ffd21f', tata: '#45d35a', todos: '#ff6fb5' };
const LINHAS = [];
for (const k of ['ida', 'volta', 'fim']) {
  const m = M[k]; if (!m || !m.falas) continue; const g = {};
  for (const w of m.falas) (g[w.linha] = g[w.linha] || []).push({ ...w, t: w.t + m.t0, fim: w.fim + m.t0 });
  Object.values(g).forEach(ws => LINHAS.push({ k, ws, a: ws[0].t, b: ws[ws.length - 1].fim }));
}
LINHAS.sort((a, b) => a.a - b.a);
LINHAS.forEach((l, i) => { const nx = LINHAS[i + 1]; l.ini = l.a - 0.45; l.fimV = Math.min(l.b + 0.9, nx && nx.k === l.k ? nx.a - 0.5 : l.b + 0.9); });
function tema(k, t) {
  if (k === 'ida') return t < TROCA1 + TR * 0.5 ? ['#7ed957', '#3fae3a', '#2d6b1f', 'flor'] : ['#5fd0ff', '#1f8fd6', '#0d4f86', 'onda'];
  if (k === 'volta') return t < TROCA2 + TR * 0.5 ? ['#ffb35c', '#ff6f61', '#8a2f2a', 'sol'] : ['#7ed957', '#3fae3a', '#2d6b1f', 'flor'];
  return ['#ffe066', '#ffa94d', '#8a4f12', 'estrela'];
}
function enfeite(tipo, x, y, t, i) {
  const bob = Math.sin(t * 6 + i) * 6, r = (t * 60 + i * 40) % 360;
  if (tipo === 'flor') { let s = `<g transform="translate(${f(x)} ${f(y + bob)}) rotate(${f(r * 0.3)})">`; for (let k = 0; k < 5; k++) s += `<ellipse rx="11" ry="17" cy="-15" transform="rotate(${k * 72})" fill="${['#ff8fc7', '#fff', '#ffd21f'][i % 3]}" stroke="#3a2414" stroke-width="3"/>`; return s + `<circle r="9" fill="#ffb52e" stroke="#3a2414" stroke-width="3"/></g>`; }
  if (tipo === 'onda') return `<g transform="translate(${f(x)} ${f(y + bob)})"><path d="M-26 6 q13 -26 26 0 q13 -26 26 0" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/><circle cx="${f(8 * Math.sin(t * 4 + i))}" cy="-26" r="7" fill="#c8f0ff" stroke="#0d4f86" stroke-width="2.5"/></g>`;
  if (tipo === 'sol') { let s = `<g transform="translate(${f(x)} ${f(y + bob)}) rotate(${f(r)})">`; for (let k = 0; k < 8; k++) s += `<path d="M0 -24 L5 -34 L-5 -34Z" transform="rotate(${k * 45})" fill="#ffe066" stroke="#8a2f2a" stroke-width="2"/>`; return s + `<circle r="18" fill="#ffd21f" stroke="#8a2f2a" stroke-width="3"/></g>`; }
  return `<path transform="translate(${f(x)} ${f(y + bob)}) rotate(${f(r)})" d="${estrelaD(24)}" fill="${['#fff3a0', '#ff8fc7', '#8fe3ff'][i % 3]}" stroke="#3a2414" stroke-width="3" stroke-linejoin="round"/>`;
}
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
let legAtual = null;
function legenda(t) {
  const G0 = document.getElementById('legenda');
  const L = LINHAS.find(l => t >= l.ini && t < l.fimV);
  if (!L) { G0.innerHTML = ''; legAtual = null; return; }
  const ent = sm((t - L.ini) / 0.3), sai = 1 - sm((t - (L.fimV - 0.25)) / 0.25), vis = Math.min(ent, sai);
  const [c1, c2, borda, tipo] = tema(L.k, t), FS = 74;
  let tx = '', py = 0;
  L.ws.forEach((w, i) => {
    const u = t - w.t, canta = t >= w.t && t < w.fim + 0.05, foi = u >= 0;
    const pop = u >= 0 && u < 0.3 ? Math.sin(u / 0.3 * Math.PI) : 0;
    const fs = FS * (1 + 0.28 * pop + (canta ? 0.06 : 0)), yy = -22 * pop;
    const cor = foi ? (w.quem === 'todos' ? ['#ff6fb5', '#3d9bff', '#ffd21f', '#45d35a'][i % 4] : COR[w.quem] || '#fff') : '#ffffff';
    tx += `<tspan dy="${f(yy - py)}" font-size="${f(fs)}" fill="${cor}">${(i ? ' ' : '') + (i ? w.palavra : cap(w.palavra))}</tspan>`; py = yy;
  });
  const sc = lerp(0.6, 1, vis) * (1 + 0.025 * Math.sin(beat(t) * Math.PI)), yb = 968 + (1 - ent) * 60;
  G0.innerHTML = `<g transform="translate(960 ${f(yb)}) scale(${f(sc)})" opacity="${f(vis)}"><rect id="legBox" rx="46" fill="url(#legG)" stroke="${borda}" stroke-width="7"/>` +
    `<text id="legTx" style="white-space:pre" text-anchor="middle" dominant-baseline="middle" font-family="Fredoka, sans-serif" font-weight="700" stroke="#3a2414" stroke-width="10" stroke-linejoin="round" paint-order="stroke">${tx}</text><g id="legEnf"></g></g>`;
  document.getElementById('legGa').setAttribute('stop-color', c1); document.getElementById('legGb').setAttribute('stop-color', c2);
  const bb = document.getElementById('legTx').getBBox(), w = Math.max(bb.width + 110, 420), h = 112;
  const R = document.getElementById('legBox'); R.setAttribute('x', f(-w / 2)); R.setAttribute('y', f(-h / 2 - 6)); R.setAttribute('width', f(w)); R.setAttribute('height', f(h));
  document.getElementById('legEnf').innerHTML = enfeite(tipo, -w / 2, -h / 2, t, 0) + enfeite(tipo, w / 2, -h / 2, t, 1) + enfeite(tipo, -w / 2 + 14, h / 2 - 10, t, 2) + enfeite(tipo, w / 2 - 14, h / 2 - 10, t, 3);
}
