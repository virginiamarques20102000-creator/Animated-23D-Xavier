// 04:42 — cozinha: azulejo branco encardido, chão de cimento vermelho, filtro de barro, lâmpada fluorescente
// piscando. Ele toma café no copo americano e fica olhando pro nada.
import * as THREE from "three";
import { mat, tex, noise, stains, box, boxM, plane, cyl, esfera, ceu, seg, lerp, ease, clamp, rng } from "./motor.js";
import { criaBoneco, pose, mistura, aplica, olhos, SENTADO } from "./boneco.js";

export function criaCozinha() {
  const cena = new THREE.Scene();
  cena.fog = new THREE.Fog(0x0a0c08, 3, 10);
  const cimento = mat(tex(64, 64, (g) => { noise(g, 64, 64, [168, 82, 50], 18, 40, 2); g.fillStyle = "rgba(60,25,12,0.9)"; for (let i = 0; i < 64; i += 16) { g.fillRect(i, 0, 1, 64); g.fillRect(0, i, 64, 1); } stains(g, 64, 64, "rgb(70,30,15)", 16, 41, 0.3); }, [3, 3]), 0xffffff);
  const azulejo = mat(tex(64, 64, (g) => {
    for (let y = 0; y < 64; y += 16) for (let x = 0; x < 64; x += 16) { const v = ((x + y) / 16) % 2; noise(g, 0, 0, [0, 0, 0], 0); g.fillStyle = v ? "rgb(150,190,150)" : "rgb(228,232,220)"; g.fillRect(x, y, 16, 16); g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(x + 2, y + 2, 5, 1); }
    g.fillStyle = "rgb(110,115,100)"; for (let i = 0; i < 64; i += 16) { g.fillRect(i, 0, 1, 64); g.fillRect(0, i, 64, 1); }
    stains(g, 64, 64, "rgb(90,80,40)", 10, 43, 0.2);
  }), 0xffffff);
  const pintura = mat(tex(32, 32, (g) => { noise(g, 32, 32, [214, 200, 170], 10, 44, 2); stains(g, 32, 32, "rgb(60,50,20)", 12, 45, 0.35); }), 0xffffff);
  const metal = mat(null, 0x8a8a88);

  const p = plane(4, 4, cimento); p.rotation.x = -Math.PI / 2; cena.add(p);
  const te = plane(4, 4, mat(null, 0xa8a49a)); te.rotation.x = Math.PI / 2; te.position.y = 2.5; cena.add(te);
  const parede = (w, x, z, ry) => {
    const a = plane(w, 1.4, azulejo, [w / 0.8, 1.4 / 0.8]); a.position.set(x, 0.7, z); a.rotation.y = ry; cena.add(a);
    const b = plane(w, 1.1, pintura, [w / 1.5, 1]); b.position.set(x, 1.95, z); b.rotation.y = ry; cena.add(b);
  };
  parede(3.4, 0, -1.8, 0); parede(3.6, -1.7, 0, Math.PI / 2); parede(3.6, 1.7, 0, -Math.PI / 2); parede(3.4, 0, 1.8, Math.PI);

  // janela basculante escura no fundo
  box(0.8, 0.6, 0.04, mat(tex(8, 8, (g) => { g.fillStyle = "#0a0608"; g.fillRect(0, 0, 8, 8); g.fillStyle = "#3a1810"; g.fillRect(0, 5, 8, 3); g.fillStyle = "#555"; g.fillRect(0, 2, 8, 1); g.fillRect(0, 5, 8, 1); g.fillRect(4, 0, 1, 8); }), 0xffffff), 0.55, 1.75, -1.79, cena);
  // relógio de parede 4:42
  const rel = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.03, 16), [mat(null, 0x7a1a14), mat(tex(32, 32, (g) => {
    g.fillStyle = "#e8e0c8"; g.fillRect(0, 0, 32, 32); g.fillStyle = "#222";
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; g.fillRect(16 + Math.sin(a) * 13 | 0, 16 - Math.cos(a) * 13 | 0, 1, 1); }
    const lin = (a, l, w) => { for (let k = 0; k < l; k += 0.5) g.fillRect(16 + Math.sin(a) * k - w / 2 | 0, 16 - Math.cos(a) * k - w / 2 | 0, w, w); };
    lin((4 + 42 / 60) / 12 * Math.PI * 2, 7, 2); lin(42 / 60 * Math.PI * 2, 11, 1);
  }), 0xffffff), mat(null, 0x7a1a14)]);
  rel.rotation.x = Math.PI / 2; rel.position.set(-0.75, 1.62, -1.78); cena.add(rel);
  // filtro de barro
  const fb = new THREE.Group(); fb.position.set(-1.1, 0.9, -1.55); cena.add(fb);
  const barro = mat(tex(16, 16, (g) => noise(g, 16, 16, [170, 80, 48], 22, 46)), 0xffffff);
  esfera(0.17, 10, 7, barro, 0, 0.17, 0, fb, [1, 1.15, 1]); esfera(0.15, 10, 6, barro, 0, 0.5, 0, fb, [1, 1.1, 1]);
  cyl(0.02, 0.02, 0.06, 6, metal, 0, 0.12, 0.17, fb).rotation.x = Math.PI / 2;
  boxM(0.6, 0.9, 0.5, mat(tex(16, 16, (g) => noise(g, 16, 16, [200, 196, 180], 12, 47)), 0xffffff), -1.1, 0.45, -1.5, cena, 0.6);
  // geladeira velha
  const gel = mat(tex(16, 32, (g) => { noise(g, 16, 32, [214, 210, 196], 10, 48); stains(g, 16, 32, "rgb(120,90,40)", 8, 49, 0.4); g.fillStyle = "#555"; g.fillRect(0, 10, 16, 1); }), 0xffffff);
  boxM(0.7, 1.7, 0.7, gel, -1.3, 0.85, 0.6, cena, 1.7);
  box(0.04, 0.35, 0.06, metal, -0.93, 1.2, 0.85, cena);
  esfera(0.03, 6, 4, mat(null, 0xd03030), -0.94, 1.45, 0.5, cena); esfera(0.03, 6, 4, mat(null, 0x30a030), -0.94, 1.38, 0.62, cena); // ímãs
  // fogão + pia à direita
  boxM(0.6, 0.85, 0.6, mat(null, 0xe0dccc), 1.35, 0.425, 0.5, cena);
  box(0.62, 0.03, 0.62, mat(null, 0x202020), 1.35, 0.86, 0.5, cena);
  for (const [dx, dz] of [[-0.13, -0.13], [0.13, -0.13], [-0.13, 0.13], [0.13, 0.13]]) cyl(0.06, 0.06, 0.02, 8, mat(null, 0x333333), 1.35 + dx, 0.88, 0.5 + dz, cena);
  const chama = cyl(0.05, 0.065, 0.03, 8, mat(null, 0x000000, { emissive: 0x3070ff, ei: 1.5 }), 1.22, 0.9, 0.37, cena);
  // chaleira
  const chal = mat(null, 0x9a9aa0); esfera(0.1, 9, 6, chal, 1.22, 0.98, 0.37, cena, [1, 0.8, 1]);
  boxM(0.6, 0.85, 0.9, mat(null, 0xd8d4c4), 1.35, 0.425, -0.95, cena);
  box(0.4, 0.05, 0.5, mat(null, 0x8a8a8a), 1.35, 0.86, -0.95, cena);
  for (let i = 0; i < 4; i++) cyl(0.1, 0.1, 0.015, 10, mat(null, 0xe0e0e0), 1.3 + (i % 2) * 0.06, 0.9 + i * 0.02, -0.95 + i * 0.03, cena); // pratos

  // mesa com toalha xadrez de plástico
  const toalha = mat(tex(32, 32, (g) => { g.fillStyle = "#e8e0d8"; g.fillRect(0, 0, 32, 32); g.fillStyle = "rgba(170,20,20,0.75)"; for (let i = 0; i < 32; i += 8) { g.fillRect(i, 0, 4, 32); g.fillRect(0, i, 32, 4); } stains(g, 32, 32, "rgb(80,40,10)", 6, 50, 0.4); }, [2, 2]), 0xffffff);
  const mesa = new THREE.Group(); mesa.position.set(0, 0, -0.45); cena.add(mesa);
  box(0.95, 0.03, 0.75, toalha, 0, 0.76, 0, mesa);
  const tl = new THREE.Mesh(new THREE.BoxGeometry(0.97, 0.12, 0.77), toalha); tl.position.y = 0.7; mesa.add(tl);
  for (const [x, z] of [[-0.42, -0.32], [0.42, -0.32], [-0.42, 0.32], [0.42, 0.32]]) cyl(0.02, 0.02, 0.74, 6, metal, x, 0.37, z, mesa);
  // garrafa térmica, pão, açucareiro
  const gt = new THREE.Group(); gt.position.set(-0.33, 0.775, -0.05); mesa.add(gt);
  cyl(0.065, 0.07, 0.28, 10, mat(null, 0xd8302a), 0, 0.14, 0, gt); cyl(0.05, 0.065, 0.06, 10, mat(null, 0xe0e0e0), 0, 0.31, 0, gt);
  esfera(0.03, 6, 4, mat(null, 0x111111), 0, 0.36, 0, gt);
  esfera(0.11, 8, 5, mat(null, 0xe8e8e0), 0.28, 0.79, 0.12, mesa, [1, 0.12, 1]);
  const pao = new THREE.Mesh(new THREE.CapsuleGeometry(0.035, 0.08, 2, 7), mat(tex(8, 8, (g) => { noise(g, 8, 8, [200, 140, 70], 30, 51); g.fillStyle = "#f0d8a0"; g.fillRect(2, 0, 2, 8); }), 0xffffff));
  pao.rotation.z = Math.PI / 2; pao.position.set(0.28, 0.825, 0.12); pao.castShadow = true; mesa.add(pao);
  cyl(0.045, 0.045, 0.09, 8, mat(null, 0x3a8a6a), 0.05, 0.82, -0.22, mesa);
  // cadeira
  const cad = new THREE.Group(); cad.position.set(0, 0, -1.15); cena.add(cad);
  box(0.42, 0.04, 0.42, mat(null, 0x2a5a9a), 0, 0.45, 0, cad);
  for (const [x, z] of [[-0.18, -0.18], [0.18, -0.18], [-0.18, 0.18], [0.18, 0.18]]) cyl(0.015, 0.015, 0.45, 5, metal, x, 0.22, z, cad);
  box(0.42, 0.35, 0.03, mat(null, 0x2a5a9a), 0, 0.75, -0.2, cad);

  // copo americano com café (anda com a mão)
  const copo = new THREE.Group(); cena.add(copo);
  const vidro = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.03, 0.095, 12, 1, true), mat(null, 0xd8e8e0, { transp: true, opacity: 0.45, double: true }));
  vidro.position.y = 0.0475; copo.add(vidro);
  const cafe = cyl(0.032, 0.029, 0.07, 12, mat(null, 0x1a0c06), 0, 0.036, 0, copo);
  // vapor
  const vap = [];
  const vm = mat(null, 0xe8e0d0, { basic: true, transp: true, opacity: 0.25, double: true });
  for (let i = 0; i < 7; i++) { const v = new THREE.Mesh(new THREE.IcosahedronGeometry(0.025, 0), vm.clone()); cena.add(v); vap.push(v); }

  // lâmpada fluorescente
  // luminária pendente cônica (como na referência)
  cyl(0.006, 0.006, 0.55, 4, mat(null, 0x222222), 0, 2.22, -0.45, cena);
  const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.26, 0.2, 10, 1, true), mat(null, 0xd8d4c8, { double: true })); cup.position.set(0, 1.86, -0.45); cena.add(cup);
  const tuboMat = mat(null, 0x000000, { emissive: 0xfff0c0, ei: 1.6, solo: 1 });
  const tubo = new THREE.Mesh(new THREE.SphereGeometry(0.07, 8, 6), tuboMat); tubo.position.set(0, 1.78, -0.45); cena.add(tubo);
  const luz = new THREE.PointLight(0xffd8a0, 10, 7, 1.3); luz.position.set(0, 1.7, -0.45); luz.castShadow = true; luz.shadow.mapSize.set(1024, 1024); luz.shadow.bias = -0.002; cena.add(luz);
  const hemi = new THREE.HemisphereLight(0xffe0c0, 0x402010, 0.55); cena.add(hemi);
  // armários de parede creme com puxador
  const arm = mat(tex(16, 16, (g) => { noise(g, 16, 16, [222, 210, 180], 8, 52); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, 0, 16, 1); g.fillRect(0, 0, 1, 16); }), 0xffffff);
  for (const x of [-0.95, -0.25]) { boxM(0.68, 0.6, 0.32, arm, x, 2.05, -1.63, cena, 0.7); box(0.25, 0.02, 0.03, mat(null, 0x707070), x, 1.82, -1.46, cena); }
  // micro-ondas
  boxM(0.45, 0.28, 0.32, mat(null, 0xe0e0dc), 1.3, 1.02, -0.6, cena); box(0.28, 0.2, 0.01, mat(null, 0x101010, { emissive: 0x103010, ei: 0.4 }), 1.13, 1.02, -0.6, cena).rotation.y = -Math.PI / 2;
  // vaso de planta na janela
  cyl(0.06, 0.045, 0.1, 8, mat(null, 0xb05a30), 0.55, 1.5, -1.7, cena);
  for (let i = 0; i < 6; i++) { const f = esfera(0.05, 5, 3, mat(null, 0x3a8a30), 0.55 + Math.sin(i) * 0.05, 1.6 + (i % 3) * 0.03, -1.7 + Math.cos(i) * 0.04, cena, [0.5, 1.2, 0.3]); f.rotation.z = i; }

  const bon = criaBoneco({ camisa: 0x3a4a6a, calca: 0x2a3040, mangaLonga: true, seed: 4, bigode: true, idade: 1 });
  bon.position.set(0, 0, -1.12); cena.add(bon);
  return { cena, bon, copo, vap, tuboMat, luz, chama, hemi };
}

