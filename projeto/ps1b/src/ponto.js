// 05:12 — ponto de ônibus. Céu de madrugada vermelho-alaranjado, casas de bloco, postes e fios,
// neblina marrom. O ônibus aparece no fundo com os faróis e encosta.
import * as THREE from "three";
import { mat, tex, noise, stains, box, boxM, plane, cyl, esfera, ceu, seg, lerp, ease, clamp, rng } from "./motor.js";
import { criaBoneco, pose, mistura, aplica, andar, parado, olhos, SENTADO } from "./boneco.js";

export function criaOnibusExt() {
  const bus = new THREE.Group();
  const lata = mat(tex(64, 16, (g) => {
    noise(g, 64, 16, [222, 218, 205], 10, 60); g.fillStyle = "#1e4a90"; g.fillRect(0, 10, 64, 3); g.fillStyle = "#c89020"; g.fillRect(0, 13, 64, 1);
    stains(g, 64, 16, "rgb(70,50,30)", 18, 61, 0.35);
  }), 0xffffff);
  const vidro = mat(tex(64, 8, (g) => {
    g.fillStyle = "#d8b860"; g.fillRect(0, 0, 64, 8); g.fillStyle = "#1a1810"; for (let x = 0; x < 64; x += 8) g.fillRect(x, 0, 1, 8);
    const R = rng(62); g.fillStyle = "#3a2a18"; for (let x = 2; x < 64; x += 4) if (R() < 0.6) g.fillRect(x, 3 + (R() * 2 | 0), 2, 5);
  }), 0xffffff, { emissive: 0xffd080, ei: 0.55, emissiveMap: true });
  const L = 12, A = 3.1, P = 2.5;
  boxM(L, A - 0.5, P, lata, 0, 0.5 + (A - 0.5) / 2, 0, bus, 3);
  box(L - 1.6, 0.95, P + 0.02, vidro, 0.4, 2.15, 0, bus);
  box(0.06, 1.25, P - 0.3, mat(tex(8, 8, (g) => { g.fillStyle = "#2a3440"; g.fillRect(0, 0, 8, 8); g.fillStyle = "#6a7a8a"; g.fillRect(1, 1, 3, 1); g.fillStyle = "#14161a"; g.fillRect(5, 4, 2, 4); }), 0xffffff, { emissive: 0x302820, ei: 1 }), -L / 2 - 0.01, 2.05, 0, bus);
  const let_ = new THREE.Mesh(new THREE.PlaneGeometry(P - 0.4, 0.32), mat(tex(48, 8, (g) => {
    g.fillStyle = "#0c0600"; g.fillRect(0, 0, 48, 8); g.fillStyle = "#ffa020";
    const F = { C: ["111", "100", "100", "100", "111"], E: ["111", "100", "110", "100", "111"], N: ["101", "111", "111", "111", "101"], T: ["111", "010", "010", "010", "010"], R: ["110", "101", "110", "101", "101"], O: ["111", "101", "101", "101", "111"] };
    let x = 12; for (const ch of "CENTRO") { for (let y = 0; y < 5; y++) for (let k = 0; k < 3; k++) if (F[ch][y][k] === "1") g.fillRect(x + k, y + 1, 1, 1); x += 4; }
  }), 0xffffff, { emissive: 0xffa020, ei: 1, emissiveMap: true }));
  let_.position.set(-L / 2 - 0.04, 2.95, 0); let_.rotation.y = -Math.PI / 2; bus.add(let_);
  box(0.3, 0.22, P, mat(null, 0x1a1a1a), -L / 2 - 0.1, 0.55, 0, bus);
  const farol = mat(null, 0x000000, { emissive: 0xfff2c0, ei: 2 });
  for (const z of [-0.9, 0.9]) { const f = esfera(0.1, 8, 6, farol, -L / 2 - 0.22, 0.78, z, bus); f.castShadow = false; }
  const rodas = [];
  for (const x of [-L / 2 + 2.2, L / 2 - 2.6]) for (const z of [-P / 2 + 0.05, P / 2 - 0.05]) {
    const r = cyl(0.5, 0.5, 0.3, 12, mat(null, 0x141414), x, 0.5, z, bus); r.rotation.x = Math.PI / 2; rodas.push(r);
    cyl(0.26, 0.26, 0.32, 8, mat(null, 0x7a7a7a), x, 0.5, z, bus).rotation.x = Math.PI / 2;
  }
  box(1.0, 2.0, 0.04, mat(null, 0x22282e), -L / 2 + 1.0, 1.5, -P / 2 - 0.01, bus);
  return { bus, rodas, L };
}

