// "24 horas de um brasileiro" — corte de 40 s para TikTok, sincronizado com a narração (voz entra em 1.2 s).
// Sem legenda e sem HUD: só imagem, pós no estilo da referência, grão e cortes secos.
import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp, rng } from "./motor.js";
import { criaPos } from "./pos.js";
import { criaQuarto, quadroQuarto, DEITADO, SENTADO as SENT_Q, OLHA } from "./quarto.js";
import { criaCozinha, quadroCozinha } from "./cozinha.js";
import { criaPonto, quadroPonto } from "./ponto.js";
import { criaOnibus, quadroOnibus } from "./onibus.js";
import { criaEscritorio, quadroEscritorio } from "./escritorio.js";
import { olhos, boca, pose, mistura, aplica, parado, segura, fecharMao } from "./boneco.js";
import { mat, cyl, esfera } from "./motor.js";

const DUR = 40;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true;
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0;
const pos = criaPos(r, W, H, { bloom: 0.4, raio: 0.6, limiar: 0.85 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.02, 500);
const ov = document.getElementById("ov").getContext("2d");

const Q = criaQuarto(), C = criaCozinha(), P = criaPonto(), B = criaOnibus(false), BN = criaOnibus(true), E = criaEscritorio();

// prato e colher para a janta em pé
const prato = new THREE.Group(); C.cena.add(prato); prato.visible = false;
cyl(0.11, 0.08, 0.018, 12, mat(null, 0xe8e4d8), 0, 0, 0, prato);
esfera(0.07, 7, 4, mat(null, 0xf0ead0), -0.02, 0.012, 0, prato, [1, 0.35, 0.8]); // arroz
esfera(0.05, 6, 4, mat(null, 0x5a2a14), 0.04, 0.014, 0.02, prato, [1, 0.4, 0.9]); // feijão
const colher = new THREE.Group(); C.cena.add(colher); colher.visible = false;
cyl(0.004, 0.004, 0.13, 4, mat(null, 0xb0b0b0), 0, 0.03, 0, colher);
esfera(0.014, 6, 3, mat(null, 0xb0b0b0), 0, 0.1, 0, colher, [1, 0.3, 1.4]);

const luzRosto = new THREE.PointLight(0x7090d0, 0, 1.2, 1.4); Q.cena.add(luzRosto);
const _h = new THREE.Vector3();
const cabeca = (bon) => { bon.updateMatrixWorld(true); return bon.userData.J.cab.getWorldPosition(_h).clone(); };
const treme = (t, a = 1) => new THREE.Vector3(Math.sin(t * 1.7) * 0.004 + Math.sin(t * 4.3) * 0.002, Math.sin(t * 2.1) * 0.003 + Math.sin(t * 5.1) * 0.0015, 0).multiplyScalar(a);
// câmera de close guiada pela direção real do rosto (eixo +z local da cabeça)
const _q = new THREE.Quaternion();
function close(bon, dist, lado, cima, fov, t, a = 1, olhaY = 0) {
  const h = cabeca(bon); bon.userData.J.cab.getWorldQuaternion(_q);
  const n = new THREE.Vector3(0, 0, 1).applyQuaternion(_q).normalize();
  const up = new THREE.Vector3(0, 1, 0).applyQuaternion(_q).normalize();
  const sd = new THREE.Vector3().crossVectors(up, n).normalize();
  const p = h.clone().addScaledVector(n, dist).addScaledVector(sd, lado).addScaledVector(up, cima);
  cam.up.copy(Math.abs(n.y) > 0.8 ? up : new THREE.Vector3(0, 1, 0));
  cam.near = Math.max(0.02, Math.hypot(dist, lado, cima) - 0.13);
  mira(p, h.clone().addScaledVector(up, olhaY), fov, t, a);
}
function mira(p, alvo, fov, t, a = 1) { cam.fov = fov; cam.updateProjectionMatrix(); cam.position.copy(p).add(treme(t, a)); cam.lookAt(alvo); }

// ---------------------------------------------------------------- planos
function rostoTravesseiro(s, dur, fechar) {
  quadroQuarto(Q, 0.3, cam); olhos(Q.bon, fechar === true ? "fechado" : fechar);
  const pisc = Q.telaMat.emissiveIntensity; Q.luzCel.intensity = 0; const k = ease(s / dur);
  const hh = cabeca(Q.bon); luzRosto.position.set(hh.x + 0.35, hh.y + 0.45, hh.z + 0.25); luzRosto.intensity = 0.7 + 0.5 * pisc;
  close(Q.bon, lerp(0.62, 0.48, k), 0.12, -0.04, 40, s, 0.6);
}
function celular(s, tocando) {
  quadroQuarto(Q, tocando ? 0.2 + s : 4.0, cam);
  const p = new THREE.Vector3(); Q.tela.getWorldPosition(p); const k = ease(s / 2);
  mira(new THREE.Vector3(p.x + lerp(0.1, 0.05, k), p.y + lerp(0.3, 0.17, k), p.z + lerp(0.14, 0.07, k)), p, 50, s, 0.5 + (tocando ? Math.sin(s * 60) * 0.6 : 0));
}

const PLANOS = [
  // 1 — Zé dormindo, rosto no travesseiro (antes da voz)
  [0, 2.6, (s) => rostoTravesseiro(s, 2.6, s < 2.2 ? true : "meio"), Q],
  // 2 — macro do celular: 04:30
  [2.6, 4.6, (s) => celular(s, true), Q],
  // 3 — quarto aberto: estica o braço, desliga, senta
  [4.6, 6.8, (s) => { quadroQuarto(Q, 1.8 + s * 1.55, cam); }, Q],
  // 4 — cozinha, empurrando
  [6.8, 9.6, (s) => { prepCozinha(); quadroCozinha(C, s * 0.5, cam); const k = ease(s / 2.8); mira(new THREE.Vector3(lerp(1.1, 0.8, k), lerp(1.6, 1.5, k), lerp(1.6, 1.0, k)), new THREE.Vector3(-0.05, 1.05, -0.85), 60, s); }, C],
  // 5 — macro do café
  [9.6, 10.6, (s) => { prepCozinha(); quadroCozinha(C, 1.0 + s * 0.5, cam); const cp = C.copo.position; const k = ease(s); mira(new THREE.Vector3(cp.x + 0.05, cp.y + lerp(0.34, 0.24, k), cp.z + lerp(0.3, 0.2, k)), new THREE.Vector3(cp.x, cp.y + 0.05, cp.z), 42, s, 0.5); }, C],
  // 6 — rosto bebendo
  [10.6, 12.4, (s) => { prepCozinha(); quadroCozinha(C, 1.9 + s * 0.85, cam); const k = ease(s / 1.8); mira(new THREE.Vector3(lerp(0.42, 0.32, k), 1.44, lerp(0.45, 0.25, k)), new THREE.Vector3(0, 1.28, -1.05), 34, s); }, C],
  // 7 — ponto de ônibus, o ônibus chega
  [12.4, 14.6, (s) => quadroPonto(P, 3.0 + s, cam), P],
  // 8 — ônibus lotado (amanhecer)
  [14.6, 17.6, (s) => quadroOnibus(B, 1.0 + s * 1.3, cam), B],
  // 9 — call center: fileiras de baias
  [17.6, 20.4, (s) => { quadroEscritorio(E, s * 0.5); const k = ease(s / 2.8); mira(new THREE.Vector3(lerp(0.5, 0.15, k), lerp(2.2, 1.95, k), lerp(3.6, 2.3, k)), new THREE.Vector3(lerp(-0.5, -0.9, k), 1.0, -3.5), 58, s); }, E],
  // 10 — rosto do Zé com headset, luz do monitor
  [20.4, 22.0, (s) => { quadroEscritorio(E, 1.6 + s * 0.8); const k = ease(s / 1.6); close(E.bon, lerp(0.6, 0.42, k), 0.22, 0.02, 40, s); }, E],
  // 11 — o chefe grita (contra-plongée, tremendo)
  [22.0, 23.4, (s) => { quadroEscritorio(E, 4.2 + s * 0.9); const k = ease(s / 1.4); close(E.chefe, lerp(0.8, 0.55, k), -0.15, -0.35, 46, s * 3, 1 + 3 * seg(s, 0.3, 0.6), -0.03); }, E],
  // 12 — volta no escuro
  [23.4, 25.6, (s) => quadroOnibus(BN, 3.5 + s * 1.4, cam), BN],
  // 13 — todo mundo encara
  [25.6, 28.0, (s) => quadroOnibus(BN, 9.0 + s * 0.75, cam), BN],
  // 14 — janta em pé
  [28.0, 29.5, (s) => janta(s), C],
  // 15 — cai na cama
  [29.5, 31.0, (s) => cai(s), Q],
  // 16 — fecha os olhos
  [31.0, 33.4, (s) => { rostoTravesseiro(s, 2.4, s < 0.9 ? "meio" : s < 1.05 ? "fechado" : s < 1.25 ? "meio" : "fechado"); Q.telaMat.emissiveIntensity = 0.05; Q.luzCel.intensity = 0; }, Q],
  // 17 — 04:30 de novo
  [33.4, 35.0, (s) => celular(s, true), Q],
  // 18 — olhos abrem de uma vez
  [35.0, 36.4, (s) => { rostoTravesseiro(s, 1.4, s < 0.35 ? "fechado" : "arregalado"); if (s > 0.35) { const k = ease(seg(s, 0.35, 0.6)); close(Q.bon, lerp(0.5, 0.34, k), -0.06, 0.0, 40, s, 1.5); } }, Q],
  // 19 — senta de novo e encara a câmera: loop
  [36.4, 40, (s) => { quadroQuarto(Q, 3.6 + s * 1.4, cam); }, Q],
];

function prepCozinha() {
  C.bon.position.set(0, 0, -1.12); C.bon.rotation.y = 0; C.copo.visible = true; prato.visible = colher.visible = false;
}
const EMPE = pose({ y: 0, cx: 0.06, px: 0.22, beX: -0.55, beZ: 0.15, ceX: -1.05, meZ: 0, bdX: -0.6, bdZ: -0.1, cdX: -1.1 });
const BOCA = pose({ ...EMPE, px: 0.05, bdX: -1.0, bdZ: 0.25, bdY: 0.3, cdX: -2.25 });
function janta(s) {
  quadroCozinha(C, 0.2, cam);
  C.tuboMat.emissiveIntensity = 0.9; C.luz.intensity = 2.0; C.hemi.intensity = 0.1;
  C.bon.position.set(0.55, 0, -0.95); C.bon.rotation.y = -0.35; C.copo.visible = false; prato.visible = colher.visible = true;
  const ciclo = 0.5 - 0.5 * Math.cos(clamp(s - 0.1) * Math.PI * 2 * 0.95);
  aplica(C.bon, mistura(EMPE, BOCA, ciclo));
  fecharMao(C.bon, 0.3, "e"); fecharMao(C.bon, 0.7, "d");
  olhos(C.bon, "meio"); boca(C.bon, ciclo > 0.8 ? "aberta" : "fechada");
  C.bon.updateMatrixWorld(true);
  const pe = new THREE.Vector3(); C.bon.userData.J.palmae.getWorldPosition(pe); prato.position.copy(pe).add(new THREE.Vector3(0, 0.035, 0.03));
  segura(C.bon, "d", colher, 0.02, 0, -0.06); colher.rotation.x = -0.6;
  const h = cabeca(C.bon); const k = ease(s / 1.5);
  mira(new THREE.Vector3(h.x + lerp(0.45, 0.35, k), h.y - 0.1, h.z + lerp(1.25, 1.0, k)), new THREE.Vector3(h.x - 0.05, h.y - 0.35, h.z), 52, s);
}
function cai(s) {
  quadroQuarto(Q, 0.3, cam);
  Q.telaMat.emissiveIntensity = 0.05; Q.luzCel.intensity = 0;
  const k = s < 0.35 ? 0 : Math.pow(clamp((s - 0.35) / 0.4), 2);
  aplica(Q.bon, mistura(SENT_Q, DEITADO, k)); olhos(Q.bon, s < 0.6 ? "meio" : "fechado");
  // quica no colchão
  if (k >= 1) Q.bon.userData.J.quadril.position.y += Math.sin((s - 0.75) * 18) * 0.02 * Math.exp(-(s - 0.75) * 6);
  mira(new THREE.Vector3(2.15, 1.45, 0.0), new THREE.Vector3(0.7, 0.65, -1.4), 62, s);
}

// ---------------------------------------------------------------- overlay: grão e fades
const graos = [0, 1, 2, 3].map((sd) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(sd + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 16; } g.putImageData(img, 0, 0); return c; });
function preto(t) {
  return Math.max(clamp(1 - t / 0.5), clamp((t - 32.6) / 0.8) * (t < 33.4 ? 1 : 0), clamp((t - 39.55) / 0.45));
}

window.__seek = async (t) => {
  const pl = PLANOS.find((p) => t >= p[0] && t < p[1]) || PLANOS[PLANOS.length - 1];
  cam.up.set(0, 1, 0); cam.near = 0.02; luzRosto.intensity = 0;
  pl[2](t - pl[0]);
  r.toneMappingExposure = pl[3] === Q ? 2.1 : pl[3] === BN ? 1.5 : 1.0;
  pos.render(pl[3].cena, cam);
  ov.clearRect(0, 0, W, H); ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  const f = preto(t); if (f > 0) { ov.fillStyle = `rgba(0,0,0,${f})`; ov.fillRect(0, 0, W, H); }
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
