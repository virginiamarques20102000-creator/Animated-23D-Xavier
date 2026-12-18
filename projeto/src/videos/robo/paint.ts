// Lugares pintados do curta "O Robô do Ferro-Velho" (motor 2.5D: planos verticais em metros, y para cima).
import { WP, Layer, Ground, rng } from "./engine";

export type Loc = { layers: Layer[]; ground: Ground; sky?: [string, string] };
const Lr = (key: string, z: number, x0: number, x1: number, y0: number, y1: number, ppm: number, paint: (w: WP) => void, blur?: number): Layer => ({ key, z, x0, x1, y0, y1, ppm, paint, blur });

// ---------------- sucata ----------------
export const tire = (w: WP, x: number, y: number, r: number, col = "#26222a") => { w.ell(x, y, r, r, col, 2.5); w.ell(x, y, r * 0.55, r * 0.55, "#4a4450", 2); w.ell(x, y, r * 0.3, r * 0.3, "#1a161c", 1.5); };
export const fridge = (w: WP, x: number, y: number, s: number, col: string, rot = 0) => {
  const g = w.g; g.save(); g.translate(x, y); g.rotate(rot);
  w.rect(-0.35 * s, 0, 0.7 * s, 1.6 * s, col, 2.5); w.line([[-0.35 * s, 1.05 * s], [0.35 * s, 1.05 * s]], 2); w.line([[0.25 * s, 1.15 * s], [0.25 * s, 1.4 * s]], 3, "#c9ced6");
  w.ell(0.05 * s, 0.5 * s, 0.12 * s, 0.08 * s, "rgba(140,70,40,0.6)", 0); g.restore();
};
export const carHulk = (w: WP, x: number, y: number, s: number, col: string, flip = 1) => {
  const g = w.g; g.save(); g.translate(x, y); g.scale(flip * s, s);
  w.poly([[-2.1, 0.25], [2.1, 0.25], [2.2, 0.75], [1.2, 0.85], [0.6, 1.35], [-1.0, 1.35], [-1.5, 0.85], [-2.2, 0.75]], col, 3);
  w.poly([[0.45, 1.25], [0.95, 0.85], [-0.1, 0.85], [-0.1, 1.25]], "#2a2e3a", 2); w.poly([[-0.25, 1.25], [-0.25, 0.85], [-1.3, 0.85], [-0.9, 1.25]], "#2a2e3a", 2);
  for (const k of [-1.3, 1.3]) { w.ell(k, 0.3, 0.32, 0.32, "#1e1a20", 2.5); }
  w.ell(-0.4, 0.55, 0.3, 0.12, "rgba(150,70,40,0.55)", 0); w.ell(1.4, 0.65, 0.2, 0.1, "rgba(150,70,40,0.55)", 0);
  g.restore();
};
export const barrel = (w: WP, x: number, y: number, s: number, col: string) => { w.rect(x - 0.3 * s, y, 0.6 * s, 0.9 * s, col, 2.5); for (const k of [0.2, 0.7]) w.line([[x - 0.3 * s, y + k * s], [x + 0.3 * s, y + k * s]], 2, "rgba(0,0,0,0.35)"); };
/** monte de sucata: silhueta ondulada com peças espetadas */
export const mound = (w: WP, x0: number, x1: number, h: number, col: string, seed: number, detail = 1, ink = 3) => {
  const r = rng(seed), pts: number[][] = [[x0, -1]], n = 30, mid = (x0 + x1) / 2, half = (x1 - x0) / 2;
  for (let i = 0; i <= n; i++) { const x = x0 + ((x1 - x0) * i) / n, k = 1 - Math.pow(Math.abs(x - mid) / half, 1.6); pts.push([x, Math.max(0, h * k * (0.82 + 0.3 * r()))]); }
  pts.push([x1, -1]);
  const cols = ["#b0503a", "#3f6fb5", "#d9b24a", "#5d7a3a", "#8a8f98", "#c9c2b0", "#6a3a5a"];
  // peças por cima da silhueta
  if (detail) for (let i = 0; i < 26 * detail; i++) {
    const x = x0 + half * 0.25 + r() * half * 1.5, k = 1 - Math.pow(Math.abs(x - mid) / half, 1.6), y = h * k * (0.55 + 0.4 * r()), t = r(), c = cols[Math.floor(r() * cols.length)], s = h * (0.12 + 0.12 * r());
    if (t < 0.25) tire(w, x, y, s * 0.6);
    else if (t < 0.45) fridge(w, x, y - s * 0.2, s * 0.8, c, (r() - 0.5) * 1.6);
    else if (t < 0.6) w.line([[x - s, y], [x + s, y + s * (r() - 0.3)]], 5, "#5a5660");
    else if (t < 0.75) barrel(w, x, y - s * 0.2, s * 0.9, c);
    else w.poly([[x - s * 0.6, y - s * 0.3], [x + s * 0.7, y - s * 0.2], [x + s * 0.4, y + s * 0.5], [x - s * 0.5, y + s * 0.4]], c, 2.5);
  }
  w.poly(pts, col, ink);
  // brilho de ferrugem/metal no monte
  for (let i = 0; i < 40 * detail; i++) { const x = x0 + half * 0.2 + r() * half * 1.6, k = 1 - Math.pow(Math.abs(x - mid) / half, 1.6), y = h * k * r() * 0.85, s = h * 0.06 * (0.5 + r());
    w.poly([[x - s, y], [x + s, y + s * 0.2], [x + s * 0.6, y + s * 0.6], [x - s * 0.8, y + s * 0.5]], [`rgba(255,190,130,0.22)`, `rgba(40,20,30,0.25)`, `rgba(120,60,40,0.35)`][i % 3], 0); }
};
export const crane = (w: WP, x: number, h: number, col: string) => {
  w.poly([[x - 0.6, 0], [x + 0.6, 0], [x + 0.35, h], [x - 0.35, h]], col, 2.5);
  for (let y = 0.8; y < h; y += 1.2) w.line([[x - 0.5, y], [x + 0.45, y + 1.0]], 2, "rgba(0,0,0,0.35)");
  w.poly([[x - 2, h], [x + 9, h + 0.2], [x + 9, h + 0.8], [x - 2, h + 0.7]], col, 2.5);
  w.line([[x + 7, h], [x + 7, h - 4]], 1.5); w.ell(x + 7, h - 4.4, 0.6, 0.4, col, 2);
};
export const fence = (w: WP, x0: number, x1: number, h: number, col = "#4a4450") => {
  for (let x = x0; x <= x1; x += 2.5) w.rect(x - 0.06, 0, 0.12, h, col, 2);
  for (let x = x0; x < x1; x += 0.25) w.line([[x, 0.1], [x + 0.25, h - 0.1]], 0.8, "rgba(60,56,66,0.6)"), w.line([[x + 0.25, 0.1], [x, h - 0.1]], 0.8, "rgba(60,56,66,0.6)");
  w.line([[x0, h], [x1, h]], 2.5, col);
};

