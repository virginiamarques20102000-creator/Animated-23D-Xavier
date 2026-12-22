// "MANGA COM LEITE MATA?" — Ciência Emo. Cenários NOVOS do agente LOW POLY 2 GRÁFICO.
// Paleta ÚNICA deste vídeo: "MANGA AO ENTARDECER"
//   verde-folha de mangueira (#2f6a2a / #5a9a3a), laranja-manga (#ff9a1a), amarelo-polpa (#ffc838),
//   vermelhão do cimento queimado (#b23a2a), BRANCO-LEITE (#f6f1e2) e céu de fim de tarde
//   rosa-pêssego (#ff9ab0 -> #ffc890) com topo lilás (#8a78c8). Sombras puxam pro verde-oliva, luzes pro pêssego.
//   Por quê: as 3 cores do tema (folha, manga, leite) + o vermelhão do quintal de vó = reconhecível na hora,
//   e nenhuma se repete dos vídeos anteriores (roxo dreamcore, verde-água+amarelo do xixi, ceia anos 90).
//
//  - criaQuintal()  / quadroQuintal(Q, t, op): quintal de casa de vó do interior, fim de tarde (sol baixo).
//  - criaCozinhaVo()/ quadroCozinhaVo(K, t, op): cozinha de vó (azulejo de florzinha, panela de pressão chiando,
//    telefone de disco com fio enrolado, liquidificador).
//  - criaBarriga()  / quadroBarriga(G, t, op): estômago por dentro, lago de LEITE, cubos de manga, ácido verde-limão,
//    manga-boia (pro doutorzinho deitar), feijão de óculos, lactose/lactase e a GOTA DE LEITE vilã.
//  - Personagens-objeto que falam (userData.fala(v), .olhos(tipo)): copo americano, cachorro caramelo, galinha (asas 67).
//  - texCamisaBranca(mancha): textura da camisa/regata branca com a MANCHA de manga (pro agente de personagem).
//  - corManga(pos, modo): ajusta o pós-processamento (pos.js do xixi) pra paleta deste vídeo.
// Tudo é gerado por código (texturas pixeladas em canvas), nada baixado.
import * as THREE from "three";
import { mat, tex, noise, stains, rng, box, boxM, cyl, esfera } from "../../ps1b/src/motor.js";

const pix = (t) => { t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false; return t; };
const T = (w, h, draw, rep = [1, 1]) => { const t = pix(tex(w, h, draw)); t.repeat.set(rep[0], rep[1]); return t; };
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const sombraTudo = (g) => { g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } }); return g; };
const recorte = (t, cor = 0xffffff) => new THREE.MeshLambertMaterial({ map: t, color: cor, alphaTest: 0.5, side: THREE.DoubleSide });
const brilho = (cor, op = 1) => new THREE.MeshBasicMaterial({ color: cor, fog: false, transparent: op < 1, opacity: op });
const tuboEntre = (pai, a, b, r, m, seg = 6) => { const v = new THREE.Vector3().subVectors(b, a); const t = cyl(r, r, v.length(), seg, m, 0, 0, 0, pai); t.position.copy(a).add(b).multiplyScalar(0.5); t.quaternion.setFromUnitVectors(V3(0, 1, 0), v.normalize()); return t; };

export const PALETA = { folha: 0x2f6a2a, folhaClara: 0x5a9a3a, manga: 0xff9a1a, polpa: 0xffc838, vermelhao: 0xb23a2a, leite: 0xf6f1e2, ceuRosa: 0xff9ab0, ceuPessego: 0xffc890, lilas: 0x8a78c8, limao: 0xb8f030 };

// ---------------- TEXTURAS ----------------
function cimentoVermelho() {
  return T(64, 64, (g) => {
    noise(g, 64, 64, [188, 84, 62], 14, 5101, 1);
    stains(g, 64, 64, "rgb(140,52,38)", 26, 5102, 0.3);
    stains(g, 64, 64, "rgb(226,118,86)", 18, 5103, 0.22);
    const R = rng(5104); g.strokeStyle = "rgba(50,12,8,0.85)"; g.lineWidth = 1;
    for (let i = 0; i < 4; i++) { g.beginPath(); let x = R() * 64, y = R() * 64; g.moveTo(x, y); for (let k = 0; k < 9; k++) { x += (R() - 0.5) * 14; y += (R() - 0.3) * 9; g.lineTo(x | 0, y | 0); } g.stroke(); }
    g.fillStyle = "rgba(60,16,10,0.7)"; g.fillRect(0, 0, 64, 1); g.fillRect(0, 0, 1, 64);
  }, [7, 6]);
}
function chapisco(base = [176, 168, 154], seed = 5201) {
  return T(32, 32, (g) => {
    const R = rng(seed); g.fillStyle = `rgb(${base})`; g.fillRect(0, 0, 32, 32);
    for (let i = 0; i < 520; i++) { const k = (R() - 0.5) * 90; g.fillStyle = `rgb(${base[0] + k | 0},${base[1] + k | 0},${base[2] + k | 0})`; g.fillRect(R() * 32 | 0, R() * 32 | 0, 1 + (R() < 0.3), 1); }
    g.fillStyle = "rgba(40,60,30,0.28)"; for (let i = 0; i < 7; i++) { const x = R() * 32 | 0; g.fillRect(x, 0, 1 + (R() * 2 | 0), 6 + R() * 14); }
  });
}
function pinturaCasa() {
  return T(64, 64, (g) => {
    noise(g, 64, 64, [240, 214, 140], 10, 5301, 2);
    const R = rng(5302);
    for (let i = 0; i < 9; i++) { const x = R() * 60, y = R() * 60, w = 3 + R() * 8, h = 2 + R() * 5; g.fillStyle = "rgb(178,170,152)"; g.fillRect(x | 0, y | 0, w | 0, h | 0); g.fillStyle = "rgba(255,240,190,0.9)"; g.fillRect(x | 0, (y | 0) - 1, w | 0, 1); }
    stains(g, 64, 64, "rgb(150,120,60)", 10, 5303, 0.18);
  });
}
function tijoloBaiano() {
  return T(32, 32, (g) => {
    g.fillStyle = "#8a7a6a"; g.fillRect(0, 0, 32, 32); const R = rng(5401);
    for (let y = 0; y < 4; y++) for (let x = -1; x < 3; x++) {
      const ox = x * 16 + (y % 2) * 8, oy = y * 8; const k = (R() - 0.5) * 30;
      g.fillStyle = `rgb(${200 + k | 0},${100 + k * 0.6 | 0},${56 + k * 0.4 | 0})`; g.fillRect(ox + 1, oy + 1, 15, 7);
      g.fillStyle = "rgba(90,30,10,0.75)"; for (let f = 0; f < 3; f++) g.fillRect(ox + 3 + f * 4, oy + 3, 2, 3);
    }
  });
}
function xadrez(c1, c2, n = 4) {
  return T(16, 16, (g) => {
    const s = 16 / n; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const a = x % 2 === 0, b = y % 2 === 0; g.fillStyle = a && b ? c1 : a || b ? c2 : "#fbf7ee"; g.fillRect(x * s, y * s, s, s);
    }
    g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(2, 1, 5, 1);
  });
}
function azulejoFlor() {
  return T(16, 16, (g) => {
    g.fillStyle = "#f4f0e4"; g.fillRect(0, 0, 16, 16);
    g.fillStyle = "#4f8f3a"; g.fillRect(5, 9, 2, 3); g.fillRect(9, 9, 2, 3); g.fillRect(7, 10, 2, 4);
    g.fillStyle = "#e8601a"; for (const [x, y] of [[7, 3], [4, 6], [10, 6], [7, 8]]) g.fillRect(x, y, 3, 3);
    g.fillStyle = "#ffc838"; g.fillRect(7, 6, 3, 2);
    g.fillStyle = "#b8b0a0"; g.fillRect(0, 15, 16, 1); g.fillRect(15, 0, 1, 16);
    g.fillStyle = "rgba(255,255,255,0.8)"; g.fillRect(1, 1, 3, 1);
  });
}
function caquinho() {
  return T(64, 64, (g) => {
    g.fillStyle = "#8a8478"; g.fillRect(0, 0, 64, 64); const R = rng(5501);
    const cores = ["#b8301c", "#b8301c", "#c63a22", "#e8b020", "#1e1a18", "#e8e0d0", "#a02818"];
    for (let i = 0; i < 120; i++) {
      const x = R() * 64, y = R() * 64, r = 3 + R() * 4; g.fillStyle = cores[R() * cores.length | 0]; g.beginPath();
      for (let k = 0; k < 4 + (R() * 2 | 0); k++) { const a = k / 5 * Math.PI * 2 + R() * 0.8; g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r); }
      g.fill();
    }
  }, [5, 4]);
}
function terra() { return T(32, 32, (g) => { noise(g, 32, 32, [120, 84, 52], 26, 5601, 2); stains(g, 32, 32, "rgb(70,110,40)", 14, 5602, 0.5); }, [30, 30]); }
function folhagem(seed) {
  return T(32, 32, (g) => {
    noise(g, 32, 32, [62, 130, 50], 24, seed, 2); const R = rng(seed + 1);
    for (let i = 0; i < 40; i++) { g.fillStyle = R() < 0.5 ? "#6aa83e" : "#1e4a1c"; const x = R() * 32 | 0, y = R() * 32 | 0; g.fillRect(x, y, 3, 1); g.fillRect(x + 1, y - 1, 1, 1); }
  }, [2, 2]);
}
// camisa/regata BRANCA com a mancha de manga (mancha 0 = limpa, 1 = mancha gigante). Usar em criaBoneco({ camisaTex })
export function texCamisaBranca(mancha = 1, seed = 9501) {
  return tex(64, 64, (g) => {
    noise(g, 64, 64, [244, 242, 234], 6, seed, 2);
    g.fillStyle = "rgba(0,0,0,0.06)"; for (let y = 0; y < 64; y += 4) g.fillRect(0, y, 64, 1);
    if (mancha <= 0) return; const R = rng(seed + 1); const cx = 34, cy = 34, r = 6 + mancha * 14;
    g.fillStyle = "rgba(255,170,20,0.85)"; g.beginPath(); for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2, rr = r * (0.7 + R() * 0.5); g.lineTo(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr * 1.1); } g.fill();
    g.fillStyle = "rgba(255,200,60,0.9)"; g.beginPath(); g.arc(cx - 2, cy - 2, r * 0.5, 0, 7); g.fill();
    g.fillStyle = "rgba(230,130,10,0.8)"; for (let i = 0; i < 5; i++) g.fillRect(cx - r * 0.6 + i * r * 0.3 | 0, cy + r * 0.8 | 0, 2, 4 + R() * 10 * mancha);   // escorridos
    for (let i = 0; i < 10 * mancha; i++) { g.fillRect(cx + (R() - 0.5) * r * 3 | 0, cy + (R() - 0.5) * r * 3 | 0, 2, 2); }   // respingos
  });
}

