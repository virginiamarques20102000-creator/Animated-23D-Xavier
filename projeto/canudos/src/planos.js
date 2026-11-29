// Tipos de plano do filme de Canudos. Cada um desenha um quadro no tempo local t (s desde o início do plano).
// ctx.w("palavra") = tempo local da palavra dentro do plano (ou null); ctx.T = duração do plano.
import { W, H, clamp, lerp, smooth, hash, pose, falar, passo, cenario, desenharAtor, desenharMundo, frente, acabamento, camera, maoTela, tiro, explosao, tremida, S } from "./base.js";
import * as F from "./figurinos.js";

const TINTA = "#121118";
const LUZ = { dia: "#fff6ec", tarde: "#fff0e2", tempestade: "#ece8e6", noite: "#c4cce8", fogo: "#ffd6b8", cidade: "#fffaf4" };
const em = (ctx, p, d = 0) => { const v = ctx.w(p); return v === null ? d : v; };
const depois = (t, t0, d = 0.35) => smooth((t - t0) / d);
const mundo = (g, cam, C, coisas, foco, filtro) => { desenharMundo(g, cam, C, coisas, foco, 0.06, filtro); frente(g, cam, C, foco); };
const ator = (g, cam, luz, a) => ({ z: a.z, f: () => desenharAtor(g, cam, a, luz) });
// rifle simples na mão (linha com coronha)
function rifle(g, m, ang, L) { if (!m) return; g.save(); g.translate(m.x, m.y); g.rotate(ang); g.lineCap = "round"; g.strokeStyle = TINTA; g.lineWidth = Math.max(3, L * 0.07); g.beginPath(); g.moveTo(-L * 0.35, 0); g.lineTo(L * 0.65, 0); g.stroke(); g.strokeStyle = "#6a4a2a"; g.lineWidth = Math.max(2, L * 0.045); g.beginPath(); g.moveTo(-L * 0.35, 0); g.lineTo(L * 0.2, 0); g.stroke(); g.restore(); }
function cajado(g, m, s) { if (!m) return; g.save(); g.lineCap = "round"; g.strokeStyle = TINTA; g.lineWidth = s * 0.075; g.beginPath(); g.moveTo(m.x, m.y + s * 0.85); g.lineTo(m.x + s * 0.03, m.y - s * 0.75); g.stroke(); g.strokeStyle = "#8a6038"; g.lineWidth = s * 0.045; g.stroke(); g.restore(); }

// ---------------- VILA (Canudos inteira, crescendo, em fogo, em ruínas) ----------------
export function vila(g, cam, t, ctx, o) {
  const modo = o.modo || "dia", C = cenario("vila", modo, o.estado || ""), luz = LUZ[modo];
  const ini = o.perto ? { x: -1.2, y: 1.9, z: -1.5, fov: 42, fy: 1.1, fz: 8, yf: 0.55 } : { x: -1, y: 7, z: -24, fov: 44, fy: 0, fz: 32, yf: 0.66 };
  const alvo = o.perto ? { x: 0, y: 1.8, z: 0.5 } : { x: 2, y: 5.5, z: -18 };
  camera(cam, ini, [{ t: 0, d: 0.6, ...alvo }, ...(o.subir ? [{ t: o.subir === true ? ctx.T * 0.4 : em(ctx, o.subir, ctx.T * 0.4), d: 0.8, y: 11, z: -30, fov: 48, fz: 40, yf: 0.72 }] : [])], t, tremida(t, o.tremor || []));
  const coisas = [];
  // crescer: casas aparecem uma a uma (pop)
  let filtro = null;
  if (o.crescer) { const n = Math.floor(lerp(o.crescer[0], o.crescer[1], smooth(t / (ctx.T * 0.9)))); filtro = (p) => p.ordem < n; }
  // gente andando entre as casas
  const nG = o.gente ?? 8;
  for (let i = 0; i < nG; i++) {
    const v = 0.7 + hash(i) * 0.5, dir = hash(i * 3) < 0.5 ? -1 : 1, perto = o.perto || o.festa, x = (perto ? -2.2 + hash(i * 5) * 4.4 : -4 + hash(i * 5) * 10) + dir * v * t, z = perto ? 5.5 + hash(i * 7) * 4 : 2 + hash(i * 7) * 8;
    const Fi = i % 3 === 0 ? F.SERTANEJA(i) : i % 5 === 1 ? F.CRIANCA(i) : F.SERTANEJO(i), P = pose(t, i);
    if (o.festa) { P.bE = [-2.6 - 0.2 * Math.sin(t * 6 + i), -0.2]; P.bD = [2.6 + 0.2 * Math.sin(t * 6 + i), 0.2]; P.boca = "aberta"; P.quadrilY = -Math.abs(Math.sin(t * 6 + i)) * 20; if (!Fi.saia) P.chapeuY = -Math.abs(Math.sin(t * 6 + i)) * 40; }
    else if (!o.parados) { passo(P, t + hash(i), v, dir); P.dir = dir * 0.8; }
    if (o.luto) { P.olhos = "meio"; P.sobr = -0.4; P.boca = "triste"; P.cab = 0.2; }
    coisas.push(ator(g, cam, luz, { F: Fi, x: o.festa || o.parados ? x - dir * v * t : x, z, P, cache: o.parados || o.festa ? null : `vila${i}|${Math.floor(((t + hash(i)) * 1.55 % 1) * 12)}` }));
  }
  // soldados com bandeira entrando nas ruínas
  if (o.soldados) for (let i = 0; i < o.soldados; i++) { const x = -4 + (i % 6) * 1.3 + t * 0.9, z = 4 + Math.floor(i / 6) * 1.6; const P = pose(t, i + 40); passo(P, t + i * 0.13, 0.9, 1); P.dir = 0.7; coisas.push(ator(g, cam, luz, { F: F.SOLDADO(i), x, z, P, cache: `sold|${Math.floor(((t + i * 0.13) * 1.55 % 1) * 12)}` })); }
  mundo(g, cam, C, coisas, 30 - cam.z, filtro);
  // fumaça e fogo
  if (o.estado === "fogo" || o.estado === "ruina") for (let i = 0; i < 10; i++) {
    const x = -24 + i * 5.5, z = 24 + hash(i) * 40, pr = cam.proj(x, 2, z); if (!pr) continue;
    if (o.estado === "fogo") S.chama(g, pr.x, pr.y + pr.s * 1.5, pr.s * 2.4, t, i);
    const u = ((t * 0.12 + hash(i * 3)) % 1); S.fumaca(g, pr.x + u * pr.s * 3, pr.y - u * pr.s * 9, pr.s * (2 + u * 4), o.estado === "fogo" ? [50, 40, 40] : [90, 86, 84], 0.55 * (1 - u), i);
  }
  if (o.explosoes) for (let i = 0; i < o.explosoes; i++) explosao(g, cam, -15 + hash(i) * 30, 22 + hash(i * 3) * 25, t - (0.3 + i * ctx.T / o.explosoes), i * 31);
  acabamento(g, modo, t);
}

// ---------------- RETRATO (um personagem de perto, com fundo e figurantes) ----------------
export function retrato(g, cam, t, ctx, o) {
  const modo = o.modo || "dia", C = cenario(o.set || "sertao", modo, o.extra || ""), luz = LUZ[o.set === "cidade" ? "cidade" : modo];
  const lado = o.lado ?? 1;
  camera(cam, { x: lado * 0.5, y: 1.5, z: 0.8, fov: 36, fy: 1.1, fz: 5, yf: 0.47 }, [{ t: 0, d: 0.55, x: 0, y: 1.45, z: 2.0 }, ...(o.golpe ? [{ t: em(ctx, o.golpe, ctx.T * 0.5) - 0.04, d: 0.45, x: 0, y: 1.4, z: 2.9, fov: 30, fy: 1.28, yf: 0.4 }] : [])], t, tremida(t, o.tremor || []));
  const P = pose(t, 3, { dir: -lado * 0.35, olhos: o.olhos || "ponto", sobr: o.sobr ?? 0.25, boca: o.boca || "reta" });
  if (o.fala) falar(P, t);
  if (o.gesto) { const tg = o.gestoEm ? em(ctx, o.gestoEm, 0.3) : 0.3; const k = depois(t, tg, 0.3); if (o.gesto === "aponta") { P.bD = [lerp(0.24, 1.6, k), lerp(-0.14, -0.1, k)]; } else if (o.gesto === "bracos") { P.bE = [lerp(-0.24, -2.6, k), 0.2]; P.bD = [lerp(0.24, 2.6, k), -0.2]; } else if (o.gesto === "punho") { P.bD = [lerp(0.24, 2.3, k), lerp(-0.14, -2.2, k)]; } else { P.gestoD = o.gesto; P.gD = k; } }
  if (o.emoEm) { const k = depois(t, em(ctx, o.emoEm, ctx.T * 0.5), 0.2); if (k > 0.5) Object.assign(P, o.emo); }
  if (o.suor) P.suor = 0.6 + 0.4 * Math.sin(t * 3);
  if (o.riso) { P.boca = "riso"; P.olhos = "feliz"; P.quadrilY = -Math.abs(Math.sin(t * 9)) * 6; }
  const coisas = [];
  // figurantes atrás (desfocados)
  for (let i = 0; i < (o.figurantes || 0); i++) {
    const Fi = o.figFn ? o.figFn(i) : i % 2 ? F.SERTANEJA(i) : F.SERTANEJO(i), Pi = pose(t, i + 9, { dir: (hash(i) - 0.5) * 0.6 });
    let x = -1.7 + i * 0.85 + hash(i) * 0.4, z = 9 + hash(i * 3) * 3;
    if (o.figAndam) { passo(Pi, t + i * 0.3, 1.1, o.figAndam); Pi.dir = o.figAndam * 0.8; x += o.figAndam * 1.1 * t; }
    if (o.figPassos === "soldados") { passo(Pi, t + i * 0.13, 1.1, 1); Pi.dir = 0.8; x += t * 1.1 - 3; }
    coisas.push(ator(g, cam, luz, { F: Fi, x, z, P: Pi }));
  }
  let rr = null;
  coisas.push({ z: 5.0, f: () => { rr = desenharAtor(g, cam, { F: o.F, x: 0, z: 5.0, P }, luz); if (o.cajado) cajado(g, maoTela(rr, "maoD"), rr.pr.s); if (o.rifle) rifle(g, maoTela(rr, "maoD"), -0.9, rr.pr.s * 1.1); } });
  if (o.bandeira) coisas.push({ z: 8, f: () => { const pr = cam.proj(-1.3, 0, 8); if (!pr) return; g.strokeStyle = TINTA; g.lineWidth = pr.s * 0.06; g.beginPath(); g.moveTo(pr.x, pr.y); g.lineTo(pr.x, pr.y - pr.s * 4.5); g.stroke(); S.bandeira(g, pr.x, pr.y - pr.s * 4.4, pr.s * 1.6, t * 4); } });
  mundo(g, cam, C, coisas, 5.0 - cam.z);
  acabamento(g, modo, t);
}

