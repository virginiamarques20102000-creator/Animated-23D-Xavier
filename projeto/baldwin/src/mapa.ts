
// ---------------- o mapa animado do Levante no século XII (pergaminho) ----------------
type LL = [number, number];
const COSTA: LL[] = [[26, 30.9], [29.0, 30.95], [29.9, 31.2], [30.5, 31.45], [31.0, 31.6], [31.8, 31.52], [32.3, 31.27], [32.9, 31.1], [33.6, 31.15], [34.2, 31.3], [34.46, 31.52], [34.57, 31.67], [34.66, 31.82], [34.75, 32.05], [34.86, 32.42], [34.92, 32.72],
  [34.98, 32.86], [35.08, 32.93], [35.1, 33.1], [35.2, 33.27], [35.37, 33.56], [35.48, 33.9], [35.65, 34.2], [35.84, 34.44], [35.92, 34.9], [35.78, 35.5], [35.92, 35.92], [36.12, 36.25], [36.6, 36.85], [40, 37.2], [40, 26], [26, 26]];
const REINOS: Record<string, { pol: LL[]; cor: string; nome: string; rot: LL }> = {
  jerusalem: { pol: [[34.2, 31.3], [34.46, 31.52], [34.57, 31.67], [34.66, 31.82], [34.75, 32.05], [34.86, 32.42], [34.92, 32.72], [35.08, 32.93], [35.2, 33.27], [35.37, 33.56], [35.48, 33.9], [36.1, 33.9], [35.85, 33.3], [35.7, 32.7], [36.0, 32.0], [35.95, 30.6], [35.0, 29.5], [34.3, 30.5]], cor: "#d9c27a", nome: "KINGDOM OF JERUSALEM", rot: [35.15, 31.25] },
  tripoli: { pol: [[35.48, 33.9], [35.65, 34.2], [35.84, 34.44], [35.92, 34.9], [36.4, 34.75], [36.1, 33.9]], cor: "#b8a8d0", nome: "TRIPOLI", rot: [35.95, 34.4] },
  egito: { pol: [[26, 30.9], [29.0, 30.95], [29.9, 31.2], [30.5, 31.45], [31.0, 31.6], [31.8, 31.52], [32.3, 31.27], [32.9, 31.1], [33.6, 31.15], [34.2, 31.3], [34.3, 30.5], [35.0, 29.5], [35.0, 26], [26, 26]], cor: "#7aa86a", nome: "EGYPT", rot: [31.6, 29.6] },
  siria: { pol: [[36.1, 33.9], [36.4, 34.75], [35.92, 34.9], [35.78, 35.5], [35.92, 35.92], [36.12, 36.25], [36.6, 36.85], [40, 37.2], [40, 26], [35.0, 26], [35.0, 29.5], [35.95, 30.6], [36.0, 32.0], [35.7, 32.7], [35.85, 33.3]], cor: "#6a9a7a", nome: "SYRIA", rot: [37.4, 33.6] },
};
const CIDADES: Record<string, LL> = { jerusalem: [35.23, 31.78], ascalon: [34.57, 31.66], gaza: [34.46, 31.5], ramla: [34.87, 31.93], montgisard: [34.92, 31.86], cairo: [31.24, 30.04], damascus: [36.3, 33.51], acre: [35.07, 32.93], tyre: [35.2, 33.27],
  hattin: [35.45, 32.8], marjayyun: [35.6, 33.36], kerak: [35.7, 31.18], darum: [34.3, 31.4], alexandria: [29.9, 31.2], tripoli: [35.84, 34.43], aleppo: [37.16, 36.2], tiberias: [35.53, 32.79], jaffa: [34.75, 32.05], ibelin: [34.75, 31.8], lydda: [34.89, 31.95] };
const VIKING_COR = "#8a1a1a";
type EstadoMapa = { cx: number; cy: number; zoom: number; reinos?: Record<string, { cor?: string; a?: number; brilho?: number; vk?: number }>; rotulos?: number; setas?: { de: LL; para: LL; t0: number; dur: number; cor?: string; curva?: number }[];
  cidades?: { n: string; t0: number; fogo?: number; rotulo?: string }[]; titulo?: string; tt?: number; danelaw?: number; barcos?: { de: LL; para: LL; t0: number; dur: number; cor?: string; n?: number }[] };