// ---------------- PEÇAS REAPROVEITÁVEIS ----------------
export function criaManga(esc = 1, madura = 1) {
  const g = new THREE.Group();
  const t = T(16, 16, (c) => { const gr = c.createLinearGradient(0, 0, 0, 16); gr.addColorStop(0, madura > 0.5 ? "#5a9a2a" : "#3a7a20"); gr.addColorStop(0.35, madura > 0.5 ? "#ffb020" : "#9ac030"); gr.addColorStop(1, madura > 0.5 ? "#ff7a10" : "#e0b020"); c.fillStyle = gr; c.fillRect(0, 0, 16, 16); c.fillStyle = "rgba(230,60,30,0.3)"; c.fillRect(2, 6, 5, 5); });
  const f = new THREE.Mesh(new THREE.SphereGeometry(0.075 * esc, 10, 8), mat(t, 0xffffff, { emissive: 0x6a3000 })); f.scale.set(0.85, 1.25, 0.75); f.rotation.z = 0.25; g.add(f);
  cyl(0.006 * esc, 0.006 * esc, 0.05 * esc, 4, mat(null, 0x4a3a1a), 0.01, 0.1 * esc, 0, g);
  return sombraTudo(g);
}
// olhos de desenho pra objetos que falam (copo, gota de leite): devolve { olhos(tipo), sobr(k) }
function olhosDeObjeto(pai, r, dx, y, z, corPal = 0xf6f1e2) {
  const O = [];
  for (const s of [-1, 1]) {
    const o = esfera(r, 10, 8, mat(null, 0xffffff, { emissive: 0x505050 }), s * dx, y, z, pai);
    const p = esfera(r * 0.6, 8, 6, mat(null, 0x080808), 0, 0, r * 0.55, o);
    const pal = esfera(r * 1.06, 10, 6, mat(null, corPal), 0, 0, 0, o); pal.scale.set(1, 0.05, 1);
    const sob = box(r * 1.6, r * 0.28, r * 0.3, mat(null, 0x1a1a1a), s * dx, y + r * 1.35, z + r * 0.3, pai);
    O.push({ o, p, pal, sob, s });
  }
  pai.userData.olhos = (tipo = "aberto", t = 0) => {   // aberto | meio | fechado | arregalado | desprezo | bravo
    O.forEach(({ o, p, pal, sob, s }) => {
      const fecha = tipo === "fechado" ? 1 : tipo === "meio" ? 0.55 : tipo === "desprezo" ? (s < 0 ? 0.6 : 0.45) : tipo === "bravo" ? 0.4 : 0.05;
      pal.scale.y = fecha; pal.position.y = (1 - fecha) * r; o.scale.setScalar(tipo === "arregalado" ? 1.35 : 1);
      p.position.set(Math.sin(t * 1.7 + s) * r * 0.12, (tipo === "desprezo" ? -0.3 : 0) * r, r * 0.62);
      sob.position.y = y + r * (tipo === "arregalado" ? 1.7 : tipo === "desprezo" && s > 0 ? 1.75 : 1.35);
      sob.rotation.z = tipo === "bravo" ? s * 0.5 : tipo === "desprezo" && s > 0 ? -0.3 : 0;
    });
  };
  pai.userData.olhos("aberto");
  return O;
}
export function criaCopoAmericano(leite = 0.75, op = {}) {
  const g = new THREE.Group();
  const vidro = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.032, 0.105, 12, 1, true), new THREE.MeshLambertMaterial({ color: 0xdff4ee, transparent: true, opacity: 0.38, side: THREE.DoubleSide, flatShading: true }));
  vidro.position.y = 0.0525; g.add(vidro);
  cyl(0.033, 0.032, 0.008, 12, new THREE.MeshLambertMaterial({ color: 0xc8e8e0, transparent: true, opacity: 0.6 }), 0, 0.004, 0, g);
  const anel = new THREE.Mesh(new THREE.TorusGeometry(0.039, 0.003, 4, 12), new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 0.6 })); anel.rotation.x = Math.PI / 2; anel.position.y = 0.075; g.add(anel);
  const liq = cyl(0.036, 0.031, 0.1, 12, mat(null, PALETA.leite, { emissive: 0x302c24 }), 0, 0, 0, g);
  const nivel = (k) => { liq.visible = k > 0.01; liq.scale.y = Math.max(0.01, k); liq.position.y = 0.05 * k + 0.006; };
  nivel(leite);
  // CARA (olhinhos + boca) — some/aparece com mostraCara(true/false)
  const cara = new THREE.Group(); cara.visible = !!op.cara; g.add(cara);
  olhosDeObjeto(cara, 0.012, 0.016, 0.078, 0.046, 0xe8f4f0);
  const boca = esfera(0.012, 10, 6, mat(null, 0x3a0a10), 0, 0.04, 0.041, cara); boca.scale.set(1.3, 0.15, 0.5);
  g.userData = { liq, nivel, cara,
    mostraCara: (v = true) => (cara.visible = v),
    fala: (v) => boca.scale.set(1.3 + v * 0.3, 0.15 + v * 1.1, 0.5),
    olhos: (tipo, t) => cara.userData.olhos(tipo, t) };
  return g;
}
export function criaCaixaLeite() {
  const g = new THREE.Group();
  const t = T(32, 64, (c) => { c.fillStyle = "#f6f1e2"; c.fillRect(0, 0, 32, 64); c.fillStyle = "#2a5ab8"; c.fillRect(0, 0, 32, 14); c.fillRect(0, 52, 32, 12);
    c.fillStyle = "#1a1a1a"; for (const [x, y, w, h] of [[4, 22, 8, 6], [18, 30, 9, 7], [8, 38, 6, 5]]) c.fillRect(x, y, w, h);
    c.fillStyle = "#ffffff"; c.font = "bold 9px monospace"; c.fillText("LEITE", 2, 10); c.fillStyle = "#2a5ab8"; c.font = "bold 6px monospace"; c.fillText("INTEGRAL", 1, 49); c.fillStyle = "#ffffff"; c.fillText("1 LITRO", 3, 61); });
  box(0.075, 0.19, 0.075, mat(t), 0, 0.095, 0, g);
  const topo = new THREE.Mesh(new THREE.CylinderGeometry(0.0001, 0.053, 0.04, 4, 1), mat(null, 0x2a5ab8)); topo.rotation.y = Math.PI / 4; topo.scale.set(1, 1, 0.12); topo.position.y = 0.21; g.add(topo);
  box(0.075, 0.012, 0.012, mat(null, 0xf6f1e2), 0, 0.232, 0, g);
  return sombraTudo(g);
}
export function criaGarrafaLeite() {
  const g = new THREE.Group();
  const perfil = [[0, 0], [0.05, 0], [0.055, 0.01], [0.055, 0.14], [0.045, 0.18], [0.028, 0.21], [0.026, 0.25], [0.03, 0.255], [0, 0.255]].map(([r, y]) => new THREE.Vector2(r, y));
  g.add(new THREE.Mesh(new THREE.LatheGeometry(perfil, 12), mat(null, PALETA.leite, { emissive: 0x3a3630 })));
  g.add(new THREE.Mesh(new THREE.LatheGeometry(perfil.map((v) => new THREE.Vector2(v.x * 1.06, v.y * 1.01)), 12), new THREE.MeshLambertMaterial({ color: 0xe8fff8, transparent: true, opacity: 0.25 })));
  cyl(0.031, 0.031, 0.012, 10, mat(null, 0xc8ccd0, { emissive: 0x202020 }), 0, 0.258, 0, g);
  return sombraTudo(g);
}
export function criaRadioPilha(cor = 0xd8501a) {
  const g = new THREE.Group(); const corpo = mat(null, cor, { emissive: 0x200800 });
  box(0.3, 0.18, 0.09, corpo, 0, 0.09, 0, g);
  const grade = new THREE.Mesh(new THREE.PlaneGeometry(0.15, 0.13), mat(T(16, 16, (c) => { c.fillStyle = "#2a2420"; c.fillRect(0, 0, 16, 16); c.fillStyle = "#d8c8a0"; for (let y = 1; y < 16; y += 2) for (let x = (y % 4 === 1 ? 1 : 2); x < 16; x += 2) c.fillRect(x, y, 1, 1); })));
  grade.position.set(-0.06, 0.09, 0.046); g.add(grade);
  const dial = new THREE.Mesh(new THREE.PlaneGeometry(0.09, 0.05), new THREE.MeshBasicMaterial({ map: T(24, 12, (c) => { c.fillStyle = "#fff0b0"; c.fillRect(0, 0, 24, 12); c.fillStyle = "#3a2a10"; for (let x = 1; x < 24; x += 3) c.fillRect(x, 2, 1, 4); c.fillStyle = "#e02020"; c.fillRect(14, 0, 1, 12); }) }));
  dial.position.set(0.085, 0.12, 0.046); g.add(dial);
  const k = cyl(0.016, 0.016, 0.02, 8, mat(null, 0xe8e0d0), 0.085, 0.05, 0.05, g); k.rotation.x = Math.PI / 2;
  const alca = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.008, 4, 10, Math.PI), mat(null, 0x2a2420)); alca.position.y = 0.18; g.add(alca);
  const ant = cyl(0.004, 0.004, 0.45, 4, mat(null, 0xd0d4d8), 0.12, 0.38, -0.02, g); ant.rotation.z = -0.4;
  const luz = esfera(0.009, 5, 4, new THREE.MeshBasicMaterial({ color: 0xff3020 }), -0.13, 0.165, 0.046, g);
  sombraTudo(g); g.userData = { luz }; return g;
}
export function criaFiltroBarro() {
  const g = new THREE.Group();
  const barro = mat(T(16, 16, (c) => { noise(c, 16, 16, [176, 92, 56], 18, 5701, 1); c.fillStyle = "rgba(255,220,180,0.25)"; c.fillRect(0, 4, 16, 1); c.fillRect(0, 11, 16, 1); }), 0xffffff);
  cyl(0.15, 0.123, 0.3, 14, barro, 0, 0.17, 0, g); cyl(0.16, 0.131, 0.28, 14, barro, 0, 0.47, 0, g);
  cyl(0.17, 0.165, 0.03, 14, barro, 0, 0.62, 0, g); esfera(0.035, 8, 6, barro, 0, 0.65, 0, g);
  box(0.03, 0.03, 0.06, mat(null, 0xf0f0f0), 0, 0.08, 0.16, g); box(0.012, 0.03, 0.012, mat(null, 0xf0f0f0), 0, 0.05, 0.185, g);
  cyl(0.035, 0.035, 0.07, 10, mat(null, 0xc8ccd0, { emissive: 0x181818 }), 0.2, 0.035, 0.08, g);
  return sombraTudo(g);
}
// MEGAFONE de mão (a vó pega e grita). Boca do megafone aponta pra +z. userData.boca = ponto da saída do som
export function criaMegafone() {
  const g = new THREE.Group(); const branco = mat(null, 0xf0ece0, { emissive: 0x141414 }), verm = mat(null, 0xd82a2a, { emissive: 0x200000 });
  const corneta = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.05, 0.3, 14, 1, true), new THREE.MeshLambertMaterial({ color: 0xf0ece0, side: THREE.DoubleSide, emissive: 0x141414 }));
  corneta.rotation.x = Math.PI / 2; corneta.position.z = 0.15; g.add(corneta);
  const aro = new THREE.Mesh(new THREE.TorusGeometry(0.13, 0.012, 4, 14), verm); aro.position.z = 0.3; g.add(aro);
  cyl(0.055, 0.055, 0.14, 12, verm, 0, 0, -0.06, g).rotation.x = Math.PI / 2;
  const cabo = box(0.04, 0.14, 0.05, mat(null, 0x2a2a2a), 0, -0.1, -0.04, g); cabo.rotation.x = 0.25;
  box(0.02, 0.03, 0.02, mat(null, 0xffc838), 0, -0.05, 0.0, g);   // gatilho
  sombraTudo(g); g.userData = { boca: V3(0, 0, 0.3), aro, pegada: V3(0, -0.12, -0.04) }; return g;
}
// CORNETA de alto-falante de quermesse (cinza, num cano), aponta pra +z
export function criaCorneta() {
  const g = new THREE.Group(); const cinza = mat(null, 0x9aa0a0, { emissive: 0x101010 });
  const c = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.07, 0.6, 12, 1, true), new THREE.MeshLambertMaterial({ color: 0x9aa0a0, side: THREE.DoubleSide, emissive: 0x101010 })); c.rotation.x = Math.PI / 2; c.position.z = 0.3; g.add(c);
  const dentro = new THREE.Mesh(new THREE.CircleGeometry(0.07, 10), mat(null, 0x1a1a1a)); dentro.position.z = 0.02; g.add(dentro);
  cyl(0.11, 0.11, 0.2, 10, cinza, 0, 0, -0.08, g).rotation.x = Math.PI / 2;
  const aro = new THREE.Mesh(new THREE.TorusGeometry(0.32, 0.02, 4, 12), cinza); aro.position.z = 0.6; g.add(aro);
  sombraTudo(g); return g;
}
function criaCadeiraFio(cor = 0x1a6ad0) {
  const g = new THREE.Group(); const ferro = mat(null, 0x2a2a2a);
  const fio = recorte(T(16, 16, (c) => { c.clearRect(0, 0, 16, 16); c.fillStyle = "#" + cor.toString(16).padStart(6, "0"); for (let x = 0; x < 16; x += 4) c.fillRect(x, 0, 2, 16); c.fillStyle = "rgba(255,255,255,0.5)"; for (let x = 0; x < 16; x += 4) c.fillRect(x, 0, 1, 16); }, [6, 1]));
  const assento = new THREE.Mesh(new THREE.PlaneGeometry(0.52, 0.48), fio); assento.rotation.x = -Math.PI / 2 + 0.12; assento.position.set(0, 0.42, 0.0); g.add(assento);
  const enc = new THREE.Mesh(new THREE.PlaneGeometry(0.52, 0.55), fio); enc.rotation.x = -0.32; enc.position.set(0, 0.72, -0.3); g.add(enc);
  for (const s of [-1, 1]) {
    const x = s * 0.27; const tb = (a, b) => tuboEntre(g, a, b, 0.012, ferro, 5);
    tb(V3(x, 0, 0.26), V3(x, 0.4, 0.24)); tb(V3(x, 0, -0.3), V3(x, 0.44, -0.24)); tb(V3(x, 0.44, -0.24), V3(x, 1.0, -0.4));
    tb(V3(x, 0.4, 0.24), V3(x, 0.44, -0.24)); tb(V3(x, 0.62, 0.22), V3(x, 0.66, -0.3)); tb(V3(x, 0.4, 0.24), V3(x, 0.62, 0.22)); tb(V3(x, 0, 0.26), V3(x, 0, -0.3));
  }
  tuboEntre(g, V3(-0.27, 1.0, -0.4), V3(0.27, 1.0, -0.4), 0.012, ferro, 5); tuboEntre(g, V3(-0.27, 0.4, 0.24), V3(0.27, 0.4, 0.24), 0.012, ferro, 5);
  return sombraTudo(g);
}
// GALINHA: userData.asas67(t, k) faz o gesto do "67" (asas abertas subindo/descendo alternadas); fala(v) abre o bico
function criaGalinha() {
  const g = new THREE.Group(); const pena = mat(T(16, 16, (c) => { noise(c, 16, 16, [160, 78, 38], 30, 5801, 2); c.fillStyle = "rgba(30,14,6,0.6)"; const R = rng(5802); for (let i = 0; i < 18; i++) c.fillRect(R() * 16 | 0, R() * 16 | 0, 1, 1); }));
  const corpo = new THREE.Group(); corpo.position.y = 0.22; g.add(corpo);
  esfera(0.15, 10, 8, pena, 0, 0, 0, corpo, [0.8, 0.85, 1.15]);
  const rabo = new THREE.Mesh(new THREE.ConeGeometry(0.08, 0.2, 6), mat(null, 0x2a1a10)); rabo.position.set(0, 0.1, -0.16); rabo.rotation.x = -0.7; corpo.add(rabo);
  const cab = new THREE.Group(); cab.position.set(0, 0.13, 0.13); corpo.add(cab);
  esfera(0.065, 8, 6, pena, 0, 0.04, 0.02, cab);
  const bico = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.05, 5), mat(null, 0xf0b020)); bico.rotation.x = Math.PI / 2; bico.position.set(0, 0.04, 0.09); cab.add(bico);
  const bicoB = new THREE.Group(); bicoB.position.set(0, 0.028, 0.07); cab.add(bicoB); const bb = new THREE.Mesh(new THREE.ConeGeometry(0.012, 0.035, 5), mat(null, 0xd89010)); bb.rotation.x = Math.PI / 2; bb.position.z = 0.015; bicoB.add(bb);
  box(0.012, 0.05, 0.07, mat(null, 0xe02020), 0, 0.11, 0.02, cab); box(0.012, 0.035, 0.02, mat(null, 0xe02020), 0, -0.005, 0.075, cab);
  const olhosG = []; for (const s of [-1, 1]) { const o = esfera(0.016, 6, 5, mat(null, 0xffffff, { emissive: 0x404040 }), s * 0.045, 0.06, 0.055, cab); esfera(0.009, 5, 4, mat(null, 0x101010), 0, 0, 0.01, o); olhosG.push(o); }
  const asas = []; for (const s of [-1, 1]) { const p = new THREE.Group(); p.position.set(s * 0.1, 0.04, 0.0); corpo.add(p); const a = esfera(0.1, 8, 6, pena, s * 0.03, -0.04, -0.02, p, [0.25, 0.6, 1.0]); asas.push({ p, s }); }
  const pernas = []; for (const s of [-1, 1]) { const p = new THREE.Group(); p.position.set(s * 0.05, 0.12, 0); g.add(p); cyl(0.008, 0.008, 0.12, 4, mat(null, 0xf0b020), 0, -0.06, 0, p); box(0.05, 0.008, 0.05, mat(null, 0xf0b020), 0, -0.12, 0.015, p); pernas.push(p); }
  g.userData = { corpo, cab, pernas, asas,
    fala: (v) => (bicoB.rotation.x = v * 0.7),
    olhos: (tipo) => olhosG.forEach((o) => o.scale.setScalar(tipo === "arregalado" ? 1.6 : tipo === "fechado" ? 0.3 : 1)),
    asas67: (t, k = 1) => asas.forEach(({ p, s }) => { p.rotation.z = s * k * (1.25 + Math.sin(t * 11 + (s > 0 ? 0 : Math.PI)) * 0.45); p.rotation.x = -k * 0.2; }) };
  return sombraTudo(g);
}
// CACHORRO CARAMELO: deitado dormindo. userData.acorda(k 0..1) levanta a cabeça, fala(v) abre a boca, olhos(tipo)
function criaCachorro() {
  const g = new THREE.Group(); const pelo = mat(T(16, 16, (c) => { noise(c, 16, 16, [204, 136, 60], 16, 5901, 2); c.fillStyle = "rgba(255,230,180,0.5)"; c.fillRect(0, 11, 16, 5); })); const escuro = mat(null, 0x3a2414);
  const corpo = esfera(0.22, 12, 8, pelo, 0, 0.17, 0, g, [0.95, 0.72, 1.75]);
  const pesc = new THREE.Group(); pesc.position.set(0, 0.18, 0.3); g.add(pesc);
  const cab = new THREE.Group(); cab.position.set(0, -0.05, 0.12); pesc.add(cab);
  esfera(0.13, 10, 8, pelo, 0, 0.04, 0, cab, [1, 0.85, 1.05]);
  esfera(0.065, 8, 6, mat(null, 0xe8c090), 0, 0.02, 0.12, cab, [1, 0.7, 1.2]); esfera(0.025, 6, 4, escuro, 0, 0.05, 0.2, cab);
  const mand = new THREE.Group(); mand.position.set(0, -0.0, 0.08); cab.add(mand); esfera(0.05, 8, 5, mat(null, 0xe8c090), 0, -0.02, 0.06, mand, [1, 0.45, 1.3]);
  const dentro = esfera(0.045, 8, 5, mat(null, 0x6a1010), 0, -0.005, 0.18, cab, [1, 0.1, 0.5]); const lingua = esfera(0.025, 6, 4, mat(null, 0xe86a80), 0, -0.01, 0.05, mand, [1, 0.4, 1.4]);
  for (const s of [-1, 1]) { const o = esfera(0.06, 6, 4, mat(null, 0xa86a2a), s * 0.1, 0.1, -0.02, cab, [0.5, 1.2, 0.9]); o.rotation.z = s * 0.9; }
  const fechados = [], abertos = [];
  for (const s of [-1, 1]) { fechados.push(box(0.04, 0.006, 0.01, escuro, s * 0.05, 0.08, 0.115, cab)); const o = esfera(0.022, 8, 6, mat(null, 0xffffff, { emissive: 0x404040 }), s * 0.05, 0.08, 0.1, cab); esfera(0.013, 6, 4, mat(null, 0x101010), 0, 0, 0.012, o); o.visible = false; abertos.push(o); }
  for (const x of [-0.12, 0.12]) esfera(0.05, 6, 4, pelo, x, 0.04, 0.54, g, [0.8, 0.6, 1.8]);
  for (const s of [-1, 1]) esfera(0.08, 6, 4, pelo, s * 0.17, 0.08, -0.2, g, [0.5, 0.6, 1.2]);
  const rabo = new THREE.Group(); rabo.position.set(0, 0.16, -0.36); g.add(rabo); const rb = cyl(0.025, 0.012, 0.28, 5, pelo, 0, 0.0, -0.13, rabo); rb.rotation.x = Math.PI / 2 + 0.3;
  g.userData = { corpo, cab, pesc, rabo, mand,
    acorda: (k) => { pesc.position.y = 0.18 + k * 0.12; pesc.rotation.x = -k * 0.35; },
    fala: (v) => { mand.rotation.x = v * 0.6; dentro.scale.set(1, 0.1 + v * 0.6, 0.5); },
    olhos: (tipo) => { const ab = tipo !== "fechado"; fechados.forEach((f) => (f.visible = !ab)); abertos.forEach((o) => { o.visible = ab; o.scale.setScalar(tipo === "arregalado" ? 1.5 : tipo === "meio" ? 0.8 : 1); }); } };
  return sombraTudo(g);
}
function criaBicicleta() {
  const g = new THREE.Group(); const quadro = mat(null, 0xb02020, { emissive: 0x200000 }), preto = mat(null, 0x181818), cromo = mat(null, 0xc8ccd0, { emissive: 0x202020 });
  const raio = recorte(T(32, 32, (c) => { c.clearRect(0, 0, 32, 32); c.strokeStyle = "#c8ccd0"; c.lineWidth = 1; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.beginPath(); c.moveTo(16, 16); c.lineTo(16 + Math.cos(a) * 15, 16 + Math.sin(a) * 15); c.stroke(); } }));
  for (const z of [-0.52, 0.52]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.025, 5, 18), preto); r.position.set(0, 0.35, z); r.rotation.y = Math.PI / 2; g.add(r); const d = new THREE.Mesh(new THREE.CircleGeometry(0.31, 12), raio); d.position.copy(r.position); d.rotation.y = Math.PI / 2; g.add(d); }
  const mov = V3(0, 0.35, -0.05), sel = V3(0, 0.82, -0.2), gui = V3(0, 0.88, 0.38);
  tuboEntre(g, V3(0, 0.35, -0.52), mov, 0.02, quadro); tuboEntre(g, mov, sel, 0.02, quadro); tuboEntre(g, sel, gui, 0.02, quadro); tuboEntre(g, mov, gui, 0.02, quadro); tuboEntre(g, V3(0, 0.35, -0.52), sel, 0.014, quadro);
  tuboEntre(g, gui, V3(0, 0.35, 0.52), 0.015, cromo); tuboEntre(g, V3(-0.28, 0.98, 0.34), V3(0.28, 0.98, 0.34), 0.013, cromo); tuboEntre(g, gui, V3(0, 0.98, 0.34), 0.015, cromo);
  box(0.12, 0.05, 0.24, preto, 0, 0.88, -0.22, g);
  box(0.16, 0.02, 0.34, cromo, 0, 0.7, -0.5, g); tuboEntre(g, V3(0.07, 0.7, -0.66), V3(0.07, 0.35, -0.52), 0.008, cromo); tuboEntre(g, V3(-0.07, 0.7, -0.66), V3(-0.07, 0.35, -0.52), 0.008, cromo);
  const camp = cyl(0.03, 0.03, 0.03, 8, cromo, 0.22, 0.98, 0.34, g); camp.rotation.z = Math.PI / 2;
  return sombraTudo(g);
}
function roupa(desenho, w, h, cw, ch) {
  const geo = new THREE.PlaneGeometry(w, h, 6, 6); geo.translate(0, -h / 2, 0);
  const m = new THREE.Mesh(geo, recorte(pix(tex(cw, ch, desenho)))); m.castShadow = true; m.receiveShadow = true;
  m.userData.base = geo.attributes.position.array.slice(); m.userData.h = h; return m;
}
// MANGUEIRA (pé de manga): tronco torto, copa de bolotas facetadas, mangas penduradas em pivôs (balançam/caem)
function criaMangueira(R, nMangas = 30, seed = 6200) {
  const arvore = new THREE.Group();
  const casca = mat(T(8, 16, (c) => { noise(c, 8, 16, [84, 62, 44], 24, seed + 1, 1); c.fillStyle = "rgba(20,12,6,0.5)"; for (let x = 0; x < 8; x += 3) c.fillRect(x, 0, 1, 16); }, [2, 3]), 0xffffff, { flat: true });
  const galho = (a, b, r0, r1) => { const v = new THREE.Vector3().subVectors(b, a); const m = cyl(r1, r0, v.length(), 7, casca, 0, 0, 0, arvore); m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(V3(0, 1, 0), v.normalize()); };
  galho(V3(0, 0, 0), V3(0.2, 1.8, 0.1), 0.34, 0.26); galho(V3(0.2, 1.8, 0.1), V3(1.6, 3.1, 0.8), 0.22, 0.12); galho(V3(0.2, 1.8, 0.1), V3(-0.8, 3.3, -0.4), 0.22, 0.12); galho(V3(0.2, 1.8, 0.1), V3(0.6, 3.6, -1.2), 0.18, 0.1);
  galho(V3(0, 0.05, 0), V3(0.55, -0.02, 0.4), 0.14, 0.06); galho(V3(0, 0.05, 0), V3(-0.5, -0.02, 0.3), 0.14, 0.06);
  const copa = new THREE.Group(); arvore.add(copa);
  const blobs = [[0.3, 4.2, -0.3, 2.0], [1.9, 3.7, 0.9, 1.6], [-1.2, 3.8, -0.6, 1.6], [0.9, 4.6, -1.4, 1.5], [-0.4, 3.6, 1.1, 1.4], [2.6, 3.4, -0.5, 1.2], [-1.8, 3.4, 0.9, 1.1]];
  const copaMats = [mat(folhagem(seed + 2), 0xffffff, { flat: true, emissive: 0x0c2208 }), mat(folhagem(seed + 3), 0xd8ffc8, { flat: true, emissive: 0x0c2208 })];
  const COPAS = blobs.map(([x, y, z, r], i) => { const geo = new THREE.IcosahedronGeometry(r, 1); const p = geo.attributes.position;
    for (let j = 0; j < p.count; j++) { const k = 1 + Math.sin(p.getX(j) * 3.1 + i) * Math.cos(p.getZ(j) * 2.7) * 0.14; p.setXYZ(j, p.getX(j) * k, p.getY(j) * k * 0.78, p.getZ(j) * k); }
    geo.computeVertexNormals(); const m = new THREE.Mesh(geo, copaMats[i % 2]); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; copa.add(m); return m; });
  const MANGAS = [];
  for (let i = 0; i < nMangas; i++) {
    const b = blobs[i % blobs.length]; const a = R() * Math.PI * 2, d = 0.55 + R() * 0.35;
    const px = b[0] + Math.cos(a) * b[3] * d, pz = b[2] + Math.sin(a) * b[3] * d, py = b[1] - b[3] * 0.78 * Math.sqrt(Math.max(0.05, 1 - d * d)) - 0.05;
    const piv = new THREE.Group(); piv.position.set(px, py, pz); arvore.add(piv);
    const fio = cyl(0.005, 0.005, 0.22, 3, mat(null, 0x3a5a1a), 0, -0.11, 0, piv);
    const m = criaManga(1.15 + R() * 0.35, R() < 0.8 ? 1 : 0); m.position.y = -0.3; piv.add(m);
    MANGAS.push({ piv, m, fio, f: R() * 6, local: V3(px, py - 0.3, pz) });
  }
  return { arvore, copa, COPAS, MANGAS };
}
// TELEFONE DE DISCO com fio enrolado. userData: disca(k) gira o disco, atualizaFio() refaz o fio até onde o fone estiver
// (o fone é userData.fone: pode ser preso na mão da vó com attach(); depois chamar atualizaFio() todo quadro)
export function criaTelefoneDisco(cor = 0xb82a2a) {
  const g = new THREE.Group(); const plast = mat(null, cor, { emissive: 0x200404 });
  box(0.2, 0.08, 0.22, plast, 0, 0.04, 0, g); const frente = box(0.2, 0.05, 0.12, plast, 0, 0.095, -0.03, g); frente.rotation.x = -0.35;
  const disco = new THREE.Group(); disco.position.set(0, 0.11, 0.05); disco.rotation.x = -1.2; g.add(disco);
  const dT = recorte(T(32, 32, (c) => { c.clearRect(0, 0, 32, 32); c.fillStyle = "#f0ece0"; c.beginPath(); c.arc(16, 16, 15, 0, 7); c.fill(); c.globalCompositeOperation = "destination-out"; for (let i = 0; i < 10; i++) { const a = -0.6 - i * 0.48; c.beginPath(); c.arc(16 + Math.cos(a) * 10.5, 16 + Math.sin(a) * 10.5, 2.6, 0, 7); c.fill(); } c.globalCompositeOperation = "source-over"; c.fillStyle = "#c8c0a8"; c.beginPath(); c.arc(16, 16, 5, 0, 7); c.fill(); }));
  const dm = new THREE.Mesh(new THREE.CircleGeometry(0.075, 16), dT); disco.add(dm);
  const fundo = new THREE.Mesh(new THREE.CircleGeometry(0.074, 16), mat(T(16, 16, (c) => { c.fillStyle = "#f6f1e2"; c.fillRect(0, 0, 16, 16); c.fillStyle = "#1a1a1a"; for (let i = 0; i < 10; i++) { const a = -0.6 - i * 0.48; c.fillRect(8 + Math.cos(a) * 5.2 | 0, 8 + Math.sin(a) * 5.2 | 0, 1, 1); } }))); fundo.position.z = -0.002; disco.add(fundo);
  // fone (gancho em cima)
  const fone = new THREE.Group(); fone.position.set(0, 0.15, -0.02); g.add(fone);
  box(0.24, 0.03, 0.04, plast, 0, 0, 0, fone);
  for (const s of [-1, 1]) { const e = cyl(0.035, 0.03, 0.04, 10, plast, s * 0.12, -0.015, 0, fone); }
  for (const s of [-1, 1]) box(0.02, 0.03, 0.03, plast, s * 0.12, 0.125, -0.02, g);
  const fioM = mat(null, cor === 0xb82a2a ? 0x8a1a1a : 0x1a1a1a); let fio = null;
  const base = V3(-0.1, 0.03, 0.0), ponta = V3(-0.12, -0.03, 0);
  const atualizaFio = () => {
    g.updateMatrixWorld(true); const a = base.clone(); const b = g.worldToLocal(fone.localToWorld(ponta.clone()));
    const pts = []; const d = new THREE.Vector3().subVectors(b, a); const L = d.length(); const n = d.clone().normalize(); const u = new THREE.Vector3(0, 1, 0).cross(n); if (u.lengthSq() < 1e-4) u.set(1, 0, 0); u.normalize(); const w = n.clone().cross(u);
    const voltas = Math.max(8, L * 70), N = Math.round(voltas * 6);
    for (let i = 0; i <= N; i++) { const k = i / N, an = k * voltas * Math.PI * 2; const p = a.clone().addScaledVector(d, k); p.y -= Math.sin(k * Math.PI) * Math.min(0.25, L * 0.35); p.addScaledVector(u, Math.cos(an) * 0.011).addScaledVector(w, Math.sin(an) * 0.011); pts.push(p); }
    if (fio) { g.remove(fio); fio.geometry.dispose(); }
    fio = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), N, 0.0025, 3), fioM); g.add(fio);
  };
  atualizaFio(); sombraTudo(g);
  g.userData = { fone, disco, atualizaFio, disca: (k) => (dm.rotation.z = -k * 4.5), noGancho: () => { g.add(fone); fone.position.set(0, 0.15, -0.02); fone.rotation.set(0, 0, 0); atualizaFio(); } };
  return g;
}
// LIQUIDIFICADOR: userData.bate(t, k) gira a vitamina e chacoalha; tampa(k 0..1) faz a tampa voar
export function criaLiquidificador() {
  const g = new THREE.Group(); const base = new THREE.Group(); g.add(base);
  box(0.17, 0.13, 0.17, mat(null, 0xf0ece0, { emissive: 0x141414 }), 0, 0.065, 0, base); box(0.12, 0.02, 0.01, mat(null, 0x1a1a1a), 0, 0.07, 0.086, base);
  for (let i = 0; i < 4; i++) box(0.02, 0.012, 0.01, mat(null, [0xd82a2a, 0xffc838, 0x2a6ad8, 0x3a9a3a][i]), -0.045 + i * 0.03, 0.07, 0.092, base);
  const copo = new THREE.Mesh(new THREE.CylinderGeometry(0.085, 0.06, 0.26, 4, 1, true), new THREE.MeshLambertMaterial({ color: 0xe8fff8, transparent: true, opacity: 0.3, side: THREE.DoubleSide, flatShading: true }));
  copo.rotation.y = Math.PI / 4; copo.position.y = 0.26; base.add(copo);
  const vit = new THREE.Mesh(new THREE.CylinderGeometry(0.072, 0.055, 0.2, 4), mat(null, 0xffc870, { emissive: 0x3a2808 })); vit.rotation.y = Math.PI / 4; vit.position.y = 0.23; base.add(vit);
  const pedacos = []; for (let i = 0; i < 6; i++) pedacos.push(box(0.025, 0.025, 0.025, mat(null, 0xff9a1a, { emissive: 0x3a1a00 }), 0, 0.2, 0, base));
  const tampa = new THREE.Group(); tampa.position.y = 0.4; g.add(tampa); cyl(0.09, 0.09, 0.025, 4, mat(null, 0x1a1a1a), 0, 0, 0, tampa).rotation.y = Math.PI / 4; cyl(0.025, 0.025, 0.03, 8, mat(null, 0x1a1a1a), 0, 0.025, 0, tampa);
  sombraTudo(g);
  g.userData = { tampa, vit, base,
    bate: (t, k = 1) => { base.position.set(Math.sin(t * 70) * 0.004 * k, 0, Math.cos(t * 63) * 0.004 * k); vit.rotation.y = Math.PI / 4 + t * 25 * k; vit.scale.set(1, 1 + Math.sin(t * 40) * 0.05 * k, 1); pedacos.forEach((p, i) => { const a = t * 18 * k + i; p.position.set(Math.cos(a) * 0.04, 0.15 + ((i * 0.03 + t * 0.5 * k) % 0.15), Math.sin(a) * 0.04); p.rotation.set(a, a * 1.3, 0); }); },
    voaTampa: (k) => { tampa.position.set(k * 0.4, 0.4 + Math.sin(Math.min(k, 1) * Math.PI * 0.9) * 1.4 + k * 0.2, k * 0.2); tampa.rotation.set(k * 9, 0, k * 13); } };
  return g;
}

