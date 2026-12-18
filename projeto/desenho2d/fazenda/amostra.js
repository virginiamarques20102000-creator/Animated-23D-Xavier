// Amostra do episódio "O Boi da Cara Preta" (A Turma do Quintal): a turma na fazenda, o mugido, todo mundo se esconde,
// o boi aparece triste… e eles cantam pra ele. Tempos vêm de audio/boi_amostra.py.
const D = Object.assign({ dur: 23, T: {}, falas: [], musicas: {} }, window.DATA || {});
const T = D.T, M = D.musicas.boi || { t0: 99, dur: 9, bpm: 120, beat0: 0, refrao: 2, falas: [], boca: {} };
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const win = (t, a, b) => t >= a && t < b;
const depth = (y) => 0.36 + (y - 800) * 0.0032;
const blinkAt = (t, seed) => ((t * 0.29 + seed * 0.37) % 1) < 0.035;
function voice(name, t) {
  for (const l of D.falas) { if (l.quem !== name) continue; const i = Math.floor((t - l.t0) * 100); if (i >= 0 && i < l.env.length) { let s = 0, n = 0; for (let k = Math.max(0, i - 2); k <= Math.min(l.env.length - 1, i + 2); k++) { s += l.env[k]; n++; } return s / n; } }
  return 0;
}
const falando = (t) => D.falas.find(l => t >= l.t0 && t <= l.t0 + l.dur + 0.1);
const song = (t) => t >= M.t0 && t < M.t0 + M.dur;
function songE(name, t) { if (!song(t)) return 0; const v = (M.boca || {})[name] || [], i = Math.floor((t - M.t0) * 100); if (i >= v.length) return 0; let a = 0; for (let k = -2; k <= 2; k++) a += v[Math.max(0, Math.min(v.length - 1, i + k))]; return a / 5; }
const beat = (t) => song(t) ? (t - M.t0 - M.beat0) * M.bpm / 60 : t * 2;
const ES = T.esconde, SAI = T.sai, BE = T.boiEntra;

// ---- caminhos [t, x, y, escala] ----
const PATH = {
  pingo: [[0, 640, 970], [ES, 640, 970], [ES + 0.45, 560, 988], [SAI, 560, 988], [SAI + 1.3, 780, 975]],
  zuzu: [[0, 840, 975], [ES + 0.05, 840, 975], [ES + 0.75, 330, 862, 0.55], [SAI + 0.4, 330, 862, 0.55], [SAI + 1.3, 990, 978]],
  tata: [[0, 1040, 985], [ES, 1040, 985], [ES + 0.9, 130, 980], [SAI + 0.3, 130, 980], [SAI + 1.9, 1170, 988]],
  boi: [[0, 2350, 1000, 0.97], [BE, 2350, 1000, 0.97], [BE + 1.6, 1470, 1000, 0.97]],
};
function at(name, t) {
  const P = PATH[name]; const sc = (k) => k[3] !== undefined ? k[3] : depth(k[2]);
  if (t <= P[0][0]) return { x: P[0][1], y: P[0][2], s: sc(P[0]), moving: 0, dir: 0 };
  for (let i = 0; i + 1 < P.length; i++) { const a = P[i], b = P[i + 1]; if (t <= b[0]) { const u = (t - a[0]) / Math.max(1e-3, b[0] - a[0]), d = Math.hypot(b[1] - a[1], b[2] - a[2]), mv = d > 1; return { x: lerp(a[1], b[1], mv ? u : 0), y: lerp(a[2], b[2], mv ? u : 0), s: lerp(sc(a), sc(b), mv ? u : 0), moving: mv ? 1 : 0, dir: Math.sign(b[1] - a[1]), speed: d / Math.max(0.05, b[0] - a[0]), u }; } }
  const L = P[P.length - 1]; return { x: L[1], y: L[2], s: sc(L), moving: 0, dir: 0 };
}
const UP2 = (p, w = 0) => { p.armL = [-80, -190, -92 + w, -250]; p.armR = [80, -190, 92 - w, -250]; };

