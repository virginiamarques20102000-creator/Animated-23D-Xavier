
// ---------------- planos ----------------
type Enq = "geral" | "medio" | "close" | "rosto" | "alto" | "baixo" | "pes" | "multi" | "drone";
const ENQ: Record<Enq, [number, number, number, number]> = { geral: [10, 2.3, 46, -40], medio: [5.2, 1.55, 38, 0], close: [3.4, 1.5, 34, 0], rosto: [3.6, 1.5, 30, 0], alto: [15, 8, 48, -280], baixo: [4.6, 0.65, 44, 170], pes: [2.3, 0.4, 30, -280], multi: [12, 4.4, 48, -150], drone: [26, 14, 50, -330] };
type Mov = "in" | "out" | "esq" | "dir" | "sobe" | "desce" | "fixo" | "voa";
type Plano = { f: number; w?: string; set: string | null; x: number; z: number; e: Enq; m: Mov; k?: string; a: (A: Sc, t: number, lt: number) => void; hum?: [string, number]; wx?: ["rain" | "snow" | "ash" | "dust", number, number]; fade?: number; d?: number; cy?: number; fov?: number; zs?: number; sub?: number; hits?: number[];
  mapa?: (t: number, lt: number) => EstadoMapa; faixa?: number; tr?: "corte" | "fade" | "flash" | "whip" | "passado" | "escuro"; flash?: boolean; sepia?: boolean; t0?: number; t1?: number; cam?: (u: number, lt: number) => Cam; placa?: CamM; at?: number };
const P_ = (f: number, set: string | null, x: number, z: number, e: Enq, m: Mov, a: Plano["a"], o: Partial<Plano> = {}): Plano => ({ f, set, x, z, e, m, a, ...o });
/** mapa: plano sem cenário 3D */
const M_ = (f: number, mapa: Plano["mapa"], a: Plano["a"] = () => {}, o: Partial<Plano> = {}): Plano => ({ f, set: null, x: 0, z: 10, e: "medio", m: "fixo", a, mapa, fade: 0.3, ...o });
/** id único de cenário: tipo + semente nova a cada chamada + luz */
const SEM: Record<string, number> = {}; const USADOS = new Set<string>();
const S = (tipo: string, luz: string) => { SEM[tipo] = (SEM[tipo] ?? 0) + 1; const id = `${tipo}.${SEM[tipo] * 3 + tipo.length}@${luz}`; if (USADOS.has(id)) throw new Error("cenário repetido " + id); USADOS.add(id); return id; };
const camDe = (p: Plano, t0: number, t1: number): ((u: number, lt: number) => Cam) => {
  const [d0, y0, fov0, sh0] = ENQ[p.e], d = p.d ?? d0, y = (p.cy ?? y0) + (p.sub ?? 0), fov = p.fov ?? fov0;
  const V = (dd: number, dx = 0, dy = 0, df = 0) => [p.x + dx, y + dy, p.z - dd, fov + df, sh0];
  const [a, b] = p.m === "in" ? [V(d * 1.18), V(d * 0.88, 0, -0.04, -2)] : p.m === "out" ? [V(d * 0.86, 0, 0, -2), V(d * 1.16, 0, 0.1)] : p.m === "esq" ? [V(d, 0.16 * d), V(d * 0.97, -0.14 * d)] : p.m === "dir" ? [V(d, -0.16 * d), V(d * 0.97, 0.14 * d)]
    : p.m === "sobe" ? [V(d, 0, -0.35), V(d * 1.05, 0, 0.6)] : p.m === "desce" ? [V(d * 1.05, 0, 0.7), V(d * 0.95, 0, -0.2)] : p.m === "voa" ? [V(d * 1.2, -0.12 * d, 0.05 * d), V(d * 0.88, 0.1 * d, -0.02 * d)] : [V(d * 1.02), V(d * 0.98, 0.15)];
  const tk = p.k ? W(p.f, p.k) : t0 + (t1 - t0) * 0.3;
  const c = dinT(t0, a, [[Math.max(t0 + 0.1, tk), b]]);
  return p.hits?.length ? soco(c, p.hits.map((h) => [h - t0, 0.12] as [number, number])) : c;
};
// ---------------- textos e efeitos ----------------
const legenda = (A: Sc, txt: string, t0: number, dur = 3) => A.frente((g) => caption(g, txt, A.t - t0, dur));
const titulo = (A: Sc, txt: string, t0: number, dur = 2.2, y = VH * 0.2, size = 104, sub?: string) => A.frente((g) => bigText(g, txt, A.t - t0, dur, y, size, "#f4ead6", sub));
const carimbo = (A: Sc, txt: string, t0: number, x = VW * 0.7, y = VH * 0.25, rot = -0.12, size = 100, cor0 = "#c42a22") => A.frente((g) => stamp(g, txt, A.t - t0, x, y, rot, size, cor0));
const raio = (A: Sc, t: number, freq = 1.3) => A.frente((g) => { if ((t * freq) % 1 < 0.05) { g.fillStyle = "rgba(230,235,255,0.6)"; g.fillRect(0, 0, VW, VH); } });
const escurece = (A: Sc, k: number, c0 = "10,8,20") => A.frente((g) => { g.fillStyle = `rgba(${c0},${k})`; g.fillRect(0, 0, VW, VH); });
const sepia = (A: Sc) => A.frente((g) => { tint(g, "#c8a070", 0.38, "color"); g.fillStyle = "rgba(60,40,20,0.12)"; g.fillRect(0, 0, VW, VH); });
/** brasas subindo pela tela */
const brasas = (A: Sc, n = 60, a = 0.9) => A.frente((g) => { const t = A.t; g.save(); g.globalCompositeOperation = "lighter"; for (let i = 0; i < n; i++) { const ph = (t * (0.08 + hash(i) * 0.12) + hash(i + 7)) % 1, x = hash(i * 3) * VW + Math.sin(t * 1.3 + i) * 40, y = VH * (1.05 - ph * 1.2), r = 2 + hash(i * 5) * 4;
  g.fillStyle = `rgba(255,${140 + hash(i) * 90 | 0},60,${a * Math.sin(ph * Math.PI)})`; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); } g.restore(); });