// ---------------- MARCHA (coluna de soldados, canhões; avançando ou fugindo) ----------------
export function marcha(g, cam, t, ctx, o) {
  const modo = o.modo || "dia", C = cenario(o.set || "sertao", modo), luz = LUZ[modo];
  const n = o.n || 12, dir = o.recuo ? -1 : 1, v = o.recuo ? 3.6 : 1.25, filas = o.filas || 2;
  const aberto = n > 20, cols = Math.ceil(n / filas), xc = dir * v * t, meio = xc + dir * (2 - (cols - 1) * 1.4 / 2);
  camera(cam, aberto ? { x: meio - dir * 3, y: 5, z: -16, fov: 46, fy: 0, fz: 14, yf: 0.62 } : { x: meio - dir * 2, y: 1.8, z: -6, fov: 42, fy: 1.0, fz: 8, yf: 0.55 },
    [{ t: 0, d: 0.6, ...(aberto ? { x: meio, y: 4.2, z: -12 } : { x: meio, y: 1.7, z: -4 }) }, ...(o.golpe ? [{ t: em(ctx, o.golpe, ctx.T * 0.5) - 0.04, d: 0.5, x: meio + dir, y: aberto ? 8 : 2.6, z: aberto ? -22 : -8, fov: 48, fy: 0, fz: 14, yf: 0.62 }] : [])], t, tremida(t, o.tremor || []));
  const coisas = [];
  const total = o.multiplicar ? Math.floor(lerp(n * 0.25, n, smooth(t / (ctx.T * 0.8)))) : n;
  for (let i = 0; i < total; i++) {
    const fila = i % filas, col = Math.floor(i / filas);
    const x0 = dir * (2 - col * 1.4) + hash(i) * 0.3, z = 7 + fila * 1.5;
    const P = pose(t, i + 20); const tt = t + hash(i) * (o.recuo ? 0.6 : 0.05);
    passo(P, tt, v, dir, !!o.recuo); P.dir = dir * 0.8;
    if (o.recuo) { P.olhos = "choque"; P.boca = "aberta"; P.sobr = -0.5; if (i % 3 === 0) P.semChapeu = true; }
    const Fi = o.oficial && i === 0 ? o.oficial : F.SOLDADO(i);
    const a = { F: Fi, x: x0 + dir * v * t, z, P, cache: o.oficial && i === 0 ? null : `m${o.recuo ? "r" : "a"}${i % 3}|${Math.floor((tt * (o.recuo ? 2.3 : 1.55) % 1) * 12)}|${P.semChapeu ? 1 : 0}` };
    coisas.push({ z, f: () => { const r = desenharAtor(g, cam, a, luz); if (r && !o.recuo && r.pr.s > 40 && !(o.oficial && i === 0)) rifle(g, { x: r.pr.x + 0.12 * r.pr.s * dir, y: r.pr.y - 1.55 * r.pr.s }, dir > 0 ? -1.2 : -1.9, r.pr.s * 0.9); } });
  }
  // fileiras de trás (multidão longe, para "milhares")
  if (o.milhares) for (let k = 0; k < 60; k++) {
    const fila = 2 + (k % 6), col = Math.floor(k / 6), z = 11 + fila * 2.2, x0 = dir * (6 - col * 2.2);
    const P = pose(t, k + 80), tt = t + hash(k) * 0.1; passo(P, tt, v, dir); P.dir = dir * 0.8;
    coisas.push(ator(g, cam, luz, { F: F.SOLDADO(k), x: x0 + dir * v * t, z, P, cache: `mk${k % 3}|${Math.floor((tt * 1.55 % 1) * 12)}`, sombra: false }));
  }
  if (o.canhoes) for (let k = 0; k < o.canhoes; k++) { const x = dir * (-k * 4 - 2) + dir * v * t, z = 9.8 + (k % 2) * 2.5; coisas.push({ z, f: () => { const pr = cam.proj(x, 0, z); if (pr) S.desenharCanhao(g, pr.x, pr.y, pr.s, 0, dir); } }); }
  if (o.bandeira) coisas.push({ z: 7.2, f: () => { const x = dir * 2.8 + dir * v * t, pr = cam.proj(x, 0, 7.2); if (!pr) return; g.strokeStyle = TINTA; g.lineWidth = pr.s * 0.05; g.beginPath(); g.moveTo(pr.x, pr.y - pr.s * 1.2); g.lineTo(pr.x, pr.y - pr.s * 3.6); g.stroke(); S.bandeira(g, pr.x, pr.y - pr.s * 3.55, pr.s * 1.1, t * 5); } });
  if (o.carroca) for (let k = 0; k < 3; k++) coisas.push({ z: 11 + k, f: () => carroca(g, cam, dir * (-6 - k * 5) + dir * v * t, 11 + k, t) });
  if (o.armasChao) for (let k = 0; k < 9; k++) coisas.push({ z: 6 + hash(k) * 4, f: () => { const pr = cam.proj(cam.x - 2.4 + k * 0.6 + hash(k * 3) * 0.3, 0, 6 + hash(k) * 4); if (pr) rifle(g, { x: pr.x, y: pr.y - pr.s * 0.05 }, (hash(k * 5) - 0.5) * 0.6, pr.s * 1.1); } });
  mundo(g, cam, C, coisas, 8 - cam.z);
  // poeira levantada pela tropa
  for (let i = 0; i < 6; i++) { const pr = cam.proj(dir * (2 - i * 3) + dir * v * t, 0.3, 9); if (!pr) continue; const u = ((t * 0.5 + i * 0.17) % 1); S.fumaca(g, pr.x, pr.y, pr.s * (0.8 + u), [190, 160, 120], 0.25 * (1 - u), i); }
  acabamento(g, modo, t);
}
function carroca(g, cam, x, z, t, carga = "lona") {
  const pr = cam.proj(x, 0, z); if (!pr) return; const s = pr.s;
  g.save(); g.lineWidth = Math.max(2, s * 0.05); g.strokeStyle = TINTA;
  g.fillStyle = "#8a6038"; g.fillRect(pr.x - s * 1.4, pr.y - s * 1.35, s * 2.8, s * 0.7); g.strokeRect(pr.x - s * 1.4, pr.y - s * 1.35, s * 2.8, s * 0.7);
  if (carga === "lona") { g.fillStyle = "#e8dcc0"; g.beginPath(); g.moveTo(pr.x - s * 1.3, pr.y - s * 1.35); g.quadraticCurveTo(pr.x, pr.y - s * 2.5, pr.x + s * 1.3, pr.y - s * 1.35); g.closePath(); g.fill(); g.stroke(); }
  else if (carga === "madeira") for (let i = 0; i < 9; i++) { const lx = pr.x - s * 1.35 + (i % 3) * s * 0.05, ly = pr.y - s * 1.55 - Math.floor(i / 3) * s * 0.17 + (i % 3) * s * 0.17 * 0; g.fillStyle = i % 2 ? "#a8784a" : "#c08a56"; g.fillRect(lx, ly - (i % 3) * s * 0.0, s * 2.75, s * 0.16); g.strokeRect(lx, ly, s * 2.75, s * 0.16); g.fillStyle = "#e0b880"; g.beginPath(); g.arc(lx + s * 2.75, ly + s * 0.08, s * 0.08, 0, 7); g.fill(); g.stroke(); }
  for (const dx of [-0.9, 0.9]) { g.fillStyle = "#5a3c22"; g.beginPath(); g.arc(pr.x + dx * s, pr.y - s * 0.45, s * 0.45, 0, 7); g.fill(); g.stroke(); g.save(); g.translate(pr.x + dx * s, pr.y - s * 0.45); g.rotate(t * 2); g.beginPath(); g.moveTo(-s * 0.4, 0); g.lineTo(s * 0.4, 0); g.moveTo(0, -s * 0.4); g.lineTo(0, s * 0.4); g.stroke(); g.restore(); }
  g.restore();
}

