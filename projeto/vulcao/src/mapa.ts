// ---------------- o mapa: a Europa e a Itália de 880–904 num velino escuro, tinta dourada e tinta de sangue ----------------
// (estilo novo do canal para este vídeo: fundo quase negro, regiões em tons de vinho e ocre, rotas em tinta vermelha que escorre,
//  cidades como selos de cera com chama de vela, montanhas desenhadas a pena, luz de vela tremendo por cima)
type LL = [number, number];
const TERRA: LL[] = [[-7, 56], [-7, 43.6], [-1.8, 43.4], [-1.2, 46.2], [-2.2, 47.2], [-4.7, 48.4], [-1.6, 48.7], [-1.6, 49.6], [1.5, 50.1], [2.5, 51.1], [4.0, 51.9], [5.0, 53.2], [7.0, 53.5], [8.6, 53.9], [8.9, 56], [34, 56], [34, 46.6],
  [30.7, 46.5], [29.6, 45.2], [28.6, 44.2], [27.9, 43.2], [28.0, 42.0], [29.0, 41.1], [27.5, 40.9], [26.5, 40.4], [26.0, 40.8], [24.4, 40.9], [23.8, 40.4], [22.9, 40.6], [22.7, 40.0], [23.0, 39.0], [24.0, 38.2], [23.4, 38.0], [22.8, 37.6], [23.2, 36.5], [22.4, 36.5], [21.6, 37.4],
  [21.1, 38.3], [20.7, 38.8], [20.2, 39.6], [19.4, 40.4], [19.5, 41.0], [19.4, 41.8], [18.6, 42.4], [17.6, 43.0], [16.4, 43.5], [15.2, 44.3], [14.4, 45.3], [13.6, 45.1], [13.7, 45.7], [12.5, 45.4], [12.3, 44.8], [12.6, 44.0], [13.6, 43.5], [13.9, 42.8], [14.7, 42.1],
  [16.2, 41.9], [15.9, 41.5], [17.0, 41.1], [18.0, 40.6], [18.5, 40.1], [18.0, 39.9], [17.2, 40.4], [16.6, 39.7], [17.1, 39.0], [16.6, 38.4], [16.1, 38.0], [15.6, 38.2], [15.8, 39.0], [15.6, 40.0], [14.9, 40.2], [14.0, 40.8], [13.0, 41.25], [12.2, 41.8], [11.1, 42.4],
  [10.5, 42.9], [10.2, 43.9], [8.9, 44.4], [7.5, 43.8], [6.0, 43.1], [4.7, 43.4], [3.1, 43.0], [3.2, 41.9], [0.9, 41.0], [-0.3, 39.5], [0.2, 38.7], [-2.0, 36.7], [-5.6, 36.0], [-7, 36.5]];
const ILHAS: LL[][] = [[[12.4, 37.8], [13.3, 38.2], [15.6, 38.3], [15.1, 37.0], [14.3, 37.0], [12.6, 37.6]], [[8.4, 39.0], [9.6, 39.1], [9.8, 40.9], [9.2, 41.3], [8.2, 40.9], [8.4, 39.9]], [[8.6, 41.4], [9.4, 41.4], [9.5, 42.9], [9.3, 43.0], [8.6, 42.3]],
  [[-5.7, 50.0], [1.4, 51.1], [1.8, 52.6], [0.3, 53.6], [-3, 53.6], [-5.3, 51.7]], [[23.5, 35.3], [26.3, 35.1], [25.8, 35.4], [24.0, 35.6]]];
