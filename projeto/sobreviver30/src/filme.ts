// "Could You Survive 30 Days as a Medieval Peasant?" — 16:9, estilo PlayStation 1
import * as THREE from "three";
import { carregar, ator, posa, bicho, desenha3D, g, u, ui, tela, LW, LH, VW, VH, tex, Visual } from "./ps1";
import { cenario, Clima } from "./cenas";
import { sprite2D, roupa, carregarMocap } from "./bonecos2d";
let camYaw = 0, clima: Clima = "dia";
const TINTA: Record<string, string> = { dia: "#ffffff", manha: "#f8ece0", tarde: "#f8e0c8", nublado: "#e4e4e4", chuva: "#c0c8d4", noite: "#8890c0", interior: "#f8e4d0" };
const EXPR: Record<string, string> = { Idle_No_Loop: "fear", Hit_Chest: "fear", Hit_Knockback: "fear", Spell_Simple_Shoot: "shout", Punch_Jab: "shout", Punch_Cross: "shout", Idle_Talking_Loop: "neutral", Consume: "smile", Yes: "smile", Dance_Loop: "smile", Zombie_Scratch: "nervous", Sprint_Loop: "fear", Idle_FoldArms_Loop: "stern", Idle_Rail_Call: "sad", Fixing_Kneeling: "sad" };
const IDS = new Map<string, number>(); const idDe = (k: string) => { let i = IDS.get(k); if (i === undefined) { i = 500 + IDS.size * 7; IDS.set(k, i); } return i; };
import PAL from "../som/palavras.json";
import FALAS_J from "../som/falas.json";

type Pw = { w: string; s: number; e: number }; const OFF = 0.5;
const FR: Pw[][] = []; { let c: Pw[] = []; for (const p of PAL as Pw[]) { c.push(p); if (/[.?!]$/.test(p.w)) { FR.push(c); c = []; } } if (c.length) FR.push(c); }
const F = (i: number) => FR[i][0].s + OFF; const norm = (s: string) => s.toLowerCase().replace(/[^a-z]/g, "");
const W = (i: number, k: string) => { const l = FR[i].find((p) => norm(p.w) === k); if (!l) throw new Error(`"${k}" não está na frase ${i}`); return l.s + OFF; };
export const FIM = FR[FR.length - 1].slice(-1)[0].e + OFF, DUR = Math.ceil(FIM + 4);
const FALAS: { t0: number; t1: number; quem: number; texto: string }[] = FALAS_J as any; const FL = (q: number) => FALAS.find((f) => f.quem === q)!.t0 - 0.3;
const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a: number, b: number, k: number) => a + (b - a) * k, ease = (k: number) => k * k * (3 - 2 * k);
const hash = (n: number) => { const x = Math.sin(n * 91.7 + 13.3) * 43758.5453; return x - Math.floor(x); };
// ---------------- elenco ----------------
const V: Record<string, Visual> = {
  voce: { tunica: "#6a7a3a", pele: "#e8b890", cab: "capuz", corCab: "#5a4a2a", olhos: 2 }, mae: { tunica: "#8a5a4a", pele: "#e8c0a0", cab: "veu", corCab: "#e8e0d0", olhos: 1 },
  pai: { tunica: "#5a5a6a", pele: "#d8a880", cab: "cabelo", corCab: "#4a3a2a", barba: "#4a3a2a", olhos: 1 }, irma: { tunica: "#9a7a3a", pele: "#f0c8a8", cab: "touca", corCab: "#d8c8a8", esc: 0.75, olhos: 2 },
  reeve: { tunica: "#8a2a1a", pele: "#e0b088", cab: "chapeu", corCab: "#3a2a1a", barba: "#6a4a2a", olhos: 1 }, padre: { tunica: "#1a1a1a", pele: "#e8c0a0", cab: "careca", olhos: 2 },
  barbeiro: { tunica: "#6a6a5a", pele: "#e0b890", cab: "touca", corCab: "#8a2a2a", avental: "#d8d0b8", barba: "#2a2018", olhos: 2 }, curandeira: { tunica: "#4a5a3a", pele: "#d8b090", cab: "veu", corCab: "#6a5a4a", olhos: 1 },
  moleiro: { tunica: "#c8c0a8", pele: "#f0c0a0", cab: "touca", corCab: "#e8e0d0", avental: "#f4f0e8", esc: 1.12, olhos: 1 }, mordomo: { tunica: "#1e3a6a", pele: "#e8c0a0", cab: "chapeu", corCab: "#1a1a2a", olhos: 1 },
  escrivao: { tunica: "#3a2a4a", pele: "#e8c8a8", cab: "careca", olhos: 2 }, cervejeira: { tunica: "#7a3a2a", pele: "#f0c8a0", cab: "veu", corCab: "#f0e8d8", avental: "#d8c8a8", olhos: 1 },
  jogador: { tunica: "#3a4a2a", pele: "#c89870", cab: "capuz", corCab: "#2a3a20", barba: "#2a1a10", olhos: 2 }, mercador: { tunica: "#8a1a4a", pele: "#e0b890", cab: "chapeu", corCab: "#e8c040", barba: "#6a5a4a", olhos: 1 },
  vizinho: { tunica: "#4a6a7a", pele: "#e0b088", cab: "capuz", corCab: "#3a4a5a", barba: "#8a6a3a", olhos: 2 }, doente: { tunica: "#7a7060", pele: "#c8c0a0", cab: "cabelo", corCab: "#5a4a3a", olhos: 1 },
  senhor: { tunica: "#6a1a2a", pele: "#f0c8a8", cab: "coroa", barba: "#c8a050", olhos: 1, manto: "#e8c040" },
};
const POVO = ["#7a6a4a", "#5a6a4a", "#8a5a3a", "#6a5a6a", "#4a5a6a", "#9a7a4a", "#6a4a3a", "#5a5a3a"];
const povo = (i: number): Visual => ({ tunica: POVO[i % 8], pele: ["#e8b890", "#d8a880", "#f0c8a8", "#c89870"][i % 4], cab: (["capuz", "cabelo", "touca", "veu", "chapeu"] as const)[i % 5], corCab: ["#4a3a2a", "#6a5a3a", "#e0d8c8", "#3a2a1a"][i % 4], barba: i % 3 === 0 ? "#5a4a3a" : undefined, olhos: 1 + (i % 2) });
// ---------------- cena do plano ----------------
type Cmd = (S: Sc, t: number, lt: number) => void;
class Sc { objs: THREE.Object3D[] = []; constructor(public cena: THREE.Scene, public t: number, public lt: number) {}
  p(k: string, v: Visual, clip: string, x: number, z: number, rot = 0, ex: { y?: number; anda?: [number, number, number, number?]; tc?: number; expr?: string } = {}) { let px = x, pz = z, cl = clip, tt = this.t + hash(k.length) * 3;
    if (ex.anda) { const [x1, z1, t0, vel = 1.25] = ex.anda, L = Math.hypot(x1 - x, z1 - z), k2 = clamp((this.lt - t0) * vel / L); px = lerp(x, x1, k2); pz = lerp(z, z1, k2); if (k2 > 0 && k2 < 1) { cl = vel > 2 ? "Sprint_Loop" : "Walk_Loop"; rot = Math.atan2(x1 - x, z1 - z); tt = this.lt * (vel > 2 ? 1.2 : 1); } }
    if (ex.tc !== undefined) tt = this.lt - ex.tc; const id = idDe(k); const giro = rot - camYaw;
    const b: any = { o: roupa(v, id), id, clip: cl, t: tt, loop: /Loop$/.test(cl), giro, expr: ex.expr ?? EXPR[cl] ?? "neutral", y: 0, wx: px, wy: 0, wz: pz };
    if (cl === "LayToIdle") Object.assign(b, { clip: "Death01", t: 2.36, loop: false, deitado: 1, giro: Math.PI / 2, expr: "dazed", wy: Math.max(0, (ex.y ?? 0)) });
    else if (cl.startsWith("Sitting")) Object.assign(b, { sentado: true, y: 0.46, wy: Math.max(0, (ex.y ?? 0) + 0.46) - 0.46 });
    else if (/Loop$/.test(cl) === false && ex.tc === undefined) b.t = (tt % 1.2);
    const s2 = sprite2D(k, b, TINTA[clima] ?? "#ffffff"); this.add(s2.spr); this.add(s2.sombra); }
  b(k: string, tipo: string, clip: string, x: number, z: number, rot = 0, corP?: string) { const a = bicho(k, tipo, corP); const c = a.clips.get(clip) ?? [...a.clips.values()][0]; if (a.acao?.getClip() !== c) { a.mixer.stopAllAction(); a.acao = a.mixer.clipAction(c); a.acao.play(); } a.acao!.time = (this.t + hash(k.length)) % c.duration; a.mixer.update(0); a.obj.position.set(x, 0, z); a.obj.rotation.y = rot; this.add(a.obj); }
  add(o: THREE.Object3D) { if (o.parent !== this.cena) this.cena.add(o); o.visible = true; this.objs.push(o); }
  povo(n: number, x0: number, x1: number, z0: number, z1: number, seed: number, clip = "Idle_Loop", rot = 0, f?: (i: number) => string) { for (let i = 0; i < n; i++) this.p("pv" + seed + "_" + i, povo(seed + i), f ? f(i) : clip, lerp(x0, x1, hash(seed + i * 7.1)), lerp(z0, z1, hash(seed + i * 3.3)), rot + (hash(i * 5 + seed) - 0.5) * 0.8); } }
