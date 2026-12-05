
// ---------------- planos ----------------
type Enq = "geral" | "medio" | "close" | "rosto" | "alto" | "baixo" | "pes" | "multi" | "drone" | "muralha";
const ENQ: Record<Enq, [number, number, number, number]> = { geral: [10, 2.3, 46, -40], medio: [5.2, 1.55, 38, 0], close: [3.4, 1.5, 34, 0], rosto: [3.6, 1.5, 30, 0], alto: [14, 6, 48, -760], baixo: [4.6, 0.65, 44, 170], pes: [2.3, 0.4, 30, -280], multi: [12, 4.4, 48, -150], drone: [22, 10, 50, -700], muralha: [20, 11, 50, -1000] };
type Mov = "in" | "out" | "esq" | "dir" | "sobe" | "desce" | "fixo" | "voa";
type Plano = { f: number; w?: string; set: string | null; x: number; z: number; e: Enq; m: Mov; k?: string; a: (A: Sc, t: number, lt: number) => void; hum?: [string, number]; wx?: ["rain" | "snow" | "ash" | "dust", number, number]; fade?: number; d?: number; cy?: number; fov?: number; zs?: number; sub?: number; hits?: number[]; ox?: number;
  mapa?: (t: number, lt: number) => EstadoMapa; faixa?: number; tr?: "corte" | "fade" | "flash" | "whip" | "passado" | "escuro"; flash?: boolean; sepia?: boolean; t0?: number; t1?: number; cam?: (u: number, lt: number) => Cam; placa?: CamM; at?: number };
const P_ = (f: number, set: string | null, x: number, z: number, e: Enq, m: Mov, a: Plano["a"], o: Partial<Plano> = {}): Plano => ({ f, set, x, z, e, m, a, ...o });
/** mapa: plano sem cenário 3D */
const M_ = (f: number, mapa: Plano["mapa"], a: Plano["a"] = () => {}, o: Partial<Plano> = {}): Plano => ({ f, set: null, x: 0, z: 10, e: "medio", m: "fixo", a, mapa, fade: 0.3, ...o });
/** id único de cenário: tipo + semente nova a cada chamada + luz */
const SEM: Record<string, number> = {}; const USADOS = new Set<string>();
const S = (tipo: string, luz: string) => { SEM[tipo] = (SEM[tipo] ?? 0) + 1; const id = `${tipo}.${SEM[tipo] * 3 + tipo.length}@${luz}`; if (USADOS.has(id)) throw new Error("cenário repetido " + id); USADOS.add(id); return id; };
const camDe = (p: Plano, t0: number, t1: number): ((u: number, lt: number) => Cam) => {
  const [d0, y0, fov0, sh0] = ENQ[p.e], d = p.d ?? d0, y = (p.cy ?? y0) + (p.sub ?? 0), fov = p.fov ?? fov0, ox = p.ox ?? 0;
  const V = (dd: number, dx = 0, dy = 0, df = 0) => [p.x + ox + dx, y + dy, p.z - dd, fov + df, sh0];
  // o movimento atravessa o plano inteiro (nunca para): travelling lateral, aproximação, afastamento, grua
  const [a, b] = p.m === "in" ? [V(d * 1.3, -0.06 * d), V(d * 0.82, 0.06 * d, -0.05, -2)] : p.m === "out" ? [V(d * 0.82, 0, 0, -2), V(d * 1.28, 0, 0.12)] : p.m === "esq" ? [V(d * 1.05, 0.3 * d), V(d * 0.92, -0.28 * d)] : p.m === "dir" ? [V(d * 1.05, -0.3 * d), V(d * 0.92, 0.28 * d)]
    : p.m === "sobe" ? [V(d, 0, -0.4), V(d * 1.08, 0, 0.8)] : p.m === "desce" ? [V(d * 1.08, 0, 0.8), V(d * 0.92, 0, -0.25)] : p.m === "voa" ? [V(d * 1.25, -0.2 * d, 0.06 * d), V(d * 0.85, 0.16 * d, -0.02 * d)] : [V(d * 1.1, -0.08 * d), V(d * 0.9, 0.08 * d, 0.1)];
  const kk = (p.k ? W(p.f, p.k) : t0 + (t1 - t0) * 0.3) - t0, fase = p.z * 1.7 + p.x;
  const c = (u: number, lt: number): Cam => { const e = 0.65 * u + 0.35 * (0.5 - 0.5 * Math.cos(Math.PI * u)), v = a.map((x, i) => x + (b[i] - x) * e);
    const pk = lt > kk ? 1 - Math.pow(1 - Math.min(1, (lt - kk) / 0.45), 3) : 0; v[2] += d * 0.07 * pk;
    v[0] += d * 0.02 * (Math.sin(lt * 0.71 + fase) + 0.5 * Math.sin(lt * 1.63 + fase * 2)); v[1] += d * 0.01 * (Math.sin(lt * 0.93 + 1.1 + fase) + 0.4 * Math.sin(lt * 2.1));
    return { x: v[0], y: v[1], z: v[2], fov: v[3], shift: v[4] }; };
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
  bigText(g, txt, k, dur, VH * 0.47, 96, "#e8dccc", sub); g.save(); g.globalAlpha = a; g.strokeStyle = "#8a1a14"; g.lineWidth = 3; const w = 520 * easeOut(k / 0.8); g.beginPath(); g.moveTo(VW / 2 - w, VH * 0.39); g.lineTo(VW / 2 + w, VH * 0.39); g.moveTo(VW / 2 - w, VH * 0.64); g.lineTo(VW / 2 + w, VH * 0.64); g.stroke(); g.restore(); });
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
// ---------------- efeitos do vulcão ----------------
/** pedra 2D: basalto escuro com contorno de tinta, lado de baixo aceso pela lava */
const pedra2d = (g: Ctx2, sx: number, sy: number, r: number, rot: number, seed: number, quente = 0.3) => { g.save(); g.translate(sx, sy); g.rotate(rot); g.beginPath();
  for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2, rr = r * (0.7 + hash(seed * 3.1 + i) * 0.45); i ? g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr * 0.8) : g.moveTo(Math.cos(a) * rr, Math.sin(a) * rr * 0.8); } g.closePath();
  const gr = g.createLinearGradient(0, -r, 0, r); gr.addColorStop(0, "#5e5650"); gr.addColorStop(0.55, "#2e2826"); gr.addColorStop(1, `rgb(${60 + 140 * quente | 0},${40 + 50 * quente | 0},30)`); g.fillStyle = gr; g.fill();
  g.strokeStyle = INK; g.lineWidth = Math.max(1.5, r * 0.09); g.stroke(); g.strokeStyle = "rgba(255,255,255,0.12)"; g.lineWidth = Math.max(1, r * 0.05); g.beginPath(); g.moveTo(-r * 0.4, -r * 0.45); g.lineTo(r * 0.2, -r * 0.55); g.stroke(); g.restore(); };
