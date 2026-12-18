// Amostra de 20 s: "A Turma do Quintal" — a estrelinha Lumi cai no quintal e a turma canta e dança.
// frame(t) desenha o quadro do instante t (s). DATA vem da análise da música (batida e energia da voz).
const D = Object.assign({ dur: 20, bpm: 120, beat0: 0, vox: [], voxStart: 4.0, chorus: 10 }, window.DATA || {});
const sm = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const V = (t) => { const i = Math.floor(t * 100), v = D.vox; if (!v.length || i >= v.length) return 0; let s = 0, n = 0; for (let k = Math.max(0, i - 3); k <= Math.min(v.length - 1, i + 3); k++) { s += v[k]; n++; } return s / n; };
const beat = (t) => (t - D.beat0) * D.bpm / 60;
const blinkAt = (t, seed) => ((t * 0.29 + seed * 0.37) % 1) < 0.035;

// posições no quintal (pés no chão)
const POS = { pingo: [640, 905], zuzu: [1000, 905], tata: [1360, 905] };
const LAND = [820, 905];
const T_FALL0 = 0.5, T_FALL1 = 2.1, T_ROLL0 = 0.9, T_ROLL1 = 2.7, T_POP = 2.9;

function lumiState(t) {
  if (t < T_FALL0) return null;
  if (t < T_FALL1) { // risca o céu numa curva e cai
    const u = (t - T_FALL0) / (T_FALL1 - T_FALL0), e = u * u;
    return { x: lerp(1650, LAND[0], e), y: lerp(-80, LAND[1] - 60, e) - Math.sin(u * Math.PI) * 80, rot: u * 720, glow: 0.8, trail: u, s: 0.75 };
  }
  const lt = t - T_FALL1, bounce = Math.abs(Math.sin(lt * 9)) * Math.exp(-lt * 4) * 50;
  const up = sm((t - D.chorus + 0.5) / 2.0); // no refrão ela sobe e brilha forte
  const b = beat(t);
  return { x: LAND[0] + up * 140, y: LAND[1] - 60 - bounce - up * (330 + 12 * Math.sin(b * Math.PI / 2)), rot: Math.sin(t * 2) * 8, glow: 0.9 + up * 0.8 + 0.15 * Math.abs(Math.sin(b * Math.PI)), s: 0.75 + up * 0.25, blink: blinkAt(t, 4), mouth: t > D.voxStart ? V(t) * 0.8 : 0.2 };
}

function dancePose(name, t) {
  const b = beat(t), on = t > D.voxStart, v = on ? V(t) : 0, bar = Math.floor(b / 4), ph = b * Math.PI;
  const look0 = t < T_FALL1 ? [lerp(0.8, -0.2, sm((t - T_FALL0) / 1.6)), lerp(-1, 0.6, sm((t - T_FALL0) / 1.6))] : [0, 0];
  const p = { t, blink: blinkAt(t, name.length), look: look0, mouth: 0, legs: [0, 0], tilt: 0 };
  let dy = 0, lean = 0;
  if (!on) { // antes da música: surpresa olhando a estrela
    p.mouth = t > T_FALL0 + 0.4 ? 0.45 : 0.1; p.tilt = -6;
    if (t > T_FALL1 + 0.2) { p.look = [name === 'pingo' ? 0.6 : name === 'zuzu' ? -0.6 : -0.9, 0.3]; p.mouth = 0.3; p.happy = 0.8; }
    dy = -Math.abs(Math.sin((t - T_FALL1) * 6)) * 14 * (t > T_FALL1 && t < T_FALL1 + 0.6 ? 1 : 0); // pulinho de susto
  } else {
    p.mouth = clamp(v * (name === 'tata' ? 0.95 : 1.1));
    p.happy = v < 0.15 && (b % 8) > 6 ? 0.9 : 0;
    p.legs = [Math.max(0, Math.sin(ph)) * 0.7, Math.max(0, -Math.sin(ph)) * 0.7];
    dy = -Math.abs(Math.sin(ph)) * 16; lean = 5 * Math.sin(ph / 2);
    p.tilt = 7 * Math.sin(ph / 2 + 0.5);
  }
  if (name === 'pingo') {
    p.heart = sm((t - D.chorus) / 0.6);
    if (on) {
      if (bar % 2 === 0) { const w = Math.sin(ph * 2) * 18; p.armL = [-80, -190, -92 + w, -250]; p.armR = [80, -190, 92 - w, -250]; }
      else { const c = Math.abs(Math.sin(ph)); p.armL = [-70, -120, -18 - 30 * c, -150]; p.armR = [70, -120, 18 + 30 * c, -150]; }
    } else p.armL = [-72, -160, -60, -200];
  } else if (name === 'zuzu') {
    p.tuft = on ? clamp(v * 1.3) : (t > T_FALL0 ? 1 : 0);
    const fl = on ? 25 + 55 * Math.abs(Math.sin(ph)) : 10; p.armL = fl; p.armR = on && bar % 2 ? 90 - fl * 0.5 : fl;
  } else if (name === 'tata') {
    if (on) { const k = Math.sin(ph); p.armL = [-78, -150 - 20 * k, -84, -200 - 30 * k]; p.armR = [78, -150 + 20 * k, 84, -200 + 30 * k]; }
  }
  return { p, dy, lean };
}

