// Cenário pintado no estilo Disney clássico (anos 60–70): manchas de aquarela/guache, rabiscos de lápis por cima,
// contornos de nanquim tremidos e papel envelhecido. Quintal no fim de tarde dourado.
function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const R2 = (n) => Math.round(n * 10) / 10;

// rabiscos de lápis: traços curtos levemente curvos dentro de uma região (clipPath)
function hatch(id, box, o) {
  const r = rng(o.seed || 1); let s = `<g clip-path="url(#${id})" stroke="${o.col}" stroke-width="${o.w || 2}" stroke-linecap="round" fill="none" opacity="${o.op || 0.5}">`;
  const n = o.n || 300, a = (o.ang || 0) * Math.PI / 180;
  for (let i = 0; i < n; i++) {
    const x = box[0] + r() * box[2], y = box[1] + r() * box[3], L = (o.len || 30) * (0.5 + r());
    const dx = Math.cos(a + (r() - 0.5) * (o.jit || 0.4)) * L, dy = Math.sin(a + (r() - 0.5) * (o.jit || 0.4)) * L;
    const bend = (r() - 0.5) * L * 0.3;
    s += `<path d="M${R2(x)} ${R2(y)} q${R2(dx / 2 - dy * bend / L)} ${R2(dy / 2 + dx * bend / L)} ${R2(dx)} ${R2(dy)}"/>`;
  }
  return s + '</g>';
}
// capim: risquinhos verticais
function grass(id, box, o) { return hatch(id, box, Object.assign({ ang: -90, jit: 0.5, len: 18 }, o)); }