/** pedras caindo do alto (desabamento): batem no chão, levantam poeira e ficam como entulho */
const pedrasCaem = (A: Sc, x0: number, x1: number, z0: number, z1: number, t0: number, n = 10, y0 = 8, tam: [number, number] = [0.25, 0.8], yChao = 0, espalha = 0.8) => {
  for (let i = 0; i < n; i++) { const d = hash(i * 7.7 + t0) * espalha, k = A.t - t0 - d; if (k < 0) continue; const x = lerp(x0, x1, hash(i * 3.3 + t0)), z = lerp(z0, z1, hash(i * 5.1 + t0)), r = lerp(tam[0], tam[1], hash(i * 1.9 + t0));
    const tq = Math.sqrt(2 * (y0 - yChao) / 9.8), caiu = k > tq, y = caiu ? yChao + r * 0.6 + Math.max(0, Math.sin((k - tq) * 9) * 0.25 * Math.exp(-(k - tq) * 5)) : y0 - 4.9 * k * k + r * 0.6, rot = caiu ? tq * (2 + hash(i) * 3) : k * (2 + hash(i) * 3);
    A.fx(z - 0.01, (g, c) => { const [sx, sy, s] = P(c, x + (caiu ? 0 : 0), y, z); pedra2d(g, sx, sy, r * s, rot, i + 13, 0.25);
      if (caiu && k - tq < 1.2) { const u = (k - tq) / 1.2, [px, py, ps] = P(c, x, yChao + 0.1, z); for (let j = 0; j < 4; j++) puff(g, px + (j - 1.5) * r * ps * (0.6 + u), py - u * 0.6 * ps, (r + u * 0.9) * ps, [120, 104, 92], 0.55 * (1 - u)); } }); } };
