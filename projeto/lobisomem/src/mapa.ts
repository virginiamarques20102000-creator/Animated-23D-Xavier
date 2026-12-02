// ---------------- o mapa: Europa ocidental como uma XILOGRAVURA impressa (estilo novo do canal para "Werewolves") ----------------
// papel creme com fibras e manchas, mar em hachuras de buril, costa em tinta preta grossa com linhas d'água,
// florestas e montes em glifos de gravura, rastro de PEGADAS DE LOBO entre os lugares, cidades como castelinhos com carimbo vermelho,
// lua gravada no canto, título numa fita, leve desregistro do vermelho (como impressão de 1590)
type LL = [number, number];
const CONT: LL[] = [[-9.3, 43.2], [-8.0, 43.7], [-5.8, 43.6], [-4.0, 43.4], [-1.8, 43.4], [-1.3, 44.5], [-1.2, 45.8], [-2.2, 47.1], [-3.2, 47.6], [-4.4, 47.9], [-4.7, 48.4], [-3.5, 48.8], [-2.5, 48.6], [-1.6, 48.7], [-1.4, 49.1], [-1.9, 49.7],
  [-1.2, 49.65], [0.1, 49.4], [1.0, 49.9], [1.6, 50.2], [1.8, 50.9], [2.5, 51.1], [3.4, 51.4], [4.2, 52.0], [4.7, 52.9], [5.4, 53.3], [6.9, 53.5], [8.0, 53.6], [8.7, 53.9], [8.6, 55.3], [8.1, 56.6], [9.6, 57.5], [10.5, 57.6], [10.2, 56.6], [10.6, 56.1],
  [9.8, 55.0], [10.2, 54.4], [11.0, 54.0], [12.4, 54.4], [13.8, 54.1], [14.5, 53.9], [24, 54.5], [24, 46], [19.4, 42.0], [15.5, 44], [13.6, 45.6], [12.3, 45.3], [12.4, 44.2], [13.6, 43.5], [14.7, 42.1], [16.2, 41.9], [18.5, 40.1], [17, 39], [16.6, 38.4],
  [15.6, 38.2], [15.8, 39.8], [14.0, 40.8], [12.2, 41.8], [10.5, 42.9], [10.2, 43.9], [8.9, 44.4], [7.5, 43.8], [6.0, 43.1], [4.7, 43.4], [3.1, 43.0], [3.2, 41.9], [0.9, 41.0], [-0.3, 39.5], [0.2, 38.7], [-2.0, 36.7], [-5.6, 36.0], [-6.4, 36.9], [-8.9, 37.0], [-8.8, 40.1], [-8.9, 42.0]];
const ILHAS: LL[][] = [
  [[-5.7, 50.0], [-3.5, 50.3], [-1.0, 50.7], [1.4, 51.1], [1.7, 52.6], [0.3, 53.0], [0.2, 53.5], [-0.3, 54.0], [-1.3, 54.7], [-1.6, 55.6], [-2.6, 56.0], [-1.8, 57.5], [-3.4, 58.6], [-5.0, 58.6], [-5.7, 57.0], [-5.6, 55.7], [-4.9, 55.0], [-3.3, 54.9], [-3.4, 54.2], [-3.0, 53.4], [-4.6, 53.3], [-4.2, 52.3], [-5.2, 51.8], [-4.0, 51.6], [-3.0, 51.5], [-4.2, 51.2]],
  [[-6.0, 52.2], [-6.2, 53.3], [-6.0, 54.0], [-5.5, 54.6], [-6.2, 55.2], [-7.3, 55.4], [-8.3, 55.2], [-8.6, 54.3], [-10.0, 54.2], [-9.9, 53.4], [-9.5, 52.6], [-10.4, 52.1], [-9.8, 51.5], [-8.3, 51.7], [-7.0, 52.1]],
  [[8.4, 39.0], [9.6, 39.1], [9.8, 40.9], [9.2, 41.3], [8.2, 40.9], [8.4, 39.9]], [[8.6, 41.4], [9.4, 41.4], [9.5, 42.9], [9.3, 43.0], [8.6, 42.3]], [[12.4, 37.8], [13.3, 38.2], [15.6, 38.3], [15.1, 37.0], [14.3, 37.0], [12.6, 37.6]]];
