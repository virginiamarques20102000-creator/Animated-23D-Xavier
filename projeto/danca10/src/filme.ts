// "The Dancing Plague of 1518" — versão de ~10 min. Cenários 3D (placas pré-renderizadas por plano) + personagens 2.5D.
import { Cam, VW, VH, P, Act, drawAct, drawLayer, drawSprite, Sprite, Layer, glow, caption, bigText, stamp, post, tint, weather, fire, clamp, lerp, smooth, easeIn, hash, puff, beam } from "../../medieval2d/src/engine";
import type { Outfit, FrontOpts } from "../../medieval2d/src/toon";
import { dinT, soco } from "../../src/videos/dinamica";
import { extensao, CamM } from "./placa";
import PAL from "../som/palavras.json";

export const OFF = 0.5;
type Pw = { w: string; s: number; e: number };
const FR: Pw[][] = []; { let cur: Pw[] = []; for (const p of PAL as Pw[]) { cur.push(p); if (/[.?!]$/.test(p.w)) { FR.push(cur); cur = []; } } if (cur.length) FR.push(cur); }
export const F = (i: number) => FR[i][0].s + OFF;
const norm = (s: string) => s.toLowerCase().replace(/[^a-z]/g, "");
export const W = (i: number, k: string, n = 0) => { const lst = FR[i].filter((p) => norm(p.w) === k); const p = lst[n] ?? FR[i][Math.floor(FR[i].length * 0.4)]; return p.s + OFF; };
export const FIM_VOZ = FR[FR.length - 1].slice(-1)[0].e + OFF, DUR = Math.ceil(FIM_VOZ + 5);
// ---------------- elenco ----------------
const lid = (t: number, i: number) => { const per = 2.4 + 1.6 * hash(i), k = Math.floor(((t + hash(i + 3) * per) % per) * 30); return k < 4 ? [0.5, 1, 1, 0.5][k] : 0; };
const TROF: Outfit = { jacket: "#7a3a4a", pants: "#7a3a4a", boots: "#3a2a20", hat: "hood", cap: "#efe8da", dress: "#7a3a4a", belt: "#c9b48a" };
const MARIDO: Outfit = { jacket: "#5a4a3a", pants: "#3a3028", boots: "#2a2018", hat: "hood", cap: "#6a5040", beard: "#4a3020" };
const CAMP: Outfit[] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map((i) => {
  const j = ["#6a5040", "#4a5a6a", "#7a6a3a", "#5a3a3a", "#3e5a44", "#8a6a4a", "#5a4a6a", "#7a4a2a", "#4a4a3a", "#6a3a2a"][i];
  if (i % 3 === 1) return { jacket: j, pants: j, boots: "#2a2018", hat: "hood", cap: ["#efe8da", "#d8cfbe", "#e8e0cc"][i % 3], dress: j };
  if (i === 5) return { jacket: j, pants: "#3a3028", boots: "#2a2018", hat: "hood", cap: "#e8e0cc", build: "kid" as any, dress: j };
  if (i === 8) return { jacket: j, pants: "#3a3028", boots: "#2a2018", hat: "hair", hair: "#6a4a2a", build: "kid" as any };
  return { jacket: j, pants: "#3a3028", boots: "#2a2018", hat: i % 2 ? "hair" : "hood", hair: ["#3a2a1e", "#6a4a2a", "#2a2420"][i % 3], cap: ["#5a6a3a", "#7a3a2a", "#4a4a6a"][i % 3], beard: i === 4 ? "#3a2a1e" : undefined, moustache: i === 7 ? "#3a2a1e" : undefined };
});
const camp = (i: number) => CAMP[((i % CAMP.length) + CAMP.length) % CAMP.length];
const MEDICO: Outfit = { jacket: "#2a2228", pants: "#2a2228", boots: "#1a1416", dress: "#3a1a2a", hat: "cap", cap: "#7a1a2a", beard: "#d8d4cc", moustache: "#d8d4cc", glasses: true };
const MEDICO2: Outfit = { jacket: "#1e2a3a", pants: "#1e2a3a", boots: "#1a1416", dress: "#1e2a3a", hat: "cap", cap: "#1a1a2a", moustache: "#3a2a1e" };
const CONS: Outfit[] = ["#2a3a6a", "#5a1a2a", "#2a4a3a"].map((c, i) => ({ jacket: c, pants: c, boots: "#1a1416", dress: c, hat: "cap", cap: "#1a1a2a", scarf: "#c9a24a", moustache: i !== 1 ? "#3a2a1e" : undefined, beard: i === 1 ? "#8a8a8a" : undefined, build: i === 2 ? "stout" as any : undefined }));
const MUSICO: Outfit[] = [{ jacket: "#b8323a", pants: "#e8c44a", boots: "#3a2a20", hat: "cap", cap: "#e8c44a" }, { jacket: "#3a6aa8", pants: "#b8323a", boots: "#3a2a20", hat: "cap", cap: "#b8323a" }];
const FORTE: Outfit = { jacket: "#6a5a4a", pants: "#3a3028", boots: "#2a2018", hat: "hair", hair: "#2a2420", build: "stout" as any, beard: "#2a2420" };
const PADRE: Outfit = { jacket: "#4a3424", pants: "#4a3424", boots: "#2a1e16", dress: "#4a3424", hat: "hood", cap: "#5a4030", belt: "#e8dcc0" };
const GUARDA: Outfit = { jacket: "#7a828c", pants: "#3a3a44", boots: "#2a2420", hat: "nasal", moustache: "#3a2a1e", belt: "#4a3020", sash: "#8a2a2a" };
const vermelhos = (o: Outfit): Outfit => ({ ...o, boots: "#c0202a" });
const SP = (key: string, w: number, h: number, ppm: number, paint: Sprite["paint"]): Sprite => ({ key, w, h, ppm, paint });
const SPR = {
  porta: SP("porta", 1.6, 2.8, 300, (W) => { W.rect(-0.6, 0, 1.2, 2.2, "#5a3a24", 3); W.ell(0, 2.2, 0.6, 0.4, "#5a3a24", 3, 0, Math.PI); for (const x of [-0.3, 0, 0.3]) W.line([[x, 0.1], [x, 2.3]], 1.5, "rgba(20,10,5,0.4)"); W.ell(0.4, 1.0, 0.05, 0.05, "#c9a24a", 1); }),
  portaAberta: SP("portaA", 1.6, 2.8, 300, (W) => { W.rect(-0.6, 0, 1.2, 2.2, "#1a1210", 3); W.ell(0, 2.2, 0.6, 0.4, "#1a1210", 3, 0, Math.PI); W.poly([[-0.6, 0], [-0.95, 0.1], [-0.95, 2.4], [-0.6, 2.55]], "#5a3a24", 2.5); }),
  pao: SP("paoB", 0.5, 0.3, 500, (W) => { W.ell(0, 0.1, 0.2, 0.1, "#c07a36", 2.5); for (const x of [-0.08, 0, 0.08]) W.line([[x - 0.02, 0.16], [x + 0.02, 0.1]], 2, "#f4d8a0"); }),
  paoErgot: SP("paoE", 0.5, 0.3, 500, (W) => { W.ell(0, 0.1, 0.2, 0.1, "#8a6a4a", 2.5); for (let i = 0; i < 9; i++) W.ell(-0.14 + hash(i) * 0.28, 0.06 + hash(i * 3) * 0.1, 0.018, 0.012, "#1a1418", 0); }),
  moeda: SP("moeda", 0.1, 0.1, 600, (W) => W.ell(0, 0.05, 0.04, 0.04, "#ffd24a", 1.5)),
  cama: SP("cama", 2.4, 0.8, 250, (W) => { W.rect(-1.1, 0, 2.2, 0.35, "#c8b080", 2.5); for (let i = 0; i < 20; i++) W.line([[-1.1 + i * 0.11, 0.35], [-1.05 + i * 0.11, 0.45]], 1.5, "#d8c08a"); W.ell(-0.75, 0.45, 0.25, 0.1, "#e8dcc0", 2); }),
  cruz: SP("cruz", 1.2, 3, 200, (W) => { W.rect(-0.1, 0, 0.2, 2.8, "#5a3a24", 2.5); W.rect(-0.55, 1.9, 1.1, 0.2, "#5a3a24", 2.5); }),
  tambor: SP("tambor", 0.8, 0.7, 300, (W) => { W.poly([[-0.3, 0], [0.3, 0], [0.3, 0.45], [-0.3, 0.45]], "#b8323a", 2.5); W.ell(0, 0.45, 0.3, 0.08, "#e8dcc0", 2); for (let i = 0; i < 4; i++) W.line([[-0.3 + i * 0.2, 0.45], [-0.2 + i * 0.2, 0]], 1.5, "#e8c44a"); }),
  mesaJogo: SP("mesaJ", 1.6, 1.0, 300, (W) => { W.rect(-0.7, 0.68, 1.4, 0.08, "#6e4a2c", 2.5); for (const x of [-0.62, 0.55]) W.rect(x, 0, 0.07, 0.68, "#4e321c", 2); for (const x of [-0.3, 0.1, 0.35]) W.rect(x, 0.76, 0.1, 0.1, "#f4efe6", 1.5); }),
  dado: SP("dado", 0.2, 0.2, 600, (W) => { W.rect(-0.05, 0, 0.1, 0.1, "#f4efe6", 1.5); W.ell(0, 0.05, 0.012, 0.012, "#121118", 0); }),
  carroca: SP("carroca", 4.4, 2.2, 160, (W) => { W.rect(-1.6, 0.6, 3.2, 0.7, "#8a5a34", 3); for (let x = -1.5; x < 1.6; x += 0.3) W.line([[x, 0.65], [x, 1.25]], 1.5, "rgba(40,20,8,0.35)"); for (const x of [-1.0, 1.0]) { W.ell(x, 0.45, 0.45, 0.45, "#6a4426", 3); W.ell(x, 0.45, 0.08, 0.08, "#3a2a1a", 1.5); for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2; W.line([[x, 0.45], [x + Math.cos(a) * 0.4, 0.45 + Math.sin(a) * 0.4]], 1.5, "#3a2a1a"); } } W.line([[1.6, 0.9], [2.2, 0.8]], 3, "#6a4426"); }),
  cavalo: SP("cavalo", 2.4, 2.0, 180, (W) => { W.ell(0, 1.15, 0.75, 0.35, "#7a5034", 3); W.poly([[0.55, 1.25], [0.95, 1.85], [1.15, 1.8], [0.85, 1.15]], "#7a5034", 3); W.ell(1.12, 1.78, 0.2, 0.13, "#7a5034", 3); W.poly([[0.6, 1.4], [0.9, 1.95], [0.75, 1.5]], "#3a2418", 2);
    for (const x of [-0.55, -0.35, 0.35, 0.55]) W.line([[x, 0.95], [x, 0.05]], 6, "#6a4428"); W.line([[-0.75, 1.2], [-1.0, 0.7]], 4, "#3a2418"); W.ell(1.2, 1.8, 0.03, 0.03, "#121118", 0); }),
  livro: SP("livro", 1.6, 0.9, 400, (W) => { W.poly([[-0.7, 0.05], [0, 0.0], [0.7, 0.05], [0.7, 0.8], [0, 0.75], [-0.7, 0.8]], "#efe4c4", 2.5); W.line([[0, 0], [0, 0.75]], 2.5, "#8a7a5a");
    for (let k = 0; k < 9; k++) { W.line([[-0.62, 0.66 - k * 0.065], [-0.08, 0.66 - k * 0.065]], 1.2, "#5a4a3a"); W.line([[0.08, 0.66 - k * 0.065], [k === 3 ? 0.4 : 0.62, 0.66 - k * 0.065]], 1.2, "#5a4a3a"); } W.text("1518", 0.35, 0.4, 0.12, "#8a2a22"); }),
  palcoPessoas: null as any,
};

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

