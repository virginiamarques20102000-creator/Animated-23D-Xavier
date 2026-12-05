// ---------------- ações do reino dos mortos: cada frase vira uma ação mostrada na tela ----------------
/** contexto de um plano: frase, tempos (absolutos), palavra-chave, onde ele está, dia, direção do movimento da câmera */
type Cx = { enq?: string; f: number; t0: number; t1: number; tk: number; x: number; z: number; dia: number; dir: number; set: string; seed: number; noite: boolean };
/** o sobrevivente ao longo dos dias: machado de lenha (dia 2), espada, escudo e malha (dia 5), capa escura (dia 21); no fim, sujo de sangue e fuligem */
const HEROI = (dia: number): Outfit => {
  if (dia >= 26) return { ...SOBREVIVENTE, malha: true, cloak: "#3a1612", shield: "#4a3a2a", shieldB: "#8a1a14", shieldP: 2, jacket: "#3e4030", skin: "#cfa07c" } as Outfit;
  if (dia >= 21) return { ...SOBREVIVENTE, malha: true, cloak: "#3a1612", shield: "#4a3a2a", shieldB: "#8a1a14", shieldP: 2 } as Outfit;
  if (dia >= 5) return { ...SOBREVIVENTE, malha: true, shield: "#5a4a36", shieldB: "#2a2018", shieldP: 1 } as Outfit;
  return SOBREVIVENTE; };
const ARMA = (dia: number): Arma => (dia >= 5 ? "sword" : dia >= 2 ? "axe" : null);
// ---------------- o elenco: zumbis (nenhum se repete), o caçador e os outros sobreviventes ----------------
const PELE_Z = ["#8a9a80", "#7a8c74", "#9aa08a", "#8a8a7a", "#a0a490", "#7c9078", "#949c88", "#868e7e"];
const ROUPA_Z = ["#4a3e30", "#3a3a34", "#5a4a3a", "#2e3436", "#463a2e", "#4a4438", "#3a3026", "#5a5048", "#3e2e2a", "#4a3a3a", "#2a2e2a", "#6a5a44"];
/** zumbi: camponês, soldado, monge, nobre ou mulher do reino; pele cinza-esverdeada, roupa encardida, olhos leitosos.
 *  tipo 1 = brutamonte (enorme, olhos vermelhos), tipo 2 = corredor (magro, rápido, olhos vermelhos) */
const zumbiGen = (id: number, tipo = 0): Outfit => { const r = (k: number) => hash(id * 3.71 + k * 1.93), pele = pega(PELE_Z, id, 1), j = pega(ROUPA_Z, id, 2), cab = pega(["#22201c", "#3a2a1a", "#5a4a3a", "#8a8070", "#1a1612", "#6a5a48"], id, 3);
  const cara = { zumbi: tipo ? 3 : r(4) < 0.22 ? 2 : 1, cicatriz: r(5) < 0.35 ? 1 : 0, rugas: r(6) < 0.4 ? 2 : 0 } as any, k = r(7);
  if (tipo === 1) return O({ cara, skin: "#7a8a70", jacket: "#3a2e26", pants: "#2a221c", boots: "#1a1410", hat: "hair", hair: "#1a1612", beard: r(8) < 0.6 ? "#1a1612" : undefined, build: "stout", malha: r(9) < 0.5, belt: "#2a1a10" });
  if (tipo === 2) return O({ cara, skin: "#9aa490", jacket: pega(["#5a4a3a", "#3a3026", "#4a3e30"], id, 10), pants: "#2e2620", boots: "#1e1812", hat: "longhair", hair: cab });
  if (k < 0.2) return O({ cara, skin: pele, jacket: pega(["#5a3a3a", "#3a4a5a", "#7a5a5a", "#4a3a2a"], id, 11), pants: "#3a3028", boots: "#1e1812", hat: "hood", cap: pega(["#3a3028", "#2a2420"], id, 12), hair: cab, beard: r(13) < 0.5 ? cab : undefined, belt: "#2a1a10" }); // camponês de capuz
  if (k < 0.36) return O({ cara, skin: pele, jacket: j, pants: j, dress: j, hat: "veil", cap: pega(["#8a8274", "#6a6254", "#4a3a2a", "#5a2a2a"], id, 14), hair: cab }); // mulher
  if (k < 0.52) return O({ cara, skin: pele, jacket: pega(["#5a2a24", "#2a3a5a", "#6a5a3a"], id, 15), pants: "#4a4440", boots: "#2a2420", malha: true, hat: pega(["nasal", "coifnasal", "spangen", "hair"], id, 16), cap: "#6a6e72", band: "#7a7e84", hair: cab, beard: r(17) < 0.5 ? cab : undefined, belt: "#3a2a1a" }); // soldado
  if (k < 0.62) return O({ cara, skin: pele, jacket: "#1e1a18", dress: "#1e1a18", pants: "#1e1a18", boots: "#141010", hat: r(18) < 0.5 ? "tonsure" : "hood", cap: "#1e1a18", hair: cab, cross: r(19) < 0.5, belt: "#5a4a3a" }); // monge
  if (k < 0.72) return O({ cara, skin: pele, jacket: pega(["#3a1a2a", "#1a2a3a", "#4a3a1a"], id, 20), pants: "#2a2a2a", boots: "#1a1410", hat: "hair", hair: cab, beard: r(21) < 0.5 ? cab : undefined, cloak: pega(["#2a0e0e", "#1a1a2a", "#2a2a1a"], id, 22), fur: r(23) < 0.5 ? "#8a8478" : undefined, belt: "#8a7a4a" }); // nobre
  return O({ cara, skin: pele, jacket: j, pants: pega(["#3a3028", "#2e2a24", "#4a4038"], id, 24), boots: "#1e1812", hat: pega(["hair", "cap", "hair", "longhair"], id, 25), cap: pega(["#4a3e30", "#3a3028"], id, 26), hair: cab, beard: r(27) < 0.5 ? cab : undefined, build: r(28) < 0.12 ? "stout" : undefined, belt: r(29) < 0.5 ? "#2a1a10" : undefined }); };
/** o caçador: o outro sobrevivente (dia 14). Capuz verde-musgo, capa, barba castanha, arco */
const CACADOR = O({ cara: { olho: 0.84, vao: 1.06, sob: 1.5, sobI: 2.2, nariz: 4, boca: 0.9, rugas: 1, cicatriz: 1, olheira: false, sardas: false, pupila: 0 }, jacket: "#3e4a2e", pants: "#3a3028", boots: "#2a1e14", hat: "hood", cap: "#2e3a24", cloak: "#26301e", hair: "#5a3a1e", beard: "#5a3a1e", belt: "#4a3020", skin: "#e0b088" });
const CAC = 2;
/** os outros sobreviventes que chegam à fortaleza (dia 20): a ferreira e o velho */
const FERREIRA = O({ cara: { olho: 1.0, vao: 0.96, sob: 1.2, sobI: 1.5, nariz: 2, boca: 0.9, rugas: 0, cicatriz: 0, olheira: true, sardas: true, pupila: 1 }, jacket: "#6a3a2a", dress: "#4a3a2e", pants: "#3a3028", boots: "#2a2018", hat: "veil", cap: "#8a7a64", hair: "#7a3a1a", belt: "#2a1a10", skin: "#f0c8a0" });
const VELHO = O({ cara: { olho: 0.8, vao: 1.0, sob: 1.6, sobI: -1.5, nariz: 3, boca: 0.85, rugas: 2, cicatriz: 0, olheira: true, sardas: false, pupila: 0 }, jacket: "#4a4438", pants: "#3a3430", boots: "#2a2420", hat: "hair", hair: "#d8d0c0", beard: "#d8d0c0", beardLong: true, belt: "#5a3a20", build: "stout", skin: "#e8c0a0" });
const FER = 3, VELHO_ID = 4;
const ATRITO = (A: Sc, c: Cx, ex: Partial<B2>) => A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: "Idle_Loop", expr: "stern", arma: ARMA(c.dia), escudo: c.dia >= 5, ...ex });
/** expressão que muda na palavra-chave */
const ex2 = (A: Sc, c: Cx, a: FrontOpts["expr"], b: FrontOpts["expr"]) => (A.t >= c.tk ? b : a);
/** olhar que procura (micro-movimento da cabeça) */
const procura = (A: Sc, k = 0.6) => Math.sin(A.t * 1.3) * k * (0.6 + 0.4 * Math.sin(A.t * 0.37));
/** anda atravessando o quadro no sentido da câmera; para perto do fim */
const atravessa = (A: Sc, c: Cx, ex: Partial<B2> & { corre?: boolean; dist?: number; t?: number } = {}) => { const L = ex.dist ?? (ex.corre ? 7 : 3.2), x0 = c.x - c.dir * L * 0.55, x1 = c.x + c.dir * L * 0.45;
  A.andar(HEROI(c.dia), EU, x0, c.z + 0.3, x1, c.z, ex.t ?? c.t0 - 0.2, { expr: "stern", lookFim: c.dir * 0.4, arma: ARMA(c.dia), escudo: c.dia >= 5, ...ex }); };