// ================= QUINTAL DA VÓ =================
export function criaQuintal(op = {}) {
  const estranho = op.estranho ?? 1;           // 0 = quintal normal, 1 = com o toque dreamcore (manga-lua, 2ª lua de leite, leite subindo)
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0xffb898); cena.fog = new THREE.Fog(0xffb4a0, 24, 110);
  const R = rng(6000);
  // ---- céu de fim de tarde
  const ceuT = pix(tex(256, 128, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#5a4aa0"); gr.addColorStop(0.2, "#8a78c8"); gr.addColorStop(0.36, "#ff9ab0"); gr.addColorStop(0.46, "#ffb890"); gr.addColorStop(0.5, "#ffd890"); gr.addColorStop(0.53, "#ffb898"); gr.addColorStop(1, "#c07060");
    g.fillStyle = gr; g.fillRect(0, 0, w, h); const r2 = rng(6001);
    for (let i = 0; i < 160; i++) { const y = h * (0.15 + r2() * 0.32), x = r2() * w, l = 8 + r2() * 46; g.fillStyle = r2() < 0.5 ? "rgba(255,210,220,0.55)" : "rgba(170,110,170,0.35)"; g.fillRect(x | 0, y | 0, l | 0, 1 + (r2() * 2 | 0)); }
    g.fillStyle = "#fff4e0"; for (let i = 0; i < 40; i++) g.fillRect(r2() * w | 0, r2() * h * 0.15 | 0, 1, 1);
  }));
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(300, 24, 12), new THREE.MeshBasicMaterial({ map: ceuT, side: THREE.BackSide, fog: false })); cena.add(ceu);
  const SOLDIR = V3(-5.5, 7.5, 6.5).normalize();             // direção da LUZ do sol (alta o bastante pra não sombrear o quintal todo)
  const SOLCEU = V3(-1, 0.12, -0.55).normalize();            // onde o DISCO do sol aparece no céu (baixo, fim de tarde)
  const sol = esfera(14, 20, 12, brilho(0xffe8a0), ...SOLCEU.clone().multiplyScalar(260).toArray(), cena); sol.castShadow = false; sol.receiveShadow = false;
  const haloTex = tex(64, 64, (g) => { const gr = g.createRadialGradient(32, 32, 2, 32, 32, 32); gr.addColorStop(0, "rgba(255,220,160,0.9)"); gr.addColorStop(0.4, "rgba(255,160,120,0.35)"); gr.addColorStop(1, "rgba(255,140,140,0)"); g.fillStyle = gr; g.fillRect(0, 0, 64, 64); });
  const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex, fog: false, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
  halo.position.copy(sol.position); halo.scale.setScalar(150); cena.add(halo);
  // ---- chão
  const fora = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), mat(terra())); fora.rotation.x = -Math.PI / 2; fora.position.y = -0.02; fora.receiveShadow = true; cena.add(fora);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(14, 12), mat(cimentoVermelho(), 0xffffff)); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
  // ---- CASA da vó (frente em z=-5)
  const casa = new THREE.Group(); cena.add(casa);
  boxM(12.4, 2.9, 4, mat(pinturaCasa(), 0xffffff), 0, 1.45, -7, casa, 2);
  box(12.42, 0.85, 4.02, mat(chapisco([70, 130, 60], 6101), 0xffffff), 0, 0.425, -7, casa);
  box(12.6, 0.22, 4.3, mat(chapisco([190, 186, 176], 6102), 0xffffff), 0, 3.0, -7, casa);
  const jan = new THREE.Group(); jan.position.set(-1.6, 1.55, -4.99); casa.add(jan);
  const vidroJ = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 1.0), new THREE.MeshBasicMaterial({ map: T(32, 32, (c) => { c.fillStyle = "#3a2a2a"; c.fillRect(0, 0, 32, 32); c.fillStyle = "#e86a60"; for (let x = 0; x < 32; x += 6) c.fillRect(x, 0, 3, 32); c.fillStyle = "#ffe0a0"; for (let y = 2; y < 32; y += 6) for (let x = 1; x < 32; x += 6) c.fillRect(x, y, 2, 2); c.fillStyle = "#2a5a20"; c.fillRect(0, 15, 32, 2); c.fillRect(15, 0, 2, 32); }) }));
  vidroJ.position.z = 0.01; jan.add(vidroJ);
  const madeira = mat(T(8, 16, (c) => { noise(c, 8, 16, [60, 120, 50], 20, 6103, 1); c.fillStyle = "rgba(0,0,0,0.3)"; for (let y = 0; y < 16; y += 3) c.fillRect(0, y, 8, 1); }));
  for (const s of [-1, 1]) { const f = box(0.55, 1.0, 0.04, madeira, 0, 0, 0, jan); f.position.set(s * 0.85, 0, 0.22); f.rotation.y = s * 1.1; }
  box(1.3, 0.06, 0.2, mat(null, 0xe8e0d0), 0, -0.53, 0.08, jan);
  const radio = criaRadioPilha(); radio.position.set(0.28, -0.5, 0.08); jan.add(radio);
  const porta = new THREE.Group(); porta.position.set(1.4, 0, -4.99); casa.add(porta);
  box(1.0, 2.15, 0.02, mat(null, 0x2a1a14), 0, 1.07, 0, porta);
  const cortina = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 2.0, 6, 6), mat(T(16, 32, (c) => { c.fillStyle = "#f6f1e2"; c.fillRect(0, 0, 16, 32); for (let y = 2; y < 32; y += 7) for (let x = (y % 2) * 3 + 2; x < 16; x += 7) { c.fillStyle = "#ff8a1a"; c.fillRect(x, y, 3, 3); c.fillStyle = "#4f8f3a"; c.fillRect(x + 1, y + 3, 1, 2); } c.fillStyle = "rgba(0,0,0,0.15)"; for (let x = 0; x < 16; x += 3) c.fillRect(x, 0, 1, 32); }), 0xffffff, { double: true }));
  cortina.position.set(0, 1.08, 0.04); porta.add(cortina); const cortinaBase = cortina.geometry.attributes.position.array.slice();
  box(1.1, 0.08, 0.06, mat(null, 0xe8e0d0), 0, 2.18, 0.03, porta); box(0.8, 0.02, 0.5, mat(null, 0x8a4a2a), 0, 0.01, 0.35, porta);
  // megafone de mão pendurado num prego ao lado da porta (a vó pega)
  const megafone = criaMegafone(); megafone.position.set(2.15, 1.45, -4.82); megafone.rotation.set(0.0, 0.3, 0); cena.add(megafone);
  // ---- LAJE
  const laje = new THREE.Group(); laje.position.y = 3.11; cena.add(laje);
  const tij = mat(tijoloBaiano(), 0xffffff);
  boxM(4.5, 1.2, 0.18, tij, -1.2, 0.6, -6.6, laje, 0.5); boxM(0.18, 1.2, 2.2, tij, -3.4, 0.6, -7.6, laje, 0.5); boxM(2.2, 0.7, 0.18, tij, 1.9, 0.35, -6.6, laje, 0.5);
  const ferro = mat(null, 0x6a3a2a);
  for (const [x, z] of [[-3.4, -6.6], [1.0, -6.6], [3.1, -6.6], [-3.4, -8.6], [5.8, -5.3], [-5.8, -5.3]]) for (let k = 0; k < 4; k++) { const v = cyl(0.008, 0.008, 1.6 + k * 0.1, 4, ferro, x + (k % 2) * 0.06, 0.8 + k * 0.05, z + (k > 1) * 0.06, laje); v.rotation.z = (k - 1.5) * 0.03; }
  const caixa = new THREE.Group(); caixa.position.set(3.8, 0, -7.4); laje.add(caixa);
  cyl(0.75, 0.62, 0.95, 16, mat(null, 0x2a6ad8, { emissive: 0x081840 }), 0, 0.48, 0, caixa); cyl(0.8, 0.8, 0.1, 16, mat(null, 0x2a6ad8, { emissive: 0x081840 }), 0, 1.0, 0, caixa); esfera(0.12, 8, 4, mat(null, 0x2a6ad8), 0, 1.05, 0, caixa);
  const antena = new THREE.Group(); antena.position.set(-4.6, 0, -6.2); laje.add(antena); const al = mat(null, 0xb8bcc0, { emissive: 0x202020 });
  cyl(0.02, 0.02, 2.6, 5, al, 0, 1.3, 0, antena); const haste = cyl(0.015, 0.015, 1.4, 4, al, 0, 2.5, 0, antena); haste.rotation.x = Math.PI / 2;
  for (let i = 0; i < 6; i++) { const e = cyl(0.008, 0.008, 0.9 - i * 0.1, 4, al, 0, 2.5, -0.6 + i * 0.24, antena); e.rotation.z = Math.PI / 2; }
  // corneta de quermesse num cano na quina da laje, apontada pro quintal
  const corneta = new THREE.Group(); corneta.position.set(5.6, 0, -5.4); laje.add(corneta);
  cyl(0.03, 0.03, 1.8, 6, al, 0, 0.9, 0, corneta); const cornetaAlto = criaCorneta(); cornetaAlto.position.set(0, 1.75, 0.05); cornetaAlto.rotation.set(0.35, -0.55, 0); corneta.add(cornetaAlto);
  const fioCorn = new THREE.Mesh(new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(V3(5.6, 4.7, -5.45), V3(4.5, 3.6, -5.2), V3(2.0, 2.6, -4.98)), 12, 0.006, 3), mat(null, 0x1a1a1a)); cena.add(fioCorn);
  // ---- MUROS + cacos de vidro + portão
  const muroM = mat(chapisco(), 0xffffff);
  boxM(0.2, 2.2, 10.2, muroM, -6.1, 1.1, 0, cena, 1);
  boxM(0.2, 2.2, 4.0, muroM, 6.1, 1.1, -3.0, cena, 1); boxM(0.2, 2.2, 2.8, muroM, 6.1, 1.1, 3.6, cena, 1);
  for (const z of [-0.95, 2.15]) box(0.3, 2.4, 0.3, mat(chapisco([200, 196, 188], 6104)), 6.1, 1.2, z, cena);
  {
    const n = 150, cg = new THREE.TetrahedronGeometry(0.06, 0); const im = new THREE.InstancedMesh(cg, new THREE.MeshLambertMaterial({ transparent: true, opacity: 0.85, emissive: 0x101810 }), n);
    const cores = [new THREE.Color(0x2a8a3a), new THREE.Color(0x8a4a1a), new THREE.Color(0xc8f0e8), new THREE.Color(0x3aa04a)]; const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler();
    for (let i = 0; i < n; i++) {
      let x, z; if (i < 80) { x = -6.1 + (R() - 0.5) * 0.16; z = -5 + i / 80 * 10.1; } else if (i < 112) { x = 6.1 + (R() - 0.5) * 0.16; z = -5 + (i - 80) / 32 * 4; } else { x = 6.1 + (R() - 0.5) * 0.16; z = 2.2 + (i - 112) / 38 * 2.8; }
      e.set(R() * 3, R() * 3, R() * 3); q.setFromEuler(e); const s = 0.6 + R() * 1.1; m4.compose(V3(x, 2.22, z), q, V3(s * 0.6, s * 1.6, s)); im.setMatrixAt(i, m4); im.setColorAt(i, cores[i % 4]);
    }
    im.castShadow = true; cena.add(im);
  }
  const portao = new THREE.Group(); portao.position.set(6.08, 0, 0.6); cena.add(portao);
  const grade = recorte(T(32, 32, (c) => { c.clearRect(0, 0, 32, 32); c.fillStyle = "#e8e4dc"; for (let x = 1; x < 32; x += 4) c.fillRect(x, 0, 2, 32); c.fillRect(0, 0, 32, 2); c.fillRect(0, 15, 32, 2); c.fillRect(0, 30, 32, 2); c.fillStyle = "#a0502a"; c.fillRect(5, 20, 2, 3); c.fillRect(21, 6, 2, 2); c.strokeStyle = "#e8e4dc"; c.beginPath(); c.arc(16, 8, 5, 0, 7); c.stroke(); }));
  const folhaP = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 2.0), grade); folhaP.rotation.y = -Math.PI / 2; folhaP.position.y = 1.02; folhaP.castShadow = true; portao.add(folhaP);
  // ---- 2 MANGUEIRAS: a grande do quintal + a do vizinho por cima do muro
  const M1 = criaMangueira(R, 30, 6200); M1.arvore.position.set(-3.7, 0, -2.6); cena.add(M1.arvore);
  const M2 = criaMangueira(R, 12, 6250); M2.arvore.position.set(-8.6, 0, 2.0); M2.arvore.rotation.y = 2.2; M2.arvore.scale.setScalar(1.15); cena.add(M2.arvore);
  cena.updateMatrixWorld(true);
  const MANGAS = M1.MANGAS.map((M) => ({ ...M, base: M1.arvore.localToWorld(M.local.clone()) }));
  for (let i = 0; i < 6; i++) { const m = criaManga(1.3); m.position.set(-3.7 + (R() - 0.5) * 3.4, 0.06, -2.4 + (R() - 0.5) * 3); m.rotation.set(Math.PI / 2, R() * 6, 0); cena.add(m); }
  esfera(0.07, 7, 5, mat(T(8, 8, (c) => { noise(c, 8, 8, [230, 200, 120], 40, 6204, 1); })), -1.9, 0.03, 0.4, cena, [0.7, 0.35, 1.1]);   // caroço chupado
  const folhaG = new THREE.PlaneGeometry(0.16, 0.06); const folhaM = new THREE.MeshLambertMaterial({ color: 0x4a8a2a, side: THREE.DoubleSide }), folhaSeca = new THREE.MeshLambertMaterial({ color: 0xc8a030, side: THREE.DoubleSide });
  const FOLHAS = Array.from({ length: 14 }, (_, i) => { const f = new THREE.Mesh(folhaG, i % 3 ? folhaM : folhaSeca); f.castShadow = true; cena.add(f); return { f, x: -3.7 + (R() - 0.5) * 5, z: -2.6 + (R() - 0.5) * 4, f0: R() * 10, vx: (R() - 0.5), vz: R() }; });
  // ---- VARAL
  const varal = new THREE.Group(); varal.position.set(0, 0, -3.15); cena.add(varal);
  const mad = mat(null, 0x6a4a2a);
  cyl(0.04, 0.05, 2.1, 6, mad, 0.6, 1.05, 0, varal); cyl(0.04, 0.05, 2.1, 6, mad, 5.4, 1.05, 0, varal);
  const curva = new THREE.QuadraticBezierCurve3(V3(0.6, 2.0, 0), V3(3.0, 1.62, 0), V3(5.4, 2.0, 0));
  varal.add(new THREE.Mesh(new THREE.TubeGeometry(curva, 16, 0.007, 3), mat(null, 0xe8e8e8)));
  const yV = (x) => curva.getPoint((x - 0.6) / 4.8).y;
  const pecas = [
    [roupa((c) => { c.clearRect(0, 0, 24, 32); c.fillStyle = "#f4f0e4"; c.fillRect(4, 0, 4, 6); c.fillRect(16, 0, 4, 6); c.fillRect(2, 6, 20, 26); c.clearRect(8, 0, 8, 10); c.fillStyle = "rgba(200,170,90,0.6)"; c.fillRect(2, 8, 3, 6); c.fillRect(19, 8, 3, 6); c.fillStyle = "#e8901a"; c.fillRect(10, 18, 4, 4); }, 0.55, 0.75, 24, 32), 1.3],
    [roupa((c) => { c.fillStyle = "#ff9a1a"; c.fillRect(0, 0, 32, 48); c.fillStyle = "#1a1210"; for (let y = 2; y < 48; y += 6) { c.beginPath(); c.moveTo(0, y); for (let x = 0; x <= 32; x += 4) c.lineTo(x, y + Math.sin(x * 0.5 + y) * 2); c.lineTo(32, y + 2); c.lineTo(0, y + 2); c.fill(); }
      c.fillStyle = "#ffd080"; c.beginPath(); c.arc(16, 22, 9, 0, 7); c.fill(); c.fillStyle = "#1a1210"; c.fillRect(11, 19, 3, 3); c.fillRect(18, 19, 3, 3); c.fillRect(15, 24, 2, 2); c.fillStyle = "#ffffff"; c.fillRect(12, 19, 1, 1); c.fillRect(19, 19, 1, 1); c.fillStyle = "#3a9a3a"; c.fillRect(0, 44, 32, 4); }, 0.9, 1.35, 32, 48), 2.35],
    [roupa((c) => { c.clearRect(0, 0, 32, 24); c.fillStyle = "#f0c8a8"; c.fillRect(0, 0, 32, 10); c.beginPath(); c.moveTo(0, 10); c.lineTo(6, 24); c.lineTo(13, 24); c.lineTo(16, 16); c.lineTo(19, 24); c.lineTo(26, 24); c.lineTo(32, 10); c.fill(); c.fillStyle = "#e8a0a0"; c.fillRect(0, 0, 32, 2); }, 0.75, 0.55, 32, 24), 3.45],
    [roupa((c) => { c.clearRect(0, 0, 16, 24); c.fillStyle = "#f6f1e2"; c.fillRect(2, 0, 5, 18); c.fillRect(2, 16, 8, 5); c.fillRect(9, 0, 5, 14); c.fillStyle = "#2a5ab8"; c.fillRect(2, 0, 5, 2); c.fillRect(9, 0, 5, 2); c.fillStyle = "#c8b890"; c.fillRect(2, 18, 3, 3); }, 0.3, 0.45, 16, 24), 4.2],
    [roupa((c) => { c.fillStyle = "#3a6ad0"; c.fillRect(0, 0, 24, 24); c.fillStyle = "#ffffff"; for (let i = 0; i < 24; i += 6) c.fillRect(0, i, 24, 2); }, 0.55, 0.55, 24, 24), 4.85],
  ];
  const ROUPAS = pecas.map(([m, x], i) => { m.position.set(x, yV(x) - 0.01, 0); varal.add(m); for (const dx of [-0.2, 0.2]) box(0.02, 0.06, 0.02, mat(null, [0xe02020, 0x20a040, 0xf0c020, 0x2a6ad8][(i + (dx > 0)) % 4]), x + dx, yV(x + dx) + 0.01, 0, varal); m.userData.f = i * 1.3; return m; });
  // ---- cadeira de fio + MESINHA xadrez com leite e manga
  const cadeira = criaCadeiraFio(0x1a6ad0); cadeira.position.set(-2.2, 0, -0.55); cadeira.rotation.y = 0.35; cena.add(cadeira);
  const mesa = new THREE.Group(); mesa.position.set(-1.05, 0, -0.1); cena.add(mesa);
  boxM(0.82, 0.12, 0.82, mat(xadrez("#c81e1e", "#e87a6a"), 0xffffff), 0, 0.7, 0, mesa, 0.2);
  for (const [x, z] of [[-0.32, -0.32], [0.32, -0.32], [-0.32, 0.32], [0.32, 0.32]]) cyl(0.022, 0.022, 0.64, 5, mat(null, 0xe8e8e0), x, 0.32, z, mesa);
  const copo = criaCopoAmericano(0.8); copo.position.set(0.14, 0.76, 0.16); mesa.add(copo);
  const caixaL = criaCaixaLeite(); caixaL.position.set(-0.22, 0.76, -0.18); caixaL.rotation.y = 0.4; mesa.add(caixaL);
  const garrafa = criaGarrafaLeite(); garrafa.position.set(0.22, 0.76, -0.2); mesa.add(garrafa);
  cyl(0.15, 0.11, 0.025, 14, new THREE.MeshLambertMaterial({ color: 0xc8761a, transparent: true, opacity: 0.8, emissive: 0x2a1000 }), -0.08, 0.775, 0.14, mesa);   // prato de vidro âmbar
  const polpa = mat(null, 0xffb020, { emissive: 0x3a2000 });
  for (const s of [-1, 1]) { const metade = new THREE.Group(); metade.position.set(-0.08 + s * 0.06, 0.8, 0.14); metade.rotation.y = s * 0.4; mesa.add(metade); esfera(0.06, 8, 4, mat(null, 0x5a9a2a), 0, 0, 0, metade, [1, 0.35, 1.3]);
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) box(0.026, 0.03, 0.026, polpa, a * 0.03, 0.025 - (Math.abs(a) + Math.abs(b)) * 0.004, b * 0.034, metade); }
  box(0.012, 0.004, 0.2, mat(null, 0xc8ccd0, { emissive: 0x202020 }), 0.28, 0.765, 0.18, mesa).rotation.y = 0.5;
  // ---- filtro de barro, tanque, balde, mangueira de jardim
  const filtro = criaFiltroBarro(); filtro.position.set(0.35, 0.45, -4.75); cena.add(filtro);
  box(0.5, 0.45, 0.4, mat(null, 0x6a4a2a), 0.35, 0.225, -4.75, cena);
  const tanque = new THREE.Group(); tanque.position.set(4.6, 0, -4.45); cena.add(tanque);
  const conc = mat(chapisco([168, 168, 160], 6301), 0xffffff);
  box(1.1, 0.12, 0.6, conc, 0, 0.88, 0, tanque); box(1.1, 0.3, 0.06, conc, 0, 1.0, 0.27, tanque); box(0.06, 0.3, 0.6, conc, -0.52, 1.0, 0, tanque); box(0.06, 0.3, 0.6, conc, 0.52, 1.0, 0, tanque);
  box(0.5, 0.02, 0.5, mat(T(8, 8, (c) => { c.fillStyle = "#a8a8a0"; c.fillRect(0, 0, 8, 8); c.fillStyle = "#808078"; for (let y = 0; y < 8; y += 2) c.fillRect(0, y, 8, 1); })), 0.25, 0.95, 0, tanque).rotation.x = -0.25;
  box(0.18, 0.82, 0.18, conc, 0, 0.41, -0.1, tanque);
  box(0.1, 0.04, 0.06, mat(null, 0x2a6ad8), 0.3, 0.99, 0.08, tanque);
  cyl(0.015, 0.015, 0.16, 5, mat(null, 0xc8ccd0), -0.2, 1.38, -0.28, tanque).rotation.x = Math.PI / 2;
  cyl(0.17, 0.13, 0.3, 12, mat(null, 0xd82a2a, { emissive: 0x200000 }), 3.75, 0.15, -4.25, cena);
  const agua = new THREE.Mesh(new THREE.CircleGeometry(0.15, 12), mat(null, 0x80c8e0, { emissive: 0x103040 })); agua.rotation.x = -Math.PI / 2; agua.position.set(3.75, 0.26, -4.25); cena.add(agua);
  { const pts = []; for (let i = 0; i < 70; i++) { const a = i * 0.36, rr = 0.25 + i * 0.0025; pts.push(V3(3.2 + Math.cos(a) * rr, 0.025 + i * 0.0008, -3.55 + Math.sin(a) * rr)); } pts.push(V3(3.6, 0.03, -3.2), V3(4.0, 0.05, -2.8));
    cena.add(sombraTudo(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 140, 0.022, 5), mat(null, 0x2aa04a, { emissive: 0x041a08 })))); }
  // ---- bicicleta barra forte
  const bici = criaBicicleta(); bici.position.set(-5.78, 0, 2.2); bici.rotation.set(0, 0, 0.12); cena.add(bici);
  // ---- GALINHEIRO (canto da frente, junto do muro direito)
  const galinheiro = new THREE.Group(); galinheiro.position.set(5.1, 0, 4.0); galinheiro.rotation.y = -Math.PI / 2; cena.add(galinheiro);
  const tela = new THREE.MeshLambertMaterial({ map: T(8, 8, (c) => { c.clearRect(0, 0, 8, 8); c.fillStyle = "rgba(210,214,210,0.55)"; c.fillRect(0, 0, 8, 1); c.fillRect(0, 0, 1, 8); }, [12, 8]), transparent: true, depthWrite: false, side: THREE.DoubleSide });
  const ripa = mat(null, 0x8a6a4a);
  for (const [x, z] of [[-0.8, -0.5], [0.8, -0.5], [-0.8, 0.5], [0.8, 0.5]]) box(0.06, 1.2, 0.06, ripa, x, 0.6, z, galinheiro);
  const tF = new THREE.Mesh(new THREE.PlaneGeometry(1.6, 1.1), tela); tF.position.set(0, 0.55, 0.5); galinheiro.add(tF); const tL = new THREE.Mesh(new THREE.PlaneGeometry(1.0, 1.1), tela); tL.rotation.y = Math.PI / 2; tL.position.set(-0.8, 0.55, 0); galinheiro.add(tL);
  const telhado = box(1.9, 0.04, 1.3, mat(T(16, 8, (c) => { c.fillStyle = "#a8aca8"; c.fillRect(0, 0, 16, 8); c.fillStyle = "#808480"; for (let x = 0; x < 16; x += 3) c.fillRect(x, 0, 1, 8); c.fillStyle = "rgba(140,70,30,0.5)"; c.fillRect(3, 2, 4, 3); }), 0xffffff), 0, 1.25, 0, galinheiro); telhado.rotation.x = 0.12;
  box(1.5, 0.12, 0.9, mat(null, 0xd8c070), 0, 0.06, 0, galinheiro);    // palha
  // ---- bichos
  const galinha = criaGalinha(); cena.add(galinha);
  const cachorro = criaCachorro(); cachorro.position.set(2.9, 0, 1.0); cachorro.rotation.y = 0.4; cena.add(cachorro);
  cyl(0.12, 0.09, 0.07, 10, mat(null, 0x8a8a90), 3.3, 0.035, 1.6, cena);
  // ---- poste com fios, pipa enroscada, tênis pendurado
  const poste = new THREE.Group(); poste.position.set(7.6, 0, 4.5); cena.add(poste); const conc2 = mat(chapisco([150, 150, 146], 6302));
  cyl(0.12, 0.17, 8, 6, conc2, 0, 4, 0, poste); box(1.6, 0.1, 0.1, conc2, 0, 7.4, 0, poste);
  const FIOS = [];
  for (const [a, b, sag] of [[V3(6.9, 7.45, 4.5), V3(-9, 6.6, -12), 1.4], [V3(8.3, 7.45, 4.5), V3(-4, 7.0, -16), 1.1], [V3(7.6, 6.9, 4.5), V3(-12, 5.8, -4), 1.6]]) {
    const mid = a.clone().add(b).multiplyScalar(0.5); mid.y -= sag; const c = new THREE.QuadraticBezierCurve3(a, mid, b); FIOS.push(c);
    cena.add(new THREE.Mesh(new THREE.TubeGeometry(c, 24, 0.012, 3), mat(null, 0x1a1a1a)));
  }
  const tenis = new THREE.Group(); tenis.position.copy(FIOS[0].getPoint(0.36)); cena.add(tenis);
  for (const s of [-1, 1]) { const tt = new THREE.Group(); tt.position.set(s * 0.12, -0.35, 0); tenis.add(tt); box(0.11, 0.1, 0.28, mat(null, 0xf0f0f0), 0, 0, 0, tt); box(0.115, 0.03, 0.29, mat(null, 0xd82a2a), 0, -0.05, 0, tt); cyl(0.003, 0.003, 0.35, 3, mat(null, 0xf0f0f0), -s * 0.06, 0.17, 0, tenis).rotation.z = s * 0.35; }
  const pipa = new THREE.Group(); pipa.position.copy(FIOS[1].getPoint(0.55)); cena.add(pipa);
  const pg = new THREE.BufferGeometry(); pg.setAttribute("position", new THREE.Float32BufferAttribute([0, 0.4, 0, -0.3, 0, 0, 0, -0.45, 0, 0, 0.4, 0, 0, -0.45, 0, 0.3, 0, 0], 3)); pg.computeVertexNormals();
  pipa.add(new THREE.Mesh(pg, new THREE.MeshLambertMaterial({ color: 0xffc838, side: THREE.DoubleSide, emissive: 0x302000 })));
  const pg2 = pg.clone(); pg2.scale(0.5, 0.5, 1); const pm2 = new THREE.Mesh(pg2, new THREE.MeshLambertMaterial({ color: 0x2f9a2a, side: THREE.DoubleSide })); pm2.position.z = 0.01; pipa.add(pm2);
  const rabiola = []; for (let i = 0; i < 8; i++) { const q = new THREE.Mesh(new THREE.PlaneGeometry(0.08, 0.05), new THREE.MeshLambertMaterial({ color: i % 2 ? 0xff7a1a : 0xf6f1e2, side: THREE.DoubleSide })); pipa.add(q); rabiola.push(q); }
  // ---- vizinhança: casas com laje, morros e coqueiros
  for (const [x, z, w, h, cor] of [[-10, -9, 6, 3.6, 0xe89a7a], [-1, -12, 7, 4.2, 0xa8c8a0], [9, -10, 6, 3.2, 0xf0d8a0], [11, 2, 4, 3.0, 0xe8b0b8], [-12, 6, 4, 3.4, 0xc8d0e8], [10, 12, 6, 3.0, 0xd8c8a8]]) {
    boxM(w, h, 4, mat(chapisco([((cor >> 16) & 255) * 0.85 | 0, ((cor >> 8) & 255) * 0.85 | 0, (cor & 255) * 0.85 | 0], 6400 + (x | 0) * 7)), x, h / 2, z, cena, 1); box(w + 0.2, 0.2, 4.2, mat(null, 0xb8b4a8), x, h + 0.1, z, cena); }
  for (let i = 0; i < 9; i++) { const m = new THREE.Mesh(new THREE.ConeGeometry(14 + R() * 10, 6 + R() * 6, 6), mat(null, 0x7a8a6a, { flat: true })); m.position.set(-80 + i * 20 + R() * 8, 2, -70 - R() * 15); cena.add(m); }
  for (let i = 0; i < 4; i++) { const cq = new THREE.Group(); cq.position.set(-18 + i * 11 + R() * 3, 0, -20 - R() * 6); cena.add(cq); cyl(0.15, 0.22, 7, 5, mat(null, 0x7a6a50), 0, 3.5, 0, cq).rotation.z = (R() - 0.5) * 0.25;
    for (let k = 0; k < 6; k++) { const fl = new THREE.Mesh(new THREE.ConeGeometry(0.4, 3, 3), mat(null, 0x3a7a2a, { flat: true })); fl.position.set(0, 7, 0); fl.rotation.set(1.2, k / 6 * Math.PI * 2, 0); fl.translateY(1.3); cq.add(fl); } }
  // ---- TOQUE DREAMCORE: manga gigante dormindo no céu como lua + 2ª lua de LEITE pingando PRA CIMA + leite subindo da garrafa
  const ceuEstranho = new THREE.Group(); ceuEstranho.visible = estranho > 0; cena.add(ceuEstranho);
  const mangaLua = new THREE.Group(); mangaLua.position.set(30, 60, -150); ceuEstranho.add(mangaLua);
  { const t = tex(32, 32, (c) => { const gr = c.createLinearGradient(0, 0, 0, 32); gr.addColorStop(0, "#7ac040"); gr.addColorStop(0.3, "#ffc838"); gr.addColorStop(1, "#ff7a1a"); c.fillStyle = gr; c.fillRect(0, 0, 32, 32); c.fillStyle = "rgba(255,60,80,0.35)"; c.fillRect(4, 14, 10, 10); });
    const f = esfera(12, 20, 14, new THREE.MeshBasicMaterial({ map: t, fog: false }), 0, 0, 0, mangaLua, [0.85, 1.25, 0.75]); f.rotation.z = 0.3; f.castShadow = false;
    const folhaL = new THREE.Mesh(new THREE.SphereGeometry(5, 8, 4), brilho(0x3a8a2a)); folhaL.scale.set(1.6, 0.25, 0.7); folhaL.position.set(4, 15, 0); folhaL.rotation.z = 0.5; mangaLua.add(folhaL);
    for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.TorusGeometry(1.4, 0.35, 4, 8, Math.PI), brilho(0x5a2a10)); o.position.set(s * 3.2 - 0.6, 1.5, 9.5); o.rotation.z = Math.PI; mangaLua.add(o); }
    const bc = new THREE.Mesh(new THREE.TorusGeometry(1.6, 0.35, 4, 8, Math.PI), brilho(0x5a2a10)); bc.position.set(-0.6, -2.5, 9.5); mangaLua.add(bc); }
  const halo2 = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloTex, color: 0xffd090, fog: false, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); halo2.position.copy(mangaLua.position); halo2.scale.setScalar(70); ceuEstranho.add(halo2);
  const luaLeite = new THREE.Group(); luaLeite.position.set(-35, 80, -165); ceuEstranho.add(luaLeite);
  esfera(7, 18, 12, brilho(0xfffaf0), 0, 0, 0, luaLeite).castShadow = false;
  const pingos = []; for (let i = 0; i < 5; i++) { const p = new THREE.Mesh(new THREE.SphereGeometry(1, 8, 6), brilho(0xfffaf0)); luaLeite.add(p); pingos.push(p); }
  const LEITE = []; const gotaM = mat(null, PALETA.leite, { emissive: 0x6a665c });
  for (let i = 0; i < 26; i++) { const g = esfera(0.016 + (i % 3) * 0.006, 6, 4, gotaM, 0, -10, 0, cena, [1, 1.6, 1]); g.castShadow = false; LEITE.push(g); }
  cena.updateMatrixWorld(true); const leiteOrigem = garrafa.localToWorld(V3(0, 0.27, 0));
  // ---- poeirinha dourada
  const NP = 260; const pg3 = new THREE.BufferGeometry(); const pp = new Float32Array(NP * 3); for (let i = 0; i < NP; i++) { pp[i * 3] = (R() - 0.5) * 11; pp[i * 3 + 1] = R() * 3.5; pp[i * 3 + 2] = -4 + R() * 7; }
  pg3.setAttribute("position", new THREE.BufferAttribute(pp, 3)); const poeiraBase = pp.slice();
  const poeira = new THREE.Points(pg3, new THREE.PointsMaterial({ color: 0xffe0a0, size: 0.035, transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false })); cena.add(poeira);
  // ---- LUZ
  cena.add(new THREE.HemisphereLight(0xffd0d8, 0x806050, 1.25));
  const solL = new THREE.DirectionalLight(0xffd0a0, 2.8); solL.position.copy(SOLDIR.clone().multiplyScalar(18)); solL.target.position.set(0, 0, -1); cena.add(solL); cena.add(solL.target);
  solL.castShadow = true; solL.shadow.mapSize.set(2048, 2048); Object.assign(solL.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 50 }); solL.shadow.bias = -0.0006; solL.shadow.normalBias = 0.02;
  const rostoL = new THREE.PointLight(0xfff0e0, 0.9, 5, 1.5); cena.add(rostoL);
  // ---- posições úteis (mundo)
  cena.updateMatrixWorld(true);
  const P = {
    assento: cadeira.localToWorld(V3(0, 0.44, 0.02)), assentoRot: 0.35,           // Jurandir sentado na cadeira de fio (rotation.y = assentoRot)
    emPeNaCadeira: cadeira.localToWorld(V3(0, 0.42, 0.0)),                          // "sobe na cadeira de fio" (pés aqui)
    mesa: mesa.localToWorld(V3(0, 0.76, 0)), copo: copo.getWorldPosition(V3()), garrafa: garrafa.getWorldPosition(V3()), prato: mesa.localToWorld(V3(-0.08, 0.8, 0.14)),
    naMesa: V3(-1.05, 0, 0.55), naMesaRot: Math.PI,                                  // em pé do lado da mesa, de costas pra ela? use naMesaRot=0 pra ficar de frente pra câmera
    emPe: V3(-0.4, 0, 0.9), emPeRot: -0.2, debaixoManga: V3(-3.0, 0, -1.0),
    porta: V3(1.4, 0, -4.7), portaRot: 0, megafone: megafone.getWorldPosition(V3()), portao: V3(5.6, 0, 0.6),
    cachorro: cachorro.position.clone(), galinheiro: V3(4.6, 0, 3.6), galinha67: V3(0.6, 0, 1.8),       // galinha parada fazendo o 67 (rotation.y 0 = de frente pra câmera +z)
    filtro: V3(0.35, 0.9, -4.75), radio: radio.getWorldPosition(V3()), corneta: cornetaAlto.getWorldPosition(V3()),
  };
  const CAMS = {
    geral: [V3(4.2, 2.3, 6.8), V3(-1.2, 1.4, -2.2), 50],
    cadeira: [V3(-1.3, 1.25, 1.6), V3(-2.2, 0.95, -0.6), 42],
    mesa: [V3(-0.55, 1.05, 0.45), V3(-1.05, 0.8, -0.1), 40],
    copo: [V3(-0.75, 0.88, 0.35), V3(-0.91, 0.82, 0.06), 34],
    arvore: [V3(-2.2, 0.6, 1.4), V3(-3.6, 3.7, -2.6), 62],
    ceu: [V3(-1.0, 1.4, 3.0), V3(8, 25, -40), 55],
    varal: [V3(2.6, 1.5, 0.2), V3(3.0, 1.4, -3.2), 48],
    cachorro: [V3(3.35, 0.55, 2.45), V3(3.0, 0.25, 1.25), 44],
    galinha: [V3(0.6, 0.35, 3.0), V3(0.6, 0.3, 1.8), 44],
    casa: [V3(0.6, 1.6, 2.0), V3(0.0, 1.6, -5), 50],
    porta: [V3(0.6, 0.25, -2.5), V3(1.4, 1.3, -4.95), 58],               // contra-plongée da vó surgindo na porta
    laje: [V3(1.5, 1.3, 1.5), V3(2.6, 3.9, -6.6), 55],
    portao: [V3(2.2, 1.4, 2.6), V3(6.0, 1.1, 0.6), 46],
    galinheiro: [V3(2.8, 1.2, 2.2), V3(5.0, 0.6, 4.0), 46],
    drone: [V3(-1.2, 9.0, 5.0), V3(-2.0, 0.5, -1.0), 55],
  };
  return { cena, ceu, sol, halo, solL, rostoL, arvore: M1.arvore, copa: M1.copa, COPAS: M1.COPAS, copa2: M2.copa, MANGAS, MANGAS2: M2.MANGAS, FOLHAS, ROUPAS, cortina, cortinaBase,
    galinha, cachorro, radio, copo, garrafa, caixaL, mesa, cadeira, bici, pipa, rabiola, tenis, megafone, corneta: cornetaAlto, galinheiro,
    ceuEstranho, mangaLua, luaLeite, pingos, LEITE, leiteOrigem, poeira, poeiraBase, P, CAMS, estranho };
}

