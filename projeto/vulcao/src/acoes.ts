// ---------------- ações do sobrevivente: cada frase vira uma ação mostrada na tela ----------------
/** contexto de um plano: frase, tempos (absolutos), palavra-chave, onde ele está, dia, direção do movimento da câmera */
type Cx = { f: number; t0: number; t1: number; tk: number; x: number; z: number; dia: number; dir: number; set: string; seed: number; noite: boolean };
/** o sobrevivente ao longo dos dias: armadura de ferro (dia 6) e de diamante (dia 12); no fim, sujo de fuligem */
const HEROI = (dia: number): Outfit => {
  if (dia >= 26) return { ...SOBREVIVENTE, jacket: dia >= 12 ? "#2e6e76" : "#56583a", pants: "#24484e", boots: "#1a1410", skin: "#c89a78" } as Outfit;
  if (dia >= 12) return { ...SOBREVIVENTE, jacket: "#3a96a2", pants: "#2a6a72", boots: "#1e3a40", belt: "#1e4a52" } as Outfit;
  if (dia >= 6) return { ...SOBREVIVENTE, jacket: "#7a7e86", pants: "#4c4e54", boots: "#2a2a2e", belt: "#3a3a40" } as Outfit;
  return SOBREVIVENTE; };
const ZUMBI = (i: number) => O({ cara: { olho: 0.7, vao: 1.1, sob: 1.6, sobI: 3, nariz: 1, boca: 1.1, rugas: 2, cicatriz: 1, olheira: true, sardas: false, pupila: 0, morto: true } as any, skin: ["#7a9a72", "#6a8a70", "#8a9a6a"][i % 3], jacket: ["#3a3a34", "#2e3436", "#463a2e"][i % 3], pants: "#26262a", boots: "#1a1a1a", hat: "hair", hair: "#22221e" });
const ATRITO = (A: Sc, c: Cx, ex: Partial<B2>) => A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: "Idle_Loop", expr: "stern", ...ex });
/** expressão que muda na palavra-chave */
const ex2 = (A: Sc, c: Cx, a: FrontOpts["expr"], b: FrontOpts["expr"]) => (A.t >= c.tk ? b : a);
/** olhar que procura (micro-movimento da cabeça) */
const procura = (A: Sc, k = 0.6) => Math.sin(A.t * 1.3) * k * (0.6 + 0.4 * Math.sin(A.t * 0.37));
/** anda atravessando o quadro no sentido da câmera; para perto do fim */
const atravessa = (A: Sc, c: Cx, ex: Partial<B2> & { corre?: boolean; dist?: number; t?: number } = {}) => { const L = ex.dist ?? (ex.corre ? 7 : 3.2), x0 = c.x - c.dir * L * 0.55, x1 = c.x + c.dir * L * 0.45;
  A.andar(HEROI(c.dia), EU, x0, c.z + 0.3, x1, c.z, ex.t ?? c.t0 - 0.2, { expr: "stern", lookFim: c.dir * 0.4, ...ex }); };

// ---------------- objetos 2D animados ----------------
/** bloco de pedra (cubo com textura de rocha), caindo de cima até o lugar no instante t0 */
const bloco2d = (A: Sc, x: number, y: number, z: number, tam: number, t0: number, seed = 1) => A.fx(z - 0.01, (g, c) => { const k = A.t - t0; if (k < 0) return; const e = clamp(k / 0.28), yy = y + (1 - e * e) * 0.9 + (e >= 1 ? 0 : 0);
  const [ax, ay, s] = P(c, x - tam / 2, yy + tam, z), [bx, by] = P(c, x + tam / 2, yy, z), w = bx - ax, h = by - ay, tp = h * 0.22, pad = padRocha(g);
  g.save(); g.globalAlpha = clamp(k / 0.08); g.fillStyle = pad ?? "#4a4440"; g.fillRect(ax, ay, w, h); g.fillStyle = "rgba(0,0,0,0.28)"; g.fillRect(ax, ay, w, h);
  g.fillStyle = "rgba(150,140,130,0.55)"; g.beginPath(); g.moveTo(ax, ay); g.lineTo(ax + tp * 0.6, ay - tp); g.lineTo(bx + tp * 0.6, ay - tp); g.lineTo(bx, ay); g.closePath(); g.fill();
  g.fillStyle = "rgba(20,16,14,0.5)"; g.beginPath(); g.moveTo(bx, ay); g.lineTo(bx + tp * 0.6, ay - tp); g.lineTo(bx + tp * 0.6, by - tp); g.lineTo(bx, by); g.closePath(); g.fill();
  g.strokeStyle = INK; g.lineWidth = Math.max(1.5, s * 0.025); g.strokeRect(ax, ay, w, h); g.restore();
  if (k > 0.28 && k < 0.9) { const u = (k - 0.28) / 0.62; for (let i = 0; i < 6; i++) { const [px, py, ps] = P(c, x + (hash(i + seed) - 0.5) * tam * 1.6 * (0.4 + u), yy + 0.05 + u * 0.3 * hash(i * 3), z - 0.05); puff(g, px, py, ps * (0.12 + u * 0.25), [120, 110, 100], 0.35 * (1 - u)); } } });
