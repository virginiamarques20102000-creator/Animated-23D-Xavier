import * as THREE from "three";
import { W, H, textoPixel, clamp, rng } from "./motor.js";
import { criaQuarto, quadroQuarto } from "./quarto.js";
import { criaCozinha, quadroCozinha } from "./cozinha.js";
import { criaPonto, quadroPonto } from "./ponto.js";
import { criaOnibus, quadroOnibus } from "./onibus.js";

export const PLANOS = [
  { de: 0, ate: 8, hora: "04:30", sub: "SEGUNDA-FEIRA" },
  { de: 8, ate: 16, hora: "04:42", sub: "CAFÉ" },
  { de: 16, ate: 26, hora: "05:12", sub: "PONTO DE ÔNIBUS" },
  { de: 26, ate: 37.6, hora: "05:40", sub: "1H50 ATÉ O SERVIÇO" },
];
const DUR = 39;
const r = new THREE.WebGLRenderer({ canvas: document.getElementById("gl"), antialias: true, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false);
r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.15;
const cam = new THREE.PerspectiveCamera(45, W / H, 0.05, 1000);
const ov = document.getElementById("ov").getContext("2d");

const Q = criaQuarto(), C = criaCozinha(), P = criaPonto(), B = criaOnibus();

// vinheta fixa + granulado
const vin = document.createElement("canvas"); vin.width = W; vin.height = H;
{ const g = vin.getContext("2d"); const gr = g.createRadialGradient(W / 2, H / 2, H * 0.22, W / 2, H / 2, H * 0.62); gr.addColorStop(0, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(10,0,0,0.78)"); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
const graos = [0, 1, 2, 3].map((s) => { const c = document.createElement("canvas"); c.width = W / 3; c.height = H / 3; const g = c.getContext("2d"); const img = g.createImageData(c.width, c.height); const R = rng(s + 1); for (let i = 0; i < img.data.length; i += 4) { const v = R() * 255; img.data[i] = img.data[i + 1] = img.data[i + 2] = v; img.data[i + 3] = 22; } g.putImageData(img, 0, 0); return c; });

function overlay(t, pl) {
  ov.clearRect(0, 0, W, H);
  ov.imageSmoothingEnabled = false;
  ov.drawImage(graos[Math.floor(t * 24) % 4], 0, 0, W, H);
  ov.drawImage(vin, 0, 0);
  if (pl) {
    const u = t - pl.de;
    if (u > 0.4 && u < pl.ate - pl.de - 0.4) {
      textoPixel(ov, pl.hora, W / 2, 150, 22, 7, "#f2e6c8");
      if (u > 1.0) textoPixel(ov, pl.sub, W / 2, 330, 12, 4, "#d89a5a");
    }
  } else {
    const u = t - 37.6;
    if (u > 0.2) textoPixel(ov, "AINDA FALTAM", W / 2, 800, 14, 5, "#c8b8a0");
    if (u > 0.5) textoPixel(ov, "17 HORAS", W / 2, 920, 22, 7, "#b02a1a");
  }
  // fade nas trocas de plano
  let f = 0;
  for (const c of [8, 16, 26, 37.6]) f = Math.max(f, 1 - Math.abs(t - c) / 0.35);
  f = Math.max(f, 1 - t / 0.6, t > 37.6 ? 1 : 0, t > DUR - 0.01 ? 1 : 0);
  if (f > 0 && t < 37.6) { ov.fillStyle = `rgba(0,0,0,${clamp(f)})`; ov.fillRect(0, 0, W, H); }
  if (t >= 37.6) { ov.globalCompositeOperation = "destination-over"; ov.fillStyle = "#000"; ov.fillRect(0, 0, W, H); ov.globalCompositeOperation = "source-over"; }
}

window.__seek = async (t) => {
  const pl = PLANOS.find((p) => t >= p.de && t < p.ate);
  if (pl) {
    const u = t - pl.de;
    if (pl.de === 0) { quadroQuarto(Q, u, cam); r.render(Q.cena, cam); }
    else if (pl.de === 8) { quadroCozinha(C, u, cam); r.render(C.cena, cam); }
    else if (pl.de === 16) { quadroPonto(P, u, cam); r.render(P.cena, cam); }
    else { quadroOnibus(B, u, cam); r.render(B.cena, cam); }
  } else { r.setClearColor(0x000000); r.clear(); }
  overlay(t, pl);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
