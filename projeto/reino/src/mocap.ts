// Bonecos animados por captura de movimento: as animações da Universal Animation Library 1 e 2 (Quaternius, CC0) dão a
// direção de cada osso a cada instante; o boneco é redesenhado nas proporções do estilo do canal (cabeça grande, membros
// finos com contorno de tinta). Assim a luta, a queda, o arremesso e o andar têm o movimento real de uma pessoa.
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { FBXLoader } from "three/examples/jsm/loaders/FBXLoader.js";
import { clone as skClone } from "three/examples/jsm/utils/SkeletonUtils.js";
import { Cam, P, VW, VH, CARD_H, hash, clamp } from "../../medieval2d/src/engine";
import { Pen, bodyFront, INK, SKIN, mix, shade } from "../../medieval2d/src/toon";
import type { Outfit, FrontOpts } from "../../medieval2d/src/toon";

type V3 = [number, number, number];
const NOMES: Record<string, string[]> = { // junta -> [nome na UAL1, nome na UAL2]
  hips: ["DEF-hips", "pelvis"], neck: ["DEF-neck", "neck_01"], head: ["DEF-head", "Head"], chest: ["DEF-spine003", "spine_03"],
  shL: ["DEF-upper_armL", "upperarm_l"], elL: ["DEF-forearmL", "lowerarm_l"], waL: ["DEF-handL", "hand_l"], fiL: ["DEF-f_middle01L", "middle_01_l"], thL0: ["DEF-thumb01L", "thumb_01_l"],
  shR: ["DEF-upper_armR", "upperarm_r"], elR: ["DEF-forearmR", "lowerarm_r"], waR: ["DEF-handR", "hand_r"], fiR: ["DEF-f_middle01R", "middle_01_r"], thR0: ["DEF-thumb01R", "thumb_01_r"],
  hiL: ["DEF-thighL", "thigh_l"], knL: ["DEF-shinL", "calf_l"], anL: ["DEF-footL", "foot_l"], toL: ["DEF-toeL", "ball_l"],
  hiR: ["DEF-thighR", "thigh_r"], knR: ["DEF-shinR", "calf_r"], anR: ["DEF-footR", "foot_r"], toR: ["DEF-toeR", "ball_r"],
};
type Lib = { cena: THREE.Object3D; mixer: THREE.AnimationMixer; clips: Map<string, THREE.AnimationClip>; ossos: Record<string, THREE.Object3D>; acao?: THREE.AnimationAction };
const LIBS: Lib[] = [];
let PRONTO: Promise<void> | null = null;
export const carregarMocap = () => (PRONTO ??= (async () => {
  const L = new GLTFLoader();
  for (const [i, f] of ["assets/anim/AnimationLibrary_Godot_Standard.glb", "assets/anim/ual2.glb"].entries()) {
    const g = await L.loadAsync(f), ossos: Record<string, THREE.Object3D> = {};
    g.scene.traverse((o) => { for (const [k, ns] of Object.entries(NOMES)) if (o.name === ns[i] || o.name === ns[i].replace(/\./g, "")) ossos[k] = o; });
    LIBS.push({ cena: g.scene, mixer: new THREE.AnimationMixer(g.scene), clips: new Map(g.animations.map((a) => [a.name, a])), ossos });
  }
})());
const CACHE = new Map<string, Record<string, V3>>();
const v = new THREE.Vector3();
/** juntas (metros, frente para +z do three = para a câmera) da animação `clip` no instante `t` (em loop) */
export const pose = (clip: string, t: number, loop = true): Record<string, V3> => {
  const lib = LIBS.find((l) => l.clips.has(clip)); if (!lib) throw new Error("animação " + clip);
  const c = lib.clips.get(clip)!, tt = loop ? ((t % c.duration) + c.duration) % c.duration : clamp(t, 0, c.duration - 0.001), q = Math.round(tt * 120) / 120, key = clip + "|" + q;
  let r = CACHE.get(key); if (r) return r;
  if (lib.acao?.getClip() !== c) { lib.mixer.stopAllAction(); lib.acao = lib.mixer.clipAction(c); lib.acao.play(); }
  lib.acao!.time = q; lib.mixer.update(0); lib.cena.updateMatrixWorld(true); r = {};
  for (const [k, o] of Object.entries(lib.ossos)) { o.getWorldPosition(v); r[k] = [v.x, v.y, v.z]; }
  if (CACHE.size > 6000) CACHE.clear(); CACHE.set(key, r); return r;
};
/** animações que se repetem sem emenda (o resto toca UMA vez e para na última pose) */
export const ehLoop = (clip: string) => /_Loop$/.test(clip) || clip === "Sword_Idle" || clip === "Pistol_Aim_Neutral";
export const LOCO = new Set(["Walk_Loop", "Jog_Fwd_Loop", "Sprint_Loop", "Walk_Formal_Loop", "Walk_Carry_Loop", "Crouch_Fwd_Loop", "Zombie_Walk_Fwd_Loop"]);
const VEL = new Map<string, number>();
/** velocidade (m/s, nas proporções do boneco desenhado) em que o pé de apoio fica parado no chão: o boneco anda exatamente isso */
export const velPasso = (clip: string) => { let v = VEL.get(clip); if (v !== undefined) return v; if (clip === "Sprint_Loop") { VEL.set(clip, 3.5); return 3.5; } const D = duracao(clip), N = 90; let soma = 0, n = 0, coxa = 0;
  for (let i = 0; i < N; i++) { const a = pose(clip, (i / N) * D), b = pose(clip, ((i + 1) / N) * D); if (i === 0) coxa = Math.hypot(...(a.hiL.map((x, k) => x - a.knL[k]) as [number, number, number])) + Math.hypot(...(a.knL.map((x, k) => x - a.anL[k]) as [number, number, number]));
    const pe = a.anL[1] < a.anR[1] ? "anL" : "anR"; if (Math.abs(a[pe][1] - Math.min(a.anL[1], a.anR[1])) > 1e-6) continue; const dz = (b[pe][2] - b.hips[2]) - (a[pe][2] - a.hips[2]), dx = (b[pe][0] - b.hips[0]) - (a[pe][0] - a.hips[0]);
    const vv = Math.hypot(dz, dx) / (D / N); if (vv < 6) { soma += vv; n++; } }
  v = (n ? soma / n : 1) * ((PROP.coxa + PROP.canela) / (coxa || 0.8)); VEL.set(clip, v); return v; };
export const duracao = (clip: string) => LIBS.find((l) => l.clips.has(clip))!.clips.get(clip)!.duration;
/** mistura duas poses (transição suave entre animações) */
export const mistura = (a: Record<string, V3>, b: Record<string, V3>, k: number) => { const r: Record<string, V3> = {}; for (const n in a) r[n] = [a[n][0] + (b[n][0] - a[n][0]) * k, a[n][1] + (b[n][1] - a[n][1]) * k, a[n][2] + (b[n][2] - a[n][2]) * k]; return r; };