/** incêndio em (x, z): fogo + coluna de fumaça */
const incendio = (A: Sc, x: number, y: number, z: number, tam = 2, seed = 1) => { A.fx(z + 0.05, (g, c) => smokeCol(g, c, A.t, x, y + tam, z, { h: 14 * tam / 2, w: 1.6 * tam / 2, seed, col: [36, 30, 30], a: 0.75 })); A.fx(z, (g, c) => fire(g, c, A.t, x, y, z, tam, seed)); };
const fumaca = (A: Sc, x: number, y: number, z: number, tam = 1, seed = 1, cor0: [number, number, number] = [90, 86, 84]) => A.fx(z + 0.05, (g, c) => smokeCol(g, c, A.t, x, y, z, { h: 10 * tam, w: 1.4 * tam, seed, col: cor0, a: 0.5 }));
const fogo = (A: Sc, x: number, y: number, z: number, tam = 0.6, seed = 1) => A.fx(z, (g, c) => fire(g, c, A.t, x, y, z, tam, seed));
const luzRaios = (A: Sc, x: number, y: number, z: number, ang = Math.PI / 2 + 0.2, a = 0.3) => A.fx(z, (g, c) => { for (let i = 0; i < 4; i++) beam(g, c, x + i * 0.6 - 0.9, y, z, ang + (i - 1.5) * 0.06, 9, 0.9 + hash(i) * 0.6, a * (0.6 + 0.4 * Math.sin(A.t * 0.8 + i))); });
const neblinaBaixa = (A: Sc, a = 0.35, c0 = "220,224,230") => A.frente((g) => { const gr = g.createLinearGradient(0, VH * 0.45, 0, VH); gr.addColorStop(0, `rgba(${c0},0)`); gr.addColorStop(1, `rgba(${c0},${a})`); g.fillStyle = gr; g.fillRect(0, 0, VW, VH);
  g.save(); g.globalAlpha = a * 0.6; for (let i = 0; i < 6; i++) { const x = ((A.t * 18 * (0.5 + hash(i)) + hash(i) * VW) % (VW + 800)) - 400; glow(g, x, VH * (0.72 + hash(i + 3) * 0.2), 380, `rgba(${c0},0.8)`, 0.5, "source-over"); } g.restore(); });
