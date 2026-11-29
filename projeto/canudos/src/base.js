// Base do filme: cenários em cache, câmera, atores (bonecos com luz e sombra), multidão em cache, efeitos.
import { Plano, Camera, desenharPlano, desenharChao, chaves, W, H } from "./motor2d.js";
import * as PT from "./pintura.js";
import * as S from "./sertao.js";
import { desenharBoneco, POSE_PADRAO, CARTAO, passo } from "./boneco.js";
import { clamp, lerp, smooth, hash, tremida } from "./util.js";
export { W, H, clamp, lerp, smooth, hash, POSE_PADRAO, passo, chaves, S, PT };

// ---------- cenários (cada um montado uma vez e guardado) ----------
const CACHE = new Map();
export function cenario(tipo, modo = "dia", extra = "") {
  const k = tipo + "|" + modo + "|" + extra;
  if (CACHE.has(k)) return CACHE.get(k);
  const P = [], fg = [];
  const pal = S.PALETAS[modo] || S.PALETAS.dia;
  const ceu = new Plano({ x: 40, y: -80, z: 700, larguraM: 1400, alturaM: 600, ppm: 2, pintar: S.ceuSertao(modo) });
  const escuro = modo === "noite" || modo === "fogo";
  let tex = S.texturaSertao(escuro ? (modo === "noite" ? "noite" : "cinza") : extra === "rachado" ? "rachado" : "seco");
  const serraLonge = escuro ? ["#3a3352", "#5a4a5a"] : modo === "tarde" ? ["#8a7a9a", "#c89a7a"] : modo === "tempestade" ? ["#6a6470", "#8a7a6e"] : ["#9a9ab8", "#d0b898"];
  const serraPerto = escuro ? ["#3e3438", "#5a463e"] : modo === "tarde" ? ["#8a6a52", "#b0805a"] : ["#a08460", "#c49a6a"];
  if (tipo === "cidade") {
    tex = S.texturaSertao("rua");
    P.push(new Plano({ x: 0, y: 0, z: 260, larguraM: 900, alturaM: 60, ppm: 3, pintar: S.serra("#6a8a6a", "#9ab09a", 2.2, 0.8) }));
    P.push(new Plano({ x: 0, y: 0, z: 26, larguraM: 30, alturaM: 13, ppm: 45, pintar: S.palacio() }));
    for (let i = 0; i < 6; i++) P.push(new Plano({ x: -22 + i * 9 + hash(i) * 2, y: 0, z: 18 + hash(i * 3) * 4, larguraM: 6, alturaM: 12, ppm: 50, pintar: PT.palmeira(i * 5 + 1) }));
  } else {
    P.push(new Plano({ x: 0, y: 0, z: 330, larguraM: 1000, alturaM: 110, ppm: 2.5, pintar: S.serra(serraLonge[0], serraLonge[1], 1.7, 0.85, 0) }));
    P.push(new Plano({ x: -20, y: 0, z: 150, larguraM: 420, alturaM: 32, ppm: 5, pintar: S.serra(serraPerto[0], serraPerto[1], 4.4, 0.75, 1800, escuro ? "rgba(20,15,20,0.5)" : "rgba(80,70,50,0.45)") }));
    const nArv = tipo === "cidadezinha" ? 4 : 16;
    for (let i = 0; i < nArv; i++) P.push(new Plano({ x: -60 + i * 8 + hash(i + 2) * 5, y: 0, z: 30 + hash(i * 3 + 1) * 45, larguraM: 6, alturaM: 6.5, ppm: 40, pintar: S.arvoreSeca(i * 7 + 1, extra === "rachado" ? 0.05 : 0.25) }));
    for (let i = 0; i < 9; i++) P.push(new Plano({ x: -26 + i * 6.5 + hash(i * 5) * 3, y: 0, z: 12 + hash(i * 7) * 30, larguraM: 2.6, alturaM: 4.2, ppm: 70, pintar: S.mandacaru(i * 3 + 2) }));
    for (let i = 0; i < 14; i++) P.push(new Plano({ x: -30 + i * 4.5 + hash(i * 9) * 3, y: 0, z: 9 + hash(i * 11) * 30, larguraM: 2.2, alturaM: 1.2, ppm: 70, pintar: S.arbusto(i * 4 + 1) }));
    for (let i = 0; i < 6; i++) P.push(new Plano({ x: -18 + i * 7 + hash(i * 13) * 3, y: 0, z: 10 + hash(i * 17) * 22, larguraM: 1.8 + hash(i) * 1.5, alturaM: 0.9 + hash(i * 2) * 0.8, ppm: 80, pintar: S.pedra(i * 3) }));
    if (tipo === "vila") {
      const est = extra === "ruina" ? "ruina" : extra === "fogo" ? "fogo" : "inteira";
      P.push(new Plano({ x: 6, y: 0, z: 46, larguraM: 18, alturaM: 15, ppm: 30, pintar: S.igreja(est) }));
      let n = 0;
      for (let fila = 0; fila < 7; fila++) for (let i = 0; i < 9; i++) {
        const z = 24 + fila * 9 + hash(fila * 10 + i) * 4, x = -30 + i * 7.5 + hash(fila * 13 + i) * 3 + (fila % 2) * 3;
        if (Math.abs(x - 6) < 9 && z > 38 && z < 56) continue;
        P.push(new Plano({ x, y: 0, z, larguraM: 5.5, alturaM: 3.6, ppm: 45, pintar: S.casaTaipa(fila * 9 + i, est === "fogo" && hash(n) < 0.6 ? "fogo" : est === "ruina" ? (hash(n) < 0.85 ? "ruina" : "inteira") : "inteira") }));
        P[P.length - 1].ordem = n++; P[P.length - 1].casa = true;
      }
      for (let i = 0; i < 4; i++) { const p = new Plano({ x: -12 + i * 7.5, y: 0, z: 15 + hash(i * 3) * 4, larguraM: 5.5, alturaM: 3.6, ppm: 60, pintar: S.casaTaipa(100 + i, est === "fogo" ? "fogo" : est === "ruina" ? "ruina" : "inteira") }); p.casa = true; p.ordem = -1; P.push(p); }
    }
    if (tipo === "acampamento") for (let i = 0; i < 10; i++) P.push(new Plano({ x: -24 + i * 5 + hash(i) * 2, y: 0, z: 16 + (i % 3) * 6, larguraM: 3.6, alturaM: 2.6, ppm: 60, pintar: S.barraca(i) }));
    if (tipo === "fazenda") { P.push(new Plano({ x: 3, y: 0, z: 22, larguraM: 9, alturaM: 4.4, ppm: 50, pintar: S.casaTaipa(77, "ruina") })); P.push(new Plano({ x: -8, y: 0, z: 26, larguraM: 6, alturaM: 3.8, ppm: 50, pintar: S.casaTaipa(78, "ruina") })); }
  }
  fg.push(new Plano({ x: 0, y: 0, z: 3.4, larguraM: 10, alturaM: 0.6, ppm: 200, pintar: tipo === "cidade" ? () => {} : S.capimSeco(5, 220, escuro ? ["#5a4a4a", "#4a3a3a", "#6a5a52"] : undefined) }));
  const mid = new Plano({ x: 0, y: 0, z: 7.5, larguraM: 22, alturaM: 0.45, ppm: 110, pintar: tipo === "cidade" ? () => {} : S.capimSeco(9, 380, escuro ? ["#4a3e40", "#5a4a46"] : undefined) });
  P.push(mid);
  const c = { tipo, modo, pal, ceu, P, fg, tex };
  CACHE.set(k, c);
  return c;
}

