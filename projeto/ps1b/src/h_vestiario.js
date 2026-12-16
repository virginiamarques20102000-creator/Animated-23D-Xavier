// Vestiário da fábrica, dia 5, fim do turno: armários de aço, banco de madeira, azulejo encardido,
// uma lâmpada nua pendurada no fio, balançando (sombras se mexendo), luz fria azulada da janelinha alta.
import * as THREE from "three";
import { mat, tex, noise, stains, box, boxM, plane, cyl, esfera, lerp, clamp, rng } from "./motor.js";
import { pose, mistura, aplica, olhos, boca, SENTADO, fecharMao } from "./boneco.js";
import { criaZe, papel } from "./h_comum.js";

export function criaVestiario() {
  const cena = new THREE.Scene();
  cena.fog = new THREE.Fog(0x06080a, 3, 9);
  const piso = mat(tex(64, 64, (g) => {
    for (let y = 0; y < 64; y += 8) for (let x = 0; x < 64; x += 8) { const v = 196 + ((x * 7 + y * 13) % 17); g.fillStyle = `rgb(${v},${v},${v - 8})`; g.fillRect(x, y, 8, 8); }
    g.fillStyle = "rgb(70,72,66)"; for (let i = 0; i < 64; i += 8) { g.fillRect(i, 0, 1, 64); g.fillRect(0, i, 64, 1); }
    stains(g, 64, 64, "rgb(60,50,30)", 20, 321, 0.3);
  }, [5, 5]), 0xffffff);
  const verde = mat(tex(32, 32, (g) => { noise(g, 32, 32, [52, 92, 78], 10, 322, 2); stains(g, 32, 32, "rgb(20,30,20)", 10, 323, 0.3); g.fillStyle = "rgba(220,220,200,0.6)"; for (let i = 0; i < 5; i++) g.fillRect(3 + i * 6, 0, 2 + (i % 2), 3 + i % 3); }), 0xffffff);
  const creme = mat(tex(32, 32, (g) => { noise(g, 32, 32, [200, 192, 168], 10, 324, 2); stains(g, 32, 32, "rgb(90,80,50)", 16, 325, 0.3); }), 0xffffff);
  const armario = mat(tex(32, 64, (g) => {
    noise(g, 32, 64, [104, 118, 112], 8, 326, 2);
    g.fillStyle = "rgba(0,0,0,0.5)"; g.fillRect(0, 0, 1, 64); g.fillRect(31, 0, 1, 64);
    g.fillStyle = "rgba(10,12,12,0.85)"; for (let y = 6; y < 18; y += 3) g.fillRect(9, y, 14, 1); for (let y = 46; y < 58; y += 3) g.fillRect(9, y, 14, 1);
    g.fillStyle = "#c8c8b8"; g.fillRect(25, 28, 3, 7); g.fillStyle = "#e8e4d0"; g.fillRect(11, 22, 10, 5);
    stains(g, 32, 64, "rgb(80,50,30)", 8, 327, 0.35);
  }), 0xffffff);
  const madeira = mat(tex(32, 8, (g) => { noise(g, 32, 8, [140, 96, 58], 20, 328); g.fillStyle = "rgba(60,30,10,0.5)"; g.fillRect(0, 3, 32, 1); }), 0xffffff);
  const metal = mat(null, 0x5a5e60);

  const p = plane(6, 6, piso); p.rotation.x = -Math.PI / 2; cena.add(p);
  const te = plane(6, 6, mat(null, 0x8a887e)); te.rotation.x = Math.PI / 2; te.position.y = 2.6; cena.add(te);
  const parede = (w, x, z, ry) => {
    const a = plane(w, 1.2, verde, [w / 1.2, 1]); a.position.set(x, 0.6, z); a.rotation.y = ry; cena.add(a);
    const b = plane(w, 1.4, creme, [w / 1.4, 1]); b.position.set(x, 1.9, z); b.rotation.y = ry; cena.add(b);
  };
  parede(6, 0, -1.4, 0); parede(6, -2.4, 1.6, Math.PI / 2); parede(6, 2.4, 1.6, -Math.PI / 2); parede(6, 0, 3.2, Math.PI);
  // fileira de armários
  for (let i = 0; i < 8; i++) {
    const x = -2.0 + i * 0.5;
    boxM(0.48, 1.9, 0.5, armario, x, 0.95, -1.12, cena, 1);
    const n = document.createElement("canvas");
  }
  // números nas portas
  const num = tex(64, 8, (g) => { g.fillStyle = "#e8e4d0"; g.fillRect(0, 0, 64, 8); g.fillStyle = "#202020"; g.font = "bold 7px monospace"; for (let i = 0; i < 8; i++) g.fillText(String(31 + i), i * 8, 7); });
  for (let i = 0; i < 8; i++) { const t = num.clone(); t.needsUpdate = true; t.repeat.set(1 / 8, 1); t.offset.set(i / 8, 0); box(0.12, 0.06, 0.005, mat(t, 0xffffff), -2.0 + i * 0.5, 1.55, -0.865, cena, false); }
  // porta aberta do armário do Zé com capacete e marmita
  const porta = boxM(0.46, 1.86, 0.02, armario, 0, 0, 0, null, 1); porta.position.set(0.23, 0, 0);
  const dob = new THREE.Group(); dob.position.set(0.25, 0.95, -0.86); dob.rotation.y = -1.9; dob.add(porta); cena.add(dob);
  box(0.44, 1.84, 0.02, mat(null, 0x1a1c1c), 0.5, 0.95, -0.87, cena, false).visible = false;
  esfera(0.13, 10, 6, mat(null, 0xe8c020), 0.5, 1.82, -1.05, cena, [1, 0.75, 1.1]);
  box(0.22, 0.1, 0.14, mat(null, 0x707478), 0.5, 1.2, -1.0, cena);
  // banco
  boxM(2.4, 0.05, 0.36, madeira, 0, 0.45, 0.05, cena, 1);
  for (const x of [-1.0, 1.0]) for (const z of [-0.1, 0.2]) cyl(0.02, 0.02, 0.45, 5, metal, x, 0.22, z, cena);
  // botina e mochila no chão, toalha pendurada
  for (const x of [0.75, 0.88]) boxM(0.1, 0.12, 0.26, mat(null, 0x3a2414), x, 0.06, 0.45, cena).rotation.y = x * 0.6;
  esfera(0.2, 8, 5, mat(null, 0x22304a), -0.7, 0.62, 0.0, cena, [1, 0.8, 0.6]);
  box(0.35, 0.6, 0.02, mat(tex(8, 16, (g) => { noise(g, 8, 16, [170, 60, 50], 20, 330); g.fillStyle = "#e0d0b0"; g.fillRect(0, 12, 8, 2); }), 0xffffff), 1.6, 1.3, -0.84, cena);
  // aviso na parede
  box(0.42, 0.3, 0.01, mat(tex(48, 32, (g) => { g.fillStyle = "#f0ece0"; g.fillRect(0, 0, 48, 32); g.fillStyle = "#c01818"; g.fillRect(0, 0, 48, 8); g.fillStyle = "#fff"; g.font = "bold 7px monospace"; g.fillText("AVISO", 13, 7); g.fillStyle = "#222"; g.font = "5px monospace"; g.fillText("HOLERITE DIA 5", 4, 16); g.fillText("DUVIDAS: RH", 4, 23); g.fillText("SEG 8-9H", 4, 29); }), 0xffffff), -1.6, 2.15, -1.38, cena);
  // janelinha alta (vidro canelado azul)
  box(0.7, 0.3, 0.02, mat(null, 0x000000, { emissive: 0x6080b0, ei: 0.9 }), 1.2, 2.3, -1.39, cena, false);

  // lâmpada nua no fio
  const pend = new THREE.Group(); pend.position.set(0.15, 2.6, 0.15); cena.add(pend);
  cyl(0.004, 0.004, 0.75, 4, mat(null, 0x111111), 0, -0.375, 0, pend);
  cyl(0.022, 0.022, 0.05, 8, mat(null, 0x2a2a2a), 0, -0.77, 0, pend);
  const bulboMat = mat(null, 0x000000, { emissive: 0xffd890, ei: 2.2, solo: 1 });
  esfera(0.04, 8, 6, bulboMat, 0, -0.83, 0, pend, [1, 1.25, 1]);
  const luz = new THREE.PointLight(0xffc880, 4.2, 7, 1.4); luz.position.set(0, -0.86, 0); luz.castShadow = true; luz.shadow.mapSize.set(1536, 1536); luz.shadow.bias = -0.002; luz.shadow.camera.near = 0.05; pend.add(luz);
  const fria = new THREE.SpotLight(0x5a7ab8, 6, 8, 0.6, 0.7, 1.2); fria.position.set(1.2, 2.3, -1.3); fria.target.position.set(0.2, 0.4, 0.6); cena.add(fria, fria.target);
  cena.add(new THREE.HemisphereLight(0x405060, 0x201810, 0.25));

  const bon = criaZe(); bon.position.set(0, 0, 0.05); cena.add(bon);
  const pap = papel(); cena.add(pap);
  const env = new THREE.Mesh(new THREE.BoxGeometry(0.23, 0.003, 0.12), mat(null, 0xc8b078)); env.castShadow = true; cena.add(env);
  return { cena, bon, pap, env, pend, luz, bulboMat };
}

