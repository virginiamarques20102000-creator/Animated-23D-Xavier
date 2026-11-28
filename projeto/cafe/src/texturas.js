// Texturas pintadas por código (canvas), todas determinísticas.
import * as THREE from "three";
import { fbm, vnoise, hash, clamp, lerp } from "./util.js";

const cv = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
const mix3 = (a, b, u) => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];
const hex = (s) => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)];

function texDe(c, { rep = 1, srgb = true, aniso = 8 } = {}) {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rep, rep);
  t.anisotropy = aniso;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  return t;
}

// normal map a partir de uma função altura (periódica)
function normalDe(N, alt, forca) {
  const c = cv(N, N), g = c.getContext("2d"), im = g.createImageData(N, N);
  const H = new Float32Array(N * N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) H[y * N + x] = alt(x, y);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const hx = H[y * N + ((x + 1) % N)] - H[y * N + ((x - 1 + N) % N)];
    const hy = H[((y + 1) % N) * N + x] - H[((y - 1 + N) % N) * N + x];
    let nx = -hx * forca, ny = -hy * forca, nz = 1; const l = Math.hypot(nx, ny, nz);
    const i = (y * N + x) * 4;
    im.data[i] = (nx / l * 0.5 + 0.5) * 255; im.data[i + 1] = (ny / l * 0.5 + 0.5) * 255; im.data[i + 2] = (nz / l * 0.5 + 0.5) * 255; im.data[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  return c;
}

// chão do sertão: terra avermelhada, manchas, pedrinhas
export function texChao() {
  const N = 512, P = 8, c = cv(N, N), g = c.getContext("2d"), im = g.createImageData(N, N);
  const A = hex("#b08a68"), B = hex("#7c5c44"), C = hex("#c9ad8c");
  const alt = (x, y) => {
    const u = x / N * P, v = y / N * P;
    const pedras = Math.pow(vnoise(u * 6, v * 6, 9, P * 6), 6) * 1.4;
    return fbm(u, v, 5, 3, P) * 0.6 + pedras + vnoise(u * 24, v * 24, 5, P * 24) * 0.15;
  };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const u = x / N * P, v = y / N * P;
    const f = fbm(u, v, 5, 3, P), m = fbm(u * 0.5 + 3, v * 0.5, 3, 11, P / 2);
    let col = mix3(A, B, clamp((f - 0.35) * 1.8));
    col = mix3(col, C, clamp((m - 0.55) * 2.5) * 0.6);
    const p = vnoise(u * 6, v * 6, 9, P * 6);
    if (p > 0.82) col = mix3(col, hex("#e2c9a4"), clamp((p - 0.82) * 6) * 0.8);
    const gr = vnoise(u * 40, v * 40, 2, P * 40);
    col = col.map((k) => k * (0.88 + gr * 0.24));
    const i = (y * N + x) * 4;
    im.data[i] = col[0]; im.data[i + 1] = col[1]; im.data[i + 2] = col[2]; im.data[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  return { map: texDe(c, { rep: 1 }), normal: texDe(normalDe(N, alt, 6), { srgb: false }) };
}

// estrada de terra: mais clara, dois sulcos de roda, bordas que somem
export function texEstrada(mascara = false) {
  const W = 256, H = 1024, c = cv(W, H), g = c.getContext("2d"), im = g.createImageData(W, H);
  const A = hex("#cdb497"), B = hex("#a98c6e"), R = hex("#8f7258");
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const u = x / W, v = y / H;
    const f = fbm(u * 6, v * 24, 5, 21, 0) ;
    const fr = fbm(u * 3, v * 8 , 3, 4, 8);
    let col = mix3(A, B, clamp((f - 0.3) * 1.6));
    const sulco = Math.exp(-Math.pow((u - 0.3 - (fr - 0.5) * 0.03) / 0.045, 2)) + Math.exp(-Math.pow((u - 0.7 - (fr - 0.5) * 0.03) / 0.045, 2));
    col = mix3(col, R, sulco * 0.55);
    const gr = vnoise(u * 90, v * 360, 2, 0);
    col = col.map((k) => k * (0.9 + gr * 0.2));
    const borda = Math.min(u, 1 - u);
    const a = clamp((borda - 0.02 - fr * 0.1) / 0.12);
    const i = (y * W + x) * 4;
    if (mascara) { im.data[i] = im.data[i + 1] = im.data[i + 2] = a * 255; im.data[i + 3] = 255; }
    else { im.data[i] = col[0]; im.data[i + 1] = col[1]; im.data[i + 2] = col[2]; im.data[i + 3] = a * 255; }
  }
  g.putImageData(im, 0, 0);
  const t = texDe(c, { srgb: !mascara });
  t.wrapS = THREE.ClampToEdgeWrapping;
  return t;
}

// casca de árvore: listras verticais, sulcos
export function texCasca() {
  const N = 256, c = cv(N, N), g = c.getContext("2d"), im = g.createImageData(N, N);
  const A = hex("#7b6450"), B = hex("#4a3a2e"), C = hex("#9a8670");
  const alt = (x, y) => fbm(x / N * 16, y / N * 2, 4, 5, 16) ;
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const h = alt(x, y), m = fbm(x / N * 4, y / N * 4, 3, 8, 4);
    let col = mix3(B, A, clamp(h * 1.6 - 0.2));
    col = mix3(col, C, clamp((m - 0.55) * 3) * 0.5);
    const i = (y * N + x) * 4;
    im.data[i] = col[0]; im.data[i + 1] = col[1]; im.data[i + 2] = col[2]; im.data[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  return { map: texDe(c), normal: texDe(normalDe(N, alt, 9), { srgb: false }) };
}

// cacho de folhas (galhinho com folhas recortadas), fundo transparente
export function texFolhas(paleta, seed, folhasPor = 26, forma = "oval") {
  const N = 256, c = cv(N, N), g = c.getContext("2d");
  g.strokeStyle = "#4a3b2a"; g.lineWidth = 3; g.lineCap = "round";
  g.beginPath(); g.moveTo(N * 0.5, N * 0.98); g.quadraticCurveTo(N * 0.45, N * 0.5, N * 0.52, N * 0.12); g.stroke();
  for (let i = 0; i < folhasPor; i++) {
    const r = (k) => hash(seed * 31 + i * 7 + k);
    const ang = r(1) * Math.PI * 2, dist = Math.sqrt(r(2)) * N * 0.36;
    const x = N * 0.5 + Math.cos(ang) * dist, y = N * 0.48 + Math.sin(ang) * dist * 1.05;
    const L = N * (forma === "miuda" ? 0.07 : 0.12) * (0.7 + r(3) * 0.6), Wd = L * (forma === "miuda" ? 0.55 : 0.48);
    const rot = r(4) * Math.PI * 2;
    const base = paleta[Math.floor(r(5) * paleta.length)];
    g.save(); g.translate(x, y); g.rotate(rot);
    const gr = g.createLinearGradient(-Wd, 0, Wd, 0);
    gr.addColorStop(0, shade(base, -0.18)); gr.addColorStop(0.5, shade(base, 0.08)); gr.addColorStop(1, shade(base, -0.05));
    g.fillStyle = gr;
    g.beginPath(); g.moveTo(0, -L); g.quadraticCurveTo(Wd, -L * 0.2, 0, L); g.quadraticCurveTo(-Wd, -L * 0.2, 0, -L); g.fill();
    g.strokeStyle = shade(base, -0.3); g.lineWidth = 1; g.beginPath(); g.moveTo(0, -L * 0.9); g.lineTo(0, L * 0.9); g.stroke();
    g.restore();
  }
  const t = texDe(c);
  t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping;
  return t;
}
export function shade(hexs, k) {
  const c = hex(hexs).map((v) => clamp(Math.round(v * (1 + k)), 0, 255));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
}

// fumaça/poeira: bolha macia com ruído
export function texFumaca(seed = 1) {
  const N = 128, c = cv(N, N), g = c.getContext("2d"), im = g.createImageData(N, N);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const dx = x / N - 0.5, dy = y / N - 0.5, r = Math.hypot(dx, dy) * 2;
    const n = fbm(x / N * 4, y / N * 4, 4, seed, 0);
    const a = clamp(1 - r * (0.75 + n * 0.6)) ** 1.6;
    const i = (y * N + x) * 4;
    im.data[i] = 255; im.data[i + 1] = 255; im.data[i + 2] = 255; im.data[i + 3] = a * 255;
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

// céu equirretangular com nuvens de algodão (dia) ou amanhecer
export function texCeu(modo) {
  const W = 2048, H = 1024, c = cv(W, H), g = c.getContext("2d"), im = g.createImageData(W, H);
  const dia = modo === "dia";
  const zen = hex(dia ? "#1d5bcc" : "#3a5d9c"), hor = hex(dia ? "#a8d4f4" : "#ffc68a"), meio = hex(dia ? "#4b90e6" : "#9fa9c8");
  const sol = dia ? [0.55, 0.72, 0.42] : [-0.70, 0.06, -0.71];
  const sl = Math.hypot(...sol); const sd = sol.map((v) => v / sl);
  for (let y = 0; y < H; y++) {
    const lat = (0.5 - y / H) * Math.PI;
    for (let x = 0; x < W; x++) {
      const lon = (x / W) * Math.PI * 2 - Math.PI;
      // direção (convenção equirect do three: u = atan(dir.z, dir.x))
      const dx = Math.cos(lat) * Math.cos(lon), dz = Math.cos(lat) * Math.sin(lon), dy = Math.sin(lat);
      const e = Math.max(dy, 0);
      let col = dy < 0 ? mix3(hor, hex(dia ? "#c9b49a" : "#b88a6a"), clamp(-dy * 6)) : mix3(mix3(hor, meio, clamp(e * 4)), zen, clamp((e - 0.2) * 1.5));
      const cosS = dx * sd[0] + dy * sd[1] + dz * sd[2];
      const brilho = Math.pow(clamp(cosS), dia ? 30 : 8) * (dia ? 0.35 : 0.9) + Math.pow(clamp(cosS), 900) * 3;
      const quente = dia ? [255, 250, 235] : [255, 200, 130];
      col = mix3(col, quente, clamp(brilho));
      if (!dia) col = mix3(col, hex("#ff9a52"), clamp(1 - e * 5) * 0.55 * clamp(cosS * 0.5 + 0.6));
      // nuvens projetadas num plano alto
      if (dy > 0.02) {
        const k = 1 / (dy + 0.08);
        const px = dx * k * 1.2, pz = dz * k * 1.2;
        const n = fbm(px * 0.9 + 10, pz * 0.9, 6, 4, 0);
        const forma = clamp((n - (dia ? 0.56 : 0.6)) * 4.5);
        if (forma > 0) {
          const topo = fbm(px * 0.9 + 10.06, pz * 0.9 - 0.04, 4, 4, 0);
          const luz = clamp(0.74 + (n - topo) * 9);
          const nuv = dia ? mix3(hex("#9fb3cc"), [255, 255, 255], luz) : mix3(hex("#6f6a8e"), hex("#ffd0a0"), luz);
          col = mix3(col, nuv, forma * clamp(dy * 7) * 0.95);
        }
      }
      const i = (y * W + x) * 4;
      im.data[i] = col[0]; im.data[i + 1] = col[1]; im.data[i + 2] = col[2]; im.data[i + 3] = 255;
    }
  }
  g.putImageData(im, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.mapping = THREE.EquirectangularReflectionMapping;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// cartaz de PROCURA-SE com o rosto desenhado
export function texCartaz(desenharRosto) {
  const W = 512, H = 700, c = cv(W, H), g = c.getContext("2d"), im = g.createImageData(W, H);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const n = fbm(x / 60, y / 60, 4, 3, 0), b = Math.min(x, y, W - x, H - y);
    const borda = clamp(1 - b / 60);
    const col = mix3(hex("#efdcaa"), hex("#b98d4e"), clamp(n * 0.7 + borda * 0.6 - 0.15));
    const i = (y * W + x) * 4;
    im.data[i] = col[0]; im.data[i + 1] = col[1]; im.data[i + 2] = col[2]; im.data[i + 3] = 255;
  }
  g.putImageData(im, 0, 0);
  g.fillStyle = "#3a2414"; g.textAlign = "center";
  g.font = "900 78px Montserrat, sans-serif"; g.fillText("PROCURA-SE", W / 2, 100);
  g.strokeStyle = "#3a2414"; g.lineWidth = 6; g.strokeRect(96, 130, 320, 330);
  g.save(); g.beginPath(); g.rect(99, 133, 314, 324); g.clip(); g.fillStyle = "#d9c08c"; g.fillRect(99, 133, 314, 324);
  desenharRosto(g, W / 2, 330, 118); g.restore();
  g.font = "900 64px Montserrat, sans-serif"; g.fillText("LAMPIÃO", W / 2, 540);
  g.font = "800 34px Montserrat, sans-serif"; g.fillText("RECOMPENSA", W / 2, 600);
  g.font = "900 44px Montserrat, sans-serif"; g.fillStyle = "#8c1d12"; g.fillText("50:000$000", W / 2, 650);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
