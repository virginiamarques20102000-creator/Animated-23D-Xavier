// Our own flat 2D cartoon cast (riflemen, officer, townsfolk, kid, parent) + 2D effects, drawn on a canvas.
// Construction v2 (characters.md, our own cast): superellipse heads (pointed crown 1.75 / full jaw 2.3, chin taper,
// seeded side bulge + tilt), bean torsos, single-stroke limbs with ink-dot hands, a thick-thin plum outline weighted
// away from the light, soft painted crescents, deadpan lidded eyes, no blush, no catchlights.
// Design space 600 x 1000 units (soles at y = 975); the canvas transform scales it.
export const INK = "#241726";
export const SKIN = "#ffe2c2";
const WHITE = "#ffffff";
const MOUTH = "#5a1e28";
const TONGUE = "#e86e78";
type C3 = [number, number, number];
const SH_SKIN: C3 = [0.96, 0.86, 0.84]; // measured shadow/lit ratio on skin heads
const SH_CLOTH: C3 = [0.64, 0.66, 0.74]; // torsos: lit side -> far side ~0.65
const SH_FELT: C3 = [0.62, 0.62, 0.7];

export type Build = "adult" | "stout" | "kid";
export type Outfit = {
  jacket: string; pants: string; boots: string; hat?: string | null; belt?: string | null; buttons?: string; rifle?: boolean;
  sash?: string; sword?: boolean; moustache?: string; skin?: string; head?: number; cap?: string; hair?: string; dress?: string;
  build?: Build; glasses?: boolean; scarf?: string; stars?: boolean;
  /** face paint band across the eyes, teeth necklace, gold cross pendant, band colour of a headband */
  paint?: string; necklace?: boolean; cross?: boolean; band?: string;
  beard?: string; tie?: string; medals?: boolean; star?: boolean; mstyle?: "brush";
  /** viking: round shield on the left arm (colour, second colour, pattern 0..4), long hair under a helmet, braided beard, fur collar, cloak behind */
  /** traços do rosto (se faltar algum, sai do id do boneco: cada um fica diferente) */
  cara?: Partial<Tracos>;
  shield?: string; shieldB?: string; shieldP?: number; mane?: string; braid?: boolean; fur?: string; cloak?: string; beardLong?: boolean;
  /** cruzadas: cor da cruz no peito (Templários/Jerusalém), cota de malha nos braços, luvas, escudo normando (pipa), boné no centro do turbante */
  cruz?: string; cruzJ?: boolean; malha?: boolean; luva?: string; kite?: boolean; kulah?: string; faixa?: string;
};
type P2 = [number, number];
/** traços do rosto: tamanho e distância dos olhos, sobrancelha (espessura, comprimento, inclinação, altura), nariz, boca, marcas */
export type Tracos = { olho: number; vao: number; alt: number; sob: number; sobL: number; sobI: number; sobY: number; nariz: number; boca: number; bocaY: number;
  cicatriz: number; sardas: boolean; rugas: number; olheira: boolean; tapaolho: boolean; pintura: string | null; unida: boolean; pupila: number; mascara?: string | false; morto?: boolean; olhudo?: boolean; zumbi?: number };
const hs = (n: number) => { const x = Math.sin(n * 91.7 + 13.3) * 43758.5453; return x - Math.floor(x); };
export const tracos = (o: Outfit, seed: number): Tracos => { const r = (k: number) => hs(seed * 7.13 + k * 3.71);
  return { olho: 0.78 + r(1) * 0.5, vao: 0.86 + r(2) * 0.3, alt: (r(3) - 0.5) * 5, sob: 0.7 + r(4) * 0.9, sobL: 0.75 + r(5) * 0.5, sobI: (r(6) - 0.5) * 5, sobY: (r(7) - 0.5) * 5,
    nariz: Math.floor(r(8) * 5), boca: 0.8 + r(9) * 0.45, bocaY: (r(10) - 0.5) * 4, cicatriz: r(11) < 0.12 ? (r(12) < 0.5 ? 1 : 2) : 0, sardas: r(13) < 0.14, rugas: r(14) < 0.2 ? 1 + Math.floor(r(15) * 2) : 0,
    olheira: r(16) < 0.18, tapaolho: false, pintura: null, unida: r(17) < 0.08, pupila: r(18) < 0.5 ? 0 : 1, ...(o.cara ?? {}) } as Tracos; };

