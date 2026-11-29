// Cenários 2D pintados (pincel do motor do vídeo do Hitler: metros, y para cima, contorno de tinta):
// o castelo ao entardecer, o grande salão e o mar gelado do narval.
import { WP, Layer, Ground, rng } from "../../src/videos/hitler/engine";
import { mountains, tree } from "../../src/videos/hitler/paint";

export type Lugar = { layers: Layer[]; ground: Ground; sky?: [string, string] };
const Lr = (key: string, z: number, x0: number, x1: number, y0: number, y1: number, ppm: number, paint: (w: WP) => void, blur?: number): Layer => ({ key, z, x0, x1, y0, y1, ppm, paint, blur });

// estandarte medieval: vermelho com coroa dourada (sem símbolo político)
export const estandarte = (w: WP, cx: number, top: number, bw: number, bh: number, cor = "#a8201e") => {
  w.poly([[cx - bw / 2, top], [cx + bw / 2, top], [cx + bw / 2, top - bh], [cx, top - bh - bw * 0.3], [cx - bw / 2, top - bh]], cor, 2.5);
  w.line([[cx - bw / 2 + 0.07 * bw, top - 0.05], [cx - bw / 2 + 0.07 * bw, top - bh]], 2, "rgba(0,0,0,0.25)");
  w.line([[cx - bw / 2, top - 0.08 * bh], [cx + bw / 2, top - 0.08 * bh]], 3, "#e0b23e");
  const cy = top - bh * 0.42, s = bw * 0.3;
  w.poly([[cx - s, cy - s * 0.5], [cx - s, cy + s * 0.35], [cx - s * 0.5, cy], [cx, cy + s * 0.6], [cx + s * 0.5, cy], [cx + s, cy + s * 0.35], [cx + s, cy - s * 0.5]], "#e8b83a", 2);
};
const ameias = (w: WP, x0: number, x1: number, y: number, col: string, m = 0.9) => { for (let x = x0; x < x1 - 0.1; x += m * 2) w.rect(x, y, m, m * 0.9, col, 2.5); };
const torre = (w: WP, cx: number, wid: number, h: number, col: string, teto: string, flag = 0) => {
  w.rect(cx - wid / 2, 0, wid, h, w.vgrad(0, h, col, "#d9cbb2"), 3);
  for (let y = 1.2; y < h - 1; y += 1.1) for (let x = cx - wid / 2 + ((y * 1.7) % 1); x < cx + wid / 2 - 0.3; x += 1.4) w.line([[x, y], [x + 0.9, y]], 1.2, "rgba(60,45,40,0.25)");
  for (let k = 0; k < 2; k++) { const wy = h * (0.45 + k * 0.25); w.rect(cx - 0.35, wy, 0.7, 1.2, "#ffcf6e", 2.5); w.ell(cx, wy + 1.2, 0.35, 0.3, "#ffcf6e", 2.5, 0, Math.PI); }
  w.poly([[cx - wid / 2 - 0.5, h], [cx + wid / 2 + 0.5, h], [cx, h + wid * 1.3]], teto, 3);
  w.line([[cx - wid * 0.2, h + 0.3], [cx - wid * 0.05, h + wid * 1.1]], 2, "rgba(255,255,255,0.18)");
  if (flag) { const ty = h + wid * 1.3; w.line([[cx, ty], [cx, ty + 2.2]], 2.5); w.poly([[cx, ty + 2.2], [cx + 2.2 * flag, ty + 1.9], [cx, ty + 1.5]], "#b8282a", 2); }
};

const cache = new Map<string, Lugar>();
export const lugar = (id: string): Lugar => { let L = cache.get(id); if (!L) { L = construir(id); cache.set(id, L); } return L; };

