// A Turma do Quintal — personagens 2D originais desenhados em SVG (contorno limpo, sombra chapada, olhos grandes).
// Cada função recebe uma pose e devolve o SVG do personagem, com os pés na origem (0,0).
const OL = '#1f1712';
const f = (n) => (Math.round(n * 10) / 10);
const lerp = (a, b, k) => a + (b - a) * k;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));

// membro em curva: contorno escuro por baixo e cor por cima
function limb(a, c, b, w, col) {
  const d = `M${f(a[0])} ${f(a[1])} Q${f(c[0])} ${f(c[1])} ${f(b[0])} ${f(b[1])}`;
  return `<path d="${d}" fill="none" stroke="${OL}" stroke-width="${w + 10}" stroke-linecap="round"/>` +
         `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`;
}
// olho grande estilo clássico: esclera, íris com degradê, pupila, dois brilhos, pálpebra grossa
function eye(cx, cy, rx, ry, look, blink, iris, lashes = 0, side = 1, mood = 0) {
  // estilo clássico (anos 60–70): olho de bolinha preta, brilhinho pequeno; fechado/feliz vira arquinho
  if (blink || mood > 0.75) return `<path d="M${cx - rx * 0.45} ${cy + 3} Q${cx} ${cy - ry * 0.45} ${cx + rx * 0.45} ${cy + 3}" fill="none" stroke="${OL}" stroke-width="4.5" stroke-linecap="round"/>`;
  const ix = cx + look[0] * rx * 0.3, iy = cy + look[1] * ry * 0.25;
  let s = `<ellipse cx="${f(ix)}" cy="${f(iy)}" rx="${f(rx * 0.34)}" ry="${f(ry * 0.44)}" fill="${OL}"/>`;
  s += `<ellipse cx="${f(ix - rx * 0.1)}" cy="${f(iy - ry * 0.2)}" rx="${f(rx * 0.1)}" ry="${f(ry * 0.12)}" fill="#fffaf0"/>`;
  for (let k = 0; k < lashes; k++) s += `<path d="M${f(ix + side * rx * 0.3)} ${f(iy - ry * 0.3 - k * 6)} l${side * 9} ${-5 - k * 2}" stroke="${OL}" stroke-width="3.5" stroke-linecap="round"/>`;
  return s;
}
const blush = (x, y, rx = 16, ry = 9) => `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="#e0866e" opacity="0.28" filter="url(#blush)"/>`;