// ---------- atores ----------
const bon = document.createElement("canvas"); bon.width = CARTAO.CW; bon.height = CARTAO.CH; const bg = bon.getContext("2d");
const tint = document.createElement("canvas"); tint.width = CARTAO.CW; tint.height = CARTAO.CH; const tg = tint.getContext("2d");
function tingir(luz, src = bon) {
  tg.clearRect(0, 0, tint.width, tint.height); tg.globalCompositeOperation = "source-over"; tg.drawImage(src, 0, 0);
  tg.globalCompositeOperation = "multiply"; tg.fillStyle = luz; tg.fillRect(0, 0, tint.width, tint.height);
  tg.globalCompositeOperation = "destination-in"; tg.drawImage(src, 0, 0); tg.globalCompositeOperation = "source-over";
  return tint;
}
const SPR = new Map();
// desenha um boneco no mundo; a = {F, x, y, z, P, escala, rot, cache, sombra, alfa}
export function desenharAtor(g, cam, a, luz) {
  const pr = cam.proj(a.x, a.y || 0, a.z); if (!pr) return null;
  const esc = (a.escala || 1) * (a.F.escala || 1), s = pr.s / CARTAO.PX * esc;
  if (pr.x < -400 || pr.x > W + 400 || s * CARTAO.CH < 4) return null;
  let img, r = null;
  const pequeno = s * CARTAO.CH < 260;
  if (a.cache && pequeno) {
    const k = a.cache + "|" + luz;
    if (!SPR.has(k)) { r = desenharBoneco(bg, a.F, a.P); const src = tingir(luz); const c = document.createElement("canvas"); c.width = CARTAO.CW * 0.3; c.height = CARTAO.CH * 0.3; c.getContext("2d").drawImage(src, 0, 0, c.width, c.height); SPR.set(k, c); }
    img = SPR.get(k);
  } else { r = desenharBoneco(bg, a.F, a.P); img = tingir(luz); }
  if (a.sombra !== false && !a.rot) { g.save(); g.fillStyle = "rgba(30,20,40,0.35)"; if (!pequeno) g.filter = "blur(5px)"; g.beginPath(); g.ellipse(pr.x - 0.25 * pr.s * esc, pr.y, 0.45 * pr.s * esc, 0.09 * pr.s * esc, 0, 0, 7); g.fill(); g.restore(); }
  g.save(); if (a.alfa !== undefined) g.globalAlpha = a.alfa;
  g.translate(pr.x, pr.y); if (a.rot) g.rotate(a.rot); if (a.espelho) g.scale(-1, 1);
  g.drawImage(img, -CARTAO.OX * s, -CARTAO.OY * s, CARTAO.CW * s, CARTAO.CH * s);
  g.restore();
  return { pr, s, r, esc };
}
// posição da mão (m no cartão) na tela
export const maoTela = (res, k = "maoD") => res && res.r ? { x: res.pr.x + res.r[k][0] * res.pr.s * res.esc, y: res.pr.y - res.r[k][1] * res.pr.s * res.esc } : null;