// op: { quedas: [[indiceManga, t0], ...], leite: 0..1 (leite subindo da garrafa), vento: 1 (3 = ventania do grito),
//       galinha: true (anda ciscando) | false (o filme posiciona), g67: 0..1 (gesto 67), corneta: 0..1 (tremendo) }
export function quadroQuintal(Q, t, op = {}) {
  const vento = op.vento ?? 1;
  for (const [copa, COP] of [[Q.copa, Q.COPAS], [Q.copa2, null]]) { copa.rotation.z = Math.sin(t * 0.7) * 0.012 * vento; copa.rotation.x = Math.sin(t * 0.53 + 1) * 0.01 * vento; }
  Q.COPAS.forEach((c, i) => { c.rotation.y = Math.sin(t * 0.4 + i) * 0.03 * vento; });
  const quedas = new Map((op.quedas || []).map(([i, t0]) => [i, t0]));
  Q.MANGAS.forEach((M, i) => {
    const t0 = quedas.get(i);
    if (t0 === undefined || t < t0) { M.m.visible = true; M.piv.rotation.set(Math.sin(t * 1.3 + M.f) * 0.12 * vento, 0, Math.sin(t * 1.1 + M.f * 1.7) * 0.16 * vento); if (M.solta) M.solta.visible = false; return; }
    if (!M.solta) { M.solta = M.m.clone(); Q.cena.add(M.solta); }
    M.m.visible = false; M.solta.visible = true;
    const u = t - t0, y0 = M.base.y, chao = 0.07, tg = Math.sqrt(2 * (y0 - chao) / 9.8);
    let y, x = M.base.x, z = M.base.z;
    if (u < tg) y = y0 - 4.9 * u * u;
    else { let v = 9.8 * tg * 0.32, s = u - tg; y = chao; for (let k = 0; k < 3 && s > 0; k++) { const d = 2 * v / 9.8; if (s < d) { y = chao + v * s - 4.9 * s * s; s = -1; } else { s -= d; v *= 0.35; } } x += Math.min(u - tg, 1.2) * 0.35; z += Math.min(u - tg, 1.2) * 0.25; }
    M.solta.position.set(x, y, z); M.solta.rotation.set(u * 5, u * 2, u > tg ? Math.PI / 2 : u * 3);
  });
  Q.MANGAS2.forEach((M) => (M.piv.rotation.z = Math.sin(t * 1.1 + M.f) * 0.14 * vento));
  Q.FOLHAS.forEach((F) => { const k = ((t * 0.18 * Math.max(1, vento * 0.8) + F.f0 * 0.1) % 1); F.f.position.set(F.x + Math.sin(t * 1.4 + F.f0) * 0.5 + (vento - 1) * k * 3 * F.vx, 4.0 - k * 4.0, F.z + Math.cos(t * 1.1 + F.f0) * 0.4 + (vento - 1) * k * 2 * F.vz); F.f.rotation.set(t * 2 + F.f0, t * 1.3, Math.sin(t * 3 + F.f0)); });
  Q.ROUPAS.forEach((m) => { const p = m.geometry.attributes.position.array, b = m.userData.base, h = m.userData.h;
    for (let i = 0; i < p.length; i += 3) { const k = -b[i + 1] / h; p[i + 2] = b[i + 2] + (Math.sin(t * 2.2 + m.userData.f + b[i] * 3) * 0.12 + Math.sin(t * 3.7 + b[i + 1] * 4) * 0.03) * k * vento; p[i] = b[i] + Math.sin(t * 1.7 + m.userData.f) * 0.03 * k * vento; }
    m.geometry.attributes.position.needsUpdate = true; m.geometry.computeVertexNormals(); });
  { const p = Q.cortina.geometry.attributes.position.array, b = Q.cortinaBase; for (let i = 0; i < p.length; i += 3) { const k = (1 - b[i + 1]) / 2; p[i + 2] = b[i + 2] + Math.sin(t * 1.6 + b[i] * 5) * 0.05 * k * vento; } Q.cortina.geometry.attributes.position.needsUpdate = true; }
  // galinha
  const G = Q.galinha, gu = G.userData;
  if (op.galinha !== false) {
    const u = t * 0.22, x = 0.9 + Math.sin(u) * 1.1, z = 1.7 + Math.sin(u * 2) * 0.5; const dx = Math.cos(u) * 1.1, dz = Math.cos(u * 2) * 1.0;
    G.position.set(x, 0, z); G.rotation.y = Math.atan2(dx, dz);
    const bica = Math.max(0, Math.sin(t * 5.5)) ** 4 * (1 - (op.g67 ?? 0)); gu.cab.rotation.x = bica * 1.2; gu.corpo.rotation.x = bica * 0.35; gu.cab.position.y = 0.13 - bica * 0.04;
    gu.pernas.forEach((p, i) => (p.rotation.x = Math.sin(t * 9 + i * Math.PI) * 0.4)); gu.cab.rotation.y = Math.sin(t * 2.3) * 0.4 * (1 - bica);
  }
  else { gu.cab.rotation.set(0, Math.sin(t * 2.3) * 0.3, 0); gu.corpo.rotation.x = 0; gu.cab.position.y = 0.13; gu.pernas.forEach((p) => (p.rotation.x = 0)); }
  gu.asas67(t, op.g67 ?? 0); if (op.g67) { gu.corpo.position.y = 0.22 + Math.abs(Math.sin(t * 11)) * 0.02 * op.g67; }
  // cachorro (o filme pode chamar acorda/fala/olhos depois)
  { const C = Q.cachorro.userData; const r = Math.sin(t * 2.2); C.corpo.scale.set(0.95 + r * 0.03, 0.72 + r * 0.04, 1.75); C.rabo.rotation.y = Math.sin(t * 14) * 0.5 * (Math.sin(t * 0.7) > 0.6 ? 1 : 0.1); C.acorda(0); C.fala(0); C.olhos("fechado"); }
  Q.radio.userData.luz.material.color.setHex(Math.sin(t * 6) > 0 ? 0xff3020 : 0x401008);
  const cn = op.corneta ?? 0; Q.corneta.position.x = Math.sin(t * 60) * 0.01 * cn; Q.corneta.scale.setScalar(1 + Math.abs(Math.sin(t * 30)) * 0.06 * cn);
  Q.pipa.rotation.z = Math.sin(t * 1.2) * 0.12; Q.pipa.rotation.y = Math.sin(t * 0.8) * 0.3; Q.rabiola.forEach((q, i) => { q.position.set(Math.sin(t * 3 + i * 0.7) * 0.05 * i, -0.5 - i * 0.12, Math.cos(t * 2 + i) * 0.03 * i); q.rotation.z = Math.sin(t * 4 + i) * 0.6; });
  Q.tenis.rotation.z = Math.sin(t * 0.9) * 0.15; Q.tenis.rotation.y = Math.sin(t * 0.6) * 0.4;
  Q.mangaLua.rotation.z = Math.sin(t * 0.3) * 0.06; Q.mangaLua.position.y = 60 + Math.sin(t * 0.5) * 1.2;
  Q.pingos.forEach((p, i) => { const k = (t * 0.25 + i / Q.pingos.length) % 1; p.position.set((i - 2) * 2.2, 6 + k * 14, 0); p.scale.set(0.9 * (1 - k * 0.6), 1.5 * (1 - k * 0.5), 0.9); });
  const leite = (op.leite ?? 1) * Q.estranho;
  Q.LEITE.forEach((g, i) => { if (leite <= 0) { g.position.y = -10; return; } const k = (t * 0.35 + i / Q.LEITE.length) % 1; const o = Q.leiteOrigem;
    g.position.set(o.x + Math.sin(k * 9 + i) * 0.05 * k + Math.sin(t + k * 4) * 0.12 * k, o.y + k * 3.2 * leite, o.z + Math.cos(k * 7 + i) * 0.05 * k); g.scale.setScalar(1 - k * 0.6); });
  { const p = Q.poeira.geometry.attributes.position.array, b = Q.poeiraBase; for (let i = 0; i < p.length; i += 3) { p[i] = b[i] + Math.sin(t * 0.3 + i) * 0.25; p[i + 1] = ((b[i + 1] + t * 0.06 + Math.sin(t * 0.5 + i * 0.3) * 0.1) % 3.5 + 3.5) % 3.5; p[i + 2] = b[i + 2] + Math.cos(t * 0.25 + i) * 0.2; } Q.poeira.geometry.attributes.position.needsUpdate = true; }
}