function pose(name, t) {
  const A = at(name, t), v = voice(name, t), se = songE(name, t), S = song(t), seed = name.length * 1.7;
  const p = { t, blink: blinkAt(t, name.length), look: [0, 0], mouth: v, legs: [0, 0], tilt: 0, turn: 0 };
  let dx = 0, dy = 0, lean = 0, sq = 1, ball = null, clip = null;
  const fl = falando(t);
  // olhar para quem fala
  if (fl && fl.quem !== name) { const o = at(fl.quem, t); p.turn = clamp((o.x - A.x) / 300, -0.8, 0.8); p.look = [p.turn, 0]; }
  // andando
  if (A.moving) {
    const run = A.speed > 330 ? 1.6 : 1, w = t * 4.2 * run * Math.PI;
    p.legs = [Math.max(0, Math.sin(w)), Math.max(0, -Math.sin(w))]; dy = -Math.abs(Math.sin(w)) * 14 * run; lean = A.dir * 4 * run; p.turn = A.dir * 0.75; p.look = [A.dir * 0.8, 0];
    const sw = Math.sin(w) * 22 * run;
    if (name === 'pingo') { p.armL = [-66, -112 + sw * 0.3, -60 + sw, -72]; p.armR = [66, -112 - sw * 0.3, 60 - sw, -72]; }
    if (name === 'zuzu') { p.armL = 10 + sw * 0.6; p.armR = 10 - sw * 0.6; }
    if (name === 'tata') { p.armL = [-74, -104, -72 + sw * 0.6, -76]; p.armR = [74, -104, 72 - sw * 0.6, -76]; }
    if (name === 'boi') { p.legs = [Math.max(0, Math.sin(w * 0.8)) * 0.7, Math.max(0, -Math.sin(w * 0.8)) * 0.7]; dy = -Math.abs(Math.sin(w * 0.8)) * 8; p.turn = -0.4; p.look = [-0.6, 0.4]; lean = -2; }
  }
  // vida: respira e balança
  if (!A.moving) { dy += -Math.abs(Math.sin(t * 2.2 + seed)) * 5; lean += 2 * Math.sin(t * 1.1 + seed); sq *= 1 + 0.025 * Math.sin(t * 2.6 + seed); p.tilt += 4 * Math.sin(t * 1.4 + seed); }
  // gestos ao falar
  if (v > 0.03 && !A.moving) { const k = Math.min(1, v * 2.2); dy -= Math.abs(Math.sin(t * 8.5)) * 10 * k; p.tilt += 6 * k * Math.sin(t * 5.2); }

  // ---- antes do mugido: olhando a fazenda ----
  if (t < T.muu) {
    p.happy = 1; p.look = [Math.sin(t * 0.9 + seed) * 0.6, -0.2];
    if (name === 'zuzu') { const k = Math.sin(t * 12); p.armL = p.armR = 60 + 30 * k; p.tuft = 1; dy -= Math.abs(Math.sin(t * 5)) * 12; }
    if (name === 'pingo') { p.armR = [80, -170, 140, -210]; p.turn = 0.3; }
    if (name === 'tata') { const k = Math.sin(t * 14); p.armL = [-60, -130, -16 + k * 6, -126]; p.armR = [60, -130, 16 - k * 6, -126]; }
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
  if (name === 'tata' && win(t, ES - 0.05, SAI + 0.3)) { ball = A.moving ? (t - ES) * 700 * (A.dir || -1) : (ES + 0.9 - ES) * 700 * -1 + Math.sin(t * 40) * 3; if (!A.moving) dx = Math.sin(t * 38) * 2.5; }
  if (name === 'tata' && win(t, SAI + 0.3, SAI + 0.6)) sq = 1 + 0.3 * Math.sin((t - SAI - 0.3) / 0.3 * Math.PI);
  if (name === 'zuzu' && win(t, ES + 0.05, ES + 0.75)) { const u = (t - ES - 0.05) / 0.7; dy = -Math.sin(u * Math.PI) * 300 + u * u * 60; p.armL = p.armR = 40 + 50 * Math.sin(t * 28); p.tuft = 1; p.legs = [0.6, 0.6]; }
  if (name === 'zuzu' && win(t, ES + 0.75, SAI + 0.4)) { // dentro do feno; espia quando o boi fala
    const peek = sm((t - T.f3 - 0.8) / 0.5) * (1 - sm((t - T.f4 + 0.3) / 0.4)); dy = 60 - peek * 120; p.look = [1, 0.2]; p.happy = 0; p.armL = p.armR = 0;
    if (t > T.f4 - 0.2) dy = 60 - sm((t - SAI - 0.1) / 0.3) * 200;
  }
  if (name === 'zuzu' && win(t, SAI + 0.4, SAI + 1.3)) { const u = (t - SAI - 0.4) / 0.9; dy -= Math.sin(u * Math.PI) * 120; p.armL = p.armR = 40 + 50 * Math.sin(t * 28); p.tuft = 1; p.happy = 1; }
  if (name === 'pingo' && win(t, ES + 0.4, SAI + 0.5)) { // atrás do barril
    clip = 'cpBarril'; const peek = sm((t - T.f3 - 1.4) / 0.4) * (1 - sm((t - SAI + 0.4) / 0.3));
    let h = 230 - peek * 85; if (t > SAI - 0.1) h = 230 - sm((t - SAI + 0.1) / 0.5) * 230; dy = Math.min(h, sm((t - ES - 0.4) / 0.25) * 230);
    p.look = [1, 0]; p.turn = 0.4; p.happy = 0; p.mouth = 0;
  }
  // ---- o boi ----
  if (name === 'boi') {
    p.sad = t < T.f4 + 1 ? 1 : lerp(1, 0, sm((t - T.f4 - 1) / 1.5)); p.tear = win(t, T.funga, T.f4 + 1.5) ? 1 : 0; p.look = [-0.6, 0.5]; p.tilt = 6 * Math.sin(t * 1.2); p.turn = -0.3;
    if (win(t, T.funga, T.f3)) { p.tilt = -6; dy = -Math.abs(Math.sin((t - T.funga) * 9)) * 6; }
    if (t > T.f4) { const o = at('pingo', t); p.look = [clamp((o.x - A.x) / 400, -1, 1), 0.3]; }
  }
  // ---- Pingo: "Ele tá triste! Vamos cantar pra ele!" ----
  if (name === 'pingo' && win(t, T.f4, T.f4 + D.falas[3].dur + 0.2) && !A.moving) {
    const u = (t - T.f4) / D.falas[3].dur;
    if (u < 0.45) { p.armR = [96, -170, 160, -196]; p.turn = 0.7; p.look = [1, 0]; p.happy = 0; } else { UP2(p, Math.sin(t * 16) * 10); p.happy = 1; }
  }
  if (name !== 'boi' && win(t, SAI + 0.5, T.f4 + 4) && !A.moving && name !== 'pingo') { p.look = [1, 0]; p.turn = 0.5; }

  // ---- música: todo mundo dança, o boi também ----
  if (S && !A.moving && t > M.t0 + 1.2) {
    const b = beat(t), ph = b * Math.PI, bar = Math.floor(b / 4);
    p.legs = [Math.max(0, Math.sin(ph)) * 0.7, Math.max(0, -Math.sin(ph)) * 0.7];
    dy = -Math.abs(Math.sin(ph)) * (name === 'boi' ? 14 : 18); lean = 5 * Math.sin(ph / 2); p.tilt = 7 * Math.sin(ph / 2 + 0.5); p.turn = 0.35 * Math.sin(ph / 4); p.look = [p.turn, 0];
    const fase = { pingo: 0, zuzu: Math.PI, tata: Math.PI / 2, boi: 0 }[name]; dx = (name === 'boi' ? 20 : 40) * Math.sin(ph / 2 + fase);
    if (Math.floor(b) % 4 === 3 && name !== 'boi') { const u = b % 1; dy = -Math.sin(u * Math.PI) * 70; }
    p.happy = 1;
    if (name === 'pingo') { p.mouth = clamp(se * 1.1); p.heart = 1; const w = Math.sin(ph * 2) * 18; if (bar % 2 === 0) { p.armL = [-80, -190, -92 + w, -250]; p.armR = [80, -190, 92 - w, -250]; } else { const c = Math.abs(Math.sin(ph)); p.armL = [-70, -120, -18 - 30 * c, -150]; p.armR = [70, -120, 18 + 30 * c, -150]; } }
    if (name === 'zuzu') { p.mouth = clamp(se * 1.1); p.tuft = clamp(se * 1.3); const fl2 = 25 + 55 * Math.abs(Math.sin(ph)); p.armL = fl2; p.armR = bar % 2 ? 90 - fl2 * 0.5 : fl2; }
    if (name === 'tata') { p.mouth = clamp(se * 0.95); const k = Math.sin(ph); p.armL = [-78, -150 - 20 * k, -84, -200 - 30 * k]; p.armR = [78, -150 + 20 * k, 84, -200 + 30 * k]; }
    if (name === 'boi') { p.sad = 0; p.tear = 0; p.ear = 1; p.tail = 1; p.mouth = 0; p.tilt = 9 * Math.sin(ph / 2); p.look = [0, 0]; }
  }
  return { p, x: A.x + dx * A.s, y: A.y, dy, lean, sq, s: A.s, ball, clip };
}

function drawChar(name, t) {
  const P = pose(name, t); const { p, x, y, dy, lean, sq, s } = P;
  const sombra = (w) => `<ellipse cx="${f(x)}" cy="${f(y + 2)}" rx="${f(w * s)}" ry="${f(w * s * 0.16)}" fill="#3a3a18" opacity="0.33" filter="url(#sombraChao)"/>`;
  if (P.ball !== null) return sombra(70) + `<g transform="translate(${f(x)} ${f(y)}) scale(${f(s)})">${tata({ t, ball: true, ballR: 80, roll: P.ball })}</g>`;
  const fn = { pingo, zuzu, tata, boi }[name];
  let g = `<g transform="translate(${f(x)} ${f(y + dy * s)}) scale(${f(s)}) rotate(${f(lean)}) scale(${f(1 / Math.sqrt(sq))} ${f(sq)})">${fn(p)}</g>`;
  if (P.clip) g = `<g clip-path="url(#${P.clip})">${g}</g>`;
  const noAr = name === 'zuzu' && s < 0.8;
  return (noAr || P.clip ? '' : sombra(name === 'boi' ? 190 : name === 'tata' ? 95 : 85)) + g;
}

// ---- objetos ----
function galinha(t, k, x, y, sc, fuga) { // galinha branquinha ciscando; no susto sai correndo batendo as asas
  let dx = 0, bob = 0, peck = Math.max(0, Math.sin(t * 3 + k * 2)) ** 6, fl = 0, dir = k % 2 ? 1 : -1;
  if (fuga > 0) { dx = dir * fuga * 1400; bob = -Math.abs(Math.sin(t * 22)) * 18; peck = 0; fl = Math.sin(t * 40); }
  const tr = `translate(${f(x + dx)} ${f(y + bob)}) scale(${f(sc * (fuga > 0 ? -dir : (k % 2 ? 1 : -1)))} ${f(sc)})`;
  return `<g transform="${tr}"><path d="M-14 0 l-4 -26 M10 0 l4 -26" stroke="#e8a030" stroke-width="5" stroke-linecap="round"/>` +
    `<path d="M-46 -60 C -60 -80, -52 -100, -40 -96 C -30 -110, -20 -96, -26 -84 Z" fill="#fff" stroke="${OL}" stroke-width="3.5"/>` +
    `<ellipse cx="0" cy="-50" rx="40" ry="30" fill="${G('#fbf6ec')}" stroke="${OL}" stroke-width="3.5"/>` +
    `<path d="M-8 -54 q-20 ${f(-10 - fl * 24)} -30 ${f(2 - fl * 20)} q16 8 30 -2" fill="#f1e8d6" stroke="${OL}" stroke-width="3"/>` +
    `<g transform="rotate(${f(peck * 55)} 22 -60)"><circle cx="34" cy="-80" r="17" fill="${G('#fbf6ec')}" stroke="${OL}" stroke-width="3.5"/><path d="M26 -96 q4 -12 10 -2 q4 -12 10 0 q4 -6 4 6" fill="#e64a3a" stroke="${OL}" stroke-width="2.5"/>` +
    `<path d="M49 -82 l14 5 l-14 5z" fill="#f2b33a" stroke="${OL}" stroke-width="2.5" stroke-linejoin="round"/><circle cx="40" cy="-84" r="3.2" fill="${OL}"/><path d="M47 -72 q4 10 -2 12 q-4 -4 2 -12z" fill="#e64a3a"/></g></g>`;
}
function barril() { return `<g transform="translate(560 1012)"><path d="M-82 0 C -96 -60, -96 -130, -82 -190 L82 -190 C 96 -130, 96 -60, 82 0Z" fill="${G('#b57a40')}" stroke="${OL}" stroke-width="5"/><path d="M-90 -40 L90 -40 M-90 -150 L90 -150" stroke="#5a5a5a" stroke-width="10"/><path d="M-90 -40 L90 -40 M-90 -150 L90 -150" stroke="${OL}" stroke-width="2" opacity="0.6"/><path d="M-40 -186 L-44 -4 M40 -186 L44 -4" stroke="#8a5a2a" stroke-width="3"/></g>`; }
function fenoFrente(t) { // parte da frente do monte de feno (a Zuzu some lá dentro)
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
function notas(t) { // notinhas musicais subindo durante a música
  if (!song(t) || t < M.t0 + 1.5) return ''; let s = '';
  for (let k = 0; k < 10; k++) { const u = ((t - M.t0) * 0.45 + k * 0.1) % 1, x = 600 + (k * 157) % 1000 + Math.sin(t * 2 + k) * 30, y = 900 - u * 520; s += `<g transform="translate(${f(x)} ${f(y)}) rotate(${f(Math.sin(t * 3 + k) * 15)}) scale(${f(0.9 + (k % 3) * 0.2)})" opacity="${f(Math.min(1, (1 - u) * 2))}"><ellipse cx="0" cy="0" rx="13" ry="10" fill="${['#ff6fb5', '#3d9bff', '#ffd21f', '#45d35a'][k % 4]}" stroke="${OL}" stroke-width="3" transform="rotate(-20)"/><path d="M11 -4 L11 -46 q10 4 18 14" fill="none" stroke="${OL}" stroke-width="4" stroke-linecap="round"/></g>`; }
  return s;
}

// ---- câmera ----
const SHOTS = [[0, 960, 600, 1.0, 1.06], [T.muu, 1180, 640, 1.08, 1.14], [T.f2, 980, 800, 1.7, 1.8], [ES - 0.2, 960, 620, 1.02, 1.05],
  [T.f3, 1430, 690, 1.7, 1.8], [SAI, 1020, 700, 1.25, 1.3], [M.t0 + 1.9, 1100, 700, 1.25, 1.35], [M.t0 + 5.9, 1150, 740, 1.5, 1.58], [D.dur - 1.2, 1060, 680, 1.2, 1.2]];
function cam(t) {
  let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1][0] <= t) i++;
  const c = SHOTS[i], t1 = i + 1 < SHOTS.length ? SHOTS[i + 1][0] : D.dur, u = sm((t - c[0]) / Math.max(0.1, t1 - c[0]));
  let shake = 0; if (win(t, T.muu, T.muu + 1.2)) shake = Math.sin(t * 70) * 7 * (1 - (t - T.muu) / 1.2);
  const z = lerp(c[3], c[4], u), hw = 960 / z, hh = 540 / z;
  return [clamp(c[1] + (u - 0.5) * 24 + shake, hw, 1920 - hw), clamp(c[2] + shake * 0.5, hh, 1080 - hh), z];
}