/** bolhas de lava estourando (x0..x1, z0..z1, na altura y) */
const bolhas = (A: Sc, x0: number, x1: number, z0: number, z1: number, y: number, n = 8) => A.fx(z0 - 0.02, (g, c) => { for (let i = 0; i < n; i++) { const per = 1.6 + hash(i) * 1.8, ph = ((A.t + hash(i * 7) * per) % per) / per, ciclo = Math.floor((A.t + hash(i * 7) * per) / per);
  const x = lerp(x0, x1, hash(i * 3 + ciclo * 1.3)), z = lerp(z0, z1, hash(i * 5 + ciclo * 2.1)), [sx, sy, s] = P(c, x, y, z), R = (0.18 + hash(i + ciclo) * 0.3) * s;
  g.save(); g.globalCompositeOperation = "lighter"; if (ph < 0.75) { const k = ph / 0.75; g.fillStyle = `rgba(255,${60 + 60 * k | 0},25,${0.5 + 0.4 * k})`; g.beginPath(); g.ellipse(sx, sy, R * k, R * k * 0.55, 0, Math.PI, 0); g.fill(); glow(g, sx, sy, R * 2 * k, "rgba(255,60,20,0.8)", 0.4 * k); }
  else { const k = (ph - 0.75) / 0.25; for (let j = 0; j < 7; j++) { const a = Math.PI * (0.1 + 0.8 * hash(j + i * 9)), v = R * 3 * (0.5 + hash(j)), px = sx + Math.cos(a) * v * k * (j % 2 ? 1 : -1), py = sy - Math.sin(a) * v * k * 1.3 + 2 * R * k * k;
    g.fillStyle = `rgba(255,${100 - 50 * k | 0},30,${1 - k})`; g.beginPath(); g.arc(px, py, Math.max(1.2, R * 0.16 * (1 - k * 0.5)), 0, 7); g.fill(); } } g.restore(); } });
/** bombas de lava: bolas incandescentes em arco, com rastro de fumaça, que caem e respingam */
const bombas = (A: Sc, x: number, y: number, z: number, t0: number, n = 8, forca = 1, seed = 1) => { const k0 = A.t - t0; if (k0 < 0 || k0 > 3.2) return;
  A.fx(z - 0.15, (g, c) => { for (let i = 0; i < n; i++) { const k = k0 - hash(i + seed) * 0.25; if (k < 0) continue; const vx = (hash(i * 3 + seed) - 0.5) * 12 * forca, vy = (6 + hash(i * 5 + seed) * 8) * forca, vz = (hash(i * 7 + seed) - 0.5) * 6;
    const pos = (u: number): [number, number, number] => [x + vx * u, y + vy * u - 4.9 * u * u, z + vz * u]; const p = pos(k); if (p[1] < y - 6) continue;
    for (let j = 1; j < 9; j++) { const q = pos(Math.max(0, k - j * 0.05)), [qx, qy, qs] = P(c, ...q); puff(g, qx, qy, (0.12 + j * 0.03) * qs, [60, 48, 44], 0.35 * (1 - j / 9)); }
    const [sx, sy, s] = P(c, ...p), r = (0.07 + hash(i) * 0.08) * s; g.save(); g.fillStyle = "#e8401a"; g.beginPath(); g.arc(sx, sy, r, 0, 7); g.fill(); g.fillStyle = "#ffa070"; g.beginPath(); g.arc(sx, sy, r * 0.5, 0, 7); g.fill(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy, r * 3, "rgba(255,50,15,0.8)", 0.3); g.restore(); } }); };
