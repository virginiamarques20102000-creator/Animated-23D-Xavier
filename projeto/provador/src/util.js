// Utilidades determinísticas: ruído, curvas, câmera em golpes. Nada de Math.random: tudo vem de hash.
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, u) => a + (b - a) * u;
export const smooth = (u) => { u = clamp(u); return u * u * (3 - 2 * u); };
export const expoOut = (u) => (u <= 0 ? 0 : u >= 1 ? 1 : (1 - Math.pow(2, -10 * u)) / (1 - Math.pow(2, -10)));
export const easeIn = (u) => clamp(u) * clamp(u);

export function hash(n) {
  let x = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return x - Math.floor(x);
}
export const h2 = (a, b) => hash(a * 157.31 + b * 13.77 + 1.3);

// ruído de valor 2D com período opcional (para texturas que repetem sem emenda)
export function vnoise(x, y, seed = 0, P = 0) {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const w = (i, j) => {
    let a = xi + i, b = yi + j;
    if (P) { a = ((a % P) + P) % P; b = ((b % P) + P) % P; }
    return h2(a + seed * 101, b - seed * 37);
  };
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  return lerp(lerp(w(0, 0), w(1, 0), u), lerp(w(0, 1), w(1, 1), u), v);
}
export function fbm(x, y, oct = 5, seed = 0, P = 0) {
  let s = 0, a = 0.5, f = 1, n = 0;
  for (let i = 0; i < oct; i++) {
    s += a * vnoise(x * f, y * f, seed + i * 7, P ? P * f : 0);
    n += a; a *= 0.5; f *= 2;
  }
  return s / n;
}

// Câmera por "golpes": cada chave sai rápido e freia (88 % em ~0,55 s), depois desliza o resto.
// chave = { t, d (duração do golpe), pos:[x,y,z], look:[x,y,z], fov }
export function camKeys(start, keys) {
  return (t) => {
    let pos = [...start.pos], look = [...start.look], fov = start.fov;
    for (let k = 0; k < keys.length; k++) {
      const K = keys[k];
      if (t < K.t) break;
      const d = K.d ?? 0.55;
      const next = keys[k + 1] ? keys[k + 1].t : K.t + d * 3;
      const u = (t - K.t) / d;
      const glide = clamp((t - K.t) / Math.max(next - K.t, d));
      const e = K.lin ? smooth(u) : 0.88 * expoOut(u) + 0.12 * glide;
      const kp = typeof K.pos === "function" ? K.pos(t) : K.pos;
      const kl = typeof K.look === "function" ? K.look(t) : K.look;
      for (let i = 0; i < 3; i++) { pos[i] = lerp(pos[i], kp[i], e); look[i] = lerp(look[i], kl[i], e); }
      fov = lerp(fov, K.fov ?? fov, e);
    }
    return { pos, look, fov };
  };
}

// tremida do palito: troca de lado a cada quadro, some em ~7 quadros
export function tremida(t, hits) {
  let x = 0, y = 0;
  for (const [th, amp] of hits) {
    const dt = t - th;
    if (dt < 0 || dt > 0.3) continue;
    const q = Math.floor(dt * 30);
    const a = amp * Math.exp(-q / 2.4);
    x += (q % 2 ? -1 : 1) * a; y += (q % 3 === 1 ? 1 : -0.6) * a * 0.6;
  }
  return [x, y];
}

// Simulação de corpo rígido simples (ponto + giro) com chão, quiques e atrito, a passo fixo.
// Pré-calculada uma vez: depois é só amostrar pelo tempo (vale para quadros fora de ordem).
export function simular({ t0, p, v, w = 0, r = 0.05, e = 0.4, mu = 0.6, rolar = true, ate = 4, g = 9.8, chao = 0 }) {
  const dt = 1 / 600, n = Math.ceil(ate / dt);
  const S = new Float32Array((n + 1) * 4); // x,y,z,ang
  const toques = [];
  let [x, y, z] = p, [vx, vy, vz] = v, ang = 0;
  for (let i = 0; i <= n; i++) {
    S[i * 4] = x; S[i * 4 + 1] = y; S[i * 4 + 2] = z; S[i * 4 + 3] = ang;
    vy -= g * dt; x += vx * dt; y += vy * dt; z += vz * dt; ang += w * dt;
    if (y < chao + r) {
      y = chao + r;
      if (vy < -0.6) { toques.push({ t: t0 + i * dt, x, z, forca: -vy }); vy = -vy * e; vx *= 0.8; vz *= 0.8; w *= 0.7; }
      else {
        vy = 0;
        const sp = Math.hypot(vx, vz);
        const dec = mu * g * dt * (rolar ? 0.25 : 1);
        const k = sp > dec ? (sp - dec) / sp : 0;
        vx *= k; vz *= k;
        if (rolar) w = -Math.sign(vz || 1) * Math.hypot(vx, vz) / r; else w *= 0.9;
      }
    }
  }
  return {
    toques,
    em(t) {
      const f = clamp((t - t0) / dt, 0, n), i = Math.floor(f), u = f - i, j = Math.min(n, i + 1);
      const o = (k) => lerp(S[i * 4 + k], S[j * 4 + k], u);
      return { x: o(0), y: o(1), z: o(2), ang: o(3) };
    },
  };
}
