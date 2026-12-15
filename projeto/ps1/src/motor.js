// Motor "PS1": material com vértices tremendo (snap na grade de pixels), textura afim (entorta),
// luz por vértice, neblina linear, dithering 4x4 e cor em 15 bits. Tudo renderizado em 270x480
// e ampliado 4x sem suavizar no ffmpeg (1080x1920).
import * as THREE from "three";

export const W = 270, H = 480;

// ---------- aleatório com semente ----------
export function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => { s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
}

// ---------- uniforms compartilhados (luz do plano atual) ----------
export const SH = {
  lightDir: { value: new THREE.Vector3(0.3, -1, 0.2).normalize() },
  lightColor: { value: new THREE.Color(0.2, 0.22, 0.35) },
  ambient: { value: new THREE.Color(0.1, 0.1, 0.16) },
  fogColor: { value: new THREE.Color(0.05, 0.06, 0.12) },
  fogNear: { value: 4 },
  fogFar: { value: 40 },
  snapRes: { value: new THREE.Vector2(W / 1.0, H / 1.0) },
  plPos: { value: [0, 1, 2, 3].map(() => new THREE.Vector3(0, -999, 0)) },
  plCol: { value: [0, 1, 2, 3].map(() => new THREE.Color(0, 0, 0)) },
  plRange: { value: [1, 1, 1, 1] },
};

const VS = /* glsl */ `
uniform vec3 lightDir; uniform vec3 lightColor; uniform vec3 ambient;
uniform float fogNear; uniform float fogFar; uniform vec2 snapRes;
uniform vec3 plPos[4]; uniform vec3 plCol[4]; uniform float plRange[4];
uniform float unlit;
varying vec2 vUvA; varying float vW; varying vec3 vLight; varying float vFog;
void main(){
  vec4 wp = modelMatrix * vec4(position, 1.0);
  vec3 n = normalize(mat3(modelMatrix) * normal);
  vec3 L = ambient + lightColor * max(dot(n, -lightDir), 0.0);
  for (int i = 0; i < 4; i++) {
    vec3 d = plPos[i] - wp.xyz; float dist = length(d);
    float a = clamp(1.0 - dist / plRange[i], 0.0, 1.0); a *= a;
    L += plCol[i] * a * (0.35 + 0.65 * max(dot(n, d / max(dist, 0.001)), 0.0));
  }
  vLight = mix(L, vec3(1.0), unlit);
  vec4 vp = viewMatrix * wp;
  vec4 cp = projectionMatrix * vp;
  vec2 s = snapRes * 0.5;
  cp.xy = floor(cp.xy / cp.w * s + 0.5) / s * cp.w;
  gl_Position = cp;
  vUvA = uv * cp.w; vW = cp.w;
  vFog = clamp((-vp.z - fogNear) / (fogFar - fogNear), 0.0, 1.0);
}`;

const FS = /* glsl */ `
uniform sampler2D map; uniform float useMap; uniform vec3 color; uniform vec3 fogColor;
uniform float emissive; uniform float fogAmt;
varying vec2 vUvA; varying float vW; varying vec3 vLight; varying float vFog;
float bayer(vec2 p){
  int x = int(mod(p.x, 4.0)); int y = int(mod(p.y, 4.0)); int i = x + y * 4;
  float m[16] = float[16](0.,8.,2.,10.,12.,4.,14.,6.,3.,11.,1.,9.,15.,7.,13.,5.);
  return m[i] / 16.0;
}
void main(){
  vec2 uv = vUvA / vW;
  vec4 tex = useMap > 0.5 ? texture2D(map, uv) : vec4(1.0);
  if (tex.a < 0.5) discard;
  vec3 base = tex.rgb * color;
  vec3 c = base * vLight + base * emissive;
  c = mix(c, fogColor, vFog * fogAmt);
  c += (bayer(gl_FragCoord.xy) - 0.5) / 28.0;
  c = floor(clamp(c, 0.0, 1.0) * 31.0 + 0.5) / 31.0;
  gl_FragColor = vec4(c, 1.0);
}`;

const cacheMat = new Map();
export function mat(tex = null, color = 0xffffff, o = {}) {
  const key = (tex ? tex.uuid : "-") + "|" + color + "|" + JSON.stringify(o);
  if (cacheMat.has(key)) return cacheMat.get(key);
  const m = new THREE.ShaderMaterial({
    uniforms: {
      ...SH,
      map: { value: tex }, useMap: { value: tex ? 1 : 0 },
      color: { value: new THREE.Color(color) },
      emissive: { value: o.emissive ?? 0 },
      unlit: { value: o.unlit ?? 0 },
      fogAmt: { value: o.fogAmt ?? 1 },
    },
    vertexShader: VS, fragmentShader: FS,
    side: o.double ? THREE.DoubleSide : THREE.FrontSide,
  });
  cacheMat.set(key, m);
  return m;
}
// material próprio (não compartilhado) para animar emissive/cor
export function matSolo(tex, color, o = {}) {
  return mat(tex, color, { ...o, solo: Math.random() });
}

