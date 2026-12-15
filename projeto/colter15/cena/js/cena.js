// Teste de estilo de 15 s: John Colter (1808). 5 planos, luz por capítulo, câmera sempre andando.
import { canvas, rng, lerp, clamp, smooth, easeIO, ink, shape } from "./util.js";
import { cabeca, corpoPreso, corredor, pernasLado } from "./personagem.js";
import { porDoSol, captor, floresta, chaoEspinhos, arbusto, rioNoite, troncos, raios } from "./cenarios.js";
import LEG from "./legendas.js";

const W = 1080, H = 1920;
export const DUR = 15.2;
const CORTES = [0, 4.35, 7.35, 9.42, 11.9, DUR];

export async function criarCena(cv) {
  const ctx = cv.getContext("2d");
  const B = {
    sol: porDoSol(), capE: captor(-1), capD: captor(1), flo: floresta(), chao: chaoEspinhos(),
    arb: [arbusto(1), arbusto(2), arbusto(3, ["#4f7a44", "#3b6236", "#77a05a"])], rio: rioNoite(), tr: troncos(),
  };
  const cc = canvas(W, H), cx = cc.getContext("2d"); // tela do personagem
  const tmp = canvas(W, H), tx = tmp.getContext("2d");
  // granulação
  const gr = canvas(1200, 2040), gx = gr.getContext("2d"), r0 = rng(9);
  const id = gx.createImageData(1200, 2040);
  for (let i = 0; i < id.data.length; i += 4) { const v = 128 + (r0() - 0.5) * 120; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  gx.putImageData(id, 0, 0);

  // pinta o personagem numa tela própria e aplica a luz da cena (tinta + luz de borda)
  function personagem(desenho, luz) {
    cx.setTransform(1, 0, 0, 1, 0, 0); cx.clearRect(0, 0, W, H);
    cx.save(); desenho(cx); cx.restore();
    // luz da cena por multiplicação (o preto continua preto), mantendo a silhueta
    if (!window.SEM_TINTA && (luz.mult || luz.grad)) {
      tx.setTransform(1, 0, 0, 1, 0, 0); tx.clearRect(0, 0, W, H);
      tx.globalCompositeOperation = "source-over"; tx.drawImage(cc, 0, 0);
      tx.globalCompositeOperation = "multiply";
      if (luz.mult) { tx.fillStyle = luz.mult; tx.fillRect(0, 0, W, H); }
      if (luz.grad) { tx.fillStyle = luz.grad(tx); tx.fillRect(0, 0, W, H); }
      tx.globalCompositeOperation = "destination-in"; tx.drawImage(cc, 0, 0);
      tx.globalCompositeOperation = "source-over";
      cx.clearRect(0, 0, W, H); cx.drawImage(tmp, 0, 0);
    }
    if (luz.borda && !window.SEM_BORDA) {
      // luz de borda: silhueta menos ela mesma deslocada
      tx.setTransform(1, 0, 0, 1, 0, 0); tx.clearRect(0, 0, W, H);
      tx.globalCompositeOperation = "source-over"; tx.drawImage(cc, 0, 0);
      tx.globalCompositeOperation = "source-in"; tx.fillStyle = luz.borda; tx.fillRect(0, 0, W, H);
      tx.globalCompositeOperation = "destination-out"; tx.drawImage(cc, luz.dx, luz.dy);
      tx.globalCompositeOperation = "source-over";
      cx.save(); cx.globalCompositeOperation = "source-atop"; cx.filter = "blur(2.5px)"; cx.globalAlpha = 0.8; cx.drawImage(tmp, 0, 0); cx.restore();
    }
    return cc;
  }

  function camera(s, fx, fy, ox = 0, oy = 0) {
    ctx.setTransform(s, 0, 0, s, fx - fx * s + ox, fy - fy * s + oy);
  }

  // ---------- plano 1: capturado ao pôr do sol ----------
  function p1(t) {
    const u = t / 4.35;
    const s = lerp(1.0, 1.08, easeIO(u));
    camera(s, 600, 760, lerp(10, -20, u), 0);
    ctx.filter = "blur(3px)"; ctx.drawImage(B.sol, -110, -90); ctx.filter = "none";
    raios(ctx, 900, 900, Math.PI * 0.92, 5, 1300, "rgba(255,214,170,A)", 0.25, rng(3), 70);
    const look = t < 1.2 ? 0 : t < 3.1 ? -0.9 : lerp(-0.9, 0, smooth(3.1, 3.4, t));
    const blink = t > 2.35 && t < 2.5 ? 1 : 0;
    const img = personagem((c) => {
      c.translate(600, 660 + Math.sin(t * 2.4) * 3); c.scale(1.02, 1.02); c.rotate(Math.sin(t * 0.9) * 0.012);
      corpoPreso(c, t);
      cabeca(c, { lookX: look, brow: -0.45, blink, eye: 0.32 });
    }, { mult: "#ffe2d2", borda: "rgba(255,220,160,0.75)", dx: -5, dy: 3,
         grad: (c) => { const g = c.createLinearGradient(200, 0, 1000, 0); g.addColorStop(0, "#d9b6c8"); g.addColorStop(1, "#ffffff"); return g; } });
    ctx.drawImage(img, 0, 0);
    // captores desfocados em primeiro plano
    ctx.filter = "blur(16px)";
    ctx.drawImage(B.capE, -330 + u * 20, 620, 700, 1400);
    ctx.drawImage(B.capD, 760 - u * 30, 560, 640, 1300);
    ctx.filter = "none";
  }

  // ---------- plano 2: close do rosto ----------
  function p2(t) {
    const lt = t - 4.35, u = lt / 3.0;
    const susto = smooth(6.62, 6.72, t);
    const s = lerp(1.0, 1.05, easeIO(u)) + susto * 0.07;
    const tre = susto * Math.sin(t * 60) * 4 * (1 - smooth(6.8, 7.1, t));
    camera(s, 540, 820, tre, 0);
    ctx.filter = "blur(18px)"; ctx.drawImage(B.sol, -700, -900, 2600, 4200); ctx.filter = "none";
    ctx.filter = "blur(24px)"; ctx.drawImage(B.capD, 700, 300, 900, 1800); ctx.filter = "none";
    const baixo = t < 5.75 ? smooth(4.5, 4.9, t) : 1 - smooth(5.75, 6.0, t);
    const img = personagem((c) => {
      c.translate(540, 860 + Math.sin(t * 2.4) * 4); c.scale(2.45, 2.45);
      corpoPreso(c, t);
      cabeca(c, {
        eye: lerp(lerp(0.32, 0.42, smooth(5.8, 6.2, t)), 1.15, susto), lookY: baixo * 0.9 - susto * 0.2, lookX: susto ? 0 : -0.15,
        brow: lerp(lerp(-0.3, 0.35, smooth(4.6, 5.0, t)), 1, susto), mouth: lerp(smooth(5.9, 6.2, t) * 0.12, 0.55, susto),
        shock: susto * (1 - smooth(7.0, 7.3, t) * 0.4), sweat: smooth(6.7, 6.9, t), blink: t > 5.05 && t < 5.16 ? 1 : 0,
      });
    }, { mult: "#fff0e6", borda: "rgba(255,220,160,0.7)", dx: -8, dy: 3,
         grad: (c) => { const g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "#ecd6df"); g.addColorStop(1, "#ffffff"); return g; } });
    ctx.drawImage(img, 0, 0);
  }

  // ---------- plano 3: pés descalços nos espinhos ----------
  function p3(t) {
    const lt = t - 7.35;
    const vel = 1150;
    camera(1, 540, 960, 0, Math.sin(lt * 20) * 3);
    const off = (lt * vel * 0.35) % 1800;
    ctx.filter = "blur(7px)"; ctx.drawImage(B.flo, -off - 300, -380, 3600, 1920); ctx.filter = "none";
    raios(ctx, 700, -200, Math.PI * 0.62, 6, 1900, "rgba(255,236,190,A)", 0.35, rng(5), 90);
    const go = (lt * vel) % 2000;
    ctx.drawImage(B.chao, -go, 1380, 4000, 700);
    const img = personagem((c) => { c.translate(560, 1470); c.scale(0.95, 0.95); pernasLado(c, lt * Math.PI * 2 * 1.7); },
      { mult: "#fff4e0", borda: "rgba(255,240,200,0.7)", dx: 5, dy: 5 });
    ctx.drawImage(img, 0, 0);
    // espinhos e arbustos passando rápido na frente
    ctx.filter = "blur(14px)";
    const f = (lt * 2600) % 2400;
    ctx.drawImage(B.arb[0], 1300 - f, 1450, 900, 760);
    ctx.drawImage(B.arb[1], 2500 - f, 1350, 900, 760);
    ctx.filter = "none";
  }

  // ---------- plano 4: correndo para a câmera, perseguidores ao fundo ----------
  function p4(t) {
    const lt = t - 9.42, u = lt / 2.48;
    const fase = lt * Math.PI * 2 * 1.6;
    camera(1, 540, 900, Math.sin(lt * 9) * 4, Math.abs(Math.sin(fase)) * 6);
    const z = lerp(1.25, 1.0, u);
    ctx.filter = "blur(9px)"; ctx.drawImage(B.flo, -1300 - (z - 1) * 900, -500 - (z - 1) * 600, 3600 * z, 1920 * z); ctx.filter = "none";
    // perseguidores pequenos no fundo
    ctx.save(); ctx.filter = "blur(3px)";
    for (let i = 0; i < 6; i++) {
      const px = 300 + i * 95 + Math.sin(i * 3) * 30, py = 1010 + Math.abs(Math.sin(lt * 9 + i)) * -8, sc = 0.9 + (i % 3) * 0.15;
      ctx.fillStyle = "#2a1c22"; ctx.beginPath(); ctx.ellipse(px, py - 46 * sc, 9 * sc, 11 * sc, 0, 0, 7); ctx.fill();
      ctx.fillRect(px - 12 * sc, py - 36 * sc, 24 * sc, 52 * sc);
      ctx.fillRect(px + 14 * sc, py - 90 * sc, 3, 110 * sc);
    }
    ctx.restore();
    raios(ctx, 800, -200, Math.PI * 0.66, 6, 2000, "rgba(255,226,200,A)", 0.4, rng(8), 100);
    const img = personagem((c) => {
      c.translate(540, 640); c.scale(1.12, 1.12);
      corredor(c, fase, { brow: -0.7, eye: 0.5, mouth: 0.35 + 0.15 * Math.sin(fase * 2), lookX: 0 });
    }, { mult: "#fff3e4", borda: "rgba(255,236,200,0.7)", dx: 5, dy: 5,
         grad: (c) => { const g = c.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "#ffffff"); g.addColorStop(1, "#c8c0e0"); return g; } });
    ctx.drawImage(img, 0, 0);
    // galhos passando para fora da tela (câmera recuando)
    ctx.filter = "blur(16px)";
    for (let k = 0; k < 2; k++) {
      const q = ((lt * 0.9 + k * 0.5) % 1), sc = lerp(0.8, 2.2, q);
      ctx.drawImage(B.arb[2], lerp(-200, -900, q), lerp(1250, 1500, q), 700 * sc, 600 * sc);
      ctx.drawImage(B.arb[k], lerp(700, 1300, q), lerp(1300, 1600, q), 700 * sc, 600 * sc);
    }
    ctx.filter = "none";
  }

  // ---------- plano 5: escondido no rio à noite ----------
  function p5(t) {
    const lt = t - 11.9, u = lt / 3.3;
    const s = lerp(1.0, 1.09, easeIO(u));
    camera(s, 480, 1150, 0, 0);
    ctx.drawImage(B.rio, -110, -90);
    // tochas dos guerreiros procurando na outra margem
    for (const [bx, k] of [[850, 0], [1010, 1]]) {
      const x = bx - lt * 30 * (k ? 1.4 : 1), y = 1000;
      const fl = 1 + Math.sin(t * 23 + k) * 0.08 + Math.sin(t * 13) * 0.05;
      const g = ctx.createRadialGradient(x, y, 2, x, y, 160 * fl);
      g.addColorStop(0, "rgba(255,230,160,1)"); g.addColorStop(0.15, "rgba(255,150,60,0.8)"); g.addColorStop(1, "rgba(255,110,40,0)");
      ctx.fillStyle = g; ctx.fillRect(x - 200, y - 200, 400, 400);
      ctx.fillStyle = "#120c14"; ctx.fillRect(x - 12, y + 10, 24, 50); ctx.beginPath(); ctx.ellipse(x - 4, y + 4, 9, 11, 0, 0, 7); ctx.fill();
      for (let i = 0; i < 9; i++) { ctx.fillStyle = `rgba(255,${140 + i * 8},60,${0.35 - i * 0.03})`; const w = 34 + Math.sin(t * 7 + i) * 10; ctx.fillRect(x - w / 2 + Math.sin(t * 3 + i * 2) * 8, 1070 + i * 26, w, 6); }
    }
    // reflexo da lua
    for (let i = 0; i < 26; i++) { const y = 1080 + i * 34, w = 90 + Math.sin(t * 2 + i * 1.7) * 40 + i * 4; ctx.fillStyle = `rgba(190,205,255,${0.45 - i * 0.015})`; ctx.fillRect(300 - w / 2 + Math.sin(t * 1.5 + i) * 14, y, w, 4); }
    // ondinhas
    ctx.strokeStyle = "rgba(120,145,215,0.55)"; ctx.lineWidth = 3;
    for (let i = 0; i < 40; i++) { const rr = rng(i); const y = 1120 + rr() * 950, x = rr() * 1300 + Math.sin(t + i) * 20; ctx.beginPath(); ctx.moveTo(x, y); ctx.quadraticCurveTo(x + 40, y - 6, x + 90, y); ctx.stroke(); }
    const look = lt < 0.6 ? 0 : lt < 2.0 ? lerp(0, 0.95, smooth(0.6, 0.9, lt)) : lerp(0.95, -0.2, smooth(2.2, 2.5, lt));
    const hx = 470, hy = 1170 + Math.sin(t * 1.6) * 6, sc = 1.25, agua = hy + 38 * sc;
    const img = personagem((c) => {
      c.translate(hx, hy); c.scale(sc, sc);
      cabeca(c, { wet: true, neck: false, lookX: look, brow: -0.35, eye: 0.42, blink: lt > 1.45 && lt < 1.58 ? 1 : 0 });
    }, { mult: "#8494d6", borda: "rgba(190,210,255,0.8)", dx: 5, dy: 6,
         grad: (c) => { const g = c.createLinearGradient(200, 0, 800, 0); g.addColorStop(0, "#ffffff"); g.addColorStop(0.55, "#ffffff"); g.addColorStop(1, "#ffc8a0"); return g; } });
    ctx.save(); ctx.beginPath(); ctx.rect(-200, -200, 1600, agua + 200); ctx.clip(); ctx.drawImage(img, 0, 0); ctx.restore();
    // reflexo da cabeça na água
    // anéis na água em volta da cabeça
    for (let k = 0; k < 3; k++) {
      const q = ((lt * 0.45 + k / 3) % 1);
      ctx.strokeStyle = `rgba(190,210,255,${0.6 * (1 - q)})`; ctx.lineWidth = 3;
      ctx.beginPath(); ctx.ellipse(hx, agua + 4, 200 + q * 260, 18 + q * 26, 0, 0, 7); ctx.stroke();
    }
    ink(ctx, [[hx - 210, agua + 2], [hx, agua - 4], [hx + 210, agua + 2]], 5, { seed: 3 });
    // troncos por cima (ele está escondido debaixo deles)
    ctx.filter = "blur(2px)"; ctx.drawImage(B.tr, -120, 380, 1400, 900); ctx.filter = "none";
    // névoa
    ctx.save(); ctx.filter = "blur(40px)"; ctx.fillStyle = "rgba(150,170,230,0.18)";
    ctx.beginPath(); ctx.ellipse(400 + lt * 40, 1100, 700, 90, 0, 0, 7); ctx.fill(); ctx.restore();
  }

  function legenda(t) {
    const L = LEG.find((l) => t >= l[0] && t < l[1]);
    if (!L) return;
    const k = clamp((t - L[0]) / 0.09);
    ctx.save();
    ctx.translate(540, 1500); ctx.scale(0.88 + 0.12 * k, 0.88 + 0.12 * k); ctx.globalAlpha = k;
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
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    // vinheta
    const v = ctx.createRadialGradient(540, 900, 500, 540, 960, 1250);
    v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(20,10,30,0.42)");
    ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
    // granulação
    const f = Math.floor(t * 24);
    ctx.save(); ctx.globalCompositeOperation = "overlay"; ctx.globalAlpha = 0.09;
    ctx.drawImage(gr, -((f * 37) % 120), -((f * 53) % 120)); ctx.restore();
  }

  // chicote de câmera entre os planos 2 e 3
  function chicote(t) {
    const a = 1 - Math.abs(t - 7.35) / 0.2;
    if (a <= 0) return;
    tx.setTransform(1, 0, 0, 1, 0, 0); tx.clearRect(0, 0, W, H); tx.drawImage(cv, 0, 0);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 0.16;
    for (let i = -6; i <= 6; i++) ctx.drawImage(tmp, i * 40 * a, 0);
    ctx.globalAlpha = 1;
  }

  return {
    quadro(t) {
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = "none"; ctx.globalAlpha = 1; ctx.globalCompositeOperation = "source-over";
      ctx.fillStyle = "#000"; ctx.fillRect(0, 0, W, H);
      if (t < CORTES[1]) p1(t); else if (t < CORTES[2]) p2(t); else if (t < CORTES[3]) p3(t); else if (t < CORTES[4]) p4(t); else p5(t);
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.filter = "none";
      chicote(t);
      pos(t);
      legenda(t);
    },
  };
}