const flecha = (A: Sc, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, t0: number, dur = 0.5) => { const k = clamp((A.t - t0) / dur); if (k <= 0) return; const x = lerp(x0, x1, k), y = lerp(y0, y1, k) + Math.sin(k * Math.PI) * 0.8, z = lerp(z0, z1, k);
  A.fx(z, (g, c) => { const [sx, sy, s] = P(c, x, y, z), [sx2, sy2] = P(c, x - (x1 - x0) * 0.04, y - 0.05, z - (z1 - z0) * 0.04); g.save(); g.translate(sx, sy); g.rotate(Math.atan2(sy - sy2, sx - sx2)); g.strokeStyle = "#5a3a1a"; g.lineWidth = Math.max(1.5, 0.03 * s); g.beginPath(); g.moveTo(-0.6 * s, 0); g.lineTo(0, 0); g.stroke();
    g.fillStyle = "#9aa2ac"; g.beginPath(); g.moveTo(0.08 * s, 0); g.lineTo(-0.04 * s, -0.04 * s); g.lineTo(-0.04 * s, 0.04 * s); g.fill(); g.restore(); }); };
/** chuva de flechas cruzando o céu */
const saraivada = (A: Sc, n: number, seed: number, dir = 1) => A.frente((g) => { const t = A.t; g.save(); g.strokeStyle = "rgba(30,20,14,0.85)"; g.lineWidth = 2.5; for (let i = 0; i < n; i++) { const ph = (t * 0.6 + hash(seed + i)) % 1, x = dir > 0 ? -200 + ph * (VW + 400) : VW + 200 - ph * (VW + 400), y = VH * (0.1 + hash(seed + i * 3) * 0.3) + Math.sin(ph * Math.PI) * -120 + ph * 160;
  g.beginPath(); g.moveTo(x, y); g.lineTo(x - dir * 46, y - 10 + ph * 18); g.stroke(); } g.restore(); });
const poeira = (A: Sc, z: number, x0: number, x1: number, a = 0.4) => A.fx(z, (g, c) => { for (let i = 0; i < 10; i++) { const ph = (A.t * 0.4 + hash(i)) % 1, x = lerp(x0, x1, hash(i * 3)), [sx, sy, s] = P(c, x, 0.2 + ph * 1.5, z); puff(g, sx, sy, (0.6 + ph * 1.4) * s, [170, 150, 120], a * (1 - ph)); } });
const cartela = (A: Sc, txt: string, sub: string, t0: number, dur = 3.4) => A.frente((g) => { const k = A.t - t0; if (k < 0 || k > dur) return; const a = clamp(k / 0.4) * clamp((dur - k) / 0.5); g.save(); g.globalAlpha = a * 0.55; g.fillStyle = "#120a06"; g.fillRect(0, VH * 0.36, VW, VH * 0.3); g.restore();
  bigText(g, txt, k, dur, VH * 0.47, 96, "#f4e0b0", sub); g.save(); g.globalAlpha = a; g.strokeStyle = "#c9a24a"; g.lineWidth = 3; const w = 520 * easeOut(k / 0.8); g.beginPath(); g.moveTo(VW / 2 - w, VH * 0.39); g.lineTo(VW / 2 + w, VH * 0.39); g.moveTo(VW / 2 - w, VH * 0.64); g.lineTo(VW / 2 + w, VH * 0.64); g.stroke(); g.restore(); });
/** janela de madeira em primeiro plano (o espectador olhando para fora) */
const janela = (A: Sc, abre = 1) => A.frente((g) => { const m = 230, mx = 300; g.fillStyle = "#2a1a10"; g.fillRect(0, 0, VW, m * 0.6); g.fillRect(0, VH - m, VW, m); g.fillRect(0, 0, mx, VH); g.fillRect(VW - mx, 0, mx, VH);
  g.strokeStyle = "#120a06"; g.lineWidth = 14; g.strokeRect(mx, m * 0.6, VW - 2 * mx, VH - m * 1.6); g.fillStyle = "#4a3020"; for (const s of [-1, 1]) { const w = (VW / 2 - mx) * (1 - abre); if (w > 2) g.fillRect(s < 0 ? mx : VW - mx - w, m * 0.6, w, VH - m * 1.6); }
  g.fillStyle = "#3a2618"; g.fillRect(mx - 40, VH - m - 30, VW - 2 * mx + 80, 46); g.strokeStyle = "rgba(0,0,0,0.5)"; g.lineWidth = 3; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(0, VH - m + 40 + i * 32); g.lineTo(VW, VH - m + 40 + i * 32); g.stroke(); } });