/** o caçador ao lado dele */
const cacador = (A: Sc, x: number, z: number, ex: Partial<B2> = {}) => A.b({ o: CACADOR, id: CAC, x, z, clip: "Idle_Loop", expr: "stern", armaE: "bow", ...ex } as B2);
const outros = (A: Sc, c: Cx, k = 1) => { if (c.dia < 14 || c.enq === "rosto" || c.enq === "close") return; cacador(A, c.x - c.dir * 1.6 * k, c.z + 0.9, { giro: c.dir * 0.4 + procura(A, 0.2), look: procura(A, 0.4) }); if (c.dia >= 20 && k > 0.5) { A.b({ o: FERREIRA, id: FER, x: c.x + c.dir * 1.9, z: c.z + 1.6, clip: "Idle_FoldArms_Loop", giro: -c.dir * 0.5, arma: "axe", expr: "stern" }); A.b({ o: VELHO, id: VELHO_ID, x: c.x - c.dir * 3.2, z: c.z + 2.2, clip: "Idle_Loop", giro: c.dir * 0.3, arma: "hammer", expr: "sad" }); } };

// ---------------- zumbis em cena ----------------
/** um zumbi que caminha de (x0,z0) até (x1,z1) a partir de t0 (tempo do filme); chegando, ataca (arranha) ou fica cambaleando */
const zumbi = (A: Sc, id: number, x0: number, z0: number, x1: number, z1: number, t0: number, ex: Partial<B2> & { tipo?: number; corre?: boolean; vel?: number; ataca?: boolean; o?: Outfit } = {}) => {
  const o = ex.o ?? zumbiGen(id, ex.tipo ?? 0), clip = ex.corre ? "Sprint_Loop" : "Zombie_Walk_Fwd_Loop", vk = ex.vel ?? (ex.tipo === 1 ? 0.8 : 1), esc = ex.esc ?? (ex.tipo === 1 ? 1.22 : ex.tipo === 2 ? 0.98 : 0.96 + hash(id) * 0.08), v = velPasso(clip) * vk * esc;
  const L = Math.hypot(x1 - x0, z1 - z0), dur = L / Math.max(0.05, v), u = A.t - t0, k = clamp(u / Math.max(0.01, dur)), dir = Math.atan2(x1 - x0, -(z1 - z0)), base = { y: ex.y, esc, expr: "shout" as const, ...ex, o, id };
  if (u <= 0 || L < 0.05) { A.b({ ...base, x: x0, z: z0, clip: "Zombie_Idle_Loop", giro: ex.giro ?? dir }); return; }
  if (u < dur) { A.b({ ...base, x: lerp(x0, x1, k), z: lerp(z0, z1, k), clip, t: u * vk + hash(id) * 3, loop: true, anda: true, giro: dir }); return; }
  const w = u - dur, ds = duracao("Zombie_Scratch"); if (ex.ataca) A.b({ ...base, x: x1, z: z1, clip: "Zombie_Scratch", t: w % ds, loop: false, giro: dir, clip2: w < 0.25 ? clip : undefined, t2: dur * vk, k2: 1 - w / 0.25 });
  else A.b({ ...base, x: x1, z: z1, clip: "Zombie_Idle_Loop", giro: dir, clip2: w < 0.35 ? clip : undefined, t2: dur * vk, k2: 1 - w / 0.35 }); };
/** zumbi que leva o golpe em tGolpe: tranco, cai, fica caído */
const zumbiCai = (A: Sc, id: number, x: number, z: number, giro: number, tGolpe: number, ex: Partial<B2> & { tipo?: number; antes?: string } = {}) => { const o = zumbiGen(id, ex.tipo ?? 0), m = A.t - tGolpe, esc = ex.tipo === 1 ? 1.22 : 0.96 + hash(id) * 0.08;
  if (m < 0) { A.b({ o, id, x, z, giro, esc, clip: ex.antes ?? "Zombie_Scratch", t: ex.antes ? undefined : (A.t * 0.9 + hash(id) * 2) % duracao("Zombie_Scratch"), loop: !!ex.antes, expr: "shout", ...ex }); return; }
  A.b({ o, id, x, z, giro, esc, clip: m < 0.7 ? "Hit_Knockback" : "Death01", t: m < 0.7 ? m : Math.min(2.37, m - 0.7), loop: false, deitado: m > 1.9 ? 1 : 0, expr: "pained", ...ex }); };
/** corpo caído (morto de verdade): pose final da animação de morte */
const corpo = (A: Sc, id: number, x: number, z: number, giro: number, zumbiK = true) => A.b({ o: zumbiK ? zumbiGen(id) : { ...zumbiGen(id), cara: { morto: true } as any, skin: "#c8b8a0" } as Outfit, id, x, z, giro, clip: "Death01", t: 2.36, loop: false, deitado: 1, expr: "neutral" });
/** horda: n zumbis caminhando juntos na direção (vx, vz), cada um diferente; y = altura do chão (campo abaixo da muralha) */
const horda = (A: Sc, n: number, xa: number, xb: number, za: number, zb: number, vx: number, vz: number, t0: number, seed: number, y = 0, ex: (i: number) => Partial<B2> & { tipo?: number } = () => ({})) => {
  const v = Math.hypot(vx, vz), dir = Math.atan2(vx, -vz);
  for (let i = 0; i < n; i++) { const id = A.fig(seed + i), e = ex(i), x = lerp(xa, xb, hash(id * 1.7)) + vx * (A.t - t0), z = lerp(za, zb, hash(id * 2.9)) + vz * (A.t - t0), tipo = e.tipo ?? 0, esc = tipo === 1 ? 1.22 : 0.95 + hash(id) * 0.1;
    if (v < 0.05) { A.b({ o: zumbiGen(id, tipo), id, x, z, y, esc, clip: hash(id * 5) < 0.5 ? "Zombie_Idle_Loop" : "Zombie_Scratch", t: hash(id * 5) < 0.5 ? undefined : (A.t + hash(id) * 3) % duracao("Zombie_Scratch"), loop: hash(id * 5) < 0.5, giro: dir + (hash(id * 7) - 0.5) * 0.8, expr: "shout", ...e }); continue; }
    const vp = velPasso("Zombie_Walk_Fwd_Loop") * esc; A.b({ o: zumbiGen(id, tipo), id, x, z, y, esc, clip: "Zombie_Walk_Fwd_Loop", t: (A.t - t0) * (v / vp) + hash(id) * 4, loop: true, anda: true, giro: dir + (hash(id * 7) - 0.5) * 0.3, expr: "shout", ...e }); } };