export function criaPonto() {
  const cena = new THREE.Scene();
  cena.fog = new THREE.Fog(0x5a2a1a, 8, 85);
  const R = rng(77);
  const asfalto = mat(tex(64, 64, (g) => { noise(g, 64, 64, [58, 54, 56], 20, 21, 2); stains(g, 64, 64, "rgb(20,18,20)", 30, 22, 0.35); for (let i = 0; i < 6; i++) { g.fillStyle = "rgba(10,10,10,0.6)"; g.fillRect(R() * 64, R() * 64, 6 + R() * 10, 1); } }), 0xffffff);
  const calcada = mat(tex(32, 32, (g) => { noise(g, 32, 32, [138, 128, 118], 22, 23, 2); g.fillStyle = "rgba(30,30,30,0.6)"; g.fillRect(0, 0, 32, 1); g.fillRect(0, 0, 1, 32); stains(g, 32, 32, "rgb(50,45,35)", 10, 24, 0.35); }), 0xffffff);
  const bloco = mat(tex(64, 64, (g) => { noise(g, 64, 64, [140, 138, 132], 24, 25, 2); g.fillStyle = "rgb(85,82,78)"; for (let y = 0; y < 64; y += 16) { g.fillRect(0, y, 64, 2); for (let x = (y / 16) % 2 ? 0 : 16; x < 64; x += 32) g.fillRect(x, y, 2, 16); } stains(g, 64, 64, "rgb(40,40,30)", 14, 27, 0.3); }), 0xffffff);
  const tijolo = mat(tex(64, 64, (g) => { noise(g, 64, 64, [160, 76, 50], 30, 26, 2); g.fillStyle = "rgb(110,90,80)"; for (let y = 0; y < 64; y += 8) { g.fillRect(0, y, 64, 2); for (let x = (y / 8) % 2 ? 0 : 8; x < 64; x += 16) g.fillRect(x, y, 2, 8); } }), 0xffffff);
  const reboco = (c, s) => mat(tex(32, 32, (g) => { noise(g, 32, 32, c, 16, s, 2); stains(g, 32, 32, "rgb(40,35,30)", 14, s + 1, 0.4); }), 0xffffff);
  const cores = [reboco([200, 170, 100], 30), reboco([110, 150, 140], 32), reboco([180, 110, 110], 34), reboco([210, 205, 190], 36)];
  const portao = mat(tex(16, 16, (g) => { noise(g, 16, 16, [50, 60, 80], 14, 40); g.fillStyle = "rgba(0,0,0,0.5)"; for (let x = 0; x < 16; x += 2) g.fillRect(x, 0, 1, 16); stains(g, 16, 16, "rgb(120,50,20)", 7, 41, 0.6); }), 0xffffff);
  const acesa = mat(null, 0x000000, { emissive: 0xffc070, ei: 1 }), apagada = mat(null, 0x15141a);
  const concreto = mat(tex(16, 16, (g) => noise(g, 16, 16, [140, 136, 130], 18, 42)), 0xffffff);
  const fio = mat(null, 0x080808);

  const LX = 300;
  { const g = new THREE.PlaneGeometry(LX, 7, 60, 2); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * LX / 5, uv.getY(i) * 7 / 5); const m = new THREE.Mesh(g, asfalto); m.rotation.x = -Math.PI / 2; m.position.set(-110, 0, -3.5); m.receiveShadow = true; cena.add(m); }
  for (let x = -250; x < 40; x += 6) box(2.4, 0.01, 0.12, mat(null, 0xb09030), x, 0.012, -3.5, cena, false);
  boxM(LX, 0.15, 0.2, concreto, -110, 0.075, 0.1, cena, 1, false);
  { const g = new THREE.PlaneGeometry(LX, 2.4, 60, 1); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * LX / 1.2, uv.getY(i) * 2); const m = new THREE.Mesh(g, calcada); m.rotation.x = -Math.PI / 2; m.position.set(-110, 0.15, 1.4); m.receiveShadow = true; cena.add(m); }
  boxM(LX, 0.15, 2.4, concreto, -110, 0.075, -8.2, cena, 1, false);

  const casa = (x, z, lado) => {
    const w = 5 + R() * 4, h = 2.8 + (R() < 0.45 ? 2.8 : 0), d = 6;
    const g = new THREE.Group(); g.position.set(x + w / 2, 0, z + (lado > 0 ? d / 2 : -d / 2)); cena.add(g);
    const m = R() < 0.5 ? (R() < 0.5 ? bloco : tijolo) : cores[(R() * cores.length) | 0];
    boxM(w, h, d, m, 0, h / 2, 0, g, 2.2);
    if (h > 3 && R() < 0.6) boxM(w * 0.6, 2.6, d * 0.6, R() < 0.5 ? bloco : tijolo, -w * 0.15, h + 1.3, 0, g, 2.2);
    const fz = lado > 0 ? -d / 2 - 0.01 : d / 2 + 0.01;
    box(2.4, 2.0, 0.06, portao, w * 0.25, 1.0, fz, g, false);
    box(1.0, 0.7, 0.05, R() < 0.3 ? acesa : apagada, -w * 0.2, 1.6, fz, g, false);
    if (h > 3) box(0.9, 0.7, 0.05, R() < 0.25 ? acesa : apagada, w * 0.1, 4.2, fz, g, false);
    if (R() < 0.5) cyl(0.55, 0.45, 0.8, 10, mat(null, 0x2a5aa8), w * 0.3, h + 0.4, 0, g);
    if (R() < 0.4) for (let k = 0; k < 4; k++) cyl(0.012, 0.012, 1.2, 4, mat(null, 0x5a3a20), -w / 2 + 0.3 + k * 0.4, h + 0.6, d * 0.3, g); // ferros pra cima
    return w;
  };
  for (let x = -280; x < 30;) x += casa(x, 2.6, 1) + 0.3 + R() * 0.8;
  for (let x = -280; x < 30;) x += casa(x, -9.4, -1) + 0.3 + R() * 0.8;

  const postes = [];
  const lamp = mat(null, 0x000000, { emissive: 0xffa040, ei: 2 });
  for (let x = -254; x < 30; x += 24) {
    const g = new THREE.Group(); g.position.set(x, 0, 0.45); cena.add(g);
    cyl(0.1, 0.16, 8.5, 6, concreto, 0, 4.25, 0, g); box(0.06, 0.06, 1.6, concreto, 0, 7.6, -0.75, g);
    box(0.3, 0.12, 0.45, mat(null, 0x30343a), 0, 7.55, -1.5, g); box(0.24, 0.04, 0.36, lamp, 0, 7.48, -1.5, g, false);
    box(1.2, 0.08, 0.08, concreto, 0, 8.0, 0, g); box(0.35, 0.5, 0.35, mat(null, 0x50555a), 0.2, 6.6, 0.15, g);
    postes.push(x);
  }
  for (let i = 0; i < postes.length - 1; i++) for (const [dz, dy] of [[-0.5, 8.05], [0, 8.05], [0.5, 8.05], [0, 7.0], [0.2, 6.2]]) {
    const a = postes[i], b = postes[i + 1], n = 8;
    for (let k = 0; k < n; k++) {
      const x0 = lerp(a, b, k / n), x1 = lerp(a, b, (k + 1) / n), y0 = dy - Math.sin(Math.PI * k / n) * 0.9, y1 = dy - Math.sin(Math.PI * (k + 1) / n) * 0.9;
      const f = box(Math.hypot(x1 - x0, y1 - y0), 0.02, 0.02, fio, (x0 + x1) / 2, (y0 + y1) / 2, 0.45 + dz, cena, false); f.rotation.z = Math.atan2(y1 - y0, x1 - x0);
    }
  }
  // tênis pendurado no fio
  for (const dx of [0, 0.12]) esfera(0.06, 6, 4, mat(null, 0xe0e0e0), -9 + dx, 7.0, 0.45, cena, [0.8, 1, 2]);

  // abrigo
  const ab = new THREE.Group(); ab.position.set(1.5, 0.15, 1.7); cena.add(ab);
  const tubo = mat(null, 0x6a6f75);
  for (const x of [-1.3, 1.3]) for (const z of [-0.4, 0.6]) cyl(0.04, 0.04, 2.4, 6, tubo, x, 1.2, z, ab);
  box(2.9, 0.08, 1.4, mat(tex(16, 8, (g) => { noise(g, 16, 8, [60, 80, 100], 18, 63); stains(g, 16, 8, "rgb(30,20,10)", 6, 64, 0.5); }), 0xffffff), 0, 2.42, 0.1, ab);
  box(2.4, 0.06, 0.35, mat(null, 0x7a7f85), 0, 0.48, 0.45, ab);
  box(2.6, 1.2, 0.04, mat(tex(32, 16, (g) => { noise(g, 32, 16, [170, 165, 150], 30, 50, 2); g.fillStyle = "#a02020"; g.fillRect(3, 3, 10, 6); g.fillStyle = "#203080"; g.fillRect(18, 2, 10, 10); g.fillStyle = "#111"; g.fillRect(5, 10, 20, 1); }), 0xffffff), 0, 1.4, 0.65, ab);
  cyl(0.035, 0.035, 2.6, 6, tubo, -2.0, 1.3, -0.6, ab);
  box(0.5, 0.35, 0.04, mat(tex(8, 8, (g) => { g.fillStyle = "#1a4fa0"; g.fillRect(0, 0, 8, 8); g.fillStyle = "#fff"; g.fillRect(2, 2, 4, 1); g.fillRect(2, 4, 4, 1); }), 0xffffff), -2.0, 2.5, -0.6, ab);
  box(0.3, 0.1, 0.2, mat(null, 0xd8d8d8), 3.3, 0.2, 0.5, cena).rotation.y = 0.5;
  esfera(0.15, 6, 4, mat(null, 0x111111), 2.9, 0.26, 2.4, cena, [1, 0.7, 1]); // saco de lixo

  const O = criaOnibusExt(); cena.add(O.bus);

  const bon = criaBoneco({ camisa: 0x2e3e5a, calca: 0x2a2f3a, mangaLonga: true, seed: 4 });
  const moch = esfera(0.17, 8, 6, mat(null, 0x1a1a1a), 0, 0.3, -0.19, null, [1, 1.3, 0.6]); bon.userData.J.coluna.add(moch);
  cena.add(bon);
  const sen = criaBoneco({ pele: [110, 72, 52], cabelo: [70, 70, 70], camisa: 0x8a2a5a, calca: 0x40382e, barba: false, seed: 9, largura: 1.15, barriga: 1.2 });
  sen.scale.setScalar(0.93); sen.position.set(0.9, 0.15, 2.05); sen.rotation.y = Math.PI * 0.82; cena.add(sen);
  aplica(sen, pose({ ...SENTADO, cx: 0.15, px: 0.3, beX: -0.6, bdX: -0.6, ceX: -0.7, cdX: -0.7 })); olhos(sen, "meio");
  const jov = criaBoneco({ pele: [190, 140, 105], cabelo: [20, 15, 12], camisa: 0x6a6a20, calca: 0x30303a, barba: false, seed: 12, bone: 0x8a1010 });
  jov.position.set(-0.6, 0.15, 1.6); jov.rotation.y = -Math.PI * 0.55; cena.add(jov);

  cena.add(ceu([[0, "#120404"], [0.3, "#4a0e08"], [0.44, "#b0300c"], [0.5, "#f07a1a"], [0.53, "#ffc060"], [0.6, "#5a2010"], [1, "#1a0804"]], 7));
  cena.add(new THREE.HemisphereLight(0xff9060, 0x302020, 1.3));
  const sol = new THREE.DirectionalLight(0xff7a40, 1.4); sol.position.set(-40, 12, -20); sol.target.position.set(0, 0, 0);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -12, right: 12, top: 12, bottom: -12, near: 1, far: 120 }); sol.shadow.bias = -0.0005;
  cena.add(sol, sol.target);
  const pl = new THREE.PointLight(0xff9040, 30, 16, 1.6); pl.position.set(10, 7.3, -1.0); cena.add(pl);
  const pl2 = new THREE.PointLight(0xff9040, 30, 16, 1.6); pl2.position.set(-14, 7.3, -1.0); cena.add(pl2);
  const farois = new THREE.SpotLight(0xfff0c0, 80, 45, 0.5, 0.6, 1.2); cena.add(farois, farois.target);
  return { cena, ...O, bon, jov, farois };
}