const vela = (A: Sc, x: number, y: number, z: number) => A.fx(z, (g, c) => { const [sx, sy, s] = P(c, x, y, z); g.fillStyle = "#f6efdc"; g.fillRect(sx - 0.025 * s, sy - 0.22 * s, 0.05 * s, 0.22 * s); g.fillStyle = "#ffd25a"; g.beginPath(); g.ellipse(sx, sy - 0.26 * s, 0.018 * s, 0.04 * s, 0, 0, 7); g.fill(); glow(g, sx, sy - 0.26 * s, 0.4 * s * (1 + 0.1 * Math.sin(A.t * 13 + x)), "rgba(255,190,100,0.9)", 0.6); });
// ---------------- efeitos extras ----------------
const destrocos = (A: Sc, x: number, y: number, z: number, t0: number, cor0 = "#6a4426", n = 14) => { const k = A.t - t0; if (k < 0 || k > 1.6) return; A.fx(z - 0.05, (g, c) => { for (let i = 0; i < n; i++) { const vx = (hash(i * 3 + t0) - 0.5) * 4, vy = 2 + hash(i * 5 + t0) * 4, px = x + vx * k, py = y + vy * k - 4.9 * k * k; if (py < 0) continue; const [sx, sy, s] = P(c, px, py, z + (hash(i) - 0.5)); g.save(); g.translate(sx, sy); g.rotate(k * 9 + i); g.fillStyle = cor0; g.strokeStyle = INK; g.lineWidth = 1.2; g.fillRect(-0.06 * s, -0.025 * s, 0.12 * s, 0.05 * s); g.strokeRect(-0.06 * s, -0.025 * s, 0.12 * s, 0.05 * s); g.restore(); } }); };
const corvos = (A: Sc, t: number) => A.frente((g) => { g.fillStyle = "#141010"; for (let i = 0; i < 6; i++) { const a = t * (0.5 + hash(i) * 0.4) + i, x = VW * (0.3 + 0.4 * hash(i * 3)) + Math.cos(a) * 160, y = VH * (0.15 + 0.15 * hash(i * 5)) + Math.sin(a) * 50, b = Math.sin(t * 9 + i) * 10; g.beginPath(); g.moveTo(x - 22, y + b); g.quadraticCurveTo(x - 8, y - 6, x, y); g.quadraticCurveTo(x + 8, y - 6, x + 22, y + b); g.quadraticCurveTo(x, y + 4, x - 22, y + b); g.fill(); } });
const halo = (A: Sc, x: number, y: number, z: number, a = 0.6) => A.fx(z - 0.01, (g, c) => { const [sx, sy, s] = P(c, x, y, z); glow(g, sx, sy, 0.9 * s, "rgba(255,230,150,0.9)", a * (0.8 + 0.2 * Math.sin(A.t * 2))); g.save(); g.strokeStyle = `rgba(255,215,110,${a})`; g.lineWidth = 0.04 * s; g.beginPath(); g.ellipse(sx, sy, 0.32 * s, 0.32 * s, 0, 0, 7); g.stroke(); g.restore(); });
/** brilho dourado sobre um objeto (relíquia, coroa) */
const brilho = (A: Sc, x: number, y: number, z: number, r = 1, a = 0.6) => A.fx(z - 0.02, (g, c) => { const [sx, sy, s] = P(c, x, y, z); glow(g, sx, sy, r * s, "rgba(255,220,140,0.9)", a * (0.75 + 0.25 * Math.sin(A.t * 3))); });
/** manchas da doença na mão/braço (close do braço do menino): pele que perde a cor */
const manchas = (A: Sc, x: number, y: number, z: number, k: number) => A.fx(z - 0.05, (g, c) => { const [sx, sy, s] = P(c, x, y, z); g.save(); g.globalAlpha = k; for (let i = 0; i < 5; i++) { g.fillStyle = "rgba(200,170,150,0.55)"; g.beginPath(); g.ellipse(sx + (hash(i) - 0.5) * 0.2 * s, sy + (hash(i * 3) - 0.5) * 0.2 * s, 0.03 * s + hash(i * 5) * 0.03 * s, 0.02 * s, i, 0, 7); g.fill(); } g.restore(); });
/** belisco: um pequeno "clarão" de dor (linhas de impacto) num ponto */
const dor = (A: Sc, x: number, y: number, z: number, t0: number, sente = true) => { const k = A.t - t0; if (k < 0 || k > 0.6) return; A.fx(z - 0.06, (g, c) => { const [sx, sy, s] = P(c, x, y, z); g.save(); g.strokeStyle = sente ? `rgba(255,80,60,${1 - k / 0.6})` : `rgba(200,210,230,${0.6 - k})`; g.lineWidth = 3; for (let i = 0; i < 6; i++) { const a = (i / 6) * 6.28; g.beginPath(); g.moveTo(sx + Math.cos(a) * 0.06 * s, sy + Math.sin(a) * 0.06 * s); g.lineTo(sx + Math.cos(a) * (0.1 + k * 0.3) * s, sy + Math.sin(a) * (0.1 + k * 0.3) * s); g.stroke(); } g.restore(); }); };
// ---------------- efeitos macabros (The Cadaver Synod) ----------------
/** moscas zumbindo em volta de um ponto (o cadáver) */
const moscas = (A: Sc, x: number, y: number, z: number, n = 9) => A.fx(z - 0.08, (g, c) => { const t = A.t; for (let i = 0; i < n; i++) { const a = t * (2.2 + hash(i) * 2.5) + i * 1.7, rx = 0.25 + hash(i * 3) * 0.35, ry = 0.12 + hash(i * 5) * 0.25;
  const [sx, sy, s] = P(c, x + Math.cos(a) * rx + Math.sin(t * 9 + i) * 0.03, y + Math.sin(a * 1.3) * ry, z + Math.sin(a) * 0.2); g.fillStyle = "#0a0808"; g.beginPath(); g.arc(sx, sy, Math.max(1.2, 0.012 * s), 0, 7); g.fill();
  g.fillStyle = "rgba(200,210,220,0.35)"; g.beginPath(); g.ellipse(sx, sy - 0.01 * s, 0.012 * s, 0.006 * s, Math.sin(t * 60 + i), 0, 7); g.fill(); } });