// ---------------- redesenho no estilo do canal ----------------
const sub = (a: V3, b: V3): V3 => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a: V3, b: V3): V3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mul = (a: V3, k: number): V3 => [a[0] * k, a[1] * k, a[2] * k];
const nrm = (a: V3): V3 => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
export type Arma = null | "sword" | "axe" | "daneaxe" | "spear" | "torch" | "bow" | "seax" | "rope" | "bag" | "crucifix" | "scroll" | "hammer" | "lance" | "banner" | "mace" | "staff" | "relic" | "book" | "cup" | "shovel" | "lantern" | "pastoral" | "chain" | "pickaxe";
export type Boneco = { o: Outfit; id: number; x: number; z: number; y?: number; giro?: number; clip: string; t: number; loop?: boolean; esc?: number;
  /** segunda animação para misturar (transição) */ clip2?: string; t2?: number; k2?: number;
  expr?: FrontOpts["expr"]; look?: number; sentado?: boolean; blink?: number; arma?: Arma; armaE?: Arma; escudo?: boolean; corda?: [number, number, number]; arco?: number; deitado?: number; tremor?: number; bandeira?: string; corB?: string; mascara?: boolean };
const PROP = { coxa: 0.41, canela: 0.39, pe: 0.16, tronco: 0.55, braco: 0.29, antebraco: 0.29, ombro: 0.16, quadril: 0.085 };
/** monta o boneco nas proporções do estilo a partir da pose e devolve as juntas no mundo do motor (x, y, z para longe) */
const montar = (b: Boneco) => {
  let ps = pose(b.clip, b.t, b.loop ?? true); if (b.clip2 && b.k2) ps = mistura(ps, pose(b.clip2, b.t2 ?? b.t, ehLoop(b.clip2)), clamp(b.k2));
  const e = b.esc ?? (b.o.build === "kid" ? 0.78 : b.o.build === "stout" ? 1.02 : 1), g = b.giro ?? 0, cg = Math.cos(g), sg = Math.sin(g);
  const dir = (a: string, c: string) => nrm(sub(ps[c], ps[a]));
  const p0 = pose(b.clip, 0, true).hips, emLugar = LOCO.has(b.clip) || b.sentado, dx = emLugar ? 0 : (ps.hips[0] - p0[0]) * 0.8, dz = emLugar ? 0 : (ps.hips[2] - p0[2]) * 0.8, dl = Math.hypot(dx, dz), lim = dl > 0.45 ? 0.45 / dl : 1;
  const ra = ps.hips[1] / 0.917, H: V3 = [dx * lim, PROP.coxa + PROP.canela + 0.06, dz * lim]; H[1] *= ra;
  const J: Record<string, V3> = { hips: H };
  const lado = (s: "L" | "R") => { const off = mul(nrm(sub(ps["hi" + s], ps.hips)), PROP.quadril), hi = add(H, off), kn = add(hi, mul(dir("hi" + s, "kn" + s), PROP.coxa)), an = add(kn, mul(dir("kn" + s, "an" + s), PROP.canela)), to = add(an, mul(dir("an" + s, "to" + s), PROP.pe));
    J["hi" + s] = hi; J["kn" + s] = kn; J["an" + s] = an; J["to" + s] = to; };
  lado("L"); lado("R");
  const pesc = add(H, mul(dir("hips", "neck"), PROP.tronco)); J.neck = pesc; J.chest = add(H, mul(dir("hips", "chest"), PROP.tronco * 0.75));
  J.head = add(pesc, mul(dir("neck", "head"), 0.06));
  const brac = (s: "L" | "R") => { const sh = add(pesc, mul(sub(ps["sh" + s], ps.neck), PROP.ombro / 0.19)); sh[1] -= 0.04; const el = add(sh, mul(dir("sh" + s, "el" + s), PROP.braco)), wa = add(el, mul(dir("el" + s, "wa" + s), PROP.antebraco));
    J["sh" + s] = sh; J["el" + s] = el; J["wa" + s] = wa; J["fi" + s] = add(wa, mul(dir("wa" + s, "fi" + s), 0.08)); J["th" + s] = add(wa, mul(nrm(sub(ps["th" + s + "0"], ps["wa" + s])), 0.06)); };
  brac("L"); brac("R");
  // se apoia no chão: o pé mais baixo encosta em y = 0 (menos quando pula ou está deitado)
  const caiu = (b.clip === "Death01" && b.t > 1.0 && (b.k2 ?? 0) < 0.5) || (b.clip2 === "Death01" && (b.k2 ?? 0) > 0.5 && (b.t2 ?? 0) > 1.0); const pisa = Math.min(J.anL[1], J.anR[1], J.toL[1], J.toR[1]); const desce = b.sentado ? J.hips[1] : b.deitado || caiu ? Math.min(...Object.values(J).map((p) => p[1])) - 0.05 : pisa - 0.04;
  const W: Record<string, V3> = {};
  for (const [k, p] of Object.entries(J)) { const x = (p[0] * cg + p[2] * sg) * e, z = (-p[0] * sg + p[2] * cg) * e, y = (p[1] - desce) * e; W[k] = [b.x + x, (b.y ?? 0) + y, b.z - z]; }
  return W;
};
// cabeça: o rosto do estilo do canal, desenhado à parte e guardado
const CAB = new Map<string, HTMLCanvasElement>(); let cabPix = 0;
const cabeca = (o: Outfit, id: number, opts: FrontOpts, tier: number) => {
  const key = `${JSON.stringify(o)}|${id}|${JSON.stringify(opts, (_k, v) => (typeof v === "number" ? Math.round(v * 20) / 20 : v))}|${tier}`;
  let c = CAB.get(key); if (c) return c;
  c = document.createElement("canvas"); c.width = 600 * tier; c.height = 1000 * tier; const g = c.getContext("2d")!; g.setTransform(tier, 0, 0, tier, 0, 0);
  bodyFront(new Pen(g), o, { ...opts, mode: "stand", soCabeca: true, seed: id }); CAB.set(key, c); cabPix += c.width * c.height;
  if (cabPix > 6e7) { CAB.clear(); cabPix = 0; } return c;
};
const traco = (g: CanvasRenderingContext2D, pts: number[][], w: number, cor: string, ink = true) => {
  g.lineCap = "round"; g.lineJoin = "round"; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])));
  if (ink) { g.strokeStyle = INK; g.lineWidth = w + Math.max(2, w * 0.45); g.stroke(); } g.strokeStyle = cor; g.lineWidth = w; g.stroke(); };