const BASE = { ...SENTADO, cx: 0.12, px: 0.1, beX: -0.85, beZ: 0.08, beY: -0.2, ceX: -0.9, bdX: -0.95, bdZ: -0.05, cdX: -0.75 };
const MESA = pose(BASE);
const BEBE = pose({ ...BASE, px: -0.12, cx: 0.05, bdX: -1.45, bdZ: 0.3, bdY: 0.35, cdX: -2.3 });
const OLHAR = pose({ ...BASE, px: 0.02, cx: 0.06, py: 0.04 });

function pisca(t) {
  // fluorescente: quase sempre acesa, com engasgos
  const k = Math.floor(t * 30);
  const r = Math.sin(k * 12.9898) * 43758.5453 % 1;
  let v = 1;
  if ((t > 0.4 && t < 0.55) || (t > 5.6 && t < 5.75) || (t > 7.1 && t < 7.5)) v = Math.abs(r) > 0.5 ? 0.15 : 1;
  return v * (0.93 + 0.07 * Math.sin(t * 120));
}

export function quadroCozinha(C, u, cam) {
  const pv = pisca(u);
  C.tuboMat.emissiveIntensity = 1.2 * pv; C.luz.intensity = 3.2 * pv; C.hemi.intensity = 0.25 + 0.2 * pv;
  C.chama.scale.y = 1 + Math.sin(u * 40) * 0.2;
  let p;
  if (u < 1.6) p = MESA;
  else if (u < 3.4) p = mistura(MESA, BEBE, seg(u, 1.6, 2.4));
  else if (u < 4.6) p = mistura(BEBE, MESA, seg(u, 3.4, 4.3));
  else p = mistura(MESA, OLHAR, seg(u, 4.6, 5.6));
  p = { ...p, y: p.y + Math.sin(u * 1.5) * 0.004, cx: p.cx + Math.sin(u * 1.5) * 0.01 };
  aplica(C.bon, p);
  olhos(C.bon, u < 2.6 ? (u > 1.2 && u < 1.35 ? "fechado" : "meio") : u < 3.4 ? "fechado" : u < 5.4 ? "meio" : "vidrado");
  // copo segue a mão direita
  C.bon.updateMatrixWorld(true);
  const m = C.bon.userData.J.maod; const w = new THREE.Vector3(0, -0.06, 0.035); m.localToWorld(w);
  const beber = seg(u, 2.0, 2.6) * (1 - seg(u, 3.3, 3.9));
  C.copo.position.copy(w).add(new THREE.Vector3(0.02, -0.05 + 0.02 * seg(u, 1.6, 2.2) * (1 - seg(u, 3.6, 4.3)), 0.11 * seg(u, 1.6, 2.2) * (1 - seg(u, 3.6, 4.3)) + 0.02));
  C.copo.rotation.set(-0.9 * beber, 0, 0);
  if (u < 1.6 || u > 4.3) C.copo.position.y = Math.max(C.copo.position.y, 0.775);
  window.__copo = C.copo.position.toArray().map((v) => v.toFixed(2)).join(","); window.__mao = w.toArray().map((v) => v.toFixed(2)).join(",");
  C.vap.forEach((v, i) => {
    const f = ((u * 0.35 + i / C.vap.length) % 1);
    v.position.set(C.copo.position.x + Math.sin(u * 2 + i * 1.7) * 0.03 * f, C.copo.position.y + 0.1 + f * 0.35, C.copo.position.z + Math.cos(u * 1.3 + i) * 0.02);
    v.scale.setScalar(0.6 + f * 1.8); v.material.opacity = 0.22 * (1 - f) * (1 - beber);
  });

  cam.fov = 58; cam.updateProjectionMatrix();
  const k = ease(u / 8);
  cam.position.set(lerp(0.55, 0.18, k), lerp(1.35, 1.32, k), lerp(1.3, 0.05, k));
  cam.lookAt(lerp(0.0, 0.0, k), lerp(1.05, 1.38, k), lerp(-1.0, -1.05, k));
}