// ---------------- casas ----------------
type Fac = { wall: string; floors: number; cols: number; roofCol?: string; lit?: number; door?: number; garage?: boolean; seed?: number; dark?: number };
export const house = (w: WP, x: number, wid: number, hgt: number, f: Fac) => {
  const r = rng(f.seed ?? Math.round(Math.abs(x) * 97 + 5)), body = [[x, 0], [x + wid, 0], [x + wid, hgt], [x, hgt]];
  w.poly(body, f.wall, 3);
  w.clip(body, () => {
    const fh = hgt / f.floors, cw = wid / f.cols;
    for (let fl = 0; fl < f.floors; fl++) for (let c = 0; c < f.cols; c++) {
      const cx = x + cw * (c + 0.5), y0 = fl * fh + fh * 0.3, ww = cw * 0.5, wh = fh * 0.45;
      if (fl === 0 && f.door === c) { w.rect(cx - 0.45, 0, 0.9, 2.05, "#6a3e2a", 2.5); w.ell(cx + 0.28, 1.0, 0.05, 0.05, "#e8c45a", 1); continue; }
      if (fl === 0 && f.garage && c === 0) { w.rect(cx - cw * 0.42, 0, cw * 0.84, 2.3, "#d8d2c4", 2.5); for (let k = 1; k < 6; k++) w.line([[cx - cw * 0.42, k * 0.38], [cx + cw * 0.42, k * 0.38]], 1.5, "rgba(0,0,0,0.25)"); continue; }
      const lit = r() < (f.lit ?? 0);
      w.rect(cx - ww / 2, y0, ww, wh, lit ? "#ffd27a" : "#3e4c6e", 2.5);
      w.line([[cx, y0], [cx, y0 + wh]], 1.6, "#efe6d6"); w.rect(cx - ww / 2 - 0.08, y0 - 0.1, ww + 0.16, 0.1, "rgba(255,255,255,0.4)", 1.5);
    }
    w.rect(x, 0, wid, 0.35, "rgba(40,30,25,0.25)", 0);
    const g = w.g.createLinearGradient(x, 0, x + wid, 0); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(0.8, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(30,15,40,0.3)"); w.rect(x, 0, wid, hgt, g, 0);
    if (f.dark) w.rect(x, 0, wid, hgt + 5, `rgba(16,14,40,${f.dark})`, 0);
  });
  w.poly([[x - 0.4, hgt], [x + wid + 0.4, hgt], [x + wid / 2, hgt + wid * 0.36]], f.roofCol ?? "#a8483a", 3);
  if (f.dark) w.poly([[x - 0.4, hgt], [x + wid + 0.4, hgt], [x + wid / 2, hgt + wid * 0.36]], `rgba(16,14,40,${f.dark})`, 0);
};
export const tree = (w: WP, x: number, h: number, col = "#5c8a3c", seed = 1) => {
  const r = rng(seed * 31 + 7);
  w.poly([[x - h * 0.04, 0], [x + h * 0.04, 0], [x + h * 0.025, h * 0.55], [x - h * 0.025, h * 0.55]], "#6a4a30", 2.5);
  const blobs = [[0, 0.62, 0.3], [-0.18, 0.5, 0.22], [0.2, 0.52, 0.22], [0.05, 0.8, 0.22], [-0.1, 0.72, 0.2]];
  for (const [bx, by, br] of blobs) w.ell(x + bx * h + (r() - 0.5) * 0.05 * h, by * h, br * h, br * h * 0.92, col, 2.5);
  for (const [bx, by, br] of blobs.slice(0, 3)) w.ell(x + bx * h - 0.04 * h, by * h - 0.05 * h, br * h * 0.55, br * h * 0.45, "rgba(255,255,220,0.13)", 0);
};
const hills = (w: WP, x0: number, x1: number, h: number, col: string, seed: number) => {
  const r = rng(seed), pts: number[][] = [[x0, -5]];
  for (let i = 0; i <= 40; i++) { const x = x0 + ((x1 - x0) * i) / 40; pts.push([x, h * (0.55 + 0.25 * Math.sin(i * 0.7 + seed) + 0.2 * r())]); }
  pts.push([x1, -5]); w.poly(pts, col, 3);
};

// ---------------- garagem ----------------
const hammer = (w: WP, x: number, y: number) => { w.line([[x, y], [x, y - 0.32]], 5, "#8a5a34"); w.rect(x - 0.09, y - 0.02, 0.18, 0.07, "#5a5f68", 1.5); };
const saw = (w: WP, x: number, y: number) => { w.poly([[x, y], [x + 0.5, y - 0.05], [x + 0.5, y - 0.16], [x, y - 0.12]], "#b9c0c8", 1.5); w.rect(x - 0.14, y - 0.14, 0.15, 0.16, "#c0402c", 1.5); };
const wrenchW = (w: WP, x: number, y: number, rot: number) => { const dx = Math.sin(rot) * 0.3, dy = -Math.cos(rot) * 0.3; w.line([[x, y], [x + dx, y + dy]], 4.5, "#a9b0ba"); w.ell(x, y, 0.045, 0.045, "#a9b0ba", 1.2); };
const can = (w: WP, x: number, y: number, col: string) => { w.rect(x - 0.1, y, 0.2, 0.24, col, 1.8); w.rect(x - 0.1, y + 0.15, 0.2, 0.05, "#efe6d6", 0); };
const box = (w: WP, x: number, y: number, bw: number, bh: number) => { w.rect(x, y, bw, bh, "#b98a52", 2); w.line([[x, y + bh * 0.7], [x + bw, y + bh * 0.7]], 1.2, "rgba(0,0,0,0.3)"); };
export const garageWall = (w: WP, night: boolean) => {
  w.rect(-7, 0, 14, 4.2, "#7c7a8a", 3);
  for (let y = 0.3; y < 4.2; y += 0.3) { w.line([[-7, y], [7, y]], 1, "rgba(30,26,40,0.25)"); for (let x = -7 + ((y * 10) % 2 ? 0.25 : 0); x < 7; x += 0.5) w.line([[x, y - 0.3], [x, y]], 0.8, "rgba(30,26,40,0.2)"); }
  // janela com a lua
  w.rect(-4.3, 2.2, 1.4, 1.1, night ? "#1d2a5a" : "#9ac2e8", 3);
  if (night) { w.ell(-3.4, 2.95, 0.16, 0.16, "#fff6d8", 1.5); for (const [sx, sy] of [[-4.0, 3.1], [-3.8, 2.5], [-3.1, 2.4], [-4.1, 2.6]]) w.ell(sx, sy, 0.02, 0.02, "#fff", 0); }
  w.line([[-3.6, 2.2], [-3.6, 3.3]], 2.5, "#e9e2d0"); w.line([[-4.3, 2.75], [-2.9, 2.75]], 2.5, "#e9e2d0");
  // painel de ferramentas
  w.rect(-1.9, 1.35, 2.6, 1.3, "#c9a46a", 2.5);
  for (let x = -1.8; x < 0.7; x += 0.13) for (let y = 1.45; y < 2.6; y += 0.13) w.ell(x, y, 0.012, 0.012, "rgba(60,40,20,0.5)", 0);
  hammer(w, -1.6, 2.5); saw(w, -1.25, 2.45); wrenchW(w, -0.55, 2.45, 0.2); wrenchW(w, -0.35, 2.45, -0.1); hammer(w, 0.0, 2.5); w.ell(0.35, 2.15, 0.18, 0.18, null, 4); w.line([[0.35, 1.97], [0.35, 1.6]], 3, "#e2453c");
  // bancada
  w.rect(-2.4, 0.85, 3.6, 0.12, "#8a5a34", 2.5); w.rect(-2.3, 0, 0.1, 0.85, "#6a4426", 2); w.rect(1.0, 0, 0.1, 0.85, "#6a4426", 2);
  w.rect(-2.3, 0.3, 3.4, 0.07, "#6a4426", 2); can(w, -2.0, 0.97, "#3f6fb5"); can(w, -1.75, 0.97, "#d9b24a"); box(w, 0.4, 0.97, 0.6, 0.35); box(w, -1.0, 0.37, 0.8, 0.45);
  // prateleiras à direita + porta para a casa
  for (const y of [1.2, 2.0, 2.8]) { w.rect(3.4, y, 2.4, 0.07, "#8a5a34", 2); box(w, 3.5, y + 0.07, 0.6, 0.4); can(w, 4.5, y + 0.07, "#c25a7a"); can(w, 4.8, y + 0.07, "#5d7a3a"); box(w, 5.0, y + 0.07, 0.7, 0.3); }
  w.rect(1.7, 0, 1.15, 2.15, "#2a2030", 3); // vão da porta (a folha é desenhada por fora)
  w.rect(1.6, 2.15, 1.35, 0.1, "#efe6d6", 2);
  // bicicleta velha e pneus no canto esquerdo
  tire(w, -5.3, 0.35, 0.35); tire(w, -5.3, 0.9, 0.35); tire(w, -5.3, 1.45, 0.35);
  w.ell(-6.2, 0.4, 0.38, 0.38, null, 2.5); w.ell(-6.2, 0.4, 0.38, 0.38, null, 2.5);
};

// ---------------- locais ----------------
const cache = new Map<string, Loc>();
export const loc = (id: string, v = ""): Loc => { const k = id + "|" + v; let L = cache.get(k); if (!L) { L = build(id, v, k); cache.set(k, L); } return L; };
const build = (id: string, v: string, K: string): Loc => {
  if (id === "junk") {
    const grey = v === "rain";
    const far = grey ? "#8a8494" : "#b4708a", mid = grey ? "#6e6878" : "#8a5a6a", near = grey ? "#5e5660" : "#7a5048", nn = grey ? "#4e464e" : "#6a4038";
    return {
      sky: grey ? ["#5a5a6e", "#a9a2a6"] : ["#e9864e", "#ffd99a"],
      ground: { near: grey ? "#4a4248" : "#6a4a3a", far: grey ? "#8a8088" : "#c4876a", kind: "rubble", zFar: 300, seed: 4, xr: 30 },
      layers: [
        Lr(K + "h", 140, -140, 140, -2, 40, 4, (w) => { hills(w, -140, 140, 22, far, 3); for (let x = -120; x < 120; x += 9) w.rect(x, 0, 5 + (x % 3), 12 + ((x * 7) % 11), grey ? "#9a92a0" : "#c08096", 0); }, 2),
        Lr(K + "m", 60, -70, 70, -1, 26, 10, (w) => { mound(w, -70, -10, 14, mid, 11, 0.6); mound(w, 0, 60, 11, mid, 12, 0.6); crane(w, 22, 15, grey ? "#5a5462" : "#6a3e50"); }, 1),
        Lr(K + "n", 28, -34, 34, -1, 12, 24, (w) => { mound(w, -34, -6, 7, near, 21); mound(w, 6, 34, 6.5, near, 22); carHulk(w, -14, 3.2, 1.2, grey ? "#6a6f7a" : "#b0503a", 1); carHulk(w, 16, 3.6, 1.1, grey ? "#5a6070" : "#3f6fb5", -1); fence(w, -34, 34, 2.4); }),
        Lr(K + "s", 12, -14, 14, -1, 6, 50, (w) => { mound(w, -14, -3.5, 3.8, nn, 31); mound(w, 3.5, 14, 3.4, nn, 32); barrel(w, -4.5, 0, 1.2, grey ? "#6a6070" : "#c0602a"); tire(w, 4.8, 0.45, 0.5); fridge(w, 5.8, 0, 1.1, grey ? "#a8a6b0" : "#e9e2d0", 0.15); }),
        // montinho onde o robô está deitado
        Lr(K + "r", 4.6, -2.4, 2.4, -0.5, 1.4, 160, (w) => { mound(w, -2.4, 2.4, 0.7, grey ? "#6a6068" : "#9a5e44", 41, 1.2, 2.5); }),
        Lr(K + "q", 4.2, -1.6, 1.6, -0.5, 0.8, 200, (w) => { mound(w, -1.6, 1.6, 0.32, grey ? "#5a5258" : "#86503a", 43, 1.0, 2.5); tire(w, -0.75, 0.22, 0.17); }),
      ],
    };
  }
  if (id === "street") {
    return {
      sky: ["#4a5a9a", "#f2a070"],
      ground: { near: "#4a4652", far: "#9a8a8e", kind: "none", zFar: 260, seed: 9, xr: 25 },
      layers: [
        Lr(K + "h", 120, -120, 120, -2, 30, 4, (w) => hills(w, -120, 120, 14, "#7a6a9a", 5), 2),
        Lr(K + "b", 40, -40, 40, -1, 14, 14, (w) => { let x = -40; const r = rng(3); while (x < 40) { const wd = 7 + r() * 3; house(w, x, wd, 5 + r() * 2, { wall: ["#e6b08a", "#d9c8a0", "#a8c0b0", "#e0a0a0"][Math.floor(r() * 4)], floors: 2, cols: 3, lit: 0.5, door: 1, dark: 0.25 }); x += wd + 1.5; } }, 1),
        Lr(K + "f", 12, -10, 12, -0.2, 9, 60, (w) => { tree(w, -7.5, 5.5, "#4a7a4a", 2); house(w, -3.5, 8, 4.6, { wall: "#efcf94", floors: 2, cols: 3, lit: 0.6, door: 2, garage: true, roofCol: "#9a3e34", seed: 77, dark: 0.15 });
          tree(w, 7, 4.5, "#4f7f45", 5); w.rect(-10, 0, 22, 0.25, "#a69a96", 2); w.line([[9.5, 0], [9.5, 4.2]], 5, "#3a3640"); w.ell(9.5, 4.25, 0.25, 0.15, "#ffe6a0", 2); }),
      ],
    };
  }
  if (id === "garage") {
    return {
      sky: undefined, ground: { near: "#55515c", far: "#6e6a78", kind: "none", zFar: 9, seed: 5, xr: 8 },
      layers: [Lr(K + "w", 6, -7, 7, 0, 4.2, 150, (w) => garageWall(w, true))],
    };
  }
  if (id === "hall") {
    return {
      ground: { near: "#7a5038", far: "#a8744e", kind: "wood", zFar: 9, xr: 8 },
      layers: [Lr(K + "w", 5, -6, 6, 0, 4, 150, (w) => {
        w.rect(-6, 0, 12, 4, "#e8c9a0", 3); w.rect(-6, 0, 12, 0.18, "#b98a5a", 2);
        for (let x = -6; x < 6; x += 0.6) w.line([[x, 0.18], [x, 4]], 1, "rgba(160,110,70,0.15)");
        w.rect(-3.6, 1.4, 1.6, 1.3, "#e88a5a", 3); w.ell(-2.8, 2.2, 0.25, 0.25, "#ffe0a0", 0); w.line([[-2.8, 1.4], [-2.8, 2.7]], 2.5, "#efe6d6"); w.line([[-3.6, 2.05], [-2.0, 2.05]], 2.5, "#efe6d6");
        w.rect(0.5, 2.0, 0.6, 0.75, "#3f6fb5", 2.5); w.rect(0.6, 2.1, 0.4, 0.55, "#a8d0e8", 1.5); w.rect(1.3, 2.2, 0.5, 0.5, "#d9b24a", 2.5); w.rect(1.38, 2.28, 0.34, 0.34, "#f2e6c0", 1.5);
        w.rect(2.6, 0, 1.1, 2.3, "#f2f0ea", 3); w.line([[2.6, 1.5], [3.7, 1.5]], 2); w.line([[3.55, 1.6], [3.55, 1.9]], 4, "#8a8f98");
        w.rect(-5.2, 0, 0.5, 0.6, "#b0503a", 2.5); tree(w, -4.95, 1.4, "#4f8a45", 4);
      })],
    };
  }
  if (id === "fair") {
    return {
      ground: { near: "#9a6a42", far: "#c89a62", kind: "wood", zFar: 30, xr: 14 },
      layers: [Lr(K + "w", 14, -14, 14, 0, 9, 70, (w) => {
        w.rect(-14, 0, 28, 9, "#c9b48a", 3); for (let x = -14; x < 14; x += 1.5) w.line([[x, 0], [x, 9]], 1.2, "rgba(120,90,60,0.25)");
        for (let x = -12; x < 12; x += 1.1) w.poly([[x, 6.4], [x + 0.9, 6.4], [x + 0.45, 5.7]], ["#e2453c", "#3f6fb5", "#d9b24a", "#5d7a3a"][Math.round((x + 12) / 1.1) % 4], 1.5);
        w.line([[-12, 6.4], [12, 6.4]], 1.5); w.rect(-5, 2.6, 10, 0.1, "#8a6a4a", 0);
        for (let x = -11; x < 12; x += 5.5) { w.rect(x - 1.4, 0, 2.8, 0.85, "#3f6fb5", 2.5); w.rect(x - 1.3, 0.85, 2.6, 1.3, "#f2efe6", 2); w.line([[x - 0.9, 1.7], [x + 0.9, 1.7]], 3, "#e2453c"); w.line([[x - 0.9, 1.4], [x + 0.6, 1.4]], 2, "#8a8f98"); }
        for (let k = 0; k < 3; k++) w.rect(-14, 2.2 + k * 0.7, 28, 0.15, "rgba(110,80,50,0.35)", 0);
      })],
    };
  }
  if (id === "houseN") {
    return {
      sky: ["#0e1640", "#3a4a8a"],
      ground: { near: "#1e2a2a", far: "#3a4a52", kind: "grass", zFar: 200, seed: 3, xr: 20 },
      layers: [
        Lr(K + "s", 200, -200, 200, 10, 160, 2, (w) => { const r = rng(8); for (let i = 0; i < 260; i++) w.ell(-200 + r() * 400, 20 + r() * 140, 0.4 + r() * 0.5, 0.4 + r() * 0.5, "#ffffff", 0); w.ell(60, 110, 7, 7, "#fff6d8", 0); }),
        Lr(K + "h", 90, -90, 90, -2, 24, 5, (w) => hills(w, -90, 90, 10, "#1e2650", 7), 1),
        Lr(K + "f", 14, -12, 12, -0.2, 9, 60, (w) => { tree(w, -8, 5.5, "#24402e", 2); house(w, -4, 9, 4.6, { wall: "#c9a878", floors: 2, cols: 3, lit: 0.9, door: 2, garage: true, roofCol: "#5a2a2a", seed: 78, dark: 0.55 });
          w.rect(-3.5, 0.1, 2.1, 2.1, "#ffcf7a", 2.5); for (let k = 1; k < 5; k++) w.line([[-3.5, 0.1 + k * 0.42], [-1.4, 0.1 + k * 0.42]], 1.5, "rgba(120,70,20,0.35)"); tree(w, 8, 4.5, "#24402e", 5); }),
      ],
    };
  }
  throw new Error("loc " + id);
};