// ---------------- PROCISSÃO / CAMINHADA do Conselheiro com seguidores ----------------
export function procissao(g, cam, t, ctx, o) {
  const modo = o.modo || "tarde", C = cenario(o.set || "sertao", modo), luz = LUZ[modo], n = o.n ?? 12, v = 1.0;
  const aberto = n > 10;
  camera(cam, aberto ? { x: -2.5, y: 3.6, z: -10, fov: 44, fy: 0.6, fz: 8, yf: 0.6 } : { x: 1.4, y: 1.8, z: 0.5, fov: 38, fy: 1.2, fz: 6, yf: 0.5 }, [{ t: 0, d: 0.6, ...(aberto ? { x: -1.5, y: 3.2, z: -8 } : { x: 1.0, y: 1.75, z: 1.5 }) }], t);
  cam.x += v * t;
  const coisas = [];
  let rC = null;
  const xc = 1 + v * t, Pc = pose(t, 1); passo(Pc, t, v, 1); Pc.dir = 0.8; Pc.sobr = 0.1;
  coisas.push({ z: 6, f: () => { rC = desenharAtor(g, cam, { F: F.CONSELHEIRO, x: xc, z: 6, P: Pc }, luz); cajado(g, maoTela(rC, "maoD"), rC.pr.s); } });
  for (let i = 0; i < n; i++) {
    const col = Math.floor(i / 3), z = 6 + (i % 3) * 1.3 + hash(i) * 0.4, x = xc - 2 - col * 1.4 - hash(i * 3) * 0.6;
    const Fi = i % 4 === 1 ? F.SERTANEJA(i) : i % 6 === 3 ? F.CRIANCA(i) : i % 7 === 5 ? F.IDOSO : F.SERTANEJO(i), P = pose(t, i + 2), tt = t + hash(i) * 0.7;
    passo(P, tt, v, 1); P.dir = 0.8;
    coisas.push(ator(g, cam, luz, { F: Fi, x, z, P, cache: `pr${i % 8}|${Math.floor((tt * 1.55 % 1) * 12)}` }));
  }
  if (o.fazenda) { const C2 = cenario("fazenda", modo); mundo(g, cam, C2, coisas, 6 - cam.z); } else mundo(g, cam, C, coisas, 6 - cam.z);
  acabamento(g, modo, t);
}

// ---------------- PREGAÇÃO (Conselheiro fala, o povo escuta) ----------------
export function pregacao(g, cam, t, ctx, o) {
  const modo = o.modo || "tarde", C = cenario(o.set || "sertao", modo), luz = LUZ[modo];
  camera(cam, { x: -0.4, y: 2.2, z: -4, fov: 42, fy: 1.5, fz: 7.5, yf: 0.45 }, [{ t: 0, d: 0.6, x: 0.2, y: 2.0, z: -2.6 }, ...(o.golpe ? [{ t: em(ctx, o.golpe, ctx.T * 0.5) - 0.04, d: 0.5, x: 0.7, y: 1.9, z: 4.0, fov: 32, fy: 1.65, yf: 0.4 }] : [])], t);
  const Pc = pose(t, 1, { dir: -0.25, sobr: 0.1 });
  if (o.fala !== false) falar(Pc, t, 0.8);
  const k = 0.5 + 0.5 * Math.sin(t * 1.3);
  if (o.reza) { Pc.olhos = "fechado"; Pc.bE = [-0.6, 1.9]; Pc.bD = [0.6, -1.9]; Pc.fala = 0; }
  else { Pc.bE = [lerp(-1.2, -2.5, k), 0.3]; Pc.bD = [0.4, -0.3]; }
  const coisas = [];
  let rC = null;
  coisas.push({ z: 7.5, f: () => { rC = desenharAtor(g, cam, { F: F.CONSELHEIRO, x: 0.7, y: 0.35, z: 7.5, P: Pc }, luz); cajado(g, maoTela(rC, "maoD"), rC.pr.s); } });
  coisas.push({ z: 7.7, f: () => { const pr = cam.proj(0.7, 0, 7.7); if (!pr) return; g.fillStyle = "#8a7a6a"; g.beginPath(); g.ellipse(pr.x, pr.y - pr.s * 0.18, pr.s * 1.0, pr.s * 0.25, 0, 0, 7); g.fill(); g.lineWidth = pr.s * 0.03; g.strokeStyle = TINTA; g.stroke(); } });
  const n = o.n ?? 12;
  for (let i = 0; i < n; i++) {
    const z = 3.6 + Math.floor(i / 5) * 1.0 + hash(i) * 0.3, x = (i % 5 < 3 ? -2.3 + (i % 5) * 0.75 : 1.5 + (i % 5 - 3) * 0.75) + hash(i * 3) * 0.3 + (Math.floor(i / 5) % 2) * 0.35;
    const Fi = i % 3 === 1 ? F.SERTANEJA(i) : i % 7 === 4 ? F.CRIANCA(i) : i % 8 === 6 ? F.IDOSO : F.SERTANEJO(i);
    const P = pose(t, i + 5, { dir: 0.55, olhos: "ponto", sobr: -0.15 });
    if (o.chegada) { const vira = depois(t, 0.5 + hash(i) * 1.5, 0.3); P.dir = lerp(-0.6, 0.6, vira); }
    if (o.esperanca && i % 2) { P.boca = "sorriso"; }
    coisas.push(ator(g, cam, luz, { F: Fi, x, z, P }));
  }
  mundo(g, cam, C, coisas, 7 - cam.z);
  if (o.raios) { g.save(); g.globalCompositeOperation = "screen"; for (let i = 0; i < 6; i++) { const a = -0.9 + i * 0.15 + Math.sin(t * 0.3) * 0.03; g.fillStyle = `rgba(255,220,160,${0.07 + 0.03 * Math.sin(t + i)})`; g.beginPath(); g.moveTo(W * 0.85, 0); g.lineTo(W * 0.85 + Math.cos(a + 2.2) * 2500, Math.sin(a + 2.2) * -2500); g.lineTo(W * 0.85 + Math.cos(a + 2.26) * 2500, Math.sin(a + 2.26) * -2500); g.fill(); } g.restore(); }
  acabamento(g, modo, t);
}

