// "A Turma do Quintal — O Boi da Cara Preta" (versão 2, ~5 min 30 s).
// Abertura: a Zuzu pula do laguinho, o Pingo aparece na copa da árvore e escorrega pelo tronco, o Tatá chega por um
// túnel debaixo da terra → muuu ao longe → música "Imagina" (o quintal vira fazenda) → ovo que pia, banho da bomba,
// o boi triste → música do boi → passeio nas costas do boi: milharal (esconde-esconde), rio (a ponte quebra, tchibum!),
// pomar (cabeçada, chuva de maçãs), alto do morro no pôr do sol → música "Volta pro quintal" → música "Tchau".
// Tempos: audio/episodio2_plan.py (duração real de cada fala e música).
const D = Object.assign({ dur: 330, T: {}, falas: [], musicas: {} }, window.DATA || {});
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

// ---- mundos: quintal → (mágica) fazenda → (íris) milharal → rio → pomar → morro → (mágica) quintal ----
const TROCA1 = T.ida + M.ida.refrao - 0.8, TROCA2 = T.volta + M.volta.refrao - 0.8, TR = 3.2;
const VG = [T.viagem1, T.viagem2, T.viagem3, T.viagem4], SW = VG.map(v => v + 1.4);
const LUGAR = ['fazenda', 'milharal', 'rio', 'pomar', 'morro'];
function mundos(t) {
  if (t < TROCA1) return ['quintal', null, 0];
  if (t < TROCA1 + TR) return ['quintal', 'fazenda', sm((t - TROCA1) / TR) * 1500];
  if (t < TROCA2) { let k = 0; while (k < 4 && t >= SW[k]) k++; return [LUGAR[k], null, 0]; }
  if (t < TROCA2 + TR) return ['morro', 'quintal', sm((t - TROCA2) / TR) * 1500];
  return ['quintal', null, 0];
}
const lugar = (t) => mundos(t)[0];
function iris(t) { for (const s of SW) { if (win(t, s - 0.5, s)) return 1300 * (1 - sm((t - s + 0.5) / 0.5)); if (win(t, s, s + 0.55)) return 1300 * sm((t - s) / 0.55); } return -1; }

// ---- lugares ----
const P0 = { pingo: [760, 960], zuzu: [1150, 965], tata: [960, 985] };
const NINHO = [560, 905], BOMBA = [1665, 905], BARRIL = [420, 1015];
const ES = FIM(15) - 0.35, SAI = T.sai, BE = T.boiEntra;
const RIDE = { pingo: [-218, -258], tata: [218, -254], zuzu: [0, -528] };  // onde cada um senta nas costas do boi
const MOITA = { pingo: [330, 1005], zuzu: [1690, 1005], tata: [1480, 1000] }; // esconderijos no milharal
const vi = (V, x0, x1, y = 1000) => [[V, x0, y], [V + 1.4, 2650, y], [V + 1.401, -700, y], [V + 3.4, x1, y]];
const BOIPATH = [[0, 2350, 1000], [BE, 2350, 1000], [BE + 1.6, 1470, 1000],
  ...vi(T.viagem1, 1470, 860),
  [T.procura, 860, 1000], [T.procura + 1.2, 560, 1000], [T.procura + 1.9, 560, 1000], [T.procura + 3.1, 1290, 1000],
  ...vi(T.viagem2, 1290, 960, 1010),
  [T.ponte, 960, 1010, 0.97], [T.ponte + 2.5, 960, 850, 0.72], [T.saiRio, 960, 850, 0.72], [T.saiRio + 2.2, 960, 1010, 0.97],
  ...vi(T.viagem3, 960, 800).map((k, i) => i === 0 ? [k[0], 960, 1010] : k),
  [T.cabecada, 800, 1000], [T.cabecada + 0.6, 620, 1000], [T.cabecada + 1.0, 1110, 1000], [T.cabecada + 1.6, 800, 1000],
  ...vi(T.viagem4, 800, 1300)];
