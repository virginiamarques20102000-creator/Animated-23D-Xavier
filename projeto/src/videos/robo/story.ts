// "O Robô do Ferro-Velho" — short 9:16, 61 s. Cortes ~0,07 s antes de cada frase (out/robo/lines.json);
// bocas e olho do robô seguem a energia da voz de cada personagem (voice.ts).
import { Cam, Ctx, VW, VH, P, drawLayer, drawGround, skyGrad, glow, weather, post, tint, sun, rays, clamp, lerp, smooth, easeOut, easeIn, hash, mk, puff } from "./engine";
import { loc } from "./paint";
import { Sc, C, mv, live, walkS, THEO, LUCIA, LUCIA_KID, BOY1, BOY2, BOY3, robot, Robo, wheelbarrow, houseDoor, bulb, sparks, dust, FO } from "./kit";
import { MouthK, INK } from "./toon";
import { ENV, DUR as VDUR } from "./voice";

export const DUR = VDUR;
export const FRAMES = Math.ceil(DUR * 30);

type Shot = {
  t0: number; t1?: number; L: string; v?: string; cam: (u: number, lt: number) => Cam;
  act?: (A: Sc, lt: number, u: number, T: number) => void;
  fade?: number; mood?: [string, number]; wx?: ["rain" | "dust", number, number]; bloom?: number; sat?: number; night?: boolean;
};

// ---------------- voz → boca ----------------
const E = (who: string, T: number) => { const a = ENV[who] ?? [], f = T * 30, i = Math.floor(f), k = f - i; return lerp(a[i] ?? 0, a[i + 1] ?? 0, k); };
const talk = (who: string, T: number, open: MouthK = "O"): MouthK | undefined => { const e = E(who, T); if (e < 0.12) return undefined; const q = Math.floor(T * 30 / 3) % 3; return e > 0.55 ? (q === 1 ? "o" : open) : q === 2 ? "dash" : "o"; };
/** olho do robô pulsando quando ele fala */
const rEye = (T: number, base = 0.85) => clamp(base + 0.35 * E("R", T));
const flicker = (T: number) => { const k = Math.floor(T * 30); return hash(k * 0.37) > 0.78 ? 0.45 + 0.3 * hash(k) : 0.05 + 0.08 * hash(k + 5); };
/** posição da cabeça do robô para mirar a câmera */
const head = (x: number, y: number, rot = 0, sc = 0.8, sit = false): [number, number] => { const h = (sit ? 0.74 : 0.88) * sc; return [x - Math.sin(rot) * h, y + Math.cos(rot) * h]; };

// ---------------- reações e impactos ----------------
const KICKS: [number, number][] = [[2.25, 10], [4.82, 8], [20.05, 6], [26.95, 22], [27.95, 10], [36.3, 10], [48.9, 8]];
const shake = (t: number): [number, number] => { let x = 0, y = 0; for (const [k, a] of KICKS) { const age = t - k; if (age < 0 || age > 0.6) continue; const e = a * Math.exp(-age * 8) * 1.3; x += e * Math.sin(age * 55 + k); y += e * Math.cos(age * 47 + k * 2); } return [x, y]; };

// ---------------- fundos ----------------
const sunAt = (A: Sc, x: number, y: number, z: number, r = 60, rayA = 0.25) => A.light((g) => { const [sx, sy] = P(A.cam, x, y, z); sun(g, sx, sy, r * 0.55, "255,226,170"); rays(g, sx, sy, VH * 0.45, rayA * 0.35, "255,214,150", 14, A.t); });
const moonGlow = (A: Sc) => A.light((g) => { const [sx, sy, s] = P(A.cam, -3.4, 2.95, 6); glow(g, sx, sy, 0.9 * s, "rgba(170,190,255,1)", 0.35); });
const sweat = (A: Sc, x: number, y: number, z: number, lt: number) => A.fx(z - 0.01, (g, c) => { const k = (lt * 0.8) % 1, [sx, sy, s] = P(c, x, y - 0.12 * k, z);
  g.fillStyle = "#9fd4ff"; g.strokeStyle = INK; g.lineWidth = Math.max(2, 0.01 * s); g.beginPath(); g.moveTo(sx, sy - 0.06 * s); g.quadraticCurveTo(sx + 0.035 * s, sy, sx, sy + 0.025 * s); g.quadraticCurveTo(sx - 0.035 * s, sy, sx, sy - 0.06 * s); g.fill(); g.stroke(); });
