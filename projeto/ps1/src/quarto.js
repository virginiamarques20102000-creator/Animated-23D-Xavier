// Plano 1: quarto às 04:30. Escuro, luz azul da rua pela janela com grade, celular tocando no criado-mudo.
import * as THREE from "three";
import { mat, matSolo, tex, noise, stains, box, boxM, plane, cyl, SH, seg, lerp, ease, clamp } from "./motor.js";
import { criaBoneco, pose, mistura, aplica } from "./boneco.js";

export function criaQuarto() {
  const cena = new THREE.Scene();
  const piso = mat(tex(32, 32, (g) => {
    noise(g, 32, 32, [120, 84, 52], 26, 11);
    g.fillStyle = "rgba(40,22,10,0.8)"; for (let y = 0; y < 32; y += 8) g.fillRect(0, y, 32, 1);
    g.fillRect(12, 0, 1, 8); g.fillRect(27, 8, 1, 8); g.fillRect(5, 16, 1, 8); g.fillRect(20, 24, 1, 8);
  }), 0xffffff);
  const parede = mat(tex(32, 32, (g) => {
    noise(g, 32, 32, [168, 182, 150], 14, 12, 2);
    stains(g, 32, 32, "rgb(70,80,50)", 10, 13, 0.3);
  }), 0xffffff);
  const teto = mat(tex(16, 16, (g) => noise(g, 16, 16, [190, 188, 178], 10, 14)), 0xffffff);
  const madeira = mat(tex(16, 32, (g) => {
    noise(g, 16, 32, [110, 70, 40], 22, 15);
    g.fillStyle = "rgba(50,25,10,0.5)"; for (let x = 0; x < 16; x += 4) g.fillRect(x, 0, 1, 32);
  }), 0xffffff);
  const lencol = mat(tex(16, 16, (g) => {
    noise(g, 16, 16, [70, 96, 150], 18, 16);
    g.fillStyle = "rgb(200,190,120)"; for (let y = 2; y < 16; y += 6) for (let x = 1; x < 16; x += 5) g.fillRect(x, y, 2, 2);
  }, [2, 2]), 0xffffff);
  const colchao = mat(tex(8, 8, (g) => noise(g, 8, 8, [210, 205, 195], 18, 17)), 0xffffff);
  const metal = mat(null, 0x3a3d42);

  // sala: 4 x 3.6, pé direito 2.6
  const p = plane(5, 5, piso, 6, [2.5, 2.5]); p.rotation.x = -Math.PI / 2; cena.add(p);
  const t = plane(5, 5, teto, 4, [3, 3]); t.rotation.x = Math.PI / 2; t.position.y = 2.6; cena.add(t);
  // paredes (planos virados para dentro)
  const pa = (w, x, z, ry) => { const m = plane(w, 2.6, parede, 6, [w / 1.2, 2]); m.position.set(x, 1.3, z); m.rotation.y = ry; cena.add(m); return m; };
  pa(5, 0, -2.5, 0); pa(5, -2.5, 0, Math.PI / 2); pa(5, 0, 2.5, Math.PI);
  // parede da direita com janela (x = 2.5): monta em pedaços
  const pd = (w, h, z, y) => { const m = plane(w, h, parede, 3, [w / 1.2, h / 1.3]); m.position.set(2.5, y, z); m.rotation.y = -Math.PI / 2; cena.add(m); };
  pd(1.6, 2.6, -1.7, 1.3); pd(2.2, 2.6, 1.4, 1.3); pd(1.2, 1.0, -0.3, 0.5); pd(1.2, 0.6, -0.3, 2.3);
  // vista da rua pela janela: céu azul escuro e um poste
  const ceu = plane(6, 4, mat(tex(8, 32, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 32); gr.addColorStop(0, "#0a1230"); gr.addColorStop(1, "#2a3c6a");
    g.fillStyle = gr; g.fillRect(0, 0, 8, 32);
    g.fillStyle = "#dfe6ff"; g.fillRect(2, 5, 1, 1); g.fillRect(6, 9, 1, 1);
  }), 0xffffff, { unlit: 1, fogAmt: 0 }));
  ceu.position.set(5, 1.6, -0.3); ceu.rotation.y = -Math.PI / 2; cena.add(ceu);
  box(0.4, 3, 3, mat(null, 0x1a1c26, { fogAmt: 0 }), 4.2, 0.2, -0.3, cena); // muro do vizinho
  // grade da janela
  for (let i = 0; i < 5; i++) box(0.03, 1.0, 0.03, metal, 2.52, 1.5, -0.8 + i * 0.25, cena);
  for (let i = 0; i < 3; i++) box(0.03, 0.03, 1.2, metal, 2.52, 1.0 + i * 0.5, -0.3, cena);
  // cortina fina
  const cortina = mat(tex(8, 8, (g) => { noise(g, 8, 8, [150, 60, 60], 20, 18); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, 0, 1, 8); g.fillRect(4, 0, 1, 8); }, [3, 1]), 0xffffff, { double: true });
  const ct = plane(0.5, 1.9, cortina, 2); ct.position.set(2.42, 1.55, -1.05); ct.rotation.y = -Math.PI / 2; cena.add(ct);

  // cama encostada na parede do fundo, cabeceira em z = -2.4, ao longo de z
  const cama = new THREE.Group(); cama.position.set(0.9, 0, -1.25); cena.add(cama);
  boxM(1.0, 0.35, 2.0, madeira, 0, 0.175, 0, cama);
  box(1.04, 0.8, 0.08, madeira, 0, 0.4, -1.04, cama);
  box(0.96, 0.16, 1.94, colchao, 0, 0.43, 0, cama);
  box(0.55, 0.12, 0.32, mat(null, 0xd8d0c8), 0, 0.56, -0.78, cama); // travesseiro
  const coberta = box(0.98, 0.3, 1.22, lencol, 0, 0.64, 0.4, cama);
  coberta.rotation.z = 0.02;

  // criado-mudo + celular
  const cm = new THREE.Group(); cm.position.set(-0.05, 0, -2.1); cena.add(cm);
  boxM(0.45, 0.55, 0.4, madeira, 0, 0.275, 0, cm);
  box(0.4, 0.02, 0.36, mat(null, 0x6e4a2c), 0, 0.56, 0, cm);
  box(0.12, 0.25, 0.12, mat(null, 0x6a8a3a), 0.12, 0.68, -0.08, cm); // copo de plástico
  const tela = matSolo(null, 0xbfe0ff, { emissive: 1, unlit: 1 });
  const cel = box(0.08, 0.015, 0.16, mat(null, 0x111111), -0.06, 0.575, 0.04, cm);
  const celTela = box(0.07, 0.004, 0.14, tela, -0.06, 0.585, 0.04, cm);

  // guarda-roupa à esquerda
  boxM(0.6, 2.0, 1.4, madeira, -2.15, 1.0, -0.8, cena);
  box(0.02, 1.8, 0.02, mat(null, 0x22160c), -1.84, 1.0, -0.8, cena);
  box(0.04, 0.12, 0.04, metal, -1.83, 1.05, -0.7, cena); box(0.04, 0.12, 0.04, metal, -1.83, 1.05, -0.9, cena);
  // ventilador de pé
  const vent = new THREE.Group(); vent.position.set(-1.3, 0, 0.6); cena.add(vent);
  cyl(0.2, 0.22, 0.05, 8, mat(null, 0x2a2a2e), 0, 0.03, 0, vent);
  cyl(0.02, 0.02, 1.1, 5, mat(null, 0x9a9a9a), 0, 0.6, 0, vent);
  const motor = cyl(0.09, 0.09, 0.15, 8, mat(null, 0x2a2a2e), 0, 1.2, 0, vent); motor.rotation.x = Math.PI / 2;
  const grade = new THREE.Mesh(new THREE.TorusGeometry(0.25, 0.012, 3, 12), mat(null, 0xcfcfcf)); grade.position.set(0, 1.2, 0.12); vent.add(grade);
  const helice = new THREE.Group(); helice.position.set(0, 1.2, 0.1); vent.add(helice);
  for (let i = 0; i < 3; i++) { const h = box(0.08, 0.22, 0.01, mat(null, 0x4a90c0), 0, 0.11, 0, null); const gp = new THREE.Group(); gp.rotation.z = i * 2.094; gp.add(h); helice.add(gp); }
  vent.rotation.y = 0.6;
  // cadeira com roupa jogada
  const cad = new THREE.Group(); cad.position.set(-0.6, 0, 1.6); cad.rotation.y = 2.6; cena.add(cad);
  box(0.42, 0.04, 0.42, mat(null, 0xb8302a), 0, 0.45, 0, cad);
  for (const [x, z] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) box(0.03, 0.45, 0.03, metal, x, 0.22, z, cad);
  box(0.42, 0.4, 0.03, mat(null, 0xb8302a), 0, 0.68, -0.2, cad);
  box(0.4, 0.06, 0.3, mat(null, 0x6a7a4a), 0, 0.5, 0.02, cad).rotation.z = 0.2; // calça jogada
  box(0.3, 0.3, 0.05, mat(null, 0xe0e0e0), 0.05, 0.72, -0.17, cad).rotation.z = -0.15; // camiseta pendurada
  // calendário e tomada com fio
  box(0.3, 0.42, 0.01, mat(tex(8, 12, (g) => { g.fillStyle = "#eee"; g.fillRect(0, 0, 8, 12); g.fillStyle = "#c02020"; g.fillRect(0, 0, 8, 3); g.fillStyle = "#555"; for (let y = 5; y < 12; y += 2) for (let x = 1; x < 8; x += 2) g.fillRect(x, y, 1, 1); }), 0xffffff), -0.9, 1.7, -2.49, cena);
  // chinelos
  box(0.1, 0.02, 0.25, mat(null, 0x2050b0), 0.25, 0.01, 0.2, cena).rotation.y = 0.3;
  box(0.1, 0.02, 0.25, mat(null, 0x2050b0), 0.4, 0.01, 0.35, cena).rotation.y = -0.2;

  // o trabalhador
  const bon = criaBoneco({ camisa: 0xd8d8d0, calca: 0x2a3550, mangaLonga: false, seed: 4 });
  bon.position.set(0.9, 0.62 - 0.95, -1.15); cena.add(bon);
  for (const m of [bon.userData.J.joelhoe, bon.userData.J.joelhod]) m.children[1].visible = false; // pés escondidos na coberta

  return { cena, bon, tela, helice, cel };
}

