import * as THREE from "three";
import { W, H, textoPixel, clamp } from "./motor.js";
import { criaQuarto, quadroQuarto } from "./quarto.js";
import { criaPonto, quadroPonto } from "./ponto.js";

const DUR = 11.4, CORTE = 5.6;
const canvas = document.getElementById("gl");
const r = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
r.setPixelRatio(1); r.setSize(W, H, false);
const cam = new THREE.PerspectiveCamera(60, W / H, 0.1, 500);
const ov = document.getElementById("ov").getContext("2d");

const Q = criaQuarto();
const P = criaPonto();

function letreiro(t) {
  ov.clearRect(0, 0, W, H);
  const hora = t < CORTE ? "04:30" : "05:12";
  const t0 = t < CORTE ? 0.3 : CORTE + 0.25;
  if (t > t0) {
    textoPixel(ov, hora, W / 2, 34, 34, "#f4f0e0", "center");
    if (t < CORTE && t > 0.8) textoPixel(ov, "SEGUNDA-FEIRA", W / 2, 72, 12, "#d8c890", "center");
    if (t >= CORTE && t > CORTE + 0.7) textoPixel(ov, "PONTO DE ÔNIBUS", W / 2, 72, 12, "#d8c890", "center");
  }
}

window.__seek = async (t) => {
  if (t < CORTE) { quadroQuarto(Q, t, cam); r.render(Q.cena, cam); }
  else { quadroPonto(P, t, cam, CORTE); r.render(P.cena, cam); }
  letreiro(t);
};
document.getElementById("raiz").dataset.duration = DUR;
window.__pronto = true;
await window.__seek(0);