const rad = (d: number) => (d * Math.PI) / 180;
const clamp = (x: number, a: number, b: number) => Math.max(a, Math.min(b, x));
export const mul = (c: string, m: C3) => {
  const n = parseInt(c.slice(1), 16);
  const ch = (v: number, k: number) => Math.min(255, Math.round(v * k)).toString(16).padStart(2, "0");
  return `#${ch((n >> 16) & 255, m[0])}${ch((n >> 8) & 255, m[1])}${ch(n & 255, m[2])}`;
};
export const shade = (c: string, k: number) => mul(c, [k, k, k]);
export const mix = (a: string, b: string, t: number) => {
  const A = parseInt(a.slice(1), 16), B = parseInt(b.slice(1), 16);
  const ch = (s: number) => Math.round(((A >> s) & 255) * (1 - t) + ((B >> s) & 255) * t).toString(16).padStart(2, "0");
  return `#${ch(16)}${ch(8)}${ch(0)}`;
};
/** deterministic per-character random in [0, 1) */
const rnd = (seed: number, k: number) => { const x = Math.sin(seed * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
const rotPts = (pts: P2[], a: number, cx: number, cy: number): P2[] =>
  pts.map(([x, y]) => [cx + (x - cx) * Math.cos(a) - (y - cy) * Math.sin(a), cy + (x - cx) * Math.sin(a) + (y - cy) * Math.cos(a)]);
const rotAbout = (q: P2, a: number, c: P2): P2 => rotPts([q], a, c[0], c[1])[0];
const lerp2 = (a: P2, b: P2, t: number): P2 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
/** smooth curve from a through (near) k to b, as a polyline */
const curve = (a: P2, k: P2, b: P2, n = 10): P2[] => {
  const c: P2 = [2 * k[0] - (a[0] + b[0]) / 2, 2 * k[1] - (a[1] + b[1]) / 2], out: P2[] = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n, s = 1 - t;
    out.push([s * s * a[0] + 2 * s * t * c[0] + t * t * b[0], s * s * a[1] + 2 * s * t * c[1] + t * t * b[1]]);
  }
  return out;
};

export const RIFLEMAN: Outfit = { jacket: "#357650", pants: "#3d4440", boots: INK, hat: "shako", belt: "#f1efe6", buttons: "#d9dde0", rifle: true };
export const OFFICER: Outfit = { ...RIFLEMAN, hat: "shako_tall", buttons: "#e8c45a", sash: "#c0353a", sword: true, moustache: "#4a3020", rifle: false, belt: null, build: "stout" };
export const KID: Outfit = { jacket: "#f08a2c", pants: "#3b5b9a", boots: "#f4f1ea", hat: "cap", cap: "#e2453c", build: "kid" };
export const PARENT: Outfit = { jacket: "#7b5ac9", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#5a3b2a" };
export const SKINS = [SKIN, "#f5c9a0", "#ecd0b6", "#c99067"];

export const soldier = (v = 0, extra: Partial<Outfit> = {}): Outfit => {
  const o: Outfit = { ...RIFLEMAN, skin: SKINS[v % 4] };
  if (v % 4 === 1) o.moustache = "#4a3426";
  if (v % 4 === 3) o.moustache = "#2a201a";
  return { ...o, ...extra };
};

export const townsfolk = (v = 0): Outfit => {
  const coats = ["#3f6fb5", "#8c3b4a", "#5d7a3a", "#b5653f", "#2f5f6a", "#7b5ac9"];
  const o: Outfit = { jacket: coats[v % 6], pants: "#3b3f52", boots: "#4a3426", skin: SKINS[v % 4] };
  return v % 2 ? { ...o, hat: "bonnet", dress: ["#d9a441", "#c25a7a", "#5a8fc2"][v % 3] } : { ...o, hat: "tophat" };
};

export class Pen {
  g: CanvasRenderingContext2D;
  ol = 12;
  /** [angle, cx, cy] rotation about (cx, cy), optional post-translation [.., dx, dy] */
  rot: number[] | null = null;
  constructor(g: CanvasRenderingContext2D) { this.g = g; }
  P(x: number, y: number): P2 {
    if (!this.rot) return [x, y];
    const r = this.rot, a = r[0], cx = r[1], cy = r[2], dx = r.length > 3 ? r[3] : 0, dy = r.length > 4 ? r[4] : 0, c = Math.cos(a), s = Math.sin(a);
    return [cx + (x - cx) * c - (y - cy) * s + dx, cy + (x - cx) * s + (y - cy) * c + dy];
  }
  path(pts: P2[], close: boolean) {
    const g = this.g;
    g.beginPath();
    pts.forEach((p, i) => { const [x, y] = this.P(p[0], p[1]); if (i) g.lineTo(x, y); else g.moveTo(x, y); });
    if (close) g.closePath();
  }
  /** filled shape with an ink outline; fill=null draws the outline only */
  poly(pts: P2[], fill: string | null, ol?: number) {
    const g = this.g, w = ol ?? this.ol;
    this.path(pts, true);
    if (fill) { g.fillStyle = fill; g.fill(); }
    if (w) { g.lineWidth = w; g.strokeStyle = INK; g.lineJoin = "round"; g.stroke(); }
  }
  ell(cx: number, cy: number, rx: number, ry: number, fill: string | null, ol?: number, a0 = 0, a1 = 360, rot = 0) {
    this.poly(ellPts(cx, cy, rx, ry, a0, a1, rot), fill, ol);
  }
  /** thick round-capped limb with an ink rim (effects, rope) */
  line(pts: P2[], fill: string, w: number, ink = true) {
    const g = this.g;
    g.lineCap = "round"; g.lineJoin = "round";
    if (ink) { this.path(pts, false); g.strokeStyle = INK; g.lineWidth = w + 2 * this.ol * 0.9; g.stroke(); }
    this.path(pts, false); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
  }
  stroke(pts: P2[], w: number, fill = INK) {
    const g = this.g;
    g.lineCap = "round"; g.lineJoin = "round";
    this.path(pts, false); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
  }
  arc(cx: number, cy: number, rx: number, ry: number, a0: number, a1: number, w: number, fill = INK) {
    const pts: P2[] = [];
    for (let i = 0; i <= 24; i++) pts.push([cx + rx * Math.cos(rad(a0 + ((a1 - a0) * i) / 24)), cy + ry * Math.sin(rad(a0 + ((a1 - a0) * i) / 24))]);
    this.stroke(pts, w, fill);
  }
  dot(cx: number, cy: number, r: number, fill = INK) {
    const [x, y] = this.P(cx, cy);
    this.g.beginPath(); this.g.arc(x, y, r, 0, Math.PI * 2); this.g.fillStyle = fill; this.g.fill();
  }
  /** draw with a closed shape as clip */
  clip(pts: P2[], fn: () => void) { const g = this.g; g.save(); this.path(pts, true); g.clip(); fn(); g.restore(); }
  /** flat fill + soft crescent on the side away from the light (light = canvas angle the light comes FROM).
   *  Radial ramp centred `shift` R toward the light: flat out to ~0.6 R on the far side, full shadow by ~0.8 R. */
  shadedFill(pts: P2[], base: string, shadow: string, light: number, R: number, shift = 0.45, r0 = 1.05, r1 = 1.25) {
    const g = this.g, n = pts.length;
    let cx = 0, cy = 0;
    for (const [x, y] of pts) { cx += x / n; cy += y / n; }
    const [gx, gy] = this.P(cx + Math.cos(light) * shift * R, cy + Math.sin(light) * shift * R);
    const gr = g.createRadialGradient(gx, gy, 0, gx, gy, r1 * R);
    gr.addColorStop(0, base); gr.addColorStop(r0 / r1, base); gr.addColorStop(1, shadow);
    this.path(pts, true); g.fillStyle = gr; g.fill();
  }
  /** broad gradient across a shape along the light: lit edge = base, far edge = shadow (torsos, coats) */
  gradFill(pts: P2[], base: string, shadow: string, light: number, flat = 0.22) {
    const g = this.g, dx = Math.cos(light), dy = Math.sin(light), n = pts.length;
    let cx = 0, cy = 0, lo = Infinity, hi = -Infinity;
    for (const [x, y] of pts) { cx += x / n; cy += y / n; const d = x * dx + y * dy; lo = Math.min(lo, d); hi = Math.max(hi, d); }
    const dc = cx * dx + cy * dy;
    const [ax, ay] = this.P(cx + dx * (hi - dc), cy + dy * (hi - dc)), [bx, by] = this.P(cx + dx * (lo - dc), cy + dy * (lo - dc));
    const gr = g.createLinearGradient(ax, ay, bx, by);
    gr.addColorStop(0, base); gr.addColorStop(flat, base); gr.addColorStop(1, shadow);
    this.path(pts, true); g.fillStyle = gr; g.fill();
  }
  /** thick-thin ink ring: w(θ) = w0 (1 + k cos(θ − thick)), θ from the contour centroid (canvas angles) */
  inkRing(pts: P2[], w0: number, thick: number, k = 0.45, col = INK) {
    const n = pts.length;
    let cx = 0, cy = 0;
    for (const [x, y] of pts) { cx += x / n; cy += y / n; }
    const out: P2[] = [], inn: P2[] = [];
    pts.forEach((q, i) => {
      const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
      let nx = b[1] - a[1], ny = a[0] - b[0]; // outward normal for clockwise-on-screen contours
      const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
      const h = 0.5 * w0 * (1 + k * Math.cos(Math.atan2(q[1] - cy, q[0] - cx) - thick));
      out.push([q[0] + nx * h, q[1] + ny * h]); inn.push([q[0] - nx * h, q[1] - ny * h]);
    });
    const g = this.g;
    const trace = (r: P2[]) => { r.forEach(([x0, y0], i) => { const [x, y] = this.P(x0, y0); if (i) g.lineTo(x, y); else g.moveTo(x, y); }); g.closePath(); };
    g.beginPath(); trace(out); trace(inn.reverse());
    g.fillStyle = col; g.fill("evenodd");
  }
  /** flat strap with a thin ink rim (cross belts, sash, rifle, handles) */
  band(pts: P2[], fill: string, w: number, rim: number, cap: CanvasLineCap = "butt") {
    const g = this.g; g.lineCap = cap; g.lineJoin = "round";
    this.path(pts, false); g.strokeStyle = INK; g.lineWidth = w + 2 * rim; g.stroke();
    this.path(pts, false); g.strokeStyle = fill; g.lineWidth = w; g.stroke();
    g.lineCap = "round";
  }
}

const ellPts = (cx: number, cy: number, rx: number, ry: number, a0 = 0, a1 = 360, rot = 0, n = 48): P2[] => {
  const r = rad(rot), pts: P2[] = [];
  for (let i = 0; i <= n; i++) {
    const a = rad(a0 + ((a1 - a0) * i) / n), x = rx * Math.cos(a), y = ry * Math.sin(a);
    pts.push([cx + x * Math.cos(r) - y * Math.sin(r), cy + x * Math.sin(r) + y * Math.cos(r)]);
  }
  return pts;
};

const rrect = (x0: number, y0: number, x1: number, y1: number, r: number, n = 8): P2[] => {
  const pts: P2[] = [];
  for (const [cx, cy, a] of [[x1 - r, y0 + r, -90], [x1 - r, y1 - r, 0], [x0 + r, y1 - r, 90], [x0 + r, y0 + r, 180]])
    for (let i = 0; i <= n; i++) pts.push([cx + r * Math.cos(rad(a + (90 * i) / n)), cy + r * Math.sin(rad(a + (90 * i) / n))]);
  return pts;
};

/** tapered stroke, thick end at a: brows, moustache halves */
const taper = (p: Pen, a: P2, b: P2, wa: number, wb: number, col = INK) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l;
  p.poly([[a[0] + nx * wa / 2, a[1] + ny * wa / 2], [b[0] + nx * wb / 2, b[1] + ny * wb / 2],
    [b[0] - nx * wb / 2, b[1] - ny * wb / 2], [a[0] - nx * wa / 2, a[1] - ny * wa / 2]], col, 0);
  p.dot(a[0], a[1], wa / 2, col); p.dot(b[0], b[1], wb / 2, col);
};

// ---------------- contours ----------------
export type Blob = { a: number; b: number; nTop: number; nBot: number; egg: number; asym: number; rot: number; noise: number; seed: number };

/** superellipse "bean": separate crown / jaw exponents, egg taper (neg = narrower chin), one-side bulge, soft noise.
 *  Points run right -> down -> left -> up (clockwise on screen). */
export const blobPts = (cx: number, cy: number, B: Blob, n = 72): P2[] => {
  const ph = [rnd(B.seed, 11), rnd(B.seed, 12), rnd(B.seed, 13)].map((v) => v * Math.PI * 2);
  const pts: P2[] = [];
  for (let i = 0; i < n; i++) {
    const t = (i / n) * Math.PI * 2, c = Math.cos(t), s = Math.sin(t), e = 2 / (s < 0 ? B.nTop : B.nBot);
    let X = Math.sign(c) * Math.abs(c) ** e;
    const Y = Math.sign(s) * Math.abs(s) ** e;
    X *= (1 + B.egg * Y) * (1 + B.asym * Math.sign(X));
    const r = 1 + B.noise * (Math.cos(2 * t + ph[0]) + 0.7 * Math.cos(3 * t + ph[1]) + 0.5 * Math.cos(4 * t + ph[2]));
    const x = B.a * X * r, y = B.b * Y * r;
    pts.push([cx + x * Math.cos(B.rot) - y * Math.sin(B.rot), cy + x * Math.sin(B.rot) + y * Math.cos(B.rot)]);
  }
  return pts;
};

/** measured head: H/W 0.94, slightly pointed crown (1.75), fuller jaw (2.3), chin taper -0.12, 8 % bulge to the facing side */
export const headBlob = (seed: number, a = 118, facing = 0): Blob => ({
  a, b: a * (0.94 + 0.08 * (rnd(seed, 1) - 0.5)),
  nTop: 1.75 + 0.3 * (rnd(seed, 2) - 0.5), nBot: 2.3 + 0.3 * (rnd(seed, 3) - 0.5),
  egg: -0.12 + 0.06 * (rnd(seed, 4) - 0.5),
  asym: (0.06 + 0.04 * rnd(seed, 5)) * (facing || (rnd(seed, 6) < 0.5 ? -1 : 1)),
  rot: rad(8 * (rnd(seed, 7) - 0.5)), noise: 0.008, seed,
});

/** thickest outline direction: away from the light, pulled toward the ground (64 deg measured for upper-left light) */
export const thickAngle = (light: number) => Math.atan2(-Math.sin(light) + 0.8, -Math.cos(light));
const DEF_LIGHT = rad(-120);

// ---------------- faces ----------------
export type Expr = "neutral" | "stern" | "grin" | "laugh" | "whistle" | "nervous" | "shock" | "relief" | "relief_open" | "dazed"
  | "pained" | "smile" | "smile_closed" | "lick" | "shout" | "sad" | "fear";
type EyeK = "dot" | "small" | "lid" | "slit" | "happy" | "dash" | "squeeze" | "shock" | "shockHalf" | "spiral";
type MouthK = "dash" | "frown" | "smirk" | "smile" | "smileWide" | "grin" | "laugh" | "o" | "O" | "wave" | "teeth" | "lick";
/** eyes [back, front], brows [inner, outer] offsets in u (+ = down), mouth kind */
const FACE: Record<Expr, { eye: [EyeK, EyeK]; brow: [number, number]; mouth: MouthK }> = {
  neutral: { eye: ["lid", "lid"], brow: [0, -1], mouth: "dash" },
  stern: { eye: ["lid", "lid"], brow: [3, -2], mouth: "frown" },
  grin: { eye: ["happy", "happy"], brow: [-3, -3], mouth: "grin" },
  laugh: { eye: ["squeeze", "squeeze"], brow: [-4, -4], mouth: "laugh" },
  whistle: { eye: ["dash", "dash"], brow: [-2, -4], mouth: "o" },
  nervous: { eye: ["small", "small"], brow: [-3, 2], mouth: "wave" },
  shock: { eye: ["shock", "shock"], brow: [-7, -6], mouth: "O" },
  relief: { eye: ["happy", "happy"], brow: [-2, 1], mouth: "smileWide" },
  relief_open: { eye: ["happy", "happy"], brow: [-2, 1], mouth: "grin" },
  dazed: { eye: ["spiral", "spiral"], brow: [-3, 2], mouth: "wave" },
  pained: { eye: ["squeeze", "lid"], brow: [-3, 2], mouth: "teeth" },
  smile: { eye: ["dot", "dot"], brow: [0, -1], mouth: "smirk" },
  smile_closed: { eye: ["happy", "happy"], brow: [0, -1], mouth: "smile" },
  lick: { eye: ["dot", "dot"], brow: [0, -1], mouth: "lick" },
  shout: { eye: ["lid", "lid"], brow: [4, -3], mouth: "O" },
  sad: { eye: ["lid", "lid"], brow: [-4, 3], mouth: "frown" },
  fear: { eye: ["small", "small"], brow: [-5, 1], mouth: "o" },
};
const halfLid = (k: EyeK): EyeK => (k === "dot" || k === "small" ? "lid" : k === "lid" ? "slit" : k === "shock" ? "shockHalf" : k);
const eyeKind = (k: EyeK, lid: number): EyeK =>
  lid >= 1 && k !== "happy" && k !== "squeeze" && k !== "spiral" ? "dash" : lid > 0 ? halfLid(k) : k;
const lidOf = (b: boolean | number | undefined) => (b === true ? 1 : Number(b) || 0);

const eye = (p: Pen, kind: EyeK, x: number, ey: number, u: number, side: number, look: number, skin: string) => {
  const lx = x + look * 3 * u, lw = 3.8 * u;
  switch (kind) {
    case "dot": p.ell(lx, ey, 3.8 * u, 5.5 * u, INK, 0); break;
    case "small": p.ell(lx, ey, 3 * u, 4.4 * u, INK, 0); break;
    case "lid": p.ell(lx, ey - u, 7 * u, 6 * u, INK, 0, 0, 180); p.stroke([[x - 9 * u, ey - u], [x + 9 * u, ey - u]], lw); break;
    case "slit": p.ell(lx, ey, 7 * u, 2.6 * u, INK, 0, 0, 180); p.stroke([[x - 9 * u, ey], [x + 9 * u, ey]], lw); break;
    case "happy": p.arc(x, ey + 3 * u, 8 * u, 6 * u, 200, 340, lw); break;
    case "dash": p.stroke([[x - 8.5 * u, ey], [x + 8.5 * u, ey]], lw); break;
    case "squeeze": p.stroke([[x + 6 * u * side, ey - 5 * u], [x - 6 * u * side, ey], [x + 6 * u * side, ey + 5 * u]], lw); break;
    case "shock": case "shockHalf":
      p.ell(x, ey, 11 * u, 11 * u, WHITE, 2.6 * u); p.dot(lx - side * 1.5 * u, ey + 1.5 * u, 3 * u);
      if (kind === "shockHalf") { p.ell(x, ey, 11 * u, 11 * u, skin, 0, 180, 360); p.stroke([[x - 11 * u, ey], [x + 11 * u, ey]], 2.6 * u); }
      break;
    default: {
      const s: P2[] = [];
      for (let t = 1; t < 15; t++) s.push([x + Math.cos(t * 0.9) * t * 0.55 * u, ey + Math.sin(t * 0.9) * t * 0.55 * u]);
      p.stroke(s, 2.4 * u);
    }
  }
};

/** open "D" mouth with a white teeth band (+ tongue) */
const dmouth = (p: Pen, mx: number, y: number, rx: number, ry: number, u: number, tongue = false) => {
  p.ell(mx, y, rx, ry, MOUTH, 0, 0, 180);
  p.clip([[mx - rx, y], [mx + rx, y], [mx + rx, y + 3 * u], [mx - rx, y + 3 * u]], () => p.ell(mx, y, rx, ry, WHITE, 0, 0, 180));
  if (tongue) p.ell(mx + 2 * u, y + 0.62 * ry, 0.4 * rx, 0.28 * ry, TONGUE, 0);
  p.ell(mx, y, rx, ry, null, 3 * u, 0, 180);
};

const mouth = (p: Pen, kind: MouthK, mx: number, my: number, u: number, k = 1) => {
  const mw = 4 * u;
  switch (kind) {
    case "dash": p.stroke([[mx - 5.5 * u * k, my], [mx + 5.5 * u * k, my - 0.8 * u]], mw); break;
    case "frown": p.arc(mx, my + 3 * u, 6.5 * u * k, 3.5 * u, 200, 340, mw); break;
    case "smirk": p.arc(mx + u, my - 3 * u, 7 * u * k, 4 * u, 10, 150, mw); break;
    case "smile": p.arc(mx, my - 3 * u, 8 * u * k, 4.5 * u, 20, 160, mw); break;
    case "smileWide": p.arc(mx, my - 4 * u, 11 * u * k, 6 * u, 15, 165, mw); break;
    case "grin": dmouth(p, mx, my - u, 12 * u * k, 8 * u, u); break;
    case "laugh": dmouth(p, mx, my, 16 * u * k, 11 * u, u, true); break;
    case "o": p.ell(mx + 4 * u, my, 3.5 * u, 4 * u, MOUTH, 2.8 * u); break;
    case "O": p.ell(mx, my + 2 * u, 9 * u * k, 11 * u, MOUTH, 3.2 * u); break;
    case "wave": { const s: P2[] = []; for (let i = 0; i <= 12; i++) s.push([mx - 9 * u * k + i * 1.5 * u * k, my + 1.5 * u * Math.sin(i * 1.3)]); p.stroke(s, 3 * u); break; }
    case "teeth":
      p.poly([[mx - 12 * u * k, my - 4 * u], [mx + 12 * u * k, my - 4 * u], [mx + 11 * u * k, my + 4 * u], [mx - 11 * u * k, my + 4 * u]], WHITE, 3 * u);
      for (const j of [-1, 0, 1]) p.stroke([[mx + j * 6 * u * k, my - 4 * u], [mx + j * 6 * u * k, my + 4 * u]], 1.5 * u);
      break;
    case "lick": p.arc(mx, my - 3 * u, 8 * u * k, 4.5 * u, 20, 160, mw); p.ell(mx + 6 * u * k, my + 3 * u, 3.6 * u, 4.6 * u, TONGUE, 2.4 * u); break;
  }
};

/** face v2 (front / 3-4). u = 1 % of the head path width W. Eyes 26u apart on the centre line, brows 20u up, mouth 20u
 *  down, everything slid toward the facing side. No blush, no catchlights. */
const faceFront = (p: Pen, cx: number, cy: number, W: number, expr: Expr, facing: number, look: number, lid: number, brim: boolean,
  skin: string, moustache?: string, stout = false, glasses = false, brush = false, tr?: Tracos) => {
  const u = W / 100, F = FACE[expr], fx = cx + 7 * u * facing;
  if (tr) { // marcas que ficam atrás dos olhos e da boca
    if (tr.rugas) for (let k = 0; k < tr.rugas + 1; k++) p.stroke([[fx - 14 * u, cy - 33 * u - k * 5 * u], [fx, cy - 35 * u - k * 5 * u], [fx + 14 * u, cy - 33 * u - k * 5 * u]], 1.4 * u, "rgba(80,40,30,0.55)");
    if (tr.sardas) for (let k = 0; k < 12; k++) p.dot(fx + (k % 2 ? 1 : -1) * (14 + hs(k) * 10) * u, cy + (7 + hs(k + 9) * 7) * u, 1.1 * u, "rgba(150,80,40,0.6)");
    if (tr.olheira) for (const sd of [-1, 1]) p.arc(fx + sd * 13 * u, cy + 7 * u, 7 * u, 2.5 * u, 20, 160, 1.4 * u, "rgba(90,50,60,0.5)");
    if (tr.pintura) for (const sd of [-1, 1]) p.stroke([[fx + sd * 6 * u, cy - 6 * u], [fx + sd * 26 * u, cy + 4 * u]], 4 * u, tr.pintura);
  }
  if (tr?.mascara) { const mc = tr.mascara, mx0 = fx, top0 = cy - 37 * u, bot = cy + 45 * u, esc = mix(mc, "#3a404a", 0.55), luz = "#fbfcfd";
    const pts: P2[] = []; for (let i = 0; i <= 32; i++) { const a0 = Math.PI * 2 * i / 32, sn = Math.sin(a0), rx = 42 * u * (sn > 0 ? 1 - 0.3 * sn * sn : 1), ry = sn > 0 ? bot - cy : cy - top0; pts.push([mx0 + Math.cos(a0) * rx, cy + sn * ry]); }
    const g0 = p.g, gr = g0.createLinearGradient(mx0 - 30 * u, top0, mx0 + 34 * u, bot); gr.addColorStop(0, luz); gr.addColorStop(0.35, mc); gr.addColorStop(0.75, mix(mc, "#5a626e", 0.35)); gr.addColorStop(1, mix(mc, "#3a404a", 0.5));
    p.path(pts, true); g0.fillStyle = gr; g0.fill(); p.poly(pts, null, 2.4 * u);
    for (const sd of [-1, 1]) { const ex0 = mx0 + sd * 13.5 * u, ey0 = cy + 1 * u;
      p.arc(ex0, ey0 - 7.5 * u, 11 * u, 4.5 * u, 200, 340, 3 * u, esc); // arco da sobrancelha esculpida
      const olho: P2[] = []; for (let k = 0; k <= 16; k++) { const a1 = Math.PI * 2 * k / 16; olho.push([ex0 + Math.cos(a1) * 8 * u, ey0 + Math.sin(a1) * (Math.sin(a1) < 0 ? 3.6 : 2.8) * u]); }
      p.poly(olho, "#161219", 1.4 * u); p.dot(ex0 + look * 2.6 * u, ey0, 2.1 * u, "#cfd8e2"); p.dot(ex0 + look * 2.6 * u, ey0, 1.1 * u, "#161219");
      p.stroke([[mx0 + sd * 22 * u, cy + 8 * u], [mx0 + sd * 26 * u, cy + 20 * u]], 1.2 * u, "rgba(70,76,88,0.35)"); }
    p.stroke([[mx0 - 1.5 * u, cy - 4 * u], [mx0 - 2.5 * u, cy + 11 * u]], 2.2 * u, "rgba(255,255,255,0.65)");
    p.stroke([[mx0 + 2.5 * u, cy - 2 * u], [mx0 + 3.8 * u, cy + 11 * u], [mx0 - 3.5 * u, cy + 13.5 * u]], 1.8 * u, esc);
    p.arc(mx0, cy + 22 * u, 7 * u, 2.6 * u, 200, 340, 1.8 * u, esc); p.arc(mx0, cy + 21.5 * u, 6 * u, 2.2 * u, 20, 160, 1.6 * u, esc);
    p.arc(mx0, cy + 31 * u, 6 * u, 2 * u, 20, 160, 1.2 * u, "rgba(60,66,78,0.4)");
    p.arc(mx0 - 12 * u, cy - 24 * u, 15 * u, 7 * u, 200, 290, 3.2 * u, "rgba(255,255,255,0.75)"); p.arc(mx0 + 20 * u, cy + 18 * u, 10 * u, 10 * u, 300, 380, 2 * u, "rgba(255,255,255,0.35)");
    for (const sd of [-1, 1]) p.dot(mx0 + sd * 35 * u, cy - 6 * u, 1.8 * u, "#c9a24a");
    return; }
  if (tr?.zumbi) { // morto-vivo: órbitas fundas, olhos abertos leitosos (ou vermelhos nos mutantes), veias, boca aberta com dentes e sangue
    const zv = tr.zumbi, iris = zv >= 3 ? "#ff3a1a" : zv === 2 ? "#e8d870" : "#d8e0dc", abre = 0.55 + 0.45 * Math.abs(Math.sin(tr.vao * 37 + tr.sob * 11));
    for (const sd of [-1, 1]) { const ex0 = fx + sd * 13 * u + look * 2 * u, ey0 = cy + 1 * u + (sd > 0 ? 1.2 * u * (zv % 2) : 0); p.ell(ex0, ey0 + 0.5 * u, 11 * u, 9 * u, "rgba(40,24,30,0.6)", 0); p.ell(ex0, ey0, 7.6 * u * (sd > 0 ? 1.08 : 0.94), 6.2 * u, iris, 1.8 * u);
      p.dot(ex0 + look * 2.4 * u, ey0 + 0.6 * u, (zv >= 3 ? 2.4 : 1.2) * u, zv >= 3 ? "#ffe0a0" : "#5a1a14");
      p.stroke([[ex0 - 9 * u, ey0 - 8 * u], [ex0 + 8 * u, ey0 - 10 * u + sd * 3 * u]], 3 * u, INK);
      p.stroke([[ex0 + sd * 7 * u, ey0 + 4 * u], [ex0 + sd * 11 * u, ey0 + 9 * u], [ex0 + sd * 9 * u, ey0 + 14 * u]], 1 * u, "rgba(90,20,30,0.55)");
      p.stroke([[fx + sd * 21 * u, cy + 10 * u], [fx + sd * 17 * u, cy + 26 * u]], 2.2 * u, "rgba(40,30,30,0.5)"); }
    p.stroke([[fx + 1 * u, cy + 4 * u], [fx + 3 * u, cy + 13 * u], [fx - 2 * u, cy + 14 * u]], 1.8 * u, "rgba(40,26,30,0.7)");
    const mh = 5 * u * abre; p.ell(fx, cy + 25 * u, 8 * u, mh, "#1a0608", 2 * u); for (let k = -3; k <= 3; k++) { p.stroke([[fx + k * 2.1 * u, cy + 25 * u - mh + 0.5 * u], [fx + k * 2.1 * u, cy + 25 * u - mh + 3 * u]], 1.1 * u, "#d8ccb0"); p.stroke([[fx + k * 2.1 * u, cy + 25 * u + mh - 0.5 * u], [fx + k * 2.1 * u, cy + 25 * u + mh - 2.6 * u]], 1.1 * u, "#c8bc9c"); }
    p.stroke([[fx + 6 * u, cy + 28 * u], [fx + 7 * u, cy + 34 * u], [fx + 6.4 * u, cy + 38 * u]], 2 * u, "#6a0a0a");
    if (tr.cicatriz) p.stroke([[fx - 18 * u, cy - 12 * u], [fx - 6 * u, cy + 8 * u]], 2.4 * u, "#5a0e0e");
    return; }
  if (tr?.morto) { // cadáver: órbitas fundas e escuras, pálpebras fechadas, maçãs encovadas, lábios secos entreabertos
    for (const sd of [-1, 1]) { const ex0 = fx + sd * 13 * u, ey0 = cy + 1 * u; p.ell(ex0, ey0 + 1 * u, 10.5 * u, 8.5 * u, "rgba(46,30,44,0.55)", 0); p.ell(ex0, ey0 + 1.5 * u, 7.5 * u, 5.5 * u, "rgba(24,14,22,0.72)", 0);
      p.arc(ex0, ey0, 6.5 * u, 2.4 * u, 20, 160, 2.2 * u, INK); p.stroke([[fx + sd * 21 * u, cy + 11 * u], [fx + sd * 17 * u, cy + 27 * u]], 2.2 * u, "rgba(50,34,46,0.5)");
      p.stroke([[ex0 - 9 * u, ey0 - 9 * u], [ex0 + 8 * u, ey0 - 10 * u - sd * 1.5 * u]], 2.6 * u, "rgba(60,44,50,0.7)"); }
    p.stroke([[fx + 1 * u, cy + 4 * u], [fx + 3 * u, cy + 14 * u], [fx - 2 * u, cy + 15 * u]], 1.8 * u, "rgba(50,34,40,0.6)");
    p.ell(fx, cy + 25 * u, 6 * u, 2.4 * u, "#2a1618", 1.6 * u); for (let k = -2; k <= 2; k++) p.stroke([[fx + k * 2.2 * u, cy + 23.5 * u], [fx + k * 2.2 * u, cy + 26.5 * u]], 0.8 * u, "rgba(220,210,190,0.6)");
    return; }
  const ues = tr ? tr.olho : 1, gapK = tr ? tr.vao : 1;
  if (glasses) { const gx = (F.eye[0] === "shock" ? 12 : 13) * u; for (const sd of [-1, 1]) p.ell(fx + sd * gx, cy, 10.5 * u, 10.5 * u, null, 2.6 * u); p.stroke([[fx - gx + 10 * u, cy - 2 * u], [fx + gx - 10 * u, cy - 2 * u]], 2.4 * u); }
  const ex = (F.eye[0] === "shock" ? 12 : 13) * u * gapK, ey = cy + (tr ? tr.alt * u : 0);
  for (const side of [-1, 1]) {
    const x = fx + side * ex;
    const kind = eyeKind(F.eye[(facing ? side === facing : side > 0) ? 1 : 0], lid);
    if (tr?.tapaolho && side < 0) { p.ell(x, ey, 10 * u, 9 * u, INK, 0); p.stroke([[x - 16 * u, ey - 14 * u], [x + 30 * u, ey - 22 * u]], 2.2 * u); }
    else if (tr?.olhudo && kind !== "dash" && kind !== "squeeze" && kind !== "spiral") { // olho esbugalhado de desenho: globo branco grande, pupila pequena, pálpebra conforme a expressão
      const k2 = ues * (side > 0 ? 1.06 : 0.94), rx = 9.5 * u * k2, ry = 11.5 * u * k2, sh = kind === "shock" || kind === "shockHalf"; p.ell(x, ey - 2 * u, rx * (sh ? 1.12 : 1), ry * (sh ? 1.12 : 1), "#fbf8f2", 2.2 * u);
      p.dot(x + look * 4 * u * k2, ey - 1 * u + (sh ? 0 : 1.5 * u), (sh ? 2.2 : 3.4) * u * k2, INK); p.dot(x + look * 4 * u * k2 - 1.2 * u, ey - 2.6 * u, 1 * u * k2, "#ffffff");
      const lidK = kind === "slit" ? 0.62 : kind === "lid" || kind === "shockHalf" ? 0.38 : kind === "happy" ? 0.3 : kind === "small" ? 0.2 : 0; if (lidK > 0) { const yl = ey - 2 * u - ry + 2 * ry * lidK; p.poly([[x - rx - u, ey - 2 * u - ry - 2 * u], [x + rx + u, ey - 2 * u - ry - 2 * u], [x + rx + u, yl - side * 2 * u], [x - rx - u, yl + side * 2 * u]], skin, 0); p.stroke([[x - rx, yl + side * 2 * u], [x + rx, yl - side * 2 * u]], 2.2 * u); } }
    else { eye(p, kind, x, ey, u * ues, side, look, skin); if (tr?.pupila && (kind === "dot" || kind === "lid")) p.dot(x + look * 3 * u - 1.2 * u * ues, ey - 1.8 * u * ues, 1.1 * u * ues, "#f4efe6"); }
    const [dI, dO] = F.brow, by = ey - (brim ? 17 : 20) * u + (tr ? tr.sobY * u : 0), bl = 8.5 * u * (tr ? tr.sobL : 1), bi = tr ? tr.sobI : 0;
    if (kind === "shock" || kind === "shockHalf") p.arc(x, by - 6 * u, 9 * u, 3 * u, 200, 340, 4 * u);
    else taper(p, [x - side * bl, by + (dI + bi) * u], [x + side * bl, by + (dO - bi) * u], 5 * u * (tr ? tr.sob : 1), 2.5 * u * (tr ? tr.sob : 1));
    if (tr?.unida && side > 0) p.stroke([[fx - 4 * u, by + (dI + bi) * u], [fx + 4 * u, by + (dI + bi) * u]], 3 * u * tr.sob);
  }
  if (tr) { const nx = fx + 2 * u * facing, ny = cy + 8 * u; // nariz
    if (tr.nariz === 1) p.stroke([[nx, ny - 4 * u], [nx + 3 * u * (facing || 1), ny + 3 * u], [nx - u, ny + 4 * u]], 2.2 * u);
    else if (tr.nariz === 2) p.arc(nx, ny + u, 5 * u, 3.5 * u, 10, 170, 2.2 * u);
    else if (tr.nariz === 3) { p.ell(nx, ny + 1.5 * u, 6.5 * u, 5 * u, mix(skin, "#c87060", 0.35), 2 * u); }
    else if (tr.nariz === 4) p.stroke([[nx - 2 * u, ny - 8 * u], [nx + 4 * u * (facing || 1), ny + 3 * u], [nx - 2 * u, ny + 4 * u]], 2.4 * u);
    if (tr.cicatriz === 1) p.stroke([[fx - 22 * u, ey - 16 * u], [fx - 8 * u, ey + 12 * u]], 2 * u, "#a8504a");
    else if (tr.cicatriz === 2) { p.stroke([[fx + 12 * u, cy + 10 * u], [fx + 26 * u, cy + 18 * u]], 2 * u, "#a8504a"); for (let k = 0; k < 3; k++) p.stroke([[fx + (15 + k * 4) * u, cy + (10 + k * 2) * u], [fx + (13 + k * 4) * u, cy + (15 + k * 2) * u]], 1.2 * u, "#a8504a"); }
  }
  const mx = cx + 8 * u * facing, my = cy + 20 * u + (tr ? tr.bocaY * u : 0);
  mouth(p, F.mouth, mx, my, u * (tr ? tr.boca : 1));
  if (moustache && brush) p.poly([[mx - 6.5 * u, cy + 10.5 * u], [mx + 6.5 * u, cy + 10.5 * u], [mx + 5.5 * u, cy + 16.5 * u], [mx - 5.5 * u, cy + 16.5 * u]], moustache, 1.2 * u);
  else if (moustache) for (const s of [-1, 1])
    taper(p, [mx + s * 1.5 * u, cy + 12.5 * u], [mx + s * (stout ? 19 : 15) * u, cy + (stout ? 10.5 : 15) * u], stout ? 5.5 * u : 4.5 * u, 1.6 * u, moustache);
  if (expr === "nervous") p.ell(cx + 40 * u * (facing || 1), cy - 22 * u, 3 * u, 5 * u, "#9fd4ff", 2 * u);
};

/** profile face (facing screen-right): one eye, brow, nose tick, mouth near the front edge; no skin bump nose, no ear */
const faceSide = (p: Pen, hx: number, hy: number, W: number, expr: Expr, lid: number, brim: boolean, skin: string, moustache?: string, stout = false, glasses = false, brush = false) => {
  const u = W / 100, F = FACE[expr], ex = hx + 27 * u, ey = hy;
  if (glasses) { p.ell(ex, ey, 10.5 * u, 10.5 * u, null, 2.6 * u); p.stroke([[ex - 10 * u, ey - 2 * u], [ex - 30 * u, ey - 4 * u]], 2.4 * u); }
  const kind = eyeKind(F.eye[1], lid);
  eye(p, kind, ex, ey, u, 1, 0.6, skin);
  const by = ey - (brim ? 17 : 20) * u, [dI, dO] = F.brow;
  if (kind === "shock" || kind === "shockHalf") p.arc(ex, by - 6 * u, 9 * u, 3 * u, 200, 340, 4 * u);
  else taper(p, [ex + 8 * u, by + dI * u], [ex - 7 * u, by - u + dO * u], 5 * u, 2.5 * u);
  p.stroke([[hx + 44 * u, hy + 4 * u], [hx + 47.5 * u, hy + 9 * u], [hx + 43 * u, hy + 10 * u]], 3 * u);
  mouth(p, F.mouth, hx + 33 * u, hy + 21 * u, u, 0.62);
  if (moustache && brush) p.poly([[hx + 31 * u, hy + 10.5 * u], [hx + 42 * u, hy + 10.5 * u], [hx + 42 * u, hy + 16 * u], [hx + 31 * u, hy + 16 * u]], moustache, 1.2 * u);
  else if (moustache) taper(p, [hx + 41 * u, hy + 13.5 * u], [hx + 25 * u, hy + (stout ? 11.5 : 16) * u], stout ? 5.5 * u : 4.5 * u, 1.6 * u, moustache);
  if (expr === "nervous") p.ell(hx - 30 * u, hy - 24 * u, 3 * u, 5 * u, "#9fd4ff", 2 * u);
};

// ---------------- hats ----------------
const BONNET = "#e9cf8f", BONNET_BRIM = "#d6b46a";
/** parts of a hat that sit behind the head (bonnet) */
const hatBehind = (p: Pen, o: Outfit, H: Blob, cx: number, hc: number, light: number, thick: number, ow: number, side: boolean) => {
  if (o.mane) { const u = (2 * H.a) / 100;
    p.poly([[cx - H.a * 1.08, hc - 0.3 * H.b], [cx - H.a * 1.22, hc + 1.3 * H.b], [cx - H.a * 0.8, hc + 2.0 * H.b], [cx - H.a * 0.3, hc + 1.7 * H.b], [cx, hc + 1.55 * H.b],
      [cx + H.a * 0.3, hc + 1.7 * H.b], [cx + H.a * 0.8, hc + 2.0 * H.b], [cx + H.a * 1.22, hc + 1.3 * H.b], [cx + H.a * 1.08, hc - 0.3 * H.b], [cx, hc - H.b - 4 * u]], o.mane, ow * 0.8);
    for (const k of [-0.6, 0, 0.6]) p.stroke([[cx + k * H.a, hc + 0.4 * H.b], [cx + k * 1.15 * H.a, hc + 1.7 * H.b]], 1.2 * u, shade(o.mane, 0.7)); }
  if (o.hat === "longhair" || o.hat === "headband") {
    const u = (2 * H.a) / 100, top = hc - H.b, hair = o.hair ?? "#1a1412";
    const pts: P2[] = [[cx - H.a * 1.05, hc - 0.2 * H.b], [cx - H.a * 1.12, hc + 1.15 * H.b], [cx - H.a * 0.7, hc + 1.75 * H.b], [cx, hc + 1.6 * H.b],
      [cx + H.a * 0.7, hc + 1.75 * H.b], [cx + H.a * 1.12, hc + 1.15 * H.b], [cx + H.a * 1.05, hc - 0.2 * H.b], [cx, top - 4 * u]];
    p.poly(pts, hair, ow * 0.8);
    if (o.hat === "headband" && !side) {
      // feather standing up behind the head: quill + vane, red tip
      const fx = cx + 0.35 * H.a, fy = top + 6 * u;
      p.poly([[fx, fy], [fx + 10 * u, fy - 40 * u], [fx + 22 * u, fy - 70 * u], [fx + 16 * u, fy - 38 * u]], "#f4efe6", 2 * u);
      p.poly([[fx + 10 * u, fy - 40 * u], [fx + 22 * u, fy - 70 * u], [fx + 15 * u, fy - 52 * u]], "#c0342c", 1.5 * u);
      p.stroke([[fx + 2 * u, fy], [fx + 19 * u, fy - 64 * u]], 1.2 * u, "#8a7a62");
    }
    return;
  }
  if (["hood", "coif", "coifnasal", "maskcrown", "coifcrown", "veil", "kufiya"].includes(o.hat ?? "")) {
    const u = (2 * H.a) / 100, col = o.cap ?? (o.hat!.startsWith("coif") ? "#8a9098" : o.hat === "maskcrown" ? "#ece4d0" : o.hat === "veil" ? "#f2ece0" : "#4f6b3a");
    const bb = blobPts(cx - (side ? 10 * u : 0), hc - 0.06 * H.b, { ...H, a: H.a * 1.24, b: H.b * 1.2, asym: 0, egg: 0.05, seed: H.seed + 5 });
    p.shadedFill(bb, col, mul(col, SH_CLOTH), light, H.a * 1.24); p.inkRing(bb, ow * 0.85, thick);
    const s0 = side ? -1 : 1; p.poly([[cx - s0 * 0.6 * H.a, hc - 0.9 * H.b], [cx - s0 * 1.5 * H.a, hc - 0.2 * H.b], [cx - s0 * 1.15 * H.a, hc - 0.55 * H.b]], col, ow * 0.7);
    // capa nos ombros (gola do capuz)
    p.poly([[cx - 1.5 * H.a, hc + 1.45 * H.b], [cx + 1.5 * H.a, hc + 1.45 * H.b], [cx + 1.1 * H.a, hc + 0.85 * H.b], [cx - 1.1 * H.a, hc + 0.85 * H.b]], col, ow * 0.8);
    return;
  }
  if (o.hat !== "bonnet") return;
  const bb = blobPts(cx - (side ? 12 : 0) * (H.a / 50), hc - 0.07 * 2 * H.b, { ...H, a: H.a * 1.17, b: H.b * 1.13, asym: 0, egg: 0.04, seed: H.seed + 3 });
  p.shadedFill(bb, BONNET, mul(BONNET, SH_CLOTH), light, H.a * 1.17);
  p.inkRing(bb, ow * 0.85, thick);
};

const hatOn = (p: Pen, o: Outfit, hp: P2[], H: Blob, cx: number, hc: number, light: number, seed: number, facing: number, side: boolean) => {
  if (o.hat && NEWHATS.includes(o.hat)) { newHat(p, o, hp, H, cx, hc, light, seed, facing, side); return; }
  if (o.hat === "longhair" || o.hat === "headband") {
    hatOn(p, { ...o, hat: "hair", hair: o.hair ?? "#1a1412" }, hp, H, cx, hc, light, seed, facing, side);
    if (o.hat === "headband") {
      const u0 = (2 * H.a) / 100, y = hc - 0.42 * H.b;
      p.band(rotPts([[cx - H.a * 0.98, y], [cx + H.a * 0.98, y]], H.rot, cx, hc), o.band ?? "#c0342c", 9 * u0, 1.8 * u0);
      p.stroke(rotPts([[cx - H.a * 0.8, y + 1.5 * u0], [cx + H.a * 0.8, y + 1.5 * u0]], H.rot, cx, hc), 1.6 * u0, "#f4e04a");
    }
    return;
  }
  if (o.hat === "tricorn") {
    const u0 = (2 * H.a) / 100, top = hc - H.b, R = (pts: P2[]) => rotPts(pts, H.rot, cx, hc);
    const brim: P2[] = [[cx - 62 * u0, top + 22 * u0], [cx - 50 * u0, top - 10 * u0], [cx - 18 * u0, top - 24 * u0], [cx, top - 30 * u0], [cx + 18 * u0, top - 24 * u0],
      [cx + 50 * u0, top - 10 * u0], [cx + 62 * u0, top + 22 * u0], [cx + 30 * u0, top + 14 * u0], [cx, top + 26 * u0], [cx - 30 * u0, top + 14 * u0]];
    p.shadedFill(R(brim), "#22222a", "#111116", light, H.a, 0.3);
    p.poly(R(brim), null, 4 * u0);
    p.stroke(R([[cx - 60 * u0, top + 20 * u0], [cx - 30 * u0, top + 12 * u0], [cx, top + 24 * u0], [cx + 30 * u0, top + 12 * u0], [cx + 60 * u0, top + 20 * u0]]), 3 * u0, "#d9a441");
    const [kx, ky] = R([[cx - 34 * u0, top + 4 * u0]])[0]; p.ell(kx, ky, 6 * u0, 6 * u0, "#e9e2d0", 1.5 * u0);
    return;
  }
  if (o.hat === "samurai") {
    hatOn(p, { ...o, hat: "hair" }, hp, H, cx, hc, light, seed, facing, side);
    const u0 = (2 * H.a) / 100, top = hc - H.b;
    const [kx, ky] = rotPts([[cx, top - 4 * u0]], H.rot, cx, hc)[0];
    p.ell(kx, ky, 9 * u0, 6 * u0, o.hair!, 2 * u0);
    p.band(rotPts([[cx, top - 8 * u0], [cx + (side ? -18 : 4) * u0, top - 22 * u0]], H.rot, cx, hc), o.hair!, 7 * u0, 2 * u0, "round");
    return;
  }
  const W = 2 * H.a, HH = 2 * H.b, u = W / 100, crown = hc - H.b, ow = 0.85 * 5 * u;
  const a = H.rot + rad(4 * (rnd(seed, 20) - 0.5)); // tilt with the head, +-2 deg extra
  const R = (pts: P2[]) => rotPts(pts, a, cx, hc);
  const sag = (yb: number, wb: number): P2[] => {
    const base: P2[] = [];
    for (let i = 0; i <= 12; i++) { const t = i / 12; base.push([cx + wb * (2 * t - 1), yb + 3 * u * (1 - (2 * t - 1) ** 2)]); }
    return base;
  };
  if (o.hat === "shako" || o.hat === "shako_tall") {
    const tall = o.hat === "shako_tall", yb = crown + 0.25 * HH, ht = (tall ? 0.66 : 0.56) * HH, wb = 46 * u, wt = 52 * u;
    const body = R([...sag(yb, wb).reverse(), [cx - wt, yb - ht], [cx + wt, yb - ht]]);
    p.shadedFill(body, "#3a3d47", "#24262d", light, wt, 0.4);
    if (tall) p.clip(body, () => p.band(R([[cx - wt - 5 * u, yb - ht + 0.07 * HH], [cx + wt + 5 * u, yb - ht + 0.07 * HH]]), "#e8c45a", 0.06 * HH, 1.5 * u));
    p.poly(body, null, ow);
    const deg = (a * 180) / Math.PI;
    if (side) {
      p.poly(R([[cx + 36 * u, yb - 1 * u], [cx + 60 * u, yb + 8 * u], [cx + 34 * u, yb + 6 * u]]), "#16171b", 2.5 * u);
      const [tx, ty] = R([[cx + 24 * u, yb - ht - 6 * u]])[0];
      p.ell(tx, ty, 7 * u, 7 * u, "#2b7a4b", 2.5 * u);
    } else {
      const [px, py] = R([[cx + 3 * u * facing, yb + 3 * u]])[0];
      p.ell(px, py, 34 * u, 0.045 * HH, "#16171b", 2.5 * u, 0, 180, deg); // peak
      const [bx, by] = R([[cx, yb - 0.45 * ht]])[0];
      p.ell(bx, by, 7 * u, 6 * u, tall ? "#e8c45a" : "#c9ccd2", 2 * u, 0, 360, deg); // badge plate
      p.arc(bx, by, 3.5 * u, 2.8 * u, 200, 500, 1.6 * u);
      const [tx, ty] = R([[cx, yb - ht - 6 * u]])[0];
      p.ell(tx, ty, 7 * u, 7 * u, "#2b7a4b", 2.5 * u); // green tuft
    }
  } else if (o.hat === "cap" || o.hat === "hair" || o.hat === "lenco") {
    const cut = crown + (o.hat === "hair" ? 0.42 : 0.3) * HH;
    const keep = (x: number, y: number) => y < cut || (side && o.hat === "hair" && x < cx - 6 * u && y < hc + 0.42 * H.b);
    // start the arc at the first kept point after a dropped one, so the kept run is contiguous and the cut closes it
    const n = hp.length, startIdx = Math.max(0, hp.findIndex(([x, y], i) => keep(x, y) && !keep(hp[(i + n - 1) % n][0], hp[(i + n - 1) % n][1])));
    const arc = [...hp.slice(startIdx), ...hp.slice(0, startIdx)].filter(([x, y]) => keep(x, y))
      .map(([x, y]) => [cx + (x - cx) * 1.03, hc + (y - hc) * 1.03] as P2);
    if (arc.length < 3) return;
    if (o.hat === "hair") { // scalloped lower edge
      const [x0, y0] = arc[arc.length - 1], [x1, y1] = arc[0];
      for (let i = 1; i < 6; i++) arc.push([x0 + ((x1 - x0) * i) / 6, y0 + ((y1 - y0) * i) / 6 + (i % 2 ? 4 * u : 0)]);
    }
    const col = o.hat === "hair" ? o.hair! : o.cap!;
    p.shadedFill(arc, col, mul(col, SH_FELT), light, H.a, 0.35);
    p.poly(arc, null, ow);
    if (o.hat === "hair") {
      const s = side ? -1 : facing || 1;
      p.stroke([[cx + s * 10 * u, cut - 30 * u], [cx + s * 2 * u, cut - 12 * u]], 1.2 * u);
    }
    if (o.hat === "lenco") { const s = side ? -1 : 1, [kx, ky] = R([[cx - s * 46 * u, cut - 4 * u]])[0]; p.ell(kx, ky, 9 * u, 7 * u, o.cap!, 2 * u); p.poly([[kx, ky], [kx - s * 14 * u, ky + 18 * u], [kx - s * 2 * u, ky + 20 * u]], o.cap!, 2 * u); }
    if (o.hat === "cap") {
      const deg = (a * 180) / Math.PI;
      if (side) p.poly(R([[cx + 40 * u, cut - 2 * u], [cx + 74 * u, cut + 4 * u], [cx + 40 * u, cut + 6 * u]]), shade(col, 0.8), ow);
      else {
        const s = facing || (rnd(seed, 21) < 0.5 ? -1 : 1), [px, py] = R([[cx + s * 4 * u, cut + 1.5 * u]])[0];
        p.ell(px, py, 32 * u, 0.06 * HH, shade(col, 0.8), ow, 0, 180, deg);
      }
    }
  } else if (o.hat === "cangaco") {
    const col = "#7a4a2a", yb = crown + 0.3 * HH, wb = (side ? 58 : 66) * u, ht = 0.62 * HH, cxx = cx + (side ? 6 * u : 0);
    const pts: P2[] = [];
    for (let i = 0; i <= 24; i++) { const t = Math.PI * (i / 24); pts.push([cxx - wb * Math.cos(t), yb - ht * Math.sin(t)]); }
    for (let i = 0; i <= 12; i++) { const t = i / 12; pts.push([cxx + wb * (1 - 2 * t), yb + 5 * u * Math.sin(Math.PI * t)]); }
    const body = R(pts);
    p.shadedFill(body, col, mul(col, SH_FELT), light, wb, 0.4);
    p.clip(body, () => p.band(R([[cxx - wb, yb - 4 * u], [cxx + wb, yb - 4 * u]]), "#5a3420", 8 * u, 1.2 * u));
    p.poly(body, null, ow);
    if (o.stars !== false) {
      const big = side ? [[0.25, 0.55, 12]] : [[0, 0.55, 14], [-0.5, 0.42, 9], [0.5, 0.42, 9]];
      for (const [fx2, fy, r] of big) {
        const [sx, sy] = R([[cxx + fx2 * wb, yb - fy * ht]])[0];
        p.ell(sx, sy, r * u, r * u, "#f3ead6", 2 * u);
        const st: P2[] = [];
        for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + (k * Math.PI) / 5, rr = (k % 2 ? 0.38 : 0.85) * r * u; st.push([sx + rr * Math.cos(a), sy + rr * Math.sin(a)]); }
        p.poly(st, "#8a5a34", 1.2 * u);
      }
    }
  } else if (o.hat === "tophat") {
    const yb = crown + 0.22 * HH, ht = 0.8 * HH, wb = 0.31 * W, wt = 0.33 * W, col = "#2e2a36";
    const body = R([...sag(yb, wb).reverse(), [cx - wt, yb - ht], [cx + wt, yb - ht]]);
    p.shadedFill(body, col, mul(col, SH_FELT), light, wt, 0.4);
    p.clip(body, () => p.band(R([[cx - wt - 4 * u, yb - 0.13 * HH], [cx + wt + 4 * u, yb - 0.13 * HH]]), shade(o.jacket, 0.9), 0.14 * HH, 0.8 * u));
    p.poly(body, null, ow);
    const [bx, by] = R([[cx, yb + 1 * u]])[0];
    p.ell(bx, by, 0.45 * W, 0.05 * HH, "#1d1b22", ow, 0, 360, (a * 180) / Math.PI);
  } else if (o.hat === "bonnet") {
    const [bx, by] = R([[cx + (side ? 6 * u : 0), crown + 0.16 * HH]])[0];
    p.arc(bx, by, 0.5 * W, 0.2 * HH, 200, 340, 7 * u, BONNET_BRIM);
    p.arc(bx, by, 0.5 * W + 3.5 * u, 0.2 * HH + 3.5 * u, 200, 340, 1.2 * u);
    const cy = hc + H.b * 0.98;
    p.stroke([[cx - 14 * u, cy - 4 * u], [cx, cy + 2 * u], [cx + 14 * u, cy - 4 * u]], 2 * u, BONNET_BRIM);
  }
};

