// "The Poison Taster" em 2D: bonecos do motor do vídeo do Hitler (toon.ts com coroa, capuz, elmo e objetos medievais)
// sobre os cenários 2D pintados do teste medieval. Mesmo roteiro, voz (Kokoro, George) e tempos de palavra.
import { Cam, VW, VH, P, Act, drawAct, drawLayer, drawGround, drawSprite, Sprite, skyGrad, fire, glow, caption, bigText, stamp, post, tint, clamp, lerp, smooth, easeIn, hash, puff } from "./engine";
import { Outfit, FrontOpts } from "./toon";
import { dinT, soco } from "../../src/videos/dinamica";
import { lugar } from "../../medieval3d/src/lugares";
import PAL from "../../medieval3d/som/palavras.json";

export const OFF = 0.6, DUR = 30;
const cont: Record<string, number> = {}, TW: Record<string, number> = {};
for (const p of PAL as { w: string; s: number }[]) { const k = p.w.toLowerCase().replace(/[^a-z]/g, ""); const n = cont[k] ?? 0; cont[k] = n + 1; TW[k + n] = p.s + OFF; }
const w = (k: string, n = 0) => { const v = TW[k + n]; if (v === undefined) throw new Error("palavra " + k + n); return v; };

// ---------------- elenco ----------------
const REI: Outfit = { jacket: "#9a2230", pants: "#7a1a28", boots: "#3a2220", hat: "crown", hair: "#5a3a22", beard: "#6a4026", moustache: "#5a3620", dress: "#8a1a28", buttons: "#e0b23e", scarf: "#f6f2ea", medals: false, belt: "#e0b23e" };
const PROV: Outfit = { jacket: "#8a6440", pants: "#4a3e30", boots: "#2e2218", hat: "hood", cap: "#4f6b3a", belt: "#c9b48a" };
const GUARDA = (cor: string): Outfit => ({ jacket: cor, pants: "#3a3a44", boots: "#2a2420", hat: "nasal", moustache: "#3a2a1e", belt: "#4a3020", sash: "#7a828c" });
const lid = (t: number, i: number) => { const per = 2.4 + 1.6 * hash(i), k = Math.floor(((t + hash(i + 3) * per) % per) * 30); return k < 4 ? [0.5, 1, 1, 0.5][k] : 0; };
const REI_P = [0.5, 9.6], PROV_P = [-1.42, 8.5], TOPO = 0.786;