/** multidão ao longe: silhuetas baratas (milhares de mortos) cambaleando, com olhos que brilham à noite */
const massa = (A: Sc, n: number, x0: number, x1: number, z0: number, z1: number, y: number, seed: number, vz = -0.4, olhos = false) => A.fx(z0, (g, c) => { const t = A.t;
  for (let i = 0; i < n; i++) { const h1 = hash(seed + i * 1.37), h2 = hash(seed + i * 2.11), x = lerp(x0, x1, h1) + Math.sin(t * 0.7 + i) * 0.15, z = lerp(z0, z1, h2) + vz * t * 0.2, [sx, sy, s] = P(c, x, y, z); if (s < 0.5) continue;
    const bal = Math.sin(t * 2.1 + i * 1.7) * 0.06 * s, alt = (1.55 + hash(i * 3.3) * 0.3) * s, lg = 0.42 * s; g.save(); g.translate(sx, sy); g.rotate(Math.sin(t * 1.3 + i) * 0.08);
    g.fillStyle = `rgb(${18 + hash(i) * 14 | 0},${18 + hash(i) * 12 | 0},${16 + hash(i) * 10 | 0})`; g.beginPath(); g.ellipse(bal, -alt * 0.62, lg * 0.5, alt * 0.36, 0, 0, 7); g.fill(); g.beginPath(); g.arc(bal * 1.4 + lg * 0.08, -alt * 0.98, lg * 0.24, 0, 7); g.fill();
    g.fillRect(-lg * 0.28, -alt * 0.32, lg * 0.18, alt * 0.32); g.fillRect(lg * 0.1, -alt * 0.32, lg * 0.18, alt * 0.32); g.save(); g.translate(bal, -alt * 0.78); g.rotate(-1.2 + Math.sin(t * 1.7 + i) * 0.2); g.fillRect(0, -lg * 0.07, lg * 0.75, lg * 0.14); g.restore();
    if (olhos) { g.fillStyle = "rgba(255,70,40,0.9)"; g.fillRect(bal * 1.4 - lg * 0.06, -alt * 1.0, Math.max(1, lg * 0.06), Math.max(1, lg * 0.04)); g.fillRect(bal * 1.4 + lg * 0.1, -alt * 1.0, Math.max(1, lg * 0.06), Math.max(1, lg * 0.04)); } g.restore(); } });
/** respingo de sangue no golpe */
const respingo = (A: Sc, x: number, y: number, z: number, t0: number, n = 14, dir = 1) => A.fx(z - 0.08, (g, c) => { const k = A.t - t0; if (k < 0 || k > 0.8) return; const [sx, sy, s] = P(c, x, y, z);
  for (let i = 0; i < n; i++) { const a = -Math.PI * 0.5 + (hash(i + t0) - 0.5) * 2.2 + dir * 0.4, v = s * (0.8 + hash(i * 3 + t0) * 1.6), px = sx + Math.cos(a) * v * k, py = sy + Math.sin(a) * v * k + 5 * s * k * k, r = Math.max(1.2, s * (0.012 + hash(i * 5) * 0.02) * (1 - k));
    g.fillStyle = `rgba(${90 + hash(i) * 40 | 0},6,8,${1 - k})`; g.beginPath(); g.arc(px, py, r, 0, 7); g.fill(); } });
/** rastro do golpe da espada (arco claro) */
const golpe = (A: Sc, x: number, y: number, z: number, t0: number, dir = 1) => A.fx(z - 0.09, (g, c) => { const k = (A.t - t0) / 0.22; if (k < 0 || k > 1) return; const [sx, sy, s] = P(c, x, y, z); g.save(); g.strokeStyle = `rgba(240,236,226,${0.8 * (1 - k)})`; g.lineWidth = Math.max(2, 0.05 * s * (1 - k)); g.lineCap = "round";
  g.beginPath(); g.arc(sx, sy, 0.7 * s, -Math.PI * 0.9 * (dir > 0 ? 1 : -1) + (dir > 0 ? 0 : Math.PI), -Math.PI * 0.9 * (dir > 0 ? 1 : -1) + (dir > 0 ? 0 : Math.PI) + dir * Math.PI * 0.9 * k, dir < 0); g.stroke(); g.restore(); });
/** luta: zumbis chegam um a um pelo lado `lado` e ele derruba cada um com um golpe diferente */
const ATQS = ["Sword_Regular_A", "Sword_Regular_B", "Sword_Attack", "Sword_Regular_C", "Melee_Hook"];
const luta = (A: Sc, c: Cx, n: number, ex: { lado?: number; passo?: number; ini?: number; arma?: Arma; tipo?: (i: number) => number; o?: Outfit; idH?: number; x?: number; z?: number } = {}) => {
  const lado = ex.lado ?? c.dir, passo = ex.passo ?? 1.25, x = ex.x ?? c.x, z = ex.z ?? c.z, ini = ex.ini ?? c.t0 + 0.9, ths: number[] = [];
  for (let i = 0; i < n; i++) { const th = ini + i * passo, id = A.fig(c.seed * 7 + i), zz = z + (i % 2 ? 0.45 : -0.2), xh = x + lado * (0.95 + (i % 2) * 0.1), tipo = ex.tipo?.(i) ?? 0, vp = velPasso("Zombie_Walk_Fwd_Loop") * (tipo === 1 ? 0.8 : 1), L = 4 + i * 1.2;
    ths.push(th); if (A.t < th) zumbi(A, id, xh + lado * L, zz + 0.6, xh, zz, th - L / vp, { tipo, ataca: true }); else zumbiCai(A, id, xh, zz, -lado * Math.PI / 2, th, { tipo }); respingo(A, xh, 1.3, zz, th, 16, lado); golpe(A, x + lado * 0.4, 1.3, z, th - 0.08, lado); }
  const cur = ths.findIndex((th) => A.t >= th - 0.42 && A.t < th + 0.55), o = ex.o ?? HEROI(c.dia), id = ex.idH ?? EU, arma = ex.arma ?? (ARMA(c.dia) ?? "axe");
  if (cur >= 0) { const at = ATQS[(cur + c.seed) % ATQS.length], u = A.t - (ths[cur] - 0.42); A.b({ o, id, x, z, giro: lado * Math.PI / 2, clip: at, t: Math.min(u, duracao(at) - 0.01), loop: false, arma, escudo: !!o.shield, expr: "shout", clip2: "Sword_Idle", t2: A.t, k2: clamp(1 - u / 0.12) }); }
  else A.b({ o, id, x, z, giro: lado * Math.PI / 2, clip: "Sword_Idle", arma, escudo: !!o.shield, expr: A.t > ths[ths.length - 1] + 0.6 ? "nervous" : "stern" }); return ths; };
/** porta esmurrada por fora: a porta pula a cada pancada, poeira cai do batente */
const portaBate = (A: Sc, x: number, z: number, ts: number[]) => A.fx(z, (g, c) => { const ult = ts.filter((t) => A.t >= t).pop(), k = ult === undefined ? 9 : A.t - ult, sh = k < 0.18 ? Math.sin(k * 80) * 0.03 * (1 - k / 0.18) : 0, [ax, ay, s] = P(c, x - 0.6 + sh, 2.2, z), [bx, by] = P(c, x + 0.6 + sh, 0, z);
  g.save(); g.fillStyle = "#3a2618"; g.fillRect(ax, ay, bx - ax, by - ay); g.fillStyle = "rgba(0,0,0,0.35)"; for (let i = 1; i < 5; i++) g.fillRect(ax + (bx - ax) * i / 5, ay, 2, by - ay); g.fillStyle = "#1e1410"; for (const yy of [0.25, 0.7]) g.fillRect(ax - 4, ay + (by - ay) * yy, bx - ax + 8, 0.06 * s);
  g.strokeStyle = INK; g.lineWidth = 3; g.strokeRect(ax, ay, bx - ax, by - ay); g.fillStyle = "rgba(255,170,90,0.35)"; g.fillRect(ax, by - 3, bx - ax, 3); g.restore();
  if (k < 0.9) { for (let i = 0; i < 10; i++) { const kk = k - i * 0.03; if (kk < 0) continue; const [px, py, ps] = P(c, x - 0.6 + hash(i + (ult ?? 0)) * 1.2, 2.2 - 4.9 * kk * kk, z - 0.05); g.fillStyle = `rgba(170,150,130,${0.7 * (1 - k)})`; g.fillRect(px, py, Math.max(1.2, 0.02 * ps), Math.max(1.2, 0.02 * ps)); } } });