// ---------------- GOVERNO (políticos numa sala / em frente ao palácio) ----------------
export function governo(g, cam, t, ctx, o) {
  const fora = !o.sala, C = cenario(fora ? "cidade" : "cidade", "cidade"), luz = fora ? LUZ.cidade : "#ffe8cc";
  camera(cam, { x: -0.6, y: 1.7, z: -1.2, fov: 44, fy: 1.1, fz: 6.2, yf: 0.5 }, [{ t: 0, d: 0.55, x: 0, y: 1.6, z: 0.3 }, ...(o.golpe ? [{ t: em(ctx, o.golpe, ctx.T * 0.5) - 0.04, d: 0.45, x: 0, y: 1.5, z: 2.6, fov: 32, fy: 1.25, yf: 0.42 }] : [])], t, tremida(t, o.soco ? [[em(ctx, o.soco, ctx.T * 0.5), 14]] : []));
  const coisas = [];
  const n = o.n ?? 3, Fs = o.Fs || [F.POLITICO(0), F.POLITICO(1), F.POLITICO(2)];
  let rr = [];
  for (let i = 0; i < n; i++) {
    const x = -1.25 + i * 1.25, z = 6.2 + (i % 2) * 0.5, P = pose(t, i + 30, { dir: i === 0 ? 0.4 : -0.3, sobr: o.emo === "bravo" ? 0.6 : o.emo === "pensando" ? -0.25 : 0.3, boca: o.emo === "bravo" ? "dentes" : "reta" });
    if (o.emo === "pensando") { P.gestoD = "queixo"; P.gD = depois(t, 0.3 + i * 0.2); P.olhos = "meio"; }
    if (o.emo === "nod") { P.cab = 0.12 * Math.sin(t * 7) * (t > 0.6 ? 1 : 0); P.sobr = 0.4; }
    if (o.soco && i === 1) { const ts = em(ctx, o.soco, ctx.T * 0.5); const k = depois(t, ts - 0.25, 0.25); P.bD = [lerp(0.24, 2.4, k) - (t > ts ? 1.4 * depois(t, ts, 0.08) : 0), lerp(-0.14, -1.6, k)]; P.boca = "grito"; }
    if (o.aponta && i === 0) { P.bD = [1.6, -0.1]; falar(P, t); }
    if (o.fala && i === 1) falar(P, t);
    coisas.push({ z, f: () => { rr[i] = desenharAtor(g, cam, { F: Fs[i % Fs.length], x, z, P }, luz); } });
  }
  // mesa com papéis/jornal
  if (o.mesa !== false) coisas.push({ z: 5.4, f: () => { const a = cam.proj(-2.6, 0.75, 5.4), b = cam.proj(2.6, 0.75, 5.4), c = cam.proj(2.6, 0, 5.4); if (!a || !b) return; g.fillStyle = "#6a4428"; g.fillRect(a.x, a.y, b.x - a.x, c.y - b.y); g.fillStyle = "#8a5a36"; g.fillRect(a.x, a.y, b.x - a.x, a.s * 0.12); g.lineWidth = a.s * 0.025; g.strokeStyle = TINTA; g.strokeRect(a.x, a.y, b.x - a.x, c.y - b.y);
    g.save(); g.translate(lerp(a.x, b.x, 0.62), a.y - a.s * 0.02); g.rotate(-0.08); g.fillStyle = "#f2ead6"; g.fillRect(-a.s * 0.35, -a.s * 0.05, a.s * 0.7, a.s * 0.1); g.restore(); } });
  if (o.bandeira !== false) coisas.push({ z: 9, f: () => { const pr = cam.proj(1.9, 0, 9.5); if (!pr) return; g.strokeStyle = TINTA; g.lineWidth = pr.s * 0.06; g.beginPath(); g.moveTo(pr.x, pr.y); g.lineTo(pr.x, pr.y - pr.s * 4.6); g.stroke(); S.bandeira(g, pr.x, pr.y - pr.s * 4.5, pr.s * 1.7, t * 4); } });
  if (o.coroaPensamento) coisas.push({ z: 4, f: () => { const k = depois(t, em(ctx, o.coroaPensamento, ctx.T * 0.5), 0.4), pr = cam.proj(-0.2, 3.2, 6.2); if (!pr || k <= 0) return; g.save(); g.globalAlpha = k; g.fillStyle = "#fff"; g.strokeStyle = TINTA; g.lineWidth = 6; for (const [dx, dy, r] of [[-0.6, 0.9, 0.08], [-0.4, 0.6, 0.13]]) { g.beginPath(); g.arc(pr.x + dx * pr.s, pr.y + dy * pr.s, r * pr.s, 0, 7); g.fill(); g.stroke(); } g.beginPath(); g.ellipse(pr.x, pr.y, pr.s * 0.75, pr.s * 0.5, 0, 0, 7); g.fill(); g.stroke(); coroa(g, pr.x, pr.y + pr.s * 0.15, pr.s * 0.55); g.restore(); } });
  mundo(g, cam, C, coisas, 6.2 - cam.z);
  acabamento(g, "dia", t);
}
export function coroa(g, x, y, s) { g.save(); g.fillStyle = "#e8c23a"; g.strokeStyle = TINTA; g.lineWidth = Math.max(2, s * 0.05); g.beginPath(); g.moveTo(x - s * 0.5, y); g.lineTo(x - s * 0.55, y - s * 0.5); g.lineTo(x - s * 0.25, y - s * 0.25); g.lineTo(x, y - s * 0.6); g.lineTo(x + s * 0.25, y - s * 0.25); g.lineTo(x + s * 0.55, y - s * 0.5); g.lineTo(x + s * 0.5, y); g.closePath(); g.fill(); g.stroke(); g.fillStyle = "#c8302a"; for (const dx of [-0.25, 0, 0.25]) { g.beginPath(); g.arc(x + dx * s, y - s * 0.12, s * 0.06, 0, 7); g.fill(); } g.restore(); }

// ---------------- FAMÍLIA (pobreza, seca, migração, encurralados, fome, luto) ----------------
export function familia(g, cam, t, ctx, o) {
  const modo = o.modo || "dia", C = cenario(o.vila ? "vila" : "sertao", modo, o.vila ? o.estado || "" : o.seca ? "rachado" : ""), luz = LUZ[modo];
  const anda = o.acao === "migracao";
  const cx0 = o.conselheiro ? 0.5 : 0.1;
  camera(cam, { x: cx0 - 0.9, y: 1.8, z: -3, fov: 42, fy: 1.0, fz: 6, yf: 0.52 }, [{ t: 0, d: 0.6, x: cx0, y: 1.7, z: -1.8 }, ...(o.golpe ? [{ t: em(ctx, o.golpe, ctx.T * 0.5) - 0.04, d: 0.45, x: cx0 - 0.3, y: 1.6, z: 2.0, fov: 32, fy: 1.3, yf: 0.47 }] : [])], t, tremida(t, o.tremor || []));
  if (anda) cam.x += 1.0 * t * 0.9;
  const coisas = [];
  const membros = o.membros || [F.SERTANEJO(1), F.SERTANEJA(0), F.CRIANCA(0), F.CRIANCA(1)];
  membros.forEach((Fi, i) => {
    let x = -1.3 + i * 0.95, z = 6 + (i % 2) * 0.4;
    const P = pose(t, i + 50, { dir: 0.25 - i * 0.1, sobr: -0.35, olhos: "ponto", boca: "reta" });
    if (anda) { passo(P, t + i * 0.27, 1.0, 1); P.dir = 0.8; x += t * 1.0; if (i === 0) { P.bD = [0.4, -2.2]; } }
    if (o.acao === "pobreza" && i === 0) { const k = depois(t, em(ctx, o.bolsos || "dinheiro", 1), 0.3); P.bE = [lerp(-0.24, -0.9, k), lerp(0.14, 1.2, k)]; P.bD = [lerp(0.24, 0.9, k), lerp(-0.14, -1.2, k)]; P.sobr = -0.6; P.boca = "triste"; }
    if (o.acao === "seca") { P.suor = 0.7; P.olhos = "meio"; P.boca = "triste"; if (i === 0) { P.gestoD = "cabeca"; P.gD = 0.6; } }
    if (o.acao === "resistir") { P.sobr = 0.55; P.dir = 0.6; P.olhos = "ponto"; P.boca = "reta"; if (i === 0) P.bD = [0.5, -0.4]; }
    if (o.acao === "medo" || o.acao === "encurralados") { P.olhos = "choque"; P.sobr = -0.6; P.boca = i % 2 ? "aberta" : "triste"; x = -1.4 + i * 0.75; P.quadril = Math.sin(t * 30 + i) * 2; if (i === 1) { P.gestoE = "boca"; P.gE = 0.9; } }
    if (o.acao === "fome") { P.olhos = "meio"; P.boca = "triste"; P.sobr = -0.5; P.cab = 0.15; }
    if (o.acao === "luto") { P.olhos = "fechado"; P.boca = "triste"; P.sobr = -0.5; P.cab = 0.22; P.bE = [-0.5, 1.6]; P.bD = [0.5, -1.6]; }
    if (o.acao === "conversa") { P.dir = i === 0 ? 0.6 : -0.3; if (i === 0) falar(P, t); }
    coisas.push(ator(g, cam, luz, { F: Fi, x, z, P }));
  });
  if (o.conselheiro) { const P = pose(t, 77, { dir: -0.5 }); falar(P, t, 0.7); P.bD = [0.8, -0.4]; coisas.push({ z: 6.3, f: () => { const r = desenharAtor(g, cam, { F: F.CONSELHEIRO, x: 2.1, z: 6.3, P }, luz); cajado(g, maoTela(r, "maoD"), r.pr.s); } }); }
  // objetos: caveira de boi, panelas vazias, trouxas
  if (o.acao === "seca") coisas.push({ z: 5, f: () => { const pr = cam.proj(1.0, 0, 4.6); if (!pr) return; caveira(g, pr.x, pr.y, pr.s * 0.6); } });
  if (o.acao === "fome") coisas.push({ z: 5.2, f: () => { for (const dx of [-0.4, 0.5]) { const pr = cam.proj(dx, 0, 5.2); if (!pr) continue; g.fillStyle = "#3a3030"; g.beginPath(); g.ellipse(pr.x, pr.y - pr.s * 0.18, pr.s * 0.3, pr.s * 0.18, 0, 0, 7); g.fill(); g.lineWidth = pr.s * 0.03; g.strokeStyle = TINTA; g.stroke(); g.fillStyle = "#1a1416"; g.beginPath(); g.ellipse(pr.x, pr.y - pr.s * 0.3, pr.s * 0.26, pr.s * 0.06, 0, 0, 7); g.fill(); } } });
  if (o.soldados) for (let i = 0; i < o.soldados; i++) { const s = i % 2 ? 1 : -1, x = s * (2.2 + Math.floor(i / 2) * 0.9) - s * smooth(t / ctx.T) * 0.7, z = 7.5 + (i % 3) * 0.8; const P = pose(t, i + 60, { dir: -s * 0.7, sobr: 0.5 }); coisas.push({ z, f: () => { const r = desenharAtor(g, cam, { F: F.SOLDADO(i), x, z, P }, luz); if (r) rifle(g, maoTela(r, "maoD"), s > 0 ? -2.8 : -0.3, r.pr.s * 1.0); } }); }
  if (o.velas) for (let i = 0; i < 5; i++) coisas.push({ z: 5.4, f: () => { const pr = cam.proj(-1.6 + i * 0.8, 0, 5.4); if (!pr) return; g.fillStyle = "#f2ead6"; g.fillRect(pr.x - pr.s * 0.03, pr.y - pr.s * 0.25, pr.s * 0.06, pr.s * 0.25); const f = 1 + 0.15 * Math.sin(t * 13 + i); const gl = g.createRadialGradient(pr.x, pr.y - pr.s * 0.3, 0, pr.x, pr.y - pr.s * 0.3, pr.s * 0.5 * f); gl.addColorStop(0, "rgba(255,230,150,0.9)"); gl.addColorStop(1, "rgba(255,180,80,0)"); g.fillStyle = gl; g.beginPath(); g.arc(pr.x, pr.y - pr.s * 0.3, pr.s * 0.5 * f, 0, 7); g.fill(); } });
  mundo(g, cam, C, coisas, 6 - cam.z);
  if (o.explosoes) for (let i = 0; i < o.explosoes; i++) explosao(g, cam, -8 + hash(i) * 16, 18 + hash(i * 3) * 10, t - (0.4 + i * ctx.T / o.explosoes), i * 7);
  acabamento(g, modo, t);
}
function caveira(g, x, y, s) { g.save(); g.fillStyle = "#efe6d2"; g.strokeStyle = TINTA; g.lineWidth = Math.max(2, s * 0.05); g.beginPath(); g.ellipse(x, y - s * 0.3, s * 0.3, s * 0.35, 0, 0, 7); g.fill(); g.stroke(); for (const k of [-1, 1]) { g.beginPath(); g.moveTo(x + k * s * 0.25, y - s * 0.5); g.quadraticCurveTo(x + k * s * 0.8, y - s * 0.7, x + k * s * 0.7, y - s * 1.05); g.lineWidth = s * 0.1; g.stroke(); g.strokeStyle = "#efe6d2"; g.lineWidth = s * 0.06; g.stroke(); g.strokeStyle = TINTA; } g.fillStyle = TINTA; for (const k of [-1, 1]) { g.beginPath(); g.arc(x + k * s * 0.12, y - s * 0.38, s * 0.07, 0, 7); g.fill(); } g.restore(); }