// ---------------- objetos pintados (metros, y para cima, base no chão do objeto) ----------------
const S = (key: string, w: number, h: number, ppm: number, paint: Sprite["paint"]): Sprite => ({ key, w, h, ppm, paint });
const coxaP = (W: any, x: number, y: number, a: number) => { W.g.save(); W.g.translate(x, y); W.g.rotate(a); W.line([[-0.07, 0], [0.02, 0]], 5, "#f4ecdc"); W.ell(-0.085, 0.012, 0.016, 0.016, "#f4ecdc", 1.5); W.ell(-0.085, -0.012, 0.016, 0.016, "#f4ecdc", 1.5); W.ell(0.06, 0, 0.065, 0.045, "#b8642e", 2); W.ell(0.045, 0.015, 0.025, 0.012, "rgba(255,220,170,0.5)", 0); W.g.restore(); };
const SPR = {
  travessa: (n: number) => S("trav" + n, 0.6, 0.3, 600, (W) => { W.ell(0, 0.03, 0.26, 0.05, "#c8ccd2", 2.5); W.ell(0, 0.1, 0.15, 0.09, "#c06a30", 2.5); W.ell(-0.04, 0.13, 0.06, 0.03, "rgba(255,220,170,0.45)", 0); for (let i = 0; i < n; i++) coxaP(W, -0.14 + i * 0.13, 0.07, 0.5 - i * 0.45); }),
  pao: S("pao", 0.3, 0.15, 600, (W) => { W.ell(0, 0.055, 0.12, 0.055, "#d08a3e", 2.5); for (const x of [-0.04, 0, 0.04]) W.line([[x - 0.012, 0.085], [x + 0.012, 0.06]], 2, "#f4d8a0"); }),
  sal: S("sal", 0.12, 0.12, 600, (W) => { W.poly([[-0.04, 0], [0.04, 0], [0.03, 0.09], [-0.03, 0.09]], "#b9c0c6", 2); W.ell(0, 0.09, 0.03, 0.008, "#ffffff", 1); }),
  taca: (verde: boolean) => S("taca" + verde, 0.2, 0.3, 600, (W) => { W.poly([[-0.06, 0], [0.06, 0], [0.015, 0.03], [0.012, 0.11], [0.07, 0.15], [0.075, 0.24], [-0.075, 0.24], [-0.07, 0.15], [-0.012, 0.11], [-0.015, 0.03]], "#e8b032", 2.2); W.ell(0, 0.24, 0.075, 0.016, verde ? "#5ad04a" : "#5a0a20", 1.5); W.line([[-0.045, 0.2], [-0.03, 0.14]], 3, "rgba(255,255,220,0.5)"); }),
  uvas: S("uvas", 0.2, 0.2, 600, (W) => { for (let i = 0; i < 10; i++) W.ell((hash(i) - 0.5) * 0.1, 0.025 + (i % 4) * 0.022, 0.024, 0.024, i % 2 ? "#6a2a7a" : "#8a3a9a", 1.5); }),
  vela: S("vela", 0.14, 0.34, 600, (W) => { W.ell(0, 0.012, 0.06, 0.014, "#e8b032", 2); W.rect(-0.022, 0.012, 0.044, 0.22, "#f6efdc", 2); W.poly([[-0.014, 0.24], [0.014, 0.24], [0, 0.3]], "#ffd25a", 1); }),
  coxa: S("coxa", 0.3, 0.12, 600, (W) => coxaP(W, 0, 0.05, 0)),
  saco: S("saco", 0.26, 0.28, 600, (W) => { W.poly([[-0.03, 0.22], [-0.11, 0.14], [-0.09, 0.02], [0, 0], [0.09, 0.02], [0.11, 0.14], [0.03, 0.22]], "#a8844a", 2.5); W.rect(-0.04, 0.2, 0.08, 0.03, "#6a4a22", 1.5); W.ell(0, 0.1, 0.035, 0.035, "#ffd24a", 1.5); }),
  mesa: S("mesa", 3.4, 0.8, 300, (W) => { // frente da toalha + pernas
    W.rect(-1.62, 0.28, 3.24, 0.5, W.vgrad(0.28, 0.78, "#d8cfc0", "#f6efe2"), 3); for (let x = -1.5; x < 1.6; x += 0.23) W.line([[x, 0.3], [x + 0.02, 0.76]], 1.5, "rgba(120,100,80,0.25)");
    W.rect(-1.62, 0.34, 3.24, 0.06, "#a8203a", 0); for (const x of [-1.45, 1.35]) W.rect(x, 0, 0.1, 0.3, "#4a2e1c", 2.5); }),
  narval: S("narval", 5.2, 1.8, 120, (W) => {
    W.poly([[-2.4, 0.7], [-2.15, 0.95], [-2.5, 1.2], [-2.0, 1.0], [-1.6, 0.9]], "#8a96a4", 3);
    const pts: number[][] = []; for (let i = 0; i <= 40; i++) { const a = (i / 40) * Math.PI * 2; pts.push([-0.4 + Math.cos(a) * 1.35, 0.85 + Math.sin(a) * 0.5 * (Math.cos(a) > 0 ? 1 : 0.75)]); } W.poly(pts, W.vgrad(0.4, 1.35, "#e8eef2", "#8a9aaa"), 3);
    for (let i = 0; i < 26; i++) W.ell(-1.3 + hash(i) * 2, 0.95 + hash(i * 3) * 0.3, 0.06, 0.035, "rgba(70,80,96,0.5)", 0);
    W.ell(0.65, 0.95, 0.05, 0.05, "#121118", 0); W.ell(0.1, 0.55, 0.28, 0.1, "#8a96a4", 2.5);
    W.poly([[0.92, 0.88], [2.55, 0.96], [0.92, 0.98]], "#fbf6ea", 2); for (let i = 0; i < 10; i++) { const x = 1.0 + i * 0.15; W.line([[x, 0.89], [x + 0.06, 0.97]], 1.4, "#b8a888"); } }),
};

