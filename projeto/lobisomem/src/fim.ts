
// ---------------- variedade: movimentos de câmera e transições (sem repetir em sequência) ----------------
{ const CICLO: Mov[] = ["in", "esq", "out", "dir", "fixo", "in", "dir", "out", "esq", "desce"];
  SH.forEach((s, i) => { if (s.mapa || s.e === "drone") return; if (s.m === "sobe") s.m = "in"; if (s.m === "desce" && s.e !== "alto" && s.e !== "multi") s.m = "out";
    const p1 = SH[i - 1], p2 = SH[i - 2]; if (p1 && !p1.mapa && p1.m === s.m) { s.m = CICLO.find((m, k) => m !== p1.m && m !== p2?.m && (k + i) % 3 !== 0 && (m !== "desce" || s.e === "geral" || s.e === "multi")) ?? "fixo"; } });
  const OPC: NonNullable<Plano["tr"]>[] = ["corte", "fade", "corte", "whip", "corte", "fade", "corte", "corte", "fade", "whip"];
  SH.forEach((s, i) => { if (i === 0 || s.tr) return; if (s.flash) s.tr = "flash"; else if (s.sepia) s.tr = "passado"; else if (s.mapa || SH[i - 1].mapa) s.tr = "fade"; else { let tr = OPC[i % OPC.length]; if (tr === SH[i - 1].tr && tr !== "corte") tr = "corte"; s.tr = tr; } }); }
// ---------------- tempos, câmeras e placas ----------------
SH.forEach((s, i) => { s.t0 = i === 0 ? 0 : s.at !== undefined ? s.at - 0.07 : (s.w ? W(s.f, s.w) : F(s.f)) - 0.07; });
for (let i = 1; i < SH.length; i++) if (SH[i].t0! <= SH[i - 1].t0! + 0.3) throw new Error(`plano ${i} (frase ${SH[i].f}) começa antes do anterior`);
SH.forEach((s, i) => { const capa = s.t0! > DUR; s.t1 = capa ? s.t0! + 6 : i + 1 < SH.length ? SH[i + 1].t0! : DUR + 1; s.cam = camDe(s, s.t0!, capa ? s.t1! : Math.min(s.t1!, DUR)); });
// câmera da placa: o ponto mais aberto do movimento, com o campo de visão aberto o bastante para cobrir TODO o caminho da
// câmera (golpes, tremidas e deslizes incluídos) nas duas profundidades das camadas — assim nunca aparece borda preta
SH.forEach((s) => { const T = (s.t0! > DUR ? s.t1! : Math.min(s.t1!, DUR)) - s.t0!, u = s.m === "in" || s.m === "desce" ? 0 : s.m === "out" || s.m === "sobe" ? 1 : 0.5, c = s.cam!(u, T * u), Pz = c.z, zs = s.zs ?? s.z, M = 1.3;
  const am: Cam[] = []; for (let i = 0; i <= 48; i++) { const uu = i / 48, k = s.cam!(uu, T * uu); am.push(k); }
  let tP = Math.tan((c.fov * Math.PI) / 360);
  for (let it = 0; it < 6; it++) { let need = Math.tan((c.fov * Math.PI) / 360);
    for (const zp of [zs, Pz + 0.5 * (zs - Pz)]) { const dP = zp - Pz; if (dP < 0.3) continue; const ycP = c.y + ((c.shift ?? 0) * dP * tP) / 960;
      for (const k of am) { const d = zp - k.z; if (d < 0.25) continue; const tc = Math.tan((k.fov * Math.PI) / 360), hw = d * tc + 0.04, hh = hw * (1080 / 1920), yc = k.y + ((k.shift ?? 0) * d * tc) / 960;
        const fr = zp === zs ? 1 : 0.8, nh = fr * (Math.abs(k.x - c.x) + hw) / (dP * M), nv = fr * (Math.abs(yc - ycP) + hh) / (dP * 1.75 * (1080 / 1920)); if (nh > need || nv > need) (s as any).dbg = [zp === zs ? 'b' : 'f', +nh.toFixed(2), +nv.toFixed(2), +k.z.toFixed(1), +Pz.toFixed(1)]; need = Math.max(need, nh, nv); } }
    tP = need * 1.03; }
  s.placa = { x: c.x, y: c.y, z: c.z, fov: (2 * Math.atan(tP) * 180) / Math.PI, shift: c.shift ?? 0 }; });
