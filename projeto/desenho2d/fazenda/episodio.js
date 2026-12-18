// "A Turma do Quintal — O Boi da Cara Preta" (~3 min 50 s).
// Quintal → música "Imagina" (o quintal vira fazenda) → galinhas, o ovo que pia (pintinho que segue o Tatá), o banho
// da bomba d'água → MUUU! todo mundo se esconde → o boi da cara preta está triste → música do boi → passeio nas costas
// do boi → pôr do sol → música "Volta pro quintal" → o pintinho veio junto → música "Tchau".
// Tempos: audio/episodio_boi_plan.py (duração real de cada fala e música).
const D = Object.assign({ dur: 230, T: {}, falas: [], musicas: {} }, window.DATA || {});
const T = D.T, M = D.musicas;
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const blinkAt = (t, seed) => ((t * 0.29 + seed * 0.37) % 1) < 0.035;
const depth = (y) => 0.36 + (y - 800) * 0.0032;
const falas = D.falas;
const inF = (t, i, a = 0, b = 0) => t >= falas[i].t0 + a && t <= falas[i].t0 + falas[i].dur + b;
const uF = (t, i) => clamp((t - falas[i].t0) / falas[i].dur);
const win = (t, a, b) => t >= a && t < b;
const FIM = (i) => falas[i].t0 + falas[i].dur;
function voice(name, t) {
  for (const l of falas) {
    if (l.quem !== name && l.quem !== 'todos') continue;
    const i = Math.floor((t - l.t0) * 100);
    if (i >= 0 && i < l.env.length) { let s = 0, n = 0; for (let k = Math.max(0, i - 2); k <= Math.min(l.env.length - 1, i + 2); k++) { s += l.env[k]; n++; } return s / n; }
  }
  return 0;
}
function songAt(t) { for (const k of ['ida', 'boi', 'volta', 'fim']) { const m = M[k]; if (m && t >= m.t0 && t < m.t0 + m.dur) return { k, m, u: t - m.t0 }; } return null; }
function songE(name, t) { const s = songAt(t); if (!s) return 0; const v = (s.m.boca || {})[name] || [], i = Math.floor(s.u * 100); if (i >= v.length) return 0; let a = 0; for (let k = -2; k <= 2; k++) a += v[Math.max(0, Math.min(v.length - 1, i + k))]; return a / 5; }
const beat = (t) => { const s = songAt(t); return s ? (s.u - s.m.beat0) * s.m.bpm / 60 : t * 2; };
let REAL = 0;
function warp(t) { const A = D.abertura; if (!A || t >= T.ida) return t; for (let i = 0; i + 1 < A.length; i++) if (t <= A[i + 1][0]) return lerp(A[i][1], A[i + 1][1], (t - A[i][0]) / Math.max(1e-3, A[i + 1][0] - A[i][0])); return Math.min(t, 22.59); }

// ---- mundos ----
const TROCA1 = T.ida + M.ida.refrao - 0.8, TROCA2 = T.volta + M.volta.refrao - 0.8, TR = 3.2;
function mundos(t) {
  if (t < TROCA1) return ['quintal', null, 0];
  if (t < TROCA1 + TR) return ['quintal', 'fazenda', sm((t - TROCA1) / TR) * 1500];
  if (t < TROCA2) return ['fazenda', null, 0];
  if (t < TROCA2 + TR) return ['fazenda', 'quintal', sm((t - TROCA2) / TR) * 1500];
  return ['quintal', null, 0];
}

// ---- lugares ----
const P0 = { pingo: [760, 960], zuzu: [1150, 965], tata: [960, 985] };
const NINHO = [560, 905], BOMBA = [1665, 905], BARRIL = [420, 1015];
const ES = FIM(15) - 0.35, SAI = T.sai, BE = T.boiEntra;
const RIDE = { pingo: [-168, -268], tata: [168, -262], zuzu: [0, -505] };  // onde cada um senta nas costas do boi
const BOIPATH = [[0, 2350, 1000], [BE, 2350, 1000], [BE + 1.6, 1470, 1000], [T.passeio, 1470, 1000], [T.passeio + 3.1, 460, 1000], [T.passeio2 + 2.9, 1300, 1000]];
const PATH = {
  pingo: [[1.2, 270, 858], [2.2, 330, 880], [8.6, 330, 880], [11.0, 760, 960],
    [T.f10, 760, 960], [T.ninho + 1.5, 880, 965], [T.bomba, 880, 965], [T.bomba + 1.7, 1585, 930], [T.risada + 0.2, 1585, 930], [T.risada + 1.5, 900, 970],
    [ES, 900, 970], [ES + 0.5, 420, 990], [SAI, 420, 990], [SAI + 1.3, 780, 975],
    [T.desce, 650, 985], [T.volta + 0.4, 650, 985], [T.volta + 3.0, ...P0.pingo]],
  zuzu: [[4.2, 1660, 798], [4.6, 1660, 810], [5.1, 1520, 875], [9.0, 1520, 875], [11.2, 1150, 965],
    [T.f9 + 0.2, 1150, 965], [T.f9 + 1.2, 1060, 945], [ES + 0.05, 1060, 945], [ES + 0.75, 330, 862, 0.55], [SAI + 0.4, 330, 862, 0.55], [SAI + 1.3, 990, 978],
    [T.desce, 850, 980], [T.volta + 0.4, 850, 980], [T.volta + 3.0, ...P0.zuzu]],
  tata: [[7.3, 1180, 905], [10.2, 1180, 905], [11.3, 960, 985],
    [T.ninho, 960, 985], [T.ninho + 1.9, 655, 925], [T.segue, 655, 925], [T.segue + 1.9, 1180, 990],
    [ES, 1180, 990], [ES + 0.9, 130, 980], [SAI + 0.3, 130, 980], [SAI + 1.9, 1170, 988],
    [T.desce, 1050, 990], [T.volta + 0.4, 1050, 990], [T.volta + 3.0, ...P0.tata]],
  boi: BOIPATH.map(k => [k[0], k[1], k[2], 0.97]),
};
function at(name, t) {
  const P = PATH[name]; const sc = (k) => k[3] !== undefined ? k[3] : depth(k[2]);
  if (t <= P[0][0]) return { x: P[0][1], y: P[0][2], s: sc(P[0]), moving: 0, dir: 0 };
  for (let i = 0; i + 1 < P.length; i++) {
    const a = P[i], b = P[i + 1];
    if (t <= b[0]) { const u = (t - a[0]) / Math.max(1e-3, b[0] - a[0]), d = Math.hypot(b[1] - a[1], b[2] - a[2]), mv = d > 1; return { x: lerp(a[1], b[1], mv ? u : 0), y: lerp(a[2], b[2], mv ? u : 0), s: lerp(sc(a), sc(b), mv ? u : 0), moving: mv ? 1 : 0, dir: Math.sign(b[1] - a[1]), speed: d / Math.max(0.05, b[0] - a[0]), u }; }
  }
  const L = P[P.length - 1]; return { x: L[1], y: L[2], s: sc(L), moving: 0, dir: 0 };
}
// montados no boi: subindo (sobe → passeio) e descendo (desce → desce+1.2)
function montado(name, t) {
  if (name === 'boi' || t < T.sobe || t > T.desce + 1.2) return null;
  const B = poseBoi(t), r = RIDE[name], top = [B.x + r[0] * B.s, B.y + (B.dy + r[1]) * B.s];
  const k = { pingo: 0, tata: 0.25, zuzu: 0.5 }[name];
  if (t < T.passeio) { const g = at(name, T.sobe), u = sm((t - T.sobe - k) / 0.8); if (u <= 0) return null; return { x: lerp(g.x, top[0], u), y: lerp(g.y, top[1], u) - Math.sin(u * Math.PI) * 160, s: lerp(g.s, B.s, u), ground: lerp(g.y, B.y, u), u }; }
  if (t > T.desce) { const g = at(name, T.desce + 1.2), u = sm((t - T.desce - k * 0.6) / 0.7); return { x: lerp(top[0], g.x, u), y: lerp(top[1], g.y, u) - Math.sin(u * Math.PI) * 140, s: lerp(B.s, g.s, u), ground: lerp(B.y, g.y, u), u: 1 - u }; }
  return { x: top[0], y: top[1], s: B.s, ground: B.y, u: 1 };
}
let _pb = { t: -1 };
function poseBoi(t) { if (_pb.t !== t) { _pb = pose('boi', t); _pb.t = t; } return _pb; }