const NEWHATS = ["turban", "turbanhelm", "tonsure", "coif", "coifnasal", "maskcrown", "coifcrown", "veil", "kufiya", "stahlhelm", "m1", "pilotka", "fedora", "homburg", "sidepart", "crown", "hood", "nasal", "gjermundbu", "spangen", "fillet", "mitre"];
const newHat = (p: Pen, o: Outfit, hp: P2[], H: Blob, cx: number, hc: number, light: number, seed: number, facing: number, side: boolean) => {
  const u = (2 * H.a) / 100, a = H.a, b = H.b, top = hc - b, ow = 4.2 * u, R = (pts: P2[]) => rotPts(pts, H.rot, cx, hc);
  const fill = (pts: P2[], col: string) => { const r = R(pts); p.shadedFill(r, col, shade(col, 0.7), light, a, 0.35); p.poly(r, null, ow); return r; };
  const dome = (cy: number, rx: number, ry: number, x0 = cx): P2[] => { const q: P2[] = []; for (let i = 0; i <= 20; i++) { const t = Math.PI + (Math.PI * i) / 20; q.push([x0 + rx * Math.cos(t), cy + ry * Math.sin(t)]); } return q; };
  const hair = () => hatOn(p, { ...o, hat: "hair", hair: o.hair ?? "#2a1d16" }, hp, H, cx, hc, light, seed, facing, side);
  if (o.hat === "crown") {
    hair(); const g0 = "#f0b832", y0 = top + 0.34 * b, y1 = top - 0.2 * b, x0 = cx - 0.78 * a, x1 = cx + 0.78 * a, n = 5, pts: P2[] = [[x0, y0 + 0.1 * b]];
    for (let i = 0; i <= n; i++) { const x = x0 + ((x1 - x0) * i) / n; pts.push([x, i % 2 ? y0 - 0.12 * b : y1]); if (i < n) pts.push([x + (x1 - x0) / (2 * n), y0 - 0.05 * b]); }
    pts.push([x1, y0 + 0.1 * b]); fill(pts, g0);
    p.stroke(R([[x0, y0 - 0.02 * b], [x1, y0 - 0.02 * b]]), 1.4 * u, "#a8780a");
    [["#c0283a", -0.45], ["#2a6fd0", 0], ["#2a9a4a", 0.45]].forEach(([c0, k]) => { const [jx, jy] = R([[cx + (k as number) * a, y0 + 0.03 * b]])[0]; p.ell(jx, jy, 5 * u, 5 * u, c0 as string, 1.6 * u); });
    for (let i = 0; i <= n; i += 2) { const [jx, jy] = R([[x0 + ((x1 - x0) * i) / n, y1]])[0]; p.ell(jx, jy, 4 * u, 4 * u, g0, 1.4 * u); }
  } else if (["hood", "coif", "coifnasal", "maskcrown", "coifcrown", "veil", "kufiya"].includes(o.hat ?? "")) {
    // a frente do capuz: moldura em volta do rosto (testa e laterais)
    const col = o.cap ?? (o.hat!.startsWith("coif") ? "#8a9098" : o.hat === "maskcrown" ? "#ece4d0" : o.hat === "veil" ? "#f2ece0" : "#4f6b3a"), out: P2[] = [], inn: P2[] = [], x0 = cx + (side ? -0.1 * a : 0);
    for (let i = 0; i <= 18; i++) { const t = Math.PI * (1.02 + (0.96 * i) / 18); out.push([x0 + 1.2 * a * Math.cos(t), hc - 0.04 * b + 1.16 * b * Math.sin(t) * 1.0 + (Math.abs(Math.cos(t)) > 0.9 ? 0.25 * b : 0)]); }
    for (let i = 18; i >= 0; i--) { const t = Math.PI * (1.08 + (0.84 * i) / 18); inn.push([x0 + (side ? 0.1 * a : 0) + 0.86 * a * Math.cos(t), hc + 0.12 * b + 0.92 * b * Math.sin(t)]); }
    fill([...out, [x0 + 1.18 * a, hc + 0.5 * b], [x0 + 0.84 * a, hc + 0.45 * b], ...inn, [x0 - 0.84 * a, hc + 0.45 * b], [x0 - 1.18 * a, hc + 0.5 * b]], col);
    const fr = R(out);
    if (o.hat!.startsWith("coif")) p.clip(fr, () => { for (let yy = -1.3; yy < 0.6; yy += 0.09) for (let xx = -1.3; xx < 1.3; xx += 0.1) p.arc(...R([[x0 + xx * a + (Math.round(yy / 0.09) % 2) * 0.05 * a, hc + yy * b]])[0], 2.2 * u, 1.6 * u, 20, 160, 0.9 * u, shade(col, 0.6)); });
    if (o.hat === "kufiya") { p.stroke(R([[x0 - 1.0 * a, hc - 0.62 * b], [x0 + 1.0 * a, hc - 0.62 * b]]), 6 * u, "#1a1614"); p.stroke(R([[x0 - 1.0 * a, hc - 0.5 * b], [x0 + 1.0 * a, hc - 0.5 * b]]), 4 * u, "#1a1614"); }
    if (o.hat === "coifnasal") { const hc2 = o.band ?? "#9aa2ac"; fill([...dome(hc - 0.42 * b, 1.08 * a, 0.86 * b, x0 + 0.1 * a * (side ? 1 : 0)), [x0 + 1.08 * a, hc - 0.36 * b], [x0 - 1.08 * a, hc - 0.36 * b]], hc2);
      if (!side) fill([[cx - 0.07 * a, hc - 0.38 * b], [cx + 0.07 * a, hc - 0.38 * b], [cx + 0.06 * a, hc + 0.16 * b], [cx - 0.06 * a, hc + 0.16 * b]], hc2); }
    if (o.hat === "maskcrown" || o.hat === "coifcrown") { const g0 = "#f0b832", y0 = top + 0.12 * b, y1 = top - 0.36 * b, xa = x0 - 0.86 * a, xb = x0 + 0.86 * a, n = 5, pts: P2[] = [[xa, y0 + 0.12 * b]];
      for (let k = 0; k <= n; k++) { const x = xa + ((xb - xa) * k) / n; pts.push([x, k % 2 ? y0 - 0.1 * b : y1]); if (k < n) pts.push([x + (xb - xa) / (2 * n), y0 - 0.04 * b]); }
      pts.push([xb, y0 + 0.12 * b]); fill(pts, g0); for (const [c0, k] of [["#c0283a", -0.45], ["#2a6fd0", 0], ["#c0283a", 0.45]] as [string, number][]) { const [jx, jy] = R([[x0 + k * a, y0 + 0.04 * b]])[0]; p.ell(jx, jy, 4.5 * u, 4.5 * u, c0, 1.4 * u); }
      for (let k = 0; k <= n; k += 2) { const [jx, jy] = R([[xa + ((xb - xa) * k) / n, y1]])[0]; p.ell(jx, jy, 3.6 * u, 3.6 * u, g0, 1.2 * u); } }
  } else if (o.hat === "nasal") {
    const col = o.cap ?? "#9aa2ac";
    fill([...dome(hc - 0.28 * b, 1.06 * a, 0.9 * b, cx + (side ? -0.04 * a : 0)), [cx + 1.06 * a, hc - 0.2 * b], [cx - 1.06 * a, hc - 0.2 * b]], col);
    fill([[cx - 1.08 * a, hc - 0.32 * b], [cx + 1.08 * a, hc - 0.32 * b], [cx + 1.06 * a, hc - 0.18 * b], [cx - 1.06 * a, hc - 0.18 * b]], shade(col, 0.8));
    if (!side) fill([[cx - 0.07 * a, hc - 0.22 * b], [cx + 0.07 * a, hc - 0.22 * b], [cx + 0.06 * a, hc + 0.18 * b], [cx - 0.06 * a, hc + 0.18 * b]], col);
    else fill([[cx + 0.88 * a, hc - 0.22 * b], [cx + 1.0 * a, hc - 0.22 * b], [cx + 1.04 * a, hc + 0.16 * b], [cx + 0.94 * a, hc + 0.16 * b]], col);
  } else if (o.hat === "gjermundbu" || o.hat === "spangen") {
    const col = o.cap ?? "#8a929c", x0 = cx + (side ? -0.04 * a : 0);
    fill([...dome(hc - 0.26 * b, 1.07 * a, 0.95 * b, x0), [x0 + 1.07 * a, hc - 0.2 * b], [x0 - 1.07 * a, hc - 0.2 * b]], col);
    // bandas de ferro (cruz + aro) e pino no topo
    p.stroke(R([[x0 - 1.06 * a, hc - 0.3 * b], [x0 + 1.06 * a, hc - 0.3 * b]]), 3.2 * u, shade(col, 0.62));
    p.stroke(R([[x0, hc - 1.2 * b], [x0, hc - 0.3 * b]]), 3 * u, shade(col, 0.62));
    for (const k of [-0.5, 0.5]) p.dot(...R([[x0 + k * a, hc - 0.3 * b]])[0], 2 * u, "#d8c070");
    p.ell(...R([[x0, hc - 1.22 * b]])[0], 3.5 * u, 3 * u, shade(col, 0.6), 1.2 * u);
    if (o.hat === "gjermundbu" && !side) { const ey = hc - 0.02 * b; // guarda dos olhos (óculos de ferro)
      for (const s0 of [-1, 1]) p.arc(cx + s0 * 0.34 * a + 7 * u * facing, ey, 0.3 * a, 0.24 * b, 180, 360, 3.4 * u, shade(col, 0.7));
      p.stroke(R([[cx + 7 * u * facing, hc - 0.3 * b], [cx + 7 * u * facing, hc + 0.14 * b]]), 4.2 * u, shade(col, 0.7)); }
    else if (o.hat === "spangen" && !side) p.stroke(R([[cx + 5 * u * facing, hc - 0.3 * b], [cx + 5 * u * facing, hc + 0.2 * b]]), 4.5 * u, shade(col, 0.75));
  } else if (o.hat === "fillet") { // cabelo com tiara/aro de ouro (rei anglo-saxão)
    hair(); const y = hc - 0.5 * b; p.band(R([[cx - 0.98 * a, y], [cx + 0.98 * a, y]]), "#e8b632", 0.16 * b, 1.6 * u);
    for (const k of [-0.5, 0, 0.5]) p.ell(...R([[cx + k * a, y]])[0], 3.5 * u, 3.5 * u, ["#c0283a", "#2a6fd0", "#c0283a"][k === 0 ? 1 : 0], 1 * u);
  } else if (o.hat === "mitre") {
    const col = o.cap ?? "#f2ede0";
    fill([[cx - 0.8 * a, top + 0.4 * b], [cx - 0.7 * a, top - 0.5 * b], [cx, top - 1.1 * b], [cx + 0.7 * a, top - 0.5 * b], [cx + 0.8 * a, top + 0.4 * b]], col);
    p.stroke(R([[cx, top - 1.05 * b], [cx, top + 0.38 * b]]), 4 * u, "#c9a24a"); p.stroke(R([[cx - 0.78 * a, top + 0.3 * b], [cx + 0.78 * a, top + 0.3 * b]]), 4 * u, "#c9a24a");
  } else if (o.hat === "turban" || o.hat === "turbanhelm") {
    const col = o.cap ?? "#f2ece0", x0 = cx + (side ? -0.05 * a : 0), dobra = shade(col, 0.78);
    if (o.hat === "turbanhelm") { const st = o.band ?? "#9aa2ac"; fill([[x0 - 0.86 * a, hc - 0.5 * b], [x0 - 0.62 * a, top - 0.25 * b], [x0, top - 1.0 * b], [x0 + 0.62 * a, top - 0.25 * b], [x0 + 0.86 * a, hc - 0.5 * b]], st);
      p.stroke(R([[x0, top - 1.0 * b], [x0, top - 1.28 * b]]), 3 * u, shade(st, 0.55)); p.ell(...R([[x0, top - 1.3 * b]])[0], 3 * u, 3 * u, shade(st, 0.7), 1 * u);
      const anel = fill([[x0 - 1.12 * a, hc - 0.66 * b], [x0 - 0.9 * a, hc - 0.98 * b], [x0 + 0.9 * a, hc - 0.98 * b], [x0 + 1.12 * a, hc - 0.66 * b], [x0 + 1.08 * a, hc - 0.3 * b], [x0 - 1.08 * a, hc - 0.3 * b]], col);
      p.clip(anel, () => { for (let k = -6; k <= 6; k++) p.stroke(R([[x0 + k * 0.2 * a - 0.2 * a, hc - 1.0 * b], [x0 + k * 0.2 * a + 0.2 * a, hc - 0.28 * b]]), 2 * u, dobra); }); }
    else { if (o.kulah) fill([...dome(top + 0.05 * b, 0.5 * a, 0.62 * b, x0), [x0 + 0.5 * a, top + 0.2 * b], [x0 - 0.5 * a, top + 0.2 * b]], o.kulah);
      const tb = fill([...dome(hc - 0.36 * b, 1.2 * a, o.kulah ? 0.62 * b : 0.9 * b, x0), [x0 + 1.18 * a, hc - 0.22 * b], [x0 + 0.95 * a, hc - 0.16 * b], [x0, hc - 0.3 * b], [x0 - 0.95 * a, hc - 0.16 * b], [x0 - 1.18 * a, hc - 0.22 * b]], col);
      p.clip(tb, () => { for (let k = -7; k <= 7; k++) { p.stroke(R([[x0 + k * 0.22 * a - 0.5 * a, top - 0.6 * b], [x0 + k * 0.22 * a + 0.5 * a, hc - 0.1 * b]]), 2.2 * u, dobra); } p.stroke(R([[x0 - 1.2 * a, hc - 0.5 * b], [x0 + 1.2 * a, hc - 0.62 * b]]), 2.4 * u, dobra); });
      if (o.faixa) p.stroke(R([[x0 - 1.15 * a, hc - 0.32 * b], [x0 + 1.15 * a, hc - 0.32 * b]]), 4 * u, o.faixa);
      p.ell(...R([[x0 + 0.25 * a, hc - 0.55 * b]])[0], 5 * u, 5 * u, "#c9a24a", 1.4 * u); p.dot(...R([[x0 + 0.25 * a, hc - 0.55 * b]])[0], 2.2 * u, "#2a8a5a"); }
  } else if (o.hat === "tonsure") {
    hair(); p.ell(...R([[cx, top + 0.16 * b]])[0], 0.5 * a, 0.24 * b, o.skin ?? "#f2d2b0", 2 * u);
  } else if (o.hat === "sidepart") {
    hair();
    if (side) fill([[cx + 0.1 * a, top + 0.04 * b], [cx + 0.85 * a, hc - 0.72 * b], [cx + 0.86 * a, hc - 0.36 * b], [cx + 0.45 * a, hc - 0.52 * b]], o.hair ?? "#2a1d16");
    else fill([[cx - 0.92 * a, hc - 0.42 * b], [cx - 0.3 * a, hc - 0.98 * b], [cx + 0.6 * a, hc - 0.84 * b], [cx + 0.66 * a, hc - 0.3 * b], [cx + 0.12 * a, hc - 0.5 * b]], o.hair ?? "#2a1d16");
  } else if (o.hat === "stahlhelm") {
    const col = o.cap ?? "#5f6a5c";
    if (side) fill([...dome(hc - 0.36 * b, 1.1 * a, 0.92 * b, cx - 0.06 * a), [cx + 1.16 * a, hc - 0.26 * b], [cx + 0.55 * a, hc - 0.42 * b], [cx - 0.45 * a, hc - 0.3 * b], [cx - 0.98 * a, hc + 0.12 * b], [cx - 1.22 * a, hc + 0.24 * b]], col);
    else { fill([...dome(hc - 0.36 * b, 1.08 * a, 0.92 * b), [cx + 1.14 * a, hc + 0.14 * b], [cx + 0.86 * a, hc + 0.06 * b], [cx + 0.78 * a, hc - 0.42 * b], [cx - 0.78 * a, hc - 0.42 * b], [cx - 0.86 * a, hc + 0.06 * b], [cx - 1.14 * a, hc + 0.14 * b]], col);
      p.stroke(R([[cx - 0.78 * a, hc - 0.47 * b], [cx + 0.78 * a, hc - 0.47 * b]]), 1.6 * u, shade(col, 0.6)); }
  } else if (o.hat === "m1") {
    const col = o.cap ?? "#5c6136", d = R(dome(hc - 0.4 * b, 1.1 * a, 0.86 * b, cx + (side ? -0.05 * a : 0)));
    p.shadedFill(d, col, shade(col, 0.7), light, a, 0.35);
    p.clip(d, () => { for (let k = -8; k <= 8; k++) { p.stroke([[cx + k * 14 * u - 60 * u, top - 30 * u], [cx + k * 14 * u + 60 * u, hc]], 1.3 * u, shade(col, 0.55)); p.stroke([[cx + k * 14 * u + 60 * u, top - 30 * u], [cx + k * 14 * u - 60 * u, hc]], 1.3 * u, shade(col, 0.55)); } });
    p.poly(d, null, ow);
    fill([[cx - 1.28 * a, hc - 0.42 * b], [cx + 1.28 * a, hc - 0.42 * b], [cx + 1.22 * a, hc - 0.3 * b], [cx - 1.22 * a, hc - 0.3 * b]], shade(col, 0.85));
  } else if (o.hat === "pilotka") {
    hair(); const col = o.cap ?? "#7a7244";
    if (side) fill([[cx - 0.95 * a, top + 0.46 * b], [cx - 0.82 * a, top - 0.02 * b], [cx + 0.55 * a, top + 0.04 * b], [cx + 0.98 * a, top + 0.42 * b], [cx, top + 0.52 * b]], col);
    else { fill([[cx - 0.96 * a, top + 0.44 * b], [cx - 0.86 * a, top + 0.02 * b], [cx + 0.1 * a, top - 0.12 * b], [cx + 0.86 * a, top + 0.04 * b], [cx + 0.96 * a, top + 0.44 * b], [cx, top + 0.52 * b]], col);
      const [sx, sy] = R([[cx - 0.4 * a, top + 0.3 * b]])[0], st: P2[] = [];
      for (let k = 0; k < 10; k++) { const t = -Math.PI / 2 + (k * Math.PI) / 5, r = (k % 2 ? 0.4 : 1) * 9 * u; st.push([sx + r * Math.cos(t), sy + r * Math.sin(t)]); }
      p.poly(st, "#d0302a", 1.2 * u); }
  } else if (o.hat === "fedora" || o.hat === "homburg") {
    hair(); const col = o.cap ?? (o.hat === "fedora" ? "#4a3a2c" : "#1d1b20"), x0 = cx + (side ? 0.06 * a : 0), deg = (H.rot * 180) / Math.PI;
    const [bx, by] = R([[x0, top + 0.44 * b]])[0];
    p.ell(bx, by, (side ? 1.5 : 1.38) * a, 0.15 * b, shade(col, 0.85), ow, 0, 360, deg);
    const pinch = o.hat === "fedora" ? 0.3 : 0.5;
    const cr = fill([[x0 - 0.8 * a, top + 0.44 * b], [x0 - 0.8 * a, top - 0.22 * b], [x0 - 0.35 * a, top - 0.48 * b], [x0, top - pinch * b], [x0 + 0.35 * a, top - 0.48 * b], [x0 + 0.8 * a, top - 0.22 * b], [x0 + 0.8 * a, top + 0.44 * b]], col);
    p.clip(cr, () => p.band(R([[x0 - a, top + 0.3 * b], [x0 + a, top + 0.3 * b]]), o.hat === "fedora" ? "#2a2018" : "#3a3540", 0.16 * b, 0.8 * u));
    p.poly(cr, null, ow);
  }
};

