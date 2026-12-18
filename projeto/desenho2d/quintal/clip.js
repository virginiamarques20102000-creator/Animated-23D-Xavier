// Teste da abertura de "A Turma do Quintal": cada um sai da sua casinha, eles se encontram, conversam,
// "Vamos imaginar!" e começa a música. Personagens em 2.5D (volume, cabeça que gira, profundidade).
const D = Object.assign({ dur: 42, falas: [], song: null }, window.DATA || {});
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const blinkAt = (t, seed) => ((t * 0.29 + seed * 0.37) % 1) < 0.035;
const depth = (y) => 0.36 + (y - 800) * 0.0032; // mais perto da câmera = maior

// ---- horário de cada fala ----
const FALA_T = [2.7, 5.4, 8.0, 11.6, 14.4, 16.4, 18.2, 21.8];
const falas = D.falas.map((l, i) => Object.assign({ t0: FALA_T[i] }, l));
function voice(name, t) { // energia da voz do personagem no instante t
  for (const l of falas) {
    if (l.quem !== name && !(l.quem === 'todos')) continue;
    const i = Math.floor((t - l.t0) * 100);
    if (i >= 0 && i < l.env.length) { let s = 0, n = 0; for (let k = Math.max(0, i - 2); k <= Math.min(l.env.length - 1, i + 2); k++) { s += l.env[k]; n++; } return s / n; }
  }
  return 0;
}
const SONG0 = 22.6;
function songE(t) { if (!D.song || t < SONG0) return 0; const i = Math.floor((t - SONG0) * 100), v = D.song.vox; if (i >= v.length) return 0; let s = 0; for (let k = -2; k <= 2; k++) s += v[Math.max(0, Math.min(v.length - 1, i + k))]; return s / 5; }
const beat = (t) => D.song ? (t - SONG0 - D.song.beat0) * D.song.bpm / 60 : t * 2;

// ---- trajetos: [t, x, y] (a profundidade sai do y) ----
const PATH = {
  pingo: [[1.2, 270, 858], [2.2, 330, 880], [8.6, 330, 880], [11.0, 760, 960]],
  zuzu: [[4.2, 1660, 798], [4.6, 1660, 810], [5.1, 1520, 875], [9.0, 1520, 875], [11.2, 1150, 965]],
  tata: [[7.3, 1180, 905], [10.2, 1180, 905], [11.3, 960, 985]],
};
function at(name, t) {
  const P = PATH[name]; if (t <= P[0][0]) return { x: P[0][1], y: P[0][2], moving: 0, dir: 0 };
  for (let i = 0; i + 1 < P.length; i++) {
    const a = P[i], b = P[i + 1];
    if (t <= b[0]) { const u = (t - a[0]) / (b[0] - a[0]), mv = Math.hypot(b[1] - a[1], b[2] - a[2]) > 1; return { x: lerp(a[1], b[1], mv ? u : 0), y: lerp(a[2], b[2], mv ? u : 0), moving: mv ? 1 : 0, dir: Math.sign(b[1] - a[1]), u, seg: i }; }
  }
  const L = P[P.length - 1]; return { x: L[1], y: L[2], moving: 0, dir: 0 };
}