const UP2 = (p, w = 0) => { p.armL = [-80, -190, -92 + w, -250]; p.armR = [80, -190, 92 - w, -250]; };
function pose(name, t) {
  const A = at(name, t), v = voice(name, t < T.ida ? REAL : t), se = songE(name, t), S = songAt(t), seed = name.length * 1.7;
  const p = { t, blink: blinkAt(t, name.length), look: [0, 0], mouth: v, legs: [0, 0], tilt: 0, turn: 0 };
  let dx = 0, dy = 0, lean = 0, sq = 1, rollBall = null, hold = null, clip = null, op = 1;
  const speaking = falas.find(l => t >= l.t0 && t <= l.t0 + l.dur + 0.1);
  if (speaking && speaking.quem !== name && speaking.quem !== 'todos' && t > 11) { const o = at(speaking.quem, t); p.turn = clamp((o.x - A.x) / 300, -0.8, 0.8); p.look = [p.turn, 0]; }
  const flying = name === 'zuzu' && (win(t, ES + 0.05, ES + 0.75) || win(t, SAI + 0.4, SAI + 1.3));
  if (A.moving && !flying) {
    const run = A.speed > 330 ? 1.6 : 1, w = (t * 4.2 * run) * Math.PI;
    p.legs = [Math.max(0, Math.sin(w)), Math.max(0, -Math.sin(w))];
    dy = -Math.abs(Math.sin(w)) * 14 * run; lean = A.dir * 4 * run; p.turn = A.dir * 0.75; p.look = [A.dir * 0.8, 0]; p.tilt = A.dir * 3;
    const sw = Math.sin(w) * 22 * run;
    if (name === 'pingo') { p.armL = [-66, -112 + sw * 0.3, -60 + sw, -72]; p.armR = [66, -112 - sw * 0.3, 60 - sw, -72]; }
    if (name === 'zuzu') { p.armL = 10 + sw * 0.6; p.armR = 10 - sw * 0.6; }
    if (name === 'tata') { p.armL = [-74, -104, -72 + sw * 0.6, -76]; p.armR = [74, -104, 72 - sw * 0.6, -76]; }
    if (name === 'boi') { const tr = t > T.passeio ? 1.5 : 0.8; p.legs = [Math.max(0, Math.sin(w * tr)) * 0.8, Math.max(0, -Math.sin(w * tr)) * 0.8]; dy = -Math.abs(Math.sin(w * tr)) * (t > T.passeio ? 18 : 8); p.turn = A.dir * 0.45; p.look = [A.dir * 0.7, 0.2]; lean = A.dir * 2; p.tilt = 0; }
  }

  // ===== abertura no quintal (igual à série) =====
  if (t < T.ida) {
    if (name === 'boi') return { hidden: true };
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

  // ===== na fazenda =====
  if (name === 'boi') {
    if (t < BE || t > T.volta + 6) return { hidden: true };
    p.sad = t < FIM(19) ? 1 : lerp(1, 0, sm((t - FIM(19)) / 1.2)); p.tear = win(t, T.funga, FIM(19)) ? 1 : 0; p.look = [-0.6, 0.5]; p.turn = -0.3; p.tilt = 5 * Math.sin(t * 1.2);
    if (win(t, T.funga, T.f16)) { p.tilt = -6; dy = -Math.abs(Math.sin((t - T.funga) * 9)) * 6; }
    if (inF(t, 18)) { p.look = [-0.3, 0.3]; p.tilt = 8 * Math.sin(t * 2); }
    if (t > T.f19 && t < M.boi.t0) { const o = at('pingo', t); p.look = [clamp((o.x - A.x) / 400, -1, 1), 0.3]; }
    if (t > M.boi.t0 + M.boi.dur) { p.happy = 1; p.sad = 0; p.tail = 1; p.ear = A.moving ? 1 : 0.4; }
    if (inF(t, 20)) { p.happy = uF(t, 20) < 0.25 ? 0 : 1; p.mouth = Math.max(v, uF(t, 20) < 0.25 ? 0.8 : 0); p.look = [-0.5, 0]; if (uF(t, 20) < 0.25) p.tilt = -12; }
    if (inF(t, 22) || inF(t, 25)) { p.happy = 0.5; p.look = [-0.6, 0.2]; p.tilt = 6 * Math.sin(t * 3); }
    if (inF(t, 25, 0, 2)) { p.legs = [0, 0.9 * Math.abs(Math.sin(t * 6))]; p.happy = 1; }
    if (t > T.volta) op = 1 - sm((t - TROCA2) / (TR * 0.8));
    if (v > 0.03 && !A.moving) { dy -= Math.abs(Math.sin(t * 7)) * 6 * Math.min(1, v * 2); p.ear = Math.max(p.ear || 0, 0.5); }
  }
  // vida: respira, balança, gesticula falando, reage a quem fala
  const parado = !A.moving && !flying && rollBall == null && name !== 'boi';
  if (parado && !S && t > 1.2) {
    dy += -Math.abs(Math.sin(t * 2.2 + seed)) * 5; lean += 2.2 * Math.sin(t * 1.1 + seed); sq *= 1 + 0.025 * Math.sin(t * 2.6 + seed); dx += 10 * Math.sin(t * 0.55 + seed);
    p.tilt = (p.tilt || 0) + 4 * Math.sin(t * 1.4 + seed);
    if (v > 0.03) {
      const k = Math.min(1, v * 2.2), gi = Math.floor((t + seed) / 1.3) % 3, w = Math.sin(t * 7 + seed);
      dy -= Math.abs(Math.sin(t * 8.5)) * 12 * k; lean += 4 * k * Math.sin(t * 3.3); p.tilt += 6 * k * Math.sin(t * 5.2);
      if (name === 'zuzu') { p.armL = gi === 1 ? 70 + 30 * w : 20 + 25 * w * k; p.armR = gi === 2 ? 80 - 30 * w : 25 - 20 * w * k; p.tuft = Math.max(p.tuft || 0, k); }
      else if (gi === 0) p.armR = [80, -150, 120 + 14 * w, -190 - 18 * w];
      else if (gi === 1) { p.armL = [-70, -140, -40 + 12 * w, -140]; p.armR = [70, -140, 40 - 12 * w, -140]; }
      else { p.armL = [-80, -150, -120 - 14 * w, -200 + 16 * w]; p.armR = [80, -150, 120 + 14 * w, -200 + 16 * w]; }
    } else if (speaking && speaking.quem !== name && t > 11) { p.tilt += 5 * Math.sin(t * 6); if (Math.floor(t * 0.7 + seed) % 4 === 0) p.happy = 1; }
  }
  if (name === 'pingo') {
    if (inF(t, 8)) { const k = sm(uF(t, 8) * 4); p.armL = [-80, -170, lerp(-70, -150, k), -200]; p.armR = [80, -170, lerp(70, 150, k), -200]; p.happy = 1; }
    if (win(t, T.jato - 0.1, T.jato + 1.5)) { const k = Math.sin((t - T.jato) * 14); p.armR = [70, -170, 110, lerp(-230, -150, (k + 1) / 2)]; p.armL = [-70, -170, -10, lerp(-230, -150, (k + 1) / 2)]; p.turn = 0.6; p.look = [1, 0]; }
    if (win(t, T.jato + 0.75, T.risada + 0.2)) { p.happy = 0; p.look = [0, 0]; p.turn = 0; p.mouth = Math.max(v, 0.35); p.wet = 1; if (t < T.jato + 1.5) { lean = -10; dy = -Math.abs(Math.sin(t * 20)) * 6; p.armL = [-80, -150, -110, -220]; p.armR = [80, -150, 110, -220]; } }
    if (inF(t, 14)) { const k = Math.sin(t * 9); p.armL = [-70, -140, -40 + k * 10, -140]; p.happy = uF(t, 14) > 0.3 ? 1 : 0; }
    if (inF(t, 23)) { p.heart = 1; p.armR = [80, -190, 96, -258]; p.happy = uF(t, 23) > 0.5 ? 1 : 0; }
    if (inF(t, 28)) { p.heart = 1; p.armL = [-80, -190, -92, -250]; p.happy = uF(t, 28) > 0.5 ? 1 : 0; dy = -Math.abs(Math.sin((t - T.f28) * 4)) * 20; }
  }
  if (name === 'zuzu') {
    if (inF(t, 9)) { const k = Math.sin(t * 14); p.armR = 90 + 30 * k; p.armL = 30; p.look = [0.4, 0.5]; p.tuft = 1; p.happy = 1; }
    if (inF(t, 12)) { p.armL = p.armR = 60 + 30 * Math.sin(t * 12); p.happy = 1; p.tuft = 1; dy -= Math.abs(Math.sin(t * 6)) * 18; }
    if (inF(t, 24)) { p.armR = 100; p.look = [0.6, -0.8]; p.tilt = -6; }
    if (inF(t, 27)) { p.armR = 100; p.look = [-0.6, -0.8]; p.happy = 1; p.tuft = 1; }
  }
  if (name === 'tata') {
    if (inF(t, 10)) { p.armR = [70, -150, 60, -200]; p.happy = 1; }
    if (win(t, T.pega, T.segue)) { // ovo nas mãos
      const k = sm((t - T.pega) / 0.5); p.armL = [-60, -120, -26, lerp(-60, -150, k)]; p.armR = [60, -120, 26, lerp(-60, -150, k)]; p.look = [0, 0.6]; p.tilt = 6; hold = { k: 'ovo' };
      if (t < T.pega + 0.4) { p.look = [0, 1]; lean = 8; }
      if (t > T.racha) { p.happy = 0; p.mouth = Math.max(v, 0.3); }
      if (t > T.piu + 0.1) { hold = null; p.armL = [-70, -140, -40, -230]; p.armR = [70, -140, 40, -230]; p.look = [0.3, 0.6]; }
      if (inF(t, 12)) { p.happy = 1; p.look = [0.5, 0.8]; }
    }
    if (inF(t, 21)) { p.happy = 1; }
    if (inF(t, 26)) { p.look = [Math.sin(t * 4), 0.2]; p.turn = Math.sin(t * 4) * 0.6; p.armL = [-80, -150, -40, -220]; p.happy = 0; }
    if (win(t, T.piuCabeca, T.f28)) { p.look = [0, -1]; p.happy = 1; }
  }
  // ---- MUUU! pulo de susto, olham pro celeiro ----
  if (win(t, T.muu, ES) && name !== 'boi') {
    const u = t - T.muu; if (u < 0.45) { dy = -Math.sin(u / 0.45 * Math.PI) * 80; sq = 1 + 0.15 * Math.sin(u / 0.45 * Math.PI); }
    p.happy = 0; p.look = [1, -0.3]; p.turn = 0.5; p.mouth = Math.max(p.mouth, 0.45);
    if (name === 'pingo') { p.armL = [-70, -150, -40, -230]; p.armR = [70, -150, 40, -230]; }
    if (name === 'zuzu') { p.armL = p.armR = 100; p.tuft = 1; }
    if (name === 'tata') { dx = Math.sin(t * 45) * 4; p.armL = [-60, -140, -26, -230]; p.armR = [60, -140, 26, -230]; p.tilt = -6; }
  }
  // ---- escondidos ----
  if (name === 'tata' && win(t, ES - 0.05, SAI + 0.3)) { rollBall = A.moving ? (t - ES) * 700 * (A.dir || -1) : -630; if (!A.moving) dx = Math.sin(t * 38) * 2.5; }
  if (name === 'tata' && win(t, SAI + 0.3, SAI + 0.6)) sq = 1 + 0.3 * Math.sin((t - SAI - 0.3) / 0.3 * Math.PI);
  if (name === 'zuzu' && win(t, ES + 0.05, ES + 0.75)) { const u = (t - ES - 0.05) / 0.7; dy = -Math.sin(u * Math.PI) * 300 + u * u * 60; p.armL = p.armR = 40 + 50 * Math.sin(t * 28); p.tuft = 1; p.legs = [0.6, 0.6]; }
  if (name === 'zuzu' && win(t, ES + 0.75, SAI + 0.4)) { // dentro do feno; espia e pergunta
    const peek = sm((t - T.f16 - 0.8) / 0.5); dy = 60 - peek * 125; p.look = [1, 0.2]; p.happy = 0; p.armL = p.armR = 0;
    if (inF(t, 17, -0.3, 0.2)) { dy = -190; p.armL = p.armR = 50; p.mouth = v; }
    if (t > T.f18 + 4) dy = 60 - 125 - sm((t - SAI - 0.1) / 0.3) * 80;
  }
  if (name === 'zuzu' && win(t, SAI + 0.4, SAI + 1.3)) { const u = (t - SAI - 0.4) / 0.9; dy -= Math.sin(u * Math.PI) * 120; p.armL = p.armR = 40 + 50 * Math.sin(t * 28); p.tuft = 1; p.happy = 1; }
  if (name === 'pingo' && win(t, ES + 0.45, SAI + 0.5)) { // atrás do barril
    clip = 'cpBarril'; const peek = sm((t - T.f16 - 1.4) / 0.4);
    let h = 230 - peek * 85; if (t > SAI - 0.1) h = 230 - sm((t - SAI + 0.1) / 0.5) * 230; dy = Math.min(h, sm((t - ES - 0.45) / 0.25) * 230);
    p.look = [1, 0]; p.turn = 0.4; p.happy = 0; p.mouth = 0; p.armL = p.armR = undefined;
  }
  if (name === 'pingo' && inF(t, 19, 0, 0.2) && !A.moving) { const u = uF(t, 19); if (u < 0.45) { p.armR = [96, -170, 160, -196]; p.turn = 0.7; p.look = [1, 0]; p.happy = 0; } else { UP2(p, Math.sin(t * 16) * 10); p.happy = 1; } }

  // ===== música: todo mundo dança no ritmo (o boi também) =====
  if (S && !(A.moving && !flying) && !(S.k === 'boi' && S.u < 1.2)) {
    const b = beat(t), ph = b * Math.PI, bar = Math.floor(b / 4);
    p.mouth = clamp(se * (name === 'tata' ? 0.95 : 1.1)); p.legs = [Math.max(0, Math.sin(ph)) * 0.7, Math.max(0, -Math.sin(ph)) * 0.7];
    dy = -Math.abs(Math.sin(ph)) * (name === 'boi' ? 14 : 18); lean = 5 * Math.sin(ph / 2); p.tilt = 7 * Math.sin(ph / 2 + 0.5); p.turn = 0.35 * Math.sin(ph / 4); p.look = [p.turn, 0];
    const tchau = S.k === 'fim' && S.u > S.m.dur - 7;
    const fase = { pingo: 0, zuzu: Math.PI, tata: Math.PI / 2, boi: 0 }[name];
    dx = (name === 'boi' ? 22 : 46) * Math.sin(ph / 2 + fase);
    const ref = S.u >= S.m.refrao && S.u < S.m.dur - 1.5;
    if (ref && Math.floor(b) % 4 === 3 && name !== 'boi') { const u = b % 1; dy = -Math.sin(u * Math.PI) * 70; sq = 1 + 0.12 * Math.sin(u * Math.PI); }
    if (bar % 4 === 3 && Math.floor(b) % 4 >= 2 && name !== 'boi') { const u = ((b % 4) - 2) / 2; p.turn = Math.sin(u * Math.PI * 2) * 0.9; lean = 12 * Math.sin(u * Math.PI * 2); }
    if (name === 'pingo') { p.heart = 1; if (tchau) { const w = Math.sin(ph * 2) * 26; p.armR = [80, -200, 100 + w, -270]; p.armL = [-70, -130, -80, -170]; } else if (bar % 2 === 0) { const w = Math.sin(ph * 2) * 18; p.armL = [-80, -190, -92 + w, -250]; p.armR = [80, -190, 92 - w, -250]; } else { const c = Math.abs(Math.sin(ph)); p.armL = [-70, -120, -18 - 30 * c, -150]; p.armR = [70, -120, 18 + 30 * c, -150]; } }
    if (name === 'zuzu') { p.tuft = clamp(se * 1.3); const fl = 25 + 55 * Math.abs(Math.sin(ph)); p.armL = fl; p.armR = tchau ? 100 + 20 * Math.sin(ph * 2) : bar % 2 ? 90 - fl * 0.5 : fl; }
    if (name === 'tata') { const k = Math.sin(ph); p.armL = [-78, -150 - 20 * k, -84, -200 - 30 * k]; p.armR = tchau ? [80, -200, 100 + Math.sin(ph * 2) * 26, -270] : [78, -150 + 20 * k, 84, -200 + 30 * k]; }
    if (name === 'boi') { p.sad = 0; p.tear = 0; p.ear = 1; p.tail = 1; p.mouth = clamp(se * 1.1); p.tilt = 9 * Math.sin(ph / 2); p.look = [0, 0]; }
    if (se > 0.06 && ['pingo', 'zuzu', 'tata', 'boi'].every(o => o === name || songE(o, t) < 0.03)) { dy -= 10 * sm(se * 4); }
    if (name !== 'boi') p.happy = S.k === 'ida' && win(t, TROCA1, TROCA1 + TR) ? 0 : 1;
    if (S.k === 'ida' && win(t, TROCA1, TROCA1 + TR)) p.look = [0, -0.6];
  }
  // ---- passeio nas costas do boi ----
  const mt = montado(name, t);
  if (mt) {
    const b = (t - T.passeio) * 3;
    p.legs = [0.5, 0.5]; p.happy = 1; dy = 0; lean = 0; sq = 1; dx = 0; rollBall = null; clip = null;
    if (name === 'zuzu') { p.armL = p.armR = 70 + 40 * Math.sin(t * 14); p.tuft = 1; } else if (!inF(t, 21)) UP2(p, Math.sin(t * 10) * 14); else { p.armR = [80, -190, 96, -258]; p.armL = [-60, -130, -20, -120]; }
    if (t > T.passeio && t < T.desce) dy = -Math.abs(Math.sin(b * Math.PI)) * 10;
    return { p, x: mt.x, y: mt.y, dy, lean, sq, rollBall: null, s: mt.s, hold, clip, op, ground: mt.ground, alto: mt.u > 0.2 };
  }
  return { p, x: A.x + dx * A.s, y: A.y, dy, lean, sq, rollBall, s: A.s, hold, clip, op };
}

// ---- objetos ----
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
function galinha(t, k, x, y, sc, fuga) {
  let dx = 0, bob = 0, peck = Math.max(0, Math.sin(t * 3 + k * 2)) ** 6, fl = 0, dir = k % 2 ? 1 : -1;
  if (fuga > 0) { dx = dir * fuga * 1400; bob = fuga < 1 ? -Math.abs(Math.sin(t * 22)) * 18 : 0; peck = 0; fl = fuga < 1 ? Math.sin(t * 40) : 0; }
  const tr = `translate(${f(x + dx)} ${f(y + bob)}) scale(${f(sc * (fuga > 0 ? -dir : (k % 2 ? 1 : -1)))} ${f(sc)})`;
  return `<g transform="${tr}"><path d="M-14 0 l-4 -26 M10 0 l4 -26" stroke="#e8a030" stroke-width="5" stroke-linecap="round"/>` +
    `<path d="M-46 -60 C -60 -80, -52 -100, -40 -96 C -30 -110, -20 -96, -26 -84 Z" fill="#fff" stroke="${OL}" stroke-width="3.5"/>` +
    `<ellipse cx="0" cy="-50" rx="40" ry="30" fill="${G('#fbf6ec')}" stroke="${OL}" stroke-width="3.5"/>` +
    `<path d="M-8 -54 q-20 ${f(-10 - fl * 24)} -30 ${f(2 - fl * 20)} q16 8 30 -2" fill="#f1e8d6" stroke="${OL}" stroke-width="3"/>` +
    `<g transform="rotate(${f(peck * 55)} 22 -60)"><circle cx="34" cy="-80" r="17" fill="${G('#fbf6ec')}" stroke="${OL}" stroke-width="3.5"/><path d="M26 -96 q4 -12 10 -2 q4 -12 10 0 q4 -6 4 6" fill="#e64a3a" stroke="${OL}" stroke-width="2.5"/>` +
    `<path d="M49 -82 l14 5 l-14 5z" fill="#f2b33a" stroke="${OL}" stroke-width="2.5" stroke-linejoin="round"/><circle cx="40" cy="-84" r="3.2" fill="${OL}"/><path d="M47 -72 q4 10 -2 12 q-4 -4 2 -12z" fill="#e64a3a"/></g></g>`;
}
function pintinho(t, mouth = 0, casca = 0, dir = 1) { // pés na origem
  const b = Math.abs(Math.sin(t * 9)) * 3;
  let s = `<g transform="scale(${dir} 1)"><path d="M-8 0 l0 -10 M8 0 l0 -10 M-8 0 l-6 2 M-8 0 l6 2 M8 0 l-6 2 M8 0 l6 2" stroke="#e8a030" stroke-width="3.5" stroke-linecap="round"/>`;
  s += `<ellipse cx="0" cy="${f(-30 - b)}" rx="26" ry="24" fill="${G('#ffe14a')}" stroke="${OL}" stroke-width="3.5"/>`;
  s += `<path d="M-22 ${f(-30 - b)} q-14 ${f(-6 + Math.sin(t * 20) * 6)} -10 10" fill="#ffd21f" stroke="${OL}" stroke-width="3"/><path d="M-4 ${f(-56 - b)} q2 -10 8 -6 q-2 -8 6 -6" fill="none" stroke="${OL}" stroke-width="3" stroke-linecap="round"/>`;
  s += `<circle cx="8" cy="${f(-38 - b)}" r="3.6" fill="${OL}"/><circle cx="7" cy="${f(-39.5 - b)}" r="1.2" fill="#fff"/>`;
  s += `<path d="M20 ${f(-34 - b)} l12 ${f(3 - mouth * 4)} l-12 ${f(3 + mouth * 4)}z" fill="#f2a33a" stroke="${OL}" stroke-width="2.5" stroke-linejoin="round"/>`;
  s += `<ellipse cx="2" cy="${f(-28 - b)}" rx="5" ry="3" fill="#ff8fa8" opacity="0.6"/>`;
  if (casca) s += `<path d="M-20 ${f(-48 - b)} l6 -10 l6 8 l6 -10 l6 8 l6 -10 l6 10 C 22 ${f(-70 - b)}, -18 ${f(-70 - b)}, -20 ${f(-48 - b)}Z" fill="#fbf6ec" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/>`;
  return s + `</g>`;
}
function ovo(t, racha) {
  let s = `<ellipse cx="0" cy="-26" rx="20" ry="26" fill="${G('#fbf3e2')}" stroke="${OL}" stroke-width="3.5"/>`;
  if (racha > 0) s += `<path d="M-18 -28 l8 -6 l6 8 l8 -8 l6 8 l8 -6" fill="none" stroke="${OL}" stroke-width="3" stroke-linejoin="round" transform="rotate(${f(Math.sin(t * 40) * 6 * racha)} 0 -26)"/>`;
  return s;
}
function ninho(t) { // ninho com ovos ao lado do feno
  const [x, y] = NINHO; let s = `<g transform="translate(${x} ${y})">`;
  const ovos = t < T.pega + 0.2 ? 3 : 2;
  for (let k = 0; k < ovos; k++) s += `<g transform="translate(${-16 + k * 16} -12) scale(0.7)">${ovo(t, 0)}</g>`;
  s += `<path d="M-58 -16 C -50 10, 50 10, 58 -16 C 30 -6, -30 -6, -58 -16Z" fill="${G('#c99a4a')}" stroke="${OL}" stroke-width="4"/>`;
  for (let k = 0; k < 9; k++) s += `<path d="M${-50 + k * 12} -10 l${6 + (k % 3) * 3} ${4 + (k % 2) * 4}" stroke="#8a6420" stroke-width="2.5"/>`;
  return s + `</g>`;
}
function bomba(t) { // bomba d'água de manivela ao lado do cocho
  const k = win(t, T.jato, T.jato + 1.5) ? Math.sin((t - T.jato) * 14) : 0;
  return `<g transform="translate(${BOMBA[0]} ${BOMBA[1]})"><rect x="-16" y="-150" width="32" height="150" rx="6" fill="${G('#4f8fb8')}" stroke="${OL}" stroke-width="4"/>` +
    `<path d="M-16 -120 L-62 -118 L-62 -100 L-16 -104Z" fill="${G('#4f8fb8')}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>` +
    `<g transform="rotate(${f(-20 + k * 22)} 10 -150)"><path d="M10 -150 L80 -186" stroke="${OL}" stroke-width="12" stroke-linecap="round"/><path d="M10 -150 L80 -186" stroke="#3a6a90" stroke-width="6" stroke-linecap="round"/></g>` +
    `<rect x="-22" y="-160" width="44" height="16" rx="5" fill="#3a6a90" stroke="${OL}" stroke-width="3.5"/></g>`;
}
function jato(t) { // a água sai pelo lado errado e molha o Pingo
  const a = T.jato + 0.6, b = T.jato + 1.6; if (t < a || t > b + 0.8) return '';
  let s = ''; const k = sm((t - a) / 0.2) * (1 - sm((t - b) / 0.3));
  const P = at('pingo', t), hx = P.x + 10, hy = P.y - 250 * P.s, sx = BOMBA[0] - 62, sy = BOMBA[1] - 110;
  if (k > 0.02) s += `<path d="M${sx} ${sy} Q${f((sx + hx) / 2)} ${f(sy - 120)} ${f(hx)} ${f(hy)}" fill="none" stroke="#7fd0f5" stroke-width="${f(18 * k)}" stroke-linecap="round" opacity="0.9"/><path d="M${sx} ${sy} Q${f((sx + hx) / 2)} ${f(sy - 120)} ${f(hx)} ${f(hy)}" fill="none" stroke="#e8f8ff" stroke-width="${f(6 * k)}" stroke-linecap="round"/>`;
  for (let j = 0; j < 22; j++) { const st = a + (j * 0.07) % 1.2, u = t - st; if (u < 0 || u > 0.7) continue; const ang = -Math.PI * (0.15 + 0.7 * ((j * 7) % 22) / 22), v = 180 + (j % 4) * 70; s += `<ellipse cx="${f(hx + Math.cos(ang) * v * u)}" cy="${f(hy + Math.sin(ang) * v * u + 700 * u * u)}" rx="6" ry="9" fill="#7fd0f5" stroke="#2f6a85" stroke-width="2"/>`; }
  return s;
}
function pingosAgua(t) { // Pingo molhadinho pingando
  if (!win(t, T.jato + 1.0, T.risada + 1.6)) return ''; const P = at('pingo', t); let s = '';
  for (let j = 0; j < 6; j++) { const u = ((t * 1.3 + j * 0.17) % 1); s += `<path transform="translate(${f(P.x - 60 + j * 24)} ${f(P.y - 240 * P.s + u * 200)}) scale(0.8)" d="M0 -10 C 5 -2, 7 3, 0 8 C -7 3, -5 -2, 0 -10Z" fill="#7fd0f5" stroke="#2f6a85" stroke-width="2" opacity="${f(1 - u)}"/>`; }
  return s;
}
function barril() { return `<g transform="translate(${BARRIL[0]} ${BARRIL[1]})"><path d="M-82 0 C -96 -60, -96 -130, -82 -190 L82 -190 C 96 -130, 96 -60, 82 0Z" fill="${G('#b57a40')}" stroke="${OL}" stroke-width="5"/><path d="M-90 -40 L90 -40 M-90 -150 L90 -150" stroke="#5a5a5a" stroke-width="10"/><path d="M-90 -40 L90 -40 M-90 -150 L90 -150" stroke="${OL}" stroke-width="2" opacity="0.6"/><path d="M-40 -186 L-44 -4 M40 -186 L44 -4" stroke="#8a5a2a" stroke-width="3"/></g>`; }
function fenoFrente(t) {
  let s = `<path d="M190 870 C 170 760, 240 690, 330 680 C 420 690, 490 760, 470 870Z" fill="${G('#efc95e')}" stroke="${OL}" stroke-width="4"/>`;
  for (let k = 0; k < 30; k++) { const x = 205 + (k * 53) % 250, y = 720 + (k * 37) % 140; s += `<path d="M${x} ${y} l${8 + k % 5} ${-14 - k % 7}" stroke="#b88a2a" stroke-width="3" stroke-linecap="round"/>`; }
  const u = t - (ES + 0.75); if (u > 0 && u < 0.8) for (let k = 0; k < 14; k++) { const a = -Math.PI * (0.1 + 0.8 * k / 13), vv = 300 + (k % 3) * 90; s += `<path transform="translate(${f(330 + Math.cos(a) * vv * u)} ${f(690 + Math.sin(a) * vv * u + 600 * u * u)}) rotate(${k * 40 + u * 300})" d="M-9 0 L9 0" stroke="#d9a83a" stroke-width="4" stroke-linecap="round"/>`; }
  return s;
}
function sombraNoCeleiro(t) {
  const a = T.muu - 0.2, b = BE + 0.6; if (t < a || t > b) return '';
  const k = sm((t - a) / 0.7) * (1 - sm((t - BE) / 0.6)), sc = lerp(0.75, 1.05, sm((t - a) / 2.5));
  return `<g opacity="${f(k)}" filter="url(#silh)" transform="translate(${f(1470 + Math.sin(t * 2) * 10)} 800) scale(${f(sc)}) rotate(${f(Math.sin(t * 1.5) * 3)})">${boi({ t, look: [0, 0] })}</g>`;
}
function notas(t) {
  const S = songAt(t); if (!S || S.k !== 'boi' || S.u < 1.5) return ''; let s = '';
  for (let k = 0; k < 10; k++) { const u = (S.u * 0.45 + k * 0.1) % 1, x = 500 + (k * 157) % 1100 + Math.sin(t * 2 + k) * 30, y = 900 - u * 520; s += `<g transform="translate(${f(x)} ${f(y)}) rotate(${f(Math.sin(t * 3 + k) * 15)}) scale(${f(0.9 + (k % 3) * 0.2)})" opacity="${f(Math.min(1, (1 - u) * 2))}"><ellipse rx="13" ry="10" fill="${['#ff6fb5', '#3d9bff', '#ffd21f', '#45d35a'][k % 4]}" stroke="${OL}" stroke-width="3" transform="rotate(-20)"/><path d="M11 -4 L11 -46 q10 4 18 14" fill="none" stroke="${OL}" stroke-width="4" stroke-linecap="round"/></g>`; }
  return s;
}
// o pintinho: sai do ovo, segue o Tatá, se esconde, anda no boi, some na volta e aparece na cabeça do Tatá
function pintinhoPos(t) {
  if (t < T.piu) return null;
  const tz = Math.max(t - 0.45, T.piu), Ta = at('tata', tz), Pt = pose('tata', t);
  if (t < T.piu + 0.7) { const h = maoMundo('tata', T.piu), u = (t - T.piu) / 0.7, g = [Ta.x + 90 * Ta.s, Ta.y]; return { x: lerp(h[0], g[0], u), y: lerp(h[1], g[1], u) - Math.sin(u * Math.PI) * 90, s: Ta.s, dir: 1, casca: 1 }; }
  if (t > T.sobe && t < T.desce + 1.2) { const m = montado('tata', t); if (m) return { x: m.x + 10 * m.s, y: m.y + (-205 - 8) * m.s, s: m.s * 0.9, dir: 1, casca: 0 }; }
  if (t > T.volta - 0.5 && t < T.piuCabeca) return null;
  if (t >= T.piuCabeca) { const k = sm((t - T.piuCabeca) / 0.35), A = at('tata', t); return { x: A.x + 4 * A.s + (Pt.x - A.x), y: A.y + (Pt.dy - 300 - 40 * (1 - k)) * A.s + 30 * (1 - k), s: A.s * 0.85 * k, dir: 1, casca: 0, cabeca: 1 }; }
  const dir = Ta.dir || (at('tata', t).x > Ta.x ? 1 : -1) || 1, off = Ta.moving ? -dir * 80 : 85;
  return { x: Ta.x + off * Ta.s, y: Ta.y + 4, s: Ta.s, dir: Ta.moving ? dir : -1, casca: t < T.segue + 1 ? 1 : 0, hop: Ta.moving };
}
function desenhaPintinho(t) {
  const P = pintinhoPos(t); if (!P || P.s < 0.02) return '';
  const pius = [T.piu, T.f12 + 1.0, T.boiEntra + 0.3, T.piuCabeca]; const m = pius.some(a => win(t, a, a + 0.4)) ? Math.abs(Math.sin(t * 30)) : 0;
  const hop = P.hop ? -Math.abs(Math.sin(t * 12)) * 20 : 0;
  return (P.cabeca ? '' : `<ellipse cx="${f(P.x)}" cy="${f(P.y + 2)}" rx="${f(26 * P.s)}" ry="${f(5 * P.s)}" fill="#3a3a18" opacity="0.3"/>`) + `<g transform="translate(${f(P.x)} ${f(P.y + hop * P.s)}) scale(${f(P.s)})">${pintinho(t, m, P.casca, P.dir)}</g>`;
}

// coisas do mundo da fazenda (atrás dos personagens)
function propsMundo(nome, t) {
  if (nome === 'quintal') return porta(195, 345, 860, 700, sm((t - 0.9) / 0.4)) + porta(1610, 1710, 800, 680, sm((t - 3.9) / 0.4)) + terra(t);
  let s = sombraNoCeleiro(t) + notas(t) + ninho(t) + bomba(t) + barril();
  const fuga = sm((t - T.muu - 0.15) / 1.6) * (1 - sm((t - M.boi.t0 - 2) / 2.2));
  [[960, 892, 0.62], [1110, 905, 0.6], [1250, 880, 0.55]].forEach(([x, y, sc], k) => s += galinha(t, k, x, y, sc, fuga));
  return s;
}
// coisas na frente dos personagens
function frente(t) {
  let s = '';
  const W = mundos(t);
  if (W[0] === 'quintal' && !W[1] && t < T.ida + 3) s += brilhos(t, 21.8, 940, 760);
  if (W[0] === 'fazenda') {
    if (win(t, ES + 0.55, SAI + 0.6)) s += fenoFrente(t);
    if (win(t, ES + 0.4, SAI + 0.6)) s += barril();
    s += jato(t) + pingosAgua(t);
    if (win(t, T.racha + 0.1, T.racha + 0.5) || win(t, T.piu, T.piu + 0.6)) { const h = maoMundo('tata', t); s += brilhos(t, t < T.piu ? T.racha + 0.1 : T.piu, h[0], h[1] - 30, 0.6, 10, 160); }
  }
  if (W[1]) s += anelMagico(t, 0, W[2]);
  if (win(t, TROCA1 - 0.2, TROCA1 + 2)) s += brilhos(t, TROCA1 - 0.2, 960, 760, 2.0, 30, 380);
  if (win(t, TROCA2 - 0.2, TROCA2 + 2)) s += brilhos(t, TROCA2 - 0.2, 960, 760, 2.0, 30, 380);
  return s;
}
function maoLocal(n, p) {
  if (n === 'zuzu') { const a = p.armR == null ? -10 : p.armR, ang = -a * Math.PI / 180, px = 112 - 62, py = -84 + 130; return [62 + px * Math.cos(ang) - py * Math.sin(ang), -130 + px * Math.sin(ang) + py * Math.cos(ang)]; }
  if (p.armR) return [(p.armR[2] + (p.armL ? p.armL[2] : p.armR[2])) / 2, (p.armR[3] + (p.armL ? p.armL[3] : p.armR[3])) / 2];
  return n === 'pingo' ? [66, -70] : [70, -72];
}
function maoMundo(n, t) { const P = pose(n, t); const h = maoLocal(n, P.p); return [P.x + h[0] * P.s, P.y + (P.dy + h[1]) * P.s]; }

function drawChar(name, t) {
  const P = pose(name, t); if (P.hidden) return '';
  const { p, x, y, dy, lean, sq, s, hold } = P;
  const sombraY = P.ground !== undefined ? P.ground : y;
  if (P.rollBall !== null && P.rollBall !== undefined) return shadow(x, 70 * s, y) + `<g transform="translate(${f(x)} ${f(y - Math.abs(Math.sin(P.rollBall / 80)) * 20)}) scale(${f(s)})">${tata({ t, ball: true, ballR: 80, roll: P.rollBall })}</g>`;
  const fn = { pingo, zuzu, tata, boi }[name];
  let obj = '';
  if (hold && hold.k === 'ovo') { const h = maoLocal(name, p); obj = `<g transform="translate(${f(h[0])} ${f(h[1] + 14)})">${ovo(t, t > T.racha ? 1 : 0)}</g>`; }
  let g = `<g transform="translate(${f(x)} ${f(y + dy * s)}) scale(${f(s)}) rotate(${f(lean)}) scale(${f(1 / Math.sqrt(sq))} ${f(sq)})">${fn(p)}${obj}</g>`;
  if (p.wet) g += `<g transform="translate(${f(x)} ${f(y + dy * s)}) scale(${f(s)})"><path d="M-70 -300 q20 30 0 50 M60 -290 q-14 30 6 46 M-20 -330 q10 24 -4 40" stroke="#7fd0f5" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.8"/></g>`;
  if (name === 'tata' && t > 7.2 && t < 8.0) g = `<g clip-path="url(#cpBuraco)">${g}</g>`;
  if (P.clip) g = `<g clip-path="url(#${P.clip})">${g}</g>`;
  if (P.op !== undefined && P.op < 1) g = `<g opacity="${f(Math.max(0, P.op))}">${g}</g>`;
  const noAr = (name === 'zuzu' && s < 0.8) || P.clip || P.alto;
  return (noAr ? '' : shadow(x, (name === 'boi' ? 190 : name === 'tata' ? 95 : 85) * s * (P.op ?? 1), sombraY)) + g;
}
const shadow = (x, w, y) => `<ellipse cx="${f(x)}" cy="${f(y + 2)}" rx="${f(w)}" ry="${f(w * 0.16)}" fill="#3a3a18" opacity="0.33" filter="url(#sombraChao)"/>`;

// ---- câmera: [início, cx, cy, zoom inicial, zoom final] ----
const I = T.ida, V = T.volta, F = T.fim, MB = M.boi.t0;
const SHOTS = [[0, 960, 560, 1.0, 1.0], [1.0, 360, 760, 2.1, 2.2], [3.9, 1600, 760, 2.0, 2.1], [7.0, 1180, 790, 2.0, 2.15], [8.4, 960, 700, 1.25, 1.3],
  [11.4, 900, 850, 1.85, 1.9], [14.3, 1150, 800, 2.6, 2.7], [16.3, 960, 820, 2.6, 2.7], [18.1, 760, 790, 2.5, 2.6], [21.7, 900, 820, 1.6, 1.7],
  [I, 900, 760, 1.35, 1.45], [I + 4.5, 900, 820, 1.9, 2.0], [TROCA1 - 0.6, 960, 600, 1.0, 1.0], [TROCA1 + TR + 1, 900, 820, 1.7, 1.8], [I + 24, 960, 620, 1.08, 1.15],
  // fazenda
  [T.faz0, 960, 620, 1.05, 1.1], [T.f8, 780, 790, 2.1, 2.2], [T.f9, 1080, 800, 1.7, 1.8], [T.f10, 960, 810, 2.2, 2.3], [T.ninho, 760, 760, 1.5, 1.55],
  [T.pega, 620, 800, 2.3, 2.5], [T.f12, 860, 800, 1.6, 1.65], [T.segue, 900, 760, 1.3, 1.35], [T.f13, 760, 800, 2.1, 2.2], [T.bomba, 1300, 740, 1.4, 1.45],
  [T.jato, 1600, 780, 2.0, 2.2], [T.risada, 1200, 720, 1.25, 1.3],
  [T.muu, 1180, 640, 1.08, 1.14], [T.f15, 1180, 810, 1.8, 1.9], [ES - 0.2, 960, 620, 1.02, 1.05],
  [T.f16, 1430, 690, 1.7, 1.8], [T.f17, 380, 760, 1.9, 2.0], [T.f18, 1430, 680, 1.7, 1.8], [SAI, 1020, 700, 1.25, 1.3],
  // música do boi
  [MB + 1.9, 1100, 700, 1.25, 1.35], [MB + 8, 1460, 690, 1.7, 1.8], [MB + 12, 1100, 720, 1.3, 1.4], [MB + 16, 1000, 760, 1.6, 1.65], [MB + 19.5, 1100, 680, 1.2, 1.25],
  // passeio
  [T.f20, 1400, 690, 1.6, 1.7], [T.sobe, 1300, 650, 1.25, 1.3], [T.passeio, 960, 600, 1.02, 1.05], [T.desce, 1000, 680, 1.2, 1.25],
  [T.f22, 1300, 690, 1.7, 1.8], [T.f23, 700, 790, 2.1, 2.2], [T.tarde, 960, 600, 1.1, 1.15], [T.f24, 860, 780, 2.0, 2.1], [T.f25, 1300, 680, 1.7, 1.8],
  // volta
  [V, 960, 640, 1.15, 1.2], [V + 4, 960, 800, 1.8, 1.9], [TROCA2 - 0.6, 960, 600, 1.0, 1.0], [TROCA2 + TR + 1, 960, 800, 1.7, 1.8], [V + 18, 960, 660, 1.2, 1.25],
  // final
  [T.f26, 960, 790, 2.3, 2.4], [T.piuCabeca, 960, 740, 2.7, 2.8], [T.f27, 1060, 790, 2.1, 2.2], [T.f28, 760, 790, 2.3, 2.4], [T.f29, 960, 700, 1.3, 1.35],
  [F, 960, 760, 1.35, 1.45], [F + 7, 900, 820, 1.9, 2.0], [F + 13, 960, 640, 1.15, 1.2], [D.dur - 9, 960, 560, 1.0, 1.0]];
SHOTS.sort((a, b) => a[0] - b[0]);
function cam(t) {
  let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1][0] <= t) i++;
  const c = SHOTS[i], t1 = i + 1 < SHOTS.length ? SHOTS[i + 1][0] : D.dur, u = sm((t - c[0]) / Math.max(0.1, t1 - c[0]));
  let shake = 0; if (t > 7.0 && t < 7.6) shake = Math.sin(t * 90) * 6;
  if (win(t, T.muu, T.muu + 1.2)) shake = Math.sin(t * 70) * 7 * (1 - (t - T.muu) / 1.2);
  const z = lerp(c[3], c[4], u), hw = 960 / z, hh = 540 / z;
  return [clamp(c[1] + (u - 0.5) * 24 + shake, hw, 1920 - hw), clamp(c[2] + shake * 0.5, hh, 1080 - hh), z];
}

