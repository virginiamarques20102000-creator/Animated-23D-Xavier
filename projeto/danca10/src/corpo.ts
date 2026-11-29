
const PEREGRINO: Outfit = { jacket: "#5a5040", pants: "#3a3028", boots: "#2a2018", hat: "hood", cap: "#3a3a2a", beard: "#5a4a3a" };
const CRIANCA = (i: number): Outfit => ({ jacket: ["#7a4a2a", "#4a6a8a", "#8a3a3a", "#5a7a3a"][i % 4], pants: "#3a3028", boots: "#2a2018", hat: i % 2 ? "hair" : "hood", hair: "#6a4a2a", cap: "#e8e0cc", build: "kid" as any });
const PREGADOR: Outfit = { jacket: "#1a1418", pants: "#1a1418", boots: "#120e10", dress: "#1a1418", hat: "hood", cap: "#2a2228", belt: "#e8dcc0" };
const BRANT: Outfit = { jacket: "#3a2a4a", pants: "#3a2a4a", boots: "#1a1416", dress: "#3a2a4a", hat: "cap", cap: "#1a1a2a", scarf: "#e8dcc0", moustache: "#5a4a3a" };
const PARACELSO: Outfit = { jacket: "#4a2a1a", pants: "#4a2a1a", boots: "#1a1416", dress: "#4a2a1a", hat: "cap", cap: "#2a1a10", beard: "#4a3a2a", scarf: "#c9a24a" };
const MERCADOR: Outfit = { jacket: "#6a2a5a", pants: "#3a2a2a", boots: "#2a1a14", hat: "cap", cap: "#2a4a3a", moustache: "#3a2a1e", belt: "#c9a24a" };
const ALUNO = (i: number): Outfit => ({ jacket: ["#e8e0cc", "#c8b890"][i % 2], pants: "#3a3a4a", boots: "#2a2018", hat: "hair", hair: "#1a1410", skin: "#7a5038", build: "kid" as any });