/** faíscas e lascas de pedra no golpe da picareta */
const faiscas = (A: Sc, x: number, y: number, z: number, t0: number, cor0 = "255,200,120", n = 10) => A.fx(z - 0.04, (g, c) => { const k = A.t - t0; if (k < 0 || k > 0.5) return; const [sx, sy, s] = P(c, x, y, z); g.save(); g.globalCompositeOperation = "lighter";
  for (let i = 0; i < n; i++) { const a = -Math.PI * (0.1 + 0.8 * hash(i + t0)), v = s * (0.6 + hash(i * 3 + t0) * 1.4), px = sx + Math.cos(a) * v * k * 2, py = sy + Math.sin(a) * v * k * 2 + 4 * s * k * k; g.strokeStyle = `rgba(${cor0},${1 - k * 2})`; g.lineWidth = 2; g.beginPath(); g.moveTo(px, py); g.lineTo(px - Math.cos(a) * 6, py - Math.sin(a) * 6); g.stroke(); }
  g.restore(); for (let i = 0; i < 4; i++) { const a = -Math.PI * hash(i * 5 + t0), px = sx + Math.cos(a) * s * k * 1.2, py = sy + Math.sin(a) * s * k * 0.8 + 5 * s * k * k; pedra2d(g, px, py, s * 0.035, k * 9 + i, i, 0); } });
/** brilho do minério (ferro, carvão, diamante) na parede */
const minerio2d = (A: Sc, x: number, y: number, z: number, tipo: "ferro" | "carvao" | "diamante", n = 7, seed = 1) => A.fx(z + 0.02, (g, c) => { for (let i = 0; i < n; i++) { const [px, py, s] = P(c, x + (hash(i + seed) - 0.5) * 1.1, y + (hash(i * 3 + seed) - 0.5) * 0.9, z), r = s * (0.035 + hash(i * 7) * 0.035);
  g.fillStyle = tipo === "ferro" ? "#c8946a" : tipo === "carvao" ? "#151212" : "#6af0f8"; g.strokeStyle = INK; g.lineWidth = 1.2; g.beginPath(); g.moveTo(px, py - r); g.lineTo(px + r, py); g.lineTo(px, py + r); g.lineTo(px - r, py); g.closePath(); g.fill(); g.stroke();
  if (tipo === "diamante" && Math.sin(A.t * 4 + i * 2) > 0.6) { g.save(); g.globalCompositeOperation = "lighter"; glow(g, px, py, r * 4, "rgba(120,240,255,0.9)", 0.5); g.restore(); } } });
/** baú 2D que abre (k = 0 fechado, 1 aberto) */
const bau2d = (A: Sc, x: number, z: number, tAbre: number) => A.fx(z + 0.01, (g, c) => { const k = clamp((A.t - tAbre) / 0.4), [ax, ay, s] = P(c, x - 0.45, 0.55, z), [bx, by] = P(c, x + 0.45, 0, z);
  g.save(); g.fillStyle = "#6a4424"; g.fillRect(ax, ay, bx - ax, by - ay); g.fillStyle = "#4a2e16"; for (let i = 1; i < 4; i++) g.fillRect(ax, ay + (by - ay) * i / 4, bx - ax, 2); g.strokeStyle = INK; g.lineWidth = 2.5; g.strokeRect(ax, ay, bx - ax, by - ay);
  const th = (by - ay) * 0.35; g.translate(ax, ay); g.scale(1, 1 - 1.6 * k); g.fillStyle = "#5a3a1e"; g.fillRect(0, -th, bx - ax, th); g.strokeRect(0, -th, bx - ax, th); g.fillStyle = "#c8b070"; g.fillRect((bx - ax) / 2 - 4, -th * 0.4, 8, th * 0.6); g.restore();
  if (k > 0.5) { g.save(); g.globalCompositeOperation = "lighter"; glow(g, (ax + bx) / 2, ay, s * 0.4, "rgba(255,210,120,0.7)", 0.3 * k); g.restore(); } });