const REINOS: Record<string, { pol: LL[]; cor: string; nome: string; rot: LL }> = {
  papal: { pol: [[10.9, 42.4], [11.8, 43.1], [12.3, 44.3], [12.6, 44.6], [13.6, 43.6], [13.2, 42.9], [12.4, 42.6], [12.8, 42.2], [13.4, 41.4], [12.2, 41.7]], cor: "#c9a24a", nome: "PAPAL LANDS", rot: [11.95, 42.35] },
  spoleto: { pol: [[12.4, 42.6], [13.2, 42.9], [13.6, 43.6], [14.4, 42.3], [14.0, 41.6], [13.4, 41.4], [12.8, 42.2]], cor: "#a81e22", nome: "SPOLETO", rot: [13.55, 42.5] },
  italia: { pol: [[7.0, 43.7], [6.9, 46.5], [10.5, 46.8], [13.7, 46.5], [13.6, 45.7], [12.4, 45.3], [12.3, 44.3], [11.8, 43.1], [10.9, 42.4], [10.4, 43.4], [8.9, 44.4], [7.6, 43.8]], cor: "#7a6a9a", nome: "KINGDOM OF ITALY", rot: [9.9, 45.3] },
  benevento: { pol: [[14.0, 41.6], [14.4, 42.3], [16.2, 41.9], [17.0, 41.1], [16.2, 40.4], [15.6, 40.0], [14.9, 40.2], [14.0, 40.8], [13.4, 41.4]], cor: "#6a8a5a", nome: "BENEVENTO", rot: [15.1, 41.1] },
  bizancio: { pol: [[15.6, 40.0], [16.2, 40.4], [17.0, 41.1], [18.5, 40.1], [17.1, 39.0], [16.6, 38.4], [15.6, 38.2], [12.4, 37.8], [12.6, 37.6], [14.3, 37.0], [15.1, 37.0], [15.6, 38.3]], cor: "#5a7a8a", nome: "BYZANTINES", rot: [16.6, 39.4] },
  bizancio2: { pol: [[19.5, 41.0], [21, 41.0], [23.5, 41.2], [26.0, 41.5], [28, 42], [29, 41.1], [26, 40.8], [24.4, 40.9], [22.9, 40.6], [22.7, 40.0], [23.0, 39.0], [24.0, 38.2], [23.4, 38.0], [22.8, 37.6], [23.2, 36.5], [22.4, 36.5], [21.6, 37.4], [21.1, 38.3], [20.7, 38.8], [20.2, 39.6], [19.4, 40.4]], cor: "#5a7a8a", nome: "BYZANTIUM", rot: [22.0, 39.2] },
  leste: { pol: [[6, 47.3], [6, 54], [16.5, 54], [17, 48.2], [16.2, 46.4], [13.7, 46.5], [10.5, 46.8], [6.9, 46.5]], cor: "#3a5a8a", nome: "EAST FRANCIA", rot: [11.0, 50.2] },
  oeste: { pol: [[-4.7, 48.4], [-2.2, 47.2], [-1.2, 46.2], [-1.8, 43.4], [3.1, 43.0], [4.7, 43.4], [6.0, 43.1], [7.5, 43.8], [7.0, 43.7], [6.9, 46.5], [6, 47.3], [6, 51.5], [2.5, 51.1], [1.5, 50.1], [-1.6, 49.6], [-1.6, 48.7]], cor: "#8a6a3a", nome: "WEST FRANCIA", rot: [2.2, 47.0] },
  bulgaria: { pol: [[19.6, 42.6], [21, 45.6], [23, 46.8], [29.6, 45.2], [28.6, 44.2], [27.9, 43.2], [28, 42], [26.0, 41.5], [23.5, 41.2], [21, 41.0], [20.2, 41.7]], cor: "#4a7a4a", nome: "BULGARIA", rot: [24.6, 43.6] },
};
const CIDADES: Record<string, LL> = { rome: [12.48, 41.9], porto: [12.25, 41.78], spoleto: [12.73, 42.73], pliska: [26.9, 43.38], regensburg: [12.1, 49.0], carinthia: [14.3, 46.6], pavia: [9.16, 45.19], constantinople: [28.97, 41.0], aachen: [6.08, 50.78], ravenna: [12.2, 44.4], benevento: [14.78, 41.13], camerino: [13.07, 43.14] };
const MONTES: LL[][] = [[[6.9, 45.2], [7.6, 45.9], [8.8, 46.3], [10.2, 46.4], [11.8, 46.6], [13.2, 46.6], [14.6, 46.7], [16, 47.2]], [[8.6, 44.5], [10.0, 44.2], [11.4, 43.8], [12.4, 43.4], [13.1, 42.7], [13.9, 42.0], [14.8, 41.3], [15.6, 40.6], [16.0, 39.8], [16.2, 39.1]], [[19.0, 44.0], [20.5, 43.0], [22.5, 42.6], [24.5, 42.7], [26.0, 42.8]]];
type EstadoMapa = { cx: number; cy: number; zoom: number; reinos?: Record<string, { cor?: string; a?: number; brilho?: number; vk?: number }>; rotulos?: number; setas?: { de: LL; para: LL; t0: number; dur: number; cor?: string; curva?: number }[];
  cidades?: { n: string; t0: number; fogo?: number; rotulo?: string; sangue?: number }[]; titulo?: string; tt?: number; danelaw?: number; barcos?: { de: LL; para: LL; t0: number; dur: number; cor?: string; n?: number }[] };