// ---------------- câmera ----------------
type Mov = "in" | "out" | "esq" | "dir" | "sobe" | "fixo" | "voa" | "orb";
type Plano = { f: number; w?: string; at?: number; c?: [string, Clima]; alvo: [number, number, number]; d: number; h?: number; yaw?: number; mov: Mov; a: Cmd; mapa?: (t: number) => void; dia?: number; t0?: number; t1?: number; fov?: number; flash?: boolean };
const cam = new THREE.PerspectiveCamera(55, LW / LH, 0.1, 600);
const poeCam = (p: Plano, k: number) => { const e = ease(clamp(k)); let d = p.d, yaw = p.yaw ?? 0, h = p.h ?? 1.6, dx = 0;
  if (p.mov === "in") d = lerp(p.d * 1.25, p.d * 0.85, e); else if (p.mov === "out") d = lerp(p.d * 0.85, p.d * 1.25, e); else if (p.mov === "esq") dx = lerp(0.25, -0.25, e) * p.d; else if (p.mov === "dir") dx = lerp(-0.25, 0.25, e) * p.d;
  else if (p.mov === "sobe") h = lerp(h * 0.6, h * 1.6, e); else if (p.mov === "orb") yaw += lerp(-0.35, 0.35, e); else if (p.mov === "voa") { d = lerp(p.d * 1.4, p.d * 0.9, e); h = lerp(h * 1.3, h * 0.9, e); yaw += lerp(-0.2, 0.2, e); }
  const [ax, ay, az] = p.alvo; cam.position.set(ax + Math.sin(yaw) * d + Math.cos(yaw) * dx, h, az + Math.cos(yaw) * d - Math.sin(yaw) * dx); cam.fov = p.fov ?? 55; cam.updateProjectionMatrix(); cam.lookAt(ax, ay, az); };
// ---------------- mapa pixelado da peste ----------------
const ING: [number, number][] = [[150, 230], [120, 215], [100, 222], [86, 205], [104, 190], [130, 182], [118, 165], [100, 160], [112, 140], [96, 118], [108, 98], [96, 76], [112, 54], [130, 30], [160, 22], [170, 40], [160, 60], [176, 80], [200, 100], [214, 124], [236, 140], [246, 162], [234, 182], [250, 196], [236, 214], [200, 222], [176, 232]];
const CID: Record<string, [number, number, string]> = { melcombe: [160, 226, "MELCOMBE 1348"], bristol: [130, 192, "BRISTOL"], londres: [226, 196, "LONDON"], vila: [178, 210, "YOUR VILLAGE"], york: [196, 108, "YORK"] };
const mapa = (t: number, prog: number, rotulos: string[], navio = false) => { u.fillStyle = "#1a3a5a"; u.fillRect(0, 0, LW, LH); for (let y = 0; y < LH; y += 4) for (let x = (y / 4) % 2 ? 2 : 0; x < LW; x += 8) { u.fillStyle = "#24486a"; u.fillRect(x, y, 2, 1); }
  u.fillStyle = "#4a6a2a"; u.beginPath(); ING.forEach((p, i) => (i ? u.lineTo(p[0] + 60, p[1] + 10) : u.moveTo(p[0] + 60, p[1] + 10))); u.closePath(); u.fill(); u.strokeStyle = "#2a3a18"; u.lineWidth = 2; u.stroke();
  u.save(); u.beginPath(); ING.forEach((p, i) => (i ? u.lineTo(p[0] + 60, p[1] + 10) : u.moveTo(p[0] + 60, p[1] + 10))); u.closePath(); u.clip(); const [mx, my] = CID.melcombe; const R = prog * 260;
  for (let r = 0; r < R; r += 6) { u.fillStyle = `rgba(160,20,20,${0.08 + 0.3 * (1 - r / Math.max(R, 1))})`; u.beginPath(); u.arc(mx + 60, my + 10, r, 0, 7); u.fill(); } u.restore();
  for (const k of rotulos) { const [x, y, n] = CID[k]; u.fillStyle = k === "vila" ? "#ffe040" : "#f0e8d0"; u.fillRect(x + 58, y + 8, 4, 4); pix(n, x + 66, y + 4, 1, k === "vila" ? "#ffe040" : "#f0e8d0"); }
  if (navio) { const k = clamp(t); const x = lerp(140, CID.melcombe[0] + 60, k), y = lerp(262, CID.melcombe[1] + 14, k); u.fillStyle = "#3a2a1a"; u.fillRect(x - 6, y, 12, 3); u.fillStyle = "#e8e0d0"; u.fillRect(x - 1, y - 8, 5, 7); } };
// ---------------- interface em pixel ----------------
const pix = (txt: string, x: number, y: number, esc = 1, corT = "#f0e8d0", sombra = true) => { u.save(); u.font = `${8 * esc}px "DejaVu Sans Mono", monospace`; u.textBaseline = "top"; if (sombra) { u.fillStyle = "#000"; u.fillText(txt, x + esc, y + esc); } u.fillStyle = corT; u.fillText(txt, x, y); u.restore(); };
const BARRAS: Record<number, [number, number, number]> = { 1: [80, 100, 70], 2: [65, 90, 70], 3: [50, 90, 65], 4: [55, 85, 65], 6: [60, 85, 60], 9: [55, 45, 60], 10: [70, 70, 60], 12: [65, 75, 55], 13: [70, 62, 55], 15: [45, 70, 60], 18: [75, 75, 45], 21: [60, 75, 30], 24: [50, 60, 35], 26: [40, 45, 30], 27: [35, 50, 30], 30: [40, 55, 35] };
let barAtual = [80, 100, 70];
const hud = (dia: number, t: number) => { if (!dia) return; const alvo = BARRAS[dia] ?? barAtual; barAtual = barAtual.map((v, i) => lerp(v, alvo[i], 0.04)) as any; if (t > 1990) barAtual = t > 2005 ? [12, 15, 8] : [100, 100, 100];
  u.fillStyle = "rgba(0,0,0,0.55)"; u.fillRect(6, 6, 96, 44); u.strokeStyle = "#c8b080"; u.lineWidth = 1; u.strokeRect(6.5, 6.5, 95, 43); pix(`DAY ${String(dia).padStart(2, " ")}/30`, 10, 9, 1, "#ffe040");
  const nomes = ["HUNGER", "HEALTH", "WARMTH"], cores = ["#e0a030", "#d03030", "#40a0e0"]; for (let i = 0; i < 3; i++) { pix(nomes[i], 10, 20 + i * 9, 0.8, "#d8d0c0", false); u.fillStyle = "#2a2a2a"; u.fillRect(48, 21 + i * 9, 50, 5); u.fillStyle = cores[i]; u.fillRect(48, 21 + i * 9, Math.round(barAtual[i] / 2), 5); } };
const carimboDia = (dia: number, k: number) => { if (k < 0 || k > 2.2) return; const s = k < 0.2 ? 3 - k * 10 : 1, a = clamp((2.2 - k) / 0.4); u.save(); u.globalAlpha = a; u.translate(LW / 2, LH * 0.42); u.scale(s, s); u.fillStyle = "#a01818"; u.fillRect(-58, -18, 116, 36); u.strokeStyle = "#f0e8d0"; u.lineWidth = 2; u.strokeRect(-56, -16, 112, 32); u.font = 'bold 20px "DejaVu Sans Mono", monospace'; u.textAlign = "center"; u.textBaseline = "middle"; u.fillStyle = "#f0e8d0"; u.fillText(`DAY ${dia}`, 0, 1); u.restore(); };
const fala = (t: number) => { const f = FALAS.find((x) => t >= x.t0 - 0.05 && t <= x.t1 + 0.3); if (!f) return; u.save(); u.font = '9px "DejaVu Sans Mono", monospace'; const pal = f.texto.split(" "), lin: string[] = []; let c = ""; for (const w of pal) { const tt = c ? c + " " + w : w; if (u.measureText(tt).width > LW * 0.8 && c) { lin.push(c); c = w; } else c = tt; } lin.push(c);
  const h = lin.length * 11 + 6, y0 = LH - 22 - h; u.fillStyle = "rgba(0,0,30,0.75)"; u.fillRect(LW * 0.08, y0, LW * 0.84, h); u.strokeStyle = "#c8c8e8"; u.strokeRect(LW * 0.08 + 0.5, y0 + 0.5, LW * 0.84 - 1, h - 1); u.textAlign = "center"; u.textBaseline = "top"; lin.forEach((l, i) => { u.fillStyle = "#000"; u.fillText(l, LW / 2 + 1, y0 + 4 + i * 11 + 1); u.fillStyle = "#f0f0ff"; u.fillText(l, LW / 2, y0 + 4 + i * 11); }); u.restore(); };
