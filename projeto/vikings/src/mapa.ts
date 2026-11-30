
// ---------------- o mapa animado da Inglaterra do século IX (pergaminho) ----------------
type LL = [number, number];
const COSTA: LL[] = [[1.0, 51.5], [1.45, 51.38], [1.32, 51.12], [0.97, 50.91], [0.25, 50.73], [-0.79, 50.72], [-1.1, 50.78], [-1.4, 50.85], [-1.98, 50.7], [-2.45, 50.55], [-2.9, 50.72], [-3.4, 50.6], [-3.64, 50.22], [-4.14, 50.36],
  [-5.2, 49.96], [-5.71, 50.06], [-5.48, 50.21], [-4.94, 50.54], [-4.53, 51.02], [-4.12, 51.21], [-3.48, 51.2], [-3.1, 51.22], [-2.7, 51.5], [-2.4, 51.75], [-2.98, 51.55], [-3.17, 51.45], [-3.94, 51.6], [-4.3, 51.57], [-4.7, 51.67],
  [-5.3, 51.88], [-4.7, 52.1], [-4.08, 52.41], [-4.05, 52.72], [-4.77, 52.8], [-4.27, 53.14], [-4.6, 53.3], [-4.3, 53.42], [-4.12, 53.23], [-3.83, 53.33], [-3.1, 53.35], [-3.05, 53.45], [-3.0, 53.65], [-3.05, 53.82], [-2.9, 54.07],
  [-3.23, 54.1], [-3.64, 54.49], [-3.57, 54.65], [-3.2, 54.95], [-3.6, 54.98], [-4.05, 54.83], [-4.86, 54.64], [-5.05, 54.9], [-4.63, 55.46], [-4.9, 55.95], [-4.9, 56.6], [-2.0, 56.6], [-2.5, 56.0], [-2.13, 55.9], [-2.0, 55.77],
  [-1.71, 55.6], [-1.6, 55.39], [-1.42, 55.02], [-1.37, 54.9], [-1.18, 54.69], [-1.15, 54.63], [-0.61, 54.49], [-0.4, 54.28], [-0.08, 54.12], [-0.19, 54.08], [0.12, 53.58], [-0.3, 53.7], [0.1, 53.5], [0.34, 53.15], [0.2, 52.9],
  [0.4, 52.8], [0.49, 52.95], [1.3, 52.93], [1.73, 52.6], [1.75, 52.48], [1.68, 52.32], [1.6, 52.15], [1.35, 51.95], [1.28, 51.94], [1.15, 51.79], [0.7, 51.53]];
const REINOS: Record<string, { pol: LL[]; cor: string; nome: string; rot: LL }> = {
  nortumbria: { pol: [[-7, 57], [3, 57], [3, 53.62], [-0.3, 53.68], [-1.5, 53.45], [-2.0, 53.4], [-3.1, 53.38], [-7, 53.38]], cor: "#6a8ab8", nome: "NORTHUMBRIA", rot: [-1.6, 54.6] },
  mercia: { pol: [[-3.1, 53.38], [-2.0, 53.4], [-1.5, 53.45], [-0.3, 53.68], [0.6, 53.5], [0.35, 52.8], [0.1, 52.6], [0.0, 52.15], [0.4, 51.95], [-0.2, 51.7], [-1.0, 51.62], [-2.0, 51.65], [-2.7, 51.62], [-3.1, 52.0], [-3.0, 52.5]], cor: "#7aa86a", nome: "MERCIA", rot: [-1.5, 52.55] },
  anglia: { pol: [[0.1, 52.6], [0.35, 52.8], [0.6, 53.3], [3, 53.3], [3, 51.9], [1.3, 51.93], [0.4, 51.95], [0.0, 52.15]], cor: "#d8b04a", nome: "EAST ANGLIA", rot: [1.0, 52.5] },
  wessex: { pol: [[-2.7, 51.62], [-2.0, 51.65], [-1.0, 51.62], [-0.2, 51.7], [0.4, 51.95], [1.3, 51.93], [3, 51.9], [3, 49], [-4.3, 49], [-4.3, 51.3], [-3.0, 51.45]], cor: "#c86a5a", nome: "WESSEX", rot: [-1.7, 51.05] },
};
const CIDADES: Record<string, LL> = { york: [-1.08, 53.96], nottingham: [-1.15, 52.95], thetford: [0.75, 52.41], reading: [-0.97, 51.45], ashdown: [-1.45, 51.56], englefield: [-1.1, 51.43], basing: [-1.05, 51.27], meretun: [-1.65, 51.33],
  edington: [-2.1, 51.28], repton: [-1.55, 52.84], winchester: [-1.31, 51.06], london: [-0.1, 51.51], lindisfarne: [-1.8, 55.68], athelney: [-2.93, 51.06], aller: [-2.85, 51.03], chippenham: [-2.12, 51.46] };