/** clarão de tela (explosão) */
const clarao = (A: Sc, t0: number, a = 0.85, cor0 = "255,190,110", dur = 0.6) => A.frente((g) => { const k = (A.t - t0) / dur; if (k < 0 || k > 1) return; g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = `rgba(${cor0},${a * (1 - k) * (1 - k)})`; g.fillRect(0, 0, VW, VH); g.restore(); });
/** explosão de lava: jato de lava que sobe da superfície, bola de fogo em camadas (núcleo branco, laranja, vermelho), fumaça escura que sobe, bombas e clarão */
const explosaoLava = (A: Sc, x: number, y: number, z: number, t0: number, tam = 3, seed = 1) => { const k = A.t - t0; if (k < 0 || k > 6) return;
  A.fx(z + 0.05, (g, c) => { const [sx, sy, s] = P(c, x, y, z), R = tam * s; for (let i = 0; i < 16; i++) { const u = clamp((k - hash(i + seed) * 0.4) / 5); if (u <= 0) continue; const a = (hash(i * 3 + seed) - 0.5) * 1.2;
    puff(g, sx + Math.sin(a) * R * (0.4 + u * 1.2), sy - R * (0.8 + u * 3.2) * (0.6 + 0.4 * hash(i * 7)), R * (0.35 + u * 0.9), [36 + 20 * hash(i) | 0, 28, 26], 0.85 * Math.min(1, u * 6) * (1 - u)); } });
  A.fx(z - 0.05, (g, c) => { const [sx, sy, s] = P(c, x, y, z), R = tam * s, u = clamp(k / 2.2); g.save(); g.globalCompositeOperation = "lighter";
    // jato: gotas grandes subindo e caindo
    if (k < 2.4) for (let i = 0; i < 14; i++) { const v = 9 + hash(i * 5 + seed) * 7, kk = k - hash(i + seed) * 0.15, vx = (hash(i * 3 + seed) - 0.5) * 3; if (kk < 0) continue; const h = (v * kk - 4.9 * kk * kk) * tam / 3; if (h < -0.2) continue;
      const px = sx + vx * kk * s * tam / 3, py = sy - h * s, r = (0.06 + hash(i) * 0.08) * s * tam / 3; g.globalCompositeOperation = "source-over"; g.fillStyle = `rgb(${235 + hash(i) * 20 | 0},${50 + hash(i) * 50 | 0},${15 + hash(i * 2) * 15 | 0})`; g.beginPath(); g.arc(px, py, r, 0, 7); g.fill();
      g.fillStyle = "rgba(255,150,90,0.9)"; g.beginPath(); g.arc(px - r * 0.25, py - r * 0.25, r * 0.4, 0, 7); g.fill(); g.globalCompositeOperation = "lighter"; }
    // bola de fogo
    if (k < 1.6) { const e = easeOut(clamp(k / 0.5)), f = 1 - clamp((k - 0.3) / 1.3); for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2 + seed, d = R * 0.7 * e * (0.5 + hash(i + seed) * 0.6), px = sx + Math.cos(a) * d, py = sy - R * 0.9 * e - Math.abs(Math.sin(a)) * d * 0.7 - k * R * 0.4;
      g.globalCompositeOperation = "source-over"; puff(g, px, py, R * (0.26 + 0.2 * e), [52, 34, 28], 0.85 * f); if (i % 3 === 0) puff(g, px, py + R * 0.1, R * (0.1 + 0.08 * e), [215, 45, 14], 0.8 * f); }
      puff(g, sx, sy - R * 0.9 * e, R * 0.25 * (1 - clamp(k / 0.9)), [255, 120, 60], 0.9 * (1 - clamp(k / 0.9))); g.globalCompositeOperation = "lighter"; glow(g, sx, sy - R * 0.8, R * 1.6, "rgba(255,60,20,0.8)", 0.25 * f); }
    // brilho na lava em volta
    glow(g, sx, sy, R * 1.4, "rgba(255,60,20,0.8)", 0.25 * (1 - u)); g.restore(); });
  bombas(A, x, y + 0.5, z, t0 + 0.1, 12, tam / 2.5, seed); clarao(A, t0, 0.6, "255,170,90", 0.5); };