const IMG = { quintal: 1, fazenda: 1 };
function frame(t) {
  REAL = Math.floor(t * 12) / 12; t = warp(t);
  const tc = t < T.ida ? warp(REAL) : Math.floor(t * 12) / 12;
  const [cx, cy, z] = cam(t);
  const W = mundos(tc);
  document.getElementById('mundo').setAttribute('transform', `translate(960 540) scale(${f(z * 1000) / 1000}) translate(${f(-cx)} ${f(-cy)})`);
  for (const n of Object.keys(IMG)) {
    const g = document.getElementById('w_' + n), vis = n === W[0] || n === W[1];
    g.setAttribute('display', vis ? 'inline' : 'none');
    if (n === W[1]) g.setAttribute('mask', 'url(#mRev)'); else g.removeAttribute('mask');
    if (vis) document.getElementById('p_' + n).innerHTML = propsMundo(n, tc);
    if (n === W[1]) g.parentNode.appendChild(g);
  }
  document.getElementById('atores').parentNode.appendChild(document.getElementById('atores'));
  document.getElementById('frente').parentNode.appendChild(document.getElementById('frente'));
  document.getElementById('revC').setAttribute('r', f(W[2]));
  _pb = { t: -1 };
  const ys = (n) => { const m = montado(n, tc); return m ? 5000 + { pingo: 1, tata: 2, zuzu: 3 }[n] : at(n, tc).y - (n === 'zuzu' && at(n, tc).s < 0.8 ? 2000 : 0); };
  const order = ['pingo', 'zuzu', 'tata', 'boi'].map(n => [n, ys(n)]).sort((a, b) => a[1] - b[1]).map(a => a[0]);
  let s = `<g filter="url(#tinta)">`; for (const n of order) { s += drawChar(n, tc); if (n === 'tata') s += desenhaPintinho(tc); } s += `</g>`;
  document.getElementById('atores').innerHTML = s;
  document.getElementById('frente').innerHTML = frente(tc);
  document.getElementById('gdefs').innerHTML = gradDefs();
  let tarde = sm((t - T.tarde) / 4) * 0.8; if (t > TROCA2) tarde = lerp(0.8, 0.45, sm((t - TROCA2) / TR));
  document.getElementById('tarde').setAttribute('opacity', f(tarde * 100) / 100 * 0.42);
  document.getElementById('titulo').setAttribute('opacity', sm((t - (D.dur - 8.5)) / 0.8));
  document.getElementById('preto').setAttribute('opacity', sm((t - (D.dur - 1.0)) / 0.9));
  legenda(t);
}
window.frame = frame;