// ---------------- bodies ----------------
export type Arms = [P2[], P2[]];
/** held prop; for the hammer the number is the strike 0 (raised) .. 1 (struck) */
export type Prop = null | "icecream" | "shako" | ["hammer", number] | ["katana", number] | ["pistol", number] | ["spear", number] | ["bow", number] | [string, number];
/** held props (arm "up" 0..1, -1 = hugged at the chest) */
const MED = ["coxa", "taca", "pao", "sal", "chifre", "saco", "mao", "tambor", "flauta", "frasco", "sapato", "vela"];
const HOLD: Record<string, number> = { suitcase: 0, portfolio: 0, torch: 1, flag: 1, brush: 0.45, book: -1, paper: -1, baby: -1, ballot: 0.3, fist: 1 };

const BUILD: Record<Build, { a: number; torso: number; legs: number; tw: number }> = {
  adult: { a: 118, torso: 1.1, legs: 1.4, tw: 0.8 },
  stout: { a: 118, torso: 1.15, legs: 1.32, tw: 0.92 },
  kid: { a: 112, torso: 0.85, legs: 1.0, tw: 0.72 },
};

export type FrontOpts = {
  phase?: number; expr?: Expr; mode?: "march" | "stroll" | "stand" | "sit" | "fall"; look?: number; blink?: boolean | number; lift?: number;
  prop?: Prop; tilt?: number; headTilt?: number; wave?: number;
  /** hip shift (u, + = canvas right), knee bend 0..1, feet apart 0..1, free (left) arm swing -1..1 */
  hip?: number; crouch?: number; stance?: number; armB?: number;
  /** canvas angle the key light comes FROM (painted crescent + thick outline side) */
  light?: number; facing?: -1 | 0 | 1; seed?: number;
  /** desenha só a cabeça (rosto, chapéu, barba), centrada em (300, 500) do cartão */
  soCabeca?: boolean;
};