/** lençol cinza cobrindo o robô (0 no ar .. 1 caído) */
const tarp = (A: Sc, x: number, z: number, k: number) => A.fx(z - 0.05, (g, c) => {
  const kk = easeOut(k), top = lerp(1.6, 0.78, kk), [lx, ly, s] = P(c, x, top, z), [, gy] = P(c, x, 0, z), w = lerp(0.9, 0.62, kk) * s;
  g.fillStyle = "#8a8f9c"; g.strokeStyle = INK; g.lineWidth = Math.max(3, 0.012 * s); g.beginPath();
  g.moveTo(lx - w, lerp(ly + 0.3 * s, gy, kk)); g.quadraticCurveTo(lx - w * 0.7, ly - 0.05 * s, lx, ly); g.quadraticCurveTo(lx + w * 0.7, ly - 0.05 * s, lx + w, lerp(ly + 0.3 * s, gy, kk));
  for (let i = 0; i <= 6; i++) g.lineTo(lx + w - (2 * w * i) / 6, lerp(ly + 0.3 * s, gy, kk) + (i % 2 ? 0.03 : -0.02) * s);
  g.closePath(); g.fill(); g.stroke(); g.strokeStyle = "rgba(40,30,50,0.35)"; for (const d of [-0.4, 0.1, 0.5]) { g.beginPath(); g.moveTo(lx + d * w * 0.4, ly + 0.05 * s); g.lineTo(lx + d * w, lerp(ly + 0.3 * s, gy, kk) - 0.04 * s); g.stroke(); } });

