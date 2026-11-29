// "The Dancing Plague of 1518" — 16:9, ~3 min. Motor 2.5D (bonecos do vídeo do Hitler + figurinos medievais) sobre
// cenários pintados. Um plano por frase (ou grupo de frases curtas); nenhum plano repete lugar + ação + câmera.
import { Cam, VW, VH, P, Act, drawAct, drawLayer, drawGround, drawSprite, Sprite, skyGrad, fire, glow, caption, bigText, stamp, post, tint, weather, clamp, lerp, smooth, easeIn, hash, puff, beam } from "../../medieval2d/src/engine";
import type { Outfit, FrontOpts } from "../../medieval2d/src/toon";
import { dinT, soco } from "../../src/videos/dinamica";
import { lugar } from "./lugares";
import PAL from "../som/palavras.json";

export const OFF = 0.5;
// ---------------- tempos: frases e palavras ----------------
type Pw = { w: string; s: number; e: number };
const FR: Pw[][] = []; { let cur: Pw[] = []; for (const p of PAL as Pw[]) { cur.push(p); if (/[.?!]$/.test(p.w)) { FR.push(cur); cur = []; } } if (cur.length) FR.push(cur); }
const F = (i: number) => FR[i][0].s + OFF;
const W = (i: number, k: string, n = 0) => { const lst = FR[i].filter((p) => p.w.toLowerCase().replace(/[^a-z]/g, "") === k); const p = lst[n]; if (!p) throw new Error(`palavra ${k} na frase ${i}`); return p.s + OFF; };
export const FIM_VOZ = FR[FR.length - 1].slice(-1)[0].e + OFF, DUR = Math.ceil(FIM_VOZ + 4.2);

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

// ---------------- cena ----------------
type Item = { z: number; d: (g: CanvasRenderingContext2D, c: Cam) => void };
type Ctx2 = CanvasRenderingContext2D;
class Sc {
  A: Item[] = []; fr: ((g: Ctx2, c: Cam) => void)[] = [];
  constructor(public t: number) {}
  p(o: Outfit, id: number, x: number, z: number, f: FrontOpts = {}, ex: Partial<Act> = {}) { const t = this.t; this.A.push({ z, d: (g, c) => drawAct(g, c, { o, id, x, z, f: { mode: "stand", blink: lid(t, id), ...f }, ...ex }) }); }
  lado(o: Outfit, id: number, x: number, z: number, v: number, ex: Partial<Act> = {}) { const t = this.t, ph = Math.round((((Math.abs(v) * t) / 1.6 + hash(id)) % 1) * 24) / 24; this.A.push({ z, d: (g, c) => drawAct(g, c, { o, id, x, z, side: true, flip: v < 0, s: { mode: "march", phase: ph, stride: Math.min(1, Math.abs(v) / 1.5), blink: lid(t, id) }, ...ex }) }); }
  s(sp: Sprite, x: number, y: number, z: number, o: Parameters<typeof drawSprite>[6] = {}) { this.A.push({ z, d: (g, c) => drawSprite(g, c, sp, x, y, z, o) }); }
  fx(z: number, d: (g: Ctx2, c: Cam) => void) { this.A.push({ z, d }); }
  frente(d: (g: Ctx2, c: Cam) => void) { this.fr.push(d); }
  // dançar: passo saltitado, braços no ar, quadril e tronco balançando; k = intensidade, cansaço = 0..1
  dança(o: Outfit, id: number, x: number, z: number, k = 1, f: FrontOpts = {}, ex: Partial<Act> = {}) {
    const t = this.t, s = hash(id) * 6.3, vel = 1.5 + hash(id + 1) * 0.6;
    this.p(o, id, x + Math.sin(t * 1.3 + s) * 0.15 * k, z, { mode: "stroll", phase: ((t * vel + s) % 1 + 1) % 1, wave: Math.sin(t * 4.6 + s) * k, armB: Math.sin(t * 3.7 + s * 2) * 0.9 * k, hip: Math.sin(t * 5.2 + s) * 3.5 * k,
      tilt: Math.sin(t * 2.6 + s) * 7 * k, headTilt: Math.sin(t * 4.1 + s) * 9 * k, look: Math.sin(t * 1.7 + s) * 0.5, expr: "fear", ...f }, ex);
  }
  multidão(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, dança = 1, f: (i: number) => FrontOpts = () => ({}), ex: Partial<Act> = {}) {
    for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 7.1)), z = lerp(z0, z1, hash(seed + i * 3.7)); if (dança) this.dança(camp(i + seed), 200 + i + seed, x, z, dança * (0.6 + 0.4 * hash(i)), f(i), ex); else this.p(camp(i + seed), 200 + i + seed, x, z, { look: Math.sin(i) * 0.6, ...f(i) }, ex); }
  }
}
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
type Plano = { f: number; L: string; v?: string; cam: (t0: number) => (u: number, lt: number) => Cam; arma: (A: Sc, t: number, lt: number) => void; fade?: number; humor?: [string, number]; clima?: ["rain" | "snow" | "ash" | "dust", number, number]; t0?: number; t1?: number };
const C = (x: number, y: number, z: number, fov = 40, shift = 0) => [x, y, z, fov, shift];
const din = (ini: number[], ks: [number, number[]][], hits: [number, number][] = []) => (t0: number) => (hits.length ? soco(dinT(t0, ini, ks), hits.map(([h, a]) => [h - t0, a] as [number, number])) : dinT(t0, ini, ks));
const tochaFx = (A: Sc, x: number, y: number, z: number) => A.fx(z - 0.01, (g, c) => fire(g, c, A.t, x, y, z, 0.3, x * 7 + z));
const spot = (A: Sc, x: number, z: number, a = 0.5) => A.fx(z + 0.5, (g, c) => { const [sx, sy, s] = P(c, x, 1.0, z); glow(g, sx, sy, 1.8 * s, "rgba(255,230,190,0.9)", a, "source-over"); });
const legenda = (A: Sc, txt: string, t0: number, dur = 3) => A.frente((g) => caption(g, txt, A.t - t0, dur));
const titulo = (A: Sc, txt: string, t0: number, dur = 2.2, y = VH * 0.2, size = 104, sub?: string) => A.frente((g) => bigText(g, txt, A.t - t0, dur, y, size, "#f4ead6", sub));
const carimbo = (A: Sc, txt: string, t0: number, x = VW * 0.7, y = VH * 0.25, rot = -0.12, size = 100, cor = "#c42a22") => A.frente((g) => stamp(g, txt, A.t - t0, x, y, rot, size, cor));