const footStroke = (p: Pen, a: P2, b: P2, w: number, col: string) => {
  if (col !== INK) p.stroke([a, b], w + 3, INK);
  p.stroke([a, b], w, col);
};

export const bodyFront = (p: Pen, o: Outfit, opts: FrontOpts) => {
  const { phase = 0, expr = "neutral", mode = "march", look = 0, blink = false, lift = 60, prop = null, tilt = 0, headTilt = 0, wave,
    light = DEF_LIGHT, facing = 0, seed = 1, hip = 0, crouch = 0, stance = 0, armB } = opts;
  const Bd = BUILD[o.build ?? "adult"], skin = o.skin ?? SKIN, two = Math.PI * 2, lid = lidOf(blink);
  const gReal = p.g; if (opts.soCabeca) { if (!MUDO) MUDO = document.createElement("canvas").getContext("2d")!; p.g = MUDO; }
  const H = headBlob(seed, Bd.a, facing), W = 2 * H.a, HH = 2 * H.b, u = W / 100;
  const tall = (1 + Bd.torso + Bd.legs) * HH, sole = 975;
  // body bob 5 % (march) / 3 % (stroll) of the height, lowest at contact (phase 0 and 0.5)
  const bob = mode === "march" ? 0.025 * tall * Math.cos(2 * two * phase) : mode === "stroll" ? 0.015 * tall * Math.cos(2 * two * phase) : 0;
  const torsoBot = mode === "sit" ? sole - 0.2 * HH : sole - Bd.legs * HH + bob + (mode === "fall" ? 0 : crouch * 0.3 * HH);
  const chin = torsoBot - Bd.torso * HH, hc = chin - H.b, crown = hc - H.b, hipY = torsoBot - 0.12 * HH;
  const thick = thickAngle(light), ow = 5 * u;
  const legCol = mix(o.pants, INK, 0.55), armCol = mix(o.jacket, INK, 0.5), footCol = o.boots;
  const legW = 5.8 * u, footW = 7.5 * u;
  // ---- legs + feet (not rotated) ----
  p.rot = null;
  if (mode === "sit") {
    for (const side of [-1, 1]) {
      const h: P2 = [300 + side * 15 * u, hipY], k: P2 = [300 + side * 36 * u, hipY + 0.2 * HH], f: P2 = [300 + side * 44 * u, sole - 8 * u];
      p.stroke(curve(h, k, f), legW, legCol);
      footStroke(p, [f[0] - side * 2 * u, f[1]], [f[0] + side * 12 * u, f[1] - 5 * u], footW, footCol);
    }
  } else if (mode === "fall") {
    const legs: [P2, P2, P2][] = [
      [[300 - 15 * u, hipY], [300 - 46 * u, hipY + 0.5 * HH], [300 - 70 * u, hipY + 0.72 * HH]],
      [[300 + 15 * u, hipY], [300 + 50 * u, hipY + 0.45 * HH], [300 + 76 * u, hipY + 0.22 * HH]],
    ];
    legs.forEach(([h, k, f], i) => {
      p.stroke(curve(h, k, f), legW, legCol);
      footStroke(p, f, [f[0] + (i ? 14 : -14) * u, f[1] + (i ? -6 : 4) * u], footW, footCol);
    });
  } else if (o.dress) {
    for (const side of [-1, 1]) {
      const fx = 300 + side * 12 * u, fy = sole - 4 * u;
      p.stroke([[fx, sole - 0.4 * HH], [fx + side * u, fy]], legW, legCol);
      footStroke(p, [fx - side * 3 * u, fy], [fx + side * 12 * u, fy + u], footW, footCol);
    }
  } else {
    const L = mode === "march" ? lift * 1.25 : mode === "stroll" ? lift * 0.55 : 0;
    for (const [side, ph] of [[-1, 0], [1, 0.5]] as const) {
      const up = Math.max(0, Math.sin(two * (phase + ph))) * L;
      const hx = 300 + side * 15 * u + hip * u, fx = 300 + side * (22 + stance * 30) * u, fy = sole - 4 * u - up;
      const k: P2 = [(hx + fx) / 2 + side * (1.5 * u + up * 0.16 + crouch * 16 * u), (hipY + fy) / 2 - up * 0.08 - crouch * 0.05 * HH];
      p.stroke(curve([hx, hipY], k, [fx, fy]), legW, legCol);
      footStroke(p, [fx - side * 3 * u, fy], [fx + side * 13 * u, fy + 0.5 * u], footW, footCol);
    }
  }
  // ---- upper body: rotates about the hips (tilt + a small weight-shift sway on every step) ----
  const sway = mode === "march" ? 1.6 * Math.sin(two * phase) : mode === "stroll" ? 1.0 * Math.sin(two * phase) : 0;
  const A = tilt + sway;
  p.rot = A || hip ? [rad(A), 300, hipY, hip * u, 0] : null;
  const dress = !!o.dress && mode !== "sit" && mode !== "fall";
  const T: Blob = { a: ((Bd.tw / 2) * W) / 1.06, b: 0.5 * (torsoBot - (chin - 0.25 * HH)), nTop: 2.2, nBot: 2.6, egg: o.build === "stout" ? 0.17 : 0.12,
    asym: 0.04 * facing, rot: 0, noise: 0.006, seed: seed + 7 };
  const tcx = 300 + 3 * u * facing, tcy = torsoBot - T.b, tp = blobPts(tcx, tcy, T);
  const sh = (side: number): P2 => [tcx + side * 0.85 * T.a, chin + 0.12 * HH];
  const hang = (side: number, fwd: number): [P2, P2, P2] => {
    const S = sh(side), ex = tcx + side * (1.12 * T.a + 4 * u);
    const hx = ex + side * 3 * u - side * 6 * u * Math.max(0, fwd) + side * 4 * u * Math.max(0, -fwd);
    return [S, [ex, S[1] + 0.48 * HH], [hx, chin + 1.04 * HH - Math.abs(fwd) * 9 * u]];
  };
  const sw = mode === "march" || mode === "stroll" ? Math.sin(two * phase) : 0;
  /** free arm for balance: -1 swung back/up behind, 0 hanging, +1 reaching forward/out */
  const swingB = (b: number): [P2, P2, P2] => {
    const S = sh(-1), ang = rad(-12 - 75 * b);
    const E: P2 = [S[0] + Math.sin(ang) * 0.45 * HH, S[1] + Math.cos(ang) * 0.45 * HH];
    const a2 = ang - rad(25 * Math.abs(b));
    return [S, E, [E[0] + Math.sin(a2) * 0.42 * HH, E[1] + Math.cos(a2) * 0.42 * HH]];
  };
  // rifle at the order: butt by the right hip, held by the hanging right hand, muzzle past the crown
  const R0: P2 = [300 + 47 * u, torsoBot + 0.12 * HH], R1: P2 = [300 + 64 * u, crown - 0.32 * HH];
  const rifle = !!o.rifle && (mode === "march" || mode === "stand" || mode === "stroll");
  type Arm = { pts: [P2, P2, P2]; front: boolean };
  const arms: Arm[] = [];
  if (mode === "sit") for (const side of [-1, 1]) arms.push({ pts: [sh(side), [tcx + side * (1.1 * T.a + 6 * u), sh(side)[1] + 0.4 * HH], [tcx + side * (1.2 * T.a + 10 * u), torsoBot + 0.04 * HH]], front: false });
  else if (mode === "fall") for (const side of [-1, 1]) arms.push({ pts: [sh(side), [tcx + side * (1.15 * T.a + 12 * u), sh(side)[1] - 0.25 * HH], [tcx + side * (1.3 * T.a + 24 * u), sh(side)[1] - 0.68 * HH]], front: false });
  else {
    arms.push({ pts: prop === "shako" ? hang(-1, 0) : armB !== undefined ? swingB(armB) : hang(-1, -sw), front: false });
    if (rifle) {
      const G = lerp2(R0, R1, 0.1);
      arms.push({ pts: [sh(1), [tcx + 1.12 * T.a + 5 * u, sh(1)[1] + 0.45 * HH], G], front: false });
    } else if (wave !== undefined) {
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.1 * T.a + 10 * u + 3 * u * wave, S[1] - 0.22 * HH], [tcx + 1.18 * T.a + 16 * u + 12 * u * wave, S[1] - 0.6 * HH]], front: false });
    } else if (prop === "icecream") {
      const S = sh(1);
      arms.push({ pts: [S, [tcx + 1.05 * T.a + 4 * u, S[1] + 0.45 * HH], [tcx + 0.5 * T.a, S[1] + 0.4 * HH]], front: true });
    } else if (Array.isArray(prop) && (prop[0] === "spear" || prop[0] === "bow")) {
      const S = sh(1), up = clamp(prop[1], 0, 1);
      const E = lerp2([tcx + 1.12 * T.a + 6 * u, S[1] + 0.32 * HH], [tcx + 1.2 * T.a + 16 * u, S[1] - 0.22 * HH], up);
      const Hd = lerp2([tcx + 1.15 * T.a + 9 * u, S[1] + 0.62 * HH], [tcx + 1.05 * T.a + 14 * u, S[1] - 0.72 * HH], up);
      arms.push({ pts: [S, E, Hd], front: true });
    } else if (Array.isArray(prop) && prop[0] === "pistol") {
      const S = sh(1), v = prop[1], raise = v < 0 ? 1 + v : 1, rc = v > 0 ? v : 0;
      const Hh = hang(1, 0);
      const Ea: P2 = [tcx + 1.1 * T.a + 22 * u, S[1] - 0.02 * HH - rc * 5 * u], Ha: P2 = [tcx + 1.2 * T.a + 48 * u - rc * 8 * u, S[1] - 0.05 * HH - rc * 14 * u];
      arms.push({ pts: [S, lerp2(Hh[1], Ea, raise), lerp2(Hh[2], Ha, raise)], front: true });
    } else if (Array.isArray(prop) && MED.includes(prop[0])) {
      const S = sh(1), v = prop[1], B = hang(1, 0);
      const Em: P2 = [tcx + 1.05 * T.a + 6 * u, S[1] + 0.34 * HH], Hm: P2 = [300 + 0.1 * W + facing * 0.12 * W, hc + 0.55 * H.b];
      const Er: P2 = [tcx + 1.2 * T.a + 26 * u, S[1] + 0.3 * HH], Hr: P2 = [tcx + 1.3 * T.a + 66 * u, chin + 0.66 * HH];
      const Eo: P2 = [tcx + 1.25 * T.a + 30 * u, S[1] + 0.12 * HH], Ho: P2 = [tcx + 1.35 * T.a + 70 * u, S[1] + 0.08 * HH];
      let E: P2, Hd: P2;
      if (v < 0) { E = lerp2(B[1], Er, -v); Hd = lerp2(B[2], Hr, -v); } else if (v <= 1) { E = lerp2(B[1], Em, v); Hd = lerp2(B[2], Hm, v); } else { E = lerp2(Em, Eo, v - 1); Hd = lerp2(Hm, Ho, v - 1); }
      arms.push({ pts: [S, E, Hd], front: true });
    } else if (Array.isArray(prop) && HOLD[prop[0]] !== undefined) {
      const S = sh(1), up = HOLD[prop[0]];
      if (up < 0) arms.push({ pts: [S, [tcx + 1.05 * T.a + 4 * u, S[1] + 0.45 * HH], [tcx + 0.45 * T.a, S[1] + 0.42 * HH]], front: true });
      else {
        const E = lerp2([tcx + 1.12 * T.a + 6 * u, S[1] + 0.32 * HH], [tcx + 1.2 * T.a + 16 * u, S[1] - 0.22 * HH], up);
        const Hd = lerp2([tcx + 1.15 * T.a + 9 * u, S[1] + 0.62 * HH], [tcx + 1.05 * T.a + 14 * u, S[1] - 0.72 * HH], up);
        arms.push({ pts: [S, E, Hd], front: true });
      }
    } else if (Array.isArray(prop)) {
      const S = sh(1), k = clamp(prop[1], 0, 1);
      const E = lerp2([tcx + 1.1 * T.a + 10 * u, S[1] - 0.15 * HH], [tcx + 1.2 * T.a + 10 * u, S[1] + 0.3 * HH], k);
      const Hd = lerp2([tcx + 1.15 * T.a + 14 * u, S[1] - 0.55 * HH], [tcx + 1.45 * T.a + 22 * u, S[1] + 0.35 * HH], k);
      arms.push({ pts: [S, E, Hd], front: true });
    } else arms.push({ pts: hang(1, sw), front: false });
  }
  const drawArm = (a: Arm) => { p.stroke(curve(a.pts[0], a.pts[1], a.pts[2]), 5.2 * u, armCol); p.dot(a.pts[2][0], a.pts[2][1], 5.5 * u); };
  // behind the body: rifle, sword, arms
  if (rifle) {
    p.band([R0, R1], "#7a4b2a", 5 * u, 1.5 * u, "round");
    p.band([lerp2(R0, R1, 0.6), R1], "#8d949c", 2.4 * u, 1.2 * u, "round");
  }
  if (o.sword && mode !== "sit") {
    const s0: P2 = [tcx - 0.75 * T.a, torsoBot - 0.2 * HH];
    p.band([s0, [s0[0] - Math.sin(rad(25)) * 0.8 * HH, s0[1] + Math.cos(rad(25)) * 0.8 * HH]], "#c9ccd2", 3 * u, 1.2 * u, "round");
  }
  for (const a of arms) if (!a.front) drawArm(a);
  // torso / dress: shaded fill -> clothing clipped to it -> thick-thin ink ring
  if (dress) {
    const D: Blob = { a: 0.5 * W * 0.98, b: 0.5 * ((sole - 0.35 * HH) - (chin - 0.2 * HH)), nTop: 2.0, nBot: 3.0, egg: 0.35, asym: 0.03 * facing, rot: 0, noise: 0.006, seed: seed + 9 };
    const dp = blobPts(300, sole - 0.35 * HH - D.b, D);
    p.gradFill(dp, o.dress!, mul(o.dress!, SH_CLOTH), light);
    p.inkRing(dp, ow, thick);
    const Sw: Blob = { a: 0.37 * W, b: 0.3 * HH, nTop: 2.2, nBot: 2.4, egg: 0.1, asym: 0, rot: 0, noise: 0.006, seed: seed + 8 };
    const sp = blobPts(300, chin + 0.12 * HH, Sw);
    p.gradFill(sp, o.jacket, mul(o.jacket, SH_CLOTH), light);
    p.inkRing(sp, ow * 0.9, thick);
  } else {
    p.gradFill(tp, o.jacket, mul(o.jacket, SH_CLOTH), light);
    p.clip(tp, () => {
      if (o.belt) {
        for (const s of [-1, 1]) p.band([[tcx - s * 0.75 * T.a, chin - 0.05 * HH], [tcx + s * 0.8 * T.a, torsoBot - 0.1 * HH]], o.belt!, 5.5 * u, 1.8 * u);
        const xc = tcx + 0.025 * T.a, yc = chin - 0.05 * HH + (torsoBot - 0.1 * HH - (chin - 0.05 * HH)) * (0.75 / 1.55);
        p.poly([[xc - 3.5 * u, yc - 3.5 * u], [xc + 3.5 * u, yc - 3.5 * u], [xc + 3.5 * u, yc + 3.5 * u], [xc - 3.5 * u, yc + 3.5 * u]], "#d9dde0", 1.5 * u);
      }
      if (o.sash) p.band([[tcx - 1.3 * T.a, torsoBot - 0.32 * HH], [tcx + 1.3 * T.a, torsoBot - 0.32 * HH]], o.sash, 0.13 * HH, 1.8 * u);
      for (let i = 0; i < 4; i++) {
        const y = chin + 0.12 * HH + i * 0.2 * HH;
        if (o.sash && Math.abs(y - (torsoBot - 0.32 * HH)) < 0.08 * HH) continue;
        p.dot(tcx + 2 * u * facing, y, 2.2 * u + 0.8 * u, INK); p.dot(tcx + 2 * u * facing, y, 2.2 * u, o.buttons ?? shade(o.jacket, 0.7));
      }
    });
    if (o.sash) { const s = facing || 1; p.poly([[tcx + s * 0.55 * T.a, torsoBot - 0.3 * HH], [tcx + s * 0.75 * T.a, torsoBot + 0.05 * HH], [tcx + s * 0.45 * T.a, torsoBot + 0.02 * HH]], o.sash, 1.6 * u); }
    p.inkRing(tp, ow, thick);
  }
  if (o.necklace && mode !== "fall") for (let k = -3; k <= 3; k++) { const a = k * 0.32, nx = tcx + Math.sin(a) * 0.42 * T.a, ny = chin + 0.1 * HH + Math.cos(a) * 0.1 * HH; p.poly([[nx - 3 * u, ny], [nx + 3 * u, ny], [nx, ny + 9 * u]], "#f4efe6", 1.2 * u); }
  if (o.cross && mode !== "fall") { p.stroke([[tcx - 0.3 * T.a, chin + 0.02 * HH], [tcx, chin + 0.42 * HH], [tcx + 0.3 * T.a, chin + 0.02 * HH]], 1.2 * u, "#d9a441");
    p.band([[tcx, chin + 0.42 * HH], [tcx, chin + 0.62 * HH]], "#d9a441", 3.5 * u, 1.2 * u); p.band([[tcx - 6 * u, chin + 0.48 * HH], [tcx + 6 * u, chin + 0.48 * HH]], "#d9a441", 3.5 * u, 1.2 * u); }
  if (o.tie && mode !== "fall") { const x = tcx + 2 * u * facing, y0 = chin + 0.01 * HH;
    p.poly([[x - 0.3 * T.a, y0], [x + 0.3 * T.a, y0], [x, y0 + 0.34 * HH]], "#efe9dc", 1.6 * u);
    p.poly([[x - 3.5 * u, y0 + 0.03 * HH], [x + 3.5 * u, y0 + 0.03 * HH], [x + 5 * u, y0 + 0.24 * HH], [x, y0 + 0.31 * HH], [x - 5 * u, y0 + 0.24 * HH]], o.tie, 1.4 * u); }
  if (o.medals && mode !== "fall") for (let k = 0; k < 3; k++) { const x = tcx - 0.62 * T.a + k * 9 * u, y = chin + 0.28 * HH;
    p.poly([[x - 3.6 * u, y], [x + 3.6 * u, y], [x + 3.6 * u, y + 7 * u], [x - 3.6 * u, y + 7 * u]], ["#c0342c", "#2d5aa0", "#e8c45a"][k], 1 * u); p.ell(x, y + 12 * u, 4 * u, 4 * u, "#e8c45a", 1.2 * u); }
  if (o.star && mode !== "fall") { const x = tcx + 0.5 * T.a, y = chin + 0.36 * HH, r = 8 * u;
    for (const s of [1, -1]) p.poly([[x, y - s * r], [x + 0.87 * r, y + s * 0.5 * r], [x - 0.87 * r, y + s * 0.5 * r]], "#f2c230", 1.1 * u); }
  if (o.scarf && mode !== "fall") p.poly([[tcx - 0.55 * T.a, chin + 0.03 * HH], [tcx + 0.55 * T.a, chin + 0.03 * HH], [tcx + 2 * u * facing, chin + 0.36 * HH]], o.scarf, 2.2 * u);
  // in front of the body: hands holding props (a mão que vai à boca é desenhada depois da cabeça)
  const tarde: Arm[] = [];
  const frontArm = (a: Arm) => {
    drawArm(a);
    const [hx, hy] = a.pts[2];
    if (prop === "icecream") {
      p.poly([[hx - 8 * u, hy - 12 * u], [hx + 8 * u, hy - 12 * u], [hx, hy + 7 * u]], "#e0a35a", 1.8 * u);
      p.ell(hx, hy - 19 * u, 11 * u, 10 * u, "#f7c6d9", 2.2 * u);
      p.dot(hx, hy, 5.5 * u);
    } else if (Array.isArray(prop) && MED.includes(prop[0])) {
      const k = prop[0];
      if (k === "coxa") { const b = (prop as any)[2] ?? 0; p.band([[hx - 6 * u, hy + 8 * u], [hx + 6 * u, hy - 8 * u]], "#f4ecdc", 4 * u, 1.2 * u, "round"); p.ell(hx - 7 * u, hy + 11 * u, 3.5 * u, 3.5 * u, "#f4ecdc", 1.2 * u); p.ell(hx - 3 * u, hy + 12 * u, 3.5 * u, 3.5 * u, "#f4ecdc", 1.2 * u);
        p.ell(hx + 12 * u, hy - 15 * u, 14 * u, 10 * u, "#b8642e", 2 * u, 0, 360, -40); p.ell(hx + 8 * u, hy - 18 * u, 5 * u, 3 * u, "rgba(255,220,170,0.6)", 0, 0, 360, -40); if (b) p.ell(hx + 20 * u, hy - 24 * u, 7 * u * b, 6 * u * b, "#f6e2c8", 1.2 * u); }
      else if (k === "taca") { p.poly([[hx - 12 * u, hy - 26 * u], [hx + 12 * u, hy - 26 * u], [hx + 9 * u, hy - 10 * u], [hx + 2 * u, hy - 6 * u], [hx + 2 * u, hy + 10 * u], [hx + 8 * u, hy + 14 * u], [hx - 8 * u, hy + 14 * u], [hx - 2 * u, hy + 10 * u], [hx - 2 * u, hy - 6 * u], [hx - 9 * u, hy - 10 * u]], "#e8b032", 1.8 * u); p.ell(hx, hy - 26 * u, 12 * u, 3 * u, "#5a0a20", 1.2 * u); }
      else if (k === "pao") { p.ell(hx + 4 * u, hy - 8 * u, 15 * u, 9 * u, "#d08a3e", 1.8 * u); p.stroke([[hx - 2 * u, hy - 14 * u], [hx + 2 * u, hy - 9 * u]], 1.5 * u, "#f4d8a0"); p.stroke([[hx + 6 * u, hy - 15 * u], [hx + 10 * u, hy - 10 * u]], 1.5 * u, "#f4d8a0"); }
      else if (k === "sal") { p.poly([[hx - 7 * u, hy - 12 * u], [hx + 7 * u, hy - 12 * u], [hx + 9 * u, hy + 6 * u], [hx - 9 * u, hy + 6 * u]], "#b9c0c6", 1.6 * u); p.ell(hx, hy - 12 * u, 7 * u, 2 * u, "#ffffff", 1 * u); }
      else if (k === "chifre") { const L = ((prop as any)[2] ?? 1) * 120 * u, ang = rad((prop as any)[3] ?? 70); const ex = hx + Math.cos(ang) * L, ey = hy + Math.sin(ang) * L, nx = -Math.sin(ang), ny = Math.cos(ang);
        p.poly([[hx + nx * 5 * u, hy + ny * 5 * u], [ex, ey], [hx - nx * 5 * u, hy - ny * 5 * u]], "#fbf6ea", 1.6 * u);
        for (let i = 1; i < 9; i++) { const f = i / 9, w0 = 5 * u * (1 - f); p.stroke([[hx + Math.cos(ang) * L * f + nx * w0, hy + Math.sin(ang) * L * f + ny * w0], [hx + Math.cos(ang) * L * (f + 0.05) - nx * w0, hy + Math.sin(ang) * L * (f + 0.05) - ny * w0]], 1.1 * u, "#b8a888"); } }
      else if (k === "tambor") { p.ell(hx - 6 * u, hy + 22 * u, 24 * u, 9 * u, "#e8dcc0", 1.8 * u); p.poly([[hx - 30 * u, hy + 22 * u], [hx + 18 * u, hy + 22 * u], [hx + 18 * u, hy + 50 * u], [hx - 30 * u, hy + 50 * u]], "#b8323a", 1.8 * u); for (let i = 0; i < 4; i++) p.stroke([[hx - 30 * u + i * 16 * u, hy + 22 * u], [hx - 22 * u + i * 16 * u, hy + 50 * u]], 1.4 * u, "#e8c44a"); p.stroke([[hx, hy], [hx - 10 * u, hy - 22 * u]], 2.4 * u, "#6a4426"); }
      else if (k === "flauta") { p.band([[hx - 14 * u, hy + 22 * u], [hx + 10 * u, hy - 26 * u]], "#c9a24a", 5 * u, 1.2 * u, "round"); for (let i = 0; i < 4; i++) p.dot(hx - 7 * u + i * 4.5 * u, hy + 8 * u - i * 9 * u, 1.4 * u, "#3a2a1a"); }
      else if (k === "frasco") { p.ell(hx, hy - 12 * u, 9 * u, 11 * u, "#9ad0e8", 1.6 * u); p.poly([[hx - 3 * u, hy - 22 * u], [hx + 3 * u, hy - 22 * u], [hx + 3 * u, hy - 30 * u], [hx - 3 * u, hy - 30 * u]], "#9a6a3a", 1.2 * u); }
      else if (k === "sapato") { p.poly([[hx - 4 * u, hy - 4 * u], [hx + 26 * u, hy - 2 * u], [hx + 30 * u, hy + 8 * u], [hx - 6 * u, hy + 8 * u]], "#c0202a", 1.8 * u); }
      else if (k === "vela") { p.poly([[hx - 4 * u, hy - 30 * u], [hx + 4 * u, hy - 30 * u], [hx + 4 * u, hy + 4 * u], [hx - 4 * u, hy + 4 * u]], "#f6efdc", 1.4 * u); p.ell(hx, hy - 36 * u, 3.5 * u, 6 * u, "#ffd25a", 0.8 * u); }
      else if (k === "saco") { p.poly([[hx - 4 * u, hy + 2 * u], [hx - 16 * u, hy + 14 * u], [hx - 13 * u, hy + 30 * u], [hx, hy + 34 * u], [hx + 13 * u, hy + 30 * u], [hx + 16 * u, hy + 14 * u], [hx + 4 * u, hy + 2 * u]], "#a8844a", 1.8 * u); p.ell(hx, hy + 20 * u, 5 * u, 5 * u, "#ffd24a", 1.2 * u); }
      p.dot(hx, hy, 5.5 * u);
    } else if (Array.isArray(prop) && HOLD[prop[0]] !== undefined) {
      const k = prop[0], v = prop[1];
      if (k === "suitcase") { p.stroke([[hx - 8 * u, hy + 4 * u], [hx - 6 * u, hy - 4 * u], [hx + 6 * u, hy - 4 * u], [hx + 8 * u, hy + 4 * u]], 2.5 * u, "#3a2a1c");
        p.poly([[hx - 26 * u, hy + 4 * u], [hx + 26 * u, hy + 4 * u], [hx + 27 * u, hy + 44 * u], [hx - 27 * u, hy + 44 * u]], "#7a5232", 2.2 * u); p.stroke([[hx - 26 * u, hy + 14 * u], [hx + 26 * u, hy + 14 * u]], 1.5 * u, "#4a3220"); }
      else if (k === "portfolio") p.poly([[hx - 38 * u, hy - 46 * u], [hx + 10 * u, hy - 50 * u], [hx + 14 * u, hy + 34 * u], [hx - 34 * u, hy + 38 * u]], "#3d3a33", 2 * u);
      else if (k === "torch") { p.band([[hx, hy + 22 * u], [hx, hy - 38 * u]], "#6a4426", 4.5 * u, 1.4 * u, "round"); const f = 1 + 0.18 * Math.sin(v * 2.1);
        p.ell(hx, hy - 52 * u * f, 11 * u, 19 * u * f, "#ff9a2a", 0); p.ell(hx, hy - 47 * u, 6 * u, 10 * u * f, "#fff0a0", 0); }
      else if (k === "flag") { const top = hy - 1.15 * HH; p.band([[hx, hy + 0.9 * HH], [hx, top]], "#6a4426", 3.5 * u, 1.2 * u, "round");
        p.poly([[hx, top], [hx + 34 * u, top + 6 * u + 5 * u * Math.sin(v)], [hx + 70 * u, top + 2 * u], [hx + 70 * u, top + 44 * u], [hx + 34 * u, top + 48 * u + 5 * u * Math.sin(v + 1)], [hx, top + 42 * u]], "#f2efe6", 2 * u); }
      else if (k === "brush") { p.band([[hx, hy], [hx + 30 * u, hy - 20 * u]], "#8a5a34", 3 * u, 1 * u, "round"); p.dot(hx + 31 * u, hy - 21 * u, 3.5 * u, "#c0342c"); }
      else if (k === "book") p.poly([[hx - 24 * u, hy - 16 * u], [hx + 22 * u, hy - 18 * u], [hx + 24 * u, hy + 14 * u], [hx - 22 * u, hy + 16 * u]], "#7a2a22", 2 * u);
      else if (k === "paper" || k === "ballot") { const s = k === "paper" ? 1 : 0.6; p.poly([[hx - 22 * u * s, hy - 30 * u * s], [hx + 20 * u * s, hy - 32 * u * s], [hx + 22 * u * s, hy + 22 * u * s], [hx - 20 * u * s, hy + 24 * u * s]], "#f3eee0", 1.6 * u);
        if (k === "paper") for (let i = 0; i < 4; i++) p.stroke([[hx - 14 * u, hy - 20 * u + i * 9 * u], [hx + 13 * u, hy - 21 * u + i * 9 * u]], 1 * u, "#9a9488"); }
      else if (k === "baby") { p.ell(hx - 8 * u, hy - 4 * u, 30 * u, 17 * u, "#efe6d6", 2 * u, 0, 360, -12); p.ell(hx + 16 * u, hy - 12 * u, 11 * u, 10 * u, SKIN, 1.8 * u); }
      p.dot(hx, hy, 5.5 * u);
    } else if (Array.isArray(prop)) {
      const ang = prop[0] === "katana" ? rad(-60 + 190 * clamp(prop[1], 0, 1)) : rad(-70 + 105 * clamp(prop[1], 0, 1));
      const Rh = (pts: P2[]) => rotPts(pts, ang, hx, hy);
      if (prop[0] === "spear") {
        const top = Math.max(60, Math.min(hy - 1.25 * HH, crown - 0.35 * HH)), bot = Math.min(990, hy + 1.05 * HH);
        p.band([[hx, bot], [hx, top]], "#7a5530", 4.2 * u, 1.4 * u, "round");
        p.poly([[hx - 7 * u, top + 2 * u], [hx, top - 30 * u], [hx + 7 * u, top + 2 * u], [hx, top + 8 * u]], "#9aa0a8", 1.6 * u);
        p.band([[hx, top + 6 * u], [hx, top + 18 * u]], "#5a3a22", 6 * u, 1.2 * u);
        p.dot(hx, hy, 5.5 * u);
      } else if (prop[0] === "bow") {
        const L = 0.95 * HH;
        p.arc(hx - 0.28 * L, hy, 0.42 * L, L, -70, 70, 4 * u, "#6a4426");
        p.stroke([[hx - 0.28 * L + 0.42 * L * Math.cos(rad(-70)), hy + L * Math.sin(rad(-70))], [hx - 0.28 * L + 0.42 * L * Math.cos(rad(70)), hy + L * Math.sin(rad(70))]], 1 * u, "#e9e2d0");
        p.dot(hx, hy, 5.5 * u);
      } else if (prop[0] === "pistol") {
        const v = prop[1], raise = v < 0 ? 1 + v : 1, rc = v > 0 ? v : 0, pa = rad(90 - 90 * raise - 28 * rc);
        const Rp = (pts: P2[]) => rotPts(pts, pa, hx, hy);
        p.poly(Rp([[hx - 4 * u, hy - 7 * u], [hx + 26 * u, hy - 7 * u], [hx + 26 * u, hy + 1 * u], [hx + 6 * u, hy + 1 * u], [hx + 4 * u, hy + 12 * u], [hx - 4 * u, hy + 12 * u]]), "#2c2f36", 1.8 * u);
        p.stroke(Rp([[hx + 2 * u, hy - 4 * u], [hx + 24 * u, hy - 4 * u]]), 1.2 * u, "#6a707c");
        p.dot(hx, hy, 5.5 * u);
      } else if (prop[0] === "katana") {
        p.band(Rh([[hx, hy + 14 * u], [hx, hy - 8 * u]]), "#2a1f2e", 5 * u, 1.5 * u, "round");
        p.ell(...Rh([[hx, hy - 9 * u]])[0], 8 * u, 3 * u, "#c9a24a", 1.5 * u, 0, 360, (ang * 180) / Math.PI);
        p.poly(Rh([[hx - 2.6 * u, hy - 11 * u], [hx + 2.6 * u, hy - 11 * u], [hx + 3.5 * u, hy - 92 * u], [hx - 1 * u, hy - 104 * u], [hx - 2.6 * u, hy - 90 * u]]), "#e4e9f0", 1.6 * u);
        p.stroke(Rh([[hx + 0.8 * u, hy - 14 * u], [hx + 1.6 * u, hy - 92 * u]]), 1.2 * u, "#9aa4b2");
      } else if (prop[0] === "axe" || prop[0] === "daneaxe") {
        const L = prop[0] === "daneaxe" ? 110 : 62;
        p.band(Rh([[hx, hy + (prop[0] === "daneaxe" ? 40 : 14) * u], [hx, hy - L * u]]), "#8a5a34", 4.6 * u, 1.5 * u, "round");
        p.poly(Rh([[hx + 1 * u, hy - (L - 4) * u], [hx + 14 * u, hy - (L + 10) * u], [hx + 26 * u, hy - (L + 4) * u], [hx + 24 * u, hy - (L - 22) * u], [hx + 14 * u, hy - (L - 12) * u], [hx + 1 * u, hy - (L - 14) * u]]), "#aab2ba", 2 * u);
        p.stroke(Rh([[hx + 24 * u, hy - (L + 2) * u], [hx + 22 * u, hy - (L - 20) * u]]), 1.4 * u, "#e8eef4");
      } else if (prop[0] === "sword") {
        p.band(Rh([[hx, hy + 12 * u], [hx, hy - 6 * u]]), "#4a3020", 5 * u, 1.4 * u, "round"); p.ell(...Rh([[hx, hy + 15 * u]])[0], 5 * u, 5 * u, "#c9a24a", 1.4 * u);
        p.band(Rh([[hx - 13 * u, hy - 7 * u], [hx + 13 * u, hy - 7 * u]]), "#c9a24a", 4 * u, 1.4 * u, "round");
        p.poly(Rh([[hx - 4 * u, hy - 9 * u], [hx + 4 * u, hy - 9 * u], [hx + 3.4 * u, hy - 92 * u], [hx, hy - 102 * u], [hx - 3.4 * u, hy - 92 * u]]), "#dfe5ec", 1.6 * u);
        p.stroke(Rh([[hx, hy - 12 * u], [hx, hy - 90 * u]]), 1.2 * u, "#9aa4b2");
      } else if (prop[0] === "crucifix") {
        p.band(Rh([[hx, hy + 20 * u], [hx, hy - 70 * u]]), "#c9a24a", 4.5 * u, 1.4 * u, "round"); p.band(Rh([[hx - 18 * u, hy - 48 * u], [hx + 18 * u, hy - 48 * u]]), "#c9a24a", 4.5 * u, 1.4 * u, "round");
      } else if (prop[0] === "scroll") {
        p.poly([[hx - 26 * u, hy - 34 * u], [hx + 24 * u, hy - 34 * u], [hx + 24 * u, hy + 20 * u], [hx - 26 * u, hy + 20 * u]], "#efe2bc", 1.8 * u); for (const y of [-34, 20]) p.ell(hx - 1 * u, hy + y * u, 27 * u, 5 * u, "#d8c79a", 1.6 * u);
        for (let i = 0; i < 4; i++) p.stroke([[hx - 18 * u, hy - 22 * u + i * 10 * u], [hx + 16 * u, hy - 22 * u + i * 10 * u]], 1 * u, "#8a7458");
      } else if (prop[0] === "bag") {
        p.poly([[hx - 4 * u, hy + 2 * u], [hx - 18 * u, hy + 16 * u], [hx - 14 * u, hy + 34 * u], [hx, hy + 38 * u], [hx + 14 * u, hy + 34 * u], [hx + 18 * u, hy + 16 * u], [hx + 4 * u, hy + 2 * u]], "#c9a24a", 1.8 * u);
        p.dot(hx - 5 * u, hy + 20 * u, 3 * u, "#fff2b0");
      } else {
      p.band(Rh([[hx, hy + 12 * u], [hx, hy - 44 * u]]), "#8a5a34", 5 * u, 1.5 * u, "round");
      p.poly(Rh([[hx - 12 * u, hy - 58 * u], [hx + 20 * u, hy - 58 * u], [hx + 20 * u, hy - 42 * u], [hx - 12 * u, hy - 42 * u]]), "#7d848c", 2.2 * u);
      }
      p.dot(hx, hy, 5.5 * u);
    }
  }
  if (prop === "shako") { // carried by the left hand
    const [hx, hy] = arms[0].pts[2];
    p.poly([[hx - 14 * u, hy + 3 * u], [hx + 14 * u, hy + 3 * u], [hx + 16 * u, hy + 30 * u], [hx - 16 * u, hy + 30 * u]], "#3a3d47", 2.2 * u);
    p.ell(hx, hy + 31 * u, 3.5 * u, 3.5 * u, "#2b7a4b", 1.5 * u);
    p.dot(hx, hy, 5.5 * u);
  };
  for (const a of arms) if (a.front) { if (Array.isArray(prop) && MED.includes(prop[0]) && (prop[1] as number) > 0.55 && (prop[1] as number) <= 1.2) tarde.push(a); else frontArm(a); }
  if (o.fur && mode !== "fall") { for (let k = -5; k <= 5; k++) { const x = tcx + k * 0.15 * T.a, y = chin + 0.02 * HH + Math.abs(k) * 0.004 * HH; p.ell(x, y, 0.16 * T.a, 0.09 * HH, o.fur, 1.4 * u); } }
  if (o.shield && mode !== "fall" && mode !== "sit") { const [lx, ly] = arms[0].pts[2], r = 0.62 * HH, cx0 = lx + 0.08 * HH, cy0 = ly - 0.32 * HH, c2 = o.shieldB ?? "#e8dcc0", pat = o.shieldP ?? 0;
    p.ell(cx0, cy0, r, r * 0.98, o.shield, 3.4 * u);
    if (pat === 1) for (let k = 0; k < 4; k++) { const a0 = (k * Math.PI) / 2; const q: P2[] = [[cx0, cy0]]; for (let i = 0; i <= 8; i++) { const a1 = a0 + (i / 8) * (Math.PI / 4); q.push([cx0 + Math.cos(a1) * r * 0.97, cy0 + Math.sin(a1) * r * 0.95]); } p.poly(q, c2, 0); }
    else if (pat === 2) { p.ell(cx0, cy0, r * 0.62, r * 0.6, c2, 0); p.ell(cx0, cy0, r * 0.4, r * 0.39, o.shield, 0); }
    else if (pat === 3) for (const k of [-0.5, 0, 0.5]) p.band([[cx0 + k * r - 0.08 * r, cy0 - r * (k === 0 ? 0.96 : 0.84)], [cx0 + k * r - 0.08 * r, cy0 + r * (k === 0 ? 0.96 : 0.84)]], c2, 0.16 * r, 0);
    else if (pat === 4) for (let k = 0; k < 6; k++) { const a1 = (k * Math.PI) / 3; p.stroke([[cx0, cy0], [cx0 + Math.cos(a1) * r * 0.95, cy0 + Math.sin(a1) * r * 0.95]], 0.09 * r, c2); }
    else p.band([[cx0 - r * 0.96, cy0], [cx0 + r * 0.96, cy0]], c2, 0.22 * r, 0);
    p.ell(cx0, cy0, r, r * 0.98, null as any, 3.4 * u); p.ell(cx0, cy0, 0.2 * r, 0.2 * r, "#9aa2ac", 2.2 * u); p.dot(cx0 - 0.05 * r, cy0 - 0.06 * r, 0.06 * r, "#e8eef4");
    for (let k = 0; k < 10; k++) { const a1 = (k / 10) * Math.PI * 2; p.dot(cx0 + Math.cos(a1) * r * 0.9, cy0 + Math.sin(a1) * r * 0.88, 1.6 * u, "#3a3028"); } }
  const rotCorpo = p.rot;
  // ---- head: rotates with the body, plus its own tilt about the chin ----
  const Ah = A + headTilt, [cpx, cpy] = rotAbout([300, chin], rad(A), [300, hipY]);
  p.rot = Ah || hip ? [rad(Ah), 300, chin, cpx - 300 + hip * u, cpy - chin] : null;
  if (opts.soCabeca) { p.g = gReal; p.rot = [rad(headTilt), 300, chin, 0, 500 - hc]; }
  hatBehind(p, o, H, 300, hc, light, thick, ow, false);
  const hp = blobPts(300, hc, H);
  p.shadedFill(hp, skin, mul(skin, SH_SKIN), light, H.a);
  p.inkRing(hp, ow, thick);
  hatOn(p, o, hp, H, 300, hc, light, seed, facing, false);
  const brim = !!o.hat && o.hat !== "hair" && o.hat !== "bonnet" && o.hat !== "cap" && o.hat !== "lenco" && o.hat !== "samurai" && o.hat !== "longhair" && o.hat !== "headband" && o.hat !== "pilotka" && o.hat !== "sidepart";
  if (o.paint) { const u0 = W / 100; p.band([[300 - 0.47 * W + 7 * u0 * facing, hc], [300 + 0.47 * W + 7 * u0 * facing, hc]], o.paint, 13 * u0, 0); }
  faceFront(p, 300, hc, W, expr, facing, look, lid, brim, skin, o.moustache, o.build === "stout", o.glasses, o.mstyle === "brush", tracos(o, seed));
  if (o.beard) { const a = H.a, b = H.b, fx = 300 + 7 * u * facing;
    p.poly([[fx - 0.9 * a, hc + 0.1 * b], [fx - 0.82 * a, hc + 0.7 * b], [fx - 0.38 * a, hc + 1.12 * b], [fx, hc + 1.22 * b], [fx + 0.38 * a, hc + 1.12 * b], [fx + 0.82 * a, hc + 0.7 * b], [fx + 0.9 * a, hc + 0.1 * b],
      [fx + 0.6 * a, hc + 0.42 * b], [fx + 0.3 * a, hc + 0.62 * b], [fx - 0.3 * a, hc + 0.62 * b], [fx - 0.6 * a, hc + 0.42 * b]], o.beard, 2.5 * u);
    if (o.beardLong || o.braid) { const L = o.braid ? 0.75 : 0.5; p.poly([[fx - 0.42 * a, hc + 1.05 * b], [fx - 0.16 * a, hc + (1.2 + L) * b], [fx + 0.16 * a, hc + (1.2 + L) * b], [fx + 0.42 * a, hc + 1.05 * b]], o.beard, 2.2 * u);
      if (o.braid) for (let k = 0; k < 4; k++) { const y = hc + (1.25 + k * L * 0.24) * b; p.stroke([[fx - 0.14 * a, y], [fx + 0.14 * a, y + 0.06 * b]], 1.4 * u, shade(o.beard, 0.6)); }
      if (o.braid) p.ell(fx, hc + (1.22 + L) * b, 4 * u, 3 * u, "#d8c070", 1 * u); } }
  if (opts.soCabeca) { p.rot = null; return; }
  if (tarde.length) { p.rot = rotCorpo; tarde.forEach(frontArm); }
  p.rot = null;
};
let MUDO: CanvasRenderingContext2D | null = null;

