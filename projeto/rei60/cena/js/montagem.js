// Montagem cinematográfica (~73 s, sem legendas): Dom Sebastião. Camadas repintadas pela IA + câmera, fusões,
// fumaça, brasas, névoa, clarões, reflexo de lente, gradação de cor e granulação.
import { canvas, rng, lerp, clamp, smooth, easeIO } from "./util.js";
import { raios } from "./cenarios.js";
import { cavaleiro, soldado } from "./rei.js";

const W = 1080, H = 1920;
export const DUR = 73.47;
// [início, plano, duração da fusão de entrada]
const CORTES = [[0, 0, 0], [4.7, 1, 0.5], [8.9, 2, 0.6], [11.9, 3, 0.5], [15.85, 4, 0.4], [17.9, 5, 0.3], [20.2, 6, 0.5], [23.4, 7, 0.6], [26.8, 8, 0.4],
  [30.4, 9, 0], [32.6, 10, 0], [35.7, 11, 0.5], [39.5, 12, 0.4], [42.0, 13, 0.6], [47.0, 14, 0.6], [52.2, 15, 0], [56.6, 16, 0.7], [60.3, 17, 0.7], [64.2, 18, 1.0]];

function carregar(src) {
  return new Promise((ok, erro) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => erro(new Error(src)); i.src = src; });
}