function drawChar(name, t) {
  const [x, y] = POS[name];
  if (name === 'tata' && t < T_POP) { // vem rolando como bolinha
    const u = sm((t - T_ROLL0) / (T_ROLL1 - T_ROLL0)), bx = lerp(2150, x, u);
    const hop = t > T_ROLL1 ? Math.abs(Math.sin((t - T_ROLL1) * 12)) * 30 : 0;
    return `<g transform="translate(${f(bx)} ${f(y - hop)})">${tata({ t, ball: true, ballR: 80, roll: -(2150 - bx) / 80 * 57.3 })}</g>`;
  }
  const { p, dy, lean } = dancePose(name, t);
  let sq = 1;
  if (name === 'tata' && t < T_POP + 0.35) sq = 1 + 0.25 * Math.sin((t - T_POP) / 0.35 * Math.PI) * Math.exp(-(t - T_POP) * 4); // estica ao desenrolar
  const fn = name === 'pingo' ? pingo : name === 'zuzu' ? zuzu : tata;
  return `<g transform="translate(${f(x)} ${f(y + dy)}) rotate(${f(lean)}) scale(${f(1 / Math.sqrt(sq))} ${f(sq)})">${fn(p)}</g>`;
}

function shadow(x, w) { return `<ellipse cx="${f(x)}" cy="908" rx="${w}" ry="15" fill="#3a3a18" opacity="0.33" filter="url(#sombraChao)"/>`; }

// câmera: plano geral, depois closes de cada um a cada 2 compassos, e geral no final com o título
function cam(t) {
  if (t < D.voxStart + 0.01) return [lerp(960, 900, sm(t / D.voxStart)), lerp(560, 620, sm(t / D.voxStart)), lerp(1.0, 1.12, sm(t / D.voxStart))];
  const b = beat(t) - beat(D.voxStart), k = Math.floor(b / 8), u = (b % 8) / 8;
  const list = [[640, 700, 1.85], [1000, 700, 1.85], [1360, 700, 1.85], [1000, 620, 1.25], [820, 640, 1.5]];
  if (t > D.dur - 3.5) { const w = sm((t - (D.dur - 3.5)) / 1.5); return [lerp(1000, 960, w), lerp(620, 540, w), lerp(1.25, 1.0, w)]; }
  const c = list[k % list.length];
  return [c[0] + (u - 0.5) * 40, c[1] - u * 10, c[2] * (1 + u * 0.04)];
}

function frame(t) {
  const tc = Math.floor(t * 12) / 12; // personagens animados "em dois", como nos desenhos clássicos
  const [cx, cy, z] = cam(t);
  document.getElementById('mundo').setAttribute('transform', `translate(960 540) scale(${f(z * 1000) / 1000}) translate(${f(-cx)} ${f(-cy)})`);
  let s = shadow(POS.pingo[0], 95) + shadow(POS.zuzu[0], 95) + (tc >= T_POP || tc > T_ROLL0 ? shadow(tc < T_POP ? lerp(2150, POS.tata[0], sm((tc - T_ROLL0) / (T_ROLL1 - T_ROLL0))) : POS.tata[0], 100) : '');
  s += `<g filter="url(#tinta)">` + drawChar('pingo', tc) + drawChar('zuzu', tc) + drawChar('tata', tc);
  const L = lumiState(tc);
  if (L) {
    if (L.trail !== undefined && L.trail < 1) { // rastro de brilho
      for (let k = 1; k <= 6; k++) { const u2 = Math.max(0, L.trail - k * 0.04), e = u2 * u2; s += `<circle cx="${f(lerp(1650, LAND[0], e))}" cy="${f(lerp(-80, LAND[1] - 60, e) - Math.sin(u2 * Math.PI) * 80)}" r="${f(18 - k * 2)}" fill="#fff3c0" opacity="${f((0.7 - k * 0.1) * 100) / 100}"/>`; }
    }
    s += `<g transform="translate(${f(L.x)} ${f(L.y)}) scale(${f(L.s * 100) / 100})">${lumi(L)}</g>`;
  }
  s += `</g>`;
  // brilhinhos no pouso
  const lt = tc - T_FALL1;
  if (lt > 0 && lt < 0.8) for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, r = 40 + lt * 220; s += `<path transform="translate(${f(LAND[0] + Math.cos(a) * r)} ${f(LAND[1] - 60 + Math.sin(a) * r * 0.6)}) scale(${f(1 - lt)})" d="M0 -14 L4 -4 L14 0 L4 4 L0 14 L-4 4 L-14 0 L-4 -4Z" fill="#fff3c0" stroke="#b7791c" stroke-width="2"/>`; }
  document.getElementById('atores').innerHTML = s;
  // título no final
  const tw = sm((t - (D.dur - 3.0)) / 0.8);
  document.getElementById('titulo').setAttribute('opacity', tw);
  document.getElementById('titulo').setAttribute('transform', `translate(960 ${f(200 - (1 - tw) * 30)})`);
}
window.frame = frame;