const LAND = (b) => b + 0.01;
const PATH = {
  pingo: [[T.folhas, 470, 478, 0.6], [T.desliza, 470, 478, 0.6], [T.desliza + 0.35, 372, 585, 0.55], [T.desliza + 1.3, 372, 862, 0.56], [T.desliza + 1.6, 372, 862, 0.56], [T.desliza + 3.2, 760, 960],
    [T.f10, 760, 960], [T.ninho + 1.5, 880, 965], [T.bomba, 880, 965], [T.bomba + 1.7, 1585, 930], [T.risada + 0.2, 1585, 930], [T.risada + 1.5, 900, 970],
    [ES, 900, 970], [ES + 0.5, 420, 990], [SAI, 420, 990], [SAI + 1.3, 780, 975], [T.f20 + 0.3, 780, 975], [T.sobe, 1250, 985],
    [LAND(T.desce1), 590, 985], [T.f23 + 0.3, 590, 985], [T.f23 + 1.3, ...MOITA.pingo], [T.saem + 0.1, ...MOITA.pingo], [T.saem + 1.2, 760, 985], [T.sobe2, 1060, 985],
    [LAND(T.desce3), 330, 985], [T.f33, 330, 985], [T.f33 + 1.6, 1060, 985], [T.sobe4, 1060, 985],
    [LAND(T.desce4), 760, 990], [T.volta + 0.4, 760, 990], [T.volta + 3.0, ...P0.pingo]],
  zuzu: [[T.pulo, 1560, 905], [T.pulo + 0.45, 1560, 905], [T.pulo + 1.2, 1270, 965], [T.desliza + 1.5, 1270, 965], [T.desliza + 2.6, ...P0.zuzu],
    [T.f9 + 0.2, 1150, 965], [T.f9 + 1.2, 1060, 945], [ES + 0.05, 1060, 945], [ES + 0.75, 330, 862, 0.55], [SAI + 0.4, 330, 862, 0.55], [SAI + 1.3, 990, 978], [T.f20 + 0.3, 990, 978], [T.sobe, 1450, 995],
    [LAND(T.desce1), 1235, 980], [T.f23 + 0.5, 1235, 980], [T.f23 + 1.5, ...MOITA.zuzu], [T.saem + 0.1, ...MOITA.zuzu], [T.saem + 1.2, 1480, 985],
    [LAND(T.f29 + 0.3), 1200, 890], [T.nada, 1200, 890], [T.nada + 0.8, 1380, 905], [T.nada + 1.6, 1150, 920], [T.nada + 2.6, 720, 900], [T.saiRio + 0.2, 700, 885],
    [LAND(T.desce3), 480, 980], [T.f33 + 0.3, 480, 980], [T.f33 + 1.9, 1240, 980], [T.sobe4, 1240, 980],
    [LAND(T.desce4), 930, 985], [T.volta + 0.4, 930, 985], [T.volta + 3.0, ...P0.zuzu]],
  tata: [[T.brota, 960, 985], [T.f10, 960, 985],
    [T.ninho, 960, 985], [T.ninho + 1.9, 655, 925], [T.segue, 655, 925], [T.segue + 1.9, 1180, 990],
    [ES, 1180, 990], [ES + 0.9, 130, 980], [SAI + 0.3, 130, 980], [SAI + 1.9, 1170, 988], [T.f20 + 0.3, 1170, 988], [T.sobe, 1660, 995],
    [LAND(T.desce1), 1075, 990], [T.f23 + 0.4, 1075, 990], [T.f23 + 1.4, ...MOITA.tata], [T.saem + 0.1, ...MOITA.tata], [T.saem + 1.0, 1560, 990],
    [LAND(T.desce3), 1560, 990], [T.sobe4, 1560, 990],
    [LAND(T.desce4), 1070, 995], [T.volta + 0.4, 1070, 995], [T.volta + 3.0, ...P0.tata]],
  boi: BOIPATH.map(k => [k[0], k[1], k[2], k[3] !== undefined ? k[3] : 0.97]),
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
// montados no boi: cada um tem seus trechos [sobe, desce]
const R3 = [[T.sobe, T.desce1], [T.sobe2, T.desce3], [T.sobe4, T.desce4]];
const RIDES = { pingo: R3, tata: R3, zuzu: [[T.sobe, T.desce1], [T.sobe2, T.f29 + 0.3], [T.saiRio + 0.2, T.desce3], [T.sobe4, T.desce4]] };
function montado(name, t) {
  if (name === 'boi') return null;
  const iv = RIDES[name].find(r => t >= r[0] && t <= r[1] + 1.2); if (!iv) return null;
  const [a, b] = iv, B = poseBoi(t), r = RIDE[name], top = [B.x + r[0] * B.s, B.y + (B.dy + r[1]) * B.s];
  const k = { pingo: 0, tata: 0.25, zuzu: 0.5 }[name];
  if (t < a + 1.4) { const g = at(name, a), u = sm((t - a - k) / 0.8); if (u <= 0) return null; if (u < 1) return { x: lerp(g.x, top[0], u), y: lerp(g.y, top[1], u) - Math.sin(u * Math.PI) * 160, s: lerp(g.s, B.s, u), ground: lerp(g.y, B.y, u), u }; }
  if (t > b) { const g = at(name, b + 1.2), u = sm((t - b - k * 0.6) / 0.7); if (u >= 1) return null; return { x: lerp(top[0], g.x, u), y: lerp(top[1], g.y, u) - Math.sin(u * Math.PI) * 140, s: lerp(B.s, g.s, u), ground: lerp(B.y, g.y, u), u: 1 - u }; }
  return { x: top[0], y: top[1], s: B.s, ground: B.y, u: 1 };
}
let _pb = { t: -1 };
function poseBoi(t) { if (_pb.t !== t) { _pb = pose('boi', t); _pb.t = t; } return _pb; }
const naAgua = (t) => win(t, LAND(T.f29 + 0.3) + 0.6, T.saiRio + 0.2);
const afunda = (t) => win(t, T.tchibum, T.saiRio + 2.2) ? 150 * sm((t - T.tchibum) / 0.35) * (1 - sm((t - T.saiRio) / 2.0)) : 0;

const UP2 = (p, w = 0) => { p.armL = [-80, -190, -92 + w, -250]; p.armR = [80, -190, 92 - w, -250]; };
function pose(name, t) {
  const A = at(name, t), v = voice(name, t), se = songE(name, t), S = songAt(t), seed = name.length * 1.7;
  const p = { t, blink: blinkAt(t, name.length), look: [0, 0], mouth: v, legs: [0, 0], tilt: 0, turn: 0 };
  let dx = 0, dy = 0, lean = 0, sq = 1, rollBall = null, hold = null, clip = null, op = 1, clipY, nadando = false;
  const speaking = falas.find(l => t >= l.t0 && t <= l.t0 + l.dur + 0.1);
  if (speaking && speaking.quem !== name && speaking.quem !== 'todos' && t > T.f3) { const o = at(speaking.quem, t); p.turn = clamp((o.x - A.x) / 300, -0.8, 0.8); p.look = [p.turn, 0]; }
  const flying = name === 'zuzu' && (win(t, ES + 0.05, ES + 0.75) || win(t, SAI + 0.4, SAI + 1.3) || win(t, T.pulo + 0.45, T.pulo + 1.2));
  const deslizando = name === 'pingo' && win(t, T.desliza, T.desliza + 1.45);
  if (name === 'zuzu' && naAgua(t)) nadando = true;
  if (A.moving && !flying && !deslizando && !nadando) {
    const run = A.speed > 330 ? 1.6 : 1, w = (t * 4.2 * run) * Math.PI;
    p.legs = [Math.max(0, Math.sin(w)), Math.max(0, -Math.sin(w))];
    dy = -Math.abs(Math.sin(w)) * 14 * run; lean = A.dir * 4 * run; p.turn = A.dir * 0.75; p.look = [A.dir * 0.8, 0]; p.tilt = A.dir * 3;
    const sw = Math.sin(w) * 22 * run;
    if (name === 'pingo') { p.armL = [-66, -112 + sw * 0.3, -60 + sw, -72]; p.armR = [66, -112 - sw * 0.3, 60 - sw, -72]; }
    if (name === 'zuzu') { p.armL = 10 + sw * 0.6; p.armR = 10 - sw * 0.6; }
    if (name === 'tata') { p.armL = [-74, -104, -72 + sw * 0.6, -76]; p.armR = [74, -104, 72 - sw * 0.6, -76]; }
    if (name === 'boi') { const trote = A.speed > 500, tr = trote ? 1.5 : 0.8; p.legs = [Math.max(0, Math.sin(w * tr)) * 0.8, Math.max(0, -Math.sin(w * tr)) * 0.8]; dy = -Math.abs(Math.sin(w * tr)) * (trote ? 18 : 8); p.turn = A.dir * 0.45; p.look = [A.dir * 0.7, 0.2]; lean = A.dir * 2; p.tilt = 0; }
  }

  // ===== abertura no quintal: cada um surge de um jeito =====
  if (t < T.ida) {
    if (name === 'boi') return { hidden: true };
    if (name === 'zuzu') {
      if (t < T.pulo) return { hidden: true };
      if (t < T.pulo + 0.45) { const u = (t - T.pulo) / 0.45; dy = lerp(240, -40, sm(u)); clipY = 905; p.armL = p.armR = 90; p.tuft = 1; p.happy = 1; p.look = [0, -0.4]; }
      else if (t < T.pulo + 1.2) { const u = (t - T.pulo - 0.45) / 0.75; dy = -40 - Math.sin(u * Math.PI) * 230; p.armL = p.armR = 40 + 50 * Math.sin(t * 28); p.tuft = 1; p.legs = [0.6, 0.6]; p.happy = 1; p.wet = 1; }
      else if (t < T.pulo + 1.4) { sq = 1 - 0.18 * Math.sin((t - T.pulo - 1.2) / 0.2 * Math.PI); p.wet = 1; }
      if (win(t, T.sacode, T.sacode + 1.0)) { const k = Math.sin((t - T.sacode) * 40); dx = k * 9; p.tilt = k * 12; lean = k * 6; p.armL = p.armR = 50 + 40 * k; p.tuft = 1; p.blink = true; }
      if (win(t, T.pulo + 1.2, T.sacode)) p.wet = 1;
      if (inF(t, 0)) { p.armL = p.armR = 30 + 25 * Math.sin(t * 9); p.happy = uF(t, 0) < 0.4 ? 1 : 0; if (uF(t, 0) > 0.4) { dx = Math.sin(t * 50) * 3; p.armL = p.armR = 10; } }
      if (inF(t, 4)) { p.armR = 110; p.look = [1, -0.3]; p.tilt = 10; }
    }
    if (name === 'pingo') {
      if (t < T.folhas) return { hidden: true };
      if (t < T.desliza) { const u = sm((t - T.folhas) / 0.45); dy = lerp(260, 0, u); clipY = 486; p.happy = 1; p.look = [0.4, 0.3];
        if (inF(t, 1)) { const w = Math.sin(t * 9) * 24; p.armR = [80, -190, 110 + w, -260]; p.armL = [-70, -150, -100, -140]; } }
      if (deslizando) { const u = (t - T.desliza) / 1.45; p.armL = [-80, -190, -92, -250]; p.armR = [80, -190, 92, -250]; p.legs = [0.5, 0.5]; p.happy = 1; p.mouth = 0.6; lean = u < 0.25 ? -8 : 4; p.turn = 0.3; }
      if (win(t, T.desliza + 1.3, T.desliza + 1.6)) sq = 1 - 0.2 * Math.sin((t - T.desliza - 1.3) / 0.3 * Math.PI);
      if (inF(t, 3)) { const k = sm(uF(t, 3) * 3); p.armL = [-80, -170, lerp(-70, -150, k), -200]; p.armR = [80, -170, lerp(70, 150, k), -200]; }
      if (inF(t, 6)) { p.heart = sm((t - T.f6 - 0.3) / 0.4); p.armR = [80, -190, 96, -258]; p.armL = [-70, -130, -40, -110]; p.happy = 1; }
    }
    if (name === 'tata') {
      if (t < T.brota) return { hidden: true };
      if (t < T.brota + 0.5) { const u = sm((t - T.brota) / 0.45); dy = lerp(280, 0, u) - Math.sin(u * Math.PI) * 60; clipY = 990; p.look = [0, -0.5]; p.mouth = 0.4; p.armL = [-60, -150, -40, -240]; p.armR = [60, -150, 40, -240]; }
      if (win(t, T.brota + 0.5, T.brota + 0.85)) sq = 1 + 0.25 * Math.sin((t - T.brota - 0.5) / 0.35 * Math.PI);
      if (inF(t, 2)) { p.happy = 1; const k = Math.sin(t * 8); p.armR = [70, -150, 110 + k * 10, -180]; p.armL = [-70, -120, -60, -90]; }
      if (inF(t, 5)) { p.armL = [-60, -170, -50, -300]; p.armR = [60, -170, 50, -300]; p.mouth = Math.max(v, uF(t, 5) > 0.55 ? 0.8 : 0); p.happy = 1; p.tilt = 8 * Math.sin(t * 6); }
    }
    if (win(t, T.muuLonge, T.f4)) { // muuu lá longe: todos se viram para o horizonte
      const u = t - T.muuLonge; if (u < 0.4) dy = -Math.sin(u / 0.4 * Math.PI) * 50;
      p.look = [1, -0.6]; p.turn = 0.6; p.happy = 0; p.mouth = Math.max(p.mouth, 0.3);
      if (name === 'zuzu') p.armR = 100; else p.armR = [70, -180, 130, -250];
    }
    if (inF(t, 7, -0.1, 0.6)) { const u = (t - T.f7) / 0.9; dy = -Math.sin(clamp(u) * Math.PI) * 60; p.happy = 1; if (name === 'zuzu') { p.armL = p.armR = 80; p.tuft = 1; } else UP2(p); }
  }

  // ===== o boi =====
  if (name === 'boi') {
    if (t < BE || t > TROCA2 + TR) return { hidden: true };
    p.sad = t < FIM(19) ? 1 : lerp(1, 0, sm((t - FIM(19)) / 1.2)); p.tear = win(t, T.funga, FIM(19)) ? 1 : 0; p.look = [-0.6, 0.5]; p.turn = -0.3; p.tilt = 5 * Math.sin(t * 1.2);
    if (win(t, T.funga, T.f16)) { p.tilt = -6; dy = -Math.abs(Math.sin((t - T.funga) * 9)) * 6; }
    if (inF(t, 18)) { p.look = [-0.3, 0.3]; p.tilt = 8 * Math.sin(t * 2); }
    if (t > T.f19 && t < M.boi.t0) { const o = at('pingo', t); p.look = [clamp((o.x - A.x) / 400, -1, 1), 0.3]; }
    if (t > M.boi.t0 + M.boi.dur) { p.happy = 1; p.sad = 0; p.tail = 1; p.ear = A.moving ? 1 : 0.4; if (!A.moving) { p.look = [0.3 * Math.sin(t * 0.7), 0.1]; p.turn = 0; } }
    if (inF(t, 20)) { p.happy = uF(t, 20) < 0.2 ? 0 : 1; p.mouth = Math.max(v, uF(t, 20) < 0.2 ? 0.8 : 0); p.look = [-0.5, 0]; if (uF(t, 20) < 0.2) p.tilt = -12; }
    if (inF(t, 21)) { p.look = [Math.sin(t * 1.5), -0.2]; p.tilt = 6 * Math.sin(t * 2); }
    if (win(t, T.f23, T.procura)) { p.blink = true; p.happy = 0; p.tilt = -6 + 4 * Math.sin(t * 6); p.turn = 0; p.look = [0, 0.6]; dy = 6 * Math.abs(Math.sin(t * 5)); }
    if (win(t, T.procura, T.f24) && !A.moving) { p.tilt = 10 * Math.sin(t * 7); p.look = [-1, 0.6]; p.turn = -0.5; p.happy = 0; }
    if (inF(t, 24, 0, 0.6)) { p.happy = 1; p.look = [1, 0.4]; p.turn = 0.6; p.tilt = 8 * Math.sin(t * 4); dy -= Math.abs(Math.sin(t * 8)) * 10; }
    if (win(t, T.saem, T.saem + 1.6)) { p.happy = 1; dy -= Math.abs(Math.sin(t * 10)) * 10; }
    if (win(t, T.ponte, T.quebra)) { p.look = [0, -0.3]; p.happy = 0.5; }
    if (win(t, T.quebra, T.tchibum)) { p.happy = 0; p.sad = 0.3; p.mouth = Math.max(v, 0.5); p.tilt = 9 * Math.sin(t * 14); dy = 18 * sm((t - T.quebra) / 0.2); p.look = [0, 1]; }
    if (win(t, T.tchibum, T.tchibum + 0.6)) { p.blink = true; p.mouth = 0.8; }
    if (win(t, T.tchibum + 0.6, T.saiRio + 2.2)) { p.happy = 1; p.sad = 0; p.tilt = 6 * Math.sin(t * 3); }
    if (win(t, T.saiRio + 2.2, T.saiRio + 3.0)) { const k = Math.sin((t - T.saiRio - 2.2) * 36); dx = k * 10; p.tilt = k * 10; p.blink = true; }
    dy += afunda(t);
    if (afunda(t) > 1) clipY = A.y - 6;
    if (inF(t, 32)) { p.happy = 1; p.look = [1, -0.4]; p.turn = 0.5; }
    if (win(t, T.cabecada, T.cabecada + 1.0)) { p.turn = 0.6; p.look = [1, 0.3]; p.happy = 0; p.ear = 1; lean = t > T.cabecada + 0.6 ? 14 : -4; p.tilt = 8; }
    if (win(t, T.cabecada + 1.0, T.cabecada + 1.2)) { sq = 1 - 0.12 * Math.sin((t - T.cabecada - 1.0) / 0.2 * Math.PI); }
    if (win(t, T.cabecada + 1.0, T.chuva + 1.6)) { p.blink = Math.floor(t * 6) % 2 === 0; p.tilt = 10 * Math.sin(t * 5); p.happy = 0.5; }
    if (win(t, T.come, T.sobe4)) { p.happy = 1; p.mouth = 0.3 + 0.3 * Math.abs(Math.sin(t * 9)); p.look = [0, 0.4]; }
    if (inF(t, 35) || inF(t, 37) || inF(t, 40)) { p.happy = 0.6; p.look = [-0.6, 0.2]; p.tilt = 6 * Math.sin(t * 3); }
    if (inF(t, 40, 0, 2)) { p.legs = [0, 0.9 * Math.abs(Math.sin(t * 6))]; p.happy = 1; }
    if (t > T.volta) op = 1 - sm((t - TROCA2) / (TR * 0.8));
    if (v > 0.03 && !A.moving) { dy -= Math.abs(Math.sin(t * 7)) * 6 * Math.min(1, v * 2); p.ear = Math.max(p.ear || 0, 0.5); }
  }
  // vida: respira, balança, gesticula falando, reage a quem fala
  const parado = !A.moving && !flying && rollBall == null && name !== 'boi' && !nadando;
  if (parado && !S && t > T.f0) {
    dy += -Math.abs(Math.sin(t * 2.2 + seed)) * 5; lean += 2.2 * Math.sin(t * 1.1 + seed); sq *= 1 + 0.025 * Math.sin(t * 2.6 + seed); dx += 10 * Math.sin(t * 0.55 + seed);
    p.tilt = (p.tilt || 0) + 4 * Math.sin(t * 1.4 + seed);
    if (v > 0.03 && t > T.f3) {
      const k = Math.min(1, v * 2.2), gi = Math.floor((t + seed) / 1.3) % 3, w = Math.sin(t * 7 + seed);
      dy -= Math.abs(Math.sin(t * 8.5)) * 12 * k; lean += 4 * k * Math.sin(t * 3.3); p.tilt += 6 * k * Math.sin(t * 5.2);
      if (name === 'zuzu') { p.armL = gi === 1 ? 70 + 30 * w : 20 + 25 * w * k; p.armR = gi === 2 ? 80 - 30 * w : 25 - 20 * w * k; p.tuft = Math.max(p.tuft || 0, k); }
      else if (gi === 0) p.armR = [80, -150, 120 + 14 * w, -190 - 18 * w];
      else if (gi === 1) { p.armL = [-70, -140, -40 + 12 * w, -140]; p.armR = [70, -140, 40 - 12 * w, -140]; }
      else { p.armL = [-80, -150, -120 - 14 * w, -200 + 16 * w]; p.armR = [80, -150, 120 + 14 * w, -200 + 16 * w]; }
    } else if (speaking && speaking.quem !== name && t > T.f3) { p.tilt += 5 * Math.sin(t * 6); if (Math.floor(t * 0.7 + seed) % 4 === 0) p.happy = 1; }
  }
  if (name === 'pingo') {
    if (inF(t, 8)) { const k = sm(uF(t, 8) * 4); p.armL = [-80, -170, lerp(-70, -150, k), -200]; p.armR = [80, -170, lerp(70, 150, k), -200]; p.happy = 1; }
    if (win(t, T.jato - 0.1, T.jato + 1.5)) { const k = Math.sin((t - T.jato) * 14); p.armR = [70, -170, 110, lerp(-230, -150, (k + 1) / 2)]; p.armL = [-70, -170, -10, lerp(-230, -150, (k + 1) / 2)]; p.turn = 0.6; p.look = [1, 0]; }
    if (win(t, T.jato + 0.75, T.risada + 0.2)) { p.happy = 0; p.look = [0, 0]; p.turn = 0; p.mouth = Math.max(v, 0.35); p.wet = 1; if (t < T.jato + 1.5) { lean = -10; dy = -Math.abs(Math.sin(t * 20)) * 6; p.armL = [-80, -150, -110, -220]; p.armR = [80, -150, 110, -220]; } }
    if (inF(t, 14)) { const k = Math.sin(t * 9); p.armL = [-70, -140, -40 + k * 10, -140]; p.happy = uF(t, 14) > 0.3 ? 1 : 0; }
    if (inF(t, 31)) { p.look = [1, -1]; p.turn = 0.4; p.armR = [80, -170, 130, -250]; }
    if (inF(t, 36)) { p.armR = [80, -160, 140, -170]; p.look = [0.5, -0.4]; p.happy = 1; }
    if (inF(t, 38)) { p.heart = 1; p.armR = [80, -190, 96, -258]; p.happy = uF(t, 38) > 0.5 ? 1 : 0; }
    if (inF(t, 43)) { p.heart = 1; p.armL = [-80, -190, -92, -250]; p.happy = uF(t, 43) > 0.5 ? 1 : 0; dy = -Math.abs(Math.sin((t - T.f43) * 4)) * 20; }
  }
  if (name === 'zuzu') {
    if (inF(t, 9)) { const k = Math.sin(t * 14); p.armR = 90 + 30 * k; p.armL = 30; p.look = [0.4, 0.5]; p.tuft = 1; p.happy = 1; }
    if (inF(t, 12)) { p.armL = p.armR = 60 + 30 * Math.sin(t * 12); p.happy = 1; p.tuft = 1; dy -= Math.abs(Math.sin(t * 6)) * 18; }
    if (inF(t, 22)) { p.armL = p.armR = 60 + 30 * Math.sin(t * 12); p.happy = 1; p.tuft = 1; }
    if (inF(t, 39)) { p.armR = 100; p.look = [-0.6, -0.8]; p.tilt = -6; }
    if (inF(t, 42)) { p.armR = 100; p.look = [-0.6, -0.8]; p.happy = 1; p.tuft = 1; }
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
    if (inF(t, 27)) { p.look = [0, 0.8]; p.happy = 0; p.mouth = Math.max(v, 0.2); }
    if (inF(t, 41)) { p.look = [Math.sin(t * 4), 0.2]; p.turn = Math.sin(t * 4) * 0.6; p.armL = [-80, -150, -40, -220]; p.happy = 0; }
    if (win(t, T.piuCabeca, T.f43)) { p.look = [0, -1]; p.happy = 1; }
  }
  // ---- MUUU! pulo de susto, olham pro celeiro ----
  if (win(t, T.muu, ES) && name !== 'boi') {
    const u = t - T.muu; if (u < 0.45) { dy = -Math.sin(u / 0.45 * Math.PI) * 80; sq = 1 + 0.15 * Math.sin(u / 0.45 * Math.PI); }
    p.happy = 0; p.look = [1, -0.3]; p.turn = 0.5; p.mouth = Math.max(p.mouth, 0.45);
    if (name === 'pingo') { p.armL = [-70, -150, -40, -230]; p.armR = [70, -150, 40, -230]; }
    if (name === 'zuzu') { p.armL = p.armR = 100; p.tuft = 1; }
    if (name === 'tata') { dx = Math.sin(t * 45) * 4; p.armL = [-60, -140, -26, -230]; p.armR = [60, -140, 26, -230]; p.tilt = -6; }
  }
  // ---- escondidos no celeiro ----
  if (name === 'tata' && win(t, ES - 0.05, SAI + 0.3)) { rollBall = A.moving ? (t - ES) * 700 * (A.dir || -1) : -630; if (!A.moving) dx = Math.sin(t * 38) * 2.5; }
  if (name === 'tata' && win(t, SAI + 0.3, SAI + 0.6)) sq = 1 + 0.3 * Math.sin((t - SAI - 0.3) / 0.3 * Math.PI);
  if (name === 'zuzu' && win(t, ES + 0.05, ES + 0.75)) { const u = (t - ES - 0.05) / 0.7; dy = -Math.sin(u * Math.PI) * 300 + u * u * 60; p.armL = p.armR = 40 + 50 * Math.sin(t * 28); p.tuft = 1; p.legs = [0.6, 0.6]; }
  if (name === 'zuzu' && win(t, ES + 0.75, SAI + 0.4)) {
    const peek = sm((t - T.f16 - 0.8) / 0.5); dy = 60 - peek * 125; p.look = [1, 0.2]; p.happy = 0; p.armL = p.armR = 0;
    if (inF(t, 17, -0.3, 0.2)) { dy = -190; p.armL = p.armR = 50; p.mouth = v; }
    if (t > T.f18 + 4) dy = 60 - 125 - sm((t - SAI - 0.1) / 0.3) * 80;
  }
  if (name === 'zuzu' && win(t, SAI + 0.4, SAI + 1.3)) { const u = (t - SAI - 0.4) / 0.9; dy -= Math.sin(u * Math.PI) * 120; p.armL = p.armR = 40 + 50 * Math.sin(t * 28); p.tuft = 1; p.happy = 1; }
  if (name === 'pingo' && win(t, ES + 0.45, SAI + 0.5)) {
    clip = 'cpBarril'; const peek = sm((t - T.f16 - 1.4) / 0.4);
    let h = 230 - peek * 85; if (t > SAI - 0.1) h = 230 - sm((t - SAI + 0.1) / 0.5) * 230; dy = Math.min(h, sm((t - ES - 0.45) / 0.25) * 230);
    p.look = [1, 0]; p.turn = 0.4; p.happy = 0; p.mouth = 0; p.armL = p.armR = undefined;
  }
  if (name === 'pingo' && inF(t, 19, 0, 0.2) && !A.moving) { const u = uF(t, 19); if (u < 0.45) { p.armR = [96, -170, 160, -196]; p.turn = 0.7; p.look = [1, 0]; p.happy = 0; } else { UP2(p, Math.sin(t * 16) * 10); p.happy = 1; } }

  // ---- esconde-esconde no milharal ----
  if (win(t, T.f23 + 0.3, T.saem + 0.1) && name !== 'boi') {
    const M0 = MOITA[name], escondido = !A.moving && Math.abs(A.x - M0[0]) < 2;
    if (name === 'tata' && t > T.f23 + 0.4 && t < T.f25 + 0.2) { rollBall = A.moving ? (t - T.f23 - 0.4) * 650 : 650; if (!A.moving) dx = Math.sin(t * 30) * 2; }
    if (escondido && name !== 'tata') { // agachado atrás da moita, espiando de vez em quando
      const espia = Math.max(0, Math.sin((t - T.escondem) * 1.6 + seed)) ** 3; dy = 120 - espia * 110; p.look = [name === 'pingo' ? 1 : -1, 0.2]; p.turn = name === 'pingo' ? 0.5 : -0.5;
      p.happy = Math.floor(t * 2 + seed) % 3 === 0 ? 1 : 0; p.mouth = 0; p.armL = p.armR = undefined; if (name === 'zuzu') p.armL = p.armR = 0;
      if (win(t, T.f24, T.saem)) { dy = 120 - 110 * sm((t - T.f24) / 0.3); p.happy = 1; p.mouth = 0.5 + 0.3 * Math.abs(Math.sin(t * 14)); }
    }
  }
  if (name === 'tata' && win(t, T.f25 + 0.2, T.f25 + 0.5)) sq = 1 + 0.3 * Math.sin((t - T.f25 - 0.2) / 0.3 * Math.PI);
  if (name === 'tata' && inF(t, 25, 0.2, 0.3)) { p.happy = 0; p.armL = [-70, -140, -50, -220]; p.armR = [70, -140, 50, -220]; p.tilt = -8 + 6 * Math.sin(t * 8); }
  if (win(t, T.saem, T.saem + 1.6) && name !== 'boi') { p.happy = 1; p.mouth = Math.max(p.mouth, 0.5 + 0.3 * Math.abs(Math.sin(t * 16 + seed))); }
  // ---- no rio: a Zuzu nada em volta do boi ----
  if (nadando) {
    const nadaU = t - (LAND(T.f29 + 0.3) + 0.6); p.legs = [0, 0]; clipY = A.y - 34 * A.s; dy = 16 + 5 * Math.sin(t * 5); p.happy = 1; p.tuft = 1;
    p.armL = 30 + 30 * Math.sin(t * 10); p.armR = 30 + 30 * Math.sin(t * 10 + 1); lean = A.moving ? A.dir * 8 : 3 * Math.sin(t * 2); p.turn = A.moving ? A.dir * 0.7 : 0; p.look = [p.turn, 0];
    if (nadaU < 0.3) dy += 40 * (1 - nadaU / 0.3);
  }
  // ---- no pomar: a maçã cai na cabeça do Tatá; todo mundo come ----
  const TB = T.cabecada + 1.82;
  if (name === 'tata' && win(t, TB, T.f33 + FIM(33) - T.f33 + 0.3)) {
    if (t < TB + 0.35) { sq = 1 - 0.2 * Math.sin((t - TB) / 0.35 * Math.PI); p.blink = true; }
    p.happy = 0; p.armL = [-70, -170, -30, -270]; p.look = [Math.sin(t * 5) * 0.6, -0.5]; p.tilt = 8 * Math.sin(t * 4); p.mouth = Math.max(v, 0.3);
  }
  if (win(t, T.f33, T.sobe4 + 0.3) && name !== 'boi' && !A.moving) {
    const pega = { tata: T.f33, pingo: T.f33 + 1.6, zuzu: T.f33 + 1.9 }[name];
    if (t > pega) { hold = { k: 'maca', mord: t > T.come ? Math.min(3, Math.floor((t - T.come) / 0.7 + (seed % 1))) : 0 };
      if (name !== 'zuzu' && !(name === 'tata' && inF(t, 33))) { const c = t > T.come ? Math.abs(Math.sin((t - T.come) * 4.5)) : 0; p.armL = [-60, -130, -24, -150 - 50 * c]; p.armR = [60, -130, 24, -150 - 50 * c]; }
      if (name === 'zuzu') p.armR = 70 + (t > T.come ? 40 * Math.abs(Math.sin((t - T.come) * 4.5)) : 0);
      if (t > T.come) { p.happy = 1; p.mouth = 0.2 + 0.3 * Math.abs(Math.sin(t * 11 + seed)); }
    }
  }
  // ---- alto do morro: sentados olhando a fazenda lá embaixo ----
  if (win(t, LAND(T.desce4) + 1.2, T.volta) && name !== 'boi' && !inF(t, 38) && !inF(t, 39) && !inF(t, 43)) { if (v < 0.03) { p.look = [0, -0.4]; p.happy = 1; } }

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
    hold = null;
  }
  // ---- nas costas do boi ----
  const mt = montado(name, t);
  if (mt) {
    const trote = at('boi', t).moving;
    p.legs = [0.5, 0.5]; p.happy = 1; dy = 0; lean = 0; sq = 1; dx = 0; rollBall = null; clip = null; clipY = undefined; hold = null;
    if (name === 'zuzu') { p.armL = p.armR = 70 + 40 * Math.sin(t * 14); p.tuft = 1; } else if (v > 0.03) { p.armR = [80, -190, 110 + 14 * Math.sin(t * 7), -250]; p.armL = [-60, -130, -20, -120]; } else UP2(p, Math.sin(t * 10) * 14);
    if (trote) dy = -Math.abs(Math.sin(t * 6.6 * Math.PI)) * 10;
    if (win(t, T.quebra, T.tchibum + 0.8)) { p.happy = 0; p.mouth = Math.max(v, 0.5); p.look = [0, 1]; dy = t > T.tchibum ? -Math.sin(clamp((t - T.tchibum) / 0.6) * Math.PI) * 70 : 0; if (name !== 'zuzu') { p.armL = [-70, -150, -40, -230]; p.armR = [70, -150, 40, -230]; } }
    if (win(t, T.tchibum + 0.8, T.saiRio + 3.0)) { p.happy = 1; if (t > T.tchibum + 0.8 && t < T.saiRio + 3) p.wet = 1; }
    if (v > 0.03 && name !== 'zuzu') p.look = [Math.sin(t * 0.9) * 0.5, 0];
    return { p, x: mt.x, y: mt.y, dy, lean, sq, rollBall: null, s: mt.s, hold, clip, op, ground: mt.ground, alto: mt.u > 0.2 };
  }
  return { p, x: A.x + dx * A.s, y: A.y, dy, lean, sq, rollBall, s: A.s, hold, clip, op, clipY, nadando };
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
  { const m = montado('tata', t); if (m) return { x: m.x + 10 * m.s, y: m.y + (-205 - 8) * m.s, s: m.s * 0.9, dir: 1, casca: 0 }; }
  if (t > T.volta - 0.5 && t < T.piuCabeca) return null;
  if (t >= T.piuCabeca) { const k = sm((t - T.piuCabeca) / 0.35), A = at('tata', t); return { x: A.x + 4 * A.s + (Pt.x - A.x), y: A.y + (Pt.dy - 300 - 40 * (1 - k)) * A.s + 30 * (1 - k), s: A.s * 0.85 * k, dir: 1, casca: 0, cabeca: 1 }; }
  const dir = Ta.dir || (at('tata', t).x > Ta.x ? 1 : -1) || 1, off = Ta.moving ? -dir * 80 : 85;
  return { x: Ta.x + off * Ta.s, y: Ta.y + 4, s: Ta.s, dir: Ta.moving ? dir : -1, casca: t < T.segue + 1 ? 1 : 0, hop: Ta.moving };
}
function desenhaPintinho(t) {
  const P = pintinhoPos(t); if (!P || P.s < 0.02) return '';
  const pius = [T.piu, T.f12 + 1.0, T.boiEntra + 0.3, T.f24 + 0.3, T.f25 + 0.5, T.piuCabeca]; const m = pius.some(a => win(t, a, a + 0.4)) ? Math.abs(Math.sin(t * 30)) : 0;
  const hop = P.hop ? -Math.abs(Math.sin(t * 12)) * 20 : 0;
  return (P.cabeca ? '' : `<ellipse cx="${f(P.x)}" cy="${f(P.y + 2)}" rx="${f(26 * P.s)}" ry="${f(5 * P.s)}" fill="#3a3a18" opacity="0.3"/>`) + `<g transform="translate(${f(P.x)} ${f(P.y + hop * P.s)}) scale(${f(P.s)})">${pintinho(t, m, P.casca, P.dir)}</g>`;
}