// ================= COZINHA DA VÓ =================
export function criaCozinhaVo(op = {}) {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x3a2418); cena.fog = new THREE.Fog(0x4a3020, 7, 16);
  const R = rng(7000);
  const LX = 2.6, LZ = 2.2, A = 2.7;
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(LX * 2, LZ * 2 + 3), mat(caquinho())); chao.rotation.x = -Math.PI / 2; chao.position.z = 1.5; chao.receiveShadow = true; cena.add(chao);
  const azT = azulejoFlor(); const pintura = mat(T(16, 16, (c) => noise(c, 16, 16, [236, 220, 170], 8, 7001, 2)));
  const azRep = (w) => { const t = azT.clone(); t.needsUpdate = true; t.repeat.set(w / 0.2, 1.6 / 0.2); return mat(t); };
  box(LX * 2, 1.6, 0.1, azRep(LX * 2), 0, 0.8, -LZ - 0.05, cena); box(LX * 2, A - 1.6, 0.1, pintura, 0, 1.6 + (A - 1.6) / 2, -LZ - 0.05, cena);
  box(LX * 2, 0.04, 0.03, mat(null, 0xe8601a), 0, 1.6, -LZ + 0.01, cena);
  box(0.1, 1.6, LZ * 2, azRep(LZ * 2), LX + 0.05, 0.8, 0, cena); box(0.1, A - 1.6, LZ * 2, pintura, LX + 0.05, 1.6 + (A - 1.6) / 2, 0, cena);
  box(0.03, 0.04, LZ * 2, mat(null, 0xe8601a), LX - 0.01, 1.6, 0, cena);
  const jz0 = -0.9, jz1 = 0.5, jy0 = 1.1, jy1 = 2.1;
  box(0.1, jy0, LZ * 2, azRep(LZ * 2), -LX - 0.05, jy0 / 2, 0, cena);
  box(0.1, A - jy1, LZ * 2, pintura, -LX - 0.05, jy1 + (A - jy1) / 2, 0, cena);
  box(0.1, jy1 - jy0, jz0 + LZ, pintura, -LX - 0.05, (jy0 + jy1) / 2, (-LZ + jz0) / 2, cena);
  box(0.1, jy1 - jy0, LZ - jz1, pintura, -LX - 0.05, (jy0 + jy1) / 2, (jz1 + LZ) / 2, cena);
  const gradeJ = recorte(T(16, 16, (c) => { c.clearRect(0, 0, 16, 16); c.fillStyle = "#2f6a2a"; c.fillRect(0, 0, 16, 1); c.fillRect(0, 0, 1, 16); c.fillRect(0, 7, 16, 1); c.fillRect(7, 0, 1, 16); }, [2, 2]));
  const vj = new THREE.Mesh(new THREE.PlaneGeometry(jz1 - jz0, jy1 - jy0), gradeJ); vj.rotation.y = Math.PI / 2; vj.position.set(-LX - 0.02, (jy0 + jy1) / 2, (jz0 + jz1) / 2); vj.castShadow = true; cena.add(vj);
  const lafora = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), new THREE.MeshBasicMaterial({ fog: false, map: T(64, 48, (c) => { const gr = c.createLinearGradient(0, 0, 0, 48); gr.addColorStop(0, "#8a78c8"); gr.addColorStop(0.45, "#ff9ab0"); gr.addColorStop(0.7, "#ffc890"); gr.addColorStop(0.72, "#3a6a2a"); gr.addColorStop(1, "#2a4a1a"); c.fillStyle = gr; c.fillRect(0, 0, 64, 48);
    c.fillStyle = "#ffb020"; c.beginPath(); c.ellipse(34, 14, 5, 7, 0.3, 0, 7); c.fill(); c.fillStyle = "#3a8a2a"; c.fillRect(35, 6, 4, 2); c.fillStyle = "#1e4a1c"; for (let i = 0; i < 6; i++) { c.beginPath(); c.arc(4 + i * 12, 34, 6, 0, 7); c.fill(); } }) }));
  lafora.rotation.y = Math.PI / 2; lafora.position.set(-LX - 2.5, 1.6, -0.2); cena.add(lafora);
  box(LX * 2 + 0.2, 0.1, LZ * 2 + 0.2, mat(null, 0xe8e0d0), 0, A + 0.05, 0, cena);
  cyl(0.004, 0.004, 0.5, 3, mat(null, 0x1a1a1a), 0.2, A - 0.25, 0.3, cena);
  const lamp = esfera(0.045, 8, 6, new THREE.MeshBasicMaterial({ color: 0xfff0b0 }), 0.2, A - 0.53, 0.3, cena); lamp.castShadow = false;
  // ---- fogão + panela de pressão
  const fogao = new THREE.Group(); fogao.position.set(-0.6, 0, -LZ + 0.35); cena.add(fogao);
  box(0.75, 0.85, 0.62, mat(null, 0xf4f0e6, { emissive: 0x141210 }), 0, 0.425, 0, fogao); box(0.77, 0.02, 0.64, mat(null, 0x1a1a1a), 0, 0.86, 0, fogao);
  box(0.6, 0.35, 0.01, mat(T(16, 8, (c) => { c.fillStyle = "#1a1a1a"; c.fillRect(0, 0, 16, 8); c.fillStyle = "#5a5a5a"; c.fillRect(1, 1, 14, 6); c.fillStyle = "#e8601a"; c.fillRect(6, 5, 4, 1); })), 0, 0.42, 0.315, fogao);
  for (let i = 0; i < 4; i++) cyl(0.02, 0.02, 0.03, 8, mat(null, 0x1a1a1a), -0.25 + i * 0.165, 0.76, 0.32, fogao).rotation.x = Math.PI / 2;
  for (const [x, z] of [[-0.18, -0.14], [0.18, -0.14], [-0.18, 0.14], [0.18, 0.14]]) { const q = new THREE.Mesh(new THREE.TorusGeometry(0.07, 0.012, 4, 8), mat(null, 0x2a2a2a)); q.rotation.x = Math.PI / 2; q.position.set(x, 0.875, z); fogao.add(q); }
  const chama = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.05, 8, 1, true), new THREE.MeshBasicMaterial({ color: 0x4a8aff, transparent: true, opacity: 0.8 })); chama.position.set(-0.18, 0.89, 0.14); chama.rotation.x = Math.PI; fogao.add(chama);
  box(0.7, 0.02, 0.02, mat(null, 0xc8ccd0), 0, 0.68, 0.34, fogao);
  const pano = new THREE.Mesh(new THREE.PlaneGeometry(0.26, 0.4, 3, 4), mat(T(16, 24, (c) => { c.fillStyle = "#f6f1e2"; c.fillRect(0, 0, 16, 24); c.fillStyle = "#e8601a"; c.fillRect(0, 2, 16, 1); c.fillRect(0, 21, 16, 1); c.fillStyle = "#c81e1e"; c.fillRect(5, 10, 6, 5); c.fillStyle = "#4f8f3a"; c.fillRect(7, 9, 2, 2); c.fillStyle = "#3a6ad0"; c.font = "6px monospace"; c.fillText("SEG", 3, 19); }), 0xffffff, { double: true }));
  pano.position.set(0.12, 0.5, 0.36); fogao.add(pano);
  const panela = new THREE.Group(); panela.position.set(-0.18, 0.88, 0.14); fogao.add(panela); const alu = mat(null, 0xc8ccd0, { emissive: 0x1a1a1a });
  cyl(0.13, 0.12, 0.2, 14, alu, 0, 0.1, 0, panela); const tampa = cyl(0.12, 0.13, 0.04, 14, alu, 0, 0.22, 0, panela); box(0.36, 0.03, 0.05, mat(null, 0x1a1a1a), 0, 0.25, 0, panela);
  const valvula = new THREE.Group(); valvula.position.set(0, 0.25, 0); panela.add(valvula); cyl(0.02, 0.025, 0.05, 6, mat(null, 0x1a1a1a), 0, 0.03, 0, valvula); box(0.03, 0.02, 0.006, mat(null, 0xc8ccd0), 0.02, 0.06, 0, valvula);
  const vapM = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 0.4, emissive: 0x606060, depthWrite: false });
  const VAPOR = Array.from({ length: 16 }, () => { const v = esfera(0.05, 6, 4, vapM.clone(), 0, -10, 0, cena); v.castShadow = false; return v; });
  const chaleira = new THREE.Group(); chaleira.position.set(0.18, 0.88, -0.14); fogao.add(chaleira); esfera(0.1, 10, 6, mat(null, 0xe8601a), 0, 0.08, 0, chaleira, [1, 0.8, 1]); cyl(0.012, 0.02, 0.12, 5, mat(null, 0xe8601a), 0.1, 0.1, 0, chaleira).rotation.z = -0.9;
  // ---- pia com cortininha + escorredor
  const pia = new THREE.Group(); pia.position.set(-LX + 0.33, 0, -0.2); cena.add(pia);
  box(0.6, 0.06, 1.5, mat(chapisco([210, 206, 196], 7002)), 0, 0.88, 0, pia);
  box(0.4, 0.02, 0.45, mat(null, 0xc8ccd0, { emissive: 0x1a1a1a }), 0, 0.915, -0.1, pia);
  const cort = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.85, 8, 2), mat(T(32, 16, (c) => { c.fillStyle = "#ffc838"; c.fillRect(0, 0, 32, 16); for (let x = 0; x < 32; x += 4) { c.fillStyle = "rgba(160,100,0,0.35)"; c.fillRect(x, 0, 1, 16); } c.fillStyle = "#e8601a"; for (let y = 3; y < 16; y += 6) for (let x = 2; x < 32; x += 6) c.fillRect(x, y, 2, 2); c.fillStyle = "#c81e1e"; c.fillRect(0, 0, 32, 2); }), 0xffffff, { double: true }));
  cort.rotation.y = Math.PI / 2; cort.position.set(0.3, 0.43, 0); pia.add(cort); { const p = cort.geometry.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 14) * 0.03); cort.geometry.computeVertexNormals(); }
  cyl(0.015, 0.015, 0.25, 5, mat(null, 0xc8ccd0), -0.22, 1.05, -0.1, pia);
  const escorredor = new THREE.Group(); escorredor.position.set(0.02, 0.92, 0.45); pia.add(escorredor); box(0.3, 0.12, 0.35, recorte(T(8, 8, (c) => { c.clearRect(0, 0, 8, 8); c.fillStyle = "#e8e8e8"; for (let x = 0; x < 8; x += 2) c.fillRect(x, 0, 1, 8); c.fillRect(0, 7, 8, 1); })), 0, 0.06, 0, escorredor);
  for (let i = 0; i < 3; i++) cyl(0.11, 0.11, 0.015, 12, mat(null, [0xf6f1e2, 0xc8761a, 0xf6f1e2][i]), 0, 0.14, -0.1 + i * 0.08, escorredor).rotation.x = Math.PI / 2;
  // ---- bancada de fórmica (filtro de barro + LIQUIDIFICADOR) e armário aéreo
  const formica = mat(T(16, 16, (c) => { noise(c, 16, 16, [226, 178, 60], 10, 7003, 1); }), 0xffffff);
  box(1.0, 0.9, 0.55, formica, 0.95, 0.45, -LZ + 0.3, cena); box(1.02, 0.04, 0.57, mat(null, 0xc8ccd0), 0.95, 0.92, -LZ + 0.3, cena);
  for (const x of [0.7, 1.2]) box(0.4, 0.75, 0.01, mat(null, 0xeec060), x, 0.45, -LZ + 0.58, cena);
  const filtro = criaFiltroBarro(); filtro.position.set(1.22, 0.94, -LZ + 0.28); cena.add(filtro);
  const liquidificador = criaLiquidificador(); liquidificador.position.set(0.68, 0.94, -LZ + 0.32); cena.add(liquidificador);
  box(1.6, 0.6, 0.35, formica, 0.4, 2.15, -LZ + 0.18, cena); for (const x of [0.0, 0.8]) box(0.75, 0.55, 0.01, mat(null, 0xeec060), x, 2.15, -LZ + 0.36, cena);
  // ---- geladeira antiga com ímãs
  const gel = new THREE.Group(); gel.position.set(LX - 0.4, 0, -1.2); gel.rotation.y = -Math.PI / 2; cena.add(gel);
  const gm = mat(null, 0xf2ead0, { emissive: 0x141208 });
  box(0.7, 1.55, 0.65, gm, 0, 0.8, 0, gel); const topo = cyl(0.33, 0.33, 0.7, 12, gm, 0, 1.55, 0, gel); topo.rotation.z = Math.PI / 2;
  box(0.66, 0.012, 0.01, mat(null, 0x9a9488), 0, 1.15, 0.33, gel); box(0.05, 0.35, 0.05, mat(null, 0xc8ccd0, { emissive: 0x202020 }), -0.27, 1.3, 0.36, gel);
  [[0xff9a1a, 0.1, 1.4], [0xd82a2a, -0.05, 1.32], [0xffc838, 0.18, 1.25], [0x4f8f3a, 0.0, 0.9], [0x8a4ac8, 0.2, 0.75], [0xd82a2a, -0.1, 0.6]].forEach(([c, x, y], i) => { esfera(0.035, 6, 4, mat(null, c, { emissive: 0x1a0a00 }), x, y, 0.34, gel, [1, 1, 0.5]); if (i % 2 === 0) cyl(0.004, 0.004, 0.03, 3, mat(null, 0x3a8a2a), x, y + 0.04, 0.34, gel); });
  const bilhete = new THREE.Mesh(new THREE.PlaneGeometry(0.16, 0.2), mat(T(16, 20, (c) => { c.fillStyle = "#fff8d0"; c.fillRect(0, 0, 16, 20); c.fillStyle = "#3a3ad0"; for (let y = 3; y < 20; y += 3) c.fillRect(2, y, 8 + (y * 7) % 5, 1); }))); bilhete.position.set(0.05, 0.75, 0.33); bilhete.rotation.z = 0.08; gel.add(bilhete);
  box(0.5, 0.02, 0.2, mat(null, 0xe8e0d0), 0, 1.89, 0.05, gel);
  // ---- relógio de parede e calendário
  const rel = new THREE.Group(); rel.position.set(LX - 0.02, 2.05, 0.6); rel.rotation.y = -Math.PI / 2; cena.add(rel);
  const face = cyl(0.17, 0.17, 0.04, 16, mat(T(32, 32, (c) => { c.fillStyle = "#f6f1e2"; c.fillRect(0, 0, 32, 32); c.fillStyle = "#1a1a1a"; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; c.fillRect(16 + Math.cos(a) * 13 - 1 | 0, 16 + Math.sin(a) * 13 - 1 | 0, 2, 2); } })), 0, 0, 0, rel);
  face.rotation.x = Math.PI / 2; rel.add(new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.02, 4, 16), mat(null, 0xe8601a)));
  const pH = new THREE.Group(); pH.position.z = 0.025; rel.add(pH); box(0.012, 0.09, 0.005, mat(null, 0x1a1a1a), 0, 0.045, 0, pH);
  const pM = new THREE.Group(); pM.position.z = 0.03; rel.add(pM); box(0.008, 0.13, 0.005, mat(null, 0x1a1a1a), 0, 0.065, 0, pM);
  const cal = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.42), mat(T(16, 24, (c) => { c.fillStyle = "#f6f1e2"; c.fillRect(0, 0, 16, 24); c.fillStyle = "#ff9a1a"; c.fillRect(1, 1, 14, 9); c.fillStyle = "#3a8a2a"; c.fillRect(5, 3, 6, 5); c.fillStyle = "#c81e1e"; c.fillRect(0, 11, 16, 2); c.fillStyle = "#1a1a1a"; for (let y = 14; y < 24; y += 2) for (let x = 1; x < 16; x += 2) c.fillRect(x, y, 1, 1); })));
  cal.position.set(-1.6, 1.95, -LZ + 0.01); cena.add(cal);
  // ---- cantinho do TELEFONE DE DISCO (mesinha com paninho de crochê, entre a geladeira e a frente)
  const mesaTel = new THREE.Group(); mesaTel.position.set(LX - 0.3, 0, 0.1); cena.add(mesaTel);
  box(0.42, 0.04, 0.42, mat(null, 0x6a4a2a), 0, 0.72, 0, mesaTel); for (const [x, z] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) box(0.03, 0.72, 0.03, mat(null, 0x5a3a20), x, 0.36, z, mesaTel);
  const croche = new THREE.Mesh(new THREE.CircleGeometry(0.19, 12), recorte(T(16, 16, (c) => { c.clearRect(0, 0, 16, 16); c.fillStyle = "#f6f1e2"; c.beginPath(); c.arc(8, 8, 8, 0, 7); c.fill(); c.globalCompositeOperation = "destination-out"; for (let i = 0; i < 8; i++) { const a = i / 8 * Math.PI * 2; c.fillRect(8 + Math.cos(a) * 5 | 0, 8 + Math.sin(a) * 5 | 0, 1, 1); c.fillRect(8 + Math.cos(a) * 7 | 0, 8 + Math.sin(a) * 7 | 0, 1, 1); } })));
  croche.rotation.x = -Math.PI / 2; croche.position.y = 0.745; mesaTel.add(croche);
  const telefone = criaTelefoneDisco(); telefone.position.set(0, 0.745, 0); telefone.rotation.y = -Math.PI / 2 + 0.3; mesaTel.add(telefone); cena.updateMatrixWorld(true); telefone.userData.atualizaFio();
  // ---- mesa com toalha xadrez VERDE, fruteira de mangas, leite, bule e galo de cerâmica
  const mesa = new THREE.Group(); mesa.position.set(0.3, 0, 0.75); cena.add(mesa);
  boxM(1.3, 0.12, 0.85, mat(xadrez("#2f7a2a", "#8ac070")), 0, 0.73, 0, mesa, 0.2);
  for (const [x, z] of [[-0.58, -0.36], [0.58, -0.36], [-0.58, 0.36], [0.58, 0.36]]) box(0.05, 0.68, 0.05, mat(null, 0x6a4a2a), x, 0.34, z, mesa);
  cyl(0.17, 0.1, 0.07, 10, mat(null, 0xc8761a, { transp: true, opacity: 0.85 }), -0.2, 0.825, -0.05, mesa);
  for (let i = 0; i < 5; i++) { const m = criaManga(1.3); m.position.set(-0.2 + Math.cos(i * 1.3) * 0.08, 0.89 + (i > 3) * 0.06, -0.05 + Math.sin(i * 1.3) * 0.08); m.rotation.set(1.4, i, 0.3); mesa.add(m); }
  const copo = criaCopoAmericano(0.85); copo.position.set(0.2, 0.79, 0.15); mesa.add(copo);
  const garrafa = criaGarrafaLeite(); garrafa.position.set(0.38, 0.79, -0.1); mesa.add(garrafa);
  const bule = new THREE.Group(); bule.position.set(0.05, 0.79, -0.22); mesa.add(bule); esfera(0.08, 10, 6, mat(null, 0xf6f1e2), 0, 0.07, 0, bule, [1, 0.9, 1]); cyl(0.04, 0.05, 0.02, 8, mat(null, 0xf6f1e2), 0, 0.15, 0, bule); cyl(0.01, 0.016, 0.08, 5, mat(null, 0xf6f1e2), 0.09, 0.09, 0, bule).rotation.z = -0.9; esfera(0.012, 5, 4, mat(null, 0xe8601a), 0, 0.17, 0, bule);
  const galo = new THREE.Group(); galo.position.set(-0.45, 0.79, 0.2); mesa.add(galo); esfera(0.06, 8, 6, mat(null, 0x1a1a1a), 0, 0.07, 0, galo, [0.8, 1, 1.2]); esfera(0.035, 6, 4, mat(null, 0x1a1a1a), 0, 0.15, 0.05, galo); box(0.008, 0.04, 0.05, mat(null, 0xd82a2a), 0, 0.19, 0.05, galo); const rg = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.1, 5), mat(null, 0x2a6ad8)); rg.position.set(0, 0.12, -0.08); rg.rotation.x = -0.8; galo.add(rg);
  for (const [x, z, r] of [[-0.1, 0.65, 0.1], [0.9, 0.5, -0.4]]) { const cad = new THREE.Group(); cad.position.set(0.3 + x, 0, 0.75 + z); cad.rotation.y = r; cena.add(cad); box(0.42, 0.04, 0.4, mat(null, 0x6a4a2a), 0, 0.45, 0, cad); for (const [a, b] of [[-0.18, -0.17], [0.18, -0.17], [-0.18, 0.17], [0.18, 0.17]]) box(0.035, 0.45, 0.035, mat(null, 0x5a3a20), a, 0.225, b, cad); box(0.42, 0.45, 0.035, mat(null, 0x6a4a2a), 0, 0.7, 0.19, cad); }
  // ---- sol pela janela + poeira + luzes
  const feixe = new THREE.Mesh(new THREE.BoxGeometry(2.6, 1.0, 1.4), new THREE.MeshBasicMaterial({ color: 0xffb070, transparent: true, opacity: 0.08, depthWrite: false, blending: THREE.AdditiveBlending }));
  feixe.position.set(-1.3, 1.1, -0.2); feixe.rotation.z = -0.42; cena.add(feixe);
  const NP = 120; const pg = new THREE.BufferGeometry(); const pp = new Float32Array(NP * 3); for (let i = 0; i < NP; i++) { pp[i * 3] = -LX + R() * 2.6; pp[i * 3 + 1] = 0.3 + R() * 1.9; pp[i * 3 + 2] = -0.9 + R() * 1.4; }
  pg.setAttribute("position", new THREE.BufferAttribute(pp, 3)); const poeiraBase = pp.slice();
  const poeira = new THREE.Points(pg, new THREE.PointsMaterial({ color: 0xffe0a0, size: 0.02, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false })); cena.add(poeira);
  cena.add(new THREE.HemisphereLight(0xffe0c0, 0x6a3020, 0.85));
  const solL = new THREE.DirectionalLight(0xffb070, 3.2); solL.position.set(-LX - 6, 4.4, 0.2); solL.target.position.set(0.2, 0, -0.3); cena.add(solL); cena.add(solL.target);
  solL.castShadow = true; solL.shadow.mapSize.set(1024, 1024); Object.assign(solL.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4, near: 1, far: 20 }); solL.shadow.bias = -0.0008; solL.shadow.normalBias = 0.02;
  const lampL = new THREE.PointLight(0xffd8a0, 2.2, 7, 1.3); lampL.position.set(0.2, A - 0.6, 0.3); lampL.castShadow = true; lampL.shadow.mapSize.set(512, 512); cena.add(lampL);
  const rostoL = new THREE.PointLight(0xfff0e0, 0.8, 5, 1.5); cena.add(rostoL);
  cena.updateMatrixWorld(true);
  // ---- LUGARES MARCADOS DA VÓ (o agente de personagem coloca a vó aqui)
  const P = {
    vo: { pos: V3(-0.45, 0, -LZ + 1.05), rot: -0.5, mao: panela.getWorldPosition(V3()).add(V3(0, 0.25, 0)) },      // no fogão, mexendo a panela
    voTelefone: { pos: V3(LX - 0.85, 0, 0.35), rot: 0.6, fone: telefone.userData.fone.getWorldPosition(V3()) },     // no telefone de disco
    mesa: mesa.localToWorld(V3(0, 0.79, 0)), cadeiraMesa: V3(0.2, 0, 1.4), copo: copo.getWorldPosition(V3()), geladeira: gel.position.clone(), janela: V3(-LX, 1.6, -0.2),
    panela: panela.getWorldPosition(V3()), liquidificador: liquidificador.getWorldPosition(V3()), telefone: telefone.getWorldPosition(V3()),
  };
  const CAMS = {
    geral: [V3(0.9, 1.6, 3.6), V3(-0.3, 1.1, -1.2), 50],
    vo: [V3(0.1, 1.55, 0.6), V3(-0.45, 1.45, -1.15), 44],
    panela: [V3(0.0, 1.35, -0.85), V3(-0.78, 1.0, -1.7), 42],
    mesa: [V3(1.2, 1.2, 1.9), V3(0.3, 0.85, 0.75), 42],
    janela: [V3(1.2, 1.3, 0.8), V3(-LX, 1.5, -0.3), 46],
    geladeira: [V3(0.6, 1.3, -0.6), V3(LX - 0.1, 1.2, -1.2), 46],
    relogio: [V3(1.4, 1.9, 0.2), V3(LX, 2.05, 0.6), 40],
    telefone: [V3(1.2, 1.35, 1.2), V3(LX - 0.4, 1.0, 0.15), 42],
    liquidificador: [V3(0.55, 1.35, -0.85), V3(0.68, 1.1, -1.9), 44],
  };
  return { cena, panela, valvula, tampa, VAPOR, chama, pH, pM, rel, poeira, poeiraBase, feixe, lamp, lampL, solL, rostoL, gel, mesa, copo, garrafa, pano, telefone, liquidificador, P, CAMS, estranho: op.estranho ?? 1 };
}