/** desenha o boneco; devolve a profundidade para ordenar com o resto da cena */
export const desenhaBoneco = (g: CanvasRenderingContext2D, cam: Cam, b: Boneco) => {
  const W = montar(b), S: Record<string, [number, number, number]> = {};
  for (const k in W) S[k] = P(cam, W[k][0], W[k][1], W[k][2]);
  const s = S.hips[2]; if (W.hips[2] - cam.z < 0.4) return; const sx = S.hips[0]; if (sx < -400 || sx > VW + 400) return;
  const o = b.o, legCol = o.malha ? "#7a8088" : mix(o.pants, INK, 0.45), armCol = o.malha ? "#868c94" : mix(o.jacket, INK, 0.35), wL = 0.07 * s, wA = 0.06 * s;
  // sombra no chão
  const ch = P(cam, W.hips[0], b.y ?? 0, W.hips[2]); g.fillStyle = "rgba(28,18,36,0.3)"; g.beginPath(); g.ellipse(ch[0], ch[1], 0.42 * s, 0.42 * s * clamp((cam.y - (b.y ?? 0)) / Math.max(0.3, W.hips[2] - cam.z), 0.06, 0.5), 0, 0, 7); g.fill();
  const prof = (k: string) => W[k][2];
  const perna = (sd: string) => { traco(g, [S["hi" + sd], S["kn" + sd], S["an" + sd]], wL, legCol); traco(g, [S["an" + sd], S["to" + sd]], 0.09 * s, o.boots); };
  const braco = (sd: string) => { traco(g, [S["sh" + sd], S["el" + sd], S["wa" + sd]], wA, armCol); if (o.malha) { const a0 = S["sh" + sd], a1 = S["wa" + sd]; g.save(); g.strokeStyle = "rgba(40,44,50,0.45)"; g.lineWidth = 1; for (let k = 1; k < 7; k++) { const u = k / 7, x = a0[0] + (a1[0] - a0[0]) * u, y = a0[1] + (a1[1] - a0[1]) * u; g.beginPath(); g.arc(x, y, wA * 0.35, 0, Math.PI); g.stroke(); } g.restore(); }
    g.fillStyle = INK; g.beginPath(); g.arc(S["wa" + sd][0], S["wa" + sd][1], 0.05 * s, 0, 7); g.fill(); g.fillStyle = o.luva ?? o.skin ?? SKIN; g.beginPath(); g.arc(S["wa" + sd][0], S["wa" + sd][1], 0.032 * s, 0, 7); g.fill(); };
  const arma = (sd: string, a: Arma) => { if (!a) return; const w = S["wa" + sd], th = W["th" + sd], fi = W["fi" + sd], wa = W["wa" + sd];
    const tdir = nrm(sub(th, wa)), fdir = nrm(sub(fi, wa)), d = nrm(sub(tdir, mul(fdir, tdir[0] * fdir[0] + tdir[1] * fdir[1] + tdir[2] * fdir[2])));
    const ponta = (L: number) => P(cam, wa[0] + d[0] * L, wa[1] + d[1] * L, wa[2] + d[2] * L), cabo = (L: number) => P(cam, wa[0] - d[0] * L, wa[1] - d[1] * L, wa[2] - d[2] * L);
    if (a === "sword" || a === "seax") { const L = a === "sword" ? 0.85 : 0.42, p1 = ponta(L), p0 = ponta(0.1), c0 = cabo(0.1); traco(g, [c0, w], 0.04 * s, "#4a3020"); const gx = (p0[1] - w[1]), gy = -(p0[0] - w[0]), gl = Math.hypot(gx, gy) || 1;
      traco(g, [[p0[0] + gx / gl * 0.09 * s, p0[1] + gy / gl * 0.09 * s], [p0[0] - gx / gl * 0.09 * s, p0[1] - gy / gl * 0.09 * s]], 0.035 * s, "#c9a24a"); traco(g, [p0, p1], 0.045 * s, "#dfe5ec"); }
    else if (a === "axe" || a === "daneaxe" || a === "hammer") { const L = a === "daneaxe" ? 1.25 : 0.7, p1 = ponta(L * 0.8), c0 = cabo(a === "daneaxe" ? 0.35 : 0.1); traco(g, [c0, p1], 0.04 * s, "#8a5a34");
      const q = ponta(L * 0.74), r = ponta(L * 0.98), lx = (r[1] - q[1]), ly = -(r[0] - q[0]); g.fillStyle = a === "hammer" ? "#6a6a6a" : "#aab2ba"; g.strokeStyle = INK; g.lineWidth = Math.max(1.5, 0.02 * s); g.beginPath(); g.moveTo(q[0], q[1]); g.lineTo(q[0] + lx * 0.9, q[1] + ly * 0.9); g.lineTo(r[0] + lx * 1.1, r[1] + ly * 1.1); g.lineTo(r[0], r[1]); g.closePath(); g.fill(); g.stroke(); }
    else if (a === "spear") { const p1 = ponta(1.4), c0 = cabo(0.8); traco(g, [c0, p1], 0.035 * s, "#7a5530"); const p2 = ponta(1.6); traco(g, [p1, p2], 0.05 * s, "#9aa0a8"); }
    else if (a === "torch") { const p1 = ponta(0.5), c0 = cabo(0.1); traco(g, [c0, p1], 0.045 * s, "#6a4426"); fogoMao(g, p1, s); }
    else if (a === "crucifix") { const p1 = ponta(0.7), c0 = cabo(0.3); traco(g, [c0, p1], 0.035 * s, "#c9a24a"); const m = ponta(0.55), lx = (p1[1] - c0[1]), ly = -(p1[0] - c0[0]), ll = Math.hypot(lx, ly) || 1; traco(g, [[m[0] + lx / ll * 0.12 * s, m[1] + ly / ll * 0.12 * s], [m[0] - lx / ll * 0.12 * s, m[1] - ly / ll * 0.12 * s]], 0.035 * s, "#c9a24a"); }
    else if (a === "bag") { g.fillStyle = "#a8844a"; g.strokeStyle = INK; g.lineWidth = Math.max(1.5, 0.02 * s); g.beginPath(); g.ellipse(w[0], w[1] + 0.15 * s, 0.13 * s, 0.17 * s, 0, 0, 7); g.fill(); g.stroke(); }
    else if (a === "scroll") { g.fillStyle = "#efe2bc"; g.strokeStyle = INK; g.lineWidth = Math.max(1.5, 0.02 * s); g.fillRect(w[0] - 0.12 * s, w[1] - 0.14 * s, 0.24 * s, 0.22 * s); g.strokeRect(w[0] - 0.12 * s, w[1] - 0.14 * s, 0.24 * s, 0.22 * s); }
    else if (a === "bow") { const up = P(cam, wa[0], wa[1] + 0.7, wa[2]), dn = P(cam, wa[0], wa[1] - 0.7, wa[2]), k = b.arco ?? 0; g.strokeStyle = INK; g.lineWidth = 0.05 * s; g.beginPath(); g.moveTo(up[0], up[1]); g.quadraticCurveTo(w[0] + (w[0] - S.neck[0] > 0 ? 1 : -1) * 0.35 * s, w[1], dn[0], dn[1]); g.stroke();
      g.strokeStyle = "#6a4426"; g.lineWidth = 0.032 * s; g.stroke(); const mao = S[sd === "L" ? "waR" : "waL"], cx = w[0] + (mao[0] - w[0]) * k, cy = w[1] + (mao[1] - w[1]) * k; g.strokeStyle = "#e9e2d0"; g.lineWidth = 1.2; g.beginPath(); g.moveTo(up[0], up[1]); g.lineTo(cx, cy); g.lineTo(dn[0], dn[1]); g.stroke();
      if (k > 0.2) traco(g, [[cx, cy], [w[0] + (w[0] - cx) * 0.25, w[1] + (w[1] - cy) * 0.25]], 0.02 * s, "#5a3a1a", false); }
    else if (a === "lance") { const p1 = ponta(2.6), c0 = cabo(0.9); traco(g, [c0, p1], 0.04 * s, "#8a6a40"); const p2 = ponta(2.85); traco(g, [p1, p2], 0.05 * s, "#b8c0c8");
      const q = ponta(2.35), lx = (p1[1] - q[1]), ly = -(p1[0] - q[0]); g.fillStyle = b.corB ?? "#f4efe2"; g.strokeStyle = INK; g.lineWidth = 1.5; g.beginPath(); g.moveTo(q[0], q[1]); g.lineTo(p1[0], p1[1]); g.lineTo(q[0] + lx * 1.4 + (p1[0] - q[0]) * 0.2, q[1] + ly * 1.4 + (p1[1] - q[1]) * 0.2); g.closePath(); g.fill(); g.stroke(); }
    else if (a === "banner" || a === "relic") { const p1 = ponta(a === "relic" ? 1.6 : 2.4), c0 = cabo(0.9); traco(g, [c0, p1], 0.045 * s, a === "relic" ? "#c9a24a" : "#6a4a2a");
      if (a === "relic") { const m = ponta(1.75), lx = (p1[1] - c0[1]), ly = -(p1[0] - c0[0]), ll = Math.hypot(lx, ly) || 1, tp = ponta(1.95); traco(g, [p1, tp], 0.07 * s, "#e8b632"); traco(g, [[m[0] + lx / ll * 0.2 * s, m[1] + ly / ll * 0.2 * s], [m[0] - lx / ll * 0.2 * s, m[1] - ly / ll * 0.2 * s]], 0.07 * s, "#e8b632");
        g.save(); g.globalCompositeOperation = "lighter"; const gr = g.createRadialGradient(m[0], m[1], 0, m[0], m[1], 0.5 * s); gr.addColorStop(0, "rgba(255,225,140,0.5)"); gr.addColorStop(1, "rgba(255,200,100,0)"); g.fillStyle = gr; g.fillRect(m[0] - 0.5 * s, m[1] - 0.5 * s, s, s); g.restore(); }
      else { const top = P(cam, wa[0] + d[0] * 2.3, wa[1] + d[1] * 2.3, wa[2] + d[2] * 2.3), ondula = Math.sin(performance.now() / 300 + b.id) * 0.06 * s; desenhaPano(g, b.bandeira ?? "jerusalem", b.corB, top[0], top[1], 0.55 * s, 0.85 * s, (wa[0] - cam.x) > 0 ? -1 : 1, ondula); } }
    else if (a === "mace") { const p1 = ponta(0.6), c0 = cabo(0.08); traco(g, [c0, p1], 0.04 * s, "#5a4a3a"); g.fillStyle = "#8a9098"; g.strokeStyle = INK; g.lineWidth = 1.5; g.beginPath(); g.arc(p1[0], p1[1], 0.09 * s, 0, 7); g.fill(); g.stroke(); }
    else if (a === "shovel") { const p1 = ponta(1.0), c0 = cabo(0.35); traco(g, [c0, p1], 0.035 * s, "#7a5530"); const q = ponta(1.0), r = ponta(1.32), lx = (r[1] - q[1]) * 0.55, ly = -(r[0] - q[0]) * 0.55;
      g.fillStyle = "#6a6258"; g.strokeStyle = INK; g.lineWidth = Math.max(1.5, 0.02 * s); g.beginPath(); g.moveTo(q[0] + lx, q[1] + ly); g.lineTo(r[0] + lx * 0.8, r[1] + ly * 0.8); g.lineTo(r[0] - lx * 0.8, r[1] - ly * 0.8); g.lineTo(q[0] - lx, q[1] - ly); g.closePath(); g.fill(); g.stroke(); }
    else if (a === "lantern") { const c0 = ponta(0.05); traco(g, [w, c0], 0.02 * s, "#3a3028"); const lx = c0[0], ly = c0[1] + 0.16 * s; g.fillStyle = "#2a2420"; g.strokeStyle = INK; g.lineWidth = Math.max(1.2, 0.015 * s); g.fillRect(lx - 0.07 * s, ly - 0.1 * s, 0.14 * s, 0.2 * s); g.strokeRect(lx - 0.07 * s, ly - 0.1 * s, 0.14 * s, 0.2 * s);
      g.fillStyle = "#ffd070"; g.fillRect(lx - 0.045 * s, ly - 0.07 * s, 0.09 * s, 0.14 * s); g.save(); g.globalCompositeOperation = "lighter"; const gr = g.createRadialGradient(lx, ly, 0, lx, ly, 0.9 * s); gr.addColorStop(0, "rgba(255,200,110,0.55)"); gr.addColorStop(1, "rgba(255,140,40,0)"); g.fillStyle = gr; g.beginPath(); g.arc(lx, ly, 0.9 * s, 0, 7); g.fill(); g.restore(); }
    else if (a === "pastoral") { const p1 = ponta(1.5), c0 = cabo(0.6); traco(g, [c0, p1], 0.035 * s, "#c9a24a"); const m = ponta(1.38), lx = (p1[1] - c0[1]), ly = -(p1[0] - c0[0]), ll = Math.hypot(lx, ly) || 1; traco(g, [[m[0] + lx / ll * 0.13 * s, m[1] + ly / ll * 0.13 * s], [m[0] - lx / ll * 0.13 * s, m[1] - ly / ll * 0.13 * s]], 0.035 * s, "#c9a24a"); }
    else if (a === "chain") { const p1 = ponta(0.7); g.save(); g.strokeStyle = "#5a5a5e"; g.lineWidth = Math.max(1.5, 0.018 * s); for (let k = 0; k < 7; k++) { const x = w[0] + (p1[0] - w[0]) * k / 7, y = w[1] + (p1[1] - w[1]) * k / 7 + Math.sin(k * 1.4) * 0.03 * s; g.beginPath(); g.ellipse(x, y, 0.035 * s, 0.022 * s, k, 0, 7); g.stroke(); } g.restore(); }
    else if (a === "pickaxe") { const p1 = ponta(0.78), c0 = cabo(0.1); traco(g, [c0, p1], 0.038 * s, "#7a5530"); const q = ponta(0.74), lx = (p1[1] - c0[1]), ly = -(p1[0] - c0[0]), ll = Math.hypot(lx, ly) || 1, ux = lx / ll, uy = ly / ll, dx = (p1[0] - c0[0]) / ll, dy = (p1[1] - c0[1]) / ll;
      g.fillStyle = "#8a9098"; g.strokeStyle = INK; g.lineWidth = Math.max(1.5, 0.02 * s); g.beginPath(); g.moveTo(q[0] + ux * 0.3 * s - dx * 0.08 * s, q[1] + uy * 0.3 * s - dy * 0.08 * s); g.quadraticCurveTo(q[0] + dx * 0.08 * s, q[1] + dy * 0.08 * s, q[0] - ux * 0.3 * s - dx * 0.08 * s, q[1] - uy * 0.3 * s - dy * 0.08 * s); g.lineTo(q[0] - ux * 0.05 * s, q[1] - uy * 0.05 * s); g.lineTo(q[0] + ux * 0.05 * s, q[1] + uy * 0.05 * s); g.closePath(); g.fill(); g.stroke(); }
    else if (a === "staff") { const p1 = ponta(1.3), c0 = cabo(0.7); traco(g, [c0, p1], 0.035 * s, "#7a5a3a"); }
    else if (a === "book") { g.fillStyle = "#6a1a1a"; g.strokeStyle = INK; g.lineWidth = Math.max(1.5, 0.02 * s); g.fillRect(w[0] - 0.13 * s, w[1] - 0.16 * s, 0.26 * s, 0.2 * s); g.strokeRect(w[0] - 0.13 * s, w[1] - 0.16 * s, 0.26 * s, 0.2 * s); g.fillStyle = "#c9a24a"; g.fillRect(w[0] - 0.03 * s, w[1] - 0.1 * s, 0.06 * s, 0.08 * s); }
    else if (a === "cup") { g.fillStyle = "#c9a24a"; g.strokeStyle = INK; g.lineWidth = 1.5; g.beginPath(); g.moveTo(w[0] - 0.06 * s, w[1] - 0.16 * s); g.lineTo(w[0] + 0.06 * s, w[1] - 0.16 * s); g.lineTo(w[0] + 0.02 * s, w[1] - 0.04 * s); g.lineTo(w[0] - 0.02 * s, w[1] - 0.04 * s); g.closePath(); g.fill(); g.stroke(); }
    else if (a === "rope" && b.corda) { const pz = P(cam, b.corda[0], b.corda[1], b.corda[2]); g.strokeStyle = "#c9a870"; g.lineWidth = Math.max(2, 0.025 * s); g.beginPath(); g.moveTo(w[0], w[1]); g.quadraticCurveTo((w[0] + pz[0]) / 2, Math.max(w[1], pz[1]) + 0.15 * s, pz[0], pz[1]); g.stroke(); }
  };
  const escudo = () => { if (!b.escudo || !o.shield) return; const m = S.elL, wv = S.waL, cx = (m[0] + wv[0] * 2) / 3, cy = (m[1] + wv[1] * 2) / 3, r = 0.44 * s, gg = b.giro ?? 0, rx = r * (0.3 + 0.7 * Math.abs(Math.cos(gg))), c2 = o.shieldB ?? "#e8dcc0";
    if (o.kite) { const k = rx / r; g.save(); g.translate(cx, cy + 0.12 * s); g.beginPath(); g.moveTo(-0.34 * s * k, -0.42 * s); g.quadraticCurveTo(0, -0.52 * s, 0.34 * s * k, -0.42 * s); g.quadraticCurveTo(0.36 * s * k, 0.1 * s, 0, 0.62 * s); g.quadraticCurveTo(-0.36 * s * k, 0.1 * s, -0.34 * s * k, -0.42 * s); g.closePath();
      g.fillStyle = o.shield; g.fill(); g.save(); g.clip(); g.fillStyle = c2; if (o.shieldP === 5) { g.fillRect(-0.05 * s, -0.55 * s, 0.1 * s, 1.2 * s); g.fillRect(-0.4 * s, -0.22 * s, 0.8 * s, 0.1 * s); } else if (o.shieldP === 6) { g.fillRect(-0.4 * s, -0.6 * s, 0.8 * s, 0.32 * s); } else if (o.shieldP === 7) { g.fillRect(-0.04 * s, -0.36 * s, 0.08 * s, 0.5 * s); g.fillRect(-0.2 * s, -0.16 * s, 0.4 * s, 0.08 * s); }
      g.restore(); g.strokeStyle = INK; g.lineWidth = 0.035 * s; g.stroke(); g.fillStyle = "#9aa2ac"; g.beginPath(); g.arc(0, -0.08 * s, 0.05 * s, 0, 7); g.fill(); g.stroke(); g.restore(); return; }
    g.save(); g.translate(cx, cy); g.fillStyle = o.shield; g.strokeStyle = INK; g.lineWidth = 0.035 * s; g.beginPath(); g.ellipse(0, 0, rx, r, 0, 0, 7); g.fill(); g.save(); g.clip();
    const pat = o.shieldP ?? 0; g.fillStyle = c2; if (pat === 1) { g.fillRect(0, -r, rx, r); g.fillRect(-rx, 0, rx, r); } else if (pat === 2) { g.beginPath(); g.ellipse(0, 0, rx * 0.62, r * 0.62, 0, 0, 7); g.fill(); g.fillStyle = o.shield; g.beginPath(); g.ellipse(0, 0, rx * 0.4, r * 0.4, 0, 0, 7); g.fill(); }
    else if (pat === 3) for (const k of [-0.5, 0, 0.5]) g.fillRect(k * rx - 0.08 * rx, -r, 0.16 * rx, 2 * r); else if (pat === 4) { g.strokeStyle = c2; g.lineWidth = 0.09 * r; for (let k = 0; k < 6; k++) { const a = (k * Math.PI) / 3; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * rx, Math.sin(a) * r); g.stroke(); } } else g.fillRect(-rx, -0.11 * r, 2 * rx, 0.22 * r);
    g.restore(); g.strokeStyle = INK; g.lineWidth = 0.035 * s; g.beginPath(); g.ellipse(0, 0, rx, r, 0, 0, 7); g.stroke(); g.fillStyle = "#9aa2ac"; g.beginPath(); g.ellipse(0, 0, 0.2 * rx, 0.2 * r, 0, 0, 7); g.fill(); g.stroke(); g.restore(); };
  // tronco (ou túnica comprida) entre o quadril e o pescoço
  const tronco = () => { const h = S.hips, n = S.neck, sL = S.shL, sR = S.shR, hL = S.hiL, hR = S.hiR, ax = n[0] - h[0], ay = n[1] - h[1], L = Math.hypot(ax, ay) || 1, px = -ay / L, py = ax / L;
    const larg = Math.max(Math.hypot(sL[0] - sR[0], sL[1] - sR[1]) * 0.62, 0.15 * s), lh = Math.max(Math.hypot(hL[0] - hR[0], hL[1] - hR[1]) * 0.9, 0.13 * s) * (o.build === "stout" ? 1.35 : 1.12);
    const pts: number[][] = []; const N = 14; for (let i = 0; i <= N; i++) { const a = Math.PI * (i / N); const t = (1 - Math.cos(a)) / 2, w = (lh + (larg - lh) * t) * (0.86 + 0.28 * Math.sin(a)); pts.push([h[0] + ax * t * 1.04 + px * w, h[1] + ay * t * 1.04 + py * w]); }
    for (let i = N; i >= 0; i--) { const a = Math.PI * (i / N); const t = (1 - Math.cos(a)) / 2, w = (lh + (larg - lh) * t) * (0.86 + 0.28 * Math.sin(a)); pts.push([h[0] + ax * t * 1.04 - px * w, h[1] + ay * t * 1.04 - py * w]); }
    pts.push([h[0] - px * lh, h[1] + 0.08 * s - py * lh], [h[0] + px * lh, h[1] + 0.08 * s + py * lh]);
    if (o.dress) { const kL = S.knL, kR = S.knR, by = Math.max(kL[1], kR[1]) + 0.12 * s; g.fillStyle = o.dress; g.strokeStyle = INK; g.lineWidth = 0.035 * s; g.beginPath(); g.moveTo(h[0] - px * lh * 0.9, h[1] - py * lh); g.lineTo(Math.min(kL[0], kR[0]) - 0.16 * s, by); g.lineTo(Math.max(kL[0], kR[0]) + 0.16 * s, by); g.lineTo(h[0] + px * lh * 0.9, h[1] + py * lh); g.closePath(); g.fill(); g.stroke(); }
    if (o.cloak) { g.fillStyle = o.cloak; g.beginPath(); g.moveTo(sL[0], sL[1]); g.lineTo(sR[0], sR[1]); g.lineTo(h[0] + px * lh * 1.4, h[1] + 0.45 * s); g.lineTo(h[0] - px * lh * 1.4, h[1] + 0.45 * s); g.closePath(); g.fill(); g.strokeStyle = INK; g.lineWidth = 0.03 * s; g.stroke(); }
    // mochila do sobrevivente: atrás do tronco (de frente aparece pelos lados; de costas, por cima)
    const moch = (o as any).mochila as string | undefined, costas = Math.cos(b.giro ?? 0) < -0.2, mc = [h[0] + ax * 0.55, h[1] + ay * 0.55];
    const desMoch = (k: number) => { g.save(); g.translate(mc[0], mc[1]); g.rotate(Math.atan2(ay, ax) + Math.PI / 2); const w2 = larg * 1.05 * k, h2 = 0.42 * s; g.fillStyle = moch!; g.strokeStyle = INK; g.lineWidth = 0.035 * s;
      g.beginPath(); g.roundRect(-w2, -h2 / 2, w2 * 2, h2, 0.08 * s); g.fill(); g.stroke(); g.fillStyle = shade(moch!, 0.75); g.beginPath(); g.roundRect(-w2 * 0.7, h2 * 0.02, w2 * 1.4, h2 * 0.4, 0.05 * s); g.fill(); g.stroke();
      g.strokeStyle = "#2a2018"; g.lineWidth = 0.025 * s; g.beginPath(); g.moveTo(-w2 * 0.5, -h2 / 2); g.lineTo(-w2 * 0.5, h2 / 2); g.moveTo(w2 * 0.5, -h2 / 2); g.lineTo(w2 * 0.5, h2 / 2); g.stroke();
      g.fillStyle = "#6a5a40"; g.beginPath(); g.ellipse(0, -h2 / 2 - 0.05 * s, w2 * 0.9, 0.07 * s, 0, 0, 7); g.fill(); g.stroke(); g.restore(); };
    if (moch && !costas) desMoch(1.18);
    const gr = g.createLinearGradient(h[0] - px * lh, h[1], h[0] + px * lh, h[1]); gr.addColorStop(0, o.jacket); gr.addColorStop(1, shade(o.jacket, 0.72));
    g.fillStyle = gr; g.strokeStyle = INK; g.lineWidth = 0.04 * s; g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.closePath(); g.fill(); g.stroke();
    if (moch && costas) desMoch(1.0);
    if ((o as any).alca && !costas) for (const k of [-0.55, 0.55]) traco(g, [[n[0] + px * larg * k, n[1] + py * larg * k], [h[0] + ax * 0.3 + px * lh * k * 1.3, h[1] + ay * 0.3 + py * lh * k * 1.3]], 0.035 * s, (o as any).alca, false);
    if (o.belt) traco(g, [[h[0] + ax * 0.18 + px * lh * 1.02, h[1] + ay * 0.18 + py * lh * 1.02], [h[0] + ax * 0.18 - px * lh * 1.02, h[1] + ay * 0.18 - py * lh * 1.02]], 0.05 * s, o.belt, false);
    if (o.sash) traco(g, [[h[0] + ax * 0.9 + px * larg * 0.8, h[1] + ay * 0.9 + py * larg * 0.8], [h[0] + ax * 0.2 - px * lh, h[1] + ay * 0.2 - py * lh]], 0.06 * s, o.sash, false);
    if (o.fur) for (let k = -4; k <= 4; k++) { const t = k / 4; g.fillStyle = o.fur; g.strokeStyle = INK; g.lineWidth = 0.015 * s; g.beginPath(); g.ellipse(n[0] + px * larg * 0.9 * t - ax * 0.05, n[1] + py * larg * 0.9 * t - ay * 0.05 + Math.abs(t) * 0.02 * s, 0.07 * s, 0.05 * s, 0, 0, 7); g.fill(); g.stroke(); }
    if (o.cross) { traco(g, [[n[0] - ax * 0.35, n[1] - ay * 0.35], [n[0] - ax * 0.55, n[1] - ay * 0.55]], 0.03 * s, "#d9a441", false); }
    if (o.cruz && (b.giro === undefined || Math.cos(b.giro) > 0.2)) { const c0 = [h[0] + ax * 0.55, h[1] + ay * 0.55], L0 = 0.16 * s, wv = 0.055 * s; traco(g, [[c0[0] - ax * 0.28, c0[1] - ay * 0.28], [c0[0] + ax * 0.28, c0[1] + ay * 0.28]], wv, o.cruz, false); traco(g, [[c0[0] - px * L0, c0[1] - py * L0], [c0[0] + px * L0, c0[1] + py * L0]], wv, o.cruz, false);
      if (o.cruzJ) for (const [ka, kp] of [[0.16, 0.1], [0.16, -0.1], [-0.16, 0.1], [-0.16, -0.1]] as [number, number][]) { const q = [c0[0] + ax * ka + px * kp * s * 1.6, c0[1] + ay * ka + py * kp * s * 1.6]; traco(g, [[q[0] - 0.03 * s, q[1]], [q[0] + 0.03 * s, q[1]]], 0.02 * s, o.cruz, false); traco(g, [[q[0], q[1] - 0.03 * s], [q[0], q[1] + 0.03 * s]], 0.02 * s, o.cruz, false); } }
  };
  // ordem: o que está mais longe primeiro
  const frente = b.giro ? Math.cos(b.giro) : 1, ordem: [number, () => void][] = [[prof("knL"), () => perna("L")], [prof("knR"), () => perna("R")], [prof("chest") + 0.001, tronco],
    [prof("elL") - (b.escudo ? 0.3 : 0), () => { braco("L"); arma("L", b.armaE ?? null); escudo(); }], [prof("elR"), () => { braco("R"); arma("R", b.arma ?? null); }]];
  ordem.sort((a, c) => c[0] - a[0]).forEach((it) => it[1]());
  // cabeça
  const hd = S.head, ang = Math.atan2(S.head[0] - S.neck[0], -(S.head[1] - S.neck[1])), k = (CARD_H * (b.esc ?? 1) * s) / 1000, tier = k > 0.55 ? 1 : k > 0.28 ? 0.6 : 0.35;
  const facing = (Math.abs(Math.sin(b.giro ?? 0)) > 0.35 ? (Math.sin(b.giro ?? 0) > 0 ? 1 : -1) : 0) as -1 | 0 | 1;
  const c = cabeca(o, b.id, { expr: b.expr ?? "neutral", look: (b.look ?? 0) + facing * 0.5, blink: b.blink ?? 0, facing }, tier);
  const cy = hd[1] - 0.2 * s; g.save(); g.translate(hd[0], cy); g.rotate(ang * 0.7 + (b.tremor ? Math.sin(b.t * 40) * 0.03 : 0)); g.drawImage(c, -300 * k, -500 * k, 600 * k, 1000 * k); g.restore();
  void frente;
};
/** pano de bandeira (2D) preso no topo do mastro */
const desenhaPano = (g: CanvasRenderingContext2D, tipo: string, c0: string | undefined, x: number, y: number, w: number, h: number, lado: number, ond: number) => {
  g.save(); g.translate(x, y); g.scale(lado, 1); g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(w * 0.5, ond, w, 0); g.lineTo(w, h * (tipo === "aguia" || tipo === "liso" ? 0.75 : 1)); if (tipo === "aguia" || tipo === "liso") { g.lineTo(w * 0.5, h); } g.quadraticCurveTo(w * 0.5, h + ond, 0, h); g.closePath();
  const fundo = tipo === "jerusalem" || tipo === "cruzV" ? "#f4efe2" : tipo === "templo" ? "#f4efe2" : tipo === "papal" ? "#a81e22" : tipo === "spoleto" ? "#e8c040" : tipo === "franco" ? "#1e3a7a" : tipo === "bulgaro" ? "#f4efe2" : c0 ?? "#e8c040"; g.fillStyle = fundo; g.fill(); g.save(); g.clip();
  if (tipo === "templo") { g.fillStyle = "#141414"; g.fillRect(0, -h, w, h * 1.4); } else if (tipo === "jerusalem") { g.fillStyle = "#d8a83a"; g.fillRect(w * 0.42, h * 0.2, w * 0.16, h * 0.6); g.fillRect(w * 0.2, h * 0.42, w * 0.6, h * 0.14); for (const [a, c] of [[0.22, 0.24], [0.78, 0.24], [0.22, 0.74], [0.78, 0.74]]) { g.fillRect(w * a - w * 0.03, h * c - h * 0.06, w * 0.06, h * 0.12); g.fillRect(w * a - w * 0.08, h * c - h * 0.02, w * 0.16, h * 0.04); } }
  else if (tipo === "cruzV") { g.fillStyle = "#b01e1e"; g.fillRect(w * 0.4, h * 0.12, w * 0.2, h * 0.76); g.fillRect(w * 0.15, h * 0.38, w * 0.7, h * 0.16); } else if (tipo === "aguia") { g.fillStyle = "#6a1a10"; g.beginPath(); g.moveTo(w * 0.5, h * 0.2); g.lineTo(w * 0.1, h * 0.32); g.lineTo(w * 0.3, h * 0.45); g.lineTo(w * 0.42, h * 0.62); g.lineTo(w * 0.5, h * 0.55); g.lineTo(w * 0.58, h * 0.62); g.lineTo(w * 0.7, h * 0.45); g.lineTo(w * 0.9, h * 0.32); g.closePath(); g.fill(); }
  else if (tipo === "papal") { g.strokeStyle = "#e8c040"; g.lineWidth = w * 0.09; for (const sd of [-1, 1]) { g.beginPath(); g.moveTo(w * (0.5 - sd * 0.28), h * 0.2); g.lineTo(w * (0.5 + sd * 0.24), h * 0.8); g.stroke(); g.beginPath(); g.arc(w * (0.5 - sd * 0.3), h * 0.18, w * 0.09, 0, 7); g.stroke(); g.fillStyle = "#e8c040"; g.fillRect(w * (0.5 + sd * 0.24) - w * 0.06, h * 0.74, w * 0.12, h * 0.06); } }
  else if (tipo === "spoleto") { g.fillStyle = "#a81e22"; g.fillRect(w * 0.5, 0, w * 0.5, h * 1.2); g.fillStyle = "#141414"; g.beginPath(); g.arc(w * 0.5, h * 0.45, w * 0.16, 0, 7); g.fill(); }
  else if (tipo === "franco") { g.fillStyle = "#e8c040"; g.beginPath(); g.moveTo(w * 0.5, h * 0.18); g.lineTo(w * 0.12, h * 0.3); g.lineTo(w * 0.3, h * 0.44); g.lineTo(w * 0.42, h * 0.66); g.lineTo(w * 0.5, h * 0.58); g.lineTo(w * 0.58, h * 0.66); g.lineTo(w * 0.7, h * 0.44); g.lineTo(w * 0.88, h * 0.3); g.closePath(); g.fill(); g.beginPath(); g.arc(w * 0.5, h * 0.16, w * 0.06, 0, 7); g.fill(); }
  else if (tipo === "bulgaro") { g.fillStyle = "#2a6a3a"; g.fillRect(0, h * 0.34, w, h * 0.33); g.fillStyle = "#b01e1e"; g.fillRect(0, h * 0.67, w, h * 0.5); }
  g.restore(); g.strokeStyle = INK; g.lineWidth = Math.max(1.5, w * 0.04); g.stroke(); g.restore(); };