/** gotas de sangue caindo de (x,y,z) a partir de t0 e uma poça que cresce */
const sangue = (A: Sc, x: number, y: number, z: number, t0: number, n = 8) => { const k = A.t - t0; if (k < 0) return; A.fx(z - 0.06, (g, c) => { for (let i = 0; i < n; i++) { const ti = (k - i * 0.35) % 2.2; if (ti < 0 || k < i * 0.35) continue; const py = y - 4.9 * ti * ti; if (py < 0) continue; const [sx, sy, s] = P(c, x + (hash(i) - 0.5) * 0.06, py, z); g.fillStyle = "#6a0606"; g.beginPath(); g.ellipse(sx, sy, 0.012 * s, 0.022 * s, 0, 0, 7); g.fill(); }
  const [px, py, ps] = P(c, x, 0.01, z), r = Math.min(0.35, k * 0.06); g.fillStyle = "rgba(90,4,4,0.85)"; g.beginPath(); g.ellipse(px, py, r * ps, r * ps * 0.25, 0, 0, 7); g.fill(); }); };
/** poeira flutuando num feixe de luz */
const poeiraLuz = (A: Sc, x: number, y: number, z: number, w = 2, h = 4, n = 40) => A.fx(z - 0.02, (g, c) => { g.save(); g.globalCompositeOperation = "lighter"; for (let i = 0; i < n; i++) { const ph = (A.t * (0.03 + hash(i) * 0.05) + hash(i * 7)) % 1, [sx, sy, s] = P(c, x + (hash(i * 3) - 0.5) * w + Math.sin(A.t * 0.5 + i) * 0.1, y - h / 2 + ph * h, z + (hash(i * 9) - 0.5));
  g.fillStyle = `rgba(255,236,200,${0.5 * Math.sin(ph * Math.PI)})`; g.beginPath(); g.arc(sx, sy, Math.max(1, 0.008 * s), 0, 7); g.fill(); } g.restore(); });
/** relâmpago: clarão azulado + sombras duras (a tela pisca escura e clara) nos instantes ts */
const relampago = (A: Sc, ts: number[]) => A.frente((g) => { for (const t0 of ts) { const k = A.t - t0; if (k < 0 || k > 0.7) continue; const a = k < 0.08 ? 0.85 : k < 0.16 ? 0.1 : k < 0.24 ? 0.6 : 0.6 * (1 - (k - 0.24) / 0.46);
  g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = `rgba(190,210,255,${a})`; g.fillRect(0, 0, VW, VH); g.restore(); } });