// ---------------- cenas ----------------
const RB = { x: 0.35, z: 3.6 }; // lugar do robô na garagem
const SH: Shot[] = [
  // 0 — "O Theo tinha dez anos quando achou…": ferro-velho no pôr do sol, Theo caminhando entre os montes
  { t0: 0, L: "junk", cam: live(mv([-1.4, 1.2, 1.0, 42], [0.4, 1.1, 2.2, 40])), act: (A, lt) => {
    sunAt(A, 18, 13, 120, 70, 0.3);
    walkS(A, THEO, 1, lt, -2.4, 7, 1.15, { expr: "neutral" });
  } },
  // 1 — "…um robô": susto, o robô no montinho em primeiro plano
  { t0: 2.15, L: "junk", cam: live(mv([0.1, 0.95, 1.2, 44], [0.0, 0.95, 1.9, 42])), act: (A, lt, u, T) => {
    sunAt(A, 18, 13, 120, 70, 0.25);
    A.items.push({ z: 4.4, d: () => robot(A.g, A.cam, 0, 0.32, 4.4, T, { rot: -0.45, armL: false, eye: flicker(T) * 0.6, sc: 0.8 }) });
    A.a(THEO, 1, -0.35, 6.2, { expr: lt > 0.1 ? "shock" : "neutral", look: 0.4, crouch: lt > 0.1 ? 0.25 : 0 });
  } },
  // 2 — "Enferrujado, sem um braço": corpo do robô de perto, faíscas no ombro sem braço
  { t0: 3.73, L: "junk", cam: live(mv([0.05, 0.72, 2.75, 40], [0.2, 0.75, 3.15, 38])), act: (A, lt, u, T) => {
    A.items.push({ z: 4.4, d: () => robot(A.g, A.cam, 0, 0.32, 4.4, T, { rot: -0.45, armL: false, eye: flicker(T) * 0.5, sc: 0.8 }) });
    sparks(A, T - 4.82, 0.08, 0.72, 4.3, 14, 3); sparks(A, T - 5.3, 0.08, 0.72, 4.3, 8, 4);
  } },
  // 3 — "e com um olho piscando bem fraquinho": olho bem de perto
  { t0: 5.7, L: "junk", cam: (u) => { const [hx, hy] = head(0, 0.32, -0.45); return C(lerp(hx - 0.05, hx, u), hy - 0.02, lerp(3.35, 3.6, smooth(u)), 40); }, act: (A, lt, u, T) => {
    A.items.push({ z: 4.4, d: () => robot(A.g, A.cam, 0, 0.32, 4.4, T, { rot: -0.45, armL: false, eye: flicker(T), sc: 0.8 }) });
  } },
  // 4 — Theo agachado: "Ei… você ainda tá vivo?"
  { t0: 7.8, L: "junk", cam: live(mv([0.0, 0.75, 1.9, 42], [-0.05, 0.75, 2.3, 40]), 0.02), act: (A, lt, u, T) => {
    sunAt(A, 18, 13, 120, 60, 0.2);
    A.items.push({ z: 4.35, d: () => robot(A.g, A.cam, 0.35, 0.32, 4.4, T, { rot: -0.45, armL: false, eye: flicker(T) * 0.7, sc: 0.8 }) });
    A.a(THEO, 1, -0.4, 4.7, { expr: "fear", mouth: talk("T", T), crouch: 0.75, look: 0.6, tilt: 6, armB: 0.6 });
  } },
  // 5 — "Ele levou o robô num carrinho de mão": rua ao entardecer, câmera acompanhando
  { t0: 9.78, L: "street", cam: (u, lt) => C(-2.6 + 1.1 * lt, 0.95, 0.6, 44, 0), act: (A, lt, u, T) => {
    const x = walkS(A, THEO, 1, lt, -3.6, 4.2, 1.1, { expr: "smile" }), wx = x + 1.0;
    A.items.push({ z: 4.15, d: () => robot(A.g, A.cam, wx + 0.05, 0.45, 4.15, T, { sit: true, armL: false, eye: flicker(T) * 0.5, sc: 0.62, tilt: 0.15 * Math.sin(lt * 7) }) });
    A.fx(4.1, (g, c) => wheelbarrow(g, c, wx, 4.1, T, -lt * 1.1 / 0.16));
  } },
  // 6 — "…e escondeu na garagem": lençol cobrindo o robô, Theo olhando para trás
  { t0: 11.55, L: "garage", night: true, mood: ["#c9a0c0", 0.25], cam: live(mv([0.0, 1.0, 0.6, 44], [0.0, 0.95, 1.1, 42])), act: (A, lt, u, T) => {
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: 0, sc: 0.8 }) });
    tarp(A, RB.x, RB.z, clamp((lt - 0.25) / 0.5)); dust(A, lt - 0.75, RB.x, RB.z, 0.8);
    A.a(THEO, 1, -0.7, 3.9, { expr: lt > 0.7 ? "nervous" : "smile", look: lt > 0.7 ? 1 : 0.3, facing: lt > 0.7 ? 1 : 0, armB: -0.2 });
  } },
  // 7 — "Porque a mãe dele tinha uma regra:" — mãe séria na sala
  { t0: 12.89, L: "hall", cam: live(mv([-0.1, 1.15, 0.0, 44], [0.0, 1.2, 0.6, 42])), act: (A, lt, u, T) => {
    A.a(LUCIA, 2, 0.45, 3.3, { expr: "stern", look: -0.5, facing: -1 });
    A.a(THEO, 1, -0.5, 2.7, { expr: "nervous", look: 0.6, facing: 1 });
  } },
  // 8 — "nada de trazer lixo pra casa": dedo balançando, Theo engole seco
  { t0: 14.6, L: "hall", cam: live(mv([0.55, 1.55, 1.6, 40], [0.5, 1.55, 1.95, 38])), act: (A, lt, u, T) => {
    A.a(LUCIA, 2, 0.45, 3.3, { expr: "stern", look: -0.6, facing: -1, wave: Math.sin(lt * 14) });
    sweat(A, -0.15, 1.2, 2.69, lt); A.a(THEO, 1, -0.6, 2.7, { expr: "nervous", look: 0.7, facing: 1 });
  } },
  // 9 — "Por três noites, o Theo trabalhou escondido": três noites em cortes de tempo
  { t0: 16.64, L: "garage", night: true, mood: ["#6c6ab8", 0.5], cam: (u, lt) => { const n = Math.min(2, Math.floor(lt / 1.1)); return C([-0.1, 0.2, -0.05][n] + 0.08 * (lt % 1.1), [1.1, 0.95, 0.85][n], [-0.2, 0.7, 1.3][n] + 0.25 * (lt % 1.1), 42); }, act: (A, lt, u, T) => {
    const n = Math.min(2, Math.floor(lt / 1.1));
    bulb(A, 0.1, 2.5, 3.1, T, 0.9); moonGlow(A);
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: 0, panel: 1, sc: 0.8 }) });
    const P2 = [[-0.55, 3.75, "neutral", 0.6], [-0.4, 3.9, "neutral", 0.8], [-0.6, 3.7, "dazed", 0.7]] as const;
    A.a(THEO, 1, P2[n][0], P2[n][1], { expr: P2[n][2], crouch: P2[n][3], look: 0.8, facing: 1, prop: ["screwdriver", T] });
    if (n === 1) sparks(A, (lt - 1.1) % 0.45, RB.x - 0.05, 0.45, RB.z - 0.1, 10, Math.floor(lt / 0.45));
  } },
  // 10 — "Parafuso": parafuso girando e subindo
  { t0: 19.95, L: "garage", night: true, mood: ["#6c6ab8", 0.4], cam: live(mv([RB.x + 0.02, 0.3, RB.z - 0.95, 40], [RB.x + 0.04, 0.3, RB.z - 0.8, 40]), 0.01), act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.9);
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: 0, panel: 0, sc: 0.8 }) });
    A.fx(RB.z - 0.15, (g, c) => { const up = 0.03 * easeOut(lt / 0.8), [sx, sy, s] = P(c, RB.x + 0.07, 0.25 + up, RB.z - 0.12);
      g.save(); g.translate(sx, sy); g.fillStyle = "#c9ced6"; g.strokeStyle = INK; g.lineWidth = 0.004 * s; g.beginPath(); g.arc(0, 0, 0.022 * s, 0, 7); g.fill(); g.stroke();
      g.rotate(lt * 14); g.beginPath(); g.moveTo(-0.018 * s, 0); g.lineTo(0.018 * s, 0); g.stroke();
      g.rotate(-lt * 14); g.fillStyle = "#c9ced6"; g.fillRect(-0.003 * s, -0.11 * s, 0.006 * s, 0.1 * s); g.fillStyle = "#e2453c"; g.beginPath(); g.ellipse(0, -0.16 * s, 0.022 * s, 0.06 * s, 0, 0, 7); g.fill(); g.stroke();
      g.fillStyle = "#f5c9a0"; g.beginPath(); g.ellipse(0.01 * s, -0.2 * s, 0.05 * s, 0.035 * s, 0.3, 0, 7); g.fill(); g.stroke(); g.restore(); });
    sparks(A, T - 20.05, RB.x + 0.07, 0.25, RB.z - 0.13, 8, 7);
  } },
  // 11 — "fio": dois fios se encostando, faísca
  { t0: 20.85, L: "garage", night: true, mood: ["#6c6ab8", 0.4], cam: live(mv([RB.x - 0.08, 0.26, RB.z - 1.15, 40], [RB.x - 0.06, 0.26, RB.z - 1.0, 40]), 0.01), act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.9);
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: 0, panel: 1, sc: 0.8 }) });
    A.fx(RB.z - 0.2, (g, c) => { const k = easeOut(clamp(lt / 0.3)), [ax, ay, s] = P(c, RB.x - 0.3, 0.22, RB.z - 0.15), [bx, by] = P(c, RB.x + 0.12, 0.21, RB.z - 0.15), mid = lerp(ax + 0.1 * s, (ax + bx) / 2, k);
      g.lineCap = "round"; for (const [col, x0, x1, dy] of [["#e2453c", ax, mid - 0.004 * s, -0.01], ["#3f6fb5", bx, mid + 0.004 * s, 0.01]] as [string, number, number, number][]) { g.strokeStyle = INK; g.lineWidth = 0.022 * s; g.beginPath(); g.moveTo(x0, ay + dy * s); g.quadraticCurveTo((x0 + x1) / 2, ay + 0.05 * s, x1, ay); g.stroke(); g.strokeStyle = col; g.lineWidth = 0.014 * s; g.stroke(); } });
    sparks(A, lt - 0.28, RB.x - 0.09, 0.21, RB.z - 0.17, 10, 9);
  } },
  // 12 — "pilha de controle remoto": a pilha pula do controle para o robô
  { t0: 21.48, L: "garage", night: true, mood: ["#6c6ab8", 0.45], cam: live(mv([-0.2, 0.75, 1.9, 42], [-0.1, 0.75, 2.25, 40])), act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.9);
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: 0, panel: 1, sc: 0.8 }) });
    A.a(THEO, 1, -0.55, 3.85, { expr: lt < 0.6 ? "whistle" : "smile", crouch: 0.6, look: 0.6, facing: 1 });
    A.fx(3.6, (g, c) => { const [rx, ry, s] = P(c, -0.3, 0.55, 3.7); g.fillStyle = "#24222a"; g.strokeStyle = INK; g.lineWidth = 0.008 * s; g.fillRect(rx - 0.05 * s, ry - 0.14 * s, 0.1 * s, 0.22 * s);
      for (let i = 0; i < 6; i++) { g.fillStyle = ["#e2453c", "#e9e2d0", "#e9e2d0", "#5d7a3a", "#e9e2d0", "#3f6fb5"][i]; g.beginPath(); g.arc(rx + (i % 2 ? 0.022 : -0.022) * s, ry - 0.1 * s + Math.floor(i / 2) * 0.05 * s, 0.012 * s, 0, 7); g.fill(); }
      const k = clamp((lt - 0.45) / 0.55), bx = lerp(-0.3, RB.x - 0.02, k), by = 0.6 + 0.45 * Math.sin(k * Math.PI) - 0.25 * k, [px, py] = P(c, bx, by, lerp(3.7, RB.z - 0.12, k));
      g.save(); g.translate(px, py); g.rotate(k * 9); g.fillStyle = "#d9b24a"; g.fillRect(-0.016 * s, -0.04 * s, 0.032 * s, 0.08 * s); g.fillStyle = "#2a2632"; g.fillRect(-0.016 * s, 0.02 * s, 0.032 * s, 0.02 * s); g.strokeRect(-0.016 * s, -0.04 * s, 0.032 * s, 0.08 * s); g.restore(); });
    sparks(A, lt - 1.0, RB.x - 0.02, 0.32, RB.z - 0.12, 6, 11);
  } },
  // 13 — "Vai… por favor, liga.": Theo implorando
  { t0: 23.0, L: "garage", night: true, mood: ["#6c6ab8", 0.45], cam: live(mv([-0.45, 1.0, 2.35, 42], [-0.45, 1.0, 2.75, 40]), 0.015), act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.9);
    A.items.push({ z: 3.45, d: () => robot(A.g, A.cam, 0.15, 0, 3.45, T, { sit: true, armL: false, eye: 0, sc: 0.8 }) });
    A.a(THEO, 1, -0.55, 3.9, { expr: "sad", mouth: talk("T", T), crouch: 0.55, look: 0.7, facing: 1, headTilt: 6 });
  } },
  // 14 — "Na terceira noite, o olho acendeu.": olho escuro… e ACENDE
  { t0: 25.32, L: "garage", night: true, mood: ["#6c6ab8", 0.5], bloom: 0.7, cam: (u, lt) => { const [hx, hy] = head(RB.x, 0, 0, 0.8, true); const k = smooth(u); return C(hx, hy - 0.02, lerp(RB.z - 1.0, RB.z - 0.55, k), 40); }, act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.6);
    const on = T >= 26.92 ? clamp((T - 26.92) / 0.08) : 0;
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: on ? 1 : 0.04, sc: 0.8 }) });
    if (on) A.light((g) => { const age = T - 26.92; glow(g, VW / 2, VH * 0.48, VW * 1.1, "rgba(150,230,255,1)", 0.7 * Math.exp(-age * 5)); });
    sparks(A, T - 26.95, RB.x + 0.1, 0.98, RB.z, 16, 13);
  } },
  // 15 — "Sistema reiniciado.": robô senta, Theo cai sentado
  { t0: 27.64, L: "garage", night: true, mood: ["#6c6ab8", 0.42], bloom: 0.6, cam: live(mv([0.0, 0.85, 0.9, 44], [0.0, 0.85, 1.35, 42])), act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.9);
    const rise = smooth(clamp(lt / 0.5));
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: rEye(T), look: -0.8, tilt: lerp(-0.3, 0.12, rise), sc: 0.8 }) });
    A.light((g) => { const [hx, hy] = head(RB.x, 0, 0, 0.8, true), [sx, sy, s] = P(A.cam, hx, hy, RB.z); glow(g, sx - 0.6 * s, sy + 0.2 * s, 1.4 * s, "rgba(80,200,255,1)", 0.25); });
    const fell = lt > 0.3;
    A.a(THEO, 1, -0.6, 3.75, { expr: "shock", mode: fell ? "sit" : "stand", crouch: fell ? 0 : 0.5, look: 0.8, facing: 1, armB: fell ? undefined : 0.9 });
    dust(A, lt - 0.32, -0.6, 3.76, 0.7);
  } },
  // 16 — "Olá… Lúcia?": close no robô acenando com o único braço
  { t0: 30.0, L: "garage", night: true, mood: ["#6c6ab8", 0.4], bloom: 0.6, cam: live(mv([RB.x - 0.05, 0.62, RB.z - 1.55, 42], [RB.x - 0.05, 0.62, RB.z - 1.3, 40]), 0.015), act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.8);
    const wave = smooth(clamp((T - 30.0) / 0.3)) * (T < 31.3 ? 1 : 1 - smooth((T - 31.3) / 0.3));
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: rEye(T), look: -0.7, armR: wave, tilt: T > 31.35 ? 0.3 : 0, sc: 0.8 }) });
  } },
  // 17 — Theo: "Lúcia? Esse é o nome da minha mãe!"
  { t0: 32.2, L: "garage", night: true, mood: ["#6c6ab8", 0.4], cam: live(mv([-0.6, 0.62, 2.4, 42], [-0.6, 0.62, 2.75, 40]), 0.02), act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.8);
    A.light((g) => glow(g, VW * 0.95, VH * 0.6, VW * 0.6, "rgba(80,200,255,1)", 0.25));
    A.a(THEO, 1, -0.6, 3.75, { expr: "shock", mouth: talk("T", T), mode: "sit", look: 0.8, facing: 1 });
    sweat(A, -0.38, 0.95, 3.74, lt);
  } },
  // 18 — "E foi aí que a porta da garagem abriu.": porta abre, luz da casa entra, mãe em silhueta
  { t0: 34.67, L: "garage", night: true, mood: ["#6c6ab8", 0.45], cam: live(mv([0.6, 1.2, 0.4, 44], [0.9, 1.25, 1.0, 42])), act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.8);
    const op = smooth(clamp((T - 36.2) / 0.35)); houseDoor(A, op, op);
    if (op > 0.3) A.a(LUCIA, 2, 2.28, 5.9, { expr: "stern" }, { dark: 0.85, darkCol: "#1a1020", shadow: 0 });
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: rEye(T, 0.8), look: op > 0.3 ? 1 : -0.6, sc: 0.8 }) });
    A.a(THEO, 1, -0.6, 3.75, { expr: op > 0.3 ? "fear" : "nervous", mode: "sit", look: op > 0.3 ? 1 : 0.8, facing: 1 });
  } },
  // 19 — "Theo! O que é isso aqui?": mãe brava na porta
  { t0: 36.87, L: "garage", night: true, mood: ["#8a7ab8", 0.3], cam: live(mv([2.0, 1.45, 3.0, 42], [2.1, 1.45, 3.4, 40]), 0.02), act: (A, lt, u, T) => {
    houseDoor(A, 1, 1);
    A.a(LUCIA, 2, 2.28, 5.6, { expr: "shout", mouth: talk("M", T), look: -0.7, facing: -1, wave: lt > 0.8 ? 0.2 : undefined });
  } },
  // 20 — "Ela olhou pro robô.": close da mãe, a bronca vira susto
  { t0: 38.85, L: "garage", night: true, mood: ["#8a7ab8", 0.3], cam: live(mv([2.25, 1.62, 4.1, 40], [2.25, 1.62, 4.35, 38]), 0.01), act: (A, lt, u, T) => {
    houseDoor(A, 1, 1);
    A.a(LUCIA, 2, 2.28, 5.6, { expr: lt < 0.6 ? "stern" : "shock", look: -0.9, facing: -1 });
  } },
  // 21 — "O robô olhou pra ela.": close do robô virando o olho
  { t0: 40.66, L: "garage", night: true, mood: ["#6c6ab8", 0.4], bloom: 0.6, cam: live(mv([RB.x + 0.1, 0.62, RB.z - 1.2, 40], [RB.x + 0.05, 0.62, RB.z - 1.0, 38]), 0.01), act: (A, lt, u, T) => {
    bulb(A, 0.1, 2.5, 3.1, T, 0.8);
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: 0.95, look: lerp(-0.6, 1, smooth(clamp((lt - 0.2) / 0.4))), tilt: lerp(0, -0.18, smooth(clamp((lt - 0.2) / 0.5))), sc: 0.8 }) });
  } },
  // 22 — "Lúcia. Você cresceu.": por cima do ombro do robô, mãe chegando perto
  { t0: 42.17, L: "garage", night: true, mood: ["#7a72b8", 0.36], bloom: 0.6, cam: live(mv([0.7, 0.95, 1.5, 42], [0.85, 0.98, 1.9, 40])), act: (A, lt, u, T) => {
    houseDoor(A, 1, 0.8); bulb(A, 0.1, 2.5, 3.1, T, 0.8);
    const mx = lerp(2.0, 1.25, smooth(clamp(lt / 1.2))), mz = lerp(5.0, 4.3, smooth(clamp(lt / 1.2)));
    A.a(LUCIA, 2, mx, mz, { expr: T > 44.2 ? "relief_open" : "shock", look: -0.6, facing: -1, mode: lt < 1.2 ? "stroll" : "stand", phase: (lt * 1.4) % 1 });
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: rEye(T), look: 1, happy: T > 44.25 ? 1 : 0, sc: 0.8 }) });
  } },
  // 23 — "Faísca? Eu te construí quando tinha a sua idade.": mãe ajoelhada, Theo ao fundo de boca aberta
  { t0: 45.15, L: "garage", night: true, mood: ["#7a72b8", 0.34], cam: live(mv([0.45, 0.72, 1.7, 42], [0.5, 0.72, 2.05, 40]), 0.02), act: (A, lt, u, T) => {
    houseDoor(A, 1, 0.7); bulb(A, 0.1, 2.5, 3.1, T, 0.8);
    A.a(LUCIA, 2, 1.0, 3.75, { expr: "relief_open", mouth: talk("M", T, "o"), mode: "sit", look: -0.8, facing: -1, headTilt: -6 });
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: 0.95, look: 1, happy: 1, sc: 0.8 }) });
    A.a(THEO, 1, -0.55, 4.5, { expr: "shock", look: 0.6, facing: 1 });
  } },
  // 24 — flashback: "Ela jogou ele fora…" — menina deixa o robô novinho no ferro-velho, na chuva
  { t0: 48.27, L: "junk", v: "rain", mood: ["#e0b888", 0.3], wx: ["rain", 260, 0.4], sat: 0.85, cam: live(mv([-0.35, 0.85, 2.3, 42], [-0.2, 0.85, 2.6, 40])), act: (A, lt, u, T) => {
    const k = clamp((lt - 0.35) / 0.4), drop = easeIn(k);
    A.items.push({ z: 4.4, d: () => robot(A.g, A.cam, lerp(-0.4, 0.05, k), lerp(0.6, 0.32, drop), 4.4, T, { rot: lerp(0, -0.45, drop), rust: 0, eye: 0, sc: 0.8, armL: true }) });
    dust(A, lt - 0.75, 0.05, 4.4, 0.6);
    const walk = lt > 0.9;
    if (!walk) A.a(LUCIA_KID, 3, -0.9, 4.8, { expr: "sad", look: 0.6, facing: 1, crouch: 0.3 * (1 - k), armB: 0.8 * (1 - k) });
    else walkS(A, LUCIA_KID, 3, lt - 0.9, -0.9, 4.9, -0.9, { expr: "sad" });
  } },
  // 25 — flashback: "…no dia em que disseram que menina não levava jeito pra robótica"
  { t0: 50.1, L: "fair", mood: ["#c9a27a", 0.42], sat: 0.85, cam: live(mv([0.0, 1.15, -0.4, 44], [0.05, 1.1, 0.2, 42])), act: (A, lt, u, T) => {
    A.fx(4.0, (g, c) => { const [x0, y0, s] = P(c, -1.0, 0.85, 4.0); g.fillStyle = "#3f6fb5"; g.strokeStyle = INK; g.lineWidth = 0.012 * s; g.fillRect(x0, y0, 2.0 * s, 0.85 * s); g.strokeRect(x0, y0, 2.0 * s, 0.85 * s); });
    A.items.push({ z: 3.98, d: () => robot(A.g, A.cam, 0.35, 0.85, 3.98, T, { rust: 0, eye: 0.9, sc: 0.75, armR: 0.3 }) });
    A.a(LUCIA_KID, 3, -0.45, 4.35, { expr: lt < 0.5 ? "smile" : "sad", look: 0.5, facing: 1 });
    const laugh = lt > 0.5;
    A.a(BOY1, 4, 0.95, 3.5, { expr: laugh ? "laugh" : "smile", look: -1, facing: -1, wave: laugh ? 0.3 + 0.2 * Math.sin(lt * 10) : undefined, crouch: laugh ? 0.08 + 0.06 * Math.sin(lt * 18) : 0 });
    A.a(BOY2, 5, 1.35, 4.2, { expr: laugh ? "laugh" : "neutral", look: -1, facing: -1, crouch: laugh ? 0.1 + 0.08 * Math.sin(lt * 16 + 1) : 0 });
    A.a(BOY3, 6, -1.05, 3.7, { expr: laugh ? "grin" : "neutral", look: 1, facing: 1, crouch: laugh ? 0.06 * Math.sin(lt * 15) : 0 });
  } },
  // 26 — "E eu acreditei.": mãe, olhos baixos
  { t0: 52.35, L: "garage", night: true, mood: ["#7a72b8", 0.36], cam: live(mv([0.95, 0.85, 2.05, 40], [0.95, 0.85, 2.3, 38]), 0.01), act: (A, lt, u, T) => {
    houseDoor(A, 1, 0.7); bulb(A, 0.1, 2.5, 3.1, T, 0.8);
    A.a(LUCIA, 2, 1.0, 3.75, { expr: "sad", mouth: talk("M", T, "o"), mode: "sit", look: -0.3, facing: -1, headTilt: -8, blink: 0.6 });
  } },
  // 27 — "Naquela noite, a regra da casa mudou.": a casa de fora, garagem acesa
  { t0: 53.74, L: "houseN", fade: 0.25, cam: live(mv([-1.0, 2.6, -4.0, 46], [-1.6, 1.6, 1.5, 44])), act: (A, lt, u, T) => {
    A.light((g) => { const [sx, sy, s] = P(A.cam, -2.45, 1.1, 13.9); glow(g, sx, sy, 2.6 * s, "rgba(255,200,120,1)", 0.6); });
  } },
  // 28 — "Pega a chave de fenda, filho. Vamos consertar o outro braço.": os três juntos
  { t0: 56.12, L: "garage", night: true, mood: ["#8a7ab8", 0.3], fade: 0.2, bloom: 0.6, cam: live(mv([0.3, 0.95, 1.6, 42], [0.25, 1.15, 0.2, 46])), act: (A, lt, u, T) => {
    houseDoor(A, 1, 0.8); bulb(A, 0.1, 2.5, 3.1, T, 1);
    const give = smooth(clamp((lt - 1.4) / 0.4));
    A.a(LUCIA, 2, 1.0, 3.75, { expr: "relief_open", mouth: talk("M", T, "o"), mode: "sit", look: -0.9, facing: -1, prop: give < 0.5 ? ["screwdriver", 0] : null });
    A.a(THEO, 1, -0.5, 3.75, { expr: give > 0.5 ? "grin" : "smile", crouch: 0.5, look: 0.8, facing: 1, prop: give >= 0.5 ? ["screwdriver", T * 0.2] : null });
    A.items.push({ z: RB.z, d: () => robot(A.g, A.cam, RB.x, 0, RB.z, T, { sit: true, armL: false, eye: 1, happy: 1, armR: lt > 2.6 ? 1 : 0, look: 0, sc: 0.8 }) });
  } },
];
SH.forEach((s, i) => { if (s.t1 === undefined) s.t1 = SH[i + 1]?.t0 ?? DUR; });