// ---- coisas novas da abertura e do passeio ----
function terraVoa(t, t0, x, y, n = 16) {
  let s = ''; const u = t - t0; if (u < 0 || u > 1.2) return s;
  for (let k = 0; k < n; k++) { const a = -Math.PI * (0.12 + 0.76 * (k / (n - 1))), v = 300 + (k % 3) * 90; s += `<circle cx="${f(x + Math.cos(a) * v * u)}" cy="${f(y + Math.sin(a) * v * u + 600 * u * u)}" r="${7 + (k % 3) * 3}" fill="#8a6440" stroke="${OL}" stroke-width="2"/>`; }
  return s;
}
function gotas(t, t0, x, y, dur = 0.9, n = 18, spread = 320, cor = '#7fd0f5') {
  const u = t - t0; if (u < 0 || u > dur) return ''; let s = '';
  for (let k = 0; k < n; k++) { const a = -Math.PI * (0.08 + 0.84 * ((k * 7) % n) / n), v = spread * (0.6 + (k % 4) * 0.25); s += `<ellipse cx="${f(x + Math.cos(a) * v * u)}" cy="${f(y + Math.sin(a) * v * u + 900 * u * u)}" rx="${f(7 + k % 3 * 2)}" ry="${f(10 + k % 3 * 2)}" fill="${cor}" stroke="#2f6a85" stroke-width="2" opacity="${f(1 - u / dur)}"/>`; }
  return s;
}
function aneis(t, t0, x, y, rx, dur = 1.6, n = 3) {
  let s = ''; for (let k = 0; k < n; k++) { const u = (t - t0 - k * 0.35) / dur; if (u < 0 || u > 1) continue; s += `<ellipse cx="${f(x)}" cy="${f(y)}" rx="${f(rx * (0.4 + u))}" ry="${f(rx * (0.4 + u) * 0.2)}" fill="none" stroke="#e8f8ff" stroke-width="${f(6 * (1 - u))}" opacity="${f(1 - u)}"/>`; }
  return s;
}
function folhasVoa(t, t0, x, y, n = 14, dur = 1.6, cor = '#6aa53e') {
  const u = t - t0; if (u < 0 || u > dur) return ''; let s = '';
  for (let k = 0; k < n; k++) { const a = -Math.PI * (k / n) * 2, v = 160 + (k % 4) * 60; s += `<ellipse transform="translate(${f(x + Math.cos(a) * v * u + Math.sin(t * 6 + k) * 20)} ${f(y + Math.sin(a) * v * u * 0.6 + 260 * u * u)}) rotate(${f(k * 40 + u * 400)})" rx="13" ry="6" fill="${cor}" stroke="${OL}" stroke-width="2" opacity="${f(1 - u / dur)}"/>`; }
  return s;
}
function moitaMilho(x, yb, h, w, t, mexe) { // touceira de milho na frente
  let s = ''; const n = Math.round(w / 24);
  for (let k = 0; k < n; k++) {
    const xx = x - w / 2 + (k + 0.5) * w / n, hh = h * (0.8 + 0.2 * Math.sin(k * 2.3)), sw = Math.sin(t * 2 + k) * 6 + mexe * Math.sin(t * 30 + k) * 14;
    s += `<path d="M${f(xx)} ${yb} Q${f(xx + sw * 0.5)} ${f(yb - hh / 2)} ${f(xx + sw)} ${f(yb - hh)}" stroke="${OL}" stroke-width="14" fill="none" stroke-linecap="round"/><path d="M${f(xx)} ${yb} Q${f(xx + sw * 0.5)} ${f(yb - hh / 2)} ${f(xx + sw)} ${f(yb - hh)}" stroke="#6f9e34" stroke-width="8" fill="none" stroke-linecap="round"/>`;
    for (let j = 0; j < 3; j++) { const yy = yb - hh * (0.3 + j * 0.22), sd = (j + k) % 2 ? 1 : -1, xs = xx + sw * (0.3 + j * 0.22); s += `<path d="M${f(xs)} ${f(yy)} q${sd * 46} -14 ${sd * 84} 34 q${-sd * 40} -22 ${-sd * 84} -24Z" fill="${G('#86b644')}" stroke="${OL}" stroke-width="3" stroke-linejoin="round"/>`; }
    if (k % 2 === 0) s += `<ellipse cx="${f(xx + sw * 0.55 + 14)}" cy="${f(yb - hh * 0.55)}" rx="13" ry="30" fill="${G('#f2c94a')}" stroke="${OL}" stroke-width="3" transform="rotate(18 ${f(xx + sw * 0.55 + 14)} ${f(yb - hh * 0.55)})"/>`;
  }
  return s;
}
function maca(r = 26, mord = 0) {
  let s = `<circle cx="0" cy="0" r="${r}" fill="${G('#e5382e')}" stroke="${OL}" stroke-width="${f(r * 0.14)}"/><path d="M0 ${-r} q2 -14 10 -18" stroke="#6a4630" stroke-width="${f(r * 0.18)}" fill="none" stroke-linecap="round"/><path d="M4 ${f(-r - 8)} q16 -10 24 2 q-14 8 -24 -2Z" fill="#6fae3a" stroke="${OL}" stroke-width="2"/>`;
  for (let k = 0; k < mord; k++) s += `<circle cx="${f(r * 0.95)}" cy="${f(-r * 0.4 + k * r * 0.55)}" r="${f(r * 0.38)}" fill="#fff6dc" stroke="${OL}" stroke-width="2.5"/>`;
  return s;
}
const MACAS = (() => { const L = [[1060, 330], [1225, 300], [1560, 330], [1080, 220], [1400, 210], [1640, 420], [1020, 470], [1300, 450], [1480, 470], [1180, 160], [1700, 300]]; return L.map(([x, y], k) => ({ x, y, k, ch: 930 + ((k * 37) % 70), tq: 0 })); })();
function macaY(m, t) { // cai da copa depois da cabeçada
  const t0 = T.cabecada + 1.05 + m.k * 0.11; if (t < t0) return { y: m.y, sw: Math.sin(t * 2 + m.k) * 3 };
  const g = 2600, u = t - t0, ch = m.k === 2 ? 990 - 270 * depth(990) : m.ch; let y = m.y + 0.5 * g * u * u;
  if (y < ch) return { y, sw: 0 };
  const tc = Math.sqrt(2 * (ch - m.y) / g), v = g * tc * 0.35, u2 = u - tc; const yb = ch - v * u2 + 0.5 * g * u2 * u2;
  if (m.k === 2) { const x = m.x + u2 * 260; return { y: Math.min(yb, 990), x, sw: u2 * 500, chao: yb >= 990 }; }
  return { y: Math.min(yb, ch), sw: 0 };
}
function pomarMacas(t) {
  let s = '';
  for (const m of MACAS) {
    if (m.k === 2 && t > T.cabecada + 1.05) continue; // essa vai na frente (cai no Tatá)
    if (m.k === 0 && t > T.f33 + 1.6) continue;  // o Pingo pegou
    if (m.k === 1 && t > T.f33 + 1.9) continue;  // a Zuzu pegou
    const P = macaY(m, t); s += `<g transform="translate(${f(P.x || m.x)} ${f(P.y)}) rotate(${f(P.sw)})">${maca(22)}</g>`;
  }
  return s;
}
function macaTata(t) {
  if (t < T.cabecada + 1.05 || t > T.f33) return '';
  const m = MACAS[2], P = macaY(m, t); return `<g transform="translate(${f(P.x || m.x)} ${f(P.y)}) rotate(${f(P.sw)})">${maca(24)}</g>`;
}
function estrelinhas(t, t0, dur, x, y, r) {
  if (t < t0 || t > t0 + dur) return ''; let s = '';
  for (let k = 0; k < 5; k++) { const a = t * 4 + k * Math.PI * 2 / 5; s += `<path transform="translate(${f(x + Math.cos(a) * r)} ${f(y + Math.sin(a) * r * 0.3)}) scale(${f(0.7 + 0.2 * Math.sin(t * 9 + k))})" d="${estrelaD(18)}" fill="#ffe14a" stroke="${OL}" stroke-width="3"/>`; }
  return s;
}
function passaros(t) {
  let s = ''; for (let k = 0; k < 5; k++) { const x = ((t * 60 + k * 230) % 2400) - 240, y = 300 + (k % 3) * 40 + Math.sin(t + k) * 10, w = Math.sin(t * 8 + k) * 10; s += `<path d="M${f(x - 22)} ${f(y - w)} Q${f(x - 10)} ${f(y - 12)} ${f(x)} ${f(y)} Q${f(x + 10)} ${f(y - 12)} ${f(x + 22)} ${f(y - w)}" stroke="#3a2a3a" stroke-width="4" fill="none" stroke-linecap="round"/>`; }
  return s;
}

