// Cenários da "Dancing Plague of 1518" (Estrasburgo), pintados com o pincel do motor 2.5D (metros, y para cima).
// Novos: cidade (panorama com a catedral), rua enxaimel, praça do mercado (com palco), câmara do conselho,
// estrada da montanha, capela de São Vito, campo de centeio, vazio escuro. Reaproveitados do vídeo do Hitler:
// vila com igreja (austria), campo cinza (field), biblioteca (library), casa (home), salão de madeira (hall).
import type { WP, Layer, Ground } from "../../medieval2d/src/engine";
import { rng } from "../../medieval2d/src/engine";
import { loc as locHitler, mountains, tree } from "../../src/videos/hitler/paint";
import { estandarte } from "../../medieval3d/src/lugares";

export type Lugar = { layers: Layer[]; ground: Ground; sky?: [string, string]; interior?: boolean };
const Lr = (key: string, z: number, x0: number, x1: number, y0: number, y1: number, ppm: number, paint: (w: WP) => void, blur?: number): Layer => ({ key, z, x0, x1, y0, y1, ppm, paint, blur });

// casa enxaimel: reboco claro, madeira escura (pilares, vigas, mãos-francesas em X), telhado íngreme
const REBOCO = ["#efe3c8", "#e8d6b0", "#f2e8d4", "#e6cfa6", "#ddd0b8", "#f0d9b8"], MADEIRA = "#4a3020", TELHA = ["#9a4a32", "#8a3e2c", "#a8583a", "#7a4a3a"];
export const enxaimel = (w: WP, x: number, wid: number, hgt: number, seed: number, o: { luz?: number; noite?: boolean; porta?: boolean } = {}) => {
  const r = rng(seed * 13 + 7), cor = REBOCO[Math.floor(r() * REBOCO.length)], pisos = Math.max(2, Math.round(hgt / 2.8)), fh = hgt / pisos;
  w.rect(x, 0, wid, hgt, o.noite ? "#4a4458" : cor, 3);
  w.clip([[x, 0], [x + wid, 0], [x + wid, hgt], [x, hgt]], () => {
    const cols = Math.max(2, Math.round(wid / 1.3)), cw = wid / cols;
    for (let p = 0; p < pisos; p++) {
      const y0 = p * fh; w.line([[x, y0 + 0.1], [x + wid, y0 + 0.1]], 5, MADEIRA); w.line([[x, y0 + fh * 0.45], [x + wid, y0 + fh * 0.45]], 3, MADEIRA);
      for (let c = 0; c <= cols; c++) w.line([[x + c * cw, y0], [x + c * cw, y0 + fh]], 4.5, MADEIRA);
      for (let c = 0; c < cols; c++) {
        const cx = x + (c + 0.5) * cw, jan = (c + p + seed) % 2 === 0 && !(p === 0 && o.porta && c === Math.floor(cols / 2));
        if (jan) { const lit = r() < (o.luz ?? 0); w.rect(cx - cw * 0.26, y0 + fh * 0.5, cw * 0.52, fh * 0.36, lit ? "#ffcf6e" : o.noite ? "#1a1a2a" : "#3e4a5a", 2.5); w.line([[cx, y0 + fh * 0.5], [cx, y0 + fh * 0.86]], 2, MADEIRA);
          if (!lit && !o.noite) w.poly([[cx - cw * 0.26, y0 + fh * 0.86], [cx - cw * 0.05, y0 + fh * 0.86], [cx - cw * 0.26, y0 + fh * 0.62]], "rgba(255,255,255,0.18)", 0); }
        else { w.line([[cx - cw / 2, y0 + fh * 0.45], [cx + cw / 2, y0 + fh * 0.95]], 3.5, MADEIRA); w.line([[cx + cw / 2, y0 + fh * 0.45], [cx - cw / 2, y0 + fh * 0.95]], 3.5, MADEIRA); }
      }
    }
    if (o.porta) { const cx = x + (Math.floor(cols / 2) + 0.5) * cw; w.rect(cx - 0.55, 0, 1.1, 2.1, "#5a3a24", 2.5); w.ell(cx, 2.1, 0.55, 0.35, "#5a3a24", 2.5, 0, Math.PI); w.ell(cx + 0.35, 1.0, 0.05, 0.05, "#c9a24a", 1); }
    if (o.noite) w.rect(x, 0, wid, hgt, "rgba(16,12,30,0.35)", 0);
  });
  w.rect(x, 0, wid, hgt, null, 3);
  const tc = TELHA[Math.floor(r() * TELHA.length)];
  w.poly([[x - 0.35, hgt], [x + wid + 0.35, hgt], [x + wid / 2, hgt + wid * 0.75]], o.noite ? "#3a2a34" : tc, 3);
  for (let k = 1; k < 6; k++) { const yy = hgt + (wid * 0.75 * k) / 6, hw = (wid / 2 + 0.35) * (1 - k / 6); w.line([[x + wid / 2 - hw, yy], [x + wid / 2 + hw, yy]], 1.5, "rgba(0,0,0,0.22)"); }
  if (r() < 0.6) { const dx = x + wid / 2 + (r() - 0.5) * wid * 0.3; w.rect(dx - 0.3, hgt + wid * 0.3, 0.6, 1.0, "#e4d6bc", 2.5); w.ell(dx, hgt + wid * 0.48, 0.18, 0.22, o.noite ? "#ffcf6e" : "#3e4a5a", 2); }
};
const fileira = (w: WP, x0: number, x1: number, seed: number, o: { hmin?: number; hmax?: number; luz?: number; noite?: boolean; vao?: [number, number]; porta?: number } = {}) => {
  const r = rng(seed); let x = x0, i = 0;
  while (x < x1) { const wid = 4.2 + r() * 2.6, h = (o.hmin ?? 6) + r() * ((o.hmax ?? 10) - (o.hmin ?? 6)); if (o.vao && x + wid > o.vao[0] && x < o.vao[1]) { x = o.vao[1] + 0.2; continue; }
    enxaimel(w, x, wid, h, seed * 31 + i, { luz: o.luz, noite: o.noite, porta: o.porta !== undefined ? i === o.porta : r() < 0.5 }); x += wid + 0.15; i++; }
};
// a catedral de Estrasburgo: arenito rosado, rosácea, uma torre só com a flecha alta
export const catedral = (w: WP, cx: number, s: number, noite = false) => {
  const c = noite ? "#5a4458" : "#c48a78", c2 = noite ? "#4a3a4c" : "#a8705e";
  w.rect(cx - 9 * s, 0, 18 * s, 26 * s, w.vgrad(0, 26 * s, c2, c), 3);
  for (let k = -3; k <= 3; k++) w.line([[cx + k * 2.4 * s, 0], [cx + k * 2.4 * s, 26 * s]], 1.6, "rgba(60,20,20,0.3)");
  w.ell(cx, 17 * s, 3.2 * s, 3.2 * s, noite ? "#ffcf6e" : "#6a3a5a", 3); for (let k = 0; k < 8; k++) { const a = (k / 8) * Math.PI * 2; w.line([[cx, 17 * s], [cx + Math.cos(a) * 3.1 * s, 17 * s + Math.sin(a) * 3.1 * s]], 2, c2); }
  for (const k of [-1, 1]) { w.rect(cx + k * 5 * s - 0.9 * s, 0, 1.8 * s, 6 * s, "#3a2a2a", 2.5); w.ell(cx + k * 5 * s, 6 * s, 0.9 * s, 1.2 * s, "#3a2a2a", 2.5, 0, Math.PI); }
  w.rect(cx - 1.6 * s, 0, 3.2 * s, 8 * s, "#3a2a2a", 2.5); w.ell(cx, 8 * s, 1.6 * s, 2 * s, "#3a2a2a", 2.5, 0, Math.PI);
  w.rect(cx - 9 * s, 26 * s, 7 * s, 14 * s, c, 3); w.rect(cx + 2 * s, 26 * s, 7 * s, 6 * s, c, 3);                 // torre norte (a da flecha) e o toco da sul
  w.poly([[cx - 8.6 * s, 40 * s], [cx - 2.4 * s, 40 * s], [cx - 5.5 * s, 66 * s]], c, 3);
  for (let k = 1; k < 8; k++) { const y = 40 * s + k * 3.2 * s, hw = 3.1 * s * (1 - k / 8.1); w.line([[cx - 5.5 * s - hw, y], [cx - 5.5 * s + hw, y]], 1.6, "rgba(60,20,20,0.35)"); }
  w.line([[cx - 5.5 * s, 66 * s], [cx - 5.5 * s, 68 * s]], 2.5); w.line([[cx - 6.3 * s, 67.2 * s], [cx - 4.7 * s, 67.2 * s]], 2.5);
};
const brasao = (w: WP, cx: number, cy: number, r: number) => { w.poly([[cx - r, cy + r], [cx + r, cy + r], [cx + r, cy - 0.2 * r], [cx, cy - r * 1.2], [cx - r, cy - 0.2 * r]], "#f4efe6", 2.5); w.poly([[cx - r, cy + r * 0.6], [cx - r * 0.6, cy + r], [cx + r, cy - 0.5 * r], [cx + r * 0.55, cy - 0.85 * r]], "#c02a2a", 0); w.poly([[cx - r, cy + r], [cx + r, cy + r], [cx + r, cy - 0.2 * r], [cx, cy - r * 1.2], [cx - r, cy - 0.2 * r]], null, 2.5); };
const pinheiro = (w: WP, x: number, h: number, cor = "#2e4a34") => { w.rect(x - h * 0.03, 0, h * 0.06, h * 0.25, "#4a3424", 2); for (let k = 0; k < 3; k++) w.poly([[x - h * (0.32 - k * 0.07), h * (0.2 + k * 0.22)], [x + h * (0.32 - k * 0.07), h * (0.2 + k * 0.22)], [x, h * (0.55 + k * 0.22)]], cor, 2.5); };