/** sombras passando atrás de uma janela iluminada (gemidos lá fora) */
const sombrasJanela = (A: Sc, x: number, y: number, z: number, t0: number, n = 3) => A.fx(z, (g, c) => { const [ax, ay, s] = P(c, x - 0.5, y + 0.45, z), [bx, by] = P(c, x + 0.5, y - 0.45, z); g.save(); g.fillStyle = "#2a3048"; g.fillRect(ax, ay, bx - ax, by - ay); const gr = g.createRadialGradient((ax + bx) / 2, (ay + by) / 2, 2, (ax + bx) / 2, (ay + by) / 2, (bx - ax)); gr.addColorStop(0, "rgba(150,170,220,0.6)"); gr.addColorStop(1, "rgba(150,170,220,0)"); g.fillStyle = gr; g.fillRect(ax, ay, bx - ax, by - ay);
  g.beginPath(); g.rect(ax, ay, bx - ax, by - ay); g.clip(); for (let i = 0; i < n; i++) { const k = ((A.t - t0) * 0.35 + i / n) % 1.4, px = ax - 0.4 * s + k * (bx - ax + 0.8 * s), bal = Math.sin(A.t * 3 + i) * 0.02 * s; g.fillStyle = "#06060a"; g.beginPath(); g.ellipse(px + bal, by - 0.1 * s, 0.13 * s, 0.4 * s, 0.1, 0, 7); g.fill(); g.beginPath(); g.arc(px + bal + 0.03 * s, by - 0.52 * s, 0.09 * s, 0, 7); g.fill(); g.fillRect(px + bal, by - 0.36 * s, 0.3 * s, 0.04 * s); }
  g.restore(); g.strokeStyle = INK; g.lineWidth = 4; g.strokeRect(ax, ay, bx - ax, by - ay); g.beginPath(); g.moveTo((ax + bx) / 2, ay); g.lineTo((ax + bx) / 2, by); g.moveTo(ax, (ay + by) / 2); g.lineTo(bx, (ay + by) / 2); g.stroke(); });
/** mãos e braços de zumbis se debatendo atrás de uma barricada/portão (frente da tela) */
const bracos = (A: Sc, x0: number, x1: number, y: number, z: number, n = 8, seed = 1) => A.fx(z - 0.05, (g, c) => { for (let i = 0; i < n; i++) { const x = lerp(x0, x1, hash(seed + i * 3.1)), ph = A.t * (1.6 + hash(i) * 1.2) + i, [sx, sy, s] = P(c, x, y + 0.15 * Math.sin(ph), z), a = -Math.PI / 2 + Math.sin(ph) * 0.5;
  g.save(); g.translate(sx, sy); g.rotate(a); g.fillStyle = pega(PELE_Z, seed + i, 1); g.strokeStyle = INK; g.lineWidth = Math.max(1.5, 0.02 * s); g.beginPath(); g.rect(0, -0.045 * s, 0.55 * s, 0.09 * s); g.fill(); g.stroke(); g.beginPath(); g.ellipse(0.6 * s, 0, 0.08 * s, 0.07 * s, 0, 0, 7); g.fill(); g.stroke();
  for (let d = -1; d <= 1; d++) { g.beginPath(); g.moveTo(0.66 * s, d * 0.035 * s); g.lineTo(0.76 * s, d * 0.05 * s + Math.sin(ph * 2 + d) * 0.02 * s); g.stroke(); } g.restore(); } });
/** flecha do caçador: voa até o alvo e o derruba */
const flechada = (A: Sc, x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, t0: number) => flecha(A, x0, y0, z0, x1, y1, z1, t0, 0.35);
/** fogueira acesa */
const fogueira = (A: Sc, x: number, z: number, tam = 0.5) => { fogo(A, x, 0.05, z, tam, 3); A.fx(z + 0.02, (g, c) => { const [sx, sy, s] = P(c, x, 0, z); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy - s * 0.2, s * 1.6, "rgba(255,120,40,0.8)", 0.35 + 0.08 * Math.sin(A.t * 9)); g.restore(); }); };
/** fogueira que ainda fumega (dia 13: alguém esteve aqui) */
const brasaFumegando = (A: Sc, x: number, z: number) => { fumaca(A, x, 0.2, z, 0.35, 5, [120, 116, 112]); A.fx(z, (g, c) => { const [sx, sy, s] = P(c, x, 0.05, z); g.save(); g.globalCompositeOperation = "lighter"; for (let i = 0; i < 7; i++) glow(g, sx + (hash(i) - 0.5) * 0.6 * s, sy - hash(i * 3) * 0.05 * s, 0.08 * s, "rgba(255,90,30,0.9)", 0.5 + 0.4 * Math.sin(A.t * 3 + i)); g.restore(); }); };
/** objeto pego do chão: brilho rápido */
const pega2d = (A: Sc, x: number, y: number, z: number, t0: number) => A.fx(z - 0.05, (g, c) => { const k = A.t - t0; if (k < 0 || k > 0.6) return; const [sx, sy, s] = P(c, x, y, z); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy, s * 0.35, "rgba(255,230,170,0.9)", 0.6 * (1 - k / 0.6)); g.restore(); });
/** tábua sendo pregada (bloco 2D que aparece no lugar) */
const tabua2d = (A: Sc, x: number, y: number, z: number, w: number, t0: number, rot = 0) => A.fx(z - 0.01, (g, c) => { const k = A.t - t0; if (k < 0) return; const e = clamp(k / 0.2), [sx, sy, s] = P(c, x, y + (1 - e) * 0.3, z); g.save(); g.globalAlpha = e; g.translate(sx, sy); g.rotate(rot);
  g.fillStyle = "#6a4a2c"; g.fillRect(-w * s / 2, -0.09 * s, w * s, 0.18 * s); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(-w * s / 2, 0.03 * s, w * s, 0.06 * s); g.fillStyle = "#2a2a2a"; for (const k2 of [-0.42, 0.42]) { g.beginPath(); g.arc(k2 * w * s, 0, 0.018 * s, 0, 7); g.fill(); } g.strokeStyle = INK; g.lineWidth = Math.max(1.5, 0.02 * s); g.strokeRect(-w * s / 2, -0.09 * s, w * s, 0.18 * s); g.restore(); });