// op: { chiado: 0..1, relogioPraTras: bool, bate: 0..1 (liquidificador), tampa: 0..1 (tampa voando), disca: 0..1 (disco do telefone) }
export function quadroCozinhaVo(K, t, op = {}) {
  const ch = op.chiado ?? 1;
  K.valvula.rotation.y = t * 22 * ch; K.valvula.position.y = 0.25 + Math.abs(Math.sin(t * 40)) * 0.012 * ch;
  K.tampa.position.x = Math.sin(t * 50) * 0.002 * ch;
  const o = K.panela.getWorldPosition(V3());
  K.VAPOR.forEach((v, i) => { if (ch <= 0) { v.position.y = -10; return; } const k = (t * 0.9 + i / K.VAPOR.length) % 1;
    v.position.set(o.x + Math.sin(i * 2.1 + t * 2) * 0.12 * k + k * 0.15, o.y + 0.3 + k * 1.1, o.z + Math.cos(i * 1.7) * 0.1 * k); v.scale.setScalar((0.6 + k * 3) * ch); v.material.opacity = 0.45 * (1 - k) * ch; });
  K.chama.scale.set(1 + Math.sin(t * 30) * 0.15, 1 + Math.sin(t * 23) * 0.25, 1 + Math.sin(t * 30) * 0.15);
  const dir = (op.relogioPraTras ?? K.estranho > 0) ? -1 : 1;
  K.pM.rotation.z = -dir * t * 1.2; K.pH.rotation.z = -dir * t * 0.1;
  K.lamp.material.color.setHex(Math.sin(t * 31) * Math.sin(t * 2.7) > 0.93 ? 0x806040 : 0xfff0b0);
  K.feixe.material.opacity = 0.07 + Math.sin(t * 0.8) * 0.015;
  K.liquidificador.userData.bate(t, op.bate ?? 0); K.liquidificador.userData.voaTampa(op.tampa ?? 0);
  K.telefone.userData.disca(op.disca ?? 0);
  const p = K.poeira.geometry.attributes.position.array, b = K.poeiraBase;
  for (let i = 0; i < p.length; i += 3) { p[i] = b[i] + Math.sin(t * 0.3 + i) * 0.15; p[i + 1] = b[i + 1] + Math.sin(t * 0.4 + i * 0.7) * 0.2; p[i + 2] = b[i + 2] + Math.cos(t * 0.35 + i) * 0.1; }
  K.poeira.geometry.attributes.position.needsUpdate = true;
}