export type SideOpts = {
  phase?: number; expr?: Expr; mode?: "march" | "stand" | "swing" | "push"; blink?: boolean | number; stomp?: number; pose?: number;
  /** step length as a multiple of 0.8 m (370 units): matches 1.6 m/s at 2 steps/s; scale by the view's foreshortening */
  stride?: number; light?: number; seed?: number;
  /** push mode: where the hands land at pose 1, in final canvas units (e.g. the swing kid's back) */
  hand?: [number, number];
  /** stand mode with a rifle: shouldered and aimed level to screen-right */
  aim?: boolean;
};

/** two-bone leg, knee bending forward (+x) */
const ik = (hip: P2, ank: P2, l1: number, l2: number): P2 => {
  const dx = ank[0] - hip[0], dy = ank[1] - hip[1], d = clamp(Math.hypot(dx, dy), 1, l1 + l2 - 0.01);
  const A = Math.acos(clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)), k = Math.atan2(dy, dx) - A;
  return [hip[0] + l1 * Math.cos(k), hip[1] + l1 * Math.sin(k)];
};

/** hip height of the seated kid in `swing` mode (design units); swingKid seats the torso bottom on the plank */
const SWING_HIP = 733;

/** side view facing screen-right; march footfalls land at phase 0 (near foot) and 0.5 (far foot), like the front view.
 *  The stance foot is planted: it slides back at exactly the walking speed while the hip rises and falls over it. */