/** textura de rocha fotografada (Poly Haven) para objetos 2D de pedra */
const TEX_ROCHA = new Image(); TEX_ROCHA.src = "assets/ph/rock_face_01/1k/textures/rock_face_01_diff_2k.jpg"; const TEX_OK = TEX_ROCHA.decode().catch(() => {});
let PAD_ROCHA: CanvasPattern | null = null;
const padRocha = (g: Ctx2) => { if (!PAD_ROCHA && TEX_ROCHA.complete && TEX_ROCHA.naturalWidth) { const c = document.createElement("canvas"); c.width = c.height = 512; const q = c.getContext("2d")!; q.drawImage(TEX_ROCHA, 0, 0, 512, 512); q.globalCompositeOperation = "multiply"; q.fillStyle = "#6a5850"; q.fillRect(0, 0, 512, 512); PAD_ROCHA = g.createPattern(c, "repeat"); } return PAD_ROCHA; };
/** um vão de ponte natural (laje de rocha com textura) que racha no meio e cai em pedaços na lava */
const ponteVao = (A: Sc, x0: number, x1: number, z: number, y: number, esp: number, t0: number, yLava: number) => { const n = 7, k = A.t - t0;
  A.fx(z, (g, c) => { const pad = padRocha(g); for (let i = 0; i < n; i++) { const a = lerp(x0, x1, i / n), b = lerp(x0, x1, (i + 1) / n), mid = Math.abs(i - (n - 1) / 2), fica = mid >= 3, d = mid * 0.16, u = fica ? 0 : Math.max(0, k - d), dy = 4.9 * u * u, yy = y - dy;
    if (yy < yLava - 1) continue; const rot = u * (hash(i) - 0.5) * 1.4, tr = u > 0 ? (hash(i * 3) - 0.5) * u * 0.8 : 0, [ax, ay, s] = P(c, a + tr, yy, z), [bx] = P(c, b + tr, yy, z), hh = esp * s, topo = 0.18 * s;
    g.save(); g.translate((ax + bx) / 2, ay + hh / 2); g.rotate(rot); const w = (bx - ax) / 2 + 1.5, e0 = (hash(i * 5) - 0.5) * 0.08 * s, e1 = (hash(i * 5 + 1) - 0.5) * 0.08 * s;
    g.beginPath(); g.moveTo(-w, -hh / 2 + e0); g.lineTo(w, -hh / 2 + e1); g.lineTo(w * 0.92, hh / 2 * (0.7 + 0.5 * hash(i + 3))); g.quadraticCurveTo(0, hh * (0.75 + 0.3 * hash(i + 9)), -w * 0.95, hh / 2 * (0.7 + 0.5 * hash(i + 4))); g.closePath();
    g.fillStyle = pad ?? "#3a3330"; g.fill(); const gr = g.createLinearGradient(0, -hh / 2, 0, hh); gr.addColorStop(0, "rgba(255,210,170,0.10)"); gr.addColorStop(0.4, "rgba(0,0,0,0.35)"); gr.addColorStop(1, "rgba(230,90,20,0.55)"); g.fillStyle = gr; g.fill();
    g.fillStyle = "rgba(140,120,108,0.55)"; g.fillRect(-w, -hh / 2 - topo + Math.min(e0, e1), w * 2, topo); g.strokeStyle = "rgba(10,6,4,0.7)"; g.lineWidth = 1.5; g.stroke();
    if (!fica && k > -0.5 && k < 0.1) { g.strokeStyle = "rgba(14,8,6,0.95)"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(w, -hh / 2); g.lineTo(w - 6, 0); g.lineTo(w + 4, hh / 3); g.stroke(); } g.restore();
    if (u > 0 && yy < yLava + 1.2) { const [px, py, ps] = P(c, (a + b) / 2, yLava, z), q = clamp((yLava + 1.2 - yy) / 2); g.save(); g.globalCompositeOperation = "lighter"; glow(g, px, py, 2.0 * ps, "rgba(255,60,25,0.9)", 0.6 * q); g.restore(); } }
    if (k > 0 && k < 1.5) for (let j = 0; j < 16; j++) { const [px, py, ps] = P(c, lerp(x0 * 0.5, x1 * 0.5, hash(j * 3)), y - esp - 4.9 * Math.pow(Math.max(0, k - hash(j) * 0.3), 2), z - 0.05); pedra2d(g, px, py, (0.04 + hash(j * 7) * 0.09) * ps, k * 5 + j, j, 0.2); } }); };