// ---------------- CONSTRUÇÃO (casas de taipa, roça) ----------------
export function construcao(g, cam, t, ctx, o) {
  const modo = o.modo || "dia", C = cenario("vila", modo), luz = LUZ[modo];
  camera(cam, { x: -0.9, y: 2.0, z: -4, fov: 44, fy: 1.0, fz: 7.5, yf: 0.55 }, [{ t: 0, d: 0.6, x: 0, y: 1.9, z: -3 }, ...(o.golpe ? [{ t: em(ctx, o.golpe, ctx.T * 0.5) - 0.04, d: 0.5, x: 1.4, y: 1.8, z: 0.5, fov: 38, fy: 0.8, fz: 6 }] : [])], t);
  const coisas = [];
  // parede de taipa subindo (varas + barro)
  const k = smooth(t / (ctx.T * 0.8));
  coisas.push({ z: 7.6, f: () => { const a = cam.proj(-2.6, 0, 7.6), b = cam.proj(0.6, 0, 7.6); if (!a || !b) return; const hh = a.s * 2.4 * k; g.fillStyle = "#c49a6a"; g.fillRect(a.x, a.y - hh, b.x - a.x, hh); g.strokeStyle = "#6a4a2a"; g.lineWidth = a.s * 0.05; for (let x = a.x; x < b.x; x += a.s * 0.4) { g.beginPath(); g.moveTo(x, a.y); g.lineTo(x, a.y - a.s * 2.6); g.stroke(); } g.lineWidth = a.s * 0.03; g.strokeStyle = TINTA; g.strokeRect(a.x, a.y - hh, b.x - a.x, hh); } });
  const ts = [F.SERTANEJO(0), F.SERTANEJO(1), F.SERTANEJA(2), F.SERTANEJO(3), F.SERTANEJA(1)];
  ts.forEach((Fi, i) => {
    const x = [-2.2, 0.9, -0.9, 1.9, 2.6][i], z = [7.0, 7.2, 6.4, 6.6, 7.4][i], P = pose(t, i + 70, { dir: i % 2 ? -0.5 : 0.5, boca: "reta", sobr: 0.1 });
    const c = Math.sin(t * 4 + i * 1.3);
    if (i < 3) { P.bD = [1.8 + c * 0.5, -0.6 - c * 0.4]; P.bE = [-1.4 - c * 0.3, 0.6]; P.incl = 0.08 * c; }
    else { P.incl = 0.25 + 0.2 * c; P.agacha = 0.3 + 0.2 * c; P.bD = [1.2 + c * 0.6, -0.4]; P.bE = [1.0 + c * 0.6, 0.4]; }
    coisas.push({ z, f: () => { const r = desenharAtor(g, cam, { F: Fi, x, z, P }, luz); if (r && i >= 3) { const m = maoTela(r, "maoD"); if (m) { g.save(); g.strokeStyle = TINTA; g.lineWidth = r.pr.s * 0.06; g.beginPath(); g.moveTo(m.x, m.y); g.lineTo(m.x + r.pr.s * 0.5, m.y + r.pr.s * 0.9); g.stroke(); g.fillStyle = "#8a8a90"; g.fillRect(m.x + r.pr.s * 0.4, m.y + r.pr.s * 0.85, r.pr.s * 0.3, r.pr.s * 0.12); g.restore(); } } } });
  });
  // roça: fileiras de milho/feijão crescendo
  for (let i = 0; i < 18; i++) coisas.push({ z: 5.2 + (i % 3) * 0.5, f: () => { const pr = cam.proj(0.6 + Math.floor(i / 3) * 0.35, 0, 5.2 + (i % 3) * 0.5); if (!pr) return; const hh = pr.s * 0.55 * smooth((t - i * 0.08) / 1.2); g.strokeStyle = "#5e8a2e"; g.lineWidth = pr.s * 0.04; g.beginPath(); g.moveTo(pr.x, pr.y); g.lineTo(pr.x, pr.y - hh); g.stroke(); g.fillStyle = "#7aa83e"; g.beginPath(); g.ellipse(pr.x - pr.s * 0.08, pr.y - hh * 0.7, pr.s * 0.12, pr.s * 0.04, -0.6, 0, 7); g.ellipse(pr.x + pr.s * 0.08, pr.y - hh * 0.5, pr.s * 0.12, pr.s * 0.04, 0.6, 0, 7); g.fill(); } });
  mundo(g, cam, C, coisas, 7 - cam.z);
  acabamento(g, modo, t);
}

