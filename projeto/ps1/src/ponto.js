// Plano 2: ponto de ônibus às 05:12. Rua de periferia, casas de bloco sem reboco, postes com fios,
// luz de sódio laranja, neblina azul do amanhecer. O ônibus aparece no fundo com os faróis e encosta.
import * as THREE from "three";
import { mat, matSolo, tex, noise, stains, box, boxM, plane, cyl, SH, seg, lerp, ease, clamp, rng } from "./motor.js";
import { criaBoneco, pose, mistura, aplica, andar, parado } from "./boneco.js";

export function criaPonto() {
  const cena = new THREE.Scene();
  const R = rng(77);
  const asfalto = mat(tex(32, 32, (g) => { noise(g, 32, 32, [62, 62, 66], 22, 21); stains(g, 32, 32, "rgb(20,20,24)", 14, 22, 0.35); }), 0xffffff);
  const calcada = mat(tex(16, 16, (g) => { noise(g, 16, 16, [140, 136, 128], 20, 23); g.fillStyle = "rgba(40,40,40,0.6)"; g.fillRect(0, 0, 16, 1); g.fillRect(0, 0, 1, 16); stains(g, 16, 16, "rgb(60,60,50)", 6, 24, 0.3); }), 0xffffff);
  const bloco = mat(tex(32, 32, (g) => {
    noise(g, 32, 32, [150, 150, 146], 26, 25);
    g.fillStyle = "rgb(95,92,88)";
    for (let y = 0; y < 32; y += 8) { g.fillRect(0, y, 32, 1); for (let x = (y / 8) % 2 ? 0 : 8; x < 32; x += 16) g.fillRect(x, y, 1, 8); }
  }), 0xffffff);
  const tijolo = mat(tex(32, 32, (g) => {
    noise(g, 32, 32, [170, 86, 56], 30, 26);
    g.fillStyle = "rgb(110,90,80)";
    for (let y = 0; y < 32; y += 4) { g.fillRect(0, y, 32, 1); for (let x = (y / 4) % 2 ? 0 : 4; x < 32; x += 8) g.fillRect(x, y, 1, 4); }
  }), 0xffffff);
  const reboco = (r, gg, b, s) => mat(tex(32, 32, (g) => { noise(g, 32, 32, [r, gg, b], 16, s, 2); stains(g, 32, 32, "rgb(50,45,40)", 9, s + 1, 0.35); }), 0xffffff);
  const cores = [reboco(214, 190, 120, 30), reboco(120, 170, 160, 32), reboco(200, 130, 130, 34), reboco(230, 225, 210, 36)];
  const portaoTex = mat(tex(16, 16, (g) => { noise(g, 16, 16, [60, 70, 90], 16, 40); g.fillStyle = "rgba(0,0,0,0.5)"; for (let x = 0; x < 16; x += 2) g.fillRect(x, 0, 1, 16); stains(g, 16, 16, "rgb(120,60,30)", 5, 41, 0.5); }), 0xffffff);
  const janelaAcesa = mat(null, 0xffd27a, { emissive: 0.9, unlit: 1 });
  const janelaApagada = mat(null, 0x15171f);
  const concreto = mat(tex(8, 8, (g) => noise(g, 8, 8, [150, 150, 150], 16, 42)), 0xffffff);
  const fio = mat(null, 0x0a0a0a);

  // rua ao longo de x. Asfalto z ∈ [-7, 0], meio-fio em 0, calçada z ∈ [0, 2.6], casas a partir de 2.6
  const LX = 260;
  const ruaG = plane(LX, 7, asfalto, 1, [LX / 4, 7 / 4]);
  { // subdivide para o asfalto não entortar demais
    const g = new THREE.PlaneGeometry(LX, 7, 80, 3); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * LX / 4, uv.getY(i) * 7 / 4); ruaG.geometry = g;
  }
  ruaG.rotation.x = -Math.PI / 2; ruaG.position.set(-90, 0, -3.5); cena.add(ruaG);
  // faixa central tracejada
  for (let x = -220; x < 30; x += 6) box(2.4, 0.01, 0.12, mat(null, 0xc8b040), x, 0.01, -3.5, cena);
  // meio-fio e calçadas dos dois lados
  boxM(LX, 0.15, 0.2, concreto, -90, 0.075, 0.1, cena);
  { const g = new THREE.PlaneGeometry(LX, 2.4, 80, 2); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * LX / 1.2, uv.getY(i) * 2); const m = new THREE.Mesh(g, calcada); m.rotation.x = -Math.PI / 2; m.position.set(-90, 0.15, 1.4); cena.add(m); }
  boxM(LX, 0.15, 2.4, concreto, -90, 0.075, -8.2, cena);

  // casas dos dois lados
  const casa = (x, z, lado) => {
    const w = 5 + R() * 4, h = 2.8 + (R() < 0.4 ? 2.8 : 0), d = 6;
    const g = new THREE.Group(); g.position.set(x + w / 2, 0, z + (lado > 0 ? d / 2 : -d / 2)); cena.add(g);
    const sem = R() < 0.45;
    const m = sem ? (R() < 0.5 ? bloco : tijolo) : cores[(R() * cores.length) | 0];
    boxM(w, h, d, m, 0, h / 2, 0, g, 2.2);
    if (h > 3 && R() < 0.6) boxM(w * 0.6, 2.6, d * 0.6, R() < 0.5 ? bloco : tijolo, -w * 0.15, h + 1.3, 0, g, 2.2); // puxadinho
    const fz = lado > 0 ? -d / 2 - 0.01 : d / 2 + 0.01;
    // portão e janela
    box(2.4, 2.0, 0.06, portaoTex, w * 0.25, 1.0, fz, g);
    const jan = box(1.0, 0.7, 0.05, R() < 0.35 ? janelaAcesa : janelaApagada, -w * 0.2, 1.6, fz, g);
    if (h > 3) box(0.9, 0.7, 0.05, R() < 0.3 ? janelaAcesa : janelaApagada, w * 0.1, 4.2, fz, g);
    // caixa d'água azul
    if (R() < 0.5) cyl(0.55, 0.45, 0.8, 7, mat(null, 0x2a5cb0), w * 0.3, h + (h > 3 ? 0 : 0) + 0.4, 0, g);
    // muro baixo com chapisco
    return w;
  };
  for (let x = -230; x < 25;) x += casa(x, 2.6, 1) + 0.3 + R() * 0.8;
  for (let x = -230; x < 25;) x += casa(x, -9.4, -1) + 0.3 + R() * 0.8;

  // postes de concreto com fios e luz de sódio
  const postes = [];
  const lampada = mat(null, 0xffb050, { emissive: 1.2, unlit: 1 });
  for (let x = -206; x < 25; x += 24) {
    const g = new THREE.Group(); g.position.set(x, 0, 0.45); cena.add(g);
    cyl(0.1, 0.16, 8.5, 5, concreto, 0, 4.25, 0, g);
    box(0.06, 0.06, 1.6, concreto, 0, 7.6, -0.75, g);
    box(0.3, 0.12, 0.45, mat(null, 0x30343a), 0, 7.55, -1.5, g);
    box(0.24, 0.04, 0.36, lampada, 0, 7.48, -1.5, g);
    box(1.2, 0.08, 0.08, concreto, 0, 8.0, 0, g); // cruzeta
    box(0.35, 0.5, 0.35, mat(null, 0x50555a), 0.2, 6.6, 0.15, g); // transformador
    postes.push(x);
  }
  // fios: caem em catenária entre postes
  for (let i = 0; i < postes.length - 1; i++) {
    for (const [dz, dy] of [[-0.5, 8.05], [0, 8.05], [0.5, 8.05], [0, 7.0]]) {
      const a = postes[i], b = postes[i + 1], n = 6;
      for (let k = 0; k < n; k++) {
        const x0 = lerp(a, b, k / n), x1 = lerp(a, b, (k + 1) / n);
        const y0 = dy - Math.sin(Math.PI * k / n) * 0.8, y1 = dy - Math.sin(Math.PI * (k + 1) / n) * 0.8;
        const len = Math.hypot(x1 - x0, y1 - y0);
        const f = box(len, 0.025, 0.025, fio, (x0 + x1) / 2, (y0 + y1) / 2, 0.45 + dz, cena);
        f.rotation.z = Math.atan2(y1 - y0, x1 - x0);
      }
    }
  }

  // abrigo do ponto
  const ab = new THREE.Group(); ab.position.set(1.5, 0.15, 1.7); cena.add(ab);
  const tubo = mat(null, 0x7a7f85);
  for (const x of [-1.3, 1.3]) { box(0.08, 2.4, 0.08, tubo, x, 1.2, -0.4, ab); box(0.08, 2.4, 0.08, tubo, x, 1.2, 0.6, ab); }
  box(2.9, 0.08, 1.4, mat(null, 0x4a6a8a), 0, 2.42, 0.1, ab);
  box(2.4, 0.06, 0.35, mat(null, 0x8a8f95), 0, 0.48, 0.45, ab);
  box(2.6, 1.2, 0.04, mat(tex(16, 8, (g) => { noise(g, 16, 8, [180, 180, 170], 30, 50); g.fillStyle = "#c03030"; g.fillRect(2, 2, 5, 3); g.fillStyle = "#3050c0"; g.fillRect(9, 1, 5, 5); }), 0xffffff), 0, 1.4, 0.65, ab);
  // placa do ponto
  cyl(0.04, 0.04, 2.6, 5, tubo, -2.0, 1.3, -0.6, ab);
  box(0.5, 0.35, 0.04, mat(tex(8, 8, (g) => { g.fillStyle = "#1a4fa0"; g.fillRect(0, 0, 8, 8); g.fillStyle = "#fff"; g.fillRect(2, 2, 4, 1); g.fillRect(2, 4, 4, 1); }), 0xffffff), -2.0, 2.5, -0.6, ab);
  // lixo e sacola
  box(0.3, 0.12, 0.2, mat(null, 0xe8e8e8), 3.3, 0.21, 0.5, cena).rotation.y = 0.5;

  // ônibus
  const bus = new THREE.Group(); cena.add(bus);
  const lata = mat(tex(64, 16, (g) => {
    g.fillStyle = "#e8e6e0"; g.fillRect(0, 0, 64, 16);
    g.fillStyle = "#1e5aa8"; g.fillRect(0, 11, 64, 3); g.fillStyle = "#d8a020"; g.fillRect(0, 14, 64, 1);
    noise(g, 64, 4, [200, 200, 195], 20, 60); stains(g, 64, 16, "rgb(80,70,60)", 12, 61, 0.25);
  }), 0xffffff);
  const vidro = mat(tex(32, 8, (g) => {
    g.fillStyle = "#c8b060"; g.fillRect(0, 0, 32, 8); g.fillStyle = "#2a2a22";
    for (let x = 0; x < 32; x += 4) g.fillRect(x, 0, 1, 8);
    g.fillStyle = "#6a5a30"; for (let x = 1; x < 32; x += 5) g.fillRect(x, 4, 2, 3);
  }), 0xffffff, { emissive: 0.6, unlit: 0.5 });
  const L = 12, A = 3.1, P = 2.5;
  boxM(L, A - 0.5, P, lata, 0, 0.5 + (A - 0.5) / 2, 0, bus, 3);
  box(L - 1.4, 1.0, P + 0.02, vidro, 0.3, 2.15, 0, bus);
  box(0.06, 1.3, P - 0.3, mat(tex(8, 8, (g) => { g.fillStyle = '#3a4a5c'; g.fillRect(0, 0, 8, 8); g.fillStyle = '#8a9ab0'; g.fillRect(1, 1, 2, 1); g.fillRect(5, 2, 1, 1); g.fillStyle = '#1a1e24'; g.fillRect(5, 4, 2, 4); }), 0xffffff, { emissive: 0.3 }), -L / 2 - 0.01, 2.1, 0, bus);
  const letreiro = mat(tex(32, 6, (g) => {
    g.fillStyle = "#100800"; g.fillRect(0, 0, 32, 6); g.fillStyle = "#ffa020";
    const L5 = { C: ["111", "100", "100", "100", "111"], E: ["111", "100", "110", "100", "111"], N: ["101", "111", "111", "111", "101"], T: ["111", "010", "010", "010", "010"], R: ["110", "101", "110", "101", "101"], O: ["111", "101", "101", "101", "111"] };
    let x = 3; for (const ch of "CENTRO") { const f = L5[ch]; for (let y = 0; y < 5; y++) for (let k = 0; k < 3; k++) if (f[y][k] === "1") g.fillRect(x + k, y + 0.5, 1, 1); x += 4; }
  }), 0xffffff, { emissive: 1, unlit: 1 });
  const let_ = new THREE.Mesh(new THREE.PlaneGeometry(P - 0.4, 0.35), letreiro); let_.position.set(-L / 2 - 0.03, 2.95, 0); let_.rotation.y = -Math.PI / 2; bus.add(let_);
  box(0.3, 0.2, P, mat(null, 0x222222), -L / 2 - 0.1, 0.55, 0, bus); // para-choque
  const farol = mat(null, 0xfff4d0, { emissive: 1.4, unlit: 1 });
  box(0.04, 0.16, 0.3, farol, -L / 2 - 0.26, 0.75, -0.9, bus); box(0.04, 0.16, 0.3, farol, -L / 2 - 0.26, 0.75, 0.9, bus);
  const roda = mat(null, 0x161616);
  const rodas = [];
  for (const x of [-L / 2 + 2.2, L / 2 - 2.6]) for (const z of [-P / 2 + 0.05, P / 2 - 0.05]) {
    const r = cyl(0.5, 0.5, 0.3, 8, roda, x, 0.5, z, bus); r.rotation.x = Math.PI / 2; rodas.push(r);
    cyl(0.25, 0.25, 0.32, 6, mat(null, 0x8a8a8a), x, 0.5, z, bus).rotation.x = Math.PI / 2;
  }
  // porta da frente (lado da calçada = +z)
  const porta = box(1.0, 2.0, 0.04, mat(null, 0x2a3036, { emissive: 0.15 }), -L / 2 + 1.0, 1.5, -P / 2 - 0.01, bus);
  // fumaça
  bus.rotation.y = 0;

  // o trabalhador e uma senhora esperando
  const bon = criaBoneco({ camisa: 0x2e4a6e, calca: 0x2a2f3a, mangaLonga: true, seed: 4 });
  // mochila
  const moch = box(0.32, 0.42, 0.16, mat(null, 0x1c1c1c), 0, 0.3, -0.2, null); bon.userData.J.coluna.add(moch);
  cena.add(bon);
  const sen = criaBoneco({ pele: [120, 78, 54], cabelo: [60, 60, 60], camisa: 0x9a3a6a, calca: 0x4a4038, barba: false, seed: 9 });
  sen.scale.setScalar(0.92); sen.position.set(0.6, 0.15, 2.05); sen.rotation.y = Math.PI * 0.85; cena.add(sen);
  aplica(sen, pose({ y: -0.42, peX: -1.45, pdX: -1.45, jeX: 1.45, jdX: 1.45, cx: 0.1, px: 0.25, beX: -0.5, bdX: -0.5, ceX: -0.6, cdX: -0.6 }));

  // céu de madrugada (esfera grande, sem neblina)
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(300, 12, 8), mat(tex(4, 64, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 64);
    gr.addColorStop(0, "#050818"); gr.addColorStop(0.42, "#16224a"); gr.addColorStop(0.5, "#5a5a78"); gr.addColorStop(0.53, "#c07850"); gr.addColorStop(1, "#202430");
    g.fillStyle = gr; g.fillRect(0, 0, 4, 64);
  }), 0xffffff, { unlit: 1, fogAmt: 0.2, double: true }));
  cena.add(ceu);

  return { cena, bus, bon, porta, rodas, postes };
}

