// Montagem do vídeo de 30 s: camadas repintadas pela IA + câmera, paralaxe, efeitos, legenda e granulação.
import { canvas, rng, lerp, clamp, smooth, easeIO, ink, shape } from "./util.js";
import { captor, arbusto, raios } from "./cenarios.js";
import LEG from "./legendas.js";

const W = 1080, H = 1920;
export const DUR = 30.5;
const CORTES = [0, 4.25, 7.2, 9.5, 12.0, 14.4, 16.9, 19.6, 24.0, 27.6, DUR];

function carregar(src) {
  return new Promise((ok, erro) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => erro(new Error(src)); i.src = src; });
}

export async function criarCena(cv) {
  const ctx = cv.getContext("2d");
  const nomes = ["bg_sol", "bg_flo", "bg_chao", "bg_rio", "tr_rio", "bg_plan", "bg_forte", "c1_a", "c1_b", "c2_a", "c2_b", "c2_c",
    "c5_a", "c5_b", "c6_a", "c6_b", "c7_a", "c7_b", "c8_a", "c8_b", "c8_c", "c10_a", "c10_b"];
  for (let k = 0; k < 28; k++) nomes.push(`c3_${k}`);
  for (let k = 0; k < 30; k++) nomes.push(`c4_${k}`);
  const I = {};
  await Promise.all(nomes.map(async (n) => { I[n] = await carregar(`ia/${n}.png`); }));
  const F = { capE: captor(-1), capD: captor(1), arb: [arbusto(1), arbusto(2), arbusto(3, ["#4f7a44", "#3b6236", "#77a05a"])] };
  const tmp = canvas(W, H), tx = tmp.getContext("2d");
  const gr = canvas(1200, 2040), gx = gr.getContext("2d"), r0 = rng(9);
  const id = gx.createImageData(1200, 2040);
  for (let i = 0; i < id.data.length; i += 4) { const v = 128 + (r0() - 0.5) * 120; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  gx.putImageData(id, 0, 0);

  // sangue escorrendo da narina (desenhado por cima da pintura); x,y = narina, k = escala
  const sangue = (x, y, k, t) => {
    const g = 1 + 0.08 * Math.sin(t * 2.5);
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k);
    shape(ctx, [[-9, 0], [9, 0], [7, 30], [5, 70 * g], [0, 92 * g], [-6, 72 * g], [-8, 30]], "#9e1219", 2.2, { seed: 95 });
    shape(ctx, [[-4, 104 * g], [3, 113 * g], [-3, 122 * g], [-9, 113 * g]], "#9e1219", 1.8, { seed: 96 });
    ctx.fillStyle = "rgba(255,190,190,0.55)"; ctx.beginPath(); ctx.ellipse(3, 34, 2, 10, 0, 0, 7); ctx.fill();
    ctx.restore();
  };
  const cam = (s, fx, fy, ox = 0, oy = 0) => ctx.setTransform(s, 0, 0, s, fx - fx * s + ox, fy - fy * s + oy);
  const reset = () => { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = "none"; ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over"; };
  const placa = (img, blur = 0) => { ctx.filter = blur ? `blur(${blur}px)` : "none"; ctx.drawImage(img, (W - img.width) / 2, (H - img.height) / 2); ctx.filter = "none"; };
  // troca de pose com fusão curta
  const troca = (lista, t) => {
    // lista: [[t0, nome], ...] ordenada
    let i = 0; while (i + 1 < lista.length && t >= lista[i + 1][0]) i++;
    const atual = lista[i][1];
    if (i > 0 && t - lista[i][0] < 0.07) { const a = (t - lista[i][0]) / 0.07; ctx.globalAlpha = 1; ctx.drawImage(I[lista[i - 1][1]], 0, 0); ctx.globalAlpha = a; ctx.drawImage(I[atual], 0, 0); ctx.globalAlpha = 1; }
    else ctx.drawImage(I[atual], 0, 0);
  };
  const poeira = (t, n, cor, seed, area = [0, 0, W, H]) => {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const x = area[0] + ((r() * area[2] + t * (10 + r() * 25)) % area[2]), y = area[1] + ((r() * area[3] - t * (6 + r() * 14) + area[3] * 10) % area[3]);
      const a = 0.25 + 0.55 * Math.abs(Math.sin(t * (0.6 + r()) + i));
      ctx.fillStyle = cor.replace("A", a.toFixed(2)); ctx.beginPath(); ctx.arc(x, y, 1.5 + r() * 3, 0, 7); ctx.fill();
    }
  };

  // ---- 1: capturado ao pôr do sol ----
  function p1(t) {
    const u = t / 4.25;
    cam(lerp(1.0, 1.04, easeIO(u)), 600, 760, lerp(10, -10, u)); placa(I.bg_sol, 3);
    raios(ctx, 900, 900, Math.PI * 0.92, 5, 1300, "rgba(255,214,170,A)", 0.22, rng(3), 70);
    cam(lerp(1.0, 1.08, easeIO(u)), 600, 760, lerp(10, -20, u), Math.sin(t * 2.4) * 3);
    troca([[0, "c1_a"], [2.35, "c1_b"], [2.5, "c1_a"]], t);
    reset(); poeira(t, 40, "rgba(255,226,180,A)", 4);
    cam(lerp(1.0, 1.12, easeIO(u)), 540, 960, lerp(0, -40, u));
    ctx.filter = "blur(16px)"; ctx.drawImage(F.capE, -330, 620, 700, 1400); ctx.drawImage(F.capD, 760, 560, 640, 1300); ctx.filter = "none";
  }
  // ---- 2: close, o susto ----
  function p2(t) {
    const lt = t - 4.25, susto = smooth(6.62, 6.72, t);
    const s = lerp(1.0, 1.05, easeIO(lt / 2.95)) + susto * 0.07, tre = susto * Math.sin(t * 60) * 5 * (1 - smooth(6.8, 7.1, t));
    cam(s * 1.6, 540, 900, tre); placa(I.bg_sol, 18);
    cam(s, 540, 820, tre); ctx.filter = "blur(24px)"; ctx.drawImage(F.capD, 700, 300, 900, 1800); ctx.filter = "none";
    troca([[0, "c2_a"], [5.75, "c2_b"], [6.62, "c2_c"]], t);
    if (susto > 0) {
      ctx.save(); ctx.translate(540, 860 - 60 * 2.45); ctx.globalAlpha = susto * (1 - smooth(7.0, 7.2, t) * 0.4);
      for (const a of [-2.6, -2.1, -1.6, -1.05, -0.55]) { const r1 = 300 * 2.45 * 0.95, r2 = r1 + 120 * susto; ink(ctx, [[Math.cos(a) * r1, Math.sin(a) * r1], [Math.cos(a) * r2, Math.sin(a) * r2]], 14, { seed: a * 10 }); }
      ctx.restore();
    }
  }
  // ---- 3: pés nos espinhos (corrida quadro a quadro) ----
  function p3(t) {
    const lt = t - 7.2;
    cam(1, 540, 960, 0, Math.sin(lt * 20) * 3);
    const off = (lt * 400) % 1000;
    ctx.filter = "blur(7px)"; ctx.drawImage(I.bg_flo, -off - 60, -380, 2160, 1920); ctx.filter = "none";
    const go = (lt * 1150) % 1200;
    ctx.drawImage(I.bg_chao, -go, 1380); ctx.drawImage(I.bg_chao, 2400 - go, 1380);
    ctx.drawImage(I[`c3_${Math.floor(lt * 12) % 28}`], 0, 0);
    ctx.filter = "blur(14px)"; const f = (lt * 2600) % 2400;
    ctx.drawImage(F.arb[0], 1300 - f, 1450, 900, 760); ctx.drawImage(F.arb[1], 2500 - f, 1350, 900, 760); ctx.filter = "none";
  }
  // ---- 4: correndo para a câmera, perseguidores ao fundo ----
  function p4(t) {
    const lt = t - 9.5, u = lt / 2.5, k = Math.floor(lt * 12) % 30, fase = (Math.floor(lt * 12) / 12) * Math.PI * 2 * 1.6;
    cam(1, 540, 900, Math.sin(lt * 9) * 4, 0);
    const z = lerp(1.25, 1.0, u);
    ctx.filter = "blur(9px)"; ctx.drawImage(I.bg_flo, -540 - (z - 1) * 900, -300 - (z - 1) * 600, 2160 * z, 1920 * z); ctx.filter = "none";
    ctx.save(); ctx.filter = "blur(3px)";
    for (let i = 0; i < 7; i++) {
      const px = 260 + i * 95 + Math.sin(i * 3) * 30, py = 1080 - Math.abs(Math.sin(lt * 9 + i)) * 8, sc = (0.9 + (i % 3) * 0.15) * lerp(1, 1.35, u);
      ctx.fillStyle = "#2a1c22"; ctx.beginPath(); ctx.ellipse(px, py - 46 * sc, 9 * sc, 11 * sc, 0, 0, 7); ctx.fill();
      ctx.fillRect(px - 12 * sc, py - 36 * sc, 24 * sc, 52 * sc); ctx.fillRect(px + 14 * sc, py - 90 * sc, 3, 110 * sc);
    }
    ctx.restore();
    raios(ctx, 800, -200, Math.PI * 0.66, 6, 2000, "rgba(255,226,200,A)", 0.35, rng(8), 100);
    cam(1, 540, 900, Math.sin(lt * 9) * 4, -Math.abs(Math.cos(fase)) * 30);
    ctx.drawImage(I[`c4_${k}`], 0, 0);
    reset(); ctx.filter = "blur(16px)";
    for (let j = 0; j < 2; j++) { const q = (lt * 0.9 + j * 0.5) % 1, sc = lerp(0.8, 2.2, q); ctx.drawImage(F.arb[2], lerp(-200, -900, q), lerp(1250, 1500, q), 700 * sc, 600 * sc); ctx.drawImage(F.arb[j], lerp(700, 1300, q), lerp(1300, 1600, q), 700 * sc, 600 * sc); }
    ctx.filter = "none";
  }
  // ---- 5: rosto correndo, sangue no nariz ----
  function p5(t) {
    const lt = t - 12.0, bob = Math.sin(lt * Math.PI * 2 * 1.6);
    cam(1.0, 540, 900, 0, 0);
    const off = (lt * 700) % 1000;
    ctx.filter = "blur(16px)"; ctx.drawImage(I.bg_flo, -off - 300, -600, 2700, 2400); ctx.filter = "none";
    raios(ctx, 700, -200, Math.PI * 0.62, 5, 2000, "rgba(255,236,200,A)", 0.3, rng(6), 110);
    ctx.save(); ctx.translate(540, 900); ctx.rotate(bob * 0.018); ctx.translate(-540 + bob * 8, -900 - Math.abs(bob) * 22);
    ctx.drawImage(I[Math.floor(lt * 6) % 2 ? "c5_b" : "c5_a"], 0, 0); sangue(508, 1062, 1.0, t); ctx.restore();
  }
  // ---- 6: olha para trás; um guerreiro se aproxima ----
  function p6(t) {
    const lt = t - 14.4, u = lt / 2.5, bob = Math.sin(lt * Math.PI * 2 * 1.5);
    cam(1.0, 540, 900);
    const off = (lt * 600) % 1000;
    ctx.filter = "blur(16px)"; ctx.drawImage(I.bg_flo, -off - 600, -600, 2700, 2400); ctx.filter = "none";
    // guerreiro desfocado chegando (silhueta)
    const g = lerp(0.6, 1.5, easeIO(u)), gx0 = lerp(80, 40, u), gy0 = lerp(700, 420, u) + Math.abs(Math.sin(lt * 9)) * -14;
    ctx.save(); ctx.filter = `blur(${lerp(12, 6, u)}px)`; ctx.translate(gx0, gy0); ctx.scale(g, g); ctx.drawImage(F.capE, -200, 0, 700, 1400); ctx.restore();
    ctx.save(); ctx.translate(540, 900); ctx.rotate(bob * 0.015); ctx.translate(-540 + 60, -900 - Math.abs(bob) * 18);
    troca([[0, "c6_a"], [15.55, "c6_b"], [15.68, "c6_a"]], t); sangue(508, 1062, 1.0, t); ctx.restore();
  }
  // ---- 7: vira o jogo, com a lança ----
  function p7(t) {
    const lt = t - 16.9, grito = smooth(17.85, 17.95, t);
    const s = lerp(1.18, 1.0, easeIO(clamp(lt / 0.35))) + grito * 0.05, tre = grito * Math.sin(t * 55) * 6 * (1 - smooth(18.2, 18.6, t));
    cam(s * 1.3, 540, 700, tre); ctx.filter = "blur(10px)"; ctx.drawImage(I.bg_flo, -540, -200, 2160, 1920); ctx.filter = "none";
    raios(ctx, 900, -300, Math.PI * 0.7, 6, 2200, "rgba(255,240,210,A)", 0.4, rng(12), 120);
    cam(s, 540, 760, tre);
    ctx.translate(540, 420); ctx.scale(1.13, 1.13); ctx.translate(-540, -420);
    troca([[0, "c7_a"], [17.85, "c7_b"]], t); sangue(546, 718, 0.36, t);
    reset(); poeira(t, 30, "rgba(255,240,210,A)", 7);
  }
  // ---- 8: escondido no rio à noite ----
  function p8(t) {
    const lt = t - 19.6, u = lt / 4.4;
    cam(lerp(1.0, 1.09, easeIO(u)), 480, 1150); placa(I.bg_rio);
    for (const [bx, k] of [[850, 0], [1010, 1]]) {
      const x = bx - lt * 25 * (k ? 1.4 : 1), y = 1000, fl = 1 + Math.sin(t * 23 + k) * 0.08 + Math.sin(t * 13) * 0.05;
      const g = ctx.createRadialGradient(x, y, 2, x, y, 160 * fl);
      g.addColorStop(0, "rgba(255,230,160,1)"); g.addColorStop(0.15, "rgba(255,150,60,0.8)"); g.addColorStop(1, "rgba(255,110,40,0)");
      ctx.fillStyle = g; ctx.fillRect(x - 200, y - 200, 400, 400);
      ctx.fillStyle = "#120c14"; ctx.fillRect(x - 12, y + 10, 24, 50); ctx.beginPath(); ctx.ellipse(x - 4, y + 4, 9, 11, 0, 0, 7); ctx.fill();
      for (let i = 0; i < 9; i++) { ctx.fillStyle = `rgba(255,${140 + i * 8},60,${0.35 - i * 0.03})`; const w = 34 + Math.sin(t * 7 + i) * 10; ctx.fillRect(x - w / 2 + Math.sin(t * 3 + i * 2) * 8, 1070 + i * 26, w, 6); }
    }
    for (let i = 0; i < 26; i++) { const y = 1080 + i * 34, w = 90 + Math.sin(t * 2 + i * 1.7) * 40 + i * 4; ctx.fillStyle = `rgba(190,205,255,${0.4 - i * 0.014})`; ctx.fillRect(300 - w / 2 + Math.sin(t * 1.5 + i) * 14, y, w, 4); }
    ctx.strokeStyle = "rgba(120,145,215,0.5)"; ctx.lineWidth = 3;
    for (let i = 0; i < 40; i++) { const rr = rng(i); const y = 1120 + rr() * 950, x = rr() * 1300 + Math.sin(t + i) * 20; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + 40, y - 6, x + 90, y); ctx.stroke(); }
    const dy = Math.sin(t * 1.6) * 6, agua = 1170 + 38 * 1.25;
    ctx.save(); ctx.beginPath(); ctx.rect(-300, -300, 1700, agua + 300); ctx.clip(); ctx.translate(0, dy);
    troca([[0, "c8_a"], [20.6, "c8_b"], [21.9, "c8_c"], [22.03, "c8_b"], [23.0, "c8_a"]], t); ctx.restore();
    ctx.fillStyle = "rgba(30,45,95,0.55)"; ctx.fillRect(250, agua, 460, 40);
    for (let k = 0; k < 3; k++) { const q = (lt * 0.45 + k / 3) % 1; ctx.strokeStyle = `rgba(190,210,255,${0.6 * (1 - q)})`; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(470, agua + 4, 200 + q * 260, 18 + q * 26, 0, 0, 7); ctx.stroke(); }
    ink(ctx, [[260, agua + 2], [470, agua - 4], [680, agua + 2]], 5, { seed: 3 });
    ctx.filter = "blur(1.5px)"; ctx.drawImage(I.tr_rio, -120, 380, 1400, 900); ctx.filter = "none";
    ctx.save(); ctx.filter = "blur(40px)"; ctx.fillStyle = "rgba(150,170,230,0.18)"; ctx.beginPath(); ctx.ellipse(400 + lt * 40, 1100, 700, 90, 0, 0, 7); ctx.fill(); ctx.restore();
  }
  // ---- 9: onze dias andando até o forte ----
  function andarilho(x, y, s, t) {
    const f = t * Math.PI * 2 * 0.9, a = Math.sin(f);
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    // sombra comprida
    ctx.fillStyle = "rgba(60,40,50,0.35)"; ctx.beginPath(); ctx.ellipse(-40, 6, 150, 14, -0.15, 0, 7); ctx.fill();
    for (const [sx, ph] of [[-1, a], [1, -a]]) {
      const lift = Math.max(0, ph);
      shape(ctx, [[sx * 26 - 14, -230], [sx * 26 + 14, -230], [sx * 24 + 12, -10 - lift * 30], [sx * 24 - 12, -10 - lift * 30]], "#a8604f", 3, { seed: 8 + sx });
      shape(ctx, [[sx * 24 - 16, -8 - lift * 30], [sx * 24 + 16, -8 - lift * 30], [sx * 24 + 14, 6 - lift * 30], [sx * 24 - 14, 6 - lift * 30]], "#8a4c40", 2.5, { seed: 9 + sx });
    }
    shape(ctx, [[-50, -300], [50, -300], [56, -200], [-56, -200]], "#b9a070", 3, { seed: 12 }); // calça rasgada
    shape(ctx, [[-62, -470], [62, -470], [56, -300], [-56, -300]], "#c46d5a", 3.5, { seed: 13 }); // costas
    for (const sx of [-1, 1]) { const sw = sx * a * 14; shape(ctx, [[sx * 60, -460], [sx * 78, -455], [sx * 76 + sw, -300], [sx * 62 + sw, -300]], "#c46d5a", 3, { seed: 14 + sx }); }
    shape(ctx, [[-36, -560], [36, -560], [40, -480], [30, -440], [-30, -440], [-40, -480]], "#141012", 3, { seed: 16 }); // cabelo de costas
    ctx.restore();
  }
  function p9(t) {
    const lt = t - 24.0, u = lt / 3.6;
    cam(1.0, 540, 960, lerp(330, -330, easeIO(u)), 0); placa(I.bg_plan);
    raios(ctx, 1460, 1100, Math.PI * 1.15, 6, 1600, "rgba(255,236,200,A)", 0.25, rng(14), 90);
    reset();
    cam(1.0, 540, 960, lerp(250, -250, easeIO(u)) - 60, 0);
    andarilho(lerp(560, 640, u), lerp(1620, 1530, u), lerp(0.62, 0.52, u), lt);
    reset(); poeira(t, 50, "rgba(255,236,200,A)", 9);
  }
  // ---- 10: sobreviveu ----
  function p10(t) {
    const lt = t - 27.6, u = lt / 2.9;
    cam(lerp(1.0, 1.05, easeIO(u)), 540, 900); placa(I.bg_forte, 10);
    ctx.save(); ctx.globalCompositeOperation = "screen"; const g = ctx.createRadialGradient(880, 520, 10, 880, 520, 700); g.addColorStop(0, "rgba(255,230,180,0.65)"); g.addColorStop(1, "rgba(255,200,150,0)"); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    cam(lerp(1.0, 1.08, easeIO(u)), 540, 820, 0, Math.sin(t * 2) * 3);
    troca([[0, "c10_a"], [28.55, "c10_b"]], t);
    reset(); poeira(t, 30, "rgba(255,236,200,A)", 11);
  }

  function legenda(t) {
    const L = LEG.find((l) => t >= l[0] && t < l[1]);
    if (!L) return;
    const k = clamp((t - L[0]) / 0.09);
    ctx.save(); ctx.translate(540, 1500); ctx.scale(0.88 + 0.12 * k, 0.88 + 0.12 * k); ctx.globalAlpha = k;
    ctx.font = '800 76px "Jost"'; ctx.textAlign = "center"; ctx.textBaseline = "middle";
    const pal = L[2].split(" "), linhas = []; let cur = "";
    for (const w of pal) { const tt = cur ? cur + " " + w : w; if (ctx.measureText(tt).width > 860 && cur) { linhas.push(cur); cur = w; } else cur = tt; }
    linhas.push(cur);
    linhas.forEach((ln, i) => {
      const y = (i - (linhas.length - 1) / 2) * 84;
      ctx.shadowColor = "rgba(0,0,0,0.5)"; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
      ctx.lineJoin = "round"; ctx.lineWidth = 13; ctx.strokeStyle = "#2a1709"; ctx.strokeText(ln, 0, y);
      ctx.shadowColor = "transparent"; ctx.fillStyle = "#f4c23a"; ctx.fillText(ln, 0, y);
    });
    ctx.restore();
  }
  function pos(t) {
    reset();
    const v = ctx.createRadialGradient(540, 900, 500, 540, 960, 1250);
    v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(20,10,30,0.4)");
    ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
    const f = Math.floor(t * 24);
    ctx.save(); ctx.globalCompositeOperation = "overlay"; ctx.globalAlpha = 0.09; ctx.drawImage(gr, -((f * 37) % 120), -((f * 53) % 120)); ctx.restore();
  }
  function chicote(t, tc) {
    const a = 1 - Math.abs(t - tc) / 0.2;
    if (a <= 0) return;
    tx.setTransform(1, 0, 0, 1, 0, 0); tx.clearRect(0, 0, W, H); tx.drawImage(cv, 0, 0);
    reset(); ctx.globalAlpha = 0.16; for (let i = -6; i <= 6; i++) ctx.drawImage(tmp, i * 40 * a, 0); ctx.globalAlpha = 1;
  }
  const PLANOS = [p1, p2, p3, p4, p5, p6, p7, p8, p9, p10];
  return {
    quadro(t) {
      reset(); ctx.fillStyle = "#000"; ctx.fillRect(0, 0, W, H);
      let i = 0; while (i + 1 < CORTES.length - 1 && t >= CORTES[i + 1]) i++;
      ctx.save(); PLANOS[i](t); ctx.restore(); reset();
      chicote(t, 7.2); chicote(t, 12.0);
      // mergulho no escuro entre a luta e a noite, e no fim
      const esc = Math.max(1 - Math.abs(t - 19.6) / 0.18, smooth(30.1, 30.5, t));
      if (esc > 0) { ctx.fillStyle = `rgba(0,0,0,${clamp(esc)})`; ctx.fillRect(0, 0, W, H); }
      pos(t);
      legenda(t);
    },
  };
}