type Plano = { t0: number; t1: number; L: "castelo" | "salao" | "mar"; cam: (u: number, lt: number) => Cam; cena?: (A: Item[], c: Cam, t: number) => void; frente?: (g: CanvasRenderingContext2D, c: Cam, t: number, lt: number) => void };
type Item = { z: number; d: (g: CanvasRenderingContext2D, c: Cam) => void };
const C = (x: number, y: number, z: number, fov = 40, shift = 0) => [x, y, z, fov, shift];
const ator = (A: Item[], o: Outfit, id: number, x: number, z: number, f: FrontOpts, ex: Partial<Act> = {}, t = 0) => A.push({ z, d: (g, c) => drawAct(g, c, { o, id, x, z, f: { mode: "stand", blink: lid(t, id), ...f }, ...ex }) });
const obj = (A: Item[], s: Sprite, x: number, y: number, z: number, o: Parameters<typeof drawSprite>[6] = {}) => A.push({ z, d: (g, c) => drawSprite(g, c, s, x, y, z, o) });
// o salão: mesa, comida, velas
const salao = (A: Item[], t: number, o: { coxas?: number; verde?: boolean; semPao?: boolean } = {}) => {
  A.push({ z: 9.45, d: (g, c) => { const q = [[-1.1, 8.55], [2.1, 8.55], [2.1, 9.45], [-1.1, 9.45]].map(([x, z]) => P(c, x, TOPO, z)); const gr = g.createLinearGradient(0, q[2][1], 0, q[0][1]); gr.addColorStop(0, "#d8cebe"); gr.addColorStop(1, "#f4ecdf"); g.fillStyle = gr; g.beginPath(); q.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fill();
    const r = [[-1.0, 9.0], [2.0, 9.0], [2.0, 9.12], [-1.0, 9.12]].map(([x, z]) => P(c, x, TOPO + 0.002, z)); g.fillStyle = "#a8203a"; g.beginPath(); r.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fill(); } });
  obj(A, SPR.travessa(o.coxas ?? 3), -0.7, TOPO, 8.8); if (!o.semPao) obj(A, SPR.pao, -0.12, TOPO, 8.9); obj(A, SPR.sal, 0.15, TOPO, 8.72);
  obj(A, SPR.taca(!!o.verde), 0.98, TOPO, 8.92); obj(A, SPR.taca(false), -1.0, TOPO, 8.68, { sc: 0.85 }); obj(A, SPR.uvas, 1.65, TOPO, 8.9);
  for (const x of [-0.45, 1.45]) { obj(A, SPR.vela, x, TOPO, 9.2); A.push({ z: 9.19, d: (g, c) => { const [sx, sy, s] = P(c, x, TOPO + 0.28, 9.2); glow(g, sx, sy, 0.5 * s * (1 + 0.08 * Math.sin(t * 13 + x)), "rgba(255,190,100,0.9)", 0.5); } }); }
  obj(A, SPR.mesa, 0.5, 0, 8.55);
  A.push({ z: 13.5, d: (g, c) => { const q = [[-0.35, 2], [1.35, 2], [1.35, 10.25], [-0.35, 10.25]].map(([x, z]) => P(c, x, 0.003, z)); g.fillStyle = "#7a1622"; g.beginPath(); q.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fill(); g.strokeStyle = "#d9a83a"; g.lineWidth = 3; g.stroke();
    for (const x of [-6.7, -2.4, 2.4, 6.7]) fire(g, c, t, x, 4.62, 12.95, 0.32, x + 9); } });
};
const rei = (A: Item[], t: number, f: FrontOpts = {}) => ator(A, REI, 1, REI_P[0], REI_P[1], { expr: "neutral", look: -0.3, facing: 0, ...f }, {}, t);
const prov = (A: Item[], t: number, f: FrontOpts = {}, ex: Partial<Act> = {}) => ator(A, PROV, 2, PROV_P[0], PROV_P[1], { expr: "nervous", look: 0.6, facing: 1, ...f }, ex, t);