let VEL: HTMLCanvasElement | null = null;
const velino = () => { if (VEL) return VEL; const c = document.createElement("canvas"); c.width = VW; c.height = VH; const g = c.getContext("2d")!; const gr = g.createRadialGradient(VW / 2, VH / 2, 80, VW / 2, VH / 2, VW * 0.72);
  gr.addColorStop(0, "#3a2c1e"); gr.addColorStop(0.65, "#261a10"); gr.addColorStop(1, "#0e0806"); g.fillStyle = gr; g.fillRect(0, 0, VW, VH); const r = rng(897);
  for (let i = 0; i < 12000; i++) { g.fillStyle = `rgba(${120 + r() * 80},${90 + r() * 50},${50 + r() * 30},${r() * 0.05})`; g.fillRect(r() * VW, r() * VH, 1 + r() * 5, 1 + r() * 5); }
  for (let i = 0; i < 30; i++) { const x = r() * VW, y = r() * VH, rr = 40 + r() * 160; const s = g.createRadialGradient(x, y, 0, x, y, rr); s.addColorStop(0, "rgba(10,4,2,0.22)"); s.addColorStop(1, "rgba(10,4,2,0)"); g.fillStyle = s; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  g.strokeStyle = "rgba(201,162,74,0.35)"; g.lineWidth = 3; g.strokeRect(34, 34, VW - 68, VH - 68); g.lineWidth = 1; g.strokeRect(46, 46, VW - 92, VH - 92); VEL = c; return c; };
const proj = (e: EstadoMapa) => { const k = 118 * e.zoom, cl = Math.cos((43 * Math.PI) / 180); return (p: LL): [number, number] => [VW / 2 + (p[0] - e.cx) * cl * k, VH / 2 - (p[1] - e.cy) * k]; };
const caminho = (g: Ctx2, pts: [number, number][]) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); };
const rotulo = (g: Ctx2, txt: string, x: number, y: number, tam: number, cor0 = "#ead6a0", a = 1) => { g.save(); g.globalAlpha = a; g.font = `bold ${tam}px "DejaVu Serif", serif`; g.textAlign = "center"; g.textBaseline = "middle"; (g as any).letterSpacing = `${tam * 0.18}px`;
  g.lineWidth = tam * 0.22; g.strokeStyle = "rgba(14,8,4,0.85)"; g.strokeText(txt, x, y); g.fillStyle = cor0; g.fillText(txt, x, y); g.restore(); };