const cache = new Map<string, Lugar>();
export const lugar = (id: string, v = ""): Lugar => { const k = id + "|" + v; let L = cache.get(k); if (!L) { L = construir(id, v, k); cache.set(k, L); } return L; };
const tem = (v: string, s: string) => v.split(",").includes(s);

const construir = (id: string, v: string, K: string): Lugar => {
  const noite = tem(v, "noite"), tarde = tem(v, "tarde"), calor = tem(v, "calor");
  const ceu: [string, string] = noite ? ["#0a0e22", "#2a2a48"] : tarde ? ["#4a4a86", "#f2a878"] : calor ? ["#5aa0e6", "#f6e6b0"] : ["#6aa0d8", "#e2ecf0"];
  switch (id) {
    case "cidade": return { sky: ceu, ground: { near: noite ? "#2a3424" : "#6a8a44", far: noite ? "#3a4a3a" : "#9aaa6a", kind: "grass", zFar: 200 },
      layers: [
        Lr(K + "m", 320, -420, 420, -2, 110, 3, (w) => mountains(w, -420, 420, 0, 70, noite ? "#2a2a44" : "#6a7aa0", 8, false), 1.5),
        Lr(K + "c", 120, -140, 140, -2, 60, 10, (w) => { fileira(w, -140, 140, 3, { hmin: 7, hmax: 12, luz: noite ? 0.6 : 0, noite, vao: [-16, 16] }); catedral(w, 0, 0.85, noite);
          w.rect(-140, 0, 280, 3.5, noite ? "#3a3448" : "#9a8a7a", 3); for (let x = -140; x < 140; x += 2.4) w.rect(x, 3.5, 1.2, 1.0, noite ? "#3a3448" : "#9a8a7a", 2); }, 0.6),
        Lr(K + "r", 50, -90, 90, -2, 3, 12, (w) => { w.rect(-90, -2, 180, 3.4, noite ? "#1a2240" : "#5a86b8", 0); for (let k = 0; k < 40; k++) w.line([[-90 + k * 4.6, 0.3 + (k % 3) * 0.6], [-88 + k * 4.6, 0.3 + (k % 3) * 0.6]], 2.5, noite ? "rgba(255,210,120,0.5)" : "rgba(255,255,255,0.5)"); }),
        Lr(K + "f", 28, -40, 40, -1, 16, 40, (w) => fileira(w, -40, 40, 9, { hmin: 6, hmax: 9, luz: noite ? 0.7 : 0, noite })),
      ] };
    case "rua": return { sky: ceu, ground: { near: noite ? "#3a3640" : "#8a7e6e", far: noite ? "#4a4650" : "#a89a86", kind: "cobble", zFar: 14, xr: 12 },
      layers: [
        Lr(K + "fundo", 40, -40, 40, -1, 50, 20, (w) => { catedral(w, 6, 0.75, noite); }, 1),
        Lr(K + "b", 14, -16, 16, -1, 16, 70, (w) => fileira(w, -16, 16, 21, { hmin: 7, hmax: 10, luz: noite ? 0.6 : 0, noite, porta: 3 })),
        Lr(K + "e", 5.5, -9, -3.2, -1, 14, 80, (w) => enxaimel(w, -9, 5.8, 11, 7, { noite, luz: noite ? 0.5 : 0 }), 2),
      ] };
    case "praca": return { sky: ceu, ground: { near: noite ? "#3a3640" : "#9a8a72", far: noite ? "#4a4650" : "#b8a88e", kind: "cobble", zFar: 30, xr: 30 },
      layers: [
        Lr(K + "cat", 60, -40, 40, -1, 60, 14, (w) => catedral(w, -10, 0.85, noite), 0.8),
        Lr(K + "b", 26, -36, 36, -1, 18, 50, (w) => fileira(w, -36, 36, 33, { hmin: 7, hmax: 11, luz: noite ? 0.5 : 0, noite, vao: tem(v, "aberta") ? [-12, -4] : undefined })),
        Lr(K + "bancas", 18, -20, 20, -1, 4, 80, (w) => { for (const [x, c] of [[-15, "#b8323a"], [-9, "#e8c44a"], [10, "#3a6aa8"], [16, "#b8323a"]] as [number, string][]) { w.rect(x - 1.6, 0, 3.2, 1.0, "#8a5a34", 2.5); w.poly([[x - 1.9, 2.4], [x + 1.9, 2.4], [x + 1.6, 1.6], [x - 1.6, 1.6]], c, 2.5); for (const s of [-1, 1]) w.line([[x + s * 1.5, 1.0], [x + s * 1.5, 1.6]], 2.5, "#5a3a22"); for (let k = 0; k < 5; k++) w.ell(x - 1.1 + k * 0.55, 1.12, 0.2, 0.12, ["#d08a3e", "#c0283a", "#e8c44a", "#6a9a3a"][k % 4], 1.5); } }),
        ...(tem(v, "palco") ? [Lr(K + "palco", 11, -5, 5, -1, 5, 120, (w) => { w.rect(-4.5, 0, 9, 0.9, "#9a6a3e", 3); for (let x = -4.4; x < 4.5; x += 0.45) w.line([[x, 0.05], [x, 0.88]], 1.5, "rgba(40,20,8,0.35)");
          w.rect(-4.6, 0.85, 9.2, 0.12, "#b07a46", 2.5); for (const x of [-4.3, 4.3]) { w.rect(x - 0.08, 0.9, 0.16, 3.4, "#7a4a2a", 2.5); } w.rect(-4.4, 4.2, 8.8, 0.15, "#7a4a2a", 2.5);
          for (let k = 0; k < 9; k++) w.poly([[-4.2 + k, 4.2], [-3.7 + k, 4.2], [-3.95 + k, 3.75]], ["#c02a2a", "#f4efe6", "#3a6aa8"][k % 3], 1.5); })] : []),
      ] };
    case "camara": return { interior: true, ground: { near: "#5a3a2a", far: "#6a4a34", kind: "wood", zFar: 6, xr: 9 },
      layers: [
        Lr(K + "w", 6, -9, 9, -1, 7, 100, (w) => { w.rect(-9, -1, 18, 8, "#7a6a5e", 0); for (let y = -1; y < 7; y += 0.5) w.line([[-9, y], [9, y]], 1.4, "rgba(30,22,26,0.35)");
          for (const cx of [-5.5, 5.5]) { w.rect(cx - 0.8, 1.6, 1.6, 3.2, "#f2c08a", 3); w.ell(cx, 4.8, 0.8, 0.7, "#f2c08a", 3, 0, Math.PI); w.line([[cx, 1.6], [cx, 5.5]], 2.5, "#3a2a2a"); }
          for (const cx of [-2.2, 2.2]) { w.rect(cx - 0.75, 1.8, 1.5, 3.6, "#2a4a8a", 2.5); brasao(w, cx, 3.6, 0.5); }
          w.rect(-1.0, 4.0, 2.0, 2.2, "#c9a24a", 3); brasao(w, 0, 5.0, 0.7);
          w.rect(-9, -1, 18, 8, w.vgrad(7, 0, "rgba(20,10,10,0.45)", "rgba(0,0,0,0)"), 0); }),
        Lr(K + "t", 2.2, -4, 4, -1, 1.2, 200, (w) => { w.rect(-3.2, 0.72, 6.4, 0.1, "#6e4a2c", 2.5); w.rect(-3.1, 0, 6.2, 0.74, "#2a3a6a", 2.5); w.rect(-3.1, 0.55, 6.2, 0.06, "#c9a24a", 0);
          for (const x of [-2.2, -0.6, 1.0, 2.4]) { w.poly([[x - 0.25, 0.82], [x + 0.25, 0.82], [x + 0.3, 0.85], [x - 0.2, 0.85]], "#f3eee0", 1.5); } w.rect(0.4, 0.82, 0.05, 0.3, "#f4ecd8", 1.5); }),
      ] };
    case "estrada": return { sky: ceu, ground: { near: "#6a7a44", far: "#8a9a5a", kind: "grass", zFar: 200, seed: 4 },
      layers: [
        Lr(K + "m", 300, -400, 400, -2, 140, 3, (w) => { mountains(w, -400, 400, 0, 120, "#5a6a8a", 6); mountains(w, -360, 360, -2, 70, "#4e6a5a", 12, false); }, 1.5),
        Lr(K + "cap", 90, -80, 80, -2, 34, 10, (w) => { const pts: number[][] = [[-80, -2]]; for (let i = 0; i <= 32; i++) pts.push([-80 + i * 5, 8 + 14 * Math.exp(-(((i - 20) / 7) ** 2)) + 2 * Math.sin(i)]); pts.push([80, -2]); w.poly(pts, w.vgrad(0, 22, "#4e6a3e", "#7a9a5a"), 3);
          w.rect(19, 21, 5, 4, "#e4d8c0", 3); w.poly([[18.6, 25], [24.4, 25], [21.5, 28]], "#8a3e2c", 3); w.rect(22.5, 25, 1.2, 4.5, "#e4d8c0", 3); w.poly([[22.3, 29.5], [23.9, 29.5], [23.1, 31.5]], "#8a3e2c", 2.5); w.line([[23.1, 31.5], [23.1, 32.6]], 2); w.line([[22.6, 32.1], [23.6, 32.1]], 2);
          for (let i = 0; i < 30; i++) pinheiro(w, -78 + i * 5.3, 4 + (i % 4), "#2e4a34"); }, 0.5),
        Lr(K + "p", 26, -40, 40, -1, 14, 30, (w) => { for (let i = 0; i < 14; i++) { const x = -38 + i * 6 + (i % 2) * 1.5; if (Math.abs(x) > 4) pinheiro(w, x, 7 + (i % 3) * 2, i % 2 ? "#2a4430" : "#365a3a"); } }),
      ] };
    case "capela": return { interior: true, ground: { near: "#6a6058", far: "#7a7068", kind: "stone", zFar: 9, xr: 8 },
      layers: [
        Lr(K + "w", 9, -8, 8, -1, 10, 90, (w) => { w.rect(-8, -1, 16, 11, w.vgrad(-1, 10, "#8a7e72", "#4a4248"), 0); for (let y = -1; y < 10; y += 0.55) w.line([[-8, y], [8, y]], 1.4, "rgba(30,22,26,0.35)");
          const pts: number[][] = [[-1.3, 3.5], [1.3, 3.5], [1.3, 6.8]]; for (let k = 0; k <= 12; k++) { const a = (k / 12) * Math.PI; pts.push([1.3 * Math.cos(a), 6.8 + 1.5 * Math.sin(a)]); } pts.push([-1.3, 6.8]); w.poly(pts, "#2a2430", 3);
          const cores = ["#c02a2a", "#2a5ac0", "#e8c44a", "#3a9a4a", "#8a3aa8"]; for (let i = 0; i < 18; i++) { const x = -1.1 + (i % 4) * 0.6, y = 3.7 + Math.floor(i / 4) * 0.9; w.rect(x, y, 0.5, 0.8, cores[i % 5], 1.5); }
          w.rect(-3.0, 0, 6.0, 1.1, "#d8cfc0", 3); w.rect(-3.1, 1.05, 6.2, 0.15, "#c9a24a", 2.5); w.rect(-0.08, 1.2, 0.16, 1.3, "#c9a24a", 2); w.rect(-0.5, 2.1, 1.0, 0.14, "#c9a24a", 2);
          for (const x of [-2.4, -1.8, 1.8, 2.4]) { w.rect(x - 0.06, 1.2, 0.12, 0.5, "#f6efdc", 1.5); w.poly([[x - 0.04, 1.7], [x + 0.04, 1.7], [x, 1.85]], "#ffd25a", 1); }
          w.rect(4.6, 0, 1.4, 1.4, "#9a8c80", 3); w.ell(5.3, 2.75, 0.32, 0.36, "#d8cfc0", 2.5); w.poly([[4.75, 1.4], [5.85, 1.4], [5.65, 2.45], [4.95, 2.45]], "#c8bca8", 2.5); w.ell(5.3, 3.1, 0.45, 0.08, "#e8c44a", 2);
          w.text("S. VITVS", 5.3, 0.7, 0.22, "#3a2a2a"); }),
        Lr(K + "bancos", 3.0, -6, 6, -1, 1.2, 200, (w) => { for (const x of [-3.6, 3.6]) { w.rect(x - 2.2, 0, 4.4, 0.45, "#5a3a22", 2.5); w.rect(x - 2.2, 0.45, 4.4, 0.5, "#6a4428", 2.5); } }, 1.5),
      ] };
    case "centeio": return { sky: tem(v, "cinza") ? ["#5a5e66", "#aea89a"] : ceu, ground: { near: "#a88a4a", far: "#c8aa6a", kind: "grass", zFar: 200 },
      layers: [
        Lr(K + "h", 200, -300, 300, -2, 40, 4, (w) => mountains(w, -300, 300, 0, 26, "#6a7a6a", 3, false), 1.5),
        Lr(K + "f", 6, -10, 10, -1, 2.2, 110, (w) => { const r = rng(5); for (let i = 0; i < 230; i++) { const x = -10 + r() * 20, h = 1.0 + r() * 0.9, inc = (r() - 0.5) * 0.25; w.line([[x, -1], [x + inc, h]], 2.2, i % 3 ? "#c8a050" : "#a88038");
          w.ell(x + inc, h + 0.08, 0.035, 0.11, i % 3 ? "#d8b060" : "#b89048", 1.2); if (i % 7 === 0) w.poly([[x + inc - 0.01, h + 0.05], [x + inc + 0.03, h + 0.12], [x + inc + 0.01, h + 0.3]], "#1a1418", 1); } }),
      ] };
    case "vazio": return { interior: true, ground: { near: "#0c0a10", far: "#14101a", kind: "none", zFar: 20 }, layers: [] };
    // reaproveitados (pincel do vídeo do Hitler)
    case "vila": return locHitler("austria", "dusk") as any;
    case "campo": return locHitler("field", "grey") as any;
    case "medicos": return locHitler("library") as any;
    case "casa": return locHitler("home", noite ? "night" : "") as any;
    case "guilda": return locHitler("hall") as any;
  }
  throw new Error("lugar " + id);
};
export { estandarte, tree };