// poses do plano
const DEITADO = pose({ qx: -Math.PI / 2, px: 0.15, beZ: 0.15, bdZ: -0.15, ceX: -0.2, cdX: -0.2 });
const ALCANCA = pose({ qx: -Math.PI / 2, px: -0.1, py: 0.5, cy: 0.2, beZ: 0.15, ceX: -0.2, bdX: -0.3, bdZ: -1.3, cdX: -0.3 });
const SENTADO = pose({ qx: -0.1, cx: 0.15, px: 0.35, peX: -Math.PI / 2 + 0.1, pdX: -Math.PI / 2 + 0.1, beX: -0.2, beZ: 0.15, ceX: -0.6, bdX: -0.2, bdZ: -0.15, cdX: -0.6 });
const MAOROSTO = pose({ qx: -0.15, cx: 0.25, px: 0.4, py: 0.1, peX: -Math.PI / 2 + 0.1, pdX: -Math.PI / 2 + 0.1, beX: -0.3, beZ: 0.12, ceX: -0.7, bdX: -1.05, bdZ: 0.22, cdX: -2.05 });

export function quadroQuarto(Q, t, cam) {
  // luz: azul da janela + celular
  SH.lightDir.value.set(-1, -0.5, 0.15).normalize();
  SH.lightColor.value.setRGB(0.22, 0.28, 0.5);
  SH.ambient.value.setRGB(0.1, 0.1, 0.17);
  SH.fogColor.value.setRGB(0.02, 0.02, 0.05); SH.fogNear.value = 2; SH.fogFar.value = 9;
  const tocando = t < 2.6;
  const pisca = tocando ? (Math.floor(t * 4) % 2 ? 1 : 0.55) : clamp(1 - (t - 2.6) * 0.6, 0.15, 1);
  Q.tela.uniforms.emissive.value = pisca;
  // pontos de luz: celular, janela (rua), luz âmbar
  SH.plPos.value[0].set(0.85, 0.75, -2.0); SH.plCol.value[0].setRGB(0.5 * pisca, 0.65 * pisca, 0.9 * pisca); SH.plRange.value[0] = 2.4;
  SH.plPos.value[1].set(2.2, 1.6, -0.3); SH.plCol.value[1].setRGB(0.35, 0.42, 0.7); SH.plRange.value[1] = 3.2;
  SH.plPos.value[2].set(0, -999, 0); SH.plPos.value[3].set(0, -999, 0);
  Q.cel.position.y = 0.575 + (tocando ? Math.sin(t * 60) * 0.003 : 0);
  Q.helice.rotation.z = t * 25;

  let p;
  if (t < 1.6) p = mistura(DEITADO, DEITADO, 0);
  else if (t < 2.6) p = mistura(DEITADO, ALCANCA, seg(t, 1.6, 2.3));
  else if (t < 3.2) p = mistura(ALCANCA, DEITADO, seg(t, 2.6, 3.2));
  else if (t < 4.4) p = mistura(DEITADO, SENTADO, seg(t, 3.3, 4.4));
  else p = mistura(SENTADO, MAOROSTO, seg(t, 4.5, 5.2));
  p.y += Math.sin(t * 1.6) * 0.004;
  aplica(Q.bon, p);

  // câmera: começa baixa no pé da cama e sobe/avança devagar
  const k = ease(t / 5.6);
  cam.fov = 62; cam.updateProjectionMatrix();
  cam.position.set(lerp(2.15, 2.3, k), lerp(1.7, 1.6, k), lerp(0.1, 0.05, k));
  cam.lookAt(lerp(0.55, 0.8, k), lerp(0.55, 1.05, k), lerp(-1.75, -1.2, k));
}