let PERG: HTMLCanvasElement | null = null;
const pergaminho = () => { if (PERG) return PERG; const c = document.createElement("canvas"); c.width = VW; c.height = VH; const g = c.getContext("2d")!; const gr = g.createRadialGradient(VW / 2, VH / 2, 100, VW / 2, VH / 2, VW * 0.7);
  gr.addColorStop(0, "#e8d8b0"); gr.addColorStop(0.7, "#d4bc8a"); gr.addColorStop(1, "#a08050"); g.fillStyle = gr; g.fillRect(0, 0, VW, VH); const r = rng(11);
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${90 + r() * 60},${60 + r() * 40},${30 + r() * 20},${r() * 0.06})`; g.fillRect(r() * VW, r() * VH, 2 + r() * 6, 2 + r() * 6); }
  for (let i = 0; i < 40; i++) { const x = r() * VW, y = r() * VH, rr = 30 + r() * 140; const s = g.createRadialGradient(x, y, 0, x, y, rr); s.addColorStop(0, "rgba(120,80,40,0.10)"); s.addColorStop(1, "rgba(120,80,40,0)"); g.fillStyle = s; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  PERG = c; return c; };
const proj = (e: EstadoMapa) => { const k = 210 * e.zoom, cl = Math.cos((31 * Math.PI) / 180); return (p: LL): [number, number] => [VW / 2 + (p[0] - e.cx) * cl * k, VH / 2 - (p[1] - e.cy) * k]; };
const caminho = (g: Ctx2, pts: [number, number][]) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); };
const drawMapa = (g: Ctx2, t: number, e: EstadoMapa) => {
  const pr = proj(e), C = COSTA.map(pr);
  g.drawImage(pergaminho(), 0, 0);
  g.fillStyle = "rgba(70,110,140,0.22)"; g.fillRect(0, 0, VW, VH);
  // mar: linhas de onda à moda dos mapas antigos
  g.save(); g.strokeStyle = "rgba(70,90,110,0.22)"; g.lineWidth = 1.6; for (let y = 20; y < VH; y += 26) { g.beginPath(); for (let x = 0; x <= VW; x += 12) { const yy = y + Math.sin(x * 0.03 + y + t * 0.8) * 3; x ? g.lineTo(x, yy) : g.moveTo(x, yy); } g.stroke(); } g.restore();
  // sombra da costa
  g.save(); g.shadowColor = "rgba(60,40,20,0.45)"; g.shadowBlur = 24; caminho(g, C); g.fillStyle = "#e2cf9e"; g.fill(); g.restore();
  // reinos
  g.save(); caminho(g, C); g.clip();
  for (const [k, R] of Object.entries(REINOS)) { const st = e.reinos?.[k] ?? {}, a = st.a ?? 0.55, vkk = clamp(st.vk ?? 0); if (a <= 0) continue; caminho(g, R.pol.map(pr)); g.fillStyle = vkk > 0 ? mixc(st.cor ?? R.cor, VIKING_COR, vkk) : (st.cor ?? R.cor); g.globalAlpha = a; g.fill();
    if (st.brilho) { g.globalAlpha = st.brilho * (0.5 + 0.5 * Math.sin(t * 5)); g.fillStyle = "#fff4c8"; g.fill(); } g.globalAlpha = 1; g.strokeStyle = "rgba(60,30,20,0.6)"; g.lineWidth = 3; g.setLineDash([10, 8]); g.stroke(); g.setLineDash([]); }
  if (e.danelaw) { const dl: LL[] = [[-3.0, 53.38], [-2.0, 52.6], [-1.8, 52.2], [-1.0, 51.95], [-0.4, 51.85], [0.0, 51.55], [1.5, 51.5], [3, 51.5], [3, 57], [-3, 57]]; caminho(g, dl.map(pr)); g.globalAlpha = 0.5 * clamp(e.danelaw); g.fillStyle = VIKING_COR; g.fill();
    g.globalAlpha = clamp(e.danelaw); g.strokeStyle = "#5a0a0a"; g.lineWidth = 6; g.stroke(); g.globalAlpha = 1; }
  g.restore();
  // Jordão, Mar da Galileia, Mar Morto e o Nilo
  g.save(); g.strokeStyle = "rgba(70,110,140,0.75)"; g.lineWidth = 3.5 * Math.min(1.6, e.zoom); g.lineJoin = "round"; const rio = (pts: LL[]) => { g.beginPath(); pts.map(pr).forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke(); };
  rio([[35.59, 32.72], [35.57, 32.4], [35.55, 32.0], [35.55, 31.78]]); rio([[31.23, 25], [31.3, 27.5], [31.0, 29.0], [31.24, 30.04], [31.1, 30.5], [30.6, 31.3]]); rio([[31.24, 30.04], [31.5, 30.6], [31.8, 31.45]]);
  for (const pol of [[[35.47, 31.76], [35.58, 31.76], [35.6, 31.4], [35.55, 31.08], [35.42, 31.12], [35.4, 31.5]], [[35.53, 32.89], [35.64, 32.88], [35.65, 32.75], [35.58, 32.7], [35.52, 32.78]]] as LL[][]) { caminho(g, pol.map(pr)); g.fillStyle = "rgba(90,130,160,0.85)"; g.fill(); g.lineWidth = 2; g.stroke(); }
  g.restore();
  // contorno da costa em tinta
  caminho(g, C); g.strokeStyle = "#3a2414"; g.lineWidth = 3.2 * Math.min(1.6, e.zoom); g.lineJoin = "round"; g.stroke();
  // rótulos dos reinos
  if (e.rotulos) { g.save(); g.textAlign = "center"; g.textBaseline = "middle"; for (const [k, R] of Object.entries(REINOS)) { const [x, y] = pr(R.rot), a = clamp(e.rotulos);
      g.globalAlpha = a; g.font = `bold ${Math.round(34 * Math.min(1.8, e.zoom))}px "DejaVu Serif", serif`; g.lineWidth = 7; g.strokeStyle = "rgba(240,228,196,0.9)"; g.strokeText(R.nome, x, y); g.fillStyle = "#3a1a10"; g.fillText(R.nome, x, y); } g.restore(); }
  if (e.danelaw) { const [x, y] = pr([-0.6, 53.6]); g.save(); g.globalAlpha = clamp(e.danelaw * 1.5 - 0.5); g.textAlign = "center"; g.font = `bold ${Math.round(64 * Math.min(1.6, e.zoom))}px "DejaVu Serif", serif`; g.lineWidth = 10; g.strokeStyle = "rgba(30,6,6,0.85)"; g.strokeText("THE DANELAW", x, y); g.fillStyle = "#f4e0c0"; g.fillText("THE DANELAW", x, y); g.restore(); }
  // setas animadas (tracejado que avança, ponta de seta)
  for (const s of e.setas ?? []) { const k = clamp((t - s.t0) / s.dur); if (k <= 0) continue; const [ax, ay] = pr(s.de), [bx, by] = pr(s.para), cv = s.curva ?? 0.25, mx = (ax + bx) / 2 - (by - ay) * cv, my = (ay + by) / 2 + (bx - ax) * cv;
    const Q = (u: number): [number, number] => [(1 - u) * (1 - u) * ax + 2 * (1 - u) * u * mx + u * u * bx, (1 - u) * (1 - u) * ay + 2 * (1 - u) * u * my + u * u * by];
    g.save(); g.strokeStyle = s.cor ?? VIKING_COR; g.lineWidth = 9; g.lineCap = "round"; g.setLineDash([22, 14]); g.lineDashOffset = -t * 40; g.beginPath(); for (let i = 0; i <= 40; i++) { const p = Q((i / 40) * k); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke(); g.setLineDash([]);
    const p1 = Q(k), p0 = Q(Math.max(0, k - 0.02)), an = Math.atan2(p1[1] - p0[1], p1[0] - p0[0]); g.translate(p1[0], p1[1]); g.rotate(an); g.fillStyle = s.cor ?? VIKING_COR; g.beginPath(); g.moveTo(22, 0); g.lineTo(-12, -16); g.lineTo(-12, 16); g.closePath(); g.fill(); g.strokeStyle = "#2a0a0a"; g.lineWidth = 2.5; g.stroke(); g.restore(); }
  // exércitos em marcha: estandarte com a cor do lado (cruz de Jerusalém ou águia de Saladino)
  for (const b of e.barcos ?? []) { const k = clamp((t - b.t0) / b.dur); if (k <= 0) continue; const [ax, ay] = pr(b.de), [bx, by] = pr(b.para), x = lerp(ax, bx, smooth(k)), y = lerp(ay, by, smooth(k)), s = 1.2 * Math.min(1.5, e.zoom), cr = (b as any).cor ?? "#e8c040", n = (b as any).n ?? 3;
    g.save(); g.translate(x, y); g.scale(s, s); for (let i = 0; i < n; i++) { const ox = (i - (n - 1) / 2) * 14, oy = Math.abs(i - (n - 1) / 2) * 5 + Math.sin(t * 9 + i) * 1.5; g.fillStyle = "#2a1408"; g.beginPath(); g.ellipse(ox, oy + 2, 6, 3, 0, 0, 7); g.fill(); }
    g.strokeStyle = "#2a1408"; g.lineWidth = 3; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -46); g.stroke(); g.fillStyle = cr; g.beginPath(); g.moveTo(0, -46); g.lineTo(30, -40); g.lineTo(26, -30); g.lineTo(0, -26); g.closePath(); g.fill(); g.lineWidth = 2; g.stroke();
    if (cr === "#f4efe2") { g.fillStyle = "#d8a83a"; g.fillRect(11, -42, 4, 13); g.fillRect(7, -37, 12, 4); } g.restore(); }
  // cidades
  for (const c of e.cidades ?? []) { const k = clamp((t - c.t0) / 0.4); if (k <= 0) continue; const [x, y] = pr(CIDADES[c.n]);
    if (c.fogo && t > c.fogo) { const a = clamp((t - c.fogo) / 0.5); glow(g, x, y - 10, 70, "rgba(255,120,30,0.9)", 0.6 * a); for (let i = 0; i < 5; i++) { const ph = (t * 1.4 + i / 5) % 1; puff(g, x + Math.sin(i * 2 + t) * 8 + ph * 14, y - 20 - ph * 70, 10 + ph * 22, [50, 40, 36], 0.55 * (1 - ph) * a); }
      g.fillStyle = "#ff8a2a"; g.beginPath(); g.ellipse(x, y - 8, 9 * a, 16 * a, 0, 0, 7); g.fill(); g.fillStyle = "#fff0a0"; g.beginPath(); g.ellipse(x, y - 4, 4 * a, 8 * a, 0, 0, 7); g.fill(); }
    g.save(); g.globalAlpha = k; g.fillStyle = "#2a1408"; g.beginPath(); g.arc(x, y, 9 * (0.6 + 0.4 * easeOut(k)), 0, 7); g.fill(); g.fillStyle = "#f0e0b8"; g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill();
    const rot = c.rotulo ?? c.n.toUpperCase(); g.font = `bold ${Math.round(30 * Math.min(1.6, e.zoom))}px "DejaVu Serif", serif`; g.textAlign = "left"; g.textBaseline = "middle"; g.lineWidth = 7; g.strokeStyle = "rgba(240,228,196,0.95)"; g.strokeText(rot, x + 16, y); g.fillStyle = "#1a0a04"; g.fillText(rot, x + 16, y); g.restore(); }
  // rosa dos ventos e moldura
  g.save(); g.translate(VW - 150, VH - 150); g.rotate(Math.sin(t * 0.3) * 0.04); g.strokeStyle = "#3a2414"; g.fillStyle = "#3a2414"; g.lineWidth = 2.5; g.beginPath(); g.arc(0, 0, 56, 0, 7); g.stroke();
  for (let i = 0; i < 4; i++) { g.rotate(Math.PI / 2); g.beginPath(); g.moveTo(0, -78); g.lineTo(11, 0); g.lineTo(-11, 0); g.closePath(); g.fill(); } g.font = 'bold 28px "DejaVu Serif", serif'; g.textAlign = "center"; g.rotate(0); g.fillText("N", 0, -92); g.restore();
  g.strokeStyle = "#3a2414"; g.lineWidth = 6; g.strokeRect(26, 26, VW - 52, VH - 52); g.lineWidth = 2; g.strokeRect(40, 40, VW - 80, VH - 80);
  if (e.titulo) bigText(g, e.titulo, t - (e.tt ?? 0), 99, VH * 0.12, 70, "#f4ead6");
};
