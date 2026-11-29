// "O provador de veneno" (16:9, ~29,5 s). Salão do castelo pintado em camadas (motor 2D do café), o rei atrás da
// mesa do banquete e o provador na ponta. Cada frase da narração tem a sua ação, e a câmera dá golpes nas palavras.
import { Plano, Camera, desenharPlano, desenharChao, chaves, W, H } from "./motor2d.js";
import * as C from "./castelo.js";
import { desenharBoneco, POSE_PADRAO, CARTAO } from "./boneco.js";
import { REI, PROVADOR } from "./figurinos.js";
import { clamp, lerp, smooth, hash, tremida, easeIn } from "./util.js";
import PALAVRAS from "../som/palavras.json";

export const DURACAO = 29.5;
const T = {}; // primeira vez que cada palavra aparece (sem pontuação, minúscula) → início
PALAVRAS.forEach((p, i) => { const k = p.w.toLowerCase().replace(/[^\wáéíóúâêôãõç]/g, ""); T[k + "#" + (Object.keys(T).filter((x) => x.startsWith(k + "#")).length)] = p.s; });
const w = (k, n = 0) => T[k + "#" + n];

// legenda: 1–2 palavras por vez (palavras curtas andam em dupla)
const LEG = []; for (let i = 0; i < PALAVRAS.length; i++) {
  const a = PALAVRAS[i], b = PALAVRAS[i + 1], limpa = (s) => s.replace(/[:,]/g, "");
  if (b && (a.w.replace(/\W/g, "").length <= 3 || b.w.replace(/\W/g, "").length <= 2) && !/[.:,]$/.test(a.w)) { LEG.push([limpa(a.w + " " + b.w), a.s]); i++; }
  else LEG.push([limpa(a.w), a.s]);
}

// ---------- tempos das ações ----------
const t_provador = w("provador"), t_esse = w("esse"), t_mordida = w("mordida"), t_comia = w("comia"), t_se2 = w("se", 1), t_mal = w("mal"), t_orei2 = w("rei", 2);
const t_vinho = w("vinho"), t_pao = w("pão"), t_sal = w("sal"), t_alguns = w("alguns"), t_mergulhavam = w("mergulhavam"), t_copo = w("copo"), t_denunciava = w("denunciava"), t_veneno2 = w("veneno", 1);
const t_era = w("era", 1), t_narval = w("narval"), t_salario = w("salário"), t_bom = w("bom"), t_dificil = w("difícil"), t_viver = w("viver");
const CORTE_B = 14.45, CORTE_MAR = t_era - 0.12, CORTE_C = t_salario - 0.14;

// ---------- lugares (metros) ----------
const REI_P = [0.4, 0, 10.0], PROV_P = [-1.95, 0, 8.7];
const MESA = { x0: -1.7, x1: 2.9, z0: 9.0, z1: 9.6, y: 0.72 };
const TRAVESSA = [-1.3, MESA.y, 9.2], PAO = [-0.05, MESA.y, 9.3], SAL = [-0.55, MESA.y, 9.12], TACA_REI = [1.0, MESA.y, 9.42], UVAS = [1.9, MESA.y, 9.3], TACA_PROV = [-1.05, MESA.y, 9.08];