const titulo = (txt: string, t: number, t0: number, dur = 3, y = LH * 0.2, esc = 2) => { const k = t - t0; if (k < 0 || k > dur) return; u.save(); u.globalAlpha = clamp(k / 0.3) * clamp((dur - k) / 0.4); u.font = `bold ${8 * esc}px "DejaVu Sans Mono", monospace`; u.textAlign = "center"; u.textBaseline = "middle"; u.fillStyle = "#000"; u.fillText(txt, LW / 2 + esc, y + esc); u.fillStyle = "#f0e8c8"; u.fillText(txt, LW / 2, y); u.restore(); };
// chamas (sprites pixelados) e chuva
const texChama = tex("chama", 8, 12, (c) => { c.fillStyle = "#e84a10"; c.fillRect(1, 4, 6, 8); c.fillStyle = "#f8a020"; c.fillRect(2, 2, 4, 9); c.fillStyle = "#fff0a0"; c.fillRect(3, 6, 2, 5); });
const CHAMAS: THREE.Sprite[] = []; for (let i = 0; i < 24; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texChama, transparent: true, depthWrite: false })); CHAMAS.push(s); }
const chuva = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: "#a0a8c0", transparent: true, opacity: 0.55, fog: false })); { const n = 900, p = new Float32Array(n * 6); for (let i = 0; i < n; i++) { const x = (hash(i) - 0.5) * 30, y = hash(i * 3) * 16, z = (hash(i * 7) - 0.5) * 30; p.set([x, y, z, x + 0.05, y - 0.7, z], i * 6); } chuva.geometry.setAttribute("position", new THREE.BufferAttribute(p, 3)); }
// ---------------- os planos ----------------
const ESC = 1; void ESC;
const C = (tipo: string, clima: Clima): [string, Clima] => [tipo, clima];
const casaVoce = (S: Sc, ex: { mae?: string; voce?: string } = {}) => { S.b("vaca", "Cow", "Idle", 5.5, -2, -1.4); S.b("porco0", "Pig", "Idle", 6.8, -1, -2.2); S.p("mae", V.mae, ex.mae ?? "Interact", 1.2, 0.8, -2.3); S.p("pai", V.pai, "Sitting_Idle_Loop", -1.3, 1.2, 2.2, { y: -0.45 }); S.p("irma", V.irma, "Crouch_Idle_Loop", 0.2, 1.6, 3.1); S.p("voce", V.voce, ex.voce ?? "Idle_Loop", -0.6, -0.6, 0.6); };
const campoTrab = (S: Sc, n = 6, seed = 10) => { for (let i = 0; i < n; i++) S.p("cp" + seed + i, povo(seed + i), i % 2 ? "Farm_Harvest" : "TreeChopping_Loop", -5 + i * 2, -6 - (i % 3) * 1.5, 0.3 * (i % 3) + Math.PI); };
const SH: Plano[] = [
  // ===== ABERTURA =====
  { f: 0, c: C("in_casa", "interior"), alvo: [-0.6, 0.4, -0.8], d: 2.4, h: 1.2, yaw: -1.6, mov: "in", a: (S, t) => { casaVoce(S, { voce: "LayToIdle" }); S.p("voce", V.voce, "LayToIdle", -0.6, -0.6, 0.6, { tc: 1.2 }); void t; } },
  { f: 1, c: C("in_casa", "interior"), alvo: [0, 1.2, 0], d: 4, h: 2.2, mov: "in", a: (S) => casaVoce(S) },
  { f: 2, c: C("in_casa", "interior"), alvo: [5.5, 1, -2], d: 3, h: 1.4, yaw: -0.6, mov: "in", a: (S) => casaVoce(S) },
  { f: 4, c: C("vila", "manha"), alvo: [0, 1.5, -10], d: 24, h: 12, mov: "voa", a: (S) => S.povo(6, -2, 2, -15, -2, 3, "Walk_Loop") },
  { f: 6, c: C("vila", "manha"), alvo: [0, 1.2, 0], d: 3.2, h: 1.6, mov: "in", a: (S) => S.p("voce", V.voce, "Idle_Loop", 0, 0, 0) },
  { f: 7, c: C("campos", "manha"), alvo: [0, 1.2, -4], d: 6, h: 2.2, mov: "orb", a: (S) => { S.p("voce", V.voce, "Idle_Loop", 0, -4, 0); }, dia: 1 },
  { f: 9, c: C("vila", "nublado"), alvo: [0, 1.2, -4], d: 5, h: 1.8, mov: "dir", a: (S) => { S.p("voce", V.voce, "Idle_No_Loop", 0, -4, 0); }, dia: 1 },
  { f: 13, c: C("riacho", "dia"), alvo: [0, 1, -10], d: 9, h: 3, mov: "out", a: (S) => S.p("voce", V.voce, "Yes", -3.4, -10, 0.5), dia: 1 },
  { f: 15, alvo: [0, 0, 0], d: 1, mov: "fixo", a: () => {}, mapa: (t) => { mapa(t - F(15), 0, ["melcombe"], true); } },
  { f: 16, alvo: [0, 0, 0], d: 1, mov: "fixo", a: () => {}, mapa: (t) => { mapa(0, clamp((t - F(16)) / 6) * 0.6, ["melcombe", "bristol", "londres", "vila"]); } },
  { f: 18, c: C("vila", "tarde"), alvo: [0, 1.2, -6], d: 18, h: 6, mov: "in", a: (S) => S.povo(5, -2, 2, -12, -2, 11, "Walk_Loop"), flash: true },
  { f: 19, c: C("campos", "tarde"), alvo: [0, 1.2, -4], d: 4.5, h: 1.7, mov: "orb", a: (S) => S.p("voce", V.voce, "Idle_Loop", 0, -4, 0) },
  // ===== DIA 1 =====
  { f: 22, c: C("vila", "dia"), alvo: [-6.5, 1.5, -9], d: 9, h: 3, yaw: 1.2, mov: "orb", a: (S) => S.p("voce", V.voce, "Idle_Loop", -3.5, -9, -1.5), dia: 1 },
  { f: 24, c: C("vila", "nublado"), alvo: [-7, 3.5, -20], d: 8, h: 6, yaw: 1.5, mov: "sobe", a: () => {}, dia: 1 },
  { f: 25, c: C("in_casa", "interior"), alvo: [0, 2.2, 0], d: 3.5, h: 1.2, mov: "sobe", a: (S) => casaVoce(S), dia: 1 },
  { f: 27, c: C("in_casa", "interior"), alvo: [5.5, 1, -2], d: 4.5, h: 2, yaw: -0.4, mov: "dir", a: (S) => casaVoce(S), dia: 1 },
  { f: 30, c: C("in_casa", "interior"), alvo: [-5.5, 0.3, -2.4], d: 3.5, h: 2.4, yaw: 0.3, mov: "in", a: (S) => { casaVoce(S); for (const [k, x] of [["pai", -4.5], ["irma", -6.5]] as [string, number][]) S.p(k + "dorme", k === "pai" ? V.pai : V.irma, "LayToIdle", x, -2.4, 0, { tc: 1.2, y: 0.2 }); }, dia: 1 },
  { f: 31, c: C("in_casa", "interior"), alvo: [1.2, 1.4, 0.8], d: 2.2, h: 1.5, yaw: -0.4, mov: "in", a: (S) => casaVoce(S, { mae: "Idle_Talking_Loop" }), dia: 1 },
  { f: 32, c: C("in_casa", "interior"), alvo: [-0.6, 1.4, -0.6], d: 1.8, h: 1.5, yaw: 0.6, mov: "in", a: (S) => casaVoce(S, { voce: "Idle_No_Loop" }), dia: 1 },
  { f: 34, c: C("in_casa", "interior"), alvo: [0.3, 1.2, 0.2], d: 3.6, h: 1.8, mov: "orb", a: (S) => casaVoce(S, { mae: "Idle_Talking_Loop" }), dia: 1 },
  { f: 37, c: C("in_casa", "interior"), alvo: [0, 0.8, 0.5], d: 3, h: 1.6, mov: "in", a: (S) => casaVoce(S, { voce: "Consume" }), dia: 1 },
  { f: 40, c: C("vila", "manha"), alvo: [0, 1.2, -6], d: 7, h: 2, mov: "esq", a: (S) => { S.p("voce", V.voce, "Walk_Loop", 0, -2, Math.PI, { anda: [0, -14, 0] }); S.p("pai", V.pai, "Walk_Loop", 1, -1, Math.PI, { anda: [1, -13, 0] }); }, dia: 1 },
  // ===== DIA 2 =====
  { f: 41, c: C("campos", "manha"), alvo: [0, 1.2, -6], d: 10, h: 3, mov: "voa", a: (S) => { campoTrab(S); S.p("voce", V.voce, "Farm_Harvest", 0, -4, Math.PI); }, dia: 2 },
  { f: 42, c: C("campos", "dia"), alvo: [0, 1.5, -4], d: 2.2, h: 1.6, mov: "in", a: (S) => S.p("voce", V.voce, "Idle_Loop", 0, -4, 0), dia: 2 },
  { f: 44, c: C("campos", "dia"), alvo: [25, 4, -70], d: 30, h: 6, yaw: -0.3, mov: "in", a: (S) => campoTrab(S), dia: 2 },
  { f: 45, c: C("vila", "dia"), alvo: [0, 1.2, -18], d: 6, h: 2, yaw: Math.PI, mov: "esq", a: (S) => { S.p("voce", V.voce, "Walk_Loop", 0, -14, Math.PI, { anda: [0, -20, 0] }); S.p("reeve", V.reeve, "Idle_No_Loop", 1, -22, 0); }, dia: 2 },
  { f: 46, c: C("in_salao", "interior"), alvo: [0, 1.4, -6.5], d: 5, h: 2, mov: "in", a: (S) => { S.p("senhor", V.senhor, "Sitting_Idle_Loop", 0, -7.4, 0, { y: 0.1 }); S.p("voce", V.voce, "Interact", 0, -5, Math.PI); }, dia: 2 },
  { f: 47, c: C("vila", "nublado"), alvo: [0, 1, -6], d: 6, h: 2, mov: "dir", a: (S) => { S.b("vacaDada", "Cow", "Walk", -1, -6, 1.6); S.p("mordomo", V.mordomo, "Walk_Loop", 0.2, -6, 1.6, { anda: [4, -6, 0, 1.0] }); }, dia: 2 },
  { f: 48, c: C("campos", "dia"), alvo: [0, 1.2, -6], d: 8, h: 2.6, mov: "orb", a: (S) => { campoTrab(S, 6, 20); S.p("voce", V.voce, "Farm_Harvest", 0, -4, Math.PI); }, dia: 2 },
  { f: 49, c: C("campos", "dia"), alvo: [2, 1.6, -3], d: 3, h: 1.8, yaw: -0.4, mov: "in", a: (S) => { S.b("cav", "Horse", "Idle", 3, -2, -1.2); S.p("reeve", V.reeve, "Spell_Simple_Shoot", 2, -3, -0.8, { tc: 0 }); S.p("voce", V.voce, "Hit_Chest", 0, -4, 1.2, { tc: 0.3 }); }, dia: 2 },
  { f: 50, c: C("campos", "dia"), alvo: [2, 1.6, -3], d: 2.2, h: 1.7, yaw: -0.2, mov: "in", a: (S) => S.p("reeve", V.reeve, "Idle_FoldArms_Loop", 2, -3, -0.2), dia: 2 },
  { f: 52, c: C("campos", "dia"), alvo: [0, 0, -14], d: 20, h: 12, mov: "voa", a: (S) => campoTrab(S, 8, 30), dia: 2 },
  { f: 54, c: C("campos", "tarde"), alvo: [-2, 1, -6], d: 5, h: 1.8, mov: "dir", a: (S) => { campoTrab(S, 4, 40); S.p("viz", V.vizinho, "Farm_Harvest", -2, -6, Math.PI); }, dia: 2 },
  { f: 56, c: C("campos", "tarde"), alvo: [0, 1, -4], d: 3, h: 1.4, mov: "in", a: (S) => S.p("voce", V.voce, "Fixing_Kneeling", 0, -4, 0.3), dia: 2 },
  { f: 57, c: C("vila", "tarde"), alvo: [0, 1.2, -4], d: 5, h: 1.8, mov: "out", a: (S) => S.p("voce", V.voce, "Walk_Loop", 0, -12, 0, { anda: [0, -2, 0, 0.9] }), dia: 2 },
  // ===== DIA 3 =====
  { f: 59, c: C("in_casa", "interior"), alvo: [0, 0.6, 0], d: 2.5, h: 1.3, mov: "in", a: (S) => casaVoce(S, { voce: "Idle_Loop" }), dia: 3 },
  { f: 61, c: C("in_casa", "interior"), alvo: [0, 0.6, 0], d: 1.5, h: 1.4, yaw: 0.3, mov: "orb", a: (S) => casaVoce(S, { mae: "Farm_Watering" }), dia: 3 },
  { f: 64, c: C("in_casa", "interior"), alvo: [-0.6, 1.4, -0.6], d: 2, h: 1.5, mov: "in", a: (S) => casaVoce(S, { voce: "Idle_No_Loop" }), dia: 3 },
  { f: 67, c: C("estrada", "dia"), alvo: [6, 1, -20], d: 10, h: 2.5, yaw: 0.5, mov: "esq", a: (S) => { S.b("veado", "Horse", "Idle", 8, -22, -1, "#8a5a2a"); S.p("cacador", V.jogador, "Crouch_Idle_Loop", 4, -18, 0.8); }, dia: 3 },
  { f: 68, c: C("in_salao", "interior"), alvo: [0, 1.4, -5], d: 5, h: 2, mov: "in", a: (S) => { S.p("mordomo", V.mordomo, "Spell_Simple_Shoot", 0, -7.2, 0); S.p("cacador", V.jogador, "Idle_No_Loop", 0, -4, Math.PI); }, dia: 3 },
  { f: 69, c: C("in_casa", "interior"), alvo: [0.6, 1, 0.6], d: 2.2, h: 1.4, mov: "dir", a: (S) => casaVoce(S, { voce: "Consume" }), dia: 3 },
  { f: 71, c: C("campos", "dia"), alvo: [0, 1.2, -4], d: 5, h: 1.6, mov: "orb", a: (S) => { S.p("voce", V.voce, "TreeChopping_Loop", 0, -4, Math.PI); campoTrab(S, 4, 50); }, dia: 3 },
  { f: 73, c: C("campos", "tarde"), alvo: [0, 1.4, -4], d: 2.4, h: 1.2, mov: "in", a: (S) => S.p("voce", V.voce, "Walk_Carry_Loop", 0, -4, 0.3), dia: 3 },
  // ===== DIA 4 =====
  { f: 75, c: C("vila", "dia"), alvo: [0, 1.3, -4], d: 3.4, h: 1.6, mov: "in", a: (S) => S.p("voce", V.voce, "Zombie_Scratch", 0, -4, 0), dia: 4 },
  { f: 77, c: C("vila", "dia"), alvo: [0, 1.2, -8], d: 8, h: 2.2, mov: "esq", a: (S) => S.povo(6, -2, 2, -12, -4, 60, "Zombie_Scratch"), dia: 4 },
  { f: 79, c: C("riacho", "dia"), alvo: [-3.3, 0.8, -8], d: 4, h: 1.5, yaw: 0.6, mov: "in", a: (S) => { S.p("voce", V.voce, "Fixing_Kneeling", -3.3, -8, 1.4); S.p("lav", V.mae, "Farm_Watering", -3.4, -10, 1.6); }, dia: 4 },
  { f: 81, c: C("vila", "dia"), alvo: [0, 1.55, -4], d: 1.6, h: 1.6, mov: "in", a: (S) => S.p("voce", V.voce, "Consume", 0, -4, 0), dia: 4 },
  { f: 84, c: C("moinho", "dia"), alvo: [4, 2, -10], d: 12, h: 3, yaw: -1.0, mov: "orb", a: () => {}, dia: 4 },
  { f: 88, c: C("riacho", "dia"), alvo: [-3.4, 0.6, -8], d: 6, h: 2, yaw: 0.5, mov: "dir", a: (S) => { S.b("porcoRio", "Pig", "Idle", -3.4, -14, 2.6); S.p("voce", V.voce, "Fixing_Kneeling", -3.3, -8, 1.4); }, dia: 4 },
  { f: 90, c: C("in_taverna", "interior"), alvo: [0, 1, -0.5], d: 3.4, h: 1.6, mov: "in", a: (S) => S.p("voce", V.voce, "Consume", 0, -1.4, 0, { y: 0 }), dia: 4 },
  // ===== DIA 6 =====
  { f: 91, c: C("vila", "nublado"), alvo: [4, 4, -40], d: 22, h: 4, mov: "in", a: (S) => S.povo(8, -2, 2, -30, -10, 70, "Walk_Loop", Math.PI), dia: 6 },
  { f: 93, c: C("in_igreja", "interior"), alvo: [0, 1.2, -3], d: 6, h: 2, yaw: Math.PI, mov: "orb", a: (S) => S.povo(8, -3, 3, -6, -2, 80, "Sitting_Idle_Loop", Math.PI), dia: 6 },
  { f: 95, c: C("in_igreja", "interior"), alvo: [0, 1.6, -11.5], d: 6, h: 2, mov: "in", a: (S) => S.p("padre", V.padre, "Spell_Simple_Idle_Loop", 0, -11.5, 0), dia: 6 },
  { f: 96, c: C("in_igreja", "interior"), alvo: [0, 4, -14.7], d: 7, h: 2.4, mov: "sobe", a: (S) => S.p("padre", V.padre, "Idle_Loop", 0, -11.5, 0), dia: 6 },
  { f: 98, c: C("in_igreja", "interior"), alvo: [-2, 4.5, -14.7], d: 3.2, h: 4.2, mov: "dir", a: () => {}, dia: 6 },
  { f: 99, c: C("in_igreja", "interior"), alvo: [2.4, 3.2, -14.7], d: 3, h: 3, mov: "in", a: () => {}, dia: 6 },
  { f: 100, c: C("in_igreja", "interior"), alvo: [0, 1.6, -11.5], d: 3, h: 1.7, mov: "in", a: (S) => S.p("padre", V.padre, "Spell_Simple_Shoot", 0, -11.5, 0, { tc: 0 }), dia: 6 },
  { f: 101, c: C("vila", "nublado"), alvo: [3, 1, -34], d: 6, h: 2, mov: "dir", a: (S) => { S.p("padre", V.padre, "Idle_Loop", 3, -36, 0); S.p("voce", V.voce, "Walk_Carry_Loop", 3, -30, Math.PI, { anda: [3, -34.5, 0, 0.8] }); S.b("ovelha", "Sheep", "Idle", 1.5, -34, 1.2); }, dia: 6 },
  { f: 105, c: C("in_salao", "interior"), alvo: [0, 1.4, -6.5], d: 4.4, h: 1.8, mov: "orb", a: (S) => { S.p("mordomo", V.mordomo, "Idle_Loop", 0, -7.4, 0); S.p("voce", V.voce, "Interact", 0, -5, Math.PI); }, dia: 6 },
  { f: 107, c: C("in_casa", "interior"), alvo: [0, 0.8, 0], d: 3, h: 1.4, mov: "in", a: (S) => casaVoce(S, { voce: "Consume" }), dia: 6 },
  // ===== DIA 9 =====
  { f: 108, c: C("campos", "dia"), alvo: [0, 1, -4], d: 3, h: 1.5, mov: "in", a: (S) => S.p("voce", V.voce, "Farm_Harvest", 0, -4, 0.4), dia: 9 },
  { f: 109, c: C("campos", "dia"), alvo: [0, 1, -4], d: 1.6, h: 1.3, mov: "in", a: (S) => S.p("voce", V.voce, "Hit_Chest", 0, -4, 0.4, { tc: 0 }), dia: 9, flash: true },
  { f: 110, c: C("campos", "tarde"), alvo: [0, 1.3, -4], d: 3, h: 1.6, mov: "orb", a: (S) => S.p("voce", V.voce, "Idle_Loop", 0, -4, 0), dia: 9 },
  { f: 112, c: C("in_choupana", "interior"), alvo: [0.5, 1, -1.8], d: 3, h: 1.6, mov: "in", a: (S) => S.p("voce", V.voce, "Sitting_Idle_Loop", -0.4, -1, 0.6, { y: -0.45 }), dia: 9 },
  { f: 114, alvo: [0, 0, 0], d: 1, mov: "fixo", a: () => {}, mapa: (t) => { u.fillStyle = "#1a1208"; u.fillRect(0, 0, LW, LH); const k = t - F(114); const hm = [["BLOOD", "#c82020"], ["PHLEGM", "#e8e8d8"], ["YELLOW BILE", "#e8c830"], ["BLACK BILE", "#202020"]]; hm.forEach((h, i) => { const a = clamp((k - i * 0.6) / 0.4); if (a <= 0) return; u.globalAlpha = a; u.fillStyle = h[1]; u.beginPath(); u.arc(LW * (0.2 + i * 0.2), LH * 0.5, 30, 0, 7); u.fill(); u.strokeStyle = "#c8b080"; u.lineWidth = 2; u.stroke(); pix(h[0], LW * (0.2 + i * 0.2) - h[0].length * 2.4, LH * 0.5 + 38, 1, "#f0e8d0"); u.globalAlpha = 1; }); pix("THE FOUR HUMOURS", LW / 2 - 64, 30, 2, "#ffe040"); }, dia: 9 },
  { f: 115, c: C("in_salao", "interior"), alvo: [0, 1.4, -6.5], d: 4, h: 1.8, mov: "in", a: (S) => S.p("medico", V.mordomo, "Idle_FoldArms_Loop", 0, -7, 0), dia: 9 },
  { f: 117, c: C("in_choupana", "interior"), alvo: [0, 1.2, -1.4], d: 2.8, h: 1.6, mov: "orb", a: (S) => { S.p("cur", V.curandeira, "Interact", 0.5, -1.4, -0.6); S.p("voce", V.voce, "Sitting_Idle_Loop", -0.4, -1, 0.6, { y: -0.45 }); }, dia: 9 },
  { f: 118, c: C("in_choupana", "interior"), alvo: [0.8, 1.4, -1.2], d: 2.2, h: 1.6, yaw: -0.3, mov: "in", a: (S) => { S.p("barb", V.barbeiro, "Idle_Talking_Loop", 0.8, -1.2, -0.7); S.p("voce", V.voce, "Sitting_Idle_Loop", -0.4, -1, 0.6, { y: -0.45 }); }, dia: 9 },
  { f: 119, c: C("in_choupana", "interior"), alvo: [0.2, 1, -1.1], d: 2.4, h: 1.4, mov: "in", a: (S) => { S.p("barb", V.barbeiro, "PickUp_Table", 0.8, -1.2, -0.9); S.p("voce", V.voce, "Sitting_Idle_Loop", -0.4, -1, 0.6, { y: -0.45 }); }, dia: 9, flash: true },
  { f: 120, c: C("vila", "tarde"), alvo: [0, 1.3, -4], d: 3.4, h: 1.6, mov: "out", a: (S) => S.p("voce", V.voce, "Yes", 0, -4, 0), dia: 9 },
  { f: 123, c: C("vila", "tarde"), alvo: [0, 1.2, -20], d: 25, h: 8, mov: "in", a: () => {}, dia: 9 },
  // ===== DIA 10 =====
  { f: 124, c: C("campos", "dia"), alvo: [0, 1, -6], d: 9, h: 3, mov: "orb", a: (S) => { for (let i = 0; i < 4; i++) S.p("car" + i, povo(90 + i), "Walk_Carry_Loop", -4 + i * 2, -6, 0); }, dia: 10 },
  { f: 126, c: C("in_casa", "interior"), alvo: [-2.5, 0.8, -3.2], d: 3, h: 1.4, mov: "in", a: (S) => casaVoce(S, { voce: "PickUp_Table" }), dia: 10 },
  { f: 128, c: C("in_casa", "interior"), alvo: [0, 1.2, 0], d: 4, h: 1.8, mov: "dir", a: (S) => { casaVoce(S); S.p("mord2", V.mordomo, "Spell_Simple_Shoot", 2.5, 1.5, -2); }, dia: 10 },
  { f: 129, c: C("moinho", "dia"), alvo: [2, 1, -6], d: 8, h: 2.4, yaw: -0.3, mov: "esq", a: (S) => { S.p("voce", V.voce, "Walk_Carry_Loop", -6, -3, 1.4, { anda: [-1, -5, 0, 0.9] }); for (let i = 0; i < 3; i++) S.p("fila" + i, povo(100 + i), "Idle_Loop", 0.5 + i * 0.9, -5.2, Math.PI / 2); }, dia: 10 },
  { f: 130, c: C("moinho", "dia"), alvo: [1, 1.4, -6.5], d: 2.4, h: 1.7, yaw: -0.3, mov: "in", a: (S) => S.p("moleiro", V.moleiro, "Idle_Talking_Loop", 1, -6.5, 0.4), dia: 10 },
  { f: 131, c: C("moinho", "dia"), alvo: [1, 1.2, -6.5], d: 4, h: 1.8, mov: "orb", a: (S) => { S.p("moleiro", V.moleiro, "Idle_FoldArms_Loop", 1, -6.5, 0.4); S.povo(3, -2, 3, -4, -3, 110, "Idle_Talking_Loop", Math.PI); }, dia: 10 },
  { f: 133, c: C("in_casa", "interior"), alvo: [-2.5, 0.8, -3.2], d: 3.6, h: 1.6, mov: "in", a: (S) => { casaVoce(S, { mae: "Idle_No_Loop" }); S.p("mord3", V.mordomo, "PickUp_Table", -2.5, -2.4, Math.PI); }, dia: 10 },
  { f: 135, c: C("in_casa", "interior"), alvo: [0, 0.8, 0.5], d: 2.4, h: 1.3, mov: "in", a: (S) => casaVoce(S, { voce: "Consume" }), dia: 10 },
  // ===== DIA 12 =====
  { f: 136, c: C("in_salao", "interior"), alvo: [0, 1.4, -5], d: 7, h: 2.6, mov: "in", a: (S) => { S.p("mordomo", V.mordomo, "Sitting_Talking_Loop", 0, -7.4, 0, { y: 0.0 }); S.p("esc", V.escrivao, "Sitting_Idle_Loop", 1.6, -7.2, -0.3); S.povo(7, -4, 4, -2, 1, 120, "Idle_Loop", Math.PI); S.p("voce", V.voce, "Idle_Loop", 0, -4.6, Math.PI); }, dia: 12 },
  { f: 137, c: C("campos", "dia"), alvo: [0, 0.6, -4], d: 4, h: 1.4, mov: "dir", a: (S) => S.b("porcoFuga", "Pig", "Idle", 0, -4, 1.4), dia: 12 },
  { f: 139, c: C("campos", "nublado"), alvo: [0, 0.4, -4], d: 3, h: 1.6, mov: "in", a: (S) => { S.p("viz", V.vizinho, "Spell_Simple_Shoot", 1.4, -4, -1.2, { tc: 0 }); S.p("voce", V.voce, "Idle_No_Loop", -1.2, -4, 1.2); }, dia: 12 },
  { f: 141, c: C("in_salao", "interior"), alvo: [0, 1.2, -2], d: 5, h: 2, yaw: Math.PI, mov: "orb", a: (S) => S.povo(8, -4, 4, -1, 2, 130, "Idle_Talking_Loop", Math.PI), dia: 12 },
  { f: 142, c: C("vila", "tarde"), alvo: [0, 1.2, -8], d: 10, h: 2.4, mov: "esq", a: (S) => { S.p("ladrao", V.jogador, "Sprint_Loop", 0, -2, Math.PI, { anda: [0, -20, 0, 4] }); for (let i = 0; i < 6; i++) S.p("hue" + i, povo(140 + i), "Sprint_Loop", (i % 3 - 1) * 1.2, 2 + i, Math.PI, { anda: [(i % 3 - 1) * 1.2, -16 + i, 0.6, 3.6] }); }, dia: 12 },
  { f: 145, c: C("in_salao", "interior"), alvo: [0, 1.2, -6.4], d: 2.8, h: 1.8, mov: "in", a: (S) => { S.p("mordomo", V.mordomo, "Idle_Loop", 0, -7.4, 0); S.p("voce", V.voce, "Interact", 0, -5.6, Math.PI); }, dia: 12 },
  { f: 148, c: C("in_salao", "interior"), alvo: [1.6, 1.1, -7], d: 2, h: 1.6, mov: "in", a: (S) => S.p("esc", V.escrivao, "Sitting_Talking_Loop", 1.6, -7.2, -0.3), dia: 12 },
  { f: 149, alvo: [0, 0, 0], d: 1, mov: "fixo", a: () => {}, mapa: (t) => { u.fillStyle = "#d8c8a0"; u.fillRect(0, 0, LW, LH); for (let i = 0; i < 16; i++) { u.fillStyle = "#4a3a2a"; u.fillRect(40, 40 + i * 13, 260 + (hash(i) * 120), 2); } const k = t - F(149); pix("JOHN ATTE WELLE ... 6d", 60, 90, 1.2, "#6a1a10", false); if (k > 1.5) pix("AGNES THE BREWSTER ... 12d", 60, 130, 1.2, "#6a1a10", false); if (k > 3) pix("YOU ... 1 CHICKEN", 60, 170, 1.4, "#a01818", false); }, dia: 12 },
  // ===== DIA 13 =====
  { f: 153, c: C("vila", "tarde"), alvo: [-6.5, 1.5, -9], d: 6, h: 2, yaw: 1.4, mov: "in", a: (S) => S.p("voce", V.voce, "Walk_Loop", -2, -6, -1.5, { anda: [-4.5, -9, 0, 0.9] }), dia: 13 },
  { f: 158, c: C("in_taverna", "interior"), alvo: [0, 1.2, -1], d: 4.4, h: 1.8, mov: "orb", a: (S) => { S.p("cerv", V.cervejeira, "Interact", -2.6, -2.4, 0.6); S.povo(4, -1, 1, -1.4, -1.4, 150, "Sitting_Talking_Loop"); }, dia: 13 },
  { f: 160, c: C("in_taverna", "interior"), alvo: [0, 1, -0.5], d: 3, h: 1.4, mov: "in", a: (S) => { S.p("voce", V.voce, "Sitting_Idle_Loop", -0.5, -1.4, 0, { y: -0.05 }); S.p("jog", V.jogador, "Sitting_Talking_Loop", 0.6, 0.4, Math.PI, { y: -0.05 }); }, dia: 13 },
  { f: 162, c: C("in_taverna", "interior"), alvo: [-0.5, 1.1, -1.4], d: 2, h: 1.3, mov: "in", a: (S) => S.p("voce", V.voce, "Sitting_Idle_Loop", -0.5, -1.4, 0, { y: -0.05 }), dia: 13 },
  { f: 163, c: C("in_taverna", "interior"), alvo: [0, 1.2, -0.5], d: 3.6, h: 1.6, mov: "orb", a: (S) => { S.p("jog", V.jogador, "Punch_Jab", 0.6, 0.6, Math.PI); S.p("viz", V.vizinho, "Hit_Knockback", 0.6, -1.6, 0); S.p("voce", V.voce, "Punch_Cross", -0.8, -1.4, 0.4); }, dia: 13, flash: true },
  { f: 166, c: C("vila", "noite"), alvo: [0, 1.2, -6], d: 9, h: 2.4, mov: "esq", a: (S) => { for (let i = 0; i < 8; i++) S.p("hue2" + i, povo(160 + i), "Sprint_Loop", (i % 4 - 1.5) * 1.2, 4 + i, Math.PI, { anda: [(i % 4 - 1.5) * 1.2, -12 + i, 0, 3.6] }); }, dia: 13 },
  { f: 167, c: C("in_salao", "interior"), alvo: [0, 1.2, -5], d: 4.4, h: 1.8, mov: "in", a: (S) => { S.p("mordomo", V.mordomo, "Spell_Simple_Shoot", 0, -7.4, 0); for (let i = 0; i < 3; i++) S.p(["voce", "jog", "viz"][i], [V.voce, V.jogador, V.vizinho][i], "Idle_No_Loop", -1.2 + i * 1.2, -5, Math.PI); }, dia: 13 },
  // ===== DIA 15 =====
  { f: 169, c: C("estrada", "manha"), alvo: [0, 1.2, -8], d: 8, h: 2.4, mov: "voa", a: (S) => S.p("voce", V.voce, "Walk_Loop", 0, -2, Math.PI, { anda: [0, -16, 0] }), dia: 15 },
  { f: 172, c: C("estrada", "nublado"), alvo: [4, 1.2, -16], d: 7, h: 2, yaw: -0.5, mov: "in", a: (S) => { S.p("fora1", V.jogador, "Crouch_Idle_Loop", 5, -17, -1.5); S.p("fora2", povo(171), "Idle_Loop", 6, -16, -1.5); S.povo(4, -1, 1, -10, -6, 172, "Walk_Loop", Math.PI); }, dia: 15 },
  { f: 173, c: C("cidade", "dia"), alvo: [0, 3, -20], d: 20, h: 8, mov: "voa", a: (S) => S.povo(14, -3, 3, -28, -6, 180, "Idle_Talking_Loop"), dia: 15 },
  { f: 176, c: C("cidade", "dia"), alvo: [3.6, 1, -14], d: 4, h: 1.6, yaw: -0.4, mov: "in", a: (S) => S.p("acoug", { tunica: "#7a2a1a", pele: "#e0a880", cab: "careca", avental: "#c8b8a8", esc: 1.1, olhos: 1 }, "OverhandThrow", 3.6, -15, 0.6), dia: 15 },
  { f: 177, c: C("cidade", "dia"), alvo: [-3.6, 1.2, -8], d: 3.6, h: 1.6, yaw: 0.4, mov: "orb", a: (S) => S.p("merc", V.mercador, "Idle_Talking_Loop", -3.6, -9, 0.5), dia: 15 },
  { f: 178, c: C("cidade", "nublado"), alvo: [-3.6, 1.4, -9], d: 2.4, h: 1.6, yaw: 0.3, mov: "in", a: (S) => { S.p("merc", V.mercador, "Idle_Talking_Loop", -3.6, -9, 0.5); S.p("voce", V.voce, "Idle_Loop", -2.4, -8, -2.2); }, dia: 15 },
  { f: 179, alvo: [0, 0, 0], d: 1, mov: "fixo", a: () => {}, mapa: (t) => mapa(0, 0.25 + clamp((t - F(179)) / 6) * 0.3, ["melcombe", "bristol", "vila"]), dia: 15 },
  { f: 183, c: C("cidade", "nublado"), alvo: [0, 1.4, -14], d: 5, h: 2, mov: "orb", a: (S) => S.povo(6, -2, 2, -16, -12, 190, "Idle_Talking_Loop"), dia: 15 },
  { f: 186, c: C("estrada", "tarde"), alvo: [0, 1.2, -8], d: 7, h: 2, yaw: Math.PI, mov: "esq", a: (S) => S.p("voce", V.voce, "Sprint_Loop", 0, -16, 0, { anda: [0, -2, 0, 3.4] }), dia: 15 },
  // ===== DIA 18 =====
  { f: 187, c: C("abate", "nublado"), alvo: [0, 0.8, 0], d: 7, h: 2.4, mov: "in", a: (S) => { for (let i = 0; i < 3; i++) S.b("porcoA" + i, "Pig", "Idle", -1.5 + i * 1.4, 0.8 + (i % 2), i); S.p("pai", V.pai, "Idle_Loop", -2, 3.2, Math.PI); }, dia: 18 },
  { f: 189, c: C("abate", "nublado"), alvo: [-5, 1.6, -3], d: 4, h: 1.8, mov: "dir", a: (S) => { S.p("pai", V.pai, "Interact", -4, -2.2, Math.PI); S.p("mae", V.mae, "Farm_PlantSeed", -6, -2.2, Math.PI); }, dia: 18 },
  { f: 190, c: C("in_casa", "interior"), alvo: [0, 2.4, 0], d: 3, h: 1.6, mov: "sobe", a: (S) => { casaVoce(S); for (let i = 0; i < 5; i++) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.25, 0.5, 0.15), new THREE.MeshLambertMaterial({ color: "#7a3a2a" })); c.position.set(-1 + i * 0.5, 2.5, 0); S.add(c); } }, dia: 18 },
  { f: 192, c: C("campos", "chuva"), alvo: [0, 1, -6], d: 8, h: 2.2, mov: "in", a: (S) => S.povo(4, -3, 3, -8, -4, 200, "Zombie_Walk_Fwd_Loop"), dia: 18 },
  { f: 193, c: C("abate", "tarde"), alvo: [-5, 1.6, -3], d: 3, h: 1.7, mov: "orb", a: (S) => { S.p("mae", V.mae, "Farm_PlantSeed", -5, -2.2, Math.PI); S.b("cao", "Dog", "Idle", -3.5, -1.5, 2.4); }, dia: 18 },
  // ===== DIA 21 =====
  { f: 197, c: C("vila", "noite"), alvo: [0, 1.5, -10], d: 16, h: 5, mov: "in", a: () => {}, dia: 21 },
  { f: 200, c: C("in_casa", "interior"), alvo: [0, 0.8, 0], d: 3, h: 1.4, mov: "in", a: (S) => casaVoce(S, { voce: "Sitting_Idle_Loop" }), dia: 21 },
  { f: 202, c: C("in_casa", "interior"), alvo: [-5.5, 0.4, -2.4], d: 3.6, h: 2.2, mov: "out", a: (S) => { S.p("voceD", V.voce, "LayToIdle", -5.5, -2.4, 0, { tc: 1.2, y: 0.2 }); S.p("paiD", V.pai, "LayToIdle", -4.3, -2.4, 0, { tc: 1.2, y: 0.2 }); }, dia: 21 },
  { f: 203, c: C("in_casa", "interior"), alvo: [0, 0.8, 0], d: 2.6, h: 1.3, mov: "orb", a: (S) => { S.p("paiN", V.pai, "Sitting_Talking_Loop", -1.3, 1.2, 2.2, { y: -0.45 }); S.p("voceN", V.voce, "Sitting_Idle_Loop", 1.2, 0.8, -2.3, { y: -0.45 }); }, dia: 21 },
  { f: 204, c: C("in_casa", "interior"), alvo: [-5.5, 0.4, -2.4], d: 1.6, h: 0.8, mov: "in", a: (S) => S.p("voceD", V.voce, "LayToIdle", -5.5, -2.4, 0, { tc: 1.2, y: 0.2 }), dia: 21 },
  { f: 207, c: C("vila", "noite"), alvo: [6.5, 1.4, -9], d: 5, h: 1.6, yaw: -1.2, mov: "in", a: (S) => S.p("vizT", V.vizinho, "Hit_Chest", 4.5, -9, -1.5), dia: 21 },
  { f: 209, c: C("vila", "noite"), alvo: [4.5, 1.5, -9], d: 2.2, h: 1.6, yaw: -1.2, mov: "in", a: (S) => S.p("vizT", V.vizinho, "Hit_Chest", 4.5, -9, -1.5), dia: 21, flash: true },
  // ===== DIA 24 =====
  { f: 210, c: C("vila", "nublado"), alvo: [0, 1.5, -10], d: 14, h: 4, mov: "in", a: (S) => S.p("grito", V.mae, "Hit_Knockback", 1, -8, 0), dia: 24, flash: true },
  { f: 211, c: C("in_choupana", "interior"), alvo: [-0.5, 0.6, -0.6], d: 2.8, h: 1.6, mov: "in", a: (S) => { S.p("doente", V.doente, "LayToIdle", -0.5, -0.6, 1.5, { tc: 1.2, y: 0.05 }); S.p("esposa", V.cervejeira, "Fixing_Kneeling", 0.8, -0.6, -1.5); }, dia: 24 },
  { f: 214, c: C("in_choupana", "interior"), alvo: [-0.5, 0.4, -0.6], d: 1.8, h: 1.2, mov: "in", a: (S) => S.p("doente", V.doente, "LayToIdle", -0.5, -0.6, 1.5, { tc: 1.2, y: 0.05 }), dia: 24 },
  { f: 216, c: C("vila", "chuva"), alvo: [0, 1.2, -10], d: 9, h: 2.6, mov: "dir", a: (S) => { for (let i = 0; i < 3; i++) S.p("car" + i, povo(220 + i), "Walk_Carry_Loop", -6 + i * 2, -10, 1.6, { anda: [4 + i * 2, -10, 0, 0.8] }); }, dia: 24 },
  { f: 218, alvo: [0, 0, 0], d: 1, mov: "fixo", a: () => {}, mapa: (t) => { u.fillStyle = "#0e0a08"; u.fillRect(0, 0, LW, LH); const k = t - F(218); u.fillStyle = "#6a5a4a"; u.fillRect(150, 150, 120, 50); u.fillRect(250, 140, 30, 25); u.fillRect(140, 170, 20, 6); pix("RAT", 182, 205, 1.5, "#d8c8a8"); if (k > 1.5) { u.fillStyle = "#a01818"; for (let i = 0; i < 6; i++) u.fillRect(160 + i * 18, 145 - (i % 2) * 4, 3, 3); pix("FLEAS", 180, 120, 1.5, "#e85a3a"); } if (k > 3) pix("YERSINIA PESTIS", 150, 60, 1.5, "#ffe040"); }, dia: 24 },
  { f: 219, c: C("vila", "nublado"), alvo: [0, 1.4, -4], d: 3, h: 1.6, mov: "orb", a: (S) => S.p("voce", V.voce, "Idle_No_Loop", 0, -4, 0), dia: 24 },
  { f: 220, c: C("vila", "chuva"), alvo: [0, 1.2, -10], d: 8, h: 2.2, yaw: 0.4, mov: "esq", a: (S) => S.p("padre", V.padre, "Sprint_Loop", -2, -4, Math.PI, { anda: [4, -18, 0, 3] }), dia: 24 },
  { f: 221, c: C("in_igreja", "interior"), alvo: [0, 1.2, -6], d: 6, h: 2, mov: "in", a: (S) => { S.p("conf1", povo(230), "Fixing_Kneeling", -0.5, -6, 1.5); S.p("conf2", V.mae, "Idle_Talking_Loop", 0.6, -6, -1.5); }, dia: 24 },
  { f: 222, c: C("cemiterio", "chuva"), alvo: [-1, 0.6, -4], d: 9, h: 4, mov: "voa", a: (S) => { for (let i = 0; i < 3; i++) S.p("cov" + i, povo(240 + i), "TreeChopping_Loop", -4 + i * 3, -6.4, 0); }, dia: 24 },
  // ===== DIA 26 =====
  { f: 224, c: C("cemiterio", "chuva"), alvo: [-1, 1, -4], d: 6, h: 2.2, mov: "in", a: (S) => { S.p("voce", V.voce, "Walk_Carry_Loop", -6, -1, 1.6, { anda: [-2, -1.4, 0, 0.7] }); S.p("cov0", povo(240), "TreeChopping_Loop", 2, -6.4, 0); }, dia: 26 },
  { f: 227, c: C("cemiterio", "nublado"), alvo: [-1, 0, -4], d: 4, h: 5, mov: "sobe", a: () => {}, dia: 26 },
  { f: 228, c: C("cemiterio", "nublado"), alvo: [-1, 0.6, -4], d: 10, h: 3, mov: "orb", a: (S) => S.povo(4, -5, 3, -1, 0, 250, "Fixing_Kneeling"), dia: 26 },
  { f: 231, c: C("cemiterio", "chuva"), alvo: [0, 1.5, -1], d: 1.8, h: 1.6, mov: "in", a: (S) => S.p("voce", V.voce, "Consume", 0, -1, Math.PI * 0), dia: 26 },
  { f: 233, c: C("cemiterio", "chuva"), alvo: [-1, 1, -4], d: 12, h: 4, mov: "out", a: (S) => { S.p("voce", V.voce, "Idle_Loop", 0, -1, Math.PI); }, dia: 26 },
  // ===== DIA 27 =====
  { f: 235, c: C("in_casa", "interior"), alvo: [0, 1, 0], d: 4, h: 1.8, mov: "orb", a: (S) => casaVoce(S, { voce: "Idle_FoldArms_Loop", mae: "Idle_No_Loop" }), dia: 27 },
  { f: 236, c: C("estrada", "nublado"), alvo: [0, 1.2, -6], d: 8, h: 2, yaw: Math.PI, mov: "esq", a: (S) => { for (let i = 0; i < 4; i++) S.p("fug" + i, povo(260 + i), "Walk_Carry_Loop", -0.6 + (i % 2) * 1.2, -2 - i * 1.4, 0, { anda: [-0.6 + (i % 2) * 1.2, 10 - i, 0, 1] }); }, dia: 27 },
  { f: 238, c: C("vila", "nublado"), alvo: [-6.5, 1.2, -9], d: 6, h: 2, yaw: 1.4, mov: "in", a: () => {}, dia: 27 },
  { f: 239, c: C("campos", "nublado"), alvo: [0, 1, -6], d: 9, h: 2.6, mov: "orb", a: (S) => campoTrab(S, 3, 270), dia: 27 },
  { f: 240, c: C("in_casa", "interior"), alvo: [0.6, 1.2, 1.9], d: 4.5, h: 1.8, yaw: Math.PI, mov: "in", a: (S) => { casaVoce(S, { voce: "Idle_Loop", mae: "Idle_No_Loop" }); }, dia: 27, flash: true },
  { f: 241, c: C("vila", "nublado"), alvo: [-4.5, 1.5, -9], d: 2.6, h: 1.6, yaw: 1.4, mov: "in", a: (S) => S.p("vizP", V.vizinho, "Idle_Rail_Call", -4.5, -9, -1.5), dia: 27 },
  { f: 243, c: C("in_casa", "interior"), alvo: [-0.6, 1.4, -0.6], d: 1.6, h: 1.5, mov: "in", a: (S) => casaVoce(S, { voce: "Idle_Loop" }), dia: 27 },
  // ===== DIA 30 =====
  { f: 246, c: C("vila", "manha"), alvo: [0, 1.2, -4], d: 4, h: 1.8, mov: "out", a: (S) => S.p("voce", V.voce, "Walk_Loop", 0, -1, Math.PI, { anda: [0, -6, 0, 0.8] }), dia: 30 },
  { f: 249, c: C("campos", "manha"), alvo: [0, 1, -10], d: 25, h: 10, mov: "voa", a: (S) => campoTrab(S, 2, 280), dia: 30 },
  { f: 251, c: C("vila", "nublado"), alvo: [0, 1.4, -20], d: 18, h: 3, mov: "esq", a: () => {}, dia: 30 },
  { f: 254, alvo: [0, 0, 0], d: 1, mov: "fixo", a: () => {}, mapa: (t) => mapa(0, 0.6 + clamp((t - F(254)) / 5) * 0.4, ["melcombe", "bristol", "londres", "york", "vila"]), dia: 30 },
  { f: 256, c: C("campos", "tarde"), alvo: [0, 1, -6], d: 10, h: 3, mov: "orb", a: (S) => S.p("voce", V.voce, "Farm_Harvest", 0, -4, Math.PI), dia: 30 },
  { f: 257, c: C("in_salao", "interior"), alvo: [0, 1.4, -6], d: 4.4, h: 1.8, mov: "in", a: (S) => { S.p("mordomo", V.mordomo, "Idle_No_Loop", 0, -7.4, 0); S.p("voce", V.voce, "Spell_Simple_Shoot", 0, -5, Math.PI, { tc: 0 }); }, dia: 30 },
  { f: 260, c: C("estrada", "manha"), alvo: [0, 1.2, -8], d: 7, h: 2, mov: "dir", a: (S) => S.p("voce", V.voce, "Walk_Carry_Loop", 0, -2, Math.PI, { anda: [0, -14, 0] }), dia: 30 },
  { f: 261, c: C("in_salao", "interior"), alvo: [0, 1.4, -7], d: 3, h: 1.8, mov: "in", a: (S) => S.p("senhor", V.senhor, "Idle_No_Loop", 0, -7.4, 0), dia: 30 },
  { f: 262, alvo: [0, 0, 0], d: 1, mov: "fixo", a: () => {}, mapa: (t) => { u.fillStyle = "#d8c8a0"; u.fillRect(0, 0, LW, LH); pix("STATUTE OF LABOURERS", 70, 50, 2, "#4a2a10", false); pix("1351", 200, 80, 2, "#a01818", false); for (let i = 0; i < 8; i++) { u.fillStyle = "#4a3a2a"; u.fillRect(60, 120 + i * 12, 360, 2); } void t; } },
  { f: 264, c: C("londres", "tarde"), alvo: [0, 2, -20], d: 14, h: 4, mov: "in", a: (S) => S.povo(18, -5, 5, -14, 2, 300, "Walk_Loop", Math.PI, (i) => (i % 4 === 0 ? "Spell_Simple_Shoot" : "Walk_Loop")), flash: true },
  { f: 266, c: C("vila", "manha"), alvo: [0, 1.4, -4], d: 3.4, h: 1.6, mov: "in", a: (S) => S.p("voce", V.voce, "Idle_Loop", 0, -4, 0) },
  { f: 268, c: C("campos", "tarde"), alvo: [0, 1, -6], d: 14, h: 3, mov: "out", a: (S) => { campoTrab(S, 6, 310); S.p("voce", V.voce, "Farm_Harvest", 0, -4, Math.PI); } },
  { f: 270, c: C("riacho", "noite"), alvo: [0, 1.2, -10], d: 12, h: 3, mov: "in", a: () => {} },
  // ===== CAPA (fora do vídeo) =====
  { f: 270, at: 2000, c: C("campos", "dia"), alvo: [0, 1.45, -4], d: 2.3, h: 1.5, yaw: 0.15, mov: "fixo", a: (S) => S.p("voceC1", V.voce, "Idle_Loop", 0, -4, 0.15, { expr: "laugh" }), dia: 1 },
  { f: 270, at: 2010, c: C("cemiterio", "chuva"), alvo: [0, 1.45, -1], d: 2.3, h: 1.5, mov: "fixo", a: (S) => { S.p("voceC2", { ...V.voce, tunica: "#4a5030", corCab: "#3a3020" }, "Idle_No_Loop", 0, -1, 0, { expr: "shock" }); S.p("covC", povo(240), "TreeChopping_Loop", -2.2, -3.4, 0.6); }, dia: 30 },
];
SH.forEach((s, i) => { s.t0 = i === 0 ? 0 : s.at ?? (s.w ? W(s.f, s.w) : F(s.f)) - 0.05; }); SH.forEach((s, i) => { s.t1 = i + 1 < SH.length ? SH[i + 1].t0! : Math.max(DUR, s.t0! + 30); });
for (let i = 1; i < SH.length; i++) if (SH[i].t0! <= SH[i - 1].t0!) throw new Error("plano fora de ordem " + i);
// ---------------- quadro ----------------
const primeiroDia = new Map<number, number>(); SH.forEach((s) => { if (s.dia && !primeiroDia.has(s.dia)) primeiroDia.set(s.dia, s.t0!); });
let ultCena: THREE.Scene | null = null;
const quadro = (t: number) => { const i = Math.max(0, SH.findIndex((s) => t >= s.t0! && t < s.t1!)), p = SH[i] ?? SH[SH.length - 1]; const lt = t - p.t0!, k = lt / Math.max(0.5, p.t1! - p.t0!);
  u.clearRect(0, 0, LW, LH);
  if (p.mapa) { p.mapa(t); g.imageSmoothingEnabled = false; g.drawImage(ui, 0, 0, VW, VH); u.clearRect(0, 0, LW, LH); }
  else { const C0 = cenario(p.c![0], p.c![1]); const cena = C0.grupo; if (ultCena && ultCena !== cena) ultCena.children.forEach((o) => { if ((o as any).__ator) o.visible = false; }); ultCena = cena;
    cena.children.forEach((o) => { if ((o as any).__ator) o.visible = false; }); clima = p.c![1]; poeCam(p, k); camYaw = Math.atan2(cam.position.x - p.alvo[0], cam.position.z - p.alvo[2]); const S = new Sc(cena, t, lt); p.a(S, t, lt); S.objs.forEach((o) => ((o as any).__ator = true));
    C0.anima?.(t); C0.luzes.forEach((l, j) => { if ((l as THREE.PointLight).isPointLight) (l as THREE.PointLight).intensity = (l.userData.base ??= (l as THREE.PointLight).intensity) * (0.85 + 0.15 * Math.sin(t * 17 + j * 3)); });
    CHAMAS.forEach((s, j) => { const f = C0.fogos[j % Math.max(1, C0.fogos.length)]; if (!f || j >= C0.fogos.length * 4) { s.visible = false; return; } const ph = (t * 2 + j * 0.37) % 1; s.position.set(f.x + Math.sin(j * 2.3) * 0.12, f.y + ph * 0.6, f.z + Math.cos(j * 1.7) * 0.12); s.scale.set(0.3 * (1 - ph) + 0.08, 0.45 * (1 - ph) + 0.1, 1); s.visible = true; if (s.parent !== cena) cena.add(s); });
    if (p.c![1] === "chuva") { chuva.position.set(cam.position.x, -((t * 14) % 16) + 4, cam.position.z - 6); if (chuva.parent !== cena) cena.add(chuva); chuva.visible = true; } else chuva.visible = false;
    if (p.mov === "fixo" && i === 0) { cam.position.y += Math.sin(t * 1.3) * 0.02; } desenha3D(cena, cam); }
  // tremidinha de câmera de mão + transições
  if (false && p.flash && lt < 0.25) { g.fillStyle = `rgba(255,255,255,${(1 - lt / 0.25) * 0.8})`; g.fillRect(0, 0, VW, VH); }
  // interface
  const dia = p.dia ?? 0; hud(dia, t); if (dia && primeiroDia.get(dia) !== undefined) carimboDia(dia, t - primeiroDia.get(dia)!); fala(t);
  if (i === 0 && t < 0.8) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.8})`; g.fillRect(0, 0, VW, VH); }
  titulo("COULD YOU SURVIVE", t, F(21), 3.6, LH * 0.38, 2.4); titulo("30 DAYS AS A MEDIEVAL PEASANT?", t, F(21) + 0.3, 3.3, LH * 0.52, 1.6);
  titulo("ENGLAND, 1348", t, F(5), 3, LH * 0.2, 2);
  g.drawImage(ui, 0, 0, VW, VH);
  // scanlines leves e vinheta de CRT
  g.fillStyle = "rgba(0,0,0,0.12)"; for (let y = 0; y < VH; y += 4) g.fillRect(0, y, VW, 1);
  const vg = g.createRadialGradient(VW / 2, VH / 2, VH * 0.4, VW / 2, VH / 2, VW * 0.65); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.5)"); g.fillStyle = vg; g.fillRect(0, 0, VW, VH);
  if (t > DUR - 1 && t < DUR + 1) { g.fillStyle = `rgba(0,0,0,${clamp(t - DUR + 1)})`; g.fillRect(0, 0, VW, VH); }
};
(window as any).iniciar = async () => { await carregar(); await carregarMocap(); return { DUR, planos: SH.length }; };
(window as any).quadro = (t: number) => { quadro(t); return tela.toDataURL("image/jpeg", 0.9); };
(window as any).meios = () => SH.map((s) => +(((s.t0! + s.t1!) / 2).toFixed(2)));