// coisas de cada mundo (atrás dos personagens)
function propsMundo(nome, t) {
  if (nome === 'quintal') {
    let s = porta(195, 345, 860, 700, 0) + porta(1610, 1710, 800, 680, 0);
    s += `<path d="M330 494 C 400 484, 520 486, 612 470" stroke="${OL}" stroke-width="26" fill="none" stroke-linecap="round"/><path d="M330 494 C 400 484, 520 486, 612 470" stroke="#8a6446" stroke-width="18" fill="none" stroke-linecap="round"/>`;
    if (t > T.tremor) { const x = lerp(1960, 960, sm((t - T.tremor) / 2.3)); s += `<path d="M1960 1012 Q${f((1960 + x) / 2)} ${f(1000 + 10 * Math.sin(x / 90))} ${f(x)} 992" stroke="#7a5a32" stroke-width="10" fill="none" stroke-dasharray="20 14" opacity="0.7"/>`; }
    if (t > T.brota) s += `<ellipse cx="960" cy="992" rx="${f(100 * sm((t - T.brota) / 0.2))}" ry="22" fill="#4a3220" stroke="${OL}" stroke-width="3"/><path d="M850 996 q20 -26 50 -14 M1070 996 q-20 -26 -50 -14" stroke="#8a6440" stroke-width="10" fill="none"/>`;
    return s;
  }
  if (nome === 'fazenda') {
    let s = sombraNoCeleiro(t) + notas(t) + ninho(t) + bomba(t) + barril();
    const fuga = sm((t - T.muu - 0.15) / 1.6) * (1 - sm((t - M.boi.t0 - 2) / 2.2));
    [[960, 892, 0.62], [1110, 905, 0.6], [1250, 880, 0.55]].forEach(([x, y, sc], k) => s += galinha(t, k, x, y, sc, fuga));
    return s;
  }
  if (nome === 'rio') {
    const a = afunda(t); if (a < 1) return '';
    const B = at('boi', t), k = a / 150;
    return `<ellipse cx="${f(B.x)}" cy="${f(B.y - 4)}" rx="${f(230 * B.s * k)}" ry="${f(34 * B.s * k)}" fill="#4aa8d8" stroke="#e8f8ff" stroke-width="4"/>` +
      `<g transform="translate(${f(B.x - 190 * B.s)} ${f(B.y - 6 + 4 * Math.sin(t * 3))}) rotate(${f(-12 + 5 * Math.sin(t * 2))})"><rect x="-40" y="-8" width="80" height="16" rx="3" fill="#b98a58" stroke="${OL}" stroke-width="3"/></g>` +
      `<g transform="translate(${f(B.x + 200 * B.s)} ${f(B.y - 2 + 4 * Math.sin(t * 3 + 1))}) rotate(${f(16 + 5 * Math.sin(t * 2 + 1))})"><rect x="-34" y="-8" width="68" height="16" rx="3" fill="#b98a58" stroke="${OL}" stroke-width="3"/></g>`;
  }
  if (nome === 'pomar') return pomarMacas(t) + folhasVoa(t, T.cabecada + 1.0, 1330, 380, 26, 2.4) + folhasVoa(t, T.cabecada + 1.3, 1150, 300, 16, 2.2, '#8cc04a');
  if (nome === 'morro') return passaros(t);
  return '';
}
// coisas na frente dos personagens
function frente(t) {
  let s = '';
  const W = mundos(t), L = W[0];
  if (L === 'quintal' && !W[1]) s += `<g>${[[372, 512, 34, 0], [420, 528, 40, 1], [468, 506, 44, 0], [520, 530, 38, 1], [566, 508, 40, 0], [612, 492, 32, 1], [440, 480, 30, 1], [540, 478, 30, 0], [600, 470, 24, 0]].map(([x, y, r, c]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${c ? '#4f8a34' : '#5f9a3a'}" stroke="#2f4a1e" stroke-width="2.5"/>`).join('')}${[[380, 500], [430, 530], [480, 500], [530, 528], [575, 500], [610, 480]].map(([x, y]) => `<path d="M${x} ${y} l12 -8 M${x + 8} ${y + 12} l14 -5" stroke="#cde48f" stroke-width="2.5" opacity="0.7"/>`).join('')}</g>`;
  if (L === 'quintal' && !W[1] && t < T.ida + 3) {
    s += folhasVoa(t, T.folhas, 470, 470, 16, 1.4) + gotas(t, T.pulo, 1560, 900, 1.0, 22, 380) + aneis(t, T.pulo, 1560, 905, 160, 1.8) + gotas(t, T.sacode, 1270, 900, 1.0, 24, 300);
    if (win(t, T.desliza + 0.35, T.desliza + 1.4)) { const P = at('pingo', t); for (let k = 0; k < 3; k++) s += `<path d="M${f(P.x - 50 + k * 50)} ${f(P.y - 300 * P.s - 40)} l0 -${50 + k * 20}" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity="0.8"/>`; }
    if (win(t, T.tremor, T.brota)) { // montinho de terra andando por baixo da grama
      const u = sm((t - T.tremor) / 2.3), x = lerp(1960, 960, u) + Math.sin(t * 30) * 4, y = lerp(1012, 992, u), j = Math.abs(Math.sin(t * 18)) * 8;
      s += `<path d="M${f(x - 90)} ${f(y + 6)} C ${f(x - 60)} ${f(y - 60 - j)}, ${f(x + 60)} ${f(y - 60 - j)}, ${f(x + 90)} ${f(y + 6)}Z" fill="${G('#9a7044')}" stroke="${OL}" stroke-width="4"/>`;
      for (let k = 0; k < 5; k++) { const uu = ((t * 2.2 + k * 0.2) % 1); s += `<circle cx="${f(x + 60 + uu * 80)}" cy="${f(y - 20 - Math.sin(uu * Math.PI) * 50)}" r="6" fill="#8a6440" stroke="${OL}" stroke-width="2"/>`; }
    }
    s += terraVoa(t, T.brota, 960, 985) + brilhos(t, T.f7, 940, 760);
  }
  if (L === 'fazenda') {
    if (win(t, ES + 0.55, SAI + 0.6)) s += fenoFrente(t);
    if (win(t, ES + 0.4, SAI + 0.6)) s += barril();
    s += jato(t) + pingosAgua(t);
    if (win(t, T.racha + 0.1, T.racha + 0.5) || win(t, T.piu, T.piu + 0.6)) { const h = maoMundo('tata', t); s += brilhos(t, t < T.piu ? T.racha + 0.1 : T.piu, h[0], h[1] - 30, 0.6, 10, 160); }
  }
  if (L === 'milharal') {
    const mx = (n, a) => win(t, a, a + 0.8) ? 1 - (t - a) / 0.8 : 0;
    s += moitaMilho(MOITA.pingo[0], 1045, 360, 260, t, mx('p', T.f23 + 1.2) + mx('p', T.saem));
    s += moitaMilho(MOITA.zuzu[0], 1045, 360, 260, t, mx('z', T.f23 + 1.4) + mx('z', T.saem));
    s += moitaMilho(MOITA.tata[0] - 10, 1035, 165, 190, t, mx('t', T.f23 + 1.3) + mx('t', T.f24));
    s += folhasVoa(t, T.f23 + 1.25, MOITA.pingo[0], 820, 10, 1.0, '#86b644') + folhasVoa(t, T.f23 + 1.45, MOITA.zuzu[0], 820, 10, 1.0, '#86b644');
  }
  if (L === 'rio') {
    const B = at('boi', t), a = afunda(t);
    s += gotas(t, T.tchibum + 0.05, B.x, B.y - 20, 1.1, 30, 700) + aneis(t, T.tchibum + 0.05, B.x, B.y, 260, 1.8, 4);
    if (a > 1) s += `<path d="M${f(B.x - 200 * B.s)} ${f(B.y - 2)} q${f(50 * B.s)} -14 ${f(100 * B.s)} 0 t${f(100 * B.s)} 0 t${f(100 * B.s)} 0 t${f(100 * B.s)} 0" stroke="#e8f8ff" stroke-width="6" fill="none" stroke-linecap="round" transform="translate(${f(Math.sin(t * 3) * 10)} 0)"/>`;
    const Z = pose('zuzu', t); if (Z.nadando) s += `<path d="M${f(Z.x - 70 * Z.s)} ${f(Z.y - 30 * Z.s)} q${f(70 * Z.s)} ${f(26 * Z.s)} ${f(140 * Z.s)} 0" stroke="#e8f8ff" stroke-width="5" fill="none" stroke-linecap="round" opacity="0.9"/>` + aneis(t, Math.floor(t / 0.6) * 0.6, Z.x, Z.y - 30 * Z.s, 90 * Z.s, 1.2, 2);
    s += gotas(t, LAND(T.f29 + 0.3) + 0.55, 1200, 870, 0.8, 16, 300);
    if (win(t, T.saiRio + 2.2, T.saiRio + 3.2)) for (let k = 0; k < 4; k++) s += gotas(t, T.saiRio + 2.2 + k * 0.2, B.x + (k - 1.5) * 120, B.y - 300 * B.s, 0.8, 10, 340);
  }
  if (L === 'pomar') {
    s += macaTata(t);
    if (win(t, T.cabecada + 1.0, T.cabecada + 1.5)) { const k = 1 - (t - T.cabecada - 1.0) / 0.5; for (let j = 0; j < 4; j++) s += `<path d="M${1270 + j * 40} ${560 - j * 60} l${30 * k} -20" stroke="${OL}" stroke-width="6" stroke-linecap="round"/><path d="M${1390 - j * 40} ${560 - j * 60} l${-30 * k} -20" stroke="${OL}" stroke-width="6" stroke-linecap="round"/>`; }
    const B = pose('boi', t); s += estrelinhas(t, T.cabecada + 1.0, 2.6, B.x, B.y + (B.dy - 560) * B.s, 110 * B.s);
    const Ta = at('tata', t); s += estrelinhas(t, T.cabecada + 1.82, 2.4, Ta.x, Ta.y - 300 * Ta.s, 70 * Ta.s);
    if (win(t, T.come, T.sobe4 + 0.2)) s += `<g transform="translate(${f(B.x)} ${f(B.y + (B.dy - 300) * B.s)}) scale(${f(B.s)})">${maca(30, Math.min(3, Math.floor((t - T.come) / 0.7)))}</g>`;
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
  if (hold && hold.k === 'maca') { const h = maoLocal(name, p); obj = `<g transform="translate(${f(h[0])} ${f(h[1] + 6)})">${maca(30, hold.mord)}</g>`; }
  let g = `<g transform="translate(${f(x)} ${f(y + dy * s)}) scale(${f(s)}) rotate(${f(lean)}) scale(${f(1 / Math.sqrt(sq))} ${f(sq)})">${fn(p)}${obj}</g>`;
  if (p.wet) g += `<g transform="translate(${f(x)} ${f(y + dy * s)}) scale(${f(s)})"><path d="M-70 -300 q20 30 0 50 M60 -290 q-14 30 6 46 M-20 -330 q10 24 -4 40" stroke="#7fd0f5" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.8"/></g>`;
  if (P.clipY !== undefined) g = `<clipPath id="cy_${name}" clipPathUnits="userSpaceOnUse"><rect x="-3000" y="-3000" width="8000" height="${f(3000 + P.clipY)}"/></clipPath><g clip-path="url(#cy_${name})">${g}</g>`;
  if (P.clip) g = `<g clip-path="url(#${P.clip})">${g}</g>`;
  if (P.op !== undefined && P.op < 1) g = `<g opacity="${f(Math.max(0, P.op))}">${g}</g>`;
  const noAr = (name === 'zuzu' && s < 0.8 && lugar(t) === 'fazenda') || P.clip || P.alto || P.clipY !== undefined || P.nadando || (name === 'pingo' && t < T.desliza + 1.3) || (name === 'zuzu' && win(t, T.pulo, T.pulo + 0.45));
  return (noAr ? '' : shadow(x, (name === 'boi' ? 190 : name === 'tata' ? 95 : 85) * s * (P.op ?? 1), sombraY)) + g;
}
const shadow = (x, w, y) => `<ellipse cx="${f(x)}" cy="${f(y + 2)}" rx="${f(w)}" ry="${f(w * 0.16)}" fill="#3a3a18" opacity="0.33" filter="url(#sombraChao)"/>`;