// ---- pose de cada um no instante t ----
function pose(name, t) {
  const A = at(name, t), v = voice(name, t), se = songE(t), b = beat(t);
  const p = { t, blink: blinkAt(t, name.length), look: [0, 0], mouth: v, legs: [0, 0], tilt: 0, turn: 0 };
  let dy = 0, lean = 0, sq = 1, rollBall = null;
  const speaking = falas.find(l => t >= l.t0 && t <= l.t0 + l.dur + 0.1);
  // quem está falando atrai os olhares
  if (speaking && speaking.quem !== name && speaking.quem !== 'todos' && t > 11) { const o = at(speaking.quem, t); p.turn = clamp((o.x - A.x) / 300, -0.8, 0.8); p.look = [p.turn, 0]; }
  if (A.moving) { // ciclo de caminhada: passo, balanço, braços opostos, corpo virado para onde anda
    const w = (t * 4.2) * Math.PI; p.legs = [Math.max(0, Math.sin(w)), Math.max(0, -Math.sin(w))];
    dy = -Math.abs(Math.sin(w)) * 14; lean = A.dir * 4; p.turn = A.dir * 0.75; p.look = [A.dir * 0.8, 0]; p.tilt = A.dir * 3;
    const sw = Math.sin(w) * 22;
    if (name === 'pingo') { p.armL = [-66, -112 + sw * 0.3, -60 + sw, -72]; p.armR = [66, -112 - sw * 0.3, 60 - sw, -72]; }
    if (name === 'zuzu') { p.armL = 10 + sw * 0.6; p.armR = 10 - sw * 0.6; }
    if (name === 'tata') { p.armL = [-74, -104, -72 + sw * 0.6, -76]; p.armR = [74, -104, 72 - sw * 0.6, -76]; }
  }
  if (name === 'pingo') {
    if (t > 2.2 && t < 3.6) { const k = sm((t - 2.2) / 0.4) * (1 - sm((t - 3.3) / 0.3)); p.armL = [-80, lerp(-110, -200, k), lerp(-66, -100, k), lerp(-72, -262, k)]; p.armR = [80, lerp(-110, -200, k), lerp(66, 100, k), lerp(-72, -262, k)]; p.happy = k > 0.5 ? 1 : 0; }
    if (t > 11.6 && t < 14.2) { p.armR = [76, -160, 104, -150]; } // gesto de pergunta
    if (t > 18.2 && t < 21.6) { p.heart = sm((t - 18.6) / 0.4); const k = Math.sin((t - 18.2) * 3); p.armR = [80, -190, 96, -258]; p.armL = [-70, -130, -40 + k * 10, -110]; }
  }
  if (name === 'zuzu') {
    if (t > 4.6 && t < 5.1) { const u = (t - 4.6) / 0.5; dy = -Math.sin(u * Math.PI) * 70; p.armL = p.armR = 70; p.tuft = 1; } // pulinho da casinha
    if (t > 14.4 && t < 16.3) { p.look = [0.3, -0.8]; p.tilt = -8; p.armL = 40 + 30 * Math.sin(t * 12); p.armR = 40 + 30 * Math.sin(t * 12 + 1); p.tuft = 0.8; p.happy = t > 15.4 ? 1 : 0; }
  }
  if (name === 'pingo' && t < 1.05) return { hidden: true };
  if (name === 'zuzu' && t < 3.95) return { hidden: true };
  if (name === 'tata') {
    if (t < 7.3) return { hidden: true };
    if (t < 7.9) { const u = sm((t - 7.3) / 0.45); dy = lerp(260, 0, u) - Math.sin(u * Math.PI) * 40; p.look = [0, -0.5]; p.mouth = 0.4; } // brota do buraco
    if (t > 10.2 && t < 11.3) { rollBall = (t - 10.2) / 1.1; }
    if (t > 11.3 && t < 11.65) sq = 1 + 0.25 * Math.sin((t - 11.3) / 0.35 * Math.PI);
    if (t > 16.4 && t < 18) { const k = Math.sin(t * 16); p.armL = [-60, -130, -16 + k * 6, -126]; p.armR = [60, -130, 16 - k * 6, -126]; p.happy = 1; } // esfrega as mãos
  }
  // "Imagina!": todos pulam de braços pra cima
  if (t > 21.8 && t < 22.6) { const u = (t - 21.8) / 0.8; dy = -Math.sin(u * Math.PI) * 60; p.happy = 1; if (name === 'pingo' || name === 'tata') { p.armL = [-80, -190, -92, -250]; p.armR = [80, -190, 92, -250]; } else { p.armL = p.armR = 80; p.tuft = 1; } }
  // música: dança no ritmo
  if (t > SONG0) {
    const ph = b * Math.PI, bar = Math.floor(b / 4);
    p.mouth = clamp(se * (name === 'tata' ? 0.95 : 1.1)); p.legs = [Math.max(0, Math.sin(ph)) * 0.7, Math.max(0, -Math.sin(ph)) * 0.7];
    dy = -Math.abs(Math.sin(ph)) * 18; lean = 5 * Math.sin(ph / 2); p.tilt = 7 * Math.sin(ph / 2 + 0.5); p.turn = 0.35 * Math.sin(ph / 4);
    if (name === 'pingo') { p.heart = 1; if (bar % 2 === 0) { const w = Math.sin(ph * 2) * 18; p.armL = [-80, -190, -92 + w, -250]; p.armR = [80, -190, 92 - w, -250]; } else { const c = Math.abs(Math.sin(ph)); p.armL = [-70, -120, -18 - 30 * c, -150]; p.armR = [70, -120, 18 + 30 * c, -150]; } }
    if (name === 'zuzu') { p.tuft = clamp(se * 1.3); const fl = 25 + 55 * Math.abs(Math.sin(ph)); p.armL = fl; p.armR = bar % 2 ? 90 - fl * 0.5 : fl; }
    if (name === 'tata') { const k = Math.sin(ph); p.armL = [-78, -150 - 20 * k, -84, -200 - 30 * k]; p.armR = [78, -150 + 20 * k, 84, -200 + 30 * k]; }
  }
  return { p, x: A.x, y: A.y, dy, lean, sq, rollBall, s: depth(A.y) };
}