// ================= BARRIGA POR DENTRO (manga + leite) =================
export function criaBarriga() {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x3a1418); cena.fog = new THREE.FogExp2(0x5a2424, 0.09);
  const R = rng(8000);
  const parede = mat(T(64, 64, (g) => {
    noise(g, 64, 64, [232, 132, 116], 26, 8001, 2); stains(g, 64, 64, "rgb(180,70,70)", 40, 8002, 0.4); stains(g, 64, 64, "rgb(255,196,160)", 26, 8003, 0.35);
    stains(g, 64, 64, "rgb(184,240,48)", 10, 8005, 0.4);       // respingos de ácido verde-limão
    g.strokeStyle = "rgba(140,30,40,0.55)"; for (let i = 0; i < 10; i++) { g.beginPath(); g.moveTo(0, i * 6 + 3); for (let x = 0; x < 64; x += 8) g.lineTo(x, i * 6 + 3 + Math.sin(x * 0.4 + i) * 3); g.stroke(); }
  }, [4, 3]), 0xffffff, { emissive: 0x3a0c0c });
  parede.side = THREE.BackSide;
  const geo = new THREE.SphereGeometry(4.5, 28, 18); geo.scale(1.3, 0.75, 1.0); const base = geo.attributes.position.array.slice();
  const saco = new THREE.Mesh(geo, parede); saco.receiveShadow = true; cena.add(saco);
  for (let i = 0; i < 8; i++) { const d = new THREE.Mesh(new THREE.TorusGeometry(3.2 + R() * 0.6, 0.14, 5, 20, Math.PI), mat(null, 0xc85a5a, { emissive: 0x3a0a0a })); d.position.set(-4 + i * 1.1, 0.2, -1.5); d.rotation.set(0, Math.PI / 2, 0); cena.add(d); }
  const lagoG = new THREE.PlaneGeometry(12, 9, 30, 24); lagoG.rotateX(-Math.PI / 2); const lagoBase = lagoG.attributes.position.array.slice();
  const lago = new THREE.Mesh(lagoG, mat(T(32, 32, (c) => { noise(c, 32, 32, [236, 228, 210], 10, 8006, 2); c.fillStyle = "rgba(255,255,255,0.8)"; const R2 = rng(8007); for (let i = 0; i < 20; i++) c.fillRect(R2() * 32 | 0, R2() * 32 | 0, 4, 1); c.fillStyle = "rgba(255,200,120,0.35)"; for (let i = 0; i < 10; i++) c.fillRect(R2() * 32 | 0, R2() * 32 | 0, 3, 2); }, [6, 5]), 0xffffff, { emissive: 0x2a2620, solo: 1 })); lago.position.y = -1.3; lago.receiveShadow = true; cena.add(lago);
  // manchas de ácido verde-limão boiando no leite (redemoinho)
  const ACIDO = Array.from({ length: 10 }, () => { const m = new THREE.Mesh(new THREE.CircleGeometry(0.3 + R() * 0.4, 9), new THREE.MeshBasicMaterial({ color: PALETA.limao, transparent: true, opacity: 0.55, depthWrite: false })); m.rotation.x = -Math.PI / 2; cena.add(m); return { m, r: 0.8 + R() * 2.6, a: R() * 6.3, h: R() * 0.02 }; });
  const polpa = mat(T(8, 8, (c) => { noise(c, 8, 8, [255, 170, 30], 30, 8004, 1); c.fillStyle = "rgba(255,240,160,0.6)"; c.fillRect(0, 0, 8, 1); }), 0xffffff, { emissive: 0x4a2000, flat: true });
  const CUBOS = Array.from({ length: 22 }, () => { const s = 0.16 + R() * 0.16; const m = box(s, s, s, polpa, 0, 0, 0, cena); return { m, x: (R() - 0.5) * 7, z: (R() - 0.5) * 5, f: R() * 6, s, r: 0.8 + R() * 2.8, a: R() * 6.3 }; });
  // MANGA-BOIA (colchão inflável em forma de manga) pro doutorzinho deitar — P.boia
  const boia = new THREE.Group(); cena.add(boia);
  { const t = T(16, 16, (c) => { const gr = c.createLinearGradient(0, 0, 16, 0); gr.addColorStop(0, "#ff7a10"); gr.addColorStop(0.6, "#ffb020"); gr.addColorStop(1, "#7ab030"); c.fillStyle = gr; c.fillRect(0, 0, 16, 16); c.fillStyle = "rgba(255,255,255,0.5)"; c.fillRect(3, 3, 6, 1); c.fillStyle = "rgba(180,40,30,0.35)"; c.fillRect(2, 8, 5, 5); });
    esfera(0.5, 16, 10, mat(t, 0xffffff, { emissive: 0x3a1800 }), 0, 0, 0, boia, [1.5, 0.28, 0.8]);
    const trav = esfera(0.16, 10, 6, mat(t, 0xffffff, { emissive: 0x3a1800 }), -0.55, 0.12, 0, boia, [0.8, 0.6, 1.6]);   // travesseiro
    cyl(0.02, 0.02, 0.12, 5, mat(null, 0x4a3a1a), 0.78, 0.08, 0, boia).rotation.z = -1.0; const fl = esfera(0.12, 6, 3, mat(null, 0x3a8a2a), 0.86, 0.14, 0.04, boia, [1.2, 0.2, 0.5]);
    cyl(0.025, 0.025, 0.04, 6, mat(null, 0xffffff), 0.3, 0.13, 0.25, boia); }
  sombraTudo(boia);
  // FEIJÃO DE ÓCULOS boiando
  const feijao = new THREE.Group(); cena.add(feijao);
  esfera(0.16, 10, 7, mat(null, 0x5a2a1a, { emissive: 0x100400 }), 0, 0, 0, feijao, [1.5, 0.9, 1]); box(0.02, 0.06, 0.12, mat(null, 0xf0e8d0), 0.0, 0.02, 0.16, feijao).rotation.z = 1.4;
  for (const s of [-1, 1]) { const l = new THREE.Mesh(new THREE.TorusGeometry(0.05, 0.012, 4, 10), mat(null, 0x101010)); l.position.set(s * 0.07, 0.05, 0.15); feijao.add(l); const v = new THREE.Mesh(new THREE.CircleGeometry(0.045, 10), new THREE.MeshBasicMaterial({ color: 0x1a1a2a })); v.position.copy(l.position).add(V3(0, 0, 0.002)); feijao.add(v); }
  box(0.05, 0.012, 0.012, mat(null, 0x101010), 0, 0.05, 0.16, feijao);
  sombraTudo(feijao);
  // GOTA DE LEITE VILÃ (olhinhos bravos) — invisível até o filme ligar (G.gota.visible = true)
  const gota = new THREE.Group(); gota.visible = false; cena.add(gota);
  esfera(0.35, 16, 12, mat(null, PALETA.leite, { emissive: 0x1a1814 }), 0, 0.35, 0, gota);
  const ponta = new THREE.Mesh(new THREE.ConeGeometry(0.25, 0.45, 16), mat(null, PALETA.leite, { emissive: 0x1a1814 })); ponta.position.y = 0.75; gota.add(ponta);
  const caraG = new THREE.Group(); gota.add(caraG); olhosDeObjeto(caraG, 0.07, 0.11, 0.45, 0.3, PALETA.leite); caraG.userData.olhos("bravo");
  const bocaG = esfera(0.08, 10, 6, mat(null, 0x3a0a10), 0, 0.25, 0.32, gota); bocaG.scale.set(1.4, 0.2, 0.4);
  gota.userData = { fala: (v) => bocaG.scale.set(1.4, 0.2 + v * 0.9, 0.4), olhos: (tipo, t) => caraG.userData.olhos(tipo, t) };
  sombraTudo(gota);
  const bolhaM = new THREE.MeshLambertMaterial({ color: 0xffffff, transparent: true, opacity: 0.7, emissive: 0x404040 });
  const BOLHAS = Array.from({ length: 30 }, () => ({ b: esfera(0.03 + R() * 0.05, 6, 4, bolhaM, 0, -10, 0, cena), x: (R() - 0.5) * 8, z: (R() - 0.5) * 6, f: R() }));
  const hexM = new THREE.MeshBasicMaterial({ color: 0xe8f4ff }); const hexM2 = new THREE.MeshBasicMaterial({ color: 0xffe080 });
  const LACTOSE = Array.from({ length: 9 }, () => { const g = new THREE.Group(); const a = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.03, 4, 6), hexM); a.position.x = -0.17; const b = new THREE.Mesh(new THREE.TorusGeometry(0.14, 0.03, 4, 6), hexM2); b.position.x = 0.17; const l = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.1, 4), hexM); l.rotation.z = Math.PI / 2; g.add(a, b, l); g.userData = { a, b, l, x: (R() - 0.5) * 6, y: -0.6 + R() * 1.6, z: (R() - 0.5) * 4, f: R() * 6 }; cena.add(g); return g; });
  const lactase = new THREE.Group(); cena.add(lactase); const lm = mat(null, 0x5aba3a, { emissive: 0x1a4a0a });
  const lam = []; for (const s of [-1, 1]) { const p = new THREE.Group(); lactase.add(p); box(0.5, 0.08, 0.06, lm, 0.25, 0, 0, p); p.rotation.z = s * 0.3; lam.push(p); }
  for (const s of [-1, 1]) { const o = esfera(0.06, 8, 6, mat(null, 0xffffff, { emissive: 0x404040 }), -0.05, s * 0.06, 0.06, lactase); esfera(0.03, 6, 4, mat(null, 0x101010), 0.02, 0, 0.04, o); }
  lactase.position.set(-1.6, 0.2, 0.2);
  cena.add(new THREE.HemisphereLight(0xffc8b0, 0x6a2020, 1.0));
  const lanterna = new THREE.PointLight(0xfff0e0, 6, 9, 1.3); lanterna.position.set(0, 1.2, 2); cena.add(lanterna);
  const brilhoL = new THREE.PointLight(0xffb060, 3, 8, 1.5); brilhoL.position.set(0, 1.5, -2); cena.add(brilhoL);
  const P = { boia: V3(0, -1.2, 0.6), deitado: V3(0, -1.05, 0.6), gota: V3(0.8, -1.25, 0.4), feijao: V3(-1.4, -1.2, -0.6) };
  const CAMS = { geral: [V3(0, 0.4, 3.2), V3(0, -0.9, -0.5), 55], boia: [V3(0.9, -0.55, 2.0), V3(0, -1.05, 0.6), 44], plongee: [V3(0.2, 1.6, 1.2), V3(0, -1.2, 0.2), 60],
    gota: [V3(0.55, -0.85, 2.7), V3(0.8, -0.8, 0.4), 44], lactose: [V3(-0.6, 0.3, 2.0), V3(-0.8, 0.0, 0), 46], feijao: [V3(-0.75, -0.75, 0.95), V3(-1.4, -1.15, -0.6), 40] };
  return { cena, saco, geo, base, lago, lagoBase, ACIDO, CUBOS, BOLHAS, LACTOSE, lactase, lam, boia, feijao, gota, lanterna, P, CAMS };
}