/** rachadura no chão que corre e brilha de lava */
const rachadura = (A: Sc, x0: number, x1: number, z: number, t0: number, seed = 1, dur = 1.2) => A.fx(z + 0.3, (g, c) => { const k = clamp((A.t - t0) / dur); if (k <= 0) return; const n = 14, pts: [number, number][] = [];
  for (let i = 0; i <= n * k; i++) { const u = i / n, [px, py] = P(c, lerp(x0, x1, u), 0.01, z + Math.sin(u * 9 + seed) * 0.6 + (hash(i + seed) - 0.5) * 0.5); pts.push([px, py]); }
  if (pts.length < 2) return; g.save(); g.lineCap = "round"; g.lineJoin = "round"; g.globalCompositeOperation = "lighter"; g.strokeStyle = "rgba(255,70,20,0.5)"; g.lineWidth = 16; g.beginPath(); pts.forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b))); g.stroke();
  g.globalCompositeOperation = "source-over"; g.strokeStyle = "#140806"; g.lineWidth = 6; g.stroke(); g.strokeStyle = `rgba(255,${90 + 40 * Math.sin(A.t * 5)},30,0.95)`; g.lineWidth = 2.5; g.stroke(); g.restore(); });
/** frente de lava avançando na direção da câmera (de zA até zB entre t0 e t0+dur) */
const lavaAvanca = (A: Sc, x0: number, x1: number, zA: number, zB: number, t0: number, dur = 5, y = 0.02) => A.fx(zA + 0.5, (g, c) => { const k = clamp((A.t - t0) / dur), zf = lerp(zA, zB, k); if (k <= 0) return;
  const pts: [number, number][] = []; for (let i = 0; i <= 24; i++) { const u = i / 24, xx = lerp(x0, x1, u), zz = zf + Math.sin(u * 11 + A.t * 0.8) * 0.35 + Math.sin(u * 5.3) * 0.5; pts.push(P(c, xx, y, zz).slice(0, 2) as [number, number]); }
  const [, yfundo] = P(c, 0, y, zA); g.save(); g.beginPath(); g.moveTo(pts[0][0], yfundo); pts.forEach(([a, b]) => g.lineTo(a, b)); g.lineTo(pts[pts.length - 1][0], yfundo); g.closePath();
  const gr = g.createLinearGradient(0, yfundo, 0, pts[12][1]); gr.addColorStop(0, "#5a0e06"); gr.addColorStop(0.7, "#c82a0c"); gr.addColorStop(1, "#ff6a1a"); g.fillStyle = gr; g.fill(); g.clip();
  g.globalCompositeOperation = "lighter"; const pl = padraoLava(); g.globalAlpha = 0.55; for (let yy = yfundo - 600; yy < pts[12][1] + 50; yy += 256) for (let xx = -256 + ((A.t * 30) % 256); xx < VW; xx += 256) g.drawImage(pl, xx, yy, 256, 256); g.restore();
  g.save(); g.strokeStyle = "rgba(255,200,90,0.9)"; g.lineWidth = 3; g.beginPath(); pts.forEach(([a, b], i) => (i ? g.lineTo(a, b) : g.moveTo(a, b))); g.stroke(); g.globalCompositeOperation = "lighter"; for (const [a, b] of pts.filter((_, i) => i % 4 === 0)) glow(g, a, b, 60, "rgba(255,80,20,0.8)", 0.25); g.restore(); });