function cenario() {
  let s = `<defs>
  <linearGradient id="ceuM" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9cc0d4"/><stop offset="0.55" stop-color="#cfe0d8"/><stop offset="1" stop-color="#efe2b8"/></linearGradient>
  <linearGradient id="morroL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#93ab92"/><stop offset="1" stop-color="#76917a"/></linearGradient>
  <linearGradient id="morroP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9aad66"/><stop offset="1" stop-color="#7a8c4a"/></linearGradient>
  <linearGradient id="chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a4b062"/><stop offset="1" stop-color="#76863f"/></linearGradient>
  <linearGradient id="agua" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fbcc8"/><stop offset="1" stop-color="#5d93a6"/></linearGradient>
  <radialGradient id="solM" cx="0.5" cy="0.5" r="0.5"><stop offset="0.25" stop-color="#fffbe6"/><stop offset="1" stop-color="#fff4c8" stop-opacity="0"/></radialGradient>
  <radialGradient id="vinheta" cx="0.5" cy="0.5" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2a1a0a" stop-opacity="0.4"/></radialGradient>
  <filter id="aquarela" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="7" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="10" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="3" result="m"/>
    <feColorMatrix in="m" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.9 0.75" result="ma"/>
    <feComposite in="d" in2="ma" operator="arithmetic" k1="0" k2="1" k3="-0.18" k4="0"/>
  </filter>
  <filter id="lapis" x="-2%" y="-2%" width="104%" height="104%"><feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="11" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="4" xChannelSelector="R" yChannelSelector="G"/></filter>
  <filter id="papelV" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" seed="5" result="t"/><feColorMatrix in="t" type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.25  0 0 0 0 0.12  0 0 0 0.16 0"/></filter>
  <filter id="manchas" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.006 0.01" numOctaves="3" seed="21" result="t"/><feColorMatrix in="t" type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.32  0 0 0 0 0.15  0 0 0 0.5 -0.18"/></filter>
  <clipPath id="cpCeu"><rect width="1920" height="700"/></clipPath>
  <clipPath id="cpMorroL"><path d="M-40 600 C 220 500, 470 520, 700 580 C 930 500, 1220 480, 1460 560 C 1650 520, 1820 530, 1960 570 L1960 820 L-40 820Z"/></clipPath>
  <clipPath id="cpMorroP"><path d="M-40 720 C 280 660, 600 680, 860 710 C 1140 670, 1460 670, 1960 710 L1960 860 L-40 860Z"/></clipPath>
  <clipPath id="cpChao"><path d="M-40 790 C 300 770, 700 780, 1000 790 C 1300 776, 1650 772, 1960 790 L1960 1100 L-40 1100Z"/></clipPath>
  <clipPath id="cpCopa"><path d="M-60 420 C -100 300, -10 160, 130 150 C 180 40, 380 20, 460 110 C 580 80, 680 190, 640 300 C 700 380, 650 500, 540 500 C 490 580, 330 590, 270 540 C 170 590, 0 560, -60 420Z"/></clipPath>
  <clipPath id="cpTronco"><path d="M190 470 C 200 600, 180 760, 120 860 L 420 860 C 360 760, 340 600, 350 470Z"/></clipPath>
  <clipPath id="cpCasinha"><path d="M1560 600 L1660 530 L1760 600 L1760 800 L1560 800Z"/></clipPath>
  <clipPath id="cpAgua"><ellipse cx="1620" cy="880" rx="300" ry="70"/></clipPath>
  </defs>`;
  // céu da manhã, sol alto, nuvens
  s += `<g filter="url(#aquarela)"><rect width="1920" height="900" fill="url(#ceuM)"/></g>`;
  s += `<circle cx="1420" cy="180" r="200" fill="url(#solM)"/>`;
  s += `<g filter="url(#aquarela)" opacity="0.85" fill="#f6f1e2"><path d="M760 200 C 820 150, 940 150, 1000 180 C 1060 140, 1180 150, 1210 200 C 1160 220, 840 230, 760 200Z"/><path d="M1500 330 C 1560 300, 1660 300, 1700 330 C 1760 305, 1850 320, 1870 350 C 1780 370, 1560 370, 1500 330Z"/></g>`;
  s += hatch('cpCeu', [0, 0, 1920, 560], { col: '#a7b8bf', w: 1.4, n: 60, ang: -4, len: 70, op: 0.12, seed: 2 });
  // morros
  s += `<g filter="url(#aquarela)"><path d="M-40 600 C 220 500, 470 520, 700 580 C 930 500, 1220 480, 1460 560 C 1650 520, 1820 530, 1960 570 L1960 900 L-40 900Z" fill="url(#morroL)"/></g>`;
  s += hatch('cpMorroL', [0, 480, 1920, 300], { col: '#647d66', w: 1.8, n: 320, ang: -30, len: 22, op: 0.35, seed: 3 });
  s += `<g filter="url(#aquarela)"><path d="M-40 720 C 280 660, 600 680, 860 710 C 1140 670, 1460 670, 1960 710 L1960 900 L-40 900Z" fill="url(#morroP)"/></g>`;
  s += hatch('cpMorroP', [0, 660, 1920, 180], { col: '#5d6a33', w: 2, n: 360, ang: -60, len: 16, op: 0.4, seed: 4 });
  // chão
  s += `<g filter="url(#aquarela)"><path d="M-40 790 C 300 770, 700 780, 1000 790 C 1300 776, 1650 772, 1960 790 L1960 1100 L-40 1100Z" fill="url(#chao)"/></g>`;
  s += grass('cpChao', [0, 770, 1920, 330], { col: '#556126', w: 2, n: 1100, op: 0.42, seed: 6 });
  // laguinho + casinha da Zuzu (à direita)
  s += `<g filter="url(#aquarela)"><ellipse cx="1620" cy="880" rx="300" ry="70" fill="url(#agua)"/><ellipse cx="1620" cy="866" rx="280" ry="52" fill="#a9d0d8" opacity="0.5"/></g>`;
  s += hatch('cpAgua', [1320, 810, 600, 140], { col: '#eaf4f2', w: 2.2, n: 50, ang: 0, len: 40, op: 0.6, seed: 13, jit: 0.1 });
  s += `<g filter="url(#aquarela)"><rect x="1600" y="790" width="14" height="60" fill="#7a5a3e"/><rect x="1706" y="790" width="14" height="60" fill="#7a5a3e"/>
    <path d="M1560 600 L1660 530 L1760 600 L1760 800 L1560 800Z" fill="#e7c9a0"/><path d="M1540 612 L1660 518 L1780 612 L1764 626 L1660 548 L1556 626Z" fill="#c25e44"/>
    <path d="M1610 800 L1610 680 Q1660 630 1710 680 L1710 800Z" fill="#3a2a22"/><circle cx="1660" cy="620" r="20" fill="#f2dca0"/></g>`;
  s += hatch('cpCasinha', [1560, 530, 200, 270], { col: '#9a7550', w: 1.6, n: 130, ang: 80, len: 22, op: 0.35, seed: 5 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.4" opacity="0.8" stroke-linejoin="round"><path d="M1560 600 L1560 800 L1760 800 L1760 600 M1540 612 L1660 518 L1780 612"/><path d="M1610 800 L1610 680 Q1660 630 1710 680 L1710 800"/><circle cx="1660" cy="620" r="20"/><path d="M1660 600 L1660 640 M1640 620 L1680 620"/><ellipse cx="1620" cy="880" rx="300" ry="70"/></g>`;
  // buraco do Tatá (terra amontoada, no meio-direita)
  s += `<g filter="url(#aquarela)"><ellipse cx="1180" cy="905" rx="150" ry="40" fill="#b08a5c"/><ellipse cx="1180" cy="900" rx="90" ry="24" fill="#3a2a1c"/></g>`;
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.2" opacity="0.7"><ellipse cx="1180" cy="905" rx="150" ry="40"/><ellipse cx="1180" cy="900" rx="90" ry="24"/></g>`;
  // árvore grande com a portinha da toca do Pingo
  s += `<g filter="url(#aquarela)"><path d="M190 470 C 200 600, 180 760, 120 860 L 420 860 C 360 760, 340 600, 350 470Z" fill="#8a6446"/>
    <path d="M-60 420 C -100 300, -10 160, 130 150 C 180 40, 380 20, 460 110 C 580 80, 680 190, 640 300 C 700 380, 650 500, 540 500 C 490 580, 330 590, 270 540 C 170 590, 0 560, -60 420Z" fill="#6f8f4a"/>
    <path d="M195 860 L195 700 Q270 610 345 700 L345 860Z" fill="#2e2018"/></g>`;
  s += hatch('cpTronco', [120, 470, 300, 390], { col: '#4a3424', w: 2, n: 140, ang: 92, len: 34, op: 0.55, seed: 8 });
  s += hatch('cpCopa', [-60, 20, 760, 580], { col: '#3f5a2c', w: 2, n: 650, ang: 40, len: 20, op: 0.42, seed: 9, jit: 1.2 });
  s += hatch('cpCopa', [-60, 20, 760, 260], { col: '#cdd78f', w: 2, n: 160, ang: -20, len: 18, op: 0.42, seed: 10 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#2f2418" stroke-width="2.6" opacity="0.8" stroke-linejoin="round"><path d="M-60 420 C -100 300, -10 160, 130 150 C 180 40, 380 20, 460 110 C 580 80, 680 190, 640 300 C 700 380, 650 500, 540 500 C 490 580, 330 590, 270 540 C 170 590, 0 560, -60 420Z"/><path d="M196 560 C 196 660, 180 760, 120 860 M 420 860 C 360 760, 344 660, 346 560"/><path d="M195 860 L195 700 Q270 610 345 700 L345 860"/></g>`;
  // flores
  const r = rng(12); let fl = '';
  for (let i = 0; i < 26; i++) {
    const x = r() * 1920, y = 880 + r() * 200, c = ['#e9e2cf', '#e7a0a0', '#f0d36a', '#b9a3d6'][i % 4], k = 0.6 + r() * 0.6;
    if ((x > 1300 && y < 960) || (x > 1020 && x < 1340 && y < 960)) continue;
    fl += `<g transform="translate(${R2(x)} ${R2(y)}) scale(${R2(k)})">` + [0, 72, 144, 216, 288].map(a => `<circle cx="${R2(8 * Math.cos(a * Math.PI / 180))}" cy="${R2(8 * Math.sin(a * Math.PI / 180))}" r="6.5" fill="${c}"/>`).join('') + `<circle r="4" fill="#d9a23a"/></g>`;
  }
  s += `<g filter="url(#lapis)" stroke="#3b2a1e" stroke-width="1.6">${fl}</g>`;
  return s;
}
// camada final: papel envelhecido + manchas + vinheta (por cima de tudo)
function acabamento() {
  return `<rect width="1920" height="1080" filter="url(#manchas)" opacity="0.18"/><rect width="1920" height="1080" filter="url(#papelV)"/><rect width="1920" height="1080" fill="url(#vinheta)"/><rect width="1920" height="1080" fill="#f0c890" opacity="0.07"/>`;
}

// ---------------- mundo imaginado 1: o navio pirata no mar ----------------
function baseDefs(extra) { const d = cenario(); return d.slice(0, d.indexOf('</defs>')) + (extra || '') + '</defs>'; }
function ceuMar(s, horiz) {
  s += `<defs><linearGradient id="ceuMar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fb2d0"/><stop offset="0.7" stop-color="#c6e0e2"/><stop offset="1" stop-color="#eee6c4"/></linearGradient>
    <linearGradient id="mar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5f9fb4"/><stop offset="1" stop-color="#2f6a85"/></linearGradient></defs>`;
  s += `<g filter="url(#aquarela)"><rect width="1920" height="${horiz + 20}" fill="url(#ceuMar)"/></g><circle cx="1500" cy="170" r="190" fill="url(#solM)"/>`;
  s += `<g filter="url(#aquarela)" opacity="0.9" fill="#f6f1e2"><path d="M200 220 C 260 170, 380 170, 440 200 C 500 160, 620 170, 650 220 C 600 240, 280 250, 200 220Z"/><path d="M980 140 C 1040 110, 1140 110, 1180 140 C 1240 115, 1330 130, 1350 160 C 1260 180, 1040 180, 980 140Z"/></g>`;
  s += `<g filter="url(#aquarela)"><rect y="${horiz}" width="1920" height="${1100 - horiz}" fill="url(#mar)"/></g>`;
  s += hatch('cpMarH', [0, horiz, 1920, 1100 - horiz], { col: '#e8f3f2', w: 2.4, n: 220, ang: 0, len: 46, op: 0.55, seed: 31, jit: 0.15 });
  s += hatch('cpMarH', [0, horiz, 1920, 1100 - horiz], { col: '#24506a', w: 2, n: 260, ang: 4, len: 30, op: 0.35, seed: 32, jit: 0.2 });
  return s;
}
function cenarioNavio() {
  const H = 560;
  let s = baseDefs(`<clipPath id="cpMarH"><rect y="${H}" width="1920" height="${1100 - H}"/></clipPath>
    <clipPath id="cpConves"><path d="M-40 760 L1960 760 L1960 1100 L-40 1100Z"/></clipPath>
    <clipPath id="cpVela"><path d="M330 120 Q560 80 790 120 Q830 330 790 540 Q560 500 330 540 Q290 330 330 120Z"/></clipPath>`);
  s = ceuMar(s, H);
  // ilha ao longe (a "terra à vista")
  s += `<g filter="url(#aquarela)"><path d="M1560 ${H + 4} C 1600 ${H - 30}, 1700 ${H - 36}, 1760 ${H + 4}Z" fill="#c9b27a"/><path d="M1650 ${H - 20} q-4 -40 6 -60" stroke="#6a4a30" stroke-width="5" fill="none"/><path d="M1656 ${H - 80} q-30 0 -40 14 M1656 ${H - 80} q30 -2 40 14 M1656 ${H - 80} q-10 -20 -30 -22 M1656 ${H - 80} q14 -20 34 -18" stroke="#4f7a3a" stroke-width="7" fill="none" stroke-linecap="round"/></g>`;
  // mastro, vela e cesto da gávea
  s += `<g filter="url(#aquarela)"><rect x="540" y="-20" width="40" height="800" fill="#7a5236"/><rect x="300" y="100" width="520" height="22" rx="8" fill="#6a4630"/><rect x="310" y="530" width="500" height="18" rx="8" fill="#6a4630"/>
    <path d="M330 120 Q560 80 790 120 Q830 330 790 540 Q560 500 330 540 Q290 330 330 120Z" fill="#efe3c6"/>
    <path d="M470 60 L650 60 L630 110 L490 110Z" fill="#8a6446"/></g>`;
  s += hatch('cpVela', [290, 80, 560, 470], { col: '#c9b48e', w: 1.6, n: 120, ang: 85, len: 40, op: 0.35, seed: 33 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.4" opacity="0.8" stroke-linejoin="round"><path d="M330 120 Q560 80 790 120 Q830 330 790 540 Q560 500 330 540 Q290 330 330 120Z"/><path d="M540 -20 L540 780 M580 -20 L580 780"/><path d="M470 60 L650 60 L630 110 L490 110Z"/>
    <path d="M330 120 L120 740 M790 120 L1000 740" stroke-width="1.8"/></g>`;
  s += `<g transform="translate(560 320)"><circle r="70" fill="#f3e9d2" stroke="#3b2a1e" stroke-width="3"/><path d="M-30 -10 q30 -40 60 0 q0 20 -14 26 l0 14 l-32 0 l0 -14 q-14 -6 -14 -26z" fill="#3b2a1e" opacity="0.85"/><circle cx="-12" cy="-6" r="7" fill="#f3e9d2"/><circle cx="12" cy="-6" r="7" fill="#f3e9d2"/></g>`;
  // amurada (corrimão do navio) e convés de tábuas
  let bal = ''; for (let x = -20; x < 1960; x += 60) bal += `<rect x="${x}" y="690" width="22" height="70" rx="8"/>`;
  s += `<g filter="url(#aquarela)" fill="#9a6a44">${bal}<rect x="-40" y="672" width="2000" height="26" rx="8" fill="#7a5236"/></g>`;
  s += `<g filter="url(#aquarela)"><path d="M-40 760 L1960 760 L1960 1100 L-40 1100Z" fill="#c4945e"/></g>`;
  let tab = ''; for (let k = -12; k <= 12; k++) tab += `<path d="M${960 + k * 70} 760 L${960 + k * 190} 1100"/>`;
  for (const y of [800, 860, 940, 1040]) tab += `<path d="M-40 ${y} L1960 ${y}" opacity="0.5"/>`;
  s += `<g filter="url(#lapis)" stroke="#6a4630" stroke-width="2.4" fill="none" opacity="0.6">${tab}</g>`;
  s += hatch('cpConves', [0, 760, 1920, 340], { col: '#8a6440', w: 1.8, n: 500, ang: 0, len: 26, op: 0.35, seed: 34, jit: 0.2 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.4" opacity="0.8"><path d="M-40 672 L1960 672 M-40 698 L1960 698 M-40 760 L1960 760"/></g>`;
  // timão (roda do leme) à direita e barril
  s += `<g transform="translate(1560 720)" filter="url(#lapis)"><rect x="-10" y="0" width="20" height="80" fill="#6a4630" stroke="#3b2a1e" stroke-width="3"/><circle r="70" fill="none" stroke="#7a5236" stroke-width="14"/><circle r="70" fill="none" stroke="#3b2a1e" stroke-width="2.5"/>` +
    [0, 45, 90, 135].map(a => `<path transform="rotate(${a})" d="M-92 0 L92 0" stroke="#7a5236" stroke-width="10" stroke-linecap="round"/>`).join('') + `<circle r="16" fill="#e2bf5a" stroke="#3b2a1e" stroke-width="3"/></g>`;
  s += `<g filter="url(#aquarela)"><path d="M180 760 C 170 800, 170 860, 180 900 L 300 900 C 310 860, 310 800, 300 760Z" fill="#a8743f"/></g><g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.4"><path d="M180 760 C 170 800, 170 860, 180 900 L 300 900 C 310 860, 310 800, 300 760Z M174 790 L306 790 M174 870 L306 870"/></g>`;
  return s;
}

// ---------------- mundo imaginado 2: a Ilha do Coqueiro ----------------
function cenarioIlha() {
  const H = 520;
  let s = baseDefs(`<clipPath id="cpMarH"><rect y="${H}" width="1920" height="${700 - H}"/></clipPath><clipPath id="cpAreia"><path d="M-40 690 C 400 660, 1000 680, 1960 650 L1960 1100 L-40 1100Z"/></clipPath>`);
  s = ceuMar(s, H);
  // navio ancorado ao longe
  s += `<g transform="translate(330 560) scale(0.32)" filter="url(#aquarela)"><path d="M-200 0 L200 0 L160 70 L-160 70Z" fill="#7a5236"/><rect x="-8" y="-260" width="16" height="260" fill="#6a4630"/><path d="M-110 -230 Q0 -250 110 -230 Q124 -130 110 -40 Q0 -56 -110 -40 Q-124 -130 -110 -230Z" fill="#efe3c6"/></g>`;
  // areia
  s += `<g filter="url(#aquarela)"><path d="M-40 690 C 400 660, 1000 680, 1960 650 L1960 1100 L-40 1100Z" fill="#e6cf98"/><path d="M-40 690 C 400 660, 1000 680, 1960 650 L1960 672 C 1000 700, 400 684, -40 712Z" fill="#f3ead0" opacity="0.8"/></g>`;
  s += hatch('cpAreia', [0, 650, 1920, 450], { col: '#c2a46a', w: 1.8, n: 700, ang: 10, len: 14, op: 0.45, seed: 41, jit: 1 });
  // pedra à esquerda
  s += `<g filter="url(#aquarela)"><path d="M120 900 C 110 820, 170 770, 250 780 C 330 770, 380 830, 370 900Z" fill="#9a958a"/></g><g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.4" opacity="0.8"><path d="M120 900 C 110 820, 170 770, 250 780 C 330 770, 380 830, 370 900Z M200 800 q20 30 10 70"/></g>`;
  // coqueiro grande à direita
  s += `<g filter="url(#aquarela)"><path d="M1480 900 C 1490 760, 1470 600, 1420 420 L1450 416 C 1510 600, 1530 760, 1530 900Z" fill="#9a7550"/></g>`;
  let fol = ''; for (const [a, l] of [[-160, 260], [-130, 240], [-100, 200], [-60, 230], [-25, 260], [10, 230], [-80, 180]]) { const r = a * Math.PI / 180, x2 = 1435 + Math.cos(r) * l, y2 = 418 + Math.sin(r) * l * 0.6 + 70; fol += `<path d="M1435 418 Q${R2(1435 + Math.cos(r) * l * 0.5)} ${R2(418 + Math.sin(r) * l * 0.5 - 50)} ${R2(x2)} ${R2(y2)}"/>`; }
  s += `<g filter="url(#aquarela)" fill="none" stroke="#5d8a3a" stroke-width="34" stroke-linecap="round">${fol}</g><g filter="url(#lapis)" fill="none" stroke="#2f4a1e" stroke-width="2.4" opacity="0.7">${fol}</g>`;
  s += `<g filter="url(#lapis)"><circle cx="1422" cy="440" r="20" fill="#7a5236" stroke="#3b2a1e" stroke-width="2.5"/><circle cx="1452" cy="446" r="20" fill="#7a5236" stroke="#3b2a1e" stroke-width="2.5"/><circle cx="1436" cy="466" r="20" fill="#7a5236" stroke="#3b2a1e" stroke-width="2.5"/></g>`;
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.4" opacity="0.8"><path d="M1480 900 C 1490 760, 1470 600, 1420 420 M1530 900 C 1530 760, 1510 600, 1450 416"/></g>`;
  // conchinhas
  const r = rng(44); let c = '';
  for (let i = 0; i < 12; i++) { const x = r() * 1920, y = 760 + r() * 300; c += `<path transform="translate(${R2(x)} ${R2(y)})" d="M-10 0 Q0 -16 10 0 Z" fill="${['#f3d4c6', '#efe3c6', '#e8b8a0'][i % 3]}" stroke="#3b2a1e" stroke-width="1.8"/>`; }
  s += `<g filter="url(#lapis)">${c}</g>`;
  return s;
}

// ---------------- mundo imaginado 3: a fazenda (episódio do Boi da Cara Preta) ----------------
function cenarioFazenda() {
  let s = baseDefs(`<linearGradient id="ceuF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7fbfe6"/><stop offset="0.6" stop-color="#c4e4ee"/><stop offset="1" stop-color="#f3ecc4"/></linearGradient>
    <linearGradient id="pastoF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9cc65a"/><stop offset="1" stop-color="#6e9a3a"/></linearGradient>
    <clipPath id="cpCeleiro"><path d="M1200 470 L1420 330 L1640 470 L1640 800 L1200 800Z"/></clipPath>
    <clipPath id="cpPastoF"><path d="M-40 760 C 400 740, 900 755, 1960 745 L1960 1100 L-40 1100Z"/></clipPath>
    <clipPath id="cpFeno"><path d="M190 870 C 170 760, 240 690, 330 680 C 420 690, 490 760, 470 870Z"/></clipPath>`);
  s += `<g filter="url(#aquarela)"><rect width="1920" height="900" fill="url(#ceuF)"/></g><circle cx="420" cy="170" r="200" fill="url(#solM)"/>`;
  s += `<g filter="url(#aquarela)" opacity="0.9" fill="#f8f4e6"><path d="M900 160 C 960 110, 1080 110, 1140 140 C 1200 100, 1320 110, 1350 160 C 1300 180, 980 190, 900 160Z"/><path d="M1550 260 C 1600 230, 1700 230, 1740 260 C 1800 235, 1880 250, 1900 280 C 1810 300, 1600 300, 1550 260Z"/></g>`;
  // morros
  s += `<g filter="url(#aquarela)"><path d="M-40 620 C 240 520, 520 540, 760 600 C 1000 520, 1300 500, 1560 580 C 1720 540, 1840 550, 1960 590 L1960 900 L-40 900Z" fill="url(#morroL)"/></g>`;
  s += hatch('cpMorroL', [0, 500, 1920, 300], { col: '#647d66', w: 1.8, n: 300, ang: -30, len: 22, op: 0.3, seed: 51 });
  // plantação em faixas no morro
  s += `<g filter="url(#aquarela)" opacity="0.8">${[0, 1, 2, 3, 4].map(k => `<path d="M${60 + k * 70} ${640 - k * 4} C ${300 + k * 60} ${600 - k * 8}, ${520 + k * 40} ${610 - k * 6}, ${700 + k * 10} ${640 - k * 3}" stroke="${k % 2 ? '#c9b25a' : '#8fae4a'}" stroke-width="22" fill="none"/>`).join('')}</g>`;
  // pasto
  s += `<g filter="url(#aquarela)"><path d="M-40 760 C 400 740, 900 755, 1960 745 L1960 1100 L-40 1100Z" fill="url(#pastoF)"/></g>`;
  s += grass('cpPastoF', [0, 740, 1920, 360], { col: '#4f7a22', w: 2, n: 1100, op: 0.42, seed: 52 });
  // caminho de terra até o celeiro
  s += `<g filter="url(#aquarela)"><path d="M1330 800 C 1300 880, 1180 980, 1100 1100 L1380 1100 C 1420 980, 1470 880, 1510 800Z" fill="#d9b884"/></g>`;
  // celeiro vermelho
  s += `<g filter="url(#aquarela)"><path d="M1200 470 L1420 330 L1640 470 L1640 800 L1200 800Z" fill="#d2463a"/><path d="M1180 482 L1420 316 L1660 482 L1644 496 L1420 344 L1196 496Z" fill="#f4ecdc"/>
    <path d="M1320 800 L1320 610 L1520 610 L1520 800Z" fill="#a8302a"/><rect x="1385" y="420" width="70" height="70" fill="#5a2a1e"/></g>`;
  s += hatch('cpCeleiro', [1200, 330, 440, 470], { col: '#8a2a22', w: 2, n: 200, ang: 90, len: 30, op: 0.45, seed: 53 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.6" opacity="0.85" stroke-linejoin="round"><path d="M1200 470 L1200 800 L1640 800 L1640 470 M1180 482 L1420 316 L1660 482"/>
    <path d="M1320 800 L1320 610 L1520 610 L1520 800 M1420 610 L1420 800"/><path d="M1320 610 L1420 800 M1420 610 L1320 800 M1420 610 L1520 800 M1520 610 L1420 800" stroke="#f4ecdc" stroke-width="9" opacity="1"/>
    <rect x="1385" y="420" width="70" height="70"/><path d="M1385 455 L1455 455 M1420 420 L1420 490" stroke="#f4ecdc" stroke-width="6" opacity="1"/></g>`;
  // cerca de madeira
  let cerca = ''; for (let x = -10; x < 1190; x += 110) cerca += `<rect x="${x}" y="700" width="20" height="110" rx="4"/>`;
  s += `<g filter="url(#aquarela)" fill="#b88a5a">${cerca}<rect x="-40" y="722" width="1230" height="16" rx="5"/><rect x="-40" y="764" width="1230" height="16" rx="5"/></g>`;
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.2" opacity="0.7"><path d="M-40 722 L1190 722 M-40 738 L1190 738 M-40 764 L1190 764 M-40 780 L1190 780"/></g>`;
  // girassóis encostados na cerca
  let gs = '';
  for (const [x, h] of [[150, 620], [230, 600], [560, 615], [640, 595], [720, 625], [1040, 610], [1110, 630]]) {
    gs += `<path d="M${x} 800 Q${x - 6} ${(800 + h) / 2} ${x} ${h}" stroke="#4f7a22" stroke-width="7" fill="none"/><ellipse cx="${x - 14}" cy="${(800 + h) / 2 + 10}" rx="16" ry="7" fill="#5f8a2a"/>`;
    for (let k = 0; k < 12; k++) gs += `<ellipse cx="${R2(x + Math.cos(k * 0.5236) * 26)}" cy="${R2(h + Math.sin(k * 0.5236) * 26)}" rx="13" ry="6" transform="rotate(${k * 30} ${R2(x + Math.cos(k * 0.5236) * 26)} ${R2(h + Math.sin(k * 0.5236) * 26)})" fill="#ffcf2e"/>`;
    gs += `<circle cx="${x}" cy="${h}" r="17" fill="#7a4a1e"/>`;
  }
  s += `<g filter="url(#lapis)" stroke="#3b2a1e" stroke-width="1.6">${gs}</g>`;
  // monte de feno (esquerda) e cocho d'água
  s += `<g filter="url(#aquarela)"><path d="M190 870 C 170 760, 240 690, 330 680 C 420 690, 490 760, 470 870Z" fill="#e9c35e"/></g>`;
  s += hatch('cpFeno', [170, 670, 320, 210], { col: '#b88a2a', w: 2.2, n: 260, ang: -70, len: 26, op: 0.6, seed: 54, jit: 1.4 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.4" opacity="0.8"><path d="M190 870 C 170 760, 240 690, 330 680 C 420 690, 490 760, 470 870Z"/></g>`;
  s += `<g filter="url(#aquarela)"><path d="M1700 860 L1880 860 L1866 920 L1714 920Z" fill="#9a6a44"/><path d="M1706 864 L1874 864 L1870 878 L1710 878Z" fill="#8fd0e6"/></g><g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.4"><path d="M1700 860 L1880 860 L1866 920 L1714 920Z"/></g>`;
  // florzinhas no pasto
  const r = rng(55); let fl = '';
  for (let i = 0; i < 30; i++) {
    const x = r() * 1920, y = 860 + r() * 220, c = ['#ffffff', '#ff9ac0', '#ffe14a', '#b99cff'][i % 4], k = 0.6 + r() * 0.6;
    if (x > 1080 && x < 1520 && y < 1000) continue;
    fl += `<g transform="translate(${R2(x)} ${R2(y)}) scale(${R2(k)})">` + [0, 72, 144, 216, 288].map(a => `<circle cx="${R2(8 * Math.cos(a * Math.PI / 180))}" cy="${R2(8 * Math.sin(a * Math.PI / 180))}" r="6.5" fill="${c}"/>`).join('') + `<circle r="4" fill="#d9a23a"/></g>`;
  }
  s += `<g filter="url(#lapis)" stroke="#3b2a1e" stroke-width="1.6">${fl}</g>`;
  return s;
}