// ---------------- volume (2.5D): degradê de luz e sombra em cada cor grande ----------------
const GR = {};
function shade(hex, k) { const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map(v => k > 0 ? v + (255 - v) * k : v * (1 + k) + 30 * -k * 0.3); return '#' + c.map(v => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0')).join(''); }
function G(c) { const id = 'g' + c.slice(1); if (!GR[id]) GR[id] = `<radialGradient id="${id}" cx="0.36" cy="0.28" r="0.85"><stop offset="0" stop-color="${shade(c, 0.42)}"/><stop offset="0.42" stop-color="${c}"/><stop offset="1" stop-color="${shade(c, -0.42)}"/></radialGradient>`; return `url(#${id})`; }
function gradDefs() { return Object.values(GR).join(''); }

// ---------------- PINGO: ratinho azul-acinzentado, jardineira laranja, dentinho pra fora, rabo que vira coração ----------------
function pingo(p) {
  const FUR = '#b3a79b', FURD = '#a39585', MUZ = '#e9e0d2', PINK = '#e4a59b', OV = '#5b84a8', OVD = '#4d7396';
  const m = clamp(p.mouth || 0), look = p.look || [0, 0], tilt = p.tilt || 0, heart = clamp(p.heart || 0);
  const lf = p.legs || [0, 0];
  let s = '';
  // rabo (fica atrás do corpo) com coração na ponta quando está feliz
  const tw = Math.sin(p.t * 3) * 12;
  const tip = [150 + tw * 0.4, -205 + tw];
  s += `<path d="M35 -75 C 120 -60, 150 -110, 130 -150 C ${115} ${-180}, ${tip[0] - 20} ${tip[1] + 20}, ${f(tip[0])} ${f(tip[1])}" fill="none" stroke="${OL}" stroke-width="16" stroke-linecap="round"/>`;
  s += `<path d="M35 -75 C 120 -60, 150 -110, 130 -150 C ${115} ${-180}, ${tip[0] - 20} ${tip[1] + 20}, ${f(tip[0])} ${f(tip[1])}" fill="none" stroke="${PINK}" stroke-width="7" stroke-linecap="round"/>`;
  if (heart > 0.01) {
    const k = heart * (1 + 0.12 * Math.sin(p.t * 10));
    s += `<g transform="translate(${f(tip[0])} ${f(tip[1] - 10)}) scale(${f(k * 1.3)})"><path d="M0 12 C -22 -4, -18 -24, -6 -22 C -2 -21, 0 -17, 0 -14 C 0 -17, 2 -21, 6 -22 C 18 -24, 22 -4, 0 12Z" fill="#ff5d7a" stroke="${OL}" stroke-width="3.5" stroke-linejoin="round"/></g>`;
  }
  // pernas e tênis azuis
  for (const [sx, lift] of [[-1, lf[0]], [1, lf[1]]]) {
    s += limb([sx * 22, -62], [sx * 24, -35 - lift * 10], [sx * 26, -14 - lift * 26], 16, FUR);
    s += `<g transform="translate(${sx * 32} ${f(-10 - lift * 26)})"><ellipse rx="32" ry="17" fill="#8a5634" stroke="${OL}" stroke-width="4"/><path d="M-28 6 Q0 14 28 6" stroke="#fff" stroke-width="4" fill="none"/></g>`;
  }
  // corpo + jardineira
  s += `<path d="M-55 -70 C -62 -130, -40 -178, 0 -180 C 40 -178, 62 -130, 55 -70 C 40 -48, -40 -48, -55 -70Z" fill="${G(FUR)}" stroke="${OL}" stroke-width="4"/>`;
  s += `<path d="M-56 -78 C -58 -100, -52 -118, -46 -124 L46 -124 C 52 -118, 58 -100, 56 -78 C 42 -50, -42 -50, -56 -78Z" fill="${G(OV)}" stroke="${OL}" stroke-width="4"/>`;
  s += `<path d="M28 -124 C 42 -110, 50 -90, 52 -74 C 40 -56, 24 -52, 12 -51 C 30 -70, 34 -100, 28 -124Z" fill="${OVD}"/>`;
  s += `<rect x="-30" y="-162" width="60" height="42" rx="6" fill="${G(OV)}" stroke="${OL}" stroke-width="4"/>`;
  s += `<path d="M-26 -160 L-40 -172 M26 -160 L40 -172" stroke="${OL}" stroke-width="10" stroke-linecap="round"/><path d="M-26 -160 L-40 -172 M26 -160 L40 -172" stroke="${OV}" stroke-width="4" stroke-linecap="round"/>`;
  s += `<path d="M0 -151 l4 8 l9 1 l-7 6 l2 9 l-8 -5 l-8 5 l2 -9 l-7 -6 l9 -1z" fill="#f1dc9a" stroke="${OL}" stroke-width="2.5" stroke-linejoin="round"/>`;
  s += `<path d="M-40 -95 l14 0 M-40 -88 l14 0" stroke="${OVD}" stroke-width="3"/>`; // bolso
  // braços
  for (const [sx, a] of [[-1, p.armL], [1, p.armR]]) {
    const sh = [sx * 46, -150], el = a ? [a[0], a[1]] : [sx * 70, -110], hd = a ? [a[2], a[3]] : [sx * 66, -70];
    s += limb(sh, el, hd, 14, FUR);
    s += `<circle cx="${f(hd[0])}" cy="${f(hd[1])}" r="15" fill="${PINK}" stroke="${OL}" stroke-width="4"/>`;
  }
  s += `<ellipse cx="0" cy="-176" rx="52" ry="13" fill="#2a1a10" opacity="0.22" filter="url(#blush)"/>`;
  // cabeça
  s += `<g transform="rotate(${f(tilt)} 0 -190)">`;
  for (const sx of [-1, 1]) {
    const wig = Math.sin(p.t * 6 + sx) * 3;
    s += `<g transform="rotate(${f(sx * 22 + wig)} ${sx * 76} -300)"><ellipse cx="${sx * 76}" cy="-300" rx="50" ry="60" fill="${G(FUR)}" stroke="${OL}" stroke-width="4"/><ellipse cx="${sx * 76}" cy="-296" rx="32" ry="42" fill="${PINK}"/></g>`;
  }
  s += `<path d="M-6 -322 C -14 -350, 6 -356, 2 -340 M4 -322 C 6 -352, 30 -348, 18 -334" fill="none" stroke="${OL}" stroke-width="4" stroke-linecap="round"/>`;
  s += `<ellipse cx="0" cy="-248" rx="92" ry="80" fill="${G(FUR)}" stroke="${OL}" stroke-width="4"/>`;
  s += `<path d="M62 -290 C 85 -260, 88 -225, 70 -195 C 55 -178, 40 -172, 24 -170 C 70 -200, 78 -250, 62 -290Z" fill="${FURD}"/>`;
  s += `<g transform="translate(${f((p.turn || 0) * 26)} 0)">`;
  s += `<ellipse cx="0" cy="-212" rx="56" ry="38" fill="${MUZ}"/>`;
  s += eye(-33, -268, 22, 28, look, p.blink, 'irisAz', 0, -1, p.happy || 0) + eye(33, -268, 22, 28, look, p.blink, 'irisAz', 0, 1, p.happy || 0);
  s += `<path d="M-52 -308 Q-34 -318 -16 -310 M16 -310 Q34 -318 52 -308" fill="none" stroke="${OL}" stroke-width="5.5" stroke-linecap="round"/>`;
  s += blush(-58, -222) + blush(58, -222);
  // bigodes
  s += `<path d="M-38 -224 l-42 -6 M-38 -216 l-42 4 M38 -224 l42 -6 M38 -216 l42 4" stroke="${OL}" stroke-width="3" stroke-linecap="round" opacity="0.8"/>`;
  // boca (abre com a voz) + dentinho pra fora (marca do Pingo)
  const mo = 4 + m * 26;
  s += `<path d="M-24 -206 Q0 -200 24 -206 Q${f(18)} ${f(-206 + mo)} 0 ${f(-204 + mo)} Q${f(-18)} ${f(-206 + mo)} -24 -206Z" fill="#7a2a33" stroke="${OL}" stroke-width="4.5" stroke-linejoin="round"/>`;
  if (m > 0.25) s += `<ellipse cx="0" cy="${f(-206 + mo * 0.8)}" rx="11" ry="${f(mo * 0.22)}" fill="#ef7f8f"/>`;
  s += `<rect x="-8" y="-207" width="16" height="15" rx="3" fill="#fff" stroke="${OL}" stroke-width="3.5"/>`;
  s += `<ellipse cx="0" cy="-240" rx="15" ry="11" fill="#c9787e" stroke="${OL}" stroke-width="4"/>`;
  s += `</g>`;
  if (p.pirata) { // chapéu de capitão pirata (tricórnio com estrela)
    const k = p.pirata;
    s += `<g transform="translate(0 -322) scale(${f(k)})"><path d="M-96 10 C -70 -20, -40 -70, 0 -72 C 40 -70, 70 -20, 96 10 C 60 -6, 30 -2, 0 8 C -30 -2, -60 -6, -96 10Z" fill="${G('#3c3340')}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>` +
      `<path d="M-90 6 C -60 -8, -30 -4, 0 4 C 30 -4, 60 -8, 90 6" fill="none" stroke="#e2bf5a" stroke-width="5"/>` +
      `<path d="M0 -50 l6 12 l13 2 l-10 9 l3 13 l-12 -7 l-12 7 l3 -13 l-10 -9 l13 -2z" fill="#f1dc9a" stroke="${OL}" stroke-width="2.5" stroke-linejoin="round"/></g>`;
  }
  s += `</g>`;
  return s;
}

// ---------------- ZUZU: patinha amarela, galochas cor-de-rosa que chiam, topete de penas que pula quando canta ----------------
function zuzu(p) {
  const Y = '#eec35a', YD = '#e2b24a', BEAK = '#e58a3e', BOOT = '#d8767f', BOOTD = '#c4646d';
  const m = clamp(p.mouth || 0), look = p.look || [0, 0], tilt = p.tilt || 0, lf = p.legs || [0, 0];
  let s = '';
  // galochas
  for (const [sx, lift] of [[-1, lf[0]], [1, lf[1]]]) {
    const y = -lift * 24;
    s += `<g transform="translate(${sx * 30} ${f(y)})"><path d="M-20 -58 L20 -58 L22 -14 C 40 -14, 44 0, 36 4 L-22 4 C -26 -10, -22 -30, -20 -58Z" fill="${BOOT}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/><path d="M10 -56 L14 -12 C 26 -12, 34 -6, 36 2 L20 4Z" fill="${BOOTD}"/><path d="M-22 -50 L22 -50" stroke="#fff" stroke-width="4" opacity="0.8"/></g>`;
  }
  // corpo
  s += `<ellipse cx="0" cy="-110" rx="74" ry="70" fill="${G(Y)}" stroke="${OL}" stroke-width="4"/>`;
  s += `<path d="M40 -168 C 70 -150, 82 -110, 66 -74 C 55 -55, 35 -44, 15 -41 C 60 -70, 66 -130, 40 -168Z" fill="${YD}"/>`;
  s += `<ellipse cx="-6" cy="-98" rx="40" ry="42" fill="#f6dc95"/>`;
  // asas como braços
  for (const [sx, a] of [[-1, p.armL], [1, p.armR]]) {
    const ang = -sx * (a == null ? -10 : a); // a = quanto a asa sobe (graus)
    s += `<g transform="rotate(${f(ang)} ${sx * 62} -130)"><path d="M${sx * 58} -140 C ${sx * 100} -140, ${sx * 118} -110, ${sx * 112} -84 C ${sx * 104} -90, ${sx * 98} -86, ${sx * 92} -80 C ${sx * 86} -88, ${sx * 78} -86, ${sx * 72} -82 C ${sx * 70} -100, ${sx * 64} -120, ${sx * 58} -140Z" fill="${G(Y)}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/></g>`;
  }
  s += `<ellipse cx="0" cy="-150" rx="56" ry="14" fill="#2a1a10" opacity="0.2" filter="url(#blush)"/>`;
  // cabeça
  s += `<g transform="rotate(${f(tilt)} 0 -170)">`;
  const sp = p.tuft || 0;
  for (const [k, a] of [[-1, -25], [0, 0], [1, 25]]) {
    s += `<g transform="rotate(${f(a + sp * k * 10 + Math.sin(p.t * 8 + k) * sp * 6)} ${k * 8} -282)"><path d="M${k * 8} -282 C ${k * 8 - 14} ${-312 - sp * 14}, ${k * 8 + 4} ${-330 - sp * 20}, ${k * 8 + 6} ${-334 - sp * 20} C ${k * 8 + 16} ${-318 - sp * 10}, ${k * 8 + 12} -296, ${k * 8} -282Z" fill="${G(Y)}" stroke="${OL}" stroke-width="4.5" stroke-linejoin="round"/></g>`;
  }
  s += `<circle cx="0" cy="-212" r="76" fill="${G(Y)}" stroke="${OL}" stroke-width="4"/>`;
  s += `<path d="M50 -268 C 78 -240, 82 -196, 62 -165 C 48 -148, 30 -140, 10 -137 C 60 -170, 70 -230, 50 -268Z" fill="${YD}"/>`;
  // flor no cabelo
  s += `<g transform="translate(-52 -262)">` + [0, 72, 144, 216, 288].map(a => `<circle cx="${f(14 * Math.cos(a * Math.PI / 180))}" cy="${f(14 * Math.sin(a * Math.PI / 180))}" r="11" fill="#e7909e" stroke="${OL}" stroke-width="3.5"/>`).join('') + `<circle r="8" fill="#f4dc7a" stroke="${OL}" stroke-width="3"/></g>`;
  s += `<g transform="translate(${f((p.turn || 0) * 28)} 0)">`;
  s += eye(-28, -226, 23, 29, look, p.blink, 'irisRx', 2, -1, p.happy || 0) + eye(30, -226, 23, 29, look, p.blink, 'irisRx', 2, 1, p.happy || 0);
  s += blush(-52, -186) + blush(54, -186);
  // bico: a parte de baixo abre com a voz
  const mo = m * 24;
  s += `<path d="M-30 ${f(-180 + mo * 0.2)} C -20 ${f(-166 + mo)}, 20 ${f(-166 + mo)}, 30 ${f(-180 + mo * 0.2)} Z" fill="#e2702a" stroke="${OL}" stroke-width="4.5" stroke-linejoin="round"/>`;
  if (m > 0.2) s += `<path d="M-22 -182 C -10 ${f(-174 + mo * 0.7)}, 10 ${f(-174 + mo * 0.7)}, 22 -182Z" fill="#8a2a30"/>`;
  s += `<path d="M-36 -186 C -22 -204, 22 -204, 36 -186 C 20 -176, -20 -176, -36 -186Z" fill="${BEAK}" stroke="${OL}" stroke-width="4.5" stroke-linejoin="round"/>`;
  s += `</g>`;
  s += `<path d="M-8 -196 l4 0 M6 -196 l4 0" stroke="${OL}" stroke-width="3" stroke-linecap="round"/>`;
  if (p.pirata) { // lenço de pirata vermelho de bolinhas
    const k = p.pirata;
    s += `<g transform="translate(0 -262) scale(${f(k)})"><path d="M-70 18 C -66 -30, -30 -54, 0 -54 C 30 -54, 66 -30, 70 18 C 40 4, -40 4, -70 18Z" fill="${G('#c8473a')}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>` +
      `<path d="M62 8 L96 -4 L92 26 Z M62 8 L100 22 L80 44Z" fill="#c8473a" stroke="${OL}" stroke-width="3.5" stroke-linejoin="round"/>` +
      `<circle cx="-30" cy="-20" r="6" fill="#f3e6cf"/><circle cx="6" cy="-36" r="6" fill="#f3e6cf"/><circle cx="34" cy="-14" r="6" fill="#f3e6cf"/><circle cx="-6" cy="-6" r="5" fill="#f3e6cf"/></g>`;
  }
  s += `</g>`;
  return s;
}

// ---------------- TATÁ: tatuzinho de bandana vermelha que vira bolinha e sai rolando ----------------
function tata(p) {
  const SH = '#8f9f8a', SHD = '#76866f', SKIN = '#e6cba0', SKD = '#d6b98c';
  const m = clamp(p.mouth || 0), look = p.look || [0, 0], tilt = p.tilt || 0, lf = p.legs || [0, 0];
  if (p.ball) { // modo bolinha: casco redondo com faixas girando
    const r = p.ballR || 92;
    let s = `<g transform="translate(0 ${-r}) rotate(${f(p.roll || 0)})"><circle r="${r}" fill="${G(SH)}" stroke="${OL}" stroke-width="4"/>`;
    for (const k of [-0.55, -0.18, 0.18, 0.55]) s += `<path d="M${f(k * r)} ${f(-Math.sqrt(1 - k * k) * r)} Q${f(k * r * 1.25)} 0 ${f(k * r)} ${f(Math.sqrt(1 - k * k) * r)}" fill="none" stroke="${SHD}" stroke-width="6"/>`;
    s += `<path d="M${-r * 0.5} ${-r * 0.55} Q0 ${-r * 0.85} ${r * 0.5} ${-r * 0.55}" fill="none" stroke="#b5c2ae" stroke-width="7" stroke-linecap="round" opacity="0.8"/></g>`;
    return s;
  }
  let s = '';
  // pezinhos
  for (const [sx, lift] of [[-1, lf[0]], [1, lf[1]]]) s += `<ellipse cx="${sx * 34}" cy="${f(-12 - lift * 24)}" rx="28" ry="15" fill="${SKD}" stroke="${OL}" stroke-width="4"/>`;
  // casco largo (como uma mochila arredondada) com faixas, barriga clara na frente
  s += `<path d="M-96 -44 C -110 -140, -64 -204, 0 -204 C 64 -204, 110 -140, 96 -44 C 60 -26, -60 -26, -96 -44Z" fill="${G(SH)}" stroke="${OL}" stroke-width="4"/>`;
  for (const k of [-1, 1]) for (const [x0, x1] of [[50, 92], [70, 104], [86, 108]]) s += `<path d="M${k * x0} -196 Q${k * x1} -120 ${k * (x0 + 14)} -40" fill="none" stroke="${SHD}" stroke-width="4.5"/>`;
  for (const k of [-1, 1]) for (const y of [-170, -140, -110, -80]) s += `<path d="M${k * 56} ${y} l${k * 10} -2" stroke="${OL}" stroke-width="2.5" opacity="0.6"/>`;
  s += `<ellipse cx="0" cy="-96" rx="50" ry="62" fill="${G(SKIN)}" stroke="${OL}" stroke-width="4"/>`;
  // braços curtos
  for (const [sx, a] of [[-1, p.armL], [1, p.armR]]) {
    const sh = [sx * 52, -130], el = a ? [a[0], a[1]] : [sx * 72, -100], hd = a ? [a[2], a[3]] : [sx * 70, -72];
    s += limb(sh, el, hd, 14, SKIN) + `<circle cx="${f(hd[0])}" cy="${f(hd[1])}" r="14" fill="${SKD}" stroke="${OL}" stroke-width="4"/>`;
  }
  // bandana vermelha
  s += `<path d="M-48 -146 Q0 -130 48 -146 L 30 -122 Q0 -104 -30 -122Z" fill="#5f86a8" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/><circle cx="-16" cy="-131" r="4" fill="#f3e6cf"/><circle cx="14" cy="-129" r="4" fill="#f3e6cf"/><circle cx="0" cy="-118" r="3.5" fill="#f3e6cf"/>`;
  // cabeça com capacete de casco e focinho comprido
  s += `<g transform="rotate(${f(tilt)} 0 -180)">`;
  for (const sx of [-1, 1]) s += `<g transform="rotate(${sx * 28} ${sx * 46} -282)"><path d="M${sx * 46 - 16} -272 C ${sx * 46 - 18} -310, ${sx * 46 - 4} -330, ${sx * 46} -332 C ${sx * 46 + 4} -330, ${sx * 46 + 18} -310, ${sx * 46 + 16} -272Z" fill="${G(SKIN)}" stroke="${OL}" stroke-width="4"/><path d="M${sx * 46 - 7} -278 C ${sx * 46 - 8} -302, ${sx * 46} -316, ${sx * 46} -316 C ${sx * 46} -316, ${sx * 46 + 8} -302, ${sx * 46 + 7} -278Z" fill="#e4a59b"/></g>`;
  s += `<ellipse cx="0" cy="-238" rx="66" ry="60" fill="${G(SKIN)}" stroke="${OL}" stroke-width="4"/>`;
  s += `<path d="M-60 -258 C -50 -300, 50 -300, 60 -258 C 30 -270, -30 -270, -60 -258Z" fill="${G(SH)}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>`;
  s += `<path d="M-30 -280 Q0 -290 30 -280" fill="none" stroke="${SHD}" stroke-width="4"/>`;
  s += `<path d="M44 -270 C 66 -245, 66 -210, 46 -186 C 36 -180, 26 -178, 16 -178 C 52 -200, 58 -240, 44 -270Z" fill="${SKD}"/>`;
  s += `<g transform="translate(${f((p.turn || 0) * 24)} 0)">`;
  s += eye(-27, -238, 19, 24, look, p.blink, 'iris', 0, -1, p.happy || 0) + eye(27, -238, 19, 24, look, p.blink, 'iris', 0, 1, p.happy || 0);
  s += blush(-48, -205, 13, 8) + blush(48, -205, 13, 8);
  // focinho + boca
  const mo = 3 + m * 18;
  s += `<path d="M-30 -196 Q-26 ${f(-186 + mo * 0.6)} -16 ${f(-184 + mo * 0.5)} M30 -196 Q26 ${f(-186 + mo * 0.6)} 16 ${f(-184 + mo * 0.5)}" fill="none" stroke="${OL}" stroke-width="3.5" stroke-linecap="round"/>`;
  if (m > 0.15) s += `<ellipse cx="0" cy="${f(-166 + m * 3)}" rx="${f(8 + m * 4)}" ry="${f(m * 8)}" fill="#7a2a33" stroke="${OL}" stroke-width="3"/>`;
  s += `<path d="M-24 -214 C -24 -196, -14 -184, -9 -180 C -4 -176, 4 -176, 9 -180 C 14 -184, 24 -196, 24 -214Z" fill="${G(SKIN)}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>`;
  s += `<path d="M-17 -200 Q0 -196 17 -200" fill="none" stroke="${SKD}" stroke-width="3"/>`;
  s += `<ellipse cx="0" cy="-180" rx="11" ry="7" fill="#3a2420" stroke="${OL}" stroke-width="3"/>`;
  s += `</g>`;
  if (p.pirata) { // tapa-olho e argolinha de ouro
    const k = p.pirata, tx = (p.turn || 0) * 24;
    s += `<g opacity="${f(Math.min(1, k))}"><path d="M-64 -262 L${f(52 + tx)} -222" stroke="${OL}" stroke-width="3.5"/><ellipse cx="${f(27 + tx)}" cy="-238" rx="20" ry="17" fill="#2a2226" stroke="${OL}" stroke-width="3"/>` +
      `<circle cx="66" cy="-262" r="9" fill="none" stroke="#e2bf5a" stroke-width="4"/></g>`;
  }
  s += `</g>`;
  return s;
}

// ---------------- LUMI: a estrelinha ----------------
function lumi(p) {
  const m = clamp(p.mouth || 0);
  let s = `<circle r="${f(120 * (p.glow || 1))}" fill="url(#brilho)"/>`;
  s += `<g transform="rotate(${f(p.rot || 0)})" stroke="#b7791c" stroke-width="4" stroke-linejoin="round">`;
  s += `<path d="M0 -62 C 8 -40, 14 -26, 22 -20 C 34 -18, 50 -18, 60 -14 C 52 -4, 40 6, 32 14 C 34 28, 40 46, 40 56 C 28 52, 12 42, 0 34 C -12 42, -28 52, -40 56 C -40 46, -34 28, -32 14 C -40 6, -52 -4, -60 -14 C -50 -18, -34 -18, -22 -20 C -14 -26, -8 -40, 0 -62Z" fill="${G('#f5d468')}"/>`;
  s += `<path d="M0 34 C 12 42, 28 52, 40 56 C 40 46, 34 28, 32 14 C 40 6, 52 -4, 60 -14 C 40 0, 20 26, 0 34Z" fill="#ecc254" stroke="none"/>`;
  s += `<path d="M-4 -44 C -2 -34, -10 -24, -22 -16" fill="none" stroke="#fff7c8" stroke-width="4"/>`;
  if (p.blink) s += `<path d="M-20 -2 Q-12 -8 -5 -2 M5 -2 Q12 -8 20 -2" fill="none" stroke="#5a3410" stroke-width="4"/>`;
  else s += `<ellipse cx="-12" cy="-4" rx="6" ry="8" fill="#3a1f0a" stroke="none"/><ellipse cx="12" cy="-4" rx="6" ry="8" fill="#3a1f0a" stroke="none"/><circle cx="-14" cy="-7" r="2.5" fill="#fff" stroke="none"/><circle cx="10" cy="-7" r="2.5" fill="#fff" stroke="none"/>`;
  s += `<path d="M-10 10 Q0 ${f(14 + m * 12)} 10 10" fill="#8a3a1e" stroke="#5a3410" stroke-width="3.5"/>`;
  s += `<ellipse cx="-24" cy="10" rx="8" ry="5" fill="#ff9a6a" stroke="none" opacity="0.7"/><ellipse cx="25" cy="10" rx="8" ry="5" fill="#ff9a6a" stroke="none" opacity="0.7"/></g>`;
  return s;
}

// ---------------- BOI DA CARA PRETA: grandão, branquinho com manchas caramelo, cara preta, sininho no pescoço ----------------
// pose extra: p.sad (0..1, sobrancelhas tristes), p.tear (lágrimas), p.tail (balanço do rabo)
function boi(p) {
  const BODY = '#f4ecdc', BD = '#dcd0b8', SPOT = '#c98a4b', FACE = '#2f2826', MUZ = '#ecb8a6', HORN = '#f3e3b6', HOOF = '#3a2a22';
  const m = clamp(p.mouth || 0), look = p.look || [0, 0], tilt = p.tilt || 0, lf = p.legs || [0, 0], sad = clamp(p.sad || 0), hap = p.happy || 0;
  let s = '';
  // rabo com pompom
  const tw = Math.sin(p.t * 3.2) * 18 * (1 + (p.tail || 0));
  s += limb([150, -250], [f(215 + tw * 0.3), -210], [f(200 + tw), -130], 9, BD) + `<ellipse cx="${f(200 + tw)}" cy="-120" rx="16" ry="22" fill="${SPOT}" stroke="${OL}" stroke-width="4"/>`;
  // patas de trás
  for (const [sx, lift] of [[-1, lf[1]], [1, lf[0]]]) {
    s += `<path d="M${sx * 112 - 34} -150 L${sx * 112 - 30} ${f(-28 - lift * 20)} L${sx * 112 + 30} ${f(-28 - lift * 20)} L${sx * 112 + 34} -150Z" fill="${G(BD)}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>`;
    s += `<rect x="${sx * 112 - 34}" y="${f(-34 - lift * 20)}" width="68" height="32" rx="10" fill="${HOOF}" stroke="${OL}" stroke-width="4"/>`;
  }
  // corpão
  s += `<ellipse cx="0" cy="-222" rx="176" ry="124" fill="${G(BODY)}" stroke="${OL}" stroke-width="4"/>`;
  s += `<path d="M-150 -272 C -140 -322, -70 -332, -60 -292 C -50 -252, -110 -222, -150 -242Z" fill="${SPOT}" opacity="0.9"/><path d="M80 -170 C 90 -220, 160 -220, 160 -180 C 158 -140, 100 -130, 80 -170Z" fill="${SPOT}" opacity="0.9"/>`;
  s += `<path d="M-120 -140 C -60 -104, 60 -104, 120 -140" fill="none" stroke="${BD}" stroke-width="6" opacity="0.8"/>`;
  // patas da frente
  for (const [sx, lift] of [[-1, lf[0]], [1, lf[1]]]) {
    s += `<path d="M${sx * 62 - 38} -140 L${sx * 62 - 32} ${f(-30 - lift * 34)} L${sx * 62 + 32} ${f(-30 - lift * 34)} L${sx * 62 + 38} -140Z" fill="${G(BODY)}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>`;
    s += `<rect x="${sx * 62 - 38}" y="${f(-36 - lift * 34)}" width="76" height="36" rx="11" fill="${HOOF}" stroke="${OL}" stroke-width="4"/><path d="M${sx * 62} ${f(-30 - lift * 34)} l0 28" stroke="#5a4636" stroke-width="3"/>`;
  }
  // coleira vermelha
  s += `<path d="M-84 -318 Q0 -270 84 -318" fill="none" stroke="${OL}" stroke-width="24" stroke-linecap="round"/><path d="M-84 -318 Q0 -270 84 -318" fill="none" stroke="#d9453a" stroke-width="14" stroke-linecap="round"/>`;
  // cabeça
  s += `<g transform="rotate(${f(tilt)} 0 -330)"><g transform="translate(${f((p.turn || 0) * 22)} 0)">`;
  const ear = (p.ear || 0) * 14;
  for (const sx of [-1, 1]) s += `<g transform="rotate(${f(sx * (18 + ear * Math.sin(p.t * 9)) + sad * sx * 22)} ${sx * 92} -420)"><ellipse cx="${sx * 140}" cy="-420" rx="52" ry="22" fill="${G(FACE)}" stroke="${OL}" stroke-width="4"/><ellipse cx="${sx * 140}" cy="-420" rx="34" ry="11" fill="#e79a9a"/></g>`;
  for (const sx of [-1, 1]) s += limb([sx * 60, -470], [sx * 118, -480], [sx * 124, -540], 18, HORN);
  s += `<path d="M-100 -470 C -118 -400, -108 -340, -80 -310 L80 -310 C 108 -340, 118 -400, 100 -470 C 66 -508, -66 -508, -100 -470Z" fill="${G(FACE)}" stroke="${OL}" stroke-width="4" stroke-linejoin="round"/>`;
  s += `<circle cx="-18" cy="-492" r="16" fill="${G(BODY)}" stroke="${OL}" stroke-width="3.5"/><circle cx="14" cy="-496" r="18" fill="${G(BODY)}" stroke="${OL}" stroke-width="3.5"/><circle cx="0" cy="-480" r="16" fill="${G(BODY)}" stroke="${OL}" stroke-width="3.5"/>`;
  // olhos (brancos na cara preta)
  for (const sx of [-1, 1]) {
    const cx = sx * 44, cy = -418;
    if (p.blink || hap > 0.75) s += `<path d="M${cx - 20} ${cy + 4} Q${cx} ${cy - 18} ${cx + 20} ${cy + 4}" fill="none" stroke="#fffaf0" stroke-width="7" stroke-linecap="round"/>`;
    else {
      s += `<ellipse cx="${cx}" cy="${cy}" rx="25" ry="29" fill="#fffaf0" stroke="${OL}" stroke-width="3"/>`;
      const ix = cx + look[0] * 9, iy = cy + 3 + look[1] * 8 + sad * 5;
      s += `<ellipse cx="${f(ix)}" cy="${f(iy)}" rx="12" ry="15" fill="#1a1412"/><circle cx="${f(ix - 4)}" cy="${f(iy - 6)}" r="4.5" fill="#fff"/>`;
      if (sad > 0.05) s += `<path d="M${cx - 27} ${cy - 6} Q${cx} ${f(cy - 34 * sad)} ${cx + 27} ${cy - 6} L${cx + 27} ${cy - 34} L${cx - 27} ${cy - 34}Z" fill="${FACE}"/>`;
    }
    if (sad > 0.05) s += `<path d="M${sx * 22} ${f(-452 - 10 * sad)} L${sx * 64} -446" stroke="#fffaf0" stroke-width="6" stroke-linecap="round"/>`;
  }
  s += `<ellipse cx="-78" cy="-372" rx="16" ry="9" fill="#ff8fa8" opacity="0.35" filter="url(#blush)"/><ellipse cx="78" cy="-372" rx="16" ry="9" fill="#ff8fa8" opacity="0.35" filter="url(#blush)"/>`;
  // focinho rosado e boca
  s += `<ellipse cx="0" cy="-336" rx="86" ry="54" fill="${G(MUZ)}" stroke="${OL}" stroke-width="4"/>`;
  s += `<ellipse cx="-28" cy="-350" rx="11" ry="8" fill="#7a4a44"/><ellipse cx="28" cy="-350" rx="11" ry="8" fill="#7a4a44"/>`;
  const smile = hap - sad;
  if (m > 0.12) s += `<path d="M-30 -316 Q0 ${f(-304 + m * 26 + smile * 6)} 30 -316 Q0 -320 -30 -316Z" fill="#7a2a33" stroke="${OL}" stroke-width="3.5" stroke-linejoin="round"/>`;
  else s += `<path d="M-30 -314 Q0 ${f(-314 + smile * 16)} 30 -314" fill="none" stroke="${OL}" stroke-width="4" stroke-linecap="round"/>`;
  // lágrimas
  if (p.tear) for (const sx of [-1, 1]) for (let k = 0; k < 2; k++) { const u = ((p.t * 0.8 + k * 0.5 + (sx > 0 ? 0.25 : 0)) % 1); s += `<path transform="translate(${sx * 62} ${f(-392 + u * 70)}) scale(${f(p.tear * (1 - u * 0.4))})" d="M0 -12 C 6 -2, 9 4, 0 10 C -9 4, -6 -2, 0 -12Z" fill="#7fd0f5" stroke="#2f6a85" stroke-width="2.5" opacity="${f(1 - u)}"/>`; }
  s += `</g></g>`;
  // sininho dourado (balança)
  s += `<g transform="translate(0 -282) rotate(${f(Math.sin(p.t * 6) * 14)})"><path d="M-18 4 C -18 -18, 18 -18, 18 4 L24 20 L-24 20Z" fill="${G('#e8c04a')}" stroke="${OL}" stroke-width="3.5" stroke-linejoin="round"/><circle cx="0" cy="24" r="6" fill="#8a6a1e" stroke="${OL}" stroke-width="2.5"/></g>`;
  return s;
}
