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