export function quadroPonto(Pn, u, cam) {
  const parar = 5.2;
  const bx = u < parar ? lerp(-150, -4.2, 1 - Math.pow(1 - u / parar, 2.6)) : -4.2;
  Pn.bus.rotation.y = Math.PI; Pn.bus.position.set(bx, Math.sin(u * 9) * 0.015, -1.55);
  for (const r of Pn.rodas) r.rotation.y = -bx * 2;
  Pn.farois.position.set(bx + 6.3, 0.9, -1.55); Pn.farois.target.position.set(bx + 30, 0, -1.2);

  const b = Pn.bon; let p, x = 3.3, z = 1.3, ry = Math.PI * 1.15;
  if (u < 6.2) { p = parado(u, 1); p.py = -0.5 + seg(u, 2.0, 3.0) * 0.35; p.bdX = -0.1; }
  else { const k = clamp((u - 6.4) / 2.2); p = andar((u - 6.4) * 1.5, seg(u, 6.3, 6.7)); ry = lerp(Math.PI * 1.15, Math.PI * 1.5, seg(u, 6.2, 6.8)); x = lerp(3.3, 1.0, k); z = lerp(1.3, 0.55, k); }
  b.position.set(x, 0.15, z); b.rotation.y = ry; aplica(b, p);
  olhos(b, u % 3.7 < 0.12 ? "fechado" : "meio");
  aplica(Pn.jov, parado(u, 0.6, 2)); olhos(Pn.jov, "meio");

  cam.fov = 58; cam.updateProjectionMatrix();
  const k = ease(u / 10);
  cam.position.set(lerp(7.8, 6.8, k), lerp(1.55, 1.5, k), lerp(0.8, 0.95, k));
  cam.lookAt(lerp(-12, -9, k), lerp(2.0, 1.6, k), lerp(-0.6, -0.2, k));
}