const drawMapa = (g: Ctx2, t: number, e: EstadoMapa) => {
  const pr = proj(e), T0 = TERRA.map(pr), IL = ILHAS.map((p) => p.map(pr));
  g.drawImage(velino(), 0, 0);
  // mar: escuro, quase negro-azulado, com hachuras de pena
  g.save(); g.fillStyle = "rgba(8,14,22,0.72)"; g.fillRect(0, 0, VW, VH); g.restore();
  g.save(); g.strokeStyle = "rgba(150,170,190,0.07)"; g.lineWidth = 1.2; for (let y = 10; y < VH; y += 18) { g.beginPath(); for (let x = 0; x <= VW; x += 14) { const yy = y + Math.sin(x * 0.025 + y * 0.3 + t * 0.4) * 3; x ? g.lineTo(x, yy) : g.moveTo(x, yy); } g.stroke(); } g.restore();
  // terra
  const terra = () => { caminho(g, T0); IL.forEach((p) => { p.forEach((q, i) => (i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]))); g.closePath(); }); };
  g.save(); terra(); g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 30; g.fillStyle = "#a08460"; g.fill("evenodd"); g.restore();
  g.save(); terra(); g.clip("evenodd"); const r = rng(43); for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${150 + r() * 60},${110 + r() * 40},${60 + r() * 30},${r() * 0.12})`; g.fillRect(r() * VW, r() * VH, 2 + r() * 5, 2 + r() * 5); }
    for (const [k, R] of Object.entries(REINOS)) { const st = e.reinos?.[k]; const a = st?.a ?? 0.22, br = st?.brilho ?? 0; caminho(g, R.pol.map(pr)); g.fillStyle = st?.cor ?? R.cor; g.globalAlpha = Math.min(0.85, a + br * 0.45 * (0.85 + 0.15 * Math.sin(t * 3))); g.fill(); g.globalAlpha = 1;
      if (st?.vk) { g.save(); caminho(g, R.pol.map(pr)); g.clip(); g.strokeStyle = `rgba(10,2,2,${0.55 * st.vk})`; g.lineWidth = 3; for (let x = -VH; x < VW; x += 12) { g.beginPath(); g.moveTo(x + (t * 20) % 12, 0); g.lineTo(x + VH + (t * 20) % 12, VH); g.stroke(); } g.restore(); }
      if (br > 0) { g.save(); caminho(g, R.pol.map(pr)); g.strokeStyle = `rgba(255,210,120,${0.7 * br})`; g.lineWidth = 4; g.shadowColor = "rgba(255,190,90,0.9)"; g.shadowBlur = 24; g.stroke(); g.restore(); } }
    // montanhas a pena
    g.strokeStyle = "rgba(30,18,10,0.7)"; g.fillStyle = "rgba(200,170,110,0.25)"; g.lineWidth = 1.6; for (const m of MONTES) for (let i = 0; i < m.length - 1; i++) for (let k = 0; k < 4; k++) { const u = k / 4, p = pr([m[i][0] + (m[i + 1][0] - m[i][0]) * u, m[i][1] + (m[i + 1][1] - m[i][1]) * u]), s = 9 * e.zoom;
      g.beginPath(); g.moveTo(p[0] - s, p[1] + s * 0.5); g.lineTo(p[0], p[1] - s * 0.8); g.lineTo(p[0] + s, p[1] + s * 0.5); g.fill(); g.stroke(); }
  g.restore();
  // costa em tinta dourada
  g.save(); terra(); g.strokeStyle = "rgba(201,162,74,0.85)"; g.lineWidth = 2.4; g.shadowColor = "rgba(255,200,100,0.5)"; g.shadowBlur = 8; g.stroke(); g.restore();
  g.save(); terra(); g.strokeStyle = "rgba(201,162,74,0.18)"; g.lineWidth = 12; g.stroke(); g.restore();
  // rótulos dos reinos
  if (e.rotulos ?? 1) for (const [k, R] of Object.entries(REINOS)) { const [x, y] = pr(R.rot); if (x < 60 || x > VW - 60 || y < 60 || y > VH - 60) continue; const br = e.reinos?.[k]?.brilho ?? 0; rotulo(g, R.nome, x, y, Math.max(15, 21 * Math.sqrt(e.zoom)), br > 0 ? "#fff0c8" : "#d8c090", (e.rotulos ?? 1) * (0.75 + br * 0.25)); }
  // rotas em tinta vermelha que escorre
  for (const s of e.setas ?? []) { const k = clamp((t - s.t0) / s.dur); if (k <= 0) continue; const a = pr(s.de), b = pr(s.para), cv = s.curva ?? 0.18, mx = (a[0] + b[0]) / 2 - (b[1] - a[1]) * cv, my = (a[1] + b[1]) / 2 + (b[0] - a[0]) * cv;
    const P2 = (u: number): [number, number] => [(1 - u) * (1 - u) * a[0] + 2 * (1 - u) * u * mx + u * u * b[0], (1 - u) * (1 - u) * a[1] + 2 * (1 - u) * u * my + u * u * b[1]], cor0 = s.cor ?? "#b01818";
    g.save(); g.strokeStyle = cor0; g.lineWidth = 7; g.lineCap = "round"; g.shadowColor = "rgba(0,0,0,0.7)"; g.shadowBlur = 6; g.beginPath(); for (let i = 0; i <= 60; i++) { const p = P2((i / 60) * k); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke();
    for (let i = 1; i < 8; i++) { const u = (i / 8) * k, p = P2(u), dr = 6 + 14 * hash(i + s.t0) * clamp((t - s.t0 - s.dur * u) / 2); g.fillStyle = cor0; g.beginPath(); g.ellipse(p[0] + 2, p[1] + dr / 2, 2.2, dr / 2 + 2, 0, 0, 7); g.fill(); }
    const p = P2(k), q = P2(Math.max(0, k - 0.03)), an = Math.atan2(p[1] - q[1], p[0] - q[0]); g.translate(p[0], p[1]); g.rotate(an); g.fillStyle = cor0; g.beginPath(); g.moveTo(16, 0); g.lineTo(-10, -12); g.lineTo(-10, 12); g.closePath(); g.fill(); g.restore(); }
  // cidades: selo de cera com uma chama
  for (const c of e.cidades ?? []) { const k = clamp((t - c.t0) / 0.5); if (k <= 0) continue; const [x, y] = pr(CIDADES[c.n]);
    if (c.sangue !== undefined && t > c.sangue) { const kk = clamp((t - c.sangue) / 2.5); g.save(); g.fillStyle = "rgba(120,8,8,0.55)"; for (let i = 0; i < 9; i++) { const an = hash(i * 7.7) * 6.28, d = (20 + 50 * hash(i * 3.1)) * kk; g.beginPath(); g.arc(x + Math.cos(an) * d * 0.6, y + Math.sin(an) * d * 0.6, (10 + 26 * hash(i)) * kk, 0, 7); g.fill(); } g.restore(); }
    glow(g, x, y - 4, 46 * k, "rgba(255,180,80,0.9)", 0.5 * k * (0.8 + 0.2 * Math.sin(t * 9 + x)));
    g.save(); g.fillStyle = "#7a1010"; g.strokeStyle = "#2a0606"; g.lineWidth = 2; g.beginPath(); for (let i = 0; i < 14; i++) { const an = (i / 14) * 6.28, rr = (i % 2 ? 11 : 13) * k; g.lineTo(x + Math.cos(an) * rr, y + Math.sin(an) * rr); } g.closePath(); g.fill(); g.stroke();
    g.fillStyle = "#c9a24a"; g.beginPath(); g.arc(x, y, 4.5 * k, 0, 7); g.fill(); g.restore();
    if (c.fogo !== undefined && t > c.fogo) { g.save(); g.globalCompositeOperation = "lighter"; for (let i = 0; i < 6; i++) { const ph = (t * 1.3 + i / 6) % 1; g.fillStyle = `rgba(255,${120 + i * 15},40,${0.6 * (1 - ph)})`; g.beginPath(); g.arc(x + Math.sin(i * 2 + t * 4) * 6, y - 10 - ph * 34, 7 * (1 - ph) + 2, 0, 7); g.fill(); } g.restore(); }
    rotulo(g, (c.rotulo ?? c.n).toUpperCase(), x, y + 30, 22, "#f4e6c4", k); }
  // título num cartucho
  if (e.titulo) { const k = clamp(((e.tt !== undefined ? t - e.tt : 9)) / 0.6); g.save(); g.globalAlpha = k; g.fillStyle = "rgba(14,8,4,0.78)"; g.fillRect(VW / 2 - 420, 70, 840, 92); g.strokeStyle = "#c9a24a"; g.lineWidth = 2; g.strokeRect(VW / 2 - 420, 70, 840, 92); g.strokeRect(VW / 2 - 410, 80, 820, 72); g.restore(); rotulo(g, e.titulo, VW / 2, 116, 40, "#f0d89a", k); }
  // luz de vela tremendo e vinheta
  const fl = 0.85 + 0.1 * Math.sin(t * 7.3) + 0.05 * Math.sin(t * 13.1); glow(g, VW * 0.32, VH * 0.3, VW * 0.6, "rgba(255,170,80,0.5)", 0.16 * fl);
  const vg = g.createRadialGradient(VW / 2, VH / 2, VH * 0.35, VW / 2, VH / 2, VW * 0.62); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.75)"); g.fillStyle = vg; g.fillRect(0, 0, VW, VH);
};