const REGIOES: Record<string, { nome: string; rot: LL; r: number }> = {
  irlanda: { nome: "HIBERNIA", rot: [-8.0, 53.2], r: 1.9 }, inglaterra: { nome: "ANGLIA", rot: [-1.6, 52.4], r: 2.2 }, bretanha: { nome: "BRITANNIA MINOR", rot: [-3.0, 48.0], r: 1.3 },
  franca: { nome: "FRANCIA", rot: [1.6, 47.2], r: 2.8 }, auvergne: { nome: "ARVERNIA", rot: [3.0, 45.4], r: 1.1 }, borgonha: { nome: "BURGUNDIA", rot: [5.6, 46.9], r: 1.1 },
  imperio: { nome: "IMPERIUM", rot: [10.5, 50.6], r: 3.0 }, gasconha: { nome: "VASCONIA", rot: [-0.6, 44.0], r: 1.1 }, renania: { nome: "RHENUS", rot: [6.9, 50.6], r: 0.9 },
};
const CIDADES: Record<string, LL> = { meath: [-6.7, 53.6], ossory: [-7.25, 52.65], london: [-0.12, 51.5], gloucester: [-2.24, 51.86], tilbury: [0.36, 51.46], brittany: [-2.8, 48.1], paris: [2.35, 48.85], clermont: [3.08, 45.78],
  poligny: [5.7, 46.84], dole: [5.49, 47.09], bedburg: [6.57, 51.0], cologne: [6.96, 50.94], angers: [-0.55, 47.47], bordeaux: [-0.58, 44.84], landes: [-0.9, 44.2], brunswick: [10.52, 52.27], winchester: [-1.31, 51.06] };
type EstadoMapa = { cx: number; cy: number; zoom: number; rotulos?: number; regioes?: Record<string, number>; titulo?: string; tt?: number; lua?: number;
  cidades?: { n: string; t0: number; rotulo?: string; fogo?: number }[]; rastros?: { de: LL; para: LL; t0: number; dur: number; curva?: number }[]; lobos?: { p: LL; t0: number }[] };