export const PLACAS = SH.map((s, i) => ({ i, set: s.set, cam: s.placa!, zs: s.zs ?? s.z, dbg: (s as any).dbg, m: s.m, e: s.e }));
export const INFO = SH.map((s) => ({ t0: +s.t0!.toFixed(3), set: s.set, e: s.e, tr: s.tr ?? "fade", flash: s.tr === "flash", wx: s.wx?.[0] ?? null, mapa: !!s.mapa, faixa: !!s.faixa, hits: (s.hits ?? []).length }));
export const MEIOS = SH.map((s) => +((s.t0! + Math.min(s.t1!, DUR)) / 2).toFixed(2));

const IMG = new Map<string, Promise<HTMLImageElement>>();
const img = (src: string) => { let p = IMG.get(src); if (!p) { p = new Promise((ok, erro) => { const im = new Image(); im.onload = () => ok(im); im.onerror = erro; im.src = src; }); IMG.set(src, p); } return p; };
const PRONTA = new Map<number, { b: HTMLImageElement; f: HTMLImageElement }>();
const carregar = async (i: number): Promise<void> => { try { await carregar0(i); } catch {} };
const carregar0 = async (i: number) => { if (PRONTA.has(i) || !SH[i] || !SH[i].set) return; const n = String(i).padStart(3, "0"); const [b, f] = await Promise.all([img(`placas/${n}_b.jpg`), img(`placas/${n}_f.png`)]); PRONTA.set(i, { b, f });
  for (const k of [...PRONTA.keys()]) if (k < i - 2) { PRONTA.delete(k); IMG.delete(`placas/${String(k).padStart(3, "0")}_b.jpg`); IMG.delete(`placas/${String(k).padStart(3, "0")}_f.png`); } };