// ---------------- EMBOSCADA (caatinga: sertanejos escondidos; soldados avançando com dificuldade) ----------------
export function emboscada(g, cam, t, ctx, o) {
  const modo = o.modo || "dia", C = cenario("sertao", modo), luz = LUZ[modo];
  camera(cam, { x: -1.2, y: 1.6, z: -5, fov: 44, fy: 0.9, fz: 10, yf: 0.55 }, [{ t: 0, d: 0.6, x: 0, y: 1.5, z: -4 }, ...(o.golpe ? [{ t: em(ctx, o.golpe, ctx.T * 0.5) - 0.04, d: 0.45, x: 1.6, y: 1.4, z: 2, fov: 34, fy: 0.9, fz: 11 }] : [])], t, tremida(t, (o.tiros ? [[em(ctx, o.tiros, 0.5), 10]] : [])));
  const coisas = [];
  const ataque = o.tiros ? em(ctx, o.tiros, 0.5) : 1e9;
  // soldados avançando entre os espinhos (da esquerda)
  for (let i = 0; i < (o.soldados ?? 5); i++) {
    const z = 8 + (i % 2) * 1.3, x0 = -2.4 - i * 1.2, P = pose(t, i + 90);
    const tt = Math.min(t, ataque); let x = x0 + tt * 0.8;
    if (t < ataque) { passo(P, t + i * 0.2, 0.8, 1); P.dir = 0.7; P.suor = 0.5; P.sobr = -0.2; }
    else { const k = t - ataque; P.olhos = "choque"; P.boca = "aberta"; P.sobr = -0.6; P.dir = 0.8; if (o.recuam) { passo(P, t, 3.6, -1, true); P.dir = -0.8; x -= k * 3.6; } else P.quadril = Math.sin(t * 40) * 3; }
    coisas.push({ z, f: () => { const r = desenharAtor(g, cam, { F: F.SOLDADO(i), x, z, P }, luz); if (r && t < ataque) rifle(g, maoTela(r, "maoD"), -1.0, r.pr.s); } });
  }
  // sertanejos atrás dos cactos/pedras: espiam e depois aparecem
  const posS = [[1.3, 10.5], [2.6, 12], [0.3, 13.5], [3.0, 9.5], [1.8, 15]];
  posS.slice(0, o.sertanejos ?? 4).forEach(([x, z], i) => {
    const sobe = o.escondidos ? 0.35 + 0.15 * Math.sin(t * 1.5 + i) : depois(t, ataque - 0.1 + i * 0.08, 0.2);
    const P = pose(t, i + 100, { dir: -0.6, sobr: 0.5, olhos: "ponto" });
    coisas.push({ z, f: () => { const pr = cam.proj(x, 0, z); if (!pr) return; g.save(); g.beginPath(); g.rect(0, 0, W, pr.y - pr.s * 0.55); g.clip(); const r = desenharAtor(g, cam, { F: F.SERTANEJO(i), x, y: -1.4 + sobe * 1.4, z, P, sombra: false }, luz); g.restore(); if (r && !o.escondidos && t > ataque) { const m = maoTela(r, "maoD"); rifle(g, m, Math.PI + 0.15, r.pr.s); const tt = ((t - ataque - i * 0.21) % 0.9); if (m) tiro(g, m.x - r.pr.s * 0.7, m.y - r.pr.s * 0.08, r.pr.s * 0.6, tt / 0.25); } } });
    coisas.push({ z: z - 0.3, f: () => { const pr = cam.proj(x, 0, z - 0.3); if (!pr) return; const s = pr.s; g.save(); g.translate(pr.x, pr.y); g.fillStyle = i % 2 ? "#8a7a6a" : "#6f8a62"; g.strokeStyle = TINTA; g.lineWidth = s * 0.04; if (i % 2) { g.beginPath(); g.ellipse(0, -s * 0.3, s * 1.0, s * 0.55, 0, Math.PI, 0); g.fill(); g.stroke(); } else { for (let k = 0; k < 40; k++) { const a = -Math.PI / 2 + (hash(k + i) - 0.5) * 2.6, L = s * (0.5 + hash(k * 3) * 0.6); g.strokeStyle = k % 2 ? "#7a7a52" : "#5e5e40"; g.lineWidth = s * 0.05; g.beginPath(); g.moveTo((hash(k) - 0.5) * s * 1.2, 0); g.lineTo((hash(k) - 0.5) * s * 1.2 + Math.cos(a) * L, Math.sin(a) * L); g.stroke(); } } g.restore(); } });
  });
  // olhos brilhando no mato
  if (o.olhos) for (let i = 0; i < 6; i++) coisas.push({ z: 14, f: () => { const pr = cam.proj(-1.5 + i * 0.9, 0.9 + hash(i) * 0.4, 14 + hash(i * 3) * 4); if (!pr) return; const pis = ((t + hash(i) * 3) % 2.8) < 0.12; if (pis) return; g.fillStyle = "#fff"; for (const dx of [-1, 1]) { g.beginPath(); g.arc(pr.x + dx * pr.s * 0.09, pr.y, pr.s * 0.05, 0, 7); g.fill(); } g.fillStyle = TINTA; for (const dx of [-1, 1]) { g.beginPath(); g.arc(pr.x + dx * pr.s * 0.09 - pr.s * 0.015, pr.y, pr.s * 0.025, 0, 7); g.fill(); } } });
  mundo(g, cam, C, coisas, 9 - cam.z);
  acabamento(g, modo, t);
}

// ---------------- BATALHA (canhões atirando, fumaça, explosões, defensores atrás das pedras) ----------------
export function batalha(g, cam, t, ctx, o) {
  const modo = o.modo || "dia", C = cenario(o.vila ? "vila" : "sertao", modo, o.estado || ""), luz = LUZ[modo];
  const disparos = []; const nC = o.canhoes ?? 2, per = o.periodo || 1.6;
  for (let k = 0; k < nC; k++) for (let j = 0; j < 12; j++) { const tt = 0.4 + k * per / nC + j * per; if (tt < ctx.T + 1) disparos.push([tt, k]); }
  const hits = disparos.map(([tt]) => [tt, 6]); for (let j = 0; j < 8; j++) hits.push([0.9 + j * per * 0.9, 9]);
  camera(cam, { x: -1.4, y: 2.2, z: -7, fov: 46, fy: 0.8, fz: 9, yf: 0.55 }, [{ t: 0, d: 0.6, x: -0.5, y: 2.1, z: -6 }, ...(o.golpe ? [{ t: em(ctx, o.golpe, ctx.T * 0.5) - 0.04, d: 0.5, x: 0.5, y: 5, z: -12, fov: 48, fy: 0, fz: 14, yf: 0.62 }] : [])], t, tremida(t, hits));
  const coisas = [];
  // canhões do Exército à esquerda, atirando para a direita (recuo)
  for (let k = 0; k < nC; k++) {
    const x = -2.6 - k * 1.3, z = 7 + k * 2.2;
    coisas.push({ z, f: () => { const pr = cam.proj(x, 0, z); if (!pr) return; let rec = 0, ult = -9; for (const [tt, kk] of disparos) if (kk === k && t >= tt) ult = tt; const d = t - ult; rec = d < 0.5 ? (d < 0.06 ? d / 0.06 : 1 - (d - 0.06) / 0.44) * 0.35 : 0; S.desenharCanhao(g, pr.x, pr.y, pr.s, rec, 1); if (d < 1.2) tiro(g, pr.x + pr.s * 1.35, pr.y - pr.s * 0.78, pr.s * 1.6, d / 0.4); } });
    const P = pose(t, k + 120, { dir: 0.7, sobr: 0.4 }); P.gestoE = "cabeca"; P.gE = 0;
    coisas.push(ator(g, cam, luz, { F: F.SOLDADO(k), x: x - 1.2, z: z + 0.4, P }));
  }
  // soldados atirando
  for (let i = 0; i < (o.soldados ?? 4); i++) { const x = -1.2 - (i % 2) * 0.8, z = 6 + i * 0.9, P = pose(t, i + 130, { dir: 0.8, sobr: 0.5 }); P.bD = [1.5, -0.2]; P.bE = [1.3, 0.3]; P.agacha = i % 2 ? 0.4 : 0;
    coisas.push({ z, f: () => { const r = desenharAtor(g, cam, { F: F.SOLDADO(i + 2), x, z, P }, luz); const m = maoTela(r, "maoD"); if (m) { rifle(g, m, -0.05, r.pr.s); tiro(g, m.x + r.pr.s * 0.7, m.y - r.pr.s * 0.03, r.pr.s * 0.6, ((t + i * 0.37) % 1.1) / 0.25); } } }); }
  // defensores atrás das pedras, à direita
  for (let i = 0; i < (o.defensores ?? 4); i++) { const x = 1.5 + (i % 2) * 1.0, z = 8.5 + i * 1.1, P = pose(t, i + 140, { dir: -0.7, sobr: 0.55 });
    coisas.push({ z, f: () => { const r = desenharAtor(g, cam, { F: F.SERTANEJO(i), x, y: -0.7 + 0.15 * Math.sin(t * 2 + i), z, P, sombra: false }, luz); const m = maoTela(r, "maoD"); if (m) { rifle(g, m, Math.PI + 0.1, r.pr.s); tiro(g, m.x - r.pr.s * 0.7, m.y - r.pr.s * 0.06, r.pr.s * 0.55, ((t + i * 0.53) % 1.3) / 0.25); } } });
    coisas.push({ z: z - 0.4, f: () => { const pr = cam.proj(x, 0, z - 0.4); if (!pr) return; g.fillStyle = "#8a7a6a"; g.strokeStyle = TINTA; g.lineWidth = pr.s * 0.04; g.beginPath(); g.ellipse(pr.x, pr.y, pr.s * 0.9, pr.s * 0.75, 0, Math.PI, 0); g.fill(); g.stroke(); } }); }
  mundo(g, cam, C, coisas, 8 - cam.z);
  // explosões nas linhas de trás e fumaça cobrindo
  for (let j = 0; j < 8; j++) explosao(g, cam, (hash(j) - 0.3) * 14, 16 + hash(j * 3) * 16, t - (0.9 + j * per * 0.9), j * 13);
  for (let i = 0; i < 6; i++) { const u = ((t * 0.08 + i / 6) % 1); const pr = cam.proj(-10 + i * 4 + u * 6, 2 + u * 3, 20); if (pr) S.fumaca(g, pr.x, pr.y, pr.s * (3 + u * 3), [120, 112, 104], 0.35 * Math.sin(Math.PI * u), i * 3); }
  if (o.vila && o.estado === "fogo") for (let i = 0; i < 6; i++) { const pr = cam.proj(-12 + i * 5, 0, 30 + hash(i) * 20); if (pr) S.chama(g, pr.x, pr.y, pr.s * 3, t, i); }
  acabamento(g, modo, t);
}