/** fumaça tomando o ambiente (camada da frente) */
const fumacaDensa = (A: Sc, t0: number, a = 0.55) => A.frente((g) => { const k = clamp((A.t - t0) / 2.5); if (k <= 0) return; for (let i = 0; i < 9; i++) { const x = ((hash(i) * VW + A.t * (20 + 30 * hash(i * 3))) % (VW + 600)) - 300, y = VH * (0.25 + 0.6 * hash(i * 7)); puff(g, x, y, 260 + 200 * hash(i * 5), [46, 38, 36], a * k * 0.6); } });
/** monstros (zumbis das cavernas) vindo na direção dele */
const monstros = (A: Sc, n: number, xs: number, zs: number, xAlvo: number, zAlvo: number, t0: number, seed: number) => { for (let i = 0; i < n; i++) { const id = A.fig(seed + i), u = A.t - t0 - i * 0.35, v = 1.1, L = Math.hypot(xAlvo - xs, zAlvo - zs) - 1.1 - i * 0.6, d = clamp(u * v, 0, Math.max(0, L)),
  ang = Math.atan2(xAlvo - xs, -(zAlvo - zs)), x = xs + Math.sin(ang) * d + (i - (n - 1) / 2) * 0.9, z = zs - Math.cos(ang) * d + i * 0.4;
  if (d < L && u > 0) A.b({ o: ZUMBI(i + seed), id, x, z, clip: "Zombie_Walk_Fwd_Loop", t: u + hash(id) * 3, loop: true, anda: true, giro: ang, expr: "shout" }); else A.b({ o: ZUMBI(i + seed), id, x, z, clip: u > 0 ? "Zombie_Scratch" : "Zombie_Idle_Loop", giro: ang, expr: "shout" }); }
  A.fx(zs, (g, c) => { for (let i = 0; i < n; i++) { const [px, py, s] = P(c, xs + (i - (n - 1) / 2) * 0.9, 1.62, zs + i * 0.4); if (A.t < t0) { g.save(); g.globalCompositeOperation = "lighter"; glow(g, px - s * 0.05, py, s * 0.05, "rgba(255,60,30,1)", 0.9); glow(g, px + s * 0.05, py, s * 0.05, "rgba(255,60,30,1)", 0.9); g.restore(); } } }); };
/** ziguezague de "zzz" e lua: dormir */
const zzz = (A: Sc, x: number, y: number, z: number) => A.fx(z - 0.1, (g, c) => { const [sx, sy, s] = P(c, x, y, z); g.save(); g.font = `bold ${Math.round(s * 0.18)}px "DejaVu Serif", serif`; g.fillStyle = "rgba(240,230,210,0.8)"; g.strokeStyle = INK; g.lineWidth = 3;
  for (let i = 0; i < 3; i++) { const k = ((A.t * 0.5 + i / 3) % 1); g.globalAlpha = Math.sin(Math.PI * k); g.strokeText("z", sx + k * s * 0.5 + i * 6, sy - k * s * 0.6); g.fillText("z", sx + k * s * 0.5 + i * 6, sy - k * s * 0.6); } g.restore(); });
/** fogueira/fornalha acesa no chão */
const fogueira = (A: Sc, x: number, z: number, tam = 0.5) => { fogo(A, x, 0.05, z, tam, 3); A.fx(z + 0.02, (g, c) => { const [sx, sy, s] = P(c, x, 0, z); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy - s * 0.2, s * 1.6, "rgba(255,120,40,0.8)", 0.35 + 0.08 * Math.sin(A.t * 9)); g.restore(); }); };