// ---- câmera: [início, cx, cy, zoom inicial, zoom final, (cx final, cy final)] ----
const I = T.ida, V = T.volta, F = T.fim, MB = M.boi.t0;
const viaShots = (Vt, x0) => [[Vt, x0, 640, 1.2, 1.2, x0 + 700, 620], [Vt + 1.4, 960, 600, 1.05, 1.08]];
const SHOTS = [[0, 960, 560, 1.0, 1.06], [T.pulo - 0.2, 1500, 780, 1.9, 2.0], [T.sacode, 1290, 820, 2.3, 2.4], [T.folhas - 0.15, 470, 430, 2.3, 2.4],
  [T.desliza + 0.2, 430, 690, 1.45, 1.5], [T.desliza + 1.7, 700, 760, 1.4, 1.45], [T.tremor, 1500, 840, 1.6, 1.6, 1050, 860], [T.brota - 0.1, 960, 830, 2.1, 2.2],
  [T.f3, 900, 800, 1.6, 1.7], [T.muuLonge, 1250, 560, 1.05, 1.1], [T.f4, 1150, 820, 2.2, 2.3], [T.f5, 960, 830, 2.2, 2.3], [T.f6, 760, 800, 2.1, 2.2], [T.f7 - 0.2, 900, 800, 1.5, 1.6],
  [I, 900, 760, 1.35, 1.45], [I + 4.5, 900, 820, 1.9, 2.0], [TROCA1 - 0.6, 960, 600, 1.0, 1.0], [TROCA1 + TR + 1, 900, 820, 1.7, 1.8], [I + 24, 960, 620, 1.08, 1.15],
  // fazenda
  [T.faz0, 960, 620, 1.05, 1.1], [T.f8, 780, 790, 2.1, 2.2], [T.f9, 1080, 800, 1.7, 1.8], [T.f10, 960, 810, 2.2, 2.3], [T.ninho, 760, 760, 1.5, 1.55],
  [T.pega, 620, 800, 2.3, 2.5], [T.f12, 860, 800, 1.6, 1.65], [T.segue, 900, 760, 1.3, 1.35], [T.f13, 760, 800, 2.1, 2.2], [T.bomba, 1300, 740, 1.4, 1.45],
  [T.jato, 1600, 780, 2.0, 2.2], [T.risada, 1200, 720, 1.25, 1.3],
  [T.muu, 1180, 640, 1.08, 1.14], [T.f15, 1180, 810, 1.8, 1.9], [ES - 0.2, 960, 620, 1.02, 1.05],
  [T.f16, 1430, 690, 1.7, 1.8], [T.f17, 380, 760, 1.9, 2.0], [T.f18, 1430, 680, 1.7, 1.8], [SAI, 1020, 700, 1.25, 1.3],
  [MB + 1.9, 1100, 700, 1.25, 1.35], [MB + 8, 1460, 690, 1.7, 1.8], [MB + 12, 1100, 720, 1.3, 1.4], [MB + 16, 1000, 760, 1.6, 1.65], [MB + 19.5, 1100, 680, 1.2, 1.25],
  [T.f20, 1420, 690, 1.6, 1.7], [T.sobe, 1350, 650, 1.2, 1.25], ...viaShots(T.viagem1, 1300),
  // milharal
  [T.f21, 900, 650, 1.45, 1.55], [T.desce1, 960, 640, 1.12, 1.16], [T.f22, 1200, 800, 2.1, 2.2], [T.f23, 900, 660, 1.7, 1.8], [T.escondem - 0.4, 960, 620, 1.05, 1.08],
  [T.procura, 760, 660, 1.25, 1.3, 1150, 660], [T.f24, 1350, 730, 1.6, 1.7], [T.f25, 1480, 840, 2.3, 2.4], [T.saem, 960, 640, 1.08, 1.12], [T.sobe2, 1200, 650, 1.25, 1.3], ...viaShots(T.viagem2, 1200),
  // rio
  [T.f26, 960, 700, 1.5, 1.6], [T.f27, 1060, 690, 1.9, 2.0], [T.ponte, 960, 640, 1.2, 1.35], [T.quebra, 960, 620, 1.6, 1.7], [T.f28, 960, 600, 1.9, 2.0],
  [T.tchibum, 960, 640, 1.3, 1.35], [T.f29 + 0.4, 1150, 770, 1.7, 1.8], [T.nada, 960, 720, 1.25, 1.3], [T.saiRio, 960, 640, 1.1, 1.15], ...viaShots(T.viagem3, 1000),
  // pomar
  [T.f30, 820, 660, 1.5, 1.6], [T.desce3, 1000, 600, 1.05, 1.1], [T.f31, 360, 800, 2.1, 2.2], [T.f32, 820, 640, 1.6, 1.7], [T.cabecada, 1100, 560, 1.05, 1.1],
  [T.chuva + 0.35, 1480, 730, 1.5, 1.6], [T.f33, 1560, 800, 2.1, 2.2], [T.pegam, 1100, 700, 1.3, 1.3], [T.f34, 1240, 800, 2.0, 2.1], [T.come, 1100, 700, 1.3, 1.35], [T.sobe4, 1000, 640, 1.2, 1.25], ...viaShots(T.viagem4, 1050),
  // alto do morro
  [T.f35, 1300, 660, 1.6, 1.7], [T.desce4, 1000, 600, 1.05, 1.1], [T.f36, 760, 800, 2.1, 2.2], [T.f37, 1300, 660, 1.7, 1.8], [T.f38, 760, 790, 2.2, 2.3],
  [T.f39, 930, 790, 2.1, 2.2], [T.f40, 1300, 660, 1.7, 1.8],
  // volta
  [V, 960, 640, 1.15, 1.2], [V + 4, 960, 800, 1.8, 1.9], [TROCA2 - 0.6, 960, 600, 1.0, 1.0], [TROCA2 + TR + 1, 960, 800, 1.7, 1.8], [V + 18, 960, 660, 1.2, 1.25],
  // final
  [T.f41, 960, 790, 2.3, 2.4], [T.piuCabeca, 960, 740, 2.7, 2.8], [T.f42, 1060, 790, 2.1, 2.2], [T.f43, 760, 790, 2.3, 2.4], [T.f44, 960, 700, 1.3, 1.35],
  [F, 960, 760, 1.35, 1.45], [F + 7, 900, 820, 1.9, 2.0], [F + 13, 960, 640, 1.15, 1.2], [D.dur - 9, 960, 560, 1.0, 1.0]];