const BASE = pose({ ...SENTADO, cx: 0.18, px: 0.42, beX: -0.75, beZ: 0.18, ceX: -1.25, bdX: -0.75, bdZ: -0.18, cdX: -1.25, meY: -0.6, mdY: 0.6 });
const LER = pose({ ...BASE, cx: 0.12, px: 0.5, beX: -0.95, ceX: -1.45, bdX: -0.95, cdX: -1.45 });
const COLO = pose({ ...SENTADO, cx: 0.22, px: 0.05, beX: -0.45, beZ: 0.2, ceX: -0.6, bdX: -0.45, bdZ: -0.2, cdX: -0.6, meY: -0.6, mdY: 0.6 });
const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _h = new THREE.Vector3();

export function quadroVestiario(V, u) {
  // lâmpada balança (alguém bateu nela) e treme
  V.pend.rotation.z = Math.sin(u * 1.9) * 0.22 * Math.exp(-u * 0.04);
  V.pend.rotation.x = Math.sin(u * 1.3 + 1) * 0.1;
  const fl = Math.sin(u * 97) > 0.985 ? 0.4 : 1;
  V.luz.intensity = 4.2 * fl; V.bulboMat.emissiveIntensity = 2.2 * fl;
  const abre = clamp((u - 0.4) / 1.2), baixa = clamp((u - 6.6) / 0.6);
  const pz = mistura(mistura(BASE, LER, abre), COLO, baixa);
  aplica(V.bon, { ...pz, y: -0.45 + Math.sin(u * 1.4) * 0.004 });
  fecharMao(V.bon, 0.35);
  olhos(V.bon, u > 8.4 ? "arregalado" : u % 3.3 < 0.12 ? "fechado" : "meio");
  boca(V.bon, "fechada");
  // papel entre as mãos, virado para o rosto
  V.bon.updateMatrixWorld(true);
  V.bon.userData.J.palmae.getWorldPosition(_a); V.bon.userData.J.palmad.getWorldPosition(_b); V.bon.userData.J.cab.getWorldPosition(_h);
  const m = _a.clone().add(_b).multiplyScalar(0.5);
  V.pap.position.copy(m).add(new THREE.Vector3(0, 0.1 * (1 - baixa) + 0.02, 0.0));
  V.pap.lookAt(_h.x, _h.y + 0.05, _h.z); V.pap.rotateY(Math.PI); V.pap.rotateY(Math.PI);
  V.pap.scale.set(lerp(0.3, 1, abre), lerp(0.25, 1, abre), 1);
  V.env.visible = abre < 0.15;
  V.env.position.copy(m).add(new THREE.Vector3(0, 0.02, 0)); V.env.rotation.set(0.2, 0, 0);
}
