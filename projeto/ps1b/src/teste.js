import * as THREE from "three";
import { W, H, seg, lerp, ease, clamp } from "./motor.js";
import { criaPos } from "./pos.js";
import { criaCozinha, quadroCozinha } from "./cozinha.js";
import { olhos, boca } from "./boneco.js";
import { coracao, barra, legenda } from "./hud.js";

const DUR = 12;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false); r.shadowMap.enabled = true;
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.0;
const pos = criaPos(r, W, H, { bloom: 0.4, raio: 0.6, limiar: 0.85 });
const cam = new THREE.PerspectiveCamera(50, W / H, 0.03, 500);
const ov = document.getElementById("ov").getContext("2d");
const C = criaCozinha();

window.__seek = async (t) => {
  const u = Math.max(0, t - 6.0);
  quadroCozinha(C, u, cam);
  const b = C.bon;
  if (t < 4.5) { // plano aberto empurrando
    const k = ease(t / 4.5); cam.fov = 60; cam.position.set(lerp(1.1, 0.75, k), lerp(1.6, 1.5, k), lerp(1.6, 0.9, k)); cam.lookAt(-0.05, 1.05, -0.85);
  } else if (t < 6.5) { // close macro no café
    const k = ease((t - 4.5) / 2); const cp = C.copo.position;
    cam.fov = lerp(55, 38, k); cam.position.set(cp.x + 0.05, cp.y + lerp(0.38, 0.22, k), cp.z + lerp(0.32, 0.18, k)); cam.lookAt(cp.x, cp.y + 0.05, cp.z);
  } else { // rosto
    const k = ease((t - 6.5) / 5.5); cam.fov = lerp(40, 30, k);
    cam.position.set(lerp(0.45, 0.3, k), lerp(1.45, 1.42, k), lerp(0.55, 0.2, k)); cam.lookAt(0, 1.25, -1.05);
  }
  cam.updateProjectionMatrix();
  if (t > 10.6) olhos(b, "aberto");
  pos.render(C.cena, cam);
  // HUD
  ov.clearRect(0, 0, W, H);
  coracao(ov, 50, 70, 13, "#ff5040");
  const cheio = t < 10.6 ? 10 : 9;
  barra(ov, 180, 78, 640, 58, 10, cheio, t > 10.6 && t < 11.4 ? (Math.floor(t * 10) % 2) : 0);
  if (t > 10.6 && t < 11.2) { ov.fillStyle = `rgba(255,40,30,${0.25 * (1 - (t - 10.6) / 0.6)})`; ov.fillRect(0, 0, W, H); }
  const leg = t < 2.2 ? "04:42 da manhã" : t < 4.5 ? "e ele já tá de pé" : t < 6.5 ? "café ralo, sem açúcar" : t < 9 ? "o único momento dele" : "antes de tudo começar";
  legenda(ov, leg, W / 2, 1480, 66);
  ov.fillStyle = `rgba(0,0,0,${clamp(1 - t / 0.4) + clamp((t - 11.6) / 0.4)})`; ov.fillRect(0, 0, W, H);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
