// Cena de teste do cenário 2D: a varanda no fim de tarde (a esposa entrega o buquê ao Palheta).
// Mesmos bonecos, gestos e tempos do vídeo do café; só o cenário passou a ser pintado em camadas.
import { Plano, Camera, desenharPlano, desenharChao, chaves, W as LW, H as LH } from "./motor2d.js";
import * as PT from "./pintura.js";
import { desenharBoneco, POSE_PADRAO, CARTAO } from "./boneco.js";
import { PALHETA, ESPOSA } from "./figurinos.js";
import { clamp, lerp, smooth, hash } from "./util.js";

const Wd = { despedida: 10.94, esposa: 11.64, deu: 12.5, buque: 13.06, flores: 13.46 };
const LEG = [["E, na", 10.72], ["despedida,", 10.94], ["a esposa", 11.58], ["do governador", 11.92], ["deu pra ele", 12.5], ["um buquê", 12.94], ["de flores.", 13.36]];

export async function criarCena(canvas, raiz) {
  const g = canvas.getContext("2d");
  const cam = new Camera();
  const modo = "ouro";
  const P = [];
  P.push(new Plano({ x: 40, y: -60, z: 700, larguraM: 1200, alturaM: 520, ppm: 2, pintar: PT.ceu(modo) }));
  P.push(new Plano({ x: 0, y: 0, z: 320, larguraM: 900, alturaM: 90, ppm: 3, pintar: PT.morros("#8f88a8", "#c9a58e", 1.3, 0.8) }));
  P.push(new Plano({ x: -30, y: 0, z: 140, larguraM: 360, alturaM: 26, ppm: 6, pintar: PT.morros("#5e6e4a", "#8a8a5a", 4.1, 0.7) }));
  for (let i = 0; i < 9; i++) P.push(new Plano({ x: -40 + i * 10 + hash(i) * 4, y: 0, z: 38 + hash(i * 3) * 18, larguraM: 9, alturaM: 10, ppm: 40, pintar: PT.arvore(["#24461c", "#335f22", "#4c7f2c", "#7aa83e", "#c9b45a"], i * 17, 1) }));
  P.push(new Plano({ x: -9.5, y: 0, z: 14, larguraM: 7, alturaM: 9, ppm: 70, pintar: PT.palmeira(3) }));
  P.push(new Plano({ x: 10, y: 0, z: 16, larguraM: 7, alturaM: 10, ppm: 70, pintar: PT.palmeira(8) }));
  P.push(new Plano({ x: 0, y: 0, z: 12.2, larguraM: 16, alturaM: 6.2, ppm: 110, pintar: PT.fachada(modo) }));
  P.push(new Plano({ x: -4.6, y: 0.45, z: 11.6, larguraM: 0.9, alturaM: 1.3, ppm: 160, pintar: PT.vaso(["#2f6a22", "#4c8f2e", "#3a7a26"]) }));
  P.push(new Plano({ x: 4.8, y: 0.45, z: 11.6, larguraM: 0.9, alturaM: 1.3, ppm: 160, pintar: PT.vaso(["#2f6a22", "#c0344a", "#4c8f2e"]) }));
  const varanda = new Plano({ x: 0, y: 0, z: 9, larguraM: 15, alturaM: 4.3, ppm: 110, pintar: PT.varanda(modo) });
  const capimFrente = new Plano({ x: 0, y: 0, z: 3.2, larguraM: 9, alturaM: 0.55, ppm: 220, pintar: PT.capim(["#7fb848", "#c8d070", "#5e9a32", "#e8d890"], 5, 260) });
  const capimMeio = new Plano({ x: 0, y: 0, z: 7.6, larguraM: 18, alturaM: 0.4, ppm: 120, pintar: PT.capim(["#6fae3c", "#a6c860", "#4f8a2a"], 9, 420) });
  const texChao = PT.texturaChao("grama");

  const bon = { c: document.createElement("canvas") }; bon.c.width = CARTAO.CW; bon.c.height = CARTAO.CH; bon.g = bon.c.getContext("2d");
  const tint = document.createElement("canvas"); tint.width = CARTAO.CW; tint.height = CARTAO.CH; const tg = tint.getContext("2d");
  // o boneco recebe a luz da cena: multiplica pela cor da luz e devolve o recorte
  function boneco(F, Pz, pos, luz, sombraDx) {
    const r = desenharBoneco(bon.g, F, Pz);
    tg.clearRect(0, 0, tint.width, tint.height); tg.globalCompositeOperation = "source-over"; tg.drawImage(bon.c, 0, 0);
    tg.globalCompositeOperation = "multiply"; tg.fillStyle = luz; tg.fillRect(0, 0, tint.width, tint.height);
    tg.globalCompositeOperation = "destination-in"; tg.drawImage(bon.c, 0, 0); tg.globalCompositeOperation = "source-over";
    const pr = cam.proj(pos[0], pos[1], pos[2]); if (!pr) return r;
    const s = pr.s / CARTAO.PX;
    // sombra no chão (elipse esticada para o lado oposto do sol)
    g.save(); g.fillStyle = "rgba(30,20,40,0.38)"; g.filter = "blur(6px)"; g.beginPath(); g.ellipse(pr.x + sombraDx * pr.s, pr.y, 0.45 * pr.s, 0.09 * pr.s, 0, 0, Math.PI * 2); g.fill(); g.restore();
    g.drawImage(tint, pr.x - CARTAO.OX * s, pr.y - CARTAO.OY * s, CARTAO.CW * s, CARTAO.CH * s);
    return { ...r, s, pr };
  }
  const maoTela = (r, k) => ({ x: r.pr.x + r[k][0] * r.pr.s, y: r.pr.y - r[k][1] * r.pr.s });

  // buquê desenhado (papel, flores, folhas)
  const bq = document.createElement("canvas"); bq.width = 260; bq.height = 340; { const b = bq.getContext("2d");
    b.fillStyle = PT.grad(b, 40, 0, 220, 0, [[0, "#d8ccb4"], [0.5, "#fbf4e4"], [1, "#cfc2a8"]]); b.beginPath(); b.moveTo(30, 120); b.lineTo(230, 120); b.lineTo(140, 335); b.lineTo(120, 335); b.closePath(); b.fill(); b.lineWidth = 7; b.strokeStyle = "#121118"; b.stroke();
    const cores = ["#d8323f", "#f4f0ea", "#f2b8c6", "#f6d04d", "#c2185b", "#ffffff"];
    for (let i = 0; i < 16; i++) { const x = 50 + hash(i) * 160, y = 40 + hash(i * 3) * 90, r = 22 + hash(i * 5) * 10; b.fillStyle = "#3e7a28"; b.beginPath(); b.ellipse(x + 14, y + 20, 14, 7, 0.6, 0, Math.PI * 2); b.fill();
      for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; b.fillStyle = cores[i % 6]; b.beginPath(); b.ellipse(x + Math.cos(a) * r * 0.45, y + Math.sin(a) * r * 0.45, r * 0.5, r * 0.32, a, 0, Math.PI * 2); b.fill(); }
      b.fillStyle = "#e8c64a"; b.beginPath(); b.arc(x, y, r * 0.22, 0, Math.PI * 2); b.fill(); } }

  const camD = chaves({ x: -0.4, y: 2.0, z: -6.5, fov: 40, alvoY: 1.6 }, [
    { t: 10.66, d: 1.3, x: -0.7, y: 1.9, z: -4.8 },
    { t: Wd.esposa - 0.04, d: 0.5, x: -1.6, y: 1.8, z: 6.1, fov: 34, alvoY: 1.8 },
    { t: Wd.deu - 0.04, d: 0.45, x: -1.1, y: 1.55, z: 4.4, fov: 36, alvoY: 1.35 },
    { t: Wd.buque - 0.04, d: 0.5, x: -0.75, y: 1.3, z: 5.9, fov: 30, alvoY: 1.05 },
  ]);
  const leg = document.createElement("div"); leg.id = "legenda"; raiz.appendChild(leg);
  const piscar = (t, s) => (((t + s * 0.7) % (2.6 + hash(s) * 1.2)) < 0.1 ? 1 : 0);

  function quadro(t) {
    Object.assign(cam, camD(t)); cam.x += Math.sin(t * 0.7) * 0.02; cam.y += Math.sin(t * 0.9 + 1) * 0.015;
    const foco = 9.0 - cam.z;
    g.clearRect(0, 0, LW, LH);
    desenharPlano(g, cam, P[0], foco, 0.06);
    desenharChao(g, cam, texChao, "rgba(240,190,140,0.55)", 260, 3);
    const lista = [...P.slice(1), capimMeio].sort((a, b) => b.z - a.z);
    for (const p of lista) desenharPlano(g, cam, p, foco, 0.06);
    // piso de tábuas da varanda em perspectiva (y = 0,45 entre z = 9 e a parede)
    const q = [[-7.5, 9], [7.5, 9], [7.5, 12.2], [-7.5, 12.2]].map(([x, z]) => cam.proj(x, 0.45, z));
    if (q.every(Boolean)) { const gp = g.createLinearGradient(0, q[2].y, 0, q[0].y); gp.addColorStop(0, "#6a4428"); gp.addColorStop(1, "#9a683e"); g.fillStyle = gp; g.beginPath(); q.forEach((v, i) => (i ? g.lineTo(v.x, v.y) : g.moveTo(v.x, v.y))); g.closePath(); g.fill();
      g.strokeStyle = "rgba(40,20,8,0.35)"; g.lineWidth = 2; for (let k = 1; k < 12; k++) { const z = 9 + k * 0.27, a = cam.proj(-7.5, 0.45, z), b = cam.proj(7.5, 0.45, z); g.beginPath(); g.moveTo(a.x, a.y); g.lineTo(b.x, b.y); g.stroke(); } }
    // piso da varanda (quadrilátero em perspectiva) já está na frente do plano da varanda: personagens por cima
    const E = POSE_PADRAO(); E.olhos = "meio"; E.sobr = -0.1; E.boca = "sorriso"; E.dir = 0.35; E.piscar = piscar(t, 6); E.respira = 0.5 + 0.5 * Math.sin(t * 2);
    E.bD = [0.55, -1.4]; E.bE = [-0.2, 0.3];
    if (t > Wd.despedida - 0.1 && t < Wd.esposa + 0.2) { const u = t - Wd.despedida + 0.1; E.bE = [-2.4 + 0.25 * Math.sin(u * 14), -0.4]; }
    if (t > Wd.deu - 0.05) { const u = clamp((t - Wd.deu + 0.05) / 0.3); E.bD = [lerp(0.55, 1.35, u), lerp(-1.4, -0.4, u)]; }
    if (t > Wd.flores) { E.piscadela = 1; E.olhos = "ponto"; }
    const rE = boneco(ESPOSA, E, [-1.8, 0.45, 10.0], "#fff3e4", -0.25);
    desenharPlano(g, cam, varanda, foco, 0.06);
    const Pp = POSE_PADRAO(); Pp.dir = -0.4; Pp.olhos = "ponto"; Pp.sobr = 0.4; Pp.boca = "reta"; Pp.piscar = piscar(t, 7); Pp.bD = [0.2, -0.2]; Pp.bE = [-0.2, 0.2];
    if (t > Wd.deu + 0.15) { const u = clamp((t - Wd.deu - 0.15) / 0.25); Pp.bE = [lerp(-0.2, -1.2, u), lerp(0.2, 0.5, u)]; }
    if (t > Wd.flores) { Pp.sobr = -0.2; Pp.olhos = "meio"; Pp.cab = 0.05; }
    const rP = boneco(PALHETA, Pp, [-0.85, 0, 8.25], "#fff5e8", -0.3);
    // o buquê passa de mão em mão num arco
    const a = maoTela(rE, "maoD"), b = maoTela(rP, "maoE"), u = smooth((t - Wd.deu - 0.05) / 0.38);
    const x = lerp(a.x, b.x, u), y = lerp(a.y, b.y, u) - Math.sin(Math.PI * u) * 60, sc = lerp(rE.s, rP.s, u) * 512 * 0.35 / 340;
    g.drawImage(bq, x - 130 * sc, y - 260 * sc, 260 * sc, 340 * sc);
    desenharPlano(g, cam, capimFrente, foco, 0.06);
    // acabamento: luz quente do sol baixo (canto direito), vinheta, contraste
    const gl = g.createRadialGradient(LW * 0.95, LH * 0.3, 0, LW * 0.95, LH * 0.3, LH * 0.8); gl.addColorStop(0, "rgba(255,190,110,0.28)"); gl.addColorStop(1, "rgba(255,190,110,0)");
    g.globalCompositeOperation = "soft-light"; g.fillStyle = gl; g.fillRect(0, 0, LW, LH); g.globalCompositeOperation = "source-over";
    const vg = g.createRadialGradient(LW / 2, LH / 2, LH * 0.35, LW / 2, LH / 2, LH * 0.75); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(20,10,30,0.45)");
    g.fillStyle = vg; g.fillRect(0, 0, LW, LH);
    let txt = ""; for (const [w, s] of LEG) if (t >= s - 0.02) txt = w; leg.textContent = txt;
  }
  return { quadro };
}