export const bodySide = (p: Pen, o: Outfit, opts: SideOpts) => {
  const { phase = 0, expr = "neutral", mode = "march", blink = false, stomp = 1, pose = 0, stride = 1, light = DEF_LIGHT, seed = 1 } = opts;
  const Bd = BUILD[o.build ?? "adult"], skin = o.skin ?? SKIN, two = Math.PI * 2, lid = lidOf(blink);
  const H: Blob = { ...headBlob(seed, Bd.a, 1), asym: 0.12, rot: rad(3 + 3 * (rnd(seed, 7) - 0.5)) };
  const W = 2 * H.a, HH = 2 * H.b, u = W / 100, sole = 975, ankY = sole - 4 * u;
  const thick = thickAngle(light), ow = 5 * u;
  const legLen = (Bd.legs + 0.12) * HH - 4 * u, l1 = legLen / 2, l2 = legLen / 2;
  const nearCol = mix(o.pants, INK, 0.55), farCol = mix(o.pants, INK, 0.75), footCol = o.boots;
  type LegS = { ank: P2; pitch: number; near: boolean };
  const legs: LegS[] = [];
  let hipY = ankY - legLen * 0.995, lean = 0, nearFwd = 0;
  if (mode === "march") {
    const S = 370 * stride, liftH = Math.max(22, 40 + 70 * (stomp - 1));
    const st = (ph: number) => {
      const c = (((phase + ph) % 1) + 1) % 1;
      if (c < 0.5) { const s = c / 0.5; return { x: S / 2 - S * s, h: 0, stance: true, s }; }
      const s = (c - 0.5) / 0.5; // swing: cycloid in world space, so the foot leaves and lands at zero ground speed
      return { x: -S / 2 + S * s - (S / Math.PI) * Math.sin(2 * Math.PI * s), h: liftH * Math.sin(Math.PI * s), stance: false, s };
    };
    const nL = st(0), fL = st(0.5), stance = nL.stance ? nL : fL;
    const Leff = legLen * (1 - 0.035 * Math.sin(Math.PI * stance.s));
    hipY = ankY - Math.sqrt(Math.max(1, Leff * Leff - stance.x * stance.x));
    for (const [L, near] of [[fL, false], [nL, true]] as const)
      legs.push({ ank: [300 + L.x, ankY - L.h], pitch: L.stance ? 0 : rad(35 * Math.sin(Math.PI * L.s) * (1 - 1.6 * L.s)), near });
    lean = 4 + 3 * Math.cos(2 * two * phase); // 7 deg at contact, 1 deg at passing
    nearFwd = nL.x / (S / 2);
  } else if (mode === "push") {
    hipY = ankY - 0.87 * legLen;
    legs.push({ ank: [300 - 0.5 * legLen, ankY], pitch: rad(-8), near: false }, { ank: [300 + 0.32 * legLen, ankY], pitch: 0, near: true });
    lean = 14 * pose;
  } else if (mode === "swing") {
    hipY = SWING_HIP;
    const a = rad(60 * pose);
    for (const [dx, near] of [[-6, false], [0, true]] as const) {
      const knee: P2 = [300 + l1 * 0.98 + dx * u, hipY + 6 * u];
      legs.push({ ank: [knee[0] + l2 * Math.sin(a), knee[1] + l2 * Math.cos(a)], pitch: -a * 0.5, near });
    }
  } else {
    legs.push({ ank: [300 - 4 * u, ankY], pitch: 0, near: false }, { ank: [300 + 4 * u, ankY], pitch: 0, near: true });
  }
  const torsoBot = hipY + 0.12 * HH, chin = torsoBot - Bd.torso * HH, hc = chin - H.b, crown = hc - H.b, hip: P2 = [300, hipY];
  p.rot = null;
  for (const L of legs) {
    const knee = mode === "swing" ? ([300 + l1 * 0.98 + (L.near ? 0 : -6 * u), hipY + 6 * u] as P2) : ik(hip, L.ank, l1, l2);
    const hp0: P2 = [300 + (L.near ? 0 : -5 * u), hipY];
    p.stroke([hp0, knee, L.ank], 5.8 * u, L.near ? nearCol : farCol);
    const c = Math.cos(L.pitch), s = Math.sin(L.pitch);
    footStroke(p, [L.ank[0] - 3 * u * c, L.ank[1] - 3 * u * s], [L.ank[0] + 13 * u * c, L.ank[1] + 13 * u * s + 0.5 * u],
      7.5 * u, L.near ? footCol : footCol === INK ? INK : shade(footCol, 0.82));
  }
  // ---- upper body leans about the hip ----
  p.rot = lean ? [rad(lean), 300, hipY] : null;
  const T: Blob = { a: (o.build === "stout" ? 0.36 : 0.31) * W, b: 0.5 * (torsoBot - (chin - 0.25 * HH)), nTop: 2.2, nBot: 2.5, egg: 0.1, asym: 0.06,
    rot: 0, noise: 0.006, seed: seed + 7 };
  const tcx = 300 + 2 * u, tcy = torsoBot - T.b, tp = blobPts(tcx, tcy, T);
  const armCol = mix(o.jacket, INK, 0.5), farArm = mix(o.jacket, INK, 0.68);
  const S: P2 = [tcx + 0.05 * T.a, chin + 0.14 * HH], aLen = 0.95 * HH;
  const swingArm = (ang: number): [P2, P2, P2] => {
    const e: P2 = [S[0] + Math.sin(ang) * aLen * 0.5, S[1] + Math.cos(ang) * aLen * 0.5], a2 = ang + rad(16) * Math.sign(ang || 1);
    return [S, e, [e[0] + Math.sin(a2) * aLen * 0.5, e[1] + Math.cos(a2) * aLen * 0.5]];
  };
  const aim = !!opts.aim && !!o.rifle && mode === "stand";
  const rifle = !aim && !!o.rifle && (mode === "march" || mode === "stand");
  const G0: P2 = [S[0] - 14 * u, S[1] + 0.08 * HH], G1: P2 = [S[0] + 1.3 * HH, S[1] - 0.04 * HH];
  const B0: P2 = [tcx + 0.72 * T.a, chin + 0.58 * HH], B1: P2 = [tcx - 0.95 * T.a - 22 * u, crown - 0.4 * HH];
  let near: [P2, P2, P2], far: [P2, P2, P2] | null;
  if (mode === "swing") { near = [S, [S[0] + 12 * u, S[1] - 0.16 * HH], [300 + 6 * u, chin - 0.3 * HH]]; far = [S, [S[0] + 8 * u, S[1] - 0.18 * HH], [300 + 2 * u, chin - 0.36 * HH]]; }
  else if (mode === "push") {
    const reach = 0.55 * HH + 0.45 * HH * pose;
    let hN: P2 = [S[0] + reach, S[1] + 0.06 * HH];
    if (opts.hand) {
      // target is in final canvas units; the arm is drawn inside the lean rotation, so undo it
      const th = -rad(lean), dx = opts.hand[0] - 300, dy = opts.hand[1] - hipY;
      const tg: P2 = [300 + dx * Math.cos(th) - dy * Math.sin(th), hipY + dx * Math.sin(th) + dy * Math.cos(th)];
      hN = [hN[0] + (tg[0] - hN[0]) * pose, hN[1] + (tg[1] - hN[1]) * pose];
    }
    near = [S, [(S[0] + hN[0]) / 2, (S[1] + hN[1]) / 2 + 0.06 * HH], hN];
    far = [S, [(S[0] + hN[0]) / 2 - 4 * u, (S[1] + hN[1]) / 2 - 0.02 * HH], [hN[0] - 6 * u, hN[1] - 0.08 * HH]];
  } else if (rifle) { near = [S, [S[0] - 4 * u, S[1] + 0.42 * HH], B0]; far = mode === "march" ? swingArm(rad(30) * nearFwd) : swingArm(0); }
  else if (aim) { const Hn = lerp2(G0, G1, 0.42), Hf = lerp2(G0, G1, 0.12); near = [S, [S[0] + 10 * u, S[1] + 0.3 * HH], Hn]; far = [S, [S[0] - 2 * u, S[1] + 0.26 * HH], Hf]; }
  else { near = swingArm(rad(-30) * nearFwd); far = mode === "march" ? swingArm(rad(30) * nearFwd) : null; }
  if (far) { p.stroke(curve(far[0], far[1], far[2]), 5.2 * u, farArm); p.dot(far[2][0], far[2][1], 5.5 * u); }
  p.gradFill(tp, o.jacket, mul(o.jacket, SH_CLOTH), light);
  p.clip(tp, () => {
    if (o.belt) p.band([[tcx - 0.65 * T.a, chin - 0.05 * HH], [tcx + 0.75 * T.a, torsoBot - 0.1 * HH]], o.belt!, 5.5 * u, 1.8 * u);
    if (o.sash) p.band([[tcx - 1.3 * T.a, torsoBot - 0.32 * HH], [tcx + 1.3 * T.a, torsoBot - 0.32 * HH]], o.sash, 0.13 * HH, 1.8 * u);
    if (!o.dress) for (let i = 0; i < 3; i++) { const y = chin + 0.16 * HH + i * 0.24 * HH; p.dot(tcx + 0.8 * T.a, y, 3 * u, INK); p.dot(tcx + 0.8 * T.a, y, 2.2 * u, o.buttons ?? shade(o.jacket, 0.7)); }
  });
  p.inkRing(tp, ow, thick);
  if (o.scarf) p.poly([[tcx + 0.2 * T.a, chin + 0.02 * HH], [tcx + 0.95 * T.a, chin + 0.04 * HH], [tcx + 0.75 * T.a, chin + 0.3 * HH]], o.scarf, 2.2 * u);
  if (rifle) {
    p.band([B0, B1], "#7a4b2a", 5 * u, 1.5 * u, "round");
    p.band([lerp2(B0, B1, 0.6), B1], "#8d949c", 2.4 * u, 1.2 * u, "round");
  }
  if (aim) { p.band([G0, G1], "#7a4b2a", 5 * u, 1.5 * u, "round"); p.band([lerp2(G0, G1, 0.55), G1], "#8d949c", 2.4 * u, 1.2 * u, "round"); }
  p.stroke(curve(near[0], near[1], near[2]), 5.2 * u, armCol); p.dot(near[2][0], near[2][1], 5.5 * u);
  // ---- head ----
  const hx = 300 + 4 * u;
  hatBehind(p, o, H, hx, hc, light, thick, ow, true);
  const hp = blobPts(hx, hc, H);
  p.shadedFill(hp, skin, mul(skin, SH_SKIN), light, H.a);
  p.inkRing(hp, ow, thick);
  hatOn(p, o, hp, H, hx, hc, light, seed, 1, true);
  const brim = !!o.hat && o.hat !== "hair" && o.hat !== "bonnet" && o.hat !== "cap" && o.hat !== "lenco" && o.hat !== "samurai" && o.hat !== "longhair" && o.hat !== "headband" && o.hat !== "pilotka" && o.hat !== "sidepart";
  faceSide(p, hx, hc, W, expr, lid, brim, skin, o.moustache, o.build === "stout", o.glasses, o.mstyle === "brush");
  p.rot = null;
};