/** pulso vermelho nas bordas (choque, horror) */
const pulsoVermelho = (A: Sc, t0: number, dur = 1.6, a = 0.55) => A.frente((g) => { const k = (A.t - t0) / dur; if (k < 0 || k > 1) return; const v = Math.sin(Math.PI * k) * a; const gr = g.createRadialGradient(VW / 2, VH / 2, VH * 0.3, VW / 2, VH / 2, VW * 0.65); gr.addColorStop(0, "rgba(120,0,0,0)"); gr.addColorStop(1, `rgba(120,0,0,${v})`); g.fillStyle = gr; g.fillRect(0, 0, VW, VH); });
/** desabamento: estalo, nuvem de poeira que explode do chão e pedaços caindo (a basílica de Latrão desabou em 897) */
const desaba = (A: Sc, x: number, y: number, z: number, t0: number, tam = 3) => { const k = A.t - t0; if (k < 0) return; A.fx(z - 0.1, (g, c) => boom(g, c, k, x, y, z, tam, 7)); destrocos(A, x, y + 2, z, t0, "#a89878", 22); destrocos(A, x + 1, y + 3, z, t0 + 0.2, "#8a5a3a", 14);
  A.fx(z - 0.2, (g, c) => { for (let i = 0; i < 14; i++) { const ph = clamp((k - hash(i) * 0.4) / 3), [sx, sy, s] = P(c, x + (hash(i * 3) - 0.5) * 6 * (0.4 + ph), 0.3 + ph * 3, z + (hash(i * 5) - 0.5) * 2); puff(g, sx, sy, (0.8 + ph * 2.4) * s, [150, 136, 118], 0.55 * (1 - ph)); } }); };
/** sombra longa de alguém na parede do fundo (luz de vela por trás da câmera) */
const sombraParede = (A: Sc, x: number, z: number, zp: number, alt = 4.4, larg = 1.1, a = 0.35) => A.fx(zp - 0.05, (g, c) => { const [sx, sy, s] = P(c, x * 1.25, 0, zp), [, ty] = P(c, x * 1.25, alt, zp), osc = Math.sin(A.t * 6) * 0.02 * s;
  const gr = g.createLinearGradient(sx, sy, sx, ty); gr.addColorStop(0, `rgba(10,4,4,${a})`); gr.addColorStop(1, `rgba(10,4,4,${a * 0.5})`); g.fillStyle = gr; g.beginPath(); g.ellipse(sx + osc, (sy + ty) / 2, larg * 0.5 * s, (sy - ty) / 2, 0, 0, 7); g.fill(); g.beginPath(); g.arc(sx + osc, ty + 0.18 * (sy - ty) / alt * 1.6, 0.32 * (sy - ty) / alt * 1.4, 0, 7); g.fill(); void z; });
/** respiração de vela: luz que tremula na tela inteira */
const tremeLuz = (A: Sc, a = 0.12, cor0 = "255,150,60") => A.frente((g) => { const f = 0.5 + 0.5 * Math.sin(A.t * 11) * Math.sin(A.t * 7.3); g.save(); g.globalCompositeOperation = "soft-light"; g.fillStyle = `rgba(${cor0},${a * (0.5 + f * 0.5)})`; g.fillRect(0, 0, VW, VH); g.restore(); });
/** neblina rasteira de cemitério que se move */
const nevoeiro = (A: Sc, a = 0.4, c0 = "170,176,190") => neblinaBaixa(A, a, c0);
/** chuva forte em primeiro plano (riscos) */
const chuvaForte = (A: Sc, n = 260, a = 0.5) => A.frente((g) => weather(g, A.t, "rain", n, a));
/** água correndo (Tibre): reflexos que se movem numa faixa da tela */
const reflexoAgua = (A: Sc, z: number, x0: number, x1: number, cor0 = "200,210,230") => A.fx(z, (g, c) => { for (let i = 0; i < 26; i++) { const x = lerp(x0, x1, hash(i * 3)) + ((A.t * 0.6 + hash(i)) % 1) * 2, zz = z + hash(i * 7) * 6, [sx, sy, s] = P(c, x, 0.02, zz);
  g.strokeStyle = `rgba(${cor0},${0.25 + 0.2 * Math.sin(A.t * 3 + i)})`; g.lineWidth = Math.max(1, 0.02 * s); g.beginPath(); g.moveTo(sx - 0.3 * s, sy); g.lineTo(sx + 0.3 * s, sy); g.stroke(); } });
