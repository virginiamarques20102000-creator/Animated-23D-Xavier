// Montagem do vídeo de ~65 s (Mauro Prosperi): camadas repintadas pela IA + câmera, paralaxe, efeitos, legenda e granulação.
import { canvas, rng, lerp, clamp, smooth, easeIO, ink, shape } from "./util.js";
import { raios } from "./cenarios.js";
import { figura } from "./mauro.js";
import LEG from "./legendas.js";

const W = 1080, H = 1920;
export const DUR = 65.07;
const CORTES = [0, 2.35, 5.85, 8.0, 10.4, 12.9, 14.6, 17.8, 20.6, 21.95, 24.95, 27.5, 28.85, 32.7, 34.6, 37.9, 39.55, 41.8, 43.35, 47.0, 49.95, 52.6, 55.0, 57.75, 59.65, DUR];

function carregar(src) {
  return new Promise((ok, erro) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => erro(new Error(src)); i.src = src; });
}

export async function criarCena(cv) {
  const ctx = cv.getContext("2d");
  const nomes = ["bg_largada", "bg_dunas", "bg_temp", "bg_vazio", "bg_sant", "bg_int", "bg_ceu", "aviao", "bg_por", "bg_noite", "bg_pegadas", "bg_oasis", "bg_mapa", "bg_hosp",
    "m1_a", "m1_b", "m3_a", "m3_b", "m4_a", "m4_b", "m5_a", "m5_b", "m6_a", "m6_b", "m7_0", "m7_1", "m8_a", "m9_a", "m9_b", "m10_a", "m11_a", "m12_a", "m12_b"];
  for (let k = 0; k < 24; k++) nomes.push(`m2_${k}`);
  const I = {};
  await Promise.all(nomes.map(async (n) => { I[n] = await carregar(`ia/${n}.png`); }));
  const tmp = canvas(W, H), tx = tmp.getContext("2d");
  const gr = canvas(1200, 2040), gx = gr.getContext("2d"), r0 = rng(9);
  const id = gx.createImageData(1200, 2040);
  for (let i = 0; i < id.data.length; i += 4) { const v = 128 + (r0() - 0.5) * 120; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  gx.putImageData(id, 0, 0);

  const cam = (s, fx, fy, ox = 0, oy = 0) => ctx.setTransform(s, 0, 0, s, fx - fx * s + ox, fy - fy * s + oy);
  const reset = () => { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = "none"; ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over"; };
  const placa = (img, blur = 0) => { ctx.filter = blur ? `blur(${blur}px)` : "none"; ctx.drawImage(img, (W - img.width) / 2, (H - img.height) / 2); ctx.filter = "none"; };
  const troca = (lista, t, x = 0, y = 0) => {
    let i = 0; while (i + 1 < lista.length && t >= lista[i + 1][0]) i++;
    const atual = lista[i][1];
    if (i > 0 && t - lista[i][0] < 0.07) { const a = (t - lista[i][0]) / 0.07; ctx.drawImage(I[lista[i - 1][1]], x, y); ctx.globalAlpha = a; ctx.drawImage(I[atual], x, y); ctx.globalAlpha = 1; }
    else ctx.drawImage(I[atual], x, y);
  };
  const piscar = (t, a, b, seed = 0) => { const k = (t + seed) % 3.1; return k > 2.95 ? b : a; };
  const poeira = (t, n, cor, seed, vx = 18, vy = -10, tam = 3) => {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const x = ((r() * W + t * vx * (0.5 + r())) % W + W) % W, y = ((r() * H + t * vy * (0.5 + r())) % H + H) % H;
      const a = 0.25 + 0.55 * Math.abs(Math.sin(t * (0.6 + r()) + i));
      ctx.fillStyle = cor.replace("A", a.toFixed(2)); ctx.beginPath(); ctx.arc(x, y, 1 + r() * tam, 0, 7); ctx.fill();
    }
  };
  // areia voando (riscos rápidos na horizontal)
  const ventania = (t, n, cor, seed, vel = 2600) => {
    const r = rng(seed);
    for (let i = 0; i < n; i++) {
      const y = r() * H, len = 60 + r() * 220, x = ((r() * 3000 + t * vel * (0.6 + r())) % 3000) - 600;
      ctx.strokeStyle = cor.replace("A", (0.15 + r() * 0.45).toFixed(2)); ctx.lineWidth = 1 + r() * 4;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + len, y + len * 0.06); ctx.stroke();
    }
  };
  const fundoBorrado = (img, blur, s, ox = 0, oy = 0) => { cam(s, 540, 960, ox, oy); placa(img, blur); reset(); };

  // ---- 1: largada (multidão) ----
  function p1(t) {
    const u = t / 2.35;
    cam(lerp(1.0, 1.1, easeIO(u)), 540, 1300, 0, 0); placa(I.bg_largada);
    reset(); poeira(t, 40, "rgba(255,240,210,A)", 1, 30, -6);
  }
  // ---- 2: close do Mauro na largada ----
  function p2(t) {
    const lt = t - 2.35, u = lt / 3.5;
    fundoBorrado(I.bg_largada, 14, 1.25, lerp(30, -30, u), 120);
    cam(lerp(1.0, 1.06, easeIO(u)), 540, 900, lerp(-10, 10, u), 0);
    ctx.drawImage(I[piscar(lt, "m1_a", "m1_b", 0.8)], 0, 0);
    reset(); poeira(t, 30, "rgba(255,240,210,A)", 2);
  }
  // ---- 3: correndo nas dunas ----
  function p3(t) {
    const lt = t - 5.85, k = Math.floor(lt * 12) % 24, fase = (Math.floor(lt * 12) / 12) * Math.PI * 2 * 1.5;
    const off = (lt * 260) % 1000;
    cam(1, 540, 900, Math.sin(lt * 9) * 4, 0);
    ctx.filter = "blur(8px)"; ctx.drawImage(I.bg_dunas, -off - 40, -100, 2400, 2134); ctx.filter = "none";
    raios(ctx, 800, -200, Math.PI * 0.62, 5, 2000, "rgba(255,240,210,A)", 0.3, rng(8), 100);
    cam(1, 540, 900, Math.sin(lt * 9) * 4, -Math.abs(Math.cos(fase)) * 30);
    ctx.drawImage(I[`m2_${k}`], 0, 0);
    reset(); poeira(t, 40, "rgba(255,236,200,A)", 3, -60, -4);
  }
  // ---- 4: plano aberto, a fila de corredores no deserto ----
  function p4(t) {
    const lt = t - 8.0, u = lt / 2.4;
    cam(1.0, 540, 960, lerp(250, -250, easeIO(u)), 0); ctx.drawImage(I.bg_dunas, -540, 0);
    // fila de corredores minúsculos subindo a crista
    for (let i = 0; i < 9; i++) {
      const d = ((i * 0.11 + lt * 0.05) % 1), x = lerp(-300, 1500, d), y = 1180 - Math.sin(d * Math.PI) * 120 + i * 4;
      figura(ctx, x, y, 0.16, { fase: lt * 11 + i, cor: ["#2f64a8", "#c8392e", "#e1b33f", "#3f8a5a"][i % 4] });
    }
    reset(); poeira(t, 30, "rgba(255,240,210,A)", 4);
  }
  // ---- 5: a tempestade de areia chegando ----
  function p5(t) {
    const lt = t - 10.4, u = lt / 2.5;
    cam(lerp(1.0, 1.15, easeIO(u)), 860, 1500, lerp(0, -40, u), 0); placa(I.bg_temp);
    reset();
    ctx.fillStyle = `rgba(150,90,50,${lerp(0, 0.35, u)})`; ctx.fillRect(0, 0, W, H);
    ventania(t, Math.floor(lerp(30, 140, u)), "rgba(200,140,90,A)", 5);
  }
  // ---- 6: rosto na tempestade ----
  function p6(t) {
    const lt = t - 12.9, tre = Math.sin(t * 40) * 5;
    ctx.fillStyle = "#b9814f"; ctx.fillRect(0, 0, W, H);
    fundoBorrado(I.bg_temp, 22, 1.4, -100, 0);
    ctx.fillStyle = "rgba(170,105,60,0.45)"; ctx.fillRect(0, 0, W, H);
    cam(1.05, 540, 900, tre, tre * 0.5);
    ctx.drawImage(I[Math.floor(lt * 5) % 2 ? "m3_b" : "m3_a"], 0, 0);
    reset(); ventania(t, 160, "rgba(225,170,110,A)", 6, 3200);
    ctx.fillStyle = "rgba(190,120,70,0.22)"; ctx.fillRect(0, 0, W, H);
  }
  // ---- 7: o vento parou; deserto vazio ----
  function p7(t) {
    const lt = t - 14.6, u = lt / 3.2;
    cam(lerp(1.0, 1.12, easeIO(u)), 600, 1450, 0, 0); placa(I.bg_vazio);
    reset();
    const b = ctx.createLinearGradient(0, 0, 0, 700); b.addColorStop(0, "rgba(255,255,245,0.35)"); b.addColorStop(1, "rgba(255,255,245,0)"); ctx.fillStyle = b; ctx.fillRect(0, 0, W, 700);
    poeira(t, 25, "rgba(255,246,220,A)", 7, 8, -4);
  }
  // ---- 8: olha para os lados, perdido ----
  function p8(t) {
    const lt = t - 17.8, u = lt / 2.8;
    fundoBorrado(I.bg_vazio, 16, 1.3, lerp(-60, 60, u), -100);
    cam(lerp(1.02, 1.1, easeIO(u)), 540, 900);
    troca([[0, "m4_a"], [19.35, "m4_b"]], t);
    reset(); poeira(t, 25, "rgba(255,246,220,A)", 8);
  }
  // ---- 9: puxa para trás: um homem sozinho no meio do nada ----
  function p9(t) {
    const lt = t - 20.6, u = lt / 1.35;
    const s = lerp(3.0, 1.0, easeIO(clamp(u)));
    cam(s, 600, 1420, 0, 0); placa(I.bg_vazio);
    reset(); poeira(t, 20, "rgba(255,246,220,A)", 9);
  }
  // ---- 10: bebe a própria urina ----
  function p10(t) {
    const lt = t - 21.95, u = lt / 3.0;
    fundoBorrado(I.bg_vazio, 14, 1.3, 0, -200);
    cam(lerp(1.0, 1.08, easeIO(u)), 540, 700);
    troca([[0, "m5_a"], [23.9, "m5_b"]], t);
    reset(); poeira(t, 25, "rgba(255,246,220,A)", 10);
  }
  // ---- 11: o santuário abandonado ----
  function p11(t) {
    const lt = t - 24.95, u = lt / 2.55;
    cam(lerp(1.0, 1.25, easeIO(u)), 640, 1080, 0, 0); placa(I.bg_sant);
    reset(); poeira(t, 30, "rgba(255,220,190,A)", 11);
  }
  // ---- 12: dentro, cheio de morcegos ----
  function p12(t) {
    const lt = t - 27.5, u = lt / 1.35;
    cam(lerp(1.08, 1.0, easeIO(u)), 600, 500, 0, 0); placa(I.bg_int);
    reset();
    const r = rng(12);
    for (let i = 0; i < 14; i++) {
      const sp = 0.6 + r(), x = ((r() * W + lt * 520 * sp * (i % 2 ? 1 : -1)) % (W + 200) + W + 200) % (W + 200) - 100, y = 300 + r() * 700 + Math.sin(lt * 6 + i) * 40;
      const asa = Math.sin(lt * 30 + i * 2) * 0.8, s = 0.6 + r() * 0.7;
      ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.fillStyle = "#120c12";
      for (const k of [-1, 1]) { ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(k * 40, -40 * asa, k * 80, -20 * asa); ctx.quadraticCurveTo(k * 50, 6, 0, 10); ctx.fill(); }
      ctx.beginPath(); ctx.ellipse(0, 4, 10, 14, 0, 0, 7); ctx.fill(); ctx.restore();
    }
    poeira(t, 20, "rgba(255,210,160,A)", 12, 6, -6);
  }
  // ---- 13: come os morcegos ----
  function p13(t) {
    const lt = t - 28.85, u = lt / 3.85;
    ctx.fillStyle = "#2b2230"; ctx.fillRect(0, 0, W, H);
    fundoBorrado(I.bg_int, 14, 1.4, 160, 300);
    cam(lerp(1.0, 1.1, easeIO(u)), 540, 760, 0, 0);
    troca([[0, "m6_a"], [30.95, "m6_b"]], t);
    reset();
    const g = ctx.createRadialGradient(780, 700, 50, 780, 700, 900); g.addColorStop(0, "rgba(255,200,140,0.18)"); g.addColorStop(1, "rgba(255,200,140,0)"); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    poeira(t, 20, "rgba(255,210,160,A)", 13, 4, -6);
  }
  // ---- 14: o avião passa bem em cima ----
  function p14(t) {
    const lt = t - 32.7, u = lt / 1.9;
    cam(1.0, 540, 960, 0, lerp(0, -40, u)); placa(I.bg_ceu);
    reset();
    const tre = Math.sin(t * 50) * 3 * smooth(0.4, 1.0, u) * (1 - smooth(1.3, 1.9, lt));
    ctx.save(); ctx.translate(lerp(-700, 1500, easeIO(u)) + tre, lerp(820, 640, u)); ctx.rotate(-0.08); ctx.scale(1.8, 1.8); ctx.drawImage(I.aviao, -350, -150); ctx.restore();
  }
  // ---- 15: fogueira, grita e acena ----
  function p15(t) {
    const lt = t - 34.6, u = lt / 3.3, tre = Math.sin(t * 35) * 4;
    fundoBorrado(I.bg_ceu, 10, 1.2, 0, 200);
    cam(lerp(1.0, 1.06, u), 540, 900, tre, 0);
    ctx.drawImage(I[Math.floor(lt * 3) % 2 ? "m7_1" : "m7_0"], 0, 0);
    reset();
    // fogueira e fumaça em primeiro plano
    const r = rng(15);
    for (let i = 0; i < 16; i++) { const a = (lt * 0.5 + i / 16) % 1; ctx.fillStyle = `rgba(80,70,70,${0.4 * (1 - a)})`; ctx.beginPath(); ctx.ellipse(260 + Math.sin(i + lt) * 60 + a * 120, 1900 - a * 1400, 80 + a * 200, 70 + a * 160, 0, 0, 7); ctx.fill(); }
    for (let i = 0; i < 9; i++) {
      const h = 220 + Math.sin(t * 13 + i * 2) * 60 + r() * 80, x = 150 + i * 30 + r() * 20;
      shape(ctx, [[x - 50, 1930], [x - 20, 1930 - h * 0.6], [x, 1930 - h], [x + 24, 1930 - h * 0.55], [x + 50, 1930]], i % 3 ? "#f28c28" : "#ffd04a", 2, { seed: i + Math.floor(t * 12) });
    }
  }
  // ---- 16: o avião vai embora ----
  function p16(t) {
    const lt = t - 37.9, u = lt / 1.65;
    cam(lerp(1.0, 1.05, u), 540, 960); placa(I.bg_ceu);
    reset();
    for (let i = 0; i < 12; i++) { const a = (lt * 0.25 + i / 12) % 1; ctx.fillStyle = `rgba(110,100,100,${0.35 * (1 - a)})`; ctx.beginPath(); ctx.ellipse(300 + a * 140, 1900 - a * 1300, 40 + a * 120, 40 + a * 100, 0, 0, 7); ctx.fill(); }
    ctx.save(); ctx.translate(lerp(620, 900, u), lerp(700, 600, u)); ctx.scale(lerp(0.35, 0.12, u), lerp(0.35, 0.12, u)); ctx.drawImage(I.aviao, -350, -150); ctx.restore();
    figura(ctx, 300, 1900, 0.55, { bracosUp: 1, fase: t * 3 });
  }
  // ---- 17: achou que era o fim ----
  function p17(t) {
    const lt = t - 39.55, u = lt / 2.25;
    fundoBorrado(I.bg_por, 12, 1.2, 0, 0);
    cam(lerp(1.06, 1.0, easeIO(u)), 540, 800);
    ctx.drawImage(I.m8_a, 0, 0);
    reset(); poeira(t, 20, "rgba(255,210,180,A)", 17, 4, -3);
  }
  // ---- 18: decide andar ----
  function p18(t) {
    const lt = t - 41.8, u = lt / 1.55;
    fundoBorrado(I.bg_noite, 12, 1.2, 0, -100);
    cam(lerp(1.0, 1.12, easeIO(u)), 540, 800);
    ctx.drawImage(I[piscar(lt, "m9_a", "m9_b", 2.2)], 0, 0);
    reset();
  }
  // ---- 19: anda de noite seguindo as nuvens ----
  function p19(t) {
    const lt = t - 43.35, u = lt / 3.65;
    cam(1.0, 540, 960, lerp(200, -200, u), 0); ctx.drawImage(I.bg_noite, -540, 0);
    reset();
    // silhueta caminhando na crista
    ctx.save(); ctx.filter = "brightness(0.18)";
    figura(ctx, lerp(380, 700, u), 1290 + Math.sin(u * 3) * 10, 0.42, { fase: lt * 7, costas: true });
    ctx.restore();
    poeira(t, 40, "rgba(230,240,255,A)", 19, 5, -2, 2);
  }
  // ---- 20: nove dias (sol e lua passando) ----
  function p20(t) {
    const lt = t - 47.0, u = lt / 2.95;
    cam(lerp(1.0, 1.15, u), 640, 900); placa(I.bg_pegadas);
    reset();
    const ciclo = (lt * 1.6) % 1; // dia → noite rápidos
    const noite = 0.6 * Math.pow(Math.sin(ciclo * Math.PI), 2);
    ctx.globalCompositeOperation = "multiply"; ctx.fillStyle = `rgba(${Math.round(lerp(255, 70, noite))},${Math.round(lerp(255, 80, noite))},${Math.round(lerp(255, 150, noite))},1)`; ctx.fillRect(0, 0, W, H);
    reset();
    const sx = lerp(-100, 1180, (lt * 1.6 + 0.5) % 1), sy = 700 - Math.sin(((lt * 1.6 + 0.5) % 1) * Math.PI) * 500;
    const g = ctx.createRadialGradient(sx, sy, 10, sx, sy, 300); g.addColorStop(0, `rgba(255,240,200,${0.7 * (1 - noite)})`); g.addColorStop(1, "rgba(255,240,200,0)"); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
  // ---- 21: a menina com as cabras ----
  function p21(t) {
    const lt = t - 49.95, u = lt / 2.65;
    cam(lerp(1.0, 1.22, easeIO(u)), 640, 1500, 0, 0); placa(I.bg_oasis);
    reset(); poeira(t, 25, "rgba(255,246,220,A)", 21);
  }
  // ---- 22: alívio ----
  function p22(t) {
    const lt = t - 52.6, u = lt / 2.4;
    fundoBorrado(I.bg_oasis, 16, 1.3, 0, -200);
    cam(lerp(1.0, 1.07, easeIO(u)), 540, 800);
    ctx.drawImage(I.m10_a, 0, 0);
    reset(); poeira(t, 25, "rgba(255,246,220,A)", 22);
  }
  // ---- 23: mapa — 300 km na direção errada, até a Argélia ----
  function p23(t) {
    const lt = t - 55.0, u = clamp(lt / 1.9);
    cam(lerp(1.0, 1.08, easeIO(clamp(lt / 2.75))), 600, 1000); placa(I.bg_mapa);
    reset();
    const rota = [[260, 1150], [340, 1040], [430, 980], [520, 910], [610, 800], [700, 730], [790, 660], [870, 590]];
    const n = 1 + Math.floor(u * (rota.length - 1)), fr = u * (rota.length - 1) - Math.floor(u * (rota.length - 1));
    const pts = rota.slice(0, n); if (n < rota.length) pts.push([lerp(rota[n - 1][0], rota[n][0], fr), lerp(rota[n - 1][1], rota[n][1], fr)]);
    ctx.setLineDash([26, 18]); ctx.lineWidth = 12; ctx.lineCap = "round"; ctx.strokeStyle = "#b3201a";
    ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = "#b3201a"; ctx.beginPath(); ctx.arc(260, 1150, 16, 0, 7); ctx.fill();
    const fim = pts[pts.length - 1];
    if (u >= 1) { const k = smooth(55.0 + 1.9, 55.0 + 2.2, t); ctx.save(); ctx.translate(fim[0], fim[1]); ctx.scale(k, k); ink(ctx, [[-26, -26], [26, 26]], 12, { color: "#b3201a", seed: 1 }); ink(ctx, [[26, -26], [-26, 26]], 12, { color: "#b3201a", seed: 2 }); ctx.restore(); }
    ctx.font = '800 58px "Jost"'; ctx.textAlign = "center"; ctx.lineJoin = "round";
    for (const [txt, x, y] of [["MARROCOS", 270, 1250], ["ARGÉLIA", 860, 500]]) { ctx.lineWidth = 10; ctx.strokeStyle = "#e6d0a2"; ctx.strokeText(txt, x, y); ctx.fillStyle = "#4a2a1a"; ctx.fillText(txt, x, y); }
  }
  // ---- 24: no hospital, 18 kg a menos ----
  function p24(t) {
    const lt = t - 57.75, u = lt / 1.9;
    fundoBorrado(I.bg_hosp, 10, 1.2, 0, 0);
    cam(lerp(1.08, 1.0, easeIO(u)), 540, 800);
    ctx.drawImage(I.m11_a, 0, 0);
    reset(); poeira(t, 20, "rgba(255,255,240,A)", 24, 4, -3);
  }
  // ---- 25: quatro anos depois, de volta à largada ----
  function p25(t) {
    const lt = t - 59.65, u = lt / 5.4;
    fundoBorrado(I.bg_largada, 14, 1.25, lerp(-30, 30, u), 150);
    ctx.save(); ctx.globalCompositeOperation = "screen"; const g = ctx.createRadialGradient(880, 500, 10, 880, 500, 800); g.addColorStop(0, "rgba(255,220,170,0.6)"); g.addColorStop(1, "rgba(255,200,150,0)"); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    cam(lerp(1.0, 1.08, easeIO(u)), 540, 820, 0, Math.sin(t * 2) * 3);
    ctx.drawImage(I[piscar(lt, "m12_a", "m12_b", 1.5)], 0, 0);
    reset(); poeira(t, 40, "rgba(255,236,200,A)", 25);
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
  const PLANOS = [p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11, p12, p13, p14, p15, p16, p17, p18, p19, p20, p21, p22, p23, p24, p25];
  return {
    quadro(t) {
      reset(); ctx.fillStyle = "#000"; ctx.fillRect(0, 0, W, H);
      let i = 0; while (i + 1 < CORTES.length - 1 && t >= CORTES[i + 1]) i++;
      ctx.save(); PLANOS[i](t); ctx.restore(); reset();
      for (const c of [5.85, 12.9, 32.7, 34.6, 52.6]) chicote(t, c);
      // flash branco quando o vento para, mergulhos no escuro e fim
      const fl = 1 - Math.abs(t - 14.6) / 0.25; if (fl > 0) { ctx.fillStyle = `rgba(255,250,235,${fl})`; ctx.fillRect(0, 0, W, H); }
      const esc = Math.max(1 - Math.abs(t - 39.55) / 0.2, 1 - Math.abs(t - 43.35) / 0.2, 1 - Math.abs(t - 57.75) / 0.18, smooth(64.4, 65.0, t), 1 - smooth(0, 0.25, t));
      if (esc > 0) { ctx.fillStyle = `rgba(0,0,0,${clamp(esc)})`; ctx.fillRect(0, 0, W, H); }
      pos(t);
      legenda(t);
    },
  };
}
