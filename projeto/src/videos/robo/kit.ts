// Elenco, robô Faísca, câmera e efeitos do curta "O Robô do Ferro-Velho".
import { Outfit, FrontOpts, SideOpts, INK } from "./toon";
import { Cam, Ctx, P, Act, drawAct, glow, puff, clamp, lerp, smooth, easeOut, hash, rng, WP, VW, VH } from "./engine";

// ---------------- elenco ----------------
export const THEO: Outfit = { jacket: "#e8742e", pants: "#33507e", boots: "#f2efe6", hat: "hair", hair: "#3a2618", skin: "#f5c9a0", build: "kid" };
export const LUCIA: Outfit = { jacket: "#2f8a86", pants: "#34466e", boots: "#3a2a22", hat: "hair", hair: "#3a2618", skin: "#f5c9a0" };
export const LUCIA_KID: Outfit = { jacket: "#d9b24a", pants: "#7a3a4a", boots: "#3a2a22", hat: "longhair", hair: "#3a2618", skin: "#f5c9a0", dress: "#c25a7a", build: "kid" };
export const BOY1: Outfit = { jacket: "#3f6fb5", pants: "#3a3a40", boots: "#2a2a2a", hat: "cap", cap: "#e2453c", build: "kid" };
export const BOY2: Outfit = { jacket: "#5d7a3a", pants: "#4a3a2a", boots: "#2a2a2a", hat: "hair", hair: "#d9a441", skin: "#ecd0b6", build: "kid" };
export const BOY3: Outfit = { jacket: "#8c3b4a", pants: "#2e2a28", boots: "#2a2a2a", hat: "hair", hair: "#1e1612", skin: "#c99067", build: "kid" };

// ---------------- vida ----------------
export const lid = (t: number, i: number) => { const per = 2.4 + 1.6 * hash(i), k = Math.floor(((t + hash(i + 3) * per) % per) * 30); return k < 4 ? [0.5, 1, 1, 0.5][k] : 0; };
export type FO = FrontOpts; export type SO = SideOpts;
type Item = { z: number; d: () => void };
export class Sc {
  items: Item[] = []; overs: ((g: Ctx) => void)[] = []; lights: ((g: Ctx) => void)[] = [];
  constructor(public g: Ctx, public cam: Cam, public t: number, public dark = 0, public darkCol = "#140f1e") {}
  /** boneco de frente; respira sozinho (crouch leve) */
  a(o: Outfit, id: number, x: number, z: number, f: FO = {}, extra: Partial<Act> = {}) {
    const t = this.t, br = 0.04 + 0.04 * Math.sin(t * 2.2 + id);
    this.items.push({ z, d: () => drawAct(this.g, this.cam, { o, id, x, z, dark: this.dark || undefined, darkCol: this.darkCol, f: { mode: "stand", blink: lid(t, id), crouch: br, headTilt: 2 * Math.sin(t * 0.9 + id), ...f }, ...extra }) });
  }
  s(o: Outfit, id: number, x: number, z: number, so: SO = {}, extra: Partial<Act> = {}) { const t = this.t; this.items.push({ z, d: () => drawAct(this.g, this.cam, { o, id, x, z, side: true, dark: this.dark || undefined, darkCol: this.darkCol, s: { mode: "stand", blink: lid(t, id), ...so }, ...extra }) }); }
  fx(z: number, d: (g: Ctx, c: Cam) => void) { this.items.push({ z, d: () => d(this.g, this.cam) }); }
  over(d: (g: Ctx) => void) { this.overs.push(d); }
  light(d: (g: Ctx) => void) { this.lights.push(d); }
}
export const C = (x: number, y: number, z: number, fov = 40, shift = 0): Cam => ({ x, y, z, fov, shift });
export const mv = (a: number[], b: number[], ease = smooth) => (u: number): Cam => { const k = ease(u); return C(lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k), lerp(a[3] ?? 40, b[3] ?? a[3] ?? 40, k), lerp(a[4] ?? 0, b[4] ?? a[4] ?? 0, k)); };
/** câmera viva: deriva orgânica pequena por cima do movimento */
export const live = (f: (u: number) => Cam, amp = 0.03) => (u: number, lt: number): Cam => { const c = f(u); return { ...c, x: c.x + amp * Math.sin(lt * 0.7), y: c.y + amp * 0.6 * Math.sin(lt * 0.53 + 1) }; };
export const walkS = (A: Sc, o: Outfit, id: number, lt: number, x0: number, z: number, v: number, so: SO = {}, extra: Partial<Act> = {}) => {
  const x = x0 + v * lt, ph = ((Math.abs(v * lt) / 1.3 + hash(id)) % 1);
  A.s(o, id, x, z, { mode: "march", phase: ph, stride: Math.min(1.1, Math.abs(v) / 1.3) * (o.build === "kid" ? 0.75 : 1), ...so }, { flip: v < 0, ...extra });
  return x;
};