SHOTS.sort((a, b) => a[0] - b[0]);
function cam(t) {
  let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1][0] <= t) i++;
  const c = SHOTS[i], t1 = i + 1 < SHOTS.length ? SHOTS[i + 1][0] : D.dur, u = sm((t - c[0]) / Math.max(0.1, t1 - c[0]));
  let shake = 0;
  if (win(t, T.tremor, T.brota + 0.3)) shake = Math.sin(t * 80) * 3;
  if (win(t, T.muu, T.muu + 1.2)) shake = Math.sin(t * 70) * 7 * (1 - (t - T.muu) / 1.2);
  if (win(t, T.quebra, T.quebra + 0.5)) shake = Math.sin(t * 80) * 6;
  if (win(t, T.tchibum, T.tchibum + 0.8)) shake = Math.sin(t * 70) * 9 * (1 - (t - T.tchibum) / 0.8);
  if (win(t, T.cabecada + 1.0, T.cabecada + 1.6)) shake = Math.sin(t * 80) * 10 * (1 - (t - T.cabecada - 1.0) / 0.6);
  const z = lerp(c[3], c[4], u), hw = 960 / z, hh = 540 / z;
  const cx = c[5] !== undefined ? lerp(c[1], c[5], u) : c[1] + (u - 0.5) * 24, cy = c[6] !== undefined ? lerp(c[2], c[6], u) : c[2];
  return [clamp(cx + shake, hw, 1920 - hw), clamp(cy + shake * 0.5, hh, 1080 - hh), z];
}

