// cenarios.js — cenários REALISTAS estilo PS2 (texturas de FOTO CC0 do ambientCG, em cena/tex/; licenças em
// ../LICENCAS.md) + objetos montados em código (obra nossa). Cada função devolve
//   { grupo, luzes(cena), cam: { pos, olha }, marcas: { ...pontos úteis (onde ficar em pé, sentar, cair) } }
//
//   import { criaBanheiro, criaCozinha, carregaTexturas } from "./cenarios.js";
//   await carregaTexturas();                     // uma vez
//   const b = criaBanheiro(); cena.add(b.grupo); b.luzes(cena);
import * as THREE from "three";

const TEX = {}, LISTA = ["Tiles025", "Tiles001", "Tiles009", "Tiles008", "Tiles013", "Tiles017", "Tiles036", "Granite003A", "Granite006A", "Granite002A",
  "PaintedPlaster017", "PaintedPlaster004", "PaintedPlaster015", "Wood003", "Wood005", "Wood014"];
export async function carregaTexturas(base = "tex/") {
  const ld = new THREE.TextureLoader();
  await Promise.all(LISTA.map(async (n) => { const t = await ld.loadAsync(base + n + ".jpg"); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; TEX[n] = t; }));
}
// material com textura de foto; esc = metros por repetição
const cacheM = new Map();
function M(n, cor = 0xffffff, o = {}) {
  const k = n + cor + JSON.stringify(o); if (cacheM.has(k)) return cacheM.get(k);
  const m = o.std ? new THREE.MeshStandardMaterial({ map: n ? TEX[n] : null, color: cor, roughness: o.rough ?? 0.35, metalness: o.metal ?? 0 })
    : new THREE.MeshLambertMaterial({ map: n ? TEX[n] : null, color: cor, emissive: o.emis ?? 0, side: o.double ? THREE.DoubleSide : THREE.FrontSide, transparent: !!o.transp, opacity: o.opacity ?? 1 });
  cacheM.set(k, m); return m;
}
const sombra = (m) => { m.castShadow = true; m.receiveShadow = true; return m; };
// caixa com UV em metros (escala = metros por repetição da textura)
function caixa(w, h, d, mat, x, y, z, pai, esc = 1) {
  const g = new THREE.BoxGeometry(w, h, d); const uv = g.attributes.uv, p = g.attributes.position, n = g.attributes.normal;
  for (let i = 0; i < uv.count; i++) {
    const ax = Math.abs(n.getX(i)), ay = Math.abs(n.getY(i)); const px = p.getX(i) + x, py = p.getY(i) + y, pz = p.getZ(i) + z;
    if (ax > 0.5) uv.setXY(i, pz / esc, py / esc); else if (ay > 0.5) uv.setXY(i, px / esc, pz / esc); else uv.setXY(i, px / esc, py / esc);
  }
  const m = sombra(new THREE.Mesh(g, mat)); m.position.set(x, y, z); pai.add(m); return m;
}
// caixa arredondada (móveis, eletrodomésticos)
function caixaR(w, h, d, r, mat, x, y, z, pai) {
  const s = new THREE.Shape(); const W = w / 2 - r, H = h / 2 - r;
  s.moveTo(-W, -h / 2); s.lineTo(W, -h / 2); s.quadraticCurveTo(w / 2, -h / 2, w / 2, -H); s.lineTo(w / 2, H); s.quadraticCurveTo(w / 2, h / 2, W, h / 2);
  s.lineTo(-W, h / 2); s.quadraticCurveTo(-w / 2, h / 2, -w / 2, H); s.lineTo(-w / 2, -H); s.quadraticCurveTo(-w / 2, -h / 2, -W, -h / 2);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: r * 0.6, bevelSegments: 3, curveSegments: 4 });
  g.translate(0, 0, -(d - 2 * r) / 2);
  const m = sombra(new THREE.Mesh(g, mat)); m.position.set(x, y, z); pai.add(m); return m;
}
function cil(rt, rb, h, seg, mat, x, y, z, pai) { const m = sombra(new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), mat)); m.position.set(x, y, z); pai.add(m); return m; }
function esf(r, mat, x, y, z, pai, e = [1, 1, 1]) { const m = sombra(new THREE.Mesh(new THREE.SphereGeometry(r, 20, 14), mat)); m.position.set(x, y, z); m.scale.set(...e); pai.add(m); return m; }
function lathe(pts, mat, x, y, z, pai, seg = 24) { const m = sombra(new THREE.Mesh(new THREE.LatheGeometry(pts.map(([a, b]) => new THREE.Vector2(a, b)), seg), mat)); m.position.set(x, y, z); pai.add(m); return m; }
function canvasTex(w, h, f) { const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d"), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; }
// parede com textura até a altura hA e outra acima (rodapé de azulejo, faixa)
function parede(pai, comp, alt, pos, rotY, matBaixo, hA, matCima, escB = 1, escC = 2) {
  const g = new THREE.Group(); g.position.set(...pos); g.rotation.y = rotY; pai.add(g);
  const pl = (w, h, mat, y, esc) => { const geo = new THREE.PlaneGeometry(w, h); const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / esc, (uv.getY(i) * h + y - h / 2) / esc); const m = new THREE.Mesh(geo, mat); m.position.y = y; m.receiveShadow = true; g.add(m); return m; };
  pl(comp, hA, matBaixo, hA / 2, escB); if (matCima) pl(comp, alt - hA, matCima, hA + (alt - hA) / 2, escC);
  return g;
}
function chao(pai, w, d, mat, esc, x = 0, z = 0) {
  const geo = new THREE.PlaneGeometry(w, d); const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / esc, uv.getY(i) * d / esc);
  const m = new THREE.Mesh(geo, mat); m.rotation.x = -Math.PI / 2; m.position.set(x, 0, z); m.receiveShadow = true; pai.add(m); return m;
}
// janela com céu (céu azul de tarde, árvore e fios ao longe — desenhado aqui)
function janela(pai, w, h, x, y, z, rotY = 0, quadro = 0xf2f0ea) {
  const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rotY; pai.add(g);
  const ceu = canvasTex(256, 256, (c, W, H) => {
    const gr = c.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, "#3d7fe0"); gr.addColorStop(0.7, "#8fc0f2"); gr.addColorStop(1, "#d6e6f0"); c.fillStyle = gr; c.fillRect(0, 0, W, H);
    c.fillStyle = "#e9eef0"; c.fillRect(0, H * 0.72, W, H); c.fillStyle = "#c9a184"; c.fillRect(W * 0.05, H * 0.6, W * 0.35, H * 0.25); c.fillStyle = "#8a4a3a"; c.beginPath(); c.moveTo(W * 0.02, H * 0.6); c.lineTo(W * 0.22, H * 0.48); c.lineTo(W * 0.43, H * 0.6); c.fill();
    c.fillStyle = "#3f6a2c"; for (let i = 0; i < 40; i++) { c.beginPath(); c.arc(W * 0.72 + Math.sin(i * 3.1) * 28, H * 0.45 + Math.cos(i * 1.7) * 30, 14, 0, 7); c.fill(); }
    c.strokeStyle = "#2a2a2a"; c.lineWidth = 2; c.beginPath(); c.moveTo(0, H * 0.25); c.quadraticCurveTo(W * 0.5, H * 0.33, W, H * 0.22); c.stroke(); c.beginPath(); c.moveTo(0, H * 0.3); c.quadraticCurveTo(W * 0.5, H * 0.38, W, H * 0.28); c.stroke();
  });
  const v = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: ceu })); g.add(v);
  const mq = M(null, quadro);
  caixa(w + 0.1, 0.05, 0.08, mq, 0, h / 2, 0.02, g); caixa(w + 0.1, 0.05, 0.12, mq, 0, -h / 2, 0.04, g);
  caixa(0.05, h, 0.08, mq, -w / 2, 0, 0.02, g); caixa(0.05, h, 0.08, mq, w / 2, 0, 0.02, g); caixa(0.03, h, 0.04, mq, 0, 0, 0.02, g);
  return g;
}
function lampada(pai, x, y, z, fio = 0.35) {
  cil(0.004, 0.004, fio, 4, M(null, 0x222222), x, y - fio / 2, z, pai);
  cil(0.025, 0.02, 0.05, 10, M(null, 0x333333), x, y - fio - 0.02, z, pai);
  const b = esf(0.045, new THREE.MeshBasicMaterial({ color: 0xfff2d0 }), x, y - fio - 0.08, z, pai); b.castShadow = false;
}
function luzes(cena, o) {
  const hemi = new THREE.HemisphereLight(o.ceu ?? 0xfff0dc, o.chao ?? 0x6a5540, o.hemi ?? 1.25); cena.add(hemi);
  const p = new THREE.PointLight(o.cor ?? 0xffd9a0, o.forca ?? 9, 0, 1.6); p.position.set(...o.pos); p.castShadow = true;
  p.shadow.mapSize.set(1024, 1024); p.shadow.bias = -0.002; p.shadow.radius = 4; cena.add(p);
  if (o.janela) { const d = new THREE.DirectionalLight(0xdfe8ff, o.janelaForca ?? 0.9); d.position.set(...o.janela); d.target.position.set(0, 0.5, 0); cena.add(d, d.target); }
  return { hemi, p };
}