const TROF_Z = 12, RUA = "rua:noite";
const SH: Plano[] = [
  // ===================== GANCHO =====================
  P_(0, RUA, 0, TROF_Z, "medio", "in", (A, t) => { A.dança(TROF, 1, 0, TROF_Z, 0.9, { expr: "dazed" }); spot(A, 0, TROF_Z, 0.35); }, { k: "dancing", hum: ["#2a3a6a", 0.2] }),
  P_(1, RUA, 0, TROF_Z, "pes", "fixo", (A, t) => { A.dança(TROF, 1, 0, TROF_Z, 1.0, { expr: "pained" }); titulo(A, "1 HOUR", F(1), 0.8, VH * 0.2, 120); titulo(A, "1 DAY", F(2), 0.75, VH * 0.2, 120); titulo(A, "WEEKS", F(3), 1.2, VH * 0.2, 150); }, { hum: ["#2a3a6a", 0.2] }),
  P_(4, RUA, 0.1, TROF_Z, "pes", "in", (A, t) => { A.dança(TROF, 1, 0, TROF_Z, 1.2, { expr: "pained" }); A.fx(TROF_Z - 0.1, (g, c) => { for (const s of [-1, 1]) { const [sx, sy, sc] = P(c, s * 0.15, 0.03, TROF_Z); glow(g, sx, sy, 0.16 * sc * (1 + 0.3 * Math.sin(t * 8 + s)), "rgba(255,30,20,0.9)", 0.75); } }); }, { d: 2.0, hum: ["#4a0a10", 0.3] }),
  P_(5, RUA, 0, TROF_Z, "rosto", "in", (A, t) => { A.dança(TROF, 1, 0, TROF_Z, t > F(6) ? 0.9 : 0.4, { expr: t > F(6) ? "fear" : "dazed", headTilt: 0 }); }, { k: "begging", hum: ["#2a3a6a", 0.25] }),
  P_(7, "praca:noite", 0, 12, "multi", "out", (A, t) => { A.dança(TROF, 1, 0, 9, 1); A.multidão(110, -13, 13, 5, 22, 11, 1); for (const x of [-10, 10]) A.fx(20, (g, c) => fire(g, c, t, x, 2.4, 20, 0.3, x)); }, { k: "hundreds" }),
  P_(8, "catedral:noite", 0, 8, "baixo", "sobe", (A, t) => { A.p(PREGADOR, 30, 0, 8, { expr: "shout", wave: 0.9 + 0.1 * Math.sin(t * 6), look: 0 }); raio(A, t, 1.6); carimbo(A, "CURSE?", F(8) + 0.2, VW * 0.72, VH * 0.3); }, { hum: ["#1a1030", 0.35] }),
  P_(9, "campo:nublado", 0, 9, "geral", "in", (A, t) => { A.multidão(14, -5, 5, 7, 11, 41, 0, () => ({ expr: "fear", headTilt: -10, look: 0 })); raio(A, t, 1.1); escurece(A, 0.3); }, { wx: ["rain", 320, 0.6], k: "god" }),
  P_(10, "praca:tarde", 0, 10, "medio", "in", (A, t) => { A.multidão(16, -4, 4, 9, 13, 61, 0, () => ({ expr: "fear", headTilt: -8, look: 0 })); A.frente((g) => glow(g, VW / 2, VH * 0.05, VW * 0.5, "rgba(140,255,160,0.7)", 0.22 + 0.1 * Math.sin(t * 3))); }, { k: "stranger" }),
  P_(11, "medicos", 0, 2.6, "close", "in", (A, t) => { A.s(SPR.livro, 0, 0.83, 2.2, { sc: 1.1 }); A.s(mesaLonga, 0, 0, 2.3); vela(A, -1.2, 0.83, 2.3); vela(A, 1.2, 0.83, 2.3); carimbo(A, "TRUE STORY", F(11) + 0.5, VW * 0.5, VH * 0.25, -0.08, 110); }, { cy: 1.3 }),
  P_(12, "conselho", 0, 3.2, "medio", "in", (A, t) => { CONS.forEach((o, i) => A.p(o, 40 + i, -1.8 + i * 1.8, 3.2, { expr: i === 1 ? "grin" : "stern", look: (1 - i) * 0.5, ...(i === 1 ? fala(t, 41) : {}) })); A.s(mesaLonga, 0, 0, 2.4); escurece(A, 0.25); }, { k: "cure" }),
  P_(14, "cidade:tarde", 0, 40, "alto", "in", (A, t) => { titulo(A, "THE DANCING PLAGUE", F(14) + 0.4, 4.0, VH * 0.42, 130, "Strasbourg · 1518"); }, { e: "geral", d: 58, cy: 9, fov: 52, fov: 50 }),
  // ===================== AS DANÇAS ANTIGAS =====================
  P_(15, "rio:tarde", 0, 20, "geral", "out", (A, t) => { sepia(A); A.multidão(10, -12, 12, 19, 23, 300, 0.7); }, { d: 16, cy: 3 }),
  P_(16, "rio:tarde", 0, 20, "geral", "dir", (A, t) => { sepia(A); A.multidão(26, -14, 14, 18.5, 23, 310, 1); legenda(A, "THE RHINE · 1374", F(16) + 0.3, 3.4); }, { d: 11, cy: 2.2 }),
  P_(17, "catedral:tarde", 0, 7, "medio", "esq", (A, t) => { sepia(A); for (let i = 0; i < 5; i++) { const cai = i === 3 && t > W(17, "collapsing"); if (cai) A.p(camp(i), 320 + i, -3 + i * 1.5, 7 + (i % 2), { mode: "fall", expr: "dazed" }, { rot: -1.45 * easeIn(clamp((t - W(17, "collapsing")) / 0.4)) }); else A.dança(camp(i), 320 + i, -3 + i * 1.5, 7 + (i % 2), 1.2, { expr: i % 2 ? "shout" : "fear" }); } }, { k: "screaming" }),
  P_(18, "catedral:tarde", 0.5, 7, "close", "in", (A, t) => { sepia(A); A.dança(camp(4), 324, 0.5, 7, 1, { expr: "shout" }); titulo(A, "SAINT JOHN'S DANCE", F(18) + 0.2, 2.0, VH * 0.2, 90); }),
  P_(19, "capela", 0, 6.5, "medio", "in", (A, t) => { A.s(estatua, 0, 0, 7.6); A.fx(7.5, (g, c) => beam(g, c, 0, 6, 8.8, Math.PI / 2 + 0.15, 7, 1.4, 0.4)); A.p(PADRE, 31, -2, 6.0, { expr: "fear", look: 0.6 }); titulo(A, "SAINT VITUS", F(20) + 0.1, 2.2, VH * 0.2, 110); }, { hum: ["#2a3260", 0.45],  k: "darker", cy: 1.9 }),
  P_(21, "capela", -1.5, 5.2, "close", "in", (A, t) => { A.p(PREGADOR, 30, -1.5, 5.2, { expr: t > W(21, "angered") ? "shout" : "stern", ...fala(t, 30, 1), look: 0.3 }); A.s(estatua, 1.6, 0, 7.6); vela(A, -0.4, 1.0, 6.5); }, { hum: ["#2a3260", 0.45],  k: "angered" }),
  P_(22, "casa", 0, 2.6, "medio", "in", (A, t) => { A.p(camp(1), 400, -0.9, 2.6, { expr: "fear", look: 0.3, prop: ["vela", 0.6] as any }); A.p(CRIANCA(0), 401, 0.4, 2.4, { expr: "fear", look: -0.4 }); A.p(camp(4), 402, 1.5, 2.8, { expr: "sad", headTilt: -8 }); escurece(A, 0.25); }, { hum: ["#2a3260", 0.45],  k: "fear" }),
  P_(24, "campo", 0, 9, "geral", "dir", (A, t) => { sepia(A); legenda(A, "ERFURT · 1237", F(25) + 0.2, 3.5); for (let i = 0; i < 9; i++) { const x = -10 + i * 1.3 + (t - F(24)) * 1.1; A.dança(CRIANCA(i), 410 + i, x, 9 + (i % 3) * 0.6, 0.9, { expr: i % 2 ? "fear" : "dazed" }); } }, { k: "children", d: 12 }),
  P_(26, "campo:nublado", 0, 6, "rosto", "in", (A, t) => { sepia(A); A.p(CRIANCA(2), 412, 0, 6, { expr: "sad", hip: Math.sin(t * 38) * 1.4, headTilt: Math.sin(t * 31) * 3, parado: true } as any); }, { k: "tremors", cy: 1.0 }),
  P_(27, "rio:tarde", 0, 10, "geral", "in", (A, t) => { sepia(A); legenda(A, "MAASTRICHT · 1278", F(27) + 0.2, 3.5); const c0 = W(27, "collapsed"), q = easeIn(clamp((t - c0) / 0.7));
      A.multidão(26, -1.7, 1.7, 3, 16, 330, 1, () => ({}), { y: 0.42 - q * 1.4 }); if (q > 0) A.frente((g, c) => { for (let k = 0; k < 14; k++) { const a = t - c0; const [sx, sy, s] = P(c, -1.5 + (k % 7) * 0.5, Math.max(0, a * 3 - 4.9 * a * a * 0.4), 5 + Math.floor(k / 7) * 6); puff(g, sx, sy, 0.4 * s * Math.max(0, 1 - a / 1.6), [230, 240, 250], 0.85 * Math.max(0, 1 - a / 1.6)); } }); }, { k: "bridge", d: 13, cy: 3.4, hits: [] }),
  P_(28, "cidade:noite", 0, 40, "alto", "out", (A, t) => { titulo(A, "1237 · 1278 · 1374", F(28) + 0.3, 3.2, VH * 0.3, 90); }, { e: "geral", d: 58, cy: 9, fov: 52 }),
  // ===================== ESTRASBURGO =====================
  P_(30, "cidade", 0, 40, "alto", "in", (A, t) => { legenda(A, "STRASBOURG · 1518", F(30) + 0.3, 3.6); }, { e: "geral", d: 58, cy: 9, fov: 52, k: "strasbourg" }),
  P_(31, "praca", 0, 12, "geral", "dir", (A, t) => { A.andar(MERCADOR, 500, -8, 14, 6, 13, F(31), 7); A.andar(camp(2), 501, 7, 17, -6, 18, F(31), 8); A.p(camp(7), 502, -9, 18, { expr: "grin", ...fala(t, 502) }); A.p(MERCADOR, 503, -7.6, 18.3, { expr: "smile", ...fala(t, 503) }); A.multidão(10, -12, 12, 19, 23, 510, 0, () => ({ expr: "neutral" })); legenda(A, "A FREE IMPERIAL CITY", F(31) + 0.4, 3); }, { k: "richest" }),
  P_(32, "catedral", 0, 13, "baixo", "sobe", (A, t) => { A.p(camp(3), 520, -1.2, 9, { expr: "shock", look: 0, headTilt: -14 }); A.p(CRIANCA(1), 521, 0.2, 9.2, { expr: "shock", headTilt: -16 }); }, { d: 8, cy: 1.2, fov: 54, k: "tallest" }),
  P_(33, "rio", 0, 20, "geral", "esq", (A, t) => { for (let i = 0; i < 4; i++) A.andar(MERCADOR, 530 + i, -12 + i * 6, 19.5, -6 + i * 6, 19.5, F(33) - i, 9); A.s(SPR.carroca, 3, 0, 19.8); A.s(SPR.cavalo, 6, 0, 19.7); }, { d: 12, cy: 2.6, k: "wine" }),
  P_(34, "rua:nublado", 0, 9, "medio", "in", (A, t) => { A.p(camp(5), 540, -1, 9, { expr: "sad", headTilt: -6 }); A.p(PEREGRINO, 541, 1.2, 10, { mode: "sit", expr: "sad" }); escurece(A, 0.15); }, { k: "walls" }),
  P_(35, "campo:nublado", 0, 8, "geral", "in", (A, t) => { A.p(camp(0), 550, -1, 8, { expr: "sad", headTilt: -6 }); A.p(camp(8), 551, 1.2, 8.6, { expr: "pained", armB: 0.6 }); }, { wx: ["snow", 220, 0.6], k: "cold" }),
  P_(36, "campo:nublado", 1, 7, "medio", "esq", (A, t) => { A.p(camp(4), 560, 1, 7, { expr: "shock", look: -0.5, wave: 0.5 }); }, { wx: ["snow", 140, 0.5], hum: ["#6a6a7a", 0.2] }),
  P_(37, "campo", 0, 8, "geral", "out", (A, t) => { A.p(camp(0), 570, 0, 8, { mode: "sit", expr: "sad" }); A.p(camp(6), 571, -1.4, 9, { expr: "sad", headTilt: -10 }); escurece(A, 0.2); }, { k: "again", hum: ["#5a5040", 0.2] }),
  P_(38, "praca", -6, 16, "medio", "dir", (A, t) => { A.p(camp(7), 580, -7, 17, { expr: "stern", prop: ["pao", 0.2] as any }); A.p(camp(1), 581, -5.6, 16.4, { expr: "shock", look: -0.7, facing: -1, prop: ["mao", -0.4] as any }); A.p(CRIANCA(3), 582, -4.6, 16.8, { expr: "sad", look: -0.5 }); titulo(A, "BREAD ×3", W(38, "exploded"), 1.4, VH * 0.2, 96); }, { k: "exploded" }),
  P_(39, "rua:nublado", 0, 9, "medio", "in", (A, t) => { A.s(SPR.cama, -1.2, 0, 9.3); A.p(camp(4), 590, -0.7, 9.2, { mode: "fall", expr: "dazed" }, { rot: -1.5 }); A.p(PADRE, 591, 1.2, 9.6, { expr: "sad", prop: ["vela", 0.2] as any, look: -0.6 }); }, { hum: ["#5a6a4a", 0.25] }),
  P_(40, "rua:nublado", 0, 10, "geral", "esq", (A, t) => { A.p(camp(2), 600, -1.5, 9.6, { mode: "sit", expr: "pained" }); A.p(MERCADOR, 601, 1.6, 10.4, { expr: "pained", armB: 0.4 }); A.andar(PEREGRINO, 602, 3, 12, -3, 11, F(40), 6); }, { hum: ["#5a6a4a", 0.3], k: "syphilis" }),
  P_(41, "catedral", 0, 8, "medio", "in", (A, t) => { A.p(PREGADOR, 610, 0, 9, { expr: "shout", ...fala(t, 610, 1.2) }, { y: 0.6 }); A.multidão(12, -5, 5, 5.5, 7.5, 620, 0, () => ({ expr: "fear", headTilt: -6, look: 0 })); }, { k: "pulpits" }),
  P_(42, "catedral", 0, 9, "close", "in", (A, t) => { A.p(PREGADOR, 610, 0, 9, { expr: "shout", wave: 1, look: 0 }, { y: 0.6 }); carimbo(A, "GOD IS ANGRY", F(42) + 0.1, VW * 0.5, VH * 0.22, -0.06, 96); raio(A, t, 0.7); }, { cy: 2.1, hits: [] }),
  P_(43, "campo:nublado", 0, 10, "geral", "sobe", (A, t) => { A.multidão(16, -6, 6, 8, 13, 630, 0, () => ({ expr: "fear", headTilt: -14, look: 0 })); A.frente((g) => glow(g, VW * 0.5, 0, VW * 0.6, "rgba(255,90,40,0.8)", 0.3)); escurece(A, 0.25); }, { k: "near" }),
  P_(44, "praca:tarde", 0, 11, "medio", "esq", (A, t) => { A.multidão(14, -5, 5, 10, 14, 640, 0, (i) => ({ expr: ["sad", "fear", "nervous", "pained"][i % 4] as any })); }, { k: "afraid" }),
  P_(45, "rua:tarde", 0, 11, "medio", "in", (A, t) => { A.p(camp(1), 650, -1, 11, { expr: "fear", look: 0.7 }); A.p(camp(6), 651, 1, 11.4, { expr: "fear", look: -0.7 }); escurece(A, 0.2); }, { k: "contagious" }),
  // ===================== FRAU TROFFEA =====================
  P_(46, "rua:quente", 0, 15, "medio", "in", (A, t) => { const sai = W(46, "walks"), dança = W(46, "begins");
      if (t < sai) A.p(TROF, 1, 0, 17.3, { expr: "neutral" }, { alpha: 0 }); else if (t < dança) A.p(TROF, 1, 0, lerp(17.3, 15, smooth((t - sai) / 1.6)), { mode: "stroll", phase: (t * 1.4) % 1, expr: "neutral", look: 0 });
      else A.dança(TROF, 1, 0, 15, smooth((t - dança) / 0.6), { expr: "neutral" });
      legenda(A, "JULY 14, 1518", F(46) + 0.3, 3); A.frente((g) => glow(g, VW * 0.85, 0, VW * 0.6, "rgba(255,240,180,1)", 0.25)); }, { k: "troffea", d: 6.5 }),
  P_(47, "rua:quente", 0, 15, "geral", "dir", (A, t) => { A.dança(TROF, 1, 0, 15, 0.8, { expr: "neutral" }); A.p(camp(2), 660, -2.4, 13, { expr: "shock", look: 0.8, facing: 1 }); A.p(camp(9), 661, 2.4, 13.6, { expr: "nervous", look: -0.8 }); carimbo(A, "NO MUSIC", F(47) + 0.15, VW * 0.25, VH * 0.22, -0.14, 84); }),
  P_(49, "rua:quente", 0, 15, "rosto", "in", (A, t) => { A.dança(TROF, 1, 0, 15, 0.35, { expr: "neutral", look: 0, headTilt: 0 }); }, { k: "blank" }),
  P_(51, "rua:quente", 0, 15, "pes", "dir", (A, t) => { A.dança(TROF, 1, 0, 15, 1.2, { expr: "neutral" }); A.fx(15.01, (g, c) => { if ((t * 3) % 1 < 0.15) { const [sx, sy, s] = P(c, 0, 0, 15); puff(g, sx, sy, 0.25 * s, [180, 160, 140], 0.5); } }); }, { k: "pound" }),
  P_(53, "rua:quente", 0, 15, "geral", "sobe", (A, t) => { A.dança(TROF, 1, 0, 15, 0.9, { expr: "neutral" }); for (const [i, x, z, y] of [[0, -2.95, 10, 3.4], [1, 2.95, 11, 3.4], [2, -2.95, 16, 3.4]] as number[][]) A.p(camp(i + 3), 670 + i, x, z, { expr: (["shock", "nervous", "grin"] as any)[i], look: x < 0 ? 0.8 : -0.8 }, { y, shadow: 0 }); }, { k: "shutters", cy: 3 }),
  P_(54, "rua:quente", 0, 13, "medio", "esq", (A, t) => { A.p(camp(7), 680, -1.6, 13, { expr: "laugh", wave: 0.6 }); A.p(camp(1), 681, 0.4, 13.4, { expr: t > F(55) ? "fear" : "grin", wave: t > F(55) ? 0.95 : undefined, look: 0.5 }); A.p(PADRE, 682, 1.8, 13.2, { expr: "sad", wave: t > F(55) ? 0.9 : undefined }); }, { k: "laugh" }),
  P_(56, "rua:quente", 0, 15, "medio", "in", (A, t) => { const chega = smooth((t - F(56)) / 1.2); A.p(MARIDO, 2, lerp(-3, -0.8, chega), 14.6, { mode: chega < 1 ? "stroll" : "stand", phase: (t * 1.6) % 1, expr: "sad", facing: 1, look: 0.8, ...(chega >= 1 ? fala(t, 2, 0.8) : {}) }); A.dança(TROF, 1, 0.6, 15, 0.8, { expr: "neutral" }); }, { k: "begs" }),
  P_(57, "rua:quente", 0.2, 15, "close", "dir", (A, t) => { const puxa = t < F(59); A.p(MARIDO, 2, -0.6, 14.6, { expr: puxa ? "shout" : "shock", facing: 1, look: 0.8, prop: puxa ? ["mao", -0.5 + 0.08 * Math.sin(t * 9)] as any : null, armB: puxa ? 0.5 : -0.6 }); A.dança(TROF, 1, puxa ? 0.6 : 1.0, 15, puxa ? 0.5 : 1, { expr: puxa ? "sad" : "fear" }); }, { k: "calls" }),
  P_(59, "rua:quente", 0.6, 15, "rosto", "in", (A, t) => { A.dança(TROF, 1, 0.6, 15, 0.6, { expr: t > F(60) ? "dazed" : "fear", look: 0 }); }),
  P_(61, "medicos", 0, 2.6, "medio", "in", (A, t) => { A.s(estante, 0, 0, 4.6); A.p(PARACELSO, 700, -0.3, 2.6, { expr: "grin", ...fala(t, 700, 1) }); legenda(A, "PARACELSUS · PHYSICIAN", F(61) + 0.4, 3); }, { k: "paracelsus" }),
  P_(62, "rua:tarde", 0, 15, "medio", "out", (A, t) => { A.dança(TROF, 1, 0, 15, 1.1, { expr: "pained" }); A.p(MARIDO, 2, -1.5, 14.6, { expr: "fear", look: 0.8 }); }, { k: "hard" }),
  P_(63, "rua:tarde", 0, 15, "geral", "fixo", (A, t) => { A.dança(TROF, 1, 0, 15, 0.8, { expr: "dazed" }); const k = smooth((t - W(63, "down")) / 1.0); escurece(A, 0.5 * k, "8,10,40"); }, { k: "sun", d: 13, cy: 3.2 }),
  P_(64, "rua:noite", 0, 15, "pes", "in", (A, t) => { const levanta = W(64, "gets"); if (t < levanta) A.p(TROF, 1, 0, 15, { mode: "fall", expr: "dazed", blink: true }, { rot: -1.52 }); else A.dança(TROF, 1, 0, 15, smooth((t - levanta) / 0.5), { expr: "pained" });
      const manha = smooth((t - W(64, "morning")) / 0.8); A.frente((g) => { g.fillStyle = `rgba(255,220,160,${0.25 * manha})`; g.globalCompositeOperation = "soft-light"; g.fillRect(0, 0, VW, VH); g.globalCompositeOperation = "source-over"; }); titulo(A, "DAY 2", W(64, "morning"), 1.4, VH * 0.18, 96); }, { cy: 0.7, d: 3.4, fov: 40 }),
  P_(65, "rua:quente", 0, 15, "medio", "esq", (A, t) => { A.dança(TROF, 1, 0, 15, 1, { expr: "pained" }); titulo(A, "DAY 4", F(65), 1.0, VH * 0.18, 96); titulo(A, "DAY 6", F(66), 1.4, VH * 0.18, 96); }),
  P_(67, "estrada", 0, 12, "geral", "dir", (A, t) => { const dx = (t - F(67)) * 1.1; A.s(SPR.cavalo, -1.2 + dx + 2.9, 0, 12); A.s(SPR.carroca, -1.2 + dx, 0, 12.05); A.p(TROF, 1, -1.6 + dx, 12.07, { mode: "sit", expr: "dazed", wave: Math.sin(t * 5) }, { y: 0.75 }); A.lado(GUARDA, 710, -4 + dx, 11.4, 1.1); legenda(A, "TO THE SHRINE", F(67) + 0.5, 3); }, { k: "wagon" }),
  P_(68, "rua:tarde", 0, 13, "medio", "in", (A, t) => { A.p(camp(5), 720, 0, 13, { expr: "fear", look: 0, hip: Math.sin(t * 30) * 1.2 }); A.p(camp(2), 721, -1.6, 13.5, { expr: "nervous" }); }, { k: "late", hum: ["#3a1a2a", 0.2] }),
  // ===================== CONTÁGIO =====================
  P_(69, "rua:tarde", 0, 12, "geral", "in", (A, t) => { A.dança(camp(5), 720, 0, 12, smooth((t - F(69) - 0.5) / 0.8), { expr: "fear" }); for (let i = 0; i < 4; i++) A.p(camp(i + 2), 730 + i, -2.5 + i * 1.6, 13.5, { expr: "fear", look: 0.5 }); escurece(A, 0.2); }, { k: "terrifying" }),
  P_(70, "rua", 0, 12, "geral", "out", (A, t) => { const n = t < F(71) ? 2 : t < F(72) ? 5 : 11; for (let i = 0; i < n; i++) { const x = -2.5 + hash(i * 3.3) * 5, z = 9 + hash(i * 1.7) * 6; A.dança(camp(i), 740 + i, x, z, i < 5 ? smooth((t - F(70) - i * 0.35) / 0.5) : 1); }
      titulo(A, "2", F(70) + 0.2, 0.6, VH * 0.2, 90); titulo(A, "5", F(71) + 0.2, 0.8, VH * 0.2, 100); titulo(A, "STRANGERS", F(72) + 0.1, 1.0, VH * 0.2, 100); }),
  P_(73, "praca", 0, 12, "geral", "in", (A, t) => { A.multidão(34, -9, 9, 8, 18, 760, 1); titulo(A, "30+", W(73, "thirty"), 1.5, VH * 0.2, 140, "IN ONE WEEK"); }, { k: "thirty" }),
  P_(74, "praca", 0, 12, "multi", "out", (A, t) => { A.multidão(150, -14, 14, 4, 24, 800, 1); titulo(A, "400", W(74, "four"), 2.2, VH * 0.2, 170, "IN ONE MONTH"); }, { k: "four", d: 15 }),
  P_(75, "praca", 0, 10, "medio", "dir", (A, t) => { A.dança(camp(4), 810, -2.4, 10, 1); A.dança(camp(1), 811, 0, 10.3, 1, { expr: "pained" }); A.dança(CRIANCA(2), 812, 2.4, 10, 1); titulo(A, "MEN", W(75, "men"), 0.6, VH * 0.2, 80); titulo(A, "WOMEN", W(75, "women"), 0.6, VH * 0.2, 80); titulo(A, "CHILDREN", W(75, "children"), 1.0, VH * 0.2, 90); }),
  P_(76, "rua", 0, 11, "medio", "esq", (A, t) => { A.dança({ ...camp(0), jacket: "#4a3a2a" }, 820, -2, 11, 1, { prop: ["sapato", 1.2] as any }); A.dança(camp(1), 821, 0, 11.4, 1); A.dança(camp(3), 822, 2, 11, 1, { expr: "pained" }); }),
  P_(77, "praca:quente", 0, 12, "alto", "in", (A, t) => { A.multidão(60, -12, 12, 6, 22, 830, 1.2); }, { d: 12, cy: 9 }),
  P_(78, "praca:quente", 0, 10, "medio", "in", (A, t) => { const c0 = W(78, "faint"), q = easeIn(clamp((t - c0) / 0.45)); if (q > 0) A.p(camp(4), 840, 0, 10, { mode: "fall", expr: "dazed" }, { rot: -1.45 * q }); else A.dança(camp(4), 840, 0, 10, 1.4, { expr: "pained" }); A.dança(camp(1), 841, 1.8, 10.6, 1.1); A.dança(camp(7), 842, -1.8, 10.8, 1.1); }, { k: "faint", hits: [] }),
  P_(79, "praca:tarde", 0, 10, "rosto", "dir", (A, t) => { A.dança(camp(1), 850, -0.5, 10.2, 1, { expr: "fear" }); A.dança(camp(4), 851, 0.6, 10.4, 1, { expr: "pained" }); }, { d: 2.6, k: "bodies" }),
  P_(80, "rua:quente", 0, 12, "medio", "in", (A, t) => { A.andar(MERCADOR, 860, 0, 6, 0, 10, F(80), 6, { expr: "shock" }); A.multidão(10, -2.8, 2.8, 12, 18, 870, 1); legenda(A, "AUGUST 1518", F(80) + 0.3, 3); }, { d: 7 }),
  P_(81, "praca:quente", 0, 12, "geral", "sobe", (A, t) => { A.multidão(30, -10, 10, 8, 18, 880, 1, () => ({ expr: "pained" })); A.frente((g) => { glow(g, VW * 0.85, 0, VW * 0.7, "rgba(255,230,150,1)", 0.4); for (let i = 0; i < 6; i++) { g.strokeStyle = "rgba(255,240,220,0.08)"; g.lineWidth = 3; g.beginPath(); for (let x = 0; x < VW; x += 40) g.lineTo(x, VH * (0.3 + i * 0.1) + Math.sin(x * 0.01 + t * 3 + i) * 8); g.stroke(); } }); }, { k: "heat" }),
  P_(82, "praca:tarde", 0, 11, "medio", "esq", (A, t) => { A.dança(camp(2), 890, -2, 11, 1, { expr: "sad" }); A.dança(camp(5), 891, 0, 11.3, 1, { expr: "pained", wave: 0.95 }); A.dança(camp(8), 892, 2, 11, 1, { expr: "shout" }); }, { k: "puppets" }),
  P_(83, "casa", 0, 2.6, "medio", "in", (A, t) => { A.dança(camp(1), 900, 0, 2.6, 0.5, { expr: "shout" }); A.p(MARIDO, 901, -1.0, 2.4, { expr: "stern", prop: ["mao", -0.4] as any, look: 0.6 }); A.p(camp(3), 902, 1.0, 2.5, { expr: "sad", armB: 0.6, look: -0.6 }); A.s(corda, 0, 1.0, 2.55); }),
  P_(84, "rua", 0, 12, "medio", "dir", (A, t) => { A.dança(camp(6), 910, 0, 12, 0.8, { expr: "pained", wave: 0.9 }); A.p(FORTE, 911, -0.9, 11.9, { expr: "sad", prop: ["mao", -0.4] as any, look: 0.6 }); }),
  P_(85, "rua", 0, 12, "geral", "esq", (A, t) => { const x = lerp(-2, 2.6, smooth((t - F(85)) / 2)); A.dança(camp(9), 920, x, 12, 1.2, { expr: "fear" }); A.p(camp(2), 921, -1, 13, { expr: "shock", wave: 0.6 }); }),
  P_(86, "rua:noite", 0, 13, "geral", "in", (A, t) => { for (let i = 0; i < 5; i++) A.p(camp(i + 3), 930 + i, -2.4 + i * 1.2, 12.5 + (i % 2), { expr: "fear", look: Math.sin(t + i) * 0.8 }); escurece(A, 0.25); }, { k: "next" }),
  // ===================== REGISTROS =====================
  P_(87, "medicos", 0, 2.6, "close", "in", (A, t) => { A.s(estante, 0, 0, 4.6); A.s(mesaLonga, 0, 0, 2.3); A.s(SPR.livro, 0, 0.83, 2.25, { sc: 1.1 }); vela(A, 1.3, 0.83, 2.3); }, { cy: 1.3, k: "records" }),
  P_(88, "conselho", 0, 3.2, "medio", "dir", (A, t) => { A.p(BRANT, 940, -1.4, 3.4, { expr: "neutral", prop: ["book", 0] as any }); A.p(CONS[0], 941, 0.6, 3.2, { expr: "stern", ...fala(t, 941) }); A.s(mesaLonga, 0, 0, 2.4); legenda(A, "SEBASTIAN BRANT · CITY SECRETARY", W(88, "brant"), 3.4); }, { k: "brant" }),
  P_(89, "capela", 0, 6, "medio", "esq", (A, t) => { A.p(PADRE, 950, -1.2, 6, { expr: "neutral", prop: ["book", 0] as any }); A.p(MEDICO, 951, 0.4, 6.3, { expr: "neutral", ...fala(t, 951) }); A.p(PEREGRINO, 952, 1.8, 6.1, { expr: "neutral", prop: ["paper", 0] as any }); }),
  P_(90, "medicos", 0, 2.6, "rosto", "in", (A, t) => { A.s(carta, 0, 0.83, 2.3, { sc: 1.0 }); A.s(mesaLonga, 0, 0, 2.4); carimbo(A, "DOCUMENTED", F(91) + 0.1, VW * 0.5, VH * 0.28, -0.08, 104); }, { cy: 1.2, d: 1.6 }),
  // ===================== OS MÉDICOS E A "CURA" =====================
  P_(93, "conselho", 0, 3.2, "medio", "in", (A, t) => { CONS.forEach((o, i) => A.p(o, 40 + i, -1.8 + i * 1.8, 3.2, { expr: i === 1 ? "pained" : "nervous", look: (1 - i) * 0.6, ...(i === 0 ? fala(t, 40, 1.2) : {}) })); A.s(mesaLonga, 0, 0, 2.4); }, { k: "desperate" }),
  P_(94, "conselho", 0, 3.2, "geral", "dir", (A, t) => { CONS.forEach((o, i) => A.p(o, 40 + i, -2.4 + i * 1.5, 3.2, { expr: "stern", look: 0.8, facing: 1 })); const ent = smooth((t - W(94, "physicians") + 0.3) / 1.2); A.p(MEDICO, 50, lerp(6, 2.8, ent), 3.0, { mode: ent < 1 ? "stroll" : "stand", phase: (t * 1.4) % 1, expr: "neutral", look: -0.8, facing: -1 }); A.p(MEDICO2, 51, lerp(7, 3.9, ent), 3.4, { mode: ent < 1 ? "stroll" : "stand", phase: (t * 1.4 + 0.3) % 1, expr: "neutral", look: -0.8 }); A.s(mesaLonga, -1, 0, 2.4); }, { k: "physicians", d: 8 }),
  P_(95, "medicos", 0, 2.6, "medio", "in", (A, t) => { A.s(estante, 0, 0, 4.6); A.s(carta, -0.6, 0.83, 2.3); A.s(mesaLonga, 0, 0, 2.4); A.p(MEDICO, 50, -1.2, 2.8, { expr: "neutral", look: 0.6, headTilt: -10 }); A.p(MEDICO2, 51, 1.2, 2.9, { expr: "neutral", prop: ["book", 0] as any, look: -0.4 }); vela(A, 0.3, 0.83, 2.35); }, { hum: ["#2a3260", 0.45],  k: "stars" }),
  P_(96, "conselho", 1, 3.0, "close", "in", (A, t) => { A.p(MEDICO, 50, 1, 3.0, { expr: "grin", ...fala(t, 50, 1.1) }); carimbo(A, "NOT A CURSE", F(96) + 0.4, VW * 0.3, VH * 0.25, -0.1, 90); }),
  P_(97, "medicos", 0, 2.6, "medio", "in", (A, t) => { A.s(estante, 0, 0, 4.6); A.p(MEDICO, 50, -0.6, 2.6, { expr: "grin", wave: 0.85 + 0.1 * Math.sin(t * 7), look: 0.4 }); A.p(MEDICO2, 51, 0.9, 2.8, { expr: "neutral", prop: ["book", 0] as any }); carimbo(A, "HOT BLOOD", W(97, "overheated"), VW * 0.68, VH * 0.24, -0.1, 100); A.frente((g) => glow(g, VW * 0.5, VH * 0.5, VW * 0.6, "rgba(255,60,40,1)", 0.2 * smooth((t - W(97, "overheated")) / 0.4), "soft-light")); }, { k: "overheated" }),
  P_(98, "conselho", 0, 3.2, "medio", "in", (A, t) => { CONS.forEach((o, i) => A.p(o, 40 + i, -1.8 + i * 1.8, 3.2, { expr: t > F(99) ? "shock" : "neutral", look: 0 })); A.s(mesaLonga, 0, 0, 2.4); titulo(A, "DANCE IT OUT", F(99) + 0.2, 1.8, VH * 0.2, 120); }, { k: "simple", hits: [] }),
  P_(100, "cidade:tarde", 0, 40, "alto", "in", (A, t) => {}, { e: "geral", d: 58, cy: 9, fov: 52, k: "unbelievable" }),
  P_(101, "praca", 0, 12, "medio", "out", (A, t) => { A.p(GUARDA, 960, -1.6, 12, { expr: "grin", wave: 0.8, look: 0.5 }); A.dança(camp(3), 961, 0.6, 12.4, 1); A.dança(camp(6), 962, 2.2, 12.2, 1); }),
  P_(102, "conselho", 0, 3.4, "geral", "dir", (A, t) => { A.multidão(10, -6, 6, 1.5, 4.5, 970, 1); A.andar(camp(3), 980, -7, 3.0, -2, 3.0, F(102), 3); legenda(A, "THE GUILD HALLS", F(102) + 0.5, 3); }, { hum: ["#2a3260", 0.45],  d: 8 }),
  P_(103, "praca:palco", 0, 12, "geral", "in", (A, t) => { const k = smooth((t - F(103)) / 2); for (let i = 0; i < 3; i++) A.p(camp(i * 3), 990 + i, -3 + i * 3, 9.4, { expr: "stern", prop: ["hammer", (Math.sin(t * 8 + i) + 1) / 2] as any, look: 0.3 }); legenda(A, "THE HORSE MARKET", F(103) + 0.4, 3); }, { k: "stage" }),
  P_(104, "praca:palco", 0, 12, "medio", "dir", (A, t) => { A.p(MUSICO[0], 1000, -2.6, 12, { expr: "grin", prop: ["tambor", 0.3 + 0.2 * Math.abs(Math.sin(t * 9))] as any, look: 0.3 }, { y: 0.93 }); A.p(MUSICO[1], 1001, 0, 12, { expr: "neutral", prop: ["flauta", 1] as any }, { y: 0.93 }); A.p({ ...MUSICO[0], jacket: "#2a6a3a" }, 1002, 2.6, 12, { expr: "smile", wave: Math.sin(t * 10) * 0.3 + 0.4 }, { y: 0.93 }); }, { k: "drummers", cy: 2.2 }),
  P_(105, "praca:palco", 0, 12, "close", "in", (A, t) => { A.dança(camp(2), 1010, 0, 12, 0.6, { expr: "pained" }, { y: 0.93 }); A.p(FORTE, 1011, -0.9, 11.95, { expr: "stern", prop: ["mao", -0.3] as any, look: 0.5 }, { y: 0.93 }); A.p(FORTE, 1012, 0.9, 11.95, { expr: "stern", armB: 0.7, look: -0.5 }, { y: 0.93 }); }, { k: "strong", cy: 2.3 }),
  P_(106, "praca:palco", 0, 12, "multi", "out", (A, t) => { A.p(MUSICO[0], 1000, -2.6, 12, { expr: "grin", prop: ["tambor", 0.3 + 0.2 * Math.abs(Math.sin(t * 9))] as any }, { y: 0.93 }); A.p(MUSICO[1], 1001, 2.6, 12, { prop: ["flauta", 1] as any }, { y: 0.93 }); for (let i = 0; i < 4; i++) A.dança(camp(i), 1020 + i, -1.2 + i * 0.8, 12.2, 1, {}, { y: 0.93 }); A.multidão(70, -14, 14, 13.5, 24, 1030, 1); A.multidão(20, -13, 13, 4, 8, 1060, 0, () => ({ expr: "grin" })); }, { k: "festival" }),
  P_(108, "praca:palco", 0, 12, "pes", "in", (A, t) => { for (let i = 0; i < 3; i++) A.dança(camp(i + 4), 1040 + i, -0.8 + i * 0.8, 12.1, 1.3, {}, { y: 0.93 + 0.02 * Math.sin(t * 30) }); }, { cy: 1.3, d: 2.6 }),
  P_(109, "praca:palco_tarde", 0, 8, "medio", "esq", (A, t) => { A.multidão(14, -5, 5, 6, 9, 1070, 0, (i) => ({ expr: i % 2 ? "grin" : "shock", headTilt: -6 })); }, { k: "crowds" }),
  P_(110, "praca:palco_tarde", 0, 12, "geral", "in", (A, t) => { A.multidão(34, -10, 10, 9, 20, 1080, 1); carimbo(A, "DISASTER", F(110) + 0.4, VW * 0.5, VH * 0.3, -0.1, 130); }, { hum: ["#5a1a1a", 0.25], k: "disaster", hits: [] }),
  P_(111, "rua", 0, 10, "geral", "dir", (A, t) => { for (let i = 0; i < 8; i++) A.andar(camp(i), 1090 + i, 0, 4 + i * 0.6, (i % 2 ? 1 : -1) * 1.5, 15 + i * 0.4, F(111) - 0.5 + i * 0.25, 4.5, { expr: "nervous" }); A.frente((g) => { const k = (t * 2) % 1; for (let i = 0; i < 6; i++) { g.fillStyle = `rgba(255,240,180,${0.5 * (1 - k)})`; g.font = "bold 60px serif"; g.fillText("♪", VW * (0.66 + 0.05 * i), VH * (0.3 - k * 0.2 + i * 0.04)); } }); }, { k: "draws" }),
  P_(112, "praca:tarde", 0, 12, "alto", "out", (A, t) => { A.multidão(120, -14, 14, 4, 24, 1100, 1.2); }, { d: 13, cy: 9 }),
  P_(113, "praca:quente", 0, 10, "medio", "in", (A, t) => { const c0 = W(113, "collapse"), q = easeIn(clamp((t - c0) / 0.5)); A.dança(camp(1), 1110, 1.4, 10.4, 1, { expr: "pained" }); if (q > 0) A.p(camp(6), 1111, -0.6, 10, { mode: "fall", expr: "dazed" }, { rot: -1.45 * q }); else A.dança(camp(6), 1111, -0.6, 10, 1.3, { expr: "pained" }); A.frente((g) => glow(g, VW * 0.9, 0, VW * 0.7, "rgba(255,230,150,1)", 0.38)); }, { k: "collapse", hits: [] }),
  P_(114, "capela", 0, 4.5, "medio", "in", (A, t) => { A.p(camp(6), 1120, 0.6, 3.8, { mode: "fall", expr: "dazed", blink: true }, { hum: ["#2a3260", 0.45],  rot: -1.55, y: 0.05 }); for (let i = 0; i < 5; i++) vela(A, -1.4 + i * 0.7, 0, 3.4); A.p(PADRE, 1121, 1.8, 4.6, { expr: "sad", headTilt: -10 }); }, { cy: 1.0, k: "wake" }),
  P_(115, "medicos", 0, 2.6, "close", "in", (A, t) => { A.s(SPR.livro, 0, 0.83, 2.25, { sc: 1.1 }); A.s(mesaLonga, 0, 0, 2.3); vela(A, -1.2, 0.83, 2.3); titulo(A, "15 A DAY?", W(115, "fifteen"), 2.2, VH * 0.2, 120); }, { hum: ["#2a3260", 0.45],  cy: 1.3, k: "fifteen" }),
  P_(116, "medicos", 0, 2.6, "medio", "dir", (A, t) => { A.s(estante, 0, 0, 4.6); A.p(MEDICO2, 1130, -0.8, 2.6, { expr: "neutral", prop: ["book", 0] as any }); A.p(BRANT, 1131, 0.9, 2.8, { expr: "stern", ...fala(t, 1131) }); carimbo(A, "HOW MANY?", W(116, "many"), VW * 0.7, VH * 0.24, -0.1, 96); }, { k: "argue" }),
  P_(117, "conselho", 0, 3.2, "close", "in", (A, t) => { A.s(carta, 0, 0.83, 2.6); A.s(mesaLonga, 0, 0, 2.4); carimbo(A, "NO DEATHS RECORDED", F(117) + 0.6, VW * 0.5, VH * 0.25, -0.06, 80, "#3a3a3a"); }, { cy: 1.3, d: 2.2 }),
  P_(118, "praca:tarde", 0, 11, "geral", "esq", (A, t) => { A.multidão(14, -6, 6, 9, 14, 1140, 0.5, () => ({ expr: "pained" })); escurece(A, 0.25); }, { k: "worse" }),
  // ===================== SÃO VITO =====================
  P_(120, "conselho", 0, 3.2, "medio", "in", (A, t) => { CONS.forEach((o, i) => A.p(o, 40 + i, -1.8 + i * 1.8, 3.2, { expr: i === 1 ? "stern" : "nervous", look: 0, wave: i === 1 && t > W(120, "changes") ? 0.9 : undefined, ...(i === 1 ? fala(t, 41) : {}) })); A.s(mesaLonga, 0, 0, 2.4); }, { k: "mind" }),
  P_(121, "capela", 0, 6.5, "medio", "in", (A, t) => { A.s(estatua, 0, 0, 7.6); A.fx(7.5, (g, c) => beam(g, c, 0, 6, 8.8, Math.PI / 2 + 0.15, 7, 1.4, 0.45)); A.multidão(8, -3, 3, 5, 6.5, 1150, 0, () => ({ expr: "fear", headTilt: -8 })); }, { k: "vitus", cy: 1.9 }),
  P_(123, "catedral", 0, 8, "geral", "sobe", (A, t) => { A.multidão(20, -6, 6, 6, 10, 1160, 0, () => ({ expr: "sad", headTilt: -12, mode: "sit" })); A.p(PREGADOR, 1170, 0, 10.5, { expr: "stern", wave: 0.9 }); }, { k: "sorry" }),
  P_(124, "conselho", 0, 3.2, "close", "esq", (A, t) => { A.p(CONS[1], 41, 0, 3.2, { expr: "stern", ...fala(t, 41, 1.2) }); A.s(mesaLonga, 0, 0, 2.4); }, { k: "opposite" }),
  P_(125, "praca:palco", -2, 12, "medio", "in", (A, t) => { const e = smooth((t - F(125) - 0.1) / 0.4); A.p(GUARDA, 1180, lerp(-4.5, -3.2, e), 12, { expr: "stern", prop: ["mao", -0.8 * e] as any, look: 0.6 }, { y: 0.93 }); A.p(MUSICO[0], 1000, -2.2 + e * 0.6, 12.05, { expr: "shock", look: -0.6 }, { y: 0.93, rot: 0.15 * e }); const u = clamp((t - F(125) - 0.4) / 0.6); A.s(SPR.tambor, -1.6 + u * 1.6, 0.93 * (1 - u * u), 11.8, { rot: u * 3 }); carimbo(A, "BANNED", F(125) + 0.3, VW * 0.72, VH * 0.26); }, { cy: 2.3, hits: [] }),
  P_(126, "rua", 0, 12, "medio", "dir", (A, t) => { A.p(GUARDA, 1190, -1.2, 12, { expr: "stern", wave: 0.8, look: 0.5 }); A.p(camp(2), 1191, 0.8, 12.4, { expr: "sad", look: -0.5 }); A.p({ ...MUSICO[1], jacket: "#6a4a7a" }, 1192, 2, 12.2, { expr: "neutral", prop: ["flauta", 0.3] as any }); carimbo(A, "NO DANCING", F(126) + 0.4, VW * 0.3, VH * 0.24, -0.12, 90); }),
  P_(127, "conselho", 0.5, 3.4, "medio", "in", (A, t) => { const v = clamp((t - F(127) - 0.25) / 0.5); A.s(SPR.mesaJogo, 0.6, 0, 3.4, { rot: v * 1.2 }); for (let i = 0; i < 3; i++) A.s(SPR.dado, 0.3 + i * 0.25 + v * i * 0.4, Math.max(0, 0.86 + 1.2 * v - 4 * v * v), 3.3, { rot: v * (5 + i) }); A.p(GUARDA, 1200, 1.8, 3.6, { expr: "stern", prop: ["mao", -0.6] as any, look: -0.6 }); A.p(camp(7), 1201, -0.8, 3.7, { expr: "shock", look: 0.5 }); carimbo(A, "OUTLAWED", F(127) + 0.3, VW * 0.3, VH * 0.25, -0.15, 96); }, { hum: ["#2a3260", 0.45] }),
  P_(128, "rua:tarde", 0, 11, "geral", "dir", (A, t) => { A.andar({ ...camp(1), jacket: "#a83a5a", pants: "#a83a5a", dress: "#a83a5a" }, 1210, 0, 10, 0, 18, F(128), 5); A.p(GUARDA, 1211, -1.4, 11, { expr: "stern", wave: 0.6, look: 0.4 }); }),
  P_(129, "catedral:tarde", 0, 7, "geral", "in", (A, t) => { A.multidão(26, -7, 7, 5, 10, 1220, 0, () => ({ mode: "sit", expr: "sad", headTilt: -14 })); }, { k: "penance" }),
  P_(130, "estrada", 0, 12, "geral", "dir", (A, t) => { const dx = (t - F(130)) * 1.2; for (let k = 0; k < 2; k++) { const x = -6 + dx - k * 6.5, z = 11 + k * 1.5; A.s(SPR.cavalo, x + 2.9, 0, z - 0.05); A.s(SPR.carroca, x, 0, z); for (let j = 0; j < 3; j++) A.p(camp(j + k * 3), 1230 + j + k * 3, x - 1.0 + j * 0.9, z + 0.02, { mode: "sit", expr: j % 2 ? "sad" : "dazed" }, { y: 0.75 }); } A.lado(GUARDA, 1240, -3 + dx, 10.2, 1.2); legenda(A, "ROAD TO SAVERNE", W(130, "saverne"), 3); }, { k: "mountains", d: 11 }),
  P_(131, "estrada:nublado", 0, 30, "alto", "in", (A, t) => { const dx = (t - F(131)) * 1.0; A.s(SPR.cavalo, dx + 2.9, 0, 30); A.s(SPR.carroca, dx, 0, 30.05); }, { e: "geral", d: 26, cy: 4, wx: ["dust", 80, 0.4] }),
  P_(132, "estrada:nublado", 0, 10, "close", "dir", (A, t) => { A.s(SPR.carroca, 0, 0, 10.2); for (let j = 0; j < 3; j++) A.p(camp(j + 2), 1250 + j, -0.9 + j * 0.9, 10.22, { mode: "sit", expr: j % 2 ? "pained" : "dazed", wave: Math.sin(t * 6 + j) * 0.8, hip: Math.sin(t * 20 + j) * 2 }, { y: 0.75 }); }, { k: "twitch", d: 4.2, cy: 1.6 }),
  P_(133, "estrada:nublado", 0, 10, "medio", "esq", (A, t) => { for (let i = 0; i < 6; i++) A.andar(i % 3 ? camp(i) : PEREGRINO, 1260 + i, -1.6 + (i % 3) * 1.4, 7 + Math.floor(i / 3) * 1.6, -1.6 + (i % 3) * 1.4, 13 + Math.floor(i / 3) * 1.6, F(133) - 1, 9, { expr: "sad", headTilt: -8, prop: i === 1 ? ["vela", 0.6] as any : undefined }); }),
  P_(134, "estrada:tarde", 0, 30, "geral", "in", (A, t) => { A.p(PEREGRINO, 1270, 0, 12, { expr: "sad", headTilt: -6, look: 0 }); A.frente((g) => glow(g, VW * 0.62, VH * 0.35, VW * 0.3, "rgba(255,210,150,1)", 0.35)); }, { d: 24, cy: 3, k: "hope" }),
  P_(135, "capela", 0, 6.2, "medio", "in", (A, t) => { A.s(altar, 0, 0, 8.3); A.s(estatua, 3.2, 0, 8.2); A.p(PADRE, 30, 0, 7.2, { expr: "neutral", wave: 0.85 + 0.05 * Math.sin(t * 2), look: 0 }); A.multidão(8, -3.5, 3.5, 4.5, 5.6, 1280, 0, () => ({ expr: "sad", headTilt: -6 })); for (const x of [-1.3, -0.9, 0.9, 1.3]) vela(A, x, 1.14, 8.2); }, { k: "masses" }),
  P_(136, "capela", 0, 5.4, "close", "dir", (A, t) => { A.p(PADRE, 30, 0.9, 5.6, { expr: "neutral", prop: t > W(136, "oil") - 0.3 ? ["frasco", 1.6] as any : ["sapato", 1.3] as any, look: -0.6, facing: -1 }); A.p(vermelhos(TROF), 1, -0.6, 5.4, { expr: "sad", look: 0.6, headTilt: -5 }); carimbo(A, "RED SHOES", W(136, "shoes"), VW * 0.28, VH * 0.25, -0.1, 90); }, { k: "shoes" }),
  P_(137, "capela", 0, 6.5, "alto", "fixo", (A, t) => { const ang = (t - F(137)) * 0.9; for (let i = 0; i < 7; i++) { const a = ang + (i / 7) * Math.PI * 2; A.p(vermelhos(i ? camp(i) : TROF), i ? 1290 + i : 1, Math.cos(a) * 2.6, 6.2 + Math.sin(a) * 1.0, { mode: "stroll", phase: (t * 1.2 + i * 0.3) % 1, expr: "sad", headTilt: -6, prop: ["vela", 0.6] as any }); } A.s(altar, 0, 0, 8.3); A.p(PADRE, 30, 0, 7.6, { expr: "neutral", wave: 0.9 }); }, { e: "geral", d: 9.5, cy: 2.6 }),
  P_(138, "capela", 0, 6, "medio", "in", (A, t) => { const k = 1 - smooth((t - F(138)) / 3); for (let i = 0; i < 5; i++) A.dança(vermelhos(i ? camp(i + 3) : TROF), i ? 1300 + i : 1, -2 + i, 6 + (i % 2) * 0.4, k * 0.8, { expr: k < 0.3 ? "relief" : "sad" }); A.fx(8.9, (g, c) => beam(g, c, 0, 7.5, 8.9, Math.PI / 2 + 0.1, 8, 2.2, 0.4 * (1 - k))); }, { k: "slowly" }),
  P_(140, "cidade", 0, 40, "alto", "out", (A, t) => { legenda(A, "SEPTEMBER 1518", F(140) + 0.3, 3); }, { e: "geral", d: 58, cy: 9, fov: 52 }),
  P_(142, "rua:tarde", 0, 13, "geral", "in", (A, t) => { A.p(camp(2), 1310, -0.8, 13, { expr: "sad", headTilt: -4, ...fala(t, 1310, 0.6) }); A.p(CRIANCA(1), 1311, 0.6, 12.6, { expr: "fear", look: -0.4 }); }, { k: "memory" }),
  P_(143, "medicos", 0, 2.6, "medio", "dir", (A, t) => { A.s(estante, 0, 0, 4.6); A.p(MEDICO2, 1320, 0, 2.6, { expr: "neutral", prop: ["book", 0] as any }); titulo(A, "\"SAINT VITUS' DANCE\"", W(143, "vitus"), 2.6, VH * 0.2, 90, "chorea"); }, { k: "vitus" }),
  P_(144, "cidade:noite", 0, 40, "alto", "in", (A, t) => {}, { e: "geral", d: 58, cy: 9, fov: 52, k: "warning" }),
  // ===================== AS TEORIAS =====================
  P_(145, null, 0, 3, "medio", "in", (A, t) => { titulo(A, "WHAT REALLY HAPPENED?", F(145) + 0.05, 2.8, VH * 0.45, 110); }),
  P_(147, "campo:nublado", 0, 6, "medio", "in", (A, t) => { A.p(camp(0), 1330, -1.4, 6.5, { expr: "neutral", prop: ["pao", 0.3] as any }); A.s(SPR.paoErgot, 0.6, 1.4, 5.6, { sc: 1.3 }); }, { k: "poisoned" }),
  P_(148, "campo:nublado", 0.5, 5.6, "rosto", "in", (A, t) => { A.s(SPR.paoErgot, 0.5, 1.45, 5.6, { sc: 1.6 }); titulo(A, "ERGOT", W(148, "ergot"), 2.0, VH * 0.2, 120, "a toxic fungus of rye"); A.frente((g) => glow(g, VW * 0.5, VH * 0.5, VW * 0.4, "rgba(160,60,200,1)", 0.15 + 0.05 * Math.sin(t * 5), "soft-light")); }, { k: "ergot", cy: 1.45 }),
  P_(149, "casa", 0, 2.6, "medio", "esq", (A, t) => { A.p(camp(3), 1340, -0.6, 2.6, { mode: "sit", expr: "pained" }); A.frente((g) => { g.strokeStyle = "rgba(60,20,80,0.25)"; g.lineWidth = 40; g.beginPath(); g.arc(VW * 0.45, VH * 0.6, 200 + Math.sin(t * 4) * 20, 0, 7); g.stroke(); }); }),
  P_(150, "casa", 0, 2.6, "medio", "in", (A, t) => { A.p(camp(3), 1340, -1.6, 2.6, { mode: "sit", expr: "pained" }); A.dança(camp(5), 1341, 1.4, 2.2, 1, { expr: "fear" }); A.frente((g) => { const k = smooth((t - W(150, "dance")) / 0.3); if (k > 0) { g.strokeStyle = "#c42a22"; g.lineWidth = 22; g.beginPath(); g.moveTo(VW * 0.55, VH * 0.2); g.lineTo(VW * 0.55 + VW * 0.3 * k, VH * 0.2 + VH * 0.6 * k); g.moveTo(VW * 0.85, VH * 0.2); g.lineTo(VW * 0.85 - VW * 0.3 * k, VH * 0.2 + VH * 0.6 * k); g.stroke(); } }); }, { k: "walk", d: 6 }),
  P_(151, "capela", 0, 6, "geral", "in", (A, t) => { for (let i = 0; i < 6; i++) { const a = t * 0.6 + i; A.p(PREGADOR, 1350 + i, Math.cos(a) * 2, 6 + Math.sin(a) * 0.8, { mode: "stroll", phase: (t + i * 0.2) % 1, expr: "stern", prop: ["vela", 0.6] as any }); } carimbo(A, "A CULT?", F(151) + 0.6, VW * 0.72, VH * 0.24, -0.1, 100); }, { hum: ["#2a3260", 0.45] }),
  P_(152, "praca:tarde", 0, 10, "medio", "in", (A, t) => { A.dança(camp(1), 1360, -1.2, 10, 1, { expr: "fear" }); A.dança(camp(4), 1361, 1.2, 10.3, 1, { expr: "pained" }); }, { k: "celebrating" }),
  P_(153, "praca:tarde", 0, 10, "rosto", "in", (A, t) => { A.dança(camp(1), 1360, 0, 10, 0.5, { expr: t > F(154) ? "shout" : "fear", wave: t > F(154) ? 0.95 : undefined }); }, { hits: [] }),
  P_(155, "medicos", 0, 2.6, "medio", "in", (A, t) => { A.s(estante, 0, 0, 4.6); A.p({ ...MEDICO2, cap: "#3a2a4a" }, 1370, 0.3, 2.6, { expr: "neutral", prop: ["book", 0] as any, look: -0.3, ...fala(t, 1370, 0.5) }); }, { k: "stranger" }),
  P_(156, null, 0, 3, "medio", "in", (A, t) => { carimbo(A, "MASS PSYCHOGENIC ILLNESS", F(156) + 0.3, VW * 0.5, VH * 0.45, -0.05, 76, "#e8d8b8"); }),
  P_(157, null, 0, 3.2, "medio", "in", (A, t) => { A.p(camp(0), 1380, -1.8, 3.2, { expr: "sad", mode: "sit" }); A.p(camp(2), 1381, 0, 3.2, { expr: "pained" }); A.p(camp(4), 1382, 1.8, 3.2, { expr: "fear" }); for (const x of [-1.8, 0, 1.8]) spot(A, x, 3.2, 0.45); titulo(A, "HUNGER", W(157, "hunger"), 0.9, VH * 0.82, 70); titulo(A, "DISEASE", W(157, "disease"), 0.9, VH * 0.82, 70); titulo(A, "STRESS", W(157, "stress"), 0.9, VH * 0.82, 70); titulo(A, "BELIEF", W(157, "curse"), 1.4, VH * 0.82, 80); }, { k: "curse" }),
  P_(158, RUA, 0, TROF_Z, "medio", "in", (A, t) => { A.dança(TROF, 1, 0, TROF_Z, smooth((t - F(158)) / 0.6)); spot(A, 0, TROF_Z, 0.45); }),
  P_(159, "rua:noite", 0, 12, "geral", "out", (A, t) => { A.dança(TROF, 1, 0, 12, 1); for (let i = 0; i < 9; i++) A.dança(camp(i), 1390 + i, -2.6 + hash(i) * 5.2, 9 + hash(i * 3) * 8, smooth((t - F(159) - i * 0.3) / 0.6)); }),
  P_(160, null, 0, 3, "medio", "in", (A, t) => { titulo(A, "FEAR BECAME THE DISEASE", F(160) + 0.1, 2.4, VH * 0.45, 96); }),
  P_(161, "cidade:tarde", 0, 40, "alto", "out", (A, t) => {}, { e: "geral", d: 58, cy: 9, fov: 52 }),
  P_(162, "conselho", 0, 3.2, "medio", "dir", (A, t) => { for (let i = 0; i < 5; i++) A.p(ALUNO(i), 1400 + i, -2.4 + i * 1.2, 3.2 + (i % 2) * 0.4, { expr: i < 2 && t > W(162, "laugh") ? "laugh" : "neutral", ...(i < 2 && t > W(162, "laugh") ? { tilt: Math.sin(t * 9) * 6, parado: true } as any : {}) }); sepia(A); legenda(A, "TANGANYIKA · 1962", F(162) + 0.4, 3.4); }, { k: "laugh" }),
  P_(163, "campo", 0, 9, "geral", "dir", (A, t) => { sepia(A); for (let i = 0; i < 10; i++) A.p(ALUNO(i), 1410 + i, -6 + i * 1.3, 9 + (i % 3) * 0.6, { expr: "laugh", tilt: Math.sin(t * 8 + i) * 7, parado: true } as any); }),
  P_(164, "conselho", 0, 3.2, "medio", "in", (A, t) => { sepia(A); A.s(mesaLonga, 0, 0, 2.4); carimbo(A, "CLOSED", F(164) + 0.2, VW * 0.5, VH * 0.3, -0.1, 120); carimbo(A, "NO POISON FOUND", F(165) + 0.2, VW * 0.5, VH * 0.6, 0.06, 80, "#3a3a3a"); }),
  // ===================== FIM =====================
  P_(166, "cidade:noite", 0, 40, "alto", "in", (A, t) => { titulo(A, "500 YEARS LATER", W(166, "years"), 2.2, VH * 0.2, 90); }, { e: "geral", d: 58, cy: 9, fov: 52 }),
  P_(167, "rua:noite", 0, TROF_Z, "rosto", "in", (A, t) => { A.dança(TROF, 1, 0, TROF_Z, 0.4, { expr: "dazed" }); }),
  P_(168, "praca:noite", 0, 12, "multi", "out", (A, t) => { A.multidão(90, -13, 13, 6, 22, 1420, 1); titulo(A, "WOULD WE BE ANY DIFFERENT?", W(168, "would"), 2.8, VH * 0.22, 84); }, { d: 12 }),
  P_(169, RUA, 0, TROF_Z, "medio", "in", (A, t) => { A.dança(TROF, 1, 0, TROF_Z, 0.6, { expr: "dazed" }); spot(A, 0, TROF_Z, 0.45);
      A.frente((g) => { const k = smooth((t - FIM_VOZ + 0.4) / 0.8); g.fillStyle = `rgba(8,4,10,${0.82 * k})`; g.fillRect(0, 0, VW, VH); bigText(g, "THE DANCING PLAGUE", t - FIM_VOZ + 0.2, 7, VH * 0.4, 118, "#f4ead6", "Strasbourg · 1518");
        if (t > F(169)) { const a = smooth((t - F(169)) / 0.4) * (1 - k * 0.4); g.save(); g.globalAlpha = a; g.fillStyle = "#c42a22"; g.beginPath(); g.roundRect(VW - 470, VH - 200, 380, 100, 20); g.fill(); g.fillStyle = "#fff"; g.font = "bold 52px DejaVu Serif, serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("SUBSCRIBE", VW - 280, VH - 150); g.restore(); } }); }, { k: "subscribe" }),
];

// ---------------- tempos, câmeras e placas ----------------
SH.forEach((s, i) => { s.t0 = i === 0 ? 0 : F(s.f) - 0.07; });
SH.forEach((s, i) => { s.t1 = i + 1 < SH.length ? SH[i + 1].t0! : DUR + 1; s.cam = camDe(s, s.t0!, Math.min(s.t1!, DUR)); });
// câmera da placa: onde a câmera está a 65 % do plano (depois do golpe principal)
SH.forEach((s) => { const T = Math.min(s.t1!, DUR) - s.t0!, u = s.m === "in" || s.m === "desce" ? 0 : s.m === "out" || s.m === "sobe" ? 1 : 0.5, c = s.cam!(u, T * u); s.placa = { x: c.x, y: c.y, z: c.z, fov: c.fov, shift: c.shift ?? 0 }; });
export const PLACAS = SH.map((s, i) => ({ i, set: s.set, cam: s.placa!, zs: s.zs ?? s.z }));
export const MEIOS = SH.map((s) => +((s.t0! + Math.min(s.t1!, DUR)) / 2).toFixed(2));

const IMG = new Map<string, Promise<HTMLImageElement>>();
const img = (src: string) => { let p = IMG.get(src); if (!p) { p = new Promise((ok, erro) => { const im = new Image(); im.onload = () => ok(im); im.onerror = erro; im.src = src; }); IMG.set(src, p); } return p; };
const PRONTA = new Map<number, { b: HTMLImageElement; f: HTMLImageElement }>();
const carregar = async (i: number): Promise<void> => { try { await carregar0(i); } catch {} };
const carregar0 = async (i: number) => { if (PRONTA.has(i) || !SH[i] || !SH[i].set) return; const n = String(i).padStart(3, "0"); const [b, f] = await Promise.all([img(`placas/${n}_b.jpg`), img(`placas/${n}_f.png`)]); PRONTA.set(i, { b, f }); for (const k of [...PRONTA.keys()]) if (k < i - 2) { PRONTA.delete(k); } };
const camada = (i: number, quem: "b" | "f", im: HTMLImageElement): Layer => {
  const s = SH[i], zs = s.zs ?? s.z, c = s.placa!, zp = quem === "b" ? zs : c.z + 0.5 * (zs - c.z), e = extensao(c, zp);
  return { key: `placa${i}${quem}`, z: zp, x0: e.x0, x1: e.x1, y0: e.y0, y1: e.y1, ppm: im.width / (e.x1 - e.x0), paint: (w) => { w.g.setTransform(1, 0, 0, 1, 0, 0); w.g.drawImage(im, 0, 0, w.g.canvas.width, w.g.canvas.height); } };
};
const desenha = (g: Ctx2, i: number, t: number) => {
  const sh = SH[i], lt = t - sh.t0!, u = clamp(lt / (sh.t1! - sh.t0!)), c = sh.cam!(u, lt);
  c.x += Math.sin(t * 0.7) * 0.012; c.y += Math.sin(t * 0.9 + 1) * 0.008;
  g.fillStyle = "#08060c"; g.fillRect(0, 0, VW, VH);
  const A = new Sc(t), pl = PRONTA.get(i);
  if (pl) { const B = camada(i, "b", pl.b), Fr = camada(i, "f", pl.f); A.A.push({ z: 1e6, d: (gg, cc) => drawLayer(gg, cc, B) }); A.A.push({ z: Fr.z, d: (gg, cc) => drawLayer(gg, cc, Fr) }); }
  else A.fx(1e6, (gg) => { const gr = gg.createRadialGradient(VW / 2, VH * 0.55, 50, VW / 2, VH * 0.55, VW * 0.7); gr.addColorStop(0, "#2a2230"); gr.addColorStop(1, "#08060c"); gg.fillStyle = gr; gg.fillRect(0, 0, VW, VH); });
  sh.a(A, t, lt);
  A.A.sort((a, b) => b.z - a.z).forEach((it) => it.d(g, c));
  if (sh.wx) weather(g, lt, sh.wx[0], sh.wx[1], sh.wx[2]);
  if (sh.set?.includes("noite")) tint(g, "#2a3a7a", 0.32, "multiply");
  if (sh.hum) tint(g, sh.hum[0], sh.hum[1], "multiply");
  A.fr.forEach((d) => d(g, c));
};
let BUF: HTMLCanvasElement | null = null;
export const quadro = (g: Ctx2, t: number) => {
  let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1;
  desenha(g, i, t);
  const f = SH[i].fade ?? 0.12;
  if (f && i > 0 && t - SH[i].t0! < f && PRONTA.has(i - 1)) { if (!BUF) { BUF = document.createElement("canvas"); BUF.width = VW; BUF.height = VH; } const b = BUF.getContext("2d")!; b.setTransform(1, 0, 0, 1, 0, 0); desenha(b, i - 1, t); g.save(); g.globalAlpha = 1 - smooth((t - SH[i].t0!) / f); g.drawImage(BUF, 0, 0); g.restore(); }
  post(g, t, 0.45);
  if (t < 0.4) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.4})`; g.fillRect(0, 0, VW, VH); }
};
/** antes de desenhar o quadro t, garante as placas do plano (e já pede as do próximo) */
export const preparar = async (t: number) => { let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1; await carregar(i); if (i > 0 && t - SH[i].t0! < 0.15) await carregar(i - 1); carregar(i + 1); };