/** batidas de câmera seguidas (tremor) de t0 a t0+dur */
const tremor = (t0: number, dur: number, passo = 0.13) => Array.from({ length: Math.max(1, Math.floor(dur / passo)) }, (_, i) => t0 + i * passo + hash(i + t0) * 0.04);
/** ondulação de calor na parte de baixo da tela */
const calor = (A: Sc, a = 1, y0 = 0.45) => A.frente((g) => { const c = g.canvas; for (let y = Math.floor(VH * y0); y < VH; y += 6) { const dx = Math.sin(y * 0.045 + A.t * 7) * 2.2 * a * ((y / VH - y0) / (1 - y0)); if (Math.abs(dx) < 0.3) continue; g.drawImage(c, 0, y, VW, 6, dx, y, VW, 6); } });
/** poeira e cascalho caindo do teto/parede */
const poeiraCai = (A: Sc, x0: number, x1: number, z: number, y0: number, t0: number, n = 6) => A.fx(z - 0.02, (g, c) => { const k = A.t - t0; if (k < 0 || k > 3) return; const fade = 1 - clamp((k - 1.8) / 1.2);
  for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(i * 2.3 + t0)); for (let j = 0; j < 14; j++) { const kk = k - j * 0.07 - hash(i + j) * 0.1; if (kk < 0) continue; const y = y0 - 4.9 * kk * kk; if (y < 0) continue; const [sx, sy, s] = P(c, x + (hash(i * 9 + j) - 0.5) * 0.25, y, z);
    g.fillStyle = `rgba(160,140,120,${0.55 * fade})`; g.fillRect(sx, sy, Math.max(1.2, 0.025 * s), Math.max(1.2, 0.025 * s)); } const [px, py, ps] = P(c, x, 0.2, z); if (k > 0.9) puff(g, px, py, 0.4 * ps * (1 + k * 0.3), [150, 130, 112], 0.25 * fade); } });
/** suor escorrendo do rosto (gota) */
const suor = (A: Sc, x: number, y: number, z: number, t0: number) => A.fx(z - 0.06, (g, c) => { const k = ((A.t - t0) % 1.8) / 1.8; if (A.t < t0) return; const [sx, sy, s] = P(c, x, y - k * 0.12, z); g.fillStyle = `rgba(190,225,255,${0.85 * (1 - k)})`; g.strokeStyle = INK; g.lineWidth = 1; g.beginPath(); g.ellipse(sx, sy, 0.012 * s, 0.02 * s, 0, 0, 7); g.fill(); g.stroke(); });
const faiscas = (A: Sc, x: number, y: number, z: number, t0: number, cor0 = "255,200,120", n = 10) => A.fx(z - 0.04, (g, c) => { const k = A.t - t0; if (k < 0 || k > 0.5) return; const [sx, sy, s] = P(c, x, y, z); g.save(); g.globalCompositeOperation = "lighter";
  for (let i = 0; i < n; i++) { const a = -Math.PI * (0.1 + 0.8 * hash(i + t0)), v = s * (0.6 + hash(i * 3 + t0) * 1.4), px = sx + Math.cos(a) * v * k * 2, py = sy + Math.sin(a) * v * k * 2 + 4 * s * k * k; g.strokeStyle = `rgba(${cor0},${1 - k * 2})`; g.lineWidth = 2; g.beginPath(); g.moveTo(px, py); g.lineTo(px - Math.cos(a) * 6, py - Math.sin(a) * 6); g.stroke(); }
  g.restore(); for (let i = 0; i < 4; i++) { const a = -Math.PI * hash(i * 5 + t0), px = sx + Math.cos(a) * s * k * 1.2, py = sy + Math.sin(a) * s * k * 0.8 + 5 * s * k * k; pedra2d(g, px, py, s * 0.035, k * 9 + i, i, 0); } });
const bau2d = (A: Sc, x: number, z: number, tAbre: number) => A.fx(z + 0.01, (g, c) => { const k = clamp((A.t - tAbre) / 0.4), [ax, ay, s] = P(c, x - 0.45, 0.55, z), [bx, by] = P(c, x + 0.45, 0, z);
  g.save(); g.fillStyle = "#6a4424"; g.fillRect(ax, ay, bx - ax, by - ay); g.fillStyle = "#4a2e16"; for (let i = 1; i < 4; i++) g.fillRect(ax, ay + (by - ay) * i / 4, bx - ax, 2); g.strokeStyle = INK; g.lineWidth = 2.5; g.strokeRect(ax, ay, bx - ax, by - ay);
  const th = (by - ay) * 0.35; g.translate(ax, ay); g.scale(1, 1 - 1.6 * k); g.fillStyle = "#5a3a1e"; g.fillRect(0, -th, bx - ax, th); g.strokeRect(0, -th, bx - ax, th); g.fillStyle = "#c8b070"; g.fillRect((bx - ax) / 2 - 4, -th * 0.4, 8, th * 0.6); g.restore();
  if (k > 0.5) { g.save(); g.globalCompositeOperation = "lighter"; glow(g, (ax + bx) / 2, ay, s * 0.4, "rgba(255,210,120,0.7)", 0.3 * k); g.restore(); } });