// ================================================================== BANHEIRO (azulejo azul-claro, piso marrom)
export function criaBanheiro() {
  const G = new THREE.Group(); G.name = "banheiro";
  const L = 2.6, P = 3.2, A = 2.6;   // largura (x), fundo (z), altura
  const az = M("Tiles025", 0xf4fbff), reb = M("PaintedPlaster017", 0xf3eee4);
  parede(G, L, A, [0, 0, -P / 2], 0, az, 1.6, reb, 0.6, 2);
  parede(G, P, A, [-L / 2, 0, 0], Math.PI / 2, az, 1.6, reb, 0.6, 2);
  parede(G, P, A, [L / 2, 0, 0], -Math.PI / 2, az, 1.6, reb, 0.6, 2);
  parede(G, L, A, [0, 0, P / 2], Math.PI, az, 1.6, reb, 0.6, 2);
  // faixa decorativa de azulejo escuro
  const fx = M(null, 0x1f5f86);
  caixa(L, 0.05, 0.012, fx, 0, 1.6, -P / 2 + 0.006, G); caixa(0.012, 0.05, P, fx, -L / 2 + 0.006, 1.6, 0, G); caixa(0.012, 0.05, P, fx, L / 2 - 0.006, 1.6, 0, G);
  chao(G, L, P, M("Tiles001", 0xd8c8b8), 1.0);
  const teto = chao(G, L, P, M("PaintedPlaster017", 0xf0ece4), 2); teto.rotation.x = Math.PI / 2; teto.position.y = A;
  janela(G, 0.6, 0.45, 0.2, 1.95, -P / 2 + 0.01);
  // vaso sanitário (fundo, esquerda)
  const lou = M(null, 0xf4f4f0, { std: true, rough: 0.25 });
  const vx = -0.7, vz = -P / 2 + 0.45;
  lathe([[0.0, 0], [0.13, 0], [0.11, 0.08], [0.1, 0.25], [0.0, 0.25]], lou, vx, 0, vz, G);
  esf(0.2, lou, vx, 0.33, vz + 0.04, G, [0.95, 0.4, 1.2]);
  const assento = sombra(new THREE.Mesh(new THREE.TorusGeometry(0.15, 0.03, 8, 20), lou)); assento.rotation.x = Math.PI / 2; assento.scale.set(1, 1.25, 0.6); assento.position.set(vx, 0.41, vz + 0.05); G.add(assento);
  caixaR(0.42, 0.36, 0.17, 0.03, lou, vx, 0.62, vz - 0.24, G);
  caixa(0.04, 0.015, 0.02, M(null, 0xbfbfbf, { std: true, metal: 0.8, rough: 0.3 }), vx + 0.14, 0.76, vz - 0.15, G);
  // pia com coluna (fundo, direita) + espelho + armarinho
  const px = 0.62, pz = -P / 2 + 0.28;
  lathe([[0, 0], [0.09, 0], [0.07, 0.15], [0.065, 0.7], [0.0, 0.7]], lou, px, 0, pz, G);
  esf(0.26, lou, px, 0.82, pz + 0.04, G, [1, 0.28, 0.75]);
  cil(0.015, 0.015, 0.14, 8, M(null, 0xc8c8c8, { std: true, metal: 0.9, rough: 0.2 }), px, 0.95, pz - 0.12, G);
  const esp = new THREE.Mesh(new THREE.PlaneGeometry(0.5, 0.65), new THREE.MeshStandardMaterial({ color: 0xb8c8d0, roughness: 0.05, metalness: 0.6 })); esp.position.set(px, 1.5, -P / 2 + 0.015); G.add(esp);
  caixa(0.56, 0.71, 0.01, M("Wood014", 0xffffff), px, 1.5, -P / 2 + 0.005, G);
  // box com cortina (direita, frente)
  const cort = canvasTex(256, 256, (c, W, H) => { c.fillStyle = "#e9e2c8"; c.fillRect(0, 0, W, H); c.fillStyle = "#e08a3a"; for (let y = 0; y < H; y += 32) for (let x = (y / 32) % 2 * 16; x < W; x += 32) { c.beginPath(); c.arc(x, y, 6, 0, 7); c.fill(); } });
  cort.wrapS = cort.wrapT = THREE.RepeatWrapping; cort.repeat.set(4, 4);
  const cg = new THREE.PlaneGeometry(1.2, 1.9, 40, 1); const pp = cg.attributes.position; for (let i = 0; i < pp.count; i++) pp.setZ(i, Math.sin(pp.getX(i) * 22) * 0.04);
  const cm = new THREE.Mesh(cg, new THREE.MeshLambertMaterial({ map: cort, side: THREE.DoubleSide })); cm.rotation.y = Math.PI / 2; cm.position.set(L / 2 - 0.45, 1.05, 0.75); cm.castShadow = true; cm.receiveShadow = true; G.add(cm);
  cil(0.012, 0.012, 1.3, 6, M(null, 0xc0c0c0, { std: true, metal: 0.8, rough: 0.3 }), L / 2 - 0.45, 2.02, 0.75, G).rotation.x = Math.PI / 2;
  // toalha no suporte (parede esquerda)
  cil(0.01, 0.01, 0.6, 6, M(null, 0xc0c0c0, { std: true, metal: 0.8, rough: 0.3 }), -L / 2 + 0.06, 1.35, 0.2, G).rotation.x = Math.PI / 2;
  caixaR(0.03, 0.7, 0.5, 0.012, M(null, 0xd85a6a), -L / 2 + 0.07, 1.02, 0.2, G);
  // papel higiênico, lixinho, tapete
  const rp = cil(0.055, 0.055, 0.1, 12, M(null, 0xfafafa), vx - 0.35, 0.65, vz + 0.05, G); rp.rotation.z = Math.PI / 2;
  cil(0.11, 0.09, 0.26, 12, M(null, 0x6a7a88), vx + 0.4, 0.13, vz + 0.02, G);
  caixaR(0.6, 0.015, 0.4, 0.006, M(null, 0x4a8a6a), vx + 0.1, 0.008, vz + 0.6, G);
  lampada(G, 0, A, 0.1, 0.3);
  return { grupo: G, luzes: (c) => luzes(c, { pos: [0, A - 0.42, 0.1], forca: 7, janela: [0.4, 3, -3], janelaForca: 0.5 }),
    cam: { pos: [0.1, 1.45, P / 2 - 0.15], olha: [0, 1.0, -0.6] },
    marcas: { centro: [0, 0, 0], vaso: [vx, 0, vz + 0.5], pia: [px, 0, pz + 0.55], tapete: [vx + 0.1, 0, vz + 0.6] } };
}

