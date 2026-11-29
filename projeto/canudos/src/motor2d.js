// Motor 2.5D em canvas: o cenário é feito de PLANOS PINTADOS (em metros) colocados em profundidades z.
// A câmera é uma perspectiva simples (x, y, z, fov): cada plano escala por f/(z - zc) e se move com paralaxe real.
// Desfoque de fundo por distância ao foco (versões pré-desfocadas em cache), chão em faixas de perspectiva,
// bonecos (o mesmo desenho aprovado) como planos com sombra no chão e tinta da luz da cena.
// ~0,1–0,4 s por quadro, contra ~6,5 s do mundo 3D.

export const W = 1080, H = 1920;

export class Plano {
  // pintar(g, pxPorMetro) desenha numa tela de larguraM x alturaM metros; âncora = pé no centro embaixo
  constructor({ x = 0, y = 0, z = 10, larguraM, alturaM, pintar, ppm = 120, ancora = "base" }) {
    Object.assign(this, { x, y, z, larguraM, alturaM, ancora });
    this.c = document.createElement("canvas");
    this.c.width = Math.ceil(larguraM * ppm); this.c.height = Math.ceil(alturaM * ppm);
    const g = this.c.getContext("2d"); g.scale(ppm, ppm); pintar(g, ppm, this); this.ppm = ppm;
    this.blur = new Map();
  }
  versao(b) { // desfoque em degraus (0, 2, 4, 8, 16 px na resolução do plano)
    const k = b < 1 ? 0 : b < 3 ? 2 : b < 6 ? 4 : b < 12 ? 8 : 16;
    if (!k) return this.c;
    if (!this.blur.has(k)) { const c = document.createElement("canvas"); c.width = this.c.width; c.height = this.c.height; const g = c.getContext("2d"); g.filter = `blur(${k}px)`; g.drawImage(this.c, 0, 0); this.blur.set(k, c); }
    return this.blur.get(k);
  }
}

export class Camera {
  constructor() { this.x = 0; this.y = 1.6; this.z = -6; this.fov = 40; this.roll = 0; this.alvoY = 1.2; this.ox = 0; this.oy = 0; }
  get f() { return (H / 2) / Math.tan((this.fov * Math.PI) / 360); }
  // inclinação simples: o horizonte desloca conforme o alvo (olhar para baixo/cima)
  get hz() { return H / 2 + (this.y - this.alvoY) * this.f / 8 + this.oy; }
  proj(x, y, z) { const d = z - this.z; if (d <= 0.05) return null; const s = this.f / d; return { x: W / 2 + (x - this.x) * s + this.ox, y: this.hz - (y - this.y) * s, s, d }; }
}

export function desenharPlano(g, cam, p, foco, abertura) {
  const pr = cam.proj(p.x, p.y, p.z); if (!pr) return;
  const w = p.larguraM * pr.s, h = p.alturaM * pr.s;
  if (pr.x + w / 2 < -200 || pr.x - w / 2 > W + 200) return;
  const desf = abertura * Math.abs(1 / pr.d - 1 / foco) * 900;   // círculo de confusão (px na tela)
  const img = p.versao(desf * p.c.width / Math.max(w, 1));
  const top = p.ancora === "base" ? pr.y - h : pr.y - h / 2;
  g.drawImage(img, pr.x - w / 2, top, w, h);
}

// chão em perspectiva: faixas horizontais de uma textura de chão, do horizonte até a câmera
export function desenharChao(g, cam, tex, corNevoa, zMax = 200, texM = 2.5) {
  const hz = cam.hz;
  for (let sy = Math.max(0, Math.floor(hz)); sy < H; sy += 3) {
    const dy = sy - hz; if (dy <= 0) continue;
    const d = (cam.y * cam.f) / dy; if (d > zMax) continue;
    const z = cam.z + d, larguraM = (W / cam.f) * d;
    const u0 = ((cam.x - larguraM / 2 - cam.ox * d / cam.f) / texM) * tex.width, du = (larguraM / texM) * tex.width;
    const v = ((((z / texM) % 1) + 1) % 1) * (tex.height - 3);
    drawFaixa(g, tex, u0, v, du, sy);
  }
  // névoa do horizonte
  const gr = g.createLinearGradient(0, hz - 10, 0, hz + 260); gr.addColorStop(0, corNevoa); gr.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = gr; g.fillRect(0, hz - 10, W, 270);
}
function drawFaixa(g, tex, u0, v, du, sy) {
  const tw = tex.width; let u = ((u0 % tw) + tw) % tw, x = 0; const k = W / du;
  while (x < W) { const seg = Math.min(tw - u, (W - x) / k); g.drawImage(tex, u, v, Math.max(1, seg), 3, x, sy, seg * k + 1, 3); x += seg * k; u = 0; }
}

// curva da câmera: chaves que saem rápido e freiam (como no motor 3D)
export const expoOut = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : (1 - Math.pow(2, -10 * u)) / (1 - Math.pow(2, -10)));
export function chaves(ini, ks) {
  return (t) => {
    const c = { ...ini };
    for (let i = 0; i < ks.length; i++) {
      const k = ks[i]; if (t < k.t) break;
      const d = k.d ?? 0.55, nx = ks[i + 1] ? ks[i + 1].t : k.t + d * 3;
      const e = k.lin ? Math.min(1, (t - k.t) / d) : 0.88 * expoOut((t - k.t) / d) + 0.12 * Math.min(1, (t - k.t) / Math.max(nx - k.t, d));
      for (const n of ["x", "y", "z", "fov", "alvoY", "fy", "fz", "yf"]) if (k[n] !== undefined) c[n] = c[n] + (k[n] - c[n]) * e;
    }
    return c;
  };
}