const fogoMao = (g: CanvasRenderingContext2D, p: number[], s: number) => { const t = performance.now(); g.save(); g.globalCompositeOperation = "lighter"; const gr = g.createRadialGradient(p[0], p[1] - 0.12 * s, 0, p[0], p[1] - 0.12 * s, 0.3 * s); gr.addColorStop(0, "rgba(255,230,150,0.95)"); gr.addColorStop(0.5, "rgba(255,130,40,0.6)"); gr.addColorStop(1, "rgba(200,40,10,0)"); g.fillStyle = gr; g.beginPath(); g.ellipse(p[0], p[1] - 0.12 * s, 0.13 * s, 0.26 * s, 0, 0, 7); g.fill(); g.restore(); void t; };

// ---------------- cavalos e ovelhas 3D (Quaternius, CC0), desenhados com contorno ----------------
type Bicho = { modelo: THREE.Group; mixer: THREE.AnimationMixer; clips: Map<string, THREE.AnimationClip>; acao?: THREE.AnimationAction };
const BICHOS = new Map<string, Promise<THREE.Group>>(), PRONTOS = new Map<string, THREE.Group>();
let R3: THREE.WebGLRenderer | null = null, CENA3: THREE.Scene | null = null, CAM3: THREE.PerspectiveCamera | null = null;
const modelo = (n: string) => { let p = BICHOS.get(n); if (!p) { p = new FBXLoader().loadAsync(`assets/anim/${n}.fbx`).then((m) => { m.traverse((o: any) => { if (o.isMesh) { const mats = Array.isArray(o.material) ? o.material : [o.material]; o.material = mats.map((mm: any) => new THREE.MeshToonMaterial({ color: mm.color ?? new THREE.Color("#8a6a4a") })); if (o.material.length === 1) o.material = o.material[0]; } }); PRONTOS.set(n, m); return m; }); BICHOS.set(n, p); } return p; };
export const carregarBichos = async () => { await Promise.all(["Horse", "Sheep", "Cow", "Pig"].map(modelo)); };
const INST = new Map<string, Bicho>();
export type Animal = { tipo: "Horse" | "Sheep" | "Cow" | "Pig"; id: number; x: number; z: number; giro: number; clip: string; t: number; esc?: number; cor?: string };
/** desenha um grupo de animais (renderizado em 3D com a mesma câmera da cena) num canvas transparente */
export const desenhaAnimais = (lista: Animal[], cam: Cam) => {
  if (!R3) { R3 = new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true }); R3.setPixelRatio(1); R3.setSize(VW, VH, false); R3.outputColorSpace = THREE.SRGBColorSpace;
    CENA3 = new THREE.Scene(); CENA3.add(new THREE.HemisphereLight("#fff4e0", "#5a4a3a", 1.4)); const d = new THREE.DirectionalLight("#fff0d8", 2.2); d.position.set(-3, 6, 4); CENA3.add(d); CAM3 = new THREE.PerspectiveCamera(30, VW / VH, 0.1, 500); }
  for (const a of lista) { const k = a.tipo + a.id; let bi = INST.get(k); if (!bi) { const m = PRONTOS.get(a.tipo); if (!m) continue; const cl = skClone(m) as THREE.Group;
      if (a.cor) cl.traverse((o: any) => { if (o.isMesh && !Array.isArray(o.material)) { o.material = o.material.clone(); if (o.material.color.getHSL({ h: 0, s: 0, l: 0 }).l < 0.6) o.material.color.set(a.cor); } });
      bi = { modelo: cl, mixer: new THREE.AnimationMixer(cl), clips: new Map(m.animations.map((c) => [c.name.replace("Armature|", ""), c])) }; INST.set(k, bi); }
    const c = bi.clips.get(a.clip)!; if (bi.acao?.getClip() !== c) { bi.mixer.stopAllAction(); bi.acao = bi.mixer.clipAction(c); bi.acao.play(); } bi.acao!.time = ((a.t % c.duration) + c.duration) % c.duration; bi.mixer.update(0);
    const e = (a.esc ?? 1) * (a.tipo === "Horse" ? 0.0024 : a.tipo === "Cow" ? 0.0023 : a.tipo === "Pig" ? 0.0019 : 0.0021); bi.modelo.scale.setScalar(e); bi.modelo.position.set(a.x, 0, -a.z); bi.modelo.rotation.y = a.giro; CENA3!.add(bi.modelo); }
  const vf = (2 * Math.atan(Math.tan((cam.fov * Math.PI) / 360) * (VH / VW)) * 180) / Math.PI; CAM3!.fov = vf; CAM3!.position.set(cam.x, cam.y, -cam.z); CAM3!.lookAt(cam.x, cam.y, -cam.z - 10); CAM3!.setViewOffset(VW, VH, 0, -(cam.shift ?? 0), VW, VH); CAM3!.updateProjectionMatrix();
  R3!.setClearColor(0x000000, 0); R3!.render(CENA3!, CAM3!); for (const a of lista) { const bi = INST.get(a.tipo + a.id); if (bi) CENA3!.remove(bi.modelo); }
  return R3!.domElement;
};
/** contorno de tinta em volta de uma imagem com fundo transparente */
export const comContorno = (g: CanvasRenderingContext2D, img: CanvasImageSource, w = 3) => { g.save(); g.filter = `drop-shadow(${w}px 0 0 ${INK}) drop-shadow(-${w}px 0 0 ${INK}) drop-shadow(0 ${w}px 0 ${INK}) drop-shadow(0 -${w}px 0 ${INK})`; g.drawImage(img, 0, 0); g.restore(); };
void hash;