// ---------------- QUEDA de Moreira César (atingido, cai; sem sangue) ----------------
export function queda(g, cam, t, ctx, o) {
  const modo = o.modo || "dia", C = cenario("sertao", modo), luz = LUZ[modo];
  const th = em(ctx, o.em || "atingido", 1.0);
  camera(cam, { x: -0.8, y: 1.7, z: -0.5, fov: 38, fy: 1.4, fz: 5, yf: 0.45 }, [{ t: 0, d: 0.55, x: -0.2, y: 1.65, z: 0.8 }, { t: th + 0.15, d: 0.6, x: 0.9, y: 1.1, z: -1.2, fov: 42, fy: 0.3, yf: 0.62 }], t, tremida(t, [[th, 16]]));
  const P = pose(t, 5, { dir: 0.4, sobr: 0.4 });
  let rot = 0, x = 0, y = 0;
  if (t < th) { P.bD = [1.6, -0.6]; falar(P, t); }
  else { const k = t - th; P.olhos = "fechado"; P.boca = "aberta"; P.semChapeu = k > 0.05; rot = Math.min(1.45, 1.45 * (k / 0.7) ** 2); x = 0.3 * Math.min(1, k / 0.7); if (k > 0.7) { const q = k - 0.7; y = Math.max(0, Math.sin(q * 9) * 0.06 * Math.exp(-q * 6)); } P.bE = [-1.6, 0.4]; P.bD = [1.8, -0.3]; }
  const coisas = [{ z: 5, f: () => desenharAtor(g, cam, { F: F.MOREIRA, x, y, z: 5, P, rot }, luz) }];
  // quepe voando em arco
  if (t > th) coisas.push({ z: 4.9, f: () => { const k = t - th, px = 0.3 + k * 1.1, py = Math.max(0, 2.5 + 2.2 * k - 4.9 * k * k); const pr = cam.proj(px, py, 4.9); if (!pr) return; g.save(); g.translate(pr.x, pr.y); g.rotate(k * 5); g.fillStyle = "#22385e"; g.strokeStyle = TINTA; g.lineWidth = 4; g.fillRect(-pr.s * 0.13, -pr.s * 0.08, pr.s * 0.26, pr.s * 0.16); g.strokeRect(-pr.s * 0.13, -pr.s * 0.08, pr.s * 0.26, pr.s * 0.16); g.restore(); } });
  for (let i = 0; i < 4; i++) { const Pi = pose(t, i + 150, { dir: 0.5 }); if (t > th + 0.15) { Pi.olhos = "choque"; Pi.boca = "aberta"; Pi.dir = -0.3; Pi.gestoE = "cabeca"; Pi.gE = depois(t, th + 0.2 + i * 0.05, 0.2); } coisas.push(ator(g, cam, luz, { F: F.SOLDADO(i), x: -2.6 + i * 1.7, z: 8.5 + (i % 2), P: Pi })); }
  mundo(g, cam, C, coisas, 5 - cam.z);
  for (let i = 0; i < 4; i++) { const u = ((t * 0.1 + i / 4) % 1), pr = cam.proj(-6 + i * 4, 2, 16); if (pr) S.fumaca(g, pr.x, pr.y - u * pr.s * 3, pr.s * (2 + u * 2), [130, 122, 114], 0.4 * Math.sin(Math.PI * u), i); }
  acabamento(g, modo, t);
}

// ---------------- SÍMBOLOS (coroa caindo, bandeira subindo, correntes, madeira, jornal, livro, cajado) ----------------
export function simbolos(g, cam, t, ctx, o) {
  const modo = o.modo || (o.qual === "cajado" ? "noite" : "dia"), C = cenario(o.set || (o.qual === "monarquia" ? "cidade" : o.qual === "cajado" ? "vila" : "sertao"), o.qual === "monarquia" ? "cidade" : modo), luz = LUZ[o.qual === "monarquia" ? "cidade" : modo];
  const sc = o.qual === "madeira" ? { x: -0.5, y: 1.6, z: -2.5, fov: 44, fy: 0.9, fz: 6.5, yf: 0.55 } : o.qual === "cajado" ? { x: 0, y: 1.2, z: 1.5, fov: 36, fy: 0.8, fz: 5.5, yf: 0.5 } : { x: 0, y: 1.5, z: 0, fov: 46, fy: 1.2, fz: 6, yf: 0.5 };
  camera(cam, { ...sc, x: sc.x - 0.6, z: sc.z - 0.8 }, [{ t: 0, d: 0.55, ...sc }], t);
  const coisas = [];
  if (o.qual === "monarquia") {
    const tR = em(ctx, "República", ctx.T * 0.4), tE = em(ctx, "escravidão", ctx.T * 0.7);
    // coroa cai do pedestal (gravidade, quica)
    coisas.push({ z: 6, f: () => { const ped = cam.proj(-0.7, 0, 6); if (!ped) return; g.fillStyle = "#e6dcc8"; g.fillRect(ped.x - ped.s * 0.4, ped.y - ped.s * 1.1, ped.s * 0.8, ped.s * 1.1); g.lineWidth = ped.s * 0.03; g.strokeStyle = TINTA; g.strokeRect(ped.x - ped.s * 0.4, ped.y - ped.s * 1.1, ped.s * 0.8, ped.s * 1.1);
      const tq = 0.4; let yy = 1.1, xx = -0.7, rot = 0; if (t > tq) { const k = t - tq; xx = -0.7 + 0.6 * Math.min(k, 0.6); yy = Math.max(0.05, 1.1 - 4.9 * k * k); rot = Math.min(k, 0.45) * 3; if (yy <= 0.05) { const q = k - Math.sqrt(1.05 / 4.9); yy = 0.05 + Math.max(0, Math.sin(q * 10) * 0.15 * Math.exp(-q * 5)); rot = 1.35; } }
      const pr = cam.proj(xx, yy, 6); g.save(); g.translate(pr.x, pr.y); g.rotate(rot); coroa(g, 0, 0, pr.s * 0.5); g.restore(); } });
    // bandeira subindo no mastro
    coisas.push({ z: 6.5, f: () => { const pr = cam.proj(0.35, 0, 6.5); if (!pr) return; g.strokeStyle = TINTA; g.lineWidth = pr.s * 0.05; g.beginPath(); g.moveTo(pr.x, pr.y); g.lineTo(pr.x, pr.y - pr.s * 3.4); g.stroke(); const k = depois(t, tR - 0.1, 0.9); S.bandeira(g, pr.x, pr.y - pr.s * lerp(0.9, 3.35, k), pr.s * 1.1, t * 5); } });
    // corrente se partindo
    coisas.push({ z: 4.5, f: () => { const k = t - tE; const pr = cam.proj(0, 0.4, 4.5); if (!pr) return; for (let i = -4; i <= 4; i++) { const lado = i < 0 ? -1 : 1, sep = k > 0 ? Math.min(1, k * 2) * pr.s * 0.4 : 0, cai = k > 0 ? Math.min(pr.s * 0.4, 4.9 * k * k * pr.s) : 0; g.save(); g.translate(pr.x + i * pr.s * 0.16 + lado * sep, pr.y + cai * Math.abs(i) * 0.2); g.rotate(i % 2 ? Math.PI / 2 : 0); g.strokeStyle = TINTA; g.lineWidth = pr.s * 0.06; g.beginPath(); g.ellipse(0, 0, pr.s * 0.1, pr.s * 0.06, 0, 0, 7); g.stroke(); g.strokeStyle = "#9a9aa2"; g.lineWidth = pr.s * 0.035; g.stroke(); g.restore(); } if (k > 0 && k < 0.3) { g.fillStyle = "rgba(255,240,180,0.9)"; g.beginPath(); for (let j = 0; j < 10; j++) { const a = j / 10 * Math.PI * 2, rr = j % 2 ? pr.s * 0.06 : pr.s * 0.22 * (1 - k / 0.3); g.lineTo(pr.x + Math.cos(a) * rr, pr.y + Math.sin(a) * rr); } g.fill(); } } });
  } else if (o.qual === "madeira") {
    coisas.push({ z: 6.4, f: () => carroca(g, cam, 0.6 + (o.chega ? lerp(6, 0, smooth(t / 1.5)) : 0), 6.4, o.chega ? t : 0, o.vazio ? "vazia" : "madeira") });
    for (let i = 0; i < 3; i++) { const P = pose(t, i + 160, { dir: 0.5, sobr: o.vazio ? -0.5 : 0.1, olhos: "ponto", boca: o.vazio ? "triste" : "sorriso" }); if (o.vazio && i === 0) { P.gestoD = "cabeca"; P.gD = depois(t, 0.8); } if (!o.vazio && i === 0) { P.bD = [1.3, -0.3]; } coisas.push(ator(g, cam, luz, { F: i === 1 ? F.SERTANEJA(i) : F.SERTANEJO(i), x: -2.6 + i * 0.9, z: 6.8 + (i % 2) * 0.3, P })); }
  } else if (o.qual === "cajado") {
    coisas.push({ z: 5.5, f: () => { const pr = cam.proj(0.4, 0, 5.5); if (!pr) return; g.save(); g.translate(pr.x, pr.y); g.rotate(0.22); g.strokeStyle = TINTA; g.lineWidth = pr.s * 0.08; g.lineCap = "round"; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -pr.s * 1.7); g.stroke(); g.strokeStyle = "#8a6038"; g.lineWidth = pr.s * 0.05; g.stroke(); g.restore(); const k = 1 + 0.1 * Math.sin(t * 11); const gl = g.createRadialGradient(pr.x - pr.s * 0.8, pr.y - pr.s * 0.4, 0, pr.x - pr.s * 0.8, pr.y - pr.s * 0.4, pr.s * 0.9 * k); gl.addColorStop(0, "rgba(255,230,150,0.85)"); gl.addColorStop(1, "rgba(255,180,80,0)"); g.fillStyle = gl; g.beginPath(); g.arc(pr.x - pr.s * 0.8, pr.y - pr.s * 0.4, pr.s * 0.9 * k, 0, 7); g.fill(); g.fillStyle = "#f2ead6"; g.fillRect(pr.x - pr.s * 0.83, pr.y - pr.s * 0.35, pr.s * 0.06, pr.s * 0.35); } });
  }
  mundo(g, cam, C, coisas, 6 - cam.z);
  acabamento(g, o.qual === "cajado" ? "noite" : modo, t);
}