export function quadroPonto(Q, t, cam, T0) {
  const u = t - T0; // tempo local
  SH.lightDir.value.set(0.4, -0.6, -0.5).normalize();
  SH.lightColor.value.setRGB(0.22, 0.27, 0.45);
  SH.ambient.value.setRGB(0.16, 0.17, 0.27);
  SH.fogColor.value.setRGB(0.2, 0.22, 0.34); SH.fogNear.value = 6; SH.fogFar.value = 70;

  // ônibus: vem de longe (x = -120) e para em x ≈ -2 (frente perto do abrigo)
  const parar = 4.3;
  let bx;
  if (u < parar) { const k = u / parar; bx = lerp(-130, -4.2, 1 - Math.pow(1 - k, 2.4)); }
  else bx = -4.2;
  // de frente pra +x: o ônibus anda em +x, então gira 180 (frente no -x local)
  Q.bus.rotation.y = Math.PI;
  Q.bus.position.set(bx, 0, -1.55);
  Q.bus.position.y = Math.sin(u * 9) * 0.015 * (u < parar ? 1 : 0.3);
  for (const r of Q.rodas) r.rotation.y = -bx * 2;

  // luzes: poste mais próximo, faróis do ônibus, poste seguinte
  SH.plPos.value[0].set(-14, 7.3, -1.0); SH.plCol.value[0].setRGB(1.0, 0.6, 0.25); SH.plRange.value[0] = 12;
  SH.plPos.value[1].set(10, 7.3, -1.0); SH.plCol.value[1].setRGB(1.0, 0.6, 0.25); SH.plRange.value[1] = 12;
  SH.plPos.value[2].set(bx + 7.5, 1.0, -1.55); SH.plCol.value[2].setRGB(1.0, 0.95, 0.75); SH.plRange.value[2] = 11;
  SH.plPos.value[3].set(-38, 7.3, -1.0); SH.plCol.value[3].setRGB(1.0, 0.6, 0.25); SH.plRange.value[3] = 12;

  // trabalhador: parado olhando a rua, vira para o ônibus, anda até a porta
  const b = Q.bon;
  let p, x = 3.3, z = 1.3, ry = Math.PI * 1.15;
  if (u < 3.4) { p = parado(u, 1); p.py = -0.5 + seg(u, 1.2, 2.0) * 0.3; }
  else {
    const k = clamp((u - 3.6) / 1.8);
    p = andar((u - 3.6) * 1.6, seg(u, 3.5, 3.9));
    ry = lerp(Math.PI * 1.15, Math.PI * 1.5, seg(u, 3.4, 4.0));
    x = lerp(3.3, 1.0, k); z = lerp(1.3, 0.55, k);
  }
  b.position.set(x, 0.15, z); b.rotation.y = ry; aplica(b, p);

  // câmera na calçada, olhando rua abaixo, deslizando
  const k = ease(u / 6);
  cam.fov = 58; cam.updateProjectionMatrix();
  cam.position.set(lerp(7.6, 6.9, k), lerp(1.6, 1.5, k), lerp(0.8, 0.9, k));
  cam.lookAt(lerp(-12, -9, k), lerp(1.8, 1.5, k), lerp(-0.6, -0.2, k));
}