export async function criarCena(canvas, raiz) {
  const g = canvas.getContext("2d");
  const cam = new Camera();
  const P = [];
  const PAR = { x: 0, y: 0, z: 14, larguraM: 22, alturaM: 11 };
  P.push(new Plano({ ...PAR, ppm: 60, pintar: C.parede() }));
  for (const x of [-7.2, 7.6]) P.push(new Plano({ x, y: 0, z: 12.6, larguraM: 1.5, alturaM: 7, ppm: 70, pintar: C.coluna() }));
  P.push(new Plano({ x: REI_P[0], y: 0, z: 10.7, larguraM: 1.5, alturaM: 2.4, ppm: 120, pintar: C.trono() }));
  const frente = new Plano({ x: (MESA.x0 + MESA.x1) / 2, y: 0, z: MESA.z0, larguraM: MESA.x1 - MESA.x0, alturaM: MESA.y, ppm: 180, pintar: C.mesaFrente() });
  const colunaFrente = new Plano({ x: -4.6, y: 0, z: 4.2, larguraM: 1.3, alturaM: 7, ppm: 60, pintar: C.coluna() });
  const tochas = C.TOCHAS(PAR.larguraM);
  const texChao = C.texturaLajotas();

  // bonecos: desenha o cartão, tinge com a luz da cena e põe no mundo (com sombra); rot gira o boneco pelos pés
  const bon = { c: document.createElement("canvas") }; bon.c.width = CARTAO.CW; bon.c.height = CARTAO.CH; bon.g = bon.c.getContext("2d");
  const tint = document.createElement("canvas"); tint.width = CARTAO.CW; tint.height = CARTAO.CH; const tg = tint.getContext("2d");
  function boneco(F, Pz, pos, luz, rot = 0) {
    const r = desenharBoneco(bon.g, F, Pz);
    tg.clearRect(0, 0, tint.width, tint.height); tg.globalCompositeOperation = "source-over"; tg.drawImage(bon.c, 0, 0);
    tg.globalCompositeOperation = "multiply"; tg.fillStyle = luz; tg.fillRect(0, 0, tint.width, tint.height);
    tg.globalCompositeOperation = "destination-in"; tg.drawImage(bon.c, 0, 0); tg.globalCompositeOperation = "source-over";
    const pr = cam.proj(pos[0], pos[1], pos[2]); if (!pr) return r;
    const s = pr.s / CARTAO.PX;
    g.save(); g.fillStyle = "rgba(20,12,24,0.42)"; g.filter = "blur(6px)"; g.beginPath(); g.ellipse(pr.x + (rot ? -0.6 * pr.s : 0.15 * pr.s), pr.y, (0.42 + Math.abs(rot) * 0.5) * pr.s, 0.08 * pr.s, 0, 0, Math.PI * 2); g.fill(); g.restore();
    g.save(); g.translate(pr.x, pr.y); g.rotate(rot); g.drawImage(tint, -CARTAO.OX * s, -CARTAO.OY * s, CARTAO.CW * s, CARTAO.CH * s); g.restore();
    return { ...r, s, pr };
  }
  const maoTela = (r, k) => ({ x: r.pr.x + r[k][0] * r.pr.s, y: r.pr.y - r[k][1] * r.pr.s, s: r.pr.s });
  const proj = (p) => cam.proj(p[0], p[1], p[2]);

  // ---------- câmeras (uma por bloco; entre blocos é corte seco) ----------
  const camA = chaves({ x: 0.3, y: 2.3, z: -1.5, fov: 40, alvoY: 1.7 }, [
    { t: 0.05, d: 2.4, x: 0.1, y: 2.1, z: 0.8, fov: 39, alvoY: 1.6 },
    { t: t_provador - 0.06, d: 0.5, x: -1.85, y: 1.4, z: 6.0, fov: 30, alvoY: 1.2 },
    { t: w("antes") - 0.05, d: 0.55, x: -0.55, y: 1.55, z: 4.4, fov: 34, alvoY: 1.15 },
    { t: t_esse - 0.05, d: 0.5, x: -1.45, y: 1.35, z: 6.1, fov: 31, alvoY: 1.1 },
    { t: t_mordida - 0.1, d: 0.45, x: -1.7, y: 1.35, z: 6.9, fov: 27, alvoY: 1.22 },
    { t: w("se") - 0.05, d: 0.55, x: -0.6, y: 1.55, z: 4.6, fov: 34, alvoY: 1.15 },
    { t: t_comia - 0.08, d: 0.5, x: 0.4, y: 1.4, z: 7.3, fov: 29, alvoY: 1.25 },
    { t: t_se2 - 0.05, d: 0.5, x: -1.6, y: 1.35, z: 6.5, fov: 31, alvoY: 1.12 },
    { t: t_mal - 0.05, d: 0.45, x: -1.2, y: 1.6, z: 4.0, fov: 38, alvoY: 0.85 },
    { t: t_orei2 - 0.04, d: 0.45, x: 0.4, y: 1.4, z: 7.2, fov: 29, alvoY: 1.25 },
    { t: w("morte") - 0.05, d: 0.6, x: 0.45, y: 1.4, z: 7.7, fov: 27, alvoY: 1.27 },
  ]);
  const camB = chaves({ x: -1.6, y: 1.4, z: 5.6, fov: 33, alvoY: 1.18 }, [
    { t: CORTE_B, d: 1.0, x: -1.7, y: 1.38, z: 6.0, fov: 31 },
    { t: w("comida") - 0.05, d: 0.5, x: -1.75, y: 1.38, z: 6.6, fov: 29, alvoY: 1.2 },
    { t: t_vinho - 0.12, d: 0.4, x: -1.55, y: 1.38, z: 7.0, fov: 27, alvoY: 1.27 },
    { t: t_pao - 0.1, d: 0.4, x: -1.8, y: 1.38, z: 7.1, fov: 27, alvoY: 1.27 },
    { t: t_sal - 0.1, d: 0.4, x: -1.62, y: 1.38, z: 7.35, fov: 25, alvoY: 1.3 },
    { t: t_alguns - 0.08, d: 0.55, x: 0.65, y: 1.45, z: 6.4, fov: 32, alvoY: 1.1 },
    { t: w("chifre") - 0.08, d: 0.5, x: 0.8, y: 1.25, z: 7.4, fov: 28, alvoY: 1.0 },
    { t: w("achando") - 0.06, d: 0.5, x: 0.55, y: 1.38, z: 7.1, fov: 30, alvoY: 1.15 },
    { t: t_veneno2 - 0.08, d: 0.45, x: 0.95, y: 1.15, z: 7.95, fov: 25, alvoY: 0.95 },
  ]);
  const camC = chaves({ x: -0.7, y: 1.7, z: 3.4, fov: 37, alvoY: 1.15 }, [
    { t: CORTE_C, d: 0.9, x: -0.65, y: 1.65, z: 3.8, fov: 37 },
    { t: t_bom - 0.06, d: 0.45, x: -1.6, y: 1.38, z: 6.3, fov: 30, alvoY: 1.18 },
    { t: t_dificil - 0.08, d: 0.5, x: -1.25, y: 1.45, z: 5.6, fov: 32, alvoY: 1.05 },
    { t: t_viver - 0.08, d: 0.45, x: -1.88, y: 1.38, z: 7.05, fov: 25, alvoY: 1.27 },
    { t: t_viver + 1.2, d: 2.5, x: -1.9, y: 1.38, z: 7.35, fov: 24, alvoY: 1.28, lin: true },
  ]);
  const IMPACTOS = [[t_mal + 0.42, 16], [t_copo + 0.1, 5], [t_veneno2, 7], [CORTE_C + 0.55, 6]];

  const leg = document.createElement("div"); leg.id = "legenda"; raiz.appendChild(leg);
  const piscar = (t, s) => (((t + s * 0.7) % (2.6 + hash(s) * 1.2)) < 0.1 ? 1 : 0);
  const sobe = (t, t0, d = 0.25) => smooth((t - t0) / d);                 // 0→1
  const janela = (t, a, b, d = 0.22) => Math.min(sobe(t, a, d), 1 - sobe(t, b - d, d));

  // ---------- o salão ----------
  function salao(t, bloco) {
    desenharChao(g, cam, texChao, "rgba(40,30,45,0.0)", 14.2, 1.6);
    // tapete vermelho até o trono
    const tp = [[-0.45, 2], [1.25, 2], [1.25, 10.6], [-0.45, 10.6]].map(([x, z]) => cam.proj(x, 0.004, z));
    if (tp.every(Boolean)) { g.fillStyle = "#7e1a26"; g.beginPath(); tp.forEach((v, i) => (i ? g.lineTo(v.x, v.y) : g.moveTo(v.x, v.y))); g.closePath(); g.fill(); g.strokeStyle = "#d9a83a"; g.lineWidth = 4; g.stroke(); }
    const foco = (bloco === "B" && t > t_alguns - 0.1) || (bloco === "A" && t > t_comia - 0.1 && t < t_se2) || (bloco === "A" && t > t_orei2) ? REI_P[2] - cam.z : PROV_P[2] - cam.z;
    for (const p of P) { desenharPlano(g, cam, p, foco, 0.09); if (p === P[0]) chamas(t); }

    // ----- o rei -----
    const K = POSE_PADRAO(); K.dir = -0.25; K.olhos = "ponto"; K.sobr = 0.25; K.boca = "reta"; K.piscar = piscar(t, 3); K.respira = 0.5 + 0.5 * Math.sin(t * 1.8);
    K.bD = [0.35, -0.3]; K.bE = [-0.35, 0.3]; K.cab = Math.sin(t * 0.9) * 0.02;
    let reiCoxa = 0, reiChifre = false;
    if (bloco === "A") {
      if (t > w("antes") && t < t_esse + 0.3) { const u = janela(t, w("antes"), t_esse + 0.3, 0.3); K.bD = [lerp(0.35, 1.25, u), lerp(-0.3, 0.25, u)]; K.dir = 0.1; }
      if (t > t_esse - 0.1 && t < t_comia) { K.dir = -0.5; K.sobr = 0.45; }                  // olha o provador
      if (t > t_comia - 0.3 && t < t_se2) { reiCoxa = 1; K.gestoD = "boca"; K.gD = janela(t, t_comia - 0.3, t_se2 - 0.05, 0.25) * (0.75 + 0.25 * Math.sin((t - t_comia) * 9)); K.olhos = "feliz"; K.boca = "sorriso"; K.dir = 0.05; K.fala = t > t_comia ? 0.3 + 0.3 * Math.sin(t * 16) : 0; }
      if (t > t_orei2 - 0.05) { const u = sobe(t, t_orei2 - 0.05, 0.12); K.olhos = "choque"; K.sobr = -0.5; K.boca = "aberta"; K.gestoE = "boca"; K.gE = u; K.dir = -0.55; K.incl = 0.12 * u; K.cab = -0.06 * u; }
    }
    if (bloco === "B") { K.dir = -0.45; K.sobr = 0.4; if (t > t_alguns - 0.1) { reiChifre = true; K.dir = 0.35; K.sobr = 0.5; K.bD = [1.75, 0.55]; K.bE = [-0.3, 0.2]; } if (t > t_denunciava) { K.olhos = "meio"; K.sobr = 0.7; } }
    if (bloco === "C") {
      K.dir = -0.5; K.sobr = 0.1; K.boca = "sorriso";
      const u = janela(t, CORTE_C, CORTE_C + 0.8, 0.22); K.bE = [lerp(-0.35, -2.2, u), lerp(0.3, -0.2, u)];
      if (t > t_dificil) { K.sobr = 0.55; K.boca = "reta"; K.olhos = "meio"; }
    }
    const rK = boneco(REI, K, REI_P, "#fff0dc");
    if (reiCoxa) { const m = maoTela(rK, "maoD"); C.coxa(g, m.x, m.y, m.s, -2.3); }

    // chifre de unicórnio: da mão do rei até a taça (mergulha no "copo")
    if (reiChifre) {
      const m = maoTela(rK, "maoD"), cp = proj([TACA_REI[0], TACA_REI[1] + 0.2, TACA_REI[2]]);
      const cima = { x: m.x + 0.06 * m.s, y: m.y - 0.55 * m.s };
      const u = smooth((t - t_mergulhavam) / 0.9), dip = sobe(t, t_copo - 0.15, 0.3) * 0.08 * cp.s;
      const ponta = { x: lerp(cima.x, cp.x, u), y: lerp(cima.y, cp.y + dip, u) };
      C.chifre(g, m.x, m.y + 0.03 * m.s, ponta.x, ponta.y, m.s);
      if (t > t_denunciava - 0.2) for (let k = 0; k < 6; k++) { const a = t * 3 + k, r = (0.08 + 0.05 * Math.sin(t * 5 + k)) * cp.s; estrelinha(cp.x + Math.cos(a) * r, cp.y - 0.05 * cp.s + Math.sin(a) * r * 0.5, 0.018 * cp.s * (0.6 + 0.4 * Math.sin(t * 9 + k))); }
    }

    // ----- tampo da mesa e o que está nela -----
    const q = [[MESA.x0, MESA.z0], [MESA.x1, MESA.z0], [MESA.x1, MESA.z1], [MESA.x0, MESA.z1]].map(([x, z]) => cam.proj(x, MESA.y, z));
    if (q.every(Boolean)) { const gp = g.createLinearGradient(0, q[2].y, 0, q[0].y); gp.addColorStop(0, "#d8cebe"); gp.addColorStop(1, "#f4ecdf"); g.fillStyle = gp; g.beginPath(); q.forEach((v, i) => (i ? g.lineTo(v.x, v.y) : g.moveTo(v.x, v.y))); g.closePath(); g.fill(); }
    const it = (p) => proj(p);
    let a;
    // o provador pega uma coxa da travessa
    const pegou = bloco === "A" && t > t_esse + 0.42 && t < t_mal;
    if ((a = it(TRAVESSA))) C.travessa(g, a.x, a.y, a.s, bloco === "A" && t > t_esse + 0.42 ? 2 : bloco === "C" ? 2 : 3);
    if ((a = it(PAO)) && !(bloco === "B" && t > t_pao - 0.3 && t < t_alguns)) C.pao(g, a.x, a.y, a.s);
    if ((a = it(SAL)) && !(bloco === "B" && t > t_sal - 0.3 && t < t_alguns)) C.saleiro(g, a.x, a.y, a.s);
    if ((a = it(UVAS))) C.uvas(g, a.x, a.y, a.s);
    const verde = bloco === "B" ? sobe(t, t_veneno2 - 0.1, 0.35) : 0;
    if ((a = it(TACA_REI))) C.taca(g, a.x, a.y, a.s, verde > 0.5 ? "#4ab83a" : "#6a0e2a", verde);
    if (verde > 0) { a = it(TACA_REI); for (let k = 0; k < 7; k++) { const ph = ((t * 0.9 + hash(k)) % 1), bx = a.x + (hash(k * 3) - 0.5) * 0.1 * a.s, by = a.y - (0.23 + ph * 0.25) * a.s; g.globalAlpha = verde * (1 - ph); g.fillStyle = "#8af07a"; g.beginPath(); g.arc(bx, by, 0.012 * a.s, 0, Math.PI * 2); g.fill(); g.strokeStyle = "#121118"; g.lineWidth = 2; g.stroke(); g.globalAlpha = 1; } }
    if ((a = it(TACA_PROV)) && !(bloco === "B" && t > t_vinho - 0.35 && t < t_alguns)) C.taca(g, a.x, a.y, a.s * 0.85, "#6a0e2a");
    desenharPlano(g, cam, frente, foco, 0.09);

    // ----- o provador -----
    const V = POSE_PADRAO(); V.dir = 0.45; V.olhos = "ponto"; V.sobr = -0.25; V.boca = "reta"; V.piscar = piscar(t, 8); V.respira = 0.5 + 0.5 * Math.sin(t * 2.4);
    V.bD = [0.3, -0.2]; V.bE = [-0.25, 0.2]; V.cab = Math.sin(t * 1.3) * 0.02;
    let rot = 0, naMao = null, mordida = 0;
    if (bloco === "A") {
      if (t < t_provador + 0.2) { V.dir = 0.2; }
      if (t > t_provador - 0.05 && t < w("antes")) { V.dir = 0; V.sobr = -0.55; V.suor = sobe(t, t_provador + 0.1, 0.3); V.olhos = "ponto"; V.gestoE = "queixo"; V.gE = janela(t, t_provador + 0.2, w("antes"), 0.25) * 0.6; }
      if (t > t_esse - 0.05 && t < t_mal) {
        const reach = janela(t, t_esse - 0.05, t_esse + 0.62, 0.3); V.bD = [lerp(0.3, 1.5, reach), lerp(-0.2, 0.1, reach)];
        if (t > t_esse + 0.42) { naMao = "coxa"; V.gestoD = "boca"; V.gD = sobe(t, t_esse + 0.55, 0.4) * (t > t_mordida + 0.2 ? 0.75 + 0.25 * Math.sin((t - t_mordida) * 11) : 1); }
        mordida = sobe(t, t_mordida, 0.08);
        if (t > t_mordida) { V.fala = 0.25 + 0.25 * Math.sin(t * 15); V.olhos = "meio"; V.sobr = 0.1; }
        if (t > w("tranquilo") - 0.2) { V.olhos = "ponto"; V.sobr = 0; V.boca = "sorriso"; V.fala = 0; }
      }
      if (t > t_se2 - 0.05) {
        naMao = t < t_se2 + 0.3 ? "coxa" : null; mordida = 1;
        const u = sobe(t, t_se2 + 0.25, 0.25); V.gestoD = "queixo"; V.gD = u; V.gestoE = "queixo"; V.gE = u;
        V.olhos = t > t_se2 + 0.3 ? "espiral" : "choque"; V.sobr = -0.6; V.boca = "aberta"; V.suor = 1; V.dir = 0.1;
        V.quadril = Math.sin(t * 40) * 4 * u;
        if (t > t_mal) { const f = clamp((t - t_mal) / 0.42); rot = -1.52 * easeIn(f) + (f >= 1 ? Math.sin((t - t_mal - 0.42) * 20) * 0.05 * Math.exp(-(t - t_mal - 0.42) * 6) : 0); V.boca = "grito"; }
      }
    }
    if (bloco === "B") {
      V.dir = 0.15; V.sobr = -0.2;
      if (t < t_vinho - 0.35) { V.bE = [lerp(-0.25, -1.1, janela(t, CORTE_B + 0.1, t_vinho - 0.3, 0.2)), 0.5]; V.olhos = t > w("comida") ? "meio" : "ponto"; V.boca = "reta"; V.dir = 0.05; }
      const itens = [["taca", t_vinho - 0.35, t_pao - 0.28], ["pao", t_pao - 0.28, t_sal - 0.3], ["sal", t_sal - 0.3, t_alguns - 0.1]];
      for (const [nome, a0, a1] of itens) if (t > a0 && t < a1) { naMao = nome; V.gestoD = "boca"; V.gD = janela(t, a0, a1, 0.2) * (t > a0 + 0.3 ? 0.85 + 0.15 * Math.sin((t - a0) * 14) : 1); V.olhos = "meio"; V.fala = t > a0 + 0.25 ? 0.2 + 0.2 * Math.sin(t * 15) : 0; }
      if (t > t_alguns - 0.1) { V.dir = 0.6; V.sobr = -0.4; V.suor = 0.8; }
    }
    if (bloco === "C") {
      V.dir = 0.5; V.sobr = 0;
      const pega = t > CORTE_C + 0.62;
      if (pega) { naMao = "saco"; V.bD = [lerp(1.4, 0.9, sobe(t, CORTE_C + 0.7, 0.4)), -0.6]; }
      else V.bD = [lerp(0.3, 1.4, sobe(t, CORTE_C + 0.25, 0.2)), 0];
      if (t > t_bom - 0.1) { V.olhos = "feliz"; V.boca = "riso"; V.dir = 0.1; V.sobr = -0.1; }
      if (t > t_dificil - 0.05) { V.olhos = "ponto"; V.boca = "triste"; V.sobr = -0.6; V.dir = 0.55; V.suor = sobe(t, t_dificil, 0.3); }
      if (t > t_viver - 0.05) { V.olhos = "choque"; V.dir = 0.0; V.boca = "reta"; V.quadril = Math.sin(t * 34) * 2; V.suor = 1; V.sobr = -0.7; V.cab = Math.sin(t * 30) * 0.015; }
    }
    const rV = boneco(PROVADOR, V, PROV_P, "#fff3e4", rot);
    if (rV.pr && rot === 0) {
      const m = maoTela(rV, "maoD");
      if (naMao === "coxa") C.coxa(g, m.x, m.y, m.s, -2.6 + V.gD * 0.6, mordida);
      if (naMao === "taca") C.taca(g, m.x, m.y + 0.09 * m.s, m.s * 0.85, "#6a0e2a");
      if (naMao === "pao") C.pao(g, m.x + 0.02 * m.s, m.y + 0.03 * m.s, m.s * 0.85);
      if (naMao === "sal") C.saleiro(g, m.x, m.y + 0.04 * m.s, m.s);
      if (naMao === "saco") C.sacoMoedas(g, m.x, m.y + 0.03 * m.s, m.s);
    }
    // a coxa cai no chão quando ele leva as mãos ao pescoço
    if (bloco === "A" && t > t_se2 + 0.3 && t < CORTE_B) {
      const u = clamp((t - t_se2 - 0.3) / 0.4), p0 = cam.proj(PROV_P[0] + 0.45, 1.05 - 1.0 * u * u, PROV_P[2] - 0.15);
      if (p0) C.coxa(g, p0.x, p0.y, p0.s, -2.6 + u * 4, 1);
    }
    // o saco de moedas voa do rei para o provador
    if (bloco === "C" && t > CORTE_C + 0.25 && t < CORTE_C + 0.65) {
      const u = (t - CORTE_C - 0.25) / 0.4, x = lerp(REI_P[0] - 0.5, PROV_P[0] + 0.55, u), y = lerp(1.0, 0.75, u) + Math.sin(Math.PI * u) * 0.55, z = lerp(REI_P[2] - 0.2, PROV_P[2] + 0.1, u);
      const p0 = cam.proj(x, y, z); if (p0) C.sacoMoedas(g, p0.x, p0.y, p0.s);
    }
    desenharPlano(g, cam, colunaFrente, foco, 0.09);
    acabamento(t);
  }

  function chamas(t) {
    for (const [x, y] of tochas) {
      const p = cam.proj(x, y, PAR.z - 0.05); if (!p) continue;
      const fl = 0.85 + 0.15 * Math.sin(t * 17 + x) * Math.sin(t * 11 + x * 3), s = p.s;
      const gl = g.createRadialGradient(p.x, p.y - 0.15 * s, 0, p.x, p.y - 0.15 * s, 0.9 * s * fl); gl.addColorStop(0, "rgba(255,200,110,0.45)"); gl.addColorStop(1, "rgba(255,160,80,0)");
      g.fillStyle = gl; g.fillRect(p.x - s, p.y - 1.1 * s, 2 * s, 2 * s);
      for (const [c, k] of [["#ff8a2a", 1], ["#ffd25a", 0.62], ["#fff4c0", 0.3]]) {
        const hh = 0.32 * s * fl * k, ww = 0.1 * s * k;
        g.fillStyle = c; g.beginPath(); g.moveTo(p.x - ww, p.y); g.quadraticCurveTo(p.x - ww, p.y - hh * 0.6, p.x + Math.sin(t * 9 + x) * ww * 0.5, p.y - hh); g.quadraticCurveTo(p.x + ww, p.y - hh * 0.6, p.x + ww, p.y); g.closePath(); g.fill();
      }
    }
  }
  function estrelinha(x, y, r) { g.fillStyle = "#fff6c0"; g.beginPath(); for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2, rr = i % 2 ? r * 0.35 : r; g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } g.closePath(); g.fill(); }

  function acabamento(t) {
    // raios de luz das janelas (da esquerda), luz quente das tochas, vinheta
    g.save(); g.globalCompositeOperation = "screen";
    const rg = g.createLinearGradient(W * 0.1, 0, W * 0.6, H); rg.addColorStop(0, "rgba(255,230,180,0.16)"); rg.addColorStop(1, "rgba(255,230,180,0)");
    g.fillStyle = rg; g.beginPath(); g.moveTo(W * 0.12, 0); g.lineTo(W * 0.34, 0); g.lineTo(W * 0.72, H); g.lineTo(W * 0.36, H); g.closePath(); g.fill();
    for (let i = 0; i < 26; i++) { const x = (hash(i) * W * 0.5 + W * 0.15 + t * 8 * (hash(i * 3) - 0.5)) % W, y = (hash(i * 7) * H + t * 12 * hash(i * 5)) % H; g.fillStyle = `rgba(255,240,210,${0.25 * hash(i * 9)})`; g.beginPath(); g.arc(x, y, 1.5 + hash(i) * 2, 0, Math.PI * 2); g.fill(); }
    g.restore();
    const gl = g.createRadialGradient(W * 0.15, H * 0.2, 0, W * 0.15, H * 0.2, W * 0.8); gl.addColorStop(0, "rgba(255,200,130,0.22)"); gl.addColorStop(1, "rgba(255,200,130,0)");
    g.globalCompositeOperation = "soft-light"; g.fillStyle = gl; g.fillRect(0, 0, W, H); g.globalCompositeOperation = "source-over";
    const vg = g.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, W * 0.62); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(16,8,24,0.55)");
    g.fillStyle = vg; g.fillRect(0, 0, W, H);
  }

  // ---------- o mar gelado com o narval ----------
  function mar(t) {
    const u = (t - CORTE_MAR) / (CORTE_C - CORTE_MAR), z = 1 + 0.08 * u + (t > t_narval - 0.05 ? 0.12 * smooth((t - t_narval + 0.05) / 0.35) : 0);
    g.save(); g.translate(W / 2, H / 2); g.scale(z, z); g.translate(-W / 2 - u * 40, -H / 2);
    const ceu = g.createLinearGradient(0, 0, 0, H * 0.45); ceu.addColorStop(0, "#5a8ad0"); ceu.addColorStop(1, "#dcecf6"); g.fillStyle = ceu; g.fillRect(-100, -100, W + 200, H * 0.45 + 100);
    g.fillStyle = "#f4f8fb"; for (let i = 0; i < 5; i++) { const x = -60 + i * 470 + hash(i) * 120; g.beginPath(); g.moveTo(x, H * 0.45); g.lineTo(x + 60, H * 0.45 - 40 - hash(i * 3) * 50); g.lineTo(x + 260, H * 0.45 - 30 - hash(i * 5) * 40); g.lineTo(x + 330, H * 0.45); g.closePath(); g.fill(); g.strokeStyle = "#121118"; g.lineWidth = 4; g.stroke(); }
    const agua = g.createLinearGradient(0, H * 0.45, 0, H); agua.addColorStop(0, "#2e6aa6"); agua.addColorStop(1, "#0e2a52"); g.fillStyle = agua; g.fillRect(-100, H * 0.45, W + 200, H * 0.6);
    for (let k = 0; k < 9; k++) { const y = H * 0.48 + k * k * 9 + k * 12; g.strokeStyle = `rgba(200,230,255,${0.12 + k * 0.03})`; g.lineWidth = 2 + k; g.beginPath(); for (let x = -100; x < W + 100; x += 20) g.lineTo(x, y + Math.sin(x * 0.01 + t * 2 + k) * (3 + k)); g.stroke(); }
    // narval: corpo cinza pintado, nadando da esquerda para a direita, dente longo em espiral
    const nx = lerp(W * 0.22, W * 0.62, smooth(u * 1.1)), ny = H * 0.68 + Math.sin(t * 3) * 12, ang = Math.sin(t * 3 + 1) * 0.05;
    g.save(); g.translate(nx, ny); g.rotate(ang);
    g.fillStyle = "rgba(0,0,0,0.25)"; g.beginPath(); g.ellipse(0, 70, 280, 30, 0, 0, Math.PI * 2); g.fill();
    const cg = g.createLinearGradient(0, -90, 0, 90); cg.addColorStop(0, "#8a96a4"); cg.addColorStop(0.6, "#c8d0d8"); cg.addColorStop(1, "#eef2f5"); g.fillStyle = cg;
    g.beginPath(); g.moveTo(170, 0); g.bezierCurveTo(170, -90, -120, -95, -230, -20); g.quadraticCurveTo(-300, -70, -330, -60); g.quadraticCurveTo(-300, 0, -330, 60); g.quadraticCurveTo(-300, 70, -230, 20); g.bezierCurveTo(-120, 90, 170, 85, 170, 0); g.closePath(); g.fill(); g.lineWidth = 10; g.strokeStyle = "#121118"; g.stroke();
    g.fillStyle = "rgba(60,70,90,0.45)"; for (let i = 0; i < 40; i++) { g.beginPath(); g.ellipse(-200 + hash(i) * 340, -60 + hash(i * 3) * 70, 8 + hash(i * 5) * 9, 5 + hash(i * 7) * 5, 0, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = "#121118"; g.beginPath(); g.arc(110, -8, 11, 0, Math.PI * 2); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(106, -12, 4, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "#121118"; g.lineWidth = 6; g.beginPath(); g.arc(150, 20, 18, 0.2, 1.2); g.stroke();
    g.fillStyle = "#9aa6b4"; g.beginPath(); g.ellipse(20, 55, 60, 22, 0.5, 0, Math.PI * 2); g.fill(); g.lineWidth = 7; g.stroke();
    C.chifre(g, 165, -15, 620, -110, 780);
    g.restore();
    g.restore();
    const vg = g.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, W * 0.62); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(8,16,30,0.5)"); g.fillStyle = vg; g.fillRect(0, 0, W, H);
  }

  function quadro(t) {
    g.clearRect(0, 0, W, H);
    if (t >= CORTE_MAR && t < CORTE_C) mar(t);
    else {
      const bloco = t < CORTE_B ? "A" : t < CORTE_MAR ? "B" : "C";
      Object.assign(cam, (bloco === "A" ? camA : bloco === "B" ? camB : camC)(t));
      cam.x += Math.sin(t * 0.7) * 0.015; cam.y += Math.sin(t * 0.9 + 1) * 0.01;
      const [sx, sy] = tremida(t, IMPACTOS); cam.ox = sx; cam.oy = sy;
      salao(t, bloco);
    }
    let txt = ""; for (const [p, s] of LEG) if (t >= s - 0.02) txt = p; leg.textContent = t > PALAVRAS[PALAVRAS.length - 1].e + 0.6 ? "" : txt;
  }
  return { quadro };
}