// ---------------- PAPEL (jornal / livro Os Sertões em cima da mesa, câmera chegando) ----------------
export function papel(g, cam, t, ctx, o) {
  const k = 0.88 * (1 - Math.pow(2, -10 * Math.min(1, t / 0.6))) + 0.12 * Math.min(1, t / ctx.T);
  g.fillStyle = "#4a3020"; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 40; i++) { g.strokeStyle = `rgba(30,15,5,${0.15 + hash(i) * 0.2})`; g.lineWidth = 2 + hash(i * 3) * 4; g.beginPath(); g.moveTo(0, i * 50 + hash(i) * 20); g.bezierCurveTo(W * 0.3, i * 50 + 10, W * 0.7, i * 50 - 10, W, i * 50 + hash(i * 5) * 20); g.stroke(); }
  const s = lerp(0.82, 1.0, k), rot = lerp(-0.12, -0.03, k) + Math.sin(t * 0.5) * 0.01;
  g.save(); g.translate(W / 2 + Math.sin(t * 0.4) * 8, H * 0.47); g.rotate(rot); g.scale(s, s);
  if (o.qual === "jornal") {
    g.fillStyle = "#efe6cf"; g.fillRect(-430, -620, 860, 1180); g.lineWidth = 10; g.strokeStyle = TINTA; g.strokeRect(-430, -620, 860, 1180);
    g.fillStyle = "#1e1a18"; g.textAlign = "center"; g.font = "800 64px Montserrat"; g.fillText(o.nome || "DIÁRIO DA CAPITAL", 0, -520);
    g.fillRect(-390, -495, 780, 6); g.font = "800 30px Montserrat"; g.fillText("RIO DE JANEIRO · 1897", 0, -455); g.fillRect(-390, -440, 780, 3);
    g.font = "800 92px Montserrat"; const linhas = o.manchete || ["CANUDOS", "AMEAÇA A", "REPÚBLICA"]; linhas.forEach((l, i) => g.fillText(l, 0, -320 + i * 100));
    g.fillStyle = "rgba(30,26,24,0.75)"; for (let i = 0; i < 22; i++) { const col = i % 2, y = 30 + Math.floor(i / 2) * 44; g.fillRect(col ? 20 : -390, y, 370 - hash(i) * 60, 14); }
    g.fillStyle = "#c8bca0"; g.fillRect(-390, -40, 780, 0);
  } else {
    // livro "Os Sertões" (capa simples, de época)
    g.fillStyle = "#6a2a22"; g.fillRect(-360, -520, 720, 1000); g.lineWidth = 12; g.strokeStyle = TINTA; g.strokeRect(-360, -520, 720, 1000);
    g.strokeStyle = "#d9b44a"; g.lineWidth = 6; g.strokeRect(-320, -480, 640, 920);
    g.fillStyle = "#e8cf7a"; g.textAlign = "center"; g.font = "800 50px Montserrat"; g.fillText("EUCLIDES DA CUNHA", 0, -330);
    g.font = "800 120px Montserrat"; g.fillText("OS", 0, -120); g.fillText("SERTÕES", 0, 10);
    g.font = "800 40px Montserrat"; g.fillText("(CAMPANHA DE CANUDOS)", 0, 110); g.font = "800 46px Montserrat"; g.fillText("1902", 0, 360);
  }
  g.restore();
  const vg = g.createRadialGradient(W / 2, H / 2, H * 0.3, W / 2, H / 2, H * 0.75); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(10,5,0,0.55)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
}

// ---------------- CERCO (vista do alto: tropas fechando o anel em volta de Canudos) ----------------
export function cerco(g, cam, t, ctx, o) {
  const modo = o.modo || "tarde", C = cenario("vila", modo), luz = LUZ[modo];
  camera(cam, { x: 2, y: 20, z: -34, fov: 48, fy: 0, fz: 46, yf: 0.55 }, [{ t: 0, d: 0.8, x: 4, y: 16, z: -28 }], t);
  const coisas = [], k = smooth(t / (ctx.T * 0.9));
  for (let i = 0; i < 46; i++) {
    const a = i / 46 * Math.PI * 2, R = lerp(26, 15, k), x = 4 + Math.cos(a) * R * 0.75, z = 44 + Math.sin(a) * R;
    if (z < 4) continue;
    const P = pose(t, i + 170); passo(P, t + hash(i), 0.8, 0); P.dir = -Math.cos(a) * 0.8;
    coisas.push(ator(g, cam, luz, { F: F.SOLDADO(i), x, z, P, cache: `c${i % 3}|${Math.floor(((t + hash(i)) * 1.55 % 1) * 12)}`, sombra: false, escala: 2.0 }));
  }
  mundo(g, cam, C, coisas, 46 - cam.z);
  for (let j = 0; j < 4; j++) explosao(g, cam, -10 + hash(j) * 28, 34 + hash(j * 3) * 22, t - (0.8 + j * ctx.T / 4), j * 19);
  acabamento(g, modo, t);
}

// ---------------- CÉU (abertura de clima: tempestade chegando, noite, horizonte) ----------------
export function ceu(g, cam, t, ctx, o) {
  const modo = o.modo || "tempestade", C = cenario(o.vila ? "vila" : "sertao", modo, o.estado || ""), luz = LUZ[modo];
  const fz = o.figura ? (o.longe ? 16 : 7) : 20; camera(cam, { x: 0, y: 1.4, z: -3, fov: 44, fy: 3, fz, yf: 0.62 }, [{ t: 0, d: 0.9, y: 1.7, z: -1.5, fy: o.figura ? 1.2 : 0.5, yf: o.figura ? 0.52 : 0.62 }], t);
  const coisas = [];
  if (o.figura) { const P = pose(t, 9, { dir: o.anda ? 0.8 : 0.3, sobr: 0.2 }); let x = 1.2; if (o.anda) { passo(P, t, 0.9, 1); x = -2.5 + 0.9 * t; } coisas.push({ z: o.longe ? 16 : 7, f: () => { const r = desenharAtor(g, cam, { F: o.figura, x, z: o.longe ? 16 : 7, P }, luz); if (o.figura === F.CONSELHEIRO) cajado(g, maoTela(r, "maoD"), r.pr.s); } }); }
  if (o.cruz) coisas.push({ z: 6, f: () => { const pr = cam.proj(-0.8, 0, 6); if (!pr) return; g.strokeStyle = TINTA; g.lineWidth = pr.s * 0.12; g.lineCap = "round"; g.beginPath(); g.moveTo(pr.x, pr.y); g.lineTo(pr.x, pr.y - pr.s * 1.3); g.moveTo(pr.x - pr.s * 0.4, pr.y - pr.s * 0.95); g.lineTo(pr.x + pr.s * 0.4, pr.y - pr.s * 0.95); g.stroke(); g.strokeStyle = "#7a5a3a"; g.lineWidth = pr.s * 0.07; g.stroke(); for (let i = 0; i < 5; i++) { g.fillStyle = ["#d8323f", "#f6d04d", "#f4f0ea"][i % 3]; g.beginPath(); g.arc(pr.x - pr.s * 0.3 + i * pr.s * 0.15, pr.y - pr.s * 0.05, pr.s * 0.06, 0, 7); g.fill(); } } });
  mundo(g, cam, C, coisas, (o.longe ? 16 : 7) - cam.z);
  if (modo === "tempestade") { const rel = ((t + 0.3) % 3.2) < 0.08; if (rel) { g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(0, 0, W, H); } }
  acabamento(g, modo, t);
}

// ---------------- CONTRASTE (cidade em cima, sertão embaixo: o Brasil oficial e o real) ----------------
let aux = null;
export function contraste(g, cam, t, ctx, o) {
  if (!aux) { aux = document.createElement("canvas"); aux.width = W; aux.height = H; } const a = aux.getContext("2d"); a.clearRect(0, 0, W, H);
  governo(a, cam, t, ctx, { n: 3, emo: "nod" }); g.drawImage(aux, 0, H * 0.25, W, H * 0.5, 0, 0, W, H * 0.5);
  a.clearRect(0, 0, W, H); familia(a, cam, t, ctx, { acao: "fome", seca: true, modo: "dia" }); g.drawImage(aux, 0, H * 0.25, W, H * 0.5, 0, H * 0.5, W, H * 0.5);
  const k = depois(t, 0.2, 0.4); g.fillStyle = TINTA; g.fillRect(0, H * 0.5 - 7, W * k, 14);
}

export const TIPOS = { vila, retrato, marcha, procissao, pregacao, governo, familia, construcao, emboscada, batalha, queda, simbolos, papel, cerco, ceu, contraste };
export { F };