// ---------------- vida: ninguém fica parado ----------------
type Item = { z: number; d: (g: CanvasRenderingContext2D, c: Cam) => void };
type Ctx2 = CanvasRenderingContext2D;
const vida = (t: number, id: number, f: FrontOpts): FrontOpts => {
  if ((f as any).parado || f.mode === "fall" || f.mode === "sit") return f;
  const s = hash(id) * 6.28, r = 0.7 + hash(id + 2) * 0.6;
  return { tilt: Math.sin(t * 0.9 * r + s) * 2.2, headTilt: Math.sin(t * 0.7 * r + s * 2) * 5, hip: Math.sin(t * 0.5 * r + s) * 1.5,
    look: (f.look ?? 0) + Math.sin(t * 0.43 * r + s) * 0.25, armB: Math.sin(t * 0.8 * r + s) * 0.18, ...f,
    ...(f.tilt !== undefined ? { tilt: f.tilt + Math.sin(t * 0.9 * r + s) * 1.5 } : {}), ...(f.headTilt !== undefined ? { headTilt: f.headTilt + Math.sin(t * 0.7 * r + s * 2) * 3 } : {}) };
};
/** fala: gestos de quem conversa (mão sobe e desce, cabeça acompanha) */
const fala = (t: number, id: number, k = 1): FrontOpts => { const s = hash(id + 5) * 6.28; return { wave: Math.sin(t * 2.3 + s) > 0.2 ? 0.2 + 0.5 * k * Math.abs(Math.sin(t * 3.1 + s)) : undefined, armB: 0.3 * k * Math.sin(t * 1.9 + s), headTilt: 6 * Math.sin(t * 2.6 + s) }; };
class Sc {
  A: Item[] = []; fr: ((g: Ctx2, c: Cam) => void)[] = [];
  constructor(public t: number) {}
  p(o: Outfit, id: number, x: number, z: number, f: FrontOpts = {}, ex: Partial<Act> = {}) { const t = this.t, ff = vida(t, id, f); this.A.push({ z, d: (g, c) => drawAct(g, c, { o, id, x, z, f: { mode: "stand", blink: lid(t, id), ...ff }, ...ex }) }); }
  andar(o: Outfit, id: number, x0: number, z0: number, x1: number, z1: number, t0: number, dur: number, f: FrontOpts = {}, ex: Partial<Act> = {}) {
    const k = clamp((this.t - t0) / dur), x = lerp(x0, x1, k), z = lerp(z0, z1, k), dd = Math.hypot(x1 - x0, z1 - z0) * k;
    if (Math.abs(x1 - x0) > Math.abs(z1 - z0) * 1.5 && k > 0 && k < 1) this.lado(o, id, x, z, (x1 - x0) / dur, ex);
    else this.p(o, id, x, z, { mode: k > 0 && k < 1 ? "stroll" : "stand", phase: ((dd / 1.4) % 1 + 1) % 1, ...f }, ex);
  }
  lado(o: Outfit, id: number, x: number, z: number, v: number, ex: Partial<Act> = {}) { const t = this.t, ph = Math.round((((Math.abs(v) * t) / 1.6 + hash(id)) % 1) * 24) / 24; this.A.push({ z, d: (g, c) => drawAct(g, c, { o, id, x, z, side: true, flip: v < 0, s: { mode: "march", phase: ph, stride: Math.min(1, Math.abs(v) / 1.5), blink: lid(t, id) }, ...ex }) }); }
  s(sp: Sprite, x: number, y: number, z: number, o: Parameters<typeof drawSprite>[6] = {}) { this.A.push({ z, d: (g, c) => drawSprite(g, c, sp, x, y, z, o) }); }
  fx(z: number, d: (g: Ctx2, c: Cam) => void) { this.A.push({ z, d }); }
  frente(d: (g: Ctx2, c: Cam) => void) { this.fr.push(d); }
  dança(o: Outfit, id: number, x: number, z: number, k = 1, f: FrontOpts = {}, ex: Partial<Act> = {}) {
    const t = this.t, s = hash(id) * 6.3, vel = 1.5 + hash(id + 1) * 0.7, pulo = Math.max(0, Math.sin(t * vel * 6.28 + s)) * 0.12 * k;
    this.p(o, id, x + Math.sin(t * 1.3 + s) * 0.2 * k, z, { mode: "stroll", phase: ((t * vel + s) % 1 + 1) % 1, wave: Math.sin(t * 4.6 + s) * k, armB: Math.sin(t * 3.7 + s * 2) * 0.95 * k, hip: Math.sin(t * 5.2 + s) * 4 * k,
      tilt: Math.sin(t * 2.6 + s) * 9 * k, headTilt: Math.sin(t * 4.1 + s) * 11 * k, look: Math.sin(t * 1.7 + s) * 0.6, expr: "fear", parado: true, ...f } as any, { ...(pulo > 0.01 && ex.y === undefined ? { y: pulo, shadow: 0 } : {}), ...ex });
  }
  multidão(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, dança = 1, f: (i: number) => FrontOpts = () => ({}), ex: Partial<Act> = {}, y = 0) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 7.1)), z = lerp(z0, z1, hash(seed + i * 3.7)); const e2 = y ? { y, ...ex } : ex;
      if (dança) this.dança(camp(i + seed), 200 + i + seed, x, z, dança * (0.55 + 0.45 * hash(i)), f(i), e2); else this.p(camp(i + seed), 200 + i + seed, x, z, { look: Math.sin(i) * 0.6, ...f(i) }, e2); }
  }
}