const IMG = { quintal: 1, fazenda: 1, milharal: 1, rio: 1, pomar: 1, morro: 1 };
function frame(t) {
  const tc = Math.floor(t * 12) / 12;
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
  const ys = (n) => { const m = montado(n, tc); return m ? (n === 'zuzu' || m.u < 0.6 ? 5000 : at('boi', tc).y - 0.5) : at(n, tc).y - (n === 'zuzu' && at(n, tc).s < 0.8 && W[0] === 'fazenda' ? 2000 : 0); };
  const order = ['pingo', 'zuzu', 'tata', 'boi'].map(n => [n, ys(n)]).sort((a, b) => a[1] - b[1]).map(a => a[0]);
  let s = `<g filter="url(#tinta)">`; for (const n of order) { s += drawChar(n, tc); if (n === 'tata') s += desenhaPintinho(tc); } s += `</g>`;
  document.getElementById('atores').innerHTML = s;
  document.getElementById('frente').innerHTML = frente(tc);
  document.getElementById('gdefs').innerHTML = gradDefs();
  const tarde = t > TROCA2 ? sm((t - TROCA2) / TR) * 0.45 : 0;
  document.getElementById('tarde').setAttribute('opacity', f(tarde * 100) / 100 * 0.42);
  const ir = iris(t);
  document.getElementById('iris').setAttribute('d', ir < 0 ? '' : `M-10 -10 H1930 V1090 H-10Z M${f(960 - ir)} 540 a${f(ir)} ${f(ir)} 0 1 0 ${f(2 * ir)} 0 a${f(ir)} ${f(ir)} 0 1 0 ${f(-2 * ir)} 0Z`);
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