// ---------------- o catálogo de ações (uma por frase) ----------------
const ACOES: Record<string, (A: Sc, c: Cx) => void> = {
  // "Dia N." — contador grande e o lugar do dia, ele parado olhando ao redor
  dia: (A, c) => { contador(A, c.dia, c.t0 + 0.1, Math.min(2.8, c.t1 - c.t0 + 1.2), VW * 0.5, VH * 0.4, c.dia >= 25 ? "#ff5a2a" : c.dia >= 15 ? "#f08a3a" : "#e8a23a"); ATRITO(A, c, { giro: Math.PI * 0.85 + procura(A, 0.4), look: procura(A, 0.6), expr: c.dia >= 25 ? "nervous" : "stern" }); brasas(A, 40, 0.6); },
  anda: (A, c) => { atravessa(A, c, { arma: c.set.match(/caverna|minas|tunel|camara/) ? "torch" : null }); brasas(A, 30, 0.5); },
  explora: (A, c) => { atravessa(A, c, { arma: "torch", look: procura(A, 0.7), expr: "nervous" }); A.fx(c.z, (g, cc) => { const [sx, sy, s] = P(cc, c.x, 1.6, c.z); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy, s * 2.2, "rgba(255,170,80,0.7)", 0.25 + 0.05 * Math.sin(A.t * 13)); g.restore(); }); },
  corre: (A, c) => { atravessa(A, c, { clip: "Sprint_Loop", corre: true, dist: 9, expr: "fear" }); pedrasCaem(A, c.x - 4, c.x + 4, c.z + 1, c.z + 5, c.tk, 6, 8, [0.2, 0.6], 0, 1.2); },
  minera: (A, c) => { const lado = c.dir, D = duracao("TreeChopping_Loop"), u = A.t - c.t0; A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: "TreeChopping_Loop", t: u, loop: true, giro: lado * Math.PI / 2, arma: "pickaxe", expr: "stern" });
    const tipo = c.set === "minas" ? "diamante" : c.dia >= 5 && hash(c.seed) > 0.4 ? "ferro" : "carvao"; minerio2d(A, c.x + lado * 1.05, 1.2, c.z + 0.2, tipo, 8, c.seed);
    for (let k = 0; k < 12; k++) { const th = c.t0 + D * (k + 0.55); if (th > c.t1 + 2) break; faiscas(A, c.x + lado * 0.95, 1.1, c.z, th, tipo === "diamante" ? "140,240,255" : "255,200,120"); } },
  corta: (A, c) => { const D = duracao("TreeChopping_Loop"); A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: "TreeChopping_Loop", t: A.t - c.t0, loop: true, giro: c.dir * Math.PI / 2, arma: "axe", expr: "stern" });
    for (let k = 0; k < 10; k++) { const th = c.t0 + D * (k + 0.55); A.fx(c.z - 0.05, (g, cc) => { const q = A.t - th; if (q < 0 || q > 0.6) return; for (let i = 0; i < 5; i++) { const [px, py, s] = P(cc, c.x + c.dir * (0.9 + q * hash(i) * 1.2), 1.0 + q * 1.5 * hash(i * 3) - 3 * q * q, c.z - 0.05); g.fillStyle = "#c89a60"; g.fillRect(px, py, s * 0.05, s * 0.025); } }); } },
  constroi: (A, c) => { const lado = c.dir; A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: lado * 0.9, expr: "stern", arma: "hammer" }, [["PickUp_Table", 1.0], ["Fixing_Kneeling", 2.2], ["Interact", 1.0], ["Fixing_Kneeling", 6]], A.em(c.t0));
    const n = Math.min(9, Math.max(3, Math.round((c.t1 - c.t0) / 0.5))); for (let i = 0; i < n; i++) bloco2d(A, c.x + lado * (1.0 + (i % 3) * 0.62), (Math.floor(i / 3)) * 0.62, c.z + 0.6, 0.6, c.t0 + 0.6 + i * ((c.t1 - c.t0) / n), c.seed + i); },
  coloca: (A, c) => { const n = 7, dt = Math.max(0.35, (c.t1 - c.t0 - 0.6) / n); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 2.4, z: c.z, giro: c.dir * Math.PI / 2, expr: "nervous" }, [["Interact", 1.1], ["Crouch_Idle_Loop", 2], ["Interact", 1.1], ["Crouch_Idle_Loop", 8]], A.em(c.t0));
    for (let i = 0; i < n; i++) bloco2d(A, c.x - c.dir * 1.6 + c.dir * i * 0.7, -0.7, c.z, 0.7, c.t0 + 0.4 + i * dt, c.seed + i); },
  planta: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z - 0.6, giro: Math.PI * 0.85, expr: "relief" }, [["Farm_PlantSeed", duracao("Farm_PlantSeed")], ["Farm_Watering", duracao("Farm_Watering")], ["Farm_PlantSeed", duracao("Farm_PlantSeed")], ["Farm_Harvest", 9]], A.em(c.t0)); },
  rega: (A, c) => { A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z - 0.5, clip: "Farm_Watering", t: (A.t - c.t0) % duracao("Farm_Watering"), loop: false, giro: Math.PI * 0.8, expr: "neutral" });
    A.fx(c.z - 0.2, (g, cc) => { for (let i = 0; i < 12; i++) { const k = ((A.t * 1.6 + i / 12) % 1), [px, py, s] = P(cc, c.x + c.dir * (0.5 + k * 0.3), 0.9 - k * 0.85, c.z + 0.1); g.fillStyle = "rgba(140,200,255,0.8)"; g.fillRect(px, py, 2, s * 0.04); } }); },
  come: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.3, expr: "relief" }, [["Sitting_Enter", duracao("Sitting_Enter")], ["Consume", duracao("Consume")], ["Sitting_Idle_Loop", 9]], A.em(c.t0)); fogueira(A, c.x + c.dir * 1.2, c.z - 0.4, 0.45); },
  bau: (A, c) => { const xb = c.x + c.dir * 0.9; bau2d(A, xb, c.z + 0.5, c.t0 + 0.9); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: Math.PI * 0.75 * c.dir, expr: "stern" }, [["Idle_Loop", 0.4], ["Chest_Open", duracao("Chest_Open")], ["PickUp_Table", 1.3], ["Idle_Loop", 9]], A.em(c.t0)); },
  fabrica: (A, c) => { fogueira(A, c.x + c.dir * 1.3, c.z + 0.6, 0.5); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 1.2, expr: "stern", arma: "hammer" }, [["Sword_Regular_A", duracao("Sword_Regular_A")], ["Sword_Regular_B", duracao("Sword_Regular_B")], ["Sword_Regular_A", duracao("Sword_Regular_A")], ["Idle_Loop", 9]], A.em(c.t0));
    for (let k = 0; k < 6; k++) faiscas(A, c.x + c.dir * 0.8, 0.95, c.z, c.t0 + 0.45 + k * 0.75, "255,220,140", 8); },
  carrega: (A, c) => { atravessa(A, c, { clip: "Walk_Carry_Loop", dist: 4, expr: "pained" }); },
  dorme: (A, c) => { A.pose({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.6, expr: "dazed" } as any, "LayToIdle", 0.05); zzz(A, c.x + 0.3, 0.7, c.z); fogueira(A, c.x + 1.4, c.z - 0.3, 0.35); },
  acorda: (A, c) => { const u = A.t - c.t0 - 0.3, D = duracao("LayToIdle"); if (u < D) A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.4, clip: "LayToIdle", t: clamp(u, 0, D - 0.001), loop: false, expr: "dazed" }); else ATRITO(A, c, { giro: 0.3, look: procura(A), expr: "nervous" }); },
  pensa: (A, c) => { ATRITO(A, c, { clip: "Idle_FoldArms_Loop", giro: -0.25 * c.dir + 0.1 * Math.sin(A.t * 0.7), look: procura(A, 0.5), expr: ex2(A, c, "stern", "sad") }); brasas(A, 20, 0.4); },
  olha: (A, c) => { ATRITO(A, c, { giro: Math.PI * 0.9 + procura(A, 0.3), look: procura(A, 0.8), expr: ex2(A, c, "stern", "nervous") }); calor(A, 0.8, 0.4); brasas(A, 30, 0.6); },
  vitoria: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.2, expr: "grin" }, [["Idle_Loop", 0.3], ["Yes", duracao("Yes")], ["Idle_Loop", 9]], A.em(c.tk - 0.3)); minerio2d(A, c.x + 0.35, 1.15, c.z - 0.2, c.dia >= 10 ? "diamante" : "ferro", 3, c.seed); },
  cansado: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.35, expr: "sad" }, [["Sitting_Enter", duracao("Sitting_Enter")], ["Sitting_Idle_Loop", 12]], A.em(c.t0)); suor(A, c.x + 0.15, 1.05, c.z - 0.1, c.t0 + 1); },
  susto: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: Math.PI * 0.85, expr: ex2(A, c, "stern", "shock") }, [["Idle_Loop", A.em(c.tk) + 0.05 - A.em(c.t0)], ["Hit_Chest", 0.8], ["Idle_Loop", 9]], A.em(c.t0)); clarao(A, c.tk, 0.25, "255,150,80", 0.4); },
  tremor: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.4 * c.dir, look: -0.5, expr: ex2(A, c, "nervous", "fear") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) - A.em(c.t0))], ["Hit_Head", 0.8], ["Crouch_Idle_Loop", 9]], A.em(c.t0));
    poeiraCai(A, c.x - 3, c.x + 3, c.z + 1.2, 6, c.tk - 0.1, 7); pedrasCaem(A, c.x - 3, c.x + 3, c.z + 1, c.z + 4, c.tk + 0.1, 6, 7, [0.1, 0.35]); },
  desaba: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 1.2, z: c.z - 0.5, giro: Math.PI * 0.8, expr: ex2(A, c, "nervous", "shock") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) + 0.1 - A.em(c.t0))], ["Hit_Chest", 0.6], ["Crouch_Idle_Loop", 9]], A.em(c.t0));
    pedrasCaem(A, c.x + c.dir * 0.8 - 1.5, c.x + c.dir * 0.8 + 1.5, c.z + 1.5, c.z + 2.5, c.tk - 0.45, 12, 8, [0.25, 0.8], 0, 0.6); desaba(A, c.x + c.dir * 0.8, 0, c.z + 2.2, c.tk + 0.05, 1.5); clarao(A, c.tk, 0.35, "200,170,140", 0.3); },
  racha: (A, c) => { rachadura(A, c.x - 6 * c.dir, c.x + 5 * c.dir, c.z + 1.6, c.tk - 0.3, c.seed); ATRITO(A, c, { x: c.x - c.dir * 0.8, giro: Math.PI * 0.9, look: 0.6, expr: ex2(A, c, "stern", "fear") }); fumaca(A, c.x + 2, 0, c.z + 3, 0.5, c.seed, [70, 60, 56]); },
  lava: (A, c) => { lavaAvanca(A, c.x - 9, c.x + 9, c.z + 9, c.z + 2.2, c.t0 - 0.5, (c.t1 - c.t0) + 1.5); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.6, z: c.z - 0.3, giro: Math.PI * 0.9, expr: ex2(A, c, "nervous", "fear") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) - A.em(c.t0))], ["Hit_Chest", 0.6], ["Crouch_Idle_Loop", 9]], A.em(c.t0)); calor(A, 1.3, 0.35); brasas(A, 70, 0.8); },
  explosao: (A, c) => { explosaoLava(A, c.x + c.dir * 3.5, 0, c.z + 7, c.tk, 2.6, c.seed); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.8, z: c.z, giro: -c.dir * 0.6, expr: ex2(A, c, "nervous", "shock") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) + 0.08 - A.em(c.t0))], ["Hit_Chest", 0.7], ["Crouch_Idle_Loop", 9]], A.em(c.t0)); brasas(A, 90, 0.9); },
  lancado: (A, c) => { explosaoLava(A, c.x + c.dir * 2.4, 0, c.z + 4, c.tk - 0.2, 2.4, c.seed); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.2, z: c.z, giro: c.dir * Math.PI / 2, expr: ex2(A, c, "nervous", "pained") }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) - A.em(c.t0))], ["Hit_Knockback", duracao("Hit_Knockback")], ["LayToIdle", 9]], A.em(c.t0)); pulsoVermelho(A, c.tk + 0.2, 1.4, 0.5); },
  luta: (A, c) => { monstros(A, 3, c.x + c.dir * 5, c.z + 4, c.x, c.z, c.t0 - 1.5, c.seed); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 1.1, arma: "sword", expr: "shout" }, [["Sword_Regular_A", duracao("Sword_Regular_A")], ["Sword_Regular_B", duracao("Sword_Regular_B")], ["Sword_Block", duracao("Sword_Block")], ["Sword_Regular_C", duracao("Sword_Regular_C")], ["Sword_Idle", 9]], A.em(c.t0)); },
  monstros: (A, c) => { monstros(A, 4, c.x + c.dir * 6, c.z + 6, c.x, c.z, c.tk, c.seed); ATRITO(A, c, { giro: c.dir * 1.2, arma: c.dia >= 6 ? "sword" : "pickaxe", clip: "Sword_Idle", expr: ex2(A, c, "nervous", "fear") }); },
  foge: (A, c) => { atravessa(A, { ...c, dir: -c.dir }, { clip: "Sprint_Loop", corre: true, dist: 10, expr: "fear" }); monstros(A, 3, c.x + c.dir * 4, c.z + 1, c.x - c.dir * 6, c.z, c.t0 - 0.2, c.seed); },
  escala: (A, c) => { const D = duracao("ClimbUp_1m_RM"), u = A.t - c.t0, n = Math.floor(u / (D + 0.3)), y = Math.min(4, n) * 1.0; for (let i = 0; i < 5; i++) bloco2d(A, c.x + 0.6, i * 1.0 - 1, c.z + 0.6, 1.0, c.t0 - 2 + i * 0.01, c.seed + i);
    A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, y, clip: "ClimbUp_1m_RM", t: clamp(u - n * (D + 0.3), 0, D - 0.001), loop: false, giro: Math.PI, expr: "pained" } as any); },
  ponteCai: (A, c) => { ponteVao(A, -7.2, 7.2, c.z + 0.2, 0, 1.3, c.tk, -8.2); ATRITO(A, c, { x: 5.0, giro: -Math.PI / 2 - 0.3, expr: ex2(A, c, "fear", "shock") }); bombas(A, 0, -8, c.z, c.tk + 1.0, 10, 0.6, c.seed); },
  atravessa: (A, c) => { const L = 8, u = A.t - c.t0, v = velPasso("Crouch_Fwd_Loop"), x = -L / 2 + Math.min(L, u * v); A.b({ o: HEROI(c.dia), id: EU, x, z: c.z, y: 0, clip: "Crouch_Fwd_Loop", t: u, loop: true, anda: true, giro: Math.PI / 2, expr: "nervous" }); ponteVao(A, -7.2, 7.2, c.z + 0.2, 0, 1.3, 1e9, -8.2); },
  animais: (A, c) => { for (let i = 0; i < 4; i++) A.bicho(i % 2 ? "Pig" : "Cow", A.fig(c.seed + i), c.x + c.dir * (2 + i * 1.6), c.z + 2 + (i % 2) * 1.5, -c.dir * 1.2 + hash(i) * 1.5); atravessa(A, c, { dist: 2.4, expr: "relief" }); },
  diamante: (A, c) => { minerio2d(A, c.x + c.dir * 1.0, 1.25, c.z + 0.2, "diamante", 10, c.seed); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * Math.PI / 2, expr: ex2(A, c, "stern", "grin"), arma: "pickaxe" }, [["TreeChopping_Loop", Math.max(0.3, A.em(c.tk) - A.em(c.t0))], ["Yes", duracao("Yes")], ["Idle_Loop", 9]], A.em(c.t0));
    A.fx(c.z - 0.1, (g, cc) => { const k = A.t - c.tk; if (k < 0) return; const [sx, sy, s] = P(cc, c.x + c.dir * 0.3, 1.9 + Math.min(0.2, k * 0.3), c.z - 0.1); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy, s * 0.4, "rgba(120,240,255,0.9)", 0.7); g.restore(); g.fillStyle = "#7af4ff"; g.strokeStyle = INK; g.lineWidth = 2; g.beginPath(); g.moveTo(sx, sy - s * 0.08); g.lineTo(sx + s * 0.06, sy); g.lineTo(sx, sy + s * 0.08); g.lineTo(sx - s * 0.06, sy); g.closePath(); g.fill(); g.stroke(); }); },
  // a erupção (dia 30)
  erupcao: (A, c) => { for (let i = 0; i < 3; i++) explosaoLava(A, c.x + (i - 1) * 7, -2, c.z + 18 + i * 6, c.tk + i * 0.45, 4, c.seed + i); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 1.5, z: c.z, giro: Math.PI * 0.9, expr: "shock" }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) - A.em(c.t0))], ["Hit_Chest", 0.7], ["Crouch_Idle_Loop", 9]], A.em(c.t0));
    pedrasCaem(A, c.x - 6, c.x + 6, c.z + 2, c.z + 10, c.tk + 0.4, 14, 12, [0.3, 1.0], 0, 1.5); fumacaDensa(A, c.tk, 0.5); brasas(A, 110, 1); },
  quebra: (A, c) => { for (let i = 0; i < 4; i++) bloco2d(A, c.x + c.dir * 1.1, i * 0.62, c.z + 0.3, 0.62, -1e9, c.seed + i); ACOES.minera(A, c); fumacaDensa(A, c.t0, 0.35); },
  fumaca: (A, c) => { ACOES.olha(A, c); fumacaDensa(A, c.t0 + 0.3, 0.6); },
  vista: (A, c) => { ATRITO(A, c, { giro: Math.PI, look: procura(A, 0.4), expr: ex2(A, c, "stern", "sad") }); brasas(A, 50, 0.6); calor(A, 1, 0.45); },
};