// ================================================================== COZINHA (bancada de granito, azulejo, parede amarela)
export function criaCozinha() {
  const G = new THREE.Group(); G.name = "cozinha";
  const L = 3.6, P = 3.6, A = 2.6;
  const azul = M("Tiles008", 0xffffff), amar = M("PaintedPlaster004", 0xfff4e0), branco = M("PaintedPlaster017", 0xf4efe6);
  parede(G, L, A, [0, 0, -P / 2], 0, azul, 1.55, amar, 0.55, 2);
  parede(G, P, A, [-L / 2, 0, 0], Math.PI / 2, branco, 1.0, amar, 2, 2);
  parede(G, P, A, [L / 2, 0, 0], -Math.PI / 2, branco, 1.0, amar, 2, 2);
  parede(G, L, A, [0, 0, P / 2], Math.PI, branco, 1.0, amar, 2, 2);
  chao(G, L, P, M("Tiles013", 0xffffff), 1.2);
  const teto = chao(G, L, P, branco, 2); teto.rotation.x = Math.PI / 2; teto.position.y = A;
  // bancada em L no fundo
  const zb = -P / 2 + 0.3, gran = M("Granite003A", 0x6a625c), mov = M("Wood014", 0xfff6ea), pux = M(null, 0x2a2a2a, { std: true, metal: 0.7, rough: 0.35 });
  const bw = 2.5, bx = -0.35;
  caixa(bw, 0.86, 0.58, mov, bx, 0.43, zb, G, 1.5);
  caixa(bw + 0.04, 0.035, 0.62, gran, bx, 0.88, zb + 0.01, G, 0.9);
  caixa(bw, 0.02, 0.02, gran, bx, 0.92, -P / 2 + 0.01, G, 0.9);   // rodabanca
  for (let i = 0; i < 4; i++) { const x = bx - bw / 2 + 0.32 + i * 0.62; caixa(0.6, 0.72, 0.012, M("Wood014", 0xf4ead8), x, 0.43, zb + 0.295, G, 1.5); caixa(0.14, 0.015, 0.02, pux, x, 0.72, zb + 0.31, G); }
  // cuba inox + torneira
  const inox = M(null, 0xb8bcc0, { std: true, metal: 0.85, rough: 0.3 });
  caixa(0.55, 0.012, 0.4, M(null, 0x55595c, { std: true, metal: 0.8, rough: 0.4 }), 0.25, 0.9, zb, G);
  const torn = lathe([[0.02, 0], [0.012, 0.02], [0.012, 0.3], [0, 0.3]], inox, 0.25, 0.9, zb - 0.22, G, 10);
  const bico = cil(0.01, 0.01, 0.2, 8, inox, 0.25, 1.19, zb - 0.13, G); bico.rotation.x = Math.PI / 2;
  // fogão 4 bocas (esquerda)
  const fx = -1.35, fogBranco = M(null, 0xf2f2f0, { std: true, rough: 0.3 });
  caixaR(0.6, 0.86, 0.6, 0.015, fogBranco, fx, 0.43, zb, G);
  caixa(0.58, 0.01, 0.56, M(null, 0x1a1a1a, { std: true, rough: 0.4 }), fx, 0.865, zb, G);
  for (const [dx, dz] of [[-0.14, -0.13], [0.14, -0.13], [-0.14, 0.13], [0.14, 0.13]]) { cil(0.06, 0.06, 0.02, 12, M(null, 0x333333), fx + dx, 0.88, zb + dz, G); }
  caixa(0.5, 0.35, 0.01, M(null, 0x202428, { std: true, rough: 0.15 }), fx, 0.45, zb + 0.305, G);
  for (let i = 0; i < 4; i++) cil(0.02, 0.02, 0.03, 8, M(null, 0x111111), fx - 0.18 + i * 0.12, 0.78, zb + 0.31, G).rotation.x = Math.PI / 2;
  const panela = lathe([[0, 0], [0.12, 0], [0.12, 0.12], [0.11, 0.12], [0.11, 0.01], [0, 0.01]], inox, fx + 0.14, 0.89, zb - 0.13, G);
  // armário de cima
  for (let i = 0; i < 3; i++) { const x = bx - 0.55 + i * 0.62; caixa(0.6, 0.6, 0.34, M("Wood005", 0xffffff), x, 2.0, -P / 2 + 0.17, G, 1); caixa(0.12, 0.015, 0.02, pux, x, 1.76, -P / 2 + 0.35, G); }
  // geladeira (direita)
  const gx = 1.35; caixaR(0.72, 1.8, 0.7, 0.04, M(null, 0xf6f6f2, { std: true, rough: 0.3 }), gx, 0.9, -P / 2 + 0.38, G);
  caixa(0.7, 0.01, 0.01, M(null, 0x999999), gx, 1.25, -P / 2 + 0.735, G);
  caixa(0.03, 0.35, 0.03, pux, gx - 0.3, 1.5, -P / 2 + 0.75, G); caixa(0.03, 0.45, 0.03, pux, gx - 0.3, 0.85, -P / 2 + 0.75, G);
  // ímãs e papel na geladeira
  caixa(0.14, 0.18, 0.004, M(null, 0xfafaf0), gx + 0.1, 1.55, -P / 2 + 0.735, G); esf(0.02, M(null, 0xe03030), gx + 0.1, 1.64, -P / 2 + 0.74, G);
  // filtro de barro, garrafa térmica, fruteira com bananas
  const barro = M(null, 0xb5643a); lathe([[0, 0], [0.1, 0], [0.13, 0.12], [0.12, 0.25], [0.09, 0.3], [0, 0.3]], barro, -0.75, 0.9, zb - 0.05, G); lathe([[0, 0], [0.12, 0], [0.13, 0.08], [0.1, 0.2], [0.04, 0.24], [0, 0.24]], barro, -0.75, 1.2, zb - 0.05, G);
  lathe([[0, 0], [0.06, 0], [0.065, 0.25], [0.04, 0.3], [0, 0.32]], M(null, 0x9a2020, { std: true, rough: 0.3 }), -0.35, 0.9, zb - 0.05, G);
  lathe([[0, 0], [0.05, 0], [0.16, 0.08], [0.17, 0.09], [0, 0.03]], M(null, 0x8a6a3a), 0.85, 0.9, zb + 0.05, G);
  for (let i = 0; i < 4; i++) { const b = sombra(new THREE.Mesh(new THREE.CapsuleGeometry(0.02, 0.14, 4, 8), M(null, 0xf0d040))); b.position.set(0.82 + i * 0.025, 0.98, zb + 0.05); b.rotation.set(0.2, 0, Math.PI / 2 + 0.3 - i * 0.12); G.add(b); }
  janela(G, 0.9, 0.7, 0.2, 1.75, -P / 2 + 0.01);
  // mesa e cadeira na frente (pra sentar)
  const mad = M("Wood003", 0xffffff);
  const mx = -0.55, mz = 0.35;
  caixa(1.0, 0.04, 0.7, mad, mx, 0.76, mz, G, 1); for (const [dx, dz] of [[-0.45, -0.3], [0.45, -0.3], [-0.45, 0.3], [0.45, 0.3]]) caixa(0.05, 0.74, 0.05, mad, mx + dx, 0.37, mz + dz, G);
  caixa(0.9, 0.005, 0.6, M(null, 0xd84a3a), mx, 0.783, mz, G);   // toalha
  const cx = 0.55, cz = 0.55; // cadeira virada pra câmera
  caixa(0.44, 0.04, 0.42, mad, cx, 0.45, cz, G, 1); for (const [dx, dz] of [[-0.19, -0.18], [0.19, -0.18], [-0.19, 0.18], [0.19, 0.18]]) caixa(0.04, 0.45, 0.04, mad, cx + dx, 0.225, cz + dz, G);
  caixa(0.44, 0.45, 0.04, mad, cx, 0.7, cz - 0.2, G, 1);
  lampada(G, 0, A, 0, 0.25);
  return { grupo: G, luzes: (c) => luzes(c, { pos: [0, A - 0.35, 0.1], forca: 9, janela: [0.5, 3, -3], janelaForca: 0.6 }),
    cam: { pos: [0.2, 1.5, P / 2 - 0.2], olha: [0, 1.0, -0.8] },
    marcas: { cadeira: [cx, 0, cz + 0.05], cadeiraRot: Math.PI * 0, bancada: [0.25, 0, zb + 0.6], centro: [0.3, 0, 0], chao: [0.2, 0, -0.3] } };
}