let PAPEL: HTMLCanvasElement | null = null;
const papel = () => { if (PAPEL) return PAPEL; const c = document.createElement("canvas"); c.width = VW; c.height = VH; const g = c.getContext("2d")!; g.fillStyle = "#e6d8b8"; g.fillRect(0, 0, VW, VH); const r = rng(1589);
  for (let i = 0; i < 9000; i++) { g.strokeStyle = `rgba(${120 + r() * 60},${100 + r() * 40},${60 + r() * 30},${r() * 0.12})`; g.lineWidth = 0.6 + r(); g.beginPath(); const x = r() * VW, y = r() * VH; g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 16, y + (r() - 0.5) * 6); g.stroke(); }
  for (let i = 0; i < 40; i++) { const x = r() * VW, y = r() * VH, rr = 20 + r() * 120; const s = g.createRadialGradient(x, y, 0, x, y, rr); s.addColorStop(0, `rgba(150,110,50,${0.05 + r() * 0.08})`); s.addColorStop(0.8, "rgba(150,110,50,0.03)"); s.addColorStop(1, "rgba(150,110,50,0)"); g.fillStyle = s; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(110,70,30,${0.15 + r() * 0.25})`; g.beginPath(); g.arc(r() * VW, r() * VH, 0.8 + r() * 2.4, 0, 7); g.fill(); }
  const vg = g.createRadialGradient(VW / 2, VH / 2, VH * 0.4, VW / 2, VH / 2, VW * 0.7); vg.addColorStop(0, "rgba(90,60,20,0)"); vg.addColorStop(1, "rgba(90,60,20,0.45)"); g.fillStyle = vg; g.fillRect(0, 0, VW, VH);
  g.strokeStyle = "#1a1410"; g.lineWidth = 6; g.strokeRect(30, 30, VW - 60, VH - 60); g.lineWidth = 1.5; g.strokeRect(44, 44, VW - 88, VH - 88);
  for (let x = 44; x < VW - 44; x += 24) { g.fillStyle = ((x / 24) | 0) % 2 ? "#1a1410" : "#e6d8b8"; g.fillRect(x, 36, 24, 6); g.fillRect(x, VH - 42, 24, 6); } PAPEL = c; return c; };
const projM = (e: EstadoMapa) => { const k = 92 * e.zoom, cl = Math.cos((50 * Math.PI) / 180); return (p: LL): [number, number] => [VW / 2 + (p[0] - e.cx) * cl * k, VH / 2 - (p[1] - e.cy) * k]; };
const contorno = (g: Ctx2, pts: [number, number][], novo = true) => { if (novo) g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); };
const letra = (g: Ctx2, txt: string, x: number, y: number, tam: number, cor0 = "#1a1410", a = 1, it = false) => { g.save(); g.globalAlpha = a; g.font = `${it ? "italic " : ""}bold ${tam}px "DejaVu Serif", serif`; g.textAlign = "center"; g.textBaseline = "middle"; (g as any).letterSpacing = `${tam * 0.22}px`;
  g.lineWidth = tam * 0.28; g.strokeStyle = "rgba(230,216,184,0.9)"; g.strokeText(txt, x, y); g.fillStyle = cor0; g.fillText(txt, x, y); g.restore(); };
const pegada = (g: Ctx2, x: number, y: number, an: number, s: number, a: number) => { g.save(); g.translate(x, y); g.rotate(an + Math.PI / 2); g.globalAlpha = a; g.fillStyle = "#7a1410"; g.beginPath(); g.ellipse(0, 2 * s, 3.2 * s, 2.8 * s, 0, 0, 7); g.fill();
  for (const [dx, dy] of [[-3.4, -2.2], [-1.2, -4.4], [1.2, -4.4], [3.4, -2.2]]) { g.beginPath(); g.ellipse(dx * s, dy * s, 1.1 * s, 1.5 * s, 0, 0, 7); g.fill(); } g.restore(); };
const castelinho = (g: Ctx2, x: number, y: number, s: number) => { g.save(); g.translate(x, y); g.fillStyle = "#e6d8b8"; g.strokeStyle = "#1a1410"; g.lineWidth = 1.8; g.beginPath(); g.rect(-9 * s, -10 * s, 18 * s, 10 * s); g.fill(); g.stroke();
  for (const dx of [-9, 4]) { g.beginPath(); g.rect(dx * s, -18 * s, 5 * s, 8 * s); g.fill(); g.stroke(); } g.beginPath(); g.moveTo(-2 * s, -10 * s); g.lineTo(0, -22 * s); g.lineTo(2 * s, -10 * s); g.stroke(); g.fillStyle = "#1a1410"; g.fillRect(-2 * s, -6 * s, 4 * s, 6 * s); g.restore(); };
const loboGravura = (g: Ctx2, x: number, y: number, s: number, a: number) => { g.save(); g.translate(x, y); g.scale(s, s); g.globalAlpha = a; g.fillStyle = "#1a1410"; g.beginPath();
  g.moveTo(-30, 0); g.lineTo(-22, -14); g.lineTo(-6, -16); g.lineTo(10, -18); g.lineTo(18, -30); g.lineTo(20, -22); g.lineTo(26, -26); g.lineTo(24, -16); g.lineTo(34, -12); g.lineTo(26, -8); g.lineTo(18, -8); g.lineTo(16, 0); g.lineTo(18, 14); g.lineTo(13, 14); g.lineTo(10, 2); g.lineTo(-14, 2); g.lineTo(-18, 14); g.lineTo(-23, 14); g.lineTo(-22, 0); g.lineTo(-36, 8); g.lineTo(-40, 4); g.closePath(); g.fill();
  g.strokeStyle = "#e6d8b8"; g.lineWidth = 1; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(-18 + i * 6, -12); g.lineTo(-22 + i * 6, -2); g.stroke(); } g.restore(); };
const drawMapa = (g: Ctx2, t: number, e: EstadoMapa) => {
  const pr = projM(e), C0 = CONT.map(pr), IL = ILHAS.map((p) => p.map(pr)), s = Math.sqrt(e.zoom);
  g.drawImage(papel(), 0, 0);
  const terra = (novo = true) => { contorno(g, C0, novo); IL.forEach((p) => { p.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); }); };
  // mar: hachura horizontal de buril, mais densa longe da costa
  g.save(); g.beginPath(); g.rect(0, 0, VW, VH); terra(false); g.clip("evenodd"); g.strokeStyle = "rgba(26,20,16,0.55)"; g.lineWidth = 1.1; for (let y = 48; y < VH - 44; y += 7) { g.beginPath(); for (let x = 48; x <= VW - 44; x += 16) { const yy = y + Math.sin(x * 0.02 + y * 0.11) * 1.4; x > 48 ? g.lineTo(x, yy) : g.moveTo(x, yy); } g.stroke(); } g.restore();
  // linhas d'água acompanhando a costa (papel aparece perto da terra)
  g.save(); terra(); for (const [w, a] of [[34, 0.9], [22, 0.0], [14, 0.0]] as [number, number][]) { g.lineWidth = w; g.strokeStyle = `rgba(230,216,184,${a})`; g.stroke(); } g.lineWidth = 16; g.strokeStyle = "rgba(26,20,16,0.5)"; g.setLineDash([2, 5]); g.stroke(); g.setLineDash([]); g.restore();
  // terra: papel com pontilhado, florestas e montes em glifos
  g.save(); terra(); g.fillStyle = "#e9dcbc"; g.fill("evenodd"); g.clip("evenodd"); const r = rng(77); g.fillStyle = "rgba(26,20,16,0.18)"; for (let i = 0; i < 2600; i++) g.fillRect(r() * VW, r() * VH, 1.4, 1.4);
    const r2 = rng(13); for (let i = 0; i < 260; i++) { const p = pr([-10 + r2() * 26, 43 + r2() * 15]); if (r2() < 0.7) { const h = 9 * s; g.fillStyle = "#1a1410"; g.beginPath(); g.moveTo(p[0], p[1] - h); g.lineTo(p[0] - h * 0.45, p[1]); g.lineTo(p[0] + h * 0.45, p[1]); g.closePath(); g.fill(); g.fillRect(p[0] - 0.8, p[1], 1.6, 3 * s); }
      else { const h = 12 * s; g.strokeStyle = "#1a1410"; g.lineWidth = 1.4; g.beginPath(); g.moveTo(p[0] - h, p[1]); g.quadraticCurveTo(p[0] - h * 0.3, p[1] - h * 1.2, p[0], p[1] - h * 0.9); g.quadraticCurveTo(p[0] + h * 0.4, p[1] - h * 1.1, p[0] + h, p[1]); g.stroke(); for (let k = 0; k < 3; k++) { g.beginPath(); g.moveTo(p[0] + k * 3, p[1] - h * 0.7 + k * 2); g.lineTo(p[0] + k * 3 + 4, p[1] - 1); g.stroke(); } } }
  g.restore();
  g.save(); terra(); g.strokeStyle = "#1a1410"; g.lineWidth = 3.2; g.lineJoin = "round"; g.stroke(); g.restore();
  // regiões: rótulos em latim; destaque = hachura vermelha em volta
  for (const [k, R] of Object.entries(REGIOES)) { const [x, y] = pr(R.rot); if (x < 70 || x > VW - 70 || y < 70 || y > VH - 70) continue; const d = e.regioes?.[k] ?? 0;
    if (d > 0) { const rr = R.r * 92 * e.zoom * 0.55; g.save(); g.beginPath(); g.ellipse(x, y, rr * 1.2, rr * 0.8, 0, 0, 7); g.clip(); g.strokeStyle = `rgba(160,24,16,${0.4 * d})`; g.lineWidth = 2; for (let q = -rr * 3; q < rr * 3; q += 7) { g.beginPath(); g.moveTo(x + q, y - rr); g.lineTo(x + q + rr, y + rr); g.stroke(); } g.restore();
      g.save(); g.strokeStyle = `rgba(160,24,16,${0.9 * d})`; g.lineWidth = 3; g.setLineDash([10, 6]); g.beginPath(); g.ellipse(x, y, rr * 1.2, rr * 0.8, 0, 0, 7); g.stroke(); g.restore(); }
    letra(g, R.nome, x, y, Math.max(16, 22 * s), d > 0 ? "#8a1410" : "#1a1410", (e.rotulos ?? 1) * (0.7 + 0.3 * d), true); }
  // rastro de pegadas de lobo (vai aparecendo pegada por pegada)
  for (const q of e.rastros ?? []) { const a = pr(q.de), b = pr(q.para), cv = q.curva ?? 0.15, mx = (a[0] + b[0]) / 2 - (b[1] - a[1]) * cv, my = (a[1] + b[1]) / 2 + (b[0] - a[0]) * cv; const P2 = (u: number): [number, number] => [(1 - u) * (1 - u) * a[0] + 2 * (1 - u) * u * mx + u * u * b[0], (1 - u) * (1 - u) * a[1] + 2 * (1 - u) * u * my + u * u * b[1]];
    const L = Math.hypot(b[0] - a[0], b[1] - a[1]) * 1.1, n = Math.max(4, Math.floor(L / 26)); for (let i = 0; i < n; i++) { const u = (i + 0.5) / n, tu = q.t0 + q.dur * u; if (t < tu) break; const p = P2(u), p2 = P2(Math.min(1, u + 0.01)), an = Math.atan2(p2[1] - p[1], p2[0] - p[0]), side = i % 2 ? 1 : -1;
      pegada(g, p[0] - Math.sin(an) * 6 * side, p[1] + Math.cos(an) * 6 * side, an, 1.5 * s, clamp((t - tu) / 0.15) * 0.9); } }
  // lobos de gravura
  for (const w of e.lobos ?? []) { const k = clamp((t - w.t0) / 0.6); if (k <= 0) continue; const [x, y] = pr(w.p); loboGravura(g, x, y, 1.0 * s, k); }
  // cidades: castelinho + carimbo vermelho (com leve desregistro)
  for (const c of e.cidades ?? []) { const k = clamp((t - c.t0) / 0.35); if (k <= 0) continue; const [x, y] = pr(CIDADES[c.n]); const bump = 1 + 0.4 * Math.sin(Math.min(1, k) * Math.PI);
    castelinho(g, x, y, 1.1 * s); g.save(); g.globalAlpha = 0.85 * k; g.strokeStyle = "#a01810"; g.lineWidth = 3; g.beginPath(); g.arc(x + 1.5, y - 7 + 1, 22 * bump, 0, 7); g.stroke(); g.lineWidth = 1.2; g.beginPath(); g.arc(x + 1.5, y - 7 + 1, 17 * bump, 0, 7); g.stroke(); g.restore();
    if (c.fogo !== undefined && t > c.fogo) { g.save(); g.globalCompositeOperation = "multiply"; for (let i = 0; i < 7; i++) { const ph = (t * 1.1 + i / 7) % 1; g.fillStyle = `rgba(170,30,10,${0.7 * (1 - ph)})`; g.beginPath(); g.moveTo(x - 6 + Math.sin(i * 3) * 6, y - 20 - ph * 30); g.lineTo(x + Math.sin(i * 2 + t * 5) * 5, y - 36 - ph * 40); g.lineTo(x + 6 + Math.sin(i * 3) * 6, y - 20 - ph * 30); g.fill(); } g.restore(); }
    letra(g, (c.rotulo ?? c.n).toUpperCase(), x, y + 26, 20, "#1a1410", k); }
  // lua gravada (fase muda com o vídeo) e rosa dos ventos
  { const x = VW - 150, y = 150, R = 54, f = e.lua ?? 0.7; g.save(); g.fillStyle = "#e6d8b8"; g.strokeStyle = "#1a1410"; g.lineWidth = 2.4; g.beginPath(); g.arc(x, y, R, 0, 7); g.fill(); g.stroke(); g.beginPath(); g.arc(x, y, R, 0, 7); g.clip();
    g.fillStyle = "rgba(26,20,16,0.85)"; g.beginPath(); g.arc(x + R * 2 * f, y, R * 1.05, 0, 7); g.fill(); for (let i = 0; i < 6; i++) { g.strokeStyle = "rgba(26,20,16,0.4)"; g.beginPath(); g.arc(x - 18 + i * 6, y - 10 + (i % 3) * 12, 4 + (i % 2) * 3, 0, 7); g.stroke(); } g.restore();
    letra(g, "LUNA", x, y + R + 20, 15, "#1a1410", 0.9, true); }
  { const x = 150, y = VH - 150, R = 60; g.save(); g.translate(x, y); g.rotate(Math.sin(t * 0.2) * 0.05); g.strokeStyle = "#1a1410"; g.fillStyle = "#1a1410"; g.lineWidth = 1.5; g.beginPath(); g.arc(0, 0, R * 0.8, 0, 7); g.stroke();
    for (let i = 0; i < 8; i++) { const an = (i / 8) * 6.283, L = i % 2 ? R * 0.6 : R; g.beginPath(); g.moveTo(Math.cos(an) * L, Math.sin(an) * L); g.lineTo(Math.cos(an + 0.2) * 10, Math.sin(an + 0.2) * 10); g.lineTo(Math.cos(an - 0.2) * 10, Math.sin(an - 0.2) * 10); g.closePath(); i % 2 ? g.stroke() : g.fill(); } g.restore(); letra(g, "N", x, y - R - 16, 18); }
  // título numa fita
  if (e.titulo) { const k = clamp(((e.tt !== undefined ? t - e.tt : 9)) / 0.6), w = 520 + e.titulo.length * 10; g.save(); g.globalAlpha = k; g.fillStyle = "#e6d8b8"; g.strokeStyle = "#1a1410"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(VW / 2 - w / 2, 80); g.lineTo(VW / 2 + w / 2, 80); g.lineTo(VW / 2 + w / 2 + 30, 112); g.lineTo(VW / 2 + w / 2, 144); g.lineTo(VW / 2 - w / 2, 144); g.lineTo(VW / 2 - w / 2 - 30, 112); g.closePath(); g.fill(); g.stroke(); g.restore(); letra(g, e.titulo, VW / 2, 113, 30, "#1a1410", k); }
  // impressão: leve tremor de luz e grão
  const vg = g.createRadialGradient(VW / 2, VH / 2, VH * 0.45, VW / 2, VH / 2, VW * 0.7); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(30,18,8,0.35)"); g.fillStyle = vg; g.fillRect(0, 0, VW, VH);
};