// ---- legendas animadas (só durante as músicas), estilo karaokê, com o tema do cenário ----
const COR = { pingo: '#3d9bff', zuzu: '#ffd21f', tata: '#45d35a', boi: '#ff7b54', todos: '#ff6fb5' };
const LINHAS = [];
for (const k of ['ida', 'boi', 'volta', 'fim']) {
  const m = M[k]; if (!m || !m.falas) continue; const g = {};
  for (const w of m.falas) (g[w.linha] = g[w.linha] || []).push({ ...w, t: w.t + m.t0, fim: w.fim + m.t0 });
  Object.values(g).forEach(ws => LINHAS.push({ k, ws, a: ws[0].t, b: ws[ws.length - 1].fim }));
}
LINHAS.sort((a, b) => a.a - b.a);
LINHAS.forEach((l, i) => { const nx = LINHAS[i + 1]; l.ini = l.a - 0.45; l.fimV = Math.min(l.b + 0.9, nx && nx.k === l.k ? nx.a - 0.5 : l.b + 0.9); });
function tema(k, t) {
  if (k === 'ida') return t < TROCA1 + TR * 0.5 ? ['#7ed957', '#3fae3a', '#2d6b1f', 'flor'] : ['#ffd25e', '#ff9f43', '#8a4f12', 'girassol'];
  if (k === 'boi') return ['#8fd8ff', '#3aa0e0', '#0d4f86', 'girassol'];
  if (k === 'volta') return t < TROCA2 + TR * 0.5 ? ['#ffb35c', '#ff6f61', '#8a2f2a', 'sol'] : ['#7ed957', '#3fae3a', '#2d6b1f', 'flor'];
  return ['#ffe066', '#ffa94d', '#8a4f12', 'estrela'];
}
function enfeite(tipo, x, y, t, i) {
  const bob = Math.sin(t * 6 + i) * 6, r = (t * 60 + i * 40) % 360;
  if (tipo === 'flor') { let s = `<g transform="translate(${f(x)} ${f(y + bob)}) rotate(${f(r * 0.3)})">`; for (let k = 0; k < 5; k++) s += `<ellipse rx="11" ry="17" cy="-15" transform="rotate(${k * 72})" fill="${['#ff8fc7', '#fff', '#ffd21f'][i % 3]}" stroke="#3a2414" stroke-width="3"/>`; return s + `<circle r="9" fill="#ffb52e" stroke="#3a2414" stroke-width="3"/></g>`; }
  if (tipo === 'onda') return `<g transform="translate(${f(x)} ${f(y + bob)})"><path d="M-26 6 q13 -26 26 0 q13 -26 26 0" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/><circle cx="${f(8 * Math.sin(t * 4 + i))}" cy="-26" r="7" fill="#c8f0ff" stroke="#0d4f86" stroke-width="2.5"/></g>`;
  if (tipo === 'sol') { let s = `<g transform="translate(${f(x)} ${f(y + bob)}) rotate(${f(r)})">`; for (let k = 0; k < 8; k++) s += `<path d="M0 -24 L5 -34 L-5 -34Z" transform="rotate(${k * 45})" fill="#ffe066" stroke="#8a2f2a" stroke-width="2"/>`; return s + `<circle r="18" fill="#ffd21f" stroke="#8a2f2a" stroke-width="3"/></g>`; }
  if (tipo === 'girassol') { let g = `<g transform="translate(${f(x)} ${f(y + bob)}) rotate(${f(r * 0.8)})">`; for (let k = 0; k < 10; k++) g += `<ellipse cy="-20" rx="7" ry="13" transform="rotate(${k * 36})" fill="#ffd21f" stroke="#3a2414" stroke-width="2.5"/>`; return g + `<circle r="12" fill="#7a4a1e" stroke="#3a2414" stroke-width="2.5"/></g>`; }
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
function estrelaD(r) { let d = ''; for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? r * 0.5 : r; d += (k ? 'L' : 'M') + f(Math.cos(a) * rr) + ' ' + f(Math.sin(a) * rr); } return d + 'Z'; }