export function pose(t, seed, extra = {}) {
  const P = POSE_PADRAO();
  P.respira = 0.5 + 0.5 * Math.sin(t * 2 + seed);
  P.piscar = ((t + seed * 0.7) % (2.6 + hash(seed) * 1.2)) < 0.1 ? 1 : 0;
  P.cab = 0.03 * Math.sin(t * 0.8 + seed);
  return Object.assign(P, extra);
}
// fala: boca abrindo e fechando
export const falar = (P, t, k = 1) => { P.fala = k * Math.max(0, Math.sin(t * 17) * Math.sin(t * 5.3 + 1)); return P; };

// ---------- câmera de cada plano ----------
// ini/keys como em chaves(); t local; deriva lenta para nunca ficar parada
export function camera(cam, ini, keys, t, tremor = [0, 0]) {
  const c = chaves({ fy: 1.2, fz: 10, yf: 0.5, ...ini }, keys)(t);
  const kd = clamp((c.fz - c.z) / 10, 0.12, 2); cam.fov = c.fov; cam.x = c.x + (Math.sin(t * 0.6) * 0.04 + t * 0.012) * kd; cam.y = c.y + Math.sin(t * 0.8 + 1) * 0.02 * kd; cam.z = c.z + t * 0.03 * kd;
  cam.alvoY = cam.y; cam.ox = tremor[0]; cam.oy = 0;
  // enquadra: o ponto (fy, fz) cai na altura yf da tela (nunca olha só para o céu)
  const s = cam.f / Math.max(0.5, c.fz - cam.z);
  cam.oy = c.yf * H + (c.fy - cam.y) * s - H / 2 + tremor[1];
}