// ---- portinhas, terra e brilhos ----
function porta(x0, x1, yb, ytop, open) { // portinha de madeira em arco que abre pela dobradiça
  const w = x1 - x0, k = 1 - open * 0.88;
  return `<g transform="translate(${x0} 0) scale(${f(k)} 1) translate(${-x0} 0)"><path d="M${x0} ${yb} L${x0} ${ytop + 40} Q${x0 + w / 2} ${ytop - 50} ${x1} ${ytop + 40} L${x1} ${yb}Z" fill="${G('#b07a46')}" stroke="${OL}" stroke-width="4"/>` +
    `<path d="M${x0 + w * 0.33} ${ytop + 10} L${x0 + w * 0.33} ${yb} M${x0 + w * 0.66} ${ytop + 10} L${x0 + w * 0.66} ${yb}" stroke="#7a5230" stroke-width="3"/><circle cx="${x1 - 16}" cy="${(yb + ytop) / 2 + 20}" r="7" fill="#e8c45a" stroke="${OL}" stroke-width="3"/></g>`;
}
function dirt(t) { // terra voando quando o Tatá brota
  let s = ''; const u = t - 7.3; if (u < 0 || u > 1.2) return s;
  for (let k = 0; k < 14; k++) { const a = -Math.PI * (0.15 + 0.7 * (k / 13)), v = 260 + (k % 3) * 80; s += `<circle cx="${f(1180 + Math.cos(a) * v * u)}" cy="${f(890 + Math.sin(a) * v * u + 500 * u * u)}" r="${7 + (k % 3) * 3}" fill="#8a6440" stroke="${OL}" stroke-width="2"/>`; }
  return s;
}
function sparkles(t) { // brilhos mágicos do "Imagina!"
  const u = t - 21.8; if (u < 0 || u > 2.2) return '';
  let s = ''; for (let k = 0; k < 26; k++) { const a = k * 2.4, r = 60 + u * (300 + (k % 5) * 90); s += `<path transform="translate(${f(940 + Math.cos(a) * r)} ${f(760 + Math.sin(a) * r * 0.7)}) rotate(${f(u * 200 + k * 20)}) scale(${f((1 - u / 2.2) * (0.8 + (k % 3) * 0.3))})" d="M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4Z" fill="${['#fff3c0', '#ffd0e0', '#c8f0ff'][k % 3]}" stroke="#b7791c" stroke-width="2"/>`; }
  return s;
}