const SH: Plano[] = [
  { t0: 0, t1: w("one") - 0.07, L: "castelo", cam: dinT(0, C(0, 14, -70, 52, -30), [[w("castle"), C(0.4, 2.0, -23, 46, -40)]]),
    cena: (A, c, t) => { for (const [i, x0, z, cor] of [[3, -2.6, -18.2, "#8a2a2a"], [4, -3.8, -17.4, "#2a4a8a"]] as [number, number, number, string][]) { const x = x0 + t * 1.2, ph = Math.round((((t * 1.2) / 1.6 + hash(i)) % 1) * 24) / 24; A.push({ z, d: (g, cc) => drawAct(g, cc, { o: GUARDA(cor), id: i, x, z, side: true, s: { mode: "march", phase: ph, stride: 0.8, blink: lid(t, i) } }) }); } },
    frente: (g, c, t, lt) => caption(g, "ENGLAND · 14TH CENTURY", lt - 0.3, 3) },
  { t0: w("one") - 0.07, t1: w("the", 2) - 0.07, L: "salao", cam: dinT(w("one") - 0.07, C(0.1, 2.0, -2.2, 46), [[w("dangerous"), C(-1.25, 1.62, 4.4, 34)], [w("royal"), C(-0.3, 1.62, 2.3, 40)]]),
    cena: (A, c, t) => { salao(A, t); rei(A, t, { look: -0.5 }); prov(A, t); } },
  { t0: w("the", 2) - 0.07, t1: w("before") - 0.07, L: "salao", cam: dinT(w("the", 2) - 0.07, C(-1.35, 1.62, 5.6, 30), [[w("taster"), C(-1.42, 1.64, 6.1, 26)]]),
    cena: (A, c, t) => { salao(A, t); rei(A, t); prov(A, t, { look: 0, facing: 0 }); },
    frente: (g, c, t, lt) => bigText(g, "THE POISON TASTER", lt - (w("poison") - (w("the", 2) - 0.07)), 2.0, VH * 0.2, 104) },
  { t0: w("before") - 0.07, t1: w("if") - 0.07, L: "salao", cam: dinT(w("before") - 0.07, C(-0.45, 1.6, 2.6, 40), [[w("king"), C(-0.15, 1.55, 3.5, 36)], [w("he"), C(-1.2, 1.6, 5.4, 30)]]),
    cena: (A, c, t) => {
      const pega = smooth((t - w("touched")) / 0.45), comer = smooth((t - w("bite") - 0.1) / 0.35), tem = t > w("single") + 0.15;
      salao(A, t, { coxas: tem ? 2 : 3 });
      const aponta = smooth((t - w("king") + 0.1) / 0.3) * (1 - smooth((t - w("single") - 0.2) / 0.3));
      rei(A, t, { expr: t > w("single") ? "stern" : "neutral", look: t > w("single") ? -0.8 : 0, wave: aponta > 0.05 ? -0.6 + aponta : undefined });
      const mord = t > w("ate") ? 1 : 0;
      prov(A, t, { expr: t > w("ate") ? "lick" : "nervous", look: comer > 0.5 ? 0 : 0.7, prop: t < w("touched") ? null : tem ? ["coxa", comer * 1 + (comer >= 1 ? 0.05 * Math.sin(t * 14) : 0), mord] as any : ["mao", -pega] as any });
    } },
  { t0: w("if") - 0.07, t1: w("if", 1) - 0.07, L: "salao", cam: dinT(w("if") - 0.07, C(-0.25, 1.58, 3.2, 38), [[w("king", 1), C(0.5, 1.55, 6.3, 30)], [w("feasted"), C(0.5, 1.56, 6.7, 27)]]),
    cena: (A, c, t) => { salao(A, t, { coxas: 2 }); prov(A, t, { expr: "smile", prop: ["coxa", 0.35, 1] as any });
      const k = smooth((t - w("king", 1) + 0.25) / 0.35); rei(A, t, { expr: t > w("feasted") ? "laugh" : "grin", look: 0, prop: ["coxa", k * (0.95 + (t > w("feasted") ? 0.08 * Math.sin(t * 12) : 0)), t > w("feasted") + 0.3 ? 1 : 0] as any }); } },
  { t0: w("if", 1) - 0.07, t1: w("some") - 0.07, L: "salao", cam: soco(dinT(w("if", 1) - 0.07, C(-1.2, 1.5, 4.5, 34), [[w("collapsed") + 0.35, C(-0.9, 1.2, 2.4, 42)], [w("king", 2), C(0.5, 1.55, 6.9, 28)], [w("escaped"), C(0.5, 1.57, 7.4, 25)]]), [[w("collapsed") + 0.9 - (w("if", 1) - 0.07), 0.1]]),
    cena: (A, c, t) => {
      const g0 = w("collapsed") - 0.05, cai = clamp((t - g0 - 0.45) / 0.42), q = easeIn(cai) + (cai >= 1 ? Math.sin((t - g0 - 0.87) * 22) * 0.04 * Math.exp(-(t - g0 - 0.87) * 6) : 0);
      salao(A, t, { coxas: 2 });
      if (cai <= 0) prov(A, t, { expr: t > g0 + 0.15 ? "pained" : "shock", look: 0, facing: 0, prop: t > g0 ? ["mao", 0.85 + 0.05 * Math.sin(t * 40)] as any : ["coxa", 0.35, 1] as any, armB: t > g0 ? 0.7 : undefined, hip: t > g0 ? Math.sin(t * 40) * 1.5 : 0 });
      else prov(A, t, { mode: "fall", expr: "dazed", facing: 0, look: 0 }, { rot: -1.45 * q });
      if (t > g0 + 0.2) { const u = clamp((t - g0 - 0.2) / 0.45); obj(A, SPR.coxa, -1.05, lerp(1.0, 0.0, u * u), 8.6, { rot: u * 5 }); }
      const ch = t > w("king", 2) - 0.1; rei(A, t, { expr: ch ? "shock" : "neutral", look: ch ? -0.7 : 0, wave: ch ? 0.4 + 0.2 * Math.sin(t * 20) : undefined, armB: ch ? -0.8 : undefined, tilt: ch ? -4 : 0 });
    } },
  { t0: w("some") - 0.07, t1: w("it", 1) - 0.07, L: "salao", cam: soco(dinT(w("some") - 0.07, C(0.62, 1.5, 5.0, 34), [[w("unicorn"), C(0.8, 1.28, 6.5, 28)], [w("believing"), C(0.66, 1.42, 6.2, 31)], [w("poison", 1), C(0.92, 1.08, 7.35, 22)]]), [[w("poison", 1) - (w("some") - 0.07), 0.08]]),
    cena: (A, c, t) => { const verde = t > w("poison", 1) - 0.05; salao(A, t, { coxas: 2, verde });
      const desce = smooth((t - w("dipped") + 0.1) / 0.6), mergulho = smooth((t - w("wine") + 0.25) / 0.35);
      rei(A, t, { expr: t > w("detect") ? "stern" : "neutral", look: 0.6, prop: ["chifre", lerp(1.0, 1.75, desce), lerp(0.85, 0.95 + 0.06 * mergulho, desce), lerp(-60, 68, desce)] as any }); },
    frente: (g, c, t) => { const [sx, sy, s] = P(c, 0.98, TOPO + 0.24, 8.92);
      if (t > w("detect") - 0.2) for (let k = 0; k < 7; k++) { const a = t * 3 + k * 0.9, r = (0.1 + 0.04 * Math.sin(t * 5 + k)) * s; glow(g, sx + Math.cos(a) * r, sy + Math.sin(a) * r * 0.5 - 0.04 * s, 0.03 * s, "rgba(255,250,200,1)", 0.9); }
      const v = smooth((t - w("poison", 1) + 0.05) / 0.3);
      if (v > 0) { glow(g, sx, sy, 0.5 * s, "rgba(110,255,100,0.9)", 0.7 * v); for (let k = 0; k < 9; k++) { const ph = (t * 0.9 + hash(k)) % 1; g.globalAlpha = v * (1 - ph); g.fillStyle = "#9af08a"; g.strokeStyle = "#121118"; g.lineWidth = 2; g.beginPath(); g.arc(sx + (hash(k * 3) - 0.5) * 0.1 * s, sy - ph * 0.3 * s, 0.014 * s, 0, 7); g.fill(); g.stroke(); g.globalAlpha = 1; } } } },
  { t0: w("it", 1) - 0.07, t1: w("the", 6) - 0.07, L: "mar", cam: dinT(w("it", 1) - 0.07, C(-1.5, 1.6, -7, 46), [[w("narwhal"), C(0.5, 2.1, -5, 42)], [w("tusk"), C(2.2, 2.4, -2.2, 36)]]),
    cena: (A, c, t) => { A.push({ z: 400, d: (g, cc) => { for (let k = 0; k < 10; k++) { const z = 3 + k * k * 2.2; g.strokeStyle = `rgba(210,235,255,${0.32 - k * 0.02})`; g.lineWidth = Math.max(1, 6 - k * 0.5); g.beginPath(); for (let x = -30; x <= 30; x += 0.5) { const [sx, sy] = P(cc, x, 0.05 * Math.sin(x * 1.3 + t * 2.4 + k), z); x === -30 ? g.moveTo(sx, sy) : g.lineTo(sx, sy); } g.stroke(); } } });
      const u = clamp((t - w("narwhal") + 0.35) / 1.25), x = lerp(-4, 3.8, u), y = 2.2 * 4 * u * (1 - u) - 0.6;
      obj(A, SPR.narval, x, y, 7, { rot: -Math.atan2(2.2 * 4 * (1 - 2 * u), 7.8) * 0.9 }); },
    frente: (g, c, t) => { for (const [t0, x] of [[w("narwhal") - 0.3, -2.6], [w("narwhal") + 0.95, 3.1]]) { const a = t - t0; if (a > 0 && a < 1.2) for (let k = 0; k < 10; k++) { const ang = -Math.PI / 2 + (hash(k + x) - 0.5) * 2.2, d = a * (2 + hash(k * 7) * 2); const [sx, sy, s] = P(c, x + Math.cos(ang) * d * 0.5, Math.max(0, -Math.sin(ang) * d - 4.9 * a * a * 0.6), 7); puff(g, sx, sy, 0.22 * s * (1 - a / 1.2), [235, 245, 255], 0.85 * (1 - a / 1.2)); } }
      stamp(g, "NARWHAL TUSK", t - w("tusk"), VW * 0.7, VH * 0.24, -0.1, 96, "#e8f0ff"); } },
  { t0: w("the", 6) - 0.07, t1: w("surviving") - 0.07, L: "salao", cam: dinT(w("the", 6) - 0.07, C(-0.45, 1.62, 2.3, 42), [[w("good"), C(-1.25, 1.6, 5.0, 31)]]),
    cena: (A, c, t) => { salao(A, t, { coxas: 2 }); const lanc = w("pay") - 0.05, u = clamp((t - lanc) / 0.45);
      rei(A, t, { expr: "grin", look: -0.7, wave: t > lanc - 0.3 && t < lanc + 0.5 ? -0.3 + smooth((t - lanc + 0.3) / 0.3) : undefined });
      prov(A, t, { expr: t > w("good") ? "laugh" : "nervous", prop: u >= 1 ? ["saco", 0.3] as any : ["mao", -smooth((t - lanc) / 0.3) * 0.6] as any });
      if (u > 0 && u < 1) obj(A, SPR.saco, lerp(0.75, -1.0, u), lerp(1.45, 1.0, u) + Math.sin(Math.PI * u) * 0.55, lerp(9.5, 8.8, u), { rot: u * 7 }); } },
  { t0: w("surviving") - 0.07, t1: DUR, L: "salao", cam: dinT(w("surviving") - 0.07, C(-1.3, 1.62, 5.6, 30), [[w("spend"), C(-1.36, 1.63, 6.0, 27)], [w("hard"), C(-1.4, 1.64, 6.4, 23)], [w("part") + 0.6, C(-1.4, 1.64, 6.55, 22)]]),
    cena: (A, c, t) => { salao(A, t, { coxas: 2 }); rei(A, t, { expr: "grin", look: -0.6 }); const olha = t > w("spend");
      prov(A, t, { expr: t > w("hard") ? "fear" : "nervous", look: olha ? 0.8 : 0, facing: olha ? 1 : 0, headTilt: olha ? 6 : 0, prop: ["saco", 0.3] as any, hip: t > w("hard") ? Math.sin(t * 40) * 1.2 : 0 }); },
    frente: (g, c, t) => { const f = smooth((t - 26.6) / 0.8); if (f > 0) { g.fillStyle = `rgba(8,4,10,${0.82 * f})`; g.fillRect(0, 0, VW, VH); bigText(g, "THE POISON TASTER", t - 26.9, 3.2, VH * 0.44, 118, "#f4ead6", "Medieval Stories"); } } },
];