const VIKING_COR = "#8a1a1a";
type EstadoMapa = { cx: number; cy: number; zoom: number; reinos?: Record<string, { cor?: string; a?: number; brilho?: number; vk?: number }>; rotulos?: number; setas?: { de: LL; para: LL; t0: number; dur: number; cor?: string; curva?: number }[];
  cidades?: { n: string; t0: number; fogo?: number; rotulo?: string }[]; titulo?: string; tt?: number; danelaw?: number; barcos?: { de: LL; para: LL; t0: number; dur: number }[] };
let PERG: HTMLCanvasElement | null = null;
const pergaminho = () => { if (PERG) return PERG; const c = document.createElement("canvas"); c.width = VW; c.height = VH; const g = c.getContext("2d")!; const gr = g.createRadialGradient(VW / 2, VH / 2, 100, VW / 2, VH / 2, VW * 0.7);
  gr.addColorStop(0, "#e8d8b0"); gr.addColorStop(0.7, "#d4bc8a"); gr.addColorStop(1, "#a08050"); g.fillStyle = gr; g.fillRect(0, 0, VW, VH); const r = rng(11);
  for (let i = 0; i < 9000; i++) { g.fillStyle = `rgba(${90 + r() * 60},${60 + r() * 40},${30 + r() * 20},${r() * 0.06})`; g.fillRect(r() * VW, r() * VH, 2 + r() * 6, 2 + r() * 6); }
  for (let i = 0; i < 40; i++) { const x = r() * VW, y = r() * VH, rr = 30 + r() * 140; const s = g.createRadialGradient(x, y, 0, x, y, rr); s.addColorStop(0, "rgba(120,80,40,0.10)"); s.addColorStop(1, "rgba(120,80,40,0)"); g.fillStyle = s; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  PERG = c; return c; };
const proj = (e: EstadoMapa) => { const k = 210 * e.zoom, cl = Math.cos((54 * Math.PI) / 180); return (p: LL): [number, number] => [VW / 2 + (p[0] - e.cx) * cl * k, VH / 2 - (p[1] - e.cy) * k]; };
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
  // barquinhos (silhueta de drakkar) navegando
  for (const b of e.barcos ?? []) { const k = clamp((t - b.t0) / b.dur); if (k <= 0) continue; const [ax, ay] = pr(b.de), [bx, by] = pr(b.para), x = lerp(ax, bx, smooth(k)), y = lerp(ay, by, smooth(k)) + Math.sin(t * 3 + ax) * 3, fl = bx < ax ? -1 : 1, s = 1.1 * Math.min(1.5, e.zoom);
    g.save(); g.translate(x, y); g.scale(fl * s, s); g.fillStyle = "#3a2414"; g.beginPath(); g.moveTo(-30, -2); g.quadraticCurveTo(0, 14, 30, -2); g.lineTo(36, -14); g.lineTo(28, -4); g.lineTo(-28, -4); g.lineTo(-34, -14); g.closePath(); g.fill();
    g.fillStyle = "#b8282a"; g.fillRect(-12, -36, 24, 28); g.fillStyle = "#efe6d0"; for (let i = 0; i < 3; i++) g.fillRect(-12 + i * 9, -36, 4, 28); g.fillStyle = "#3a2414"; g.fillRect(-1.5, -40, 3, 38); g.restore(); }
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