// op: { corta: 0..1 (lactase separa a lactose), agita: 1, redemoinho: 0..1 (tudo gira no centro = "papa"), boia: true }
export function quadroBarriga(G, t, op = {}) {
  const ag = op.agita ?? 1, rd = op.redemoinho ?? 0;
  const a = G.geo.attributes.position.array, b = G.base;
  for (let i = 0; i < a.length; i += 3) { const k = 1 - 0.06 * Math.max(0, Math.sin(b[i] * 0.8 + t * 2.4)) * ag; a[i] = b[i] * k; a[i + 1] = b[i + 1] * k; a[i + 2] = b[i + 2] * (1 - 0.03 * Math.sin(b[i] + t * 2) * ag); }
  G.geo.attributes.position.needsUpdate = true; G.geo.computeVertexNormals();
  const l = G.lago.geometry.attributes.position.array, lb = G.lagoBase;
  const onda = (x, z) => Math.sin(x * 1.6 + t * 2.0) * 0.05 * ag + Math.sin(z * 2.1 - t * 1.7) * 0.04 * ag - rd * 0.25 * Math.exp(-(x * x + z * z) * 0.5);
  for (let i = 0; i < l.length; i += 3) l[i + 1] = lb[i + 1] + onda(lb[i], lb[i + 2]);
  G.lago.geometry.attributes.position.needsUpdate = true; G.lago.geometry.computeVertexNormals();
  const Y = -1.3;
  G.ACIDO.forEach((c) => { const an = c.a + t * (0.15 + rd * 1.2) / c.r; const x = Math.cos(an) * c.r, z = Math.sin(an) * c.r * 0.8; c.m.position.set(x, Y + onda(x, z) + 0.02 + c.h, z); });
  G.CUBOS.forEach((c) => { let x, z; if (rd > 0) { const an = c.a + t * rd * 1.6 / c.r; const x1 = Math.cos(an) * c.r, z1 = Math.sin(an) * c.r * 0.8; x = c.x + (x1 - c.x) * rd; z = c.z + (z1 - c.z) * rd; } else { x = c.x + Math.sin(t * 0.3 + c.f) * 0.3; z = c.z + Math.cos(t * 0.25 + c.f) * 0.3; }
    c.m.position.set(x, Y + onda(x, z) + c.s * 0.2, z); c.m.rotation.set(Math.sin(t + c.f) * 0.3, t * 0.4 + c.f, Math.cos(t * 0.8 + c.f) * 0.3); });
  G.BOLHAS.forEach((o) => { const f = (t * 0.5 + o.f) % 1; o.b.position.set(o.x, Y + f * 0.05, o.z); o.b.scale.setScalar(f < 0.85 ? 1 : (1 - f) * 6); });
  { const p = G.P.boia; G.boia.visible = op.boia !== false; G.boia.position.set(p.x + Math.sin(t * 0.4) * 0.1, Y + onda(p.x, p.z) + 0.07, p.z); G.boia.rotation.set(Math.sin(t * 1.3) * 0.05, Math.sin(t * 0.3) * 0.2, Math.sin(t * 1.1) * 0.06); }
  { const p = G.P.feijao; const x = p.x + Math.sin(t * 0.35) * 0.15 + rd * Math.cos(t * 1.5) * 1.2, z = p.z + rd * Math.sin(t * 1.5) * 1.0; G.feijao.position.set(x, Y + onda(x, z) + 0.06, z); G.feijao.rotation.set(Math.sin(t * 1.2) * 0.1, Math.sin(t * 0.5) * 0.6 + 0.4, Math.sin(t) * 0.08); }
  if (G.gota.visible) { const p = G.P.gota; G.gota.position.set(p.x, Y + onda(p.x, p.z) + Math.abs(Math.sin(t * 3)) * 0.04, p.z); G.gota.scale.set(1 + Math.sin(t * 6) * 0.03, 1 - Math.sin(t * 6) * 0.03, 1); }
  const corta = op.corta ?? 0;
  G.LACTOSE.forEach((g) => { const u = g.userData; g.position.set(u.x + Math.sin(t * 0.4 + u.f) * 0.4, u.y + Math.sin(t * 0.9 + u.f) * 0.15, u.z); g.rotation.set(Math.sin(t * 0.5 + u.f), t * 0.6 + u.f, Math.sin(t * 0.7 + u.f) * 0.5);
    u.a.position.x = -0.17 - corta * 0.4; u.b.position.x = 0.17 + corta * 0.4; u.l.visible = corta < 0.3; });
  G.lactase.rotation.z = Math.sin(t * 0.8) * 0.2; G.lactase.position.y = 0.2 + Math.sin(t * 1.4) * 0.08; const ab = Math.abs(Math.sin(t * 6)) * 0.4; G.lam[0].rotation.z = 0.05 + ab; G.lam[1].rotation.z = -0.05 - ab;
}

// pós-processamento (pos.js do xixi) na paleta "manga ao entardecer"
export function corManga(pos, modo = "quintal") {
  const u = pos.fin.uniforms;
  u.tom.value = 0.32; u.desbota.value = 0.22; u.sat.value = 1.18; u.quente.value = 0.02; u.vin.value = 0.42; u.sharp.value = 0.35; u.ca.value = 2.0; u.barril.value = 0.08; u.vhs.value = 0.5; u.niveis.value = 26;
  u.onda.value = 0; u.psico.value = 0; u.whip.value = 0; u.flash.value = 0;
  u.sombraCor.value.set(0.16, 0.26, 0.12);
  u.luzCor.value.set(1.0, 0.82, 0.62);
  if (modo === "barriga") { u.sombraCor.value.set(0.3, 0.1, 0.12); u.luzCor.value.set(1.0, 0.9, 0.8); }
  if (modo === "cozinha") u.luzCor.value.set(1.0, 0.8, 0.55);
  pos.bloom.strength = 0.4;
}