export const quadro = (g: CanvasRenderingContext2D, t: number) => {
  const sh = SH.find((s) => t >= s.t0 && t < s.t1) ?? SH[SH.length - 1], lt = t - sh.t0, u = clamp(lt / (sh.t1 - sh.t0));
  const c = sh.cam(u, lt), L = lugar(sh.L);
  c.x += Math.sin(t * 0.7) * 0.012; c.y += Math.sin(t * 0.9 + 1) * 0.008;
  if (L.sky) skyGrad(g, c, L.sky[0], L.sky[1]); else { g.fillStyle = "#1a1412"; g.fillRect(0, 0, VW, VH); }
  drawGround(g, c, L.ground as any);
  const A: Item[] = L.layers.map((l) => ({ z: l.z, d: (gg: CanvasRenderingContext2D, cc: Cam) => drawLayer(gg, cc, l as any) }));
  sh.cena?.(A, c, t);
  A.sort((a, b) => b.z - a.z).forEach((it) => it.d(g, c));
  if (sh.L === "salao") { glow(g, VW * 0.12, VH * 0.15, VW * 0.6, "rgba(255,170,90,0.5)", 0.35, "soft-light"); tint(g, "#ffb070", 0.08, "soft-light"); }
  sh.frente?.(g, c, t, lt);
  post(g, t, 0.5);
  if (t < 0.25) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.25})`; g.fillRect(0, 0, VW, VH); }
};