// ---------------- o robô Faísca ----------------
export type Robo = {
  eye?: number;        // 0 apagado .. 1 aceso
  look?: number;       // -1 esquerda .. 1 direita (pupila)
  tilt?: number;       // inclinação da cabeça (rad)
  rot?: number;        // inclinação do corpo inteiro (deitado no monte)
  armR?: number;       // braço direito: 0 caído .. 1 erguido (aceno)
  armL?: boolean;      // tem o braço esquerdo? (falta no começo)
  rust?: number;       // 0 novo e brilhante .. 1 enferrujado
  happy?: number;      // olho em meia-lua (sorriso) 0..1
  sit?: boolean;       // sentado (pernas para a frente)
  panel?: number;      // painel do peito aberto 0..1
  sc?: number;
};
const BLUE = "#4f93b8", BLUE_D = "#2f6688", RUST = "#a0522d";
/** desenha o robô em metros (pé em y=0, ~0,95 m de altura) direto na tela */
export const robot = (g: Ctx, cam: Cam, x: number, y: number, z: number, t: number, R: Robo = {}) => {
  if (z - cam.z < 0.25) return;
  const [sx, sy, s0] = P(cam, x, y, z), s = s0 * (R.sc ?? 1);
  if (sx < -2 * s || sx > VW + 2 * s) return;
  const eye = R.eye ?? 0, rust = R.rust ?? 1, look = R.look ?? 0, w = new WP(g, s);
  // sombra de contato
  g.fillStyle = "rgba(28,18,36,0.35)"; g.beginPath(); g.ellipse(sx, sy, 0.42 * s, 0.07 * s, 0, 0, 7); g.fill();
  g.save(); g.translate(sx, sy); g.scale(s, -s); if (R.rot) g.rotate(R.rot);
  const body = rust > 0.5 ? "#6f8f9a" : BLUE, bodyD = rust > 0.5 ? "#4a6470" : BLUE_D;
  const rustSpots = (cx: number, cy: number, r: number, seed: number) => { if (rust <= 0) return; const q = rng(seed); for (let i = 0; i < 6; i++) w.ell(cx + (q() - 0.5) * r * 1.6, cy + (q() - 0.5) * r, r * (0.12 + 0.2 * q()), r * (0.08 + 0.14 * q()), `rgba(160,82,45,${0.75 * rust})`, 0); };
  // pernas / esteiras
  if (R.sit) { for (const k of [-0.14, 0.14]) { w.rect(k - 0.07, 0.02, 0.14, 0.16, bodyD, 2); w.rect(k - 0.1, 0, 0.26, 0.1, "#3a3440", 2); } }
  else { for (const k of [-0.13, 0.13]) { w.rect(k - 0.06, 0.08, 0.12, 0.2, bodyD, 2.5); w.ell(k, 0.06, 0.12, 0.07, "#3a3440", 2.5); } }
  const by = R.sit ? 0.12 : 0.26;
  // braço esquerdo (do robô, lado da tela à esquerda)
  if (R.armL ?? true) { w.line([[-0.24, by + 0.32], [-0.33, by + 0.1]], 9, INK); w.line([[-0.24, by + 0.32], [-0.33, by + 0.1]], 6, bodyD); w.ell(-0.34, by + 0.06, 0.06, 0.06, "#8a8f98", 2); }
  else { w.ell(-0.25, by + 0.33, 0.06, 0.06, "#3a3440", 2); for (let k = 0; k < 3; k++) w.line([[-0.27, by + 0.33], [-0.36 - 0.03 * k, by + 0.28 - 0.05 * k]], 2, ["#e2453c", "#d9b24a", "#3f6fb5"][k]); }
  // braço direito (aceno)
  const ar = R.armR ?? 0, ang = lerp(-1.95, 1.15, ar) + (ar > 0.5 ? 0.3 * Math.sin(t * 9) : 0), ex = 0.24 + 0.26 * Math.cos(ang), ey = by + 0.32 + 0.26 * Math.sin(ang);
  w.line([[0.24, by + 0.32], [ex, ey]], 9, INK); w.line([[0.24, by + 0.32], [ex, ey]], 6, bodyD); w.ell(ex, ey, 0.06, 0.06, "#8a8f98", 2);
  // tronco (barril arredondado)
  const tb: number[][] = []; for (let i = 0; i <= 24; i++) { const a = (i / 24) * Math.PI * 2; tb.push([0.25 * Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), 0.6), by + 0.2 + 0.2 * Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), 0.6)]); }
  w.poly(tb, body, 3); w.clip(tb, () => { w.rect(0.1, by - 0.05, 0.3, 0.5, "rgba(20,30,60,0.22)", 0); w.ell(-0.12, by + 0.3, 0.05, 0.1, "rgba(255,255,255,0.35)", 0); rustSpots(0, by + 0.2, 0.25, 3); });
  // painel do peito
  const pn = R.panel ?? 0;
  w.rect(-0.12, by + 0.08, 0.24, 0.2, "#2a2632", 2);
  if (pn > 0) { for (let k = 0; k < 3; k++) w.line([[-0.08 + k * 0.08, by + 0.1], [-0.06 + k * 0.07, by + 0.26]], 2.2, ["#e2453c", "#d9b24a", "#5da0e8"][k]); w.rect(-0.12 - 0.22 * pn, by + 0.08, 0.22 * pn, 0.2, "#8a8f98", 2); }
  else { w.rect(-0.12, by + 0.08, 0.24, 0.2, "#8a8f98", 2); for (const [cx, col] of [[-0.06, eye > 0.5 ? "#7cf07a" : "#3a4a3a"], [0.0, eye > 0.5 ? "#ffd84a" : "#4a4630"], [0.06, eye > 0.5 ? "#ff6a5a" : "#4a3030"]] as [number, string][]) w.ell(cx, by + 0.2, 0.022, 0.022, col, 1.2); }
  // pescoço + cabeça
  g.save(); g.translate(0, by + 0.42); g.rotate(R.tilt ?? 0);
  w.rect(-0.05, -0.02, 0.1, 0.06, "#3a3440", 2);
  const hp: number[][] = []; for (let i = 0; i <= 28; i++) { const a = (i / 28) * Math.PI * 2; hp.push([0.24 * Math.sign(Math.cos(a)) * Math.pow(Math.abs(Math.cos(a)), 0.45), 0.2 + 0.17 * Math.sign(Math.sin(a)) * Math.pow(Math.abs(Math.sin(a)), 0.45)]); }
  // antena
  w.line([[0.08, 0.36], [0.13, 0.5]], 3, INK); const ag = eye > 0.5 ? 0.6 + 0.4 * Math.sin(t * 6) : 0;
  w.ell(0.13, 0.52, 0.035, 0.035, ag > 0 ? "#ff6a5a" : "#6a3a3a", 1.8);
  w.poly(hp, body, 3); w.clip(hp, () => { w.rect(0.1, 0, 0.3, 0.4, "rgba(20,30,60,0.22)", 0); w.ell(-0.12, 0.3, 0.07, 0.03, "rgba(255,255,255,0.4)", 0); rustSpots(0, 0.2, 0.22, 9); });
  // ouvidos-parafuso
  for (const k of [-1, 1]) w.ell(k * 0.255, 0.2, 0.035, 0.06, "#8a8f98", 2);
  // olho grande
  const er = 0.11, ex2 = 0.0, ey2 = 0.2;
  w.ell(ex2, ey2, er, er, "#1a1a24", 2.5);
  if (eye > 0.02) {
    const hap = R.happy ?? 0, px = ex2 + look * 0.03;
    if (hap > 0.5) { w.line([[px - 0.06, ey2 - 0.01], [px, ey2 + 0.04], [px + 0.06, ey2 - 0.01]], 7, `rgba(120,230,255,${eye})`); }
    else { w.ell(px, ey2, 0.065, 0.065, `rgba(80,200,255,${eye})`, 0); w.ell(px, ey2, 0.035, 0.035, `rgba(220,250,255,${eye})`, 0); }
  }
  w.ell(ex2 - 0.04, ey2 + 0.05, 0.025, 0.015, "rgba(255,255,255,0.5)", 0);
  g.restore();
  g.restore();
  // brilho do olho (aditivo) — posição aproximada da cabeça
  if (eye > 0.05) { const hh = by + 0.62, hx = sx - Math.sin(R.rot ?? 0) * hh * s, hy = sy - Math.cos(R.rot ?? 0) * hh * s; glow(g, hx, hy, 0.45 * s * (0.6 + eye), "rgba(90,210,255,1)", 0.55 * eye); }
};

