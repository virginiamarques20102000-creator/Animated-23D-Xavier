// Motor "low poly nostálgico": resolução cheia 1080x1920 com anti-aliasing, polígonos facetados
// (flatShading), texturas pequenas sem suavização (pixeladas como nos jogos de PS1), neblina, sombras.
import * as THREE from "three";

export const W = 1080, H = 1920;

export function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}

export function tex(w, h, draw, rep = [1, 1]) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestMipmapLinearFilter; t.generateMipmaps = true;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
const cc = (r, g, b) => `rgb(${r | 0},${g | 0},${b | 0})`;
export function noise(g, w, h, [r, gg, b], amp, seed = 1, px = 1) {
  const R = rng(seed);
  for (let y = 0; y < h; y += px) for (let x = 0; x < w; x += px) {
    const k = (R() - 0.5) * amp; g.fillStyle = cc(r + k, gg + k, b + k); g.fillRect(x, y, px, px);
  }
}
export function stains(g, w, h, col, n, seed = 2, alpha = 0.25) {
  const R = rng(seed); g.fillStyle = col;
  for (let i = 0; i < n; i++) {
    g.globalAlpha = alpha * R(); const x = R() * w, y = R() * h, rr = 2 + R() * w * 0.2;
    g.fillRect(x - rr / 2, y, rr, rr * (0.6 + R() * 1.5));
  }
  g.globalAlpha = 1;
}

const cache = new Map();
let FLAT = true;
// estilo PS2 liso (sombreado suave, formas redondas): chamar padraoLiso(true) ANTES de criar os objetos
export function padraoLiso(v = true) { FLAT = !v; }
export const ehLiso = () => !FLAT;
export function mat(t = null, color = 0xffffff, o = {}) {
  const key = (t ? t.uuid : "-") + color + JSON.stringify(o) + FLAT;
  if (cache.has(key) && !o.solo) return cache.get(key);
  const m = o.basic
    ? new THREE.MeshBasicMaterial({ map: t, color, fog: o.fog ?? true, side: o.double ? THREE.DoubleSide : THREE.FrontSide, transparent: !!o.transp, opacity: o.opacity ?? 1, depthWrite: !o.transp })
    : new THREE.MeshLambertMaterial({ map: t, color, flatShading: o.flat ?? FLAT, emissive: o.emissive ?? 0x000000, emissiveIntensity: o.ei ?? 1, side: o.double ? THREE.DoubleSide : THREE.FrontSide, transparent: !!o.transp, opacity: o.opacity ?? 1 });
  if (o.emissiveMap) m.emissiveMap = t;
  cache.set(key, m); return m;
}

function sombra(m, c = true, r = true) { m.castShadow = c; m.receiveShadow = r; return m; }
export function box(w, h, d, m, x = 0, y = 0, z = 0, parent, s = true) {
  const mesh = sombra(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m), s, true);
  mesh.position.set(x, y, z); if (parent) parent.add(mesh); return mesh;
}
// caixa com UV em metros
export function boxM(w, h, d, m, x = 0, y = 0, z = 0, parent, escala = 1, s = true) {
  const g = new THREE.BoxGeometry(w, h, d);
  const uv = g.attributes.uv, pos = g.attributes.position, nor = g.attributes.normal;
  for (let i = 0; i < uv.count; i++) {
    const nx = Math.abs(nor.getX(i)), ny = Math.abs(nor.getY(i));
    const px = pos.getX(i) + w / 2, py = pos.getY(i) + h / 2, pz = pos.getZ(i) + d / 2;
    if (nx > 0.5) uv.setXY(i, pz / escala, py / escala); else if (ny > 0.5) uv.setXY(i, px / escala, pz / escala); else uv.setXY(i, px / escala, py / escala);
  }
  const mesh = sombra(new THREE.Mesh(g, m), s, true); mesh.position.set(x, y, z); if (parent) parent.add(mesh); return mesh;
}
export function plane(w, h, m, rep = null, seg = 1) {
  const g = new THREE.PlaneGeometry(w, h, seg, seg);
  if (rep) { const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * rep[0], uv.getY(i) * rep[1]); }
  const m2 = new THREE.Mesh(g, m); m2.receiveShadow = true; return m2;
}
export function cyl(rt, rb, h, seg, m, x = 0, y = 0, z = 0, parent) {
  const mesh = sombra(new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m));
  mesh.position.set(x, y, z); if (parent) parent.add(mesh); return mesh;
}
export function esfera(r, ws, hs, m, x = 0, y = 0, z = 0, parent, esc = [1, 1, 1]) {
  const mesh = sombra(new THREE.Mesh(new THREE.SphereGeometry(r, ws, hs), m));
  mesh.position.set(x, y, z); mesh.scale.set(...esc); if (parent) parent.add(mesh); return mesh;
}

// céu de nuvens pixeladas (64x48), em esfera grande
export function ceu(cores, seed = 5, estrelas = 0) {
  const t = tex(256, 128, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    cores.forEach(([p, c]) => gr.addColorStop(p, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const R = rng(seed);
    for (let i = 0; i < 900; i++) {
      const y = h * (0.12 + R() * 0.4), x = R() * w, l = 6 + R() * 40;
      g.globalAlpha = 0.05 + R() * 0.14; g.fillStyle = R() < 0.55 ? "#1a0400" : "#ffcf90"; g.fillRect(x, y, l, 1 + (R() * 3 | 0));
    }
    g.globalAlpha = 1; g.fillStyle = "#e8e0ff";
    for (let i = 0; i < estrelas; i++) g.fillRect(R() * w | 0, R() * h * 0.3 | 0, 1, 1);
  });
  t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
  const m = new THREE.Mesh(new THREE.SphereGeometry(400, 24, 12), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, fog: false }));
  return m;
}

// texto pixelado: desenha pequeno e amplia sem suavizar (nítido)
export function textoPixel(g, str, x, y, px, escala, cor = "#fff", alinhar = "center") {
  const c = document.createElement("canvas"); c.width = 600; c.height = px * 2;
  const k = c.getContext("2d");
  k.font = `bold ${px}px "DejaVu Sans Mono", monospace`; k.textBaseline = "top"; k.fillStyle = "#fff";
  const off = Math.round(px * 0.35); k.fillText(str, 0, off);
  const tw = Math.ceil(k.measureText(str).width);
  const img = k.getImageData(0, 0, c.width, c.height);
  const x0 = alinhar === "center" ? x - (tw * escala) / 2 : x;
  for (const [col, d] of [["rgba(0,0,0,0.85)", escala], [cor, 0]]) {
    g.fillStyle = col;
    for (let yy = 0; yy < c.height; yy++) for (let xx = 0; xx < tw; xx++)
      if (img.data[(yy * c.width + xx) * 4 + 3] > 110) g.fillRect(Math.round(x0 + xx * escala + d), Math.round(y + (yy - off) * escala + d), escala, escala);
  }
}

export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
export const seg = (t, a, b) => ease((t - a) / (b - a));