// ---- legendas animadas da música ----
const COR = { pingo: '#3d9bff', zuzu: '#ffd21f', tata: '#45d35a', todos: '#ff6fb5' };
const LINHAS = []; { const g = {}; for (const w of M.falas || []) (g[w.linha] = g[w.linha] || []).push({ ...w, t: w.t + M.t0, fim: w.fim + M.t0 }); Object.values(g).forEach(ws => LINHAS.push({ ws, a: ws[0].t, b: ws[ws.length - 1].fim })); }
LINHAS.sort((a, b) => a.a - b.a); LINHAS.forEach((l, i) => { const nx = LINHAS[i + 1]; l.ini = l.a - 0.45; l.fimV = nx ? Math.min(l.b + 0.9, nx.a - 0.5) : l.b + 1.0; });
function girassol(x, y, t, i) { const r = t * 50 + i * 40; let s = `<g transform="translate(${f(x)} ${f(y + Math.sin(t * 6 + i) * 6)}) rotate(${f(r)})">`; for (let k = 0; k < 10; k++) s += `<ellipse cy="-20" rx="7" ry="13" transform="rotate(${k * 36})" fill="#ffd21f" stroke="${OL}" stroke-width="2.5"/>`; return s + `<circle r="12" fill="#7a4a1e" stroke="${OL}" stroke-width="2.5"/></g>`; }
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
function legenda(t) {
  const G0 = document.getElementById('legenda'); const L = LINHAS.find(l => t >= l.ini && t < l.fimV);
  if (!L) { G0.innerHTML = ''; return; }
  const ent = sm((t - L.ini) / 0.3), sai = 1 - sm((t - (L.fimV - 0.25)) / 0.25), vis = Math.min(ent, sai), FS = 74;
  let tx = '', py = 0;
  L.ws.forEach((w, i) => { const u = t - w.t, canta = t >= w.t && t < w.fim + 0.05, foi = u >= 0, pop = u >= 0 && u < 0.3 ? Math.sin(u / 0.3 * Math.PI) : 0;
    const fs = FS * (1 + 0.28 * pop + (canta ? 0.06 : 0)), yy = -22 * pop, cor = foi ? (w.quem === 'todos' ? ['#ff6fb5', '#3d9bff', '#ffd21f', '#45d35a'][i % 4] : COR[w.quem] || '#fff') : '#ffffff';
    tx += `<tspan dy="${f(yy - py)}" font-size="${f(fs)}" fill="${cor}">${(i ? ' ' : '') + (i ? w.palavra : cap(w.palavra))}</tspan>`; py = yy; });
  const sc = lerp(0.6, 1, vis) * (1 + 0.025 * Math.sin(beat(t) * Math.PI)), yb = 968 + (1 - ent) * 60;
  G0.innerHTML = `<g transform="translate(960 ${f(yb)}) scale(${f(sc)})" opacity="${f(vis)}"><rect id="legBox" rx="46" fill="url(#legG)" stroke="#8a4f12" stroke-width="7"/><text id="legTx" style="white-space:pre" text-anchor="middle" dominant-baseline="middle" font-family="Fredoka, sans-serif" font-weight="700" stroke="#3a2414" stroke-width="10" stroke-linejoin="round" paint-order="stroke">${tx}</text><g id="legEnf"></g></g>`;
  const bb = document.getElementById('legTx').getBBox(), w = Math.max(bb.width + 110, 420), h = 112, Rr = document.getElementById('legBox');
  Rr.setAttribute('x', f(-w / 2)); Rr.setAttribute('y', f(-h / 2 - 6)); Rr.setAttribute('width', f(w)); Rr.setAttribute('height', f(h));
  document.getElementById('legEnf').innerHTML = girassol(-w / 2, -h / 2, t, 0) + girassol(w / 2, -h / 2, t, 1) + girassol(-w / 2 + 14, h / 2 - 10, t, 2) + girassol(w / 2 - 14, h / 2 - 10, t, 3);
}