export async function criarCena(cv) {
  const principal = cv.getContext("2d");
  const outro = canvas(W, H), octx = outro.getContext("2d");
  let ctx = principal;
  const nomes = ["bg_lisboa", "bg_trono", "bg_coroacao", "bg_conselho", "bg_exercito", "bg_frota", "bg_campo", "bg_canhoes", "bg_ruina", "bg_coroa", "bg_povo", "bg_nevoa",
    "r1_a", "r1_b", "r2_a", "r3_a", "r4_a", "r5_a", "r6_a", "r6_b"];
  const I = {};
  await Promise.all(nomes.map(async (n) => { I[n] = await carregar(`ia/${n}.png`); }));
  // granulação e textura de névoa (geradas uma vez)
  const gr = canvas(1200, 2040), gx = gr.getContext("2d"), r0 = rng(9);
  const id = gx.createImageData(1200, 2040);
  for (let i = 0; i < id.data.length; i += 4) { const v = 128 + (r0() - 0.5) * 120; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  gx.putImageData(id, 0, 0);
  const nev = canvas(2400, 900), nx = nev.getContext("2d"), rn = rng(31);
  for (let i = 0; i < 90; i++) { const cx = rn() * 2400, cy = 200 + rn() * 500, rr = 120 + rn() * 260; const g = nx.createRadialGradient(cx, cy, 5, cx, cy, rr); g.addColorStop(0, "rgba(255,255,255,0.22)"); g.addColorStop(1, "rgba(255,255,255,0)"); nx.fillStyle = g; nx.fillRect(cx - rr, cy - rr, rr * 2, rr * 2); }
  const fum = canvas(2400, 900), fx = fum.getContext("2d"), rf = rng(41);
  for (let i = 0; i < 110; i++) { const cx = rf() * 2400, cy = 150 + rf() * 600, rr = 100 + rf() * 240; const g = fx.createRadialGradient(cx, cy, 5, cx, cy, rr); g.addColorStop(0, "rgba(30,24,28,0.3)"); g.addColorStop(1, "rgba(30,24,28,0)"); fx.fillStyle = g; fx.fillRect(cx - rr, cy - rr, rr * 2, rr * 2); }

  const cam = (s, fx0, fy, ox = 0, oy = 0) => ctx.setTransform(s, 0, 0, s, fx0 - fx0 * s + ox, fy - fy * s + oy);
  const reset = () => { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = "none"; ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over"; };
  const placa = (img, blur = 0) => { ctx.filter = blur ? `blur(${blur}px)` : "none"; ctx.drawImage(img, (W - img.width) / 2, (H - img.height) / 2); ctx.filter = "none"; };
  const larga = (img, ox, blur = 0, oy = 0) => { ctx.filter = blur ? `blur(${blur}px)` : "none"; ctx.drawImage(img, -540 + ox, oy); ctx.filter = "none"; };
  const fundoBorrado = (img, blur, s, ox = 0, oy = 0) => { cam(s, 540, 960, ox, oy); if (img.width > 1500) larga(img, 0, blur); else placa(img, blur); reset(); };
  const piscar = (t, a, b, seed = 0) => ((t + seed) % 3.4 > 3.25 ? b : a);
  const tremor = (t, k) => [Math.sin(t * 47) * k + Math.sin(t * 23) * k * 0.6, Math.cos(t * 41) * k * 0.8];
  // ---- efeitos ----
  const poeira = (t, n, cor, seed, vx = 14, vy = -8, tam = 3) => {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const x = ((r() * W + t * vx * (0.5 + r())) % W + W) % W, y = ((r() * H + t * vy * (0.5 + r())) % H + H) % H;
      const a = 0.2 + 0.6 * Math.abs(Math.sin(t * (0.6 + r()) + i));
      ctx.fillStyle = cor.replace("A", a.toFixed(2)); ctx.beginPath(); ctx.arc(x, y, 0.8 + r() * tam, 0, 7); ctx.fill();
    }
  };
  const brasas = (t, n, seed, forca = 1) => {
    const r = rng(seed);
    ctx.save(); ctx.globalCompositeOperation = "lighter";
    for (let i = 0; i < n; i++) {
      const vel = 80 + r() * 220, x0 = r() * W, fase = r() * 10;
      const y = H + 60 - ((t * vel + r() * H * 1.4) % (H + 200));
      const x = x0 + Math.sin(t * (1 + r()) + fase) * 50 + t * 20 * (r() - 0.3);
      const a = (0.4 + 0.6 * Math.abs(Math.sin(t * 6 + i))) * forca, s = 1.5 + r() * 3.5;
      const g = ctx.createRadialGradient(x, y, 0, x, y, s * 4); g.addColorStop(0, `rgba(255,200,110,${a})`); g.addColorStop(0.3, `rgba(255,120,40,${a * 0.6})`); g.addColorStop(1, "rgba(255,80,20,0)");
      ctx.fillStyle = g; ctx.fillRect(x - s * 4, y - s * 4, s * 8, s * 8);
    }
    ctx.restore();
  };
  const camadaNevoa = (img, t, vel, y, a, esc = 1.4) => {
    const k = esc / 1.4, w = 2400 * k, h = 900 * k, off = ((t * vel) % w + w) % w;
    ctx.save(); ctx.globalAlpha = a;
    for (let x = -off; x < W; x += w) ctx.drawImage(img, x, y, w, h);
    ctx.restore();
  };
  const flare = (x, y, a, cor = "255,220,170") => {
    if (a <= 0) return;
    ctx.save(); ctx.globalCompositeOperation = "screen";
    const g = ctx.createRadialGradient(x, y, 0, x, y, 420); g.addColorStop(0, `rgba(${cor},${0.75 * a})`); g.addColorStop(0.2, `rgba(${cor},${0.25 * a})`); g.addColorStop(1, `rgba(${cor},0)`);
    ctx.fillStyle = g; ctx.fillRect(x - 420, y - 420, 840, 840);
    const s = ctx.createLinearGradient(0, y, W, y); s.addColorStop(0, `rgba(${cor},0)`); s.addColorStop(Math.max(0.01, Math.min(0.99, x / W)), `rgba(${cor},${0.55 * a})`); s.addColorStop(1, `rgba(${cor},0)`);
    ctx.fillStyle = s; ctx.fillRect(0, y - 5, W, 10); ctx.fillRect(0, y - 1.5, W, 3);
    for (const [k, rr] of [[0.6, 40], [1.3, 24], [1.8, 70]]) { const px = x + (W / 2 - x) * k, py = y + (H / 2 - y) * k; ctx.fillStyle = `rgba(${cor},${0.12 * a})`; ctx.beginPath(); ctx.arc(px, py, rr, 0, 7); ctx.fill(); }
    ctx.restore();
  };
  const grade = (cor, a, modo = "soft-light") => { ctx.save(); ctx.globalCompositeOperation = modo; ctx.globalAlpha = a; ctx.fillStyle = cor; ctx.fillRect(0, 0, W, H); ctx.restore(); };
  const chuva = (t, n, seed) => { const r = rng(seed); ctx.save(); ctx.strokeStyle = "rgba(220,225,235,0.35)"; ctx.lineWidth = 1.5; for (let i = 0; i < n; i++) { const x = (r() * W + t * 120) % W, y = (r() * H + t * 1900 * (0.8 + r() * 0.4)) % H; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - 8, y + 50); ctx.stroke(); } ctx.restore(); };

  // ================= planos =================
  const P = [];
  // 0: Lisboa ao amanhecer
  P[0] = (t) => {
    const u = t / 5.2;
    cam(lerp(1.0, 1.14, easeIO(u)), 640, 640, 0, lerp(40, 0, u)); placa(I.bg_lisboa);
    reset(); camadaNevoa(nev, t, 20, 1000, 0.5); poeira(t, 30, "rgba(255,236,200,A)", 1); flare(300, 1050, 0.7 + 0.1 * Math.sin(t));
  };
  // 1: o rei de 24 anos
  P[1] = (t) => {
    const lt = t - 4.7, u = lt / 4.7;
    fundoBorrado(I.bg_trono, 14, 1.2, lerp(30, -30, u), 160);
    raios(ctx, 260, 300, Math.PI * 0.6, 4, 1800, "rgba(255,226,170,A)", 0.25, rng(2), 120);
    cam(lerp(1.0, 1.09, easeIO(u)), 540, 780);
    ctx.drawImage(I[piscar(lt, "r1_a", "r1_b", 1.2)], 0, 0);
    reset(); poeira(t, 40, "rgba(255,230,190,A)", 2, 6, -5); flare(220, 420, 0.5);
  };
  // 2: coroado aos três anos
  P[2] = (t) => {
    const lt = t - 8.9, u = lt / 3.6;
    cam(lerp(1.0, 1.35, easeIO(u)), 600, 1180); placa(I.bg_coroacao);
    reset(); poeira(t, 50, "rgba(255,230,190,A)", 3, 6, -5); grade("#ffcc88", 0.25);
  };
  // 3: sonhando com a glória (luz dourada que cresce)
  P[3] = (t) => {
    const lt = t - 11.9, u = lt / 4.4, gl = smooth(14.6, 15.3, t);
    fundoBorrado(I.bg_trono, 18, 1.3, 0, 200);
    cam(lerp(1.0, 1.12, easeIO(u)), 540, 700);
    ctx.drawImage(I.r2_a, 0, 0);
    reset();
    raios(ctx, 900, -100, Math.PI * 0.68, 7, 2200, "rgba(255,220,150,A)", 0.25 + gl * 0.35, rng(4), 130);
    grade("#ffb850", 0.25 + gl * 0.3); flare(860, 260, 0.4 + gl * 0.9); poeira(t, 50, "rgba(255,226,160,A)", 4, 4, -10);
  };
  // 4: contra todos os conselhos
  P[4] = (t) => {
    const lt = t - 15.85, u = lt / 2.4;
    cam(lerp(1.12, 1.0, easeIO(u)), 600, 1300, lerp(-40, 40, u)); placa(I.bg_conselho);
    reset(); poeira(t, 30, "rgba(255,210,160,A)", 5, 4, -4); grade("#3a2840", 0.3);
  };
  // 5: juntou dezessete mil homens (espada erguida diante do exército)
  P[5] = (t) => {
    const lt = t - 17.9, u = lt / 2.6;
    cam(lerp(1.15, 1.05, easeIO(u)), 540, 960); larga(I.bg_exercito, lerp(-120, 120, u), 4, 120);
    reset();
    const [a, b] = tremor(t, 2);
    cam(lerp(1.05, 1.0, easeIO(u)), 540, 1500, a, b);
    ctx.drawImage(I.r3_a, 0, 0);
    reset(); poeira(t, 60, "rgba(255,226,190,A)", 6, 30, -4); flare(860, 760, 0.6);
  };
  // 6: atravessou o mar
  P[6] = (t) => {
    const lt = t - 20.2, u = lt / 3.6;
    cam(lerp(1.0, 1.08, u), 540, 1200, 0, Math.sin(lt * 1.4) * 10); larga(I.bg_frota, lerp(200, -200, easeIO(u)));
    reset(); camadaNevoa(nev, t, 60, 1100, 0.35); poeira(t, 30, "rgba(255,226,200,A)", 7, 40, -2, 2); flare(lerp(980, 880, u), 980, 0.8);
  };
  // 7: o campo de batalha sob um sol de rachar
  P[7] = (t) => {
    const lt = t - 23.4, u = lt / 3.8;
    cam(lerp(1.0, 1.1, easeIO(u)), 540, 1000); larga(I.bg_campo, lerp(-150, 150, easeIO(u)));
    reset();
    // ar quente tremendo
    ctx.save(); ctx.globalAlpha = 0.25; ctx.filter = "blur(2px)"; ctx.drawImage(cv === null ? outro : (ctx === principal ? cv : outro), 0, 850, W, 200, Math.sin(t * 8) * 6, 850, W, 200); ctx.restore();
    flare(540, 200, 1.0, "255,250,225"); grade("#fff0c0", 0.25); poeira(t, 40, "rgba(255,246,220,A)", 8, 20, -3);
  };
  // 8: o rei suando
  P[8] = (t) => {
    const lt = t - 26.8, u = lt / 3.6;
    fundoBorrado(I.bg_campo, 16, 1.4, 0, 0);
    cam(lerp(1.0, 1.1, easeIO(u)), 540, 760);
    ctx.drawImage(I.r4_a, 0, 0);
    reset(); flare(940, 160, 0.9, "255,250,225"); grade("#ffe4a0", 0.25); poeira(t, 40, "rgba(255,246,220,A)", 9, 20, -3);
  };
  // 9: os canhões rugiram
  P[9] = (t) => {
    const lt = t - 30.4, tiros = [30.75, 31.45, 31.9, 32.3];
    let k = 0; for (const tt of tiros) if (t >= tt) k = Math.max(k, Math.exp(-(t - tt) * 6));
    const [a, b] = tremor(t, 14 * k);
    cam(lerp(1.0, 1.08, lt / 2.2), 500, 1500, a, b); placa(I.bg_canhoes);
    reset();
    for (const [tt, x, y] of [[30.75, 470, 1440], [31.45, 830, 1360], [31.9, 1060, 1330], [32.3, 470, 1440]]) {
      if (t < tt) continue; const d = t - tt, f = Math.exp(-d * 9);
      ctx.save(); ctx.globalCompositeOperation = "lighter"; const g = ctx.createRadialGradient(x, y, 0, x, y, 300 + d * 200); g.addColorStop(0, `rgba(255,230,160,${f})`); g.addColorStop(0.4, `rgba(255,140,50,${f * 0.6})`); g.addColorStop(1, "rgba(255,100,30,0)"); ctx.fillStyle = g; ctx.fillRect(x - 600, y - 600, 1200, 1200); ctx.restore();
      ctx.save(); ctx.globalAlpha = Math.min(0.85, d * 2) * Math.exp(-d * 0.3); ctx.drawImage(fum, 600 + d * 300, 0, 900, 700, x - 120 + d * 160, y - 500 - d * 120, 900 + d * 400, 800 + d * 300); ctx.restore();
    }
    ctx.fillStyle = `rgba(255,240,210,${k * 0.5})`; ctx.fillRect(0, 0, W, H);
    poeira(t, 40, "rgba(255,226,190,A)", 10, 40, -10);
  };
  // 10: a cavalaria moura cerca os portugueses (silhuetas na poeira)
  P[10] = (t) => {
    const lt = t - 32.6, u = lt / 3.1;
    const [a, b] = tremor(t, 4);
    cam(1.25, 540, 1000, a, b); larga(I.bg_campo, 0, 10);
    reset(); grade("#d8a060", 0.35, "multiply");
    for (let i = 0; i < 14; i++) {
      const prof = i % 3, s = [0.55, 0.8, 1.15][prof], vel = [500, 700, 950][prof];
      const x = ((i * 233 + lt * vel) % 1700) - 400, y = [1150, 1350, 1650][prof] + (i % 2) * 30;
      ctx.save(); ctx.filter = `blur(${[5, 2, 6][prof]}px)`; cavaleiro(ctx, x, y, s, lt * 11 + i, ["#5a3a2a", "#2a1a14", "#140c0a"][prof], true); ctx.restore();
    }
    ctx.save(); ctx.globalAlpha = 0.8; ctx.drawImage(fum, (lt * 400) % 1200, 0, 1200, 900, -100, 1000, 1400, 1100); ctx.restore();
    grade("#e8b070", 0.3); poeira(t, 120, "rgba(230,190,140,A)", 11, 300, -20, 4);
  };
  // 11: o exército inteiro destruído
  P[11] = (t) => {
    const lt = t - 35.7, u = lt / 3.8;
    cam(lerp(1.0, 1.15, easeIO(u)), 600, 1500); placa(I.bg_ruina);
    reset();
    ctx.save(); ctx.globalAlpha = 0.7; ctx.drawImage(fum, (lt * 60) % 1200, 0, 1200, 900, -100, 600, 1400, 1100); ctx.restore();
    brasas(t, 70, 12); grade("#ff6a30", 0.2);
  };
  // 12: os nobres imploram (rei ferido)
  P[12] = (t) => {
    const lt = t - 39.5, u = lt / 2.5;
    fundoBorrado(I.bg_ruina, 16, 1.3, 100, 0);
    const [a, b] = tremor(t, 2);
    cam(lerp(1.06, 1.0, easeIO(u)), 540, 760, a, b);
    ctx.drawImage(I.r5_a, 0, 0);
    reset(); ctx.save(); ctx.globalAlpha = 0.4; ctx.drawImage(fum, (lt * 120) % 1200, 0, 1200, 900, -100, 1300, 1400, 700); ctx.restore();
    brasas(t, 50, 13);
  };
  // 13: "a liberdade de um rei só se perde com a vida"
  P[13] = (t) => {
    const lt = t - 42.0, u = lt / 5.0;
    fundoBorrado(I.bg_ruina, 22, 1.4, -80, -100);
    cam(lerp(1.0, 1.18, easeIO(u)), 540, 640);
    const falando = t > 43.35 && t < 46.6 && Math.floor(t * 7) % 2 === 0;
    ctx.drawImage(I[falando ? "r6_a" : "r6_b"], 0, 0);
    reset(); brasas(t, 60, 14, 1.2); grade("#ff7a30", 0.18); flare(140, 1200, 0.35, "255,150,80");
  };
  // 14: cavalga de volta para a batalha e desaparece
  P[14] = (t) => {
    const lt = t - 47.0, u = lt / 5.2;
    cam(lerp(1.0, 1.1, u), 540, 1300); placa(I.bg_ruina, 3);
    reset();
    const some = 1 - smooth(49.6, 51.0, t);
    const x = lerp(260, 820, easeIO(clamp(lt / 3.6))), y = lerp(1900, 1420, clamp(lt / 3.6)), s = lerp(1.1, 0.35, clamp(lt / 3.6));
    ctx.save(); ctx.globalAlpha = some; ctx.filter = `blur(${lerp(0, 3, u)}px)`; ctx.translate(x, y); ctx.scale(-1, 1); cavaleiro(ctx, 0, 0, s, lt * 10, "#140c0e"); ctx.restore();
    ctx.save(); ctx.globalAlpha = lerp(0.4, 0.95, smooth(48.5, 51, t)); ctx.drawImage(fum, (lt * 90) % 1200, 0, 1200, 900, -200, 900, 1500, 1200); ctx.restore();
    brasas(t, 60, 15); grade("#ff6a30", 0.2);
  };
  // 15: a coroa na areia
  P[15] = (t) => {
    const lt = t - 52.2, u = lt / 4.4;
    cam(lerp(1.0, 1.35, easeIO(u)), 700, 1680); placa(I.bg_coroa);
    reset(); camadaNevoa(fum, t, 25, 900, 0.5); brasas(t, 25, 16, 0.7); poeira(t, 30, "rgba(255,240,230,A)", 16, 4, -2, 1.5);
    flare(700, 1620, 0.25 + 0.1 * Math.sin(t * 2), "255,220,140");
  };
  // 16: o trono vazio — Portugal nas mãos da Espanha
  P[16] = (t) => {
    const lt = t - 56.6, u = lt / 3.7;
    cam(lerp(1.15, 1.0, easeIO(u)), 600, 1200); ctx.filter = "saturate(0.35) brightness(0.8)"; placa(I.bg_trono); ctx.filter = "none";
    reset(); grade("#5a6a8a", 0.35); poeira(t, 30, "rgba(220,220,230,A)", 17, 3, 4, 2);
  };
  // 17: o povo não acredita (praia cinzenta, garoa)
  P[17] = (t) => {
    const lt = t - 60.3, u = lt / 3.9;
    cam(lerp(1.0, 1.08, u), 600, 1600, lerp(40, -40, u)); placa(I.bg_povo);
    reset(); camadaNevoa(nev, t, 30, 1000, 0.4); chuva(t, 120, 18); grade("#6a7890", 0.25);
  };
  // 18: numa manhã de névoa... ele vai voltar
  P[18] = (t) => {
    const lt = t - 64.2, u = lt / 9.27;
    cam(lerp(1.0, 1.12, easeIO(clamp(lt / 7))), 600, 1300); placa(I.bg_nevoa);
    reset();
    camadaNevoa(nev, t, 25, 900, 0.8, 1.6);
    // a silhueta do cavaleiro surgindo devagar na névoa
    const apar = smooth(67.2, 70.0, t) * (1 - smooth(72.2, 73.3, t) * 0.4);
    ctx.save(); ctx.globalAlpha = apar * 0.75; ctx.filter = `blur(${lerp(9, 3, smooth(67.2, 70.5, t))}px)`; ctx.translate(lerp(560, 600, u), 1470); ctx.scale(-1, 1); cavaleiro(ctx, 0, 0, 0.42, Math.sin(lt) * 0.3, "#3a3a44"); ctx.restore();
    camadaNevoa(nev, t, 45, 1200, 0.7, 1.8);
    flare(600, 900, 0.35 + 0.35 * smooth(68.5, 70.5, t), "255,246,225");
  };

  function pos(t) {
    reset();
    const v = ctx.createRadialGradient(540, 900, 420, 540, 960, 1200);
    v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(10,6,14,0.55)");
    ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
    const f = Math.floor(t * 24);
    ctx.save(); ctx.globalCompositeOperation = "overlay"; ctx.globalAlpha = 0.1; ctx.drawImage(gr, -((f * 37) % 120), -((f * 53) % 120)); ctx.restore();
    // cintilação de projetor bem sutil
    ctx.fillStyle = `rgba(255,240,220,${0.015 + 0.015 * Math.sin(t * 31)})`; ctx.fillRect(0, 0, W, H);
  }
  function plano(i, t, alvo) {
    const antes = ctx; ctx = alvo;
    reset(); ctx.fillStyle = "#000"; ctx.fillRect(0, 0, W, H);
    ctx.save(); P[CORTES[i][1]](t); ctx.restore(); reset();
    ctx = antes;
  }
  return {
    quadro(t) {
      let i = 0; while (i + 1 < CORTES.length && t >= CORTES[i + 1][0]) i++;
      plano(i, t, principal);
      // fusão com o plano anterior no começo deste
      const fus = CORTES[i][2];
      if (i > 0 && fus > 0 && t - CORTES[i][0] < fus) {
        plano(i - 1, t, octx);
        ctx = principal; reset();
        ctx.globalAlpha = 1 - smooth(0, 1, (t - CORTES[i][0]) / fus); ctx.drawImage(outro, 0, 0); ctx.globalAlpha = 1;
      }
      ctx = principal; reset();
      // escurecimentos: começo, depois de "desapareceu", fim
      const esc = Math.max(1 - smooth(0, 1.2, t), 1 - Math.abs(t - 52.2) / 0.6, smooth(72.3, 73.4, t));
      if (esc > 0) { ctx.fillStyle = `rgba(0,0,0,${clamp(esc)})`; ctx.fillRect(0, 0, W, H); }
      pos(t);
    },
  };
}
