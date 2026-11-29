import * as THREE from "three";
import { VW, VH, P, drawLayer, drawGround, post, Cam } from "../../src/videos/hitler/engine";
import { lugar } from "./lugares";
import { carregar, Humano } from "./humano3d";
const raiz = document.getElementById("raiz")!; raiz.dataset.duration = "6";
const cv = document.createElement("canvas"); cv.width = VW; cv.height = VH; raiz.appendChild(cv); const g = cv.getContext("2d")!;
const cena = new THREE.Scene(); cena.add(new THREE.HemisphereLight("#fff2e2", "#4a3a4a", 1.7)); const sol = new THREE.DirectionalLight("#ffd8a8", 2.3); sol.position.set(-4, 6, 3); cena.add(sol);
const cam3 = new THREE.PerspectiveCamera(30, VW / VH, 0.1, 2000); let R3: THREE.WebGLRenderer;
let H: Humano[] = [];
const modo = location.hash.slice(1) || "geral";
async function montar() {
  await carregar("assets/AnimationLibrary_Godot_Standard.gltf");
  const rei = new Humano({ pele: "#eac3a4", tronco: "#9a2230", manga: "#9a2230", calca: "#7a1a28", saia: "#8a1a28", bota: "#3a2220", cabelo: "#5a3a22", barba: "#6a4026", chapeu: "coroa", gola: "#f6f2ea", cinto: "#e0b23e" }).onde(0.5, 9.9);
  const prov = new Humano({ pele: "#e8c0a0", tronco: "#8a6440", calca: "#4a3e30", bota: "#2e2218", chapeu: "capuz", corChapeu: "#4f6b3a", cabelo: "#3a2a1e", cinto: "#c9b48a", gola: "#4f6b3a" }).onde(-1.4, 8.75, 0.6);
  const guarda = new Humano({ pele: "#d9ae8c", tronco: "#7a828c", manga: "#6a7280", calca: "#3a3a44", bota: "#2a2420", chapeu: "elmo", bigode: "#3a2a1e", cinto: "#4a3020" }).onde(-3.2, 7.6, 1.2);
  H = [rei, prov, guarda]; for (const h of H) cena.add(h.raiz);
  R3 = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true }); R3.setSize(VW, VH, false); R3.outputColorSpace = THREE.SRGBColorSpace; R3.setClearColor(0, 0);
}
function quadro(t: number) {
  const c: Cam = modo === "rei" ? { x: 0.5, y: 1.25, z: 7.6, fov: 28 } : modo === "perto" ? { x: -1.1, y: 1.6, z: 6.4, fov: 30 } : { x: -0.6, y: 1.6, z: 3.0, fov: 44 };
  g.fillStyle = "#1a1412"; g.fillRect(0, 0, VW, VH); const L = lugar("salao"); drawGround(g, c, L.ground); for (const l of L.layers) drawLayer(g, c, l);
  const [rei, prov, guarda] = H;
  rei.mover(t, [{ clip: "Sitting_Talking_Loop", t0: 0 }]); rei.rostoExpr("bravo", t);
  prov.mover(t, [{ clip: "Idle_Loop", t0: 0 }]); prov.rostoExpr("preocupado", t, { suor: 1, olhar: [0.6, 0] });
  guarda.mover(t, [{ clip: "Walk_Formal_Loop", t0: 0 }]); guarda.rostoExpr("neutro", t); guarda.raiz.position.x = -3.2 + t * 0.4;
  cam3.position.set(c.x, c.y, -c.z); cam3.fov = (2 * Math.atan(Math.tan((c.fov * Math.PI) / 360) * (VH / VW)) * 180) / Math.PI; cam3.updateProjectionMatrix();
  R3.render(cena, cam3); g.drawImage(R3.domElement, 0, 0); post(g, t, 0.5);
}
(window as any).__hf = { buildReady: { cena: montar().then(() => quadro(0)) } };
window.addEventListener("hf-seek", (e: any) => quadro(e.detail.time));