// desenha o cenário + uma lista de "coisas" (atores e efeitos com z), ordenadas por profundidade
export function desenharMundo(g, cam, C, coisas, foco, abertura = 0.06, filtroCasa = null) {
  desenharPlano(g, cam, C.ceu, foco, abertura * 0.5);
  desenharChao(g, cam, C.tex, C.pal.nevoa, 300, 3);
  const L = [];
  for (const p of C.P) { if (filtroCasa && p.casa && !filtroCasa(p)) continue; L.push({ z: p.z, f: () => desenharPlano(g, cam, p, foco, abertura) }); }
  for (const c of coisas) L.push(c);
  L.sort((a, b) => b.z - a.z);
  for (const o of L) o.f();
}
export function frente(g, cam, C, foco) { for (const p of C.fg) desenharPlano(g, cam, p, foco, 0.06); }

// luz quente de lado + vinheta
export function acabamento(g, modo, t) {
  const quente = modo === "fogo" ? "rgba(255,120,50,0.35)" : modo === "noite" ? "rgba(90,110,200,0.25)" : "rgba(255,190,110,0.25)";
  const gl = g.createRadialGradient(W * 0.95, H * 0.3, 0, W * 0.95, H * 0.3, H * 0.8); gl.addColorStop(0, quente); gl.addColorStop(1, "rgba(0,0,0,0)");
  g.globalCompositeOperation = "soft-light"; g.fillStyle = gl; g.fillRect(0, 0, W, H); g.globalCompositeOperation = "source-over";
  const vg = g.createRadialGradient(W / 2, H / 2, H * 0.33, W / 2, H / 2, H * 0.75); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, modo === "noite" || modo === "fogo" ? "rgba(5,5,15,0.6)" : "rgba(20,10,30,0.45)");
  g.fillStyle = vg; g.fillRect(0, 0, W, H);
}

// ---------- efeitos ----------
// clarão de tiro (estrela amarela + fumacinha), em coordenadas de tela
export function tiro(g, x, y, s, u) { // u: 0..1 dentro de ~0,25 s
  if (u < 0 || u > 1) return;
  if (u < 0.35) { const r = s * (1 - u / 0.35) * 0.5 + s * 0.15; g.save(); g.fillStyle = "#fff6b0"; g.beginPath(); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2, rr = i % 2 ? r * 0.35 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); g.fillStyle = "rgba(255,170,60,0.8)"; g.beginPath(); g.arc(x, y, r * 0.3, 0, 7); g.fill(); g.restore(); }
  S.fumaca(g, x + u * s * 0.6, y - u * s * 0.4, s * (0.3 + u * 0.6), [200, 196, 190], 0.5 * (1 - u), Math.floor(x));
}
// explosão de canhão no chão: terra subindo (balística) e fumaça
export function explosao(g, cam, x, z, dt, seed = 0) {
  if (dt < 0 || dt > 2.2) return;
  const pr = cam.proj(x, 0, z); if (!pr) return;
  if (dt < 0.12) { const r = pr.s * 2.5 * (dt / 0.12); g.fillStyle = "rgba(255,230,150,0.9)"; g.beginPath(); g.arc(pr.x, pr.y - r * 0.3, r, 0, 7); g.fill(); }
  for (let i = 0; i < 26; i++) {
    const vx = (hash(seed + i) - 0.5) * 7, vy = 4 + hash(seed * 3 + i) * 7, tt = Math.min(dt, 2 * vy / 9.8);
    const px = x + vx * tt, py = vy * tt - 4.9 * tt * tt, q = cam.proj(px, Math.max(0, py), z + (hash(i * 7) - 0.5) * 2); if (!q) continue;
    g.fillStyle = i % 3 ? "#5a4030" : "#8a6a4a"; g.beginPath(); g.arc(q.x, q.y, Math.max(1.5, q.s * (0.06 + hash(i) * 0.08)), 0, 7); g.fill();
  }
  const u = dt / 2.2; S.fumaca(g, pr.x, pr.y - pr.s * (0.5 + u * 2.5), pr.s * (1 + u * 2.2), [70, 62, 60], 0.75 * (1 - u * 0.8), seed);
}
export { tremida };

// fusão curta entre planos
export const FUSAO = 0.17;
