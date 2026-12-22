// TESTE v2 do corpo: proporção do braço, cotovelo 90/150, braço erguido, copo, comemorar, sentar, ajoelhar, força.
// __seek(t): vista = floor(t/100): 0 = 3/4 aberto, 1 = frente, 3/4/5 = close de cada corpo (3/4), 6 = close de lado
import * as THREE from "three";
import { W, H, textoPixel, mat } from "../../ps1b/src/motor.js";
import { criaCorpo, tpose, fecharMao, segura } from "./corpo.js";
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

const C = [   // os mesmos do filme da manga
  criaCorpo({ pele: [204, 150, 104], regata: true, camisa: 0xf2ede0, calca: 0x3a5a8a, bermuda: true, chinelo: 0x2a9a3a, barriga: 1, largura: 1.12, seed: 67,
    rosto: { pele: [214, 158, 104], cabelo: [235, 185, 60], sobrancelhaCor: [150, 130, 110], penteado: "calvo", bigode: "bigodao", barba: 0.35, idade: 1, iris: [90, 64, 30], seed: 67, nariz: 1.2, orelhudo: true, olheira: 0.7 } }),
  criaCorpo({ pele: [222, 176, 146], feminino: true, vestido: 0x8ab8d8, estampa: "florida", chinelo: 0xd04a6a, barriga: 0.35, altura: 0.86, seed: 88,
    rosto: { pele: [222, 172, 140], cabelo: [222, 222, 228], penteado: "cuia", coque: true, oculos: "redondo", oculosCor: 0x3a2a20, barba: 0, batom: "rgba(190,70,90,1)", idade: 1, iris: [70, 50, 40], seed: 88, largura: 0.96, olheira: 0.8 } }),
  criaCorpo({ pele: [214, 170, 132], camisa: 0xc03030, calca: 0x34507a, sapato: 0x30303a, tenis: true, magro: 1, altura: 0.98, seed: 23,
    rosto: { penteado: "topete", barba: 0.2, cabelo: [30, 22, 18], seed: 23 } }),
];
const XS = [-1.15, 0, 1.15];
C.forEach((b, i) => { b.position.x = XS[i]; cena.add(b); });
const copos = C.map(() => { const c = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.03, 0.1, 8), new THREE.MeshLambertMaterial({ color: 0xe8f4ff, transparent: true, opacity: 0.7 })); c.visible = false; cena.add(c); return c; });
const cad = []; for (const x of XS) { const g = new THREE.Group(); const m = mat(null, 0x8a5a30); const s = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.05, 0.42), m); s.position.y = 0.46; g.add(s); const e = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.5, 0.04), m); e.position.set(0, 0.72, -0.2); g.add(e);
  for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.46, 0.04), m); p.position.set(a * 0.2, 0.23, b * 0.18); g.add(p); }
  g.position.set(x, 0, -0.12); g.visible = false; cena.add(g); cad.push(g); }

await carregaAnimacoes({ so: ["ual", "kk_sim", "kk_mov", "gsk", "kk_geral"] });
const SEG = 2;
const PARTES = [
  ["T-POSE", "tpose", "neutro"], ["PARADO", "ual:Idle_Loop", "neutro"], ["COTOVELO 90", "c90", "desconfiado"], ["COTOVELO 150 + COPO", "c150", "fazendo_forca"],
  ["BRAÇOS ERGUIDOS", "erguido", "choque"], ["COMEMORAR", "kk:Cheering", "riso"], ["DANCINHA", "ual:Dance_Loop", "riso"], ["SUSTO", "mao:susto", "choque"],
  ["SENTAR", "sentar", "neutro"], ["AJOELHAR", "ual:Fixing_Kneeling", "dor_de_barriga"], ["FAZENDO FORÇA", "mao:fazer_forca", "fazendo_forca"],
];
const DUR = PARTES.length * SEG;
const cam = new THREE.PerspectiveCamera(35, RW / RH, 0.05, 100);
const ov = document.getElementById("ov").getContext("2d");
const _v = new THREE.Vector3();
window.__seek = async (tt) => {
  const vista = Math.floor(tt / 100), t = tt - vista * 100;
  const i = Math.min(PARTES.length - 1, Math.floor(t / SEG)), u = t - i * SEG; const [nome, clipe, ex] = PARTES[i];
  cad.forEach((c) => (c.visible = clipe === "sentar" || clipe === "mao:fazer_forca"));
  C.forEach((b, k) => {
    const J = b.userData.J; copos[k].visible = false;
    if (clipe === "tpose") tpose(b);
    else if (["c90", "c150", "erguido"].includes(clipe)) {
      aplicaPose(b, poseSeq([["ual:Idle_Loop", 0]], u));
      if (clipe === "c90") { J.ombrod.rotation.set(-0.3, 0, -0.15); J.cotd.rotation.set(-1.57, 0, 0); J.ombroe.rotation.set(0, 0, 0.9); J.cote.rotation.set(-1.57, 0, 0); }
      if (clipe === "c150") { J.ombrod.rotation.set(-1.25, 0, -0.35); J.cotd.rotation.set(-2.6, 0, 0); J.ombroe.rotation.set(-0.2, 0, 0.2); J.cote.rotation.set(-2.6, 0, 0); }
      if (clipe === "erguido") { J.ombrod.rotation.set(-2.9, 0, -0.35); J.cotd.rotation.set(-0.3, 0, 0); J.ombroe.rotation.set(-0.2, 0, 2.9); J.cote.rotation.set(0, 0, 0); }
    } else if (clipe === "sentar") { aplicaPose(b, poseSeq([["ual:Sitting_Idle_Loop", 0]], u)); }
    else aplicaPose(b, poseSeq([[clipe, 0, { desde: k * 0.13 }]], u), { giro: 0.5 });
    if (clipe !== "tpose") fecharMao(b, 0.45);
    if (clipe === "c150") { segura(b, "d", copos[k], 0.045, 0, -0.06); copos[k].visible = true; }
    if (cad[k].visible) { b.updateMatrixWorld(true); J.quadril.getWorldPosition(_v); cad[k].scale.y = Math.max(0.3, (_v.y - 0.1) / 0.485); }
    expressao(b, ex, t + k);
  });
  let alvo = new THREE.Vector3(0, 0.9, 0), dist = 7.4, ang = 0.55, alt = 1.25;
  if (vista === 1) ang = 0;
  if (vista >= 3 && vista <= 5) { alvo.set(XS[vista - 3], 0.95, 0); dist = 3.4; ang = 0.45; alt = 1.15; }
  if (vista === 6) { alvo.set(XS[0], 1.1, 0); dist = 2.2; ang = 1.2; alt = 1.3; }
  if (vista === 7) { alvo.set(XS[0], 1.3, 0); dist = 1.7; ang = 0.3; alt = 1.45; }
  cam.position.set(alvo.x + Math.sin(ang) * dist, alt, alvo.z + Math.cos(ang) * dist); cam.lookAt(alvo);
  r.render(cena, cam);
  ov.clearRect(0, 0, W, H);
  textoPixel(ov, nome, W / 2, 110, 12, 5, "#ffe030");
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