const construir = (id: string): Lugar => {
  switch (id) {
    case "castelo": return {
      sky: ["#3b4d86", "#f3b58a"],
      ground: { near: "#4e6a32", far: "#8a9a5a", kind: "grass", zFar: 300, seed: 3 },
      layers: [
        Lr("c_mont", 320, -420, 420, -2, 120, 3, (w) => { mountains(w, -420, 420, 0, 95, "#6a6a9a", 5); }, 1.5),
        Lr("c_colina", 140, -160, 160, -2, 26, 8, (w) => {
          const r = rng(4), pts: number[][] = [[-160, -2]]; for (let i = 0; i <= 40; i++) pts.push([-160 + i * 8, 10 + 9 * Math.sin(i * 0.5) + r() * 3]); pts.push([160, -2]);
          w.poly(pts, w.vgrad(0, 22, "#5a7046", "#a0a46a"), 3);
          for (let i = 0; i < 26; i++) tree(w, -150 + i * 12 + r() * 6, 7 + r() * 4, "#4a6a36", i, 4 + r() * 6);
        }, 0.6),
        Lr("c_castelo", 62, -34, 34, -1, 40, 22, (w) => {
          const pedra = "#b8a78e";
          w.poly([[-34, -1], [34, -1], [30, 3], [-30, 3]], "#6e7a48", 3);                       // morro do castelo
          w.rect(-22, 3, 44, 12, w.vgrad(3, 15, "#9a8a74", pedra), 3); ameias(w, -22, 22, 15, pedra);
          for (let y = 4.2; y < 14.5; y += 1.1) for (let x = -21.6 + ((y * 1.3) % 1.2); x < 21.5; x += 1.6) w.line([[x, y], [x + 1.1, y]], 1.2, "rgba(60,45,40,0.22)");
          w.rect(-3.2, 3, 6.4, 7.5, "#3a2a20", 3); w.ell(0, 10.5, 3.2, 2.4, "#3a2a20", 3, 0, Math.PI);   // portão
          for (let x = -2.6; x <= 2.6; x += 0.8) w.line([[x, 3.1], [x, 11.8]], 2.2, "#1e1814");
          for (let y = 4; y < 11; y += 1.4) w.line([[-3, y], [3, y]], 2, "#1e1814");
          w.rect(-11, 3, 22, 22, w.vgrad(3, 25, "#a8987e", "#e0d0b2"), 3); ameias(w, -11, 11, 25, "#d8c8aa");        // torre de menagem
          for (const x of [-6, 0, 6]) { w.rect(x - 0.5, 17, 1, 2.2, "#ffcf6e", 2.5); w.ell(x, 19.2, 0.5, 0.45, "#ffcf6e", 2.5, 0, Math.PI); }
          estandarte(w, -6.5, 24.2, 2.2, 6); estandarte(w, 6.5, 24.2, 2.2, 6);
          torre(w, -24, 6, 20, "#a89880", "#5a3a66", -1); torre(w, 24, 6, 20, "#a89880", "#5a3a66", 1); torre(w, -13, 4.5, 30, "#b0a088", "#6a3a70", 1); torre(w, 13, 4.5, 30, "#b0a088", "#6a3a70", 1);
        }),
        Lr("c_arv", 30, -40, 40, -1, 10, 30, (w) => { const r = rng(9); for (let i = 0; i < 9; i++) { const x = -38 + i * 9 + r() * 3; if (Math.abs(x) > 8) tree(w, x, 6 + r() * 3, "#3e5e2c", i + 40); } }),
        Lr("c_frente", 6, -14, 14, -1, 3.5, 60, (w) => { const r = rng(2); for (let i = 0; i < 70; i++) { const x = -14 + r() * 28, h = 0.4 + r() * 0.9; w.line([[x, -1], [x + (r() - 0.5) * 0.4, h]], 3, i % 2 ? "#2e4a22" : "#4a6a30"); } }, 5),
      ],
    };
    case "salao": return {
      ground: { near: "#5a4c44", far: "#7a6a5e", kind: "stone", zFar: 13, xr: 14, seed: 5 },
      layers: [
        Lr("s_parede", 13, -14, 14, -1, 11, 70, (w) => {
          w.rect(-14, -1, 28, 12, w.vgrad(-1, 11, "#7e6e64", "#4a3e44"), 0);
          for (let y = -1; y < 11; y += 0.5) { w.line([[-14, y], [14, y]], 1.6, "rgba(30,22,26,0.45)"); for (let x = -14 + ((y * 2) % 2) * 0.55; x < 14; x += 1.1) w.line([[x, y], [x, y + 0.5]], 1.4, "rgba(30,22,26,0.35)"); }
          const r = rng(6); for (let i = 0; i < 160; i++) w.rect(-14 + r() * 28, -1 + r() * 12, 1, 0.48, `rgba(${r() > 0.5 ? "255,240,220" : "20,12,16"},0.06)`, 0);
          for (const cx of [-4.5, 4.5]) { // janelas góticas com céu do fim de tarde
            const pts: number[][] = [[cx - 0.9, 2.6], [cx + 0.9, 2.6], [cx + 0.9, 5.6]]; for (let k = 0; k <= 12; k++) { const a = (k / 12) * Math.PI; pts.push([cx + 0.9 * Math.cos(a), 5.6 + 1.1 * Math.sin(a)]); } pts.push([cx - 0.9, 5.6]);
            w.poly(pts.map((p) => [p[0] + (p[0] - cx) * 0.25, p[1] + (p[1] - 4.5) * 0.12]), "#3a2e30", 3);
            w.poly(pts, w.vgrad(2.6, 6.7, "#f2c08a", "#5a78b8"), 3);
            w.line([[cx, 2.6], [cx, 6.7]], 3.5, "#2a2224"); w.line([[cx - 0.9, 4.4], [cx + 0.9, 4.4]], 3.5, "#2a2224");
            w.rect(cx - 1.25, 2.35, 2.5, 0.25, "#9a8a7a", 2.5);
          }
          estandarte(w, -8.6, 8.2, 1.8, 5.2); estandarte(w, 0, 9.0, 2.2, 6.2); estandarte(w, 8.6, 8.2, 1.8, 5.2);
          for (const x of [-2.4, 2.4, -6.7, 6.7]) { w.rect(x - 0.08, 3.6, 0.16, 0.7, "#2a2028", 2); w.poly([[x - 0.2, 4.3], [x + 0.2, 4.3], [x + 0.1, 4.6], [x - 0.1, 4.6]], "#5a3a22", 2); }
          w.rect(-14, -1, 28, 2.4, w.vgrad(-1, 1.4, "rgba(10,6,10,0.5)", "rgba(0,0,0,0)"), 0);
        }),
        Lr("s_colE", 11, -8.6, -6.4, -1, 11, 80, (w) => colunas(w, -7.5)), Lr("s_colD", 11, 6.4, 8.6, -1, 11, 80, (w) => colunas(w, 7.5)),
        Lr("s_trono", 10.2, -0.5, 1.5, -0.1, 2.9, 160, (w) => {
          const cx = 0.5; w.poly([[cx - 0.85, 0], [cx + 0.85, 0], [cx + 0.85, 2.0], [cx, 2.75], [cx - 0.85, 2.0]], w.vgrad(0, 2.75, "#8a5a1e", "#f0c24e"), 3.5);
          w.poly([[cx - 0.62, 0.4], [cx + 0.62, 0.4], [cx + 0.62, 1.9], [cx, 2.45], [cx - 0.62, 1.9]], w.vgrad(0.4, 2.4, "#5a0e18", "#a01c2c"), 3);
          w.ell(cx, 2.4, 0.13, 0.13, "#ffe07a", 2.5);
        }),
      ],
    };
    case "mar": return {
      sky: ["#4a78c0", "#e6f0f6"],
      ground: { near: "#0e2a52", far: "#3a7ab0", kind: "none", zFar: 400 },
      layers: [
        Lr("m_gelo", 220, -300, 300, -2, 40, 4, (w) => { const r = rng(7); for (let i = 0; i < 9; i++) { const x = -280 + i * 66 + r() * 20, h = 8 + r() * 22, wd = 30 + r() * 30;
          w.poly([[x, -2], [x + wd * 0.2, h], [x + wd * 0.55, h * 0.8], [x + wd * 0.7, h * 1.05], [x + wd, -2]], w.vgrad(-2, h, "#a8c8e0", "#ffffff"), 3); } }, 0.8),
        Lr("m_bloco", 70, -60, 60, -1, 6, 14, (w) => { for (const [x, wd, h] of [[-48, 18, 3.2], [30, 22, 4], [52, 10, 2.2]]) w.poly([[x, -1], [x + 1, h], [x + wd - 2, h - 0.4], [x + wd, -1]], w.vgrad(-1, h, "#b8d4e8", "#f6fbff"), 3); }),
      ],
    };
  }
  throw new Error("lugar " + id);
};
const colunas = (w: WP, cx: number) => {
  w.rect(cx - 0.7, -1, 1.4, 12, w.vgrad(0, 11, "#6a5e58", "#9a8c80"), 3);
  w.rect(cx - 0.7, -1, 0.35, 12, "rgba(255,230,200,0.14)", 0); w.rect(cx + 0.3, -1, 0.4, 12, "rgba(20,10,20,0.3)", 0);
  for (let y = 0; y < 11; y += 0.8) w.line([[cx - 0.7, y], [cx + 0.7, y]], 1.4, "rgba(30,20,26,0.35)");
  w.rect(cx - 0.95, -1, 1.9, 1.3, "#7a6c62", 3);
};