function frame(t) {
  const tc = Math.floor(t * 12) / 12; // bonecos "de dois em dois" (12 desenhos por segundo), câmera lisa
  const [cx, cy, z] = cam(t);
  document.getElementById('mundo').setAttribute('transform', `translate(960 540) scale(${f(z * 1000) / 1000}) translate(${f(-cx)} ${f(-cy)})`);
  const fuga = sm((tc - T.muu - 0.15) / 1.6);
  let fundo = sombraNoCeleiro(tc) + notas(tc);
  [[960, 892, 0.62], [1110, 905, 0.6], [1250, 880, 0.55]].forEach(([x, y, s], k) => fundo += galinha(tc, k, x, y, s, fuga));
  document.getElementById('fundo').innerHTML = fundo;
  const order = ['pingo', 'zuzu', 'tata', 'boi'].map(n => [n, at(n, tc).y]).sort((a, b) => a[1] - b[1]).map(a => a[0]);
  let s = `<g filter="url(#tinta)">`; for (const n of order) s += drawChar(n, tc); s += `</g>`;
  document.getElementById('atores').innerHTML = s;
  let fr = barril(); if (win(tc, ES + 0.55, SAI + 0.6)) fr = fenoFrente(tc) + fr; 
  document.getElementById('frente').innerHTML = fr;
  document.getElementById('gdefs').innerHTML = gradDefs();
  document.getElementById('preto').setAttribute('opacity', f(Math.max(1 - sm(t / 0.4), sm((t - (D.dur - 0.5)) / 0.45))));
  legenda(t);
}
window.frame = frame;