// ---------- texturas pequenas feitas por código ----------
export function tex(w, h, draw, rep = [1, 1]) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const g = c.getContext("2d"); draw(g, w, h);
  const t = new THREE.CanvasTexture(c);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]);
  t.colorSpace = THREE.NoColorSpace;
  return t;
}
const hx = (r, g, b) => `rgb(${r | 0},${g | 0},${b | 0})`;
export function noise(g, w, h, [r, gg, b], amp, seed = 1, px = 1) {
  const R = rng(seed);
  for (let y = 0; y < h; y += px) for (let x = 0; x < w; x += px) {
    const k = (R() - 0.5) * amp;
    g.fillStyle = hx(r + k, gg + k, b + k); g.fillRect(x, y, px, px);
  }
}
export function stains(g, w, h, col, n, seed = 2, alpha = 0.25) {
  const R = rng(seed); g.fillStyle = col;
  for (let i = 0; i < n; i++) {
    g.globalAlpha = alpha * R();
    const x = R() * w, y = R() * h, rr = 2 + R() * w * 0.2;
    g.fillRect(x - rr / 2, y, rr, rr * (0.6 + R() * 1.5));
  }
  g.globalAlpha = 1;
}

// ---------- geometria ----------
export function box(w, h, d, m, x = 0, y = 0, z = 0, parent) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
  mesh.position.set(x, y, z); if (parent) parent.add(mesh); return mesh;
}
// caixa com UV em metros (textura repete pelo tamanho)
export function boxM(w, h, d, m, x = 0, y = 0, z = 0, parent, escala = 1) {
  const g = new THREE.BoxGeometry(w, h, d, Math.max(1, Math.round(w / 2)), Math.max(1, Math.round(h / 2)), Math.max(1, Math.round(d / 2)));
  const uv = g.attributes.uv, pos = g.attributes.position, nor = g.attributes.normal;
  for (let i = 0; i < uv.count; i++) {
    const nx = Math.abs(nor.getX(i)), ny = Math.abs(nor.getY(i));
    const px = pos.getX(i) + w / 2, py = pos.getY(i) + h / 2, pz = pos.getZ(i) + d / 2;
    if (nx > 0.5) uv.setXY(i, pz / escala, py / escala);
    else if (ny > 0.5) uv.setXY(i, px / escala, pz / escala);
    else uv.setXY(i, px / escala, py / escala);
  }
  const mesh = new THREE.Mesh(g, m); mesh.position.set(x, y, z); if (parent) parent.add(mesh); return mesh;
}
export function plane(w, h, m, seg = 1, rep = null) {
  const g = new THREE.PlaneGeometry(w, h, seg, seg);
  if (rep) { const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * rep[0], uv.getY(i) * rep[1]); }
  return new THREE.Mesh(g, m);
}
export function cyl(rt, rb, h, seg, m, x = 0, y = 0, z = 0, parent) {
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m);
  mesh.position.set(x, y, z); if (parent) parent.add(mesh); return mesh;
}

// ---------- texto pixelado (fonte limiarizada, sem suavização) ----------
export function textoPixel(g, str, x, y, px, cor = "#fff", alinhar = "left", sombra = "#000") {
  const c = document.createElement("canvas"); c.width = 400; c.height = px * 2;
  const k = c.getContext("2d");
  k.font = `bold ${px}px "DejaVu Sans Mono", monospace`; k.textBaseline = "top"; k.fillStyle = "#fff";
  k.fillText(str, 0, Math.round(px * 0.35));
  const tw = Math.ceil(k.measureText(str).width);
  const img = k.getImageData(0, 0, c.width, c.height);
  let x0 = alinhar === "center" ? x - tw / 2 : alinhar === "right" ? x - tw : x;
  x0 = Math.round(x0);
  for (const [cc, dx, dy] of [[sombra, 1, 1], [cor, 0, 0]]) {
    g.fillStyle = cc;
    for (let yy = 0; yy < c.height; yy++) for (let xx = 0; xx < tw; xx++)
      if (img.data[(yy * c.width + xx) * 4 + 3] > 110) g.fillRect(x0 + xx + dx, y + yy + dy - Math.round(px * 0.35), 1, 1);
  }
}

// ---------- utilidades de tempo ----------
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
export const seg = (t, a, b) => ease((t - a) / (b - a));