// ---------------- objetos ----------------
/** carrinho de mão (vista lateral, frente para a direita) */
export const wheelbarrow = (g: Ctx, cam: Cam, x: number, z: number, t: number, wheelAng: number, flip = false) => {
  const [sx, sy, s] = P(cam, x, 0, z); const w = new WP(g, s);
  g.save(); g.translate(sx, sy); g.scale(flip ? -s : s, -s);
  w.line([[-0.8, 0.55], [0.15, 0.35]], 5, "#6a4426"); w.line([[-0.55, 0.42], [-0.6, 0.0]], 4, "#6a4426");
  w.poly([[-0.4, 0.4], [0.45, 0.35], [0.6, 0.75], [-0.55, 0.78]], "#3f8a5a", 3); w.line([[-0.5, 0.7], [0.55, 0.68]], 1.5, "rgba(0,0,0,0.3)");
  w.ell(0.38, 0.16, 0.16, 0.16, "#26222a", 2.5); w.ell(0.38, 0.16, 0.06, 0.06, "#8a8f98", 1.5);
  for (let k = 0; k < 4; k++) { const a = wheelAng + (k * Math.PI) / 2; w.line([[0.38, 0.16], [0.38 + 0.13 * Math.cos(a), 0.16 + 0.13 * Math.sin(a)]], 1.5, "#8a8f98"); }
  g.restore();
};
/** folha da porta da casa abrindo (0 fechada .. 1 aberta), luz quente vazando */
export const houseDoor = (A: Sc, open: number, lightA: number) => {
  A.fx(5.95, (g, c) => {
    const [x0, y0] = P(c, 1.7, 0, 6), [x1, y1] = P(c, 2.85, 2.15, 6);
    if (lightA > 0) { const gr = g.createLinearGradient(0, y1, 0, y0); gr.addColorStop(0, `rgba(255,214,140,${lightA})`); gr.addColorStop(1, `rgba(255,190,110,${lightA})`); g.fillStyle = gr; g.fillRect(x0, y1, x1 - x0, y0 - y1); }
    const k = 1 - open * 0.92, wpx = (x1 - x0) * k;
    g.fillStyle = "#7a4a2e"; g.strokeStyle = INK; g.lineWidth = 6; g.fillRect(x0, y1, wpx, y0 - y1); g.strokeRect(x0, y1, wpx, y0 - y1);
    g.fillStyle = "#e8c45a"; g.beginPath(); g.arc(x0 + wpx * 0.85, (y0 + y1) / 2, 7, 0, 7); g.fill();
  });
  if (lightA > 0) A.fx(-1, (g, c) => { // feixe de luz no chão
    const [a0, b0] = P(c, 1.7, 0, 6), [a1] = P(c, 2.85, 0, 6), [c0, d0] = P(c, 0.6, 0, 1.2), [c1] = P(c, 3.6, 0, 1.2);
    g.save(); g.globalCompositeOperation = "lighter"; const gr = g.createLinearGradient(0, b0, 0, d0); gr.addColorStop(0, `rgba(255,200,120,${0.35 * lightA})`); gr.addColorStop(1, "rgba(255,200,120,0)");
    g.fillStyle = gr; g.beginPath(); g.moveTo(a0, b0); g.lineTo(a1, b0); g.lineTo(c1, d0); g.lineTo(c0, d0); g.fill(); g.restore();
  });
};
/** lâmpada pendurada com brilho */
export const bulb = (A: Sc, x: number, y: number, z: number, t: number, a = 1) => {
  A.fx(z, (g, c) => { const [sx, sy, s] = P(c, x, y, z), [, ty] = P(c, x, 4.2, z); g.strokeStyle = INK; g.lineWidth = Math.max(2, 0.012 * s); g.beginPath(); g.moveTo(sx, ty); g.lineTo(sx, sy); g.stroke();
    g.fillStyle = "#fff4c8"; g.beginPath(); g.ellipse(sx, sy + 0.05 * s, 0.05 * s, 0.07 * s, 0, 0, 7); g.fill(); });
  A.light((g) => { const [sx, sy, s] = P(A.cam, x, y, z), fl = 0.95 + 0.05 * Math.sin(t * 13); glow(g, sx, sy + 0.05 * s, 1.4 * s, "rgba(255,200,120,1)", 0.3 * a * fl); glow(g, sx, sy + 0.05 * s, 0.22 * s, "rgba(255,245,210,1)", 0.7 * a); });
};
/** faíscas balísticas a partir de um ponto do mundo */
export const sparks = (A: Sc, age: number, x: number, y: number, z: number, n = 18, seed = 1) => {
  if (age < 0 || age > 0.9) return;
  A.light((g) => {
    const [sx, sy, s] = P(A.cam, x, y, z), r = rng(seed);
    glow(g, sx, sy, 0.5 * s * (1 - age / 0.9), "rgba(255,220,140,1)", 0.9 * (1 - age / 0.3));
    g.save(); g.globalCompositeOperation = "lighter"; g.lineCap = "round";
    for (let i = 0; i < n; i++) { const vx = (r() - 0.5) * 3.2, vy = 0.6 + r() * 2.4, tt = age * (0.7 + 0.5 * r());
      const px = sx + vx * tt * s, py = sy - (vy * tt - 4.9 * tt * tt) * s, qx = sx + vx * (tt - 0.03) * s, qy = sy - (vy * (tt - 0.03) - 4.9 * (tt - 0.03) ** 2) * s;
      g.strokeStyle = `rgba(255,${200 + Math.round(55 * r())},120,${1 - age})`; g.lineWidth = Math.max(2, 0.012 * s); g.beginPath(); g.moveTo(qx, qy); g.lineTo(px, py); g.stroke(); }
    g.restore();
  });
};
/** poeira que sobe (quando algo bate no chão) */
export const dust = (A: Sc, age: number, x: number, z: number, size = 1, seed = 2) => {
  if (age < 0 || age > 1.6) return;
  A.fx(z - 0.05, (g, c) => { for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI, d = size * (0.2 + 0.6 * easeOut(age)) * (0.6 + 0.6 * hash(seed + i));
    const [sx, sy, s] = P(c, x + Math.cos(a) * d * (i % 2 ? 1 : -1), 0.1 + age * 0.3 * size, z); puff(g, sx, sy, 0.25 * size * s * (0.6 + age), [190, 160, 130], 0.5 * clamp(1 - age / 1.6)); } });
};
export { lerp, clamp, smooth, easeOut, hash };