// ---------------- planos ----------------
type Enq = "geral" | "medio" | "close" | "rosto" | "alto" | "baixo" | "pes" | "multi";
const ENQ: Record<Enq, [number, number, number, number]> = { geral: [10, 2.3, 46, -40], medio: [5.2, 1.55, 38, 0], close: [2.6, 1.5, 32, 0], rosto: [2.0, 1.5, 26, 0], alto: [15, 8, 48, -280], baixo: [4.6, 0.65, 44, 170], pes: [2.3, 0.4, 30, -280], multi: [12, 4.4, 48, -150] };
type Mov = "in" | "out" | "esq" | "dir" | "sobe" | "desce" | "fixo";
type Plano = { f: number; set: string | null; x: number; z: number; e: Enq; m: Mov; k?: string; a: (A: Sc, t: number, lt: number) => void; hum?: [string, number]; wx?: ["rain" | "snow" | "ash" | "dust", number, number]; fade?: number; d?: number; cy?: number; fov?: number; zs?: number; sub?: number; hits?: number[];
  t0?: number; t1?: number; cam?: (u: number, lt: number) => Cam; placa?: CamM };
const P_ = (f: number, set: string | null, x: number, z: number, e: Enq, m: Mov, a: Plano["a"], o: Partial<Plano> = {}): Plano => ({ f, set, x, z, e, m, a, ...o });
const camDe = (p: Plano, t0: number, t1: number): ((u: number, lt: number) => Cam) => {
  const [d0, y0, fov0, sh0] = ENQ[p.e], d = p.d ?? d0, y = (p.cy ?? y0) + (p.sub ?? 0), fov = p.fov ?? fov0;
  const V = (dd: number, dx = 0, dy = 0, df = 0) => [p.x + dx, y + dy, p.z - dd, fov + df, sh0];
  const [a, b] = p.m === "in" ? [V(d * 1.16), V(d * 0.9, 0, -0.04, -2)] : p.m === "out" ? [V(d * 0.88, 0, 0, -2), V(d * 1.14, 0, 0.1)] : p.m === "esq" ? [V(d, 0.9), V(d * 0.97, -0.7)] : p.m === "dir" ? [V(d, -0.9), V(d * 0.97, 0.7)]
    : p.m === "sobe" ? [V(d, 0, -0.35), V(d * 1.05, 0, 0.5)] : p.m === "desce" ? [V(d * 1.05, 0, 0.6), V(d * 0.95, 0, -0.2)] : [V(d * 1.02), V(d * 0.98, 0.15)];
  const tk = p.k ? W(p.f, p.k) : t0 + (t1 - t0) * 0.3;
  const c = dinT(t0, a, [[Math.max(t0 + 0.1, tk), b]]);
  return p.hits?.length ? soco(c, p.hits.map((h) => [h - t0, 0.1] as [number, number])) : c;
};
const legenda = (A: Sc, txt: string, t0: number, dur = 3) => A.frente((g) => caption(g, txt, A.t - t0, dur));
const titulo = (A: Sc, txt: string, t0: number, dur = 2.2, y = VH * 0.2, size = 104, sub?: string) => A.frente((g) => bigText(g, txt, A.t - t0, dur, y, size, "#f4ead6", sub));
const carimbo = (A: Sc, txt: string, t0: number, x = VW * 0.7, y = VH * 0.25, rot = -0.12, size = 100, cor = "#c42a22") => A.frente((g) => stamp(g, txt, A.t - t0, x, y, rot, size, cor));
const spot = (A: Sc, x: number, z: number, a = 0.4) => A.fx(z + 0.5, (g, c) => { const [sx, sy, s] = P(c, x, 1.0, z); glow(g, sx, sy, 1.8 * s, "rgba(255,230,190,0.9)", a, "source-over"); });
const raio = (A: Sc, t: number, freq = 1.3) => A.frente((g) => { if ((t * freq) % 1 < 0.05) { g.fillStyle = "rgba(230,235,255,0.6)"; g.fillRect(0, 0, VW, VH); } });
const escurece = (A: Sc, k: number, cor = "10,8,20") => A.frente((g) => { g.fillStyle = `rgba(${cor},${k})`; g.fillRect(0, 0, VW, VH); });
const sepia = (A: Sc) => A.frente((g) => { tint(g, "#c8a070", 0.35, "color"); g.fillStyle = "rgba(60,40,20,0.12)"; g.fillRect(0, 0, VW, VH); });
const vela = (A: Sc, x: number, y: number, z: number) => A.fx(z, (g, c) => { const [sx, sy, s] = P(c, x, y, z); g.fillStyle = "#f6efdc"; g.fillRect(sx - 0.025 * s, sy - 0.22 * s, 0.05 * s, 0.22 * s); g.fillStyle = "#ffd25a"; g.beginPath(); g.ellipse(sx, sy - 0.26 * s, 0.018 * s, 0.04 * s, 0, 0, 7); g.fill(); glow(g, sx, sy - 0.26 * s, 0.4 * s * (1 + 0.1 * Math.sin(A.t * 13 + x)), "rgba(255,190,100,0.9)", 0.6); });
const estatua = SP("estatua", 1.4, 3.2, 200, (W) => { W.rect(-0.5, 0, 1.0, 1.2, "#8a7e72", 3); W.ell(0, 2.45, 0.3, 0.34, "#d8cfc0", 2.5); W.poly([[-0.42, 1.2], [0.42, 1.2], [0.3, 2.15], [-0.3, 2.15]], "#c8bca8", 2.5); W.poly([[0.3, 1.9], [0.62, 2.3], [0.5, 2.4], [0.25, 2.05]], "#c8bca8", 2); W.ell(0, 2.85, 0.42, 0.08, "#e8c44a", 2); W.text("S. VITVS", 0, 0.6, 0.18, "#2a1a1a"); });
const altar = SP("altar", 4, 2.6, 160, (W) => { W.rect(-1.6, 0, 3.2, 1.05, "#d8cfc0", 3); W.rect(-1.7, 1.0, 3.4, 0.14, "#c9a24a", 2.5); W.rect(-0.07, 1.14, 0.14, 1.2, "#c9a24a", 2); W.rect(-0.45, 1.95, 0.9, 0.13, "#c9a24a", 2); W.rect(-1.5, 0.2, 3.0, 0.6, "#8a2a2a", 0); });
const mesaLonga = SP("mesaLonga", 6.6, 1.0, 160, (W) => { W.rect(-3.2, 0.72, 6.4, 0.1, "#6e4a2c", 2.5); W.rect(-3.1, 0, 6.2, 0.74, "#2a3a6a", 2.5); W.rect(-3.1, 0.55, 6.2, 0.06, "#c9a24a", 0); for (const x of [-2.2, -0.6, 1.0, 2.4]) W.poly([[x - 0.25, 0.82], [x + 0.25, 0.82], [x + 0.3, 0.85], [x - 0.2, 0.85]], "#f3eee0", 1.5); });
const estante = SP("estante", 3.2, 2.6, 160, (W) => { W.rect(-1.5, 0, 3.0, 2.5, "#4a301c", 3); for (let sh = 0; sh < 5; sh++) { const y = 0.15 + sh * 0.48; W.rect(-1.45, y - 0.04, 2.9, 0.04, "#2e1c10", 1); for (let x = -1.4; x < 1.38;) { const bw = 0.06 + hash(x * 9 + sh) * 0.08, bh = 0.28 + hash(x * 5 + sh) * 0.14; W.rect(x, y, bw, bh, ["#8a2a22", "#2a4a6a", "#3a5a3a", "#b08a3a", "#5a3a5a", "#d8cfb4"][Math.floor(hash(x * 3 + sh) * 6)], 1); x += bw + 0.01; } } });
const carta = SP("carta", 1.6, 1.2, 300, (W) => { W.rect(-0.7, 0, 1.4, 1.05, "#efe4c4", 2.5); W.ell(0, 0.55, 0.32, 0.32, "#d8c89a", 1.5); for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; W.line([[0, 0.55], [Math.cos(a) * 0.32, 0.55 + Math.sin(a) * 0.32]], 1, "#6a5a3a"); } W.text("ASTRA", 0, 0.95, 0.08, "#5a3a1a"); });
const corda = SP("corda", 1.2, 0.3, 300, (W) => { W.line([[-0.5, 0.1], [-0.2, 0.15], [0.1, 0.08], [0.5, 0.12]], 4, "#c9a870"); });