// ---------------- o catálogo de ações (uma por frase) ----------------
const ACOES: Record<string, (A: Sc, c: Cx) => void> = {
  // "Dia N." — contador grande; ele no lugar do dia, olhando em volta
  dia: (A, c) => { contador(A, c.dia, c.t0 + 0.1, Math.min(2.8, c.t1 - c.t0 + 1.2), VW * 0.5, VH * 0.4); ATRITO(A, c, { giro: Math.PI * 0.85 + procura(A, 0.4), look: procura(A, 0.6), expr: c.dia >= 25 ? "nervous" : "stern" }); outros(A, c, 0.5); corvos(A, A.t); },
  // o título do dia ("O fim do reino.") — cartela sobre a cena
  titulo: (A, c) => { atravessa(A, c, { dist: 2.4, look: procura(A, 0.5) }); outros(A, c, 0.5); },
  anda: (A, c) => { atravessa(A, c, { arma: c.noite ? "torch" : ARMA(c.dia), look: procura(A, 0.4) }); outros(A, c); },
  explora: (A, c) => { atravessa(A, c, { arma: c.noite || /corredor|esconderijo|refugio|cabana|comodo|cripta|despensa/.test(c.set) ? "torch" : ARMA(c.dia), look: procura(A, 0.7), expr: "nervous" });
    if (c.noite || /corredor|esconderijo|cripta/.test(c.set)) A.fx(c.z, (g, cc) => { const [sx, sy, s] = P(cc, c.x, 1.6, c.z); g.save(); g.globalCompositeOperation = "lighter"; glow(g, sx, sy, s * 2.2, "rgba(255,170,80,0.7)", 0.22 + 0.05 * Math.sin(A.t * 13)); g.restore(); }); },
  espreita: (A, c) => { const L = 4, u = A.t - c.t0 + 0.2, v = velPasso("Crouch_Fwd_Loop"), d = Math.min(L, u * v), x = c.x - c.dir * L * 0.5 + c.dir * d;
    if (d < L) A.b({ o: HEROI(c.dia), id: EU, x, z: c.z, clip: "Crouch_Fwd_Loop", t: u, loop: true, anda: true, giro: c.dir * Math.PI / 2, expr: "nervous", arma: ARMA(c.dia), look: procura(A, 0.5) }); else A.b({ o: HEROI(c.dia), id: EU, x, z: c.z, clip: "Crouch_Idle_Loop", giro: c.dir * 1.2, expr: "nervous", arma: ARMA(c.dia), look: procura(A, 0.6) });
    horda(A, 3, c.x + c.dir * 4, c.x + c.dir * 9, c.z + 4, c.z + 8, 0, 0, c.t0, c.seed); },
  corre: (A, c) => { atravessa(A, c, { clip: "Sprint_Loop", corre: true, dist: 10, expr: "fear", arma: ARMA(c.dia) }); for (let i = 0; i < 4; i++) zumbi(A, A.fig(c.seed + i), c.x - c.dir * (9 + i * 1.3), c.z + 0.6 + (i % 2) * 0.8, c.x + c.dir * 6, c.z + 0.4, c.t0 + 0.3 + i * 0.25, { tipo: c.dia >= 19 && i === 0 ? 2 : 0, corre: c.dia >= 19 && i === 0 }); },
  foge: (A, c) => { atravessa(A, c, { clip: "Sprint_Loop", corre: true, dist: 12, expr: "fear" }); horda(A, 9, c.x - c.dir * 16, c.x - c.dir * 8, c.z, c.z + 5, c.dir * 1.0, 0, c.t0, c.seed); massa(A, 40, c.x - 30, c.x + 30, c.z + 14, c.z + 40, 0, c.seed); },
  olha: (A, c) => { ATRITO(A, c, { giro: Math.PI * 0.9 + procura(A, 0.3), look: procura(A, 0.8), expr: ex2(A, c, "stern", "nervous") }); outros(A, c); },
  pensa: (A, c) => { const v0 = c.seed % 5, v = c.enq === "rosto" || c.enq === "close" ? (v0 % 2 ? 3 : 0) : v0, e = ex2(A, c, "stern", c.dia >= 25 ? "nervous" : "sad");
    if (v === 0) ATRITO(A, c, { clip: c.dia >= 5 ? "Sword_Idle" : "Idle_FoldArms_Loop", giro: -0.25 * c.dir + 0.1 * Math.sin(A.t * 0.7), look: procura(A, 0.5), expr: e });
    else if (v === 1) { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.4 * c.dir, expr: e, arma: ARMA(c.dia) }, [["Sitting_Enter", duracao("Sitting_Enter")], ["Sitting_Idle_Loop", 20]], A.em(c.t0 - 1.5)); }
    else if (v === 2) atravessa(A, c, { clip: "Walk_Loop", dist: 2.2, expr: e, look: procura(A, 0.3) });
    else if (v === 3) ATRITO(A, c, { clip: "Idle_FoldArms_Loop", giro: Math.PI * 0.8 + 0.2 * Math.sin(A.t * 0.5), look: procura(A, 0.6), expr: e });
    else ATRITO(A, c, { clip: "Crouch_Idle_Loop", giro: 0.6 * c.dir, look: procura(A, 0.4), expr: e });
    outros(A, c, 0.6); },
  // vista ampla: ele pequeno diante do reino morto (massa de mortos ao longe)
  vista: (A, c) => { ATRITO(A, c, { giro: Math.PI, look: procura(A, 0.4), expr: ex2(A, c, "stern", "sad") }); outros(A, c, 0.5); massa(A, 60, c.x - 60, c.x + 60, c.z + 40, c.z + 120, /colina|adarve/.test(c.set) ? (c.set === "colina" ? -14 : -12) : 0, c.seed, -0.3, c.noite); corvos(A, A.t); },
  susto: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: Math.PI * 0.85, expr: ex2(A, c, "stern", "shock"), arma: ARMA(c.dia), escudo: c.dia >= 5 }, [["Idle_Loop", Math.max(0.05, A.em(c.tk) + 0.05 - A.em(c.t0))], ["Hit_Chest", 0.8], [c.dia >= 2 ? "Sword_Idle" : "Idle_Loop", 9]], A.em(c.t0)); pulsoVermelho(A, c.tk, 1.2, 0.35); },
  // um zumbi vem devagar na direção dele
  zumbiVem: (A, c) => { zumbi(A, A.fig(c.seed), c.x + c.dir * 6, c.z + 3, c.x + c.dir * 1.5, c.z + 0.3, c.t0 - 2.5, { ataca: true, vel: 0.75 }); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 1.3, expr: ex2(A, c, "nervous", "fear"), arma: ARMA(c.dia) }, [["Idle_Loop", Math.max(0.1, A.em(c.tk) - A.em(c.t0))], ["Hit_Chest", 0.7], ["Crouch_Idle_Loop", 9]], A.em(c.t0)); },
  // "ele não estava sozinho": vários saem da névoa
  horda: (A, c) => { horda(A, 8, c.x + c.dir * 3, c.x + c.dir * 14, c.z + 3, c.z + 12, -c.dir * 0.45, -0.25, c.t0 - 1, c.seed); massa(A, 30, c.x - 20, c.x + 30 * c.dir, c.z + 16, c.z + 40, 0, c.seed, -0.3, c.noite);
    A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 1.5, z: c.z, giro: c.dir * 1.2, expr: ex2(A, c, "fear", "shock"), arma: ARMA(c.dia), escudo: c.dia >= 5 }, [["Idle_Loop", Math.max(0.1, A.em(c.tk) - A.em(c.t0))], ["Hit_Chest", 0.6], [c.dia >= 2 ? "Sword_Idle" : "Crouch_Idle_Loop", 9]], A.em(c.t0)); outros(A, c); },
  // de cima da muralha (ou da colina): a horda cobrindo o campo lá embaixo
  hordaLonge: (A, c) => { const y = c.set === "adarve" ? -12 : c.set === "colina" ? -14 : 0; A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: c.set === "adarve" ? "Idle_Rail_Loop" : "Idle_Loop", giro: Math.PI, look: procura(A, 0.4), expr: ex2(A, c, "stern", "fear"), arma: ARMA(c.dia), escudo: c.dia >= 5 });
    if (c.dia >= 14) cacador(A, c.x - c.dir * 1.8, c.z + 0.4, { giro: Math.PI, clip: "Idle_Rail_Loop" }); const z0 = y < 0 ? 40 : 10; horda(A, 14, c.x - 16, c.x + 16, c.z + z0, c.z + z0 + 18, 0, -0.5, c.t0, c.seed, y); massa(A, 220, c.x - 80, c.x + 80, c.z + z0 + 14, c.z + z0 + 150, y, c.seed, -0.5, c.noite); },
  luta: (A, c) => { luta(A, c, Math.max(2, Math.min(5, Math.round((c.t1 - c.t0) / 1.3)))); if (c.dia >= 14) { const ths = luta(A, { ...c, seed: c.seed + 50 }, 2, { lado: -c.dir, o: CACADOR, idH: CAC, arma: "axe", x: c.x - c.dir * 3, z: c.z + 1.2, ini: c.t0 + 1.4, passo: 1.6 }); void ths; } },
  mata: (A, c) => { luta(A, c, 1, { ini: c.tk }); },
  // corredores e cômodos da fortaleza: zumbi escondido pula de uma porta
  emboscada: (A, c) => { const tq = c.tk; zumbi(A, A.fig(c.seed), c.x + c.dir * 3, c.z + 2.5, c.x + c.dir * 1.0, c.z + 0.3, tq - 1.1, { corre: true, vel: 0.9, ataca: true }); if (A.t > tq + 1.2) zumbiCai(A, A.fig(c.seed + 1), c.x + c.dir * 1.0, c.z + 0.3, -c.dir * Math.PI / 2, tq + 1.2);
    A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * Math.PI / 2, expr: ex2(A, c, "nervous", "shout"), arma: ARMA(c.dia), escudo: c.dia >= 5 }, [["Sword_Idle", Math.max(0.1, A.em(tq) - A.em(c.t0))], ["Sword_Block", 0.8], ["Sword_Regular_B", duracao("Sword_Regular_B")], ["Sword_Idle", 9]], A.em(c.t0)); respingo(A, c.x + c.dir * 1.0, 1.3, c.z + 0.3, tq + 1.2, 18, c.dir); },
  recolhe: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 0.9, expr: "stern", arma: null }, [["Idle_Loop", 0.3], ["PickUp_Table", 1.4], ["Interact", 1.1], ["PickUp_Table", 1.4], ["Idle_Loop", 9]], A.em(c.t0)); for (let i = 0; i < 3; i++) pega2d(A, c.x + c.dir * 0.7, 0.8, c.z, c.t0 + 0.9 + i * 1.3); outros(A, c); },
  bau: (A, c) => { const xb = c.x + c.dir * 0.9; bau2d(A, xb, c.z + 0.5, c.t0 + 0.9); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: Math.PI * 0.75 * c.dir, expr: "stern" }, [["Idle_Loop", 0.4], ["Chest_Open", duracao("Chest_Open")], ["PickUp_Table", 1.3], ["Idle_Loop", 9]], A.em(c.t0)); },
  constroi: (A, c) => { const lado = c.dir; A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: lado * 0.9, expr: "stern", arma: "hammer" }, [["PickUp_Table", 1.0], ["Fixing_Kneeling", 2.2], ["Interact", 1.0], ["Fixing_Kneeling", 6]], A.em(c.t0));
    const n = Math.min(6, Math.max(2, Math.round((c.t1 - c.t0) / 0.8))); for (let i = 0; i < n; i++) tabua2d(A, c.x + lado * 1.3, 0.35 + i * 0.3, c.z + 0.5, 1.3, c.t0 + 0.7 + i * ((c.t1 - c.t0) / n), (hash(i + c.seed) - 0.5) * 0.25);
    if (c.dia >= 14) A.seq({ o: CACADOR, id: CAC, x: c.x - lado * 2.2, z: c.z + 0.8, giro: -lado * 0.6, expr: "stern", arma: "hammer" } as any, [["Fixing_Kneeling", 9]], A.em(c.t0)); },
  barricada: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 0.4 + Math.PI * 0.85, expr: "pained" }, [["Push_Loop", 9]], A.em(c.t0)); for (let i = 0; i < 4; i++) tabua2d(A, c.x + c.dir * 0.2, 0.5 + i * 0.42, c.z + 1.2, 1.6, c.t0 + 0.6 + i * 0.6, (hash(i + c.seed) - 0.5) * 0.4);
    if (c.dia >= 14) A.seq({ o: CACADOR, id: CAC, x: c.x - c.dir * 1.3, z: c.z + 0.3, giro: Math.PI * 0.9, expr: "pained" } as any, [["Push_Loop", 9]], A.em(c.t0)); },
  carrega: (A, c) => { atravessa(A, c, { clip: "Walk_Carry_Loop", dist: 4, expr: "pained", arma: null }); if (c.dia >= 14) A.andar(CACADOR, CAC, c.x - c.dir * 4, c.z + 1.4, c.x + c.dir * 0.4, c.z + 1.2, c.t0 + 0.3, { clip: "Walk_Carry_Loop", expr: "pained" }); },
  come: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.3, expr: "sad" }, [["Sitting_Enter", duracao("Sitting_Enter")], ["Consume", duracao("Consume")], ["Sitting_Idle_Loop", 9]], A.em(c.t0)); fogueira(A, c.x + c.dir * 1.2, c.z - 0.4, 0.45);
    if (c.dia >= 14) A.b({ o: CACADOR, id: CAC, x: c.x + c.dir * 2.4, z: c.z + 0.4, clip: "Sitting_Idle_Loop", giro: -c.dir * 0.9, expr: "sad" } as any); },
  descansa: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.35, expr: "sad", arma: ARMA(c.dia) }, [["Sitting_Enter", duracao("Sitting_Enter")], ["Sitting_Idle_Loop", 12]], A.em(c.t0)); fogueira(A, c.x + c.dir * 1.3, c.z - 0.2, 0.4); },
  cansado: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.35, expr: "pained" }, [["Sitting_Enter", duracao("Sitting_Enter")], ["Sitting_Idle_Loop", 12]], A.em(c.t0)); suor(A, c.x + 0.15, 1.05, c.z - 0.1, c.t0 + 1); },
  vigia: (A, c) => { A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: "Idle_Rail_Loop", giro: Math.PI + procura(A, 0.15), look: procura(A, 0.5), expr: ex2(A, c, "stern", "nervous"), arma: ARMA(c.dia) }); if (c.dia >= 14) cacador(A, c.x + c.dir * 2, c.z + 0.3, { giro: Math.PI * 0.95, clip: "Idle_Torch_Loop", arma: "torch" } as any); },
  // à noite: porta esmurrada, poeira, ele de arma na mão
  porta: (A, c) => { const ts: number[] = []; for (let i = 0, t = c.t0 + 0.4; i < 14; i++) { ts.push(t); t += 0.55 + 0.5 * ((i * 7) % 5) / 4; } portaBate(A, c.x + c.dir * 1.6, c.z + 2.6, ts);
    A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.4, z: c.z, giro: Math.PI * 0.85 + c.dir * 0.3, expr: ex2(A, c, "nervous", "fear"), arma: ARMA(c.dia) ?? "torch" }, [["Sword_Idle", Math.max(0.1, A.em(c.tk) - A.em(c.t0))], ["Hit_Chest", 0.5], ["Sword_Idle", 9]], A.em(c.t0)); (A as any).hitsPorta = ts; },
  gemidos: (A, c) => { sombrasJanela(A, c.x + c.dir * 1.4, 1.7, c.z + 2.6, c.t0, 4); ATRITO(A, c, { clip: "Crouch_Idle_Loop", giro: Math.PI * 0.9, look: procura(A, 0.7), expr: "fear", arma: ARMA(c.dia) ?? "torch" }); },
  sangue: (A, c) => { ATRITO(A, c, { giro: Math.PI * 0.95, look: 0.3 * Math.sin(A.t), expr: ex2(A, c, "nervous", "shock"), arma: "torch" }); A.fx(c.z + 1.4, (g, cc) => { const k = clamp((A.t - c.tk + 1.2) / 2.5), [sx, sy, s] = P(cc, c.x + c.dir * 0.9, 1.5, c.z + 1.6); g.save();
    for (let i = 0; i < 5; i++) { const xx = sx + (i - 2) * 0.2 * s + (hash(i) - 0.5) * 0.1 * s, yy = sy + (hash(i * 7) - 0.5) * 0.25 * s, a = 0.75 + 0.2 * hash(i * 3); g.fillStyle = `rgba(${52 + hash(i) * 30 | 0},4,4,${a})`;
      g.beginPath(); g.ellipse(xx, yy, 0.035 * s, 0.05 * s, 0.3, 0, 7); g.fill(); for (let d = -1; d <= 1; d++) { g.beginPath(); g.ellipse(xx + d * 0.022 * s, yy - 0.065 * s, 0.009 * s, 0.022 * s, 0, 0, 7); g.fill(); }
      g.fillRect(xx - 0.006 * s, yy, 0.012 * s, (0.05 + 0.4 * k * hash(i * 3)) * s); } g.restore(); }); },
  corpos: (A, c) => { for (let i = 0; i < 4; i++) corpo(A, A.fig(c.seed + i), c.x + (hash(i + c.seed) - 0.5) * 5, c.z + 1.6 + hash(i * 3 + c.seed) * 3, hash(i * 5) * 6, i % 2 === 0); moscas(A, c.x + 1, 0.5, c.z + 2.4, 10); ATRITO(A, { ...c, x: c.x - c.dir * 1.8 }, { giro: c.dir * 1.0 + Math.PI * 0.2, look: procura(A, 0.4), expr: "sad", arma: "torch" }); },
  forja: (A, c) => { fogueira(A, c.x + c.dir * 1.3, c.z + 0.6, 0.5); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 1.2, expr: "stern", arma: "hammer" }, [["Sword_Regular_A", duracao("Sword_Regular_A")], ["Sword_Regular_B", duracao("Sword_Regular_B")], ["Sword_Regular_A", duracao("Sword_Regular_A")], ["Idle_Loop", 9]], A.em(c.t0));
    for (let k = 0; k < 6; k++) faiscas(A, c.x + c.dir * 0.8, 0.95, c.z, c.t0 + 0.45 + k * 0.75, "255,220,140", 8); if (c.dia >= 20) A.b({ o: FERREIRA, id: FER, x: c.x + c.dir * 2.4, z: c.z + 0.8, clip: "TreeChopping_Loop", giro: -c.dir * 1.2, arma: "hammer", expr: "stern" } as any); },
  // mutantes: o brutamonte enorme e o corredor de olhos vermelhos
  mutante: (A, c) => { zumbi(A, A.fig(c.seed), c.x + c.dir * 8, c.z + 5, c.x + c.dir * 2.0, c.z + 0.8, c.t0 - 1, { tipo: 1, ataca: true }); zumbi(A, A.fig(c.seed + 1), c.x + c.dir * 12, c.z + 2, c.x + c.dir * 1.3, c.z - 0.2, c.tk - 0.6, { tipo: 2, corre: true, ataca: true });
    A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.5, z: c.z, giro: c.dir * 1.3, expr: ex2(A, c, "nervous", "shock"), arma: ARMA(c.dia), escudo: true }, [["Sword_Idle", Math.max(0.1, A.em(c.tk + 0.6) - A.em(c.t0))], ["Sword_Block", 0.8], ["Shield_OneShot", duracao("Shield_OneShot")], ["Sword_Idle", 9]], A.em(c.t0)); outros(A, c); },
  // na muralha: ele e o caçador defendem; flechas e pedras sobre a horda lá embaixo
  defesa: (A, c) => { const y = c.set === "adarve" ? -12 : 0, z0 = y < 0 ? 40 : 4; horda(A, 16, c.x - 14, c.x + 14, c.z + z0, c.z + z0 + 10, 0, 0, c.t0, c.seed, y); massa(A, 200, c.x - 70, c.x + 70, c.z + z0 + 8, c.z + z0 + 120, y, c.seed, -0.3, c.noite);
    A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: Math.PI * 0.9, expr: "shout", arma: ARMA(c.dia) }, [["OverhandThrow", duracao("OverhandThrow")], ["Sword_Idle", 0.5], ["OverhandThrow", duracao("OverhandThrow")], ["Sword_Idle", 0.4], ["OverhandThrow", duracao("OverhandThrow")], ["Sword_Idle", 9]], A.em(c.t0));
    for (let k = 0; k < 3; k++) { const tl = c.t0 + 0.5 + k * (duracao("OverhandThrow") + 0.45); flecha(A, c.x, 1.8, c.z, c.x + (hash(k + c.seed) - 0.5) * 8, y + 1, c.z + z0 + 2 + hash(k * 3) * 3, tl, 0.6); respingo(A, c.x + (hash(k + c.seed) - 0.5) * 8, y + 1.2, c.z + z0 + 3, tl + 0.6, 12); }
    if (c.dia >= 14) { A.b({ o: CACADOR, id: CAC, x: c.x - c.dir * 2.2, z: c.z + 0.2, clip: "Pistol_Aim_Neutral", giro: Math.PI * 0.85, armaE: "bow", arco: (A.t * 0.5) % 1 < 0.7 ? smooth(((A.t * 0.5) % 1) / 0.7) : 0, expr: "stern" } as any);
      for (let k = 0; k < 4; k++) { const tl = Math.floor(A.t * 0.5 - 0.35 - k) / 0.5 + 0.7 / 0.5 * 0.7; void tl; } } saraivada(A, c.dia >= 25 ? 10 : 5, c.seed, 1); },
  // o portão sob ataque: pancadas, poeira, braços entre as tábuas; eles seguram a barricada
  cerco: (A, c) => { bracos(A, c.x - 2, c.x + 2, 1.4, c.z + 2.2, 10, c.seed); poeiraCai(A, c.x - 2.5, c.x + 2.5, c.z + 2.4, 4, c.t0 + 0.3, 6); A.seq({ o: HEROI(c.dia), id: EU, x: c.x - 0.4, z: c.z + 1.0, giro: Math.PI * 0.95, expr: "pained", arma: null }, [["Push_Loop", 12]], A.em(c.t0));
    if (c.dia >= 14) A.seq({ o: CACADOR, id: CAC, x: c.x + 0.8, z: c.z + 1.1, giro: Math.PI * 1.05, expr: "pained" } as any, [["Push_Loop", 12]], A.em(c.t0)); for (let i = 0; i < 4; i++) tabua2d(A, c.x + (hash(i) - 0.5) * 0.6, 0.5 + i * 0.45, c.z + 1.8, 3.2, -1e9, (hash(i + 3) - 0.5) * 0.3); },
  // as defesas cedem: tábuas voam e os zumbis entram
  cede: (A, c) => { destrocos(A, c.x, 1.2, c.z + 3, c.tk, "#6a4426", 22); poeiraCai(A, c.x - 3, c.x + 3, c.z + 3, 5, c.tk, 8); clarao(A, c.tk, 0.2, "200,170,140", 0.3); horda(A, 9, c.x - 3, c.x + 3, c.z + 4, c.z + 12, 0, -1.0, c.tk - 0.6, c.seed);
    A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 1.6, z: c.z - 0.4, giro: c.dir * 0.8 + Math.PI * 0.6, expr: ex2(A, c, "pained", "shock"), arma: ARMA(c.dia), escudo: true }, [["Push_Loop", Math.max(0.1, A.em(c.tk) - A.em(c.t0))], ["Hit_Knockback", duracao("Hit_Knockback")], ["Sword_Idle", 9]], A.em(c.t0)); },
  // depois do ataque: silêncio, corpos, fumaça
  silencio: (A, c) => { for (let i = 0; i < 6; i++) corpo(A, A.fig(c.seed + i), c.x + (hash(i + c.seed) - 0.5) * 8, c.z + 1.5 + hash(i * 3 + c.seed) * 5, hash(i * 5) * 6); ATRITO(A, c, { clip: "Idle_No_Loop", giro: Math.PI * 0.9, look: procura(A, 0.3), expr: "sad" }); fumacaLonge(A, [-10, 12], 40, 0, 2); outros(A, c); },
  // reunião/grupo dentro do salão
  grupo: (A, c) => { ATRITO(A, c, { clip: "Idle_Talking_Loop", giro: c.dir * 0.8, expr: "stern" }); outros(A, c); },
  vitoria: (A, c) => { A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.2, expr: "shout", arma: ARMA(c.dia), escudo: c.dia >= 5 }, [["Idle_Loop", 0.3], ["Yes", duracao("Yes")], ["Sword_Idle", 9]], A.em(c.tk - 0.3)); outros(A, c); },
  // o caçador encontrado (dia 14): ele aparece com o arco apontado, depois abaixa
  encontro: (A, c) => { const tb = c.tk; A.b({ o: CACADOR, id: CAC, x: c.x + c.dir * 2.6, z: c.z + 0.8, clip: A.t < tb + 1.2 ? "Pistol_Aim_Neutral" : "Idle_Loop", giro: -c.dir * Math.PI / 2, armaE: "bow", arco: A.t < tb + 1.2 ? 1 : 0, expr: A.t < tb + 1.2 ? "stern" : "neutral" } as any);
    A.seq({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.4, z: c.z, giro: c.dir * Math.PI / 2, expr: ex2(A, c, "nervous", "stern"), arma: ARMA(c.dia), escudo: true }, [["Sword_Idle", Math.max(0.1, A.em(tb) - A.em(c.t0))], ["Idle_No_Loop", 2], ["Idle_Talking_Loop", 9]], A.em(c.t0)); },
  // a fogueira ainda fumegando e objetos largados
  rastro: (A, c) => { brasaFumegando(A, c.x + c.dir * 1.4, c.z + 1.4); A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 0.9, expr: "nervous", arma: ARMA(c.dia), escudo: true }, [["Crouch_Idle_Loop", 2.2], ["Interact", 1.2], ["Idle_Loop", 9]], A.em(c.t0)); },
  // telhados e janelas: zumbis por toda parte (cidade dos mortos)
  cidade: (A, c) => { horda(A, 10, c.x - 4, c.x + 4, c.z + 4, c.z + 22, 0, 0, c.t0, c.seed); for (let i = 0; i < 4; i++) { const id = A.fig(c.seed + 40 + i); A.b({ o: zumbiGen(id), id, x: (i % 2 ? 1 : -1) * (5.8 + hash(i) * 1), z: c.z + 6 + i * 5, y: 6.2 + (i % 2) * 3, clip: "Zombie_Idle_Loop", giro: (i % 2 ? -1 : 1) * 0.6, expr: "shout", esc: 0.95 }); }
    A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: Math.PI * 0.9, expr: "fear", arma: ARMA(c.dia), escudo: true }, [["Crouch_Idle_Loop", 12]], A.em(c.t0)); },
  // o erro: um zumbi olha para ele e grita — todos viram a cabeça
  alerta: (A, c) => { zumbi(A, A.fig(c.seed), c.x + c.dir * 3.4, c.z + 1.6, c.x + c.dir * 3.4, c.z + 1.6, 1e9, { giro: -c.dir * Math.PI / 2, expr: "shout" }); pulsoVermelho(A, c.tk, 1.6, 0.6); horda(A, 6, c.x - 8, c.x + 10, c.z + 8, c.z + 20, 0, 0, c.t0, c.seed + 5);
    A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * 1.4, expr: ex2(A, c, "nervous", "shock"), arma: ARMA(c.dia), escudo: true }, [["Crouch_Idle_Loop", Math.max(0.1, A.em(c.tk) - A.em(c.t0))], ["Hit_Chest", 0.6], ["Sword_Idle", 9]], A.em(c.t0)); },
  // decisão final: espada levantada, ele parte para cima da horda
  carga: (A, c) => { const u = A.t - c.tk; horda(A, 12, c.x + c.dir * 5, c.x + c.dir * 16, c.z - 1, c.z + 6, -c.dir * 0.7, 0, c.t0, c.seed); if (u < 0) A.seq({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: c.dir * Math.PI / 2, expr: "shout", arma: "sword", escudo: true }, [["Sword_Idle", 0.5], ["Yes", 9]], A.em(c.t0));
    else A.b({ o: HEROI(c.dia), id: EU, x: c.x + c.dir * velPasso("Sprint_Loop") * Math.min(u, 2.4), z: c.z, clip: u < 2.4 ? "Sprint_Loop" : "Sword_Attack", t: u < 2.4 ? u : u - 2.4, loop: u < 2.4, anda: u < 2.4, giro: c.dir * Math.PI / 2, arma: "sword", escudo: true, expr: "shout" }); },
};
// ---------------- ações extras (gancho e momentos únicos) ----------------
Object.assign(ACOES, {
  // ele acorda no chão da aldeia, sem nada
  acorda: (A: Sc, c: Cx) => { const u = A.t - c.t0 - 0.3, D = duracao("LayToIdle"), bs = { o: HEROI(c.dia), id: EU, x: c.x, z: c.z, giro: 0.5, expr: (A.t > c.tk ? "nervous" : "dazed") as FrontOpts["expr"] };
    if (u < D) A.b({ ...bs, clip: "LayToIdle", t: clamp(u, 0, D - 0.001), loop: false }); else A.b({ ...bs, clip: "Idle_Loop", clip2: "LayToIdle", t2: D - 0.001, k2: 1 - clamp((u - D) / 0.4), look: procura(A, 0.6) }); corvos(A, A.t); },
  // um morto se levanta do chão (a morte tocada ao contrário)
  levanta: (A: Sc, c: Cx) => { const id = A.fig(c.seed), u = A.t - (c.tk - 0.6), x = c.x + c.dir * 1.6, z = c.z + 1.2, D = 2.36;
    if (u < D) A.b({ o: zumbiGen(id), id, x, z, giro: -c.dir * 0.8, clip: "Death01", t: clamp(D - u, 0.001, D), loop: false, deitado: u < 0 ? 1 : 0, expr: "shout" });
    else A.b({ o: zumbiGen(id), id, x, z, giro: -c.dir * 0.8, clip: "Zombie_Idle_Loop", expr: "shout" }); A.b({ o: HEROI(c.dia), id: EU, x: c.x - c.dir * 0.8, z: c.z - 0.4, clip: u < 0.6 ? "Idle_Loop" : "Crouch_Idle_Loop", giro: c.dir * 1.2, expr: u < 0.4 ? "nervous" : "fear" }); },
  // "Elas querem você." — o zumbi avança direto para a câmera
  ataca: (A: Sc, c: Cx) => { const id = A.fig(c.seed); zumbi(A, id, c.x, c.z + 4.5, c.x, c.z - 0.3, c.t0 - 0.8, { ataca: true, vel: 1.1 }); horda(A, 6, c.x - 5, c.x + 5, c.z + 7, c.z + 16, 0, -0.5, c.t0, c.seed + 3); pulsoVermelho(A, c.tk, 1.4, 0.5); },
  // close no rosto de um zumbi
  rostoZ: (A: Sc, c: Cx) => { const id = A.fig(c.seed), tipo = c.dia >= 19 ? 2 : 0; A.b({ o: zumbiGen(id, tipo), id, x: c.x, z: c.z, clip: A.t < c.tk ? "Zombie_Idle_Loop" : "Zombie_Scratch", t: A.t < c.tk ? undefined : Math.min(A.t - c.tk, duracao("Zombie_Scratch") - 0.01), loop: A.t < c.tk, giro: Math.PI + 0.25 * Math.sin(A.t * 0.8), look: 0.3 * Math.sin(A.t * 1.7), expr: "shout" });
    if (c.dia >= 29) pulsoVermelho(A, c.tk, 2, 0.4); },
  // cercado: mortos vindo de todos os lados, ele girando com a arma
  cercado: (A: Sc, c: Cx) => { for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2 + 0.3, id = A.fig(c.seed + i), R0 = 8 + hash(i) * 3, R1 = 2.2 + hash(i * 3) * 0.6; zumbi(A, id, c.x + Math.sin(a) * R0, c.z + 2 + Math.cos(a) * R0 * 0.7, c.x + Math.sin(a) * R1, c.z + Math.cos(a) * R1 * 0.7, c.t0 - 2 + hash(i * 5), { tipo: c.dia >= 19 && i === 3 ? 2 : 0 }); }
    A.b({ o: HEROI(c.dia), id: EU, x: c.x, z: c.z, clip: "Sword_Idle", giro: Math.sin(A.t * 0.9) * 2.2, arma: ARMA(c.dia) ?? "axe", escudo: c.dia >= 5, expr: "fear" }); },
});
