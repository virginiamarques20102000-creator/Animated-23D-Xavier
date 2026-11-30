
// ---------------- tempos, câmeras e placas ----------------
SH.forEach((s, i) => { s.t0 = i === 0 ? 0 : (s.w ? W(s.f, s.w) : F(s.f)) - 0.07; });
for (let i = 1; i < SH.length; i++) if (SH[i].t0! <= SH[i - 1].t0! + 0.3) throw new Error(`plano ${i} (frase ${SH[i].f}) começa antes do anterior`);
SH.forEach((s, i) => { s.t1 = i + 1 < SH.length ? SH[i + 1].t0! : DUR + 1; s.cam = camDe(s, s.t0!, Math.min(s.t1!, DUR)); });
// câmera da placa: o ponto mais aberto do movimento
SH.forEach((s) => { const T = Math.min(s.t1!, DUR) - s.t0!, u = s.m === "in" || s.m === "desce" ? 0 : s.m === "out" || s.m === "sobe" ? 1 : 0.5, c = s.cam!(u, T * u); s.placa = { x: c.x, y: c.y, z: c.z, fov: c.fov + (s.m === "esq" || s.m === "dir" || s.m === "voa" ? 6 : 0), shift: c.shift ?? 0 }; });
export const PLACAS = SH.map((s, i) => ({ i, set: s.set, cam: s.placa!, zs: s.zs ?? s.z }));
export const INFO = SH.map((s) => ({ t0: +s.t0!.toFixed(3), set: s.set, e: s.e, flash: !!s.flash, wx: s.wx?.[0] ?? null, mapa: !!s.mapa, faixa: !!s.faixa, hits: (s.hits ?? []).length }));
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
  const A = new Sc(t);
  if (sh.mapa) { drawMapa(g, t, sh.mapa(t, lt)); sh.a(A, t, lt); A.A.sort((a, b) => b.z - a.z).forEach((it) => it.d(g, c)); A.fr.forEach((d) => d(g, c)); return; }
  const pl = PRONTA.get(i);
  if (pl) { const B = camada(i, "b", pl.b), Fr = camada(i, "f", pl.f); A.A.push({ z: 1e6, d: (gg, cc) => drawLayer(gg, cc, B) }); A.A.push({ z: Fr.z, d: (gg, cc) => drawLayer(gg, cc, Fr) }); }
  else A.fx(1e6, (gg) => { const gr = gg.createRadialGradient(VW / 2, VH * 0.55, 50, VW / 2, VH * 0.55, VW * 0.7); gr.addColorStop(0, "#2a2230"); gr.addColorStop(1, "#08060c"); gg.fillStyle = gr; gg.fillRect(0, 0, VW, VH); });
  sh.a(A, t, lt);
  A.A.sort((a, b) => b.z - a.z).forEach((it) => it.d(g, c));
  if (sh.wx) weather(g, lt, sh.wx[0], sh.wx[1], sh.wx[2]);
  if (sh.set && ehNoite(sh.set)) tint(g, "#2a3a7a", 0.3, "multiply");
  if (sh.hum) tint(g, sh.hum[0], sh.hum[1], "multiply");
  if (sh.sepia) { tint(g, "#c8a070", 0.42, "color"); tint(g, "#f0d8a8", 0.18, "multiply"); }
  A.fr.forEach((d) => d(g, c));
};
let BUF: HTMLCanvasElement | null = null;
export const quadro = (g: Ctx2, t: number) => {
  let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1;
  desenha(g, i, t);
  const sh = SH[i], f = sh.fade ?? 0.14, lt = t - sh.t0!;
  if (f && i > 0 && lt < f && (PRONTA.has(i - 1) || SH[i - 1].mapa)) { if (!BUF) { BUF = document.createElement("canvas"); BUF.width = VW; BUF.height = VH; } const b = BUF.getContext("2d")!; b.setTransform(1, 0, 0, 1, 0, 0); desenha(b, i - 1, t); g.save(); g.globalAlpha = 1 - smooth(lt / f); g.drawImage(BUF, 0, 0); g.restore(); }
  if (sh.flash && lt < 0.35) { g.fillStyle = `rgba(255,246,228,${0.85 * (1 - lt / 0.35)})`; g.fillRect(0, 0, VW, VH); }
  // gradação nostálgica: tons quentes, pretos levemente lavados, vazamento de luz suave nos cantos
  tint(g, "#ffd9a0", 0.1, "soft-light"); tint(g, "#1a1008", 0.05, "lighten");
  const vaz = 0.5 + 0.5 * Math.sin(t * 0.21 + 1.3); glow(g, VW * (0.05 + 0.9 * (0.5 + 0.5 * Math.sin(t * 0.07))), VH * 0.1, VW * 0.45, "rgba(255,170,90,0.5)", 0.07 * vaz);
  post(g, t, 0.5);
  if (sh.faixa) { const k = sh.faixa * smooth(clamp(lt / 0.5)); g.fillStyle = "#000"; g.fillRect(0, 0, VW, 130 * k); g.fillRect(0, VH - 130 * k, VW, 130 * k); }
  if (t < 0.5) { g.fillStyle = `rgba(0,0,0,${1 - t / 0.5})`; g.fillRect(0, 0, VW, VH); }
  if (t > FIM_VOZ + 1.2) { g.fillStyle = `rgba(0,0,0,${clamp((t - FIM_VOZ - 1.2) / 2.5)})`; g.fillRect(0, 0, VW, VH); }
};
/** antes de desenhar o quadro t, garante as placas do plano (e já pede as do próximo) */
export const preparar = async (t: number) => { let i = SH.findIndex((s) => t >= s.t0! && t < s.t1!); if (i < 0) i = SH.length - 1; await carregar(i); if (i > 0 && t - SH[i].t0! < 0.2) await carregar(i - 1); carregar(i + 1); };