/** rope + seat + seated kid on a 700 x 2300 canvas; the pivot is design (350, 20); kid drawn at 0.92 scale */
export const swingKid = (p: Pen, o: Outfit, kick: number, expr: Expr, light = DEF_LIGHT, blink: number = 0) => {
  const rope = 1830, k = 1.1, HH = 2 * headBlob(5, BUILD[o.build ?? "adult"].a, 1).b;
  // two ropes from the pivot to the ends of a wide plank, the kid framed between them: a single rope behind the kid
  // ended at the cap and read as a hanging. Far rope behind the kid, near rope drawn over (clear of the face).
  const seat = rope + 18, x0 = 150, x1 = 550;
  p.line([[350, 20], [x0 + 16, seat + 4]], "#a07a4c", 10);
  p.poly(rrect(x0, seat, x1, seat + 36, 10), "#b5653f", 9);
  const g = p.g;
  g.save();
  g.translate(350 - 300 * k, rope + 18 - (SWING_HIP + 0.12 * HH) * k);
  g.scale(k, k);
  bodySide(new Pen(g), o, { expr, mode: "swing", pose: kick, light, seed: 5, blink });
  g.restore();
  p.line([[350, 20], [x1 - 16, seat + 4]], "#a07a4c", 10);
};

// ---------------- effects ----------------
export const fxNote = (p: Pen, kind: number, col = "#1f2a44") => {
  p.ell(70, 200, 46, 34, col, 8, 0, 360, -20);
  p.stroke([[110, 190], [110, 40]], 14);
  if (kind === 0) p.poly([[110, 40], [170, 70], [170, 110], [110, 82]], col, 8);
  else {
    p.ell(150, 170, 40, 30, col, 8, 0, 360, -20);
    p.stroke([[186, 160], [186, 20]], 14);
    p.poly([[110, 40], [186, 20], [186, 50], [110, 70]], col, 8);
  }
};

/** spark / impact star on a 500 x 500 canvas; t in 0..1 */
export const fxBurst = (p: Pen, t: number, col = "#fff3b0", rays = 10, r0 = 40, r1 = 230) => {
  const c = 250, e = 1 - (1 - t) ** 3;
  for (let i = 0; i < rays; i++) {
    const a = rad((i * 360) / rays + 7 * (i % 2)), ra = r0 + (r1 - r0) * e * (0.75 + 0.25 * (i % 2));
    p.poly([[c + r0 * 0.5 * Math.cos(a + 0.18), c + r0 * 0.5 * Math.sin(a + 0.18)], [c + ra * Math.cos(a), c + ra * Math.sin(a)],
      [c + r0 * 0.5 * Math.cos(a - 0.18), c + r0 * 0.5 * Math.sin(a - 0.18)]], col, Math.max(3, 8 * (1 - t)));
  }
  if (t < 0.5) p.ell(c, c, r0 * (1.4 - t), r0 * (1.4 - t), WHITE, 8);
};

/** water splash crown on an 800 x 800 canvas; t in 0..1 */
export const fxSplash = (p: Pen, t: number) => {
  const c = 400, size = 800, rise = Math.sin(Math.min(1, t * 1.3) * Math.PI);
  const blue = "#bfe8ff", deep = "#6cc0f0";
  if (rise > 0.02) {
    const pts: P2[] = [];
    for (let i = 0; i < 19; i++) {
      const h = (i % 2 ? 260 : 130) * rise * (0.7 + 0.3 * Math.sin(i * 1.7));
      pts.push([c - 330 + (660 * i) / 18, size - 120 - h]);
    }
    p.poly([...pts, [c + 330, size - 90], [c - 330, size - 90]], blue, 10);
    p.ell(c, size - 100, 360, 46, deep, 10);
  }
  for (let i = 0; i < 8; i++) {
    const a = rad(200 + i * 18), d = 120 + 380 * t, y = size - 160 + d * Math.sin(a) + 520 * t * t, r = 26 * (1 - t) + 6;
    if (t > 0.08 && y < size - 40) p.ell(c + d * Math.cos(a), y, r, r * 1.25, blue, 7);
  }
};

/** dust puff on a 300 x 300 canvas; t in 0..1 */
export const fxPuff = (p: Pen, t: number) => {
  for (let i = 0; i < 5; i++) {
    const a = rad(160 + i * 55), d = 40 + 70 * t, r = (34 + 20 * (i % 2)) * (1 - 0.6 * t);
    p.ell(150 + d * Math.cos(a), 180 + d * 0.45 * Math.sin(a), r, r * 0.8, `rgba(238,225,205,${(1 - t).toFixed(3)})`, 0);
  }
};

/** circling stars on a 420 x 210 canvas */
export const fxStars = (p: Pen, t: number) => {
  for (let i = 0; i < 4; i++) {
    const a = t * Math.PI * 2 + (i * Math.PI) / 2, x = 210 + 150 * Math.cos(a), y = 110 + 40 * Math.sin(a), pts: P2[] = [];
    for (let k = 0; k < 10; k++) { const r = k % 2 ? 14 : 34, b = rad(k * 36 - 90); pts.push([x + r * Math.cos(b), y + r * Math.sin(b)]); }
    p.poly(pts, "#ffd84a", 6);
  }
};

/** three jittering strain ticks on a 300 x 300 canvas */
export const fxCreak = (p: Pen, t: number) => {
  const j = 6 * Math.sin(t * 40);
  for (const a of [-30, 0, 30]) {
    const b = rad(a - 90);
    p.stroke([[150 + 70 * Math.cos(b) + j, 230 + 70 * Math.sin(b)], [150 + 100 * Math.cos(b) + 10 + j, 230 + 100 * Math.sin(b)],
      [150 + 130 * Math.cos(b) + j, 230 + 130 * Math.sin(b)]], 10);
  }
};

/** flat water ring (drawn top-down) on a 600 x 600 canvas; t in 0..1 */
export const fxRing = (p: Pen, t: number) => {
  // thin light water rings (white crest, pale blue trailing rings), thinning as they spread
  const g = p.g;
  for (let k = 0; k < 3; k++) {
    const u = t - k * 0.22;
    if (u <= 0 || u >= 1) continue;
    g.beginPath(); g.ellipse(300, 300, 60 + 230 * u, 60 + 230 * u, 0, 0, Math.PI * 2);
    g.strokeStyle = k === 0 ? "#f6fcff" : "#cfe8fa"; g.lineWidth = 9 * (1 - u) + 3; g.stroke();
  }
};

/** text-free sign on a 700 x 520 canvas: "no marching in step on the bridge". A bridge (deck + arch + piers), four
 *  identical pairs of marching legs in the same stride (in step), a bold red X over all of it. */
export const fxSign = (p: Pen) => {
  const g = p.g, RED = "#d42f2f";
  p.poly(rrect(14, 14, 686, 506, 40), "#f6ecd2", 0);
  p.poly(rrect(14, 14, 686, 506, 40), null, 14);
  // bridge: deck, stone arch underneath, two piers
  p.poly(rrect(70, 352, 630, 384, 8), "#8a5a3a", 9);
  g.beginPath(); g.moveTo(112, 470); g.quadraticCurveTo(350, 300, 588, 470);
  g.strokeStyle = INK; g.lineWidth = 16; g.lineCap = "round"; g.stroke();
  for (const x of [88, 612]) p.poly(rrect(x - 16, 384, x + 16, 470, 4), "#8a5a3a", 9);
  // four identical soldiers' legs mid-stride: same leg forward on every one = in step
  for (const x of [150, 278, 406, 534]) {
    p.poly(rrect(x - 30, 150, x + 30, 214, 14), "#357650", 9);                  // coat hem
    p.stroke([[x - 8, 210], [x + 34, 262], [x + 46, 338]], 15, INK);           // front leg
    p.stroke([[x + 6, 210], [x - 12, 274], [x - 36, 336]], 15, INK);           // back leg
    p.poly(rrect(x + 30, 330, x + 74, 350, 9), INK, 0);                          // boots point forward
    p.poly(rrect(x - 52, 328, x - 8, 348, 9), INK, 0);
  }
  // big red X
  for (const [a, b] of [[[96, 70], [604, 452]], [[604, 70], [96, 452]]] as [[number, number], [number, number]][]) {
    p.stroke([a, b], 58, "#ffffff");
    p.stroke([a, b], 42, RED);
  }
};

/** soft cartoon cloud on a 600 x 300 canvas */
export const fxCloud = (p: Pen, seed: number) => {
  const blobs: [number, number, number][] = [[150, 190, 80], [250, 150, 105], [360, 160, 95], [450, 195, 70], [300, 210, 90]];
  for (const [x, y, r] of blobs) p.ell(x + ((seed * 37) % 20) - 10, y, r, r * 0.8, "#ffffff", 0);
  p.ell(300, 235, 230, 40, "#ffffff", 0);
};

/** cast shadow on a 128 x 256 canvas: dark soft contact pool at the feet (y 205) and a softer tail that runs up the
 *  canvas = away from the sun, fading with distance; multiply colour (sRGB-encoded linear ratio), white = no change */
export const fxShadow = (p: Pen, col: string) => {
  const g = p.g;
  g.fillStyle = WHITE; g.fillRect(0, 0, 128, 256);
  g.save(); g.filter = "blur(9px)";
  const lg = g.createLinearGradient(0, 205, 0, 22);
  lg.addColorStop(0, mix(col, WHITE, 0.08)); lg.addColorStop(0.55, mix(col, WHITE, 0.3)); lg.addColorStop(1, mix(col, WHITE, 0.85));
  g.fillStyle = lg;
  g.beginPath(); g.moveTo(40, 205); g.bezierCurveTo(36, 120, 46, 50, 64, 30); g.bezierCurveTo(82, 50, 92, 120, 88, 205); g.closePath(); g.fill();
  g.fillStyle = col; g.beginPath(); g.ellipse(64, 205, 30, 17, 0, 0, Math.PI * 2); g.fill();
  g.restore();
};

/** tight contact shadow right under the feet on a 128 x 128 canvas: dark core, short fall-off (multiply colour) */
export const fxContact = (p: Pen, col: string) => {
  const g = p.g;
  g.fillStyle = WHITE; g.fillRect(0, 0, 128, 128);
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [r, k] of [[0, 0], [0.32, 0.02], [0.5, 0.22], [0.66, 0.58], [0.82, 0.88], [1, 1]] as const) gr.addColorStop(r, mix(col, WHITE, k));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
};

/** floating wooden plank, side-on, on a 320 x 110 canvas */
export const fxPlank = (p: Pen) => {
  p.poly(rrect(14, 30, 306, 78, 10), "#a8744a", 9);
  p.line([[40, 46], [150, 44], [270, 50]], "#7d5234", 4);
  p.line([[60, 62], [200, 64], [284, 60]], "#7d5234", 4);
  p.dot(36, 54, 5, INK); p.dot(284, 54, 5, INK);
};

/** floating marching drum (no text) on a 260 x 240 canvas: white shell, red hoops, ink zig-zag cord */
export const fxDrum = (p: Pen) => {
  p.poly(rrect(40, 70, 220, 190, 16), "#f1ece0", 9);
  p.poly(rrect(32, 58, 228, 86, 12), "#c9373a", 8);
  p.poly(rrect(32, 176, 228, 204, 12), "#c9373a", 8);
  p.line([[52, 88], [82, 172], [112, 88], [142, 172], [172, 88], [202, 172]], INK, 6);
  p.ell(130, 58, 98, 18, "#f7f3ea", 8);
};

/** soft ground contact blob on a 128 x 128 canvas, multiply colour (sRGB-encoded linear ratio) in the centre */
export const fxBlob = (p: Pen, col: string) => {
  const g = p.g;
  g.fillStyle = WHITE; g.fillRect(0, 0, 128, 128);
  // soft contact shadow: flat core, then a long smooth (roughly gaussian) fall-off to white = no change
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [r, k] of [[0, 0], [0.5, 0.04], [0.64, 0.18], [0.76, 0.42], [0.87, 0.72], [0.95, 0.92], [1, 1]] as const) gr.addColorStop(r, mix(col, WHITE, k));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
};

/** campfire flame on a 300 x 400 canvas; t = time (s) for the flicker */
export const fxFlame = (p: Pen, t: number) => {
  const k = 1 + 0.12 * Math.sin(t * 23) + 0.08 * Math.sin(t * 37);
  const tongue = (w: number, h: number, col: string, ol: number) => {
    const pts: P2[] = [];
    for (let i = 0; i <= 20; i++) { const a = Math.PI * (i / 20); pts.push([150 - w * Math.cos(a), 360 - 40 * Math.sin(a)]); }
    pts.push([150 + w * 0.35, 360 - h * 0.55 * k], [150 + 12 * Math.sin(t * 17), 360 - h * k], [150 - w * 0.4, 360 - h * 0.5 * k]);
    p.poly(pts, col, ol);
  };
  tongue(95, 300, "#ff8a2a", 8); tongue(60, 200, "#ffd04a", 0); tongue(30, 110, "#fff4c0", 0);
};
/** the cangaceiro half-moon hat lying on the ground, on a 400 x 220 canvas */
export const fxHat = (p: Pen) => {
  const col = "#7a4a2a", pts: P2[] = [];
  for (let i = 0; i <= 24; i++) { const t = Math.PI * (i / 24); pts.push([200 - 170 * Math.cos(t), 190 - 150 * Math.sin(t)]); }
  for (let i = 0; i <= 12; i++) { const t = i / 12; pts.push([200 + 170 * (1 - 2 * t), 190 + 12 * Math.sin(Math.PI * t)]); }
  p.poly(pts, col, 10);
  p.band([[30, 175], [370, 175]], "#5a3420", 18, 3);
  for (const [x, y, r] of [[200, 110, 30], [110, 140, 20], [290, 140, 20]] as const) {
    p.ell(x, y, r, r, "#f3ead6", 4);
    const st: P2[] = [];
    for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + (k * Math.PI) / 5, rr = (k % 2 ? 0.38 : 0.85) * r; st.push([x + rr * Math.cos(a), y + rr * Math.sin(a)]); }
    p.poly(st, "#8a5a34", 2);
  }
  p.poly(pts, null, 10);
};
