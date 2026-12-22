// TESTE doutor antigo (criaEmo) x doutor novo (criaDoutorLowPoly).
// t: 0 parado/fala, 2 choque, 4 riso, 6 dançando. vista = floor(t/100): 0 frente, 1 3/4, 2 close, 3 corpo inteiro só o novo, 4 costas
import * as THREE from "three";
import { W, H, textoPixel, mat, padraoLiso } from "../../ps1b/src/motor.js";
import { olhos, boca, fecharMao } from "../../ps1b/src/boneco.js";
import { criaEmo } from "../../chiclete/src/emo.js";
import { criaDoutorLowPoly } from "./doutor.js";
import { expressao, falar } from "../rosto/rostolowpoly.js";
import { carregaAnimacoes, poseSeq, aplicaPose } from "../anim/anima.js";

const RW = W / 2, RH = H / 2;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: false, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(RW, RH, false); r.shadowMap.enabled = true;
const cena = new THREE.Scene(); cena.background = new THREE.Color(0x2a2236);
cena.add(new THREE.HemisphereLight(0xfff6ee, 0x504840, 1.5));
const sol = new THREE.DirectionalLight(0xfff0e0, 2.0); sol.position.set(2, 5, 4); sol.castShadow = true; sol.shadow.mapSize.set(1024, 1024); cena.add(sol);
const chao = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), mat(null, 0x45404c)); chao.rotation.x = -Math.PI / 2; chao.receiveShadow = true; cena.add(chao);
const VELHO = criaEmo({ jaleco: true }); VELHO.position.x = -0.6; cena.add(VELHO);
const NOVO = criaDoutorLowPoly(); NOVO.position.x = 0.6; cena.add(NOVO);
await carregaAnimacoes({ so: ["ual", "robo"] });
const PARTES = [["FALA", "ual:Idle_Talking_Loop", "fala"], ["CHOQUE", "mao:susto", "choque"], ["RISO", "mao:rir", "riso"], ["DANÇANDO", "ual:Dance_Loop", "riso"], ["SÓ OLHOS()/BOCA()", "ual:Idle_Talking_Loop", null]];
const cam = new THREE.PerspectiveCamera(35, RW / RH, 0.05, 100);
const ov = document.getElementById("ov").getContext("2d");
const camE = new THREE.PerspectiveCamera(32, (RW / 2) / RH, 0.05, 100), camD = camE.clone();
VELHO.position.x = -4; NOVO.position.x = 4;
const _a = new THREE.Vector3();
window.__seek = async (tt) => {
  const vista = Math.floor(tt / 100), t = tt - vista * 100;
  const i = Math.min(PARTES.length - 1, Math.floor(t / 2)), u = t - i * 2; const [nome, clipe, ex] = PARTES[i];
  for (const b of [VELHO, NOVO]) { aplicaPose(b, poseSeq([[clipe, 0]], u), { giro: 0.3 }); fecharMao(b, 0.35); }
  const ol = ex === "choque" ? "arregalado" : ex === "riso" ? "fechado" : "aberto", bo = ex === "choque" ? "grito" : ex === "riso" ? "aberta" : ["meia", "aberta", "o", "fechada"][Math.floor(t * 6) % 4];
  olhos(VELHO, ol); boca(VELHO, bo);
  if (ex) { expressao(NOVO, ex, t); if (ex === "fala") falar(NOVO, 0.5 + 0.5 * Math.sin(t * 12)); }
  else { olhos(NOVO, (t % 1) < 0.5 ? "meio" : "arregalado"); boca(NOVO, bo); }
  r.setScissorTest(true); r.setClearColor(0x2a2236);
  [[VELHO, camE, 0], [NOVO, camD, RW / 2]].forEach(([b, c, x0]) => {
    b.updateMatrixWorld(true); const J = b.userData.J; (b.userData.RL ? b.userData.RL.cabeca : J.cab).getWorldPosition(_a);
    let alvo, dist, ang = 0, alt;
    if (vista === 0) { alvo = new THREE.Vector3(b.position.x, 0.95, 0); dist = 4.2; alt = 1.2; }
    if (vista === 1) { alvo = new THREE.Vector3(b.position.x, 0.95, 0); dist = 4.2; alt = 1.25; ang = 0.65; }
    if (vista === 2) { alvo = _a.clone(); alvo.y -= 0.04; dist = 0.95; alt = alvo.y + 0.03; ang = 0.35; }
    if (vista === 3) { alvo = _a.clone(); alvo.y -= 0.04; dist = 0.95; alt = alvo.y + 0.03; ang = 0; }
    if (vista === 4) { alvo = new THREE.Vector3(b.position.x, 0.95, 0); dist = 4.2; alt = 1.2; ang = Math.PI + 0.4; }
    c.position.set(alvo.x + Math.sin(ang) * dist, alt, alvo.z + Math.cos(ang) * dist); c.lookAt(alvo);
    r.setViewport(x0, 0, RW / 2, RH); r.setScissor(x0, 0, RW / 2, RH); r.clear(); r.render(cena, c);
  });
  ov.clearRect(0, 0, W, H); ov.fillStyle = "#000"; ov.fillRect(W / 2 - 3, 0, 6, H);
  textoPixel(ov, nome, W / 2, 110, 12, 5, "#ffe030");
  textoPixel(ov, "ANTIGO", W * 0.25, 1820, 9, 4, "#ffffff"); textoPixel(ov, "NOVO", W * 0.75, 1820, 9, 4, "#80ffb0");
};
document.getElementById("raiz").dataset.duration = 10;
window.__pronto = true;