let BUF: HTMLCanvasElement | null = null;
const drawShot = (g: Ctx, sh: Shot, t: number) => {
  const lt = t - sh.t0, u = clamp(lt / (sh.t1! - sh.t0)), cam = sh.cam(u, lt), L = loc(sh.L, sh.v ?? "");
  const [kx, ky] = shake(t);
  g.save(); if (kx || ky) { g.translate(VW / 2 + kx, VH / 2 + ky); g.scale(1.03, 1.03); g.translate(-VW / 2, -VH / 2); }
  if (L.sky) skyGrad(g, cam, L.sky[0], L.sky[1]); else { g.fillStyle = "#2a2632"; g.fillRect(0, 0, VW, VH); }
  drawGround(g, cam, L.ground);
  const A = new Sc(g, cam, t);
  for (const l of L.layers) A.items.push({ z: l.z, d: () => drawLayer(g, cam, l) });
  sh.act?.(A, lt, u, t);
  A.items.sort((a, b) => b.z - a.z).forEach((it) => it.d());
  if (sh.mood) tint(g, sh.mood[0], sh.mood[1], "multiply");
  if (sh.wx) weather(g, lt, sh.wx[0], sh.wx[1], sh.wx[2]);
  A.lights.forEach((d) => d(g));
  g.restore();
  A.overs.forEach((d) => d(g));
};
export const renderFrame = (g: Ctx, t: number) => {
  let i = SH.findIndex((s) => t >= s.t0 && t < s.t1!); if (i < 0) i = SH.length - 1;
  const sh = SH[i];
  drawShot(g, sh, t);
  const f = sh.fade ?? 0;
  if (f && i > 0 && t - sh.t0 < f) {
    if (!BUF) BUF = mk(VW, VH); const b = BUF.getContext("2d")!; b.setTransform(1, 0, 0, 1, 0, 0); drawShot(b, SH[i - 1], t);
    g.save(); g.globalAlpha = 1 - smooth((t - sh.t0) / f); g.drawImage(BUF, 0, 0); g.restore();
  }
  post(g, t, 0.4, sh.bloom ?? 0.45, sh.sat ?? 1.15);
  // flash branco depois do gancho + escurecer no fim
  if (t > 2.15 && t < 2.35) { g.fillStyle = `rgba(255,255,255,${0.7 * (1 - (t - 2.15) / 0.2)})`; g.fillRect(0, 0, VW, VH); }
  if (t > DUR - 0.9) { g.fillStyle = `rgba(0,0,0,${smooth((t - (DUR - 0.9)) / 0.9)})`; g.fillRect(0, 0, VW, VH); }
};
export const SHOT_LIST = SH.map((s) => ({ t0: s.t0, t1: s.t1!, L: s.L }));