function drawChar(name, t) {
  const P = pose(name, t); if (P.hidden) return '';
  const { p, x, y, dy, lean, sq, s } = P;
  if (P.rollBall !== null && P.rollBall !== undefined) {
    const A = at(name, t);
    return shadow(A.x, 70 * s, A.y) + `<g transform="translate(${f(A.x)} ${f(A.y - Math.abs(Math.sin(P.rollBall * 9)) * 20)}) scale(${f(s)})">${tata({ t, ball: true, ballR: 80, roll: P.rollBall * 720 })}</g>`;
  }
  const fn = name === 'pingo' ? pingo : name === 'zuzu' ? zuzu : tata;
  let g = `<g transform="translate(${f(x)} ${f(y + dy * s)}) scale(${f(s)}) rotate(${f(lean)}) scale(${f(1 / Math.sqrt(sq))} ${f(sq)})">${fn(p)}</g>`;
  if (name === 'tata' && t < 8.0) g = `<g clip-path="url(#cpBuraco)">${g}</g>`;
  return shadow(x, (name === 'tata' ? 95 : 85) * s, y) + g;
}
const shadow = (x, w, y) => `<ellipse cx="${f(x)}" cy="${f(y + 2)}" rx="${f(w)}" ry="${f(w * 0.16)}" fill="#3a3a18" opacity="0.33" filter="url(#sombraChao)" class="sh"/>`;

// ---- câmera: [início, cx, cy, zoom inicial, zoom final] ----
const SHOTS = [[0, 960, 560, 1.0, 1.0], [1.0, 360, 760, 2.1, 2.2], [3.9, 1600, 760, 2.0, 2.1], [7.0, 1180, 790, 2.0, 2.15], [8.4, 960, 700, 1.25, 1.3],
  [11.4, 900, 850, 1.85, 1.9], [14.3, 1150, 800, 2.6, 2.7], [16.3, 960, 820, 2.6, 2.7], [18.1, 760, 790, 2.5, 2.6], [21.7, 900, 820, 1.6, 1.7], [22.6, 900, 760, 1.35, 1.45], [30, 900, 800, 1.9, 2.0], [36, 920, 740, 1.25, 1.15]];
function cam(t) {
  let i = 0; while (i + 1 < SHOTS.length && SHOTS[i + 1][0] <= t) i++;
  const c = SHOTS[i], t1 = i + 1 < SHOTS.length ? SHOTS[i + 1][0] : D.dur, u = sm((t - c[0]) / Math.max(0.1, t1 - c[0]));
  let shake = 0; if (t > 7.0 && t < 7.6) shake = Math.sin(t * 90) * 6; // chão tremendo
  const z = lerp(c[3], c[4], u), hw = 960 / z, hh = 540 / z; // não deixa a câmera sair do cenário
  return [clamp(c[1] + (u - 0.5) * 24 + shake, hw, 1920 - hw), clamp(c[2], hh, 1080 - hh), z];
}

function frame(t) {
  const tc = Math.floor(t * 12) / 12; // personagens "em dois", jeito dos desenhos clássicos
  const [cx, cy, z] = cam(t);
  document.getElementById('mundo').setAttribute('transform', `translate(960 540) scale(${f(z * 1000) / 1000}) translate(${f(-cx)} ${f(-cy)})`);
  const order = ['pingo', 'zuzu', 'tata'].map(n => [n, (at(n, tc).y)]).sort((a, b) => a[1] - b[1]).map(a => a[0]);
  let s = '';
  s += porta(195, 345, 860, 700, sm((tc - 0.9) / 0.4)); // porta da toca do Pingo
  s += porta(1610, 1710, 800, 680, sm((tc - 3.9) / 0.4)); // porta da casinha da Zuzu
  s += `<g filter="url(#tinta)">`;
  for (const n of order) s += drawChar(n, tc);
  s += `</g>` + dirt(tc) + sparkles(t);
  document.getElementById('atores').innerHTML = s;
  document.getElementById('gdefs').innerHTML = gradDefs();
  const tw = sm((t - (D.dur - 3.2)) / 0.8);
  document.getElementById('titulo').setAttribute('opacity', tw);
}
window.frame = frame;
