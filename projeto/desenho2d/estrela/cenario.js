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
  let d = `<defs>
  <linearGradient id="ceuT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9fb4c0"/><stop offset="0.45" stop-color="#d9c79e"/><stop offset="0.78" stop-color="#ecc58c"/><stop offset="1" stop-color="#e9b07a"/></linearGradient>
  <linearGradient id="morroL" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8fa18c"/><stop offset="1" stop-color="#6f8771"/></linearGradient>
  <linearGradient id="morroP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8f9c5f"/><stop offset="1" stop-color="#6b7a45"/></linearGradient>
  <linearGradient id="chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9aa35a"/><stop offset="1" stop-color="#6f7c3c"/></linearGradient>
  <radialGradient id="solT" cx="0.5" cy="0.5" r="0.5"><stop offset="0.3" stop-color="#fff1c8"/><stop offset="1" stop-color="#ffe3a0" stop-opacity="0"/></radialGradient>
  <radialGradient id="vinheta" cx="0.5" cy="0.5" r="0.75"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#2a1a0a" stop-opacity="0.45"/></radialGradient>
  <filter id="aquarela" x="-5%" y="-5%" width="110%" height="110%">
    <feTurbulence type="fractalNoise" baseFrequency="0.012" numOctaves="4" seed="7" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="10" xChannelSelector="R" yChannelSelector="G" result="d"/>
    <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="3" result="m"/>
    <feColorMatrix in="m" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -0.9 0.75" result="ma"/>
    <feComposite in="d" in2="ma" operator="arithmetic" k1="0" k2="1" k3="-0.18" k4="0"/>
  </filter>
  <filter id="lapis" x="-2%" y="-2%" width="104%" height="104%">
    <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves="2" seed="11" result="n"/>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="4" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
  <filter id="papelV" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="3" seed="5" result="t"/>
    <feColorMatrix in="t" type="matrix" values="0 0 0 0 0.35  0 0 0 0 0.25  0 0 0 0 0.12  0 0 0 0.16 0"/>
  </filter>
  <filter id="manchas" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.006 0.01" numOctaves="3" seed="21" result="t"/>
    <feColorMatrix in="t" type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.32  0 0 0 0 0.15  0 0 0 0.5 -0.18"/>
  </filter>
  <clipPath id="cpCeu"><rect width="1920" height="760"/></clipPath>
  <clipPath id="cpMorroL"><path d="M-40 640 C 220 540, 470 560, 700 620 C 930 540, 1220 520, 1460 600 C 1650 560, 1820 570, 1960 610 L1960 820 L-40 820Z"/></clipPath>
  <clipPath id="cpMorroP"><path d="M-40 740 C 280 680, 600 700, 860 730 C 1140 690, 1460 690, 1960 730 L1960 860 L-40 860Z"/></clipPath>
  <clipPath id="cpChao"><path d="M-40 820 C 300 790, 700 800, 1000 815 C 1300 800, 1650 795, 1960 815 L1960 1100 L-40 1100Z"/></clipPath>
  <clipPath id="cpCopa"><path d="M30 520 C -10 440, 40 340, 140 330 C 170 260, 300 240, 360 300 C 450 280, 520 360, 490 440 C 540 500, 490 580, 410 580 C 380 630, 260 640, 220 600 C 150 640, 40 610, 30 520Z"/></clipPath>
  <clipPath id="cpTronco"><path d="M225 590 C 230 680, 220 760, 200 840 L 300 840 C 280 760, 272 680, 280 590Z"/></clipPath>
  <clipPath id="cpCasa"><path d="M1500 560 L1700 450 L1900 560 L1900 820 L1500 820Z"/></clipPath>
  <clipPath id="cpCaminho"><path d="M1000 1100 C 1030 980, 1080 900, 1180 840 C 1240 820, 1320 815, 1400 815 C 1330 840, 1270 880, 1240 940 C 1210 1000, 1200 1060, 1210 1100Z"/></clipPath>
  </defs>`;
  let s = d;
  // céu em aquarela
  s += `<g filter="url(#aquarela)"><rect width="1920" height="900" fill="url(#ceuT)"/></g>`;
  s += `<circle cx="1260" cy="560" r="260" fill="url(#solT)" opacity="0.9"/>`;
  s += `<g filter="url(#aquarela)" opacity="0.75" fill="#f1d9b0"><path d="M120 300 C 180 250, 300 250, 360 280 C 420 240, 540 250, 570 300 C 520 320, 200 330, 120 300Z"/><path d="M1350 230 C 1420 190, 1540 200, 1590 230 C 1650 200, 1760 215, 1790 250 C 1700 270, 1420 270, 1350 230Z"/></g>`;
  s += hatch('cpCeu', [0, 0, 1920, 560], { col: '#b8a88a', w: 1.4, n: 70, ang: -4, len: 70, op: 0.12, seed: 2 });
  // morros distantes e próximos
  s += `<g filter="url(#aquarela)"><path d="M-40 640 C 220 540, 470 560, 700 620 C 930 540, 1220 520, 1460 600 C 1650 560, 1820 570, 1960 610 L1960 900 L-40 900Z" fill="url(#morroL)"/></g>`;
  s += hatch('cpMorroL', [0, 520, 1920, 300], { col: '#5d7461', w: 1.8, n: 380, ang: -30, len: 24, op: 0.4, seed: 3 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#4a3a2a" stroke-width="2" opacity="0.5"><path d="M-40 640 C 220 540, 470 560, 700 620 C 930 540, 1220 520, 1460 600 C 1650 560, 1820 570, 1960 610"/></g>`;
  s += `<g filter="url(#aquarela)"><path d="M-40 740 C 280 680, 600 700, 860 730 C 1140 690, 1460 690, 1960 730 L1960 900 L-40 900Z" fill="url(#morroP)"/></g>`;
  s += hatch('cpMorroP', [0, 680, 1920, 180], { col: '#56602f', w: 2, n: 420, ang: -60, len: 18, op: 0.45, seed: 4 });
  // casinha ao fundo
  s += `<g filter="url(#aquarela)"><path d="M1500 560 L1700 450 L1900 560 L1900 820 L1500 820Z" fill="#d9b48a"/><path d="M1480 572 L1700 440 L1920 572 L1900 590 L1700 470 L1500 590Z" fill="#9a5a3c"/>
    <rect x="1560" y="620" width="70" height="70" fill="#f2dca0"/><rect x="1770" y="620" width="70" height="70" fill="#f2dca0"/><path d="M1670 820 L1670 690 Q1700 670 1730 690 L1730 820Z" fill="#7a5236"/></g>`;
  s += hatch('cpCasa', [1500, 450, 400, 380], { col: '#8a6446', w: 1.6, n: 260, ang: 75, len: 26, op: 0.35, seed: 5 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.4" opacity="0.75" stroke-linejoin="round"><path d="M1500 560 L1700 450 L1900 560 M1500 560 L1500 820 M1900 560 L1900 820"/><path d="M1480 572 L1700 440 L1920 572"/>
    <rect x="1560" y="620" width="70" height="70"/><rect x="1770" y="620" width="70" height="70"/><path d="M1595 620 L1595 690 M1560 655 L1630 655 M1805 620 L1805 690 M1770 655 L1840 655"/><path d="M1670 820 L1670 690 Q1700 670 1730 690 L1730 820"/></g>`;
  // cerquinha
  let fz = '';
  for (let x = 1120; x < 1520; x += 48) fz += `<path d="M${x} 830 L${x} 742 L${x + 12} 728 L${x + 24} 742 L${x + 24} 830Z"/>`;
  s += `<g filter="url(#aquarela)" fill="#c9a77e">${fz}<rect x="1100" y="760" width="440" height="12"/><rect x="1100" y="800" width="440" height="12"/></g>`;
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2.2" opacity="0.75">${fz}</g>`;
  // chão do quintal + caminho de terra
  s += `<g filter="url(#aquarela)"><path d="M-40 820 C 300 790, 700 800, 1000 815 C 1300 800, 1650 795, 1960 815 L1960 1100 L-40 1100Z" fill="url(#chao)"/></g>`;
  s += `<g filter="url(#aquarela)"><path d="M1000 1100 C 1030 980, 1080 900, 1180 840 C 1240 820, 1320 815, 1400 815 C 1330 840, 1270 880, 1240 940 C 1210 1000, 1200 1060, 1210 1100Z" fill="#d6b07c"/></g>`;
  s += grass('cpChao', [0, 790, 1920, 310], { col: '#4f5a26', w: 2, n: 1100, op: 0.45, seed: 6 });
  s += hatch('cpCaminho', [1000, 800, 420, 300], { col: '#a07a4c', w: 1.8, n: 160, ang: 10, len: 22, op: 0.45, seed: 7 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#3b2a1e" stroke-width="2" opacity="0.55"><path d="M-40 820 C 300 790, 700 800, 1000 815 C 1300 800, 1650 795, 1960 815"/><path d="M1000 1100 C 1030 980, 1080 900, 1180 840 C 1240 820, 1320 815, 1400 815 M1210 1100 C 1200 1060, 1210 1000, 1240 940 C 1270 880, 1330 840, 1400 815"/></g>`;
  // árvore grande à esquerda (copa escura com rabiscos)
  s += `<g filter="url(#aquarela)"><path d="M225 590 C 230 680, 220 760, 200 840 L 300 840 C 280 760, 272 680, 280 590Z" fill="#7a5a3e"/>
    <path d="M30 520 C -10 440, 40 340, 140 330 C 170 260, 300 240, 360 300 C 450 280, 520 360, 490 440 C 540 500, 490 580, 410 580 C 380 630, 260 640, 220 600 C 150 640, 40 610, 30 520Z" fill="#6f8a4a"/></g>`;
  s += hatch('cpTronco', [195, 590, 110, 250], { col: '#4a3424', w: 2, n: 90, ang: 92, len: 34, op: 0.6, seed: 8 });
  s += hatch('cpCopa', [0, 240, 540, 400], { col: '#3f5a2c', w: 2, n: 520, ang: 40, len: 20, op: 0.45, seed: 9, jit: 1.2 });
  s += hatch('cpCopa', [0, 240, 540, 200], { col: '#c7cf8a', w: 2, n: 140, ang: -20, len: 18, op: 0.45, seed: 10 });
  s += `<g filter="url(#lapis)" fill="none" stroke="#2f2418" stroke-width="2.6" opacity="0.8" stroke-linejoin="round"><path d="M30 520 C -10 440, 40 340, 140 330 C 170 260, 300 240, 360 300 C 450 280, 520 360, 490 440 C 540 500, 490 580, 410 580 C 380 630, 260 640, 220 600 C 150 640, 40 610, 30 520Z"/><path d="M225 590 C 230 680, 220 760, 200 840 M 300 840 C 280 760, 272 680, 280 590"/></g>`;
  // flores no capim
  const r = rng(12); let fl = '';
  for (let i = 0; i < 26; i++) {
    const x = r() * 1920, y = 860 + r() * 220, c = ['#e9e2cf', '#e7a0a0', '#f0d36a', '#b9a3d6'][i % 4], k = 0.6 + r() * 0.6;
    if (x > 1000 && x < 1420 && y < 1000) continue;
    fl += `<g transform="translate(${R2(x)} ${R2(y)}) scale(${R2(k)})">` + [0, 72, 144, 216, 288].map(a => `<circle cx="${R2(8 * Math.cos(a * Math.PI / 180))}" cy="${R2(8 * Math.sin(a * Math.PI / 180))}" r="6.5" fill="${c}"/>`).join('') + `<circle r="4" fill="#d9a23a"/></g>`;
  }
  s += `<g filter="url(#lapis)" stroke="#3b2a1e" stroke-width="1.6">${fl}</g>`;
  return s;
}
// camada final: papel envelhecido + manchas + vinheta (por cima de tudo)
function acabamento() {
  return `<rect width="1920" height="1080" filter="url(#manchas)" opacity="0.18"/><rect width="1920" height="1080" filter="url(#papelV)"/><rect width="1920" height="1080" fill="url(#vinheta)"/><rect width="1920" height="1080" fill="#f0c890" opacity="0.07"/>`;
}
