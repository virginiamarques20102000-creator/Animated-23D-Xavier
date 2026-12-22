// Filme de TESTE do corpo low poly: 3 corpos fazendo T-pose, andar, dancinha, susto, sentar, agachar, correr.
// __seek(t): t em [0, DUR) vista 3/4; +100 frente; +200 lado; +300 close no corpo 0; +400 corpo 1; +500 corpo 2; +600 de costas
import * as THREE from "three";
import { W, H, textoPixel, mat } from "../../ps1b/src/motor.js";
import { criaCorpo, tpose, fecharMao } from "./corpo.js";
import { expressao } from "../rosto/rostolowpoly.js";
import { carregaAnimacoes, poseSeq, aplicaPose } from "../anim/anima.js";

const RW = W / 2, RH = H / 2;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true;
const cena = new THREE.Scene(); cena.background = new THREE.Color(0x3a3a40);
cena.add(new THREE.HemisphereLight(0xfff6ee, 0x504840, 1.5));
const sol = new THREE.DirectionalLight(0xfff0e0, 2.0); sol.position.set(2, 5, 4); sol.castShadow = true; sol.shadow.mapSize.set(1024, 1024);
Object.assign(sol.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); cena.add(sol);
const chao = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), mat(null, 0x555560)); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
const grade = new THREE.GridHelper(30, 60, 0x222226, 0x6a6a72); grade.position.y = 0.002; cena.add(grade);

const C = [
  criaCorpo({ pele: [176, 118, 84], regata: true, camisa: 0xe8e2d4, calca: 0x3a5a7a, bermuda: true, chinelo: 0x2a6ad0, barriga: 1, largura: 1.12, seed: 21,
    rosto: { penteado: "calvo", bigode: "bigodao", barba: 0.6, idade: 1, cabelo: [70, 60, 55], seed: 21, nariz: 1.2 } }),
  criaCorpo({ pele: [140, 92, 64], vestido: 0x2a58a8, estampa: "florida", feminino: true, barriga: 0.3, sapato: 0x8a2030, altura: 0.93, seed: 22,
    rosto: { penteado: "cuia", coque: true, cabelo: [90, 86, 84], batom: "rgba(170,30,60,1)", cilios: true, barba: 0, idade: 1, seed: 22 } }),
  criaCorpo({ pele: [214, 170, 132], camisa: 0xc03030, calca: 0x34507a, sapato: 0x30303a, tenis: true, magro: 1, altura: 0.98, seed: 23,
    rosto: { penteado: "topete", barba: 0.2, cabelo: [30, 22, 18], seed: 23 } }),
];
const XS = [-1.15, 0, 1.15];
C.forEach((b, i) => { b.position.x = XS[i]; cena.add(b); });
// cadeiras (só pra sentar)
const cad = []; for (const x of XS) { const g = new THREE.Group(); const m = mat(null, 0x8a5a30); const s = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.05, 0.42), m); s.position.y = 0.46; g.add(s); const e = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.5, 0.04), m); e.position.set(0, 0.72, -0.2); g.add(e);
  for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.46, 0.04), m); p.position.set(a * 0.2, 0.23, b * 0.18); g.add(p); }
  g.position.set(x, 0, -0.12); g.visible = false; cena.add(g); cad.push(g); }

await carregaAnimacoes({ so: ["ual", "kk_sim", "kk_mov", "gsk"] });
const SEG = 2.4;
const PARTES = [
  ["T-POSE", null, "neutro"], ["ANDAR", "ual:Walk_Loop", "neutro"], ["DANCINHA", "ual:Dance_Loop", "riso"], ["SUSTO", "mao:susto", "choque"],
  ["SENTAR", "sentar", "neutro"], ["AGACHAR / PEIDAR", "gsk:crouch-loop", "fazendo_forca"], ["CORRER DESESPERADO", "mao:correr_desesperado", "choque"],
];
const DUR = PARTES.length * SEG;
const cam = new THREE.PerspectiveCamera(35, RW / RH, 0.05, 100);
const ov = document.getElementById("ov").getContext("2d");
const _v = new THREE.Vector3();
window.__seek = async (tt) => {
  const vista = Math.floor(tt / 100), t = tt - vista * 100;
  const i = Math.min(PARTES.length - 1, Math.floor(t / SEG)), u = t - i * SEG; const [nome, clipe, ex] = PARTES[i];
  cad.forEach((c) => (c.visible = nome === "SENTAR"));
  C.forEach((b, k) => {
    if (!clipe) tpose(b);
    else if (clipe === "sentar") { aplicaPose(b, poseSeq([["ual:Sitting_Idle_Loop", 0]], u)); b.updateMatrixWorld(true); const J = b.userData.J; J.quadril.getWorldPosition(_v); cad[k].scale.y = Math.max(0.3, (_v.y - 0.1) / 0.485); }
    else aplicaPose(b, poseSeq([[clipe, 0, { desde: k * 0.13 }]], u), { giro: 0.5 });
    if (clipe) fecharMao(b, 0.35);
    expressao(b, ex, t + k);
  });
  let alvo = new THREE.Vector3(0, 0.9, 0), dist = 7.4, ang = 0.55, alt = 1.25;
  if (vista === 1) ang = 0; if (vista === 2) ang = Math.PI / 2; if (vista === 6) ang = Math.PI + 0.4;
  if (vista >= 3 && vista <= 5) { alvo.set(XS[vista - 3], 0.95, 0); dist = 3.6; ang = 0.45; alt = 1.1; }
  cam.position.set(alvo.x + Math.sin(ang) * dist, alt, alvo.z + Math.cos(ang) * dist); cam.lookAt(alvo);
  r.render(cena, cam);
  ov.clearRect(0, 0, W, H);
  textoPixel(ov, nome, W / 2, 110, 12, 5, "#ffe030");
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