const SH: Plano[] = [
  // ============ GANCHO (0–22 s): perguntas ============
  { f: 0, L: "rua", v: "noite", cam: din(C(0.4, 1.4, -4, 44), [[0, C(0.1, 1.35, 3.2, 34)]]), humor: ["#2a3a6a", 0.25],
    arma: (A, t) => { A.dança(TROF, 1, 0, 9.6, 0.9, { expr: "dazed" }); spot(A, 0, 9.6, 0.55); A.fx(20, (g) => glow(g, VW * 0.8, VH * 0.12, 120, "rgba(240,240,255,1)", 0.8)); } },
  { f: 1, L: "rua", v: "noite", cam: (t0) => (u, lt) => { const k = [F(1), F(2), F(3)].filter((x) => x <= t0 + lt).length; return { x: 0.15 + 0.05 * k, y: 0.45, z: 7.2 + k * 0.25, fov: 30 - k * 2, shift: -330 }; }, humor: ["#2a3a6a", 0.25],
    arma: (A, t) => { A.dança(TROF, 1, 0, 9.6, 1.0, { expr: "pained" }); spot(A, 0, 9.6, 0.4); titulo(A, "1 HOUR", F(1), 0.8, VH * 0.22, 120); titulo(A, "1 DAY", F(2), 0.75, VH * 0.22, 120); titulo(A, "WEEKS", F(3), 1.2, VH * 0.22, 140); } },
  { f: 4, L: "rua", v: "noite", cam: din(C(-0.3, 0.35, 7.7, 26, -300), [[F(4), C(0.15, 0.3, 8.1, 22, -330)]]), humor: ["#4a0a10", 0.35],
    arma: (A, t) => { A.dança(TROF, 1, 0, 9.6, 1.2, { expr: "pained" }); A.fx(9.5, (g, c) => { for (const s of [-1, 1]) { const [sx, sy, sc] = P(c, s * 0.15, 0.03, 9.6); glow(g, sx, sy, 0.15 * sc * (1 + 0.3 * Math.sin(t * 8 + s)), "rgba(255,40,30,0.9)", 0.7); } }); } },
  { f: 5, L: "rua", v: "noite", cam: din(C(0.05, 1.45, 7.4, 26), [[W(5, "begging"), C(0.0, 1.47, 7.9, 22)], [F(6), C(-0.6, 1.3, 5.6, 34)]]), humor: ["#2a3a6a", 0.3],
    arma: (A, t) => { A.dança(TROF, 1, 0, 9.6, t > F(6) ? 1.1 : 0.55, { expr: t > F(6) ? "fear" : "dazed" }); spot(A, 0, 9.6, 0.45); } },
  { f: 7, L: "praca", v: "noite", cam: din(C(0, 1.6, 8.6, 30), [[W(7, "hundreds"), C(0, 9, -12, 50, -260)]]), humor: ["#2a3a6a", 0.25],
    arma: (A, t) => { A.dança(TROF, 1, 0, 11.5, 1); A.multidão(90, -22, 22, 12, 25, 11, 1); for (const x of [-12, 12]) tochaFx(A, x, 2.4, 18); } },
  { f: 8, L: "vazio", cam: din(C(0, 1.5, -2.5, 40), [[F(8), C(0, 1.55, -1.2, 34)]]), humor: ["#3a0a2a", 0.2],
    arma: (A, t) => { A.p(PADRE, 30, 0, 2, { expr: "stern", wave: 0.9 + 0.1 * Math.sin(t * 6), look: 0 }); A.s(SPR.cruz, -1.4, 0, 3); A.fx(10, (g) => { if ((t * 3) % 1 < 0.08) { g.fillStyle = "rgba(220,230,255,0.5)"; g.fillRect(0, 0, VW, VH); } }); spot(A, 0, 2, 0.6); carimbo(A, "CURSE?", F(8) + 0.2, VW * 0.72, VH * 0.3); } },
  { f: 9, L: "vila", cam: din(C(0, 2.5, -6, 48, -40), [[W(9, "god"), C(6, 7, 12, 40, 60)]]), humor: ["#1a1030", 0.6], clima: ["rain", 300, 0.6],
    arma: (A, t) => { A.fx(70, (g, c) => beam(g, c, 9, 30, 60, Math.PI / 2 + 0.15, 40, 3, 0.35)); A.frente((g) => { g.fillStyle = "rgba(10,10,34,0.42)"; g.fillRect(0, 0, VW, VH); if ((t * 1.3) % 1 < 0.06) { g.fillStyle = "rgba(230,235,255,0.55)"; g.fillRect(0, 0, VW, VH); } }); A.multidão(12, -5, 5, 6, 10, 41, 0, () => ({ expr: "fear", look: 0.4 })); } },
  { f: 10, L: "praca", v: "tarde", cam: din(C(0, 1.4, 4, 38), [[W(10, "stranger"), C(0, 1.25, 6.5, 30)]]), humor: ["#1a1a3a", 0.25],
    arma: (A, t) => { A.multidão(14, -4, 4, 9, 12, 61, 0, (i) => ({ expr: "fear", look: 0, headTilt: -6 })); A.fx(30, (g) => { glow(g, VW / 2, VH * 0.1, VW * 0.5, "rgba(140,255,160,0.7)", 0.25 + 0.1 * Math.sin(t * 3)); }); } },
  { f: 11, L: "medicos", cam: din(C(0, 1.2, -1.2, 36), [[F(11), C(0, 0.95, -0.2, 26)]]),
    arma: (A, t) => { A.s(SPR.livro, 0, 0.83, 1.0); carimbo(A, "TRUE STORY", F(11) + 0.3, VW * 0.5, VH * 0.3, -0.1, 110); } },
  { f: 12, L: "camara", cam: din(C(0.5, 1.5, -2.5, 40), [[W(12, "city"), C(0, 1.4, -0.6, 34)], [W(12, "cure"), C(0, 1.3, 0.2, 30)]]),
    arma: (A, t) => { CONS.forEach((o, i) => A.p(o, 40 + i, -1.6 + i * 1.6, 3.2, { expr: i === 1 ? "grin" : "stern", look: (1 - i) * 0.4 })); A.frente((g) => { g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, 0, VW, VH); }); } },
  // ============ ESTRASBURGO 1518 ============
  { f: 13, L: "cidade", cam: din(C(0, 30, -90, 52, -200), [[F(13), C(0, 8, -40, 46, -40)], [F(14), C(-3, 5, -28, 42, -10)]]), fade: 0.5,
    arma: (A, t) => { legenda(A, "STRASBOURG · 1518", F(13) + 0.1, 3.6); } },
  { f: 15, L: "campo", cam: din(C(-1, 1.4, -3, 42), [[W(16, "harvests"), C(0.5, 1.2, 0.8, 34)]]), clima: ["snow", 140, 0.45],
    arma: (A, t) => { A.p(camp(0), 50, 0, 3.2, { mode: "sit", expr: "sad", look: 0 }); A.p(camp(1), 51, 1.4, 4.0, { expr: "sad", look: -0.6, armB: 0.3 }); A.fx(3, (g, c) => { for (let i = 0; i < 26; i++) { const [sx, sy, s] = P(c, -4 + i * 0.35, 0, 2.4 + (i % 3) * 0.6); g.strokeStyle = "#5a4a2a"; g.lineWidth = 0.03 * s; g.beginPath(); g.moveTo(sx, sy); g.lineTo(sx + 0.15 * s, sy - 0.35 * s); g.stroke(); } }); } },
  { f: 17, L: "praca", cam: din(C(-13.4, 1.5, 12.2, 38), [[W(17, "expensive"), C(-14, 1.4, 13.4, 34)]]),
    arma: (A, t) => { A.p(camp(7), 60, -15, 18.6, { expr: "stern", look: 0.5, prop: ["pao", 0.2] as any }); A.p(camp(1), 61, -13.6, 16.4, { expr: "shock", look: -0.7, facing: -1, prop: ["mao", -0.5] as any }); A.p(camp(3), 62, -12.6, 17.0, { expr: "sad", look: -0.6 });
      A.s(SPR.pao, -14.6, 1.0, 17.6, { sc: 2 }); titulo(A, "BREAD: 3×", W(17, "expensive"), 1.4, VH * 0.2, 90); } },
  { f: 18, L: "rua", cam: din(C(-1.2, 1.35, 4.6, 40), [[W(18, "streets"), C(0, 1.35, 5.4, 36)]]), humor: ["#5a6a4a", 0.3],
    arma: (A, t) => { A.s(SPR.cama, -1.4, 0, 9.5); A.p(camp(4), 70, -0.9, 9.4, { mode: "fall", expr: "dazed" }, { rot: -1.5 }); A.p(camp(2), 71, 0.4, 10.2, { mode: "sit", expr: "pained", look: 0 }); A.lado(camp(6), 72, -6 + (t - F(18)) * 0.8, 11.5, 0.8); A.p(PADRE, 73, 1.4, 10.6, { expr: "sad", prop: ["vela", 0.2] as any, look: -0.6 }); } },
  { f: 19, L: "vila", cam: din(C(0, 1.6, -2, 40), [[W(19, "terrified"), C(0, 1.5, 2.6, 32)]]), humor: ["#3a2a3a", 0.25],
    arma: (A, t) => { A.multidão(18, -6, 6, 6, 12, 81, 0, (i) => ({ expr: i % 2 ? "fear" : "sad", look: 0, headTilt: -8, prop: i % 4 === 0 ? ["vela", 0.6] as any : undefined })); } },
  // ============ FRAU TROFFEA ============
  { f: 20, L: "rua", v: "calor", cam: din(C(1.0, 1.6, 4.5, 38), [[W(20, "troffea"), C(1.4, 1.6, 6.4, 34)], [W(20, "dance"), C(1.1, 1.6, 5.6, 38)]]), humor: ["#ffcc66", 0.12],
    arma: (A, t) => { const sai = W(20, "walks"), dança = W(20, "begins"); A.s(t > sai - 0.4 ? SPR.portaAberta : SPR.porta, 1.5, 0, 13.85);
      if (t < sai) {} else if (t < dança) A.p(TROF, 1, 1.5, lerp(13.4, 11.0, smooth((t - sai) / 1.2)), { mode: "stroll", phase: ((t * 1.4) % 1), expr: "neutral", look: 0 });
      else A.dança(TROF, 1, 1.5, 11.0, smooth((t - dança) / 0.6), { expr: "neutral" });
      legenda(A, "JULY 14, 1518", F(20) + 0.2, 3); A.frente((g) => glow(g, VW * 0.85, 0, VW * 0.6, "rgba(255,240,180,1)", 0.25)); } },
  { f: 21, L: "rua", v: "calor", cam: din(C(-2.5, 1.5, 3.5, 40), [[F(22), C(3.5, 1.5, 3.8, 40)]]),
    arma: (A, t) => { A.dança(TROF, 1, 1.5, 11.0, 0.8, { expr: "neutral" }); A.p(camp(2), 80, -3.6, 12.6, { expr: "shock", look: 0.8, facing: 1 }); A.p(camp(5), 81, 4.4, 12.4, { expr: "nervous", look: -0.8, facing: -1 }); A.p(camp(9), 82, 5.2, 12.9, { expr: "shock", look: -0.8 }); carimbo(A, "NO MUSIC", F(21) + 0.15, VW * 0.25, VH * 0.22, -0.14, 80); } },
  { f: 23, L: "rua", v: "calor", cam: din(C(1.45, 1.5, 7.6, 34), [[F(23), C(1.5, 1.52, 8.0, 30)]]),
    arma: (A, t) => { A.dança(TROF, 1, 1.5, 11.0, 0.35, { expr: "neutral", look: 0, headTilt: 0 }); } },
  { f: 24, L: "rua", v: "calor", cam: din(C(1.5, 4.5, -2, 48, -120), [[W(24, "alone"), C(1.2, 3.5, 1, 44, -90)]]),
    arma: (A, t) => { A.dança(TROF, 1, 1.5, 11.0, 0.9, { expr: "neutral" }); A.fx(11.01, (g, c) => { const [sx, sy, s] = P(c, 1.5, 0, 11); g.fillStyle = "rgba(20,10,20,0.35)"; g.beginPath(); g.ellipse(sx - 1.2 * s, sy + 0.05 * s, 1.4 * s, 0.12 * s, 0, 0, 7); g.fill(); }); } },
  { f: 25, L: "rua", v: "calor", cam: din(C(0.6, 1.55, 6.4, 34), [[F(26), C(1.4, 1.55, 7.8, 28)]]),
    arma: (A, t) => { const puxa = t < F(26); A.p(MARIDO, 2, 0.4, 10.9, { expr: puxa ? "sad" : "shock", facing: 1, look: 0.8, prop: puxa ? ["mao", -0.45 + 0.05 * Math.sin(t * 9)] as any : null, armB: puxa ? 0.4 : -0.6 }); A.dança(TROF, 1, puxa ? 1.25 : 1.6, 11.0, puxa ? 0.5 : 1, { expr: puxa ? "sad" : "fear" }); } },
  { f: 27, L: "rua", v: "tarde", cam: din(C(-1, 2.2, 0, 44, -40), [[W(27, "night"), C(0.5, 2.6, -1.5, 46, -60)]]),
    arma: (A, t) => { A.dança(TROF, 1, 1.5, 11.0, 0.8, { expr: "dazed" }); const k = smooth((t - W(27, "night")) / 0.8); A.frente((g) => { g.fillStyle = `rgba(10,12,40,${0.55 * k})`; g.fillRect(0, 0, VW, VH); }); } },
  { f: 28, L: "casa", v: "noite", cam: din(C(-3.6, 0.55, -2.0, 40), [[W(28, "morning"), C(-3.7, 0.6, -1.2, 34)], [W(28, "dances"), C(-3.2, 1.3, -1.0, 34)]]),
    arma: (A, t) => { const manha = t > W(28, "morning"), levanta = W(28, "up");
      if (t < levanta) A.p(TROF, 1, -3.0, 2.4, { mode: "fall", expr: manha ? "neutral" : "dazed", blink: true }, { rot: -1.52 });
      else A.dança(TROF, 1, -3.0, 2.4, smooth((t - levanta) / 0.5), { expr: "sad" });
      if (manha) A.frente((g) => { glow(g, VW * 0.5, VH * 0.28, VW * 0.4, "rgba(255,220,160,1)", 0.35 * smooth((t - W(28, "morning")) / 0.6)); });
      titulo(A, "DAY 2", W(28, "morning"), 1.4, VH * 0.18, 96); titulo(A, "DAY 6", F(29), 1.5, VH * 0.18, 96); } },
  // ============ CONTÁGIO ============
  { f: 30, L: "rua", v: "tarde", cam: din(C(-4, 1.3, 2, 40), [[W(30, "terrifying"), C(-1, 1.2, 4.5, 34)]]), humor: ["#2a1a3a", 0.35],
    arma: (A, t) => { A.dança(TROF, 1, 1.5, 11.0, 1); for (let i = 0; i < 4; i++) A.p(camp(i + 2), 90 + i, -4.5 + i * 1.6, 12.6, { expr: "fear", look: 0.6, facing: 1 }); } },
  { f: 31, L: "rua", cam: din(C(0, 1.6, 2.2, 42), [[F(32), C(-1.5, 1.55, 3.4, 38)], [F(33), C(0, 3.5, -1.5, 48, -80)]]),
    arma: (A, t) => { A.dança(TROF, 1, 1.5, 11.0, 1); const n = t < F(32) ? 1 : t < F(33) ? 4 : 22;
      for (let i = 0; i < n; i++) { const x = -6 + hash(i * 3.3) * 12, z = 9 + hash(i * 1.7) * 4; const ent = i < 4 ? smooth((t - (F(31) + i * 0.4)) / 0.5) : 1; A.dança(camp(i), 100 + i, x, z, ent); }
      titulo(A, "1", F(31) + 0.2, 0.6, VH * 0.2, 90); titulo(A, "4", F(32) + 0.2, 0.8, VH * 0.2, 100); titulo(A, "DOZENS", F(33) + 0.1, 1.0, VH * 0.2, 110); } },
  { f: 34, L: "praca", cam: din(C(0, 12, -18, 52, -260), [[W(34, "hundred"), C(0, 6, -6, 48, -150)], [W(34, "strasbourg"), C(4, 3, 0, 42, -60)]]),
    arma: (A, t) => { A.multidão(150, -26, 26, 6, 25, 140, 1); titulo(A, "400", W(34, "four"), 2.0, VH * 0.2, 170, "DANCERS"); } },
  { f: 35, L: "praca", cam: (t0) => (u, lt) => ({ x: lerp(-3.2, 3.2, smooth(lt / 1.8)), y: 1.25, z: 7.2, fov: 30, shift: 0 }),
    arma: (A, t) => { A.dança(camp(4), 110, -3.2, 10, 1, { expr: "fear" }); A.dança(camp(1), 111, 0, 10, 1, { expr: "pained" }); A.dança(camp(5), 112, 3.2, 10, 1, { expr: "fear" }); A.multidão(30, -12, 12, 13, 22, 150, 0.8);
      titulo(A, "MEN", W(35, "men"), 0.6, VH * 0.2, 80); titulo(A, "WOMEN", W(35, "women"), 0.6, VH * 0.2, 80); titulo(A, "CHILDREN", W(35, "children"), 1.0, VH * 0.2, 90); } },
  { f: 36, L: "praca", v: "tarde", cam: din(C(-0.8, 1.55, 7.6, 24), [[W(36, "fear"), C(0.9, 1.5, 7.8, 22)], [W(36, "bodies"), C(0, 0.9, 6.5, 34)]]), humor: ["#3a1a2a", 0.2],
    arma: (A, t) => { A.dança(camp(0), 120, -0.9, 10.2, 1, { expr: "fear" }); A.dança(camp(1), 121, 0.9, 10.4, 1, { expr: "pained" }); A.multidão(24, -8, 8, 11, 20, 160, 1); } },
  // ============ MÉDICOS ============
  { f: 37, L: "camara", cam: din(C(-1.5, 1.6, -3.5, 44), [[W(37, "physicians"), C(1.2, 1.5, -1.2, 36)]]),
    arma: (A, t) => { CONS.forEach((o, i) => A.p(o, 40 + i, -2.4 + i * 1.5, 3.2, { expr: "stern", look: 0.8, facing: 1 })); const ent = smooth((t - W(37, "physicians") + 0.3) / 1.0);
      A.p(MEDICO, 50, lerp(5.5, 2.6, ent), 2.9, { mode: ent < 1 ? "stroll" : "stand", phase: (t * 1.4) % 1, expr: "neutral", look: -0.8, facing: -1 }); A.p(MEDICO2, 51, lerp(6.6, 3.6, ent), 3.4, { mode: ent < 1 ? "stroll" : "stand", phase: (t * 1.4 + 0.3) % 1, expr: "neutral", look: -0.8 }); } },
  { f: 38, L: "medicos", cam: din(C(0.4, 1.5, -2.4, 40), [[W(39, "hot"), C(-0.2, 1.55, -1.0, 30)]]),
    arma: (A, t) => { A.p(MEDICO, 50, -0.6, 2.0, { expr: "grin", wave: t > W(39, "disease") ? 0.8 + 0.1 * Math.sin(t * 7) : undefined, prop: t > W(39, "disease") ? undefined : ["mao", 1.6] as any, look: 0.5 }); A.p(MEDICO2, 51, 0.9, 2.4, { expr: "neutral", prop: ["book", 0] as any, look: -0.5 });
      carimbo(A, "HOT BLOOD", W(39, "hot"), VW * 0.68, VH * 0.24, -0.1, 96); A.frente((g) => glow(g, VW * 0.5, VH * 0.5, VW * 0.6, "rgba(255,60,40,1)", 0.18 * smooth((t - W(39, "hot")) / 0.4), "soft-light")); } },
  { f: 40, L: "camara", cam: din(C(0, 1.5, -2.4, 40), [[W(40, "more"), C(0, 1.45, -1.0, 32)]], [[W(40, "dancing"), 0.1]]),
    arma: (A, t) => { CONS.forEach((o, i) => A.p(o, 40 + i, -1.8 + i * 1.8, 3.2, { expr: t > W(40, "more") ? "shock" : "neutral", look: 0 })); titulo(A, "MORE DANCING", W(40, "more"), 1.6, VH * 0.22, 120); } },
  // ============ A "CURA" ============
  { f: 41, L: "cidade", v: "tarde", cam: din(C(-10, 6, -38, 44, -30), [[W(41, "unbelievable"), C(-4, 4, -30, 40, -20)]]), fade: 0.3, arma: () => {} },
  { f: 42, L: "guilda", cam: din(C(-3, 1.6, -3, 46), [[W(42, "guild"), C(0, 1.6, -1.2, 40)]]),
    arma: (A, t) => { A.multidão(10, -8, 8, 3.4, 6.4, 170, 1); A.lado(camp(3), 180, -9 + (t - F(42)) * 1.4, 4.0, 1.4); } },
  { f: 43, L: "praca", v: "aberta", cam: din(C(0, 1.8, 2.6, 44), [[W(43, "stage"), C(0, 1.9, 4.4, 38)]]),
    arma: (A, t) => { const k = smooth((t - F(43)) / 1.6); A.fx(11.2, (g, c) => { const [x0, y0, s] = P(c, -4.5, 0, 11), w = 9 * s * k; g.fillStyle = "#9a6a3e"; g.fillRect(x0, y0 - 0.9 * s, w, 0.9 * s); g.strokeStyle = "#241726"; g.lineWidth = 3; g.strokeRect(x0, y0 - 0.9 * s, w, 0.9 * s); });
      for (let i = 0; i < 3; i++) A.p(camp(i * 3), 190 + i, -3 + i * 2.6, 10.4, { expr: "stern", prop: ["hammer", (Math.sin(t * 8 + i) + 1) / 2] as any, look: 0.3 }); } },
  { f: 44, L: "praca", v: "palco", cam: din(C(0, 2.2, 2.5, 42), [[W(44, "drummers"), C(-2.2, 2.2, 6, 30)], [W(44, "pipers"), C(2.2, 2.2, 6, 30)], [W(44, "strong"), C(0, 1.9, 4.4, 38)]]),
    arma: (A, t) => { A.p(MUSICO[0], 200, -2.4, 11.2, { expr: "grin", prop: ["tambor", 0.3 + 0.2 * Math.abs(Math.sin(t * 9))] as any, look: 0.3 }, { y: 0.97 }); A.p(MUSICO[1], 201, 2.4, 11.2, { expr: "neutral", prop: ["flauta", 1] as any, look: -0.2 }, { y: 0.97 });
      A.dança(camp(2), 202, 0, 11.3, 1, { expr: "pained" }, { y: 0.97 }); if (t > W(44, "strong") - 0.3) { A.p(FORTE, 203, -0.9, 11.1, { expr: "stern", prop: ["mao", -0.3] as any, look: 0.5 }, { y: 0.97 }); A.p(FORTE, 204, 0.9, 11.1, { expr: "stern", armB: 0.6, look: -0.5 }, { y: 0.97 }); }
      A.multidão(26, -14, 14, 13, 22, 210, 0.9); } },
  { f: 45, L: "praca", v: "palco", cam: din(C(0, 7, -10, 50, -200), [[W(45, "sickness"), C(0, 3.5, -2, 44, -60)]]),
    arma: (A, t) => { A.p(MUSICO[0], 200, -2.4, 11.2, { expr: "grin", prop: ["tambor", 0.3 + 0.2 * Math.abs(Math.sin(t * 9))] as any }, { y: 0.97 }); A.p(MUSICO[1], 201, 2.4, 11.2, { prop: ["flauta", 1] as any }, { y: 0.97 }); for (let i = 0; i < 5; i++) A.dança(camp(i), 220 + i, -1.6 + i * 0.8, 11.4, 1, {}, { y: 0.97 }); A.multidão(70, -24, 24, 13, 26, 230, 1); } },
  { f: 46, L: "praca", v: "palco,tarde", cam: din(C(0, 2, 4, 40), [[F(46), C(0, 1.8, 6, 34)]], [[F(46) + 0.1, 0.12]]), humor: ["#5a1a1a", 0.3],
    arma: (A, t) => { A.multidão(30, -10, 10, 12, 20, 240, 1); carimbo(A, "DISASTER", F(46) + 0.1, VW * 0.5, VH * 0.3, -0.1, 130); } },
  { f: 47, L: "rua", cam: din(C(-2, 1.5, 3, 42), [[W(47, "drew"), C(2, 1.5, 4, 40)]]),
    arma: (A, t) => { for (let i = 0; i < 9; i++) A.lado(camp(i), 250 + i, -12 + i * 1.4 + (t - F(47)) * 1.5, 10 + (i % 3) * 0.8, 1.5); A.fx(30, (g) => { const k = (t * 2) % 1; for (let i = 0; i < 6; i++) { g.fillStyle = `rgba(255,240,180,${0.5 * (1 - k)})`; g.font = "bold 60px serif"; g.fillText("♪", VW * (0.7 + 0.04 * i) , VH * (0.3 - k * 0.2 + i * 0.03)); } }); } },
  { f: 48, L: "praca", v: "calor", cam: din(C(0, 1.3, 5.5, 36), [[W(48, "fainted"), C(-0.6, 0.9, 6.5, 32)]], [[W(48, "fainted") + 0.3, 0.08]]), humor: ["#ffaa44", 0.15],
    arma: (A, t) => { const c0 = W(48, "fainted"), q = easeIn(clamp((t - c0) / 0.45)); if (q > 0) A.p(camp(4), 260, -0.6, 9.4, { mode: "fall", expr: "dazed" }, { rot: -1.45 * q }); else A.dança(camp(4), 260, -0.6, 9.4, 1, { expr: "pained" });
      A.dança(camp(1), 261, 1.4, 10.2, 0.8, { expr: "pained" }); A.multidão(14, -8, 8, 11, 18, 270, 0.8); A.frente((g) => glow(g, VW * 0.9, 0, VW * 0.7, "rgba(255,230,150,1)", 0.35)); } },
  { f: 49, L: "capela", cam: din(C(0, 0.65, -1.0, 40), [[W(49, "historians"), C(0.2, 0.7, 0.6, 34)]]), humor: ["#1a1a3a", 0.3],
    arma: (A, t) => { A.p(camp(6), 280, 0.6, 2.4, { mode: "fall", expr: "dazed", blink: true }, { rot: -1.55, y: 0.05 }); for (let i = 0; i < 6; i++) { const x = -1.5 + i * 0.6; A.fx(2.2, (g, c) => { const [sx, sy, s] = P(c, x, 0.0, 2.0); g.fillStyle = "#f6efdc"; g.fillRect(sx - 0.03 * s, sy, 0.06 * s, 0.3 * s); glow(g, sx, sy - 0.02 * s, 0.25 * s, "rgba(255,200,100,1)", 0.6); }); }
      carimbo(A, "HOW MANY?", W(49, "historians"), VW * 0.72, VH * 0.24, -0.1, 96); } },
  // ============ SÃO VITO ============
  { f: 50, L: "camara", v: "", cam: din(C(0, 1.5, -2, 40), [[W(50, "mind"), C(0, 1.6, 0.4, 32)]]),
    arma: (A, t) => { CONS.forEach((o, i) => A.p(o, 40 + i, -1.6 + i * 1.6, 3.2, { expr: i === 1 ? "stern" : "nervous", look: 0, wave: i === 1 && t > W(50, "changed") ? 0.9 : undefined })); } },
  { f: 51, L: "capela", cam: din(C(-2, 1.6, -2, 44), [[W(52, "vitus"), C(4.6, 2.6, 4.5, 30)], [W(52, "curse"), C(3, 2.2, 2.5, 38)]]), humor: ["#2a1a3a", 0.25],
    arma: (A, t) => { A.p(PADRE, 30, -0.8, 6.0, { expr: "stern", wave: 0.9, look: 0.4 }); A.multidão(8, -4, 3, 4.5, 6.5, 290, 0, () => ({ expr: "fear", headTilt: -6 })); A.fx(8.9, (g, c) => beam(g, c, 5.3, 6, 8.9, Math.PI / 2 + 0.2, 6, 1.2, 0.4)); titulo(A, "SAINT VITUS", W(52, "vitus") + 0.1, 2.2, VH * 0.2, 96); } },
  { f: 53, L: "praca", v: "palco", cam: din(C(-1, 2.0, 4.6, 38), [[W(53, "banned"), C(-1.8, 1.95, 6.2, 32)]], [[W(53, "banned"), 0.1]]),
    arma: (A, t) => { const e = smooth((t - F(53) - 0.2) / 0.4); A.p(GUARDA, 300, lerp(-4, -2.9, e), 11.0, { expr: "stern", prop: ["mao", -0.8 * e] as any, look: 0.6 }, { y: 0.97 }); A.p(MUSICO[0], 200, -2.0 + e * 0.6, 11.2, { expr: "shock", look: -0.6 }, { y: 0.97, rot: 0.15 * e });
      const u = clamp((t - F(53) - 0.4) / 0.6); A.s(SPR.tambor, -1.6 + u * 1.6, 0.97 * (1 - u * u) + 0.0, 10.6, { rot: u * 3 }); carimbo(A, "BANNED", W(53, "banned"), VW * 0.72, VH * 0.26); } },
  { f: 54, L: "guilda", cam: din(C(1, 1.3, -1.5, 38), [[W(54, "forbidden"), C(0.6, 1.1, 0.4, 32)]]),
    arma: (A, t) => { const v = clamp((t - F(54) - 0.25) / 0.5); A.s(SPR.mesaJogo, 0.6, 0, 3.4, { rot: v * 1.2 }); for (let i = 0; i < 3; i++) A.s(SPR.dado, 0.3 + i * 0.25 + v * i * 0.4, Math.max(0, 0.86 + 1.2 * v - 4 * v * v), 3.3, { rot: v * (5 + i) });
      A.p(GUARDA, 301, 1.8, 3.6, { expr: "stern", prop: ["mao", -0.6] as any, look: -0.6 }); A.p(camp(7), 302, -0.8, 3.7, { expr: "shock", look: 0.5 }); carimbo(A, "FORBIDDEN", W(54, "forbidden"), VW * 0.3, VH * 0.25, -0.15, 96); } },
  { f: 55, L: "estrada", cam: din(C(-6, 1.8, -2, 44), [[W(55, "wagons"), C(-2, 1.6, 2, 40)], [W(55, "mountains"), C(8, 5, -6, 46, -60)]]),
    arma: (A, t) => { const dx = (t - F(55)) * 1.2; for (let k = 0; k < 2; k++) { const x = -6 + dx - k * 6.5, z = 11 + k * 1.5; A.s(SPR.cavalo, x + 2.9, 0, z - 0.05, { sc: 1 }); A.s(SPR.carroca, x, 0, z); for (let j = 0; j < 3; j++) A.p(camp(j + k * 3), 310 + j + k * 3, x - 1.0 + j * 0.9, z + 0.02, { mode: "sit", expr: j % 2 ? "sad" : "dazed", look: 0.3 }, { y: 0.75 }); }
      A.lado(GUARDA, 320, -3 + dx, 10.2, 1.2); legenda(A, "SAVERNE · 40 KM", W(55, "saverne"), 2.6); } },
  { f: 56, L: "capela", cam: din(C(-1.5, 1.4, 0, 40), [[W(56, "shoes"), C(-0.2, 1.2, 1.8, 32)], [W(56, "oil"), C(0.2, 1.5, 2.2, 32)], [W(56, "altar"), C(0, 2.4, -1.5, 44, -60)]]),
    arma: (A, t) => { const volta = t > W(56, "altar") - 0.2; const ang = (t - W(56, "altar")) * 0.9;
      if (!volta) { A.p(PADRE, 30, 0.9, 4.6, { expr: "neutral", prop: t > W(56, "oil") - 0.3 ? ["frasco", 1.6] as any : ["sapato", 1.3] as any, look: -0.6, facing: -1 }); A.p(vermelhos(TROF), 1, -0.6, 4.8, { expr: "sad", look: 0.6, headTilt: -5 }); A.p(vermelhos(camp(4)), 330, -1.6, 5.4, { expr: "sad", look: 0.5 }); }
      else { for (let i = 0; i < 6; i++) { const a = ang + (i / 6) * Math.PI * 2, x = Math.cos(a) * 2.2, z = 6.0 + Math.sin(a) * 1.0; A.p(vermelhos(i ? camp(i) : TROF), i ? 330 + i : 1, x, z, { mode: "stroll", phase: (t * 1.2 + i * 0.3) % 1, expr: "sad", headTilt: -6, prop: ["vela", 0.6] as any }); } A.p(PADRE, 30, 0, 7.4, { expr: "neutral", wave: 0.9 }); } } },
  { f: 57, L: "capela", cam: din(C(0, 1.5, 1, 38), [[W(57, "stopped"), C(0, 1.7, 2.4, 32)]]),
    arma: (A, t) => { const k = 1 - smooth((t - F(57)) / 1.4); for (let i = 0; i < 5; i++) A.dança(vermelhos(i ? camp(i + 3) : TROF), i ? 340 + i : 1, -2 + i, 5.6 + (i % 2) * 0.4, k * 0.8, { expr: k < 0.3 ? "relief" : "sad" });
      A.fx(8.9, (g, c) => beam(g, c, 0, 7.5, 8.9, Math.PI / 2 + 0.1, 8, 2.2, 0.35 * (1 - k))); } },
  // ============ O MISTÉRIO ============
  { f: 58, L: "vazio", cam: din(C(0, 1.5, -2, 40), [[F(58), C(0, 1.5, -1, 36)]]),
    arma: (A, t) => { titulo(A, "WHAT REALLY HAPPENED?", F(58) + 0.05, 1.6, VH * 0.45, 110); } },
  { f: 59, L: "centeio", v: "cinza", cam: din(C(0, 1.6, -2, 40), [[W(59, "rye"), C(0.5, 1.4, 2.5, 32)], [W(59, "ergot"), C(0.6, 1.95, 4.7, 18)]]),
    arma: (A, t) => { A.p(camp(0), 350, -1.8, 7.5, { expr: "neutral", look: 0.3, prop: ["pao", 0.3] as any }); A.s(SPR.paoErgot, 0.6, 1.8, 6.2, { sc: 1.2 }); titulo(A, "ERGOT", W(59, "ergot"), 1.6, VH * 0.2, 110, "a toxic fungus"); } },
  { f: 60, L: "casa", cam: din(C(0, 1.3, -3.4, 48), [[W(60, "move"), C(-2.4, 1.1, -1.6, 36)], [W(60, "dance"), C(2.6, 1.3, -1.6, 36)]]),
    arma: (A, t) => { const parte2 = t > W(60, "not") - 0.1; A.p(camp(3), 360, -3.0, 2.6, { mode: "sit", expr: "pained", look: 0 }); if (parte2) A.dança(camp(5), 361, 3.2, 2.0, 1, { expr: "fear" });
      A.frente((g) => { if (parte2) { g.strokeStyle = "#c42a22"; g.lineWidth = 22; const k = smooth((t - W(60, "days")) / 0.3); if (k > 0) { g.beginPath(); g.moveTo(VW * 0.55, VH * 0.2); g.lineTo(VW * 0.55 + VW * 0.3 * k, VH * 0.2 + VH * 0.6 * k); g.moveTo(VW * 0.85, VH * 0.2); g.lineTo(VW * 0.85 - VW * 0.3 * k, VH * 0.2 + VH * 0.6 * k); g.stroke(); } } }); } },
  { f: 61, L: "medicos", cam: din(C(-0.5, 1.4, -2.5, 40), [[W(61, "historians"), C(0.3, 1.5, -1.2, 34)]]),
    arma: (A, t) => { A.p({ ...MEDICO2, cap: "#3a2a4a" }, 370, 0.3, 2.2, { expr: "neutral", prop: ["book", 0] as any, look: -0.3 }); } },
  { f: 62, L: "vazio", cam: din(C(0, 1.5, -1.5, 40), [[W(62, "hunger"), C(-1.8, 1.4, 0.2, 32)], [W(62, "disease"), C(0, 1.4, 0.2, 32)], [W(62, "fear"), C(1.8, 1.4, 0.2, 32)], [W(62, "cursed"), C(0, 3, -6, 48, -80)]]),
    arma: (A, t) => { carimbo(A, "MASS PANIC", W(62, "panic"), VW * 0.5, VH * 0.2, -0.08, 110, "#e8d8b8");
      A.p(camp(0), 380, -1.8, 3.2, { expr: "sad", mode: "sit" }); A.p(camp(2), 381, 0, 3.2, { expr: "pained" }); A.p(camp(4), 382, 1.8, 3.2, { expr: "fear" }); for (const x of [-1.8, 0, 1.8]) spot(A, x, 3.2, 0.45);
      if (t > W(62, "cursed") - 0.4) A.multidão(40, -9, 9, 5, 14, 390, 0.8); titulo(A, "HUNGER", W(62, "hunger"), 0.8, VH * 0.82, 70); titulo(A, "DISEASE", W(62, "disease"), 0.8, VH * 0.82, 70); titulo(A, "FEAR", W(62, "fear"), 1.0, VH * 0.82, 80); } },
  { f: 63, L: "cidade", v: "noite", cam: din(C(0, 6, -50, 46, -40), [[W(63, "explain"), C(0, 4, -34, 42, -20)], [F(65), C(-6, 3, -26, 40, -10)]]), fade: 0.5,
    arma: (A, t) => { titulo(A, "500 YEARS LATER", W(63, "years"), 1.8, VH * 0.2, 90); titulo(A, "WOULD WE BE ANY DIFFERENT?", W(65, "would"), 2.6, VH * 0.22, 84); } },
  { f: 66, L: "rua", v: "noite", cam: din(C(0.1, 1.5, 4.5, 36), [[F(67), C(0.1, 1.6, 6.5, 30)]]), humor: ["#2a3a6a", 0.25],
    arma: (A, t) => { A.dança(TROF, 1, 0, 9.6, 0.6, { expr: "dazed" }); spot(A, 0, 9.6, 0.5);
      A.frente((g) => { const k = smooth((t - FIM_VOZ + 0.6) / 0.7); g.fillStyle = `rgba(8,4,10,${0.8 * k})`; g.fillRect(0, 0, VW, VH); bigText(g, "THE DANCING PLAGUE", t - FIM_VOZ + 0.4, 6, VH * 0.4, 118, "#f4ead6", "Strasbourg · 1518");
        if (t > F(66)) { const a = smooth((t - F(66)) / 0.4) * (1 - k * 0.4); g.save(); g.globalAlpha = a; g.fillStyle = "#c42a22"; g.beginPath(); g.roundRect(VW - 470, VH - 200, 380, 100, 20); g.fill(); g.fillStyle = "#fff"; g.font = "bold 52px DejaVu Serif, serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("SUBSCRIBE", VW - 280, VH - 150); g.restore(); } }); } },
];
// tempos dos planos: começam 0,07 s antes da frase; o último vai até o fim
SH.forEach((s, i) => { s.t0 = i === 0 ? 0 : F(s.f) - 0.07; });
SH.forEach((s, i) => { s.t1 = i + 1 < SH.length ? SH[i + 1].t0 : DUR + 1; });
const CAMS = SH.map((s) => s.cam(s.t0!));
export const CORTES = SH.map((s) => s.t0!);

let BUF: HTMLCanvasElement | null = null;
const desenha = (g: Ctx2, i: number, t: number) => {
  const sh = SH[i], lt = t - sh.t0!, u = clamp(lt / (sh.t1! - sh.t0!)), c = CAMS[i](u, lt), L = lugar(sh.L, sh.v ?? "");
  c.x += Math.sin(t * 0.7) * 0.015; c.y += Math.sin(t * 0.9 + 1) * 0.01;
  if (L.sky) skyGrad(g, c, L.sky[0], L.sky[1]); else { g.fillStyle = sh.L === "vazio" ? "#08060c" : "#1a1412"; g.fillRect(0, 0, VW, VH); }
  drawGround(g, c, L.ground as any);
  const A = new Sc(t); for (const l of L.layers) A.A.push({ z: l.z, d: (gg, cc) => drawLayer(gg, cc, l as any) });
  sh.arma(A, t, lt);
  A.A.sort((a, b) => b.z - a.z).forEach((it) => it.d(g, c));
  if (sh.clima) weather(g, lt, sh.clima[0], sh.clima[1], sh.clima[2]);
  if (sh.humor) tint(g, sh.humor[0], sh.humor[1], "multiply");
  A.fr.forEach((d) => d(g, c));
};
export const quadro = (g: Ctx2, t: number) => {
  let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1;
  desenha(g, i, t);
  const f = SH[i].fade ?? 0;
  if (f && i > 0 && t - SH[i].t0! < f) { if (!BUF) { BUF = document.createElement("canvas"); BUF.width = VW; BUF.height = VH; } const b = BUF.getContext("2d")!; b.setTransform(1, 0, 0, 1, 0, 0); desenha(b, i - 1, t); g.save(); g.globalAlpha = 1 - smooth((t - SH[i].t0!) / f); g.drawImage(BUF, 0, 0); g.restore(); }
  post(g, t, 0.5);
  if (t < 0.3) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.3})`; g.fillRect(0, 0, VW, VH); }
};
export const MEIOS = SH.map((s) => +((s.t0! + Math.min(s.t1!, DUR) ) / 2).toFixed(2));