const camada = (i: number, quem: "b" | "f", im: HTMLImageElement): Layer => {
  const s = SH[i], zs = s.zs ?? s.z, c = s.placa!, zp = quem === "b" ? zs : c.z + 0.5 * (zs - c.z), e = extensao(c, zp);
  return { key: `placa${i}${quem}`, z: zp, x0: e.x0, x1: e.x1, y0: e.y0, y1: e.y1, ppm: im.width / (e.x1 - e.x0), paint: (w) => { w.g.setTransform(1, 0, 0, 1, 0, 0); w.g.drawImage(im, 0, 0, w.g.canvas.width, w.g.canvas.height); } };
};
const desenha = (g: Ctx2, i: number, t: number) => {
  const sh = SH[i], lt = t - sh.t0!, u = clamp(lt / (sh.t1! - sh.t0!)), c = sh.cam!(u, lt);
  c.x += Math.sin(t * 0.7) * 0.012; c.y += Math.sin(t * 0.9 + 1) * 0.008;
  g.fillStyle = "#08060c"; g.fillRect(0, 0, VW, VH);
  const A = new Sc(t, lt, i);
  if (sh.mapa) { drawMapa(g, t, sh.mapa(t, lt)); sh.a(A, t, lt); A.A.sort((a, b) => b.z - a.z).forEach((it) => it.d(g, c)); A.fr.forEach((d) => d(g, c)); return; }
  const pl = PRONTA.get(i);
  if (pl) { const B = camada(i, "b", pl.b), Fr = camada(i, "f", pl.f); A.A.push({ z: 1e6, d: (gg, cc) => drawLayer(gg, cc, B) }); A.A.push({ z: Fr.z, d: (gg, cc) => drawLayer(gg, cc, Fr) }); }
  else A.fx(1e6, (gg) => { const gr = gg.createRadialGradient(VW / 2, VH * 0.55, 50, VW / 2, VH * 0.55, VW * 0.7); gr.addColorStop(0, "#2a2230"); gr.addColorStop(1, "#08060c"); gg.fillStyle = gr; gg.fillRect(0, 0, VW, VH); });
  sh.a(A, t, lt);
  if (A.bichos.length) { const zb = A.bichos.reduce((s, b) => s + b.z, 0) / A.bichos.length + 0.05; A.A.push({ z: zb, d: (gg, cc) => comContorno(gg, desenhaAnimais(A.bichos, cc), 3) }); }
  A.A.sort((a, b) => b.z - a.z).forEach((it) => it.d(g, c));
  if (sh.wx) weather(g, lt, sh.wx[0], sh.wx[1], sh.wx[2]);
  if (sh.set && ehNoite(sh.set)) { tint(g, "#3a4a80", 0.42, "multiply"); tint(g, "#141c40", 0.22, "lighten"); }
  else if (sh.set) { const lz = sh.set.split("@")[1]; if (lz === "tempestade" || lz === "cinza" || lz === "nublado" || lz === "nevoa" || lz === "misto") tint(g, "#5a6478", 0.28, "multiply"); if (lz === "sangue" || lz === "sangue2") tint(g, "#7a2a22", 0.22, "multiply"); }
  if (sh.hum) tint(g, sh.hum[0], sh.hum[1], "multiply");
  if (sh.sepia) { tint(g, "#c8a070", 0.42, "color"); tint(g, "#f0d8a8", 0.18, "multiply"); }
  A.fr.forEach((d) => d(g, c));
};
let BUF: HTMLCanvasElement | null = null, BUF2: HTMLCanvasElement | null = null, BLOOM: HTMLCanvasElement | null = null;
const tela = () => { const c = document.createElement("canvas"); c.width = VW; c.height = VH; return c; };
const DUR_TR: Record<string, number> = { corte: 0, fade: 0.35, flash: 0.14, whip: 0.3, passado: 1.1, escuro: 0.7 };
export const quadro = (g: Ctx2, t: number) => {
  let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1;
  desenha(g, i, t);
  const sh = SH[i], lt = t - sh.t0!, tr = sh.tr ?? "fade", dur = sh.fade ?? DUR_TR[tr] ?? 0.3, k = clamp(lt / Math.max(0.01, dur));
  const temAnterior = i > 0 && (PRONTA.has(i - 1) || SH[i - 1].mapa);
  if (k < 1 && temAnterior && tr !== "corte" && tr !== "escuro") {
    if (!BUF) BUF = tela(); const b = BUF.getContext("2d")!; b.setTransform(1, 0, 0, 1, 0, 0); desenha(b, i - 1, t);
    if (tr === "whip") { if (!BUF2) BUF2 = tela(); const n = BUF2.getContext("2d")!; n.drawImage(g.canvas, 0, 0); const e = smooth(k); g.fillStyle = "#000"; g.fillRect(0, 0, VW, VH);
      for (let j = 0; j < 4; j++) { const off = (j - 1.5) * 26 * Math.sin(Math.PI * k); g.globalAlpha = 0.28; g.drawImage(BUF, -e * VW + off, 0); g.drawImage(BUF2, (1 - e) * VW + off, 0); } g.globalAlpha = 1; }
    else if (tr === "passado") { if (!BUF2) BUF2 = tela(); const n = BUF2.getContext("2d")!; n.drawImage(g.canvas, 0, 0); const z = 1 + 0.14 * (1 - smooth(k));
      g.save(); g.translate(VW / 2, VH / 2); g.scale(z, z); g.drawImage(BUF2, -VW / 2, -VH / 2); g.restore();
      g.save(); g.globalAlpha = 1 - smooth(clamp(k * 1.6)); for (let y = 0; y < VH; y += 12) g.drawImage(BUF, 0, y, VW, 12, Math.sin(y * 0.03 + t * 9) * 30 * k, y, VW, 12); g.restore();
      tint(g, "#c8a070", 0.5 * (1 - k), "color"); glow(g, VW * (0.2 + 0.6 * k), VH * 0.5, VW * 0.6, "rgba(255,190,110,0.9)", 0.5 * Math.sin(Math.PI * k));
      g.fillStyle = `rgba(255,244,220,${0.45 * Math.max(0, 1 - k * 3)})`; g.fillRect(0, 0, VW, VH); }
    else { g.save(); g.globalAlpha = 1 - smooth(k); g.drawImage(BUF, 0, 0); g.restore(); }
  }
  if (tr === "flash" && lt < 0.35) { g.fillStyle = `rgba(255,246,228,${0.85 * (1 - lt / 0.35)})`; g.fillRect(0, 0, VW, VH); }
  if (tr === "escuro" && k < 1) { g.fillStyle = `rgba(0,0,0,${1 - smooth(k)})`; g.fillRect(0, 0, VW, VH); }
  const prox = SH[i + 1]; if (prox?.tr === "escuro" && prox.t0! - t < 0.35) { g.fillStyle = `rgba(0,0,0,${clamp(1 - (prox.t0! - t) / 0.35)})`; g.fillRect(0, 0, VW, VH); }
  // gradação nostálgica: brilho suave, tons quentes de filme antigo, pretos lavados, poeira e riscos, luz vazando
  if (!BLOOM) { BLOOM = document.createElement("canvas"); BLOOM.width = VW / 4; BLOOM.height = VH / 4; }
  const bl = BLOOM.getContext("2d")!; bl.filter = "blur(5px) brightness(1.25)"; bl.drawImage(g.canvas, 0, 0, VW / 4, VH / 4); bl.filter = "none";
  g.save(); g.globalCompositeOperation = "screen"; g.globalAlpha = 0.2; g.drawImage(BLOOM, 0, 0, VW, VH); g.restore();
  // gradação macabra: tons quentes de filme antigo, mas mais escuros e com contraste (sombras fundas)
  tint(g, "#ffcf8a", 0.12, "soft-light"); tint(g, "#b89060", 0.1, "color"); tint(g, "#6a5a5a", 0.2, "multiply"); tint(g, "#000000", 0.16, "soft-light"); tint(g, "#140c08", 0.06, "lighten");
  const vaz = 0.5 + 0.5 * Math.sin(t * 0.21 + 1.3); glow(g, VW * (0.05 + 0.9 * (0.5 + 0.5 * Math.sin(t * 0.07))), VH * 0.1, VW * 0.5, "rgba(255,170,90,0.6)", 0.09 * vaz);
  const fq = Math.floor(t * 24); g.save(); g.fillStyle = "rgba(30,20,12,0.55)"; for (let j = 0; j < 7; j++) { const h = hash(fq * 13 + j); if (h < 0.55) continue; g.beginPath(); g.arc(hash(fq + j * 7) * VW, hash(fq * 3 + j) * VH, 1 + hash(j + fq) * 2.5, 0, 7); g.fill(); }
  if (hash(fq * 0.37) > 0.82) { const x = hash(fq * 5.3) * VW; g.strokeStyle = "rgba(240,230,210,0.25)"; g.lineWidth = 1.2; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 6, VH); g.stroke(); } g.restore();
  post(g, t, 0.95);
  if (sh.faixa) { const kk = sh.faixa * smooth(clamp(lt / 0.5)); g.fillStyle = "#000"; g.fillRect(0, 0, VW, 130 * kk); g.fillRect(0, VH - 130 * kk, VW, 130 * kk); }
  // legenda das falas dos personagens
  const fl = FALAS.find((x) => t >= x.t0 - 0.05 && t <= x.t1 + 0.35); if (fl) { const a = clamp((t - fl.t0 + 0.05) / 0.2) * clamp((fl.t1 + 0.35 - t) / 0.25); g.save(); g.globalAlpha = a; g.font = 'italic bold 46px "DejaVu Serif", serif'; g.textAlign = "center"; g.textBaseline = "middle";
    const txt = "“" + fl.texto + "”", pal = txt.split(" "), lin: string[] = []; let cur = ""; for (const w0 of pal) { const tt = cur ? cur + " " + w0 : w0; if (g.measureText(tt).width > VW * 0.72 && cur) { lin.push(cur); cur = w0; } else cur = tt; } lin.push(cur);
    const w = Math.max(...lin.map((l) => g.measureText(l).width)), h = 58 * lin.length + 18, y0 = VH - 120 - h; g.fillStyle = "rgba(12,8,6,0.62)"; g.fillRect(VW / 2 - w / 2 - 34, y0, w + 68, h); g.fillStyle = "#f4e6c4"; lin.forEach((l, i) => g.fillText(l, VW / 2, y0 + 38 + i * 58)); g.restore(); }
  if (t < 0.5) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.5})`; g.fillRect(0, 0, VW, VH); }
  if (t > FIM_VOZ + 1.2 && t < DUR) { g.fillStyle = `rgba(0,0,0,${clamp((t - FIM_VOZ - 1.2) / 2.5)})`; g.fillRect(0, 0, VW, VH); }
};
/** antes de desenhar o quadro t, garante as placas do plano (e já pede as do próximo) */
export const preparar = async (t: number) => { await carregarMocap(); await carregarBichos(); let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1; await carregar(i); if (i > 0 && t - SH[i].t0! < 0.2) await carregar(i - 1); carregar(i + 1); };
(globalThis as any).VP = velPasso; (globalThis as any).DUR_CLIP = duracao;
